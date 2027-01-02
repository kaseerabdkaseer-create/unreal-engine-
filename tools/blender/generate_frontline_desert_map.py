#!/usr/bin/env python3
"""Generate a deterministic, editor-importable Desert Front terrain GLB with Blender."""
import argparse
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from frontline_desert_map_math import terrain_height_m, write_heightmap_png, landscape_layout_for_resolution

GENERATOR_VERSION = "1.1.0"
BASES = ((-0.322, -0.322), (0.322, 0.322))
RESOURCE_ZONES = ((0.0, 0.0), (-0.184, -0.184), (0.184, 0.184))
ROAD_PATHS = (
    # Central basin service road bends south of the central Alloy field.
    ((-0.322, -0.322), (-0.20, -0.25), (-0.08, -0.13), (0.10, -0.08), (0.22, 0.10), (0.322, 0.322)),
    # Ridge approach follows the north-west shoulder and returns to the enemy base.
    ((-0.322, -0.322), (-0.52, -0.12), (-0.58, 0.20), (-0.30, 0.54), (0.05, 0.52), (0.322, 0.322)),
    # Industrial/service approach follows the south-east shelf.
    ((-0.322, -0.322), (-0.08, -0.52), (0.26, -0.58), (0.54, -0.30), (0.50, 0.05), (0.322, 0.322)),
)


def parse_args():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--size-m", type=float, required=True,
                        help="Measured playable width/depth in metres. Must be selected explicitly.")
    parser.add_argument("--seed", type=int, default=41027)
    parser.add_argument("--resolution", type=int, default=505)
    values = parser.parse_args(args)
    if not 200.0 <= values.size_m <= 1200.0:
        parser.error("--size-m must be between 200 and 1200 metres")
    try:
        landscape_layout_for_resolution(values.resolution)
    except ValueError as exc:
        parser.error(str(exc))
    return values


def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    return mat


def smooth_distance_to_path(px, py, path):
    best = float("inf")
    for a, b in zip(path, path[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = dx * dx + dy * dy
        t = 0.0 if length <= 1e-12 else max(0.0, min(1.0, ((px-a[0])*dx+(py-a[1])*dy)/length))
        best = min(best, math.hypot(px-(a[0]+t*dx), py-(a[1]+t*dy)))
    return best


def build_height_rows(seed, resolution):
    rows = []
    for iy in range(resolution):
        ny = -1.0 + 2.0 * iy / (resolution - 1)
        rows.append([
            terrain_height_m(-1.0 + 2.0 * ix / (resolution - 1), ny, seed)
            for ix in range(resolution)
        ])
    return rows


def build_terrain(size_m, seed, resolution, height_rows):
    vertices, faces = [], []
    half = size_m * 0.5
    for iy, row in enumerate(height_rows):
        ny = -1.0 + 2.0 * iy / (resolution - 1)
        for ix, z in enumerate(row):
            nx = -1.0 + 2.0 * ix / (resolution - 1)
            vertices.append((nx * half, ny * half, z))
    for iy in range(resolution - 1):
        for ix in range(resolution - 1):
            a = iy * resolution + ix
            faces.append((a, a + 1, a + resolution + 1, a + resolution))
    mesh = bpy.data.meshes.new("DesertFront_TerrainMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material("FL_Desert_Sand", (0.52, 0.43, 0.29), 0.92))
    mesh.materials.append(material("FL_Desert_Gravel", (0.34, 0.31, 0.25), 0.88))
    mesh.materials.append(material("FL_Desert_Rock", (0.29, 0.28, 0.25), 0.94))
    mesh.update()
    obj = bpy.data.objects.new("SM_DesertFront_Terrain", mesh)
    bpy.context.collection.objects.link(obj)
    for polygon in mesh.polygons:
        center = polygon.center
        slope = polygon.normal.z
        normalized_height = center.z
        if slope < 0.91 or normalized_height > 3.2:
            polygon.material_index = 2
        elif slope < 0.975 or normalized_height < -0.7:
            polygon.material_index = 1
        else:
            polygon.material_index = 0
    return obj


def add_road_ribbon(name, path, size_m, seed, width_m=11.0):
    half = size_m * 0.5
    vertices, faces = [], []
    for index, (nx, ny) in enumerate(path):
        before = path[max(0, index - 1)]
        after = path[min(len(path) - 1, index + 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        length = math.hypot(dx, dy) or 1.0
        px, py = -dy / length, dx / length
        for side in (-1.0, 1.0):
            x = nx * half + px * width_m * 0.5 * side
            y = ny * half + py * width_m * 0.5 * side
            z = terrain_height_m(nx + px * width_m / size_m * side, ny + py * width_m / size_m * side, seed) + 0.08
            vertices.append((x, y, z))
    for index in range(len(path) - 1):
        a = index * 2
        faces.append((a, a + 1, a + 3, a + 2))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material("FL_Faded_Service_Road", (0.22, 0.21, 0.19), 0.96))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def add_rock_scatter(size_m, seed, count):
    rng = random.Random(seed ^ 0x5A17)
    mesh_objects = []
    rock_material = material("FL_Desert_RockScatter", (0.30, 0.28, 0.24), 0.96)
    half = size_m * 0.5

    # Seeded jittered grid gives deliberate minimum spacing without a visible square pattern.
    grid_side = max(18, int(math.sqrt(count) * 1.8))
    cell = 1.88 / grid_side
    candidates = []
    for gy in range(grid_side):
        for gx in range(grid_side):
            nx = -0.94 + (gx + 0.5 + rng.uniform(-0.22, 0.22)) * cell
            ny = -0.94 + (gy + 0.5 + rng.uniform(-0.22, 0.22)) * cell
            candidates.append((nx, ny))
    rng.shuffle(candidates)

    for index, (nx, ny) in enumerate(candidates):
        if len(mesh_objects) >= count:
            break
        if any(math.hypot(nx - bx, ny - by) < 0.13 for bx, by in BASES):
            continue
        if any(math.hypot(nx - rx, ny - ry) < 0.075 for rx, ry in RESOURCE_ZONES):
            continue
        if any(smooth_distance_to_path(nx, ny, path) < 0.055 for path in ROAD_PATHS):
            continue
        if math.hypot(nx, ny) < 0.14:
            continue
        z = terrain_height_m(nx, ny, seed)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(nx * half, ny * half, z + 0.8))
        rock = bpy.context.object
        rock.name = "DesertFront_Rock_%03d" % len(mesh_objects)
        rock.scale = (rng.uniform(1.2, 4.5), rng.uniform(1.0, 3.7), rng.uniform(0.7, 2.8))
        rock.rotation_euler[2] = rng.uniform(0.0, math.tau)
        rock.data.materials.append(rock_material)
        mesh_objects.append(rock)
    if not mesh_objects:
        return None, 0
    bpy.ops.object.select_all(action="DESELECT")
    for obj in mesh_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objects[0]
    bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = "SM_DesertFront_RockScatter"
    return joined, len(mesh_objects)


def export_selected(objects, filepath):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=True,
                              export_apply=True, export_materials="EXPORT", export_yup=True)



def render_overview_preview(output_path, size_m):
    """Render a lightweight top-down visual QA image; camera/lights are not exported."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1280
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.render.filepath = output_path
    scene.render.image_settings.compression = 18
    scene.view_settings.view_transform = "AgX"

    world = scene.world or bpy.data.worlds.new("DesertFront_Preview_World")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.12, 0.15, 0.18, 1.0)
    background.inputs["Strength"].default_value = 0.35

    camera_data = bpy.data.cameras.new("DesertFront_Overview_Camera")
    camera = bpy.data.objects.new("DesertFront_Overview_Camera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (0.0, 0.0, size_m * 1.25)
    camera.rotation_euler = (0.0, 0.0, 0.0)
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = size_m * 1.08
    scene.camera = camera

    sun_data = bpy.data.lights.new("DesertFront_Overview_Sun", type="SUN")
    sun = bpy.data.objects.new("DesertFront_Overview_Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(24.0), math.radians(-18.0), math.radians(-28.0))
    sun_data.energy = 3.0
    sun_data.angle = math.radians(18.0)

    scene.render.image_settings.color_mode = "RGB"
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)


def main():
    args = parse_args()
    output = os.path.abspath(args.output)
    os.makedirs(output, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    components_per_axis, sections_per_component, quads_per_section = landscape_layout_for_resolution(args.resolution)
    height_rows = build_height_rows(args.seed, args.resolution)
    heightmap_path = os.path.join(output, "HF_DesertFront_Heightmap_16bit.png")
    height_min_m, height_max_m = write_heightmap_png(height_rows, heightmap_path)
    terrain = build_terrain(args.size_m, args.seed, args.resolution, height_rows)
    roads = [
        add_road_ribbon("SM_DesertFront_Route_%02d" % (i + 1), path, args.size_m, args.seed,
                        width_m=13.0 if i == 1 else 10.0)
        for i, path in enumerate(ROAD_PATHS)
    ]
    road_mesh = roads[0]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in roads:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = road_mesh
    bpy.ops.object.join()
    road_mesh = bpy.context.object
    road_mesh.name = "SM_DesertFront_Roads"
    rock_mesh, rock_count = add_rock_scatter(args.size_m, args.seed, max(120, int(args.size_m * 0.32)))

    terrain_path = os.path.join(output, "SM_DesertFront_Terrain.glb")
    roads_path = os.path.join(output, "SM_DesertFront_Roads.glb")
    rocks_path = os.path.join(output, "SM_DesertFront_RockScatter.glb")
    export_selected([terrain], terrain_path)
    export_selected([road_mesh], roads_path)
    if rock_mesh:
        export_selected([rock_mesh], rocks_path)

    preview_path = os.path.join(output, "DesertFront_Overview_Preview.png")
    render_overview_preview(preview_path, args.size_m)

    manifest = {
        "project": "FRONTLINE",
        "map": "Desert Front",
        "generator": "FRONTLINE deterministic Blender terrain generator",
        "generator_version": GENERATOR_VERSION,
        "seed": args.seed,
        "independent_seeds": {
            "elevation": args.seed,
            "surface_detail": args.seed + 7919,
            "rock_scatter": args.seed ^ 0x5A17
        },
        "size_m": args.size_m,
        "resolution": args.resolution,
        "landscape_layout": {
            "components_per_axis": components_per_axis,
            "sections_per_component": sections_per_component,
            "quads_per_section": quads_per_section,
            "total_components": components_per_axis * components_per_axis,
            "verified_vertex_resolution": components_per_axis * sections_per_component * quads_per_section + 1
        },
        "terrain_vertices": args.resolution * args.resolution,
        "terrain_triangles": 2 * (args.resolution - 1) * (args.resolution - 1),
        "heightmap": {
            "file": os.path.basename(heightmap_path),
            "bit_depth": 16,
            "width": args.resolution,
            "height": args.resolution,
            "minimum_elevation_m": height_min_m,
            "maximum_elevation_m": height_max_m,
            "recommended_landscape_scale_cm": [
                args.size_m * 100.0 / (args.resolution - 1),
                args.size_m * 100.0 / (args.resolution - 1),
                (height_max_m - height_min_m) * 100.0 / 512.0
            ],
            "recommended_actor_z_m": (height_min_m + height_max_m) * 0.5,
            "coordinate_convention": "PNG row 0 is north edge; columns increase west-to-east; center is normalized (0,0)"
        },
        "base_markers_normalized": BASES,
        "resource_zones_normalized": RESOURCE_ZONES,
        "route_count": len(ROAD_PATHS),
        "rock_instances": rock_count,
        "preview": {
            "file": os.path.basename(preview_path),
            "width": 1280,
            "height": 1280,
            "camera": "orthographic top-down visual QA render"
        },
        "assets": {
            "terrain": os.path.basename(terrain_path),
            "roads": os.path.basename(roads_path),
            "rock_scatter": os.path.basename(rocks_path) if rock_mesh else None
        },
        "units": "metres",
        "notes": "Terrain and scenery only. Gameplay actors and authored marker positions remain owned by the Unreal map/gameplay integration."
    }
    with open(os.path.join(output, "desert-front-manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
    print("FRONTLINE_DESERT_MAP_GENERATION=PASS")
    print("FRONTLINE_DESERT_MAP_HEIGHTMAP=" + heightmap_path)
    print("FRONTLINE_DESERT_MAP_PREVIEW=" + preview_path)
    print("FRONTLINE_DESERT_MAP_TERRAIN=" + terrain_path)
    print("FRONTLINE_DESERT_MAP_ROADS=" + roads_path)
    if rock_mesh:
        print("FRONTLINE_DESERT_MAP_ROCKS=" + rocks_path)
    print("FRONTLINE_DESERT_MAP_SEED=" + str(args.seed))


if __name__ == "__main__":
    main()
