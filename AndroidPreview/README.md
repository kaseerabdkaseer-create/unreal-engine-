# FRONTLINE Android Q4 Army Preview

This is the existing Q3 standalone Android 3D viewer, reused for the Q4 army-unit package.

- Includes exactly 24 Q4 doctrine units: 8 Industrial, 8 Rapid and 8 Signal.
- Uses the same Three.js viewer inside the Android WebView; GLB models, PNG review sheets and catalog are stored offline in the APK.
- Supports Arabic names, faction filters, search, touch rotation, two-finger zoom, pan and camera reset.
- Loads only the selected GLB model into the 3D scene.
- Keeps the three army visual identities distinct while using original fictional game-art models.
- This is a visual inspection app, not the FRONTLINE Unreal game and not approval of in-game gameplay or balance.

The Android application ID remains `com.frontline.visualpreview`, and the Q4 version is `1.3.0-q4`. The app uses the same Q3 Android viewer implementation and changes the asset catalog and Q4 gallery labels only.

The APK must be built from the validated `FRONTLINE-Q4-24-Phone-Pack` artifact. The Android SDK license terms must be reviewed and accepted personally by the user or a guardian where legally required before invoking the Android build workflow.

Q4 packaging trigger: reuse the Q3 GLB touch viewer with the validated 24-unit Q4 catalog; this remains a model-preview APK, not the Unreal game APK.

Validated Q4 source inputs (2026-12-31):
- Three-army source QA run: `53026990719` (success; Industrial, Rapid and Signal jobs all passed).
- GLB phone-pack run: `53030407304` (success; exactly 24 GLB models, 24 PNG previews and a 24-unit manifest; 8 units per army).
- Phone-pack SHA-256: `3dbe636ddb031ee7a66f267304288416196d3dc6dd2e0d3e3e1f53539da87a67`.
