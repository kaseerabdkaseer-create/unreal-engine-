#!/usr/bin/env python3
"""Install a validated FRONTLINE Q4 phone pack into the reused AndroidPreview app."""
from __future__ import annotations

import argparse
import json
import shutil
import struct
from pathlib import Path

ARMIES = {
    "industrial": {
        "title": "الفصيل الصناعي",
        "units": {
            "Anvil": "وحدة صناعية ثقيلة",
            "Breaker": "وحدة اقتحام مدرعة",
            "Forgeguard": "وحدة حماية صناعية",
            "SiegeFrame": "منصة دعم ثقيلة",
            "HeavyHauler": "ناقلة إمداد ثقيل",
            "RepairCrawler": "وحدة صيانة ميدانية",
            "BastionCarrier": "حاملة دعم مدرعة",
            "AtlasAirlift": "منصة نقل جوي ثقيلة",
        },
    },
    "rapid": {
        "title": "فصيل الحركة السريعة",
        "units": {
            "Courier": "ناقلة اتصال سريعة",
            "RelayRunner": "وحدة ترحيل متنقلة",
            "Flanker": "وحدة مناورة",
            "Pathmaker": "وحدة فتح المسارات",
            "RecoveryCarrier": "ناقلة استعادة",
            "LightResponse": "وحدة استجابة خفيفة",
            "CargoSkimmer": "ناقلة جوية خفيفة",
            "ForwardBuilder": "وحدة إنشاء أمامية",
        },
    },
    "signal": {
        "title": "فصيل الإشارة والتقنية",
        "units": {
            "ArrayScout": "وحدة استطلاع استشعاري",
            "PulseSupport": "وحدة دعم نبضي",
            "ShieldCarrier": "حاملة دعم واقية",
            "SignalAnalyst": "وحدة تحليل إشارات",
            "DroneCoordinator": "منسق وحدات آلية",
            "SimulationCarrier": "منصة محاكاة متنقلة",
            "ResearchTransport": "ناقلة أبحاث",
            "LongRangeObserver": "وحدة مراقبة بعيدة",
        },
    },
}


def read_glb(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20:
        raise RuntimeError(f"GLB too short: {path}")
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or length != len(data):
        raise RuntimeError(f"Invalid GLB 2.0 header: {path}")
    chunk_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A or 20 + chunk_length > len(data):
        raise RuntimeError(f"Missing GLB JSON chunk: {path}")
    document = json.loads(data[20:20 + chunk_length].decode("utf-8").rstrip("\x00 \t\r\n"))
    if not document.get("meshes"):
        raise RuntimeError(f"GLB contains no mesh: {path}")
    if not document.get("materials"):
        raise RuntimeError(f"GLB contains no PBR material: {path}")
    return document


def safe_file(root: Path, relative: str) -> Path:
    path = (root / relative).resolve()
    path.relative_to(root.resolve())
    if not path.is_file() or path.stat().st_size < 1024:
        raise RuntimeError(f"Missing/invalid pack file: {relative}")
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument(
        "--assets",
        type=Path,
        default=Path("AndroidPreview/app/src/main/assets"),
    )
    args = parser.parse_args()
    pack = args.pack.resolve()
    assets = args.assets.resolve()

    manifest = json.loads((pack / "preview-manifest.json").read_text(encoding="utf-8"))
    units = manifest.get("units", [])
    expected_names = {
        army: set(data["units"]) for army, data in ARMIES.items()
    }
    names_by_army = {
        army: {item["name"] for item in units if item.get("army") == army}
        for army in ARMIES
    }
    if len(units) != 24:
        raise RuntimeError(f"Expected 24 Q4 units, got {len(units)}")
    for army in ARMIES:
        if names_by_army[army] != expected_names[army]:
            raise RuntimeError(
                f"{army} roster mismatch: expected {sorted(expected_names[army])}, "
                f"found {sorted(names_by_army[army])}"
            )

    models_root = assets / "models"
    previews_root = assets / "previews"
    shutil.rmtree(models_root, ignore_errors=True)
    shutil.rmtree(previews_root, ignore_errors=True)
    catalog = []

    for army, data in ARMIES.items():
        for item in sorted(
            (entry for entry in units if entry["army"] == army),
            key=lambda entry: entry["name"].casefold(),
        ):
            name = item["name"]
            model_src = safe_file(pack, item["glb"])
            preview_src = safe_file(pack, item["preview"])
            gltf = read_glb(model_src)
            preview_header = preview_src.read_bytes()[:8]
            if preview_header != b"\x89PNG\r\n\x1a\n":
                raise RuntimeError(f"Invalid PNG preview: {preview_src}")

            model_rel = Path("models") / army / f"{name}.glb"
            preview_rel = Path("previews") / army / f"{name}.png"
            model_dst = assets / model_rel
            preview_dst = assets / preview_rel
            model_dst.parent.mkdir(parents=True, exist_ok=True)
            preview_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(model_src, model_dst)
            shutil.copy2(preview_src, preview_dst)

            title = data["units"][name]
            description = (
                f"{data['title']} · {title} · نموذج أصلي للمعاينة الفنية."
            )
            catalog.append({
                "name": name,
                "type": army,
                "army": army,
                "title": title,
                "description": description,
                "model": model_rel.as_posix(),
                "preview": preview_rel.as_posix(),
                "triangle_count": item.get("triangle_count", 0),
                "dimensions_m": item.get("dimensions_m", []),
                "geometry_qa": item.get("geometry_qa", {}),
                "pbr_material_count": len(gltf.get("materials", [])),
                "embedded_image_count": len(gltf.get("images", [])),
            })

    if len(catalog) != 24:
        raise RuntimeError(f"Catalog contains {len(catalog)} entries")
    output = assets / "data" / "catalog.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"schema_version": 4, "items": catalog}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    counts = {
        army: sum(entry["type"] == army for entry in catalog)
        for army in ARMIES
    }
    if counts != {"industrial": 8, "rapid": 8, "signal": 8}:
        raise RuntimeError(f"Incorrect army counts: {counts}")
    print("FRONTLINE_Q4_ANDROID_CATALOG=PASS", counts)
    print("FRONTLINE_Q4_GLBS=PASS", len(list(models_root.rglob("*.glb"))))
    print("FRONTLINE_Q4_PREVIEWS=PASS", len(list(previews_root.rglob("*.png"))))


if __name__ == "__main__":
    main()
