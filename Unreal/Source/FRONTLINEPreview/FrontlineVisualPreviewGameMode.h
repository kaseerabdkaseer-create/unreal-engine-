#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FrontlineVisualPreviewGameMode.generated.h"

class UMaterialInterface;
class UStaticMesh;

/**
 * Standalone visual-only gallery for checking FRONTLINE art on Android.
 * It has no unit control, weapon, targeting, damage, or combat systems.
 */
UCLASS()
class FRONTLINEPREVIEW_API AFrontlineVisualPreviewGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AFrontlineVisualPreviewGameMode();

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> PreviewMeshes;

    UPROPERTY()
    TObjectPtr<UStaticMesh> GroundMesh;

    UPROPERTY()
    TObjectPtr<UMaterialInterface> GroundMaterial;

    void SpawnPreviewCamera();
    void SpawnPreviewLighting();
    void SpawnPreviewGallery();
};
