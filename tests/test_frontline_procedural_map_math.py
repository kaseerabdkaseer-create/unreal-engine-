import importlib.util
import hashlib
import math
import struct
import tempfile
import zlib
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

    def test_strategic_relief_is_visible_but_bounded(self):
        values = [
            MATH.terrain_height_m(-1.0 + ix * 0.05, -1.0 + iy * 0.05, 41027)
            for ix in range(41)
            for iy in range(41)
        ]
        relief = max(values) - min(values)
        self.assertGreater(relief, 12.0)
        self.assertLess(relief, 20.0)

    def test_overview_preview_png_is_valid_rgb(self):
        rows = [[float(x + y) for x in range(9)] for y in range(9)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "preview.png"
            MATH.write_overview_preview_png(
                rows, str(path),
                road_paths=(((-0.8, -0.8), (0.8, 0.8)),),
                rock_points=((0.5, -0.5),),
                bases=((-0.6, -0.6), (0.6, 0.6)),
                resources=((0.0, 0.0),),
                width=64, height=64
            )
            data = path.read_bytes()
        self.assertEqual(data[:8], b"\\x89PNG\\r\\n\\x1a\\n")
        width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(">IIBBBBB", data[16:29])
        self.assertEqual((width, height, bit_depth, color_type), (64, 64, 8, 2))
        offset = 8
        compressed = bytearray()
        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset+4])[0]
            kind = data[offset+4:offset+8]
            payload = data[offset+8:offset+8+length]
            if kind == b"IDAT":
                compressed.extend(payload)
            offset += 12 + length
            if kind == b"IEND":
                break
        decoded = zlib.decompress(bytes(compressed))
        self.assertEqual(len(decoded), height * (1 + width * 3))

    def test_seed_sweep_200_seeds_is_deterministic_and_bounded(self):
        digests = set()
        relief_values = []
        for seed in range(41027, 41227):
            samples = [
                MATH.terrain_height_m(-1.0 + ix * 0.125, -1.0 + iy * 0.125, seed)
                for iy in range(17)
                for ix in range(17)
            ]
            digest = hashlib.sha256(repr(samples).encode("ascii")).hexdigest()
            digests.add(digest)
            low, high = min(samples), max(samples)
            relief = high - low
            relief_values.append(relief)
            self.assertTrue(math.isfinite(low) and math.isfinite(high))
            self.assertGreater(low, -8.0)
            self.assertLess(high, 16.0)
            self.assertGreater(relief, 9.0)
            self.assertLess(relief, 19.0)
            # Same seed must reproduce the same sampled height field.
            if seed < 41032:
                repeated = [
                    MATH.terrain_height_m(-1.0 + ix * 0.125, -1.0 + iy * 0.125, seed)
                    for iy in range(17)
                    for ix in range(17)
                ]
                self.assertEqual(samples, repeated)
        self.assertGreaterEqual(len(digests), 195)
        print("SEED_SWEEP_200=PASS distinct=%d relief_min=%.2f relief_max=%.2f" %
              (len(digests), min(relief_values), max(relief_values)))

    def test_landscape_resolutions_match_component_layout(self):
        expected = {127: (1, 2, 63), 253: (4, 1, 63), 505: (4, 2, 63)}
        for resolution, layout in expected.items():
            components, sections, quads = MATH.landscape_layout_for_resolution(resolution)
            self.assertEqual((components, sections, quads), layout)
            self.assertEqual(components * sections * quads + 1, resolution)
        with self.assertRaises(ValueError):
            MATH.landscape_layout_for_resolution(257)

    def test_heightmap_is_16_bit_grayscale_png(self):
        rows = [[-2.0, 0.0, 2.0], [1.0, 0.5, -1.0], [2.0, 0.0, -2.0]]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "heightmap.png"
            low, high = MATH.write_heightmap_png(rows, str(path))
            data = path.read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(">IIBBBBB", data[16:29])
        self.assertEqual((width, height, bit_depth, color_type), (3, 3, 16, 0))
        self.assertEqual((low, high), (-2.0, 2.0))
        offset = 8
        chunks = []
        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset+4])[0]
            kind = data[offset+4:offset+8]
            payload = data[offset+8:offset+8+length]
            chunks.append((kind, payload))
            offset += 12 + length
            if kind == b"IEND":
                break
        compressed = b"".join(payload for kind, payload in chunks if kind == b"IDAT")
        decoded = zlib.decompress(compressed)
        self.assertEqual(len(decoded), height * (1 + width * 2))
        self.assertEqual(decoded[0], 0)
        self.assertEqual(struct.unpack(">H", decoded[1:3])[0], 0)
        self.assertEqual(struct.unpack(">H", decoded[5:7])[0], 65535)

    def test_bases_and_center_have_smoother_local_areas(self):
        for bx, by in ((-0.322, -0.322), (0.322, 0.322), (-0.184, -0.184), (0.184, 0.184), (0.0, 0.0)):
            centre = MATH.terrain_height_m(bx, by, 41027)
            neighbours = [
                MATH.terrain_height_m(bx + dx, by + dy, 41027)
                for dx, dy in ((-0.01, 0), (0.01, 0), (0, -0.01), (0, 0.01))
            ]
            self.assertLess(max(abs(value - centre) for value in neighbours), 0.8)


if __name__ == "__main__":
    unittest.main()
