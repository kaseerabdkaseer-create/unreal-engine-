# FRONTLINE — Execution Matrix and Acceptance Gates (Phases 1–6)

**Audit date:** 28 December 2026  
**Engine:** Unreal Engine 5.9 / C++  
**Active branch:** `feature/air-domain-wraith-flight`  
**Pull request:** [#3](https://github.com/kaseerabdkaseer-create/unreal-engine-/pull/3) (open, not merged)  
**Product target:** Android ARM64, landscape, offline single-player, local saves, AI rival.  
**Original feature reference:** `kaseerabdkaseer-create/FRONTLINE-NEW.-` / Godot `main`.

> This matrix distinguishes source implementation from engine and device acceptance. Green Python Source Contract checks do not prove UnrealHeaderTool, UnrealBuildTool, a C++ game-module build, Editor launch, playable match or APK.

**Match save schema:** v17 (construction worksite data introduced in v16; frozen match-result reason and final team scores added in v17).

## Executive status

| Phase | Current source implementation | What remains to close acceptance |
|---|---|---|
| 1. Godot → Unreal parity | **Partial.** Core RTS, economy, building, army, objectives, career summary, preferences subset, doctrines and five original theatre coordinate sets are represented in Unreal C++. | Full feature-by-feature inventory and parity closure; original training/tutorial flow, full profile/continue/player journey, complete language/audio settings and all remaining interface flows are not fully ported. |
| 2. RTS gameplay foundation | **Source foundation implemented.** Camera, touch/mouse selection and orders, groups, formations, waypoints, minimap, fog/navigation grids and six theatre choices. | Compile and test in Unreal; validate real Android touch ownership, viewport ratios, pathing, obstacles, movement and minimap in a live match. |
| 3. Economy and logistics | **Source systems implemented.** Credits/Alloy/Energy, market, upkeep/income, finite deposits, Surveyor cargo, Relay income, storage, rival economy and capacity-loss fixes. Five deposits (1,400 Alloy each) are spawned for each theatre. | Balance and edge-case playtests; verify delivery routes and deposits on all maps, then save/load in Unreal. |
| 4. Building and construction | **Source systems implemented.** Ten building types, placement/footprints/validation, costs, rotation, move/dismantle/salvage, construction progress and Engineer worksite support. | Unreal collision/nav test, real path-to-worksite and placement tests, build/refund/salvage balance, and Android touch validation. |
| 5. Army and production | **Source systems implemented.** Eight roles, Workshop/Hangar queues, capacity reservation, rally/cancel/refund, rival production, Wraith air domain/fuel/service and three command doctrines. | Compile and validate all recipes, queue contention, role balance, air movement/parking and AI combat in runtime. |
| 6. Objectives and results | **Source systems implemented.** Five operation profiles, three difficulty levels, Relay capture/hold, Command Hub defeat, timeout scoring, win/loss/draw transitions, and persistent career totals/recent results and frozen result snapshots (schema v17). | Run each operation and each result path in Unreal; verify result UI, career persistence and resume behavior on Android. |

## Phase 1 — Godot feature parity

The Godot source is a specification/reference only; Unreal gameplay is newly written in C++.

| Godot feature group | Unreal counterpart / state |
|---|---|
| RTS camera, touch/mouse input, selection and movement | `FrontlineRTSCameraPawn`, `FrontlinePlayerController`; source includes touch/mouse, marquee, multi-select, groups, formations and waypoints. |
| Unit roles, combat and veterancy | `FrontlineUnit`, `FrontlineSurveyorUnit`; eight roles represented, with role-specific stats and three veterancy ranks. |
| Resources, income, upkeep, trade and Surveyor logistics | `FrontlineEconomySubsystem`, `FrontlineEconomySimulationSubsystem`, `FrontlineSurveyorUnit`; finite map deposits, cargo and storage rules. |
| Buildings, placement and construction | `FrontlineBuildSubsystem`, `FrontlineBuilding`; ten facilities and Engineer-assisted worksite flow. |
| Workshop/Hangar production | `FrontlineProductionSubsystem`; queues, ETA, cancellation/refund, rally and supply reservations. |
| Operations and result scoring | `FrontlineObjectiveSubsystem`; five operation profiles, timeout resolution and central result transition. |
| Maps/theatres | `FrontlineGameMode`, `FrontlineOperationWidget`; all five original theatre coordinate sets plus the additional Cinder Basin blockout choice. Full unique terrain/art acceptance is not complete. |
| Career | `FrontlineCareerSubsystem`; totals and latest ten match records stored locally. |
| Player preferences | `FrontlinePreferencesSubsystem`; graphics quality, camera multiplier and edge-pan toggle; desktop-only fullscreen/VSync application guarded from Android. |
| Command doctrines | `FrontlineCommandDoctrineSubsystem`; Atlas, Northwatch and Bastion passive effects are selectable and saved per match. |
| Tutorial, full onboarding, complete locale/audio/profile flow | Not yet parity-closed; retain as explicit Stage 1 gaps rather than treating source files as proof of completion. |

### Original theatre data

The Unreal theatre catalogue includes the five original Godot theatre identities: Relay Plateau, Frostline, Redstone, Greenbelt and Harbor District. Cinder Basin is an additional Unreal blockout choice. Each catalogue entry provides its own start positions, three Relay positions and five finite resource-deposit positions. Each deposit is initialized with 1,400 Alloy. The coordinate conversion uses the current FRONTLINE Unreal world scale; this is a data/layout port, not proof of final terrain, art, obstacle fidelity or full match balance.

### Command doctrines now wired into gameplay

- **Atlas Logistics:** +12% Alloy and Energy resource income; upkeep is not multiplied.
- **Northwatch Recon:** +610 cm friendly unit vision; no rival bonus.
- **Bastion Engineering:** 10% reduction to player building Alloy/Energy cost; adjusted costs are used for payment, refund and saved building cost.

### Career and preferences

- `FRONTLINE_Career` stores matches, wins, losses, draws and the latest ten completed match records, including operation, result reason, duration, scores and UTC timestamp. Results are recorded only when the operation transitions out of Ongoing.
- `FRONTLINE_Preferences` stores graphics quality, camera speed multiplier and edge-scroll setting. Fullscreen/VSync are only applied outside Android. Language, audio-volume controls and the complete original preferences page remain outstanding.

## Phase 2 — RTS gameplay foundation

- Camera supports pan/zoom and minimap focus; mouse and touch command paths exist in source.
- Selection includes individual, drag marquee, additive selection and role/type selection. Control groups, Stop/Hold, Line/Column/Wedge formations, rally points and queued waypoints are represented.
- Fog of War and A* navigation use a 110×110 grid, 1,000 cm cells and 55,000 cm map half-extent; construction placement has a 53,000 cm bound and the camera bound is 55,000 cm.
- The six theatre choices are horizontally scrollable for touch. The five original maps use their own coordinate sets; Cinder Basin remains an additional blockout.
- Remaining: real Android input tests, actual Unreal collision/pathing, formation spacing and live-game UX acceptance.

## Phase 3 — Economy and logistics

- Player and rival maintain separate resource/economic state: Credits, Alloy and Energy, market stock/price, passive and facility income, upkeep, Relays, storage and finite deposits.
- Five deposit nodes are placed per theatre, each starting at 1,400 Alloy. Surveyors carry cargo and deliver to valid friendly Command Hub/Warehouse storage.
- Storage-capacity reduction no longer deletes current inventory: excess stock remains spendable while new income is capped until stock falls below capacity.
- Disabled friendly units no longer drain Energy upkeep. Resource bundles are checked before spending so a failed bundle is atomic.
- Remaining: runtime economy balance, AI economy stress tests and end-to-end save/load.

## Phase 4 — Buildings and construction

- Ten building types have grid footprints, site validation, cost and capacity checks, placement preview, construction, move/rotate, dismantling and salvage.
- Player construction supports an Engineer assignment and a persisted worksite. Baseline construction rate continues; an Engineer at the site adds 0.65 and a nearby friendly Surveyor adds 0.20. A disabled construction site pauses progress. Reassignment/rebinding is supported after save/load.
- Bastion doctrine applies its adjusted costs before spend, and the adjusted costs are stored for later refund/accounting.
- Rival facility construction retains its autonomous planning path.
- Remaining: compile and runtime verification of collisions, actor overlap, pathing to each worksite, interrupted builders and all placement failure/refund cases.

## Phase 5 — Army and production

- Eight unit roles: Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard and Wraith.
- Workshop/Hangar queues use cost/time, ETA, cancellation/refund, rally, production reservations and army capacity checks. Disabling a unit releases live supply capacity while queued production remains reserved.
- Wraith uses a separate air movement domain, Hangar parking, fuel, automatic return and service/repair.
- Rival AI maintains a separate economy and production/combat planning. Skyguard air-defence behavior and adaptive economic research have source-contract coverage.
- Three command doctrines modify resource income, vision or construction costs; current selection is part of match save state.
- Remaining: Unreal runtime balance and queue contention tests; AI strategy and Wraith behavior require live match verification.

## Phase 6 — Objectives and results

- Five operation profiles: Relay Belt, Blackout Protocol, Supply Line, Frontier Hold and Frontier Survey.
- Three difficulty choices: Casual, Standard and Veteran.
- Relay contest/capture/hold, Command Hub destruction/disablement, match timer, timeout score, victory, defeat and draw are represented in the objective subsystem.
- A single guarded result transition records the completed match once. Local career data keeps total W/L/D and the latest ten results.
- Remaining: full playthrough per operation and difficulty, every win/loss/draw reason, reconnect/resume, and career persistence on device.

## Verification that has actually succeeded

- GitHub Actions Source Contract run: [52226908178](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52226908178) — success on the branch after the doctrine, theatre, career and preferences source-contract changes.
- The workflow checks Unreal project/source structure and Python source contracts, not actual UE C++ compilation or gameplay.
- Related asset pipeline validation: [run 52215143590](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52215143590) — Blender generation/asset checks for 27 GLB, 27 editable BLEND, 27 PNG previews and manifest.
- Newest verified source changes remain on the feature branch; PR #3 remains open and unmerged.

## Blocking acceptance gates before phases 1–6 can be called release-closed

1. A complete Unreal Engine 5.9 environment must run UnrealHeaderTool and UnrealBuildTool against the FRONTLINE game module.
2. Launch the project in Unreal Editor and complete a full operation from deployment through result screen.
3. Exercise all six theatre choices, five operations, three difficulties, all ten building types and eight unit roles.
4. Save, close, relaunch and load; test migration from older save versions and career/preferences persistence.
5. Test Android ARM64 landscape input, display scaling, memory, sustained frame rate, thermal behavior and resume on a physical device.
6. Package and install an APK and verify a full match plus save/load.

**Acceptance decision:** phases 2–6 have broad source implementations and passing source-contract coverage; they are not yet runtime-accepted. Phase 1 remains partial until the entire original feature inventory (including tutorial/player journey/localization/audio) has an explicit parity decision and validation. No APK or successful Unreal game-module build is claimed.

## Latest acceptance update — 30 Dec 2026

- Source-contract and UHT private-Blueprint-visibility regression tests passed on feature-branch commit `7b298f2ca6c46e758fd2471e154bbd9f6c595b2e`: [run 52665304628](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52665304628).
- UnrealBuildTool compiled successfully from the Unreal Engine 5.9 source in [run 52665167503](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52665167503).
- The complete FRONTLINEEditor Linux Development target is being compiled in [run 52665167394](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52665167394). Its engine setup and UBT steps passed; the FRONTLINEEditor compilation is still in progress at the latest check.
- No successful Unreal game-module compile, Unreal Editor asset import, Android Development target build, playable FRONTLINE APK or full gameplay/save-load device acceptance is claimed yet. The independently built 3D catalog APK is not the Unreal game.
