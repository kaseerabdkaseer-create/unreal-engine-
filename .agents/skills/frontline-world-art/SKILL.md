---
name: frontline-world-art
description: "Create and review original stylized-realistic 3D art for FRONTLINE using Blender procedural modelling, PBR materials, Unreal integration and Android gameplay-camera review."
---

# FRONTLINE World Art

## Visual identity
- Industrial sci-fi with weathered concrete, graphite metal, restrained amber hazard accents and faction signal colors.
- Strong silhouettes and layered scale: large landmarks, medium structures, small repeatable details.
- Keep the central Relay routes readable; put most non-interactive dressing on map shoulders.
- Give each functional building a clear silhouette and a small set of distinctive details.

## Asset workflow
1. Check the art direction bible and existing material palette.
2. Build one representative prop with correct scale, bevel-like layered forms and readable surface separation.
3. Reuse shared materials and meshes where possible; avoid creating unique resources per repeated detail.
4. Add restrained emissive accents and simple visual wear.
5. Check the prop at the actual RTS camera distance and on a low-resolution display.
6. Reuse the proven module only after verifying its visual fit.

## Unreal and Android performance
- Target Unreal Engine 5.9 and Android ARM64; verify renderer/material features in the actual project's configured rendering path.
- Prefer scalable mesh/material features supported by the target Android devices.
- Keep static decoration separate from gameplay actors and avoid unnecessary physics bodies.
- Watch mesh count, material count, texture memory and overdraw.
- Use LODs or reduced detail for distant and repeated props when a future asset set requires it.

## Evidence
Record the scene/camera used for review. A successful Blender export is not visual validation; Unreal import, a gameplay-camera capture and a target-device check are still required. Use the asset ladder in `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`.
