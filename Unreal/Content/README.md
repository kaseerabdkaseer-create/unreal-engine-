# FRONTLINE Blender → Unreal content bridge

The latest validated Blender package contains **28 original models** with editable Blender sources and PNG previews:

- **11 building meshes:** CommandHub, Workshop, Generator, Extractor, RelayBeacon, Bastion, ResearchLab, Hangar, Warehouse, TradeExchange and StrategicSystemsComplex.
- **8 vehicles/units:** Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard and Wraith.
- **9 environment modules:** AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier, WaterSurface, AirfieldRunway, AirfieldApron and AirTrafficControlTower.

The complete product target remains **46 distinct buildable building types** (16 shared + 10 for each of three command doctrines). The 11 current building meshes are an art library, not proof that all eleven have gameplay code: Unreal C++ currently maps ten building types. StrategicSystemsComplex is the eleventh validated art mesh and still needs an Unreal enum/runtime visual mapping, build recipe, cost/time/prerequisite, functionality and save integration.

## Latest validated 512px package

Blender pipeline [run 52753264845](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52753264845) passed generation, GLB validation, PBR-map validation and mobile-geometry metadata validation for all 28 assets.

- Artifact: `frontline-original-blender-assets`, ID `18242113202`, 259,442,238 bytes.
- SHA-256: `90bc9a200a29e44ace4ed1ed939c8715bebc04a1187697f6ad2e12310f18f9ae`.
- Contents: 28 GLBs, 28 editable Blender sources, 28 PNG previews and one manifest (85 files).
- All assets use 512px Base Color / Roughness / Normal maps.
- Total geometry: **204,380 triangles** (50,648 buildings, 120,828 vehicles/units, 32,904 environment). This is 50.8% below the first 27-model package's 415,052 triangles. The latest pack is 9,880 triangles larger than the prior 27-model pass because it adds StrategicSystemsComplex.

StrategicSystemsComplex contains 5,028 vertices and 9,880 triangles, with 9 PBR materials and 27 embedded texture images. Its isolated preview shows a raised central signal core, stacked rings and four service pylons. It is approved for Unreal import trial only; this is not yet a playable building or final art acceptance.

## Automated cloud import

The GitHub Actions workflow `.github/workflows/frontline-editor-cloud-build.yml` downloads a validated Blender artifact, checks the GLBs, Blender sources and previews, then uses the compiled Unreal Engine 5.9 Editor Python environment and Interchange to import:

- Buildings → `/Game/FRONTLINE/Buildings`
- Vehicles → `/Game/FRONTLINE/Vehicles`
- Environment → `/Game/FRONTLINE/Environment`
- Preview cards → `/Game/FRONTLINE/Previews`

The importer and source-contract tests now expect 28 GLBs and 28 preview textures.

The currently active Editor build run 52741381238 is still compiling `FRONTLINEEditor Linux Development` (step 13). Its import and UAsset persistence steps are pending, and this running job still points at historical asset run `52232233320`. Do not edit the Editor workflow while that job remains active, because the workflow uses cancel-in-progress concurrency. After it finishes, update the workflow to use Blender run `52753264845` / artifact `18242113202` and rerun the Editor build/import. The import counts must be 28 meshes and 28 preview textures.

## Visual and performance status

The source models are original stylized industrial assets, not final AAA art. The new StrategicSystemsComplex has a distinct first-pass silhouette, but its dark surfaces and functional scale still need review in Unreal from the RTS camera. Existing buildings and units also need continued differentiation, LODs, collision simplification, decals, animation and faction/owner state.

A successful asset-generation job validates the Blender package only. Unreal Editor compile/import, UAsset persistence, actual game runtime, Android cooking/packaging, device installation, gameplay and save/load persistence remain separate release gates.


## Recovered local 64-mesh library — separate from the 28-model bridge

A separate local recovery on the developer workstation contains 64 Static Mesh assets (47 Buildings, 9 Environment and 8 Vehicles) under `/Game/FRONTLINE_Assets`, plus the locally authored `FRONTLINE-mainmap.umap`. The reported recovered package contains 2,055 files / 752.20 MB. **These local assets and the map are not currently present in this GitHub branch.** The repository's reproducible Blender/Interchange pipeline described above is a separate 28-model package imported under `/Game/FRONTLINE`.

Do not assume the 64 local meshes are available in a clean clone, CI runner or release package. Do not silently substitute the 28-model package for them, or mass-rewrite asset paths by guessed names. Before release, verify provenance/licensing and select a reproducible delivery method (versioned Content with suitable large-file handling, or deterministic asset generation/import). Keep `/Engine/Maps/Entry` as the safe default until the intended authored map and every referenced asset are actually present in source control and pass a clean-checkout package test.

The local authored-map integration code reuses exact mesh references from tagged map actors when that level is opened. If those markers are absent, it deliberately falls back to the existing generated theatre.
