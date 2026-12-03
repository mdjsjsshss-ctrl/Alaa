# Market Microstructure — Order Flow, Price Discovery, VPIN

## Table of Contents
1. [Price Discovery Fundamentals](#price-discovery)
2. [Order Flow & Toxicity](#order-flow)
3. [VPIN — Volume-Synchronized PIN](#vpin)
4. [Adverse Selection Models](#adverse-selection-models)
5. [HFT & Market Structure](#hft)
6. [Practical Implications for Traders](#practical)

---

## Price Discovery Fundamentals

**Price discovery** = the process by which new information is incorporated into prices.

**Two mechanisms**:
1. **Informed trading**: traders with private information submit orders that move prices toward fundamental value
2. **Quote updating**: market makers update quotes based on observed order flow (Bayesian updating)

**Kyle (1985) model**:
- Informed traders have fundamental value V, submit orders strategically to maximize profit
- Market maker observes total order flow = informed + noise trades
- Market maker sets price = E[V | order flow] (Bayesian update)
- Equilibrium: informed traders split their information into multiple orders (strategic order splitting)
- **Lambda (λ)** = Kyle's lambda = price impact per unit of order flow

**Glosten-Milgrom (1985) model**:
- Probability π of informed trading drives the spread
- Market maker loses to informed traders on average → must recover this from uninformed traders
- Minimum spread = 2 × E[adverse selection cost]
- Spread = 2 × (V_H - V_L) × π / (1 + something)

**Information in order flow**: buying pressure suggests asset is undervalued; selling pressure suggests overvalued. This is the fundamental link between order flow and price.

---

## Order Flow & Toxicity

**Order flow imbalance (OFI)**:
```
OFI = Buy volume - Sell volume (over some window)
```
Persistent positive OFI → buying pressure → price rises
Persistent negative OFI → selling pressure → price falls

**Signed order flow** (Lee-Ready algorithm for tick data):
- Uptick rule: trade at price > previous → classify as buy
- Downtick rule: trade at price < previous → classify as sell
- Modern alternative: compare to quoted midprice

**Order flow toxicity**: the degree to which incoming orders are from informed traders.
- High toxicity → market maker is being adversely selected
- Low toxicity → order flow is from noise traders (safe to quote tight)

**Bagehot (1971) insight**: the spread is purely compensation for adverse selection.
In a world without informed traders, spreads would collapse to transaction costs only.

---

## VPIN — Volume-Synchronized PIN

**PIN (Probability of Informed Trading)** — Easley et al. (1996):
- Model: each day, with probability α, an information event occurs
- On information days, informed traders arrive at rate μ; uninformed at rate ε
- Estimate α, μ, ε, δ from daily buys and sells
- PIN = αμ / (αμ + 2ε)
- Limitation: calculated daily → too slow for HFT

**VPIN (Volume-Synchronized PIN)** — Easley, López de Prado, O'Hara (2012):
```
VPIN = |Buy volume - Sell volume| / Total volume
```
Computed over equal-volume time buckets (not equal-time buckets).

**Volume synchronization**: uses volume buckets instead of time buckets.
- Each bucket = fixed number of shares/contracts
- Captures order flow dynamics regardless of time of day
- More sensitive to bursts of informed trading than time-based measures

**Interpretation**:
- VPIN → 0: order flow balanced, safe to quote tight
- VPIN → 1: order flow heavily one-sided → high probability of informed trading
- VPIN sudden spike: likely an information event → MM should widen spreads or pull quotes

**Flash Crash early warning**:
- May 6, 2010: VPIN reached historical highs 1 hour before the crash
- Suggests informed traders were systematically hitting bids well before price collapse
- VPIN Granger-causes volatility in E-mini S&P futures

---

## Adverse Selection Models

**Probability of being adversely selected** depends on:
1. **Fraction of informed traders** in the market (PIN/VPIN)
2. **Size of the information advantage** (how much the informed knows)
3. **Speed of the market maker** (can they update before being picked off?)

**The picking-off cost**:
```
Adverse selection cost = P(informed) × E[price move after fill]
```

**Market maker response to high VPIN**:
- Widen bid-ask spread (charge more for providing liquidity)
- Reduce quoted size (limit exposure)
- Temporarily withdraw from market ("I'm out")
- Switch to more defensive hedge instruments

**Order toxicity in different market types**:
| Market Type | Typical Toxicity | MM Response |
|------------|-----------------|-------------|
| ETF (large cap) | Low | Tight spread, large size |
| Credit bonds | Medium-High | Wider spread, smaller size |
| Individual stocks at earnings | Very high | Wide spread or no quote |
| Dark pools | Unknown | High risk of adverse selection |

---

## HFT & Market Structure

**High-frequency trading roles**:
1. **Market making**: continuously quote bid/offer, earn spread, update in microseconds
2. **Statistical arbitrage**: exploit price discrepancies across venues
3. **Latency arbitrage**: react to information faster than slower participants

**Co-location**: placing servers physically adjacent to exchange matching engines.
- Reduces round-trip latency from milliseconds to microseconds
- Allows MM to update quotes before being picked off by stale-price arbitrageurs

**Maker-Taker fee model**: exchanges pay rebates to liquidity providers (makers), charge liquidity takers.
- Creates incentive structure: passive quoting is profitable even with zero spread capture
- Drives competition for queue priority at best prices

**Lit vs. Dark markets**:
| | Lit (Exchange) | Dark Pool |
|---|---|---|
| Pre-trade transparency | Full (visible NBBO) | None |
| Post-trade reporting | Immediate (TRACE for bonds) | Delayed |
| Adverse selection | Moderate | High (often informed flow) |
| Price discovery | High | Low |

**Electronification** (from Jane Street Credit ETF paper):
- Bond markets becoming more electronic → faster price discovery
- Portfolio trading (execute 100+ bonds in one negotiation) → reduces liquidity mismatch
- More electronic → less information asymmetry → tighter spreads

---

## Practical Implications for Traders

**Before quoting**:
1. Check VPIN / order imbalance → is flow toxic right now?
2. Check news calendar → any scheduled information events (earnings, FOMC)?
3. Check correlation to known information events → is price moving on information or noise?

**During quoting**:
- Monitor real-time fill rates: faster fills = more toxic flow = widen spread
- Monitor P&L attribution: if consistently losing on fills → adverse selection, must widen
- Update beliefs on each fill (Bayesian)

**After fill**:
- Calculate realized adverse selection: how much did price move against you after the fill?
- Compare to expected: if worse than expected → market conditions have changed

**Market impact model** (for execution):
```
Market impact ≈ σ × sqrt(Q / ADV)
```
where:
- Q = order quantity
- ADV = average daily volume
- σ = daily return volatility

For large orders (>5% ADV): use TWAP/VWAP execution to minimize impact.
For small orders (<0.5% ADV): market order is fine.

**VPIN as a trading signal**:
- High VPIN before catalyst → informed trading → follow the direction (momentum)
- High VPIN without obvious catalyst → potential hidden information → be cautious, widen quotes
- VPIN spike + unusual options activity → likely M&A or earnings leak → exit passive positions
