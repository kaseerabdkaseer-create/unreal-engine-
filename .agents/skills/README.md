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
- frontline-world-art and gamedev-art-direction: coherent industrial identity, scale and silhouettes.
- `frontline-blender-asset-production`: required FRONTLINE asset workflow — reference boards, dimensions, geometry QA, PBR, multi-view review and GLB round-trip.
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


## User-selected Unreal/game-development skill references

- `game-developer` — [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/game-developer), use selectively for general gameplay architecture and performance review.
- `unreal-enhanced-input` — [gamedev-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/unreal/unreal-enhanced-input), UE 5.9 input reference for RTS camera, touch selection and UI contexts after auditing the existing implementation.
- `unreal-niagara` — [gamedev-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/unreal/unreal-niagara), UE 5.9 reference for environment and facility presentation effects.

These are reviewed references, not a blanket installation of the external libraries. Load only the skill that matches the current task. Blender/model-building skills remain a separate required production stage.
