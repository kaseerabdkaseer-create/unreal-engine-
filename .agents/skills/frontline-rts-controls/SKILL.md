---
name: frontline-rts-controls
description: "Design, implement and test the classic RTS command loop in FRONTLINE: select units, box-select squads, issue movement and attack orders, and preserve Android touch parity."
---

# FRONTLINE RTS Controls

## Player intent
- Left click selects one friendly unit.
- Left drag creates a visible blue selection marquee and selects every friendly unit inside it.
- Shift-click and Shift-drag add or toggle friendly units without discarding the current selection.
- Double-click selects all friendly units of the same type.
- Right click on open ground sends the selected group to that destination.
- Right click on a visible rival unit or structure uses the relevant in-game attack order.
- Right click on a damaged friendly structure with Engineers selected sends a repair order.
- Right drag pans the camera; mouse wheel zooms.
- Ctrl+1–4 stores control groups; 1–4 recalls them.

## Order contract
A command must update each unit's authoritative order state, clear conflicting targets, set a valid destination and produce visible feedback. Keep MOVE, ATTACK, ATTACK-MOVE, HOLD/GUARD, REPAIR, CAPTURE, RALLY and STOP distinct. Apply formation offsets relative to the direction of travel rather than fixed world axes.

A mixed army is one selection group: ground and air units of different roles can be box-selected together, stored in the same control group and sent to one destination. The controller dispatches the same player intent to every selected operational unit; each unit's movement domain owns its route implementation. LINE/COLUMN/WEDGE slots rotate with the travel vector and use real selected footprints for spacing. This is a destination layout, not a guarantee of collision-free navigation; each domain must still report blocked or unreachable orders clearly.

## Input arbitration
- UI controls receive their own clicks; battlefield input must not steal them.
- Distinguish a right-click command from a right-drag camera gesture with a movement threshold.
- Keep Android tap-to-select and tap-to-command separate: tapping a friendly unit selects it; tapping a point after selection issues the move order; tapping an opponent can issue the existing game attack order.
- Preserve one-finger camera pan and two-finger pinch/pan.
- Avoid treating drag selection as a click after release.

## Feedback
Use a blue translucent box while selecting, blue unit selection rings, temporary order markers and concise status feedback. Never depend on color alone for ownership.

## Verification
Test click, drag, Shift-click, Shift-drag, double-click, right-click ground, right-click units, right-click buildings, right-drag pan, wheel zoom, mobile tap, mobile pan and pinch. Test mixed-role/mixed-domain group selection, mixed group control-group recall, all three formations at four travel directions, and a destination that is blocked for only one member. Test waypoint mode on Android and Shift+right-click on desktop; append up to eight points, replace the route with a normal Move, cancel it with Stop/Hold/Attack/Repair, and save/load while the route is in progress. Test with UI panels open and with empty selection. A headless test cannot prove that the gestures feel correct on a physical phone.

The current route preview shows the active A* path points for the selected ground unit, or its direct air leg, followed by queued future destination intents. It previews the first selected moving unit only; individual formation-offset paths for every squad member are not yet shown. See `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` and `tests/test_rts_waypoint_contract.py`.

See `tests/test_rts_group_control_contract.py`, `tests/test_rts_waypoint_contract.py` and `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`. The Android ROUTE toggle and desktop Shift+right-click must both append to the same per-unit queue.


## Mixed army commands and travel-relative formations

A mixed army is one selection group: ground and air units of different roles can be box-selected together, stored in the same control group and sent to one destination. The controller dispatches the same player intent to every selected operational unit; each unit's movement domain owns its route implementation. LINE/COLUMN/WEDGE slots rotate with the travel vector and use real selected footprints for spacing. This is a destination layout, not a guarantee of collision-free navigation; each domain must still report blocked or unreachable orders clearly.
