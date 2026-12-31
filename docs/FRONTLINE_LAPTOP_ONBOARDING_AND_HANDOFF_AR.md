# FRONTLINE — دليل الانتقال إلى اللابتوب والتطوير المحلي

**الحالة:** دليل جاهز للتنفيذ بعد اكتمال تنزيل Unreal Engine؛ لا حاجة لتنفيذ الخطوات الآن.  
**المحرك:** Unreal Engine 5.9 / C++  
**المستودع:** kaseerabdkaseer-create/unreal-engine-

## 1. قرار بيئة العمل

اللابتوب القوي هو محطة التطوير المحلية الأساسية، وليس جهازاً لتصدير APK مرة واحدة. سنستخدمه فعلياً لتطوير Unreal وC++ وBlueprints، وBlender، واستيراد الأصول، وبناء العالم، وتحسين الرسومات والفيزياء والمحاكاة والاقتصاد والذكاء الاصطناعي، ثم قياس الأداء وتجهيز Android.

GitHub يبقى النسخة المرجعية المتزامنة. الهاتف لمتابعة الفروع والـCommits والـWorkflows والمراجعة السريعة. لا توجد نسخة وحيدة من الكود على اللابتوب. لا نحتاج فحص مواصفات الجهاز قبل انتهاء تثبيت Unreal.

## 2. فروع المشروع

- **فرع اللعبة:** feature/air-domain-wraith-flight. نفتح منه Unreal/FRONTLINE.uproject ونترجم C++ ونختبر أنظمة اللعبة. PR #3 يبقى مفتوحاً وغير مدمج تلقائياً.
- **فرع الفن:** feature/frontline-asset-art-q4. يحتوي Blender Modeler ودفعات الفن الحالية. لا تُدمج دراسات Q4 غير المعتمدة بصرياً في محتوى اللعبة.
- بعد اعتماد دفعة الفن، ننقلها بعملية مراجعة موثقة، ونحدّث المستورد والـmanifest والاختبارات وأعداد الأصول معاً.
- لا ننسخ مجلدات Saved أو Intermediate أو Binaries من فرع إلى آخر، ولا نبدل الفروع مع وجود تغييرات غير محفوظة.

## 3. الأدوات المتوافقة

### Unreal Engine

- ملف Unreal/FRONTLINE.uproject يحدد EngineAssociation = 5.9.
- نستخدم Unreal Engine 5.9 المثبت من Epic Games Launcher أولاً؛ لا نبني نسخة Engine Source مخصصة ولا نغير إصدار المحرك أثناء التأسيس.
- مسار المشروع داخل المستودع هو Unreal/FRONTLINE.uproject.

### Visual Studio وC++

وفق صفحة توافق Epic لـUE 5.9:
- Visual Studio 2022 إصدار 17.14 أو أحدث، أو Visual Studio 2026 إصدار 18.0 أو أحدث.
- MSVC 14.44.35211 على الأقل؛ الموصى به 14.50.35723 أو أحدث، مع ملاحظة أن MSVC 14.51 غير مدعوم في جدول التوافق الحالي.
- Windows SDK 10.0.22621.0 على الأقل، و10.0.26100 أو أحدث موصى به.
- فعّل مكونات C++ Desktop/Game Development وMSVC وWindows SDK وملفات .NET اللازمة للإصدار المختار.
- نطابق المكونات مع وثائق UE 5.9، ولا نثبت إصدارات متضاربة بالتخمين.

### Android

إعداد Android الذي يستخدمه Workflow الحالي للمشروع:
- Android SDK Platform 36.
- Android NDK 27.2.12479018 (سلسلة r27c).
- Android Build-tools 36.0.0.
- CMake 3.22.1.
- Java 21.

هذه المجموعة مذكورة في .github/workflows/frontline-android-build.yml. لا نخلطها بإصدارات NDK أو Build-tools قديمة من تجارب سابقة. يمكننا مراجعة SDK عبر Turnkey في Unreal، أو ضبط المسارات يدوياً وفق نفس الإصدارات إذا كان على الجهاز تثبيت Android سابق. لا نحذف SDK موجوداً ولا نغيّر متغيرات البيئة قبل معرفة وضعه.

## 4. أول انتقال عملي

بعد اكتمال تنزيل Unreal وتثبيته:

1. افتح PowerShell في المجلد الذي اخترته لحفظ المشاريع.
2. استنسخ المستودع كاملاً:

~~~powershell
git clone https://github.com/kaseerabdkaseer-create/unreal-engine-.git
cd unreal-engine-
git fetch origin --prune
git switch feature/air-domain-wraith-flight
git status --short --branch
~~~

3. تأكد أن الفرع الظاهر هو feature/air-domain-wraith-flight وأن شجرة العمل نظيفة.
4. افتح Unreal/FRONTLINE.uproject باستخدام Unreal Engine 5.9. إذا طلب المحرك تحويل المشروع أو ترقية تنسيقات، لا توافق على تحويل شامل قبل مراجعة النسخة والـdiff؛ خذ نسخة Git نظيفة أولاً.
5. انتظر إكمال Shader/Derived Data لأول تشغيل. لا ترفع مجلدات البناء المؤقتة إلى Git.
6. لا تستورد ملفات GLB أو محتوى Q4 يدوياً الآن. المستورد والـWorkflows ما زالا يحتاجان مواءمة من حزمة قديمة 27 إلى النطاق الحالي 64، فيما نماذج Q4 ما زالت قيد الاعتماد.

## 5. أول بوابة C++ محلية

يوجد سكربت تحقق للمحرر:

~~~powershell
powershell -ExecutionPolicy Bypass -File .\Unreal\BuildScripts\Verify-Phase6.ps1
~~~

إذا كان المحرك في مسار غير قياسي، مرر -EngineRoot أو اضبط UE_5_9_ROOT. هذا السكربت يترجم هدف FRONTLINEEditor Win64 Development؛ ولا يطبخ APK ولا يثبت أن المباراة تعمل.

قبل اعتماد أول ترجمة، نعالج أخطاء C++ الستة التي ظهرت في سجل البناء الفعلي السابق، ثم نعيد ترجمة المحرر. تشمل: اسم حقل footprint، قيمة Touch enum غير المدعومة، موضع ثابت أبحاث غير صحيح، متغير استعادة وحدة غير معرّف، نوع Subsystem غير صحيح، ومتغير محلي يسبب تحذير shadow مع اعتباره خطأ. يجب إصلاح كل حالة من معناها الصحيح ومراجعة السياق، لا تنفيذ استبدال آلي أعمى.

بعد نجاح المحرر: نختبر فتح المشروع دون Crash، ثم GameMode/PlayerController/Subsystems، وحركة وحدة أرضية ووحدة جوية، وبناء مبنى، وجمع مورد، ومباراة قصيرة داخل Editor. نسجل إصدار البناء والـCommit ونتائج الاختبارات.

## 6. ترتيب تطوير الأنظمة على اللابتوب

1. **استقرار المصدر والمحرر:** C++ compile، تحميل المشروع، إصلاح الأخطاء، ثم smoke test.
2. **استيراد الفن المعتمد:** إغلاق دفعة المباني والمركبات والبيئة، ثم ضبط GLB/PBR/pivots/scales/materials/LODs/collision وإثبات أن المستورد يدعم العدد الحالي.
3. **العالم والخرائط:** Landscape وطرق وجسور وماء وعوائق وموارد وRelay lanes، مع اختبار قابلية اللعب للممرات.
4. **الفيزياء والمحاكاة:** استخدم docs/FRONTLINE_PHASE_7_PHYSICS_SIMULATION_AR.md وخريطة اختبار مستقلة؛ عالج ملفات التصادم، Sweeps للأرض والجو، التسارع والتباطؤ، التجمع، الأسطح، مواقع الهبوط والحفظ/التحميل. لا تستخدم محاكاة أجسام صلبة كاملة لكل وحدة RTS.
5. **الاقتصاد:** اختبر Credits/Alloy/Energy والإنتاج والتخزين واللوجستيات والإمداد والأسعار ومصادر الموارد، ثم سيناريوهات توازن قصيرة ومتوسطة وطويلة.
6. **AI والعمليات:** Behavior Trees/StateTree عند الحاجة، منطق الخصم والاقتصاد والقرار والضباب والأهداف، ثم اختبار عمليات كاملة.
7. **الواجهة واللمس:** واجهة landscape، تحديد وأوامر وأزرار كبيرة، RTL/LTR، القوائم والتعليمات والنتائج.
8. **التحسين والتسليم:** Unreal Insights وStat Commands وقياس الذاكرة والرسم وCPU/GPU، ثم Android Development APK لشريحة لعب مكتملة، وبعدها الاختبار النهائي وShipping.

## 7. Skills — جزء إلزامي من سير العمل

اقرأ AGENTS.md أولاً، ثم docs/GAME_PRODUCTION_SKILLS_REGISTRY.md، وبعدهما أصغر مجموعة من المهارات التي تطابق المهمة. لا تفتح كل الملفات في كل مرة، ولا تستخدم Skill دون التحقق من توافقه مع UE 5.9 وWindows وAndroid.

- C++: unreal-cpp-gameplay.
- Blueprints: unreal-blueprints.
- الإدخال: unreal-enhanced-input + frontline-rts-controls + frontline-mobile-ui-ux.
- AI: unreal-behavior-trees + frontline-tactical-ai.
- الفن: blender-modeler + frontline-blender-asset-production + frontline-world-art + gamedev-art-direction + gamedev-procedural-modeling.
- الخرائط: frontline-terrain-worldbuilding + frontline-world-art.
- المؤثرات: unreal-niagara + gamedev-performance.
- التوازن والاقتصاد: game-systems-design + game-balance.
- التغليف والجودة: unreal-packaging + frontline-game-quality + frontline-localization.

نستخدم المهارات المحلية الموجودة في المستودع، ونتحقق من الرخصة والمصدر والاعتماديات والسكربتات قبل إدخال أي Skill خارجي. لا نضيف خدمات مدفوعة أو API أو Plugins دون موافقة صريحة.

## 8. قواعد Git والمزامنة

- قبل كل جلسة: git status --short --branch وgit pull --ff-only بعد التأكد من الفرع.
- بعد كل وحدة عمل مستقرة: اختبارات مناسبة، git diff --check، Commit برسالة واضحة، ثم Push للفرع نفسه.
- لا تستخدم git push --force ولا تدمج main أو PR #3 تلقائياً.
- لا ترفع Binaries أو Intermediate أو Saved أو DerivedDataCache أو ملفات الحلول المولدة.
- لا ترفع ملفات Blender أو GLB ضخمة إلى مستودع الكود دون قرار تخزين موثق؛ ملفات المراجعة المؤقتة تحفظ في Artifacts المناسبة، ومصادر الفن تبقى منظمة في فرع الفن.
- يجب أن يكون كل تغيير موجوداً على GitHub قبل إنهاء جلسة التطوير حتى نتابع التقدم من الهاتف.

## 9. ما لا نعدّه نجاحاً

فتح المحرر ليس ترجمة ناجحة. ترجمة Editor ليست APK. وجود GLB ليس Unreal Import. نجاح Import لا يثبت أن التصادم أو LOD أو الكاميرا أو الخامات مناسبة. إنشاء APK لا يثبت التشغيل على هاتف حقيقي. لا نقبل لعبة قبل مباراة كاملة، ثم حفظ، وإغلاق التطبيق، وإعادة فتحه، واستعادة الحالة نفسها.

## 10. المراجع

- Unreal project: Unreal/FRONTLINE.uproject.
- Build script: Unreal/BuildScripts/Verify-Phase6.ps1.
- Android workflow: .github/workflows/frontline-android-build.yml.
- Physics plan: docs/FRONTLINE_PHASE_7_PHYSICS_SIMULATION_AR.md.
- Skill registry: docs/GAME_PRODUCTION_SKILLS_REGISTRY.md.
- Epic UE 5.9 Visual Studio compatibility: https://dev.epicgames.com/documentation/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine?application_version=5.9
- Epic UE 5.9 Android requirements and release notes: https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes?application_version=5.9
