"""Deterministic, engine-independent terrain functions for FRONTLINE Desert Front."""
from __future__ import annotations
import math
import binascii
import struct
import zlib


def _fade(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def _hash(ix: int, iy: int, seed: int) -> float:
    # Stable integer hash; independent of Python's process-randomized hash().
    value = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    value = ((value ^ (value >> 13)) * 1274126177) & 0xFFFFFFFF
    value ^= value >> 16
    return value / 4294967295.0


def value_noise(x: float, y: float, seed: int) -> float:
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = _fade(x - ix), _fade(y - iy)
    a = _hash(ix, iy, seed) * 2.0 - 1.0
    b = _hash(ix + 1, iy, seed) * 2.0 - 1.0
    c = _hash(ix, iy + 1, seed) * 2.0 - 1.0
    d = _hash(ix + 1, iy + 1, seed) * 2.0 - 1.0
    return (a * (1.0 - fx) + b * fx) * (1.0 - fy) + (c * (1.0 - fx) + d * fx) * fy


def fbm(x: float, y: float, seed: int, octaves: int = 4) -> float:
    total = 0.0
    amplitude = 0.5
    normalization = 0.0
    for octave in range(octaves):
        total += value_noise(x, y, seed + octave * 1013) * amplitude
        normalization += amplitude
        x *= 2.03
        y *= 2.03
        amplitude *= 0.5
    return total / normalization if normalization else 0.0


def _segment_distance(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    length_sq = dx * dx + dy * dy
    if length_sq <= 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length_sq))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _ridge(nx: float, ny: float, points: tuple[tuple[float, float], ...], width: float) -> float:
    distance = min(
        _segment_distance(nx, ny, *points[i], *points[i + 1])
        for i in range(len(points) - 1)
    )
    return math.exp(-((distance / width) ** 2))


def raw_height_m(nx: float, ny: float, seed: int) -> float:
    # A shallow basin, two broken ridge systems and broad plateau shoulders.
    broad = fbm(nx * 2.2 + 17.0, ny * 2.2 - 9.0, seed, 4) * 2.1
    detail = fbm(nx * 8.0 - 4.0, ny * 8.0 + 12.0, seed + 7919, 3) * 0.42
    north_ridge = _ridge(nx, ny, ((-0.92, 0.35), (-0.63, 0.68), (-0.25, 0.83)), 0.105)
    south_ridge = _ridge(nx, ny, ((0.20, -0.88), (0.58, -0.58), (0.91, -0.30)), 0.115)
    basin = math.exp(-((nx / 0.43) ** 2 + (ny / 0.36) ** 2))
    edge = max(abs(nx), abs(ny)) ** 3
    return broad + detail + north_ridge * 5.2 + south_ridge * 4.7 - basin * 1.6 + edge * 1.1


def terrain_height_m(nx: float, ny: float, seed: int) -> float:
    """Return stable terrain height in metres for normalized map coordinates [-1, 1]."""
    base = raw_height_m(nx, ny, seed)
    # Level the two construction pads and the two side Alloy access pads.
    flat_pads = (
        (-0.322, -0.322, 0.075, 0.055),
        (0.322, 0.322, 0.075, 0.055),
        (-0.184, -0.184, 0.035, 0.045),
        (0.184, 0.184, 0.035, 0.045),
    )
    for px, py, inner_radius, blend_width in flat_pads:
        distance = math.hypot(nx - px, ny - py)
        blend = 1.0 - _fade(max(0.0, min(1.0, (distance - inner_radius) / blend_width)))
        if blend > 0.0:
            pad_anchor = raw_height_m(px, py, seed)
            base = base * (1.0 - blend) + pad_anchor * blend
    # Keep the centre objective/resource field comparatively open and gentle.
    center_distance = math.hypot(nx, ny)
    center_blend = 1.0 - _fade(max(0.0, min(1.0, (center_distance - 0.12) / 0.10)))
    center_anchor = raw_height_m(0.0, 0.0, seed)
    return base * (1.0 - center_blend * 0.72) + center_anchor * (center_blend * 0.72)


def write_heightmap_png(height_rows: list[list[float]], output_path: str) -> tuple[float, float]:
    """Write a standards-compliant 16-bit grayscale PNG for Unreal Landscape import."""
    if not height_rows or not height_rows[0]:
        raise ValueError("Heightmap must contain at least one sample")
    width = len(height_rows[0])
    if any(len(row) != width for row in height_rows):
        raise ValueError("Heightmap rows must have equal width")
    values = [value for row in height_rows for value in row]
    low, high = min(values), max(values)
    span = high - low
    raw = bytearray()
    for row in height_rows:
        raw.append(0)  # PNG filter: None
        for value in row:
            normalized = 0.5 if span <= 1e-12 else (value - low) / span
            sample = max(0, min(65535, int(round(normalized * 65535.0))))
            raw.extend(struct.pack(">H", sample))

    def chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, len(height_rows), 16, 0, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), level=9))
        + chunk(b"IEND", b"")
    )
    with open(output_path, "wb") as handle:
        handle.write(png)
    return low, high


LANDSCAPE_LAYOUTS = {
    # Unreal Landscape: (components per axis, sections per component, quads per section).
    127: (1, 2, 63),
    253: (4, 1, 63),
    505: (4, 2, 63),
}


def landscape_layout_for_resolution(resolution: int) -> tuple[int, int, int]:
    """Return a known UE Landscape component layout for an exact heightmap resolution."""
    try:
        return LANDSCAPE_LAYOUTS[resolution]
    except KeyError as exc:
        raise ValueError(
            "Unsupported Landscape resolution %s; use one of %s"
            % (resolution, sorted(LANDSCAPE_LAYOUTS))
        ) from exc
