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


class SurveyorSaveContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.save_game = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        cls.save_subsystem = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")
        cls.surveyor_header = (SOURCE / "FrontlineSurveyorUnit.h").read_text(encoding="utf-8")
        cls.surveyor = (SOURCE / "FrontlineSurveyorUnit.cpp").read_text(encoding="utf-8")

    def test_save_schema_versions_surveyor_deposit_assignment(self):
        self.assertIn("CurrentSaveVersion = 19", self.save_game)
        self.assertIn("bool bHasAssignedDeposit = false", self.save_game)
        self.assertIn("FVector AssignedDepositLocation = FVector::ZeroVector", self.save_game)

    def test_save_records_the_assigned_deposit_location(self):
        save = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::SaveCurrentGame")
        self.assertIn("Surveyor->GetAssignedDeposit()", save)
        self.assertIn("Record.bHasAssignedDeposit = true", save)
        self.assertIn("Record.AssignedDepositLocation = Deposit->GetActorLocation()", save)

    def test_load_resolves_only_a_live_saved_deposit_and_restores_the_route(self):
        load = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::LoadGame")
        self.assertIn("SaveData->SaveVersion >= 19 && Record.bHasAssignedDeposit", load)
        self.assertIn("TActorIterator<AFrontlineResourceDeposit>", load)
        self.assertIn("Deposit->IsDepleted()", load)
        self.assertIn("FVector::DistSquared(Deposit->GetActorLocation(), Record.AssignedDepositLocation)", load)
        self.assertIn("Surveyor->RestoreAssignedDeposit(Deposit)", load)

    def test_cargo_delivery_is_restored_before_the_deposit_assignment(self):
        load = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::LoadGame")
        cargo = load.index("Surveyor->RestoreCargoAlloy(Record.SurveyorCargoAlloy)")
        assignment = load.index("Surveyor->RestoreAssignedDeposit(Deposit)")
        self.assertLess(cargo, assignment)
        restore = function_body(self.surveyor, "bool AFrontlineSurveyorUnit::RestoreAssignedDeposit")
        self.assertIn("if (CargoAlloy <= 0)", restore)
        self.assertIn("LogisticsState = EFrontlineLogisticsState::MovingToDeposit", restore)
        self.assertIn("MoveToDeposit()", restore)

    def test_missing_deposit_does_not_restore_a_stale_move_order(self):
        load = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::LoadGame")
        self.assertIn("!Record.bHasAssignedDeposit", load)
        self.assertIn("Record.SurveyorCargoAlloy <= 0 && Order == EFrontlineUnitOrder::Move", load)

    def test_manual_surveyor_move_orders_remain_loadable(self):
        load = function_body(self.save_subsystem, "bool UFrontlineSaveSubsystem::LoadGame")
        self.assertIn("if (!Record.bHasAssignedDeposit && SaveData->SaveVersion >= 12", load)
        self.assertIn("Unit->RestorePersistentOrder(Order, Record.MoveDestination)", load)

    def test_restored_assignment_rejects_missing_or_depleted_deposits(self):
        restore = function_body(self.surveyor, "bool AFrontlineSurveyorUnit::RestoreAssignedDeposit")
        self.assertIn("if (!IsValid(Deposit) || Deposit->IsDepleted())", restore)
        self.assertIn("AssignedDeposit.Reset()", restore)
        self.assertIn("return false", restore)
        self.assertIn("AssignedDeposit = Deposit", restore)


if __name__ == "__main__":
    unittest.main()
