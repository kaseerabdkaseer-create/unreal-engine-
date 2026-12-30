# FRONTLINE Blender → Unreal content bridge

The checked-in generator currently defines **27 original models** with editable Blender sources and PNG previews: 10 building meshes, 8 vehicles/units and 9 environment modules. This is the first art set, not the complete content roster. The full product target is **46 unique buildable buildings** (16 shared + 10 for each of three command doctrines); the additional 36 are planned and have not yet been modeled or integrated. The latest 512×512 PBR package passed validation in [FRONTLINE Blender Asset Pipeline run 52747682940](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52747682940):

- **10 facilities:** CommandHub, Workshop, Generator, Extractor, RelayBeacon, Bastion, ResearchLab, Hangar, Warehouse, TradeExchange.
- **8 vehicles:** Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard, Wraith.
- **9 environment modules:** AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron, AirTrafficControlTower.

Each generated model is delivered as a combined GLB Static Mesh with Base Color/Roughness/Normal PBR textures, one editable `.blend` source project and one PNG preview. The validated maps are 512×512. Artifact: `frontline-original-blender-assets`, ID `18240635775`, 249,312,511 bytes; retention ends 29 January 2027.

## Automated cloud import

The GitHub Actions workflow `.github/workflows/frontline-editor-cloud-build.yml` downloads the validated `frontline-original-blender-assets` artifact, checks all 27 GLBs, Blender sources and previews, then uses the compiled Unreal Engine 5.9 Editor Python environment and Interchange to import:

- Buildings → `/Game/FRONTLINE/Buildings`
- Vehicles → `/Game/FRONTLINE/Vehicles`
- Environment → `/Game/FRONTLINE/Environment`
- Preview cards → `/Game/FRONTLINE/Previews`

The import script checks that each GLB becomes exactly one Static Mesh and each preview becomes exactly one Texture2D. The workflow fails rather than silently accepting missing meshes or previews.

The active Editor build workflow still points at historical asset run `52232233320`. After the current Editor build run finishes, update it to consume the validated second 512px package from run `52747682940` (artifact `18240635775`), then rerun the Editor import. Do not edit the editor workflow while its current job is active because that would cancel it.

## Visual and performance status

The source models are original, stylized industrial mid-poly assets with UVs and packed PBR maps. They are **not final AAA art**. The generated previews show several blockout-level silhouettes, dark steel-heavy materials, limited faction differentiation and static aircraft/vehicle parts. They still need an in-engine camera/light review, stronger per-unit silhouettes, faction materials/markings, LODs, collision simplification, decals and animation before being called production-ready.

A successful asset-generation job only validates the Blender package. A successful Unreal import job is required before these meshes are available to the game. Android cooking, APK signing, device installation, actual play, and save/load persistence are separate release gates.


## Verified package metrics and preview review — 30 December 2026

The 27 models contain **415,052 triangles** in total: 74,600 building, 274,612 vehicle/unit and 65,840 environment triangles. Sentinel is 51,144 triangles; Aegis, Bulwark, Skyguard and Vanguard are each roughly 47–48k. Those counts are metadata, not measured frame-rate results. Mobile LODs or geometry reduction are required before device acceptance.

The first Blender preview review found useful shape improvements, but the current studio lighting is too contrasty and several dark surfaces hide detail. Wraith reads as a VTOL, but its fan blades are static. Do not treat previews as Unreal screenshots or final visual acceptance.

## Second 512px package — validated, awaiting Unreal import

The revised Blender pipeline run [52747682940](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52747682940) completed successfully on commit `10d84cd2b0430b98d066bd23226d2cabc55d8653`. It passed GLB validation, PBR-map validation and mobile-geometry metadata validation for all 27 assets.

- Artifact: `frontline-original-blender-assets`, ID `18240635775`, 249,312,511 bytes; SHA-256 `39b1154049aeb3d9dfea122858dc4ad40e21b29db191b4a2fb1004bad25824a2`.
- Contents: 27 GLBs, 27 editable Blender sources, 27 PNG previews and one manifest (82 files).
- All assets have 512px Base Color / Roughness / Normal maps.
- Total geometry: 194,500 triangles (40,768 buildings, 120,828 vehicles/units, 32,904 environment), down from 415,052 in iteration one — about 53.1% fewer triangles.
- The package is accepted for an Unreal import trial, not final art or mobile performance acceptance. Some materials remain too dark, several tracked vehicles still have similar silhouettes, environment road/water/runway assets need stronger readability, and Wraith fan blades are static. LODs, collision, animation and an RTS-camera review remain required.

The active Editor build run 52741381238 is still compiling the actual FRONTLINEEditor target. Its import and UAsset persistence steps are pending, and that running job still references historical artifact run `52232233320`. Do not modify its workflow while the job is active. After it completes, update the workflow to download artifact `18240635775` from run `52747682940`, then rerun the Editor build/import.

A successful Blender package validates source assets only. Unreal import, actual game runtime, Android cooking/packaging, device installation, gameplay and save/load persistence remain separate release gates.


## Strategic army feature scope

The full product includes a planned `StrategicSystemsComplex` as shared building 16 (46 total planned building types), plus army reserve/muster and fictional strategic abilities. None of these additions are in the current 27-model Blender package. Design reference: `docs/FRONTLINE_ARMY_ORGANIZATION_AND_STRATEGIC_ABILITIES_AR.md`.
