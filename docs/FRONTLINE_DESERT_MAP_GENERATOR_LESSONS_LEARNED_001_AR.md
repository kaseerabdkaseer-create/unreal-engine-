# FRONTLINE Desert Front generator — Lessons Learned 001

**Date:** 2027-01-02  
**Affected workflow:** `FRONTLINE Desert Front Map Generator`  
**Failed run:** [53226026869](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53226026869)  
**Job:** `164827732846`

## Symptom

- Deterministic terrain math tests passed.
- Blender constructed the scene, then failed while exporting the first GLB.
- The following validation step also failed because the manifest had not been written.
- The later missing-manifest error was secondary and obscured the first failure.

## Verified root cause

The Debian Blender 5.0.1 GLB exporter imports NumPy from Blender's Python runtime. The runner installed Blender but did not install the `python3-numpy` package visible to that runtime:

```
ModuleNotFoundError: No module named 'numpy'
```

Because export failed before the manifest write, the manifest-not-found message was a downstream symptom.

## Corrective action

- Install `python3-numpy` alongside Blender.
- Add a Blender-side NumPy import smoke check immediately after installation.
- Keep the 16-bit grayscale Landscape heightmap writer dependency-free.
- Validate heightmap dimensions/bit depth and GLB files before artifact upload.
- Keep deterministic math tests independent of Blender.

## Verification

- Four original deterministic terrain tests passed in the failed run.
- A fifth test now validates 16-bit grayscale PNG encoding and sample range.
- Corrected end-to-end verification is pending until dependency smoke check, generation, GLB validation and artifact upload all pass.

## Prevention

- Declare Blender add-on/runtime Python dependencies explicitly.
- Fail fast on import smoke checks before generating geometry.
- Identify the earliest causal error in logs, not just downstream missing outputs.
- Do not accept the map until generated artifacts, Unreal Landscape import, gameplay-camera review, navigation and Android profiling are complete.

## Files changed

- `tools/blender/frontline_desert_map_math.py`
- `tools/blender/generate_frontline_desert_map.py`
- `tests/test_frontline_procedural_map_math.py`
- `.github/workflows/frontline-desert-map-generator.yml`
- `tools/blender/DESERT_FRONT_MAP_GENERATOR.md`
- `Unreal/BuildScripts/Import-DesertFrontLandscape.py`

## Scope boundary

This creates a separate 900 m target-scale candidate package. It does not replace or edit the recovered local `FRONTLINE-mainmap.umap`, the existing 64-model package, or the user's local working tree.
