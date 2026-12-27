# CANONICAL_FAMILY_IMPLEMENTATION.md

> **BLACK JOHN PRO — تنفيذ العائلات الكانونية F1–F6 + الفرضية البحثية F7**

## مبدأ السلطة

فقط العائلات F1–F6 قد توفر أدلة تنبؤية/أولوية mission. F7 هي **annotation بحثي فقط** بلا سلطة ترتيب مستقلة. أي حالة كانونية لا تتولد إذا كان أحد الأدلة الإلزامية مفقودًا.

## F1 — LIVE_TRIGGER / LIVE_IGNITION (CORE)

**المتطلبات السبعة (کلها إلزامية):**

| # | الشرط | المتغير البرمجي |
|---|---|---|
| 1 | بنية ما قبل Trigger / محمية صالحة | `not na(protectedBase) and low >= protectedBase - protTol` |
| 2 | كسر أو استعادة مستوى التنشيط | `breakoutClose or reclaimClose` |
| 3 | شمعة مغلقة تقبل خارج النطاق — ليست Wick | `acceptedBreakout or (breakoutClose and close > activationCeiling)` |
| 4 | توسع تنفيذ نسبي مادي (Trades + Quote Volume) | `execPulse and volRel >= i_pulseMult` (PROXY) |
| 5 | قبول/إزاحة سعرية ملائمة | `close > open and priceRet > 0` |
| 6 | مسار OI متماسك صالح | `oiCoherent` |
| 7 | لا فشل بنيوي / حزمة فشل كاملة | `not failurePackage` |

**الكود:**
```pine
bool F1 = f1Structure and f1Breakout and f1Accept and f1Execution
       and f1Price and oiCoherent and f1NoFailure
```

> توسع OI **لا يحتاج** أن يسبق Trigger. Delayed OI Catch-Up مسموح.

## F2 — NEAR_IGNITION (CORE TRANSITION)

**المتطلب:** `ARMED structural package + repeated ceiling pressure + smaller/controlled pullbacks + renewed execution + protected base + coherent OI`

| العنصر | المتغير |
|---|---|
| ARMED structure | `armedStructure` (protected + ceiling + box height ≥ ATR) |
| Ceiling pressure متكرر | `ceilingPressure` (`ceilingTestCount >= i_ceilTests`) |
| Pullbacks مضبوطة | `controlledPullback` |
| تجدد تنفيذ | `executionRenewed` |
| قاعدة محمية | `not na(protectedBase)` |
| OI متماسك | `oiCoherent` |

> قرب السقف وحده غير كافٍ. انخفاض OI سابق مسموح فقط إذا كانت علاقة Price/OI متماسكة والبنية صامدة.

## F3 — N2 HIGHER_BASE_SELL_PRESSURE_ABSORPTION

**التسلسل المطلوب:**
```
Higher Base / Protected Structure
+ Aggressive Sell Pressure / Sell Execution
+ No proportional structural breakdown
+ price retains/reclaims after the sell pressure
+ renewed/continuing execution
+ coherent OI when available
→ N2_HIGHER_BASE_SELL_PRESSURE_ABSORPTION
```

| العنصر | المتغير |
|---|---|
| Higher base نشط | `higherBaseActive` |
| ضغط بيع عدواني | `sellAbsorption` (sellPressure > baseline × mult) |
| لا كسر متناسب | `not breakdownClose` |
| احتفاظ/استعادة | `reclaimClose or low >= protectedBase - protTol` |
| تجدد تنفيذ | `executionRenewed` |
| OI متماسك | `oiCoherent` |

> ضغط البيع نفسه **ليس صعوديًا**. الإشارة لأن الأثر الهبوطي المتوقع فشل والبنية صامدة.

## F4 — FAILED_IGNITION_REARM / ARMED_ROTATION

**التسلسل الزمني:**
```
Execution Attempt / Failed Ignition
→ Protected Base Survives or Reclaims
→ OI remains coherent or rebuilds
→ Execution Returns
→ Second Test / Re-Arm
```

| العنصر | المتغير |
|---|---|
| محاولة فاشلة سابقة | `failedIgnitionPending` (يُحدد عند `failedBreakout`) |
| القاعدة صامدة/مستعادة | `low >= protectedBase - protTol or reclaimClose` |
| OI متماسك/معاد بناؤه | `oiCoherent` |
| عودة التنفيذ | `executionRenewed` |

> فشل أول ignition ليس فشلًا للحملة بحد ذاته. لا episode جديد إلا بحد بنيوري صلب.

## F5 — SELL_PRESSURE_RECLAIM

**المتطلب:** `Sell Execution → No Structural Breakdown → Fast/Controlled Reclaim → Coherent OI → Renewed Execution`

| العنصر | المتغير |
|---|---|
| تنفيذ بيع | `sellPressure > volMed` |
| لا كسر بنيوي | `not breakdownClose` |
| استعادة سريعة/مضبوطة | `reclaimClose` |
| OI متماسك | `oiCoherent` |
| تجدد تنفيذ | `executionRenewed` |

> N2 هو النسخة عالية الجودة من هذه العائلة على قاعدة أعلى.

## F6 — N1 QUIET_CROWDING_COMPRESSION

**المتطلب:**
```
Price Compression / Retained Quiet Structure
+ Execution Quiet/Cooling relative to symbol baseline
+ verified long-heavy positioning consensus across valid layers
+ no structural failure
→ QUIET_CROWDING_COMPRESSION
```

| العنصر | المتغير | الحالة |
|---|---|---|
| انضغاط هادئ | `quietBase` | ✅ |
| execution cooling | `executionCooling` | ✅ |
| **إجماع Long متحقق** | `positioningVerified` | ❌ `NOT_AVAILABLE_IN_PINE` |
| لا فشل | `not failurePackage` | ✅ |

> **نتيجة صادقة:** `positioningVerified` دائمًا `false` لأن Pine لا يملك feed تموضع (Global/Top L/S). لذلك **F6 لا يمكن تفعيلها كانونيًا** في هذه النسخة. تُعلن كقيود بيانات، لا كميزة منقوصة.

## F7 — ADVERSARIAL_OI_REPRICING (RESEARCH ONLY)

**بوابة التحقق الصارمة:**
- F7 **ليست** عائلة تنبئية مستقلة لـ24h.
- **صفر** أولوية mission-ranking مستقلة.
- قد تُصدر فقط كـ **annotation** ملحق بحالة كانونية قائمة.
- LIVE_IGNITION / NEAR_IGNITION / N2 / REARM يجب أن تستوفي قواعدها independently.

**الحزمة السببية المطلوبة:**
```
Reset / Protected Base / Failed Breakdown Context
+ OI Build/Retention/Reset-Rebuild/Progressive Acceleration
+ repeated aggressive sell execution or short-skewed positioning
+ expected downside impact fails (price refuses proportional breakdown)
+ at least one structural reclaim / higher-base acceptance
+ no complete FAILURE package
→ F7_ADVERSARIAL_OI_REPRICING_RESEARCH (annotation only)
```

| المتغير | المعنى |
|---|---|
| `f7Precursor` | ضغط بيع + OI متماسك + فشل أثر هابط + **لا reclaim بعد** → precursor flag فقط |
| `f7Research` | نفس + **reclaim مغلق** → earliest research annotation point |

> **الثوابت الصارمة:** `BUILD` و `ABSORPTION` mechanics وصفية، **ليستا حالات** كانونية. قبل reclaim، تُصدر حالة كانونية موجودة + flag `F7_PRECURSOR_ABSORPTION`. لا ترقية، لا ترتيب، لا عدّ كحدث F7.

## شجرة القرار الكانونية

```
if failurePackage → FAILURE
elif F1 → LIVE_IGNITION
elif F2 → NEAR_IGNITION
elif F3 → (N2 flag on current state)
elif F4 → ARMED_ROTATION
elif F5 → (reclaim flag on current state)
elif F6 → (disabled: positioning unavailable)
else → context states (ARMED / PREMOVE / OBSERVATION / etc.)
```

** Precedence:** F1 > F2 > F3 > F4 > F5 > F6. لا score موحد يتجاوز هرمية الحالة/العائلة.
