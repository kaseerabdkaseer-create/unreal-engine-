#!/usr/bin/env python3
"""Fast deterministic checks for FRONTLINE's procedural Desert Front PBR textures."""
from __future__ import annotations

import hashlib
import pathlib
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "blender"))
from generate_frontline_pbr_textures import SURFACES, build_surface_maps, generate_package


def digest_maps(maps):
    h = hashlib.sha256()
    for item in maps:
        h.update(item.tobytes())
    return h.hexdigest()


def main():
    for index, name in enumerate(SURFACES):
        a = build_surface_maps(name, 128, 41027 + index * 100003)
        b = build_surface_maps(name, 128, 41027 + index * 100003)
        assert digest_maps(a) == digest_maps(b), f"{name}: generation is not deterministic"
        base, normal, orm, height = a
        assert base.shape == (128, 128, 3) and base.dtype == np.uint8
        assert normal.shape == (128, 128, 3) and normal.dtype == np.uint8
        assert orm.shape == (128, 128, 3) and orm.dtype == np.uint8
        assert height.shape == (128, 128) and height.dtype == np.uint16
        assert float(base.std()) > 4.0, f"{name}: base colour lacks useful variation"
        assert float(normal.std()) > 1.0, f"{name}: normal map is flat"
        assert int(height.max()) > int(height.min()), f"{name}: height map is flat"
        assert np.all(orm[:, :, 2] == 0), f"{name}: desert dielectric surface has nonzero metallic"

    # Road albedo must remain visibly darker than sand at the same lighting.
    sand_base = build_surface_maps("Sand", 128, 41027)[0].astype(np.float32)
    road_base = build_surface_maps("Road", 128, 41027)[0].astype(np.float32)
    luminance_weights = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    sand_luma = float(np.mean(sand_base @ luminance_weights))
    road_luma = float(np.mean(road_base @ luminance_weights))
    assert sand_luma - road_luma >= 35.0, (
        f"Road/sand albedo contrast is too low: {sand_luma:.1f} vs {road_luma:.1f}"
    )

    with tempfile.TemporaryDirectory() as tmp:
        manifest = generate_package(pathlib.Path(tmp), 128, 41027)
        assert len(manifest["files"]) == 16
        for filename in manifest["files"].values():
            path = pathlib.Path(tmp) / filename
            assert path.is_file() and path.stat().st_size > 100
            assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        assert (pathlib.Path(tmp) / "pbr-manifest.json").is_file()

    print("FRONTLINE_DESERT_PBR_TESTS=PASS")
    print(f"FRONTLINE_DESERT_PBR_SURFACES={len(SURFACES)}")
    print("FRONTLINE_DESERT_PBR_MAPS_PER_SURFACE=4")


if __name__ == "__main__":
    main()
