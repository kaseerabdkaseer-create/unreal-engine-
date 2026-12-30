---
name: unreal-niagara
description: "Unreal Engine 5.9 Niagara for FRONTLINE ambient, environmental, construction and interface-feedback effects, with mobile scalability and lifecycle checks."
license: "Adapted guidance; upstream source Apache-2.0"
metadata:
  project: FRONTLINE
  engine: Unreal Engine 5.9
  target: Android ARM64
  upstream: "https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/unreal/unreal-niagara"
  upstream_commit: "87a50afff22be42be0deb8f60c85fac1189794e"
  upstream_skill_blob: "419b931f018476e9cc62163220df75adb250584d"
---

# FRONTLINE — Unreal Niagara

Use Niagara for authored, readable, mobile-conscious visual feedback. This project adaptation focuses on environmental ambience, construction state, neutral technology, weather and interface feedback.

## Current project baseline (30 December 2026)
- `Unreal/FRONTLINE.uproject` targets Unreal Engine 5.9.
- `Unreal/Source/FRONTLINE/FRONTLINE.Build.cs` currently has no `Niagara` module dependency.
- The inspected `.uproject` does not explicitly list the Niagara plugin.
- No Niagara module/plugin change is part of installing this skill. Verify UE 5.9 plugin availability and the project's Android rendering path before enabling or referencing Niagara.

## Appropriate FRONTLINE uses
- Dust and wind variation across terrain.
- Weather and light environmental particles.
- Water mist or subtle surface ambience.
- Construction/upgrade progress cues and neutral facility status.
- Abstract energy, relay and research signals.
- Non-interactive background ambience that helps the world feel active without hiding gameplay information.

Keep effects readable from the RTS camera and avoid visual clutter over selection boxes, routes, objectives, resources and command UI.

## Workflow
1. Inspect the existing project descriptor, module rules, content naming and art direction before adding dependencies.
2. Decide whether the effect is environmental, gameplay feedback or UI feedback; state what information it communicates.
3. Author a Niagara System (`NS_`) and its emitters using a small number of reusable modules. Keep user-adjustable values in the User parameter namespace.
4. Choose CPU or GPU simulation based on particle count, required events/data access and measured Android support. Do not assume a desktop GPU setup is valid on mobile.
5. Set conservative fixed bounds where GPU effects need them. Test at the far and near camera distances so an effect does not disappear unexpectedly or cover important map elements.
6. Spawn effects only during runtime or through an intentional level setup path. Manage one-shot and looping lifetimes explicitly; reuse/pool frequent short-lived cosmetic systems where it measurably reduces overhead.
7. Add the `Niagara` module to `FRONTLINE.Build.cs` only when C++ actually includes or calls Niagara APIs. Enable the plugin in the project only when required by the installed engine and the chosen asset workflow.
8. Validate the system in Editor, test the Android renderer and measure GPU/CPU, overdraw, memory and frame-time impact on a physical device.
9. Document fallback behaviour for devices or quality presets where the effect is reduced or disabled.

## Quality gates
- The effect communicates one clear visual state and does not obscure RTS information.
- Parameters have stable names, units and documented ranges.
- Looping effects can be deactivated; one-shot effects clean up or return to a pool.
- Bounds remain valid while the effect is visible.
- Reduced-quality and low-end Android settings remain readable and performant.
- A render preview is not an Android performance result; record device and measurements.

## Related project skills
- `frontline-world-art` and `gamedev-art-direction` define the world look.
- `gamedev-lighting` defines how effects sit under the scene lighting.
- `gamedev-performance` owns mobile budgets and profiling.
- `frontline-game-quality` owns UE compile and Android device QA.

## Upstream attribution
Adapted from `unreal-niagara` in gamedev-skills/awesome-gamedev-agent-skills. Upstream repo commit: `87a50afff22be42be0deb8f60c85fac1189794e`; upstream skill blob: `419b931f018476e9cc62163220df75adb250584d`. The upstream repository is Apache-2.0; see `.agents/skills/THIRD_PARTY_LICENSES/awesome-gamedev-agent-skills-Apache-2.0.txt`.
