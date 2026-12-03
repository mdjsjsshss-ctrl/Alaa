# R10 — R9.1 vs R10 Engine Comparison (deep cohort + full market)

Reference engine: `tools/bj_engine_v2.py` (bar-by-bar, no lookahead, closed 15m only).
Variants: `r9` = R9.1 semantics (LOSS monopolizes state machine) vs `r10` = R10 semantics
(independent LOSS lane, quiet discovery, cap lifecycle). Modes: `full` (taker-buy delta,
OI, LSR where available) and `pine_compat` (only what Pine can compute on TradingView Basic).

## A. Deep cohort (12 symbols, full evidence) — Precision / Lift on validation split
| Family (variant) | n_val | Prec@5% | Lift@5% | Prec@20% | Lift@20% | Median MFE24 |
| --- | --- | --- | --- | --- | --- | --- |
| F1 (r9)  | 82 | 0.281 | 0.94 | 0.098 | 4.32 | 0.026 |
| F1 (r10) | 74 | 0.284 | 0.98 | 0.081 | 4.55 | 0.031 |
| F4/ARMED (r10) | 1 013 | 0.244 | 0.82 | 0.030 | 1.67 | 0.021 |
| N2 (r9)  | 249 | 0.213 | 0.72 | 0.024 | 1.10 | 0.020 |
| N2 (r10) | 3 027 | 0.272 | 1.00 | 0.024 | 1.08 | 0.026 |
| N1 (r10, LSR-gated) | 12 | 0.167 | 0.61 | 0 | 0 | 0.027 |

Walk-forward (5 folds, Lift@5%): F1 holds ≥ 0.92–1.56 in both variants; no fold collapse.

## B. Full market (829 symbols, 4 254 745 event rows) — Precision / Lift on validation split
| Family (mode) | n_val | Lift@5% | Lift@20% | WF Lift@5% (min fold) |
| --- | --- | --- | --- | --- |
| F1 full | 6 833 | 1.01 | 1.31 | 1.01 |
| F1 pine_compat | 6 558 | 1.04 | 1.44 | 1.04 |
| F4/ARMED pine_compat | 123 369 | 0.90 | 0.86 | 0.90 |
| N2 full | 169 997 | 1.02 | 1.07 | 1.00 |
| N2 pine_compat | 130 855 | 1.03 | 1.12 | 1.01 |

## C. Recall / F1 (run-start detection framework)
Pre-registered ground truth: a move start is the FIRST bar whose forward 24 h high reaches
+thr, with a 96-bar episode gap; detection = family ONSET (first event after ≥96-bar gap)
within 72 h before the start. Duty cycle = share of bars covered by a family event +24 h.

### Duty cycle (validation, full market)
| Family | r9 | r10 |
| --- | --- | --- |
| F1 | 0.12 | 0.10 |
| F2 | 0.15 | 0.12 |
| F4/ARMED | 0.34 | 0.28 |
| N1 | 0.01 | 0.01 |
| N2 | 0.39 | **0.91** |

**Finding 1 — R10's corrected N2 over-fires** (91% duty on the full market): requiring
sell-pressure absorption + retention alone is not selective enough across 829 symbols.

### Run-start (sparse emission) precision, full market, validation
| Family (mode) | n onsets | Lift@20% | Lift@30% |
| --- | --- | --- | --- |
| F1 full | 3 131 | 1.30 | 1.39 |
| F1 pine_compat | 3 084 | **1.47** | **1.55** |
| N2 full | 1 794 | 1.32 | **1.71** |
| F4 pine_compat | 4 149 | 0.83 | 0.82 |

### Run-start precision, deep cohort, validation
| Family | n onsets | Lift@20% | Lift@30% |
| --- | --- | --- | --- |
| F1 (r9) | 37 | 4.99 | 7.56 |
| F1 (r10) | 34 | 4.07 | 5.49 |
| N2 (r10) | 26 | 1.77 | 3.59 |
| F4 (r10) | 36 | 0 | 0 |

## D. Interpretation (no holdout data used in any of the above)
1. **Sparse emission is the right architecture**: family ONSETS carry 1.3–1.7× lift market-wide
   and 3.6–7.6× lift in the deep cohort at +20–30% thresholds, while continuous states
   (ARMED, dense N2) are at or below baseline. Pine should emit/notify on onsets, not on state.
2. **Cohort vs market gap is real**: lift measured on 12 liquid symbols does NOT generalize
   to the full market (4–7× → 1.3–1.5×). Any claim of campaign-detection quality must be
   stated per coverage class.
3. **R9 vs R10 structural difference**: r10's independent LOSS lane raises N2 recall from
   0.18 → 1.00 (deep cohort) but currently at the cost of precision selectivity (duty 0.39 → 0.91).
4. **Required next engineering step (R10.e)**: gate N2 emission to onset-only with a
   minimum re-arm gap and an OI-retention precondition; re-evaluate on the same splits
   before any holdout touch.

## E. R10.e gate (decided on validation split ONLY) — N2 sparse re-arm = 96 bars
Pre-gate → post-gate, full market, validation: N2 val events 169 997 → 39 229;
duty 0.91 → 0.81; run-start Lift@30% 1.71 → 1.36 (engine now emits the gated form).
Deep cohort: N2 val events 3 027 → 712; Lift@20% 1.08 → 1.23.

## F. Holdout verification (first touch — AFTER all definitions and the gate were frozen)
Full market (829 symbols):
| Family (mode) | n_holdout | Lift@5% | Lift@20% |
| --- | --- | --- | --- |
| F1 pine_compat | 4 783 | 1.14 | **2.03** |
| F1 full | 5 542 | 1.14 | 1.77 |
| F2 pine_compat | 4 412 | 1.06 | 1.43 |
| F4 pine_compat | 104 683 | 1.09 | 1.32 |
| N2 full | 38 108 | 1.02 | 1.05 |

Run-start (sparse onsets), holdout:
| Family (mode) | n | Lift@30% | Lift@50% |
| --- | --- | --- | --- |
| F1 pine_compat | 2 316 | **2.15** | **2.54** |
| F1 full | 2 627 | 1.57 | 1.99 |
| N2 pine_compat | 24 139 | 1.30 | 1.57 |
| N2 full | 23 088 | 1.29 | 1.36 |

Deep cohort holdout: F1 Lift@5% = 1.57 (r10) / 1.59 (r9); F4 Lift@20% = 2.91 (r10);
N1 Lift@5% = 0.65 → **N1 is confirmed a non-signal as currently defined** (positioning
evidence still only available for the cohort until the full-market metrics download completes).

**Conclusion:** the sparse-onset architecture generalizes out-of-sample. Remaining known
weakness: N2 duty cycle is still 0.81 on the full market because its conditions persist for
long stretches; the OI-retention precondition fix is pending the full-market OI/LSR download
(resumable, running).
