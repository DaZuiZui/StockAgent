# StockAgent

> **本仓库已停止维护。** 代码按最后一次提交保留，仅供阅读参考，不再接受 issue、pull request，也不再更新自动化或报告。

一个学习版的 Codex 驱动 QDII 基金新闻 Agent，目前关注：

```text
摩根全球新兴市场混合(QDII) / 378006
```

核心思路：

- Codex Automation 负责每天搜索、阅读和总结基金相关公告、海外市场新闻和持仓方向新闻。
- 本地代码负责校验 JSON、生成 HTML、保存报告。
- Skill 负责约束 Codex 怎么筛新闻、怎么判断基金影响和方向点、怎么输出结构化数据。
- 报告会输出 `利好/利空/中性/多空交织` 和 `加仓观察/减仓观察/不动`，这些是新闻驱动的非个性化仓位观察。

## 目录

```text
StockAgent/
  agents/
    daily-stock-news-agent.md      # Codex Automation 的任务提示
  config/
    stock_news.yaml                # 股票方向配置
  skills/
    stock-news-report/SKILL.md     # 股票新闻分析 skill
  src/
    stock_agent/                   # HTML 报告生成代码
  data/
    example_news.json              # 示例输入
  reports/
    .gitkeep                       # 生成的 HTML 会放这里
```

## 先手动跑通

```bash
cd /Users/smy/Documents/yangyida/StockAgent
PYTHONPATH=src python3 -m stock_agent data/example_news.json --out reports/example.html
```

生成后打开：

```text
/Users/smy/Documents/yangyida/StockAgent/reports/example.html
```

## 每日自动化时的流程

```text
Codex Automation
  -> 读取 config/stock_news.yaml
  -> 使用 skills/stock-news-report/SKILL.md 的规则收集新闻
  -> 写入 data/news_YYYY-MM-DD.json
  -> 运行本地 Python 代码生成 reports/YYYY-MM-DD.html
```

这个版本不需要 OpenAI API token，因为搜索和总结由 Codex 执行，本地代码只做确定性的报告生成。
