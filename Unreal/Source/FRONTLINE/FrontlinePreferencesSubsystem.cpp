#include "FrontlinePreferencesSubsystem.h"

#include "Engine/Engine.h"
#include "GameFramework/GameUserSettings.h"
#include "Kismet/GameplayStatics.h"

namespace FrontlinePreferences
{
    const FString SaveSlot = TEXT("FRONTLINE_Preferences");
    constexpr int32 UserIndex = 0;
    constexpr int32 SchemaVersion = 1;

    bool IsSupportedQuality(const FString& Quality)
    {
        return Quality == TEXT("low") || Quality == TEXT("medium") || Quality == TEXT("high");
    }

    int32 GetQualityLevel(const FString& Quality)
    {
        if (Quality == TEXT("low")) return 0;
        if (Quality == TEXT("high")) return 2;
        return 1;
    }
}

void UFrontlinePreferencesSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    LoadPreferences();
    ApplyPreferences();
}

void UFrontlinePreferencesSubsystem::LoadPreferences()
{
    Preferences = Cast<UFrontlinePreferencesSaveGame>(
        UGameplayStatics::LoadGameFromSlot(FrontlinePreferences::SaveSlot, FrontlinePreferences::UserIndex));

    if (!IsValid(Preferences) || Preferences->SchemaVersion != FrontlinePreferences::SchemaVersion)
    {
        Preferences = Cast<UFrontlinePreferencesSaveGame>(
            UGameplayStatics::CreateSaveGameObject(UFrontlinePreferencesSaveGame::StaticClass()));
    }

    if (!IsValid(Preferences))
    {
        return;
    }

    if (!FrontlinePreferences::IsSupportedQuality(Preferences->GraphicsQuality))
    {
        Preferences->GraphicsQuality = TEXT("medium");
    }
    Preferences->CameraSpeedMultiplier = FMath::Clamp(Preferences->CameraSpeedMultiplier, 0.5f, 2.0f);
}

void UFrontlinePreferencesSubsystem::SavePreferences() const
{
    if (IsValid(Preferences))
    {
        UGameplayStatics::SaveGameToSlot(
            Preferences,
            FrontlinePreferences::SaveSlot,
            FrontlinePreferences::UserIndex);
    }
}

void UFrontlinePreferencesSubsystem::ApplyPreferences() const
{
    if (!IsValid(Preferences) || !GEngine)
    {
        return;
    }

    if (UGameUserSettings* UserSettings = GEngine->GetGameUserSettings())
    {
        UserSettings->SetOverallScalabilityLevel(
            FrontlinePreferences::GetQualityLevel(Preferences->GraphicsQuality));
#if !PLATFORM_ANDROID && !PLATFORM_IOS
        UserSettings->SetVSyncEnabled(Preferences->bVSyncEnabled);
        UserSettings->SetFullscreenMode(
            Preferences->bFullscreenEnabled ? EWindowMode::Fullscreen : EWindowMode::Windowed);
#endif
        UserSettings->ApplySettings(false);
    }
}

FString UFrontlinePreferencesSubsystem::GetGraphicsQuality() const
{
    return IsValid(Preferences) ? Preferences->GraphicsQuality : TEXT("medium");
}

float UFrontlinePreferencesSubsystem::GetCameraSpeedMultiplier() const
{
    return IsValid(Preferences) ? FMath::Clamp(Preferences->CameraSpeedMultiplier, 0.5f, 2.0f) : 1.0f;
}

bool UFrontlinePreferencesSubsystem::IsEdgeScrollEnabled() const
{
    return IsValid(Preferences) && Preferences->bEdgeScrollEnabled;
}

bool UFrontlinePreferencesSubsystem::IsFullscreenEnabled() const
{
    return IsValid(Preferences) && Preferences->bFullscreenEnabled;
}

bool UFrontlinePreferencesSubsystem::IsVSyncEnabled() const
{
    return IsValid(Preferences) && Preferences->bVSyncEnabled;
}

FString UFrontlinePreferencesSubsystem::GetSummaryText() const
{
    return FString::Printf(
        TEXT("QUALITY  %s     CAMERA  %.1fx     EDGE PAN  %s"),
        *GetGraphicsQuality().ToUpper(),
        GetCameraSpeedMultiplier(),
        IsEdgeScrollEnabled() ? TEXT("ON") : TEXT("OFF"));
}

void UFrontlinePreferencesSubsystem::CycleGraphicsQuality()
{
    if (!IsValid(Preferences)) LoadPreferences();
    if (!IsValid(Preferences)) return;

    if (Preferences->GraphicsQuality == TEXT("low"))
    {
        Preferences->GraphicsQuality = TEXT("medium");
    }
    else if (Preferences->GraphicsQuality == TEXT("medium"))
    {
        Preferences->GraphicsQuality = TEXT("high");
    }
    else
    {
        Preferences->GraphicsQuality = TEXT("low");
    }
    ApplyPreferences();
    SavePreferences();
}

void UFrontlinePreferencesSubsystem::CycleCameraSpeed()
{
    if (!IsValid(Preferences)) LoadPreferences();
    if (!IsValid(Preferences)) return;

    Preferences->CameraSpeedMultiplier += 0.5f;
    if (Preferences->CameraSpeedMultiplier > 2.0f)
    {
        Preferences->CameraSpeedMultiplier = 0.5f;
    }
    SavePreferences();
}

void UFrontlinePreferencesSubsystem::ToggleEdgeScroll()
{
    if (!IsValid(Preferences)) LoadPreferences();
    if (!IsValid(Preferences)) return;

    Preferences->bEdgeScrollEnabled = !Preferences->bEdgeScrollEnabled;
    SavePreferences();
}
