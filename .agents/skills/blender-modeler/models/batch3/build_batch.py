import bpy
import json
import math
import os
import sys
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(args[args.index("--out") + 1]).resolve() if "--out" in args else Path("/tmp/frontline-q4-batch3")
OUT.mkdir(parents=True, exist_ok=True)
SKILL_ROOT = HERE.parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import modelkit as mk
import check_geometry
import render_views

PALETTE = {
    "concrete": ((0.60, 0.60, 0.56), 0.02, 0.90),
    "pale": ((0.72, 0.73, 0.68), 0.12, 0.67),
    "steel": ((0.34, 0.40, 0.41), 0.78, 0.38),
    "alloy": ((0.66, 0.71, 0.69), 0.88, 0.30),
    "dark": ((0.075, 0.09, 0.095), 0.52, 0.48),
    "glass": ((0.10, 0.25, 0.29), 0.20, 0.22),
    "amber": ((0.82, 0.39, 0.10), 0.28, 0.48),
    "cyan": ((0.12, 0.40, 0.43), 0.38, 0.34),
    "white": ((0.86, 0.86, 0.82), 0.04, 0.72),
    "sand": ((0.58, 0.45, 0.29), 0.03, 0.84),
    "olive": ((0.25, 0.30, 0.18), 0.07, 0.78),
}

M = {}

def materials(prefix):
    global M
    M = {
        key: mk.material(
            prefix + "_" + key, color, roughness=roughness,
            metallic=metallic, variation=0.08, bump=0.045, scale=22.0
        )
        for key, (color, metallic, roughness) in PALETTE.items()
    }

def box(name, size, location, material="steel", bevel=0.035, rotation=(0, 0, 0)):
    obj = mk.box(name, size, location=location, rotation=rotation)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=min(bevel, min(size) * 0.15), segments=3, angle=32)
    return obj

def cylinder(name, radius, depth, location, material="steel",
             segments=24, rotation=(0, 0, 0), bevel=0.012):
    obj = mk.cylinder(name, radius, depth, location=location,
                      rotation=rotation, segments=segments)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=bevel, segments=3, angle=38)
    return obj

def beam(name, start, end, radius=0.07, material="alloy", segments=12):
    a, b = Vector(start), Vector(end)
    direction = b - a
    obj = mk.cylinder(name, radius, direction.length, location=(a + b) * 0.5,
                      segments=segments)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=min(0.012, radius * 0.18), segments=2, angle=38)
    return obj

def ring(name, major, minor, location, material="amber"):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor,
        major_segments=32, minor_segments=10, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=0.0, weighted_normals=True)
    return obj

def base(name, width, depth):
    box(name + "_foundation", (width, depth, 0.70), (0, 0, 0.35), "concrete", 0.09)
    box(name + "_perimeter_trim", (width + 0.18, depth + 0.18, 0.12),
        (0, 0, 0.76), "alloy", 0.025)

def panel(name, center, size, face="glass", frame="dark"):
    box(name + "_frame", size, center, frame, 0.025)
    inner = (size[0] * 0.82, max(0.045, size[1] * 0.34), size[2] * 0.78)
    inside = (center[0], center[1] - size[1] * 0.26, center[2])
    box(name + "_inset", inner, inside, face, 0.012)

def build_generator():
    name = "Generator"
    base(name, 18.0, 14.0)
    for x, dims, z, material in (
        (-5.8, (3.4, 4.0, 2.8), 2.05, "steel"),
        (-1.6, (3.1, 4.8, 3.2), 2.25, "pale"),
        (4.1, (4.2, 4.2, 3.0), 2.15, "olive"),
    ):
        box(name + "_conversion_housing", dims, (x, 1.8, z), material, 0.12)
        box(name + "_housing_roof", (dims[0] + 0.18, dims[1] + 0.18, 0.18),
            (x, 1.8, z + dims[2] * 0.5 + 0.06), "dark", 0.025)
        for side in (-1, 1):
            face_x = x + side * (dims[0] * 0.5 + 0.025)
            for y in (0.7, 1.35, 2.0, 2.65):
                box(name + "_radiator_fin", (0.12, 0.36, 1.55),
                    (face_x, y, z), "alloy", 0.015)
        front_y = 1.8 - dims[1] * 0.5
        panel(name + "_service_access", (x, front_y - 0.025, z),
              (min(1.35, dims[0] * 0.52), 0.10, 0.95), "glass", "dark")

    for x in (-7.1, 6.9):
        for y in (-3.0, 5.2):
            beam(name + "_bus_frame_column", (x, y, 0.72), (x, y, 7.15),
                 0.17, "alloy", 12)
    for z in (5.5, 6.45, 7.18):
        for y in (-3.0, 5.2):
            beam(name + "_bus_frame_crossbeam", (-7.1, y, z), (6.9, y, z),
                 0.12 if z < 7 else 0.15, "steel", 12)
        for x in (-7.1, 6.9):
            beam(name + "_bus_frame_depth_beam", (x, -3.0, z), (x, 5.2, z),
                 0.10, "alloy", 10)
    for x in (-5.0, -1.0, 3.0, 5.0):
        for y in (-1.8, 3.8):
            beam(name + "_insulator_support", (x, y, 0.82), (x, y, 5.68),
                 0.14, "steel", 10)
            cylinder(name + "_insulator_stack", 0.22, 0.62,
                     (x, y, 5.95), "white", 16)
            cylinder(name + "_insulator_cap", 0.31, 0.18,
                     (x, y, 6.34), "dark", 20)
        beam(name + "_bus_link", (x, -1.8, 6.46), (x, 3.8, 6.46),
             0.055, "amber", 10)
    beam(name + "_telemetry_mast", (0.0, 5.2, 7.18), (0.0, 5.2, 8.301),
         0.065, "alloy", 12)
    ring(name + "_telemetry_ring", 0.31, 0.045, (0.0, 5.2, 7.92), "cyan")
    for dx, dy in ((0.265, 0.0), (-0.265, 0.0), (0.0, 0.265), (0.0, -0.265)):
        beam(name + "_telemetry_ring_spoke", (0.0, 5.2, 7.92),
             (dx, 5.2 + dy, 7.92), 0.04, "alloy", 8)
    box(name + "_service_kiosk", (2.1, 1.45, 1.9), (6.8, -4.85, 1.78),
        "pale", 0.08)
    panel(name + "_kiosk_panel", (6.8, -5.60, 1.95), (0.92, 0.10, 0.85),
          "glass", "dark")
    box(name + "_service_step", (2.5, 0.65, 0.16), (6.8, -5.85, 0.88),
        "dark", 0.025)

def build_extractor():
    name = "Extractor"
    base(name, 18.0, 15.36)
    box(name + "_receiving_hall", (8.5, 5.4, 3.6), (-3.9, 2.15, 2.55),
        "sand", 0.12)
    box(name + "_receiving_roof", (8.9, 5.8, 0.24), (-3.9, 2.15, 4.47),
        "dark", 0.035)
    box(name + "_sorting_platform", (8.0, 3.0, 0.38), (3.7, 2.4, 3.35),
        "steel", 0.055)
    for x, w, h, z in ((-6.1, 2.0, 2.1, 5.05), (-2.8, 2.6, 2.7, 5.35), (0.4, 1.8, 1.8, 4.85)):
        box(name + "_feed_hopper", (w, 2.0, h), (x, -0.25, z),
            "olive", 0.08)
        box(name + "_hopper_collar", (w + 0.18, 2.15, 0.16),
            (x, -0.25, z + h * 0.5 + 0.07), "alloy", 0.02)
        for side in (-1, 1):
            beam(name + "_hopper_support",
                 (x + side * w * 0.34, -0.25, 0.82),
                 (x + side * w * 0.34, -0.25, z - h * 0.5 + 0.12),
                 0.085, "steel", 10)
    for x, radius, width in ((2.0, 0.88, 2.7), (4.3, 0.68, 2.35), (6.35, 0.78, 2.5)):
        cylinder(name + "_sorting_drum", radius, width, (x, -1.5, 2.0),
                 "steel", 28, rotation=(0, 90, 0))
        for dx in (-width * 0.34, width * 0.34):
            ring(name + "_drum_rim", radius * 0.96, 0.075,
                 (x + dx, -1.5, 2.0), "amber")
        for y in (-2.35, -0.65):
            beam(name + "_drum_cradle_leg", (x, y, 0.80), (x, y, 2.0),
                 0.10, "alloy", 10)
    beam(name + "_conveyor_lower_spine", (-7.6, -2.3, 1.00), (0.2, -2.3, 4.6),
         0.23, "dark", 12)
    beam(name + "_conveyor_upper_spine", (-7.6, -1.85, 1.22), (0.2, -1.85, 4.83),
         0.10, "alloy", 10)
    for i in range(9):
        t = i / 8.0
        x = -7.6 + t * 7.8
        zl = 1.00 + t * (4.6 - 1.00)
        zu = 1.22 + t * (4.83 - 1.22)
        beam(name + "_conveyor_crossbar", (x, -2.3, zl), (x, -1.85, zu),
             0.055, "steel", 8)
    for x, dims, z, material in (
        (2.8, (2.1, 2.0, 1.85), 1.75, "sand"),
        (5.9, (2.6, 2.0, 2.15), 1.90, "olive"),
    ):
        box(name + "_collection_bin", dims, (x, 4.8, z), material, 0.07)
        for dx in (-dims[0] * 0.34, dims[0] * 0.34):
            beam(name + "_bin_corner_rib", (x + dx, 3.78, 0.82),
                 (x + dx, 3.78, z + dims[2] * 0.40), 0.055, "alloy", 8)
    box(name + "_exhaust_stack", (1.35, 1.35, 2.2), (-6.2, 3.1, 5.25),
        "steel", 0.06)
    beam(name + "_exhaust_mast", (-6.2, 3.1, 6.25), (-6.2, 3.1, 8.021),
         0.07, "alloy", 10)
    ring(name + "_exhaust_marker", 0.29, 0.045, (-6.2, 3.1, 7.78), "cyan")
    for dx, dy in ((0.245, 0.0), (-0.245, 0.0), (0.0, 0.245), (0.0, -0.245)):
        beam(name + "_exhaust_marker_spoke", (-6.2, 3.1, 7.78),
             (-6.2 + dx, 3.1 + dy, 7.78), 0.04, "alloy", 8)

def build_refinery():
    name = "Refinery"
    base(name, 24.0, 18.0)
    box(name + "_process_hall", (12.8, 8.0, 3.4), (0.0, 1.0, 2.45),
        "olive", 0.13)
    box(name + "_process_roof", (13.2, 8.4, 0.22), (0.0, 1.0, 4.27),
        "dark", 0.04)
    for x, y, radius, height, material in (
        (-6.2, 2.8, 1.05, 8.4, "steel"),
        (-1.5, 3.0, 0.82, 10.1, "pale"),
        (4.2, 3.2, 1.18, 11.2, "olive"),
    ):
        cylinder(name + "_process_column", radius, height,
                 (x, y, 0.82 + height * 0.5), material, 32)
        for z in (0.98 + height * 0.32, 0.98 + height * 0.64):
            ring(name + "_column_service_collar", radius * 1.06, 0.07,
                 (x, y, z), "amber")
            for angle in range(0, 360, 90):
                a = math.radians(angle)
                px = x + math.cos(a) * radius * 1.03
                py = y + math.sin(a) * radius * 1.03
                beam(name + "_column_support_strut", (px, py, z - 0.45),
                     (px, py, z + 0.35), 0.045, "alloy", 8)
    for z in (5.2, 8.6):
        for x in (-7.6, 7.6):
            beam(name + "_gallery_pier", (x, 0.6, 0.82), (x, 0.6, z),
                 0.11, "alloy", 10)
        box(name + "_gallery_walk", (15.8, 1.15, 0.18), (0.0, 0.6, z),
            "steel", 0.025)
        for x in (-7.6, -3.8, 0.0, 3.8, 7.6):
            beam(name + "_gallery_bracket", (x, 0.6, z - 0.85),
                 (x, 0.6, z - 0.08), 0.06, "dark", 8)
    for x in (-7.2, 7.2):
        beam(name + "_transfer_rack_upright", (x, -3.0, 0.82), (x, -3.0, 10.0),
             0.09, "alloy", 10)
    for z in (4.9, 7.5, 9.9):
        beam(name + "_transfer_header", (-7.2, -3.0, z), (7.2, -3.0, z),
             0.075, "alloy", 10)
        for x in (-6.2, -1.5, 4.2):
            beam(name + "_column_feed_link", (x, -3.0, z), (x, 1.95, z),
                 0.065, "steel", 10)
    for x, radius, height in ((8.8, 0.72, 3.8), (10.4, 0.58, 2.8)):
        cylinder(name + "_side_vessel", radius, height,
                 (x, 1.0, 0.82 + height * 0.5), "concrete", 24)
        brace_y = 1.0 - radius + 0.02
        beam(name + "_vessel_brace", (x, brace_y, 1.1), (x, brace_y, 3.8),
             0.055, "alloy", 8)
    beam(name + "_refinery_signal_spire", (4.2, 3.2, 11.2), (4.2, 3.2, 13.306),
         0.06, "cyan", 10)
    ring(name + "_refinery_signal_ring", 0.27, 0.04, (4.2, 3.2, 12.65), "amber")
    for dx, dy in ((0.25, 0.0), (-0.25, 0.0), (0.0, 0.25), (0.0, -0.25)):
        beam(name + "_refinery_signal_ring_spoke", (4.2, 3.2, 12.65),
             (4.2 + dx, 3.2 + dy, 12.65), 0.04, "alloy", 8)

def build_materials_foundry():
    name = "MaterialsFoundry"
    base(name, 23.0, 19.0)
    box(name + "_casting_hall", (11.8, 8.3, 4.0), (-1.6, 0.5, 2.85),
        "concrete", 0.13)
    box(name + "_casting_hall_roof", (12.2, 8.7, 0.24), (-1.6, 0.5, 4.93),
        "dark", 0.04)
    for x, dims, z, material in (
        (-7.2, (3.6, 4.1, 5.4), 3.55, "steel"),
        (-2.0, (4.2, 4.5, 6.4), 4.05, "olive"),
        (4.0, (4.8, 4.9, 5.8), 3.75, "sand"),
    ):
        box(name + "_furnace_block", dims, (x, 1.0, z), material, 0.12)
        box(name + "_furnace_crown", (dims[0] + 0.22, dims[1] + 0.22, 0.2),
            (x, 1.0, z + dims[2] * 0.5 + 0.08), "alloy", 0.025)
        furnace_front_y = 1.0 - dims[1] * 0.5
        for dx in (-dims[0] * 0.25, dims[0] * 0.25):
            panel(name + "_furnace_service_window",
                  (x + dx, furnace_front_y + 0.02, z + 0.35),
                  (0.82, 0.10, 1.1), "amber", "dark")
            beam(name + "_furnace_outer_rib",
                 (x + dx, furnace_front_y - 0.02, 0.92),
                 (x + dx, furnace_front_y - 0.02, z + dims[2] * 0.44),
                 0.055, "alloy", 8)
    for x in (-10.0, 7.8):
        beam(name + "_crane_tower", (x, -2.3, 0.82), (x, -2.3, 10.8),
             0.15, "alloy", 12)
        beam(name + "_crane_tower_brace_a", (x, -2.3, 4.0),
             (x * 0.84, -2.3, 7.0), 0.08, "dark", 10)
        beam(name + "_crane_tower_brace_b", (x, -2.3, 7.0),
             (x * 0.84, -2.3, 4.0), 0.08, "dark", 10)
    beam(name + "_crane_upper_girder", (-10.0, -2.3, 10.8), (7.8, -2.3, 10.8),
         0.20, "steel", 14)
    beam(name + "_crane_mid_girder", (-10.0, -2.3, 10.15), (7.8, -2.3, 10.15),
         0.12, "alloy", 12)
    for x in (-5.8, -1.2, 3.4):
        beam(name + "_crane_suspension", (x, -2.3, 10.8), (x, -2.3, 9.1),
             0.07, "amber", 10)
    for x, radius, top in ((6.9, 0.76, 15.09), (-8.6, 0.58, 12.65)):
        height = top - 0.82
        cylinder(name + "_exhaust_stack", radius, height,
                 (x, 5.3, 0.82 + height * 0.5), "dark", 32)
        for z in (top - 2.2, top - 0.75):
            ring(name + "_exhaust_stack_collar", radius * 1.08, 0.075,
                 (x, 5.3, z), "alloy")
            beam(name + "_exhaust_collar_support",
                 (x - radius * 0.95, 5.3, z - 0.28),
                 (x - radius * 0.95, 5.3, z + 0.28), 0.06, "steel", 8)
    beam(name + "_high_stack_spire", (6.9, 5.3, 14.2), (6.9, 5.3, 15.09),
         0.055, "amber", 10)
    for x, dims in ((-7.2, (3.3, 2.8, 1.4)), (4.1, (3.8, 3.0, 1.65))):
        box(name + "_casting_bay", dims, (x, -6.2, 0.82 + dims[2] * 0.5),
            "olive", 0.08)
        for dx in (-dims[0] * 0.3, dims[0] * 0.3):
            beam(name + "_casting_bay_rib", (x + dx, -7.55, 0.82),
                 (x + dx, -7.55, dims[2] + 0.82), 0.05, "alloy", 8)

BUILDERS = [
    ("Generator", (18.18, 14.18, 8.301), build_generator),
    ("Extractor", (18.18, 15.54, 8.021), build_extractor),
    ("Refinery", (24.18, 18.18, 13.306), build_refinery),
    ("MaterialsFoundry", (23.18, 19.18, 15.09), build_materials_foundry),
]

def main():
    summary = []
    for name, dims, builder in BUILDERS:
        mk.reset_scene()
        materials("FRONTLINE_Q4_BATCH3_" + name)
        builder()
        out_dir = OUT / name
        out_dir.mkdir(parents=True, exist_ok=True)
        spec = {"name": name + "_Q4_Batch3", "units": "m",
                "overall": {"dims": list(dims), "tol": 0.03}, "ground": True}
        report = check_geometry.run(
            spec=spec, out_path=str(out_dir / "report.json"), verbose=True
        )
        result = report.get("summary", {})
        size = report.get("overall", {}).get("size", [])
        print("Q4_BATCH3_GEOMETRY", name, json.dumps(result, sort_keys=True), size)
        if result.get("errors", 0) != 0 or result.get("warnings", 0) != 0:
            raise RuntimeError(name + " failed geometry QA: " + json.dumps(result))
        if len(size) != 3 or any(abs(float(a) - float(b)) > 0.03 for a, b in zip(size, dims)):
            raise RuntimeError(name + " dimensions do not match the asset manifest: " + str(size))
        render_views.run(str(out_dir), mode="clay", res=256, sheet_name="clay_sheet.png")
        render_views.run(str(out_dir), mode="shaded", res=256, sheet_name="shaded_sheet.png")
        bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / "model.blend"), copy=True)
        summary.append({"name": name, "dimensions_m": dims, "summary": result})
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("FRONTLINE_Q4_ARCHITECTURE_BATCH3=PASS")

if __name__ == "__main__":
    main()
