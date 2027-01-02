#!/usr/bin/env python
"""Apply the Desert Front road PBR material to every slot on RoadsPreview.

This is a targeted repair for the isolated DesertFront_Generated_TEST map.
It does not load maps, import meshes, change geometry/transforms, or touch the
original FRONTLINE-mainmap.
"""
import unreal


TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
ROAD_ACTOR_LABEL = "RoadsPreview"
ROAD_MATERIAL_PATH = (
    "/Game/FRONTLINE_Assets/Materials/DesertFrontPBR/"
    "M_FL_DesertFront_Road_PBR"
)


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Road Material Fix] " + message)


def main():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"),
            "Expected Unreal Engine 5.9; found " + version)

    # Read the already-open world only. Never call load_map from this script.
    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Could not read the currently open editor world.")
    world_path = world.get_path_name()
    require(
        TARGET_MAP.lower() in world_path.lower(),
        "Refusing to edit a map other than DesertFront_Generated_TEST: "
        + world_path
    )

    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    matches = [
        actor for actor in actors
        if actor.get_actor_label() == ROAD_ACTOR_LABEL
    ]
    require(
        len(matches) == 1,
        "Expected exactly one RoadsPreview actor; found " + str(len(matches))
    )

    component = matches[0].static_mesh_component
    require(component is not None, "RoadsPreview has no StaticMeshComponent.")
    require(component.static_mesh is not None,
            "RoadsPreview has no Static Mesh assigned.")

    get_num_materials = getattr(component, "get_num_materials", None)
    get_material = getattr(component, "get_material", None)
    set_material = getattr(component, "set_material", None)
    require(callable(get_num_materials),
            "StaticMeshComponent.get_num_materials is unavailable.")
    require(callable(get_material),
            "StaticMeshComponent.get_material is unavailable.")
    require(callable(set_material),
            "StaticMeshComponent.set_material is unavailable.")

    slot_count = int(get_num_materials())
    require(slot_count >= 1,
            "RoadsPreview has no material elements to repair.")

    road_material = unreal.EditorAssetLibrary.load_asset(ROAD_MATERIAL_PATH)
    require(
        road_material is not None and isinstance(road_material, unreal.Material),
        "Road PBR material was not found or is not a Material: "
        + ROAD_MATERIAL_PATH
    )
    expected_path = road_material.get_path_name()

    # Capture the previous assignments in the Output Log before changing them.
    previous = []
    for index in range(slot_count):
        current = get_material(index)
        current_name = (
            current.get_name() if current is not None else "<None>"
        )
        previous.append(str(index) + ":" + current_name)

    unreal.log("FRONTLINE_ROAD_MATERIAL_FIX_SLOTS=" + str(slot_count))
    unreal.log("FRONTLINE_ROAD_MATERIAL_FIX_BEFORE=" + ",".join(previous))

    # Assign the same desert-road PBR surface to every material element.
    for index in range(slot_count):
        set_material(index, road_material)

    # Verify every slot before saving the test map.
    assigned = []
    for index in range(slot_count):
        current = get_material(index)
        require(
            current is not None and current.get_path_name() == expected_path,
            "Material verification failed on Element " + str(index)
        )
        assigned.append(str(index) + ":" + current.get_name())

    require(
        unreal.EditorLoadingAndSavingUtils.save_current_level(),
        "Material slots were updated, but saving the test map failed."
    )

    unreal.log("FRONTLINE_ROAD_MATERIAL_FIX=PASS")
    unreal.log("FRONTLINE_ROAD_MATERIAL_FIX_AFTER=" + ",".join(assigned))
    unreal.log("FRONTLINE_ROAD_MATERIAL_FIX_MAP=" + TARGET_MAP)
    unreal.log("Only RoadsPreview material slots were changed; mesh geometry and transforms were not changed.")
    unreal.log("Original FRONTLINE-mainmap.umap was not opened or modified.")


if __name__ == "__main__":
    main()
