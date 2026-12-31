#include "FrontlineRivalDirectorSubsystem.h"

#include "FrontlineRelayBeacon.h"
#include "FrontlineFogSubsystem.h"
#include "FrontlineBuilding.h"
#include "FrontlineUnit.h"

#include "Engine/World.h"
#include "EngineUtils.h"

TStatId UFrontlineRivalDirectorSubsystem::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UFrontlineRivalDirectorSubsystem, STATGROUP_Tickables);
}

void UFrontlineRivalDirectorSubsystem::RequestImmediateReplan()
{
    bPlanRequested = true;
}

void UFrontlineRivalDirectorSubsystem::Tick(const float DeltaTime)
{
    if (DeltaTime <= 0.0f || !GetWorld())
    {
        return;
    }

    AccumulatedTime += DeltaTime;
    if (bPlanRequested || AccumulatedTime >= FMath::Max(0.5f, ReplanIntervalSeconds))
    {
        AccumulatedTime = 0.0f;
        bPlanRequested = false;
        ReplanRivalObjectives();
    }
}

void UFrontlineRivalDirectorSubsystem::ReplanRivalObjectives()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    TArray<AFrontlineUnit*> RivalUnits;
    TArray<AFrontlineRelayBeacon*> Relays;
    TArray<AActor*> VisiblePlayerContacts;
    TSet<TWeakObjectPtr<AActor>> CurrentlyVisibleContacts;
    const UFrontlineFogSubsystem* Fog = World->GetSubsystem<UFrontlineFogSubsystem>();
    const float CurrentTimeSeconds = World->GetTimeSeconds();

    for (TActorIterator<AFrontlineUnit> It(World); It; ++It)
    {
        AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && Unit->IsOperational() && !Unit->IsFriendly())
        {
            RivalUnits.Add(Unit);
        }
    }

    for (TActorIterator<AFrontlineRelayBeacon> It(World); It; ++It)
    {
        AFrontlineRelayBeacon* Relay = *It;
        if (IsValid(Relay))
        {
            Relays.Add(Relay);
        }
    }

    int32 PlayerOwnedRelayCount = 0;
    int32 RivalOwnedRelayCount = 0;
    for (const AFrontlineRelayBeacon* Relay : Relays)
    {
        if (!IsValid(Relay))
        {
            continue;
        }
        if (Relay->GetOwnerTeam() == EFrontlineRelayOwner::Friendly)
        {
            ++PlayerOwnedRelayCount;
        }
        else if (Relay->GetOwnerTeam() == EFrontlineRelayOwner::Rival)
        {
            ++RivalOwnedRelayCount;
        }
    }
    const bool bEmergencyRelayRecapture =
        PlayerOwnedRelayCount >= 2 && RivalOwnedRelayCount < 2;

    // Only collect player contacts currently revealed to rival sensors.
    // Hidden player units/buildings are deliberately not exposed to this planner.
    if (Fog)
    {
        for (TActorIterator<AFrontlineUnit> It(World); It; ++It)
        {
            AFrontlineUnit* Contact = *It;
            if (IsValid(Contact) && Contact->IsFriendly() && Contact->IsOperational() &&
                Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation()))
            {
                VisiblePlayerContacts.Add(Contact);
            }
        }

        for (TActorIterator<AFrontlineBuilding> It(World); It; ++It)
        {
            AFrontlineBuilding* Contact = *It;
            if (IsValid(Contact) && Contact->IsFriendly() && Contact->IsOperational() &&
                Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation()))
            {
                VisiblePlayerContacts.Add(Contact);
            }
        }
    }

    // Refresh memory only from contacts actually visible at this update.
    for (AActor* Contact : VisiblePlayerContacts)
    {
        if (!IsValid(Contact))
        {
            continue;
        }

        const TWeakObjectPtr<AActor> ContactKey(Contact);
        CurrentlyVisibleContacts.Add(ContactKey);
        FFrontlineRivalContactMemory& Memory = LastKnownContacts.FindOrAdd(ContactKey);
        Memory.LastKnownLocation = Contact->GetActorLocation();
        Memory.LastSeenTimeSeconds = CurrentTimeSeconds;
        Memory.bWasBuilding = Cast<AFrontlineBuilding>(Contact) != nullptr;
        if (const AFrontlineUnit* ContactUnit = Cast<AFrontlineUnit>(Contact))
        {
            Memory.bWasAirUnit = ContactUnit->GetMovementDomain() == EFrontlineMovementDomain::Air;
        }
        else
        {
            Memory.bWasAirUnit = false;
        }
    }

    // Expire destroyed contacts and stale memories. No live hidden transform is
    // read when using a retained memory; only LastKnownLocation is considered.
    for (auto It = LastKnownContacts.CreateIterator(); It; ++It)
    {
        if (!It.Key().IsValid() ||
            CurrentTimeSeconds - It.Value().LastSeenTimeSeconds > LastKnownContactMemorySeconds)
        {
            It.RemoveCurrent();
        }
    }

    if (RivalUnits.IsEmpty())
    {
        return;
    }

    // Track friendly/rival unit assignments this pass so a whole squad does not
    // stack on one exact point. A small offset is applied to each assigned slot.
    TMap<AFrontlineRelayBeacon*, int32> AssignedUnits;
    TSet<AFrontlineUnit*> UnitsAlreadyAssigned;

    // First keep one rival unit on each secured Relay, when available.
    for (AFrontlineRelayBeacon* Relay : Relays)
    {
        if (!IsValid(Relay) || Relay->GetOwnerTeam() != EFrontlineRelayOwner::Rival || Relay->IsContested())
        {
            continue;
        }

        AFrontlineUnit* ClosestUnit = nullptr;
        float BestDistanceSquared = TNumericLimits<float>::Max();

        for (AFrontlineUnit* Unit : RivalUnits)
        {
            if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit) ||
                Unit->GetUnitRole() == EFrontlineUnitRole::Aegis ||
                Unit->GetUnitRole() == EFrontlineUnitRole::Skyguard)
            {
                continue;
            }

            const float DistanceSquared = FVector::DistSquared2D(
                Unit->GetActorLocation(),
                Relay->GetActorLocation());

            if (DistanceSquared < BestDistanceSquared)
            {
                BestDistanceSquared = DistanceSquared;
                ClosestUnit = Unit;
            }
        }

        if (IsValid(ClosestUnit))
        {
            const float HoldRadius = Relay->GetCaptureRadius() * 0.75f;
            if (FVector::Dist2D(ClosestUnit->GetActorLocation(), Relay->GetActorLocation()) <= HoldRadius)
            {
                if (ClosestUnit->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
                {
                    ClosestUnit->HoldPosition();
                }
                UnitsAlreadyAssigned.Add(ClosestUnit);
                AssignedUnits.Add(Relay, 1);
            }
        }
    }

    // A combat unit may respond to a nearby player contact only while that
    // contact is inside current rival vision. Surveyors/Engineers keep their
    // logistics/support jobs; Wraith remains a non-attacking reconnaissance craft.
    constexpr float ContactResponseRange = 4200.0f;
    for (AFrontlineUnit* Unit : RivalUnits)
    {
        if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit) ||
            Unit->GetMovementDomain() == EFrontlineMovementDomain::Air ||
            Unit->GetUnitRole() == EFrontlineUnitRole::Surveyor ||
            Unit->GetUnitRole() == EFrontlineUnitRole::Engineer ||
            Unit->GetUnitRole() == EFrontlineUnitRole::Aegis)
        {
            continue;
        }

        AActor* BestContact = nullptr;
        float BestContactScore = ContactResponseRange;
        for (AActor* Contact : VisiblePlayerContacts)
        {
            if (!IsValid(Contact))
            {
                continue;
            }

            const AFrontlineUnit* ContactUnit = Cast<AFrontlineUnit>(Contact);
            const bool bContactIsAirUnit = ContactUnit &&
                ContactUnit->GetMovementDomain() == EFrontlineMovementDomain::Air;
            if (bContactIsAirUnit && Unit->GetUnitRole() != EFrontlineUnitRole::Skyguard)
            {
                continue;
            }
            if (Unit->GetUnitRole() == EFrontlineUnitRole::Skyguard && !bContactIsAirUnit)
            {
                continue;
            }

            const bool bContactIsBuilding = Cast<AFrontlineBuilding>(Contact) != nullptr;
            const float Distance = FVector::Dist2D(
                Unit->GetActorLocation(),
                Contact->GetActorLocation());
            float ContactTypePenalty = 0.0f;
            if (Unit->GetUnitRole() == EFrontlineUnitRole::Bulwark)
            {
                ContactTypePenalty = bContactIsBuilding ? 0.0f : 900.0f;
            }
            else
            {
                ContactTypePenalty = bContactIsBuilding ? 900.0f : 0.0f;
            }
            const float Score = Distance + ContactTypePenalty;
            if (Score < BestContactScore)
            {
                BestContactScore = Score;
                BestContact = Contact;
            }
        }

        if (IsValid(BestContact))
        {
            if (Unit->GetCurrentOrder() != EFrontlineUnitOrder::AttackTarget ||
                Unit->GetCurrentOrderTarget() != BestContact)
            {
                Unit->IssueAttackOrder(BestContact);
            }

            if (Unit->GetCurrentOrder() == EFrontlineUnitOrder::AttackTarget &&
                Unit->GetCurrentOrderTarget() == BestContact)
            {
                UnitsAlreadyAssigned.Add(Unit);
            }
        }
    }

    // Aegis stays with a nearby frontline ally so its local support field
    // protects the units contesting or defending the current objective.
    for (AFrontlineUnit* SupportUnit : RivalUnits)
    {
        if (!IsValid(SupportUnit) || UnitsAlreadyAssigned.Contains(SupportUnit) ||
            SupportUnit->GetUnitRole() != EFrontlineUnitRole::Aegis)
        {
            continue;
        }

        AFrontlineUnit* BestEscortTarget = nullptr;
        float BestEscortScore = TNumericLimits<float>::Max();
        for (AFrontlineUnit* Ally : RivalUnits)
        {
            if (!IsValid(Ally) || Ally == SupportUnit ||
                Ally->GetMovementDomain() != EFrontlineMovementDomain::Ground ||
                Ally->GetUnitRole() == EFrontlineUnitRole::Surveyor ||
                Ally->GetUnitRole() == EFrontlineUnitRole::Engineer ||
                Ally->GetUnitRole() == EFrontlineUnitRole::Aegis)
            {
                continue;
            }

            const float Distance = FVector::Dist2D(
                SupportUnit->GetActorLocation(), Ally->GetActorLocation());
            if (Distance > 7000.0f)
            {
                continue;
            }

            const float IntegrityFraction = Ally->GetMaximumIntegrity() > 0.0f
                ? FMath::Clamp(Ally->GetCurrentIntegrity() / Ally->GetMaximumIntegrity(), 0.0f, 1.0f)
                : 1.0f;
            const float CombatOrderBonus =
                Ally->GetCurrentOrder() == EFrontlineUnitOrder::AttackTarget ? 700.0f : 0.0f;
            const float Score = Distance + IntegrityFraction * 1100.0f - CombatOrderBonus;
            if (Score < BestEscortScore)
            {
                BestEscortScore = Score;
                BestEscortTarget = Ally;
            }
        }

        if (!IsValid(BestEscortTarget))
        {
            continue;
        }

        FVector EscortOffset =
            (SupportUnit->GetActorLocation() - BestEscortTarget->GetActorLocation()).GetSafeNormal2D();
        if (EscortOffset.IsNearlyZero())
        {
            EscortOffset = FVector(0.0f, 1.0f, 0.0f);
        }
        const FVector DesiredEscortLocation =
            BestEscortTarget->GetActorLocation() + EscortOffset * 520.0f;
        const float EscortDistance = FVector::Dist2D(
            SupportUnit->GetActorLocation(), DesiredEscortLocation);

        if (EscortDistance <= 650.0f)
        {
            if (SupportUnit->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
            {
                SupportUnit->HoldPosition();
            }
        }
        else
        {
            const bool bAlreadyEscorting =
                SupportUnit->GetCurrentOrder() == EFrontlineUnitOrder::Move &&
                FVector::Dist2D(SupportUnit->GetMoveDestination(), DesiredEscortLocation) <= UnitArrivalBuffer;
            if (!bAlreadyEscorting)
            {
                SupportUnit->IssueMoveOrder(DesiredEscortLocation);
            }
        }
        UnitsAlreadyAssigned.Add(SupportUnit);
    }

    // A unit may briefly search the last location where a contact was seen.
    // This is a move to a stored point, never a chase using the hidden actor's
    // current transform. One rival unit is assigned to each memory per pass.
    TSet<TWeakObjectPtr<AActor>> MemoriesBeingSearched;
    for (AFrontlineUnit* Unit : RivalUnits)
    {
        if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit) ||
            Unit->GetMovementDomain() == EFrontlineMovementDomain::Air ||
            Unit->GetUnitRole() == EFrontlineUnitRole::Surveyor ||
            Unit->GetUnitRole() == EFrontlineUnitRole::Engineer ||
            Unit->GetUnitRole() == EFrontlineUnitRole::Aegis)
        {
            continue;
        }

        TWeakObjectPtr<AActor> BestMemoryKey;
        const FFrontlineRivalContactMemory* BestMemory = nullptr;
        float BestMemoryScore = TNumericLimits<float>::Max();

        for (const TPair<TWeakObjectPtr<AActor>, FFrontlineRivalContactMemory>& Entry : LastKnownContacts)
        {
            const TWeakObjectPtr<AActor>& ContactKey = Entry.Key;
            const FFrontlineRivalContactMemory& Memory = Entry.Value;
            if (!ContactKey.IsValid() || CurrentlyVisibleContacts.Contains(ContactKey) ||
                MemoriesBeingSearched.Contains(ContactKey) ||
                (Memory.bWasAirUnit && Unit->GetUnitRole() != EFrontlineUnitRole::Skyguard) ||
                (Unit->GetUnitRole() == EFrontlineUnitRole::Skyguard && !Memory.bWasAirUnit))
            {
                continue;
            }

            const float AgeSeconds = FMath::Max(0.0f, CurrentTimeSeconds - Memory.LastSeenTimeSeconds);
            if (AgeSeconds > LastKnownContactMemorySeconds)
            {
                continue;
            }

            const float Distance = FVector::Dist2D(Unit->GetActorLocation(), Memory.LastKnownLocation);
            if (Distance > LastKnownContactSearchRange)
            {
                continue;
            }

            const float TypePenalty = Memory.bWasBuilding ? 650.0f : 0.0f;
            const float Score = Distance + AgeSeconds * LastKnownContactAgePenalty + TypePenalty;
            if (Score < BestMemoryScore)
            {
                BestMemoryScore = Score;
                BestMemoryKey = ContactKey;
                BestMemory = &Memory;
            }
        }

        if (!BestMemory || !BestMemoryKey.IsValid())
        {
            continue;
        }

        const float DistanceToLastKnown = FVector::Dist2D(
            Unit->GetActorLocation(),
            BestMemory->LastKnownLocation);
        if (DistanceToLastKnown <= 900.0f)
        {
            if (Unit->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
            {
                Unit->HoldPosition();
            }
        }
        else
        {
            const bool bAlreadySearching =
                Unit->GetCurrentOrder() == EFrontlineUnitOrder::Move &&
                FVector::Dist2D(Unit->GetMoveDestination(), BestMemory->LastKnownLocation) <= UnitArrivalBuffer;
            if (!bAlreadySearching)
            {
                Unit->IssueMoveOrder(BestMemory->LastKnownLocation);
            }
        }

        MemoriesBeingSearched.Add(BestMemoryKey);
        UnitsAlreadyAssigned.Add(Unit);
    }

    // Skyguard is reserved for local air defence when no visible or remembered
    // aircraft needs interception. Prefer a nearby completed Hangar; fall back
    // to the Command Hub if the rival has no operational Hangar.
    TMap<AFrontlineBuilding*, int32> SkyguardGuardAssignments;
    for (AFrontlineUnit* Unit : RivalUnits)
    {
        if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit) ||
            Unit->GetUnitRole() != EFrontlineUnitRole::Skyguard)
        {
            continue;
        }

        AFrontlineBuilding* ClosestRivalHangar = nullptr;
        AFrontlineBuilding* ClosestRivalCommandHub = nullptr;
        float BestHangarDistanceSquared = TNumericLimits<float>::Max();
        float BestCommandHubDistanceSquared = TNumericLimits<float>::Max();

        for (TActorIterator<AFrontlineBuilding> It(World); It; ++It)
        {
            AFrontlineBuilding* Building = *It;
            if (!IsValid(Building) || Building->IsFriendly() ||
                !Building->IsOperational() || !Building->IsConstructionComplete())
            {
                continue;
            }

            const float DistanceSquared = FVector::DistSquared2D(
                Unit->GetActorLocation(), Building->GetActorLocation());
            if (Building->GetBuildingType() == EFrontlineBuildingType::Hangar &&
                DistanceSquared < BestHangarDistanceSquared)
            {
                BestHangarDistanceSquared = DistanceSquared;
                ClosestRivalHangar = Building;
            }
            else if (Building->GetBuildingType() == EFrontlineBuildingType::CommandHub &&
                DistanceSquared < BestCommandHubDistanceSquared)
            {
                BestCommandHubDistanceSquared = DistanceSquared;
                ClosestRivalCommandHub = Building;
            }
        }

        AFrontlineBuilding* GuardAnchor = IsValid(ClosestRivalHangar)
            ? ClosestRivalHangar
            : ClosestRivalCommandHub;
        if (!IsValid(GuardAnchor))
        {
            if (Unit->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
            {
                Unit->HoldPosition();
            }
            UnitsAlreadyAssigned.Add(Unit);
            continue;
        }

        const int32 GuardSlot = SkyguardGuardAssignments.FindOrAdd(GuardAnchor)++;
        const float AngleRadians = FMath::DegreesToRadians(
            static_cast<float>(GuardSlot % 4) * 90.0f);
        const FVector GuardDirection(
            FMath::Cos(AngleRadians),
            FMath::Sin(AngleRadians),
            0.0f);
        constexpr float SkyguardGuardRadius = 1650.0f;
        const FVector GuardLocation =
            GuardAnchor->GetActorLocation() + GuardDirection * SkyguardGuardRadius;

        const float ArrivalBuffer = FMath::Max(0.0f, UnitArrivalBuffer);
        if (FVector::DistSquared2D(Unit->GetActorLocation(), GuardLocation) <=
            FMath::Square(ArrivalBuffer))
        {
            if (Unit->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
            {
                Unit->HoldPosition();
            }
        }
        else
        {
            const bool bAlreadyGuarding =
                Unit->GetCurrentOrder() == EFrontlineUnitOrder::Move &&
                FVector::Dist2D(Unit->GetMoveDestination(), GuardLocation) <= ArrivalBuffer;
            if (!bAlreadyGuarding)
            {
                Unit->IssueMoveOrder(GuardLocation);
            }
        }

        UnitsAlreadyAssigned.Add(Unit);
    }

    // If the player is close to winning on Relay control, keep a reserve
    // unit near the rival Command Hub instead of sending every defender away.
    if (bEmergencyRelayRecapture && RivalUnits.Num() >= 5)
    {
        AFrontlineBuilding* RivalCommandHub = nullptr;
        for (TActorIterator<AFrontlineBuilding> It(World); It; ++It)
        {
            AFrontlineBuilding* Building = *It;
            if (IsValid(Building) && !Building->IsFriendly() &&
                Building->GetBuildingType() == EFrontlineBuildingType::CommandHub &&
                Building->IsOperational() && Building->IsConstructionComplete())
            {
                RivalCommandHub = Building;
                break;
            }
        }

        bool bVisibleThreatNearHub = false;
        if (IsValid(RivalCommandHub))
        {
            for (AActor* Contact : VisiblePlayerContacts)
            {
                if (IsValid(Contact) &&
                    FVector::Dist2D(Contact->GetActorLocation(), RivalCommandHub->GetActorLocation()) <= 5200.0f)
                {
                    bVisibleThreatNearHub = true;
                    break;
                }
            }
        }

        if (IsValid(RivalCommandHub) && !bVisibleThreatNearHub)
        {
            AFrontlineUnit* DefensiveReserve = nullptr;
            float BestReserveScore = TNumericLimits<float>::Max();
            for (AFrontlineUnit* Unit : RivalUnits)
            {
                if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit) ||
                    Unit->GetMovementDomain() != EFrontlineMovementDomain::Ground ||
                    (Unit->GetUnitRole() != EFrontlineUnitRole::Sentinel &&
                     Unit->GetUnitRole() != EFrontlineUnitRole::Bulwark &&
                     Unit->GetUnitRole() != EFrontlineUnitRole::Vanguard))
                {
                    continue;
                }

                const float Distance = FVector::Dist2D(
                    Unit->GetActorLocation(), RivalCommandHub->GetActorLocation());
                const float RolePenalty =
                    Unit->GetUnitRole() == EFrontlineUnitRole::Vanguard ? 350.0f : 0.0f;
                const float Score = Distance + RolePenalty;
                if (Score < BestReserveScore)
                {
                    BestReserveScore = Score;
                    DefensiveReserve = Unit;
                }
            }

            if (IsValid(DefensiveReserve))
            {
                const FVector GuardLocation =
                    RivalCommandHub->GetActorLocation() -
                    RivalCommandHub->GetActorForwardVector() * 1500.0f;
                if (FVector::Dist2D(
                    DefensiveReserve->GetActorLocation(),
                    RivalCommandHub->GetActorLocation()) <= 1700.0f)
                {
                    if (DefensiveReserve->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
                    {
                        DefensiveReserve->HoldPosition();
                    }
                }
                else
                {
                    const bool bAlreadyGuarding =
                        DefensiveReserve->GetCurrentOrder() == EFrontlineUnitOrder::Move &&
                        FVector::Dist2D(DefensiveReserve->GetMoveDestination(), GuardLocation) <= UnitArrivalBuffer;
                    if (!bAlreadyGuarding)
                    {
                        DefensiveReserve->IssueMoveOrder(GuardLocation);
                    }
                }
                UnitsAlreadyAssigned.Add(DefensiveReserve);
            }
        }
    }

    if (Relays.IsEmpty())
    {
        return;
    }

    // Remaining units choose the nearest neutral or friendly Relay. Neutral
    // locations receive a small priority bonus; friendly-controlled sites are
    // still valid objectives. Contested objectives are preferred over safe
    // rival-owned sites, but not over an unclaimed Relay.
    for (AFrontlineUnit* Unit : RivalUnits)
    {
        if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit))
        {
            continue;
        }

        AFrontlineRelayBeacon* BestRelay = nullptr;
        float BestScore = TNumericLimits<float>::Max();

        for (AFrontlineRelayBeacon* Relay : Relays)
        {
            if (!IsValid(Relay))
            {
                continue;
            }

            const EFrontlineRelayOwner Owner = Relay->GetOwnerTeam();
            if (Owner == EFrontlineRelayOwner::Rival && !Relay->IsContested())
            {
                continue;
            }

            const int32 CurrentAssignments = AssignedUnits.FindRef(Relay);
            const float Distance = FVector::Dist2D(Unit->GetActorLocation(), Relay->GetActorLocation());

            float OwnershipPenalty = 0.0f;
            if (Owner == EFrontlineRelayOwner::Friendly)
            {
                OwnershipPenalty = bEmergencyRelayRecapture ? -1200.0f : 900.0f;
            }
            else if (Relay->IsContested())
            {
                OwnershipPenalty = bEmergencyRelayRecapture ? -1450.0f : 400.0f;
            }

            const float AssignmentPenalty = static_cast<float>(CurrentAssignments) * AssignmentSpacing;
            const float Score = Distance + OwnershipPenalty + AssignmentPenalty;

            if (Score < BestScore)
            {
                BestScore = Score;
                BestRelay = Relay;
            }
        }

        if (!IsValid(BestRelay))
        {
            // If all sites are secured, reinforce the nearest rival-held Relay.
            float BestDistanceSquared = TNumericLimits<float>::Max();
            for (AFrontlineRelayBeacon* Relay : Relays)
            {
                if (!IsValid(Relay) || Relay->GetOwnerTeam() != EFrontlineRelayOwner::Rival)
                {
                    continue;
                }

                const float DistanceSquared = FVector::DistSquared2D(
                    Unit->GetActorLocation(),
                    Relay->GetActorLocation());
                if (DistanceSquared < BestDistanceSquared)
                {
                    BestDistanceSquared = DistanceSquared;
                    BestRelay = Relay;
                }
            }
        }

        if (!IsValid(BestRelay))
        {
            continue;
        }

        const int32 Slot = AssignedUnits.FindRef(BestRelay);
        const float SlotSide = (Slot % 2 == 0) ? -1.0f : 1.0f;
        const float SlotDepth = static_cast<float>(Slot / 2);
        const FVector RallyOffset(0.0f, SlotSide * AssignmentSpacing * (1.0f + SlotDepth), 0.0f);
        const FVector DesiredLocation = BestRelay->GetActorLocation() + RallyOffset;

        const float DistanceToRelay = FVector::Dist2D(Unit->GetActorLocation(), BestRelay->GetActorLocation());
        if (DistanceToRelay <= BestRelay->GetCaptureRadius() * 0.75f)
        {
            if (Unit->GetCurrentOrder() != EFrontlineUnitOrder::Hold)
            {
                Unit->HoldPosition();
            }
        }
        else
        {
            const bool bAlreadyHeadingThere =
                Unit->GetCurrentOrder() == EFrontlineUnitOrder::Move &&
                FVector::Dist2D(Unit->GetMoveDestination(), DesiredLocation) <= UnitArrivalBuffer;

            if (!bAlreadyHeadingThere)
            {
                Unit->IssueMoveOrder(DesiredLocation);
            }
        }

        AssignedUnits.FindOrAdd(BestRelay)++;
    }
}
