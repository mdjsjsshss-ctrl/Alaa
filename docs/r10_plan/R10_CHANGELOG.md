# R10 — سجل التعديلات

## الجلسة الحالية (R10.9 خارجي — Python)

- `tools/bj_reference_engine.py`
  - إصلاح فلترة `evaluate()`: مطابقة `family` بدل اسم الحدث → فك انسداد N1/N2 (السبب الفعلي للصفر).
  - دورة حياة الحملة: حدث `EXPIRED` بعد 96 شمعة (24h) بلا قبول — يمنع إقامة `firstTrigger` الأبدية.
  - إصلاح `prevLowBar` (`getattr` على dict → مفتاح فعلي) → `higherLow` سليمة.
  - N1/N2 مسار مستقل في r10 (محجوب أثناء live في r9) — قياس أثر الاحتكار.
  - خط أساس لكل عتبة (baseline_{thr}_{split}) بدل خط أساس 20% وحيد.
  - حذف متغير ميت `washStart`.
- `tools/bj_metrics.py` (جديد): Precision/Lift/Lead/MFE/MAE لكل عائلة × شريحة × صيغة + رايات انقلاب Lift.
- `tools/bj_data_quality.py` (جديد): تدقيق فجوات/تكرارات/تغطية → `data/data_quality.json`.
- `tools/bj_tv_limits_audit.py` (جديد): عدّ الموارد مقابل حدود Pine v6 → `data/tv_limits_audit.json`.
- `data/replay_events.jsonl` (21,407 صفًا)، `data/variant_summary.json`، `data/metrics_summary.json` (مُعاد توليدها بعد الإصلاحات).
- التقارير: مصفوفة المفاهيم، جودة البيانات، الأسباب الجذرية، المقارنة، خارج العينة، سلامة الرسومات، حدود TradingView، `memory.md`.

## سابقة (R10.0–R10.8 — مرجع)

- `ace0951` تجميد R9.1 (أرشيف + manifest + سجل مصنف + خطة R10.0).
- `9d7fe53` `BLACK_JOHN_R10_MULTI_LANE.pine` (إصلاحات BJ-001..BJ-010، نوافذ مطبّعة، BJCapState، quiet discovery، JSON v2) + `tools/r10_binance_validation.py` وتقريره.

## لم يُنفذ بعد

- R10.9 الأصلي: تشغيل الملف في TradingView ومطابقة الأحداث (يتطلب المستخدم).
- دمج LSR في N1؛ walk-forward متعدد النوافذ؛ matched controls/ablation موسع؛ adversarial validation.
