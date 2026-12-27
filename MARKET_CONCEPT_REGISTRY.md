# MARKET_CONCEPT_REGISTRY.md

> **BLACK JOHN PRO — سجل مفاهيم السوق**
> فهرس مرجعي لكل مفهوم تحليلي مع تعريفه وسلطته ومصدره.

## سلطات المعرفة (8 طبقات)

| # | الطبقة | الوصف | السلطة التشغيلية |
|---|---|---|---|
| 1 | CANONICAL | قواعد Lean R3 المعتمدة | ✅ حاكمة |
| 2 | DATA_MEASURE | مقاييس وصيغ حسابية | ⚠️ بيانات فقط |
| 3 | DIAGNOSTIC | مفاهيم تشخيصية | ℹ️ تشخيصية |
| 4 | CONTEXT | أدلة سياقية | ℹ️ سياقية |
| 5 | CASE_OBSERVATION | ملاحظات حالات تاريخية | 📚 أرشيفية |
| 6 | CANDIDATE_RULE | قواعد بحثية مرشحة | 🔬 بحثية فقط |
| 7 | RETIRED | قواعد/ادعاءات مستبعدة | ⛔ محظورة |
| 8 | UNAVAILABLE | تتطلب بيانات غير متوفرة | 🚫 غير ممكن |

## سجل المفاهيم وفق الطبيعة البرمجية

### Features (خصائص مشتركة)
| Concept ID | الاسم | السلطة | المكون |
|---|---|---|---|
| FEAT-01 | Relative Volume | DATA_MEASURE | `volRel` |
| FEAT-02 | Relative Range | DATA_MEASURE | `rngRel` |
| FEAT-03 | ATR-normalized range | DATA_MEASURE | `rangeAttr` |
| FEAT-04 | Signed delta Proxy | DATA_MEASURE (PROXY) | `deltaProxy` |
| FEAT-05 | CVD Proxy | DATA_MEASURE (PROXY) | `cvdProxy` |
| FEAT-06 | Price impact Proxy | DATA_MEASURE (PROXY) | `impactProxy` |

### Metrics (مقاييس)
| Concept ID | الاسم | السلطة | المكون |
|---|---|---|---|
| MET-01 | Symbol baseline median (24) | DATA_MEASURE | `ta.median(vol, 24)` |
| MET-02 | Extended context (72) | DATA_MEASURE | `i_baseExtended` |
| MET-03 | OI change % | DATA_MEASURE | `oiChangePct` |
| MET-04 | Execution persistence | DIAGNOSTIC | `execPersistence` |

### Detectors (كاشفات)
| Concept ID | الاسم | السلطة | المكون |
|---|---|---|---|
| DET-01 | Execution pulse | CANONICAL (PROXY) | `execPulse` |
| DET-02 | Execution cluster | CANONICAL (PROXY) | `execCluster` |
| DET-03 | Compression | DIAGNOSTIC | `compression` |
| DET-04 | Quiet base | DIAGNOSTIC | `quietBase` |
| DET-05 | Ceiling pressure | CANONICAL | `ceilingPressure` |
| DET-06 | Breakout (closed) | CANONICAL | `breakoutClose` |
| DET-07 | Breakdown (closed) | CANONICAL | `breakdownClose` |
| DET-08 | Reclaim | CANONICAL | `reclaimClose` |
| DET-09 | Failed breakdown | DIAGNOSTIC | `failedBreakdown` |
| DET-10 | Failed breakout | DIAGNOSTIC | `failedBreakout` |
| DET-11 | Acceptance | CANONICAL | `acceptedBreakout` |
| DET-12 | Sell absorption | DIAGNOSTIC | `sellAbsorption` |

### Temporal Sequences (تسلسلات زمنية)
| Concept ID | الاسم | السلطة | المكون |
|---|---|---|---|
| SEQ-01 | POST_OI_FLUSH_PRICE_LED chain | CANONICAL | `oiPath := POST_OI_FLUSH_PRICE_LED` |
| SEQ-02 | Failed ignition → rearm | CANONICAL | `failedIgnitionPending` + F4 |
| SEQ-03 | Second wave | CANDIDATE_RULE | B12 research |

### Structural Anchors (مراسي بنيوية)
| Concept ID | الاسم | السلطة | المكون |
|---|---|---|---|
| ANC-01 | Candidate base | DIAGNOSTIC | `candidateBase` |
| ANC-02 | Protected base | CANONICAL | `protectedBase` |
| ANC-03 | Higher base | CANONICAL | `higherBase` |
| ANC-04 | Activation ceiling | CANONICAL | `activationCeiling` |
| ANC-05 | Continuation ceiling | DIAGNOSTIC | `continuationCeiling` (جزئي) |

### Evidence Contracts (عقود الأدلة)
| Concept ID | الاسم | السلطة | المكون |
|---|---|---|---|
| EVID-01 | Closed candles only | CANONICAL | `barstate.isconfirmed` gates |
| EVID-02 | No lookahead (pivot confirmation) | CANONICAL | `ta.pivot*[L,R]` |
| EVID-03 | Current bar never in own baseline | CANONICAL | baseline on prior bars |
| EVID-04 | 0 ≠ missing | CANONICAL | `na()` handling |
| EVID-05 | OI Quantity primary, Value secondary | CANONICAL | `oiQty` only |

### State Transitions (انتقالات الحالة)
| Concept ID | From → To | الشرط |
|---|---|---|
| ST-01 | * → LIVE_IGNITION | F1 كامل |
| ST-02 | LIVE_IGNITION → ACCEPTANCE_WATCH |_base survives + OI coherent |
| ST-03 | ACCEPTANCE_WATCH → FOLLOW_THROUGH | accepted breakout + pulse |
| ST-04 | * → NEAR_IGNITION | F2 كامل |
| ST-05 | * → ARMED_ROTATION | F4 كامل |
| ST-06 | * → ARMED | armed structure + cluster |
| ST-07 | * → PREMOVE_BUILDUP | quiet/candidate structure |
| ST-08 | * → EXEC_ANOMALY_WATCH | sell anomaly without survival |
| ST-09 | * → RESET | OI flush + structure valid |
| ST-10 | * → FAILURE | complete failure package |
| ST-11 | ACTIVE_CONT → NO_CHASE_CONT_VALID | entry geometry poor |
| ST-12 | ACTIVE_CONT → LATE_OVEREXTENDED | extension + decay |

### Campaign Lifecycles (دورة الحياة)
| Concept ID | المرحلة | المكون |
|---|---|---|
| CYC-01 | Preparation | PREMOVE_BUILDUP / ARMED |
| CYC-02 | Trigger | LIVE_IGNITION |
| CYC-03 | Acceptance | ACCEPTANCE_WATCH |
| CYC-04 | Continuation | FOLLOW_THROUGH / ACTIVE_CONTINUATION |
| CYC-05 | Failure/Recovery | FAILURE / RESET / ARMED_ROTATION |

### Diagnostic Models (نماذج تشخيصية)
| Concept ID | الاسم | المكون |
|---|---|---|
| DIAG-01 | Causal scenario A–D | `scenario` enum |
| DIAG-02 | Contradiction audit | `contradictionExecPrice`, `contradictionOIPrice` |
| DIAG-03 | Evidence quality | `BJEvidQ` enum |

### Failure & Recovery Models (نماذج الفشل والاستعادة)
| Concept ID | الاسم | المكون |
|---|---|---|
| FR-01 | Failure package (4 components) | `failurePackage` |
| FR-02 | Controlled reset | `state := RESET` |
| FR-03 | Reclaim and recovery | `reclaimClose` |
| FR-04 | Re-arm | F4 |

## مصادر المعرفة

| المصدر | الدور | الحالة |
|---|---|---|
| BLACK_JOHN_BINANCE_CANONICAL_SKILL.md | المرجع الحاكم Lean R3 | ✅ مُقرأ بالكامل |
| BLACK_JOHN_UNIFIED_WORKFLOW.md | دليل الوكيل الموحد + الملاحق | ✅ مُقرأ جزئيًا |
| JOHN_MARKET_CONCEPTS_ENCYCLOPEDIA_AR.md | موسوعة المفاهيم (159 بندًا) | ✅ مُقرأ جزئيًا |
| JOHN_CANONICAL_METHOD_REFERENCE.md | المرجع المنهجي (30 صيغة، 17 فرقًا) | ✅ مُقرأ جزئيًا |
| JOHN_CASE_CONCEPTS_SOURCE_ATLAS_AR.md | أطلس الحالات (29 عملة) | ✅ مُقرأ جزئيًا |
