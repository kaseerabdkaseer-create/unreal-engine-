# FRONTLINE Android 3D Asset Preview — 88 Models

This is the existing standalone Android 3D model viewer, extended from the Q3 64-model catalog and the Q4 24-unit phone pack.

## Catalog
- 47 buildings (46 canonical + 1 legacy comparison model).
- 8 existing vehicles.
- 9 environment assets.
- 24 Q4 fictional army-unit models: 8 Industrial, 8 Rapid and 8 Signal.
- Total: 88 unique GLB models and 88 PNG previews.

Q4 entries are visual-only fictional game units. This preview does not implement gameplay, weapon behavior or simulation. Any decorative sci-fi elements already part of a supplied unit model remain part of that model; there is no separate functional weapon catalog.

## Viewer
- Uses the existing Three.js viewer inside an Android WebView.
- All catalog files and the JavaScript bundle are stored offline in the APK.
- Arabic catalog labels, search, category filters, touch rotation, two-finger zoom, pan and camera reset.
- Loads only the selected GLB into the 3D scene, rather than holding all 88 meshes in memory.
- Uses embedded GLB materials where provided. The Q4 source manifest reports zero embedded texture images for its 24 GLBs; that difference is disclosed in item metadata.
- This is a standalone preview APK, not the Unreal Engine game and not approval for in-game integration.

## APK build
The workflow downloads the validated 64-model Q3 phone package from run 52803826562 and the Q4 phone pack from run 53030407304, combines and validates all 88 entries, then builds a debug APK.

Run FRONTLINE Android 3D Asset Preview APK — 88 Models manually from branch feature/android-preview-88-assets. Before starting the Android build, the user or a guardian where legally required must personally review and accept the Android SDK license terms and confirm the preview-only scope.

Package ID: com.frontline.visualpreview  
Version: 1.4.0-88

A successful source validation is not the same as a successful APK build, install or device test.