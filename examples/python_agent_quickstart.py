#!/usr/bin/env python3
"""Minimal zero-dependency quickstart for the InnoFound GEO Agent REST API.

Usage:
    export INNOFOUND_AGENT_KEY="ig_agent_..."
    export INNOFOUND_PROJECT_ID="prj_..."   # optional
    python3 examples/python_agent_quickstart.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
import uuid

BASE_URL = os.environ.get("INNOFOUND_API_BASE", "https://www.innofound.com/api/v1/agent").rstrip("/")


def api_request(method: str, path: str, api_key: str, payload: dict | None = None) -> dict:
    url = f"{BASE_URL}{path}"
    headers = {
        "X-Agent-Key": api_key,
        "Accept": "application/json",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        headers["Idempotency-Key"] = f"quickstart-{uuid.uuid4().hex[:12]}"
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    api_key = os.environ.get("INNOFOUND_AGENT_KEY", "").strip()
    if not api_key:
        print("Error: set INNOFOUND_AGENT_KEY=ig_agent_... first.", file=sys.stderr)
        return 2

    try:
        tools_res = api_request("GET", "/tools", api_key)
        tools = tools_res.get("tools", [])
        print(f"Discovered {len(tools)} InnoFound GEO agent tools.")

        quota_res = api_request("POST", "/invoke/agent_quota_status", api_key, {"args": {}})
        print("Quota status:", json.dumps(quota_res, ensure_ascii=False, indent=2))

        project_id = os.environ.get("INNOFOUND_PROJECT_ID", "").strip()
        if project_id:
            overview = api_request(
                "POST",
                "/invoke/project_overview",
                api_key,
                {"project_id": project_id, "args": {"days": 30}},
            )
            print("Project overview:", json.dumps(overview, ensure_ascii=False, indent=2))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code}: {body}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
