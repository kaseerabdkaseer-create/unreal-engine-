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
#include "EngineUtils.h"
#include "GameFramework/PlayerStart.h"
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
    PrepareAuthoredMapPlayerStart();

    // The operation-selection widget starts the world only after a player
    // chooses one of the five operation profiles.
    if (!bShowOperationSelection)
    {
        StartSelectedOperation(StartingOperation, StartingDifficulty, StartingTheatre, StartingDoctrine);
    }
}

void AFrontlineGameMode::PrepareAuthoredMapPlayerStart()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    AActor* PlayerMarker = nullptr;
    AActor* EnemyMarker = nullptr;
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        AActor* Actor = *It;
        if (!IsValid(Actor))
        {
            continue;
        }
        if (Actor->ActorHasTag(FName(TEXT("FRONTLINE_ROLE_PLAYER_BASE"))))
        {
            PlayerMarker = Actor;
        }
        else if (Actor->ActorHasTag(FName(TEXT("FRONTLINE_ROLE_ENEMY_BASE"))))
        {
            EnemyMarker = Actor;
        }
    }

    if (!IsValid(PlayerMarker) || !IsValid(EnemyMarker))
    {
        return;
    }

    const FVector PlayerLocation = PlayerMarker->GetActorLocation();
    const FVector EnemyLocation = EnemyMarker->GetActorLocation();
    const FVector Axis = (EnemyLocation - PlayerLocation).GetSafeNormal2D();
    if (Axis.IsNearlyZero())
    {
        return;
    }

    float FloorTopZ = 0.0f;
    for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
    {
        AStaticMeshActor* StaticActor = *It;
        UStaticMeshComponent* MeshComponent = IsValid(StaticActor)
            ? StaticActor->GetStaticMeshComponent()
            : nullptr;
        UStaticMesh* Mesh = MeshComponent ? MeshComponent->GetStaticMesh() : nullptr;
        if (Mesh && Mesh->GetPathName().Contains(TEXT("SM_Template_Map_Floor")))
        {
            FVector BoundsOrigin = FVector::ZeroVector;
            FVector BoundsExtent = FVector::ZeroVector;
            StaticActor->GetActorBounds(false, false, BoundsOrigin, BoundsExtent);
            FloorTopZ = BoundsOrigin.Z + BoundsExtent.Z;
            break;
        }
    }

    const FVector Side(-Axis.Y, Axis.X, 0.0f);
    const FVector StartLocation = PlayerLocation + Axis * 2600.0f + Side * 900.0f +
        FVector(0.0f, 0.0f, FloorTopZ + 100.0f - PlayerLocation.Z);
    for (TActorIterator<APlayerStart> It(World); It; ++It)
    {
        if (APlayerStart* PlayerStart = *It)
        {
            PlayerStart->SetActorLocationAndRotation(
                StartLocation, (EnemyLocation - PlayerLocation).Rotation());
            UE_LOG(LogTemp, Display,
                TEXT("[FRONTLINE] Authored PlayerStart moved clear of the central resource field."));
            return;
        }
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

AFrontlineResourceDeposit* AFrontlineGameMode::SpawnResourceDeposit(
    const FTransform& Transform,
    UStaticMesh* AuthoredMesh,
    const int64 InitialAlloy)
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return nullptr;
    }

    AFrontlineResourceDeposit* Deposit = World->SpawnActor<AFrontlineResourceDeposit>(
        AFrontlineResourceDeposit::StaticClass(),
        Transform);
    if (!IsValid(Deposit))
    {
        return nullptr;
    }

    if (IsValid(AuthoredMesh))
    {
        Deposit->SetAuthoredStaticMesh(AuthoredMesh);
    }
    Deposit->ConfigureInitialAlloy(InitialAlloy);
    return Deposit;
}

bool AFrontlineGameMode::TrySpawnAuthoredMapOperationWorld()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }

    AStaticMeshActor* PlayerMarker = nullptr;
    AStaticMeshActor* EnemyMarker = nullptr;
    TArray<AStaticMeshActor*> ResourceMarkers;
    AStaticMeshActor* FloorMarker = nullptr;

    const FName PlayerTag(TEXT("FRONTLINE_ROLE_PLAYER_BASE"));
    const FName EnemyTag(TEXT("FRONTLINE_ROLE_ENEMY_BASE"));
    const FName ResourceTag(TEXT("FRONTLINE_ROLE_RESOURCE_DEPOSIT"));

    for (TActorIterator<AActor> It(World); It; ++It)
    {
        AActor* Actor = *It;
        if (!IsValid(Actor))
        {
            continue;
        }

        AStaticMeshActor* StaticActor = Cast<AStaticMeshActor>(Actor);
        if (!StaticActor)
        {
            continue;
        }

        if (Actor->ActorHasTag(PlayerTag))
        {
            if (PlayerMarker)
            {
                UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Authored map has more than one player-base marker."));
                return true;
            }
            PlayerMarker = StaticActor;
        }
        if (Actor->ActorHasTag(EnemyTag))
        {
            if (EnemyMarker)
            {
                UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Authored map has more than one enemy-base marker."));
                return true;
            }
            EnemyMarker = StaticActor;
        }
        if (Actor->ActorHasTag(ResourceTag))
        {
            ResourceMarkers.Add(StaticActor);
        }

        if (UStaticMeshComponent* MeshComponent = StaticActor->GetStaticMeshComponent())
        {
            if (UStaticMesh* Mesh = MeshComponent->GetStaticMesh())
            {
                if (Mesh->GetPathName().Contains(TEXT("SM_Template_Map_Floor")))
                {
                    FloorMarker = StaticActor;
                }
            }
        }
    }

    if (!PlayerMarker && !EnemyMarker && ResourceMarkers.Num() == 0)
    {
        return false;
    }

    if (!PlayerMarker || !EnemyMarker || ResourceMarkers.Num() == 0)
    {
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Authored-map markers are incomplete. Expected one player base, one enemy base and at least one resource."));
        return true;
    }

    UStaticMeshComponent* PlayerMarkerMesh = PlayerMarker->GetStaticMeshComponent();
    UStaticMeshComponent* EnemyMarkerMesh = EnemyMarker->GetStaticMeshComponent();
    if (!PlayerMarkerMesh || !PlayerMarkerMesh->GetStaticMesh() ||
        !EnemyMarkerMesh || !EnemyMarkerMesh->GetStaticMesh())
    {
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] An authored base marker has no Static Mesh."));
        return true;
    }

    for (AStaticMeshActor* ResourceMarker : ResourceMarkers)
    {
        if (!IsValid(ResourceMarker) || !ResourceMarker->GetStaticMeshComponent() ||
            !ResourceMarker->GetStaticMeshComponent()->GetStaticMesh())
        {
            UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] A resource marker has no Static Mesh."));
            return true;
        }
    }

    const FTransform PlayerTransform = PlayerMarker->GetActorTransform();
    const FTransform EnemyTransform = EnemyMarker->GetActorTransform();
    const FVector PlayerLocation = PlayerTransform.GetLocation();
    const FVector EnemyLocation = EnemyTransform.GetLocation();
    const FVector Axis = (EnemyLocation - PlayerLocation).GetSafeNormal2D();
    if (Axis.IsNearlyZero())
    {
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Authored base markers overlap; cannot derive a match axis."));
        return true;
    }
    const FVector Side(-Axis.Y, Axis.X, 0.0f);
    FVector FloorBoundsOrigin = FVector::ZeroVector;
    FVector FloorBoundsExtent = FVector::ZeroVector;
    if (IsValid(FloorMarker))
    {
        FloorMarker->GetActorBounds(false, false, FloorBoundsOrigin, FloorBoundsExtent);
    }
    const float FloorTopZ = FloorBoundsOrigin.Z + FloorBoundsExtent.Z;
    const float FloorWidthXMetres = FloorBoundsExtent.X * 2.0f / 100.0f;
    const float FloorWidthYMetres = FloorBoundsExtent.Y * 2.0f / 100.0f;
    const float BaseSeparationMetres = FVector::Dist2D(PlayerLocation, EnemyLocation) / 100.0f;

    UE_LOG(LogTemp, Display,
        TEXT("[FRONTLINE] Authored map measurements: floor %.1f x %.1f m; base separation %.1f m."),
        FloorWidthXMetres,
        FloorWidthYMetres,
        BaseSeparationMetres);
    if (FloorWidthXMetres < 900.0f || FloorWidthYMetres < 900.0f ||
        BaseSeparationMetres < 410.0f)
    {
        UE_LOG(LogTemp, Warning,
            TEXT("[FRONTLINE] Authored map is below the classic-RTS planning target (900 m floor width and 410 m base separation). Keep environment dressing pending until the map scale is reconciled."));
    }

    const auto AlignActorBottomToFloor = [FloorTopZ](AActor* Actor)
    {
        if (!IsValid(Actor))
        {
            return;
        }

        FVector BoundsOrigin = FVector::ZeroVector;
        FVector BoundsExtent = FVector::ZeroVector;
        Actor->GetActorBounds(false, false, BoundsOrigin, BoundsExtent);
        const float CurrentBottomZ = BoundsOrigin.Z - BoundsExtent.Z;
        const float VerticalCorrection = FloorTopZ - CurrentBottomZ;
        if (FMath::IsFinite(VerticalCorrection) &&
            FMath::Abs(VerticalCorrection) > KINDA_SMALL_NUMBER)
        {
            Actor->AddActorWorldOffset(
                FVector(0.0f, 0.0f, VerticalCorrection),
                false,
                nullptr,
                ETeleportType::TeleportPhysics);
        }
    };

    const auto SpawnAuthoredBase = [World, AlignActorBottomToFloor](
        AStaticMeshActor* Marker,
        const bool bFriendly) -> AFrontlineBuilding*
    {
        UStaticMeshComponent* MarkerComponent = Marker ? Marker->GetStaticMeshComponent() : nullptr;
        UStaticMesh* AuthoredMesh = MarkerComponent ? MarkerComponent->GetStaticMesh() : nullptr;
        if (!IsValid(AuthoredMesh))
        {
            return nullptr;
        }

        const float MeshHeight = FMath::Max(1.0f, AuthoredMesh->GetBoundingBox().GetSize().Z);
        AFrontlineBuilding* Building = World->SpawnActor<AFrontlineBuilding>(
            AFrontlineBuilding::StaticClass(),
            Marker->GetActorTransform());
        if (!IsValid(Building))
        {
            return nullptr;
        }

        Building->ConfigureBuilding(
            EFrontlineBuildingType::CommandHub,
            bFriendly,
            FIntPoint(6, 5),
            0,
            0,
            8.0f,
            MeshHeight);
        Building->SetAuthoredStaticMesh(AuthoredMesh);
        AlignActorBottomToFloor(Building);
        Building->Tags.AddUnique(FName(TEXT("FRONTLINE_AUTHORED_COMMAND_HUB")));
        return Building;
    };

    AFrontlineBuilding* FriendlyHub = SpawnAuthoredBase(PlayerMarker, true);
    AFrontlineBuilding* RivalHub = SpawnAuthoredBase(EnemyMarker, false);
    if (!IsValid(FriendlyHub) || !IsValid(RivalHub))
    {
        if (IsValid(FriendlyHub))
        {
            FriendlyHub->Destroy();
        }
        if (IsValid(RivalHub))
        {
            RivalHub->Destroy();
        }
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Could not create both gameplay Command Hubs; authored marker visuals were preserved."));
        return true;
    }

    TArray<AFrontlineResourceDeposit*> Deposits;
    for (AStaticMeshActor* Marker : ResourceMarkers)
    {
        UStaticMeshComponent* MarkerComponent = Marker->GetStaticMeshComponent();
        UStaticMesh* AuthoredMesh = MarkerComponent ? MarkerComponent->GetStaticMesh() : nullptr;
        AFrontlineResourceDeposit* Deposit = SpawnResourceDeposit(
            Marker->GetActorTransform(),
            AuthoredMesh,
            1400);
        if (!IsValid(Deposit))
        {
            continue;
        }

        AlignActorBottomToFloor(Deposit);
        Deposit->Tags.AddUnique(FName(TEXT("FRONTLINE_AUTHORED_RESOURCE")));
        Deposits.Add(Deposit);
    }

    if (Deposits.Num() != ResourceMarkers.Num())
    {
        for (AFrontlineResourceDeposit* Deposit : Deposits)
        {
            if (IsValid(Deposit))
            {
                Deposit->Destroy();
            }
        }
        FriendlyHub->Destroy();
        RivalHub->Destroy();
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Resource spawning was incomplete; temporary gameplay actors were removed and authored markers were preserved."));
        return true;
    }

    AFrontlineResourceDeposit* FriendlyStartingDeposit = nullptr;
    AFrontlineResourceDeposit* RivalStartingDeposit = nullptr;
    float FriendlyBestDistance = TNumericLimits<float>::Max();
    float RivalBestDistance = TNumericLimits<float>::Max();
    for (AFrontlineResourceDeposit* Deposit : Deposits)
    {
        const float FriendlyDistance = FVector::DistSquared2D(Deposit->GetActorLocation(), PlayerLocation);
        const float RivalDistance = FVector::DistSquared2D(Deposit->GetActorLocation(), EnemyLocation);
        if (FriendlyDistance < FriendlyBestDistance)
        {
            FriendlyBestDistance = FriendlyDistance;
            FriendlyStartingDeposit = Deposit;
        }
        if (RivalDistance < RivalBestDistance)
        {
            RivalBestDistance = RivalDistance;
            RivalStartingDeposit = Deposit;
        }
    }

    const auto SpawnRelay = [World, FloorTopZ, AlignActorBottomToFloor](
        const FName RelayId,
        const FVector& Location) -> AFrontlineRelayBeacon*
    {
        FVector Grounded = Location;
        Grounded.Z = FloorTopZ;
        AFrontlineRelayBeacon* Relay = World->SpawnActor<AFrontlineRelayBeacon>(
            AFrontlineRelayBeacon::StaticClass(), Grounded, FRotator::ZeroRotator);
        if (IsValid(Relay))
        {
            AlignActorBottomToFloor(Relay);
            Relay->SetRelayId(RelayId);
        }
        return Relay;
    };

    const FVector Midpoint = (PlayerLocation + EnemyLocation) * 0.5f;
    TArray<AFrontlineRelayBeacon*> Relays;
    Relays.Add(SpawnRelay(TEXT("Relay_01"), Midpoint - Axis * 2200.0f));
    Relays.Add(SpawnRelay(TEXT("Relay_02"), Midpoint + Side * 2200.0f));
    Relays.Add(SpawnRelay(TEXT("Relay_03"), Midpoint + Axis * 2200.0f));
    Relays.RemoveAll([](const AFrontlineRelayBeacon* Relay) { return !IsValid(Relay); });

    if (Relays.Num() != 3)
    {
        for (AFrontlineRelayBeacon* Relay : Relays)
        {
            Relay->Destroy();
        }
        for (AFrontlineResourceDeposit* Deposit : Deposits)
        {
            Deposit->Destroy();
        }
        FriendlyHub->Destroy();
        RivalHub->Destroy();
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Could not create all three Relay beacons; temporary gameplay actors were removed and authored markers were preserved."));
        return true;
    }

    const auto SpawnUnit = [World, FloorTopZ, AlignActorBottomToFloor](
        const FVector& Location,
        const bool bFriendly,
        const EFrontlineUnitRole Role) -> AFrontlineUnit*
    {
        FVector GroundedLocation = Location;
        GroundedLocation.Z = FloorTopZ;

        AFrontlineUnit* Unit = nullptr;
        if (Role == EFrontlineUnitRole::Surveyor)
        {
            Unit = World->SpawnActor<AFrontlineSurveyorUnit>(
                AFrontlineSurveyorUnit::StaticClass(), GroundedLocation, FRotator::ZeroRotator);
        }
        else
        {
            Unit = World->SpawnActor<AFrontlineUnit>(
                AFrontlineUnit::StaticClass(), GroundedLocation, FRotator::ZeroRotator);
        }

        if (IsValid(Unit))
        {
            Unit->SetFriendly(bFriendly);
            Unit->SetUnitRole(Role);
            AlignActorBottomToFloor(Unit);
        }
        return Unit;
    };

    const FVector FriendlySurveyorLocation = PlayerLocation + Axis * 2200.0f + Side * 1200.0f;
    const FVector FriendlyEngineerLocation = PlayerLocation + Axis * 1500.0f - Side * 2100.0f;
    const FVector RivalSurveyorLocation = EnemyLocation - Axis * 2200.0f - Side * 1200.0f;

    AFrontlineUnit* FriendlySurveyorBase = SpawnUnit(
        FriendlySurveyorLocation, true, EFrontlineUnitRole::Surveyor);
    AFrontlineUnit* FriendlyEngineer = SpawnUnit(
        FriendlyEngineerLocation, true, EFrontlineUnitRole::Engineer);
    AFrontlineUnit* RivalSurveyorBase = SpawnUnit(
        RivalSurveyorLocation, false, EFrontlineUnitRole::Surveyor);

    if (!IsValid(FriendlySurveyorBase) ||
        !IsValid(FriendlyEngineer) ||
        !IsValid(RivalSurveyorBase))
    {
        if (IsValid(FriendlySurveyorBase)) FriendlySurveyorBase->Destroy();
        if (IsValid(FriendlyEngineer)) FriendlyEngineer->Destroy();
        if (IsValid(RivalSurveyorBase)) RivalSurveyorBase->Destroy();
        for (AFrontlineRelayBeacon* Relay : Relays) Relay->Destroy();
        for (AFrontlineResourceDeposit* Deposit : Deposits) Deposit->Destroy();
        FriendlyHub->Destroy();
        RivalHub->Destroy();
        UE_LOG(LogTemp, Error, TEXT("[FRONTLINE] Required starting units could not be created; temporary gameplay actors were removed and authored markers were preserved."));
        return true;
    }

    if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(FriendlySurveyorBase);
        IsValid(Surveyor) && IsValid(FriendlyStartingDeposit))
    {
        Surveyor->BeginSupplyRun(FriendlyStartingDeposit);
    }
    if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(RivalSurveyorBase);
        IsValid(Surveyor) && IsValid(RivalStartingDeposit))
    {
        Surveyor->BeginSupplyRun(RivalStartingDeposit);
    }

    PlayerMarker->SetActorEnableCollision(false);
    PlayerMarker->SetActorHiddenInGame(true);
    EnemyMarker->SetActorEnableCollision(false);
    EnemyMarker->SetActorHiddenInGame(true);
    for (AStaticMeshActor* Marker : ResourceMarkers)
    {
        Marker->SetActorEnableCollision(false);
        Marker->SetActorHiddenInGame(true);
    }

    // Keep the map's authored PlayerStart out of the central resource field.
    for (TActorIterator<APlayerStart> It(World); It; ++It)
    {
        APlayerStart* PlayerStart = *It;
        if (IsValid(PlayerStart))
        {
            const FVector StartLocation = PlayerLocation + Axis * 2600.0f + Side * 900.0f;
            const FVector GroundedStartLocation(
                StartLocation.X,
                StartLocation.Y,
                FloorTopZ + 100.0f);
            PlayerStart->SetActorLocationAndRotation(
                GroundedStartLocation, (EnemyLocation - PlayerLocation).Rotation());
            break;
        }
    }

    // Preserve the small operation-specific reinforcements used by the existing game rules.
    switch (StartingOperation)
    {
    case EFrontlineOperationId::BlackoutProtocol:
        SpawnUnit(PlayerLocation + Axis * 3000.0f + Side * 2500.0f,
            true, EFrontlineUnitRole::Engineer);
        SpawnUnit(EnemyLocation - Axis * 3000.0f - Side * 2500.0f,
            false, EFrontlineUnitRole::Sentinel);
        break;
    case EFrontlineOperationId::SupplyLine:
        SpawnUnit(PlayerLocation + Axis * 3500.0f - Side * 2200.0f,
            true, EFrontlineUnitRole::Surveyor);
        SpawnUnit(EnemyLocation - Axis * 3500.0f + Side * 2200.0f,
            false, EFrontlineUnitRole::Sentinel);
        SpawnUnit(EnemyLocation - Axis * 2500.0f - Side * 3000.0f,
            false, EFrontlineUnitRole::Aegis);
        break;
    case EFrontlineOperationId::FrontierHold:
        SpawnUnit(PlayerLocation + Axis * 3800.0f + Side * 3000.0f,
            true, EFrontlineUnitRole::Engineer);
        SpawnUnit(PlayerLocation + Axis * 4200.0f - Side * 2500.0f,
            true, EFrontlineUnitRole::Sentinel);
        SpawnUnit(EnemyLocation - Axis * 3800.0f - Side * 3000.0f,
            false, EFrontlineUnitRole::Engineer);
        SpawnUnit(EnemyLocation - Axis * 4200.0f + Side * 2500.0f,
            false, EFrontlineUnitRole::Sentinel);
        break;
    default:
        break;
    }

    UE_LOG(LogTemp, Display,
        TEXT("[FRONTLINE] Authored map active: player base, enemy base, %d resource deposits, and 3 relay beacons."),
        Deposits.Num());
    UE_LOG(LogTemp, Display,
        TEXT("[FRONTLINE] Authored floor top Z: %.1f cm. Legacy map generation was bypassed."),
        FloorTopZ);
    return true;
}

void AFrontlineGameMode::SpawnOperationWorld()
{
    if (TrySpawnAuthoredMapOperationWorld())
    {
        return;
    }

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
        const FTransform DepositTransform(
            FRotator::ZeroRotator,
            MapWorldPoint(DepositCoordinate),
            FVector::OneVector);
        if (AFrontlineResourceDeposit* Deposit = SpawnResourceDeposit(DepositTransform, nullptr, 1400))
        {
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
