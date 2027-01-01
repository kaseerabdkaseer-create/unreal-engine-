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


class RTSEconomyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.simulation = (SOURCE / "FrontlineEconomySimulationSubsystem.cpp").read_text(encoding="utf-8")
        cls.surveyor = (SOURCE / "FrontlineSurveyorUnit.cpp").read_text(encoding="utf-8")
        cls.economy = (SOURCE / "FrontlineEconomySubsystem.cpp").read_text(encoding="utf-8")

    def test_only_operational_friendly_units_generate_energy_upkeep(self):
        simulate = function_body(self.simulation, "void UFrontlineEconomySimulationSubsystem::SimulateOneSecond")
        start = simulate.index("for (TActorIterator<AFrontlineUnit>")
        end = simulate.index("int32 FriendlyOwnedRelays", start)
        unit_upkeep = simulate[start:end]
        self.assertIn("!Unit->IsFriendly()", unit_upkeep)
        self.assertIn("!Unit->IsOperational()", unit_upkeep)
        self.assertLess(unit_upkeep.index("!Unit->IsOperational()"), unit_upkeep.index("switch (Unit->GetUnitRole())"))

    def test_only_operational_extractors_claim_finite_deposits(self):
        assignment_start = self.simulation.index(
            "// Assign each completed Extractor to its nearest finite deposit."
        )
        assignment_end = self.simulation.index(
            "if (Economy->GetAvailableStorage(EFrontlineResource::Alloy) > 0)",
            assignment_start,
        )
        assignment = self.simulation[assignment_start:assignment_end]
        self.assertIn("!Building->IsOperational()", assignment)
        self.assertLess(
            assignment.index("!Building->IsOperational()"),
            assignment.index("Building->GetBuildingType()"),
        )

    def test_surveyor_keeps_cargo_when_storage_is_full(self):
        dropoff = function_body(self.surveyor, "void AFrontlineSurveyorUnit::TickDropoff")
        self.assertIn("FindNearestValidDropoff(Dropoff)", dropoff)
        self.assertIn("CargoAlloy -= Accepted", dropoff)
        self.assertIn("if (CargoAlloy > 0)", dropoff)
        self.assertIn("EFrontlineLogisticsState::WaitingForStorage", dropoff)
        self.assertNotIn("CargoAlloy = 0", dropoff)

    def test_dropoff_requires_real_free_storage_and_valid_friendly_facilities(self):
        find_dropoff = function_body(self.surveyor, "bool AFrontlineSurveyorUnit::FindNearestValidDropoff")
        self.assertIn("AvailableStorage <= 0", find_dropoff)
        self.assertIn("Building->IsOperational()", find_dropoff)
        self.assertIn("Building->IsConstructionComplete()", find_dropoff)
        self.assertIn("EFrontlineBuildingType::CommandHub", find_dropoff)
        self.assertIn("EFrontlineBuildingType::Warehouse", find_dropoff)

    def test_storage_capacity_loss_preserves_inventory_and_blocks_new_income(self):
        set_capacity = function_body(self.economy, "void UFrontlineEconomySubsystem::SetStorageCapacity")
        restore = function_body(self.economy, "void UFrontlineEconomySubsystem::RestoreEconomyState")
        add_resource = function_body(self.economy, "int64 UFrontlineEconomySubsystem::AddResource")
        self.assertNotIn("Alloy = FMath::Min(Alloy, AlloyCapacity)", set_capacity)
        self.assertNotIn("Energy = FMath::Min(Energy, EnergyCapacity)", set_capacity)
        self.assertIn("Alloy = FMath::Max<int64>(0, InAlloy)", restore)
        self.assertIn("Energy = FMath::Max<int64>(0, InEnergy)", restore)
        self.assertIn("FMath::Max<int64>(0, Capacity - Balance)", add_resource)

    def test_resource_bundle_is_atomic(self):
        spend_bundle = function_body(self.economy, "bool UFrontlineEconomySubsystem::TrySpendResourceBundle")
        self.assertLess(spend_bundle.index("if (Alloy < AlloyCost || Energy < EnergyCost)"), spend_bundle.index("Alloy -= AlloyCost"))
        self.assertIn("Energy -= EnergyCost", spend_bundle)


if __name__ == "__main__":
    unittest.main()
