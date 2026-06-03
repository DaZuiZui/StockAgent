from __future__ import annotations

import datetime as dt
import html
import json
import pathlib
import re
from typing import Any


STANCE_LABELS = {
    "bullish": "偏多",
    "bearish": "偏空",
    "neutral": "中性",
    "mixed": "多空交织",
}

IMPACT_LABELS = {
    "bullish": "利好",
    "bearish": "利空",
    "neutral": "中性",
    "mixed": "多空交织",
}

ACTION_LABELS = {
    "add_watch": "加仓观察",
    "reduce_watch": "减仓观察",
    "hold": "不动",
}

STANCE_ALIASES = {
    "偏多": "bullish",
    "利多": "bullish",
    "利好": "bullish",
    "看多": "bullish",
    "偏空": "bearish",
    "利空": "bearish",
    "利差": "bearish",
    "看空": "bearish",
    "中性": "neutral",
    "多空交织": "mixed",
    "mixed": "mixed",
}

ACTION_ALIASES = {
    "add_watch": "add_watch",
    "increase_watch": "add_watch",
    "add": "add_watch",
    "加仓": "add_watch",
    "加仓观察": "add_watch",
    "reduce_watch": "reduce_watch",
    "decrease_watch": "reduce_watch",
    "reduce": "reduce_watch",
    "减仓": "reduce_watch",
    "减仓观察": "reduce_watch",
    "hold": "hold",
    "unchanged": "hold",
    "no_action": "hold",
    "不动": "hold",
    "暂不调整": "hold",
}


def load_payload(path: pathlib.Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)
    if not isinstance(payload, dict):
        raise ValueError("Top-level JSON value must be an object.")
    return payload


def validate_payload(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if not isinstance(payload.get("date"), str) or not payload["date"].strip():
        errors.append("date must be a non-empty string.")

    stocks = payload.get("stocks")
    if not isinstance(stocks, list):
        errors.append("stocks must be a list.")
        return errors

    for stock_index, stock in enumerate(stocks):
        path = f"stocks[{stock_index}]"
        if not isinstance(stock, dict):
            errors.append(f"{path} must be an object.")
            continue

        if not _non_empty_string(stock.get("ticker")):
            errors.append(f"{path}.ticker must be a non-empty string.")

        news_items = stock.get("news")
        if not isinstance(news_items, list):
            errors.append(f"{path}.news must be a list.")
            continue

        for news_index, item in enumerate(news_items):
            news_path = f"{path}.news[{news_index}]"
            if not isinstance(item, dict):
                errors.append(f"{news_path} must be an object.")
                continue
            for field in ("title", "url", "source", "summary", "stance"):
                if not _non_empty_string(item.get(field)):
                    errors.append(f"{news_path}.{field} must be a non-empty string.")
            if _non_empty_string(item.get("url")) and not _looks_like_url(item["url"]):
                errors.append(f"{news_path}.url must start with http:// or https://.")

    return errors


def safe_report_name(payload: dict[str, Any]) -> str:
    date = str(payload.get("date") or dt.date.today().isoformat())
    safe_date = re.sub(r"[^0-9A-Za-z_-]+", "-", date).strip("-") or "report"
    return f"{safe_date}.html"


def render_report(payload: dict[str, Any], title: str | None = None) -> str:
    report_title = title or str(payload.get("title") or "Daily Stock News Report")
    report_date = str(payload.get("date") or dt.date.today().isoformat())
    generated_at = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    theme = str(payload.get("theme") or "stock news")
    stocks = payload.get("stocks", [])
    fund = payload.get("fund") if isinstance(payload.get("fund"), dict) else {}
    overview = payload.get("market_overview") if isinstance(payload.get("market_overview"), dict) else {}
    total_news = sum(len(stock.get("news", [])) for stock in stocks if isinstance(stock, dict))

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(report_title)}</title>
  <style>
    :root {{
      --ink: #20242a;
      --muted: #667085;
      --line: #d9dee7;
      --paper: #ffffff;
      --page: #f5f7f9;
      --blue: #2f6fed;
      --teal: #0f8b8d;
      --green: #1f8a4c;
      --red: #c2414b;
      --amber: #a16207;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--page);
      color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.55;
    }}
    a {{ color: var(--blue); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .shell {{
      width: min(1120px, calc(100% - 32px));
      margin: 0 auto;
      padding: 28px 0 40px;
    }}
    header {{
      border-bottom: 1px solid var(--line);
      padding: 8px 0 22px;
      margin-bottom: 22px;
    }}
    h1 {{
      margin: 0 0 10px;
      font-size: clamp(28px, 4vw, 42px);
      line-height: 1.1;
      letter-spacing: 0;
    }}
    h2 {{
      margin: 0 0 12px;
      font-size: 20px;
      letter-spacing: 0;
    }}
    h3 {{
      margin: 0;
      font-size: 18px;
      letter-spacing: 0;
    }}
    .meta, .muted {{ color: var(--muted); }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 10px;
      margin-top: 18px;
    }}
    .stat, .panel, .stock-card, .news-item {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .stat {{ padding: 12px 14px; }}
    .stat strong {{ display: block; font-size: 22px; }}
    .panel {{ padding: 18px; margin-bottom: 16px; }}
    .drivers, .points {{ margin: 8px 0 0; padding-left: 20px; }}
    .fund-facts {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px 18px;
      list-style: none;
      margin: 0;
      padding: 0;
    }}
    .fund-facts li {{
      display: grid;
      gap: 2px;
      min-width: 0;
    }}
    .fund-facts span {{
      color: var(--muted);
      font-size: 13px;
    }}
    .fund-facts strong {{
      font-size: 15px;
      overflow-wrap: anywhere;
    }}
    .stock-grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 16px;
    }}
    .stock-card {{ padding: 18px; }}
    .stock-head {{
      display: flex;
      justify-content: space-between;
      gap: 14px;
      align-items: flex-start;
      margin-bottom: 12px;
    }}
    .ticker {{
      display: inline-flex;
      align-items: center;
      min-width: 64px;
      height: 32px;
      justify-content: center;
      border-radius: 6px;
      background: #e8f0ff;
      color: #174ea6;
      font-weight: 700;
      margin-right: 8px;
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      min-height: 28px;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 650;
      white-space: nowrap;
    }}
    .bullish {{ background: #e8f6ee; color: var(--green); }}
    .bearish {{ background: #fae9eb; color: var(--red); }}
    .neutral {{ background: #eef1f5; color: #475467; }}
    .mixed {{ background: #fff3d7; color: var(--amber); }}
    .action-add {{ background: #e4f7f3; color: var(--teal); }}
    .action-reduce {{ background: #fae9eb; color: var(--red); }}
    .action-hold {{ background: #eef1f5; color: #475467; }}
    .badge-stack {{
      display: flex;
      justify-content: flex-end;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .news-list {{
      display: grid;
      gap: 10px;
      margin-top: 12px;
    }}
    .news-item {{ padding: 14px; }}
    .news-title {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: flex-start;
      margin-bottom: 6px;
    }}
    .source-row {{
      color: var(--muted);
      font-size: 13px;
      margin-top: 8px;
    }}
    footer {{
      color: var(--muted);
      font-size: 13px;
      margin-top: 22px;
    }}
    @media (max-width: 720px) {{
      .shell {{ width: min(100% - 20px, 1120px); padding-top: 18px; }}
      .fund-facts {{ grid-template-columns: 1fr; }}
      .stock-head, .news-title {{ display: block; }}
      .badge-stack {{ justify-content: flex-start; margin-top: 8px; }}
      .badge {{ margin-top: 8px; }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <header>
      <h1>{esc(report_title)}</h1>
      <div class="meta">{esc(report_date)} · Theme: {esc(theme)} · Generated {esc(generated_at)}</div>
      <div class="stats">
        <div class="stat"><span class="muted">覆盖标的</span><strong>{len(stocks)}</strong></div>
        <div class="stat"><span class="muted">新闻数量</span><strong>{total_news}</strong></div>
        <div class="stat"><span class="muted">整体情绪</span><strong>{esc(stance_label(overview.get("sentiment")))}</strong></div>
        <div class="stat"><span class="muted">基金影响</span><strong>{esc(impact_label(overview.get("fund_impact", overview.get("sentiment"))))}</strong></div>
        <div class="stat"><span class="muted">仓位观察</span><strong>{esc(action_label(overview.get("position_action")))}</strong></div>
      </div>
    </header>
    {render_fund_context(fund)}
    {render_overview(overview)}
    <section class="stock-grid">
      {''.join(render_stock(stock) for stock in stocks if isinstance(stock, dict))}
    </section>
    <footer>利好/利空和仓位观察用于跟踪新闻催化与风险，不构成个性化买卖建议。</footer>
  </main>
</body>
</html>
"""


def render_fund_context(fund: dict[str, Any]) -> str:
    if not fund:
        return ""

    rows = [
        ("基金名称", fund.get("name")),
        ("基金代码", fund.get("code")),
        ("管理人", fund.get("manager")),
        ("产品类型", fund.get("product_type")),
        ("业绩比较基准", fund.get("benchmark")),
    ]
    items = "".join(
        f"<li><span>{esc(label)}</span><strong>{esc(value)}</strong></li>"
        for label, value in rows
        if value
    )

    return f"""
    <section class="panel">
      <h2>基金信息</h2>
      <ul class="fund-facts">{items}</ul>
    </section>
    """


def render_overview(overview: dict[str, Any]) -> str:
    if not overview:
        return ""

    summary = str(overview.get("summary") or "No market overview provided.")
    drivers = overview.get("key_drivers", [])
    drivers_html = "".join(f"<li>{esc(str(driver))}</li>" for driver in drivers if str(driver).strip())

    return f"""
    <section class="panel">
      <h2>今日总览</h2>
      <p>{esc(summary)}</p>
      {f'<ul class="drivers">{drivers_html}</ul>' if drivers_html else ''}
    </section>
    """


def render_stock(stock: dict[str, Any]) -> str:
    ticker = str(stock.get("ticker") or "N/A")
    name = str(stock.get("name") or "")
    asset_type = str(stock.get("asset_type") or "")
    region = str(stock.get("country_or_region") or "")
    impact = normalize_stance(stock.get("fund_impact", stock.get("overall_stance")))
    action = normalize_action(stock.get("position_action"))
    points = stock.get("direction_points", [])
    news_items = stock.get("news", [])

    subtitle_parts = [part for part in (name, asset_type, region) if part]
    points_html = "".join(f"<li>{esc(str(point))}</li>" for point in points if str(point).strip())
    news_html = "".join(render_news_item(item) for item in news_items if isinstance(item, dict))

    return f"""
      <article class="stock-card">
        <div class="stock-head">
          <div>
            <h3><span class="ticker">{esc(ticker)}</span>{esc(name or ticker)}</h3>
            <div class="muted">{esc(' · '.join(subtitle_parts))}</div>
          </div>
          <div class="badge-stack">
            <span class="badge {esc(impact)}">影响：{esc(impact_label(impact))}</span>
            <span class="badge {esc(action_css_class(action))}">仓位：{esc(action_label(action))}</span>
          </div>
        </div>
        {f'<ul class="points">{points_html}</ul>' if points_html else ''}
        <div class="news-list">
          {news_html or '<div class="muted">暂无新闻条目。</div>'}
        </div>
      </article>
    """


def render_news_item(item: dict[str, Any]) -> str:
    title = str(item.get("title") or "Untitled")
    url = str(item.get("url") or "#")
    source = str(item.get("source") or "Unknown source")
    published_at = str(item.get("published_at") or "")
    summary = str(item.get("summary") or "")
    stance = normalize_stance(item.get("fund_impact", item.get("stance")))
    importance = item.get("importance")
    points = item.get("direction_points", [])
    points_html = "".join(f"<li>{esc(str(point))}</li>" for point in points if str(point).strip())

    importance_text = f" · Importance {int(importance)}/5" if isinstance(importance, int) else ""

    return f"""
          <article class="news-item">
            <div class="news-title">
              <strong><a href="{esc(url)}" target="_blank" rel="noreferrer">{esc(title)}</a></strong>
              <span class="badge {esc(stance)}">{esc(impact_label(stance))}</span>
            </div>
            <div>{esc(summary)}</div>
            {f'<ul class="points">{points_html}</ul>' if points_html else ''}
            <div class="source-row">{esc(source)}{f' · {esc(published_at)}' if published_at else ''}{esc(importance_text)}</div>
          </article>
    """


def normalize_stance(value: Any) -> str:
    raw = str(value or "neutral").strip()
    lowered = raw.lower()
    mapped = STANCE_ALIASES.get(raw) or STANCE_ALIASES.get(lowered)
    if mapped:
        return mapped
    if lowered in STANCE_LABELS:
        return lowered
    return "neutral"


def stance_label(value: Any) -> str:
    stance = normalize_stance(value)
    return STANCE_LABELS.get(stance, "中性")


def impact_label(value: Any) -> str:
    stance = normalize_stance(value)
    return IMPACT_LABELS.get(stance, "中性")


def normalize_action(value: Any) -> str:
    raw = str(value or "hold").strip()
    lowered = raw.lower()
    return ACTION_ALIASES.get(raw) or ACTION_ALIASES.get(lowered) or "hold"


def action_label(value: Any) -> str:
    action = normalize_action(value)
    return ACTION_LABELS.get(action, "不动")


def action_css_class(value: Any) -> str:
    action = normalize_action(value)
    if action == "add_watch":
        return "action-add"
    if action == "reduce_watch":
        return "action-reduce"
    return "action-hold"


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _looks_like_url(value: str) -> bool:
    return value.startswith("http://") or value.startswith("https://")
