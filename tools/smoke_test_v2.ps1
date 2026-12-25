param(
    [int]$RunSeconds = 45
)

$ErrorActionPreference = "Stop"
$sourceRoot = Split-Path -Parent $PSScriptRoot
$config = Get-Content -LiteralPath (Join-Path $PSScriptRoot "v2_config.json") -Raw | ConvertFrom-Json
$gameRoot = [System.IO.Path]::GetFullPath([string]$config.game_root)
$exe = Join-Path $gameRoot "Darkest Hour.exe"
$settings = Join-Path $gameRoot "settings.cfg"
$savedebug = Join-Path $gameRoot "savedebug.txt"
$history = Join-Path $gameRoot "history.txt"
$outputDir = Join-Path $sourceRoot "docs\smoke-test"
$settingsBackup = Join-Path $outputDir "settings.cfg.before-test"
$savedebugBackup = Join-Path $outputDir "savedebug.before-test"
$historyBackup = Join-Path $outputDir "history.before-test"
$process = $null

if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { throw "Game executable not found: $exe" }
if (-not (Test-Path -LiteralPath $settings -PathType Leaf)) { throw "Game settings not found: $settings" }
if ($RunSeconds -lt 20 -or $RunSeconds -gt 120) { throw "RunSeconds must be between 20 and 120." }

New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
Copy-Item -LiteralPath $settings -Destination $settingsBackup -Force
if (Test-Path -LiteralPath $savedebug -PathType Leaf) {
    Copy-Item -LiteralPath $savedebug -Destination $savedebugBackup -Force
}
if (Test-Path -LiteralPath $history -PathType Leaf) {
    Copy-Item -LiteralPath $history -Destination $historyBackup -Force
}

try {
    $text = Get-Content -LiteralPath $settings -Raw
    $text = [regex]::Replace($text, '(?m)^\d+\s+# Start-up movie:', '0 # Start-up movie:')
    $text = [regex]::Replace($text, '(?m)^\d+\s+# Extra debug logs', '1 # Extra debug logs')
    $text = [regex]::Replace(
        $text,
        '(?m)^.*# Selected mod \(must be a folder into MODDIR\)\r?$',
        'India Mod V2 # Selected mod (must be a folder into MODDIR)'
    )
    [System.IO.File]::WriteAllText($settings, $text, [System.Text.Encoding]::ASCII)
    $effectiveSettings = Get-Content -LiteralPath $settings -Raw
    if ($effectiveSettings -notmatch '(?m)^India Mod V2 # Selected mod') {
        throw "Smoke test failed to select India Mod V2 in settings.cfg."
    }
    Copy-Item -LiteralPath $settings -Destination (Join-Path $outputDir "settings.cfg.v2-smoke") -Force

    # DirectDraw cannot initialize a hidden Darkest Hour window.
    $process = Start-Process -FilePath $exe -WorkingDirectory $gameRoot -PassThru
    $started = Get-Date
    while (-not $process.HasExited -and ((Get-Date) - $started).TotalSeconds -lt $RunSeconds) {
        Start-Sleep -Seconds 1
        $process.Refresh()
    }

    $elapsed = [math]::Round(((Get-Date) - $started).TotalSeconds, 1)
    $earlyExit = $process.HasExited
    $exitCode = if ($earlyExit) { $process.ExitCode } else { $null }
    if (-not $process.HasExited) {
        Stop-Process -Id $process.Id -Force
        $process.WaitForExit(10000) | Out-Null
    }

    if (Test-Path -LiteralPath $savedebug -PathType Leaf) {
        Copy-Item -LiteralPath $savedebug -Destination (Join-Path $outputDir "savedebug.v2-smoke.txt") -Force
    }
    if (Test-Path -LiteralPath $history -PathType Leaf) {
        Copy-Item -LiteralPath $history -Destination (Join-Path $outputDir "history.v2-smoke.txt") -Force
    }

    $debugText = if (Test-Path -LiteralPath $savedebug) {
        Get-Content -LiteralPath $savedebug -Raw
    } else {
        ""
    }
    $errorLines = @(
        $debugText -split "`r?`n" |
            Where-Object { $_ -match '(?i)\b(ERROR|CRITICAL|EXCEPTION)\b' }
    )
    $v2ErrorLines = @(
        $errorLines |
            Where-Object { $_ -match '(?i)(India Mod V2|india_v2|9260\d+)' }
    )
    $videoFailed = $debugText -match '(?i)(Failed to initialize video|Fatal error: Could not initialize Video)'

    Write-Host ""
    Write-Host "Darkest Hour V2 smoke test"
    Write-Host "  Runtime: $elapsed seconds"
    Write-Host "  Early exit: $earlyExit"
    if ($null -ne $exitCode) { Write-Host "  Exit code: $exitCode" }
    Write-Host "  Debug error lines: $($errorLines.Count)"
    Write-Host "  V2-specific error lines: $($v2ErrorLines.Count)"
    Write-Host "  Video initialized: $(-not $videoFailed)"
    Write-Host "  Preserved logs: $outputDir"

    if ($earlyExit -and $elapsed -lt ($RunSeconds - 2)) {
        throw "Game exited before the smoke-test window completed."
    }
    if ($v2ErrorLines.Count -gt 0) {
        $v2ErrorLines | ForEach-Object { Write-Host "  $_" }
        throw "V2-specific errors were written to savedebug.txt."
    }
    if ($videoFailed) {
        throw "Darkest Hour failed to initialize video during the smoke test."
    }
} finally {
    if ($null -ne $process -and -not $process.HasExited) {
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path -LiteralPath $settingsBackup -PathType Leaf) {
        Copy-Item -LiteralPath $settingsBackup -Destination $settings -Force
    }
    if (Test-Path -LiteralPath $savedebugBackup -PathType Leaf) {
        Copy-Item -LiteralPath $savedebugBackup -Destination $savedebug -Force
    }
    if (Test-Path -LiteralPath $historyBackup -PathType Leaf) {
        Copy-Item -LiteralPath $historyBackup -Destination $history -Force
    }
}
