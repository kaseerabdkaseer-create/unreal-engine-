#include "FrontlineBuilding.h"

#include "FrontlineDurabilityComponent.h"
#include "FrontlineUnit.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "UObject/ConstructorHelpers.h"

AFrontlineBuilding::AFrontlineBuilding()
{
    PrimaryActorTick.bCanEverTick = true;

    VisualMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BuildingBlockoutMesh"));
    SetRootComponent(VisualMesh);
    VisualMesh->SetCollisionProfileName(TEXT("BlockAll"));
    Durability = CreateDefaultSubobject<UFrontlineDurabilityComponent>(TEXT("Durability"));
    VisualMesh->SetCanEverAffectNavigation(true);

    static ConstructorHelpers::FObjectFinder<UStaticMesh> BlockoutMeshFinder(
        TEXT("/Engine/BasicShapes/Cube.Cube"));

    if (BlockoutMeshFinder.Succeeded())
    {
        this->BlockoutMesh = BlockoutMeshFinder.Object;
        VisualMesh->SetStaticMesh(BlockoutMeshFinder.Object);
    }

    static ConstructorHelpers::FObjectFinder<UStaticMesh> CommandHubAsset(TEXT("/Game/FRONTLINE/Buildings/SM_CommandHub.SM_CommandHub"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> WorkshopAsset(TEXT("/Game/FRONTLINE/Buildings/SM_Workshop.SM_Workshop"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> GeneratorAsset(TEXT("/Game/FRONTLINE/Buildings/SM_Generator.SM_Generator"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> ExtractorAsset(TEXT("/Game/FRONTLINE/Buildings/SM_Extractor.SM_Extractor"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> RelayAsset(TEXT("/Game/FRONTLINE/Buildings/SM_RelayBeacon.SM_RelayBeacon"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> BastionAsset(TEXT("/Game/FRONTLINE/Buildings/SM_Bastion.SM_Bastion"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> ResearchAsset(TEXT("/Game/FRONTLINE/Buildings/SM_ResearchLab.SM_ResearchLab"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> HangarAsset(TEXT("/Game/FRONTLINE/Buildings/SM_Hangar.SM_Hangar"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> WarehouseAsset(TEXT("/Game/FRONTLINE/Buildings/SM_Warehouse.SM_Warehouse"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> TradeAsset(TEXT("/Game/FRONTLINE/Buildings/SM_TradeExchange.SM_TradeExchange"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> StrategicSystemsComplexAsset(
        TEXT("/Game/FRONTLINE/Buildings/SM_StrategicSystemsComplex.SM_StrategicSystemsComplex"));

    if (CommandHubAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::CommandHub, CommandHubAsset.Object);
    if (WorkshopAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::Workshop, WorkshopAsset.Object);
    if (GeneratorAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::Generator, GeneratorAsset.Object);
    if (ExtractorAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::Extractor, ExtractorAsset.Object);
    if (RelayAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::RelayBeacon, RelayAsset.Object);
    if (BastionAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::Bastion, BastionAsset.Object);
    if (ResearchAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::ResearchLab, ResearchAsset.Object);
    if (HangarAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::Hangar, HangarAsset.Object);
    if (WarehouseAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::Warehouse, WarehouseAsset.Object);
    if (TradeAsset.Succeeded()) BuildingVisuals.Add(EFrontlineBuildingType::TradeExchange, TradeAsset.Object);
    if (StrategicSystemsComplexAsset.Succeeded())
    {
        BuildingVisuals.Add(EFrontlineBuildingType::StrategicSystemsComplex, StrategicSystemsComplexAsset.Object);
    }

    ModelHeight = GetDefaultModelHeight(BuildingType);
    UpdateVisualScale();
}

void AFrontlineBuilding::SetAuthoredStaticMesh(UStaticMesh* InMesh)
{
    if (!IsValid(InMesh) || !VisualMesh)
    {
        return;
    }

    // Keep the authored map's mesh, pivot, scale and actor transform intact.
    VisualMesh->SetStaticMesh(InMesh);
    VisualMesh->SetRelativeLocation(FVector::ZeroVector);
    VisualMesh->SetRelativeRotation(FRotator::ZeroRotator);
    VisualMesh->SetRelativeScale3D(FVector::OneVector);
    VisualMesh->SetCollisionProfileName(TEXT("BlockAll"));
    VisualMesh->SetCollisionEnabled(
        BuildingState == EFrontlineBuildingState::Complete
            ? ECollisionEnabled::QueryAndPhysics
            : ECollisionEnabled::QueryOnly);
    VisualMesh->SetCanEverAffectNavigation(true);
}

void AFrontlineBuilding::Tick(const float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);

    if (BuildingState != EFrontlineBuildingState::Constructing ||
        DeltaSeconds <= 0.0f || !IsOperational())
    {
        return;
    }

    // Every facility has a baseline fabrication rate. An Engineer at the
    // assigned worksite accelerates it, and a nearby Surveyor adds logistics support.
    float ConstructionRate = 1.0f;
    if (bFriendly && bHasEngineerConstructionSupport)
    {
        AFrontlineUnit* Engineer = AssignedConstructionEngineer.Get();
        if (!IsValid(Engineer) || !Engineer->IsOperational() ||
            !Engineer->IsFriendly() || Engineer->GetUnitRole() != EFrontlineUnitRole::Engineer)
        {
            AssignedConstructionEngineer.Reset();
            Engineer = nullptr;
        }

        // Reconnect saved work orders at a limited cadence after loading.
        ConstructionEngineerRebindTimer = FMath::Max(0.0f, ConstructionEngineerRebindTimer - DeltaSeconds);
        if (!IsValid(Engineer) && !ConstructionWorkLocation.IsNearlyZero() &&
            GetWorld() && ConstructionEngineerRebindTimer <= 0.0f)
        {
            ConstructionEngineerRebindTimer = 0.5f;
            for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
            {
                AFrontlineUnit* Candidate = *It;
                if (!IsValid(Candidate) || !Candidate->IsOperational() ||
                    !Candidate->IsFriendly() || Candidate->GetUnitRole() != EFrontlineUnitRole::Engineer)
                {
                    continue;
                }

                const bool bMovingToSavedWorksite =
                    Candidate->GetCurrentOrder() == EFrontlineUnitOrder::Move &&
                    FVector::Dist2D(Candidate->GetMoveDestination(), ConstructionWorkLocation) <= 400.0f;
                const bool bAlreadyAtSavedWorksite =
                    FVector::Dist2D(Candidate->GetActorLocation(), ConstructionWorkLocation) <= 220.0f;
                if (bMovingToSavedWorksite || bAlreadyAtSavedWorksite)
                {
                    Engineer = Candidate;
                    AssignedConstructionEngineer = Candidate;
                    break;
                }
            }
        }

        if (IsValid(Engineer))
        {
            const float WorksiteDistance = FVector::Dist2D(
                Engineer->GetActorLocation(),
                ConstructionWorkLocation);
            if (WorksiteDistance <= 220.0f)
            {
                if (Engineer->GetCurrentOrder() == EFrontlineUnitOrder::Move)
                {
                    Engineer->StopMovement();
                }
                ConstructionRate += 0.65f;
            }
            else if (Engineer->GetCurrentOrder() != EFrontlineUnitOrder::Move ||
                FVector::Dist2D(Engineer->GetMoveDestination(), ConstructionWorkLocation) > 400.0f)
            {
                // A manual order releases the worksite assignment; base construction continues.
                AssignedConstructionEngineer.Reset();
            }
        }

        bool bSurveyorSupportNearby = false;
        if (GetWorld())
        {
            const float SupportRadius = static_cast<float>(
                FMath::Max(FootprintCells.X, FootprintCells.Y)) * 150.0f + 600.0f;
            for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
            {
                const AFrontlineUnit* Candidate = *It;
                if (!IsValid(Candidate) || !Candidate->IsOperational() ||
                    !Candidate->IsFriendly() || Candidate->GetUnitRole() != EFrontlineUnitRole::Surveyor)
                {
                    continue;
                }
                if (FVector::Dist2D(Candidate->GetActorLocation(), GetActorLocation()) <= SupportRadius)
                {
                    bSurveyorSupportNearby = true;
                    break;
                }
            }
        }
        if (bSurveyorSupportNearby)
        {
            ConstructionRate += 0.20f;
        }
    }

    ConstructionProgress = FMath::Clamp(
        ConstructionProgress + (DeltaSeconds * ConstructionRate / ConstructionDuration),
        0.0f,
        1.0f);

    if (ConstructionProgress >= 1.0f)
    {
        BuildingState = EFrontlineBuildingState::Complete;
        if (VisualMesh)
        {
            VisualMesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        }
        if (AFrontlineUnit* Engineer = AssignedConstructionEngineer.Get();
            IsValid(Engineer) && Engineer->GetCurrentOrder() == EFrontlineUnitOrder::Move)
        {
            Engineer->StopMovement();
        }
        AssignedConstructionEngineer.Reset();
        ConstructionEngineerRebindTimer = 0.0f;
        UpdateAirfieldVisuals();
    }
}

void AFrontlineBuilding::ConfigureBuilding(
    const EFrontlineBuildingType InType,
    const bool bInFriendly,
    const FIntPoint InFootprint,
    const int64 InAlloyCost,
    const int64 InEnergyCost,
    const float InConstructionSeconds,
    const float InModelHeight)
{
    BuildingType = InType;
    bFriendly = bInFriendly;
    FootprintCells = FIntPoint(
        FMath::Max(1, InFootprint.X),
        FMath::Max(1, InFootprint.Y));
    AlloyBuildCost = FMath::Max<int64>(0, InAlloyCost);
    EnergyBuildCost = FMath::Max<int64>(0, InEnergyCost);
    ConstructionDuration = FMath::Max(0.1f, InConstructionSeconds);
    ModelHeight = InModelHeight > 0.0f ? InModelHeight : GetDefaultModelHeight(BuildingType);

    UpdateVisualScale();
    UpdateAirfieldVisuals();
}

float AFrontlineBuilding::GetDefaultModelHeight(const EFrontlineBuildingType Type)
{
    switch (Type)
    {
    case EFrontlineBuildingType::CommandHub: return 1000.0f;
    case EFrontlineBuildingType::Workshop: return 650.0f;
    case EFrontlineBuildingType::Generator: return 500.0f;
    case EFrontlineBuildingType::Extractor: return 520.0f;
    case EFrontlineBuildingType::RelayBeacon: return 900.0f;
    case EFrontlineBuildingType::Bastion: return 500.0f;
    case EFrontlineBuildingType::ResearchLab: return 650.0f;
    case EFrontlineBuildingType::Hangar: return 750.0f;
    case EFrontlineBuildingType::Warehouse: return 520.0f;
    case EFrontlineBuildingType::TradeExchange: return 500.0f;
    default: return 450.0f;
    }
}

void AFrontlineBuilding::BeginConstruction()
{
    BuildingState = EFrontlineBuildingState::Constructing;
    ConstructionProgress = 0.0f;

    if (VisualMesh)
    {
        VisualMesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    }
    UpdateAirfieldVisuals();
}

void AFrontlineBuilding::EnableEngineerConstructionSupport()
{
    bHasEngineerConstructionSupport = bFriendly;
    ConstructionWorkLocation = FVector::ZeroVector;
    AssignedConstructionEngineer.Reset();
}

bool AFrontlineBuilding::AssignConstructionEngineer(AFrontlineUnit* Engineer)
{
    if (!bFriendly || !bHasEngineerConstructionSupport ||
        BuildingState != EFrontlineBuildingState::Constructing || !IsOperational() ||
        !IsValid(Engineer) || !Engineer->IsOperational() ||
        !Engineer->IsFriendly() || Engineer->GetUnitRole() != EFrontlineUnitRole::Engineer)
    {
        return false;
    }

    FVector WorkDirection = (Engineer->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
    if (WorkDirection.IsNearlyZero())
    {
        WorkDirection = GetActorForwardVector().GetSafeNormal2D();
    }

    const float WorkOffset =
        static_cast<float>(FMath::Max(FootprintCells.X, FootprintCells.Y)) * 150.0f + 350.0f;
    ConstructionWorkLocation = GetActorLocation() + WorkDirection * WorkOffset;
    ConstructionWorkLocation.Z = Engineer->GetActorLocation().Z;
    AssignedConstructionEngineer = Engineer;
    Engineer->IssueMoveOrder(ConstructionWorkLocation);
    return true;
}

void AFrontlineBuilding::SetConstructionProgress(const float NewProgress)
{
    ConstructionProgress = FMath::Clamp(NewProgress, 0.0f, 1.0f);
    BuildingState = ConstructionProgress >= 1.0f
        ? EFrontlineBuildingState::Complete
        : EFrontlineBuildingState::Constructing;

    if (VisualMesh)
    {
        VisualMesh->SetCollisionEnabled(
            BuildingState == EFrontlineBuildingState::Complete
                ? ECollisionEnabled::QueryAndPhysics
                : ECollisionEnabled::QueryOnly);
    }
    UpdateAirfieldVisuals();
}

void AFrontlineBuilding::SetPlacementPreviewVisual(const bool bEnablePreview, const bool bCanPlace)
{
    bIsPlacementPreview = bEnablePreview;
    if (!VisualMesh)
    {
        UpdateAirfieldVisuals();
        return;
    }

    if (bIsPlacementPreview)
    {
        VisualMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        VisualMesh->SetGenerateOverlapEvents(false);
        VisualMesh->SetRenderCustomDepth(true);
        VisualMesh->SetCustomDepthStencilValue(bCanPlace ? 1 : 2);
    }
    else
    {
        VisualMesh->SetCollisionEnabled(
            BuildingState == EFrontlineBuildingState::Complete
                ? ECollisionEnabled::QueryAndPhysics
                : ECollisionEnabled::QueryOnly);
        VisualMesh->SetGenerateOverlapEvents(true);
        VisualMesh->SetRenderCustomDepth(bSelected);
        VisualMesh->SetCustomDepthStencilValue(bFriendly ? 1 : 2);
    }
    UpdateAirfieldVisuals();
}

bool AFrontlineBuilding::IsOperational() const
{
    return !bIsPlacementPreview &&
        IsValid(Durability) &&
        !Durability->IsDisabled() &&
        BuildingState != EFrontlineBuildingState::Disabled;
}

float AFrontlineBuilding::GetCurrentIntegrity() const
{
    return Durability ? Durability->GetCurrentIntegrity() : 0.0f;
}

float AFrontlineBuilding::GetMaximumIntegrity() const
{
    return Durability ? Durability->GetMaximumIntegrity() : 0.0f;
}

int32 AFrontlineBuilding::GetAssignedAircraftCount() const
{
    if (BuildingType != EFrontlineBuildingType::Hangar || !GetWorld())
    {
        return 0;
    }

    int32 Count = 0;
    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && Unit->GetMovementDomain() == EFrontlineMovementDomain::Air &&
            Unit->IsFriendly() == bFriendly && Unit->HasHomeAirbaseAssignment() &&
            Unit->GetHomeAirbaseLocation().Equals(GetActorLocation(), 25.0f))
        {
            ++Count;
        }
    }
    return Count;
}

bool AFrontlineBuilding::IsAircraftParkingSlotAvailable(
    const int32 SlotIndex,
    const AFrontlineUnit* IgnoredUnit) const
{
    if (BuildingType != EFrontlineBuildingType::Hangar ||
        !IsOperational() || !IsConstructionComplete() ||
        SlotIndex < 0 || SlotIndex >= GetAircraftParkingCapacity() || !GetWorld())
    {
        return false;
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit) || Unit == IgnoredUnit ||
            Unit->GetMovementDomain() != EFrontlineMovementDomain::Air ||
            Unit->IsFriendly() != bFriendly || !Unit->HasHomeAirbaseAssignment())
        {
            continue;
        }

        if (Unit->GetHomeAirbaseLocation().Equals(GetActorLocation(), 25.0f) &&
            Unit->GetHomeAirbaseParkingSlot() == SlotIndex)
        {
            return false;
        }
    }
    return true;
}

int32 AFrontlineBuilding::FindAvailableAircraftParkingSlot(const AFrontlineUnit* IgnoredUnit) const
{
    for (int32 Slot = 0; Slot < GetAircraftParkingCapacity(); ++Slot)
    {
        if (IsAircraftParkingSlotAvailable(Slot, IgnoredUnit))
        {
            return Slot;
        }
    }
    return INDEX_NONE;
}

FVector AFrontlineBuilding::GetAircraftParkingLocation(const int32 SlotIndex) const
{
    if (BuildingType != EFrontlineBuildingType::Hangar ||
        SlotIndex < 0 || SlotIndex >= GetAircraftParkingCapacity())
    {
        return GetActorLocation();
    }

    const int32 Row = SlotIndex / 2;
    const float Side = (SlotIndex % 2 == 0) ? -1.0f : 1.0f;
    FVector ParkingLocation = GetActorLocation() +
        GetActorForwardVector() * (ModelHeight * 0.5f + 1100.0f + static_cast<float>(Row) * 1250.0f) +
        GetActorRightVector() * (Side * 780.0f);
    ParkingLocation.Z = GetActorLocation().Z - ModelHeight * 0.5f;
    return ParkingLocation;
}

void AFrontlineBuilding::SetRallyPoint(const FVector& WorldLocation)
{
    RallyPoint = FVector(WorldLocation.X, WorldLocation.Y, 0.0f);
    bHasRallyPoint = true;
}

void AFrontlineBuilding::ClearRallyPoint()
{
    bHasRallyPoint = false;
    RallyPoint = FVector::ZeroVector;
}

bool AFrontlineBuilding::SetSelected(const bool bInSelected)
{
    bSelected = bInSelected;

    if (VisualMesh)
    {
        VisualMesh->SetRenderCustomDepth(bSelected);
        VisualMesh->SetCustomDepthStencilValue(bFriendly ? 1 : 2);
    }

    return bSelected;
}

void AFrontlineBuilding::RestorePersistentState(
    const EFrontlineBuildingType InType,
    const EFrontlineBuildingState InState,
    const bool bInFriendly,
    const FIntPoint InFootprint,
    const int64 InAlloyCost,
    const int64 InEnergyCost,
    const float InConstructionDuration,
    const float InConstructionProgress,
    const bool bInHasRallyPoint,
    const FVector& InRallyPoint,
    const float InModelHeight,
    const bool bInHasEngineerConstructionSupport,
    const FVector InConstructionWorkLocation)
{
    ConfigureBuilding(
        InType,
        bInFriendly,
        InFootprint,
        InAlloyCost,
        InEnergyCost,
        InConstructionDuration,
        InModelHeight > 0.0f ? InModelHeight : GetDefaultModelHeight(InType));

    ConstructionProgress = FMath::Clamp(InConstructionProgress, 0.0f, 1.0f);
    BuildingState = InState;
    if (BuildingState == EFrontlineBuildingState::Complete)
    {
        ConstructionProgress = 1.0f;
    }
    else if (BuildingState == EFrontlineBuildingState::Constructing)
    {
        ConstructionProgress = FMath::Min(ConstructionProgress, 0.999f);
    }

    bHasRallyPoint = bInHasRallyPoint;
    RallyPoint = bHasRallyPoint ? InRallyPoint : FVector::ZeroVector;
    bHasEngineerConstructionSupport = bFriendly && bInHasEngineerConstructionSupport &&
        BuildingState == EFrontlineBuildingState::Constructing;
    ConstructionWorkLocation = bHasEngineerConstructionSupport
        ? InConstructionWorkLocation
        : FVector::ZeroVector;
    AssignedConstructionEngineer.Reset();

    if (VisualMesh)
    {
        VisualMesh->SetCollisionEnabled(
            BuildingState == EFrontlineBuildingState::Complete
                ? ECollisionEnabled::QueryAndPhysics
                : ECollisionEnabled::QueryOnly);
    }
    UpdateAirfieldVisuals();
}

void AFrontlineBuilding::UpdateVisualScale()
{
    switch (BuildingType)
    {
    case EFrontlineBuildingType::CommandHub: BaseVisualScale = FVector(7.5f, 6.5f, 3.5f); break;
    case EFrontlineBuildingType::Workshop: BaseVisualScale = FVector(6.0f, 4.8f, 2.8f); break;
    case EFrontlineBuildingType::Generator: BaseVisualScale = FVector(3.2f, 3.2f, 2.5f); break;
    case EFrontlineBuildingType::Extractor: BaseVisualScale = FVector(3.8f, 3.8f, 2.1f); break;
    case EFrontlineBuildingType::RelayBeacon: BaseVisualScale = FVector(2.0f, 2.0f, 4.0f); break;
    case EFrontlineBuildingType::Bastion: BaseVisualScale = FVector(4.8f, 4.8f, 3.0f); break;
    case EFrontlineBuildingType::ResearchLab: BaseVisualScale = FVector(5.2f, 5.2f, 3.4f); break;
    case EFrontlineBuildingType::Hangar: BaseVisualScale = FVector(7.0f, 6.0f, 3.0f); break;
    case EFrontlineBuildingType::Warehouse: BaseVisualScale = FVector(5.8f, 5.2f, 2.8f); break;
    case EFrontlineBuildingType::TradeExchange: BaseVisualScale = FVector(4.4f, 4.4f, 2.6f); break;
    default: BaseVisualScale = FVector(4.0f, 4.0f, 1.5f); break;
    }

    if (!VisualMesh)
    {
        return;
    }

    if (const TObjectPtr<UStaticMesh>* Asset = BuildingVisuals.Find(BuildingType);
        Asset && IsValid(*Asset))
    {
        VisualMesh->SetStaticMesh(*Asset);
        const FVector LocalSize = (*Asset)->GetBoundingBox().GetSize();
        if (LocalSize.X > KINDA_SMALL_NUMBER &&
            LocalSize.Y > KINDA_SMALL_NUMBER &&
            LocalSize.Z > KINDA_SMALL_NUMBER)
        {
            const FVector TargetSize(
                static_cast<float>(FootprintCells.X) * 300.0f * 0.88f,
                static_cast<float>(FootprintCells.Y) * 300.0f * 0.88f,
                ModelHeight);
            BaseVisualScale = TargetSize / LocalSize;
            VisualMesh->SetRelativeLocation(FVector(0.0f, 0.0f, -ModelHeight * 0.5f));
            VisualMesh->SetRelativeScale3D(bSelected ? BaseVisualScale * 1.05f : BaseVisualScale);
            return;
        }
    }

    if (BlockoutMesh)
    {
        VisualMesh->SetStaticMesh(BlockoutMesh);
    }
    VisualMesh->SetRelativeLocation(FVector::ZeroVector);
    VisualMesh->SetRelativeScale3D(bSelected ? BaseVisualScale * 1.05f : BaseVisualScale);
}


void AFrontlineBuilding::UpdateAirfieldVisuals()
{
    const bool bIsHangar = BuildingType == EFrontlineBuildingType::Hangar;
    const bool bShowAirfield = bIsHangar &&
        BuildingState == EFrontlineBuildingState::Complete &&
        !bIsPlacementPreview;

    if (!bIsHangar || !VisualMesh || !GetWorld())
    {
        if (AirfieldApronVisual) AirfieldApronVisual->SetVisibility(false, true);
        if (AirfieldRunwayVisual) AirfieldRunwayVisual->SetVisibility(false, true);
        if (AirTrafficControlTowerVisual) AirTrafficControlTowerVisual->SetVisibility(false, true);
        return;
    }

    const auto EnsureVisual = [this](
        TObjectPtr<UStaticMeshComponent>& Component,
        const FName ComponentName,
        const TCHAR* AssetPath)
    {
        if (Component)
        {
            return;
        }

        UStaticMesh* Asset = LoadObject<UStaticMesh>(nullptr, AssetPath);
        if (!Asset)
        {
            return;
        }

        UStaticMeshComponent* NewComponent = NewObject<UStaticMeshComponent>(this, ComponentName);
        if (!NewComponent)
        {
            return;
        }

        NewComponent->SetupAttachment(VisualMesh);
        NewComponent->SetStaticMesh(Asset);
        NewComponent->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        NewComponent->SetCanEverAffectNavigation(false);
        NewComponent->SetGenerateOverlapEvents(false);
        NewComponent->SetMobility(EComponentMobility::Movable);
        NewComponent->SetCastShadow(true);
        NewComponent->SetAbsolute(false, false, true);
        NewComponent->RegisterComponent();
        Component = NewComponent;
    };

    EnsureVisual(
        AirfieldApronVisual,
        TEXT("AirfieldApronVisual"),
        TEXT("/Game/FRONTLINE/Environment/SM_AirfieldApron.SM_AirfieldApron"));
    EnsureVisual(
        AirfieldRunwayVisual,
        TEXT("AirfieldRunwayVisual"),
        TEXT("/Game/FRONTLINE/Environment/SM_AirfieldRunway.SM_AirfieldRunway"));
    EnsureVisual(
        AirTrafficControlTowerVisual,
        TEXT("AirTrafficControlTowerVisual"),
        TEXT("/Game/FRONTLINE/Environment/SM_AirTrafficControlTower.SM_AirTrafficControlTower"));

    const float GroundZ = GetActorLocation().Z - ModelHeight * 0.5f;
    const FRotator AirfieldRotation(0.0f, GetActorRotation().Yaw - 90.0f, 0.0f);
    const FVector Forward = GetActorForwardVector();
    const FVector Right = GetActorRightVector();

    if (AirfieldApronVisual)
    {
        const FVector Location = GetActorLocation() + Forward * 2100.0f;
        AirfieldApronVisual->SetWorldTransform(FTransform(
            AirfieldRotation, FVector(Location.X, Location.Y, GroundZ), FVector::OneVector));
        AirfieldApronVisual->SetVisibility(bShowAirfield, true);
    }
    if (AirfieldRunwayVisual)
    {
        const FVector Location = GetActorLocation() + Forward * 8500.0f;
        AirfieldRunwayVisual->SetWorldTransform(FTransform(
            AirfieldRotation, FVector(Location.X, Location.Y, GroundZ), FVector::OneVector));
        AirfieldRunwayVisual->SetVisibility(bShowAirfield, true);
    }
    if (AirTrafficControlTowerVisual)
    {
        const FVector Location = GetActorLocation() + Forward * 2200.0f + Right * 3400.0f;
        AirTrafficControlTowerVisual->SetWorldTransform(FTransform(
            GetActorRotation(), FVector(Location.X, Location.Y, GroundZ), FVector::OneVector));
        AirTrafficControlTowerVisual->SetVisibility(bShowAirfield, true);
    }
}
