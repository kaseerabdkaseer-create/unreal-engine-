#!/usr/bin/env python3
"""
Import the generated FRONTLINE GLB kit into Unreal Engine 5.9 using Interchange.

Run from Unreal Editor's Python environment after downloading/unzipping the
frontline-original-blender-assets artifact:
    unreal python import_frontline_glb_assets.py -- --asset-root <unzipped-folder>

The script is editor-only. It imports one combined Static Mesh per GLB and
places assets under /Game/FRONTLINE/{Buildings,Vehicles,Environment}.
"""
import json
import os
import sys
import unreal


def parse_asset_root():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--asset-root" in args:
        index = args.index("--asset-root")
        if index + 1 >= len(args):
            raise RuntimeError("--asset-root requires a folder path.")
        return os.path.abspath(args[index + 1])

    # The cloud Editor commandlet passes the asset directory through the
    # environment so Unreal's own command-line parser does not consume it.
    environment_root = os.environ.get("FRONTLINE_ASSET_ROOT", "").strip()
    if environment_root:
        return os.path.abspath(environment_root)

    raise RuntimeError(
        "Missing --asset-root <generated Blender artifact folder> "
        "or FRONTLINE_ASSET_ROOT environment variable."
    )


def import_preview(asset_root, record):
    source_path = os.path.join(asset_root, *record["preview"].split("/"))
    if not os.path.isfile(source_path):
        raise FileNotFoundError(source_path)

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", source_path)
    task.set_editor_property("destination_path", "/Game/FRONTLINE/Previews")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported_paths = task.get_editor_property("imported_object_paths") or []
    textures = []
    for object_path in imported_paths:
        texture = unreal.EditorAssetLibrary.load_asset(object_path)
        if isinstance(texture, unreal.Texture2D):
            textures.append(texture)

    if len(textures) != 1:
        raise RuntimeError(
            f"{record['name']} preview did not import as exactly one Texture2D. "
            f"Returned objects: {imported_paths}"
        )

    texture = textures[0]
    expected_name = "T_" + record["name"]
    if texture.get_name() != expected_name:
        expected_path = f"/Game/FRONTLINE/Previews/{expected_name}"
        if not unreal.EditorAssetLibrary.rename_asset(texture.get_path_name(), expected_path):
            raise RuntimeError(f"Could not rename preview texture to {expected_path}")
        texture = unreal.EditorAssetLibrary.load_asset(expected_path)

    unreal.log(f"FRONTLINE_PREVIEW_IMPORTED={texture.get_path_name()}")
    return texture.get_path_name()


def import_one(manager, asset_root, record):
    source_path = os.path.join(asset_root, *record["file"].split("/"))
    if not os.path.isfile(source_path):
        raise FileNotFoundError(source_path)

    category = {
        "building": "Buildings",
        "vehicle": "Vehicles",
        "environment": "Environment",
    }.get(record["type"])
    if not category:
        raise RuntimeError(f"Unknown FRONTLINE asset category: {record['type']}")
    content_path = f"/Game/FRONTLINE/{category}"
    asset_name = f"SM_{record['name']}"

    source_data = unreal.InterchangeManager.create_source_data(source_path)
    if source_data is None:
        raise RuntimeError(f"Interchange could not create source data for {source_path}")

    parameters = unreal.ImportAssetParameters()
    parameters.set_editor_property("is_automated", True)

    # These are available in the UE 5.5+ ImportAssetParameters struct.
    # Check before setting so the script remains resilient to minor API changes.
    for property_name, property_value in (
        ("destination_name", asset_name),
        ("replace_existing", True),
        ("follow_redirectors", True),
    ):
        try:
            parameters.set_editor_property(property_name, property_value)
        except Exception:
            # Interchange property names can vary slightly across UE minor versions.
            pass

    imported = manager.import_asset(content_path, source_data, parameters)
    if not imported:
        raise RuntimeError(
            f"Interchange returned no assets for {record['name']} ({source_path}). "
            "Check that the GLTF Interchange translator is enabled."
        )

    static_meshes = [obj for obj in imported if isinstance(obj, unreal.StaticMesh)]
    if not static_meshes:
        names = [obj.get_path_name() for obj in imported if obj]
        raise RuntimeError(
            f"{record['name']} did not create a Static Mesh. Imported objects: {names}"
        )

    # This starter kit is intentionally one combined mesh for each building/vehicle.
    if len(static_meshes) != 1:
        raise RuntimeError(
            f"{record['name']} should import as one combined Static Mesh, "
            f"but Interchange created {len(static_meshes)}."
        )

    mesh = static_meshes[0]
    expected_path = f"{content_path}/{asset_name}"
    if mesh.get_name() != asset_name:
        if not unreal.EditorAssetLibrary.rename_asset(mesh.get_path_name(), expected_path):
            raise RuntimeError(
                f"Could not rename imported mesh {mesh.get_path_name()} to {expected_path}"
            )
        mesh = unreal.EditorAssetLibrary.load_asset(expected_path)

    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"Expected StaticMesh at {expected_path}")

    saved = unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False)
    if saved is False:
        raise RuntimeError(f"Unreal could not save imported asset {mesh.get_path_name()}")

    unreal.log(f"FRONTLINE_IMPORTED={mesh.get_path_name()}")
    return mesh.get_path_name()


def main():
    asset_root = parse_asset_root()
    manifest_path = os.path.join(asset_root, "asset-manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as handle:
        manifest = json.load(handle)

    all_records = manifest.get("assets", [])
    if len(all_records) != 27:
        raise RuntimeError(f"Expected 27 generated source assets, found {len(all_records)}")

    building_records = [record for record in all_records if record.get("type") == "building"]
    environment_records = [record for record in all_records if record.get("type") == "environment"]
    vehicle_records = [record for record in all_records if record.get("type") == "vehicle"]
    if len(building_records) != 10 or len(environment_records) != 9 or len(vehicle_records) != 8:
        raise RuntimeError(
            "Expected 10 buildings, 9 environment assets, and 8 unused vehicle assets; "
            f"found {len(building_records)}, {len(environment_records)}, {len(vehicle_records)}."
        )

    # This first Android build is a static art gallery: import only the 10
    # buildings and 9 environment pieces that the visual preview displays.
    records = building_records + environment_records

    if not hasattr(unreal, "InterchangeManager"):
        raise RuntimeError("Unreal Interchange Python API is unavailable. Enable Interchange plugins.")

    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    if manager is None:
        raise RuntimeError("Could not obtain the Interchange Manager.")

    for category in ("Buildings", "Environment", "Previews"):
        unreal.EditorAssetLibrary.make_directory(f"/Game/FRONTLINE/{category}")

    imported_paths = []
    preview_paths = []
    for record in records:
        imported_paths.append(import_one(manager, asset_root, record))
        preview_paths.append(import_preview(asset_root, record))

    if len(imported_paths) != 19 or len(preview_paths) != 19:
        raise RuntimeError(
            f"Imported {len(imported_paths)} of 19 visual Static Meshes and "
            f"{len(preview_paths)} of 19 preview textures."
        )

    unreal.EditorAssetLibrary.save_directory(
        "/Game/FRONTLINE",
        only_if_is_dirty=False,
        recursive=True
    )

    unreal.log("FRONTLINE_GLTF_IMPORT=PASS")
    unreal.log(f"FRONTLINE_IMPORT_COUNT={len(imported_paths)}")
    unreal.log(f"FRONTLINE_PREVIEW_COUNT={len(preview_paths)}")
    unreal.log("FRONTLINE_IMPORT_SCOPE=10 buildings + 9 environment; 8 vehicle assets excluded")


if __name__ == "__main__":
    main()
