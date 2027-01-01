#include "FrontlineUnit.h"

#include "FrontlineBuilding.h"
#include "FrontlineDurabilityComponent.h"
#include "FrontlineGeneralSubsystem.h"
#include "FrontlineFogSubsystem.h"
#include "FrontlineProductionSubsystem.h"
#include "Engine/GameInstance.h"
#include "FrontlineNavigationSubsystem.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "UObject/ConstructorHelpers.h"

AFrontlineUnit::AFrontlineUnit()
{
    PrimaryActorTick.bCanEverTick = true;

    VisualMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("UnitBlockoutMesh"));
    SetRootComponent(VisualMesh);
    VisualMesh->SetCollisionProfileName(TEXT("BlockAll"));

    Durability = CreateDefaultSubobject<UFrontlineDurabilityComponent>(TEXT("Durability"));
    VisualMesh->SetGenerateOverlapEvents(false);

    static ConstructorHelpers::FObjectFinder<UStaticMesh> DefaultBlockoutAsset(
        TEXT("/Engine/BasicShapes/Cube.Cube"));

    if (DefaultBlockoutAsset.Succeeded())
    {
        this->BlockoutMesh = DefaultBlockoutAsset.Object;
        VisualMesh->SetStaticMesh(DefaultBlockoutAsset.Object);
    }

    static ConstructorHelpers::FObjectFinder<UStaticMesh> SurveyorAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Surveyor.SM_Surveyor"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> EngineerAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Engineer.SM_Engineer"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> SentinelAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Sentinel.SM_Sentinel"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> BulwarkAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Bulwark.SM_Bulwark"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> AegisAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Aegis.SM_Aegis"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> VanguardAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Vanguard.SM_Vanguard"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> SkyguardAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Skyguard.SM_Skyguard"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> WraithAsset(TEXT("/Game/FRONTLINE/Vehicles/SM_Wraith.SM_Wraith"));

    if (SurveyorAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Surveyor, SurveyorAsset.Object);
    if (EngineerAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Engineer, EngineerAsset.Object);
    if (SentinelAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Sentinel, SentinelAsset.Object);
    if (BulwarkAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Bulwark, BulwarkAsset.Object);
    if (AegisAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Aegis, AegisAsset.Object);
    if (VanguardAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Vanguard, VanguardAsset.Object);
    if (SkyguardAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Skyguard, SkyguardAsset.Object);
    if (WraithAsset.Succeeded()) UnitVisuals.Add(EFrontlineUnitRole::Wraith, WraithAsset.Object);

    VisualMesh->SetRelativeScale3D(BaseVisualScale);
}

void AFrontlineUnit::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);

    if (DeltaSeconds <= 0.0f || !IsOperational())
    {
        return;
    }

    if (CurrentOrder == EFrontlineUnitOrder::ReturnToBase &&
        (!HomeAirbase.IsValid() || !HomeAirbase->IsOperational() || !HomeAirbase->IsConstructionComplete()))
    {
        if (!IssueReturnToBaseOrder())
        {
            StopMovement();
        }
    }

    TickAirbaseService(DeltaSeconds);

    if (CurrentOrderTarget.IsValid() && (CurrentOrder == EFrontlineUnitOrder::AttackTarget || CurrentOrder == EFrontlineUnitOrder::RepairTarget))
    {
        AActor* Target = CurrentOrderTarget.Get();
        if (AFrontlineUnit* TargetUnit = Cast<AFrontlineUnit>(Target); IsValid(TargetUnit) && TargetUnit->IsFriendly() == bFriendly && !bRepairOrderActive)
        {
            StopMovement();
            CurrentOrderTarget.Reset();
            bRepairOrderActive = false;
            return;
        }

        if (AFrontlineBuilding* TargetBuilding = Cast<AFrontlineBuilding>(Target); IsValid(TargetBuilding) && TargetBuilding->IsFriendly() == bFriendly && !bRepairOrderActive)
        {
            StopMovement();
            CurrentOrderTarget.Reset();
            return;
        }

        UFrontlineDurabilityComponent* TargetDurability = nullptr;
        if (AFrontlineUnit* TargetUnit = Cast<AFrontlineUnit>(Target))
        {
            TargetDurability = TargetUnit->GetDurability();
        }
        else if (AFrontlineBuilding* TargetBuilding = Cast<AFrontlineBuilding>(Target))
        {
            TargetDurability = TargetBuilding->GetDurability();
        }

        if (!IsValid(Target) || !IsValid(TargetDurability) || TargetDurability->IsDisabled())
        {
            StopMovement();
            CurrentOrderTarget.Reset();
            bRepairOrderActive = false;
            return;
        }

        // Both teams stop a direct attack when the opposing contact leaves
        // their current sensor coverage. Neither side tracks hidden transforms.
        bool bTargetIsOpposingContact = false;
        if (const AFrontlineUnit* TargetUnit = Cast<AFrontlineUnit>(Target))
        {
            bTargetIsOpposingContact = TargetUnit->IsFriendly() != bFriendly;
        }
        else if (const AFrontlineBuilding* TargetBuilding = Cast<AFrontlineBuilding>(Target))
        {
            bTargetIsOpposingContact = TargetBuilding->IsFriendly() != bFriendly;
        }

        if (bTargetIsOpposingContact)
        {
            const UFrontlineFogSubsystem* Fog = GetWorld()
                ? GetWorld()->GetSubsystem<UFrontlineFogSubsystem>()
                : nullptr;
            const bool bTargetVisible = Fog && (bFriendly
                ? Fog->IsWorldLocationVisible(Target->GetActorLocation())
                : Fog->IsWorldLocationVisibleToRival(Target->GetActorLocation()));
            if (!bTargetVisible)
            {
                StopMovement();
                CurrentOrderTarget.Reset();
                bRepairOrderActive = false;
                return;
            }
        }

        const FVector ToTarget = Target->GetActorLocation() - GetActorLocation();
        const float DistanceToTarget = ToTarget.Size2D();
        const float DesiredRange = bRepairOrderActive ? 240.0f : AbstractEngagementRadius;

        if (DistanceToTarget > DesiredRange)
        {
            const FVector Direction = ToTarget.GetSafeNormal2D();
            const float VeterancySpeedMultiplier = 1.0f + static_cast<float>(VeterancyRank) * 0.03f;
            const float MoveDistance = FMath::Min(MoveSpeed * VeterancySpeedMultiplier * DeltaSeconds, DistanceToTarget - DesiredRange);
            const FVector MoveDelta = Direction * FMath::Max(0.0f, MoveDistance);
            SetActorRotation(FMath::RInterpTo(GetActorRotation(), Direction.Rotation(), DeltaSeconds, 3.2f));
            AddActorWorldOffset(MoveDelta, true);
            return;
        }

        bMoveOrderActive = false;
        ActionIntervalAccumulator += DeltaSeconds;
        if (bRepairOrderActive)
        {
            const UFrontlineGeneralSubsystem* General =
                GetWorld() && GetWorld()->GetGameInstance()
                    ? GetWorld()->GetGameInstance()->GetSubsystem<UFrontlineGeneralSubsystem>()
                    : nullptr;
            const float RepairMultiplier = General ? General->GetRepairEfficiencyMultiplier() : 1.0f;
            const float Restored = TargetDurability->RestoreIntegrity(RepairRatePerSecond * RepairMultiplier * DeltaSeconds);
            if (Restored > 0.0f)
            {
                AddExperience(Restored * 0.10f);
            }
            if (TargetDurability->GetIntegrityFraction() >= 0.999f)
            {
                StopMovement();
                CurrentOrderTarget.Reset();
                bRepairOrderActive = false;
            }
        }
        else if (ActionIntervalAccumulator >= ImpactIntervalSeconds)
        {
            ActionIntervalAccumulator = 0.0f;
            const float RankImpactMultiplier = 1.0f + static_cast<float>(VeterancyRank) * 0.05f;
            float RoleTargetMultiplier = 1.0f;
            if (UnitRole == EFrontlineUnitRole::Bulwark && Cast<AFrontlineBuilding>(Target))
            {
                RoleTargetMultiplier = 1.65f;
            }
            else if (UnitRole == EFrontlineUnitRole::Skyguard)
            {
                const AFrontlineUnit* AirTarget = Cast<AFrontlineUnit>(Target);
                if (IsValid(AirTarget) && AirTarget->GetMovementDomain() == EFrontlineMovementDomain::Air)
                {
                    RoleTargetMultiplier = 1.60f;
                }
            }
            const float AppliedImpact = TargetDurability->ApplyImpact(
                AbstractImpactPower * RankImpactMultiplier * RoleTargetMultiplier);
            if (AppliedImpact > 0.0f)
            {
                AddExperience(AppliedImpact);
            }
        }
        return;
    }

    if (MovementDomain == EFrontlineMovementDomain::Air && bMoveOrderActive)
    {
        TickAirMovement(DeltaSeconds);
        return;
    }

    if (!bMoveOrderActive)
    {
        return;
    }

    if (!MovePathPoints.IsValidIndex(MovePathIndex))
    {
        if (!AdvanceQueuedMoveWaypoint())
        {
            StopMovement();
        }
        return;
    }

    FVector ToWaypoint = MovePathPoints[MovePathIndex] - GetActorLocation();
    const float DistanceToWaypoint = ToWaypoint.Size2D();
    if (DistanceToWaypoint <= 90.0f)
    {
        ++MovePathIndex;
        if (!MovePathPoints.IsValidIndex(MovePathIndex))
        {
            if (!AdvanceQueuedMoveWaypoint())
            {
                StopMovement();
            }
            return;
        }
        ToWaypoint = MovePathPoints[MovePathIndex] - GetActorLocation();
    }

    const float VeterancySpeedMultiplier = 1.0f + static_cast<float>(VeterancyRank) * 0.03f;
    const FVector Direction = ToWaypoint.GetSafeNormal2D();
    const float MoveDistance = FMath::Min(
        ToWaypoint.Size2D(),
        MoveSpeed * VeterancySpeedMultiplier * DeltaSeconds);
    const FVector MoveDelta = Direction * FMath::Max(0.0f, MoveDistance);

    SetActorRotation(FMath::RInterpTo(GetActorRotation(), Direction.Rotation(), DeltaSeconds, 3.2f));

    FHitResult MovementHit;
    AddActorWorldOffset(MoveDelta, true, &MovementHit);

    if (MovementHit.IsValidBlockingHit())
    {
        PathRetryAccumulator += DeltaSeconds;
        if (PathRetryAccumulator >= 0.65f)
        {
            PathRetryAccumulator = 0.0f;
            if (UFrontlineNavigationSubsystem* Navigation = GetWorld()->GetSubsystem<UFrontlineNavigationSubsystem>())
            {
                TArray<FVector> NewPath;
                if (Navigation->FindPath(GetActorLocation(), MoveDestination, NewPath, this))
                {
                    MovePathPoints = MoveTemp(NewPath);
                    MovePathIndex = 0;
                }
                else
                {
                    StopMovement();
                }
            }
        }
    }
    else
    {
        PathRetryAccumulator = 0.0f;
    }

}

void AFrontlineUnit::TickAirMovement(const float DeltaSeconds)
{
    if (MovementDomain != EFrontlineMovementDomain::Air || DeltaSeconds <= 0.0f)
    {
        return;
    }

    if (UnitRole == EFrontlineUnitRole::Wraith && AirMovementState != EFrontlineAirMovementState::Grounded)
    {
        const float FuelBurnRate = AirMovementState == EFrontlineAirMovementState::Cruising
            ? AirCruiseFuelBurnPerSecond
            : AirVerticalFuelBurnPerSecond;
        AirFuel = FMath::Max(0.0f, AirFuel - DeltaSeconds * FuelBurnRate);

        if (AirFuel <= 0.0f)
        {
            StopMovement();
            return;
        }

        if (AirFuel <= AirReturnFuelThreshold && CurrentOrder != EFrontlineUnitOrder::ReturnToBase)
        {
            if (!IssueReturnToBaseOrder())
            {
                StopMovement();
                return;
            }
        }
    }

    FVector CurrentLocation = GetActorLocation();
    FVector TargetLocation = CurrentLocation;
    float MovementSpeed = AirCruiseSpeed;

    switch (AirMovementState)
    {
    case EFrontlineAirMovementState::TakingOff:
        TargetLocation.Z = AirGroundLevel + AirCruiseAltitude;
        MovementSpeed = AirVerticalSpeed;
        break;

    case EFrontlineAirMovementState::Cruising:
        if (CurrentOrder == EFrontlineUnitOrder::Hold)
        {
            TargetLocation = FVector(
                CurrentLocation.X,
                CurrentLocation.Y,
                AirGroundLevel + AirCruiseAltitude);
            MovementSpeed = AirVerticalSpeed;
            break;
        }
        TargetLocation = FVector(
            MoveDestination.X,
            MoveDestination.Y,
            AirGroundLevel + AirCruiseAltitude);
        if (FVector::Dist2D(CurrentLocation, TargetLocation) <= ArrivalRadius)
        {
            if (AdvanceQueuedMoveWaypoint())
            {
                TargetLocation = FVector(
                    MoveDestination.X,
                    MoveDestination.Y,
                    AirGroundLevel + AirCruiseAltitude);
                MovementSpeed = AirCruiseSpeed;
            }
            else
            {
                AirMovementState = EFrontlineAirMovementState::Landing;
                TargetLocation.Z = AirGroundLevel;
                MovementSpeed = AirVerticalSpeed;
            }
        }
        break;

    case EFrontlineAirMovementState::Landing:
        TargetLocation = FVector(MoveDestination.X, MoveDestination.Y, AirGroundLevel);
        MovementSpeed = AirVerticalSpeed;
        break;

    case EFrontlineAirMovementState::Grounded:
    default:
        bMoveOrderActive = false;
        return;
    }

    const FVector ToTarget = TargetLocation - CurrentLocation;
    if (!FVector(ToTarget.X, ToTarget.Y, 0.0f).IsNearlyZero())
    {
        const FRotator DesiredRotation = FVector(ToTarget.X, ToTarget.Y, 0.0f).Rotation();
        SetActorRotation(FMath::RInterpTo(GetActorRotation(), DesiredRotation, DeltaSeconds, 3.8f));
    }

    const FVector NextLocation = FMath::VInterpConstantTo(
        CurrentLocation,
        TargetLocation,
        DeltaSeconds,
        FMath::Max(100.0f, MovementSpeed));
    FHitResult AirMovementHit;
    SetActorLocation(NextLocation, true, &AirMovementHit, ETeleportType::None);

    if (AirMovementHit.IsValidBlockingHit())
    {
        // The sweep may stop before the requested point. Spend only this
        // frame's remaining movement budget sliding along the impact surface;
        // never teleport through the blocker to keep the route moving.
        const FVector RemainingMovement = NextLocation - GetActorLocation();
        const FVector SlideDelta = FVector::VectorPlaneProject(RemainingMovement, AirMovementHit.Normal);
        if (!SlideDelta.IsNearlyZero())
        {
            FHitResult SlideHit;
            SetActorLocation(
                GetActorLocation() + SlideDelta,
                true,
                &SlideHit,
                ETeleportType::None);
        }

        // Do not advance take-off/cruise/landing state while the swept move
        // is blocked. The next tick retries from the collision-safe location.
        return;
    }

    const float ArrivalTolerance = AirMovementState == EFrontlineAirMovementState::Cruising ? ArrivalRadius : 35.0f;
    if (FVector::DistSquared(GetActorLocation(), TargetLocation) <= FMath::Square(ArrivalTolerance))
    {
        FHitResult ArrivalHit;
        SetActorLocation(TargetLocation, true, &ArrivalHit, ETeleportType::None);
        if (ArrivalHit.IsValidBlockingHit())
        {
            return;
        }

        if (AirMovementState == EFrontlineAirMovementState::TakingOff)
        {
            AirMovementState = EFrontlineAirMovementState::Cruising;
        }
        else if (AirMovementState == EFrontlineAirMovementState::Landing)
        {
            AirMovementState = EFrontlineAirMovementState::Grounded;
            bMoveOrderActive = false;
            if (CurrentOrder == EFrontlineUnitOrder::Move)
            {
                CurrentOrder = EFrontlineUnitOrder::Idle;
            }
        }
    }
}

int32 AFrontlineUnit::CalculateVeterancyRank(const float InExperience)
{
    if (InExperience >= 600.0f) return 3;
    if (InExperience >= 300.0f) return 2;
    if (InExperience >= 100.0f) return 1;
    return 0;
}

void AFrontlineUnit::AddExperience(const float Amount)
{
    if (Amount <= 0.0f || !IsOperational())
    {
        return;
    }

    Experience = FMath::Max(0.0f, Experience + Amount);
    VeterancyRank = CalculateVeterancyRank(Experience);
}

void AFrontlineUnit::RestoreVeterancy(const float InExperience, const int32 InRank)
{
    Experience = FMath::Max(0.0f, InExperience);
    VeterancyRank = FMath::Clamp(CalculateVeterancyRank(Experience), 0, 3);

    // Saved ranks are never allowed to exceed the rank justified by the XP.
    VeterancyRank = FMath::Min(VeterancyRank, FMath::Clamp(InRank, 0, 3));
}

bool AFrontlineUnit::IsOperational() const
{
    return IsValid(Durability) && !Durability->IsDisabled();
}

float AFrontlineUnit::GetCurrentIntegrity() const
{
    return Durability ? Durability->GetCurrentIntegrity() : 0.0f;
}

float AFrontlineUnit::GetMaximumIntegrity() const
{
    return Durability ? Durability->GetMaximumIntegrity() : 0.0f;
}

void AFrontlineUnit::IssueMoveOrder(const FVector& Destination)
{
    QueuedMoveWaypoints.Reset();
    BeginMoveToDestination(Destination);
}

bool AFrontlineUnit::QueueMoveWaypoint(const FVector& Destination)
{
    if (!IsOperational() ||
        MovementDomain == EFrontlineMovementDomain::Naval ||
        !FMath::IsFinite(Destination.X) ||
        !FMath::IsFinite(Destination.Y))
    {
        return false;
    }

    if (!bMoveOrderActive || CurrentOrder != EFrontlineUnitOrder::Move)
    {
        IssueMoveOrder(Destination);
        return bMoveOrderActive && CurrentOrder == EFrontlineUnitOrder::Move;
    }

    if (QueuedMoveWaypoints.Num() >= MaximumQueuedMoveWaypoints)
    {
        return false;
    }

    // A route point added while a VTOL is beginning its final descent
    // resumes cruise so the aircraft can continue along the newly queued route.
    if (MovementDomain == EFrontlineMovementDomain::Air &&
        AirMovementState == EFrontlineAirMovementState::Landing)
    {
        AirMovementState = EFrontlineAirMovementState::Cruising;
    }

    QueuedMoveWaypoints.Add(FVector(
        Destination.X,
        Destination.Y,
        MovementDomain == EFrontlineMovementDomain::Air ? AirGroundLevel : GetActorLocation().Z));
    return true;
}

void AFrontlineUnit::RestoreQueuedMoveWaypoints(const TArray<FVector>& InWaypoints)
{
    QueuedMoveWaypoints.Reset();
    if (CurrentOrder != EFrontlineUnitOrder::Move || !bMoveOrderActive)
    {
        return;
    }

    const int32 Count = FMath::Min(InWaypoints.Num(), MaximumQueuedMoveWaypoints);
    for (int32 Index = 0; Index < Count; ++Index)
    {
        const FVector& Waypoint = InWaypoints[Index];
        if (FMath::IsFinite(Waypoint.X) && FMath::IsFinite(Waypoint.Y))
        {
            QueuedMoveWaypoints.Add(FVector(
                Waypoint.X,
                Waypoint.Y,
                MovementDomain == EFrontlineMovementDomain::Air ? AirGroundLevel : GetActorLocation().Z));
        }
    }
}

void AFrontlineUnit::BeginMoveToDestination(const FVector& Destination)
{
    CurrentOrderTarget.Reset();
    bRepairOrderActive = false;
    ActionIntervalAccumulator = 0.0f;
    PathRetryAccumulator = 0.0f;

    if (MovementDomain == EFrontlineMovementDomain::Naval)
    {
        StopMovement();
        return;
    }

    if (MovementDomain == EFrontlineMovementDomain::Air)
    {
        MovePathPoints.Reset();
        MovePathIndex = 0;
        if (AirMovementState == EFrontlineAirMovementState::Grounded)
        {
            AirGroundLevel = GetActorLocation().Z;
            AirMovementState = EFrontlineAirMovementState::TakingOff;
        }
        else if (AirMovementState == EFrontlineAirMovementState::Landing)
        {
            AirMovementState = EFrontlineAirMovementState::Cruising;
        }

        MoveDestination = FVector(Destination.X, Destination.Y, AirGroundLevel);
        bMoveOrderActive = true;
        CurrentOrder = EFrontlineUnitOrder::Move;
        return;
    }

    const FVector RequestedDestination(Destination.X, Destination.Y, GetActorLocation().Z);
    if (UFrontlineNavigationSubsystem* Navigation = GetWorld() ? GetWorld()->GetSubsystem<UFrontlineNavigationSubsystem>() : nullptr)
    {
        TArray<FVector> NewPath;
        if (!Navigation->FindPath(GetActorLocation(), RequestedDestination, NewPath, this) || NewPath.IsEmpty())
        {
            StopMovement();
            return;
        }

        MovePathPoints = MoveTemp(NewPath);
        MovePathIndex = 0;
        MoveDestination = MovePathPoints.Last();
    }
    else
    {
        MovePathPoints.Reset();
        MovePathIndex = 0;
        MoveDestination = RequestedDestination;
        MovePathPoints.Add(MoveDestination);
    }

    bMoveOrderActive = true;
    CurrentOrder = EFrontlineUnitOrder::Move;
}

bool AFrontlineUnit::AdvanceQueuedMoveWaypoint()
{
    if (QueuedMoveWaypoints.IsEmpty())
    {
        return false;
    }

    const FVector NextDestination = QueuedMoveWaypoints[0];
    QueuedMoveWaypoints.RemoveAt(0, 1, EAllowShrinking::No);
    BeginMoveToDestination(NextDestination);
    return bMoveOrderActive && CurrentOrder == EFrontlineUnitOrder::Move;
}

void AFrontlineUnit::IssueAttackOrder(AActor* Target)
{
    if (!IsValid(Target) || !IsOperational())
    {
        return;
    }

    // Wraith is the first reconnaissance VTOL, not an attack aircraft.
    // Ground units need a dedicated anti-air role to engage an airborne unit.
    if (MovementDomain == EFrontlineMovementDomain::Air)
    {
        return;
    }

    bool bOpposingTeam = false;
    if (const AFrontlineUnit* TargetUnit = Cast<AFrontlineUnit>(Target))
    {
        const bool bTargetIsAir = TargetUnit->GetMovementDomain() == EFrontlineMovementDomain::Air;
        const bool bRoleMatchesTarget =
            bTargetIsAir
                ? UnitRole == EFrontlineUnitRole::Skyguard
                : UnitRole != EFrontlineUnitRole::Skyguard;
        bOpposingTeam = TargetUnit->IsFriendly() != bFriendly && bRoleMatchesTarget;
    }
    else if (const AFrontlineBuilding* TargetBuilding = Cast<AFrontlineBuilding>(Target))
    {
        bOpposingTeam = TargetBuilding->IsFriendly() != bFriendly &&
            UnitRole != EFrontlineUnitRole::Skyguard;
    }

    if (!bOpposingTeam)
    {
        return;
    }

    // Enforce fog knowledge at the command boundary as well as in AI
    // planning: neither team can issue a direct attack against a hidden target.
    const UFrontlineFogSubsystem* Fog = GetWorld()
        ? GetWorld()->GetSubsystem<UFrontlineFogSubsystem>()
        : nullptr;
    const bool bTargetVisible = Fog && (bFriendly
        ? Fog->IsWorldLocationVisible(Target->GetActorLocation())
        : Fog->IsWorldLocationVisibleToRival(Target->GetActorLocation()));
    if (!bTargetVisible)
    {
        return;
    }

    CurrentOrderTarget = Target;
    bRepairOrderActive = false;
    bMoveOrderActive = false;
    MovePathPoints.Reset();
    MovePathIndex = 0;
    QueuedMoveWaypoints.Reset();
    ActionIntervalAccumulator = 0.0f;
    CurrentOrder = EFrontlineUnitOrder::AttackTarget;
}

void AFrontlineUnit::IssueRepairOrder(AActor* Target)
{
    if (!IsValid(Target) || !IsOperational() || UnitRole != EFrontlineUnitRole::Engineer)
    {
        return;
    }

    bool bFriendlyTarget = false;
    UFrontlineDurabilityComponent* TargetDurability = nullptr;
    if (AFrontlineBuilding* TargetBuilding = Cast<AFrontlineBuilding>(Target))
    {
        bFriendlyTarget = TargetBuilding->IsFriendly() == bFriendly;
        TargetDurability = TargetBuilding->GetDurability();
    }
    else if (AFrontlineUnit* TargetUnit = Cast<AFrontlineUnit>(Target))
    {
        bFriendlyTarget = TargetUnit->IsFriendly() == bFriendly;
        TargetDurability = TargetUnit->GetDurability();
    }

    if (!bFriendlyTarget || !IsValid(TargetDurability) || TargetDurability->IsDisabled())
    {
        return;
    }

    CurrentOrderTarget = Target;
    bRepairOrderActive = true;
    bMoveOrderActive = false;
    MovePathPoints.Reset();
    MovePathIndex = 0;
    QueuedMoveWaypoints.Reset();
    ActionIntervalAccumulator = 0.0f;
    CurrentOrder = EFrontlineUnitOrder::RepairTarget;
}

void AFrontlineUnit::SetFriendly(const bool bInFriendly)
{
    bFriendly = bInFriendly;
    if (VisualMesh)
    {
        VisualMesh->SetCustomDepthStencilValue(bFriendly ? 1 : 2);
    }
}

void AFrontlineUnit::SetMovementDomain(const EFrontlineMovementDomain InDomain)
{
    if (MovementDomain == InDomain)
    {
        return;
    }

    MovementDomain = InDomain;
    if (MovementDomain != EFrontlineMovementDomain::Air)
    {
        HomeAirbase.Reset();
        HomeAirbaseLocation = FVector::ZeroVector;
        HomeAirbaseParkingSlot = INDEX_NONE;
        bHasHomeAirbaseAssignment = false;
    }
    MovePathPoints.Reset();
    MovePathIndex = 0;
    QueuedMoveWaypoints.Reset();
    bMoveOrderActive = false;
    CurrentOrderTarget.Reset();
    AirMovementState = EFrontlineAirMovementState::Grounded;
    AirGroundLevel = GetActorLocation().Z;
    CurrentOrder = EFrontlineUnitOrder::Idle;
}

void AFrontlineUnit::RestoreMovementState(
    const EFrontlineMovementDomain InDomain,
    const EFrontlineAirMovementState InAirState,
    const float InAirGroundLevel)
{
    MovementDomain = InDomain;
    AirGroundLevel = FMath::IsFinite(InAirGroundLevel) ? InAirGroundLevel : GetActorLocation().Z;
    AirMovementState = MovementDomain == EFrontlineMovementDomain::Air
        ? InAirState
        : EFrontlineAirMovementState::Grounded;
}

void AFrontlineUnit::AssignHomeAirbase(AFrontlineBuilding* InBase, const int32 InParkingSlot)
{
    if (!IsValid(InBase) || InBase->GetBuildingType() != EFrontlineBuildingType::Hangar ||
        InBase->IsFriendly() != bFriendly ||
        !InBase->IsAircraftParkingSlotAvailable(InParkingSlot, this))
    {
        return;
    }

    HomeAirbase = InBase;
    HomeAirbaseLocation = InBase->GetActorLocation();
    HomeAirbaseParkingSlot = InParkingSlot;
    bHasHomeAirbaseAssignment = true;
}

void AFrontlineUnit::RestoreAirFuel(const float InAirFuel)
{
    AirFuel = FMath::Clamp(FMath::IsFinite(InAirFuel) ? InAirFuel : MaximumAirFuel, 0.0f, MaximumAirFuel);
    bIsAirServicing = false;
}

void AFrontlineUnit::TickAirbaseService(const float DeltaSeconds)
{
    bIsAirServicing = false;
    if (MovementDomain != EFrontlineMovementDomain::Air || UnitRole != EFrontlineUnitRole::Wraith ||
        CurrentOrder != EFrontlineUnitOrder::ReturnToBase ||
        AirMovementState != EFrontlineAirMovementState::Grounded ||
        !HomeAirbase.IsValid() || !HomeAirbase->IsOperational() || !HomeAirbase->IsConstructionComplete() ||
        HomeAirbaseParkingSlot == INDEX_NONE || DeltaSeconds <= 0.0f)
    {
        return;
    }

    const FVector ParkingLocation = HomeAirbase->GetAircraftParkingLocation(HomeAirbaseParkingSlot);
    if (FVector::DistSquared2D(GetActorLocation(), ParkingLocation) > FMath::Square(90.0f) ||
        FMath::Abs(GetActorLocation().Z - ParkingLocation.Z) > 60.0f)
    {
        return;
    }

    AirFuel = FMath::Min(MaximumAirFuel, AirFuel + DeltaSeconds * AirRefuelRatePerSecond);
    if (Durability && !Durability->IsDisabled())
    {
        Durability->RestoreIntegrity(DeltaSeconds * AirServiceRepairRatePerSecond);
    }

    const bool bFuelNeedsService = AirFuel < MaximumAirFuel - KINDA_SMALL_NUMBER;
    const bool bIntegrityNeedsService = Durability &&
        Durability->GetCurrentIntegrity() < Durability->GetMaximumIntegrity() - KINDA_SMALL_NUMBER;
    bIsAirServicing = bFuelNeedsService || bIntegrityNeedsService;

    if (!bIsAirServicing)
    {
        CurrentOrder = EFrontlineUnitOrder::Idle;
        bMoveOrderActive = false;
    }
}

void AFrontlineUnit::RestoreHomeAirbaseAssignment(
    const FVector& InBaseLocation,
    const int32 InParkingSlot)
{
    HomeAirbase.Reset();
    HomeAirbaseLocation = FVector::ZeroVector;
    HomeAirbaseParkingSlot = INDEX_NONE;
    bHasHomeAirbaseAssignment = false;

    if (MovementDomain != EFrontlineMovementDomain::Air || InParkingSlot < 0)
    {
        return;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || Building->GetBuildingType() != EFrontlineBuildingType::Hangar ||
            Building->IsFriendly() != bFriendly ||
            !Building->GetActorLocation().Equals(InBaseLocation, 25.0f))
        {
            continue;
        }

        if (Building->IsAircraftParkingSlotAvailable(InParkingSlot, this))
        {
            HomeAirbase = Building;
            HomeAirbaseLocation = Building->GetActorLocation();
            HomeAirbaseParkingSlot = InParkingSlot;
            bHasHomeAirbaseAssignment = true;
        }
        return;
    }
}

bool AFrontlineUnit::IssueReturnToBaseOrder(AFrontlineBuilding* PreferredBase)
{
    if (!IsOperational() || MovementDomain != EFrontlineMovementDomain::Air ||
        UnitRole != EFrontlineUnitRole::Wraith || !GetWorld())
    {
        return false;
    }

    AFrontlineBuilding* SelectedBase = nullptr;
    int32 SelectedSlot = INDEX_NONE;
    auto TrySelectBase = [&](AFrontlineBuilding* Candidate) -> bool
    {
        if (!IsValid(Candidate) || Candidate->GetBuildingType() != EFrontlineBuildingType::Hangar ||
            Candidate->IsFriendly() != bFriendly || !Candidate->IsOperational() ||
            !Candidate->IsConstructionComplete())
        {
            return false;
        }

        const UFrontlineProductionSubsystem* Production =
            GetWorld()->GetSubsystem<UFrontlineProductionSubsystem>();
        const int32 QueuedAircraft = Production
            ? Production->GetQueuedAircraftCount(Candidate)
            : 0;
        int32 AssignedAircraft = Candidate->GetAssignedAircraftCount();
        const bool bAlreadyAssignedHere = bHasHomeAirbaseAssignment &&
            HomeAirbaseLocation.Equals(Candidate->GetActorLocation(), 25.0f);
        if (bAlreadyAssignedHere)
        {
            AssignedAircraft = FMath::Max(0, AssignedAircraft - 1);
        }
        if (AssignedAircraft + QueuedAircraft >= Candidate->GetAircraftParkingCapacity())
        {
            return false;
        }

        const int32 Slot = bAlreadyAssignedHere && Candidate == HomeAirbase.Get() &&
            Candidate->IsAircraftParkingSlotAvailable(HomeAirbaseParkingSlot, this)
            ? HomeAirbaseParkingSlot
            : Candidate->FindAvailableAircraftParkingSlot(this);
        if (Slot == INDEX_NONE)
        {
            return false;
        }
        SelectedBase = Candidate;
        SelectedSlot = Slot;
        return true;
    };

    bool bFoundBase = TrySelectBase(PreferredBase);
    if (!bFoundBase && PreferredBase != HomeAirbase.Get())
    {
        bFoundBase = TrySelectBase(HomeAirbase.Get());
    }

    if (!bFoundBase)
    {
        float BestDistanceSquared = TNumericLimits<float>::Max();
        for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
        {
            AFrontlineBuilding* Candidate = *It;
            if (!IsValid(Candidate) || Candidate->GetBuildingType() != EFrontlineBuildingType::Hangar ||
                Candidate->IsFriendly() != bFriendly || !Candidate->IsOperational() ||
                !Candidate->IsConstructionComplete())
            {
                continue;
            }
            const int32 CandidateSlot = Candidate->FindAvailableAircraftParkingSlot(this);
            if (CandidateSlot == INDEX_NONE)
            {
                continue;
            }
            const float DistanceSquared = FVector::DistSquared2D(
                GetActorLocation(), Candidate->GetActorLocation());
            if (DistanceSquared < BestDistanceSquared)
            {
                BestDistanceSquared = DistanceSquared;
                SelectedBase = Candidate;
                SelectedSlot = CandidateSlot;
            }
        }
    }

    if (!IsValid(SelectedBase) || SelectedSlot == INDEX_NONE)
    {
        return false;
    }

    AssignHomeAirbase(SelectedBase, SelectedSlot);
    const FVector ParkingLocation = SelectedBase->GetAircraftParkingLocation(SelectedSlot);
    AirGroundLevel = ParkingLocation.Z;
    MoveDestination = ParkingLocation;
    MovePathPoints.Reset();
    MovePathIndex = 0;
    QueuedMoveWaypoints.Reset();
    CurrentOrderTarget.Reset();
    bRepairOrderActive = false;
    ActionIntervalAccumulator = 0.0f;
    PathRetryAccumulator = 0.0f;
    CurrentOrder = EFrontlineUnitOrder::ReturnToBase;

    const bool bAlreadyParked = AirMovementState == EFrontlineAirMovementState::Grounded &&
        FVector::DistSquared2D(GetActorLocation(), ParkingLocation) <= FMath::Square(45.0f);
    if (bAlreadyParked)
    {
        bMoveOrderActive = false;
        return true;
    }

    if (AirMovementState == EFrontlineAirMovementState::Grounded)
    {
        AirMovementState = EFrontlineAirMovementState::TakingOff;
    }
    else if (AirMovementState == EFrontlineAirMovementState::Landing)
    {
        AirMovementState = EFrontlineAirMovementState::Cruising;
    }
    bMoveOrderActive = true;
    return true;
}

void AFrontlineUnit::SetUnitRole(const EFrontlineUnitRole InRole)
{
    UnitRole = InRole;

    // Role statistics create distinct battlefield jobs instead of cosmetic-only variants.
    switch (UnitRole)
    {
    case EFrontlineUnitRole::Surveyor:
        MoveSpeed = 430.0f;
        AbstractImpactPower = 4.0f;
        AbstractEngagementRadius = 600.0f;
        ImpactIntervalSeconds = 1.5f;
        break;
    case EFrontlineUnitRole::Engineer:
        MoveSpeed = 390.0f;
        AbstractImpactPower = 5.0f;
        AbstractEngagementRadius = 650.0f;
        ImpactIntervalSeconds = 1.4f;
        break;
    case EFrontlineUnitRole::Sentinel:
        MoveSpeed = 430.0f;
        AbstractImpactPower = 12.0f;
        AbstractEngagementRadius = 850.0f;
        ImpactIntervalSeconds = 1.1f;
        break;
    case EFrontlineUnitRole::Bulwark:
        MoveSpeed = 300.0f;
        AbstractImpactPower = 17.0f;
        AbstractEngagementRadius = 900.0f;
        ImpactIntervalSeconds = 1.35f;
        break;
    case EFrontlineUnitRole::Aegis:
        MoveSpeed = 360.0f;
        AbstractImpactPower = 7.0f;
        AbstractEngagementRadius = 780.0f;
        ImpactIntervalSeconds = 1.2f;
        break;
    case EFrontlineUnitRole::Vanguard:
        MoveSpeed = 560.0f;
        AbstractImpactPower = 11.0f;
        AbstractEngagementRadius = 820.0f;
        ImpactIntervalSeconds = 0.85f;
        break;
    case EFrontlineUnitRole::Skyguard:
        MoveSpeed = 410.0f;
        AbstractImpactPower = 14.0f;
        AbstractEngagementRadius = 900.0f;
        ImpactIntervalSeconds = 1.0f;
        break;
    case EFrontlineUnitRole::Wraith:
        MoveSpeed = 900.0f;
        AbstractImpactPower = 1.0f;
        AbstractEngagementRadius = 500.0f;
        ImpactIntervalSeconds = 1.5f;
        break;
    default:
        break;
    }

    SetMovementDomain(InRole == EFrontlineUnitRole::Wraith
        ? EFrontlineMovementDomain::Air
        : EFrontlineMovementDomain::Ground);

    switch (UnitRole)
    {
    case EFrontlineUnitRole::Surveyor: BaseVisualScale = FVector(1.70f, 1.00f, 0.42f); break;
    case EFrontlineUnitRole::Engineer: BaseVisualScale = FVector(1.55f, 1.15f, 0.58f); break;
    case EFrontlineUnitRole::Sentinel: BaseVisualScale = FVector(2.00f, 1.40f, 0.60f); break;
    case EFrontlineUnitRole::Bulwark: BaseVisualScale = FVector(2.70f, 1.80f, 0.68f); break;
    case EFrontlineUnitRole::Aegis: BaseVisualScale = FVector(2.00f, 1.50f, 0.85f); break;
    case EFrontlineUnitRole::Vanguard: BaseVisualScale = FVector(2.40f, 1.70f, 0.85f); break;
    case EFrontlineUnitRole::Skyguard: BaseVisualScale = FVector(2.20f, 1.60f, 0.70f); break;
    case EFrontlineUnitRole::Wraith: BaseVisualScale = FVector(2.50f, 1.20f, 0.30f); break;
    default: BaseVisualScale = FVector(2.00f, 1.25f, 0.48f); break;
    }

    if (!VisualMesh)
    {
        return;
    }

    if (const TObjectPtr<UStaticMesh>* Asset = UnitVisuals.Find(UnitRole);
        Asset && IsValid(*Asset))
    {
        VisualMesh->SetStaticMesh(*Asset);

        const FVector LocalSize = (*Asset)->GetBoundingBox().GetSize();
        FVector TargetSize(520.0f, 280.0f, 280.0f);
        switch (UnitRole)
        {
        case EFrontlineUnitRole::Surveyor: TargetSize = FVector(520.0f, 260.0f, 260.0f); break;
        case EFrontlineUnitRole::Engineer: TargetSize = FVector(480.0f, 270.0f, 300.0f); break;
        case EFrontlineUnitRole::Sentinel: TargetSize = FVector(630.0f, 310.0f, 320.0f); break;
        case EFrontlineUnitRole::Bulwark: TargetSize = FVector(660.0f, 380.0f, 360.0f); break;
        case EFrontlineUnitRole::Aegis: TargetSize = FVector(580.0f, 320.0f, 330.0f); break;
        case EFrontlineUnitRole::Vanguard: TargetSize = FVector(650.0f, 350.0f, 350.0f); break;
        case EFrontlineUnitRole::Skyguard: TargetSize = FVector(600.0f, 320.0f, 360.0f); break;
        case EFrontlineUnitRole::Wraith: TargetSize = FVector(1050.0f, 900.0f, 300.0f); break;
        default: break;
        }

        if (LocalSize.X > KINDA_SMALL_NUMBER &&
            LocalSize.Y > KINDA_SMALL_NUMBER &&
            LocalSize.Z > KINDA_SMALL_NUMBER)
        {
            BaseVisualScale = TargetSize / LocalSize;
            // GLB unit pivots are at ground level; the actor root is placed on the battlefield plane.
            VisualMesh->SetRelativeLocation(FVector::ZeroVector);
        }
    }
    else
    {
        if (BlockoutMesh)
        {
            VisualMesh->SetStaticMesh(BlockoutMesh);
        }
        FVector FallbackTargetSize(520.0f, 280.0f, 280.0f);
        switch (UnitRole)
        {
        case EFrontlineUnitRole::Surveyor: FallbackTargetSize = FVector(520.0f, 260.0f, 260.0f); break;
        case EFrontlineUnitRole::Engineer: FallbackTargetSize = FVector(480.0f, 270.0f, 300.0f); break;
        case EFrontlineUnitRole::Sentinel: FallbackTargetSize = FVector(630.0f, 310.0f, 320.0f); break;
        case EFrontlineUnitRole::Bulwark: FallbackTargetSize = FVector(660.0f, 380.0f, 360.0f); break;
        case EFrontlineUnitRole::Aegis: FallbackTargetSize = FVector(580.0f, 320.0f, 330.0f); break;
        case EFrontlineUnitRole::Vanguard: FallbackTargetSize = FVector(650.0f, 350.0f, 350.0f); break;
        case EFrontlineUnitRole::Skyguard: FallbackTargetSize = FVector(600.0f, 320.0f, 360.0f); break;
        case EFrontlineUnitRole::Wraith: FallbackTargetSize = FVector(1050.0f, 900.0f, 300.0f); break;
        default: break;
        }
        BaseVisualScale = FallbackTargetSize / 100.0f;
        // The blockout cube is center-pivoted, so lift half its height above the ground-level root.
        VisualMesh->SetRelativeLocation(FVector(0.0f, 0.0f, FallbackTargetSize.Z * 0.5f));
    }

    VisualMesh->SetRelativeScale3D(bSelected ? BaseVisualScale * 1.14f : BaseVisualScale);
}

void AFrontlineUnit::StopMovement()
{
    MovePathPoints.Reset();
    MovePathIndex = 0;
    QueuedMoveWaypoints.Reset();
    PathRetryAccumulator = 0.0f;
    CurrentOrderTarget.Reset();
    bRepairOrderActive = false;
    ActionIntervalAccumulator = 0.0f;

    if (MovementDomain == EFrontlineMovementDomain::Air &&
        AirMovementState != EFrontlineAirMovementState::Grounded)
    {
        MoveDestination = FVector(GetActorLocation().X, GetActorLocation().Y, AirGroundLevel);
        AirMovementState = EFrontlineAirMovementState::Landing;
        bMoveOrderActive = true;
        CurrentOrder = EFrontlineUnitOrder::Idle;
        return;
    }

    bMoveOrderActive = false;
    CurrentOrder = EFrontlineUnitOrder::Idle;
}

void AFrontlineUnit::AppendRoutePreviewPoints(TArray<FVector>& OutPoints) const
{
    if (!bMoveOrderActive || CurrentOrder != EFrontlineUnitOrder::Move)
    {
        return;
    }

    OutPoints.Add(GetActorLocation());

    if (MovementDomain == EFrontlineMovementDomain::Ground && MovePathPoints.IsValidIndex(MovePathIndex))
    {
        // Preview the actual A* points for the active ground segment, not a
        // straight chord through buildings. Future queued legs remain intent
        // points until the preceding leg finishes and is path-found.
        for (int32 Index = MovePathIndex; Index < MovePathPoints.Num(); ++Index)
        {
            const FVector& PathPoint = MovePathPoints[Index];
            if (FVector::DistSquared2D(OutPoints.Last(), PathPoint) > FMath::Square(50.0f))
            {
                OutPoints.Add(PathPoint);
            }
        }
    }
    else if (FVector::DistSquared2D(OutPoints.Last(), MoveDestination) > FMath::Square(50.0f))
    {
        OutPoints.Add(MoveDestination);
    }

    for (const FVector& QueuedWaypoint : QueuedMoveWaypoints)
    {
        if (FVector::DistSquared2D(OutPoints.Last(), QueuedWaypoint) > FMath::Square(50.0f))
        {
            OutPoints.Add(QueuedWaypoint);
        }
    }
}

void AFrontlineUnit::RestorePersistentOrder(
    const EFrontlineUnitOrder InOrder,
    const FVector& InDestination)
{
    switch (InOrder)
    {
    case EFrontlineUnitOrder::Move:
        IssueMoveOrder(InDestination);
        break;
    case EFrontlineUnitOrder::Hold:
        HoldPosition();
        break;
    case EFrontlineUnitOrder::ReturnToBase:
        if (!IssueReturnToBaseOrder())
        {
            StopMovement();
        }
        break;
    case EFrontlineUnitOrder::AttackTarget:
    case EFrontlineUnitOrder::RepairTarget:
        // Targets are actor references and are not persisted in the first
        // save schema. Resume these orders as idle rather than targeting stale actors.
        StopMovement();
        break;
    case EFrontlineUnitOrder::Idle:
    default:
        StopMovement();
        break;
    }
}

void AFrontlineUnit::HoldPosition()
{
    MovePathPoints.Reset();
    MovePathIndex = 0;
    QueuedMoveWaypoints.Reset();
    PathRetryAccumulator = 0.0f;
    CurrentOrderTarget.Reset();
    bRepairOrderActive = false;
    ActionIntervalAccumulator = 0.0f;

    if (MovementDomain == EFrontlineMovementDomain::Air &&
        AirMovementState != EFrontlineAirMovementState::Grounded)
    {
        MoveDestination = GetActorLocation();
        AirMovementState = EFrontlineAirMovementState::Cruising;
        bMoveOrderActive = true;
        CurrentOrder = EFrontlineUnitOrder::Hold;
        return;
    }

    bMoveOrderActive = false;
    CurrentOrder = EFrontlineUnitOrder::Hold;
}

void AFrontlineUnit::SetSelected(const bool bInSelected)
{
    bSelected = bInSelected;

    if (VisualMesh)
    {
        VisualMesh->SetRelativeScale3D(bSelected ? BaseVisualScale * 1.14f : BaseVisualScale);
        VisualMesh->SetRenderCustomDepth(bSelected);
        VisualMesh->SetCustomDepthStencilValue(bFriendly ? 1 : 2);
    }
}
