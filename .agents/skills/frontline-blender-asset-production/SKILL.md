---
name: frontline-blender-asset-production
description: Build and refine original FRONTLINE buildings, facilities, industrial props and environment assets in Blender through reference research, measured geometry checks, PBR authoring, multi-view review and verified GLB export.
---

# FRONTLINE Blender Asset Production

Use this skill before creating or substantially revising FRONTLINE architectural, facility, industrial-prop or environment models. The existing procedural generator is a useful source of blockouts and repeatable parts; it is not the final quality ceiling and must not be the only modelling approach.

## 1. Inspect before modelling

1. Read `docs/ART_DIRECTION_BIBLE.md`, `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md`, the current asset manifest and the relevant model source.
2. Open the existing `.blend` and inspect the GLB and contact-sheet images before deciding whether to refine, kitbash or rebuild.
3. Identify the actual gap: silhouette, proportions, scale, geometry, material, UVs, missing parts, export, readability or performance.
4. Do not generate a replacement just because a model can be regenerated. Preserve strong existing work and make targeted changes.

## 2. Research and write an asset brief

For each asset, record:
- gameplay/display role and the player's visual read;
- real-world or plausible reference dimensions, with source links;
- front, side and three-quarter reference views where available;
- world dimensions, origin/pivot, orientation and attachment/contact points;
- primary silhouette, major masses, secondary details and material families;
- intended near/default/far screen size;
- triangle, material-slot and texture-memory budgets taken from measured target-device constraints;
- source/provenance and licence status for every external reference or input asset.

Use references to learn function, proportions and construction logic. The resulting design must remain an original FRONTLINE design; do not copy another game's distinctive model or branding.

## 3. Choose the modelling method deliberately

- Use procedural/parametric builders for repeated modules, standard fittings, panels, pipes, barriers and controlled variants.
- Use deliberate mesh editing and carefully structured modifier stacks for distinctive silhouettes and one-off architecture.
- Keep one editable Blender source per asset and a reproducible script where scripting is useful.
- Iterate the same source; do not throw away the model and regenerate it from scratch each round.
- Work on a copy or a new version. Never overwrite the original source asset during an experiment.

## 4. Geometry and hard-surface quality

- Establish dimensions and contact points before details.
- Build primary, secondary and tertiary forms in separate review passes.
- Use bevels only where they catch light at the intended camera distance; keep bevel widths consistent with physical scale.
- Inspect Boolean cuts, support loops, shading transitions, weighted normals, non-manifold edges, loose vertices, zero-area faces, flipped normals and unapplied or negative scale.
- Check every attachment and contact: no floating trim, disconnected pieces, unintended gaps or buried functional details.
- Compare triangle counts before and after each detail pass. Remove geometry that does not change the silhouette or read at the target screen size.

## 5. UVs, materials and PBR

- Keep UVs and texel density consistent across assets that appear together.
- Base colour uses the correct colour space; roughness, normal and other data maps use non-colour data settings.
- Check tangent-space normal orientation and the GLB metallic-roughness convention.
- Vary roughness according to material and surface wear; do not solve material quality by adding arbitrary saturation or emissive colour.
- Use the FRONTLINE art bible as the production palette. The Android preview viewer's background, lights, grid and displayed colours are inspection-only and never approve final in-game colours.
- Keep the current project's GLB texture contract unless a tested migration is approved.

## 6. Measured QA and visual review

Run both numeric and visual checks on one coherent asset at a time:
- bounding dimensions, scale, pivot, triangle count and material count;
- connected components, floating parts, gaps and contact/embedded relationships;
- manifold health, normals, loose/degenerate geometry and UV coverage;
- map presence, texture resolution, missing image references and GLB integrity;
- fixed multi-view review: front, side, rear, top and three-quarter views;
- phone preview inspection at close, normal and distant zoom levels.

A successful script exit is not enough. Review the report and images, correct every critical error, and save the evidence with the asset.

## 7. Export and verify

1. Export a clean GLB from the editable Blender source with the agreed scale, axes, pivot and exact object scope.
2. Re-import the GLB in a fresh Blender scene and verify dimensions, orientation, materials, textures and normals.
3. Add it to the asset manifest and regenerate its preview image.
4. Load it in the existing AndroidPreview viewer to check the model-selection and rotation/zoom inspection path.
5. Import it into Unreal and inspect under the actual FRONTLINE art lighting and RTS camera.
6. Add LODs, simplified collision and engine-specific setup only where required and test them in the target project.
7. Measure the Android build before claiming an optimization or performance target is met.

## 8. Compatibility and external skill policy

- The verified FRONTLINE Blender GitHub Actions run `52765072285` used Blender `5.0.1`. Recheck the version from the current workflow log before using a new helper script.
- The external `calebrisc/blender-modeler` workflow documents Blender 4.2+ and was developed/tested on 5.2. Its headless workflow is a candidate for an isolated smoke test against the project's 5.0.1 environment. Its optional live MCP setup is not required for this project and must not be enabled as part of routine CI.
- The `EL4CTEO/blender-skills` modelling/QA/PBR/export/optimization scripts document Blender 5.2/5.3. Treat their written methods as references for now; do not execute their scripts in the 5.0.1 pipeline until compatibility is tested or the pipeline version is deliberately upgraded.
- Inspect scripts and dependencies before running them. Use only a temporary working copy, with explicit input/output paths. Do not run installers, change Blender Online Access preferences, load unknown add-ons, or overwrite source files as a side effect.
- No paid service, subscription or API dependency without the user's approval.

## Acceptance gate

An asset is ready for the next stage only when its editable source, reference/brief, measurements, reviewed views, PBR maps, exported GLB, manifest entry and QA evidence agree. It must also read correctly in the Android viewer and in the Unreal gameplay camera. A beautiful close-up render alone is not acceptance.


## Q2 library-wide quality pass

The current 64-model content pass is a library-wide refinement, not a blind uniform scale operation.

- Preserve measured world dimensions and ground-centred pivots unless a real-world reference and placement check justify a scale change.
- Increase perceived architectural mass through roofline, structural frames, service wings, loading canopies and readable functional elements where the model's role supports them.
- Add geometry only when it changes silhouette, communicates function or catches light at the intended view distance.
- Keep the 1024px base-colour / 512px roughness+normal mobile texture tier unless profiling justifies another tier.
- Treat façade detail helpers as a starting point: inspect their placement on each distinct building family and remove intersections, floating parts, buried surfaces or repetition that harms visual identity.
- Use the contact sheets for whole-library silhouette separation, then inspect individual .blend and GLB models from front, rear, left, right and oblique views.
- Check the per-model triangle cap and texture sizes. More geometry is not automatically more quality.
- Re-run the 64-model generation in the Q2 branch, validate the embedded textures and dimensions, compare before/after contact sheets, and only then update the phone-preview package.
- Do not approve viewer-stage colours as final game materials. Final colours and lighting require the Unreal gameplay scene and Android target.

**Q2 acceptance:** all assets remain valid GLB, world dimensions are positive and justified, silhouettes are clearer across their category, no unintended geometry intersections are introduced, PBR maps meet the declared tier, and the complete package remains within measured Android content budgets.
