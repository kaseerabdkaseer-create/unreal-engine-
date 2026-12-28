# FRONTLINE — Modular Environment Asset Kit

**Asset pack revision:** 23 models total (10 buildings, 8 units/vehicles, 5 environment assets).  
**Engine destination:** `/Game/FRONTLINE/Environment`.  
**Use:** original static environment art for the 900 × 900 m RTS development theatre. Models do not by themselves implement collision, pathfinding, bridge traversal, cover bonuses, destructibility or stealth.

## New modular environment assets

| Asset | Approx. footprint | Composition | Intended level-design use | Gameplay status |
|---|---:|---|---|---|
| `RoadStraight` | 8.95 × 20 m | Asphalt bed, shoulders, edge lines, centre dashes, drainage grates and end markers | Snap repeated 20 m modules into roads, base access lanes and industrial routes; axis is local Y | Static art only; road material does not yet change movement speed |
| `BridgeSpan` | 10 × 20 m deck; rail height ~6.7 m | Raised deck, concrete piers, edge beams, rail posts, truss braces and lane markers | Art module for crossing a water/lowland gap; modules can align end-to-end along local Y | Static art only; requires authored collision, navigation connection and a matching map/water gap |
| `RockyCover` | ~14 × 11 m; height ~5.5 m | Asymmetric boulder cluster, small rubble and warning stakes | Breaks up open terrain, creates readable silhouettes and visual route landmarks | No cover stat or LOS gameplay class yet; LOS will only be blocked where actual collision/Visibility geometry exists |
| `IndustrialBarrier` | ~1.4 × 16 m; height ~2.6 m | Concrete blocks, steel caps/reinforcement, hazard faces and reflector posts | Modular industrial perimeter, road divider or facility yard boundary | Static art only; no damage/destruction, blocking or cover bonus is implied |

The previous `AlloyDeposit` remains in the environment group as the fifth asset.

## Assembly rules

- Road and bridge segments use their local Y axis as the connection direction; place successive modules end-to-end and rotate them in 90-degree increments where needed.
- Do not use a bridge model unless the level contains a matching traversable gap and a separately authored nav connection. A bridge mesh is not a navigation link.
- Barriers and rocks are art modules until their collision and navigation response are deliberately configured in Unreal. Avoid accidentally sealing a route with decoration.
- The current export combines all component meshes into one Static Mesh per asset. It is suitable for a module/prop placed as a single unit, not for animated bridge mechanisms or individual barrier destruction.
- Each asset receives an editable `.blend` source, a GLB runtime file, a PNG preview and a manifest entry with geometry/PBR metadata.
- Environment entries use `type: environment` and `movement_domain: static`, then import to `/Game/FRONTLINE/Environment`.

## Visual quality gate

These are first modular blockouts, not final hero art. Review them at the actual oblique RTS camera and phone scale. The full fidelity ladder remains:

1. Confirm scale, footprint, pivots and silhouette in Unreal.
2. Refine final geometry and bevel transitions.
3. Validate UV density and PBR materials under the shared art bible.
4. Add LODs/collision and decide which objects block movement or LOS.
5. Add animation only to functional mechanisms that genuinely move.
6. Profile draw calls, triangles, texture memory and visibility traces on Android.

## Relation to the full map

These modules are a starter kit for environment assembly, not a finished terrain theatre. The 900 m blockout still needs authored height variation, drainage/river beds, cliffs, roads connecting the two bases and Relay corridor, industrial/civilian landmarks, vegetation, water material, map boundaries, minimap landmarks and matching ground-navigation/LOS collision.
