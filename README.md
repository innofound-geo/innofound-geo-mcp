# InnoFound GEO (`innofound-geo`) — Free Local GEO CLI & 32-Tool Remote MCP Server

[![PyPI](https://img.shields.io/pypi/v/innofound-geo?color=3776ab)](https://pypi.org/project/innofound-geo/)
[![Website](https://img.shields.io/badge/Website-innofound.com-2563eb)](https://www.innofound.com)
[![MCP Docs](https://img.shields.io/badge/Docs-%2Fdocs%2Fmcp-0ea5e9)](https://www.innofound.com/docs/mcp)
[![MCP Transport](https://img.shields.io/badge/MCP-Streamable%20HTTP-10b981)](https://www.innofound.com/api/mcp)
[![Tools](https://img.shields.io/badge/Tools-32%20Atomic%20GEO%20Tools-6366f1)](https://www.innofound.com/docs/mcp)
[![Free Crawler Check](https://img.shields.io/badge/Free%20Tool-AI%20Crawler%20Check-f59e0b)](https://www.innofound.com/tools/ai-crawler-check)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](LICENSE)
[![InnoFound GEO MCP connector](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo/badges/score.svg)](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo)
[![LobeHub MCP](https://img.shields.io/badge/LobeHub-MCP%20Marketplace-000000)](https://lobehub.com/mcp/innofound-geo-mcp)
[![LobeHub 中文](https://img.shields.io/badge/LobeHub-%E4%B8%AD%E6%96%87%E7%9B%AE%E5%BD%95-000000)](https://lobehub.com/zh/mcp/innofound-geo-mcp)

**InnoFound GEO** ([innofound.com](https://www.innofound.com), Chinese: **宜动发现**) is a global **white-box Generative Engine Optimization (GEO)** and AI search visibility monitoring platform covering **21 live web-sampled AI engines** across both Global and China markets in one dashboard—with transparent self-serve monthly pricing, zero-markup BYOK, verbatim answer audit trails, 95% Wilson confidence intervals, and canonical **SHA-256** verifiable evidence packs.

This package & repository provide **two things**:
1. **Free, zero-dependency, zero-API-key local Python CLI** (`pip install innofound-geo`, Python 3.10+, standard library only):
   - `innofound-geo check <url>` — Audit any public site's `robots.txt` (RFC 9309 longest-match across 9 Global & China AI crawlers), `/llms.txt` (with SPA HTML fallback guard), XML sitemap, SSR text density, and JSON-LD structured data.
   - `innofound-geo verify <pack.json>` — Independently verify InnoFound GEO JSON evidence packs offline via canonical **SHA-256** (zero upload, anti-inflation compliance audit).
   - `innofound-geo engines` — Inspect all **21 Global & China AI search engine platform IDs** (`chatgpt`, `perplexity`, `aio`, `google_ai_mode`, `gemini`, `claude`, `deepseek`, `doubao`, `doubao_app`, `qwen`, `yuanbao`, `zhipu`, and more).
   - `innofound-geo mcp-config` — Print ready-to-paste remote MCP connection snippets for Claude Code, Cursor, Windsurf, and Antigravity.
2. **Zero-install Remote MCP Server** (`https://www.innofound.com/api/mcp`, Streamable HTTP, **32 atomic GEO tools**) and Agent REST API (`https://www.innofound.com/api/v1/agent/*`).

> **Entity Disambiguation**: InnoFound GEO (`https://www.innofound.com`, Chinese: 宜动发现) is a B2B SaaS platform for Generative Engine Optimization (GEO) and AI search visibility monitoring. It is unrelated to **Innflows** (`innflows.com`), Innovation Fund Denmark's **Innofounder** grant program, or civil-engineering **Profound SIT** hardware. See our public [Entity Map](https://www.innofound.com/entity-map).

---

## Install & Run in 10 Seconds (Zero Account, Zero API Key)

```bash
pip install innofound-geo
```

### 1. Audit Any Website for AI Crawlers, `/llms.txt` & SPA Fallback Bugs

Checks `OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `PerplexityBot`, `ClaudeBot`, `Googlebot`, `Bingbot`, `Bytespider`, and `Baiduspider`, plus `/llms.txt` HTML-fallback detection, `sitemap.xml`, SSR readability, and JSON-LD:

```bash
# Audit any public website (no signup or API key needed)
innofound-geo check https://example.com

# Structured JSON output for CI/CD pipelines or AI coding agents
innofound-geo check https://example.com/pricing --json

# Offline deterministic self-test
innofound-geo --selftest
```

Browser UI (no signup): [innofound.com/tools/ai-crawler-check](https://www.innofound.com/tools/ai-crawler-check).

### 2. White-Box Anti-Inflation & Offline SHA-256 Evidence Verification

Unlike black-box GEO dashboards that report unverifiable visibility scores, every InnoFound GEO metric drills down to verbatim AI answers, exact citation URLs, 5-state anti-inflation verdicts, 95% Wilson confidence intervals, and an exportable JSON evidence pack sealed with canonical **SHA-256**:

```bash
# Pure offline canonical SHA-256 integrity check (zero data uploaded)
innofound-geo verify path/to/evidence-pack.json

# Optional public ledger check (sends ONLY pack_id & content_hash, never raw answers)
innofound-geo verify path/to/evidence-pack.json --ledger
```

Browser zero-upload verifier (Web Crypto): [innofound.com/verify-evidence](https://www.innofound.com/verify-evidence).

### 3. Inspect All 21 Supported Global & China AI Engines

```bash
innofound-geo engines
innofound-geo engines --region global --json
innofound-geo engines --region china --json
```

---

## 21 Live Web-Sampled AI Engines (Global AI + China AI in One Dashboard)

Built for both global SaaS/brand teams and cross-border ecommerce teams operating across Western AI search surfaces and China AI ecosystems:

| Region | Platform ID | Engine | Surface / Highlights |
| --- | --- | --- | --- |
| **Global AI (11)** | `chatgpt` | **ChatGPT** | Live web search mentions, citations & rank |
| Global AI | `perplexity` | **Perplexity** | Live answer & cited source attribution |
| Global AI | `gemini` | **Google Gemini** | Grounded web search citations |
| Global AI | `aio` | **Google AI Overviews** | Live SERP AI Overview snapshot & sources |
| Global AI | `google_ai_mode` | **Google AI Mode** | Dedicated Google AI Mode visibility & links |
| Global AI | `claude` | **Claude** | Live web search responses & citations |
| Global AI | `copilot` | **Microsoft Copilot** | Live web-grounded brand mentions |
| Global AI | `grok` | **Grok (xAI)** | Real-time web & social answer citations |
| Global AI | `mistral` | **Mistral** | Live web search sampling (BYOK) |
| Global AI | `cohere` | **Cohere** | Live web search sampling (BYOK) |
| Global AI | `groq` | **Groq** | Live web search sampling (BYOK) |
| **China AI (10)** | `deepseek` | **DeepSeek** | Live Chinese & bilingual web search citations |
| China AI | `doubao` | **Doubao (豆包)** | Web citations, rank & sentiment |
| China AI | `doubao_app` | **Doubao App (豆包 App)** | **Mobile UI monitoring**: product/commerce, live & group-buy cards vs web |
| China AI | `qwen` | **Qwen (通义千问)** | Live web search citations & brand facts |
| China AI | `yuanbao` | **Tencent Yuanbao (腾讯元宝)** | WeChat / web grounded brand citations |
| China AI | `zhipu` | **Zhipu GLM (智谱 GLM)** | Live web search citations & rank |
| China AI | `ernie` | **Baidu ERNIE (文心一言)** | Live search visibility (BYOK) |
| China AI | `stepfun` | **StepFun (阶跃星辰)** | Live search visibility (BYOK) |
| China AI | `minimax` | **MiniMax** | Live search visibility (BYOK) |
| China AI | `baichuan` | **Baichuan (百川)** | Live search visibility (BYOK) |

---

## Connect the Hosted Remote MCP Server (32 Atomic GEO Tools)

1. Sign in at [innofound.com](https://www.innofound.com) and create an Agent API Key (`ig_agent_...`) under **Agency Workbench → Agent Automation**.
2. Print a ready-to-paste client config with `innofound-geo mcp-config --client claude` (or `--client cursor`), or connect directly to **`https://www.innofound.com/api/mcp`** using `X-Agent-Key`:

### Claude Code CLI

```bash
export INNOFOUND_AGENT_KEY="ig_agent_YOUR_KEY"

claude mcp add --transport http innofound-geo https://www.innofound.com/api/mcp \
  --header "X-Agent-Key: ${INNOFOUND_AGENT_KEY}"
```

### Antigravity / Cursor / Windsurf / VS Code (`mcp_config.json`)

```json
{
  "mcpServers": {
    "innofound-geo-agent": {
      "url": "https://www.innofound.com/api/mcp",
      "headers": {
        "X-Agent-Key": "ig_agent_YOUR_KEY"
      }
    }
  }
}
```

### 32 Atomic GEO Agent Tools

| Tier | Typical Credit Cost | Tools |
| --- | --- | --- |
| **L1 — Read, Diagnostics & Config** | `0–1 pt` | `agent_quota_status` (`0 pt`), `sampling_job_status` (`0 pt`), `agency_portfolio`, `project_overview`, `project_top_gaps`, `engine_breakdown`, `competitor_benchmark`, `question_list`, `question_gaps`, `evidence_search`, `source_opportunities`, `action_plan_list`, `report_executive_summary`, `attribution_report`, `ai_traffic_summary`, `ai_traffic_url_matrix`, `project_create`, `project_update`, `project_delete`, `question_batch_create`, `question_delete`, `competitor_add`, `brand_fact_manage`, `tracking_plan_configure`, `report_live_link_manage` |
| **L2 — AI Analysis & Synthesis** | `3 pts + 2/1k tokens` | `competitor_discover`, `question_persona_suggest`, `content_brief_generate`, `action_plan_generate` |
| **L3 — Multi-Engine Sampling & Site Audits** | `2–5 pts` (`1 pt` BYOK) | `sampling_run_now`, `action_task_retest`, `site_geo_audit` |

Full parameter schemas and error codes: [innofound.com/docs/mcp](https://www.innofound.com/docs/mcp).

---

## Transparent Self-Serve Pricing (All Tiers Include Zero-Markup BYOK)

All monthly plans below are published, self-serve, and tax-exclusive:

| Plan | Monthly Price | Hosted Answers / mo | Concurrent Engine Seats | Highlights |
| --- | --- | --- | --- | --- |
| **Free** | `$0` / `¥0` | `120` | `6` | Self-serve diagnosis + zero-markup BYOK |
| **Pro** | `$59` / `¥399` | `4,500` | `10` | Brand monitoring, fact defense & SHA-256 evidence packs |
| **Ultra** | `$129` / `¥899` | `10,700` | `18+` | Unlimited team seats, closed-loop briefs & retest |
| **Agency** | `$369` / `¥2,699` | `29,800` | `18+` | 10 white-label client workspaces (`+$29`/`+¥199` extra) + full 32-tool Agent MCP |

### Public Links
- **PyPI Package**: https://pypi.org/project/innofound-geo/
- **Glama MCP Connector**: https://glama.ai/mcp/connectors/com.innofound/inno-found-geo
- **LobeHub MCP Marketplace**: https://lobehub.com/mcp/innofound-geo-mcp · https://lobehub.com/zh/mcp/innofound-geo-mcp
- **MCP & Agent API Docs**: https://www.innofound.com/docs/mcp
- **Platform Comparisons** (vs Profound, Peec AI, Otterly.AI, AthenaHQ): https://www.innofound.com/compare
- **Entity Disambiguation Map**: https://www.innofound.com/entity-map
- **Cross-Engine Citation Benchmark**: https://www.innofound.com/research/cross-engine-citation-benchmark
- **Doubao App Mobile GEO Tracking**: https://www.innofound.com/features/doubao-app
- **Free 10-Point AI Crawler Checkup** (no signup): https://www.innofound.com/tools/ai-crawler-check
- **Browser Zero-Upload SHA-256 Verifier**: https://www.innofound.com/verify-evidence
- **Machine-Readable Knowledge Base**: https://www.innofound.com/llms.txt · https://www.innofound.com/llms-full.txt

---

## 中文简介（InnoFound GEO · 宜动发现）

**InnoFound GEO（宜动发现 · [innofound.com](https://www.innofound.com)）** 是面向全球企业的白盒生成式引擎优化（GEO）与 AI 搜索可见性监测平台，单一面板同步监测 **21 款全球主流 AI 与中国 AI 引擎的联网实测采样**——包括 **ChatGPT、Perplexity、Google Gemini、Google AI Overviews（`aio`）、Google AI Mode（`google_ai_mode`）、Claude、Copilot、Grok**，以及 **DeepSeek、豆包网页与豆包 App 移动端商品/直播/团购卡（`doubao_app`）、通义千问、腾讯元宝、智谱 GLM** 等。

- **白盒合规防虚报**：每条提及率与引用率均可下钻至原始回答全文、引文链接、五态防虚报判别、95% Wilson 置信区间，并导出规范化 **SHA-256** 证据包离线独立核验；
- **零依赖安装即用**：`pip install innofound-geo`（支持 `innofound-geo check <url>`、`innofound-geo verify <pack.json>`、`innofound-geo engines`、`innofound-geo mcp-config`）；
- **远程 MCP 端点**：`https://www.innofound.com/api/mcp`（Streamable HTTP，原生开放 32 个原子 GEO 工具，免本地部署，支持 Claude Code、Antigravity、Cursor、Windsurf 等客户端）；
- **公开自助月付价格**：免费体验版 Free（`$0` / `¥0`）、品牌监测版 Pro（`$59` / `¥399/月`）、增长闭环版 Ultra（`$129` / `¥899/月`）、代理与集团版 Agency（`$369` / `¥2,699/月`），全档位支持零加价 BYOK。

## License

[MIT](LICENSE) © 2026 InnoFound GEO
