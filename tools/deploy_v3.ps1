param(
    [switch]$SkipValidation
)

$ErrorActionPreference = "Stop"
$sourceRoot = Split-Path -Parent $PSScriptRoot
$config = Get-Content -LiteralPath (Join-Path $PSScriptRoot "v3_config.json") -Raw | ConvertFrom-Json
$baseMod = [System.IO.Path]::GetFullPath([string]$config.baseline_mod)
$targetRoot = [System.IO.Path]::GetFullPath([string]$config.deployment_mod)
$expectedParent = [System.IO.Path]::GetFullPath((Join-Path ([string]$config.game_root) "Mods"))

if ([System.IO.Path]::GetDirectoryName($targetRoot) -ne $expectedParent) {
    throw "Refusing deployment outside the configured Darkest Hour Mods folder: $targetRoot"
}
if ([System.IO.Path]::GetFileName($targetRoot) -ne "India Mod V3") {
    throw "Refusing deployment to unexpected mod name: $targetRoot"
}

if (-not $SkipValidation) {
    & python (Join-Path $PSScriptRoot "apply_v33_force_safety.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 force-queue safety generation failed." }
    & python (Join-Path $PSScriptRoot "apply_v31_balance.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 economy generation failed." }
    & python (Join-Path $PSScriptRoot "apply_v341_research_budget.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 research-budget generation failed." }
    & python (Join-Path $PSScriptRoot "apply_v33_construction_caps.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 construction-cap generation failed." }
    & python (Join-Path $PSScriptRoot "apply_india_unit_names.py")
    if ($LASTEXITCODE -ne 0) { throw "India unit-name generation failed." }
    & python (Join-Path $PSScriptRoot "apply_india_province_overrides.py")
    if ($LASTEXITCODE -ne 0) { throw "India province-override generation failed." }
    & python (Join-Path $PSScriptRoot "generate_india_visuals.py")
    if ($LASTEXITCODE -ne 0) { throw "India visual generation failed." }
    & python (Join-Path $PSScriptRoot "build_province_registry.py")
    if ($LASTEXITCODE -ne 0) { throw "Province registry build failed." }
    & python (Join-Path $PSScriptRoot "audit_event_decisions.py")
    if ($LASTEXITCODE -ne 0) { throw "Event/decision classification audit failed." }
    & python (Join-Path $PSScriptRoot "validate_v3.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 validation failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "analyze_balance.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 industrial balance gate failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "analyze_economy.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 economy gate failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "analyze_research_budget.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 research-budget gate failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "analyze_force_plan.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 force-plan gate failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "analyze_construction_caps.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 construction-cap gate failed; nothing was deployed." }
    & python (Join-Path $PSScriptRoot "simulate_prewar_v3.py")
    if ($LASTEXITCODE -ne 0) { throw "V3 prewar simulation failed; nothing was deployed." }
}

& python (Join-Path $PSScriptRoot "generate_overlay_manifest.py")
if ($LASTEXITCODE -ne 0) { throw "Overlay manifest generation failed." }

$manifestPath = Join-Path $PSScriptRoot "data\overlay_manifest.txt"
$managedFile = Join-Path $targetRoot "V3_MANAGED_FILES.txt"

if (-not (Test-Path -LiteralPath $targetRoot)) {
    New-Item -ItemType Directory -Path $targetRoot | Out-Null
    & robocopy $sourceRoot $targetRoot /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NP /NFL /NDL `
        /XD (Join-Path $sourceRoot "tools") (Join-Path $sourceRoot "docs") (Join-Path $sourceRoot "scenarios\save games") `
        /XF "BUILD_AND_DEPLOY_V3.bat" "config.eu" "savedebug.txt" "history.txt" "sync_log.txt" `
            "india_v2_*.bmp" "propaganda_IND_V2.bmp"
    if ($LASTEXITCODE -ge 8) { throw "Initial V3 copy failed with robocopy code $LASTEXITCODE." }
}

$saveDirectory = Join-Path $targetRoot "scenarios\save games"
if (-not (Test-Path -LiteralPath $saveDirectory)) {
    New-Item -ItemType Directory -Path $saveDirectory -Force | Out-Null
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
        $foundation = [System.IO.Path]::GetFullPath((Join-Path $baseMod $relative))
        if (Test-Path -LiteralPath $foundation -PathType Leaf) {
            $staleDirectory = Split-Path -Parent $stale
            if (-not (Test-Path -LiteralPath $staleDirectory)) {
                New-Item -ItemType Directory -Path $staleDirectory -Force | Out-Null
            }
            Copy-Item -LiteralPath $foundation -Destination $stale -Force
        } elseif (Test-Path -LiteralPath $stale -PathType Leaf) {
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

& python (Join-Path $PSScriptRoot "validate_v3.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed validation." }
& python (Join-Path $PSScriptRoot "analyze_economy.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed the economy gate." }
& python (Join-Path $PSScriptRoot "analyze_research_budget.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed the research-budget gate." }
& python (Join-Path $PSScriptRoot "analyze_balance.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed the industrial balance gate." }
& python (Join-Path $PSScriptRoot "analyze_force_plan.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed the force-plan gate." }
& python (Join-Path $PSScriptRoot "analyze_construction_caps.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed the construction-cap gate." }
& python (Join-Path $PSScriptRoot "simulate_prewar_v3.py") --root $targetRoot
if ($LASTEXITCODE -ne 0) { throw "Deployed V3 failed the prewar simulation." }

Write-Host ""
Write-Host "India Mod V3 deployed and validated:"
Write-Host "  $targetRoot"
Write-Host "Managed overlay files: $($newManaged.Count)"
