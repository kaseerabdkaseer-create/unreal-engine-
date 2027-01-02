#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FrontlineObjectiveSubsystem.h"
#include "FrontlineCommandDoctrineSubsystem.h"
#include "FrontlineGameMode.generated.h"

class AFrontlineResourceDeposit;
class UStaticMesh;

UENUM(BlueprintType)
enum class EFrontlineTheatreId : uint8
{
    FrontierTestRange UMETA(DisplayName = "Relay Plateau"),
    CinderBasin UMETA(DisplayName = "Cinder Basin"),
    Frostline UMETA(DisplayName = "Frostline"),
    Redstone UMETA(DisplayName = "Redstone"),
    Greenbelt UMETA(DisplayName = "Greenbelt"),
    HarborDistrict UMETA(DisplayName = "Harbor District")
};

UCLASS()
class FRONTLINE_API AFrontlineGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AFrontlineGameMode();

    bool StartSelectedOperation(
        EFrontlineOperationId InOperation,
        EFrontlineDifficulty InDifficulty,
        EFrontlineTheatreId InTheatre,
        EFrontlineCommandDoctrine InDoctrine = EFrontlineCommandDoctrine::AtlasLogistics);

    EFrontlineTheatreId GetSelectedTheatre() const { return StartingTheatre; }
    EFrontlineCommandDoctrine GetSelectedDoctrine() const { return StartingDoctrine; }
    FString GetTheatreDisplayName() const;
    void RestoreSelectedTheatre(EFrontlineTheatreId InTheatre) { StartingTheatre = InTheatre; }
    bool HasStartedOperation() const { return bOperationStarted; }

    bool RequiresOperationSelection() const { return bShowOperationSelection && !bOperationStarted; }
    bool IsOperationStarted() const { return bOperationStarted; }
    bool StartOperation(EFrontlineOperationId InOperation);

protected:
    virtual void BeginPlay() override;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Operation")
    EFrontlineOperationId StartingOperation = EFrontlineOperationId::RelayBelt;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Operation")
    EFrontlineDifficulty StartingDifficulty = EFrontlineDifficulty::Standard;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Operation")
    EFrontlineTheatreId StartingTheatre = EFrontlineTheatreId::FrontierTestRange;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Operation")
    EFrontlineCommandDoctrine StartingDoctrine = EFrontlineCommandDoctrine::AtlasLogistics;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Presentation")
    bool bShowOperationSelection = true;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Development")
    bool bSpawnDevelopmentBlockout = false;

private:
    bool bOperationStarted = false;
    bool TrySpawnAuthoredMapOperationWorld();
    AFrontlineResourceDeposit* SpawnResourceDeposit(const FTransform& Transform, UStaticMesh* AuthoredMesh = nullptr, int64 InitialAlloy = 1400);
    void PrepareAuthoredMapPlayerStart();
    void SpawnOperationWorld();
};
