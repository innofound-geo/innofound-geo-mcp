"""InnoFound GEO zero-dependency Python CLI & white-box verification utilities."""

from __future__ import annotations

from .crawler_check import (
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

__version__ = "0.1.0"

__all__ = [
    "HASH_SCOPE_KEYS",
    "__version__",
    "audit_url",
    "compute_canonical_sha256",
    "is_bot_allowed",
    "looks_like_html",
    "normalize_target_url",
    "parse_robots_txt",
    "unwrap_pack",
]
