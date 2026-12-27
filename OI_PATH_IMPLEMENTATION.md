# OI_PATH_IMPLEMENTATION.md

> **BLACK JOHN PRO — تنفيذ محرك الفائدة المفتوحة (Open Interest)**

## قيد البيانات الصادق

Pine Script على TradingView Basic **لا يستطيع** جلب تاريخ OI من Binance مباشرة. المحرك يدعم:

1. **Feed خارجي اختياري** عبر `request.security()` على ticker يحدده المستخدم (`i_useOI = true`).
2. عندما `i_useOI = false` أو التicker فارغ: كل مخرجات OI تكون `NOT_AVAILABLE_IN_PINE`.

> **ممنوع:** توليد OI اصطناعي من OHLCV. `0 != missing`. OI Quantity أساسي، OI Value ثانوي فقط.

## فصل Kميت عن Notional

- `oiQty`: الكمية/العقود القائمة (أساسي).
- Notional = `oiQty × price × multiplier` — **لا نخلط** تغير القيمة الناتج عن تغير السعر مع تغير عدد العقود.
- لا ادعاء بمعرفة اتجاه المراكز الجديدة من OI الإجمالي وحده.

## العلاقات الأربع بين السعر و OI

| النمط | Enum | التفسير |
|---|---|---|
| Price Up / OI Up | `P_UP_OI_UP` | توسع انكشاف صافٍ — **ليس صعوديًا بحد ذاته** |
| Price Up / OI Down | `P_UP_OI_DOWN` | إغلاق مراكز صافٍ — متوافق مع covering |
| Price Down / OI Up | `P_DN_OI_UP` | بناء انكشاف أثناء الهبوط — ليس تجميعًا بالضرورة |
| Price Down / OI Down | `P_DN_OI_DOWN` | تقلص مع هبوط — متوافق deleveraging |
| Price Flat / OI Up | `P_FLAT_OI_UP` | تمركز داخل نطاق — قد يكون وقودًا أو هشاشة |
| Price Flat / OI Down | `P_FLAT_OI_DOWN` | تفريغ دون حركة — ليس bullish بمفرده |

> هذه العلاقات **سياقية وغير اتجاهية**. لا تفسير ثابت دون سياق بنيوي وتنفيذي.

## المسارات السبعة

### 1. OI_BUILD
تقدم كمي تدريجي داخل احتفاظ/انضغاط.
```pine
oiBuild = oiChangePct > i_oiBuildPct and not breakdownClose
```

### 2. OI_RETENTION / NON_COLLAPSE
كمية مستقرة/مرتفعة ضمن تقلبها المعتاد وحماية قائمة.
```pine
oiRetention = abs(oiChangePct) <= i_oiNoisePct * 2 and low >= protectedBase - protTol
```

### 3. OI_RESET_REBUILD
انكماش موضعي بعد محاولة مع بقاء البنية ثم ثبات/إعادة بناء.
```pine
oiResetRebuild = oiChangePct < -i_oiFlushPct and not baseLost
```

### 4. OI_DELAYED_CATCHUP
السعر والتنفيذ يقودان قبولًا أولًا، و OI يلحق لاحقًا.
```pine
oiDelayedCatchup = acceptedBreakout and oiChangePct > i_oiBuildPct
```
> **لا ننسب البناء اللاحق لبداية الحدث.**

### 5. DELEVERAGING_RETENTION
OI يتراجع والسعر لا يحقق هبوطًا متناسبًا، أو يستعيد. **ليس إشارة صعود عامة.**
```pine
oiDelevRetention = oiChangePct < -i_oiNoisePct and not breakdownClose and low >= protectedBase - protTol
```

### 6. PROGRESSIVE_OI_ACCELERATION
زيادات OI متتابعة مع احتفاظ/قاعدة أعلى وتنفيذ صالح.
```pine
oiProgressiveAccel = oiChangePct > i_oiBuildPct and higherBase > protectedBase and execPulse
```

### 7. POST_OI_FLUSH_PRICE_LED_IGNITION
**السلسلة الكانونية:**
```
OI Compression/Flush → Price Stops Falling → Price Recovery while OI depressed
→ Aggressive Execution Pulses → Closed Price Breakout/Reclaim before OI Expansion
→ OI Catch-Up/Acceleration → optional Account/Position Divergence
```

**Guardrails (10):**
1. لا نشترط توسع OI قبل Ignition.
2. توسع OI بعد accepted displacement = confirmation/follow-through، ليس proof سببي رجعي.
3. الانخفاض السابق constructive فقط عندما يتوقف السعر عن الاستجابة التناسبية ويحمي/يستعيد البنية ويحسن التنفيذ.
4. طبقتان مستقلتان على الأقل: بنية سعرية محمية/مستعادة + تحسن تنفيذ. سلوك OI سياق زمني فقط.
5. نفضل نبضات تنفيذ متكررة أو cluster واضح على spike taker-buy منفرد.
6. Breakout/reclaim يجب أن يكون مقبولًا على شمعة **مغلقة**؛ Wick-only غير كافٍ.
7. إذا انهار OI ماديًا **و** خسرت القاعدة مع فشل استعادة وتدهور تنفيذ → Failure Package، لا ن forced هذا الفرع.
8. لا نستنتج Spot leadership أو whale accumulation من قیمت move قبل OI.
9. هذا الفرع قد يرقّي عبر NEAR_IGNITION/LIVE_IGNITION فقط عندما تستوفي شروطهما Core كاملة. ليس اختصار ترتيب.
10. نحفظ التسلسل الزمني صراحة: `early flush → recovery → trigger → later OI confirmation`.

```pine
oiFlushed = oiChangePct < -i_oiFlushPct
priceLedRecovery = low >= protectedBase - protTol and close > open
postFlushIgnition = oiFlushed and priceLedRecovery and execPulse
```

## Material OI Failure (OI11)

**ليس كل انخفاض OI فشلًا.** يتطلب:
- تدهور شاذ/مهدم بنيويًا نسبة للمسار OI النشط.
- فقد المرساة Retained/Rebuild/Catch-up.
- inability لإعادة التصنيف كdeleveraging retention konstruktiv.
- accompanying price failure لحفظ/استعادة النظام.

```pine
materialOIFailure = oiAvailable and oiChangePct < -i_oiFlushPct * 2
                    and baseLost and executionContraction
```

## المؤشرات التشخيصية الإضافية

| المؤشر | الحالة |
|---|---|
| OI Crowding | `NOT_FEASIBLE_IN_PINE` (يحتاج تاريخ تموضع) |
| OI Overhang | `NOT_FEASIBLE_IN_PINE` |
| OI Expansion Without Price Progress | `IMPLEMENTED_DIAGNOSTIC` (عبر `priceOiRegime`) |
| OI Expansion During Decline | `IMPLEMENTED_DIAGNOSTIC` |
| OI Contraction / Rebuilding | `IMPLEMENTED_PARTIAL` |
| OI/Price Divergence | `IMPLEMENTED_DIAGNOSTIC` |
| Funding Regime Changes | `NOT_FEASIBLE_IN_PINE` |
| Basis Dislocation | `NOT_FEASIBLE_IN_PINE` |
| Deleveraging | `IMPLEMENTED_PARTIAL` |
| Positioning Fragility | `NOT_FEASIBLE_IN_PINE` |
| Post-Peak Exposure | `IMPLEMENTED_DIAGNOSTIC` |

## وضع العائلة F7 داخل OI

F7 تعتمد على مسارات OI متماسكة (`OI_BUILD`, `OI_RETENTION`, `OI_RESET_REBUILD`, `PROGRESSIVE_ACCELERATION`) كأساس سببي، لكنها **annotation بحثي فقط** ولا تمتلك أولوية تشغيلية.
