#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FrontlineVisualPreviewGameMode.generated.h"

class UMaterialInterface;
class UStaticMesh;

/**
 * Temporary, non-combat Android showcase used to inspect original
 * FRONTLINE building and environment artwork on a real device.
 */
UCLASS()
class FRONTLINE_API AFrontlineVisualPreviewGameMode : public AGameModeBase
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
