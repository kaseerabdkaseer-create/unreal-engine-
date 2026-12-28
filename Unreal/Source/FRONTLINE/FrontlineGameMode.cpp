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
    return StartingTheatre == EFrontlineTheatreId::CinderBasin
        ? TEXT("CINDER BASIN")
        : TEXT("FRONTIER TEST RANGE");
}

void AFrontlineGameMode::SpawnDevelopmentBlockout()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    const bool bCinderBasin = StartingTheatre == EFrontlineTheatreId::CinderBasin;
    const auto MapPoint = [bCinderBasin](const FVector& Point) -> FVector
    {
        if (bCinderBasin)
        {
            // Cinder Basin rotates the deployment axis and offsets the bases
            // to create a long north/south supply corridor.
            return FVector(Point.Y + 800.0f, -Point.X + 700.0f, Point.Z);
        }
        return Point;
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

    if (bCinderBasin)
    {
        UStaticMesh* RidgeMesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
        if (RidgeMesh)
        {
            const auto SpawnRidge = [World, RidgeMesh](
                const FVector& Location,
                const FVector& Scale,
                const float Yaw)
            {
                const FTransform Transform(FRotator(0.0f, Yaw, 0.0f), Location, Scale);
                if (AStaticMeshActor* Ridge = World->SpawnActor<AStaticMeshActor>(
                    AStaticMeshActor::StaticClass(), Transform))
                {
                    if (UStaticMeshComponent* Mesh = Ridge->GetStaticMeshComponent())
                    {
                        Mesh->SetStaticMesh(RidgeMesh);
                        Mesh->SetCollisionProfileName(TEXT("BlockAll"));
                        Mesh->SetMobility(EComponentMobility::Static);
                        Mesh->SetCastShadow(true);
                    }
                }
            };

            // Raised ridge walls shape the central pass and create distinct
            // route choices without blocking the relay corridor completely.
            SpawnRidge(FVector(-8500.0f, 5000.0f, 70.0f), FVector(10.0f, 2.2f, 2.5f), 18.0f);
            SpawnRidge(FVector(8500.0f, -5000.0f, 70.0f), FVector(9.0f, 2.0f, 2.8f), -20.0f);
            SpawnRidge(FVector(0.0f, 12000.0f, 55.0f), FVector(13.0f, 1.8f, 2.0f), 4.0f);
        }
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
