# FRONTLINE — المرحلة الأولى: إنتاج مجسمات المباني الـ46

**تاريخ البدء:** 30 كانون الأول 2026  
**الفرع:** `feature/air-domain-wraith-flight`  
**المرجع:** `docs/FRONTLINE_FINAL_EXECUTION_PLAN_AR.md`  
**الحالة:** بدأت — أُضيفت وصفات Blender للـ36 نموذجاً الرسمي الناقص، واجتاز Source Contract؛ توليد الحزمة والتحقق الفني ما زالا قيد التنفيذ.  
**الأداة الأساسية:** Blender عبر مولّد Python يعمل في GitHub Actions، مع حفظ ملفات .blend الأصلية.

## 1. هدف المرحلة

إنشاء مكتبة فنية كاملة تضم 46 مبنى أصلياً قابلاً للبناء في FRONTLINE. لا تُحسب النماذج المتشابهة أو نسخ الألوان على أنها أنواع مختلفة. يجب أن يقرأ اللاعب وظيفة كل مبنى من شكله العام، حجمه، مدخله، أجزاء الخدمة، وعلاماته الوظيفية من كاميرا RTS.

## 2. الحالة عند بدء المرحلة

- أحدث حزمة مُتحقق منها تحتوي 28 أصلاً إجمالاً: 11 مبنى فنياً، 8 وحدات/مركبات، و9 بيئات.
- من نماذج المباني الـ11، توجد عشرة أسماء مطابقة لسجل الأنواع الرسمي الـ46: CommandHub، Workshop، Generator، Extractor، RelayBeacon، ResearchLab، Hangar، Warehouse، TradeExchange، StrategicSystemsComplex.
- تسعة من الأسماء الرسمية السابقة لها مراجع Mesh في C++ حالياً؛ StrategicSystemsComplex له نموذج فني لكنه لم يُربط بعد.
- النموذج الحادي عشر Bastion موجود فنياً ومربوط في C++، لكنه غير مدرج بالاسم في سجل الأنواع الرسمي الـ46. نحافظ على الأصل ولا نحذفه؛ ويُحسم تصنيفه قبل اعتماد القائمة النهائية.
- نتيجة ذلك: توجد حالياً عشرة نماذج رسمية من أصل 46، وتبقى 36 هوية مبنى رسمية لإنتاج نماذجها. Bastion يُعامل كأصل قائم خارج العدّ الرسمي مؤقتاً حتى يُحسم التعارض.
- أُضيفت وصفات توليد أولية لهذه الأسماء الـ36 إلى `tools/blender/generate_frontline_assets.py`. هذا يعني أن المولّد أصبح يصف الأشكال، لكنه لا يعني أن ملفات GLB الناتجة اجتازت بعد الفحص.
- Source Contract: نجح في run [52757193494](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52757193494) على commit `5ba3390083708d3b5f3458b32e350145758ca825`.
- Blender generation run [52756988749](https://github.com/kaseerabdkaseer-create/unreal-engine-/actions/runs/52756988749) بدأ؛ آخر فحص أظهر أن التوليد قيد التشغيل ولم تبدأ بعد بوابات التحقق والرفع.

## 3. النماذج الـ36 التي ما زالت مطلوبة

### المباني المشتركة — 6
1. OperationsCenter
2. Refinery
3. ResourceSilo
4. AirfieldControlTower
5. RepairDepot
6. ForwardOutpost

### العقيدة الصناعية — 10
7. HeavyFabricator
8. PrecisionAssemblyHall
9. MaterialsFoundry
10. PowerSubstation
11. GridControlPlant
12. ReinforcedWarehouse
13. AutomatedServiceWorks
14. InfrastructureBureau
15. HeavyTransportDepot
16. IndustrialResearchAnnex

### عقيدة الإمداد السريع — 10
17. DispatchCenter
18. ForwardSupplyDepot
19. TransitHub
20. MobileWorkshopStation
21. CargoTerminal
22. RouteCoordinationCenter
23. FieldEngineeringBase
24. SupplyRelayStation
25. ExpansionCommandPost
26. LogisticsPlanningOffice

### عقيدة الإشارة والبحث — 10
27. AdvancedResearchCenter
28. DataCenter
29. SensorArray
30. CommunicationsAmplifier
31. SimulationCenter
32. MaterialsLab
33. SignalAnalysisLab
34. RemoteSurveyStation
35. ExperimentalSystemsLab
36. CommandArchive

## 4. ملفات التسليم لكل مبنى

- `.blend`: مشروع Blender أصلي وقابل للتحرير، يحتفظ بأجزاء النموذج قبل دمج نسخة التشغيل.
- `.glb`: نسخة تبادل ثنائية جاهزة لخط استيراد Unreal.
- `.png`: صورة معاينة مستقلة للمبنى.
- PBR: Base Color وRoughness وNormal متضمنة في GLB، مع تسجيل عدد المواد ودقة الخرائط.
- Manifest: الاسم، الفئة، الوصف، مسارات الملفات، عدد الرؤوس والمثلثات، دقة الخامات وبيانات التحقق.

## 5. معيار الشكل في هذه المرحلة

هذه دفعة أولى كاملة وقابلة للمعاينة، وليست الادعاء أن كل أصل وصل إلى Hero/AAA النهائي. لكن لا نقبل شكلاً عاماً مكرراً: لكل مبنى silhouette مختلف، وملامح وظيفية واضحة مثل خزانات أو قباب أو أبراج اتصال أو بوابات تحميل أو أذرع خدمة أو شاشات أو وحدات تبريد بحسب الوظيفة. يجب ألا تعتمد قراءة المبنى على تغيير اللون فقط.

## 6. ترتيب الإنتاج

1. اعتماد أسماء الـ46 وحل تضارب Bastion في سجل المحتوى.
2. إنتاج النماذج الستة المشتركة الناقصة.
3. إنتاج مباني العقيدة الصناعية العشرة.
4. إنتاج مباني عقيدة الإمداد السريع العشرة.
5. إنتاج مباني عقيدة الإشارة والبحث العشرة.
6. توليد صور Contact Sheet بحسب الفئة وإجراء فحص بصري للأشكال المتشابهة.
7. فحص GLB والمواد والخامات والهندسة ووجود ملفات BLEND/PNG لكل اسم.
8. تثبيت Artifact موحد للحزمة، ثم تسليمها إلى المرحلة الثانية لاستيراد Unreal وربط C++.

## 7. بوابة قبول المرحلة الأولى

لا تُغلق المرحلة إلا عند تحقق جميع الآتي:
- 46 مبنى مطابقاً للسجل الرسمي، لكل منها GLB وBLEND وPNG.
- عدم وجود أسماء مفقودة أو مكررة.
- ملفات GLB صحيحة ببنية glTF 2.0 وبمواد وخامات مضمّنة.
- Base Color وRoughness وNormal موثقة وموجودة لكل أصل.
- ميزانية هندسية معقولة للهاتف، مع تقرير للمباني مرتفعة التكلفة.
- Contact Sheet يتيح المقارنة بين المباني من زاوية متقاربة.
- نجاح Workflow التوليد والتحقق، وتحديد Artifact النهائي بالاسم والحجم وSHA-256.

## 8. الأعمال اللاحقة — ليست جزءاً من إغلاق هذه المرحلة

- استيراد المجسمات داخل Unreal وحفظ UAssets.
- إضافة الأنواع ومسارات Mesh ووصفات البناء إلى C++.
- ترجمة FRONTLINEEditor.
- إنشاء APK معاينة للمباني.
- تدقيق الأخطاء والدقة والخامات والألوان والإضاءة والواجهات والأيقونات بعد رؤية APK؛ هذه المرحلة مستقلة ومفصلة في الخطة النهائية.
