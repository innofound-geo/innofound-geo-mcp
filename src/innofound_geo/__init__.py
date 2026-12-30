"""InnoFound GEO zero-dependency Python CLI & white-box verification utilities."""

from __future__ import annotations

from .crawler_check import (
    audit_llms_txt_spec,
    audit_url,
    is_bot_allowed,
    looks_like_html,
    normalize_target_url,
    parse_robots_txt,
)
from .verify_evidence import (
    HASH_SCOPE_KEYS,
    compute_canonical_sha256,
    unwrap_pack,
)

__version__ = "0.1.2"

# Active 21 live web-sampled AI search engines tracked by InnoFound GEO
# (11 Global AI + 10 China AI, aligned with https://www.innofound.com/api/mcp)
SUPPORTED_AI_ENGINES: tuple[dict[str, str], ...] = (
    {"id": "chatgpt", "label": "ChatGPT", "region": "global", "surface": "web-search"},
    {"id": "perplexity", "label": "Perplexity", "region": "global", "surface": "web-search"},
    {"id": "gemini", "label": "Google Gemini", "region": "global", "surface": "web-search"},
    {"id": "aio", "label": "Google AI Overviews", "region": "global", "surface": "serp-ai"},
    {"id": "google_ai_mode", "label": "Google AI Mode", "region": "global", "surface": "serp-ai"},
    {"id": "claude", "label": "Claude", "region": "global", "surface": "web-search"},
    {"id": "copilot", "label": "Microsoft Copilot", "region": "global", "surface": "web-search"},
    {"id": "grok", "label": "Grok (xAI)", "region": "global", "surface": "web-search"},
    {"id": "mistral", "label": "Mistral", "region": "global", "surface": "web-search"},
    {"id": "cohere", "label": "Cohere", "region": "global", "surface": "web-search"},
    {"id": "groq", "label": "Groq", "region": "global", "surface": "web-search"},
    {"id": "deepseek", "label": "DeepSeek", "region": "china", "surface": "web-search"},
    {"id": "zhipu", "label": "Zhipu GLM", "region": "china", "surface": "web-search"},
    {"id": "doubao", "label": "Doubao", "region": "china", "surface": "web-search"},
    {"id": "doubao_app", "label": "Doubao App", "region": "china", "surface": "mobile-app-cards"},
    {"id": "qwen", "label": "Qwen", "region": "china", "surface": "web-search"},
    {"id": "yuanbao", "label": "Tencent Yuanbao", "region": "china", "surface": "web-search"},
    {"id": "ernie", "label": "Baidu ERNIE", "region": "china", "surface": "web-search"},
    {"id": "stepfun", "label": "StepFun", "region": "china", "surface": "web-search"},
    {"id": "minimax", "label": "MiniMax", "region": "china", "surface": "web-search"},
    {"id": "baichuan", "label": "Baichuan", "region": "china", "surface": "web-search"},
)

__all__ = [
    "HASH_SCOPE_KEYS",
    "SUPPORTED_AI_ENGINES",
    "__version__",
    "audit_llms_txt_spec",
    "audit_url",
    "compute_canonical_sha256",
    "is_bot_allowed",
    "looks_like_html",
    "normalize_target_url",
    "parse_robots_txt",
    "unwrap_pack",
]
