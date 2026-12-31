#!/usr/bin/env python3
"""Source guards for Q4 prototype geometry and role-specific silhouette revisions."""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
BUILDER=ROOT/".agents"/"skills"/"blender-modeler"/"models"/"batch7"/"build_batch.py"


class Q4Run18GeometryRepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=BUILDER.read_text(encoding="utf-8")

    def function(self,name,next_name):
        a=self.source.index("def "+name+"(")
        b=self.source.index("\ndef "+next_name+"(",a)
        return self.source[a:b]

    def test_heavyhauler_deck_stays_inside_declared_width(self):
        block=self.function("build_special","main")
        self.assertIn('W*0.28,0.22),(0,W*0.04,1.02)',block)
        self.assertNotIn('W*0.44,0.22),(0,W*0.34',block)

    def test_cargo_bands_and_corner_ribs_are_seated_on_cell_front(self):
        block=self.function("add_cargo_stack","add_wings")
        self.assertIn("front_face_y=W*0.14-W*0.44*0.5",block)
        self.assertIn("front_face_y-0.015",block)
        self.assertNotIn("W*0.14-W*0.19",block)
        self.assertNotIn("W*0.14-W*0.18",block)

    def test_cargo_cells_overlap_supporting_deck_without_exceeding_height(self):
        block=self.function("add_cargo_stack","add_wings")
        self.assertIn("depth=usable",block)
        self.assertIn('(x,W*0.14,1.20+depth*0.5)',block)
        self.assertNotIn("depth=usable+0.06",block)
        special=self.function("build_special","main")
        self.assertIn('(L*0.86,W*0.64,0.28),(0,W*0.06,1.06)',special)

    def test_observer_sensor_panels_overlap_tower(self):
        block=self.function("build_special","main")
        self.assertIn("(L*0.16,W*0.15,0.94)",block)
        self.assertIn("observer_sensor_crossmember",block)
        self.assertIn("observer_sensor_hub",block)

    def test_observation_loop_supports_start_inside_tower_and_reach_loop(self):
        block=self.function("build_special","main")
        self.assertIn("(x*0.55,y*0.55,3.52),(x*0.95,y*0.95,obs_z)",block)
        self.assertNotIn("(x*0.92,y*0.92,obs_z)",block)

    def test_heavyhauler_cab_is_forward_of_freight_cells(self):
        base=self.function("base_unit","add_beacon")
        cabins=self.function("build_special","main")
        self.assertIn('if style == "cargo":\n            cabin_loc=(0.0,-W*0.29,2.02)',base)
        self.assertIn('"cargo":(0.34,0.40,0.82)',base)
        self.assertIn('for face_y in (front_face_y-0.015,rear_face_y+0.015)',self.function("add_cargo_stack","add_wings"))
        self.assertIn('name+"_cargo_upright"',self.function("add_cargo_stack","add_wings"))

    def test_cargoskimmer_has_raised_fuselage_and_large_lift_pods(self):
        hull=self.function("build_hull_shell","base_unit")
        base=self.function("base_unit","add_beacon")
        special=self.function("build_special","main")
        self.assertIn('"skimmer":      (0.505,0.45,0.30,0.34,0.25,0.42,0.24,0.28,0.86,2.05)',hull)
        self.assertIn('box(name+"_skimmer_lift_pod",(0.82,0.72,0.44)',base)
        self.assertIn('wing_z=1.78',special)
        self.assertIn('(-L*0.15,L*0.15)',special)
        self.assertIn('(x,side*W*0.20,1.78)',special)
        self.assertIn('name+"_cargo_suspension_link"',special)
        self.assertIn('name+"_side_velocity_fin"',base)

    def test_longrangeobserver_uses_larger_lift_and_sensor_mass(self):
        base=self.function("base_unit","add_beacon")
        hull=self.function("build_hull_shell","base_unit")
        special=self.function("build_special","main")
        self.assertIn('"observer":     (0.50,0.46,0.32,0.34,0.28,0.40,0.25,0.30,0.92,2.12)',hull)
        self.assertIn('"observer":(0.78,0.62,0.44)',base)
        self.assertIn('0.13 if style=="observer" else 0.09',base)
        self.assertIn('name+"_observer_tower"',special)
        self.assertIn('(0,0,3.65),"glass",24)',special)


if __name__=="__main__":
    unittest.main()
