# FRONTLINE Android 3D Asset Preview

This is a small, standalone Android viewer for the original FRONTLINE visual assets.

- Includes 10 building models and 9 environment models in GLB format.
- Uses Three.js inside an Android WebView with all models and scripts bundled offline.
- Supports touch rotation, zoom, model selection, category filters, and Arabic UI.
- Does not use Unreal Engine, does not contain gameplay, and does not replace the main Unreal project.

The GitHub Actions workflow downloads the original asset artifact from run 52232233320 and builds an installable debug APK.

Run the workflow named FRONTLINE Android 3D Asset Preview APK manually from the main branch after personally reviewing the Android SDK license terms (with a guardian where required) and confirming the APK scope.
