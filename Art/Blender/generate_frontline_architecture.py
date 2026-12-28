import bpy, math, os, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "build")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system="METRIC"
# Select an engine enum supported by the installed Blender build.
engine_items = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
if "BLENDER_EEVEE_NEXT" in engine_items:
 scene.render.engine = "BLENDER_EEVEE_NEXT"
elif "BLENDER_EEVEE" in engine_items:
 scene.render.engine = "BLENDER_EEVEE"
else:
 raise RuntimeError("No supported Eevee render engine is available: " + ", ".join(sorted(engine_items)))
scene.render.resolution_x=1600; scene.render.resolution_y=900; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.world.color=(0.025,0.035,0.05)
def mat(n,c,metal=0,rough=.5,emit=None):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1)
 p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 if emit: p.inputs["Emission Color"].default_value=(*emit,1); p.inputs["Emission Strength"].default_value=1.8
 return m
M={"hull":mat("FL_CeramicGraphite",(.105,.145,.17),.72,.32),"panel":mat("FL_TitaniumPanel",(.29,.36,.39),.68,.38),
"dark":mat("FL_RecessRubber",(.025,.04,.05),.18,.72),"concrete":mat("FL_CompositeConcrete",(.31,.34,.32),.12,.82),
"amber":mat("FL_SafetyAmber",(.95,.34,.055),.28,.4),"cyan":mat("FL_SignalCyan",(.025,.58,.72),.25,.28,(.02,.55,.8)),
"glass":mat("FL_OpticGlass",(.015,.12,.17),.7,.12),"white":mat("FL_Identification",(.72,.78,.75),.25,.4),
"green":mat("FL_ServiceGreen",(.12,.34,.25),.55,.42)}
def col(n):
 c=bpy.data.collections.new(n); scene.collection.children.link(c); return c
ACTIVE=None
def move(o):
 for c in list(o.users_collection): c.objects.unlink(o)
 ACTIVE.objects.link(o); return o
def bev(o,w=.05):
 b=o.modifiers.new("Production edge radii","BEVEL"); b.width=w; b.segments=2
 o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
def box(n,loc,dim,ma,r=.04):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if ma:o.data.materials.append(ma)
 if r:bev(o,min(r,min(dim)*.2))
 return move(o)
def cyl(n,loc,rad,depth,ma,verts=24,rot=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=rad,depth=depth,location=loc,rotation=rot or (0,0,0))
 o=bpy.context.object;o.name=n
 if ma:o.data.materials.append(ma)
 bev(o,.02);return move(o)
def build_repair():
 global ACTIVE
 ACTIVE=col("SM_RepairServiceDepot")
 box("Foundation",(0,0,.25),(15,12,.5),M["concrete"],.12)
 box("Workshop",(0,1,3),(12.8,7,5.5),M["hull"],.16);box("RoofCrown",(0,1,5.9),(13.3,7.35,.35),M["panel"],.08)
 for i,x in enumerate([-4,0,4]):
  box("BayFrame_%d"%i,(x,-2.62,2.45),(3.45,.32,4.15),M["panel"],.06)
  box("BayInset_%d"%i,(x,-2.8,2.42),(2.92,.08,3.62),M["dark"],.02)
  for s in [-1,1]:box("BayGuide",(x+s*1.35,-2.88,2.4),(.09,.07,3.35),M["amber"],.02)
  for j in range(5):box("DoorRib",(x,-2.91,.85+j*.68),(2.7,.045,.045),M["panel"],.01)
  box("BaySignal",(x,-2.94,4.65),(.48,.06,.12),M["cyan"],.02)
 box("PartsAnnex",(5,3.1,1.65),(3,3.4,2.5),M["green"],.08)
 box("PartsAnnexRoof",(5,3.1,2.95),(3.2,3.6,.18),M["panel"],.04)
 for x in [-4.7,-2.3,2.3,4.7]:
  box("RoofHVAC",(x,2.3,6.45),(1.1,1,.72),M["dark"],.07)
  for k in range(4):box("HVACFin",(x-.36+k*.24,2.3,6.83),(.07,.8,.08),M["panel"],.015)
 box("ServiceGantry",(0,-1.7,5.15),(10.4,.22,.22),M["amber"],.04)
 for x in [-4.8,4.8]:box("GantryPost",(x,-1.7,3.6),(.18,.18,3),M["amber"],.03)
 for x in [-5.5,5.5]:box("CornerBumper",(x,-4.8,.65),(.65,.65,.8),M["dark"],.08)
 for x in [-6.15,6.15]:cyl("UtilityPipe",(x,1.5,2.4),.12,4.1,M["amber"])
 box("IdentityPlate",(0,-3.02,5.15),(2.4,.08,.42),M["dark"],.03);box("IdentityLight",(0,-3.08,5.16),(1.5,.04,.12),M["cyan"],.02)
def build_supply():
 global ACTIVE
 ACTIVE=col("SM_SupplyDepot")
 box("Foundation",(0,0,.22),(14,12,.44),M["concrete"],.12)
 box("WarehouseCore",(0,1,2.8),(10.5,7.8,5),M["hull"],.12);box("WarehouseRoof",(0,1,5.42),(11,8.2,.3),M["panel"],.07)
 for s in [-1,1]:
  for i in range(13):box("WallRib",(s*5.29,-2.5+i*.57,2.8),(.09,.07,4.4),M["panel"],.015)
 for i,x in enumerate([-3,0,3]):
  box("DockFrame_%d"%i,(x,-3,2),(2.55,.28,3.2),M["amber"],.05)
  box("DockRecess",(x,-3.17,2),(2.18,.08,2.8),M["dark"],.02)
  box("DockDoor",(x,-3.23,1.95),(1.9,.05,2.5),M["green"],.02)
  for k in range(4):box("DockSlat",(x,-3.27,.95+k*.55),(1.8,.035,.035),M["panel"],.008)
  box("DockLamp",(x,-3.25,3.78),(.34,.08,.13),M["cyan"],.02)
 box("LoadingCanopy",(0,-4.35,4.35),(11.8,2.5,.28),M["panel"],.06)
 for x in [-5.2,5.2]:box("CanopyColumn",(x,-4.8,2.3),(.22,.22,4),M["amber"],.03)
 box("LoadingApron",(0,-6.2,.08),(13,2.6,.16),M["concrete"],.02)
 for x in [-3.6,0,3.6]:
  box("Skylight",(x,1,5.64),(2.4,3.4,.12),M["glass"],.03);box("VentBase",(x,3.7,5.85),(1.2,1,.38),M["dark"],.05)
 for x in [-4.1,4.1]:
  for y in [2.4,3.8]:
   box("CargoCrate",(x,y,.95),(1.6,1.25,1.4),M["green"],.07)
   for k in range(4):box("CrateRib",(x-.58+k*.38,y-.64,.95),(.06,.05,1.15),M["panel"],.015)
 box("IdentityPlate",(0,-3.42,4.25),(2.8,.08,.36),M["dark"],.03);box("IdentityLight",(0,-3.48,4.25),(1.8,.04,.1),M["amber"],.015)
def build_comms():
 global ACTIVE
 ACTIVE=col("SM_CommunicationsHub")
 box("Foundation",(0,0,.2),(12,11,.4),M["concrete"],.1)
 box("OperationsBase",(0,0,2.2),(8.8,7.5,3.7),M["hull"],.12)
 box("UpperControlDeck",(0,1,4.45),(6.6,5.4,1.35),M["panel"],.09)
 box("PanoramicGlass",(0,-1.78,4.45),(5.7,.07,.78),M["glass"],.02)
 for x in [-2.7,-1.8,-.9,0,.9,1.8,2.7]:box("WindowMullion",(x,-1.84,4.45),(.045,.05,.82),M["amber"],.01)
 box("Mast",(0,1.3,7.7),(.62,.62,5.6),M["dark"],.05)
 for z in [6,7.4,8.8,10]:cyl("MastCollar",(0,1.3,z),.46,.16,M["amber"],20)
 cyl("MastTip",(0,1.3,10.9),.16,1.6,M["panel"],16)
 for x,y,z,rot in [(-2.2,1.4,7.2,-.25),(2.2,1.4,8.3,.25)]:
  cyl("DishMount",(x,y,z),.16,.65,M["panel"],16)
  cyl("SignalDish",(x,y,z+.45),.92,.13,M["white"],32,(rot,0,0))
  cyl("DishFeed",(x,y-.1,z+.8),.12,.42,M["cyan"],16)
 for x in [-2.1,2.1]:
  box("SolarPanel",(x,-.1,5.25),(2.2,1.7,.12),M["glass"],.03)
  for k in range(5):box("SolarCellLine",(x-.85+k*.42,-.1,5.33),(.025,1.55,.018),M["cyan"],.004)
 for x in [-3.4,3.4]:
  cyl("BeaconBase",(x,2.5,4),.32,.45,M["dark"],20);cyl("BeaconLens",(x,2.5,4.35),.2,.28,M["cyan"],20)
 for x in [-4.55,4.55]:cyl("CableConduit",(x,1.7,2.2),.11,3.5,M["amber"],16)
 for i in range(8):box("AccessStep",(2.9,-2.8+i*.35,.25+i*.19),(1.2,.4,.18),M["panel"],.02)
 box("IdentityPlate",(0,-1.9,2.6),(2.7,.08,.38),M["dark"],.03);box("IdentityLight",(0,-1.96,2.6),(1.8,.04,.1),M["cyan"],.015)
builders=[("RepairServiceDepot",build_repair),("SupplyDepot",build_supply),("CommunicationsHub",build_comms)]
objs={}
for name,fn in builders:
 before=set(bpy.data.objects);fn();objs[name]=[o for o in bpy.data.objects if o not in before]
 for o in objs[name]:o["AssetName"]=name;o["Units"]="meters";o["Pivot"]="center_xy_ground_z0"
for name,items in objs.items():
 bpy.ops.object.select_all(action="DESELECT")
 for o in items:o.select_set(True)
 bpy.context.view_layer.objects.active=items[0]
 bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,name+".glb"),export_format="GLB",use_selection=True,export_apply=True,export_yup=True,export_materials="EXPORT",export_cameras=False,export_lights=False)
# Overview scene: reposition models and add display plinths.
ACTIVE=col("PREVIEW_ONLY")
for i,(name,_) in enumerate(builders):
 offset=(i-1)*19
 box("PreviewPlinth_"+name,(offset,0,-.35),(16,14,.7),M["dark"],.1)
 for o in objs[name]:
  o.location.x+=offset
  for c in list(o.users_collection):c.objects.unlink(o)
  ACTIVE.objects.link(o)
bpy.ops.object.camera_add(location=(35,-48,32));cam=bpy.context.object;cam.name="PreviewCamera"
cam.rotation_euler=(Vector((0,0,4))-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=65
scene.camera=cam;move(cam)
for n,loc,power,size in [("Key",(4,-18,28),5200,18),("Fill",(-22,-4,16),3300,14),("Rim",(0,18,24),4800,12)]:
 bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=n;l.data.energy=power;l.data.shape="DISK";l.data.size=size
 l.rotation_euler=(Vector((0,0,3))-l.location).to_track_quat("-Z","Y").to_euler();move(l)
scene.render.filepath=os.path.join(OUT,"FRONTLINE_Architecture_Overview.png");scene.view_settings.view_transform="AgX"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"FRONTLINE_Architecture_Workbench.blend"))
print("FRONTLINE_BLENDER_EXPORT=PASS")
