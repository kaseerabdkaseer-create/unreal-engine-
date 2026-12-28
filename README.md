# Unreal

**One game project. One engine: Unreal Engine 5.9.**

This repository is the standalone home of the FRONTLINE real-time strategy game implemented in Unreal C++. It contains one Unreal project only:

`Unreal/FRONTLINE.uproject`

There is no second game project in this repository.

## Project contents

- `Unreal/` — the Unreal project descriptor, Android configuration, C++ runtime module, gameplay systems, UI and GLB-to-Unreal import bridge.
- `assets/` — the project's branding artwork and environment source models/textures.
- `tools/blender/` — the Blender generator for 24 original game models (buildings, units/vehicles, and modular environment assets) and its asset pipeline documentation.
- `docs/` — the gameplay master plan, full-game vision/content roadmap, art direction, screen flow, mechanics, implementation status and rebuild contract.
- Current movement-domain work separates Ground/Air/Naval classification; Wraith is the first VTOL flight prototype. Its Unreal runtime and Android validation are still pending.
- `.agents/skills/` — selected game-development and FRONTLINE project skills.
- `.github/workflows/` — Unreal source checks, Android/toolchain preflight and Blender asset validation.

## Open the project

Open **`Unreal/FRONTLINE.uproject`** using Unreal Engine **5.9**.

The repository/workspace is named **Unreal**. The internal C++ game module remains named **FRONTLINE** so its existing source and module references stay consistent.

## Current verification status

The repository contains Unreal source and asset-generation tools. It is **not yet a verified playable Unreal build**:

- The Unreal game module has not yet been compiled against a complete Unreal Engine 5.9 installation.
- The Unreal Editor Interchange import has not yet been run in a complete Editor environment. The importer expects 24 GLB meshes and 24 PNG previews under `/Game/FRONTLINE`.
- Runtime play, physical Android touch/performance testing and APK packaging are still pending.
- Blender's upgraded 256px base-colour, roughness and normal-map pipeline must pass its CI validation before generated models are treated as verified.

Source-contract and runner-preflight checks do not replace a full engine compile, Editor launch, device test or APK.

## Build and asset workflow

1. Read `docs/FRONTLINE_FULL_GAME_VISION_AND_CONTENT_ROADMAP_AR.md`, `docs/ANDROID_ONLY_GAMEPLAY_MASTER_PLAN.md` and `docs/UNREAL_IMPLEMENTATION_STATUS.md`.
2. Run **FRONTLINE Blender Asset Pipeline** in GitHub Actions to generate the original GLB, editable Blender and preview package.
3. Download the `frontline-original-blender-assets` artifact.
4. Import it from the Unreal Editor Python environment using `Unreal/BuildScripts/import_frontline_glb_assets.py`.
5. Compile and launch the project in Unreal Engine 5.9, then complete Android device QA before publishing an APK.

## Platform direction

Android ARM64, landscape, touch-first, single-player offline. Desktop is not an output target in the current Android-only master plan.


## Current modular environment kit

The Blender generator now defines six Environment entries: AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier and WaterSurface. The full breakdown and gameplay boundaries are in [the modular environment asset kit](docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md). The Cinder Basin water appearance uses imported WaterSurface (with an engine-plane fallback); A* blocks its footprint and an imported BridgeSpan can reopen only the tagged water cells, never unrelated obstacle cells. Roads remain visual-only. This is still a flat-height blockout, not height-aware traversal.
