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

## Session 3 (research phase 2)
- `tools/bj_engine_v2.py` — canonical-fidelity reference engine v2 (N1 LSR-gated,
  N2 sell-pressure+impact-failure+retention, CONT as state, no F7 emission, no EXPIRED),
  streaming output, N2 sparse re-arm gate (R10.e).
- `tools/bj_fullmarket_pipeline.py` — full-market downloader: 938 USDT-M perpetuals,
  15m monthly archive 2025-12→2026-11 + REST December tail (polite retry), daily OI/LSR
  metrics (cohort complete; full-market resumable download running).
- `tools/bj_metrics_v2.py` — streaming Precision/Lift/Lead/MFE/MAE per family × split × fold.
- `tools/bj_recall.py` — Recall/F1 run-start framework + duty cycle + run-start precision.
- `BLACK_JOHN_R10_MULTI_LANE.pine` — R10.d1 structural zone boxes (prep zone, absorption
  footprints, acceptance seal); no plot-budget consumption; no historical repainting.
