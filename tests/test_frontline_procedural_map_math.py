import importlib.util
import math
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "blender" / "frontline_desert_map_math.py"
SPEC = importlib.util.spec_from_file_location("frontline_desert_map_math", MODULE_PATH)
MATH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MATH)


class FrontlineProceduralMapMathTests(unittest.TestCase):
    def test_seed_is_deterministic(self):
        points = [(-0.8, 0.2), (-0.322, -0.322), (0.0, 0.0), (0.322, 0.322), (0.7, -0.5)]
        first = [MATH.terrain_height_m(x, y, 41027) for x, y in points]
        second = [MATH.terrain_height_m(x, y, 41027) for x, y in points]
        self.assertEqual(first, second)

    def test_seed_changes_terrain(self):
        a = MATH.terrain_height_m(0.47, -0.29, 41027)
        b = MATH.terrain_height_m(0.47, -0.29, 41028)
        self.assertNotEqual(a, b)

    def test_height_is_finite_and_bounded(self):
        for ix in range(41):
            for iy in range(41):
                x, y = -1.0 + ix * 0.05, -1.0 + iy * 0.05
                height = MATH.terrain_height_m(x, y, 41027)
                self.assertTrue(math.isfinite(height))
                self.assertGreater(height, -10.0)
                self.assertLess(height, 15.0)

    def test_bases_and_center_have_smoother_local_areas(self):
        for bx, by in ((-0.322, -0.322), (0.322, 0.322), (0.0, 0.0)):
            centre = MATH.terrain_height_m(bx, by, 41027)
            neighbours = [
                MATH.terrain_height_m(bx + dx, by + dy, 41027)
                for dx, dy in ((-0.01, 0), (0.01, 0), (0, -0.01), (0, 0.01))
            ]
            self.assertLess(max(abs(value - centre) for value in neighbours), 0.8)


if __name__ == "__main__":
    unittest.main()
