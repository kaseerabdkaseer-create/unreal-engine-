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


class RTSCapacityContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.friendly = (SOURCE / "FrontlineCapacitySubsystem.cpp").read_text(encoding="utf-8")
        cls.rival = (SOURCE / "FrontlineRivalEconomySubsystem.cpp").read_text(encoding="utf-8")

    def test_disabled_friendly_units_release_army_supply(self):
        supply = function_body(self.friendly, "int32 UFrontlineCapacitySubsystem::GetActiveFriendlyArmySupply")
        count = function_body(self.friendly, "int32 UFrontlineCapacitySubsystem::GetActiveFriendlyUnitCount")
        self.assertIn("Unit->IsOperational()", supply)
        self.assertIn("Unit->IsOperational()", count)

    def test_disabled_rival_units_release_army_supply(self):
        supply = function_body(self.rival, "int32 UFrontlineRivalEconomySubsystem::GetRivalArmySupplyUsed")
        self.assertIn("Unit->IsOperational()", supply)

    def test_queued_supply_remains_reserved_for_both_sides(self):
        friendly = function_body(self.friendly, "int32 UFrontlineCapacitySubsystem::GetArmySupplyUsed")
        rival = function_body(self.rival, "int32 UFrontlineRivalEconomySubsystem::GetRivalArmySupplyUsed")
        self.assertIn("GetReservedUnitSupply()", friendly)
        self.assertIn("RivalCombatQueue", rival)


if __name__ == "__main__":
    unittest.main()
