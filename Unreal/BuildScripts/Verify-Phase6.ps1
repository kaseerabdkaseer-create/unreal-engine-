[CmdletBinding()]
param(
    [string]$EngineRoot = $env:UE_5_9_ROOT,
    [switch]$BuildAndroid
)

$ErrorActionPreference = "Stop"

$ProjectPath = [System.IO.Path]::GetFullPath(
    (Join-Path $PSScriptRoot "..\FRONTLINE.uproject")
)
$RepoRoot = [System.IO.Path]::GetFullPath(
    (Join-Path $PSScriptRoot "..\..")
)

if (-not (Test-Path -LiteralPath $ProjectPath -PathType Leaf)) {
    throw "FRONTLINE.uproject was not found: $ProjectPath"
}

if ([string]::IsNullOrWhiteSpace($EngineRoot)) {
    $Candidates = @(
        (Join-Path $env:ProgramFiles "Epic Games\UE_5.9"),
        "D:\Epic Games\UE_5.9",
        "C:\Epic Games\UE_5.9"
    )
    $EngineRoot = $Candidates | Where-Object {
        Test-Path -LiteralPath (Join-Path $_ "Engine\Build\BatchFiles\Build.bat")
    } | Select-Object -First 1
}

if ([string]::IsNullOrWhiteSpace($EngineRoot)) {
    throw "Unreal Engine 5.9 was not found. Set UE_5_9_ROOT or pass -EngineRoot."
}

$EngineRoot = [System.IO.Path]::GetFullPath($EngineRoot)
$BuildBat = Join-Path $EngineRoot "Engine\Build\BatchFiles\Build.bat"
$BuildVersionPath = Join-Path $EngineRoot "Engine\Build\Build.version"

if (-not (Test-Path -LiteralPath $BuildBat -PathType Leaf)) {
    throw "Build.bat was not found under EngineRoot: $BuildBat"
}

if (Test-Path -LiteralPath $BuildVersionPath -PathType Leaf) {
    $Version = Get-Content -LiteralPath $BuildVersionPath -Raw | ConvertFrom-Json
    if ($Version.MajorVersion -ne 5 -or $Version.MinorVersion -ne 9) {
        throw "Expected Unreal Engine 5.9; found $($Version.MajorVersion).$($Version.MinorVersion)."
    }
}

function Invoke-FrontlineBuild {
    param(
        [Parameter(Mandatory = $true)][string]$Target,
        [Parameter(Mandatory = $true)][string]$Platform
    )

    Write-Host ""
    Write-Host "=== Building $Target ($Platform Development) ===" -ForegroundColor Cyan

    $BuildArguments = @(
        $Target,
        $Platform,
        "Development",
        "-Project=$ProjectPath",
        "-WaitMutex",
        "-NoHotReloadFromIDE",
        "-NoUBTMakefiles"
    )

    & $BuildBat @BuildArguments
    if ($LASTEXITCODE -ne 0) {
        throw "Build failed for $Target ($Platform). UnrealBuildTool exit code: $LASTEXITCODE"
    }

    Write-Host "PASS: $Target ($Platform)" -ForegroundColor Green
}

Push-Location $RepoRoot
try {
    # The Win64 Editor target compiles the full FRONTLINE runtime module.
    Invoke-FrontlineBuild -Target "FRONTLINEEditor" -Platform "Win64"

    if ($BuildAndroid) {
        Invoke-FrontlineBuild -Target "FRONTLINE" -Platform "Android"
    }
}
finally {
    Pop-Location
}

Write-Host ""
Write-Host "Build verification completed successfully." -ForegroundColor Green
Write-Host "This compiles the selected targets; it does not cook/package an APK or run an in-game Phase 6 playtest."
