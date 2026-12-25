param(
    [Parameter(Mandatory = $true)]
    [string]$RepositoryRoot,
    [string]$TargetName = "A Union Before Midnight RC Test"
)

$ErrorActionPreference = "Stop"
$repositoryRoot = [System.IO.Path]::GetFullPath($RepositoryRoot)
$config = Get-Content -LiteralPath (Join-Path $PSScriptRoot "v3_config.json") -Raw |
    ConvertFrom-Json
$modsRoot = [System.IO.Path]::GetFullPath(
    (Join-Path ([string]$config.game_root) "Mods")
)
$testRoot = [System.IO.Path]::GetFullPath((Join-Path $modsRoot $TargetName))
$extractRoot = [System.IO.Path]::GetFullPath(
    (Join-Path $repositoryRoot "dist\rc-test-extract")
)

$unsafeTestPath = (
    [System.IO.Path]::GetDirectoryName($testRoot) -ne $modsRoot -or
    [System.IO.Path]::GetFileName($testRoot) -ne $TargetName
)
if ($unsafeTestPath) {
    throw "Unsafe clean-install test path: $testRoot"
}
$unsafeExtractPath = (
    -not $extractRoot.StartsWith(
        $repositoryRoot + [System.IO.Path]::DirectorySeparatorChar
    ) -or
    [System.IO.Path]::GetFileName($extractRoot) -ne "rc-test-extract"
)
if ($unsafeExtractPath) {
    throw "Unsafe release-extraction path: $extractRoot"
}

if (Test-Path -LiteralPath $testRoot -PathType Container) {
    Remove-Item -LiteralPath $testRoot -Recurse -Force
}
if (Test-Path -LiteralPath $extractRoot -PathType Container) {
    Remove-Item -LiteralPath $extractRoot -Recurse -Force
}

Write-Host "Removed temporary release-test installation and extraction."
