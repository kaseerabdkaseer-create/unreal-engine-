from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = (ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalEconomySubsystem.h").read_text(encoding="utf-8")
SOURCE = (ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalEconomySubsystem.cpp").read_text(encoding="utf-8")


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


def test_rival_army_supply_matches_player_capacity_model() -> None:
    assert "float AirProductionTimer = 0.0f;" in HEADER
    assert "float GroundProductionTimer = 0.0f;" in HEADER
    assert "GetRivalUnitSupplyCost(EFrontlineUnitRole Role) const" in HEADER
    assert "GetRivalArmySupplyUsed() const" in HEADER
    assert "GetRivalArmySupplyCapacity() const" in HEADER

    supply_costs = function_body(
        SOURCE, "int32 UFrontlineRivalEconomySubsystem::GetRivalUnitSupplyCost")
    for role, cost in (
        ("Surveyor", 1), ("Engineer", 1), ("Sentinel", 2),
        ("Aegis", 2), ("Skyguard", 2), ("Bulwark", 3),
        ("Vanguard", 3), ("Wraith", 4)
    ):
        assert f"EFrontlineUnitRole::{role}" in supply_costs
        assert f"return {cost};" in supply_costs

    used = function_body(SOURCE, "int32 UFrontlineRivalEconomySubsystem::GetRivalArmySupplyUsed")
    assert "TActorIterator<AFrontlineUnit>" in used
    assert "!Unit->IsFriendly()" in used
    assert "GetRivalUnitSupplyCost(Unit->GetUnitRole())" in used

    capacity = function_body(SOURCE, "int32 UFrontlineRivalEconomySubsystem::GetRivalArmySupplyCapacity")
    assert "EFrontlineBuildingType::CommandHub" in capacity and "Capacity += 12" in capacity
    assert "EFrontlineBuildingType::Workshop" in capacity and "Capacity += 8" in capacity
    assert "EFrontlineBuildingType::Hangar" in capacity and "Capacity += 6" in capacity
    assert "EFrontlineBuildingType::Warehouse" in capacity and "Capacity += 4" in capacity
    assert "Building->IsOperational()" in capacity
    assert "Building->IsConstructionComplete()" in capacity
    assert "FMath::Min(Capacity, 40)" in capacity


def test_every_rival_producer_respects_army_supply() -> None:
    producer_signatures = (
        "void UFrontlineRivalEconomySubsystem::TryProduceRivalSurveyor",
        "void UFrontlineRivalEconomySubsystem::TryProduceRivalCombatUnit",
        "void UFrontlineRivalEconomySubsystem::TryProduceRivalWraith",
        "void UFrontlineRivalEconomySubsystem::TryProduceRivalSkyguard",
    )
    for signature in producer_signatures:
        body = function_body(SOURCE, signature)
        assert "GetRivalArmySupplyUsed()" in body, signature
        assert "GetRivalArmySupplyCapacity()" in body, signature


def test_ground_composition_uses_only_visible_player_contacts() -> None:
    body = function_body(
        SOURCE, "void UFrontlineRivalEconomySubsystem::TryProduceRivalCombatUnit")
    assert "Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation())" in body
    assert "VisiblePlayerGroundCombatCount" in body
    assert "bVisiblePlayerBuilding" in body
    for role in ("Sentinel", "Bulwark", "Aegis", "Vanguard"):
        assert f"EFrontlineUnitRole::{role}" in body
    assert "RivalCombatQueue.AddDefaulted_GetRef()" in body
    assert "GetQueuedRivalRoleCount" in body
    assert "Credits -= Recipe.Credits" in body
    assert "Alloy -= Recipe.Alloy" in body
    assert "Energy -= Recipe.Energy" in body


def test_ground_production_cadence_responds_to_difficulty() -> None:
    assert "GroundProductionTimer += DeltaTime;" in SOURCE
    assert "if (DifficultyId == EFrontlineDifficulty::Casual)" in SOURCE
    assert "GroundProductionCooldown = 24.0f;" in SOURCE
    assert "GroundProductionCooldown = 13.0f;" in SOURCE
    assert "if (GroundProductionTimer >= GroundProductionCooldown)" in SOURCE
    assert "TryProduceRivalCombatUnit();" in SOURCE


if __name__ == "__main__":
    tests = (
        test_rival_army_supply_matches_player_capacity_model,
        test_every_rival_producer_respects_army_supply,
        test_ground_composition_uses_only_visible_player_contacts,
        test_ground_production_cadence_responds_to_difficulty,
    )
    for test_fn in tests:
        test_fn()
        print(f"PASS: {test_fn.__name__}")
    print(f"PASS: {len(tests)} rival production contract tests")
