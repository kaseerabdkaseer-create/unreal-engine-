"""FRONTLINE Q4: twenty-four original RTS unit silhouettes for three doctrines.

All add-on modules are fictional, abstract visual systems. No real-world weapon
geometry, construction detail or operation is represented.
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg_value(flag, default):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else default

ARMY = arg_value("--army", "industrial")
OUT = Path(arg_value("--out", "/tmp/frontline-q4-units")).resolve()
ONLY = [value.strip() for value in arg_value("--only", "").split(",") if value.strip()]
OUT.mkdir(parents=True, exist_ok=True)

SKILL_ROOT = HERE.parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import modelkit as mk
import check_geometry
import render_views

PALETTES = {
    "industrial": {
        "dark": ((0.055,0.065,0.073),0.60,0.42),
        "steel": ((0.27,0.33,0.37),0.78,0.36),
        "alloy": ((0.66,0.70,0.69),0.86,0.30),
        "concrete": ((0.61,0.63,0.59),0.10,0.82),
        "amber": ((0.95,0.38,0.06),0.28,0.40),
        "copper": ((0.53,0.24,0.11),0.62,0.45),
        "white": ((0.88,0.88,0.82),0.06,0.65),
        "glass": ((0.10,0.24,0.28),0.16,0.23),
    },
    "rapid": {
        "dark": ((0.06,0.08,0.08),0.48,0.44),
        "steel": ((0.29,0.34,0.31),0.65,0.38),
        "alloy": ((0.69,0.70,0.62),0.78,0.30),
        "sand": ((0.64,0.51,0.31),0.04,0.82),
        "olive": ((0.27,0.34,0.18),0.09,0.74),
        "blue": ((0.09,0.25,0.50),0.43,0.32),
        "cyan": ((0.06,0.51,0.63),0.31,0.28),
        "glass": ((0.07,0.28,0.35),0.16,0.22),
        "white": ((0.88,0.88,0.79),0.05,0.66),
    },
    "signal": {
        "dark": ((0.045,0.065,0.08),0.54,0.40),
        "steel": ((0.31,0.39,0.43),0.74,0.32),
        "alloy": ((0.71,0.76,0.76),0.84,0.27),
        "pale": ((0.83,0.86,0.85),0.08,0.68),
        "glass": ((0.08,0.30,0.39),0.19,0.20),
        "cyan": ((0.07,0.56,0.72),0.38,0.25),
        "blue": ((0.11,0.28,0.62),0.44,0.30),
        "white": ((0.94,0.96,0.96),0.04,0.62),
    },
}
ACCENT = {"industrial":"amber","rapid":"cyan","signal":"cyan"}
PRIMARY = {"industrial":"steel","rapid":"olive","signal":"pale"}
M = {}

def make_materials(prefix, army):
    global M
    M = {}
    for key, (colour, metallic, roughness) in PALETTES[army].items():
        M[key] = mk.material(
            prefix + "_" + key, colour, roughness=roughness, metallic=metallic,
            variation=0.07, bump=0.025, scale=18.0
        )

def box(name, size, loc, mat, bevel=0.025, rotation=(0,0,0)):
    obj = mk.box(name, size, location=loc, rotation=rotation)
    obj.data.materials.append(M[mat])
    mk.finish(obj, bevel=min(bevel, min(size)*0.12), segments=3, angle=35)
    return obj

def cylinder(name, radius, depth, loc, mat, segments=20, radius_top=None, rotation=(0,0,0)):
    obj = mk.cylinder(name, radius, depth, location=loc, segments=segments,
                      radius_top=radius_top, rotation=rotation)
    obj.data.materials.append(M[mat])
    mk.finish(obj, bevel=min(0.01,radius*0.08), segments=2, angle=38)
    return obj

def beam(name, start, end, radius=0.055, mat="alloy", segments=10):
    a,b = Vector(start),Vector(end)
    d = b-a
    obj = mk.cylinder(name,radius,d.length,location=(a+b)*0.5,segments=segments)
    obj.rotation_mode="QUATERNION"
    obj.rotation_quaternion=d.to_track_quat("Z","Y")
    obj.data.materials.append(M[mat])
    mk.finish(obj,bevel=min(0.008,radius*0.16),segments=2,angle=38)
    return obj

def ring(name,major,minor,loc,mat,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major,minor_radius=minor,major_segments=28,minor_segments=8,
        location=loc,rotation=tuple(math.radians(v) for v in rotation)
    )
    obj=bpy.context.object
    obj.name=name
    obj.data.materials.append(M[mat])
    mk.finish(obj,bevel=0.0,weighted_normals=True)
    return obj

def build_hull_shell(name, L, W, army, shape="heavy"):
    """Build a role-specific, asymmetrical primary hull within the shared unit envelope."""
    profiles = {
        # Industrial: dense armour, reinforced noses, heavy carriers and a distinct airframe.
        "anchor":       (0.46,0.46,0.43,0.43,0.35,0.35,0.35,0.35,0.52,1.90),
        "frontshield":  (0.41,0.49,0.40,0.43,0.24,0.37,0.29,0.34,0.52,1.88),
        "supportframe": (0.36,0.43,0.38,0.40,0.28,0.36,0.30,0.34,0.54,1.82),
        "siegering":    (0.48,0.48,0.45,0.45,0.39,0.39,0.40,0.40,0.54,1.96),
        "cargo":        (0.47,0.49,0.42,0.44,0.34,0.45,0.36,0.37,0.68,1.92),
        "repair":       (0.40,0.47,0.39,0.41,0.30,0.41,0.31,0.34,0.52,1.78),
        "carrier":      (0.49,0.49,0.46,0.46,0.43,0.43,0.42,0.42,0.52,1.88),
        "airlift":      (0.42,0.48,0.34,0.36,0.29,0.39,0.29,0.31,0.54,1.72),
        # Rapid: compact scouts, elongated relay chassis, asymmetric flankers and utility bodies.
        "courier":      (0.43,0.42,0.40,0.38,0.31,0.34,0.32,0.30,0.52,1.70),
        "relay":        (0.49,0.45,0.32,0.33,0.42,0.36,0.26,0.28,0.50,1.62),
        "flanker":      (0.39,0.48,0.34,0.36,0.25,0.40,0.27,0.31,0.52,1.72),
        "pathfinder":   (0.45,0.45,0.34,0.34,0.32,0.32,0.27,0.27,0.52,1.78),
        "recovery":     (0.48,0.48,0.44,0.42,0.39,0.40,0.39,0.37,0.50,1.75),
        "light":        (0.38,0.42,0.35,0.34,0.26,0.31,0.27,0.27,0.52,1.65),
        "skimmer":      (0.504,0.504,0.24,0.28,0.22,0.35,0.20,0.24,1.10,2.42),
        "builder":      (0.46,0.46,0.41,0.41,0.35,0.37,0.34,0.34,0.52,1.82),
        # Signal: distinct research, shielding, transport and observation hull proportions.
        "array":        (0.38,0.38,0.34,0.34,0.29,0.29,0.28,0.28,0.64,1.85),
        "pulse":        (0.46,0.46,0.40,0.40,0.38,0.38,0.34,0.34,0.64,1.95),
        "shield":       (0.49,0.49,0.47,0.47,0.42,0.42,0.43,0.43,0.66,1.90),
        "analyst":      (0.38,0.43,0.35,0.36,0.28,0.35,0.29,0.30,0.64,1.75),
        "coordinator":  (0.42,0.42,0.40,0.40,0.32,0.32,0.35,0.35,0.64,1.82),
        "simulation":   (0.47,0.47,0.43,0.43,0.39,0.39,0.38,0.38,0.66,1.88),
        "transport":    (0.48,0.48,0.34,0.34,0.42,0.42,0.30,0.30,0.62,1.75),
        "observer":     (0.46,0.44,0.30,0.32,0.28,0.37,0.24,0.28,1.15,2.42),
    }
    if shape not in profiles:
        raise ValueError("Missing role-specific hull profile: " + shape)
    fbx, rbx, fby, rby, ftx, rtx, fty, rty, z0, z1 = profiles[shape]
    verts = [
        (-L*fbx, -W*fby, z0), (L*rbx, -W*rby, z0),
        (L*rbx, W*rby, z0), (-L*fbx, W*fby, z0),
        (-L*ftx, -W*fty, z1), (L*rtx, -W*rty, z1),
        (L*rtx, W*rty, z1), (-L*ftx, W*fty, z1),
    ]
    faces = [
        (3, 2, 1, 0), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    mesh = bpy.data.meshes.new(name + "_hull_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name + "_sloped_hull", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(M[PRIMARY[army]])
    mk.finish(obj, bevel=0.055, segments=3, angle=35)
    return obj


def add_tapered_role_cabin(name,size,loc,mat):
    """Create a forward-sloped crew/sensor cabin; the nose faces local -X."""
    sx,sy,sz=size
    cx,cy,cz=loc
    z0=cz-sz*0.5
    z1=cz+sz*0.5
    # The upper front is set rearward, creating a readable sloped windscreen plane.
    verts=[
        (cx-sx*0.50,cy-sy*0.50,z0),
        (cx+sx*0.50,cy-sy*0.50,z0),
        (cx+sx*0.50,cy+sy*0.50,z0),
        (cx-sx*0.50,cy+sy*0.50,z0),
        (cx-sx*0.30,cy-sy*0.40,z1),
        (cx+sx*0.40,cy-sy*0.40,z1),
        (cx+sx*0.40,cy+sy*0.40,z1),
        (cx-sx*0.30,cy+sy*0.40,z1),
    ]
    faces=[
        (3,2,1,0),(4,5,6,7),
        (0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),
    ]
    mesh=bpy.data.meshes.new(name+"_tapered_cabin_mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.validate()
    mesh.update()
    obj=bpy.data.objects.new(name+"_tapered_cabin",mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(M[mat])
    mk.finish(obj,bevel=0.045,segments=3,angle=35)
    return obj


def base_unit(name,L,W,H,army,style):
    # Safe material default for all doctrine/style combinations. Individual
    # doctrines may override it below (for example Rapid sand, Signal observer steel).
    cabin_mat = "steel"
    # The three doctrines now have genuinely different mobility silhouettes.
    # No shared oversized ground plate: the hull sits on visible running gear.
    if army=="industrial":
        box(name+"_lower_chassis_spine",(L*0.62,W*0.52,0.28),(0,0,0.53),"dark",0.04)
        build_hull_shell(name,L,W,army,style)
        # Two long, exposed tracked assemblies run along the vehicle sides.
        for side in (-1,1):
            y=side*W*0.40
            # Narrow side rail leaves the rollers exposed instead of burying them
            # inside a solid slab; the outer roller faces remain within the width envelope.
            box(name+"_track_housing",(L-0.02,W*0.09,0.40),(0,y,0.33),"dark",0.045)
            for x in (-L*0.34,-L*0.17,0,L*0.17,L*0.34):
                cylinder(name+"_track_roller",0.205,W*0.08,(x,side*W*0.46,0.205),"steel",16,rotation=(90,0,0))
                cylinder(name+"_roller_hub",0.105,W*0.035,(x,side*W*0.482,0.205),"amber",12,rotation=(90,0,0))
            box(name+"_track_upper_guard",(L-0.02,W*0.14,0.12),(0,side*W*0.42,0.55),"alloy",0.025)
            box(name+"_track_fender",(L*0.88,W*0.05,0.10),(0,side*W*0.45,0.64),"steel",0.02)
            # Structural suspension ties overlap both the tapered hull and the
            # side track assembly; this prevents each track from becoming a
            # disconnected mesh island in the geometry audit.
            for x in (-L*0.26,L*0.26):
                box(name+"_track_suspension_tie",(L*0.14,W*0.30,0.18),
                    (x,side*W*0.32,0.52),"steel",0.025)
        if style == "airlift":
            # The airframe uses lift pads and landing skids, not a tank track assembly.
            track_parts = (
                name+"_track_housing", name+"_track_roller", name+"_roller_hub",
                name+"_track_upper_guard", name+"_track_fender",
                name+"_track_suspension_tie",
            )
            for obj in list(bpy.context.scene.objects):
                if obj.name.startswith(track_parts):
                    bpy.data.objects.remove(obj, do_unlink=True)
            for side in (-1,1):
                box(name+"_airlift_landing_skid",(L-0.02,0.12,0.12),
                    (0,side*(W*0.5-0.20),0.06),"dark",0.025)
                for sx in (-1,1):
                    for sy in (-1,1):
                        px=sx*(L*0.5-0.25)
                        py=sy*(W*0.5-0.20)
                        box(name+"_airlift_lift_pad",(0.50,0.40,0.26),(px,py,0.13),"steel",0.035)
                        ring(name+"_airlift_lift_ring",0.15,0.035,(px,py,0.29),"amber")
                        beam(name+"_airlift_lift_strut",(px,py,0.25),(px*0.55,py*0.42,0.96),
                             0.07,"alloy",10)
        cabin_size=(L*0.40,W*0.48,0.76)
        cabin_loc=(-L*0.055,0.025,2.02)
        if style == "cargo":
            cabin_loc=(-L*0.31,0.0,2.10)
        cabin_mat="steel"
    elif army=="rapid":
        box(name+"_light_chassis_spine",(L*0.56,W*0.40,0.22),(0,0,0.52),"dark",0.035)
        build_hull_shell(name,L,W,army,style)
        # Two crossmembers tie both running rails into the central hull and frame.
        for x in (-L*0.26,L*0.26):
            box(name+"_suspension_crossmember",(L*0.18,W*0.80,0.24),(x,0,0.48),"dark",0.035)
        # Four clearly separated wheel stations per side define the fast faction.
        for side in (-1,1):
            y=side*W*0.42
            box(name+"_light_running_rail",(L-0.02,W*0.12,0.19),(0,y,0.30),"sand",0.03)
            wheel_layouts = {
                "courier":(-0.28,0.28),
                "relay":(-0.34,-0.12,0.12,0.34),
                "flanker":(-0.34,-0.12,0.20,0.34),
                "pathfinder":(-0.32,0.0,0.32),
                "recovery":(-0.34,-0.12,0.12,0.34),
                "light":(-0.29,0.29),
                "skimmer":(-0.30,0.30),
                "builder":(-0.33,-0.11,0.11,0.33),
            }
            wheel_radii = {"courier":0.18,"relay":0.18,"flanker":0.19,"pathfinder":0.18,
                           "recovery":0.24,"light":0.16,"skimmer":0.20,"builder":0.20}
            for fraction in wheel_layouts[style]:
                x=L*fraction
                radius=wheel_radii[style]
                cylinder(name+"_light_wheel",radius,W*0.12,(x,y,radius),"dark",20,rotation=(90,0,0))
                cylinder(name+"_wheel_lens",radius*0.34,0.035,(x,side*W*0.465,radius),"cyan",12,rotation=(90,0,0))
            box(name+"_wheel_arch",(L*0.76,W*0.16,0.11),(0,side*W*0.42,0.45),"alloy",0.025)
            # RecoveryCarrier and ForwardBuilder fins extend down to the rapid crossmember.
            fin_z=0.78 if style in ("recovery","builder") else 0.98
            box(name+"_side_velocity_fin",(L*0.22,0.12,0.34),(side*L*0.22,side*W*0.31,fin_z),
                "blue",0.018,rotation=(0,side*7,side*5))
        if style == "skimmer":
            # CargoSkimmer is a lift craft; remove the road-wheel kit and use four connected lift pods.
            wheel_parts = (name+"_suspension_crossmember",name+"_light_running_rail",
                           name+"_light_wheel",name+"_wheel_lens",name+"_wheel_arch",
                           name+"_side_velocity_fin")
            for obj in list(bpy.context.scene.objects):
                if obj.name.startswith(wheel_parts):
                    bpy.data.objects.remove(obj, do_unlink=True)
            # Four ducted lift fans sit into the wings. Each pod overlaps the
            # wing volume so the fan hardware is structurally connected.
            for fore in (-1,1):
                for side in (-1,1):
                    px=fore*L*0.13
                    py=side*W*0.34
                    box(name+"_skimmer_lift_nacelle",(0.78,0.78,0.56),
                        (px,py,1.94),"dark",0.085)
                    ring(name+"_skimmer_lift_guard",0.34,0.06,
                         (px,py,2.235),"alloy")
                    cylinder(name+"_skimmer_lift_fan_hub",0.15,0.11,
                             (px,py,2.24),"cyan",20)
                    for blade_index in range(4):
                        angle=blade_index*90.0
                        a=math.radians(angle)
                        bx=px+math.cos(a)*0.15
                        by=py+math.sin(a)*0.15
                        box(name+"_skimmer_lift_fan_blade",(0.095,0.38,0.035),
                            (bx,by,2.30),"steel",0.012,rotation=(0.0,0.0,angle))
        cabin_size=(L*0.36,W*0.42,0.70)
        cabin_loc=(-L*0.08,0.035,1.94)
        if style == "skimmer":
            cabin_loc=(-L*0.21,0.0,2.55)
        cabin_mat="sand"
    else:
        # A compact suspended hull, separated from its four luminous lift pods.
        box(name+"_hover_keel",(L*0.52,W*0.46,0.22),(0,0,0.78),"dark",0.04)
        build_hull_shell(name,L,W,army,style)
        if style=="observer":
            # Broad mission fairings overlap the central hull and stay inside the width envelope.
            for side in (-1,1):
                box(name+"_observer_mission_fairing",(L*0.30,W*0.16,0.66),
                    (L*0.12,side*W*0.38,1.62),"steel",0.06)
                box(name+"_observer_sensor_panel",(L*0.18,0.055,0.22),
                    (L*0.12,side*(W*0.38+W*0.075),1.74),"cyan",0.014)
        lift_profiles = {
            "array":(0.44,0.34,0.22),"pulse":(0.68,0.40,0.26),
            "shield":(0.76,0.52,0.30),"analyst":(0.40,0.30,0.22),
            "coordinator":(0.56,0.40,0.26),"simulation":(0.64,0.46,0.28),
            "transport":(0.72,0.42,0.28),"observer":(0.92,0.72,0.48),
        }
        pod_l,pod_w,pod_h=lift_profiles[style]
        core_r=min(pod_l,pod_w)*0.30
        for side in (-1,1):
            for fore in (-1,1):
                x=side*(L*0.5-pod_l*0.5)
                y=fore*(W*0.5-pod_w*0.5)
                box(name+"_hover_pod",(pod_l,pod_w,pod_h),(x,y,pod_h*0.5),"steel",0.04)
                cylinder(name+"_hover_core",core_r,pod_h,(x,y,pod_h*0.70),"glass",16)
                ring(name+"_hover_halo",core_r*1.22,0.04,(x,y,pod_h+0.07),"cyan")
                beam(name+"_hover_link",(x,y,pod_h+0.04),(x*0.45,y*0.34,0.82),
                     0.13 if style=="observer" else 0.09,"alloy",12)
                if style=="observer":
                    beam(name+"_observer_keel_riser",(x*0.45,y*0.34,0.82),
                         (x*0.30,y*0.22,1.25),0.13,"alloy",12)
        cabin_size=(L*0.37,W*0.44,0.72)
        cabin_loc=(-L*0.05,0.035,2.03)
        if style == "observer":
            cabin_loc=(-L*0.20,0.035,2.56)
            cabin_mat="steel"

    # Role-specific cabin proportions reinforce the primary silhouette at RTS zoom.
    cabin_profiles = {
        "anchor":(0.40,0.46,0.76),"frontshield":(0.33,0.42,0.74),
        "supportframe":(0.30,0.43,0.64),"siegering":(0.34,0.43,0.70),
        "cargo":(0.33,0.54,1.15),"repair":(0.31,0.42,0.64),
        "carrier":(0.34,0.42,0.68),"airlift":(0.36,0.38,0.74),
        "courier":(0.34,0.42,0.62),"relay":(0.28,0.34,0.54),
        "flanker":(0.32,0.38,0.60),"pathfinder":(0.29,0.36,0.58),
        "recovery":(0.34,0.40,0.64),"light":(0.28,0.36,0.54),
        "skimmer":(0.46,0.44,1.14),"builder":(0.34,0.42,0.66),
        "array":(0.27,0.34,0.58),"pulse":(0.32,0.40,0.68),
        "shield":(0.34,0.42,0.70),"analyst":(0.35,0.44,0.66),
        "coordinator":(0.30,0.38,0.60),"simulation":(0.34,0.42,0.70),
        "transport":(0.42,0.46,0.82),"observer":(0.40,0.50,1.00),
    }
    cabin_l,cabin_w,cabin_h=cabin_profiles[style]
    cabin_size=(L*cabin_l,W*cabin_w,cabin_h)

    # Doctrine-specific structural masses enlarge the actual hull read,
    # rather than relying on rings, masts or colour to imply vehicle identity.
    if army == "industrial":
        for side in (-1, 1):
            box(name+"_armoured_hull_cheek",(L*0.72,W*0.14,0.50),
                (0,side*W*0.30,1.10),"dark",0.055)
            box(name+"_upper_track_shoulder",(L*0.58,W*0.08,0.16),
                (0,side*W*0.37,1.42),"alloy",0.025)
    elif army == "rapid":
        if style != "skimmer":
            for side in (-1, 1):
                box(name+"_mobility_sponson",(L*0.28,W*0.12,0.36),
                    (side*L*0.20,side*W*0.29,1.06),"sand",0.04)
                signal_y=side*W*(0.28 if style=="builder" else 0.35)
                box(name+"_sponson_signal",(L*0.17,0.045,0.10),
                    (side*L*0.20,signal_y,1.10),"cyan",0.012)
    else:
        for side in (-1, 1):
            box(name+"_hover_hull_fairing",(L*0.24,W*0.14,0.46),
                (side*L*0.20,side*W*0.25,1.10),"steel",0.045)
            box(name+"_hover_fairing_glass",(L*0.16,0.05,0.18),
                (side*L*0.20,side*W*0.325,1.34),"glass",0.015)

    # Raised crew/systems cabin, inset into the hull roof instead of sitting on
    # a stack of identical square slabs.
    glass_mat="amber" if army=="industrial" else "blue" if army=="rapid" else "cyan"
    if style in ("cargo","skimmer","observer"):
        add_tapered_role_cabin(name,cabin_size,cabin_loc,cabin_mat)
        front_x=cabin_loc[0]-cabin_size[0]*0.40
        box(name+"_front_glass",(0.065,cabin_size[1]*0.68,cabin_size[2]*0.46),
            (front_x,cabin_loc[1],cabin_loc[2]+0.02),glass_mat,0.012)
    else:
        box(name+"_upper_cabin",cabin_size,cabin_loc,cabin_mat,0.065)
        cabin_front=cabin_loc[1]-cabin_size[1]*0.5
        box(name+"_front_glass",(cabin_size[0]*0.72,0.055,0.22),
            (cabin_loc[0],cabin_front-0.015,cabin_loc[2]+0.035),glass_mat,0.012)
    if style == "cargo":
        box(name+"_hauler_nose_bumper",(0.26,W*0.50,0.22),(-L*0.43,0.0,0.78),"dark",0.03)
    else:
        box(name+"_front_bumper",(L*0.42,0.18,0.20),(0,-W*0.26,1.08),ACCENT[army],0.025)

    # Inset access panels and service modules follow each body's side contour.
    if style != "cargo":
        for side in (-1,1):
            if army in ("rapid", "signal"):
                x=side*L*0.16
                y=side*W*0.25
                status_y=side*W*0.30
            else:
                x=-L*0.06
                y=side*W*0.22
                status_y=side*W*0.27
            pod_mat="dark" if army!="rapid" else "sand"
            box(name+"_side_service_pod",(L*0.21,W*0.12,0.38),(x,y,1.22),pod_mat,0.04)
            box(name+"_side_status_strip",(L*0.15,0.045,0.085),(x,status_y,1.26),ACCENT[army],0.012)
    return cabin_size,cabin_loc

def add_beacon(name,L,W,H,xy,army,mat=None):
    x,y=xy
    accent=mat or ACCENT[army]
    # The mast begins inside the cabin and its cap closes exactly at H.
    beam(name+"_signal_stem",(x,y,1.45),(x,y,H-0.07),0.065,accent,10)
    cylinder(name+"_signal_collar",0.17,0.16,(x,y,H-0.52),"alloy",16)
    box(name+"_signal_cap",(0.25,0.25,0.06),(x,y,H-0.03),accent,0.01)

def add_arch(name,L,W,H,army,orientation="x",accent=None):
    accent=accent or ACCENT[army]
    ztop=H-0.24
    zbottom=1.25
    if orientation=="x":
        for x in (-L*0.25,L*0.25):
            beam(name+"_arch_upright",(x,0,zbottom),(x,0,ztop),0.085,"alloy",10)
        beam(name+"_arch_header",(-L*0.25,0,ztop),(L*0.25,0,ztop),0.10,accent,12)
        beam(name+"_arch_top_link",(0,-W*0.20,ztop),(0,W*0.20,ztop),0.06,"alloy",8)
    else:
        for y in (-W*0.25,W*0.25):
            beam(name+"_arch_upright",(0,y,zbottom),(0,y,ztop),0.085,"alloy",10)
        beam(name+"_arch_header",(0,-W*0.25,ztop),(0,W*0.25,ztop),0.10,accent,12)
        beam(name+"_arch_top_link",(-L*0.20,0,ztop),(L*0.20,0,ztop),0.06,"alloy",8)
    # A status plaque is embedded into the top cross-member, not floating in front.
    box(name+"_arch_status_panel",(L*0.30,0.10,0.12),(0,-W*0.02,ztop),accent,0.014)

def add_ring_array(name,L,W,H,army,orientation="horizontal"):
    r=min(L,W)*0.20
    if orientation=="horizontal":
        z=H-0.48
        ring(name+"_energy_orbit",r,0.075,(0,0,z),ACCENT[army])
        for x,y in ((r,0),(-r,0),(0,r),(0,-r)):
            beam(name+"_orbit_pylon",(x,y,1.32),(x,y,z),0.06,"alloy",8)
        cylinder(name+"_orbit_core",0.20,max(0.25,H-1.45),(0,0,(H+1.45)*0.5),"glass",20)
    else:
        # Keep a vertical energy loop inside the unit's approved height envelope.
        r=min(r,(H-1.55)*0.5)
        z=(1.35+H-0.25)*0.5
        ring(name+"_energy_orbit",r,0.075,(0,0,z),ACCENT[army],(90,0,0))
        for x in (-r,r):
            beam(name+"_orbit_pylon",(x,0,1.32),(x,0,z),0.07,"alloy",8)
        beam(name+"_orbit_spine",(0,0,1.35),(0,0,H),0.075,ACCENT[army],10)

def add_cargo_stack(name,L,W,H,army,count=3):
    """Three long cargo modules sit behind the forward cab on a wide carrier deck."""
    accent=ACCENT[army]
    depth=1.72
    cargo_x=L*0.18
    cargo_length=L*0.34
    cargo_width=W*0.22
    lane_offsets=[(i-(count-1)/2)*W*0.25 for i in range(count)]
    for lane_y in lane_offsets:
        dims=(cargo_length,cargo_width,depth)
        cell_loc=(cargo_x,lane_y,1.20+depth*0.5)
        box(name+"_cargo_cell",dims,cell_loc,
            "sand" if army=="rapid" else ("steel" if army=="industrial" else "pale"),0.095)
        front_y=lane_y-cargo_width*0.5
        rear_y=lane_y+cargo_width*0.5
        left_x=cargo_x-cargo_length*0.44
        right_x=cargo_x+cargo_length*0.44
        front_frame_y=front_y-0.025
        rear_frame_y=rear_y+0.025
        # Low structural cage follows the wider, lower freight modules.
        cargo_top=1.20+depth+0.06
        for x in (left_x,right_x):
            for y in (front_frame_y,rear_frame_y):
                beam(name+"_cargo_corner_post",(x,y,1.27),(x,y,cargo_top),0.06,"alloy",10)
        for y in (front_frame_y,rear_frame_y):
            beam(name+"_cargo_top_rail",(left_x,y,cargo_top+0.02),(right_x,y,cargo_top+0.02),0.06,accent,10)
        for x in (left_x,right_x):
            beam(name+"_cargo_end_rail",(x,front_frame_y,cargo_top+0.02),(x,rear_frame_y,cargo_top+0.02),
                 0.06,"alloy",10)
        box(name+"_cargo_end_bulkhead",(0.12,cargo_width*0.86,depth*0.70),
            (left_x-0.015,lane_y,1.20+depth*0.50),"dark",0.025)
        # Large side stripe and front service panel remain readable at RTS distance.
        box(name+"_cargo_side_band",(cargo_length*0.78,0.065,0.16),
            (cargo_x,front_frame_y-0.015,1.58),accent,0.012)
        box(name+"_cargo_service_panel",(0.08,cargo_width*0.62,0.28),
            (cargo_x-cargo_length*0.5-0.015,lane_y,2.08),"dark",0.018)
        for x in (left_x+ cargo_length*0.24,right_x-cargo_length*0.24):
            beam(name+"_cargo_tie_down",(x,front_frame_y-0.04,1.30),
                 (x,rear_frame_y+0.04,1.30),0.035,"alloy",8)


def add_wings(name,L,W,H,army,asymmetric=False,wing_z=1.28,thickness=0.26):
    """Build a real cross-body wing planform; the wing span runs across Y, not along the hull."""
    accent=ACCENT[army]
    for side in (-1,1):
        tip_y=side*W*0.47
        root_y=side*W*0.12
        tip_shift=side*(L*0.05 if asymmetric else 0.0)
        points=[
            (-L*0.27,root_y),
            ( L*0.23,root_y),
            ( L*0.15+tip_shift,tip_y),
            (-L*0.16+tip_shift,tip_y),
        ]
        if side<0:
            points=list(reversed(points))
        verts=[(x,y,wing_z-thickness*0.5) for x,y in points]+[(x,y,wing_z+thickness*0.5) for x,y in points]
        faces=[
            (3,2,1,0),(4,5,6,7),
            (0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),
        ]
        mesh=bpy.data.meshes.new(name+"_wing_mesh")
        mesh.from_pydata(verts,[],faces)
        mesh.validate()
        mesh.update()
        wing=bpy.data.objects.new(name+"_lateral_wing",mesh)
        bpy.context.scene.collection.objects.link(wing)
        wing.data.materials.append(M["alloy"] if side<0 else M[accent])
        mk.finish(wing,bevel=0.055,segments=3,angle=35)
        box(name+"_wing_tip",(L*0.12,W*0.075,0.34),
            (L*0.05+tip_shift,side*W*0.4625,wing_z+0.08),accent,0.025)
        beam(name+"_wing_support",(0,side*W*0.10,1.05),
             (0,side*W*0.35,1.25),0.09,"alloy",10)
    add_beacon(name,L,W,H,(0,W*0.12),army)

def add_service_crane(name,L,W,H,army,utility_roof_mount=False):
    x=L*0.24
    y=W*0.20
    top=H-0.20
    beam(name+"_crane_post",(x,y,1.20),(x,y,top),0.09,"alloy",10)
    beam(name+"_crane_crossbar",(x-L*0.20,y,top),(x+L*0.12,y,top),0.11,ACCENT[army],10)
    beam(name+"_crane_diagonal",(x-L*0.13,y,top-0.45),(x,y,top-0.05),0.055,"alloy",8)
    beam(name+"_crane_service_drop",(x-L*0.04,y,top),(x-L*0.04,y,top-0.8),0.045,ACCENT[army],8)
    if utility_roof_mount:
        box(name+"_service_tool_case",(L*0.22,W*0.14,0.42),(-L*0.22,-W*0.34,2.00),"dark",0.04)
    else:
        box(name+"_service_tool_case",(L*0.22,W*0.24,0.42),(-L*0.22,W*0.18,1.12),"dark",0.04)

def add_lattice(name,L,W,H,army):
    accent=ACCENT[army]
    x=L*0.25
    y=W*0.23
    # Lift the common frame slightly so its cap stays within the declared top envelope.
    top=H-0.075
    corners=[(-x,-y),(x,-y),(-x,y),(x,y)]
    for px,py in corners:
        beam(name+"_lattice_post",(px,py,1.20),(px*0.90,py*0.90,top),0.06,"alloy",8)
    for py in (-y*0.90,y*0.90):
        beam(name+"_lattice_rail",(-x*0.90,py,top),(x*0.90,py,top),0.06,accent,8)
    for px in (-x*0.90,x*0.90):
        beam(name+"_lattice_side_rail",(px,-y*0.90,top),(px,y*0.90,top),0.06,"alloy",8)
    beam(name+"_lattice_core",(0,0,1.35),(0,0,top),0.10,accent,10)

def add_screen_bank(name,L,W,H,army):
    # Raised glass data panels sit directly against the cabin, not in free space.
    front_y=0.035-W*0.215
    panel_y=front_y-0.02
    for side in (-1,1):
        x=side*L*0.29
        box(name+"_data_screen",(L*0.18,0.08,0.82),(x,panel_y,1.48),"glass",0.018)
        box(name+"_screen_frame",(L*0.205,0.12,0.90),(x,panel_y,1.48),"alloy",0.018)
        for z in (1.22,1.48,1.74):
            box(name+"_screen_readout",(L*0.10,0.03,0.06),(x,front_y-0.055,z),ACCENT[army],0.008)
    add_beacon(name,L,W,H,(0,W*0.15),army)

def add_radial_sensors(name,L,W,H,army):
    z=H-0.32
    r=min(L,W)*0.22
    for angle in (0,90,180,270):
        a=math.radians(angle)
        x=math.cos(a)*r
        y=math.sin(a)*r
        beam(name+"_sensor_arm",(0,0,1.55),(x,y,z),0.055,"alloy",8)
        cylinder(name+"_sensor_node",0.16,0.18,(x,y,z),ACCENT[army],16)
        box(name+"_sensor_face",(0.26,0.09,0.16),(x,y-W*0.025,z), "white",0.012)
    add_beacon(name,L,W,H,(0,0),army)

def add_side_pods(name,L,W,H,army,count=2):
    for i in range(count):
        side=-1 if i%2==0 else 1
        x=side*L*(0.23+0.08*(i//2))
        y=W*(0.20 if i<2 else -0.20)
        box(name+"_auxiliary_pod",(L*0.17,W*0.18,0.72),(x,y,1.05),
            "dark" if army!="rapid" else "sand",0.04)
        box(name+"_pod_lens",(L*0.10,0.06,0.24),(x,y-W*0.09,1.05),ACCENT[army],0.012)
        # The link begins inside the central hull and finishes well inside the
        # auxiliary pod, avoiding a barely-touching decorative connector.
        beam(name+"_pod_link",(x*0.35,y*0.35,1.02),(x*0.90,y*0.90,1.05),0.075,"alloy",8)

def add_antenna_pair(name,L,W,H,army):
    for x in (-L*0.19,L*0.19):
        # Extend the mast into the hull roof so both antenna assemblies share
        # a real structural connection with the main body.
        beam(name+"_antenna_stem",(x,W*0.10,1.10),(x,W*0.10,H-0.08),0.05,"alloy",8)
        loop_z=H-0.48
        ring(name+"_antenna_loop",0.24,0.04,(x,W*0.10,loop_z),ACCENT[army],(90,0,0))
        for dx, dz in ((0.24,0),(-0.24,0),(0,0.24),(0,-0.24)):
            beam(name+"_antenna_spoke",(x,W*0.10,loop_z),(x+dx,W*0.10,loop_z+dz),0.035,"alloy",8)
        box(name+"_antenna_cap",(0.20,0.20,0.06),(x,W*0.10,H-0.03),ACCENT[army],0.01)

def build_special(name,L,W,H,style,army):
    mk.reset_scene()
    make_materials("FRONTLINE_Q4_UNITS_"+army+"_"+name,army)
    cabin_size,cabin_loc=base_unit(name,L,W,H,army,style)
    accent=ACCENT[army]

    if style=="anchor":
        add_ring_array(name,L,W,H,army,"horizontal")
        for side in (-1,1):
            box(name+"_stabilizer_pad",(L*0.24,W*0.24,0.30),(side*L*0.35,0,0.44),"alloy",0.04)
            beam(name+"_stabilizer_link",(side*L*0.24,0,0.86),(side*L*0.35,0,0.55),0.08,"amber",8)
        add_beacon(name,L,W,H,(0,0),army)
    elif style=="frontshield":
        box(name+"_front_energy_shield",(L*0.60,0.22,0.90),(0,-W*0.28,1.52),accent,0.04,rotation=(0,-8,0))
        for x in (-L*0.24,L*0.24):
            beam(name+"_shield_frame",(x,-W*0.25,1.15),(x,-W*0.25,H-0.16),0.08,"alloy",8)
        beam(name+"_shield_header",(-L*0.24,-W*0.25,H-0.16),(L*0.24,-W*0.25,H-0.16),0.08,accent,8)
        add_beacon(name,L,W,H,(0,W*0.16),army)
    elif style=="supportframe":
        add_lattice(name,L,W,H,army)
        for x in (-L*0.24,L*0.24):
            box(name+"_support_battery",(L*0.15,W*0.20,0.62),(x,W*0.12,1.06),"copper" if army=="industrial" else "blue",0.035)
    elif style=="siegering":
        add_ring_array(name,L,W,H,army,"vertical")
        for x in (-L*0.24,L*0.24):
            beam(name+"_energy_frame_brace",(x,0,1.25),(x*0.82,0,H-0.42),0.075,"alloy",10)
        box(name+"_energy_base",(L*0.42,W*0.40,0.24),(0,0,1.35),accent,0.03)
    elif style=="cargo":
        box(name+"_cargo_bearing_deck",(L*0.86,W*0.88,0.28),(0,0,1.06),"dark",0.05)
        add_cargo_stack(name,L,W,H,army,3)
        box(name+"_rear_loading_deck",(L*0.16,W*0.84,0.22),(L*0.42,0,1.02),"alloy",0.035)
        # The large forward pane is built with the tapered cabin; add two embedded side windows.
        for side in (-1,1):
            box(name+"_hauler_side_window",(cabin_size[0]*0.30,0.065,0.34),
                (cabin_loc[0]+cabin_size[0]*0.05,side*cabin_size[1]*0.39,cabin_loc[2]+0.02),
                "glass",0.018)
        # Four uprights and crossheads form a clear load-handling gantry behind the cab.
        frame_y=W*0.43
        frame_x_front=L*0.02
        frame_x_rear=L*0.42
        frame_top=H-0.12
        for y in (-frame_y,frame_y):
            for x in (frame_x_front,frame_x_rear):
                beam(name+"_load_frame_post",(x,y,1.12),(x,y,frame_top),0.11,"alloy",12)
            beam(name+"_load_frame_side_rail",(frame_x_front,y,frame_top),(frame_x_rear,y,frame_top),
                 0.11,accent,12)
        for x in (frame_x_front,frame_x_rear):
            beam(name+"_load_frame_crossbar",(x,-frame_y,frame_top),(x,frame_y,frame_top),
                 0.12,"alloy",12)
    elif style=="repair":
        add_service_crane(name,L,W,H,army)
        box(name+"_repair_bay",(L*0.36,W*0.32,0.42),(0,W*0.15,1.18),"glass",0.03)
        for x in (-L*0.15,L*0.15):
            # The beacon sits above the repair bay; add a slim support mast so
            # the upper detail is physically connected to the main structure.
            beam(name+"_service_beacon_mast",(x,W*0.15,1.40),(x,W*0.15,H-0.245),0.065,"alloy",8)
            cylinder(name+"_service_beacon",0.13,0.25,(x,W*0.15,H-0.12),accent,16)
    elif style=="carrier":
        add_lattice(name,L,W,H,army)
        for x in (-L*0.30,L*0.30):
            for y in (-W*0.28,W*0.28):
                box(name+"_support_station",(L*0.15,W*0.16,0.75),(x,y,0.96),"steel",0.04)
        add_ring_array(name,L,W,H,army,"horizontal")
    elif style=="airlift":
        add_wings(name,L,W,H,army)
        box(name+"_transport_cabin",(L*0.38,W*0.34,0.70),(0,0,1.62),"glass",0.045)
        for x in (-L*0.22,L*0.22):
            cylinder(name+"_lift_module",0.30,0.72,(x,0.0,1.20),"alloy",20)
            ring(name+"_lift_halo",0.36,0.045,(x,0.0,1.52),accent)
    elif style=="courier":
        box(name+"_rear_cargo_shell",(L*0.36,W*0.34,H-1.36),(0,W*0.18,(H+1.36)*0.5),"sand",0.04)
        box(name+"_front_glass_canopy",(L*0.34,W*0.28,0.46),(0,-W*0.10,1.62),"glass",0.05)
        # Seat the beacon on the upper cabin roof, not outside the cargo shell.
        add_beacon(name,L,W,H,(0,0),army)
    elif style=="relay":
        add_antenna_pair(name,L,W,H,army)
        beam(name+"_relay_bridge",(-L*0.20,W*0.10,H-0.48),(L*0.20,W*0.10,H-0.48),0.055,"alloy",8)
    elif style=="flanker":
        add_wings(name,L,W,H,army,True)
        box(name+"_offset_sensor_housing",(L*0.24,W*0.22,0.62),(L*0.18,-W*0.10,1.42),"blue",0.035)
        add_beacon(name,L,W,H,(-L*0.20,W*0.18),army)
    elif style=="pathfinder":
        add_radial_sensors(name,L,W,H,army)
        orbit_r=min(L,W)*0.14
        orbit_z=H-0.38
        ring(name+"_survey_orbit",orbit_r,0.045,(0,0,orbit_z),"white")
        for x,y in ((orbit_r,0),(-orbit_r,0),(0,orbit_r),(0,-orbit_r)):
            beam(name+"_survey_orbit_spoke",(0,0,orbit_z),(x,y,orbit_z),0.035,"alloy",8)
    elif style=="recovery":
        add_arch(name,L,W,H,army,"x")
        box(name+"_open_recovery_deck",(L*0.42,W*0.40,0.18),(0,W*0.27,0.96),"alloy",0.03)
        box(name+"_recovery_core",(L*0.25,W*0.24,0.68),(0,W*0.22,1.34),"glass",0.03)
        add_beacon(name,L,W,H,(0,W*0.16),army)
    elif style=="light":
        add_beacon(name,L,W,H,(0,W*0.18),army)
        for x in (-L*0.24,L*0.24):
            box(name+"_light_rail",(L*0.10,W*0.12,H-1.30),(x,0.02,(H+1.30)*0.5),accent,0.025)
            beam(name+"_light_rail_mount",(x,0.02,1.08),(x,0.02,(H+1.30)*0.5+0.12),
                 0.065,"alloy",8)
        for x in (-L*0.16,L*0.16):
            box(name+"_side_fin",(L*0.10,W*0.16,0.70),(x,W*0.26,1.18),"alloy",0.025)
    elif style=="skimmer":
        add_wings(name,L,W,H,army,wing_z=1.86,thickness=0.42)
        # Four deployable landing feet connect the wing structure to the ground.
        # Their pads establish the model's zero-height datum without lowering its cargo.
        for fore in (-1,1):
            for side in (-1,1):
                foot_x=fore*L*0.36
                foot_y=side*W*0.36
                box(name+"_skimmer_landing_foot",(0.46,0.38,0.14),
                    (foot_x,foot_y,0.07),"dark",0.035)
                wing_x=fore*L*0.18
                wing_y=side*W*0.30
                beam(name+"_skimmer_landing_strut",(foot_x,foot_y,0.14),
                     (wing_x,wing_y,1.65),0.11,"alloy",12)
        for x in (-L*0.15,L*0.15):
            for side in (-1,1):
                beam(name+"_lift_frame_strut",(x,side*W*0.12,1.50),
                     (x,side*W*0.20,1.78),0.11,"alloy",10)
        # Roof rails follow the narrower top surface of the tapered cockpit.
        for side in (-1,1):
            beam(name+"_cockpit_roof_rail",
                 (cabin_loc[0]-cabin_size[0]*0.25,side*cabin_size[1]*0.34,cabin_loc[2]+cabin_size[2]*0.46),
                 (cabin_loc[0]+cabin_size[0]*0.32,side*cabin_size[1]*0.34,cabin_loc[2]+cabin_size[2]*0.46),
                 0.045,"alloy",8)
        # Freight is visibly suspended below the lift hull by four support links.
        cargo_dims=(L*0.42,W*0.38,0.72)
        cargo_loc=(L*0.08,0.0,0.43)
        box(name+"_suspended_cargo",cargo_dims,cargo_loc,"sand",0.09)
        for sx in (-1,1):
            for sy in (-1,1):
                cx=cargo_loc[0]+sx*cargo_dims[0]*0.36
                cy=cargo_loc[1]+sy*cargo_dims[1]*0.34
                beam(name+"_cargo_suspension_link",(cx,cy,0.76),
                     (cx*0.66,cy*0.58,1.02),0.075,"alloy",10)
        box(name+"_cargo_front_band",(cargo_dims[0]*0.92,0.055,0.11),
            (cargo_loc[0],-cargo_dims[1]*0.50-0.015,cargo_loc[2]),"alloy",0.015)
        box(name+"_cargo_rear_band",(cargo_dims[0]*0.92,0.055,0.11),
            (cargo_loc[0],cargo_dims[1]*0.50+0.015,cargo_loc[2]),"alloy",0.015)
    elif style=="builder":
        add_service_crane(name,L,W,H,army,utility_roof_mount=True)
        for x in (-L*0.22,L*0.22):
            box(name+"_construction_supply_case",(L*0.16,W*0.16,0.54),(x,W*0.34,2.05),"olive",0.035)
        add_beacon(name,L,W,H,(0,-W*0.12),army)
    elif style=="array":
        add_radial_sensors(name,L,W,H,army)
        for angle in (45,135,225,315):
            a=math.radians(angle)
            x=math.cos(a)*min(L,W)*0.25
            y=math.sin(a)*min(L,W)*0.25
            beam(name+"_outer_array_link",(0,0,1.5),(x,y,H-0.48),0.04,"alloy",8)
    elif style=="pulse":
        add_ring_array(name,L,W,H,army,"horizontal")
        for z,r in ((H-1.10,min(L,W)*0.16),(H-0.68,min(L,W)*0.12)):
            ring(name+"_pulse_level",r,0.05,(0,0,z),accent)
            for x,y in ((r,0),(-r,0),(0,r),(0,-r)):
                beam(name+"_pulse_level_spoke",(0,0,z),(x,y,z),0.032,"alloy",8)
        cylinder(name+"_pulse_core",0.22,max(0.45,H-1.55),(0,0,(H+1.55)*0.5),"glass",18)
    elif style=="shield":
        add_lattice(name,L,W,H,army)
        for x in (-L*0.22,L*0.22):
            for y in (-W*0.20,W*0.20):
                box(name+"_shield_glass_panel",(L*0.08,0.06,0.80),(x,y,1.65),"glass",0.018)
    elif style=="analyst":
        add_screen_bank(name,L,W,H,army)
        box(name+"_central_data_bridge",(L*0.32,W*0.22,0.34),(0,W*0.18,1.52),"alloy",0.025)
    elif style=="coordinator":
        add_side_pods(name,L,W,H,army,4)
        add_antenna_pair(name,L,W,H,army)
        for x in (-L*0.20,L*0.20):
            beam(name+"_pod_bridge",(x,0,1.55),(0,0,2.15),0.045,"cyan",8)
    elif style=="simulation":
        add_ring_array(name,L,W,H,army,"horizontal")
        halo_r=min(L,W)*0.14
        halo_z=H-0.92
        ring(name+"_simulation_halo",halo_r,0.055,(0,0,halo_z),"white")
        for x in (-halo_r,halo_r):
            beam(name+"_halo_support",(x,0,1.35),(x,0,halo_z),0.05,"alloy",8)
    elif style=="transport":
        box(name+"_research_cabin",(L*0.44,W*0.46,0.90),(0,-W*0.02,1.62),"glass",0.05)
        box(name+"_cargo_case",(L*0.28,W*0.30,0.68),(L*0.24,W*0.22,1.25),"pale",0.035)
        for x in (-L*0.18,L*0.18):
            beam(name+"_cabin_frame",(x,-W*0.25,1.20),(x,W*0.20,2.08),0.045,"alloy",8)
        add_beacon(name,L,W,H,(0,W*0.18),army)
    elif style=="observer":
        add_arch(name,L,W,H,army,"y")
        box(name+"_observer_dorsal_deck",(L*0.44,W*0.40,0.48),(L*0.10,0,2.23),"dark",0.06)
        box(name+"_observer_tower_base",(L*0.38,W*0.46,0.60),(0,0,2.50),"dark",0.065)
        box(name+"_observer_tower",(L*0.22,W*0.28,1.50),(0,0,3.30),"steel",0.055)
        # Side observation windows are embedded just inside both tapered hull flanks.
        for side in (-1,1):
            box(name+"_observer_cabin_side_window",(cabin_size[0]*0.38,0.06,0.36),
                (cabin_loc[0]+cabin_size[0]*0.08,side*cabin_size[1]*0.39,cabin_loc[2]+0.03),
                "glass",0.018)
            beam(name+"_observer_tower_brace",(0,side*W*0.10,2.32),
                 (0,side*W*0.13,3.62),0.10,"alloy",12)
            beam(name+"_observer_sensor_crossmember",(-L*0.22,0,3.42),(L*0.22,0,3.42),0.13,"alloy",12)
            box(name+"_observer_sensor_panel",(L*0.18,W*0.16,0.82),
                (side*L*0.17,0,3.42),"glass",0.035)
        add_antenna_pair(name,L,W,H,army)
        cylinder(name+"_observer_sensor_hub",0.54,0.20,(0,0,4.02),"glass",28)
        # Two broad sensor sails form a readable raised crown rather than a thin mast.
        for side in (-1,1):
            sail_x=side*0.94
            beam(name+"_observer_crown_brace",(0,0,3.74),
                 (sail_x,0,4.18),0.11,"alloy",12)
            box(name+"_observer_sensor_sail",(1.50,0.20,0.72),
                (sail_x,0,4.20),"steel",0.055)
            box(name+"_observer_sensor_sail_face",(1.24,0.045,0.50),
                (sail_x,-0.125,4.20),"cyan",0.018)
            box(name+"_observer_sensor_sail_frame",(1.60,0.24,0.82),
                (sail_x,0,4.20),"alloy",0.025)
        beam(name+"_observer_crown_crossbar",(-1.72,0,4.12),
             (1.72,0,4.12),0.10,"alloy",12)
        obs_r=min(L,W)*0.23
        obs_z=H-0.58
        ring(name+"_observation_loop",obs_r,0.075,(0,0,obs_z),"cyan")
        for x,y in ((obs_r,0),(-obs_r,0),(0,obs_r),(0,-obs_r)):
            beam(name+"_observation_loop_support",(x*0.55,y*0.55,3.70),
                 (x*0.95,y*0.95,obs_z),0.11,"alloy",12)
    else:
        raise ValueError("Unknown unit style: "+style)

    # Thin role marker is seated into the roof plane; it must never become a detached island.
    badge_x=cabin_loc[0]
    badge_y=cabin_loc[1]
    badge_z=cabin_loc[2]+cabin_size[2]*0.5+0.025
    box(name+"_role_badge",(L*0.14,W*0.13,0.08),
        (badge_x,badge_y,badge_z),accent,0.01)

UNITS = {
    "industrial": [
        ("Anvil",8.4,6.2,3.8,"anchor"),
        ("Breaker",8.0,5.6,3.2,"frontshield"),
        ("Forgeguard",7.2,5.2,4.4,"supportframe"),
        ("SiegeFrame",10.2,7.0,5.2,"siegering"),
        ("HeavyHauler",11.0,5.0,4.3,"cargo"),
        ("RepairCrawler",8.0,5.2,3.6,"repair"),
        ("BastionCarrier",11.8,7.4,4.8,"carrier"),
        ("AtlasAirlift",11.2,8.8,4.9,"airlift"),
    ],
    "rapid": [
        ("Courier",5.8,3.6,3.0,"courier"),
        ("RelayRunner",6.8,3.8,4.2,"relay"),
        ("Flanker",6.6,3.8,3.4,"flanker"),
        ("Pathmaker",7.0,4.4,4.0,"pathfinder"),
        ("RecoveryCarrier",8.8,5.6,4.4,"recovery"),
        ("LightResponse",5.9,3.7,3.1,"light"),
        ("CargoSkimmer",7.6,6.8,3.9,"skimmer"),
        ("ForwardBuilder",8.0,4.8,4.2,"builder"),
    ],
    "signal": [
        ("ArrayScout",5.8,4.4,4.0,"array"),
        ("PulseSupport",6.8,4.6,4.4,"pulse"),
        ("ShieldCarrier",8.8,6.0,4.8,"shield"),
        ("SignalAnalyst",6.4,4.6,3.8,"analyst"),
        ("DroneCoordinator",7.4,5.4,4.5,"coordinator"),
        ("SimulationCarrier",8.8,6.2,5.0,"simulation"),
        ("ResearchTransport",8.2,4.8,3.8,"transport"),
        ("LongRangeObserver",8.6,5.4,5.2,"observer"),
    ],
}

def main():
    if ARMY not in UNITS:
        raise SystemExit("Army must be one of: industrial, rapid, signal")
    summary=[]
    failures=[]
    available=UNITS[ARMY]
    if ONLY:
        requested=set(ONLY)
        unknown=requested-{item[0] for item in available}
        if unknown:
            raise SystemExit("Unknown prototype unit(s): "+", ".join(sorted(unknown)))
        available=[item for item in available if item[0] in requested]
    for name,L,W,H,style in available:
        build_special(name,L,W,H,style,ARMY)
        out=OUT/name
        out.mkdir(parents=True,exist_ok=True)
        spec={"name":name+"_Q4_"+ARMY,"units":"m",
              "overall":{"dims":[L,W,H],"tol":0.04},
              "contact_tolerance":0.05,"ground":True}
        report=check_geometry.run(spec=spec,out_path=str(out/"report.json"),verbose=True)
        result=report.get("summary",{})
        actual=report.get("overall",{}).get("size",[])
        asset_issues=[]
        if result.get("errors",0)!=0 or result.get("warnings",0)!=0:
            asset_issues.append({"geometry":result})
        if len(actual)!=3 or any(abs(float(a)-float(b))>0.04 for a,b in zip(actual,(L,W,H))):
            asset_issues.append({"expected_dimensions":[L,W,H],"actual_dimensions":actual})
        print("FRONTLINE_Q4_UNIT_GEOMETRY",name,json.dumps(result,sort_keys=True),actual,
              "QA_PASS" if not asset_issues else "QA_REVIEW")
        # Render and save every unit even when QA finds a problem. This produces
        # a complete diagnostic batch instead of stopping at the first bad unit.
        render_views.run(str(out),mode="clay",res=320,sheet_name="clay_sheet.png")
        render_views.run(str(out),mode="shaded",res=320,sheet_name="shaded_sheet.png")
        bpy.ops.wm.save_as_mainfile(filepath=str(out/"model.blend"),copy=True)
        summary.append({"name":name,"army":ARMY,"style":style,
                        "dimensions_m":[L,W,H],"actual_dimensions_m":actual,
                        "summary":result,"qa_pass":not asset_issues,"qa_issues":asset_issues})
        if asset_issues:
            failures.append({"name":name,"issues":asset_issues})
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    if failures:
        print("FRONTLINE_Q4_UNIT_BATCH=DIAGNOSTIC_COMPLETE",ARMY,len(summary),
              json.dumps(failures,sort_keys=True))
        raise RuntimeError("Q4 unit batch has geometry issues; diagnostic artifacts were saved.")
    print("FRONTLINE_Q4_UNIT_BATCH=PASS",ARMY,len(summary))

if __name__=="__main__":
    main()
