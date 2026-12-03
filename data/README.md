# BLACK JOHN — Data Persistence Policy

**القاعدة:** بيانات Binance تُنزَّل مرة واحدة ثم تُحفظ داخل المستودع. لا يُعاد تنزيل
أي بيانات موجودة في الأرشيف المضغوط تحت `data/blobs/`.

## لماذا
بيئة التنفيذ قد تُعاد تهيئتها (sandbox recycle) فتضيع الملفات غير المتتبعة.
كل شيء تحت `data/blobs/` متتبَّع في git، فيُستعاد تلقائيًا مع أي نسخة جديدة من
المستودع — بلا أي تنزيل من Binance.

## الاستعادة (أمر واحد)
```bash
bash tools/bj_restore_data.sh          # يتحقق من SHA-256 ثم يفك الضغط
bash tools/bj_restore_data.sh --force  # إعادة الفك حتى لو كانت البيانات موجودة
```
- الأرشيف: `bj-data-2026-12-03.tar.zst` (12 جزءًا × ~90MB في `data/blobs/`).
- SHA-256 للأرشيف المُجمَّع: `422535223d3c40fc664304b92109086620a21ec445220225cac0c2b58f2dd109`.
- الأرشيف مضغوط بـ zstd؛ تحقق التجزئة يتم قبل الفك ويمنع استعادة بيانات تالفة.

## المحتوى
| المسار | الوصف |
| --- | --- |
| `fullmarket/klines_15m/` | شموع 15m لـ 936 رمز USDT-M مؤهل، أرشيف شهري 2025-12 → 2026-11 + ذيل REST لشهر 2026-12 |
| `raw/csv_5m/` | شموع 5m للكوهورت الحتمي (12 رمزًا) 2026-01 → 2026-11 |
| `raw/csv_metrics/` | OI/LSR/Taker يومي للكوهورت (334 يومًا) |
| `raw/funding/` | تاريخ التمويل للكوهورت |

## غير المشمول (قابل لإعادة التوليد أو قيد الاكتمال)
- `fullmarket/metrics/` — تنزيل OI/LSR اليومي لكامل السوق مستمر وقابل للاستئناف:
  `python3 tools/bj_fullmarket_pipeline.py metrics_full`
  عند اكتماله يُحدَّث الأرشيف في `data/blobs/` (أجزاء جديدة + تحديث SHA في هذا الملف
  و`tools/bj_restore_data.sh`).
- `data/engine_v2_events_*.jsonl` — يُعاد توليدها محليًا بـ
  `python3 tools/bj_engine_v2.py full|cohort` دون أي شبكة.

## تحديث الأرشيف مستقبلًا
```bash
cd data && tar --exclude='engine_v2_events_*.jsonl' -I 'zstd -T0 -6' -cf /tmp/new.tar.zst raw fullmarket
split -b 90m -d -a 2 --additional-suffix=.part /tmp/new.tar.zst data/blobs/<NEW-NAME>.tar.zst.
rm -f data/blobs/<OLD-NAME>.tar.zst.*.part
sha256sum /tmp/new.tar.zst   # ثم حدّث الأداتين والمسارين أعلاه
```

## فحص سلامة المقاييس اليومية (بعد أي استئناف)
```bash
python3 tools/bj_verify_metrics.py   # يحذف الملفات غير المكتملة فقط (ترويسة create_time + سطر أخير منتهٍ بسطر جديد)
```
