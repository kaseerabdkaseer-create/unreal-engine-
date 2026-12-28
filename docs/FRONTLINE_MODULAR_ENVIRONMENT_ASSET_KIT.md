# FRONTLINE — Modular Environment Asset Kit

**Asset pack revision:** 27 models total (10 buildings, 8 units/vehicles, 9 environment assets).  
**Engine destination:** `/Game/FRONTLINE/Environment`.  
**Use:** original static environment art for the 900 × 900 m RTS development theatre. Models do not by themselves implement collision, pathfinding, bridge traversal, cover bonuses, destructibility or stealth.

## New modular environment assets

| Asset | Approx. footprint | Composition | Intended level-design use | Gameplay status |
|---|---:|---|---|---|
| `RoadStraight` | 8.95 × 20 m | Asphalt bed, shoulders, edge lines, centre dashes, drainage grates and end markers | Snap repeated 20 m modules into roads, base access lanes and industrial routes; axis is local Y | Static art only; road material does not yet change movement speed |
| `BridgeSpan` | 10 × 20 m deck; rail height ~6.7 m | Raised deck, concrete piers, edge beams, rail posts, truss braces and lane markers | Art module for crossing a water/lowland gap; modules can align end-to-end along local Y | Cinder Basin optionally spawns the imported bridge with `FRONTLINE_NavPassable`, opening only its transformed footprint through the tagged water cells. This is grid A* passability, not a dynamic nav link or height-aware bridge traversal; the mesh is non-colliding in this first pass. |
| `RockyCover` | ~14 × 11 m; height ~5.5 m | Asymmetric boulder cluster, small rubble and warning stakes | Breaks up open terrain, creates readable silhouettes and visual route landmarks | When imported, the development map optionally spawns it with BlockAll collision and `FRONTLINE_NavBlocker`/LOS tags. It blocks its A* footprint and can occlude LOS, but it does not grant a cover stat or damage/destruction behaviour. |
| `IndustrialBarrier` | ~1.4 × 16 m; height ~2.6 m | Concrete blocks, steel caps/reinforcement, hazard faces and reflector posts | Modular industrial perimeter, road divider or facility yard boundary | When imported, the development map optionally spawns it with BlockAll collision and nav/LOS blocker tags. It blocks its A* footprint and may occlude LOS; it has no damage/destruction state or cover bonus. |
| `WaterSurface` | 120 × 20 m channel; narrow bank strips | Dark-blue PBR water body, low-contrast ripple strips, sand shoulders, pale shoreline edge and end banks | Visual surface for the Cinder Basin water cut; local X is the channel's long axis | Static art with NoCollision; the separately tagged A* water-cut actor blocks vehicle routing. It is not animated water, water physics, a terrain depression or a height-aware river surface. |
| `AirfieldRunway` | 24 × 90 m strip | Asphalt bed, shoulders, white edge/centre/threshold markings and cyan edge beacons | Modular long axis along local Y; use as a visual runway behind a Hangar compound | Static art only; no aircraft take-off/landing physics or dynamic collision routing. |
| `AirfieldApron` | 46 × 38 m pad | Four painted VTOL parking stands, taxi lane, perimeter trim and stand lights | Place in front of a Hangar; painted stand positions visually correspond to the first four-slot parking layout | Static art only; it does not reserve parking or provide aircraft pathfinding by itself. |
| `AirTrafficControlTower` | 11 × 11 m footprint; ~22 m high | Raised glass control cab, radar dish, mast, signal rings and beacons | Landmark beside an airfield; visible at strategy zoom | Static art only; not an interactive tower or radar gameplay building. |

`AlloyDeposit` remains the resource-field landmark. `WaterSurface` was the sixth Environment asset; AirfieldRunway, AirfieldApron and AirTrafficControlTower expand the environment category to nine.

## Assembly rules

- Road and bridge segments use their local Y axis as the connection direction; place successive modules end-to-end and rotate them in 90-degree increments where needed.
- Cinder Basin now includes a first-pass 120 × 20 m blocked water-cut footprint. When `WaterSurface` is imported, it supplies the visible blue channel and sandy banks; otherwise an engine plane remains as a neutral visual fallback. When `BridgeSpan` is imported, its `FRONTLINE_NavPassable` footprint removes only its transformed cells from A*'s blocked set; if the asset is absent, units route around the water-cut ends. This is a grid-cell crossing rule, not a general navigation link or terrain-height traversal.
- RoadStraight modules are visual-only and use NoCollision. Imported RockyCover and IndustrialBarrier modules are spawned with collision and `FRONTLINE_NavBlocker` tags; their rotated mesh bounds close the corresponding 10 m A* cells. Keep optional assets away from base/Relay footprints and avoid sealing every flank.
- The current export combines all component meshes into one Static Mesh per asset. It is suitable for a module/prop placed as a single unit, not for animated bridge mechanisms or individual barrier destruction.
- Each asset receives an editable `.blend` source, a GLB runtime file, a PNG preview and a manifest entry with geometry/PBR metadata.
- Environment entries use `type: environment` and `movement_domain: static`, then import to `/Game/FRONTLINE/Environment`.
- AirfieldRunway uses local Y as its runway centreline; AirfieldApron is a separate 46 × 38 m module with four marked stands. Completed Hangar actors attach these three imported meshes as non-colliding child visuals: the apron aligns its four stands with the calculated parking points, the runway begins at the apron far edge and the control tower sits to the side. The components follow Hangar translation/rotation and stay hidden during preview/construction. Separately, `UFrontlineBuildSubsystem` reserves the combined airfield envelope for placement/move checks: other buildings, other Hangar reservations, resource deposits and map edges are checked before a Hangar can be placed; new buildings are blocked from an existing Hangar's apron/runway/tower reservation. This is a build-placement rule only, not mesh collision, ground navigation blocking, runway physics/landing collision or an interactive control tower.

## Visual quality gate

These are first modular blockouts, not final hero art. Review them at the actual oblique RTS camera and phone scale. The full fidelity ladder remains:

1. Confirm scale, footprint, pivots and silhouette in Unreal.
2. Refine final geometry and bevel transitions.
3. Validate UV density and PBR materials under the shared art bible.
4. Add LODs/collision and decide which objects block movement or LOS.
5. Add animation only to functional mechanisms that genuinely move.
6. Profile draw calls, triangles, texture memory and visibility traces on Android.

## Relation to the full map

These modules are a starter kit for environment assembly, not a finished terrain theatre. The development map now has three broad static ridge barriers in each theatre, plus a Cinder Basin water cut, optional WaterSurface art and optional BridgeSpan crossing. The main ground plane is still flat: height-following movement, traversable slopes/ramps, river bed depth, authored drainage, vegetation, full industrial/civilian landmarks, map boundaries and final minimap dressing are still required.


## Current Unreal theatre assembly — 28 December 2026

### Shared theatre obstacles
- Each theatre now spawns three broad ridge segments. They are static cube-mesh blockouts tagged `FRONTLINE_NavBlocker` and `FRONTLINE_LineOfSightBlocker`.
- `UFrontlineNavigationSubsystem::BuildBlockedCells` rasterizes the transformed local mesh footprint into the 90×90 A* grid. It uses the mesh's local bounds and inverse component transform, so rotated ridges block their oriented footprint rather than the larger world-aligned bounding box.
- The same static geometry participates in the Visibility line trace used by fog of war.

### Cinder Basin crossing
- A 120 × 20 m shallow water-cut blockout is tagged `FRONTLINE_NavBlocker` and `FRONTLINE_WaterBlocker`. It has no physical collision; it closes its cells in the custom A* grid. The dedicated WaterBlocker tag identifies the only blocked-cell set that a bridge is allowed to reopen.
- When `SM_BridgeSpan` exists at `/Game/FRONTLINE/Environment`, Cinder Basin spawns it with `FRONTLINE_NavPassable`. A* removes only overlapping cells recorded from `FRONTLINE_WaterBlocker`; it cannot erase a ridge, building or resource blocker.
- Two RoadStraight modules are placed as approach pieces on the route corridor. Roads use NoCollision and are decorative; they do not alter movement speed.
- If the BridgeSpan asset has not been imported, the blocked water cut remains and A* must route around its ends.

**Important boundary:** this is a flat-ground strategic obstacle layout. Units still move at the development floor's fixed elevation. The bridge crossing is a 2D grid passability opening, not a physically tested elevated bridge surface. No terrain-height sampling, slope traversal, water physics, cover bonus or destructible environment is implemented.


### WaterSurface assembly

- `WaterSurface` is a combined static mesh with a 120 × 20 m water body, subtle non-animated ripple strips, two narrow sand banks, light foam-edge strips and end banks.
- Its local X axis is the long direction of the channel. The Cinder Basin map rotates it by -45 degrees to follow the same channel axis as the A* water-cut footprint.
- WaterSurface uses NoCollision. A separate hidden/visual-independent blocker actor still marks the channel in A*; this keeps the map navigable even before the GLB is imported.
- The imported BridgeSpan is rotated across the channel, perpendicular to the water's long axis. Its `FRONTLINE_NavPassable` footprint opens only bridge cells in the blocked set.
- Water material, banks and bridge mesh have not been previewed together in Unreal Editor. The crossing is a flat-grid A* exception; no water volume, physics, heightmap depression or vehicle elevation-following is implied.
