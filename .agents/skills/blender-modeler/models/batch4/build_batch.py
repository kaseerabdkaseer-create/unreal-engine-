import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(args[args.index("--out") + 1]).resolve() if "--out" in args else Path("/tmp/frontline-q4-batch4")
OUT.mkdir(parents=True, exist_ok=True)
SKILL_ROOT = HERE.parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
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
    "water": ((0.055, 0.19, 0.24), 0.18, 0.22),
    "blue": ((0.16, 0.36, 0.40), 0.24, 0.28),
    "ore": ((0.22, 0.49, 0.50), 0.82, 0.25),
}

M = {}

def materials(prefix):
    global M
    M = {
        key: mk.material(prefix + "_" + key, color, roughness=roughness,
                        metallic=metallic, variation=0.07, bump=0.035, scale=18.0)
        for key, (color, metallic, roughness) in PALETTE.items()
    }

def box(name, size, location, material="steel", bevel=0.025, rotation=(0, 0, 0)):
    obj = mk.box(name, size, location=location, rotation=rotation)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=min(bevel, min(size) * 0.12), segments=3, angle=34)
    return obj

def cylinder(name, radius, depth, location, material="steel",
             segments=24, rotation=(0, 0, 0), radius_top=None, bevel=0.008):
    obj = mk.cylinder(name, radius, depth, location=location, rotation=rotation,
                      segments=segments, radius_top=radius_top)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=bevel, segments=2, angle=38)
    return obj

def beam(name, start, end, radius=0.055, material="alloy", segments=10):
    a, b = Vector(start), Vector(end)
    d = b - a
    obj = mk.cylinder(name, radius, d.length, location=(a + b) * 0.5, segments=segments)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = d.to_track_quat("Z", "Y")
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=min(0.008, radius * 0.16), segments=2, angle=38)
    return obj

def ring(name, major, minor, location, material="amber", rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
        major_segments=28, minor_segments=8, location=location, rotation=tuple(math.radians(v) for v in rotation))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=0.0, weighted_normals=True)
    return obj

def ico(name, dims, location, material="concrete", subdivisions=2, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    obj.rotation_euler = tuple(math.radians(v) for v in rotation)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=0.0, weighted_normals=True)
    return obj

def panel(name, center, size, face="glass", frame="dark"):
    box(name + "_frame", size, center, frame, 0.018)
    inner = (size[0] * 0.82, max(0.035, size[1] * 0.34), size[2] * 0.78)
    inside = (center[0], center[1] - size[1] * 0.25, center[2])
    box(name + "_inset", inner, inside, face, 0.01)

def build_road_straight():
    name = "RoadStraight"
    box(name + "_asphalt_base", (8.0, 20.0, 0.48), (0, 0, 0.24), "dark", 0.08)
    box(name + "_asphalt_wearing_layer", (7.82, 19.74, 0.055), (0, 0, 0.5075), "steel", 0.035)
    for side in (-1, 1):
        x = side * 4.2
        box(name + "_concrete_shoulder", (0.55, 20.0, 0.38), (x, 0, 0.19), "concrete", 0.045)
        box(name + "_outer_edge_trim", (0.16, 19.6, 0.08), (side * 4.34, 0, 0.42), "alloy", 0.012)
        box(name + "_edge_line", (0.10, 19.2, 0.025), (side * 3.72, 0, 0.548), "white", 0.006)
        for y in (-8.0, -4.0, 0.0, 4.0, 8.0):
            box(name + "_drain_grate", (0.18, 0.95, 0.035), (side * 4.42, y, 0.405),
                "dark", 0.006)
        for y in (-9.0, 9.0):
            box(name + "_reflector_base", (0.22, 0.36, 0.08), (side * 3.45, y, 0.545),
                "dark", 0.01)
            box(name + "_reflector_cap", (0.09, 0.18, 0.042), (side * 3.45, y, 0.566),
                "amber", 0.005)
    for y in (-7.5, -2.5, 2.5, 7.5):
        box(name + "_center_dash", (0.12, 1.7, 0.03), (0, y, 0.548), "white", 0.006)
    for y in (-9.65, 9.65):
        box(name + "_end_joint", (8.0, 0.12, 0.035), (0, y, 0.29), "alloy", 0.006)
    box(name + "_height_marker", (0.055, 0.055, 0.077), (0, 9.7, 0.5485), "amber", 0.004)

def build_water_surface():
    name = "WaterSurface"
    box(name + "_water_body", (120.0, 20.0, 0.08), (0, 0, 0.04), "water", 0.0)
    # Shore banks are level-design visuals only; no physics or collision is added.
    for side in (-1, 1):
        y = side * 10.3625
        box(name + "_layered_sandy_bank", (120.0, 0.725, 0.227), (0, y, 0.1135),
            "sand", 0.025)
        box(name + "_dark_bank_stratum", (120.0, 0.18, 0.055), (0, side * 10.55, 0.09),
            "concrete", 0.012)
        box(name + "_foam_edge", (120.0, 0.08, 0.025), (0, side * 10.0, 0.083),
            "white", 0.004)
    for index, (x, y, length, width) in enumerate((
        (-48, -5.7, 7.0, 0.07), (-34, 4.8, 5.5, 0.06),
        (-20, -2.8, 8.0, 0.08), (-6, 6.0, 6.0, 0.06),
        (10, -5.0, 7.5, 0.07), (25, 2.4, 5.0, 0.05),
        (40, -3.8, 8.0, 0.08), (51, 5.4, 4.5, 0.06)
    )):
        box(name + "_surface_ripple", (length, width, 0.02), (x, y, 0.083),
            "blue", 0.003)

def build_airfield_runway():
    name = "AirfieldRunway"
    box(name + "_asphalt_base", (24.0, 90.0, 0.56), (0, 0, 0.28), "dark", 0.08)
    box(name + "_asphalt_surface", (23.7, 89.7, 0.06), (0, 0, 0.59), "steel", 0.025)
    for side in (-1, 1):
        x = side * 12.45
        box(name + "_shoulder", (0.9, 90.0, 0.40), (x, 0, 0.20), "concrete", 0.05)
        box(name + "_shoulder_outer_trim", (0.12, 89.5, 0.08), (side * 12.84, 0, 0.42),
            "alloy", 0.012)
        box(name + "_edge_line", (0.22, 88.0, 0.035), (side * 10.9, 0, 0.61),
            "white", 0.006)
        for y in range(-32, 33, 8):
            cylinder(name + "_edge_light", 0.12, 0.24, (side * 11.3, float(y), 0.68),
                     "cyan", 12)
    for y in range(-32, 33, 8):
        box(name + "_center_dash", (0.28, 4.2, 0.035), (0, float(y), 0.61), "white", 0.006)
    for side in (-1, 1):
        y = side * 39.0
        for x in (-7.2, -5.0, -2.8, 2.8, 5.0, 7.2):
            box(name + "_threshold_bar", (1.0, 5.0, 0.04), (x, y, 0.61), "white", 0.006)
        for x in (-11.2, 11.2):
            cylinder(name + "_threshold_beacon", 0.20, 0.24, (x, y - side * 6.0, 0.68),
                     "amber", 12)
    for x in (-8.8, 8.8):
        for y in (-24.0, 0.0, 24.0):
            box(name + "_service_marker", (0.45, 0.9, 0.05), (x, y, 0.615), "amber", 0.008)
    for y in (-44.0, 44.0):
        box(name + "_runway_end_band", (18.0, 0.20, 0.035), (0, y, 0.61), "alloy", 0.006)

def build_airfield_apron():
    name = "AirfieldApron"
    box(name + "_concrete_pad", (46.0, 38.0, 0.50), (0, 0, 0.25), "concrete", 0.09)
    box(name + "_perimeter_trim", (46.5, 38.5, 0.10), (0, 0, 0.55), "alloy", 0.02)
    # Slab joints form large, readable concrete panels rather than a single flat pad.
    for x in (-18.0, -9.0, 0.0, 9.0, 18.0):
        box(name + "_slab_joint", (0.035, 36.0, 0.014), (x, 0, 0.607), "dark", 0.002)
    for y in (-14.0, -7.0, 0.0, 7.0, 14.0):
        box(name + "_slab_joint", (44.0, 0.035, 0.014), (0, y, 0.607), "dark", 0.002)
    box(name + "_taxi_lane", (40.0, 5.0, 0.08), (0, -14.0, 0.59), "dark", 0.025)
    for side in (-1, 1):
        box(name + "_taxi_lane_edge", (0.16, 5.0, 0.035), (side * 16.0, -14.0, 0.6475),
            "amber", 0.006)
    for index, (x, y) in enumerate(((-8.0, -5.8), (8.0, -5.8), (-8.0, 7.0), (8.0, 7.0))):
        for side in (-1.0, 1.0):
            box(name + "_stand_side", (0.10, 10.6, 0.05), (x + side * 6.2, y, 0.625),
                "white", 0.006)
        for end in (-1.0, 1.0):
            box(name + "_stand_end", (12.5, 0.10, 0.05), (x, y + end * 5.3, 0.625),
                "white", 0.006)
        box(name + "_stand_centerline", (0.12, 7.6, 0.04), (x, y, 0.63),
            "amber", 0.006)
        for sx in (-5.2, 5.2):
            for sy in (-4.2, 4.2):
                cylinder(name + "_stand_light_base", 0.16, 0.14,
                         (x + sx, y + sy, 0.67), "dark", 10)
                cylinder(name + "_stand_light", 0.10, 0.12,
                         (x + sx, y + sy, 0.73), "cyan", 10)
    for x in (-21.0, 21.0):
        for y in (-15.0, 0.0, 15.0):
            box(name + "_yard_marker", (0.22, 1.2, 0.08), (x, y, 0.635), "amber", 0.01)

def build_industrial_barrier():
    name = "IndustrialBarrier"
    box(name + "_continuous_footing", (1.7, 16.0, 0.28), (0, 0, 0.14), "concrete", 0.04)
    for y in (-6.0, -2.0, 2.0, 6.0):
        box(name + "_concrete_module", (1.25, 3.8, 1.36), (0, y, 0.96),
            "concrete", 0.10)
        box(name + "_steel_cap", (1.4, 3.8, 0.20), (0, y, 1.70),
            "steel", 0.045)
        box(name + "_hazard_face", (0.05, 2.1, 0.55), (0.62, y, 1.0),
            "amber", 0.012)
    for x in (-0.48, 0.48):
        beam(name + "_reinforcement", (x, -8.0, 1.45), (x, 8.0, 1.45),
             0.055, "alloy", 8)
    for y in (-6.0, 2.0, 6.0):
        beam(name + "_reflector_post", (0.0, y, 1.78), (0.0, y, 2.70),
             0.08, "dark", 10)
        box(name + "_reflector_band", (0.18, 0.20, 0.18), (0.0, y - 0.02, 2.34),
            "white", 0.015)
        box(name + "_reflector_cap", (0.12, 0.12, 0.074), (0.0, y, 2.70),
            "amber", 0.008)

def build_alloy_deposit():
    name = "AlloyDeposit"
    core = ico(name + "_stone_core", (10.68, 7.498, 2.0), (0, 0, 1.0),
               "concrete", 3, (0, 0, 0))
    # Layered outcrops overlap the core; the tallest vein defines the old envelope.
    for x, y, dims, z, material in (
        (-2.8, -1.0, (3.4, 2.6, 1.6), 1.05, "sand"),
        (2.6, -0.7, (3.1, 2.4, 1.4), 0.95, "concrete"),
        (-1.7, 2.0, (3.0, 2.2, 1.55), 1.0, "sand"),
        (2.3, 2.0, (2.5, 1.9, 1.3), 0.9, "concrete"),
    ):
        ico(name + "_outcrop", dims, (x, y, z), material, 2,
            (8.0, (x * 4.0) % 17.0, y * 5.0))
    for index, (x, y, top, radius) in enumerate((
        (-2.5, -0.6, 4.15, 0.82),
        (0.0, -1.6, 5.62, 0.92),
        (2.6, 0.6, 3.85, 0.72),
        (-0.4, 2.2, 4.25, 0.78),
    )):
        bottom = 1.45
        height = top - bottom
        cylinder(name + "_ore_crystal", radius, height, (x, y, bottom + height * 0.5),
                 "ore", 7, radius_top=0.09, bevel=0.0)
    for x in (-5.0, 5.0):
        box(name + "_service_stake", (0.24, 0.24, 1.1), (x, 0, 0.55),
            "dark", 0.02)
        box(name + "_service_band", (0.28, 0.28, 0.16), (x, -0.03, 0.93),
            "amber", 0.01)

def build_rocky_cover():
    name = "RockyCover"
    berm_x, berm_y, berm_h = 14.131, 10.307, 2.25
    berm_cz = berm_h * 0.5
    ico(name + "_main_berm", (berm_x, berm_y, berm_h), (0, 0, berm_cz),
        "concrete", 3, (0.0, 0.0, 0.0))
    # Keep the large rock masses axis-aligned so their measured envelope stays
    # grounded and matches the declared 4.256 m silhouette height.
    ico(name + "_west_boulder", (6.2, 5.4, 3.5), (-3.4, -0.7, 1.75),
        "sand", 3, (0.0, 0.0, 0.0))
    ico(name + "_east_boulder", (6.8, 5.2, 4.256), (2.6, 0.5, 2.128),
        "concrete", 3, (0.0, 0.0, 0.0))
    # Seat each talus rock into the berm surface by 0.25 m. This makes the
    # contact intentional and visible instead of leaving small floating stones.
    for index, (x, y, scale) in enumerate((
        (-5.8, -2.8, 0.7), (-2.7, 3.1, 0.55), (3.4, 3.5, 0.72),
        (5.9, -2.6, 0.62), (0.0, -4.4, 0.5), (-6.1, 1.0, 0.45),
    )):
        half_h = 0.325 * scale
        nx = x / (berm_x * 0.5)
        ny = y / (berm_y * 0.5)
        surface_factor = max(0.0, 1.0 - nx * nx - ny * ny)
        berm_surface_z = berm_cz + berm_cz * math.sqrt(surface_factor)
        center_z = berm_surface_z + half_h - 0.25
        ico(name + "_talus", (1.4 * scale, 1.0 * scale, 0.65 * scale),
            (x, y, center_z), "dark" if index % 2 == 0 else "sand",
            1, (index * 9.0, index * 6.0, index * 21.0))
    for x in (-5.8, 5.8):
        box(name + "_warning_stake", (0.20, 0.20, 1.7), (x, 0, 0.85),
            "dark", 0.02)
        box(name + "_warning_band", (0.23, 0.23, 0.16), (x, -0.02, 1.35),
            "amber", 0.008)

def build_air_traffic_control_tower():
    name = "AirTrafficControlTower"
    box(name + "_foundation", (11.0, 11.0, 0.60), (0, 0, 0.30), "concrete", 0.08)
    box(name + "_perimeter_trim", (11.4, 11.4, 0.10), (0, 0, 0.65), "alloy", 0.02)
    box(name + "_lower_core", (4.0, 4.0, 9.0), (0, 0, 5.1), "steel", 0.14)
    for x in (-3.2, 3.2):
        for y in (-3.2, 3.2):
            beam(name + "_outer_support", (x, y, 0.65), (x, y, 10.3),
                 0.14, "alloy", 12)
            beam(name + "_support_diagonal", (x, y, 5.2),
                 (x * 0.78, y * 0.78, 9.2), 0.075, "dark", 10)
    box(name + "_service_deck", (7.2, 7.2, 0.60), (0, 0, 10.0),
        "dark", 0.06)
    box(name + "_control_room", (9.6, 9.6, 5.0), (0, 0, 12.8),
        "glass", 0.14)
    for z in (11.2, 15.0):
        for x in (-4.68, 4.68):
            box(name + "_vertical_mullion", (0.16, 9.5, 0.18), (x, 0, z),
                "alloy", 0.015)
        for y in (-4.68, 4.68):
            box(name + "_horizontal_mullion", (9.5, 0.16, 0.18), (0, y, z),
                "alloy", 0.015)
    box(name + "_roof_canopy", (11.4, 11.4, 0.45), (0, 0, 15.525),
        "dark", 0.07)
    for x in (-4.4, 4.4):
        for y in (-4.4, 4.4):
            box(name + "_roof_beacon_pedestal", (0.42, 0.42, 0.32),
                (x, y, 15.91), "steel", 0.04)
            box(name + "_roof_beacon", (0.26, 0.26, 0.20),
                (x, y, 16.17), "cyan", 0.025)
    cylinder(name + "_radar_base", 1.2, 0.8, (0, 0, 16.15), "alloy", 24)
    cylinder(name + "_radar_pedestal", 0.22, 0.55, (0, 0, 16.78), "steel", 16)
    cylinder(name + "_radar_dish", 1.5, 0.18, (0, 0, 17.08), "cyan", 24)
    beam(name + "_antenna_mast", (0, 0, 17.12), (0, 0, 22.0),
         0.065, "alloy", 12)
    for z in (18.8, 20.2, 21.6):
        ring(name + "_signal_ring", 0.38, 0.05, (0, 0, z), "cyan")
        for dx, dy in ((0.33, 0), (-0.33, 0), (0, 0.33), (0, -0.33)):
            beam(name + "_signal_ring_spoke", (0, 0, z), (dx, dy, z),
                 0.035, "alloy", 8)
    for x in (-3.8, 3.8):
        panel(name + "_signal_panel", (x, -4.86, 13.9), (0.8, 0.14, 1.6),
              "cyan", "dark")

BUILDERS = [
    ("RoadStraight", (9.02, 20.0, 0.587), build_road_straight),
    ("WaterSurface", (120.0, 21.45, 0.227), build_water_surface),
    ("AirfieldRunway", (25.8, 90.0, 0.8), build_airfield_runway),
    ("AirfieldApron", (46.5, 38.5, 0.79), build_airfield_apron),
    ("IndustrialBarrier", (1.7, 16.0, 2.737), build_industrial_barrier),
    ("AlloyDeposit", (10.68, 7.498, 5.62), build_alloy_deposit),
    ("RockyCover", (14.131, 10.307, 4.256), build_rocky_cover),
    ("AirTrafficControlTower", (11.4, 11.4, 22.0), build_air_traffic_control_tower),
]

def main():
    summary = []
    for name, dims, builder in BUILDERS:
        mk.reset_scene()
        materials("FRONTLINE_Q4_BATCH4_" + name)
        builder()
        out_dir = OUT / name
        out_dir.mkdir(parents=True, exist_ok=True)
        spec = {"name": name + "_Q4_Batch4", "units": "m",
                "overall": {"dims": list(dims), "tol": 0.03}, "ground": True}
        report = check_geometry.run(spec=spec, out_path=str(out_dir / "report.json"), verbose=True)
        result = report.get("summary", {})
        size = report.get("overall", {}).get("size", [])
        print("Q4_BATCH4_GEOMETRY", name, json.dumps(result, sort_keys=True), size)
        if result.get("errors", 0) != 0 or result.get("warnings", 0) != 0:
            raise RuntimeError(name + " failed geometry QA: " + json.dumps(result))
        if len(size) != 3 or any(abs(float(a) - float(b)) > 0.03 for a, b in zip(size, dims)):
            raise RuntimeError(name + " dimensions differ from the asset manifest: " + str(size))
        render_views.run(str(out_dir), mode="clay", res=256, sheet_name="clay_sheet.png")
        render_views.run(str(out_dir), mode="shaded", res=256, sheet_name="shaded_sheet.png")
        bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / "model.blend"), copy=True)
        summary.append({"name": name, "dimensions_m": dims, "summary": result})
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("FRONTLINE_Q4_ENVIRONMENT_BATCH4=PASS")

if __name__ == "__main__":
    main()
