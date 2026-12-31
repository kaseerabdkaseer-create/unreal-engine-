import bpy
import json
import math
import os
import sys
import traceback
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent

def cli_output():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" not in args:
        return Path(os.environ.get("FRONTLINE_Q4_STUDY_OUT", "/tmp/frontline-q4-study")).resolve()
    return Path(args[args.index("--out") + 1]).resolve()

# A harmless default keeps the module importable by the production asset generator.
# Running this file directly still honours --out and executes the full geometry QA.
OUT = cli_output()
OUT.mkdir(parents=True, exist_ok=True)

# Reuse the tested Blender 5.0.1-compatible helpers from this skill.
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
    "light": ((0.98, 0.86, 0.60), 0.18, 0.32),
    "sand": ((0.58, 0.45, 0.29), 0.03, 0.84),
    "olive": ((0.25, 0.30, 0.18), 0.07, 0.78),
    "rubber": ((0.025, 0.03, 0.032), 0.00, 0.90),
}

M = {}
CURRENT = ""

def make_materials(prefix):
    global M
    M = {}
    for key, (color, metallic, roughness) in PALETTE.items():
        M[key] = mk.material(
            prefix + "_" + key, color,
            roughness=roughness, metallic=metallic,
            variation=0.08, bump=0.045, scale=22.0
        )

def box(name, size, location, material="steel", bevel=0.025, rotation=(0, 0, 0)):
    obj = mk.box(name, size, location=location, rotation=rotation)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=bevel, segments=3, angle=32)
    return obj

def cylinder(name, radius, depth, location, material="steel", segments=24, rotation=(0, 0, 0), bevel=0.012):
    obj = mk.cylinder(name, radius, depth, location=location, rotation=rotation, segments=segments)
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=bevel, segments=2, angle=38)
    return obj

def beam(name, start, end, radius=0.07, material="alloy", segments=12):
    a, b = Vector(start), Vector(end)
    direction = b - a
    obj = mk.cylinder(name, radius, direction.length, location=(a + b) * 0.5, segments=segments)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(M[material])
    mk.finish(obj, bevel=min(0.012, radius * 0.18), segments=2, angle=38)
    return obj

def ring(name, major, minor, location, material="amber", rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor,
        major_segments=32, minor_segments=10, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = [math.radians(v) for v in rotation]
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

def build_hangar():
    name = "Hangar"
    base(name, 25.0, 19.0)
    # Tall, broad service hall and separate side support volumes.
    box("Hangar_main_hall", (19.8, 13.8, 6.15), (0.0, 0.4, 3.77), "pale", 0.13)
    for side, material in ((-1, "steel"), (1, "concrete")):
        x = side * 9.25
        box("Hangar_side_service_wing", (3.4, 10.8, 3.5), (x, 0.4, 2.55), material, 0.11)
        box("Hangar_side_wing_roof", (3.65, 11.1, 0.22), (x, 0.4, 4.42), "dark", 0.035)
        # Service panels mount on the outer vertical face, not inside the wing volume.
        for y in (-3.0, 0.2, 3.4):
            frame_x = side * 10.96
            inset_x = side * 11.04
            box("Hangar_side_service_panel_frame",
                (0.13, 1.20, 1.35), (frame_x, y, 2.65), "dark", 0.025)
            box("Hangar_side_service_panel_inset",
                (0.05, 0.92, 1.05), (inset_x, y, 2.65), "glass", 0.012)
    # Wide production portal, deeply framed shutter and recessed guide channel.
    box("Hangar_portal_recess", (14.2, 0.18, 5.45), (0.0, -6.58, 3.55), "dark", 0.035)
    for x in (-7.55, 7.55):
        box("Hangar_portal_pillar", (0.62, 0.62, 6.1), (x, -6.65, 3.85), "alloy", 0.055)
        box("Hangar_portal_pillar_base", (1.10, 0.92, 0.42), (x, -6.65, 0.98), "steel", 0.04)
        for z in (1.65, 2.50, 3.35, 4.20, 5.05):
            box("Hangar_portal_marker", (0.12, 0.09, 0.30), (x, -6.99, z), "amber", 0.012)
    box("Hangar_portal_lintel", (15.8, 0.70, 0.48), (0, -6.65, 7.05), "steel", 0.055)
    for x in (-6.4, -5.3, -4.2, -3.1, -2.0, -0.9, 0.2, 1.3, 2.4, 3.5, 4.6, 5.7, 6.8):
        box("Hangar_shutter_rib", (0.08, 0.11, 5.1), (x, -6.70, 3.45), "alloy", 0.012)
    for z in (1.0, 1.8, 2.6, 3.4, 4.2, 5.0):
        # The guide bars sit in the shutter-rib plane and overlap the recessed frame.
        beam("Hangar_shutter_guide", (-6.9, -6.68, z), (6.9, -6.68, z), 0.035, "steel", 8)
    # Six arched roof ribs; the ridge rises above the broad hall instead of a flat box.
    arch_points = (
        (-10.0, 6.85), (-7.0, 7.55), (-4.2, 8.28),
        (0.0, 9.05), (4.2, 8.28), (7.0, 7.55), (10.0, 6.85)
    )
    arch_y = (-5.8, -3.5, -1.2, 1.2, 3.5, 5.8)
    for index, y in enumerate(arch_y):
        for start, end in zip(arch_points[:-1], arch_points[1:]):
            beam("Hangar_arch_rib",
                 (start[0], y, start[1]), (end[0], y, end[1]),
                 0.16, "alloy", 12)
    # Longitudinal purlins connect every arch and make the roof read as one structure.
    for x, z in arch_points[1:-1]:
        for y0, y1 in zip(arch_y[:-1], arch_y[1:]):
            beam("Hangar_roof_purlin", (x, y0, z), (x, y1, z), 0.075, "steel", 10)
    # Segmented roof skin sits just above the arch structure.
    for x, z, width, angle in (
        (-7.7, 7.55, 4.4, -10.0), (-3.6, 8.42, 4.2, -8.0),
        (3.6, 8.42, 4.2, 8.0), (7.7, 7.55, 4.4, 10.0)
    ):
        box("Hangar_roof_segment", (width, 13.9, 0.15), (x, 0.4, z),
            "dark", 0.025, rotation=(0, angle, 0))
    # A rear service gantry and ventilation modules keep the back from being a blank wall.
    box("Hangar_rear_service_header", (12.8, 0.35, 0.32), (0, 7.25, 5.25), "steel", 0.035)
    for x in (-5.4, -1.8, 1.8, 5.4):
        box("Hangar_rear_service_module", (2.2, 0.22, 1.45), (x, 7.03, 4.35), "dark", 0.025)
        for z in (3.9, 4.25, 4.6, 4.95):
            box("Hangar_rear_louver", (1.82, 0.10, 0.07), (x, 7.18, z), "alloy", 0.008)
    # Side catwalk, two-level rail and stair access.
    box("Hangar_side_catwalk_deck", (1.15, 8.2, 0.18), (10.85, 0.0, 4.9), "dark", 0.03)
    for y in (-3.6, -1.2, 1.2, 3.6):
        # Cantilever brackets tie the outer deck back into the service-wing roof.
        beam("Hangar_catwalk_cantilever", (10.10, y, 4.55), (10.85, y, 4.82), 0.12, "alloy", 10)
        box("Hangar_catwalk_post", (0.12, 0.12, 1.1), (11.35, y, 5.45), "steel", 0.012)
    beam("Hangar_catwalk_upper_rail", (11.35, -4.1, 6.0), (11.35, 4.1, 6.0), 0.06, "alloy", 10)
    beam("Hangar_catwalk_mid_rail", (11.35, -4.1, 5.55), (11.35, 4.1, 5.55), 0.045, "steel", 8)
    # Service beacons remain below the arched roof boundary.
    for x in (-8.7, 8.7):
        box("Hangar_apron_light_pylon", (0.32, 0.32, 2.1), (x, -8.2, 1.9), "dark", 0.025)
        cylinder("Hangar_apron_beacon", 0.18, 0.28, (x, -8.2, 3.0), "amber", 16)
    # One compact mast reaches the measured 9.236 m top without extending footprint.
    cylinder("Hangar_roof_beacon", 0.13, 0.372, (0.0, 0.4, 9.05), "light", 16)

def build_warehouse():
    name = "Warehouse"
    base(name, 20.0, 16.0)
    box("Warehouse_main_storage_hall", (15.8, 10.8, 4.75), (0.0, 0.2, 3.10), "sand", 0.12)
    # Unequal roof volumes make it read as a working depot rather than a cube.
    box("Warehouse_central_roof_deck", (9.4, 10.9, 0.34), (0.0, 0.2, 5.72), "dark", 0.045)
    box("Warehouse_west_roof_step", (4.0, 10.5, 0.30), (-5.95, 0.25, 5.48), "steel", 0.035)
    box("Warehouse_east_roof_step", (3.5, 9.5, 0.26), (5.85, 0.65, 5.78), "alloy", 0.03)
    # Three loading bays with different widths and service headers.
    for x, width, height in ((-5.1, 2.8, 3.5), (0.0, 3.4, 4.0), (5.1, 2.65, 3.35)):
        z = 0.9 + height * 0.5
        box("Warehouse_loading_port_frame", (width + 0.34, 0.18, height + 0.34),
            (x, -5.25, z), "alloy", 0.025)
        box("Warehouse_loading_port_recess", (width, 0.10, height),
            (x, -5.37, z), "dark", 0.018)
        for i in range(7):
            xx = x - width * 0.42 + i * (width * 0.14)
            box("Warehouse_loading_shutter_rib", (0.07, 0.07, height * 0.88),
                (xx, -5.45, z), "steel", 0.008)
        box("Warehouse_loading_header", (width + 0.70, 0.48, 0.28),
            (x, -5.52, z + height * 0.5 + 0.27), "amber", 0.025)
    # Front loading canopy on distinct posts and a deep dock apron.
    for x in (-7.2, -2.5, 2.5, 7.2):
        box("Warehouse_canopy_post", (0.24, 0.28, 4.0), (x, -6.25, 2.75), "steel", 0.025)
        beam("Warehouse_canopy_brace", (x, -6.25, 4.25), (x * 0.88, -5.25, 5.0), 0.075, "alloy", 10)
    box("Warehouse_loading_canopy", (15.5, 2.3, 0.26), (0, -6.25, 4.88), "dark", 0.04)
    box("Warehouse_loading_dock", (15.2, 1.7, 0.22), (0, -7.0, 0.88), "concrete", 0.035)
    # Staggered storage containers and raised racks on the rear/east side.
    for x, y, z, sx, sy, sz, material in (
        (-6.7, 6.25, 1.95, 2.9, 2.4, 2.25, "steel"),
        (-3.2, 6.25, 2.65, 3.0, 2.4, 3.65, "olive"),
        (3.1, 6.25, 2.05, 3.2, 2.4, 2.45, "sand"),
        (6.7, 6.25, 2.55, 2.6, 2.4, 3.45, "steel")
    ):
        box("Warehouse_rear_container", (sx, sy, sz), (x, y, z), material, 0.06)
        for xx in (-sx * 0.30, sx * 0.30):
            box("Warehouse_rear_container_rib", (0.09, sy + 0.04, sz * 0.86),
                (x + xx, y, z), "alloy", 0.012)
    # Side maintenance rack with two levels of boxed service bays.
    for y in (-2.4, 0.4, 3.2):
        box("Warehouse_east_rack_post", (0.16, 0.16, 4.4), (8.55, y, 2.95), "alloy", 0.018)
    for z in (1.65, 3.15, 4.65):
        beam("Warehouse_east_rack_shelf", (8.4, -3.6, z), (8.4, 4.2, z), 0.10, "steel", 10)
    for y in (-2.3, 0.5, 3.1):
        box("Warehouse_east_service_case", (1.35, 1.45, 0.95), (8.1, y, 2.2), "dark", 0.035)
        panel("Warehouse_east_case_panel", (8.78, y, 2.2), (0.10, 0.72, 0.55), "glass", "alloy")
    # Roof ventilation and one compact beacon cap remain within the existing height.
    for x in (-4.6, 0.0, 4.6):
        box("Warehouse_roof_air_handler", (1.25, 1.55, 0.78), (x, 0.8, 6.30), "steel", 0.04)
        # Louvres are placed on the front face, not buried inside the housing.
        for i in range(5):
            z = 6.03 + i * 0.135
            box("Warehouse_roof_louver", (1.0, 0.06, 0.075),
                (x, 0.01, z), "dark", 0.008)
    # A real mounting mast connects the roof beacon to the central air-handler housing.
    beam("Warehouse_beacon_mast", (0.0, 0.8, 6.58), (0.0, 0.8, 7.80), 0.09, "alloy", 12)
    cylinder("Warehouse_roof_beacon", 0.11, 0.442, (0.0, 0.8, 7.80), "amber", 16)

def build_advanced_research():
    name = "AdvancedResearchCenter"
    base(name, 23.0, 18.0)
    # Two unequal research wings and a raised central atrium.
    box("AdvancedResearch_west_laboratory", (6.3, 9.8, 3.8), (-7.0, 0.2, 2.65), "white", 0.11)
    box("AdvancedResearch_west_roof", (6.6, 10.1, 0.22), (-7.0, 0.2, 4.65), "steel", 0.025)
    box("AdvancedResearch_east_instrument_wing", (5.6, 8.0, 4.7), (7.0, 0.5, 3.10), "steel", 0.11)
    box("AdvancedResearch_east_roof", (5.9, 8.3, 0.25), (7.0, 0.5, 5.58), "dark", 0.035)
    box("AdvancedResearch_central_core", (7.2, 7.5, 5.8), (0.0, 0.3, 3.75), "concrete", 0.12)
    box("AdvancedResearch_core_roof", (7.8, 8.1, 0.26), (0.0, 0.3, 6.78), "alloy", 0.035)
    # Glazed bridges connect the wings to the raised research core.
    box("AdvancedResearch_west_bridge", (3.6, 2.5, 0.68), (-3.5, -0.2, 5.55), "glass", 0.055)
    box("AdvancedResearch_east_bridge", (3.6, 2.5, 0.68), (3.5, -0.2, 5.80), "glass", 0.055)
    for x in (-4.8, 4.8):
        beam("AdvancedResearch_bridge_support", (x, -0.2, 4.8), (x, -0.2, 5.42), 0.14, "alloy", 12)
    # Raised spherical observatory, with three structural rings and six visible braces.
    sphere_center = (0.0, 0.9, 11.861)
    mk_sphere = mk.sphere("AdvancedResearch_observatory_globe", 2.35,
                          location=sphere_center, segments=32, rings=20)
    mk_sphere.data.materials.append(M["glass"])
    mk.finish(mk_sphere, bevel=0.0, weighted_normals=True)
    for z, radius in ((10.00, 1.40), (11.86, 2.42), (13.72, 1.55)):
        ring("AdvancedResearch_observatory_ring", radius, 0.085, (0.0, 0.9, z), "alloy")
    for angle in range(0, 360, 45):
        a = math.radians(angle)
        x = math.cos(a) * 2.23
        y = 0.9 + math.sin(a) * 2.23
        beam("AdvancedResearch_globe_support",
             (x * 1.55, 0.9 + (y - 0.9) * 1.55, 6.95),
             (x, y, 11.55), 0.085, "steel", 10)
    # Four unequal service pods sit below the globe and connect to the core deck.
    for x, y, sx, sy, sz, z, material in (
        (-7.5, -5.8, 2.1, 2.3, 2.8, 2.25, "steel"),
        (-4.6, 6.1, 2.0, 2.5, 3.4, 2.55, "concrete"),
        (5.3, -5.7, 2.4, 2.1, 2.5, 2.07, "white"),
        (8.1, 5.7, 1.8, 2.2, 3.2, 2.45, "steel")
    ):
        box("AdvancedResearch_service_pod", (sx, sy, sz), (x, y, z), material, 0.065)
        box("AdvancedResearch_service_pod_roof", (sx + 0.18, sy + 0.18, 0.18),
            (x, y, z + sz * 0.5 + 0.08), "dark", 0.02)
    # Raised radial access bridge and perimeter service rail.
    for x in (-6.5, 6.5):
        beam("AdvancedResearch_radial_support", (x, 0.9, 0.82), (x * 0.62, 0.9, 6.85), 0.15, "alloy", 12)
    beam("AdvancedResearch_upper_service_bridge", (-7.2, 0.9, 7.0), (7.2, 0.9, 7.0), 0.11, "amber", 12)
    cylinder("AdvancedResearch_globe_beacon", 0.12, 0.33, (0.0, 0.9, 14.045), "amber", 16)

def build_industrial_research_annex():
    name = "IndustrialResearchAnnex"
    base(name, 21.0, 17.0)
    # Three different research terraces; not a pair of mirror-image lab boxes.
    box("IndustrialAnnex_west_test_hall", (6.8, 10.0, 3.8), (-6.0, 0.15, 2.75), "steel", 0.10)
    box("IndustrialAnnex_west_roof", (7.1, 10.3, 0.22), (-6.0, 0.15, 4.75), "dark", 0.03)
    box("IndustrialAnnex_central_atrium", (5.2, 7.2, 5.7), (0.0, 0.30, 3.70), "glass", 0.10)
    box("IndustrialAnnex_atrium_roof", (5.55, 7.55, 0.24), (0.0, 0.30, 6.67), "alloy", 0.035)
    box("IndustrialAnnex_east_process_hall", (6.3, 9.2, 4.55), (6.0, 0.25, 3.10), "concrete", 0.10)
    box("IndustrialAnnex_east_roof", (6.6, 9.5, 0.24), (6.0, 0.25, 5.50), "dark", 0.03)
    # Two bridges sit at different elevations to reinforce the three-stage composition.
    box("IndustrialAnnex_lower_bridge", (3.8, 2.0, 0.48), (-3.7, -0.1, 4.85), "glass", 0.045)
    box("IndustrialAnnex_upper_bridge", (4.2, 1.9, 0.46), (3.4, 1.0, 6.45), "steel", 0.045)
    for x in (-4.8, 4.8):
        beam("IndustrialAnnex_bridge_pier", (x, -0.1, 0.85), (x, -0.1, 6.15), 0.11, "alloy", 12)
    # Exposed test vessels on the east terrace, with rings, side pipes and separate access.
    for index, (x, radius, height) in enumerate(((4.8, 0.95, 3.2), (7.2, 0.78, 2.6))):
        vessel_floor = 5.62
        vessel_top = vessel_floor + height
        cylinder("IndustrialAnnex_test_vessel", radius, height,
                 (x, 0.45, vessel_floor + height * 0.5), "glass", 24)
        ring("IndustrialAnnex_vessel_collar", radius * 1.05, 0.075,
             (x, 0.45, vessel_floor + height * 0.72), "amber")
        beam("IndustrialAnnex_vessel_service_pipe",
             (x, 0.45, vessel_top - 0.05), (x, 3.8, vessel_top - 0.05), 0.085, "alloy", 10)
    # A west-side pipe gallery and a raised rear maintenance walk.
    for y in (-3.2, 0.1, 3.4):
        beam("IndustrialAnnex_pipe_rack_upright", (-9.1, y, 0.85), (-9.1, y, 5.9), 0.11, "steel", 10)
    for z in (1.8, 3.0, 4.2, 5.4):
        beam("IndustrialAnnex_pipe_rack_header", (-9.1, -3.4, z), (-9.1, 3.7, z), 0.07, "alloy", 10)
    box("IndustrialAnnex_rear_catwalk", (1.0, 7.0, 0.18), (0.0, 5.0, 5.9), "dark", 0.025)
    for y in (2.0, 3.2, 4.4, 5.8):
        box("IndustrialAnnex_catwalk_post", (0.12, 0.12, 1.0), (0.55, y, 6.45), "steel", 0.012)
    beam("IndustrialAnnex_catwalk_rail", (0.55, 1.8, 6.95), (0.55, 6.0, 6.95), 0.05, "alloy", 8)
    # A compact roof mast completes the existing height envelope at exactly 9.75 m.
    beam("IndustrialAnnex_signal_mast", (0.0, 0.3, 6.72), (0.0, 0.3, 9.75), 0.08, "alloy", 12)
    # The roof mast penetrates the atrium roof; four radial braces physically join
    # the mast to the signal ring so the entire assembly belongs to the grounded body.
    ring("IndustrialAnnex_signal_ring", 0.34, 0.05, (0.0, 0.3, 8.9), "cyan")
    for start, end in (
        ((0.05, 0.3, 8.9), (0.33, 0.3, 8.9)),
        ((-0.05, 0.3, 8.9), (-0.33, 0.3, 8.9)),
        ((0.0, 0.35, 8.9), (0.0, 0.63, 8.9)),
        ((0.0, 0.25, 8.9), (0.0, -0.03, 8.9)),
    ):
        beam("IndustrialAnnex_signal_ring_brace", start, end, 0.04, "alloy", 10)

BUILDERS = [
    ("Hangar", (25.18, 19.18, 9.236), build_hangar),
    ("Warehouse", (20.18, 16.18, 8.021), build_warehouse),
    ("AdvancedResearchCenter", (23.18, 18.18, 14.211), build_advanced_research),
    ("IndustrialResearchAnnex", (21.18, 17.18, 9.75), build_industrial_research_annex),
]

def main():
    summary = []
    for name, dims, builder in BUILDERS:
        mk.reset_scene()
        make_materials("FRONTLINE_Q4_" + name)
        builder()
        out_dir = OUT / name
        out_dir.mkdir(parents=True, exist_ok=True)
        spec = {"name": name + "_Q4_Batch2", "units": "m",
                "overall": {"dims": list(dims), "tol": 0.03}, "ground": True}
        report_path = out_dir / "report.json"
        report = check_geometry.run(spec=spec, out_path=str(report_path), verbose=True)
        result = report.get("summary", {})
        size = report.get("overall", {}).get("size", [])
        print("Q4_BATCH2_GEOMETRY", name, json.dumps(result, sort_keys=True), size)
        if result.get("errors", 0) != 0 or result.get("warnings", 0) != 0:
            raise RuntimeError(name + " failed geometry QA: " + json.dumps(result))
        if len(size) != 3 or any(abs(float(a) - float(b)) > 0.03 for a, b in zip(size, dims)):
            raise RuntimeError(name + " dimensions do not match the Q3 manifest envelope: " + str(size))
        render_views.run(str(out_dir), mode="clay", res=256, sheet_name="clay_sheet.png")
        render_views.run(str(out_dir), mode="shaded", res=256, sheet_name="shaded_sheet.png")
        bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / "model.blend"), copy=True)
        summary.append({"name": name, "dimensions_m": dims, "summary": result,
                        "clay_sheet": str(out_dir / "clay_sheet.png"),
                        "shaded_sheet": str(out_dir / "shaded_sheet.png"),
                        "model": str(out_dir / "model.blend")})
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("FRONTLINE_Q4_ARCHITECTURE_BATCH2=PASS")

if __name__ == "__main__":
    main()
