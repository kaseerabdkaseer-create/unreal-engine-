#include "FrontlineRivalEconomySubsystem.h"

#include "FrontlineGameMode.h"

#include "FrontlineBuildSubsystem.h"
#include "FrontlineFogSubsystem.h"
#include "FrontlineResourceDeposit.h"
#include "FrontlineSurveyorUnit.h"
#include "FrontlineUnit.h"

#include "Engine/World.h"
#include "EngineUtils.h"

namespace FrontlineRivalEconomy
{
    constexpr float GridCellSize = 300.0f;
    constexpr float GroundHeight = -55.0f;
    constexpr float PassiveCreditsPerSecond = 0.55f;
    constexpr float PassiveAlloyPerSecond = 0.85f;
    constexpr float PassiveEnergyPerSecond = 1.25f;
    constexpr float ExtractorAlloyPerSecond = 3.2f;
    constexpr float GeneratorEnergyPerSecond = 4.8f;
    constexpr float TradeCreditsPerSecond = 0.45f;
    constexpr float ConstructionDecisionSeconds = 18.0f;

    const FVector CandidateOffsets[] =
    {
        FVector(2200.0f, 0.0f, 0.0f),
        FVector(-2200.0f, 0.0f, 0.0f),
        FVector(0.0f, 2200.0f, 0.0f),
        FVector(0.0f, -2200.0f, 0.0f),
        FVector(2600.0f, 1800.0f, 0.0f),
        FVector(-2600.0f, 1800.0f, 0.0f),
        FVector(2600.0f, -1800.0f, 0.0f),
        FVector(-2600.0f, -1800.0f, 0.0f),
        FVector(4000.0f, 0.0f, 0.0f),
        FVector(-4000.0f, 0.0f, 0.0f),
        FVector(0.0f, 4000.0f, 0.0f),
        FVector(0.0f, -4000.0f, 0.0f)
    };
}

void UFrontlineRivalEconomySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    TickAccumulator = 0.0f;
    BuildTimer = 0.0f;
    BuildCooldownSeconds = 7.0f;
    LogisticsProductionTimer = 12.0f;
    AirProductionTimer = 24.0f;
    GroundProductionTimer = 0.0f;
    bPowerShortage = false;
    CachedBuildingCount = CountRivalBuildings();
    FractionalCreditsIncome = 0.0f;
    FractionalAlloyIncome = 0.0f;
    FractionalEnergyBalance = 0.0f;
}

TStatId UFrontlineRivalEconomySubsystem::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UFrontlineRivalEconomySubsystem, STATGROUP_Tickables);
}

void UFrontlineRivalEconomySubsystem::Tick(const float DeltaTime)
{
    if (DeltaTime <= 0.0f || !GetWorld())
    {
        return;
    }

    const AFrontlineGameMode* GameMode =
        Cast<AFrontlineGameMode>(GetWorld()->GetAuthGameMode());
    if (GameMode && !GameMode->IsOperationStarted())
    {
        return;
    }

    TickAccumulator += DeltaTime;
    BuildTimer += DeltaTime;
    LogisticsProductionTimer += DeltaTime;
    GroundProductionTimer += DeltaTime;

    while (TickAccumulator >= 1.0f)
    {
        TickAccumulator -= 1.0f;
        SimulateOneSecond();
    }

    const float AutomationCooldownMultiplier =
        FMath::Pow(0.90f, static_cast<float>(IndustrialAutomationResearchLevel));
    const float EffectiveBuildCooldown =
        BuildCooldownSeconds * AutomationCooldownMultiplier;

    if (BuildTimer >= EffectiveBuildCooldown)
    {
        BuildTimer = 0.0f;
        TryExpandRivalBase();
    }

    if (LogisticsProductionTimer >= 20.0f)
    {
        LogisticsProductionTimer = 0.0f;
        TryProduceRivalSurveyor();
    }

    AirProductionTimer += DeltaTime;
    float GroundProductionCooldown = 18.0f;
    if (DifficultyId == EFrontlineDifficulty::Casual)
    {
        GroundProductionCooldown = 24.0f;
    }
    else if (DifficultyId == EFrontlineDifficulty::Veteran)
    {
        GroundProductionCooldown = 13.0f;
    }

    if (GroundProductionTimer >= GroundProductionCooldown)
    {
        GroundProductionTimer = 0.0f;
        TryProduceRivalCombatUnit();
    }

    TickRivalCombatQueue(DeltaTime);

    if (AirProductionTimer >= 36.0f)
    {
        AirProductionTimer = 0.0f;
        TryProduceRivalWraith();
        TryProduceRivalSkyguard();
    }
}

void UFrontlineRivalEconomySubsystem::ConfigureDifficulty(
    const EFrontlineDifficulty InDifficulty,
    const bool bResetLedger)
{
    DifficultyId = InDifficulty;

    switch (DifficultyId)
    {
    case EFrontlineDifficulty::Casual:
        IncomeMultiplier = 0.78f;
        BuildCooldownSeconds = 28.0f;
        BaseMaximumSurveyorCount = 1;
        MaximumSurveyorCount = BaseMaximumSurveyorCount + LogisticsResearchLevel;
        if (bResetLedger)
        {
            Credits = 1400;
            Alloy = 520;
            Energy = 420;
            RivalResearchPoints = 0.0f;
            AlloyRefinementResearchLevel = 0;
            PowerManagementResearchLevel = 0;
            LogisticsResearchLevel = 0;
            IndustrialAutomationResearchLevel = 0;
            MaximumSurveyorCount = BaseMaximumSurveyorCount;
        }
        break;

    case EFrontlineDifficulty::Veteran:
        IncomeMultiplier = 1.22f;
        BuildCooldownSeconds = 14.0f;
        BaseMaximumSurveyorCount = 3;
        MaximumSurveyorCount = BaseMaximumSurveyorCount + LogisticsResearchLevel;
        if (bResetLedger)
        {
            Credits = 2200;
            Alloy = 900;
            Energy = 700;
            RivalResearchPoints = 0.0f;
            AlloyRefinementResearchLevel = 0;
            PowerManagementResearchLevel = 0;
            LogisticsResearchLevel = 0;
            IndustrialAutomationResearchLevel = 0;
            MaximumSurveyorCount = BaseMaximumSurveyorCount;
        }
        break;

    case EFrontlineDifficulty::Standard:
    default:
        IncomeMultiplier = 1.0f;
        BuildCooldownSeconds = 20.0f;
        BaseMaximumSurveyorCount = 2;
        MaximumSurveyorCount = BaseMaximumSurveyorCount + LogisticsResearchLevel;
        if (bResetLedger)
        {
            Credits = 1800;
            Alloy = 720;
            Energy = 520;
            RivalResearchPoints = 0.0f;
            AlloyRefinementResearchLevel = 0;
            PowerManagementResearchLevel = 0;
            LogisticsResearchLevel = 0;
            IndustrialAutomationResearchLevel = 0;
            MaximumSurveyorCount = BaseMaximumSurveyorCount;
        }
        break;
    }
}

void UFrontlineRivalEconomySubsystem::RestoreResearchState(
    const float InResearchPoints,
    const int32 InAlloyRefinementLevel,
    const int32 InPowerManagementLevel,
    const int32 InLogisticsResearchLevel,
    const int32 InIndustrialAutomationLevel)
{
    RivalResearchPoints = FMath::Clamp(InResearchPoints, 0.0f, 500.0f);
    AlloyRefinementResearchLevel = FMath::Clamp(InAlloyRefinementLevel, 0, 2);
    PowerManagementResearchLevel = FMath::Clamp(InPowerManagementLevel, 0, 2);
    LogisticsResearchLevel = FMath::Clamp(InLogisticsResearchLevel, 0, 1);
    IndustrialAutomationResearchLevel = FMath::Clamp(InIndustrialAutomationLevel, 0, 2);
    MaximumSurveyorCount = BaseMaximumSurveyorCount + LogisticsResearchLevel;
}

void UFrontlineRivalEconomySubsystem::RestoreEconomyState(
    const int64 InCredits,
    const int64 InAlloy,
    const int64 InEnergy,
    const float InFractionalCreditsIncome,
    const float InFractionalAlloyIncome,
    const float InFractionalEnergyBalance)
{
    Credits = FMath::Clamp<int64>(InCredits, 0, MaximumCredits);
    // Preserve existing stock when capacity falls; new income is capped below.
    Alloy = FMath::Max<int64>(0, InAlloy);
    Energy = FMath::Max<int64>(0, InEnergy);
    FractionalCreditsIncome = FMath::Clamp(InFractionalCreditsIncome, 0.0f, 0.999f);
    FractionalAlloyIncome = FMath::Clamp(InFractionalAlloyIncome, 0.0f, 0.999f);
    FractionalEnergyBalance = FMath::Clamp(InFractionalEnergyBalance, -0.999f, 0.999f);
}

AFrontlineBuilding* UFrontlineRivalEconomySubsystem::FindRivalCommandHub() const
{
    if (!GetWorld())
    {
        return nullptr;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        AFrontlineBuilding* Building = *It;
        if (IsValid(Building) &&
            !Building->IsFriendly() &&
            !Building->IsPlacementPreview() &&
            Building->GetBuildingType() == EFrontlineBuildingType::CommandHub &&
            Building->IsOperational() &&
            Building->IsConstructionComplete())
        {
            return Building;
        }
    }

    return nullptr;
}

int32 UFrontlineRivalEconomySubsystem::CountRivalBuildings(
    const EFrontlineBuildingType Type) const
{
    int32 Count = 0;
    if (!GetWorld())
    {
        return Count;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (IsValid(Building) &&
            !Building->IsFriendly() &&
            !Building->IsPlacementPreview() &&
            Building->GetBuildingType() == Type)
        {
            ++Count;
        }
    }

    return Count;
}

int32 UFrontlineRivalEconomySubsystem::CountRivalBuildings() const
{
    int32 Count = 0;
    if (!GetWorld())
    {
        return Count;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (IsValid(Building) &&
            !Building->IsFriendly() &&
            !Building->IsPlacementPreview())
        {
            ++Count;
        }
    }

    return Count;
}

int32 UFrontlineRivalEconomySubsystem::GetFacilityLimit(
    const EFrontlineBuildingType Type) const
{
    switch (Type)
    {
    case EFrontlineBuildingType::CommandHub: return 1;
    case EFrontlineBuildingType::Workshop: return 3;
    case EFrontlineBuildingType::Generator: return 6;
    case EFrontlineBuildingType::Extractor: return 5;
    case EFrontlineBuildingType::RelayBeacon: return 3;
    case EFrontlineBuildingType::Bastion: return 6;
    case EFrontlineBuildingType::ResearchLab: return 2;
    case EFrontlineBuildingType::Hangar: return 2;
    case EFrontlineBuildingType::Warehouse: return 4;
    case EFrontlineBuildingType::TradeExchange: return 2;
    default: return 0;
    }
}

EFrontlineBuildingType UFrontlineRivalEconomySubsystem::ChooseNextFacility() const
{
    const int32 Count = CountRivalBuildings();
    if (Count >= 24)
    {
        return EFrontlineBuildingType::CommandHub;
    }

    const int32 Generators = CountRivalBuildings(EFrontlineBuildingType::Generator);
    const int32 Extractors = CountRivalBuildings(EFrontlineBuildingType::Extractor);
    const int32 Workshops = CountRivalBuildings(EFrontlineBuildingType::Workshop);
    const int32 Warehouses = CountRivalBuildings(EFrontlineBuildingType::Warehouse);
    const int32 ResearchLabs = CountRivalBuildings(EFrontlineBuildingType::ResearchLab);
    const int32 Hangars = CountRivalBuildings(EFrontlineBuildingType::Hangar);
    const int32 Exchanges = CountRivalBuildings(EFrontlineBuildingType::TradeExchange);
    const int32 Bastions = CountRivalBuildings(EFrontlineBuildingType::Bastion);

    if (Generators < 1) return EFrontlineBuildingType::Generator;
    if (Extractors < 1) return EFrontlineBuildingType::Extractor;
    if (Warehouses < 1) return EFrontlineBuildingType::Warehouse;
    if (Workshops < 1) return EFrontlineBuildingType::Workshop;
    if (ResearchLabs < 1 && Workshops > 0) return EFrontlineBuildingType::ResearchLab;
    if (Extractors < 2) return EFrontlineBuildingType::Extractor;
    if (Generators < 2) return EFrontlineBuildingType::Generator;
    if (Hangars < 1 && ResearchLabs > 0) return EFrontlineBuildingType::Hangar;
    if (Exchanges < 1) return EFrontlineBuildingType::TradeExchange;
    if (Bastions < 2) return EFrontlineBuildingType::Bastion;
    if (Warehouses < 2) return EFrontlineBuildingType::Warehouse;
    if (Workshops < 2) return EFrontlineBuildingType::Workshop;
    return EFrontlineBuildingType::CommandHub;
}

int64 UFrontlineRivalEconomySubsystem::GetCreditsCost(
    const FFrontlineBuildingPlan& Plan) const
{
    const double Cost = 90.0 +
        static_cast<double>(Plan.AlloyCost) * 0.42 +
        static_cast<double>(Plan.EnergyCost) * 0.28;
    return FMath::Max<int64>(100, FMath::CeilToInt(static_cast<float>(Cost)));
}


int64 UFrontlineRivalEconomySubsystem::GetAvailableAlloyStorage() const
{
    const int64 Capacity = FMath::Min<int64>(
        5000 + static_cast<int64>(CountRivalBuildings(EFrontlineBuildingType::Warehouse)) * 1600,
        12000);
    return FMath::Max<int64>(0, Capacity - Alloy);
}

int64 UFrontlineRivalEconomySubsystem::AddRivalAlloy(const int64 RequestedAmount)
{
    if (RequestedAmount <= 0)
    {
        return 0;
    }

    const int64 Accepted = FMath::Min(RequestedAmount, GetAvailableAlloyStorage());
    Alloy += Accepted;
    return Accepted;
}

AFrontlineBuilding* UFrontlineRivalEconomySubsystem::FindRivalWorkshop() const
{
    if (!GetWorld())
    {
        return nullptr;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        AFrontlineBuilding* Building = *It;
        if (IsValid(Building) &&
            !Building->IsFriendly() &&
            Building->GetBuildingType() == EFrontlineBuildingType::Workshop &&
            Building->IsOperational() &&
            Building->IsConstructionComplete())
        {
            return Building;
        }
    }

    return nullptr;
}

AFrontlineBuilding* UFrontlineRivalEconomySubsystem::FindRivalHangar() const
{
    if (!GetWorld())
    {
        return nullptr;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        AFrontlineBuilding* Building = *It;
        if (IsValid(Building) && !Building->IsFriendly() &&
            Building->GetBuildingType() == EFrontlineBuildingType::Hangar &&
            Building->IsOperational() && Building->IsConstructionComplete() &&
            Building->FindAvailableAircraftParkingSlot() != INDEX_NONE)
        {
            return Building;
        }
    }
    return nullptr;
}

AFrontlineResourceDeposit* UFrontlineRivalEconomySubsystem::FindNearestRivalDeposit(
    const FVector& Origin) const
{
    AFrontlineResourceDeposit* BestDeposit = nullptr;
    float BestDistanceSquared = TNumericLimits<float>::Max();

    if (!GetWorld())
    {
        return nullptr;
    }

    for (TActorIterator<AFrontlineResourceDeposit> It(GetWorld()); It; ++It)
    {
        AFrontlineResourceDeposit* Deposit = *It;
        if (!IsValid(Deposit) || Deposit->IsDepleted())
        {
            continue;
        }

        const float DistanceSquared = FVector::DistSquared2D(Origin, Deposit->GetActorLocation());
        if (DistanceSquared < BestDistanceSquared)
        {
            BestDistanceSquared = DistanceSquared;
            BestDeposit = Deposit;
        }
    }

    return BestDeposit;
}

int32 UFrontlineRivalEconomySubsystem::GetRivalSurveyorCount() const
{
    int32 Count = 0;
    if (!GetWorld())
    {
        return Count;
    }

    for (TActorIterator<AFrontlineSurveyorUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineSurveyorUnit* Surveyor = *It;
        if (IsValid(Surveyor) && !Surveyor->IsFriendly() && Surveyor->IsOperational())
        {
            ++Count;
        }
    }

    return Count;
}


int32 UFrontlineRivalEconomySubsystem::GetRivalUnitSupplyCost(const EFrontlineUnitRole Role) const
{
    switch (Role)
    {
    case EFrontlineUnitRole::Surveyor:
    case EFrontlineUnitRole::Engineer:
        return 1;
    case EFrontlineUnitRole::Sentinel:
    case EFrontlineUnitRole::Aegis:
    case EFrontlineUnitRole::Skyguard:
        return 2;
    case EFrontlineUnitRole::Bulwark:
    case EFrontlineUnitRole::Vanguard:
        return 3;
    case EFrontlineUnitRole::Wraith:
        return 4;
    default:
        return 1;
    }
}

int32 UFrontlineRivalEconomySubsystem::GetRivalArmySupplyUsed() const
{
    int32 Used = 0;
    if (!GetWorld())
    {
        return Used;
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && !Unit->IsFriendly() && Unit->IsOperational())
        {
            Used += GetRivalUnitSupplyCost(Unit->GetUnitRole());
        }
    }
    for (const FRivalCombatProductionItem& Item : RivalCombatQueue)
    {
        Used += GetRivalUnitSupplyCost(Item.UnitRole);
    }
    return Used;
}

int32 UFrontlineRivalEconomySubsystem::GetRivalArmySupplyCapacity() const
{
    if (!GetWorld())
    {
        return 0;
    }

    bool bHasOperationalCommandHub = false;
    int32 Capacity = 0;
    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || Building->IsFriendly() ||
            Building->IsPlacementPreview() || !Building->IsOperational() ||
            !Building->IsConstructionComplete())
        {
            continue;
        }

        switch (Building->GetBuildingType())
        {
        case EFrontlineBuildingType::CommandHub:
            if (!bHasOperationalCommandHub)
            {
                bHasOperationalCommandHub = true;
                Capacity += 12;
            }
            break;
        case EFrontlineBuildingType::Workshop:
            Capacity += 8;
            break;
        case EFrontlineBuildingType::Hangar:
            Capacity += 6;
            break;
        case EFrontlineBuildingType::Warehouse:
            Capacity += 4;
            break;
        default:
            break;
        }
    }

    return bHasOperationalCommandHub ? FMath::Min(Capacity, 40) : 0;
}

int32 UFrontlineRivalEconomySubsystem::GetQueuedRivalRoleCount(const EFrontlineUnitRole Role) const
{
    int32 Count = 0;
    for (const FRivalCombatProductionItem& Item : RivalCombatQueue)
    {
        if (Item.UnitRole == Role)
        {
            ++Count;
        }
    }
    return Count;
}

int32 UFrontlineRivalEconomySubsystem::GetRivalUnitRoleCount(const EFrontlineUnitRole Role) const
{
    int32 Count = 0;
    if (!GetWorld())
    {
        return Count;
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && !Unit->IsFriendly() && Unit->GetUnitRole() == Role)
        {
            ++Count;
        }
    }
    return Count;
}

int32 UFrontlineRivalEconomySubsystem::GetRivalWraithCount() const
{
    int32 Count = 0;
    if (!GetWorld())
    {
        return Count;
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && !Unit->IsFriendly() && Unit->IsOperational() &&
            Unit->GetUnitRole() == EFrontlineUnitRole::Wraith)
        {
            ++Count;
        }
    }
    return Count;
}

void UFrontlineRivalEconomySubsystem::TryProduceRivalWraith()
{
    constexpr int32 MaximumRivalWraiths = 2;
    constexpr int64 CreditsCost = 220;
    constexpr int64 AlloyCost = 420;
    constexpr int64 EnergyCost = 260;

    if (!GetWorld() || bPowerShortage || GetRivalWraithCount() >= MaximumRivalWraiths ||
        GetRivalArmySupplyUsed() + GetRivalUnitSupplyCost(EFrontlineUnitRole::Wraith) > GetRivalArmySupplyCapacity() ||
        Credits < CreditsCost || Alloy < AlloyCost || Energy < EnergyCost)
    {
        return;
    }

    bool bHasOperationalResearchLab = false;
    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (IsValid(Building) && !Building->IsFriendly() &&
            Building->GetBuildingType() == EFrontlineBuildingType::ResearchLab &&
            Building->IsOperational() && Building->IsConstructionComplete())
        {
            bHasOperationalResearchLab = true;
            break;
        }
    }
    if (!bHasOperationalResearchLab)
    {
        return;
    }

    AFrontlineBuilding* Hangar = FindRivalHangar();
    if (!IsValid(Hangar))
    {
        return;
    }

    const int32 ParkingSlot = Hangar->FindAvailableAircraftParkingSlot();
    if (ParkingSlot == INDEX_NONE)
    {
        return;
    }

    AFrontlineUnit* Wraith = GetWorld()->SpawnActor<AFrontlineUnit>(
        AFrontlineUnit::StaticClass(),
        Hangar->GetAircraftParkingLocation(ParkingSlot),
        FRotator::ZeroRotator);
    if (!IsValid(Wraith))
    {
        return;
    }

    Wraith->SetFriendly(false);
    Wraith->SetUnitRole(EFrontlineUnitRole::Wraith);
    Wraith->AssignHomeAirbase(Hangar, ParkingSlot);
    if (!Wraith->HasHomeAirbaseAssignment())
    {
        Wraith->Destroy();
        return;
    }

    Credits -= CreditsCost;
    Alloy -= AlloyCost;
    Energy -= EnergyCost;
}


TArray<FFrontlineRivalProductionQueueSaveData> UFrontlineRivalEconomySubsystem::ExportCombatQueueState() const
{
    TArray<FFrontlineRivalProductionQueueSaveData> SavedItems;
    for (const FRivalCombatProductionItem& Item : RivalCombatQueue)
    {
        FFrontlineRivalProductionQueueSaveData& Record = SavedItems.AddDefaulted_GetRef();
        if (const AFrontlineBuilding* Workshop = Item.Workshop.Get())
        {
            Record.WorkshopLocation = Workshop->GetActorLocation();
        }
        Record.UnitRole = static_cast<uint8>(Item.UnitRole);
        Record.CreditsCost = Item.CreditsCost;
        Record.AlloyCost = Item.AlloyCost;
        Record.EnergyCost = Item.EnergyCost;
        Record.DurationSeconds = Item.DurationSeconds;
        Record.ProgressSeconds = Item.ProgressSeconds;
    }
    return SavedItems;
}

void UFrontlineRivalEconomySubsystem::RestoreCombatQueueState(
    const TArray<FFrontlineRivalProductionQueueSaveData>& SavedItems)
{
    RivalCombatQueue.Reset();
    if (!GetWorld())
    {
        return;
    }

    for (const FFrontlineRivalProductionQueueSaveData& Record : SavedItems)
    {
        if (RivalCombatQueue.Num() >= MaximumRivalCombatQueueItems)
        {
            break;
        }

        const EFrontlineUnitRole Role = static_cast<EFrontlineUnitRole>(
            FMath::Min<uint8>(Record.UnitRole, static_cast<uint8>(EFrontlineUnitRole::Wraith)));
        if (Role != EFrontlineUnitRole::Sentinel &&
            Role != EFrontlineUnitRole::Bulwark &&
            Role != EFrontlineUnitRole::Aegis &&
            Role != EFrontlineUnitRole::Vanguard)
        {
            continue;
        }

        AFrontlineBuilding* MatchingWorkshop = nullptr;
        float BestDistanceSquared = FMath::Square(50.0f);
        for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
        {
            AFrontlineBuilding* Candidate = *It;
            if (!IsValid(Candidate) || Candidate->IsFriendly() ||
                Candidate->GetBuildingType() != EFrontlineBuildingType::Workshop ||
                !Candidate->IsOperational() || !Candidate->IsConstructionComplete())
            {
                continue;
            }

            const float DistanceSquared = FVector::DistSquared(
                Candidate->GetActorLocation(), Record.WorkshopLocation);
            if (DistanceSquared <= BestDistanceSquared)
            {
                BestDistanceSquared = DistanceSquared;
                MatchingWorkshop = Candidate;
            }
        }
        if (!IsValid(MatchingWorkshop))
        {
            MatchingWorkshop = FindRivalWorkshop();
        }
        if (!IsValid(MatchingWorkshop))
        {
            continue;
        }

        FRivalCombatProductionItem& Item = RivalCombatQueue.AddDefaulted_GetRef();
        Item.Workshop = MatchingWorkshop;
        Item.UnitRole = Role;
        Item.CreditsCost = FMath::Max<int64>(0, Record.CreditsCost);
        Item.AlloyCost = FMath::Max<int64>(0, Record.AlloyCost);
        Item.EnergyCost = FMath::Max<int64>(0, Record.EnergyCost);
        Item.DurationSeconds = FMath::Max(0.5f, Record.DurationSeconds);
        Item.ProgressSeconds = FMath::Clamp(
            Record.ProgressSeconds, 0.0f, Item.DurationSeconds);
    }
}

bool UFrontlineRivalEconomySubsystem::SpawnRivalCombatUnit(
    const FRivalCombatProductionItem& Item,
    AFrontlineBuilding* Workshop) const
{
    if (!IsValid(Workshop) || !GetWorld())
    {
        return false;
    }

    int32 ActiveUnitCount = 0;
    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Existing = *It;
        if (IsValid(Existing) && !Existing->IsFriendly())
        {
            ++ActiveUnitCount;
        }
    }

    const int32 SideIndex = (ActiveUnitCount % 3) - 1;
    const int32 RowIndex = ActiveUnitCount / 3;
    FVector SpawnLocation =
        Workshop->GetActorLocation() +
        Workshop->GetActorForwardVector() * (680.0f + static_cast<float>(RowIndex) * 380.0f) +
        Workshop->GetActorRightVector() * (static_cast<float>(SideIndex) * 420.0f);
    SpawnLocation.Z = FrontlineRivalEconomy::GroundHeight;

    FActorSpawnParameters SpawnParameters;
    SpawnParameters.SpawnCollisionHandlingOverride =
        ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    AFrontlineUnit* Unit = GetWorld()->SpawnActor<AFrontlineUnit>(
        AFrontlineUnit::StaticClass(), SpawnLocation, FRotator::ZeroRotator, SpawnParameters);
    if (!IsValid(Unit))
    {
        return false;
    }

    Unit->SetFriendly(false);
    Unit->SetUnitRole(Item.UnitRole);
    return true;
}

void UFrontlineRivalEconomySubsystem::TickRivalCombatQueue(const float DeltaTime)
{
    if (DeltaTime <= 0.0f || RivalCombatQueue.IsEmpty() || bPowerShortage ||
        GetRivalArmySupplyUsed() > GetRivalArmySupplyCapacity())
    {
        return;
    }

    FRivalCombatProductionItem& Item = RivalCombatQueue[0];
    AFrontlineBuilding* Workshop = Item.Workshop.Get();
    if (!IsValid(Workshop) || Workshop->IsFriendly() ||
        !Workshop->IsOperational() || !Workshop->IsConstructionComplete())
    {
        Workshop = FindRivalWorkshop();
        Item.Workshop = Workshop;
    }
    if (!IsValid(Workshop))
    {
        return;
    }

    Item.ProgressSeconds = FMath::Min(
        Item.DurationSeconds, Item.ProgressSeconds + DeltaTime);
    if (Item.ProgressSeconds < Item.DurationSeconds)
    {
        return;
    }

    if (SpawnRivalCombatUnit(Item, Workshop))
    {
        RivalCombatQueue.RemoveAt(0, 1, EAllowShrinking::No);
    }
}

void UFrontlineRivalEconomySubsystem::TryProduceRivalCombatUnit()
{
    if (!GetWorld() || bPowerShortage ||
        RivalCombatQueue.Num() >= MaximumRivalCombatQueueItems)
    {
        return;
    }

    AFrontlineBuilding* Workshop = FindRivalWorkshop();
    if (!IsValid(Workshop))
    {
        return;
    }

    bool bHasOperationalResearchLab = false;
    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (IsValid(Building) && !Building->IsFriendly() &&
            Building->GetBuildingType() == EFrontlineBuildingType::ResearchLab &&
            Building->IsOperational() && Building->IsConstructionComplete())
        {
            bHasOperationalResearchLab = true;
            break;
        }
    }
    if (!bHasOperationalResearchLab)
    {
        return;
    }

    const UFrontlineFogSubsystem* Fog = GetWorld()->GetSubsystem<UFrontlineFogSubsystem>();
    int32 VisiblePlayerGroundCombatCount = 0;
    bool bVisiblePlayerBuilding = false;
    if (Fog)
    {
        for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
        {
            const AFrontlineUnit* Contact = *It;
            if (!IsValid(Contact) || !Contact->IsFriendly() || !Contact->IsOperational() ||
                Contact->GetMovementDomain() != EFrontlineMovementDomain::Ground ||
                Contact->GetUnitRole() == EFrontlineUnitRole::Surveyor ||
                Contact->GetUnitRole() == EFrontlineUnitRole::Engineer ||
                !Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation()))
            {
                continue;
            }
            ++VisiblePlayerGroundCombatCount;
        }

        for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
        {
            const AFrontlineBuilding* Contact = *It;
            if (IsValid(Contact) && Contact->IsFriendly() && Contact->IsOperational() &&
                Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation()))
            {
                bVisiblePlayerBuilding = true;
                break;
            }
        }
    }

    const int32 SentinelCount =
        GetRivalUnitRoleCount(EFrontlineUnitRole::Sentinel) + GetQueuedRivalRoleCount(EFrontlineUnitRole::Sentinel);
    const int32 BulwarkCount =
        GetRivalUnitRoleCount(EFrontlineUnitRole::Bulwark) + GetQueuedRivalRoleCount(EFrontlineUnitRole::Bulwark);
    const int32 AegisCount =
        GetRivalUnitRoleCount(EFrontlineUnitRole::Aegis) + GetQueuedRivalRoleCount(EFrontlineUnitRole::Aegis);
    const int32 VanguardCount =
        GetRivalUnitRoleCount(EFrontlineUnitRole::Vanguard) + GetQueuedRivalRoleCount(EFrontlineUnitRole::Vanguard);
    const int32 CombatCount = SentinelCount + BulwarkCount + AegisCount + VanguardCount;

    EFrontlineUnitRole DesiredRole = EFrontlineUnitRole::Sentinel;
    if (bVisiblePlayerBuilding && CombatCount >= 2 && BulwarkCount < 2)
    {
        DesiredRole = EFrontlineUnitRole::Bulwark;
    }
    else if (VisiblePlayerGroundCombatCount >= 3 && VanguardCount < 2)
    {
        DesiredRole = EFrontlineUnitRole::Vanguard;
    }
    else if (CombatCount >= 3 && AegisCount < 1)
    {
        DesiredRole = EFrontlineUnitRole::Aegis;
    }
    else if (SentinelCount < 3)
    {
        DesiredRole = EFrontlineUnitRole::Sentinel;
    }
    else if (BulwarkCount < 2)
    {
        DesiredRole = EFrontlineUnitRole::Bulwark;
    }
    else if (VanguardCount < 2)
    {
        DesiredRole = EFrontlineUnitRole::Vanguard;
    }
    else if (AegisCount < 2)
    {
        DesiredRole = EFrontlineUnitRole::Aegis;
    }
    else
    {
        // The planned role mix is complete. Do not silently flood the queue
        // with additional Sentinel units once every role target is satisfied.
        return;
    }

    struct FRivalUnitRecipe
    {
        int64 Credits;
        int64 Alloy;
        int64 Energy;
        float DurationSeconds;
    };

    FRivalUnitRecipe Recipe{};
    switch (DesiredRole)
    {
    case EFrontlineUnitRole::Bulwark:
        Recipe = { 210, 300, 165, 13.0f };
        break;
    case EFrontlineUnitRole::Aegis:
        Recipe = { 175, 225, 145, 11.0f };
        break;
    case EFrontlineUnitRole::Vanguard:
        Recipe = { 235, 325, 155, 16.0f };
        break;
    case EFrontlineUnitRole::Sentinel:
    default:
        DesiredRole = EFrontlineUnitRole::Sentinel;
        Recipe = { 145, 190, 100, 9.0f };
        break;
    }

    const int32 RequiredSupply = GetRivalUnitSupplyCost(DesiredRole);
    if (GetRivalArmySupplyCapacity() <= 0 ||
        GetRivalArmySupplyUsed() + RequiredSupply > GetRivalArmySupplyCapacity() ||
        Credits < Recipe.Credits || Alloy < Recipe.Alloy || Energy < Recipe.Energy)
    {
        return;
    }

    FRivalCombatProductionItem& Item = RivalCombatQueue.AddDefaulted_GetRef();
    Item.Workshop = Workshop;
    Item.UnitRole = DesiredRole;
    Item.CreditsCost = Recipe.Credits;
    Item.AlloyCost = Recipe.Alloy;
    Item.EnergyCost = Recipe.Energy;
    Item.DurationSeconds = Recipe.DurationSeconds;
    Item.ProgressSeconds = 0.0f;

    // The full recipe is reserved at enqueue time. Loading this queue must not
    // charge the same item again because the saved rival ledger is post-reserve.
    Credits -= Recipe.Credits;
    Alloy -= Recipe.Alloy;
    Energy -= Recipe.Energy;
}

int32 UFrontlineRivalEconomySubsystem::GetRivalSkyguardCount() const
{
    int32 Count = 0;
    if (!GetWorld())
    {
        return Count;
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && !Unit->IsFriendly() && Unit->IsOperational() &&
            Unit->GetUnitRole() == EFrontlineUnitRole::Skyguard)
        {
            ++Count;
        }
    }
    return Count;
}

void UFrontlineRivalEconomySubsystem::TryProduceRivalSkyguard()
{
    constexpr int32 MaximumRivalSkyguards = 2;
    constexpr int64 CreditsCost = 150;
    constexpr int64 AlloyCost = 285;
    constexpr int64 EnergyCost = 175;

    if (!GetWorld() || bPowerShortage || GetRivalSkyguardCount() >= MaximumRivalSkyguards ||
        GetRivalArmySupplyUsed() + GetRivalUnitSupplyCost(EFrontlineUnitRole::Skyguard) > GetRivalArmySupplyCapacity() ||
        Credits < CreditsCost || Alloy < AlloyCost || Energy < EnergyCost)
    {
        return;
    }

    const UFrontlineFogSubsystem* Fog = GetWorld()->GetSubsystem<UFrontlineFogSubsystem>();
    bool bVisibleAirThreat = false;
    if (Fog)
    {
        for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
        {
            const AFrontlineUnit* Contact = *It;
            if (IsValid(Contact) && Contact->IsFriendly() && Contact->IsOperational() &&
                Contact->GetMovementDomain() == EFrontlineMovementDomain::Air &&
                Fog->IsWorldLocationVisibleToRival(Contact->GetActorLocation()))
            {
                bVisibleAirThreat = true;
                break;
            }
        }
    }
    if (!bVisibleAirThreat)
    {
        return;
    }

    bool bHasOperationalResearchLab = false;
    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (IsValid(Building) && !Building->IsFriendly() &&
            Building->GetBuildingType() == EFrontlineBuildingType::ResearchLab &&
            Building->IsOperational() && Building->IsConstructionComplete())
        {
            bHasOperationalResearchLab = true;
            break;
        }
    }
    if (!bHasOperationalResearchLab)
    {
        return;
    }

    AFrontlineBuilding* Workshop = FindRivalWorkshop();
    if (!IsValid(Workshop))
    {
        return;
    }

    FVector SpawnLocation = Workshop->GetActorLocation() +
        Workshop->GetActorForwardVector() * 680.0f +
        Workshop->GetActorRightVector() * (static_cast<float>(GetRivalSkyguardCount()) * 420.0f);
    SpawnLocation.Z = FrontlineRivalEconomy::GroundHeight;

    AFrontlineUnit* Skyguard = GetWorld()->SpawnActor<AFrontlineUnit>(
        AFrontlineUnit::StaticClass(), SpawnLocation, FRotator::ZeroRotator);
    if (!IsValid(Skyguard))
    {
        return;
    }

    Skyguard->SetFriendly(false);
    Skyguard->SetUnitRole(EFrontlineUnitRole::Skyguard);
    Credits -= CreditsCost;
    Alloy -= AlloyCost;
    Energy -= EnergyCost;
}

void UFrontlineRivalEconomySubsystem::TryProduceRivalSurveyor()
{
    // Existing rival logistics actors can work as soon as the Command Hub is
    // operational; only creating an additional Surveyor requires a Workshop.
    AFrontlineBuilding* CommandHub = FindRivalCommandHub();
    if (!IsValid(CommandHub) || GetAvailableAlloyStorage() <= 0)
    {
        return;
    }

    AFrontlineResourceDeposit* Deposit = FindNearestRivalDeposit(CommandHub->GetActorLocation());
    if (!IsValid(Deposit))
    {
        return;
    }

    // Reassign existing idle logistics units after a load or depleted deposit.
    for (TActorIterator<AFrontlineSurveyorUnit> It(GetWorld()); It; ++It)
    {
        AFrontlineSurveyorUnit* Existing = *It;
        if (IsValid(Existing) &&
            !Existing->IsFriendly() &&
            Existing->IsOperational() &&
            Existing->GetCargoAlloy() <= 0 &&
            Existing->GetLogisticsState() == EFrontlineLogisticsState::Idle)
        {
            Existing->BeginSupplyRun(Deposit);
        }
    }

    if (GetRivalSurveyorCount() >= MaximumSurveyorCount)
    {
        return;
    }

    AFrontlineBuilding* Workshop = FindRivalWorkshop();
    if (!IsValid(Workshop) ||
        GetRivalArmySupplyUsed() + GetRivalUnitSupplyCost(EFrontlineUnitRole::Surveyor) > GetRivalArmySupplyCapacity())
    {
        return;
    }

    constexpr int64 CreditsCost = 85;
    constexpr int64 AlloyCost = 95;
    constexpr int64 EnergyCost = 30;
    if (Credits < CreditsCost || Alloy < AlloyCost || Energy < EnergyCost)
    {
        return;
    }

    FVector SpawnLocation = Workshop->GetActorLocation() +
        Workshop->GetActorForwardVector() * 680.0f;
    SpawnLocation.Z = FrontlineRivalEconomy::GroundHeight;

    AFrontlineSurveyorUnit* Surveyor = GetWorld()->SpawnActor<AFrontlineSurveyorUnit>(
        AFrontlineSurveyorUnit::StaticClass(),
        SpawnLocation,
        FRotator::ZeroRotator);

    if (!IsValid(Surveyor))
    {
        return;
    }

    Surveyor->SetFriendly(false);
    Surveyor->SetUnitRole(EFrontlineUnitRole::Surveyor);
    if (!Surveyor->BeginSupplyRun(Deposit))
    {
        Surveyor->Destroy();
        return;
    }

    Credits -= CreditsCost;
    Alloy -= AlloyCost;
    Energy -= EnergyCost;
}

void UFrontlineRivalEconomySubsystem::SimulateOneSecond()
{
    CachedBuildingCount = CountRivalBuildings();

    AFrontlineBuilding* CommandHub = FindRivalCommandHub();
    if (!IsValid(CommandHub))
    {
        bPowerShortage = false;
        return;
    }

    int32 GeneratorCount = 0;
    int32 ExtractorCount = 0;
    int32 TradeExchangeCount = 0;
    int32 WarehouseCount = 0;
    int32 ResearchLabCount = 0;
    float BuildingEnergyDemand = 0.12f;

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) ||
            Building->IsFriendly() ||
            Building->IsPlacementPreview() ||
            !Building->IsOperational() ||
            !Building->IsConstructionComplete())
        {
            continue;
        }

        switch (Building->GetBuildingType())
        {
        case EFrontlineBuildingType::CommandHub:
            BuildingEnergyDemand += 0.12f;
            break;
        case EFrontlineBuildingType::Generator:
            ++GeneratorCount;
            BuildingEnergyDemand += 0.12f;
            break;
        case EFrontlineBuildingType::Extractor:
            ++ExtractorCount;
            BuildingEnergyDemand += 0.42f;
            break;
        case EFrontlineBuildingType::Workshop:
            BuildingEnergyDemand += 0.70f;
            break;
        case EFrontlineBuildingType::RelayBeacon:
            BuildingEnergyDemand += 0.18f;
            break;
        case EFrontlineBuildingType::Bastion:
            BuildingEnergyDemand += 0.65f;
            break;
        case EFrontlineBuildingType::ResearchLab:
            ++ResearchLabCount;
            BuildingEnergyDemand += 0.72f;
            break;
        case EFrontlineBuildingType::Hangar:
            BuildingEnergyDemand += 0.95f;
            break;
        case EFrontlineBuildingType::Warehouse:
            ++WarehouseCount;
            BuildingEnergyDemand += 0.28f;
            break;
        case EFrontlineBuildingType::TradeExchange:
            ++TradeExchangeCount;
            BuildingEnergyDemand += 0.24f;
            break;
        default:
            break;
        }
    }

    int32 RivalUnitCount = 0;
    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (IsValid(Unit) && !Unit->IsFriendly() && Unit->IsOperational())
        {
            ++RivalUnitCount;
        }
    }
    const float UnitEnergyDemand = static_cast<float>(RivalUnitCount) * 0.14f;

    const float EnergyOutput = (
        FrontlineRivalEconomy::PassiveEnergyPerSecond +
        static_cast<float>(GeneratorCount) * FrontlineRivalEconomy::GeneratorEnergyPerSecond) * IncomeMultiplier;
    const float EnergyDemand =
        (BuildingEnergyDemand + UnitEnergyDemand) *
        FMath::Clamp(
            1.0f - 0.08f * static_cast<float>(PowerManagementResearchLevel),
            0.70f,
            1.0f);

    // Stored energy buffers a temporary deficit. The fractional balance is
    // retained so 0.4 energy/s drains correctly instead of rounding to zero.
    FractionalEnergyBalance += EnergyOutput - EnergyDemand;
    const int32 WholeEnergyDelta = FMath::TruncToInt(FractionalEnergyBalance);
    FractionalEnergyBalance -= static_cast<float>(WholeEnergyDelta);

    if (WholeEnergyDelta >= 0)
    {
        Energy = FMath::Min<int64>(
            MaximumResourceStorage,
            Energy + static_cast<int64>(WholeEnergyDelta));
    }
    else
    {
        Energy = FMath::Max<int64>(
            0,
            Energy + static_cast<int64>(WholeEnergyDelta));
    }

    bPowerShortage = Energy <= 0 && EnergyOutput + KINDA_SMALL_NUMBER < EnergyDemand;
    const float PowerRatio = bPowerShortage
        ? FMath::Clamp(EnergyOutput / FMath::Max(EnergyDemand, KINDA_SMALL_NUMBER), 0.40f, 0.85f)
        : 1.0f;

    const float ExtractorOutput =
        (FrontlineRivalEconomy::PassiveAlloyPerSecond +
        static_cast<float>(ExtractorCount) * FrontlineRivalEconomy::ExtractorAlloyPerSecond) *
        IncomeMultiplier *
        (1.0f + 0.12f * static_cast<float>(AlloyRefinementResearchLevel));

    const float CreditOutput =
        (FrontlineRivalEconomy::PassiveCreditsPerSecond +
        static_cast<float>(TradeExchangeCount) * FrontlineRivalEconomy::TradeCreditsPerSecond) * IncomeMultiplier;

    const int64 AlloyCapacity =
        FMath::Min<int64>(5000 + static_cast<int64>(WarehouseCount) * 1600, 12000);
    const int64 EnergyCapacity =
        FMath::Min<int64>(5000 + static_cast<int64>(WarehouseCount) * 1600, 12000);
    // Capacity loss never destroys stored resources. Over-cap stock remains spendable,
    // while no additional income is accepted until storage falls below the new cap.

    // Keep fractional credits and Alloy until a whole unit has accumulated.
    FractionalCreditsIncome += CreditOutput;
    const int32 WholeCredits = FMath::Max(0, FMath::TruncToInt(FractionalCreditsIncome));
    FractionalCreditsIncome -= static_cast<float>(WholeCredits);
    Credits = FMath::Min<int64>(MaximumCredits, Credits + WholeCredits);

    FractionalAlloyIncome += ExtractorOutput * PowerRatio;
    const int32 WholeAlloy = FMath::Max(0, FMath::TruncToInt(FractionalAlloyIncome));
    FractionalAlloyIncome -= static_cast<float>(WholeAlloy);
    Alloy += FMath::Min<int64>(WholeAlloy, FMath::Max<int64>(0, AlloyCapacity - Alloy));

    TryAdvanceEconomicResearch(ResearchLabCount);
    CachedBuildingCount = CountRivalBuildings();
}

void UFrontlineRivalEconomySubsystem::TryAdvanceEconomicResearch(const int32 ResearchLabCount)
{
    if (ResearchLabCount <= 0 || !GetWorld() || Energy <= 0 || bPowerShortage)
    {
        return;
    }

    AFrontlineBuilding* ResearchLab = nullptr;
    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        AFrontlineBuilding* Candidate = *It;
        if (IsValid(Candidate) &&
            !Candidate->IsFriendly() &&
            !Candidate->IsPlacementPreview() &&
            Candidate->GetBuildingType() == EFrontlineBuildingType::ResearchLab &&
            Candidate->IsOperational() &&
            Candidate->IsConstructionComplete())
        {
            ResearchLab = Candidate;
            break;
        }
    }

    if (!IsValid(ResearchLab))
    {
        return;
    }

    // Research points are generated by live labs, but purchases pause during a
    // real power shortage. A resource shortage must not permanently block every
    // other technology behind one unaffordable upgrade.
    RivalResearchPoints = FMath::Min(
        500.0f,
        RivalResearchPoints + 0.65f * static_cast<float>(ResearchLabCount) * IncomeMultiplier);

    enum class ERivalEconomicResearch : uint8
    {
        AlloyRefinement,
        PowerManagement,
        Logistics,
        IndustrialAutomation
    };

    struct FRivalEconomicResearchCandidate
    {
        ERivalEconomicResearch Type;
        float Priority = 0.0f;
        float ResearchCost = 0.0f;
        int64 CreditCost = 0;
        int64 AlloyCost = 0;
        int64 EnergyCost = 0;
    };

    const int32 ExtractorCount = CountRivalBuildings(EFrontlineBuildingType::Extractor);
    const int32 BuildingCount = CountRivalBuildings();
    const int32 SurveyorCount = GetRivalSurveyorCount();
    const bool bHasAvailableDeposit =
        IsValid(FindNearestRivalDeposit(ResearchLab->GetActorLocation()));
    const bool bNeedsMoreSurveyors =
        SurveyorCount >= MaximumSurveyorCount &&
        bHasAvailableDeposit &&
        GetAvailableAlloyStorage() > 0;

    // Score each available next level against the rival's current bottleneck.
    // These are deterministic strategy weights, not random research rolls.
    const float PowerPriority =
        Energy <= 300 ? 110.0f : (Energy <= 700 ? 75.0f : 28.0f);
    const float AlloyPriority = ExtractorCount <= 0
        ? 18.0f
        : (Alloy <= 350 ? 100.0f : (Alloy <= 800 ? 68.0f : 32.0f));
    const float LogisticsPriority = bNeedsMoreSurveyors ? 96.0f : 16.0f;
    const float AutomationPriority =
        BuildingCount >= 10 ? 82.0f : (BuildingCount >= 6 ? 56.0f : 24.0f);

    TArray<FRivalEconomicResearchCandidate> Candidates;
    if (AlloyRefinementResearchLevel < 2)
    {
        const int32 NextLevel = AlloyRefinementResearchLevel + 1;
        Candidates.Add({
            ERivalEconomicResearch::AlloyRefinement,
            AlloyPriority,
            NextLevel == 1 ? 45.0f : 85.0f,
            NextLevel == 1 ? 220 : 380,
            NextLevel == 1 ? 120 : 220,
            NextLevel == 1 ? 40 : 75
        });
    }

    if (PowerManagementResearchLevel < 2)
    {
        const int32 NextLevel = PowerManagementResearchLevel + 1;
        Candidates.Add({
            ERivalEconomicResearch::PowerManagement,
            PowerPriority,
            NextLevel == 1 ? 50.0f : 90.0f,
            NextLevel == 1 ? 200 : 360,
            NextLevel == 1 ? 110 : 200,
            NextLevel == 1 ? 60 : 100
        });
    }

    if (LogisticsResearchLevel < 1)
    {
        Candidates.Add({
            ERivalEconomicResearch::Logistics,
            LogisticsPriority,
            65.0f,
            330,
            170,
            90
        });
    }

    if (IndustrialAutomationResearchLevel < 2)
    {
        const int32 NextLevel = IndustrialAutomationResearchLevel + 1;
        Candidates.Add({
            ERivalEconomicResearch::IndustrialAutomation,
            AutomationPriority,
            NextLevel == 1 ? 75.0f : 120.0f,
            NextLevel == 1 ? 450 : 650,
            NextLevel == 1 ? 230 : 350,
            NextLevel == 1 ? 120 : 180
        });
    }

    const FRivalEconomicResearchCandidate* BestCandidate = nullptr;
    for (const FRivalEconomicResearchCandidate& Candidate : Candidates)
    {
        // Consider only upgrades that can be paid in full right now. If the
        // highest-priority option is unaffordable, another useful upgrade may
        // still be purchased rather than stalling the entire research system.
        if (RivalResearchPoints < Candidate.ResearchCost ||
            Credits < Candidate.CreditCost ||
            Alloy < Candidate.AlloyCost ||
            Energy < Candidate.EnergyCost)
        {
            continue;
        }

        if (!BestCandidate || Candidate.Priority > BestCandidate->Priority)
        {
            BestCandidate = &Candidate;
        }
    }

    if (!BestCandidate)
    {
        return;
    }

    RivalResearchPoints -= BestCandidate->ResearchCost;
    Credits -= BestCandidate->CreditCost;
    Alloy -= BestCandidate->AlloyCost;
    Energy -= BestCandidate->EnergyCost;

    switch (BestCandidate->Type)
    {
    case ERivalEconomicResearch::AlloyRefinement:
        ++AlloyRefinementResearchLevel;
        break;
    case ERivalEconomicResearch::PowerManagement:
        ++PowerManagementResearchLevel;
        break;
    case ERivalEconomicResearch::Logistics:
        ++LogisticsResearchLevel;
        MaximumSurveyorCount = BaseMaximumSurveyorCount + LogisticsResearchLevel;
        break;
    case ERivalEconomicResearch::IndustrialAutomation:
        ++IndustrialAutomationResearchLevel;
        break;
    default:
        break;
    }
}

bool UFrontlineRivalEconomySubsystem::IsRivalPlacementValid(
    const FVector& Location,
    const FFrontlineBuildingPlan& Plan) const
{
    constexpr float MapHalfExtent = 28000.0f;
    const float NewHalfX = static_cast<float>(Plan.FootprintCells.X) * FrontlineRivalEconomy::GridCellSize * 0.5f;
    const float NewHalfY = static_cast<float>(Plan.FootprintCells.Y) * FrontlineRivalEconomy::GridCellSize * 0.5f;

    if (FMath::Abs(Location.X) + NewHalfX > MapHalfExtent ||
        FMath::Abs(Location.Y) + NewHalfY > MapHalfExtent)
    {
        return false;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Existing = *It;
        if (!IsValid(Existing) || Existing->IsPlacementPreview())
        {
            continue;
        }

        const FVector ExistingLocation = Existing->GetActorLocation();
        const float ExistingHalfX = static_cast<float>(Existing->GetFootprintCells().X) * FrontlineRivalEconomy::GridCellSize * 0.5f;
        const float ExistingHalfY = static_cast<float>(Existing->GetFootprintCells().Y) * FrontlineRivalEconomy::GridCellSize * 0.5f;
        if (FMath::Abs(Location.X - ExistingLocation.X) < NewHalfX + ExistingHalfX + 100.0f &&
            FMath::Abs(Location.Y - ExistingLocation.Y) < NewHalfY + ExistingHalfY + 100.0f)
        {
            return false;
        }
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit) || !Unit->IsOperational())
        {
            continue;
        }

        const FVector UnitLocation = Unit->GetActorLocation();
        if (FMath::Abs(Location.X - UnitLocation.X) < NewHalfX + 140.0f &&
            FMath::Abs(Location.Y - UnitLocation.Y) < NewHalfY + 140.0f)
        {
            return false;
        }
    }

    for (TActorIterator<AFrontlineResourceDeposit> It(GetWorld()); It; ++It)
    {
        const AFrontlineResourceDeposit* Deposit = *It;
        if (IsValid(Deposit))
        {
            const FVector DepositLocation = Deposit->GetActorLocation();
            if (FMath::Abs(Location.X - DepositLocation.X) < NewHalfX + 280.0f &&
                FMath::Abs(Location.Y - DepositLocation.Y) < NewHalfY + 280.0f)
            {
                return false;
            }
        }
    }

    return true;
}

bool UFrontlineRivalEconomySubsystem::TryConstructFacility(
    const EFrontlineBuildingType Type,
    const FVector& HubLocation)
{
    UFrontlineBuildSubsystem* BuildSubsystem =
        GetWorld() ? GetWorld()->GetSubsystem<UFrontlineBuildSubsystem>() : nullptr;
    if (!BuildSubsystem || Type == EFrontlineBuildingType::CommandHub ||
        CountRivalBuildings(Type) >= GetFacilityLimit(Type) ||
        CountRivalBuildings() >= 24)
    {
        return false;
    }

    FFrontlineBuildingPlan Plan;
    FText FailureReason;
    if (!BuildSubsystem->GetBuildingPlan(Type, Plan, FailureReason))
    {
        return false;
    }

    const int64 CreditsCost = GetCreditsCost(Plan);
    if (Credits < CreditsCost || Alloy < Plan.AlloyCost || Energy < Plan.EnergyCost)
    {
        return false;
    }

    const int32 CandidateCount = UE_ARRAY_COUNT(FrontlineRivalEconomy::CandidateOffsets);
    for (int32 Attempt = 0; Attempt < CandidateCount; ++Attempt)
    {
        const int32 Index = (CandidateCursor + Attempt) % CandidateCount;
        const FVector Candidate = HubLocation + FrontlineRivalEconomy::CandidateOffsets[Index];
        const float X = FMath::GridSnap(Candidate.X, FrontlineRivalEconomy::GridCellSize);
        const float Y = FMath::GridSnap(Candidate.Y, FrontlineRivalEconomy::GridCellSize);
        const FVector Location(X, Y, FrontlineRivalEconomy::GroundHeight + Plan.ModelHeight * 0.5f);

        if (!IsRivalPlacementValid(Location, Plan))
        {
            continue;
        }

        AFrontlineBuilding* Building = GetWorld()->SpawnActor<AFrontlineBuilding>(
            AFrontlineBuilding::StaticClass(),
            Location,
            FRotator::ZeroRotator);

        if (!IsValid(Building))
        {
            return false;
        }

        Building->ConfigureBuilding(
            Type,
            false,
            Plan.FootprintCells,
            Plan.AlloyCost,
            Plan.EnergyCost,
            Plan.ConstructionSeconds,
            Plan.ModelHeight);
        Building->BeginConstruction();

        Credits -= CreditsCost;
        Alloy -= Plan.AlloyCost;
        Energy -= Plan.EnergyCost;
        CandidateCursor = (Index + 1) % CandidateCount;
        BuildCooldownSeconds = FrontlineRivalEconomy::ConstructionDecisionSeconds;
        return true;
    }

    return false;
}

void UFrontlineRivalEconomySubsystem::TryExpandRivalBase()
{
    AFrontlineBuilding* CommandHub = FindRivalCommandHub();
    if (!IsValid(CommandHub) || bPowerShortage)
    {
        return;
    }

    const EFrontlineBuildingType Next = ChooseNextFacility();
    if (Next == EFrontlineBuildingType::CommandHub)
    {
        return;
    }

    if (!TryConstructFacility(Next, CommandHub->GetActorLocation()))
    {
        // Retry after a shorter interval so a temporary resource shortage
        // does not stall base growth for the full construction interval.
        BuildCooldownSeconds = 5.0f;
    }
    else
    {
        BuildCooldownSeconds = FrontlineRivalEconomy::ConstructionDecisionSeconds;
    }
}
