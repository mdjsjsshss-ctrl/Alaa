# R10 — مصفوفة تطبيق مفاهيم المهارات

كل مفهوم: المصدر → الحالة في R9.1 → حالة التطبيق في R10 (Pine) والمحرك المرجعي (Python) → البيانات المطلوبة → قابلية TradingView Basic.

| # | المفهوم | المصدر | R9.1 | R10 Pine | محرك Python | بيانات | TradingView Basic |
|---|---------|--------|------|----------|-------------|--------|-------------------|
| 1 | F1 Pulse Ignition (نبضة + كسر + احتفاظ قاعدة) | Lean §8 | جزئي | ✅ LIVE | ✅ | 5m/15m OHLCV | ✅ كامل |
| 2 | F2 Ceiling Pressure (ضغط سقف قبل الانطلاق) | Lean §8 | جزئي | ✅ NEAR | ✅ | OHLCV | ✅ |
| 3 | F3 Failed Break / Reclaim | Lean §8 | جزئي | ✅ RECLAIM/RECLAIM_FAILED | ✅ | OHLCV | ✅ |
| 4 | F4 Quiet Base Build (قاعدة بلا نبضة) | Lean §8 | ❌ محجوب بـ BJ-003 | ✅ ARMED + quietBuild | ✅ | OHLCV | ✅ |
| 5 | F5 Late Reclaim بعد فشل | Lean §8 | جزئي | ✅ LATE_RECLAIM | ✅ | OHLCV | ✅ |
| 6 | F6 Continuation Ceiling lifecycle | Lean §8 | BJ-006 معيب | ✅ BJCapState (7 حالات) | ✅ (ACTIVE/CROSSED_UNCONFIRMED/CONSUMED) | OHLCV | ✅ |
| 7 | N1 QUIET_CROWDING_COMPRESSION | Lean §8/N1 | ❌ غائب | ملاحظة بلا تمركز | ✅ (evidence=INSUFFICIENT_DATA_POSITIONING) | + LSR يومي | جزئي (LSR خارج Pine) |
| 8 | N2 HIGHER_BASE_SELL_PRESSURE_ABSORPTION | Lean §8/N2 | ❌ غائب | ملاحظة | ✅ | OHLCV | ✅ |
| 9 | فصل مراسي الحملة/Epoch/النبضة/الأرشيف | Lean/تدقيق BJ-002 | ❌ تلوث | ✅ 4 مراسي | ✅ | OHLCV | ✅ |
| 10 | مسار LOSS مستقل (لا احتكار) | Canonical/BJ-001 | ❌ blocked | ✅ SUPERSEDE مستقل | ✅ صيغة r10 | OHLCV | ✅ |
| 11 | حزمة الفشل الكاملة (4 عناصر، لا عنصر وحده كافٍ) | Lean §13 | جزئي | ✅ | ✅ (LOSS→RECLAIM_FAILED→FAILURE) | OHLCV | ✅ |
| 12 | Episode boundaries صارمة | Lean §11.2 | جزئي | ✅ | ✅ | OHLCV | ✅ |
| 13 | first_trigger غير قابل للتغيير | Lean §11.1 | ✅ | ✅ | ✅ | OHLCV | ✅ |
| 14 | Baselines نسبية لكل عملة (وسيط 24 شمعة مغلقة سابقة) | Lean | ✅ | ✅ | ✅ | OHLCV | ✅ |
| 15 | Pulse ≥ بعدَّي تنفيذ (vol/range/quote/trades) | Lean §6 | جزئي (2 فقط) | ✅ proxy محدد | ✅ | OHLCV | ✅ (quote/trades proxy) |
| 16 | Taker Delta حقيقي | Canonical §3 | ❌ غير متاح في Pine | PROXY فقط | ✅ من klines (2*tb−v) | Taker Buy volumes | ❌ (Pine: لا حقول taker) |
| 17 | OI Path (بناء/تفريغ/احتفاظ) — لا اتجاهية وحده | Canonical §7/Lean §7 | جزئي BJ-008 | ✅ DIRECT من TradingView OI، لا DIRECT_VERIFIED بالاختيار | ✅ من metrics (كمية أساسية) | OI stats | ✅ (رموز _OI) |
| 18 | Funding/LSR/Premium بجودة وصلاحية | Canonical | BJ-009 | ✅ freshness + STALE فعلي | خارج المحرك (مقاييس يومية) | FR/LSR/Premium | ✅ (رموز _FR/_LSR/_PREMIUM) |
| 19 | Liquidations (اتجاه غير مؤكد) | Canonical | جزئي | PROXY معلن | ❌ غير مدمج | _LQBUY/_LQSELL | ⚠️ تغطية جزئية معلنة |
| 20 | CVD حقيقي | Canonical | ❌ SIM | ❌ محذوف (لا ادعاء) | ✅ ممكن من trades | aggTrades | ❌ (لا trades في Pine) |
| 21 | MTF حاكم 15m مغلق | التفويض | ❌ نوافذ بعدد شموع | ✅ f_minToBars + HTF confirmed | ✅ 15m مغلق | — | ✅ |
| 22 | P1–P70 المحكمة | Canonical | غير مطبق | خريطة TIER تحكم التصنيف، لا إشارات مستقلة | خارج المحرك الحالي | — | ✅ (سياق) |
| 23 | Acceptance مفصول (سعر/نظيف/تعارض) | BJ-004 | ❌ عداد ملوث | ✅ priceAccept/cleanAccept/acceptConflicts | ✅ | OHLCV | ✅ |
| 24 | NO CHASE فصل مخاطر عن حدث | BJ-007 | ❌ | ✅ محور مخاطر مستقل | جزئي | OHLCV | ✅ |
| 25 | رسومات القصة الكاملة (مرشح/مؤكد/مجمد/مستهلك) | التفويض §6 | جزئي | ✅ 4 أوضاع عرض CLEAN/ANALYST/FORENSIC | — | — | ✅ ضمن 160 خط/50 تسمية |

**حالات صرّحنا بأنها غير قابلة للتطبيق في TradingView Basic:** Taker Delta حقيقي، CVD من trades، Order Book، Footprint (Premium/Ultimate فقط). هذه تبقى PROXY أو خارج Pine، ولا تُرقّى لدليل مباشر.
