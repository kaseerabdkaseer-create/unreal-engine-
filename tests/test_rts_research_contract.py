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


class RTSResearchContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.research_h = (SOURCE / "FrontlineResearchSubsystem.h").read_text(encoding="utf-8")
        cls.research_cpp = (SOURCE / "FrontlineResearchSubsystem.cpp").read_text(encoding="utf-8")
        cls.economy = (SOURCE / "FrontlineEconomySimulationSubsystem.cpp").read_text(encoding="utf-8")
        cls.durability = (SOURCE / "FrontlineDurabilityComponent.cpp").read_text(encoding="utf-8")
        cls.fog = (SOURCE / "FrontlineFogSubsystem.cpp").read_text(encoding="utf-8")
        cls.surveyor = (SOURCE / "FrontlineSurveyorUnit.cpp").read_text(encoding="utf-8")
        cls.save_h = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        cls.save = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")
        cls.general_h = (SOURCE / "FrontlineGeneralSubsystem.h").read_text(encoding="utf-8")
        cls.general = (SOURCE / "FrontlineGeneralSubsystem.cpp").read_text(encoding="utf-8")
        cls.general_widget_h = (SOURCE / "FrontlineGeneralWidget.h").read_text(encoding="utf-8")
        cls.general_widget = (SOURCE / "FrontlineGeneralWidget.cpp").read_text(encoding="utf-8")
        cls.career_h = (SOURCE / "FrontlineCareerSubsystem.h").read_text(encoding="utf-8")
        cls.career = (SOURCE / "FrontlineCareerSubsystem.cpp").read_text(encoding="utf-8")
        cls.operation_widget_h = (SOURCE / "FrontlineOperationWidget.h").read_text(encoding="utf-8")
        cls.operation_widget = (SOURCE / "FrontlineOperationWidget.cpp").read_text(encoding="utf-8")
        cls.unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")

    def test_player_research_has_three_two_level_tracks_and_bounded_points(self):
        for token in ("Armor", "Optics", "Logistics", "MaximumTrackLevel = 2",
                      "MaximumResearchPoints = 500.0f", "ResearchPointsPerLabSecond = 0.65f"):
            self.assertIn(token, self.research_h + self.research_cpp)
        self.assertIn("ArmorResearchLevel = FMath::Clamp(InArmorLevel, 0, MaximumTrackLevel)", self.research_cpp)
        self.assertIn("OpticsResearchLevel = FMath::Clamp(InOpticsLevel, 0, MaximumTrackLevel)", self.research_cpp)
        self.assertIn("LogisticsResearchLevel = FMath::Clamp(InLogisticsLevel, 0, MaximumTrackLevel)", self.research_cpp)

    def test_only_completed_friendly_operational_labs_generate_research(self):
        lab_check = function_body(self.research_cpp, "bool UFrontlineResearchSubsystem::HasOperationalResearchLab")
        for token in ("Building->IsFriendly()", "EFrontlineBuildingType::ResearchLab",
                      "Building->IsOperational()", "Building->IsConstructionComplete()"):
            self.assertIn(token, lab_check)
        advance = function_body(self.research_cpp, "void UFrontlineResearchSubsystem::AdvanceResearch")
        for token in ("ActiveResearchLabCount = FMath::Max(0, OperationalLabCount)",
                      "bPowerShortage = bInPowerShortage", "ActiveResearchLabCount <= 0",
                      "bPowerShortage", "MaximumResearchPoints"):
            self.assertIn(token, advance)
        simulation = function_body(self.economy, "void UFrontlineEconomySimulationSubsystem::SimulateOneSecond")
        self.assertIn("++ResearchLabCount", simulation)
        self.assertIn("Research->AdvanceResearch(SimulationIntervalSeconds, ResearchLabCount, bPowerShortage)", simulation)

    def test_research_purchase_checks_lab_power_points_and_resources_before_spending(self):
        validate = function_body(self.research_cpp, "bool UFrontlineResearchSubsystem::ValidatePurchase")
        for token in ("HasOperationalResearchLab()", "if (bPowerShortage)",
                      "ResearchPoints + KINDA_SMALL_NUMBER < Cost.ResearchPoints",
                      "GetBalance(EFrontlineResource::Alloy) < Cost.Alloy",
                      "GetBalance(EFrontlineResource::Energy) < Cost.Energy"):
            self.assertIn(token, validate)
        purchase = function_body(self.research_cpp, "bool UFrontlineResearchSubsystem::TryPurchaseUpgrade")
        self.assertIn("ValidatePurchase(Track, OutFailureReason)", purchase)
        self.assertIn("TrySpendResourceBundle(Cost.Alloy, Cost.Energy", purchase)
        self.assertLess(purchase.index("TrySpendResourceBundle"), purchase.index("ResearchPoints = FMath::Max"))
        for cost in ("FUpgradeCost{60.0f, 200, 130}", "FUpgradeCost{100.0f, 320, 220}",
                     "FUpgradeCost{55.0f, 170, 150}", "FUpgradeCost{95.0f, 260, 240}",
                     "FUpgradeCost{50.0f, 180, 100}", "FUpgradeCost{90.0f, 300, 160}"):
            self.assertIn(cost, self.research_cpp)

    def test_research_modifiers_affect_friendly_units_and_not_the_rival(self):
        armor = function_body(self.durability, "float UFrontlineDurabilityComponent::ApplyImpact")
        self.assertIn("ProtectedUnit->IsFriendly()", armor)
        self.assertIn("GetFriendlyDamageTakenMultiplier()", armor)
        fog = function_body(self.fog, "void UFrontlineFogSubsystem::RecalculateVisibility")
        self.assertIn("!bRivalTeam && Research", fog)
        self.assertIn("GetFriendlyVisionMultiplier()", fog)
        surveyor = function_body(self.surveyor, "void AFrontlineSurveyorUnit::TickGathering")
        self.assertIn("IsFriendly() && Research", surveyor)
        self.assertIn("GetFriendlySurveyorGatherMultiplier()", surveyor)
        self.assertIn("GeneralMultiplier * ResearchMultiplier", surveyor)

    def test_save_schema_v18_persists_player_research_and_legacy_saves_reset_it(self):
        self.assertIn("CurrentSaveVersion = 18", self.save_h)
        for token in ("PlayerResearchPoints", "PlayerArmorResearchLevel",
                      "PlayerOpticsResearchLevel", "PlayerLogisticsResearchLevel"):
            self.assertIn(token, self.save_h)
            self.assertIn(f"SaveData->{token}", self.save)
        save_body = function_body(self.save, "bool UFrontlineSaveSubsystem::SaveCurrentGame")
        load_body = function_body(self.save, "bool UFrontlineSaveSubsystem::LoadGame")
        self.assertIn("Research->GetResearchPoints()", save_body)
        self.assertIn("SaveData->SaveVersion >= 18 ? SaveData->PlayerResearchPoints : 0.0f", load_body)
        self.assertIn("SaveData->SaveVersion >= 18 ? SaveData->PlayerArmorResearchLevel : 0", load_body)
        self.assertIn("SaveData->SaveVersion >= 18 ? SaveData->PlayerOpticsResearchLevel : 0", load_body)
        self.assertIn("SaveData->SaveVersion >= 18 ? SaveData->PlayerLogisticsResearchLevel : 0", load_body)

    def test_general_progression_rewards_each_relay_once_and_caps_command_points(self):
        reward = function_body(self.general, "bool UFrontlineGeneralSubsystem::AwardFirstTimeRelayReward")
        self.assertIn("RewardedRelayIds.Contains(RelayId)", reward)
        self.assertIn("GeneralExperience += 100", reward)
        self.assertIn("GeneralSkillPoints = FMath::Min(GeneralSkillPoints + 1, 99)", reward)
        self.assertIn("CommandPoints = FMath::Min(CommandPointCapacity, CommandPoints + 1)", reward)
        unlock = function_body(self.general, "bool UFrontlineGeneralSubsystem::TryUnlockAbility")
        self.assertIn("switch (Ability)", unlock)
        self.assertIn("GeneralSkillPoints <= 0", unlock)
        self.assertIn("--GeneralSkillPoints", unlock)
        self.assertIn("UnlockedAbilities.Add(Ability)", unlock)

    def test_supply_convoy_spends_one_cp_only_when_full_delivery_fits(self):
        convoy = function_body(self.general, "bool UFrontlineGeneralSubsystem::TryUseSupplyConvoy")
        self.assertIn("CommandPoints <= 0", convoy)
        self.assertIn("ConvoyAlloy = 150", convoy)
        self.assertIn("ConvoyEnergy = 100", convoy)
        self.assertIn("GetAvailableStorage(EFrontlineResource::Alloy) < ConvoyAlloy", convoy)
        self.assertIn("GetAvailableStorage(EFrontlineResource::Energy) < ConvoyEnergy", convoy)
        self.assertLess(convoy.index("GetAvailableStorage"), convoy.index("--CommandPoints"))
        self.assertIn("Economy->AddResource(EFrontlineResource::Alloy, ConvoyAlloy)", convoy)
        self.assertIn("Economy->AddResource(EFrontlineResource::Energy, ConvoyEnergy)", convoy)

    def test_general_panel_exposes_promotion_convoy_abilities_and_scrollable_research(self):
        for token in ("HandlePromote", "HandleSupplyConvoy", "HandleUnlockLogistics",
                      "HandleUnlockFieldService", "HandleUnlockIndustrialPlanning",
                      "HandleArmorResearch", "HandleOpticsResearch", "HandleLogisticsResearch"):
            self.assertIn(token, self.general_widget_h)
            self.assertIn(token, self.general_widget)
        self.assertIn("UScrollBox", self.general_widget)
        self.assertIn("GetUpgradeStatus(EFrontlineResearchTrack::Armor)", self.general_widget)
        self.assertIn("GetUpgradeStatus(EFrontlineResearchTrack::Optics)", self.general_widget)
        self.assertIn("GetUpgradeStatus(EFrontlineResearchTrack::Logistics)", self.general_widget)
        self.assertIn("TryPurchaseUpgrade(EFrontlineResearchTrack::Armor", self.general_widget)
        self.assertIn("TryPurchaseUpgrade(EFrontlineResearchTrack::Optics", self.general_widget)
        self.assertIn("TryPurchaseUpgrade(EFrontlineResearchTrack::Logistics", self.general_widget)

    def test_veterancy_uses_three_rank_thresholds_and_persists_through_unit_save(self):
        rank = function_body(self.unit, "int32 AFrontlineUnit::CalculateVeterancyRank")
        self.assertIn("InExperience >= 100.0f", rank)
        self.assertIn("InExperience >= 300.0f", rank)
        self.assertIn("InExperience >= 600.0f", rank)
        self.assertIn("VeterancyRank = CalculateVeterancyRank(Experience)", self.unit)
        self.assertIn("Record.Experience = Unit->GetExperience()", self.save)
        self.assertIn("Record.VeterancyRank = Unit->GetVeterancyRank()", self.save)
        self.assertIn("Unit->RestoreVeterancy(Record.Experience, Record.VeterancyRank)", self.save)

    def test_career_deployment_view_shows_recent_match_outcomes_and_scores(self):
        self.assertIn("GetRecentMatches()", self.career_h)
        self.assertIn("CareerHistory", self.operation_widget_h)
        self.assertIn("Career->GetRecentMatches()", self.operation_widget)
        self.assertIn("VisibleMatches = FMath::Min(5, RecentMatches.Num())", self.operation_widget)
        for token in ("Record.Result", "Record.Operation", "Record.Reason",
                      "Record.DurationSeconds", "Record.FriendlyScore", "Record.RivalScore"):
            self.assertIn(token, self.operation_widget)

    def test_career_result_recording_remains_single_transition_and_latest_ten(self):
        self.assertIn("MaximumRecentMatches = 10", self.career)
        setter = (SOURCE / "FrontlineObjectiveSubsystem.cpp").read_text(encoding="utf-8")
        result_setter = function_body(setter, "void UFrontlineObjectiveSubsystem::SetOperationResult")
        self.assertIn("OperationResult != EFrontlineOperationResult::Ongoing", result_setter)
        self.assertIn("Career->RecordMatch(", result_setter)


if __name__ == "__main__":
    unittest.main()
