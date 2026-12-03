# Alpha Research — Signal Generation & Validation

## Table of Contents
1. [Jane Street Research Philosophy](#philosophy)
2. [Alpha Signal Lifecycle](#signal-lifecycle)
3. [Feature Engineering for Finance](#feature-engineering)
4. [Backtesting Rigor](#backtesting)
5. [ML in Quant Trading](#ml-quant)
6. [From Research to Production](#research-to-production)

---

## Jane Street Research Philosophy

From Jane Street's ML guide and public materials:

**Core principle**: "We don't believe in one-size-fits-all modeling solutions. We're open to all different types of statistical and machine learning techniques."

**Research questions are genuine unknowns**: interns and researchers tackle real problems where the answer isn't known. Past projects: computational optimization, robust statistical methods for non-static markets, market impact measurement, algorithmic pattern recognition in trading behavior.

**Technology stack**:
- **OCaml**: primary production language — chosen for correctness, functional programming, type safety
- **Python**: research and prototyping
- **Custom ML infrastructure**: train models on petabytes of data, tens of thousands of GPUs
- **Rapid feedback loop**: traders and researchers sit feet apart, share same goal

**Porous boundaries**: same people do research, build models, and trade. Understanding HOW the model trades in production informs the NEXT research question. No handoff from "research" to "trading" — it's continuous.

**ML in production**: models drive trading strategies directly. "Diving deep into market data, tuning hyperparameters, debugging distributed training performance, studying how a model trades in production" — all part of the same job.

---

## Alpha Signal Lifecycle

**Stage 1: Hypothesis**
- What market inefficiency am I exploiting?
- Why does it exist? (behavioral, structural, informational)
- Why hasn't it been arbitraged away?
- What would cause it to disappear?

**Stage 2: Data & Feature Engineering**
- Source and clean relevant data
- Construct features from raw data
- Ensure no look-ahead bias

**Stage 3: In-Sample Testing**
- Compute IC on training set
- IC target: 0.05-0.10 (>0.15 = suspicious)
- Check ICIR: consistency of IC across time periods
- Require statistical significance: t-stat of IC > 2.0

**Stage 4: Out-of-Sample Validation**
- Test on held-out period never used in development
- OOS IC should be ≥ 50% of IS IC
- If OOS IC << IS IC → likely overfitted, discard

**Stage 5: Paper Trading / Simulation**
- Simulate realistic execution: slippage, market impact, bid-ask costs
- Check if edge survives after transaction costs
- Edge must be > 2× one-way transaction cost

**Stage 6: Live Deployment**
- Start with small size (10-25% of Kelly)
- Monitor live IC vs. expected IC
- Set kill switch: if IC goes negative for N consecutive periods → halt

---

## Feature Engineering for Finance

**Time series features**:
- Rolling returns (1d, 5d, 20d, 60d momentum)
- Rolling volatility (realized vol on different windows)
- Volume-weighted price (VWAP deviation)
- Bid-ask spread (measure of liquidity)
- Order book imbalance (leading indicator of short-term price pressure)

**Cross-sectional features** (relative to universe):
- Z-score of momentum relative to peers
- Percentile rank of valuation metrics
- Relative strength vs. sector

**Alternative data signals**:
- Earnings call NLP sentiment
- Satellite imagery (parking lot counts, shipping traffic)
- Web scraping (job postings, product reviews, credit card data)
- Options flow (unusual large options activity)

**Feature stationarity**:
- Raw price levels are nonstationary → use returns, not prices
- Ratios (P/E, EV/EBITDA) are more stationary than absolute values
- Test all features for stationarity (ADF test) before using in linear models

**Avoiding look-ahead bias**:
- Use only data available at the time the signal would have been computed
- Adjust for reporting lags (earnings announced 30+ days after quarter end)
- Adjust for survivorship bias (include delisted stocks in backtest)
- Point-in-time databases critical for fundamental data

---

## Backtesting Rigor

**The enemies of a valid backtest**:

1. **Look-ahead bias**: using future data to construct past signals
   - Fix: strict timestamp discipline, point-in-time data

2. **Survivorship bias**: only testing on stocks that exist today
   - Fix: include all historical constituents, including delisted/bankrupt

3. **Overfitting / data snooping**: running 1000 backtests, reporting the best
   - Statistics: with 1000 trials at 5% significance, expect 50 false positives
   - Fix: hold out a test set, apply multiple hypothesis testing corrections

4. **Transaction cost underestimation**: using mid-prices instead of traded prices
   - Fix: apply realistic half-spread + market impact model

5. **Capacity overestimation**: assuming you can trade any size at quoted prices
   - Fix: scale down position size based on ADV (average daily volume) participation rate

**Multiple hypothesis testing**:
- If testing k signals, true significance threshold = α/k (Bonferroni) or use BH correction
- Rademacher Antiserum: measures how much signal covaries with random noise
- A signal surviving these corrections has much stronger evidence of reality

**Haircut rule of thumb**: take backtest Sharpe and cut it in half → that's your live expectation.

**Overfitting red flags**:
- IS IC > 0.15
- Backtest Sharpe > 3
- Strategy works only in specific sub-periods
- Strategy has many parameters tuned to historical data
- No economic intuition for why the signal should work

---

## ML in Quant Trading

**Where ML excels**:
- Non-linear feature interactions (tree models, neural nets)
- High-dimensional feature spaces (100s of signals → 1 prediction)
- Pattern recognition in unstructured data (NLP, image)
- Regime detection (hidden Markov models, clustering)

**Where ML struggles**:
- Small datasets (financial data is scarce vs. labeling cost)
- Non-stationarity (distributions shift over time)
- Overfitting (models find spurious patterns in noisy data)
- Interpretability (can't audit a deep net's trading logic easily)

**Jane Street ML approach** (from ML guide):
- Models drive trading directly, not as an advisory layer
- PyTorch used internally, but "use what you're best at"
- Deep learning for alpha generation; traditional statistics for risk/factor models
- Understand the FULL lifecycle: data → training → inference → production monitoring
- ML Engineer: focus on implementation, efficiency, GPU/TPU optimization
- ML Researcher: focus on model selection, loss functions, novel architectures

**Practical ML for signals**:
```python
# Rolling IC computation
def rolling_ic(signals, returns, window=252):
    ic_series = []
    for t in range(window, len(signals)):
        ic = pearsonr(signals[t-window:t], returns[t-window:t])[0]
        ic_series.append(ic)
    return pd.Series(ic_series)

# Signal threshold: deploy if mean_ic > 0.05 AND icir > 1.0
mean_ic = rolling_ic.mean()
icir = rolling_ic.mean() / rolling_ic.std()
```

**Regularization for financial ML**:
- L2 (Ridge): shrinks coefficients, reduces overfitting
- L1 (Lasso): sparsity, selects most important features
- Dropout: for neural nets, prevents co-adaptation of features
- Early stopping: monitor validation IC, stop when it peaks

---

## From Research to Production

**Jane Street model**: research and production are NOT separate phases.

**Feedback loop**:
1. Observe anomaly in live trading data
2. Form hypothesis about cause
3. Build model/signal
4. Backtest + paper trade
5. Deploy at small size
6. Observe live behavior → go to step 1

**Production monitoring**:
- Live IC vs. expected IC: signal health check
- Position attribution: which signals are driving P&L?
- Transaction cost analysis (TCA): are we trading at expected prices?
- Model drift detection: has the underlying data distribution shifted?

**Kill switches**:
- IC negative for >20 days consecutively → pause signal
- Position exceeds 3× daily ADV → reduce size
- Drawdown exceeds threshold → halt new trades
- Correlation to book exceeds limit → reduce exposure

**The Jane Street edge formula**:
```
Edge = (Signal Quality × Execution Quality × Risk Management) - (Transaction Costs + Adverse Selection)
```
Weaken any of the five terms and the strategy becomes unprofitable. This is why Jane Street invests equally in technology (execution) and research (signal quality).
