#include "FrontlineFogSubsystem.h"

#include "FrontlineBuilding.h"
#include "FrontlineCommandDoctrineSubsystem.h"
#include "FrontlineRelayBeacon.h"
#include "FrontlineResearchSubsystem.h"
#include "FrontlineUnit.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"

void UFrontlineFogSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);

    const int32 CellCount = GridWidth * GridWidth;
    VisibleCells.Init(0, CellCount);
    DiscoveredCells.Init(0, CellCount);
    RivalVisibleCells.Init(0, CellCount);
}

TStatId UFrontlineFogSubsystem::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UFrontlineFogSubsystem, STATGROUP_Tickables);
}

void UFrontlineFogSubsystem::Tick(const float DeltaTime)
{
    if (DeltaTime <= 0.0f || !GetWorld())
    {
        return;
    }

    AccumulatedTime += DeltaTime;
    if (AccumulatedTime < UpdateIntervalSeconds)
    {
        return;
    }

    AccumulatedTime = 0.0f;
    RecalculateVisibility();
}

bool UFrontlineFogSubsystem::IsWorldLocationInsideMap(const FVector& WorldLocation) const
{
    return FMath::Abs(WorldLocation.X) <= MapHalfExtent &&
           FMath::Abs(WorldLocation.Y) <= MapHalfExtent;
}

bool UFrontlineFogSubsystem::WorldToCell(const FVector& Location, FIntPoint& OutCell) const
{
    if (!IsWorldLocationInsideMap(Location))
    {
        return false;
    }

    const int32 X = FMath::FloorToInt((Location.X + MapHalfExtent) / GridCellSize);
    const int32 Y = FMath::FloorToInt((Location.Y + MapHalfExtent) / GridCellSize);

    OutCell.X = FMath::Clamp(X, 0, GridWidth - 1);
    OutCell.Y = FMath::Clamp(Y, 0, GridWidth - 1);
    return true;
}

int32 UFrontlineFogSubsystem::GetFlatIndex(const int32 X, const int32 Y) const
{
    return Y * GridWidth + X;
}

bool UFrontlineFogSubsystem::IsWorldLocationVisible(const FVector& WorldLocation) const
{
    FIntPoint Cell;
    if (!WorldToCell(WorldLocation, Cell))
    {
        return false;
    }

    const int32 Index = GetFlatIndex(Cell.X, Cell.Y);
    return VisibleCells.IsValidIndex(Index) && VisibleCells[Index] != 0;
}

bool UFrontlineFogSubsystem::IsWorldLocationVisibleToRival(const FVector& WorldLocation) const
{
    FIntPoint Cell;
    if (!WorldToCell(WorldLocation, Cell))
    {
        return false;
    }

    const int32 Index = GetFlatIndex(Cell.X, Cell.Y);
    return RivalVisibleCells.IsValidIndex(Index) && RivalVisibleCells[Index] != 0;
}

bool UFrontlineFogSubsystem::IsWorldLocationDiscovered(const FVector& WorldLocation) const
{
    FIntPoint Cell;
    if (!WorldToCell(WorldLocation, Cell))
    {
        return false;
    }

    const int32 Index = GetFlatIndex(Cell.X, Cell.Y);
    return DiscoveredCells.IsValidIndex(Index) && DiscoveredCells[Index] != 0;
}

uint8 UFrontlineFogSubsystem::GetCellState(const int32 X, const int32 Y) const
{
    if (X < 0 || Y < 0 || X >= GridWidth || Y >= GridWidth)
    {
        return 0;
    }

    const int32 Index = GetFlatIndex(X, Y);
    if (!VisibleCells.IsValidIndex(Index) || !DiscoveredCells.IsValidIndex(Index))
    {
        return 0;
    }

    return VisibleCells[Index] != 0 ? 2 : (DiscoveredCells[Index] != 0 ? 1 : 0);
}

void UFrontlineFogSubsystem::RestoreDiscoveredCells(
    const TArray<uint8>& SavedCells,
    const int32 SavedGridWidth)
{
    const int32 CellCount = GridWidth * GridWidth;
    DiscoveredCells.Init(0, CellCount);

    if (SavedGridWidth > 0 && SavedCells.Num() == SavedGridWidth * SavedGridWidth)
    {
        if (SavedGridWidth == GridWidth)
        {
            for (int32 Index = 0; Index < CellCount; ++Index)
            {
                DiscoveredCells[Index] = SavedCells[Index] != 0 ? 1 : 0;
            }
        }
        else
        {
            // Preserve legacy explored regions when the theatre grid is resized.
            // Nearest-cell resampling avoids shifting the old square into one corner.
            for (int32 Y = 0; Y < GridWidth; ++Y)
            {
                const int32 SourceY = FMath::Clamp(
                    FMath::FloorToInt((static_cast<float>(Y) + 0.5f) * SavedGridWidth / GridWidth),
                    0,
                    SavedGridWidth - 1);
                for (int32 X = 0; X < GridWidth; ++X)
                {
                    const int32 SourceX = FMath::Clamp(
                        FMath::FloorToInt((static_cast<float>(X) + 0.5f) * SavedGridWidth / GridWidth),
                        0,
                        SavedGridWidth - 1);
                    const int32 SourceIndex = SourceY * SavedGridWidth + SourceX;
                    DiscoveredCells[GetFlatIndex(X, Y)] = SavedCells[SourceIndex] != 0 ? 1 : 0;
                }
            }
        }
    }
    else
    {
        // Defensive fallback for malformed/very old fog payloads.
        const int32 CopyCount = FMath::Min(CellCount, SavedCells.Num());
        for (int32 Index = 0; Index < CopyCount; ++Index)
        {
            DiscoveredCells[Index] = SavedCells[Index] != 0 ? 1 : 0;
        }
    }

    // Current visibility is derived from live friendly units and facilities,
    // never blindly restored from a save file.
    VisibleCells.Init(0, CellCount);
    RivalVisibleCells.Init(0, CellCount);
    AccumulatedTime = UpdateIntervalSeconds;
}

void UFrontlineFogSubsystem::RevealCircle(
    const FVector& WorldLocation,
    const float Radius,
    const bool bForRivalTeam,
    const AActor* Observer,
    const TArray<AActor*>& IgnoredActors)
{
    FIntPoint CenterCell;
    if (!WorldToCell(WorldLocation, CenterCell))
    {
        return;
    }

    const int32 CellRadius = FMath::CeilToInt(Radius / GridCellSize);
    const float RadiusSquared = FMath::Square(Radius);
    TArray<uint8>& TeamVisibleCells = bForRivalTeam ? RivalVisibleCells : VisibleCells;

    FCollisionQueryParams QueryParams(SCENE_QUERY_STAT(FrontlineFogOfWar), false);
    QueryParams.AddIgnoredActor(Observer);
    for (AActor* IgnoredActor : IgnoredActors)
    {
        if (IsValid(IgnoredActor))
        {
            QueryParams.AddIgnoredActor(IgnoredActor);
        }
    }

    for (int32 Y = FMath::Max(0, CenterCell.Y - CellRadius);
         Y <= FMath::Min(GridWidth - 1, CenterCell.Y + CellRadius);
         ++Y)
    {
        for (int32 X = FMath::Max(0, CenterCell.X - CellRadius);
             X <= FMath::Min(GridWidth - 1, CenterCell.X + CellRadius);
             ++X)
        {
            const FVector CellCenter(
                -MapHalfExtent + (static_cast<float>(X) + 0.5f) * GridCellSize,
                -MapHalfExtent + (static_cast<float>(Y) + 0.5f) * GridCellSize,
                WorldLocation.Z);

            if (FVector::DistSquared2D(CellCenter, WorldLocation) <= RadiusSquared)
            {
                const int32 Index = GetFlatIndex(X, Y);
                if (!TeamVisibleCells.IsValidIndex(Index) || TeamVisibleCells[Index] != 0)
                {
                    continue;
                }

                // Check the sensor-to-cell segment against world geometry.
                // Units and Relay actors are ignored so a moving squad does not
                // hide other members; static terrain/structures can block sight.
                const FVector Start = WorldLocation + FVector(0.0f, 0.0f, 120.0f);
                const FVector End = CellCenter + FVector(0.0f, 0.0f, 120.0f);
                FHitResult Hit;
                if (GetWorld() && GetWorld()->LineTraceSingleByChannel(
                    Hit,
                    Start,
                    End,
                    ECC_Visibility,
                    QueryParams))
                {
                    const float TargetCellTolerance = GridCellSize * 0.35f;
                    if (FVector::DistSquared2D(Hit.ImpactPoint, CellCenter) > FMath::Square(TargetCellTolerance))
                    {
                        continue;
                    }
                }

                TeamVisibleCells[Index] = 1;
                if (!bForRivalTeam)
                {
                    DiscoveredCells[Index] = 1;
                }
            }
        }
    }
}

void UFrontlineFogSubsystem::RecalculateVisibility()
{
    VisibleCells.Init(0, GridWidth * GridWidth);
    RivalVisibleCells.Init(0, GridWidth * GridWidth);

    TArray<AActor*> IgnoredActors;
    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        if (IsValid(*It))
        {
            IgnoredActors.Add(*It);
        }
    }
    for (TActorIterator<AFrontlineRelayBeacon> It(GetWorld()); It; ++It)
    {
        if (IsValid(*It))
        {
            IgnoredActors.Add(*It);
        }
    }

    // Each side calculates its own current sensor coverage. Neither team gets
    // live unit contacts simply because those actors exist in the world.
    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        const AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit) || !Unit->IsOperational())
        {
            continue;
        }

        const bool bRivalTeam = !Unit->IsFriendly();
        const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
        const UFrontlineCommandDoctrineSubsystem* Doctrine =
            GameInstance ? GameInstance->GetSubsystem<UFrontlineCommandDoctrineSubsystem>() : nullptr;
        const UFrontlineResearchSubsystem* Research =
            GameInstance ? GameInstance->GetSubsystem<UFrontlineResearchSubsystem>() : nullptr;
        const float DoctrineVisionBonus = !bRivalTeam && Doctrine
            ? Doctrine->GetFriendlyVisionBonus()
            : 0.0f;
        const float ResearchVisionMultiplier = !bRivalTeam && Research
            ? Research->GetFriendlyVisionMultiplier()
            : 1.0f;
        const float VisionRadius = ((Unit->GetUnitRole() == EFrontlineUnitRole::Wraith
            ? 4200.0f
            : Unit->GetUnitRole() == EFrontlineUnitRole::Surveyor
                ? 2400.0f
                : 1750.0f) + DoctrineVisionBonus) * ResearchVisionMultiplier;
        RevealCircle(Unit->GetActorLocation(), VisionRadius, bRivalTeam, Unit, IgnoredActors);
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || !Building->IsOperational())
        {
            continue;
        }

        const bool bRivalTeam = !Building->IsFriendly();
        const float VisionRadius = Building->GetBuildingType() == EFrontlineBuildingType::CommandHub
            ? 3600.0f
            : 1300.0f;
        RevealCircle(Building->GetActorLocation(), VisionRadius, bRivalTeam, Building, IgnoredActors);
    }

    for (TActorIterator<AFrontlineRelayBeacon> It(GetWorld()); It; ++It)
    {
        const AFrontlineRelayBeacon* Relay = *It;
        if (!IsValid(Relay) || Relay->IsContested())
        {
            continue;
        }

        if (Relay->GetOwnerTeam() == EFrontlineRelayOwner::Friendly)
        {
            RevealCircle(Relay->GetActorLocation(), 2100.0f, false, Relay, IgnoredActors);
        }
        else if (Relay->GetOwnerTeam() == EFrontlineRelayOwner::Rival)
        {
            RevealCircle(Relay->GetActorLocation(), 2100.0f, true, Relay, IgnoredActors);
        }
    }

    // Hide opposing mobile units unless a friendly sensor currently sees them.
    // Previously discovered buildings remain marked on the minimap at their
    // last-known static position, but their 3D models stay inside the fog.
    for (TActorIterator<AFrontlineUnit> It(GetWorld()); It; ++It)
    {
        AFrontlineUnit* Unit = *It;
        if (!IsValid(Unit) || Unit->IsFriendly())
        {
            continue;
        }

        Unit->SetActorHiddenInGame(!Unit->IsOperational() || !IsWorldLocationVisible(Unit->GetActorLocation()));
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || Building->IsFriendly())
        {
            continue;
        }

        Building->SetActorHiddenInGame(!Building->IsOperational() || !IsWorldLocationVisible(Building->GetActorLocation()));
    }
}
