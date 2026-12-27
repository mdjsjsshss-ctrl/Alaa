# PINE_DATA_LIMITATIONS.md

> **BLACK JOHN PRO — قيود بيانات Pine Script**
> وثيقة صريحة عن ما يمكن وما لا يمكن لـ Pine Script v6 على TradingView Basic.

## البيانات المتاحة أصلًا في Pine

| البيانات | التوفر |ملاحظات |
|---|---|---|
| OHLC | ✅ متاح | الشموع المغلقة فقط (`barstate.isconfirmed`) |
| Volume (base) | ✅ متاح | حسبsymbol/venue الافتراضي |
| Time | ✅ متاح | `time`, `barstate` |
| ATR/TA built-ins | ✅ متاح | `ta.atr`, `ta.rsi`, etc. |

## البيانات **غير** المتاحة أصلًا (وتتطلب Feed خارجي)

| البيانات | السبب | البديل في BJ PRO |
|---|---|---|
| Number of Trades | ليس جزءًا من OHLCV القياسي | `NOT_AVAILABLE_IN_PINE` — execution pulse يستخدم Volume+Range Proxy |
| Taker Buy/Sell Volume | يحتاج Binance futures API | `deltaProxy` (close-location) مُصنَّف PROXY |
| Open Interest (تاريخي) | يحتاج `openInterestHist` API | Feed اختياري عبر `request.security` أو `NOT_AVAILABLE_IN_PINE` |
| Funding Rate | يحتاج API | `NOT_AVAILABLE_IN_PINE` |
| Global/Top L/S Ratio | يحتاج API | `NOT_AVAILABLE_IN_PINE` → F6 معطلة كانونيًا |
| Liquidations (realized) | يحتاج API | `NOT_AVAILABLE_IN_PINE` |
| Order Book L2/L3 | يحتاج WS feed تاريخي | `NOT_FEASIBLE_IN_PINE` |
| Spot price (متزامن) | يحتاج symbol آخر | `request.security` محدود، لا مزامنة دقيقة |
| Market Cap / Float | يحتاج بيانات أساسية | `NOT_FEASIBLE_IN_PINE` |
| On-chain / Whale transfers | خارجي تمامًا | `NOT_FEASIBLE_IN_PINE` |
| News / Listings / Unlocks | خارجي تمامًا | `NOT_FEASIBLE_IN_PINE` — مدخلات يدوية فقط |
| Cross-exchange data | خارجي | `NOT_FEASIBLE_IN_PINE` |
| Higher-timeframe structure | ممكن عبر `request.security` لكن محدود | B10 `NOT_FEASIBLE_IN_PINE` (بدون مزامنة موثوقة) |

## قيود المنصة (TradingView Basic)

| القيد | الأثر على BJ PRO |
|---|---|
| لا WebSocket تاريخي | لا Order Book، لا tick data، لا liquidations حية |
| `request.security` محدود | لا مزامنة دقيقة بين Symbols؛ لا Cross-market lead/lag |
| لا وصول API خارجي | لا OI، لا Funding، لا L/S، لا on-chain أصلًا |
| قيود Plots/Objects | ~64 plot limit — BJ PRO stays well within limits |
| لا compilation محلي | هذه النسخة **غير مُختبرة** في مترجم TV |

## تصنيف البيانات في الكود

كل متغير يحمل تصنيف جودة evidence:

```pine
enum BJEvidQ
    OBSERVED      // من مصدر مباشر
    DERIVED       // محسب من Observed
    PROXY         // بديل مصنف صراحة — ليس المصدر الحقيقي
    MODELLED      // نموذج/تقدير
    INFERENCE     // استنتاج
    HYPOTHESIS    // فرضية
    CONTRADICTED  // مدحوض
    UNKNOWN       // غير معروف
    MISSING       // مفقود
    STALE         // متقادم
    NOT_AVAILABLE_IN_PINE // غير متاح داخل Pine
```

## قواعد عدم الاختلاق

1. **`0 != missing`** — القيمة المفقودة تبقى `na`، لا تصبح صفرًا.
2. **لا OI اصطناعي** من OHLCV تحت أي ظرف.
3. **لا Taker delta حقيقي** — `deltaProxy` مُعلن PROXY دائمًا.
4. **لا Trades count** — execution pulse يعتمد على أبعاد OHLCV المتاحة فقط.
5. **لا Positioning** — F6 لا يمكن تفعيلها كانونيًا.
6. **لا Liquidations** — ذيول الشموع وحدها **ليست** دليل تصفيات أو sweep.
7. **لا News/Events** — لا مدخلات آلية مختلقة.
8. **لا Cross-market** — لا ادعاء Spot/Perp leadership.

## ما يمكن استدلاله علميًا من OHLCV (مصنف PROXY)

| الاستدلال | التصنيف | الحد |
|---|---|---|
| Relative volume expansion | PROXY | ليس Trades |
| Range/volatility expansion | PROXY | ليس taker flow |
| Close-location delta | PROXY | ليس Binance taker delta |
| Price impact per volume | PROXY | ليس Kyle's Lambda |
| Compression/expansion | DERIVED | من ATR و range |
| Structure (highs/lows) | DERIVED | من pivots مغلقة |

## توصيات لبيانات مستقبلية

لتحقيق التنفيذ الكامل، يلزم:
1. **Feed OI** عبر ticker خارجي (مدعوم جزئيًا في BJ PRO).
2. **TradingView Premium** للحصول على بيانات إضافية عبر `request.security`.
3. **خارج Pine:** harness Python (مثل `tools/r10_binance_validation.py`) لجلب Binance API حقيقي و validation.
4. **Manual inputs** اختيارية للأحداث الخارجية (listings, unlocks) كم سياق — لا أدلة آلية.
