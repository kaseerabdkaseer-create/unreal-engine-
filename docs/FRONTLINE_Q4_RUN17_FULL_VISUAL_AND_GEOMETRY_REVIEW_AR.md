# FRONTLINE Q4 Run17 — مراجعة هندسية وبصرية للدفعة 24

**التاريخ:** 31 كانون الأول 2026  
**Workflow:** [FRONTLINE Q4 Three-Army Unit Model Studies — Run17](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52936812347)  
**Commit مصدر الجولة:** `f3ab812a75df0e8f644e7249bd394d4b042a9b69`  
**النطاق:** 24 دراسة (8 Industrial + 8 Rapid + 8 Signal)  
**الحكم النهائي:** 10/24 هندسياً Passed؛ 14/24 Failed؛ 0/24 موافقة بصرية.

## 1. ملخص النتائج

| العقيدة | هندسة Passed | هندسة Failed | سبب الإخفاقات الرئيسية |
|---|---:|---:|---|
| Industrial | 5/8 | 3/8 | AtlasAirlift أجزاء هبوط/رفع عائمة، badge منفصل، ونقص بسيط في الارتفاع؛ Forgeguard وRepairCrawler badges عائمة |
| Signal | 5/8 | 3/8 | أجزاء خدمة جانبية غير متصلة بـPulseSupport وShieldCarrier وSimulationCarrier |
| Rapid | 0/8 | 8/8 | أجزاء/شارات عائمة أو أبعاد خارج envelope، ومشكلة وضع على الأرض في LightResponse |
| **الإجمالي** | **10/24** | **14/24** | — |

الوظائف الثلاث انتهت بالفشل. مع ذلك احتُفظت بكل Artifacts للمراجعة؛ رفع artifact بعد فشل الفحص لا يعني اجتياز النموذج.

## 2. سجل كل نموذج

### Industrial Doctrine

| الوحدة | أخطاء التقرير | الحكم |
|---|---|---|
| Anvil | 0 | هندسة Passed |
| AtlasAirlift | 4 أخطاء + تحذير أرضية | Failed — landing skids منفصلة عن lift struts، badge عائم، الارتفاع 4.85 بدلاً من 4.90m |
| BastionCarrier | 0 | هندسة Passed |
| Breaker | 0 | هندسة Passed |
| Forgeguard | 1 | Failed — role badge عائم |
| HeavyHauler | 0 | هندسة Passed |
| RepairCrawler | 1 | Failed — role badge عائم |
| SiegeFrame | 0 | هندسة Passed |

### Signal & Research Doctrine

| الوحدة | أخطاء التقرير | الحكم |
|---|---:|---|
| ArrayScout | 0 | هندسة Passed |
| DroneCoordinator | 0 | هندسة Passed |
| LongRangeObserver | 0 | هندسة Passed |
| PulseSupport | 1 | Failed — مجموعة side-service pod/status strip منفصلة |
| ResearchTransport | 0 | هندسة Passed |
| ShieldCarrier | 1 | Failed — side-service pod منفصل عن hover keel |
| SignalAnalyst | 0 | هندسة Passed |
| SimulationCarrier | 1 | Failed — side-service pod منفصل عن البنية الرئيسية |

### Rapid Logistics Doctrine

| الوحدة | أخطاء التقرير | الحكم |
|---|---:|---|
| Courier | 1 | Failed — مجموعة sponson/fin منفصلة عن sloped hull |
| RelayRunner | 1 | Failed — role badge منفصل |
| Flanker | 1 | Failed — role badge منفصل |
| Pathmaker | 1 | Failed — role badge منفصل |
| RecoveryCarrier | 2 | Failed — مجموعة جانب المركبة وrole badge منفصلتان |
| LightResponse | 2 + تحذير | Failed — role badge عائم، Z=3.04 بدلاً من 3.10m، وأدنى نقطة 0.06m فوق الأرض |
| CargoSkimmer | 2 | Failed — role badge عائم، Z=3.86 بدلاً من 3.90m |
| ForwardBuilder | 2 | Failed — مجموعتا أجزاء خدمة جانبيتان منفصلتان عن الجسم |

## 3. المراجعة البصرية للـRTS-distance

تم فتح لوحات `shaded_rts_scale.png` و`clay_rts_scale.png` للدفعات الثلاث ومقارنة النماذج ضمن كل عقيدة. النتيجة:

### Industrial
- تحسن تمايز بعض أحمال المهمة: HeavyHauler يحمل كتلة خلفية أوضح؛ Forgeguard إطار علوي؛ لكن سبعة من ثمانية لا تزال تُقرأ أساساً كقاعدة مجنزرة قصيرة منخفضة مع إضافات علوية صغيرة.
- Anvil وBastionCarrier وBreaker وSiegeFrame تشترك في قراءة بدن منخفض قريب من منصة مستطيلة؛ اختلاف الحلقة أو الإطار وحده غير كافٍ.
- AtlasAirlift يملك مؤشرات رفع، لكنه لا يملك بعد silhouette طائرة نقل واضحاً من منظور RTS.

### Signal
- الوحدات الثماني لا تزال متقاربة حول منصة رفع منخفضة ببدن مركزي أبيض/فاتح وأربع نقاط رفع.
- أطر الرصد والحلقات والهوائيات تميز الوظيفة عن قرب، لكنها ضعيفة جداً عند منظور اللعب.
- المطلوب اختلاف كتلة البدن نفسه: أجنحة/أذرع رفع ذات silhouette حقيقي، جسم نقل أطول، درون استطلاع رفيع، وهيكل دعم أعرض/أعلى حسب الدور.

### Rapid
- Courier وRelayRunner وFlanker وPathmaker وForwardBuilder ما زالت قريبة من مركبة خدمة قصيرة ومنخفضة مع أجزاء فوق البدن.
- RecoveryCarrier لا تظهر كناقلة استعادة ثقيلة مميزة؛ تحتاج جسم تحميل/استرجاع ضخم يغير الهيئة.
- CargoSkimmer أصبح أضيق وأقرب إلى hover craft من قاعدة عجلات، لكن ما زال الجسم صغيراً جداً والتعريف يعتمد على زوائد رفيعة لا تُقرأ من بعيد.
- اللون والهوائي والـbadge والأنابيب لا تعوض اختلاف الهيكل الأساسي.

**القرار البصري: 0/24 Approved.** نجاح الهندسة لبعض الأصول لا يعني أن جودة الفن أو وضوح الأدوار مقبولان.

## 4. مقارنة مع Run16

Run16 كان 24/24 هندسة Passed لكنه لم يحصل على موافقة بصرية؛ شُخّص فيه تشابه الكتل الأساسية. Run17 حاول معالجة ذلك بملفات primary-hull منفصلة لكل دور وكتل cabin مختلفة، وإزالة نظام الحركة العجلات من CargoSkimmer والجنازير من AtlasAirlift. لكنه أحدث تباعداً/عزل أجزاء في عدة نماذج، ولم يحقق تحولاً بصرياً كافياً.

لذا لا نعتبر Run17 تقدماً مقبولاً لمجرد أنه أضاف ملفات profiles. المطلوب هو نتيجة قابلة للقراءة في صور اللعب، مع هندسة متصلة ونظيفة.

## 5. أسباب الإخفاق الفنية

- أسماء ومجموعات القطع الجانبية في بعض وحدات Rapid وSignal انتهت بمسافة فاصلة عن الجسم الرئيسي، لذلك فحص الاتصال يصنفها FLOATING.
- شارات الأدوار في عدة وحدات موضوعة على مسافة من الكابينة/البدن، فتظهر كقطع منفصلة.
- AtlasAirlift landing skids لا تتصل بالـlift struts وفق المسافة والاتصال المطلوبين.
- اختلاف أبعاد Z البسيط في AtlasAirlift وCargoSkimmer وLightResponse يحتاج ضبطاً دقيقاً مع الحفاظ على envelope.
- الأجزاء المضمنة بعمق داخل الهيكل تظهر في سجل Contacts؛ يجب عدم إزالة التداخلات المقصودة بشكل أعمى. المطلوب مراجعة Clay views والبنية، ثم جعل نقاط الاتصال نظيفة من دون تخفيف الاختبار العام.

## 6. قرار الإنتاج والجولة القادمة

1. الاحتفاظ بملفات Blender وArtifacts الحالية كنسخة تشخيصية قابلة للمقارنة، وعدم إدخالها في مولد الإنتاج أو Unreal.
2. إعادة كتابة brief تصميم الوحدات الـ24 بوصف وظيفي وشكل كتلي محدد لكل وحدة: عرض/طول/ارتفاع نسبي، موضع المقصورة، مركز الكتلة البصرية، نظام الحركة، كتلة الحمولة أو نظام الدور.
3. بناء هيئات أساسية من مراجع/أشكال أصلية متنوعة؛ لا يكفي توليد prism واحد ثم تغيير badge أو حلقة أو antenna.
4. إعادة توزيع كتلة الهيكل على الجسم: المقدمة والمؤخرة، الحواف المائلة، المقصورة، الجوانب، الجنزير/العجلات/الرفع، ثم وصلات ميكانيكية حقيقية ومتصلة.
5. إنشاء اختبار silhouette grayscale من RTS-distance مع مقارنة كل وحدات العقيدة في لوحة واحدة. لا تدخل ألوان doctrine أو emissive أو decals قبل تمايز الشكل.
6. تمرير Geometry + dimensions + ground-contact + connectivity قبل أي PBR approval.
7. اعتماد عينة ممثلة واحدة من كل عقيدة أولاً، ثم تطبيق لغة فنية ناضجة على بقية الأصول. لا تعِد توليد 24 عشوائياً.
8. عندما تُقبل الأشكال فقط نكمل PBR/UV/LOD/GLB، وبعدها Unreal import واختبار Android لاحقاً.

## 7. Skills المعتمدة للمراجعة

- `router`: توجيه المهمة إلى مهارات الفن لا الكود القتالي.
- `blender-modeler`: ملفات Blender، التقارير، زوايا clay/shaded وRTS-distance.
- `frontline-blender-asset-production`: الحفاظ على المصادر واختيار refinement/rebuild حسب gap الحقيقي.
- `frontline-world-art` و`gamedev-art-direction`: silhouette وvisual hierarchy قبل المواد.
- `gamedev-procedural-modeling`: جعل profiles حسب الدور لا قاعدة واحدة مع إضافات.
- `gamedev-performance`: حجز التفاصيل بمقدار ظهورها على شاشة الهاتف، بعد قياس Unreal/Android.

## 8. الأدلة

- Run17: https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52936812347
- Industrial artifact: `18318906636`
- Rapid artifact: `18318686717`
- Signal artifact: `18319855076`
- Q4 Run16 previous review: `docs/FRONTLINE_Q4_RUN16_VISUAL_REVIEW_AR.md`

لم يحدث Unreal import أو runtime test أو Android package لهذه الدفعة.
