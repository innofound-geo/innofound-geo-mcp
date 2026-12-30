#!/usr/bin/env python3
"""Offline SHA-256 verifier for InnoFound GEO exported JSON evidence packs.

Computes canonical JSON (sorted keys, compact separators, UTF-8 non-ASCII preserved)
and SHA-256 completely locally with zero file upload. Optionally checks the resulting
(pack_id, content_hash) pair against the public InnoFound GEO verification ledger.

Usage:
    python3 scripts/verify_evidence.py path/to/evidence-pack.json
    python3 scripts/verify_evidence.py path/to/evidence-pack.json --ledger
    python3 scripts/verify_evidence.py --selftest
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Sequence

HASH_SCOPE_KEYS = (
    "project_id",
    "brand",
    "competitors",
    "tier",
    "item_count",
    "window_total",
    "unit",
)
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
PUBLIC_VERIFY_ENDPOINT = "https://www.innofound.com/api/public/evidence/verify"


def unwrap_pack(parsed: Any) -> dict[str, Any]:
    if not isinstance(parsed, dict):
        raise ValueError("Evidence pack root must be a JSON object.")
    inner = parsed.get("pack")
    if isinstance(inner, dict):
        return inner
    return parsed


def compute_canonical_sha256(pack: dict[str, Any]) -> str:
    items = pack.get("items")
    if not isinstance(items, list) or any(not isinstance(it, dict) for it in items):
        raise ValueError("Evidence pack 'items' must be a list of JSON objects.")

    scope: dict[str, Any] = {}
    missing = [key for key in HASH_SCOPE_KEYS if key not in pack]
    if missing:
        raise ValueError(f"Evidence pack missing required scope fields: {', '.join(missing)}")
    for key in HASH_SCOPE_KEYS:
        scope[key] = pack[key]

    canonical = json.dumps(
        {"meta": scope, "items": items},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def check_public_ledger(pack_id: str, content_hash: str, endpoint: str) -> dict[str, Any]:
    payload = json.dumps({"pack_id": pack_id, "content_hash": content_hash}).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_selftest() -> int:
    sample: dict[str, Any] = {
        "pack_id": "ep_selftest_001",
        "project_id": "prj_demo",
        "brand": "InnoFound GEO",
        "competitors": ["Profound", "Peec AI"],
        "tier": "agency",
        "item_count": 1,
        "window_total": 30,
        "unit": "answers",
        "items": [
            {
                "id": "ans_001",
                "engine": "chatgpt",
                "question": "Which GEO platforms expose a native MCP server?",
                "mention_state": "recommended",
            }
        ],
    }
    digest = compute_canonical_sha256(sample)
    sample["content_hash"] = digest
    assert HEX64_RE.match(digest), "Digest must be 64 lowercase hex chars"
    assert compute_canonical_sha256(unwrap_pack({"pack": sample})) == digest

    tampered = json.loads(json.dumps(sample))
    tampered["items"][0]["mention_state"] = "unmentioned"
    assert compute_canonical_sha256(tampered) != digest, "Tampering must change SHA-256"

    print(f"SELFTEST_OK sha256={digest}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify InnoFound GEO JSON evidence pack SHA-256 locally (zero upload)."
    )
    parser.add_argument("pack_file", nargs="?", help="Path to exported InnoFound GEO JSON evidence pack")
    parser.add_argument(
        "--ledger",
        action="store_true",
        help="Also verify (pack_id, content_hash) against innofound.com public ledger (never uploads raw pack)",
    )
    parser.add_argument(
        "--endpoint",
        default=PUBLIC_VERIFY_ENDPOINT,
        help=f"Override public ledger endpoint (default: {PUBLIC_VERIFY_ENDPOINT})",
    )
    parser.add_argument("--selftest", action="store_true", help="Run built-in deterministic self-test")
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.selftest:
        return run_selftest()

    if not args.pack_file:
        parser.error("Provide a pack_file path or pass --selftest.")

    raw_text = Path(args.pack_file).read_text(encoding="utf-8")
    pack = unwrap_pack(json.loads(raw_text))
    computed = compute_canonical_sha256(pack)
    declared = str(pack.get("content_hash", "")).strip().lower()
    pack_id = str(pack.get("pack_id", "")).strip()

    local_ok = bool(HEX64_RE.match(declared) and declared == computed)
    result: dict[str, Any] = {
        "pack_id": pack_id or None,
        "item_count": len(pack["items"]),
        "declared_hash": declared or None,
        "computed_hash": computed,
        "local_sha256_match": local_ok,
    }

    if args.ledger:
        if not pack_id:
            print("Error: --ledger requires 'pack_id' in the evidence pack.", file=sys.stderr)
            return 2
        try:
            result["ledger"] = check_public_ledger(pack_id, computed, args.endpoint)
        except urllib.error.HTTPError as exc:
            result["ledger_error"] = f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}"
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not local_ok:
        return 1
    if args.ledger and not result.get("ledger", {}).get("verified"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
