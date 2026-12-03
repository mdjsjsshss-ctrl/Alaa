# BLACK JOHN R10 — سجل التطوير والتنفيذ (Implementation Log)

> المرجع المجمّد: R9.1 — sha256 `4f2c90de48552e3b905ef721e16fe8bbcccf17bb8d2164fee1d92438082166e8` (tag `r9.1-baseline`).
> الإصدار الجديد: `BLACK_JOHN_R10_MULTI_LANE.pine` — 1,483 سطرًا، مُشتق جراحيًا من المرجع، وكل تعديل موسوم `R10.x:` في المصدر.

## خريطة البنود: التحليل ← التخطيط ← التنفيذ

| البند | ما كان مطلوبًا | ما نُفّذ فعليًا | الدليل |
|---|---|---|---|
| **R10.0** تجميد المرجع | حفظ R9.1 بلا تعديل + SHA-256 + سجل مرجعي | نسخة بايت-مطابقة + Manifest + سجل مصنّف بثلاث طبقات جودة + tag | `archive/indicators/*`، tag `r9.1-baseline` |
| **R10.1** جودة البيانات (BJ-008/009) | فصل Source/Unit/Time/Freshness | OI: `DIRECT_VERIFIED` أصبح غير قابل للوصول (إعلان ≠ تحقق) + `oiUnitRisk` لـ USD_NOTIONAL؛ FR/LSR تنتقل إلى `STALE` خارج نافذة الاستخدام؛ `frAgeMin/lsrAgeMin` محسوبة ومعلنة؛ JSON v2 يحمل كتلة `evidence` كاملة | أسطر 261–269، 308–311، 336–346، 1419+ |
| **R10.2** ذاكرة Epoch (BJ-002) | فصل CampaignAnchor / ActiveEpochAnchor / PendingPulseAnchor / ArchivedEpochAnchor | `epochPre/epochLow` أصبحا ActiveEpochAnchor يُؤرشفان عند التبريد إلى `archPre/archLow`؛ `retained` يُقاس على المراسي النشطة فقط؛ رسم المراسي المؤرشفة كسياق ذاكرة؛ اختبار التراجع T1 ناجح | أسطر 525–532، 776–786، 805–810 |
| **R10.3** دورة حياة السقوف (BJ-006) | حالات ACTIVE/CROSSED_UNCONFIRMED/ACCEPTED/FAILED/CONSUMED/SUPERSEDED/EXPIRED | enum `BJCapState` + آلة حالة كاملة: العبور بلا تنفيذ مؤهل يعلن `CROSSED_UNCONFIRMED`، والسقف المتباعد يتقاعد `FAILED`، والاستهلاك والقبول والانقضاء موسومة | أسطر 69–78، 589–592، 1088–1108 |
| **R10.4** فصل LOSS (BJ-001) | منع احتكار الحملة القديمة لاكتشاف الجديد | حذف `na(lossBar)` من بوابة بناء المرشح ومن `blocked`؛ LIVE جديد يُصفّي معاملة LOSS القديمة (SUPERSEDE) بدل أن يحجب؛ T5 ناجح | أسطر 740–743، 936–941، 948–956 |
| **R10.5** الاكتشاف الهادئ (BJ-003) | مسار بحث مستقل للبناء بلا نبضة | `quietBuild`: نمو OI 1h > max(ضجيج، input) + نظام حجم هادئ + Low أعلى مؤكد + صندوق مرشح حي → يفتح `PREMOVE` بحثيًا؛ الترقية تبقى مشروطة بالحزمة الكاملة (لا ترقية تلقائية) | أسطر 127، 753–763، 996–1006 |
| **R10.6** تعارض التنفيذ | فصل Displacement / Execution / Divergence + معايرة خارجية | في Pine: بقاء التصنيفات منفصلة وموسومة PROXY؛ خارج Pine: `tools/r10_binance_validation.py` يقيس على Taker Delta حقيقي — 9,750 شمعة: 27.32% من UP نبضات مع بيع صافٍ، 13.87% من DOWN مع شراء صافٍ، تعارض 35.89% | `tools/r10_validation_results.json`، تقرير التحقق |
| **R10.7** توحيد الزمن | نوافذ بالدقائق لا بالشموع | `i_baseMin` (120)، `i_clusAMin` (15)، `i_clusBMin` (60)، `i_coolMin` (50) تُحوَّل عبر `f_minToBars` — ساعة قياس واحدة على 5m/15m | أسطر 106–111، 173–178 |
| **R10.8** تحسين الموارد + هوامش العبور (BJ-005) | تحرير Plots + تجميد الهوامش | 59 plot + 2 plotchar = 61 (< 64)؛ `capMargin`/`contMargin` تُثبَّتان عند اعتماد المستوى فلا يقلب ATR قرار عبور سابق؛ T3 ناجح | أسطر 585–588، 1004، 1084–1086 |
| **R10.9** الاعتماد المستقل | تقسيم القبول + قنوات إقفال | `priceAccept/cleanAccept/acceptConflicts`؛ ACCEPT يتطلب clean count (T2 ناجح)؛ `washout` أصبح يستعمل في قناة المخاطر (BJ-010)؛ الحقول الميتة المحذوفة: `BJTier`, `BJOiPath`, `recoveryCap/Floor/Bar`, `dormancyLatch`, `lastFollowMark` | أسطر 581–584، 1045–1059، 1144–1146 |

## نتائج التحقق (ملخص)

- **اختبار بيانات حقيقية**: 10 مجموعات عملة/فريم × 1,000 شمعة = 9,750 شمعة تقييم، من Binance fapi مباشرة (klines + OI). التفاصيل في `docs/r10_plan/R10_VALIDATION_REPORT.md`.
- **اختبارات حتمية**: 5/5 تثبت إصلاح السلوك المستهدف (T1–T5).
- **Quiet discovery**: 398 حالة نمو OI > +2%/ساعة، منها 264 بلا نبضة حالية — تبرير كمي للمسار الجديد.

## ما بقي غير متحقق (موروث بصدق)

1. **Native Pine Certification**: لم تُشغَّل R10 في مترجم TradingView — يجب لصق الملف والتحقق من الترجمة قبل أي اعتماد تشغيلي.
2. **القدرة الاستباقية إحصائيًا**: غير محسومة؛ يتطلب تقسيم Development/Validation/Holdout وقياس Campaign Recall/Lead Time/MFE/MAE وفق جدول اعتماد R10.
3. **عتبات OI التكيفية**: العتبة ثابتة 2% بحثيًا؛ التكييف مع نظام تقلب OI بند مستقل.
4. **Footprint/CVD حقيقي**: يتطلب خطة TradingView Premium؛ يبقى PROXY داخل Pine.
