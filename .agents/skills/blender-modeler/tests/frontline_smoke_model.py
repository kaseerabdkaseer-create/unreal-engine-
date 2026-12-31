import bpy
import modelkit as mk

mk.reset_scene()

def finish(obj, name, color, metallic, roughness):
    obj.name = name
    obj.data.materials.append(
        mk.material(
            name + "_PBR",
            color,
            roughness=roughness,
            metallic=metallic,
            variation=0.10,
            bump=0.08,
            scale=18.0,
        )
    )
    mk.finish(obj, bevel=0.055, segments=3)
    return obj

foundation = finish(
    mk.box("Foundation", (8.0, 6.0, 0.45), location=(0.0, 0.0, 0.225)),
    "Foundation", (0.48, 0.49, 0.47), 0.02, 0.88
)
hall = finish(
    mk.box("MainHall", (5.8, 4.2, 3.10), location=(0.0, 0.0, 2.0)),
    "MainHall", (0.42, 0.45, 0.43), 0.42, 0.56
)
roof = finish(
    mk.box("RoofCap", (6.2, 4.5, 0.34), location=(0.0, 0.0, 3.72)),
    "RoofCap", (0.10, 0.12, 0.12), 0.68, 0.42
)
for index, x in enumerate((-1.7, 0.0, 1.7)):
    window = finish(
        mk.box(
            "FrontWindow_%02d" % index,
            (1.05, 0.10, 1.15),
            location=(x, -2.145, 2.25),
        ),
        "FrontWindow_%02d" % index, (0.10, 0.24, 0.27), 0.18, 0.24
    )
