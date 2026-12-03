# R10.0 — بيان هوية المرجع الأساسي (Baseline Manifest)

> **الجواب المباشر: النسخة المرجعية الصحيحة هي** `archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine`.
> لا تلصق أي نسخة على TradingView إلا هذه. تحقّق من البصمة قبل الاعتماد عليها.

## 1. هوية الملف المُجمّد

| الخاصية            | القيمة                                                        |
| ------------------ | ------------------------------------------------------------- |
| الملف الأصلي       | `BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine` (جذر المستودع)        |
| النسخة المُجمّدة   | `archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine`    |
| SHA-256            | `4f2c90de48552e3b905ef721e16fe8bbcccf17bb8d2164fee1d92438082166e8` |
| MD5                | `2ec1c031eb14fe3f7018737a4df1288a`                            |
| الحجم              | 78,523 بايت                                                   |
| عدد الأسطر         | 1,359 سطرًا                                                   |
| إصدار Pine         | `//@version=6`                                                |
| معرّف المؤشر       | `BLACK JOHN R9.1 — Structural Campaign BASIC` (shorttitle `BJ-R9.1`) |
| Commit الأصلي      | `a8c4274` — "Add files via upload"                            |
| Tag التجميد        | `r9.1-baseline`                                               |
| تاريخ التجميد      | 2026-12-03 (توقيت الجلسة)                                     |
| حالة الشيفرة       | **غير معدّلة إطلاقًا** — النسخة المؤرشفة مطابقة بايت-ببايت    |

## 2. إثبات التطابق (تم التنفيذ)

```bash
sha256sum BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine
# 4f2c90de48552e3b905ef721e16fe8bbcccf17bb8d2164fee1d92438082166e8  (كلاهما)
cmp BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine
# لا مخرجات = مطابقة بايت-ببايت (BYTE-IDENTICAL: OK)
```

## 3. كيف تعيد التحقق بنفسك (قابل للنسخ)

```bash
git -C <repo> checkout r9.1-baseline
sha256sum archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine
# يجب أن تظهر: 4f2c90de48552e3b905ef721e16fe8bbcccf17bb8d2164fee1d92438082166e8
git -C <repo> diff r9.1-baseline..HEAD --stat
# أي سطر يظهر هنا يعني أن المرجع انحرف عن التجميد
```

## 4. وصفة التحميل والتحقق على TradingView (للمستخدم النهائي)

1. افتح `archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine` من هذا الـ commit/tag فقط.
2. انسخ كامل المحتوى والصقه في Pine Editor على **فريم 5m أو 15m فقط** (Runtime Gate يرفض غيرهما) على أزواج Binance USDⓈ-M Futures.
3. لا تغيّر أي قيمة input في الجولة المرجعية — القيم الافتراضية جزء من بصمة التشغيل.
4. أضف المؤشر وتحقق من علامتي المطابقة البصرية (انظر السجل المرجعي §5).
5. إن اختلفت اللوحة عن العلامات المرجعية: **الشيفرة ليست هي المشكلة أولًا** — تحقق من: الفريم، السوق، عدم تعديل inputs، ثم أخبر الفريق بالرمز والتاريخ والفريم.

> ملاحظة صريحة: TradingView لا يعرض hash للسكربت المُلصق؛ لذلك تعتمد المطابقة على tag الـ Git + البصمة + العلامات البصرية معًا، لا على أحدها.

## 5. بصمة الإعدادات المرجعية (لحصر المقارنات المستقبلية)

| العنصر                    | القيمة المجمّدة                                                        |
| ------------------------- | ---------------------------------------------------------------------- |
| الفريمات المسموحة         | 5m و15m فقط (Runtime Gate)                                             |
| السوق المسموح             | Binance USDⓈ-M perpetuals                                              |
| max_lines / max_labels    | 160 / 50                                                               |
| max_boxes / max_bars_back | 20 / 500                                                               |
| calc_bars_count           | 1500                                                                   |
| نوافذ زمنية معلنة         | Reclaim 45 دقيقة (استُعاد بعد رفض 120m في R9.0)، Acceptance 30 دقيقة، Session ATR 8 ساعات |
| الشموع المغلقة            | نعم — كل القرارات على `barstate.isconfirmed` المنطق المعلن في المصدر   |

## 6. حدود هذا التجميد (صادق ومُعلن)

- **Native Pine Certification: غير متحقق.** لم تُشغَّل النسخة في مترجم TradingView الأصلي ضمن هذه الجولة؛ التجميد يجمد النص، لا السلوك المُثبت على المنصة.
- السجل المرجعي المرفق نتائجه من إعادة تشغيل تقريبية وبيانات Binance خارجية، وليست مخرجات Pine مُصدَّرة (انظر طبقات الجودة في السجل).
- `request.security*` (10 + 1) يعتمد على تغذية TradingView؛ أي اختلاف تغذية عن Binance API يعني اختلاف قيم محتملًا — مُوثّق ولا يُعالج في R10.0.
