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


class RTSGameplayStartContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game_mode = (SOURCE / "FrontlineGameMode.cpp").read_text(encoding="utf-8")
        cls.game_mode_header = (SOURCE / "FrontlineGameMode.h").read_text(encoding="utf-8")
        cls.rival_economy = (SOURCE / "FrontlineRivalEconomySubsystem.cpp").read_text(encoding="utf-8")
        cls.economy_simulation = (SOURCE / "FrontlineEconomySimulationSubsystem.cpp").read_text(encoding="utf-8")

    def test_both_economies_pause_until_the_operation_is_confirmed(self):
        friendly_tick = function_body(
            self.economy_simulation,
            "void UFrontlineEconomySimulationSubsystem::Tick",
        )
        rival_tick = function_body(
            self.rival_economy,
            "void UFrontlineRivalEconomySubsystem::Tick",
        )
        for tick, first_timer in (
            (friendly_tick, "AccumulatedTime +="),
            (rival_tick, "TickAccumulator +="),
        ):
            self.assertIn("Cast<AFrontlineGameMode>", tick)
            self.assertIn("GameMode && !GameMode->IsOperationStarted()", tick)
            self.assertLess(tick.index("GameMode &&"), tick.index(first_timer))

    def test_normal_operation_uses_the_compact_gameplay_opening_by_default(self):
        self.assertIn("bool bSpawnDevelopmentBlockout = false", self.game_mode_header)
        start = function_body(self.game_mode, "bool AFrontlineGameMode::StartSelectedOperation")
        self.assertIn("SpawnOperationWorld();", start)
        self.assertNotIn("if (bSpawnDevelopmentBlockout)", start)

    def test_shared_world_keeps_both_command_hubs_deposits_and_relays(self):
        world = function_body(self.game_mode, "void AFrontlineGameMode::SpawnOperationWorld")
        for token in (
            "AFrontlineBuilding* FriendlyHub = SpawnBuilding",
            "AFrontlineBuilding* RivalHub = SpawnBuilding",
            "TArray<AFrontlineResourceDeposit*> Deposits",
            'SpawnRelay(TEXT("Relay_01")',
            'SpawnRelay(TEXT("Relay_02")',
            'SpawnRelay(TEXT("Relay_03")',
        ):
            self.assertIn(token, world)

    def test_only_development_mode_prebuilds_full_facility_rosters(self):
        world = function_body(self.game_mode, "void AFrontlineGameMode::SpawnOperationWorld")
        dev_start = world.index("if (bSpawnDevelopmentBlockout)")
        dev_end = world.index("TArray<AFrontlineResourceDeposit*> Deposits", dev_start)
        dev_facilities = world[dev_start:dev_end]
        for token in (
            "EFrontlineBuildingType::Workshop",
            "EFrontlineBuildingType::Generator",
            "EFrontlineBuildingType::Warehouse",
            "EFrontlineBuildingType::Bastion",
            "EFrontlineBuildingType::Extractor",
            "EFrontlineBuildingType::Hangar",
        ):
            self.assertIn(token, dev_facilities)

    def test_compact_opening_starts_with_engineer_and_active_supply_runs(self):
        world = function_body(self.game_mode, "void AFrontlineGameMode::SpawnOperationWorld")
        compact_start = world.index("if (!bSpawnDevelopmentBlockout)")
        compact_end = world.index("Development QA mode", compact_start)
        compact = world[compact_start:compact_end]
        self.assertIn("EFrontlineUnitRole::Engineer", compact)
        self.assertIn("EFrontlineUnitRole::Surveyor", compact)
        self.assertIn("FriendlySurveyorBase", compact)
        self.assertIn("RivalSurveyorBase", compact)
        self.assertIn("BeginSupplyRun(Deposits[0])", compact)
        self.assertIn("BeginSupplyRun(Deposits[1])", compact)
        self.assertIn("return;", compact)
        self.assertNotIn("EFrontlineUnitRole::Sentinel", compact)
        self.assertNotIn("EFrontlineUnitRole::Aegis", compact)

    def test_rival_expands_from_a_command_hub_before_requiring_a_workshop(self):
        expand = function_body(self.rival_economy, "void UFrontlineRivalEconomySubsystem::TryExpandRivalBase")
        choose = function_body(self.rival_economy, "EFrontlineBuildingType UFrontlineRivalEconomySubsystem::ChooseNextFacility")
        self.assertIn("FindRivalCommandHub()", expand)
        self.assertIn("TryConstructFacility(Next, CommandHub->GetActorLocation())", expand)
        self.assertLess(choose.index("if (Generators < 1)"), choose.index("if (Extractors < 1)"))
        self.assertLess(choose.index("if (Extractors < 1)"), choose.index("if (Workshops < 1)"))


if __name__ == "__main__":
    unittest.main()
