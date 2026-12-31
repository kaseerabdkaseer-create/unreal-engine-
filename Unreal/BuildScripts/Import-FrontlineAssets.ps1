[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$AssetRoot,
    [string]$EngineRoot = $env:UE_5_9_ROOT
)
$ErrorActionPreference = "Stop"
$RepoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot "..\.."))
$ProjectPath = Join-Path $RepoRoot "Unreal\FRONTLINE.uproject"
$ImporterPath = Join-Path $RepoRoot "Unreal\BuildScripts\import_frontline_glb_assets.py"

if (-not (Test-Path -LiteralPath $ProjectPath -PathType Leaf)) { throw "FRONTLINE.uproject was not found: $ProjectPath" }
if (-not (Test-Path -LiteralPath $ImporterPath -PathType Leaf)) { throw "Unreal GLB importer was not found: $ImporterPath" }
if (-not (Test-Path -LiteralPath $AssetRoot -PathType Container)) { throw "AssetRoot folder was not found: $AssetRoot" }
$AssetRoot = [System.IO.Path]::GetFullPath((Resolve-Path -LiteralPath $AssetRoot).Path)

function Resolve-FrontlineAssetPath {
    param([Parameter(Mandatory = $true)][string]$RelativePath)
    if ([System.IO.Path]::IsPathRooted($RelativePath)) { throw "Asset paths must be relative: $RelativePath" }
    $PlatformPath = $RelativePath.Replace("/", [System.IO.Path]::DirectorySeparatorChar)
    $FullPath = [System.IO.Path]::GetFullPath((Join-Path $AssetRoot $PlatformPath))
    $RootPrefix = $AssetRoot.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
    if (-not $FullPath.StartsWith($RootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Asset path escapes the package folder: $RelativePath"
    }
    return $FullPath
}

$ManifestPath = @("asset-manifest.json", "preview-manifest.json") |
    ForEach-Object { Join-Path $AssetRoot $_ } |
    Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } |
    Select-Object -First 1
if (-not $ManifestPath) { throw "Expected asset-manifest.json or preview-manifest.json inside AssetRoot." }
$Manifest = Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json
$Assets = @($Manifest.assets)
if ($Assets.Count -ne 64) { throw "Expected exactly 64 assets; found $($Assets.Count)." }

$ExpectedCounts = @{ building = 47; vehicle = 8; environment = 9 }
foreach ($Category in $ExpectedCounts.Keys) {
    $ActualCount = @($Assets | Where-Object { $_.type -eq $Category }).Count
    if ($ActualCount -ne $ExpectedCounts[$Category]) {
        throw "Expected $($ExpectedCounts[$Category]) $Category assets; found $ActualCount."
    }
}
foreach ($Asset in $Assets) {
    $ModelRelativePath = if ($Asset.file) { [string]$Asset.file } else { [string]$Asset.glb }
    if ([string]::IsNullOrWhiteSpace($ModelRelativePath) -or [string]::IsNullOrWhiteSpace([string]$Asset.preview)) {
        throw "Asset record '$($Asset.name)' is missing its GLB or preview path."
    }
    $ModelPath = Resolve-FrontlineAssetPath -RelativePath $ModelRelativePath
    $PreviewPath = Resolve-FrontlineAssetPath -RelativePath ([string]$Asset.preview)
    if (-not (Test-Path -LiteralPath $ModelPath -PathType Leaf) -or (Get-Item -LiteralPath $ModelPath).Length -le 1000) { throw "Missing or incomplete GLB: $ModelPath" }
    if (-not (Test-Path -LiteralPath $PreviewPath -PathType Leaf) -or (Get-Item -LiteralPath $PreviewPath).Length -le 1000) { throw "Missing or incomplete PNG: $PreviewPath" }
    if ([IO.Path]::GetExtension($ModelPath) -ne ".glb" -or [IO.Path]::GetExtension($PreviewPath) -ne ".png") { throw "Unexpected source extensions for $($Asset.name)." }
}

if ([string]::IsNullOrWhiteSpace($EngineRoot)) {
    $Candidates = @(
        (Join-Path $env:ProgramFiles "Epic Games\UE_5.9"),
        "D:\Epic Games\UE_5.9",
        "C:\Epic Games\UE_5.9"
    )
    $EngineRoot = $Candidates | Where-Object {
        Test-Path -LiteralPath (Join-Path $_ "Engine\Binaries\Win64\UnrealEditor-Cmd.exe")
    } | Select-Object -First 1
}
if ([string]::IsNullOrWhiteSpace($EngineRoot)) { throw "Unreal Engine 5.9 not found. Set UE_5_9_ROOT or pass -EngineRoot." }

$EngineRoot = [System.IO.Path]::GetFullPath($EngineRoot)
$BuildVersionPath = Join-Path $EngineRoot "Engine\Build\Build.version"
$EditorCmd = Join-Path $EngineRoot "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
if (-not (Test-Path -LiteralPath $EditorCmd -PathType Leaf)) { throw "UnrealEditor-Cmd.exe was not found: $EditorCmd" }
if (Test-Path -LiteralPath $BuildVersionPath -PathType Leaf) {
    $Version = Get-Content -LiteralPath $BuildVersionPath -Raw | ConvertFrom-Json
    if ($Version.MajorVersion -ne 5 -or $Version.MinorVersion -ne 9) { throw "Expected Unreal Engine 5.9; found $($Version.MajorVersion).$($Version.MinorVersion)." }
}
$RunningEditor = @(Get-Process -Name "UnrealEditor", "UnrealEditor-Cmd" -ErrorAction SilentlyContinue)
if ($RunningEditor.Count -gt 0) { throw "Close Unreal Editor and UnrealEditor-Cmd before import. Save your work first." }

$LogDirectory = Join-Path $RepoRoot "Unreal\Saved\Logs"
New-Item -ItemType Directory -Path $LogDirectory -Force | Out-Null
$ConsoleLog = Join-Path $LogDirectory "FrontlineLocalAssetImport-console.log"
$UnrealLog = Join-Path $LogDirectory "FrontlineLocalAssetImport.log"
Write-Host "FRONTLINE local import: 64 assets (47 buildings, 8 units, 9 environment)" -ForegroundColor Cyan
Write-Host "Manifest: $([System.IO.Path]::GetFileName($ManifestPath))"
Write-Host "Engine: $EngineRoot"
Write-Host "This is a local content import, not an APK build."

$PreviousAssetRoot = $env:FRONTLINE_ASSET_ROOT
try {
    $env:FRONTLINE_ASSET_ROOT = $AssetRoot
    $Arguments = @(
        $ProjectPath, "-unattended", "-nop4", "-nosplash", "-NullRHI",
        "-stdout", "-FullStdOutLogOutput",
        "-ExecutePythonScript=$ImporterPath",
        "-abslog=$UnrealLog"
    )
    & $EditorCmd @Arguments 2>&1 | Tee-Object -FilePath $ConsoleLog
    $BuildExitCode = $LASTEXITCODE
}
finally {
    $env:FRONTLINE_ASSET_ROOT = $PreviousAssetRoot
}
if ($BuildExitCode -ne 0) { throw "Unreal asset import failed with exit code $BuildExitCode. Inspect $ConsoleLog and $UnrealLog." }

$LogText = ""
foreach ($LogPath in @($ConsoleLog, $UnrealLog)) {
    if (Test-Path -LiteralPath $LogPath -PathType Leaf) {
        $LogText += [Environment]::NewLine + (Get-Content -LiteralPath $LogPath -Raw)
    }
}
foreach ($Marker in @("FRONTLINE_GLTF_IMPORT=PASS", "FRONTLINE_IMPORT_COUNT=64", "FRONTLINE_PREVIEW_COUNT=64")) {
    if (-not $LogText.Contains($Marker)) { throw "Import completed without verification marker $Marker. Inspect logs." }
}
Write-Host ""
Write-Host "FRONTLINE_LOCAL_IMPORT=PASS" -ForegroundColor Green
Write-Host "Imported 64 Static Meshes and 64 preview textures."
Write-Host "Unreal content: $RepoRoot\Unreal\Content\FRONTLINE"
Write-Host "Logs: $ConsoleLog"
