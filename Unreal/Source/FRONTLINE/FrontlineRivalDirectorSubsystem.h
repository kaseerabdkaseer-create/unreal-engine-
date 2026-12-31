#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "FrontlineRivalDirectorSubsystem.generated.h"

/** Last position at which the rival team actually saw a player contact. */
struct FFrontlineRivalContactMemory
{
    FVector LastKnownLocation = FVector::ZeroVector;
    float LastSeenTimeSeconds = 0.0f;
    bool bWasAirUnit = false;
    bool bWasBuilding = false;
};

/**
 * Abstract objective director for the rival team.
 * It assigns scouts/units to map-control Relays and searches brief last-known
 * contacts; no real-world tactical doctrine or weapon simulation is represented.
 */
UCLASS()
class FRONTLINE_API UFrontlineRivalDirectorSubsystem : public UTickableWorldSubsystem
{
    GENERATED_BODY()

public:
    virtual void Tick(float DeltaTime) override;
    virtual TStatId GetStatId() const override;

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Rival AI")
    void RequestImmediateReplan();

protected:
    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Rival AI", meta = (ClampMin = "0.5"))
    float ReplanIntervalSeconds = 3.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Rival AI", meta = (ClampMin = "0.0"))
    float UnitArrivalBuffer = 170.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Rival AI", meta = (ClampMin = "0.0"))
    float AssignmentSpacing = 230.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Rival AI", meta = (ClampMin = "1.0"))
    float LastKnownContactMemorySeconds = 8.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Rival AI", meta = (ClampMin = "1000.0"))
    float LastKnownContactSearchRange = 9000.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Rival AI", meta = (ClampMin = "0.0"))
    float LastKnownContactAgePenalty = 220.0f;

private:
    float AccumulatedTime = 0.0f;
    bool bPlanRequested = true;
    TMap<TWeakObjectPtr<AActor>, FFrontlineRivalContactMemory> LastKnownContacts;

    void ReplanRivalObjectives();
};
