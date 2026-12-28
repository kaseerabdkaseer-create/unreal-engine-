from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineObjectiveSubsystem.cpp"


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

    def test_disabled_units_do_not_score_at_timeout(self):
        score = function_body(self.source, "float UFrontlineObjectiveSubsystem::CalculateTimeoutScore")
        start = score.index("for (TActorIterator<AFrontlineUnit>")
        unit_score = score[start:]
        self.assertIn("!Unit->IsOperational()", unit_score)
        self.assertLess(unit_score.index("!Unit->IsOperational()"), unit_score.index("Score += 7.0f + 4.0f * Integrity"))

    def test_all_match_outcomes_are_explicit(self):
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        for token in ("FriendlyVictory", "RivalVictory", "Draw", "ResolveTimeout"):
            self.assertIn(token, tick)

    def test_relay_hold_is_reset_when_control_requirement_is_lost(self):
        tick = function_body(self.source, "void UFrontlineObjectiveSubsystem::Tick")
        self.assertIn("FriendlyRelayCount >= RelaysRequiredToWin", tick)
        self.assertIn(": 0.0f", tick)
        self.assertIn("RivalRelayCount >= RelaysRequiredToWin", tick)


if __name__ == "__main__":
    unittest.main()
