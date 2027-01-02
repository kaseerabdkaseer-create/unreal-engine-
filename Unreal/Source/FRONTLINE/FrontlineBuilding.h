#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FrontlineBuilding.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UFrontlineDurabilityComponent;
class AFrontlineUnit;

// Stable serialized IDs. Never reorder or reuse values from this enum.
UENUM(BlueprintType)
enum class EFrontlineBuildingType : uint8
{
    CommandHub = 0 UMETA(DisplayName = "Command Hub"),
    Workshop = 1 UMETA(DisplayName = "Workshop"),
    Generator = 2 UMETA(DisplayName = "Generator"),
    Extractor = 3 UMETA(DisplayName = "Extractor"),
    RelayBeacon = 4 UMETA(DisplayName = "Relay Beacon"),
    Bastion = 5 UMETA(DisplayName = "Bastion (Legacy)"),
    ResearchLab = 6 UMETA(DisplayName = "Research Lab"),
    Hangar = 7 UMETA(DisplayName = "Hangar"),
    Warehouse = 8 UMETA(DisplayName = "Warehouse"),
    TradeExchange = 9 UMETA(DisplayName = "Trade Exchange"),

    OperationsCenter = 10 UMETA(DisplayName = "Operations Center"),
    Refinery = 11 UMETA(DisplayName = "Refinery"),
    ResourceSilo = 12 UMETA(DisplayName = "Resource Silo"),
    AirfieldControlTower = 13 UMETA(DisplayName = "Airfield Control Tower"),
    RepairDepot = 14 UMETA(DisplayName = "Repair Depot"),
    ForwardOutpost = 15 UMETA(DisplayName = "Forward Outpost"),
    StrategicSystemsComplex = 16 UMETA(DisplayName = "Strategic Systems Complex"),
    HeavyFabricator = 17 UMETA(DisplayName = "Heavy Fabricator"),
    PrecisionAssemblyHall = 18 UMETA(DisplayName = "Precision Assembly Hall"),
    MaterialsFoundry = 19 UMETA(DisplayName = "Materials Foundry"),
    PowerSubstation = 20 UMETA(DisplayName = "Power Substation"),
    GridControlPlant = 21 UMETA(DisplayName = "Grid Control Plant"),
    ReinforcedWarehouse = 22 UMETA(DisplayName = "Reinforced Warehouse"),
    AutomatedServiceWorks = 23 UMETA(DisplayName = "Automated Service Works"),
    InfrastructureBureau = 24 UMETA(DisplayName = "Infrastructure Bureau"),
    HeavyTransportDepot = 25 UMETA(DisplayName = "Heavy Transport Depot"),
    IndustrialResearchAnnex = 26 UMETA(DisplayName = "Industrial Research Annex"),
    DispatchCenter = 27 UMETA(DisplayName = "Dispatch Center"),
    ForwardSupplyDepot = 28 UMETA(DisplayName = "Forward Supply Depot"),
    TransitHub = 29 UMETA(DisplayName = "Transit Hub"),
    MobileWorkshopStation = 30 UMETA(DisplayName = "Mobile Workshop Station"),
    CargoTerminal = 31 UMETA(DisplayName = "Cargo Terminal"),
    RouteCoordinationCenter = 32 UMETA(DisplayName = "Route Coordination Center"),
    FieldEngineeringBase = 33 UMETA(DisplayName = "Field Engineering Base"),
    SupplyRelayStation = 34 UMETA(DisplayName = "Supply Relay Station"),
    ExpansionCommandPost = 35 UMETA(DisplayName = "Expansion Command Post"),
    LogisticsPlanningOffice = 36 UMETA(DisplayName = "Logistics Planning Office"),
    AdvancedResearchCenter = 37 UMETA(DisplayName = "Advanced Research Center"),
    DataCenter = 38 UMETA(DisplayName = "Data Center"),
    SensorArray = 39 UMETA(DisplayName = "Sensor Array"),
    CommunicationsAmplifier = 40 UMETA(DisplayName = "Communications Amplifier"),
    SimulationCenter = 41 UMETA(DisplayName = "Simulation Center"),
    MaterialsLab = 42 UMETA(DisplayName = "Materials Lab"),
    SignalAnalysisLab = 43 UMETA(DisplayName = "Signal Analysis Lab"),
    RemoteSurveyStation = 44 UMETA(DisplayName = "Remote Survey Station"),
    ExperimentalSystemsLab = 45 UMETA(DisplayName = "Experimental Systems Lab"),
    CommandArchive = 46 UMETA(DisplayName = "Command Archive")
};

// Serialized IDs above 46 are corrupt/unknown and must be rejected, not clamped
// to an unrelated building type. This is a type registry boundary, not a buildability flag.
namespace FrontlineBuildingTypeIds
{
    constexpr uint8 MaxKnownValue = 46;

    inline bool IsKnownSerializedValue(const uint8 RawValue)
    {
        return RawValue <= MaxKnownValue;
    }
}

UENUM(BlueprintType)
enum class EFrontlineBuildingState : uint8
{
    Constructing UMETA(DisplayName = "Constructing"),
    Complete UMETA(DisplayName = "Complete"),
    Disabled UMETA(DisplayName = "Disabled")
};

/** A strategic facility with a grid footprint and an explicit construction state. */
UCLASS()
class FRONTLINE_API AFrontlineBuilding : public AActor
{
    GENERATED_BODY()

public:
    AFrontlineBuilding();

    virtual void Tick(float DeltaSeconds) override;

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Building")
    void SetAuthoredStaticMesh(UStaticMesh* InMesh);

    void ConfigureBuilding(
        EFrontlineBuildingType InType,
        bool bInFriendly,
        FIntPoint InFootprint,
        int64 InAlloyCost,
        int64 InEnergyCost,
        float InConstructionSeconds,
        float InModelHeight = 0.0f);

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Building")
    void BeginConstruction();

    void EnableEngineerConstructionSupport();
    bool AssignConstructionEngineer(AFrontlineUnit* Engineer);
    bool HasEngineerConstructionSupport() const { return bHasEngineerConstructionSupport; }
    bool HasAssignedConstructionEngineer() const { return AssignedConstructionEngineer.IsValid(); }
    FVector GetConstructionWorkLocation() const { return ConstructionWorkLocation; }

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Building")
    void SetConstructionProgress(float NewProgress);

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Building")
    bool SetSelected(bool bInSelected);

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    EFrontlineBuildingType GetBuildingType() const { return BuildingType; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    EFrontlineBuildingState GetBuildingState() const { return BuildingState; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    float GetModelHeight() const { return ModelHeight; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Airbase")
    int32 GetAircraftParkingCapacity() const { return BuildingType == EFrontlineBuildingType::Hangar ? 4 : 0; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Airbase")
    int32 GetAssignedAircraftCount() const;

    int32 FindAvailableAircraftParkingSlot(const AFrontlineUnit* IgnoredUnit = nullptr) const;
    bool IsAircraftParkingSlotAvailable(int32 SlotIndex, const AFrontlineUnit* IgnoredUnit = nullptr) const;
    FVector GetAircraftParkingLocation(int32 SlotIndex) const;

    static float GetDefaultModelHeight(EFrontlineBuildingType Type);

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    bool IsFriendly() const { return bFriendly; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    bool IsPlacementPreview() const { return bIsPlacementPreview; }

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Building")
    void SetPlacementPreviewVisual(bool bEnablePreview, bool bCanPlace);

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    bool IsConstructionComplete() const { return BuildingState == EFrontlineBuildingState::Complete; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    bool IsOperational() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    UFrontlineDurabilityComponent* GetDurability() const { return Durability; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    float GetCurrentIntegrity() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    float GetMaximumIntegrity() const;

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    bool CanBeDismantled() const { return BuildingType != EFrontlineBuildingType::CommandHub; }

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Production")
    void SetRallyPoint(const FVector& WorldLocation);

    UFUNCTION(BlueprintCallable, Category = "FRONTLINE|Production")
    void ClearRallyPoint();

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Production")
    bool HasRallyPoint() const { return bHasRallyPoint; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Production")
    FVector GetRallyPoint() const { return RallyPoint; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    FIntPoint GetFootprintCells() const { return FootprintCells; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    int64 GetAlloyBuildCost() const { return AlloyBuildCost; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    int64 GetEnergyBuildCost() const { return EnergyBuildCost; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    float GetConstructionProgress() const { return ConstructionProgress; }

    UFUNCTION(BlueprintPure, Category = "FRONTLINE|Building")
    float GetConstructionDuration() const { return ConstructionDuration; }

    void RestorePersistentState(
        EFrontlineBuildingType InType,
        EFrontlineBuildingState InState,
        bool bInFriendly,
        FIntPoint InFootprint,
        int64 InAlloyCost,
        int64 InEnergyCost,
        float InConstructionDuration,
        float InConstructionProgress,
        bool bInHasRallyPoint,
        const FVector& InRallyPoint,
        float InModelHeight = 0.0f,
        bool bInHasEngineerConstructionSupport = false,
        FVector InConstructionWorkLocation = FVector::ZeroVector);

protected:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
    TObjectPtr<UStaticMeshComponent> VisualMesh;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
    TObjectPtr<UFrontlineDurabilityComponent> Durability;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    EFrontlineBuildingType BuildingType = EFrontlineBuildingType::CommandHub;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    EFrontlineBuildingState BuildingState = EFrontlineBuildingState::Complete;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    bool bFriendly = true;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    FIntPoint FootprintCells = FIntPoint(4, 4);

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    int64 AlloyBuildCost = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    int64 EnergyBuildCost = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    float ConstructionDuration = 1.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    float ConstructionProgress = 1.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Building")
    float ModelHeight = 280.0f;

    UPROPERTY()
    TObjectPtr<UStaticMesh> BlockoutMesh;

    UPROPERTY()
    TMap<EFrontlineBuildingType, TObjectPtr<UStaticMesh>> BuildingVisuals;

    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> AirfieldApronVisual;

    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> AirfieldRunwayVisual;

    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> AirTrafficControlTowerVisual;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Production", meta = (AllowPrivateAccess = "true"))
    FVector RallyPoint = FVector::ZeroVector;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "FRONTLINE|Production", meta = (AllowPrivateAccess = "true"))
    bool bHasRallyPoint = false;

private:
    bool bSelected = false;
    bool bIsPlacementPreview = false;
    bool bHasEngineerConstructionSupport = false;
    FVector ConstructionWorkLocation = FVector::ZeroVector;
    TWeakObjectPtr<AFrontlineUnit> AssignedConstructionEngineer;
    float ConstructionEngineerRebindTimer = 0.0f;
    FVector BaseVisualScale = FVector(4.0f, 4.0f, 1.5f);

    void UpdateVisualScale();
    void UpdateAirfieldVisuals();
};
