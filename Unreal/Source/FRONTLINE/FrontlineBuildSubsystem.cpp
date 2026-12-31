#include "FrontlineBuildSubsystem.h"

#include "FrontlineCapacitySubsystem.h"
#include "FrontlineCommandDoctrineSubsystem.h"

#include "FrontlineEconomySubsystem.h"
#include "FrontlineResourceDeposit.h"
#include "FrontlineUnit.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Math/RotationMatrix.h"

bool UFrontlineBuildSubsystem::GetBuildingPlan(
    const EFrontlineBuildingType Type,
    FFrontlineBuildingPlan& OutPlan,
    FText& OutFailureReason) const
{
    OutFailureReason = FText::GetEmpty();
    if (!FindBuildingPlan(Type, OutPlan))
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingUnavailable", "This facility is not available for construction.");
        return false;
    }
    return true;
}

FVector UFrontlineBuildSubsystem::SnapLocationToBuildGrid(const FVector& WorldLocation) const
{
    const float SafeCellSize = FMath::Max(50.0f, GridCellSize);
    return FVector(
        FMath::GridSnap(WorldLocation.X, SafeCellSize),
        FMath::GridSnap(WorldLocation.Y, SafeCellSize),
        WorldLocation.Z);
}

bool UFrontlineBuildSubsystem::CanPlaceBuilding(
    const EFrontlineBuildingType Type,
    const FVector& WorldLocation,
    const float YawDegrees,
    const AFrontlineBuilding* IgnoredBuilding,
    FText& OutFailureReason) const
{
    OutFailureReason = FText::GetEmpty();

    FFrontlineBuildingPlan Plan;
    if (!FindBuildingPlan(Type, Plan))
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "InvalidBuildingType", "This facility cannot be placed here.");
        return false;
    }

    const UFrontlineCapacitySubsystem* Capacity =
        GetWorld() ? GetWorld()->GetSubsystem<UFrontlineCapacitySubsystem>() : nullptr;
    if (!Capacity || !Capacity->CanBuildBuilding(Type, IgnoredBuilding, OutFailureReason))
    {
        if (!Capacity)
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingCapacityUnavailable", "The facility capacity service is unavailable.");
        }
        return false;
    }

    const FVector Snapped = SnapLocationToBuildGrid(WorldLocation);
    const FVector2D NewHalfExtents = GetFootprintHalfExtents(Plan.FootprintCells, GridCellSize, YawDegrees);
    const bool bNewHangar = Type == EFrontlineBuildingType::Hangar;
    FVector2D NewAirfieldCenter = FVector2D::ZeroVector;
    FVector2D NewAirfieldHalfExtents = FVector2D::ZeroVector;
    if (bNewHangar)
    {
        GetHangarAirfieldReservationBounds(Snapped, YawDegrees, NewAirfieldCenter, NewAirfieldHalfExtents);
        if (FMath::Abs(NewAirfieldCenter.X) + NewAirfieldHalfExtents.X > MapHalfExtent ||
            FMath::Abs(NewAirfieldCenter.Y) + NewAirfieldHalfExtents.Y > MapHalfExtent)
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "HangarAirfieldOutsideBuildArea", "The complete Hangar airfield must fit inside the build area.");
            return false;
        }
    }

    if (FMath::Abs(Snapped.X) + NewHalfExtents.X > MapHalfExtent ||
        FMath::Abs(Snapped.Y) + NewHalfExtents.Y > MapHalfExtent)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "OutsideBuildArea", "The location is outside the build area.");
        return false;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Existing = *It;
        if (!IsValid(Existing) || Existing->IsPlacementPreview() || Existing == IgnoredBuilding || !Existing->IsOperational())
        {
            continue;
        }

        const FVector ExistingLocation = Existing->GetActorLocation();
        const FVector2D ExistingHalfExtents = GetFootprintHalfExtents(
            Existing->GetFootprintCells(),
            GridCellSize,
            Existing->GetActorRotation().Yaw);

        const float DeltaX = FMath::Abs(Snapped.X - ExistingLocation.X);
        const float DeltaY = FMath::Abs(Snapped.Y - ExistingLocation.Y);
        const float SafetyGap = 60.0f;

        if (DeltaX < NewHalfExtents.X + ExistingHalfExtents.X + SafetyGap &&
            DeltaY < NewHalfExtents.Y + ExistingHalfExtents.Y + SafetyGap)
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingFootprintBlocked", "Another facility occupies this space.");
            return false;
        }

        const bool bExistingHangar = Existing->GetBuildingType() == EFrontlineBuildingType::Hangar;
        if (bExistingHangar)
        {
            FVector2D ExistingAirfieldCenter;
            FVector2D ExistingAirfieldHalfExtents;
            GetHangarAirfieldReservationBounds(
                ExistingLocation,
                Existing->GetActorRotation().Yaw,
                ExistingAirfieldCenter,
                ExistingAirfieldHalfExtents);
            if (DoBuildBoundsOverlap(
                FVector2D(Snapped.X, Snapped.Y), NewHalfExtents,
                ExistingAirfieldCenter, ExistingAirfieldHalfExtents, SafetyGap))
            {
                OutFailureReason = NSLOCTEXT("FRONTLINE", "HangarAirfieldReserved", "This space is reserved for an existing Hangar apron, runway and control tower.");
                return false;
            }
        }

        if (bNewHangar && DoBuildBoundsOverlap(
            NewAirfieldCenter, NewAirfieldHalfExtents,
            FVector2D(ExistingLocation.X, ExistingLocation.Y), ExistingHalfExtents, SafetyGap))
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "HangarAirfieldBlocked", "The Hangar airfield would overlap another facility.");
            return false;
        }

        if (bNewHangar && bExistingHangar)
        {
            FVector2D ExistingAirfieldCenter;
            FVector2D ExistingAirfieldHalfExtents;
            GetHangarAirfieldReservationBounds(
                ExistingLocation,
                Existing->GetActorRotation().Yaw,
                ExistingAirfieldCenter,
                ExistingAirfieldHalfExtents);
            if (DoBuildBoundsOverlap(
                NewAirfieldCenter, NewAirfieldHalfExtents,
                ExistingAirfieldCenter, ExistingAirfieldHalfExtents, SafetyGap))
            {
                OutFailureReason = NSLOCTEXT("FRONTLINE", "HangarAirfieldOverlap", "The two Hangar airfield reservations would overlap.");
                return false;
            }
        }
    }

    for (TActorIterator<AFrontlineResourceDeposit> It(GetWorld()); It; ++It)
    {
        const AFrontlineResourceDeposit* Deposit = *It;
        if (!IsValid(Deposit))
        {
            continue;
        }

        const FVector DepositLocation = Deposit->GetActorLocation();
        if (bNewHangar && DoBuildBoundsOverlap(
            NewAirfieldCenter, NewAirfieldHalfExtents,
            FVector2D(DepositLocation.X, DepositLocation.Y), FVector2D(280.0f, 280.0f), 120.0f))
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "HangarAirfieldDepositBlocked", "The Hangar airfield must leave resource deposits accessible.");
            return false;
        }
        if (FMath::Abs(Snapped.X - DepositLocation.X) < NewHalfExtents.X + 280.0f &&
            FMath::Abs(Snapped.Y - DepositLocation.Y) < NewHalfExtents.Y + 280.0f)
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "DepositFootprintBlocked", "Resource fields must remain accessible.");
            return false;
        }
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit))
        {
            continue;
        }

        const FVector UnitLocation = Unit->GetActorLocation();
        if (FMath::Abs(Snapped.X - UnitLocation.X) < NewHalfExtents.X + 100.0f &&
            FMath::Abs(Snapped.Y - UnitLocation.Y) < NewHalfExtents.Y + 100.0f)
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "UnitFootprintBlocked", "Move nearby units before placing a facility.");
            return false;
        }
    }

    return true;
}

AFrontlineBuilding* UFrontlineBuildSubsystem::TryPlaceBuilding(
    const EFrontlineBuildingType Type,
    const FVector& WorldLocation,
    const float YawDegrees,
    FText& OutFailureReason)
{
    OutFailureReason = FText::GetEmpty();

    FFrontlineBuildingPlan Plan;
    if (!FindBuildingPlan(Type, Plan) || Type == EFrontlineBuildingType::CommandHub)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "CannotBuildCommandHub", "The Command Hub is deployed with the operation.");
        return nullptr;
    }

    const float SnappedYaw = FMath::GridSnap(FMath::UnwindDegrees(YawDegrees), 90.0f);
    const FVector SnappedLocation = SnapLocationToBuildGrid(WorldLocation);
    if (!CanPlaceBuilding(Type, SnappedLocation, SnappedYaw, nullptr, OutFailureReason))
    {
        return nullptr;
    }

    UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
    UFrontlineEconomySubsystem* Economy =
        GameInstance ? GameInstance->GetSubsystem<UFrontlineEconomySubsystem>() : nullptr;

    if (!Economy)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "EconomyUnavailable", "The economy service is unavailable.");
        return nullptr;
    }

    const UFrontlineCommandDoctrineSubsystem* Doctrine =
        GameInstance ? GameInstance->GetSubsystem<UFrontlineCommandDoctrineSubsystem>() : nullptr;
    const float CostMultiplier = Doctrine ? Doctrine->GetBuildingCostMultiplier() : 1.0f;
    const int64 AlloyCost = FMath::Max<int64>(
        0,
        static_cast<int64>(FMath::CeilToDouble(static_cast<double>(Plan.AlloyCost) * CostMultiplier)));
    const int64 EnergyCost = FMath::Max<int64>(
        0,
        static_cast<int64>(FMath::CeilToDouble(static_cast<double>(Plan.EnergyCost) * CostMultiplier)));

    if (!Economy->TrySpendResourceBundle(AlloyCost, EnergyCost, OutFailureReason))
    {
        return nullptr;
    }

    const FVector SpawnLocation(
        SnappedLocation.X,
        SnappedLocation.Y,
        GetGroundPlaneHeight() + Plan.ModelHeight * 0.5f);

    FActorSpawnParameters SpawnParameters;
    SpawnParameters.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

    AFrontlineBuilding* Building = GetWorld()->SpawnActor<AFrontlineBuilding>(
        AFrontlineBuilding::StaticClass(),
        SpawnLocation,
        FRotator(0.0f, SnappedYaw, 0.0f),
        SpawnParameters);

    if (!IsValid(Building))
    {
        // Refund if world creation failed after the atomic cost check.
        Economy->AddResource(EFrontlineResource::Alloy, AlloyCost);
        Economy->AddResource(EFrontlineResource::Energy, EnergyCost);
        OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingSpawnFailed", "The facility could not be deployed.");
        return nullptr;
    }

    Building->ConfigureBuilding(
        Type,
        true,
        Plan.FootprintCells,
        AlloyCost,
        EnergyCost,
        Plan.ConstructionSeconds,
        Plan.ModelHeight);
    // Player-built facilities require an Engineer at the site; AI facilities
    // retain their historical autonomous construction path.
    Building->EnableEngineerConstructionSupport();
    Building->BeginConstruction();
    return Building;
}

bool UFrontlineBuildSubsystem::TryMoveBuilding(
    AFrontlineBuilding* Building,
    const FVector& DesiredWorldLocation,
    const float RotationDeltaDegrees,
    FText& OutFailureReason)
{
    OutFailureReason = FText::GetEmpty();

    if (!IsValid(Building) || !Building->IsFriendly() || !Building->IsOperational() || !Building->IsConstructionComplete())
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingNotMovable", "Only completed friendly facilities can be moved.");
        return false;
    }

    if (Building->GetBuildingType() == EFrontlineBuildingType::CommandHub)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "CommandHubFixed", "The Command Hub cannot be moved.");
        return false;
    }

    const float NewYaw = FMath::GridSnap(
        FMath::UnwindDegrees(Building->GetActorRotation().Yaw + RotationDeltaDegrees),
        90.0f);
    const FVector Snapped = SnapLocationToBuildGrid(DesiredWorldLocation);

    if (!CanPlaceBuilding(
        Building->GetBuildingType(),
        Snapped,
        NewYaw,
        Building,
        OutFailureReason))
    {
        return false;
    }

    FFrontlineBuildingPlan Plan;
    if (!FindBuildingPlan(Building->GetBuildingType(), Plan))
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingPlanMissing", "The facility plan could not be loaded.");
        return false;
    }

    const FVector FinalLocation(
        Snapped.X,
        Snapped.Y,
        GetGroundPlaneHeight() + Plan.ModelHeight * 0.5f);

    Building->SetActorLocationAndRotation(
        FinalLocation,
        FRotator(0.0f, NewYaw, 0.0f),
        false,
        nullptr,
        ETeleportType::TeleportPhysics);
    return true;
}

bool UFrontlineBuildSubsystem::TryDismantleBuilding(
    AFrontlineBuilding* Building,
    FText& OutFailureReason)
{
    OutFailureReason = FText::GetEmpty();

    if (!IsValid(Building) || !Building->IsFriendly() || !Building->CanBeDismantled())
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "BuildingProtected", "This facility cannot be dismantled.");
        return false;
    }

    UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
    UFrontlineEconomySubsystem* Economy =
        GameInstance ? GameInstance->GetSubsystem<UFrontlineEconomySubsystem>() : nullptr;

    if (!Economy)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "EconomyUnavailableForSalvage", "The economy service is unavailable.");
        return false;
    }

    const float Progress = FMath::Clamp(Building->GetConstructionProgress(), 0.0f, 1.0f);
    const float RefundFraction = CompletedBuildingSalvageFraction * Progress;
    const int64 AlloyRefund = static_cast<int64>(static_cast<double>(Building->GetAlloyBuildCost()) * RefundFraction);
    const int64 EnergyRefund = static_cast<int64>(static_cast<double>(Building->GetEnergyBuildCost()) * RefundFraction);

    Economy->AddResource(EFrontlineResource::Alloy, AlloyRefund);
    Economy->AddResource(EFrontlineResource::Energy, EnergyRefund);
    Building->Destroy();
    return true;
}

bool UFrontlineBuildSubsystem::FindBuildingPlan(
    const EFrontlineBuildingType Type,
    FFrontlineBuildingPlan& OutPlan) const
{
    OutPlan = FFrontlineBuildingPlan();
    OutPlan.BuildingType = Type;

    switch (Type)
    {
    case EFrontlineBuildingType::Workshop:
        OutPlan.FootprintCells = FIntPoint(5, 4);
        OutPlan.AlloyCost = 210;
        OutPlan.EnergyCost = 120;
        OutPlan.ConstructionSeconds = 12.0f;
        OutPlan.ModelHeight = 650.0f;
        return true;
    case EFrontlineBuildingType::Generator:
        OutPlan.FootprintCells = FIntPoint(3, 3);
        OutPlan.AlloyCost = 115;
        OutPlan.EnergyCost = 85;
        OutPlan.ConstructionSeconds = 9.0f;
        OutPlan.ModelHeight = 500.0f;
        return true;
    case EFrontlineBuildingType::Extractor:
        OutPlan.FootprintCells = FIntPoint(3, 3);
        OutPlan.AlloyCost = 135;
        OutPlan.EnergyCost = 45;
        OutPlan.ConstructionSeconds = 9.0f;
        OutPlan.ModelHeight = 520.0f;
        return true;
    case EFrontlineBuildingType::RelayBeacon:
        OutPlan.FootprintCells = FIntPoint(2, 2);
        OutPlan.AlloyCost = 100;
        OutPlan.EnergyCost = 125;
        OutPlan.ConstructionSeconds = 8.0f;
        OutPlan.ModelHeight = 900.0f;
        return true;
    case EFrontlineBuildingType::Bastion:
        OutPlan.FootprintCells = FIntPoint(4, 4);
        OutPlan.AlloyCost = 230;
        OutPlan.EnergyCost = 150;
        OutPlan.ConstructionSeconds = 11.0f;
        OutPlan.ModelHeight = 500.0f;
        return true;
    case EFrontlineBuildingType::ResearchLab:
        OutPlan.FootprintCells = FIntPoint(5, 5);
        OutPlan.AlloyCost = 210;
        OutPlan.EnergyCost = 135;
        OutPlan.ConstructionSeconds = 15.0f;
        OutPlan.ModelHeight = 650.0f;
        return true;
    case EFrontlineBuildingType::Hangar:
        OutPlan.FootprintCells = FIntPoint(6, 5);
        OutPlan.AlloyCost = 265;
        OutPlan.EnergyCost = 170;
        OutPlan.ConstructionSeconds = 15.0f;
        OutPlan.ModelHeight = 750.0f;
        return true;
    case EFrontlineBuildingType::Warehouse:
        OutPlan.FootprintCells = FIntPoint(4, 4);
        OutPlan.AlloyCost = 190;
        OutPlan.EnergyCost = 95;
        OutPlan.ConstructionSeconds = 13.0f;
        OutPlan.ModelHeight = 520.0f;
        return true;
    case EFrontlineBuildingType::TradeExchange:
        OutPlan.FootprintCells = FIntPoint(4, 4);
        OutPlan.AlloyCost = 260;
        OutPlan.EnergyCost = 110;
        OutPlan.ConstructionSeconds = 14.0f;
        OutPlan.ModelHeight = 500.0f;
        return true;
    default:
        return false;
    }
}

FVector2D UFrontlineBuildSubsystem::GetFootprintHalfExtents(
    const FIntPoint& Footprint,
    const float CellSize,
    const float YawDegrees)
{
    const float HalfX = static_cast<float>(FMath::Max(1, Footprint.X)) * CellSize * 0.5f;
    const float HalfY = static_cast<float>(FMath::Max(1, Footprint.Y)) * CellSize * 0.5f;
    const float NormalizedYaw = FMath::Abs(FMath::Fmod(FMath::Abs(YawDegrees), 180.0f));
    return NormalizedYaw > 45.0f && NormalizedYaw < 135.0f
        ? FVector2D(HalfY, HalfX)
        : FVector2D(HalfX, HalfY);
}

void UFrontlineBuildSubsystem::GetHangarAirfieldReservationBounds(
    const FVector& HangarLocation,
    const float YawDegrees,
    FVector2D& OutCenter,
    FVector2D& OutHalfExtents)
{
    // Combined local envelope: apron occupies forward 0.2..40 m and side -23..23 m;
    // runway occupies forward 40..130 m and side -12..12 m; tower extends side 28.5..39.5 m.
    constexpr float ForwardCenter = 6600.0f;
    constexpr float ForwardHalfExtent = 6400.0f;
    constexpr float RightCenter = 825.0f;
    constexpr float RightHalfExtent = 3125.0f;

    const FRotator Rotation(0.0f, YawDegrees, 0.0f);
    const FVector Forward = FRotationMatrix(Rotation).GetUnitAxis(EAxis::X);
    const FVector Right = FRotationMatrix(Rotation).GetUnitAxis(EAxis::Y);
    const FVector Center = HangarLocation + Forward * ForwardCenter + Right * RightCenter;

    OutCenter = FVector2D(Center.X, Center.Y);
    OutHalfExtents = FVector2D(
        FMath::Abs(Forward.X) * ForwardHalfExtent + FMath::Abs(Right.X) * RightHalfExtent,
        FMath::Abs(Forward.Y) * ForwardHalfExtent + FMath::Abs(Right.Y) * RightHalfExtent);
}

bool UFrontlineBuildSubsystem::DoBuildBoundsOverlap(
    const FVector2D& CenterA,
    const FVector2D& HalfExtentsA,
    const FVector2D& CenterB,
    const FVector2D& HalfExtentsB,
    const float SafetyGap)
{
    return FMath::Abs(CenterA.X - CenterB.X) < HalfExtentsA.X + HalfExtentsB.X + SafetyGap &&
        FMath::Abs(CenterA.Y - CenterB.Y) < HalfExtentsA.Y + HalfExtentsB.Y + SafetyGap;
}
