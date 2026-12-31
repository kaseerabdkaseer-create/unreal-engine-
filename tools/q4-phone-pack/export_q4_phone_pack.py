#!/usr/bin/env python3
"""Export the 24 approved Q4 doctrine studies as a validated GLB phone pack.

Run with Blender 5.0.1:
  blender --background --factory-startup --python-exit-code 1 \
    --python tools/q4-phone-pack/export_q4_phone_pack.py -- \
    --input-root /tmp/q4-studies --output-root /tmp/q4-phone-pack
"""
from __future__ import annotations

import json
import shutil
import struct
import sys
import zipfile
from pathlib import Path

import bpy

EXPECTED = {
    "industrial": {
        "Anvil", "Breaker", "Forgeguard", "SiegeFrame", "HeavyHauler",
        "RepairCrawler", "BastionCarrier", "AtlasAirlift",
    },
    "rapid": {
        "Courier", "RelayRunner", "Flanker", "Pathmaker", "RecoveryCarrier",
        "LightResponse", "CargoSkimmer", "ForwardBuilder",
    },
    "signal": {
        "ArrayScout", "PulseSupport", "ShieldCarrier", "SignalAnalyst",
        "DroneCoordinator", "SimulationCarrier", "ResearchTransport",
        "LongRangeObserver",
    },
}


def arguments() -> tuple[Path, Path]:
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    def value(flag: str, default: str) -> str:
        return args[args.index(flag) + 1] if flag in args else default
    return (
        Path(value("--input-root", "/tmp/q4-studies")).resolve(),
        Path(value("--output-root", "/tmp/q4-phone-pack")).resolve(),
    )


def parse_glb(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20:
        raise RuntimeError(f"GLB too small: {path}")
    magic, version, declared_length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or declared_length != len(data):
        raise RuntimeError(f"Invalid GLB header/length: {path}")
    chunk_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A or 20 + chunk_length > len(data):
        raise RuntimeError(f"Missing GLB JSON chunk: {path}")
    raw = data[20:20 + chunk_length].decode("utf-8").rstrip("\x00 \t\r\n")
    document = json.loads(raw)
    if not document.get("meshes"):
        raise RuntimeError(f"No meshes in exported GLB: {path}")
    if not document.get("materials"):
        raise RuntimeError(f"No exported PBR materials in GLB: {path}")
    return document


def export_one(source: Path, destination: Path) -> tuple[dict, int]:
    bpy.ops.wm.open_mainfile(filepath=str(source))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"No mesh objects in Blender source: {source}")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.hide_set(False)
        obj.hide_viewport = False
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.context.view_layer.update()

    triangles = 0
    for obj in meshes:
        triangles += sum(max(0, len(poly.vertices) - 2) for poly in obj.data.polygons)

    destination.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(destination),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_yup=True,
        export_animations=False,
    )
    if not destination.exists() or destination.stat().st_size < 1024:
        raise RuntimeError(f"GLB export missing or too small: {destination}")
    gltf = parse_glb(destination)
    return gltf, triangles


def main() -> None:
    input_root, output_root = arguments()
    if output_root.exists():
        shutil.rmtree(output_root)
    models_dir = output_root / "models"
    previews_dir = output_root / "previews"
    reports_dir = output_root / "reports"
    for folder in (models_dir, previews_dir, reports_dir):
        folder.mkdir(parents=True, exist_ok=True)

    manifest = {
        "schema_version": 1,
        "package": "FRONTLINE-Q4-24-Doctrine-Units",
        "asset_count": 24,
        "units": [],
    }

    for army, expected_names in EXPECTED.items():
        artifact_dir = input_root / f"FRONTLINE-Q4-Doctrine-{army}"
        summary_path = artifact_dir / "summary.json"
        if not summary_path.is_file():
            raise RuntimeError(f"Missing summary for {army}: {summary_path}")
        summaries = json.loads(summary_path.read_text(encoding="utf-8"))
        actual_names = {item["name"] for item in summaries}
        if len(summaries) != 8 or actual_names != expected_names:
            raise RuntimeError(
                f"{army} batch mismatch: expected {sorted(expected_names)}, "
                f"found {sorted(actual_names)}"
            )

        for item in summaries:
            name = item["name"]
            qa = item.get("summary", {})
            if not item.get("qa_pass", False):
                raise RuntimeError(f"{army}/{name} did not pass source QA: {item.get('qa_issues')}")
            if qa.get("errors", 0) != 0 or qa.get("warnings", 0) != 0:
                raise RuntimeError(f"{army}/{name} has geometry errors/warnings: {qa}")
            unit_dir = artifact_dir / name
            source = unit_dir / "model.blend"
            preview_source = unit_dir / "shaded_sheet.png"
            report_source = unit_dir / "report.json"
            for required in (source, preview_source, report_source):
                if not required.is_file() or required.stat().st_size < 1000:
                    raise RuntimeError(f"Missing or incomplete source: {required}")

            glb_relative = Path("models") / army / f"{name}.glb"
            preview_relative = Path("previews") / army / f"{name}.png"
            report_relative = Path("reports") / army / f"{name}.json"
            glb_path = output_root / glb_relative
            gltf, triangles = export_one(source, glb_path)
            (output_root / preview_relative).parent.mkdir(parents=True, exist_ok=True)
            (output_root / report_relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(preview_source, output_root / preview_relative)
            shutil.copy2(report_source, output_root / report_relative)

            manifest["units"].append({
                "id": f"{army}-{name}".lower().replace("_", "-"),
                "name": name,
                "army": army,
                "role_style": item.get("style", ""),
                "dimensions_m": item.get("actual_dimensions_m", item.get("dimensions_m", [])),
                "triangle_count": triangles,
                "glb": glb_relative.as_posix(),
                "preview": preview_relative.as_posix(),
                "geometry_qa": {
                    "errors": qa.get("errors", 0),
                    "warnings": qa.get("warnings", 0),
                    "passed": True,
                },
                "gltf_mesh_count": len(gltf.get("meshes", [])),
                "pbr_material_count": len(gltf.get("materials", [])),
                "embedded_image_count": len(gltf.get("images", [])),
            })
            print(
                "FRONTLINE_Q4_GLB_EXPORTED",
                army,
                name,
                glb_path.stat().st_size,
                "bytes",
                triangles,
                "triangles",
            )

    if len(manifest["units"]) != 24:
        raise RuntimeError(f"Expected 24 exported Q4 units, got {len(manifest['units'])}")

    manifest_path = output_root / "preview-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    readme = (
        "# FRONTLINE — حزمة معاينة Q4 للهاتف\n\n"
        "تحتوي هذه الحزمة على 24 وحدة من Q4: ثماني وحدات Industrial، "
        "وثماني Rapid، وثماني Signal.\n\n"
        "الملفات تشمل نماذج GLB 2.0 مع مواد PBR المصدّرة، وصور PNG "
        "للمراجعة، وتقارير الهندسة، وملف preview-manifest.json.\n\n"
        "هذه حزمة أصول للمعاينة وليست APK اللعبة. تُستخدم مع نفس عارض "
        "المجسمات الذي استُخدم في Q3. لا تعتمد أي وحدة بصرياً قبل مراجعتها "
        "على الهاتف.\n"
    )
    (output_root / "README_AR.md").write_text(readme, encoding="utf-8")

    zip_path = output_root.parent / "FRONTLINE-Q4-24-Phone-Pack.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(output_root.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(output_root).as_posix())
    with zipfile.ZipFile(zip_path) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"Phone pack ZIP integrity failure: {bad}")
        names = archive.namelist()
        glbs = [p for p in names if p.endswith(".glb")]
        pngs = [p for p in names if p.endswith(".png")]
        if len(glbs) != 24 or len(pngs) != 24:
            raise RuntimeError(f"Expected 24 GLB and 24 PNG files, got {len(glbs)} / {len(pngs)}")
    print("FRONTLINE_Q4_PHONE_PACK=PASS", str(zip_path), zip_path.stat().st_size)


if __name__ == "__main__":
    main()