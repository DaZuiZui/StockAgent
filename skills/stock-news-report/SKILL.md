---
name: stock-news-report
description: Use when Codex needs to collect QDII fund-related stock news, analyze bullish/bearish/neutral directional points, classify 利好/利空 impact, produce non-personalized add/reduce/hold observations, structured JSON, and a local HTML fund news report without using an API token.
---

# Stock News Report

This skill turns current QDII fund-related stock news into a structured daily HTML report. Codex does the searching and summarizing; local code validates the JSON and renders HTML.

## Inputs

- Configuration: `config/stock_news.yaml`
- Output JSON path: `data/news_YYYY-MM-DD.json`
- HTML output path: `reports/YYYY-MM-DD.html`

## Collection Rules

- Use reliable, current sources: official company releases, exchange filings, major financial news, central bank or regulator notices, and reputable market data/news sites.
- For `fund_focus`, start with the configured fund name and code. Include fresh fund announcements when they affect subscriptions, redemptions, fees, documents, manager changes, or risk disclosure.
- For `theme_discovery`, find tickers materially connected to the configured theme before summarizing.
- For emerging markets, include stocks, ADRs, and ETFs when relevant.
- For QDII funds, explain impact through fund NAV drivers: overseas market moves, RMB exchange rate, benchmark direction, top countries, sectors, and major holdings.
- Prefer material news over generic market commentary.
- Remove duplicates and near-duplicates.
- Every news item must include a URL.

## Stance Rules

Use these stance values:

- `bullish`: news likely improves growth, earnings, liquidity, valuation support, policy outlook, or demand.
- `bearish`: news likely worsens growth, earnings, liquidity, valuation support, policy outlook, or demand.
- `neutral`: news is factual but directional impact is limited or unclear.
- `mixed`: news contains meaningful positive and negative implications.

Do not write direct buy, sell, or hold advice.

## Fund Impact Rules

Use `fund_impact` to classify likely impact on the configured fund:

- `bullish`: 利好，fresh news likely supports fund NAV or sentiment.
- `bearish`: 利空，fresh news likely pressures fund NAV or sentiment.
- `neutral`: 中性，impact is limited or unclear.
- `mixed`: 多空交织，meaningful positive and negative factors coexist.

## Position Action Rules

Use `position_action` as a non-personalized observation:

- `add_watch`: 加仓观察. Use only when multiple credible drivers are positive and major risks are not dominant.
- `reduce_watch`: 减仓观察. Use when negative drivers or NAV risks are clearly dominant.
- `hold`: 不动. Use when signal is mixed, weak, stale, or insufficient.

Never write direct personalized wording such as "你应该买入". Explain the reason through news, NAV drivers, valuation/sentiment, currency, and risk.

## Direction Points

Direction points are concise things to monitor, not trading instructions. Good direction points mention:

- catalysts
- risks
- earnings or guidance
- policy or regulation
- interest rates and currency pressure
- RMB exchange-rate impact on QDII net value
- benchmark or regional index moves
- commodity sensitivity
- sector or country-level sentiment
- fund announcements such as subscription/redemption limits

## JSON Schema

Write a single JSON object:

```json
{
  "date": "YYYY-MM-DD",
  "theme": "global emerging markets",
  "fund": {
    "name": "摩根全球新兴市场混合(QDII)",
    "code": "378006",
    "manager": "摩根基金管理(中国)有限公司",
    "product_type": "QDII mixed fund",
    "benchmark": "摩根斯坦利新兴市场股票指数(总回报)"
  },
  "market_overview": {
    "summary": "One short paragraph.",
    "sentiment": "bullish | bearish | neutral | mixed",
    "fund_impact": "bullish | bearish | neutral | mixed",
    "position_action": "add_watch | reduce_watch | hold",
    "key_drivers": ["driver 1", "driver 2"]
  },
  "stocks": [
    {
      "ticker": "EEM",
      "name": "iShares MSCI Emerging Markets ETF",
      "asset_type": "ETF",
      "country_or_region": "Emerging Markets",
      "overall_stance": "mixed",
      "fund_impact": "mixed",
      "position_action": "hold",
      "direction_points": ["point 1", "point 2"],
      "news": [
        {
          "title": "News title",
          "url": "https://example.com/article",
          "source": "Source name",
          "published_at": "YYYY-MM-DD",
          "summary": "One or two sentences.",
          "stance": "bullish",
          "fund_impact": "bullish",
          "importance": 4,
          "direction_points": ["point 1"]
        }
      ]
    }
  ]
}
```

## Render

After writing JSON, run:

```bash
PYTHONPATH=src python3 -m stock_agent data/news_YYYY-MM-DD.json --out reports/YYYY-MM-DD.html
```
