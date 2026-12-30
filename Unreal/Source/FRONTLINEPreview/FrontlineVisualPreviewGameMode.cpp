#include "FrontlineVisualPreviewGameMode.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "UObject/ConstructorHelpers.h"

AFrontlineVisualPreviewGameMode::AFrontlineVisualPreviewGameMode()
{
    PrimaryActorTick.bCanEverTick = false;
    PlayerControllerClass = APlayerController::StaticClass();
    DefaultPawnClass = nullptr;

    static ConstructorHelpers::FObjectFinder<UStaticMesh> CommandHub(TEXT("/Game/FRONTLINE/Buildings/CommandHub/StaticMeshes/SM_CommandHub.SM_CommandHub"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Workshop(TEXT("/Game/FRONTLINE/Buildings/Workshop/StaticMeshes/SM_Workshop.SM_Workshop"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Generator(TEXT("/Game/FRONTLINE/Buildings/Generator/StaticMeshes/SM_Generator.SM_Generator"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Extractor(TEXT("/Game/FRONTLINE/Buildings/Extractor/StaticMeshes/SM_Extractor.SM_Extractor"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> RelayBeacon(TEXT("/Game/FRONTLINE/Buildings/RelayBeacon/StaticMeshes/SM_RelayBeacon.SM_RelayBeacon"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Bastion(TEXT("/Game/FRONTLINE/Buildings/Bastion/StaticMeshes/SM_Bastion.SM_Bastion"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> ResearchLab(TEXT("/Game/FRONTLINE/Buildings/ResearchLab/StaticMeshes/SM_ResearchLab.SM_ResearchLab"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Hangar(TEXT("/Game/FRONTLINE/Buildings/Hangar/StaticMeshes/SM_Hangar.SM_Hangar"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Warehouse(TEXT("/Game/FRONTLINE/Buildings/Warehouse/StaticMeshes/SM_Warehouse.SM_Warehouse"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> TradeExchange(TEXT("/Game/FRONTLINE/Buildings/TradeExchange/StaticMeshes/SM_TradeExchange.SM_TradeExchange"));

    static ConstructorHelpers::FObjectFinder<UStaticMesh> AlloyDeposit(TEXT("/Game/FRONTLINE/Environment/AlloyDeposit/StaticMeshes/SM_AlloyDeposit.SM_AlloyDeposit"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> RoadStraight(TEXT("/Game/FRONTLINE/Environment/RoadStraight/StaticMeshes/SM_RoadStraight.SM_RoadStraight"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> BridgeSpan(TEXT("/Game/FRONTLINE/Environment/BridgeSpan/StaticMeshes/SM_BridgeSpan.SM_BridgeSpan"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> RockyCover(TEXT("/Game/FRONTLINE/Environment/RockyCover/StaticMeshes/SM_RockyCover.SM_RockyCover"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> IndustrialBarrier(TEXT("/Game/FRONTLINE/Environment/IndustrialBarrier/StaticMeshes/SM_IndustrialBarrier.SM_IndustrialBarrier"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> WaterSurface(TEXT("/Game/FRONTLINE/Environment/WaterSurface/StaticMeshes/SM_WaterSurface.SM_WaterSurface"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> AirfieldRunway(TEXT("/Game/FRONTLINE/Environment/AirfieldRunway/StaticMeshes/SM_AirfieldRunway.SM_AirfieldRunway"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> AirfieldApron(TEXT("/Game/FRONTLINE/Environment/AirfieldApron/StaticMeshes/SM_AirfieldApron.SM_AirfieldApron"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> AirTrafficTower(TEXT("/Game/FRONTLINE/Environment/AirTrafficControlTower/StaticMeshes/SM_AirTrafficControlTower.SM_AirTrafficControlTower"));

    const TArray<UStaticMesh*> Assets = {
        CommandHub.Object, Workshop.Object, Generator.Object, Extractor.Object,
        RelayBeacon.Object, Bastion.Object, ResearchLab.Object, Hangar.Object,
        Warehouse.Object, TradeExchange.Object, AlloyDeposit.Object,
        RoadStraight.Object, BridgeSpan.Object, RockyCover.Object,
        IndustrialBarrier.Object, WaterSurface.Object, AirfieldRunway.Object,
        AirfieldApron.Object, AirTrafficTower.Object
    };

    for (UStaticMesh* Asset : Assets)
    {
        if (Asset)
        {
            PreviewMeshes.Add(Asset);
        }
    }

    static ConstructorHelpers::FObjectFinder<UStaticMesh> GroundAsset(TEXT("/Engine/BasicShapes/Plane.Plane"));
    if (GroundAsset.Succeeded())
    {
        GroundMesh = GroundAsset.Object;
    }

    static ConstructorHelpers::FObjectFinder<UMaterialInterface> GroundMaterialAsset(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    if (GroundMaterialAsset.Succeeded())
    {
        GroundMaterial = GroundMaterialAsset.Object;
    }
}

void AFrontlineVisualPreviewGameMode::BeginPlay()
{
    Super::BeginPlay();
    SpawnPreviewLighting();
    SpawnPreviewGallery();
    SpawnPreviewCamera();
}

void AFrontlineVisualPreviewGameMode::SpawnPreviewCamera()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    ACameraActor* Camera = World->SpawnActor<ACameraActor>(
        ACameraActor::StaticClass(),
        FVector(-8200.0f, -8200.0f, 5200.0f),
        FRotator(-29.0f, 45.0f, 0.0f));

    APlayerController* PlayerController = World->GetFirstPlayerController();
    if (Camera && PlayerController)
    {
        Camera->GetCameraComponent()->SetFieldOfView(58.0f);
        PlayerController->SetViewTarget(Camera);
    }
}

void AFrontlineVisualPreviewGameMode::SpawnPreviewLighting()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    ADirectionalLight* KeyLight = World->SpawnActor<ADirectionalLight>(
        ADirectionalLight::StaticClass(),
        FVector(0.0f, 0.0f, 5000.0f),
        FRotator(-48.0f, -32.0f, 0.0f));
    if (KeyLight && KeyLight->GetLightComponent())
    {
        KeyLight->GetLightComponent()->SetIntensity(45000.0f);
    }

    APointLight* FillLight = World->SpawnActor<APointLight>(
        APointLight::StaticClass(),
        FVector(0.0f, -1200.0f, 2400.0f),
        FRotator::ZeroRotator);
    if (FillLight && FillLight->GetLightComponent())
    {
        FillLight->GetLightComponent()->SetIntensity(90000.0f);
        FillLight->PointLightComponent->SetAttenuationRadius(9000.0f);
    }
}

void AFrontlineVisualPreviewGameMode::SpawnPreviewGallery()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }

    if (GroundMesh)
    {
        AStaticMeshActor* Ground = World->SpawnActor<AStaticMeshActor>(
            AStaticMeshActor::StaticClass(),
            FVector(0.0f, 0.0f, -30.0f),
            FRotator::ZeroRotator);
        if (Ground)
        {
            UStaticMeshComponent* Component = Ground->GetStaticMeshComponent();
            Component->SetStaticMesh(GroundMesh);
            Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Component->SetGenerateOverlapEvents(false);
            if (GroundMaterial)
            {
                Component->SetMaterial(0, GroundMaterial);
            }
            Ground->SetActorScale3D(FVector(82.0f, 66.0f, 1.0f));
        }
    }

    constexpr int32 Columns = 5;
    constexpr float ColumnSpacing = 1500.0f;
    constexpr float RowSpacing = 1450.0f;

    for (int32 Index = 0; Index < PreviewMeshes.Num(); ++Index)
    {
        UStaticMesh* Mesh = PreviewMeshes[Index];
        if (!Mesh)
        {
            continue;
        }

        const int32 Row = Index / Columns;
        const int32 Column = Index % Columns;
        const float X = (static_cast<float>(Column) - 2.0f) * ColumnSpacing;
        const float Y = (static_cast<float>(Row) - 1.5f) * RowSpacing;

        const FBoxSphereBounds Bounds = Mesh->GetBounds();
        const float GroundOffset = Bounds.BoxExtent.Z - Bounds.Origin.Z;
        const FVector Location(X, Y, GroundOffset + 2.0f);

        AStaticMeshActor* DisplayActor = World->SpawnActor<AStaticMeshActor>(
            AStaticMeshActor::StaticClass(),
            Location,
            FRotator::ZeroRotator);
        if (!DisplayActor)
        {
            continue;
        }

        UStaticMeshComponent* Component = DisplayActor->GetStaticMeshComponent();
        Component->SetStaticMesh(Mesh);
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetGenerateOverlapEvents(false);
    }
}
