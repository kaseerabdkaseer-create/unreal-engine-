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
    broad = fbm(nx * 2.2 + 17.0, ny * 2.2 - 9.0, seed, 4) * 3.2
    detail = fbm(nx * 8.0 - 4.0, ny * 8.0 + 12.0, seed + 7919, 3) * 0.62
    north_ridge = _ridge(nx, ny, ((-0.92, 0.35), (-0.63, 0.68), (-0.25, 0.83)), 0.105)
    south_ridge = _ridge(nx, ny, ((0.20, -0.88), (0.58, -0.58), (0.91, -0.30)), 0.115)
    basin = math.exp(-((nx / 0.43) ** 2 + (ny / 0.36) ** 2))
    edge = max(abs(nx), abs(ny)) ** 3
    return broad + detail + north_ridge * 8.8 + south_ridge * 8.0 - basin * 2.8 + edge * 1.8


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


def write_overview_preview_png(
    height_rows: list[list[float]],
    output_path: str,
    road_paths=(),
    rock_points=(),
    bases=(),
    resources=(),
    width: int = 1024,
    height: int = 1024,
) -> None:
    """Write a deterministic RGB shaded-relief map preview using only the Python stdlib."""
    if not height_rows or not height_rows[0] or width < 32 or height < 32:
        raise ValueError("Preview requires a non-empty heightmap and dimensions >= 32")
    rows = len(height_rows)
    cols = len(height_rows[0])
    if any(len(row) != cols for row in height_rows):
        raise ValueError("Heightmap rows must have equal width")
    low = min(min(row) for row in height_rows)
    high = max(max(row) for row in height_rows)
    span = max(high - low, 1e-9)
    pixels = bytearray(width * height * 3)

    # North is the top edge; the same coordinate convention is recorded in the manifest.
    for py in range(height):
        sy = round((height - 1 - py) * (rows - 1) / max(1, height - 1))
        sy0, sy1 = max(0, sy - 1), min(rows - 1, sy + 1)
        for px in range(width):
            sx = round(px * (cols - 1) / max(1, width - 1))
            sx0, sx1 = max(0, sx - 1), min(cols - 1, sx + 1)
            z = height_rows[sy][sx]
            t = (z - low) / span
            dx = height_rows[sy][sx1] - height_rows[sy][sx0]
            dy = height_rows[sy1][sx] - height_rows[sy0][sx]
            slope = min(1.0, math.hypot(dx, dy) / max(span * 0.025, 1e-6))
            shade = max(0.58, min(1.12, 0.98 + (dy - dx) / max(span * 0.10, 1e-6)))
            sand = (190.0 + 24.0 * t, 151.0 + 29.0 * t, 100.0 + 26.0 * t)
            rock = (119.0, 111.0, 96.0)
            blend = max(0.0, min(0.82, (slope - 0.08) * 1.4))
            idx = (py * width + px) * 3
            for channel in range(3):
                value = sand[channel] * (1.0 - blend) + rock[channel] * blend
                pixels[idx + channel] = max(0, min(255, int(value * shade)))

    def point_xy(nx, ny):
        return (
            max(0, min(width - 1, round((nx + 1.0) * 0.5 * (width - 1)))),
            max(0, min(height - 1, round((1.0 - ny) * 0.5 * (height - 1)))),
        )

    def stamp(cx, cy, radius, color):
        r2 = radius * radius
        for oy in range(-radius, radius + 1):
            py = cy + oy
            if py < 0 or py >= height:
                continue
            for ox in range(-radius, radius + 1):
                if ox * ox + oy * oy > r2:
                    continue
                px = cx + ox
                if 0 <= px < width:
                    idx = (py * width + px) * 3
                    pixels[idx:idx + 3] = bytes(color)

    def draw_line(a, b, radius, color):
        x0, y0 = a
        x1, y1 = b
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        error = dx - dy
        while True:
            stamp(x0, y0, radius, color)
            if x0 == x1 and y0 == y1:
                break
            twice = 2 * error
            if twice > -dy:
                error -= dy
                x0 += sx
            if twice < dx:
                error += dx
                y0 += sy

    def draw_ring(nx, ny, radius, thickness, color):
        cx, cy = point_xy(nx, ny)
        inner = max(0, radius - thickness)
        outer2, inner2 = radius * radius, inner * inner
        for oy in range(-radius, radius + 1):
            py = cy + oy
            if py < 0 or py >= height:
                continue
            for ox in range(-radius, radius + 1):
                d2 = ox * ox + oy * oy
                if inner2 <= d2 <= outer2:
                    px = cx + ox
                    if 0 <= px < width:
                        idx = (py * width + px) * 3
                        pixels[idx:idx + 3] = bytes(color)

    # Draw road shoulders first, then the lighter drivable surface.
    for path in road_paths:
        coords = [point_xy(nx, ny) for nx, ny in path]
        for a, b in zip(coords, coords[1:]):
            draw_line(a, b, 8, (92, 75, 54))
            draw_line(a, b, 5, (143, 119, 86))

    # Decorative rocks remain outside strategic clearances by generator contract.
    for nx, ny in rock_points:
        cx, cy = point_xy(nx, ny)
        stamp(cx, cy, 2, (82, 77, 68))

    # Resource rings and base rings are preview-only markers, not exported gameplay actors.
    for nx, ny in resources:
        draw_ring(nx, ny, max(5, round(width * 0.014)), 3, (239, 187, 48))
    base_colors = ((57, 139, 218), (205, 67, 59))
    for index, (nx, ny) in enumerate(bases):
        draw_ring(nx, ny, max(7, round(width * 0.026)), 4, base_colors[min(index, 1)])

    raw = bytearray()
    stride = width * 3
    for py in range(height):
        raw.append(0)
        raw.extend(pixels[py * stride:(py + 1) * stride])

    def png_chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return (struct.pack(">I", len(payload)) + body
                + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (b"\\x89PNG\\r\\n\\x1a\\n"
           + png_chunk(b"IHDR", header)
           + png_chunk(b"IDAT", zlib.compress(bytes(raw), level=6))
           + png_chunk(b"IEND", b""))
    with open(output_path, "wb") as handle:
        handle.write(png)
