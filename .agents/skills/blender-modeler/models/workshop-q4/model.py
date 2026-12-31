import math
import modelkit as mk

# Q4 hero-study for the existing FRONTLINE Workshop.
# All geometry remains inside the established 22 x 16 m building envelope
# and below the existing 11 m roofline. This is a separate editable study,
# not yet the production GLB replacement.

mk.reset_scene()

MATS = {
    "concrete": mk.material("FL_Workshop_Concrete", (0.56, 0.56, 0.51), roughness=0.91, metallic=0.02, variation=0.09, bump=0.08, scale=22),
    "cladding": mk.material("FL_Workshop_PaleCladding", (0.68, 0.69, 0.63), roughness=0.70, metallic=0.12, variation=0.08, bump=0.05, scale=26),
    "steel": mk.material("FL_Workshop_StructuralSteel", (0.31, 0.37, 0.37), roughness=0.38, metallic=0.82, variation=0.06, bump=0.04, scale=30),
    "alloy": mk.material("FL_Workshop_LightAlloy", (0.62, 0.67, 0.63), roughness=0.31, metallic=0.88, variation=0.05, bump=0.025, scale=34),
    "dark": mk.material("FL_Workshop_CoatedGraphite", (0.095, 0.115, 0.115), roughness=0.48, metallic=0.50, variation=0.07, bump=0.04, scale=24),
    "glass": mk.material("FL_Workshop_CoatedGlass", (0.12, 0.25, 0.27), roughness=0.22, metallic=0.20, variation=0.035, bump=0.01, scale=18, transmission=0.12, coat=0.22),
    "amber": mk.material("FL_Workshop_AmberServiceMark", (0.78, 0.39, 0.10), roughness=0.53, metallic=0.24, variation=0.06, bump=0.03, scale=28),
}

def box(name, size, location, material="steel", bevel=0.025, rotation=(0, 0, 0)):
    obj = mk.box(name, size, location=location, rotation=rotation)
    obj.data.materials.append(MATS[material])
    mk.finish(obj, bevel=bevel, segments=3 if bevel >= 0.02 else 1, angle=32)
    return obj

def cylinder(name, radius, depth, location, material="steel", rotation=(0, 0, 0), segments=20, radius_top=None):
    obj = mk.cylinder(
        name, radius, depth, location=location, rotation=rotation,
        segments=segments, radius_top=radius_top
    )
    obj.data.materials.append(MATS[material])
    mk.finish(obj, bevel=0.012 if radius > 0.05 else 0.006, segments=2, angle=38)
    return obj

# 1) Foundation, main mass and roof. Ground pivot remains at (0,0,0).
box("BaseFoundation", (22.18, 16.18, 0.70), (0.0, 0.0, 0.35), "concrete", 0.09)
box("LowerPerimeterPlinth", (21.4, 15.4, 0.18), (0.0, 0.0, 0.78), "alloy", 0.035)
box("MainProductionHall", (16.0, 10.5, 6.30), (0.0, 0.0, 3.85), "cladding", 0.10)
box("MainRoofDeck", (16.55, 10.95, 0.32), (0.0, 0.0, 7.16), "dark", 0.06)
box("RoofEdgeFront", (16.35, 0.18, 0.20), (0.0, -5.43, 7.39), "alloy", 0.025)
box("RoofEdgeRear", (16.35, 0.18, 0.20), (0.0, 5.43, 7.39), "steel", 0.025)

# 2) Unequal side service wings: distinct from the central production hall.
for side, label, mat in ((-1, "West", "steel"), (1, "East", "cladding")):
    x = side * 8.68
    box(label + "ServiceWing", (1.72, 8.35, 4.85), (x, 0.05, 3.125), mat, 0.07)
    box(label + "WingRoof", (1.92, 8.65, 0.26), (x, 0.05, 5.58), "dark", 0.035)
    for y in (-2.9, 0.0, 2.9):
        box(label + "WingServicePanel", (0.08, 1.45, 2.10), (x + side * 0.90, y, 3.2), "alloy", 0.018)
        for z in (2.45, 3.05, 3.65):
            cylinder(label + "WingPanelFastener", 0.035, 0.05,
                     (x + side * 0.955, y, z), "amber",
                     rotation=(0, math.pi / 2, 0), segments=12)

# 3) A deeply layered production portal, recessed gate and segmented shutter.
for side in (-1, 1):
    x = side * 4.72
    box("ProductionPortalPillar", (0.46, 0.42, 5.75), (x, -5.36, 3.58), "steel", 0.055)
    box("PortalOuterCheek", (0.22, 0.20, 5.28), (x + side * 0.31, -5.54, 3.55), "alloy", 0.025)
    for z in (1.35, 2.15, 2.95, 3.75, 4.55, 5.35):
        box("PortalAmberMarker", (0.10, 0.065, 0.34), (x + side * 0.25, -5.67, z), "amber", 0.012)
box("PortalHeader", (9.95, 0.44, 0.42), (0.0, -5.37, 6.48), "alloy", 0.045)
box("PortalRecess", (8.90, 0.16, 4.65), (0.0, -5.23, 3.72), "dark", 0.035)
box("ShutterTopHousing", (8.80, 0.34, 0.48), (0.0, -5.35, 6.02), "steel", 0.045)
for index in range(9):
    x = -4.0 + index * 1.0
    box("ShutterVerticalRib", (0.075, 0.105, 4.15), (x, -5.33, 3.58), "alloy", 0.012)
for x in (-3.9, -2.7, -1.3, 0.0, 1.3, 2.7, 3.9):
    for z in (1.72, 5.45):
        box("ShutterLatch", (0.12, 0.055, 0.12), (x, -5.28, z), "amber", 0.012)

# 4) Structural facade ribs and separated cladding fields.
for side in (-1, 1):
    for y in (-3.6, 0.0, 3.6):
        box("FacadeStructuralRib", (0.28, 0.34, 5.85), (side * 7.76, y, 3.72), "steel", 0.035)
for z, material in ((1.45, "dark"), (2.05, "alloy"), (5.65, "steel")):
    box("FacadeHorizontalBelt", (15.45, 0.12, 0.12), (0.0, -5.34, z), material, 0.012)
for x in (-6.35, 6.35):
    box("FrontGlazedServiceBay", (1.45, 0.14, 1.12), (x, -5.34, 4.45), "glass", 0.025)
    box("GlazedBayFrame", (1.68, 0.12, 1.36), (x, -5.40, 4.45), "dark", 0.03)

# 5) An overhead service gantry in front of the hall; it stays within the yard.
for side in (-1, 1):
    x = side * 5.50
    box("OverheadGantryLeg", (0.38, 0.42, 7.55), (x, -6.72, 4.475), "alloy", 0.045)
    box("GantryFoot", (0.78, 0.70, 0.22), (x, -6.72, 0.79), "dark", 0.03)
box("OverheadGantryHeader", (11.45, 0.48, 0.42), (0.0, -6.72, 8.20), "steel", 0.045)
box("GantryTopSafetyRail", (11.20, 0.10, 0.11), (0.0, -6.72, 8.47), "amber", 0.02)
box("GantryTrolleyBody", (1.55, 0.95, 0.62), (1.25, -6.72, 7.88), "dark", 0.07)
for x in (0.72, 1.78):
    cylinder("GantryTrolleyWheel", 0.17, 0.18, (x, -6.72, 8.16), "alloy",
             rotation=(math.pi / 2, 0, 0), segments=16)
box("GantryHoistHousing", (0.72, 0.58, 0.46), (1.25, -6.72, 7.38), "amber", 0.04)
box("GantryLiftCable", (0.055, 0.055, 1.25), (1.25, -6.72, 6.52), "dark", 0.008)
box("GantryServiceHook", (0.32, 0.18, 0.16), (1.25, -6.72, 5.86), "alloy", 0.025)

# 6) A maintenance catwalk on the east flank, with brackets and two rail levels.
box("EastServiceCatwalkDeck", (1.18, 6.4, 0.18), (9.93, 0.1, 4.62), "dark", 0.035)
for y in (-3.0, -1.5, 0.0, 1.5, 3.0):
    box("CatwalkDeckGrate", (0.88, 0.10, 0.035), (9.93, y, 4.73), "alloy", 0.008)
    box("CatwalkOuterPost", (0.13, 0.13, 1.10), (10.43, y, 5.16), "steel", 0.012)
    box("CatwalkInnerPost", (0.13, 0.13, 1.10), (9.43, y, 5.16), "steel", 0.012)
for x in (9.43, 10.43):
    box("CatwalkUpperRail", (0.13, 6.2, 0.13), (x, 0.1, 5.70), "alloy", 0.015)
    box("CatwalkMidRail", (0.13, 6.2, 0.10), (x, 0.1, 5.25), "steel", 0.012)
for y in (-2.5, 2.5):
    box("CatwalkCantilever", (1.20, 0.18, 0.16), (9.25, y, 4.48), "amber", 0.02)

# 7) A separate west-side pipe gallery, visibly different from the catwalk.
for y in (-3.25, 0.0, 3.25):
    box("WestPipeRackUpright", (0.20, 0.20, 4.75), (-9.60, y, 3.075), "steel", 0.025)
    for z in (1.45, 2.35, 3.25, 4.15):
        box("WestPipeRackArm", (0.90, 0.17, 0.13), (-9.25, y, z), "alloy", 0.018)
for z, material in ((1.45, "steel"), (2.35, "amber"), (3.25, "alloy"), (4.15, "dark")):
    box("WestServicePipe", (0.14, 6.4, 0.14), (-9.46, 0.0, z), material, 0.03)

# 8) Three roof service modules: each has an enclosure, louvers and an access lip.
for index, x in enumerate((-4.2, 0.0, 4.2)):
    box("RoofVentHousing", (1.75, 1.35, 0.56), (x, 1.5, 7.55), "steel", 0.045)
    box("RoofVentBase", (1.88, 1.46, 0.12), (x, 1.5, 7.25), "dark", 0.022)
    for fin in range(6):
        y = 0.98 + fin * 0.20
        box("RoofVentLouver", (1.44, 0.075, 0.12), (x, y, 7.87), "alloy", 0.012)
    box("RoofVentAccessPanel", (0.42, 0.09, 0.26), (x + 0.56, 0.84, 7.55), "amber", 0.018)

# 9) Two tapered exhaust stacks with a broad cap and service rings.
for side in (-1, 1):
    x = side * 6.75
    cylinder("ExhaustStack", 0.70, 4.00, (x, 4.0, 8.775), "steel", segments=24, radius_top=0.53)
    cylinder("ExhaustStackFoot", 0.82, 0.22, (x, 4.0, 6.96), "dark", segments=24)
    cylinder("ExhaustStackCap", 0.66, 0.20, (x, 4.0, 10.825), "alloy", segments=24)
    cylinder("ExhaustStackRim", 0.59, 0.10, (x, 4.0, 10.975), "amber", segments=24)

# 10) Access stair at the front-left corner. Each step overlaps its stringer.
for index in range(7):
    y = -7.20 + index * 0.34
    z = 0.75 + index * 0.22
    box("AccessStairStep", (0.82, 0.42, 0.18), (-8.80, y, z), "alloy", 0.025)
for x in (-9.20, -8.40):
    box("AccessStairStringer", (0.11, 2.65, 1.55), (x, -6.20, 1.48), "steel", 0.02)

# 11) A raised asymmetrical roof monitor breaks the long flat roof silhouette.
# It stays inside the original roof footprint and below the existing exhaust-stack height.
box("RoofProcessMonitorCore", (6.40, 5.00, 1.24), (-2.0, 0.60, 7.91), "steel", 0.07)
box("RoofProcessMonitorCrown", (6.72, 5.28, 0.24), (-2.0, 0.60, 8.58), "dark", 0.035)
box("RoofMonitorFrontGlassBand", (5.72, 0.12, 0.62), (-2.0, -1.96, 7.96), "glass", 0.025)
box("RoofMonitorFrontFrame", (6.08, 0.16, 0.84), (-2.0, -1.96, 7.96), "alloy", 0.025)
for x in (-4.25, -3.50, -2.75, -2.0, -1.25, -0.50, 0.25):
    box("RoofMonitorMullion", (0.075, 0.10, 0.70), (x, -2.055, 7.96), "dark", 0.012)
# Side service fins give the monitor different faces from front, rear and side.
for side in (-1, 1):
    x = -2.0 + side * 3.08
    for y in (-1.0, 0.5, 2.0):
        box("RoofMonitorSideFin", (0.13, 0.20, 0.92), (x, y, 7.98), "alloy", 0.018)
# A small rear access module and stepped cover, not another identical roof vent.
box("RoofMonitorRearServicePanel", (2.2, 0.16, 0.82), (-2.0, 3.16, 7.98), "dark", 0.025)
box("RoofMonitorRearAccessInset", (1.6, 0.08, 0.48), (-2.0, 3.27, 7.98), "cladding", 0.015)
box("RoofMonitorAccessCanopy", (2.55, 0.65, 0.16), (-2.0, 3.24, 8.48), "amber", 0.02)

# 12) A broad rear service wall with separate loading and air-handling zones.
# Major trim sits on the measured back face (Y=+5.25); no footprint extension.
for x in (-7.2, -3.6, 0.0, 3.6, 7.2):
    box("RearFacadeStructuralRib", (0.24, 0.22, 5.65), (x, 5.31, 3.82), "steel", 0.028)
for z, mat_name in ((1.28, "dark"), (2.12, "alloy"), (5.92, "steel")):
    box("RearFacadeHorizontalBelt", (15.5, 0.20, 0.14), (0.0, 5.31, z), mat_name, 0.016)

# A large rear material/service door, distinct from the main production shutter.
box("RearServiceDoorFrame", (4.05, 0.20, 4.05), (0.0, 5.31, 3.35), "alloy", 0.04)
box("RearServiceDoorRecess", (3.72, 0.10, 3.72), (0.0, 5.42, 3.35), "dark", 0.025)
for index in range(9):
    x = -1.60 + index * 0.40
    box("RearServiceDoorRib", (0.075, 0.08, 3.45), (x, 5.49, 3.35), "steel", 0.012)
for x in (-1.82, 1.82):
    box("RearServiceDoorJamb", (0.14, 0.12, 3.82), (x, 5.48, 3.35), "amber", 0.018)

# Two large air-treatment bays add scale and functional hierarchy to the blank rear wall.
for x in (-5.35, 5.35):
    box("RearAirHandlerHousing", (2.55, 0.22, 1.95), (x, 5.32, 4.92), "dark", 0.035)
    box("RearAirHandlerFace", (2.28, 0.10, 1.68), (x, 5.45, 4.92), "steel", 0.025)
    for index in range(7):
        z = 4.25 + index * 0.22
        box("RearAirHandlerLouver", (2.05, 0.09, 0.095), (x, 5.52, z), "alloy", 0.012)
    for side in (-1, 1):
        xx = x + side * 1.18
        for z in (4.2, 5.65):
            cylinder("RearAirHandlerFastener", 0.045, 0.07, (xx, 5.53, z),
                     "amber", rotation=(90, 0, 0), segments=12)

# Rear service conduits connect the air bays to the rooftop equipment.
for x in (-5.35, 5.35):
    box("RearDuctVertical", (0.52, 0.58, 1.45), (x, 5.78, 6.63), "alloy", 0.035)
    box("RearDuctElbow", (0.52, 0.90, 0.48), (x, 5.57, 7.20), "steel", 0.03)
    box("RearDuctInspectionPlate", (0.34, 0.10, 0.52), (x, 6.09, 6.55), "amber", 0.015)
    for z in (6.15, 6.95):
        box("RearDuctClamp", (0.68, 0.68, 0.09), (x, 5.78, z), "dark", 0.018)

# 13) Small functional surface layers: recessed service labels, vents and anchor plates.
for side in (-1, 1):
    x = side * 7.96
    for z in (1.55, 2.70, 3.85, 5.00):
        box("FrontServicePanelFrame", (0.78, 0.13, 0.48), (x, -5.32, z), "dark", 0.02)
        box("FrontServicePanelInset", (0.61, 0.065, 0.31), (x, -5.43, z), "cladding", 0.012)
        for bolt in (-0.25, 0.25):
            cylinder("FrontServicePanelBolt", 0.035, 0.055, (x + bolt, -5.49, z),
                     "amber", rotation=(90, 0, 0), segments=10)

