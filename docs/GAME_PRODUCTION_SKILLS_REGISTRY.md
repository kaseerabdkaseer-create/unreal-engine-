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

## 4. World, terrain and map building
- `.agents/skills/frontline-terrain-worldbuilding/SKILL.md` — project-specific mountain, valley, pass, plateau, biome, scatter, Landscape/PCG, RTS navigation and Android acceptance workflow.
- `.agents/skills/frontline-world-art/SKILL.md` — world scale, silhouette, environment art and actual gameplay-camera review.
- External reference: `procedural-gen` from `gamedev-skills/awesome-gamedev-agent-skills` for seeded noise terrain, ridges, terraces, biome masks and scatter. Adapt its engine-neutral algorithms to UE 5.9; its examples include Godot/Unity mappings.
- External reference: `level-design` from the same collection for authored blockout, route layout, landmarks and reachability. Adapt it to RTS movement and map objectives; ignore platformer-specific examples.
- Evaluation candidate only: `scenario-unreal-world-building` from `scenario-labs/skills` for Unreal Landscape/PCG/HLOD/streaming. Audit companion skill, scripts and Windows 11/UE 5.9 compatibility before adding it.

## 5. Original asset production
- `.agents/skills/gamedev-art-direction/SKILL.md` — one coherent visual bible, palette/material/texel-density unification.
- `.agents/skills/gamedev-procedural-modeling/SKILL.md` — parameterized modules and repeatable geometry.
- `.agents/skills/gamedev-texture-authoring/SKILL.md` — UVs, texel density and PBR surface maps.
- `.agents/skills/gamedev-animation/SKILL.md` — rig-first mechanical/character animation, timing, blending and clip QA.
- `.agents/skills/gamedev-lighting/SKILL.md` — key/fill/rim, time of day, shadow budgeting and atmosphere.

## 6. Blender asset production and Q2 review
- `.agents/skills/frontline-blender-asset-production/SKILL.md` — mandatory FRONTLINE-specific process for reference-led architectural assets, Blender geometry, PBR, multi-view inspection, GLB and measured QA.
- `docs/FRONTLINE_Q4_UNIT_VISUAL_REDESIGN_AR.md` — required unit silhouette redesign brief for all 24 Q4 specialist models; separates geometric connectivity approval from visual approval.
- Existing `gamedev-procedural-modeling`, `gamedev-texture-authoring`, `gamedev-art-direction`, `frontline-world-art`, `gamedev-lighting` and `gamedev-performance` remain required companions.
- The Q2 pass uses one shared, scale-aware detail layer across the library, then requires per-asset visual review. It is not a global scaling operation and it does not authorize raising triangle or texture budgets blindly.
- Professional references inform modular construction, structural hierarchy, realistic service components, clean topology, organized UVs and material response. Shipped FRONTLINE models remain original.

## 7. Mobile delivery and verification
- `.agents/skills/gamedev-performance/SKILL.md` — screen-space detail, draw calls, LODs, instancing and profiling.
- `.agents/skills/frontline-game-quality/SKILL.md` — source checks, Unreal compile, editor review, Android build and device tests.
- `.agents/skills/frontline-localization/SKILL.md` — Arabic RTL and English LTR parity.

## Required order of use

1. Read production + mechanics + systems skills before changing the core loop.
2. Read RTS controls + mobile UI + camera skills before changing battlefield interaction or framing.
3. Read AI + architecture skills before adding unit domains, orders, fog, rival logic or save fields.
4. Read `frontline-terrain-worldbuilding` + `frontline-world-art` when creating or changing maps, mountains, roads, water, biomes or environmental scatter. Consult `procedural-gen` for repeatable landforms and `level-design` for playable route layout.
5. Read the Q4 unit visual redesign brief before altering unit chassis or faction silhouettes; then read art direction + procedural modelling + texture + animation + lighting skills before producing final assets.
6. Read balance skill before changing economic rates, capacity, unit costs or match pacing.
7. Read performance + game-quality + localization skills before calling a phase ready for Android.

## External skill intake rule

Do not install or copy a third-party skill only because its name appears in a recommendation. Inspect its source files, scripts, dependencies, license, maintenance and target-engine/platform compatibility first. Record its status as **reference**, **candidate**, **approved**, or **installed**. A reference is not an installed skill; a skill does not become project-approved until its relevant workflow has passed a project-specific test.

## Universal acceptance rule

`Inspect → Specify → Implement one coherent slice → Test contracts → Compile Unreal → Inspect in Editor → Review gameplay captures → Profile on Android → Keep or revert`.

- A source-contract PASS is not a C++ build.
- A generated GLB is not an Unreal-imported asset until the Editor import is run and inspected.
- A beauty render is not proof of gameplay readability.
- A 30/60 FPS target is not met until it is measured on the target device.
- No feature is complete without the player-facing behaviour, failure path, save impact and touch path being verified.
