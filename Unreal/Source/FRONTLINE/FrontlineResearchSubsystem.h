#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "FrontlineResearchSubsystem.generated.h"

UENUM(BlueprintType)
enum class EFrontlineResearchTrack : uint8
{
    Armor UMETA(DisplayName = "Armor"),
    Optics UMETA(DisplayName = "Optics"),
    Logistics UMETA(DisplayName = "Logistics")
};

/**
 * Player technology progression.
 * Operational friendly Research Labs generate Research Points; upgrades spend
 * Research Points plus the authoritative Alloy/Energy economy.
 */
UCLASS()
class FRONTLINE_API UFrontlineResearchSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    float GetResearchPoints() const { return ResearchPoints; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    float GetResearchPointsPerSecond() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    int32 GetArmorResearchLevel() const { return ArmorResearchLevel; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    int32 GetOpticsResearchLevel() const { return OpticsResearchLevel; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    int32 GetLogisticsResearchLevel() const { return LogisticsResearchLevel; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    int32 GetResearchLevel(EFrontlineResearchTrack Track) const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    bool HasOperationalResearchLab() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    bool CanPurchaseUpgrade(EFrontlineResearchTrack Track) const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Research")
    FString GetUpgradeStatus(EFrontlineResearchTrack Track) const;

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Research")
    bool TryPurchaseUpgrade(EFrontlineResearchTrack Track, FText& OutFailureReason);

    /** Called by the economy simulation once per simulation step. */
    void AdvanceResearch(float DeltaSeconds, int32 OperationalLabCount, bool bInPowerShortage);

    void RestoreResearchState(float InResearchPoints, int32 InArmorLevel, int32 InOpticsLevel, int32 InLogisticsLevel);

    float GetFriendlyDamageTakenMultiplier() const;
    float GetFriendlyVisionMultiplier() const;
    float GetFriendlySurveyorGatherMultiplier() const;

private:
    static constexpr int32 MaximumTrackLevel = 2;
    static constexpr float MaximumResearchPoints = 500.0f;
    static constexpr float ResearchPointsPerLabSecond = 0.65f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Research", meta = (AllowPrivateAccess = "true"))
    float ResearchPoints = 0.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Research", meta = (AllowPrivateAccess = "true"))
    int32 ArmorResearchLevel = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Research", meta = (AllowPrivateAccess = "true"))
    int32 OpticsResearchLevel = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Research", meta = (AllowPrivateAccess = "true"))
    int32 LogisticsResearchLevel = 0;

    int32 ActiveResearchLabCount = 0;
    bool bPowerShortage = false;

    bool ValidatePurchase(EFrontlineResearchTrack Track, FText& OutFailureReason) const;
    void IncrementTrack(EFrontlineResearchTrack Track);
};
