# Cross-checked workflow notes from additional Blender skills

Reviewed against the MIT-licensed EL4CTEO/blender-skills guidance (upstream docs target Blender 5.2/5.3).

- Silhouette, dimension and contact first; surface detail second.
- Choose bevel width from physical dimensions and nearby edge clearance. Do not apply one bevel preset to every part.
- QA one coherent asset at a time; list errors, warnings, deliberate exceptions, and skipped checks separately.
- UV density is a measured px/m value; inspect the spread and each island, not only the mean.
- Base Color is normally sRGB; roughness, metallic, AO and normal data are Non-Color. Verify tangent convention through the actual GLB importer.
- Keep game budgets empirical: measure triangles, material slots, texture memory, draw calls, screen coverage and worst-frame performance on the target Android device.
- Export exact object scope and re-import the GLB in a clean Blender scene before Unreal import.

Compatibility boundary:
- The EL4CTEO tools target Blender 5.2/5.3; they were not copied or executed in the pinned Blender 5.0.1 build.
- Avoid 5.2/5.3-only APIs until a separate version-upgrade decision and smoke test.
- No installer, add-on, MCP server or local preference change is required by these notes.
