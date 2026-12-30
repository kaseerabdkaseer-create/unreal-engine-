# FRONTLINE — Project Knowledge Base
>
> المرجع الدائم للمشكلات، أسبابها، حلولها، قرارات البناء، وملاحظات الاختبار البصري.
> يجب مراجعة هذا الملف قبل أي تغيير كبير أو إعادة تشغيل workflow، وتحديثه بعد كل مشكلة أو تجربة ذات قيمة.

## 1) قواعد العمل

1. لا نكتفي بتسجيل رسالة الخطأ؛ نبحث عن **السبب الجذري** ونميّز المؤكد عن الفرضية.
2. لا نعلن نجاح الإصلاح إلا بعد وجود دليل تحقق واضح (نجاح خطوة، اختبار، APK صالح، أو تجربة تشغيل فعلية).
3. قبل إعادة تشغيل أي بناء، نراجع السجل لتجنب تكرار نفس السبب أو تنزيلات/عمليات مكلفة بلا داعٍ.
4. نسجل دائماً: العرض، الأثر، الدليل، السبب، الإصلاح، التحقق، والوقاية من التكرار.
5. نربط كل سجل بمعرّف GitHub Actions run/job، وCommit SHA، والملفات المتأثرة متى توفرت.
6. نفرّق بين:
   - **Confirmed**: سبب مثبت بالسجلات أو إعادة إنتاج موثوقة.
   - **Hypothesis**: تفسير محتمل لم يُثبت بعد.
   - **Resolved**: الإصلاح اجتاز التحقق المحدد.
   - **Open**: ما زالت المشكلة أو نقطة التحقق مفتوحة.
7. لا نخلط بين نجاح فحوصات workflow وبين اكتمال اللعبة: اكتمال المعاينة يتطلب APK قابل للتثبيت، ثم تشغيله وتجربة المشهد بصرياً على Android.
8. بعد كل تجربة مستخدم، نحوّل الملاحظات إلى مهام قابلة للتتبع، مع معيار قبول واضح قبل تعديل الأصول أو الرسومات.

## 2) قالب تسجيل مشكلة جديدة (Postmortem)

انسخ القالب التالي لكل مشكلة:

### [INCIDENT-ID] عنوان واضح — التاريخ

- **الحالة:** Open / Investigating / Resolved
- **المرحلة:** إعداد البيئة / تنزيل المحرك / ترجمة C++ / استيراد الأصول / Cook / Package / APK / تجربة Android
- **العَرَض:** ماذا ظهر بالضبط؟
- **الأثر:** ماذا منعنا من إنجازه؟
- **الدليل:** رابط Run/Job، اسم الخطوة، مقتطف السجل، أو صورة.
- **السبب الجذري:** Confirmed أو Hypothesis، مع شرح الدليل.
- **الإصلاح:** ما الذي تغير فعلياً؟
- **الملفات المتأثرة:** مسارات الملفات.
- **Commit:** SHA ورابطه.
- **التحقق:** ما الاختبار الذي أثبت نجاح الإصلاح؟ وما نتيجته؟
- **الوقاية:** ما الفحص أو القاعدة التي تمنع تكرار المشكلة؟
- **ملاحظات لاحقة:** ما الذي بقي غير محسوم؟

## 3) سجل المشكلات والدروس المؤكدة

### KB-001 — ضغط مساحة القرص أثناء البناء
- **المجال:** GitHub Actions runner.
- **العَرَض:** فشل البناء بسبب عدم كفاية مساحة القرص.
- **الإصلاح المسجل:** إضافة خطوات تنظيف لتوفير مساحة قبل العمليات الثقيلة.
- **الوقاية:** مراقبة مساحة القرص قبل تنزيل/ترجمة مكونات Unreal الكبيرة، وعدم تكرار ملفات البناء غير اللازمة.
- **الحالة:** إصلاح سابق مطبق؛ راجع workflow عند تغيير خطوات التنظيف.

### KB-002 — اسم Plugin غير صحيح
- **العَرَض:** workflow كان يشير إلى `InterchangeFramework`.
- **السبب:** اسم Plugin المستخدم لا يطابق اسم Unreal Plugin الفعلي المطلوب.
- **الإصلاح:** تصحيح الاسم إلى `Interchange`.
- **الوقاية:** التحقق من أسماء Plugins من ملفات المحرك/ملفات .uplugin قبل تعديل إعدادات المشروع.
- **الحالة:** إصلاح مطبق سابقاً.

### KB-003 — عدم تطابق اسم Module في Build.cs
- **العَرَض:** عدم تطابق تعريف الصنف/المنشئ في ملف Build.cs مع اسم الـModule.
- **الإصلاح:** توحيد اسم الصنف والمنشئ مع اسم Module الفعلي `FRONTLINEPreview`.
- **الوقاية:** فحص تطابق اسم Module وملف Build.cs وملفات Target قبل البناء.
- **الحالة:** إصلاح مطبق سابقاً.

### KB-004 — عدم توافق إعدادات C++ وBuild Settings مع Unreal 5.9
- **العَرَض:** اختلاف إعدادات المشروع/Target عن متطلبات أو إعدادات المحرك.
- **الإصلاحات المسجلة:** اعتماد C++20، ثم تحديث BuildSettingsVersion حسب توافق المحرك؛ انتقل الإعداد إلى V8 في Target settings.
- **الوقاية:** مطابقة إعدادات المشروع مع نسخة Unreal الفعلية وعدم نسخ إعدادات من إصدار آخر دون تحقق.
- **الحالة:** إصلاحات مطبقة سابقاً؛ أعد فحصها عند ترقية إصدار Unreal.

### KB-005 — فرض Engine-Unique Build
- **العَرَض:** إعداد Target يفرض بيئة بناء مستقلة للمحرك.
- **السبب المؤكد:** وجود `BuildEnvironment = TargetBuildEnvironment.Unique;` في `Unreal/Source/FRONTLINEPreviewEditor.Target.cs` كان يفرض engine-unique build.
- **الإصلاح:** إزالة هذا السطر، وإضافة preflight يرفض عودته.
- **الوقاية:** إبقاء فحص preflight وعدم إعادة السطر دون مبرر موثق.
- **الحالة:** إصلاح مطبق سابقاً.

### KB-006 — بناء Unreal Engine من المصدر استغرق وقتاً غير عملي
- **العَرَض:** مسار بناء المحرك من المصدر بقي طويلاً في ترجمة هدف المحرر ولم يصل إلى استيراد الأصول.
- **القرار والإصلاح:** إيقاف/إلغاء المسار القديم وتحويله إلى رسالة توجيه، واعتماد صورة Unreal 5.9 الجاهزة لتقليل البناء إلى Module المشروع فقط.
- **الدليل:** التشغيل القديم `52284548548` انتهى بحالة cancelled بعد اعتماد المسار البديل.
- **الوقاية:** عدم إعادة تشغيل workflow بناء المحرك من المصدر؛ استخدام المسار الموحد للصورة الجاهزة.
- **الحالة:** المسار القديم متقاعد.

### KB-007 — فحص صورة Unreal الجاهزة افترض وجود مسارات/أوامر غير مناسبة
- **العَرَض:** الفحص الأول تعثر لأنه اشترط `Engine/Extras/Android` وشغّل `UnrealEditor-Cmd -version` كشرط نجاح.
- **التوضيح:** غياب `Engine/Extras/Android` في صورة slim لا يعني غياب ملفات Android الأساسية، وفشل أمر `-version` لا يثبت أن ملف المحرر غير موجود.
- **الإصلاح:** جعل مجلد Extras اختيارياً، وفحص مسارات Android الأساسية، والتحقق من اعتماديات مكتبات المحرر المشتركة بواسطة `ldd`.
- **الدليل:** GitHub Actions run `52302607394` نجح؛ `PREBUILT_ENGINE_VALIDATION=PASS` و`ENGINE_VERSION=5.9` و`EDITOR_AND_UAT=PASS` و`ANDROID_PLATFORM_FILES=PASS`.
- **الوقاية:** لا نفرض مساراً اختيارياً في صورة slim، ولا نستخدم أمراً غير مدعوم كاختبار وحيد لوجود المحرر.
- **الحالة:** الفحص المصحح نجح.

### KB-008 — Android setup action v3 استدعى حزمة SDK قديمة
- **العَرَض:** خطوة إعداد Android فشلت عند تنفيذ `sdkmanager tools` برسالة `Failed to find package 'tools'`.
- **التوضيح:** سجل التشغيل ذكر `All SDK package licenses accepted`؛ الخطأ كان في طلب حزمة `tools` القديمة، وليس دليلاً على رفض التراخيص.
- **الإصلاح:** تحديث `android-actions/setup-android` من v3 إلى v4 على الفرعين.
- **الدليل:** فشل التشغيل السابق `52306609768`، ثم نجاح خطوة إعداد Android في التشغيل `52306921755`.
- **الوقاية:** إبقاء الإجراء على v4 ومراجعة تغييرات أدوات Android الرسمية عند تحديثه.
- **الحالة:** الإصلاح اجتاز خطوة الإعداد في التشغيل الحالي.

### KB-009 — تنزيل صورة Unreal الكبيرة يتكرر بين GitHub runners
- **السبب:** كل workflow run يحصل على runner مؤقت ونظيف؛ صورة Unreal تقارب 25.2 GB، وحد GitHub cache الرسمي المتاح لهذا الاستخدام أصغر من حجم الصورة.
- **الأثر:** لا تنتقل صورة Docker تلقائياً من تشغيل إلى آخر، وقد يعاد تنزيلها في كل run جديد.
- **الإصلاح/القرار:** جمع فحص البيئة، ترجمة Module المشروع، استيراد الأصول، والتغليف في مهمة موحدة بحيث تُسحب الصورة مرة واحدة داخل نفس التشغيل.
- **الوقاية:** تجنب تقسيم هذه المراحل إلى workflows منفصلة تتطلب تنزيل الصورة مجدداً.
- **الحالة:** تصميم المسار الموحد مطبق؛ راقب زمن التنزيل الفعلي وأي فشل جديد.

### KB-010 — حصر أصول المعاينة على المباني والبيئة
- **الهدف:** APK بصري فقط، لا يتضمن المركبات أو القتال.
- **التغيير:** importer يختار 10 مبانٍ و9 عناصر بيئية، ويتجاهل 8 نماذج المركبات/الوحدات.
- **التحقق المصمم:** التأكد من استيراد 19 mesh و19 textures.
- **الملف:** `Unreal/BuildScripts/import_frontline_glb_assets.py`.
- **Commit:** `f9c39fccc7ccba3cbfbc482cc3fb857d42d54f00`.
- **الحالة:** تم التحقق داخل المحاولة `161782927603`: 19 meshes + 19 preview textures.

## 4) حالة البناء الحالية المسجلة

- **Workflow:** FRONTLINE Android Visual Preview.
- **الفرع:** `preview/android-visual-only`.
- **Run:** `52306921755`.
- **رابط التشغيل:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52306921755
- **المحاولات داخل التشغيل:** `161767530216` (الأولى)، `161775440526` (الثانية)، `161782927603` (الأحدث وقت التشخيص).
- **النتيجة الأخيرة المتحققة:** المحاولة `161782927603` انتهت `failure` في خطوة Cook/Package، وليس أثناء تنزيل صورة المحرك.
- **ما نجح في المحاولة الأخيرة:** تنزيل Unreal 5.9، ترجمة هدف Editor للمعاينة، استيراد 19 Mesh و19 preview textures، وتحديث descriptor التغليف.
- **ما فشل:** استدعاء AutomationTool/BuildCookRun قبل بدء Cook/Package، بسبب غياب `DefaultGameTarget` مع وجود هدفي Game باسم `FRONTLINE` و`FRONTLINEPreview`.
- **ما لم يحدث:** لم يُنتج APK؛ تخطيتا خطوتا فحص APK ورفعه. رُفع Artifact التشخيص فقط.
- **التصحيحات السابقة:** أخطاء ترتيب include وتعريف LightComponent ونصف قطر PointLight عولجت، وأثبتت المحاولة الأخيرة وصول الترجمة والاستيراد إلى النجاح.
- **التصحيح الحالي:** تعديل workflow لإضافة `DefaultGameTarget=FRONTLINEPreview` داخل نسخة CI المؤقتة فقط، دون تعديل ملف `Unreal/Config/DefaultEngine.ini` المحفوظ أو تغيير إعدادات مشروع الإنتاج.
- **مهم:** أي تشغيل جديد على GitHub-hosted runner سيعيد تنزيل صورة Unreal الكبيرة؛ لذلك لا نعيد التشغيل قبل التأكد من أن التعديل الجديد موجود على commit التشغيل.
- **الحالة:** إصلاح إعداد الهدف محفوظ في commit جديد؛ التحقق الكامل ينتظر تشغيل workflow جديد.

## 5) سجل تجربة APK والملاحظات البصرية

بعد توفر APK وتثبيته وتشغيله، نسجل كل ملاحظة على حدة. لا نعدّل المجسمات عشوائياً قبل تحديد المشكلة ومعيار القبول.

### قالب ملاحظة/طلب تطوير

#### [VISUAL-ID] عنوان الملاحظة
- **العنصر:** اسم المبنى/عنصر البيئة/المشهد.
- **الفئة:** شكل المجسم / النسب والمقياس / التفاصيل الهندسية / الخامات والمواد / الإضاءة / الظلال / الألوان / الكاميرا / ترتيب المشهد / الأداء.
- **الملاحظة كما وصفها المستخدم:** النص الأصلي أو ملخص أمين دون تغيير المقصود.
- **المتوقع:** كيف ينبغي أن يبدو أو يعمل بصرياً؟
- **المشاهد فعلياً:** ما الذي ظهر في APK؟
- **الدليل:** صورة/فيديو/لقطة شاشة، مع اسم الملف أو الرابط.
- **الأولوية:** P0 مانع / P1 عالية / P2 متوسطة / P3 تحسين.
- **التغيير المقترح:** تعديل محدد قابل للتنفيذ.
- **معيار القبول:** علامة واضحة يمكن من خلالها الحكم على نجاح التعديل.
- **الإصدار/Commit:** أين نُفذ التعديل؟
- **التحقق:** على أي جهاز/إعدادات/نسخة APK جرى الاختبار، وما النتيجة؟
- **الحالة:** Open / Planned / In Progress / Verified.

### قائمة فحص أول تجربة
- هل APK يثبت ويفتح دون انهيار؟
- هل تظهر المباني العشرة وعناصر البيئة التسعة المتوقعة؟
- هل المجسمات كاملة وواضحة، وهل توجد أجزاء مفقودة أو تداخلات؟
- هل المقاييس والنسب والعلاقات بين العناصر مقنعة؟
- هل الخامات والألوان والإضاءة والظلال تظهر كما هو مقصود؟
- هل الكاميرا تعرض المشهد بوضوح؟
- هل يوجد تقطيع أو بطء أو تحميل طويل أو مشاكل حرارة ملحوظة؟
- هل تعمل التجربة على اتجاه الشاشة Landscape؟
- هل تم اختبار الحفظ وإعادة فتح التطبيق إذا كانت ميزة الحفظ ضمن نطاق النسخة؟

## 6) سجل القرارات

سجل هنا أي قرار يغيّر اتجاه المشروع أو يحدد ما يدخل/لا يدخل في النسخة، مع السبب والتاريخ والفرع/Commit. القرار المؤكد لا يُستبدل بصمت؛ يسجل قرار جديد يشرح سبب تغييره.

### DEC-001 — تجميع التطويرات قبل تغليف APK النهائي
- **التاريخ:** 2026-12-28.
- **القرار:** عدم إنشاء APK جديد بعد كل تعديل صغير. نجمع أولاً قائمة التطويرات المطلوبة وننفذ تحسينات المجسمات والرسومات والخامات والإضاءة وتكوين المشهد، ثم ننشئ APK عند الوصول إلى نقطة اختبار/تسليم متفق عليها.
- **السبب:** صورة Unreal 5.9 كبيرة (نحو 25.2 GB)، وGitHub-hosted runners مؤقتة؛ التشغيل الجديد لا يرث صورة Docker من التشغيل السابق، لذلك يعيد تنزيلها.
- **الاستثناء:** يمكن إجراء APK وسيط إذا ظهر احتياج اختبار محدد لا يمكن حسمه من معاينات الأصول، وبعد توضيح كلفة إعادة التنزيل.
- **ضبط الجودة:** لا نكدّس تعديلات غير مفهومة أو غير قابلة للتتبع؛ نسجل كل تغيير ومعيار قبوله، ونفصل بين الإصلاحات المؤكدة والافتراضات.
- **الحالة:** معتمد كخطة دورة التطوير الحالية، ويُراجع عند ظهور خيار تخزين/runner دائم يقلل كلفة التنزيل.

### DEC-002 — تثبيت مسار APK المعرض وخط إنتاج الأصول
- **التاريخ:** 2026-12-30.
- **القرار:** APK المعرض المطلوب هو نفس تطبيق `AndroidPreview/` الذي سبق بناؤه وتسليمه، ويُوسع إلى 64 أصلاً. لا يُستبدل بمشروع Unreal Visual Preview ولا يُعاد تصميم تجربة المعرض.
- **القرار الفني:** ألوان وخلفية وإضاءة العارض هي وسائل فحص فقط، وليست ألوان اللعبة النهائية أو اعتماد خامات الإنتاج.
- **القرار الفني الثاني:** تطوير المباني والأصول يعتمد على مراجع بصرية موثقة ومراجعة مهارات Blender، بما فيها اكتشاف وقراءة مهارات إضافية بعد فحص مصدرها وترخيصها وأمانها، لا الاكتفاء بتوليد مجسمات إجرائية.
- **قاعدة التنفيذ:** الخطة النهائية v1.3 هي مرجع ترتيب المراحل؛ لا نغيّر مسارها أو نطلب من المستخدم تكرار الملاحظات. أي تعديل لاحق يسجل كقرار جديد مع سببه.
- **الحالة:** معتمد؛ بناء APK الـ64 واختباره على الهاتف ما زالا مفتوحين.

## 7) مراجعة ما قبل أي بناء جديد

- [ ] مراجعة هذا الملف وسجلات الأعطال المفتوحة.
- [ ] التأكد من الفرع والـCommit المقصودين.
- [ ] قراءة آخر حالة workflow بدلاً من الاعتماد على لقطة قديمة.
- [ ] عدم تشغيل بناء مكرر إذا كانت المهمة الحالية تعمل.
- [ ] التأكد من أن التغييرات المطلوبة ضمن نطاق المعاينة البصرية.
- [ ] تحديد خطوة النجاح الفعلية التالية، وعدم مساواة نجاح preflight بنجاح APK.
- [ ] بعد انتهاء التشغيل، تسجيل النتيجة والدليل وتحديث هذا الملف.

---
آخر تحديث تأسيسي: 2026-12-28.


### KB-011 — فشل ترجمة C++ بعد نجاح تنزيل Unreal 5.9
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52306921755` / `161767530216`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52306921755
- **العَرَض:** اكتمل تنزيل صورة المحرك، لكن خطوة `Compile the project, import visual assets, and package APK` انتهت بالفشل.
- **ما نجح:** الخطوات 1–9، بما فيها تسجيل الدخول إلى GHCR وتنزيل صورة `dev-slim-5.9.0`.
- **ما لم يحدث:** لم يبدأ استيراد الأصول، ولم يصل التشغيل إلى Cook أو Package، ولم يُنتج APK.
- **السبب الجذري المؤكد من سجل المترجم:**
  1. `FRONTLINEPreview.cpp(1)`: الرسالة `Expected FRONTLINEPreview.h to be first header included.`
  2. `FrontlineVisualPreviewGameMode.cpp`: استدعاءات `GetLightComponent()->SetIntensity/SetAttenuationRadius` تعاملت مع `ULightComponent` كنوع غير مكتمل لغياب تضمينه.
- **الإصلاح البرمجي المطبق:**
  1. جعل `#include "FRONTLINEPreview.h"` أول include في `FRONTLINEPreview.cpp` — Commit `c6ec328892efadb1a17141b1253ef16228b0e04a`.
  2. إضافة `#include "Components/LightComponent.h"` إلى `FrontlineVisualPreviewGameMode.cpp` — Commit `437502fd4e0daa988bb89c84d122cc2f3e26df67`.
- **التحقق:** المحاولة الأحدث `161782927603` تجاوزت ترجمة C++ واستوردت الأصول بنجاح؛ وبذلك ثبتت إصلاحات هذا السجل ضمن مسار المعاينة. بقي فشل منفصل في إعداد اختيار Game target عند UAT، موثق في KB-013.
- **الأثر على الوقت:** استهلك تنزيل الصورة قرابة 9 دقائق في هذا التشغيل، ثم انتهى runner المؤقت. سيعيد التشغيل المستقل التالي تنزيل الصورة.
- **الوقاية:** لا نشغّل APK workflow بعد كل تعديل صغير؛ نجمع التعديلات ونراجعها، ونشغّل التغليف عند بلوغ نقطة اختبار/تسليم متفق عليها. لا نفترض أن التنزيل سيبقى محفوظاً بين GitHub-hosted runners.



## 8) فصل مسار المعاينة البصرية عن اللعبة الأساسية

### المسار A — تطبيق Android 3D Asset Preview (APK المعرض السابق والمطلوب توسيعه)
- **المصدر:** `AndroidPreview/` على فرع `feature/android-preview-64-assets`.
- **التقنية:** Android WebView + Three.js + Gradle، مع ملفات GLB والصور وJavaScript مضمنة للعمل Offline.
- **معرّف التطبيق:** `com.frontline.visualpreview`.
- **دليل النسخة السابقة:** run `52663955401` نجح ورفع Artifact `FRONTLINE-Android-3D-Preview` (ID `18205047357`، نحو 25.8 MB)، وكان يعرض 19 أصلاً مع اختيار وتدوير وتقريب/تبعيد وبحث وتصنيفات عربية.
- **الهدف الحالي:** إعادة بناء نفس التطبيق ونفس تجربة المستخدم، لكن مع حزمة الهاتف الحديثة ذات 64 أصلاً. ليس تطبيقاً جديداً ولا مشروع Unreal.
- **مصدر الحزمة الحديثة:** run `52776039363`، Artifact `frontline-phone-asset-preview-kit` (ID `18251067672`؛ نحو 206 MB).
- **التوزيع:** 46 مبنى أساسياً + `Bastion` واحد Legacy + 8 وحدات/مركبات + 9 عناصر بيئية.
- **التحكم المطلوب:** اختيار من المكتبة، بحث وفلاتر، تدوير بالسحب، تقريب/تبعيد باللمس المتعدد، تحريك العرض، وإعادة ضبط الكاميرا.
- **ما لا يثبته:** لا يثبت مباراة RTS أو تصادم Unreal أو توازن الاقتصاد أو سلوك اللعبة أو ألوانها الإنتاجية.
- **بوابة نجاحه:** APK جديد مثبت ويعمل على Android، ويتحقق فعلياً من 64 نموذجاً وصورهم المصغرة، وتعمل وظائف الاختيار والكاميرا والفئات دون اتصال أو انهيار.

### المسار B — FRONTLINE Production Game (اللعبة الأساسية)
- **ملف المشروع:** `Unreal/FRONTLINE.uproject`.
- **المرجع:** `docs/ANDROID_ONLY_GAMEPLAY_MASTER_PLAN.md` و`docs/FRONTLINE_FULL_GAME_VISION_AND_CONTENT_ROADMAP_AR.md` و`docs/UNREAL_IMPLEMENTATION_STATUS.md`.
- **الغرض:** لعبة RTS أصلية كاملة على Android ARM64/landscape/offline single-player.
- **حالة المصدر حسب وثيقة التنفيذ:** أنظمة الكاميرا واللمس والاقتصاد والبناء والإنتاج والأهداف والقائد والبحث والخصم موجودة بدرجات مختلفة على مستوى المصدر/اختبارات العقود؛ لكنها ليست مثبتة كنسخة تشغيل حتى تجتاز ترجمة C++ كاملة مع Unreal 5.9 وتشغيل Editor ومباراة فعلية واختبار الحفظ/التحميل والجهاز.
- **قاعدة مهمة:** نجاح Visual Preview APK لا يعني نجاح أو اكتمال Production Game APK؛ لكل مسار بواباته ونتائجه المستقلة.

### المسار C — Unreal visual-import experiment
- **ملف المشروع:** `Unreal/FRONTLINEVisualPreview.uproject`.
- هذا مسار معاينة Unreal منفصل لا ينبغي الخلط بينه وبين APK AndroidPreview الذي سبق للمستخدم تجربته. لا يُستخدم بديلاً عن مسار APK المعرض الحالي.

### قرار دورة العمل بعد المعاينة
1. نستخدم Android 3D Asset Preview APK كأداة فحص المجسمات، لا كإصدار اللعبة الأول.
2. بعد تجربة المستخدم، نسجل كل ملاحظة مع صورة/اسم الأصل والمتوقع/الفعلي والأولوية ومعيار القبول.
3. نراجع مراجع واقعية ومهارات Blender ذات صلة قبل إنشاء أو إعادة عمل الأصول؛ لا نكتفي بتوليد أشكال إجرائية جديدة.
4. نحسّن الأصول في ملفات Blender الأصلية ثم نصدّر GLB/المعاينات ونراجع الجودة وفق السلم: Reference → Blockout → silhouette/geometry → UV/PBR → GLB → عارض الهاتف → Unreal import/LODs → كاميرا اللعب والإضاءة → Android profiling.
5. لا نوسع الإنتاج النهائي لكل الأصول قبل اجتياز عينة ممثلة وفحصها في كاميرا اللعب وعلى الهاتف.
6. بالتوازي، نواصل إغلاق بوابات اللعبة الأساسية في `FRONTLINE.uproject`: ترجمة C++، تشغيل المباراة، اللمس، واجهة المستخدم، اقتصاد/بناء/إنتاج/أهداف، حفظ/تحميل، وأداء الهاتف.
7. نغلف APK عند بوابات اختبار واضحة، لا بعد كل تعديل صغير. كل APK أداة تحقق ولا يعني اكتمال اللعبة.

### ملاحظة توثيق مفتوحة
- `README.md` يذكر أن المستودع يحتوي مشروع Unreal واحداً فقط وهو `Unreal/FRONTLINE.uproject`، بينما فرع المعاينة الحالي يحتوي أيضاً `Unreal/FRONTLINEVisualPreview.uproject`. يلزم لاحقاً تحديث README أو توضيح أن مشروع المعاينة استثناء مؤقت، وعدم ترك وصف المستودع متناقضاً.
- `docs/UNREAL_IMPLEMENTATION_STATUS.md` يذكر فرع تطوير `feature/air-domain-wraith-flight` بينما العمل الجاري هنا على `preview/android-visual-only`; يجب مراجعة/تحديث بيانات الفرع النشط عند توحيد التوثيق.

## 9) لقطة حالة البناء أثناء مراجعة الخطة — 2026-12-28
- **Workflow run:** `52306921755`.
- **Latest job attempt:** `161775440526`.
- **الحالة:** `in_progress`.
- **الخطوات 1–8:** مكتملة بنجاح.
- **الخطوة 9:** تنزيل صورة Unreal 5.9 قيد التنفيذ.
- **الخطوات 10–12:** لم تبدأ وقت اللقطة؛ وهي الترجمة/الاستيراد/التغليف ثم التحقق ورفع APK.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52306921755
- **مهم:** هذه لقطة حالة فقط؛ يعاد الفحص قبل إعلان أي تقدم لاحق.


## 10) دراسة مرجعية خارجية — Generals وZero Hour
- **الملف:** `docs/GENERALS_REFERENCE_RESEARCH_AR.md`.
- **الغرض:** تحليل تدفق القوائم، إعداد Skirmish، واجهة المباراة، الاقتصاد، المباني الخدمية، التقدم، Zero Hour Challenge، والفجوات أمام FRONTLINE.
- **مصادره:** دليل Generals الأصلي، دليل Zero Hour، C&C Labs، ولقطات MobyGames.
- **حدود المقارنة:** فصل ميزات المصدر عن الميزات التي تحتاج تشغيل Unreal، وعدم اعتبار أي اقتراح قراراً منفذاً حتى يعتمد ويضاف إلى خارطة الطريق.
- **قرار أولي:** اعتماد مبادئ وضوح واجهة المباراة، Lobby القابل للتخصيص، مواقع تقنية محايدة، تحليل ما بعد المباراة، وشخصيات AI كموضوعات دراسة؛ تبقى إضافتها مرهونة بترتيب الأولويات وإغلاق بوابات اللعبة الأساسية.
- **Commit الدراسة:** `59afa0d6d71b49be31936d38e1c7c602bec129de`.


### KB-012 — استدعاء نصف قطر الإضاءة من النوع العام
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52306921755` / `161775440526`.
- **العَرَض:** بعد نجاح إصلاحي ترتيب الـinclude وتعريف LightComponent، أظهرت الترجمة خطأ واحداً: `ULightComponent` لا يملك `SetAttenuationRadius` في `FrontlineVisualPreviewGameMode.cpp:125`.
- **السبب الجذري المؤكد:** الدالة تخص `ULocalLightComponent`، بينما `GetLightComponent()` يعيد مؤشراً إلى النوع الأساسي `ULightComponent`. مصباح النقطة `APointLight` يوفّر مكوّنه المحدد عبر `PointLightComponent`.
- **المصدر الرسمي:** Unreal Engine API لـ `APointLight` يعرّف العضو `PointLightComponent`; ووثائق `ULocalLightComponent::SetAttenuationRadius` تحدد مكان الدالة:
  - https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/APointLight
  - https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/Components/ULocalLightComponent/SetAttenuationRadius
- **الإصلاح المطبق:** تضمين `Components/PointLightComponent.h` واستخدام `FillLight->PointLightComponent->SetAttenuationRadius(9000.0f)`.
- **الحالة:** Verified في المحاولة الأحدث `161782927603`؛ اجتازت ترجمة هدف المعاينة والاستيراد. لا يعني ذلك نجاح APK.
- **الوقاية:** استخدم واجهة المكوّن المتخصص عند استدعاء API غير موجودة في النوع الأساسي، وراجع نوع المؤشر الفعلي في Unreal API قبل استخدام الدوال.


## 11) الخطة النهائية المعتمدة لتطوير FRONTLINE
- **الملف الرئيسي:** `docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md`.
- **Commit:** `f4cb6cf50116d480e20b10f107f874a424063e9e`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/blob/preview/android-visual-only/docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md
- **ما يغطيه:** هوية المنتج ونطاق Android، رحلة اللاعب من تشغيل التطبيق حتى ما بعد المباراة، HUD وSkirmish Lobby، حلقة الاقتصاد والبناء والإنتاج، الذكاء الاصطناعي، فهرس الأصول، سلم الجودة، 11 مرحلة تنفيذية، مقارنة Generals/Zero Hour، بوابات القبول، المخاطر، وسياسة APK.
- **الفصل الحاسم:** `FRONTLINEVisualPreview.uproject` مشروع معاينة فنية مؤقت؛ `FRONTLINE.uproject` هو مشروع اللعبة الإنتاجي. لا يعني نجاح الأول اكتمال الثاني.
- **قاعدة التنفيذ:** نفحص الحالة الحالية قبل بناء جديد، ونغلق كل مرحلة بدليلها، ولا نعلن اكتمال مصدر/ميزة قبل ترجمة Unreal وتشغيلها واختبارها على Android عند انطباق ذلك.
- **README:** سيُحدّث ليشرح مشروع الإنتاج ومشروع المعاينة المؤقت وعدد الأصول الموثق، بدلاً من وصف المستودع بأنه مشروع واحد فقط.

### KB-013 — غياب DefaultGameTarget عند تغليف مشروع المعاينة
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52306921755` / `161782927603`.
- **رابط السجل:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52306921755
- **العَرَض:** نجحت ترجمة هدف Editor للمعاينة واستيراد الأصول الـ19، ثم فشل `RunUAT BuildCookRun` مباشرة برسالة: `Project contains multiple Game targets (FRONTLINE, FRONTLINEPreview) but no DefaultGameTarget is set in the [/Script/BuildSettings.BuildSettings] section of DefaultEngine.ini`.
- **الأثر:** لم يبدأ Cook/Package، ولم يُنتج APK. فحص APK ورفعه تم تخطيهما.
- **السبب الجذري المؤكد:** المشروعين `FRONTLINE.uproject` و`FRONTLINEVisualPreview.uproject` موجودان تحت مجلد `Unreal` نفسه ويتشاركان `Unreal/Config/DefaultEngine.ini`. يحتوي المستودع هدف Game أساسي `FRONTLINE` وهدف معاينة `FRONTLINEPreview`، بينما لا يحدد ملف الإعداد الافتراضي أيهما يجب اختياره في سياق UAT.
- **التصميم الوقائي:** لا نضع `DefaultGameTarget=FRONTLINEPreview` بشكل دائم في ملف الإعداد المشترك، لأن ذلك قد يجعل فتح/تغليف مشروع الإنتاج يختار هدف المعاينة خطأً.
- **الإصلاح المطبق:** workflow `.github/workflows/frontline-android-visual-preview.yml` يضيف الآن قسم `[/Script/BuildSettings.BuildSettings]` والإعداد `DefaultGameTarget=FRONTLINEPreview` إلى نسخة `DefaultEngine.ini` الموجودة داخل workspace المؤقتة في CI، مباشرة قبل `RunUAT BuildCookRun`. قبل التعديل يتحقق السكربت أن المشروع الجاري هو `FRONTLINEVisualPreview.uproject` وأن الـmodule وملف `FRONTLINEPreview.Target.cs` موجودان ومتطابقان. لا يُحفظ تعديل على `DefaultEngine.ini` في Git ولا يتغير إعداد مشروع الإنتاج.
- **Commit الإصلاح:** `c355ae67afc09c376b48ce54b789c53311dd4339`.
- **اختبار المنطق:** محاكاة Python لملف إعداد لا يحتوي قسم BuildSettings اجتازت الاختبار، وأنتجت القسم والقيمة المطلوبة. هذا اختبار للـoverlay وليس بديلاً عن تشغيل Unreal UAT.
- **التحقق النهائي:** Pending — يحتاج تشغيل workflow جديداً باستخدام commit الإصلاح، ثم التأكد من تجاوز اختيار الهدف وبدء Cook/Package وفحص APK ورفعه.
- **الوقاية:** إضافة فحص واضح في CI وعدم تعديل الإعداد المشترك لمشروعين مختلفين؛ يجب مراجعة سجل UAT قبل إعلان نجاح الإصلاح.

### KB-014 — غياب DefaultEditorTarget بعد إصلاح DefaultGameTarget
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52317362011` / `161802994028`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52317362011
- **الفرع والـCommit:** `preview/android-visual-only` / `c62aaf6f8e41f7cc534184ba0a42dc88621a1bfc`.
- **العَرَض:** نجح إعداد `DefaultGameTarget=FRONTLINEPreview` ثم أوقف UAT الإعداد بسبب وجود هدفي Editor (`FRONTLINEEditor` و`FRONTLINEPreviewEditor`) دون تحديد `DefaultEditorTarget`.
- **السبب الجذري المؤكد:** ملفا المشروعين يتشاركان `DefaultEngine.ini`، ويعرّف المستودع هدف Game وهدف Editor لكل مشروع. إصلاح اختيار Game وحده لم يكن كافياً.
- **الأثر:** لم يبدأ Cook/Package ولم يُنتج APK.
- **الإصلاح المطبق:** workflow يضيف في workspace المؤقتة، قبل ترجمة Editor وقبل استيراد الأصول، القيمتين معاً:
  - `DefaultGameTarget=FRONTLINEPreview`
  - `DefaultEditorTarget=FRONTLINEPreviewEditor`
  ولا يغيّر `Unreal/Config/DefaultEngine.ini` المحفوظ ولا إعداد مشروع الإنتاج.
- **مراجعة ما قبل البناء المضافة:** التحقق من ملف المشروع وJSON والوحدات، ملفي Target.cs ونوع كل هدف وارتباطهما بالـmodule، ملف ModuleRules، وجود إعدادات Android المطلوبة (اسم الحزمة/الاتجاه/ARM64)، وجود إضافات Interchange/Python للاستيراد، وملفات SDK/NDK/CMake الأساسية.
- **ترتيب المراحل بعد التعديل:** فحص مسبق سريع ← ترجمة هدف Editor ← استيراد 19 Mesh و19 Texture والتحقق منها ← إزالة إضافات المحرر من descriptor بعد انتهاء الاستيراد ← UAT Cook/Build/Stage/Package ← فحص APK واسم الحزمة وSHA-256 ← رفع APK.
- **Commit إصلاح المراجعة الشاملة:** `25077ac35e4d5e2e73e7d2640664c414c05d6802`.
- **اختبار منفذ:** محاكاة Python لملف إعداد مشابه للملف الحقيقي اجتازت إضافة القيمتين والتحقق منهما، كما تحققت من قيم Android وإضافات الاستيراد. هذا لا يثبت نجاح UAT أو APK.
- **الحالة:** Fix committed; full Unreal UAT/Android package verification pending.
- **الوقاية:** لا يبدأ أي compile أو asset import قبل نجاح فحص إعدادات المشروع والأهداف وAndroid؛ لا تُعلن المهمة ناجحة إلا بعد وجود APK سليم واجتياز فحص package name وchecksum والرفع.

### AUDIT-001 — مراجعة سلسلة بناء Visual Preview قبل إعادة المحاولة
- **التاريخ:** 2026-12-28.
- **النطاق الذي تمت مراجعته:** workflow الكامل من checkout وتنزيل artifact الأصلي، فحص manifest، Java/Android SDK/NDK/CMake، GHCR login وصورة Unreal، mount paths داخل Docker، أدوات Unreal، أهداف Game/Editor، project descriptor، plugins، importer، التحقق من عدد الأصول، UAT arguments، فحص APK، checksum، ورفع artifacts.
- **المشكلات المؤكدة التي ظهرت في المحاولات السابقة:** أخطاء C++ include/type، ثم غياب DefaultGameTarget، ثم غياب DefaultEditorTarget. جرى تسجيلها منفصلة أعلاه.
- **التغييرات الوقائية:** نقل فحص الأهداف والإعدادات إلى ما قبل compile/import، والتحقق من Game وEditor targets معاً بدلاً من اكتشافها بالتتابع داخل UAT.
- **مخاطر لم تثبت بعد:** توافق عملية Cook/Android packaging مع صورة Unreal 5.9 وSDK/NDK المختارين؛ إعدادات Gradle/manifest والتوقيع؛ حجم APK وزمن Cook؛ عرض المشهد على جهاز Android فعلي؛ لا يمكن إثبات هذه النقاط إلا باجتياز بقية مراحل التشغيل والاختبار.
- **الحد الحالي:** لم يتم إجراء تشغيل Unreal UAT جديد بعد Commit المراجعة؛ لذلك لا تصنف سلسلة البناء Resolved ولا يوجد APK حتى الآن.

### KB-015 — صورة Unreal dev-slim لا تدعم Android كمنصة بناء
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52320401631` / `161813396980`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52320401631
- **الفرع/Commit:** `preview/android-visual-only` / `f7cf4b48c8b4ffe002d6f39deb84cdbc66f2be18`.
- **العَرَض المؤكد:** بعد نجاح UAT setup، بدأ UnrealBuildTool بهدف `FRONTLINEPreview Android Development` ثم رفض المنصة برسالة `The Android platform is not supported from this engine distribution.` وانتهى AutomationTool بـExitCode=6.
- **ما نجح في التشغيل:** تثبيت Java 21 وAndroid command-line tools وSDK/NDK/CMake؛ تسجيل الدخول إلى GHCR؛ تنزيل صورة Unreal 5.9؛ فحوصات workflow؛ ترجمة هدف Editor للمعاينة؛ استيراد 19 Mesh و19 preview textures؛ تحديث descriptor التغليف.
- **ما لم ينجح:** بناء هدف Android؛ لم يبدأ Cook/Stage/Package؛ لم يُنتج APK؛ فحص APK ورفعه تم تخطيهما.
- **تحديث نتيجة التشخيص (Run `52324908300`):** لا يمكن اعتماد الاستنتاج السابق بأن ملفات Android غير موجودة أو أن التوزيعة تفتقد المنصة بالكامل. الفحص الأعمق وجد `AndroidPlatformSDK.cs` في `Engine/Source/Programs/UnrealBuildTool/Platform/Android/`، كما وجد مكتبات `AndroidTargetPlatform` داخل `Engine/Binaries/Linux/Android/`، إضافة إلى ملفات Android المصدرية. المسارات التي كانت NOT_FOUND في الفحص الأول كانت مسارات مفترضة غير صحيحة. غياب `Engine/Config/InstalledPlatforms.ini` وحده لا يثبت غياب دعم المنصة.
- **ما لا يزال مؤكداً:** محاولة UAT السابقة رفضت هدف Android برسالة `The Android platform is not supported from this engine distribution.` لكن السبب الداخلي الدقيق لم يُحسم بعد. الفحص الجديد فحص وجود الملفات والاعتمادات فقط ولم يستدعِ UBT لبناء هدف Android؛ لذلك `ANDROID_PLATFORM_FILES=PASS` لا يعني أن Android target قابل للبناء.
- **تمييز مهم من توثيق Epic:** صور `dev` و`dev-slim` هما صور تطوير مبنية على Installed Build؛ وصف Epic لـ`dev-slim` أنه يستبعد قوالب المشاريع ورموز التصحيح، وليس أن تثبيت SDK خارج الصورة يفعّل منصات إضافية. دعم المنصات في Installed Build يتطلب بناؤها/تضمينها صراحةً، وتذكر وثائق Epic خيار `-set WithAndroid=true` عند إنشاء Installed Build.
- **الإصلاح البرمجي السابق:** فحوصات Game/Editor target وإعدادات Android والأصول نجحت، ولا تُسجل كفشل جديد. العائق الآن هو اختيار/تجهيز توزيع محرك يحتوي دعم Android فعلياً.
- **الإجراء التالي قبل أي إعادة تنزيل كبيرة:** فحص ملفات التوزيعة داخل الحاوية (InstalledPlatforms/Android platform directory/Android toolchain build products) وتحديد هل صورة أخرى جاهزة تحتوي دعم Android. إذا لم توجد، يلزم إنشاء Installed Build مخصص مع Android support أو اعتماد بيئة بناء أخرى تحتويه؛ لا نكرر تشغيل نفس صورة dev-slim.
- **الحالة:** Root cause confirmed at engine-distribution capability level; replacement engine distribution not yet selected or validated. No APK.
- **الوقاية:** إضافة فحص صريح لدعم Android داخل UnrealBuildTool/Installed Build قبل استيراد الأصول أو بدء التغليف، وعدم اعتبار نجاح SDK/NDK setup دليلاً على دعم المنصة من المحرك.



### KB-016 — تصحيح تشخيص دعم Android في صورة UE 5.9
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52324908300` / `161828777336`.
- **الفرع/Commit:** `preview/android-visual-only` / `f0601daebec22abc738bff5ad1464306c5981667`.
- **النتيجة:** نجح الفحص التشخيصي بعد إصلاح shell syntax. وجد مجلدات Android الأساسية، وملف `Engine/Source/Programs/UnrealBuildTool/Platform/Android/AndroidPlatformSDK.cs`، وعدة مكتبات `AndroidTargetPlatform` في `Engine/Binaries/Linux/Android/`، كما اجتاز فحص اعتماديات UnrealEditor.
- **الخطأ المنهجي الذي صُحح:** كان الفحص الأول يبحث عن ملفات في مواقع محددة غير مطابقة لتخطيط UE 5.9 الفعلي، ثم عُمم غياب تلك المسارات خطأً إلى غياب دعم Android. كذلك فإن علامة `ANDROID_PLATFORM_FILES=PASS` الحالية تعني وجود ملفات فقط؛ لا تثبت نجاح UBT Android target.
- **الحالة الصحيحة:** سبب رفض UAT السابق ما زال غير محسوم. لا يوجد APK. يجب اختبار تسجيل المنصة والبناء الفعلي لهدف Android بواسطة UnrealBuildTool قبل استيراد الأصول، ثم متابعة Cook/Stage/Package فقط إذا نجح الاختبار.
- **الإجراء الوقائي التالي:** إضافة اختبار مبكر `Build.sh FRONTLINEPreview Android Development` بعد تجهيز SDK/NDK وقبل ترجمة Editor أو استيراد الأصول. يسجل الاختبار نجاح/فشل منصة Android مباشرة ويمنع تكرار استيراد الأصول المكلف قبل حسم قدرة المحرك على بناء الهدف.


### KB-017 — مسار مصدر Unreal 5.9 العام وبناء Android عبر Installed Build
- **التاريخ:** 2026-12-28.
- **الحالة:** Investigating — لم يبدأ تنزيل المصدر أو بناء المحرك.
- **الدليل الرسمي:** وثائق Epic الخاصة بتنزيل المصدر تذكر أن مستودع Unreal Engine لإصدارات 5.9 وما بعدها عام ولا يتطلب ربط حساب Epic بحساب GitHub؛ لكن تنزيل المصدر أو استخدامه يعني قبول Unreal Engine EULA. المستودع الرسمي الحالي هو `UnrealEngine/UnrealEngine`، وفرع الإصدار `5.9` موجود.
- **الدليل الفني:** ملف `Engine/Build/InstalledEngineBuild.xml` في فرع 5.9 يعرّف `WithAndroid` افتراضياً اعتماداً على `DefaultWithPlatform`، ويكون Android مفعّلاً افتراضياً في إعداد Installed Build ما لم تُستخدم خيارات تقصر البناء على منصة المضيف.
- **الاستنتاج:** يوجد مسار رسمي قابل للدراسة: مصدر UE 5.9 العام ثم إعداد/بناء Installed Build مع Android مفعّل، بدلاً من الاعتماد على توزيعة GHCR الحالية التي رفضت Android UBT target.
- **قيود مهمة:** هذا لا يثبت أن GitHub-hosted runner العادي يملك مساحة/ذاكرة/وقتاً كافياً لبناء المحرك كاملاً. كما أن وجود فرع المصدر العام لا يعني أن بناء المحرك قد تم أو أن APK أصبح ممكناً. يجب تقدير متطلبات التخزين والموارد قبل بدء تنزيل ضخم أو تشغيل بناء مكلف.
- **شرط الاستخدام:** لا يبدأ تنزيل أو استخدام مصدر Unreal قبل أن يراجع ولي الأمر اتفاقية EULA ويوافق عليها؛ لا تُقبل الاتفاقية نيابة عن المستخدم.
- **الخطوة التالية بعد الموافقة:** تنفيذ فحص موارد غير مكلف، ثم تصميم workflow منفصل يبني Installed Build مع `WithAndroid=true` أو يتحقق من توزيعة رسمية أخرى تحتوي دعم Android فعلياً. أول بوابة نجاح هي Android UBT target probe، وبعدها فقط نسمح بـCook/Package.
- **المراجع:** Epic — Downloading Source Code (UE 5.9 and later); Epic — Installed Build Reference Guide; GitHub — UnrealEngine/UnrealEngine branch 5.9.


### KB-018 — السبب الجذري المؤكد لتعطيل Android داخل صورة Unreal الرسمية
- **التاريخ:** 2026-12-28.
- **الحالة:** Root cause confirmed; custom Android-enabled image not yet built.
- **العَرَض:** UBT يرفض هدف Android بالرسالة `The Android platform is not supported from this engine distribution.` رغم وجود ملفات Android ومكونات SDK/NDK.
- **الدليل من تشغيل FRONTLINE:** Run `52327077579`، Job `161836253723`، فشل Android UBT probe قبل Cook/Stage/Package؛ لم يُنتج APK.
- **الدليل من مصدر Epic الرسمي، فرع 5.9:**
  1. `Engine/Extras/Containers/Dockerfiles/linux/dev-slim/Dockerfile` ونسخة `dev/Dockerfile` تبني Installed Build بخيار `-set:HostPlatformOnly=true`.
  2. `Engine/Build/InstalledEngineBuild.xml` يعرّف `DefaultWithPlatform=false` عند تفعيل `HostPlatformOnly`، ويجعل `WithAndroid` افتراضياً مساوياً لـ`DefaultWithPlatform`.
  3. `expand-runtime-args.py` يضيف `BUILDGRAPH_ARGS` إلى نهاية أمر BuildGraph، بعد الخيارات الثابتة في Dockerfile؛ لذلك يمكن تمرير override صريح `-set:WithAndroid=true`.
- **السبب الجذري المؤكد:** صورة `dev-slim-5.9.0` الحالية أُنشئت كـHost-platform-only Installed Build، ولذلك لم تُضمّن دعم Android الفعلي. غياب بعض ملفات المنصة لم يكن التشخيص الصحيح؛ الملفات المصدرية موجودة لكن المنصة لم تُضمّن في Installed Build.
- **التصحيح المقترح:** بناء صورة FRONTLINE مخصصة من Dockerfile الرسمي `dev-slim` لفرع UE 5.9 مع `BUILDGRAPH_ARGS="-set:WithAndroid=true -set:WithDDC=false -set:WithClient=false -set:WithServer=false"`. يظل Linux هو Host platform، ويضاف Android كهدف مدعوم. إيقاف DDC وClient/Server اختياري لتقليل وقت ومساحة البناء.
- **التحقق المطلوب:** (1) بناء الصورة المخصصة بنجاح، (2) فحص ملفات Android Installed Platform، (3) نجاح أمر `Build.sh FRONTLINEPreview Android Development` حتى إتمام UBT target probe، (4) بعدها فقط Cook/Stage/Package والتحقق من APK.
- **قيود الموارد:** بناء Installed Build من المصدر عملية ثقيلة. وثائق Epic توصي بذاكرة 32GB لتطوير Linux، بينما GitHub-hosted runner القياسي قد يكون أقل من ذلك. يجب فحص موارد runner قبل تشغيل build كامل، ولا نعلن أن الصورة أو APK جاهزان قبل نجاح الخطوات الفعلية.
- **المراجع الرسمية:** Epic UE 5.9 Installed Build Reference Guide؛ Epic UE 5.9 Container Overview؛ المصدر الرسمي `UnrealEngine/UnrealEngine` فرع `5.9` وملفات Dockerfiles المذكورة.


### KB-019 — استنفاد مساحة القرص أثناء تنزيل اعتماديات UE 5.9
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52331774665` / `161852464124`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52331774665
- **الفرع/Commit:** `preview/android-visual-only` / `cb0416340c6dcfc98b08edea6b54faca6b56cb80`.
- **العَرَض:** فشل Docker Buildx أثناء خطوة Unreal `Setup.sh` برسالة `No space left on device`. آخر ملف تعذر استخراجه كان `Engine/Source/ThirdParty/openexr/Deploy/openexr-3.4.3/VS2015/x64/lib/OpenEXRUtil-3_4.lib.incoming`. امتلأ أيضاً ملف سجل GitHub على المضيف.
- **الدليل:** فحص الموارد الأولي نجح مع 4 CPUs وذاكرة تقارب 15 GiB ومساحة متاحة نحو 117 GiB. GitDependencies وصل إلى نحو 29.8 GiB من 31.78 GiB (قرابة 93%) قبل امتلاء القرص بالكامل. لا يوجد دليل على أن RAM كانت سبب الفشل.
- **السبب الجذري المؤكد:** مساحة التخزين المؤقتة المتاحة للـrunner/BuildKit لم تكفِ لتنزيل واستخراج اعتماديات Unreal الكاملة قبل الانتقال إلى BuildGraph. لم يصل التنفيذ إلى بناء Installed Build أو نشر الصورة؛ لم يُسجّل image digest.
- **الإصلاح المطبق في Commit `7638434a8aa9ab76b59bfea3052b17269fd1ea69`:** نسخ Dockerfile الرسمي إلى ملف مخصص داخل مجلد build context المؤقت وتعديل أمر `Setup.sh` لاستبعاد مجموعات اعتماديات Windows وMac وiOS وtvOS غير اللازمة لصورة Android التي تعمل على Linux. أبقينا اعتماديات Linux وAndroid. كما أضيفت خيارات BuildGraph لتعطيل أهداف سطح المكتب غير المطلوبة، ورفع حد فحص المساحة الأولي من 70 إلى 100 GiB.
- **تصحيح مسار Sparse Checkout:** Commit `10e5043d63857554b989ba1176ad8ba974755cd7` استبدل مسارات ملفات مفردة بمجلد `Engine/Source/Programs/GitDependencies` لتوافق نمط sparse-checkout cone؛ ملفات الجذر مثل `Setup.sh` متاحة تلقائياً.
- **قيد مهم:** الصورة الناتجة مقصودة لاختبار Android على Linux، ولا تُعد صورة بناء كاملة لأهداف Windows/macOS. دعم نسخة PC الكاملة يحتاج إعداد بناء مستقل يحافظ على اعتماديات المنصة المقصودة.
- **اختبار الإصلاح:** Pending — يجب أن ينجح sparse checkout، والتحقق من patch، وتنزيل الاعتماديات دون امتلاء القرص، ثم إكمال بناء الصورة ونشر digest. بعد ذلك فقط يُجرى Android UBT target probe.
- **الحالة:** Disk-space failure confirmed; dependency reduction committed; end-to-end validation pending.
- **الوقاية:** تسجيل المساحة قبل وبعد Setup، واعتماد فحص موارد لا يقل عن 100 GiB لهذا المسار، واستبعاد المنصات غير المستهدفة من صورة Android المخصصة دون إسقاط ملفات Linux أو Android.

### KB-020 — تصحيح صيغة استبعاد اعتماديات المنصات من Setup.sh
- **التاريخ:** 2026-12-28.
- **الحالة:** Fix committed; validation run pending.
- **الدليل من المصدر الرسمي UE 5.9:** Setup.sh يمرر GitDepsArgs إلى GitDependencies.sh، بينما Engine/Source/Programs/GitDependencies/Program.cs يقرأ خيارات الاستبعاد باستخدام البادئة الدقيقة "-exclude=" (شرطة واحدة).
- **السبب الجذري المؤكد:** تعديل Dockerfile السابق مرّر الخيارات بصيغة "--exclude=" (شرطتين)، ولذلك لم تتعرف عليها أداة GitDependencies. الدليل من التشغيل 52331774665 أن الملفات غير المستهدفة، ومنها مسار VS2015/x64، ظلت تُنزّل حتى نفدت مساحة القرص.
- **الإصلاح:** Commit fdd58b1c15f0635b118dffb5874ae9b13495a4ee على الفرع preview/android-visual-only غيّر الخيارات إلى "-exclude="، وأضاف فحوصاً تمنع وجود "--exclude=" في Dockerfile المخصص، وتتحقق من وجود كل أسماء المجلدات المستبعدة، مع تسجيل df -h / قبل وبعد خطوة Setup.
- **التشغيل الناتج:** Run 52337010495، بدأ تلقائياً بسبب تحديث workflow؛ حالته عند التوثيق pending. لا يوجد تأكيد بعد لنجاح استبعاد الاعتماديات أو إنشاء صورة المحرك.
- **معيار القبول:** يجب أن يظهر سجل GitDependencies قائمة المجلدات المستبعدة، وأن تنتهي خطوة Setup دون نفاد مساحة القرص، ثم يكتمل بناء الصورة ونشر digest. بعد ذلك فقط يُجرى Android UBT target probe.
- **الوقاية:** فحص صيغة الخيارات في مصدر الأداة نفسها قبل تمريرها، وفحص سجل Setup وقياس المساحة، وعدم اعتبار نجاح التعديل وحده دليلاً على حل المشكلة.

### KB-021 — منع استبعاد ملفات موارد AutomationTool مع اعتماديات المنصات
- **التاريخ:** 2026-12-28.
- **Run/Job:** 52337788183 / 161873351582.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52337788183
- **العَرَض:** اكتمل Setup بنجاح، ثم فشل بناء AutomationTool أثناء بدء BuildGraph بالخطأ MSB3554؛ لم يوجد الملف Engine/Source/Programs/AutomationTool/IOS/Resources/GreenCheck.png عند تجميع IOS.Automation.csproj.
- **الدليل:** GitDependencies أعلن أنه يستبعد المجلدات Win64 وWin32 وWinArm64 وVS2015/2017/2019/2022 وWindows وMac وMacOS وIOS وTVOS. نجح Setup بحجم تنزيل 22,582.4 MiB وبقي نحو 53 GiB متاحاً بعده. فشل UAT بعد بدء بناء 45 مشروعاً لأن استبعاد المجلد العام IOS طابق مسار مورد مطلوب في AutomationTool.
- **السبب الجذري المؤكد:** خيار GitDependencies -exclude=<folder> يطابق اسم المجلد كجزء من مسار الملف، وليس فقط اعتماديات الهدف النهائي. لذلك لا يجوز استخدام أسماء منصات عامة مثل Windows/Mac/IOS/TVOS في هذا الاستبعاد حين تكون موارد AutomationTool تحت تلك المسارات لازمة لتجميع UAT، حتى لو كانت المنصات غير مفعّلة كأهداف Installed Build.
- **الإصلاح المطبق:** Commit 946b0e3a72af5eba908bdbfbcc3178abcaafe4f9 أزال الأسماء العامة من قائمة الاستبعاد وأبقى مجلدات معماريات Windows ومجلدات Visual Studio المحددة فقط. أضاف فحصاً يمنع إعادة إدخال أسماء المنصات العامة إلى القائمة. خيارات BuildGraph WithMac/WithIOS/WithTVOS تبقى false لتقليل أهداف Installed Build، مع الاحتفاظ بملفات موارد أدوات البناء.
- **الحالة:** Fix committed; validation run pending. لم يثبت بعد اكتمال BuildGraph أو نشر صورة المحرك.
- **معيار القبول:** نجاح تجميع AutomationTool دون MSB3554، ثم استمرار BuildGraph مع بقاء مساحة القرص كافية، وإكمال نشر الصورة. وبعدها فقط Android UBT target probe.
- **الوقاية:** لا تستخدم أسماء المنصات العامة في GitDependencies -exclude؛ افصل بين تعطيل هدف المنصة في BuildGraph وبين الاحتفاظ بملفات المصدر والموارد التي يحتاجها AutomationTool أثناء التجميع.

### KB-022 — مراجعة شاملة لمسار صورة Unreal Android وربطها بتغليف APK
- **التاريخ:** 2026-12-28.
- **الحالة:** Audit completed for known workflow/source issues; latest image build validation in progress.
- **سبب المراجعة:** تكرار فشل بناء الصورة عند كل بوابة جديدة. هذه المراجعة تجمع الأسباب المؤكدة وتفحص نقاط الربط التالية قبل السماح باعتبار الصورة صالحة.
- **النتائج من سجل التشغيلات السابقة:**
  1. 52327077579: صورة Epic dev-slim-5.9.0 لا تحتوي Android كهدف Installed Build بسبب HostPlatformOnly=true دون override.
  2. 52331774665: امتلاء قرص runner أثناء GitDependencies؛ لا يكفي فحص المساحة الأولي وحده عندما يكون cache والتنزيل والاستخراج متزامنين.
  3. 52337788183: استخدام --exclude= لم يفعّل الاستبعاد؛ أداة UE 5.9 تقرأ -exclude= فقط.
  4. 52337788183: الاستبعاد العام للمجلدات IOS/Mac/Windows حذف موارد AutomationTool المصدرية، ومنها IOS/Resources/GreenCheck.png، رغم نجاح Setup.
- **التحقق من مصدر UE 5.9 الرسمي:**
  1. InstalledEngineBuild.xml يحتوي الخيارات المستعملة: WithAndroid وWithWin64 وWithMac وWithIOS وWithTVOS وWithLinuxArm64 وWithDDC وWithClient وWithServer وExtraCompileArgs. خيار WithAndroid افتراضياً يتبع DefaultWithPlatform، وHostPlatformOnly يخفض القيمة الافتراضية؛ لذلك يلزم override صريح WithAndroid=true.
  2. AndroidPlatformSDK.cs يوضح أن بناء AndroidTargetPlatform ضمن Installed Build لا يحتاج SDK/NDK داخل بيئة البناء، لكنه يحتاج FORCE_ANDROID_SDK_ENABLED حتى يعتبر UBT المنصة متاحة عندما لا يكون Android toolchain مثبتاً داخل حاوية البناء. هذه النقطة كانت غائبة عن المحاولات السابقة.
  3. ملف Engine/Config/Android/Android_SDK.json الرسمي لفرع 5.9 يحدد NDK r27c / 27.2.12479018، Android platform 36، Build Tools 36.0.0، وCMake 3.22.1.
  4. AndroidPlatformSDK.cs يتحقق وقت التشغيل من NDKROOT وJAVA_HOME ووجود LLVM وJava 17 أو أحدث. حاوية APK تركّب SDK/NDK وJDK 21 وتصدر المتغيرات المطلوبة.
  5. AndroidArchitectures معرفة كـProperty افتراضية arm64+x64 وليست Option معلنة للـCLI؛ لذلك أزيل تمرير -set:AndroidArchitectures=arm64 غير المضمون. يبقى الافتراضي الرسمي، بينما إعداد مشروع المعاينة يطلب ARM64 للتغليف النهائي.
- **الإصلاحات الحالية:**
  1. GitDependencies يستخدم -no-cache لتجنب الاحتفاظ بحزم مضغوطة إضافية، ويفعّل فقط استبعادات محددة لمجلدات Win64/Win32/WinArm64 وVS2015/2017/2019/2022. لا تُستبعد أسماء المنصات العامة كي تبقى موارد AutomationTool.
  2. Dockerfile المخصص يفعّل ENV FORCE_ANDROID_SDK_ENABLED=1 داخل مرحلة builder فقط، ولا يسرّب المتغير إلى الصورة النهائية؛ عند التغليف تكون بيئة SDK الحقيقية مركبة.
  3. تم استبدال -AllCores في بناء UnrealVersionSelector بـ-MaxParallelActions=1 لئلا يتجاوز قيد التوازي على runner ذي 4 CPUs وذاكرة تقارب 15 GiB.
  4. workflow APK أصبح يشير إلى الصورة الخاصة ghcr.io/<owner>/frontline-ue59-android:5.9.0 بدلاً من صورة Epic host-only القديمة.
  5. مشروع المعاينة يحدد TargetSDKVersion=35 بينما SDK السابق كان يثبت API 36 فقط؛ أضيف تثبيت Android API 35 أيضاً مع API 36 والتحقق من وجود android.jar لكليهما.
  6. workflow APK يحتوي بالفعل على بوابة مبكرة Android UBT target probe قبل استيراد الأصول، ثم تحقق من targets/modules/config/plugins، وبعد الاستيراد يتحقق من 19 mesh و19 texture، وبعد التغليف يفحص وجود APK واسم الحزمة وZIP integrity وSHA-256.
- **الـcommits المعنية:**
  - fdd58b1c15f0635b118dffb5874ae9b13495a4ee — تصحيح -exclude.
  - 946b0e3a72af5eba908bdbfbcc3178abcaafe4f9 — إبقاء موارد AutomationTool.
  - d1e9a0fb1499452a691c265802d19b1f967f20e4 و85c46e8299d9af4e1741db5448aa82526e697217 وcd050d884dc9f7f5cade76c135f12a5e4d0fb52e — تفعيل دعم Android عبر FORCE_ANDROID_SDK_ENABLED، خفض توازي UnrealVersionSelector، وإزالة AndroidArchitectures override غير المعلن.
  - 7d3df9f436839bf6b843d4146fe5ef0e9e68dadb — ربط APK بالصورة الخاصة وإضافة Android API 35.
- **التشغيل الحالي:** Run 52343834560، commit cd050d884dc9f7f5cade76c135f12a5e4d0fb52e، حالته In Progress. بدأ فحص موارد runner؛ لا يوجد حتى الآن إثبات نجاح تنزيل الاعتماديات أو BuildGraph أو نشر image digest.
- **بوابات القبول المتبقية:** (1) Setup ينتهي دون استنفاد القرص، (2) سجل GitDependencies يعرض الاستبعادات الصحيحة، (3) Dockerfile المعدل يحتوي ENV مستقل FORCE_ANDROID_SDK_ENABLED=1، (4) AutomationTool/UAT ينجح، (5) BuildGraph يصنع Installed Build وينشر digest، (6) Android UBT target probe ينجح على الصورة المنشورة، (7) workflow APK يسحب الصورة الخاصة ويتحقق من SDK/NDK/JDK، (8) Cook/Stage/Package ينتج APK صالحاً. لا يُعلن أي مستوى ناجح قبل اجتياز بوابته.
- **مخاطر غير محسومة:** runner الحالي القياسي يملك عادة 4 CPUs وذاكرة تقارب 15 GiB، وهي أقل من توصية Epic البالغة 32 GiB لتطوير Linux. خفض التوازي يقلل الضغط لكنه لا يضمن النجاح. مساحة القرص بعد Setup الكامل مع الاستبعادات الحالية يجب قياسها من السجل؛ لا يُفترض مسبقاً أنها تكفي لملفات BuildGraph الوسيطة. كما يجب اختبار صلاحية EPIC_GHCR_TOKEN في سحب الحزمة الخاصة بعد نشرها. قبول Android SDK/NDK licenses يبقى بوابة تأكيد يدوية قبل dispatch لتغليف APK.



### KB-022 — فصل دعم Android Target Platform عن ترجمة Android Runtime داخل صورة المحرك
- **التاريخ:** 2026-12-28.
- **الحالة:** Code-level correction committed; preflight and full image validation pending.
- **الدليل من مصدر Epic UE 5.9:** `AndroidPlatformSDK.cs` يسمح بتمكين Android Target Platform في Installed Build عبر `FORCE_ANDROID_SDK_ENABLED` لأن SDK لا يلزم لتجميع TargetPlatform نفسه. لكن `AndroidToolChain.cs` يحتاج `NDKROOT` عند ترجمة كود Android، و`InstalledEngineBuild.xml` يربط `WithAndroid=true` أيضاً بمتطلبات `UnrealGame Android` في Linux Installed Build.
- **المشكلة:** كانت خطة الصورة تفعّل `WithAndroid=true` و`FORCE_ANDROID_SDK_ENABLED=1` من دون تثبيت JDK/NDK داخل Docker builder؛ لذلك كان من الممكن أن يتجاوز UBT فحص توفر المنصة ثم يفشل لاحقاً عند محاولة ترجمة Android Runtime لغياب NDK.
- **التصحيح البرمجي في commit `e1fd9d7e2b28fc1635b92ca5fdbe7b223f5c8697`:** إضافة patch محكوم على نسخة UE 5.9 من `InstalledEngineBuild.xml`: تضييق `AndroidArchitectures` إلى `arm64)، وإزالة طلب precompile لملفات `UnrealGame Android` وعلامات runtime التابعة لها من Linux Installed Build، مع إبقاء `Platforms=Android` و`CopyAndroidFilter` و`CopyAndroidExceptions` كي تشمل الصورة ملفات دعم المنصة. تتم ترجمة مشروع FRONTLINE Android لاحقاً في APK workflow حيث SDK/NDK/JDK موجودة فعلياً.
- **التحقق المضاف:** نسخة اختبار مؤقتة من XML تُعدّل قبل Docker build، ثم تُفحص سلامة XML، وتُثبت بقاء `WithAndroid` و`CopyAndroidFilter` وعدم بقاء مراجع runtime المؤجلة. يشترط أيضاً نجاح Android UBT target probe داخل حاوية الصورة قبل استيراد الأصول أو تغليف APK.
- **الوقاية:** فصل ثلاث طبقات في السجل والاختبار: وجود ملفات المنصة، تفعيل Android Target Platform في Installed Build، وترجمة مشروع Android الفعلية باستخدام NDK. نجاح واحدة لا يثبت نجاح الطبقتين الأخريين.
- **ملاحظة:** هذا تعديل مقصود على BuildGraph الرسمي، ولم يُعلن نجاحه حتى يكتمل preflight وبناء الصورة ويمر Android UBT probe.

### KB-023 — خطأ مسافة بادئة في preflight Python الخاص بصورة Android
- **التاريخ:** 2026-12-28.
- **Run/Job:** `52344668708` / `161896725765`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52344668708
- **العَرَض:** فشل خطوة التحقق من إعداد Docker قبل إعداد Buildx أو تنزيل اعتماديات المحرك برسالة `IndentationError: unexpected indent` عند السطر `selector_command`.
- **السبب الجذري المؤكد:** سطر واحد في Python heredoc داخل Workflow احتفظ بمسافة بادئة إضافية، فأوقف تفسير السكربت قبل أي Docker build. لا علاقة لهذا الفشل بكود C++ أو Android SDK/NDK.
- **الإصلاح:** تصحيح موضع السطر في إعداد Workflow ضمن commit `e1fd9d7e2b28fc1635b92ca5fdbe7b223f5c8697`، وتثبيت `cancel-in-progress=true` حتى لا تستمر عمليات صورة قديمة بالتوازي مع آخر إعداد تم تدقيقه، في commit `9f1d9aa2b9b9fa76be1d8cdfcfaa3369006333d4`.
- **الحالة:** إصلاح committed؛ فحص ما قبل البناء للتكوين الجديد لا يزال قيد التحقق. لم يبدأ بناء صورة ناجح بعد، ولم يُنتج APK.
- **الوقاية:** إبقاء خطوات فحص الموارد وPython/XML patch في مرحلة منفصلة قبل Buildx، والتحقق من المخرجات قبل تنزيل اعتماديات Unreal أو بدء BuildGraph. لا تُعلن هذه المشكلة Resolved حتى يظهر نجاح step 4 ثم استمرار الصورة إلى نشر digest.


### KB-024 — إلغاء بناء صورة Android-enabled بعد طول التنفيذ ومراجعة بدائل المحرك الجاهز
- **التاريخ:** 2026-12-29.
- **Run/Job:** `52374034011` / `161997384025` (Run #23).
- **الفرع/Commit:** `preview/android-visual-only` / `e59c2843192de5fa422d94e231c692bf918115a6`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52374034011
- **العَرَض:** استمر Docker Buildx في خطوة `Build and publish the private Android-enabled Unreal 5.9 image` لأكثر من أربع ساعات. أظهر المستخدم صورة GitHub Actions عند نحو 4 ساعات و21 دقيقة، بينما ظلت خطوة تسجيل الـDigest معلقة.
- **النتيجة المؤكدة:** أُلغي التشغيل يدوياً. عند التحقق، أصبحت الخطوة 7 `completed/cancelled`، وانتهت جميع خطوات Post/cleanup بنجاح. الخطوة 8 `skipped`. لم تُنشر Artifacts ولم يُسجل Image Digest. تعذر تنزيل سجلات الخطوة الجارية من واجهة GitHub API بسبب `BlobNotFound`، لذلك لا يجوز الجزم هل توقفت عند تنزيل Clang أو استخراجها أو BuildGraph في هذا التشغيل.
- **ما لم يثبت:** لم تُختبر صورة Unreal Android-enabled الناتجة؛ لم تُنشر صورة؛ لم ينجح Android UBT target probe؛ ولم ينتج APK.
- **مراجعة البدائل الرسمية:**
  1. Epic توضح أن صور الحاويات الرسمية `dev` و`dev-slim` تحتويان Installed Build جاهزاً ويمكن تنزيلهما دون بنائهما من المصدر. لكن Dockerfile الرسمي لفرع 5.9 ينفذ Installed Build مع `-set:HostPlatformOnly=true`، ولذلك لا يجوز افتراض أن الصورة الجاهزة تشمل Android.
  2. مرجع Epic لـInstalled Build يعرّف `WithAndroid=true` كخيار تضمين Android. لذلك لا يمكن اعتبار صورة Host-only بديلاً مؤكداً لتغليف Android.
  3. جدول ميزات Unreal Containers المجتمعي يذكر أن الصور الرسمية الجاهزة وue4-docker لا توفران Android cross-compilation كميزة جاهزة؛ مصدر Custom Dockerfiles يختلف حسب الإعداد. لا يُعتمد أي image خارجي إلا بعد فحص مصدره وتراخيصه واجتياز Android UBT probe.
  4. وثيقة Linux Development Quickstart تسمح بتنزيل Installed Build مسبق الترجمة بصيغة ZIP، لكنها لا تثبت في هذه الوثيقة أن حزمة Linux المحددة تتضمن Android Target Platform. يبقى هذا المسار **غير محسوم** حتى فحص الحزمة نفسها واختبار UBT.
- **السبب الجذري للتوقف في Run #23:** غير محسوم بسبب عدم توفر سجلات الخطوة. طول مدة التنفيذ وحده لا يثبت سبباً تقنياً محدداً.
- **قرار العملية:** عدم إعادة تشغيل workflow الحالي بصيغته نفسها. إبقاء كل صور التطوير الخاصة ضمن GHCR الخاص، وعدم نشر Engine Tools علناً. إجراء مراجعة تصميم قبل أي build مكلف.
- **التصميم المطلوب للمحاولة التالية:**
  1. فصل تنزيل GitDependencies عن تنزيل/استخراج Linux Clang toolchain وعن BuildGraph في وحدات مستقلة يمكن التحقق من مخرجاتها.
  2. إعداد وسيلة استمرارية للمرحلة المكتملة (مرحلة وسيطة خاصة في GHCR أو تخزين دائم موثوق)، واختبار استرجاعها قبل إطلاق BuildGraph الكامل؛ لا يُفترض أن cache mount المحلي يبقى بين GitHub-hosted runners.
  3. فحص ما إذا كانت حزمة Linux Installed Build الرسمية تتضمن ملفات Android المطلوبة قبل اختيارها كمسار بديل.
  4. جعل أي تشغيل جديد يبدأ باختبار Android UBT صغير، ثم اختبار بناء مشروع C++، ثم Cook/Stage/Package؛ لا تُستورد الأصول قبل اجتياز بوابة دعم Android.
  5. عدم تعديل workflow المكلف أثناء تشغيله، وضبط concurrency بحيث لا تلغي تحديثات عادية عملية بناء مقصودة.
- **معيار الإغلاق:** لا تُعلن مرحلة المحرك مكتملة قبل نشر صورة خاصة وتسجيل Digest واجتياز Android UBT probe. ولا يُعلن APK مكتمل قبل رفع ملف APK صالح والتحقق من package name وSHA-256.


### KB-025 — إنشاء مسار مرحلي قابل للاستئناف لبناء UE 5.9 مع Android
- **التاريخ:** 2026-12-29.
- **السياق:** بعد إلغاء Run #23 `52374034011` الذي استمر أكثر من أربع ساعات دون Digest أو APK، تقرر عدم إعادة تشغيل المسار الأحادي القديم.
- **ملفات التنفيذ:**
  - `.github/workflows/frontline-ue59-android-staged-build.yml`
  - `Unreal/BuildScripts/prepare_frontline_ue59_android.py`
- **الفرع:** التنفيذ محفوظ على `preview/android-visual-only`، وتمت مزامنته إلى `main` حتى يظهر كتشغيل يدوي في GitHub Actions. Workflow ID: `472330434`; الحالة في GitHub API: `active`.
- **طريقة التشغيل:** `workflow_dispatch` فقط، بلا push trigger. يوجد إدخال تأكيد صريح بأن المستخدم أو ولي أمره راجع وقبل Epic Unreal Engine EULA. لم يتم إطلاق Workflow بعد؛ لا توجد صورة جديدة أو APK ناتج عن هذا المسار.
- **المعمارية الحالية — Jobs مستقلة ومتسلسلة عبر GHCR:**
  1. `license-confirmation`: يوقف التشغيل ما لم يؤكد المستخدم/ولي الأمر مراجعة وقبول الترخيص.
  2. `prerequisites` (90 دقيقة): فحص موارد runner، و`py_compile` للـhelper، sparse checkout لمصدر Epic UE 5.9، ثم توليد وتجربة كل Dockerfiles الأربعة/الأنماط قبل تنزيل الاعتماديات الكبيرة؛ بعدها بناء ونشر طبقة نظام الحاوية الأساسية.
  3. `toolchain` (150 دقيقة): تنزيل مصدر UE 5.9 وإعداد Clang 20.1.8، مع تقليل الضوضاء النصية وإظهار checkpoint كل 5000 كتلة، والتحقق من مجلد الإصدار الدقيق، ثم نشر صورة وسيطة.
  4. `dependencies` (210 دقيقة): تشغيل `Setup.sh -no-cache` مع استثناءات محدودة لمجلدات معماريات/أدوات Windows فقط، قياس مساحة القرص قبل/بعد، تحديث Build.version باستخدام سكربت Epic الرسمي، وتعديل `InstalledEngineBuild.xml` للاحتفاظ بملفات Android Target Platform وتأجيل Android Runtime precompile إلى APK job؛ ثم نشر صورة المصدر.
  5. `build-tools` (180 دقيقة): تنفيذ خطوة Epic الرسمية السابقة لـBuildGraph — إزالة .git، إعداد NuGetAudit، وبناء UnrealBuildTool — وحفظ نتيجتها في صورة وسيطة مستقلة.
  6. `build-engine` (360 دقيقة): استكمال BuildGraph من صورة UBT المحفوظة، مع `WithAndroid=true` و`FORCE_ANDROID_SDK_ENABLED=1`، تعطيل الأهداف غير المطلوبة وتقليل التوازي، ثم نشر الصورة النهائية وتسجيل Digest صالح.
- **الحفظ وإعادة الاستخدام:** صور كل مرحلة تُنشر كحزم خاصة في GHCR مع tag يرتبط بـ`github.run_id`: `prerequisites`, `toolchain`, `source`, `buildtools`, و`run`. عند إعادة تشغيل job فاشلة ضمن نفس Workflow run، تتحقق الخطوات من وجود الصورة الوسيطة وتعيد استخدامها بدلاً من بنائها مجدداً. لا يُتوقع إعادة استخدام هذه الوسوم في Run جديد بمعرّف جديد.
- **الموارد والتقدم:** لكل Job حد زمني مستقل؛ الفحص الأدنى 12 GiB RAM و80 GiB قرص لمرحلة Clang و100 GiB لبقية المراحل الثقيلة. مرحلة BuildGraph تحفظ السجل في ملف محلي وتطبع آخر 45 سطراً مع `df -h` و`free -h` كل خمس دقائق.
- **مراجعات/إصلاحات خلال إعداد المسار:**
  - تم إصلاح فحص preflight ليقرأ أمر tar من ملف `patch-toolchain.py` المُولّد، وليس من Dockerfile الذي يستدعيه فقط.
  - فصل بناء UnrealBuildTool عن BuildGraph في صورة مستقلة حتى لا يعاد تجميع UBT عندما يفشل BuildGraph لاحقاً.
  - وُحّدت نسخة Workflow بين `main` و`preview/android-visual-only`; SHA ملف Workflow نفسه في الفرعين `d5e1dbc622bcea2d6fc4e3cc3302ea0bd19a76c2`.
  - ملف المسار القديم `.github/workflows/frontline-ue59-android-enabled-image.yml` على فرع المعاينة أصبح retired stub لا ينفذ بناء المحرك.
- **حالة التحقق:** GitHub تعرّف على Workflow الجديد كـactive على `main`، وملفاه في `main` و`preview/android-visual-only` متطابقان (Blob SHA `d5e1dbc622bcea2d6fc4e3cc3302ea0bd19a76c2`). أُضيف Preflight مستقل خفيف `.github/workflows/frontline-ue59-staged-preflight.yml` (Workflow ID `472335533`) وهو active على `main` أيضاً. نجح Run `52424548308` / Job `162168651643` بحالة `success`: اجتاز `py_compile`، تنزيل metadata الرسمي، توليد Dockerfiles للـtoolchain/dependencies/build-tools/engine، XML smoke test، واختبارات الاستثناءات وعلامات Android. لم يُبنَ Unreal Engine ولم تُنشر صور مرحلية ولم يُنتج APK؛ اختبار النشر الفعلي ما زال pending.
- **بوابات القبول المتبقية:** (1) تشغيل يدوي بعد تأكيد ترخيص Epic من المستخدم/ولي أمره، (2) نجاح preflight، (3) نشر صورة كل مرحلة مع إمكانية استرجاعها، (4) نجاح Android UBT target probe على الصورة النهائية، (5) تشغيل APK workflow بعد تأكيد تراخيص Android SDK/NDK، (6) التحقق من APK وتثبيته وتشغيله على الهاتف.
- **تحذير:** تقسيم المراحل يقلل تكرار المراحل المكتملة لكنه لا يحفظ تقدماً جزئياً داخل مرحلة لم تُنشر صورتها بعد. فشل تنزيل اعتماديات GitDependencies قبل اكتمال صورة `source` قد يضطر إلى تكرار تلك المرحلة.


### KB-026 — Run #1: نجاح ثلاث صور مرحلية وإصلاح مسار BuildTools
- **التاريخ:** 2026-12-29.
- **Run:** \`52424777566\`; الفرع \`preview/android-visual-only\`; SHA التشغيل \`c9468bbba7edec5e0e10ebdec7bed005643581c8\`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52424777566
- **النتائج المرحلية المؤكدة:**
  1. \`prerequisites\` نجحت ونشرت الصورة \`5.9.0-prerequisites-52424777566\` بالـDigest \`sha256:a2d8ae68fe59cf0e5804a739d540f9519774085b30e4b8094c6e8f04188371c0\`.
  2. \`toolchain\` نجحت. سجل الاستخراج أظهر checkpoints حتى \`345000\` ثم \`FRONTLINE_CLANG_TOOLCHAIN_STAGE=PASS\`. نشرت \`5.9.0-toolchain-52424777566\` بالـDigest \`sha256:dd6cd19bcc69408addd755e42ab498451c43e709c7dcc98356983c12dea93ba0\`.
  3. \`dependencies\` نجحت؛ GitDependencies اكتملت 126,768/126,768 ملفاً، بإجمالي 28,034.4 MiB. نجح تحديث Build.version (\`FRONTLINE_ENGINE_BUILD_VERSION=PATCHED\`) وتعديل InstalledEngineBuild.xml (\`FRONTLINE_ANDROID_INSTALLED_BUILD_PATCH=PASS\`). نشرت \`5.9.0-source-52424777566\` بالـDigest \`sha256:7915751d9adc8aed48fe25a416ceb0579c838d2a0841e93911154e4e3674e6d3\`.
- **فشل المرحلة التالية:** Job \`162198282860\`, \`Compile UnrealBuildTool and prepare Installed Build stage\`, فشل في خطوة توليد Dockerfile قبل Buildx. الرسالة الدقيقة: \`Build context does not exist: /home/runner/work/unreal-engine-/unreal-engine-/\\/home/runner/work/_temp/UnrealEngine-5.9-container-context/Engine/Extras/Containers/Dockerfiles/linux/dev-slim\`.
- **السبب الجذري المؤكد:** ستة GitHub Actions expressions داخل workflow كُتبت ببادئة backslash (\`\\\${{\`) لمنع التوسيع أثناء إنشاء النص. بقيت الشرطة المائلة حرفية في YAML، فمرّر GitHub path يبدأ بـ\`\\/\` بدلاً من المسار الحقيقي. لم يبدأ Docker build أو ترجمة UnrealBuildTool في هذه الخطوة.
- **الإصلاح الأول:** Commit \`1ab322a0acd4c79c714ef8afa87fddf63399b3b3\` أزال الشرطة المائلة الزائدة من جميع GitHub expressions. تمت مزامنة الملف إلى \`main\` في commit \`7c71778e79724a2a624198bf46c88e653fb28e4b\`. Preflight Run \`52434374008\` نجح بعد ذلك.
- **الإصلاح الثاني لتفادي تكرار تنزيل المراحل المكتملة:** Commit \`9b5d81bded280da132e60c40f163a83a798bf563\` أضاف إدخال \`reuse_staged_images_from_run_id\` افتراضياً \`52424777566\`، وربط صور prerequisites/toolchain/source بهذا التشغيل السابق كي يعاد استخدامها في التشغيل التالي. أضاف أيضاً خطوة \`Verify the Unreal Docker context path\` تختبر وجود المجلد وDockerfile قبل توليد إعداد BuildTools. تمت مزامنة workflow إلى \`main\` في commit \`38f5ac8d520f424fd87cfb49025372a11fd61f85\`.
- **التحقق:** Preflight Run `52434480227` اكتمل بحالة `success`، واجتاز Python compile-check وتنزيل metadata الرسمي وتوليد Dockerfiles للمراحل الأربع وXML smoke test. فحص ما قبل البناء أكد سلامة helper وملفات التوليد بعد تعديل expressions وإضافة إعداد إعادة استخدام الصور.
- **الحالة الحالية:** ثلاث صور مرحلية نُشرت بالفعل وهي محفوظة في GHCR. صورة BuildTools لم تُنشر. BuildGraph/Installed Build النهائي لم يبدأ، ولا يوجد APK. للتشغيل التالي يجب استخدام Workflow اليدوي نفسه بعد اجتياز Preflight، وترك إدخال إعادة استخدام الصور على القيمة الافتراضية \`52424777566\`. يلزم تأكيد ترخيص Epic يدوياً من المستخدم/ولي الأمر لكل تشغيل جديد.


### KB-027 — فشل Installed Build النهائي وإضافة تشخيص محفوظ
- **التاريخ:** 2026-12-29.
- **Run المتأثر:** `52453301983`، على الفرع `preview/android-visual-only`.
- **الرابط:** https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52453301983
- **النتيجة المؤكدة:** نجحت مراحل تأكيد الترخيص والمتطلبات وClang والاعتماديات وUBT-prepared image (مع إعادة استخدام الصور المنشورة سابقاً). فشلت مهمة `Build and publish Android-enabled Unreal Installed Build` بعد نحو 58 دقيقة من وقت تشغيل المهمة؛ خطوة بناء/نشر الصورة النهائية لم تصل إلى تسجيل Digest.
- **قيد التشخيص:** واجهة GitHub Actions سجلت خطوة البناء على أنها `in_progress` رغم أن Job والـRun انتهيا بحالة `failure`. محاولة تنزيل سجل Job عبر GitHub API رجعت `BlobNotFound`. لا يوجد Artifact لهذا التشغيل. لذلك لا يُسجل سبب جذري مؤكد لهذا الفشل؛ نفاد القرص احتمال غير مثبت في هذا التشغيل.
- **التغييرات التي سبقت التشغيل:**
  - أُبقي Linux Editor على Development فقط، وحُذفت مخرجات DebugGame وLiveLinkHub وUnrealCanvasApp وFeature Packs الاختيارية من Installed Build المخصص.
  - بقي Android Target Platform وملفات دعم Android وARM64 محفوظة، وتأجل Android Runtime precompile إلى APK job.
  - تم جعل تعديل InstalledEngineBuild.xml idempotent، وتطبيقه على صورة UBT-prepared المعاد استخدامها قبل BuildGraph.
  - نجح Preflight `52453038294` باختبار XML مرتين وتوليد Dockerfiles. هذه نتيجة إعداد وليست دليلاً على اكتمال المحرك.
- **تحسين التشخيص بعد Run 52453301983:**
  - Workflow النهائي يحفظ `diagnostics.txt` داخل `$RUNNER_TEMP/frontline-ue59-diagnostics`.
  - يلتقط قبل البناء وأثناءه وبعده: `df -hT`, `df -i`, `free -h`, `docker system df`, `docker buildx du`, حالة حاوية BuildKit، وملفات نظام الملفات داخل `/var/lib/buildkit`.
  - عند نهاية المهمة يسجل Exit Code، ويستخرج رسائل أخطاء منتقاة ومنقحة من BuildKit log.
  - ينشر ملخصاً عبر `GITHUB_STEP_SUMMARY` ويرفع Artifact تشخيصياً لمدة 7 أيام بواسطة `actions/upload-artifact@v4`. لا يرفع سجل BuildKit الخام إلى Artifact عام؛ المستودع عام، وقد يتضمن السجل مسارات أو تفاصيل من مصدر Unreal المحمي.
  - أضيف إلى Preflight اختبار تحليل YAML، واستخراج Run script، وتنفيذ `bash -n` قبل البناء.
- **التحقق:** Preflight Run `52510600538` نجح. اجتازت خطوات Python/XML/Dockerfile، وتحليل YAML، وفحص Bash syntax. Workflow على `main` و`preview/android-visual-only` متطابق بعد التحديث (Blob SHA `8188ce68540c40572c6222304cb0fd1e464ed0a2`).
- **حالة البناء:** لا يوجد حتى الآن Installed Build نهائي موثّق، ولا Android UBT probe، ولا APK.
- **الخطوة التالية:** تشغيل يدوي جديد بعد تأكيد Epic EULA من المستخدم/ولي الأمر. عند أي فشل، يُقرأ ملخص `Publish sanitized engine build diagnostics` أو Artifact `frontline-ue59-diagnostics-<run_id>` لتحديد هل السبب مساحة bytes أو Inodes أو BuildKit أو ذاكرة أو BuildGraph. لا تُعاد المحاولة بنفس الإعدادات قبل تحليل التقرير.

### KB-028 — مراجعة ما قبل الموافقة على Installed Build النهائي
- **التاريخ:** 2026-12-29.
- **القرار:** لم يبدأ أي تشغيل Engine ثقيل خلال هذه المراجعة، ولم تُرسل موافقة Epic EULA أو قبول تراخيص Android بالنيابة عن المستخدم. ما زال إصدار APK غير متحقق.
- **الحالة الحية:** آخر Engine run معروف هو 52453301983، وانتهى بفشل Job 162268302837 بعد نحو 58 دقيقة. لا يوجد حالياً تشغيل Engine جديد؛ التشغيلات الأحدث تخص Preflight فقط.
- **أسباب الفشل — التفريق بين المؤكد والمجهول:**
  - في تشغيل سابق للمرحلة النهائية (52438342332، Job 162228163776) ظهر "No space left on device" و"ERROR writing file". هذا يثبت أن نقص مساحة القرص تسبب في فشل مرحلة نهائية واحدة على الأقل.
  - في آخر تشغيل (52453301983) تعذر تنزيل السجل (BlobNotFound) وبقيت خطوة Docker build ظاهرة in_progress رغم فشل Job. لذلك لا يُنسب هذا الفشل الأخير للقرص أو للذاكرة أو لـBuildGraph أو لـGHCR من دون دليل.
  - انتهت المراحل السابقة في آخر التشغيلات بنجاح أو أُعيد استخدام صور GHCR؛ لا حاجة لإعادة بناء صور prerequisites/toolchain/source/buildtools لمجرد أن المرحلة النهائية فشلت. قد يحتاج Runner جديد إلى سحب الصور المنشورة من GHCR، لكنه لا يعيد تنزيل GitDependencies من Epic ما دامت صورة المصدر موجودة.
- **مراجعة Runner الفعلية:** Preflight 52516450644 قاس نفس تنظيف الأدوات المستخدم في build workflow، من دون تشغيل Unreal:
  - ubuntu-latest: 4 أنوية، نحو 15GiB RAM، جذر القرص 145GB.
  - قبل التنظيف: 86GB متاحة في عينة سابقة؛ بعد إزالة الأدوات غير المطلوبة وتنظيف Docker: 117GB متاحة.
  - شرط 100GiB في Engine job يمر على Runner الذي تم قياسه، لكن الهامش بعد التنظيف نحو 17GB فقط. هذا لا يثبت أن المساحة تكفي ذروة BuildGraph؛ ولدينا فشل سابق مؤكد بسبب امتلاء القرص.
- **إصلاح Preflight:** Commit a30ef8af2e85fdb55529bed2080d4c12b0b17714 أدخل مقطع Python/Bash متداخلاً بطريقة غير صحيحة داخل Workflow، فأفسد فحص Preflight فقط ولم يكن فشل Engine build. أُعيد بناء الملف انطلاقاً من آخر نسخة سليمة، ثم صُححت قراءة Regex وXML namespace. النسخة النهائية الحالية لملف Preflight لها Blob SHA 262c899c3a85e562028d908a850eb2e73717ac7f ومزامنة بين main وpreview/android-visual-only.
- **نتيجة Preflight المؤكدة:** Run 52516450644 نجح. اجتاز py_compile، توليد Dockerfiles للمراحل الأربع، التحقق من كل أسماء BuildGraph options مقابل XML الرسمي مع دعم Namespace، فحص قيم الخيارات المطلوبة، اختبار XML idempotent مرتين، تحليل YAML، واختبار bash -n لخطوة البناء. يثبت ذلك صحة إعداد الملفات، ولا يثبت أن BuildGraph الكامل سينجح.
- **خيارات BuildGraph المتحقق منها:** Android true، ARM64 support محفوظ، Windows/Mac/iOS/tvOS/Linux target outputs غير المطلوبة معطلة، Client/Server/DDC معطلة، وGameConfigurations=Development. تبقى Linux Editor نفسها Development-only، وتُحذف التطبيقات الاختيارية وFeature Packs غير اللازمة؛ ملفات Android support تُحفظ ويؤجل Runtime precompile إلى APK job.
- **تحسين التشخيص للمرحلة التالية:** تمت مزامنة ملف Engine workflow بين الفرعين (Blob SHA fefd54e1adbd8aeb3592fc146ae3b88ab9081052). أضيف إلى تقرير BuildKit: إحصاءات حاوية BuildKit، وفلاتر لتمييز أخطاء GHCR upload/push وTLS/network من أخطاء مساحة القرص/الذاكرة/BuildGraph. Preflight اللاحق لهذا التعديل هو Run 52517230420 / Job 162477378777، واكتمل بحالة success. أكد القياس نفسه: 4 أنوية، 15GiB RAM، و117GB متاحة بعد التنظيف؛ واجتاز YAML وbash -n وتوليد Dockerfiles وفحص BuildGraph XML/الخيارات. لم يبدأ Engine build.
- **مراجعة طريقة المحترفين — Epic BuildGraph:** التوثيق الرسمي يشرح -ListOnly لاستعراض العقد والخيارات، و-Resume للاستئناف المحلي، و-Export مع -SingleNode و-SharedStorageDir لتوزيع العقد على وكلاء بناء مختلفين. نظام Horde لدى Epic يضيف إدارة الوكلاء، نقل وحفظ المخرجات الوسيطة، autoscaling، وسجلات منظمة. هذه هي المعمارية الصحيحة لتجنب إعادة كل البناء بسبب فشل عقدة واحدة؛ لم نطبق Horde أو تقسيم العقد بعد.
- **مراجعة Docker:** أمر بناء الصورة النهائية لا يستخدم حالياً --cache-from أو --cache-to لمخبأ Registry خارجي، ويجمع BuildGraph وPush في أمر docker buildx build --push واحد. مخبأ BuildKit الخارجي يمكنه إعادة استخدام الطبقات المكتملة، لكنه ليس بديلاً عن checkpoints لعقد BuildGraph التي لم تكتمل أو عن مساحة تخزين مستمرة.
- **المخاطر المتبقية قبل أي Engine run جديد:**
  1. معرفة أين تقع ذروة استهلاك القرص والذاكرة أثناء BuildGraph، لا الاكتفاء بقياس ما قبل البناء.
  2. فصل مرحلة ترجمة/تجميع BuildGraph عن تصدير/رفع الصورة أو جعل السجلات تصنف المرحلتين بوضوح؛ التشخيص الجديد يحسن ذلك لكنه لم يُختبر على فشل فعلي بعد.
  3. تثبيت Unreal source commit نفسه لجميع الصور المعاد استخدامها وDocker context؛ استعمال اسم الفرع 5.9 وحده يترك احتمال اختلاف النسخة عند تحرك الفرع. هذا خطر قابل للمنع وليس سبباً مثبتاً للفشل الحالي.
  4. اعتماد تخزين مستمر/Runner أكبر أو تقسيم BuildGraph إلى عقد قابلة للاستئناف قبل تكرار بناء واحد طويل. لا نخفض شرط القرص 100GiB اعتماداً على التخمين.
  5. بعد نجاح Installed Build: اختبار Android UBT target فعلياً، ثم معالجة SDK/NDK تراخيصها بشكل منفصل، ثم بناء APK وتثبيته وتجربته على الهاتف.
- **المسار المعتمد الآن:** لا تشغيل Engine حتى اكتمال Preflight الأخير وتثبيت استراتيجية الحفظ/الاستئناف. بعد مراجعة ولي الأمر للـEpic EULA وقبوله بنفسه عند الاقتضاء، يبدأ تشغيل واحد مراقب فقط؛ وإذا فشل، يُحلل Artifact وملخص التشخيص قبل أي إعادة.
- **المراجع الرسمية:**
  - Epic BuildGraph: https://dev.epicgames.com/documentation/unreal-engine/buildgraph-for-unreal-engine?application_version=5.9
  - Epic BuildGraph usage: https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-use-buildgraph-for-unreal-engine
  - Epic Horde: https://dev.epicgames.com/documentation/unreal-engine/horde-build-automation-for-unreal-engine
  - Epic Installed Build options: https://dev.epicgames.com/documentation/unreal-engine/installed-build-reference-guide-for-unreal-engine?application_version=5.9
  - Docker external build cache: https://docs.docker.com/build/cache/optimize/


### KB-029 — السبب الجذري المثبت لفشل Installed Build وإضافة تدقيق BuildGraph
- **التاريخ:** 2026-12-29.
- **الدليل الأقوى لفشل المساحة:** في التشغيل 52438342332، Job 162228163776، سجل الخطوة النهائية احتوى على:
  - ERROR writing file .../Engine/Programs/UnrealBuildTool/Trace.uba ... (No space left on device).
  - أخطاء IO متتابعة عند كتابة سجلات UBA وAutomationTool، ثم فشل أمر RunUAT.sh BuildGraph برمز خروج 1.
  - لقطة الذاكرة في السجل أظهرت 15GiB إجمالي و14GiB متاحة؛ لا يوجد دليل على OOM في تلك اللحظة. السبب المثبت لهذا التشغيل هو امتلاء مساحة التخزين، لا نفاد الذاكرة.
- **حجم طبقة الصورة:** أثناء بناء صورة BuildTools في Job 162218581884، ظهر سحب طبقة المصدر الأساسية بحجم 30.14GB، واستغرق استخراجها أكثر من 9 دقائق. هذا الحجم يُستهلك قبل مخرجات Installed Build نفسها. فحص Runner الذي أعطى 117GB حرة كان قبل سحب هذه الطبقة، لذلك لا يكفي وحده لإثبات أن البناء النهائي سيتسع.
- **حدود الاستنتاج:** آخر Engine run 52453301983 فشل أيضاً، لكن سجله لم يكن متاحاً. لذلك لا ننسب فشله الأخير تلقائياً إلى القرص، حتى لو كان القرص سبباً مؤكداً في التشغيل السابق.
- **تحسين موجود قبل أحدث تشغيل:** أُبقي BuildGraph في الإعدادات الأحدث على Android true وClient/Server/DDC false، مع Linux Editor Development فقط وإزالة DebugGame وتطبيقات Linux الاختيارية وFeature Packs غير المطلوبة. اجتازت هذه التغييرات فحوصات إعداد XML وDockerfile، لكنها لم تُثبت بعد أن حجم المخرجات أصبح مناسباً لـRunner الحالي.
- **حل مؤقت قبل البناء:** أُضيف Workflow مستقل .github/workflows/frontline-ue59-buildgraph-audit.yml، مع EULA gate وpackages: read، يستخدم صورة BuildTools المثبتة بالـDigest sha256:87372acaea3aaef6b7fbfbdceea55893a6b2c10e1e21911b9afd4fe8c6d85934. يقيس مساحة القرص قبل وبعد سحب الصورة، ويتوقف إن بقي أقل من 30GiB.
- **وظيفة التدقيق:** يشغّل RunUAT.sh BuildGraph على InstalledEngineBuild.xml مع -ListOnly و-ShowDeps و-Preprocess و-Export. هذا يستعرض خطة العقد واعتمادياتها ولا ينفّذ عقد Installed Build. قد يقوم RunUAT بتهيئة/بناء أداة AutomationTool نفسها عند أول تشغيل، لكنه لا يطلب ترجمة Unreal C++ أو تنفيذ عقد بناء المحرك.
- **الخصوصية:** مخرجات XML وJSON الخام وسجل UAT الخام تبقى محلية داخل Runner المؤقت؛ Artifact يحتوي التقرير المنقح فقط، ولا يحتوي ملفات Epic المصدرية أو الـXML المعالج كاملاً.
- **الملفات المضافة:**
  - .github/workflows/frontline-ue59-buildgraph-audit.yml
  - Unreal/BuildScripts/inspect_frontline_ue59_buildgraph.sh
  - Unreal/BuildScripts/summarize_frontline_ue59_buildgraph_audit.py
- **التحقق:** Preflight للملفات الجديدة كان قيد التنفيذ/الانتظار عند تدوين هذه الملاحظة؛ لا يُعلن نجاحه حتى ينتهي تشغيل GitHub Actions بحالة success.
- **القرار:** لا تشغّل Engine build بعد. الخطوة التالية بعد نجاح Preflight هي تشغيل تدقيق ListOnly يدوياً بعد مراجعة وقبول Epic EULA من المستخدم/ولي الأمر عند الاقتضاء. يجب تحليل عدد العقد واعتمادياتها وملخص سعة القرص بعد سحب الصورة، ثم اختيار التقسيم والاستئناف أو Runner ذي مساحة أكبر. لا تُستخدم -Clean في التدقيق.
- **المراجع الرسمية:**
  - Epic BuildGraph usage / ListOnly / ShowDeps / Export / Preprocess / Resume / SingleNode / SharedStorageDir: https://dev.epicgames.com/documentation/unreal-engine/how-to-use-buildgraph-for-unreal-engine?application_version=5.9
  - Epic BuildGraph distributed execution: https://dev.epicgames.com/documentation/unreal-engine/buildgraph-for-unreal-engine?application_version=5.9
  - Epic Horde: https://dev.epicgames.com/documentation/unreal-engine/horde-build-automation-for-unreal-engine?application_version=5.9
  - Docker external cache: https://docs.docker.com/build/cache/optimize/


### KB-029 — تجهيز تدقيق BuildGraph قبل أي Installed Build جديد
- التاريخ: 2026-12-29.
- الهدف: منع إعادة بناء Unreal الكامل قبل استخراج قائمة العقد والاعتماديات الفعلية لخطة Installed Build.
- اكتشاف مهم: يوجد Workflow مخصص بالفعل في .github/workflows/frontline-ue59-buildgraph-audit.yml يشغل RunUAT.sh BuildGraph مع -ListOnly و-ShowDeps و-Preprocess و-Export على صورة BuildTools المحفوظة. لا يطلب ترجمة المحرك؛ RunUAT قد يقوم بتهيئة AutomationTool، لكن BuildGraph nodes نفسها لا تُنفّذ.
- إصلاح: سكربت Unreal/BuildScripts/inspect_frontline_ue59_buildgraph.sh كان يمرر WithClient=true مرتين، بينما BUILDGRAPH_ARGS يمرر WithClient=false. أزيلت القيمتان المتعارضتان من السكربت، وأصبحت القيمة الوحيدة تأتي من BUILDGRAPH_ARGS. Commit 0419f4dd4c650bfbc66095e95632a97487c9711d، الملف Blob SHA 218fc6aa90b214d7feb5dbce00b21ad93d89e725.
- Workflow dispatch: المستودع default branch هو main. كان Workflow التدقيق موجوداً على preview/android-visual-only فقط، ولذلك أُضيف الملف نفسه إلى main كي يظهر كـworkflow_dispatch في GitHub Actions. تأكد تطابق Blob SHA للملف على الفرعين: 2b59fec6143f8e0058921fe6e899d27e8cbc6d6b.
- Preflight: يشمل الآن py_compile لسكربت التقرير، وbash -n لسكربت التدقيق، وفحص YAML/استخراج أمر التدقيق واختبار bash -n له، إضافة إلى فحوصات إعدادات Engine workflow.
- تشغيل Preflight بعد إصلاح السكربت: Run 52521174520، commit 0419f4dd4c650bfbc66095e95632a97487c9711d؛ كان قيد التنفيذ عند تدوين هذه الملاحظة. لا يوجد Engine build جديد.
- حماية الترخيص: Workflow التدقيق يتطلب مدخلاً confirm_epic_eula افتراضياً false. هذا ليس قبولاً تلقائياً ولا قبولاً نيابة عن المستخدم؛ لا يُفعّل إلا إذا راجع ولي الأمر/المستخدم المخوّل اتفاقية Epic وقبلها فعلياً. الفحص يستخدم صورة BuildTools الخاصة ويقرأ محتوى محرك مرخص، لذلك لا نتجاوز هذه البوابة.
- المسار التالي: بعد التأكد من Preflight، يقوم المستخدم/ولي الأمر الذي راجع الاتفاقية فعلاً بتشغيل FRONTLINE UE 5.9 BuildGraph Audit (No Engine Build) من GitHub Actions على فرع preview/android-visual-only. في صفحة التشغيل، لا يُفعّل مربع التأكيد إلا إذا كان صحيحاً بالفعل. ثم نحلل Artifact frontline-ue59-buildgraph-audit-<run_id>: أسماء العقد، اعتمادياتها، ملفات XML المعالجة، حجم صورة BuildTools، ومساحة القرص بعد سحبها. لا نبدأ Installed Build قبل تحليل هذا التقرير.
- المرجع التقني: توثيق Epic UE 5.9 يشرح -ListOnly و-ShowDeps و-Preprocess و-Export و-Resume و-SingleNode و-SharedStorageDir: https://dev.epicgames.com/documentation/unreal-engine/how-to-use-buildgraph-for-unreal-engine?lang=en-US
- المعمارية الموزعة: Epic Horde ينقل مدخلات ومخرجات العقد بين الوكلاء ويتعامل مع التوزيع والسجلات: https://dev.epicgames.com/documentation/unreal-engine/horde-build-automation-for-unreal-engine?lang=en-US
- Docker cache: يمكن استخدام Registry cache عبر --cache-from و--cache-to للطبقات المكتملة، لكنه ليس بديلاً عن حفظ مخرجات BuildGraph nodes: https://docs.docker.com/build/cache/optimize

## KB-030 — BuildGraph audit disk-space failure and BuildKit-native redesign
Date: 2026-12-29

- BuildGraph audit run 52521459557 failed in step 5, Pull pinned UBT-prepared image and measure its real footprint, before RunUAT or BuildGraph inspection began.
- Evidence: runner had 117 GiB free before pull; the BuildTools image reported IMAGE_SIZE_BYTES=33826524848; after pull, filesystem had 4.4 GiB free and docker system df reported 120.8 GB of images. Workflow guard exited with code 43 because less than 30 GiB remained. This is a runner disk-capacity failure, not a BuildGraph XML/dependency failure, UBT failure, or Unreal C++ engine compile failure.
- The image pull completed and its SHA-256 digest matched 87372acaea3aaef6b7fbfbdceea55893a6b2c10e1e21911b9afd4fe8c6d85934. GHCR login succeeded. Artifact 18144918299 contains the sanitized diagnostic report; graph JSON and preprocessed XML were not generated.
- The replacement audit executes inside BuildKit from the previously published source/dependencies image. It prepares UBT, runs BuildGraph with ListOnly, ShowDeps, Preprocess and Export, and exports only the graph JSON, preprocessed XML and raw log to a temporary runner folder. Only sanitized audit-report.txt is uploaded.
- New helper mode: prepare_frontline_ue59_android.py --mode buildgraph-audit. The generated Dockerfile has a buildgraph-audit stage and a scratch audit-export stage. It does not publish an image, execute Installed Build nodes or compile the Unreal C++ engine.
- Source image is pinned to run 52424777566, digest sha256:7915751d9adc8aed48fe25a416ceb0579c838d2a0841e93911154e4e3674e6d3. The BuildTools image is no longer pulled into the runner filesystem.
- The BuildGraph shell helper suppresses the full RunUAT log. On failure it prints a small filtered/redacted excerpt; on success the raw log is temporary and used only to create the sanitized report.
- Preflight must pass the generated audit Dockerfile, shell syntax, audit target and YAML checks before dispatch. Manual workflow dispatch and the personal/guardian Epic EULA attestation remain required.
- One generator validation was corrected: RunUAT is verified in the copied audit shell script, not incorrectly searched for inside the generated Dockerfile.


## KB-031 — BuildKit-native BuildGraph audit preflight passed
Date: 2026-12-29

- Latest staged-build Preflight run `52528403008` completed successfully on commit `031ab38ca8acc5c27af5753a4efa1c0aca318862`. All steps passed, including Python/Bash syntax checks, fetching official UE 5.9 Docker/BuildGraph metadata, generating all staged Dockerfiles including `Dockerfile.frontline-buildgraph-audit`, and the BuildGraph audit workflow checks.
- Previous Preflight `52528064704` failed only because the generated audit Dockerfile validation incorrectly required the literal `RunUAT.sh` string inside the Dockerfile. The final generator fix moved that validation to the copied shell script; latest Preflight passed after this correction.
- Historical BuildTools job `162218581884` in run `52438342332` successfully built and published the UBT-prepared image. Its BuildUBT command completed in 38.4 seconds inside BuildKit. The output image digest is `sha256:87372acaea3aaef6b7fbfbdceea55893a6b2c10e1e21911b9afd4fe8c6d85934`.
- Current audit workflow file blob SHA is `97e9d3849224ed1fe5c24d8c46afd744ae152886` on both `main` and `preview/android-visual-only`. It is registered and active on default branch `main`; it checks out helper scripts from `preview/android-visual-only`.
- New BuildGraph audit has not yet been dispatched or executed. It is manual-only. Next step is to run workflow `.github/workflows/frontline-ue59-buildgraph-audit.yml` on branch `preview/android-visual-only`, after user/guardian personally confirms Epic license acceptance. This audit does not compile Installed Build nodes or the full Unreal C++ engine; it only lists and exports the dependency plan.

## KB-032 — Visual Preview: duplicate Unreal targets and imported mesh path mismatch
Date: 2026-12-30

- **Run/job evidence:** GitHub Actions run `52306921755`, job `161782927603` (`package-visual-preview`). The prebuilt Unreal 5.9 image download completed successfully. Android toolchain setup and both project compile commands completed; the asset import log reported `FRONTLINE_GLTF_IMPORT=PASS`, `FRONTLINE_IMPORT_COUNT=19`, and `FRONTLINE_PREVIEW_COUNT=19`. The final `RunUAT.sh BuildCookRun` step failed with exit code 1 before APK verification or upload.
- **Confirmed packaging blocker:** UAT reported: `Project contains multiple Game targets (FRONTLINE, FRONTLINEPreview) but no DefaultGameTarget is set in the [/Script/BuildSettings.BuildSettings] section of DefaultEngine.ini`. The shared source directory contains both `FRONTLINE.Target.cs` and `FRONTLINEPreview.Target.cs`. The production and preview target descriptors are both present in the checkout, although the isolated preview project loads only the `FRONTLINEPreview` module.
- **Confirmed visual-preview path mismatch:** the importer log shows Interchange created mesh objects under paths such as `/Game/FRONTLINE/Buildings/CommandHub/StaticMeshes/SM_CommandHub.SM_CommandHub` and `/Game/FRONTLINE/Environment/BridgeSpan/StaticMeshes/SM_BridgeSpan.SM_BridgeSpan`. The preview GameMode had been searching the shorter flattened paths `/Game/FRONTLINE/<Category>/SM_<Name>.SM_<Name>`. This mismatch would leave the gallery mesh list empty even after successful import. The initial missing-object warnings occur during the one-time importer Editor startup before assets are imported; they are not proof that the later cook process cannot load assets.
- **Committed fixes on `preview/android-visual-only`:**
  1. Commit `e8220960f343c0d0ed0e7f3781170fee0210250d`: add persistent `DefaultGameTarget=FRONTLINEPreview` and `DefaultEditorTarget=FRONTLINEPreviewEditor` to `Unreal/Config/DefaultEngine.ini`.
  2. Commit `8ae17b2c9a1f4e5d96caa47d5b2462e89aacc202`: update all 19 static-mesh references in `FrontlineVisualPreviewGameMode.cpp` to match the verified Interchange folder layout.
  3. Commit `be6515cc3aa820cf70fccf517df08188192a9a5d`: make the preview CI exclude `FRONTLINE.Target.cs` and `FRONTLINEEditor.Target.cs` from its temporary mounted checkout, while preserving these production files in Git; add a pre-package audit for all 19 asset references.
  4. Commit `67f196077ea8545141785298dc51f260d3f14999`: correct the Python regex escaping in the new pre-package audit.
- **Local validation:** the added Python regex was executed against a representative Unreal INI block and passed. The intended target file set and 19 path pairs were checked against the repository and the previous import log. This is source/config validation only; it is not an Unreal build or runtime test.
- **Status:** fixes are committed but **not yet verified by a new GitHub Actions run**. Run `52306921755` remains failed and produced no APK. Do not mark the issue resolved until a fresh run passes the Android UBT probe, Editor target compile, 19-mesh/19-texture import, pre-package target/path audits, UAT cook/package, APK package/checksum verification, and artifact upload. A device install/run test is still required after upload.
- **Next action:** manually dispatch one new `FRONTLINE Android Visual Preview APK` workflow run on `preview/android-visual-only` after the Epic and Android SDK terms have been personally reviewed and accepted by the user or appropriate guardian where required. Do not rerun the previous failed job because that would execute the old commit.

## KB-033 — Official FRONTLINE website added as required parallel launch workstream
Date: 2026-12-30

- **User requirement:** FRONTLINE needs an official website built from scratch, with a highly professional original visual identity that does not look AI-generated or like an unmodified template. It must become the official source for production APK downloads and game information.
- **Scope captured:** home, game overview, features, real screenshots/video, news/patch notes, downloads, support/FAQ/troubleshooting, contact, credits/rights, privacy, terms, and EULA where applicable. A polished account/login experience is part of the future requirements, but the game is currently planned as offline single-player; do not make downloads require login or promise cloud services unless a real service is implemented.
- **Download integrity:** the website must keep the temporary 19-asset visual-preview APK separate from the production game APK. Production downloads require verified package identity, release version, signing, checksum, tested installation and accurate Android requirements.
- **Privacy/legal:** policies must be based on an actual data inventory and real product behavior, including purposes, providers/processors, retention, user requests and any cross-border transfers. Do not copy another game's privacy policy or promise data practices that are not true. Determine applicable legal requirements from the publishing entity and target markets and obtain appropriate review before public launch.
- **Security and operations:** HTTPS, safe authentication if accounts are enabled, protected secrets and signing keys, least-privilege access, form abuse controls, dependency updates, backups/restore when persistent data exists, support/bug reporting, release notices, rollback and accurate status pages as applicable.
- **Experience requirements:** original brand system, polished motion, high contrast and clear typography, not an all-black theme, responsive mobile/desktop layouts, Arabic RTL and English LTR, accessibility, performance and search metadata.
- **Cost constraint:** keep services free/low-cost where possible and do not introduce paid hosting, databases, auth providers or other subscriptions without the user's explicit approval. Vercel is a candidate to evaluate, not an unconditional decision.
- **Skills research:** deferred until the current APK visual-preview task is closed. Later review the registered project skill index, .agents/skills/, relevant published GitHub skills, and Hallmark specifically; assess source, maintenance, licensing, scripts, permissions, dependencies and security before installation or execution.
- **Files added/updated:** `docs/FRONTLINE_OFFICIAL_WEBSITE_PLAN_AR.md` is the detailed website scope; `docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md` upgraded to v1.1 and adds Phase 12 as a parallel workstream required before public launch; README links the plan.
- **Status and sequencing:** planning only. Do not start website implementation or skill audit while the current visual-preview APK work remains unresolved. The immediate priority stays the new preview workflow run using the target and asset-path fixes from KB-032. Phase 12 can be designed in parallel after the art identity and real game captures are ready, but the production download page must not publish until the production Android release gate passes.

## KB-034 — Full player-experience audit and roadmap v1.2
Date: 2026-12-30

- **User requirement:** expand the final FRONTLINE plan beyond the battlefield and buildings to cover the complete professional product experience: launch, studio/game identity, Unreal attribution, local profile, optional login, privacy, menus, starting a match, audio, graphics, accessibility, progression, results, legal notices and release polish.
- **Repository audit:** reviewed `FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md`, `GENERALS_REFERENCE_RESEARCH_AR.md`, `FRONTLINE_SCREEN_FLOW.md`, `ANDROID_ONLY_GAMEPLAY_MASTER_PLAN.md`, `FRONTLINE_FULL_GAME_VISION_AND_CONTENT_ROADMAP_AR.md`, `ART_DIRECTION_BIBLE.md`, `CLASSIC_RTS_FEEL_AND_VISUAL_ACCEPTANCE.md`, `GAME_PRODUCTION_SKILLS_REGISTRY.md`, `GAME_PRODUCTION_POLICY.md`, `GENERALS_INSPIRED_FEATURE_BLUEPRINT.md`, `GENERALS_MECHANICS_RESEARCH.md`, `PLAYTEST_GUIDE.md`, and `FRONTLINE_VISUAL_ECONOMY_SPEC.md`.
- **Findings:** the project already had a meaningful main-menu and operation flow, an animated opening concept, local profile direction, contextual HUD, training/manual, pause/results and RTL/LTR requirements. Existing design also covered important Generals-derived conventions such as Skirmish setup, radar/minimap, contextual command bar, production queue, supply, General progression, veterancy, challenge and post-match analysis. The audit therefore extends and reconciles existing work rather than duplicating it.
- **Corrections made in `FRONTLINE_SCREEN_FLOW.md` (commit `2daa2ab4a6030d08cddd4397465e6e44695e3b92`):**
  1. Scope now clearly identifies Android ARM64 landscape as the product target; desktop editor use is a development workflow, not a launch platform promise.
  2. Generic standalone F-letter opening was replaced with the approved FRONTLINE emblem/wordmark identity.
  3. First-run local profile is separated from optional Online account creation.
  4. Offline play remains available without account or internet while the product is offline single-player.
  5. Added a consistent route to Privacy & Data, Credits & Legal, settings, loading, first-run setup and optional authentication.
  6. Added the requirement to verify rights before any Unreal/Epic logo use in the opening.
- **New detailed specification:** `docs/FRONTLINE_PLAYER_EXPERIENCE_AND_POLISH_SPEC_AR.md`, commit `af22ca2284461e201adb05900129053a516b9b3a`. It documents the complete first-run and return journey; logo/splash rules; local commander profile; optional account and recovery flows; in-game privacy center; legal/third-party notices; main menu; mode and Skirmish setup; briefing/deployment/loading; contextual HUD and input states; training; player progression; pause/results/After Action Report; audio/music/haptics; visual polish; accessibility/localization; save recovery; Generals-inspired feature priorities; acceptance gates and planning scorecard.
- **Roadmap update:** `docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md` upgraded to v1.2 in commit `884b60f51bf6bf06ed6821da8363fbf2d14abf08`. Phase 5 now explicitly covers first-run, local profile, optional account, Privacy & Data and Credits/Legal; Phase 10 adds audio/haptic/accessibility and full cold-start-to-results tests; Phase 11 adds legal/third-party notices and trademark restrictions; the new specification and updated screen flow are included in source references.
- **README:** updated in commit `3259c4b564bb38840eddddb4fac5c5da6dc7c901` to link the detailed player-experience specification and updated screen flow.
- **Unreal branding finding:** current Unreal Engine EULA page (last updated 10 December 2026) states that products with Credits must include the prescribed Unreal attribution lines, while the EULA itself grants no rights in Epic trademarks/logos; any use of Epic marks must comply with Epic brand guidelines. Therefore FRONTLINE should use its own original opening by default and place the required written Unreal attribution in Credits. A visual Unreal/Epic logo should only be included after verifying the current brand guidelines and obtaining any required permission. This replaces any assumption that showing the logo is automatically required or allowed.
- **Account/privacy decision:** keep the initial product local-first and offline. Do not collect email/phone/real name and do not require login to play. Add optional cloud account flows only if a real online benefit is implemented. Privacy policy and consent must be based on actual data flows, purposes, providers, retention and user rights; optional telemetry consent is separate from Terms acceptance. For EU/EEA-facing release, review the applicable privacy obligations before launch.
- **Feature priorities:** P0: complete first-run, setup, training, skirmish lobby/deployment summary, contextual HUD, pause/save/results and fully test offline loop. P1: in-game privacy/legal, after-action report, progression/veterancy, neutral service sites, composed audio and accessibility. P2: Campaign, Command Trials, Replay, dynamic weather and diverse AI profiles. P3: multiplayer, user map editor and expanded online services.
- **Planning score:** prior documentation had strong RTS and visual foundations but incomplete product/UX coverage. The updated specification assigns a target coverage score of 9.5/10 to the planning documents only. The game itself is not rated 10/10 and must not be presented as complete until Unreal compile, full runtime match, actual device QA, performance measurements, privacy/legal review and player testing pass.
- **Current sequencing:** all these changes are documentation/design scope. Do not interrupt the active visual-preview APK task to implement them now. The preview APK remains a static 19-asset showcase and is not the production game. Continue to require a fresh Actions run using the latest fixes before calling the preview APK complete.
- **External references used during this audit:**
  - Current Unreal EULA: https://www.unrealengine.com/eula/unrealengine
  - Epic release checklist: https://www.unrealengine.com/release
  - Android Developers onboarding: https://developer.android.com/design/ui/mobile/guides/patterns/onboarding
  - European Commission GDPR principles: https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/principles-gdpr_en
  - European Commission consent: https://commission.europa.eu/law/law-topic/data-protection/information-individuals_en
  - European Commission transparency/obligations: https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/obligations_en


## KB-035 — تصحيح مسار APK المعرض: التطبيق السابق هو AndroidPreview
- **التاريخ:** 2026-12-30.
- **سبب التحديث:** أوضح المستخدم أن APK تم إنشاؤه سابقاً ويتيح اختيار المجسم وتدويره وتقريبه وإبعاده. كان التوثيق قد خلط بينه وبين تجربة Unreal منفصلة.
- **التحقق المباشر:** workflow `.github/workflows/frontline-android-asset-preview.yml` على `main`، run `52663955401`، الاسم `FRONTLINE Android 3D Asset Preview APK`، انتهى `success`.
- **Artifact السابق:** `FRONTLINE-Android-3D-Preview`، ID `18205047357`، الحجم نحو 25.8 MB؛ احتوى 19 نموذجاً وصُنع من تطبيق `AndroidPreview/`.
- **التقنية المؤكدة من الملفات:** Android WebView + Three.js + Gradle، وملفات GLB وJS وصور داخل APK، دون اتصال إنترنت. وظائف الواجهة المثبتة في المصدر: اختيار المجسم، البحث، التصنيفات، التدوير باللمس، zoom باللمس المتعدد، تحريك العرض وإعادة ضبط الكاميرا.
- **التصحيح:** هذا التطبيق هو المسار المطلوب إعادة تغليفه وتوسيعه. `Unreal/FRONTLINEVisualPreview.uproject` تجربة منفصلة وليست APK المعرض نفسه. الفشل في workflow Unreal لا يعني أن مسار AndroidPreview فشل.
- **الحالة:** التصحيح موثق؛ إعادة بناء النسخة الموسعة ما زالت قيد التنفيذ.

## KB-036 — توسيع تطبيق AndroidPreview إلى 64 أصلاً
- **التاريخ:** 2026-12-30.
- **حزمة المصدر:** run `52776039363`، Artifact `frontline-phone-asset-preview-kit`، ID `18251067672`، حجم `206,044,893` bytes.
- **محتوى المصدر:** 64 GLB و64 PNG: 46 مبنى أساسياً، مبنى `Bastion` واحد Legacy، 8 وحدات/مركبات، و9 عناصر بيئية. تتضمن الحزمة بيانات خرائط baseColor/roughness/normal بدقة 512px حسب manifest.
- **فرع عمل APK:** `feature/android-preview-64-assets`، بدأ من `main` commit `c191b7dd30d817f163340b484108e3e7fa7c3129` كي تبقى التعديلات منفصلة.
- **التغييرات المسجلة:** توسعة واجهة الفلاتر إلى All/Buildings/Units/Environment، وتحديث العارض ليتوقع 64 أصلاً، مع إضافة بيانات وصفية وفئة Legacy؛ تحديث CSS/HTML/README؛ تعديل workflow لتغذية التطبيق من حزمة الهاتف ذات الـ64 أصلاً.
- **Commits:** HTML `7603fe073e3aa054322d4794b23d981e825fabe9`؛ CSS `2a2b4da2831c85eea274df995ab6c5bc5b91f00d`؛ viewer `c86aa081bd6643129ae7ed5edc0dc5047ebfa3d4`؛ README `36b3ba01a06a858ec598fdadec0b004cdeb5c080`؛ workflow `6bf1c491c2519a45422e9f2d1e2647da45164acc`؛ viewer preflight `1b1d2cfd77cc02f5cec7734ec852ab71b93ad022`؛ app version `fe4abb2aea3daf04c009d1f1b8200b8214731a86`.
- **التحقق المتاح:** run `52782207769` نجح في تنزيل حزمة الهاتف وفحص سلامة ملفات GLB/PNG وتوزيع الـ64 أصلاً. لكن هذا run استعمل commit `6bf1c491...`، أي قبل إضافة فحص bundling الجديد وقبل تحديث نسخة التطبيق الأخير.
- **ما لم يحدث:** run `52782207769` تخطى Job التغليف `build-android-preview`؛ لذلك لم يُنتج APK الـ64. كما أن تغييرات Node/Three.js preflight وversionCode/Name الأحدث تنتظر run تحقق جديد.
- **الخطوة التالية:** تشغيل push validation على أحدث commit بعد التأكد من حالته، ثم workflow اليدوي لبناء APK بعد مراجعة شروط Android SDK وتأكيد نطاق المعرض، ثم فحص ZIP/package ID/64 models/64 previews/SHA-256 وتنزيله وتثبيته وتشغيله على الهاتف.
- **حالة المرحلة 1:** Open — لا يُعلن APK الجديد جاهزاً قبل نجاح التغليف واختبار الجهاز.

## خط الأساس التنفيذي v1.3 — قواعد مرجعية ثابتة
- **المعنى:** يجب الرجوع إلى `FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md` قبل كل خطوة. APK المعرض = AndroidPreview، لعبة FRONTLINE = Unreal production project، وUnreal Visual Preview مسار منفصل.
- **تجميد الخطة:** ترتيب المراحل وخياراتها الأساسية ثابتة حالياً. لا تعاد صياغتها في كل محادثة؛ تُحدّث فقط بقرار صريح أو دليل جديد ويُسجل ذلك.
- **ألوان المعرض:** لا تُستخدم كلون نهائي للمباني أو الخريطة أو الفصائل.
- **Blender:** قبل النمذجة، نراجع مراجع فنية حقيقية ومهارات قائمة، ونفحص مهارات إضافية موثوقة ونقرأها قبل اعتمادها أو تثبيتها. المولد الإجرائي ليس الطريق الوحيد ولا معيار الجودة النهائي.


## KB-037 — مراجعة أولية لمكتبة مهارات Blender
- **التاريخ:** 2026-12-30.
- **المصدر:** `.agents/skills/` في فرع `preview/android-visual-only`.
- **المهارات الموجودة ذات الصلة:** `gamedev-procedural-modeling`، `gamedev-texture-authoring`، `gamedev-art-direction`، `frontline-world-art`، `gamedev-lighting`، `gamedev-performance`.
- **ما أكدته المراجعة الأولية:** مهارة procedural modeling نفسها تميز بين الأشكال القابلة للتوليد والمعالم ذات silhouette فريد التي تحتاج عملاً يدوياً/موجهاً بالمراجع؛ texture authoring يركز على roughness/normal/AO وtexel density؛ art direction يركز على اتساق الشكل والخامة والقراءة؛ world art يربط النموذج بكاميرا RTS؛ lighting وperformance يضعان قيود القراءة والميزانية.
- **الفجوة:** لم يظهر في شجرة المهارات الحالية ملف مستقل مخصص لـBlender hard-surface modelling/topology/bevel/UV؛ نبحث عن بديل موثوق ونراجعه قبل أي تنزيل أو إضافة.
- **ما لم يحدث:** لم تُنزّل أو تُثبّت مهارة Blender خارجية جديدة بعد. لا تُسجل مهارة على أنها معتمدة حتى يُقرأ ملفها ومرفقاتها وتُفحص رخصتها واعتمادياتها وسكربتاتها وصلاحياتها.
- **الخطوة التالية:** استكمال قراءة المهارات ذات الصلة، ثم البحث المقارن عن مهارة hard-surface Blender ومرجع UV/PBR/asset QA عند الحاجة، وتسجيل المصدر والإصدار والترخيص وقرار القبول أو الرفض.


## KB-038 — اجتياز فحص مكتبة الـ64 وبناء عارض Three.js
- **التاريخ:** 2026-12-30.
- **الفرع:** `feature/android-preview-64-assets`.
- **Run 1:** `52782406553`، commit `1b1d2cfd77cc02f5cec7734ec852ab71b93ad022`، job `163374380109`، انتهى `success`.
- **Run 2:** `52782509190`، commit `fe4abb2aea3daf04c009d1f1b8200b8214731a86`، job `163374730453`، انتهى `success`.
- **ما تم التحقق منه في التشغيلين:** تنزيل حزمة الهاتف، سلامة 64 GLB و64 PNG، التوزيع 46 مبنى أساسياً + Bastion Legacy + 8 وحدات + 9 بيئة، وبناء حزمة Three.js للعمل Offline مع دعم كتالوج الـ64.
- **السجل المباشر:** طبع الـjob `FRONTLINE_PHONE_SOURCE_ASSETS=PASS` و`FRONTLINE_GLB_PNG_PBR_VALIDATION=PASS` و`FRONTLINE_THREEJS_VIEWER_BUNDLE=PASS`.
- **ما لم يحدث:** شرط `build-android-preview` كان `skipped` في تشغيلَي push؛ لذلك لم يبدأ Gradle APK build، ولم يُرفع Artifact APK جديد، ولم يحدث تثبيت أو اختبار فعلي على الهاتف.
- **الاستنتاج:** أخطاء المصدر/الفهرس/حزمة Three.js ليست مانعاً حالياً؛ البوابة المتبقية هي تشغيل workflow يدوياً بعد تأكيد المستخدم مراجعة شروط Android SDK ونطاق المعرض، ثم فحص APK والجهاز.
- **حالة المرحلة 1:** Open — preflight PASS، APK packaging/device QA pending.


## KB-039 — اعتماد مهارات تطوير اللعبة وخط إنتاج Blender
- **التاريخ:** 2026-12-30.
- **طلب المستخدم:** تثبيت ثلاث مهارات/أدوات للعبة واستخدامها عند الحاجة، مع عدم نسيان مهارات بناء المجسمات.
- **المهارات الثلاث ومصدرها:**
  1. `game-developer` من `Jeffallan/claude-skills`، ملف `plugin/skills/game-developer/SKILL.md`، MIT، الإصدار المعلن 1.1.0. يغطي سير تطوير عام وتخطيط الأنظمة ومراجعة الأداء. لا تُنسخ أمثلة Unity، ولا يُعامل هدف الإطارات العام كمعيار FRONTLINE قبل قياس Android. مرجع Unreal داخل هذا المشروع يستخدم مثال إدخال قديماً، لذلك لا يحل محل Enhanced Input.
  2. `unreal-enhanced-input` من `gamedev-skills/awesome-gamedev-agent-skills`، `skills/unreal/unreal-enhanced-input/SKILL.md`، Apache-2.0، موجه إلى UE 5.9. مرجع مناسب لمفاهيم Input Actions وMapping Contexts وTriggers. قبل التطبيق يجب مراجعة PlayerController ومسار لمس RTS الحالي، ثم تكييفه للكاميرا والتحديد والسحب والتكبير والخريطة المصغرة دون إضافة نظام مكرر.
  3. `unreal-niagara` من المستودع نفسه، `skills/unreal/unreal-niagara/SKILL.md`، Apache-2.0، موجه إلى UE 5.9. مرجع لأنظمة Niagara وإدارة المعاملات والحدود والعمر والتجميع. الاستخدام المقصود في المراحل اللاحقة هو المؤثرات البيئية والمنشآت مثل الغبار والبخار والطقس والماء وإشارات البناء/الصيانة؛ يجب مطابقة API مع UE 5.9 وقياس كلفة Android.
- **قرارات الاستخدام:** المهارات الثلاث مراجع محددة من المستخدم، وليست دعوة لتثبيت كل مكتبات المصدر. نحمّل المهارة المطابقة للمهمة فقط. يُراجع محتواها مجدداً عند التنفيذ الفعلي.

### Blender — مهارات النمذجة والفحص
- **مهارة مشروع داخلية أُنشئت:** `.agents/skills/frontline-blender-asset-production/SKILL.md`، commit `dab263c2ad0a5b2f4db556a8dd70010b9bd6121a`. تحدد مساراً من المراجع والأبعاد إلى Blockout، الهندسة، UV/PBR، QA الرقمي والمناظير المتعددة، GLB round-trip، عارض الهاتف، Unreal وكاميرا اللعب.
- **مرشح نمذجة أولي:** `calebrisc/blender-modeler`، MIT، المتطلبات المعلنة Blender 4.2+ وتم تطويره/اختباره على 5.2. يقدّم spec → editable script → measured geometry checks → eight-view critique. يمكن اختبار مسار headless المعزول على نسخة CI الحالية قبل تبني السكربتات. وضع Live MCP اختياري وليس مطلوباً.
- **مرجع متخصص إضافي:** `EL4CTEO/blender-skills`، MIT، إصدار المهارات المعلن 2.1.4؛ يتضمن hard-surface وasset QA وPBR وretopology/UV وexport وgame optimization. المستودع نشط ومُحدّث في هذا التاريخ، لكن سكربتاته توثق Blender 5.2/5.3.
- **إصدار Blender الفعلي:** سجل التشغيل `52765072285` / job `163315321833` يثبت أن خط Blender في FRONTLINE استخدم Blender `5.0.1` ونجح في إنشاء حزمة الـ64 أصلاً. لذلك لا تُشغّل سكربتات EL4CTEO 5.2/5.3 في CI الحالي قبل اختبار توافق منفصل أو قرار ترقية مع اختبارات مقارنة.
- **فحص السكربتات:** راجعنا ملفات SKILL الأساسية، ومقاطع من سكربتات النمذجة/QA والتصدير. ظهر أن `setup_blender_mcp.py` يكتشف عمليات Blender محلياً ويستعمل subprocess/PowerShell ويمكنه تغيير إعدادات Online Access؛ لا حاجة له في مسار GitHub headless، فلا يُشغّل. لا نعتمد ملفات تنفيذية خارجية قبل تدقيق كل الملفات التابعة لها ومصدرها وصلاحياتها.
- **ما لم يحدث:** لم نثبت حزمة Blender خارجية كاملة، ولم نشغّل سكربتاتها على أصول المشروع. المهارة الداخلية الجديدة هي الدليل التنفيذي الحالي، والمهارات الخارجية تبقى مراجع بانتظار اختبار النسخة والتبعيات.
- **الخطوة التالية في مرحلة الأصول:** ابدأ بمراجعة كل أصل في AndroidPreview والـ`.blend` المصدر، ابنِ Reference Board ومواصفات أبعاد لأصل معماري ممثل، ثم نفّذ نموذجاً تجريبياً واحداً مع قياسات وصور 8 اتجاهات قبل تعميم الطريقة.
- **حالة الخطة:** roadmap `v1.4` هو المرجع بعد هذا التحديث.



## KB-040 — تحسين شامل للمجسمات Q2 قبل APK المعرض
- **التاريخ:** 2026-12-30.
- **طلب المستخدم:** مراجعة جميع المجسمات، تكبيرها/تعزيز حضورها البصري، رفع الدقة والتفاصيل، والرجوع إلى نماذج احترافية منشورة؛ مع عدم نسيان مهارات بناء المجسمات.
- **المراجع الاحترافية التي تمت دراستها وتوثيقها:** Industrial Complex Kitbash (ArtStation Marketplace)، AAA Industrial Environment Props (Hojat Shabani / ArtStation)، Modular Industrial Refinery Environment (ArtStation Marketplace). الدراسة: `docs/FRONTLINE_ASSET_REFERENCE_STUDY_AR.md`. نستخدمها لفهم طبقات المنشآت، الوحدات المعيارية، مكونات الخدمة، UV/PBR والطوبولوجيا، ولا ننسخ ملفات أو تصاميم أو خامات غير مرخصة.
- **مراجعة المصدر الحالي:** `tools/blender/generate_frontline_assets.py` في فرع `feature/air-domain-wraith-flight` (64 أصل)؛ يحتوي مباني 3D procedural وsignature/boost routines، 8 أصول مركبات/وحدات و9 عناصر بيئية. بقي تشابه في silhouettes لبعض عائلات المباني/المركبات بحسب README السابق، لذا لا يُعتبر هذا الإصدار جودة فنية نهائية.
- **فرع تحسين مستقل:** `feature/frontline-asset-quality-v2`. لا تغييرات على `main` أو مسار إنتاج اللعبة.
- **التغييرات البرمجية المنفذة:** Q2 detail pass للمباني (detailed façade pilasters/cladding, framed windows, service panels, controlled rooftop service units)، للمركبات (external service/access panels and step details)، وللعناصر البيئية (road/bridge/runway/apron joints, reflectors, anchor plates, ladder/service cues).
- **الدقة:** Base Color ارتفع إلى 1024×1024؛ Roughness وNormal بقيا 512×512. صور المراجعة أصبحت 1024×768 و48 عينة Cycles. الهدف تحسين القراءة دون قفزة غير مضبوطة في ذاكرة الموبايل.
- **القياس:** أضيفت بيانات `dimensions_m`، و`quality_pass_version=2.0`، وحقول resolutions لكل خريطة إلى manifest. أضيف فحص لأبعاد PNG داخل GLB فعلياً، لا الاكتفاء ببيانات manifest. أضيف إلى Contact Sheets قياس الأبعاد وعدد المثلثات ومستوى الخرائط.
- **قيود الجودة:** لا تضخيم موحد لكل نموذج. نحافظ على المقاييس بالمتر ونقطة الارتكاز ومساحات وضع المنشآت، ونزيد الكتلة/الارتفاع فقط إذا يخدم silhouette والوظيفة ولا يسبب تداخلات. تبقى ميزانية كل نموذج أقل من 150,000 مثلث حتى تقاس الحاجة بجهاز Android.
- **دليل التشغيل الأول:** run `52788584831`، commit `40aa990b5a38acd0d065ba11df3926aec3b6236a`، job `163395784576`. نجح تثبيت Blender وبدأ إنشاء النماذج، وأنشأ/عرض CommandHub، ثم فشل Validation بسبب `ReferenceError: StructRNA of type Object has been removed` عند قراءة `combined_mesh.dimensions` بعد أن قامت خطوة المعاينة بحذف الكائنات.
- **الإصلاح:** نقل قراءة الأبعاد إلى ما قبل `setup_preview` وحذف كائنات المعاينة، وحفظها في `dimensions_m` كقيم رقمية. Commit الإصلاح `39bd40c489795170075e3ebd7771f298d8315000`.
- **التشغيل الجديد:** run `52792498424` بدأ بعد commit الإصلاح؛ الحالة عند آخر تحقق: `in_progress` وBlender installation قيد التنفيذ. هذا ليس نجاح توليد ولا Artifact جديد حتى ينتهي التحقق.
- **ما لم ينجز بعد:** لم تكتمل إعادة توليد كل الـ64 بنسخة Q2، ولم تصدر حزمة هاتف Q2 أو APK جديد. لم تتم بعد مراجعة يدوية منفصلة لكل أصل على ثمانية اتجاهات أو إصلاح جميع حالات التشابه/التقاطعات. لا تعلن اكتمالها قبل الصور والـGLB والجهاز.
- **بوابة القبول:** run Blender ينجح في توليد 64 أصل؛ GLB/PBR validation يثبت 1024/512/512 فعلياً؛ القياسات إيجابية ومنطقية؛ Contact Sheets تبيّن silhouettes أوضح دون زوائد طافية أو تداخلات؛ حزمة الهاتف الجديدة تُبنى من Artifact Q2 فقط؛ ثم APK ويختبر على Android.
- **حالة المرحلة:** Q2 source pass committed; first generation attempt failed and was fixed; regenerated package pending run `52792498424`.

## DEC-003 — تقديم تحسين مكتبة المجسمات قبل APK المعرض
- **التاريخ:** 2026-12-30.
- **القرار:** بناءً على آخر طلب للمستخدم، لا نغلف APK المعرض النهائي قبل إعادة توليد وتحسين مكتبة الـ64 أصلاً بخط Q2. حزمة الهاتف القديمة تبقى للمقارنة فقط.
- **سبب القرار:** المطلوب أن يفحص المستخدم النماذج بعد زيادة التفاصيل والجودة، لا أن نعرض له مجدداً الحزمة القديمة ثم نعيد العمل.
- **حدود القرار:** هذا تحسين جودة فني، وليس تكبيراً موحداً لكل Mesh ولا ادعاء AAA. تبقى الأبعاد ومناطق البناء والتوافق مع RTS وذاكرة Android مقيدة بالقياس.


## KB-041 — User visual benchmark and recurring review rules for the 64-asset quality pass
- **التاريخ:** 2026-12-30.
- **مرجع المستخدم:** صورة مرجعية مرفقة تعرض منصة صناعية متعددة الطبقات، منشأة معالجة متعددة الطوابق، ومبانٍ مستقبلية معيارية. هي مرجع لمستوى التعقيد البنائي وتنوع الكتل والمواد، وليست نموذجاً يسمح بنسخه.
- **النتيجة المطلوبة:** لا صناديق مستطيلة مع نوافذ وخطوط فقط. نحتاج silhouette خاصاً بكل دور، وطبقات بنائية حقيقية: هياكل حاملة، دعامات قطرية، جسور/منصات، سلالم، أنابيب، خزانات، وحدات خدمة، فتحات صيانة، واجهات غائرة ومركبة، وأسقف متعددة المستويات حسب وظيفة المبنى.
- **الخامات والألوان:** graphite/steel، فولاذ محايد، خرسانة فاتحة وoff-white، زجاج داكن، لمسات amber/yellow تحذيرية وإضاءة تقنية باردة محدودة. الانعكاسات يجب أن تكشف اختلاف المواد ولا تحول كل شيء إلى كروم لامع. آثار الاستعمال والغبار والخدوش تكون منطقية ومحدودة.
- **منع التضخيم العشوائي:** لا Uniform Scale لكل النماذج. نقيس الأبعاد بالمتر ومساحة البناء والـpivot والخلوص، ثم نزيد الحضور/الارتفاع/الكتلة فقط عندما يحسن وظيفة الشكل وقراءته.
- **قاعدة جودة:** لا يكفي رفع عدد المثلثات أو دقة الصور. يجب ظهور تحسن في silhouette والهندسة الوظيفية وطبقات المنشأة وفصل المواد والانعكاسات المقيدة وقراءة الهاتف، مع بقاء ميزانية Android.
- **المهارات الإلزامية:** قبل كل دفعة نراجع الخطة الحالية وfrontline-blender-asset-production وGAME_PRODUCTION_SKILLS_REGISTRY.md. نستخدم مهارات Hard-surface، topology، bevels، UV/texel density، PBR، modular modelling، GLB export وQA عند ملاءمتها. المهارات الخارجية لا تُشغّل قبل مراجعة الترخيص والسكربتات والاعتماديات والتوافق مع Blender 5.0.1.
- **نطاق المراجعة:** كل الأصول الـ64: 46 مبنى أساسي + Bastion legacy + 8 مركبات/وحدات + 9 عناصر بيئية. لكل أصل قرار منفصل: accept / revise / rebuild، مع أبعاد ولقطات متعددة الزوايا وقريبة/افتراضية/بعيدة.
- **قاعدة اللون:** ألوان وخلفية وإضاءة AndroidPreview للمعاينة فقط. اعتماد ألوان الإنتاج يتم داخل Unreal تحت إضاءة اللعبة وكاميرا RTS.
- **التذكير بكل مهمة:** يبدأ أي تعديل رئيسي بقراءة الخطة وبوابة المرحلة وسجل المعرفة والمهارة المناسبة، وتُراجع الحالة الفعلية للـworkflow والفرع قبل تغيير الملفات. لا يُعلن نجاح أو اكتمال بلا Artifact/صور ونتيجة تحقق.
- **الحالة التنفيذية وقت التوثيق:** تحسين Q2 موجود على الفرع feature/frontline-asset-quality-v2. التشغيل 52792498424 / job 163409101031 كان في مرحلة توليد Blender؛ لم تظهر بعد artifacts للتحقق في آخر فحص. لا يُعلن Q2 مكتملاً حتى ينجح التوليد والفحص البصري/الهندسي وحزمة الهاتف.


### نتيجة فحص خط الأساس البصري قبل Q2
- **الدليل:** Contact Sheets من run 52765072285، artifact 18248255615 (buildings / vehicles / environment).
- **المباني:** مراجعة لوحة المباني بصرياً تُظهر أن عدداً كبيراً من النماذج يعتمد كتلة مستطيلة قصيرة مع اختلافات محدودة في السقف أو القطع الملحقة؛ هذا لا يطابق بالكامل مرجع المستخدم متعدد الطبقات.
- **المركبات:** هناك تكرار واضح في عائلة المركبات المجنزرة؛ يجب أن تميّز كل مركبة بوظيفتها عبر المقصورة، توزيع الكتل، وحدات الخدمة والهيكل، لا عبر لون أو قطعة سطحية فقط.
- **البيئة:** بعض عناصر البيئة بسيطة/رفيعة جداً؛ ينبغي إعطاء الجسر والحواجز والمدرجات والتضاريس بنية ومقياساً أوضح وفق دورها.
- **حد Q2 الحالي:** إضافة دعامات واجهة وشرائط ونوافذ ولوحات خدمة ووحدة HVAC وبعض تفاصيل وصول للمركبات لا تثبت وحدها أن silhouette أو التكوين المعماري صار متعدد الطبقات. الحكم سيكون بعد Contact Sheets Q2 ومراجعة كل أصل؛ أي مبنى يبقى صندوقياً ينتقل إلى تعديل بنيوي مخصص، وليس مجرد تفاصيل سطحية إضافية.
- **نتيجة workflow العارض:** run 52795950365 نجح في فحص الحزمة القديمة وبناء Three.js bundle، لكن build-android-preview كان skipped، ولم يُنتج APK. لا تستخدم نتيجة هذا التشغيل كدليل على نجاح Q2 أو APK.
- **حالة Q2 عند آخر تحقق:** run 52792498424 / job 163409101031 بقي في خطوة توليد Blender، ولم تظهر artifacts بعد.


### إضافة توضيحية إلى KB-041 — معيار الصورة المرجعية الصناعية للمجسمات
- **التاريخ:** 2026-12-30.
- **مرجع المستخدم:** لوحة الصور المرفقة لمنشآت صناعية متعددة الطبقات ومنصات معيارية ومبانٍ مستقبلية قابلة للتركيب.
- **المعيار البنيوي:** لا نقبل كتلة صندوقية مع نوافذ وخطوط كبديل عن هندسة معمارية مقنعة. المطلوب أشكال أولية مميزة لكل وظيفة، مع هياكل حاملة، دعامات قطرية، جسور خدمة، منصات، سلالم، أنابيب، خزانات، وحدات تبريد وصيانة، تجاويف وواجهات متعددة الأعماق حسب الحاجة.
- **المواد والألوان:** فولاذ وغرافيت ومعدن محايد وخرسانة صناعية فاتحة/أوف وايت وزجاج داكن، مع لمسات تحذير كهرمانية/صفراء ومؤشرات تقنية باردة محدودة. الانعكاس والخشونة يجب أن يختلفا وفق المادة؛ لا ألوان مشبعة على كامل المبنى ولا إضاءة ذاتية زائدة.
- **الدقة والجودة:** تحسين Base Color إلى 1024 وخرائط التفاصيل إلى 512 لا يكفي وحده. يلزم هندسة حقيقية، UV/PBR صحيح، أبعاد بالمتر، مراجعة متعددة الزوايا ولقطات قبل/بعد على مسافات الهاتف.
- **المقياس والأداء:** لا تكبير موحد لكل النماذج. أي زيادة كتلة أو ارتفاع يجب أن تبقى متوافقة مع وظيفة المبنى ومساحة وضعه وقراءة كاميرا RTS وميزانية Android.
- **بوابة المراجعة:** تسجيل قرار Accept / Revise / Rebuild لكل أصل من الأصول الـ64. ألوان عارض AndroidPreview للمعاينة فقط، والاعتماد النهائي داخل Unreal تحت إضاءة وكاميرا اللعب.

## KB-042 — خطأ فاحص GLB في وسم BIN وليس فشل توليد المجسمات
- **التاريخ:** 2026-12-30.
- **التشغيل:** 52792498424، المهمة 163409101031، المرحلة السادسة Verify GLB PBR maps and mobile geometry metadata.
- **ما نجح:** تثبيت Blender؛ توليد المجسمات؛ FRONTLINE_ASSET_PIPELINE=PASS؛ وفحص ملفات GLB الأولي. فشل التشغيل في فاحص PBR عند CommandHub.
- **الرسالة:** AssertionError: CommandHub: GLB binary chunk missing.
- **السبب الجذري المؤكد:** شرط الفاحص الأصلي كان يقارن نوع كتلة GLB بـ BIN متبوعاً بمسافة، بينما مواصفة Khronos glTF 2.0 تعرّف نوع BIN بالقيمة 0x004E4942، وبترتيب البايتات little-endian المستخدم في الملف تكون bytes هي BIN ثم null byte. لذلك رفض الفاحص الوسم الصحيح. هذا يثبت خطأ التحقق، ولا يثبت تلف المجسم.
- **محاولتا الإصلاح:** commit 21af2225e542ae82345f90b075fa729a69fd5835 صحح المقارنة من حيث المبدأ لكنه ترك literal escape مزدوجاً في مصدر Python. صُحح ذلك في commit التالي f8ba7e2e7196666775fea85b2a7221a0266863f9؛ السطر الحالي هو assert bin_type == b"BIN\x00".
- **فحص الحدود:** أُضيف التحقق من أن نهاية كتلة BIN لا تتجاوز declared_size، وأن طول الـpayload المقروء يطابق bin_length.
- **قرار الخامات:** نعتمد خيار GLB ذاتي الاحتواء؛ تبقى خرائط Base Color وRoughness وNormal مضمّنة في GLB عبر bufferView. لن نغيّر مسار التصدير لقبول sidecar textures في هذه الدفعة؛ ذلك يحافظ على أصل مستقل لكل مجسم وعلى حزمة Android offline أبسط. الفاحص يبقى صارماً ويتأكد من وجود الخرائط المضمّنة ودقتها الفعلية.
- **التشغيل الأول بعد الإصلاح:** 52798163028 بدأ من commit 21af ثم أُلغي تلقائياً بعد وصول commit التصحيح النهائي، بسبب concurrency cancel-in-progress. لا يُستخدم كاختبار فاشل للمجسمات.
- **التشغيل الحالي:** 52798755167 بدأ تلقائياً على commit f8ba7e2e7196666775fea85b2a7221a0266863f9؛ كان queued عند آخر تحقق. لا يوجد Artifact Q2 مؤكد بعد.
- **ما لم يحدث:** لم تُعتمد جودة النماذج بعد؛ ولم تُنشأ حزمة هاتف Q2 أو APK جديد. لا تعتبر تعديل الفاحص وحده نجاحاً.
- **بوابة الإغلاق:** نجاح فحص 64 GLB، والتحقق من خرائط PBR المضمّنة 1024/512/512 فعلياً، ثم إنشاء Contact Sheets ومراجعتها بصرياً، ثم حزمة الهاتف وAPK.
- **الحالة:** Final validator literal corrected; run 52798755167 queued; Q2 validation and APK remain pending.


## KB-043 — Q2 technical pass succeeded; Q3 structural revision required before APK
- **التاريخ:** 2026-12-30.
- **Q2 run:** 52798755167، commit `f8ba7e2e7196666775fea85b2a7221a0266863f9`، job `163430652961`، النتيجة Success.
- **Artifacts:** `frontline-visual-review` = 18262895389؛ `frontline-original-blender-assets` = 18263100057؛ `frontline-phone-asset-preview-kit` = 18262486283.
- **ما نجح تقنياً:** 64 GLB وصور معاينة؛ 47 مبنى (46 canonical + Bastion legacy)، 8 مركبات، 9 بيئية؛ خرائط embedded PBR بدرجة Base Color 1024 وRoughness/Normal 512؛ أبعاد موجبة بالمتر؛ Contact Sheets وphone-only package أُنشئت. التحقق الرقمي لا يساوي اعتماداً فنياً.
- **المراجعة البصرية:** Contact Sheets للمباني أظهرت أن عدداً كبيراً ما زال block-dominant/box-like رغم إضافة تفاصيل الواجهة. وحدات Sentinel/Vanguard/Bulwark/Aegis/Skyguard متقاربة في silhouette الأساسي، بينما بيئة الطريق/الماء/المدرجات وحدات وظيفية مسطحة بطبيعتها وبعض العناصر تحتاج بنية أكبر. لذلك لم يُعتمد Q2 بصرياً كنسخة APK نهائية.
- **المهارات المقروءة والمطبقة كإرشاد:** `frontline-blender-asset-production`، `gamedev-procedural-modeling` (Apache-2.0؛ وحدات قابلة للمعايرة مع عدم استخدام procedural كبديل عن hero silhouette)، `gamedev-texture-authoring` (Apache-2.0؛ roughness/normal/texel density حسب المادة)، `gamedev-art-direction` (Apache-2.0؛ cohesion/silhouette/palette)، `gamedev-performance` (حدود تفاصيل/ذاكرة/LOD وضرورة القياس). لم تُثبّت حزمة Blender خارجية إضافية؛ لم تُشغل سكربتات المرشحين الخارجية.
- **Q3 source pass:** commit `cf6d58e7642df931b0841ea5815bc43d7bceca76` يضيف تكوينات مبانٍ role-specific لهياكل truss وcatwalk وpipe-rack، وتمييزاً للمركبات بحسب الدور، وتحسين بنية الجسر/الحاجز، ولوحة ألوان neutral graphite/steel/concrete/off-white مع amber accents وانعكاسات roughness/metallic مميزة.
- **Q3 validator:** commit `bdb5bbf93c307d86a00b7c2fcd95bebfc8f49c87` يجعل القبول يشترط `quality_pass_version=3.0` مع إبقاء فحوص GLB/PBR/الأبعاد 1024/512/512.
- **تشغيل Q3:** run `52803793894` بدأ مع generator commit، ثم run `52803826562` بدأ بعد تحديث validator؛ راجع آخر حالة قبل أي إعادة تشغيل ولا تفترض أن أي منهما نجح حتى انتهاء جميع المراحل.
- **ما لم يحدث:** لم تُنشأ بعد حزمة Q3 ولا APK Q3؛ لا تستخدم Artifact Q2 كنسخة نهائية. يبقى APK هو نفس AndroidPreview Three.js/WebView القائم مع اختيار/تدوير/تقريب/تحريك، وليس Unreal game APK.
- **بوابة القبول التالية:** نجاح Q3 للـ64، مراجعة صور Q3 وقبل/بعد، فحص عدم التداخل/الأجزاء الطافية، ثم إعداد حزمة الهاتف من Q3 فقط، ثم بناء APK واختباره على Android.


## KB-044 — جلسة رسمية لمناقشة ميزات اللعبة واعتمادها مع المستخدم
- **التاريخ:** 2026-12-30.
- **سؤال المستخدم:** هل توجد مرحلة نناقش فيها الميزات الجديدة قبل تنفيذها؟
- **نتيجة التدقيق:** كانت وثائق التصميم تتضمن قائمة اقتراحات P0–P3 وإضافات FRONTLINE أصلية، كما تضمنت الخطة دورة تطوير لكل ميزة، لكنها لم تنص بوضوح على جلسة مستقلة يقود فيها المساعد نقاشاً مع المستخدم ويأخذ قراره قبل إدخال الميزات الجديدة.
- **الإجراء:** أضيفت المرحلة 3.5 إلى roadmap v1.8، وأضيف القسم 13.2 إلى FRONTLINE_PLAYER_EXPERIENCE_AND_POLISH_SPEC_AR.md.
- **موعدها:** بعد تسليم APK المعرض ومراجعة المستخدم للمجسمات؛ وتُستكمل/تُراجع بعد أول مباراة RTS قابلة للعب عندما يمكن الحكم على أنظمة اللعب فعلياً.
- **طريقة العمل:** المساعد يعرض أفكاراً جديدة ويشرح تجربة اللاعب والفائدة والعيوب والتكلفة والأثر على Offline والحفظ واللمس والـAI والاقتصاد وأداء Android. المستخدم يقرر اعتماد/تعديل/تأجيل/رفض كل فكرة.
- **الاعتماد:** أفكار P0–P3 الحالية بنك أفكار، وليست موافقة مسبقة على تنفيذ كل شيء. لا تدخل ميزة كبيرة جديدة إلى التطوير دون قرار موثق من المستخدم وFeature Brief ومعيار قبول.
- **ما لم يحدث بعد:** لم تُعقد جلسة الميزات بعد، ولم يُعتمد نطاق جديد؛ أُضيفت آلية الجلسة فقط إلى الخطة.


## KB-045 — Q3 generated successfully; visual review and Android preview integration
- **التاريخ:** 2026-12-30.
- **Q3 run:** 52803826562، job 163448017277، commit `bdb5bbf93c307d86a00b7c2fcd95bebfc8f49c87`، result Success.
- **Artifacts:** phone preview package `frontline-phone-asset-preview-kit` = 18267390362 (779,674,784 bytes); visual review = 18266219106; source Blender/GLB = 18266162526 (2,183,526,109 bytes).
- **Verified manifest:** 64 assets: 47 building entries (46 canonical + Bastion legacy), 8 vehicles, 9 environment. Every entry reports `quality_pass_version=3.0`, Base Color 1024, Roughness 512, Normal 512, positive metre dimensions; visual-review artifact contains contact sheets and manifest.
- **Visual review of Q3 contact sheets:** architectural trusses/catwalks/pipe racks added and more structure is visible than Q2. However many buildings still share a rectangular dark core surrounded by a repeated steel frame, so silhouettes remain too similar for final acceptance. Refinery/foundry/cooling/radial facilities are more distinctive but many generic facilities need bespoke primary masses and varied structural rhythm. Vehicle sheet shows utility Surveyor/Engineer and Wraith separated, but Sentinel/Bulwark/Aegis/Vanguard/Skyguard remain visually similar tracked platforms; role identity needs stronger geometry beyond roof modules. Environment: BridgeSpan gains bracing; runway/apron/road/water are intentionally flat functional surfaces; IndustrialBarrier and RockyCover need stronger scale/material/form treatment.
- **Material read:** Q3 thumbnails still read predominantly dark graphite/teal. The intended graphite/neutral steel/light concrete/off-white hierarchy and local amber accents needs more deliberate assignment of large cladding areas and material/lighting review. AndroidPreview lighting/background is inspection-only; final color acceptance remains in Unreal.
- **Decision:** Q3 is technically successful and suitable as a user review candidate, but it is not the final art approval. Produce a clearly versioned Q3 review APK using the existing AndroidPreview viewer, then collect user's per-asset feedback and schedule a focused Q4/bespoke redesign pass. Do not describe the assets as equal to the supplied reference images yet.
- **AndroidPreview integration:** workflow `.github/workflows/frontline-android-asset-preview.yml` updated in commit `6bac729da1f8249b00badb58188da76616e4ed79` to default source run 52803826562 and require `quality_pass_version=3.0`, exact PBR tiers and dimensions. Android app Gradle version changed to `versionCode 3`, `versionName 1.2.0-q3` in commit `8a25c0a2e9d8b835a80ab49f62974cd2c67bac68`.
- **Source-validation run:** 52815445436 / job 163487566583 completed Success. It downloaded the Q3 phone package, validated all 64 model files and 64 preview images plus manifest category counts and exact Q3/PBR/dimension metadata, then built the offline Three.js viewer bundle successfully. The build-android-preview job was skipped because a push event does not satisfy manual dispatch confirmations.
- **What remains:** no Q3 APK has been produced yet. User must manually dispatch the Android preview workflow and personally confirm SDK license review/acceptance (with guardian where required) and that output is a standalone asset viewer, not the Unreal game. After dispatch, verify APK zip, package ID, 64 GLBs + 64 previews, SHA256, then user device test.
- **Visual review files:** contact sheets are available as `contact-sheet-buildings.png`, `contact-sheet-vehicles.png`, and `contact-sheet-environment.png` in run 52803826562 artifact 18266219106.


## KB-046 — Q3 Android 3D Preview APK built and uploaded successfully
- **التاريخ:** 2026-12-30.
- **Workflow run:** `52815876942` (run #10, workflow_dispatch), job `163489036444`, conclusion Success.
- **Source Q3 package:** run `52803826562`, artifact `frontline-phone-asset-preview-kit` ID `18267390362`.
- **APK artifact:** `FRONTLINE-Android-3D-Preview-64`, artifact ID `18268331948`, artifact ZIP size `781600497` bytes, SHA-256 `1458f201f3ed07de2eae5dfc6c9512b3adbb86de3fef94f689de8a67bfebd46b`, retention until 2027-01-13.
- **APK properties confirmed by build log:** `BUILD SUCCESSFUL`; package `com.frontline.visualpreview`; versionCode 3; versionName `1.2.0-q3-preview`; compile/target SDK 35; APK file size `781613507` bytes; ZIP integrity passed; archive contains 64 GLB models and 64 PNG previews; catalog count 64 = 47 building entries (46 canonical + 1 legacy), 8 vehicles, 9 environment; `FRONTLINE_ANDROID_APK_VERIFY=PASS`; `FRONTLINE_ANDROID_3D_PREVIEW_APK=PASS`.
- **Viewer:** same existing `AndroidPreview/` application (Android WebView + Three.js), not a different viewer or the Unreal game. Catalog includes local GLBs, Arabic metadata, search/filter, select model, orbit/zoom/pan/reset controls.
- **Download entry:** GitHub Actions run page `https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52815876942`; artifact is shown under `FRONTLINE-Android-3D-Preview-64`. Browser route: `https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52815876942/artifacts/18268331948`.
- **Important size note:** APK is approximately 782 MB because all 64 GLBs, embedded PBR maps and previews are bundled offline. It is an inspection build, not the production game. For downloading, user should ensure enough device storage and preferably use a reliable Wi-Fi connection.
- **What remains:** install the APK on a physical Android device and verify first launch, Arabic catalog, category filters, search, one-at-a-time GLB loading, rotate/pinch zoom/pan/reset across all 64 models, memory stability and no crash. User visual feedback is still required; no asset is finally art-approved from the APK build alone.
- **Next:** obtain user device test and per-asset notes; create/extend VISUAL issue log; schedule focused Q4/bespoke redesign for box-dominant buildings and visually similar vehicles; keep formal feature discussion stage 3.5 after review.


## KB-038 — Q3 contact-sheet review: preliminary visual differentiation findings
- **التاريخ:** 2026-12-30.
- **المصدر:** Artifact مراجعة Q3 رقم `18266219106`، ويحتوي `contact-sheet-buildings.png` و`contact-sheet-vehicles.png` و`contact-sheet-environment.png` و`asset-manifest.json`.
- **نطاق الدليل:** 64 أصلاً: 47 مبنى (46 أساسياً + Bastion legacy)، و8 وحدات/مركبات، و9 عناصر بيئية. هذه مراجعة Contact Sheets من زاوية واحدة وحجم مصغر؛ لا تُعد فحصاً فردياً كاملاً للنماذج ولا بديلاً عن اختبار APK على هاتف فعلي.
- **المباني — ملاحظة أولية:** توجد أشكال مميزة بالفعل، منها أبراج ومصفوفات استشعار وصوامع/منشآت أسطوانية ومنشآت ذات حلقات أو قباب. مع ذلك، يظهر في مجموعة واسعة من المباني تكرار بصري لقلب مستطيل داكن منخفض فوق قاعدة/منصة، محاط بإطار معدني مكشوف أو وحدات خدمات سطحية. يلزم في المراجعة الفردية فحص silhouette من الجهات الأربع وتحديد المباني التي تحتاج إعادة تكوين معماري، لا مجرد إضافة قطع صغيرة.
- **المركبات — ملاحظة أولية:** Aegis وBulwark وSentinel وSkyguard وVanguard تتقارب في silhouette العام: هيكل مدرع منخفض عريض مع أجزاء علوية مركبة. يلزم تمييز وظيفي واضح في عرض الهيكل، ارتفاعه، توزيع الكتل، وأنظمة السطح، لا الاكتفاء بتبديل قطعة السطح أو اللون. Engineer وSurveyor يظهران كفئة مركبات خدمة، بينما Wraith يملك silhouette جويّاً منفصلاً.
- **البيئة — ملاحظة أولية:** BridgeSpan وAirTrafficControlTower أكثر وضوحاً كبنى ثلاثية الأبعاد في الصورة العامة. AirfieldApron وAirfieldRunway وRoadStraight وWaterSurface عناصر سطحية وظيفية بطبيعتها ويجب تقييمها ضمن مشهد مركب مع علامات/حواف/وصلات مناسبة؛ IndustrialBarrier يبدو رفيعاً، وRockyCover يحتاج مراجعة مقياس وتكوين عند التكبير.
- **حدود الحكم:** contact sheets لا تكفي للحكم على الخامات من جميع الزوايا، أو التداخلات والـpivot، أو دقة السطوح داخل الهاتف، أو قراءة الأصل في كاميرا RTS. وجود خرائط PBR في manifest لا يثبت وحده صحة مظهرها.
- **الخطوة التالية:** بعد تثبيت APK Q3 وتشغيله على Android، نراجع الأصول فردياً بالتدوير والتقريب، ونحوّل ملاحظات المستخدم إلى VISUAL IDs مع المتوقع/المشاهد والأولوية ومعيار القبول. لا يبدأ Q4 redesign قبل تسجيل الملاحظات واعتماد اتجاه المعالجة.
- **الحالة:** Preliminary desk review complete; device review and user acceptance pending.
