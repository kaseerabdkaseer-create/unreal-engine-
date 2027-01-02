from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"

game_mode = (SOURCE / "FrontlineGameMode.cpp").read_text(encoding="utf-8")
game_mode_header = (SOURCE / "FrontlineGameMode.h").read_text(encoding="utf-8")
building_cpp = (SOURCE / "FrontlineBuilding.cpp").read_text(encoding="utf-8")
building_h = (SOURCE / "FrontlineBuilding.h").read_text(encoding="utf-8")
deposit_cpp = (SOURCE / "FrontlineResourceDeposit.cpp").read_text(encoding="utf-8")
deposit_h = (SOURCE / "FrontlineResourceDeposit.h").read_text(encoding="utf-8")


def require(text: str, token: str, message: str) -> None:
    assert token in text, message


# Authored-map detection and safe player-start placement.
for token in (
    '#include "EngineUtils.h"',
    '#include "Engine/StaticMeshActor.h"',
    '#include "GameFramework/PlayerStart.h"',
    "PrepareAuthoredMapPlayerStart();",
    "void AFrontlineGameMode::PrepareAuthoredMapPlayerStart()",
    "SM_Template_Map_Floor",
    "FloorTopZ = BoundsOrigin.Z + BoundsExtent.Z;",
    "FloorTopZ + 100.0f - PlayerLocation.Z",
):
    require(game_mode, token, f"Authored-map floor/PlayerStart contract missing: {token}")
require(game_mode_header, "void PrepareAuthoredMapPlayerStart();", "PlayerStart helper declaration missing")

# Map scale must be measured and reported, never silently assumed.
for token in (
    "FloorWidthXMetres",
    "FloorWidthYMetres",
    "BaseSeparationMetres",
    "Authored map measurements: floor",
    "900 m floor width and 410 m base separation",
):
    require(game_mode, token, f"Authored-map scale diagnostic missing: {token}")

# The spawn path must align each gameplay actor using its actual world bounds,
# not a guessed pivot offset or the marker actor's raw Z.
for token in (
    "const auto AlignActorBottomToFloor = [FloorTopZ](AActor* Actor)",
    "Actor->GetActorBounds(false, false, BoundsOrigin, BoundsExtent);",
    "const float CurrentBottomZ = BoundsOrigin.Z - BoundsExtent.Z;",
    "const float VerticalCorrection = FloorTopZ - CurrentBottomZ;",
    "Actor->AddActorWorldOffset(",
):
    require(game_mode, token, f"Bounds-based grounding contract missing: {token}")
for token in (
    "AlignActorBottomToFloor(Building);",
    "AlignActorBottomToFloor(Deposit);",
    "AlignActorBottomToFloor(Relay);",
    "AlignActorBottomToFloor(Unit);",
):
    require(game_mode, token, f"Spawned actor is not grounded: {token}")

# Source marker visuals must not be hidden until both bases, every resource,
# all three Relays and the required starting units have spawned successfully.
require(game_mode, "if (Deposits.Num() != ResourceMarkers.Num())", "Partial resource spawn guard missing")
require(game_mode, "if (Relays.Num() != 3)", "Three-Relay spawn guard missing")
require(game_mode, "if (!IsValid(FriendlySurveyorBase) ||", "Required starting-unit spawn guard missing")
hide_index = game_mode.index("PlayerMarker->SetActorEnableCollision(false);")
units_guard_index = game_mode.index("if (!IsValid(FriendlySurveyorBase) ||")
relays_guard_index = game_mode.index("if (Relays.Num() != 3)")
assert hide_index > units_guard_index > relays_guard_index, (
    "Authored markers are hidden before all required gameplay actors have passed their spawn guards"
)

# Failure paths must clean up temporary actors and preserve the source markers.
for token in (
    "FriendlyHub->Destroy();",
    "RivalHub->Destroy();",
    "temporary gameplay actors were removed",
    "authored markers were preserved",
):
    require(game_mode, token, f"Spawn failure cleanup contract missing: {token}")

# Exact authored mesh injection APIs must exist in both declaration and implementation.
require(building_h, "void SetAuthoredStaticMesh(UStaticMesh* InMesh);", "Building mesh API declaration missing")
require(building_cpp, "void AFrontlineBuilding::SetAuthoredStaticMesh(UStaticMesh* InMesh)", "Building mesh API implementation missing")
require(building_cpp, "VisualMesh->SetRelativeScale3D(FVector::OneVector);", "Building authored mesh transform reset missing")
require(deposit_h, "void SetAuthoredStaticMesh(UStaticMesh* InMesh);", "Resource mesh API declaration missing")
require(deposit_cpp, "void AFrontlineResourceDeposit::SetAuthoredStaticMesh(UStaticMesh* InMesh)", "Resource mesh API implementation missing")
require(deposit_cpp, "DepositMesh->SetRelativeScale3D(FVector::OneVector);", "Resource authored mesh transform reset missing")

# Catch the earlier class of typo where a PlayerStart variable was referenced
# without a declaration in its local block.
assert game_mode.count("GroundedStartLocation") == 2, (
    "GroundedStartLocation must have exactly one declaration and one use"
)
assert "PlayerStart->SetActorLocationAndRotation(\n                GroundedStartLocation" in game_mode

print("PASS: FRONTLINE authored-map spawn contract")
