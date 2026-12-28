#include "FrontlineGameMode.h"

#include "FrontlineBuilding.h"
#include "FrontlineHUD.h"
#include "FrontlineObjectiveSubsystem.h"
#include "FrontlineRivalEconomySubsystem.h"

#include "FrontlinePlayerController.h"
#include "FrontlineResourceDeposit.h"
#include "FrontlineRelayBeacon.h"
#include "FrontlineRTSCameraPawn.h"
#include "FrontlineSurveyorUnit.h"
#include "FrontlineUnit.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"

AFrontlineGameMode::AFrontlineGameMode()
{
    PlayerControllerClass = AFrontlinePlayerController::StaticClass();
    DefaultPawnClass = AFrontlineRTSCameraPawn::StaticClass();
    HUDClass = AFrontlineHUD::StaticClass();
}

void AFrontlineGameMode::BeginPlay()
{
    Super::BeginPlay();

    // The operation-selection widget starts the world only after a player
    // chooses one of the five operation profiles.
    if (!bShowOperationSelection)
    {
        StartSelectedOperation(StartingOperation, StartingDifficulty, StartingTheatre);
    }
}

bool AFrontlineGameMode::StartOperation(const EFrontlineOperationId InOperation)
{
    return StartSelectedOperation(InOperation, StartingDifficulty, StartingTheatre);
}

bool AFrontlineGameMode::StartSelectedOperation(
    const EFrontlineOperationId InOperation,
    const EFrontlineDifficulty InDifficulty,
    const EFrontlineTheatreId InTheatre)
{
    if (bOperationStarted || !GetWorld())
    {
        return false;
    }

    UFrontlineObjectiveSubsystem* Objectives =
        GetWorld()->GetSubsystem<UFrontlineObjectiveSubsystem>();
    if (!Objectives)
    {
        return false;
    }

    StartingOperation = InOperation;
    StartingDifficulty = InDifficulty;
    StartingTheatre = InTheatre;
    Objectives->ConfigureOperation(StartingOperation, StartingDifficulty);

    if (UFrontlineRivalEconomySubsystem* RivalEconomy = GetWorld()->GetSubsystem<UFrontlineRivalEconomySubsystem>())
    {
        RivalEconomy->ConfigureDifficulty(StartingDifficulty, true);
    }

    bOperationStarted = true;
    if (bSpawnDevelopmentBlockout)
    {
        SpawnDevelopmentBlockout();
    }

    return true;
}

FString AFrontlineGameMode::GetTheatreDisplayName() const
{
    switch (StartingTheatre)
    {
    case EFrontlineTheatreId::CinderBasin: return TEXT("CINDER BASIN");
    case EFrontlineTheatreId::Frostline: return TEXT("FROSTLINE");
    case EFrontlineTheatreId::Redstone: return TEXT("REDSTONE");
    case EFrontlineTheatreId::Greenbelt: return TEXT("GREENBELT");
    case EFrontlineTheatreId::HarborDistrict: return TEXT("HARBOR DISTRICT");
    case EFrontlineTheatreId::FrontierTestRange:
    default:
        return TEXT("RELAY PLATEAU");
    }
}

void AFrontlineGameMode::SpawnDevelopmentBlockout()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    const bool bCinderBasin = StartingTheatre == EFrontlineTheatreId::CinderBasin;
    float TheatreYaw = 0.0f;
    FVector TheatreOffset = FVector::ZeroVector;
    switch (StartingTheatre)
    {
    case EFrontlineTheatreId::CinderBasin:
        TheatreYaw = -90.0f;
        TheatreOffset = FVector(800.0f, 700.0f, 0.0f);
        break;
    case EFrontlineTheatreId::Frostline:
        TheatreYaw = 180.0f;
        TheatreOffset = FVector(-600.0f, 1000.0f, 0.0f);
        break;
    case EFrontlineTheatreId::Redstone:
        TheatreYaw = 90.0f;
        TheatreOffset = FVector(900.0f, -600.0f, 0.0f);
        break;
    case EFrontlineTheatreId::Greenbelt:
        TheatreYaw = 32.0f;
        TheatreOffset = FVector(-450.0f, -800.0f, 0.0f);
        break;
    case EFrontlineTheatreId::HarborDistrict:
        TheatreYaw = -38.0f;
        TheatreOffset = FVector(350.0f, 950.0f, 0.0f);
        break;
    case EFrontlineTheatreId::FrontierTestRange:
    default:
        break;
    }

    const auto MapPoint = [TheatreYaw, TheatreOffset](const FVector& Point) -> FVector
    {
        return Point.RotateAngleAxis(TheatreYaw, FVector::UpVector) + TheatreOffset;
    };

    // Temporary, engine-native test floor; it is replaced by original theatre
    // terrain after the environment and map-content systems are ready.
    if (UStaticMesh* PlaneMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")))
    {
        const FTransform GroundTransform(
            FRotator::ZeroRotator,
            FVector(0.0f, 0.0f, -55.0f),
            FVector(900.0f, 900.0f, 1.0f));

        if (AStaticMeshActor* Ground = World->SpawnActor<AStaticMeshActor>(
            AStaticMeshActor::StaticClass(), GroundTransform))
        {
            UStaticMeshComponent* GroundMesh = Ground->GetStaticMeshComponent();
            GroundMesh->SetStaticMesh(PlaneMesh);
            GroundMesh->SetCollisionProfileName(TEXT("BlockAll"));
            GroundMesh->SetMobility(EComponentMobility::Static);
            GroundMesh->SetCastShadow(false);
        }
    }

    UStaticMesh* RidgeMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    const auto MapYaw = [TheatreYaw](const float LocalYaw) -> float
    {
        return LocalYaw + TheatreYaw;
    };

    const auto SpawnRidgeSegment = [World, RidgeMesh, MapPoint, MapYaw](
        const FVector& LocalLocation,
        const FVector& Scale,
        const float LocalYaw)
    {
        if (!RidgeMesh)
        {
            return;
        }

        const FTransform Transform(
            FRotator(0.0f, MapYaw(LocalYaw), 0.0f),
            MapPoint(LocalLocation),
            Scale);
        if (AStaticMeshActor* Ridge = World->SpawnActor<AStaticMeshActor>(
            AStaticMeshActor::StaticClass(), Transform))
        {
            if (UStaticMeshComponent* Mesh = Ridge->GetStaticMeshComponent())
            {
                Mesh->SetStaticMesh(RidgeMesh);
                Mesh->SetCollisionProfileName(TEXT("BlockAll"));
                Mesh->SetMobility(EComponentMobility::Static);
                Mesh->SetCastShadow(true);
                Ridge->Tags.AddUnique(FName(TEXT("FRONTLINE_NavBlocker")));
                Ridge->Tags.AddUnique(FName(TEXT("FRONTLINE_LineOfSightBlocker")));
            }
        }
    };

    // The two theatres use different ridge arrangements. Each segment leaves
    // a navigable flank, so the player can route around terrain instead of
    // tunnelling through the visible wall.
    if (bCinderBasin)
    {
        SpawnRidgeSegment(FVector(-10500.0f, 10500.0f, 260.0f), FVector(105.0f, 22.0f, 8.0f), 18.0f);
        SpawnRidgeSegment(FVector(10500.0f, -9000.0f, 300.0f), FVector(92.0f, 24.0f, 9.0f), -20.0f);
        SpawnRidgeSegment(FVector(18000.0f, 14500.0f, 220.0f), FVector(70.0f, 18.0f, 7.0f), 12.0f);
    }
    else
    {
        SpawnRidgeSegment(FVector(-11500.0f, 12500.0f, 220.0f), FVector(120.0f, 20.0f, 8.0f), -16.0f);
        SpawnRidgeSegment(FVector(9500.0f, -11500.0f, 260.0f), FVector(100.0f, 24.0f, 9.0f), 22.0f);
        SpawnRidgeSegment(FVector(20500.0f, 18500.0f, 180.0f), FVector(60.0f, 18.0f, 7.0f), -8.0f);
    }

    // Environment art is optional until the generated GLBs are imported in
    // Unreal Editor. Once imported, these modules dress the same authored
    // routes and automatically inherit map rotation for Cinder Basin.
    const auto SpawnEnvironmentAsset = [World, MapPoint, MapYaw](
        const TCHAR* AssetPath,
        const FVector& LocalLocation,
        const float LocalYaw,
        const bool bBlocksNavigation,
        const bool bOpensNavigation) -> AStaticMeshActor*
    {
        UStaticMesh* Asset = LoadObject<UStaticMesh>(nullptr, AssetPath);
        if (!Asset)
        {
            return nullptr;
        }

        const FTransform Transform(
            FRotator(0.0f, MapYaw(LocalYaw), 0.0f),
            MapPoint(LocalLocation),
            FVector::OneVector);
        AStaticMeshActor* Prop = World->SpawnActor<AStaticMeshActor>(
            AStaticMeshActor::StaticClass(), Transform);
        if (!IsValid(Prop))
        {
            return nullptr;
        }

        if (UStaticMeshComponent* Mesh = Prop->GetStaticMeshComponent())
        {
            Mesh->SetStaticMesh(Asset);
            Mesh->SetCollisionProfileName(
                bBlocksNavigation ? TEXT("BlockAll") : TEXT("NoCollision"));
            Mesh->SetMobility(EComponentMobility::Static);
            Mesh->SetCastShadow(true);
        }

        if (bBlocksNavigation)
        {
            Prop->Tags.AddUnique(FName(TEXT("FRONTLINE_NavBlocker")));
            Prop->Tags.AddUnique(FName(TEXT("FRONTLINE_LineOfSightBlocker")));
        }
        if (bOpensNavigation)
        {
            Prop->Tags.AddUnique(FName(TEXT("FRONTLINE_NavPassable")));
        }
        return Prop;
    };

    const TCHAR* RoadAssetPath = TEXT("/Game/FRONTLINE/Environment/SM_RoadStraight.SM_RoadStraight");
    SpawnEnvironmentAsset(RoadAssetPath, FVector(-15000.0f, -4200.0f, -105.0f), -45.0f, false, false);
    SpawnEnvironmentAsset(RoadAssetPath, FVector(-8500.0f, -7200.0f, -105.0f), -45.0f, false, false);
    SpawnEnvironmentAsset(RoadAssetPath, FVector(-1000.0f, -1000.0f, -105.0f), -45.0f, false, false);
    SpawnEnvironmentAsset(RoadAssetPath, FVector(6500.0f, 6500.0f, -105.0f), -45.0f, false, false);
    SpawnEnvironmentAsset(RoadAssetPath, FVector(14000.0f, 4200.0f, -105.0f), -45.0f, false, false);

    const TCHAR* RockAssetPath = TEXT("/Game/FRONTLINE/Environment/SM_RockyCover.SM_RockyCover");
    SpawnEnvironmentAsset(RockAssetPath, FVector(-2500.0f, 6200.0f, -55.0f), 20.0f, true, false);
    SpawnEnvironmentAsset(RockAssetPath, FVector(5200.0f, -4500.0f, -55.0f), -15.0f, true, false);

    const TCHAR* BarrierAssetPath = TEXT("/Game/FRONTLINE/Environment/SM_IndustrialBarrier.SM_IndustrialBarrier");
    SpawnEnvironmentAsset(BarrierAssetPath, FVector(-12500.0f, -2000.0f, -55.0f), 0.0f, true, false);
    SpawnEnvironmentAsset(BarrierAssetPath, FVector(12500.0f, 2000.0f, -55.0f), 180.0f, true, false);

    if (bCinderBasin)
    {
        // Cinder Basin gets a shallow diagonal water cut. The water art has no
        // physical collision, but its footprint is blocked in A*. If BridgeSpan
        // is imported, its tagged footprint opens a single 20 m crossing.
        UStaticMesh* WaterSurface = LoadObject<UStaticMesh>(
            nullptr,
            TEXT("/Game/FRONTLINE/Environment/SM_WaterSurface.SM_WaterSurface"));
        if (!WaterSurface)
        {
            // Keep the map navigable/testable before the optional art import.
            WaterSurface = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
        }

        if (WaterSurface)
        {
            const FTransform WaterTransform(
                FRotator(0.0f, MapYaw(-45.0f), 0.0f),
                MapPoint(FVector(3500.0f, 3500.0f, -54.0f)),
                WaterSurface->GetName() == TEXT("Plane")
                    ? FVector(120.0f, 20.0f, 1.0f)
                    : FVector::OneVector);
            if (AStaticMeshActor* WaterCut = World->SpawnActor<AStaticMeshActor>(
                AStaticMeshActor::StaticClass(), WaterTransform))
            {
                if (UStaticMeshComponent* WaterMesh = WaterCut->GetStaticMeshComponent())
                {
                    WaterMesh->SetStaticMesh(WaterSurface);
                    WaterMesh->SetCollisionProfileName(TEXT("NoCollision"));
                    WaterMesh->SetMobility(EComponentMobility::Static);
                    WaterMesh->SetCastShadow(false);
                }
                WaterCut->Tags.AddUnique(FName(TEXT("FRONTLINE_NavBlocker")));
                WaterCut->Tags.AddUnique(FName(TEXT("FRONTLINE_WaterBlocker")));
            }
        }

        const TCHAR* BridgeAssetPath = TEXT("/Game/FRONTLINE/Environment/SM_BridgeSpan.SM_BridgeSpan");
        SpawnEnvironmentAsset(BridgeAssetPath, FVector(3500.0f, 3500.0f, -548.0f), -45.0f, false, true);
        SpawnEnvironmentAsset(RoadAssetPath, FVector(2200.0f, 2200.0f, -105.0f), -45.0f, false, false);
        SpawnEnvironmentAsset(RoadAssetPath, FVector(4800.0f, 4800.0f, -105.0f), -45.0f, false, false);
    }

    const auto SpawnBuilding = [World, MapPoint](
        const FVector& Location,
        const EFrontlineBuildingType Type,
        const bool bFriendly,
        const FIntPoint Footprint,
        const int64 AlloyCost,
        const int64 EnergyCost) -> AFrontlineBuilding*
    {
        FVector GroundedLocation = MapPoint(Location);
        GroundedLocation.Z = -55.0f + AFrontlineBuilding::GetDefaultModelHeight(Type) * 0.5f;

        AFrontlineBuilding* Building = World->SpawnActor<AFrontlineBuilding>(
            AFrontlineBuilding::StaticClass(),
            GroundedLocation,
            FRotator::ZeroRotator);

        if (IsValid(Building))
        {
            Building->ConfigureBuilding(Type, bFriendly, Footprint, AlloyCost, EnergyCost, 8.0f);
        }
        return Building;
    };

    AFrontlineBuilding* FriendlyHub = SpawnBuilding(
        FVector(-20500.0f, -1000.0f, 120.0f),
        EFrontlineBuildingType::CommandHub,
        true,
        FIntPoint(6, 6),
        0,
        0);

    SpawnBuilding(
        FVector(-21600.0f, 400.0f, 85.0f),
        EFrontlineBuildingType::Workshop,
        true,
        FIntPoint(5, 4),
        360,
        140);

    SpawnBuilding(
        FVector(-18900.0f, -2800.0f, 70.0f),
        EFrontlineBuildingType::Generator,
        true,
        FIntPoint(3, 3),
        140,
        60);

    SpawnBuilding(
        FVector(-22000.0f, -3000.0f, 85.0f),
        EFrontlineBuildingType::Warehouse,
        true,
        FIntPoint(4, 4),
        240,
        110);

    // Rival facilities are inert blockout landmarks in this first test slice.
    SpawnBuilding(
        FVector(20500.0f, 1000.0f, 120.0f),
        EFrontlineBuildingType::CommandHub,
        false,
        FIntPoint(6, 6),
        0,
        0);

    AFrontlineResourceDeposit* AlloyDeposit = World->SpawnActor<AFrontlineResourceDeposit>(
        AFrontlineResourceDeposit::StaticClass(),
        MapPoint(FVector(-14500.0f, -4500.0f, -55.0f)),
        FRotator::ZeroRotator);

    // The rival runs its own logistics loop and needs a nearby local field.
    World->SpawnActor<AFrontlineResourceDeposit>(
        AFrontlineResourceDeposit::StaticClass(),
        MapPoint(FVector(14500.0f, 4500.0f, -55.0f)),
        FRotator::ZeroRotator);

    const auto SpawnRelay = [World, MapPoint](const FName RelayId, const FVector& Location)
    {
        if (AFrontlineRelayBeacon* Relay = World->SpawnActor<AFrontlineRelayBeacon>(
            AFrontlineRelayBeacon::StaticClass(),
            MapPoint(Location),
            FRotator::ZeroRotator))
        {
            Relay->SetRelayId(RelayId);
        }
    };

    SpawnRelay(TEXT("Relay_01"), FVector(-7500.0f, -7500.0f, 105.0f));
    SpawnRelay(TEXT("Relay_02"), FVector(0.0f, 0.0f, 105.0f));
    SpawnRelay(TEXT("Relay_03"), FVector(7500.0f, 7500.0f, 105.0f));

    const auto SpawnUnit = [World, MapPoint](
        const FVector& Location,
        const bool bFriendly,
        const EFrontlineUnitRole Role) -> AFrontlineUnit*
    {
        FVector GroundedLocation = MapPoint(Location);
        GroundedLocation.Z = -55.0f;

        AFrontlineUnit* Unit = nullptr;
        if (Role == EFrontlineUnitRole::Surveyor)
        {
            Unit = World->SpawnActor<AFrontlineSurveyorUnit>(
                AFrontlineSurveyorUnit::StaticClass(),
                GroundedLocation,
                FRotator::ZeroRotator);
        }
        else
        {
            Unit = World->SpawnActor<AFrontlineUnit>(
                AFrontlineUnit::StaticClass(),
                GroundedLocation,
                FRotator::ZeroRotator);
        }

        if (IsValid(Unit))
        {
            Unit->SetFriendly(bFriendly);
            Unit->SetUnitRole(Role);
        }
        return Unit;
    };

    AFrontlineUnit* SurveyorBase = SpawnUnit(
        FVector(-19600.0f, -1000.0f, -25.0f),
        true,
        EFrontlineUnitRole::Surveyor);

    SpawnUnit(FVector(-20200.0f, 1000.0f, -25.0f), true, EFrontlineUnitRole::Engineer);
    SpawnUnit(FVector(-21200.0f, -2500.0f, -25.0f), true, EFrontlineUnitRole::Sentinel);

    SpawnUnit(FVector(19600.0f, 1000.0f, -25.0f), false, EFrontlineUnitRole::Surveyor);
    SpawnUnit(FVector(20200.0f, -1000.0f, -25.0f), false, EFrontlineUnitRole::Engineer);
    SpawnUnit(FVector(21200.0f, 2500.0f, -25.0f), false, EFrontlineUnitRole::Sentinel);

    // Operation-specific starting reinforcements are carried over from the
    // Godot mission catalogue while all unit roles remain FRONTLINE originals.
    switch (StartingOperation)
    {
    case EFrontlineOperationId::BlackoutProtocol:
        SpawnUnit(FVector(-19600.0f, 2500.0f, -25.0f), true, EFrontlineUnitRole::Engineer);
        SpawnUnit(FVector(21500.0f, 4000.0f, -25.0f), false, EFrontlineUnitRole::Sentinel);
        break;

    case EFrontlineOperationId::SupplyLine:
        SpawnUnit(FVector(-21000.0f, -4500.0f, -25.0f), true, EFrontlineUnitRole::Surveyor);
        SpawnUnit(FVector(22500.0f, 0.0f, -25.0f), false, EFrontlineUnitRole::Sentinel);
        SpawnUnit(FVector(18500.0f, 3500.0f, -25.0f), false, EFrontlineUnitRole::Aegis);
        break;

    case EFrontlineOperationId::FrontierHold:
        SpawnUnit(FVector(-18500.0f, 3000.0f, -25.0f), true, EFrontlineUnitRole::Engineer);
        SpawnUnit(FVector(-22000.0f, 1800.0f, -25.0f), true, EFrontlineUnitRole::Sentinel);
        SpawnUnit(FVector(22000.0f, 1800.0f, -25.0f), false, EFrontlineUnitRole::Engineer);
        SpawnUnit(FVector(22000.0f, -1800.0f, -25.0f), false, EFrontlineUnitRole::Sentinel);
        break;

    default:
        break;
    }

    if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(SurveyorBase);
        IsValid(Surveyor) && IsValid(AlloyDeposit) && IsValid(FriendlyHub))
    {
        // The surveyor starts one bounded supply route in the development map.
        Surveyor->BeginSupplyRun(AlloyDeposit);
    }
}
