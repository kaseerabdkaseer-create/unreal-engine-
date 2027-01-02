# FRONTLINE Desert Front generator — Lessons Learned 001

**Date:** 2027-01-02  
**Affected workflow:** `FRONTLINE Desert Front Map Generator`  
**Failed run:** [53226026869](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53226026869)  
**Job:** `164827732846`

## Symptom

- Deterministic terrain math tests passed.
- Blender constructed the scene, then failed while exporting the first GLB.
- The following validation step also failed because the manifest had not been written.
- The workflow initially reported the later missing-manifest error, which was secondary and obscured the first failure.

## Verified root cause

The Debian Blender 5.0.1 GLB exporter imports NumPy from Blender's Python runtime. The runner installed Blender but did not install the `python3-numpy` package visible to that runtime:

```
ModuleNotFoundError: No module named 'numpy'
```

Because export failed before the manifest write, the manifest-not-found message was a downstream symptom, not a second independent defect.

## Corrective action

- Install `python3-numpy` alongside Blender in the generation workflow.
- Add an explicit Blender-side NumPy import smoke check immediately after installation.
- Keep the 16-bit grayscale Landscape heightmap writer dependency-free (Python standard library).
- Validate the heightmap header/dimensions/bit depth and all GLB files before uploading artifacts.
- Keep the math tests independent of Blender so terrain determinism and PNG encoding can be checked before scene generation.

## Verification

- Four original deterministic terrain tests passed in the failed run.
- A fifth test now validates 16-bit grayscale PNG encoding and sample range.
- The corrected end-to-end workflow is being rerun; final verification remains pending until Blender's NumPy smoke check, generation, GLB validation and artifact upload all pass.

## Prevention

- Treat Blender add-on/runtime Python dependencies as explicit CI dependencies.
- Fail fast on import smoke checks before spending time generating geometry.
- Validate the earliest causal error in logs rather than treating a downstream missing output as the root cause.
- Do not mark the map accepted based on source-contract tests alone; require generated artifacts, Unreal Landscape import, gameplay-camera review, navigation checks and Android profiling.

## Files changed

- `tools/blender/frontline_desert_map_math.py`
- `tools/blender/generate_frontline_desert_map.py`
- `tests/test_frontline_procedural_map_math.py`
- `.github/workflows/frontline-desert-map-generator.yml`
- `tools/blender/DESERT_FRONT_MAP_GENERATOR.md`

## Scope boundary

This work generates a separate 900 m target-scale candidate package. It does not replace or edit the recovered local `FRONTLINE-mainmap.umap`, the existing 64-model package, or the user's local working tree.
