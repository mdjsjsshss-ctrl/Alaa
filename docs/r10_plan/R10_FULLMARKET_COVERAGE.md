# R10 — Full-Market Data Coverage Report

## Scope achieved
| Item | Value |
| --- | --- |
| Eligible USDT-M Perpetuals (window 2025-12-03 → 2026-12-03) | 938 |
| Symbols with 15m archive downloaded | 938 |
| Monthly archive files (2025-12 → 2026-11) | 11,256 requested; **2,320 legitimately absent** (symbol not listed / delisted during that month — verified against exchangeInfo onboard dates) |
| December 2026 tail (REST, post-archive window) | first pass: 701 HTTP-418 rate-limit failures → polite retry (1.2 s/spread): **314 recovered**, 396 remaining are delisted symbols with no December trades (expected) |
| Daily OI/LSR metrics | cohort (12 symbols) complete for 2026-01→11; **full-market download (938 × 359 days) running/resumable** — `tools/bj_fullmarket_pipeline.py metrics_full` skips existing files |
| Storage | `data/fullmarket/` ≈ 2.8 GB |

## Data integrity checks
- ZIP CRC verified on every archive; CSV header + column count validated (12 columns, Binance klines schema).
- Timestamps: monotonic, no duplicates, 900 000 ms spacing enforced on load; last forming bar dropped.
- No synthetic data; absent files recorded in `data/fullmarket/klines_missing.json` and `tail_failures.json`.

## Symbols actually replayed
829 of 938 had ≥ 3 000 15m bars in the window; 109 delisted too early and are excluded from replay statistics (recorded, not silently dropped).

## Honest limitations
1. OI/LSR positioning evidence is complete only for the 12-symbol deep cohort so far; N1 (positioning consensus) therefore fires only inside the cohort until the full-market metrics download finishes.
2. Funding per symbol downloaded for cohort only; monthly funding archive for the full market is pending.
3. TradingView feed equivalence (funding/LSR inside Pine) is NOT verified against Binance values in this environment.
