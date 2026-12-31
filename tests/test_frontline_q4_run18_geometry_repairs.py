#!/usr/bin/env python3
"""Source guards for Q4 Run18 HeavyHauler and LongRangeObserver geometry repairs."""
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
        self.assertIn("side*L*0.145,0,3.12",block)
        self.assertIn("observer_sensor_crossmember",block)

    def test_observation_loop_supports_start_inside_tower_and_reach_loop(self):
        block=self.function("build_special","main")
        self.assertIn("(x*0.55,y*0.55,3.42),(x*0.95,y*0.95,obs_z)",block)
        self.assertNotIn("(x*0.92,y*0.92,obs_z)",block)


if __name__=="__main__":
    unittest.main()
