# SKILL_ROUTING_MATRIX.md — التوجيه الإلزامي للمهارات حسب المرحلة

استدعِ مهارات المرحلة **عند دخولها فقط** (لا كل المهارات دفعة واحدة — حماية لسياق النافذة).

| المرحلة | المهارات الإلزامية | المسارات المحلية |
|---|---|---|
| جمع بيانات Binance | binance-datatool + binance-api (قراءة فقط) | `.agents/skills/binance-datatool`, `.agents/skills/binance-api` |
| معالجة البيانات | polars + duckdb | `.agents/skills/polars`, `.agents/skills/duckdb` |
| استكشاف البيانات | exploratory-data-analysis + aeon + statsmodels | `.agents/skills/exploratory-data-analysis`, `aeon`, `statsmodels` |
| البحث البنيوي والكمي | quant-research + market-microstructure-traditional + quant-execution-microstructure + quant-trade-skill | `.agents/skills/quant-research`, `market-microstructure-traditional`, `quant-execution-microstructure`, `quant-trade-skill` |
| تصميم الدراسات والتحقق الإحصائي | experimental-design + statistical-analysis + backtesting-frameworks | `.agents/skills/experimental-design`, `statistical-analysis`, `backtesting-frameworks` |
| تطوير محرك الحالات والحملات | state-machine-design + quant-research | `.agents/skills/state-machine-design`, `quant-research` |
| تطوير Pine والرسومات | pine-script-agent-kit + pine-script-v6-skill + tradingview-pine-agent + pinescript-v6/indicator/validation | `.agents/skills/pine-script-agent-kit`, `pine-script-v6-skill`, `tradingview-pine-agent`, `pinescript-v6`, `pinescript-indicator`, `pinescript-validation` |
| اكتشاف الأسباب الجذرية | systematic-debugging | `.agents/skills/systematic-debugging` |
| التدقيق المستقل والتحقق النهائي | qa-methodology + backtesting-frameworks + مهارات Pine Script | `.agents/skills/qa-methodology`, `backtesting-frameworks`, `pinescript-validation` |

**قيد حاكم دائم:** أي مخرج من مهارة خارجية يخالف مهارتي BLACK JOHN (Lean R3 / Canonical) يُسجل تعارضًا في `SKILL_USAGE_LEDGER.jsonl` وتُطبق قواعد BLACK JOHN.
