#include "FrontlineDurabilityComponent.h"

#include "FrontlineUnit.h"
#include "FrontlineResearchSubsystem.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "EngineUtils.h"
#include "GameFramework/Actor.h"

UFrontlineDurabilityComponent::UFrontlineDurabilityComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

void UFrontlineDurabilityComponent::BeginPlay()
{
    Super::BeginPlay();

    MaximumIntegrity = FMath::Max(1.0f, MaximumIntegrity);
    CurrentIntegrity = FMath::Clamp(CurrentIntegrity, 0.0f, MaximumIntegrity);
    bDisabled = CurrentIntegrity <= 0.0f;

    if (bDisabled)
    {
        DisableOwner();
    }
}

float UFrontlineDurabilityComponent::GetIntegrityFraction() const
{
    return MaximumIntegrity > 0.0f
        ? FMath::Clamp(CurrentIntegrity / MaximumIntegrity, 0.0f, 1.0f)
        : 0.0f;
}

float UFrontlineDurabilityComponent::ApplyImpact(const float Amount)
{
    if (bDisabled || Amount <= 0.0f)
    {
        return 0.0f;
    }

    float EffectiveAmount = Amount;

    // Aegis projects one non-stacking defensive field over nearby friendly
    // ground units. The effect is a simple game-state modifier, not a shield
    // actor or an additional damage simulation.
    if (AFrontlineUnit* ProtectedUnit = Cast<AFrontlineUnit>(GetOwner());
        IsValid(ProtectedUnit) &&
        ProtectedUnit->IsOperational() &&
        ProtectedUnit->GetMovementDomain() == EFrontlineMovementDomain::Ground &&
        ProtectedUnit->GetUnitRole() != EFrontlineUnitRole::Aegis &&
        GetWorld())
    {
        constexpr float AegisSupportRadius = 1200.0f;
        constexpr float AegisDamageMultiplier = 0.80f;
        const float SupportRadiusSquared = FMath::Square(AegisSupportRadius);

        for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
        {
            const AFrontlineUnit* SupportUnit = *It;
            if (!IsValid(SupportUnit) || !SupportUnit->IsOperational() ||
                SupportUnit->IsFriendly() != ProtectedUnit->IsFriendly() ||
                SupportUnit->GetUnitRole() != EFrontlineUnitRole::Aegis)
            {
                continue;
            }

            if (FVector::DistSquared2D(
                SupportUnit->GetActorLocation(),
                ProtectedUnit->GetActorLocation()) <= SupportRadiusSquared)
            {
                EffectiveAmount *= AegisDamageMultiplier;
                break; // Nearby Aegis fields do not stack.
            }
        }
    }

    if (AFrontlineUnit* ProtectedUnit = Cast<AFrontlineUnit>(GetOwner());
        IsValid(ProtectedUnit) && ProtectedUnit->IsFriendly())
    {
        const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
        const UFrontlineResearchSubsystem* Research =
            GameInstance ? GameInstance->GetSubsystem<UFrontlineResearchSubsystem>() : nullptr;
        if (Research)
        {
            EffectiveAmount *= Research->GetFriendlyDamageTakenMultiplier();
        }
    }

    const float Previous = CurrentIntegrity;
    CurrentIntegrity = FMath::Max(0.0f, CurrentIntegrity - EffectiveAmount);
    const float Applied = Previous - CurrentIntegrity;

    if (CurrentIntegrity <= 0.0f)
    {
        bDisabled = true;
        DisableOwner();
        OnDisabled.Broadcast(GetOwner());
    }

    return Applied;
}

float UFrontlineDurabilityComponent::RestoreIntegrity(const float Amount)
{
    if (bDisabled || Amount <= 0.0f)
    {
        return 0.0f;
    }

    const float Previous = CurrentIntegrity;
    CurrentIntegrity = FMath::Min(MaximumIntegrity, CurrentIntegrity + Amount);
    return CurrentIntegrity - Previous;
}

void UFrontlineDurabilityComponent::RestoreSavedIntegrity(
    const float SavedCurrentIntegrity,
    const float SavedMaximumIntegrity)
{
    MaximumIntegrity = FMath::Max(1.0f, SavedMaximumIntegrity);
    CurrentIntegrity = FMath::Clamp(SavedCurrentIntegrity, 0.0f, MaximumIntegrity);
    bDisabled = CurrentIntegrity <= 0.0f;

    if (bDisabled)
    {
        DisableOwner();
    }
}

void UFrontlineDurabilityComponent::DisableOwner()
{
    AActor* Owner = GetOwner();
    if (!IsValid(Owner))
    {
        return;
    }

    Owner->SetActorEnableCollision(false);
    Owner->SetActorTickEnabled(false);
    Owner->SetActorHiddenInGame(true);
}
