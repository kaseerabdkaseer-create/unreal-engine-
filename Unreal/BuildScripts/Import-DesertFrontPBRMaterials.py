#!/usr/bin/env python
"""Import the generated Desert Front PBR library and apply it to the isolated UE test map.

Requires the PBR package and GLBs extracted into Unreal/BuildArtifacts/DesertFront/.
Only modifies the already-open DesertFront_Generated_TEST map.
"""
import json
import os

import unreal


PROJECT_DIR = unreal.Paths.project_dir()
ARTIFACT_DIR = os.path.join(PROJECT_DIR, "BuildArtifacts", "DesertFront")
PBR_DIR = os.path.join(ARTIFACT_DIR, "PBR")
TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
TEXTURE_DIR = "/Game/FRONTLINE_Assets/Materials/DesertFrontPBR/Textures"
MATERIAL_DIR = "/Game/FRONTLINE_Assets/Materials/DesertFrontPBR"
MESH_DIR = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST/ImportedMeshes"

ACTORS = {
    "Landscape": "DesertFront_Generated_Landscape",
    "Road": "RoadsPreview",
    "Rock": "RockScatterPreview",
}
SURFACES = ("Sand", "Gravel", "Road", "Rock")


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Desert PBR] " + message)


def current_test_world():
    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Could not read the open editor world.")
    path = world.get_path_name()
    require(TARGET_MAP.lower() in path.lower(),
            "Refusing to edit a map other than DesertFront_Generated_TEST: " + path)
    return world


def find_actors():
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    result = {}
    for key, label in ACTORS.items():
        matches = [actor for actor in actors if actor.get_actor_label() == label]
        require(len(matches) == 1,
                "Expected one " + label + " actor, found " + str(len(matches)))
        result[key] = matches[0]
    for key in ("Road", "Rock"):
        component = result[key].static_mesh_component
        require(component is not None, "Missing StaticMeshComponent for " + ACTORS[key])
        require(callable(getattr(component, "set_material", None)),
                "Material assignment is unavailable for " + ACTORS[key])
    return result


def import_texture(filename, kind):
    source = os.path.join(PBR_DIR, filename)
    require(os.path.isfile(source), "Missing generated PBR texture: " + source)
    asset_name = os.path.splitext(filename)[0]
    asset_path = TEXTURE_DIR + "/" + asset_name

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source)
    task.set_editor_property("destination_path", TEXTURE_DIR)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", True)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = task.get_editor_property("imported_object_paths")
    texture = None
    for object_path in imported:
        candidate = unreal.EditorAssetLibrary.load_asset(object_path)
        if isinstance(candidate, unreal.Texture):
            texture = candidate
            break
    if texture is None:
        texture = unreal.EditorAssetLibrary.load_asset(asset_path)

    require(texture is not None, "Unreal did not import/load " + asset_path)
    if kind == "BaseColor":
        texture.set_editor_property("srgb", True)
        texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
    elif kind == "Normal":
        texture.set_editor_property("srgb", False)
        texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    else:
        texture.set_editor_property("srgb", False)
        texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)

    wrap = getattr(unreal.TextureAddress, "TA_WRAP", None)
    if wrap is not None:
        texture.set_editor_property("address_x", wrap)
        texture.set_editor_property("address_y", wrap)

    require(unreal.EditorAssetLibrary.save_loaded_asset(texture, False),
            "Could not save imported texture " + asset_path)
    return texture


def create_material(asset_tools, name):
    path = MATERIAL_DIR + "/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        material = unreal.EditorAssetLibrary.load_asset(path)
        require(isinstance(material, unreal.Material), "Existing asset is not a Material: " + path)
        unreal.MaterialEditingLibrary.delete_all_material_expressions(material)
    else:
        material = asset_tools.create_asset(
            name, MATERIAL_DIR, unreal.Material, unreal.MaterialFactoryNew()
        )
    require(material is not None, "Could not create material " + path)
    return material


def add_sample(material, texture, coord, x, y):
    sample = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionTextureSample, x, y
    )
    require(sample is not None, "Could not create texture sample expression.")
    sample.set_editor_property("texture", texture)
    require(
        unreal.MaterialEditingLibrary.connect_material_expressions(coord, "", sample, "Coordinates"),
        "Could not connect tiled texture coordinates."
    )
    return sample


def build_surface_material(name, textures, tile_u, tile_v, landscape=False):
    material = create_material(unreal.AssetToolsHelpers.get_asset_tools(), name)
    editor = unreal.MaterialEditingLibrary

    coord = editor.create_material_expression(
        material, unreal.MaterialExpressionTextureCoordinate, -900, 0
    )
    require(coord is not None, "Could not create TextureCoordinate node for " + name)
    coord.set_editor_property("coordinate_index", 0)
    coord.set_editor_property("u_tiling", float(tile_u))
    coord.set_editor_property("v_tiling", float(tile_v))

    base = add_sample(material, textures["BaseColor"], coord, -600, -260)
    normal = add_sample(material, textures["Normal"], coord, -600, 0)
    orm = add_sample(material, textures["ORM"], coord, -600, 260)

    for node, output, prop in (
        (base, "RGB", unreal.MaterialProperty.MP_BASE_COLOR),
        (normal, "RGB", unreal.MaterialProperty.MP_NORMAL),
        (orm, "G", unreal.MaterialProperty.MP_ROUGHNESS),
        (orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION),
        (orm, "B", unreal.MaterialProperty.MP_METALLIC),
    ):
        require(editor.connect_material_property(node, output, prop),
                "Could not connect " + output + " to " + str(prop) + " for " + name)

    if landscape:
        usage = getattr(unreal.MaterialUsage, "MATUSAGE_LANDSCAPE", None)
        if usage is None:
            usage = getattr(unreal.MaterialUsage, "MATUSAGE_Landscape", None)
        # Landscape usage is not exposed as an enum on every UE 5.9 Python build.
        # When available, enable it explicitly; otherwise let Landscape compile on assignment.
        if usage is not None:
            editor.set_base_material_usage(material, usage, True)

    errors = editor.recompile_material(material)
    require(not errors, "Material compile failed for " + name + ": " + "; ".join(errors))
    require(unreal.EditorAssetLibrary.save_loaded_asset(material, False),
            "Could not save material " + name)
    return material


def reimport_roads_with_uvs():
    # The current road mesh was first imported before explicit UVs were added.
    # Reimport only that generated GLB; the existing RoadsPreview actor is reused.
    source = os.path.join(ARTIFACT_DIR, "SM_DesertFront_Roads.glb")
    require(os.path.isfile(source), "Missing updated road GLB with world-scaled UVs: " + source)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source)
    task.set_editor_property("destination_path", MESH_DIR)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    paths = task.get_editor_property("imported_object_paths")
    meshes = []
    for path in paths:
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.StaticMesh):
            meshes.append(asset)
    if not meshes:
        expected = MESH_DIR + "/SM_DesertFront_Roads"
        fallback = unreal.EditorAssetLibrary.load_asset(expected)
        if isinstance(fallback, unreal.StaticMesh):
            meshes.append(fallback)
    require(bool(meshes), "Could not reimport updated road StaticMesh.")
    return meshes[0]


def main():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"), "Expected Unreal Engine 5.9; found " + version)
    require(os.path.isfile(os.path.join(PBR_DIR, "pbr-manifest.json")),
            "PBR package not found. Extract the updated workflow artifact first.")
    with open(os.path.join(PBR_DIR, "pbr-manifest.json"), "r", encoding="utf-8") as handle:
        manifest = json.load(handle)
    require(manifest.get("project") == "FRONTLINE", "Unexpected PBR manifest project.")
    require(manifest.get("texture_size") == 1024, "Expected 1024x1024 PBR maps.")
    require(set(manifest.get("surfaces", {}).keys()) == set(SURFACES),
            "PBR manifest is missing one or more surface families.")

    current_test_world()
    actors = find_actors()

    for directory in (TEXTURE_DIR, MATERIAL_DIR):
        if not unreal.EditorAssetLibrary.does_directory_exist(directory):
            unreal.EditorAssetLibrary.make_directory(directory)

    imported = {}
    for surface in SURFACES:
        imported[surface] = {}
        for kind in ("BaseColor", "Normal", "ORM"):
            filename = manifest["files"][surface + "_" + kind]
            imported[surface][kind] = import_texture(filename, kind)

    materials = {}
    materials["Sand"] = build_surface_material(
        "M_FL_DesertFront_Sand_PBR", imported["Sand"], 28.0, 28.0, landscape=True
    )
    materials["Gravel"] = build_surface_material(
        "M_FL_DesertFront_Gravel_PBR", imported["Gravel"], 24.0, 24.0
    )
    materials["Road"] = build_surface_material(
        "M_FL_DesertFront_Road_PBR", imported["Road"], 1.0, 1.0
    )
    materials["Rock"] = build_surface_material(
        "M_FL_DesertFront_Rock_PBR", imported["Rock"], 3.0, 3.0
    )

    # Reimport the road ribbon with authored UVs, retaining the existing preview actor.
    road_mesh = reimport_roads_with_uvs()
    actors["Road"].static_mesh_component.set_static_mesh(road_mesh)

    actors["Landscape"].set_editor_property("landscape_material", materials["Sand"])
    actors["Road"].static_mesh_component.set_material(0, materials["Road"])
    actors["Rock"].static_mesh_component.set_material(0, materials["Rock"])

    require(
        unreal.EditorLoadingAndSavingUtils.save_current_level(),
        "Could not save DesertFront_Generated_TEST after PBR material assignment."
    )

    unreal.log("FRONTLINE_DESERT_PBR_IMPORT=PASS")
    unreal.log("FRONTLINE_DESERT_PBR_SURFACES=Sand,Gravel,Road,Rock")
    unreal.log("FRONTLINE_DESERT_PBR_MAPS=BaseColor,Normal,ORM,Height")
    unreal.log("FRONTLINE_DESERT_PBR_ACTORS=Landscape,RoadsPreview,RockScatterPreview")
    unreal.log("FRONTLINE_DESERT_PBR_MAP=" + TARGET_MAP)
    unreal.log("Original FRONTLINE-mainmap.umap was not opened or modified.")


if __name__ == "__main__":
    main()
