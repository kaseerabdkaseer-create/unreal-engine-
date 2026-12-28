from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ECONOMY_HEADER = (ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalEconomySubsystem.h").read_text(encoding="utf-8")
ECONOMY_SOURCE = (ROOT / "Unreal/Source/FRONTLINE/FrontlineRivalEconomySubsystem.cpp").read_text(encoding="utf-8")
SAVE_HEADER = (ROOT / "Unreal/Source/FRONTLINE/FrontlineSaveGame.h").read_text(encoding="utf-8")
SAVE_SOURCE = (ROOT / "Unreal/Source/FRONTLINE/FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")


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
    raise AssertionError(f"Unclosed body: {signature}")


def test_ground_combat_queue_reserves_resources_and_supply_at_enqueue() -> None:
    body = function_body(ECONOMY_SOURCE, "void UFrontlineRivalEconomySubsystem::TryProduceRivalCombatUnit")
    assert "RivalCombatQueue.Num() >= MaximumRivalCombatQueueItems" in body
    assert "GetRivalArmySupplyUsed() + RequiredSupply > GetRivalArmySupplyCapacity()" in body
    assert "RivalCombatQueue.AddDefaulted_GetRef()" in body
    assert "Credits -= Recipe.Credits" in body
    assert "Alloy -= Recipe.Alloy" in body
    assert "Energy -= Recipe.Energy" in body
    assert "DurationSeconds = Recipe.DurationSeconds" in body


def test_queue_ticks_one_item_and_waits_for_operational_workshop_and_power() -> None:
    body = function_body(ECONOMY_SOURCE, "void UFrontlineRivalEconomySubsystem::TickRivalCombatQueue")
    assert "bPowerShortage" in body
    assert "GetRivalArmySupplyUsed() > GetRivalArmySupplyCapacity()" in body
    assert "Workshop->IsOperational()" in body
    assert "Workshop->IsConstructionComplete()" in body
    assert "Item.ProgressSeconds + DeltaTime" in body
    assert "SpawnRivalCombatUnit(Item, Workshop)" in body
    assert "RivalCombatQueue.RemoveAt(0, 1" in body


def test_queue_progress_and_reserved_supply_are_saved() -> None:
    assert "CurrentSaveVersion = 15" in SAVE_HEADER
    assert "TArray<FFrontlineRivalProductionQueueSaveData> RivalProductionQueue" in SAVE_HEADER
    assert "GetRivalUnitSupplyCost(Item.UnitRole)" in ECONOMY_SOURCE
    assert "ExportCombatQueueState() const" in ECONOMY_SOURCE
    assert "Record.ProgressSeconds = Item.ProgressSeconds" in ECONOMY_SOURCE
    assert "RestoreCombatQueueState(" in ECONOMY_SOURCE
    assert "Item.ProgressSeconds = FMath::Clamp(" in ECONOMY_SOURCE
    assert "SaveData->RivalProductionQueue = RivalEconomy->ExportCombatQueueState()" in SAVE_SOURCE
    assert "SaveData->SaveVersion >= 15" in SAVE_SOURCE
    assert "RivalEconomy->RestoreCombatQueueState(SaveData->RivalProductionQueue)" in SAVE_SOURCE
    assert "RivalEconomy->RestoreCombatQueueState({})" in SAVE_SOURCE


def test_legacy_saves_keep_their_existing_rival_wallet_and_start_with_empty_queue() -> None:
    assert "SaveData->RivalCredits" in SAVE_HEADER
    assert "SaveData->RivalAlloy" in SAVE_HEADER
    assert "SaveData->RivalEnergy" in SAVE_HEADER
    assert "else\n        {\n            RivalEconomy->RestoreCombatQueueState({});" in SAVE_SOURCE


if __name__ == "__main__":
    tests = (
        test_ground_combat_queue_reserves_resources_and_supply_at_enqueue,
        test_queue_ticks_one_item_and_waits_for_operational_workshop_and_power,
        test_queue_progress_and_reserved_supply_are_saved,
        test_legacy_saves_keep_their_existing_rival_wallet_and_start_with_empty_queue,
    )
    for test_fn in tests:
        test_fn()
        print(f"PASS: {test_fn.__name__}")
    print(f"PASS: {len(tests)} rival queue contract tests")
