# FRONTLINE use notes for game-developer

This vendored skill is a broad cross-engine implementation companion, not the authority for
Unreal Engine 5.9 specifics.

For FRONTLINE:
- Use `unreal-cpp-gameplay`, `unreal-blueprints`, `unreal-enhanced-input`,
  `unreal-behavior-trees`, `unreal-niagara` and `unreal-packaging` first for their matching
  Unreal tasks.
- Treat examples in `unity-patterns.md` and Unity-specific sections of
  `performance-optimization.md` as cross-engine background only. Do not copy Unity APIs into UE.
- The generic `unreal-cpp.md` reference contains legacy input patterns; use Enhanced Input
  instead of legacy Axis/Action mappings in UE 5.9.
- Do not adopt a 60 FPS target, multiplayer architecture, ECS framework or plugin just because
  this skill mentions it. Measure FRONTLINE's actual Android device tier and project needs first.
- Keep the project's architecture, art bible, Android budgets and QA acceptance gates above
  generic recommendations.
