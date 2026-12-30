---
name: unreal-enhanced-input
description: "Unreal Engine 5.9 Enhanced Input for FRONTLINE keyboard/mouse/gamepad actions, mapping contexts, focus and remapping. Preserve the existing custom Android touch gesture path."
license: "Adapted guidance; upstream source Apache-2.0"
metadata:
  project: FRONTLINE
  engine: Unreal Engine 5.9
  upstream: "https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/main/skills/unreal/unreal-enhanced-input"
  upstream_commit: "87a50afff22be42be0deb8f60c85fac1189794e"
  upstream_skill_blob: "9d236a2ce543f8d36d8114fc0bf6cc77dbc0e810"
---

# FRONTLINE — Unreal Enhanced Input

This skill guides a controlled move toward UE5 Enhanced Input. It is specifically adapted for an RTS PlayerController and Android touch input; it is not a blank-slate Character movement recipe.

## Verified project baseline (30 December 2026)
- `Unreal/Source/FRONTLINE/FRONTLINE.Build.cs` already lists the `EnhancedInput` module dependency.
- `AFrontlinePlayerController::SetupInputComponent()` currently binds the `FR_Select`, `FR_Context`, `FR_Cancel`, `FR_CenterBase`, `FR_Stop` and `FR_Hold` actions through the legacy `InputComponent->BindAction` API; it also binds keyboard keys and the `FR_CameraHorizontal`, `FR_CameraVertical` and `FR_CameraZoom` axes.
- `Unreal/Config/DefaultInput.ini` currently defines those legacy axis/action mappings.
- `AFrontlinePlayerController::InputTouch()` owns custom touch-contact tracking, tap handling, drag selection, multi-touch pinch/zoom and build placement.
- The inspected `.uproject` does not explicitly list an Enhanced Input plugin entry. Verify the plugin state in the actual UE 5.9 installation/Editor rather than inferring it from the descriptor.

## Main rule: migrate without breaking the RTS touch model
Enhanced Input should make input intent and mapping contexts clearer. It must not erase the existing touch gesture state machine or introduce duplicate orders.

Keep the current direct touch handling as the reference behaviour until each equivalent path has a tested replacement. Treat single tap, drag selection, two-finger camera movement/zoom, build placement, UI focus and cancellation as separate cases.

## Workflow
1. Inspect `FrontlinePlayerController.cpp/.h`, `DefaultInput.ini`, the camera pawn and all current input bindings. Record the existing behaviour before editing.
2. Define one `UInputAction` for each distinct player intent, with an explicit value type and trigger semantics. Candidate intents include selection, context command, cancel, camera pan, camera zoom, base centering, stop and hold.
3. Create mapping contexts by mode/device only when the project needs them. Keep gameplay, menu and any optional gamepad mappings from consuming each other's controls unexpectedly.
4. Add/remove contexts through the local-player Enhanced Input subsystem at a lifecycle point where the local PlayerController and owning player are valid. Define what happens when possession, pause, menu focus or a match restart changes.
5. Bind actions through `UEnhancedInputComponent` and use the trigger event that matches the intent. Do not use a repeating trigger for an action that should happen once per press.
6. Keep keyboard/mouse mappings, Android touch gestures and UI navigation in a documented input matrix. Do not route the same physical gesture through two active code paths.
7. Add user remapping only after the settings/save contract is defined. Persist player-specific overrides; do not mutate the shared default mapping asset at runtime.
8. Remove legacy bindings only after the replacement passes the same regression matrix and the actual Android touch path remains intact.

## FRONTLINE acceptance matrix
- Mouse: select, additive selection, drag box, context action, cancel and camera movement.
- Keyboard: every existing shortcut retains its intended command and does not fire twice.
- Touch: tap selection, tap context, drag selection, one-finger camera gesture where supported, two-finger pinch/zoom and build placement.
- UI: opening/closing command panels does not leave the controller stuck in a UI-only mode or suppress the next gameplay input.
- Lifecycle: new match, pause/resume, controller restart and returning from menus restore the intended mappings exactly once.
- Android: run the matrix on a physical device; Editor/desktop tests do not prove touch behaviour.
- Build: compile the actual UE 5.9 FRONTLINE target after module or input changes.

## Debugging notes
- Check which mapping contexts are active and their priorities before adding another context.
- Check PlayerController focus and input mode whenever input disappears after a menu.
- Check action Value Type against the value read in C++.
- Check Started/Triggered/Completed behaviour to prevent repeated or missing commands.
- Log the input path temporarily during tests, then remove or gate noisy logs before release.

## Related project skills
- `frontline-rts-controls` owns the RTS command semantics and selection rules.
- `frontline-mobile-ui-ux` owns touch targets, safe areas and panel focus.
- `frontline-localization` owns Arabic RTL/English LTR behaviour.
- `frontline-game-quality` owns compile and Android verification.

## Upstream attribution
Adapted from `unreal-enhanced-input` in gamedev-skills/awesome-gamedev-agent-skills. Upstream repo commit: `87a50afff22be42be0deb8f60c85fac1189794e`; upstream skill blob: `9d236a2ce543f8d36d8114fc0bf6cc77dbc0e810`. The upstream repository is Apache-2.0; see `.agents/skills/THIRD_PARTY_LICENSES/awesome-gamedev-agent-skills-Apache-2.0.txt`.
