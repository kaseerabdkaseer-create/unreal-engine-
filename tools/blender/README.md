# FRONTLINE Blender asset generator

The generator is designed for headless execution on GitHub Actions. No local Blender installation is required.

## Current verified package and Phase 1 target

The latest completed and verified package is the 64-model FRONTLINE set from [Blender run 52765072285](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52765072285). Its asset Artifact is ID `18246593780`; its visual-review Artifact is ID `18248255615`. Generation, GLB/PBR checks, mobile geometry metadata, contact sheets and uploads all completed successfully.

**Phase 1 target package:**
- 47 building meshes: the 46 canonical building types plus the retained Bastion legacy/source asset pending product-catalog reconciliation
- 7 original ground-support/vehicle role meshes
- 1 original VTOL reconnaissance aircraft (Wraith)
- 9 original environment/static modules: AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron and AirTrafficControlTower
- 64 total GLB models, with editable `.blend` sources, PNG previews and one manifest

The 64-model target is an art/content milestone, not a fully implemented gameplay roster. Thirty-six additional canonical facility profiles are being generated to complete the 46-type product catalog. Bastion remains preserved as a legacy/source asset outside the current canonical name list. StrategicSystemsComplex has its own existing model but still needs Unreal C++ mapping.

The verified package is a technical milestone, not final visual acceptance. Contact-sheet review found remaining silhouette overlap in several building families and among the tracked vehicles. Do not start a fourth generation round before reviewing the models in the standalone phone preview.
## Material, geometry and UV pipeline

The Q2 asset pass gives each used industrial material a packed 1024×1024 base-colour map plus 512×512 roughness and tangent-space normal maps. The map tiers raise visible colour detail without multiplying the two data-map memory costs. Surface patterns distinguish brushed metal, painted panels, hazard stripes, concrete/sand grain, glass and signal materials; roughness varies by material family and the normal map is derived from a repeatable height field.

Component meshes are smart-unwrapped before they are joined. Bevel modifiers use three segments and are baked onto each component before joining, so the final combined GLB does not lose edge geometry from non-active Blender objects. The manifest records vertex and triangle counts to help enforce Android mesh budgets.

Wraith is exported with `movement_domain: air` in the manifest and remains under the compatible `Vehicles/SM_Wraith` Unreal asset path. The first hero pass adds layered wing panels, cockpit sill/rails, six-blade ducted fans, nacelle fasteners and belly sensors. The blades remain static mesh geometry: semantic rotor pivots, rotor animation, landing-gear animation and engine integration remain later gates.

The environment modules are static art pieces. WaterSurface is a visual water cut with subtle non-animated ripple strips and sandy banks, without physical collision; the theatre A* layer separately blocks its footprint. BridgeSpan opens a matching A* footprint only after import, not a height-aware deck traversal. AirfieldRunway and AirfieldApron are visual static meshes for dressing a constructed Hangar, with four painted stands sized to the first parking layout; they do not provide take-off physics, landing collision, or aircraft path validation. AirTrafficControlTower is a static landmark, not an interactive air-traffic controller. Road/bridge passability, collision blocking, cover bonuses, aircraft flight paths and destruction states remain explicit level/gameplay responsibilities.

Q2 applies an additional measured geometry pass across the complete 64-model library: façade pilasters, cladding bands, framed glazing, access panels and compact roof service equipment on buildings; non-functional service panels on vehicle hulls; and joint/edge/maintenance details on modular environment pieces. It records each model's dimensions in metres and adds a quality-pass version to the manifest. The pass does not globally scale every asset or change gameplay footprints blindly: architectural masses and roof silhouettes may grow where the design supports it, while measured world scale and placement compatibility remain intact. This is a higher-detail stylized mobile pass, not a claim of final AAA art. Ambient occlusion, distance-based LOD chains, collision simplification, authored decals, animation, Unreal gameplay-camera review and Android profiling remain release gates.

## Preview pipeline

Each asset preview uses its own bounding-box camera framing, CPU Cycles with denoising, 48 samples and a three-light setup. Preview renders are 1024×768. The preview-only floor and lights are added after GLB export, so they do not enter runtime mesh files.

## Running

```bash
blender --background --factory-startup --python tools/blender/generate_frontline_assets.py -- --output /tmp/frontline-assets
```

The workflow validates every GLB, editable Blender source and preview before uploading the `frontline-original-blender-assets` artifact.


## Standalone phone-preview handoff

The current preview APK is a separate lightweight model-gallery app built from the phone. It consumes GLB files and PNG thumbnails directly; it does not use Unreal, UAssets or C++. The phone package should contain the 46 canonical buildings, Bastion as a separate legacy item, 8 vehicles and 9 environment assets, plus a compact manifest. Exclude `.blend` source files from the phone package to reduce download size; keep the complete editable sources in the original asset Artifact. See `docs/FRONTLINE_PHONE_ASSET_PREVIEW_AR.md`.


## Q2 quality upgrade acceptance

- 64 models must regenerate with `quality_pass_version: 2.0`.
- Every asset manifest entry must contain positive `dimensions_m`.
- PBR map tier: base colour 1024px; roughness and normal 512px.
- GLB validation checks the embedded PNG dimensions, not only manifest claims.
- The 150,000 triangle per-model ceiling remains in force; extra geometry must improve silhouette or useful structural readability.
- User-preview colours remain inspection-only. Final production colour approval is done in Unreal under the FRONTLINE art direction and gameplay camera.
