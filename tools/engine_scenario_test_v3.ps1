param(
    [int]$FrontEndWaitSeconds = 80,
    [int]$ScenarioWaitSeconds = 90,
    [ValidateRange(0, 1800)]
    [int]$ProgressSeconds = 0,
    [ValidateSet(1, 2, 3)]
    [int]$ProgressChoice = 2,
    [ValidateSet("IND", "NZL", "BHU")]
    [string]$TestCountry = "IND"
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class IndiaV3Mouse {
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr window);
    [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr window, int command);
    [DllImport("user32.dll")] public static extern void keybd_event(
        byte key, byte scan, uint flags, UIntPtr extra
    );
    [DllImport("user32.dll")] public static extern void mouse_event(
        uint flags, uint dx, uint dy, uint data, UIntPtr extra
    );
    public static bool Activate(IntPtr window) {
        ShowWindowAsync(window, 9);
        BringWindowToTop(window);
        return SetForegroundWindow(window);
    }
    public static void Click(int x, int y) {
        SetCursorPos(x, y);
        mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(120);
        mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero);
    }
    public static void Key(byte key) {
        keybd_event(key, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(80);
        keybd_event(key, 0, 2, UIntPtr.Zero);
    }
}
'@
Add-Type -ReferencedAssemblies "System.Drawing.dll" -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Drawing;

public static class IndiaV3Vision {
    static bool IsButtonColor(Color color) {
        return color.R >= 115 && color.R <= 220
            && color.G >= 105 && color.G <= 210
            && color.B >= 80 && color.B <= 180
            && color.R - color.B >= 15;
    }

    static bool MostlyButtonColor(Bitmap bitmap, int left, int right, int y) {
        int matches = 0;
        for (int x = left; x <= right; x++) {
            if (IsButtonColor(bitmap.GetPixel(x, y))) matches++;
        }
        return matches >= (right - left + 1) * 9 / 10;
    }

    public static Point[] FindButtons(Bitmap bitmap) {
        var found = new List<Point>();
        int maxX = Math.Min(1100, bitmap.Width - 2);
        int maxY = Math.Min(700, bitmap.Height - 24);
        for (int y = 80; y <= maxY; y++) {
            int x = 250;
            while (x <= maxX) {
                if (!IsButtonColor(bitmap.GetPixel(x, y))) {
                    x++;
                    continue;
                }
                int left = x;
                while (x <= maxX && IsButtonColor(bitmap.GetPixel(x, y))) x++;
                int right = x - 1;
                int width = right - left + 1;
                if (width < 30 || width > 220) continue;
                if (y > 80 && MostlyButtonColor(bitmap, left, right, y - 1)) continue;
                if (!MostlyButtonColor(bitmap, left, right, y + 1)
                    || !MostlyButtonColor(bitmap, left, right, y + 2)) continue;

                int bottom = 0;
                for (int height = 12; height <= 22; height++) {
                    if (MostlyButtonColor(bitmap, left, right, y + height)) bottom = height;
                }
                if (bottom < 12) continue;
                if (!IsButtonColor(bitmap.GetPixel(left + 2, y + bottom / 2))
                    || !IsButtonColor(bitmap.GetPixel(right - 2, y + bottom / 2))) continue;
                found.Add(new Point((left + right) / 2, y + bottom / 2));
            }
        }
        return found.ToArray();
    }
}
'@

function Clear-VisibleDialogButtons {
    param([int]$Rounds = 8)

    $clicks = 0
    for ($round = 0; $round -lt $Rounds; $round++) {
        $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
        $bitmap = [System.Drawing.Bitmap]::new($bounds.Width, $bounds.Height)
        try {
            $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
            try {
                $graphics.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
            } finally {
                $graphics.Dispose()
            }
            $points = @([IndiaV3Vision]::FindButtons($bitmap) | Where-Object { $_.X -le 950 })
        } finally {
            $bitmap.Dispose()
        }
        if ($points.Count -eq 0) { break }

        $clusters = @()
        foreach ($point in ($points | Sort-Object Y, X)) {
            $cluster = $clusters | Where-Object { [math]::Abs($_.Y - $point.Y) -le 12 } | Select-Object -First 1
            if ($null -eq $cluster) {
                $cluster = [pscustomobject]@{ Y = $point.Y; Points = [System.Collections.ArrayList]::new() }
                $clusters += $cluster
            }
            [void]$cluster.Points.Add($point)
        }
        foreach ($cluster in $clusters) {
            $button = $cluster.Points | Sort-Object X | Select-Object -First 1
            [IndiaV3Mouse]::Click($button.X, $button.Y)
            $clicks++
            Start-Sleep -Milliseconds 250
        }
        Start-Sleep -Milliseconds 250
    }
    return $clicks
}

$sourceRoot = Split-Path -Parent $PSScriptRoot
$config = Get-Content -LiteralPath (Join-Path $PSScriptRoot "v3_config.json") -Raw | ConvertFrom-Json
$gameRoot = [System.IO.Path]::GetFullPath([string]$config.game_root)
$exe = Join-Path $gameRoot "Darkest Hour.exe"
$settings = Join-Path $gameRoot "settings.cfg"
$savedebug = Join-Path $gameRoot "savedebug.txt"
$history = Join-Path $gameRoot "history.txt"
$saveDir = [System.IO.Path]::GetFullPath((Join-Path $gameRoot "scenarios\save games"))
$deployedScenario = Join-Path ([string]$config.deployment_mod) "scenarios\1933.eug"
$outputDir = Join-Path $sourceRoot "docs\smoke-test"
$process = $null

if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { throw "Game executable not found: $exe" }
if ($FrontEndWaitSeconds -lt 60 -or $FrontEndWaitSeconds -gt 180) {
    throw "FrontEndWaitSeconds must be between 60 and 180."
}
if ($ScenarioWaitSeconds -lt 30 -or $ScenarioWaitSeconds -gt 180) {
    throw "ScenarioWaitSeconds must be between 30 and 180."
}

New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
$settingsBytes = [System.IO.File]::ReadAllBytes($settings)
$savedebugBytes = if (Test-Path -LiteralPath $savedebug) {
    [System.IO.File]::ReadAllBytes($savedebug)
} else {
    $null
}
$historyBytes = if (Test-Path -LiteralPath $history) {
    [System.IO.File]::ReadAllBytes($history)
} else {
    $null
}
$saveSnapshots = @{}
foreach ($saveName in @("autosave.eug", "oldautosave.eug", "autosave.eug.cfg")) {
    $savePath = [System.IO.Path]::GetFullPath((Join-Path $saveDir $saveName))
    if (-not $savePath.StartsWith($saveDir + [System.IO.Path]::DirectorySeparatorChar)) {
        throw "Unsafe scenario-test save path: $savePath"
    }
    if (Test-Path -LiteralPath $savePath -PathType Leaf) {
        $saveSnapshots[$saveName] = [pscustomobject]@{
            Exists = $true
            Bytes = [System.IO.File]::ReadAllBytes($savePath)
            LastWriteTimeUtc = [System.IO.File]::GetLastWriteTimeUtc($savePath)
        }
    } else {
        $saveSnapshots[$saveName] = [pscustomobject]@{
            Exists = $false
            Bytes = $null
            LastWriteTimeUtc = $null
        }
    }
}
$deployedScenarioBytes = if ($TestCountry -eq "BHU") {
    [System.IO.File]::ReadAllBytes($deployedScenario)
} else {
    $null
}

try {
    if ($TestCountry -eq "BHU") {
        $scenarioText = [System.Text.Encoding]::GetEncoding(1252).GetString($deployedScenarioBytes)
        $observerPattern = '(?m)^\s*NZL\s*=\s*\{\s*\}\s*$'
        if (-not [regex]::IsMatch($scenarioText, $observerPattern)) {
            throw "Could not expose Bhutan in the deployed scenario header."
        }
        $scenarioText = [regex]::Replace($scenarioText, $observerPattern, '  BHU        = { }', 1)
        [System.IO.File]::WriteAllText(
            $deployedScenario,
            $scenarioText,
            [System.Text.Encoding]::GetEncoding(1252)
        )
    }

    $text = [System.Text.Encoding]::ASCII.GetString($settingsBytes)
    $text = [regex]::Replace($text, '(?m)^\d+\s+# Start-up movie:', '0 # Start-up movie:')
    $text = [regex]::Replace($text, '(?m)^\d+\s+# Extra debug logs', '1 # Extra debug logs')
    $text = [regex]::Replace(
        $text,
        '(?m)^.*# Selected mod \(must be a folder into MODDIR\)\r?$',
        'India Mod V3 # Selected mod (must be a folder into MODDIR)'
    )
    [System.IO.File]::WriteAllText($settings, $text, [System.Text.Encoding]::ASCII)
    if ((Get-Content -LiteralPath $settings -Raw) -notmatch '(?m)^India Mod V3 # Selected mod') {
        throw "Scenario test failed to select India Mod V3."
    }

    $process = Start-Process -FilePath $exe -WorkingDirectory $gameRoot -PassThru
    Start-Sleep -Seconds $FrontEndWaitSeconds
    $process.Refresh()
    if ($process.HasExited) { throw "Game exited before reaching the front end." }

    # Native 1600x1024 fullscreen coordinates verified by captured V3 screenshots.
    [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
    Start-Sleep -Seconds 1
    [IndiaV3Mouse]::Click(800, 584)  # Single Player
    Start-Sleep -Seconds 5
    [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
    [IndiaV3Mouse]::Click(425, 315)  # World in Flames (1933)
    Start-Sleep -Seconds 8
    [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
    $countryX = @{ IND = 1272; NZL = 1020; BHU = 1020 }[$TestCountry]
    [IndiaV3Mouse]::Click($countryX, 228)
    Start-Sleep -Seconds 4
    [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
    [IndiaV3Mouse]::Click(1220, 848) # Start
    Start-Sleep -Seconds $ScenarioWaitSeconds
    $process.Refresh()

    if ($ProgressSeconds -gt 0) {
        [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
        Start-Sleep -Seconds 1

        if ($TestCountry -eq "IND") {
            # Clear the standard startup layers in their observed z-order.
            [IndiaV3Mouse]::Click(380, 218) # Policy briefing
            Start-Sleep -Milliseconds 800
            [IndiaV3Mouse]::Click(387, 370) # Available-decisions briefing
            Start-Sleep -Milliseconds 800
            [IndiaV3Mouse]::Click(672, 605) # Game-objective summary
            Start-Sleep -Milliseconds 800
            $choiceY = @{ 1 = 512; 2 = 535; 3 = 559 }[$ProgressChoice]
            [IndiaV3Mouse]::Click(470, $choiceY) # Lahore Accord constitutional choice
            Start-Sleep -Seconds 2
        } else {
            [void](Clear-VisibleDialogButtons -Rounds 12)
            [IndiaV3Mouse]::Click(672, 605) # Game-objective summary
            [void](Clear-VisibleDialogButtons -Rounds 6)
        }

        # F12 console: hand control to the AI so player event popups cannot halt the clock.
        [System.Windows.Forms.SendKeys]::SendWait("{F12}")
        Start-Sleep -Milliseconds 500
        [System.Windows.Forms.SendKeys]::SendWait("handsoff")
        [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
        Start-Sleep -Seconds 1

        # Max speed, then unpause.
        1..5 | ForEach-Object { [IndiaV3Mouse]::Key(0x6B); Start-Sleep -Milliseconds 120 }
        [IndiaV3Mouse]::Key(0x20)
        Start-Sleep -Seconds 3

        # Disable the standard first-run game hint, close it, and resume.
        [IndiaV3Mouse]::Click(542, 493)
        [IndiaV3Mouse]::Click(723, 469)
        [void](Clear-VisibleDialogButtons -Rounds 8)
        [IndiaV3Mouse]::Key(0x20)

        $resumeCount = 0
        $progressTimer = [System.Diagnostics.Stopwatch]::StartNew()
        while ($progressTimer.Elapsed.TotalSeconds -lt $ProgressSeconds) {
            $remaining = $ProgressSeconds - $progressTimer.Elapsed.TotalSeconds
            Start-Sleep -Milliseconds ([int]([math]::Min(3000, [math]::Max(250, $remaining * 1000))))
            $process.Refresh()
            if ($process.HasExited) {
                throw "Game process exited during hands-off progression with code $($process.ExitCode)."
            }
            [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
            $resumeCount += (Clear-VisibleDialogButtons -Rounds 8)
            [IndiaV3Mouse]::Key(0x20)
        }
        $progressTimer.Stop()
        $resumeCount += (Clear-VisibleDialogButtons -Rounds 12)
        $process.Refresh()
    }

    $process.Refresh()
    if ($process.HasExited) {
        throw "Game process exited before artifact capture with code $($process.ExitCode)."
    }
    [IndiaV3Mouse]::Activate($process.MainWindowHandle) | Out-Null
    Start-Sleep -Seconds 2
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bitmap = [System.Drawing.Bitmap]::new($bounds.Width, $bounds.Height)
    try {
        $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
        try {
            $graphics.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
        } finally {
            $graphics.Dispose()
        }
        $artifactName = if ($ProgressSeconds -gt 0) { "v3-progression.png" } else { "v3-scenario-loaded.png" }
        $screenshot = Join-Path $outputDir $artifactName
        $bitmap.Save($screenshot, [System.Drawing.Imaging.ImageFormat]::Png)
    } finally {
        $bitmap.Dispose()
    }

    if (Test-Path -LiteralPath $savedebug) {
        $debugName = if ($ProgressSeconds -gt 0) {
            "savedebug.v3-progression.txt"
        } else {
            "savedebug.v3-scenario.txt"
        }
        Copy-Item -LiteralPath $savedebug -Destination (Join-Path $outputDir $debugName) -Force
    }
    if (Test-Path -LiteralPath $history) {
        $historyName = if ($ProgressSeconds -gt 0) {
            "history.v3-progression.txt"
        } else {
            "history.v3-scenario.txt"
        }
        Copy-Item -LiteralPath $history -Destination (Join-Path $outputDir $historyName) -Force
    }

    $debugText = if (Test-Path -LiteralPath $savedebug) {
        Get-Content -LiteralPath $savedebug -Raw
    } else {
        ""
    }
    $errorLines = @(
        $debugText -split "`r?`n" |
            Where-Object { $_ -match '(?i)^\s*(ERROR|CRITICAL|EXCEPTION)\b' }
    )
    $scenarioValidated = $debugText -match 'Scenario Validation \(provinces\)'
    $scenarioClean = $debugText -match 'Scenario Validation \(provinces\).*Done\. No errors found\.' -or
        $debugText -match 'Scenario Validation \(provinces\)\.\.\. Done\. No errors found\.'

    Write-Host ""
    Write-Host "Darkest Hour V3 scenario test"
    Write-Host "  Process alive after scenario wait: $(-not $process.HasExited)"
    Write-Host "  Scenario validator executed: $scenarioValidated"
    Write-Host "  Scenario validator clean: $scenarioClean"
    Write-Host "  Debug error lines: $($errorLines.Count)"
    if ($ProgressSeconds -gt 0) {
        Write-Host "  Hands-off progression seconds: $ProgressSeconds"
        Write-Host "  Observer country: $TestCountry"
        Write-Host "  Watchdog resumes: $resumeCount"
        if ($TestCountry -eq "IND") {
            Write-Host "  Constitutional choice: $ProgressChoice"
        }
    }
    Write-Host "  Screenshot: $screenshot"

    if ($process.HasExited) { throw "Game exited during scenario loading." }
    if (-not $scenarioValidated) { throw "Scenario validation marker was not written; UI automation did not reach Start." }
    if (-not $scenarioClean) { throw "Darkest Hour did not report a clean scenario province validation." }
    if ($errorLines.Count -gt 0) {
        $errorLines | ForEach-Object { Write-Host "  $_" }
        throw "Darkest Hour logged errors while loading the V3 scenario."
    }
} finally {
    if ($null -ne $process -and -not $process.HasExited) {
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
        $process.WaitForExit(10000) | Out-Null
    }
    Start-Sleep -Seconds 2
    [System.IO.File]::WriteAllBytes($settings, $settingsBytes)
    if ($null -ne $savedebugBytes) {
        [System.IO.File]::WriteAllBytes($savedebug, $savedebugBytes)
    }
    if ($null -ne $historyBytes) {
        [System.IO.File]::WriteAllBytes($history, $historyBytes)
    }
    foreach ($saveName in $saveSnapshots.Keys) {
        $savePath = [System.IO.Path]::GetFullPath((Join-Path $saveDir $saveName))
        $snapshot = $saveSnapshots[$saveName]
        if ($snapshot.Exists) {
            [System.IO.File]::WriteAllBytes($savePath, $snapshot.Bytes)
            [System.IO.File]::SetLastWriteTimeUtc(
                $savePath,
                $snapshot.LastWriteTimeUtc
            )
        } elseif (Test-Path -LiteralPath $savePath -PathType Leaf) {
            [System.IO.File]::Delete($savePath)
        }
    }
    if ($null -ne $deployedScenarioBytes) {
        [System.IO.File]::WriteAllBytes($deployedScenario, $deployedScenarioBytes)
    }
}
