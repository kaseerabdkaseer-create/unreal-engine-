# FRONTLINE — سجل تثبيت مهارات Unreal وتطوير الألعاب

**تاريخ التثبيت:** 31 كانون الأول 2026  
**الفرع:** `feature/frontline-asset-art-q4`  
**الهدف:** Unreal Engine 5.9 / C++ / Android أولاً، مع Windows 11 للتطوير المحلي.

أُضيفت هذه المهارات إلى `.agents/skills/` داخل المستودع. تم نسخ ملفات المهارات ومراجعها الضرورية مع الاحتفاظ بتراخيص المصدر. وجود skill لا يعني أن كل مثال أو إضافة فيها مناسب تلقائياً للمشروع.

## مهارات Unreal 5.9 المثبتة

المصدر: [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)  
نسخة المصدر: `87a50afff22be42be0deb8f60c85fac1189794e4`  
الترخيص: Apache-2.0، محفوظ في `.agents/skills/THIRD_PARTY_LICENSES/awesome-gamedev-agent-skills-Apache-2.0.txt`.

| المهارة | المسار المحلي | الاستخدام |
|---|---|---|
| `unreal-blueprints` | `.agents/skills/unreal-blueprints/SKILL.md` | Blueprint، Event Graph، Interfaces وDispatchers |
| `unreal-cpp-gameplay` | `.agents/skills/unreal-cpp-gameplay/SKILL.md` | C++، Gameplay Framework، UCLASS/UPROPERTY، GC وBuild.cs |
| `unreal-enhanced-input` | `.agents/skills/unreal-enhanced-input/SKILL.md` | تحكم الهاتف والكمبيوتر، Input Actions وMapping Contexts |
| `unreal-behavior-trees` | `.agents/skills/unreal-behavior-trees/SKILL.md` | AI الوحدات، Blackboard وBehavior Trees وEQS/StateTree |
| `unreal-niagara` | `.agents/skills/unreal-niagara/SKILL.md` | المؤثرات البصرية Niagara وميزانيات CPU/GPU |
| `unreal-packaging` | `.agents/skills/unreal-packaging/SKILL.md` | UAT BuildCookRun، الطبخ والتجهيز وفحوص الحزم |

المهارات الست تصرّح باستهداف UE 5.9، لكنها لا تُغني عن البناء الفعلي وتجربة المحرر والجهاز.

## المهارة المساندة

المصدر: [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills)  
نسخة المصدر: `2a775921812cc1621a104c29adc2a72d0d243b9d`  
المهارة: `game-developer` — إصدار المصدر 1.1.0  
الترخيص: MIT، محفوظ في `.agents/skills/THIRD_PARTY_LICENSES/Jeffallan-claude-skills-MIT.txt`.

المسار: `.agents/skills/game-developer/SKILL.md`  
ملاحظات FRONTLINE: `.agents/skills/game-developer/FRONTLINE_USE.md`.

هذه مهارة عامة مساندة؛ المهارات المتخصصة في Unreal تتقدم عليها. أمثلة Unity لا تُنسخ إلى Unreal، ومثال الإدخال القديم لا يحل محل Enhanced Input في UE 5.9.

## مهارات FRONTLINE الموجودة مسبقاً

- `frontline-terrain-worldbuilding`: الجبال والوديان والممرات وLandscape وPCG وقابلية اللعب.
- `frontline-world-art` و`frontline-blender-asset-production`: هوية البيئة والمجسمات وPBR والمراجعة.
- `blender-modeler`: إنتاج المجسمات وقياسها ومراجعة الزوايا.
- `frontline-unreal-quality` و`unreal-packaging` و`gamedev-performance`: فحوص Unreal والبناء والأداء.
- `frontline-system-architecture` و`frontline-game-quality`: مهارتان قديمتان خاصتان بـGodot 4.8؛ لا تُستخدم تعليماتهما البرمجية أو إجراءات الجودة مع Unreal.
- `frontline-rts-controls` و`frontline-mobile-ui-ux`: تحكم RTS وواجهة الهاتف.

## مهارات FRONTLINE الخاصة بـUnreal 5.9

- `.agents/skills/frontline-unreal-system-architecture/SKILL.md`: بديل Unreal لمهارة architecture القديمة؛ يحدد حدود Subsystems وActors وGC والحفظ والأنظمة.
- `.agents/skills/frontline-unreal-quality/SKILL.md`: بديل Unreal لمهارة game-quality القديمة؛ يحدد بوابات C++ Compile وPIE وUAT وAndroid Device QA.
- `frontline-system-architecture` و`frontline-game-quality` يحتويان إرشادات Godot 4.8؛ احتُفظ بهما كسجل تاريخي فقط ولا يُستخدمان لإنتاج Unreal.
- `frontline-localization` يحتفظ بمتطلبات اللغة والاتجاه RTL/LTR، لكن آلية Godot Autoload فيه لا تنطبق على Unreal.
- `game-mechanics-design` و`game-systems-design` و`game-balance` و`gamedev-performance` مهارات تصميم/تحليل عامة، وتُستخدم دون نسخ أمثلتها الخاصة بأي محرك.

## ترتيب الاستخدام

1. C++: اقرأ `unreal-cpp-gameplay` قبل إنشاء أو تعديل كود اللعب.
2. Blueprint: اقرأ `unreal-blueprints` قبل تعديل الرسوم البيانية.
3. تحكم الهاتف والكمبيوتر: اقرأ `unreal-enhanced-input` مع `frontline-rts-controls` و`frontline-mobile-ui-ux`.
4. ذكاء الوحدات: اقرأ `unreal-behavior-trees` مع `frontline-tactical-ai`؛ لا تضف BT وStateTree معاً دون سبب.
5. المؤثرات: اقرأ `unreal-niagara` مع `gamedev-performance`، وحدد CPU/GPU بالقياس.
6. الجودة والحزم: اقرأ `frontline-unreal-quality` مع `unreal-packaging` و`gamedev-performance`. فحص GitHub لا يساوي Compile أو APK مثبتاً ومجرباً.
7. الجبال والخرائط: اقرأ `frontline-terrain-worldbuilding` و`frontline-world-art`.

## سياسة التوافق

- تحقق من `EngineAssociation` داخل `.uproject` قبل التطبيق.
- بعض المراجع الداخلية تعرض أمثلة UE 5.8؛ تحقق من API قبل تشغيلها على 5.9.
- لا تثبت Plugins إضافية أو خدمات مدفوعة لمجرد ذكرها داخل skill.
- لا تدّعِ نجاح C++ أو Packaging أو أداء Android إلا بمخرجات Build ونتائج تشغيل قابلة للمراجعة.
- لا تعامل أرقام الأداء العامة على أنها ميزانية نهائية؛ حدد ميزانية FRONTLINE من جهاز Android المستهدف.

## سجل المصادر

- `gamedev-skills/awesome-gamedev-agent-skills` — commit `87a50afff22be42be0deb8f60c85fac1189794e4`, Apache-2.0.
- `jeffallan/claude-skills` — commit `2a775921812cc1621a104c29adc2a72d0d243b9d`, MIT.
