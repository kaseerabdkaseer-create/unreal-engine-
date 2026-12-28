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
        raise AssertionError(f"Missing body: {signature}")
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index]
    raise AssertionError(f"Unclosed body: {signature}")


class RTSDoctrineContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doctrine_h = (SOURCE / "FrontlineCommandDoctrineSubsystem.h").read_text(encoding="utf-8")
        cls.doctrine_cpp = (SOURCE / "FrontlineCommandDoctrineSubsystem.cpp").read_text(encoding="utf-8")
        cls.game_mode_h = (SOURCE / "FrontlineGameMode.h").read_text(encoding="utf-8")
        cls.game_mode = (SOURCE / "FrontlineGameMode.cpp").read_text(encoding="utf-8")
        cls.widget_h = (SOURCE / "FrontlineOperationWidget.h").read_text(encoding="utf-8")
        cls.widget = (SOURCE / "FrontlineOperationWidget.cpp").read_text(encoding="utf-8")
        cls.player_controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")
        cls.economy = (SOURCE / "FrontlineEconomySimulationSubsystem.cpp").read_text(encoding="utf-8")
        cls.build = (SOURCE / "FrontlineBuildSubsystem.cpp").read_text(encoding="utf-8")
        cls.fog = (SOURCE / "FrontlineFogSubsystem.cpp").read_text(encoding="utf-8")
        cls.save_h = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        cls.save = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")

    def test_original_three_doctrines_have_exact_passive_modifiers(self):
        for token in ("AtlasLogistics", "NorthwatchRecon", "BastionEngineering"):
            self.assertIn(token, self.doctrine_h)
        self.assertIn("return ActiveDoctrine == EFrontlineCommandDoctrine::AtlasLogistics ? 1.12f : 1.0f", self.doctrine_cpp)
        self.assertIn("return ActiveDoctrine == EFrontlineCommandDoctrine::BastionEngineering ? 0.90f : 1.0f", self.doctrine_cpp)
        self.assertIn("return ActiveDoctrine == EFrontlineCommandDoctrine::NorthwatchRecon ? 610.0f : 0.0f", self.doctrine_cpp)

    def test_doctrine_is_selectable_before_deployment_and_applied_to_game(self):
        for handler in ("HandleAtlasLogistics", "HandleNorthwatchRecon", "HandleBastionEngineering"):
            self.assertIn(handler, self.widget_h)
            self.assertIn(handler, self.widget)
        self.assertIn("SelectDoctrine(SelectedDoctrine)", self.widget)
        self.assertIn("ConfirmOperationSelection(SelectedOperation, SelectedDifficulty, SelectedTheatre, SelectedDoctrine)", self.widget)
        self.assertIn("StartingDoctrine = InDoctrine", self.game_mode)
        self.assertIn("Doctrine->SetDoctrine(StartingDoctrine)", self.game_mode)
        self.assertIn("StartSelectedOperation(Operation, Difficulty, Theatre, Doctrine)", self.player_controller)

    def test_atlas_income_modifier_applies_to_alloy_and_energy_not_upkeep(self):
        body = function_body(self.economy, "void UFrontlineEconomySimulationSubsystem::SimulateOneSecond")
        self.assertIn("LastPowerOutputPerSecond = (BaseEnergyIncomePerSecond", body)
        self.assertIn("FriendlyRelayEnergyPerSecond * static_cast<float>(FriendlyOwnedRelays)) *", body)
        self.assertIn("ResourceIncomeMultiplier;", body)
        self.assertIn("BaseAlloyIncomePerSecond * ResourceIncomeMultiplier", body)
        self.assertIn("FriendlyOwnedRelays) * ResourceIncomeMultiplier", body)
        self.assertIn("NearbyExtractorCount) * ResourceIncomeMultiplier", body)
        self.assertIn("LastPowerDemandPerSecond = BuildingEnergyUpkeep + UnitEnergyUpkeep", body)
        self.assertIn("FractionalEnergyUpkeep += BuildingEnergyUpkeep + UnitEnergyUpkeep", body)

    def test_bastion_build_discount_is_used_for_payment_spawn_refund_and_cost_record(self):
        body = function_body(self.build, "AFrontlineBuilding* UFrontlineBuildSubsystem::TryPlaceBuilding")
        self.assertIn("GetBuildingCostMultiplier()", body)
        self.assertIn("TrySpendResourceBundle(AlloyCost, EnergyCost", body)
        self.assertIn("AddResource(EFrontlineResource::Alloy, AlloyCost)", body)
        self.assertIn("AddResource(EFrontlineResource::Energy, EnergyCost)", body)
        self.assertIn("        AlloyCost,", body)
        self.assertIn("        EnergyCost,", body)

    def test_northwatch_vision_bonus_applies_only_to_friendly_sensor_units(self):
        body = function_body(self.fog, "void UFrontlineFogSubsystem::RecalculateVisibility")
        self.assertIn("!bRivalTeam && Doctrine", body)
        self.assertIn("GetFriendlyVisionBonus()", body)
        self.assertIn("1750.0f) + DoctrineVisionBonus", body)
        self.assertIn("RevealCircle(Unit->GetActorLocation(), VisionRadius, bRivalTeam", body)

    def test_selected_doctrine_is_saved_and_restored_with_match(self):
        self.assertIn("uint8 DoctrineId = 0", self.save_h)
        save_body = function_body(self.save, "bool UFrontlineSaveSubsystem::SaveCurrentGame")
        load_body = function_body(self.save, "bool UFrontlineSaveSubsystem::LoadGame")
        self.assertIn("SaveData->DoctrineId = static_cast<uint8>(GameMode->GetSelectedDoctrine())", save_body)
        self.assertIn("SavedDoctrine", load_body)
        self.assertIn("Doctrine->SetDoctrine(SavedDoctrine)", load_body)
        self.assertIn("SavedTheatre, SavedDoctrine", load_body)
        self.assertIn("GetSelectedDoctrine() != SavedDoctrine", load_body)


if __name__ == "__main__":
    unittest.main()
