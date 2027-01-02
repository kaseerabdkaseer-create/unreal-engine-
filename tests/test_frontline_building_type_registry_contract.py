#!/usr/bin/env python3
"""Source contract for stable FRONTLINE building IDs and safe save restoration."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILDING_HEADER = ROOT / "Unreal/Source/FRONTLINE/FrontlineBuilding.h"
SAVE_SOURCE = ROOT / "Unreal/Source/FRONTLINE/FrontlineSaveSubsystem.cpp"
PRODUCTION_SOURCE = ROOT / "Unreal/Source/FRONTLINE/FrontlineProductionSubsystem.cpp"
SAVE_HEADER = ROOT / "Unreal/Source/FRONTLINE/FrontlineSaveGame.h"


class FrontlineBuildingTypeRegistryContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.building_header = BUILDING_HEADER.read_text(encoding="utf-8")
        cls.save_source = SAVE_SOURCE.read_text(encoding="utf-8")
        cls.production_source = PRODUCTION_SOURCE.read_text(encoding="utf-8")
        cls.save_header = SAVE_HEADER.read_text(encoding="utf-8")

    def test_all_building_ids_are_explicit_stable_and_contiguous(self):
        match = re.search(
            r"enum class EFrontlineBuildingType : uint8\s*\{(.*?)\};",
            self.building_header,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Building type enum is missing")
        entries = re.findall(
            r"^\s*([A-Za-z][A-Za-z0-9_]*)\s*=\s*(\d+)\s+UMETA",
            match.group(1),
            re.MULTILINE,
        )
        self.assertEqual(len(entries), 47)
        self.assertEqual([int(value) for _, value in entries], list(range(47)))

        ids = dict((name, int(value)) for name, value in entries)
        self.assertEqual(ids["Bastion"], 5, "Bastion must retain its legacy save ID")
        self.assertEqual(ids["TradeExchange"], 9)
        self.assertEqual(ids["StrategicSystemsComplex"], 16)
        self.assertEqual(ids["CommandArchive"], 46)

    def test_unknown_building_values_are_rejected_not_clamped(self):
        self.assertIn("constexpr uint8 MaxKnownValue = 46;", self.building_header)
        self.assertIn("RawValue <= MaxKnownValue", self.building_header)
        self.assertIn(
            "if (!FrontlineBuildingTypeIds::IsKnownSerializedValue(Record.BuildingType))",
            self.save_source,
        )
        self.assertIn(
            "if (!FrontlineBuildingTypeIds::IsKnownSerializedValue(Record.FacilityType))",
            self.production_source,
        )
        self.assertNotIn(
            "FMath::Min<uint8>(Record.BuildingType, static_cast<uint8>(EFrontlineBuildingType::TradeExchange))",
            self.save_source,
        )
        self.assertNotIn(
            "FMath::Min<uint8>(Record.FacilityType, static_cast<uint8>(EFrontlineBuildingType::TradeExchange))",
            self.production_source,
        )

    def test_building_id_registration_does_not_change_save_schema(self):
        self.assertIn("CurrentSaveVersion = 19", self.save_header)


if __name__ == "__main__":
    unittest.main(verbosity=2)
