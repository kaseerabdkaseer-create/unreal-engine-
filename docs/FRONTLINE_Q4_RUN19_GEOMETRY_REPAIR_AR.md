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
- Extended cargo cells 0.06 m down into the bearing deck to create real contact.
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
