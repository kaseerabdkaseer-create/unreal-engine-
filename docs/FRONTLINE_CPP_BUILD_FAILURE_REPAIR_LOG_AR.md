# FRONTLINE Unreal C++ Compile Repair Log

**Date:** 31 December 2026  
**Project:** Unreal Engine 5.9 / FRONTLINE  
**Original failing compile:** [Run 52741381238](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52741381238)  
**Game branch:** feature/air-domain-wraith-flight

## Initial verified failure

The real FRONTLINEEditor build reached UnrealBuildTool compilation and failed on six source diagnostics. This was an actual Editor compile failure, not a timeout:

1. PlayerController used FFrontlineBuildingPlan::Footprint although the declared field is FootprintCells.
2. PlayerController compared ETouchType against an unsupported Canceled enumerator.
3. ResearchSubsystem referenced ResearchPointsPerLabSecond through a namespace even though it is a private static class member of UFrontlineResearchSubsystem.
4. SaveSubsystem attempted to spawn a saved Surveyor at an undeclared UnitRestoreLocation rather than the transform stored in FFrontlineSavedUnit::Location.
5. SurveyorUnit declared an AFrontlineEconomySubsystem pointer although the actual subsystem type is UFrontlineEconomySubsystem.
6. Unit constructor used a local FObjectFinder named BlockoutMesh, shadowing the AFrontlineUnit member and triggering -Wshadow under warnings-as-errors.

## Source corrections applied

- Plan.Footprint → Plan.FootprintCells.
- Touch-release branch now tests the supported ETouchType::Ended value; no unsupported Canceled enum remains.
- Research rate calculation uses the class member ResearchPointsPerLabSecond from within the class method.
- Surveyor restore uses Record.Location, the same saved actor location recorded by SaveCurrentGame.
- Economy pointer uses UFrontlineEconomySubsystem.
- Local FObjectFinder renamed DefaultBlockoutAsset; member BlockoutMesh remains the stored asset pointer.

## Regression guard

Added tests/test_frontline_cpp_source_regressions.py and included it in unreal-scaffold-check.yml. It checks these exact source contracts. The test is source-level only and does not replace UHT, UnrealBuildTool or FRONTLINEEditor compilation.

## Required next verification

1. Confirm the new Python source-contract workflow passes.
2. On the Windows laptop with Unreal 5.9 installed, close the Editor and run the project's Verify-Phase6.ps1 helper for FRONTLINEEditor Win64 Development.
3. If any new errors surface, inspect full compiler context and fix them by meaning, not mass text replacement.
4. Open the project in Editor and run focused PIE/automation tests.
5. Android packaging and physical-device validation remain later, separate gates.

## Status at document creation

**Source corrections applied; Unreal C++ compile not yet re-run.** Do not call these fixes compiled until the real FRONTLINEEditor build passes.
