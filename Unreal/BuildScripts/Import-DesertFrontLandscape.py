#!/usr/bin/env python
"""Create a separate UE 5.9 test map and import the generated Desert Front heightmap.

This script never opens, overwrites, or edits FRONTLINE-mainmap.umap.
Place the extracted workflow artifact under Unreal/BuildArtifacts/DesertFront first.
Run from the Unreal Editor Python console or Execute Python Script command.
"""
import json
import os
import struct

import unreal


PROJECT_DIR = unreal.Paths.project_dir()
ARTIFACT_DIR = os.path.join(PROJECT_DIR, "BuildArtifacts", "DesertFront")
MANIFEST_PATH = os.path.join(ARTIFACT_DIR, "desert-front-manifest.json")
TARGET_MAP = "/Game/FRONTLINE_Assets/Maps/DesertFront_Generated_TEST"
LANDSCAPE_LABEL = "DesertFront_Generated_Landscape"


def require(condition, message):
    if not condition:
        raise RuntimeError("[FRONTLINE Desert Front] " + message)


def read_manifest():
    require(os.path.isfile(MANIFEST_PATH), "Missing manifest: " + MANIFEST_PATH)
    with open(MANIFEST_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_heightmap(manifest):
    heightmap = manifest["heightmap"]
    path = os.path.join(ARTIFACT_DIR, heightmap["file"])
    require(os.path.isfile(path), "Missing heightmap: " + path)
    with open(path, "rb") as handle:
        header = handle.read(29)
    require(header[:8] == b"\x89PNG\r\n\x1a\n", "Heightmap is not a PNG file")
    width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
        ">IIBBBBB", header[16:29]
    )
    require(width == manifest["resolution"] and height == manifest["resolution"],
            "Heightmap dimensions do not match manifest")
    require(bit_depth == 16 and color_type == 0,
            "Unreal Landscape requires a 16-bit single-channel grayscale heightmap")
    return path


def main():
    version = unreal.SystemLibrary.get_engine_version()
    require(version.startswith("5.9"), "This importer is intended for Unreal Engine 5.9; found " + version)

    manifest = read_manifest()
    require(manifest.get("project") == "FRONTLINE", "Wrong project manifest")
    require(manifest.get("map") == "Desert Front", "Wrong map manifest")
    require(manifest.get("generator_version") == "1.1.0", "Unexpected generator version")

    resolution = int(manifest["resolution"])
    layout = manifest["landscape_layout"]
    components = int(layout["components_per_axis"])
    sections = int(layout["sections_per_component"])
    quads = int(layout["quads_per_section"])
    computed_resolution = components * sections * quads + 1
    require(computed_resolution == resolution, "Landscape component layout does not match heightmap resolution")
    require(int(layout["verified_vertex_resolution"]) == resolution, "Manifest Landscape resolution check failed")

    heightmap_path = validate_heightmap(manifest)
    scale = manifest["heightmap"]["recommended_landscape_scale_cm"]
    actor_z_cm = float(manifest["heightmap"]["recommended_actor_z_m"]) * 100.0

    # A dedicated new map is mandatory: never import into the user's authored main map.
    require(not unreal.EditorAssetLibrary.does_asset_exist(TARGET_MAP),
            "The dedicated test map already exists. Refusing to overwrite it: " + TARGET_MAP)

    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(level_editor is not None, "LevelEditorSubsystem is unavailable")
    require(callable(getattr(level_editor, "new_level", None)),
            "LevelEditorSubsystem.new_level is not exposed in this editor build")

    landscape_editor = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)
    require(landscape_editor is not None, "LandscapeEditorSubsystem is unavailable in this editor build")
    require(callable(getattr(landscape_editor, "create_landscape", None)),
            "LandscapeEditorSubsystem.create_landscape is not exposed in this editor build")
    require(callable(getattr(landscape_editor, "import_heightmap_from_file", None)),
            "LandscapeEditorSubsystem.import_heightmap_from_file is not exposed in this editor build")

    # Create the isolated test map only after all required APIs are confirmed.
    require(level_editor.new_level(TARGET_MAP), "Could not create the dedicated test map")

    landscape = landscape_editor.create_landscape(
        unreal.Vector(0.0, 0.0, actor_z_cm),
        unreal.Rotator(0.0, 0.0, 0.0),
        unreal.Vector(float(scale[0]), float(scale[1]), float(scale[2])),
        unreal.IntPoint(components, components),
        sections,
        quads,
        None
    )
    require(landscape is not None, "LandscapeEditorSubsystem.create_landscape returned no actor")
    landscape.set_actor_label(LANDSCAPE_LABEL)

    layers = landscape.get_edit_layers()
    require(bool(layers), "New Landscape has no base edit layer")
    base_layer_name = layers[0].get_layer_name()
    import_result = landscape_editor.import_heightmap_from_file(
        landscape, base_layer_name, heightmap_path
    )
    require(import_result is not False, "LandscapeEditorSubsystem.import_heightmap_from_file failed")

    # Keep future sculpting, paint and road-spline work separated.
    for layer_name in ("Sculpt Details", "Paint", "Splines"):
        landscape.create_edit_layer(layer_name)

    saved = unreal.EditorLoadingAndSavingUtils.save_current_level()
    require(saved, "Landscape was created but the test map could not be saved")

    unreal.log("FRONTLINE_DESERT_LANDSCAPE_IMPORT=PASS")
    unreal.log("FRONTLINE_DESERT_TEST_MAP=" + TARGET_MAP)
    unreal.log("FRONTLINE_DESERT_HEIGHTMAP=" + heightmap_path)
    unreal.log("FRONTLINE_DESERT_RESOLUTION=%d" % resolution)
    unreal.log("FRONTLINE_DESERT_COMPONENTS=%d" % (components * components))
    unreal.log("FRONTLINE_DESERT_SCALE_CM=%s" % scale)
    unreal.log("The original FRONTLINE-mainmap.umap was not modified.")


if __name__ == "__main__":
    main()
