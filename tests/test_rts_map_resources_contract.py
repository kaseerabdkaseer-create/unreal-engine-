from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Unreal" / "Source" / "FRONTLINE"


class RTSMapResourceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game_mode = (SOURCE / "FrontlineGameMode.cpp").read_text(encoding="utf-8")
        cls.game_mode_header = (SOURCE / "FrontlineGameMode.h").read_text(encoding="utf-8")
        cls.deposit_h = (SOURCE / "FrontlineResourceDeposit.h").read_text(encoding="utf-8")
        cls.deposit_cpp = (SOURCE / "FrontlineResourceDeposit.cpp").read_text(encoding="utf-8")

    def test_all_theatres_have_three_relays_and_five_finite_deposits(self):
        self.assertIn("TArray<FVector> RelayCoordinates", self.game_mode)
        self.assertIn("TArray<FVector> DepositCoordinates", self.game_mode)
        self.assertIn("FVector(-202.0f, -145.0f", self.game_mode)
        self.assertIn("FVector(12.0f, -205.0f", self.game_mode)
        self.assertIn("const auto MapWorldPoint = [GodotToUnrealScale, TheatreYaw, TheatreOffset]", self.game_mode)
        self.assertIn("const auto TeamWorldPoint = [GodotToUnrealScale, TheatreYaw]", self.game_mode)
        self.assertIn("for (const FVector& DepositCoordinate : DepositCoordinates)", self.game_mode)
        self.assertIn("Deposits.Add(Deposit)", self.game_mode)
        self.assertIn("SpawnRelay(TEXT(\"Relay_01\"), MapWorldPoint(RelayCoordinates[0]))", self.game_mode)
        self.assertIn("SpawnRelay(TEXT(\"Relay_02\"), MapWorldPoint(RelayCoordinates[1]))", self.game_mode)
        self.assertIn("SpawnRelay(TEXT(\"Relay_03\"), MapWorldPoint(RelayCoordinates[2]))", self.game_mode)

    def test_initial_deposit_stock_matches_godot_source(self):
        self.assertIn("int64 InitialAlloy = 1400", self.game_mode_header)
        self.assertIn("Deposit->ConfigureInitialAlloy(InitialAlloy)", self.game_mode)
        self.assertRegex(self.game_mode, r"SpawnResourceDeposit\(\s*Marker->GetActorTransform\(\),\s*AuthoredMesh,\s*1400\)")
        self.assertIn("SpawnResourceDeposit(DepositTransform, nullptr, 1400)", self.game_mode)
        self.assertIn("void ConfigureInitialAlloy(int64 InInitialAlloy)", self.deposit_h)
        self.assertIn("RemainingAlloy = InitialAlloy", self.deposit_cpp)

    def test_authored_and_legacy_maps_share_one_resource_spawn_path(self):
        self.assertEqual(self.game_mode.count("SpawnActor<AFrontlineResourceDeposit>"), 1)
        self.assertIn("AFrontlineResourceDeposit* AFrontlineGameMode::SpawnResourceDeposit(", self.game_mode)


if __name__ == "__main__":
    unittest.main()
