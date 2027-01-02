# FRONTLINE Desert Front generator — Lessons Learned 004

**Date:** 2027-01-02  
**Affected workflow:** `FRONTLINE Desert Front Map Generator`  
**Failed runs:** [53227826315](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53227826315), [53227830065](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53227830065)

## Symptom

- The 200-seed deterministic terrain sweep passed.
- Heightmap and GLB generation completed before Blender aborted with exit code 134 during the preview stage.
- Switching from Eevee to Workbench did not eliminate the process abort.
- Logs did not provide a Python traceback identifying a single failing native function.

## Verified observation and limits

The abort remained associated with the Blender process after the preview-engine change. The logs do not establish whether the fault was a Blender build/runtime defect, native renderer state, or another native-library interaction. No narrower root cause is claimed.

## Corrective action

- Remove Blender rendering from the CI preview path entirely.
- Generate the overview PNG using a deterministic pure-Python rasterizer in `frontline_desert_map_math.py`.
- Shade the height field and overlay the three road corridors, resource rings, base rings and seeded rock positions.
- Keep this preview separate from the runtime GLBs and Landscape heightmap.
- Bump the generator/importer/CI contract to v1.2.3.
- Add a unit test that checks RGB PNG encoding, dimensions and decompressed pixel payload.

## Verification

The corrected workflow is being rerun. Acceptance requires:
1. the 200-seed sweep passes;
2. the pure-Python preview test passes;
3. Blender produces the 505x505 Landscape heightmap and three GLBs;
4. preview/heightmap/GLB validations pass;
5. the artifact uploads successfully.

## Prevention

- Keep CI validation independent of GPU/render-engine availability.
- Prefer deterministic CPU-side visual QA output when a full render is not required.
- Do not interpret a generated preview's valid PNG header as proof of visual quality; inspect the actual image.
- Require a real Unreal 5.9 Landscape import and visual/gameplay review before accepting the map.

## Scope boundary

The generator remains a separate Desert Front candidate. It does not modify the user's local `FRONTLINE-mainmap.umap`, the existing 64-model package, or local working files.
