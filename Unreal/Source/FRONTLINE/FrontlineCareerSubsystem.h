#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "FrontlineObjectiveSubsystem.h"
#include "FrontlineCareerSubsystem.generated.h"

USTRUCT(BlueprintType)
struct FRONTLINE_API FFrontlineCareerMatchRecord
{
    GENERATED_BODY()

    UPROPERTY()
    FString Result;

    UPROPERTY()
    FString Operation;

    UPROPERTY()
    FString Reason;

    UPROPERTY()
    int32 DurationSeconds = 0;

    UPROPERTY()
    int32 FriendlyScore = 0;

    UPROPERTY()
    int32 RivalScore = 0;

    UPROPERTY()
    FString CompletedAtUtc;
};

UCLASS()
class FRONTLINE_API UFrontlineCareerSaveGame : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY()
    int32 SchemaVersion = 1;

    UPROPERTY()
    int32 Matches = 0;

    UPROPERTY()
    int32 Wins = 0;

    UPROPERTY()
    int32 Losses = 0;

    UPROPERTY()
    int32 Draws = 0;

    UPROPERTY()
    TArray<FFrontlineCareerMatchRecord> RecentMatches;
};

UCLASS()
class FRONTLINE_API UFrontlineCareerSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;

    int32 GetMatches() const;
    int32 GetWins() const;
    int32 GetLosses() const;
    int32 GetDraws() const;
    FString GetSummaryText() const;
    const TArray<FFrontlineCareerMatchRecord>& GetRecentMatches() const;

    void RecordMatch(
        EFrontlineOperationId Operation,
        EFrontlineOperationResult Result,
        const FString& Reason,
        float DurationSeconds,
        float FriendlyScore,
        float RivalScore);

private:
    UPROPERTY(Transient)
    TObjectPtr<UFrontlineCareerSaveGame> CareerSave;

    void LoadCareer();
    void SaveCareer() const;
};
