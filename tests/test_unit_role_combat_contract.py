from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNIT_SOURCE = (ROOT / "Unreal/Source/FRONTLINE/FrontlineUnit.cpp").read_text(encoding="utf-8")
DURABILITY_SOURCE = (ROOT / "Unreal/Source/FRONTLINE/FrontlineDurabilityComponent.cpp").read_text(encoding="utf-8")


def function_body(source: str, signature: str) -> str:
    start = source.find(signature)
    assert start >= 0, f"Missing function: {signature}"
    opening = source.find("{", start)
    assert opening >= 0, f"Missing function body: {signature}"
    depth = 0
    for index in range(opening, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[opening + 1:index]
    raise AssertionError(f"Unclosed function body: {signature}")


def test_aegis_protects_nearby_friendly_ground_units_without_stacking() -> None:
    body = function_body(DURABILITY_SOURCE, "float UFrontlineDurabilityComponent::ApplyImpact")
    assert "Cast<AFrontlineUnit>(GetOwner())" in body
    assert "EFrontlineMovementDomain::Ground" in body
    assert "EFrontlineUnitRole::Aegis" in body
    assert "SupportUnit->IsFriendly() != ProtectedUnit->IsFriendly()" in body
    assert "AegisSupportRadius = 1200.0f" in body
    assert "AegisDamageMultiplier = 0.80f" in body
    assert "EffectiveAmount *= AegisDamageMultiplier" in body
    assert "break; // Nearby Aegis fields do not stack." in body


def test_unit_roles_have_distinct_movement_and_combat_values() -> None:
    body = function_body(UNIT_SOURCE, "void AFrontlineUnit::SetUnitRole")
    expected = {
        "Surveyor": ("MoveSpeed = 430.0f", "AbstractImpactPower = 4.0f"),
        "Engineer": ("MoveSpeed = 390.0f", "AbstractImpactPower = 5.0f"),
        "Sentinel": ("MoveSpeed = 430.0f", "AbstractImpactPower = 12.0f"),
        "Bulwark": ("MoveSpeed = 300.0f", "AbstractImpactPower = 17.0f"),
        "Aegis": ("MoveSpeed = 360.0f", "AbstractImpactPower = 7.0f"),
        "Vanguard": ("MoveSpeed = 560.0f", "AbstractImpactPower = 11.0f"),
        "Skyguard": ("MoveSpeed = 410.0f", "AbstractImpactPower = 14.0f"),
    }
    for role, values in expected.items():
        assert f"EFrontlineUnitRole::{role}" in body
        for value in values:
            assert value in body


def test_specialized_roles_get_target_class_bonuses() -> None:
    assert "RoleTargetMultiplier = 1.65f" in UNIT_SOURCE
    assert "UnitRole == EFrontlineUnitRole::Bulwark && Cast<AFrontlineBuilding>(Target)" in UNIT_SOURCE
    assert "RoleTargetMultiplier = 1.60f" in UNIT_SOURCE
    assert "AirTarget->GetMovementDomain() == EFrontlineMovementDomain::Air" in UNIT_SOURCE



def test_recon_and_anti_air_boundaries_remain_explicit() -> None:
    body = function_body(UNIT_SOURCE, "void AFrontlineUnit::IssueAttackOrder")
    assert "if (MovementDomain == EFrontlineMovementDomain::Air)" in body
    assert "UnitRole == EFrontlineUnitRole::Skyguard" in body


if __name__ == "__main__":
    tests = (
        test_aegis_protects_nearby_friendly_ground_units_without_stacking,
        test_unit_roles_have_distinct_movement_and_combat_values,
        test_specialized_roles_get_target_class_bonuses,
        test_recon_and_anti_air_boundaries_remain_explicit,
    )
    for test_fn in tests:
        test_fn()
        print(f"PASS: {test_fn.__name__}")
    print(f"PASS: {len(tests)} unit-role contract tests")
