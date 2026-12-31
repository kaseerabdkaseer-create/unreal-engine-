# FRONTLINE Q4 — Run17 role-specific chassis change log

**Parent review:** [Run16 visual review](FRONTLINE_Q4_RUN16_VISUAL_REVIEW_AR.md)  
**Source:** `.agents/skills/blender-modeler/models/batch7/build_batch.py`  
**Scope:** refine existing 24 unit studies only; no new unit assets.

## Changes in this iteration

- Added 24 role-specific asymmetric primary-hull profiles rather than reusing one faction-wide hull profile.
- Added role-specific cabin proportions to reinforce body identity.
- Industrial AtlasAirlift no longer inherits the tracked running-gear kit; its base is rebuilt around connected lift pads and landing skids.
- Rapid CargoSkimmer no longer inherits the road-wheel kit; it uses connected lift pods.
- Signal lift-pod dimensions now vary by role, while staying inside the same declared unit envelope.
- The existing original Blender sources and all measurement/render gates remain in place.

## Required proof

The Q4 workflow must still pass Blender 5.0.1, 24/24 model generation, 0 geometry errors, 0 warnings, and the original dimension tolerance. These checks are necessary, not visual approval. Review Clay sheets first and compare silhouette at RTS-distance before Shaded/PBR. If a body remains generic or an attachment floats, reject and refine it.

No GLB/Unreal/Android approval is claimed by this source iteration.
