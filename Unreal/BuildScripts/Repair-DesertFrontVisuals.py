#!/usr/bin/env python
"""Safely finish the Desert Front visual preview after a partial import.

This recovery script DOES NOT re-import GLBs and DOES NOT load/reopen any map.
It requires the editor to already be on DesertFront_Generated_TEST.
It reuses the existing RoadsPreview actor and creates only missing preview actors.
"""
import os
import unreal


TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
DESTINATION = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST/ImportedMeshes"

MESH_TOKENS = {
    "RoadsPreview": "SM_DesertFront_Roads",
    "RockScatterPreview": "SM_DesertFront_RockScatter",
}


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Desert Front Visual Repair] " + message)


def find_existing_mesh(token):
    asset_paths = unreal.EditorAssetLibrary.list_assets(
        DESTINATION, recursive=True, include_folder=False
    )
    matches = []
    for asset_path in asset_paths:
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if isinstance(asset, unreal.StaticMesh):
            if token.lower() in asset.get_name().lower():
                matches.append(asset)

    require(
        len(matches) == 1,
        "Expected exactly one already-imported StaticMesh matching "
        + token + "; found " + str(len(matches))
        + ". No GLBs were re-imported and no actors were changed."
    )
    return matches[0]


def find_existing_actor(label, actors):
    matches = [actor for actor in actors if actor.get_actor_label() == label]
    require(
        len(matches) <= 1,
        "Multiple actors named " + label + " already exist; refusing to duplicate or guess."
    )
    return matches[0] if matches else None


def main():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"), "Expected Unreal Engine 5.9; found " + version)

    # Do not call load_map here: preserve the current unsaved RoadsPreview actor.
    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Could not read the currently open editor world.")
    world_path = world.get_path_name()
    require(
        TARGET_MAP.lower() in world_path.lower(),
        "The currently open map is not DesertFront_Generated_TEST: " + world_path
    )

    # Resolve both existing meshes before making any actor changes.
    meshes = {
        label: find_existing_mesh(token)
        for label, token in MESH_TOKENS.items()
    }

    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    existing = {
        label: find_existing_actor(label, actors)
        for label in MESH_TOKENS
    }

    # Validate the component API before modifying either actor.
    for label, actor in existing.items():
        if actor is not None:
            require(
                hasattr(actor, "static_mesh_component"),
                "Actor " + label + " has no static_mesh_component property."
            )

    for label in MESH_TOKENS:
        actor = existing[label]
        if actor is None:
            actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
                unreal.StaticMeshActor,
                unreal.Vector(0.0, 0.0, 0.0),
                unreal.Rotator(0.0, 0.0, 0.0)
            )
            require(actor is not None, "Could not create " + label + ".")
            actor.set_actor_label(label)
        else:
            unreal.log("Reusing existing preview actor: " + label)

        component = actor.static_mesh_component
        require(component is not None, "Static mesh component is missing on " + label + ".")
        component.set_static_mesh(meshes[label])
        component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)

    saved = unreal.EditorLoadingAndSavingUtils.save_current_level()
    require(saved, "Preview actors were assigned, but saving the test map failed.")

    unreal.log("FRONTLINE_DESERT_VISUALS_REPAIR=PASS")
    unreal.log("FRONTLINE_DESERT_TEST_MAP=" + TARGET_MAP)
    unreal.log("FRONTLINE_DESERT_REUSED_OR_CREATED=RoadsPreview,RockScatterPreview")
    unreal.log("FRONTLINE_DESERT_ROADS_MESH=" + meshes["RoadsPreview"].get_path_name())
    unreal.log("FRONTLINE_DESERT_ROCKS_MESH=" + meshes["RockScatterPreview"].get_path_name())
    unreal.log("FRONTLINE_DESERT_PREVIEW_ACTORS=2")


if __name__ == "__main__":
    main()
