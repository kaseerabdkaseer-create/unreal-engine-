# FRONTLINE — Agent Instructions

For any game-development task in this repository, read `.agents/skills/router/SKILL.md` first,
then load the smallest relevant installed skills and follow their verification gates.

## Project identity
- This is FRONTLINE, a mobile-first RTS built in Unreal Engine 5.9 with C++.
- Windows 11 laptop is the local Unreal integration/build machine; Android is the first release target.
- Do not migrate the project to Godot or Unity. Do not use their APIs or project structures.
- Read the relevant `.uproject` and preserve its existing EngineAssociation and architecture.

## Skill routing
- C++ gameplay: `unreal-cpp-gameplay`.
- Blueprint logic: `unreal-blueprints`.
- PC/mobile control: `unreal-enhanced-input` + `frontline-rts-controls` + `frontline-mobile-ui-ux`.
- Unit AI: `unreal-behavior-trees` + `frontline-tactical-ai`.
- VFX: `unreal-niagara` + `gamedev-performance`.
- Buildings, units and Blender assets: `frontline-blender-asset-production` + `blender-modeler` + `frontline-world-art`.
- Mountains, Landscape, valleys and map terrain: `frontline-terrain-worldbuilding` + `frontline-world-art`; consult the terrain skill registry.
- Architecture: `frontline-unreal-system-architecture` + `unreal-cpp-gameplay`.
- Quality and packaging: `frontline-unreal-quality` + `unreal-packaging` + `gamedev-performance`.
- Read `docs/GAME_PRODUCTION_SKILLS_REGISTRY.md` for the full stage order and cross-system skills.

## Engine-specific compatibility
- `frontline-system-architecture` and `frontline-game-quality` are legacy Godot 4.8 skills. Do not follow their engine API instructions for this Unreal 5.9 project; use the FRONTLINE Unreal-specific replacements listed above.
- `frontline-localization` contains Godot autoload implementation notes. Treat it as a product requirement checklist only; implement localization using Unreal's localization and FText systems.
- Engine-agnostic design skills may guide system models and balance, but their engine examples and APIs are not Unreal implementation guidance.

## Delivery and integrity rules
- No paid plugins, cloud build services, external APIs or subscriptions without explicit approval.
- Inspect third-party code, scripts, license, dependencies and UE 5.9/Windows/Android compatibility before adding them.
- Preserve original editable Blender sources and evidence; do not overwrite a good source to run an experiment.
- A GitHub source check is not a C++ compile; a GLB is not an Unreal-imported asset; an APK is not accepted until it installs, launches and passes device checks.
- Batch visual work before the actual game APK milestone; do not create interim APKs solely for Q4 model review.
- Keep honest phase states: pending, running, passed, failed, visually approved, Unreal-integrated, Android-tested are different statuses.
- Before accepting 3D assets, inspect geometry reports, PBR/GLB integrity, multiple views and RTS-camera readability.
- Do not merge unapproved asset batches into the unified production generator.
