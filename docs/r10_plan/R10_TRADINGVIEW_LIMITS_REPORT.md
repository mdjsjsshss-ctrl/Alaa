# R10 — تقرير الالتزام بقيود TradingView Basic

الفحص الآلي: `tools/bj_tv_limits_audit.py` → `data/tv_limits_audit.json` (عدّ regex على المصدر). حدود Pine v6 الموثقة رسميًا.

## النتيجة

| المورد | الحد (Pine v6) | الاستخدام | الحالة |
|---|---|---|---|
| Plot counts (plot+plotchar+plotshape+plotcandle) | 64 | **61** (59 plot + 2 plotchar) | ✅ |
| request.security (بما فيه lower_tf) | 40 | **11** (منها 1 lower_tf) | ✅ |
| max_lines_count | 500 | 160 معلن | ✅ |
| max_labels_count | 500 | 50 معلن | ✅ |
| max_boxes_count | 500 | 20 معلن | ✅ |
| max_bars_back | ~5000 | 500 معلن + calc_bars_count=1500 | ✅ |
| طول الملف | — | 1,483 سطرًا | ✅ |

## ما لا يمكن على Basic (صرح به، بلا ادعاء)

- `request.footprint()` — Premium/Ultimate فقط، غير مستخدم.
- حقول Taker Buy / trades داخل Pine — غير متوفرة؛ التنفيذ يبقى PROXY داخل Pine وقياسًا حقيقيًا خارجها.
- CVD حقيقي / Order Book — غير متاحة؛ حُذفت CVD SIM من R10 بدل ادعاء قدرات.

## هامش الرأس المتبقي

- 3 plot counts فارغة (61/64) — احتياطي لإكمال طبقة الرسم دون تحرير.
- 29 استدعاء security فارغ — هامش واسع.
