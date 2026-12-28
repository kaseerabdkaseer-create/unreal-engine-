from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


def function_body(source: str, signature: str) -> str:
    start = source.find(signature)
    if start < 0:
        raise AssertionError(f"Missing function: {signature}")
    opening = source.find("{", start)
    if opening < 0:
        raise AssertionError(f"Missing function body: {signature}")
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index]
    raise AssertionError(f"Unclosed function: {signature}")


class RTSPreferencesContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header = (SOURCE / "FrontlinePreferencesSubsystem.h").read_text(encoding="utf-8")
        cls.source = (SOURCE / "FrontlinePreferencesSubsystem.cpp").read_text(encoding="utf-8")
        cls.camera = (SOURCE / "FrontlineRTSCameraPawn.cpp").read_text(encoding="utf-8")
        cls.widget_h = (SOURCE / "FrontlineOperationWidget.h").read_text(encoding="utf-8")
        cls.widget = (SOURCE / "FrontlineOperationWidget.cpp").read_text(encoding="utf-8")

    def test_preferences_are_persisted_and_values_are_bounded(self):
        self.assertIn('TEXT("FRONTLINE_Preferences")', self.source)
        self.assertIn("SaveGameToSlot", self.source)
        self.assertIn("LoadGameFromSlot", self.source)
        self.assertIn("FMath::Clamp(Preferences->CameraSpeedMultiplier, 0.5f, 2.0f)", self.source)
        for quality in ('"low"', '"medium"', '"high"'):
            self.assertIn(quality, self.source)

    def test_camera_pan_drag_and_zoom_use_saved_camera_speed(self):
        self.assertGreaterEqual(self.camera.count("GetCameraSpeedMultiplier()"), 3)
        self.assertIn("PanSpeed * SpeedMultiplier * DeltaSeconds", self.camera)
        self.assertIn("DragPanUnitsPerPixel * SpeedMultiplier", self.camera)
        self.assertIn("ZoomSpeed * SpeedMultiplier", self.camera)

    def test_edge_scroll_is_desktop_only_and_respects_user_toggle(self):
        tick = function_body(self.camera, "void AFrontlineRTSCameraPawn::Tick")
        self.assertIn("#if !PLATFORM_ANDROID && !PLATFORM_IOS", tick)
        self.assertIn("IsEdgeScrollEnabled()", tick)
        self.assertIn("MoveByInput(EdgeInput, DeltaSeconds)", tick)
        self.assertNotIn("!PlayerController->GetViewportSize", tick)

    def test_options_are_operable_from_deployment_menu(self):
        for callback in ("HandleGraphicsQualityPressed", "HandleCameraSpeedPressed", "HandleEdgeScrollPressed"):
            self.assertIn(callback, self.widget_h)
            self.assertIn(callback, self.widget)
        self.assertIn("CycleGraphicsQuality()", self.widget)
        self.assertIn("CycleCameraSpeed()", self.widget)
        self.assertIn("ToggleEdgeScroll()", self.widget)
        self.assertIn("RefreshPreferenceLabels()", self.widget)


if __name__ == "__main__":
    unittest.main()
