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
            if (!IsValid(Unit) || UnitsAlreadyAssigned.Contains(Unit))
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
            Unit->GetUnitRole() == EFrontlineUnitRole::Engineer)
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

            if (const AFrontlineUnit* ContactUnit = Cast<AFrontlineUnit>(Contact);
                ContactUnit && ContactUnit->GetMovementDomain() == EFrontlineMovementDomain::Air &&
                Unit->GetUnitRole() != EFrontlineUnitRole::Skyguard)
            {
                continue;
            }

            const float Distance = FVector::Dist2D(
                Unit->GetActorLocation(),
                Contact->GetActorLocation());
            const float ContactTypePenalty = Cast<AFrontlineBuilding>(Contact) ? 650.0f : 0.0f;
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

    if (Relays.IsEmpty())
    {
        return;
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
            Unit->GetUnitRole() == EFrontlineUnitRole::Engineer)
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
                (Memory.bWasAirUnit && Unit->GetUnitRole() != EFrontlineUnitRole::Skyguard))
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
                OwnershipPenalty = 900.0f;
            }
            else if (Relay->IsContested())
            {
                OwnershipPenalty = 400.0f;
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
