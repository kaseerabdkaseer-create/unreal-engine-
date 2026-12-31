#!/usr/bin/env python3
"""Source guards for Q4 prototype role silhouettes and geometry acceptance."""
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]
BUILDER=ROOT/".agents"/"skills"/"blender-modeler"/"models"/"batch7"/"build_batch.py"


class Q4PrototypeSilhouetteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=BUILDER.read_text(encoding="utf-8")

    def function(self,name,next_name):
        a=self.source.index("def "+name+"(")
        b=self.source.index("\ndef "+next_name+"(",a)
        return self.source[a:b]

    def test_heavyhauler_has_front_cab_and_rear_load_gantry(self):
        base=self.function("base_unit","add_beacon")
        special=self.function("build_special","main")
        self.assertIn('cabin_loc=(-L*0.31,0.0,2.10)',base)
        self.assertIn('"cargo":(0.33,0.54,1.15)',base)
        self.assertIn('name+"_hauler_nose_bumper"',base)
        self.assertIn('add_tapered_role_cabin(name,cabin_size,cabin_loc,cabin_mat)',base)
        self.assertIn('front_x=cabin_loc[0]-cabin_size[0]*0.40',base)
        self.assertIn('name+"_hauler_side_window"',special)
        self.assertIn('side*cabin_size[1]*0.39',special)
        self.assertIn('name+"_load_frame_post"',special)
        self.assertIn('name+"_load_frame_crossbar"',special)
        self.assertIn('frame_top=H-0.12',special)

    def test_heavyhauler_uses_three_low_long_freight_modules(self):
        cargo=self.function("add_cargo_stack","add_wings")
        special=self.function("build_special","main")
        self.assertIn("depth=1.72",cargo)
        self.assertIn("cargo_length=L*0.34",cargo)
        self.assertIn("cargo_width=W*0.22",cargo)
        self.assertIn("lane_offsets=[(i-(count-1)/2)*W*0.25 for i in range(count)]",cargo)
        self.assertIn("cargo_top=1.20+depth+0.06",cargo)
        self.assertIn('name+"_cargo_corner_post"',cargo)
        self.assertIn('name+"_cargo_top_rail"',cargo)
        self.assertIn('(L*0.86,W*0.88,0.28),(0,0,1.06)',special)

    def test_cargoskimmer_has_raised_tapered_hull_and_round_lift_nacelles(self):
        hull=self.function("build_hull_shell","base_unit")
        base=self.function("base_unit","add_beacon")
        special=self.function("build_special","main")
        self.assertIn('"skimmer":      (0.504,0.504,0.24,0.28,0.22,0.35,0.20,0.24,1.10,2.42)',hull)
        self.assertIn('def add_wings(name,L,W,H,army,asymmetric=False,wing_z=1.28,thickness=0.26):',self.source)
        self.assertIn('add_wings(name,L,W,H,army,wing_z=1.86,thickness=0.42)',special)
        self.assertIn('name+"_skimmer_lift_nacelle"',base)
        self.assertIn('name+"_skimmer_lift_guard"',base)
        self.assertIn('name+"_skimmer_lift_fan_blade"',base)
        self.assertIn('rotation=(0.0,0.0,angle)',base)
        self.assertIn('fore*L*0.13',base)
        self.assertIn('side*W*0.34',base)
        self.assertIn('cabin_loc=(-L*0.21,0.0,2.55)',base)
        self.assertIn('"skimmer":(0.46,0.44,1.14)',base)
        self.assertIn('cabin_loc=(-L*0.21,0.0,2.55)',base)
        self.assertIn('name+"_tapered_cabin_mesh"',self.source)
        self.assertIn('name+"_cockpit_roof_rail"',special)
        self.assertNotIn('name+"_hover_loop"',special)
        self.assertNotIn('hover_z=',special)
        self.assertIn('name+"_cargo_suspension_link"',special)
        self.assertIn('name+"_skimmer_landing_foot"',special)
        self.assertIn('name+"_skimmer_landing_strut"',special)
        self.assertIn('side*W*0.4625',self.source)
        self.assertIn('wing_y=side*W*0.30',special)
        self.assertNotIn('name+"_side_velocity_fin"',special)

    def test_longrangeobserver_has_elevated_hull_and_forward_sensor_cabin(self):
        hull=self.function("build_hull_shell","base_unit")
        base=self.function("base_unit","add_beacon")
        special=self.function("build_special","main")
        self.assertIn('"observer":     (0.46,0.44,0.30,0.32,0.28,0.37,0.24,0.28,1.15,2.42)',hull)
        self.assertIn('cabin_loc=(-L*0.20,0.035,2.56)',base)
        self.assertIn('"observer":(0.40,0.50,1.00)',base)
        self.assertIn('cabin_mat="steel"',base)
        self.assertIn('name+"_tapered_cabin_mesh"',self.source)
        self.assertIn('name+"_observer_cabin_side_window"',special)
        self.assertIn('side*cabin_size[1]*0.39',special)
        self.assertIn('name+"_observer_sensor_sail"',special)
        self.assertIn('name+"_observer_crown_brace"',special)
        self.assertIn('name+"_observer_crown_crossbar"',special)
        self.assertIn('(x*0.45,y*0.34,0.82)',base)
        self.assertIn('name+"_observer_keel_riser"',base)
        self.assertIn('(x*0.30,y*0.22,1.25),0.13,"alloy",12)',base)
        self.assertIn('name+"_observer_mission_fairing"',base)
        self.assertIn('(L*0.12,side*W*0.38,1.62)',base)
        self.assertIn('side*(W*0.38+W*0.075)',base)
        self.assertIn('name+"_observer_sensor_panel"',base)
        self.assertIn('name+"_observer_dorsal_deck"',special)
        self.assertIn('name+"_observer_tower_base",(L*0.38,W*0.46,0.60)',special)
        self.assertIn('(0,0,4.02),"glass",28)',special)
        self.assertIn('obs_r=min(L,W)*0.23',special)

    def test_every_doctrine_starts_with_a_safe_cabin_material_default(self):
        base=self.function("base_unit","add_beacon")
        default_line=base.index('cabin_mat = "steel"')
        first_doctrine_branch=base.index('if army=="industrial"')
        self.assertLess(default_line,first_doctrine_branch)
        self.assertIn('cabin_mat="sand"',base)
        self.assertIn('cabin_mat="steel"',base)

    def test_rapid_side_fin_sponson_and_service_pods_overlap_the_hull(self):
        base=self.function("base_unit","add_beacon")
        self.assertIn('fin_z=0.78 if style in ("recovery","builder") else 0.98',base)
        self.assertIn('(side*L*0.20,side*W*0.29,1.06)',base)
        self.assertIn('fin_z=0.78 if style in ("recovery","builder") else 0.98',base)
        self.assertIn('(side*L*0.22,side*W*0.31,fin_z)',base)
        self.assertIn('signal_y=side*W*(0.28 if style=="builder" else 0.35)',base)
        self.assertIn('(side*L*0.20,signal_y,1.10)',base)
        self.assertIn('x=side*L*0.16',base)
        self.assertIn('y=side*W*0.25',base)
        self.assertIn('status_y=side*W*0.30',base)

    def test_signal_hover_fairings_interlock_with_the_keel(self):
        base=self.function("base_unit","add_beacon")
        self.assertIn('(side*L*0.20,side*W*0.25,1.10)',base)
        self.assertIn('x=side*L*0.16',base)
        self.assertIn('status_y=side*W*0.30',base)

    def test_atlas_airlift_skids_and_lift_modules_contact_the_airframe(self):
        base=self.function("base_unit","add_beacon")
        special=self.function("build_special","main")
        self.assertIn('(0,side*(W*0.5-0.20),0.06)',base)
        self.assertIn('for x in (-L*0.22,L*0.22):',special)


    def test_recovery_carrier_side_fins_interlock_with_the_suspension_frame(self):
        base=self.function("base_unit","add_beacon")
        self.assertIn('fin_z=0.78 if style in ("recovery","builder") else 0.98',base)
        self.assertIn('(side*L*0.22,side*W*0.31,fin_z)',base)

    def test_forward_builder_signal_and_utility_cases_mount_to_the_hull(self):
        base=self.function("base_unit","add_beacon")
        crane=self.function("add_service_crane","add_lattice")
        special=self.function("build_special","main")
        self.assertIn('signal_y=side*W*(0.28 if style=="builder" else 0.35)',base)
        self.assertIn('(side*L*0.20,signal_y,1.10)',base)
        self.assertIn('def add_service_crane(name,L,W,H,army,utility_roof_mount=False):',crane)
        self.assertIn('(-L*0.22,-W*0.34,2.00)',crane)
        self.assertIn('add_service_crane(name,L,W,H,army,utility_roof_mount=True)',special)
        self.assertIn('(L*0.16,W*0.16,0.54),(x,W*0.34,2.05)',special)

    def test_all_three_doctrines_define_eight_unique_units(self):
        start=self.source.index("UNITS = {")
        end=self.source.index("def main():",start)
        block=self.source[start:end]
        expected={
            "industrial":["Anvil","Breaker","Forgeguard","SiegeFrame","HeavyHauler","RepairCrawler","BastionCarrier","AtlasAirlift"],
            "rapid":["Courier","RelayRunner","Flanker","Pathmaker","RecoveryCarrier","LightResponse","CargoSkimmer","ForwardBuilder"],
            "signal":["ArrayScout","PulseSupport","ShieldCarrier","SignalAnalyst","DroneCoordinator","SimulationCarrier","ResearchTransport","LongRangeObserver"],
        }
        for army,names in expected.items():
            section_start=block.index(f'"{army}": [')
            section_end=block.index("],",section_start)
            section=block[section_start:section_end]
            registered=re.findall(r'\("([^"]+)"\s*,',section)
            self.assertEqual(len(registered),8,f"{army} must define eight units")
            self.assertEqual(set(registered),set(names),f"{army} registry does not match the approved roster")
            self.assertEqual(len(set(registered)),len(registered),f"{army} has duplicate unit names")

    def test_existing_manifest_envelopes_remain_unchanged(self):
        start=self.source.index("UNITS = {")
        end=self.source.index("def main():",start)
        block=self.source[start:end]
        self.assertIn('("HeavyHauler",11.0,5.0,4.3,"cargo")',block)
        self.assertIn('("CargoSkimmer",7.6,6.8,3.9,"skimmer")',block)
        self.assertIn('("LongRangeObserver",8.6,5.4,5.2,"observer")',block)


if __name__=="__main__":
    unittest.main()
