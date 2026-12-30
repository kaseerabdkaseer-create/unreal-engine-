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
- `.agents/skills/` — selected game-development and FRONTLINE project skills, including the tested Blender 5.0.1 model-review workflow.
- `.github/workflows/` — Unreal source checks, Android/toolchain preflight and Blender asset validation.

## Open the project

Open **`Unreal/FRONTLINE.uproject`** using Unreal Engine **5.9**.

The repository/workspace is named **Unreal**. The internal C++ game module remains named **FRONTLINE** so its existing source and module references stay consistent.

## Current verification status

The repository contains Unreal source and asset-generation tools. It is **not yet a verified playable Unreal build**:

- The Unreal game module has not yet been compiled against the complete Unreal Engine 5.9 installation on the laptop.
- The latest full 64-asset production run, `52850252360`, passed GLB, PBR-map and mobile-metadata validation and includes Q4 Batch2 integration only. Batch3, Batch4 and polished Batch5 studies have separately passed geometry validation. Batch6 fictional modules and Batch7's 24 specialist-unit studies are still being tested and are not yet merged into the production package.
- Unreal Editor import, C++ integration, runtime play, Android touch/performance testing and game APK packaging remain pending for the laptop stage.
- Q4 is **not** being packaged as a phone-preview APK. Its source models and review sheets are being completed for direct Unreal integration.

Source-contract and runner-preflight checks do not replace a full engine compile, Editor launch, device test or final game APK.

## Build and asset workflow

1. The latest completed full production package is from run `52850252360`. It validates the 64-asset GLB/PBR baseline and currently includes Q4 Batch2 integration only.
2. Finish and accept the Q4 building, environment and fictional-equipment study batches. Merge the accepted models into the production generator together, then produce one consolidated GLB/source package.
3. When the laptop stage begins, import the consolidated assets with `Unreal/BuildScripts/import_frontline_glb_assets.py`, complete the C++ asset registry, compile and launch Unreal Engine 5.9, then review scale, materials, LODs, collisions and the RTS camera.
4. No Q4 phone-preview APK is planned. The actual game APK comes only after Unreal integration, gameplay validation and Android performance testing.

## Platform direction

Android ARM64, landscape, touch-first, single-player offline. Desktop is not an output target in the current Android-only master plan.


## Current modular environment kit

The Blender generator now defines six Environment entries: AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier and WaterSurface. The full breakdown and gameplay boundaries are in [the modular environment asset kit](docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md). The Cinder Basin water appearance uses imported WaterSurface (with an engine-plane fallback); A* blocks its footprint and an imported BridgeSpan can reopen only the tagged water cells, never unrelated obstacle cells. Roads remain visual-only. This is still a flat-height blockout, not height-aware traversal.

## Q4 asset-art review

- [Q4 per-asset art direction and compatibility plan](docs/FRONTLINE_Q4_ASSET_ART_DIRECTION_PLAN_AR.md) defines the unique architectural identity for the 46 canonical buildings and nine environment pieces, plus the constraints for scale, pivots, placement, collision and Android budgets.
- [Q3 contact-sheet, asset-by-asset Q4 review](docs/FRONTLINE_Q4_ASSET_BY_ASSET_REVIEW_AR.md)
- [Visual identity for the three FRONTLINE doctrines](docs/FRONTLINE_FACTION_VISUAL_IDENTITY_AR.md) separates faction identity, force groups, materials and original architecture.
- [Three-army unit roster and roles](docs/FRONTLINE_THREE_ARMY_UNIT_ROSTER_AR.md) defines the target of 10 specialized unit classes per doctrine plus two shared service roles, while separating existing prototypes from models still to be built.
- [Unit visual identity and gameplay roles](docs/FRONTLINE_UNIT_VISUAL_IDENTITY_AND_GAMEPLAY_ROLES_AR.md) gives all 32 target unit classes distinct silhouettes, support roles and fictional gameplay-effect families.
- [Fictional equipment and visual effects for the three armies](docs/FRONTLINE_FICTIONAL_EQUIPMENT_VISUAL_ROSTER_AR.md) defines original abstract visual families for Impact, Burst/Mark and Pulse/Signal without realistic weapon designs.
- The Q4 fictional-equipment study workflow builds nine standalone non-functional energy modules for visual review; these are not yet merged into the production GLB library.
- The three-army unit study workflow targets 24 new specialist models (eight per army) on top of the eight existing prototypes; its studies are separate from the production package until visual and geometry acceptance.
- [Q4 iteration log](docs/FRONTLINE_Q4_ITERATION_LOG_AR.md) records each verified geometry failure, correction, rerun and acceptance status.
- [Q4 architecture batch-two postmortem](docs/FRONTLINE_Q4_ARCHITECTURE_BATCH2_POSTMORTEM_AR.md) records each verified failure, geometry correction and pending acceptance gate. records the visible baseline and a distinct planned redesign for each building and environment asset; its current verdict is preliminary until eight-view and geometry checks pass.
- [Workshop Q4 hero-study postmortem](docs/FRONTLINE_Q4_WORKSHOP_HERO_STUDY_POSTMORTEM_AR.md) records verified causes, fixes and pending checks without marking the model accepted prematurely.
- [Q4 Blender skill research](docs/FRONTLINE_Q4_SKILL_RESEARCH_AR.md) records the skills reviewed and why only Blender 5.0.1-compatible helpers are executable in the current pipeline.
- [FRONTLINE Blender Modeler skill](.agents/skills/blender-modeler/SKILL.md) provides editable-source iteration, measured geometry checks and fixed eight-view review sheets. Its smoke test passed on Blender 5.0.1 in run [52830393790](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52830393790).
- Q4 asset generation is isolated on `feature/frontline-asset-art-q4`. No Q4 APK is planned: the Blender source and accepted GLB assets will be integrated directly in Unreal Engine 5.9 on the laptop. The actual game APK is a later release step after Unreal integration and device validation.
