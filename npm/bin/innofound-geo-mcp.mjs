#!/usr/bin/env node
/**
 * innofound-geo-mcp — Zero-dependency GEO CLI & MCP stdio bridge for InnoFound GEO.
 *
 * Modes:
 *   npx -y innofound-geo-mcp               -> MCP stdio-to-Streamable-HTTP bridge (for Claude Desktop / Cursor / Windsurf / Cline)
 *   npx innofound-geo-mcp check <url>      -> Live 8-bot AI crawler, /llms.txt v2 & JSON-LD audit (zero signup, zero API key)
 *   npx innofound-geo-mcp verify <file>    -> 100% offline local canonical JSON SHA-256 evidence pack verification (zero upload)
 *   npx innofound-geo-mcp engines          -> List all 21 Global & China AI search engine IDs
 *   npx innofound-geo-mcp mcp-config       -> Print ready-to-paste MCP client configuration snippets
 */

import crypto from "node:crypto";
import fs from "node:fs";
import readline from "node:readline";

const PUBLIC_MCP_URL = process.env.INNOFOUND_MCP_URL || "https://www.innofound.com/api/mcp-public";
const FULL_MCP_URL = "https://www.innofound.com/api/mcp";
const AGENT_KEY = (process.env.INNOFOUND_AGENT_KEY || "").trim();
const ACTIVE_MCP_URL = process.env.INNOFOUND_MCP_URL || (AGENT_KEY ? FULL_MCP_URL : PUBLIC_MCP_URL);

const VERSION = "1.0.0";

function buildHeaders() {
  const headers = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "User-Agent": `innofound-geo-mcp-npm/${VERSION}`,
  };
  if (AGENT_KEY) {
    headers["X-Agent-Key"] = AGENT_KEY;
  }
  return headers;
}

async function callRemoteMcp(payload, url = ACTIVE_MCP_URL) {
  const resp = await fetch(url, {
    method: "POST",
    headers: buildHeaders(),
    body: JSON.stringify(payload),
  });
  const text = await resp.text();
  if (!resp.ok) {
    throw new Error(`Remote MCP HTTP ${resp.status}: ${text.slice(0, 300)}`);
  }
  if (!text.trim()) {
    return null;
  }
  const trimmed = text.trimStart();
  if (trimmed.startsWith("data:") || trimmed.includes("\ndata:")) {
    const dataLines = trimmed
      .split(/\r?\n/)
      .filter((ln) => ln.startsWith("data:"))
      .map((ln) => ln.slice(5).trim())
      .filter(Boolean);
    const last = dataLines[dataLines.length - 1];
    return last ? JSON.parse(last) : null;
  }
  return JSON.parse(trimmed);
}

function canonicalize(value) {
  if (value === null || typeof value !== "object") {
    return value;
  }
  if (Array.isArray(value)) {
    return value.map(canonicalize);
  }
  const out = {};
  for (const key of Object.keys(value).sort()) {
    out[key] = canonicalize(value[key]);
  }
  return out;
}

function verifyEvidenceFile(filePath, asJson) {
  const raw = fs.readFileSync(filePath, "utf8");
  const doc = JSON.parse(raw);

  // Support both evidence pack (content_hash / sha256) and compliance archive (archive_meta.archive_sha256)
  let claimed = "";
  let mode = "evidence_pack";
  const cloned = JSON.parse(JSON.stringify(doc));

  if (cloned?.archive_meta && typeof cloned.archive_meta === "object" && cloned.archive_meta.archive_sha256) {
    mode = "compliance_archive";
    claimed = String(cloned.archive_meta.archive_sha256).trim().toLowerCase();
    delete cloned.archive_meta.archive_sha256;
  } else {
    claimed = String(
      cloned.content_hash ||
      cloned.sha256 ||
      cloned?.meta?.content_hash ||
      cloned?.integrity?.sha256 ||
      ""
    ).trim().toLowerCase();

    if (cloned.content_hash !== undefined) delete cloned.content_hash;
    if (cloned.sha256 !== undefined) delete cloned.sha256;
    if (cloned.meta && typeof cloned.meta === "object" && cloned.meta.content_hash !== undefined) {
      delete cloned.meta.content_hash;
    }
    if (cloned.integrity && typeof cloned.integrity === "object") {
      delete cloned.integrity;
    }
  }

  // Try exact canonical payload first, then nested payload/data shapes if evidence pack wraps them
  const candidates = [cloned];
  if (cloned.evidence_pack && typeof cloned.evidence_pack === "object") {
    candidates.push(cloned.evidence_pack);
  }
  if (cloned.payload && typeof cloned.payload === "object") {
    candidates.push(cloned.payload);
  }

  let matched = false;
  let actual = "";
  for (const cand of candidates) {
    const canon = JSON.stringify(canonicalize(cand));
    const digest = crypto.createHash("sha256").update(canon, "utf8").digest("hex");
    if (!actual) actual = digest;
    if (claimed && digest === claimed) {
      actual = digest;
      matched = true;
      break;
    }
  }

  const result = {
    file: filePath,
    mode,
    verified: matched,
    claimed_sha256: claimed || null,
    computed_sha256: actual,
    offline: true,
    uploaded_bytes: 0,
  };

  if (asJson) {
    console.log(JSON.stringify(result, null, 2));
  } else {
    console.log(`Offline SHA-256 verification (${mode}, 0 bytes uploaded)`);
    console.log(`  File:     ${filePath}`);
    console.log(`  Status:   ${matched ? "VERIFIED (PASS)" : "MISMATCH (FAIL)"}`);
    console.log(`  Claimed:  ${claimed || "(missing)"}`);
    console.log(`  Computed: ${actual}`);
  }
  process.exit(matched ? 0 : 2);
}

function extractToolData(rpcRes) {
  if (rpcRes?.error) {
    throw new Error(`MCP error ${rpcRes.error.code}: ${rpcRes.error.message}`);
  }
  const content = rpcRes?.result?.content;
  if (Array.isArray(content) && content.length > 0 && typeof content[0]?.text === "string") {
    try {
      return JSON.parse(content[0].text);
    } catch {
      return content[0].text;
    }
  }
  return rpcRes?.result ?? rpcRes;
}

async function runCheck(targetUrl, asJson) {
  if (!targetUrl) {
    console.error("Usage: innofound-geo-mcp check <https://example.com> [--json]");
    process.exit(1);
  }
  const url = /^https?:\/\//i.test(targetUrl) ? targetUrl : `https://${targetUrl}`;
  const res = await callRemoteMcp(
    {
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: { name: "ai_crawler_check", arguments: { url } },
    },
    PUBLIC_MCP_URL
  );
  const data = extractToolData(res);
  if (asJson) {
    console.log(JSON.stringify(data, null, 2));
    return;
  }
  const payload = data?.data || data;
  const summary = payload?.summary || {};
  const bots = Array.isArray(payload?.bots) ? payload.bots : [];
  const blocked = bots.filter((b) => b.allowed === false).map((b) => b.bot || b.name);
  console.log(`InnoFound GEO AI Crawler Check: ${url}`);
  console.log(`  Score:        ${summary.pass ?? "?"} / ${summary.total ?? 10}`);
  console.log(`  Diagnosis:    ${payload?.diagnosis?.code || payload?.diagnosis?.title || "ok"}`);
  console.log(`  Bots Checked: ${bots.length} (blocked: ${blocked.length ? blocked.join(", ") : "none"})`);
  if (payload?.llms_txt_spec_audit) {
    const llms = payload.llms_txt_spec_audit;
    console.log(`  /llms.txt:    tier=${llms.spec_tier || "unknown"}, links=${llms.link_count ?? 0}, dead=${llms.dead_link_count ?? 0}`);
  }
  console.log(`  Full UI tool: https://www.innofound.com/tools/ai-crawler-check`);
}

async function runEngines(asJson) {
  const res = await callRemoteMcp(
    {
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: { name: "list_supported_engines", arguments: {} },
    },
    PUBLIC_MCP_URL
  );
  const data = extractToolData(res);
  if (asJson) {
    console.log(JSON.stringify(data, null, 2));
    return;
  }
  const payload = data?.data || data;
  const engines = payload?.engines || payload?.items || [];
  console.log(`InnoFound GEO Supported AI Engines (${engines.length || 21} Global + China):`);
  for (const e of engines) {
    const id = e.id || e.platform || e.key;
    const label = e.label || e.name || "";
    const region = e.region || e.market || "";
    console.log(`  - ${String(id).padEnd(16)} ${label}${region ? ` [${region}]` : ""}`);
  }
}

function printMcpConfig() {
  const config = {
    mcpServers: {
      "innofound-geo-public": {
        type: "streamableHttp",
        url: PUBLIC_MCP_URL,
      },
      "innofound-geo-stdio": {
        command: "npx",
        args: ["-y", "innofound-geo-mcp"],
      },
    },
  };
  console.log(JSON.stringify(config, null, 2));
}

function printHelp() {
  console.log(`innofound-geo-mcp v${VERSION} — Free Zero-Dependency GEO CLI & MCP Server Bridge

Usage:
  npx -y innofound-geo-mcp                   Start MCP stdio bridge (default when piped / --stdio)
  npx innofound-geo-mcp check <url> [--json] Live 8-bot AI crawler, /llms.txt v2 & JSON-LD audit (no key)
  npx innofound-geo-mcp verify <pack.json>   Offline canonical JSON SHA-256 verification (0 bytes uploaded)
  npx innofound-geo-mcp engines [--json]     List all 21 Global & China AI search engine IDs
  npx innofound-geo-mcp mcp-config           Print MCP client configuration JSON

Environment (optional):
  INNOFOUND_AGENT_KEY   Set to ig_agent_... to bridge the full 32-tool workspace MCP (/api/mcp)
  INNOFOUND_MCP_URL     Override remote Streamable HTTP MCP endpoint

Docs: https://www.innofound.com/docs/mcp | Repo: https://github.com/innofound-geo/innofound-geo-mcp`);
}

function startStdioBridge() {
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", async (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    let req;
    try {
      req = JSON.parse(trimmed);
    } catch {
      return;
    }
    // Notifications have no id; forward quietly without emitting a response unless server replies
    try {
      const res = await callRemoteMcp(req, ACTIVE_MCP_URL);
      if (res !== null && req.id !== undefined) {
        process.stdout.write(JSON.stringify(res) + "\n");
      }
    } catch (err) {
      if (req.id !== undefined) {
        const errResp = {
          jsonrpc: "2.0",
          id: req.id,
          error: { code: -32000, message: err instanceof Error ? err.message : String(err) },
        };
        process.stdout.write(JSON.stringify(errResp) + "\n");
      }
    }
  });
}

async function main() {
  const args = process.argv.slice(2);
  const asJson = args.includes("--json");
  const pos = args.filter((a) => a !== "--json");
  const cmd = pos[0];

  if (!cmd || cmd === "--stdio" || cmd === "serve") {
    if (!cmd && process.stdin.isTTY) {
      printHelp();
      return;
    }
    startStdioBridge();
    return;
  }
  if (cmd === "-h" || cmd === "--help" || cmd === "help") {
    printHelp();
    return;
  }
  if (cmd === "-v" || cmd === "--version") {
    console.log(VERSION);
    return;
  }
  if (cmd === "check") {
    await runCheck(pos[1], asJson);
    return;
  }
  if (cmd === "verify") {
    if (!pos[1]) {
      console.error("Usage: innofound-geo-mcp verify <evidence-pack.json> [--json]");
      process.exit(1);
    }
    verifyEvidenceFile(pos[1], asJson);
    return;
  }
  if (cmd === "engines") {
    await runEngines(asJson);
    return;
  }
  if (cmd === "mcp-config") {
    printMcpConfig();
    return;
  }
  console.error(`Unknown command: ${cmd}\n`);
  printHelp();
  process.exit(1);
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : String(err));
  process.exit(1);
});
