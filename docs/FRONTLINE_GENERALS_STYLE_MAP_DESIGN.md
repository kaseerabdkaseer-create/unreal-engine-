# FRONTLINE — Generals-Style Battlefield Map Blueprint

**Status:** Design baseline for the first playable theatre  
**Engine:** Unreal Engine 5.9 / C++  
**Target:** Android ARM64, landscape RTS  
**Reference:** Command & Conquer: Generals / Zero Hour — visual grammar and classic RTS readability only  
**Map working title:** Desert Front

---

## 1. Decision: the visual target

The first FRONTLINE battlefield should feel like a grounded, early-modern military RTS theatre in the same broad visual family as Generals: believable desert terrain, practical military installations, industrial/civilian infrastructure, readable roads, natural rock formations, and strong daylight.

This direction builds on FRONTLINE's existing industrial identity while choosing the grounded military setting, natural terrain, clear landmarks and readable battlefield composition associated with classic RTS games. Keep cyan and warm amber as restrained faction/readability accents rather than broad surface colours. FRONTLINE keeps its own names, factions, silhouettes, interface, assets, and world fiction. It does **not** copy Generals maps, models, textures, logos, UI, dialogue, sounds, or exact layouts.

### What the player should feel

- A large, continuous battlefield rather than a decorative diorama.
- Two opposing bases with enough room to expand.
- Several understandable approaches between the bases.
- Valuable central ground that creates conflict without forcing one narrow choke.
- A believable place: terrain, roads, water, structures and debris appear for understandable geographic or industrial reasons.
- A clear tactical picture at the normal RTS camera zoom.

### What to avoid

- Broad cyan/orange sci-fi surfaces, glowing trim everywhere, holographic decoration, excessive emissive lighting.
- Random noise bumps, evenly spaced rocks, repeated identical tree rows, perfectly symmetric hills.
- A map that is beautiful only in a close-up screenshot but unreadable from the gameplay camera.
- Dense scenery inside construction footprints, resource access, unit routes or objective interaction areas.
- Unmeasured runtime procedural generation on Android.

---

## 2. First-map identity: Desert Front

**Biome:** dry rocky desert plateau with an industrial borderland.  
**Time:** clear natural daylight, slightly warm sun, neutral/cool sky fill.  
**Weather:** dry air with restrained distance haze; no heavy dust storm in the baseline match.  
**Density:** medium-rich overall; open strategic lanes, detailed base yards and map shoulders.  
**Mood:** practical, rugged, sun-exposed and military — not post-apocalyptic fantasy and not glossy science fiction.

### Palette roles

| Role | Direction |
|---|---|
| Main ground | muted sand, ochre, dusty beige |
| Secondary ground | dry earth, gravel, desaturated brown |
| Rock | warm grey, sandstone, dark mineral faces |
| Roads | faded asphalt or compacted earth, visibly worn edges |
| Concrete | sun-bleached grey-beige with restrained staining |
| Painted metal | muted olive, sand, grey-green, weathered military paint |
| Bare metal | dark steel, restrained highlights |
| Vegetation | sparse olive/sage scrub; concentrated in suitable low/wet areas |
| Water | muted natural blue-green; limited to a clear channel or basin |
| Gameplay accents | faction colour only on readable signals, selection and ownership states |

Faction colours must not recolour entire buildings or terrain. Shape, value and iconography must also communicate ownership and state.

### Material character

- Ground: matte, dusty, varied roughness; no plastic shine.
- Rock: layered strata, broken silhouettes, erosion and scale variation.
- Concrete: rough, sun-worn, chipped edges and subtle stains.
- Painted metal: worn paint on exposed edges, restrained rust, bolts and service panels.
- Roads: slightly smoother than surrounding terrain, with shoulders and believable joins.
- Water: low-gloss natural surface; avoid mirror-like reflections that compete with units.

---

## 3. Map scale and the current authored map

The currently recovered local map has a floor actor with bounds of approximately **200 m × 200 m**. Its known strategic markers are:

- Player Command Hub near (-70 m, -70 m).
- Enemy Command Hub near (+70 m, +70 m).
- Three Alloy deposits near (0 m, 0 m), (-40 m, -40 m), and (+40 m, +40 m).

These are measured starting facts, not proof that the current playable map is correctly scaled. Three distinct dimensions must be reconciled before the environment pass:

- The recovered local authored map's floor bounds measure about **200 m × 200 m**.
- `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` sets the first full two-side skirmish target at approximately **900 m × 900 m**, with starting bases about 410 m apart.
- `docs/ART_DIRECTION_BIBLE.md` records a **552 × 552 world-unit** playable theatre and a **1400 × 1400** ground plane, without establishing in that entry that those units are metres.

The classic-RTS contract also cites a 250×250 World Builder tile reference for a two-player map, and gives a community-derived approximate conversion. World Builder tiles, Unreal centimetres/world units, Godot units and measured metres must not be silently treated as interchangeable. Treat the local floor, authored map assets and source/documentation as separate evidence until measured in the same Unreal level. The 200 m local map is a compact test layout, not accepted as the final Generals-scale theatre.

### Scale decision gate

Before adding detail, compare:
1. actual floor bounds and mesh scale;
2. base mesh footprints and intended building placement areas;
3. unit radius, speed and expected travel time;
4. resource field spacing and gather/return time;
5. the orthographic RTS camera footprint;
6. Android rendering, navigation and memory budgets.

If the current 200 m square cannot support meaningful expansion, three routes and useful travel time, enlarge/rebuild the terrain foundation before environmental dressing. Do not stretch the floor blindly and do not move the saved strategic markers manually as a workaround. Keep the existing marker tags as the authoritative authored-map inputs.

---

## 4. Strategic composition

The first map should use a **three-approach structure** between the opposing diagonal bases. Exact paths are authored only after the measured playable bounds and movement rules are confirmed.

### Route A — Ridge approach

- Runs along one outer shoulder of the battlefield.
- Uses low ridges, rock shelves and shallow passes to create partial concealment and a longer flank.
- Must remain navigable for the intended ground-unit classes.
- Avoid narrow decorative gaps that accidentally trap vehicles.

### Route B — Central basin

- The clearest and most legible route.
- Connects the central Alloy area and the main neutral landmark.
- Broad enough for groups to manoeuvre and for two forces to meet without a single-file bottleneck.
- The central resource is visible and contestable, but not placed directly on a mandatory movement line.

### Route C — Industrial/service approach

- Uses a road, service yard, industrial barriers and, if scale allows, a bridge or water crossing.
- Offers a more structured route with recognizable landmarks.
- The road is a guide, not a hard rail: units must be able to leave it where terrain rules allow.

### Fairness rules

- Both bases need comparable construction area and at least two viable approaches.
- No base should have an unavoidable high-ground firing advantage.
- Resource access, route length and cover opportunities should be comparable in strategic value, not necessarily mirror-identical.
- The central objective/resource should be contestable from more than one direction.
- No decorative rock, water edge or bridge should silently block pathfinding.

---

## 5. Environment layers and asset use

Build the scene in layers. Do not place every prop at once.

### Layer 1 — playable ground

- Large coherent landform masses: plateau, basin, ridges and shallow gullies.
- Explicit buildable pads near both bases.
- Clear passability masks for ground, cliff, water and blocked areas.
- Broad low-frequency terrain variation first; medium ridges second; restrained small detail last.

### Layer 2 — roads and crossings

Use the current assets where their dimensions and pivots fit:

- `RoadStraight` — modular road segments and service-yard connections.
- `BridgeSpan` — only at a real crossing with approach ramps and navigable width.
- `WaterSurface` — only after the water boundary, collision and unit passability are defined.
- `IndustrialBarrier` — industrial yard edges or deliberate cover, never random clutter.

Do not repeat a single straight road mesh to create every road shape. Use terrain shoulders, intersections, curves or authored connector pieces where needed. Verify seams at gameplay zoom.

### Layer 3 — rock and sparse natural dressing

- `RockyCover` is the current known rock/cover asset.
- Use clusters with varied rotation, scale within believable limits and different spacing.
- Keep objective sightlines, resource access, base footprints and vehicle turning areas clear.
- No assumption that tree or foliage assets exist until the full Asset Registry inventory is complete.

### Layer 4 — industrial landmarks

Known environment assets include:

- `AirfieldApron`
- `AirfieldRunway`
- `AirTrafficControlTower`
- `BridgeSpan`
- `IndustrialBarrier`
- `RoadStraight`
- `WaterSurface`
- `RockyCover`
- `AlloyDeposit`

The airfield should be a deliberate landmark or functional future expansion area, not an arbitrary runway placed in a corner. Its footprint and gameplay role must be checked against the actual map scale.

### Layer 5 — distant world

Use a restrained skyline of far ridges, mesas, industrial silhouettes and atmospheric haze. Distant scenery should communicate a larger world without becoming navigable geometry or consuming the main draw-call budget.

---

## 6. Lighting and atmosphere

The first map lighting target is **natural, readable daylight**, not a cinematic sunset.

- One clear directional sun establishes form and consistent shadow direction.
- Sky/ambient fill keeps shaded vehicle and building details readable.
- Warmth comes primarily from the sun and ground bounce, not from orange fog over the entire image.
- Fog/haze separates the far skyline but must not wash out the central route or hide units.
- Use dynamic shadows selectively; distant static scenery should use cheaper shadow treatment where appropriate.
- Review in greyscale: bases, units, roads, resources and terrain must remain distinguishable without relying on hue alone.
- Keep exposure stable between base yards and open terrain.

A dusk/sunset preset can be a later alternate map variant. Do not make it the baseline before the daylight scene passes readability and Android performance checks.

---

## 7. Camera-first composition

The oblique orthographic RTS camera is the visual truth. Every environment pass must be checked at:

1. full-map overview;
2. normal match zoom;
3. close tactical zoom.

At normal zoom, a player must quickly identify:

- own base and enemy base;
- production buildings and construction pads;
- the central Alloy deposit and other resource fields;
- the three approaches;
- bridges/water boundaries and impassable ridges;
- neutral landmarks and objectives.

Do not spend the art budget on detail that is invisible at normal zoom. Use larger, deliberate shapes and value separation before micro-detail.

---

## 8. Deterministic procedural environment plan

Use editor-time generation first. Runtime generation is not the default.

Separate random streams and seeds for:

- landform/elevation;
- biome/material masks;
- road and crossing layout;
- rock placement;
- vegetation placement;
- small debris/decals.

Changing vegetation density must not reshape terrain or move strategic markers. Save map name, generator version, seed and parameters.

### Placement filters

Every generated instance must pass:

- within playable boundary;
- valid biome and slope;
- valid height;
- outside base/building footprints;
- outside resource interaction and gather routes;
- outside objective interaction areas;
- outside primary and secondary movement corridors;
- minimum spacing and cluster rules;
- Android instance/draw-call budget.

Prefer instanced static meshes for repeated non-interactive scenery. Keep gameplay actors, collision-bearing obstacles and decorative instances separate.

---

## 9. Missing-content audit

The known 64-static-mesh inventory contains 47 Buildings, 9 Environment meshes and 8 Vehicles. The 9 Environment meshes listed above do not establish that the project has no foliage, materials, textures, decals or other environment assets; the full Asset Registry class inventory is pending.

After that report, classify gaps:

- terrain Landscape/material layers;
- sand, gravel, rock and road materials;
- grass tufts, scrub, bushes and trees (only if present or deliberately authored);
- road curves, intersections and shoulders;
- cliffs, mesas and rock formations with multiple silhouettes;
- fences, utility poles, pipes, cables and industrial yard details;
- civilian/industrial landmarks;
- decals for tracks, tire marks, dust, stains and road wear;
- distant skyline pieces.

Do not acquire or create a large new asset set until the existing library and its licensing/provenance are understood. Reuse shared materials and instancing where possible.

---

## 10. Production sequence

### M0 — inventory and map measurements
- Complete the full Asset Registry report.
- Measure floor, bases, resources, camera footprint and unit scale.
- Resolve the playable boundary and target map dimensions.

**Deliverable:** verified map-scale sheet and asset availability table.

### M1 — strategic greybox
- Confirm the two base pads and resource zones.
- Lay out the three approaches and central basin.
- Define water/cliff/bridge passability.
- Review travel distances and fairness.

**Deliverable:** clear playable greybox with no decorative clutter.

### M2 — landforms and material foundation
- Create plateau, ridges, basin and buildable flats.
- Establish sand/gravel/rock/road material roles.
- Add a deterministic seed and generator version.

**Deliverable:** readable terrain from the RTS camera.

### M3 — road, crossing and landmark pass
- Integrate roads, bridge/water if scale permits, industrial yards and airfield landmark.
- Verify pivots, dimensions, seams and collision.

**Deliverable:** recognizable battlefield geography.

### M4 — environmental dressing
- Add rocks, sparse scrub/foliage, debris and decals using spacing/clearance masks.
- Keep all gameplay lanes and construction areas clear.

**Deliverable:** medium-rich but uncluttered battlefield.

### M5 — daylight and cohesion
- Apply one coherent daylight rig, restrained haze and shared material treatment.
- Check silhouettes and greyscale value separation.

**Deliverable:** coherent Generals-like visual identity without copied assets.

### M6 — gameplay and Android validation
- Test pathfinding, base building space, resource access, routes, fog and minimap.
- Capture overview/default/close camera views.
- Profile draw calls, visible instances, texture memory, shadows, frame time and loading on Android.

**Deliverable:** a playable map revision with documented device status.

---

## 11. Acceptance checklist

A map is not accepted because the editor viewport looks attractive. It passes only when:

- [ ] playable bounds and scale are measured and documented;
- [ ] both bases have fair buildable space;
- [ ] three meaningful approaches exist and are navigable;
- [ ] resource locations are reachable and strategically contestable;
- [ ] roads, water, bridges and cliffs have explicit passability;
- [ ] terrain silhouettes are varied and intentional, not random bumps;
- [ ] environment dressing respects gameplay clearance;
- [ ] no hero-facing placeholder cubes/cylinders remain;
- [ ] materials and lighting form one coherent visual language;
- [ ] objectives, units and bases remain readable at phone-size gameplay zoom;
- [ ] minimap composition is clear;
- [ ] deterministic seed and generator version are recorded;
- [ ] Android performance has been measured, or is explicitly marked pending.

---

## 12. Existing FRONTLINE evidence to use

The project already contains the following references on the active integration branch; use them rather than creating duplicate research:

- `docs/GENERALS_REFERENCE_RESEARCH_AR.md` — screen flow, classic RTS HUD, economy, neutral service sites, fog/minimap, progression and map principles.
- `docs/GENERALS_BUILDING_REFERENCE_MATRIX.md` — translates building families into original FRONTLINE building roles and visual requirements.
- `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` — map scale, camera, terrain, pathing and acceptance gates.
- `docs/ART_DIRECTION_BIBLE.md` — current industrial palette, PBR/material, lighting, silhouette and mobile-performance rules.
- `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md` — dimensions, axes, assembly and known gameplay limitations of the environment modules.
- `docs/FRONTLINE_AUTHORED_MAP_VALIDATION_LOG.md` — known authored-map issues, source-level fixes and the local Unreal validation gate.

The Generals study is a design reference, not a licence to copy proprietary maps, models, UI, sounds or faction identity.

---

## 13. Skill routing for this map

Apply these project skills together, in this order:

1. `.agents/skills/frontline-terrain-worldbuilding/SKILL.md` — map brief, landforms, biome masks, deterministic generation, navigation and Android terrain validation.
2. `.agents/skills/frontline-world-art/SKILL.md` — silhouettes, material families, environment asset scale and camera-distance review.
3. `.agents/skills/gamedev-art-direction/SKILL.md` — palette, value structure, material cohesion and measurable visual consistency.
4. `.agents/skills/gamedev-lighting/SKILL.md` — key/fill balance, daylight, shadow budget and readability.
5. `.agents/skills/gamedev-camera/SKILL.md` — overview/default/close RTS framing and map readability.

The skills are production checklists and design guidance, not proof that the map has been implemented. All engine API choices must be verified against the installed Unreal 5.9 project and tested in-editor.

---

## 14. Immediate next implementation target

Once the full asset inventory is available, the first implementation should be a **single editor-time Desert Front environment pass** that:

1. preserves the existing tagged base/resource markers;
2. measures and reports actual map bounds;
3. produces a non-destructive terrain/route preview before committing geometry;
4. creates the three route corridors and primary landform masses;
5. keeps decoration disabled until navigation and camera readability pass;
6. can be regenerated from a fixed seed without moving authored strategic markers.

Do not merge this design branch into the gameplay integration branch until the design is reviewed against the local map, the Unreal implementation compiles, and the map is tested in PIE.
