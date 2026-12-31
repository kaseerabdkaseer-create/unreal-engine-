#!/usr/bin/env python3
"""Source-level regression guards for previously diagnosed FRONTLINE C++ compile errors.

These assertions catch known name/member/API regressions. They do NOT compile Unreal C++.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class FrontlineCppSourceRegressionTests(unittest.TestCase):
    def read(self, name: str) -> str:
        return (SOURCE / name).read_text(encoding="utf-8")

    def test_building_plan_uses_declared_footprint_cells_member(self):
        plan_header = self.read("FrontlineBuildSubsystem.h")
        controller = self.read("FrontlinePlayerController.cpp")
        self.assertIn("FIntPoint FootprintCells", plan_header)
        self.assertIn("Plan.FootprintCells,", controller)
        self.assertNotIn("Plan.Footprint,", controller)

    def test_touch_end_uses_supported_touch_type(self):
        controller = self.read("FrontlinePlayerController.cpp")
        self.assertIn("ETouchType::Ended", controller)
        self.assertNotIn("ETouchType::Canceled", controller)

    def test_research_rate_uses_class_member_constant(self):
        header = self.read("FrontlineResearchSubsystem.h")
        source = self.read("FrontlineResearchSubsystem.cpp")
        self.assertIn("static constexpr float ResearchPointsPerLabSecond", header)
        self.assertIn("* ResearchPointsPerLabSecond", source)
        self.assertNotIn("FrontlineResearch::ResearchPointsPerLabSecond", source)

    def test_surveyor_restore_uses_saved_actor_location(self):
        source = self.read("FrontlineSaveSubsystem.cpp")
        self.assertIn("SpawnActor<AFrontlineSurveyorUnit>", source)
        self.assertIn("                Record.Location,", source)
        self.assertNotIn("UnitRestoreLocation", source)

    def test_surveyor_uses_the_actual_economy_subsystem_class(self):
        source = self.read("FrontlineSurveyorUnit.cpp")
        header = self.read("FrontlineEconomySubsystem.h")
        self.assertIn("UFrontlineEconomySubsystem : public UGameInstanceSubsystem", header)
        self.assertIn("UFrontlineEconomySubsystem* Economy", source)
        self.assertNotIn("AFrontlineEconomySubsystem*", source)

    def test_default_blockout_asset_local_does_not_shadow_member(self):
        source = self.read("FrontlineUnit.cpp")
        self.assertIn("FObjectFinder<UStaticMesh> DefaultBlockoutAsset", source)
        self.assertIn("this->BlockoutMesh = DefaultBlockoutAsset.Object", source)
        self.assertNotIn("FObjectFinder<UStaticMesh> BlockoutMesh", source)


if __name__ == "__main__":
    unittest.main()
