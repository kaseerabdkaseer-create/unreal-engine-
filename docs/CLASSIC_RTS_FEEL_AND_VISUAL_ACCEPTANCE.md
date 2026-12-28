# FRONTLINE — Classic RTS Feel, World Scale and Visual Acceptance Contract

**Date:** 28 December 2026  
**Engine:** Unreal Engine 5.9 / C++  
**Initial platform:** Android ARM64, landscape, offline skirmish  
**Design reference:** Command & Conquer: Generals / Zero Hour at the level of genre conventions and player experience only.

## 1. Product decision

FRONTLINE will first reach the standard of a complete classic base-building RTS: a large readable battlefield, responsive group commands, memorable bases, visible economy, production, scouting, map information, rival pressure and meaningful tactical choices.

Only after that foundation is reliable will the project spend its main effort on additional FRONTLINE signature systems and distinctive high-end art polish. The final goal is a more refined modern presentation than an early-2000s RTS while retaining the immediate readability and strategic rhythm that made the reference enjoyable.

This is a **functional and experiential reference**, not a reproduction brief. Do not copy Generals' names, factions, maps, exact UI, text, models, textures, icons, sound, cinematics or proprietary values. Every FRONTLINE production asset and interface element must be authored for this game.

## 2. Reference study and design translation

The Generals PC manual documents the core screen as a battlefield with a contextual command area, radar/minimap, money and power readouts, production queue and General progression. It also documents movement/attack modes, waypoints, formation commands, supply collection, vision/shroud and cancellation of queued production. The World Builder manual adds practical level-design considerations: base-room, map boundaries, terrain passability, layout, and global time-of-day/light settings.

FRONTLINE translates those principles into its own Android-first command deck, economy, original unit roles, Relay objectives, map art and touch gestures.

### Core gameplay screen

- The battlefield is the largest continuous view and remains the visual focus.
- A compact resource/power strip communicates Credits, Alloy, Energy, storage, income and power balance.
- The minimap shows the map state the player is allowed to know, objectives, resources, friendly units, permitted contacts and the current camera rectangle.
- A contextual command deck changes according to the selected units/building.
- Production is represented by readable unit/building cards and a persistent queue with icon, progress, order and cancellation.
- A mission/objective chip remains visible without covering the battle.
- Secondary systems open as short illustrated panels, not paragraphs of tutorial text over the battlefield.

### Camera target

The Unreal development camera now uses an oblique 55-degree orthographic RTS view with screen-relative pan, zoom and a ground-footprint calculation shared by the fog overlay and minimap. This is the first camera implementation pass; it still needs an Unreal Editor capture and touch/device review.

The target is a **Generals-like oblique tactical RTS view**: enough pitch to show the height and fronts of buildings and the side profiles of vehicles, while keeping the map legible and selection precise. The camera must support high-altitude strategic overview and a closer inspection zoom, with smooth interpolation, map boundaries, minimap focus and saved camera bookmarks.

Acceptance:
1. A player can identify the Command Hub, production facilities, main routes, resource fields and objective locations at normal play zoom.
2. Zooming out preserves unit/facility/ownership readability without turning the field into a mass of UI markers.
3. Zooming in reveals authored building form, terrain height, service-yard detail and unit silhouettes.
4. The camera does not clip through the ground or hide important map regions at supported aspect ratios.
5. The same asset is reviewed at near, default and far gameplay zoom; a beauty render alone is insufficient.

## 3. Mixed army selection and classic command feel

A selected army is a single command group even when it contains different FRONTLINE roles and movement domains.

Required behaviour:
- Box selection can contain any mix of friendly operational ground and air units.
- Control groups preserve that mixed selection.
- One ground destination command is dispatched to every selected unit.
- Each unit's own movement domain chooses its movement implementation; the controller does not silently split the group or discard aircraft.
- LINE, COLUMN and WEDGE slots rotate with the vector from group centre to destination, not fixed world X/Y axes.
- Slot spacing respects the largest selected footprint; units still need their own local navigation/avoidance so a formation target is not mistaken for a guarantee of collision-free pathing.
- The player sees a short order marker at the intended destination and clear feedback if a member cannot reach its slot.
- Separate command intents remain distinct: MOVE, ATTACK, ATTACK-MOVE, HOLD/GUARD, STOP, REPAIR, CAPTURE and RALLY.
- A changed command replaces incompatible previous intent; invalid targets are cleared safely.
- Waypoints let the player chain several destinations into one route.
- Control-group selection and minimap camera bookmarks are separate features; neither should unexpectedly issue a movement command.

Android interaction must preserve the same command meanings:
- tap friendly entity = select;
- long press + drag = group selection with a visible marquee;
- tap ground with a selection = move;
- tap a visible opposing contact = the appropriate in-game command;
- one-finger camera pan and two-finger pinch/pan remain distinguishable from button presses and selection.
UI controls always take priority over battlefield clicks.

## 4. Map scale and authored world design

### Scale reference

The Generals World Builder manual recommends different map tile dimensions for different player counts, including 250×250 for two-player maps, 350×350 for single-player and 4–6 player cases, and 450×450 for eight-player cases. These are World Builder tile dimensions, **not official metre measurements**.

A community C&C Labs review guideline estimates a 300×300 Generals map at roughly 3,000 feet across (about 914 metres). Using that community estimate only as a conversion reference gives:
- 250×250 ≈ 762 m,
- 300×300 ≈ 914 m,
- 350×350 ≈ 1,067 m,
- 450×450 ≈ 1,372 m.

These metre values are derived approximations, not EA specifications. Map shape, playable boundary, terrain scale and camera height all affect the actual experience.

### FRONTLINE target

The Unreal development blockout now spans approximately 900 × 900 m. The floor, camera bounds, minimap, fog grid and ground A* grid share that square boundary; fog/navigation use 90×90 cells at 10 m per cell. The two starting bases are separated by about 410 m, with three Relay objectives along the central corridor. Each theatre now has three tagged ridge obstacles that close A* cells. Cinder Basin adds a 120 × 20 m water-cut obstacle and an optional BridgeSpan passable footprint, plus two road approach meshes. This is still a flat-ground blockout: units do not yet follow variable terrain elevation, and the bridge is not a runtime-tested elevated surface.

Planning target:
- First full two-side skirmish: approximately 300×300-equivalent, around 0.9 km of authored playable width.
- Larger single-player/campaign theatre: approximately 350×350-equivalent, around 1.0–1.1 km.
- Larger multiplayer-sized map dimensions can be considered later, after profiling Android pathing, visibility and rendering.

Do not simply stretch the current ground plane. Every extra metre must support meaningful travel, base expansion, objectives, resource access, flank routes or scenery that communicates the world.

### Every map must have

- A measurable playable boundary and a clear visual edge.
- Two authored base areas with sufficient construction room for the planned building set.
- Main routes, secondary routes, bottlenecks and optional longer approaches.
- Elevation, cliffs/impassable borders, water and terrain types with explicit passability.
- Resource fields, neutral locations, objectives and spaces between them that make travel time matter.
- Road/bridge/river crossings and authored cover/landmark zones where appropriate.
- Environmental layers: terrain material, paths, vegetation/rocks, industrial or civilian landmarks, distant skyline and atmospheric depth.
- A minimap composition that remains readable at phone size.
- Spawn, build, navigation, fog and objective tests.
- A distinct theme and lighting setup without changing gameplay readability.

Do not list a map as playable until its terrain, routes, building areas, objectives, lighting, minimap and AI navigation have been tested.

## 5. Scouting, fog and information rules

The information system has three explicit terrain states:
1. **Unexplored:** no terrain detail or opponent presence is revealed.
2. **Discovered but unseen:** terrain remains visible, but current enemy units/buildings are not shown.
3. **Currently visible:** valid units and structures can be displayed and targeted according to gameplay rules.

Additional requirements:
- Unit/building vision radii and detection rules are data-driven.
- A scout role should provide a meaningful information advantage without becoming a mandatory answer to every situation.
- Temporary radar/sweep effects show their duration and reveal only what their rule allows.
- Optional last-known-contact markers may show a stale, non-live contact and must visibly age out.
- Enemy actors outside current vision are not rendered as live targets or exposed to UI/AI state.
- The AI must not read hidden player units through fog unless a fictional in-game reveal rule explicitly allows it.
- Concealment, detection and radar are abstract fictional game-state rules only; they are not intended as real-world field or operational guidance.

## 6. Buildings, production and animation

Every building needs an identity that can be understood from its silhouette and role.

For every production building:
- A unique silhouette, footprint, height and readable entrance/output point.
- Correct placement footprint, collision and navigation footprint.
- An illustrated selection/production panel with costs, time, prerequisites and live queue.
- Progress feedback in the world and selected-building UI.
- Clear operational/disabled/under-construction states.
- A rally point for newly produced units.
- Opening/closing doors, machinery or lights only where those animations improve function/readability.
- A proper service/exit area so units do not spawn inside the building or overlap each other.

Construction is not complete because an actor changes colour. It needs a visible construction state, staged progress and a distinct completed silhouette.

## 7. Original asset production ladder

All hero-facing art follows the same ladder. Do not multiply low-detail placeholders and call the art set complete.

| Gate | Deliverable | Acceptance |
|---|---|---|
| A0 — Reference/purpose | Original design brief and proportion sheet | Clear role, size, camera readability, licensed study reference |
| A1 — Blockout | Grey model and correct pivot | Recognizable silhouette at default RTS zoom |
| A2 — Final form | Refined geometry, clean topology, bevels and functional parts | Correct proportions, no stray geometry, stable silhouette |
| A3 — Surface | UVs, shared material family, Base Color/Roughness/Normal and AO where useful | Coherent PBR response and texel density |
| A4 — Rig/animation | Semantic pivots/bones and named clips | No sliding, popping or incorrect pivots; each moving component has a reason |
| A5 — Unreal integration | Imported mesh/materials, simplified collision and LODs | Correct scale, axis, pivot, normals, textures and collision |
| A6 — Lighting/camera review | Unreal gameplay captures at near/default/far zoom | Reads as one coherent game, not a catalog of unrelated models |
| A7 — Android proof | Target-device capture and profiler result | Stable memory, temperature and frame-time budget |

### Required first representative set

Before authoring the full roster at final quality, finish one representative:
- production building (for example Workshop or Hangar);
- ground vehicle (for example Sentinel or Vanguard);
- aircraft (Wraith);
- terrain/environment patch;
- base-to-map lighting setup.

Import, inspect and profile this small set. Only then multiply the proven material, scale and LOD rules across the asset library.

### Animation coverage

- Ground vehicles: idle, moving, turning, braking/stopping, suspension/track or wheel motion appropriate to the model, simple lights and doors.
- Aircraft: grounded idle, lift/fan motion, take-off, cruise, turn/bank, hover if role supports it, landing, parking/service state.
- Buildings: construction stages, doors/bays, rotating/signalling elements, production state and damage/disabled feedback.
- Units/crew, if introduced: idle, locomotion, interaction and hit/disabled states with rig and clip validation.
- Environmental objects: low-cost wind, flags, foliage and ambient machinery loops where they improve atmosphere.

Use stable semantic pivots and clip names. Movement speed and animation stride must agree. Effects must not obscure minimap/objective information.

## 8. Lighting, atmosphere and art cohesion

- Establish one world-level time-of-day and lighting direction per map.
- Use an intentional key/fill/rim hierarchy for selected/hero objects; distant objects use cheaper shadow treatment.
- Static environment lighting should be baked or otherwise optimized where practical; dynamic shadows are reserved for important gameplay-visible objects and tested on Android.
- Use distance fog/atmospheric depth to separate base, mid-ground and skyline without hiding units or the objective.
- Shared master materials and controlled color roles unify the whole asset library.
- Surfaces must read as concrete, painted metal, steel, glass, rubber, dust, rock or vegetation, not one generic glossy material.
- Surface damage, emissive accents and decals are restrained and have gameplay/state meaning where possible.
- Take captures at default play zoom first. Close-up beauty shots are supporting evidence, not the primary quality gate.

## 9. Performance and quality

All budgets are provisional until measured on representative Android devices. Keep a margin instead of spending the full frame budget.

Track per build:
- device model, Android version, renderer, resolution, quality tier and session duration;
- visible unit/building count, triangles, material slots, draw calls, shadow casters and texture memory;
- median and p95 frame time, peak memory, loading times and thermal behaviour;
- input-to-order latency and map/fog update cost.

Use LODs based on screen coverage, spatial instancing for repeated scenery, shared material atlases, simplified collision and distance culling. Never merge an entire map into one uncullable mesh. Do not describe a visual asset or system as finished from source checks alone.

## 10. Production order and gates

### Phase 1 — Classic RTS feel
Camera, battlefield framing, large map foundation, mixed group selection/commands, formations, waypoints, minimap, fog/shroud, build/production/economy, capture objectives, control groups, rival AI and match results.

**Gate:** a full offline skirmish can be completed using touch controls, with a large map, mixed army commands and readable visibility rules.

### Phase 2 — Full visual quality pass
Complete representative building, ground vehicle, aircraft and environment assets through geometry, PBR, animation, Unreal import, lighting and Android profile. Then bring the rest of the roster to the same bar.

**Gate:** representative assets pass the real gameplay-camera and device tests; placeholder primitives are not used in hero-facing views.

### Phase 3 — Breadth and FRONTLINE signatures
Expand the five theatres, building/unit roster, doctrine/research, richer campaign, airbase recovery and later naval systems. FRONTLINE-specific identity grows on top of a proven classic RTS foundation.

**Gate:** each new system changes player decisions, has a UI surface, is saved correctly and passes a repeatable scenario.

### Phase 4 — Release
Complete a whole skirmish flow, Arabic RTL/English LTR, tutorials, save/load, accessibility, target-device performance, packaging and install tests.

**Gate:** an installable Android APK completes a full match and survives save/restore on a real device.

## 11. Research sources

- EA Pacific, *Command & Conquer: Generals — UK PC Manual*:  
  https://files.cncnz.com/generals/Command_and_Conquer_-_Generals_-_UK_Manual_-_PC.pdf
- EA Pacific, *Command & Conquer: Generals World Builder Manual*:  
  https://files.cncnz.com/generals/CCGWBpcMAN.pdf
- CNC Labs, map review guidelines and community scale estimate:  
  https://www.cnclabs.com/maps/review-guidelines/
- CNCNZ, Zero Hour reference portal (screenshots, structures, units and generals material):  
  https://cncnz.com/games/zero-hour/
- MobyGames, published Generals screenshots for composition study:  
  https://www.mobygames.com/game/8387/command-conquer-generals/screenshots/

These references are for game-design study. Production content must be new and original.


## Waypoint routes — implemented first pass

- Desktop: hold Shift and issue successive right-click ground orders to append route points. A normal right-click without Shift replaces the current order and clears its route queue.
- Android: select a squad, tap the **ROUTE** command-deck button, then tap successive ground points. Tap ROUTE again or press Cancel to leave route mode.
- One command is dispatched to every selected operational unit, including mixed ground/air selections. Each unit owns its route queue and movement implementation.
- Each unit stores up to eight queued waypoints in addition to its current destination.
- Ground units compute a separate navigation path for each leg. Aircraft take off once, remain at cruise altitude through intermediate waypoints, and only begin landing after the final queued point.
- Attack, repair, hold and stop replace the movement intent and clear queued route points.
- The minimap route preview uses the active ground unit's actual A* path points for its current leg, then appends queued future waypoint intents. Air units preview the direct leg between their current destination and queued points. The preview follows the first selected unit that is moving; it does not yet draw each member's formation-offset path.
- SaveGame schema v12 stores pending waypoints for moving units. Legacy saves v1–v11 load with an empty route queue.

**Acceptance still required:** test eight points, route replacement, a blocked middle leg, mixed ground/air routing, an aircraft receiving another point during descent, save/load while partway through a route, and actual touch gesture behaviour in Unreal Editor/device. The source-contract suite does not prove that the visual route is easy to read or that every leg is reachable.


**Surveyor save behaviour:** a Surveyor with an empty cargo hold restores its active move and queued route points from v12. If it is carrying Alloy, the saved cargo-delivery behaviour takes priority; its previous manual route is not resumed until the cargo is delivered.


## Mutual scouting and fair opponent information — implemented first pass

- The player and rival now have separate current-visibility grids. Friendly units/buildings and friendly-owned Relays reveal the player's grid; rival units/buildings and rival-owned Relays reveal the rival grid.
- The player-facing fog still hides rival 3D units/buildings outside current player visibility. Discovered terrain remains in the player's persistent exploration grid.
- Rival AI gathers player-unit and player-building contacts only when their current positions are inside the rival visibility grid. Actor existence or raw world iteration alone is not sufficient to create a contact.
- Nearby rival combat units may respond to currently visible contacts. Surveyors/Engineers retain their specialist jobs, Wraith remains reconnaissance, and only Skyguard is allowed to select an airborne unit as a target.
- Either team abandons a direct attack when its opposing target leaves that team's current visibility grid. Neither side continues chasing a live hidden transform through fog.
- Rival current visibility is derived each update and is not saved as stale discovery. Player discovery remains the saved exploration record.

**Acceptance still required:** test player and rival units entering/leaving each other's sensor radius, a hidden unit passing near an objective without triggering AI response, visible ground and air contacts (with/without Skyguard), both sides cancelling attacks when the target leaves sight, a search of the stored last-known point, and visibility after save/load. Current source tests do not prove the in-Editor or device experience. Sensor coverage starts as a radius, but candidate grid cells now require a visibility line trace through static geometry. The query ignores mobile units and Relay actors to prevent squads from hiding each other. Heightmap-specific line-of-sight, terrain-specific concealment values and cover bonuses are not implemented yet.


### Last-known-contact memory — implemented first pass

- When the rival team sees a player unit/building, it records the contact's location and category at the time of observation.
- If the contact leaves rival visibility, the AI may assign one nearby unit to search that stored location for a short period (8 seconds by default).
- Search orders use the saved `LastKnownLocation`; the planner never reads the hidden actor's current transform to update the search destination.
- A search unit moves to the stored position and holds there when it arrives. It does not receive a live attack target from an unseen contact.
- Memory expires when the time window passes or the referenced actor is destroyed. It is not persisted across save/load in this slice; it is rebuilt from newly observed contacts after loading.

Acceptance: reveal a contact, move it while hidden, verify the rival heads to the former location rather than following the new one, verify the memory expires, and verify a reappearing visible unit refreshes its stored location.


### Static-geometry line-of-sight — implemented first pass

- Sensor coverage is still bounded by each unit/building/Relay's vision radius, but a candidate fog cell is revealed only when a sensor-to-cell line trace does not hit an occluding static object.
- The query uses the Visibility collision channel. The observing actor, all mobile unit actors and Relay actors are ignored; static building/world geometry can block the ray.
- Each team's cell is tested once per visibility update even when multiple sensors overlap it, reducing repeated traces on Android.
- Player and rival visibility use the same occlusion rule but write to separate current-visibility grids.
- The current development map is a flat blockout. Real terrain height variation, per-material concealment, foliage-specific obstruction, and detailed cover bonuses still need authored geometry and runtime tests.

**Required Editor/device checks:** place a static wall/building between sensor and target cells; verify visibility is blocked behind it but clear around its edge; move a squad through an open area and confirm friendly units do not occlude one another; compare overlapping sensors and measure the 0.25-second visibility update cost.


### Hidden-target command guard — implemented first pass

- A unit's attack command checks the attacker's team's current-visibility grid before accepting an opposing unit/building as a target.
- The player world-click handler repeats the player-visibility check before using an opposing actor hit. If a hidden actor still participates in collision queries, that hit is rejected and its impact point is not converted into a movement destination.
- This guard complements the rival AI's visibility-filtered contact list and the runtime cancellation of attacks against contacts that leave vision.

Acceptance: attempt a direct attack on a discovered-but-currently-unseen unit/building; it must not be accepted. Move the target into visible cells and confirm the same order becomes available. Check both player and rival attack-command paths.


### Android viewport-aspect camera bounds — implemented first pass

- Camera edge clamping now asks the active PlayerController for the actual viewport width and height, then calculates the visible ground footprint using that aspect ratio.
- The minimap camera frame and fog overlay already use the viewport's measured aspect ratio, so the edge clamp now uses the same source instead of assuming 16:9.
- A 16:9 fallback remains for cases where no active viewport/controller is available.
- Acceptance still requires editor/device capture at 16:9 and a wider Android landscape ratio; check all four map edges, minimap frame, pinch zoom and one-finger pan.


## Modular environment blockout kit — added 28 December 2026

The 900 m theatre now has five additional original Blender environment modules alongside AlloyDeposit:
- `RoadStraight`: repeatable straight asphalt/shoulder/drainage segment.
- `BridgeSpan`: raised deck, piers, rails and under-truss art module.
- `RockyCover`: asymmetrical rock berm and rubble cluster for terrain composition.
- `IndustrialBarrier`: repeatable concrete/steel perimeter module.
- `WaterSurface`: blue 120 × 20 m water channel with sandy banks and light shoreline edges.

See `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md` for footprints, local axes, intended map use and limits. These are static meshes; collision blocking, bridge traversal, cover rules and destructibility are not implemented by the generator.


### Theatre obstacles and bridge footprint — implemented first pass

- Static mesh actors tagged `FRONTLINE_NavBlocker` are converted into blocked A* cells using their transformed mesh footprints. Rotation is respected through inverse component transforms.
- Ridge blockouts in both theatres carry nav-blocker and line-of-sight tags, so the routes avoid them and the fog trace can be occluded by their collision.
- Cinder Basin adds a shallow 120 × 20 m water-cut plane tagged as an A* blocker. The plane itself has no physical collision.
- If WaterSurface is imported into `/Game/FRONTLINE/Environment`, it supplies the channel appearance; otherwise the map keeps an engine-plane fallback. It is NoCollision and has no water physics.
- If the BridgeSpan mesh is imported, it is spawned with `FRONTLINE_NavPassable`; its transformed footprint removes only cells recorded from `FRONTLINE_WaterBlocker` from A*. It cannot clear rock/building/resource blockers. Without the imported asset, the water cut remains blocked and routes go around the ends.
- RoadStraight approach pieces are decorative (NoCollision); RockyCover and IndustrialBarrier optional imports are tagged as blockers.

**Still not complete:** variable ground height, slope-following movement, a physically tested bridge deck, terrain material/water shader, cover bonuses and destruction. The current system remains a flat-height A* blockout with authored impassable/passable footprints.
