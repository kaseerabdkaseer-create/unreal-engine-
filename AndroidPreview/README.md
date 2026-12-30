# FRONTLINE Android 3D Asset Preview

This is the existing standalone Android asset viewer, updated to package the latest phone preview kit.

- Includes 46 canonical buildings, 1 legacy building (Bastion), 8 vehicles/units and 9 environment assets (64 total).
- Uses Three.js inside an Android WebView; the models, previews and JavaScript bundle are stored offline in the APK.
- Supports selecting models, Arabic search and category filters, touch rotation, two-finger zoom, pan and camera reset.
- Loads only the selected GLB model into the 3D scene; it does not load all 64 model meshes into memory at once.
- Uses the embedded materials and PBR textures shipped in the GLB files. This is an asset inspection viewer, not approval of final in-game material colours or lighting.
- Does not use Unreal Engine, does not contain gameplay, and does not replace the main Unreal project.

The APK workflow downloads the validated `frontline-phone-asset-preview-kit` artifact (default source run `52776039363`) and builds the same installable Android app under package ID `com.frontline.visualpreview`.

Run the workflow named **FRONTLINE Android 3D Asset Preview APK** manually from the `feature/android-preview-64-assets` branch after personally reviewing the Android SDK license terms (with a guardian where required) and confirming the preview-only scope.
