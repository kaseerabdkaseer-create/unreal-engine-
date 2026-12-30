# FRONTLINE — Game Production Skills Registry

**Purpose:** reusable agent workflow for the Unreal Engine 5.9 project.  
**Rule:** the user-facing project target is classic RTS quality and readability first; the original FRONTLINE identity and additional signature features grow after the baseline is working. Skills guide the work but do not replace compilation, editor inspection, playtesting or profiling.

## 1. Production and systemic design
- `.agents/skills/frontline-game-production/SKILL.md` — vertical-slice workflow, feature scope, handoff and release honesty.
- `.agents/skills/game-mechanics-design/SKILL.md` — choose mechanics from player decisions and intended experience.
- `.agents/skills/game-systems-design/SKILL.md` — model core/meta loops, state, feedback and interacting systems.
- `.agents/skills/frontline-system-architecture/SKILL.md` — subsystem ownership, data contracts, lifecycle and save migration.

## 2. Classic RTS controls and presentation
- `.agents/skills/frontline-rts-controls/SKILL.md` — mixed selection, command intent, formations, control groups and input arbitration.
- `.agents/skills/frontline-mobile-ui-ux/SKILL.md` — Android landscape HUD, touch targets, responsive panels and safe areas.
- `.agents/skills/gamedev-camera/SKILL.md` — tactical camera framing, projection, smoothing and camera readability.

## 3. Tactical simulation and opponent
- `.agents/skills/frontline-rts-director/SKILL.md` — RTS pillars, unit role cards, economy, orders, objectives and AI fairness.
- `.agents/skills/frontline-tactical-ai/SKILL.md` — separation of selection, intent, movement, target acquisition, visibility and presentation.
- `.agents/skills/frontline-general-progression/SKILL.md` — General progression, unlocks and reward/persistence contracts.
- `.agents/skills/game-balance/SKILL.md` — tunable numbers, economy flow, repeatable scenarios, simulation and telemetry.

## 4. Original asset production
- `.agents/skills/frontline-world-art/SKILL.md` — world scale, silhouette, environment art and actual gameplay-camera review.
- `.agents/skills/gamedev-art-direction/SKILL.md` — one coherent visual bible, palette/material/texel-density unification.
- `.agents/skills/gamedev-procedural-modeling/SKILL.md` — parameterized modules and repeatable geometry.
- `.agents/skills/gamedev-texture-authoring/SKILL.md` — UVs, texel density and PBR surface maps.
- `.agents/skills/gamedev-animation/SKILL.md` — rig-first mechanical/character animation, timing, blending and clip QA.
- `.agents/skills/gamedev-lighting/SKILL.md` — key/fill/rim, time of day, shadow budgeting and atmosphere.

## 5. Blender skills and reference acquisition gate

This gate is mandatory before creating or substantially revising production assets. The existing procedural generator is a useful baseline/blockout tool, not the only permitted modelling method and not the final quality ceiling.

### Skills to read before the corresponding work
- Blender hard-surface modelling: form construction, clean topology, bevels, weighted normals and scale discipline.
- UV and surface authoring: UV islands, texel density, baking, base colour, roughness, normal and AO maps.
- Modular/procedural modelling: reusable building kits, repeatable dimensions, parameterized parts and controlled variation.
- Reference analysis and art direction: silhouette, functional design language, material families and style consistency.
- GLB/Unreal integration: transforms, pivots, normals, texture colour space, material packing and import QA.
- Optimization: mesh budgets, LODs, material slots, draw calls, texture memory and Android profiling.
- Animation/rigging and lighting only when the asset category requires them.

### Required review before adding a new skill
1. Search the existing `.agents/skills/` tree and this registry first; do not download a duplicate blindly.
2. Prefer maintained, reputable repositories with a clear author, version/history and licence.
3. Read the actual `SKILL.md` and relevant supporting files; a skill title or short description is not enough.
4. Inspect install steps, shell/Python scripts, dependencies, permissions, network access and file-write behaviour before execution.
5. Record source URL, commit/version, licence, dependencies, review date and accept/reject decision.
6. Do not execute unknown scripts or grant broad permissions just to install a skill. Keep the skill isolated until reviewed.
7. Do not introduce paid tools, subscriptions or API services without explicit user approval.
8. Add accepted skills to this registry and state exactly which asset task they improve.

### Inventory check — 30 December 2026

The current `.agents/skills/` tree was inspected. Relevant entries present in the repository include:
- `gamedev-procedural-modeling/SKILL.md`
- `gamedev-texture-authoring/SKILL.md`
- `gamedev-art-direction/SKILL.md`
- `frontline-world-art/SKILL.md`
- `gamedev-lighting/SKILL.md`
- `gamedev-performance/SKILL.md`

An initial review of these entries confirms useful guidance for procedural geometry, when not to use procedural modelling for distinctive silhouettes, PBR channel authoring, texel density, material cohesion, gameplay-camera readability and mobile performance budgeting.

**Project skill added:** `.agents/skills/frontline-blender-asset-production/SKILL.md` is now the mandatory FRONTLINE-specific workflow. It combines reference research, dimensions, modelling-method choice, hard-surface geometry review, PBR/UV checks, numeric QA, fixed multi-view review, GLB round-trip and Android/Unreal acceptance.

**External candidates reviewed:**
- `calebrisc/blender-modeler` (MIT): Blender 4.2+, developed/tested on 5.2; headless spec → editable script → measured geometry checks → eight-view critique. Run an isolated compatibility smoke test against the project's Blender 5.0.1 before importing its helpers. Do not enable its optional live MCP setup for routine CI.
- `EL4CTEO/blender-skills` (MIT): dedicated hard-surface modelling, asset QA, PBR, retopology/UV, export and game-optimization skills. Its current scripts document Blender 5.2/5.3, while FRONTLINE's verified generator run `52765072285` used Blender 5.0.1. Use the written playbooks as references; do not execute the scripts on 5.0.1 until compatibility is proven or the CI version is deliberately upgraded.

This is not approval to install entire external packages. Read each script, reference, dependency and licence before execution. The inventory and active branch must be rechecked before each major asset pass.

### Reference-led Blender production loop
`Reference Board → Purpose/Scale → Blockout → Reviewed Geometry → UV/PBR → GLB Export → Phone Viewer → Unreal Import → RTS Camera Review → Android Profile`.

For each asset, keep a record of the original reference links, design decisions, Blender source file, exported GLB, maps, triangle count, skill(s) used, licence/provenance and validation evidence. Use reference images to understand real-world function and construction; create an original FRONTLINE design rather than copying protected game assets or a distinctive third-party design.

**Acceptance:** the team can show what was read, which skills were accepted, what references informed the model, and why the revised asset is visibly better. Generated geometry or an attractive render alone does not pass.

## 6. User-selected external Unreal/game-development skills

These three skills were selected by the user and their source files were reviewed. Keep them available as project references; load them only for the matching task. Do not install an entire external marketplace/library just to use one skill.

| Skill | Source / licence | FRONTLINE use | Project-specific guardrail |
|---|---|---|---|
| `game-developer` | [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills/tree/main/plugin/skills/game-developer), MIT, skill version 1.1.0 | General gameplay architecture, implementation planning, profiling and performance review | It is broad and includes Unity examples and generic frame-rate guidance. Use only relevant principles; do not copy Unity-specific code or treat a frame-rate target as achieved without Android measurements. Its generic legacy input example is not the FRONTLINE input plan. |
| `unreal-enhanced-input` | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/unreal/unreal-enhanced-input), Apache-2.0, targets UE 5.9 | Input Actions, Mapping Contexts, triggers, mapping priorities and remapping | Read the existing FRONTLINE PlayerController/touch-input path first. Adapt to RTS camera, tap selection, drag selection, pinch zoom, minimap and UI contexts; do not add a competing input stack or copy its Character movement sample unchanged. |
| `unreal-niagara` | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/unreal/unreal-niagara), Apache-2.0, targets UE 5.9 | Niagara Systems/Emitters, parameters, lifetime, bounds, pooling and mobile scalability | Use for suitable environment/facility presentation such as dust, steam, weather, water and construction/repair ambience. Check UE 5.9 APIs and Android cost in the actual project before accepting an effect. |

**Review notes:** `game-developer` contains generic performance rules and engine-specific sample code; these are not project requirements. The dedicated Enhanced Input skill is the relevant reference for a future input-system change. The Niagara skill's examples are based partly on UE 5.8 documentation, so verify all API details against UE 5.9 before implementation.

## 7. Mobile delivery and verification
- `.agents/skills/gamedev-performance/SKILL.md` — screen-space detail, draw calls, LODs, instancing and profiling.
- `.agents/skills/frontline-game-quality/SKILL.md` — source checks, Unreal compile, editor review, Android build and device tests.
- `.agents/skills/frontline-localization/SKILL.md` — Arabic RTL and English LTR parity.

## Required order of use

1. Read production + mechanics + systems skills before changing the core loop.
2. Read RTS controls + mobile UI + camera skills before changing battlefield interaction or framing.
3. Read AI + architecture skills before adding unit domains, orders, fog, rival logic or save fields.
4. Read the project Blender asset-production skill plus art direction, procedural modelling, hard-surface, geometry QA, UV/PBR, export and optimization references before producing final assets. Check Blender-version compatibility before running external scripts.
5. Load `game-developer` only for relevant general gameplay/performance work; load `unreal-enhanced-input` only after auditing the existing RTS/touch path; load `unreal-niagara` only for a matching visual-effects task.
6. Read balance skill before changing economic rates, capacity, unit costs or match pacing.
7. Read performance + game-quality + localization skills before calling a phase ready for Android.

## Universal acceptance rule

`Inspect → Specify → Implement one coherent slice → Test contracts → Compile Unreal → Inspect in Editor → Review gameplay captures → Profile on Android → Keep or revert`.

- A source-contract PASS is not a C++ build.
- A generated GLB is not an Unreal-imported asset until the Editor import is run and inspected.
- A beauty render is not proof of gameplay readability.
- A 30/60 FPS target is not met until it is measured on the target device.
- No feature is complete without the player-facing behaviour, failure path, save impact and touch path being verified.
