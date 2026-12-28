from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ECONOMY_SOURCE = (
    ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalEconomySubsystem.cpp"
).read_text(encoding="utf-8")
ECONOMY_HEADER = (
    ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalEconomySubsystem.h"
).read_text(encoding="utf-8")


def function_body(source: str, signature: str) -> str:
    start = source.find(signature)
    assert start >= 0, f"Missing function: {signature}"
    opening = source.find("{", start)
    assert opening >= 0
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index]
    raise AssertionError(f"Unclosed function: {signature}")


RESEARCH = function_body(
    ECONOMY_SOURCE,
    "void UFrontlineRivalEconomySubsystem::TryAdvanceEconomicResearch",
)


def test_research_waits_for_operational_labs_and_power() -> None:
    assert "ResearchLabCount <= 0" in RESEARCH
    assert "!GetWorld()" in RESEARCH
    assert "Energy <= 0" in RESEARCH
    assert "bPowerShortage" in RESEARCH
    assert "Candidate->IsOperational()" in RESEARCH
    assert "Candidate->IsConstructionComplete()" in RESEARCH
    assert "static_cast<float>(ResearchLabCount) * IncomeMultiplier" in RESEARCH


def test_research_priorities_follow_current_economic_bottlenecks() -> None:
    assert "Energy <= 300 ? 110.0f" in RESEARCH
    assert "Energy <= 700 ? 75.0f" in RESEARCH
    assert "Alloy <= 350 ? 100.0f" in RESEARCH
    assert "Alloy <= 800 ? 68.0f" in RESEARCH
    assert "bNeedsMoreSurveyors" in RESEARCH
    assert "SurveyorCount >= MaximumSurveyorCount" in RESEARCH
    assert "BuildingCount >= 10 ? 82.0f" in RESEARCH
    assert "GetAvailableAlloyStorage() > 0" in RESEARCH


def test_unaffordable_top_priority_does_not_block_another_research() -> None:
    assert "TArray<FRivalEconomicResearchCandidate> Candidates" in RESEARCH
    assert RESEARCH.count("Candidates.Add({") == 4
    for token in (
        "RivalResearchPoints < Candidate.ResearchCost",
        "Credits < Candidate.CreditCost",
        "Alloy < Candidate.AlloyCost",
        "Energy < Candidate.EnergyCost",
        "Candidate.Priority > BestCandidate->Priority",
    ):
        assert token in RESEARCH
    assert "if (!BestCandidate)" in RESEARCH
    assert "AlloyRefinementResearchLevel = NextLevel" not in RESEARCH
    assert "PowerManagementResearchLevel = NextLevel" not in RESEARCH


def test_selected_research_spends_once_and_updates_the_matching_upgrade() -> None:
    for token in (
        "RivalResearchPoints -= BestCandidate->ResearchCost",
        "Credits -= BestCandidate->CreditCost",
        "Alloy -= BestCandidate->AlloyCost",
        "Energy -= BestCandidate->EnergyCost",
        "case ERivalEconomicResearch::AlloyRefinement:",
        "case ERivalEconomicResearch::PowerManagement:",
        "case ERivalEconomicResearch::Logistics:",
        "case ERivalEconomicResearch::IndustrialAutomation:",
        "MaximumSurveyorCount = BaseMaximumSurveyorCount + LogisticsResearchLevel",
    ):
        assert token in RESEARCH


def test_research_levels_remain_bounded_and_persistent() -> None:
    assert "float RivalResearchPoints" in ECONOMY_HEADER
    assert "int32 AlloyRefinementResearchLevel" in ECONOMY_HEADER
    assert "int32 PowerManagementResearchLevel" in ECONOMY_HEADER
    assert "int32 LogisticsResearchLevel" in ECONOMY_HEADER
    assert "int32 IndustrialAutomationResearchLevel" in ECONOMY_HEADER
    assert "InAlloyRefinementLevel, 0, 2" in ECONOMY_SOURCE
    assert "InPowerManagementLevel, 0, 2" in ECONOMY_SOURCE
    assert "InLogisticsResearchLevel, 0, 1" in ECONOMY_SOURCE
    assert "InIndustrialAutomationLevel, 0, 2" in ECONOMY_SOURCE


if __name__ == "__main__":
    tests = (
        test_research_waits_for_operational_labs_and_power,
        test_research_priorities_follow_current_economic_bottlenecks,
        test_unaffordable_top_priority_does_not_block_another_research,
        test_selected_research_spends_once_and_updates_the_matching_upgrade,
        test_research_levels_remain_bounded_and_persistent,
    )
    for test_fn in tests:
        test_fn()
        print(f"PASS: {test_fn.__name__}")
    print(f"PASS: {len(tests)} rival economic research contract tests")
