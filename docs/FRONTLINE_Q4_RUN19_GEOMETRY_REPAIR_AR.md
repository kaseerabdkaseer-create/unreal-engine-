# FRONTLINE Q4 Run19 — HeavyHauler and LongRangeObserver geometry repair

Run18 proved CargoSkimmer passes the current scripted geometry envelope. HeavyHauler and LongRangeObserver failures were traced to explicit disconnected geometry and one width-envelope overrun.

## Verified Run18 defects

### HeavyHauler
- 9 geometry errors.
- Cargo band and corner-rib meshes were inset/offset from the actual tapered cargo-cell front faces, so the geometry connectivity audit identified them as floating.
- Rear loading deck reached beyond the 5.0 m declared width: reported width 5.3 m.
- Cargo-bearing deck had a small 0.02 m vertical clearance under cargo cells.

### LongRangeObserver
- 3 geometry errors.
- Both side sensor panels were positioned too far from the tower (0.29 m closest gap).
- The observation ring and all four supports formed a disconnected island; the outer support did not reach the arch and none began inside the tower mass.

## Changes applied

- Narrowed and recentered HeavyHauler rear loading deck within the declared envelope.
- Moved cargo bands/ribs to the calculated front face of their cargo cells with a small intentional overlap.
- The first contact adjustment mistakenly added 0.06 m to cargo-cell height rather than moving the cells down. Run19 caught the resulting 0.06 m height-envelope overrun; that adjustment was rejected.
- Shifted LongRangeObserver sensor panels inboard so they intersect the raised tower; added a structural cross-member under them.
- Started observation-loop supports inside the tower volume and extended them into the ring tube.

## Visual caveat

The Run18 images show CargoSkimmer is more readable than before, but the wings/lift assemblies still need visual refinement. HeavyHauler remains too close to a flat trailer with three boxes, and LongRangeObserver still needs a stronger silhouette. Passing connectivity/dimension tests alone cannot approve these models.

## Verification

Run19 is limited to the same three prototype models. Accept geometry only if:
- 3/3 reports have zero errors/warnings,
- overall dimensions are within 0.04 m,
- ground contact passes,
- no floating parts remain.

Then inspect Clay and Shaded RTS views. No full Q4 generation, GLB integration or APK is authorized by this prototype pass.

## Run19 result and HeavyHauler correction

The completed Run19 job results were:
- CargoSkimmer: 0 errors, 0 warnings; passed.
- LongRangeObserver: 0 errors, 0 warnings; passed.
- HeavyHauler: all connectivity errors and the width overrun were fixed, leaving one dimensional error only: Z = 4.36 m versus 4.30 m expected.

Root cause: the cargo-cell height had been set to `usable + 0.06`, while its lower face remained at 1.20 m. This raised the upper face by 0.06 m instead of seating the cargo cell onto the loading deck.

Correction in the next revision:
- Restore cargo-cell height to `usable`.
- Move the cell base from Z 1.20 m to Z 1.12 m; the loading deck top is Z 1.13 m, creating 0.01 m of deliberate overlap while keeping the cargo-cell top below the approved height envelope.
- Add a regression assertion that guards both the base position and the original height envelope.

Re-run only counts as a pass when HeavyHauler reports zero geometry errors/warnings and exactly matches its expected 11.0 × 5.0 × 4.3 m envelope within the configured tolerance. The other two prototypes retain their Run19 green geometry status but still require visual approval.

## Run20 result and contact-corrected revision

Run20 completed with two prototypes passing:
- CargoSkimmer: 0 errors, 0 warnings.
- LongRangeObserver: 0 errors, 0 warnings.
- HeavyHauler: 1 dimensional error, actual Z = 4.22 m versus 4.30 m expected.

The latest 4.22 m result was caused by lowering the cargo-cell base to 1.12 m. Inspection of the actual construction code shows the bearing deck was centred at 1.04 m with 0.28 m thickness, so its top was 1.18 m, while the cargo cells began at 1.20 m. The revised fix preserves the cargo-cell base at 1.20 m and raises the bearing deck centre to 1.06 m, bringing its top to 1.20 m. Cargo cell depth remains `usable`, preserving the 4.30 m envelope while creating direct contact with the supporting deck.

Regression checks now assert both the cargo-cell base and the bearing-deck position. This is a geometry fix based on the actual mesh dimensions, not a widened acceptance tolerance.
