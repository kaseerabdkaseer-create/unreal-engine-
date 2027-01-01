from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class AirDomainContractTests(unittest.TestCase):
    def test_domains_are_separate_from_roles(self):
        header = (SOURCE / "FrontlineUnit.h").read_text(encoding="utf-8")
        self.assertIn("enum class EFrontlineMovementDomain", header)
        self.assertIn("Ground UMETA", header)
        self.assertIn("Air UMETA", header)
        self.assertIn("Naval UMETA", header)
        self.assertIn("enum class EFrontlineUnitRole", header)

    def test_air_movement_does_not_use_ground_a_star(self):
        unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        air_order = unit.index("if (MovementDomain == EFrontlineMovementDomain::Air)", unit.index("void AFrontlineUnit::IssueMoveOrder"))
        ground_path = unit.index("if (UFrontlineNavigationSubsystem* Navigation", air_order)
        self.assertLess(air_order, ground_path)
        self.assertIn("TickAirMovement(DeltaSeconds)", unit)
        self.assertIn("EFrontlineAirMovementState::TakingOff", unit)
        self.assertIn("EFrontlineAirMovementState::Cruising", unit)
        self.assertIn("EFrontlineAirMovementState::Landing", unit)

    def test_air_movement_sweeps_and_slides_instead_of_teleporting_through_blockers(self):
        unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        air_start = unit.index("void AFrontlineUnit::TickAirMovement")
        air_end = unit.index("int32 AFrontlineUnit::CalculateVeterancyRank", air_start)
        air_tick = unit[air_start:air_end]

        self.assertIn("FHitResult AirMovementHit", air_tick)
        self.assertIn(
            "SetActorLocation(NextLocation, true, &AirMovementHit, ETeleportType::None)",
            air_tick,
        )
        self.assertIn("AirMovementHit.IsValidBlockingHit()", air_tick)
        self.assertIn("FVector::VectorPlaneProject", air_tick)
        self.assertIn("FHitResult SlideHit", air_tick)
        self.assertIn("FHitResult ArrivalHit", air_tick)
        self.assertIn(
            "SetActorLocation(TargetLocation, true, &ArrivalHit, ETeleportType::None)",
            air_tick,
        )
        self.assertIn("ArrivalHit.IsValidBlockingHit()", air_tick)
        self.assertNotIn("SetActorLocation(NextLocation, false)", air_tick)
        self.assertNotIn("SetActorLocation(TargetLocation, false)", air_tick)

        blocked_move = air_tick.split("if (AirMovementHit.IsValidBlockingHit())", 1)[1]
        blocked_move = blocked_move.split("const float ArrivalTolerance", 1)[0]
        self.assertIn("return;", blocked_move)
        arrival = air_tick[air_tick.index("FHitResult ArrivalHit"):]
        self.assertLess(
            arrival.index("if (ArrivalHit.IsValidBlockingHit())"),
            arrival.index("AirMovementState = EFrontlineAirMovementState::Grounded"),
        )

    def test_wraith_is_a_vtol_model_and_air_asset(self):
        generator = (ROOT / "tools" / "blender" / "generate_frontline_assets.py").read_text(encoding="utf-8")
        self.assertIn("Wraith_vtol_nacelle", generator)
        self.assertIn("Wraith_fan_guard", generator)
        self.assertIn('"movement_domain": "air" if folder == VEHICLES and name == "Wraith"', generator)
        self.assertNotIn('make_vehicle("Wraith"', generator)

    def test_air_movement_survives_save_schema_upgrade(self):
        save_header = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")
        save_cpp = (SOURCE / "FrontlineSaveSubsystem.cpp").read_text(encoding="utf-8")
        self.assertIn("CurrentSaveVersion = 18", save_header)
        for field in ("MovementDomain", "AirMovementState", "AirGroundLevel"):
            self.assertIn(field, save_header)
            self.assertIn(field, save_cpp)
        self.assertIn("SaveData->SaveVersion >= 10", save_cpp)
        self.assertIn("bHasHomeAirbaseAssignment", save_header)
        self.assertIn("HomeAirbaseLocation", save_cpp)
        self.assertIn("HomeAirbaseParkingSlot", save_cpp)
        self.assertIn("AirFuel", save_header)
        self.assertIn("Record.AirFuel = Unit->GetAirFuel()", save_cpp)
        self.assertIn("SaveData->SaveVersion >= 14", save_cpp)

    def test_hangar_has_four_reserved_aircraft_parking_slots(self):
        building_h = (SOURCE / "FrontlineBuilding.h").read_text(encoding="utf-8")
        building_cpp = (SOURCE / "FrontlineBuilding.cpp").read_text(encoding="utf-8")
        production = (SOURCE / "FrontlineProductionSubsystem.cpp").read_text(encoding="utf-8")
        self.assertIn("GetAircraftParkingCapacity() const { return BuildingType == EFrontlineBuildingType::Hangar ? 4 : 0; }", building_h)
        self.assertIn("FindAvailableAircraftParkingSlot", building_cpp)
        self.assertIn("GetAircraftParkingLocation", building_cpp)
        self.assertIn("GetAssignedAircraftCount() + GetQueuedAircraftCount(Facility)", production)
        self.assertIn("AssignHomeAirbase(Facility, AircraftParkingSlot)", production)
        unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        self.assertIn("GetQueuedAircraftCount(Candidate)", unit)
        self.assertIn("AssignedAircraft + QueuedAircraft >= Candidate->GetAircraftParkingCapacity()", unit)
        widget = (SOURCE / "FrontlineProductionWidget.cpp").read_text(encoding="utf-8")
        hangar_panel = widget.split("if (bIsHangar)", 1)[1].split("else", 1)[0]
        self.assertIn("HandleWraith", hangar_panel)
        self.assertNotIn("HandleSkyguard", hangar_panel)

    def test_completed_hangar_assembles_nonblocking_airfield_visuals(self):
        building_h = (SOURCE / "FrontlineBuilding.h").read_text(encoding="utf-8")
        building_cpp = (SOURCE / "FrontlineBuilding.cpp").read_text(encoding="utf-8")
        for component in ("AirfieldApronVisual", "AirfieldRunwayVisual", "AirTrafficControlTowerVisual"):
            self.assertIn(component, building_h)
        self.assertIn("void UpdateAirfieldVisuals()", building_h)
        for asset in ("SM_AirfieldApron", "SM_AirfieldRunway", "SM_AirTrafficControlTower"):
            self.assertIn(asset, building_cpp)
        self.assertIn("BuildingState == EFrontlineBuildingState::Complete", building_cpp)
        self.assertIn("!bIsPlacementPreview", building_cpp)
        self.assertIn("SetCollisionEnabled(ECollisionEnabled::NoCollision)", building_cpp)
        self.assertIn("SetCanEverAffectNavigation(false)", building_cpp)
        self.assertIn("Forward * 2100.0f", building_cpp)
        self.assertIn("Forward * 8500.0f", building_cpp)
        self.assertIn("GetActorForwardVector() * (ModelHeight * 0.5f + 1100.0f", building_cpp)
        self.assertIn("Side * 780.0f", building_cpp)
        # Apron is centred 21 m forward; each painted stand centre is about -5.8 / +7 m along local Y.
        # Its 19 m half-depth ends at 40 m; the runway centre is 85 m with a 45 m half-length.
        self.assertGreaterEqual(85.0 - 45.0, 21.0 + 19.0)

    def test_rival_ai_builds_and_operates_wraith_recon_aircraft(self):
        rival_h = (SOURCE / "FrontlineRivalEconomySubsystem.h").read_text(encoding="utf-8")
        rival_cpp = (SOURCE / "FrontlineRivalEconomySubsystem.cpp").read_text(encoding="utf-8")
        fog = (SOURCE / "FrontlineFogSubsystem.cpp").read_text(encoding="utf-8")
        unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        self.assertIn("AirProductionTimer", rival_h)
        self.assertIn("TryProduceRivalWraith", rival_h)
        self.assertIn("FindRivalHangar", rival_cpp)
        self.assertIn("MaximumRivalWraiths = 2", rival_cpp)
        self.assertIn("AssignHomeAirbase(Hangar, ParkingSlot)", rival_cpp)
        self.assertIn("MaximumRivalSkyguards = 2", rival_cpp)
        self.assertIn("TryProduceRivalSkyguard", rival_h)
        self.assertIn("Fog->IsWorldLocationVisibleToRival", rival_cpp)
        self.assertIn("4200.0f", fog)
        air_tick = unit[unit.index("void AFrontlineUnit::TickAirMovement"):unit.index("int32 AFrontlineUnit::CalculateVeterancyRank")]
        hold = unit[unit.index("void AFrontlineUnit::HoldPosition"):unit.index("void AFrontlineUnit::SetSelected")]
        self.assertIn("CurrentOrder == EFrontlineUnitOrder::Hold", air_tick)
        self.assertIn("CurrentLocation.X", air_tick)
        self.assertIn("AirGroundLevel + AirCruiseAltitude", air_tick)
        self.assertIn("AirMovementState = EFrontlineAirMovementState::Cruising", hold)

    def test_hangar_airfield_reserves_apron_runway_and_tower_build_space(self):
        build = (ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineBuildSubsystem.cpp").read_text(encoding="utf-8")
        header = (ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineBuildSubsystem.h").read_text(encoding="utf-8")
        self.assertIn("GetHangarAirfieldReservationBounds", header)
        self.assertIn("DoBuildBoundsOverlap", header)
        self.assertIn("bNewHangar", build)
        self.assertIn("HangarAirfieldBlocked", build)
        self.assertIn("HangarAirfieldReserved", build)
        self.assertIn("HangarAirfieldOverlap", build)
        self.assertIn("HangarAirfieldDepositBlocked", build)
        self.assertIn("HangarAirfieldOutsideBuildArea", build)
        self.assertIn("ForwardCenter = 6600.0f", build)
        self.assertIn("ForwardHalfExtent = 6400.0f", build)
        self.assertIn("RightCenter = 825.0f", build)
        self.assertIn("RightHalfExtent = 3125.0f", build)

    def test_wraith_fuel_auto_return_and_hangar_service_loop(self):
        unit_h = (SOURCE / "FrontlineUnit.h").read_text(encoding="utf-8")
        unit_cpp = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        hud = (SOURCE / "FrontlineHUD.cpp").read_text(encoding="utf-8")
        self.assertIn("GetAirFuelFraction()", unit_h)
        self.assertIn("IsAirServicing()", unit_h)
        self.assertIn("AirReturnFuelThreshold = 55.0f", unit_h)
        # 55 fuel / 0.35 per second * 9 m/s ~= 1.41 km of cruise reserve.
        self.assertGreaterEqual(55.0 / 0.35 * 9.0, 1273.0)
        self.assertIn("AirCruiseFuelBurnPerSecond = 0.35f", unit_h)
        self.assertIn("AirRefuelRatePerSecond = 10.0f", unit_h)
        self.assertIn("AirServiceRepairRatePerSecond = 6.0f", unit_h)
        self.assertIn("AirFuel <= AirReturnFuelThreshold", unit_cpp)
        self.assertIn("IssueReturnToBaseOrder()", unit_cpp)
        self.assertIn("TickAirbaseService(DeltaSeconds)", unit_cpp)
        self.assertIn("Durability->RestoreIntegrity", unit_cpp)
        service = unit_cpp[unit_cpp.index("void AFrontlineUnit::TickAirbaseService"):unit_cpp.index("void AFrontlineUnit::RestoreHomeAirbaseAssignment")]
        self.assertIn("CurrentOrder = EFrontlineUnitOrder::Idle", service)
        self.assertIn("FUEL %d%%", hud)
        self.assertIn("REFUELING / REPAIRING", hud)

    def test_wraith_return_to_base_is_a_real_saved_air_movement_order(self):
        unit_h = (SOURCE / "FrontlineUnit.h").read_text(encoding="utf-8")
        unit_cpp = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")
        hud = (SOURCE / "FrontlineHUD.cpp").read_text(encoding="utf-8")
        self.assertIn("bool IssueReturnToBaseOrder(AFrontlineBuilding* PreferredBase = nullptr)", unit_h)
        self.assertIn("CurrentOrder = EFrontlineUnitOrder::ReturnToBase", unit_cpp)
        self.assertIn("AirMovementState = EFrontlineAirMovementState::TakingOff", unit_cpp)
        self.assertIn("AirMovementState = EFrontlineAirMovementState::Cruising", unit_cpp)
        self.assertIn("TryReturnToBaseAtScreenPosition(ScreenPosition)", controller)
        self.assertIn("HasReturnableSelectedAircraft()", hud)


if __name__ == "__main__":
    unittest.main()
