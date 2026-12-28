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


class RTSBuilderConstructionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.building_cpp = (SOURCE / "FrontlineBuilding.cpp").read_text(encoding="utf-8")
        cls.building_h = (SOURCE / "FrontlineBuilding.h").read_text(encoding="utf-8")
        cls.build_subsystem = (SOURCE / "FrontlineBuildSubsystem.cpp").read_text(encoding="utf-8")
        cls.controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")
        cls.save_game = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        cls.save_subsystem = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")

    def test_construction_uses_baseline_rate_and_engineer_or_surveyor_boosts(self):
        tick = function_body(self.building_cpp, "void AFrontlineBuilding::Tick")
        self.assertIn("bHasEngineerConstructionSupport", tick)
        self.assertIn("Engineer->IsOperational()", tick)
        self.assertIn("Engineer->GetUnitRole() != EFrontlineUnitRole::Engineer", tick)
        self.assertIn("WorksiteDistance <= 220.0f", tick)
        self.assertIn("|| !IsOperational()", tick)
        self.assertIn("float ConstructionRate = 1.0f", tick)
        self.assertIn("ConstructionRate += 0.65f", tick)
        self.assertIn("ConstructionRate += 0.20f", tick)
        self.assertNotIn("return;", tick[tick.index("float ConstructionRate = 1.0f"):tick.index("ConstructionProgress = FMath::Clamp")])

    def test_assignment_only_accepts_a_friendly_operational_engineer(self):
        assignment = function_body(self.building_cpp, "bool AFrontlineBuilding::AssignConstructionEngineer")
        for token in ("!bFriendly", "!Engineer->IsOperational()", "!Engineer->IsFriendly()", "EFrontlineUnitRole::Engineer", "Engineer->IssueMoveOrder(ConstructionWorkLocation)"):
            self.assertIn(token, assignment)

    def test_player_placement_requires_a_builder_and_context_command_can_assign_one(self):
        place = function_body(self.build_subsystem, "AFrontlineBuilding* UFrontlineBuildSubsystem::TryPlaceBuilding")
        command = function_body(self.controller, "void AFrontlinePlayerController::HandleWorldCommandAtScreenPosition")
        self.assertIn("Building->EnableEngineerConstructionSupport()", place)
        self.assertIn("TargetBuilding->AssignConstructionEngineer(Unit)", command)
        self.assertIn("SELECT AN ENGINEER", command)

    def test_selected_engineer_is_dispatched_immediately_after_placement(self):
        place = function_body(self.controller, "bool AFrontlinePlayerController::TryPlaceBuildingAtScreenPosition")
        self.assertIn("Placed->AssignConstructionEngineer(Unit)", place)
        self.assertIn("FACILITY DEPLOYED / ENGINEER DISPATCHED", place)
        hud = (SOURCE / "FrontlineHUD.cpp").read_text(encoding="utf-8")
        self.assertIn("CONSTRUCTION / ENGINEER BOOST READY", hud)
        self.assertIn("CONSTRUCTION / ENGINEER ACTIVE", hud)

    def test_builder_worksite_and_requirement_are_saved(self):
        self.assertIn("CurrentSaveVersion = 18", self.save_game)
        self.assertIn("bool bHasEngineerConstructionSupport = false", self.save_game)
        self.assertIn("FVector ConstructionWorkLocation = FVector::ZeroVector", self.save_game)
        save = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::SaveCurrentGame")
        load = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::LoadGame")
        self.assertIn("Record.bHasEngineerConstructionSupport = Building->HasEngineerConstructionSupport()", save)
        self.assertIn("Record.ConstructionWorkLocation = Building->GetConstructionWorkLocation()", save)
        self.assertIn("Record.bHasEngineerConstructionSupport", load)
        self.assertIn("Record.ConstructionWorkLocation", load)
        restore = function_body(self.building_cpp, "void AFrontlineBuilding::RestorePersistentState")
        self.assertIn("const float InModelHeight", self.building_cpp)
        self.assertIn("AssignedConstructionEngineer.Reset()", restore)
        self.assertIn("bInHasEngineerConstructionSupport", restore)


if __name__ == "__main__":
    unittest.main()
