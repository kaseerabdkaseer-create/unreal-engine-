# FRONTLINE Blender → Unreal content bridge

The checked-in generator defines **27 original models** with editable Blender sources and PNG previews. The refreshed 512×512 PBR package was successfully generated and validated by [FRONTLINE Blender Asset Pipeline run 52745266785](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52745266785):

- **10 facilities:** CommandHub, Workshop, Generator, Extractor, RelayBeacon, Bastion, ResearchLab, Hangar, Warehouse, TradeExchange.
- **8 vehicles:** Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard, Wraith.
- **9 environment modules:** AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron, AirTrafficControlTower.

Each generated model is delivered as a combined GLB Static Mesh with Base Color/Roughness/Normal PBR textures, one editable `.blend` source project and one PNG preview. The validated maps are 512×512. Artifact: `frontline-original-blender-assets`, ID `18239336138`, 251,604,835 bytes; retention ends 29 January 2027.

## Automated cloud import

The GitHub Actions workflow `.github/workflows/frontline-editor-cloud-build.yml` downloads the validated `frontline-original-blender-assets` artifact, checks all 27 GLBs, Blender sources and previews, then uses the compiled Unreal Engine 5.9 Editor Python environment and Interchange to import:

- Buildings → `/Game/FRONTLINE/Buildings`
- Vehicles → `/Game/FRONTLINE/Vehicles`
- Environment → `/Game/FRONTLINE/Environment`
- Preview cards → `/Game/FRONTLINE/Previews`

The import script checks that each GLB becomes exactly one Static Mesh and each preview becomes exactly one Texture2D. The workflow fails rather than silently accepting missing meshes or previews.

The editor build workflow still points at historical asset run `52232233320`. After the current Editor build run finishes, update it to consume the validated 512px package from run `52745266785`, then rerun the Editor import. Do not edit the editor workflow while its current job is active because that would cancel it.

## Visual and performance status

The source models are original, stylized industrial mid-poly assets with UVs and packed PBR maps. They are **not final AAA art**. The generated previews show several blockout-level silhouettes, dark steel-heavy materials, limited faction differentiation and static aircraft/vehicle parts. They still need an in-engine camera/light review, stronger per-unit silhouettes, faction materials/markings, LODs, collision simplification, decals and animation before being called production-ready.

A successful asset-generation job only validates the Blender package. A successful Unreal import job is required before these meshes are available to the game. Android cooking, APK signing, device installation, actual play, and save/load persistence are separate release gates.


## Verified package metrics and preview review — 30 December 2026

The 27 models contain **415,052 triangles** in total: 74,600 building, 274,612 vehicle/unit and 65,840 environment triangles. Sentinel is 51,144 triangles; Aegis, Bulwark, Skyguard and Vanguard are each roughly 47–48k. Those counts are metadata, not measured frame-rate results. Mobile LODs or geometry reduction are required before device acceptance.

The first Blender preview review found useful shape improvements, but the current studio lighting is too contrasty and several dark surfaces hide detail. Wraith reads as a VTOL, but its fan blades are static. Do not treat previews as Unreal screenshots or final visual acceptance.

## Second art iteration — in progress, 30 December 2026

The next generator revision (commit 10d84cd2b0430b98d066bd23226d2cabc55d8653) softens the preview-lighting balance and reduces small repeated geometry on tracked vehicles. Its Blender workflow run 52747682940 is still generating and has not yet passed GLB/PBR validation. The currently verified artifact remains ID 18239336138 from run 52745266785 until the new package is green and reviewed.