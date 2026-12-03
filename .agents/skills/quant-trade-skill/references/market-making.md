# Market Making — Jane Street Framework

## Table of Contents
1. [Core Mechanics](#core-mechanics)
2. [Avellaneda-Stoikov Optimal Quoting](#avellaneda-stoikov)
3. [Inventory Management](#inventory-management)
4. [Adverse Selection](#adverse-selection)
5. [Spread Determination](#spread-determination)
6. [Jane Street Practice](#jane-street-practice)

---

## Core Mechanics

Market making = providing liquidity by continuously quoting bid (buy) and offer (sell).
Revenue comes from the spread; risk comes from inventory accumulation.

**Trade execution vocabulary** (Jane Street standard):
```
"34 bid for 100"       → buy 100 at $34
"100 at 36"            → sell 100 at $36
"34 at 36, 100 up"     → two-sided market, spread = $2
"sold"                 → hit your bid (you buy, counterparty sells)
"take 'em"             → lift your offer (you sell, counterparty buys)
"I'm out"              → cancel quote
```

**The fundamental equation**:
```
Expected P&L per round-trip = Spread/2 - Adverse Selection Cost - Inventory Carry Cost
```

---

## Avellaneda-Stoikov Optimal Quoting

The canonical quantitative model for market making (Avellaneda & Stoikov, 2008).

**Core insight**: a market maker's "fair value" is NOT the mid-price — it depends on current inventory.

**Reservation price** (risk-adjusted mid):
```
r = s - q·γ·σ²·(T-t)
```
where:
- `s` = mid-price
- `q` = current inventory (signed: + = long, - = short)
- `γ` = risk aversion parameter
- `σ²` = price variance
- `T-t` = time remaining

When `q > 0` (long): reservation price falls below mid → bias quotes to sell
When `q < 0` (short): reservation price rises above mid → bias quotes to buy

**Optimal spread**:
```
δᵃ + δᵇ = γ·σ²·(T-t) + (2/γ)·ln(1 + γ/κ)
```
where `κ` = order arrival sensitivity parameter.

**Key parameters and their effect**:
| Parameter | Effect on Spread | Effect on Behavior |
|-----------|-----------------|-------------------|
| High γ (risk aversion) | Wider | More conservative, fewer fills |
| Low γ | Tighter | More aggressive, more fills |
| High σ (volatility) | Wider | More price risk per fill |
| High κ (liquid market) | Tighter | Orders arrive faster → more fills per unit spread |

**γ = 0** collapses to pure adverse-selection-based spread with no inventory skew.

---

## Inventory Management

**The key problem**: accumulated inventory creates directional exposure that can wipe out spread income.

**Three hedging strategies** (Jane Street's ETF playbook applies universally):

1. **Classic arb hedge**: immediately convert position to underlying and sell (expensive but risk-free)
2. **Warehouse risk**: hold inventory, wait for natural two-sided flow (cheapest but risky in one-sided markets)
3. **Proxy hedge**: sell correlated instrument (CDX, futures, another ETF) — cheaper than underlying, but basis risk

**Decision rule**: choose option with lowest all-in risk-adjusted cost. In practice, use all three simultaneously.

**Inventory limits**: set absolute position limits based on:
- Capital available
- Daily volatility of the instrument
- Correlation with existing book

---

## Adverse Selection

The fundamental enemy of market making.

**Definition**: passive orders fill quickly when they should fill slowly. When your bid gets hit, the informed trader knows something you don't — the asset is worth less than your bid.

**Glosten-Milgrom (1985) framework**:
- Every incoming order has probability `π` of being "informed"
- Market maker's bid-ask spread must cover: E[loss to informed | fill] × π
- Minimum spread = 2 × adverse selection component

**Updating on fill** (Bayes):
```
E[fair value | bid filled] < pre-fill E[fair value]
E[fair value | offer lifted] > pre-fill E[fair value]
```

**Practical test**: "Conditional on my order being filled, would I still want to have done this trade?"
If no → your spread was too tight or you're trading in the wrong market.

**Groucho Marx principle**: "I don't want to belong to any club that will accept me as a member."
→ If someone eagerly hits your bid, they probably know more than you.

---

## Spread Determination

Spread must cover three costs:
1. **Adverse selection component**: compensation for trading against informed counterparties
2. **Inventory carrying cost**: mark-to-market risk of holding inventory
3. **Operational cost**: technology, capital, execution fees

**Spread width heuristics**:
- Tight when: high liquidity, verifiable fair value, symmetric order flow
- Wide when: one-sided flow, complex underlying, uncertain fair value, stressed market
- Max tightness: at the point where expected adverse selection loss = 0

**In stressed markets** (from Jane Street Credit ETF paper):
- Underlying illiquidity → ETF spread widens proportionally
- Market maker must reflect true cost of laying off risk
- NAV discount ≠ ETF "breaking" — it reflects real-time bond prices that pricing services can't track

---

## Jane Street Practice

**Two-sided markets**: when flows are balanced, market makers earn the spread risk-free. When flows become one-sided, risk-taking ability determines who stays in the market.

**Layoff options in one-sided flow** (from Jane Street Credit ETF paper):
1. Redeem ETF → sell underlying bonds (classic, textbook, but only a fraction of actual trades)
2. Hold inventory and wait for buyers to return
3. Hedge with correlated instrument (CDX, futures, similar ETFs)
4. Sell more patiently over time → reduces market impact

**Competitive dynamic**: market makers who manage risk most efficiently can afford the tightest spreads → win more flow → refine their risk management → compound advantage.

**Key insight**: ETF bid-ask spread is NOT a tax on investors — it's a direct measure of the cost of accessing liquidity in the underlying. Market makers make this cost transparent (unlike mutual funds which hide it in NAV dilution).
