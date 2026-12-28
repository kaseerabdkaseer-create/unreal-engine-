#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "FrontlineGameMode.h"
#include "FrontlineOperationWidget.generated.h"

class UButton;
class UTextBlock;
class UVerticalBox;
class UFrontlinePreferencesSubsystem;

UCLASS()
class FRONTLINE_API UFrontlineOperationWidget : public UUserWidget
{
    GENERATED_BODY()

public:
    virtual void NativeConstruct() override;

private:
    UPROPERTY()
    TObjectPtr<UTextBlock> SelectedSummary;

    UPROPERTY()
    TObjectPtr<UTextBlock> CareerSummary;

    UPROPERTY()
    TObjectPtr<UTextBlock> CareerHistory;

    UPROPERTY()
    TObjectPtr<UTextBlock> PreferencesSummary;

    UPROPERTY()
    TObjectPtr<UTextBlock> GraphicsQualityLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> CameraSpeedLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> EdgeScrollLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> DoctrineSummary;

    UPROPERTY()
    TArray<TObjectPtr<UButton>> OperationButtons;

    UPROPERTY()
    TArray<TObjectPtr<UButton>> DifficultyButtons;

    UPROPERTY()
    TArray<TObjectPtr<UButton>> TheatreButtons;

    UPROPERTY()
    TArray<TObjectPtr<UButton>> DoctrineButtons;

    EFrontlineOperationId SelectedOperation = EFrontlineOperationId::RelayBelt;
    EFrontlineDifficulty SelectedDifficulty = EFrontlineDifficulty::Standard;
    EFrontlineTheatreId SelectedTheatre = EFrontlineTheatreId::FrontierTestRange;
    EFrontlineCommandDoctrine SelectedDoctrine = EFrontlineCommandDoctrine::AtlasLogistics;

    void AddOperationCard(
        const FString& AssetName,
        const FString& Title,
        const FString& Description,
        EFrontlineOperationId Operation,
        UVerticalBox* Parent);

    void SelectOperation(EFrontlineOperationId Operation);
    void SelectDifficulty(EFrontlineDifficulty Difficulty);
    void SelectTheatre(EFrontlineTheatreId Theatre);
    void SelectDoctrine(EFrontlineCommandDoctrine Doctrine);
    UFrontlinePreferencesSubsystem* GetPreferences() const;
    void RefreshPreferenceLabels();
    UFUNCTION()
    void HandleRelayBelt();
    UFUNCTION()
    void HandleBlackoutProtocol();
    UFUNCTION()
    void HandleSupplyLine();
    UFUNCTION()
    void HandleFrontierHold();
    UFUNCTION()
    void HandleFrontierSurvey();

    UFUNCTION()
    void HandleCasualDifficulty();

    UFUNCTION()
    void HandleStandardDifficulty();

    UFUNCTION()
    void HandleVeteranDifficulty();

    UFUNCTION()
    void HandleFrontierTestRange();

    UFUNCTION()
    void HandleCinderBasin();

    UFUNCTION()
    void HandleFrostline();

    UFUNCTION()
    void HandleRedstone();

    UFUNCTION()
    void HandleGreenbelt();

    UFUNCTION()
    void HandleHarborDistrict();

    UFUNCTION()
    void HandleAtlasLogistics();

    UFUNCTION()
    void HandleNorthwatchRecon();

    UFUNCTION()
    void HandleBastionEngineering();

    UFUNCTION()
    void HandleGraphicsQualityPressed();

    UFUNCTION()
    void HandleCameraSpeedPressed();

    UFUNCTION()
    void HandleEdgeScrollPressed();

    UFUNCTION()
    void HandleStartOperation();
};
