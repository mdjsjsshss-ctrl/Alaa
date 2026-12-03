# Options & Volatility Trading

## Table of Contents
1. [Volatility Surface](#vol-surface)
2. [Greeks](#greeks)
3. [Delta Hedging & Dynamic Replication](#delta-hedging)
4. [Gamma-Theta Tradeoff](#gamma-theta)
5. [Skew & Term Structure](#skew-term-structure)
6. [Volatility Arbitrage](#vol-arb)
7. [Market Maker Gamma & Market Impact](#mm-gamma)

---

## Volatility Surface

A 3D surface mapping **implied volatility** (IV) across:
- **Strike price** (x-axis) → OTM puts, ATM, OTM calls
- **Expiry** (y-axis) → near-dated to long-dated
- **IV level** (z-axis) → implied by market prices via BSM inversion

**Why the surface matters**: the same underlying asset has different IV at different strikes/expiries.
This means options cannot all be priced with a single volatility number — the surface encodes the market's probability distribution of future prices.

**Key surface shapes**:
- **Skew** (equity): IV rises for lower strikes → downside protection demand
- **Smile** (FX/crypto): IV rises at both tails → crash and squeeze risk
- **Flat** (rare): uniform IV — textbook Black-Scholes world

**SABR model**: stochastic α,β,ρ model that generates analytically tractable vol surfaces.
Used to interpolate/extrapolate surface, particularly for interest rate options.

---

## Greeks

**Delta (Δ)**: ∂V/∂S — option price sensitivity to $1 change in underlying
- Call delta: 0 to +1 (ATM ≈ 0.50)
- Put delta: -1 to 0 (ATM ≈ -0.50)
- Also approximates probability of expiring in-the-money

**Gamma (Γ)**: ∂²V/∂S² = ∂Δ/∂S — delta's sensitivity to price
- Always positive for long options (calls and puts)
- Highest at ATM, especially near expiry
- Gamma accelerates near expiration → risk explodes for short options near expiry

**Theta (Θ)**: ∂V/∂t — time value decay (negative for long options)
- Long options: pay theta daily (time is your enemy)
- Short options: collect theta daily (time is your friend)

**Vega (ν)**: ∂V/∂σ — sensitivity to implied volatility changes
- Long options: benefit from rising IV
- Short options: benefit from falling IV

**Rho (ρ)**: sensitivity to interest rates — usually minor except for long-dated options

**Key tradeoff**:
```
Long option = Long gamma + Long vega − Pay theta
Short option = Short gamma + Short vega + Collect theta
```

---

## Delta Hedging & Dynamic Replication

**Goal**: create a delta-neutral position to isolate exposure to volatility, not direction.

**Procedure**:
1. Buy/sell options (establishes gamma/vega position)
2. Sell/buy underlying in amount = option delta × position size
3. Net portfolio delta = 0
4. As S moves, delta changes (due to gamma) → re-hedge by trading underlying
5. Profit/loss from hedging = realized volatility vs. implied volatility paid

**P&L equation for delta-hedged option**:
```
Daily P&L ≈ 0.5 × Γ × (ΔS)² − Θ × Δt
         = 0.5 × Γ × S² × (σ_realized² − σ_implied²) × Δt
```

**Interpretation**: 
- σ_realized > σ_implied → long option position profits
- σ_realized < σ_implied → long option position loses (paid too much for vol)

**The edge in vol trading**: not predicting direction, but predicting whether realized vol will exceed or fall short of the vol you paid (IV).

---

## Gamma-Theta Tradeoff

The central tension of options trading:

**Long gamma** (own options):
- Collect P&L from large moves via dynamic hedging
- Pay theta every day just for holding the position
- Win if: big moves happen frequently → σ_realized >> σ_implied

**Short gamma** (sell options):
- Collect theta every day
- Pay P&L when large moves happen → must sell into rallies, buy into dips
- Win if: markets are calm → σ_realized << σ_implied

**Gamma scalping** (long gamma strategy):
- Buy ATM straddle
- Delta hedge continuously
- Lock in P&L from each price oscillation
- Net profit = hedge P&L − theta paid
- Requires frequent re-hedging → high transaction costs

**Key insight**: you can be "right" about vol direction and still lose.
- If you buy an expensive straddle (high IV) and vol realizes at 80% of IV → lose money even though vol was "high"
- The surface price matters: edge = (σ_realized − σ_implied) × cost-adjusted gamma

---

## Skew & Term Structure

**Equity skew** (downside skew):
- OTM puts have higher IV than OTM calls
- Driven by: leverage effect, crash risk premium, portfolio hedging demand
- 25-delta put IV > 25-delta call IV by 3-8 vols typically
- Steeper skew = market more fearful of crash vs. rally
- Skew increases as maturity decreases (short-dated options more skewed)

**Volatility term structure**:
- **Upward sloping** (contango): near-term IV < long-term IV → market expects future vol to rise
- **Downward sloping** (backwardation): near-term IV > long-term IV → current stress, expected normalization
- Term structure flattens into events (earnings, FOMC) as near-dated IV spikes

**Trading the surface**:
- **Calendar spread**: buy near-dated, sell far-dated (or vice versa) → bet on term structure shape change
- **Risk reversal**: sell put, buy call (same expiry) → bet on skew direction
- **Butterfly**: buy ATM, sell 2× OTM → bet on realized vol staying near strike

**Event vol**: before known events (earnings, FOMC), near-dated straddle prices spike.
After event, IV collapses ("vol crush"). Market makers charge for this optionality.

---

## Volatility Arbitrage

**Pure vol arb**: exploit discrepancy between IV and expected realized vol.
- If IV = 25%, but you expect realized = 30% → buy options, delta hedge, collect gamma P&L
- Requires confidence in vol forecast and ability to delta hedge efficiently

**Cross-asset vol arb**: same underlying, different products have inconsistent IV.
- Example: SPY IV ≠ ES futures implied vol → arb between venues

**Skew arb**: surface shape is inconsistent with no-arbitrage conditions.
- Calendar spread arbitrage: near-dated IV > far-dated IV + time-value decay → arb
- Butterfly arbitrage: convexity violation in strike space → arb

**Practical challenges**:
- Transaction costs eat theoretical arb profits
- Bid-ask spreads on options are wide → surface "arbitrage" must exceed half-spread
- Gamma hedging costs (bid-ask on underlying per re-hedge) accumulate

---

## Market Maker Gamma & Market Impact

**MM gamma position**: options market makers (OMMs) often end up short gamma (sold protection to hedgers).

**Hedging flows**:
- MM short gamma → delta hedge by selling into rallies and buying into dips
- This amplifies market volatility (positive feedback loop)

**When MM is long gamma** (bought protection from retail):
- Hedges by buying into dips and selling into rallies
- Dampens market volatility (negative feedback loop)
- "Gamma wall" at high OI strikes → large pinning effect near expiry

**0DTE (zero-days-to-expiry) options**:
- Gamma near expiry is extreme → small price moves create large delta changes
- MMs must hedge aggressively → can cause intraday volatility spikes
- Growing market share → increasing intraday vol in underlying

**Gamma exposure (GEX)**:
- Sum of all MMs' gamma positions across all strikes and expiries
- Positive GEX → MM long gamma → dampening effect
- Negative GEX → MM short gamma → amplifying effect
- GEX sign change = level where market volatility dynamics flip
