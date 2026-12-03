# R10 — تقرير جودة البيانات وتغطية الفترة

المصدر: أرشيف Binance الرسمي `data.binance.vision` + REST (`fapi`). التحقق: `tools/bj_data_quality.py` → `data/data_quality.json`.

## الكوهورت (بلا انتقاء أداء)

- القاعدة الموثقة في `data/manifest.json`: `USDT-M PERPETUAL, onboardDate <= window start, status TRADING, alphabetical first N (no performance prefilter)`.
- N = 12: `0GUSDT, 1000000MOGUSDT, 1000BONKUSDT, 1000CATUSDT, 1000CHEEMSUSDT, 1000FLOKIUSDT, 1000LUNCUSDT, 1000PEPEUSDT, 1000RATSUSDT, 1000SATSUSDT, 1000SHIBUSDT, 1000XECUSDT`.
- التنزيل قابل للاستئناف مع تحقق CRC للـzip (`zipfile.testzip`).

## التغطية

| البند | القيمة |
|---|---|
| شموع 5m (12 عملة × 11 شهرًا) | **1,154,304** شمعة |
| ملفات 5m | 132 (12 × 11) |
| الفترة | 2026-01-01 → 2026-11-30 (11 شهرًا كاملًا) |
| فجوات زمنية (فحص كل شمعة vs +5m) | **0** |
| طوابع مكررة | **0** |
| صفوف تالفة | 0 |
| مقاييس يومية (OI كمية/قيمة، LSR عالمي/top، taker ratio) | 1,080 ملف (90 يومًا × 12)؛ ~25,920 صفًا للعملة |
| Funding history | 12 ملفًا (REST pagination) |

## ملاحظات صدق

1. **الشهر الثاني عشر غير متاح:** الأرشيف لم ينشر شهر 2026-12 كاملًا وقت الجلب؛ 12 شهرًا كانت المطلوبة، 11 اكتملت. لن نختلق الشهر الناقص.
2. **رؤوس صفوف في الملفات الأحدث:** ملفات klines الأحدث تتضمن صف header؛ المعالجة تتخطاه (فحص `isdigit`).
3. **وحدات OI:** العمود `sum_open_interest` (كمية العقود) أساسي وفق Canonical §3 — القيمة الدولارية تتغير بالسعر دون تغير مراكز.
4. **توقيت المقاييس:** `create_time` يُقرأ كـ UTC (`%Y-%m-%d %H:%M:%S`) ويحوَّل epoch-ms.
5. **شمعة 15m غير المكتملة** تُسقط عند التجميع (لا lookahead).
6. **Warm-up:** أول 24 شمعة 15m تُستبعد لتكوين الوسيط المرجعي قبل أي قرار.
