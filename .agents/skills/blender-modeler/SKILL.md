---
name: frontline-blender-modeler
description: FRONTLINE-specific Blender modelling and review workflow using editable sources, measured geometry checks, eight-view critique, PBR validation and export compatibility gates.
license: MIT for included helper scripts; see LICENSE and THIRD_PARTY_NOTICE.md.
compatibility: Blender 5.0.1 (project-pinned), bundled Python and NumPy. Do not change the engine pipeline version without a separate compatibility test.
---

# FRONTLINE Blender Modeler

Use this skill before substantial edits to project buildings, non-combat support assets, landmarks and environment meshes. It adapts the spec → editable source → measured check → fixed multi-view review → targeted revision workflow from calebrisc/blender-modeler.

## Non-negotiable project constraints

- Read `docs/ART_DIRECTION_BIBLE.md`, `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md`, the current manifest, the existing asset source and the relevant Unreal import/build code before editing.
- Current generation is pinned to Blender 5.0.1. Do not import Blender 5.2+/5.3-only APIs or install a second Blender runtime into the workflow.
- Do not replace a sound model with a one-shot regeneration. Keep the existing `.blend` as the source of truth and make small, reviewable edits.
- Never use `reset_scene()` on a user's open scene. The project's headless workflow uses a temporary factory-startup scene and explicit output paths.
- No paid service, remote asset dependency, plugin, or MCP bridge is required. Do not enable live MCP or change local Blender preferences.
- Keep shipped designs original. Use references for construction logic and quality standards, not to copy recognizable proprietary models or branding.

## Geometry and compatibility contract

- Units: metres, Z-up, ground-centred origin at (0, 0, 0), project GLB axis convention unchanged.
- Preserve current world dimensions, build footprints, placement envelope, attachment points and collision assumptions by default.
- Do not apply a blanket scale to a model library. Improve perceived mass with clearer primary forms, structural depth and secondary layers inside the established footprint.
- Any proposed dimensional increase must first be checked against the Unreal building/unit registries, placement envelope, child attachment transforms, collision, map blockers and phone preview. Record the before/after bounds.
- No floating, buried, disconnected-by-accident, intersecting or zero-area parts. Intentional overlaps must be documented (for example, a fastener seated into a panel).
- Keep large-scale silhouette unique before spending triangles on tiny surface detail.

## Modelling stages

1. **Brief:** role, intended camera size, dimensions, pivot, silhouette, materials, source references, export path and compatibility dependencies.
2. **Primary masses:** build the recognizable shape first; check front, side, rear, top and three-quarter views.
3. **Secondary structure:** add role-specific wings, frames, supports, service decks, access, canopies, ducts, stairs, bays or other structural elements. Avoid applying the same decorative kit to every asset.
4. **Tertiary detail:** add restrained panel breaks, recessed trims, fasteners, vents, seams, handles, drains and surface wear only where they remain visible at RTS zoom.
5. **Materials:** use the project art bible. Base colour is colour data; roughness and normal maps are data maps. Metals, concrete, rubber, glass and painted cladding must not share one uniform response.
6. **Review:** run the geometry report and fixed eight-view sheet. Review near, default and far screen coverage. Compare with the previous version.
7. **Export:** save the editable Blender source, export GLB, re-import it into a clean Blender scene, validate bounds/materials/normals/textures, update manifest and rerender previews.
8. **Engine gate:** only claim engine approval after Unreal import and actual gameplay-camera/device review.

## Fixed review views

The helper renders four orthographic views (front, right, back, top), four perspective views (three-quarter left, three-quarter right, three-quarter back, low hero), and a separate RTS-distance stress view. The RTS-scale frame tests silhouette readability at a wider camera distance; it is not a substitute for review in the actual Unreal gameplay camera. Use identical camera definitions for before/after comparisons. The review sheet is evidence, not an approval by itself.

## Quality and performance

- Detail must have a purpose: silhouette, structure, use, material separation or a readable gameplay state.
- Prefer bevels that catch light at target camera distance; avoid micro-beveling every edge.
- Keep repeated parts and materials cacheable. Avoid dozens of needless material slots and unique tiny meshes.
- Preserve a mobile-oriented texture tier and enforce per-asset triangle/material/texture limits from the manifest and target-device measurements.
- Make LODs and collision a separate verified stage; do not infer them from a detailed render.
- Do not label an asset AAA or production-approved because the Blender script or GLB validator passed.

## Helper scripts included

- `scripts/bmod.py`: launches a headless Blender review run.
- `scripts/run_pipeline.py`: runs a model script, optional checks, fixed views and save.
- `scripts/check_geometry.py`: checks mesh health, component connectivity, contacts and optional dimensional specs.
- `scripts/render_views.py`: renders the repeatable eight-view sheet.
- `scripts/modelkit.py`: reusable hard-surface mesh, finishing and material helpers.
- `references/techniques.md`: modelling techniques and Blender API notes.

The helpers are imported only from this skill's local folder. They do not install extensions, contact external services, or modify Blender preferences.
