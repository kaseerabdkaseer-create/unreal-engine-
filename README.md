# Unreal — FRONTLINE

An independent Unreal Engine 5.9 / C++ project for the Android-first FRONTLINE real-time strategy game.

## Project location

Open `Unreal/FRONTLINE.uproject` in Unreal Engine 5.9. The original source project was separated into this repository so Unreal work, Blender tools, assets, documentation and CI checks are no longer mixed with the earlier Godot project.

## Included

- Unreal Engine 5.9 project descriptor, Android configuration and C++ runtime module.
- RTS camera, touch/mouse selection and commands, units, buildings, construction, production, economy, market, logistics, objectives, rival systems, fog of war, HUD and local saving source.
- Blender headless generator for 19 original building, vehicle and resource models, with editable .blend files and preview images generated as a GitHub Actions artifact.
- A GLB-to-Unreal Interchange import script.
- CC0 environment models and project branding assets with a licence register.
- Project-specific design, gameplay, architecture, art-direction and production documentation.
- Unreal and Blender CI checks.

## Current verification status

The repository contains Unreal source and asset-generation tools. It is **not yet a verified playable Unreal build**:

- The Unreal game module has not yet been compiled against a complete Unreal Engine 5.9 installation.
- The Unreal Editor Interchange import has not yet been run in a complete Editor environment.
- Runtime play, physical Android touch/performance testing and APK packaging are still pending.
- Blender's upgraded 256px base-colour, roughness and normal-map pipeline must pass its new CI validation before its generated models are treated as verified.

Source-contract and runner-preflight checks are useful but do not replace a full engine compile, Editor launch, device test or APK.

## Build and asset workflow

1. Read `docs/ANDROID_ONLY_GAMEPLAY_MASTER_PLAN.md` and `docs/UNREAL_IMPLEMENTATION_STATUS.md`.
2. Run **FRONTLINE Blender Asset Pipeline** in GitHub Actions to generate the original GLB, editable Blender and preview package.
3. Download the `frontline-original-blender-assets` artifact.
4. Import it from the Unreal Editor Python environment using `Unreal/BuildScripts/import_frontline_glb_assets.py`.
5. Compile and launch the project in Unreal Engine 5.9, then complete Android device QA before publishing an APK.

## Platform direction

Android ARM64, landscape, touch-first, single-player offline. Desktop is not an output target in the current Android-only master plan.

## Project boundaries

This repository is the working Unreal project. Godot project files and Godot-specific export workflows are intentionally excluded. The code module retains the internal game/module name `FRONTLINE`; the repository/workspace is named **Unreal**.
