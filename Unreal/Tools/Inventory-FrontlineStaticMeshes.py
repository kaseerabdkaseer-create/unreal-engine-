# FRONTLINE static-mesh inventory
# Run in Unreal Editor: Tools > Execute Python Script.
# Read-only: scans imported assets and writes a JSON inventory. It does not edit levels or assets.

import unreal
import json
import os
from datetime import datetime, timezone

CONTENT_ROOTS = [
    "/Game/FRONTLINE_Assets/Buildings",
    "/Game/FRONTLINE_Assets/Environment",
    "/Game/FRONTLINE_Assets/Vehicles",
]

def vector_dict(value):
    return {
        "x": float(value.x),
        "y": float(value.y),
        "z": float(value.z),
    }

records = []
warnings = []
seen = set()

for root in CONTENT_ROOTS:
    try:
        asset_paths = unreal.EditorAssetLibrary.list_assets(
            root,
            recursive=True,
            include_folder=False
        )
    except Exception as exc:
        warnings.append("Could not list {}: {}".format(root, exc))
        continue

    for asset_path in asset_paths:
        if asset_path in seen:
            continue
        seen.add(asset_path)

        try:
            asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        except Exception as exc:
            warnings.append("Could not load {}: {}".format(asset_path, exc))
            continue

        if not asset:
            continue

        try:
            is_static_mesh = isinstance(asset, unreal.StaticMesh)
        except Exception:
            is_static_mesh = False

        if not is_static_mesh:
            continue

        record = {
            "name": str(asset.get_name()),
            "path": str(asset.get_path_name()),
            "root": root,
        }

        try:
            bounds = asset.get_bounds()
            record["bounds_cm"] = {
                "origin": vector_dict(bounds.origin),
                "extent": vector_dict(bounds.box_extent),
                "size": {
                    "x": float(bounds.box_extent.x) * 2.0,
                    "y": float(bounds.box_extent.y) * 2.0,
                    "z": float(bounds.box_extent.z) * 2.0,
                },
            }
        except Exception as exc:
            record["bounds_error"] = str(exc)

        records.append(record)

records.sort(key=lambda item: (item["root"], item["name"].lower(), item["path"]))

counts = {}
for record in records:
    counts[record["root"]] = counts.get(record["root"], 0) + 1

report = {
    "schema_version": 1,
    "exported_at_utc": datetime.now(timezone.utc).isoformat(),
    "static_mesh_count": len(records),
    "counts_by_root": counts,
    "static_meshes": records,
    "warnings": warnings,
}

saved_dir = unreal.Paths.project_saved_dir()
os.makedirs(saved_dir, exist_ok=True)
output_path = os.path.join(saved_dir, "FRONTLINE_STATIC_MESH_INVENTORY.json")
with open(output_path, "w", encoding="utf-8") as output_file:
    json.dump(report, output_file, indent=2, ensure_ascii=False)

unreal.log("============================================================")
unreal.log("[FRONTLINE] Static-mesh inventory complete.")
unreal.log("[FRONTLINE] Static meshes found: {}".format(len(records)))
for root, count in counts.items():
    unreal.log("[FRONTLINE] {}: {}".format(root, count))
unreal.log("[FRONTLINE] Report: {}".format(output_path))
unreal.log("[FRONTLINE] Read-only scan; no assets or levels were modified.")
for warning in warnings:
    unreal.log_warning("[FRONTLINE] " + warning)
unreal.log("============================================================")
