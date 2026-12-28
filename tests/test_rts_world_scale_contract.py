from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class RTSWorldScaleContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.camera_h = (SOURCE / "FrontlineRTSCameraPawn.h").read_text(encoding="utf-8")
        cls.camera_cpp = (SOURCE / "FrontlineRTSCameraPawn.cpp").read_text(encoding="utf-8")
        cls.fog_h = (SOURCE / "FrontlineFogSubsystem.h").read_text(encoding="utf-8")
        cls.fog_cpp = (SOURCE / "FrontlineFogSubsystem.cpp").read_text(encoding="utf-8")
        cls.nav_h = (SOURCE / "FrontlineNavigationSubsystem.h").read_text(encoding="utf-8")
        cls.controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")
        cls.hud = (SOURCE / "FrontlineHUD.cpp").read_text(encoding="utf-8")
        cls.game_mode = (SOURCE / "FrontlineGameMode.cpp").read_text(encoding="utf-8")
        cls.save_h = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        cls.save_cpp = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")

    def test_world_bounds_and_cells_cover_all_original_remote_outposts(self):
        self.assertIn("MapHalfExtent = 55000.0f", self.camera_h)
        self.assertIn("GridWidth = 110", self.fog_h)
        self.assertIn("GridCellSize = 1000.0f", self.fog_h)
        self.assertIn("MapHalfExtent = 55000.0f", self.fog_h)
        self.assertIn("GridWidth = 110", self.nav_h)
        self.assertIn("CellSize = 1000.0f", self.nav_h)
        self.assertIn("MapHalfExtent = 55000.0f", self.nav_h)
        self.assertIn("float MapHalfExtent = 53000.0f", (SOURCE / "FrontlineBuildSubsystem.h").read_text(encoding="utf-8"))
        self.assertIn("FVector(1100.0f, 1100.0f, 1.0f)", self.game_mode)
        self.assertIn("GodotToUnrealScale = 244.0f", self.game_mode)
        self.assertIn("FVector(12.0f, -205.0f, -55.0f)", self.game_mode)
        self.assertIn("FVector(-202.0f, -145.0f, -55.0f)", self.game_mode)
        self.assertIn("FVector(202.0f, 142.0f, -55.0f)", self.game_mode)
        self.assertIn("MapWorldPoint(DepositCoordinate)", self.game_mode)
        self.assertIn("MapWorldPoint(RelayCoordinates[2])", self.game_mode)

    def test_camera_is_oblique_and_exposes_ground_footprint(self):
        self.assertIn("FRotator(-55.0f, 0.0f, 0.0f)", self.camera_cpp)
        self.assertIn("FVector(-5600.0f, 0.0f, 8000.0f)", self.camera_cpp)
        self.assertIn("OrthoWidth = 14500.0f", self.camera_cpp)
        self.assertIn("GetGroundViewHalfExtents", self.camera_h)
        self.assertIn("GetGroundViewHalfExtents", self.camera_cpp)
        self.assertIn("GetRightVector()", self.camera_cpp)
        self.assertIn("GetUpVector()", self.camera_cpp)

    def test_camera_bounds_use_actual_android_viewport_aspect_ratio(self):
        clamp_start = self.camera_cpp.index("void AFrontlineRTSCameraPawn::ClampCameraToMap")
        clamp = self.camera_cpp[clamp_start:]
        self.assertIn("GetFirstPlayerController()", clamp)
        self.assertIn("GetViewportSize(ViewportWidth, ViewportHeight)", clamp)
        self.assertIn("static_cast<float>(ViewportWidth) / static_cast<float>(ViewportHeight)", clamp)
        self.assertIn("GetGroundViewHalfExtents(ViewportAspectRatio)", clamp)
        self.assertNotIn("GetGroundViewHalfExtents(16.0f / 9.0f)", clamp)

    def test_panning_uses_camera_screen_axes(self):
        self.assertGreaterEqual(self.camera_cpp.count("ScreenRight"), 4)
        self.assertGreaterEqual(self.camera_cpp.count("ScreenUp"), 4)
        self.assertIn("-ScreenRight * ScreenDelta.X + ScreenUp * ScreenDelta.Y", self.camera_cpp)

    def test_minimap_and_fog_overlay_use_oblique_ground_footprint(self):
        self.assertIn("Fog->GetMapHalfExtent()", self.controller)
        self.assertIn("Fog->GetMapHalfExtent()", self.hud)
        self.assertIn("GetGroundViewHalfExtents", self.hud)
        self.assertNotIn("constexpr float MapHalfExtent = 28000.0f", self.controller)
        self.assertNotIn("const float MapHalfExtent = 28000.0f", self.hud)

    def test_save_v13_preserves_v12_routes_and_resamples_discovery_grid(self):
        self.assertIn("CurrentSaveVersion = 16", self.save_h)
        self.assertIn("SaveData->SaveVersion >= 13", self.save_cpp)
        self.assertIn("int32 FogGridWidth = 56", self.save_h)
        self.assertIn("Fog->GetGridWidth()", self.save_cpp)
        self.assertIn("SaveVersion >= 11 ? SaveData->FogGridWidth : 56", self.save_cpp)
        self.assertIn("SavedGridWidth", self.fog_cpp)
        self.assertIn("SavedGridWidth == GridWidth", self.fog_cpp)
        self.assertIn("SourceX", self.fog_cpp)
        self.assertIn("SourceY", self.fog_cpp)
        self.assertIn("QueuedMoveWaypoints", self.save_h)
        self.assertIn("Record.QueuedMoveWaypoints", self.save_cpp)
        self.assertIn("RestoreQueuedMoveWaypoints", self.save_cpp)
        self.assertIn("SaveData->SaveVersion >= 12", self.save_cpp)


if __name__ == "__main__":
    unittest.main()
