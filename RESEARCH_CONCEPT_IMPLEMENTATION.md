# RESEARCH_CONCEPT_IMPLEMENTATION.md

> **BLACK JOHN PRO — تنفيذ الطبقة البحثية (B01–B12 + F7 + المرشحات)**

## مبدأ السلطة الصارم

الطبقة البحثية تعرض فرضيات قابلة للرصد داخل **Research Mode** فقط. هي **لا تغير**:
- الحالات التشغيلية الكانونية
- ترتيبها أو أسبقيتها
- شروط تفعيل العائلات F1–F6

أي ترقية لفرضية إلى قاعدة تشغيلية تتطلب موافقة المالك + تحقق مستقل out-of-sample.

## المسارات البحثية B01–B12

| ID | الاسم | التعريف العملي | المكون البرمجي | الحالة |
|---|---|---|---|---|
| B01 | Residual Price Response | عائد مشروط بالتدفق والسيولة والتقلب vs الخط الأساسي | `impactProxy` + مقارنة | `RESEARCH_ONLY` |
| B02 | Response Regime Shift | تغير معامل أثر التدفق مع الزمن | `regimeShift` (تبدل إشارة Impact) | `RESEARCH_ONLY` |
| B03 | Impact Asymmetry | استجابة السعر للشراء تختلف عن البيع | مقارنة `buyImpact` vs `sellImpact` | `RESEARCH_ONLY` |
| B04 | Sell Efficiency Decay | أثر البيع يتناقص عبر نوافذ بينما الحماية قائمة | `sellEfficiencyDecay` | `RESEARCH_ONLY` |
| B05 | Buy Efficiency Decay | ارتفاع الشراء وتناقص أثره | `buyEfficiencyDecay` | `RESEARCH_ONLY` |
| B06 | Quiet Price Discovery | بناء هادئ بلا نبضة سابقة | `quietBase and OI build and not execPulse` | `RESEARCH_ONLY` |
| B07 | Failed Breakdown Recovery | استعادة بعد failed breakdown | `failedBreakdown` | `RESEARCH_ONLY` |
| B08 | Post-Peak Recovery | استعادة بعد قمة مرفوضة | `close < ceiling and close > open` | `RESEARCH_ONLY` |
| B09 | Repricing Without OI Expansion | إعادة تسعير قبل نمو OI | `breakoutClose and OI flat` | `RESEARCH_ONLY` |
| B10 | Multi-TF Structural Conflict | تعارض بنيوي بين الفريمات | يتطلب HTF خارجي | `NOT_FEASIBLE_IN_PINE` |
| B11 | Execution Persistence Decay | اضمحلال نبض وأثر | `executionDecay` | `RESEARCH_ONLY` |
| B12 | Second-Wave Reactivation | تجدد اختراق ضمن نفس الحلقة | `execPulse during continuation` | `RESEARCH_ONLY` |

## F7 — Adversarial OI Repricing (تشديد خاص)

F7 عائلة بحثية وفق اعتبارها الأصلي. تنفيذها داخل الطبقة التشخيصية فقط:

```pine
// Precursor: before qualifying reclaim closes
bool f7Precursor = sellPressure > volMed and oiCoherent
    and not breakdownClose and low >= protectedBase - protTol
    and not reclaimClose
// Research annotation: only after closed reclaim
bool f7Research = sellPressure > volMed and oiCoherent
    and reclaimClose and not failurePackage
```

**قواعد حاسمة:**
- `f7Precursor` يُصدر تحت حالة كانونية موجودة (`EXEC_ANOMALY_WATCH` أو `PREMOVE_BUILDUP`) + flag only.
- `f7Research` earliest point هو بعد closed reclaim.
- لا negative funding مطلوب للاكتشاف أو ARMED promotion.
- لا Persistent taker-buy dominance مطلوب.
- Invalidation: accepted structural breakdown، material OI failure، failed reclaim، short crowding فقط، أو اعتماد على print منفرد.

## مرشحات EDGE LAB (15 مجموعة)

سجل EDGE LAB يحتوي 77 عنصرًا مرشحًا في 15 مجموعة بحثية (F01–F15). **هذه ليست معرّفات F1–F7 الكانونية.**

| المجموعة | الموضوع | الحالة |
|---|---|---|
| F01 | تحضير بعد نبضة | `RESEARCH_ONLY` (عبر B-series) |
| F02 | الشرارة | `RESEARCH_ONLY` |
| F03 | احتفاظ واستعادة | `RESEARCH_ONLY` |
| F04 | عدم تماثل الأثر | `RESEARCH_ONLY` (B03) |
| F05 | انتقال المحركات | `RESEARCH_ONLY` (B02) |
| F06 | Basis | `NOT_FEASIBLE_IN_PINE` |
| F07 | تموضع وتمويل | `NOT_FEASIBLE_IN_PINE` |
| F08 | فشل وتشبع | `RESEARCH_ONLY` (B04/B05) |
| F09 | تجدد سيولة | `NOT_FEASIBLE_IN_PINE` |
| F10 | إعادة تسعير بين المنصات | `NOT_FEASIBLE_IN_PINE` |
| F11 | سلامة | `RESEARCH_ONLY` |
| F12 | أحداث ومعروض | `NOT_FEASIBLE_IN_PINE` |
| F13 | Spot buy مع Q↓ وسعر هادئ | `NOT_FEASIBLE_IN_PINE` |
| F14 | قيود وصول المعروض | `NOT_FEASIBLE_IN_PINE` |
| F15 | اختلال متعدد الأسواق | `NOT_FEASIBLE_IN_PINE` |

## فرضيات OSC–SP–DRT

- **OSC** (Suppy Accessibility): فرضية مستقلة غير معايرة.
- **SP** (Spot Premium): يحتاج Spot+Perp متزامن — `NOT_FEASIBLE_IN_PINE`.
- **DRT** (Derivatives Regime Transition): طور لاحق بعد توسع Q — `RESEARCH_ONLY` كفكرة، غير منفذة.

> دراسة INIT26 وحدها لا تكفي. لا نستخدم انتقال DRT اللاحق كسبب معلوم قبل النبضة.

## P01 Pilot

- 24 عقدًا، 64 نبضة بعد إزالة التكرار.
- 2 UP، 13 DOWN، 49 TIMEOUT وفق barrier دراسة.
- **لا ميزة تداولية مثبتة.** هذا ليس إحصاءً كونيًا.

## ضوابط البحث المعتمدة

| الضابط | الوصف |
|---|---|
| Matched failed controls | مقارنة مع حالات فاشلة مطابقة |
| Walk-forward | تقسيم زمني Development/Validation/Holdout |
| Holdout untouched | مجموعة اختبار لم تُلمس |
| Ablation | إزالة كل عائلة لقياس أثرها |
| Purge/embargo | لمنع تسرب معلومات بين الفترات |
| Event clustering | منع تكرار القواعد في نفس الحالة كعينات مستقلة |
| First-close barrier | حد أدنى نظري للتوفر |
| MFE/MAE | بدل عائد منفذ |
| Coverage & abstention | الإبلاغ عن النقص والامتناع |

> **ممنوع:** نسبة نجاح دون عينة ومخرجات فاشلة. لا calibration احتمال من حالة واحدة.

## وضع Research Mode

```pine
input.bool i_research = input.bool(false, "Research Mode: B01–B12 + F7 annotations")
```

عند `i_research = false`:
- لا تُحسب أو تُعرض أي مخرجات B-series أو F7.
- الحالات الكانونية تعمل بشكل مستقل تمامًا.

عند `i_research = true`:
- تُعرضannotations B-series و F7 بصريًا.
- **تبقى منفصلة تمامًا** عن منطق State/Family/Ranking.
