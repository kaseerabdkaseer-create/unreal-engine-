# FRONTLINE authored-map marker preparation
# Run in Unreal Editor: Tools > Execute Python Script.
# Safe/idempotent: adds role tags only; does not move, delete, or spawn actors.

import unreal
import json
import os
from datetime import datetime, timezone

ROLE_TAGS = {
    "player_base": "FRONTLINE_ROLE_PLAYER_BASE",
    "enemy_base": "FRONTLINE_ROLE_ENEMY_BASE",
    "resource": "FRONTLINE_ROLE_RESOURCE_DEPOSIT",
}

def actor_label(actor):
    try:
        return str(actor.get_actor_label())
    except Exception:
        return str(actor.get_name())

def component_mesh_path(actor):
    paths = []
    try:
        components = actor.get_components_by_class(unreal.StaticMeshComponent)
        for component in components:
            mesh = component.get_editor_property("static_mesh")
            if mesh:
                paths.append(mesh.get_path_name())
    except Exception as exc:
        unreal.log_warning("[FRONTLINE] Could not inspect mesh on {}: {}".format(actor_label(actor), exc))
    return paths

def actor_bounds(actor):
    try:
        origin, extent = actor.get_actor_bounds(False, False)
        return {
            "origin_cm": {"x": origin.x, "y": origin.y, "z": origin.z},
            "extent_cm": {"x": extent.x, "y": extent.y, "z": extent.z},
            "size_cm": {"x": extent.x * 2.0, "y": extent.y * 2.0, "z": extent.z * 2.0},
        }
    except Exception as exc:
        return {"error": str(exc)}

world = unreal.EditorLevelLibrary.get_editor_world()
if not world:
    raise RuntimeError("No editor world is open. Open FRONTLINE-mainmap first.")

level_path = ""
try:
    level_path = world.get_outer().get_path_name()
except Exception:
    level_path = world.get_path_name()

actors = unreal.EditorLevelLibrary.get_all_level_actors()
report = {
    "schema_version": 1,
    "exported_at_utc": datetime.now(timezone.utc).isoformat(),
    "level": level_path,
    "actor_count": len(actors),
    "markers": [],
    "floor": None,
    "warnings": [],
}

counts = {"player_base": 0, "enemy_base": 0, "resource": 0}
for actor in actors:
    label = actor_label(actor)
    label_lower = label.lower()
    mesh_paths = component_mesh_path(actor)
    mesh_joined = " ".join(mesh_paths).lower()
    role = None

    if label_lower == "dispatchcenter" or label_lower == "playerbase":
        role = "player_base"
    elif label_lower in ("dispatchcenter2", "enemybase", "rivalbase"):
        role = "enemy_base"
    elif label_lower.startswith("alloydeposit") or "alloydeposit.alloydeposit" in mesh_joined:
        role = "resource"

    if role:
        tags = list(actor.get_editor_property("tags"))
        tag_name = unreal.Name(ROLE_TAGS[role])
        if tag_name not in tags:
            tags.append(tag_name)
            actor.set_editor_property("tags", tags)
        counts[role] += 1

        location = actor.get_actor_location()
        rotation = actor.get_actor_rotation()
        scale = actor.get_actor_scale3d()
        report["markers"].append({
            "role": role,
            "label": label,
            "actor_name": str(actor.get_name()),
            "tags": [str(tag) for tag in actor.get_editor_property("tags")],
            "location_cm": {"x": location.x, "y": location.y, "z": location.z},
            "rotation_deg": {"pitch": rotation.pitch, "yaw": rotation.yaw, "roll": rotation.roll},
            "scale": {"x": scale.x, "y": scale.y, "z": scale.z},
            "mesh_paths": mesh_paths,
            "bounds": actor_bounds(actor),
        })

    if label_lower == "floor" or "sm_template_map_floor" in mesh_joined:
        report["floor"] = {
            "label": label,
            "actor_name": str(actor.get_name()),
            "mesh_paths": mesh_paths,
            "location_cm": {
                "x": actor.get_actor_location().x,
                "y": actor.get_actor_location().y,
                "z": actor.get_actor_location().z,
            },
            "scale": {
                "x": actor.get_actor_scale3d().x,
                "y": actor.get_actor_scale3d().y,
                "z": actor.get_actor_scale3d().z,
            },
            "bounds": actor_bounds(actor),
        }

for role, count in counts.items():
    if count == 0:
        report["warnings"].append("No {} marker found.".format(role))
    elif count > 1 and role in ("player_base", "enemy_base"):
        report["warnings"].append("Found {} {} markers; expected exactly one.".format(count, role))

if report["floor"] is None:
    report["warnings"].append("Floor actor not found; map bounds were not measured.")

saved_dir = unreal.Paths.project_saved_dir()
os.makedirs(saved_dir, exist_ok=True)
output_path = os.path.join(saved_dir, "FRONTLINE_AUTHORED_MAP_MARKERS.json")
with open(output_path, "w", encoding="utf-8") as output_file:
    json.dump(report, output_file, indent=2, ensure_ascii=False)

# Deliberately do not auto-save levels. Review the JSON report first;
# the user can save the map manually after confirming the detected markers.

unreal.log("============================================================")
unreal.log("[FRONTLINE] Authored-map marker preparation complete.")
unreal.log("[FRONTLINE] Player bases: {}".format(counts["player_base"]))
unreal.log("[FRONTLINE] Enemy bases: {}".format(counts["enemy_base"]))
unreal.log("[FRONTLINE] Resource markers: {}".format(counts["resource"]))
unreal.log("[FRONTLINE] Report: {}".format(output_path))
for warning in report["warnings"]:
    unreal.log_warning("[FRONTLINE] " + warning)
unreal.log("No actors were moved, deleted, or spawned.")
unreal.log("Role tags are currently in memory only; no level was auto-saved.")
unreal.log("============================================================")
