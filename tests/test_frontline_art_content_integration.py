#!/usr/bin/env python3
"""Source-level consistency tests for the FRONTLINE 64-asset art pipeline.

These tests do not replace Blender generation, Unreal import, Editor rendering,
or Android device acceptance. They catch registry/path drift before those gates.
"""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "tools" / "blender" / "generate_frontline_assets.py"
BUILDING_CPP = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineBuilding.cpp"
UNIT_CPP = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineUnit.cpp"
UNIT_HEADER = ROOT / "Unreal" / "Source" / "FRONTLINE" / "FrontlineUnit.h"
IMPORTER = ROOT / "Unreal" / "BuildScripts" / "import_frontline_glb_assets.py"
LOCAL_IMPORT_RUNNER = ROOT / "Unreal" / "BuildScripts" / "Import-FrontlineAssets.ps1"
BLENDER_WORKFLOW = ROOT / ".github" / "workflows" / "frontline-blender-assets.yml"
EDITOR_WORKFLOW = ROOT / ".github" / "workflows" / "frontline-editor-cloud-build.yml"
ANDROID_WORKFLOW = ROOT / ".github" / "workflows" / "frontline-android-build.yml"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def registry_names(tree: ast.AST, registry_name: str) -> list[str]:
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if not any(isinstance(target, ast.Name) and target.id == registry_name for target in node.targets):
            continue
        if not isinstance(node.value, ast.List):
            raise AssertionError(f"{registry_name} must be a literal list")
        names = []
        for entry in node.value.elts:
            if not isinstance(entry, ast.Tuple) or not entry.elts:
                raise AssertionError(f"Unexpected {registry_name} entry: {ast.dump(entry)}")
            first = entry.elts[0]
            if not isinstance(first, ast.Constant) or not isinstance(first.value, str):
                raise AssertionError(f"{registry_name} entries must begin with a fixed asset name")
            names.append(first.value)
        return names
    raise AssertionError(f"Missing registry {registry_name}")


def literal_assignment(tree: ast.AST, assignment_name: str):
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(target, ast.Name) and target.id == assignment_name for target in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError(f"Missing literal assignment {assignment_name}")


def function_source(source: str, tree: ast.AST, function_name: str) -> str:
    lines = source.splitlines()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == function_name:
            return "\n".join(lines[node.lineno - 1:node.end_lineno])
    raise AssertionError(f"Missing generator function {function_name}")


class FrontlineArtContentIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generator = read(GENERATOR)
        cls.tree = ast.parse(cls.generator, filename=str(GENERATOR))
        cls.building_cpp = read(BUILDING_CPP)
        cls.unit_cpp = read(UNIT_CPP)
        cls.unit_header = read(UNIT_HEADER)
        cls.importer = read(IMPORTER)
        cls.local_import_runner = read(LOCAL_IMPORT_RUNNER)
        cls.workflow = read(BLENDER_WORKFLOW)
        cls.editor_workflow = read(EDITOR_WORKFLOW)
        cls.android_workflow = read(ANDROID_WORKFLOW)

    def test_asset_registry_is_47_building_meshes_8_units_9_environment(self):
        buildings = registry_names(self.tree, "BUILDING_GENERATORS")
        vehicles = registry_names(self.tree, "VEHICLE_GENERATORS")
        environment = registry_names(self.tree, "ENVIRONMENT_GENERATORS")

        self.assertEqual(len(buildings), 47)
        self.assertEqual(len(vehicles), 8)
        self.assertEqual(len(environment), 9)
        self.assertEqual(len(set(buildings + vehicles + environment)), 64)
        self.assertEqual(set(buildings), {
            "CommandHub", "Workshop", "Generator", "Extractor", "RelayBeacon", "Bastion", "ResearchLab", "Hangar", "Warehouse", "TradeExchange", "StrategicSystemsComplex", "OperationsCenter", "Refinery", "ResourceSilo", "AirfieldControlTower", "RepairDepot", "ForwardOutpost", "HeavyFabricator", "PrecisionAssemblyHall", "MaterialsFoundry", "PowerSubstation", "GridControlPlant", "ReinforcedWarehouse", "AutomatedServiceWorks", "InfrastructureBureau", "HeavyTransportDepot", "IndustrialResearchAnnex", "DispatchCenter", "ForwardSupplyDepot", "TransitHub", "MobileWorkshopStation", "CargoTerminal", "RouteCoordinationCenter", "FieldEngineeringBase", "SupplyRelayStation", "ExpansionCommandPost", "LogisticsPlanningOffice", "AdvancedResearchCenter", "DataCenter", "SensorArray", "CommunicationsAmplifier", "SimulationCenter", "MaterialsLab", "SignalAnalysisLab", "RemoteSurveyStation", "ExperimentalSystemsLab", "CommandArchive"
        })
        self.assertEqual(set(vehicles), {
            "Surveyor", "Engineer", "Sentinel", "Bulwark",
            "Aegis", "Vanguard", "Skyguard", "Wraith"
        })
        self.assertEqual(set(environment), {
            "AlloyDeposit", "RoadStraight", "BridgeSpan", "RockyCover",
            "IndustrialBarrier", "WaterSurface", "AirfieldRunway",
            "AirfieldApron", "AirTrafficControlTower"
        })

    def test_every_building_has_a_matching_unreal_static_mesh_reference(self):
        building_types = {
            "CommandHub": "CommandHub",
            "Workshop": "Workshop",
            "Generator": "Generator",
            "Extractor": "Extractor",
            "RelayBeacon": "RelayBeacon",
            "Bastion": "Bastion",
            "ResearchLab": "ResearchLab",
            "Hangar": "Hangar",
            "Warehouse": "Warehouse",
            "TradeExchange": "TradeExchange",
            "StrategicSystemsComplex": "StrategicSystemsComplex",
        }
        for asset_name, enum_name in building_types.items():
            self.assertIn(
                f"/Game/FRONTLINE/Buildings/SM_{asset_name}.SM_{asset_name}",
                self.building_cpp,
                f"Missing Unreal asset path for {asset_name}"
            )
            self.assertRegex(
                self.building_cpp,
                rf"BuildingVisuals\.Add\(EFrontlineBuildingType::{enum_name},\s*\w+Asset\.Object\)",
                f"Missing runtime visual mapping for {asset_name}"
            )


    def test_profiled_facilities_have_unique_function_led_silhouette_signatures(self):
        profiles = literal_assignment(self.tree, "FACILITY_PROFILES")
        signatures = literal_assignment(self.tree, "FACILITY_VISUAL_SIGNATURES")

        self.assertEqual(len(profiles), 36)
        self.assertEqual(set(signatures), set(profiles))
        self.assertEqual(len(signatures), 36)
        self.assertEqual(len(set(signatures.values())), 36)

        signature_builder = function_source(
            self.generator, self.tree, "apply_facility_visual_signature"
        )
        for signature in signatures.values():
            self.assertIn(f'"{signature}"', signature_builder)

        facility_builder = function_source(
            self.generator, self.tree, "make_profiled_facility"
        )
        self.assertIn("apply_facility_visual_signature(", facility_builder)
        self.assertIn(
            '"visual_signature": FACILITY_VISUAL_SIGNATURES.get(name, "bespoke_" + name)',
            self.generator
        )

        duplicate_profile_groups = {}
        for name, profile in profiles.items():
            duplicate_profile_groups.setdefault((profile[0], profile[1]), []).append(name)
        for group in duplicate_profile_groups.values():
            if len(group) > 1:
                self.assertEqual(
                    len({signatures[name] for name in group}),
                    len(group),
                    f"Repeated base profile lacks distinct signatures: {group}"
                )

    def test_exposed_silhouette_boosts_exist_for_generic_hall_buildings(self):
        boost = function_source(
            self.generator, self.tree, "apply_facility_silhouette_boost"
        )
        expected = {
            "Refinery": ("silhouette_distillation_column", "silhouette_pipe_bridge"),
            "MaterialsFoundry": ("silhouette_furnace_stack", "silhouette_furnace_lip"),
            "DataCenter": ("silhouette_cooling_tower", "silhouette_fan_cap"),
            "RepairDepot": ("silhouette_repair_gantry_header", "silhouette_service_pad"),
            "ForwardSupplyDepot": ("silhouette_loading_canopy", "silhouette_supply_container"),
            "HeavyTransportDepot": ("silhouette_freight_rack_post", "silhouette_freight_hoist"),
            "InfrastructureBureau": ("silhouette_bureau_tower_tier", "silhouette_bureau_upright"),
            "LogisticsPlanningOffice": ("silhouette_planning_bridge_deck", "silhouette_route_beacon"),
            "ReinforcedWarehouse": ("silhouette_armour_buttress", "silhouette_armoured_gate_header"),
            "MobileWorkshopStation": ("silhouette_mobile_service_module", "silhouette_mobile_workshop_crane"),
            "TransitHub": ("silhouette_transit_portal_header", "silhouette_transit_dock_pad"),
        }
        for building, tokens in expected.items():
            self.assertIn(f'name == "{building}"', boost, f"{building} needs an exposed silhouette branch")
            for token in tokens:
                self.assertIn(token, boost, f"{building} is missing visible silhouette geometry: {token}")
        self.assertIn("apply_facility_silhouette_boost(", self.generator)

    def test_strategic_systems_complex_is_staged_as_an_original_building_asset(self):
        block = function_source(self.generator, self.tree, "make_strategic_systems_complex")
        for token in (
            "StrategicSystemsComplex_control_hall",
            "StrategicSystemsComplex_signal_ring",
            "StrategicSystemsComplex_pylon_body",
            "StrategicSystemsComplex_conduit",
        ):
            self.assertIn(token, block)
        self.assertIn(
            '("StrategicSystemsComplex", make_strategic_systems_complex,',
            self.generator
        )
        self.assertIn('"building": "Buildings"', self.importer)

    def test_every_unit_has_a_matching_unreal_static_mesh_reference(self):
        roles = {
            "Surveyor": "Surveyor",
            "Engineer": "Engineer",
            "Sentinel": "Sentinel",
            "Bulwark": "Bulwark",
            "Aegis": "Aegis",
            "Vanguard": "Vanguard",
            "Skyguard": "Skyguard",
            "Wraith": "Wraith",
        }
        for asset_name, enum_name in roles.items():
            self.assertIn(
                f"/Game/FRONTLINE/Vehicles/SM_{asset_name}.SM_{asset_name}",
                self.unit_cpp,
                f"Missing Unreal asset path for {asset_name}"
            )
            self.assertRegex(
                self.unit_cpp,
                rf"UnitVisuals\.Add\(EFrontlineUnitRole::{enum_name},\s*\w+Asset\.Object\)",
                f"Missing runtime visual mapping for {asset_name}"
            )
        self.assertIn("EFrontlineMovementDomain::Air", self.unit_cpp)
        self.assertRegex(
            self.unit_cpp,
            r"SetMovementDomain\(InRole\s*==\s*EFrontlineUnitRole::Wraith"
        )

    def test_wraith_generator_is_an_aircraft_not_a_ground_vehicle(self):
        block = function_source(self.generator, self.tree, "make_wraith")
        self.assertNotIn("make_vehicle(", block)
        for required in (
            "Wraith_central_fuselage",
            "Wraith_main_wing_left",
            "Wraith_cockpit_glass",
            "Wraith_vtol_nacelle",
            "Wraith_fan_blade",
            "Wraith_landing_skid",
        ):
            self.assertIn(required, block)
        self.assertIn('"movement_domain": "air"', self.generator)

    def test_initial_hero_art_pass_is_locked_by_source_contract(self):
        self.assertIn("def create_surface_texture(name, color, size=512):", self.generator)
        self.assertIn("create_surface_texture(_material_name, _material_color, 512)", self.generator)
        self.assertIn('"texture_resolution_px": 512', self.generator)

        checks = {
            "make_workshop": ("Workshop_roof_vent_louvre", "Workshop_bay_bolt", "Workshop_service_pipe"),
            "make_tracks": ("_track_belt", "_roadwheel_rim", "_drive_sprocket"),
            "make_vehicle": ("_front_glacis", "_engine_vent_fin", "_commander_hatch"),
            "make_sentinel": ("Sentinel_sensor_shroud", "Sentinel_optic_guard"),
            "make_wraith": ("Wraith_fan_blade", "Wraith_wing_signal_panel", "Wraith_canopy_sill"),
            "make_rocky_cover": ("Eroded mineral surface", "RockyCover_talus", "subdivisions=3"),
        }
        for function_name, tokens in checks.items():
            block = function_source(self.generator, self.tree, function_name)
            for token in tokens:
                self.assertIn(token, block, f"{function_name} missing {token}")

    def test_interchange_importer_and_pipeline_require_all_64_assets(self):
        self.assertIn('if len(records) != 64:', self.importer)
        self.assertIn('len(imported_paths) != 64 or len(preview_paths) != 64', self.importer)
        self.assertIn('"environment": "Environment"', self.importer)
        self.assertIn('entry.get("texture_resolution_px") == 512', self.workflow)
        self.assertIn('len(manifest["assets"]) == 64', self.workflow)
        self.assertIn('name: frontline-original-blender-assets', self.workflow)

    def test_interchange_importer_accepts_both_original_and_lightweight_manifests(self):
        for token in (
            "asset-manifest.json",
            "preview-manifest.json",
            'record["file"] = record.get("file") or record.get("glb")',
            "EXPECTED_COUNTS = {",
            '"building": 47',
            '"vehicle": 8',
            '"environment": 9',
            "resolve_asset_path",
        ):
            self.assertIn(token, self.importer)

    def test_local_windows_import_runner_is_safe_and_verifies_completion(self):
        for token in (
            "UnrealEditor-Cmd.exe",
            "FRONTLINE_ASSET_ROOT",
            "FRONTLINE_GLTF_IMPORT=PASS",
            "FRONTLINE_IMPORT_COUNT=64",
            "FRONTLINE_PREVIEW_COUNT=64",
            "Close Unreal Editor",
            "preview-manifest.json",
            "FRONTLINE_LOCAL_IMPORT=PASS",
        ):
            self.assertIn(token, self.local_import_runner)

    def test_unreal_editor_and_android_workflows_share_the_64_asset_contract(self):
        # The Editor workflow defaults to the verified Run311 artifact, but allows
        # an explicit newer successful art-pipeline run at manual dispatch.
        self.assertIn("inputs.asset_run_id || '52937976742'", self.editor_workflow)
        self.assertIn("default: false", self.editor_workflow)
        self.assertIn("import_approved_assets", self.editor_workflow)
        self.assertEqual(
            self.editor_workflow.count("inputs.import_approved_assets == true"),
            4,
            "Download, manifest verification, import and artifact persistence must all require explicit asset approval."
        )
        self.assertIn('len(manifest.get("assets", [])) == 64', self.editor_workflow)
        self.assertIn('get("type") == "building") == 47', self.editor_workflow)
        self.assertIn('get("type") == "vehicle") == 8', self.editor_workflow)
        self.assertIn('get("type") == "environment") == 9', self.editor_workflow)
        self.assertIn("FRONTLINE_IMPORT_COUNT=64", self.editor_workflow)
        self.assertIn("FRONTLINE_PREVIEW_COUNT=64", self.editor_workflow)
        self.assertIn("frontline-unreal-imported-content-64", self.editor_workflow)

        self.assertIn("frontline-unreal-imported-content-64", self.android_workflow)
        self.assertIn('test "$MESHES" -eq 64', self.android_workflow)
        self.assertIn('test "$PREVIEWS" -eq 64', self.android_workflow)
        self.assertNotIn('test "$MESHES" -eq 27', self.android_workflow)
        self.assertNotIn('test "$PREVIEWS" -eq 27', self.android_workflow)


if __name__ == "__main__":
    unittest.main()
