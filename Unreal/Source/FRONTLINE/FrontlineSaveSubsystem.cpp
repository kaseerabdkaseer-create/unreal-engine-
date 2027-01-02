#include "FrontlineSaveSubsystem.h"

#include "FrontlineBuilding.h"
#include "FrontlineCommandDoctrineSubsystem.h"
#include "FrontlineDurabilityComponent.h"
#include "FrontlineEconomySubsystem.h"
#include "FrontlineFogSubsystem.h"
#include "FrontlineGameMode.h"
#include "FrontlineGeneralSubsystem.h"
#include "FrontlineResearchSubsystem.h"
#include "FrontlineObjectiveSubsystem.h"
#include "FrontlineProductionSubsystem.h"
#include "FrontlineRelayBeacon.h"
#include "FrontlineRivalEconomySubsystem.h"
#include "FrontlineResourceDeposit.h"
#include "FrontlineSaveGame.h"
#include "FrontlineSurveyorUnit.h"
#include "FrontlineUnit.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"

namespace FrontlineSave
{
    constexpr int32 LocalUserIndex = 0;

    template<typename TEnum>
    uint8 EnumToByte(const TEnum Value)
    {
        return static_cast<uint8>(Value);
    }
}

bool UFrontlineSaveSubsystem::HasSave(const FString& SlotName, const int32 UserIndex) const
{
    return UGameplayStatics::DoesSaveGameExist(SlotName, UserIndex);
}

bool UFrontlineSaveSubsystem::SaveCurrentGame(
    FText& OutFailureReason,
    const FString& SlotName)
{
    OutFailureReason = FText::GetEmpty();

    UWorld* World = GetWorld();
    if (!World || SlotName.IsEmpty())
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "SaveNoWorld", "The operation cannot be saved right now.");
        return false;
    }

    UFrontlineSaveGame* SaveData = Cast<UFrontlineSaveGame>(
        UGameplayStatics::CreateSaveGameObject(UFrontlineSaveGame::StaticClass()));

    if (!SaveData)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "SaveCreateFailed", "The local save could not be created.");
        return false;
    }

    SaveData->SaveVersion = UFrontlineSaveGame::CurrentSaveVersion;
    SaveData->SavedAtUtc = FDateTime::UtcNow();
    SaveData->MapName = World->GetMapName();
    if (const AFrontlineGameMode* GameMode = Cast<AFrontlineGameMode>(World->GetAuthGameMode()))
    {
        SaveData->TheatreId = static_cast<uint8>(GameMode->GetSelectedTheatre());
        SaveData->DoctrineId = static_cast<uint8>(GameMode->GetSelectedDoctrine());
    }

    if (const UFrontlineEconomySubsystem* Economy =
        GetGameInstance()->GetSubsystem<UFrontlineEconomySubsystem>())
    {
        SaveData->Credits = Economy->GetBalance(EFrontlineResource::Credits);
        SaveData->Alloy = Economy->GetBalance(EFrontlineResource::Alloy);
        SaveData->Energy = Economy->GetBalance(EFrontlineResource::Energy);
        SaveData->AlloyCapacity = Economy->GetStorageCapacity(EFrontlineResource::Alloy);
        SaveData->EnergyCapacity = Economy->GetStorageCapacity(EFrontlineResource::Energy);
        SaveData->MarketAlloyStock = Economy->GetMarketStock(EFrontlineResource::Alloy);
        SaveData->MarketEnergyStock = Economy->GetMarketStock(EFrontlineResource::Energy);
        SaveData->RecentTransactions = Economy->GetRecentTransactions();
    }

    if (const UFrontlineRivalEconomySubsystem* RivalEconomy = World->GetSubsystem<UFrontlineRivalEconomySubsystem>())
    {
        SaveData->RivalCredits = RivalEconomy->GetRivalCredits();
        SaveData->RivalAlloy = RivalEconomy->GetRivalAlloy();
        SaveData->RivalEnergy = RivalEconomy->GetRivalEnergy();
        SaveData->RivalFractionalCreditsIncome = RivalEconomy->GetFractionalCreditsIncome();
        SaveData->RivalFractionalAlloyIncome = RivalEconomy->GetFractionalAlloyIncome();
        SaveData->RivalFractionalEnergyBalance = RivalEconomy->GetFractionalEnergyBalance();
        SaveData->RivalResearchPoints = RivalEconomy->GetRivalResearchPoints();
        SaveData->RivalAlloyRefinementResearchLevel = RivalEconomy->GetAlloyRefinementLevel();
        SaveData->RivalPowerManagementResearchLevel = RivalEconomy->GetPowerManagementLevel();
        SaveData->RivalLogisticsResearchLevel = RivalEconomy->GetLogisticsCoordinationLevel();
        SaveData->RivalIndustrialAutomationResearchLevel = RivalEconomy->GetIndustrialAutomationLevel();
        SaveData->RivalProductionQueue = RivalEconomy->ExportCombatQueueState();
    }

    if (const UFrontlineGeneralSubsystem* General =
        GetGameInstance()->GetSubsystem<UFrontlineGeneralSubsystem>())
    {
        SaveData->GeneralRank = General->GetGeneralRank();
        SaveData->CommandPoints = General->GetCommandPoints();
        SaveData->GeneralExperience = General->GetGeneralExperience();
        SaveData->GeneralSkillPoints = General->GetGeneralSkillPoints();
        SaveData->UnlockedGeneralAbilities = General->GetUnlockedAbilityIds();
        SaveData->RewardedRelayIds = General->GetRewardedRelayIds();
    }

    if (const UFrontlineResearchSubsystem* Research =
        GetGameInstance()->GetSubsystem<UFrontlineResearchSubsystem>())
    {
        SaveData->PlayerResearchPoints = Research->GetResearchPoints();
        SaveData->PlayerArmorResearchLevel = Research->GetArmorResearchLevel();
        SaveData->PlayerOpticsResearchLevel = Research->GetOpticsResearchLevel();
        SaveData->PlayerLogisticsResearchLevel = Research->GetLogisticsResearchLevel();
    }

    if (const UFrontlineProductionSubsystem* Production = World->GetSubsystem<UFrontlineProductionSubsystem>())
    {
        SaveData->ProductionQueue = Production->ExportQueueState();
    }

    if (const UFrontlineFogSubsystem* Fog = World->GetSubsystem<UFrontlineFogSubsystem>())
    {
        SaveData->FogGridWidth = Fog->GetGridWidth();
        SaveData->FogDiscoveredCells = Fog->ExportDiscoveredCells();
    }

    if (const UFrontlineObjectiveSubsystem* Objectives = World->GetSubsystem<UFrontlineObjectiveSubsystem>())
    {
        SaveData->OperationId = static_cast<uint8>(Objectives->GetOperationId());
        SaveData->DifficultyId = static_cast<uint8>(Objectives->GetDifficultyId());
        SaveData->MissionElapsedSeconds = Objectives->GetMissionElapsedSeconds();
        SaveData->FriendlyHoldSeconds = Objectives->GetFriendlyHoldSeconds();
        SaveData->RivalHoldSeconds = Objectives->GetRivalHoldSeconds();
        SaveData->OperationResult = static_cast<uint8>(Objectives->GetOperationResult());
        SaveData->OperationResultReason = Objectives->GetOperationResultReason();
        SaveData->FinalFriendlyTimeoutScore = Objectives->GetFriendlyTimeoutScore();
        SaveData->FinalRivalTimeoutScore = Objectives->GetRivalTimeoutScore();
    }

    for (TActorIterator<AFrontlineBuilding> It(World); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || Building->IsPlacementPreview())
        {
            continue;
        }

        FFrontlineSavedBuilding& Record = SaveData->Buildings.AddDefaulted_GetRef();
        Record.Location = Building->GetActorLocation();
        Record.Rotation = Building->GetActorRotation();
        Record.BuildingType = FrontlineSave::EnumToByte(Building->GetBuildingType());
        Record.BuildingState = FrontlineSave::EnumToByte(Building->GetBuildingState());
        Record.bFriendly = Building->IsFriendly();
        Record.Footprint = Building->GetFootprintCells();
        Record.AlloyCost = Building->GetAlloyBuildCost();
        Record.EnergyCost = Building->GetEnergyBuildCost();
        Record.CurrentIntegrity = Building->GetCurrentIntegrity();
        Record.MaximumIntegrity = Building->GetMaximumIntegrity();
        Record.ConstructionDuration = Building->GetConstructionDuration();
        Record.ModelHeight = Building->GetModelHeight();
        Record.ConstructionProgress = Building->GetConstructionProgress();
        Record.bHasRallyPoint = Building->HasRallyPoint();
        Record.RallyPoint = Building->GetRallyPoint();
        Record.bHasEngineerConstructionSupport = Building->HasEngineerConstructionSupport();
        Record.ConstructionWorkLocation = Building->GetConstructionWorkLocation();
    }

    for (TActorIterator<AFrontlineUnit> It(World); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit))
        {
            continue;
        }

        FFrontlineSavedUnit& Record = SaveData->Units.AddDefaulted_GetRef();
        Record.Location = Unit->GetActorLocation();
        Record.Rotation = Unit->GetActorRotation();
        Record.bFriendly = Unit->IsFriendly();
        Record.UnitRole = FrontlineSave::EnumToByte(Unit->GetUnitRole());
        Record.MovementDomain = FrontlineSave::EnumToByte(Unit->GetMovementDomain());
        Record.AirMovementState = FrontlineSave::EnumToByte(Unit->GetAirMovementState());
        Record.AirGroundLevel = Unit->GetAirGroundLevel();
        Record.bHasHomeAirbaseAssignment = Unit->HasHomeAirbaseAssignment();
        Record.HomeAirbaseLocation = Unit->GetHomeAirbaseLocation();
        Record.HomeAirbaseParkingSlot = Unit->GetHomeAirbaseParkingSlot();
        Record.AirFuel = Unit->GetAirFuel();
        Record.CurrentOrder = FrontlineSave::EnumToByte(Unit->GetCurrentOrder());
        Record.MoveDestination = Unit->GetMoveDestination();
        if (Unit->GetCurrentOrder() == EFrontlineUnitOrder::Move)
        {
            Record.QueuedMoveWaypoints = Unit->GetQueuedMoveWaypoints();
        }
        Record.CurrentIntegrity = Unit->GetCurrentIntegrity();
        Record.MaximumIntegrity = Unit->GetMaximumIntegrity();
        Record.Experience = Unit->GetExperience();
        Record.VeterancyRank = Unit->GetVeterancyRank();
        if (Record.CurrentOrder == static_cast<uint8>(EFrontlineUnitOrder::AttackTarget) ||
            Record.CurrentOrder == static_cast<uint8>(EFrontlineUnitOrder::RepairTarget))
        {
            Record.CurrentOrder = static_cast<uint8>(EFrontlineUnitOrder::Idle);
        }

        if (const AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(Unit))
        {
            Record.bIsSurveyor = true;
            Record.SurveyorCargoAlloy = Surveyor->GetCargoAlloy();
            if (const AFrontlineResourceDeposit* Deposit = Surveyor->GetAssignedDeposit();
                IsValid(Deposit))
            {
                Record.bHasAssignedDeposit = true;
                Record.AssignedDepositLocation = Deposit->GetActorLocation();
            }
        }
    }

    for (TActorIterator<AFrontlineResourceDeposit> It(World); It; ++It)
    {
        const AFrontlineResourceDeposit* Deposit = *It;
        if (!IsValid(Deposit))
        {
            continue;
        }

        FFrontlineSavedDeposit& Record = SaveData->Deposits.AddDefaulted_GetRef();
        Record.Location = Deposit->GetActorLocation();
        Record.Rotation = Deposit->GetActorRotation();
        Record.InitialAlloy = Deposit->GetInitialAlloy();
        Record.RemainingAlloy = Deposit->GetRemainingAlloy();
    }

    for (TActorIterator<AFrontlineRelayBeacon> It(World); It; ++It)
    {
        const AFrontlineRelayBeacon* Relay = *It;
        if (!IsValid(Relay))
        {
            continue;
        }

        FFrontlineSavedRelay& Record = SaveData->Relays.AddDefaulted_GetRef();
        Record.RelayId = Relay->GetRelayId();
        Record.Location = Relay->GetActorLocation();
        Record.Rotation = Relay->GetActorRotation();
        Record.OwnerTeam = FrontlineSave::EnumToByte(Relay->GetOwnerTeam());
    }

    if (!UGameplayStatics::SaveGameToSlot(SaveData, SlotName, FrontlineSave::LocalUserIndex))
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "SaveWriteFailed", "The save file could not be written to this device.");
        return false;
    }

    return true;
}

bool UFrontlineSaveSubsystem::LoadGame(
    FText& OutFailureReason,
    const FString& SlotName)
{
    OutFailureReason = FText::GetEmpty();

    UWorld* World = GetWorld();
    if (!World || SlotName.IsEmpty())
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "LoadNoWorld", "The operation cannot be loaded right now.");
        return false;
    }

    if (!UGameplayStatics::DoesSaveGameExist(SlotName, FrontlineSave::LocalUserIndex))
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "LoadNoSave", "There is no saved operation on this device.");
        return false;
    }

    UFrontlineSaveGame* SaveData = Cast<UFrontlineSaveGame>(
        UGameplayStatics::LoadGameFromSlot(SlotName, FrontlineSave::LocalUserIndex));

    if (!SaveData || SaveData->SaveVersion < 1 || SaveData->SaveVersion > UFrontlineSaveGame::CurrentSaveVersion)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "LoadVersionUnsupported", "This save version is not supported.");
        return false;
    }

    const FString CurrentMapName = World->GetMapName();
    if (!SaveData->MapName.IsEmpty() && SaveData->MapName != CurrentMapName)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "LoadWrongMap", "This save belongs to a different theatre.");
        return false;
    }

    const EFrontlineOperationId SavedOperation =
        static_cast<EFrontlineOperationId>(FMath::Min<uint8>(
            SaveData->OperationId,
            static_cast<uint8>(EFrontlineOperationId::FrontierSurvey)));
    const EFrontlineDifficulty SavedDifficulty =
        static_cast<EFrontlineDifficulty>(FMath::Min<uint8>(
            SaveData->DifficultyId,
            static_cast<uint8>(EFrontlineDifficulty::Veteran)));
    const EFrontlineTheatreId SavedTheatre =
        static_cast<EFrontlineTheatreId>(FMath::Min<uint8>(
            SaveData->TheatreId,
            static_cast<uint8>(EFrontlineTheatreId::HarborDistrict)));
    const EFrontlineCommandDoctrine SavedDoctrine =
        static_cast<EFrontlineCommandDoctrine>(FMath::Min<uint8>(
            SaveData->DoctrineId,
            static_cast<uint8>(EFrontlineCommandDoctrine::BastionEngineering)));

    if (UFrontlineCommandDoctrineSubsystem* Doctrine =
        GetGameInstance()->GetSubsystem<UFrontlineCommandDoctrineSubsystem>())
    {
        Doctrine->SetDoctrine(SavedDoctrine);
    }

    if (AFrontlineGameMode* GameMode = Cast<AFrontlineGameMode>(World->GetAuthGameMode()))
    {
        if (!GameMode->HasStartedOperation())
        {
            if (!GameMode->StartSelectedOperation(SavedOperation, SavedDifficulty, SavedTheatre, SavedDoctrine))
            {
                OutFailureReason = NSLOCTEXT("FRONTLINE", "LoadStartTheatreFailed", "The saved theatre could not be prepared.");
                return false;
            }
        }
        else if (GameMode->GetSelectedTheatre() != SavedTheatre ||
            GameMode->GetSelectedDoctrine() != SavedDoctrine)
        {
            OutFailureReason = NSLOCTEXT("FRONTLINE", "LoadTheatreMismatch", "Start the matching theatre before loading this saved operation.");
            return false;
        }
    }

    // Clear the current blockout/runtime actors before restoring the saved state.
    for (TActorIterator<AFrontlineBuilding> It(World); It; ++It)
    {
        if (IsValid(*It))
        {
            It->Destroy();
        }
    }
    for (TActorIterator<AFrontlineUnit> It(World); It; ++It)
    {
        if (IsValid(*It))
        {
            It->Destroy();
        }
    }
    for (TActorIterator<AFrontlineResourceDeposit> It(World); It; ++It)
    {
        if (IsValid(*It))
        {
            It->Destroy();
        }
    }
    for (TActorIterator<AFrontlineRelayBeacon> It(World); It; ++It)
    {
        if (IsValid(*It))
        {
            It->Destroy();
        }
    }

    if (UFrontlineEconomySubsystem* Economy =
        GetGameInstance()->GetSubsystem<UFrontlineEconomySubsystem>())
    {
        Economy->RestoreEconomyState(
            SaveData->Credits,
            SaveData->Alloy,
            SaveData->Energy,
            SaveData->AlloyCapacity,
            SaveData->EnergyCapacity,
            SaveData->MarketAlloyStock,
            SaveData->MarketEnergyStock,
            SaveData->RecentTransactions);
    }

    if (UFrontlineRivalEconomySubsystem* RivalEconomy = World->GetSubsystem<UFrontlineRivalEconomySubsystem>())
    {
        RivalEconomy->RestoreEconomyState(
            SaveData->RivalCredits,
            SaveData->RivalAlloy,
            SaveData->RivalEnergy,
            SaveData->RivalFractionalCreditsIncome,
            SaveData->RivalFractionalAlloyIncome,
            SaveData->RivalFractionalEnergyBalance);
    }

    if (UFrontlineGeneralSubsystem* General =
        GetGameInstance()->GetSubsystem<UFrontlineGeneralSubsystem>())
    {
        General->RestoreProgression(
            SaveData->GeneralRank,
            SaveData->CommandPoints,
            SaveData->RewardedRelayIds,
            SaveData->GeneralExperience,
            SaveData->GeneralSkillPoints,
            SaveData->UnlockedGeneralAbilities);
    }

    if (UFrontlineResearchSubsystem* Research =
        GetGameInstance()->GetSubsystem<UFrontlineResearchSubsystem>())
    {
        Research->RestoreResearchState(
            SaveData->SaveVersion >= 18 ? SaveData->PlayerResearchPoints : 0.0f,
            SaveData->SaveVersion >= 18 ? SaveData->PlayerArmorResearchLevel : 0,
            SaveData->SaveVersion >= 18 ? SaveData->PlayerOpticsResearchLevel : 0,
            SaveData->SaveVersion >= 18 ? SaveData->PlayerLogisticsResearchLevel : 0);
    }

    FActorSpawnParameters SpawnParameters;
    SpawnParameters.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

    for (const FFrontlineSavedBuilding& Record : SaveData->Buildings)
    {
        if (!FrontlineBuildingTypeIds::IsKnownSerializedValue(Record.BuildingType))
        {
            // Skip corrupt future/unknown IDs instead of restoring the wrong facility.
            continue;
        }

        const EFrontlineBuildingType Type = static_cast<EFrontlineBuildingType>(Record.BuildingType);
        const EFrontlineBuildingState State = static_cast<EFrontlineBuildingState>(
            FMath::Min<uint8>(Record.BuildingState, static_cast<uint8>(EFrontlineBuildingState::Disabled)));

        const float RestoredModelHeight = Record.ModelHeight > 0.0f
            ? Record.ModelHeight
            : AFrontlineBuilding::GetDefaultModelHeight(Type);
        FVector RestoreLocation = Record.Location;
        RestoreLocation.Z = -55.0f + RestoredModelHeight * 0.5f;

        AFrontlineBuilding* Building = World->SpawnActor<AFrontlineBuilding>(
            AFrontlineBuilding::StaticClass(),
            RestoreLocation,
            Record.Rotation,
            SpawnParameters);

        if (IsValid(Building))
        {
            Building->RestorePersistentState(
                Type,
                State,
                Record.bFriendly,
                Record.Footprint,
                Record.AlloyCost,
                Record.EnergyCost,
                Record.ConstructionDuration,
                Record.ConstructionProgress,
                Record.bHasRallyPoint,
                Record.RallyPoint,
                RestoredModelHeight,
                Record.bHasEngineerConstructionSupport,
                Record.ConstructionWorkLocation);
            if (UFrontlineDurabilityComponent* Durability = Building->GetDurability())
            {
                Durability->RestoreSavedIntegrity(Record.CurrentIntegrity, Record.MaximumIntegrity);
            }
        }
    }

    if (UFrontlineRivalEconomySubsystem* RivalEconomy = World->GetSubsystem<UFrontlineRivalEconomySubsystem>())
    {
        if (SaveData->SaveVersion >= 15)
        {
            RivalEconomy->RestoreCombatQueueState(SaveData->RivalProductionQueue);
        }
        else
        {
            RivalEconomy->RestoreCombatQueueState({});
        }
    }

    if (UFrontlineProductionSubsystem* Production = World->GetSubsystem<UFrontlineProductionSubsystem>())
    {
        Production->RestoreQueueState(SaveData->ProductionQueue);
    }

    if (UFrontlineFogSubsystem* Fog = World->GetSubsystem<UFrontlineFogSubsystem>())
    {
        const int32 SavedFogGridWidth = SaveData->SaveVersion >= 11 ? SaveData->FogGridWidth : 56;
        Fog->RestoreDiscoveredCells(SaveData->FogDiscoveredCells, SavedFogGridWidth);
    }



    for (const FFrontlineSavedDeposit& Record : SaveData->Deposits)
    {
        AFrontlineResourceDeposit* Deposit = World->SpawnActor<AFrontlineResourceDeposit>(
            AFrontlineResourceDeposit::StaticClass(),
            Record.Location,
            Record.Rotation,
            SpawnParameters);

        if (IsValid(Deposit))
        {
            Deposit->RestoreRemainingAlloy(Record.RemainingAlloy);
        }
    }

    for (const FFrontlineSavedRelay& Record : SaveData->Relays)
    {
        AFrontlineRelayBeacon* Relay = World->SpawnActor<AFrontlineRelayBeacon>(
            AFrontlineRelayBeacon::StaticClass(),
            Record.Location,
            Record.Rotation,
            SpawnParameters);

        if (IsValid(Relay))
        {
            Relay->SetRelayId(Record.RelayId);
            const EFrontlineRelayOwner Owner = static_cast<EFrontlineRelayOwner>(
                FMath::Min<uint8>(Record.OwnerTeam, static_cast<uint8>(EFrontlineRelayOwner::Rival)));
            Relay->RestoreOwner(Owner);
        }
    }

    for (const FFrontlineSavedUnit& Record : SaveData->Units)
    {
        const EFrontlineUnitRole Role = static_cast<EFrontlineUnitRole>(
            FMath::Min<uint8>(Record.UnitRole, static_cast<uint8>(EFrontlineUnitRole::Wraith)));
        AFrontlineUnit* Unit = nullptr;

        if (Record.bIsSurveyor)
        {
            Unit = World->SpawnActor<AFrontlineSurveyorUnit>(
                AFrontlineSurveyorUnit::StaticClass(),
                Record.Location,
                Record.Rotation,
                SpawnParameters);
        }
        else
        {
            Unit = World->SpawnActor<AFrontlineUnit>(
                AFrontlineUnit::StaticClass(),
                Record.Location,
                Record.Rotation,
                SpawnParameters);
        }

        if (!IsValid(Unit))
        {
            continue;
        }

        Unit->SetFriendly(Record.bFriendly);
        Unit->SetUnitRole(Role);
        if (SaveData->SaveVersion >= 10)
        {
            const EFrontlineMovementDomain SavedDomain = static_cast<EFrontlineMovementDomain>(
                FMath::Min<uint8>(Record.MovementDomain, static_cast<uint8>(EFrontlineMovementDomain::Naval)));
            const EFrontlineAirMovementState SavedAirState = static_cast<EFrontlineAirMovementState>(
                FMath::Min<uint8>(Record.AirMovementState, static_cast<uint8>(EFrontlineAirMovementState::Landing)));
            Unit->RestoreMovementState(SavedDomain, SavedAirState, Record.AirGroundLevel);
        }
        else
        {
            // Legacy saves predate explicit movement domains. Infer Wraith's air domain from its role.
            Unit->RestoreMovementState(Unit->GetMovementDomain(), EFrontlineAirMovementState::Grounded, Record.Location.Z);
        }
        if (SaveData->SaveVersion >= 13 && Record.bHasHomeAirbaseAssignment)
        {
            Unit->RestoreHomeAirbaseAssignment(Record.HomeAirbaseLocation, Record.HomeAirbaseParkingSlot);
        }
        Unit->RestoreAirFuel(SaveData->SaveVersion >= 14 ? Record.AirFuel : 100.0f);
        if (UFrontlineDurabilityComponent* Durability = Unit->GetDurability())
        {
            Durability->RestoreSavedIntegrity(Record.CurrentIntegrity, Record.MaximumIntegrity);
        }
        Unit->RestoreVeterancy(Record.Experience, Record.VeterancyRank);

        const EFrontlineUnitOrder Order = static_cast<EFrontlineUnitOrder>(
            FMath::Min<uint8>(Record.CurrentOrder, static_cast<uint8>(EFrontlineUnitOrder::ReturnToBase)));
        if (AFrontlineSurveyorUnit* Surveyor = Cast<AFrontlineSurveyorUnit>(Unit))
        {
            // Restore cargo first so an in-flight delivery retains priority.
            Surveyor->RestoreCargoAlloy(Record.SurveyorCargoAlloy);

            if (SaveData->SaveVersion >= 19 && Record.bHasAssignedDeposit)
            {
                for (TActorIterator<AFrontlineResourceDeposit> DepositIt(World); DepositIt; ++DepositIt)
                {
                    AFrontlineResourceDeposit* Deposit = *DepositIt;
                    if (!IsValid(Deposit) || Deposit->IsDepleted() ||
                        FVector::DistSquared(Deposit->GetActorLocation(), Record.AssignedDepositLocation) >
                            FMath::Square(10.0f))
                    {
                        continue;
                    }

                    Surveyor->RestoreAssignedDeposit(Deposit);
                    break;
                }
            }

            // Keep old manual routes compatible, but never follow a stale saved
            // deposit location when a version-19 logistics assignment failed to resolve.
            if (!Record.bHasAssignedDeposit && SaveData->SaveVersion >= 12 &&
                Record.SurveyorCargoAlloy <= 0 && Order == EFrontlineUnitOrder::Move)
            {
                Unit->RestorePersistentOrder(Order, Record.MoveDestination);
                Unit->RestoreQueuedMoveWaypoints(Record.QueuedMoveWaypoints);
            }
        }
        else
        {
            Unit->RestorePersistentOrder(Order, Record.MoveDestination);
            if (SaveData->SaveVersion >= 12)
            {
                Unit->RestoreQueuedMoveWaypoints(Record.QueuedMoveWaypoints);
            }
        }
    }

    if (UFrontlineObjectiveSubsystem* Objectives = World->GetSubsystem<UFrontlineObjectiveSubsystem>())
    {
        const EFrontlineOperationId Operation = static_cast<EFrontlineOperationId>(
            FMath::Min<uint8>(SaveData->OperationId, static_cast<uint8>(EFrontlineOperationId::FrontierSurvey)));
        const EFrontlineOperationResult Result = static_cast<EFrontlineOperationResult>(
            FMath::Min<uint8>(SaveData->OperationResult, static_cast<uint8>(EFrontlineOperationResult::Draw)));
        const EFrontlineDifficulty Difficulty = static_cast<EFrontlineDifficulty>(
            FMath::Min<uint8>(SaveData->DifficultyId, static_cast<uint8>(EFrontlineDifficulty::Veteran)));
        Objectives->RestoreMissionState(
            Operation,
            SaveData->MissionElapsedSeconds,
            SaveData->FriendlyHoldSeconds,
            SaveData->RivalHoldSeconds,
            Result,
            Difficulty,
            SaveData->SaveVersion >= 17 ? SaveData->FinalFriendlyTimeoutScore : -1.0f,
            SaveData->SaveVersion >= 17 ? SaveData->FinalRivalTimeoutScore : -1.0f,
            SaveData->SaveVersion >= 17 ? SaveData->OperationResultReason : FString());

        if (UFrontlineRivalEconomySubsystem* RivalEconomy = World->GetSubsystem<UFrontlineRivalEconomySubsystem>())
        {
            RivalEconomy->ConfigureDifficulty(Difficulty, false);
            RivalEconomy->RestoreResearchState(
                SaveData->RivalResearchPoints,
                SaveData->RivalAlloyRefinementResearchLevel,
                SaveData->RivalPowerManagementResearchLevel,
                SaveData->RivalLogisticsResearchLevel,
                SaveData->RivalIndustrialAutomationResearchLevel);
        }
    }

    return true;
}
