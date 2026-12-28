from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class RTSMutualFogContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fog_h = (SOURCE / "FrontlineFogSubsystem.h").read_text(encoding="utf-8")
        cls.fog = (SOURCE / "FrontlineFogSubsystem.cpp").read_text(encoding="utf-8")
        cls.unit_h = (SOURCE / "FrontlineUnit.h").read_text(encoding="utf-8")
        cls.unit = (SOURCE / "FrontlineUnit.cpp").read_text(encoding="utf-8")
        cls.controller = (SOURCE / "FrontlinePlayerController.cpp").read_text(encoding="utf-8")
        cls.rival = (SOURCE / "FrontlineRivalDirectorSubsystem.cpp").read_text(encoding="utf-8")
        cls.rival_h = (SOURCE / "FrontlineRivalDirectorSubsystem.h").read_text(encoding="utf-8")
        cls.save_h = (SOURCE / "FrontlineSaveGame.h").read_text(encoding="utf-8")

    def test_player_and_rival_have_separate_current_visibility(self):
        self.assertIn("IsWorldLocationVisibleToRival", self.fog_h)
        self.assertIn("TArray<uint8> RivalVisibleCells", self.fog_h)
        self.assertIn("RivalVisibleCells.Init(0, GridWidth * GridWidth)", self.fog)
        self.assertIn("return RivalVisibleCells.IsValidIndex(Index) && RivalVisibleCells[Index] != 0", self.fog)
        self.assertIn("bForRivalTeam ? RivalVisibleCells : VisibleCells", self.fog)
        self.assertIn("TeamVisibleCells[Index] = 1", self.fog)

    def test_each_team_vision_comes_from_its_own_units_buildings_and_relays(self):
        recalc_start = self.fog.index("void UFrontlineFogSubsystem::RecalculateVisibility")
        recalc = self.fog[recalc_start:]
        self.assertIn("const bool bRivalTeam = !Unit->IsFriendly()", recalc)
        self.assertIn("const bool bRivalTeam = !Building->IsFriendly()", recalc)
        self.assertIn("EFrontlineRelayOwner::Friendly", recalc)
        self.assertIn("EFrontlineRelayOwner::Rival", recalc)
        self.assertIn("RevealCircle(Relay->GetActorLocation(), 2100.0f, false, Relay, IgnoredActors)", recalc)
        self.assertIn("RevealCircle(Relay->GetActorLocation(), 2100.0f, true, Relay, IgnoredActors)", recalc)

    def test_rival_visibility_is_rebuilt_from_live_sensors_not_persisted(self):
        restore_start = self.fog.index("void UFrontlineFogSubsystem::RestoreDiscoveredCells")
        reveal_start = self.fog.index("void UFrontlineFogSubsystem::RevealCircle", restore_start)
        restore = self.fog[restore_start:reveal_start]
        self.assertIn("RivalVisibleCells.Init(0, CellCount)", restore)
        self.assertNotIn("RivalVisibleCells", self.save_h)
        self.assertIn("RivalVisibleCells.Init(0, GridWidth * GridWidth)", self.fog)
        self.assertIn("RecalculateVisibility()", self.fog)

    def test_terrain_and_static_buildings_can_occlude_sensor_cells(self):
        self.assertIn("const FVector Start = WorldLocation + FVector(0.0f, 0.0f, 120.0f)", self.fog)
        self.assertIn("const FVector End = CellCenter + FVector(0.0f, 0.0f, 120.0f)", self.fog)
        self.assertIn("LineTraceSingleByChannel", self.fog)
        self.assertIn("ECC_Visibility", self.fog)
        self.assertIn("Hit.ImpactPoint", self.fog)
        self.assertIn("TargetCellTolerance", self.fog)
        self.assertIn("QueryParams.AddIgnoredActor(Observer)", self.fog)
        self.assertIn("IgnoredActors.Add(*It)", self.fog)
        self.assertIn("for (TActorIterator<AFrontlineUnit> It(GetWorld())", self.fog)
        self.assertIn("for (TActorIterator<AFrontlineRelayBeacon> It(GetWorld())", self.fog)
        # Repeated sensor overlaps do not retrace a cell already visible to that team.
        self.assertIn("TeamVisibleCells[Index] != 0", self.fog)

    def test_rival_ai_collects_only_contacts_inside_its_current_vision(self):
        start = self.rival.index("// Only collect player contacts currently revealed to rival sensors.")
        end = self.rival.index("if (RivalUnits.IsEmpty())", start)
        contacts = self.rival[start:end]
        self.assertIn("Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation())", contacts)
        self.assertIn("VisiblePlayerContacts.Add(Contact)", contacts)
        self.assertIn("Contact->IsFriendly()", contacts)
        self.assertIn("Contact->IsOperational()", contacts)

    def test_rival_response_respects_unit_roles_and_air_counter(self):
        start = self.rival.index("// A combat unit may respond to a nearby player contact")
        end = self.rival.index("// Remaining units choose the nearest neutral or friendly Relay", start)
        response = self.rival[start:end]
        self.assertIn("VisiblePlayerContacts", response)
        self.assertIn("Unit->GetMovementDomain() == EFrontlineMovementDomain::Air", response)
        self.assertIn("EFrontlineUnitRole::Surveyor", response)
        self.assertIn("EFrontlineUnitRole::Engineer", response)
        self.assertIn("EFrontlineUnitRole::Skyguard", response)
        self.assertIn("Unit->IssueAttackOrder(BestContact)", response)
        self.assertIn("UnitsAlreadyAssigned.Add(Unit)", response)

    def test_last_known_memory_is_temporary_and_uses_only_stored_location(self):
        self.assertIn("TMap<TWeakObjectPtr<AActor>, FFrontlineRivalContactMemory> LastKnownContacts", self.rival_h)
        self.assertIn("LastKnownContactMemorySeconds = 8.0f", self.rival_h)
        self.assertIn("LastKnownContactSearchRange = 9000.0f", self.rival_h)
        self.assertIn("LastKnownContactAgePenalty = 220.0f", self.rival_h)
        self.assertIn("Memory.LastKnownLocation = Contact->GetActorLocation()", self.rival)
        self.assertIn("Memory.LastSeenTimeSeconds = CurrentTimeSeconds", self.rival)
        self.assertIn("CurrentTimeSeconds - It.Value().LastSeenTimeSeconds > LastKnownContactMemorySeconds", self.rival)
        self.assertIn("It.RemoveCurrent()", self.rival)
        start = self.rival.index("// A unit may briefly search the last location")
        end = self.rival.index("// Remaining units choose the nearest neutral or friendly Relay", start)
        memory_search = self.rival[start:end]
        self.assertIn("CurrentlyVisibleContacts.Contains(ContactKey)", memory_search)
        self.assertIn("BestMemory->LastKnownLocation", memory_search)
        self.assertIn("Unit->IssueMoveOrder(BestMemory->LastKnownLocation)", memory_search)
        self.assertNotIn("BestMemoryKey->GetActorLocation()", memory_search)
        self.assertNotIn("ContactKey->GetActorLocation()", memory_search)
        self.assertNotIn("BestMemoryKey->GetActorLocation()", memory_search)
        self.assertNotIn("ContactKey.Get()->GetActorLocation()", memory_search)
        self.assertNotIn("LastKnownContacts", self.save_h)

    def test_attack_orders_require_the_attacker_team_current_visibility(self):
        start = self.unit.index("void AFrontlineUnit::IssueAttackOrder")
        end = self.unit.index("void AFrontlineUnit::IssueRepairOrder", start)
        attack_order = self.unit[start:end]
        self.assertIn("IsWorldLocationVisible(Target->GetActorLocation())", attack_order)
        self.assertIn("IsWorldLocationVisibleToRival(Target->GetActorLocation())", attack_order)
        self.assertIn("if (!bTargetVisible)", attack_order)
        self.assertLess(attack_order.index("if (!bTargetVisible)"), attack_order.index("CurrentOrderTarget = Target"))

    def test_hidden_collision_hit_cannot_be_used_as_attack_or_move_destination(self):
        start = self.controller.index("void AFrontlinePlayerController::HandleWorldCommandAtScreenPosition")
        end = self.controller.index("bool AFrontlinePlayerController::ResolveGroundPoint", start)
        command = self.controller[start:end]
        self.assertIn("Fog->IsWorldLocationVisible(TargetUnit->GetActorLocation())", command)
        self.assertIn("Fog->IsWorldLocationVisible(TargetBuilding->GetActorLocation())", command)
        self.assertIn("// Hidden actors may still participate in collision queries", command)
        self.assertIn("return;", command)

    def test_both_teams_abandon_direct_attack_when_contact_leaves_vision(self):
        self.assertIn("AActor* GetCurrentOrderTarget() const", self.unit_h)
        start = self.unit.index("// Both teams stop a direct attack")
        end = self.unit.index("const FVector ToTarget", start)
        visibility_guard = self.unit[start:end]
        self.assertIn("bTargetIsOpposingContact", visibility_guard)
        self.assertIn("Fog->IsWorldLocationVisible(Target->GetActorLocation())", visibility_guard)
        self.assertIn("Fog->IsWorldLocationVisibleToRival(Target->GetActorLocation())", visibility_guard)
        self.assertIn("? Fog->IsWorldLocationVisible(Target->GetActorLocation())", visibility_guard)
        self.assertIn("StopMovement()", visibility_guard)
        self.assertIn("CurrentOrderTarget.Reset()", visibility_guard)


if __name__ == "__main__":
    unittest.main()
