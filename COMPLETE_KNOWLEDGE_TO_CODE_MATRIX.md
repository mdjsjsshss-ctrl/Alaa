# COMPLETE_KNOWLEDGE_TO_CODE_MATRIX.md

> **BLACK JOHN PRO — مصفوفة اكتمال تحويل المعرفة إلى كود**
> الإصدار: DRAFT v0.1 | التاريخ: 2026 | المرجع الحاكم: Lean R3
>
> **تنبيه صادق:** هذه مصفوفة تغطية، وليست ادعاءً بتنفيذ كل عنصر فعليًا.
> كل عنصر يحصل على حالة واحدة من الحالات المعتمدة أدناه، مع ربط بالمكون البرمجي المسؤول أو سبب التعذر.

## حالات التصنيف المعتمدة

| الرمز | المعنى |
|---|---|
| `IMPLEMENTED_EXACT` | مُنفَّذ حرفيًا وفق المرجع الأصلي |
| `IMPLEMENTED_EQUIVALENT` | مُنفَّذ بمكافئ وظيفي معتمد وموثق |
| `IMPLEMENTED_PARTIAL` | مُنفَّذ جزئيًا — بعض الشروط فقط |
| `IMPLEMENTED_PROXY` | مُنفَّذ ببديل مُصنَّف صراحة PROXY |
| `IMPLEMENTED_DIAGNOSTIC` | مخرجات تشخيصية فقط، لا سلطة تشغيلية |
| `RESEARCH_ONLY` | طبقة بحثية، لا تؤثر على الحالات الكانونية |
| `NOT_FEASIBLE_IN_PINE` | غير قابل للتنفيذ داخل Pine Script |
| `RETIRED` | قاعدة/ادعاء مستبعد — محظور إعادة إحيائه |

---

## 1. العائلات التشغيلية والبحثية (F1–F7)

| ID | المفهوم | السلطة | الحالة | المكون البرمجي |
|---|---|---|---|---|
| F1 | LIVE_TRIGGER / LIVE_IGNITION | CANONICAL | `IMPLEMENTED_PARTIAL` | `F1` bool — يشترط بنية محمية + كسر مغلق + قبول + نبضة تنفيذ + OI متماسك |
| F2 | NEAR_IGNITION | CANONICAL | `IMPLEMENTED_PARTIAL` | `F2` bool — ARMED + ضغط سقف متكرر + تجدد تنفيذ |
| F3 | N2 HIGHER_BASE_SELL_PRESSURE_ABSORPTION | CANONICAL | `IMPLEMENTED_PARTIAL` | `F3` bool — قاعدة أعلى + امتصاص بيع + تجدد |
| F4 | FAILED_IGNITION_REARM / ARMED_ROTATION | CANONICAL | `IMPLEMENTED_PARTIAL` | `F4` bool + `failedIgnitionPending` |
| F5 | SELL_PRESSURE_RECLAIM | CANONICAL | `IMPLEMENTED_PARTIAL` | `F5` bool — بيع + لا كسر + استعادة + تجدد |
| F6 | N1 QUIET_CROWDING_COMPRESSION | CANONICAL | `IMPLEMENTED_DIAGNOSTIC` | `F6` bool — **لا يمكن تفعيلها كانونيًا** لأن إجماع التموضع Long غير متاح في Pine |
| F7 | ADVERSARIAL_OI_REPRICING | RESEARCH | `RESEARCH_ONLY` | `f7Research` / `f7Precursor` — annotation فقط، بلا أولوية ترتيب |

## 2. الحالات البنيوية الـ14 (Lean R3 §12)

| # | الحالة | النوع الأصلي | الحالة | المكون |
|---|---|---|---|---|
| 1 | OBSERVATION | حالة رئيسية | `IMPLEMENTED_EXACT` | `state` enum |
| 2 | EXECUTION_ANOMALY_WATCH | حالة رئيسية | `IMPLEMENTED_EXACT` | `state` transition |
| 3 | PREMOVE_BUILDUP | حالة مراقبة | `IMPLEMENTED_EXACT` | `state` transition |
| 4 | ARMED | حالة أهلية | `IMPLEMENTED_EXACT` | `state` transition |
| 5 | ARMED_ROTATION | حالة رئيسية | `IMPLEMENTED_EXACT` | `state` transition (F4) |
| 6 | NEAR_IGNITION | حالة انتقالية | `IMPLEMENTED_EXACT` | `state` transition (F2) |
| 7 | LIVE_IGNITION | حالة رئيسية | `IMPLEMENTED_EXACT` | `state` transition (F1) |
| 8 | ACCEPTANCE_WATCH | مرحلة بعدTrigger | `IMPLEMENTED_EXACT` | `state` transition |
| 9 | FOLLOW_THROUGH | مرحلة استمرار | `IMPLEMENTED_EXACT` | `state` transition |
| 10 | ACTIVE_CONTINUATION | حالة دورة حياة | `IMPLEMENTED_EXACT` | `state` transition |
| 11 | NO_CHASE_BUT_CONTINUATION_VALID | قيد دخول | `IMPLEMENTED_EXACT` | `state` + `noChaseFlag` |
| 12 | LATE_OVEREXTENDED_EXHAUSTION | تصنيف تشخيصي | `IMPLEMENTED_PARTIAL` | `state` transition (يحتاج تأكيدًا أوسع) |
| 13 | RESET | حالة رئيسية | `IMPLEMENTED_PARTIAL` | `state` transition (شرط OI) |
| 14 | FAILURE | حزمة فشل كاملة | `IMPLEMENTED_PARTIAL` | `failurePackage` — **لا يمكن إعلانها بلا تغذية OI** (صحيح وفق R3 §14) |

> **ملاحظة معمارية:** الحالات ليست كلها متنافية في Enum واحد. `NO_CHASE` قيد دخول مستقل، و`phaseLane` يحمل الآليات الوصفية (`F7_PRECURSOR_ABSORPTION`) دون أن تصبح حالات كانونية.

## 3. مسارات OI السبعة

| # | المسار | الحالة | المكون |
|---|---|---|---|
| 1 | OI_BUILD | `IMPLEMENTED_PARTIAL` (يتطلب تغذية OI) | `oiPath := OI_BUILD` |
| 2 | OI_RETENTION / NON_COLLAPSE | `IMPLEMENTED_PARTIAL` | `oiPath := OI_RETENTION` |
| 3 | OI_RESET_REBUILD | `IMPLEMENTED_PARTIAL` | `oiPath := OI_RESET_REBUILD` |
| 4 | OI_DELAYED_CATCHUP | `IMPLEMENTED_PARTIAL` | `oiPath := OI_DELAYED_CATCHUP` |
| 5 | DELEVERAGING_RETENTION | `IMPLEMENTED_PARTIAL` | `oiPath := DELEVERAGING_RETENTION` |
| 6 | PROGRESSIVE_OI_ACCELERATION | `IMPLEMENTED_PARTIAL` | `oiPath := PROGRESSIVE_ACCELERATION` |
| 7 | POST_OI_FLUSH_PRICE_LED_IGNITION | `IMPLEMENTED_PARTIAL` | `oiPath := POST_OI_FLUSH_PRICE_LED` — السلسلة الزمنية مبسطة |

> جميع مسارات OI تخرج `NOT_AVAILABLE_IN_PINE` عندما `i_useOI = false`. لا تولد OI اصطناعي من OHLCV.

## 4. محاور السعر والبنية والزمن (A01–A26)

| المجموعة | العناصر | الحالة | المكون |
|---|---|---|---|
| Regime/Campaign (A01, A24) | ذاكرة الحلقة وحدودها | `IMPLEMENTED_PARTIAL` | متغيرات `state` + `protectedBaseBar` |
| Swing structure (A02) | قمم/قيعان higher/lower | `IMPLEMENTED_EXACT` | `ta.pivothigh`/`ta.pivotlow` |
| Quiet base (A03) | نطاق هادئ منخفض التذبذب | `IMPLEMENTED_EXACT` | `quietBase` |
| Protected base (A04) | منطقة حمائية | `IMPLEMENTED_PARTIAL` | `protectedBase` (تثبيت مبسط) |
| Higher base (A05) | قاعدة أعلى | `IMPLEMENTED_PARTIAL` | `higherBase` |
| Candidate base (A06) | قاعدة مرشحة | `IMPLEMENTED_EXACT` | `candidateBase` |
| Activation ceiling (A07) | سقف معروف مسبقًا | `IMPLEMENTED_EXACT` | `activationCeiling` |
| Continuation ceiling (A08) | سقف الموجة التالية | `NOT_FEASIBLE_IN_PINE` (جزئي) | `continuationCeiling` معلن لكن غير مستكمل |
| Compression (A09) | انكماش المدى | `IMPLEMENTED_EXACT` | `compression` |
| Ceiling pressure (A10) | اختبارات سقف متكررة | `IMPLEMENTED_EXACT` | `ceilingPressure` + `ceilingTestCount` |
| Breakout/breakdown (A11) | فصل Wick/Eclose | `IMPLEMENTED_EXACT` | `breakoutWick/Close`, `breakdownWick/Close` |
| Acceptance (A12) | إغلاق خارج النطاق | `IMPLEMENTED_PARTIAL` | `acceptedBreakout` + `acceptHoldCount` |
| Rejection (A13) | إخفاق المحافظة | `IMPLEMENTED_PARTIAL` | `failedBreakout` |
| Retest (A14) | عودة للحد المكسور | `IMPLEMENTED_PARTIAL` | `reclaimClose` |
| Failed breakdown (A15) | كسر ثم استعادة | `IMPLEMENTED_EXACT` | `failedBreakdown` |
| Failed ignition (A16) | محاولة بلا استمرار | `IMPLEMENTED_EXACT` | `failedBreakout` + `failedIgnitionPending` |
| Reclaim (A17) | استعادة عند إغلاق | `IMPLEMENTED_EXACT` | `reclaimClose` |
| Rotation/rearm (A18) | محاولة فاشلة → تجدد | `IMPLEMENTED_PARTIAL` | `F4` |
| Second wave (A19) | تجدد ضمن نفس الحلقة | `IMPLEMENTED_DIAGNOSTIC` | `B12` research |
| Overshoot (A20) | تقدم عمودي ثم رفض | `IMPLEMENTED_PARTIAL` | `failedBreakout` |
| Exhaustion (A21) | امتداد مع تراجع كفاءة | `IMPLEMENTED_PARTIAL` | `buyEfficiencyDecay` + `executionDecay` |
| Relative loss/recovery (A22) | قياس من مرساة | `IMPLEMENTED_PARTIAL` | عبر `protectedBase` |
| Multi-TF conflict (A23) | تعارض بين الفريمات | `NOT_FEASIBLE_IN_PINE` | B10 — يتطلب HTF خارجي |
| Hard episode boundary (A24) | حد الحلقة الصلب | `IMPLEMENTED_PARTIAL` | غير مستكمل بالكامل |
| Structural failure (A25) | حزمة R3 | `IMPLEMENTED_PARTIAL` | `failurePackage` |
| Entry geometry vs validity (A26) | NO_CHASE مستقل | `IMPLEMENTED_EXACT` | `noChaseFlag` |

## 5. التنفيذ واستجابة السعر (BEX01–BEX25)

| المجموعة | الحالة | المكون |
|---|---|---|
| Quote turnover / Base volume / Trades (BEX01–03) | `IMPLEMENTED_PROXY` | `vol`, `high-low` — **Trades غير متاح في OHLCV عادي** |
| Average trade size (BEX04) | `NOT_FEASIBLE_IN_PINE` | يحتاج عدد الصفقات |
| Relative baseline (BEX05) | `IMPLEMENTED_EXACT` | `ta.median` على النافذة السابقة |
| Relative volume/trades (BEX06) | `IMPLEMENTED_PROXY` | `volRel`, `rngRel` |
| Execution pulse (BEX07) | `IMPLEMENTED_PROXY` | `execPulse` — أبعاد OHLCV فقط |
| Execution cluster (BEX08) | `IMPLEMENTED_PROXY` | `execCluster` |
| Cooling (BEX09) | `IMPLEMENTED_EXACT` | `executionCooling` |
| Execution renewal (BEX10) | `IMPLEMENTED_EXACT` | `executionRenewed` |
| Signed delta (BEX11) | `IMPLEMENTED_PROXY` | `deltaProxy` — **ليست taker delta حقيقية** |
| Delta% / imbalance (BEX12) | `IMPLEMENTED_PROXY` | `deltaProxyRel` |
| CVD (BEX13) | `IMPLEMENTED_PROXY` | `cvdProxy` |
| Dual-market delta (BEX14) | `NOT_FEASIBLE_IN_PINE` | يحتاج Spot + Perp معًا |
| Positive flow weak advance (BEX15) | `IMPLEMENTED_DIAGNOSTIC` | عبر `buyEfficiencyDecay` |
| Negative flow with retention (BEX16) | `IMPLEMENTED_DIAGNOSTIC` | عبر `sellAbsorption` |
| Impact asymmetry (BEX17) | `RESEARCH_ONLY` | B03 |
| Sell/Buy efficiency decay (BEX18/19) | `IMPLEMENTED_PROXY` | `sellEfficiencyDecay`/`buyEfficiencyDecay` |
| Response residual (BEX20) | `RESEARCH_ONLY` | B01 |
| Impact regime switch (BEX21) | `IMPLEMENTED_DIAGNOSTIC` | `regimeShift` |
| Persistence decay (BEX22) | `IMPLEMENTED_PROXY` | `executionDecay` |
| Aggression vs passive (BEX23) | `NOT_FEASIBLE_IN_PINE` | يحتاج L2/tick |
| Price efficiency (BEX24) | `IMPLEMENTED_PROXY` | `impactProxy` |
| Cross-frequency execution (BEX25) | `NOT_FEASIBLE_IN_PINE` | يحتاج tick data |

## 6. OI والتموضع والمشتقات (OI01–OI34)

| المجموعة | الحالة | السبب/المكون |
|---|---|---|
| OI Quantity/Notional (OI01–02) | `IMPLEMENTED_PARTIAL` | عبر feed اختياري فقط |
| Gross vs net OI (OI03) | `NOT_FEASIBLE_IN_PINE` | يحتاج turnover + OI معًا |
| OI Build…Post-flush (OI04–10) | `IMPLEMENTED_PARTIAL` | `oiPath` engine |
| Material OI failure (OI11) | `IMPLEMENTED_PARTIAL` | `materialOIFailure` |
| Price×OI regimes (OI12–18) | `IMPLEMENTED_PARTIAL` | `priceOiRegime` |
| Global/Top L/S (OI19–22) | `NOT_FEASIBLE_IN_PINE` | لا feed تموضع |
| Crowding/consensus (OI23–24) | `NOT_FEASIBLE_IN_PINE` | F6 معطلة كانونيًا |
| Adversarial positioning (OI25) | `RESEARCH_ONLY` | F7 |
| Funding (OI26–28) | `NOT_FEASIBLE_IN_PINE` | لا feed funding |
| Basis/Premium (OI29) | `NOT_FEASIBLE_IN_PINE` | يحتاج Spot+Perp |
| Liquidation mechanics (OI30–32) | `NOT_FEASIBLE_IN_PINE` | لا realized liquidations |
| Leverage/float (OI33) | `NOT_FEASIBLE_IN_PINE` | يحتاج market cap/float |
| Options/borrow/ADL (OI34) | `NOT_FEASIBLE_IN_PINE` | غير متاح |

## 7. السيولة ودفتر الأوامر (L01–L15)

| الحالة | العناصر |
|---|---|
| `NOT_FEASIBLE_IN_PINE` | L01–L15 بالكامل — يحتاج L1/L2/L3، عمق، سبريد، OFI، sweeps. لا يمكن استدلالها علميًا من OHLCV. ذيول الشموع وحدها **ليست** دليل تصفيات أو sweep. |

## 8. الأسواق المتعددة (M01–M14)

| الحالة | العناصر |
|---|---|
| `NOT_FEASIBLE_IN_PINE` | M01–M14 — يحتاج Spot/Perp/Exchange متعددة في وقت واحد. `request.security` محدود ولا يدعم المزامنة الدقيقة. |

## 9. الأسباب الخارجية والمحفزات (E01–E22)

| الحالة | العناصر |
|---|---|
| `NOT_FEASIBLE_IN_PINE` | E01–E22 — Listings, unlocks, whale transfers, news, on-chain… لا وصول مباشر في Pine. يمكن دراسة مدخلات يدوية اختيارية فقط. |

## 10. دورة الهبوط والاستعادة (D01–D16)

| الحالة | المكون |
|---|---|
| `IMPLEMENTED_PARTIAL` | عبر `failurePackage`، `RESET`، `reclaimClose`، `scenario` (SC_C, SC_D). المنطق الهبوطي **مشتق من الأدلة** لا من عكس شروط الصعود. |

## 11. المسارات البحثية B01–B12

| المسار | الحالة | المكون |
|---|---|---|
| B01 Residual price response | `RESEARCH_ONLY` | `activeResearch := B01` |
| B02 Response regime shift | `RESEARCH_ONLY` | `regimeShift` |
| B03 Impact asymmetry | `RESEARCH_ONLY` | `B03` |
| B04 Sell efficiency decay | `RESEARCH_ONLY` | `sellEfficiencyDecay` |
| B05 Buy efficiency decay | `RESEARCH_ONLY` | `buyEfficiencyDecay` |
| B06 Quiet price discovery | `RESEARCH_ONLY` | `B06` |
| B07 Failed breakdown recovery | `RESEARCH_ONLY` | `failedBreakdown` |
| B08 Post-peak recovery | `RESEARCH_ONLY` | `B08` |
| B09 Repricing without OI | `RESEARCH_ONLY` | `B09` |
| B10 Multi-TF conflict | `NOT_FEASIBLE_IN_PINE` | يحتاج HTF |
| B11 Execution persistence decay | `RESEARCH_ONLY` | `executionDecay` |
| B12 Second-wave reactivation | `RESEARCH_ONLY` | `B12` |

## 12. الادعاءات المستبعدة (RETIRED — Hard Ban)

| الادعاء | المعاملة |
|---|---|
| OI↑ = smart money / OI↓ = هبوط | `RETIRED` — غير مستخدم كشرط تفعيل |
| L/S↓ = صعود / Long consensus = صعود | `RETIRED` |
| Taker buy = تجميع / Taker sell = هبوط | `RETIRED` |
| Spike = شراء | `RETIRED` |
| Funding سلبي شرط مسبق | `RETIRED` |
| Negative CVD + صعود = امتصاص مثبت | `RETIRED` |
| Deposit = بيع / Withdrawal = تجميع | `RETIRED` |
| Heatmap = realized liquidation | `RETIRED` |
| Failed breakout = نهاية الحلقة | `RETIRED` |
| السعر المرتفع = Short | `RETIRED` |
| ARMED/PREMOVE = احتمال ربح | `RETIRED` — يظهر كحالة أهلية فقط |

## 13. ملخص التغطية

| الفئة | الإجمالي | مُنفَّذ | جزئي/Proxy | تشخيصي/بحثي | غير ممكن | مستبعد |
|---|---|---|---|---|---|---|
| العائلات | 7 | 0 | 5 | 2 | 0 | 0 |
| الحالات | 14 | 9 | 5 | 0 | 0 | 0 |
| مسارات OI | 7 | 0 | 7 | 0 | 0 | 0 |
| البنية A | 26 | 8 | 12 | 2 | 4 | 0 |
| التنفيذ BEX | 25 | 4 | 10 | 4 | 7 | 0 |
| OI | 34 | 0 | 10 | 1 | 23 | 0 |
| السيولة L | 15 | 0 | 0 | 0 | 15 | 0 |
| الأسواق M | 14 | 0 | 0 | 0 | 14 | 0 |
| الخارجي E | 22 | 0 | 0 | 0 | 22 | 0 |
| الهبوط D | 16 | 0 | 16 | 0 | 0 | 0 |
| البحث B | 12 | 0 | 0 | 11 | 1 | 0 |
| **الإجمالي** | **202** | **21** | **50** | **20** | **86** | **11** |

> **الخلاصة الصادقة:** نحو 10% تنفيذ كامل، 25% جزئي أو Proxy، 10% تشخيصي/بحثي، و43% غير ممكن داخل Pine بسبب قيود البيانات. هذه ليست نسبة نجاح تنبئي — بل نسبة تغطية معرفية برمجية.
