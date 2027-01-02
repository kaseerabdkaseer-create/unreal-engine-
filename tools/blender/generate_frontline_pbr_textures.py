#!/usr/bin/env python3
"""Generate deterministic, tileable PBR texture sets for FRONTLINE Desert Front.

Outputs BaseColor (sRGB), tangent Normal, packed ORM (R=AO, G=Roughness, B=Metallic),
and 16-bit Height maps for Sand, Gravel, Road and Rock. Requires NumPy only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import zlib
from pathlib import Path

import numpy as np


SURFACES = ("Sand", "Gravel", "Road", "Rock")


def smooth(t: np.ndarray) -> np.ndarray:
    return t * t * (3.0 - 2.0 * t)


def value_noise(size: int, cells: int, seed: int) -> np.ndarray:
    """Periodic bilinear value noise. The lattice wraps exactly at texture borders."""
    rng = np.random.default_rng(seed)
    grid = rng.random((cells, cells), dtype=np.float32)
    axis = np.arange(size, dtype=np.float32) * (cells / size)
    base = np.floor(axis).astype(np.int32)
    frac = smooth(axis - base)
    x0 = base % cells
    x1 = (base + 1) % cells
    y0 = x0
    y1 = x1
    fx = frac[None, :]
    fy = frac[:, None]

    a = grid[np.ix_(y0, x0)]
    b = grid[np.ix_(y0, x1)]
    c = grid[np.ix_(y1, x0)]
    d = grid[np.ix_(y1, x1)]
    top = a * (1.0 - fx) + b * fx
    bottom = c * (1.0 - fx) + d * fx
    return (top * (1.0 - fy) + bottom * fy) * 2.0 - 1.0


def fbm(size: int, cells: int, seed: int, octaves: int = 5) -> np.ndarray:
    total = np.zeros((size, size), dtype=np.float32)
    amplitude = 0.5
    norm = 0.0
    for octave in range(octaves):
        frequency = cells * (2 ** octave)
        total += value_noise(size, frequency, seed + octave * 7919) * amplitude
        norm += amplitude
        amplitude *= 0.5
    return total / max(norm, 1e-8)


def encode_normal(height: np.ndarray, strength: float = 10.0) -> np.ndarray:
    # Periodic central differences avoid a discontinuity at the tiling border.
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * (0.5 * strength)
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * (0.5 * strength)
    nx = -dx
    ny = dy
    nz = np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack(((nx * inv + 1.0) * 0.5,
                    (ny * inv + 1.0) * 0.5,
                    (nz * inv + 1.0) * 0.5), axis=-1)
    return np.clip(np.round(rgb * 255.0), 0, 255).astype(np.uint8)


def build_surface_maps(name: str, size: int, seed: int):
    if name not in SURFACES:
        raise ValueError(f"Unknown surface: {name}")
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    u, v = x / size, y / size
    broad = fbm(size, 4, seed + 11, 5)
    medium = fbm(size, 20, seed + 29, 5)
    fine = fbm(size, 96, seed + 47, 4)
    micro = fbm(size, 256, seed + 71, 3)
    grain = fbm(size, 384, seed + 97, 2)

    if name == "Sand":
        warp = fbm(size, 5, seed + 101, 3)
        ripples = np.sin((v * 78.0 + warp * 0.055) * (2.0 * np.pi))
        height = 0.50 + broad * 0.105 + medium * 0.070 + fine * 0.030 + ripples * 0.022 + micro * 0.012
        palette = (190.0, 151.0, 101.0)
        warmth = broad * 11.0 + medium * 6.0 + fine * 3.0 + grain * 2.0
        rough_base = 0.94
        ao_strength = 18.0
        normal_strength = 13.0
    elif name == "Gravel":
        pebble_field = fbm(size, 34, seed + 103, 4)
        pebble_edges = np.clip((pebble_field - 0.18) * 2.0, 0.0, 1.0)
        height = 0.48 + broad * 0.11 + medium * 0.075 + fine * 0.045 + pebble_edges * 0.075 + micro * 0.018
        palette = (137.0, 126.0, 105.0)
        warmth = broad * 12.0 + medium * 10.0 + pebble_edges * 12.0 + grain * 3.0
        rough_base = 0.89
        ao_strength = 28.0
        normal_strength = 19.0
    elif name == "Road":
        warp = fbm(size, 4, seed + 107, 3)
        compaction = np.sin((v * 22.0 + 0.025 * np.sin(u * 2.0 * np.pi * 5.0 + warp)) * (2.0 * np.pi))
        track_a = np.exp(-((v - (0.455 + 0.018 * np.sin(u * 2.0 * np.pi * 3.0))) / 0.012) ** 2)
        track_b = np.exp(-((v - (0.545 + 0.018 * np.sin(u * 2.0 * np.pi * 3.0 + 1.2))) / 0.012) ** 2)
        height = 0.50 + broad * 0.095 + medium * 0.060 + fine * 0.022 + compaction * 0.010 - (track_a + track_b) * 0.018 + micro * 0.010
        palette = (122.0, 102.0, 77.0)
        warmth = broad * 10.0 + medium * 7.0 + fine * 4.0 + grain * 2.0
        rough_base = 0.91
        ao_strength = 16.0
        normal_strength = 9.0
    else:  # Rock
        strata_warp = fbm(size, 3, seed + 109, 4)
        strata = np.sin((u * 7.0 + v * 3.0 + strata_warp * 0.11) * (2.0 * np.pi))
        fracture = 1.0 - np.abs(fbm(size, 42, seed + 113, 4))
        height = 0.50 + broad * 0.16 + medium * 0.105 + fine * 0.050 + strata * 0.030 + fracture * 0.026 + micro * 0.015
        palette = (112.0, 103.0, 87.0)
        warmth = broad * 15.0 + medium * 11.0 + strata * 7.0 + fracture * 8.0 + grain * 3.0
        rough_base = 0.84
        ao_strength = 34.0
        normal_strength = 24.0

    # A stable bounded variation keeps albedo natural without relying on a flat tint.
    tonal = warmth + micro * 2.5
    base = np.empty((size, size, 3), dtype=np.float32)
    base[:, :, 0] = palette[0] + tonal * 1.00
    base[:, :, 1] = palette[1] + tonal * 0.83
    base[:, :, 2] = palette[2] + tonal * 0.62
    base = np.clip(np.round(base), 0, 255).astype(np.uint8)

    # Build packed material channels: AO, perceptual roughness, metallic.
    cavities = np.maximum(0.0, -medium * 0.55 - fine * 0.45)
    ao = np.clip(246.0 - cavities * ao_strength - np.maximum(0.0, -micro) * 5.0, 0.0, 255.0)
    rough_variation = medium * 7.0 + fine * 5.0 + micro * 3.0
    rough = np.clip(rough_base * 255.0 + rough_variation, 0.0, 255.0)
    metallic = np.zeros_like(ao)
    orm = np.stack((ao, rough, metallic), axis=-1)
    orm = np.clip(np.round(orm), 0, 255).astype(np.uint8)

    height01 = (height - float(height.min())) / max(float(height.max() - height.min()), 1e-8)
    height16 = np.clip(np.round(height01 * 65535.0), 0, 65535).astype(np.uint16)
    normal = encode_normal(height, normal_strength)
    return base, normal, orm, height16


def write_png(path: Path, image: np.ndarray) -> None:
    """Write standards-compliant non-interlaced PNG (RGB8 or grayscale16)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if image.ndim == 2 and image.dtype == np.uint16:
        height, width = image.shape
        color_type, bit_depth = 0, 16
        rows = image.astype(">u2", copy=False).tobytes()
        stride = width * 2
    elif image.ndim == 3 and image.shape[2] == 3 and image.dtype == np.uint8:
        height, width, _ = image.shape
        color_type, bit_depth = 2, 8
        rows = image.tobytes()
        stride = width * 3
    else:
        raise ValueError(f"Unsupported PNG image: shape={image.shape}, dtype={image.dtype}")

    def chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + rows[y * stride:(y + 1) * stride] for y in range(height))
    header = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, 0)
    encoded = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
               + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    path.write_bytes(encoded)


def generate_package(output: Path, size: int, seed: int) -> dict:
    if size < 128 or size > 4096 or size & (size - 1):
        raise ValueError("Texture size must be a power of two from 128 to 4096")
    files = {}
    summaries = {}
    for surface_index, surface in enumerate(SURFACES):
        maps = build_surface_maps(surface, size, seed + surface_index * 100003)
        names = ("BaseColor", "Normal", "ORM", "Height")
        digests = {}
        for map_name, data in zip(names, maps):
            filename = f"T_FL_DesertFront_{surface}_{map_name}.png"
            path = output / filename
            write_png(path, data)
            digests[map_name] = hashlib.sha256(path.read_bytes()).hexdigest()
            files[f"{surface}_{map_name}"] = filename
        summaries[surface] = {
            "maps": list(names),
            "base_color_variance": [float(x) for x in maps[0].reshape(-1, 3).std(axis=0)],
            "normal_mean": [float(x) for x in maps[1].reshape(-1, 3).mean(axis=0)],
            "roughness_range": [int(maps[2][:, :, 1].min()), int(maps[2][:, :, 1].max())],
            "height_range_16bit": [int(maps[3].min()), int(maps[3].max())],
            "sha256": digests,
        }
    manifest = {
        "project": "FRONTLINE",
        "package": "Desert Front PBR Surface Library",
        "generator_version": "1.0.0",
        "seed": seed,
        "texture_size": size,
        "surfaces": summaries,
        "files": files,
        "orm_channels": {"R": "Ambient Occlusion", "G": "Perceptual Roughness", "B": "Metallic"},
        "normal_format": "Tangent-space DirectX-style RGB normal map (green channel inverted for Unreal)",
        "height_format": "16-bit grayscale PNG; normalized for later displacement/blend use",
        "tileable": True,
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "pbr-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, help="Output directory for generated PBR maps")
    parser.add_argument("--size", type=int, default=1024, help="Power-of-two texture dimension")
    parser.add_argument("--seed", type=int, default=41027)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    result = generate_package(Path(args.output), args.size, args.seed)
    print("FRONTLINE_DESERT_PBR_GENERATION=PASS")
    print(f"FRONTLINE_DESERT_PBR_SIZE={args.size}")
    print(f"FRONTLINE_DESERT_PBR_SURFACES={','.join(SURFACES)}")
    print(f"FRONTLINE_DESERT_PBR_FILES={len(result['files'])}")
