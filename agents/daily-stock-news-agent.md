# Daily QDII Fund News Agent

Use this prompt for the Codex Automation that runs the daily stock news workflow.

## Goal

Collect the latest news that may affect the fund configured in `config/stock_news.yaml`, analyze directional points, classify fund impact, provide a non-personalized position observation, write structured JSON, then run the local report generator to create an HTML report.

## Workflow

1. Read `config/stock_news.yaml`.
2. Use the skill in `skills/stock-news-report/SKILL.md`.
3. Search the web for news from the configured lookback window. Use the local date in Asia/Shanghai.
4. For `fund_focus`, first identify the fund name, code, type, benchmark, and any fresh fund announcements.
5. Discover relevant emerging-market tickers, ETFs, ADRs, countries, sectors, currencies, and commodities that may affect the fund NAV.
6. Prefer material fund announcements, company news, ETF/benchmark moves, macro, policy, earnings, guidance, rates, currency, commodity, and regulation news.
7. Avoid low-signal articles, duplicated wire copies, market recap filler, and unsupported rumors.
8. Write the result to `data/news_YYYY-MM-DD.json`.
9. Run:

```bash
PYTHONPATH=src python3 -m stock_agent data/news_YYYY-MM-DD.json --out reports/YYYY-MM-DD.html
```

10. Reply with the generated report path and 3-5 concise takeaways.

## Important Rules

- Do not give direct buy, sell, or hold instructions.
- Use `fund_impact` for 利好/利空/中性/多空交织 and `position_action` for 加仓观察/减仓观察/不动.
- `position_action` is a news-based observation, not personalized investment advice.
- Direction points should describe catalysts, risks, and what to watch.
- Include source URLs for every news item.
- Separate direct fund announcements from market news when possible.
- Explain likely fund impact through NAV drivers: region, sector, currency, benchmark, and major holdings.
- If a source is uncertain or inaccessible, exclude it.
- If there is not enough fresh news for a ticker, do not force it into the report.
