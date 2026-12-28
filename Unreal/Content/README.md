# FRONTLINE Blender → Unreal content bridge

The checked-in generator and latest validated GitHub Actions artifact contain **27 original models** with editable Blender sources and PNG previews:

- **10 facilities:** CommandHub, Workshop, Generator, Extractor, RelayBeacon, Bastion, ResearchLab, Hangar, Warehouse, TradeExchange.
- **8 vehicles:** Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard, Wraith.
- **9 environment modules:** AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron, AirTrafficControlTower.

Each model is delivered as a combined GLB Static Mesh with embedded 256×256 Base Color/Roughness/Normal PBR textures, one editable `.blend` source project and one PNG preview.

## Automated cloud import

The GitHub Actions workflow `.github/workflows/frontline-editor-cloud-build.yml` downloads the validated `frontline-original-blender-assets` artifact, checks all 27 GLBs, Blender sources and previews, then uses the compiled Unreal Engine 5.9 Editor Python environment and Interchange to import:

- Buildings → `/Game/FRONTLINE/Buildings`
- Vehicles → `/Game/FRONTLINE/Vehicles`
- Environment → `/Game/FRONTLINE/Environment`
- Preview cards → `/Game/FRONTLINE/Previews`

The import script checks that each GLB becomes exactly one Static Mesh and each preview becomes exactly one Texture2D. The workflow fails rather than silently accepting missing meshes or previews.

The previously generated artifact used for the initial import integration is run `52231634862`, artifact `frontline-original-blender-assets`. A fresh successful generation is required before replacing that pinned artifact reference.

## Visual and performance status

The source models are original, stylized industrial mid-poly assets with UVs and packed PBR maps. They are **not final AAA art**. The generated previews show several blockout-level silhouettes, dark steel-heavy materials, limited faction differentiation and static aircraft/vehicle parts. They still need an in-engine camera/light review, stronger per-unit silhouettes, faction materials/markings, LODs, collision simplification, decals and animation before being called production-ready.

A successful asset-generation job only validates the Blender package. A successful Unreal import job is required before these meshes are available to the game. Android cooking, APK signing, device installation, actual play, and save/load persistence are separate release gates.
