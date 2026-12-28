#include "FrontlineNavigationSubsystem.h"

#include "FrontlineBuilding.h"
#include "FrontlineResourceDeposit.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"

bool UFrontlineNavigationSubsystem::WorldToCell(const FVector& Location, FIntPoint& OutCell) const
{
    if (FMath::Abs(Location.X) > MapHalfExtent || FMath::Abs(Location.Y) > MapHalfExtent)
    {
        return false;
    }

    OutCell.X = FMath::Clamp(FMath::FloorToInt((Location.X + MapHalfExtent) / CellSize), 0, GridWidth - 1);
    OutCell.Y = FMath::Clamp(FMath::FloorToInt((Location.Y + MapHalfExtent) / CellSize), 0, GridWidth - 1);
    return true;
}

FVector UFrontlineNavigationSubsystem::CellToWorld(const FIntPoint& Cell, const float Z) const
{
    return FVector(
        -MapHalfExtent + (static_cast<float>(Cell.X) + 0.5f) * CellSize,
        -MapHalfExtent + (static_cast<float>(Cell.Y) + 0.5f) * CellSize,
        Z);
}

int32 UFrontlineNavigationSubsystem::ToIndex(const int32 X, const int32 Y) const
{
    return Y * GridWidth + X;
}

FIntPoint UFrontlineNavigationSubsystem::FromIndex(const int32 Index) const
{
    return FIntPoint(Index % GridWidth, Index / GridWidth);
}

float UFrontlineNavigationSubsystem::Heuristic(const FIntPoint& A, const FIntPoint& B)
{
    const int32 DX = FMath::Abs(A.X - B.X);
    const int32 DY = FMath::Abs(A.Y - B.Y);
    const int32 Diagonal = FMath::Min(DX, DY);
    const int32 Straight = FMath::Max(DX, DY) - Diagonal;
    return static_cast<float>(Diagonal) * 1.41421356f + static_cast<float>(Straight);
}

void UFrontlineNavigationSubsystem::BuildBlockedCells(
    const AActor* IgnoredActor,
    TSet<int32>& OutBlocked) const
{
    OutBlocked.Reset();
    TSet<int32> WaterCutCells;

    if (!GetWorld())
    {
        return;
    }

    for (TActorIterator<AFrontlineBuilding> It(GetWorld()); It; ++It)
    {
        const AFrontlineBuilding* Building = *It;
        if (!IsValid(Building) || Building == IgnoredActor ||
            Building->IsPlacementPreview() || !Building->IsOperational())
        {
            continue;
        }

        const FVector Center = Building->GetActorLocation();
        const FIntPoint Footprint = Building->GetFootprintCells();
        const float HalfX = static_cast<float>(FMath::Max(1, Footprint.X)) * CellSize * 0.5f + 150.0f;
        const float HalfY = static_cast<float>(FMath::Max(1, Footprint.Y)) * CellSize * 0.5f + 150.0f;
        const float Yaw = FMath::DegreesToRadians(-Building->GetActorRotation().Yaw);
        const float CosYaw = FMath::Cos(Yaw);
        const float SinYaw = FMath::Sin(Yaw);

        FIntPoint CenterCell;
        if (!WorldToCell(Center, CenterCell))
        {
            continue;
        }

        const int32 SearchRadius = FMath::CeilToInt(FMath::Max(HalfX, HalfY) / CellSize) + 2;
        for (int32 Y = FMath::Max(0, CenterCell.Y - SearchRadius);
             Y <= FMath::Min(GridWidth - 1, CenterCell.Y + SearchRadius);
             ++Y)
        {
            for (int32 X = FMath::Max(0, CenterCell.X - SearchRadius);
                 X <= FMath::Min(GridWidth - 1, CenterCell.X + SearchRadius);
                 ++X)
            {
                const FVector CellCenter = CellToWorld(FIntPoint(X, Y), Center.Z);
                const float DX = CellCenter.X - Center.X;
                const float DY = CellCenter.Y - Center.Y;
                const float LocalX = DX * CosYaw - DY * SinYaw;
                const float LocalY = DX * SinYaw + DY * CosYaw;

                if (FMath::Abs(LocalX) <= HalfX && FMath::Abs(LocalY) <= HalfY)
                {
                    OutBlocked.Add(ToIndex(X, Y));
                }
            }
        }
    }

    for (TActorIterator<AFrontlineResourceDeposit> It(GetWorld()); It; ++It)
    {
        const AFrontlineResourceDeposit* Deposit = *It;
        if (!IsValid(Deposit))
        {
            continue;
        }

        FIntPoint CenterCell;
        if (!WorldToCell(Deposit->GetActorLocation(), CenterCell))
        {
            continue;
        }

        // Deposits remain interactable from the perimeter, but units cannot
        // path directly through the resource field.
        for (int32 Y = FMath::Max(0, CenterCell.Y - 1); Y <= FMath::Min(GridWidth - 1, CenterCell.Y + 1); ++Y)
        {
            for (int32 X = FMath::Max(0, CenterCell.X - 1); X <= FMath::Min(GridWidth - 1, CenterCell.X + 1); ++X)
            {
                OutBlocked.Add(ToIndex(X, Y));
            }
        }
    }

    // Authored static theatre obstacles can opt into A* blocking with the
    // FRONTLINE_NavBlocker actor tag. Evaluate transformed mesh bounds so
    // rotated ridges/barriers close the right cells rather than their full
    // world-aligned bounding rectangle.
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        const AStaticMeshActor* Blocker = *It;
        if (!IsValid(Blocker) || Blocker == IgnoredActor ||
            !Blocker->ActorHasTag(FName(TEXT("FRONTLINE_NavBlocker"))))
        {
            continue;
        }
        const bool bWaterCutBlocker = Blocker->ActorHasTag(FName(TEXT("FRONTLINE_WaterBlocker")));

        const UStaticMeshComponent* MeshComponent = Blocker->GetStaticMeshComponent();
        const UStaticMesh* StaticMesh = MeshComponent ? MeshComponent->GetStaticMesh() : nullptr;
        if (!IsValid(StaticMesh))
        {
            continue;
        }

        const FBox LocalBounds = StaticMesh->GetBoundingBox();
        const FBox WorldBounds = Blocker->GetComponentsBoundingBox(true, true);
        if (!WorldBounds.IsValid || !LocalBounds.IsValid)
        {
            continue;
        }

        const int32 MinX = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Min.X + MapHalfExtent) / CellSize), 0, GridWidth - 1);
        const int32 MaxX = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Max.X + MapHalfExtent) / CellSize), 0, GridWidth - 1);
        const int32 MinY = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Min.Y + MapHalfExtent) / CellSize), 0, GridWidth - 1);
        const int32 MaxY = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Max.Y + MapHalfExtent) / CellSize), 0, GridWidth - 1);

        const FTransform MeshTransform = MeshComponent->GetComponentTransform();
        const float ProbeZ = MeshComponent->GetComponentLocation().Z;
        for (int32 Y = MinY; Y <= MaxY; ++Y)
        {
            for (int32 X = MinX; X <= MaxX; ++X)
            {
                const FVector CellCenter = CellToWorld(FIntPoint(X, Y), ProbeZ);
                const FVector LocalCell = MeshTransform.InverseTransformPosition(
                    FVector(CellCenter.X, CellCenter.Y, ProbeZ));
                const bool bInsideLocalFootprint =
                    LocalCell.X >= LocalBounds.Min.X && LocalCell.X <= LocalBounds.Max.X &&
                    LocalCell.Y >= LocalBounds.Min.Y && LocalCell.Y <= LocalBounds.Max.Y;
                if (bInsideLocalFootprint)
                {
                    const int32 BlockedIndex = ToIndex(X, Y);
                    OutBlocked.Add(BlockedIndex);
                    if (bWaterCutBlocker)
                    {
                        WaterCutCells.Add(BlockedIndex);
                    }
                }
            }
        }
    }

    // A bridge or authored traversal span can open only its own transformed
    // footprint through a tagged blocker (for example a river bed). It does
    // not unblock surrounding terrain or unrelated building/resource cells.
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        const AStaticMeshActor* PassableSpan = *It;
        if (!IsValid(PassableSpan) || PassableSpan == IgnoredActor ||
            !PassableSpan->ActorHasTag(FName(TEXT("FRONTLINE_NavPassable"))))
        {
            continue;
        }

        const UStaticMeshComponent* MeshComponent = PassableSpan->GetStaticMeshComponent();
        const UStaticMesh* StaticMesh = MeshComponent ? MeshComponent->GetStaticMesh() : nullptr;
        if (!IsValid(StaticMesh))
        {
            continue;
        }

        const FBox LocalBounds = StaticMesh->GetBoundingBox();
        const FBox WorldBounds = PassableSpan->GetComponentsBoundingBox(true, true);
        if (!WorldBounds.IsValid || !LocalBounds.IsValid)
        {
            continue;
        }

        const int32 MinX = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Min.X + MapHalfExtent) / CellSize), 0, GridWidth - 1);
        const int32 MaxX = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Max.X + MapHalfExtent) / CellSize), 0, GridWidth - 1);
        const int32 MinY = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Min.Y + MapHalfExtent) / CellSize), 0, GridWidth - 1);
        const int32 MaxY = FMath::Clamp(
            FMath::FloorToInt((WorldBounds.Max.Y + MapHalfExtent) / CellSize), 0, GridWidth - 1);

        const FTransform MeshTransform = MeshComponent->GetComponentTransform();
        const float ProbeZ = MeshComponent->GetComponentLocation().Z;
        for (int32 Y = MinY; Y <= MaxY; ++Y)
        {
            for (int32 X = MinX; X <= MaxX; ++X)
            {
                const FVector CellCenter = CellToWorld(FIntPoint(X, Y), ProbeZ);
                const FVector LocalCell = MeshTransform.InverseTransformPosition(
                    FVector(CellCenter.X, CellCenter.Y, ProbeZ));
                const bool bInsideLocalFootprint =
                    LocalCell.X >= LocalBounds.Min.X && LocalCell.X <= LocalBounds.Max.X &&
                    LocalCell.Y >= LocalBounds.Min.Y && LocalCell.Y <= LocalBounds.Max.Y;
                if (bInsideLocalFootprint)
                {
                    const int32 PassableIndex = ToIndex(X, Y);
                    // A passable bridge may only clear a water-cut cell. It
                    // must not erase a ridge, rock, building or resource block
                    // that happens to overlap the bridge footprint.
                    if (WaterCutCells.Remove(PassableIndex) > 0)
                    {
                        OutBlocked.Remove(PassableIndex);
                    }
                }
            }
        }
    }
}

bool UFrontlineNavigationSubsystem::FindNearestWalkable(
    const FIntPoint& DesiredCell,
    const TSet<int32>& Blocked,
    FIntPoint& OutCell) const
{
    for (int32 Radius = 0; Radius <= 8; ++Radius)
    {
        float BestDistanceSquared = TNumericLimits<float>::Max();
        bool bFound = false;

        for (int32 Y = FMath::Max(0, DesiredCell.Y - Radius);
             Y <= FMath::Min(GridWidth - 1, DesiredCell.Y + Radius);
             ++Y)
        {
            for (int32 X = FMath::Max(0, DesiredCell.X - Radius);
                 X <= FMath::Min(GridWidth - 1, DesiredCell.X + Radius);
                 ++X)
            {
                if (FMath::Max(FMath::Abs(X - DesiredCell.X), FMath::Abs(Y - DesiredCell.Y)) != Radius)
                {
                    continue;
                }

                const int32 Index = ToIndex(X, Y);
                if (Blocked.Contains(Index))
                {
                    continue;
                }

                const float DX = static_cast<float>(X - DesiredCell.X);
                const float DY = static_cast<float>(Y - DesiredCell.Y);
                const float DistanceSquared = DX * DX + DY * DY;
                if (DistanceSquared < BestDistanceSquared)
                {
                    BestDistanceSquared = DistanceSquared;
                    OutCell = FIntPoint(X, Y);
                    bFound = true;
                }
            }
        }

        if (bFound)
        {
            return true;
        }
    }

    return false;
}

bool UFrontlineNavigationSubsystem::IsLocationWalkable(
    const FVector& WorldLocation,
    const AActor* IgnoredActor) const
{
    FIntPoint Cell;
    if (!WorldToCell(WorldLocation, Cell))
    {
        return false;
    }

    TSet<int32> Blocked;
    BuildBlockedCells(IgnoredActor, Blocked);
    return !Blocked.Contains(ToIndex(Cell.X, Cell.Y));
}

bool UFrontlineNavigationSubsystem::FindPath(
    const FVector& StartLocation,
    const FVector& GoalLocation,
    TArray<FVector>& OutPath,
    const AActor* IgnoredActor) const
{
    OutPath.Reset();

    FIntPoint StartCell;
    FIntPoint GoalCell;
    if (!WorldToCell(StartLocation, StartCell) || !WorldToCell(GoalLocation, GoalCell))
    {
        return false;
    }

    TSet<int32> Blocked;
    BuildBlockedCells(IgnoredActor, Blocked);

    const FIntPoint RequestedStartCell = StartCell;
    if (Blocked.Contains(ToIndex(StartCell.X, StartCell.Y)) &&
        !FindNearestWalkable(RequestedStartCell, Blocked, StartCell))
    {
        return false;
    }

    const FIntPoint RequestedGoalCell = GoalCell;
    const bool bGoalCellAdjusted = Blocked.Contains(ToIndex(GoalCell.X, GoalCell.Y));
    if (bGoalCellAdjusted && !FindNearestWalkable(RequestedGoalCell, Blocked, GoalCell))
    {
        return false;
    }

    const int32 CellCount = GridWidth * GridWidth;
    const int32 StartIndex = ToIndex(StartCell.X, StartCell.Y);
    const int32 GoalIndex = ToIndex(GoalCell.X, GoalCell.Y);

    TArray<float> GScore;
    GScore.Init(TNumericLimits<float>::Max(), CellCount);
    TArray<int32> Parent;
    Parent.Init(INDEX_NONE, CellCount);
    TArray<uint8> Closed;
    Closed.Init(0, CellCount);
    TArray<int32> Open;
    Open.Add(StartIndex);
    GScore[StartIndex] = 0.0f;

    static const FIntPoint Directions[8] = {
        FIntPoint(1, 0), FIntPoint(-1, 0),
        FIntPoint(0, 1), FIntPoint(0, -1),
        FIntPoint(1, 1), FIntPoint(1, -1),
        FIntPoint(-1, 1), FIntPoint(-1, -1)
    };

    bool bReachedGoal = false;
    int32 Iterations = 0;
    const int32 MaximumIterations = CellCount;

    while (!Open.IsEmpty() && Iterations++ < MaximumIterations)
    {
        int32 BestOpenIndex = 0;
        float BestScore = TNumericLimits<float>::Max();

        for (int32 OpenIndex = 0; OpenIndex < Open.Num(); ++OpenIndex)
        {
            const int32 CandidateIndex = Open[OpenIndex];
            const float CandidateScore = GScore[CandidateIndex] +
                Heuristic(FromIndex(CandidateIndex), GoalCell);
            if (CandidateScore < BestScore)
            {
                BestScore = CandidateScore;
                BestOpenIndex = OpenIndex;
            }
        }

        const int32 CurrentIndex = Open[BestOpenIndex];
        Open.RemoveAtSwap(BestOpenIndex);

        if (CurrentIndex == GoalIndex)
        {
            bReachedGoal = true;
            break;
        }

        if (Closed[CurrentIndex] != 0)
        {
            continue;
        }
        Closed[CurrentIndex] = 1;

        const FIntPoint CurrentCell = FromIndex(CurrentIndex);
        for (const FIntPoint& Direction : Directions)
        {
            const int32 NX = CurrentCell.X + Direction.X;
            const int32 NY = CurrentCell.Y + Direction.Y;
            if (NX < 0 || NY < 0 || NX >= GridWidth || NY >= GridWidth)
            {
                continue;
            }

            const int32 NextIndex = ToIndex(NX, NY);
            if (Blocked.Contains(NextIndex) || Closed[NextIndex] != 0)
            {
                continue;
            }

            // Do not cut a diagonal corner between two blocked orthogonal cells.
            if (Direction.X != 0 && Direction.Y != 0)
            {
                const int32 HorizontalIndex = ToIndex(CurrentCell.X + Direction.X, CurrentCell.Y);
                const int32 VerticalIndex = ToIndex(CurrentCell.X, CurrentCell.Y + Direction.Y);
                if (Blocked.Contains(HorizontalIndex) || Blocked.Contains(VerticalIndex))
                {
                    continue;
                }
            }

            const float StepCost = Direction.X != 0 && Direction.Y != 0 ? 1.41421356f : 1.0f;
            const float TentativeG = GScore[CurrentIndex] + StepCost;
            if (TentativeG < GScore[NextIndex])
            {
                GScore[NextIndex] = TentativeG;
                Parent[NextIndex] = CurrentIndex;
                if (!Open.Contains(NextIndex))
                {
                    Open.Add(NextIndex);
                }
            }
        }
    }

    if (!bReachedGoal)
    {
        return false;
    }

    TArray<int32> ReversePath;
    int32 Current = GoalIndex;
    while (Current != INDEX_NONE && Current != StartIndex)
    {
        ReversePath.Add(Current);
        Current = Parent[Current];
    }

    if (Current != StartIndex)
    {
        return false;
    }

    OutPath.Reserve(ReversePath.Num());
    for (int32 Index = ReversePath.Num() - 1; Index >= 0; --Index)
    {
        OutPath.Add(CellToWorld(FromIndex(ReversePath[Index]), StartLocation.Z));
    }

    // Retain the exact requested endpoint only when the original target cell
    // was walkable. Deposit/building targets are approached from a safe edge.
    if (!bGoalCellAdjusted && !Blocked.Contains(ToIndex(GoalCell.X, GoalCell.Y)))
    {
        OutPath.Add(FVector(GoalLocation.X, GoalLocation.Y, StartLocation.Z));
    }

    return !OutPath.IsEmpty();
}
