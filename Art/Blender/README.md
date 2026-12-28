# FRONTLINE — Blender Architecture Workbench

Isolated procedural Blender architecture study.

## Prototype assets
- RepairServiceDepot: three-bay service workshop, gantry, HVAC, parts annex.
- SupplyDepot: warehouse, loading canopy, dock doors, cargo modules.
- CommunicationsHub: control deck, mast, signal dishes, solar panels.

## Production conventions
- Metric units (meters); pivot centered on XY with ground at Z=0.
- Separate GLB per building; shared named PBR materials.
- Master .blend and overview render are retained for review.
- First-pass prototypes only: not approved final art.
- Require silhouette, topology, normals, GLB re-import, Unreal material, Android performance and scale QA before production approval.

The GitHub Actions workflow runs on a separate branch and runner. It does not edit the Android preview project or its workflow.
