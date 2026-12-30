# FRONTLINE Art Direction Bible — Foundation

## Visual promise

A grounded near-future industrial plateau: monumental infrastructure, weathered service yards, mineral terrain, practical field equipment and a restrained original faction identity. The frame should feel layered and authored while staying readable from the RTS camera and affordable on Android.

This is an original visual language. Do not copy identifiable units, factions, logos, maps, screens, dialogue or proprietary assets from existing games.



## Preview viewer is not the final game look

The standalone AndroidPreview app is an inspection tool. Its dark interface, grid, background, preview lighting, cyan interface accents and the colours visible in its viewport are presentation choices for inspecting and comparing GLB assets. They are **not** approval of production building colours, faction palettes, final materials, world lighting or in-game atmosphere.

Do not copy the viewer's background, stage lighting, grid or temporary display settings into the production game by default. Final asset colours and material response must be judged separately in Unreal, under the intended FRONTLINE world lighting and the actual RTS gameplay camera. Keep the industrial art pillars and controlled faction/readability accents in this Bible as the production reference.

A model may pass the phone viewer's load/rotation check while still failing production-art acceptance. Production acceptance also requires silhouette, scale, function, geometry, UV/PBR quality, camera-distance readability, Unreal integration and Android performance evidence.

## Art pillars

1. **Silhouette first.** A unit or structure must remain recognizable at default gameplay zoom before surface detail is added.
2. **One material language.** Painted metal, exposed steel, rubber, weathered concrete, glass, dust and mineral ground each have consistent roughness and material response.
3. **Layered scale.** Foreground road wear and debris, mid-ground infrastructure and terrain features, distant skyline and haze.
4. **Controlled color.** Neutral industrial base palette; cyan and warm orange remain restrained readability accents rather than broad surface colors.
5. **Cause-and-effect readability.** Selected, damaged, producing, contested and disabled states each have a distinct non-color cue as well as color.
6. **Performance is part of art direction.** Use modular meshes, shared materials, atlases, LODs, visibility ranges and bounded visual effects.

## Asset pipeline gates

- **G0 — Reference and purpose:** define one original use, scale, silhouette, camera-distance test and target budget.
- **G1 — Blockout:** grey model with correct dimensions and pivot; inspect in the actual RTS camera, not only in a close-up.
- **G2 — High-quality mesh:** bevel light-catching edges, clean topology, weighted normals, consistent scale and no stray geometry.
- **G3 — Surface:** UVs and consistent texel density; base-color, roughness, normal and ambient-occlusion maps where useful; do not bake lighting into albedo.
- **G4 — Engine:** export glTF/GLB; check transforms, normals, texture color space, materials, simplified collision and import settings.
- **G5 — LOD/performance:** author close, gameplay and distant representations; track triangles, materials, draw calls and texture memory per asset.
- **G6 — Evidence:** compare the same camera and lighting against the art target, check silhouette at phone scale, then profile the Android build.

## Scene composition

- Keep central objective lanes uncluttered; place heavier set dressing on map shoulders and in base yards.
- Use three depth bands: playable ground, mid-distance architecture, distant skyline.
- Use one dominant sun/key light, restrained ambient fill and selective accents.
- Fog must increase depth separation without hiding objective markers or unit silhouettes.
- Use shadow quality and distance appropriate to the orthographic camera; do not enable expensive screen-space features without profiling.

## Material targets

Authoring starting points only:
- Painted industrial metal: metallic 0.55–0.85, roughness 0.38–0.62.
- Bare steel: metallic 0.75–1.0, roughness 0.24–0.48.
- Rubber: metallic 0.0, roughness 0.75–0.95.
- Concrete/stone: metallic 0.0–0.12, roughness 0.82–1.0.
- Coated glass: metallic 0.15–0.45, roughness 0.12–0.30.
Tune under the project's real lighting, not by slider values alone.

## Camera and controls

- The default camera angle is the visual truth; check every asset at that zoom.
- Selection rings, order destinations, route previews and objective areas must remain readable over every ground material.
- Touch controls need large hit targets and clear separation between selection, camera movement, zoom and command issue.
- A missed tap must never silently issue a different command.
- Navigation, selection, command intent and movement execution remain separate systems.

## Quality gates

- No placeholder primitives in hero-facing shots or title/menu views.
- No AAA-quality claim without authored assets, consistent PBR materials, animation, inspected renders and device performance evidence.
- No release asset without a recorded source/license.
- If detail cannot be seen at the actual game camera, spend the budget elsewhere.


## 0.6.0 world landmark extension

Two substations and two storage yards extend the industrial skyline on the map shoulders. Their shared graphite, concrete, glass and amber materials reinforce the existing palette. Repeated rings, fins, conduits, framed windows and service platforms create medium-scale visual detail without competing with the Relay markers. Keep these landmarks static and non-interactive; they are scenery, not simulation structures.


## 1.7.0 — Greenbelt theatre and Android readability

- Greenbelt introduces a forest-edge silhouette, winding river, two distant service bridges and a restrained forest palette.
- Repeated trunks, canopies and understory are grouped with MultiMeshInstance3D rather than creating a separate scene node for every repeated leaf/prop.
- Gameplay Relay lanes, starting bases and map objectives remain visually open. Decorative river and bridges are scenery only and do not claim collision-aware navigation.
- The three original command profiles use distinct team signal accents: Atlas cyan, Northwatch green and Bastion amber. Accents remain limited to selected trim and signal parts rather than recolouring the entire vehicle/building.
- The economy HUD displays net Energy income and its operating upkeep. A large force should therefore require more generators and controlled energy income.
- The first five minutes of a Relay victory operation are an opening/expansion phase; Relay ownership can then trigger the extended hold timer. Destroying the rival Command Hub remains an earlier alternate victory condition.

## Licence and asset provenance gate

- The Greenbelt forest, river, terrain dressing and accent materials in this milestone are generated by original project scripts; no third-party mesh or audio library is bundled by this change.
- Existing GLB files in the repository were not added by this milestone. Their source and redistribution rights must be confirmed from their accompanying provenance before being advertised as cleared for public redistribution.
- MultiMesh is used for repeated foliage only. It does not imply LOD, wind animation, physical tree collision or obstacle-aware pathfinding.
- Maintain the actual Android render budget and verify the forest on a physical phone before increasing its density further.


## 1.10.0 — layered model-fidelity pass

- Tracked vehicles receive denser deck plating, wheel-face rings, hub caps, batched fasteners, engine vents, utility stowage and a dedicated turret surface pass.
- The Wraith aircraft receives a shaped cockpit visor, segmented wing panels, engine-rim details, landing skids and tail-fin layers.
- Surveyor, Engineer, Sentinel and Aegis support rovers receive a clearer cabin, windshield, wheel hubs, bumpers and role-specific exterior equipment.
- Every gameplay facility gets its own architecture detail kit: foundations, access frames, roof panels, cooling fins, vents, service pipes and signal elements.
- Repeating wheel hubs and fasteners use MultiMesh batches; shared mesh resources are cached. Keep the pass art-only and verify mobile frame pacing before increasing instance density.
- This milestone uses project-authored procedural geometry. It does not claim bespoke sculpted or scanned AAA assets.


## 1.11.0 — larger theatre and player legibility

- The playable theatre now spans 552×552 world units, with the ground plane extended to 1400×1400 and camera, minimap, fog and grid navigation using the same bounds.
- Twenty distant forest belts use cullable sector nodes with MultiMesh batches for trunks, layered canopy and understory. Keep objective lanes readable and profile Android memory/frame pacing before adding more density.
- The minimap uses a brighter ground field, shows discovered remote resource caches, and retains unexplored sectors under the same 24×24 fog grid as the battlefield.
- The deployment journey is split into one decision per screen stage; typography and actionable guidance are sized for landscape phones.
- The Frontier Survey opening uses a lean reserve rather than a pre-funded army, and asks the player to explore, establish extraction and power, and then expand storage and Relay income.


## Phase 05 palette and field presentation — 26 December 2026

The command deck uses a warm ivory/paper surface with a visible muted-gold outline. Selection and management panels remain light; action buttons use a saturated petrol/evergreen fill with pale text so controls remain easy to distinguish on a phone. The tactical minimap uses a lifted sage/olive field rather than a near-black well, and unexplored cells are a separate mid-tone overlay.

The default Relay Plateau lighting is a clear, warm daylight setup: pale mineral earth, a soft blue-green sky, restrained depth haze and a warm directional key light. Frostline, Redstone, Greenbelt and Harbor District keep their own distinct biome palettes instead of being forced into one global tint.

The launcher and splash use raster artwork: `frontline_icon.png` for the emblem and `frontline_splash_background.jpg` as the cinematic image backdrop. SVG files are not used in the active app icon or splash. The local profile/save configuration files are data storage only and are not image or logo sources.


## Raster artwork preference — 26 December 2026

The active game icon and splash must use actual image assets (PNG/JPG), not SVG vectors or configuration files. The icon is a raster 3D illustration of the FRONTLINE command complex; the cinematic splash uses a wide raster illustration behind the title. Keep this rule for future application and menu branding.


## Classic RTS scale and visual-fidelity acceptance — 28 December 2026

The next art pass must support the gameplay promise rather than lead it. The exact stages and gates are recorded in `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`: blockout → refined geometry → coherent PBR surfaces → rig/pivots and animation → Unreal import/collision/LODs → gameplay-camera lighting review → Android capture/profile.

The camera's default play angle, not a close-up asset render, is the source of truth. The current first-pass camera is oblique at 55 degrees with orthographic projection and screen-relative ground pan. It now provides more readable building fronts and vehicle profiles, but the angle, zoom range and gesture feel still require an Unreal Editor capture and physical-device review.

First, make one production building, one ground vehicle, one aircraft and one terrain patch pass the complete art pipeline. Then propagate their scale, material and silhouette rules across the asset library. Keep the existing industrial identity and use original FRONTLINE designs; Generals imagery remains study reference only.


## Classic RTS scale and visual-fidelity acceptance — 28 December 2026

The next art pass must support the gameplay promise rather than lead it. The exact stages and gates are recorded in `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`: blockout → refined geometry → coherent PBR surfaces → rig/pivots and animation → Unreal import/collision/LODs → gameplay-camera lighting review → Android capture/profile.

The camera's default play angle, not a close-up asset render, is the source of truth. The current first-pass camera is oblique at 55 degrees with orthographic projection and screen-relative ground pan. It now provides more readable building fronts and vehicle profiles, but the angle, zoom range and gesture feel still require an Unreal Editor capture and physical-device review.

First, make one production building, one ground vehicle, one aircraft and one terrain patch pass the complete art pipeline. Then propagate their scale, material and silhouette rules across the asset library. Keep the existing industrial identity and use original FRONTLINE designs; Generals imagery remains study reference only.


**Building art reference:** use `docs/GENERALS_BUILDING_REFERENCE_MATRIX.md` to translate classic RTS building families into distinct original FRONTLINE buildings and service loops. This is a role/design reference only; all shipped models, textures and UI remain original.


## Modular environment assets — 28 December 2026

Five static modules were added to the Environment generator: RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier and WaterSurface. Together with AlloyDeposit, the environment category contains six models. The 24-model package now consists of 10 building/facility meshes, 8 unit/vehicle role meshes and 6 Environment meshes. WaterSurface is a blue 120 × 20 m channel with sandy banks; it is static art, not water physics. See `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md` for scale, silhouette and assembly guidance.

These models are static art in the current pipeline. Review and add collision/nav/cover behaviour in Unreal deliberately; do not infer it from the mesh.


## 1.12 — User-provided layered industrial architecture reference baseline — 30 December 2026

The user's supplied visual board is an explicit style reference for FRONTLINE's facility and environment asset review. It shows the target design language through (a) a dense industrial platform with visible load-bearing frames, trusses, rails, pipes, vessels, access platforms and layered service equipment; (b) a multi-level processing facility with tall tanks, structural steel, elevated walkways and support systems; and (c) modular futuristic architecture with deeper panel construction, framed recesses, layered rooflines and varied geometric silhouettes.

**Shape and construction requirements**
- Do not let a facility read as a plain rectangular box with a few windows, stripes or decals attached.
- Establish a recognizable primary mass, then add structurally plausible secondary masses: support frames, cross-bracing, columns, catwalks, stairs/ladders, pipe runs, tanks, ducts, cooling units, loading bays, service modules and access platforms as appropriate to the building's role.
- Use purposeful shape variety where function supports it: cylindrical or faceted vessels, octagonal/rounded corners, chamfered and stepped masses, recessed bays, framed openings, angled braces, layered roof profiles and modular annexes.
- Tertiary detail should include believable joints, brackets, fasteners, vents, access hatches, panel seams, guardrails, reflectors and maintenance markings. Prefer actual geometry for silhouette-defining structures; do not rely on flat texture lines to fake the whole construction.
- Every asset gets its own architecture/function signature. Do not copy-paste the same façade pattern or rooftop arrangement across the library.
- Increase perceived scale and visual presence through correct proportions, taller/more varied major masses and meaningful structural layers. Never apply a uniform scale multiplier to all models; preserve measured metre dimensions, gameplay footprint, pivots and placement clearances.

**Material and lighting requirements**
- Default production base: graphite/charcoal structure, neutral steel, light industrial concrete and restrained off-white cladding.
- Bare steel, painted metal, concrete, rubber, dark glass and coated surfaces must have distinct physically based roughness/metallic response. Reflections should reveal form and material, not turn all surfaces into mirror chrome.
- Use restrained amber/yellow hazard accents, small warm service lights and subtle cool technical indicators. Keep cyan/orange/green team signals localized to identification elements; never flood whole buildings with saturated faction colour or emissive trim.
- Add measured edge wear, dust, grime accumulation around joints and contact points, and material variation that follows plausible use. Avoid uniform noise overlays, random scratches and over-saturated colour.
- Preview-stage background, grid and lights remain inspection-only. The final palette is judged in Unreal under production world lighting and the actual RTS gameplay camera.

**Review evidence**
- For each of the 64 assets, compare front/side/rear/top/three-quarter views and close/default/far framing.
- Contact sheets must show role, dimensions in metres, triangle count, map resolutions and PBR map presence.
- A quality pass is not accepted solely because the mesh is larger, has more triangles, or has higher-resolution maps. It must show improved silhouette, functional construction, material separation, controlled reflections and phone-scale readability while meeting Android memory/performance budgets.
- Use the supplied board as a construction and quality guide, not as permission to reproduce any pictured third-party mesh.


## 1.13 — Q3 neutral industrial material response — 30 December 2026

Q3 uses a restrained physical material hierarchy rather than a broad cyan/blue surface treatment:

- **Graphite structure:** coated dark steel, roughness about 0.50–0.62, metallic only where the piece is actually metal.
- **Structural steel:** neutral grey steel, metallic about 0.70–0.85, roughness about 0.32–0.42; broad highlights must describe the beam and plate geometry.
- **Light alloy / machined edges:** pale neutral metal, metallic about 0.80–0.92, roughness about 0.24–0.34.
- **Industrial concrete / off-white cladding:** near-neutral light grey, metallic near zero, roughness about 0.78–0.93.
- **Painted panels:** muted olive-grey, warm grey or restrained faction trims; metallic/roughness vary by coating and wear rather than hue.
- **Dark coated glass:** charcoal-teal, controlled reflection and low roughness; do not make every window a bright cyan emissive panel.
- **Hazard accents:** localized amber/yellow on selected edges, lift/maintenance points and service identifiers; never flood the main building surface.
- **Wear:** subtle edge wear, dust and grime around joints, drains, feet and handling points; no uniform noise or random all-over scratches.

For Q3 architecture, structural silhouette must come from real meshes: columns, trusses, diagonal bracing, service platforms, ladders, pipe racks, vessels, roof equipment and distinct annex masses. Flat lines or texture-only stripes do not count as a replacement for missing structure.

The preview viewer and Blender contact sheet remain review lighting only. Final production colour and reflections must be judged under Unreal's production lighting and RTS camera.
