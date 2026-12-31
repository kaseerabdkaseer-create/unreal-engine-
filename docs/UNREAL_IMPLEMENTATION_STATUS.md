# FRONTLINE — Unreal implementation status

Updated: 30 December 2026

## Authoritative project direction

- Engine: Unreal Engine 5.9 / C++.
- Target: Android ARM64, landscape only; offline single-player, local save and AI rival.
- Active development branch: `feature/air-domain-wraith-flight`.
- Pull request: [#3](https://github.com/kaseerabdkaseer-create/unreal-engine-/pull/3), open and not merged.
- Godot `main` in `FRONTLINE-NEW.-` is the source reference/archive; Unreal gameplay is independently implemented in C++.
- Current match-save schema: v18.
- Five original theatre coordinate sets, each with three Relays and five finite deposits, are represented; Cinder Basin is an additional Unreal blockout choice.
- Three selectable command doctrines, local career totals/recent matches and a persistent preferences subset have been added to the source.
- The latest 28-model Blender package passed generation, GLB, PBR and mobile-geometry checks in run 52753264845 (Artifact 18242113202); Unreal Editor import and in-game visual acceptance remain unverified.
- Product design target: 46 distinct buildable buildings (16 shared + 10 unique for each of three command doctrines). Current Unreal source implements ten building types; the other 36 remain planned, not implemented.
- Army organization, reserve groups, decisive-force muster and strategic abilities remain design-only in `docs/FRONTLINE_ARMY_ORGANIZATION_AND_STRATEGIC_ABILITIES_AR.md`; no C++ implementation is claimed. The controller already has four tactical quick-selection groups (`ControlGroups[4]`), formations and waypoints; the new force assignment/reserve layer must remain separate from those quick groups.
- `StrategicSystemsComplex` is now the eleventh building mesh in the validated 28-model Blender package; its GLB/PBR pass and Artifact 18242113202 are confirmed. Unreal C++ runtime mapping and gameplay implementation remain pending.
- Updated source-contract run [52753422675](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52753422675) passed after the 28-asset importer and test contracts were synchronized.

## Current stage state — phases 1–7

See [PHASES_1_TO_6_EXECUTION_MATRIX.md](PHASES_1_TO_6_EXECUTION_MATRIX.md) and [PHASE_7_EXECUTION_MATRIX.md](PHASE_7_EXECUTION_MATRIX.md) for the feature-by-feature implementation and acceptance gates.

| Stage | Current source state | Final acceptance |
|---|---|---|
| 1. Godot → Unreal parity | Partial; RTS, economy, construction, army, operations, career subset, preferences subset, doctrines and original map coordinate sets are represented | Tutorial/onboarding, full player journey, complete localization/audio/preferences and every remaining Godot feature still require explicit parity decisions |
| 2. RTS gameplay foundation | Camera, touch/mouse input, selection, orders, groups, formations, waypoints, minimap, 110×110 fog/navigation grid and six theatre choices implemented in source | UE compile, live Editor match, physical Android touch/pathing/viewport tests |
| 3. Economy | Player/rival economy, market, upkeep, storage, Surveyor logistics, three Relay income and five 1,400-Alloy deposits per theatre implemented in source | Runtime balance, storage edge cases, full save/load and AI stress test |
| 4. Construction | Ten current C++ building types, placement validation, construction timer, Engineer worksite assignment and v16 worksite persistence; 11 building meshes exist in the art package, but StrategicSystemsComplex is not runtime-mapped; product target is 46 types | Runtime collision, navigation, interrupted-builder and Android placement tests |
| 5. Army and production | Eight unit roles, Workshop/Hangar queues, capacity reservation, air domain, rival production and three command doctrines implemented in source | Runtime production/air/AI balance and save/load |
| 6. Objectives and results | Five operation profiles, three difficulty choices, Relay/Command Hub objectives, timeout score, one-time result transition and local career history implemented in source | Complete playthrough of each operation/result path and device persistence |
| 7. General and research | General ranks/XP, skill points, CP/Convoy, three one-time abilities, three doctrines, player Armor/Optics/Logistics research, three veterancy ranks, recent career history and schema v18 persistence implemented in source | Full Unreal 5.9 compile; verify lab/power gates, purchases, effects, old/new save migration and progression over complete Android matches |

## Implemented source foundations

- Unreal descriptor, Runtime module, targets, GameMode, PlayerController, oblique RTS camera and HUD.
- Android-focused touch flow plus mouse/keyboard editor controls: individual/marquee/additive selection, one/two-finger camera movement/zoom, minimap focus, four control groups, Stop/Hold, Line/Column/Wedge, queued waypoints and contextual attack/repair.
- 110×110 Fog of War and A* navigation grids; 1,000 cm cells and 55,000 cm map half-extent. Camera and build bounds are aligned to the expanded theatre layout.
- Five original Godot theatre coordinate sets (Relay Plateau, Frostline, Redstone, Greenbelt and Harbor District), plus Cinder Basin as a sixth Unreal blockout choice. Each theatre spawns three Relay points and five finite Alloy deposits at 1,400 Alloy each.
- Eight unit roles with role-specific movement/impact/engagement values, integrity and three veterancy ranks.
- Player economy: Credits/Alloy/Energy, atomic resource bundles, stock-sensitive market, ledger, income/upkeep, finite Alloy deposits, Surveyor cargo/delivery, Relay income, storage and automatic surplus sale. Player and rival inventories are preserved if storage capacity falls; incoming production is capped to free space.
- Ten building types, grid footprints, site validation, cost/capacity checks, placement preview, rotate/move/dismantle/salvage and construction progress. Friendly facilities can receive an Engineer worksite assignment; baseline progress continues, an Engineer adds 0.65 and a nearby Surveyor adds 0.20. Worksite requirement and location are saved.
- Workshop/Hangar production queues, resource and army-supply reservation, cancellation/refund, progress, rally, aircraft parking, Wraith fuel and Hangar service.
- Rival AI economy, expansion/production queues, role-aware combat, visible-contact responses, Skyguard air-defence posts and adaptive economic research.
- Five operation profiles, three difficulties, six theatre choices, Relay contest/capture/hold, Command Hub defeat, timeout scoring, victory/defeat/draw and HUD result state.
- Three selectable command doctrines: Atlas (+12% resource income), Northwatch (+610 cm friendly vision) and Bastion (-10% player building cost); doctrine selection is persisted with the match.
- Local career save stores match/W/L/D totals and the latest ten completed results. Result records are written once on the final transition; local preference save stores quality, camera speed and edge-pan choice.
- Versioned local world/economy/units/buildings/Relays/fog/operations/queues/rival state and player research, now schema v18 including frozen final scores and result reason.

## Latest verified source-contract changes

- Disabled friendly units no longer drain Energy upkeep or occupy active army supply; disabled rival units also release active army supply.
- Reduced storage capacity does not delete existing player/rival resources; new income is capped while inventory is above the new limit.
- Disabled units no longer receive base timeout-score points.
- Player construction supports an Engineer worksite; baseline progress continues, Engineer/Surveyor presence accelerates progress, and worksite state is saved.
- Original theatre coordinates and five finite deposits per theatre are represented; fog/navigation/camera/build bounds were expanded to cover remote outposts.
- Career result recording is guarded against repeat transitions; doctrines and the preference subset have dedicated source-contract tests.
- GitHub Actions Source Contract [run 52228072627](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52228072627) passed on current branch commit 4153fcd015694118142da05d53f37d90736e7711 after the current doctrine/map/career/preferences and schema-v17 source-contract slice.

## Verification that has actually succeeded

- The Source Contract workflow validates project descriptor, Android-only target, file/include structure and Python assertions over selected gameplay contracts.
- The 27-model Blender generation/GLB/PBR/mobile-geometry checks previously passed on [run 52215143590](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52215143590).
- These checks do **not** prove the FRONTLINE C++ game module compiles or that the game is playable.

## Not yet verified or delivered

- The FRONTLINE C++ game module has **not** been compiled using a complete Unreal Engine 5.9 installation / UnrealHeaderTool / UnrealBuildTool.
- Unreal Editor has **not** been launched with this project; no live match has been demonstrated.
- Save/load and legacy migrations have not been runtime-tested.
- There is **no playable packaged build and no Android APK yet**.
- Android touch, sustained frame pacing, memory, thermal performance, install/start/resume and physical-device acceptance remain outstanding.
- The 27 original meshes are not a claim of final production art; Unreal Editor import is unverified, and final materials, polish, animation, lighting, sound and complete localization remain incomplete.
- The five original theatre coordinate sets are represented, but finished per-theatre terrain, obstacles and art fidelity are not yet runtime-accepted.
- Full original tutorial/onboarding and complete language/audio/profile settings remain Stage 1 parity gaps.
- Source tests are not Unreal C++ compilation or gameplay simulation tests.

## Verification boundary

A green Source Contract run proves only that the checked source structure and Python assertions pass. It does not prove that UnrealHeaderTool, UnrealBuildTool, the FRONTLINE C++ module, Editor, packaged Android build or device runtime succeeds.

## Historical implementation log

The dated entries below preserve the sequence of earlier implementation slices. Some early entries intentionally describe the schema, asset count, branch and verification state at their historical date; the authoritative current values are those in the header above.

## Systems added after the initial status entry

- Three unit veterancy ranks, experience gain through abstract engagement/repair, limited movement/impact bonuses and local persistence.
- Grid-based Fog of War (56×56), live vision from friendly units/buildings/owned Relays, persistent exploration, minimap filtering and screen overlay.
- Click/tap minimap camera focus.
- Touch/mouse Market widget with single-lot Alloy/Energy buys and sells backed by the authoritative economy; visible market stock, capacity, price and failure reason.
- Touch/mouse Build catalogue, building placement preview, grid validation, rotation and confirm/cancel controls. The preview is non-operational, excluded from placement collision checks and saving, and can be moved by touch before confirmation.
- Scrollable Workshop/Hangar production panel, queue progress, cancellation/refund and visible Production HUD action (P shortcut).
- General command panel for rank promotion and one-point supply convoy (J shortcut), with unavailable actions disabled.
- HUD objective panel shows friendly/rival Relay counts and operation victory/defeat result.
- HUD information for General rank/Command Points, power shortage, selected unit veterancy/integrity and construction/integrity state. Relay counts for both teams and a clear victory/defeat banner are visible when the operation ends.
- Save validation rejects unsupported schema versions and saves from a different map; temporary placement previews are not saved.
- Touch cancel cleanup and unified Escape handling for build/market panels.

The market/build/production/General panels, touch placement flow and logistics distances are covered by the source-contract workflow. These checks validate source structure and expected features only. No Unreal C++ game-module compile, runtime launch or APK has been confirmed.


## Android-only, economy and mission parity work

- Unreal project target platforms are explicitly Android-only; the source-contract workflow rejects any additional platform target.
- Touch-first HUD labels no longer show keyboard shortcuts. Building placement includes on-screen Rotate and Cancel touch targets. Build, Market, Production and General panels adapt to landscape viewport height; their long catalogues/actions scroll.
- A central capacity subsystem enforces a new **40-point Army Supply ceiling** and a **24-facility global ceiling**, plus facility-specific limits. Command Hub provides 12 supply, completed Workshop +8, Hangar +6 and Warehouse +4, subject to the 40-point cap. Unit supply weights are role-based (1–4). Queue orders reserve supply before resource spending; if supply capacity later falls, over-cap queues pause instead of deleting existing units.
- The cap values are new FRONTLINE design choices. The audited Godot source did not contain one global unit/building cap. The current capacity enforcement is implemented for the friendly player production/build flow; full AI-side economy/build/queue parity is still future work.
- Facility costs and construction times now use the current Godot rules: Workshop 210/120/12s, Generator 115/85/9s, Extractor 135/45/9s, Relay 100/125/8s, Bastion 230/150/11s, Research Lab 210/135/15s, Hangar 265/170/15s, Warehouse 190/95/13s and Trade Exchange 260/110/14s (Alloy/Energy/time).
- Unit recipes now match the audited source: Surveyor 95/30/5s, Engineer 140/65/7s, Sentinel 190/100/9s, Bulwark 300/165/13s, Aegis 225/145/11s, Vanguard 325/155/16s, Skyguard 285/175/15s, Wraith 420/260/22s. Advanced roles are blocked until a completed Research Lab exists; Wraith is Hangar-only.
- Starting Relay Belt economy is 1,000 Credits, 620 Alloy and 360 Energy. Base storage is 5,000 Alloy/Energy, each Warehouse adds 1,600. Market starts with 1,200 stock for Alloy and Energy, and stock-sensitive quotes use 50–500 quantity increments in steps of 50. Price curves are based on the audited Godot code.
- Passive income, Generator/Extractor income, per-role unit upkeep, per-building upkeep, Relay Alloy/Energy income and Trade Exchange surplus sale have been aligned to the current source constants. These systems have static/source checks but have not yet been runtime-tested in a full engine build.
- The operation subsystem now defines all five mission profiles, including Relay Belt, Blackout Protocol central Relay, Supply Line, Frontier Hold and Frontier Survey opening delay. It supports Command Hub victory/defeat, objective hold victory, match time limit, timeout scoring and draw. The GameMode exposes an operation profile setting and applies the correct starting resources and mission-specific starting bonus units.
- The Android HUD shows a mission countdown and displays timeout scores with victory/defeat/draw. Save schema v7 persists the selected difficulty alongside operation id, elapsed mission time, and original building model heights, while older save records receive safe defaults.

- The rival now has a live independent Credits/Alloy/Energy economy, facility-derived income/power demand, grid-checked facility expansion, team-aware Surveyor logistics, economic research, and a 40-point team army-supply ceiling. It now selects Sentinel/Bulwark/Aegis/Vanguard from currently visible contacts, queues ground combat production with resource/supply reservation and timed progress, pauses when power or supply is insufficient, and saves/restores queue progress in local Save schema v15. Its director assigns Bulwark toward visible buildings, restricts Skyguard to visible Air-domain targets, and keeps Aegis near a damaged frontline ally. Remaining AI work includes broader strategic adaptation, additional rival production/building decisions, and live valuation of every rival asset in timeout scoring.
- Added a touch-first Android deployment screen with five image-first operation cards and three difficulty choices (Casual, Standard, Veteran). The world and mission systems start only after the player confirms the selection; difficulty affects objective timing/resources and rival economy growth.

- **Still pending:** choosing between multiple distinct maps (the deployment screen currently labels the single playable theatre, Frontier Test Range); full five-map geometry/art; advanced rival unit queues and research strategy; the full doctrine/research menu and all Godot career/report screens; final production-grade vehicle/building art, animations, sound and localization.

## Latest verification boundary

- Latest GitHub Actions source-contract workflow: PASS.
- Latest Android toolchain presence preflight: PASS.
- Latest hosted-runner preflight: PASS.
- These results check source contracts and environment presence only. They are **not** a compile of the FRONTLINE C++ module against a full Unreal Engine installation, an Unreal Editor/runtime session, a real Android device test or a built APK.

## Generals-inspired feature phase defined

- Added `docs/GENERALS_INSPIRED_FEATURE_BLUEPRINT.md`, a feature-by-feature implementation and acceptance blueprint based on the Generals manual's documented RTS patterns: battlefield + contextual command deck, power/money meters, minimap, production queues, builders, supply collection, upgrades, General progression and faction/doctrine asymmetry.
- The blueprint maps those patterns to original FRONTLINE terminology and Android touch interactions. It explicitly prohibits copying the source game's art, screenshots, names, UI artwork, audio or exact expressive layout.
- Requested delivery order is now: **A)** complete classic RTS gameplay feature set and image-first Android UI; **B)** original 3D assets, Blender cloud pipeline, animation, lighting, sound and realism; **C)** full Unreal C++ compilation and Android APK/device QA; **D)** additional FRONTLINE world-specific features; **E)** public download website.
- The blueprint is a design/acceptance specification, not proof that Phase A is complete. The current gameplay branch remains a partial foundation; missing systems and compile/runtime blockers are listed in the document.

- Added a separate General Skill Point system alongside Command Points. First-time Relay objective captures grant 100 General XP and one skill point, once per Relay ID; they do not farm from repeated ticks.
- Added three support ability unlocks: Logistics Efficiency (+25% Surveyor gather rate), Field Service (+25% Engineer repair rate) and Industrial Planning (+10% production speed). The General touch panel shows XP, available skill points, Command Points, active bonuses and unlock states.
- Save schema v7 persists General XP, skill points, unlocked abilities, building model heights, the independent rival Credits/Alloy/Energy ledger, and fractional income/energy carry. Prior save versions retain safe defaults.
- The three support skill unlocks are implemented in source and covered by the latest source-contract workflow; runtime/visual confirmation still needs the full Unreal build.

## Concurrent Phase A + Phase B progress — 27 Dec 2026


### Android deployment and difficulty selection

- Added `UFrontlineOperationWidget` with five image-first operation cards. It loads the matching Blender Texture2D previews and uses a visual fallback tile until the Unreal Editor asset import is performed.
- Added three difficulty buttons: Casual, Standard and Veteran. The deployment screen is scrollable and keeps the Deploy button available at the bottom.
- `AFrontlineGameMode` no longer spawns the development map immediately when selection is enabled. It waits until the player confirms the operation and difficulty, then configures objective rules, sets the rival economic profile and spawns the match.
- Difficulty is stored in save schema v8 and restored with the mission.
- The deployment UI currently offers one playable theatre, Frontier Test Range. A true multi-map selector with distinct map layouts and preview maps is still pending.

### Phase A — gameplay and visual UI
- Power is now a live output-versus-demand balance, not only a warning. A shortage reduces the production rate; the Industrial Planning support unlock is applied to the same production-rate calculation. Queue time remaining uses the current combined multiplier.
- Building and production catalogues now construct image-first rows: preview thumbnail, short name and cost. If the Texture2D has not yet been imported into Unreal, the card shows a compact 3D placeholder rather than a blank area.
- Unreal's import script now imports PNG previews as Texture2D assets under `/Game/FRONTLINE/Previews`, normalizes building/vehicle mesh names to `SM_...`, and checks that all 19 meshes and 19 preview textures are present.
- Vehicle and building models use ground-centred pivots. Initial units, factory output and restored units are placed at the same ground plane; cube fallback units are lifted by half their height. Facility model heights are preserved in save schema v8.
- The new image-first UI and source contracts are checked by GitHub Actions. This is still a source-contract check, not an Unreal C++ compilation or device run.



### Pre-match operation and difficulty selection

- The existing image-first `FrontlineOperationWidget` now presents all five available operation profiles before the development world is spawned.
- The screen clearly identifies the only currently playable theatre as `FRONTIER TEST RANGE`; it does not display fictional map choices while only one map blockout exists.
- Added three selectable rival-economy difficulties: Casual, Standard and Veteran.
- Difficulty is applied before the scenario spawns. It changes objective hold duration and mission time limit, and configures the independent rival economy (income, expansion cadence, starting ledger and logistics Surveyor ceiling).
- Selected difficulty is persisted and restored in local Save schema v8.
- The operation selection flow uses one widget and one GameMode start path; no parallel duplicate selection screen remains.
- GitHub Actions source-contract checks now validate the five operation cards, three difficulty options, theatre label, GameMode start route and v7 save fields. This is still a source-contract check, not an Unreal Editor/runtime test.

### Rival economy and independent base growth

- Added `UFrontlineRivalEconomySubsystem` as a separate world simulation, not a wrapper around the player's economy.
- The rival maintains its own Credits, Alloy and Energy balances, storage caps, passive income, Generator output, Extractor yield, Trade Exchange Credits income and power demand.
- It selects the next economic facility from a priority plan (Generator, Extractor, Warehouse, Workshop, Research Lab, Hangar, Trade Exchange, then support/defensive facilities), checks its own per-type and 24-building limits, finds a clear grid location around the rival Command Hub, and starts a visible construction site using the same original building meshes and construction durations.
- Rival surveyor logistics use finite resource deposits and deliver cargo to the rival ledger and rival Command Hub/Warehouse, never the player's storage. The development map now spawns a second nearby Alloy deposit beside the rival base so rival logistics does not depend on the player's distant resource field. Idle rival Surveyors are reassigned to valid deposits.
- The rival produces up to two independent Surveyor logistics units from its completed Workshop, paying its own Credits/Alloy/Energy. Player General skill bonuses are explicitly not applied to rival surveyor gathering.
- Resource balances and fractional credit/Alloy/energy carry are stored in local save schema v8. Loading older saves uses safe zero carry defaults.
- This is an initial economy-and-logistics loop. Casual/Standard/Veteran difficulty profiles now tune rival starting resources, income multiplier, construction cadence and Surveyor cap. Advanced rival unit-production queues, technology/upgrade decisions and full strategic adaptation remain in Phase A.


### Rival economic research

- A completed rival Research Lab now accrues its own Research Points. Research progress pauses if the Lab is not operational or the rival has no stored Energy.
- The rival purchases four economic/logistics upgrade tracks from its own Credits, Alloy, Energy and Research Points:
  - Alloy Refinement: up to two levels, each increasing Extractor/alloy income by 12%.
  - Power Management: up to two levels, each reducing facility/unit Energy demand by 8%.
  - Logistics Coordination: one level, adding one Surveyor to the selected difficulty's logistics cap.
  - Industrial Automation: up to two levels, reducing the rival's facility expansion cooldown by 10% per level.
- Upgrades are bought sequentially and wait when the rival cannot afford their full cost. No player wallet or General skills are used.
- Research points and all four upgrade levels are saved/restored in local Save schema v8.

### Phase B — original Blender asset kit
- The cloud Blender workflow has now successfully generated and validated **19 original models**: 10 buildings/facilities, 8 unit/vehicle roles (Surveyor, Engineer, Sentinel, Bulwark, Aegis, Vanguard, Skyguard and Wraith), plus one Alloy resource outcrop. The outcrop is wired into the world deposit actor with a grounded engine-native fallback.
- Each model is shipped as a GLB runtime interchange mesh, an editable `.blend` source project, and a PNG preview. The latest verified brighter PBR artifact contains 19 GLB + 19 editable BLEND + 19 PNG + manifest (58 files, 54,331,420 bytes).
- Each material now has packed 256×256 Base Color, Roughness and tangent-space Normal maps, and each mesh component is smart-UV-unwrapped before export. The PBR validator opens every GLB and confirms embedded base-colour, roughness and normal textures, one combined Static Mesh and a mobile triangle budget (2,572–10,092 triangles per asset). A brighter rerender pass is complete: increased exposure, brighter mid-tone industrial palette, three-point studio lighting plus a sun fill, and a lighter steel preview floor. The latest 19 preview images were inspected as a contact sheet.
- These are first-pass stylized industrial assets; they are **not final high-detail production art**. The existing PBR maps are present; remaining art tasks are LODs, collision review, animation, final environment art and mobile performance budgeting.
- The C++ actors now reference stable `SM_...` asset paths and keep a visible blockout fallback when the models are not imported.
- The UE Interchange importer is ready to bring meshes and preview textures into `/Game/FRONTLINE`. It has **not yet been run in a complete Unreal Engine 5.9 Editor environment**, so no `.uasset` import is claimed yet.

### Current verification
- Latest source-contract workflow: PASS, including the five-operation / three-difficulty deployment screen.
- Latest Android toolchain presence preflight: PASS.
- Latest hosted-runner preflight: PASS.
- Latest Godot regression check: PASS; the original Godot branch remains unchanged.
- Latest 19-model Blender generation, embedded PBR validation, mobile triangle-budget validation and brighter preview archive: PASS (58-file archive, 54.3 MB).
- Not yet done: full Unreal Engine 5.9 module compilation, Editor Interchange import, runtime playtest, real Android device test, or APK packaging.


## Air-domain vertical slice — 28 December 2026

- Added `EFrontlineMovementDomain` (Ground / Air / Naval) as a movement classification separate from the tactical unit role.
- Added explicit first-pass air states: Grounded, TakingOff, Cruising and Landing.
- Wraith now resolves to the Air movement domain. Its move orders bypass the ground A* grid and use a separate altitude-aware movement path with vertical takeoff and landing, horizontal cruise, and a safe landing on Stop/Hold.
- Ground units cannot issue an attack order against an air-domain unit unless they use the existing Skyguard anti-air role. Wraith is currently a reconnaissance VTOL and is not an attack unit.
- Naval is represented in the movement-domain contract, but water navigation, ships and carrier gameplay are not implemented. Naval move orders are explicitly held until a water-navigation system exists.
- Save schema advanced to v10. New saves preserve movement domain, air movement state and the aircraft's ground reference height. Legacy v1–v9 saves infer Wraith's Air domain from its role and use the saved unit location as its ground reference.
- Replaced the old tracked Wraith Blender generator with an original stylized VTOL aircraft silhouette: swept wings, twin ducted lift-fan housings, cockpit glazing and landing skids. The GLB compatibility path remains `/Game/FRONTLINE/Vehicles/SM_Wraith`; its asset manifest now marks `movement_domain: air`.
- Added focused static contract tests and extended Unreal source-contract / Blender CI triggers for the new feature branch.

**Verification boundary:** the first Wraith flight state machine was source-only at this point in the history. Subsequent 28 December 2026 commits added Hangar capacity and return-to-base, rival Wraith reconnaissance, conditional rival Skyguard response, and runway/apron/control-tower art generators. These newer slices are documented below. They still require the full Unreal Engine 5.9 editor/device runtime gate; source-contract checks are not gameplay acceptance.


## Classic RTS parity and production standards — 28 December 2026

- Added `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` to define camera, map scale, mixed group command, formations, fog/shroud, building presentation, asset stages, animation, lighting and Android proof.
- Added `docs/GAME_PRODUCTION_SKILLS_REGISTRY.md` to coordinate the repository's existing game-production, systems, AI, controls, art, animation, lighting, balance, performance and quality skills.
- Corrected mixed-group formation placement in `FrontlinePlayerController.cpp`: active selected units remain one group regardless of role/domain; formation slots are now oriented to travel direction and use the largest selected footprint for spacing.
- Added `tests/test_rts_group_control_contract.py` to check mixed selection, whole-selection control groups and direction-relative formations.
- The first target map is planned near 0.9 km of authored playable width, based on a community scale estimate only; the current 560 m Unreal test field remains a prototype.

**Verification boundary:** the focused tests and source-contract workflow are static checks. The oblique camera change, map expansion, real path/avoidance performance, visual assets, animation, light review and all touch feel still require full Unreal compile/editor review and target-device tests.


## Classic RTS parity and production standards — 28 December 2026

- Added `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` to define camera, map scale, mixed group command, formations, fog/shroud, building presentation, asset stages, animation, lighting and Android proof.
- Added `docs/GAME_PRODUCTION_SKILLS_REGISTRY.md` to coordinate the repository's existing game-production, systems, AI, controls, art, animation, lighting, balance, performance and quality skills.
- Corrected mixed-group formation placement in `FrontlinePlayerController.cpp`: active selected units remain one group regardless of role/domain; formation slots are now oriented to travel direction and use the largest selected footprint for spacing.
- Added `tests/test_rts_group_control_contract.py` to check mixed selection, whole-selection control groups and direction-relative formations.
- The first target map is planned near 0.9 km of authored playable width, based on a community scale estimate only; the current 560 m Unreal test field remains a prototype.

**Verification boundary:** the focused tests and source-contract workflow are static checks. The oblique camera change, map expansion, real path/avoidance performance, visual assets, animation, light review and all touch feel still require full Unreal compile/editor review and target-device tests.


## Oblique RTS camera and 900 m development theatre — 28 December 2026

- Implemented an oblique 55-degree orthographic RTS camera; its ground-view footprint is calculated from camera axes for minimap framing and fog overlay bounds.
- Camera pan follows screen-right/screen-up ground directions, and map clamping accounts for the visible camera footprint.
- Expanded the development floor and shared world bounds to 900 × 900 m (±450 m). Ground navigation and fog-of-war both use 90×90 grids with 10 m cells.
- Updated the blockout deployment layout: friendly and rival Command Hubs are approximately 410 m apart, with three Relay objectives distributed along the central route and separate local resource deposits.
- Save schema advanced to v11. It stores the fog grid width; older v1–v10 saves are interpreted as 56×56 and nearest-cell resampled into the new 90×90 discovery grid.
- Minimap focus and camera framing use the same authoritative map extent. The HUD fog overlay uses the oblique camera's ground footprint.

**Verification:** latest source-contract workflow passed, including the three focused suites. No full Unreal Engine 5.9 compile, in-Editor screenshot, physical touch test or Android profiling has been performed. The 900 m plane remains a blockout with sparse development geometry, not a completed RTS map.


## Multi-waypoint group routes — 28 December 2026

- Added a per-unit queued waypoint list with a maximum of eight pending points.
- A standard Move order replaces the current route; a Shift-right-click (desktop) or ROUTE toggle + successive taps (Android) appends points.
- Ground units independently pathfind each leg. Air units take off once and cruise through intermediate waypoints; they land only after the final point. A waypoint added during final descent resumes flight.
- Attack, repair, hold and stop clear the queued route rather than allowing stale movement to continue under a conflicting order.
- The minimap shows a route preview and waypoint markers for the first selected unit currently moving.
- SaveGame schema advanced to v12 and persists queued waypoints for moving units. Older versions load with no queued points.
- Added `tests/test_rts_waypoint_contract.py`; CI now runs it with the air-domain, mixed-group and large-map suites.

**Verification:** latest Unreal source-contract workflow passed on the feature branch. This does not constitute a complete Unreal C++ compilation, pathfinding runtime validation, Editor review or physical Android input test.


- Save/load handling for Surveyors is role-aware: when the cargo hold is empty, the current move and v12 queued route restore; when cargo is present, delivery takes priority over the saved manual route.


## Mutual fog and fair rival contact response — 28 December 2026

- Added `RivalVisibleCells` and `IsWorldLocationVisibleToRival` alongside the existing player visibility/discovery arrays.
- Recalculation reveals the player grid from friendly units/buildings/friendly Relays and the rival grid from rival units/buildings/rival Relays.
- RivalDirector collects player unit/building contacts only when the contact's current location is visible to the rival sensors.
- Rival combat-role units can respond to nearby visible contacts. Surveyors and Engineers are excluded from combat response; Wraith remains non-attacking; only Skyguard may select an air-domain target.
- A rival's active attack is cancelled when its player target moves outside current rival visibility. The unit no longer tracks the hidden actor location.
- Added `tests/test_rts_mutual_fog_contract.py` and CI invocation.

**Limitations:** the first LOS pass uses a radius to bound candidate cells and a static-geometry visibility-channel line trace per not-yet-visible cell. Moving units and Relay actors are ignored; static geometry/buildings may block sight. Heightmap-specific LOS, material-based concealment, foliage occlusion tuning and a cover/concealment bonus system are not implemented. The rival visibility grid is recalculated from live sensor actors and is not persisted; the player's explored terrain remains persisted. Full runtime and playtest verification is pending.


## Last-known-contact search memory — 28 December 2026

- RivalDirector records the location and category of player contacts only when they are currently visible to the rival sensor grid.
- When a contact is no longer visible, one nearby rival unit may search the stored location for up to 8 seconds.
- Search uses the saved `LastKnownLocation`, never the hidden actor's current transform. The search unit moves to the last-seen point and holds there; it does not attack an unseen actor.
- Memory expires after the configured window or when the weak actor reference is invalidated. It is not persisted in SaveGame; after loading, the rival must observe contacts again.
- Extended `tests/test_rts_mutual_fog_contract.py` to enforce bounded memory and stored-location-only search. Latest source-contract run 52206012475 passed with all five test suites.

**Remaining realism work:** validate the new static-geometry LOS in Unreal and on Android; add heightmap/terrain-specific occlusion, foliage/material concealment, optional player-visible last-known contact markers with age-out, and a dedicated cover/concealment gameplay stat if it improves meaningful scouting choices.


- Added command-boundary fog validation: `IssueAttackOrder` accepts an opposing target only if its current location is visible to the attacker's team. Player world-click handling rejects a hidden actor hit before using its impact point as a command destination, preventing collision queries against hidden actors from revealing their location.
- Added tests in `tests/test_rts_mutual_fog_contract.py` for direct attack visibility gating and hidden collision-hit rejection.


- Updated RTS camera bounds to query the real viewport aspect ratio through the active PlayerController, keeping camera edge clamping consistent with the minimap/fog viewport footprint. Added a source-contract test for the non-16:9 path.


- Attack-order runtime guard is symmetric: both the player and rival cancel direct attacks when an opposing target leaves the attacker's current visibility grid. Hidden collision hits are rejected before their impact point can become a movement destination.


- Improved the minimap route preview: ground units now expose their remaining A* path points for the active leg, then the queued waypoint destinations. Air units expose their direct current leg and queued destinations. The preview represents the first selected moving unit, not every squad member's individual formation path.


## Modular environment asset expansion — 28 December 2026

- Expanded the Blender source registry from 19 to 23 assets by adding four original Environment modules: RoadStraight, BridgeSpan, RockyCover and IndustrialBarrier. AlloyDeposit remains the fifth Environment item.
- The Blender package then expected 10 buildings + 8 unit/vehicle models + 5 environment/static models = 23 GLB + 23 editable BLEND + 23 PNG previews + manifest.
- Updated the Unreal Editor importer for the 23-model stage; that stage generated and validated successfully in GitHub Actions.
- Added `tests/test_frontline_environment_asset_contract.py` and wired it into the Unreal source-contract workflow.
- Added the detailed assembly and scope guide at `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md`.

## WaterSurface and 24-model asset pack — 28 December 2026

- Added `WaterSurface` to the Blender Environment registry: a 120 × 20 m blue PBR channel with sandy shoulders, pale edge strips and end banks.
- Environment count is now six: AlloyDeposit, RoadStraight, BridgeSpan, RockyCover, IndustrialBarrier and WaterSurface.
- The target package is now 10 buildings + 8 unit/vehicle models + 6 Environment models = 24 GLB + 24 editable BLEND + 24 PNG previews + manifest.
- Updated the Unreal Editor importer, Blender manifest checks and source contracts to require 24 meshes/previews and the six Environment entries. The Cinder Basin map loads `SM_WaterSurface` when imported and keeps the engine plane as a visual fallback.
- The water surface is static and uses NoCollision; the separately tagged water cut is blocked in A*, and the imported BridgeSpan opens only its own A* footprint.
- Full 24-asset Blender generation, GLB/PBR validation, artifact upload and source CI are being rerun on the latest revision. No Unreal Editor import or in-game bridge/water test has been performed.

**Verification boundary:** the latest 23-asset Blender generation, GLB/PBR validation, archive upload and Unreal Editor import have not yet been confirmed on this latest revision. These new meshes are static art modules; collision, nav links, cover bonuses and destructibility remain separate Unreal tasks.


## Theatre obstacle layout and bridge crossing — 28 December 2026

- Added three static ridge segments to each theatre. They are tagged `FRONTLINE_NavBlocker` and `FRONTLINE_LineOfSightBlocker`.
- Ground A* now includes tagged static-mesh blockers, evaluating the mesh's local bounds through its component transform so rotated obstacles close the correct cells.
- Cinder Basin gets a 120 × 20 m water-cut blockout tagged `FRONTLINE_NavBlocker`. It has no physical collision and acts as a blocked region in the custom A* grid.
- If the BridgeSpan asset is imported, the map spawns it as `FRONTLINE_NavPassable`; the navigation subsystem removes only its footprint from the blocked cells. If it is not imported, A* routes around the water cut.
- RoadStraight modules are optional visual-only approach pieces. Imported RockyCover and IndustrialBarrier modules get collision and nav/LOS blocker tags.

**Verification:** added `tests/test_frontline_theatre_layout_contract.py`. Latest source-contract run 52209677938 passed 39 focused tests over seven suites and the broader Unreal source checks.

**Limitations:** the ground plane is still flat and ground units retain fixed-height movement. The bridge is a 2D A* passability opening, not a physically tested elevated walkway. Terrain height sampling, slope movement, bridge collision/deck alignment, water material and environmental damage/cover systems remain future work.


- Tightened Cinder Basin bridge traversal: only static blockers tagged `FRONTLINE_WaterBlocker` contribute cells to a dedicated water-cut set. A `FRONTLINE_NavPassable` bridge can clear only those water cells, never unrelated ridge, building or resource blockers. Added source-contract assertions for that boundary.


## Wraith home-airbase, Hangar parking and return order — 28 December 2026

- Hangar now exposes four deterministic apron parking slots in front of the building. A slot is reserved by a Wraith home-airbase assignment and cannot be allocated twice by the same team.
- Wraith production checks assigned aircraft plus queued aircraft against the selected Hangar's four-slot capacity before spending resources. Completed aircraft spawn on their reserved apron slot rather than the generic workshop exit point.
- The Hangar production panel now reports occupied/reserved air parking and the queued-aircraft count.
- Wraith units can retain a home Hangar and parking-slot assignment, issue a real `ReturnToBase` order, take off when grounded elsewhere, cruise to their assigned apron point, and land there. If their Hangar becomes unavailable, they search for another operational friendly Hangar with a free slot; without one, they stop and land locally.
- Added a contextual `RETURN TO BASE` command for selected Wraith aircraft to the touch HUD, a keyboard shortcut, and a friendly-Hangar context command.
- Save schema v13 persists home-Hangar location and parking slot; schema v14 adds Wraith fuel. Older saves default to a full tank, while v13+ saves restore the assigned Hangar and parking slot. Older saves without a home-base assignment can select a valid Hangar when restoring a ReturnToBase order.
- Added source-contract coverage for parking capacity, slot assignment, the mobile command and save v13.

**Verification boundary:** this is a source implementation and contract-test pass only. It has not yet been compiled against a full Unreal Engine 5.9 installation or exercised in Unreal Editor / Android. The four apron slots are first-pass flat-map parking points, not a fully modeled runway, animated VTOL recovery sequence, rearm cycle (the base fuel/refuel/repair loop is now implemented in source) or air traffic controller. Do not mark the air-domain issue complete until a full skirmish proves production, takeoff, routing, RTB, landing and save/load in the actual game.


## Rival Wraith reconnaissance pass — 28 December 2026

- Rival economy now attempts air production on a separate timer after a functioning Hangar and Research Lab exist, and only while its energy balance is not in shortage.
- It can field at most two Wraith recon aircraft in this first balance pass. Each unit is spawned on a free Hangar apron point, assigned to that Hangar, and debits the rival ledger (220 Credits / 420 Alloy / 260 Energy).
- Wraith vision radius is 4,200 world units, compared with 2,400 for Surveyors and 1,750 for ordinary units. The rival director already assigns uncommitted units to relay objectives, so its Wraiths act as forward sensor aircraft; they are not allowed to attack.
- An airborne unit given Hold now rises/maintains cruise altitude over its current position. Stop still initiates a local landing, and ReturnToBase still routes to a Hangar.

**Not yet complete:** the rival can now conditionally produce up to two Skyguards when a player aircraft is visible in rival sensor coverage, and the existing director can target visible Air-domain contacts with Skyguard. A dedicated intercept mission loop, fuel/rearm/repair cycle, animated VTOL visuals and full in-Editor/device acceptance are still missing. The player and rival use the same Wraith model; rival air production remains source-only until the full project is run.

- If a player aircraft enters rival sensor coverage, the rival can now produce up to two Skyguards from an operational Workshop (with a working Research Lab and available resources). Production is threat-triggered rather than unconditional; the existing rival director assigns Skyguards to visible air contacts, and the unit combat contract permits only Skyguard to attack Air-domain units.


## Airfield visual kit expansion — 28 December 2026

- The original asset pack expands from 24 to **27 models**: 10 building/facility meshes, 8 vehicle/aircraft meshes and 9 static environment meshes.
- Added `AirfieldRunway` (24 × 90 m), `AirfieldApron` (46 × 38 m with four painted aircraft stands) and `AirTrafficControlTower` (glass observation cab, radar dish and beacons) to the procedural Blender generator.
- Updated manifest validation, the Unreal Interchange importer, Android mesh-budget checks, asset contract tests and the kit documentation to expect 27 GLBs, 27 editable `.blend` sources and 27 preview textures.
- The three modules now auto-attach to a Hangar actor as optional child StaticMeshComponents when construction completes: the apron is placed to align its four painted stands with the calculated Wraith parking points, the runway extends beyond the taxi apron, and the control tower is placed beside the Hangar. They follow Hangar relocation and rotation and are hidden during construction and placement preview.
- The child props remain static visuals with NoCollision. The build subsystem now separately reserves an oriented axis-aligned envelope for the apron, runway and tower when placing or moving a Hangar: it rejects overlaps with existing buildings/Hangars, resource deposits and map edges, and rejects new buildings inside an existing Hangar reservation. This reservation is based on the current 21 m apron, 85 m runway and 34 m offset tower layout.
- **Important boundary:** this reservation affects building placement only. It does not add collision to the meshes, block ground-unit navigation, create runway physics/landing collision, add radar gameplay or make the tower interactive. Wraith movement still uses its four calculated parking points. A full Unreal Editor overlap/scale test and device acceptance remain required.

- Follow-up geometry check corrected the runway visual centre from 62 m to 85 m in front of Hangar. With the 21 m-centred apron and 19 m half-depth, the runway's 45 m half-length now starts at the apron far edge rather than overlapping the four aircraft stands. A source contract locks this spacing.


## Verified Blender delivery and apron/runway spacing — 28 December 2026

- GitHub Actions Blender run `52215143590` completed successfully on source revision `4897b2603edbcf2d773d5b734ad15f58f0afe655`: generation, GLB validation, PBR-map validation, mobile geometry metadata validation and artifact upload all passed.
- Uploaded artifact: `frontline-original-blender-assets` (artifact ID `18018251667`), 78,607,323 bytes. It contains exactly 27 GLBs, 27 editable `.blend` sources, 27 PNG previews and one manifest (82 files total). SHA-256: `b1dc524962c40cec7b5930516e6ba77e767ffced8039d92a942fbdbf9fe40610`.
- Manifest totals 180,528 triangles across the 27 source meshes; the most complex individual asset is AirfieldRunway at 15,336 triangles / 7,776 vertices. Wraith is 9,152 triangles / 4,640 vertices. These counts are asset metadata, not a measured runtime frame-rate result.
- Corrected Hangar composition: the apron centre sits 21 m forward and is 38 m deep; its far edge is 40 m from the Hangar reference centre. The 90 m runway centre now sits 85 m forward, so its near edge is also 40 m. Four apron markings align with the four code parking slots to within the first-pass placement tolerance.
- The follow-up source-contract workflow passed on commit `d55adb8c228b5940e2305ad23107a0cbc45680de`, including the Hangar child-visual contract and runway/apron separation check. This still does not replace a full Unreal Editor build or Android runtime test.


## Wraith fuel reserve and Hangar service loop — 28 December 2026

- Wraith fuel begins at 100 and burns while airborne: 0.35 units/s during cruise and 0.55 units/s during vertical take-off/landing.
- At 55 fuel (55%), the aircraft automatically issues ReturnToBase. At 0.35 fuel/s this preserves about 1.41 km of cruise range (before vertical take-off/landing burn), enough for the current 900 × 900 m theatre diagonal. The return preserves its currently assigned parking slot at its home Hangar; if unavailable, the aircraft searches another friendly operational Hangar with a free slot.
- When grounded in its assigned Hangar parking point, fuel refills at 10 units/s and integrity repairs at 6 integrity/s. The service state is shown in the selected-Wraith HUD panel as FUEL, RETURNING TO HANGAR or REFUELING / REPAIRING.
- A tank reaching zero before the aircraft can get home triggers a local landing via StopMovement; it does not teleport or create free fuel. Disabled wrecks are not revived by Hangar service.
- Save schema v14 persists the fuel level. v13 and earlier saves load aircraft with a full tank; home-Hangar/slot data remains guarded by the v13 field gate.
- Source-contract and central workflow checks passed on commit `06390050fffbb892079bc6facb16fe3c682f3e89`; run: https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52217368271. This remains source validation, not a UE5.9 compile or device test.


## Rival ground-force production and team supply — 28 December 2026

- Added rival army-supply accounting with the same role weights used by the friendly capacity model: Surveyor/Engineer 1, Sentinel/Aegis/Skyguard 2, Bulwark/Vanguard 3 and Wraith 4.
- Rival capacity comes only from completed operational facilities: Command Hub +12, Workshop +8, Hangar +6 and Warehouse +4, capped at 40. Every rival production path (Surveyor, ground combat, Wraith and Skyguard) checks capacity before spawning or spending its own ledger.
- Added a periodic Workshop combat-production pass. It builds a balanced first-pass force from Sentinel, Bulwark, Aegis and Vanguard. The choice can respond to visible enemy ground-combat presence and visible enemy buildings, and it queries the rival visibility grid rather than hidden player actor positions.
- Production cadence is difficulty-scaled: Casual 40 seconds, Standard 28 seconds and Veteran 20 seconds. This is intentionally a first auto-production pass; it is not yet a multi-item, player-visible production queue with persisted progress.
- Added `tests/test_rival_ai_production_contract.py` and wired it into the source-contract workflow.
- Fixed the missing semicolon after the AirProductionTimer member declaration found during the same source review.
- **Verification boundary:** the new Python source-contract tests still need the latest GitHub Actions result. No Unreal Engine 5.9 C++ compile or in-editor/device skirmish is claimed.


## Distinct unit-role combat behaviours and Aegis support — 28 December 2026

- `SetUnitRole` now applies per-role movement speed, abstract impact power, engagement radius and action interval. Sentinel is the balanced baseline; Bulwark is slower and deals 1.65× impact against buildings; Vanguard has the fastest ground movement and shorter action interval; Skyguard deals 1.60× impact against Air-domain units.
- Aegis now provides a non-stacking support field: friendly ground units within 1,200 Unreal units (12 m) take 80% of incoming abstract impact. The field does not protect aircraft, does not stack with another Aegis, and does not change building damage.
- Wraith remains reconnaissance-only and cannot accept attack orders; only Skyguard may accept direct attack orders against Air-domain targets.
- Added `tests/test_unit_role_combat_contract.py` for role stat differences, Aegis mitigation, non-stacking behaviour and recon/anti-air command boundaries.
- **Verification boundary:** these are source-level rules; their balance, readability and frame cost still need in-Editor/device testing. They are not yet a full UE5.9 compile or playtest result.


## Rival combat queue, save migration and role-aware command — 28 December 2026

- Ground combat production is now a four-item rival Workshop queue. Enqueue reserves Credits/Alloy/Energy immediately and reserves the unit's Army Supply; selected role counts include units already in the queue, preventing repeated identical orders while the first unit is under construction.
- Each queued unit stores Workshop location, role, cost receipt, duration and progress. One item manufactures at a time; progress pauses during a power shortage or when the rival army is above its available supply. A destroyed/unavailable Workshop can be replaced by another completed rival Workshop.
- Initial queue cadence: Casual 24 seconds, Standard 18 seconds and Veteran 13 seconds. Unit manufacture durations follow the initial role recipe (Sentinel 9s, Aegis 11s, Bulwark 13s, Vanguard 16s). This is an initial balance pass, not device-tested.
- Save schema advances to v15. Rival production queue entries and partial progress are saved and restored after buildings; the already-debited rival resource ledger is restored separately, so a saved queue is not charged twice. Saves v1–v14 restore an empty rival ground queue and retain previous wallet / AirFuel migration rules.
- Rival director now prioritises visible buildings for Bulwark, visible unit contacts for other frontline combat roles, keeps Aegis close to a damaged/engaged ally, and only assigns Skyguard to airborne contacts. Wraith remains reconnaissance-only.
- Added queue persistence, strategy and legacy-save contract tests to the Unreal source-contract workflow.
- Verification: Source Contract passed on the updated branch head in run 52219362689: https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52219362689. This covers the focused Python contracts and central source-structure checks, but does not claim Unreal Engine 5.9 C++ compilation, runtime skirmish or Android device validation.


## Relay comeback priority and Command Hub reserve — 28 December 2026

- The rival director counts current Relay ownership. When the player controls at least two Relays and the rival controls fewer than two, player-owned/contested Relay sites receive urgent negative score penalties so available combat units prioritize recapture over neutral expansion.
- During this comeback state, if the rival fields at least five units and no currently visible player contact is near the rival Command Hub, the director keeps one available Sentinel/Bulwark/Vanguard as a defensive reserve near the Hub. This prevents every available frontline unit from being sent to distant objectives.
- The base reserve is released when a visible player contact is near the Hub or when the army is too small to spare a unit.
- Added a strategy contract test for comeback scoring and the defensive reserve. These remain source-level decisions; a full skirmish must tune how often the reserve stays home versus recaptures Relays.


## Skyguard local air-defence post — 28 December 2026

- Skyguard is no longer assigned to secured Relay garrisons when no air threat is present. Visible aircraft still take priority, and last-known-contact search now accepts only remembered Air-domain contacts for Skyguard.
- Once no visible or recent remembered aircraft needs interception, each unassigned Skyguard is posted around the nearest completed, operational rival Hangar. If no Hangar is available, the nearest operational Command Hub is used. Up to four guard slots are spaced around the anchor to avoid stacking; if neither anchor exists, the unit holds position.
- Skyguard guard assignment runs before Relay expansion assignment. The empty-Relay early return was moved after independent defense/support logic so the air-defense role is not disabled just because no Relay actors are present.
- Added a strategy contract test covering Relay exclusion, Air-only memory filtering, Hangar/Command Hub fallback and guard slots.
- Source Contract passed on commit `db90db02d75fde92c5c679b8d9040c2be22629d1` in run 52220013340: https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52220013340.

This is source-contract validation only. It is not a full Unreal Engine 5.9 C++ compile, live skirmish test, or Android device validation.


## Adaptive rival economic research — 28 December 2026

- Replaced the fixed research order with deterministic, state-aware priorities across Alloy Refinement, Power Management, Logistics Coordination and Industrial Automation.
- Power Management receives higher priority when stored Energy is low; Alloy Refinement rises when extractors exist and the Alloy ledger is low; Logistics rises when the Surveyor limit is filled and a usable deposit remains; Industrial Automation rises as the rival base grows.
- The rival evaluates only the next available level of each technology. It selects the highest-priority upgrade it can fully afford, so one unaffordable upgrade no longer blocks every other branch.
- Research points continue to accumulate only with an operational completed Research Lab and available power. A true power shortage pauses research spending/progression. Existing research caps and save fields remain unchanged; no save-version bump was required.
- Added five dedicated source-contract tests and wired them into the required Unreal source workflow.
- Source Contract passed on corrected revision `50134476fc23e2f4b94bdd93132196897f4ff78c` in push run 52220464602: https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52220464602. The pull-request validation also passed in run 52220471379: https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52220471379.

This is deterministic source-level economic decision logic. It is not evidence of full Unreal Engine 5.9 C++ compilation, live match balancing or Android performance validation.


## Phase 6 — objective and match-result hardening — 28 Dec 2026

- Timeout scoring excludes contested Relay points, placement previews and disabled/non-operational buildings or units.
- Completed construction contributes at full value; active construction contributes proportionally to its construction progress and current integrity.
- Timeout valuation now reads the live Credits, Alloy and Energy balances for both the player and rival instead of a fixed rival resource estimate.
- Frontier Survey's seven-minute opening window now credits only the portion of a simulation tick that occurs after the opening window.
- Match outcome, reason and final team scores are frozen at the result transition. Save schema v17 persists this final snapshot; older saves load with a calculated fallback and do not duplicate career records.
- The in-match result overlay now shows operation, result reason, elapsed time, final score, Relay control, remaining buildings/units and both resource ledgers.
- The focused objective contract suite now covers all five operation profiles, difficulty modifiers, Hub victory/loss/draw, contested objectives, timeout valuation, opening-time precision, result freezing and legacy save handling.

These are source and contract-test changes. Full Unreal Engine 5.9 compilation, Editor runtime verification and physical Android testing remain required; source-contract success alone does not close those runtime gates.

## Phase 7 — General, research and career progression — 28 Dec 2026

- Existing General ranks, XP, skill points, CP, first-capture Relay rewards, Supply Convoy, three support abilities, three command doctrines and three veterancy ranks were retained and hardened rather than reimplemented.
- Added player Armor, Optics and Logistics research tracks with two levels each. A completed operational friendly Research Lab generates 0.65 Research Points per second per lab, up to 500 points; research pauses during a power shortage.
- Upgrades require a working Research Lab, available power, enough Research Points and the required Alloy/Energy bundle. The three tracks grant friendly-unit impact mitigation, friendly sensor range and friendly Surveyor gathering improvements; rival systems do not receive player bonuses.
- Added a scrollable touch-friendly research section to the General panel, with current levels, effect descriptions, next costs and disabled purchase states when prerequisites are unavailable.
- The deployment screen now shows the five latest completed career records with result, operation, reason, duration and score.
- Save schema v18 stores player research points and levels. Saves before v18 restore the new research tracks to safe level-zero defaults without changing the existing v17 final-result snapshot migration.
- Added tests/test_rts_research_contract.py to the required GitHub Actions source-contract workflow; updated schema assertions to v18.

These are source implementation and contract checks. They do not prove a full Unreal Engine 5.9 C++ compile or in-game balance. Runtime UI, research timing, save/load, full-match progression and Android acceptance remain required.

Latest Phase 7 Source Contract validation: run 52229855637 passed on source commit 95a1aee9a73a6cf0b63776c3a9ac2f919af6dd17. The new research contract suite ran 11 tests successfully. CI explicitly reports that this is not a C++ or Unreal Engine compile.

Unreal 5.9 BuildTool smoke: run 52230422371 passed. It compiled UnrealBuildTool.dll (3.2 MB) from the official 5.9.0 release source. This verifies the C# build-tool toolchain only; the FRONTLINE C++ module and Android target have not yet been compiled. The runner reported 85 GB free disk and 15 GiB RAM during this run.

## Verification update — 30 Dec 2026

- Fixed the confirmed UnrealHeaderTool error in `FrontlineUnit.h`: the private `Experience` and `VeterancyRank` properties are Blueprint-readable with `AllowPrivateAccess=true`.
- Added `tests/test_uht_private_blueprint_visibility.py` to detect private `UPROPERTY` declarations exposed to Blueprint without the required metadata. The test respects C++ access defaults for both `class` and `struct`.
- The new UHT visibility test and the repository's focused source-contract suites passed on feature-branch commit `7b298f2ca6c46e758fd2471e154bbd9f6c595b2e` (GitHub Actions run [52665304628](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52665304628)).
- The UnrealBuildTool smoke workflow compiled `UnrealBuildTool.dll` successfully using UE 5.9 source (run [52665167503](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52665167503)).
- A full `FRONTLINEEditor Linux Development` target build against Unreal Engine 5.9 was started on commit `2ee99c98a7929fb1ba0e16a3a318e4cfe148d5bd` (run [52665167394](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52665167394)). At the latest check, engine setup and UnrealBuildTool compilation had completed, while the actual FRONTLINEEditor target compilation remained in progress.
- The 27 original meshes and 27 preview textures have not yet been confirmed imported into Unreal Content. The Android Development target, Unreal packaging, physical-device gameplay test and final FRONTLINE APK remain pending.
- The separate `FRONTLINE-Android-3D-Preview` APK is only the working visual asset catalog; it is not the packaged Unreal game and does not close any game release gate.


## Final plan and 512px art milestone — 30 December 2026

- The single authoritative delivery sequence is docs/FRONTLINE_FINAL_EXECUTION_PLAN_AR.md; the active per-asset audit is docs/FRONTLINE_ASSET_AND_BUILDING_AUDIT_AR.md. The Generals research and building matrix remain references for functional translation, not competing plans.
- The 27-asset 512px Blender package passed run 52745266785, Artifact 18239336138, 251,604,835 bytes. It contains 10 buildings, 8 vehicles/units and 9 environment modules, with GLB validation and 512px PBR-map validation.
- The manifest totals 415,052 triangles. Vehicle meshes Sentinel, Aegis, Bulwark, Skyguard and Vanguard are roughly 47–51k triangles each; mobile LOD/optimization and device profiling remain required.
- Blender preview review found improved Workshop/Sentinel detail and a readable Wraith VTOL silhouette, but contrast/material values are too dark in several previews and Wraith fan blades remain static. No Unreal in-game visual acceptance is claimed.
- The new art/source integration suite passed as part of Source Contract run 52746348850, commit fb584306f804317d07b6a40576f1345d91218971. It validates asset counts, C++ mesh-path mappings, Wraith's independent aircraft generator, and 512px pipeline metadata.
- UBT smoke run 52746251008 succeeded on commit cefbbf2534035c9f458b525ef14a948aa0914822; it compiles UnrealBuildTool only.
- Full FRONTLINEEditor build run 52741381238 remains in progress on commit 44eba890... at the latest check. Its asset step is still pending and it is pinned to older artifact run 52232233320. Do not modify its workflow while active; after it ends, switch to asset run 52745266785 and rerun the Editor/import workflow.
- Unreal Editor import of the refreshed meshes, .uasset persistence for this new pack, actual game runtime, Android packaging, and physical-device tests remain outstanding.

## Latest asset package and Editor build status — 30 December 2026

- Product design target: 46 distinct buildable buildings (16 shared + 10 unique for each of three command doctrines). Current Unreal source implements ten building types. The latest art package has eleven building meshes, but StrategicSystemsComplex is not yet mapped into C++ or the build system; 36 product building types remain unimplemented in gameplay code.
- Army organization, reserve groups, decisive-force muster and strategic abilities remain design-only in `docs/FRONTLINE_ARMY_ORGANIZATION_AND_STRATEGIC_ABILITIES_AR.md`. The current controller already has four tactical quick-selection groups (`ControlGroups[4]`), formations and waypoints; the new force-assignment/reserve layer must remain separate.
- Blender pipeline [run 52753264845](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52753264845) passed generation, GLB validation, PBR-map validation and mobile-geometry metadata checks for all 28 assets. Artifact ID `18242113202`, size 259,442,238 bytes, SHA-256 `90bc9a200a29e44ace4ed1ed939c8715bebc04a1187697f6ad2e12310f18f9ae`.
- The package contains 28 GLBs, 28 editable Blender source files, 28 PNG previews and one manifest. It contains 11 building meshes, 8 vehicles/units and 9 environment modules. All 28 have 512px Base Color / Roughness / Normal maps.
- Manifest totals **204,380 triangles**: 50,648 buildings, 120,828 vehicles/units and 32,904 environment. This is 50.8% below the first 27-model package's 415,052 triangles. It is 9,880 triangles above the previous 27-model iteration because one additional building mesh was added.
- StrategicSystemsComplex has 5,028 vertices, 9,880 triangles, 9 PBR materials and 27 embedded texture images. Its GLB/Blender/PNG art is validated, but its Unreal enum/runtime mapping, building construction recipe, strategic subsystem, UI and save fields are not implemented.
- Source Contract [run 52753422675](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52753422675) passed after updating all 28-asset importer and test contracts.
- Full FRONTLINEEditor workflow [run 52741381238](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52741381238) remains in progress on older commit `44eba890...`. Step 13 (compile the actual FRONTLINEEditor Linux Development target) is active; step 14 (import 27 meshes and 27 preview textures) and step 15 (persist UAssets) are still pending.
- The active workflow is pinned to historical artifact run `52232233320`. Do not edit the editor workflow while the job is active. After it completes, change the asset run reference to `52753264845` / artifact `18242113202` and update its import checks/labels to 28 meshes and 28 preview textures, then rerun the Editor build/import.
- No successful FRONTLINEEditor compile, successful import of the 28-model package, UAsset persistence, live gameplay, Android APK, installation, or device save/load test is claimed yet.

The next acceptance sequence is: finish the active Editor compile without interruption; rerun it against the 28-model artifact; verify all 28 meshes and 28 textures are saved as UAssets; add StrategicSystemsComplex's runtime building mapping and implementation; validate mobile LOD/collision; inspect the four-asset visual sample in the RTS camera; then resume the full match/runtime and Android release gates.


## Production update — round 3 assets and active Editor compile — 30 Dec 2026

### Blender round 3 — verified

- Blender run [52765072285](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52765072285) completed successfully, including generation, GLB validation, PBR/mobile geometry checks, contact sheets and both artifact uploads.
- The manifest inside the visual-review package was independently read and counted: 64 assets = 47 building meshes (46 canonical + retained Bastion), 8 vehicles and 9 environment assets; 391,816 triangles total.
- All 64 records contain Base Color, Roughness and Normal surface maps at 512px.
- Blender artifacts: visual review ID `18248255615` (4,364,148 bytes); original assets ID `18246593780` (595,044,441 bytes).
- Side-by-side contact-sheet review confirms that the 11 targeted buildings received visible geometric additions. DataCenter, Refinery, MaterialsFoundry, HeavyTransportDepot, ForwardSupplyDepot, TransitHub and ReinforcedWarehouse are more readable than in round 2. Remaining similarity clusters include command/communications facilities, research/technology facilities and forward bases. Vehicles Aegis/Sentinel/Skyguard/Vanguard remain too close in their tracked-vehicle silhouette; Engineer and Surveyor also need stronger role distinction. The 9 environment shapes are visually identifiable, but that does not validate their collision or navigability.
- Decision: round 3 is a technical success and a partial visual improvement, not final visual acceptance. Do not start a fourth generation round until the 64-pack is inspected in Unreal from RTS gameplay distances.

### Active FRONTLINEEditor run — still in progress

- Run [52741381238](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52741381238) remains `in_progress`; step 13, compiling `FRONTLINEEditor Linux Development`, is active. The latest compiler line currently available is `[2573/3840]` at 14:16:20 UTC. No fatal FRONTLINE C++ compile error is visible up to that point, but there have been no newer compile progress lines in the retrieved log as of 14:32 UTC. This is not enough evidence to declare the task stalled or successful.
- This run checked out commit `44eba890f5db2a2b4dc75934666c28cf646950d9`. Its workflow and importer are mutually consistent with the older artifact run `52232233320` containing 27 assets. That run does not yet import the latest 64-asset package.
- Steps 14 (import 27 meshes + 27 textures) and 15 (persist UAssets) are still pending; this run has not produced an Unreal-content artifact.
- Do not cancel or edit `.github/workflows/frontline-editor-cloud-build.yml`, `Unreal/FRONTLINE.uproject` or `Unreal/Source/**` while the run is active. Once it finishes, update the editor workflow to select the successful 64-asset Blender artifact, assert 47 buildings + 8 vehicles + 9 environment assets and 64 previews, and then run the import/persistence gate.

### APK responsibility boundary

- The standalone buildings-preview APK is a separate visual catalog and is to be created/launched by the user from their device as agreed. It is not the packaged Unreal game and does not prove that the Unreal content is imported or playable.
- Other APK builds and development tasks that cannot be completed in GitHub/cloud tooling will be handled on the laptop when those gates are reached. Do not conflate the standalone catalog APK with the Unreal Android Development/Shipping game package.

### Current references

- Main execution plan: `docs/FRONTLINE_FINAL_EXECUTION_PLAN_AR.md`.
- Building visual report: `docs/FRONTLINE_BUILDING_VISUAL_REVIEW_64_AR.md`.
- Phase 7 physics plan: `docs/FRONTLINE_PHASE_7_PHYSICS_SIMULATION_AR.md`.


## Update — 31 December 2026: six known Editor compile diagnostics repaired in source

- The six diagnostics from the actual FRONTLINEEditor failure in Run 52741381238 have targeted source corrections on feature/air-domain-wraith-flight.
- A source regression test now guards the corrected member name, touch enum use, research constant scope, Surveyor restore transform, Economy subsystem type and local variable shadowing.
- The regression test is included in unreal-scaffold-check.yml.
- **This does not prove a successful Unreal compile.** The next authoritative gate is FRONTLINEEditor Win64 Development using the installed Unreal Engine 5.9 toolchain on the Windows laptop, followed by Editor/PIE tests.
- See docs/FRONTLINE_CPP_BUILD_FAILURE_REPAIR_LOG_AR.md for the verified diagnostics and the exact repairs.
