param(
    [Parameter(Mandatory = $true)]
    [string]$RepositoryRoot
)

$ErrorActionPreference = "Stop"
$sourceRoot = [System.IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$repositoryRoot = [System.IO.Path]::GetFullPath($RepositoryRoot)
$modRoot = [System.IO.Path]::GetFullPath((Join-Path $repositoryRoot "mod"))
$manifestPath = Join-Path $PSScriptRoot "data\overlay_manifest.txt"
$publicManifestPath = Join-Path $repositoryRoot "installer\manifest.txt"

function Assert-ChildPath {
    param(
        [string]$Root,
        [string]$Relative
    )

    $resolvedRoot = [System.IO.Path]::GetFullPath($Root)
    $resolved = [System.IO.Path]::GetFullPath((Join-Path $resolvedRoot $Relative))
    if (-not $resolved.StartsWith($resolvedRoot + [System.IO.Path]::DirectorySeparatorChar)) {
        throw "Unsafe path: $Relative"
    }
    return $resolved
}

if (-not (Test-Path -LiteralPath (Join-Path $repositoryRoot ".git") -PathType Container)) {
    throw "The public repository root is not a Git checkout: $repositoryRoot"
}
if (-not (Test-Path -LiteralPath $modRoot -PathType Container)) {
    throw "The public mod overlay is missing: $modRoot"
}

$newManaged = @(
    Get-Content -LiteralPath $manifestPath |
        Where-Object { $_ -and -not $_.StartsWith("#") }
)
$oldManaged = @(
    Get-Content -LiteralPath $publicManifestPath |
        Where-Object { $_ -and -not $_.StartsWith("#") }
)

foreach ($relative in $oldManaged) {
    if ($relative -in $newManaged) {
        continue
    }
    $stale = Assert-ChildPath $modRoot $relative
    if (Test-Path -LiteralPath $stale -PathType Leaf) {
        Remove-Item -LiteralPath $stale -Force
    }
}

foreach ($relative in $newManaged) {
    $source = Assert-ChildPath $sourceRoot $relative
    $target = Assert-ChildPath $modRoot $relative
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "Managed source file is missing: $relative"
    }
    $targetDirectory = Split-Path -Parent $target
    if (-not (Test-Path -LiteralPath $targetDirectory -PathType Container)) {
        New-Item -ItemType Directory -Path $targetDirectory -Force | Out-Null
    }
    Copy-Item -LiteralPath $source -Destination $target -Force
}

$artifacts = @{
    "docs\ART_AND_RESEARCH_CREDITS_V3.2.md" = "docs\ART_AND_RESEARCH_CREDITS.md"
    "docs\V3_DESIGN.md" = "docs\DESIGN.md"
    "docs\EVENT_AND_DECISION_DESIGN.md" = "docs\EVENT_AND_DECISION_DESIGN.md"
    "docs\event_decision_audit.csv" = "docs\event_decision_audit.csv"
    "tools\data\india_historical_traits.csv" = "docs\india_historical_traits.csv"
    "tools\data\personnel_art_manifest.csv" = "docs\personnel_art_manifest.csv"
    "tools\data\v32_art_manifest.csv" = "docs\art_manifest.csv"
    "docs\FORUM_RELEASE_AUDIT.md" = "docs\FORUM_RELEASE_AUDIT.md"
    "tools\data\v32_event_preview.png" = "assets\event-gallery.png"
    "tools\data\v32_tech_preview.png" = "assets\tech-teams-gallery.png"
    "tools\data\v32_personnel_preview.png" = "assets\leaders-gallery.png"
    "tools\data\india_sprite_preview_v32.png" = "assets\sprite-comparison.png"
}
foreach ($sourceRelative in $artifacts.Keys) {
    $source = Assert-ChildPath $sourceRoot $sourceRelative
    $target = Assert-ChildPath $repositoryRoot $artifacts[$sourceRelative]
    $targetDirectory = Split-Path -Parent $target
    if (-not (Test-Path -LiteralPath $targetDirectory -PathType Container)) {
        New-Item -ItemType Directory -Path $targetDirectory -Force | Out-Null
    }
    Copy-Item -LiteralPath $source -Destination $target -Force
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllLines($publicManifestPath, $newManaged, $utf8NoBom)

& node (Join-Path $PSScriptRoot "normalize_public_eol.js") $repositoryRoot
if ($LASTEXITCODE -ne 0) {
    throw "Could not preserve the public repository's tracked line endings."
}

Write-Host "Synced $($newManaged.Count) overlay files and $($artifacts.Count) release artifacts."
