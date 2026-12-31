#include "FrontlineRTSCameraPawn.h"

#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "GameFramework/PlayerController.h"
#include "FrontlinePreferencesSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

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

#if !PLATFORM_ANDROID && !PLATFORM_IOS
    APlayerController* PlayerController = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
    if (!PlayerController)
    {
        return;
    }

    const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
    const UFrontlinePreferencesSubsystem* Preferences =
        GameInstance ? GameInstance->GetSubsystem<UFrontlinePreferencesSubsystem>() : nullptr;
    if (!Preferences || !Preferences->IsEdgeScrollEnabled())
    {
        return;
    }

    int32 ViewportWidth = 0;
    int32 ViewportHeight = 0;
    float MouseX = 0.0f;
    float MouseY = 0.0f;
    PlayerController->GetViewportSize(ViewportWidth, ViewportHeight);
    if (!PlayerController->GetMousePosition(MouseX, MouseY) ||
        ViewportWidth <= 0 || ViewportHeight <= 0)
    {
        return;
    }

    constexpr float EdgeMargin = 14.0f;
    FVector2D EdgeInput = FVector2D::ZeroVector;
    if (MouseX <= EdgeMargin) EdgeInput.X = -1.0f;
    else if (MouseX >= static_cast<float>(ViewportWidth) - EdgeMargin) EdgeInput.X = 1.0f;
    if (MouseY <= EdgeMargin) EdgeInput.Y = 1.0f;
    else if (MouseY >= static_cast<float>(ViewportHeight) - EdgeMargin) EdgeInput.Y = -1.0f;
    MoveByInput(EdgeInput, DeltaSeconds);
#endif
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

    float SpeedMultiplier = 1.0f;
    if (const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
    {
        if (const UFrontlinePreferencesSubsystem* Preferences =
            GameInstance->GetSubsystem<UFrontlinePreferencesSubsystem>())
        {
            SpeedMultiplier = Preferences->GetCameraSpeedMultiplier();
        }
    }

    const FVector MoveDelta =
        (ScreenRight * Input.X + ScreenUp * Input.Y) * PanSpeed * SpeedMultiplier * DeltaSeconds;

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
    float SpeedMultiplier = 1.0f;
    if (const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
    {
        if (const UFrontlinePreferencesSubsystem* Preferences =
            GameInstance->GetSubsystem<UFrontlinePreferencesSubsystem>())
        {
            SpeedMultiplier = Preferences->GetCameraSpeedMultiplier();
        }
    }

    const FVector MoveDelta =
        (-ScreenRight * ScreenDelta.X + ScreenUp * ScreenDelta.Y) *
        DragPanUnitsPerPixel * SpeedMultiplier;

    AddActorWorldOffset(MoveDelta, false);
    ClampCameraToMap();
}

void AFrontlineRTSCameraPawn::ZoomBy(const float AxisValue)
{
    if (FMath::IsNearlyZero(AxisValue) || !TacticalCamera)
    {
        return;
    }

    float SpeedMultiplier = 1.0f;
    if (const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr)
    {
        if (const UFrontlinePreferencesSubsystem* Preferences =
            GameInstance->GetSubsystem<UFrontlinePreferencesSubsystem>())
        {
            SpeedMultiplier = Preferences->GetCameraSpeedMultiplier();
        }
    }

    const float NewWidth = TacticalCamera->OrthoWidth - (AxisValue * ZoomSpeed * SpeedMultiplier);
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
