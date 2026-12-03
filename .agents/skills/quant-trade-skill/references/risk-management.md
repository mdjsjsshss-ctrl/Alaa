# Risk Management — Sizing, Survival, and Drawdown

## Table of Contents
1. [Kelly Criterion](#kelly-criterion)
2. [Fractional Kelly in Practice](#fractional-kelly)
3. [Position Sizing Framework](#position-sizing)
4. [Drawdown Management](#drawdown-management)
5. [Correlation & Portfolio Risk](#correlation)
6. [Tail Risk vs. Sharpe](#tail-risk)

---

## Kelly Criterion

The mathematically optimal bet size to maximize long-run wealth growth.

**Single bet Kelly formula**:
```
f* = W - (1-W)/R
```
where:
- `f*` = fraction of capital to bet
- `W` = win probability
- `R` = win/loss ratio (avg win ÷ avg loss)

**Continuous version** (for normally distributed returns):
```
f* = μ / σ²
```
where `μ` = expected return, `σ²` = return variance.

**The Kelly property**: betting exactly `f*` maximizes the expected log of terminal wealth.
- Bet less: leave expected growth on the table
- Bet more: expected growth rate actually DECREASES
- Bet > 2× Kelly: negative expected log return → guaranteed ruin long-term

**Why Kelly works**: it's the only strategy that simultaneously:
1. Maximizes long-run geometric growth
2. Avoids bankruptcy with probability 1 (given infinite time)

---

## Fractional Kelly in Practice

**Full Kelly is almost never used** because:
1. You never know true edge with certainty → overestimating edge inflates f* dangerously
2. A 10% edge overestimate can double f* → massive drawdown risk
3. Full Kelly produces ~50% drawdowns with ~1/3 probability

**Standard practice**: use 25-50% of full Kelly.

**Mathematical justification for half-Kelly**:
- Retains ~75% of maximum compound growth rate
- Reduces variance by 75%
- Maximum expected drawdown drops dramatically

| Fraction | % of Max Growth | Variance | Max Expected Drawdown |
|----------|----------------|----------|----------------------|
| Full (1.0×) | 100% | σ² | ~50% |
| Half (0.5×) | 75% | σ²/4 | ~25% |
| Quarter (0.25×) | 44% | σ²/16 | ~12% |

**Practical target**: 10-25% of full Kelly is common at professional quant funds.

**Edge estimation**: when uncertain about true edge, use conservative estimate.
- If IC = 0.05 (barely significant) → use 0.03 for Kelly calculation
- This builds in margin of safety against parameter estimation error

---

## Position Sizing Framework

**Pre-trade checklist** (Jane Street philosophy: EV > 0 is necessary but not sufficient):

1. **Compute EV**: E[P&L] = Σ(outcome × probability) > 0
2. **Compute edge**: edge = EV / (capital at risk)
3. **Compute Kelly fraction**: f* = edge / variance_of_returns
4. **Apply fractional Kelly**: position = 0.25 × f* × capital
5. **Check correlation**: if correlated to existing book, reduce size proportionally
6. **Check absolute limits**: never exceed max position size regardless of Kelly

**Risk-Constrained Kelly**:
```
Maximize: E[log(W)]
Subject to: P(W < α) < β
```
where α = minimum acceptable wealth, β = maximum probability of hitting that floor.

This produces a Kelly fraction that automatically respects a drawdown probability constraint.

**Scaling with volatility**:
- When market vol is high → underlying risk per unit position is higher → scale down
- When market vol is low → scale up (proportional to 1/σ)
- Target constant annualized vol of portfolio rather than constant position size

---

## Drawdown Management

**Maximum drawdown** = largest peak-to-trough loss in equity curve.

**Why it matters more than Sharpe**:
- Sharpe ratio is symmetric — treats upside and downside variance equally
- Drawdown measures what actually hurts: losing capital you already made
- Investors/partners have specific drawdown tolerance levels
- Large drawdowns → psychological pressure → poor decision-making

**Drawdown ladder** (from Jane Street philosophy on risk-taking):
```
Current drawdown → Action
0-5%:   Normal operation, no adjustment
5-10%:  Review all positions, tighten new position sizing
10-15%: Reduce all positions by 25%, require higher conviction threshold
15-20%: Reduce all positions by 50%, halt new strategies
>20%:   Emergency review, capital preservation mode
```

**Why capital preservation matters**:
- After a 50% loss, you need a 100% gain just to break even
- Large drawdowns reduce capital available for future opportunities
- Future great trades can't be executed if capital is depleted

**Drawdown recovery math**:
| Loss | Required Recovery |
|------|------------------|
| 10% | 11.1% |
| 25% | 33.3% |
| 50% | 100% |
| 75% | 300% |

---

## Correlation & Portfolio Risk

**The independence assumption breaks in stress**.

Positions that appear uncorrelated in normal markets become correlated when:
- Volatility spikes → all risky assets sell off together
- Liquidity crisis → everything correlates to cash
- Crowded trades unwind → same positions sold simultaneously

**Portfolio Kelly** (for correlated positions):
```
f_i* = Σ_j (Σ^{-1})_ij × μ_j / σ²
```
where Σ = covariance matrix of returns across all positions.

**Practical implication**:
- Two positions with 0.90 correlation → treat as one position for sizing purposes
- Diversification benefit is small between highly correlated positions
- True diversification requires positions in different risk regimes

**Stress testing**:
- Apply historical stress scenarios (2008, 2020, 2007 quant crisis)
- What is portfolio P&L if correlations go to 1 across all positions?
- Maximum correlated loss = sum of individual worst cases (assuming 100% correlation)

**Correlation breakdown in ETF stressed markets**:
- ETF ↔ underlying correlation: 0.99 normal, can drop to 0.90 in stress
- This basis risk must be hedged or priced into the spread

---

## Tail Risk vs. Sharpe

**Sharpe ratio limitations**:
```
Sharpe = (E[R] - R_f) / σ(R)
```
- Assumes normal distribution → underweights fat tails
- Strategies with high Sharpe can blow up via tail events
- "Picking up pennies in front of a steamroller" can produce Sharpe > 2 before the steamroller hits

**Better metrics**:
- **Sortino ratio**: uses downside deviation only (penalizes bad volatility, not good)
- **Calmar ratio**: annual return / max drawdown (rewards consistency)
- **Tail ratio**: ratio of 95th percentile gain to 95th percentile loss
- **Conditional VaR (CVaR)**: expected loss given you're in the worst 5% of outcomes

**VaR vs. CVaR**:
- VaR: "we lose more than $X only 5% of the time" — tells you the threshold, not what's beyond it
- CVaR: "when things go badly, we expect to lose $Y on average" — measures what actually happens in tail

**The quant firm approach**: use VaR/CVaR for reporting and limits, but stress-test against historical crisis scenarios which often exceed the VaR model's tail assumptions.

**Fat tails in financial returns**:
- Real returns have kurtosis >> 3 (leptokurtic)
- Black Swan events are ~10-100× more common than normal distribution predicts
- This is why 5-sigma events occur every few years instead of once per century
