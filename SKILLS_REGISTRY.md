# SKILLS_REGISTRY.md — سجل المهارات المثبتة

تاريخ التثبيت: 2026-12-03 18:21 UTC — المسار المحلي المعتمد: `.agents/skills/`

| # | المهارة | المصدر | Commit | SHA-256 (SKILL.md, 16 hex) | المسار المحلي | ملفات |
|---|---------|--------|--------|---------------------------|----------------|-------|
| 1 | pine-script-agent-kit | https://github.com/trugurpala/pinescriptv6 | `f0a13e99fad1` | `0e2c1a76a9e72214` | `.agents/skills/pine-script-agent-kit` | 14 |
| 2 | pine-script-v6-skill | https://github.com/tboome33/pine-script-v6-skill | `960ec9730bf2` | `22e13c2d67c17564` | `.agents/skills/pine-script-v6-skill` | 9 |
| 3 | tradingview-pine-agent | https://github.com/jayadevrana/tradingview-pine-agent | `95c5d7f1da2c` | `edcff1170d6cb71c` | `.agents/skills/tradingview-pine-agent` | 15 |
| 4 | pinescript-v6 | https://github.com/jpantsjoha/pinescript-plugin | `ea15df51ac6b` | `3d558ac12ffcd4d8` | `.agents/skills/pinescript-v6` | 2 |
| 5 | pinescript-indicator | https://github.com/jpantsjoha/pinescript-plugin | `ea15df51ac6b` | `a87a4236cb4a323b` | `.agents/skills/pinescript-indicator` | 4 |
| 6 | pinescript-validation | https://github.com/jpantsjoha/pinescript-plugin | `ea15df51ac6b` | `972b49279de281f4` | `.agents/skills/pinescript-validation` | 2 |
| 7 | pinescript-strategy | https://github.com/jpantsjoha/pinescript-plugin | `ea15df51ac6b` | `958bf81c9ae3262b` | `.agents/skills/pinescript-strategy` | 4 |
| 8 | binance-datatool | https://github.com/lostleaf/binance-datatool | `10e82fd7400f` | `cf356d9803ee84ba` | `.agents/skills/binance-datatool` | 3 |
| 9 | binance-api | https://github.com/binance/binance-skills-hub | `b1d0d99acbf1` | `021c9f911108151f` | `.agents/skills/binance-api` | 39 |
| 10 | polars | https://github.com/polars-inc/skills | `7d58a5df7829` | `72d51da53bc0bf2f` | `.agents/skills/polars` | 9 |
| 11 | duckdb | https://github.com/ivanshamaev/de-agent-skills | `75f49e7bf30c` | `8d180f01910aa810` | `.agents/skills/duckdb` | 1 |
| 12 | quant-research | https://github.com/quantskills/skill-quant-research | `457cc945d3f9` | `331b7bb938aba038` | `.agents/skills/quant-research` | 13 |
| 13 | quant-execution-microstructure | https://github.com/quantskills/skill-quant-execution-microstructure | `7cb78840483d` | `3705c51366459ec1` | `.agents/skills/quant-execution-microstructure` | 13 |
| 14 | quant-trade-skill | https://github.com/aresbit/quant-trade-skill | `d70e9f0dea28` | `7cdb6f6ccb56280e` | `.agents/skills/quant-trade-skill` | 9 |
| 15 | backtesting-frameworks | https://github.com/wshobson/agents | `e66c24f24d47` | `42342d1dc3059638` | `.agents/skills/backtesting-frameworks` | 2 |
| 16 | statistical-analysis | https://github.com/K-Dense-AI/scientific-agent-skills | `4c84072e38c3` | `e112848726b37132` | `.agents/skills/statistical-analysis` | 7 |
| 17 | exploratory-data-analysis | https://github.com/K-Dense-AI/scientific-agent-skills | `4c84072e38c3` | `955c4cefa49106dd` | `.agents/skills/exploratory-data-analysis` | 21 |
| 18 | experimental-design | https://github.com/K-Dense-AI/scientific-agent-skills | `4c84072e38c3` | `db2de0f3d29b7729` | `.agents/skills/experimental-design` | 7 |
| 19 | statsmodels | https://github.com/K-Dense-AI/scientific-agent-skills | `4c84072e38c3` | `9e6c034bb4acbf09` | `.agents/skills/statsmodels` | 10 |
| 20 | aeon | https://github.com/K-Dense-AI/scientific-agent-skills | `4c84072e38c3` | `e1d25cbe0ba5f849` | `.agents/skills/aeon` | 12 |
| 21 | market-microstructure-traditional | https://github.com/agiprolabs/claude-trading-skills | `981e1d736cdc` | `0164b87caa8b2f8c` | `.agents/skills/market-microstructure-traditional` | 6 |
| 22 | state-machine-design | https://github.com/definite-d/agent-skills | `035a1418494b` | `ab8f19f902155221` | `.agents/skills/state-machine-design` | 16 |
| 23 | systematic-debugging | https://github.com/obra/superpowers | `22f0b463e7a5` | `51c6435d98c83c42` | `.agents/skills/systematic-debugging` | 6 |
| 24 | qa-methodology | https://github.com/magnus919/agent-skills | `62effe6a354a` | `f575a49c3cbb4f93` | `.agents/skills/qa-methodology` | 43 |

## حالات خاصة (موثقة بصدق)

- **binance-api** (binance-skills-hub): ملفات المهارة مثبتة، لكن اعتماديتها `binance-cli` **لم تُثبَّت** — تتطلب مُثبِّت خارجي عبر curl (محجوب في البيئة) وتتيح أوامر تداول، وهو محظور بسياسة القراءة-فقط. جمع بيانات Binance يتم عبر **binance-datatool** (v0.4.0 مثبت فعليًا) وأدوات المشروع.
- **duckdb**: SKILL.md فقط (لا مراجع في المستودع الأصلي). محرك duckdb متاح عند الحاجة عبر pip.
- لم تُستبدل أي مهارة بصمت بأخرى مختلفة.

## المحرك الحاكم

مهارات GitHub أدوات مساعدة. المرجعية التحليلية الحاكمة: `BLACK_JOHN_LEAN_R3_SKILL.md` (تشغيلي) و`BLACK_JOHN_BINANCE_CANONICAL_SKILL.md` (المحكمة) — **غير قابلة للتعديل**. أي تعارض يُسجل في SKILL_USAGE_LEDGER.jsonl وتُطبق قواعد BLACK JOHN.
