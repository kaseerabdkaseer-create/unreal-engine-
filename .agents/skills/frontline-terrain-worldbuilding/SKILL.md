---
name: frontline-terrain-worldbuilding
description: >
  Design, generate, integrate and validate original FRONTLINE RTS terrain and maps:
  mountains, ridgelines, valleys, passes, plateaus, deserts, snowfields, coastlines,
  roads, rivers, rock scatter, biome masks and playable navigation. Use with Unreal
  Engine 5.9, Android-first performance budgets and reproducible generation.
---

# FRONTLINE terrain and world building

Use this skill whenever a task creates, changes or reviews a battlefield map, Landscape,
mountains, valleys, roads, water, rock formations, forests, biome transitions or environmental
scatter. This is a project-specific guide, not a third-party plugin.

## Project constraints

- Target Unreal Engine 5.9; Android is the first release platform.
- Keep the map readable from the actual RTS gameplay camera at normal zoom, not only from
  close-up editor or cinematic views.
- Prefer coherent, authored landforms and predictable gameplay over noisy detail.
- Keep generation reproducible: every map has a named version and seed; changing decoration
  must not unexpectedly reshape the terrain.
- Prefer baked/editor-time generation and instanced static meshes for rocks and vegetation.
  Runtime generation is allowed only after a measured Android performance test.
- Do not assume Nanite, Lumen, runtime GPU grass or World Partition is required or affordable.
  Select engine features based on the actual map size, target devices and measured cost.
- Keep all FRONTLINE art original. References inform general craft, not copied maps or assets.

## Required workflow

1. **Read the map brief.** Record playable bounds, starting areas, resource areas, objectives,
   water boundaries, environmental theme, expected camera angle and target Android device tier.
2. **Graybox before detail.** Block out the map with simple height zones, roads, barriers and
   resource/objective markers. Review the full map from the RTS camera.
3. **Design the landform structure.** Use a few primary forms (mountain spine, basin, valley,
   plateau, coastal shelf) and secondary forms (ridges, gullies, ledges and rock shelves).
   Avoid uniform random bumps and avoid making every mountain a symmetric cone.
4. **Generate deterministically.** Use a dedicated seed per system (elevation, moisture/biome,
   erosion/detail, decoration). Save the seed, generator version and parameters with the map.
   Separate random streams so changing tree placement does not change mountain geometry.
5. **Shape the elevation field.** Start with low-frequency terrain masses; add medium-scale
   ridges and valley structure; add restrained high-frequency detail last. Use normalized
   coordinates so scale stays consistent across map sizes. Consider ridged noise for mountain
   spines, terraces for deliberate plateaus and distance masks for coastlines/islands.
6. **Build biome masks.** Keep elevation and moisture fields independent. Author thresholds for
   desert, scrub, grass, forest, rock and snow. Blend transitions by slope and height; do not
   place trees on cliffs or snow below the intended elevation band.
7. **Scatter with spacing rules.** Use Poisson-disc or jittered-grid placement, then filter by
   biome, slope, height, gameplay clearance and minimum spacing. Keep roads, base footprints,
   resource nodes, objectives and navigation corridors free of decorative clutter.
8. **Integrate with Unreal.** Import a validated heightmap into Landscape; set landscape scale
   from measured world dimensions and height range. Define named material layers and verify
   their weights. Use UE 5.9 PCG or editor-time scripts for rock/foliage placement only after
   verifying the required plugins and APIs in the installed editor. Keep generated data
   reproducible and source-controlled where practical.
9. **Validate navigation and match fairness.** Check that each intended start can reach the
   important gameplay regions; test roads, passes, bridges, slope limits and obstacle clearance
   with the real RTS unit movement/navigation. Confirm both sides have understandable routes and
   that decorative cliffs do not create accidental soft-locks.
10. **Profile and review.** Capture overview, normal gameplay zoom and close inspection. Measure
    Landscape component count, texture memory, draw calls, foliage/PCG instance counts, loading
    and frame time on target Android hardware. Reduce or bake costly detail before adding more.

## FRONTLINE terrain acceptance gate

A terrain/map revision is not accepted until it has:

- A saved brief, seed, generator version and parameter set.
- A clean heightmap/landform review with no clipping, spikes, holes or unintended seams.
- Distinct mountain silhouettes, readable valleys and passes, and deliberate flat build areas.
- Biome transitions that match the map theme and slope/elevation.
- Navigation checks for all required routes and key locations using project movement rules.
- Clear separation of playable space from blocked/unsafe-to-enter space.
- RTS-camera captures at overview and normal zoom, plus a slope/navigation debug view.
- A documented Android performance result or an explicitly pending device-validation status.

## External references to consult

- `procedural-gen` from `gamedev-skills/awesome-gamedev-agent-skills`: use its deterministic
  generation, noise terrain, ridges, terraces, biome mapping and scatter concepts. Its shipped
  examples include Godot/Unity mappings; adapt algorithms to FRONTLINE's UE 5.9 pipeline rather
  than assuming a ready-made Unreal implementation.
- `level-design` from the same collection: use its authored blockout, route, pacing and
  reachability principles. Ignore platformer jump-specific examples; adapt checks to RTS map
  connectivity, objectives, base placement and unit movement.
- `scenario-unreal-world-building` from `scenario-labs/skills`: an Unreal-specific candidate
  for Landscape, PCG, HLOD and streaming. Review its companion requirements and scripts before
  importing; it was tested on macOS/Apple silicon, so Windows 11 and Android use must be verified.

## Explicit exclusions

- `Terrain3D` is Godot-specific and is not part of the Unreal pipeline.
- Do not add third-party plugins, paid assets or cloud services without a separate compatibility,
  licence, security and cost review.
- Do not mark a map complete because a heightmap rendered successfully; Unreal import, navigation,
  gameplay-camera review and Android profiling are separate gates.
