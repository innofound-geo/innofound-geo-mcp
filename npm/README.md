# `innofound-geo-mcp` — Free GEO CLI & MCP Server for AI Search Visibility

[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](https://github.com/innofound-geo/innofound-geo-mcp/blob/main/LICENSE)
[![Website](https://img.shields.io/badge/Website-innofound.com-2563eb)](https://www.innofound.com)
[![Public MCP](https://img.shields.io/badge/Public%20MCP-Zero%20Auth-14b8a6)](https://www.innofound.com/api/mcp-public)
[![PyPI CLI](https://img.shields.io/pypi/v/innofound-geo?color=3776ab)](https://pypi.org/project/innofound-geo/)

Zero-dependency Node.js CLI and **Model Context Protocol (MCP)** stdio bridge for **[InnoFound GEO](https://www.innofound.com)** — the white-box Generative Engine Optimization (GEO) platform tracking **21 Global & China AI search engines** (ChatGPT, Perplexity, Google AI Overviews, Google AI Mode, Gemini, Claude, Copilot, Grok, DeepSeek, Doubao web & Doubao App mobile, Qwen, Tencent Yuanbao, Zhipu GLM) with transparent monthly pricing (`$0`–`$369`), **zero-markup BYOK**, 95% Wilson confidence intervals, and **SHA-256** tamper-evident evidence packs.

## Quick Start (No Account, No API Key)

### 1. Run as a CLI via `npx`

```bash
# Audit any website for 8 AI search crawlers, /llms.txt v2 (with SPA soft-200 guard) & JSON-LD
npx innofound-geo-mcp check https://www.innofound.com

# Structured JSON output for CI/CD pipelines
npx innofound-geo-mcp check https://example.com --json

# Verify a GEO JSON evidence pack offline via canonical SHA-256 (0 bytes uploaded)
npx innofound-geo-mcp verify ./evidence-pack.json

# List all 21 Global & China AI search engine IDs
npx innofound-geo-mcp engines
```

### 2. Connect as an MCP Server (Claude Desktop, Cursor, Windsurf, Cline, Hermes)

**Option A — Native Remote Streamable HTTP (recommended, zero local install):**

```json
{
  "mcpServers": {
    "innofound-geo-public": {
      "type": "streamableHttp",
      "url": "https://www.innofound.com/api/mcp-public"
    }
  }
}
```

**Option B — Local `npx` stdio Bridge (for MCP clients that only support stdio):**

```json
{
  "mcpServers": {
    "innofound-geo": {
      "command": "npx",
      "args": ["-y", "innofound-geo-mcp"]
    }
  }
}
```

By default, `innofound-geo-mcp` connects to the free, zero-auth public endpoint (`https://www.innofound.com/api/mcp-public`) exposing 3 read-only tools:
- `ai_crawler_check` — Live check for `OAI-SearchBot`, `GPTBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Googlebot`, `Bytespider`, `Baiduspider`, `/llms.txt` v2 dead links & SPA HTML soft-200 detection, SSR readability, and JSON-LD.
- `verify_evidence_pack` — Public canonical SHA-256 verification for GEO evidence packs.
- `list_supported_engines` — Full 21-engine Global & China catalog.

To unlock all **32 atomic GEO workspace tools** (blind-spot mining, competitor source gaps, verbatim evidence search, brand fact checks, action plans, multi-engine sampling, and 14-day retest verification), set `INNOFOUND_AGENT_KEY=ig_agent_...` in your MCP client env or connect directly via OAuth 2.1 at `https://www.innofound.com/api/mcp`.

## Public Links

- **Official Website**: https://www.innofound.com
- **MCP & Agent API Docs**: https://www.innofound.com/docs/mcp
- **Claude Connectors Directory**: [InnoFound GEO (32 Tools)](https://claude.ai/directory/connectors/innofound-geo) · [InnoFound GEO Check (Free)](https://claude.ai/directory/connectors/innofound-geo-check)
- **GitHub Repository (MIT)**: https://github.com/innofound-geo/innofound-geo-mcp
- **Python CLI (PyPI)**: https://pypi.org/project/innofound-geo/
- **Directories**: [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=innofound) · [mcpservers.org](https://mcpservers.org/servers/innofound-geo/innofound-geo-mcp) · [Glama (Grade A)](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo) · [G2](https://www.g2.com/products/innofound-geo/reviews) · [SaaSHub](https://www.saashub.com/innofound) · [Crunchbase](https://www.crunchbase.com/organization/innofound-geo)
- **Free Online Tools**: [AI Crawler Checkup](https://www.innofound.com/tools/ai-crawler-check) · [Offline SHA-256 Evidence Verifier](https://www.innofound.com/verify-evidence)

## License

MIT © 2026–2027 InnoFound GEO
