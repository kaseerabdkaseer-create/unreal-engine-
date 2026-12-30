# FRONTLINE Blender → Unreal content bridge

The checked-in generator defines **27 original models** with editable Blender sources and PNG previews. The latest *source* targets 512×512 PBR maps; the refreshed 512px Artifact is not considered validated until its current Blender workflow run succeeds:

- **10 facilities:** CommandHub, Workshop, Generator, Extractor, RelayBeacon, Bastion, ResearchLab, Hangar, Warehouse, TradeExchange.
- **8 vehicles:** Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard, Wraith.
- **9 environment modules:** AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron, AirTrafficControlTower.

Each generated model is intended to be delivered as a combined GLB Static Mesh with Base Color/Roughness/Normal PBR textures, one editable `.blend` source project and one PNG preview. The current generator target is 512×512; do not assume the pinned older Artifact contains this updated tier until the new run is green.

## Automated cloud import

The GitHub Actions workflow `.github/workflows/frontline-editor-cloud-build.yml` downloads the validated `frontline-original-blender-assets` artifact, checks all 27 GLBs, Blender sources and previews, then uses the compiled Unreal Engine 5.9 Editor Python environment and Interchange to import:

- Buildings → `/Game/FRONTLINE/Buildings`
- Vehicles → `/Game/FRONTLINE/Vehicles`
- Environment → `/Game/FRONTLINE/Environment`
- Preview cards → `/Game/FRONTLINE/Previews`

The import script checks that each GLB becomes exactly one Static Mesh and each preview becomes exactly one Texture2D. The workflow fails rather than silently accepting missing meshes or previews.

The editor build workflow still points at a historical pinned asset run. After the new 512px Blender workflow succeeds, update the editor workflow to consume that exact successful asset run and keep the run ID recorded here. Do not mix the older package with the refreshed source.

## Visual and performance status

The source models are original, stylized industrial mid-poly assets with UVs and packed PBR maps. They are **not final AAA art**. The generated previews show several blockout-level silhouettes, dark steel-heavy materials, limited faction differentiation and static aircraft/vehicle parts. They still need an in-engine camera/light review, stronger per-unit silhouettes, faction materials/markings, LODs, collision simplification, decals and animation before being called production-ready.

A successful asset-generation job only validates the Blender package. A successful Unreal import job is required before these meshes are available to the game. Android cooking, APK signing, device installation, actual play, and save/load persistence are separate release gates.
