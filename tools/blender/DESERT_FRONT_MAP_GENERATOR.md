# FRONTLINE Desert Front procedural map generator

This is a separate, deterministic Blender map-generation pipeline (generator v1.2.5). It does not modify the
64-model building/vehicle/environment package and does not replace the locally recovered
`FRONTLINE-mainmap.umap`.

## Generated content

- 16-bit grayscale PNG heightmap for Unreal Landscape import, with measured elevation range,
  recommended Landscape X/Y/Z scale and actor Z offset in the manifest.
- Terrain mesh with low-frequency basin and plateau forms, two broken ridge systems and
  deliberately smoother start/resource areas.
- Three strategic road corridors: central basin, northern ridge approach and southern
  industrial/service approach.
- Road ribbon widths are 20 m for the central route and 18 m for each side route, with a 0.12 m
  surface offset to keep the visual mesh readable above the Landscape.
- A seeded, filtered rock scatter that avoids base clearances, the central field and road
  corridors.
- Separate GLBs for terrain, roads and rock scatter so Unreal can assign collision and
  visibility policies independently.
- A manifest recording generator version, seed, map dimensions, resolution, marker layout,
  route count and generated geometry budgets.

## Run

Run with Blender 5.0.1 or a separately validated compatible release. The GitHub workflow
installs the GLB exporter's NumPy dependency into the system Python path used by its Blender package.

Run with Blender:

```bash
blender --background --factory-startup --python tools/blender/generate_frontline_desert_map.py -- \
  --output /tmp/frontline-desert-front --size-m 900 --seed 41027 --resolution 505
```

The playable size is mandatory and explicit. Supported Landscape resolutions are 127, 253 and 505 vertices per side. The default 253 layout
uses 4 x 4 components, one 63-quad section per component, and gives approximately 3.57 m between
height samples on a 900 m map. 505 is a higher-detail option with higher generation/import cost.
The 16-bit heightmap is the intended Unreal Landscape source; GLBs are separate visual/reference
meshes and decorative assets. Do not silently use the 900 m target for the
recovered local 200 m map: the current local map's marker positions and floor bounds must
first be reconciled in the same Unreal coordinate space. The 900 m default in the manual
GitHub workflow generates a separate target-scale candidate, not an automatic replacement
for the local map.

## Current implementation boundary

The generator creates deterministic visual geometry and a pure-Python shaded-relief overview image; no Blender render engine is needed for CI preview output. A separate, safe Unreal Editor Python
import script is now included for the Landscape heightmap. It creates a new test map and does not
modify the user's authored main map. The following gates remain:
- run the importer in the actual UE 5.9 editor and inspect the saved test map;
- import/place the road and rock meshes after confirming the project's supported mesh importer;
- apply a reviewed desert Landscape material;
- connect terrain height to gameplay actor placement, unit movement, collision and navigation;
- certify Android performance and final visual acceptance.

The current gameplay code still assumes a largely flat movement plane in several systems.
Do not connect this heightmap to the live match until movement, collision and navigation are
reconciled; otherwise units can float, clip or become unable to traverse slopes.


## Safe Unreal Engine 5.9 Landscape import

The workflow artifact includes the heightmap and its manifest. Extract the artifact to:

`Unreal/BuildArtifacts/DesertFront/`

Then run `Unreal/BuildScripts/Import-DesertFrontLandscape.py` from the Unreal Editor Python environment.
The script creates a separate map at `/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST`,
imports the heightmap using the 5.9 Landscape Editor Subsystem and saves that test map.

The script refuses to overwrite an existing test map and never opens or modifies
`FRONTLINE-mainmap.umap`. It also reads the component layout and X/Y/Z scale from the manifest.
This import step still requires a real UE 5.9 editor run and visual/navigation review; CI syntax
validation is not a substitute for that test.


## Importing GLB visual meshes into the isolated test map

The FRONTLINE project already enables the Interchange and Interchange Editor plugins.
Unreal Engine 5.9 Interchange supports GLB/glTF import, and its Python asset-import workflow
uses `AssetImportTask` and `AssetTools.import_asset_tasks`.

After the Landscape test map has been created, extract the generated artifact to
`Unreal/BuildArtifacts/DesertFront/` and run
`Unreal/BuildScripts/Import-DesertFrontVisuals.py` from the Unreal Editor Python environment.

The script:
- imports the terrain GLB as a reference asset, without placing a duplicate terrain surface;
- imports and places the road and rock meshes into the separate test map;
- leaves collision disabled on those preview actors until the movement/navigation pass;
- refuses to duplicate preview actors with the same labels;
- never opens or modifies `FRONTLINE-mainmap.umap`.

The script is syntax-checked in CI, but the Interchange import and actual UE 5.9 scene result
still require a real editor run. The project’s local working tree and authored main map remain
outside this automation.
