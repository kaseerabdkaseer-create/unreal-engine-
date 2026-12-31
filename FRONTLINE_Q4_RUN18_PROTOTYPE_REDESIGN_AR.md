# FRONTLINE Q4 Run18 — Prototype-first redesign

**Parent:** Run17 full review in FRONTLINE_Q4_RUN17_FULL_VISUAL_AND_GEOMETRY_REVIEW_AR.md  
**Models:** Industrial HeavyHauler, Rapid CargoSkimmer, Signal LongRangeObserver  
**Purpose:** test a structural silhouette change on one representative model per doctrine before regenerating all 24 studies.

## Changes

- Added --only to build_batch.py so the workflow can build one selected existing model per doctrine.
- HeavyHauler: larger three-cell freight train on a reinforced raised bearing deck.
- CargoSkimmer: lateral wing planform now spans the vehicle's Y axis; adds one visibly suspended freight module instead of tiny longitudinal pods.
- LongRangeObserver: larger raised observation tower and sensor loop supports, integrated into the centre body.
- Service pods shifted inward to intersect the main hull, role markers placed directly on cabin roofs via returned cabin geometry, and wheel contact is based on wheel radius.
- AtlasAirlift skid/pad positions now align and meet the ground; this is an early geometry repair, not yet validated in this prototype-only run.

## Workflow behavior

Run18 builds only one model per doctrine to minimize repeated full-batch generation while visual design is being resolved. A green run means the three prototypes pass the scripted geometry/dimension/ground/connectivity checks; it does not mean they are visually approved. We must inspect their RTS clay/shaded views before scaling changes to the remaining 21 units.

## Acceptance

1. Each prototype has zero geometry errors and warnings, dimensions within tolerance, and correct ground contact.
2. RTS-distance silhouettes are obviously different within and across doctrines.
3. Main mass reads from a neutral clay render without colour/emissive/decals.
4. Parts are physically supported and intersect intentionally with the central body; do not suppress the connectivity test to manufacture a pass.
5. Only after visual approval do we expand the approach to other units.
