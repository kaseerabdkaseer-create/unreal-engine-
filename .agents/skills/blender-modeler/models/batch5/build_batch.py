import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(args[args.index("--out") + 1]).resolve() if "--out" in args else Path("/tmp/frontline-q4-batch5")
OUT.mkdir(parents=True, exist_ok=True)
SKILL_ROOT = HERE.parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import modelkit as mk
import check_geometry, render_views

PALETTE = {
    "concrete": ((0.60, 0.60, 0.56), 0.02, 0.90),
    "pale": ((0.72, 0.73, 0.68), 0.12, 0.67),
    "steel": ((0.34, 0.40, 0.41), 0.78, 0.38),
    "alloy": ((0.66, 0.71, 0.69), 0.88, 0.30),
    "dark": ((0.075, 0.09, 0.095), 0.52, 0.48),
    "glass": ((0.10, 0.25, 0.29), 0.20, 0.22),
    "amber": ((0.82, 0.39, 0.10), 0.28, 0.48),
    "cyan": ((0.12, 0.40, 0.43), 0.38, 0.34),
    "white": ((0.86, 0.86, 0.82), 0.04, 0.72),
    "sand": ((0.58, 0.45, 0.29), 0.03, 0.84),
    "olive": ((0.25, 0.30, 0.18), 0.07, 0.78),
}
M = {}

def materials(prefix):
    global M
    M = {k: mk.material(prefix + "_" + k, c, roughness=r, metallic=m,
                        variation=0.07, bump=0.035, scale=18.0)
         for k, (c, m, r) in PALETTE.items()}

def box(name, size, loc, mat="steel", bevel=0.025):
    o = mk.box(name, size, location=loc)
    o.data.materials.append(M[mat])
    mk.finish(o, bevel=min(bevel, min(size) * 0.12), segments=3, angle=34)
    return o

def beam(name, start, end, radius=0.065, mat="alloy", segments=10):
    a, b = Vector(start), Vector(end)
    d = b - a
    o = mk.cylinder(name, radius, d.length, location=(a+b)*0.5, segments=segments)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(M[mat])
    mk.finish(o, bevel=min(0.008, radius*0.16), segments=2, angle=38)
    return o

def cylinder(name, radius, depth, loc, mat="steel", segments=24, radius_top=None):
    o = mk.cylinder(name, radius, depth, location=loc, segments=segments, radius_top=radius_top)
    o.data.materials.append(M[mat])
    mk.finish(o, bevel=min(0.012, radius*0.08), segments=2, angle=38)
    return o

def base(name, x, y):
    box(name+"_foundation", (x, y, 0.70), (0,0,0.35), "concrete", 0.07)
    box(name+"_perimeter_trim", (x-0.18,y-0.18,0.12),(0,0,0.70),"alloy",0.018)

def wall_panel(name, x, z, yfront, width, height, face="glass"):
    # frame embedded 3 cm into the wall; inset overlaps the frame.
    box(name+"_frame",(width,0.12,height),(x,yfront+0.02,z),"dark",0.012)
    box(name+"_glazing",(width*0.80,0.055,height*0.76),
        (x,yfront-0.015,z),face,0.008)

def ring(name, major, minor, loc, mat="cyan"):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,
        major_segments=28,minor_segments=8,location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(M[mat])
    mk.finish(o,bevel=0.0,weighted_normals=True)
    return o

def build_research_lab():
    n="ResearchLab"; base(n,20.18,15.18)
    # Unequal science wings and a raised central analysis block.
    box(n+"_west_laboratory",(10.4,7.8,4.6),(-2.2,1.25,3.0),"pale",0.11)
    box(n+"_west_roof",(10.75,8.15,0.22),(-2.2,1.25,5.31),"dark",0.025)
    box(n+"_east_cleanroom",(5.5,7.2,4.0),(6.1,1.05,2.7),"concrete",0.09)
    box(n+"_east_roof",(5.8,7.5,0.20),(6.1,1.05,4.78),"alloy",0.02)
    # Research tower intersects the main wing and is tied by a raised glass bridge.
    box(n+"_analysis_tower",(5.1,4.5,5.0),(-1.3,1.0,7.55),"steel",0.10)
    box(n+"_tower_crown",(5.45,4.85,0.22),(-1.3,1.0,10.16),"dark",0.025)
    box(n+"_glass_bridge",(4.1,1.9,1.45),(3.25,1.0,6.35),"glass",0.045)
    for x in (1.3,5.2):
        beam(n+"_bridge_support",(x,0.4,0.65),(x,0.4,5.8),0.075,"alloy")
    # Roof-mounted lab cylinder and an exact-height telemetry mast.
    cylinder(n+"_observatory_drum",1.25,1.35,(-1.3,1.0,10.92),"glass",32)
    ring(n+"_observatory_rim",1.30,0.07,(-1.3,1.0,11.58),"alloy")
    beam(n+"_research_spire",(-1.3,1.0,11.58),(-1.3,1.0,13.2),0.065,"cyan")
    for dx,dy in ((0.0,0.55),(0.0,-0.55),(0.55,0.0),(-0.55,0.0)):
        beam(n+"_rim_spoke",(-1.3,1.0,11.58),(-1.3+dx,1.0+dy,11.58),0.04,"alloy")
    west_front=1.25-7.8/2
    for x in (-5.8,-3.3,-0.8):
        wall_panel(n+"_west_window",x,3.4,west_front,1.55,1.55)
    east_front=1.05-7.2/2
    for x in (4.8,6.8):
        wall_panel(n+"_east_window",x,2.7,east_front,1.25,1.35,"cyan")
    # Air handling banks sit on the roof and touch the roof surface.
    for x in (-5.5,-2.5,0.5):
        box(n+"_roof_plant",(1.2,1.15,0.75),(x,3.8,5.775),"steel",0.04)
        box(n+"_roof_plant_cap",(1.25,1.2,0.10),(x,3.8,6.20),"alloy",0.012)

    # Large facade fins and luminous service bands give the lab a readable
    # research identity at RTS distance without extending its footprint.
    for x in (-6.5,-4.5,-2.5,0.0,4.6,6.6):
        wall_front = -2.65 if x < 3.0 else -2.55
        fin_y = wall_front - 0.04
        box(n+"_front_sunshade_fin",(0.16,0.16,3.70),(x,fin_y,2.55),"alloy",0.018)
        for z in (1.35,2.55,3.75):
            box(n+"_fin_status_lamp",(0.22,0.19,0.075),(x,fin_y-0.02,z),"cyan",0.01)
    # East cleanroom service catwalk seats against the wing roof and is
    # supported by visible posts, keeping the feature inside the asset bounds.
    box(n+"_east_service_catwalk",(2.25,2.00,0.16),(8.10,2.80,4.84),"dark",0.025)
    for x in (7.25,8.95):
        beam(n+"_catwalk_support",(x,2.80,0.72),(x,2.80,5.30),0.065,"alloy")
    beam(n+"_catwalk_guardrail",(7.25,2.80,5.30),(8.95,2.80,5.30),0.045,"cyan")

def build_trade_exchange():
    n="TradeExchange"; base(n,18.18,15.59)
    box(n+"_exchange_hall",(10.8,6.1,4.2),(0.0,1.35,2.8),"pale",0.10)
    box(n+"_hall_roof",(11.15,6.45,0.2),(0.0,1.35,4.92),"dark",0.025)
    box(n+"_east_dispatch_wing",(4.1,7.0,3.2),(6.0,0.5,2.3),"sand",0.08)
    box(n+"_east_wing_canopy",(4.4,7.25,0.16),(6.0,0.5,3.98),"alloy",0.02)
    # Front exchange portal has two thick piers and a deep canopy.
    for x in (-5.1,5.1):
        box(n+"_portal_pier",(0.55,0.65,4.5),(x,-2.0,2.95),"steel",0.05)
    box(n+"_portal_header",(11.0,0.75,0.65),(0,-2.0,5.05),"alloy",0.045)
    box(n+"_portal_canopy",(12.0,3.0,0.28),(0,-3.6,4.85),"dark",0.04)
    for x in (-4.2,-2.1,0,2.1,4.2):
        beam(n+"_canopy_brace",(x,-4.75,4.72),(x,-3.0,5.18),0.06,"alloy")
    # Transaction tower overlaps the roof; stacked bands form a recognizable skyline.
    box(n+"_exchange_tower_base",(3.1,3.0,2.6),(0,3.0,6.15),"steel",0.07)
    box(n+"_exchange_tower_glass",(2.75,2.7,1.30),(0,3.0,8.05),"glass",0.05)
    box(n+"_exchange_tower_cap",(3.2,3.1,0.10),(0,3.0,8.75),"amber",0.025)
    # Four loading kiosks are embedded in the east wing façade.
    front=0.5-3.5
    for x in (4.8,6.0,7.2):
        wall_panel(n+"_dock_kiosk",x,2.3,front,0.72,1.25,"cyan")
    for x in (-4.0,0.0,4.0):
        box(n+"_roof_ledger",(1.4,0.8,0.35),(x,1.35,5.18),"alloy",0.03)
    # One central mast defines the tested 9.05 m envelope.
    beam(n+"_exchange_signal_mast",(0,3.0,8.77),(0,3.0,9.05),0.018,"cyan")

    # Four deep-set public-facing glass bays break up the long exchange hall.
    front=1.35-6.1/2
    for x in (-3.6,-1.2,1.2,3.6):
        wall_panel(n+"_public_exchange_window",x,3.15,front,1.45,1.55,"glass")
    box(n+"_hall_front_sign_band",(9.7,0.15,0.18),(0,front-0.015,4.52),"amber",0.018)
    # A supported side-side ledger canopy marks the dispatch wing, not a second entrance.
    box(n+"_dispatch_ledger_canopy",(3.65,1.00,0.16),(6.05,-3.78,4.12),"dark",0.025)
    for x in (4.65,7.45):
        beam(n+"_dispatch_canopy_post",(x,-3.78,0.72),(x,-3.78,4.05),0.055,"alloy")

def build_repair_depot():
    n="RepairDepot"; base(n,22.18,16.18)
    box(n+"_triple_service_hall",(14.2,8.2,4.8),(0,1.1,3.1),"steel",0.12)
    box(n+"_hall_roof",(14.6,8.6,0.24),(0,1.1,5.62),"dark",0.035)
    front=1.1-8.2/2
    # Deep service apertures use frame and glazing, not free-standing decoration.
    for x in (-4.4,0.0,4.4):
        box(n+"_service_bay_frame",(3.6,0.18,3.55),(x,front+0.04,2.75),"alloy",0.025)
        box(n+"_service_bay_shadow",(3.15,0.10,3.10),(x,front-0.015,2.75),"dark",0.012)
        for sx in (-1.65,1.65):
            beam(n+"_bay_side_rib",(x+sx,front-0.10,0.78),
                 (x+sx,front-0.10,4.45),0.075,"amber")
    # Two support towers, joined to roof and the base.
    for x in (-8.5,8.5):
        box(n+"_service_tower",(3.3,4.4,5.4),(x,1.5,3.4),"pale",0.10)
        box(n+"_tower_cap",(3.55,4.65,0.2),(x,1.5,6.1),"dark",0.025)
        for z in (2.5,4.1):
            wall_panel(n+"_tower_window",x,z,1.5-2.2,1.35,0.85,"cyan")
    # Overhead maintenance bridge rests on the towers; truss members overlap nodes.
    for x in (-8.0,8.0):
        beam(n+"_gantry_upright",(x,-2.9,0.65),(x,-2.9,7.2),0.12,"alloy")
    beam(n+"_gantry_top",(-8.0,-2.9,7.2),(8.0,-2.9,7.2),0.16,"steel")
    beam(n+"_gantry_lower",(-8.0,-2.9,6.65),(8.0,-2.9,6.65),0.10,"alloy")
    for x in (-5.5,-2.75,0,2.75,5.5):
        beam(n+"_gantry_hanger",(x,-2.9,7.2),(x,-2.9,6.3),0.055,"amber")
    # Central beacon reaches the 8.727 m catalogue silhouette.
    beam(n+"_service_beacon",(0,4.2,5.70),(0,4.2,8.727),0.06,"cyan")
    ring(n+"_beacon_ring",0.28,0.04,(0,4.2,8.3),"amber")
    for dx,dy in ((0.23,0),(-0.23,0),(0,0.23),(0,-0.23)):
        beam(n+"_beacon_spoke",(0,4.2,8.3),(dx,4.2+dy,8.3),0.035,"alloy")

    # A visible service trolley and side cooling ribs make the open depot read
    # as a maintenance facility rather than a plain rectangular warehouse.
    box(n+"_gantry_trolley",(1.60,0.78,0.42),(0,-2.9,6.95),"dark",0.05)
    for x in (-0.55,0.55):
        cylinder(n+"_trolley_wheel",0.16,0.20,(x,-3.0,6.80),"amber",16,rotation=(0,90,0))
    for side in (-1,1):
        xx=side*10.22
        for y in (0.25,1.55,2.85):
            box(n+"_tower_cooling_fin",(0.14,0.22,3.80),(xx,y,3.4),"alloy",0.018)

def build_precision_assembly_hall():
    n="PrecisionAssemblyHall"; base(n,23.18,17.18)
    box(n+"_clean_assembly_hall",(14.0,9.0,4.8),(0,0.8,3.1),"pale",0.12)
    box(n+"_hall_roof",(14.35,9.35,0.22),(0,0.8,5.6),"dark",0.035)
    box(n+"_east_cleanroom_wing",(5.0,7.2,3.8),(8.35,1.0,2.65),"glass",0.08)
    box(n+"_cleanroom_roof",(5.25,7.45,0.18),(8.35,1.0,4.64),"alloy",0.02)
    # Long observation glazing is recessed into the hall façade.
    front=0.8-4.5
    for x in (-4.9,-1.7,1.7,4.9):
        wall_panel(n+"_inspection_window",x,3.25,front,2.2,1.55,"glass")
    # Crane-like industrial gantry is a connected support structure, not loose trim.
    for x in (-7.6,7.6):
        beam(n+"_gantry_leg",(x,-2.4,0.65),(x,-2.4,8.55),0.14,"alloy")
        beam(n+"_gantry_diagonal",(x,-2.4,4.0),(x*0.84,-2.4,7.2),0.075,"dark")
    beam(n+"_gantry_main_beam",(-7.6,-2.4,8.55),(7.6,-2.4,8.55),0.18,"steel")
    beam(n+"_gantry_service_rail",(-7.6,-2.4,7.95),(7.6,-2.4,7.95),0.10,"alloy")
    for x in (-5.5,-2.75,0,2.75,5.5):
        beam(n+"_gantry_hanger",(x,-2.4,8.55),(x,-2.4,7.9),0.055,"amber")
    # Roof service cabinets overlap the roof skin.
    for x in (-5.0,0.0,5.0):
        box(n+"_roof_control_cabinet",(1.6,1.2,0.85),(x,3.8,6.0),"steel",0.045)
    # Anchor the status mast through the middle roof-control cabinet while
    # preserving the approved overall height of 10.15 m.
    beam(n+"_assembly_status_mast",(0,3.8,6.38),(0,3.8,10.15),0.065,"cyan")
    ring(n+"_status_ring",0.30,0.045,(0,3.8,9.55),"amber")
    for dx,dy in ((0.25,0),(-0.25,0),(0,0.25),(0,-0.25)):
        beam(n+"_status_spoke",(0,3.8,9.55),(dx,3.8+dy,9.55),0.035,"alloy")

    # Deep facade pilasters and east cleanroom louvers strengthen the silhouette
    # while staying inside the same 23.18 x 17.18 m foundation envelope.
    for x in (-6.65,6.65):
        box(n+"_front_structural_pilaster",(0.18,0.18,4.45),(x,-3.76,3.05),"alloy",0.018)
        for z in (1.25,2.70,4.15):
            box(n+"_pilaster_signal_band",(0.24,0.20,0.085),(x,-3.78,z),"cyan",0.01)
    for y in (-1.25,1.55,3.55):
        box(n+"_east_cleanroom_louver",(0.14,0.95,2.45),(10.88,y,2.60),"alloy",0.018)
    # Roof-mounted filtration housings sit on the roof skin, with visible intake faces.
    for x in (-3.8,3.8):
        box(n+"_roof_filter_housing",(1.55,1.25,0.68),(x,2.15,6.05),"steel",0.045)
        box(n+"_roof_filter_face",(1.18,0.08,0.42),(x,1.50,6.05),"cyan",0.015)

BUILDERS = [
    ("ResearchLab",(20.18,15.18,13.2),build_research_lab),
    ("TradeExchange",(18.18,15.59,9.05),build_trade_exchange),
    ("RepairDepot",(22.18,16.18,8.727),build_repair_depot),
    ("PrecisionAssemblyHall",(23.18,17.18,10.15),build_precision_assembly_hall),
]

def main():
    summary=[]
    for name,dims,builder in BUILDERS:
        mk.reset_scene()
        materials("FRONTLINE_Q4_BATCH5_"+name)
        builder()
        out=OUT/name; out.mkdir(parents=True,exist_ok=True)
        spec={"name":name+"_Q4_Batch5","units":"m",
              "overall":{"dims":list(dims),"tol":0.03},"ground":True}
        report=check_geometry.run(spec=spec,out_path=str(out/"report.json"),verbose=True)
        result=report.get("summary",{})
        actual=report.get("overall",{}).get("size",[])
        print("Q4_BATCH5_GEOMETRY",name,json.dumps(result,sort_keys=True),actual)
        if result.get("errors",0)!=0 or result.get("warnings",0)!=0:
            raise RuntimeError(name+" failed geometry QA: "+json.dumps(result))
        if len(actual)!=3 or any(abs(float(a)-float(b))>0.03 for a,b in zip(actual,dims)):
            raise RuntimeError(name+" dimensions differ from manifest: "+str(actual))
        render_views.run(str(out),mode="clay",res=256,sheet_name="clay_sheet.png")
        render_views.run(str(out),mode="shaded",res=256,sheet_name="shaded_sheet.png")
        bpy.ops.wm.save_as_mainfile(filepath=str(out/"model.blend"),copy=True)
        summary.append({"name":name,"dimensions_m":dims,"summary":result})
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print("FRONTLINE_Q4_ARCHITECTURE_BATCH5=PASS")

if __name__=="__main__":
    main()
