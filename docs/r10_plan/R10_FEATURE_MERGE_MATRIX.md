# R10 FEATURE MERGE MATRIX — every feature from every repository indicator

Scope decision (user-authorized): merge FEATURES from all lineage files into
`BLACK_JOHN_R10_MULTI_LANE.pine` while R10's own architecture remains the
governing reference. Lean R3 and Canonical R7 skill files are untouched and
their rule authority is not altered: merged features are **research/display
lanes or disclosures**, never new gates over the canonical decision engine.

Plot budget guard: R10 used 61/64 plot counts (59 `plot()` + 2 `plotchar()`).
This merge adds exactly **2 data-window plots → 63/64**. Boxes/lines/labels do
not consume plot budget; line objects go through the existing `f_segment`
retirement ledger (140 cap) and stat-level lines are redrawn only on
`barstate.islast`.

## Sources

| File | Identity | Distinctive content |
|---|---|---|
| `BLACK_JOHN_R10_MULTI_LANE.pine` | R10 merge target | Multi-lane engine, R10.1–R10.9 repairs, R10.d1 zone boxes, R8.3 derivative feeds |
| `BLACK_JOHN_R9_1_STRUCTURAL_BASIC.pine` | Frozen baseline | SHA-256 archived; comparison reference only |
| `BLACK_JOHN_R9_STRUCTURAL_BASIC.pine` | R9 predecessor | Subsumed by R9.1 (no unique features after diff of change notes) |
| `BLACK_JOHN_R7_CAUSAL_REPAIRED(1).pine` | R7 canonical visualizer | 13-state BJState, G_MP profile, honesty tiering, DZIE v3, RC6 support-contact observer |
| `BLACK_JOHN_R7_RC6_ALL_TF_OPTIMIZED_COMPACT.pine` | R7 RC6 compact | Same family as R7 repaired; multi-TF presets |
| `يرسم اين سوف يتوقف السعر عند الارتفاع.pine` | R7 stop-level variant | Projects where a rise stalls: base-anchored stop/target projection |
| `BLACK_JOHN_v7.1_COMMON_FINGERPRINT_MTF.txt` | CFE v7.1 | [R-01]..[R-21] fixes: CSI verdict ladder, zone merge, break/accept/reject separation, directional F2 probes, score10, HIGHER_BASE/LOWER_CEILING, chaseMaxExt, IGNITION-before-NEAR |
| `BLACK اعجبني.txt` | R7.2 SRR | Structural recovery & re-ignition, plans frozen at birth with monotonic lifecycle, statistical respect levels (S1), three birth paths, two-segment rendering |
| `مؤشر يستطيع جلب البيانات دقيق.txt` | R8.3 FUSION | TradingView official derivative metric tickers (`_OI/_FR/_LSR/_LQBUY/_LQSELL/_PREMIUM`), LIQ_CASCADE, funding/LSR percentile context |

## Matrix

| # | Feature | Source | Status in R10 | Action taken |
|---|---|---|---|---|
| 1 | Derivative metric tickers `_OI/_FR/_LSR/_LQ/_PREMIUM` | R8.3 | **Already native** (lines 190–426) | none |
| 2 | LIQ_CASCADE detector + squeeze context | R8.3 | **Already native** (`liqCascadeNow`, `squeezeContext`) | none |
| 3 | Funding HOT/COLD percentile state | R8.3 | **Already native** (`frState`, `frPctRank`) | exposed in merge JSON block |
| 4 | Ceiling CSI verdict ladder (WEAKENED/INTACT/HARDENED/REJECTED, escalation rule) | v7.1 [R-14] | Missing | **Added** (`mCsi`, `mWeakRun`, `mRejects`): reject → HARDENED, weakRun≥2 → WEAKENED, tests≥min with zero weakness → REJECTED. Dashboard row + data-window plot + JSON. Research disclosure only — does NOT gate |
| 5 | Closed-break rejection counter (`breakRejects`, BREAKOUT/ACCEPTANCE/REJECTION separation) | v7.1 | Missing (R10.9 has acceptance split only) | **Added** (`mBreakPend`/`mRejects`): closed break followed by failed hold within acceptN counts a rejection; JSON |
| 6 | Directional F2 probes (f2UpProbes/f2DnProbes) | v7.1 | Missing | **Added** (`mProbesUp/mProbesDn` per episode, reset on new episode); JSON only (no plot slots wasted) |
| 7 | HIGHER_BASE / LOWER_CEILING sequence tags | v7.1 | Missing | **Added** (`mSeq`) on ACCEPT / ARMED events; JSON |
| 8 | Fingerprint grade score10 with missing-evidence exclusion | v7.1 [R-06] | Missing | **Added** (`mScore`): weighted evidence (retention, base hold, OI support, pressure shrink, LSR support, renewal); unavailable evidence shrinks the denominator, never assumed. Dashboard + plot + JSON |
| 9 | chaseMaxExt extension memory | v7.1 | Partial (`noChase` threshold only) | **Added** (`mMaxExt` peak extension while live); JSON, feeds existing risk lane |
| 10 | Zone pivot merging `f_zoneMerge` | v7.1 [R-13] | Superseded — R10 levels are single-anchor (CampaignAnchor), not pivot arrays | **Merged into feature 12**: respect levels merge within tolerance |
| 11 | IGNITION-before-NEAR ordering | v7.1 | **Already native** (R10 evaluates LIVE/IGNITION before NEAR in the state ladder) | none |
| 12 | Statistical respect levels S1 (touch/bounce/break scoring, research-only) | R7.2 | Missing | **Added** (`i_mergeStat`, default OFF): confirmed `pHi/pLo` pivots enter a bounded store (24), near pivots merge at 0.5·ATR (f_zoneMerge pattern), causal touch→bounce counting with cooldown, score, top-N lines drawn on `islast` only. Never feeds the canon |
| 13 | Trade plans frozen at birth (entry/stop/R1/R2, monotonic lifecycle, no revival) | R7.2 / stop-level variant | Missing (R10 deliberately has no plans) | **Added** (`i_mergePlan`, default OFF): on ACCEPT freeze entry=accepted base, stop=entry−0.25·ATR, R1/R2=+1R/+2R; PENDING→ACTIVE→STOP/T2/EXPIRED monotonic; 4 dotted lines via `f_segment`; doubles as the stop-level projection feature from `يرسم اين سوف يتوقف السعر عند الارتفاع.pine`. Research only |
| 14 | Late-reclaim re-arm / REIGNITION watch | R7.2 | Partial (`REARM`, `LATE RECLAIM`, `RECLAIM FAILED` events exist) | No full SRR port: R7.2's episode-survival contract conflicts with R10's R10.2 anchor separation; merging both rule authorities is prohibited. Documented conflict — not applied |
| 15 | Three birth paths (compressed / impulse / cluster) | R7.2 | Partial (pulse / absorb / wash start + R10.5 quiet OI discovery) | Covered: R10.5 quiet discovery is the researched replacement; no change |
| 16 | Two-segment level rendering (history never recolored) | R7.2 | **Already native** (`f_segment` retirement ledger + R10.d1 fixed boxes) | none |
| 17 | Multi-TF optimized presets (RC6 compact) | R7 RC6 | Partial (time-normalized minutes R10.7) | No change: per-TF preset tables would reintroduce bar-count horizons removed by R10.7 |
| 18 | Radar multi-symbol watch | R7.2 G6 | Missing | **Not applied**: each radar symbol costs `request.security` calls; R10 already uses the request budget for evidence feeds. Documented resource conflict |
| 19 | CVD SIM intrabar proxy | R8.3 | **Already native** (`i_useCvdSim`) | none |
| 20 | Cross-venue OI aggregation | R8.3 | **Already native** (`i_useVenues`) | none |

## Non-goals honored

- No new `plot()` beyond 2 data-window channels (63/64 after merge).
- No canonical state, family, or transition was changed; every merged lane is
  labeled research/display and reachable in JSON under `"merge"`.
- Skill files untouched; Lean R3 / Canonical R7 independence preserved.
- No repainting: all merge state updates occur on confirmed bars
  (`process`); stat-level lines and dashboard render on `barstate.islast`
  using committed state only.

## Verification performed

- Static budget audit re-run after edits (`data/tv_limits_audit.json`).
- Pine compilation/runtime is NOT verifiable in this sandbox (no TradingView
  engine); disclosed per project policy.
