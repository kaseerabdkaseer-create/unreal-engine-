---
name: game-developer
description: "Project-wide Unreal game engineering workflow for FRONTLINE: architecture, gameplay systems, Android constraints, performance, validation and cross-system changes."
license: "Adapted guidance; upstream source MIT"
metadata:
  project: FRONTLINE
  engine: Unreal Engine 5.9
  target: Android ARM64 landscape
  upstream: "https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/game-developer"
  upstream_commit: "2a775921812cc1621a104c29adc2a72d0d243b9d"
  upstream_skill_blob: "21557e1a852134d925e6098c4a2236510827b433"
  upstream_skill_version: "1.1.0"
---

# FRONTLINE Game Developer

This is the project-wide engineering skill for work that crosses gameplay, architecture, presentation, performance or Android delivery. It is an adaptation for FRONTLINE, not a verbatim copy of the upstream skill.

## Use it when
- A feature changes multiple gameplay systems or their data contracts.
- Planning a playable vertical slice, implementation order or technical acceptance.
- Reviewing performance, loading, memory use, save compatibility or mobile stability.
- Coordinating Unreal C++, Blueprints, UI, assets and QA.

For a focused task, load the more specific FRONTLINE skill as well. This skill does not replace the RTS controls, mobile UX, AI, save, art or quality skills.

## Project constraints
- Production target: Unreal Engine 5.9, Android ARM64, landscape, touch-first, offline single-player.
- The production game is `Unreal/FRONTLINE.uproject`. The Android model viewer and the separate Unreal visual-import showcase are not the production game.
- Do not introduce multiplayer, cloud dependencies, paid services or new platform targets as assumed requirements.
- Never assume that a source file, generated asset or passing source-contract test proves runtime behaviour.
- Use performance targets derived from the agreed Android test devices and actual measurements. Do not copy a universal desktop/60-FPS target without profiling.
- Preserve existing subsystem ownership, data schemas, save migrations and touch behaviour unless the change explicitly requires a reviewed migration.

## Required workflow
1. **Inspect first.** Read the relevant source, config, tests, current branch and project notes. Find existing implementations before proposing a parallel system.
2. **Define the player outcome.** State what the player can do, what feedback appears, what happens on failure, and how the feature behaves offline.
3. **Map the change.** Identify owning classes/subsystems, data and save impact, UI/touch path, asset dependencies, and Android constraints.
4. **Implement one coherent slice.** Keep changes small enough to validate. Prefer data-driven values and explicit subsystem boundaries.
5. **Validate in layers.** Run source/contract tests, compile the actual Unreal target, validate assets, inspect in Editor, then test the relevant behaviour on Android.
6. **Measure before optimizing.** Record frame time, memory, load time, draw calls or other relevant metrics on the target device. Apply pooling, async loading, LODs or reduced ticking only where they solve a measured cost.
7. **Record evidence.** Update the Knowledge Base with the run/commit, first root cause if a failure occurred, the verification performed and any remaining device checks.

## Engineering guardrails
- Avoid work in per-frame Tick when events, timers or subsystem updates are more appropriate.
- Avoid avoidable per-frame allocations and repeated object lookups; keep UObject references GC-safe.
- Use asynchronous loading for large content when it improves measured loading behaviour, and manage cancellation/lifetime explicitly.
- Use pooling only for recurring transient objects when profiling justifies it.
- Treat data persistence and schema migration as part of the feature, not as cleanup after implementation.
- Keep gameplay meaning readable by shape, value and UI state; do not rely on colour alone.
- Keep source-contract checks, Unreal compilation, Editor runtime and physical-device QA as separate evidence levels.

## Completion report
For every substantial change, report:
- Files and systems changed.
- Player-facing behaviour and failure path.
- Save/data impact.
- Tests and exact build/runtime evidence.
- Android device and performance checks still outstanding.

## Related project skills
- `frontline-game-production`, `frontline-system-architecture`, `frontline-game-quality`
- `frontline-rts-controls`, `frontline-mobile-ui-ux`, `frontline-localization`
- `game-balance`, `gamedev-performance`, `frontline-world-art`

## Upstream attribution
The upstream `game-developer` skill is maintained in Jeffallan/claude-skills, version 1.1.0, under MIT. This FRONTLINE-specific file is independently adapted to the project's Android/offline scope. See `.agents/skills/THIRD_PARTY_LICENSES/Jeffallan-claude-skills-MIT.txt`.
