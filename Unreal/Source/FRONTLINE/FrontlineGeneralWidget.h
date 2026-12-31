#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "FrontlineResearchSubsystem.h"
#include "FrontlineGeneralWidget.generated.h"

class UButton;
class UTextBlock;

/** Player-facing General progression and Command Point actions. */
UCLASS()
class FRONTLINE_API UFrontlineGeneralWidget : public UUserWidget
{
    GENERATED_BODY()

protected:
    virtual void NativeConstruct() override;
    virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
    UPROPERTY()
    TObjectPtr<UTextBlock> SummaryText;

    UPROPERTY()
    TObjectPtr<UTextBlock> StatusText;

    UPROPERTY()
    TObjectPtr<UButton> PromoteButton;

    UPROPERTY()
    TObjectPtr<UButton> SupplyConvoyButton;

    UPROPERTY()
    TObjectPtr<UButton> LogisticsAbilityButton;

    UPROPERTY()
    TObjectPtr<UButton> FieldServiceAbilityButton;

    UPROPERTY()
    TObjectPtr<UButton> IndustrialAbilityButton;

    UPROPERTY()
    TObjectPtr<UButton> ArmorResearchButton;

    UPROPERTY()
    TObjectPtr<UButton> OpticsResearchButton;

    UPROPERTY()
    TObjectPtr<UButton> LogisticsResearchButton;

    UPROPERTY()
    TObjectPtr<UTextBlock> ArmorResearchLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> OpticsResearchLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> LogisticsResearchLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> LogisticsAbilityLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> FieldServiceAbilityLabel;

    UPROPERTY()
    TObjectPtr<UTextBlock> IndustrialAbilityLabel;

    UFUNCTION()
    void HandlePromote();

    UFUNCTION()
    void HandleSupplyConvoy();

    UFUNCTION()
    void HandleUnlockLogistics();

    UFUNCTION()
    void HandleUnlockFieldService();

    UFUNCTION()
    void HandleUnlockIndustrialPlanning();

    UFUNCTION()
    void HandleArmorResearch();

    UFUNCTION()
    void HandleOpticsResearch();

    UFUNCTION()
    void HandleLogisticsResearch();

    UFUNCTION()
    void HandleClose();

    void UpdateSummary();

    float SummaryRefreshTimer = 0.0f;
};
