---
name: frontline-unreal-quality
description: "Quality gates for FRONTLINE on Unreal Engine 5.9: Python/source contracts, actual C++ Editor compile, Unreal automation, PIE review, Android packaging, physical-device gameplay and persistence/performance evidence."
---

# FRONTLINE Unreal Quality

This skill is the Unreal-specific quality contract for FRONTLINE. It replaces the legacy Godot-only quality notes for this project.

## 1. Evidence states

Always record each gate separately:
- Source changed.
- Static/source contract passed.
- UnrealHeaderTool and UnrealBuildTool completed.
- FRONTLINEEditor compiled.
- Project opened in Unreal Editor.
- PIE or test-map behavior exercised.
- Approved assets imported and inspected as UAssets.
- Android Development APK cooked and packaged.
- APK installed and launched on a physical Android device.
- Gameplay, save/reload, touch controls and sustained performance verified.

Never infer a later state from an earlier one.

## 2. Source preflight

- Read AGENTS.md, router, unreal-cpp-gameplay and the relevant specialist skill.
- Run the narrow Python contract tests for changed systems.
- Check git diff, whitespace, generated header ordering, local includes, reflected pointer ownership and Build.cs dependencies.
- Review workflow logs and identify the earliest exception; do not mistake a downstream missing artifact for the root cause.
- Keep the art branch and game-code branch separate until the asset import gate is approved.

A passing source contract is useful but does not compile C++.

## 3. Real Unreal Editor compile

With Unreal Engine 5.9 installed:
- Close Unreal Editor and Live Coding before a clean command-line build.
- Generate project files only when required by the installed engine/toolchain.
- Compile the FRONTLINEEditor Win64 Development target using the project's Verify-Phase6.ps1 helper or the matching Engine/Build/BatchFiles/Build.bat command.
- Confirm the exact project path, engine root, target, configuration, final exit code and log.
- Treat UHT errors, C++ diagnostics and warnings-as-errors as failures.
- Rebuild after fixes; do not rely on an earlier cached success.
- The Editor target compile does not prove Android compilation or packaging.

## 4. Unreal runtime and content integration

- Open Unreal/FRONTLINE.uproject in Unreal 5.9.
- Confirm the project loads without missing modules, missing assets or startup crashes.
- Import only assets that passed geometry, visual silhouette, dimension, GLB/PBR and license gates.
- Verify pivots, scale, material slots, collision, LODs, bounds, naming and RTS camera readability after import.
- Run a controlled test map/PIE sequence for the changed system.
- Check Output Log for errors, warnings, invalid objects and failed references.
- Use Unreal Automation Tests for repeatable logic and functional tests/test maps for world behavior. Confirm the intended tests actually ran.

## 5. Android package and device acceptance

- Use the repository's pinned UE 5.9 Android SDK/NDK/CMake/JDK matrix and verify Turnkey/SDK paths before packaging.
- Package only at a milestone with an integrated playable slice; do not create an APK for every art iteration.
- Produce a Development APK first for QA; keep Shipping for release validation.
- Install the produced APK on a physical Android device and record the package/build identifier and device.
- Test landscape orientation, touch selection/drag/pinch, camera/minimap, contextual commands, readable UI, a complete match, victory/defeat, results and return to menu.
- Save, close the app fully, relaunch, load and verify that the same state is restored.
- Test thermal behavior, memory growth, frame-time median/p95 and input latency in a repeatable scenario. Do not announce a fixed FPS target until measured on the target device.

## 6. Artifact and reporting discipline

For every milestone record:
- branch and commit SHA;
- workflow/run URL where applicable;
- engine version and target;
- logs and test reports;
- generated artifact names and expiry;
- exact passed/failed/pending gates;
- any visual review performed and who/what reviewed it;
- what still needs local Editor or Android evidence.

No workflow green check can claim human visual approval. No APK export alone proves the game works.

## Release gate

A final FRONTLINE candidate is accepted only after:
1. Unreal 5.9 Editor C++ compiles cleanly.
2. Approved art is imported and runtime references resolve.
3. Required systems and all target operations can be played through.
4. A real Android APK installs and launches.
5. Touch/UI, performance, save/reload and full match completion are tested on device.
6. All project sources, docs and accepted build evidence are synchronized to GitHub.
