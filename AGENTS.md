# AGENTS.md — تعليمات الوكلاء لمشروع BLACK JOHN

## السياق

مشروع تطوير مؤشر BLACK JOHN (Pine Script v6، TradingView) — بنية حملات بنيوية سببية على Binance USDT-M Futures.
المرجعية الحاكمة: `BLACK_JOHN_LEAN_R3_SKILL.md` (تشغيلي) + `BLACK_JOHN_BINANCE_CANONICAL_SKILL.md` (المحكمة). **لا تعدّل هذين الملفين ولا `archive/indicators/BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine`.**

## المهارات الإلزامية

المهارات المثبتة محليًا في `.agents/skills/` (24 مهارة) — **استخدامها إلزامي**:

1. حدد المهارات المناسبة قبل بدء أي مرحلة تنفيذية (الخريطة: `SKILL_ROUTING_MATRIX.md`).
2. اقرأ `SKILL.md` ومراجعها ذات الصلة قبل تنفيذ المهمة، وطبّق تعليماتها فعليًا.
3. يُحظر تنفيذ مهمة تغطيها مهارة مثبتة اعتمادًا على المعرفة العامة وحدها.
4. جميع الوكلاء الفرعيين يلتزمون بالمهارات المسندة لتخصصهم.
5. لا تُعتبر مرحلة مكتملة دون توثيق استخدام مهاراتها في `SKILL_USAGE_LEDGER.jsonl`.
6. عند تعذر الاستدعاء التلقائي: اقرأ ملفات المهارة محليًا وطبّقها مباشرة.
7. لا تتجاوز سياسة `SKILL_USAGE_POLICY.md` عند الاستئناف في جلسة جديدة.

## قواعد التحليل الثابتة

- OI بلا اتجاه مستقل؛ الفشل يحتاج الحزمة الكاملة (Lean §13)؛ first_trigger غير قابل للتغيير.
- Baselines نسبية لكل عملة؛ التسلسل السببي: Structure → Execution → Price Response → OI Coherence → Positioning → State.
- 15m المغلق هو الفريم الحاكم. بيانات Binance قراءة-فقط (لا تداول).
- لا ادعاء نجاح Compilation/Runtime/نتائج دون دليل فعلي.
