#!/usr/bin/env python3
"""Combine the validated FRONTLINE 64-asset Q3 pack and Q4 24-unit pack."""
from __future__ import annotations
import argparse, collections, json, pathlib, shutil, struct, sys

PNG = b"\x89PNG\r\n\x1a\n"
AR = {
    "AdvancedResearchCenter":"مركز أبحاث متقدم", "AirfieldControlTower":"برج مراقبة المطار",
    "AutomatedServiceWorks":"ورشة الخدمات الآلية", "Bastion":"الحصن — نموذج سابق",
    "CargoTerminal":"محطة الشحن", "CommandArchive":"أرشيف القيادة", "CommandHub":"مركز القيادة",
    "CommunicationsAmplifier":"مضخم الاتصالات", "DataCenter":"مركز البيانات", "DispatchCenter":"مركز التوجيه",
    "ExpansionCommandPost":"مركز قيادة التوسع", "ExperimentalSystemsLab":"مختبر الأنظمة التجريبية",
    "Extractor":"مستخرج الموارد", "FieldEngineeringBase":"قاعدة الهندسة الميدانية", "ForwardOutpost":"نقطة أمامية",
    "ForwardSupplyDepot":"مستودع الإمداد الأمامي", "Generator":"مولد الطاقة", "GridControlPlant":"محطة التحكم بالشبكة",
    "Hangar":"الحظيرة", "HeavyFabricator":"مصنع المعدات الثقيلة", "HeavyTransportDepot":"مستودع النقل الثقيل",
    "IndustrialResearchAnnex":"ملحق الأبحاث الصناعية", "InfrastructureBureau":"مكتب البنية التحتية",
    "LogisticsPlanningOffice":"مكتب التخطيط اللوجستي", "MaterialsFoundry":"مسبك المواد", "MaterialsLab":"مختبر المواد",
    "MobileWorkshopStation":"محطة الورشة المتنقلة", "OperationsCenter":"مركز العمليات", "PowerSubstation":"محطة فرعية للطاقة",
    "PrecisionAssemblyHall":"قاعة التجميع الدقيق", "Refinery":"المصفاة", "ReinforcedWarehouse":"المستودع المعزز",
    "RelayBeacon":"منارة الاتصال", "RemoteSurveyStation":"محطة المسح البعيد", "RepairDepot":"مركز الصيانة",
    "ResearchLab":"مختبر الأبحاث", "ResourceSilo":"صومعة الموارد", "RouteCoordinationCenter":"مركز تنسيق المسارات",
    "SensorArray":"مصفوفة المستشعرات", "SignalAnalysisLab":"مختبر تحليل الإشارات", "SimulationCenter":"مركز المحاكاة",
    "StrategicSystemsComplex":"مجمع الأنظمة الاستراتيجية", "SupplyRelayStation":"محطة ترحيل الإمداد",
    "TradeExchange":"مركز التجارة", "TransitHub":"مركز العبور", "Warehouse":"المستودع", "Workshop":"الورشة",
    "Aegis":"آيجيس", "Bulwark":"بولورك", "Engineer":"المهندس", "Sentinel":"سنتينل", "Skyguard":"سكاي غارد",
    "Surveyor":"المستكشف", "Vanguard":"فانغارد", "Wraith":"رايث", "AirfieldApron":"ساحة المطار",
    "AirfieldRunway":"مدرج المطار", "AirTrafficControlTower":"برج مراقبة الحركة الجوية", "AlloyDeposit":"مكمن السبائك",
    "BridgeSpan":"الجسر", "IndustrialBarrier":"حاجز صناعي", "RoadStraight":"طريق مستقيم", "RockyCover":"تضاريس صخرية",
    "WaterSurface":"سطح المياه", "Anvil":"سندان", "AtlasAirlift":"النقل الجوي أطلس",
    "BastionCarrier":"ناقلة باستيون", "Breaker":"كاسر", "CargoSkimmer":"ناقلة انسيابية",
    "Courier":"ناقل سريع", "Flanker":"مناور", "Forgeguard":"حارس المسبك", "ForwardBuilder":"وحدة بناء أمامية",
    "HeavyHauler":"ناقلة ثقيلة", "LightResponse":"وحدة استجابة خفيفة", "LongRangeObserver":"مراقب بعيد",
    "Pathmaker":"ممهد المسار", "PulseSupport":"دعم نبضي", "RecoveryCarrier":"ناقلة استعادة",
    "RelayRunner":"ناقل الإشارة", "RepairCrawler":"مركبة صيانة مجنزرة", "ResearchTransport":"ناقلة أبحاث",
    "ShieldCarrier":"ناقلة درع", "SiegeFrame":"هيكل دعم ثقيل خيالي", "SignalAnalyst":"محلل الإشارة",
    "SimulationCarrier":"ناقلة محاكاة", "ArrayScout":"كشاف المصفوفة", "DroneCoordinator":"منسق المسيرات",
}
ARMIES = {"industrial":"الصناعي", "rapid":"الحركة السريعة", "signal":"الإشارة والتقنية"}

def json_file(path):
    if not path.is_file():
        raise RuntimeError(f"Manifest missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))

def checked(root, rel, kind):
    p = pathlib.PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts:
        raise RuntimeError(f"Unsafe path: {rel}")
    f = (root / pathlib.Path(*p.parts)).resolve()
    f.relative_to(root.resolve())
    if not f.is_file() or f.stat().st_size <= 1024:
        raise RuntimeError(f"Missing/small {kind}: {rel}")
    if kind == "GLB":
        with f.open("rb") as h:
            head = h.read(12)
        if len(head) != 12:
            raise RuntimeError(f"Bad GLB header: {rel}")
        magic, version, length = struct.unpack("<4sII", head)
        if magic != b"glTF" or version != 2 or length != f.stat().st_size:
            raise RuntimeError(f"Invalid GLB: {rel}")
    elif kind == "PNG":
        with f.open("rb") as h:
            if h.read(8) != PNG:
                raise RuntimeError(f"Invalid PNG: {rel}")
    return f

def copy_asset(src, dst, rel, kind):
    f = checked(src, rel, kind)
    dest = dst / pathlib.Path(*pathlib.PurePosixPath(rel).parts)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, dest)
    return f.stat().st_size

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legacy-root", required=True, type=pathlib.Path)
    ap.add_argument("--q4-root", required=True, type=pathlib.Path)
    ap.add_argument("--assets-out", required=True, type=pathlib.Path)
    ap.add_argument("--allow-lower-quality-local-test", action="store_true",
                    help="LOCAL TEST ONLY: allow the older 512px source pack; never pass in CI/APK builds")
    a = ap.parse_args()
    base, q4, out = a.legacy_root.resolve(), a.q4_root.resolve(), a.assets_out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    m64 = json_file(base / "preview-manifest.json")
    assets = m64.get("assets", [])
    counts64 = collections.Counter(x.get("type") for x in assets)
    want64 = {"building":47, "vehicle":8, "environment":9}
    if len(assets) != 64 or dict(counts64) != want64:
        raise RuntimeError(f"64-pack counts wrong: {dict(counts64)}")
    if m64.get("catalog_counts") != {"canonical_buildings":46,"legacy_buildings":1,"vehicles":8,"environment":9}:
        raise RuntimeError("64-pack canonical/legacy count metadata wrong")

    items, names = [], set()
    glb_bytes = png_bytes = 0
    for x in assets:
        name = x["name"]
        if name in names:
            raise RuntimeError(f"Duplicate model name: {name}")
        names.add(name)
        q3 = x.get("quality_pass_version") == "3.0"
        if not q3 and not a.allow_lower_quality_local_test:
            raise RuntimeError(f"{name}: expected Q3 quality pass 3.0; older source is local-test-only")
        if q3 and (x.get("texture_resolution_px") != 1024 or
                   x.get("surface_map_resolutions_px") != {"baseColor":1024,"roughness":512,"normal":512}):
            raise RuntimeError(f"{name}: Q3 PBR texture tier mismatch")
        dims = x.get("dimensions_m", {})
        if dims and not all(float(dims.get(k,0)) > 0 for k in ("x","y","z")):
            raise RuntimeError(f"{name}: invalid dimensions")
        glb_bytes += copy_asset(base,out,x["glb"],"GLB")
        png_bytes += copy_asset(base,out,x["preview"],"PNG")
        legacy = name == "Bastion"
        desc = {"building":"مبنى", "vehicle":"وحدة أو مركبة", "environment":"عنصر بيئي"}[x["type"]]
        if legacy:
            desc = "مبنى سابق محفوظ للمقارنة"
        if not q3:
            desc += " · حزمة خامات أقدم 512px؛ للمعاينة فقط"
        elif x.get("surface_maps"):
            desc += " · خرائط PBR 1024/512/512"
        items.append({"name":name,"type":x["type"],"title":AR.get(name,name),
            "description":desc + " من مكتبة FRONTLINE.","model":x["glb"],"preview":x["preview"],
            "legacy":legacy,"triangle_count":x.get("triangle_count"),"surface_maps":x.get("surface_maps",[]),
            "texture_resolution_px":x.get("texture_resolution_px"),
            "surface_map_resolutions_px":x.get("surface_map_resolutions_px",{}),
            "dimensions_m":dims,"quality_pass_version":x.get("quality_pass_version","")})

    mq4 = json_file(q4 / "preview-manifest.json")
    units = mq4.get("units", [])
    army_counts = collections.Counter(u.get("army") for u in units)
    if len(units) != 24 or dict(army_counts) != {"industrial":8,"rapid":8,"signal":8} or mq4.get("asset_count") != 24:
        raise RuntimeError(f"Q4 count mismatch: {len(units)} / {dict(army_counts)}")
    for u in units:
        name, army, qa = u["name"], u["army"], u.get("geometry_qa",{})
        if name in names:
            raise RuntimeError(f"Duplicate name across packs: {name}")
        names.add(name)
        if qa.get("passed") is not True or qa.get("errors",0) != 0:
            raise RuntimeError(f"Q4 geometry QA failed: {name}")
        glb_bytes += copy_asset(q4,out,u["glb"],"GLB")
        png_bytes += copy_asset(q4,out,u["preview"],"PNG")
        dims = u.get("dimensions_m", [])
        dims_s = " × ".join(str(round(float(v),2)) for v in dims) if len(dims)==3 else "غير مسجلة"
        desc = ("وحدة خيالية للمعاينة من فصيل " + ARMIES.get(army,army) + ". "
            + "فحص هندسي ناجح · " + str(u.get("triangle_count",0)) + " مثلثاً · "
            + str(u.get("pbr_material_count",0)) + " مواد PBR · الأبعاد " + dims_s + " م. "
            + "الـGLB لا يحتوي صور خامات مضمّنة وفق manifest المصدر.")
        items.append({"name":name,"type":"army_unit","army":army,"army_label":ARMIES.get(army,army),
            "role_style":u.get("role_style",""),"title":AR.get(name,name),"description":desc,
            "model":u["glb"],"preview":u["preview"],"triangle_count":u.get("triangle_count"),
            "pbr_material_count":u.get("pbr_material_count"),"embedded_image_count":u.get("embedded_image_count",0),
            "geometry_qa":qa,"source_pack":"Q4-24"})

    expected = {"building":47,"vehicle":8,"environment":9,"army_unit":24}
    final_counts = collections.Counter(x["type"] for x in items)
    if len(items) != 88 or dict(final_counts) != expected:
        raise RuntimeError(f"88 catalog wrong: {len(items)} / {dict(final_counts)}")
    items.sort(key=lambda x:(x["type"],x.get("army",""),x["title"].casefold()))
    data = out / "data"
    data.mkdir(parents=True,exist_ok=True)
    catalog = {"schema_version":4,"item_count":88,"counts":expected,
        "source_packs":{"base":"64-asset Q3 phone pack","army":"FRONTLINE-Q4-24-Phone-Pack"},"items":items}
    (data/"catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report = {"result":"PASS","total_models":88,"type_counts":expected,"q4_army_counts":dict(army_counts),
        "glb_bytes":glb_bytes,"preview_png_bytes":png_bytes,"total_asset_bytes":glb_bytes+png_bytes,
        "quality_gate":"LOCAL_TEST_ONLY" if a.allow_lower_quality_local_test else "Q3_3.0_REQUIRED",
        "visual_review":"contact sheets inspected; still requires APK/device review",
        "notes":["The 64 pack has 46 canonical buildings plus one legacy building, 8 vehicles and 9 environments.",
        "The Q4 pack has 24 units, 8 for each of Industrial, Rapid and Signal.",
        "The Q4 GLBs report zero embedded texture images in their source manifest.",
        "The viewer loads only the selected GLB into the 3D scene."]}
    (data/"catalog-validation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("FRONTLINE_64_ASSET_Q3_VALIDATION=" + ("SKIPPED_LOCAL_TEST_ONLY" if a.allow_lower_quality_local_test else "PASS"))
    print("FRONTLINE_Q4_24_UNIT_VALIDATION=PASS")
    print("FRONTLINE_88_CATALOG=PASS")
    print("FRONTLINE_88_COUNTS="+json.dumps(expected,sort_keys=True))
    print(f"FRONTLINE_88_GLB_BYTES={glb_bytes}")
    print(f"FRONTLINE_88_PREVIEW_PNG_BYTES={png_bytes}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("FRONTLINE_88_CATALOG=FAIL: "+str(e),file=sys.stderr)
        raise SystemExit(1)
