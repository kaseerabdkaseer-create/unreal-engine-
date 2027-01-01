from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineObjectiveSubsystem.cpp"
HEADER = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineObjectiveSubsystem.h"
SAVE_GAME = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineSaveGame.h"
SAVE_SUBSYSTEM = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineSaveSubsystem.cpp"
HUD = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineHUD.cpp"
RELAY_SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineRelayBeacon.cpp"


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


class RTSObjectiveContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.header = HEADER.read_text(encoding="utf-8")
        cls.save_game = SAVE_GAME.read_text(encoding="utf-8")
        cls.save_subsystem = SAVE_SUBSYSTEM.read_text(encoding="utf-8")
        cls.hud = HUD.read_text(encoding="utf-8")

    def test_all_five_operation_profiles_match_the_approved_rules(self):
        rules = function_body(self.source, "void UFrontlineObjectiveSubsystem::ApplyOperationRules")
        expected = (
            "case EFrontlineOperationId::RelayBelt:",
            "RequiredHoldSeconds = 65.0f;",
            "MissionTimeLimitSeconds = 900.0f;",
            "case EFrontlineOperationId::BlackoutProtocol:",
            "RequiredHoldSeconds = 80.0f;",
            "MissionTimeLimitSeconds = 960.0f;",
            "bCentralRelayOperation = true;",
            "case EFrontlineOperationId::SupplyLine:",
            "RequiredHoldSeconds = 55.0f;",
            "MissionTimeLimitSeconds = 720.0f;",
            "case EFrontlineOperationId::FrontierHold:",
            "RequiredHoldSeconds = 90.0f;",
            "MissionTimeLimitSeconds = 1080.0f;",
            "case EFrontlineOperationId::FrontierSurvey:",
            "RequiredHoldSeconds = 180.0f;",
            "MissionTimeLimitSeconds = 2700.0f;",
            "MissionOpeningSeconds = 420.0f;",
        )
        for token in expected:
            self.assertIn(token, rules)

    def test_difficulty_scaling_is_applied_once_after_base_operation_rules(self):
        difficulty = function_body(self.source, "void UFrontlineObjectiveSubsystem::ApplyDifficultyRules")
        for token in ("MissionTimeLimitSeconds *= 1.15f", "RequiredHoldSeconds *= 0.90f",
                      "MissionTimeLimitSeconds *= 0.90f", "RequiredHoldSeconds *= 1.12f"):
            self.assertIn(token, difficulty)
        configure = function_body(self.source, "void UFrontlineObjectiveSubsystem::ConfigureOperation")
        self.assertIn("ApplyOperationRules(InOperation, true)", configure)
        self.assertIn("ApplyDifficultyRules()", configure)
        self.assertIn("MissionElapsedSeconds = 0.0f", configure)
        self.assertIn("OperationResult = EFrontlineOperationResult::Ongoing", configure)

    def test_disabled_units_do_not_score_at_timeout(self):
        score = function_body(self.source, "float UFrontlineObjectiveSubsystem::CalculateTimeoutScore")
        start = score.index("for (TActorIterator<AFrontlineUnit>")
        unit_score = score[start:]
        self.assertIn("!Unit->IsOperational()", unit_score)
        self.assertLess(unit_score.index("!Unit->IsOperational()"),
                        unit_score.index("Score += 7.0f + 4.0f * Integrity"))

    def test_disabled_and_preview_buildings_do_not_score(self):
        score = function_body(self.source, "float UFrontlineObjectiveSubsystem::CalculateTimeoutScore")
        start = score.index("for (TActorIterator<AFrontlineBuilding>")
        end = score.index("for (TActorIterator<AFrontlineUnit>")
        building_score = score[start:end]
        for token in ("!Building->IsOperational()", "Building->IsPlacementPreview()",
                      "Building->IsFriendly() != bFriendlyTeam"):
            self.assertIn(token, building_score)

    def test_building_timeout_value_scales_with_construction_and_integrity(self):
        score = function_body(self.source, "float UFrontlineObjectiveSubsystem::CalculateTimeoutScore")
        self.assertIn("GetConstructionProgress()", score)
        self.assertIn("BaseValue * Integrity * ConstructionWeight", score)

    def test_contested_relays_neither_advance_objectives_nor_score_at_timeout(self):
        refresh = function_body(self.source, "void UFrontlineObjectiveSubsystem::RefreshRelayOwnershipCounts")
        self.assertIn("if (!IsValid(Relay) || Relay->IsContested())", refresh)
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        self.assertIn("RefreshRelayOwnershipCounts(true, bCentralFriendly, bCentralRival)", tick)
        score = function_body(self.source, "float UFrontlineObjectiveSubsystem::CalculateTimeoutScore")
        relay_start = score.index("for (TActorIterator<AFrontlineRelayBeacon>")
        relay_end = score.index("for (TActorIterator<AFrontlineBuilding>")
        relay_score = score[relay_start:relay_end]
        self.assertIn("!Relay->IsContested()", relay_score)

    def test_frontier_survey_opening_time_only_counts_post_opening_seconds(self):
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        self.assertIn("PreviousMissionElapsedSeconds", tick)
        self.assertIn("MissionElapsedSeconds - FMath::Max(PreviousMissionElapsedSeconds, MissionOpeningSeconds)", tick)
        self.assertIn("FriendlyHoldSeconds + ObjectiveEligibleDelta", tick)
        self.assertIn("RivalHoldSeconds + ObjectiveEligibleDelta", tick)

    def test_live_resource_balances_are_used_for_both_sides_timeout_scores(self):
        score = function_body(self.source, "float UFrontlineObjectiveSubsystem::CalculateTimeoutScore")
        for token in ("EFrontlineResource::Credits", "EFrontlineResource::Alloy",
                      "EFrontlineResource::Energy", "GetRivalCredits()", "GetRivalAlloy()", "GetRivalEnergy()"):
            self.assertIn(token, score)
        self.assertNotIn("RivalResourcesForScore", self.header + self.source)

    def test_all_match_outcomes_and_reasons_are_explicit(self):
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        for token in ("FriendlyVictory", "RivalVictory", "Draw", "ResolveTimeout",
                      "FRIENDLY COMMAND HUB LOST", "RIVAL COMMAND HUB LOST",
                      "MUTUAL COMMAND HUB LOSS", "RELAY CONTROL SECURED", "RIVAL RELAY CONTROL"):
            self.assertIn(token, tick)
        setter = function_body(self.source, "void UFrontlineObjectiveSubsystem::SetOperationResult")
        self.assertIn("OperationResultReason = Reason", setter)
        self.assertIn("OperationResult != EFrontlineOperationResult::Ongoing", setter)

    def test_match_result_and_scores_are_frozen_and_career_uses_same_snapshot(self):
        setter = function_body(self.source, "void UFrontlineObjectiveSubsystem::SetOperationResult")
        for token in ("FinalFriendlyTimeoutScore = CalculateTimeoutScore(true)",
                      "FinalRivalTimeoutScore = CalculateTimeoutScore(false)",
                      "FinalFriendlyTimeoutScore", "FinalRivalTimeoutScore"):
            self.assertIn(token, setter)
        friendly_getter = function_body(self.source, "float UFrontlineObjectiveSubsystem::GetFriendlyTimeoutScore")
        rival_getter = function_body(self.source, "float UFrontlineObjectiveSubsystem::GetRivalTimeoutScore")
        self.assertIn("FinalFriendlyTimeoutScore", friendly_getter)
        self.assertIn("FinalRivalTimeoutScore", rival_getter)
        self.assertIn("OperationResultReason", setter)

    def test_saved_operation_state_is_restored_after_relays_and_units(self):
        load = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::LoadGame")
        relays = load.index("for (const FFrontlineSavedRelay& Record")
        units = load.index("for (const FFrontlineSavedUnit& Record")
        restore = load.index("Objectives->RestoreMissionState")
        self.assertGreater(restore, relays)
        self.assertGreater(restore, units)
        restore_state = function_body(self.source, "void UFrontlineObjectiveSubsystem::RestoreMissionState")
        self.assertIn("RefreshRelayOwnershipCounts(false, bCentralFriendly, bCentralRival)", restore_state)

    def test_final_result_snapshot_survives_save_load_and_legacy_saves(self):
        self.assertIn("CurrentSaveVersion = 19", self.save_game)
        for token in ("OperationResultReason", "FinalFriendlyTimeoutScore", "FinalRivalTimeoutScore"):
            self.assertIn(token, self.save_game)
            self.assertIn(f"SaveData->{token}", self.save_subsystem)
        self.assertIn("SaveData->SaveVersion >= 17", self.save_subsystem)
        self.assertIn("InFinalFriendlyScore", self.source + self.header)
        self.assertIn("InFinalRivalScore", self.source + self.header)

    def test_relay_capture_pauses_when_contested_and_fades_when_unattended(self):
        relay = RELAY_SOURCE.read_text(encoding="utf-8")
        capture = function_body(relay, "void AFrontlineRelayBeacon::UpdateCaptureState")
        contested_start = capture.index("if (FriendlyPresence > 0 && RivalPresence > 0)")
        contested_end = capture.index("bContested = false", contested_start)
        contested = capture[contested_start:contested_end]
        self.assertIn("bContested = true", contested)
        self.assertIn("return", contested)
        self.assertNotIn("CaptureProgressSeconds +", contested)
        self.assertIn("CaptureProgressSeconds - DeltaSeconds * 0.5f", capture)
        self.assertIn("if (CapturingTeam != PresentTeam)", capture)
        self.assertIn("CaptureProgressSeconds = 0.0f", capture)

    def test_relay_capture_ignores_disabled_units_and_preserves_owned_site_when_empty(self):
        relay = RELAY_SOURCE.read_text(encoding="utf-8")
        tick = function_body(relay, "void AFrontlineRelayBeacon::Tick")
        self.assertIn("!Unit->IsOperational()", tick)
        capture = function_body(relay, "void AFrontlineRelayBeacon::UpdateCaptureState")
        empty_start = capture.index("if (PresentTeam == EFrontlineRelayOwner::Neutral)")
        empty_end = capture.index("if (PresentTeam == OwnerTeam)", empty_start)
        empty_block = capture[empty_start:empty_end]
        self.assertIn("CaptureProgressSeconds = FMath::Max", empty_block)
        self.assertNotIn("OwnerTeam =", empty_block)

    def test_result_hud_shows_a_complete_match_summary(self):
        for token in ("GetOperationResultReason()", "GetFriendlyTimeoutScore()", "GetRivalTimeoutScore()",
                      "GetMissionElapsedSeconds()", "GetFriendlyRelayCount()", "GetRivalRelayCount()",
                      "FriendlyBuildings", "RivalBuildings", "FriendlyUnits", "RivalUnits",
                      "GetRivalCredits()", "GetRivalAlloy()", "GetRivalEnergy()"):
            self.assertIn(token, self.hud)
        self.assertIn("OPERATION DRAW", self.hud)
        self.assertIn("OPERATION SECURED", self.hud)
        self.assertIn("OPERATION LOST", self.hud)


    def test_empty_level_does_not_advance_clock_or_end_operation(self):
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        guard = tick.index("if (!bFoundCommandHub)")
        guard_return = tick.index("return;", guard)
        clock_advance = tick.index("MissionElapsedSeconds += DeltaTime;")
        mutual_loss = tick.index('SetOperationResult(EFrontlineOperationResult::Draw, TEXT("MUTUAL COMMAND HUB LOSS"))')
        friendly_loss = tick.index('SetOperationResult(EFrontlineOperationResult::RivalVictory, TEXT("FRIENDLY COMMAND HUB LOST"))')
        rival_loss = tick.index('SetOperationResult(EFrontlineOperationResult::FriendlyVictory, TEXT("RIVAL COMMAND HUB LOST"))')
        self.assertLess(guard, guard_return)
        self.assertLess(guard_return, clock_advance)
        self.assertLess(clock_advance, mutual_loss)
        self.assertLess(clock_advance, friendly_loss)
        self.assertLess(clock_advance, rival_loss)
        self.assertIn("bFoundCommandHub = true;", tick)
        self.assertLess(tick.index("bFoundCommandHub = true;"), guard)
        self.assertIn("Building->GetBuildingType() != EFrontlineBuildingType::CommandHub", tick)


    def test_one_sided_command_hub_loss_still_resolves_match(self):
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        guard_end = tick.index("MissionElapsedSeconds += DeltaTime;")
        mutual_loss = tick.index('SetOperationResult(EFrontlineOperationResult::Draw, TEXT("MUTUAL COMMAND HUB LOSS"))')
        friendly_loss = tick.index('SetOperationResult(EFrontlineOperationResult::RivalVictory, TEXT("FRIENDLY COMMAND HUB LOST"))')
        rival_loss = tick.index('SetOperationResult(EFrontlineOperationResult::FriendlyVictory, TEXT("RIVAL COMMAND HUB LOST"))')
        self.assertLess(guard_end, mutual_loss)
        self.assertLess(mutual_loss, friendly_loss)
        self.assertLess(friendly_loss, rival_loss)
        self.assertIn("if (!bFriendlyHubOperational && !bRivalHubOperational)", tick)
        self.assertIn("if (!bFriendlyHubOperational)", tick)
        self.assertIn("if (!bRivalHubOperational)", tick)


if __name__ == "__main__":
    unittest.main()
