# FRONTLINE Desert Front PBR Surface Library

This package is the first production-material pass for the isolated Desert Front test map. It replaces flat material tints with repeatable, tileable surface maps.

## Surface families

- **Sand:** fine dune ripples, broad tonal drift, fine grains and high roughness.
- **Gravel:** pebble clusters, irregular relief and cavity variation.
- **Road:** darker compacted dusty soil with subtle longitudinal wear grooves; its albedo is deliberately separated from the lighter sand so route corridors remain readable at RTS camera distance.
- **Rock:** layered mineral variation, fractures and stronger normal relief.

Each family is generated at 1024 × 1024 and contains four maps:

| Map | Format | Meaning |
|---|---|---|
| BaseColor | RGB8, sRGB | Surface albedo and color variation |
| Normal | RGB8, tangent-space DirectX convention | Fine surface relief |
| ORM | RGB8, linear | R = ambient occlusion, G = perceptual roughness, B = metallic |
| Height | 16-bit grayscale | Source height field for later material blending or displacement studies |

These are original procedural assets generated from a fixed seed using NumPy. They are tileable and deterministic: identical seeds and parameters produce identical hashes.

## Unreal import

The script Unreal/BuildScripts/Import-DesertFrontPBRMaterials.py imports BaseColor, Normal and ORM into:

/Game/FRONTLINE_Assets/Materials/DesertFrontPBR/Textures

It builds four surface materials:

- M_FL_DesertFront_Sand_PBR
- M_FL_DesertFront_Gravel_PBR
- M_FL_DesertFront_Road_PBR
- M_FL_DesertFront_Rock_PBR

The isolated test Landscape receives Sand, RoadsPreview receives Road, and RockScatterPreview receives Rock. Gravel is generated and imported as a ready-to-use material for the next terrain-layer pass.

The updated road GLB includes explicit world-scaled UVs (14 m texture repeat length). The import script reimports only that road mesh and updates the existing RoadsPreview component; it does not create a duplicate actor.

## Validation and limits

CI checks determinism, non-flat color/normal/height channels, valid PNG headers and dimensions, PBR manifest contents, and the road GLB's TEXCOORD_0 channel. The Unreal import script also checks that the current open world is exactly DesertFront_Generated_TEST, recompiles every material and saves only that test map.

This is not the final AAA environment. It establishes a reusable PBR foundation. The next visual passes still need to add controlled sand/gravel/rock blending across slopes, larger environmental silhouettes and set dressing, improved rock geometry/variation, and a reviewed lighting/post-process setup. Those passes must be inspected in the editor and profiled on the intended Android device; no desktop-only setting is assumed to be mobile-safe.

FRONTLINE-mainmap.umap is outside the importer's target and must remain untouched.
