#include "FrontlineResearchSubsystem.h"

#include "FrontlineBuilding.h"
#include "FrontlineEconomySubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"

namespace FrontlineResearch
{
    struct FUpgradeCost
    {
        float ResearchPoints = 0.0f;
        int64 Alloy = 0;
        int64 Energy = 0;
    };

    bool IsValidTrack(const EFrontlineResearchTrack Track)
    {
        switch (Track)
        {
        case EFrontlineResearchTrack::Armor:
        case EFrontlineResearchTrack::Optics:
        case EFrontlineResearchTrack::Logistics:
            return true;
        default:
            return false;
        }
    }

    FUpgradeCost GetCost(const EFrontlineResearchTrack Track, const int32 CurrentLevel)
    {
        // Costs are FRONTLINE balance values. Each track has two levels.
        switch (Track)
        {
        case EFrontlineResearchTrack::Armor:
            return CurrentLevel == 0
                ? FUpgradeCost{60.0f, 200, 130}
                : FUpgradeCost{100.0f, 320, 220};
        case EFrontlineResearchTrack::Optics:
            return CurrentLevel == 0
                ? FUpgradeCost{55.0f, 170, 150}
                : FUpgradeCost{95.0f, 260, 240};
        case EFrontlineResearchTrack::Logistics:
            return CurrentLevel == 0
                ? FUpgradeCost{50.0f, 180, 100}
                : FUpgradeCost{90.0f, 300, 160};
        default:
            return {};
        }
    }

    const TCHAR* GetTrackName(const EFrontlineResearchTrack Track)
    {
        switch (Track)
        {
        case EFrontlineResearchTrack::Armor: return TEXT("ARMOR PLATING");
        case EFrontlineResearchTrack::Optics: return TEXT("OPTICAL ARRAY");
        case EFrontlineResearchTrack::Logistics: return TEXT("FIELD LOGISTICS");
        default: return TEXT("UNKNOWN RESEARCH");
        }
    }

    const TCHAR* GetEffectText(const EFrontlineResearchTrack Track)
    {
        switch (Track)
        {
        case EFrontlineResearchTrack::Armor: return TEXT("friendly units take 6% less impact per level");
        case EFrontlineResearchTrack::Optics: return TEXT("friendly unit vision +8% per level");
        case EFrontlineResearchTrack::Logistics: return TEXT("friendly Surveyor gathering +12% per level");
        default: return TEXT("no effect");
        }
    }
}

float UFrontlineResearchSubsystem::GetResearchPointsPerSecond() const
{
    return !bPowerShortage
        ? static_cast<float>(ActiveResearchLabCount) * FrontlineResearch::ResearchPointsPerLabSecond
        : 0.0f;
}

int32 UFrontlineResearchSubsystem::GetResearchLevel(const EFrontlineResearchTrack Track) const
{
    switch (Track)
    {
    case EFrontlineResearchTrack::Armor: return ArmorResearchLevel;
    case EFrontlineResearchTrack::Optics: return OpticsResearchLevel;
    case EFrontlineResearchTrack::Logistics: return LogisticsResearchLevel;
    default: return 0;
    }
}

bool UFrontlineResearchSubsystem::HasOperationalResearchLab() const
{
    const UWorld* World = GetWorld();
    if (!World)
    {
        return false;
    }

    for (TActorIterator<AFrontlineBuilding> It(World); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (IsValid(Building) &&
            Building->IsFriendly() &&
            Building->GetBuildingType() == EFrontlineBuildingType::ResearchLab &&
            Building->IsOperational() &&
            Building->IsConstructionComplete())
        {
            return true;
        }
    }

    return false;
}

bool UFrontlineResearchSubsystem::ValidatePurchase(
    const EFrontlineResearchTrack Track,
    FText& OutFailureReason) const
{
    OutFailureReason = FText::GetEmpty();

    if (!FrontlineResearch::IsValidTrack(Track))
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchTrackInvalid", "This research track is not available.");
        return false;
    }

    if (!HasOperationalResearchLab())
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchLabRequiredForUpgrade", "A completed operational Research Lab is required.");
        return false;
    }

    if (bPowerShortage)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchPowerShortage", "Research is paused until the power shortage is resolved.");
        return false;
    }

    const int32 CurrentLevel = GetResearchLevel(Track);
    if (CurrentLevel >= MaximumTrackLevel)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchTrackMaxLevel", "This research track is already fully upgraded.");
        return false;
    }

    const FrontlineResearch::FUpgradeCost Cost = FrontlineResearch::GetCost(Track, CurrentLevel);
    if (ResearchPoints + KINDA_SMALL_NUMBER < Cost.ResearchPoints)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchPointsMissing", "There are not enough Research Points for this upgrade.");
        return false;
    }

    const UGameInstance* GameInstance = GetGameInstance();
    const UFrontlineEconomySubsystem* Economy =
        GameInstance ? GameInstance->GetSubsystem<UFrontlineEconomySubsystem>() : nullptr;
    if (!Economy)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchEconomyUnavailable", "The economy service is unavailable.");
        return false;
    }

    if (Economy->GetBalance(EFrontlineResource::Alloy) < Cost.Alloy ||
        Economy->GetBalance(EFrontlineResource::Energy) < Cost.Energy)
    {
        OutFailureReason = NSLOCTEXT("FRONTLINE", "ResearchResourcesMissing", "There are not enough Alloy and Energy for this upgrade.");
        return false;
    }

    return true;
}

bool UFrontlineResearchSubsystem::CanPurchaseUpgrade(const EFrontlineResearchTrack Track) const
{
    FText IgnoredFailure;
    return ValidatePurchase(Track, IgnoredFailure);
}

FString UFrontlineResearchSubsystem::GetUpgradeStatus(const EFrontlineResearchTrack Track) const
{
    if (!FrontlineResearch::IsValidTrack(Track))
    {
        return TEXT("UNAVAILABLE");
    }

    const int32 Level = GetResearchLevel(Track);
    if (Level >= MaximumTrackLevel)
    {
        return FString::Printf(TEXT("%s  /  MAX %d"), FrontlineResearch::GetTrackName(Track), MaximumTrackLevel);
    }

    const FrontlineResearch::FUpgradeCost Cost = FrontlineResearch::GetCost(Track, Level);
    return FString::Printf(
        TEXT("%s  /  LV %d-%d  /  %s  /  NEXT %.0f RP + %lld AL + %lld EN"),
        FrontlineResearch::GetTrackName(Track),
        Level,
        MaximumTrackLevel,
        FrontlineResearch::GetEffectText(Track),
        Cost.ResearchPoints,
        Cost.Alloy,
        Cost.Energy);
}

void UFrontlineResearchSubsystem::IncrementTrack(const EFrontlineResearchTrack Track)
{
    switch (Track)
    {
    case EFrontlineResearchTrack::Armor: ArmorResearchLevel = FMath::Min(ArmorResearchLevel + 1, MaximumTrackLevel); break;
    case EFrontlineResearchTrack::Optics: OpticsResearchLevel = FMath::Min(OpticsResearchLevel + 1, MaximumTrackLevel); break;
    case EFrontlineResearchTrack::Logistics: LogisticsResearchLevel = FMath::Min(LogisticsResearchLevel + 1, MaximumTrackLevel); break;
    default: break;
    }
}

bool UFrontlineResearchSubsystem::TryPurchaseUpgrade(
    const EFrontlineResearchTrack Track,
    FText& OutFailureReason)
{
    if (!ValidatePurchase(Track, OutFailureReason))
    {
        return false;
    }

    const FrontlineResearch::FUpgradeCost Cost = FrontlineResearch::GetCost(Track, GetResearchLevel(Track));
    UFrontlineEconomySubsystem* Economy =
        GetGameInstance() ? GetGameInstance()->GetSubsystem<UFrontlineEconomySubsystem>() : nullptr;
    if (!Economy || !Economy->TrySpendResourceBundle(Cost.Alloy, Cost.Energy, OutFailureReason))
    {
        return false;
    }

    ResearchPoints = FMath::Max(0.0f, ResearchPoints - Cost.ResearchPoints);
    IncrementTrack(Track);
    return true;
}

void UFrontlineResearchSubsystem::AdvanceResearch(
    const float DeltaSeconds,
    const int32 OperationalLabCount,
    const bool bInPowerShortage)
{
    ActiveResearchLabCount = FMath::Max(0, OperationalLabCount);
    bPowerShortage = bInPowerShortage;

    if (DeltaSeconds <= 0.0f || ActiveResearchLabCount <= 0 || bPowerShortage ||
        ResearchPoints >= MaximumResearchPoints)
    {
        return;
    }

    ResearchPoints = FMath::Min(
        MaximumResearchPoints,
        ResearchPoints + GetResearchPointsPerSecond() * DeltaSeconds);
}

void UFrontlineResearchSubsystem::RestoreResearchState(
    const float InResearchPoints,
    const int32 InArmorLevel,
    const int32 InOpticsLevel,
    const int32 InLogisticsLevel)
{
    ResearchPoints = FMath::Clamp(
        FMath::IsFinite(InResearchPoints) ? InResearchPoints : 0.0f,
        0.0f,
        MaximumResearchPoints);
    ArmorResearchLevel = FMath::Clamp(InArmorLevel, 0, MaximumTrackLevel);
    OpticsResearchLevel = FMath::Clamp(InOpticsLevel, 0, MaximumTrackLevel);
    LogisticsResearchLevel = FMath::Clamp(InLogisticsLevel, 0, MaximumTrackLevel);
}

float UFrontlineResearchSubsystem::GetFriendlyDamageTakenMultiplier() const
{
    return FMath::Pow(0.94f, static_cast<float>(ArmorResearchLevel));
}

float UFrontlineResearchSubsystem::GetFriendlyVisionMultiplier() const
{
    return FMath::Pow(1.08f, static_cast<float>(OpticsResearchLevel));
}

float UFrontlineResearchSubsystem::GetFriendlySurveyorGatherMultiplier() const
{
    return FMath::Pow(1.12f, static_cast<float>(LogisticsResearchLevel));
}
