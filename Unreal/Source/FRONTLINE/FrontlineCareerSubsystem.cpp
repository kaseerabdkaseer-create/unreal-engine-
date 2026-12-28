#include "FrontlineCareerSubsystem.h"

#include "Kismet/GameplayStatics.h"

namespace FrontlineCareer
{
    const FString SaveSlot = TEXT("FRONTLINE_Career");
    constexpr int32 UserIndex = 0;
    constexpr int32 SchemaVersion = 1;
    constexpr int32 MaximumRecentMatches = 10;
    constexpr int32 MaximumStoredCounter = 100000000;

    FString GetOperationName(const EFrontlineOperationId Operation)
    {
        switch (Operation)
        {
        case EFrontlineOperationId::BlackoutProtocol: return TEXT("BLACKOUT PROTOCOL");
        case EFrontlineOperationId::SupplyLine: return TEXT("SUPPLY LINE");
        case EFrontlineOperationId::FrontierHold: return TEXT("FRONTIER HOLD");
        case EFrontlineOperationId::FrontierSurvey: return TEXT("FRONTIER SURVEY");
        case EFrontlineOperationId::RelayBelt:
        default:
            return TEXT("RELAY BELT");
        }
    }

    FString GetResultName(const EFrontlineOperationResult Result)
    {
        switch (Result)
        {
        case EFrontlineOperationResult::FriendlyVictory: return TEXT("win");
        case EFrontlineOperationResult::RivalVictory: return TEXT("loss");
        case EFrontlineOperationResult::Draw: return TEXT("draw");
        case EFrontlineOperationResult::Ongoing:
        default:
            return TEXT("ongoing");
        }
    }
}

void UFrontlineCareerSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    LoadCareer();
}

void UFrontlineCareerSubsystem::LoadCareer()
{
    CareerSave = Cast<UFrontlineCareerSaveGame>(
        UGameplayStatics::LoadGameFromSlot(FrontlineCareer::SaveSlot, FrontlineCareer::UserIndex));

    if (!IsValid(CareerSave) || CareerSave->SchemaVersion != FrontlineCareer::SchemaVersion)
    {
        CareerSave = Cast<UFrontlineCareerSaveGame>(
            UGameplayStatics::CreateSaveGameObject(UFrontlineCareerSaveGame::StaticClass()));
    }

    if (!IsValid(CareerSave))
    {
        return;
    }

    CareerSave->Matches = FMath::Clamp(CareerSave->Matches, 0, FrontlineCareer::MaximumStoredCounter);
    CareerSave->Wins = FMath::Clamp(CareerSave->Wins, 0, FrontlineCareer::MaximumStoredCounter);
    CareerSave->Losses = FMath::Clamp(CareerSave->Losses, 0, FrontlineCareer::MaximumStoredCounter);
    CareerSave->Draws = FMath::Clamp(CareerSave->Draws, 0, FrontlineCareer::MaximumStoredCounter);

    for (int32 Index = CareerSave->RecentMatches.Num() - 1; Index >= 0; --Index)
    {
        const FString& Result = CareerSave->RecentMatches[Index].Result;
        if (Result != TEXT("win") && Result != TEXT("loss") && Result != TEXT("draw"))
        {
            CareerSave->RecentMatches.RemoveAt(Index);
        }
    }

    if (CareerSave->RecentMatches.Num() > FrontlineCareer::MaximumRecentMatches)
    {
        CareerSave->RecentMatches.SetNum(FrontlineCareer::MaximumRecentMatches);
    }
}

void UFrontlineCareerSubsystem::SaveCareer() const
{
    if (IsValid(CareerSave))
    {
        UGameplayStatics::SaveGameToSlot(
            CareerSave,
            FrontlineCareer::SaveSlot,
            FrontlineCareer::UserIndex);
    }
}

int32 UFrontlineCareerSubsystem::GetMatches() const
{
    return IsValid(CareerSave) ? CareerSave->Matches : 0;
}

int32 UFrontlineCareerSubsystem::GetWins() const
{
    return IsValid(CareerSave) ? CareerSave->Wins : 0;
}

int32 UFrontlineCareerSubsystem::GetLosses() const
{
    return IsValid(CareerSave) ? CareerSave->Losses : 0;
}

int32 UFrontlineCareerSubsystem::GetDraws() const
{
    return IsValid(CareerSave) ? CareerSave->Draws : 0;
}

FString UFrontlineCareerSubsystem::GetSummaryText() const
{
    return FString::Printf(
        TEXT("CAREER  /  %d MATCHES     W %d  /  L %d  /  D %d"),
        GetMatches(),
        GetWins(),
        GetLosses(),
        GetDraws());
}

const TArray<FFrontlineCareerMatchRecord>& UFrontlineCareerSubsystem::GetRecentMatches() const
{
    static const TArray<FFrontlineCareerMatchRecord> EmptyMatches;
    return IsValid(CareerSave) ? CareerSave->RecentMatches : EmptyMatches;
}

void UFrontlineCareerSubsystem::RecordMatch(
    const EFrontlineOperationId Operation,
    const EFrontlineOperationResult Result,
    const FString& Reason,
    const float DurationSeconds,
    const float FriendlyScore,
    const float RivalScore)
{
    if (!IsValid(CareerSave) || Result == EFrontlineOperationResult::Ongoing)
    {
        return;
    }

    switch (Result)
    {
    case EFrontlineOperationResult::FriendlyVictory:
        CareerSave->Wins = FMath::Min(CareerSave->Wins + 1, FrontlineCareer::MaximumStoredCounter);
        break;
    case EFrontlineOperationResult::RivalVictory:
        CareerSave->Losses = FMath::Min(CareerSave->Losses + 1, FrontlineCareer::MaximumStoredCounter);
        break;
    case EFrontlineOperationResult::Draw:
        CareerSave->Draws = FMath::Min(CareerSave->Draws + 1, FrontlineCareer::MaximumStoredCounter);
        break;
    case EFrontlineOperationResult::Ongoing:
    default:
        return;
    }

    CareerSave->Matches = FMath::Min(CareerSave->Matches + 1, FrontlineCareer::MaximumStoredCounter);

    FFrontlineCareerMatchRecord& Record = CareerSave->RecentMatches.InsertDefaulted_GetRef(0);
    Record.Result = FrontlineCareer::GetResultName(Result);
    Record.Operation = FrontlineCareer::GetOperationName(Operation);
    Record.Reason = Reason.Left(24);
    Record.DurationSeconds = FMath::Clamp(FMath::RoundToInt(DurationSeconds), 0, 86400);
    Record.FriendlyScore = FMath::Clamp(FMath::RoundToInt(FriendlyScore), 0, FrontlineCareer::MaximumStoredCounter);
    Record.RivalScore = FMath::Clamp(FMath::RoundToInt(RivalScore), 0, FrontlineCareer::MaximumStoredCounter);
    Record.CompletedAtUtc = FDateTime::UtcNow().ToIso8601();

    if (CareerSave->RecentMatches.Num() > FrontlineCareer::MaximumRecentMatches)
    {
        CareerSave->RecentMatches.SetNum(FrontlineCareer::MaximumRecentMatches);
    }

    SaveCareer();
}
