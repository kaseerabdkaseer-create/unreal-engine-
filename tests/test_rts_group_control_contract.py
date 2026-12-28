from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class RTSGroupControlContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")

    def test_drag_selection_keeps_mixed_friendly_unit_roster(self):
        start = self.controller.index("void AFrontlinePlayerController::SelectUnitsInScreenRectangle")
        end = self.controller.index("void AFrontlinePlayerController::HandleWorldCommandAtScreenPosition", start)
        selection = self.controller[start:end]
        self.assertIn("TActorIterator<AFrontlineUnit>", selection)
        self.assertIn("Unit->IsFriendly()", selection)
        self.assertIn("AddUnitToSelection(Unit)", selection)
        # No role/domain equality gate may silently split a mixed selected army.
        self.assertNotIn("GetUnitRole() ==", selection)
        self.assertNotIn("GetMovementDomain() ==", selection)

    def test_control_groups_store_the_whole_selection(self):
        start = self.controller.index("void AFrontlinePlayerController::StoreOrRecallControlGroup")
        end = self.controller.index("void AFrontlinePlayerController::HandleFormationLinePressed", start)
        group = self.controller[start:end]
        self.assertIn("for (AFrontlineUnit* Unit : SelectedUnits)", group)
        self.assertIn("Group.Add(Unit)", group)
        self.assertIn("AddUnitToSelection(Unit)", group)

    def test_group_formation_tracks_destination_direction(self):
        start = self.controller.index("// Keep mixed-role and mixed-domain selections together.")
        end = self.controller.index("bool AFrontlinePlayerController::ResolveGroundPoint", start)
        movement = self.controller[start:end]
        for token in (
            "TArray<AFrontlineUnit*> ActiveGroup",
            "GroupCenter += Unit->GetActorLocation()",
            "Unit->GetComponentsBoundingBox(true, true)",
            "FVector MoveDirection = (Destination - GroupCenter).GetSafeNormal2D()",
            "SideDirection(-MoveDirection.Y, MoveDirection.X, 0.0f)",
            "RearDirection = -MoveDirection",
            "case EFrontlineFormation::Line",
            "case EFrontlineFormation::Column",
            "case EFrontlineFormation::Wedge",
            "const FVector UnitDestination = Destination + FormationOffset",
            "Unit->QueueMoveWaypoint(UnitDestination)",
            "Unit->IssueMoveOrder(UnitDestination)",
        ):
            self.assertIn(token, movement)
        self.assertNotIn("FVector(0.0f, CenteredIndex * 240.0f, 0.0f)", movement)

    def test_movement_order_is_sent_to_each_selected_domain(self):
        start = self.controller.index("// Keep mixed-role and mixed-domain selections together.")
        end = self.controller.index("bool AFrontlinePlayerController::ResolveGroundPoint", start)
        movement = self.controller[start:end]
        self.assertIn("for (AFrontlineUnit* Unit : SelectedUnits)", movement)
        self.assertIn("ActiveGroup.Add(Unit)", movement)
        self.assertIn("const FVector UnitDestination = Destination + FormationOffset", movement)
        self.assertIn("Unit->QueueMoveWaypoint(UnitDestination)", movement)
        self.assertIn("(Unit->IssueMoveOrder(UnitDestination), true)", movement)
        self.assertIn("mixed-role and mixed-domain", movement)


if __name__ == "__main__":
    unittest.main()
