# FRONTLINE Blender asset generator

The generator is designed for headless execution on GitHub Actions. No local Blender installation is required.

## Generated package

- 47 original building/facility meshes: the 46 canonical building types plus the retained Bastion legacy/source asset pending product-catalog reconciliation
- 7 original ground-support/vehicle role meshes
- 1 original VTOL reconnaissance aircraft (Wraith)
- 9 original environment/static modules: AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron and AirTrafficControlTower
- One GLB runtime exchange file per model
- One editable `.blend` source project per model
- One PNG preview per model
- One manifest with mesh complexity and surface-map metadata

The 64-model package is an art/content milestone, not a fully implemented gameplay roster. Thirty-six additional canonical facility profiles are being generated to complete the 46-type product catalog. Bastion remains preserved as a legacy/source asset outside the current canonical name list. StrategicSystemsComplex is staged as a facility model; its Unreal enum/runtime mapping and strategic charge subsystem are separate implementation gates.

## Material, geometry and UV pipeline

The current asset pass gives each used industrial material three packed 512×512 maps: base colour, roughness and tangent-space normal. Their deterministic surface patterns distinguish brushed metal, painted panels, hazard stripes, concrete/sand grain, glass and signal materials. The normal map is built from a repeatable height field, and the roughness map varies by material family.

Component meshes are smart-unwrapped before they are joined. Bevel modifiers use three segments and are baked onto each component before joining, so the final combined GLB does not lose edge geometry from non-active Blender objects. The manifest records vertex and triangle counts to help enforce Android mesh budgets.

Wraith is exported with `movement_domain: air` in the manifest and remains under the compatible `Vehicles/SM_Wraith` Unreal asset path. The first hero pass adds layered wing panels, cockpit sill/rails, six-blade ducted fans, nacelle fasteners and belly sensors. The blades remain static mesh geometry: semantic rotor pivots, rotor animation, landing-gear animation and engine integration remain later gates.

The environment modules are static art pieces. WaterSurface is a visual water cut with subtle non-animated ripple strips and sandy banks, without physical collision; the theatre A* layer separately blocks its footprint. BridgeSpan opens a matching A* footprint only after import, not a height-aware deck traversal. AirfieldRunway and AirfieldApron are visual static meshes for dressing a constructed Hangar, with four painted stands sized to the first parking layout; they do not provide take-off physics, landing collision, or aircraft path validation. AirTrafficControlTower is a static landmark, not an interactive air-traffic controller. Road/bridge passability, collision blocking, cover bonuses, aircraft flight paths and destruction states remain explicit level/gameplay responsibilities.

This is a higher-detail stylized mobile hero pass, not a claim of final AAA art. Workshop, Sentinel, Wraith and RockyCover receive the first representative geometry treatment; the rest of the library remains on its earlier pass. Ambient-occlusion maps, distance-based LOD chains, collision simplification, authored decals, rigged animation, Unreal gameplay-camera review and Android profiling remain release gates. The 512px maps are a mobile-oriented PBR tier, not a 4K texture library.

## Preview pipeline

Each asset preview uses its own bounding-box camera framing, CPU Cycles with denoising, 32 samples and a three-light setup. The preview-only floor and lights are added after GLB export, so they do not enter runtime mesh files.

## Running

```bash
blender --background --factory-startup --python tools/blender/generate_frontline_assets.py -- --output /tmp/frontline-assets
```

The workflow validates every GLB, editable Blender source and preview before uploading the `frontline-original-blender-assets` artifact.
