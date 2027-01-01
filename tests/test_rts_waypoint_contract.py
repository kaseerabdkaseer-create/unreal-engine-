from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class RTSWaypointContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.unit_h = (SOURCE / "FrontlineUnit.h").read_text(encoding="utf-8")
        cls.unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        cls.controller_h = (SOURCE / "FrontlinePlayerController.h").read_text(encoding="utf-8")
        cls.controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")
        cls.hud = (SOURCE / "FrontlineHUD.cpp").read_text(encoding="utf-8")
        cls.save_h = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        cls.save = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")

    def test_unit_route_queue_is_bounded_and_starts_or_appends(self):
        self.assertIn("bool QueueMoveWaypoint(const FVector& Destination)", self.unit_h)
        self.assertIn("MaximumQueuedMoveWaypoints = 8", self.unit_h)
        start = self.unit.index("bool AFrontlineUnit::QueueMoveWaypoint")
        end = self.unit.index("void AFrontlineUnit::RestoreQueuedMoveWaypoints", start)
        queue = self.unit[start:end]
        self.assertIn("!IsOperational()", queue)
        self.assertIn("MovementDomain == EFrontlineMovementDomain::Naval", queue)
        self.assertIn("QueuedMoveWaypoints.Num() >= MaximumQueuedMoveWaypoints", queue)
        self.assertIn("IssueMoveOrder(Destination)", queue)
        self.assertIn("QueuedMoveWaypoints.Add", queue)

    def test_ground_and_air_movement_advance_route_points(self):
        self.assertGreaterEqual(self.unit.count("AdvanceQueuedMoveWaypoint()"), 3)
        tick_start = self.unit.index("void AFrontlineUnit::Tick(")
        air_start = self.unit.index("void AFrontlineUnit::TickAirMovement")
        tick = self.unit[tick_start:air_start]
        air = self.unit[air_start:self.unit.index("int32 AFrontlineUnit::CalculateVeterancyRank", air_start)]
        self.assertIn("AdvanceQueuedMoveWaypoint()", tick)
        self.assertIn("AdvanceQueuedMoveWaypoint()", air)
        self.assertIn("EFrontlineAirMovementState::Cruising", air)
        self.assertIn("EFrontlineAirMovementState::Landing", air)

    def test_conflicting_commands_cancel_queued_routes(self):
        attack_start = self.unit.index("void AFrontlineUnit::IssueAttackOrder")
        repair_start = self.unit.index("void AFrontlineUnit::IssueRepairOrder", attack_start)
        repair_end = self.unit.index("void AFrontlineUnit::SetFriendly", repair_start)
        attack = self.unit[attack_start:repair_start]
        repair = self.unit[repair_start:repair_end]
        stop_start = self.unit.index("void AFrontlineUnit::StopMovement")
        stop_end = self.unit.index("void AFrontlineUnit::RestorePersistentOrder", stop_start)
        stop = self.unit[stop_start:stop_end]
        hold_start = self.unit.index("void AFrontlineUnit::HoldPosition")
        hold_end = self.unit.index("void AFrontlineUnit::SetSelected", hold_start)
        hold = self.unit[hold_start:hold_end]
        for block in (attack, repair, stop, hold):
            self.assertIn("QueuedMoveWaypoints.Reset()", block)

    def test_desktop_shift_and_android_route_toggle_share_group_orders(self):
        self.assertIn("TryToggleWaypointModeAtScreenPosition", self.controller_h)
        self.assertIn("bool bWaypointModeActive = false", self.controller_h)
        self.assertIn("IsInputKeyDown(EKeys::LeftShift)", self.controller)
        self.assertIn("IsInputKeyDown(EKeys::RightShift)", self.controller)
        self.assertIn("HandleWorldCommandAtScreenPosition(ReleasePosition, bQueueWaypoint)", self.controller)
        self.assertIn("HandleWorldCommandAtScreenPosition(ScreenPosition, bWaypointModeActive)", self.controller)
        command_start = self.controller.index("void AFrontlinePlayerController::HandleWorldCommandAtScreenPosition")
        command_end = self.controller.index("bool AFrontlinePlayerController::ResolveGroundPoint", command_start)
        command = self.controller[command_start:command_end]
        self.assertIn("for (int32 Index = 0; Index < UnitCount; ++Index)", command)
        self.assertIn("Unit->QueueMoveWaypoint(UnitDestination)", command)
        self.assertIn("Unit->IssueMoveOrder(UnitDestination)", command)

    def test_route_preview_and_save_v13_preserves_v12_routes(self):
        self.assertIn("GetSelectedRoutePreviewPoints", self.controller_h)
        self.assertIn("GetSelectedRoutePreviewPoints(RoutePreview)", self.hud)
        self.assertIn("AppendRoutePreviewPoints(OutPoints)", self.controller)
        self.assertIn("MovePathPoints[Index]", self.unit)
        self.assertIn("MovePathIndex", self.unit)
        self.assertIn("QueuedMoveWaypoints", self.unit)
        self.assertIn("FCanvasLineItem RouteLine", self.hud)
        self.assertIn('TEXT("ROUTE")', self.hud)
        self.assertIn("CurrentSaveVersion = 19", self.save_h)
        self.assertIn("SaveData->SaveVersion >= 13", self.save)
        self.assertIn("TArray<FVector> QueuedMoveWaypoints", self.save_h)
        self.assertIn("Record.QueuedMoveWaypoints = Unit->GetQueuedMoveWaypoints()", self.save)
        self.assertIn("RestoreQueuedMoveWaypoints(Record.QueuedMoveWaypoints)", self.save)
        self.assertIn("SaveData->SaveVersion >= 12", self.save)


if __name__ == "__main__":
    unittest.main()
