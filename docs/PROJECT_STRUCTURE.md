# Project structure

This repository contains one Unreal game project only.

| Path | Purpose |
|---|---|
| `Unreal/FRONTLINE.uproject` | The single Unreal Engine 5.9 project descriptor |
| `Unreal/Config/` | Engine, Android and input configuration |
| `Unreal/Source/FRONTLINE/` | The single C++ runtime module and gameplay systems |
| `Unreal/BuildScripts/` | GLB and texture import into Unreal |
| `assets/branding/` | Project identity and menu artwork |
| `assets/environment/` | Source environment models and texture atlases |
| `tools/blender/` | Original model generator and Blender pipeline |
| `docs/` | Game design, art direction, UI flow and production status |
| `.agents/skills/` | Agent guidance for game-development tasks |
| `.github/workflows/` | Build checks, preflight checks and asset generation |

No other game descriptor, runtime, scene system or engine export is part of this repository.
