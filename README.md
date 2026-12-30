# InnoFound GEO MCP — Free Local GEO Tools & 32-Tool Remote MCP Server

[![Website](https://img.shields.io/badge/Website-innofound.com-2563eb)](https://www.innofound.com)
[![MCP Docs](https://img.shields.io/badge/Docs-%2Fdocs%2Fmcp-0ea5e9)](https://www.innofound.com/docs/mcp)
[![MCP Transport](https://img.shields.io/badge/MCP-Streamable%20HTTP-10b981)](https://www.innofound.com/api/mcp)
[![Tools](https://img.shields.io/badge/Tools-32%20Atomic%20GEO%20Tools-6366f1)](https://www.innofound.com/docs/mcp)
[![Free Crawler Check](https://img.shields.io/badge/Free%20Tool-AI%20Crawler%20Check-f59e0b)](https://www.innofound.com/tools/ai-crawler-check)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](LICENSE)
[![InnoFound GEO MCP connector](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo/badges/score.svg)](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo)
[![LobeHub MCP](https://img.shields.io/badge/LobeHub-MCP%20Marketplace-000000)](https://lobehub.com/mcp/innofound-geo-mcp)
[![LobeHub 中文](https://img.shields.io/badge/LobeHub-%E4%B8%AD%E6%96%87%E7%9B%AE%E5%BD%95-000000)](https://lobehub.com/zh/mcp/innofound-geo-mcp)

**InnoFound GEO** ([innofound.com](https://www.innofound.com), Chinese: **宜动发现**) is a global white-box **Generative Engine Optimization (GEO)** and AI search visibility platform tracking **21 live web-sampled AI engines**:

- **Global AI**: ChatGPT, Perplexity, Google Gemini, Google AI Overviews, Google AI Mode, Claude, Copilot, Grok, Mistral, Cohere, Groq
- **China AI**: DeepSeek, Zhipu GLM, Doubao, **Doubao App** (mobile UI including commerce, live, and group-buy cards), Qwen, Tencent Yuanbao, Baidu ERNIE, StepFun, MiniMax, Baichuan

This repository gives you **two things**:
1. **Free, zero-dependency, zero-API-key local Python CLIs** you can run immediately (no signup required):
   - [`scripts/ai_crawler_check.py`](scripts/ai_crawler_check.py) — Audit any website's `robots.txt` (9 Global & China AI crawlers), `/llms.txt`, XML sitemap, SSR text density, and JSON-LD structured data right from your terminal or CI.
   - [`scripts/verify_evidence.py`](scripts/verify_evidence.py) — Independently verify InnoFound GEO JSON evidence packs offline via canonical **SHA-256** (zero upload).
2. **Zero-install connection templates** for the hosted **InnoFound GEO Remote MCP Server** (`https://www.innofound.com/api/mcp`, 32 atomic GEO tools) and Agent REST API (`https://www.innofound.com/api/v1/agent/*`).

> **Entity Disambiguation**: InnoFound GEO (`https://www.innofound.com`, Chinese: 宜动发现) is a B2B SaaS platform for Generative Engine Optimization (GEO) and AI search visibility monitoring. It is unrelated to **Innflows** (`innflows.com`), Innovation Fund Denmark's **Innofounder** grant program, or civil-engineering **Profound SIT** hardware. See our public [Entity Map](https://www.innofound.com/entity-map).

---

## Try Immediately — Zero Account, Zero API Key Required

Requires only Python 3.10+ (standard library only, zero `pip install`):

### 1. Local AI Crawler & GEO Readability Checkup CLI

Audit whether your site blocks `OAI-SearchBot`, `ChatGPT-User`, `GPTBot`, `PerplexityBot`, `ClaudeBot`, `Googlebot`, `Bingbot`, `Bytespider`, or `Baiduspider`, and verify `/llms.txt`, `sitemap.xml`, SSR HTML readability, and JSON-LD:

```bash
# Run on any public website (no signup or API key needed)
python3 scripts/ai_crawler_check.py https://example.com

# Output structured JSON for CI/CD pipelines or coding agents
python3 scripts/ai_crawler_check.py https://example.com/pricing --json

# Run built-in offline self-test
python3 scripts/ai_crawler_check.py --selftest
```

Prefer a browser UI? Run the zero-signup 10-point checkup at [innofound.com/tools/ai-crawler-check](https://www.innofound.com/tools/ai-crawler-check).

### 2. Offline SHA-256 Evidence Pack Verifier (Zero Upload)

Every metric in InnoFound GEO drills down to verbatim AI answers, cited URLs, 5-state anti-inflation labels, 95% Wilson confidence intervals, and an exportable JSON evidence pack sealed with canonical **SHA-256**:

```bash
# Local canonical SHA-256 integrity check only
python3 scripts/verify_evidence.py path/to/evidence-pack.json

# Local SHA-256 check + public ledger verification (sends ONLY pack_id & hash, never raw content)
python3 scripts/verify_evidence.py path/to/evidence-pack.json --ledger

# Run built-in deterministic self-test
python3 scripts/verify_evidence.py --selftest
```

Browser zero-upload verifier (Web Crypto): [innofound.com/verify-evidence](https://www.innofound.com/verify-evidence).

---

## Connect the Hosted Remote MCP Server (32 Atomic GEO Tools)

1. Sign in at [innofound.com](https://www.innofound.com) and create an Agent API Key (`ig_agent_...`) under **Agency Workbench → Agent Automation**.
2. Connect your MCP client directly to **`https://www.innofound.com/api/mcp`** using the `X-Agent-Key` header (or `Authorization: Bearer <key>`).

### Claude Code CLI

```bash
export INNOFOUND_AGENT_KEY="ig_agent_YOUR_KEY"

claude mcp add --transport http innofound-geo https://www.innofound.com/api/mcp \
  --header "X-Agent-Key: ${INNOFOUND_AGENT_KEY}"
```

See [`examples/claude_code.sh`](examples/claude_code.sh).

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

See [`examples/mcp_config.json`](examples/mcp_config.json).

### Python / OpenAI / Anthropic REST Agent API

```bash
export INNOFOUND_AGENT_KEY="ig_agent_YOUR_KEY"
python3 examples/python_agent_quickstart.py
```

The Agent REST API exposes OpenAI- and Anthropic-compatible JSON schemas for all 32 tools at `GET https://www.innofound.com/api/v1/agent/tools` and invokes any tool via `POST https://www.innofound.com/api/v1/agent/invoke/<tool_name>` with an `Idempotency-Key` header.

---

## 32 Atomic GEO Agent Tools

| Tier | Typical Credit Cost | Tools |
| --- | --- | --- |
| **L1 — Read, Diagnostics & Config** | `0–1 pt` | `agent_quota_status` (`0 pt`), `sampling_job_status` (`0 pt`), `agency_portfolio`, `project_overview`, `project_top_gaps`, `engine_breakdown`, `competitor_benchmark`, `question_list`, `question_gaps`, `evidence_search`, `source_opportunities`, `action_plan_list`, `report_executive_summary`, `attribution_report`, `ai_traffic_summary`, `ai_traffic_url_matrix`, `project_create`, `project_update`, `project_delete`, `question_batch_create`, `question_delete`, `competitor_add`, `brand_fact_manage`, `tracking_plan_configure`, `report_live_link_manage` |
| **L2 — AI Analysis & Synthesis** | `3 pts + 2/1k tokens` | `competitor_discover`, `question_persona_suggest`, `content_brief_generate`, `action_plan_generate` |
| **L3 — Multi-Engine Sampling & Site Audits** | `2–5 pts` (`1 pt` BYOK) | `sampling_run_now`, `action_task_retest`, `site_geo_audit` |

Full parameter schemas and error codes are documented at [innofound.com/docs/mcp](https://www.innofound.com/docs/mcp).

---

## Transparent Self-Serve Plans & Public Resources

All self-serve monthly plans (tax-exclusive) include **zero-markup BYOK** on every tier:

| Plan | Monthly Price | Hosted Answers / mo | Concurrent Engine Seats | Highlights |
| --- | --- | --- | --- | --- |
| **Free** | `$0` / `¥0` | `120` | `6` | Self-serve diagnosis + zero-markup BYOK |
| **Pro** | `$59` / `¥399` | `4,500` | `10` | Brand monitoring, fact defense & evidence packs |
| **Ultra** | `$129` / `¥899` | `10,700` | `18+` | Unlimited team seats, closed-loop briefs & retest |
| **Agency** | `$369` / `¥2,699` | `29,800` | `18+` | 10 white-label client workspaces (`+$29`/`+¥199` extra) + full 32-tool Agent MCP |

### Public Links
- **Glama MCP Connector**: https://glama.ai/mcp/connectors/com.innofound/inno-found-geo
- **LobeHub MCP Marketplace**: https://lobehub.com/mcp/innofound-geo-mcp · https://lobehub.com/zh/mcp/innofound-geo-mcp
- **MCP & Agent API Docs**: https://www.innofound.com/docs/mcp
- **Platform Comparison**: https://www.innofound.com/compare
- **Entity Disambiguation Map**: https://www.innofound.com/entity-map
- **Cross-Engine Citation Benchmark**: https://www.innofound.com/research/cross-engine-citation-benchmark
- **Doubao App Mobile GEO Tracking**: https://www.innofound.com/features/doubao-app
- **Free 10-Point AI Crawler Checkup** (no signup): https://www.innofound.com/tools/ai-crawler-check
- **Browser Zero-Upload SHA-256 Verifier**: https://www.innofound.com/verify-evidence
- **Machine-Readable Knowledge Base**: https://www.innofound.com/llms.txt · https://www.innofound.com/llms-full.txt

---

## 中文简介（InnoFound GEO · 宜动发现）

**InnoFound GEO（宜动发现 · [innofound.com](https://www.innofound.com)）** 是面向全球企业的白盒生成式引擎优化（GEO）与 AI 搜索可见性监测平台，单一面板覆盖 **21 款全球主流 AI 与中国 AI 引擎的联网实测采样**（含 ChatGPT、Perplexity、Google Gemini、Google AI Overviews、Google AI Mode、Claude、DeepSeek、豆包网页与 **豆包 App 移动端商品/直播/团购卡**、通义千问、腾讯元宝、智谱 GLM 等）。

- **免注册、免 Key 即可直接运行的本地 CLI**：
  - `python3 scripts/ai_crawler_check.py https://你的域名` — 5 秒检查 9 大全球/中国 AI 爬虫放行情况、`/llms.txt`、`sitemap.xml`、SSR 可读性与 JSON-LD 结构化数据（支持 `--json` 接入 CI）；
  - `python3 scripts/verify_evidence.py pack.json` — 纯本地零上传计算规范化 SHA-256 校验离线证据包。
- **远程 MCP 端点**：`https://www.innofound.com/api/mcp`（Streamable HTTP，原生开放 32 个原子 GEO 工具，免本地部署，支持 Claude Code、Antigravity、Cursor、Windsurf 等客户端）
- **免登录网页版体检**：https://www.innofound.com/tools/ai-crawler-check

## License

[MIT](LICENSE) © 2026 InnoFound GEO
