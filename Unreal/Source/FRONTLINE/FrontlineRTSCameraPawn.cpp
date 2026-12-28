#include "FrontlineRTSCameraPawn.h"

#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "GameFramework/PlayerController.h"

AFrontlineRTSCameraPawn::AFrontlineRTSCameraPawn()
{
    PrimaryActorTick.bCanEverTick = true;

    SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SceneRoot"));
    SetRootComponent(SceneRoot);

    TacticalCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("TacticalCamera"));
    TacticalCamera->SetupAttachment(SceneRoot);
    // The local X offset compensates for the oblique pitch so the camera's
    // centre ray still intersects the ground at the pawn's world location.
    TacticalCamera->SetRelativeLocation(FVector(-5600.0f, 0.0f, 8000.0f));
    TacticalCamera->SetRelativeRotation(FRotator(-55.0f, 0.0f, 0.0f));
    TacticalCamera->ProjectionMode = ECameraProjectionMode::Orthographic;
    TacticalCamera->OrthoWidth = 14500.0f;
    TacticalCamera->bConstrainAspectRatio = false;

    AutoPossessPlayer = EAutoReceiveInput::Disabled;
}

void AFrontlineRTSCameraPawn::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
}

void AFrontlineRTSCameraPawn::MoveByInput(const FVector2D& Input, const float DeltaSeconds)
{
    if (Input.IsNearlyZero() || DeltaSeconds <= 0.0f)
    {
        return;
    }

    FVector ScreenRight = TacticalCamera ? TacticalCamera->GetRightVector() : GetActorRightVector();
    FVector ScreenUp = TacticalCamera ? TacticalCamera->GetUpVector() : GetActorUpVector();
    ScreenRight.Z = 0.0f;
    ScreenUp.Z = 0.0f;
    ScreenRight = ScreenRight.GetSafeNormal();
    ScreenUp = ScreenUp.GetSafeNormal();

    const FVector MoveDelta =
        (ScreenRight * Input.X + ScreenUp * Input.Y) * PanSpeed * DeltaSeconds;

    AddActorWorldOffset(MoveDelta, false);
    ClampCameraToMap();
}

void AFrontlineRTSCameraPawn::PanByScreenDelta(const FVector2D& ScreenDelta)
{
    if (ScreenDelta.IsNearlyZero())
    {
        return;
    }

    FVector ScreenRight = TacticalCamera ? TacticalCamera->GetRightVector() : GetActorRightVector();
    FVector ScreenUp = TacticalCamera ? TacticalCamera->GetUpVector() : GetActorUpVector();
    ScreenRight.Z = 0.0f;
    ScreenUp.Z = 0.0f;
    ScreenRight = ScreenRight.GetSafeNormal();
    ScreenUp = ScreenUp.GetSafeNormal();

    // Dragging the map moves the camera in the opposite screen direction.
    const FVector MoveDelta =
        (-ScreenRight * ScreenDelta.X + ScreenUp * ScreenDelta.Y) * DragPanUnitsPerPixel;

    AddActorWorldOffset(MoveDelta, false);
    ClampCameraToMap();
}

void AFrontlineRTSCameraPawn::ZoomBy(const float AxisValue)
{
    if (FMath::IsNearlyZero(AxisValue) || !TacticalCamera)
    {
        return;
    }

    const float NewWidth = TacticalCamera->OrthoWidth - (AxisValue * ZoomSpeed);
    TacticalCamera->OrthoWidth = FMath::Clamp(NewWidth, MinimumZoomWidth, MaximumZoomWidth);
}

void AFrontlineRTSCameraPawn::CenterOnWorldLocation(const FVector& WorldLocation)
{
    FVector NewLocation = GetActorLocation();
    NewLocation.X = WorldLocation.X;
    NewLocation.Y = WorldLocation.Y;
    SetActorLocation(NewLocation, false);
    ClampCameraToMap();
}

float AFrontlineRTSCameraPawn::GetCurrentZoomWidth() const
{
    return TacticalCamera ? TacticalCamera->OrthoWidth : 0.0f;
}

FVector2D AFrontlineRTSCameraPawn::GetGroundViewHalfExtents(const float ViewportAspectRatio) const
{
    if (!TacticalCamera)
    {
        return FVector2D::ZeroVector;
    }

    FVector ScreenRight = TacticalCamera->GetRightVector();
    FVector ScreenUp = TacticalCamera->GetUpVector();
    ScreenRight.Z = 0.0f;
    ScreenUp.Z = 0.0f;

    const float RightProjection = FMath::Max(ScreenRight.Size(), 0.01f);
    const float UpProjection = FMath::Max(ScreenUp.Size(), 0.01f);
    ScreenRight /= RightProjection;
    ScreenUp /= UpProjection;

    const float SafeAspect = FMath::Max(ViewportAspectRatio, 0.1f);
    const float HalfScreenWidth = TacticalCamera->OrthoWidth * 0.5f;
    const float HalfScreenHeight = (TacticalCamera->OrthoWidth / SafeAspect) * 0.5f;
    const float HalfWorldWidth = HalfScreenWidth / RightProjection;
    const float HalfWorldHeight = HalfScreenHeight / UpProjection;

    return FVector2D(
        FMath::Abs(ScreenRight.X) * HalfWorldWidth + FMath::Abs(ScreenUp.X) * HalfWorldHeight,
        FMath::Abs(ScreenRight.Y) * HalfWorldWidth + FMath::Abs(ScreenUp.Y) * HalfWorldHeight);
}

void AFrontlineRTSCameraPawn::ClampCameraToMap()
{
    FVector Location = GetActorLocation();
    float ViewportAspectRatio = 16.0f / 9.0f;

    if (UWorld* World = GetWorld())
    {
        if (APlayerController* PlayerController = World->GetFirstPlayerController())
        {
            int32 ViewportWidth = 0;
            int32 ViewportHeight = 0;
            PlayerController->GetViewportSize(ViewportWidth, ViewportHeight);
            if (ViewportWidth > 0 && ViewportHeight > 0)
            {
                ViewportAspectRatio =
                    static_cast<float>(ViewportWidth) / static_cast<float>(ViewportHeight);
            }
        }
    }

    const FVector2D ViewHalfExtents = GetGroundViewHalfExtents(ViewportAspectRatio);
    const float AvailableX = FMath::Max(0.0f, MapHalfExtent - ViewHalfExtents.X);
    const float AvailableY = FMath::Max(0.0f, MapHalfExtent - ViewHalfExtents.Y);
    Location.X = FMath::Clamp(Location.X, -AvailableX, AvailableX);
    Location.Y = FMath::Clamp(Location.Y, -AvailableY, AvailableY);
    SetActorLocation(Location, false);
}
