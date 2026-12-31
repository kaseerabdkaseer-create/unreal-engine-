# Unreal project agent skills

This library contains task-focused guidance for agents working on the Unreal Engine 5.9 / C++ project.

## Unreal Engine 5.9 implementation skills
- unreal-cpp-gameplay: C++ gameplay classes, reflection, GC, Build.cs and compile checks.
- unreal-blueprints: visual gameplay logic, Blueprint communication and graph validation.
- unreal-enhanced-input: PC/mobile input actions and mapping contexts.
- unreal-behavior-trees: unit AI, Blackboard, Behavior Trees, EQS and StateTree.
- unreal-niagara: gameplay-driven VFX, pooling and mobile-friendly simulation budgets.
- unreal-packaging: UAT, cooking, staging and Android/PC package validation.

## Engineering and game systems
- frontline-game-production: coordinate work across gameplay, art, UI and quality.
- frontline-system-architecture: subsystem ownership, data contracts and save compatibility.
- frontline-rts-controls: RTS selection, command routing, formations and touch controls.
- frontline-rts-director and frontline-tactical-ai: opponent goals, tactical roles and fair information.
- frontline-general-progression and game-balance: progression, economy and tuning.
- game-mechanics-design and game-systems-design: readable systems and player-facing rules.
- frontline-game-quality and gamedev-performance: verification, profiling and release gates.

## Art, terrain and presentation
- frontline-blender-asset-production: project-specific asset briefs, geometry/PBR checks and GLB/Unreal acceptance.
- frontline-blender-modeler: editable-source iteration, measured mesh checks and fixed eight-view Blender review (Blender 5.0.1 compatible helpers).
- frontline-terrain-worldbuilding: mountains, ridges, valleys, passes, plateaus, biome masks, terrain generation, Landscape/PCG review and RTS map navigation.
- frontline-world-art and gamedev-art-direction: coherent industrial identity, scale and silhouettes.
- gamedev-procedural-modeling and gamedev-texture-authoring: original meshes and PBR materials.
- gamedev-lighting, gamedev-camera and gamedev-animation: scene readability and presentation.

## Android UI and localization
- frontline-mobile-ui-ux: landscape layout, touch targets, scrolling and safe areas.
- frontline-localization: Arabic RTL and English LTR.

## General game development companion
- game-developer: cross-engine implementation overview. Read `game-developer/FRONTLINE_USE.md`; Unreal-specific skills take precedence and Unity examples must not be copied into Unreal.

## Terrain and world-building references
- `procedural-gen` and `level-design` from [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) are registered references; adapt their engine-neutral ideas and Godot/Unity examples to Unreal 5.9.
- `scenario-unreal-world-building` from [scenario-labs/skills](https://github.com/scenario-labs/skills/tree/main/skills/game-engines/unreal/scenario-unreal-world-building) is an evaluation candidate only. Audit its `scenario-unreal-expert` dependency, scripts and Windows 11/UE 5.9 compatibility before installation.
- Read `docs/FRONTLINE_TERRAIN_AND_WORLD_BUILDING_SKILLS_AR.md` for status and required workflow.
- Read `docs/FRONTLINE_Q4_UNIT_VISUAL_REDESIGN_AR.md` before redesigning unit chassis, locomotion silhouettes or faction role profiles.
- Read `docs/FRONTLINE_SKILL_INSTALL_MANIFEST_AR.md` for installed third-party Unreal skills, versions, licenses and usage priority.

## Quality rule
Inspect → specify → implement one subsystem → compile/test → inspect in the Unreal Editor → measure → keep or revert.
Source-contract checks are not a game compile; generated Blender files are not verified Unreal assets until imported and inspected.

Godot-specific implementation skills and runtime files are intentionally excluded from the runtime project. Engine-neutral design and generation concepts may be adapted when validated for Unreal.

## Production references
- `docs/GAME_PRODUCTION_SKILLS_REGISTRY.md` defines which skills to use at each production stage.
- `docs/FRONTLINE_TERRAIN_AND_WORLD_BUILDING_SKILLS_AR.md` records terrain skill sources and their install/approval status.
- `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` is the project acceptance contract for classic RTS feel, map scale, mixed group control, fog/shroud, original assets, animation, lighting and Android performance.
- Production priority: classic RTS gameplay parity first, representative final-quality assets second, then larger FRONTLINE-specific expansions. Reference games are studied for broad genre conventions only; shipped content remains original.
