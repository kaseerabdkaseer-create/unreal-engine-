#!/usr/bin/env python
"""Import the generated GLBs into the isolated DesertFront test map using UE Interchange.

Requires Import-DesertFrontLandscape.py to have created and saved the dedicated test map.
This script never loads or modifies FRONTLINE-mainmap.umap.
"""
import os

import unreal


PROJECT_DIR = unreal.Paths.project_dir()
ARTIFACT_DIR = os.path.join(PROJECT_DIR, "BuildArtifacts", "DesertFront")
TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
DESTINATION = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST/ImportedMeshes"

GLB_ASSETS = (
    ("SM_DesertFront_Terrain.glb", "TerrainReference", False),
    ("SM_DesertFront_Roads.glb", "RoadsPreview", True),
    ("SM_DesertFront_RockScatter.glb", "RockScatterPreview", True),
)


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Desert Front Visuals] " + message)


def import_glb(asset_filename):
    source_path = os.path.join(ARTIFACT_DIR, asset_filename)
    require(os.path.isfile(source_path), "Missing GLB source: " + source_path)

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source_path)
    task.set_editor_property("destination_path", DESTINATION)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", False)

    tools = unreal.AssetToolsHelpers.get_asset_tools()
    tools.import_asset_tasks([task])

    imported_paths = task.get_editor_property("imported_object_paths")
    require(bool(imported_paths), "Interchange did not return imported objects for " + asset_filename)

    static_meshes = []
    for object_path in imported_paths:
        asset = unreal.EditorAssetLibrary.load_asset(object_path)
        if isinstance(asset, unreal.StaticMesh):
            static_meshes.append(asset)

    require(bool(static_meshes), "No StaticMesh was imported from " + asset_filename)
    return static_meshes[0]


def main():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"), "This importer is intended for Unreal Engine 5.9; found " + version)
    require(unreal.EditorAssetLibrary.does_asset_exist(TARGET_MAP),
            "The dedicated Landscape test map does not exist. Run Import-DesertFrontLandscape.py first.")

    # GLB import is routed through Interchange, already enabled in FRONTLINE.uproject.
    require(hasattr(unreal, "AssetImportTask"), "AssetImportTask Python API is unavailable")
    require(hasattr(unreal, "AssetToolsHelpers"), "AssetToolsHelpers Python API is unavailable")
    require(hasattr(unreal, "StaticMeshActor"), "StaticMeshActor Python API is unavailable")

    loaded_world = unreal.EditorLoadingAndSavingUtils.load_map(TARGET_MAP)
    require(loaded_world is not None, "Could not load the dedicated DesertFront test map")

    existing_labels = {
        actor.get_actor_label()
        for actor in unreal.EditorLevelLibrary.get_all_level_actors()
    }
    for _, label, should_spawn in GLB_ASSETS:
        if should_spawn:
            require(label not in existing_labels, "Preview actor already exists; refusing to duplicate: " + label)

    imported = {}
    for filename, key, should_spawn in GLB_ASSETS:
        imported[key] = import_glb(filename)

    # The Landscape is the runtime terrain surface. The terrain GLB is imported as a reference only.
    spawned = []
    for key in ("RoadsPreview", "RockScatterPreview"):
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.StaticMeshActor,
            unreal.Vector(0.0, 0.0, 0.0),
            unreal.Rotator(0.0, 0.0, 0.0)
        )
        require(actor is not None, "Could not spawn preview actor: " + key)
        actor.set_actor_label(key)
        component = actor.get_static_mesh_component()
        component.set_static_mesh(imported[key])
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        spawned.append(actor)

    saved = unreal.EditorLoadingAndSavingUtils.save_current_level()
    require(saved, "Preview meshes imported but the dedicated test map could not be saved")

    unreal.log("FRONTLINE_DESERT_GLTF_INTERCHANGE_IMPORT=PASS")
    unreal.log("FRONTLINE_DESERT_TEST_MAP=" + TARGET_MAP)
    unreal.log("FRONTLINE_DESERT_IMPORTED_TERRAIN_REFERENCE=" + imported["TerrainReference"].get_path_name())
    unreal.log("FRONTLINE_DESERT_IMPORTED_ROADS=" + imported["RoadsPreview"].get_path_name())
    unreal.log("FRONTLINE_DESERT_IMPORTED_ROCKS=" + imported["RockScatterPreview"].get_path_name())
    unreal.log("FRONTLINE_DESERT_PREVIEW_ACTORS=%d" % len(spawned))
    unreal.log("Preview actors have collision disabled until gameplay/navigation integration.")


if __name__ == "__main__":
    main()
