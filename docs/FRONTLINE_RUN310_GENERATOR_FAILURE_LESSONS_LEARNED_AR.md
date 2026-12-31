# FRONTLINE Blender Pipeline — Run310 Lessons Learned

**Date:** 31 December 2026
**Workflow:** [FRONTLINE Blender Asset Pipeline Run310](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52932872842)
**Job:** 163879732156 — Generate original FRONTLINE GLB kit
**Result:** Failure in asset generation; no artifacts uploaded.

## Symptom

- Blender installed successfully.
- Generation began and exported earlier assets, including previews.
- While generating the vehicle set, the run stopped at the Sentinel builder.
- Step 5 subsequently reported that asset-manifest.json did not exist.
- PBR validation, contact sheets and uploads were skipped.

## Verified root cause

The log traceback is explicit:

- make_sentinel() called make_vehicle().
- make_vehicle() called make_vehicle_primary_hull().
- The helper attempted obj.data.materials.append(M[body_mat]).
- M is not a global in the production generator. The global production material dictionary is MATS.
- The next line also called mk.finish(...), but mk is not defined in the production generator. The generator provides finish_obj(...).

The missing manifest was a secondary symptom: generation crashed before it reached the final manifest write. It was not a path or filename mismatch.

## Fix

- Replace the invalid M[body_mat] / mk.finish(...) pair with finish_obj(obj, body_mat, bevel=0.14).
- Keep the existing sloped hull geometry and dimension envelope.
- Add a source contract test for make_vehicle_primary_hull() that requires the production finish helper and rejects the undefined aliases.

## Verification required

1. The source contract suite must pass, including the new helper regression test.
2. The Blender 5.0.1 full asset pipeline must regenerate all 64 assets.
3. Manifest must be written, with 64 records and all expected 47 building meshes, 8 vehicles and 9 environment assets.
4. GLB v2, embedded PBR maps, triangle budgets, eight-view sheets and preview images must all pass.
5. Artifacts must upload successfully. This does not yet mean visual approval, Unreal import, Editor compile, or Android acceptance.

## Prevention

- Do not copy helper calls from a skill module into the production generator without adapting its local API names.
- Add an AST/source contract for helpers that use shared materials or finishing functions.
- Treat missing output files as downstream symptoms until the earliest traceback is identified.
- Inspect the generation step's final log lines before retrying a long Blender run.

## Files

- tools/blender/generate_frontline_assets.py
- tests/test_frontline_art_content_integration.py
- docs/FRONTLINE_RUN310_GENERATOR_FAILURE_LESSONS_LEARNED_AR.md

No claim of a successful rerun is made here. The next automatically triggered Blender pipeline run is the verification gate.