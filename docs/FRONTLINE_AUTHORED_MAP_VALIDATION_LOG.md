# FRONTLINE authored-map integration — validation and issue log

**Scope:** local authored `FRONTLINE-mainmap` integration into the Unreal 5.9 gameplay world.  
**Branch:** `integration/frontline-authored-map-procedural-environment`  
**Rule:** source-level fixes are not considered verified until Unreal Editor compile and PIE evidence are recorded.

## 1. Confirmed authored inputs

The local map inventory/recovery report recorded:

- Level: `/Game/FRONTLINE_Assets/Maps/FRONTLINE-mainmap`.
- One player base marker tagged `FRONTLINE_ROLE_PLAYER_BASE`.
- One enemy base marker tagged `FRONTLINE_ROLE_ENEMY_BASE`.
- Three resource markers tagged `FRONTLINE_ROLE_RESOURCE_DEPOSIT`.
- One `SM_Template_Map_Floor` floor actor.
- Floor actor bounds: approximately 20,000 × 20,000 × 400 cm (200 × 200 × 4 m).
- Floor actor location Z ≈ -0.5 cm, so its calculated upper bound is approximately Z = 199.5 cm.
- Base/resource marker actor locations were recorded at Z = 0 cm.
- The authored map contains no completed procedural environment pass yet.

These are values from the user's local map report. The local `.umap` is not assumed to be present in GitHub unless it is explicitly committed.

## 2. Issues found and source-level response

### MAP-001 — gameplay actors copied marker Z without checking the floor surface

**Severity:** High  
**Finding:** the authored base/resource markers are at Z=0, while the known floor top is approximately Z=199.5 cm. The previous spawn path copied marker transforms directly and placed units/relays using fixed Z offsets. This could bury meshes or leave gameplay actors incorrectly grounded.

**Source response on this branch:**
- Find the authored floor and compute its upper bounds.
- Place PlayerStart at the floor top plus its intended spawn clearance.
- After applying the exact authored mesh/role, query each spawned actor's world bounds and shift its bottom to the measured floor top.
- Apply the same bounds-based grounding to Command Hubs, resource deposits, Relay beacons and units.

**Verification:** source change only. Unreal compile, viewport and PIE confirmation remain pending. The calculation assumes the floor actor bounds represent the walkable top surface; verify visually in the editor.

### MAP-002 — partial spawn failure could hide only some authored markers

**Severity:** High  
**Finding:** hiding a marker immediately after one gameplay actor spawned could leave the map in a half-converted state if a later base/resource/Relay failed.

**Source response on this branch:**
- Both Command Hubs must spawn before either base marker is hidden.
- If one base fails, destroy the other temporary gameplay base and leave the authored markers visible.
- All resource deposits must spawn; otherwise destroy the temporary deposits and bases and preserve all authored markers.
- All three Relay actors must spawn; otherwise remove the temporary Relay/deposit/base actors and preserve the authored markers.
- Hide/disable source markers only after the required base, resource and Relay actors exist.

**Verification:** source review only. Exercise failure paths in Unreal if practical; normal-path PIE is still required.

### MAP-007 — authored-map scale was not visible in the runtime log

**Severity:** Medium  
**Finding:** the local authored map's 200 m floor and approximately 198 m base separation were known from the local inventory, but the game did not report those dimensions when the authored map path started.

**Source response:** the authored-map path now logs measured floor width/height and base separation in metres, then emits a warning when it is below the 900 m floor-width / 410 m base-separation planning target. This is diagnostic only; it does not silently resize the user's level.

**Verification:** the authored-map source-contract test checks these diagnostics and passed in run 53220730012. The actual runtime log values still require PIE.

### MAP-003 — playable map scale is below the project's classic-RTS target

**Severity:** High  
**Finding:** the recovered local floor is approximately 200 × 200 m. The current classic-RTS contract describes a roughly 900 × 900 m first skirmish blockout and a 410 m separation between starting bases. The local authored base markers are about 198 m apart diagonally (from approximately -70,-70 m to +70,+70 m).

**Resolution:** not silently auto-scaled in C++. The map must be measured and redesigned as a complete authored layout before environmental dressing. Any resize must preserve coherent relationships among base footprints, resource access, Relay spacing, travel times, camera footprint, minimap, fog and A* grid. Do not scale only the floor mesh.

**Verification:** requires the local Unreal map and gameplay camera. Keep this issue open until the target theatre dimensions and marker positions are reconciled.

### MAP-004 — authored-map path has no complete environment dressing

**Severity:** Medium  
**Finding:** the authored-map branch creates gameplay actors from tagged base/resource markers and adds three Relay objectives, then bypasses the legacy procedural map. It does not yet produce the finished terrain, roads, ridges, vegetation, industrial landmarks or distant skyline described in the map design.

**Resolution:** implement a deterministic editor-time environment pass after MAP-003 is resolved. Preserve tagged strategic markers; keep roads/landforms/props clear of build pads, resource access and navigation corridors. Start with terrain and three route corridors, then add dressing.

**Verification:** not implemented yet.

### MAP-005 — legacy hard-coded asset paths do not match recovered asset root

**Severity:** Medium  
**Finding:** several legacy constructors search under `/Game/FRONTLINE/...`, while the recovered local assets are under `/Game/FRONTLINE_Assets/...`. Blindly changing paths is unsafe because the old expected asset names and the new inventory names are not proven to be one-to-one.

**Resolution:** authored markers currently provide exact mesh references for the two bases and resource deposits, avoiding those legacy lookups on this map path. For future production buildings/vehicles, build a verified asset-path manifest from the actual Asset Registry inventory and map semantic roles to exact package paths. Do not mass-rewrite paths by guessed names.

**Verification:** direct marker mesh reuse is source-reviewed; production asset mappings remain pending.


### MAP-006 — duplicate resource spawn implementation

**Severity:** Medium
**Finding:** the authored-map path and legacy theatre path initially each called `SpawnActor<AFrontlineResourceDeposit>` directly, conflicting with the existing one-path resource-spawn contract.

**Source response:** both paths now call `AFrontlineGameMode::SpawnResourceDeposit`, which owns actor creation, optional exact authored-mesh injection and initial stock configuration. The theatre path passes 1400 alloy explicitly; the authored path does the same.

**Verification:** source-contract tests passed in run 53220537274. Unreal compile/PIE remains pending.

### MAP-008 — recovered 64-asset library and authored map are local-only

**Severity:** Release blocker for reproducible packaging  
**Finding:** the GitHub repository currently contains only `Unreal/Content/README.md` under `Unreal/Content`; `Unreal/Content/FRONTLINE_Assets` and `FRONTLINE-mainmap.umap` are not present in the active branch. The local recovered package reported 2,055 files / 752.20 MB, but those files and the local asset-class inventory report have not been committed. The repository's tracked content bridge describes a separate 28-model Blender package imported under `/Game/FRONTLINE`. These two asset sets/roots must not be treated as interchangeable.

The project config still uses `/Engine/Maps/Entry` as both EditorStartupMap and GameDefaultMap. This is intentional as a safe engine entry/fallback while the local authored map is not reproducibly present in source control. The authored-map code activates only when the opened level contains the tagged markers; otherwise it falls back to the existing generated theatre.

**Resolution:** keep the repository public and do not upload the 752 MB local library blindly. Before packaging/release, verify asset provenance/licences and choose one reproducible route: (a) version the selected map/assets with appropriate size/LFS controls, or (b) provide a deterministic import/generation pipeline that recreates them. Only change the default map after the chosen map and all referenced assets exist in a clean checkout.

**Verification:** repository directory and config inspection only. A clean clone still cannot reproduce the local 64-asset authored map.

## 3. Required local validation gate

Run in this order after the source branch is synchronized:

1. Compile `FRONTLINEEditor Win64 Development` with the installed Unreal 5.9 engine.
2. Open `FRONTLINE-mainmap` and confirm the floor top, both bases and all three resource deposits visually sit on the surface.
3. Start PIE with the operation-selection flow enabled.
4. Start an operation and confirm exactly two gameplay Command Hubs, three gameplay resource deposits and three Relay beacons exist; source marker meshes are hidden only after successful conversion.
5. Confirm PlayerStart/camera starts on the player side and does not overlap the central resource field.
6. Confirm units and Relay meshes sit on the floor, Surveyors can reach their intended deposits, and navigation does not treat the floor as an obstacle.
7. Record screenshots/log lines and test at normal RTS zoom.
8. Only after these pass, proceed to map-scale redesign and procedural environment generation.

## 4. CI and merge status

- A source commit is not a successful build.
- GitHub Actions source-contract run **53220730012** passed on commit `51c8a0fae96c9e34beaff135577da9b08a7757c8`. The focused contract tests and the Unreal descriptor/source checks both completed successfully.
- The new `tests/test_frontline_authored_map_spawn_contract.py` checks bounds-based grounding, safe spawn ordering, cleanup on required actor failure and exact mesh-injection APIs.
- The legacy resource stock tests were updated to verify the shared `SpawnResourceDeposit` helper and explicit 1400-alloy stock for both authored and theatre maps.
- This is a **source-contract CI pass only**. It is not a C++ compile, Unreal Editor test, PIE test or Android build.
- No APK cook/package, Android install, physical-device test or full match playtest is claimed here.
- Keep the integration PR as Draft until the local compile and PIE gate is complete.

## 5. Evidence and related design references

- `docs/GENERALS_REFERENCE_RESEARCH_AR.md` — Arabic study of classic RTS flow, economy, camera, map and interface principles.
- `docs/GENERALS_BUILDING_REFERENCE_MATRIX.md` — translates building roles into original FRONTLINE architecture.
- `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` — gameplay-camera, map-scale and production acceptance contract.
- `docs/ART_DIRECTION_BIBLE.md` — material, lighting, silhouette and Android visual rules.
- `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md` — current environment modules and their actual gameplay limitations.
- `docs/FRONTLINE_GENERALS_STYLE_MAP_DESIGN.md` — Desert Front design blueprint (currently in its separate design Draft PR).

## 6. Change discipline

- Never move the user's authored markers manually as a workaround.
- Never auto-save or rewrite a user's map from an inventory script.
- Never add thousands of hand-placed props.
- Never merge a source-only fix as if it were editor-tested.
- Keep a clear distinction between implemented, source-reviewed, compiled, PIE-tested and Android-tested states.
