from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class FrontlineTheatreLayoutContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game_mode = (SOURCE / "FrontlineGameMode.cpp").read_text(encoding="utf-8")
        cls.game_mode_h = (SOURCE / "FrontlineGameMode.h").read_text(encoding="utf-8")
        cls.widget = (SOURCE / "FrontlineOperationWidget.cpp").read_text(encoding="utf-8")
        cls.save = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")
        cls.navigation = (SOURCE / "FrontlineNavigationSubsystem.cpp").read_text(encoding="utf-8")
        cls.environment_kit = (ROOT / "docs" / "FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md").read_text(encoding="utf-8")
        cls.generator = (ROOT / "tools" / "blender" / "generate_frontline_assets.py").read_text(encoding="utf-8")

    def test_nav_blockers_use_transformed_static_mesh_footprints(self):
        self.assertIn('#include "Engine/StaticMeshActor.h"', self.navigation)
        self.assertIn('#include "Components/StaticMeshComponent.h"', self.navigation)
        self.assertIn('ActorHasTag(FName(TEXT("FRONTLINE_NavBlocker")))', self.navigation)
        self.assertIn("GetComponentsBoundingBox(true, true)", self.navigation)
        self.assertIn("MeshComponent->GetComponentTransform()", self.navigation)
        self.assertIn("InverseTransformPosition", self.navigation)
        self.assertIn("LocalBounds.Min.X", self.navigation)
        self.assertIn("LocalBounds.Max.Y", self.navigation)
        self.assertIn("OutBlocked.Add(ToIndex(X, Y))", self.navigation)

    def test_current_blockout_has_two_ridge_profiles_and_cinder_water_crossing(self):
        self.assertIn("if (bCinderBasin)", self.game_mode)
        self.assertEqual(self.game_mode.count("SpawnRidgeSegment(FVector("), 6)
        for token in (
            "FVector(-10500.0f, 10500.0f, 260.0f)",
            "FVector(10500.0f, -9000.0f, 300.0f)",
            "FVector(-11500.0f, 12500.0f, 220.0f)",
            "FVector(9500.0f, -11500.0f, 260.0f)",
            'FName(TEXT("FRONTLINE_NavBlocker"))',
            'FName(TEXT("FRONTLINE_LineOfSightBlocker"))',
        ):
            self.assertIn(token, self.game_mode)

    def test_six_selectable_theatres_use_unique_deployment_transforms(self):
        for theatre in (
            "FrontierTestRange", "CinderBasin", "Frostline",
            "Redstone", "Greenbelt", "HarborDistrict"
        ):
            self.assertIn(theatre, self.game_mode_h)
            self.assertIn(f"EFrontlineTheatreId::{theatre}", self.widget)
        self.assertIn("ScaledPoint.RotateAngleAxis(TheatreYaw, FVector::UpVector)", self.game_mode)
        self.assertIn("ScaledOffset.RotateAngleAxis(TheatreYaw, FVector::UpVector)", self.game_mode)
        self.assertIn("LocalYaw + TheatreYaw", self.game_mode)
        self.assertIn("TheatreScroll->SetOrientation(EOrientation::Orient_Horizontal)", self.widget)
        self.assertIn("TEXT(\"FROSTLINE\")", self.widget)
        self.assertIn("TEXT(\"REDSTONE\")", self.widget)
        self.assertIn("TEXT(\"GREENBELT\")", self.widget)
        self.assertIn("TEXT(\"HARBOR DISTRICT\")", self.widget)
        self.assertIn("static_cast<uint8>(EFrontlineTheatreId::HarborDistrict)", self.save)
        for token in ("PlayerStart = FVector(-76.0f, -68.0f", "PlayerStart = FVector(-70.0f, -80.0f", "PlayerStart = FVector(-86.0f, -6.0f", "PlayerStart = FVector(-90.0f, 0.0f"):
            self.assertIn(token, self.game_mode)
        self.assertIn("GodotToUnrealScale = 244.0f", self.game_mode)
        self.assertIn("for (const FVector& DepositCoordinate : DepositCoordinates)", self.game_mode)
        self.assertIn("Deposits.Num() > 0", self.game_mode)
        self.assertIn("SpawnResourceDeposit(DepositTransform, nullptr, 1400)", self.game_mode)
        self.assertIn("SpawnRelay(TEXT(\"Relay_03\"), MapWorldPoint(RelayCoordinates[2]))", self.game_mode)

    def test_rotated_cinder_layout_rotates_obstacle_and_art_yaw(self):
        self.assertIn("MapYaw(LocalYaw)", self.game_mode)
        self.assertIn("MapPoint(LocalLocation)", self.game_mode)
        self.assertIn("MapYaw(-45.0f)", self.game_mode)
        self.assertIn("MapPoint(FVector(3500.0f, 3500.0f, -54.0f))", self.game_mode)

    def test_optional_environment_assets_match_importer_names_and_collision_roles(self):
        for token in (
            "SM_RoadStraight.SM_RoadStraight",
            "SM_RockyCover.SM_RockyCover",
            "SM_IndustrialBarrier.SM_IndustrialBarrier",
        ):
            self.assertIn(token, self.game_mode)
        self.assertEqual(self.game_mode.count("SpawnEnvironmentAsset(RoadAssetPath"), 7)
        self.assertEqual(self.game_mode.count("SpawnEnvironmentAsset(RockAssetPath"), 2)
        self.assertEqual(self.game_mode.count("SpawnEnvironmentAsset(BarrierAssetPath"), 2)
        self.assertIn('bBlocksNavigation ? TEXT("BlockAll") : TEXT("NoCollision")', self.game_mode)

    def test_cinder_basin_water_cut_is_blocked_except_at_bridge_span(self):
        self.assertIn('FName(TEXT("FRONTLINE_WaterBlocker"))', self.game_mode)
        self.assertIn('FName(TEXT("FRONTLINE_NavPassable"))', self.game_mode)
        self.assertIn("FVector(120.0f, 20.0f, 1.0f)", self.game_mode)
        self.assertIn("SM_BridgeSpan.SM_BridgeSpan", self.game_mode)
        self.assertIn("SM_WaterSurface.SM_WaterSurface", self.game_mode)
        self.assertIn('WaterSurface->GetName() == TEXT("Plane")', self.game_mode)
        self.assertIn("WaterSurface_water_body", self.generator)
        self.assertIn("FVector(3500.0f, 3500.0f, -548.0f), -45.0f, false, true", self.game_mode)
        self.assertIn("WaterCutCells.Remove(PassableIndex)", self.navigation)
        self.assertIn("if (WaterCutCells.Remove(PassableIndex) > 0)", self.navigation)
        self.assertIn("OutBlocked.Remove(PassableIndex)", self.navigation)
        self.assertIn("FRONTLINE_NavPassable", self.navigation)
        self.assertIn("FRONTLINE_WaterBlocker", self.navigation)

    def test_environment_kit_does_not_claim_unimplemented_bridge_navigation(self):
        self.assertIn("BridgeSpan", self.environment_kit)
        self.assertIn("grid-cell crossing rule", self.environment_kit)
        self.assertIn("not a general navigation link", self.environment_kit)
        self.assertIn("collision", self.environment_kit.lower())
        self.assertIn("cover bonuses", self.environment_kit.lower())


if __name__ == "__main__":
    unittest.main()
