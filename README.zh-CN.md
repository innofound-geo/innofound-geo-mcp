# InnoFound GEO（宜动发现）— 免费开源 GEO 命令行、OpenClaw 技能与 32 工具远程 MCP

[English README](./README.md) · **简体中文** · [OpenClaw Skill](./skills/innofound-geo/SKILL.md) · [n8n / 飞书 / Cherry Studio / 扣子模板](./templates/dify-coze-yuanqi-setup.md)

[![PyPI](https://img.shields.io/pypi/v/innofound-geo?color=3776ab)](https://pypi.org/project/innofound-geo/)
[![官网](https://img.shields.io/badge/Website-innofound.com-2563eb)](https://www.innofound.com)
[![免费公开 MCP](https://img.shields.io/badge/Public%20MCP-免登录免Key-14b8a6)](https://www.innofound.com/api/mcp-public)
[![Claude 官方目录](https://img.shields.io/badge/Claude%20Directory-双连接器已上线-d97706)](https://claude.ai/directory/connectors/innofound-geo)
[![ModelScope 魔搭](https://img.shields.io/badge/ModelScope-MCP%20广场-624aff)](https://modelscope.cn/mcp/servers/InnoFound/innofound-geo)
[![Glama Grade A](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo/badges/score.svg)](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo)
[![mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/innofound-geo/innofound-geo-mcp)
[![SaaSHub](https://img.shields.io/badge/SaaSHub-Approved-1e40af)](https://www.saashub.com/innofound)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](LICENSE)

**InnoFound GEO（宜动发现 · [innofound.com](https://www.innofound.com)）** 是面向全球化品牌与代理机构的**白盒生成式引擎优化（GEO）与 AI 搜索可见性监测平台**。单一双语面板同步监测 **21 款全球主流 AI 与中国 AI 引擎的联网实测采样**——同时覆盖 **ChatGPT、Perplexity、Google AI Overviews（`aio`）、Google AI Mode（`google_ai_mode`）、Google Gemini、Claude、Copilot、Grok** 与 **DeepSeek、豆包网页及豆包 App 移动端商品/直播/团购卡（`doubao_app`）、通义千问、腾讯元宝、智谱 GLM**。

每条指标均支持下钻至**原始回答全文、精准引文 URL、五态防虚报判别、95% Wilson 置信区间**，并可导出规范化 **SHA-256** 证据包离线独立核验。

---

## 一、四类开箱即用接入方式（均支持零门槛体验）

### 1. 免登录、免 Key 公开远程 MCP（Streamable HTTP · ¥0）
直接接入 **Hermes Agent、Cherry Studio、Trae、Cursor、Claude Code、OpenClaw、扣子 Coze、腾讯元器、阿里云百炼、Dify、n8n**：

- **Hermes Agent 一键接入**：
  ```bash
  # 免费免登录 3 工具公开 MCP
  hermes mcp add innofound-geo-public --url https://www.innofound.com/api/mcp-public
  # 可选：完整 32 工具工作台 MCP（OAuth 2.1 + PKCE）
  hermes mcp add innofound-geo --url https://www.innofound.com/api/mcp --auth oauth
  ```

- 端点地址：`https://www.innofound.com/api/mcp-public`
- 传输协议：**Streamable HTTP (`POST`)**，无需注册、无需 API Key
- 开放 3 个只读工具：
  - `ai_crawler_check`：实时体检任意官网的 8 款 AI 爬虫放行、`/llms.txt` v2 规范与死链（防 SPA 软 200 误判）、SSR 正文可读性与 JSON-LD；
  - `verify_evidence_pack`：公开核验 GEO 证据包 SHA-256 哈希；
  - `list_supported_engines`：查询 21 款全球与中国 AI 引擎目录。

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

### 2. 零依赖本地 Python CLI（MIT 开源，纯标准库，离线不上传）

```bash
pip install innofound-geo

# 1. 本地检测任意官网 AI 爬虫、robots.txt 与 /llms.txt 死链（支持 --json 给 Agent 调用）
innofound-geo check https://example.com --json

# 2. 纯离线校验 GEO 证据包 SHA-256 完整性（零上传原始回答）
innofound-geo verify ./evidence-pack.json

# 3. 查看全部 21 款全球与中国 AI 引擎平台 ID
innofound-geo engines --json
```

### 3. OpenClaw（“龙虾”）技能 + 国内工作流官方模板
- **OpenClaw Skill（ClawHub / 腾讯云 SkillHub / 360 SkillHub 就绪）**：见 [`skills/innofound-geo/SKILL.md`](./skills/innofound-geo/SKILL.md)
- **n8n + 飞书多维表格即用模板**：
  - 免费免 Key 爬虫巡检告警：[`templates/n8n-public-crawler-check-feishu.json`](./templates/n8n-public-crawler-check-feishu.json)
  - Pro+/Agency 21 引擎监测同步飞书：[`templates/n8n-agent-overview-feishu.json`](./templates/n8n-agent-overview-feishu.json)
- **Cherry Studio / DeepSeek / 腾讯元器 / 扣子 / 阿里云百炼 / Dify 接入手册**：[`templates/dify-coze-yuanqi-setup.md`](./templates/dify-coze-yuanqi-setup.md)

### 4. 完整 32 工具远程 MCP（Pro+ / Agency 全自动闭环）
- 端点地址：`https://www.innofound.com/api/mcp`（Streamable HTTP，支持 **OAuth 2.1 + PKCE** 或 `X-Agent-Key: ig_agent_...`）
- 已上架 [Claude 官方目录（32 工具旗舰版）](https://claude.ai/directory/connectors/innofound-geo)、[mcpservers.org](https://mcpservers.org/servers/innofound-geo/innofound-geo-mcp)、[Glama](https://glama.ai/mcp/connectors/com.innofound/inno-found-geo)、[魔搭 ModelScope](https://modelscope.cn/mcp/servers/InnoFound/innofound-geo) 与 [LobeHub](https://lobehub.com/zh/mcp/innofound-geo-mcp)。
- 覆盖 32 个原子工具：项目总览、盲区题挖掘、竞品差距域名、原始引文检索、品牌事实库治理、AI 写稿简报、行动计划生成、多引擎联网采样、14 天闭环复测与 AI 爬虫/引荐流量归因。完整 Schema 见 [innofound.com/docs/mcp](https://www.innofound.com/docs/mcp)。

---

## 二、同步覆盖 21 款全球与中国 AI 搜索引擎

| 市场范围 | 引擎数量 | 覆盖平台 |
| --- | --- | --- |
| **全球主流 AI** | 11 款 | ChatGPT、Perplexity、Google Gemini、Google AI Overviews (`aio`)、Google AI Mode (`google_ai_mode`)、Claude、Microsoft Copilot、Grok、Mistral (BYOK)、Cohere (BYOK)、Groq (BYOK) |
| **中国 AI 生态** | 10 款 | DeepSeek、豆包网页 (`doubao`)、**豆包 App 移动端商品/直播/团购卡 (`doubao_app`)**、通义千问 (`qwen`)、腾讯元宝 (`yuanbao`)、智谱 GLM (`zhipu`)、文心一言 (BYOK)、阶跃星辰 (BYOK)、MiniMax (BYOK)、百川 (BYOK) |

---

## 三、公开自助月付价格（全档位支持零加价 BYOK）

| 档位 | 月付价格（不含税） | 平台代采额度 / 月 | 并发引擎席位 | 核心定位 |
| --- | --- | --- | --- | --- |
| **Free 体验版** | `¥0` / `$0` | `120` 条 | `6` | 免费基线诊断 + 零加价自带 Key + SHA-256 证据包 |
| **Pro 品牌监测版** | `¥399` / `$59` | `4,500` 条 | `10` | 持续监测、竞品差距域全量、品牌事实防幻觉与告警 |
| **Ultra 增长闭环版** | `¥899` / `$129` | `10,700` 条 | `18+` | 不限成员席位、AI 写稿简报、行动计划与 14 天复测闭环 |
| **Agency 代理与集团版** | `¥2,699` / `$369` | `29,800` 条 | `18+` | 10 个白标客户工作区（额外 `+¥199/个`）+ 完整 32 工具 Agent MCP + 白标活链接 |

---

## 四、在线免费工具与演示视频
- **免登录网站 AI 爬虫 10 项体检**：https://www.innofound.com/tools/ai-crawler-check
- **浏览器零上传 SHA-256 证据验真**：https://www.innofound.com/verify-evidence
- **90 秒实操演示**：[B 站中文版](https://www.bilibili.com/video/BV1aB2hz6Ec3/) · [YouTube 英文版](https://youtu.be/dqxbnExb0Pw)
- **平台对比与实体消歧**：[竞品白盒对比](https://www.innofound.com/compare) · [实体消歧图谱](https://www.innofound.com/entity-map) · [豆包 App 移动端追踪](https://www.innofound.com/features/doubao-app)

## License

[MIT](LICENSE) © 2026 InnoFound GEO
