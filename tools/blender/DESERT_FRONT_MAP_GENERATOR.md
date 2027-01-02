# FRONTLINE Desert Front procedural map generator

This is a separate, deterministic Blender map-generation pipeline (generator v1.1.0). It does not modify the
64-model building/vehicle/environment package and does not replace the locally recovered
`FRONTLINE-mainmap.umap`.

## Generated content

- 16-bit grayscale PNG heightmap for Unreal Landscape import, with measured elevation range,
  recommended Landscape X/Y/Z scale and actor Z offset in the manifest.
- Terrain mesh with low-frequency basin and plateau forms, two broken ridge systems and
  deliberately smoother start/resource areas.
- Three strategic road corridors: central basin, northern ridge approach and southern
  industrial/service approach.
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
  --output /tmp/frontline-desert-front --size-m 900 --seed 41027 --resolution 257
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

This milestone creates deterministic **visual geometry only**. It does not yet:
- import the heightmap as a Landscape and GLBs into the local Unreal project;
- modify or save any `.umap`;
- move the user's authored base/resource actors;
- implement height-aware unit movement, terrain collision, slope traversal or navmesh;
- certify Android performance or final visual acceptance.

Those are explicit integration gates. The current gameplay code still assumes a largely
flat movement plane in several systems, so adding a visibly uneven terrain mesh directly
to the match before movement and collision are reconciled could make units float or clip.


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
