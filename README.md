# Unreal

**One production game. One engine: Unreal Engine 5.9.**

This repository is the home of FRONTLINE, an original real-time strategy game implemented in Unreal C++. The production game project is:

`Unreal/FRONTLINE.uproject`

The `preview/android-visual-only` branch also contains a temporary, separate visual-import showcase project:

`Unreal/FRONTLINEVisualPreview.uproject`

That preview project only displays a selected set of static art assets for Android visual inspection. It is not the playable FRONTLINE game and its APK must not be presented as the production game.

## Project contents

- `Unreal/` — the Unreal project descriptor, Android configuration, C++ runtime module, gameplay systems, UI and GLB-to-Unreal import bridge.
- `assets/` — the project's branding artwork and environment source models/textures.
- `tools/blender/` — the Blender generator and asset pipeline. The latest validated asset bundle recorded in the project contains 27 assets: 10 buildings, 8 unit/vehicle assets and 9 environment assets.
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
- The production project's complete Unreal Editor Interchange import has not yet been accepted in a full Editor environment. The current temporary Android visual-preview workflow imports only 19 static assets (10 buildings + 9 environment pieces); it is a separate project and does not validate the production gameplay project.
- Runtime play, physical Android touch/performance testing and APK packaging are still pending.
- Blender's upgraded 256px base-colour, roughness and normal-map pipeline must pass its CI validation before generated models are treated as verified.

Source-contract and runner-preflight checks do not replace a full engine compile, Editor launch, device test or APK.

## Development roadmap

Read `docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md` for the authoritative phased plan (v1.2), Generals/Zero Hour design translation, asset-quality gates, Android acceptance and release criteria. The detailed research is in `docs/GENERALS_REFERENCE_RESEARCH_AR.md`.

The full player-facing experience — first launch, brand opening, local profile, optional accounts, in-game privacy, menus, deployment, audio, graphics, accessibility and professional polish — is specified in `docs/FRONTLINE_PLAYER_EXPERIENCE_AND_POLISH_SPEC_AR.md`, with the screen journey in `docs/FRONTLINE_SCREEN_FLOW.md`.

The official website is a separate required launch workstream. Its scope is documented in `docs/FRONTLINE_OFFICIAL_WEBSITE_PLAN_AR.md`; implementation is intentionally deferred until the current visual-preview APK task is closed.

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
