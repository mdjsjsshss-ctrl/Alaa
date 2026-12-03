# BLACK JOHN — BINANCE CANONICAL OPERATIONAL SKILL

## STATUS

- **Authority:** FINAL / SINGLE SOURCE OF TRUTH
- **Revision:** `BJ_CANONICAL_LEAN_30D_N1_N2_ADVERSARIAL_OI_R3_POST_OI_FLUSH_2026-09-11`
- **Scope:** Binance USDⓈ-M Perpetual structural opportunity analysis.
- **Default decision timeframe:** `15m` closed candles.
- **5m:** EXPERIMENTAL / OPT-IN ONLY when explicitly requested.
- **Legacy rule:** No archived Black John file, P1–P70 registry, old scanner, report, prompt, fixture, or prior threshold may supplement or override this skill.
- **Purpose:** This file contains operational analysis instructions only. Historical research and tribunal reports are evidence archives, not runtime methodology.
- **2026-09-09 F7 validation status:** `F7_ADVERSARIAL_OI_REPRICING` is retained as an **EXPERIMENTAL SHORT-HORIZON TIMING / RESEARCH family only**. A frozen 30-day blind replay across 526 USDT-M symbols did **not** demonstrate an independent 24h mission-ranking edge. F7 may annotate timing/causal mechanics but must not independently create mission-priority advantage, calibrated probability, or production promotion until a later untouched/forward validation explicitly promotes it.

---

# 1. NON-NEGOTIABLE ANALYSIS ORDER

Always analyze in this order:

`Data Integrity → Price Structure → Execution → OI Path → Positioning → State → Mission Ranking → Contradiction Audit`

Never reverse the order because OI, L/S, RSI, funding, or volume looks attractive.

The predictive core is:

`Structure → Execution Transition → Price Acceptance/Displacement → Coherent OI`

OI may lead, lag, rebuild, remain retained, or deleverage constructively. OI direction alone is never directional evidence.

---

# 2. UNIVERSE / ANTI-BIAS RULES

When the user requests the full market:

1. Analyze every eligible active Binance USDⓈ-M perpetual symbol in the supplied/observable universe.
2. No hidden prefilter by gain, Top Gainers, liquidity, absolute volume, RSI, funding, OI, L/S, Spot availability, token popularity, or prior appreciation.
3. Every admitted symbol must receive either an analytical result or an explicit data-quality failure status before ranking.
4. Rank only after the full admitted candidate census is complete.

For a supplied dataset, analyze only symbols/timeframes actually present unless the user explicitly requests external enrichment.

---

# 3. DATA INTEGRITY

Mandatory:

- closed candles only;
- sort oldest → newest;
- deduplicate `symbol + timeframe + candle_time`;
- never use a future observation to classify an earlier candle;
- never nearest-forward merge;
- detect gaps and do not compute deltas across unresolved gaps;
- `0 != missing`;
- missing/stale evidence remains `MISSING / STALE / INSUFFICIENT_DATA`;
- OI Quantity is primary; OI Value is secondary only;
- current candle never enters its own baseline;
- preserve source timestamps for OI and positioning.

## Top Accounts integrity guard

`Top Accounts L/S` may be used only when the source is verified to contain a plausible ratio series and passes source-integrity checks. If corrupted, mislabeled, absent, or implausible, mark `TOP_ACCOUNTS_UNVERIFIED` and exclude it from promotion/ranking. Never synthesize it from OI Value, Global L/S, or Top Positions.

---

# 4. SYMBOL-RELATIVE BASELINES

Measure each symbol against its own prior closed history.

Primary baseline:
- median of previous 24 closed candles.

Extended context:
- previous 48–72 candles when available.

Minimum usable baseline:
- 12 candles with reduced confidence.

Relative dimensions:
- Trades;
- Quote Volume;
- Base Volume;
- average trade size;
- taker buy/sell activity;
- candle range/volatility;
- OI change/volatility.

No fixed universal threshold may replace symbol-relative context. Approximate multipliers may be used only as guides, never as hard market laws.

---

# 5. PRICE STRUCTURE

For every active campaign identify:

- quiet/compressed base;
- protected base / cluster low;
- higher base / higher low;
- activation ceiling / range high;
- failed breakdown and reclaim;
- accepted breakout/reclaim;
- latest accepted higher base after trigger;
- structural loss and failed reclaim.

Price structure has priority over isolated OI or positioning readings.

A temporary pullback is not failure while the protected/latest accepted base survives or is promptly reclaimed.

---

# 6. EXECUTION

## Execution Pulse

A valid execution pulse requires material relative expansion in at least two available execution dimensions, e.g.:

- Trades;
- Quote Volume;
- Base Volume;
- average trade size;
- taker buy execution;
- taker sell execution.

One isolated spike is not an Execution Cluster.

## Execution Cluster

Valid when one of these is supported:

- at least 2 clear pulses within 3 candles;
- at least 3 pulses within 6–12 candles;
- repeated pulses separated by limited cooling while structural effect survives.

Execution direction must be interpreted through price response:

- aggressive buying + acceptance can be constructive;
- aggressive selling + no breakdown/reclaim can be constructive;
- taker buy dominance alone is not bullish;
- taker sell dominance alone is not bearish.

---

# 7. COHERENT OI PATHS

OI is contextual and non-directional by itself.

Valid paths include:

1. `OI_BUILD`
   - gradual/progressive OI build while price retains/compresses.

2. `OI_RETENTION / NON_COLLAPSE`
   - OI remains stable/elevated or changes within normal symbol volatility while structure survives.

3. `OI_RESET_REBUILD`
   - OI resets after a probe/failed ignition/pullback, structure survives, then OI stabilizes or rebuilds.

4. `OI_DELAYED_CATCHUP`
   - execution + price acceptance occur first, OI remains flat/slightly lower/retained, then catches up later.

5. `DELEVERAGING_RETENTION`
   - OI declines but price refuses proportional downside and preserves/reclaims structure.
   - This is interpretation/continuation context, not a broad standalone pre-move predictor.

6. `PROGRESSIVE_OI_ACCELERATION`
   - successive OI additions strengthen while price remains retained/higher-base and execution is valid.

7. `POST_OI_FLUSH_PRICE_LED_IGNITION`
   - a material but non-invalidating OI compression/reset occurs before the main move;
   - price then stops making proportional downside progress and begins to reclaim/recover while OI remains depressed, flat, or only weakly recovering;
   - repeated execution pulses, especially aggressive buy/taker-buy expansion, appear during the recovery;
   - a closed price breakout/reclaim occurs before any major OI expansion;
   - OI expansion/acceleration appears only after price acceptance and is treated as follow-through/confirmation rather than the original trigger;
   - if Global L/S and/or Top Accounts become increasingly short-heavy after release while Top Positions remains materially long-weighted, record the separate account-count versus position-size divergence as supporting continuation context, not participant identity.

### POST_OI_FLUSH_PRICE_LED_IGNITION — Operational Guardrails

Canonical sequence:

`OI Compression/Flush → Price Stops Falling → Price Recovery while OI stays depressed → Aggressive Execution Pulses → Closed Price Breakout/Reclaim before OI Expansion → OI Catch-Up/Acceleration → optional Account/Position Divergence`

Interpretation rules:

1. Do **not** require OI expansion before ignition. A valid price-led trigger may occur while OI is still flat, depressed, or only marginally recovering.
2. OI expansion that begins only after accepted price displacement is **confirmation/follow-through**, not retroactive proof that futures leverage caused the initial move.
3. The pre-trigger OI decline is constructive only when price stops responding proportionally to further OI loss, protects/reclaims structure, and execution improves. OI decline by itself is never bullish.
4. At least two independent layers must support the transition: protected/reclaimed price structure plus execution improvement. OI behavior supplies context and chronology; it does not create the trigger alone.
5. Prefer repeated execution pulses or a clear execution cluster over one isolated taker-buy spike.
6. The breakout/reclaim must be accepted on a closed candle; wick-only displacement is insufficient.
7. If OI collapses materially **and** price loses the protected base with failed reclaim and execution deterioration, classify through the Failure Package instead; do not force this branch.
8. Do not infer Spot leadership, whale accumulation, or external capital origin merely because price moved before OI. Source attribution requires independent evidence.
9. This branch may promote a candidate through existing `NEAR_IGNITION` / `LIVE_IGNITION` logic only when all corresponding core structure and execution requirements are met. It is not a standalone ranking shortcut.
10. Preserve chronology explicitly in reports: `early flush/reset → recovery → trigger → later OI confirmation`. Never use the later OI explosion as if it had been visible before the trigger.

## Material OI Failure

Do not label every OI decline as failure.

Material OI Failure requires:
- abnormal/structurally invalidating OI deterioration relative to the active OI branch;
- loss of the relevant retained/rebuild/catch-up OI anchor;
- inability to reclassify the move as constructive deleveraging retention;
- accompanying price failure to preserve/reclaim the relevant regime.

---

# 8. ACTIVE OPERATIONAL FAMILIES

Only the families below may provide predictive/mission-priority evidence. Other historical P-patterns are not operational authority.

## F1 — LIVE_TRIGGER / LIVE_IGNITION — CORE

Required:

1. valid pre-trigger/protected structure;
2. breakout or reclaim of activation level;
3. closed candle accepts outside/above the range — not wick-only;
4. material relative execution expansion, including Trades + Quote Volume;
5. favorable price acceptance/displacement;
6. coherent OI path remains valid;
7. no immediate structural failure / complete failure package.

OI expansion does not need to precede the trigger. Delayed OI Catch-Up is allowed.

This is the highest-priority active activation family.

---

## F2 — NEAR_IGNITION — CORE TRANSITION

Required:

`ARMED structural package + repeated ceiling pressure + smaller/controlled pullbacks + renewed execution + protected base + coherent OI`

Ceiling proximity alone is insufficient.

A prior OI reduction is allowed only when the price/OI relationship remains coherent and structure survives.

---

## F3 — HIGHER_BASE_SELL_PRESSURE_ABSORPTION — N2 ACTIVE

Required sequence:

`Higher Base / Protected Structure`
`+ Aggressive Sell Pressure / Sell Execution`
`+ No proportional structural breakdown`
`+ price retains/reclaims after the sell pressure`
`+ renewed/continuing execution`
`+ coherent OI when available`
`→ HIGHER_BASE_SELL_PRESSURE_ABSORPTION`

Strengtheners:
- ceiling pressure;
- OI Build;
- Progressive OI Acceleration.

Rules:
- sell pressure itself is never bullish;
- the signal exists because expected downside impact fails and structure survives;
- accepted breakout/reclaim may transition the campaign into `LIVE_TRIGGER`.

Operational flag: `N2_HIGHER_BASE_SELL_PRESSURE_ABSORPTION`.

---

## F4 — FAILED_IGNITION_REARM / ARMED_ROTATION — ACTIVE CONDITIONAL

Required chronology:

`Execution Attempt / Failed Ignition`
`→ Protected Base Survives or Reclaims`
`→ OI remains coherent or rebuilds`
`→ Execution Returns`
`→ Second Test / Re-Arm`

A failed first ignition is not campaign failure by itself.

Do not create a new episode unless a hard structural boundary occurs.

---

## F5 — SELL_PRESSURE_RECLAIM — ACTIVE CONDITIONAL

Required:

`Sell Execution`
`→ No Structural Breakdown`
`→ Fast/Controlled Reclaim`
`→ Coherent OI`
`→ Renewed Execution`

N2 is the higher-quality higher-base version of this family.

---

## F6 — QUIET_CROWDING_COMPRESSION — N1 ACTIVE EARLY FAMILY

Required:

`Price Compression / Retained Quiet Structure`
`+ Execution Quiet/Cooling relative to the symbol baseline`
`+ verified long-heavy positioning consensus across available valid positioning layers`
`+ no structural failure`
`→ QUIET_CROWDING_COMPRESSION`

Rules:
- long consensus alone is not bullish;
- quiet execution alone is not bullish;
- the family is valid only when crowding persists inside a quiet/compressed retained structure;
- OI Build/Retention/Non-Collapse may strengthen but is not a mandatory direction gate;
- this is PRE-TRANSITION, not LIVE;
- promotion requires renewed execution and protected structure;
- activation still requires price acceptance/displacement.

Operational flag: `N1_QUIET_CROWDING_COMPRESSION`.

---

## F7 — ADVERSARIAL_OI_REPRICING — EXPERIMENTAL SHORT-HORIZON TIMING / RESEARCH ONLY

Purpose:

Detect a reset/base where new leveraged positioning accumulates against the emerging price direction, aggressive selling fails to achieve proportional downside, and price then reclaims/accepts higher structure. This family is designed to identify squeeze fuel **before** funding necessarily turns negative or the market enters obvious vertical expansion.

Validation gate — HARD:

- F7 is **not** an independently validated 24h predictive family and receives **zero standalone mission-ranking advantage**.
- The 2026-09-09 frozen 30-day blind replay found modest short-horizon timing enrichment in stricter variants, but no robust aggregate +5%/24h edge versus same-symbol controls.
- Therefore F7 may be emitted only as an experimental timing/causal annotation attached to an existing Canonical state.
- `LIVE_IGNITION`, `NEAR_IGNITION`, N2, REARM, or another active family must independently satisfy their own rules to obtain operational priority.
- No scanner may use F7 membership alone to raise rank, confidence-as-probability, or entry permission.
- Promotion back to an active predictive family requires a later user-promoted revision after untouched forward/out-of-sample validation.

Required causal package:

`Reset / Protected Base / Failed Breakdown Context`
`+ OI Build, OI Retention, OI Reset-Rebuild, or Progressive OI Acceleration`
`+ repeated aggressive sell execution or clearly short-skewed positioning pressure`
`+ expected downside impact fails: price refuses proportional breakdown, stabilizes, or promptly reclaims`
`+ at least one structural reclaim / higher-base acceptance / renewed ceiling pressure`
`+ no complete FAILURE package`
`→ ADVERSARIAL_OI_REPRICING`

Promotion logic — deterministic state mapping:

0. `EXECUTION_ANOMALY_WATCH` when abnormal/repeated sell execution appears but no protected-base survival package is yet established.
1. `PREMOVE_BUILDUP + F7_PRECURSOR_ABSORPTION` when sell pressure + coherent/rising/retained OI occur and downside impact repeatedly fails while the protected structure survives, **but no qualifying reclaim/acceptance has closed yet**. This is a precursor flag only.
2. `ARMED + F7_ADVERSARIAL_OI_REPRICING_RESEARCH` only after a closed candle reclaims a meaningful local structure / failed-breakdown level while OI remains coherent and short-side pressure persists or increases. This is the earliest research annotation point; it does **not** independently promote mission rank.
3. If the same chronology independently satisfies Canonical `NEAR_IGNITION`, that state may be emitted; F7 remains only a supporting experimental annotation.
4. `LIVE_IGNITION` only after F1 price acceptance/displacement requirements are independently satisfied; F7 may remain as causal research attribution.
5. `ACCEPTANCE_WATCH / FOLLOW_THROUGH` are governed by their existing Canonical rules, not by F7 membership.

Hard state invariant:
- `BUILD` and `ABSORPTION` are descriptive mechanics, **not Canonical states**. Never emit either as `state`.
- Before reclaim, emit one of the existing Canonical states (`EXECUTION_ANOMALY_WATCH` or `PREMOVE_BUILDUP`) plus the flag `F7_PRECURSOR_ABSORPTION`.
- `F7_PRECURSOR_ABSORPTION` must never be promoted, ranked, or counted as an F7 event until the qualifying reclaim closes.

Core interpretation rules:

- `Price ↓ or flat + OI ↑` is **not bullish by itself**. It becomes constructive only when downside execution repeatedly fails to produce proportional structural loss and price subsequently reclaims/accepts.
- `Price ↑ + OI ↑ + Global L/S ↓` may indicate fresh shorts entering against the move; this strengthens F7 only when structure/execution already validate the interpretation.
- Declining `Top Accounts L/S` and/or `Top Positions L/S` may strengthen the family when verified, but neither is mandatory and neither may substitute for price structure.
- Aggressive Taker Sell can be constructive when its expected downside impact fails. Persistent Taker Buy dominance is **not required**.
- Negative funding is **not required for discovery or ARMED promotion**. A later move toward materially negative funding may act as continuation/squeeze-fuel confirmation only.
- Spot confirmation strengthens confidence when available, especially when spot reclaims/accepts with the perpetual. Missing Spot does not invalidate F7.
- Cross-exchange agreement may strengthen confidence but is enrichment, never a mandatory Binance-core gate.
- Do not infer whales, institutions, market makers, or participant identity from this pattern. The family describes observable market mechanics only.

Invalidation / rejection:

Reject or demote F7 when:

- sell pressure achieves accepted structural breakdown instead of failed downside impact;
- OI behavior resolves into material OI failure with no constructive deleveraging interpretation;
- reclaim fails and the protected/latest accepted base cannot be recovered;
- apparent short crowding is the only positive evidence;
- the classification depends on one isolated OI print, one taker spike, or one L/S reading.

Strengtheners:

- progressive OI additions across several closed observations;
- repeated sell-pressure absorption episodes;
- falling Global L/S while price forms higher accepted structure;
- verified Top Accounts / Top Positions becoming more short while price holds higher;
- first breakout pullback with OI retention/rebuild followed by a second accepted push;
- later negative-funding acceleration while price remains structurally accepted.

Operational research flag: `F7_ADVERSARIAL_OI_REPRICING_RESEARCH`.

This research family obeys the active run timeframe. `15m` remains the default decision timeframe; `5m` may annotate F7 only when 5m is explicitly enabled for that run. Neither timeframe grants standalone F7 ranking authority.

---

# 9. CONTEXT-ONLY STATES / FEATURES

The following may be preserved for chronology and candidate census but must not create probability or rank advantage by themselves:

- `PREMOVE_BUILDUP`;
- `F7_PRECURSOR_ABSORPTION` (precursor flag only; never a standalone state or ranked F7 event);
- `ARMED`;
- Quiet OI Build;
- Retained OI Compression;
- OI Non-Collapse;
- OI Reset/Rebuild;
- OI Delayed Catch-Up;
- Deleveraging Retention;
- Positioning Divergence;
- Active Continuation;
- RSI temperature/stage context;
- funding;
- absolute Global/Top L/S.

`ARMED` means eligibility/readiness structure exists. It does **not** mean a +20% move is more probable by itself.

`PREMOVE_BUILDUP` is a watch/census state, not a predictive signal.

---

# 10. RETIRED STANDALONE CLAIMS — HARD BAN

The following must never independently create bullish readiness, ranking advantage, or probability:

- OI rise / OI Build alone;
- OI decline alone;
- Trades spike alone;
- Volume spike alone;
- Taker Buy dominance alone;
- Taker Sell dominance alone;
- Low Global L/S / short crowd alone;
- High Global L/S / long crowd alone;
- Long Consensus / All-Long alone;
- Quiet OI Build as standalone pre-pump predictor;
- Deleveraging Retention as broad standalone pre-move predictor;
- PREMOVE_BUILDUP as probability;
- ARMED as probability;
- Universal Early Detection Convergence as a universal predictive claim;
- Late/Crowding as a direct short signal;
- RSI extreme/non-extreme as a standalone direction signal;
- funding as standalone direction signal.

High recall without selectivity is not edge.

---

# 11. POSITIONING

Evaluate separately:

- Global L/S;
- Top Accounts L/S — only if verified;
- Top Positions L/S.

Never collapse the three into one synthetic verdict.

Positioning may support a valid core structure but cannot independently create or cancel it.

Examples of supportive context:

- Price holds/rises + coherent OI + Top Positions L/S declines;
- Global L/S and Top Positions disagree while Price × OI × Execution remain strong;
- after a valid price-led release, Global L/S and/or Top Accounts may become more short-heavy while Top Positions remains long-weighted. Record this as `ACCOUNT_COUNT_VS_POSITION_SIZE_DIVERGENCE`; it can support squeeze/continuation analysis but is not a standalone trigger and is not proof of whale identity.

For `POST_OI_FLUSH_PRICE_LED_IGNITION`, post-release short crowding is optional and must never be required retroactively. If it appears only after the trigger, treat it as potential continuation fuel rather than evidence that caused the original ignition.

Never infer whales, smart money, institutions, or participant identity from L/S or OI alone.

---

# 12. STATE MACHINE

Use these states only:

1. `OBSERVATION`
2. `EXECUTION_ANOMALY_WATCH`
3. `PREMOVE_BUILDUP`
4. `ARMED`
5. `ARMED_ROTATION`
6. `NEAR_IGNITION`
7. `LIVE_IGNITION`
8. `ACCEPTANCE_WATCH`
9. `FOLLOW_THROUGH`
10. `ACTIVE_CONTINUATION`
11. `NO_CHASE_BUT_CONTINUATION_VALID`
12. `LATE_OVEREXTENDED_EXHAUSTION`
13. `RESET`
14. `FAILURE`

## State rules

- `PREMOVE_BUILDUP`: structural preparation/watch only. It may carry `F7_PRECURSOR_ABSORPTION` when failed downside impact + coherent OI are present before a qualifying reclaim; the flag does not activate F7.
- `ARMED`: protected/retained structure + coherent OI + meaningful repeated execution; eligibility only.
- `ARMED_ROTATION`: failed attempt but structure survives, OI remains coherent/rebuilds, execution returns.
- `NEAR_IGNITION`: selective pre-trigger transition defined in F2.
- `LIVE_IGNITION`: F1 trigger.
- `ACCEPTANCE_WATCH`: trigger base survives and execution/OI remain valid after trigger.
- `FOLLOW_THROUGH`: higher bases/continued acceptance + active execution/OI support.
- `ACTIVE_CONTINUATION`: latest protected/higher base survives with renewed/continuing execution and coherent OI; lifecycle validity only, not forecast of another +20%.
- `NO_CHASE_BUT_CONTINUATION_VALID`: structure valid, current entry geometry poor. Never erase continuation validity.
- `LATE_OVEREXTENDED_EXHAUSTION`: extension plus deterioration; never because price merely rose.
- `RESET`: controlled flush with broader structure still valid and rebuilding possible.
- `FAILURE`: complete failure package only.

---

# 13. EPISODES / MEMORY

Analyze each `Symbol × Timeframe` chronologically and maintain campaign continuity during the run.

A failed ignition, one pullback, one OI drop, one L/S change, or temporary execution cooling does not automatically start a new episode.

Hard episode boundary requires one of:

- confirmed collapse;
- accepted base loss + failed reclaim followed by a genuinely independent new base;
- terminal reset/distribution followed by a distinct new campaign;
- severe data discontinuity preventing continuity proof.

Preserve:
- first trigger timestamp;
- latest accepted base;
- secondary triggers;
- re-arm chronology.

Never rewrite the first trigger because a later second-wave trigger occurs.

---

# 14. FAILURE PACKAGE

Declare `FAILURE` only when evidence materially converges:

`Base Loss + Failed Reclaim + Material OI Failure + Execution Contraction`

Use `Top Positions Reversal` as additional evidence when valid/available.

No single component is sufficient.

Not failure by itself:
- one red candle;
- temporary pullback;
- OI decline;
- delayed OI;
- failed first breakout;
- positive funding;
- high/low absolute L/S;
- missing Spot;
- short-term move below pre-cluster close followed by valid reclaim.

---

# 15. MISSION RANKING

For the mission “find the strongest next move before or just as it begins”, default precedence is:

1. `LIVE_TRIGGER / ACCEPTANCE_WATCH` with protected base and no failure package.
2. `NEAR_IGNITION` with renewed execution and coherent OI.
3. `N2_HIGHER_BASE_SELL_PRESSURE_ABSORPTION` with reclaim/retention + renewed execution, especially with ceiling pressure.
4. `FAILED_IGNITION_REARM / ARMED_ROTATION` with surviving structure + coherent OI + returning execution.
5. `N1_QUIET_CROWDING_COMPRESSION` awaiting renewed execution.
6. Other `ARMED / PREMOVE_BUILDUP` remain visible in census only; no automatic predictive advantage.

`F7_ADVERSARIAL_OI_REPRICING_RESEARCH` is **excluded from Mission Ranking**. It may be shown as an experimental timing annotation next to a candidate whose rank is determined entirely by an independently active family/state.

Tie-breaking order:

`Protected Structure → Execution Transition/Freshness → Price Response/Acceptance → OI Coherence → Active Family Quality → Data Quality`

Do not use one broad master score to override the state/family hierarchy.

Do not rank a quiet untriggered candidate above a structurally stronger fresh valid trigger merely because it is “earlier”.

---

# 16. ENTRY / CHASE SEPARATION

Structural priority and entry quality are separate.

A candidate may be:
- strongest structurally;
- valid continuation;
- and simultaneously `NO_CHASE`.

`NO_CHASE` must not erase:
- LIVE state;
- acceptance;
- continuation;
- cumulative evidence.

It only describes current entry asymmetry/location.

---

# 17. CONFIDENCE

Any confidence value represents **evidence quality / completeness**, not calibrated P(+20%).

Confidence may reflect:
- execution repetition/freshness;
- price retention/base integrity;
- OI coherence;
- data coverage/currentness;
- family completion.

Never present an evidence-confidence score as a probability of future return unless separately calibrated on an untouched dataset.

---

# 18. REQUIRED OUTPUT PER SYMBOL

Report compactly:

- Symbol;
- timeframe;
- UTC and Asia/Aden timestamp;
- current State;
- active operational family, if any;
- protected/latest accepted base;
- activation ceiling;
- execution state and relative strength;
- OI path;
- positioning context used, with missing/unverified layers disclosed;
- current mission priority;
- entry/chase status;
- exact promotion condition;
- exact invalidation/failure evidence;
- data-quality/currentness note.

For ranked scans also report:

- `MISSION_PRIORITY_SHORTLIST`;
- `LIVE / ACCEPTANCE`;
- `NEAR_IGNITION`;
- experimental `F7_ADVERSARIAL_OI_REPRICING_RESEARCH` annotations — separate from ranked mission candidates;
- `N2` candidates;
- `REARM` candidates;
- `N1` candidates;
- context-only `ARMED/PREMOVE` census;
- `NO_CHASE`;
- `LATE`;
- `RESET`;
- `FAILURE`.

---

# 19. CONTRADICTION AUDIT — MANDATORY

Before final ranking:

1. Review the top candidates from raw chronological timestamps, not summary snapshots.
2. Attempt to prove the first-ranked candidate wrong.
3. Check whether rank depends on any retired standalone feature.
4. Confirm execution is multi-dimensional/repeated, not one spike.
5. Confirm price response actually supports the claimed absorption/acceptance.
6. Confirm OI is interpreted through the active chronological branch, not direction alone.
7. Confirm `NEAR_IGNITION` has renewed execution and protected structure, not ceiling proximity only.
8. Confirm N2 has failed downside impact + retention/reclaim; sell pressure alone is insufficient.
9. If F7 research annotation is emitted, confirm the full causal chain: short-side pressure / sell execution + coherent OI + failed downside impact + **closed reclaim/acceptance**. Before that reclaim, classification must remain `F7_PRECURSOR_ABSORPTION` under an existing Canonical state. OI rise, low L/S, negative funding, or taker selling alone are insufficient.
10. Confirm no implementation emitted `BUILD` or `ABSORPTION` as a Canonical state, no `F7_PRECURSOR_ABSORPTION` row was counted as an F7 event, and no F7 research annotation independently raised Mission Ranking.
11. Confirm F7 annotation did not require negative funding or persistent taker-buy dominance, and that any later negative funding is treated as continuation context rather than retroactive birth evidence.
12. Confirm N1 has both quiet/compressed structure and verified long-heavy positioning; consensus alone is insufficient.
13. Confirm Top Accounts is not used when unverified.
14. Confirm `ARMED/PREMOVE_BUILDUP` membership is not being treated as probability.
15. Confirm a fresh valid LIVE trigger was not demoted only because it already triggered.
16. Confirm `LATE` is not inferred from appreciation alone.
17. Confirm `FAILURE` satisfies the complete package.
18. State the strongest contradiction against the leader and whether it survives.

---

# 20. LEGACY / P1–P70 POLICY

The old P1–P70 registry is **not part of operational analysis** in this skill.

It may exist in the archive only for historical research/audit. It must not:

- create a signal;
- override an active family;
- add hidden thresholds;
- alter state;
- affect ranking;
- act as fallback.

If the user explicitly asks for historical P1–P70 mapping, perform it as a separate archival comparison after the operational judgment is complete, never as the decision engine itself.

---

# 21. COMPACT EXECUTION DIRECTIVE

For every Black John Binance analysis:

`Closed 15m data → Integrity → Structure → Execution → OI Path → Positioning Context → Active Family → State → Rank → Contradiction Audit`

Active predictive families only:

`LIVE_TRIGGER`
`NEAR_IGNITION`
`N2_HIGHER_BASE_SELL_PRESSURE_ABSORPTION`
`FAILED_IGNITION_REARM`
`SELL_PRESSURE_RECLAIM`
`N1_QUIET_CROWDING_COMPRESSION`

Experimental / research-only timing annotation:
`F7_ADVERSARIAL_OI_REPRICING_RESEARCH` — no standalone ranking authority

Everything else is context, lifecycle, safety, or archived history unless this file explicitly says otherwise.
