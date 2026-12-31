# FRONTLINE — استيراد الأصول محلياً على Windows

**الهدف:** استيراد 64 أصلاً أصلياً إلى Unreal Engine 5.9 على اللابتوب من دون الاعتماد على GitHub runner لترجمة المحرك.

## لماذا يظهر المشهد فارغاً؟

إعدادات المشروع الحالية تبدأ من خريطة Unreal الافتراضية /Engine/Maps/Entry. مجلد Unreal/Content في مستودع الكود لا يحتوي بعد على أصول اللعبة المستوردة. ساحة المباراة نفسها ينشئها AFrontlineGameMode بعد اختيار العملية من شاشة Deploy؛ لذلك منظر الـViewport الأخضر قبل تشغيل PIE لا يعني أن أنظمة المباراة غير موجودة.

لا تضف Plane أو مكعبات يدوياً. استيراد الأصول أدناه هو أول خطوة محتوى محلية.

## الحزمة المناسبة

استخدم Artifact **frontline-phone-asset-preview-kit** من التشغيل:

https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52776039363

حجم الحزمة 206,044,893 بايت. تحتوي 64 نموذج GLB و64 صورة PNG وفهرس preview-manifest.json. لا تحتوي ملفات Blender .blend، وهي غير مطلوبة لاستيراد المجسمات إلى Unreal.

هذه الحزمة أخف من Artifact المصدر الكامل، وهي كافية لإنتاج Static Meshes وخاماتها من GLB. لا تستخدم حزمة Q4 الخاصة بعارض الوحدات الـ24؛ فهي ليست حزمة أصول لعبة FRONTLINE.

## ما الذي تغير في المستورد؟

ملف Unreal/BuildScripts/import_frontline_glb_assets.py يدعم الآن الصيغتين:
- asset-manifest.json مع الحقل file.
- preview-manifest.json مع الحقل glb.

قبل لمس Unreal، يتحقق من 64 سجل بالضبط: 47 مبنى، 8 وحدات، و9 عناصر بيئية، ويتأكد من وجود كل GLB وPNG. ثم يستورد النماذج إلى:
- /Game/FRONTLINE/Buildings
- /Game/FRONTLINE/Vehicles
- /Game/FRONTLINE/Environment
- /Game/FRONTLINE/Previews

## خطوات التشغيل على اللابتوب

1. نزّل Artifact المذكور من تبويب Artifacts في صفحة تشغيل GitHub، ثم فك ضغطه في مجلد ثابت، مثلاً C:\FRONTLINE\Assets\. يجب أن يظهر preview-manifest.json مباشرة داخل هذا المجلد، لا داخل مجلد فرعي إضافي.
2. احفظ عملك وأغلق Unreal Editor؛ السكربت يتأكد من عدم وجود محرر مفتوح كي لا تتعارض عمليتا Unreal على المشروع.
3. افتح PowerShell في جذر المستودع unreal-engine- وشغّل:

    powershell -ExecutionPolicy Bypass -File .\Unreal\BuildScripts\Import-FrontlineAssets.ps1 -AssetRoot "C:\FRONTLINE\Assets"

إذا كان UE 5.9 مثبتاً في مكان غير افتراضي، أضف الوسيط:

    -EngineRoot "D:\Epic Games\UE_5.9"

4. عند النجاح ستظهر FRONTLINE_LOCAL_IMPORT=PASS، وسيكون المحتوى ضمن Unreal\Content\FRONTLINE. السجلات في Unreal\Saved\Logs\FrontlineLocalAssetImport-console.log وFrontlineLocalAssetImport.log.

## حدود هذه الخطوة

هذا الاستيراد محلي على اللابتوب؛ لا يشغّل ترجمة C++ ولا يطبخ APK ولا يثبت جاهزية الرسوم داخل كاميرا RTS. بعد الاستيراد نترجم هدف FRONTLINEEditor Win64 Development، نفتح المشروع، ونراجع المجسمات من كاميرا اللعب ثم نربط كل أصل بوظيفته والـcollision والـLODs. لا نعلن نجاح أي بوابة قبل ظهور نتيجتها الفعلية.
