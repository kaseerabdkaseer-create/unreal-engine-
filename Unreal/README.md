# FRONTLINE — Unreal Engine 5.9

This is the isolated Unreal project for FRONTLINE. The legacy Godot project at the repository root remains separate and is not copied into this project.

## Implemented systems

- RTS camera, touch/desktop selection, multi-unit orders, formations and queued waypoints.
- Ground and air movement domains, including the Wraith VTOL reconnaissance aircraft and Hangar parking/fuel service.
- Base construction, resource economy, production queues, research, upgrades and rival AI.
- Separate player/rival Fog of War and Relay control.
- Five operation profiles, Command Hub win/loss/draw conditions, timeout scoring, frozen result snapshots, career records and local save/load.
- Original Blender asset pipeline and environment assets.

## Phase 6 — objectives and match results

The source implementation includes all five operation profiles, difficulty modifiers, Relay capture/contest rules, timeout scoring for both teams, final-result freezing, result HUD, and Save schema v17 persistence. The contract tests are in `tests/test_rts_objective_contract.py` and are part of `.github/workflows/unreal-scaffold-check.yml`.

## Local Unreal 5.9 compile check

From the repository root on Windows with Unreal Engine 5.9 installed:

```powershell
powershell -ExecutionPolicy Bypass -File .\Unreal\BuildScripts\Verify-Phase6.ps1
```

Set `UE_5_9_ROOT` or pass `-EngineRoot` when Unreal Engine is installed in a non-standard location. Add `-BuildAndroid` to compile the Android target; Android SDK/NDK configuration is required for that target.

The script compiles the Win64 Editor target (which compiles the FRONTLINE runtime module). It does not cook/package an APK or run a gameplay test.

## Phase 7 — General, research and career

The General panel includes rank promotion, Command Points, Supply Convoy, three General abilities and a scrollable research section. A completed powered Research Lab generates Research Points for two-level Armor, Optics and Logistics tracks. These tracks affect friendly-unit resilience, friendly sensor range and friendly Surveyor gathering. The deployment screen displays the five latest local career records. Save schema v18 persists player research progression; saves before v18 reset only the new research tracks to safe defaults.

The source contract test is tests/test_rts_research_contract.py, run by GitHub Actions. Latest successful source-contract run: 52229855637 (11 research contract tests passed). This is not a full Unreal Engine compile. The Unreal 5.9.0 BuildTool smoke also passed in run 52230422371 and produced UnrealBuildTool.dll; this is not yet a FRONTLINE module or Android target compile.

## Verification status

- GitHub Source Contract checks pass for the current source implementation.
- A full Unreal Engine 5.9 compile has not yet been confirmed.
- In-Editor operation playtests, result/save-load runtime verification and physical Android testing remain outstanding.
- Do not treat this branch as a final playable release until those runtime gates pass.

All new FRONTLINE Unreal gameplay code and assets belong under this `Unreal/` directory.


## Cloud Unreal 5.9 Android build pipeline — 28 December 2026

- Added `.github/workflows/frontline-android-build.yml` to install the UE 5.9 Android toolchain and compile the actual `FRONTLINE Android Development` target on a GitHub-hosted runner.
- Toolchain versions follow the Unreal 5.9 source setup script: Android API 36, Build Tools 36.1.0, NDK 27.2.12479018 and CMake 3.22.1.
- The intended compile gate is the FRONTLINE C++ game target, not only UnrealBuildTool. The workflow must complete successfully before this repository can claim an Android C++ compile.
- Current status: workflow registered, but no FRONTLINE Android build result has been reported yet. APK packaging, runtime launch, save/load validation and physical Android testing remain separate acceptance gates.
