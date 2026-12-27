# CAUSAL_ENGINE_SPECIFICATION.md

> **BLACK JOHN PRO — مواصفات محرك السببية (Causal Evidence Fusion)**

## المبدأ الحاكم

المحركات لا تعمل كأجزاء منفصلة تتجمع أصواتها. طبقة **Causal Evidence Fusion** تربط:

`Price Structure ↔ Execution Behavior ↔ Response Efficiency ↔ Positioning ↔ Liquidity ↔ Market Context ↔ Historical State ↔ Confirmation ↔ Contradiction ↔ Invalidation`

المخرج: **تفسيرات متوافقة/مناقضة/غير محسومة مع الأدلة** — ليس إشارة شراء/بيع.

## مدخلات الاندماج

| الطبقة | المتغيرات | السلطة |
|---|---|---|
| Price Structure | `protectedBase`, `activationCeiling`, `breakoutClose`, `reclaimClose`, `failurePackage` | CANONICAL |
| Execution Behavior | `execPulse`, `execCluster`, `executionRenewed`, `executionDecay` | CANONICAL (PROXY) |
| Response Efficiency | `impactProxy`, `buyEfficiencyDecay`, `sellEfficiencyDecay`, `regimeShift` | DIAGNOSTIC (PROXY) |
| Positioning | — | `NOT_AVAILABLE_IN_PINE` |
| Liquidity | — | `NOT_AVAILABLE_IN_PINE` |
| OI / Positioning context | `oiPath`, `priceOiRegime`, `oiCoherent`, `materialOIFailure` | CANONICAL (عند توفر Feed) |
| Market Context | — | `NOT_AVAILABLE_IN_PINE` |
| Historical State | `state`, `activeFamily` | CANONICAL |
| Confirmation | `acceptedBreakout`, `oiCoherent` | CANONICAL |
| Contradiction | `contradictionExecPrice`, `contradictionOIPrice` | DIAGNOSTIC |
| Invalidation | `failurePackage`, `baseLost` | CANONICAL |

## سيناريوهات الاندماج السببي

### Scenario A — Constructive Alignment
**الشرط:** ضغط سعري + احتفاظ القاعدة + ضعف أثر البيع + تجدد التنفيذ + مسار OI مقبول
```
not na(protectedBase) and low >= protectedBase - protTol
and (not sellEfficiencyDecay or sellPressure < volMed)
and executionRenewed and (oiCoherent or not oiAvailable)
→ SC_A_CONSTRUCTIVE
```
**المخرج:** تشخيص بنيوري وفق شروط العائلة ذات الصلة — **ليس إشارة شراء تلقائية**.

### Scenario B — Weak Response / Fragile Positioning
**الشرط:** توسع OI + ارتفاع التنفيذ الشرائي + فشل السعر في تجاوز السقف
```
oiAvailable and priceOiRegime == P_UP_OI_UP
and buyPressure > volMed and close < activationCeiling
→ SC_B_FRAGILE
```
**المخرج:** تشخيص احتمالية ضعف الاستجابة أو هشاشة التموضع — **دون تأكيد الاختراق**.

### Scenario C — Deleveraging Retention / Reset-Rebuild
**الشرط:** هبوط OI + احتفاظ السعر + استعادة المستوى + تجدد التنفيذ
```
oiChangePct < -i_oiNoisePct and reclaimClose-or-retention and executionRenewed
→ SC_C_DELEV_RET
```
**المخرج:** دراسة مسار `DELEVERAGING_RETENTION` أو `OI_RESET_REBUILD` وفق شروط R3 §7.

### Scenario D — Continuation Weakness / Exhaustion
**الشرط:** صعود سريع + فشل الاحتفاظ + انهيار التنفيذ + بقاء الانكشاف مرتفعًا
```
buyEfficiencyDecay and executionDecay and close < activationCeiling
→ SC_D_EXHAUSTION
```
**المخرج:** تشخيص ضعف الاستمرار أو الإجهاد أو خطر الانكشاف المتراكم.

### Scenario UNDECIDED
when no scenario conditions are met → `SC_UNDECIDED_INSUFFICIENT_EVIDENCE`.
This is the **default and safest** output. The engine prefers explicit uncertainty over forced classification.

## قواعد التناقض (Contradiction Audit — R3 §19)

| # | الفحص | المتغير |
|---|---|---|
| 1 | هل يعتمد الترتيب على ادعاء مستبعد؟ | `retiredFeatureUsed` (دائمًا `false`) |
| 2 | هل التنفيذ متعدد الأبعاد/متكرر؟ | `execCluster`, `dimsExpanded` |
| 3 | هل استجابة السعر تدعم الامتصاص/القبول؟ | `sellAbsorption`, `acceptedBreakout` |
| 4 | هل OI مُفسَّر عبر الفرع الزمني؟ | `oiPath` |
| 5 | هل NEAR_IGNITION له تجدد تنفيذ وقاعدة محمية؟ | F2 gates |
| 6 | هل N2 له فشل أثر هابط + احتفاظ؟ | F3 gates |
| 7 | هل F7 annotation له سلسلة سببية كاملة؟ | `f7Research` (يتطلب reclaim مغلق) |
| 8 | هل FAILURE حزمة كاملة؟ | `failurePackage` (4 مكونات) |
| 9 | هل EXEC×PRICE متعاكسان؟ | `contradictionExecPrice` |
| 10 | هل OI×PRICE متعاكسان؟ | `contradictionOIPrice` |

## حدود حاسمة

1. **لا استدلال لغوي:** Pine Script ليس LLM. المحاكاة تتم بمنطق حتمي ومعادلات وحالات واضحة.
2. **لا ترقية تلقائية:** أي فرضية بحثية (F7, B01–B12) تبقى `RESEARCH_ONLY` ولا تغير الحالات الكانونية.
3. **لا بيانات مختلقة:** عندما تكون الطبقة `NOT_AVAILABLE_IN_PINE`، تبقى كذلك. لا تُصنع بدائل غير مصنفة.
4. **Confidence = جودة الأدلة، не احتمال عائد.** أي درجة ثقة تعكس اكتمال الأدلة فقط.
