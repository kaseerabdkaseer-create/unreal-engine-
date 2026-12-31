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


class RTSCareerContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.career_h = (SOURCE / "FrontlineCareerSubsystem.h").read_text(encoding="utf-8")
        cls.career_cpp = (SOURCE / "FrontlineCareerSubsystem.cpp").read_text(encoding="utf-8")
        cls.objective = (SOURCE / "FrontlineObjectiveSubsystem.cpp").read_text(encoding="utf-8")
        cls.widget_h = (SOURCE / "FrontlineOperationWidget.h").read_text(encoding="utf-8")
        cls.widget_cpp = (SOURCE / "FrontlineOperationWidget.cpp").read_text(encoding="utf-8")

    def test_local_career_save_matches_original_summary_and_recent_limit(self):
        for token in ("Matches", "Wins", "Losses", "Draws", "RecentMatches", "SchemaVersion"):
            self.assertIn(token, self.career_h)
        for token in ('TEXT("FRONTLINE_Career")', "MaximumRecentMatches = 10", "SaveGameToSlot", "LoadGameFromSlot", "FDateTime::UtcNow().ToIso8601()"):
            self.assertIn(token, self.career_cpp)
        self.assertIn("CAREER  /  %d MATCHES", self.career_cpp)

    def test_match_result_is_recorded_once_only_on_transition_from_ongoing(self):
        setter = function_body(self.objective, "void UFrontlineObjectiveSubsystem::SetOperationResult")
        self.assertIn("OperationResult != EFrontlineOperationResult::Ongoing", setter)
        self.assertIn("NewResult == EFrontlineOperationResult::Ongoing", setter)
        self.assertIn("Career->RecordMatch(", setter)
        self.assertIn("ResolveTimeout", self.objective)
        restore = function_body(self.objective, "void UFrontlineObjectiveSubsystem::RestoreMissionState")
        self.assertIn("OperationResult = InResult", restore)
        self.assertNotIn("RecordMatch", restore)

    def test_all_victory_loss_and_draw_paths_use_the_single_result_setter(self):
        tick = function_body(self.objective, "void UFrontlineObjectiveSubsystem::Tick")
        timeout = function_body(self.objective, "void UFrontlineObjectiveSubsystem::ResolveTimeout")
        self.assertNotIn("OperationResult = EFrontlineOperationResult::FriendlyVictory", tick)
        self.assertNotIn("OperationResult = EFrontlineOperationResult::RivalVictory", tick)
        self.assertNotIn("OperationResult = EFrontlineOperationResult::Draw", tick)
        for reason in ("FRIENDLY COMMAND HUB LOST", "RIVAL COMMAND HUB LOST", "RELAY CONTROL SECURED", "RIVAL RELAY CONTROL"):
            self.assertIn(reason, tick)
        self.assertIn("SetOperationResult", timeout)
        self.assertIn("TIME LIMIT / SCORE", timeout)

    def test_deployment_menu_displays_persisted_career_totals(self):
        self.assertIn("CareerSummary", self.widget_h)
        self.assertIn("UFrontlineCareerSubsystem", self.widget_cpp)
        self.assertIn("Career->GetSummaryText()", self.widget_cpp)


if __name__ == "__main__":
    unittest.main()
