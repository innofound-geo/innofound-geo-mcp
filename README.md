# InnoFound GEO (`innofound-geo`) — Free Local GEO CLI & 32-Tool Remote MCP Server

**English** · [简体中文](./README.zh-CN.md) · [OpenClaw / SkillHub `SKILL.md`](./skills/innofound-geo/SKILL.md) · [n8n / Feishu / Cherry Studio / Coze / Dify Templates](./templates/dify-coze-yuanqi-setup.md)

[![PyPI](https://img.shields.io/pypi/v/innofound-geo?color=3776ab)](https://pypi.org/project/innofound-geo/)
[![Website](https://img.shields.io/badge/Website-innofound.com-2563eb)](https://www.innofound.com)
[![MCP Docs](https://img.shields.io/badge/Docs-%2Fdocs%2Fmcp-0ea5e9)](https://www.innofound.com/docs/mcp)
[![MCP Transport](https://img.shields.io/badge/MCP-Streamable%20HTTP-10b981)](https://www.innofound.com/api/mcp)
[![Public MCP (No Auth)](https://img.shields.io/badge/Public%20MCP-No%20Login-14b8a6)](https://www.innofound.com/api/mcp-public)
[![Claude Directory: InnoFound GEO](https://img.shields.io/badge/Claude%20Directory-InnoFound%20GEO%20%2832%20Tools%29-d97706)](https://claude.ai/directory/connectors/innofound-geo)
[![Claude Connector](https://img.shields.io/badge/Claude%20Directory-InnoFound%20GEO%20Check-d97706)](https://claude.ai/directory/connectors/innofound-geo-check)
[![Tools](https://img.shields.io/badge/Tools-32%20Atomic%20GEO%20Tools-6366f1)](https://www.innofound.com/docs/mcp)
[![Free Crawler Check](https://img.shields.io/badge/Free%20Tool-AI%20Crawler%20Check-f59e0b)](https://www.innofound.com/tools/ai-crawler-check)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](LICENSE)
[![InnoFound GEO MCP connector](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo/badges/score.svg)](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo)
[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/innofound-geo/innofound-geo-mcp)
[![MCP Field](https://img.shields.io/badge/MCP%20Field-Verified-2563eb)](https://mcpfield.com/servers/com-innofound-geo)
[![ModelScope MCP](https://img.shields.io/badge/ModelScope-MCP%20Marketplace-624aff)](https://modelscope.cn/mcp/servers/InnoFound/innofound-geo)
[![LobeHub MCP](https://img.shields.io/badge/LobeHub-MCP%20Marketplace-000000)](https://lobehub.com/mcp/innofound-geo-mcp)
[![LobeHub 中文](https://img.shields.io/badge/LobeHub-%E4%B8%AD%E6%96%87%E7%9B%AE%E5%BD%95-000000)](https://lobehub.com/zh/mcp/innofound-geo-mcp)
[![G2](https://img.shields.io/badge/G2-AI%20Search%20Visibility-ff492c)](https://www.g2.com/products/innofound-geo/reviews)
[![SaaSHub](https://img.shields.io/badge/SaaSHub-Approved-1e40af)](https://www.saashub.com/innofound)
[![Crunchbase](https://img.shields.io/badge/Crunchbase-InnoFound%20GEO-0288d1)](https://www.crunchbase.com/organization/innofound-geo)

**InnoFound GEO** ([innofound.com](https://www.innofound.com), Chinese: **宜动发现**) is a global **white-box Generative Engine Optimization (GEO)** and AI search visibility monitoring platform covering **21 live web-sampled AI engines** across both Global and China markets in one dashboard—with transparent self-serve monthly pricing, zero-markup BYOK, verbatim answer audit trails, 95% Wilson confidence intervals, and canonical **SHA-256** verifiable evidence packs.

This package & repository provide **three ways to integrate**:
1. **Free, zero-auth Public Remote MCP Server (`https://www.innofound.com/api/mcp-public`)** — Streamable HTTP, **no signup or API key required**, also published in the [Official MCP Registry (`com.innofound/geo`)](https://registry.modelcontextprotocol.io/v0.1/servers?search=innofound) and the [Claude Connectors Directory (`InnoFound GEO Check`)](https://claude.ai/directory/connectors/innofound-geo-check). Exposes 3 read-only tools: `ai_crawler_check`, `verify_evidence_pack`, and `list_supported_engines`.
2. **Free, zero-dependency, zero-API-key local Python CLI** (`pip install innofound-geo`, Python 3.10+, standard library only):
   - `innofound-geo check <url>` — Local audit of `robots.txt` (RFC 9309 longest-match), `/llms.txt` v2 spec & dead-link probing (with SPA HTML fallback guard), XML sitemap, SSR text density, and JSON-LD structured data.
   - `innofound-geo verify <pack.json>` — Independently verify InnoFound GEO JSON evidence packs (SHA-256-hashed, tamper-evident snapshots of sampled AI answers) offline via canonical **SHA-256** (zero upload).
   - `innofound-geo engines` — Inspect all **21 Global & China AI search engine platform IDs** (`chatgpt`, `perplexity`, `aio`, `google_ai_mode`, `gemini`, `claude`, `deepseek`, `doubao`, `doubao_app`, `qwen`, `yuanbao`, `zhipu`, and more).
   - `innofound-geo mcp-config` — Print ready-to-paste remote MCP connection snippets for Claude Code, Cursor, Windsurf, and Antigravity.
3. **Full Authenticated Remote MCP Server (`https://www.innofound.com/api/mcp`)** — Streamable HTTP with OAuth 2.1 + PKCE or Agent Key (`ig_agent_...`), **32 atomic GEO tools**, published live in the [Claude Connectors Directory (`InnoFound GEO`)](https://claude.ai/directory/connectors/innofound-geo), plus Agent REST API (`https://www.innofound.com/api/v1/agent/*`).

> **Entity Disambiguation**: InnoFound GEO (`https://www.innofound.com`, Chinese: 宜动发现) is a B2B SaaS platform for Generative Engine Optimization (GEO) and AI search visibility monitoring. It is unrelated to **Innflows** (`innflows.com`), Innovation Fund Denmark's **Innofounder** grant program, or civil-engineering **Profound SIT** hardware. See our public [Entity Map](https://www.innofound.com/entity-map).

---

## Install & Run in 10 Seconds (Zero Account, Zero API Key)

```bash
# Python CLI (zero dependencies, Python 3.10+)
pip install innofound-geo

# Or Node.js CLI & stdio MCP bridge (zero dependencies, Node 18+)
npx innofound-geo-mcp check https://example.com
```

### 1. Audit Any Website for AI Crawlers, `/llms.txt` & SPA Fallback Bugs

Bot coverage is intentionally kept transparent across both the hosted public endpoint and the local CLI:

- **Hosted Web Tool (`/tools/ai-crawler-check`) & Public MCP (`https://www.innofound.com/api/mcp-public` → `ai_crawler_check`) — 8 canonical bots**:
  `OAI-SearchBot`, `GPTBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Googlebot`, `Bytespider`, `Baiduspider`.
- **Local Python CLI (`innofound-geo check <url>`) — 9 bots**:
  Checks `OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `PerplexityBot`, `ClaudeBot`, `Googlebot`, `Bingbot`, `Bytespider`, and `Baiduspider` (adds `Bingbot` and checks `ClaudeBot` instead of `Claude-SearchBot`).

Both check `robots.txt` longest-match rules, `/llms.txt` v2 structure & dead-link probing (with HTML soft-200 fallback detection), `sitemap.xml`, SSR readability, and JSON-LD:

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

## Hermes Agent (Portable Agent Plugin v1)

This repository ships a **Portable Agent Plugins v1** bundle (`plugin.json` + `mcp.json` + `skills/innofound-geo/SKILL.md`) with zero local plugin code for [Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent):

```bash
# Install the portable plugin (zero-auth public MCP + workflow skill)
hermes plugins install https://github.com/innofound-geo/innofound-geo-mcp

# Or connect the free public MCP server directly (no signup, no API key)
hermes mcp add innofound-geo-public --url https://www.innofound.com/api/mcp-public

# Optional: connect the full 32-tool workspace MCP via OAuth 2.1 + PKCE
hermes mcp add innofound-geo --url https://www.innofound.com/api/mcp --auth oauth
```

### Security & Privacy Disclosure

- **Hosted-only portable package**: `plugin.json` + `mcp.json` + `skills/innofound-geo/SKILL.md` only; no Python plugin hooks, no background daemons, no self-updating code, and no telemetry.
- **Zero-auth read-only default**: The bundled `innofound-geo-public` server (`https://www.innofound.com/api/mcp-public`) exposes only 3 strictly read-only, zero-cost tools (`ai_crawler_check`, `verify_evidence_pack`, `list_supported_engines`). No local files are read or uploaded; only the explicit tool arguments (`url` / optional `brand`, `pack_id` + `content_hash`, or `region`) are sent over HTTPS to `www.innofound.com`.
- **Context handling**: Tool results enter the active Hermes session context and therefore reach the user's configured model provider.
- **Optional authenticated 32-tool endpoint**: The full workspace endpoint (`https://www.innofound.com/api/mcp`) is **not** enabled automatically by `mcp.json`. Users opt in explicitly via `hermes mcp add innofound-geo --url https://www.innofound.com/api/mcp --auth oauth` (OAuth 2.1 + PKCE; Hermes stores and refreshes OAuth tokens—no credentials are stored in this plugin). That authenticated endpoint includes write-capable and plan-metered tools (`sampling_run_now`, `action_task_retest`, `project_create/update/delete`, `question_batch_create/delete`, `brand_fact_manage`, `tracking_plan_configure`, `report_live_link_manage`).

---

## Free Zero-Auth Public Remote MCP Server (`https://www.innofound.com/api/mcp-public`)

Connect directly with **no InnoFound account and no API key** (also live in the [Claude Connectors Directory](https://claude.ai/directory/connectors/innofound-geo-check)):

```bash
claude mcp add --transport http innofound-geo-public https://www.innofound.com/api/mcp-public
```

```json
{
  "mcpServers": {
    "innofound-geo-public": {
      "url": "https://www.innofound.com/api/mcp-public"
    }
  }
}
```

### 3 Public Read-Only Tools

| Tool | Inputs | Returns | Notes |
| --- | --- | --- | --- |
| `ai_crawler_check` | `url` (bare domain or full HTTP/HTTPS URL, required), `brand` (optional string to check in JSON-LD) | `url`, `checked_at`, `diagnosis`, `summary` (`pass`/`fail`/`unknown`/`pending`), `items` (10 checks with status & fix guidance), `bots` (8 canonical AI bots), `llms_txt_spec_audit` | Live read-only check; shares the same 8-bot list as `/tools/ai-crawler-check`. |
| `verify_evidence_pack` | `pack_id` (public pack ID), `content_hash` (64-char hex SHA-256) | `verified` boolean + aggregate ledger counts (no private tenant data) | An evidence pack is a SHA-256-hashed, tamper-evident snapshot of sampled AI answers exported from InnoFound GEO. |
| `list_supported_engines` | `region` (`all` \| `global` \| `china`, optional) | `total`, `global_count`, `china_count`, `engines[]` (`id`, `name`, `region`, `mobile_commerce_cards`, `plan_only`) | **Catalog-only lookup** of the 21 engines tracked by the full platform; this free public connector does not run live queries against them. |

### Sample Output (`ai_crawler_check`, truncated)

```json
{
  "url": "https://www.innofound.com",
  "https_fallback": false,
  "checked_at": "2027-01-01T04:06:00Z",
  "diagnosis": {
    "code": "healthy",
    "severity": "ok",
    "https_ok": true,
    "waf_status": 200,
    "waf_blocked": false,
    "robots_status": 200,
    "blocked_search_bots": []
  },
  "summary": { "pass": 10, "fail": 0, "unknown": 0, "pending": 0 },
  "bots": [
    { "token": "OAI-SearchBot", "vendor": "OpenAI", "purpose": "search", "allowed": true, "assumed": false },
    { "token": "GPTBot", "vendor": "OpenAI", "purpose": "model_collection", "allowed": true, "assumed": false },
    { "token": "ChatGPT-User", "vendor": "OpenAI", "purpose": "user_fetch", "allowed": true, "assumed": false },
    { "token": "PerplexityBot", "vendor": "Perplexity", "purpose": "search", "allowed": true, "assumed": false },
    { "token": "Claude-SearchBot", "vendor": "Anthropic", "purpose": "search", "allowed": true, "assumed": false },
    { "token": "Googlebot", "vendor": "Google", "purpose": "search", "allowed": true, "assumed": false },
    { "token": "Bytespider", "vendor": "ByteDance", "purpose": "model_collection", "allowed": true, "assumed": false },
    { "token": "Baiduspider", "vendor": "Baidu", "purpose": "search", "allowed": true, "assumed": false }
  ],
  "items": [
    { "key": "https_tls", "status": "pass", "label_en": "HTTPS secure connection (port 443)", "detail_en": "HTTPS (port 443) works and the certificate is valid." },
    { "key": "robots", "status": "pass", "label_en": "robots.txt AI search bot access", "detail_en": "robots.txt lets the major search crawlers read your homepage and content pages." }
  ],
  "llms_txt_spec_audit": {
    "status": "ok",
    "spec_tier": "v2_compliant",
    "score": 100,
    "link_count": 20,
    "probed_link_count": 15,
    "dead_link_count": 0
  }
}
```

---

## Connect the Full Authenticated Remote MCP Server (32 Atomic GEO Tools)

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
- **Official MCP Registry**: https://registry.modelcontextprotocol.io/v0.1/servers?search=innofound (`com.innofound/geo`)
- **Claude Connectors Directory (32-Tool OAuth 2.1 Flagship)**: https://claude.ai/directory/connectors/innofound-geo
- **Claude Connectors Directory (Free 3-Tool Public Connector)**: https://claude.ai/directory/connectors/innofound-geo-check
- **Free Zero-Auth Public MCP Endpoint**: https://www.innofound.com/api/mcp-public
- **PyPI Package**: https://pypi.org/project/innofound-geo/
- **Glama MCP Connector**: https://glama.ai/mcp/connectors/com.innofound/inno-found-geo
- **mcpservers.org Listing**: https://mcpservers.org/servers/innofound-geo/innofound-geo-mcp
- **MCP Field (Verified)**: https://mcpfield.com/servers/com-innofound-geo
- **ModelScope MCP Marketplace**: https://modelscope.cn/mcp/servers/InnoFound/innofound-geo
- **Grok Build Directory**: https://grok-build.directory/plugins/innofound-geo
- **LobeHub MCP Marketplace**: https://lobehub.com/mcp/innofound-geo-mcp · https://lobehub.com/zh/mcp/innofound-geo-mcp
- **G2 Profile**: https://www.g2.com/products/innofound-geo/reviews
- **SaaSHub Listing (Approved)**: https://www.saashub.com/innofound
- **Crunchbase Profile**: https://www.crunchbase.com/organization/innofound-geo
- **90-Second Product Demos**: YouTube (EN): https://youtu.be/dqxbnExb0Pw · Bilibili (ZH): https://www.bilibili.com/video/BV1aB2hz6Ec3/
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
- **双远程 MCP 端点**：免费免登录公开版 `https://www.innofound.com/api/mcp-public`（3 个只读诊断/验真/目录工具，已上架 Claude 官方目录 `InnoFound GEO Check`）+ 完整旗舰版 `https://www.innofound.com/api/mcp`（Streamable HTTP + OAuth 2.1 / Key，原生开放 32 个原子 GEO 工具，已上架 Claude 官方目录 `InnoFound GEO`、mcpservers.org、Glama、MCP Field、魔搭 ModelScope 与 LobeHub，免本地部署，支持 Claude Code、Antigravity、Cursor、Windsurf 等客户端）；
- **公开自助月付价格**：免费体验版 Free（`$0` / `¥0`）、品牌监测版 Pro（`$59` / `¥399/月`）、增长闭环版 Ultra（`$129` / `¥899/月`）、代理与集团版 Agency（`$369` / `¥2,699/月`），全档位支持零加价 BYOK。

## License

[MIT](LICENSE) © 2026 InnoFound GEO
