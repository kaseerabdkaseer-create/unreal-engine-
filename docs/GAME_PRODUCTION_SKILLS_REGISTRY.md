# FRONTLINE — Game Production Skills Registry

**Purpose:** reusable agent workflow for the Unreal Engine 5.9 project.  
**Rule:** the user-facing project target is classic RTS quality and readability first; the original FRONTLINE identity and additional signature features grow after the baseline is working. Skills guide the work but do not replace compilation, editor inspection, playtesting or profiling.

## 1. Production and systemic design
- `.agents/skills/frontline-game-production/SKILL.md` — vertical-slice workflow, feature scope, handoff and release honesty.
- `.agents/skills/game-mechanics-design/SKILL.md` — choose mechanics from player decisions and intended experience.
- `.agents/skills/game-systems-design/SKILL.md` — model core/meta loops, state, feedback and interacting systems.
- `.agents/skills/frontline-unreal-system-architecture/SKILL.md` — Unreal 5.9 subsystem lifetimes, state ownership, GC safety and save migration. (Use this for the production project.)
- `.agents/skills/frontline-system-architecture/SKILL.md` — legacy Godot 4.8 architecture reference only; not valid Unreal implementation guidance.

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

## 5. Mobile delivery and verification
- `.agents/skills/gamedev-performance/SKILL.md` — screen-space detail, draw calls, LODs, instancing and profiling.
- `.agents/skills/frontline-unreal-quality/SKILL.md` — source contracts, real Unreal compile, PIE, Android package, device, save and performance evidence.
- `.agents/skills/frontline-game-quality/SKILL.md` — legacy Godot 4.8 quality reference only; not an Unreal build or QA procedure.
- `.agents/skills/frontline-localization/SKILL.md` — Arabic RTL and English LTR parity.

## Engine compatibility notes

- This repository's production runtime is Unreal Engine 5.9. The old `frontline-system-architecture` and `frontline-game-quality` skills contain Godot 4.8-specific APIs/workflows and must not be used to implement or verify Unreal code.
- Their Unreal replacements are `frontline-unreal-system-architecture` and `frontline-unreal-quality`.
- `frontline-localization` is useful for requirements (Arabic RTL/English LTR, persistence, mixed-direction text), but its Godot autoload details are legacy; implement the requirements through Unreal localization, FText and the project's actual UI stack.
- `game-mechanics-design`, `game-systems-design`, `game-balance` and `gamedev-performance` are engine-agnostic: use their design methods, not engine APIs.

## Required order of use

1. Read production + mechanics + systems skills before changing the core loop.
2. Read RTS controls + mobile UI + camera skills before changing battlefield interaction or framing.
3. Read `frontline-tactical-ai` + `frontline-unreal-system-architecture` + `unreal-cpp-gameplay` before adding unit domains, orders, fog, rival logic or save fields.
4. Read art direction + procedural modelling + texture + animation + lighting skills before producing final assets.
5. Read balance skill before changing economic rates, capacity, unit costs or match pacing.
6. Read `gamedev-performance` + `frontline-unreal-quality` + `unreal-packaging` before calling a phase ready for Android. Use `frontline-localization` for English/Arabic product requirements only; its Godot autoload instructions do not apply to Unreal.

## Universal acceptance rule

`Inspect → Specify → Implement one coherent slice → Test contracts → Compile Unreal → Inspect in Editor → Review gameplay captures → Profile on Android → Keep or revert`.

- A source-contract PASS is not a C++ build.
- A generated GLB is not an Unreal-imported asset until the Editor import is run and inspected.
- A beauty render is not proof of gameplay readability.
- A 30/60 FPS target is not met until it is measured on the target device.
- No feature is complete without the player-facing behaviour, failure path, save impact and touch path being verified.


## Local development handoff — 31 December 2026

The high-spec Windows laptop is the primary local Unreal 5.9 development machine. See docs/FRONTLINE_LAPTOP_ONBOARDING_AND_HANDOFF_AR.md for the step-by-step clone, toolchain, compile, art-branch separation, physics/economy/AI sequence and Git synchronization rules. Read AGENTS.md and the router before any game-development task.
