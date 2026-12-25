param(
    [switch]$SkipValidation
)

$ErrorActionPreference = "Stop"
$sourceRoot = Split-Path -Parent $PSScriptRoot
$config = Get-Content -LiteralPath (Join-Path $PSScriptRoot "v2_config.json") -Raw | ConvertFrom-Json
$targetRoot = [System.IO.Path]::GetFullPath([string]$config.deployment_mod)
$expectedParent = [System.IO.Path]::GetFullPath((Join-Path ([string]$config.game_root) "Mods"))

if ([System.IO.Path]::GetDirectoryName($targetRoot) -ne $expectedParent) {
    throw "Refusing deployment outside the configured Darkest Hour Mods folder: $targetRoot"
}
if ([System.IO.Path]::GetFileName($targetRoot) -ne "India Mod V2") {
    throw "Refusing deployment to unexpected mod name: $targetRoot"
}

if (-not $SkipValidation) {
    & python (Join-Path $PSScriptRoot "build_province_registry.py")
    if ($LASTEXITCODE -ne 0) { throw "Province registry build failed." }
    & python (Join-Path $PSScriptRoot "validate_v2.py")
    if ($LASTEXITCODE -ne 0) { throw "V2 validation failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "analyze_balance.py")
    if ($LASTEXITCODE -ne 0) { throw "V2 balance gate failed; nothing was deployed." }
}

& python (Join-Path $PSScriptRoot "generate_overlay_manifest.py")
if ($LASTEXITCODE -ne 0) { throw "Overlay manifest generation failed." }

$manifestPath = Join-Path $PSScriptRoot "data\overlay_manifest.txt"
$managedFile = Join-Path $targetRoot "V2_MANAGED_FILES.txt"

if (-not (Test-Path -LiteralPath $targetRoot)) {
    New-Item -ItemType Directory -Path $targetRoot | Out-Null
    & robocopy $sourceRoot $targetRoot /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NP /NFL /NDL `
        /XD (Join-Path $sourceRoot "tools") (Join-Path $sourceRoot "docs") (Join-Path $sourceRoot "scenarios\save games") `
        /XF "BUILD_AND_DEPLOY_V2.bat" "config.eu" "savedebug.txt" "history.txt" "sync_log.txt"
    if ($LASTEXITCODE -ge 8) { throw "Initial V2 copy failed with robocopy code $LASTEXITCODE." }
}

$newManaged = @(
    Get-Content -LiteralPath $manifestPath |
        Where-Object { $_ -and -not $_.StartsWith("#") } |
        ForEach-Object { $_.Replace("/", "\") }
)
$oldManaged = @()
if (Test-Path -LiteralPath $managedFile) {
    $oldManaged = @(Get-Content -LiteralPath $managedFile | Where-Object { $_ })
}

foreach ($relative in $oldManaged) {
    if ($relative -notin $newManaged) {
        $stale = [System.IO.Path]::GetFullPath((Join-Path $targetRoot $relative))
        if (-not $stale.StartsWith($targetRoot + [System.IO.Path]::DirectorySeparatorChar)) {
            throw "Unsafe stale-file path in managed manifest: $relative"
        }
        if (Test-Path -LiteralPath $stale -PathType Leaf) {
            Remove-Item -LiteralPath $stale -Force
        }
    }
}

foreach ($relative in $newManaged) {
    $source = Join-Path $sourceRoot $relative
    $target = Join-Path $targetRoot $relative
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "Managed source file is missing: $relative"
    }
    $targetDirectory = Split-Path -Parent $target
    if (-not (Test-Path -LiteralPath $targetDirectory)) {
        New-Item -ItemType Directory -Path $targetDirectory -Force | Out-Null
    }
    Copy-Item -LiteralPath $source -Destination $target -Force
}

$newManaged | Set-Content -LiteralPath $managedFile -Encoding ASCII

& python (Join-Path $PSScriptRoot "validate_v2.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V2 failed validation." }

Write-Host ""
Write-Host "India Mod V2 deployed and validated:"
Write-Host "  $targetRoot"
Write-Host "Managed overlay files: $($newManaged.Count)"
