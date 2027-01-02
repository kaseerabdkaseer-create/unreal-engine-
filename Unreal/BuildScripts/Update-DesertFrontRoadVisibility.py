#!/usr/bin/env python
"""Update only the Desert Front road mesh and road albedo in the isolated UE 5.9 test map.

Requires the refreshed generator artifact in Unreal/BuildArtifacts/DesertFront/.
The script never loads another map and refuses to run outside DesertFront_Generated_TEST.
"""
import json
import os

import unreal


PROJECT_DIR = unreal.Paths.project_dir()
ARTIFACT_DIR = os.path.join(PROJECT_DIR, "BuildArtifacts", "DesertFront")
PBR_DIR = os.path.join(ARTIFACT_DIR, "PBR")
MAP_MANIFEST = os.path.join(ARTIFACT_DIR, "desert-front-manifest.json")
PBR_MANIFEST = os.path.join(PBR_DIR, "pbr-manifest.json")

TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
MESH_DIR = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST/ImportedMeshes"
TEXTURE_DIR = "/Game/FRONTLINE_Assets/Materials/DesertFrontPBR/Textures"
ROAD_MESH_PATH = MESH_DIR + "/SM_DesertFront_Roads"
ROAD_MATERIAL_PATH = "/Game/FRONTLINE_Assets/Materials/DesertFrontPBR/M_FL_DesertFront_Road_PBR"

EXPECTED_WIDTHS_M = (20.0, 18.0, 18.0)


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Road Visibility] " + message)


def validate_open_map():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"), "Expected Unreal Engine 5.9; found " + version)

    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Could not read the currently open editor world.")
    world_path = world.get_path_name()
    require(
        TARGET_MAP.lower() in world_path.lower(),
        "Refusing to edit a map other than DesertFront_Generated_TEST: " + world_path
    )

    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    labels = [actor.get_actor_label() for actor in actors]
    required_labels = (
        "DesertFront_Generated_Landscape",
        "RoadsPreview",
        "RockScatterPreview",
    )
    for label in required_labels:
        require(labels.count(label) == 1, "Expected exactly one actor named " + label)
    require(len(actors) == 3, "Expected exactly three preview actors; found " + str(len(actors)))
    return next(actor for actor in actors if actor.get_actor_label() == "RoadsPreview")


def read_manifests():
    require(os.path.isfile(MAP_MANIFEST), "Missing refreshed map manifest: " + MAP_MANIFEST)
    require(os.path.isfile(PBR_MANIFEST), "Missing PBR manifest: " + PBR_MANIFEST)
    with open(MAP_MANIFEST, "r", encoding="utf-8") as handle:
        map_manifest = json.load(handle)
    with open(PBR_MANIFEST, "r", encoding="utf-8") as handle:
        pbr_manifest = json.load(handle)

    require(map_manifest.get("project") == "FRONTLINE", "Unexpected map manifest project.")
    require(map_manifest.get("generator_version") == "1.2.5",
            "Expected refreshed road generator version 1.2.5.")
    geometry = map_manifest.get("road_geometry", {})
    widths = geometry.get("corridor_widths_m")
    require(widths == list(EXPECTED_WIDTHS_M),
            "Unexpected road widths in artifact manifest: " + repr(widths))
    require(pbr_manifest.get("project") == "FRONTLINE", "Unexpected PBR manifest project.")
    require(pbr_manifest.get("texture_size") == 1024, "Expected 1024x1024 PBR maps.")
    require("Road_BaseColor" in pbr_manifest.get("files", {}),
            "PBR manifest is missing Road_BaseColor.")
    return map_manifest, pbr_manifest


def import_replacement(source_path, destination_path, expected_asset_path, asset_label):
    require(os.path.isfile(source_path), "Missing source file for " + asset_label + ": " + source_path)

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source_path)
    task.set_editor_property("destination_path", destination_path)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", True)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported_paths = task.get_editor_property("imported_object_paths")
    asset = unreal.EditorAssetLibrary.load_asset(expected_asset_path)
    require(asset is not None,
            "Could not load replaced " + asset_label + " at " + expected_asset_path
            + "; imported paths=" + repr(imported_paths))
    return asset


def main():
    road_actor = validate_open_map()
    map_manifest, pbr_manifest = read_manifests()

    road_texture_filename = pbr_manifest["files"]["Road_BaseColor"]
    road_texture_source = os.path.join(PBR_DIR, road_texture_filename)
    road_texture_asset_name = os.path.splitext(road_texture_filename)[0]
    road_texture_asset_path = TEXTURE_DIR + "/" + road_texture_asset_name

    # Reimport the stronger road albedo into the same texture asset referenced by the PBR material.
    road_texture = import_replacement(
        road_texture_source, TEXTURE_DIR, road_texture_asset_path, "road BaseColor texture"
    )
    require(isinstance(road_texture, unreal.Texture), "Imported road BaseColor is not a Texture.")
    road_texture.set_editor_property("srgb", True)
    road_texture.set_editor_property(
        "compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT
    )
    require(
        unreal.EditorAssetLibrary.save_loaded_asset(road_texture, False),
        "Could not save refreshed road BaseColor texture."
    )

    # Reimport only the road GLB. The existing RoadsPreview actor is retained.
    road_mesh_source = os.path.join(ARTIFACT_DIR, "SM_DesertFront_Roads.glb")
    road_mesh = import_replacement(
        road_mesh_source, MESH_DIR, ROAD_MESH_PATH, "road StaticMesh"
    )
    require(isinstance(road_mesh, unreal.StaticMesh), "Imported road asset is not a StaticMesh.")

    component = road_actor.static_mesh_component
    require(component is not None, "RoadsPreview has no StaticMeshComponent.")
    component.set_static_mesh(road_mesh)
    component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

    road_material = unreal.EditorAssetLibrary.load_asset(ROAD_MATERIAL_PATH)
    require(isinstance(road_material, unreal.Material),
            "Could not load the existing Desert Front PBR road material.")

    slot_count = component.get_num_materials()
    require(slot_count > 0, "Road StaticMesh has no material slots.")
    for slot_index in range(slot_count):
        component.set_material(slot_index, road_material)
    for slot_index in range(slot_count):
        assigned = component.get_material(slot_index)
        require(
            assigned is not None and assigned.get_path_name() == ROAD_MATERIAL_PATH,
            "Road material verification failed at slot " + str(slot_index)
        )

    require(
        unreal.EditorAssetLibrary.save_loaded_asset(road_mesh, False),
        "Could not save refreshed road StaticMesh."
    )
    require(
        unreal.EditorLoadingAndSavingUtils.save_current_level(),
        "Could not save DesertFront_Generated_TEST after road visibility update."
    )

    widths_text = ",".join(str(value) for value in map_manifest["road_geometry"]["corridor_widths_m"])
    unreal.log("FRONTLINE_ROAD_VISIBILITY_FIX=PASS")
    unreal.log("FRONTLINE_ROAD_VISIBILITY_WIDTHS_M=" + widths_text)
    unreal.log("FRONTLINE_ROAD_VISIBILITY_MATERIAL_SLOTS=" + str(slot_count))
    unreal.log("FRONTLINE_ROAD_VISIBILITY_ACTOR=RoadsPreview")
    unreal.log("FRONTLINE_ROAD_VISIBILITY_MAP=" + TARGET_MAP)
    unreal.log("Only the RoadsPreview mesh and its BaseColor/material assignment were updated.")
    unreal.log("Original FRONTLINE-mainmap.umap was not opened or modified.")


if __name__ == "__main__":
    main()
