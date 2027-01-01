#include "FrontlineObjectiveSubsystem.h"

#include "FrontlineBuilding.h"
#include "FrontlineCareerSubsystem.h"
#include "FrontlineEconomySubsystem.h"
#include "FrontlineGeneralSubsystem.h"
#include "FrontlineRelayBeacon.h"
#include "FrontlineRivalEconomySubsystem.h"
#include "FrontlineUnit.h"

#include "Engine/GameInstance.h"
#include "EngineUtils.h"

void UFrontlineObjectiveSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    ApplyOperationRules(DefaultOperation, true);
}

TStatId UFrontlineObjectiveSubsystem::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UFrontlineObjectiveSubsystem, STATGROUP_Tickables);
}

void UFrontlineObjectiveSubsystem::ApplyOperationRules(const EFrontlineOperationId InOperation, const bool bResetEconomy)
{
    OperationId = InOperation;
    RelaysRequiredToWin = 2;
    RequiredHoldSeconds = 65.0f;
    MissionTimeLimitSeconds = 900.0f;
    MissionOpeningSeconds = 0.0f;
    bCentralRelayOperation = false;
    CentralRelayId = TEXT("Relay_02");

    int64 PlayerAlloy = 620;
    int64 PlayerEnergy = 360;

    switch (OperationId)
    {
    case EFrontlineOperationId::RelayBelt:
        RequiredHoldSeconds = 65.0f;
        MissionTimeLimitSeconds = 900.0f;
            PlayerAlloy = 620;
        PlayerEnergy = 360;
        break;

    case EFrontlineOperationId::BlackoutProtocol:
        RelaysRequiredToWin = 1;
        RequiredHoldSeconds = 80.0f;
        MissionTimeLimitSeconds = 960.0f;
        bCentralRelayOperation = true;
        CentralRelayId = TEXT("Relay_02");
        PlayerAlloy = 480;
        PlayerEnergy = 225;
        break;

    case EFrontlineOperationId::SupplyLine:
        RequiredHoldSeconds = 55.0f;
        MissionTimeLimitSeconds = 720.0f;
        PlayerAlloy = 820;
        PlayerEnergy = 500;
        break;

    case EFrontlineOperationId::FrontierHold:
        RequiredHoldSeconds = 90.0f;
        MissionTimeLimitSeconds = 1080.0f;
        PlayerAlloy = 900;
        PlayerEnergy = 620;
        break;

    case EFrontlineOperationId::FrontierSurvey:
        RequiredHoldSeconds = 180.0f;
        MissionTimeLimitSeconds = 2700.0f;
        MissionOpeningSeconds = 420.0f;
        PlayerAlloy = 450;
        PlayerEnergy = 270;
        break;

    default:
        OperationId = EFrontlineOperationId::RelayBelt;
        break;
    }

    if (bResetEconomy)
    {
        if (UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
        {
            if (UFrontlineEconomySubsystem* Economy = GameInstance->GetSubsystem<UFrontlineEconomySubsystem>())
            {
                Economy->SetStartingResources(1000, PlayerAlloy, PlayerEnergy);
            }
        }
    }
}

void UFrontlineObjectiveSubsystem::ApplyDifficultyRules()
{
    switch (DifficultyId)
    {
    case EFrontlineDifficulty::Casual:
        MissionTimeLimitSeconds *= 1.15f;
        RequiredHoldSeconds *= 0.90f;
        break;

    case EFrontlineDifficulty::Veteran:
        MissionTimeLimitSeconds *= 0.90f;
        RequiredHoldSeconds *= 1.12f;
        break;

    case EFrontlineDifficulty::Standard:
    default:
        break;
    }
}

void UFrontlineObjectiveSubsystem::ConfigureOperation(
    const EFrontlineOperationId InOperation,
    const EFrontlineDifficulty InDifficulty)
{
    DifficultyId = InDifficulty;
    ApplyOperationRules(InOperation, true);
    ApplyDifficultyRules();
    FriendlyHoldSeconds = 0.0f;
    RivalHoldSeconds = 0.0f;
    MissionElapsedSeconds = 0.0f;
    FriendlyRelayCount = 0;
    RivalRelayCount = 0;
    FinalFriendlyTimeoutScore = 0.0f;
    FinalRivalTimeoutScore = 0.0f;
    OperationResultReason.Reset();
    OperationResult = EFrontlineOperationResult::Ongoing;
}

void UFrontlineObjectiveSubsystem::RefreshRelayOwnershipCounts(
    const bool bAwardFirstTimeRewards,
    bool& OutCentralFriendly,
    bool& OutCentralRival)
{
    FriendlyRelayCount = 0;
    RivalRelayCount = 0;
    OutCentralFriendly = false;
    OutCentralRival = false;

    UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
    UFrontlineGeneralSubsystem* General =
        GameInstance ? GameInstance->GetSubsystem<UFrontlineGeneralSubsystem>() : nullptr;

    if (!GetWorld())
    {
        return;
    }

    for (TActorIterator<AFrontlineRelayBeacon> It(GetWorld()); It; ++It)
    {
        const AFrontlineRelayBeacon* Relay = *It;
        if (!IsValid(Relay) || Relay->IsContested())
        {
            continue;
        }

        if (Relay->GetRelayId() == CentralRelayId)
        {
            OutCentralFriendly = Relay->GetOwnerTeam() == EFrontlineRelayOwner::Friendly;
            OutCentralRival = Relay->GetOwnerTeam() == EFrontlineRelayOwner::Rival;
        }

        switch (Relay->GetOwnerTeam())
        {
        case EFrontlineRelayOwner::Friendly:
            ++FriendlyRelayCount;
            if (bAwardFirstTimeRewards && General)
            {
                General->AwardFirstTimeRelayReward(Relay->GetRelayId());
            }
            break;
        case EFrontlineRelayOwner::Rival:
            ++RivalRelayCount;
            break;
        default:
            break;
        }
    }
}

void UFrontlineObjectiveSubsystem::Tick(const float DeltaTime)
{
    if (DeltaTime <= 0.0f || OperationResult != EFrontlineOperationResult::Ongoing || !GetWorld())
    {
        return;
    }

    const float PreviousMissionElapsedSeconds = MissionElapsedSeconds;

    bool bCentralFriendly = false;
    bool bCentralRival = false;
    RefreshRelayOwnershipCounts(true, bCentralFriendly, bCentralRival);

    bool bFoundCommandHub = false;
    bool bFriendlyHubOperational = false;
    bool bRivalHubOperational = false;

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || Building->GetBuildingType() != EFrontlineBuildingType::CommandHub)
        {
            continue;
        }

        bFoundCommandHub = true;
        if (Building->IsFriendly())
        {
            bFriendlyHubOperational = bFriendlyHubOperational || Building->IsOperational();
        }
        else
        {
            bRivalHubOperational = bRivalHubOperational || Building->IsOperational();
        }
    }

    // An unpopulated editor/test level is not a completed match. Do not
    // manufacture a mutual-loss result before any command hub has spawned.
    if (!bFoundCommandHub)
    {
        return;
    }

    MissionElapsedSeconds += DeltaTime;

    if (!bFriendlyHubOperational && !bRivalHubOperational)
    {
        SetOperationResult(EFrontlineOperationResult::Draw, TEXT("MUTUAL COMMAND HUB LOSS"));
        return;
    }
    if (!bFriendlyHubOperational)
    {
        SetOperationResult(EFrontlineOperationResult::RivalVictory, TEXT("FRIENDLY COMMAND HUB LOST"));
        return;
    }
    if (!bRivalHubOperational)
    {
        SetOperationResult(EFrontlineOperationResult::FriendlyVictory, TEXT("RIVAL COMMAND HUB LOST"));
        return;
    }

    const float ObjectiveEligibleDelta = FMath::Max(
        0.0f,
        MissionElapsedSeconds - FMath::Max(PreviousMissionElapsedSeconds, MissionOpeningSeconds));

    if (MissionElapsedSeconds >= MissionOpeningSeconds)
    {
        if (bCentralRelayOperation)
        {
            FriendlyHoldSeconds = bCentralFriendly ? FriendlyHoldSeconds + ObjectiveEligibleDelta : 0.0f;
            RivalHoldSeconds = bCentralRival ? RivalHoldSeconds + ObjectiveEligibleDelta : 0.0f;
        }
        else
        {
            FriendlyHoldSeconds = FriendlyRelayCount >= RelaysRequiredToWin
                ? FriendlyHoldSeconds + ObjectiveEligibleDelta
                : 0.0f;
            RivalHoldSeconds = RivalRelayCount >= RelaysRequiredToWin
                ? RivalHoldSeconds + ObjectiveEligibleDelta
                : 0.0f;
        }

        if (FriendlyHoldSeconds >= RequiredHoldSeconds)
        {
            SetOperationResult(EFrontlineOperationResult::FriendlyVictory, TEXT("RELAY CONTROL SECURED"));
            return;
        }
        if (RivalHoldSeconds >= RequiredHoldSeconds)
        {
            SetOperationResult(EFrontlineOperationResult::RivalVictory, TEXT("RIVAL RELAY CONTROL"));
            return;
        }
    }

    if (MissionElapsedSeconds >= MissionTimeLimitSeconds)
    {
        ResolveTimeout();
    }
}

float UFrontlineObjectiveSubsystem::CalculateTimeoutScore(const bool bFriendlyTeam) const
{
    if (!GetWorld())
    {
        return 0.0f;
    }

    float Score = 0.0f;

    for (TActorIterator<AFrontlineRelayBeacon> It(GetWorld()); It; ++It)
    {
        const AFrontlineRelayBeacon* Relay = *It;
        if (IsValid(Relay) &&
            !Relay->IsContested() &&
            Relay->GetOwnerTeam() == (bFriendlyTeam ? EFrontlineRelayOwner::Friendly : EFrontlineRelayOwner::Rival))
        {
            Score += 120.0f;
        }
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) ||
            !Building->IsOperational() ||
            Building->IsPlacementPreview() ||
            Building->IsFriendly() != bFriendlyTeam)
        {
            continue;
        }

        const float MaximumIntegrity = FMath::Max(1.0f, Building->GetMaximumIntegrity());
        const float Integrity = FMath::Clamp(Building->GetCurrentIntegrity() / MaximumIntegrity, 0.0f, 1.0f);
        const float ConstructionWeight = FMath::Clamp(Building->GetConstructionProgress(), 0.0f, 1.0f);
        const float BaseValue = Building->GetBuildingType() == EFrontlineBuildingType::CommandHub
            ? 34.0f
            : 13.0f;
        Score += BaseValue * Integrity * ConstructionWeight;
    }

    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit) || !Unit->IsOperational() || Unit->IsFriendly() != bFriendlyTeam)
        {
            continue;
        }

        const float MaximumIntegrity = FMath::Max(1.0f, Unit->GetMaximumIntegrity());
        const float Integrity = FMath::Clamp(Unit->GetCurrentIntegrity() / MaximumIntegrity, 0.0f, 1.0f);
        Score += 7.0f + 4.0f * Integrity;
    }

    if (const UGameInstance* GameInstance = GetWorld()->GetGameInstance())
    {
        if (bFriendlyTeam)
        {
            if (const UFrontlineEconomySubsystem* Economy = GameInstance->GetSubsystem<UFrontlineEconomySubsystem>())
            {
                Score += static_cast<float>(
                    Economy->GetBalance(EFrontlineResource::Credits) +
                    Economy->GetBalance(EFrontlineResource::Alloy) +
                    Economy->GetBalance(EFrontlineResource::Energy)) * 0.01f;
            }
        }
        else if (const UFrontlineRivalEconomySubsystem* RivalEconomy = GetWorld()->GetSubsystem<UFrontlineRivalEconomySubsystem>())
        {
            Score += static_cast<float>(
                RivalEconomy->GetRivalCredits() +
                RivalEconomy->GetRivalAlloy() +
                RivalEconomy->GetRivalEnergy()) * 0.01f;
        }
    }

    return Score;
}

void UFrontlineObjectiveSubsystem::ResolveTimeout()
{
    const float FriendlyScore = CalculateTimeoutScore(true);
    const float RivalScore = CalculateTimeoutScore(false);

    if (FMath::IsNearlyEqual(FriendlyScore, RivalScore, 0.01f))
    {
        SetOperationResult(EFrontlineOperationResult::Draw, TEXT("TIME LIMIT / DRAW"));
    }
    else
    {
        SetOperationResult(
            FriendlyScore > RivalScore
                ? EFrontlineOperationResult::FriendlyVictory
                : EFrontlineOperationResult::RivalVictory,
            TEXT("TIME LIMIT / SCORE"));
    }
}

void UFrontlineObjectiveSubsystem::SetOperationResult(
    const EFrontlineOperationResult NewResult,
    const FString& Reason)
{
    if (OperationResult != EFrontlineOperationResult::Ongoing ||
        NewResult == EFrontlineOperationResult::Ongoing)
    {
        return;
    }

    OperationResult = NewResult;
    OperationResultReason = Reason;
    FinalFriendlyTimeoutScore = CalculateTimeoutScore(true);
    FinalRivalTimeoutScore = CalculateTimeoutScore(false);

    if (UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
    {
        if (UFrontlineCareerSubsystem* Career = GameInstance->GetSubsystem<UFrontlineCareerSubsystem>())
        {
            Career->RecordMatch(
                OperationId,
                NewResult,
                OperationResultReason,
                MissionElapsedSeconds,
                FinalFriendlyTimeoutScore,
                FinalRivalTimeoutScore);
        }
    }
}

void UFrontlineObjectiveSubsystem::RestoreMissionState(
    const EFrontlineOperationId InOperation,
    const float InElapsedSeconds,
    const float InFriendlyHoldSeconds,
    const float InRivalHoldSeconds,
    const EFrontlineOperationResult InResult,
    const EFrontlineDifficulty InDifficulty,
    const float InFinalFriendlyScore,
    const float InFinalRivalScore,
    const FString& InOperationResultReason)
{
    DifficultyId = InDifficulty;
    ApplyOperationRules(InOperation, false);
    ApplyDifficultyRules();
    MissionElapsedSeconds = FMath::Clamp(InElapsedSeconds, 0.0f, MissionTimeLimitSeconds);
    FriendlyHoldSeconds = FMath::Clamp(InFriendlyHoldSeconds, 0.0f, RequiredHoldSeconds);
    RivalHoldSeconds = FMath::Clamp(InRivalHoldSeconds, 0.0f, RequiredHoldSeconds);
    OperationResult = InResult;
    OperationResultReason = InOperationResultReason;

    bool bCentralFriendly = false;
    bool bCentralRival = false;
    RefreshRelayOwnershipCounts(false, bCentralFriendly, bCentralRival);

    if (OperationResult == EFrontlineOperationResult::Ongoing)
    {
        FinalFriendlyTimeoutScore = 0.0f;
        FinalRivalTimeoutScore = 0.0f;
        OperationResultReason.Reset();
    }
    else
    {
        FinalFriendlyTimeoutScore =
            FMath::IsFinite(InFinalFriendlyScore) && InFinalFriendlyScore >= 0.0f
                ? FMath::Clamp(InFinalFriendlyScore, 0.0f, 1000000000.0f)
                : CalculateTimeoutScore(true);
        FinalRivalTimeoutScore =
            FMath::IsFinite(InFinalRivalScore) && InFinalRivalScore >= 0.0f
                ? FMath::Clamp(InFinalRivalScore, 0.0f, 1000000000.0f)
                : CalculateTimeoutScore(false);

        if (OperationResultReason.IsEmpty())
        {
            OperationResultReason = TEXT("RESTORED OPERATION RESULT");
        }
    }
}

float UFrontlineObjectiveSubsystem::GetFriendlyHoldProgress() const
{
    return RequiredHoldSeconds > 0.0f
        ? FMath::Clamp(FriendlyHoldSeconds / RequiredHoldSeconds, 0.0f, 1.0f)
        : 0.0f;
}

float UFrontlineObjectiveSubsystem::GetRivalHoldProgress() const
{
    return RequiredHoldSeconds > 0.0f
        ? FMath::Clamp(RivalHoldSeconds / RequiredHoldSeconds, 0.0f, 1.0f)
        : 0.0f;
}

float UFrontlineObjectiveSubsystem::GetFriendlyTimeoutScore() const
{
    return OperationResult == EFrontlineOperationResult::Ongoing
        ? CalculateTimeoutScore(true)
        : FinalFriendlyTimeoutScore;
}

float UFrontlineObjectiveSubsystem::GetRivalTimeoutScore() const
{
    return OperationResult == EFrontlineOperationResult::Ongoing
        ? CalculateTimeoutScore(false)
        : FinalRivalTimeoutScore;
}
