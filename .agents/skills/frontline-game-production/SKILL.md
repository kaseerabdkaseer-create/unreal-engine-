---
name: frontline-game-production
description: "Project-wide game-production workflow for FRONTLINE. Use to scope features, maintain an original coherent game, plan vertical slices and coordinate art, gameplay, UI, audio and QA."
---

# FRONTLINE Game Production

## Mission
Build a distinctive, playable 3D strategy game with a readable battlefield and an understandable economy. The target is polished stylized-realistic 3D, not a claim of AAA production.

## Feature workflow
1. Inspect the active scene, scripts, design notes, release version and current tests.
2. State the player-facing problem before choosing an implementation.
3. Define the smallest complete vertical slice: inputs, state changes, feedback, failure states and save impact.
4. Prefer reusable components and data-driven rules. Preserve existing behavior unless a change is intentional.
5. Implement one cohesive subsystem, not an unrelated collection of effects.
6. Add checks that fail when the new behavior is absent or regresses.
7. Import, parse, run automated tests and export the Android build.
8. Review a rendered capture and measure the target device before calling a visual or performance change finished.

## Design contract
- Every feature must support observe → decide → act → understand the result.
- A feature should create a meaningful choice or make an existing choice clearer.
- Keep the main Relay objective visible and supplemental goals optional.
- Keep factions, units, labels, scenario writing and art original.
- Never rely on color alone to communicate ownership or status.
- Avoid adding UI controls that do not have a working action.
- Do not silently change save formats. Add explicit migrations and tests when persistence changes.

## Production order
For this project, first reach a complete classic RTS gameplay feel: battlefield/camera, authored map scale, mixed army selection and commands, minimap, fog/shroud, construction, economy, production, objectives and rival AI. Then finish one representative building, ground vehicle, aircraft and environment patch through geometry, PBR, animation, Unreal import, lighting and Android profile. Only after those pass do we multiply the full art roster and expand FRONTLINE signature systems. Never copy proprietary assets or exact game UI.

Prioritize the game loop and input clarity, then economy/objective systems, then visual identity and feedback, then content breadth. Polish one complete representative asset or interaction before multiplying variants. The detailed gates are in `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`.

## Required handoff
Every completed slice records: files changed, new player-facing behavior, checks run, build link if published, known limitations and what still needs device testing.


## Production order — classic RTS feel before signature polish

For FRONTLINE, first reach a complete classic RTS gameplay feel: battlefield/camera, authored map scale, mixed army selection and commands, minimap, fog/shroud, construction, economy, production, objectives and rival AI. Then finish one representative building, ground vehicle, aircraft and environment patch through geometry, PBR, animation, Unreal import, lighting and Android profile. Only after those pass do we multiply the full art roster and expand FRONTLINE signature systems. Never copy proprietary assets or exact game UI.

Detailed gates: `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`.
