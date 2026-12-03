# ETF Arbitrage — Jane Street's Core Business

## Table of Contents
1. [ETF Structure & NAV](#etf-structure)
2. [Creation/Redemption Mechanism](#creation-redemption)
3. [Arbitrage Loop](#arbitrage-loop)
4. [Delta-Neutral Hedging](#delta-neutral-hedging)
5. [Stressed Market Dynamics](#stressed-markets)
6. [Practical Trade Examples](#trade-examples)

---

## ETF Structure & NAV

An ETF is a basket of securities trading on exchange like a single stock.

**Net Asset Value (NAV)** = sum of market values of all underlying holdings ÷ shares outstanding

**iNAV** (intraday NAV) = real-time estimate of NAV, updated continuously during trading hours

**Premium** = ETF market price > NAV → arbitrageurs create new shares → supply increases → price falls back
**Discount** = ETF market price < NAV → arbitrageurs redeem shares → supply decreases → price rises back

In stressed credit markets, ETF prices can trade at significant discounts NOT because the ETF is broken, but because:
1. Bond pricing services lag real-time market dynamics
2. NAV is calculated using stale end-of-day bond marks
3. Market makers know actual bond bids are lower → bid ETF lower than published NAV
→ **ETF discount = accurate price discovery, not malfunction**

---

## Creation/Redemption Mechanism

The arbitrage infrastructure that keeps ETF prices tied to NAV.

**Authorized Participants (APs)** are broker-dealers with contractual rights to:
- **Create**: deliver basket of underlying securities → receive ETF shares
- **Redeem**: deliver ETF shares → receive basket of underlying securities

Three redemption types:
1. **In-kind pro-rata**: AP delivers ETF units, receives bonds matching fund's exact weights
2. **In-kind custom**: AP receives a custom basket (fewer, larger positions) — more efficient to sell
3. **Cash redemption**: AP receives cash; ETF issuer handles selling the bonds

**AP structure**:
- APs bear NO market risk — they're agents/facilitators earning fees
- They have no obligation to create/redeem, but have strong commercial incentive to do so
- AP function is operational, not risk-taking

---

## Arbitrage Loop

**When ETF trades at PREMIUM** (price > NAV):
```
Step 1: Short-sell ETF shares at elevated market price
Step 2: Buy underlying basket of stocks/bonds at NAV cost
Step 3: Deliver basket to fund → receive ETF shares → cover short
Step 4: Profit = (ETF price - NAV) - transaction costs
```

**When ETF trades at DISCOUNT** (price < NAV):
```
Step 1: Buy ETF shares at depressed market price
Step 2: Redeem ETF shares → receive underlying basket
Step 3: Sell underlying basket at NAV-level prices
Step 4: Profit = (NAV - ETF price) - transaction costs
```

**Position is delta-neutral**: long ETF + short underlying (or vice versa) → market moves cancel out.

**Key insight from Jane Street**: only a FRACTION of trades result in actual creations/redemptions. Market makers more often:
- Hedge with correlated ETFs in the same segment
- Hedge with CDX (credit default swap indices) or futures
- Warehouse the risk temporarily and wait for two-sided flow

The textbook creation/redemption is the option of last resort, not the first tool.

---

## Delta-Neutral Hedging

**Delta** = sensitivity of position value to underlying price movement

**Delta-neutral arbitrage**: construct a portfolio where Δ_ETF + Δ_hedge = 0

For equity ETFs:
```
Long 1000 SPY shares (Δ = +1000 × price)
Short S&P 500 futures equivalent (Δ = -1000 × price)
Net delta = 0 → P&L from spread, not market direction
```

**Hedge selection hierarchy** (cheapest to most expensive):
1. Proxy instruments (CDX, futures, similar ETF) — fastest, cheapest, but basis risk
2. ETF-to-ETF within same segment
3. Direct underlying (bonds/stocks) — most accurate but slowest, highest cost

**Basis risk**: the risk that the hedge instrument moves differently from the hedged position
- Basis widens in stressed markets → proxies become less reliable
- Market makers factor basis risk into spread width

---

## Stressed Market Dynamics

From Jane Street's Credit ETF paper (2019):

**Normal conditions** (two-sided flows):
- "Buy on bid, sell on offer" strategies → low-risk spread capture
- Minimal inventory accumulation
- Tight spreads, deep markets

**Stressed conditions** (one-sided flows, persistent selling):
```
Investor sells ETF → MM buys ETF (long ETF)
MM redeems ETF → receives bonds
MM tries to sell bonds → bond market is illiquid
MM bid prices fall → ETF spread widens
```

**Spread widening mechanism**:
- Bond bid prices fall (hard to sell bonds)
- MM reflects this by widening ETF bid
- ETF appears to trade at "discount to NAV"
- But this is the REAL NAV, not the stale published NAV

**Why ETFs don't cause systemic risk** (Jane Street's argument):
- ETFs are unlevered baskets — no hidden leverage
- Selling ETFs ≡ selling the underlying (just a more efficient route)
- Liquidity mismatch is a feature: ETF spreads widen to reflect true underlying liquidity
- ETF investors bear their own transaction costs (unlike mutual fund investors who dilute remaining shareholders)

**ETF vs. Mutual Fund in stress**:
| | ETF | Mutual Fund |
|---|---|---|
| Transaction costs | Borne by buyer/seller (via spread) | Borne by remaining shareholders |
| Redemption incentive in stress | Discouraged (pay higher spread) | Encouraged (exit at stale NAV) |
| Price transparency | Real-time | End-of-day NAV |

---

## Practical Trade Examples

**Case: High-Yield Bond ETF (HYG) during stress**
- Normal: bid-ask = 1 cent, depth = $22M within 6bps
- Oct 2018 stress: spread widened slightly, depth fell to $17M
- NAV discount reached -0.41% → not ETF "breaking", just bond market repricing

**Case: Floating-Rate ETF (FLOT) Dec 2018**
- Rate hike expectations reversed → massive one-sided selling
- Bond discount margins spiked → MM couldn't sell notes easily
- FLOT bid price dropped ~1% → reflected true real-time bond market
- Bid-ask spread widened, volume actually increased
- Recovery was swift once selling pressure normalized

**Key lesson**: ETF discount during stress = information signal about underlying liquidity.
Trade implication: ETF discount > transaction cost of underlying → profitable arbitrage opportunity.
