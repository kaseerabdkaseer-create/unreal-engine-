from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class AirDomainContractTests(unittest.TestCase):
    def test_domains_are_separate_from_roles(self):
        header = (SOURCE / "FrontlineUnit.h").read_text(encoding="utf-8")
        self.assertIn("enum class EFrontlineMovementDomain", header)
        self.assertIn("Ground UMETA", header)
        self.assertIn("Air UMETA", header)
        self.assertIn("Naval UMETA", header)
        self.assertIn("enum class EFrontlineUnitRole", header)

    def test_air_movement_does_not_use_ground_a_star(self):
        unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        air_order = unit.index("if (MovementDomain == EFrontlineMovementDomain::Air)", unit.index("void AFrontlineUnit::IssueMoveOrder"))
        ground_path = unit.index("if (UFrontlineNavigationSubsystem* Navigation", air_order)
        self.assertLess(air_order, ground_path)
        self.assertIn("TickAirMovement(DeltaSeconds)", unit)
        self.assertIn("EFrontlineAirMovementState::TakingOff", unit)
        self.assertIn("EFrontlineAirMovementState::Cruising", unit)
        self.assertIn("EFrontlineAirMovementState::Landing", unit)

    def test_wraith_is_a_vtol_model_and_air_asset(self):
        generator = (ROOT / "tools" / "blender" / "generate_frontline_assets.py").read_text(encoding="utf-8")
        self.assertIn("Wraith_vtol_nacelle", generator)
        self.assertIn("Wraith_fan_guard", generator)
        self.assertIn('"movement_domain": "air" if folder == VEHICLES and name == "Wraith"', generator)
        self.assertNotIn('make_vehicle("Wraith"', generator)

    def test_air_movement_survives_save_schema_upgrade(self):
        save_header = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        save_cpp = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")
        self.assertIn("CurrentSaveVersion = 10", save_header)
        for field in ("MovementDomain", "AirMovementState", "AirGroundLevel"):
            self.assertIn(field, save_header)
            self.assertIn(field, save_cpp)
        self.assertIn("SaveData->SaveVersion >= 10", save_cpp)


if __name__ == "__main__":
    unittest.main()
