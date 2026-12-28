#include "FrontlineCommandDoctrineSubsystem.h"

void UFrontlineCommandDoctrineSubsystem::SetDoctrine(const EFrontlineCommandDoctrine InDoctrine)
{
    const uint8 SafeDoctrine = FMath::Min<uint8>(
        static_cast<uint8>(InDoctrine),
        static_cast<uint8>(EFrontlineCommandDoctrine::BastionEngineering));
    ActiveDoctrine = static_cast<EFrontlineCommandDoctrine>(SafeDoctrine);
}

float UFrontlineCommandDoctrineSubsystem::GetResourceIncomeMultiplier() const
{
    return ActiveDoctrine == EFrontlineCommandDoctrine::AtlasLogistics ? 1.12f : 1.0f;
}

float UFrontlineCommandDoctrineSubsystem::GetBuildingCostMultiplier() const
{
    return ActiveDoctrine == EFrontlineCommandDoctrine::BastionEngineering ? 0.90f : 1.0f;
}

float UFrontlineCommandDoctrineSubsystem::GetFriendlyVisionBonus() const
{
    return ActiveDoctrine == EFrontlineCommandDoctrine::NorthwatchRecon ? 610.0f : 0.0f;
}

FString UFrontlineCommandDoctrineSubsystem::GetDoctrineName() const
{
    switch (ActiveDoctrine)
    {
    case EFrontlineCommandDoctrine::NorthwatchRecon: return TEXT("NORTHWATCH RECON");
    case EFrontlineCommandDoctrine::BastionEngineering: return TEXT("BASTION ENGINEERING");
    case EFrontlineCommandDoctrine::AtlasLogistics:
    default:
        return TEXT("ATLAS LOGISTICS");
    }
}

FString UFrontlineCommandDoctrineSubsystem::GetDoctrineDescription() const
{
    switch (ActiveDoctrine)
    {
    case EFrontlineCommandDoctrine::NorthwatchRecon:
        return TEXT("+610 cm friendly vision radius");
    case EFrontlineCommandDoctrine::BastionEngineering:
        return TEXT("-10% friendly building cost");
    case EFrontlineCommandDoctrine::AtlasLogistics:
    default:
        return TEXT("+12% Alloy and Energy income");
    }
}
