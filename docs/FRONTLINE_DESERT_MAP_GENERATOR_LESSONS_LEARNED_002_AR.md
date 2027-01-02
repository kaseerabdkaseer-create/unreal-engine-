# FRONTLINE Desert Front generator — Lessons Learned 002

**Date:** 2027-01-02  
**Affected workflow:** `FRONTLINE Desert Front Map Generator`  
**Failed runs:** [53227320673](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53227320673), [53227326549](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53227326549)

## Symptom

- Deterministic math tests passed.
- Terrain, roads, rocks and the 16-bit heightmap were generated successfully.
- The generator failed while setting the preview render engine, so the manifest was never written and the following validation reported a missing manifest.

## Verified root cause

The CI runner installed Debian Blender 5.0.1. This build exposes the render engine enum `BLENDER_EEVEE`, not `BLENDER_EEVEE_NEXT`. The latter enum assignment raised:

```
TypeError: bpy_struct: item.attr = val: enum "BLENDER_EEVEE_NEXT" not found
```

The missing manifest was a downstream effect of the preview-render exception, not an independent output-path issue.

## Corrective action

- Select the Blender 5.0.1-supported `BLENDER_EEVEE` engine for the overview render.
- Bump the generator contract to v1.2.1 and update the importer/workflow version checks.
- Add a 200-seed terrain sweep to test determinism, distinct outputs and bounded elevation/relief.
- Keep manifest creation after all required generation steps so a failed preview cannot produce a misleading partial package.
- Keep the preview in the CI artifact and validate its PNG header and dimensions.

## Verification

The corrected workflow is being rerun. Acceptance requires:
1. the 200-seed sweep passes;
2. Blender generates the 505x505 Landscape package;
3. the overview preview renders and validates;
4. all three GLBs validate;
5. the artifact uploads successfully.

## Prevention

- Check Blender version-specific enum values before using render-engine identifiers.
- Add a minimal render smoke test whenever a new preview/render stage is introduced.
- Keep generation and validation fail-fast, and preserve the earliest causal error in the lesson record.
- Do not accept the map based only on CI. A real Unreal 5.9 import and visual/gameplay review remain mandatory.

## Scope boundary

This change still produces a separate Desert Front candidate. It does not modify the user's local `FRONTLINE-mainmap.umap`, the existing 64-model package, or local working files.
