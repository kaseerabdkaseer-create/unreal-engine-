#include "FrontlineGameMode.h"

#include "FrontlineBuilding.h"
#include "FrontlineHUD.h"
#include "FrontlineObjectiveSubsystem.h"
#include "FrontlineCommandDoctrineSubsystem.h"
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
#include "Engine/GameInstance.h"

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
        StartSelectedOperation(StartingOperation, StartingDifficulty, StartingTheatre, StartingDoctrine);
    }
}

bool AFrontlineGameMode::StartOperation(const EFrontlineOperationId InOperation)
{
    return StartSelectedOperation(InOperation, StartingDifficulty, StartingTheatre, StartingDoctrine);
}

bool AFrontlineGameMode::StartSelectedOperation(
    const EFrontlineOperationId InOperation,
    const EFrontlineDifficulty InDifficulty,
    const EFrontlineTheatreId InTheatre,
    const EFrontlineCommandDoctrine InDoctrine)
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
    StartingDoctrine = InDoctrine;
    if (UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
    {
        if (UFrontlineCommandDoctrineSubsystem* Doctrine =
            GameInstance->GetSubsystem<UFrontlineCommandDoctrineSubsystem>())
        {
            Doctrine->SetDoctrine(StartingDoctrine);
        }
    }
    Objectives->ConfigureOperation(StartingOperation, StartingDifficulty);

    if (UFrontlineRivalEconomySubsystem* RivalEconomy = GetWorld()->GetSubsystem<UFrontlineRivalEconomySubsystem>())
    {
        RivalEconomy->ConfigureDifficulty(StartingDifficulty, true);
    }

    bOperationStarted = true;
    SpawnOperationWorld();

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

void AFrontlineGameMode::SpawnOperationWorld()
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
    // The five original maps already carry their own authored coordinates.
    // Only the additional Cinder blockout needs a transform.
    case EFrontlineTheatreId::Frostline:
    case EFrontlineTheatreId::Redstone:
    case EFrontlineTheatreId::Greenbelt:
    case EFrontlineTheatreId::HarborDistrict:
        break;
    case EFrontlineTheatreId::FrontierTestRange:
    default:
        break;
    }

    const auto MapPoint = [TheatreYaw, TheatreOffset](const FVector& Point) -> FVector
    {
        return Point.RotateAngleAxis(TheatreYaw, FVector::UpVector) + TheatreOffset;
    };

    // Exact 2D start, Relay and deposit coordinates from the Godot source
    // catalogue, converted to Unreal centimetres (Godot theatre_scale 1.22).
    FVector PlayerStart(-82.0f, 0.0f, 0.0f);
    FVector RivalStart(82.0f, 0.0f, 0.0f);
    TArray<FVector> RelayCoordinates = {
        FVector(-7.0f, -10.5f, 105.0f),
        FVector(0.0f, 0.0f, 105.0f),
        FVector(7.0f, 10.5f, 105.0f)
    };
    TArray<FVector> DepositCoordinates = {
        FVector(-73.0f, -8.0f, -55.0f),
        FVector(73.0f, 8.0f, -55.0f),
        FVector(0.0f, -22.0f, -55.0f),
        FVector(-178.0f, 166.0f, -55.0f),
        FVector(180.0f, -164.0f, -55.0f)
    };

    switch (StartingTheatre)
    {
    case EFrontlineTheatreId::Frostline:
        PlayerStart = FVector(-76.0f, -68.0f, 0.0f);
        RivalStart = FVector(76.0f, 68.0f, 0.0f);
        RelayCoordinates = {
            FVector(-12.0f, -20.0f, 105.0f), FVector(0.0f, 0.0f, 105.0f), FVector(12.0f, 20.0f, 105.0f)
        };
        DepositCoordinates = {
            FVector(-68.0f, -59.0f, -55.0f), FVector(68.0f, 59.0f, -55.0f), FVector(0.0f, 42.0f, -55.0f),
            FVector(-188.0f, 174.0f, -55.0f), FVector(186.0f, -172.0f, -55.0f)
        };
        break;
    case EFrontlineTheatreId::Redstone:
        PlayerStart = FVector(-70.0f, -80.0f, 0.0f);
        RivalStart = FVector(70.0f, 80.0f, 0.0f);
        RelayCoordinates = {
            FVector(-18.0f, 2.0f, 105.0f), FVector(0.0f, 0.0f, 105.0f), FVector(18.0f, -2.0f, 105.0f)
        };
        DepositCoordinates = {
            FVector(-78.0f, -69.0f, -55.0f), FVector(78.0f, 69.0f, -55.0f), FVector(0.0f, -42.0f, -55.0f),
            FVector(-202.0f, -145.0f, -55.0f), FVector(202.0f, 142.0f, -55.0f)
        };
        break;
    case EFrontlineTheatreId::Greenbelt:
        PlayerStart = FVector(-86.0f, -6.0f, 0.0f);
        RivalStart = FVector(86.0f, 6.0f, 0.0f);
        RelayCoordinates = {
            FVector(-14.0f, -22.0f, 105.0f), FVector(0.0f, 0.0f, 105.0f), FVector(14.0f, 22.0f, 105.0f)
        };
        DepositCoordinates = {
            FVector(-91.0f, 4.0f, -55.0f), FVector(91.0f, -4.0f, -55.0f), FVector(0.0f, 43.0f, -55.0f),
            FVector(-190.0f, 24.0f, -55.0f), FVector(190.0f, -24.0f, -55.0f)
        };
        break;
    case EFrontlineTheatreId::HarborDistrict:
        PlayerStart = FVector(-90.0f, 0.0f, 0.0f);
        RivalStart = FVector(90.0f, 0.0f, 0.0f);
        RelayCoordinates = {
            FVector(-12.0f, -18.0f, 105.0f), FVector(0.0f, 0.0f, 105.0f), FVector(12.0f, 18.0f, 105.0f)
        };
        DepositCoordinates = {
            FVector(-82.0f, -12.0f, -55.0f), FVector(82.0f, 28.0f, -55.0f), FVector(0.0f, -44.0f, -55.0f),
            FVector(-12.0f, 205.0f, -55.0f), FVector(12.0f, -205.0f, -55.0f)
        };
        break;
    case EFrontlineTheatreId::CinderBasin:
        // FRONTLINE's additional Unreal-only blockout theatre.
        PlayerStart = FVector(-84.0f, 4.0f, 0.0f);
        RivalStart = FVector(84.0f, -4.0f, 0.0f);
        RelayCoordinates = {
            FVector(-9.0f, -18.0f, 105.0f), FVector(0.0f, 0.0f, 105.0f), FVector(9.0f, 18.0f, 105.0f)
        };
        DepositCoordinates = {
            FVector(-76.0f, -12.0f, -55.0f), FVector(76.0f, 12.0f, -55.0f), FVector(0.0f, -36.0f, -55.0f),
            FVector(-184.0f, 150.0f, -55.0f), FVector(184.0f, -150.0f, -55.0f)
        };
        break;
    case EFrontlineTheatreId::FrontierTestRange:
    default:
        break;
    }

    constexpr float GodotToUnrealScale = 244.0f; // 1.22 theatre scale × 200 cm per world unit.
    const auto MapWorldPoint = [GodotToUnrealScale, TheatreYaw, TheatreOffset](const FVector& MapCoordinate) -> FVector
    {
        const FVector ScaledPoint(
            MapCoordinate.X * GodotToUnrealScale,
            MapCoordinate.Y * GodotToUnrealScale,
            MapCoordinate.Z);
        return ScaledPoint.RotateAngleAxis(TheatreYaw, FVector::UpVector) + TheatreOffset;
    };
    const FVector PlayerBase = MapWorldPoint(PlayerStart);
    const FVector RivalBase = MapWorldPoint(RivalStart);
    const auto TeamWorldPoint = [GodotToUnrealScale, TheatreYaw](const FVector& TeamStart, const FVector& LocalOffset) -> FVector
    {
        const FVector ScaledOffset(
            LocalOffset.X * GodotToUnrealScale,
            LocalOffset.Y * GodotToUnrealScale,
            LocalOffset.Z);
        return TeamStart + ScaledOffset.RotateAngleAxis(TheatreYaw, FVector::UpVector);
    };

    // Temporary, engine-native test floor; it is replaced by original theatre
    // terrain after the environment and map-content systems are ready.
    if (UStaticMesh* PlaneMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")))
    {
        const FTransform GroundTransform(
            FRotator::ZeroRotator,
            FVector(0.0f, 0.0f, -55.0f),
            FVector(1100.0f, 1100.0f, 1.0f));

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

    const auto SpawnBuilding = [World](
        const FVector& Location,
        const EFrontlineBuildingType Type,
        const bool bFriendly,
        const FIntPoint Footprint,
        const int64 AlloyCost,
        const int64 EnergyCost) -> AFrontlineBuilding*
    {
        FVector GroundedLocation = Location;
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
        PlayerBase,
        EFrontlineBuildingType::CommandHub,
        true,
        FIntPoint(6, 6),
        0,
        0);
    AFrontlineBuilding* RivalHub = SpawnBuilding(
        RivalBase,
        EFrontlineBuildingType::CommandHub,
        false,
        FIntPoint(6, 6),
        0,
        0);

    // The full pre-built sandbox is reserved for QA. Normal operations keep
    // both Command Hubs but let the player and rival develop their own bases.
    if (bSpawnDevelopmentBlockout)
    {
        SpawnBuilding(TeamWorldPoint(PlayerBase, FVector(4.0f, 4.3f, 0.0f)),
            EFrontlineBuildingType::Workshop, true, FIntPoint(5, 4), 360, 140);
        SpawnBuilding(TeamWorldPoint(PlayerBase, FVector(3.0f, -4.3f, 0.0f)),
            EFrontlineBuildingType::Generator, true, FIntPoint(3, 3), 140, 60);
        SpawnBuilding(TeamWorldPoint(PlayerBase, FVector(-5.0f, 7.0f, 0.0f)),
            EFrontlineBuildingType::Warehouse, true, FIntPoint(4, 4), 240, 110);
        SpawnBuilding(TeamWorldPoint(PlayerBase, FVector(8.8f, -2.8f, 0.0f)),
            EFrontlineBuildingType::Bastion, true, FIntPoint(3, 3), 220, 100);
        SpawnBuilding(TeamWorldPoint(PlayerBase, FVector(7.0f, -11.0f, 0.0f)),
            EFrontlineBuildingType::Extractor, true, FIntPoint(4, 4), 180, 90);

        SpawnBuilding(TeamWorldPoint(RivalBase, FVector(-4.0f, -4.3f, 0.0f)),
            EFrontlineBuildingType::Workshop, false, FIntPoint(5, 4), 360, 140);
        SpawnBuilding(TeamWorldPoint(RivalBase, FVector(-3.0f, 4.3f, 0.0f)),
            EFrontlineBuildingType::Generator, false, FIntPoint(3, 3), 140, 60);
        SpawnBuilding(TeamWorldPoint(RivalBase, FVector(-6.0f, -10.0f, 0.0f)),
            EFrontlineBuildingType::Hangar, false, FIntPoint(5, 5), 420, 190);
        SpawnBuilding(TeamWorldPoint(RivalBase, FVector(-8.8f, 2.8f, 0.0f)),
            EFrontlineBuildingType::Bastion, false, FIntPoint(3, 3), 220, 100);
        SpawnBuilding(TeamWorldPoint(RivalBase, FVector(-7.0f, 11.0f, 0.0f)),
            EFrontlineBuildingType::Extractor, false, FIntPoint(4, 4), 180, 90);
    }

    TArray<AFrontlineResourceDeposit*> Deposits;
    for (const FVector& DepositCoordinate : DepositCoordinates)
    {
        AFrontlineResourceDeposit* Deposit = World->SpawnActor<AFrontlineResourceDeposit>(
            AFrontlineResourceDeposit::StaticClass(),
            MapWorldPoint(DepositCoordinate),
            FRotator::ZeroRotator);
        if (IsValid(Deposit))
        {
            Deposit->ConfigureInitialAlloy(1400);
            Deposits.Add(Deposit);
        }
    }

    const auto SpawnRelay = [World](const FName RelayId, const FVector& WorldLocation)
    {
        if (AFrontlineRelayBeacon* Relay = World->SpawnActor<AFrontlineRelayBeacon>(
            AFrontlineRelayBeacon::StaticClass(),
            WorldLocation,
            FRotator::ZeroRotator))
        {
            Relay->SetRelayId(RelayId);
        }
    };

    if (RelayCoordinates.Num() >= 3)
    {
        SpawnRelay(TEXT("Relay_01"), MapWorldPoint(RelayCoordinates[0]));
        SpawnRelay(TEXT("Relay_02"), MapWorldPoint(RelayCoordinates[1]));
        SpawnRelay(TEXT("Relay_03"), MapWorldPoint(RelayCoordinates[2]));
    }

    const auto SpawnUnit = [World](
        const FVector& WorldLocation,
        const bool bFriendly,
        const EFrontlineUnitRole UnitRole) -> AFrontlineUnit*
    {
        FVector GroundedLocation = WorldLocation;
        GroundedLocation.Z = -55.0f;

        AFrontlineUnit* Unit = nullptr;
        if (UnitRole == EFrontlineUnitRole::Surveyor)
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
            Unit->SetUnitRole(UnitRole);
        }
        return Unit;
    };

    // A new operation starts with the intended RTS essentials. The rival's
    // economy can grow from its Command Hub and one logistics Surveyor.
    if (!bSpawnDevelopmentBlockout)
    {
        AFrontlineUnit* FriendlySurveyorBase = SpawnUnit(
            TeamWorldPoint(PlayerBase, FVector(6.0f, 2.0f, -25.0f)),
            true,
            EFrontlineUnitRole::Surveyor);
        SpawnUnit(
            TeamWorldPoint(PlayerBase, FVector(-1.0f, 6.0f, -25.0f)),
            true,
            EFrontlineUnitRole::Engineer);
        AFrontlineUnit* RivalSurveyorBase = SpawnUnit(
            TeamWorldPoint(RivalBase, FVector(-6.0f, -2.0f, -25.0f)),
            false,
            EFrontlineUnitRole::Surveyor);

        if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(FriendlySurveyorBase);
            IsValid(Surveyor) && Deposits.Num() > 0 && IsValid(FriendlyHub))
        {
            Surveyor->BeginSupplyRun(Deposits[0]);
        }
        if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(RivalSurveyorBase);
            IsValid(Surveyor) && Deposits.Num() > 1 && IsValid(RivalHub))
        {
            Surveyor->BeginSupplyRun(Deposits[1]);
        }
        return;
    }

    // Development QA mode retains the full starting roster and pre-built bases.
    AFrontlineUnit* SurveyorBase = SpawnUnit(
        TeamWorldPoint(PlayerBase, FVector(6.0f, 2.0f, -25.0f)),
        true,
        EFrontlineUnitRole::Surveyor);
    SpawnUnit(TeamWorldPoint(PlayerBase, FVector(7.0f, 5.0f, -25.0f)), true, EFrontlineUnitRole::Surveyor);
    SpawnUnit(TeamWorldPoint(PlayerBase, FVector(-1.0f, 6.0f, -25.0f)), true, EFrontlineUnitRole::Engineer);
    SpawnUnit(TeamWorldPoint(PlayerBase, FVector(1.5f, -4.5f, -25.0f)), true, EFrontlineUnitRole::Sentinel);
    SpawnUnit(TeamWorldPoint(PlayerBase, FVector(5.0f, -1.5f, -25.0f)), true, EFrontlineUnitRole::Aegis);

    SpawnUnit(TeamWorldPoint(RivalBase, FVector(-6.0f, -2.0f, -25.0f)), false, EFrontlineUnitRole::Surveyor);
    SpawnUnit(TeamWorldPoint(RivalBase, FVector(-7.0f, -5.0f, -25.0f)), false, EFrontlineUnitRole::Surveyor);
    SpawnUnit(TeamWorldPoint(RivalBase, FVector(1.0f, -6.0f, -25.0f)), false, EFrontlineUnitRole::Engineer);
    SpawnUnit(TeamWorldPoint(RivalBase, FVector(-1.5f, 4.5f, -25.0f)), false, EFrontlineUnitRole::Sentinel);
    SpawnUnit(TeamWorldPoint(RivalBase, FVector(-5.0f, 1.5f, -25.0f)), false, EFrontlineUnitRole::Aegis);

    // Operation-specific starting reinforcements are carried over from the
    // Godot mission catalogue while all unit roles remain FRONTLINE originals.
    switch (StartingOperation)
    {
    case EFrontlineOperationId::BlackoutProtocol:
        SpawnUnit(TeamWorldPoint(PlayerBase, FVector(6.0f, 10.0f, -25.0f)), true, EFrontlineUnitRole::Engineer);
        SpawnUnit(TeamWorldPoint(RivalBase, FVector(-6.0f, -10.0f, -25.0f)), false, EFrontlineUnitRole::Sentinel);
        break;

    case EFrontlineOperationId::SupplyLine:
        SpawnUnit(TeamWorldPoint(PlayerBase, FVector(10.0f, -2.0f, -25.0f)), true, EFrontlineUnitRole::Surveyor);
        SpawnUnit(TeamWorldPoint(RivalBase, FVector(-10.0f, 0.0f, -25.0f)), false, EFrontlineUnitRole::Sentinel);
        SpawnUnit(TeamWorldPoint(RivalBase, FVector(-5.0f, 8.0f, -25.0f)), false, EFrontlineUnitRole::Aegis);
        break;

    case EFrontlineOperationId::FrontierHold:
        SpawnUnit(TeamWorldPoint(PlayerBase, FVector(8.0f, 8.0f, -25.0f)), true, EFrontlineUnitRole::Engineer);
        SpawnUnit(TeamWorldPoint(PlayerBase, FVector(10.0f, -6.0f, -25.0f)), true, EFrontlineUnitRole::Sentinel);
        SpawnUnit(TeamWorldPoint(RivalBase, FVector(-8.0f, 8.0f, -25.0f)), false, EFrontlineUnitRole::Engineer);
        SpawnUnit(TeamWorldPoint(RivalBase, FVector(-10.0f, -6.0f, -25.0f)), false, EFrontlineUnitRole::Sentinel);
        break;

    default:
        break;
    }

    if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(SurveyorBase);
        IsValid(Surveyor) && Deposits.Num() > 0 && IsValid(FriendlyHub))
    {
        // The initial surveyor starts at the player's original local resource outcrop.
        Surveyor->BeginSupplyRun(Deposits[0]);
    }
}
