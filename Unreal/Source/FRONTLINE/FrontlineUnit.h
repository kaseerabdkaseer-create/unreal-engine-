#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FrontlineUnit.generated.h"

class UStaticMeshComponent;
class UFrontlineDurabilityComponent;
class AFrontlineBuilding;

UENUM(BlueprintType)
enum class EFrontlineUnitRole : uint8
{
    Surveyor UMETA(DisplayName = "Surveyor"),
    Engineer UMETA(DisplayName = "Engineer"),
    Sentinel UMETA(DisplayName = "Sentinel"),
    Bulwark UMETA(DisplayName = "Bulwark"),
    Aegis UMETA(DisplayName = "Aegis"),
    Vanguard UMETA(DisplayName = "Vanguard"),
    Skyguard UMETA(DisplayName = "Skyguard"),
    Wraith UMETA(DisplayName = "Wraith")
};

/** Movement/navigation domain is independent from a unit's tactical role. */
UENUM(BlueprintType)
enum class EFrontlineMovementDomain : uint8
{
    Ground UMETA(DisplayName = "Ground"),
    Air UMETA(DisplayName = "Air"),
    Naval UMETA(DisplayName = "Naval")
};

UENUM(BlueprintType)
enum class EFrontlineAirMovementState : uint8
{
    Grounded UMETA(DisplayName = "Grounded"),
    TakingOff UMETA(DisplayName = "Taking Off"),
    Cruising UMETA(DisplayName = "Cruising"),
    Landing UMETA(DisplayName = "Landing")
};

UENUM(BlueprintType)
enum class EFrontlineUnitOrder : uint8
{
    Idle UMETA(DisplayName = "Idle"),
    Move UMETA(DisplayName = "Move"),
    Hold UMETA(DisplayName = "Hold"),
    ReturnToBase UMETA(DisplayName = "Return to Base"),
    AttackTarget UMETA(DisplayName = "Attack Target"),
    RepairTarget UMETA(DisplayName = "Repair Target")
};

/**
 * First-pass unit actor. The blockout mesh is temporary; the role, order and
 * movement state are the stable simulation-facing contract.
 */
UCLASS()
class FRONTLINE_API AFrontlineUnit : public AActor
{
    GENERATED_BODY()

public:
    AFrontlineUnit();

    virtual void Tick(float DeltaSeconds) override;

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    void IssueMoveOrder(const FVector& Destination);

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    bool QueueMoveWaypoint(const FVector& Destination);

    const TArray<FVector>& GetQueuedMoveWaypoints() const { return QueuedMoveWaypoints; }
    void RestoreQueuedMoveWaypoints(const TArray<FVector>& InWaypoints);

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    void StopMovement();

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    void HoldPosition();

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    void SetSelected(bool bSelected);

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    bool IsFriendly() const { return bFriendly; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    bool IsSelected() const { return bSelected; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    bool IsOperational() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    UFrontlineDurabilityComponent* GetDurability() const { return Durability; }

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    void IssueAttackOrder(AActor* Target);

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Unit")
    void IssueRepairOrder(AActor* Target);

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    float GetCurrentIntegrity() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    float GetMaximumIntegrity() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    EFrontlineUnitRole GetUnitRole() const { return UnitRole; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Movement")
    EFrontlineMovementDomain GetMovementDomain() const { return MovementDomain; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Movement")
    EFrontlineAirMovementState GetAirMovementState() const { return AirMovementState; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Movement")
    float GetAirGroundLevel() const { return AirGroundLevel; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Airbase")
    float GetAirFuel() const { return AirFuel; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Airbase")
    float GetAirFuelFraction() const { return FMath::Clamp(AirFuel / MaximumAirFuel, 0.0f, 1.0f); }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Airbase")
    bool IsAirServicing() const { return bIsAirServicing; }

    void SetMovementDomain(EFrontlineMovementDomain InDomain);
    void RestoreMovementState(EFrontlineMovementDomain InDomain, EFrontlineAirMovementState InAirState, float InAirGroundLevel);
    bool IssueReturnToBaseOrder(AFrontlineBuilding* PreferredBase = nullptr);
    void AssignHomeAirbase(AFrontlineBuilding* InBase, int32 InParkingSlot);
    void RestoreHomeAirbaseAssignment(const FVector& InBaseLocation, int32 InParkingSlot);
    void RestoreAirFuel(float InAirFuel);
    bool HasHomeAirbaseAssignment() const { return bHasHomeAirbaseAssignment; }
    FVector GetHomeAirbaseLocation() const { return HomeAirbaseLocation; }
    int32 GetHomeAirbaseParkingSlot() const { return HomeAirbaseParkingSlot; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    EFrontlineUnitOrder GetCurrentOrder() const { return CurrentOrder; }

    AActor* GetCurrentOrderTarget() const { return CurrentOrderTarget.Get(); }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Veterancy")
    float GetExperience() const { return Experience; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Veterancy")
    int32 GetVeterancyRank() const { return VeterancyRank; }

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Veterancy")
    void AddExperience(float Amount);

    void RestoreVeterancy(float InExperience, int32 InRank);

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Unit")
    FVector GetMoveDestination() const { return MoveDestination; }

    void AppendRoutePreviewPoints(TArray<FVector>& OutPoints) const;

    void SetFriendly(bool bInFriendly);
    void SetUnitRole(EFrontlineUnitRole InRole);

    void RestorePersistentOrder(EFrontlineUnitOrder InOrder, const FVector& InDestination);

protected:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
    TObjectPtr<UStaticMeshComponent> VisualMesh;

    UPROPERTY()
    TObjectPtr<UStaticMesh> BlockoutMesh;

    UPROPERTY()
    TMap<EFrontlineUnitRole, TObjectPtr<UStaticMesh>> UnitVisuals;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit")
    EFrontlineUnitRole UnitRole = EFrontlineUnitRole::Surveyor;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit")
    bool bFriendly = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit", meta = (ClampMin = "50.0"))
    float MoveSpeed = 430.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit", meta = (ClampMin = "1.0"))
    float ArrivalRadius = 85.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Unit")
    EFrontlineUnitOrder CurrentOrder = EFrontlineUnitOrder::Idle;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Movement")
    EFrontlineMovementDomain MovementDomain = EFrontlineMovementDomain::Ground;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Movement")
    EFrontlineAirMovementState AirMovementState = EFrontlineAirMovementState::Grounded;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
    TObjectPtr<UFrontlineDurabilityComponent> Durability;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit", meta = (ClampMin = "1.0"))
    float AbstractImpactPower = 12.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit", meta = (ClampMin = "100.0"))
    float AbstractEngagementRadius = 850.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit", meta = (ClampMin = "0.1"))
    float ImpactIntervalSeconds = 1.1f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "FRONTLINE|Unit", meta = (ClampMin = "1.0"))
    float RepairRatePerSecond = 16.0f;

private:
    FVector MoveDestination = FVector::ZeroVector;
    FVector BaseVisualScale = FVector(2.0f, 1.25f, 0.48f);
    bool bMoveOrderActive = false;
    bool bSelected = false;
    TArray<FVector> MovePathPoints;
    int32 MovePathIndex = 0;
    TArray<FVector> QueuedMoveWaypoints;
    static constexpr int32 MaximumQueuedMoveWaypoints = 8;
    float PathRetryAccumulator = 0.0f;
    float AirGroundLevel = -55.0f;
    TWeakObjectPtr<AFrontlineBuilding> HomeAirbase;
    FVector HomeAirbaseLocation = FVector::ZeroVector;
    int32 HomeAirbaseParkingSlot = INDEX_NONE;
    bool bHasHomeAirbaseAssignment = false;
    float AirFuel = 100.0f;
    bool bIsAirServicing = false;
    static constexpr float MaximumAirFuel = 100.0f;
    static constexpr float AirReturnFuelThreshold = 55.0f;
    static constexpr float AirCruiseFuelBurnPerSecond = 0.35f;
    static constexpr float AirVerticalFuelBurnPerSecond = 0.55f;
    static constexpr float AirRefuelRatePerSecond = 10.0f;
    static constexpr float AirServiceRepairRatePerSecond = 6.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Movement", meta = (ClampMin = "100.0"))
    float AirCruiseAltitude = 950.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Movement", meta = (ClampMin = "100.0"))
    float AirCruiseSpeed = 900.0f;

    UPROPERTY(EditDefaultsOnly, Category = "FRONTLINE|Movement", meta = (ClampMin = "100.0"))
    float AirVerticalSpeed = 420.0f;

    TWeakObjectPtr<AActor> CurrentOrderTarget;
    float ActionIntervalAccumulator = 0.0f;
    bool bRepairOrderActive = false;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Veterancy", meta = (AllowPrivateAccess = "true"))
    float Experience = 0.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Veterancy", meta = (AllowPrivateAccess = "true"))
    int32 VeterancyRank = 0;

    void TickAirMovement(float DeltaSeconds);
    void TickAirbaseService(float DeltaSeconds);
    void BeginMoveToDestination(const FVector& Destination);
    bool AdvanceQueuedMoveWaypoint();
    static int32 CalculateVeterancyRank(float InExperience);
};
