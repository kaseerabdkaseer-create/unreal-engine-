from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "tools" / "blender" / "generate_frontline_assets.py"
IMPORTER = ROOT / "Unreal" / "BuildScripts" / "import_frontline_glb_assets.py"
BLENDER_WORKFLOW = ROOT / ".github" / "workflows" / "frontline-blender-assets.yml"
README = ROOT / "tools" / "blender" / "README.md"


class FrontlineEnvironmentAssetContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generator = GENERATOR.read_text(encoding="utf-8")
        cls.importer = IMPORTER.read_text(encoding="utf-8")
        cls.workflow = BLENDER_WORKFLOW.read_text(encoding="utf-8")
        cls.readme = README.read_text(encoding="utf-8")

    def test_asset_pack_has_64_original_models_and_9_environment_entries(self):
        for name in ("AlloyDeposit", "RoadStraight", "BridgeSpan", "RockyCover", "IndustrialBarrier", "WaterSurface", "AirfieldRunway", "AirfieldApron", "AirTrafficControlTower"):
            self.assertIn(f'("{name}", make_', self.generator)
        self.assertIn("ENVIRONMENT_GENERATORS = [", self.generator)
        self.assertIn('("StrategicSystemsComplex", make_strategic_systems_complex,', self.generator)
        self.assertIn('else "static")', self.generator)
        self.assertIn('len(manifest["assets"]) == 64', self.workflow)
        self.assertIn('if len(records) != 64:', self.importer)
        self.assertIn('len(imported_paths) != 64 or len(preview_paths) != 64', self.importer)
        self.assertIn('"environment": "Environment"', self.importer)

    def test_new_environment_builders_have_distinct_modular_geometry(self):
        expected = {
            "make_road_straight": (
                "RoadStraight_asphalt",
                "RoadStraight_shoulder_left",
                "RoadStraight_center_dash",
                "RoadStraight_drain_grate",
            ),
            "make_bridge_span": (
                "BridgeSpan_deck",
                "BridgeSpan_pier_column",
                "BridgeSpan_railing_post",
                "BridgeSpan_under_truss",
            ),
            "make_rocky_cover": (
                "RockyCover_boulder_%02d",
                "RockyCover_debris_%02d",
                "RockyCover_warning_stake",
            ),
            "make_industrial_barrier": (
                "IndustrialBarrier_concrete_block",
                "IndustrialBarrier_steel_cap",
                "IndustrialBarrier_hazard_face",
                "IndustrialBarrier_reinforcement",
            ),
            "make_water_surface": (
                "WaterSurface_water_body",
                "WaterSurface_wave_ripple_%02d",
                "WaterSurface_sandy_bank",
                "WaterSurface_foam_edge",
                "WaterSurface_end_bank",
            ),
            "make_airfield_runway": (
                "AirfieldRunway_asphalt",
                "AirfieldRunway_center_dash",
                "AirfieldRunway_threshold_bar",
                "AirfieldRunway_edge_light",
            ),
            "make_airfield_apron": (
                "AirfieldApron_concrete_pad",
                "AirfieldApron_stand_side_%02d",
                "AirfieldApron_stand_center_%02d",
                "AirfieldApron_stand_light_%02d",
            ),
            "make_air_traffic_control_tower": (
                "AirTrafficControlTower_glass_control_room",
                "AirTrafficControlTower_roof_canopy",
                "AirTrafficControlTower_radar_dish",
                "AirTrafficControlTower_signal_ring",
            ),
        }
        for function_name, tokens in expected.items():
            start = self.generator.index(f"def {function_name}():")
            next_function = self.generator.find("\ndef ", start + 5)
            block = self.generator[start: next_function if next_function >= 0 else len(self.generator)]
            for token in tokens:
                self.assertIn(token, block, f"{function_name} missing {token}")

    def test_hero_visual_assets_have_the_first_high_detail_mobile_pass(self):
        def function_block(function_name):
            start = self.generator.index(f"def {function_name}(")
            next_function = self.generator.find("\\ndef ", start + 5)
            return self.generator[start: next_function if next_function >= 0 else len(self.generator)]

        self.assertIn("def create_surface_texture(name, color, size=512):", self.generator)
        self.assertIn("create_surface_texture(_material_name, _material_color, 512)", self.generator)
        self.assertIn('"texture_resolution_px": 512', self.generator)
        self.assertIn('== 512', self.workflow)

        checks = {
            "make_workshop": ("Workshop_roof_vent_louvre", "Workshop_bay_bolt", "Workshop_service_pipe"),
            "make_tracks": ("_track_belt", "_roadwheel_rim", "_drive_sprocket"),
            "make_vehicle": ("_front_glacis", "_engine_vent_fin", "_commander_hatch"),
            "make_sentinel": ("Sentinel_sensor_shroud", "Sentinel_optic_guard"),
            "make_wraith": ("Wraith_fan_blade", "Wraith_wing_signal_panel", "Wraith_canopy_sill"),
            "make_rocky_cover": ("Eroded mineral surface", "RockyCover_talus", "subdivisions=3"),
        }
        for function_name, tokens in checks.items():
            block = function_block(function_name)
            for token in tokens:
                self.assertIn(token, block, f"{function_name} missing {token}")

    def test_environment_assets_use_supported_unreal_import_category(self):
        self.assertIn('"environment": "Environment"', self.importer)
        self.assertIn('content_path = f"/Game/FRONTLINE/{category}"', self.importer)
        self.assertIn("One GLB runtime exchange file per model", self.readme)
        self.assertIn("RoadStraight", self.readme)
        self.assertIn("BridgeSpan", self.readme)
        self.assertIn("RockyCover", self.readme)
        self.assertIn("IndustrialBarrier", self.readme)
        self.assertIn("WaterSurface", self.readme)
        self.assertIn("AirfieldRunway", self.readme)
        self.assertIn("AirfieldApron", self.readme)
        self.assertIn("AirTrafficControlTower", self.readme)
        self.assertIn('"water": (0.025, 0.19, 0.28, 1)', self.generator)
        self.assertIn('0.22 if k == "water"', self.generator)

    def test_static_art_does_not_claim_navigation_or_cover_gameplay(self):
        start = self.generator.index('("RoadStraight", make_road_straight')
        env_block = self.generator[start:self.generator.index("\n]", start)]
        self.assertIn('"static"', self.generator)
        self.assertNotIn("collision_enabled", env_block.lower())
        self.assertNotIn("cover_bonus", env_block.lower())


if __name__ == "__main__":
    unittest.main()
