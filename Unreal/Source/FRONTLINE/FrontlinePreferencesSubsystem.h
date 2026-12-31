#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "FrontlinePreferencesSubsystem.generated.h"

UCLASS()
class FRONTLINE_API UFrontlinePreferencesSaveGame : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY()
    int32 SchemaVersion = 1;

    UPROPERTY()
    FString GraphicsQuality = TEXT("medium");

    UPROPERTY()
    float CameraSpeedMultiplier = 1.0f;

    UPROPERTY()
    bool bEdgeScrollEnabled = true;

    UPROPERTY()
    bool bFullscreenEnabled = false;

    UPROPERTY()
    bool bVSyncEnabled = true;
};

UCLASS()
class FRONTLINE_API UFrontlinePreferencesSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;

    FString GetGraphicsQuality() const;
    float GetCameraSpeedMultiplier() const;
    bool IsEdgeScrollEnabled() const;
    bool IsFullscreenEnabled() const;
    bool IsVSyncEnabled() const;
    FString GetSummaryText() const;

    void CycleGraphicsQuality();
    void CycleCameraSpeed();
    void ToggleEdgeScroll();

private:
    UPROPERTY(Transient)
    TObjectPtr<UFrontlinePreferencesSaveGame> Preferences;

    void LoadPreferences();
    void SavePreferences() const;
    void ApplyPreferences() const;
};
