#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "FrontlineCommandDoctrineSubsystem.generated.h"

UENUM(BlueprintType)
enum class EFrontlineCommandDoctrine : uint8
{
    AtlasLogistics = 0 UMETA(DisplayName = "Atlas Logistics"),
    NorthwatchRecon = 1 UMETA(DisplayName = "Northwatch Recon"),
    BastionEngineering = 2 UMETA(DisplayName = "Bastion Engineering")
};

UCLASS()
class FRONTLINE_API UFrontlineCommandDoctrineSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    void SetDoctrine(EFrontlineCommandDoctrine InDoctrine);
    EFrontlineCommandDoctrine GetDoctrine() const { return ActiveDoctrine; }
    float GetResourceIncomeMultiplier() const;
    float GetBuildingCostMultiplier() const;
    float GetFriendlyVisionBonus() const;
    FString GetDoctrineName() const;
    FString GetDoctrineDescription() const;

private:
    EFrontlineCommandDoctrine ActiveDoctrine = EFrontlineCommandDoctrine::AtlasLogistics;
};
