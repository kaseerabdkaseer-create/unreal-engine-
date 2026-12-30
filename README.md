# Unreal

**One game project. One engine: Unreal Engine 5.9.**

This repository is the standalone home of the FRONTLINE real-time strategy game implemented in Unreal C++. It contains one Unreal project only:

`Unreal/FRONTLINE.uproject`

There is no second game project in this repository.

## Project contents

- `Unreal/` — the Unreal project descriptor, Android configuration, C++ runtime module, gameplay systems, UI and GLB-to-Unreal import bridge.
- `assets/` — the project's branding artwork and environment source models/textures.
- `tools/blender/` — the Blender generator for the verified 64-model FRONTLINE asset package (46 canonical buildings + retained Bastion legacy asset, 8 vehicles/units and 9 environment assets), with editable sources and preview images.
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
- The Unreal Editor import has not yet been verified against the current 64-model asset package. The historical cloud Editor workflow still targets an older 27-mesh package; Unreal import and C++ integration are deferred to the later laptop stage. The standalone phone preview uses GLB directly and does not use this importer.
- Runtime play, physical Android touch/performance testing and APK packaging are still pending.
- Blender's current 512px base-colour, roughness and normal-map pipeline passed GLB/PBR validation in run `52765072285`; visual acceptance still requires the separate phone preview and art review.

Source-contract and runner-preflight checks do not replace a full engine compile, Editor launch, device test or APK.

## Build and asset workflow

1. Run **FRONTLINE Blender Asset Pipeline** in GitHub Actions. The latest verified 64-model package is from run `52765072285` (asset artifact ID `18246593780`).
2. For the immediate phone review, prepare a lightweight package containing GLB models, PNG previews and a preview manifest only; keep `.blend` sources in the full source artifact. Follow `docs/FRONTLINE_PHONE_ASSET_PREVIEW_AR.md` and create the standalone preview APK from the phone.
3. Do not use the historical `frontline-android-build.yml` workflow for the preview APK: it compiles Unreal and packages the actual game, not the small model-gallery app.
4. Later, when the laptop stage begins, import the 64 assets with `Unreal/BuildScripts/import_frontline_glb_assets.py`, complete the C++ registry, compile and launch Unreal Engine 5.9, then perform full Android game QA and final APK packaging.

## Platform direction

Android ARM64, landscape, touch-first, single-player offline. Desktop is not an output target in the current Android-only master plan.


## Current modular environment kit

The Blender generator now defines six Environment entries: AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier and WaterSurface. The full breakdown and gameplay boundaries are in [the modular environment asset kit](docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md). The Cinder Basin water appearance uses imported WaterSurface (with an engine-plane fallback); A* blocks its footprint and an imported BridgeSpan can reopen only the tagged water cells, never unrelated obstacle cells. Roads remain visual-only. This is still a flat-height blockout, not height-aware traversal.
