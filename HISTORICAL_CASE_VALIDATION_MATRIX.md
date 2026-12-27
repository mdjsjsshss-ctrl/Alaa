# HISTORICAL_CASE_VALIDATION_MATRIX.md

> **BLACK JOHN PRO — مصفوفة التحقق من الحالات التاريخية (29 عملة)**

## مبدأ التحويل

من أطلس الحالات (29 ملف عملة) نستخرج:
- تسلسل الأحداث
- الآليات السببية المحتملة
- أدلة التحضير
- تغير التنفيذ والاستجابة
- سلوك OI
- تغير المحرك
- الفشل والاستعادة
- الحالات التي بدت إيجابية ظاهريًا ثم انهارت
- الحالات التي استمرت رغم فقد بعض الأدلة التقليدية
- الأسباب البدلة والتفسيرات المتعارضة
- المؤشرات المبكرة القابلة للرصد وقت الحدث

> **محظور:** كتابة شروط مخصصة لأسماء العملات (MOVE, EVAA, FIGHT…) لتحسين النتائج التاريخية. نستنبط **آليات عامة** قابلة للتطبيق على أصول مستقلة.

## سجل الحالات والميكانيزمات المستخرجة

| العملة | الميكانيزمات الموثقة | الدروس العامة المستخرجة |
|---|---|---|
| MOVE | احتفاظ قبل الشرارة، OI متأخر ثم توسع استثنائي، فرق Spot/Perp، funding سالب شديد، رفض قمة مع انكشاف باقٍ |Delayed OI Catch-Up ممكن؛ Spot leadership يحتاج دليل مستقل |
| IOTX | إدراج إضافي، صدمة قبل فتح سوق، تبدل delta حسب الدقة، OI يلحق الحدث |Cross-frequency execution يغير الإشارة؛ timing لا يثبت قيادة |
| ALLO | سعر يتقدم قبل OI، دلتا سالبة بسوقين، تجدد تنفيذ ثم توسع |Price-led moves بدون OI expansion مسبق ممكنة |
| TAKE | انهيار وفشل واستعادة، price↓ Q↑، ضغط بيع مستمر |Price↓+OI↑ ليس long liquidation بالضرورة |
| STAR | قيعان متصاعدة، سعر↑ delta−، OI قبل الشرارة ↓ |Deleveraging retention يمكن أن يسبق حركة |
| TRUST | هبوط ثم استعادة، بناء Q أثناء هبوط، احتفاظ تحت delta سالب |Retention تحت ضغط بيع ممكن |
| ZETA | ترحيل شبكة، فشل محاولات واحتفاظ OI، توسع ثم انكماش Q أثناء صعود |External events (network migration) سياق مستقل |
| EDEN | انهيار دون تقلص مماثل في OI، بناء مراكز وتقدم سعر |OI لا ينعكس دائمًا مع السعر |
| ESPORTS | انهيار وانكماش ثم فشل صعود رغم تلاقي Q/delta/LSR |تلاقي عدة مؤشرات لا يضمن النجاح |
| JELLYJELLY | هبوط مع OI↑، صعود delta−، نبضة مرفوضة، قاعدة أعلى |Failed breakout لا يعني نهاية الحلقة |
| POWER | صعود كبير من قاع، استعادة رغم delta−، OI↑ وLSR↓ |LSR↓ مع صعود يمكن أن يعني short buildup |
| WOO | هبوط مع زيادة Q، تقدم سعر مع Q↓، محاولة فاشلة |Price↑+OI↓ متوافق مع covering |
| XAN | فشل ثم قاعدة أعلى، OI مسطح ثم اتساع |OI flat ثم catch-up نمط متكرر |
| ICNT | انهيار وارتداد وفشل، unlock مجدول دون بيع مثبت |Token unlock موعد ≠ بيع مؤكد |
| CKB | سياق تحذير أمني، توسع عبر أسواق، Q build مبكر ثم فشل |Security events سياق مستقل عن التنفيذ |
| MEME | إدراج وصدمة متزامنة، Q يتقلص سابقًا ثم يلحق |Listing shocks مسار خارجي مستقل |
| FIGHT | انضغاط مع Q شبه ثابت، نبضات سابقة، تسارع OI لاحق |Quiet compression قد يسبق توسع OI |
| WLFI | انهيار نسبي واسع، تدهور سابق مع OI↑ وdelta− |Downtrend مع OI build يمكن أن يكون توزيعًا |
| TAG | نبضة أولى فاشلة ثم احتفاظ وإعادة محاولة |Failed first ignition → rearm نمط شائع |
| EVAA | انهيار سابق ثم استعادة، failed breakdown، repricing مع Q↓ |Failed breakdown recovery ممكن |
| O | staking/launch context، سعر↑ Q↑ delta−، تمويل لاحق |Funding سلبي لاحق ليس سببًا سابقًا |
| THE | نبضة فاشلة صباحًا، انكماش Q قبل الشرارة، اختراق واستعادة |Local lead لا يثبت قيادة عالمية |
| COOKIE | استعادة بعد shared drawdown، Spot delta موجب مقابل Perp سالب |Dual-market delta divergence ممكن |
| PORTAL | بيع غالب وفشل أثره، انفجار تنفيذ، تصفيات Short مرصودة جزئيًا |Sell pressure failed impact → squeeze محتمل |
| BULLA | قاعدة بعد unwind، توسع وانكماش متناوبان، رفض قمة |Phase switches بين expansion/contraction شائعة |
| INIT | قيود وصول محتملة وعلاوة Spot، Q↓ وSpot flow قبل الحركة |Supply accessibility فرضية مستقلة |
| AT | نمو Q مع انخفاض notional، Spot delta موجب أثناء هبوط |OI quantity vs notional divergence مهم |
| BIGTIME | نبضات مرفوضة مع بقاء Q، نطاق أعلى، علاوة Spot |Rejected pulses مع OI retention نمط متكرر |
| MANTRA | نزف مع Q build لا تجميع ناجح، تمويل سالب لاحق |OI build أثناء downtrend ليس تجميعًا ناجحًا |

## الحالات التي بدت إيجابية ظاهريًا ثم انهارت

| العملة | الظاهري | السبب الحقيقي |
|---|---|---|
| MOVE | صعود + OI ضخم | رفض قمة مع OI مرتفع → هشاشة استمرار |
| IOTX | إدراج + صعود ضخم | رفض واستعادة ناقصة رغم OI مرتفع |
| ESPORTS | تلاقي Q/delta/LSR | فشل صعود رغم تلاقي المؤشرات |
| WOO | تقدم سعر مع Q↓ | محاولة فاشلة رغم الظاهر الإيجابي |
| BIGTIME | نبضات + نطاق أعلى | رفض متكرر عند القمة |

## الحالات التي استمرت رغم فقد الأدلة التقليدية

| العملة | الدليل المفقود | ما جعله يستمر |
|---|---|---|
| ALLO | OI expansion مسبق | price-led recovery + renewed execution |
| EVAA | دلتا كافية | failed breakdown recovery + Q↓ repricing |
| STAR | OI build مسبق | higher lows + retention تحت delta سالب |

## آليات عامة مستخرجة (ليست قواعد مخصصة)

| الآلية العامة | الحالات الداعمة | التمثيل البرمجي |
|---|---|---|
| Delayed OI Catch-Up | MOVE, ALLO, XAN | `OI_DELAYED_CATCHUP` path |
| Deleveraging Retention | STAR, EVAA, WOO | `DELEVERAGING_RETENTION` path |
| Failed Ignition → Rearm | TAG, JELLYJELLY | F4 / `failedIgnitionPending` |
| Price-led Ignition post-flush | MOVE, THE | `POST_OI_FLUSH_PRICE_LED` path |
| Cross-market divergence | COOKIE, IOTX | `NOT_FEASIBLE_IN_PINE` (يحتاج بيانات متعددة) |
| Rejected pulse with OI retention | BIGTIME, PORTAL | Scenario B diagnosis |
| OI quantity vs notional divergence | AT | فصل Kميت/Notional في المحرك |

## حدود التحقق

- هذه **case observations** أرشيفية، وليست أدلة تنبئية.
- لا OOS validation، لا walk-forward، لا calibration.
- الأرقام التاريخية نُقلت على درجتها الأصلية من الأطلس، دون إعادة تحقق مستقل.
- `available_at` التاريخي غالبًا مجهول → لا ادعاء بإشارة سابقة.
