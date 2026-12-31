#!/usr/bin/env python3
"""
FRONTLINE original asset generator.
Run with: blender --background --python generate_frontline_assets.py -- --output /tmp/frontline-assets
Generates original low/mid-poly industrial buildings, ground vehicles and VTOL aircraft
as GLB files with packed PBR materials plus orthographic preview PNGs.
"""
import bpy
import sys
import os
import json
import math
import random
import importlib.util
from mathutils import Vector

# Blender 4+/5 distributes import/export add-ons separately on some builds.
for addon_name in ("io_scene_gltf2", "io_scene_fbx"):
    try:
        bpy.ops.preferences.addon_enable(module=addon_name)
    except Exception:
        pass

def cli_output():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    output = "/tmp/frontline-assets"
    if "--output" in args:
        output = args[args.index("--output") + 1]
    return os.path.abspath(output)

OUT = cli_output()
BUILDINGS = os.path.join(OUT, "buildings")
VEHICLES = os.path.join(OUT, "vehicles")
ENVIRONMENT = os.path.join(OUT, "environment")
PREVIEWS = os.path.join(OUT, "previews")
BLEND_SOURCES = os.path.join(OUT, "blend-sources")
REVIEW_SHEETS = os.path.join(OUT, "review-sheets")
for folder in (BUILDINGS, VEHICLES, ENVIRONMENT, PREVIEWS, BLEND_SOURCES, REVIEW_SHEETS):
    os.makedirs(folder, exist_ok=True)

PALETTE = {
    # Restrained industrial production palette: graphite structure, neutral steel,
    # pale concrete/off-white cladding, dark coated glass and limited amber signals.
    "concrete": (0.58, 0.58, 0.54, 1),
    "dark": (0.075, 0.085, 0.088, 1),
    "steel": (0.49, 0.51, 0.49, 1),
    "alloy": (0.70, 0.72, 0.68, 1),
    "ore": (0.31, 0.39, 0.34, 1),
    "sand": (0.66, 0.60, 0.49, 1),
    "olive": (0.38, 0.40, 0.32, 1),
    "hazard": (0.92, 0.56, 0.15, 1),
    "cyan": (0.16, 0.40, 0.42, 1),
    "blue": (0.29, 0.36, 0.38, 1),
    "water": (0.025, 0.13, 0.15, 1),
    "glass": (0.085, 0.18, 0.20, 1),
    "warm": (0.58, 0.31, 0.18, 1),
    "white": (0.87, 0.86, 0.81, 1),
    "rubber": (0.030, 0.036, 0.038, 1),
    "light": (0.96, 0.80, 0.53, 1),
    "pale": (0.72, 0.73, 0.68, 1),
    "amber": (0.82, 0.39, 0.10, 1),
}

MATERIAL_METALLIC = {
    "concrete": 0.02, "dark": 0.58, "steel": 0.78, "alloy": 0.88,
    "ore": 0.06, "sand": 0.02, "olive": 0.18, "hazard": 0.48,
    "cyan": 0.58, "blue": 0.48, "water": 0.12, "glass": 0.12,
    "warm": 0.36, "white": 0.05, "rubber": 0.0, "light": 0.20,
    "pale": 0.12, "amber": 0.28,
}
MATERIAL_ROUGHNESS = {
    "concrete": 0.90, "dark": 0.55, "steel": 0.36, "alloy": 0.29,
    "ore": 0.78, "sand": 0.84, "olive": 0.62, "hazard": 0.46,
    "cyan": 0.36, "blue": 0.43, "water": 0.16, "glass": 0.19,
    "warm": 0.55, "white": 0.72, "rubber": 0.91, "light": 0.34,
    "pale": 0.67, "amber": 0.48,
}
MATERIAL_EMISSION = {"cyan": 0.12, "light": 0.30}

def mat(name, color, metallic=0.15, roughness=0.62, emission=0.0):
    m = bpy.data.materials.get("FL_" + name)
    if m is None:
        m = bpy.data.materials.new("FL_" + name)
    m.diffuse_color = color
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    if p:
        p.inputs["Base Color"].default_value = color
        p.inputs["Metallic"].default_value = metallic
        p.inputs["Roughness"].default_value = roughness
        if "Coat Weight" in p.inputs:
            p.inputs["Coat Weight"].default_value = 0.24 if name in ("steel", "alloy", "glass") else 0.08
        if "Coat Roughness" in p.inputs:
            p.inputs["Coat Roughness"].default_value = 0.20 if name in ("steel", "alloy") else 0.28
        if emission > 0:
            p.inputs["Emission Color"].default_value = color
            p.inputs["Emission Strength"].default_value = emission
    return m

MATS = {
    key: mat(
        key, color,
        MATERIAL_METALLIC[key],
        MATERIAL_ROUGHNESS[key],
        MATERIAL_EMISSION.get(key, 0.0)
    )
    for key, color in PALETTE.items()
}

def _packed_image(name, size, pixels, non_color=False):
    image = bpy.data.images.new(name, width=size, height=size, alpha=False)
    image.pixels = pixels
    if non_color:
        image.colorspace_settings.name = "Non-Color"
    return image


def _downsample_rgba(source_pixels, source_size, target_size):
    """Area-average an RGBA image into a smaller power-of-two texture."""
    if source_size % target_size:
        raise ValueError("Texture sizes must divide evenly")
    step = source_size // target_size
    result = []
    for y in range(target_size):
        for x in range(target_size):
            samples = []
            for dy in range(step):
                for dx in range(step):
                    index = (((y * step + dy) * source_size) + (x * step + dx)) * 4
                    samples.append(source_pixels[index:index + 4])
            for channel in range(4):
                result.append(sum(sample[channel] for sample in samples) / len(samples))
    return result


BASE_COLOR_RESOLUTION = 1024
DETAIL_MAP_RESOLUTION = 512


def create_surface_texture(name, color, size=BASE_COLOR_RESOLUTION):
    """Create packed base-colour, roughness and tangent-normal maps for GLB/PBR."""
    seed = sum((index + 1) * ord(char) for index, char in enumerate(name))
    rng = random.Random(seed)
    base_pixels = []
    roughness_pixels = []
    height_values = []
    is_hazard = name == "hazard"
    is_brushed = name in ("steel", "alloy", "dark")
    is_painted = name in ("olive", "blue", "warm")
    shader = MATS[name].node_tree.nodes.get("Principled BSDF")
    base_roughness = float(shader.inputs["Roughness"].default_value) if shader else 0.68

    for y in range(size):
        row_heights = []
        for x in range(size):
            noise = rng.uniform(-1.0, 1.0)
            broad_wear = (
                math.sin((2.0 * math.pi * x / 128.0) + math.sin(2.0 * math.pi * y / 128.0) * 0.65)
                + math.sin((2.0 * math.pi * y / 64.0) + math.sin(2.0 * math.pi * x / 128.0) * 0.4)
            ) * 0.5
            fine_grain = (
                math.sin(2.0 * math.pi * x / 16.0 + math.sin(2.0 * math.pi * y / 32.0))
                + math.sin(2.0 * math.pi * y / 12.0)
            ) * 0.5
            if is_hazard:
                stripe = ((x + y) // 18) % 2 == 0
                factor = (1.0 if stripe else 0.18) + noise * 0.035
                height = 0.5 + (0.055 if stripe else -0.035) + noise * 0.018
            elif is_brushed:
                grain = math.sin((x * 0.20) + math.sin(y * 0.035) * 0.7) * 0.035
                factor = 1.0 + grain + noise * 0.045
                height = 0.5 + math.sin(x * 0.20) * 0.045 + noise * 0.025
            elif is_painted:
                chipped = rng.random() < 0.014
                factor = (0.50 if chipped else 1.0) + noise * 0.055
                height = 0.5 + (0.12 if chipped else 0.0) + noise * 0.025
            else:
                factor = 1.0 + noise * 0.065
                height = 0.5 + noise * (0.045 if name in ("concrete", "sand") else 0.025)

            surface_factor = factor + broad_wear * 0.055 + fine_grain * 0.018
            if is_brushed and rng.random() < 0.0012:
                surface_factor *= 0.76
                height += 0.035
            elif is_painted and rng.random() < 0.0009:
                surface_factor *= 0.70
                height += 0.045
            base_pixels.extend((
                max(0.0, min(1.0, color[0] * surface_factor)),
                max(0.0, min(1.0, color[1] * surface_factor)),
                max(0.0, min(1.0, color[2] * surface_factor)),
                1.0,
            ))
            roughness = max(0.08, min(1.0, base_roughness + noise * 0.07 + broad_wear * 0.045))
            if is_painted and surface_factor < 0.62:
                roughness = min(1.0, roughness + 0.18)
            roughness_pixels.extend((roughness, roughness, roughness, 1.0))
            row_heights.append(height + broad_wear * 0.025 + fine_grain * 0.008)
        height_values.append(row_heights)

    # Convert the deterministic height field into a tangent-space normal map.
    normal_pixels = []
    normal_strength = 11.0
    for y in range(size):
        for x in range(size):
            left = height_values[y][(x - 1) % size]
            right = height_values[y][(x + 1) % size]
            up = height_values[(y - 1) % size][x]
            down = height_values[(y + 1) % size][x]
            nx = -(right - left) * normal_strength
            ny = -(down - up) * normal_strength
            nz = 1.0
            inverse_length = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            normal_pixels.extend((
                0.5 + 0.5 * nx * inverse_length,
                0.5 + 0.5 * ny * inverse_length,
                0.5 + 0.5 * nz * inverse_length,
                1.0,
            ))

    base_image = _packed_image("FL_BaseColor_" + name, size, base_pixels)
    roughness_pixels = _downsample_rgba(roughness_pixels, size, DETAIL_MAP_RESOLUTION)
    normal_pixels = _downsample_rgba(normal_pixels, size, DETAIL_MAP_RESOLUTION)
    roughness_image = _packed_image(
        "FL_Roughness_" + name, DETAIL_MAP_RESOLUTION, roughness_pixels, True
    )
    normal_image = _packed_image(
        "FL_Normal_" + name, DETAIL_MAP_RESOLUTION, normal_pixels, True
    )
    for image in (base_image, roughness_image, normal_image):
        image.pack()

    material = MATS[name]
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = nodes.get("Principled BSDF")
    if shader is None:
        raise RuntimeError("Principled BSDF node missing from material: " + name)

    base_node = nodes.new("ShaderNodeTexImage")
    base_node.name = "FRONTLINE Base Color " + name
    base_node.label = "1024px neutral industrial PBR base colour"
    base_node.image = base_image
    base_node.interpolation = "Linear"
    base_node.extension = "REPEAT"
    links.new(base_node.outputs["Color"], shader.inputs["Base Color"])
    base_node.location = (-640, 260)

    roughness_node = nodes.new("ShaderNodeTexImage")
    roughness_node.name = "FRONTLINE Roughness " + name
    roughness_node.label = "512px PBR surface roughness"
    roughness_node.image = roughness_image
    roughness_node.interpolation = "Linear"
    roughness_node.extension = "REPEAT"
    links.new(roughness_node.outputs["Color"], shader.inputs["Roughness"])
    roughness_node.location = (-640, 40)

    normal_node = nodes.new("ShaderNodeTexImage")
    normal_node.name = "FRONTLINE Normal " + name
    normal_node.label = "512px tangent-space micro surface detail"
    normal_node.image = normal_image
    normal_node.interpolation = "Linear"
    normal_node.extension = "REPEAT"
    normal_node.location = (-640, -190)

    normal_map = nodes.new("ShaderNodeNormalMap")
    normal_map.name = "FRONTLINE Normal Map " + name
    normal_map.inputs["Strength"].default_value = 0.85
    normal_map.location = (-330, -190)
    links.new(normal_node.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], shader.inputs["Normal"])
    shader.location = (0, 150)


# Q3 runtime GLBs use neutral 1024px base-colour and 512px roughness/normal maps.
# This raises visible colour detail while keeping the more expensive data maps
# at a measured mobile-friendly tier.
for _material_name, _material_color in PALETTE.items():
    create_surface_texture(_material_name, _material_color, BASE_COLOR_RESOLUTION)


def unwrap_mesh_objects(mesh_objects):
    """Create UV maps for each component before they are joined into one mesh."""
    for mesh_obj in mesh_objects:
        bpy.ops.object.select_all(action="DESELECT")
        mesh_obj.select_set(True)
        bpy.context.view_layer.objects.active = mesh_obj
        if not mesh_obj.data.uv_layers:
            mesh_obj.data.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(
            angle_limit=math.radians(66.0),
            island_margin=0.018,
            area_weight=0.0,
            correct_aspect=True,
            scale_to_bounds=True,
        )
        bpy.ops.object.mode_set(mode="OBJECT")


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.curves, bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
        # Keep datablocks linked to materials; unused datablocks are purged at file end.
        pass

def apply_runtime_bevels(mesh_objects):
    """Bake the non-destructive bevels so every joined component keeps its edge treatment."""
    for mesh_obj in mesh_objects:
        bpy.ops.object.select_all(action="DESELECT")
        mesh_obj.select_set(True)
        bpy.context.view_layer.objects.active = mesh_obj
        for modifier in list(mesh_obj.modifiers):
            if modifier.type == "BEVEL":
                bpy.ops.object.modifier_apply(modifier=modifier.name)


def finish_obj(obj, material, bevel=0.0, smooth=False):
    if material:
        obj.data.materials.append(MATS[material] if isinstance(material, str) else material)
    if bevel > 0 and obj.type == "MESH":
        mod = obj.modifiers.new("Soft industrial edges", "BEVEL")
        mod.width = bevel
        # Tiny screws, panel seams and trim do not need three bevel loops.
        # Keep three segments for large light-catching edges; reduce micro-detail cost.
        mod.segments = 1 if bevel <= 0.015 else (2 if bevel <= 0.06 else 3)
        mod.limit_method = "ANGLE"
        mod.harden_normals = True
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

def box(name, loc, size, material="steel", bevel=0.08, rotation=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    o.rotation_euler[2] = math.radians(rotation)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish_obj(o, material, min(bevel, min(size) * 0.18))

def cyl(name, loc, radius, depth, material="steel", vertices=16, rotation=None, bevel=0.04):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if rotation:
        o.rotation_euler = rotation
    return finish_obj(o, material, bevel, True)

def cone(name, loc, radius1, radius2, depth, material="steel", vertices=16, rotation=None):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if rotation:
        o.rotation_euler = rotation
    return finish_obj(o, material, 0.025, True)

def torus(name, loc, major, minor, material="alloy", rotation=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=24, minor_segments=8, location=loc)
    o = bpy.context.object
    o.name = name
    if rotation:
        o.rotation_euler = rotation
    return finish_obj(o, material, 0.0, True)

def beam(name, a, b, radius, material="alloy", vertices=10):
    av, bv = Vector(a), Vector(b)
    direction = bv - av
    o = cyl(name, (av + bv) * 0.5, radius, direction.length, material, vertices, bevel=0.01)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = direction.to_track_quat("Z", "Y")
    return o

def fastener(name, loc, radius=0.055, material="alloy", axis="z"):
    rotations = {
        "x": (0.0, math.pi / 2.0, 0.0),
        "y": (math.pi / 2.0, 0.0, 0.0),
        "z": None,
    }
    return cyl(
        name,
        loc,
        radius,
        max(0.035, radius * 0.55),
        material,
        vertices=10,
        rotation=rotations.get(axis),
        bevel=0.012,
    )

def sign_panel(name, loc, width, height, material="hazard"):
    box(name, loc, (width, 0.12, height), material, bevel=0.02)

def decorate_base(name, x=16, y=12):
    box(name + "_foundation", (0, 0, 0.35), (x, y, 0.7), "concrete", 0.12)
    box(name + "_perimeter_trim", (0, 0, 0.76), (x + 0.18, y + 0.18, 0.12), "alloy", 0.02)

def make_command_hub():
    decorate_base("CommandHub", 18, 14)
    box("CommandHub_core", (0, 0, 3.9), (11, 8, 6.2), "steel", 0.22)
    box("CommandHub_roof", (0, 0, 7.15), (11.8, 8.8, 0.35), "dark", 0.08)
    box("CommandHub_front_glass", (0, -4.08, 4.8), (5.8, 0.12, 2.4), "glass", 0.015)
    for x in (-4.2, 4.2):
        box("CommandHub_side_buttress", (x, 0.1, 2.7), (1.0, 7.3, 4.0), "concrete", 0.08)
        box("CommandHub_signal_strip", (x, -3.72, 4.1), (0.16, 0.08, 1.6), "cyan", 0.01)
    box("CommandHub_tower", (0, 1.4, 9.2), (3.4, 3.2, 4.2), "olive", 0.12)
    box("CommandHub_tower_roof", (0, 1.4, 11.35), (4.0, 3.8, 0.25), "hazard", 0.03)
    for x in (-1.0, 1.0):
        beam("CommandHub_antenna", (x, 1.4, 11.4), (x, 1.4, 14.8), 0.055, "alloy")
        torus("CommandHub_antenna_ring", (x, 1.4, 13.8), 0.22, 0.035, "cyan")
    cyl("CommandHub_rotary_sensor", (0, 1.4, 12.0), 0.6, 0.4, "cyan", 20)
    box("CommandHub_access_ramp", (0, -6.2, 0.55), (5.0, 2.0, 0.25), "alloy", 0.04)
    for x in (-6.2, 6.2):
        box("CommandHub_light_pylon", (x, 4.6, 1.7), (0.35, 0.35, 2.5), "dark", 0.04)
        cyl("CommandHub_beacon", (x, 4.6, 3.0), 0.16, 0.35, "light", 12)

def make_workshop():
    decorate_base("Workshop", 22, 16)
    box("Workshop_hall", (0, 0.3, 4.0), (17, 11, 6.5), "olive", 0.16)
    box("Workshop_roof", (0, 0.3, 7.4), (18.2, 12.2, 0.45), "dark", 0.07)

    # Recessed front production bay with a layered frame and visible guide rails.
    box("Workshop_service_door", (0, -5.3, 3.1), (7.5, 0.22, 5.2), "dark", 0.04)
    for x in (-3.55, 3.55):
        box("Workshop_bay_pillar", (x, -5.55, 3.5), (0.38, 0.34, 6.2), "alloy", 0.055)
        box("Workshop_bay_warning_inset", (x, -5.74, 1.5), (0.17, 0.08, 1.1), "hazard", 0.018)
    box("Workshop_bay_lintel", (0, -5.48, 6.25), (7.8, 0.42, 0.42), "steel", 0.06)
    for x in (-2.8, -1.4, 0, 1.4, 2.8):
        box("Workshop_door_panel", (x, -5.44, 3.1), (0.08, 0.08, 4.8), "alloy", 0.01)
    for x in (-3.1, 3.1):
        for z in (1.2, 2.3, 3.4, 4.5):
            fastener("Workshop_bay_bolt", (x, -5.79, z), 0.052, "light", "y")

    # Structural ribs, framed cladding and service-side access details.
    for x in (-8.0, -4.0, 4.0, 8.0):
        box("Workshop_front_column", (x, -5.34, 3.6), (0.26, 0.25, 6.5), "steel", 0.035)
        box("Workshop_front_panel", (x, -5.43, 4.9), (1.55, 0.11, 1.05), "concrete", 0.035)
        for z in (4.45, 5.3):
            fastener("Workshop_cladding_fastener", (x, -5.51, z), 0.045, "alloy", "y")
        beam("Workshop_roof_brace", (x, -5.0, 7.2), (x, -3.4, 8.1), 0.10, "alloy", 8)
    for x in (-7.2, -3.6, 0, 3.6, 7.2):
        box("Workshop_roof_rib", (x, 0.3, 7.68), (0.22, 12.1, 0.18), "alloy", 0.025)
    for y in (-3.7, 0.2, 4.1):
        vent_x = 4.25
        box("Workshop_roof_vent_housing", (vent_x, y, 7.92), (2.8, 1.55, 0.42), "steel", 0.075)
        for louvre_x in (-0.9, -0.45, 0.0, 0.45, 0.9):
            box("Workshop_roof_vent_louvre", (vent_x + louvre_x, y - 0.04, 8.16), (0.11, 1.18, 0.13), "dark", 0.018)
        cyl("Workshop_roof_exhaust", (vent_x, y, 8.22), 0.22, 0.36, "alloy", 16)
    for x in (-6.2, 6.2):
        box("Workshop_side_window", (x, -5.36, 5.9), (2.1, 0.08, 0.65), "cyan", 0.02)
        box("Workshop_window_frame", (x, -5.43, 5.9), (2.28, 0.10, 0.82), "dark", 0.035)
    for x in (-7.2, 7.2):
        box("Workshop_chimney", (x, 3.6, 9.1), (1.1, 1.1, 3.2), "steel", 0.08)
        cone("Workshop_chimney_cap", (x, 3.6, 10.85), 0.8, 0.4, 0.35, "hazard")
        for z in (8.0, 8.5, 9.0):
            fastener("Workshop_chimney_rivet", (x + 0.57, 3.6, z), 0.05, "alloy", "x")

    # Q4 roof monitor: an asymmetrical, layered operations volume with glazed frontage.
    box("Workshop_Q4_roof_monitor_core", (-2.0, 0.60, 7.91), (6.40, 5.00, 1.24), "steel", 0.07)
    box("Workshop_Q4_roof_monitor_crown", (-2.0, 0.60, 8.58), (6.72, 5.28, 0.24), "dark", 0.035)
    box("Workshop_Q4_monitor_front_frame", (-2.0, -1.96, 7.96), (6.08, 0.16, 0.84), "alloy", 0.025)
    box("Workshop_Q4_monitor_front_glass", (-2.0, -2.025, 7.96), (5.72, 0.035, 0.62), "glass", 0.012)
    for x in (-4.25, -3.50, -2.75, -2.0, -1.25, -0.50, 0.25):
        box("Workshop_Q4_monitor_mullion", (x, -2.055, 7.96), (0.075, 0.10, 0.70), "dark", 0.012)
    for side in (-1, 1):
        fin_x = -2.0 + side * 3.08
        for y in (-1.0, 0.5, 2.0):
            box("Workshop_Q4_monitor_side_fin", (fin_x, y, 7.98), (0.13, 0.20, 0.92), "alloy", 0.018)
    box("Workshop_Q4_monitor_rear_access",
        (-2.0, 3.16, 7.98), (2.20, 0.16, 0.82), "dark", 0.025)
    box("Workshop_Q4_monitor_rear_inset",
        (-2.0, 3.27, 7.98), (1.60, 0.08, 0.48), "concrete", 0.015)
    box("Workshop_Q4_monitor_rear_canopy",
        (-2.0, 3.24, 8.48), (2.55, 0.65, 0.16), "hazard", 0.02)

    # Q4 rear service elevation: distinct loading bay, twin air-handling bays and exposed ducts.
    for x in (-7.2, -3.6, 0.0, 3.6, 7.2):
        box("Workshop_Q4_rear_structural_rib", (x, 5.88, 3.82), (0.24, 0.22, 5.65), "steel", 0.028)
    for z, material in ((1.28, "dark"), (2.12, "alloy"), (5.92, "steel")):
        box("Workshop_Q4_rear_facade_belt", (0.0, 5.88, z), (15.50, 0.20, 0.14), material, 0.016)
    box("Workshop_Q4_rear_service_door_frame",
        (0.0, 5.91, 3.35), (4.05, 0.20, 4.05), "alloy", 0.04)
    box("Workshop_Q4_rear_service_door_recess",
        (0.0, 6.025, 3.35), (3.72, 0.10, 3.72), "dark", 0.025)
    for index in range(9):
        x = -1.60 + index * 0.40
        box("Workshop_Q4_rear_service_door_rib",
            (x, 6.08, 3.35), (0.075, 0.08, 3.45), "steel", 0.012)
    for x in (-1.82, 1.82):
        box("Workshop_Q4_rear_service_door_jamb",
            (x, 6.04, 3.35), (0.14, 0.12, 3.82), "hazard", 0.018)
    for x in (-5.35, 5.35):
        box("Workshop_Q4_rear_air_handler",
            (x, 5.89, 4.92), (2.55, 0.22, 1.95), "dark", 0.035)
        box("Workshop_Q4_rear_air_handler_face",
            (x, 6.02, 4.92), (2.28, 0.10, 1.68), "steel", 0.025)
        for index in range(7):
            z = 4.25 + index * 0.22
            box("Workshop_Q4_rear_air_louvre",
                (x, 6.08, z), (2.05, 0.09, 0.095), "alloy", 0.012)
        for side in (-1, 1):
            xx = x + side * 1.18
            for z in (4.2, 5.65):
                fastener("Workshop_Q4_rear_air_fastener",
                         (xx, 6.08, z), 0.045, "hazard", "y")
        box("Workshop_Q4_rear_air_duct",
            (x, 6.40, 6.60), (0.52, 0.58, 1.55), "alloy", 0.035)
        box("Workshop_Q4_rear_air_duct_elbow",
            (x, 6.22, 7.25), (0.52, 0.90, 0.48), "steel", 0.03)
        box("Workshop_Q4_rear_air_duct_inspection",
            (x, 6.66, 6.55), (0.34, 0.10, 0.52), "hazard", 0.015)
        for z in (6.15, 6.95):
            box("Workshop_Q4_rear_air_duct_clamp",
                (x, 6.40, z), (0.68, 0.68, 0.09), "dark", 0.018)

    # External pipe runs and a compact maintenance platform give the hall scale.
    for x in (-9.05, 9.05):
        beam("Workshop_service_pipe", (x, -3.2, 1.4), (x, 3.4, 1.4), 0.11, "alloy", 12)
        beam("Workshop_service_pipe_riser", (x, 3.4, 1.4), (x, 3.4, 5.5), 0.11, "hazard", 12)
        for y in (-2.8, 0.0, 2.8):
            box("Workshop_pipe_clamp", (x, y, 1.4), (0.28, 0.22, 0.34), "dark", 0.025)
    for x in (-8.5, 8.5):
        box("Workshop_service_platform", (x, 2.0, 2.1), (1.5, 3.6, 0.18), "alloy", 0.035)
        for y in (0.5, 3.5):
            beam("Workshop_platform_support", (x, y, 1.0), (x, y, 2.0), 0.055, "steel")
    for x in (-9.0, 9.0):
        sign_panel("Workshop_hazard_panel", (x, -7.0, 1.1), 0.6, 1.3, "hazard")
        cyl("Workshop_apron_beacon", (x, -7.0, 2.0), 0.13, 0.24, "light", 12)

def make_generator():
    decorate_base("Generator", 18, 14)
    box("Generator_control_block", (0, 0, 2.0), (7, 6, 3.0), "steel", 0.12)
    box("Generator_control_roof", (0, 0, 3.65), (7.6, 6.6, 0.3), "dark", 0.04)
    for x in (-4.7, 4.7):
        cyl("Generator_turbine_body", (x, 0.7, 3.3), 2.1, 5.0, "alloy", 24, rotation=(math.pi/2, 0, 0))
        for z in (2.0, 3.0, 4.0):
            torus("Generator_turbine_rim", (x, -1.85, z), 1.62, 0.09, "cyan", rotation=(math.pi/2, 0, 0))
        cyl("Generator_turbine_hub", (x, -2.0, 3.0), 0.46, 0.7, "dark", 16, rotation=(math.pi/2, 0, 0))
        box("Generator_mount", (x, 0.7, 0.85), (3.0, 4.2, 0.5), "dark", 0.05)
    for x in (-2.0, 2.0):
        beam("Generator_power_pipe", (x, 3.0, 2.8), (x, 5.8, 5.2), 0.18, "hazard")
    for x in (-7.0, 7.0):
        cyl("Generator_insulator", (x, 4.8, 2.0), 0.38, 2.8, "white", 12)
        beam("Generator_pylon", (x, 4.8, 3.2), (x, 4.8, 6.8), 0.08, "alloy")

def make_extractor():
    decorate_base("Extractor", 18, 15)
    box("Extractor_refinery", (0, 2.5, 3.0), (8, 6.5, 4.8), "sand", 0.15)
    box("Extractor_roof", (0, 2.5, 5.55), (8.5, 7.0, 0.35), "dark", 0.04)
    for x in (-5.8, 5.8):
        cyl("Extractor_storage_tank", (x, 1.5, 3.0), 2.0, 5.2, "steel", 24, bevel=0.05)
        cone("Extractor_tank_top", (x, 1.5, 5.75), 2.0, 0.25, 1.0, "alloy")
        torus("Extractor_tank_band", (x, 1.5, 3.3), 2.02, 0.08, "hazard")
    for z in (1.4, 2.2, 3.0):
        beam("Extractor_front_pipe", (-2.4, -1.1, z), (2.4, -1.1, z), 0.14, "cyan")
    for x in (-2.3, 2.3):
        beam("Extractor_vertical_pipe", (x, -1.1, 1.0), (x, -1.1, 5.5), 0.12, "alloy")
    for x in (-1.1, 1.1):
        box("Extractor_window", (x, -0.83, 4.3), (0.8, 0.08, 0.6), "glass", 0.01)
    box("Extractor_conveyor", (0, -5.2, 1.7), (3.2, 5.5, 0.4), "dark", 0.05, rotation=0)
    for x in (-1.2, 1.2):
        for y in (-6.8, -5.0, -3.2):
            cyl("Extractor_conveyor_roller", (x, y, 1.45), 0.23, 0.18, "alloy", 12, rotation=(0, math.pi/2, 0))

def make_relay():
    decorate_base("Relay", 9, 9)
    cyl("Relay_lower_column", (0, 0, 3.4), 1.15, 5.8, "steel", 20)
    for z, r in ((1.2, 1.7), (3.0, 1.4), (5.0, 1.3), (6.2, 1.9)):
        torus("Relay_signal_ring", (0, 0, z), r, 0.14, "cyan")
    cyl("Relay_core", (0, 0, 7.4), 1.1, 2.2, "dark", 20)
    cone("Relay_cap", (0, 0, 8.8), 1.0, 0.2, 1.2, "hazard")
    for a in range(0, 360, 60):
        rad = math.radians(a)
        x, y = math.cos(rad), math.sin(rad)
        beam("Relay_radial_arm", (x*1.2, y*1.2, 5.5), (x*3.1, y*3.1, 5.5), 0.11, "alloy")
        cyl("Relay_radial_sensor", (x*3.1, y*3.1, 5.5), 0.28, 0.45, "light", 12)

def make_bastion():
    decorate_base("Bastion", 15, 15)
    for a in range(0, 360, 60):
        rad = math.radians(a)
        x, y = math.cos(rad)*4.8, math.sin(rad)*4.8
        box("Bastion_perimeter_wall", (x, y, 1.5), (2.0, 2.0, 2.3), "concrete", 0.08, rotation=a)
        box("Bastion_wall_light", (x, y, 2.7), (0.45, 0.45, 0.14), "hazard", 0.02)
    box("Bastion_core", (0, 0, 2.2), (6.5, 6.5, 3.0), "olive", 0.14)
    box("Bastion_sensor_tower", (0, 0, 5.2), (2.5, 2.5, 3.3), "steel", 0.12)
    cyl("Bastion_sensor_disc", (0, 0, 7.1), 1.7, 0.35, "cyan", 24)
    beam("Bastion_sensor_mast", (0, 0, 7.2), (0, 0, 9.2), 0.07, "alloy")
    for x in (-2.3, 2.3):
        box("Bastion_service_bay", (x, -3.3, 1.7), (1.6, 0.25, 1.7), "dark", 0.03)

def make_research():
    decorate_base("ResearchLab", 20, 15)
    box("ResearchLab_wing_left", (-5.0, 0, 2.5), (6.2, 9.0, 4.3), "steel", 0.12)
    box("ResearchLab_wing_right", (5.0, 0, 2.5), (6.2, 9.0, 4.3), "olive", 0.12)
    box("ResearchLab_bridge", (0, 0, 3.9), (5.0, 5.0, 7.0), "glass", 0.12)
    box("ResearchLab_roof", (0, 0, 7.5), (5.6, 5.6, 0.35), "alloy", 0.05)
    for x in (-5.0, 5.0):
        for y in (-4.65, 0.0, 4.65):
            box("ResearchLab_window", (x, y, 3.2), (4.0, 0.08, 1.2), "cyan", 0.025)
    cyl("ResearchLab_dome_base", (0, 0, 8.3), 2.0, 0.45, "dark", 24)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.65, location=(0, 0, 9.0))
    finish_obj(bpy.context.object, "cyan", 0.0, True).name = "ResearchLab_dome"
    beam("ResearchLab_antenna", (0, 0, 9.0), (0, 0, 13.2), 0.055, "alloy")
    for z in (10.4, 11.6, 12.6):
        torus("ResearchLab_signal_ring", (0, 0, z), 0.45, 0.045, "light")
    box("ResearchLab_entry", (0, -4.62, 1.5), (2.5, 0.15, 2.7), "dark", 0.04)

def make_strategic_systems_complex():
    # Strategic command and charge-management facility. Its design reads as a
    # communications/energy-control campus, not as a real-world launch system.
    decorate_base("StrategicSystemsComplex", 24, 22)

    # Broad control hall and raised signal chamber create a silhouette distinct
    # from the Command Hub and the glass-domed Research Lab.
    box("StrategicSystemsComplex_control_hall", (0, 0.8, 3.1), (13.5, 10.5, 5.2), "steel", 0.20)
    box("StrategicSystemsComplex_upper_shell", (0, 0.8, 5.95), (10.4, 8.0, 1.15), "dark", 0.14)
    box("StrategicSystemsComplex_front_glass", (0, -4.55, 3.85), (7.4, 0.10, 2.4), "glass", 0.025)
    box("StrategicSystemsComplex_entry", (0, -5.15, 1.45), (3.4, 0.22, 2.6), "dark", 0.04)
    box("StrategicSystemsComplex_entry_trim", (0, -5.30, 2.9), (4.0, 0.12, 0.18), "cyan", 0.02)

    # Central signal core: three stacked rings and a compact illuminated crown.
    cyl("StrategicSystemsComplex_core_base", (0, 0.8, 6.72), 3.55, 0.46, "alloy", 32)
    cyl("StrategicSystemsComplex_core_column", (0, 0.8, 8.15), 2.15, 2.5, "glass", 32)
    for z, radius in ((7.15, 3.15), (8.3, 2.55), (9.35, 1.92)):
        torus("StrategicSystemsComplex_signal_ring", (0, 0.8, z), radius, 0.105, "cyan")
    cyl("StrategicSystemsComplex_signal_crown", (0, 0.8, 9.75), 1.2, 0.55, "light", 24)
    beam("StrategicSystemsComplex_signal_spire", (0, 0.8, 10.0), (0, 0.8, 13.2), 0.075, "alloy")

    # Four visible energy-management pylons are architectural service elements.
    # Their placement makes the building readable at default RTS zoom.
    for index, (x, y) in enumerate(((-8.2, -6.4), (8.2, -6.4), (-8.2, 6.4), (8.2, 6.4))):
        box("StrategicSystemsComplex_pylon_base", (x, y, 0.92), (2.4, 2.4, 0.42), "dark", 0.08)
        box("StrategicSystemsComplex_pylon_body", (x, y, 2.55), (1.45, 1.45, 3.0), "olive", 0.12)
        box("StrategicSystemsComplex_pylon_crown", (x, y, 4.25), (1.9, 1.9, 0.42), "alloy", 0.08)
        cyl("StrategicSystemsComplex_pylon_lens", (x, y, 4.58), 0.46, 0.34, "cyan", 20)
        box("StrategicSystemsComplex_pylon_status", (x, y - 0.76, 2.45), (0.32, 0.08, 1.2), "light", 0.02)
        beam("StrategicSystemsComplex_conduit", (x * 0.72, y * 0.72, 1.45), (x * 0.35, y * 0.35, 2.2), 0.16, "hazard")
        torus("StrategicSystemsComplex_pylon_signal", (x, y, 4.9), 0.72, 0.055, "cyan")

    # Low-profile service wings, access path and status pylons.
    for x in (-5.2, 5.2):
        box("StrategicSystemsComplex_service_wing", (x, 4.0, 1.65), (3.8, 4.6, 2.5), "concrete", 0.12)
        box("StrategicSystemsComplex_service_roof", (x, 4.0, 2.98), (4.1, 4.9, 0.22), "steel", 0.04)
    box("StrategicSystemsComplex_access_ramp", (0, -7.3, 0.58), (5.8, 2.8, 0.26), "alloy", 0.04)
    for x in (-10.0, 10.0):
        box("StrategicSystemsComplex_perimeter_marker", (x, 0.0, 1.1), (0.38, 0.38, 1.9), "dark", 0.04)
        cyl("StrategicSystemsComplex_perimeter_light", (x, 0.0, 2.15), 0.20, 0.20, "light", 12)

# Q4 hero architecture is imported from the Blender Modeler skill study module.
# The same tested builders are used by both the study workflow and production GLB export.
_Q4_ARCHITECTURE_MODULE = None
Q4_ARCHITECTURE_ASSETS = {
    "Hangar", "Warehouse", "AdvancedResearchCenter", "IndustrialResearchAnnex"
}

def _q4_architecture_module():
    global _Q4_ARCHITECTURE_MODULE
    if _Q4_ARCHITECTURE_MODULE is not None:
        return _Q4_ARCHITECTURE_MODULE
    helper_path = os.path.abspath(os.path.join(
        os.path.dirname(__file__), "..", "..", ".agents", "skills",
        "blender-modeler", "models", "batch2", "build_batch.py"
    ))
    if not os.path.isfile(helper_path):
        raise RuntimeError("FRONTLINE Q4 architecture skill builder is missing: " + helper_path)
    spec = importlib.util.spec_from_file_location("frontline_q4_architecture_skill", helper_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the FRONTLINE Q4 architecture skill module.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.M = MATS

    # Reuse production PBR materials and asset helpers while preserving the study's
    # all-axis rotations, measured dimensions, roof frames and connected structure.
    def q4_box(name, size, location, material="steel", bevel=0.025, rotation=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.dimensions = size
        obj.rotation_euler = tuple(math.radians(float(value)) for value in rotation)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return finish_obj(obj, material, min(float(bevel), min(size) * 0.18))

    def q4_cylinder(name, radius, depth, location, material="steel",
                    segments=24, rotation=(0, 0, 0), bevel=0.012):
        rotation_radians = tuple(math.radians(float(value)) for value in rotation)
        return cyl(name, location, radius, depth, material, segments,
                   rotation=rotation_radians, bevel=bevel)

    def q4_ring(name, major, minor, location, material="amber", rotation=(0, 0, 0)):
        rotation_radians = tuple(math.radians(float(value)) for value in rotation)
        return torus(name, location, major, minor, material, rotation=rotation_radians)

    def q4_panel(name, center, size, face="glass", frame="dark"):
        q4_box(name + "_frame", size, center, frame, 0.025)
        inner = (size[0] * 0.82, max(0.045, size[1] * 0.34), size[2] * 0.78)
        inside = (center[0], center[1] - size[1] * 0.26, center[2])
        q4_box(name + "_inset", inner, inside, face, 0.012)

    module.box = q4_box
    module.cylinder = q4_cylinder
    module.beam = beam
    module.ring = q4_ring
    module.panel = q4_panel
    module.base = decorate_base
    _Q4_ARCHITECTURE_MODULE = module
    return module


def _build_q4_architecture(builder_name):
    module = _q4_architecture_module()
    module.M = MATS
    builder = getattr(module, builder_name, None)
    if builder is None:
        raise RuntimeError("Q4 architecture builder not found: " + builder_name)
    builder()


def make_hangar():
    _build_q4_architecture("build_hangar")


def make_warehouse():
    _build_q4_architecture("build_warehouse")


def make_advanced_research_center():
    _build_q4_architecture("build_advanced_research")


def make_industrial_research_annex():
    _build_q4_architecture("build_industrial_research_annex")


def make_alloy_deposit():
    # A readable surface resource landmark: layered stone, exposed alloy seams,
    # crystal shards and small logistics markers; no gameplay collision geometry.
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0.0, 0.0, 0.9))
    core = bpy.context.object
    core.name = "AlloyDeposit_StoneCore"
    core.dimensions = (9.0, 7.2, 2.4)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    finish_obj(core, "concrete", 0.12, True)

    for index, (x, y, sx, sy, sz) in enumerate((
        (-2.8, -1.4, 2.4, 1.8, 1.1),
        (2.6, -0.8, 2.1, 1.7, 1.0),
        (-1.6, 2.0, 2.6, 1.8, 1.2),
        (2.4, 2.0, 1.9, 1.5, 0.9),
    )):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1,
            radius=1.0,
            location=(x, y, 0.75 + sz * 0.34))
        rock = bpy.context.object
        rock.name = "AlloyDeposit_Rock_%02d" % index
        rock.dimensions = (sx, sy, sz)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finish_obj(rock, "sand" if index % 2 == 0 else "concrete", 0.0, True)

    for index, (x, y, height, radius) in enumerate((
        (-2.5, -0.6, 3.6, 0.85),
        (0.0, -1.6, 4.5, 0.95),
        (2.6, 0.6, 3.2, 0.75),
        (-0.4, 2.2, 3.5, 0.8),
    )):
        crystal = cone(
            "AlloyDeposit_Crystal_%02d" % index,
            (x, y, 0.85 + height * 0.5),
            radius,
            0.10,
            height,
            "ore",
            vertices=7)
        crystal.rotation_euler[0] = math.radians((index - 1.5) * 8.0)
        crystal.rotation_euler[1] = math.radians((index % 2) * 10.0)

    for x in (-5.2, 5.2):
        box("AlloyDeposit_Stakes", (x, 0.0, 0.85), (0.24, 0.24, 1.7), "dark", 0.025)
        box("AlloyDeposit_HazardBand", (x, -0.03, 1.5), (0.28, 0.28, 0.16), "hazard", 0.01)

    for y in (-3.7, 3.7):
        box("AlloyDeposit_PerimeterMarker", (0.0, y, 0.3), (2.8, 0.18, 0.45), "steel", 0.025)


def make_road_straight():
    # Modular 20 m road section. Keep both ends clear so sections can be
    # snapped end-to-end or combined with a junction/bridge module later.
    box("RoadStraight_asphalt", (0.0, 0.0, 0.24), (8.0, 20.0, 0.48), "dark", 0.10)
    box("RoadStraight_shoulder_left", (-4.2, 0.0, 0.19), (0.55, 20.0, 0.38), "concrete", 0.06)
    box("RoadStraight_shoulder_right", (4.2, 0.0, 0.19), (0.55, 20.0, 0.38), "concrete", 0.06)
    for x in (-3.72, 3.72):
        box("RoadStraight_edge_line", (x, 0.0, 0.50), (0.10, 19.2, 0.025), "hazard", 0.01)
    for y in (-7.5, -2.5, 2.5, 7.5):
        box("RoadStraight_center_dash", (0.0, y, 0.505), (0.12, 1.7, 0.03), "alloy", 0.01)
    for x in (-4.42, 4.42):
        for y in (-8.0, -4.0, 0.0, 4.0, 8.0):
            box("RoadStraight_drain_grate", (x, y, 0.405), (0.18, 1.0, 0.035), "dark", 0.01)
    for x in (-3.45, 3.45):
        for y in (-9.0, 9.0):
            box("RoadStraight_end_marker", (x, y, 0.53), (0.22, 0.35, 0.10), "hazard", 0.015)


def make_bridge_span():
    # A reusable over-water bridge art module. The level must author its
    # supporting terrain/water and collision/navigation rules separately.
    for y in (-7.0, 7.0):
        box("BridgeSpan_pier_footing", (0.0, y, 1.1), (2.4, 2.8, 2.2), "concrete", 0.16)
        for x in (-3.5, 3.5):
            box("BridgeSpan_pier_column", (x, y, 2.15), (1.0, 1.0, 4.3), "concrete", 0.10)
            box("BridgeSpan_pier_cap", (x, y, 4.15), (1.7, 1.5, 0.55), "steel", 0.08)
    box("BridgeSpan_deck", (0.0, 0.0, 4.55), (10.0, 20.0, 0.75), "concrete", 0.12)
    box("BridgeSpan_road_surface", (0.0, 0.0, 4.96), (8.2, 19.5, 0.12), "dark", 0.04)
    for x in (-4.8, 4.8):
        box("BridgeSpan_edge_beam", (x, 0.0, 5.18), (0.42, 20.0, 0.34), "steel", 0.05)
        for y in (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0, 9.0):
            box("BridgeSpan_railing_post", (x, y, 5.95), (0.20, 0.22, 1.5), "alloy", 0.03)
        beam("BridgeSpan_railing_top", (x, -10.0, 6.65), (x, 10.0, 6.65), 0.10, "alloy", 8)
    for x in (-2.5, 2.5):
        beam("BridgeSpan_under_truss", (x, -9.0, 4.0), (x, 9.0, 4.0), 0.16, "steel", 8)
        for y in (-7.0, -3.5, 0.0, 3.5, 7.0):
            beam("BridgeSpan_cross_brace", (x, y, 4.1), (x * 1.35, y + 1.7, 3.55), 0.07, "alloy", 8)
    for y in (-8.0, 8.0):
        for x in (-3.7, 3.7):
            box("BridgeSpan_lane_marker", (x, y, 5.04), (0.18, 1.2, 0.035), "hazard", 0.01)


def make_rocky_cover():
    # A varied, faceted mineral berm with layered strata and smaller talus.
    rock_specs = (
        (-4.6, -1.5, 1.9, 3.8, 2.8, 3.1),
        (-1.6, 1.0, 1.5, 3.2, 3.0, 2.5),
        (2.2, -1.0, 2.2, 4.0, 3.1, 3.6),
        (5.0, 1.2, 1.4, 2.8, 2.5, 2.3),
        (0.2, 3.3, 1.0, 2.6, 2.2, 1.7),
    )
    rock_texture = bpy.data.textures.get("FL_RockMicroRelief")
    if rock_texture is None:
        rock_texture = bpy.data.textures.new("FL_RockMicroRelief", type="CLOUDS")
        rock_texture.noise_scale = 0.48
        rock_texture.noise_depth = 2

    for index, (x, y, z, sx, sy, sz) in enumerate(rock_specs):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=3,
            radius=1.0,
            location=(x, y, z))
        rock = bpy.context.object
        rock.name = "RockyCover_boulder_%02d" % index
        rock.dimensions = (sx, sy, sz)
        rock.rotation_euler = (
            math.radians((index * 7) % 18),
            math.radians((index * 11) % 20),
            math.radians(index * 29))
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        displacement = rock.modifiers.new("Eroded mineral surface", "DISPLACE")
        displacement.texture = rock_texture
        displacement.strength = 0.16
        displacement.mid_level = 0.5
        bpy.context.view_layer.objects.active = rock
        bpy.ops.object.modifier_apply(modifier=displacement.name)
        finish_obj(rock, "sand" if index % 2 == 0 else "concrete", 0.0, False)
        for band in (-0.34, 0.0, 0.34):
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=1.0,
                location=(x, y, z + band*sz))
            strata = bpy.context.object
            strata.name = "RockyCover_strata_%02d" % index
            strata.dimensions = (sx*0.90, sy*0.94, 0.12)
            strata.rotation_euler[2] = math.radians(index*13.0)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            finish_obj(strata, "dark" if index % 2 == 0 else "sand", 0.0, False)

    for index, (x, y, scale) in enumerate((
        (-6.2, -2.4, 0.8), (-3.0, 3.1, 0.65), (3.4, 3.5, 0.75),
        (6.2, -2.6, 0.6), (0.0, -4.8, 0.5),
    )):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=1.0,
            location=(x, y, 0.35 * scale))
        debris = bpy.context.object
        debris.name = "RockyCover_debris_%02d" % index
        debris.scale = (1.3 * scale, 0.9 * scale, 0.7 * scale)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finish_obj(debris, "dark", 0.0, False)
    for index, (x,y,scale) in enumerate((
        (-5.2, 3.8, 0.42), (-2.4, -4.3, 0.36), (1.8, 4.7, 0.40),
        (4.4, -3.6, 0.32), (6.5, 0.0, 0.35), (-6.6, 0.7, 0.30),
    )):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1,
            radius=1.0,
            location=(x, y, 0.20))
        talus = bpy.context.object
        talus.name = "RockyCover_talus_%02d" % index
        talus.scale = (1.4*scale, 1.05*scale, 0.55*scale)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        finish_obj(talus, "concrete", 0.0, False)

    for x in (-5.8, 5.8):
        box("RockyCover_warning_stake", (x, 0.0, 0.85), (0.20, 0.20, 1.7), "dark", 0.025)
        box("RockyCover_warning_band", (x, -0.02, 1.35), (0.23, 0.23, 0.16), "hazard", 0.01)

def make_industrial_barrier():
    # Repeatable 16 m roadside perimeter barrier. Static mesh only in this pass.
    for y in (-6.0, -2.0, 2.0, 6.0):
        box("IndustrialBarrier_concrete_block", (0.0, y, 0.82), (1.25, 3.8, 1.64), "concrete", 0.12)
        box("IndustrialBarrier_steel_cap", (0.0, y, 1.70), (1.4, 3.9, 0.20), "steel", 0.06)
        box("IndustrialBarrier_hazard_face", (0.66, y, 1.0), (0.05, 2.1, 0.55), "hazard", 0.015)
    for x in (-0.48, 0.48):
        beam("IndustrialBarrier_reinforcement", (x, -8.0, 1.45), (x, 8.0, 1.45), 0.055, "alloy", 8)
    for y in (-7.0, 0.0, 7.0):
        box("IndustrialBarrier_reflector_post", (0.0, y, 2.25), (0.16, 0.18, 0.85), "dark", 0.02)
        box("IndustrialBarrier_reflector", (0.0, y - 0.02, 2.47), (0.18, 0.20, 0.18), "light", 0.02)


def make_water_surface():
    # 120 m x 20 m modular water cut. The raised sandy shoulders and foam
    # edge make the channel readable from the oblique RTS camera.
    box("WaterSurface_water_body", (0.0, 0.0, 0.0), (120.0, 20.0, 0.14), "water", 0.0)
    # Low-contrast reflective streaks break the flat colour at RTS zoom without
    # adding animated water or a costly transparent material.
    for index, (x, y, length) in enumerate((
        (-48.0, -5.7, 7.0), (-34.0, 4.8, 5.5), (-20.0, -2.8, 8.0),
        (-6.0, 6.0, 6.0), (10.0, -5.0, 7.5), (25.0, 2.4, 5.0),
        (40.0, -3.8, 8.0), (51.0, 5.4, 4.5),
    )):
        box(
            "WaterSurface_wave_ripple_%02d" % index,
            (x, y, 0.092),
            (length, 0.055, 0.025),
            "blue",
            0.012)
    for y in (-10.35, 10.35):
        box("WaterSurface_sandy_bank", (0.0, y, -0.035), (120.0, 0.75, 0.16), "sand", 0.045)
        box("WaterSurface_foam_edge", (0.0, y * 0.94, 0.095), (120.0, 0.08, 0.035), "light", 0.012)
    for x in (-59.6, 59.6):
        box("WaterSurface_end_bank", (x, 0.0, -0.035), (0.8, 20.8, 0.16), "sand", 0.04)


def make_airfield_runway():
    # Modular 90 m runway strip. Local Y is the runway centreline; the mesh is
    # static art and does not create flight physics or aircraft collision rules.
    box("AirfieldRunway_asphalt", (0.0, 0.0, 0.28), (24.0, 90.0, 0.56), "dark", 0.10)
    box("AirfieldRunway_shoulder_left", (-12.45, 0.0, 0.20), (0.9, 90.0, 0.40), "concrete", 0.06)
    box("AirfieldRunway_shoulder_right", (12.45, 0.0, 0.20), (0.9, 90.0, 0.40), "concrete", 0.06)
    for x in (-10.9, 10.9):
        box("AirfieldRunway_edge_line", (x, 0.0, 0.57), (0.22, 88.0, 0.035), "white", 0.01)
    for y in range(-32, 33, 8):
        box("AirfieldRunway_center_dash", (0.0, float(y), 0.58), (0.28, 4.2, 0.035), "white", 0.01)
    for end in (-1.0, 1.0):
        y = end * 39.0
        for x in (-7.2, -5.0, -2.8, 2.8, 5.0, 7.2):
            box("AirfieldRunway_threshold_bar", (x, y, 0.59), (1.0, 5.0, 0.04), "white", 0.01)
        for x in (-11.2, 11.2):
            cyl("AirfieldRunway_threshold_beacon", (x, y - end * 6.0, 0.72), 0.20, 0.16, "light", 12)
    for x in (-11.3, 11.3):
        for y in range(-32, 33, 8):
            cyl("AirfieldRunway_edge_light", (x, float(y), 0.66), 0.12, 0.12, "cyan", 10)
    for x in (-8.8, 8.8):
        for y in (-24.0, 0.0, 24.0):
            box("AirfieldRunway_service_marker", (x, y, 0.60), (0.45, 0.9, 0.05), "hazard", 0.01)


def make_airfield_apron():
    # Four clearly marked VTOL stands sized for the Hangar parking-slot layout.
    box("AirfieldApron_concrete_pad", (0.0, 0.0, 0.25), (46.0, 38.0, 0.50), "concrete", 0.10)
    box("AirfieldApron_perimeter_trim", (0.0, 0.0, 0.53), (46.5, 38.5, 0.10), "alloy", 0.02)
    box("AirfieldApron_taxi_lane", (0.0, -14.0, 0.59), (40.0, 5.0, 0.08), "dark", 0.035)
    for x in (-16.0, 16.0):
        box("AirfieldApron_taxi_edge", (x, -14.0, 0.65), (0.16, 5.0, 0.04), "hazard", 0.01)
    for index, (x, y) in enumerate(((-8.0, -5.8), (8.0, -5.8), (-8.0, 7.0), (8.0, 7.0))):
        # Rectangular stand perimeter and centreline; the numbered corner pad
        # makes four aircraft spaces legible from the oblique strategy camera.
        for side in (-1.0, 1.0):
            box("AirfieldApron_stand_side_%02d" % index, (x + side * 6.2, y, 0.62), (0.10, 10.6, 0.04), "light", 0.01)
        for end in (-1.0, 1.0):
            box("AirfieldApron_stand_end_%02d" % index, (x, y + end * 5.3, 0.62), (12.5, 0.10, 0.04), "light", 0.01)
        box("AirfieldApron_stand_center_%02d" % index, (x, y, 0.63), (0.12, 7.6, 0.035), "hazard", 0.01)
        for sx in (-5.2, 5.2):
            for sy in (-4.2, 4.2):
                cyl("AirfieldApron_stand_light_%02d" % index, (x + sx, y + sy, 0.72), 0.12, 0.14, "cyan", 10)
    for x in (-21.0, 21.0):
        for y in (-15.0, 0.0, 15.0):
            box("AirfieldApron_yard_marker", (x, y, 0.72), (0.22, 1.2, 0.08), "hazard", 0.01)


def make_air_traffic_control_tower():
    decorate_base("AirTrafficControlTower", 11.0, 11.0)
    box("AirTrafficControlTower_lower_core", (0.0, 0.0, 5.0), (6.2, 6.2, 9.0), "steel", 0.16)
    box("AirTrafficControlTower_service_level", (0.0, 0.0, 10.0), (7.2, 7.2, 1.0), "dark", 0.08)
    box("AirTrafficControlTower_glass_control_room", (0.0, 0.0, 13.1), (10.0, 10.0, 5.6), "glass", 0.16)
    for z in (11.0, 15.2):
        for x in (-4.7, 4.7):
            box("AirTrafficControlTower_window_mullion", (x, 0.0, z), (0.16, 9.5, 0.18), "alloy", 0.02)
        for y in (-4.7, 4.7):
            box("AirTrafficControlTower_window_mullion", (0.0, y, z), (9.5, 0.16, 0.18), "alloy", 0.02)
    box("AirTrafficControlTower_roof_canopy", (0.0, 0.0, 16.1), (11.4, 11.4, 0.45), "dark", 0.08)
    for x in (-4.5, 4.5):
        for y in (-4.5, 4.5):
            beam("AirTrafficControlTower_support", (x, y, 9.5), (x, y, 10.7), 0.10, "hazard")
    cyl("AirTrafficControlTower_radar_base", (0.0, 0.0, 17.0), 1.2, 0.65, "alloy", 20)
    cyl("AirTrafficControlTower_radar_dish", (0.0, 0.0, 18.1), 1.5, 0.18, "cyan", 24)
    beam("AirTrafficControlTower_antenna", (0.0, 0.0, 18.0), (0.0, 0.0, 22.0), 0.06, "alloy")
    for z in (18.8, 20.2, 21.6):
        torus("AirTrafficControlTower_signal_ring", (0.0, 0.0, z), 0.38, 0.05, "light")
    for x in (-3.8, 3.8):
        box("AirTrafficControlTower_signal_panel", (x, -5.2, 14.0), (0.8, 0.14, 1.6), "cyan", 0.03)
    for x in (-4.4, 4.4):
        box("AirTrafficControlTower_roof_beacon", (x, -4.4, 16.6), (0.26, 0.26, 0.42), "light", 0.03)


def make_trade():
    decorate_base("TradeExchange", 18, 14)
    box("TradeExchange_market_hall", (0, 0, 3.0), (12.5, 8.5, 4.8), "steel", 0.12)
    box("TradeExchange_roof", (0, 0, 5.5), (13.0, 9.0, 0.4), "dark", 0.05)
    box("TradeExchange_display", (0, -4.35, 4.4), (7.0, 0.15, 1.45), "cyan", 0.025)
    for x in (-5.4, 5.4):
        box("TradeExchange_tower", (x, 2.5, 5.7), (1.2, 1.2, 6.0), "olive", 0.08)
        cyl("TradeExchange_signal", (x, 2.5, 8.8), 0.48, 0.5, "light", 16)
    box("TradeExchange_conveyor", (0, -7.0, 1.5), (8.5, 3.0, 0.45), "dark", 0.05)
    for x in (-2.8, 0, 2.8):
        box("TradeExchange_cargo", (x, -7.0, 2.2), (1.5, 1.3, 1.0), "hazard", 0.04)


# Additional canonical buildings for the 46-type product roster. Bastion remains
# in the art registry as a legacy/source building until its product classification
# is reconciled; these profiles fill the 36 named gaps in the product bible.
FACILITY_PROFILES = {
    # Shared buildings
    "OperationsCenter": ("command_campus", "campus", 20, 15, 7.2, "steel", "cyan"),
    "Refinery": ("hall", "tanks", 24, 18, 5.4, "olive", "hazard"),
    "ResourceSilo": ("round", "silos", 17, 16, 4.2, "steel", "cyan"),
    "AirfieldControlTower": ("tower", "radar", 16, 14, 11.0, "glass", "light"),
    "RepairDepot": ("hall", "repair", 22, 16, 5.2, "olive", "hazard"),
    "ForwardOutpost": ("yard", "outpost", 17, 14, 4.2, "sand", "cyan"),

    # Industrial doctrine
    "HeavyFabricator": ("hall", "gantry", 25, 19, 7.2, "steel", "warm"),
    "PrecisionAssemblyHall": ("twin", "lab", 23, 17, 6.6, "blue", "cyan"),
    "MaterialsFoundry": ("hall", "furnace", 23, 19, 6.4, "olive", "hazard"),
    "PowerSubstation": ("yard", "power", 22, 18, 4.4, "concrete", "light"),
    "GridControlPlant": ("cross", "grid", 22, 18, 5.8, "steel", "cyan"),
    "ReinforcedWarehouse": ("hall", "reinforced", 24, 18, 6.5, "olive", "hazard"),
    "AutomatedServiceWorks": ("yard", "repair", 22, 17, 5.2, "steel", "cyan"),
    "InfrastructureBureau": ("office", "office", 20, 16, 7.0, "concrete", "light"),
    "HeavyTransportDepot": ("yard", "gantry", 25, 19, 5.0, "sand", "hazard"),
    "IndustrialResearchAnnex": ("twin", "lab", 21, 17, 6.2, "steel", "cyan"),

    # Rapid-supply doctrine
    "DispatchCenter": ("portal", "portal", 18, 15, 8.5, "blue", "light"),
    "ForwardSupplyDepot": ("yard", "supply", 21, 18, 4.5, "sand", "hazard"),
    "TransitHub": ("terminal", "gantry", 25, 17, 6.0, "steel", "cyan"),
    "MobileWorkshopStation": ("hall", "repair", 19, 15, 4.8, "olive", "warm"),
    "CargoTerminal": ("terminal", "supply", 26, 19, 6.3, "steel", "hazard"),
    "RouteCoordinationCenter": ("bridge", "bridge", 18, 16, 9.2, "glass", "cyan"),
    "FieldEngineeringBase": ("yard", "outpost", 19, 16, 4.4, "olive", "light"),
    "SupplyRelayStation": ("tower", "antenna", 18, 16, 7.8, "steel", "cyan"),
    "ExpansionCommandPost": ("yard", "outpost", 20, 16, 4.8, "sand", "cyan"),
    "LogisticsPlanningOffice": ("office", "office", 19, 16, 6.6, "steel", "light"),

    # Signal and research doctrine
    "AdvancedResearchCenter": ("twin", "lab", 23, 18, 7.8, "glass", "cyan"),
    "DataCenter": ("hall", "server", 24, 19, 6.2, "steel", "light"),
    "SensorArray": ("radial", "radar", 21, 21, 8.2, "steel", "cyan"),
    "CommunicationsAmplifier": ("tower", "antenna", 20, 17, 10.2, "blue", "cyan"),
    "SimulationCenter": ("radial", "ring", 21, 20, 6.8, "glass", "light"),
    "MaterialsLab": ("twin", "lab", 20, 16, 5.8, "concrete", "cyan"),
    "SignalAnalysisLab": ("office", "radar", 20, 17, 7.3, "steel", "cyan"),
    "RemoteSurveyStation": ("tower", "radar", 18, 16, 9.0, "sand", "light"),
    "ExperimentalSystemsLab": ("round", "ring", 22, 20, 7.2, "steel", "warm"),
    "CommandArchive": ("tower", "archive", 19, 17, 9.5, "concrete", "cyan"),
}


FACILITY_VISUAL_SIGNATURES = {
    # Shared
    "OperationsCenter": "operations_campus_signal",
    "Refinery": "refinery_tank_gallery",
    "ResourceSilo": "resource_silo_cluster",
    "AirfieldControlTower": "airfield_observation_cab",
    "RepairDepot": "repair_triple_service_frame",
    "ForwardOutpost": "fortress_perimeter",
    # Industrial doctrine
    "HeavyFabricator": "heavy_fabrication_gantry",
    "PrecisionAssemblyHall": "precision_clean_spine",
    "MaterialsFoundry": "foundry_furnace_cluster",
    "PowerSubstation": "power_substation_bus_frame",
    "GridControlPlant": "grid_control_truss",
    "ReinforcedWarehouse": "reinforced_warehouse_gate",
    "AutomatedServiceWorks": "automated_robotic_service_line",
    "InfrastructureBureau": "infrastructure_stepped_tower",
    "HeavyTransportDepot": "heavy_transport_freight_rack",
    "IndustrialResearchAnnex": "industrial_research_terrace",
    # Rapid-supply doctrine
    "DispatchCenter": "dispatch_portal_controls",
    "ForwardSupplyDepot": "forward_supply_canopy",
    "TransitHub": "transit_docking_spine",
    "MobileWorkshopStation": "mobile_modular_workshop",
    "CargoTerminal": "cargo_loading_arch",
    "RouteCoordinationCenter": "route_bridge_signal_array",
    "FieldEngineeringBase": "field_engineering_crane_yard",
    "SupplyRelayStation": "supply_relay_spire",
    "ExpansionCommandPost": "expansion_modular_command",
    "LogisticsPlanningOffice": "logistics_elevated_planner",
    # Signal and research doctrine
    "AdvancedResearchCenter": "advanced_observatory_crown",
    "DataCenter": "data_cooling_farm",
    "SensorArray": "sensor_radial_array",
    "CommunicationsAmplifier": "communications_signal_frame",
    "SimulationCenter": "simulation_resonance_ring",
    "MaterialsLab": "materials_test_platform",
    "SignalAnalysisLab": "signal_analysis_dish",
    "RemoteSurveyStation": "remote_survey_tripod",
    "ExperimentalSystemsLab": "experimental_globe_ring",
    "CommandArchive": "command_archive_stack",
}


def apply_facility_visual_signature(
    name, body_w, body_d, footprint_x, footprint_y, base_z, height, primary, accent
):
    """Add a function-led, large-scale silhouette cue to a profiled facility."""
    signature = FACILITY_VISUAL_SIGNATURES[name]
    top = base_z + height
    center = base_z + height * 0.5

    # These four have distinctive primary geometry in their base recipes already.
    if signature in {
        "refinery_tank_gallery",
        "resource_silo_cluster",
        "foundry_furnace_cluster",
        "sensor_radial_array",
        "simulation_resonance_ring",
        "experimental_globe_ring",
    }:
        return

    if signature == "operations_campus_signal":
        # Small asymmetrical signal elements support the split-wing command silhouette.
        for x, z, radius in ((-5.65, top + 1.15, 0.34), (-1.85, top + 0.75, 0.24)):
            torus(name + "_sig_campus_signal_ring", (x, 0.35, z), radius, 0.045, accent)
        box(name + "_sig_campus_status_panel",
            (-3.75, -1.63, base_z + height * 0.88), (1.35, 0.08, 0.32), "cyan", 0.018)
        for x in (-5.80, -1.70):
            box(name + "_sig_campus_mast_marker",
                (x, 0.35, top + 0.35), (0.22, 0.22, 0.18), "light", 0.025)

    elif signature == "airfield_observation_cab":
        box(name + "_sig_control_stem", (0, 0.25, base_z + height * 0.47), (body_w * 0.24, body_d * 0.25, height * 0.96), "steel", 0.10)
        box(name + "_sig_control_cabin", (0, 0.25, base_z + height * 0.93), (body_w * 0.92, body_d * 0.86, height * 0.26), "glass", 0.10)
        box(name + "_sig_control_canopy", (0, 0.25, base_z + height * 1.08), (body_w * 1.04, body_d * 0.98, 0.34), "dark", 0.06)
        box(name + "_sig_control_gallery", (0, -body_d * 0.54, base_z + height * 0.86), (body_w * 1.18, 0.42, 0.30), accent, 0.05)
        beam(name + "_sig_control_radar", (0, 0.25, top + 0.2), (0, 0.25, top + 2.8), 0.08, "alloy")

    elif signature == "repair_triple_service_frame":
        for x in (-body_w * 0.34, 0, body_w * 0.34):
            for side in (-1, 1):
                beam(name + "_sig_repair_leg", (x + side * body_w * 0.11, -body_d * 0.12, 0.9), (x + side * body_w * 0.11, -body_d * 0.12, top + 1.2), 0.14, "alloy")
            beam(name + "_sig_repair_crossbar", (x - body_w * 0.11, -body_d * 0.12, top + 1.2), (x + body_w * 0.11, -body_d * 0.12, top + 1.2), 0.16, accent)
            box(name + "_sig_repair_pad", (x, -body_d * 0.18, 0.82), (body_w * 0.22, body_d * 0.60, 0.18), "dark", 0.04)

    elif signature == "fortress_perimeter":
        for x in (-footprint_x * 0.40, footprint_x * 0.40):
            for y in (-footprint_y * 0.36, footprint_y * 0.36):
                box(name + "_sig_guard_tower", (x, y, base_z + height * 0.47), (1.55, 1.55, height * 0.98), "dark", 0.08)
                box(name + "_sig_guard_cap", (x, y, base_z + height * 0.98), (2.05, 2.05, 0.42), accent, 0.05)
        for y in (-footprint_y * 0.36, footprint_y * 0.36):
            box(name + "_sig_reinforced_wall", (0, y, 1.65), (footprint_x * 0.78, 0.58, 2.25), "concrete", 0.08)
        box(name + "_sig_gatehouse", (0, -footprint_y * 0.37, base_z + 2.0), (body_w * 0.42, 0.78, 3.6), "steel", 0.08)

    elif signature == "heavy_fabrication_gantry":
        for y in (-body_d * 0.30, body_d * 0.30):
            for x in (-body_w * 0.43, body_w * 0.43):
                beam(name + "_sig_fabricator_leg", (x, y, 0.95), (x, y, top + 2.7), 0.18, "alloy")
            beam(name + "_sig_fabricator_girder", (-body_w * 0.43, y, top + 2.7), (body_w * 0.43, y, top + 2.7), 0.22, accent)
            box(name + "_sig_fabricator_trolley", (0, y, top + 1.7), (2.25, 1.55, 1.45), "dark", 0.07)
            beam(name + "_sig_fabricator_hoist", (0, y, top + 1.0), (0, y, top - 1.8), 0.09, "alloy")

    elif signature == "precision_clean_spine":
        box(name + "_sig_precision_spine", (0, 0.22, base_z + height * 0.66), (body_w * 0.32, body_d * 0.40, height * 0.82), "glass", 0.10)
        for side in (-1, 1):
            x = side * body_w * 0.34
            box(name + "_sig_clean_wing", (x, 0.35, base_z + height * 0.33), (body_w * 0.34, body_d * 0.72, height * 0.62), "white", 0.10)
            box(name + "_sig_clean_roof", (x, 0.35, base_z + height * 0.66), (body_w * 0.38, body_d * 0.78, 0.28), accent, 0.035)
        beam(name + "_sig_clean_conveyor", (-body_w * 0.46, -body_d * 0.36, 1.2), (body_w * 0.46, -body_d * 0.36, 1.2), 0.13, "alloy")

    elif signature == "power_substation_bus_frame":
        for x in (-body_w * 0.40, body_w * 0.40):
            beam(name + "_sig_substation_pylon", (x, body_d * 0.30, 0.8), (x, body_d * 0.30, top + 2.4), 0.14, "alloy")
        for z in (top + 0.55, top + 1.65):
            beam(name + "_sig_substation_bus", (-body_w * 0.48, body_d * 0.30, z), (body_w * 0.48, body_d * 0.30, z), 0.12, accent)
        for x in (-body_w * 0.26, 0, body_w * 0.26):
            box(name + "_sig_substation_transformer", (x, -body_d * 0.28, 1.9), (2.5, 2.5, 2.2), "steel", 0.08)

    elif signature == "grid_control_truss":
        for x in (-body_w * 0.42, body_w * 0.42):
            for y in (-body_d * 0.32, body_d * 0.32):
                beam(name + "_sig_grid_leg", (x, y, 0.8), (x, y, top + 2.5), 0.12, "alloy")
        for z in (top + 0.5, top + 1.8):
            beam(name + "_sig_grid_crossbar", (-body_w * 0.44, 0, z), (body_w * 0.44, 0, z), 0.13, accent)
        beam(name + "_sig_grid_diagonal_a", (-body_w * 0.42, -body_d * 0.32, top + 0.5), (body_w * 0.42, body_d * 0.32, top + 1.8), 0.07, "steel")
        beam(name + "_sig_grid_diagonal_b", (body_w * 0.42, -body_d * 0.32, top + 0.5), (-body_w * 0.42, body_d * 0.32, top + 1.8), 0.07, "steel")

    elif signature == "reinforced_warehouse_gate":
        for x in (-body_w * 0.48, body_w * 0.48):
            box(name + "_sig_warehouse_buttress", (x, -body_d * 0.10, center), (1.25, body_d * 0.95, height * 1.02), "dark", 0.08)
        box(name + "_sig_warehouse_gate", (0, -body_d * 0.53, base_z + height * 0.32), (body_w * 0.54, 0.30, height * 0.56), "steel", 0.07)
        box(name + "_sig_warehouse_armour_cap", (0, 0.20, top + 0.35), (body_w * 1.12, body_d * 1.12, 0.56), "dark", 0.06)

    elif signature == "automated_robotic_service_line":
        beam(name + "_sig_robot_overhead_rail", (-body_w * 0.43, 0.25, top + 1.9), (body_w * 0.43, 0.25, top + 1.9), 0.18, "alloy")
        for x in (-body_w * 0.30, body_w * 0.30):
            beam(name + "_sig_robot_arm_upper", (x, 0.25, top + 1.7), (x * 0.78, -body_d * 0.20, base_z + height * 0.52), 0.20, accent)
            beam(name + "_sig_robot_arm_lower", (x * 0.78, -body_d * 0.20, base_z + height * 0.52), (x * 0.52, -body_d * 0.40, 2.2), 0.16, "alloy")
            cyl(name + "_sig_robot_joint", (x * 0.78, -body_d * 0.20, base_z + height * 0.52), 0.38, 0.45, "dark", 16)
        box(name + "_sig_robot_service_lane", (0, -body_d * 0.42, 0.95), (body_w * 0.62, body_d * 0.24, 0.22), "dark", 0.03)

    elif signature == "infrastructure_stepped_tower":
        for index, scale in enumerate((1.0, 0.78, 0.56)):
            z = base_z + height * (0.25 + index * 0.24)
            box(name + "_sig_bureau_tier", (0, 0.28 + index * 0.20, z), (body_w * scale, body_d * scale, height * 0.34), "concrete" if index == 0 else "steel", 0.10)
        for x in (-body_w * 0.30, 0, body_w * 0.30):
            box(name + "_sig_bureau_pillar", (x, -body_d * 0.54, base_z + 1.8), (0.58, 0.58, 3.6), "alloy", 0.04)

    elif signature == "heavy_transport_freight_rack":
        for x in (-body_w * 0.43, body_w * 0.43):
            for y in (-body_d * 0.28, body_d * 0.28):
                beam(name + "_sig_freight_rack_post", (x, y, 0.8), (x, y, top + 1.8), 0.15, "alloy")
            for z in (base_z + 2.2, base_z + 4.4, top + 1.8):
                beam(name + "_sig_freight_shelf", (x, -body_d * 0.32, z), (x, body_d * 0.32, z), 0.13, accent)
        beam(name + "_sig_freight_gantry", (-body_w * 0.43, body_d * 0.28, top + 1.8), (body_w * 0.43, body_d * 0.28, top + 1.8), 0.20, "steel")

    elif signature == "industrial_research_terrace":
        for index, x in enumerate((-body_w * 0.36, 0, body_w * 0.36)):
            scale = (0.34, 0.46, 0.30)[index]
            z = base_z + height * (0.35 if index != 1 else 0.55)
            box(name + "_sig_annex_terrace", (x, 0.22, z), (body_w * scale, body_d * 0.62, height * (0.58 if index == 1 else 0.72)), "glass" if index == 1 else "steel", 0.09)
        beam(name + "_sig_annex_bridge", (-body_w * 0.30, -0.10, base_z + height * 0.74), (body_w * 0.30, -0.10, base_z + height * 0.74), 0.14, accent)

    elif signature == "dispatch_portal_controls":
        # The primary opening is already built by the portal recipe.
        box(name + "_sig_dispatch_status_display",
            (0.0, -2.54, 10.42), (3.85, 0.10, 0.62), accent, 0.025)
        box(name + "_sig_dispatch_display_glass",
            (0.0, -2.605, 10.42), (3.25, 0.035, 0.40), "glass", 0.01)
        for x in (-6.25, 6.25):
            for z in (3.2, 5.4, 7.6):
                box(name + "_sig_dispatch_clearance_marker",
                    (x, -2.10, z), (0.16, 0.10, 0.42), "light", 0.012)

    elif signature == "forward_supply_canopy":
        for x in (-body_w * 0.43, body_w * 0.43):
            for y in (-body_d * 0.35, body_d * 0.35):
                beam(name + "_sig_supply_canopy_leg", (x, y, 0.8), (x, y, top + 0.6), 0.13, "alloy")
        box(name + "_sig_supply_canopy_roof", (0, 0.10, top + 0.8), (body_w * 1.10, body_d * 1.12, 0.30), "steel", 0.05)
        for x in (-body_w * 0.28, 0, body_w * 0.28):
            box(name + "_sig_supply_stack", (x, 0.25, 1.6), (body_w * 0.16, body_d * 0.32, 2.5), "sand", 0.06)

    elif signature == "transit_docking_spine":
        box(name + "_sig_transit_spine", (0, 0.22, base_z + height * 0.58), (body_w * 0.26, body_d * 0.92, height * 0.82), "steel", 0.10)
        for x in (-body_w * 0.42, body_w * 0.42):
            for y in (-body_d * 0.28, body_d * 0.28):
                box(name + "_sig_transit_dock", (x, y, base_z + height * 0.26), (body_w * 0.24, body_d * 0.30, height * 0.44), "concrete", 0.08)
        beam(name + "_sig_transit_link", (-body_w * 0.45, -body_d * 0.10, base_z + height * 0.74), (body_w * 0.45, -body_d * 0.10, base_z + height * 0.74), 0.13, accent)

    elif signature == "mobile_modular_workshop":
        for index, (x, y, z, scale) in enumerate((
            (-body_w * 0.25, 0.25, 1.9, 0.72),
            (body_w * 0.25, 0.25, 2.7, 0.82),
            (0, body_d * 0.32, 3.4, 0.48),
        )):
            box(name + "_sig_workshop_module", (x, y, z), (body_w * 0.42 * scale, body_d * 0.48 * scale, 2.4 * scale), "steel" if index != 2 else "olive", 0.07)
        beam(name + "_sig_workshop_service_pipe", (-body_w * 0.42, -body_d * 0.30, 2.8), (body_w * 0.42, -body_d * 0.30, 2.8), 0.14, accent)

    elif signature == "cargo_loading_arch":
        for x in (-body_w * 0.45, body_w * 0.45):
            beam(name + "_sig_cargo_arch_leg", (x, -body_d * 0.20, 0.9), (x, -body_d * 0.20, top + 2.0), 0.22, "alloy")
        beam(name + "_sig_cargo_arch_roof", (-body_w * 0.45, -body_d * 0.20, top + 2.0), (body_w * 0.45, -body_d * 0.20, top + 2.0), 0.26, accent)
        for x in (-body_w * 0.28, 0, body_w * 0.28):
            box(name + "_sig_cargo_loading_bay", (x, -body_d * 0.30, base_z + height * 0.40), (body_w * 0.18, 0.24, height * 0.65), "dark", 0.04)

    elif signature == "route_bridge_signal_array":
        # Unequal signal modules across the elevated coordination deck.
        for x, z, scale in ((-4.2, 9.96, 0.70), (0.0, 10.18, 1.0), (4.2, 9.96, 0.70)):
            box(name + "_sig_route_signal_node",
                (x, 0.25, z), (1.35 * scale, 1.10 * scale, 0.52 * scale), "dark", 0.04)
            torus(name + "_sig_route_signal_ring",
                  (x, 0.25, z + 0.34 * scale), 0.30 * scale, 0.045, accent)
        for x in (-5.4, 5.4):
            box(name + "_sig_route_bridge_marker",
                (x, -1.93, 9.84), (0.22, 0.12, 0.28), "light", 0.018)

    elif signature == "field_engineering_crane_yard":
        for x in (-body_w * 0.42, body_w * 0.42):
            beam(name + "_sig_engineering_crane_leg", (x, body_d * 0.30, 0.7), (x, body_d * 0.30, top + 3.0), 0.18, "alloy")
        beam(name + "_sig_engineering_crane_boom", (-body_w * 0.45, body_d * 0.30, top + 3.0), (body_w * 0.45, body_d * 0.30, top + 3.0), 0.20, accent)
        beam(name + "_sig_engineering_hook", (body_w * 0.20, body_d * 0.30, top + 2.8), (body_w * 0.20, body_d * 0.30, top - 1.0), 0.09, "dark")

    elif signature == "supply_relay_spire":
        cyl(name + "_sig_supply_relay_core", (0, 0.25, base_z + height * 0.58), body_w * 0.13, height * 1.18, "steel", 24)
        for z, radius in ((base_z + height * 0.42, body_w * 0.22), (base_z + height * 0.72, body_w * 0.30), (base_z + height * 0.96, body_w * 0.36)):
            torus(name + "_sig_supply_relay_ring", (0, 0.25, z), radius, 0.13, accent)
        for angle in (0, 120, 240):
            a = math.radians(angle)
            x, y = math.cos(a) * body_w * 0.42, 0.25 + math.sin(a) * body_d * 0.42
            beam(name + "_sig_supply_relay_mast", (x, y, 1.0), (x, y, top + 1.1), 0.10, "alloy")

    elif signature == "expansion_modular_command":
        for x in (-body_w * 0.30, body_w * 0.30):
            for y in (-body_d * 0.28, body_d * 0.28):
                beam(name + "_sig_expansion_stilt", (x, y, 0.75), (x, y, base_z + height * 0.72), 0.16, "alloy")
        box(name + "_sig_expansion_command_pod", (0, 0.10, base_z + height * 0.84), (body_w * 0.58, body_d * 0.62, height * 0.42), "glass", 0.08)
        for side in (-1, 1):
            beam(name + "_sig_expansion_arm", (side * body_w * 0.22, 0.10, base_z + height * 0.64), (side * body_w * 0.58, 0.10, base_z + height * 0.64), 0.16, accent)
            box(name + "_sig_expansion_pod", (side * body_w * 0.60, 0.10, base_z + height * 0.48), (body_w * 0.20, body_d * 0.28, 1.3), "steel", 0.06)

    elif signature == "logistics_elevated_planner":
        for x in (-body_w * 0.36, body_w * 0.36):
            for y in (-body_d * 0.25, body_d * 0.25):
                beam(name + "_sig_logistics_pillar", (x, y, 0.8), (x, y, base_z + height * 0.72), 0.13, "alloy")
        box(name + "_sig_logistics_control_deck", (0, 0.20, base_z + height * 0.80), (body_w * 0.78, body_d * 0.68, height * 0.40), "glass", 0.10)
        torus(name + "_sig_logistics_route_ring", (0, 0.20, base_z + height * 0.54), body_w * 0.40, 0.12, accent)

    elif signature == "advanced_observatory_crown":
        cyl(name + "_sig_observatory_base", (0, 0.20, base_z + height * 0.74), body_w * 0.30, 1.0, "dark", 28)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=body_w * 0.23, location=(0, 0.20, top + body_w * 0.16))
        finish_obj(bpy.context.object, "glass", 0.0, True).name = name + "_sig_observatory_dome"
        torus(name + "_sig_observatory_ring", (0, 0.20, top + body_w * 0.16), body_w * 0.25, 0.12, accent)
        for angle in (0, 90, 180, 270):
            a = math.radians(angle)
            x, y = math.cos(a) * body_w * 0.42, 0.20 + math.sin(a) * body_d * 0.42
            box(name + "_sig_observatory_pod", (x, y, base_z + height * 0.36), (2.2, 2.6, height * 0.48), "steel", 0.08)

    elif signature == "data_cooling_farm":
        for x in (-body_w * 0.35, 0, body_w * 0.35):
            cyl(name + "_sig_data_cooling_tower", (x, body_d * 0.28, base_z + 2.8), 1.45, 5.5, "concrete", 24)
            torus(name + "_sig_data_cooling_lip", (x, body_d * 0.28, base_z + 5.5), 1.32, 0.10, accent)
            cyl(name + "_sig_data_fan", (x, body_d * 0.28, base_z + 5.65), 0.85, 0.18, "dark", 20)
        beam(name + "_sig_data_pipe", (-body_w * 0.48, body_d * 0.28, base_z + 1.8), (body_w * 0.48, body_d * 0.28, base_z + 1.8), 0.12, "alloy")

    elif signature == "materials_test_platform":
        box(name + "_sig_materials_test_platform", (0, 0.22, 1.1), (body_w * 0.88, body_d * 0.66, 0.42), "dark", 0.05)
        for x in (-body_w * 0.30, 0, body_w * 0.30):
            cyl(name + "_sig_materials_vessel", (x, body_d * 0.22, base_z + 3.4), 1.08, 5.7, "glass", 24)
            torus(name + "_sig_materials_collar", (x, body_d * 0.22, base_z + 4.5), 1.12, 0.08, accent)
            beam(name + "_sig_materials_pipe", (x, body_d * 0.22, base_z + 6.0), (x, -body_d * 0.34, base_z + 6.0), 0.10, "alloy")

    elif signature == "communications_signal_frame":
        for x in (-body_w * 0.44, body_w * 0.44):
            beam(name + "_sig_comms_pylon", (x, 0.25, 0.8), (x, 0.25, top + 3.8), 0.14, "alloy")
            for z in (top + 1.0, top + 2.6, top + 3.6):
                torus(name + "_sig_comms_ring", (x, 0.25, z), 0.62, 0.07, accent)
        for z in (top + 1.8, top + 3.4):
            beam(name + "_sig_comms_bridge", (-body_w * 0.44, 0.25, z), (body_w * 0.44, 0.25, z), 0.13, "steel")

    elif signature == "signal_analysis_dish":
        beam(name + "_sig_analysis_support", (body_w * 0.10, body_d * 0.18, base_z + 2.0), (body_w * 0.10, body_d * 0.18, top + 3.5), 0.16, "alloy")
        torus(name + "_sig_analysis_dish_rim", (body_w * 0.10, -body_d * 0.18, top + 2.2), body_w * 0.23, 0.18, accent, rotation=(math.pi / 2.0, 0, 0))
        cyl(name + "_sig_analysis_dish_face", (body_w * 0.10, -body_d * 0.24, top + 2.2), body_w * 0.20, 0.16, "glass", 28, rotation=(math.pi / 2.0, 0, 0))
        beam(name + "_sig_analysis_feed", (body_w * 0.10, -body_d * 0.42, top + 2.2), (body_w * 0.10, -body_d * 0.42, top + 1.0), 0.08, "alloy")

    elif signature == "remote_survey_tripod":
        apex = Vector((0, 0.20, top + 1.4))
        for angle in (0, 120, 240):
            a = math.radians(angle)
            foot = Vector((math.cos(a) * body_w * 0.42, 0.20 + math.sin(a) * body_d * 0.42, 0.75))
            beam(name + "_sig_survey_leg", foot, apex, 0.18, "alloy")
        cyl(name + "_sig_survey_platform", (0, 0.20, top + 1.25), body_w * 0.25, 0.48, "steel", 24)
        torus(name + "_sig_survey_dish", (0, 0.20, top + 2.0), body_w * 0.22, 0.12, accent, rotation=(math.pi / 2.0, 0, 0))
        beam(name + "_sig_survey_mast", (0, 0.20, top + 1.4), (0, 0.20, top + 5.0), 0.10, "alloy")

    elif signature == "command_archive_stack":
        for x in (-body_w * 0.32, 0, body_w * 0.32):
            for level in range(3):
                box(name + "_sig_archive_block", (x, body_d * 0.28, base_z + 1.7 + level * height * 0.27), (body_w * 0.22, body_d * 0.28, height * 0.28), "dark", 0.06)
            for z in (base_z + 2.2, base_z + 4.2, base_z + 6.2):
                box(name + "_sig_archive_index", (x, -body_d * 0.20, z), (body_w * 0.12, 0.12, 0.18), accent, 0.02)

    else:
        raise RuntimeError(f"No architectural signature builder for {name}: {signature}")


def apply_facility_silhouette_boost(
    name, body_w, body_d, footprint_x, footprint_y, base_z, height, primary, accent
):
    """Add exposed large-scale architecture to facilities whose base hall reads too generically."""
    top = base_z + height
    center = base_z + height * 0.5

    if name == "Refinery":
        # Distillation columns rise behind the processing hall; they remain visible over its roof.
        for index, x in enumerate((-body_w * 0.34, 0.0, body_w * 0.34)):
            column_height = (5.8, 7.2, 6.2)[index]
            cyl(name + "_silhouette_distillation_column",
                (x, body_d * 0.56, top + column_height * 0.48),
                (1.15, 1.35, 1.05)[index], column_height, "alloy", 20)
            torus(name + "_silhouette_column_collar",
                  (x, body_d * 0.56, top + column_height * 0.78),
                  (1.18, 1.38, 1.08)[index], 0.12, accent)
        beam(name + "_silhouette_pipe_bridge",
             (-body_w * 0.46, body_d * 0.58, top + 5.6),
             (body_w * 0.46, body_d * 0.58, top + 5.6), 0.19, "hazard")
        beam(name + "_silhouette_service_walkway",
             (-body_w * 0.42, body_d * 0.56, top + 2.2),
             (body_w * 0.42, body_d * 0.56, top + 2.2), 0.13, "steel")

    elif name == "MaterialsFoundry":
        # Three exposed furnace stacks create a distinctive skyline above the foundry hall.
        for index, x in enumerate((-body_w * 0.34, 0.0, body_w * 0.34)):
            stack_height = (6.2, 8.0, 6.8)[index]
            cyl(name + "_silhouette_furnace_stack",
                (x, body_d * 0.52, top + stack_height * 0.48),
                (1.15, 1.55, 1.20)[index], stack_height, "dark", 20)
            torus(name + "_silhouette_furnace_lip",
                  (x, body_d * 0.52, top + stack_height * 0.92),
                  (1.20, 1.60, 1.25)[index], 0.14, accent)
        beam(name + "_silhouette_foundry_flue",
             (-body_w * 0.42, body_d * 0.52, top + 4.4),
             (body_w * 0.42, body_d * 0.52, top + 4.4), 0.16, "alloy")

    elif name == "DataCenter":
        # Cooling towers and visible fan caps sit above the server blocks instead of inside them.
        for index, x in enumerate((-body_w * 0.34, 0.0, body_w * 0.34)):
            radius = (1.35, 1.65, 1.35)[index]
            cyl(name + "_silhouette_cooling_tower",
                (x, body_d * 0.52, top + 2.15), radius, 4.3, "concrete", 24)
            cyl(name + "_silhouette_fan_cap",
                (x, body_d * 0.52, top + 4.42), radius * 1.08, 0.30, "dark", 24)
            torus(name + "_silhouette_fan_rim",
                  (x, body_d * 0.52, top + 4.60), radius * 1.06, 0.10, accent)
        beam(name + "_silhouette_cooling_header",
             (-body_w * 0.43, body_d * 0.52, top + 4.9),
             (body_w * 0.43, body_d * 0.52, top + 4.9), 0.13, "alloy")

    elif name == "RepairDepot":
        # An open-front service gantry projects beyond the building face, with visible work pads.
        front_y = -body_d * 0.67
        for x in (-body_w * 0.43, body_w * 0.43):
            beam(name + "_silhouette_repair_gantry_leg",
                 (x, front_y, 0.8), (x, front_y, top + 2.4), 0.22, "alloy")
        beam(name + "_silhouette_repair_gantry_header",
             (-body_w * 0.46, front_y, top + 2.4),
             (body_w * 0.46, front_y, top + 2.4), 0.28, accent)
        for x in (-body_w * 0.28, body_w * 0.28):
            box(name + "_silhouette_service_pad",
                (x, front_y - 0.8, 0.48), (body_w * 0.28, 2.1, 0.18), "dark", 0.035)
            beam(name + "_silhouette_lift_arm",
                 (x, front_y, 1.4), (x, front_y, top + 1.0), 0.14, "steel")

    elif name == "ForwardSupplyDepot":
        # A broad, raised loading canopy and exposed cargo stacks distinguish the depot at RTS scale.
        front_y = -body_d * 0.67
        for x in (-body_w * 0.44, body_w * 0.44):
            for y in (front_y - 1.2, front_y + 1.2):
                beam(name + "_silhouette_canopy_post",
                     (x, y, 0.75), (x, y, top + 1.7), 0.16, "alloy")
        box(name + "_silhouette_loading_canopy",
            (0, front_y, top + 1.85), (body_w * 1.02, 4.2, 0.42), "steel", 0.06)
        for x in (-body_w * 0.30, 0.0, body_w * 0.30):
            box(name + "_silhouette_supply_container",
                (x, front_y - 0.2, 1.45), (body_w * 0.19, 2.3, 2.5), "sand", 0.08)
            box(name + "_silhouette_container_band",
                (x, front_y - 1.38, 1.45), (body_w * 0.20, 0.09, 2.25), accent, 0.02)

    elif name == "HeavyTransportDepot":
        # Tall freight racks remain outside the roofline and read as storage infrastructure.
        for x in (-body_w * 0.62, body_w * 0.62):
            for y in (-body_d * 0.32, body_d * 0.32):
                beam(name + "_silhouette_freight_rack_post",
                     (x, y, 0.8), (x, y, top + 4.5), 0.20, "alloy")
            for z in (base_z + 2.2, base_z + 4.8, top + 2.2, top + 4.5):
                beam(name + "_silhouette_freight_rack_shelf",
                     (x, -body_d * 0.34, z), (x, body_d * 0.34, z), 0.18, accent)
            for z in (base_z + 3.2, top + 1.0):
                box(name + "_silhouette_freight_crate",
                    (x, 0.0, z), (2.4, 2.8, 1.8), "sand", 0.07)
        beam(name + "_silhouette_freight_hoist",
             (-body_w * 0.64, body_d * 0.32, top + 4.5),
             (body_w * 0.64, body_d * 0.32, top + 4.5), 0.25, "steel")

    elif name == "InfrastructureBureau":
        # A three-stage civic/industrial command tower breaks the low office-hall outline.
        tier_widths = (body_w * 0.66, body_w * 0.48, body_w * 0.30)
        tier_depths = (body_d * 0.58, body_d * 0.43, body_d * 0.29)
        tier_heights = (2.0, 2.3, 2.7)
        z_cursor = top + 0.9
        for index in range(3):
            tier_h = tier_heights[index]
            box(name + "_silhouette_bureau_tower_tier",
                (0.0, body_d * 0.38, z_cursor + tier_h * 0.5),
                (tier_widths[index], tier_depths[index], tier_h),
                "concrete" if index == 0 else "steel", 0.08)
            z_cursor += tier_h + 0.28
        for x in (-body_w * 0.39, body_w * 0.39):
            beam(name + "_silhouette_bureau_upright",
                 (x, body_d * 0.38, top + 0.5),
                 (x, body_d * 0.38, z_cursor + 0.8), 0.13, accent)

    elif name == "LogisticsPlanningOffice":
        # A long elevated route-control bridge gives the office a unique horizontal silhouette.
        deck_z = top + 3.0
        for x in (-body_w * 0.46, body_w * 0.46):
            for y in (-body_d * 0.15, body_d * 0.52):
                beam(name + "_silhouette_planning_bridge_pier",
                     (x, y, top + 0.25), (x, y, deck_z), 0.17, "alloy")
        box(name + "_silhouette_planning_bridge_deck",
            (0, body_d * 0.18, deck_z), (body_w * 1.22, body_d * 0.30, 0.58), "glass", 0.08)
        beam(name + "_silhouette_route_control_bar",
             (-body_w * 0.60, body_d * 0.18, deck_z + 0.85),
             (body_w * 0.60, body_d * 0.18, deck_z + 0.85), 0.22, accent)
        torus(name + "_silhouette_route_beacon",
              (0, body_d * 0.18, deck_z + 1.25), 1.55, 0.14, "cyan")

    elif name == "ReinforcedWarehouse":
        # Large external side buttresses and a framed loading portal make the storage block unmistakable.
        for x in (-body_w * 0.64, body_w * 0.64):
            box(name + "_silhouette_armour_buttress",
                (x, 0.0, center), (1.8, body_d * 1.22, height * 1.12), "dark", 0.08)
            for y in (-body_d * 0.42, body_d * 0.42):
                box(name + "_silhouette_buttress_cap",
                    (x, y, top + 0.38), (2.2, 1.2, 0.7), accent, 0.04)
        for x in (-body_w * 0.34, body_w * 0.34):
            beam(name + "_silhouette_armoured_gate_post",
                 (x, -body_d * 0.66, 0.8), (x, -body_d * 0.66, top + 1.0), 0.22, "alloy")
        beam(name + "_silhouette_armoured_gate_header",
             (-body_w * 0.36, -body_d * 0.66, top + 1.0),
             (body_w * 0.36, -body_d * 0.66, top + 1.0), 0.27, accent)

    elif name == "MobileWorkshopStation":
        # Three modular service containers and an overhead maintenance rail form a distinct modular yard.
        for index, (x, y, z, scale) in enumerate((
            (-body_w * 0.45, -body_d * 0.55, 2.0, 0.82),
            (body_w * 0.45, -body_d * 0.55, 2.7, 0.92),
            (0.0, body_d * 0.58, 3.2, 0.72),
        )):
            box(name + "_silhouette_mobile_service_module",
                (x, y, z), (body_w * 0.34 * scale, body_d * 0.36 * scale, 2.6 * scale),
                "steel" if index != 2 else "olive", 0.07)
            box(name + "_silhouette_module_marker",
                (x, y - body_d * 0.20, z), (body_w * 0.24 * scale, 0.10, 0.5), accent, 0.025)
        beam(name + "_silhouette_mobile_workshop_crane",
             (-body_w * 0.48, 0.0, top + 1.8),
             (body_w * 0.48, 0.0, top + 1.8), 0.18, "alloy")
        beam(name + "_silhouette_mobile_crane_drop",
             (0.0, 0.0, top + 1.8), (0.0, 0.0, top - 1.0), 0.11, accent)

    elif name == "TransitHub":
        # Three large docking portals sit along the front edge, rather than hiding inside the transit hall.
        front_y = -body_d * 0.68
        for x in (-body_w * 0.34, 0.0, body_w * 0.34):
            beam(name + "_silhouette_transit_portal_left",
                 (x - body_w * 0.12, front_y, 0.8),
                 (x - body_w * 0.12, front_y, top + 2.2), 0.20, "alloy")
            beam(name + "_silhouette_transit_portal_right",
                 (x + body_w * 0.12, front_y, 0.8),
                 (x + body_w * 0.12, front_y, top + 2.2), 0.20, "alloy")
            beam(name + "_silhouette_transit_portal_header",
                 (x - body_w * 0.12, front_y, top + 2.2),
                 (x + body_w * 0.12, front_y, top + 2.2), 0.24, accent)
            box(name + "_silhouette_transit_dock_pad",
                (x, front_y - 0.85, 0.42), (body_w * 0.25, 2.0, 0.16), "dark", 0.025)


def make_profiled_facility(name):
    """Build a distinct first-pass architectural silhouette for a canonical facility."""
    form, detail, footprint_x, footprint_y, height, primary, accent = FACILITY_PROFILES[name]
    decorate_base(name, footprint_x, footprint_y)
    body_w = footprint_x * 0.62
    body_d = footprint_y * 0.58
    base_z = 0.85
    center_z = base_z + height * 0.5

    if form == "command_campus":
        # Two unequal operations wings joined by an elevated control bridge.
        box(name + "_campus_west_operations_wing",
            (-3.75, 0.35, 3.00), (7.10, 7.60, 4.30), primary, 0.16)
        box(name + "_campus_east_service_wing",
            (3.85, 0.55, 2.45), (6.20, 6.90, 3.20), "concrete", 0.12)
        box(name + "_campus_east_service_roof",
            (3.85, 0.55, 4.12), (6.55, 7.20, 0.22), "dark", 0.035)
        box(name + "_campus_elevated_command_bridge",
            (-0.10, -0.05, 5.88), (10.70, 3.00, 1.05), "glass", 0.09)
        for x in (-4.90, 4.65):
            beam(name + "_campus_bridge_support",
                 (x, 0.15, 4.20), (x, 0.15, 5.65), 0.20, "alloy", 12)
        box(name + "_campus_observation_cabin",
            (-3.75, 0.35, 7.48), (4.35, 3.65, 2.25), "steel", 0.12)
        box(name + "_campus_observation_glazing",
            (-3.75, -1.52, 7.48), (3.75, 0.12, 1.38), "glass", 0.025)
        box(name + "_campus_observation_crown",
            (-3.75, 0.35, 8.68), (4.90, 4.05, 0.20), accent, 0.035)
        for x in (-5.65, -1.85):
            beam(name + "_campus_signal_mast",
                 (x, 0.35, 8.80), (x, 0.35, 11.25), 0.075, "alloy", 12)
            torus(name + "_campus_signal_ring",
                  (x, 0.35, 10.25), 0.34, 0.055, accent)
        for x in (2.10, 4.40):
            box(name + "_campus_east_access_panel",
                (x, -2.96, 2.55), (1.25, 0.10, 1.22), "dark", 0.025)
            box(name + "_campus_east_access_inset",
                (x, -3.025, 2.55), (0.90, 0.045, 0.82), "alloy", 0.012)
        box(name + "_campus_front_entry",
            (-3.75, -3.52, 2.45), (1.75, 0.14, 2.45), "dark", 0.035)
        box(name + "_campus_entry_canopy",
            (-3.75, -3.95, 3.75), (2.65, 0.95, 0.18), "alloy", 0.025)
        box(name + "_campus_access_ramp",
            (-3.75, -5.60, 0.57), (4.20, 2.10, 0.18), "alloy", 0.025)

    elif form == "portal":
        # Open deployment portal: the central passage remains visually clear.
        box(name + "_portal_rear_service_hall",
            (0.0, 2.55, 2.20), (9.80, 5.70, 2.70), primary, 0.14)
        box(name + "_portal_rear_roof",
            (0.0, 2.55, 3.62), (10.25, 6.05, 0.24), "dark", 0.04)
        for x in (-6.25, 6.25):
            box(name + "_portal_pylon_foot",
                (x, -1.15, 1.30), (2.30, 2.15, 1.00), "concrete", 0.08)
            box(name + "_portal_pylon",
                (x, -1.15, 5.00), (1.75, 1.85, 7.90), primary, 0.12)
            box(name + "_portal_pylon_cap",
                (x, -1.15, 9.10), (2.15, 2.15, 0.34), accent, 0.045)
            beam(name + "_portal_diagonal_support_a",
                 (x, -1.15, 2.25), (x * 0.82, -1.15, 8.75), 0.14, "alloy", 12)
            beam(name + "_portal_diagonal_support_b",
                 (x, 0.00, 2.25), (x * 0.82, 0.00, 8.75), 0.11, "dark", 10)
        box(name + "_portal_cross_header",
            (0.0, -1.15, 9.30), (14.70, 1.75, 1.15), "steel", 0.12)
        box(name + "_portal_overhead_control_capsule",
            (0.0, -1.15, 10.48), (6.35, 2.65, 1.45), "glass", 0.10)
        box(name + "_portal_control_crown",
            (0.0, -1.15, 11.33), (7.35, 3.05, 0.24), "dark", 0.035)
        beam(name + "_portal_signal_spire",
             (0.0, -1.15, 11.45), (0.0, -1.15, 12.35), 0.075, "alloy", 12)
        box(name + "_portal_side_service_pod_left",
            (-6.10, 2.20, 2.10), (2.40, 2.70, 2.45), "steel", 0.08)
        box(name + "_portal_side_service_pod_right",
            (6.10, 2.20, 2.10), (2.40, 2.70, 2.45), "concrete", 0.08)
        for x in (-6.10, 6.10):
            box(name + "_portal_side_access_panel",
                (x, 0.80, 2.10), (1.20, 0.10, 1.20), "dark", 0.025)
        box(name + "_portal_clearance_ramp",
            (0.0, -6.45, 0.55), (7.20, 2.00, 0.18), "alloy", 0.025)

    elif form == "bridge":
        # Elevated coordination bridge on four open pylons, not a conventional tower.
        for x in (-6.10, 6.10):
            for y in (-2.55, 2.55):
                box(name + "_bridge_pylon_foot",
                    (x, y, 1.15), (2.00, 2.00, 0.70), "concrete", 0.08)
                beam(name + "_bridge_pylon",
                     (x, y, 1.45), (x, y, 9.25), 0.23, "alloy", 12)
                beam(name + "_bridge_diagonal_stay",
                     (x, y, 7.60), (x * 0.72, y * 0.62, 8.85), 0.11, accent, 10)
        box(name + "_bridge_elevated_deck",
            (0.0, 0.25, 9.20), (14.70, 4.25, 0.95), "steel", 0.10)
        box(name + "_bridge_glazed_control_pod",
            (0.0, 0.25, 10.72), (5.10, 3.25, 2.05), "glass", 0.10)
        box(name + "_bridge_control_roof",
            (0.0, 0.25, 11.82), (5.85, 3.85, 0.24), "dark", 0.04)
        for x in (-5.10, 5.10):
            box(name + "_bridge_lower_service_module",
                (x, 0.25, 2.00), (3.10, 3.65, 2.25), "concrete", 0.10)
            box(name + "_bridge_module_roof",
                (x, 0.25, 3.20), (3.35, 3.90, 0.20), accent, 0.03)
        for x in (-4.60, -2.30, 0.0, 2.30, 4.60):
            box(name + "_bridge_deck_light",
                (x, -1.93, 9.83), (0.20, 0.12, 0.26), "light", 0.015)
        beam(name + "_bridge_roof_signal_mast",
             (0.0, 0.25, 11.92), (0.0, 0.25, 13.10), 0.075, "alloy", 12)
        box(name + "_bridge_access_stair_base",
            (-5.10, -2.55, 0.70), (2.40, 2.50, 0.20), "dark", 0.025)

    elif form == "round":
        cyl(name + "_main_shell", (0, 0.2, center_z), body_w * 0.31, height, primary, 32, bevel=0.10)
        cyl(name + "_roof_collar", (0, 0.2, base_z + height), body_w * 0.34, 0.34, "dark", 32)
        torus(name + "_roof_trim", (0, 0.2, base_z + height + 0.10), body_w * 0.32, 0.09, accent)
    elif form == "tower":
        box(name + "_lower_hall", (0, 0.35, base_z + height * 0.28), (body_w, body_d, height * 0.55), primary, 0.18)
        tower_w = body_w * 0.43
        tower_d = body_d * 0.46
        box(name + "_upper_tower", (0, 0.65, base_z + height * 0.73), (tower_w, tower_d, height * 0.40), "dark", 0.10)
        box(name + "_tower_crown", (0, 0.65, base_z + height * 0.94), (tower_w * 1.16, tower_d * 1.14, 0.28), accent, 0.045)
    elif form == "twin":
        wing_w = body_w * 0.40
        for side in (-1, 1):
            x = side * body_w * 0.27
            box(name + "_wing", (x, 0.25, center_z), (wing_w, body_d, height * 0.84), primary if side < 0 else "steel", 0.15)
            box(name + "_wing_roof", (x, 0.25, base_z + height * 0.94), (wing_w * 1.08, body_d * 1.07, 0.24), "dark", 0.04)
        box(name + "_link_bridge", (0, -0.15, base_z + height * 0.55), (body_w * 0.34, body_d * 0.58, height * 0.50), "glass", 0.06)
    elif form == "yard":
        for side in (-1, 1):
            x = side * body_w * 0.24
            box(name + "_service_bay", (x, 0.55, base_z + height * 0.42), (body_w * 0.42, body_d * 0.82, height * 0.82), primary, 0.14)
            box(name + "_bay_roof", (x, 0.55, base_z + height * 0.86), (body_w * 0.45, body_d * 0.88, 0.24), "dark", 0.045)
        box(name + "_central_control", (0, -0.45, base_z + height * 0.36), (body_w * 0.26, body_d * 0.52, height * 0.68), "steel", 0.10)
    elif form == "cross":
        box(name + "_long_hall", (0, 0.3, center_z), (body_w, body_d * 0.52, height * 0.78), primary, 0.14)
        box(name + "_cross_hall", (0, 0.3, base_z + height * 0.48), (body_w * 0.48, body_d, height * 0.65), "steel", 0.13)
        box(name + "_cross_roof", (0, 0.3, base_z + height * 0.86), (body_w * 0.52, body_d * 1.04, 0.24), "dark", 0.04)
    elif form == "terminal":
        box(name + "_terminal_hall", (0, 0.55, center_z), (body_w, body_d * 0.72, height * 0.80), primary, 0.16)
        box(name + "_terminal_roof", (0, 0.55, base_z + height * 0.91), (body_w * 1.05, body_d * 0.78, 0.28), "dark", 0.05)
        for x in (-body_w * 0.34, 0, body_w * 0.34):
            box(name + "_loading_port", (x, -body_d * 0.30, base_z + height * 0.34), (body_w * 0.18, 0.16, height * 0.48), "dark", 0.035)
    elif form == "radial":
        cyl(name + "_central_core", (0, 0.2, center_z), body_w * 0.25, height * 0.76, primary, 28, bevel=0.08)
        for angle in range(0, 360, 90):
            a = math.radians(angle)
            x, y = math.cos(a) * body_w * 0.28, 0.2 + math.sin(a) * body_d * 0.28
            box(name + "_radial_wing", (x, y, base_z + height * 0.29), (body_w * 0.42, body_d * 0.24, height * 0.48), "steel", 0.10, rotation=angle)
        torus(name + "_outer_signal_ring", (0, 0.2, base_z + height * 0.80), body_w * 0.33, 0.12, accent)
    else:
        box(name + "_main_hall", (0, 0.35, center_z), (body_w, body_d, height * 0.82), primary, 0.16)
        box(name + "_main_roof", (0, 0.35, base_z + height * 0.94), (body_w * 1.06, body_d * 1.06, 0.28), "dark", 0.05)

    # Common frontage details remain for conventional hall/tower families.
    if form not in ("command_campus", "portal", "bridge"):
        box(name + "_front_entry", (0, -footprint_y * 0.285, base_z + 1.12), (max(1.7, body_w * 0.20), 0.16, 2.25), "dark", 0.035)
        box(name + "_entry_header", (0, -footprint_y * 0.298, base_z + 2.30), (max(2.0, body_w * 0.25), 0.13, 0.18), accent, 0.018)
        for x in (-body_w * 0.34, body_w * 0.34):
            box(name + "_front_window", (x, -body_d * 0.52, base_z + min(height * 0.62, 3.75)), (body_w * 0.17, 0.08, 0.62), "glass", 0.022)
            for z in (1.45, 2.25, 3.05):
                fastener(name + "_front_fastener", (x, -body_d * 0.54, base_z + z), 0.045, "alloy", "y")
        for x in (-body_w * 0.36, 0, body_w * 0.36):
            box(name + "_roof_vent", (x, body_d * 0.24, base_z + height + 0.24), (0.65, 1.2, 0.24), "steel", 0.035)
        box(name + "_access_ramp", (0, -footprint_y * 0.39, 0.60), (max(2.6, body_w * 0.30), 1.55, 0.18), "alloy", 0.025)

    if detail == "control":
        box(name + "_command_screen", (0, -body_d * 0.535, base_z + height * 0.62), (body_w * 0.35, 0.10, 0.95), accent, 0.025)
        for x in (-body_w * 0.42, body_w * 0.42):
            beam(name + "_mast", (x, body_d * 0.34, base_z + height), (x, body_d * 0.34, base_z + height + 3.0), 0.055, "alloy")
            torus(name + "_mast_ring", (x, body_d * 0.34, base_z + height + 2.2), 0.24, 0.04, accent)
    elif detail == "tanks":
        for index, (x, y) in enumerate(((-body_w * 0.34, body_d * 0.32), (body_w * 0.34, body_d * 0.32), (-body_w * 0.34, -body_d * 0.12), (body_w * 0.34, -body_d * 0.12))):
            cyl(name + "_process_tank", (x, y, base_z + 2.0), 1.20 + 0.12 * (index % 2), 4.0, "alloy" if index % 2 else "steel", 20)
            torus(name + "_tank_band", (x, y, base_z + 3.6), 1.20 + 0.12 * (index % 2), 0.07, accent)
            beam(name + "_tank_pipe", (x, y - 0.9, base_z + 1.6), (0, -body_d * 0.28, base_z + 1.6), 0.11, "hazard")
    elif detail == "silos":
        for index, x in enumerate((-body_w * 0.28, 0, body_w * 0.28)):
            depth_y = body_d * (0.16 if index == 1 else 0.30)
            radius = 1.65 if index == 1 else 1.35
            cyl(name + "_storage_silo", (x, depth_y, base_z + 3.2), radius, 6.3, "steel", 24)
            cone(name + "_silo_roof", (x, depth_y, base_z + 6.65), radius, 0.15, 0.80, accent, 20)
            torus(name + "_silo_rim", (x, depth_y, base_z + 5.2), radius * 0.98, 0.055, "alloy")
    elif detail == "radar":
        beam(name + "_sensor_mast", (0, 0.15, base_z + height), (0, 0.15, base_z + height + 3.5), 0.10, "alloy")
        cyl(name + "_radar_mount", (0, 0.15, base_z + height + 2.2), 0.48, 0.34, "dark", 20)
        torus(name + "_radar_dish_rim", (0, 0.15, base_z + height + 3.15), 1.25, 0.09, accent, rotation=(math.pi / 2.0, 0, 0))
        cyl(name + "_radar_dish", (0, -0.30, base_z + height + 3.15), 1.05, 0.18, "glass", 24, rotation=(math.pi / 2.0, 0, 0))
    elif detail == "repair":
        for x in (-body_w * 0.28, body_w * 0.28):
            box(name + "_service_lift", (x, -body_d * 0.18, 1.35), (0.30, 0.38, 2.7), "alloy", 0.035)
            beam(name + "_service_arm", (x, -body_d * 0.18, 2.4), (x * 0.65, -body_d * 0.18, 3.6), 0.11, accent)
            box(name + "_repair_pad", (x, -body_d * 0.18, 0.93), (3.2, 4.0, 0.18), "dark", 0.035)
    elif detail == "outpost":
        for x in (-footprint_x * 0.39, footprint_x * 0.39):
            for y in (-footprint_y * 0.34, footprint_y * 0.34):
                box(name + "_corner_post", (x, y, 2.1), (0.82, 0.82, 3.8), "dark", 0.07)
                cyl(name + "_corner_beacon", (x, y, 4.25), 0.25, 0.32, accent, 12)
        for y in (-footprint_y * 0.34, footprint_y * 0.34):
            box(name + "_perimeter_wall", (0, y, 1.35), (footprint_x * 0.66, 0.34, 1.25), "concrete", 0.06)
    elif detail == "gantry":
        rail_y = body_d * 0.38
        for x in (-body_w * 0.42, body_w * 0.42):
            beam(name + "_gantry_leg", (x, rail_y, 1.0), (x, rail_y, base_z + height + 2.4), 0.16, "alloy")
        beam(name + "_gantry_beam", (-body_w * 0.42, rail_y, base_z + height + 2.4), (body_w * 0.42, rail_y, base_z + height + 2.4), 0.18, accent)
        for x in (-body_w * 0.24, 0, body_w * 0.24):
            box(name + "_cargo_module", (x, -body_d * 0.45, 1.5), (2.1, 1.55, 1.3), "hazard", 0.05)
    elif detail == "furnace":
        for x in (-body_w * 0.30, 0, body_w * 0.30):
            cyl(name + "_smelter", (x, body_d * 0.30, base_z + 2.8), 1.0, 5.2, "dark", 20)
            cyl(name + "_furnace_glow", (x, body_d * 0.30, base_z + 2.7), 0.78, 0.18, accent, 20)
            cyl(name + "_exhaust_stack", (x, body_d * 0.30, base_z + height + 1.4), 0.36, 3.0, "steel", 16)
    elif detail in ("power", "grid"):
        for x in (-body_w * 0.38, 0, body_w * 0.38):
            box(name + "_transformer", (x, body_d * 0.22, 1.85), (2.4, 2.8, 2.1), "steel", 0.09)
            for y in (body_d * 0.12, body_d * 0.30):
                cyl(name + "_insulator", (x, y, 3.25), 0.22, 0.9, "white", 12)
        for x in (-body_w * 0.45, body_w * 0.45):
            beam(name + "_power_mast", (x, body_d * 0.45, 1.0), (x, body_d * 0.45, base_z + height + 2.2), 0.08, "alloy")
        beam(name + "_overhead_bus", (-body_w * 0.45, body_d * 0.45, base_z + height + 1.6), (body_w * 0.45, body_d * 0.45, base_z + height + 1.6), 0.09, accent)
    elif detail == "reinforced":
        for x in (-body_w * 0.46, body_w * 0.46):
            for y in (-body_d * 0.30, 0, body_d * 0.30):
                box(name + "_armour_buttress", (x, y, center_z), (0.45, 1.2, height * 0.92), "dark", 0.055)
                fastener(name + "_armour_bolt", (x * 1.02, y, center_z), 0.09, accent, "x")
    elif detail == "office":
        box(name + "_information_display", (0, -body_d * 0.54, base_z + height * 0.64), (body_w * 0.48, 0.10, 1.35), accent, 0.025)
        for x in (-body_w * 0.30, body_w * 0.30):
            box(name + "_office_wing", (x, body_d * 0.38, base_z + height * 0.30), (body_w * 0.22, body_d * 0.28, height * 0.54), "concrete", 0.08)
    elif detail == "server":
        for x in (-body_w * 0.32, 0, body_w * 0.32):
            box(name + "_cooling_tower", (x, body_d * 0.32, base_z + 2.2), (2.2, 2.6, 3.6), "dark", 0.07)
            cyl(name + "_cooling_fan", (x, body_d * 0.32, base_z + 4.1), 0.72, 0.14, accent, 20)
        for x in (-body_w * 0.32, 0, body_w * 0.32):
            for y in (-body_d * 0.28, -body_d * 0.08):
                box(name + "_server_rack", (x, y, base_z + 1.55), (1.25, 0.75, 2.9), "blue", 0.035)
    elif detail == "supply":
        for x in (-body_w * 0.32, 0, body_w * 0.32):
            for y in (-body_d * 0.30, body_d * 0.02, body_d * 0.32):
                box(name + "_cargo_stack", (x, y, 1.35), (2.0, 1.65, 1.45), "sand", 0.05)
                box(name + "_cargo_band", (x, y - 0.84, 1.35), (1.75, 0.06, 1.22), accent, 0.012)
    elif detail == "antenna":
        for x in (-body_w * 0.32, body_w * 0.32):
            beam(name + "_communications_mast", (x, body_d * 0.28, base_z + height * 0.5), (x, body_d * 0.28, base_z + height + 4.2), 0.065, "alloy")
            for z in (base_z + height + 1.3, base_z + height + 2.7, base_z + height + 3.7):
                torus(name + "_signal_ring", (x, body_d * 0.28, z), 0.42, 0.05, accent)
    elif detail == "lab":
        for x in (-body_w * 0.25, body_w * 0.25):
            box(name + "_research_pod", (x, body_d * 0.33, base_z + 2.0), (3.0, 3.0, 3.8), "glass", 0.10)
            cyl(name + "_pod_collar", (x, body_d * 0.33, base_z + 4.0), 1.4, 0.28, accent, 24)
        cyl(name + "_lab_dome_base", (0, -body_d * 0.05, base_z + height + 0.6), 1.7, 0.32, "dark", 24)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1.35, location=(0, -body_d * 0.05, base_z + height + 1.35))
        finish_obj(bpy.context.object, "glass", 0.0, True).name = name + "_lab_dome"
    elif detail == "ring":
        cyl(name + "_resonance_core", (0, 0.2, center_z), body_w * 0.18, height * 0.72, "glass", 24)
        for z, radius in ((base_z + height * 0.58, body_w * 0.24), (base_z + height * 0.82, body_w * 0.31)):
            torus(name + "_resonance_ring", (0, 0.2, z), radius, 0.12, accent)
    elif detail == "archive":
        for x in (-body_w * 0.28, 0, body_w * 0.28):
            box(name + "_archive_stack", (x, body_d * 0.30, base_z + height * 0.30), (2.0, 1.7, height * 0.55), "dark", 0.05)
            for z in range(1, int(height * 0.55), 2):
                box(name + "_archive_index_light", (x, -body_d * 0.57, base_z + z + 0.6), (1.1, 0.06, 0.12), accent, 0.01)

    apply_facility_visual_signature(
        name, body_w, body_d, footprint_x, footprint_y, base_z, height, primary, accent
    )
    apply_facility_silhouette_boost(
        name, body_w, body_d, footprint_x, footprint_y, base_z, height, primary, accent
    )

BUILDING_GENERATORS = [
    ("CommandHub", make_command_hub, "Large central HQ with cyan signal rings and twin antennas."),
    ("Workshop", make_workshop, "Industrial manufacturing hall with reinforced roll-up bay."),
    ("Generator", make_generator, "Twin turbine power station with insulated pipes."),
    ("Extractor", make_extractor, "Refinery and finite-deposit processing structure."),
    ("RelayBeacon", make_relay, "Tall communications landmark with radial signal sensors."),
    ("Bastion", make_bastion, "Perimeter defensive strongpoint with sensor mast."),
    ("ResearchLab", make_research, "Split-wing research facility with glass signal dome."),
    ("Hangar", make_hangar, "Q4 arched service hall with connected roof ribs, segmented roof skin, deep loading portal, rear service gallery and side catwalk."),
    ("Warehouse", make_warehouse, "Q4 logistics depot with distinct loading portals, covered dock, staggered cargo containers, elevated service racks and roof ventilation."),
    ("TradeExchange", make_trade, "Market exchange with illuminated pricing display and cargo conveyor."),
    ("StrategicSystemsComplex", make_strategic_systems_complex, "Strategic command and charge-management campus with a central signal core and four service pylons."),
    ("OperationsCenter", lambda n="OperationsCenter": make_profiled_facility(n), "Central command and operation coordination building with elevated control screens and antenna masts.."),
    ("Refinery", lambda n="Refinery": make_profiled_facility(n), "Industrial refinery with four processing tanks and linked transfer pipes.."),
    ("ResourceSilo", lambda n="ResourceSilo": make_profiled_facility(n), "Three tall storage silos with reinforced collars and conical caps.."),
    ("AirfieldControlTower", lambda n="AirfieldControlTower": make_profiled_facility(n), "Elevated airfield control tower with glazed cabin and radar dish.."),
    ("RepairDepot", lambda n="RepairDepot": make_profiled_facility(n), "Service depot with repair lifts, raised work pads and tool bays.."),
    ("ForwardOutpost", lambda n="ForwardOutpost": make_profiled_facility(n), "Compact forward outpost with perimeter posts, protected service modules and a clear entry.."),
    ("HeavyFabricator", lambda n="HeavyFabricator": make_profiled_facility(n), "Heavy fabrication hall with an overhead gantry and cargo modules.."),
    ("PrecisionAssemblyHall", lambda n="PrecisionAssemblyHall": make_profiled_facility(n), "Twin clean assembly wings joined by a glazed precision-control bridge.."),
    ("MaterialsFoundry", lambda n="MaterialsFoundry": make_profiled_facility(n), "Foundry with three processing furnaces, heat collars and exhaust stacks.."),
    ("PowerSubstation", lambda n="PowerSubstation": make_profiled_facility(n), "Electrical substation with transformer modules and overhead bus structures.."),
    ("GridControlPlant", lambda n="GridControlPlant": make_profiled_facility(n), "Cross-shaped grid-control facility with transformer rows and power masts.."),
    ("ReinforcedWarehouse", lambda n="ReinforcedWarehouse": make_profiled_facility(n), "Armoured storage hall with reinforced outer buttresses and visible fasteners.."),
    ("AutomatedServiceWorks", lambda n="AutomatedServiceWorks": make_profiled_facility(n), "Automated vehicle-service yard with multiple lifting stations and repair modules.."),
    ("InfrastructureBureau", lambda n="InfrastructureBureau": make_profiled_facility(n), "Multi-wing infrastructure bureau with a large status display.."),
    ("HeavyTransportDepot", lambda n="HeavyTransportDepot": make_profiled_facility(n), "Large freight depot with a gantry frame and heavy cargo staging.."),
    ("IndustrialResearchAnnex", make_industrial_research_annex, "Q4 multi-terrace research annex with a glass atrium, connected service bridges and a test-vessel gallery."),
    ("DispatchCenter", lambda n="DispatchCenter": make_profiled_facility(n), "Dispatch tower with broad command display and twin signal masts.."),
    ("ForwardSupplyDepot", lambda n="ForwardSupplyDepot": make_profiled_facility(n), "Forward supply yard with cargo stacks, loading bays and clear staging lanes.."),
    ("TransitHub", lambda n="TransitHub": make_profiled_facility(n), "Long transit terminal with multiple loading ports and a high gantry.."),
    ("MobileWorkshopStation", lambda n="MobileWorkshopStation": make_profiled_facility(n), "Compact field workshop with visible repair lifts and equipment bays.."),
    ("CargoTerminal", lambda n="CargoTerminal": make_profiled_facility(n), "Large cargo terminal with loading ports, cargo modules and transfer gantry.."),
    ("RouteCoordinationCenter", lambda n="RouteCoordinationCenter": make_profiled_facility(n), "Elevated coordination tower with communications screens and a tall mast.."),
    ("FieldEngineeringBase", lambda n="FieldEngineeringBase": make_profiled_facility(n), "Field engineering outpost with protected modules and perimeter posts.."),
    ("SupplyRelayStation", lambda n="SupplyRelayStation": make_profiled_facility(n), "Relay station with twin communication masts and stacked signal rings.."),
    ("ExpansionCommandPost", lambda n="ExpansionCommandPost": make_profiled_facility(n), "Modular expansion post with perimeter protection and a raised command module.."),
    ("LogisticsPlanningOffice", lambda n="LogisticsPlanningOffice": make_profiled_facility(n), "Planning office with a prominent operations display and service wings.."),
    ("AdvancedResearchCenter", make_advanced_research_center, "Q4 asymmetric research campus with a supported observatory globe, unequal laboratory wings and elevated bridges."),
    ("DataCenter", lambda n="DataCenter": make_profiled_facility(n), "Data centre with server racks and three prominent cooling towers.."),
    ("SensorArray", lambda n="SensorArray": make_profiled_facility(n), "Radial sensor facility with a central core and an elevated signal ring.."),
    ("CommunicationsAmplifier", lambda n="CommunicationsAmplifier": make_profiled_facility(n), "Communications facility with twin antenna masts and stacked signal rings.."),
    ("SimulationCenter", lambda n="SimulationCenter": make_profiled_facility(n), "Circular simulation facility with a central resonance core and concentric signal rings.."),
    ("MaterialsLab", lambda n="MaterialsLab": make_profiled_facility(n), "Materials laboratory with glass testing pods and a central roof dome.."),
    ("SignalAnalysisLab", lambda n="SignalAnalysisLab": make_profiled_facility(n), "Signal analysis building with a large illuminated display and a radar dish.."),
    ("RemoteSurveyStation", lambda n="RemoteSurveyStation": make_profiled_facility(n), "Elevated remote survey tower with a roof radar and sensor mast.."),
    ("ExperimentalSystemsLab", lambda n="ExperimentalSystemsLab": make_profiled_facility(n), "Round experimental facility with a glass core and concentric energy rings.."),
    ("CommandArchive", lambda n="CommandArchive": make_profiled_facility(n), "Archive tower with stacked record modules and illuminated indexing bands.."),
]

def make_tracks(name, x):
    # Continuous rubber belt, eight visible links and six road wheels:
    # preserve the tracked silhouette without overbuilding hidden micro-geometry.
    box(name + "_track_belt", (x, 0.0, 0.66), (0.54, 5.35, 0.82), "rubber", 0.13)
    for y in (-2.20, -1.57, -0.94, -0.31, 0.31, 0.94, 1.57, 2.20):
        box(name + "_track_link", (x, y, 0.66), (0.34, 0.42, 0.74), "rubber", 0.055)
        box(name + "_track_grouser", (x, y, 1.045), (0.22, 0.10, 0.045), "alloy", 0.012)
    for y in (-2.25, -1.35, -0.45, 0.45, 1.35, 2.25):
        cyl(name + "_roadwheel", (x, y, 0.66), 0.37, 0.25, "dark", 16, rotation=(0, math.pi / 2.0, 0), bevel=0.025)
        torus(name + "_roadwheel_rim", (x * 1.04, y, 0.66), 0.285, 0.045, "alloy", rotation=(0, math.pi / 2.0, 0))
        cyl(name + "_roadwheel_hub", (x * 1.06, y, 0.66), 0.13, 0.08, "steel", 12, rotation=(0, math.pi / 2.0, 0), bevel=0.018)
        fastener(name + "_roadwheel_lock", (x * 1.08, y, 0.66), 0.045, "light", "x")
    for y in (-2.4, 2.4):
        cyl(name + "_drive_sprocket", (x, y, 0.66), 0.43, 0.30, "steel", 16, rotation=(0, math.pi / 2.0, 0), bevel=0.02)

def make_vehicle_primary_hull(name, width, length, height, body_mat):
    """Build a tapered, sloped main armour shell within the vehicle's existing envelope."""
    z_bottom = 1.85 - height * 0.5
    z_top = 1.85 + height * 0.5
    base_x = width * 0.44
    top_x = width * 0.37
    base_front = -length * 0.41
    base_rear = length * 0.41
    top_front = -length * 0.30
    top_rear = length * 0.34
    verts = [
        (-base_x, base_front, z_bottom), (base_x, base_front, z_bottom),
        (base_x, base_rear, z_bottom), (-base_x, base_rear, z_bottom),
        (-top_x, top_front, z_top), (top_x, top_front, z_top),
        (top_x, top_rear, z_top), (-top_x, top_rear, z_top),
    ]
    faces = [
        (3, 2, 1, 0), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    mesh = bpy.data.meshes.new(name + "_armour_hull_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name + "_armour_hull", mesh)
    bpy.context.scene.collection.objects.link(obj)
    # Use the production generator's shared material map and finish helper.
    # The Blender Modeler skill's local aliases (M / mk.finish) are not globals here.
    finish_obj(obj, body_mat, bevel=0.14)
    return obj


def make_vehicle(name, body_mat="olive", width=3.0, length=5.8, height=1.5, sensor="cyan", turret=True):
    box(name + "_lower_hull", (0, 0, 1.15), (width, length, 1.15), "dark", 0.18)
    make_vehicle_primary_hull(name, width, length, height, body_mat)
    box(name + "_upper_deck", (0, 0.2, 2.55), (width*0.72, length*0.52, 0.25), "alloy", 0.06)

    # Layered glacis, side skirts, access plates and engine cooling detail.
    glacis = box(name + "_front_glacis", (0, -length*0.39, 2.25), (width*0.78, 0.24, 0.72), body_mat, 0.09)
    glacis.rotation_euler[0] = math.radians(-18.0)
    for side in (-1.0, 1.0):
        x = side * width * 0.50
        box(name + "_armour_skirt", (x, 0.0, 1.72), (0.24, length*0.62, 0.80), body_mat, 0.075)
        box(name + "_skirt_upper_trim", (x*1.025, 0.0, 2.13), (0.12, length*0.60, 0.08), "alloy", 0.02)
        for y in (-2.15, -1.25, -0.35, 0.55, 1.45, 2.25):
            fastener(name + "_skirt_fastener", (x*1.08, y, 1.73), 0.05, "alloy", "x")
    for x in (-width*0.26, width*0.26):
        box(name + "_front_headlamp", (x, -length*0.50, 1.92), (0.42, 0.12, 0.22), sensor, 0.035)
        box(name + "_front_guard", (x, -length*0.50 - 0.05, 2.10), (0.52, 0.08, 0.08), "dark", 0.018)
        box(name + "_rear_lamp", (x, length*0.50, 1.65), (0.28, 0.10, 0.18), "hazard", 0.025)
    for x in (-0.65, 0.0, 0.65):
        box(name + "_engine_vent", (x, length*0.25, 2.74), (0.34, 0.72, 0.08), "dark", 0.018)
        for y in (length*0.25 - 0.22, length*0.25 - 0.07, length*0.25 + 0.08, length*0.25 + 0.23):
            box(name + "_engine_vent_fin", (x, y, 2.80), (0.30, 0.045, 0.035), "alloy", 0.008)
    box(name + "_commander_hatch", (0.0, -0.15, 2.90), (0.82, 0.92, 0.14), "dark", 0.045)
    for x in (-0.32, 0.32):
        fastener(name + "_hatch_latch", (x, -0.15, 2.99), 0.05, "alloy", "z")

    make_tracks(name, -width*0.57)
    make_tracks(name, width*0.57)

    if turret:
        cyl(name + "_turret_ring", (0, -0.25, 2.75), 0.95, 0.26, "dark", 24)
        torus(name + "_turret_race", (0, -0.25, 2.90), 0.82, 0.07, "alloy")
        box(name + "_sensor_turret", (0, -0.25, 3.15), (1.7, 2.0, 0.75), body_mat, 0.16)
        for side in (-1.0, 1.0):
            box(name + "_turret_cheek", (side*0.88, -0.18, 3.13), (0.16, 1.35, 0.56), "steel", 0.055)
            fastener(name + "_turret_bolt", (side*0.98, -0.25, 3.18), 0.05, "alloy", "x")
        cyl(name + "_sensor_head", (0, -0.25, 3.65), 0.34, 0.5, sensor, 20)
        torus(name + "_sensor_lens_ring", (0, -0.25, 3.92), 0.24, 0.045, "alloy")
        beam(name + "_sensor_mast", (0.0, 0.62, 3.42), (0.0, 0.62, 4.15), 0.045, "alloy")
        for x in (-0.55, 0.55):
            cyl(name + "_sensor_marker", (x, -0.25, 3.56), 0.10, 0.13, "light", 12)
    else:
        # Non-turret roles use a broad equipment cabin instead of the shared gun-like cupola.
        box(name + "_mission_module", (0, 0.35, 3.0), (width*0.62, length*0.46, 0.98), "alloy", 0.14)
        for x in (-width*0.26, width*0.26):
            beam(name + "_sensor", (x, 0.35, 3.42), (x, 0.35, 4.22), 0.06, sensor)
            fastener(name + "_module_lock", (x, 0.35, 3.57), 0.05, "dark", "z")

    box(name + "_rear_service_panel", (0, length*0.48, 2.05), (1.35, 0.14, 0.48), "dark", 0.03)
    for x in (-0.46, 0.0, 0.46):
        fastener(name + "_rear_panel_fastener", (x, length*0.49, 2.05), 0.045, "alloy", "y")

def make_surveyor():
    # Logistics hauler: cargo bed, visible load racks and utility cab.
    box("Surveyor_chassis", (0, 0, 1.0), (2.8, 6.5, 0.65), "dark", 0.12)
    box("Surveyor_cargo_bed", (0, 0.95, 1.75), (2.75, 3.7, 1.05), "olive", 0.12)
    box("Surveyor_cargo_load", (0, 1.0, 2.45), (2.25, 2.6, 0.55), "sand", 0.08)
    box("Surveyor_front_cab", (0, -2.35, 2.0), (2.55, 1.75, 1.9), "steel", 0.16)
    box("Surveyor_windscreen", (0, -3.25, 2.35), (1.7, 0.08, 0.8), "cyan", 0.025)
    box("Surveyor_roof", (0, -2.35, 3.0), (2.7, 1.8, 0.18), "alloy", 0.04)
    for x in (-1.35, 1.35):
        for y in (-2.15, -0.75, 1.25, 2.25):
            cyl("Surveyor_roadwheel", (x, y, 0.85), 0.55, 0.25, "rubber", 16, rotation=(0, math.pi/2, 0))
            cyl("Surveyor_hub", (x*1.02, y, 0.85), 0.22, 0.28, "alloy", 12, rotation=(0, math.pi/2, 0))
    beam("Surveyor_crane_post", (1.0, 1.85, 2.7), (1.0, 1.85, 4.1), 0.12, "hazard")
    beam("Surveyor_crane_arm", (1.0, 1.85, 4.1), (1.0, 0.2, 4.1), 0.10, "alloy")
    beam("Surveyor_crane_hook", (1.0, 0.2, 4.1), (1.0, 0.2, 3.5), 0.055, "hazard")
    for x in (-0.8, 0.8):
        box("Surveyor_cargo_marker", (x, 2.8, 2.0), (0.18, 0.18, 0.8), "hazard", 0.025)

def make_engineer():
    # Service carrier: maintenance cabin, tool racks and compact lifting boom.
    box("Engineer_chassis", (0, 0, 0.95), (3.0, 6.3, 0.65), "dark", 0.12)
    box("Engineer_service_body", (0, 0.65, 1.9), (2.9, 3.0, 1.8), "olive", 0.14)
    box("Engineer_cab", (0, -2.0, 2.0), (2.7, 1.8, 1.9), "steel", 0.16)
    box("Engineer_windscreen", (0, -2.95, 2.35), (1.8, 0.08, 0.72), "cyan", 0.02)
    box("Engineer_roof", (0, -2.0, 3.0), (2.8, 1.9, 0.2), "alloy", 0.04)
    for x in (-1.5, 1.5):
        for y in (-2.0, -0.4, 1.4, 2.25):
            cyl("Engineer_roadwheel", (x, y, 0.85), 0.52, 0.24, "rubber", 16, rotation=(0, math.pi/2, 0))
            cyl("Engineer_hub", (x*1.02, y, 0.85), 0.2, 0.27, "alloy", 12, rotation=(0, math.pi/2, 0))
    for x in (-0.95, 0.95):
        box("Engineer_tool_rack", (x, 0.6, 3.0), (0.28, 1.9, 0.45), "hazard", 0.035)
    beam("Engineer_lift_base", (-0.8, 1.45, 2.8), (-0.8, 1.45, 4.0), 0.14, "alloy")
    beam("Engineer_lift_arm", (-0.8, 1.45, 4.0), (-0.8, 0.1, 4.5), 0.11, "hazard")
    beam("Engineer_lift_cable", (-0.8, 0.1, 4.5), (-0.8, 0.1, 3.8), 0.04, "dark")
    for x in (-0.8, 0.8):
        cyl("Engineer_roof_beacon", (x, -2.0, 3.25), 0.15, 0.2, "light", 12)

def make_sentinel():
    make_vehicle("Sentinel", "olive", 3.1, 6.3, 1.45, "cyan", True)
    box("Sentinel_rear_engine_cover", (0, 1.6, 2.35), (1.8, 1.3, 0.45), "steel", 0.1)
    box("Sentinel_sensor_shroud", (0.0, -0.25, 3.88), (0.95, 0.78, 0.26), "dark", 0.08)
    for side in (-1.0, 1.0):
        box("Sentinel_side_identity_panel", (side*1.52, 0.25, 2.1), (0.10, 1.45, 0.52), "cyan", 0.035)
        for y in (-0.30, 0.25, 0.80):
            fastener("Sentinel_identity_pin", (side*1.60, y, 2.1), 0.045, "light", "x")
    for x in (-0.62, 0.62):
        box("Sentinel_optic_guard", (x, -0.55, 3.76), (0.12, 0.72, 0.22), "alloy", 0.025)

def make_bulwark():
    make_vehicle("Bulwark", "sand", 3.8, 6.6, 1.8, "hazard", False)

    # A broad angled assault plough gives Bulwark a heavy front silhouette
    # rather than making it read as a larger copy of the Sentinel hull.
    blade = box("Bulwark_armoured_plough", (0.0, -3.02, 1.56),
                (3.72, 0.34, 0.92), "dark", 0.10)
    blade.rotation_euler[0] = math.radians(-11.0)
    box("Bulwark_plough_face", (0.0, -3.215, 1.58),
        (3.35, 0.08, 0.58), "concrete", 0.055)
    box("Bulwark_plough_upper_ridge", (0.0, -3.22, 2.08),
        (3.62, 0.15, 0.13), "alloy", 0.025)
    for x in (-1.28, -0.43, 0.43, 1.28):
        box("Bulwark_plough_reinforcement", (x, -3.27, 1.60),
            (0.075, 0.055, 0.56), "hazard", 0.012)
    for side in (-1.0, 1.0):
        beam("Bulwark_plough_hydraulic_ram",
             (side * 1.20, -2.32, 1.38), (side * 1.58, -3.04, 1.88),
             0.12, "alloy", 12)
        cyl("Bulwark_plough_hinge", (side * 1.58, -3.02, 1.88),
            0.18, 0.30, "steel", 16, rotation=(0, math.pi / 2.0, 0))
        for index, y in enumerate((-1.20, 0.10, 1.40)):
            z = (1.88, 2.02, 1.88)[index]
            box("Bulwark_segmented_reactive_sponson",
                (side * 1.72, y, z), (0.42, 1.05, 1.10),
                "concrete", 0.085)
            box("Bulwark_sponson_edge",
                (side * 1.94, y, z), (0.055, 0.82, 0.78),
                "sand", 0.025)

def make_aegis():
    make_vehicle("Aegis", "blue", 3.0, 5.8, 1.5, "cyan", False)

    # Twin elevated dish arrays make the electronic-support role readable
    # from the top and three-quarter views, not only from close-up details.
    box("Aegis_sensor_bridge", (0.0, 0.82, 3.02),
        (2.35, 1.95, 0.38), "dark", 0.075)
    box("Aegis_rear_processor", (0.0, 1.86, 2.92),
        (1.75, 0.90, 0.62), "steel", 0.09)
    for side in (-1.0, 1.0):
        x = side * 0.86
        beam("Aegis_dish_pylon", (x, 0.78, 3.12), (x, 0.78, 3.70),
             0.095, "alloy", 12)
        box("Aegis_dish_backplate", (x, 0.92, 4.02),
            (1.05, 0.18, 1.05), "steel", 0.07)
        cyl("Aegis_radar_dish_face", (x, 0.78, 4.02),
            0.56, 0.14, "glass", 28, rotation=(math.pi / 2.0, 0.0, 0.0))
        torus("Aegis_radar_dish_rim", (x, 0.68, 4.02),
              0.60, 0.075, "cyan", rotation=(math.pi / 2.0, 0.0, 0.0))
        beam("Aegis_dish_feed_arm", (x, 0.68, 4.02), (x, 0.34, 4.02),
             0.055, "alloy", 10)
        cyl("Aegis_dish_feed", (x, 0.28, 4.02), 0.12, 0.18,
            "light", 16, rotation=(math.pi / 2.0, 0.0, 0.0))
    beam("Aegis_transverse_sensor_link", (-1.18, 0.78, 3.66),
         (1.18, 0.78, 3.66), 0.11, "alloy", 12)

def make_vanguard():
    # Elevated command gallery, broad glazing and side communications pods
    # make this a mobile command carrier rather than another low support tank.
    make_vehicle("Vanguard", "blue", 3.5, 6.4, 1.7, "cyan", False)
    box("Vanguard_command_module", (0.0, 0.18, 3.08),
        (2.72, 2.52, 1.12), "steel", 0.15)
    box("Vanguard_front_glazing_frame", (0.0, -1.12, 3.12),
        (2.46, 0.16, 0.78), "alloy", 0.045)
    box("Vanguard_front_glazing", (0.0, -1.215, 3.13),
        (2.18, 0.045, 0.56), "glass", 0.018)
    box("Vanguard_roof_panel", (0.0, 0.18, 3.69),
        (2.98, 2.74, 0.17), "dark", 0.045)
    for side in (-1.0, 1.0):
        x = side * 1.18
        for y in (-0.62, 0.80):
            beam("Vanguard_command_gallery_support",
                 (x, y, 2.62), (x, y, 3.52), 0.085, "alloy", 10)
        box("Vanguard_side_comms_pod", (side * 1.35, 0.86, 3.35),
            (0.42, 0.92, 0.66), "dark", 0.06)
        box("Vanguard_side_comms_glass", (side * 1.36, 0.86, 3.36),
            (0.045, 0.58, 0.35), "cyan", 0.015)
        beam("Vanguard_relay_upright", (x, 0.78, 3.52),
             (x, 0.78, 4.48), 0.055, "alloy", 10)
        torus("Vanguard_relay_loop", (x, 0.78, 4.18), 0.38, 0.04, "light")
    beam("Vanguard_signal_mast", (0.0, 0.78, 3.65),
         (0.0, 0.78, 5.20), 0.06, "cyan", 12)
    beam("Vanguard_signal_crossbar", (-0.82, 0.78, 4.78),
         (0.82, 0.78, 4.78), 0.055, "alloy", 10)
    box("Vanguard_rear_service_panel", (0.0, 2.8, 2.35),
        (1.8, 0.18, 0.9), "hazard", 0.03)

def make_skyguard():
    make_vehicle("Skyguard", "steel", 3.2, 6.0, 1.55, "light", False)

    # A raised radar yoke and cross-body array establish a different,
    # unmistakable sensor-defence profile while staying inside the old bounds.
    for side in (-1.0, 1.0):
        x = side * 1.10
        cyl("Skyguard_sensor_pod", (x, 0.10, 3.58),
            0.40, 1.08, "hazard", 20)
        torus("Skyguard_sensor_pod_rim", (x, 0.10, 4.13),
              0.36, 0.055, "alloy")
        beam("Skyguard_radar_yoke", (x, 0.88, 2.95),
             (x, 0.88, 4.34), 0.085, "alloy", 12)
        beam("Skyguard_array_diagonal", (x, 0.88, 3.58),
             (side * 0.94, 1.26, 4.34), 0.07, "steel", 10)
    box("Skyguard_radar_crossbeam", (0.0, 1.28, 4.34),
        (2.56, 0.22, 0.20), "alloy", 0.04)
    box("Skyguard_radar_panel", (0.0, 1.40, 4.55),
        (2.36, 0.12, 0.78), "steel", 0.06)
    box("Skyguard_radar_active_face", (0.0, 1.474, 4.55),
        (1.88, 0.035, 0.48), "cyan", 0.018)
    box("Skyguard_array_top_cap", (0.0, 1.40, 4.99),
        (2.20, 0.18, 0.10), "dark", 0.025)
    for x in (-0.92, 0.0, 0.92):
        box("Skyguard_array_segment", (x, 1.505, 4.55),
            (0.065, 0.035, 0.58), "alloy", 0.012)

def make_wraith():
    # Original VTOL reconnaissance aircraft. The nose points toward -Y and the
    # origin stays ground-centred so gameplay can transition through lift/land.
    box("Wraith_central_fuselage", (0.0, 0.15, 1.75), (1.75, 6.8, 1.15), "dark", 0.28)
    cone("Wraith_nose", (0.0, -3.55, 1.75), 0.86, 0.08, 1.8, "steel", 24, (math.pi / 2.0, 0.0, 0.0))
    box("Wraith_belly_armour", (0.0, 0.4, 1.22), (1.45, 4.7, 0.32), "alloy", 0.10)

    # Layered swept wing panels, edge strips and maintenance access plates.
    box("Wraith_main_wing_left", (-2.35, -0.05, 2.05), (5.0, 2.25, 0.26), "olive", 0.10, -9.0)
    box("Wraith_main_wing_right", (2.35, -0.05, 2.05), (5.0, 2.25, 0.26), "olive", 0.10, 9.0)
    box("Wraith_wing_root_left", (-1.65, -0.05, 2.20), (2.2, 2.0, 0.19), "steel", 0.055, -9.0)
    box("Wraith_wing_root_right", (1.65, -0.05, 2.20), (2.2, 2.0, 0.19), "steel", 0.055, 9.0)
    box("Wraith_tail_plane", (0.0, 2.85, 2.05), (3.9, 1.05, 0.22), "steel", 0.08)
    box("Wraith_tail_fin_left", (-0.68, 2.85, 2.55), (0.22, 1.0, 1.05), "dark", 0.07, -7.0)
    box("Wraith_tail_fin_right", (0.68, 2.85, 2.55), (0.22, 1.0, 1.05), "dark", 0.07, 7.0)
    for side in (-1.0, 1.0):
        x = side * 4.10
        box("Wraith_wing_edge_strip", (side*4.45, -0.15, 2.22), (0.10, 1.85, 0.07), "alloy", 0.018, side*9.0)
        box("Wraith_wing_signal_panel", (side*3.35, -0.12, 2.22), (0.60, 0.92, 0.07), "cyan", 0.02, side*9.0)
        for y in (-0.72, 0.45):
            fastener("Wraith_wing_access_pin", (side*3.3, y, 2.27), 0.045, "dark", "z")

    # Cockpit glazing is recessed between an armour sill and a raised frame.
    box("Wraith_cockpit_glass", (0.0, -1.65, 2.48), (1.18, 1.72, 0.52), "glass", 0.16)
    box("Wraith_canopy_frame", (0.0, -1.65, 2.78), (1.32, 1.82, 0.12), "alloy", 0.045)
    box("Wraith_canopy_sill", (0.0, -1.70, 2.25), (1.45, 1.92, 0.12), "dark", 0.04)
    box("Wraith_sensor_nose_strip", (0.0, -4.25, 1.75), (0.66, 0.14, 0.24), "cyan", 0.035)
    for x in (-0.56, 0.56):
        beam("Wraith_canopy_frame_rail", (x, -2.45, 2.63), (x, -0.92, 2.63), 0.045, "dark")
        cyl("Wraith_navigation_light", (x*8.0, 0.0, 2.25), 0.11, 0.12, "light", 12)

    # Twin ducted lift fans with a six-blade static rotor layout for the first
    # render pass. Semantic rotor pivots/animation are a separate integration gate.
    for side in (-1.0, 1.0):
        x = side * 4.15
        box("Wraith_vtol_nacelle", (x, 0.15, 2.0), (1.35, 2.35, 1.0), "steel", 0.18)
        cyl("Wraith_fan_disc", (x, 0.15, 2.56), 0.58, 0.16, "dark", 32)
        torus("Wraith_fan_guard_outer", (x, 0.15, 2.66), 0.70, 0.075, "alloy")
        torus("Wraith_fan_guard_inner", (x, 0.15, 2.67), 0.52, 0.035, "cyan")
        cyl("Wraith_fan_hub", (x, 0.15, 2.69), 0.19, 0.12, "alloy", 20)
        for blade_index in range(6):
            angle = math.radians(blade_index * 60.0)
            blade_x = x + math.cos(angle) * 0.28
            blade_y = 0.15 + math.sin(angle) * 0.28
            box("Wraith_fan_blade", (blade_x, blade_y, 2.77), (0.12, 0.53, 0.055), "steel", 0.018, blade_index * 60.0)
        box("Wraith_nacelle_signal", (x, -1.06, 2.12), (0.55, 0.12, 0.16), "cyan", 0.025)
        for y in (-0.72, 0.82):
            fastener("Wraith_nacelle_fastener", (x + side*0.69, y, 2.0), 0.05, "alloy", "x")

    # Landing skids, protected sensors, vents and service markings.
    for x in (-0.82, 0.82):
        beam("Wraith_landing_skid", (x, -2.0, 0.42), (x, 2.15, 0.42), 0.09, "alloy")
        beam("Wraith_skid_support_front", (x, -1.35, 0.54), (x, -1.35, 1.1), 0.065, "steel")
        beam("Wraith_skid_support_rear", (x, 1.6, 0.54), (x, 1.6, 1.1), 0.065, "steel")
    for x in (-0.62, 0.62):
        box("Wraith_belly_sensor_window", (x, -3.1, 1.34), (0.24, 0.34, 0.10), "glass", 0.025)
        box("Wraith_rear_exhaust", (x, 3.20, 1.85), (0.32, 0.40, 0.34), "dark", 0.045)
    box("Wraith_rear_service_panel", (0.0, 2.55, 1.72), (1.1, 0.18, 0.46), "hazard", 0.04)
    for x in (-0.55, 0.55):
        fastener("Wraith_service_pin", (x, 2.66, 1.78), 0.045, "alloy", "y")

VEHICLE_GENERATORS = [
    ("Surveyor", make_surveyor, "Tracked logistics hauler with visible cargo bed and collection crane."),
    ("Engineer", make_engineer, "Field service carrier with maintenance racks and utility lift."),
    ("Sentinel", make_sentinel, "Medium tracked field vehicle with layered sensor turret and detailed running gear."),
    ("Vanguard", make_vanguard, "Field command carrier with raised communications mast and support sensors."),
    ("Bulwark", make_bulwark, "Heavy armored support carrier with layered side panels."),
    ("Aegis", make_aegis, "Electronic support vehicle with twin radar loops."),
    ("Skyguard", make_skyguard, "Mobile airspace sensor vehicle with elevated radar array."),
    ("Wraith", make_wraith, "Original VTOL reconnaissance aircraft with swept wings, six-blade ducted lift fans and landing skids."),
]


ENVIRONMENT_GENERATORS = [
    ("AlloyDeposit", make_alloy_deposit, "Finite Alloy resource outcrop with layered stone and bright mineral seams."),
    ("RoadStraight", make_road_straight, "Modular industrial asphalt road segment with shoulders, drains and lane markings."),
    ("BridgeSpan", make_bridge_span, "Static modular bridge art span with deck, piers, rails and structural bracing."),
    ("RockyCover", make_rocky_cover, "Original mineral berm with displaced faceted boulders and layered talus."),
    ("IndustrialBarrier", make_industrial_barrier, "Repeatable concrete and steel industrial perimeter barrier module."),
    ("WaterSurface", make_water_surface, "120 by 20 metre blue water cut with sandy banks and light shoreline edges."),
    ("AirfieldRunway", make_airfield_runway, "Modular 90 metre runway strip with painted thresholds, centreline dashes and edge lights."),
    ("AirfieldApron", make_airfield_apron, "Concrete VTOL apron with four painted aircraft parking stands and taxi lane."),
    ("AirTrafficControlTower", make_air_traffic_control_tower, "Glass observation cab with radar dish, mast and illuminated approach beacons."),
]


def setup_preview(name, objects, output_path):
    scene = bpy.context.scene
    if not objects:
        raise RuntimeError("Cannot render preview without mesh objects: " + name)

    model = objects[0]
    dimensions = model.dimensions.copy()
    max_dimension = max(float(dimensions.x), float(dimensions.y), float(dimensions.z), 1.0)
    target = Vector((0.0, 0.0, max(0.65, float(dimensions.z) * 0.43)))
    camera_distance = max_dimension * 2.8
    camera_direction = Vector((1.65, -2.35, 1.65)).normalized()

    bpy.ops.object.camera_add(location=target + camera_direction * camera_distance)
    camera = bpy.context.object
    camera.name = "PreviewCamera"
    direction = target - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(
        float(dimensions.x) * 1.52,
        float(dimensions.y) * 1.50,
        float(dimensions.z) * 1.65,
        5.5,
    )
    scene.camera = camera

    # CPU Cycles with denoising avoids EGL/OpenGL dependencies on headless runners.
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = output_path
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 1.55
    scene.view_settings.gamma = 1.0
    scene.display.shading.light = "STUDIO"

    # Softer neutral fill keeps dark steel and olive readable instead of
    # clipping highlights while crushing the shaded faces in the preview.
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = (0.22, 0.26, 0.32, 1.0)
        background.inputs["Strength"].default_value = 1.80

    # A preview-only floor is added after GLB export, so it is not included in
    # the runtime model sent to Unreal.
    floor_size = max_dimension * 5.0
    bpy.ops.mesh.primitive_plane_add(size=floor_size, location=(0.0, 0.0, -0.18))
    preview_floor = bpy.context.object
    preview_floor.name = "PreviewGround"
    finish_obj(preview_floor, "concrete", 0.0, False)

    bpy.ops.object.light_add(type="AREA", location=(camera.location.x * 0.72, camera.location.y * 0.72, target.z + max_dimension * 1.85))
    key = bpy.context.object
    key.data.energy = 36000
    key.data.shape = "DISK"
    key.data.size = max_dimension * 1.2
    key_direction = target - key.location
    key.rotation_euler = key_direction.to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.light_add(type="AREA", location=(-max_dimension * 1.6, max_dimension * 0.95, target.z + max_dimension * 0.9))
    fill = bpy.context.object
    fill.data.energy = 52000
    fill.data.shape = "DISK"
    fill.data.size = max_dimension * 1.0
    fill_direction = target - fill.location
    fill.rotation_euler = fill_direction.to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.light_add(type="AREA", location=(0.0, max_dimension * 1.7, target.z + max_dimension * 1.65))
    rim = bpy.context.object
    rim.data.energy = 22000
    rim.data.shape = "DISK"
    rim.data.size = max_dimension * 0.85
    rim_direction = target - rim.location
    rim.rotation_euler = rim_direction.to_track_quat("-Z", "Y").to_euler()

    # A sun light guarantees broad, even illumination even when the studio
    # area-light positions scale differently for small units and large bases.
    bpy.ops.object.light_add(type="SUN", location=(max_dimension * 1.4, -max_dimension * 2.0, max_dimension * 2.8))
    sun = bpy.context.object
    sun.data.energy = 2.3
    sun.data.angle = math.radians(24.0)
    sun_direction = target - sun.location
    sun.rotation_euler = sun_direction.to_track_quat("-Z", "Y").to_euler()

    bpy.ops.render.render(write_still=True)



def _planar_face_candidates(mesh_objects, axis, sign, min_span_a, min_span_b, min_area):
    """Return large planar faces with a requested world-space normal."""
    bpy.context.view_layer.update()
    candidates = []
    for obj in mesh_objects:
        if obj.type != "MESH":
            continue
        normal_matrix = obj.matrix_world.to_3x3()
        for polygon in obj.data.polygons:
            normal = normal_matrix @ polygon.normal
            if normal.length < 1e-6:
                continue
            normal.normalize()
            component = getattr(normal, axis)
            if component * sign < 0.985:
                continue
            if axis == "y" and abs(normal.z) > 0.08:
                continue
            if axis == "x" and abs(normal.z) > 0.08:
                continue
            points = [obj.matrix_world @ obj.data.vertices[index].co for index in polygon.vertices]
            xs = [point.x for point in points]
            ys = [point.y for point in points]
            zs = [point.z for point in points]
            span_x = max(xs) - min(xs)
            span_y = max(ys) - min(ys)
            span_z = max(zs) - min(zs)
            if axis == "y":
                span_a, span_b = span_x, span_z
            elif axis == "x":
                span_a, span_b = span_y, span_z
            else:
                span_a, span_b = span_x, span_y
            area = span_a * span_b
            if span_a < min_span_a or span_b < min_span_b or area < min_area:
                continue
            candidates.append({
                "axis": axis,
                "sign": sign,
                "center": Vector((
                    sum(xs) / len(xs),
                    sum(ys) / len(ys),
                    sum(zs) / len(zs),
                )),
                "span_a": span_a,
                "span_b": span_b,
                "min_a": min(xs) if axis == "y" else min(ys),
                "max_a": max(xs) if axis == "y" else max(ys),
                "min_z": min(zs),
                "max_z": max(zs),
                "area": area,
                "object": obj,
            })
    candidates.sort(key=lambda item: item["area"], reverse=True)
    return candidates


def apply_building_surface_detail_pass(name, mesh_objects):
    """Add a restrained, scale-aware façade and roof-service detail pass."""
    faces = _planar_face_candidates(mesh_objects, "y", -1, 4.0, 2.2, 12.0)
    if faces:
        face = faces[0]
        width = face["span_a"]
        height = face["span_b"]
        cx = face["center"].x
        face_y = face["center"].y
        z0 = face["min_z"]
        z1 = face["max_z"]
        detail_y = face_y - 0.065
        rib_w = max(0.09, min(0.22, width * 0.014))
        rib_h = max(1.0, height * 0.84)
        rib_z = z0 + height * 0.52

        # Structural edge ribs and two light-catching cladding bands.
        for side in (-1.0, 1.0):
            x = cx + side * width * 0.445
            box(name + "_Q2_facade_pilaster", (x, detail_y, rib_z),
                (rib_w, 0.12, rib_h), "alloy", 0.025)
        for fraction in (0.24, 0.78):
            z = z0 + height * fraction
            box(name + "_Q2_facade_band", (cx, detail_y - 0.018, z),
                (width * 0.88, 0.095, max(0.08, min(0.16, height * 0.025))),
                "dark" if fraction < 0.5 else "steel", 0.018)

        # A small number of framed glazed bays; no repeated full-wall glass.
        window_count = max(2, min(4, int(width // 6.0)))
        window_w = min(1.65, width / (window_count * 2.8))
        window_h = min(0.88, height * 0.18)
        window_z = z0 + height * 0.62
        for index in range(window_count):
            fraction = (index + 1) / (window_count + 1)
            x = cx + (fraction - 0.5) * width * 0.66
            box(name + "_Q2_window_frame",
                (x, detail_y - 0.055, window_z),
                (window_w + 0.18, 0.10, window_h + 0.16), "dark", 0.025)
            box(name + "_Q2_window_glass",
                (x, detail_y - 0.112, window_z),
                (window_w, 0.035, window_h), "glass", 0.012)
            box(name + "_Q2_window_mullion",
                (x, detail_y - 0.138, window_z),
                (0.055, 0.035, window_h * 0.92), "alloy", 0.008)

        # Functional-looking access panels and restrained fasteners.
        panel_w = min(1.20, width * 0.10)
        panel_h = min(0.92, height * 0.20)
        panel_x = cx + width * 0.31
        panel_z = z0 + height * 0.31
        box(name + "_Q2_service_panel_frame",
            (panel_x, detail_y - 0.06, panel_z),
            (panel_w + 0.14, 0.11, panel_h + 0.14), "dark", 0.025)
        box(name + "_Q2_service_panel",
            (panel_x, detail_y - 0.125, panel_z),
            (panel_w, 0.035, panel_h), "steel", 0.018)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                fastener(name + "_Q2_panel_fastener",
                         (panel_x + sx * panel_w * 0.40, detail_y - 0.155,
                          panel_z + sz * panel_h * 0.36), 0.035, "light", "y")

        # An upper service marker helps the façade remain readable at RTS distance.
        box(name + "_Q2_facade_signal",
            (cx - width * 0.31, detail_y - 0.055, z0 + height * 0.78),
            (min(0.42, width * 0.035), 0.09, min(0.92, height * 0.15)),
            "cyan", 0.02)

    # Add one compact rooftop HVAC unit only if the existing model lacks such detail.
    existing_names = [obj.name.lower() for obj in mesh_objects]
    has_roof_service = any(
        token in object_name
        for object_name in existing_names
        for token in ("vent", "cooling", "exhaust", "hvac", "fan", "air_handler")
    )
    if not has_roof_service:
        roofs = _planar_face_candidates(mesh_objects, "z", 1, 3.5, 3.0, 16.0)
        roofs = [face for face in roofs if face["center"].z > 1.1]
        if roofs:
            roof = roofs[0]
            width = roof["span_a"]
            depth = roof["span_b"]
            unit_w = min(3.2, width * 0.24)
            unit_d = min(2.4, depth * 0.25)
            if unit_w >= 1.0 and unit_d >= 0.9:
                x = roof["center"].x + width * 0.23
                y = roof["center"].y + depth * 0.18
                z = roof["center"].z
                box(name + "_Q2_roof_hvac_base",
                    (x, y, z + 0.24), (unit_w, unit_d, 0.48), "steel", 0.06)
                for index in range(4):
                    slat_x = x - unit_w * 0.30 + index * unit_w * 0.20
                    box(name + "_Q2_roof_hvac_louvre",
                        (slat_x, y - unit_d * 0.12, z + 0.51),
                        (0.075, unit_d * 0.62, 0.075), "dark", 0.012)


def apply_vehicle_surface_detail_pass(name, mesh_objects):
    """Add non-functional access-panel, step and service-detail geometry only."""
    faces = []
    for sign in (-1, 1):
        faces.extend(_planar_face_candidates(mesh_objects, "x", sign, 2.8, 0.65, 5.0))
    faces.sort(key=lambda item: item["area"], reverse=True)
    if not faces:
        return
    face = faces[0]
    side_x = face["center"].x + face["sign"] * 0.07
    cy = face["center"].y
    z0 = face["min_z"]
    height = face["span_b"]
    length = face["span_a"]
    if length < 2.8 or height < 0.65:
        return

    # Two shallow service panels sit on the hull side, away from top-mounted equipment.
    panel_w = min(1.15, length * 0.22)
    panel_h = min(0.54, height * 0.38)
    panel_z = z0 + max(0.25, height * 0.53)
    for index, offset in enumerate((-length * 0.22, length * 0.22)):
        panel_y = cy + offset
        box(name + "_Q2_service_panel_frame",
            (side_x, panel_y, panel_z),
            (0.10, panel_w + 0.16, panel_h + 0.14), "dark", 0.022)
        box(name + "_Q2_service_panel",
            (side_x + face["sign"] * 0.065, panel_y, panel_z),
            (0.045, panel_w, panel_h), "steel", 0.018)
        for dy in (-panel_w * 0.38, panel_w * 0.38):
            fastener(name + "_Q2_service_panel_pin",
                     (side_x + face["sign"] * 0.10, panel_y + dy, panel_z),
                     0.032, "light", "x")

    # A low utility step and a rear marker are purely visual service details.
    step_y = cy + length * 0.34
    step_z = max(0.42, z0 - 0.18)
    box(name + "_Q2_service_step",
        (side_x, step_y, step_z),
        (0.34, min(1.35, length * 0.18), 0.12), "alloy", 0.025)


def apply_environment_finish_pass(name):
    """Add modular wear/edge cues to static industrial environment pieces."""
    if name == "RoadStraight":
        for y in (-6.0, 0.0, 6.0):
            box(name + "_Q2_expansion_joint", (0.0, y, 0.498),
                (7.75, 0.045, 0.018), "steel", 0.006)
        for x in (-3.50, 3.50):
            for y in (-8.0, -4.0, 0.0, 4.0, 8.0):
                cyl(name + "_Q2_road_reflector", (x, y, 0.56),
                    0.085, 0.055, "light", 10, bevel=0.008)

    elif name == "BridgeSpan":
        for y in (-8.0, -4.0, 0.0, 4.0, 8.0):
            for x in (-4.72, 4.72):
                box(name + "_Q2_bridge_joint_plate", (x, y, 5.22),
                    (0.55, 0.62, 0.075), "dark", 0.018)
                for sign in (-1.0, 1.0):
                    fastener(name + "_Q2_bridge_joint_bolt",
                             (x + sign * 0.15, y, 5.275), 0.035, "alloy")
        for x in (-4.8, 4.8):
            box(name + "_Q2_bridge_curb",
                (x, 0.0, 5.28), (0.16, 19.6, 0.18), "concrete", 0.025)

    elif name == "IndustrialBarrier":
        for y in (-6.0, -2.0, 2.0, 6.0):
            box(name + "_Q2_anchor_foot",
                (0.0, y, 0.20), (1.55, 0.68, 0.30), "dark", 0.035)
            for x in (-0.45, 0.45):
                fastener(name + "_Q2_anchor_bolt",
                         (x, y, 0.37), 0.045, "alloy")
            box(name + "_Q2_segment_id_plate",
                (0.70, y, 1.15), (0.07, 0.62, 0.22), "light", 0.012)

    elif name == "WaterSurface":
        for index, (x, y, length) in enumerate((
            (-42.0, 0.0, 9.0), (-27.0, -6.0, 7.0), (-11.0, 4.5, 10.0),
            (8.0, -3.8, 8.0), (26.0, 6.0, 7.5), (43.0, -1.8, 8.5),
        )):
            box(name + "_Q2_surface_streak",
                (x, y, 0.102), (length, 0.035, 0.018), "alloy", 0.008)

    elif name == "AirfieldRunway":
        for y in (-36.0, -24.0, -12.0, 12.0, 24.0, 36.0):
            box(name + "_Q2_runway_joint",
                (0.0, y, 0.565), (22.8, 0.035, 0.018), "steel", 0.006)
        for x in (-11.3, 11.3):
            for y in (-28.0, -14.0, 0.0, 14.0, 28.0):
                box(name + "_Q2_runway_reflector",
                    (x, y, 0.69), (0.28, 0.18, 0.10), "light", 0.018)

    elif name == "AirfieldApron":
        for x in (-18.0, -9.0, 9.0, 18.0):
            box(name + "_Q2_apron_joint",
                (x, 0.0, 0.515), (0.035, 36.0, 0.018), "steel", 0.006)
        for y in (-12.0, 0.0, 12.0):
            box(name + "_Q2_apron_joint",
                (0.0, y, 0.515), (44.0, 0.035, 0.018), "steel", 0.006)

    elif name == "AirTrafficControlTower":
        # A service ladder and narrow maintenance landing add scale without changing play rules.
        for z in (2.0, 3.2, 4.4, 5.6, 6.8, 8.0):
            beam(name + "_Q2_ladder_rung", (-3.32, -2.4, z),
                 (-3.32, -1.8, z), 0.035, "alloy", 8)
        for y in (-2.4, -1.8):
            beam(name + "_Q2_ladder_rail", (-3.32, y, 1.8),
                 (-3.32, y, 8.2), 0.055, "steel", 8)


def q3_add_truss_bay(name, center_x, center_y, width, depth, bottom_z, top_z, accent="hazard"):
    """Build a real open steel service frame with columns, cross-members and diagonal bracing."""
    width = max(3.8, float(width))
    depth = max(2.8, float(depth))
    height = max(2.0, float(top_z) - float(bottom_z))
    x0, x1 = center_x - width * 0.5, center_x + width * 0.5
    y0, y1 = center_y - depth * 0.5, center_y + depth * 0.5
    for x in (x0, x1):
        for y in (y0, y1):
            beam(name + "_column", (x, y, bottom_z), (x, y, top_z), 0.17, "alloy", 12)
            beam(name + "_base_tie", (x - 0.34, y, bottom_z + 0.22),
                 (x + 0.34, y, bottom_z + 0.22), 0.07, "dark", 8)
    for y in (y0, y1):
        beam(name + "_top_long_girder", (x0, y, top_z), (x1, y, top_z), 0.18, "steel", 12)
        beam(name + "_mid_long_girder", (x0, y, bottom_z + height * 0.52),
             (x1, y, bottom_z + height * 0.52), 0.11, accent, 10)
        beam(name + "_top_edge_rail", (x0, y, top_z + 0.62),
             (x1, y, top_z + 0.62), 0.055, "alloy", 8)
        bay_count = max(2, min(5, int(width // 5.0)))
        for index in range(bay_count):
            xa = x0 + width * index / bay_count
            xb = x0 + width * (index + 1) / bay_count
            if index % 2 == 0:
                beam(name + "_diagonal_brace", (xa, y, bottom_z + 0.35),
                     (xb, y, top_z - 0.12), 0.075, "dark", 8)
            else:
                beam(name + "_diagonal_brace", (xa, y, top_z - 0.12),
                     (xb, y, bottom_z + 0.35), 0.075, "dark", 8)
    for x in (x0, x1):
        beam(name + "_end_girder", (x, y0, top_z), (x, y1, top_z), 0.15, "steel", 10)
        beam(name + "_end_brace_a", (x, y0, bottom_z + 0.35), (x, y1, top_z - 0.12), 0.07, "dark", 8)
        beam(name + "_end_brace_b", (x, y1, bottom_z + 0.35), (x, y0, top_z - 0.12), 0.07, "dark", 8)


def q3_add_catwalk(name, center_x, center_y, width, depth, deck_z, accent="hazard"):
    """Add an elevated, walkable-looking service platform with real guardrails and brackets."""
    width = max(4.0, float(width))
    depth = max(1.35, float(depth))
    box(name + "_grated_deck", (center_x, center_y, deck_z),
        (width, depth, 0.18), "dark", 0.035)
    for side in (-1.0, 1.0):
        y = center_y + side * depth * 0.46
        beam(name + "_toe_rail", (center_x - width * 0.5, y, deck_z + 0.22),
             (center_x + width * 0.5, y, deck_z + 0.22), 0.045, "alloy", 8)
        beam(name + "_upper_handrail", (center_x - width * 0.5, y, deck_z + 0.98),
             (center_x + width * 0.5, y, deck_z + 0.98), 0.055, "alloy", 8)
        count = max(3, min(8, int(width // 2.6) + 1))
        for index in range(count):
            x = center_x - width * 0.5 + width * index / max(1, count - 1)
            beam(name + "_guardrail_post", (x, y, deck_z + 0.18),
                 (x, y, deck_z + 0.98), 0.045, "steel", 8)
        for x in (center_x - width * 0.34, center_x, center_x + width * 0.34):
            beam(name + "_cantilever_bracket", (x, center_y, deck_z - 0.05),
                 (x, y, deck_z + 0.40), 0.075, accent, 8)


def q3_add_pipe_rack(name, side_x, y_start, y_end, base_z, top_z, accent="hazard"):
    """Build a separate supported process-pipe rack instead of painting pipe stripes onto walls."""
    levels = sorted(set((base_z + 1.2, base_z + (top_z - base_z) * 0.48,
                         max(base_z + 1.5, top_z - 0.45))))
    y_mid = (y_start + y_end) * 0.5
    for y in (y_start, y_mid, y_end):
        beam(name + "_rack_upright", (side_x, y, base_z), (side_x, y, top_z), 0.13, "alloy", 10)
        for level in levels:
            beam(name + "_rack_arm", (side_x - 0.9, y, level), (side_x + 0.9, y, level),
                 0.075, "steel", 8)
    for index, level in enumerate(levels):
        offset = (index - 1) * 0.42
        beam(name + "_process_pipe", (side_x + offset, y_start, level),
             (side_x + offset, y_end, level), 0.105 if index == 1 else 0.085,
             accent if index == 1 else "alloy", 12)
    beam(name + "_rack_diagonal_a", (side_x, y_start, base_z + 0.25),
         (side_x, y_mid, top_z - 0.20), 0.06, "dark", 8)
    beam(name + "_rack_diagonal_b", (side_x, y_mid, base_z + 0.25),
         (side_x, y_end, top_z - 0.20), 0.06, "dark", 8)


def apply_building_architecture_q3(name, mesh_objects):
    """Add role-specific structural mass; avoid one generic façade or uniform scaling."""
    special_roles = {
        "CommandHub": ("tower", "control"),
        "Workshop": ("hall", "gantry"),
        "Generator": ("yard", "power"),
        "Extractor": ("hall", "tanks"),
        "RelayBeacon": ("radial", "radar"),
        "Bastion": ("yard", "outpost"),
        "ResearchLab": ("twin", "lab"),
        "Hangar": ("hall", "gantry"),
        "Warehouse": ("terminal", "supply"),
        "TradeExchange": ("office", "office"),
        "StrategicSystemsComplex": ("cross", "grid"),
    }
    if name in FACILITY_PROFILES:
        form, detail, footprint_x, footprint_y, height, primary, accent = FACILITY_PROFILES[name]
    elif name in special_roles:
        form, detail = special_roles[name]
        bpy.context.view_layer.update()
        points = [
            obj.matrix_world @ vertex.co
            for obj in mesh_objects if obj.type == "MESH"
            for vertex in obj.data.vertices
        ]
        if not points:
            return
        min_x, max_x = min(p.x for p in points), max(p.x for p in points)
        min_y, max_y = min(p.y for p in points), max(p.y for p in points)
        min_z, max_z = min(p.z for p in points), max(p.z for p in points)
        footprint_x = max(12.0, (max_x - min_x) * 1.12)
        footprint_y = max(11.0, (max_y - min_y) * 1.12)
        height = max(4.8, min(10.0, (max_z - min_z) * 0.62))
        primary, accent = "steel", "hazard"
    else:
        return

    body_w = footprint_x * 0.62
    body_d = footprint_y * 0.58
    base_z = 0.85
    roof_z = base_z + height

    if form in ("hall", "terminal"):
        gantry_width = body_w * (0.92 if detail != "gantry" else 1.02)
        gantry_depth = body_d * 0.46
        gantry_y = body_d * 0.27
        q3_add_truss_bay(
            name + "_Q3_PROCESS_GANTRY", 0.0, gantry_y,
            gantry_width, gantry_depth, 1.05, roof_z + (2.6 if detail == "gantry" else 1.7), accent
        )
        q3_add_catwalk(
            name + "_Q3_ROOF_SERVICE_WALK", 0.0, -body_d * 0.43,
            body_w * 0.78, 1.65, roof_z + 0.40, accent
        )
        q3_add_pipe_rack(
            name + "_Q3_SIDE_PIPE_RACK", body_w * 0.55,
            -body_d * 0.40, body_d * 0.40, 1.0, roof_z + 1.1, accent
        )

    elif form in ("tower", "office"):
        frame_width = body_w * 0.30
        frame_depth = body_d * 0.64
        frame_x = -body_w * 0.34
        q3_add_truss_bay(
            name + "_Q3_EXTERNAL_TOWER_FRAME", frame_x, body_d * 0.12,
            frame_width, frame_depth, 0.95, roof_z + 1.7, accent
        )
        q3_add_catwalk(
            name + "_Q3_TOWER_OBSERVATION_DECK", body_w * 0.30, -body_d * 0.35,
            body_w * 0.56, 1.8, base_z + height * 0.66, accent
        )
        q3_add_pipe_rack(
            name + "_Q3_TOWER_SERVICE_RACK", body_w * 0.54,
            -body_d * 0.30, body_d * 0.30, 1.0, roof_z + 0.65, accent
        )

    elif form == "twin":
        bridge_z = base_z + height * 0.69
        box(name + "_Q3_INTER_WING_BRIDGE", (0.0, -body_d * 0.08, bridge_z),
            (body_w * 0.82, body_d * 0.24, 0.52), "glass", 0.07)
        q3_add_catwalk(
            name + "_Q3_INTER_WING_CATWALK", 0.0, -body_d * 0.30,
            body_w * 0.94, 1.45, bridge_z + 0.36, accent
        )
        for side in (-1.0, 1.0):
            x = side * body_w * 0.36
            beam(name + "_Q3_BRIDGE_SUPPORT", (x, -body_d * 0.08, 1.0),
                 (x, -body_d * 0.08, bridge_z - 0.15), 0.16, "alloy", 12)
            beam(name + "_Q3_BRIDGE_DIAGONAL", (x, -body_d * 0.08, bridge_z - 0.10),
                 (side * body_w * 0.22, body_d * 0.30, roof_z + 0.7), 0.09, "dark", 8)

    elif form == "yard":
        canopy_y = -body_d * 0.46
        q3_add_truss_bay(
            name + "_Q3_OPEN_SERVICE_CANOPY", 0.0, canopy_y,
            body_w * 1.06, body_d * 0.36, 0.85, roof_z + 1.55, accent
        )
        q3_add_catwalk(
            name + "_Q3_CANOPY_SERVICE_DECK", 0.0, canopy_y,
            body_w * 0.78, 1.5, roof_z + 1.62, accent
        )
        q3_add_pipe_rack(
            name + "_Q3_YARD_PIPE_RACK", body_w * 0.54,
            -body_d * 0.28, body_d * 0.35, 0.9, roof_z + 0.7, accent
        )

    elif form == "cross":
        q3_add_truss_bay(
            name + "_Q3_CROSS_GRID_FRAME", 0.0, 0.15,
            body_w * 0.90, body_d * 0.82, 1.0, roof_z + 2.2, accent
        )
        beam(name + "_Q3_CROSS_SPINE_X", (-body_w * 0.58, 0.0, roof_z + 1.15),
             (body_w * 0.58, 0.0, roof_z + 1.15), 0.17, "alloy", 12)
        beam(name + "_Q3_CROSS_SPINE_Y", (0.0, -body_d * 0.58, roof_z + 1.15),
             (0.0, body_d * 0.58, roof_z + 1.15), 0.17, "alloy", 12)
        q3_add_catwalk(
            name + "_Q3_GRID_MAINTENANCE_DECK", 0.0, 0.0,
            body_w * 0.62, 1.65, roof_z + 1.25, accent
        )

    elif form in ("round", "radial"):
        radius = min(body_w, body_d) * 0.38
        for level in (base_z + height * 0.42, base_z + height * 0.76):
            torus(name + "_Q3_CIRCULAR_SERVICE_RING", (0.0, 0.2, level),
                  radius, 0.105, "alloy")
            for index in range(8):
                angle = math.tau * index / 8.0
                x, y = math.cos(angle) * radius, 0.2 + math.sin(angle) * radius
                beam(name + "_Q3_RING_SUPPORT", (x, y, level - 0.55),
                     (x, y, level + 0.52), 0.075, "steel", 8)
                beam(name + "_Q3_RADIAL_BRACE",
                     (x * 0.62, 0.2 + (y - 0.2) * 0.62, level - 0.28),
                     (x, y, level + 0.28), 0.06, "dark", 8)
        q3_add_catwalk(
            name + "_Q3_RADIAL_SERVICE_DECK", 0.0, 0.2,
            body_w * 0.58, 1.45, base_z + height * 0.56, accent
        )


def apply_vehicle_identity_q3(name):
    """Strengthen each vehicle's non-weapon role silhouette with distinct service/sensor geometry."""
    if name == "Sentinel":
        for side in (-1.0, 1.0):
            x = side * 1.42
            beam(name + "_Q3_sensor_pylon", (x, 0.55, 2.65), (x, 0.55, 4.65), 0.11, "alloy", 10)
            box(name + "_Q3_sensor_pod", (x, 0.55, 4.05), (0.72, 0.95, 0.62), "dark", 0.10)
            torus(name + "_Q3_sensor_guard", (x, 0.55, 4.43), 0.34, 0.06, "alloy")
    elif name == "Bulwark":
        for side in (-1.0, 1.0):
            x = side * 2.02
            box(name + "_Q3_side_service_module", (x, 0.65, 2.15), (0.78, 2.75, 1.18), "concrete", 0.13)
            for y in (-0.25, 0.65, 1.55):
                box(name + "_Q3_module_vent", (x + side * 0.40, y, 2.25),
                    (0.08, 0.48, 0.54), "dark", 0.025)
    elif name == "Aegis":
        for side in (-1.0, 1.0):
            x = side * 1.24
            beam(name + "_Q3_array_frame_left", (x - 0.50, 0.85, 3.25),
                 (x - 0.50, 0.85, 5.05), 0.07, "alloy", 8)
            beam(name + "_Q3_array_frame_right", (x + 0.50, 0.85, 3.25),
                 (x + 0.50, 0.85, 5.05), 0.07, "alloy", 8)
            beam(name + "_Q3_array_frame_top", (x - 0.50, 0.85, 5.05),
                 (x + 0.50, 0.85, 5.05), 0.07, "alloy", 8)
            torus(name + "_Q3_array_sensor_ring", (x, 0.85, 4.25), 0.48, 0.055, "cyan")
    elif name == "Vanguard":
        box(name + "_Q3_command_bridge", (0.0, 0.42, 3.95), (2.85, 2.2, 0.60), "glass", 0.16)
        q3_add_catwalk(name + "_Q3_command_observation_deck", 0.0, 0.35,
                       3.8, 2.4, 3.35, "hazard")
        beam(name + "_Q3_relay_mast", (0.0, 0.9, 4.2), (0.0, 0.9, 6.15), 0.065, "alloy", 10)
        for z in (4.75, 5.55):
            torus(name + "_Q3_relay_marker", (0.0, 0.9, z), 0.34, 0.045, "cyan")
    elif name == "Skyguard":
        for x in (-0.72, 0.72):
            beam(name + "_Q3_radar_frame_side", (x, 1.3, 3.15), (x, 1.3, 5.25), 0.09, "alloy", 10)
        beam(name + "_Q3_radar_frame_top", (-0.72, 1.3, 5.25), (0.72, 1.3, 5.25), 0.10, "alloy", 10)
        box(name + "_Q3_radar_panel", (0.0, 1.3, 4.35), (1.25, 0.16, 1.30), "glass", 0.06)
        for side in (-1.0, 1.0):
            beam(name + "_Q3_radar_strut", (side * 0.95, 1.3, 3.25),
                 (side * 0.40, 1.3, 4.0), 0.07, "steel", 8)
    elif name == "Surveyor":
        for side in (-1.0, 1.0):
            x = side * 1.38
            beam(name + "_Q3_cargo_rack_post", (x, -0.1, 1.8), (x, 2.5, 3.65), 0.08, "alloy", 8)
            beam(name + "_Q3_cargo_rack_rail", (x, -0.1, 3.65), (x, 2.5, 3.65), 0.10, "hazard", 8)
            beam(name + "_Q3_cargo_rack_diagonal", (x, -0.1, 1.8), (x, 2.5, 3.65), 0.055, "dark", 8)
    elif name == "Engineer":
        for side in (-1.0, 1.0):
            x = side * 1.42
            beam(name + "_Q3_tool_rack_upright", (x, -0.15, 1.8), (x, 1.4, 4.25), 0.08, "alloy", 8)
            for z in (2.35, 3.05, 3.75):
                beam(name + "_Q3_tool_rack_shelf", (x, -0.3, z), (x, 1.5, z), 0.07, "hazard", 8)
    elif name == "Wraith":
        for side in (-1.0, 1.0):
            x = side * 4.65
            box(name + "_Q3_wingtip_sensor_pod", (x, 0.2, 2.18), (0.55, 1.10, 0.36), "steel", 0.12)
            box(name + "_Q3_wingtip_signal", (x, -0.18, 2.38), (0.22, 0.35, 0.08), "light", 0.025)


def apply_environment_structure_q3(name):
    """Strengthen only environment pieces whose silhouette needs structural depth."""
    if name == "BridgeSpan":
        deck_z = 5.15
        for side in (-1.0, 1.0):
            x = side * 4.78
            for y in (-8.8, 8.8):
                beam(name + "_Q3_bridge_main_upright", (x, y, 1.35), (x, y, deck_z + 0.4), 0.18, "alloy", 12)
            for y in (-8.8, -4.4, 0.0, 4.4, 8.8):
                beam(name + "_Q3_bridge_vertical", (x, y, 1.45), (x, y, deck_z), 0.105, "steel", 10)
            for ya, yb in ((-8.8, -4.4), (-4.4, 0.0), (0.0, 4.4), (4.4, 8.8)):
                beam(name + "_Q3_bridge_diagonal", (x, ya, 1.55), (x, yb, deck_z - 0.12), 0.10, "dark", 10)
                beam(name + "_Q3_bridge_diagonal", (x, yb, 1.55), (x, ya, deck_z - 0.12), 0.10, "dark", 10)
            beam(name + "_Q3_bridge_upper_rail", (x, -9.0, deck_z + 1.2),
                 (x, 9.0, deck_z + 1.2), 0.075, "alloy", 8)
        for y in (-6.0, 0.0, 6.0):
            beam(name + "_Q3_bridge_cross_member", (-4.78, y, 2.3), (4.78, y, 2.3), 0.13, "steel", 10)
    elif name == "IndustrialBarrier":
        for y in (-6.2, -2.1, 2.1, 6.2):
            beam(name + "_Q3_barrier_support", (-0.62, y, 0.45), (0.62, y, 2.30), 0.12, "alloy", 10)
            box(name + "_Q3_barrier_buttress", (0.0, y, 0.72), (1.70, 1.10, 0.40), "concrete", 0.10)
        beam(name + "_Q3_barrier_top_rail", (0.0, -8.0, 2.62), (0.0, 8.0, 2.62), 0.12, "steel", 10)


def apply_asset_quality_pass(name, folder, mesh_objects):
    """Apply Q4 hero builders or the established Q2/Q3 detail passes before GLB export."""
    if folder == BUILDINGS:
        # The four Q4 hero builders already contain their complete reviewed structures.
        # Avoid stacking generic Q2/Q3 frames on top or altering their measured envelopes.
        if name not in Q4_ARCHITECTURE_ASSETS:
            apply_building_surface_detail_pass(name, mesh_objects)
            apply_building_architecture_q3(name, mesh_objects)
    elif folder == VEHICLES:
        apply_vehicle_surface_detail_pass(name, mesh_objects)
        apply_vehicle_identity_q3(name)
    elif folder == ENVIRONMENT:
        apply_environment_finish_pass(name)
        apply_environment_structure_q3(name)


def build_asset_review_sheet(name, folder, mesh_objects):
    """Render a fixed 8-view clay sheet for every building, vehicle and environment asset."""
    skill_scripts = os.path.abspath(os.path.join(
        os.path.dirname(__file__), "..", "..", ".agents", "skills",
        "blender-modeler", "scripts"
    ))
    if not os.path.isdir(skill_scripts):
        raise RuntimeError("FRONTLINE Blender Modeler skill scripts are missing: " + skill_scripts)
    if skill_scripts not in sys.path:
        sys.path.insert(0, skill_scripts)

    import importlib
    review_views = importlib.import_module("render_views")
    category = (
        "buildings" if folder == BUILDINGS else
        "vehicles" if folder == VEHICLES else
        "environment"
    )
    review_dir = os.path.join(REVIEW_SHEETS, category)
    os.makedirs(review_dir, exist_ok=True)
    filename = name + "_8view.png"
    review_views.run(
        review_dir,
        mode="clay",
        res=256,
        names=[obj.name for obj in mesh_objects],
        focus="all",
        color_by="object",
        sheet_name=filename,
    )
    review_path = os.path.join(review_dir, filename)
    if not os.path.isfile(review_path) or os.path.getsize(review_path) < 1000:
        raise RuntimeError("Eight-view review sheet was not created for " + name)
    print("FRONTLINE_ASSET_8VIEW_REVIEW=" + review_path)
    return os.path.relpath(review_path, OUT).replace(os.sep, "/")


def export_asset(name, builder, description, folder):
    clear_scene()
    before = set(bpy.data.objects)
    builder()
    built_meshes = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    apply_asset_quality_pass(name, folder, built_meshes)
    review_sheet = build_asset_review_sheet(name, folder, built_meshes)
    created = [o for o in bpy.data.objects if o not in before]
    # Remove any stale camera/light from builders; only model geometry is exported.
    mesh_objects = [o for o in created if o.type == "MESH"]
    if not mesh_objects:
        raise RuntimeError("Asset generated no mesh objects: " + name)

    # UV unwrap every component while it is still independently editable.
    unwrap_mesh_objects(mesh_objects)

    # Preserve the editable Blender source before combining it for runtime import.
    blend_source_path = os.path.join(BLEND_SOURCES, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_source_path, compress=True)

    # Bake bevel modifiers on each component before joining; otherwise joining
    # can discard the non-active components' modifier stacks.
    apply_runtime_bevels(mesh_objects)

    # Collapse the kit into one Static Mesh asset while keeping material slots.
    # All parts use a ground-centred world origin, making the result easy to place.
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    for obj in mesh_objects:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.context.view_layer.objects.active = mesh_objects[0]
    bpy.ops.object.join()
    combined_mesh = bpy.context.object
    combined_mesh.name = "SM_" + name
    vertex_count = len(combined_mesh.data.vertices)
    triangle_count = sum(max(0, len(poly.vertices) - 2) for poly in combined_mesh.data.polygons)
    bpy.context.view_layer.update()
    dimensions_m = {
        "x": round(float(combined_mesh.dimensions.x), 3),
        "y": round(float(combined_mesh.dimensions.y), 3),
        "z": round(float(combined_mesh.dimensions.z), 3),
    }
    mesh_objects = [combined_mesh]
    combined_mesh.select_set(True)

    glb_path = os.path.join(folder, name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_yup=True,
        export_animations=False,
    )
    preview_path = os.path.join(PREVIEWS, "T_" + name + ".png")
    setup_preview(name, mesh_objects, preview_path)

    # Delete preview camera/light before next asset, then reset all objects.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    return {
        "name": name,
        "type": "building" if folder == BUILDINGS else ("vehicle" if folder == VEHICLES else "environment"),
        "file": os.path.relpath(glb_path, OUT).replace(os.sep, "/"),
        "blend_source": os.path.relpath(blend_source_path, OUT).replace(os.sep, "/"),
        "preview": os.path.relpath(preview_path, OUT).replace(os.sep, "/"),
        "review_sheet": review_sheet,
        "description": description,
        "visual_signature": FACILITY_VISUAL_SIGNATURES.get(name, "bespoke_" + name),
        "movement_domain": "air" if folder == VEHICLES and name == "Wraith" else ("ground" if folder == VEHICLES else "static"),
        "mesh_object_count": len(mesh_objects),
        "vertex_count": vertex_count,
        "triangle_count": triangle_count,
        "dimensions_m": dimensions_m,
        "texture_resolution_px": BASE_COLOR_RESOLUTION,
        "surface_map_resolutions_px": {
            "baseColor": BASE_COLOR_RESOLUTION,
            "roughness": DETAIL_MAP_RESOLUTION,
            "normal": DETAIL_MAP_RESOLUTION,
        },
        "surface_maps": ["baseColor", "roughness", "normal"],
        "quality_pass_version": "4.0",
        "bevel_segments": 3,
        "format": "glTF Binary",
        "units": "meters",
        "origin": "ground-centred",
    }

manifest = {
    "project": "FRONTLINE",
    "generator": "Blender Python procedural pipeline",
    "asset_style": "original industrial strategy-game kit",
    "target": "Unreal Engine Android",
    "assets": [],
}
for name, builder, description in BUILDING_GENERATORS:
    manifest["assets"].append(export_asset(name, builder, description, BUILDINGS))
for name, builder, description in VEHICLE_GENERATORS:
    manifest["assets"].append(export_asset(name, builder, description, VEHICLES))
for name, builder, description in ENVIRONMENT_GENERATORS:
    manifest["assets"].append(export_asset(name, builder, description, ENVIRONMENT))

with open(os.path.join(OUT, "asset-manifest.json"), "w", encoding="utf-8") as handle:
    json.dump(manifest, handle, indent=2, ensure_ascii=False)

print("FRONTLINE_ASSET_PIPELINE=PASS")
print("Generated assets:", len(manifest["assets"]))
print("Output:", OUT)
