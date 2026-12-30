# Unreal project agent skills

This library contains task-focused guidance for agents working on the Unreal Engine 5.9 / C++ project.

## Engineering and game systems
- frontline-game-production: coordinate work across gameplay, art, UI and quality.
- frontline-system-architecture: subsystem ownership, data contracts and save compatibility.
- frontline-rts-controls: RTS selection, command routing, formations and touch controls.
- frontline-rts-director and frontline-tactical-ai: opponent goals, tactical roles and fair information.
- frontline-general-progression and game-balance: progression, economy and tuning.
- game-mechanics-design and game-systems-design: readable systems and player-facing rules.
- frontline-game-quality and gamedev-performance: verification, profiling and release gates.

## Art and presentation
- frontline-blender-asset-production: project-specific asset briefs, geometry/PBR checks and GLB/Unreal acceptance.
- frontline-blender-modeler: editable-source iteration, measured mesh checks and fixed eight-view Blender review (Blender 5.0.1 compatible helpers).
- frontline-world-art and gamedev-art-direction: coherent industrial identity, scale and silhouettes.
- gamedev-procedural-modeling and gamedev-texture-authoring: original meshes and PBR materials.
- gamedev-lighting, gamedev-camera and gamedev-animation: scene readability and presentation.

## Android UI and localization
- frontline-mobile-ui-ux: landscape layout, touch targets, scrolling and safe areas.
- frontline-localization: Arabic RTL and English LTR.

## Quality rule
Inspect → specify → implement one subsystem → compile/test → inspect in the Unreal Editor → measure → keep or revert.
Source-contract checks are not a game compile; generated Blender files are not verified Unreal assets until imported and inspected.

Godot-specific implementation skills and runtime files are intentionally excluded.


## Production references
- `docs/GAME_PRODUCTION_SKILLS_REGISTRY.md` defines which skills to use at each production stage.
- `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` is the project acceptance contract for classic RTS feel, map scale, mixed group control, fog/shroud, original assets, animation, lighting and Android performance.
- Production priority: classic RTS gameplay parity first, representative final-quality assets second, then larger FRONTLINE-specific expansions. Reference games are studied for broad genre conventions only; shipped content remains original.
