# STATE_TRANSITION_MATRIX.md

> **BLACK JOHN PRO — مصفوفة انتقالات الحالة البنيوية**

## طبيعة الأسماء الـ14 (ليست كلها حالات متنافية)

| الاسم | الطبيعة الأصلية | التمثيل البرمجي |
|---|---|---|
| OBSERVATION | حالة رئيسية (افتراضية) | `BJState.OBSERVATION` |
| EXECUTION_ANOMALY_WATCH | حالة مراقبة | `BJState.EXEC_ANOMALY_WATCH` |
| PREMOVE_BUILDUP | حالة تحضير/مراقبة | `BJState.PREMOVE_BUILDUP` |
| ARMED | حالة أهلية (ليست احتمالًا) | `BJState.ARMED` |
| ARMED_ROTATION | حالة رئيسية (rearm) | `BJState.ARMED_ROTATION` |
| NEAR_IGNITION | حالة انتقالية | `BJState.NEAR_IGNITION` |
| LIVE_IGNITION | حالة رئيسية (trigger) | `BJState.LIVE_IGNITION` |
| ACCEPTANCE_WATCH | مرحلة بعد trigger | `BJState.ACCEPTANCE_WATCH` |
| FOLLOW_THROUGH | مرحلة استمرار | `BJState.FOLLOW_THROUGH` |
| ACTIVE_CONTINUATION | حالة دورة حياة | `BJState.ACTIVE_CONTINUATION` |
| NO_CHASE_BUT_CONTINUATION_VALID | **قيد دخول** (ليس حالة) | `state` + `noChaseFlag` |
| LATE_OVEREXTENDED_EXHAUSTION | **تصنيف تشخيصي** | `BJState.LATE_OVEREXTENDED` |
| RESET | حالة رئيسية | `BJState.RESET` |
| FAILURE | حزمة فشل كاملة | `BJState.FAILURE` |

> **قرار معماري:** `NO_CHASE` يبقى قيدًا على الدخول مستقلًا عن حالة الحلقة، ولا يمحو استمرارها. الآليات الوصفية (`BUILD`, `ABSORPTION`, `F7_PRECURSOR_ABSORPTION`) تُحفظ في `phaseLane` ولا تُصدر كحالات.

## مصفوفة الانتقالات المسموحة

| # | من | إلى | الشرط (الأدلة) | الأسبقية |
|---|---|---|---|---|
| T01 | أي | **FAILURE** | Base Loss + Failed Reclaim + Material OI Failure + Execution Contraction (الكل معًا) |Highest |
| T02 | أي | **LIVE_IGNITION** | F1: protected structure + closed breakout + acceptance + execution expansion + coherent OI + no failure | High |
| T03 | LIVE_IGNITION | **ACCEPTANCE_WATCH** | trigger base survives + execution/OI valid | High |
| T04 | ACCEPTANCE_WATCH/LIVE | **FOLLOW_THROUGH** | higher bases + continued acceptance + active execution/OI | Medium |
| T05 | FOLLOW_THROUGH/ACCEPTANCE | **ACTIVE_CONTINUATION** | latest base survives + renewed execution + coherent OI | Medium |
| T06 | أي | **NEAR_IGNITION** | F2: ARMED + ceiling pressure + controlled pullbacks + renewed execution | High |
| T07 | أي | **ARMED_ROTATION** | F4: failed attempt + base survives + OI coherent + execution returns | Medium |
| T08 | أي | **ARMED** | protected structure + coherent OI + meaningful repeated execution | Low |
| T09 | أي | **PREMOVE_BUILDUP** | quiet/compressed structure or candidate base | Low |
| T10 | أي | **EXEC_ANOMALY_WATCH** | abnormal sell execution without survival package | Low |
| T11 | أي | **RESET** | controlled flush + broader structure valid + rebuilding possible | Medium |
| T12 | ACTIVE_CONTINUATION | **LATE_OVEREXTENDED** | extension + execution deterioration (not price rise alone) | Medium |
| T13 | ACTIVE_CONTINUATION | **NO_CHASE_CONT_VALID** | structure valid + entry geometry poor (flag only) | Low |
| T14 | أي | **OBSERVATION** | default when no evidence package (not from FAILURE) | Lowest |

## قواعد غير قابلة للكسر

1. **لا مسار زمني خطي إلزامي.** يمكن الفشل المبكر، الاستعادة، إعادة التنشيط، وموجات متعددة داخل الحلقة نفسها.
2. **FAILURE يتطلب الحزمة الكاملة.** أي مكون منفرد لا يكفي. مع غياب OI feed، `materialOIFailure = false` → FAILURE لا يمكن إعلانه (صحيح وفق R3 §14).
3. **NO_CHASE لا يمحو LIVE/continuation.** إنه يصف عدم تناسب الدخول الحالي فقط.
4. **BUILD و ABSORPTION ليسا حالات.** يُصدран فقط كـ `phaseLane`.
5. **F7_PRECURSOR_ABSORPTION ليس حدث F7** حتى إغلاق reclaim مؤهل.
6. **عدم تحول pullback مؤقت إلى فشل** بينما القاعدة المحمية صامدة أو مستعادة promptly.

## دعم الفشل المبكر وإعادة التنشيط

- `failedIgnitionPending` flag يتتبع المحاولات الفاشلة دون إنهاء الحلقة.
- `reclaimClose` يسمح بالعودة من RESET أو من failure partial.
- `F4` (rearm) يسمح بـ `ARMED_ROTATION` بعد فشل أول.
- `B12` (research) يرصد Second-wave reactivation دون ترقية كانونية.
