# Statistical Arbitrage — Signal, Edge, and Execution

## Table of Contents
1. [StatArb Framework](#framework)
2. [Cointegration & Pairs Trading](#cointegration)
3. [Signal Quality: IC, ICIR](#signal-quality)
4. [Alpha Decay](#alpha-decay)
5. [Factor Models](#factor-models)
6. [Risks: Crowding & Regime Breaks](#risks)

---

## Framework

Statistical arbitrage exploits relative mispricings between correlated assets using mean-reversion.

**Core hypothesis**: identified asset pairs/baskets have a stationary spread that reverts to a historical mean.

**P&L source**: NOT price appreciation — spread mean reversion. You're betting the gap closes, not that either asset goes up.

**Implementation**: long the underperformer, short the outperformer, sized by cointegration hedge ratio.

---

## Cointegration & Pairs Trading

**Correlation ≠ Cointegration**
- Correlation: prices move in the same direction most of the time
- Cointegration: a linear combination of prices is stationary (shares a common stochastic trend)
- Cointegration implies a stable long-run equilibrium; correlation does not

**Spread definition**:
```
Spread = log(P_A) - β × log(P_B)
```
where β is the hedge ratio estimated by OLS regression of log(P_A) on log(P_B).

**Stationarity**: the spread is stationary if the pair is cointegrated → mean and variance are stable over time.

**Testing for cointegration**:
- Engle-Granger test: regress one series on the other, test residuals for unit root (ADF test)
- Johansen test: multivariate, handles more than 2 assets
- p-value < 0.05 → cointegration confirmed

**Trade signals via Z-score**:
```
z = (spread - μ_spread) / σ_spread

Entry long: z < -2  (spread unusually low → A underpriced vs B)
Entry short: z > +2  (spread unusually high → A overpriced vs B)
Exit:        |z| < 0.5  (spread reverted to mean)
Stop-loss:   |z| > 3.5  (cointegration may have broken)
```

**Hedge ratio maintenance**: recalibrate β periodically (rolling regression). Static β drifts as relationship changes.

---

## Signal Quality: IC, ICIR

**Information Coefficient (IC)**:
```
IC = Pearson correlation between predicted return and realized return
```
- IC = +1: perfect prediction
- IC = 0: no predictive power (noise)
- IC = -1: perfectly wrong

**Interpretation thresholds**:
| IC Range | Signal Quality |
|----------|---------------|
| 0.00–0.02 | Noise, not deployable |
| 0.02–0.05 | Weak, may be useful in portfolio context |
| 0.05–0.10 | Strong — industry standard for deployment |
| 0.10–0.15 | Very strong |
| >0.15 | Suspect — likely overfitted |

**ICIR (IC Information Ratio)**:
```
ICIR = mean(IC) / std(IC)
```
Measures signal CONSISTENCY, not just average strength.
- Low ICIR: high mean IC but erratic → unreliable in live trading
- High ICIR: stable signal → more reliable, lower implementation risk
- Target: ICIR > 1.0 before considering live deployment

**Rolling IC analysis**: track IC distribution over time.
- If IC is stable → structural factor with persistent edge
- If IC decays → factor is being arbitraged away (crowding)
- If IC becomes negative → regime change, stop trading the factor

---

## Alpha Decay

**Definition**: the gradual erosion of a signal's predictive power as markets adapt.

**Causes**:
1. **Crowding**: multiple quant funds discover the same signal → arbitrage reduces the edge
2. **Overfitting**: signal was spurious in the first place (in-sample artifact)
3. **Regime change**: the underlying relationship breaks due to structural market shift

**Half-life of alpha** (approximate industry norms):
| Signal Horizon | Alpha Half-Life |
|---------------|-----------------|
| HFT / intraday | Hours to days |
| Daily signals | Weeks to months |
| Weekly signals | Months to 1 year |
| Monthly factors | Years |

**Monitoring**: track out-of-sample IC vs. in-sample IC. If OOS IC < 50% of IS IC → likely overfitted.

**Turnover implication**: faster alpha decay → higher required turnover → higher transaction costs.
Strategies must have edge > 2× one-way transaction cost to be viable.

---

## Factor Models

**Single-factor**: regress returns on one risk factor (e.g., market beta)
**Multi-factor**: capture multiple systematic sources of return:
- Market (β): systematic market exposure
- Value: cheap vs. expensive on fundamentals
- Momentum: recent winners keep winning
- Quality: profitable, low-leverage companies
- Low vol: low-beta stocks outperform risk-adjusted

**Factor alpha vs. factor exposure**:
- True alpha = return not explained by known factors
- Factor-loading return = compensation for systematic risk, not "alpha"

**Jane Street's approach**: don't believe in one-size-fits-all factor models. Use domain expertise to determine which factors apply to each specific market/instrument. Combine statistical signals with fundamental understanding.

---

## Risks: Crowding & Regime Breaks

**Crowding risk** (the 2007 quant crisis):
- Multiple quant funds run similar models (shared alpha sources, shared risk models)
- One fund faces redemptions → forced liquidation
- Liquidation moves prices against all similar funds simultaneously
- "Crowding unwind" cascades: losses → more redemptions → more selling → deeper losses

**Detection signals for crowding**:
- IC becomes unstable or decreases while the signal is theoretically sound
- Position correlations across funds increase
- Market impact of trades increases on "obvious" signal days

**Regime breaks**:
- Cointegration can and does break — relationships change structurally
- Test: is the spread still stationary? Run rolling ADF tests
- If cointegration p-value rises above 0.10 → exit position immediately, regardless of P&L
- The core hypothesis is falsified → holding the position is speculation, not stat arb

**Stop-loss discipline**:
1. Z-score > 3.5: position moving against you
2. Cointegration test fails: structural break
3. Position size exceeds Kelly fraction: sizing discipline
4. Correlation with other book positions > threshold: concentration risk

**The 2007 lesson**: strategies that appear uncorrelated in normal markets become highly correlated in stress. Position sizing must account for latent correlation during crisis states.
