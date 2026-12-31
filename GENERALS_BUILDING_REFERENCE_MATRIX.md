# FRONTLINE — Building Families and Individual Art Matrix

> نطاق المحتوى الكامل في [مرجع المنتج الرئيسي](FRONTLINE_PRODUCT_VISION_AND_CONTENT_MASTER_AR.md): 46 مبنى قابلاً للبناء (16 مشتركاً + 10 لكل عقيدة). ترتيب التنفيذ وحالة الاعتماد في [الخطة الموحدة](FRONTLINE_FINAL_EXECUTION_PLAN_AR.md) و[تدقيق الأصول](FRONTLINE_ASSET_AND_BUILDING_AUDIT_AR.md). هذه المصفوفة مرجع ترجمة وظيفية وفنية وليست قائمة المحتوى الكاملة.

**Reference reviewed:** Generals / Zero Hour public structure galleries and the EA Pacific game manual.  
**Purpose:** study why each building exists and how it reads on the battlefield; do not copy source-game geometry, faction styling, colour coding, names, UI, prices or textures.

## 1. Reference-to-FRONTLINE functional translation

| Broad classic RTS building family | Player-facing job | FRONTLINE implementation | Decision |
|---|---|---|---|
| Command centre / HQ | Base anchor, build access, local information and command identity | Command Hub | Keep; hero landmark, largest and most recognizable silhouette |
| Power station | Feeds base operation and prevents power-dependent systems from becoming inactive | Generator | Keep; exposed turbines, pipes, clear operating state |
| Supply collection/drop-off | Turns map resources into usable economy; defines logistics routes | Surveyor + finite Alloy deposits + Command Hub/Warehouse storage + Trade Exchange | Keep the collection loop; make cargo and drop-off visible |
| Infantry training facility | Produces people/crew or light personnel roles | No equivalent in the current vehicle-heavy roster | Future candidate only if the roster gains a genuine personnel class |
| Ground vehicle factory | Produces ground vehicles and can become a service/repair location | Workshop (first production role) | Keep for current roster; a separate Vehicle Foundry/Repair Bay is a later scope option |
| Airfield / hangar | Produces, houses, repairs and services aircraft | Hangar + Wraith air-domain prototype | Extend: add clear apron/parking capacity, return/landing, repair/refit and service feedback; production alone is not a complete airbase |
| Strategy / research facility | Unlocks technology and changes future unit/building options | Research Lab + General progression | Keep; show the current research/upgrade state visually, not as a text-only menu |
| Storage depot | Adds capacity and communicates resource reserves | Warehouse | Keep; distinguish storage racks, loading bays and capacity state |
| Market / trade facility | Converts surplus and creates economic choices | Trade Exchange | Keep; the exterior display/conveyor should communicate a functioning trade location |
| Communications / objective landmark | Information, map ownership and control objectives | Relay Beacon | Keep; tall readable landmark with signal state |
| Defensive strongpoint | Local protection and a position worth contesting | Bastion | Keep; strong silhouette, clear range/coverage presentation in game UI |
| Naval yard / port | Produces and services ships in a water map | Not implemented | Later naval phase; needs water navigation and docking before this becomes a functional building |

This mapping captures functional variety. It does not imply that every original game's building family must be copied into FRONTLINE.

## 2. Current FRONTLINE building-by-building art brief

| FRONTLINE building | Unique silhouette and visual language | Required gameplay-visible state/animation |
|---|---|---|
| Command Hub | Monumental central operations building, communications spine, layered concrete/steel, prominent entry | command lights, idle signal animation, construction stages, disabled state |
| Workshop | Industrial fabrication hall, broad production bay, service yard and reinforced roof structure | bay/door activity, production queue indicator, unit exit point, disabled state |
| Generator | Turbine housings, exhaust/vent assemblies, heavy power conduits | rotating/animated service element where affordable, powered/shortage indicator |
| Extractor | Processing tower, feed pipes, mineral handling and visible connection to resource area | operating state, finite deposit/depletion cue, loading/processing feedback |
| Relay Beacon | Tall comms mast, segmented signal rings and landmark base | capture/contested/owner signal states and readable progress |
| Bastion | Low, heavy perimeter facility with protected corners and observation silhouette | occupied/disabled state and abstract coverage indicator |
| Research Lab | Split laboratory volumes, glass observation dome, antennae and controlled accent lighting | research progress, antenna/signal animation, completion indicator |
| Hangar | Large aircraft bay, sliding doors, marked apron, visible parking/service zones | aircraft queue, open/close bay, parking slots, return/repair/refit states |
| Warehouse | Repeated loading doors, stacked stock volumes, loading apron | capacity fill state, incoming delivery and stock summary |
| Trade Exchange | Market hall, lit information display and freight conveyor | live market state, transfer animation and sales summary |

Each model must pass these checks:
1. Silhouette is distinct from every other building at default RTS zoom.
2. Front/entrance and unit-service side can be identified.
3. Footprint, height, pivot, collision and navigation blocking match the gameplay record.
4. Construction, operational, damaged/disabled and selected states remain readable without relying on colour alone.
5. The model includes an appropriate near/default/far detail plan and Android LOD.
6. Animation only exists when it communicates function or state; avoid decorative loops that waste the frame budget.

## 3. Product roster expansion — 46 building types

The latest Blender package contains eleven building meshes. Ten are mapped to current Unreal building types; StrategicSystemsComplex is a newly validated art mesh whose C++ runtime mapping and build recipe are still pending. The full product roster is 46 distinct buildable buildings:
- 16 shared core structures.
- 10 Industrial Doctrine structures.
- 10 Rapid Logistics Doctrine structures.
- 10 Signal/Research Doctrine structures.

The complete names, intended functions and acceptance principles are maintained in `docs/FRONTLINE_PRODUCT_VISION_AND_CONTENT_MASTER_AR.md`. This matrix remains the visual/functional study guide. Each additional building must pass a unique gameplay-function test before a separate asset is produced.

## 4. Strategic systems facility

Add `StrategicSystemsComplex` as the sixteenth shared buildable building. Its role is to unlock and manage original strategic abilities, limited charge inventory, visible warnings and counterplay. This is a distinct strategic-service building, not a reskinned production facility. The model is now present in the 28-asset Blender Artifact `18242113202` (9,880 triangles, 9 PBR materials). Its Unreal enum/runtime visual mapping and strategic charge subsystem remain pending; see `docs/FRONTLINE_ARMY_ORGANIZATION_AND_STRATEGIC_ABILITIES_AR.md`.

## 5. What the current art roster does not yet cover

- A dedicated Airbase/airfield service loop beyond Hangar production: parking capacity, landing slots, repair/refit and return-to-base behaviour.
- A dedicated personnel/barracks building if the game later adds infantry or crew units.
- A separate ground-vehicle Repair Bay only if the gameplay requires a strategic service point distinct from the Workshop.
- Naval Base/Shipyard, docking and ship service, after water maps and naval movement are implemented.
- Optional neutral civilian/service buildings as capture objectives or scenery; each must be explicitly classified as interactive or decorative.

Do not turn every suggestion into a buildable asset. Add a building only when it creates a real player decision or completes a needed service loop.

## 6. Asset review sources

The following community pages catalogue building identities and images. They are used as study/reference indexes; production geometry and textures remain FRONTLINE originals.

- CNCNZ, USA structure gallery: https://cncnz.com/games/zero-hour/usa-structures/
- CNCNZ, China structure gallery: https://cncnz.com/games/zero-hour/china-structures/
- CNCNZ, GLA structure gallery: https://cncnz.com/games/zero-hour/gla-structures/
- EA Pacific Generals PC manual: https://files.cncnz.com/generals/Command_and_Conquer_-_Generals_-_UK_Manual_-_PC.pdf
- EA Pacific World Builder manual: https://files.cncnz.com/generals/CCGWBpcMAN.pdf

Use `docs/ART_DIRECTION_BIBLE.md` and `docs/CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md` for the common modelling, PBR, animation, lighting and Android acceptance gates.


## 7. Environment modules for the first large theatre

The original Blender environment kit now has a dedicated inventory and assembly brief: `docs/FRONTLINE_MODULAR_ENVIRONMENT_ASSET_KIT.md`.

- AlloyDeposit — مورد ثابت قابل القراءة من كاميرا RTS.
- RoadStraight — طريق صناعي معياري.
- BridgeSpan — جسر بصري؛ يحتاج Nav link واختبار عبور منفصلين.
- RockyCover — صخور/حاجز صخري؛ لا يمنح Cover bonus تلقائياً.
- IndustrialBarrier — حاجز صناعي ثابت؛ يحتاج إعداد التصادم والملاحة عند استخدامه.
- WaterSurface — قناة مائية بصرية؛ لا توفر فيزياء ماء.
- AirfieldRunway — مدرج ثابت؛ لا يوفر فيزياء إقلاع/هبوط.
- AirfieldApron — ساحة وقوف بأربعة مواقف؛ يجب مطابقتها مع Slots الحظيرة.
- AirTrafficControlTower — برج بصري؛ لا يمثل نظام رادار تفاعلياً.

المجموعة الحالية تسجل 9 أصول بيئية ضمن حزمة 27 أصلاً (10 مبانٍ + 8 وحدات/مركبات + 9 بيئات). كلها تحتاج استيراداً وفحصاً داخل Unreal. لا نعتبر وجود Mesh تنفيذاً للملاحة أو التصادم أو الغطاء أو التدمير أو سلوك المطار حتى تُكتب الأنظمة وتُختبر.
