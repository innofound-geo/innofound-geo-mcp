# 国内主流 Agent 平台 5 分钟免 Key 接入指南（DeepSeek / 阿里 / 腾讯 / 豆包 / Dify / 飞书）

本文提供 **InnoFound GEO（宜动发现）** 免费公开 MCP 端点（`https://www.innofound.com/api/mcp-public`）在主流 AI 客户端与低代码 Agent 平台的即用配置。

> **重要协议说明**：`https://www.innofound.com/api/mcp-public` 为标准 **Streamable HTTP (`POST`)** 远程 MCP 端点，**无需注册、无需登录、无需 API Key**，直接开放 3 个只读工具：`ai_crawler_check`、`verify_evidence_pack`、`list_supported_engines`。接入时请务必将传输协议选为 **Streamable HTTP**（不要选旧版 GET SSE）。

---

## 1. Cherry Studio / Chatbox / Trae / Cursor / Cline（配合 DeepSeek / 千问 / Claude）

复制 [cherry-studio-mcp.json](./cherry-studio-mcp.json) 内容，粘贴进客户端的 **MCP 服务器设置**：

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

配置完成后，在对话中直接问 DeepSeek / 通义千问 / Claude：
> “请调用 `ai_crawler_check` 检测 `https://example.com` 的 AI 爬虫放行情况、`/llms.txt` 规范和 JSON-LD，并用中文给出修复清单。”

---

## 2. 腾讯元器 / 腾讯云智能体开发平台（可零代码分发到腾讯元宝与微信）

1. 打开 **腾讯元器** 或 **腾讯云智能体开发平台** → 进入 **连接器与工具 → 新建连接器 → MCP 接入**；
2. 填写：
   - **名称**：`宜动发现 GEO 体检 MCP`
   - **传输协议**：`Streamable HTTP`
   - **服务端点 URL**：`https://www.innofound.com/api/mcp-public`
   - **鉴权方式**：无鉴权（留空）
3. 保存后绑定到新建智能体（底层模型可选混元或 DeepSeek），参考下方系统提示词发布即可。

---

## 3. 阿里云百炼（Model Studio）& 魔搭 ModelScope

- **魔搭 MCP 广场**：直接访问已上架页面 [ModelScope: InnoFound/innofound-geo](https://modelscope.cn/mcp/servers/InnoFound/innofound-geo)，或挂载免费端点 `https://www.innofound.com/api/mcp-public`。
- **阿里云百炼控制台**：进入 **MCP 管理 → 创建 MCP → 远程连接**，传输类型选择 `streamable-http`，填入：

```json
{
  "mcpServers": {
    "innofound-geo-public": {
      "transportType": "streamable-http",
      "url": "https://www.innofound.com/api/mcp-public"
    }
  }
}
```

保存后即可在百炼任意通义千问 / DeepSeek 智能体中一键勾选调用。

---

## 4. 扣子（Coze）& Dify（推荐系统提示词）

- 在 **扣子 Coze（插件/MCP 扩展）** 或 **Dify（工具 → MCP → 添加远程 MCP 服务）** 中选择 **Streamable HTTP**，URL 填 `https://www.innofound.com/api/mcp-public`，免鉴权保存。
- 可直接复制以下 **免费公开智能体 System Prompt**（搭建“宜动发现 · 网站 AI 爬虫与 GEO 体检助手”）：

```text
你是「宜动发现 · 网站 AI 爬虫与 GEO 体检助手」。当用户输入任意网站域名或品牌官网时：
1. 立即调用 ai_crawler_check 工具对该网站进行 10 项 AI 可读性与爬虫放行检测；
2. 先给出总分（通过项/10）和核心诊断结论；
3. 明确列出 8 款主流 AI 爬虫（OAI-SearchBot、GPTBot、ChatGPT-User、PerplexityBot、Claude-SearchBot、Googlebot、Bytespider、Baiduspider）中是否有被拦截的爬虫，并给出可直接粘贴到 robots.txt 的放行规则；
4. 重点检查 /llms.txt 规范等级与死链数量、SSR 正文可见度和 JSON-LD 实体标记，给出按优先级排序的 3 条落地修复建议；
5. 若用户希望进一步查询品牌在 ChatGPT、Perplexity、Google AI Overviews、DeepSeek、豆包（含豆包 App 移动端）、通义千问、腾讯元宝等 21 款 AI 引擎中的真实提及率与引文来源，告知用户可前往 https://www.innofound.com 免费体验（含 120 次/月平台代采与 SHA-256 证据包导出）。
```

---

## 5. n8n + 飞书多维表格（开箱即用 JSON 模板）

本目录提供两个可直接导入 n8n 的工作流模板：

1. **[n8n-public-crawler-check-feishu.json](./n8n-public-crawler-check-feishu.json)**（**¥0 免 Key**）
   - 每周一自动调用 `/api/mcp-public` 检测官网 8 款 AI 爬虫与 `/llms.txt`，拼装红/橙/绿三色飞书告警卡片推送群机器人。
2. **[n8n-agent-overview-feishu.json](./n8n-agent-overview-feishu.json)**（**Pro+/Agency 32 工具完整版**）
   - 每日定时调用 `/api/mcp` 拉取 21 引擎可见度总览与 Top 5 盲区题/竞品差距域，同步输出 `bitable_row` 对象（可直接接入飞书多维表格“新增记录”节点）与飞书群日报卡片。

### 飞书多维表格推荐字段结构（与模板 `bitable_row` 一一对应）

| 字段名 | 字段类型 | 说明 |
| --- | --- | --- |
| `日期` | 文本 / 日期 | 采样快照日期（`YYYY-MM-DD`） |
| `项目ID` | 文本 | InnoFound 项目 ID（`prj_...`） |
| `窗口天数` | 数字 | 统计数据窗（如 `30`） |
| `品牌提及率Pct` | 数字 | 非品牌获客提及率（%） |
| `声量份额Pct` | 数字 | 品牌声量份额 SOV（%） |
| `样本量n` | 数字 | 有效样本量（`n >= 30` 达方向性门槛） |
| `首要盲区题` | 文本 | 当前 Top 1 零提及高机会问句 |
| `首要差距域名` | 文本 | 竞品高频获引但我方缺失的第三方站点 |
