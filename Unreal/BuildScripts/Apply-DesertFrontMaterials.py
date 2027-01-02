#!/usr/bin/env python
"""Apply a first-pass desert color palette to the isolated Desert Front test map.

Creates/rebuilds only three project materials under /Game/FRONTLINE_Assets/Materials/DesertFront.
Assigns them to the already-existing Landscape, RoadsPreview and RockScatterPreview actors.
Does not import meshes, move actors, change lighting, or open/modify FRONTLINE-mainmap.
"""
import unreal


TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
MATERIAL_DIR = "/Game/FRONTLINE_Assets/Materials/DesertFront"

MATERIAL_SPECS = {
    "Sand": {
        "name": "M_FL_DesertFront_Sand_Base",
        "color": (0.52, 0.43, 0.29),
        "roughness": 0.94,
    },
    "Road": {
        "name": "M_FL_DesertFront_Road_Dust",
        "color": (0.25, 0.21, 0.16),
        "roughness": 0.97,
    },
    "Rock": {
        "name": "M_FL_DesertFront_Rock_Stone",
        "color": (0.31, 0.28, 0.23),
        "roughness": 0.96,
    },
}

ACTOR_LABELS = {
    "Landscape": "DesertFront_Generated_Landscape",
    "Road": "RoadsPreview",
    "Rock": "RockScatterPreview",
}


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Desert Materials] " + message)


def get_current_test_map():
    world = unreal.EditorLevelLibrary.get_editor_world()
    require(world is not None, "Could not read the currently open editor world.")
    world_path = world.get_path_name()
    require(
        TARGET_MAP.lower() in world_path.lower(),
        "Open map is not DesertFront_Generated_TEST: " + world_path
    )
    return world


def collect_target_actors():
    actors = unreal.EditorLevelLibrary.get_all_level_actors()
    found = {}
    for key, label in ACTOR_LABELS.items():
        matches = [actor for actor in actors if actor.get_actor_label() == label]
        require(
            len(matches) == 1,
            "Expected exactly one actor named " + label + "; found " + str(len(matches))
        )
        found[key] = matches[0]

    require(
        hasattr(found["Landscape"], "set_editor_property"),
        "Landscape actor does not expose editable material properties."
    )
    for key in ("Road", "Rock"):
        actor = found[key]
        require(
            hasattr(actor, "static_mesh_component"),
            "Missing static_mesh_component on " + ACTOR_LABELS[key]
        )
        component = actor.static_mesh_component
        require(component is not None and callable(getattr(component, "set_material", None)),
                "Static mesh material assignment API is unavailable for " + ACTOR_LABELS[key])
    return found


def create_or_rebuild_material(asset_tools, spec):
    asset_name = spec["name"]
    asset_path = MATERIAL_DIR + "/" + asset_name

    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        material = unreal.EditorAssetLibrary.load_asset(asset_path)
        require(isinstance(material, unreal.Material),
                "Existing asset is not a Material: " + asset_path)
        # Rebuild only this script-owned material, making reruns safe after partial execution.
        unreal.MaterialEditingLibrary.delete_all_material_expressions(material)
    else:
        material = asset_tools.create_asset(
            asset_name,
            MATERIAL_DIR,
            unreal.Material,
            unreal.MaterialFactoryNew()
        )
        require(material is not None, "Could not create material asset: " + asset_path)

    color_node = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionConstant3Vector, -400, 0
    )
    require(color_node is not None, "Could not create Base Color expression for " + asset_name)
    color_node.set_editor_property(
        "constant",
        unreal.LinearColor(spec["color"][0], spec["color"][1], spec["color"][2], 1.0)
    )

    roughness_node = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionConstant, -400, 180
    )
    require(roughness_node is not None, "Could not create Roughness expression for " + asset_name)
    roughness_node.set_editor_property("r", float(spec["roughness"]))

    color_connected = unreal.MaterialEditingLibrary.connect_material_property(
        color_node, "", unreal.MaterialProperty.MP_BASE_COLOR
    )
    roughness_connected = unreal.MaterialEditingLibrary.connect_material_property(
        roughness_node, "", unreal.MaterialProperty.MP_ROUGHNESS
    )
    require(color_connected, "Could not connect Base Color for " + asset_name)
    require(roughness_connected, "Could not connect Roughness for " + asset_name)

    # Enable Landscape usage when the installed Unreal Python API exposes that enum.
    if asset_name == MATERIAL_SPECS["Sand"]["name"]:
        usage = getattr(unreal.MaterialUsage, "MATUSAGE_LANDSCAPE", None)
        if usage is None:
            usage = getattr(unreal.MaterialUsage, "MATUSAGE_Landscape", None)
        if usage is not None:
            setter = getattr(unreal.MaterialEditingLibrary, "set_base_material_usage", None)
            if callable(setter):
                setter(material, usage, True)
            else:
                unreal.MaterialEditingLibrary.set_material_usage(material, usage)

    unreal.MaterialEditingLibrary.recompile_material(material)
    require(
        unreal.EditorAssetLibrary.save_loaded_asset(material, False),
        "Could not save material asset: " + asset_path
    )
    return material


def main():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"), "Expected Unreal Engine 5.9; found " + version)

    get_current_test_map()
    actors = collect_target_actors()

    if not unreal.EditorAssetLibrary.does_directory_exist(MATERIAL_DIR):
        unreal.EditorAssetLibrary.make_directory(MATERIAL_DIR)

    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    materials = {
        key: create_or_rebuild_material(asset_tools, spec)
        for key, spec in MATERIAL_SPECS.items()
    }

    actors["Landscape"].set_editor_property("landscape_material", materials["Sand"])
    actors["Road"].static_mesh_component.set_material(0, materials["Road"])
    actors["Rock"].static_mesh_component.set_material(0, materials["Rock"])

    require(
        unreal.EditorLoadingAndSavingUtils.save_current_level(),
        "Materials were assigned but the Desert Front test map could not be saved."
    )

    unreal.log("FRONTLINE_DESERT_MATERIALS_APPLIED=PASS")
    unreal.log("FRONTLINE_DESERT_TEST_MAP=" + TARGET_MAP)
    unreal.log("FRONTLINE_DESERT_MATERIALS=Sand,Road_Dust,Rock_Stone")
    unreal.log("FRONTLINE_DESERT_MATERIAL_FOLDER=" + MATERIAL_DIR)
    unreal.log("Only the isolated DesertFront_Generated_TEST map was modified.")


if __name__ == "__main__":
    main()
