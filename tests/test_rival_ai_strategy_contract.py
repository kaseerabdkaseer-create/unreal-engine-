from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTOR = (ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalDirectorSubsystem.cpp").read_text(encoding="utf-8")
UNIT_SOURCE = (ROOT / "Unreal/Source/FRONTLINE/FrontlineUnit.cpp").read_text(encoding="utf-8")


def function_body(source: str, signature: str) -> str:
    start = source.find(signature)
    assert start >= 0, f"Missing function: {signature}"
    opening = source.find("{", start)
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index]
    raise AssertionError(signature)


def test_bulwark_prioritises_visible_buildings_and_skyguard_only_air_contacts() -> None:
    assert "ContactTypePenalty = bContactIsBuilding ? 0.0f : 900.0f" in DIRECTOR
    assert "Unit->GetUnitRole() == EFrontlineUnitRole::Skyguard && !bContactIsAirUnit" in DIRECTOR
    attack = function_body(UNIT_SOURCE, "void AFrontlineUnit::IssueAttackOrder")
    assert "bRoleMatchesTarget" in attack
    assert "bTargetIsAir" in attack
    assert "UnitRole == EFrontlineUnitRole::Skyguard" in attack
    assert "UnitRole != EFrontlineUnitRole::Skyguard" in attack


def test_aegis_is_assigned_as_a_support_escort() -> None:
    assert "Unit->GetUnitRole() == EFrontlineUnitRole::Aegis" in DIRECTOR
    assert "BestEscortTarget" in DIRECTOR
    assert "IntegrityFraction * 1100.0f - CombatOrderBonus" in DIRECTOR
    assert "EscortOffset * 520.0f" in DIRECTOR
    assert "SupportUnit->HoldPosition()" in DIRECTOR


def test_relay_comeback_priority_and_command_hub_reserve() -> None:
    assert "PlayerOwnedRelayCount >= 2 && RivalOwnedRelayCount < 2" in DIRECTOR
    assert "bEmergencyRelayRecapture ? -1200.0f : 900.0f" in DIRECTOR
    assert "RivalUnits.Num() >= 5" in DIRECTOR
    assert "bVisibleThreatNearHub" in DIRECTOR
    assert "EFrontlineBuildingType::CommandHub" in DIRECTOR
    assert "DefensiveReserve->HoldPosition()" in DIRECTOR
    assert "UnitsAlreadyAssigned.Add(DefensiveReserve)" in DIRECTOR


if __name__ == "__main__":
    tests = (
        test_bulwark_prioritises_visible_buildings_and_skyguard_only_air_contacts,
        test_aegis_is_assigned_as_a_support_escort,
        test_relay_comeback_priority_and_command_hub_reserve,
    )
    for test_fn in tests:
        test_fn()
        print(f"PASS: {test_fn.__name__}")
    print(f"PASS: {len(tests)} rival strategy contract tests")
