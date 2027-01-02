# FRONTLINE Desert Front generator — Lessons Learned 003

**Date:** 2027-01-02  
**Affected workflow:** `FRONTLINE Desert Front Map Generator`  
**Failed run:** [53227588483](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/53227588483)

## Symptom

- The 200-seed terrain sweep passed.
- Blender successfully generated the heightmap and all three GLBs.
- The process aborted during the overview preview render with exit code 134 (core dumped).
- No Python traceback identified a specific failing Blender function.

## Verified observation and limits

The abort occurred inside the preview-render stage after the generator selected `BLENDER_EEVEE`. The available log does not prove whether the underlying cause was the headless render device, driver/runtime support, or a Blender build defect. It would be inaccurate to claim a more specific root cause without a reproducer.

## Corrective action

- Replace the Eevee preview with Blender Workbench, which uses the generated materials' viewport colors and does not require an Eevee render device.
- Reduce the overview preview from 1280x1280 to 1024x1024.
- Keep the preview as a QA-only image; it is not exported into the Unreal runtime assets.
- Bump the generator/importer/CI contract to v1.2.2.

## Verification

The corrected workflow is being rerun. Acceptance requires a completed Workbench render, PNG validation, GLB validation and artifact upload. The 200-seed sweep has already passed on the preceding run.

## Prevention

- Prefer CPU/headless-compatible preview engines in CI unless a GPU render environment is explicitly provisioned.
- Keep render preview failure separate from the core heightmap/mesh generation so the earliest failing stage remains visible.
- Keep the preview in the artifact for visual inspection; a file-header check alone does not establish visual quality.
- Require a real Unreal 5.9 Landscape import and visual/gameplay review before accepting the map.

## Scope boundary

The generator remains a separate Desert Front candidate. It does not modify the user's local `FRONTLINE-mainmap.umap`, the existing 64-model package, or local working files.
