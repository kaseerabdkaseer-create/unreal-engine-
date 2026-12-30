import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(args[args.index("--out") + 1]).resolve() if "--out" in args else Path("/tmp/frontline-q4-batch6")
OUT.mkdir(parents=True, exist_ok=True)
SKILL_ROOT = HERE.parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import modelkit as mk
import check_geometry
import render_views

PALETTE = {
    "dark": ((0.055, 0.070, 0.085), 0.58, 0.42),
    "steel": ((0.28, 0.34, 0.39), 0.78, 0.34),
    "alloy": ((0.62, 0.69, 0.72), 0.88, 0.28),
    "pale": ((0.72, 0.75, 0.74), 0.18, 0.58),
    "amber": ((0.96, 0.39, 0.07), 0.30, 0.38),
    "copper": ((0.52, 0.24, 0.10), 0.66, 0.42),
    "cyan": ((0.05, 0.52, 0.66), 0.38, 0.26),
    "blue": ((0.10, 0.28, 0.62), 0.42, 0.30),
    "glass": ((0.12, 0.34, 0.44), 0.18, 0.18),
    "white": ((0.86, 0.90, 0.92), 0.06, 0.66),
    "sand": ((0.58, 0.46, 0.29), 0.06, 0.82),
    "olive": ((0.24, 0.31, 0.18), 0.10, 0.74),
}

M = {}

def materials(prefix):
    global M
    M = {
        key: mk.material(prefix + "_" + key, color, roughness=roughness,
                        metallic=metallic, variation=0.08, bump=0.025, scale=15.0)
        for key, (color, metallic, roughness) in PALETTE.items()
    }

def box(name, size, loc, mat="steel", bevel=0.02, rotation=(0, 0, 0)):
    obj = mk.box(name, size, location=loc, rotation=rotation)
    obj.data.materials.append(M[mat])
    mk.finish(obj, bevel=min(bevel, min(size) * 0.12), segments=3, angle=35)
    return obj

def cylinder(name, radius, depth, loc, mat="steel", segments=24,
             radius_top=None, rotation=(0, 0, 0), bevel=0.008):
    obj = mk.cylinder(name, radius, depth, location=loc, segments=segments,
                      radius_top=radius_top, rotation=rotation)
    obj.data.materials.append(M[mat])
    mk.finish(obj, bevel=bevel, segments=2, angle=38)
    return obj

def beam(name, start, end, radius=0.055, mat="alloy", segments=10):
    a, b = Vector(start), Vector(end)
    d = b - a
    obj = mk.cylinder(name, radius, d.length, location=(a + b) * 0.5,
                      segments=segments)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = d.to_track_quat("Z", "Y")
    obj.data.materials.append(M[mat])
    mk.finish(obj, bevel=min(0.008, radius * 0.16), segments=2, angle=38)
    return obj

def ring(name, major, minor, loc, mat="cyan", rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, major_segments=32,
        minor_segments=8, location=loc,
        rotation=tuple(math.radians(v) for v in rotation)
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(M[mat])
    mk.finish(obj, bevel=0.0, weighted_normals=True)
    return obj

def base(name, x, y, accent="alloy"):
    # The lower plate is the shared physical anchor for every visual part.
    box(name + "_mount_pad", (x, y, 0.34), (0, 0, 0.17), "dark", 0.045)
    box(name + "_mount_trim", (x - 0.10, y - 0.10, 0.10),
        (0, 0, 0.31), accent, 0.018)

def build_anvil_core():
    n = "AnvilCore"
    base(n, 2.8, 2.4, "amber")
    box(n + "_armoured_shell", (1.95, 1.72, 0.82), (0, 0, 0.68), "steel", 0.10)
    box(n + "_upper_keel", (1.55, 1.48, 0.22), (0, 0, 1.18), "dark", 0.035)
    cylinder(n + "_energy_column", 0.43, 0.96, (0, 0, 1.20), "amber", 20)
    cylinder(n + "_upper_lens", 0.30, 0.22, (0, 0, 1.79), "white", 20)
    for side in (-1, 1):
        x = side * 0.82
        box(n + "_side_thermal_panel", (0.20, 1.05, 0.60),
            (x, -0.14, 0.83), "copper", 0.025)
        for z in (0.62, 0.82, 1.02):
            box(n + "_status_strip", (0.22, 0.52, 0.055),
                (x + side * 0.015, -0.15, z), "amber", 0.008)
    for y in (-0.72, 0.72):
        beam(n + "_keel_support", (-0.66, y, 0.32), (0.66, y, 0.32),
             0.055, "alloy", 8)

def build_foundry_wave():
    n = "FoundryWave"
    base(n, 2.6, 1.9, "amber")
    box(n + "_central_pedestal", (1.25, 1.05, 0.62), (0, 0, 0.62), "copper", 0.07)
    box(n + "_front_identity_panel", (0.78, 0.10, 0.42),
        (0, -0.54, 0.66), "amber", 0.018)
    ring(n + "_impact_loop", 0.78, 0.075, (0, 0, 1.25), "amber", (90, 0, 0))
    ring(n + "_inner_loop", 0.48, 0.045, (0, 0, 1.25), "white", (90, 0, 0))
    for x in (-0.78, 0.78):
        beam(n + "_loop_pylon", (x, 0, 0.30), (x, 0, 1.25),
             0.085, "alloy", 10)
        cylinder(n + "_pylon_cuff", 0.15, 0.16, (x, 0, 0.72), "dark", 16)
    beam(n + "_lower_cross_link", (-0.78, 0, 0.58), (0.78, 0, 0.58),
         0.075, "copper", 10)

def build_breach_resonator():
    n = "BreachResonator"
    base(n, 3.0, 2.4, "amber")
    box(n + "_wide_platform", (2.1, 1.62, 0.42), (0, 0, 0.55), "steel", 0.07)
    box(n + "_front_glow_band", (1.50, 0.10, 0.18),
        (0, -0.82, 0.58), "amber", 0.012)
    ring(n + "_resonance_frame", 0.92, 0.095, (0, 0, 1.20), "alloy", (90, 0, 0))
    ring(n + "_inner_resonance", 0.60, 0.055, (0, 0, 1.20), "amber", (90, 0, 0))
    for x in (-0.92, 0.92):
        beam(n + "_frame_support", (x, 0, 0.30), (x, 0, 1.20),
             0.10, "copper", 10)
        cylinder(n + "_support_collar", 0.17, 0.20, (x, 0, 0.82), "amber", 16)
    for y in (-0.55, 0.55):
        beam(n + "_platform_cross_member", (-0.80, y, 0.79),
             (0.80, y, 0.79), 0.045, "alloy", 8)

def build_vector_burst():
    n = "VectorBurst"
    base(n, 2.8, 1.6, "blue")
    box(n + "_central_spine", (1.95, 0.76, 0.48), (0, 0, 0.58), "steel", 0.07)
    box(n + "_top_glass", (1.35, 0.56, 0.10), (0, 0, 0.86), "glass", 0.025)
    for x in (-0.78, 0.78):
        box(n + "_light_rail", (0.22, 0.32, 1.22), (x, 0, 0.91),
            "alloy", 0.035)
        box(n + "_cyan_face", (0.12, 0.34, 0.86), (x, 0, 0.93),
            "cyan", 0.018)
        for z in (0.55, 0.91, 1.27):
            cylinder(n + "_rail_node", 0.10, 0.12, (x, 0, z), "white", 12)
    beam(n + "_rear_bridge", (-0.78, 0.30, 1.48), (0.78, 0.30, 1.48),
         0.055, "blue", 8)

def build_mark_prism():
    n = "MarkPrism"
    base(n, 2.0, 1.8, "blue")
    cylinder(n + "_crystal_pedestal", 0.38, 0.72, (0, 0, 0.67), "steel", 20)
    cylinder(n + "_signal_crystal", 0.42, 1.16, (0, 0, 1.54),
             "cyan", 8, radius_top=0.055, bevel=0.0)
    ring(n + "_mark_halo", 0.56, 0.045, (0, 0, 1.22), "white")
    for x, y in ((0.56, 0), (-0.56, 0), (0, 0.56), (0, -0.56)):
        beam(n + "_halo_spoke", (0, 0, 1.22), (x, y, 1.22),
             0.035, "alloy", 8)
    for x in (-0.62, 0.62):
        box(n + "_side_keel", (0.18, 0.46, 0.76), (x, 0, 0.68),
            "dark", 0.02)

def build_slipstream_arc():
    n = "SlipstreamArc"
    base(n, 2.8, 1.5, "blue")
    box(n + "_center_hub", (1.00, 0.72, 0.56), (0, 0, 0.62), "steel", 0.07)
    ring(n + "_flow_loop", 0.63, 0.075, (0, 0, 0.95), "cyan", (0, 90, 0))
    for x in (-0.92, 0.92):
        beam(n + "_swept_support", (x, 0, 0.30), (x * 0.58, 0, 1.38),
             0.075, "alloy", 10)
        box(n + "_side_fin", (0.18, 0.40, 0.82), (x, 0, 0.83),
            "blue", 0.025)
    for x in (-0.36, 0.36):
        cylinder(n + "_flow_node", 0.12, 0.20, (x, -0.18, 0.93), "white", 12)

def build_spectrum_pulse():
    n = "SpectrumPulse"
    base(n, 2.3, 2.0, "cyan")
    cylinder(n + "_central_signal_spine", 0.18, 1.60, (0, 0, 1.0), "alloy", 20)
    for z, radius in ((0.80, 0.72), (1.22, 0.62), (1.64, 0.50)):
        ring(n + "_pulse_orbit", radius, 0.055, (0, 0, z), "cyan")
        for dx, dy in ((radius, 0), (-radius, 0), (0, radius), (0, -radius)):
            beam(n + "_orbit_spoke", (0, 0, z), (dx, dy, z),
                 0.030, "white", 8)
    cylinder(n + "_top_signal_cap", 0.24, 0.18, (0, 0, 1.82), "white", 16)

def build_aegis_lattice():
    n = "AegisLattice"
    base(n, 2.2, 1.9, "cyan")
    corners = ((-0.72, -0.56), (0.72, -0.56), (-0.72, 0.56), (0.72, 0.56))
    for x, y in corners:
        beam(n + "_lattice_upright", (x, y, 0.30), (x * 0.82, y * 0.82, 1.88),
             0.055, "alloy", 8)
    beam(n + "_upper_cross_x", (-0.58, 0, 1.64), (0.58, 0, 1.64),
         0.045, "cyan", 8)
    beam(n + "_upper_cross_y", (0, -0.48, 1.64), (0, 0.48, 1.64),
         0.045, "cyan", 8)
    beam(n + "_front_lattice", (-0.59, -0.46, 0.62), (0.59, -0.46, 1.52),
         0.045, "white", 8)
    beam(n + "_front_lattice", (0.59, -0.46, 0.62), (-0.59, -0.46, 1.52),
         0.045, "white", 8)
    beam(n + "_rear_lattice", (-0.59, 0.46, 0.62), (0.59, 0.46, 1.52),
         0.045, "cyan", 8)
    beam(n + "_rear_lattice", (0.59, 0.46, 0.62), (-0.59, 0.46, 1.52),
         0.045, "cyan", 8)
    cylinder(n + "_shield_core", 0.22, 1.34, (0, 0, 1.02), "glass", 16)

def build_echo_prism():
    n = "EchoPrism"
    base(n, 2.2, 2.0, "cyan")
    box(n + "_crystal_cradle", (1.42, 1.22, 0.34), (0, 0, 0.50), "steel", 0.06)
    for x, height, radius in ((-0.48, 1.44, 0.25), (0.0, 1.70, 0.31), (0.48, 1.32, 0.23)):
        cylinder(n + "_prism", radius, height, (x, 0, 0.34 + height * 0.5),
                 "cyan" if x == 0 else "glass", 7, radius_top=0.035, bevel=0.0)
        cylinder(n + "_prism_collar", radius * 1.18, 0.12,
                 (x, 0, 0.48), "alloy", 12)
    ring(n + "_echo_halo", 0.72, 0.045, (0, 0, 1.55), "white")
    for x in (-0.72, 0.72):
        beam(n + "_halo_stem", (x, 0, 0.30), (x, 0, 1.55),
             0.045, "alloy", 8)

BUILDERS = [
    ("AnvilCore", (2.8, 2.4, 1.90), build_anvil_core),
    ("FoundryWave", (2.6, 1.9, 2.10), build_foundry_wave),
    ("BreachResonator", (3.0, 2.4, 2.215), build_breach_resonator),
    ("VectorBurst", (2.8, 1.6, 1.535), build_vector_burst),
    ("MarkPrism", (2.0, 1.8, 2.00), build_mark_prism),
    ("SlipstreamArc", (2.8, 1.5, 1.655), build_slipstream_arc),
    ("SpectrumPulse", (2.3, 2.0, 1.91), build_spectrum_pulse),
    ("AegisLattice", (2.2, 1.9, 1.91), build_aegis_lattice),
    ("EchoPrism", (2.2, 2.0, 1.925), build_echo_prism),
]

def main():
    summary = []
    for name, dims, builder in BUILDERS:
        mk.reset_scene()
        materials("FRONTLINE_Q4_BATCH6_" + name)
        builder()
        out = OUT / name
        out.mkdir(parents=True, exist_ok=True)
        spec = {
            "name": name + "_Q4_Batch6", "units": "m",
            "overall": {"dims": list(dims), "tol": 0.04}, "ground": True
        }
        report = check_geometry.run(
            spec=spec, out_path=str(out / "report.json"), verbose=True
        )
        result = report.get("summary", {})
        actual = report.get("overall", {}).get("size", [])
        print("Q4_BATCH6_GEOMETRY", name, json.dumps(result, sort_keys=True), actual)
        if result.get("errors", 0) != 0 or result.get("warnings", 0) != 0:
            raise RuntimeError(name + " failed geometry QA: " + json.dumps(result))
        if len(actual) != 3 or any(abs(float(a) - float(b)) > 0.04 for a, b in zip(actual, dims)):
            raise RuntimeError(name + " dimensions differ from manifest: " + str(actual))
        render_views.run(str(out), mode="clay", res=320, sheet_name="clay_sheet.png")
        render_views.run(str(out), mode="shaded", res=320, sheet_name="shaded_sheet.png")
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "model.blend"), copy=True)
        summary.append({"name": name, "dimensions_m": dims, "summary": result})
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("FRONTLINE_Q4_FICTIONAL_EQUIPMENT_BATCH6=PASS")

if __name__ == "__main__":
    main()
