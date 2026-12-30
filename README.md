# Unreal

**One production game. One engine: Unreal Engine 5.9.**

This repository is the home of FRONTLINE, an original real-time strategy game implemented in Unreal C++. The production game project is:

`Unreal/FRONTLINE.uproject`

There are two separate inspection/delivery paths which must not be confused with the production game:

- The standalone Android 3D asset viewer is in `AndroidPreview/` on the [`feature/android-preview-64-assets` branch](https://github.com/kaseerabdkaseer-create/unreal-engine-/tree/feature/android-preview-64-assets). It is the existing viewer previously built as an APK; the current update expands its catalog from 19 to 64 models.
- The `preview/android-visual-only` branch contains a separate Unreal import showcase at `Unreal/FRONTLINEVisualPreview.uproject`. It is not the user's requested Android viewer APK and is not the playable game.

The production game remains `Unreal/FRONTLINE.uproject`. Neither inspection project is a substitute for it.

## Project contents

- `Unreal/` — the Unreal project descriptor, Android configuration, C++ runtime module, gameplay systems, UI and GLB-to-Unreal import bridge.
- `assets/` — the project's branding artwork and environment source models/textures.
- `tools/blender/` — the Blender generator and asset pipeline. The older checked-in generator documentation describes a 27-model baseline; the newer phone-preview artifact contains 64 entries (46 canonical buildings + 1 legacy Bastion + 8 vehicles + 9 environment). Check the manifest and source run before assuming a branch's generator emits the newer catalog.
- `docs/` — the gameplay master plan, full-game vision/content roadmap, art direction, screen flow, mechanics, implementation status and rebuild contract.
- Current movement-domain work separates Ground/Air/Naval classification; Wraith is the first VTOL flight prototype. Its Unreal runtime and Android validation are still pending.
- `.agents/skills/` — selected game-development and FRONTLINE project skills, including `frontline-blender-asset-production` for reference-led model creation and measured asset QA.
- `.github/workflows/` — Unreal source checks, Android/toolchain preflight and Blender asset validation.

## Open the project

Open **`Unreal/FRONTLINE.uproject`** using Unreal Engine **5.9**.

The repository/workspace is named **Unreal**. The internal C++ game module remains named **FRONTLINE** so its existing source and module references stay consistent.

## Current verification status

The repository contains Unreal source and asset-generation tools. It is **not yet a verified playable Unreal build**:

- The Unreal game module has not yet been compiled against a complete Unreal Engine 5.9 installation.
- The production project's complete Unreal Editor Interchange import has not yet been accepted in a full Editor environment.
- The previous Android 3D viewer APK succeeded with 19 assets (run `52663955401`). The 64-asset viewer update is in progress on `feature/android-preview-64-assets`; its source-asset validation passed, but the updated APK still requires a manual build and physical-device test.
- The separate Unreal visual-import showcase is not the Android WebView viewer and does not validate the production gameplay project.
- Runtime play, production-game Android touch/performance testing and production APK packaging are still pending.
- Blender's upgraded 256px base-colour, roughness and normal-map pipeline must pass its CI validation before generated models are treated as verified.

Source-contract and runner-preflight checks do not replace a full engine compile, Editor launch, device test or APK.

## Development roadmap

Read `docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md` for the authoritative phased plan (v1.5), Generals/Zero Hour design translation, asset-quality gates, Android acceptance and release criteria. The detailed research is in `docs/GENERALS_REFERENCE_RESEARCH_AR.md`.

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


## Android 3D asset viewer — separate from the Unreal game

The immediate model-inspection APK uses `AndroidPreview/`: Three.js in an Android WebView, offline GLB assets, Arabic catalog, model selection, drag rotation, pinch zoom and camera reset. The current target catalog is 64 models. This viewer is a quality-inspection tool only; its stage lighting, dark background and displayed asset colours are not the approved final in-game palette. The execution plan and acceptance gates are in roadmap v1.3 and `docs/PROJECT_KNOWLEDGE_BASE.md`.


## FRONTLINE Blender asset-production workflow

The project-specific Blender skill is `.agents/skills/frontline-blender-asset-production/SKILL.md`. It is mandatory for substantial building, facility, industrial-prop and environment asset work. It requires researched references, dimensions, an editable source, numeric geometry checks, multi-view review, PBR verification, GLB round-trip and both phone-viewer and Unreal gameplay-camera review.

The three selected external game-development skills and the Blender skill review/compatibility decisions are recorded in `docs/GAME_PRODUCTION_SKILLS_REGISTRY.md` and the authoritative roadmap v1.4. External scripts are not run until their Blender/Unreal version and dependencies are checked.

## Asset quality and reference study

The Blender Q2 full-library refinement is tracked separately on `feature/frontline-asset-quality-v2`. It is intended to regenerate all 64 models with measured geometry detail and higher-resolution base-colour maps before creating the next phone-preview APK. The professional reference study is in `docs/FRONTLINE_ASSET_REFERENCE_STUDY_AR.md`.

