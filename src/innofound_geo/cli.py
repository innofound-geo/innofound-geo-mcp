"""Unified CLI entrypoint for `innofound-geo`.

Subcommands:
  innofound-geo check <url> [--json] [--timeout 10]
  innofound-geo verify <pack.json> [--ledger]
  innofound-geo mcp-config [--client claude|cursor|json]
  innofound-geo --selftest
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from . import __version__
from . import crawler_check, verify_evidence

REMOTE_MCP_URL = "https://www.innofound.com/api/mcp"


def print_mcp_config(client: str) -> int:
    if client == "claude":
        print(
            'claude mcp add --transport http innofound-geo '
            f'{REMOTE_MCP_URL} --header "X-Agent-Key: YOUR_AGENT_KEY"'
        )
        return 0

    payload = {
        "mcpServers": {
            "innofound-geo": {
                "serverUrl": REMOTE_MCP_URL,
                "headers": {"X-Agent-Key": "YOUR_AGENT_KEY"},
            }
        }
    }
    print(json.dumps(payload, indent=2))
    return 0


def run_selftest() -> int:
    rc1 = crawler_check.run_selftest()
    rc2 = verify_evidence.run_selftest()
    assert rc1 == 0 and rc2 == 0
    print(f"INNOFOUND_GEO_CLI_SELFTEST=PASS version={__version__}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="innofound-geo",
        description=(
            "Zero-dependency AI crawler & GEO readability audit CLI, offline SHA-256 "
            "evidence verifier, and remote MCP quickstart helper by InnoFound GEO."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Run offline deterministic self-tests for all subcommands",
    )

    sub = parser.add_subparsers(dest="command")

    p_check = sub.add_parser(
        "check",
        help="Audit any public URL for AI crawler access (robots.txt, llms.txt, SSR, JSON-LD)",
    )
    p_check.add_argument("url", help="Public URL or domain to audit (e.g. https://example.com)")
    p_check.add_argument("--json", action="store_true", help="Output structured JSON report")
    p_check.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds")

    p_verify = sub.add_parser(
        "verify",
        help="Verify an exported InnoFound GEO JSON evidence pack SHA-256 offline (zero upload)",
    )
    p_verify.add_argument("pack_file", help="Path to exported JSON evidence pack")
    p_verify.add_argument(
        "--ledger",
        action="store_true",
        help="Also verify (pack_id, content_hash) against innofound.com public ledger",
    )
    p_verify.add_argument(
        "--endpoint",
        default=verify_evidence.PUBLIC_VERIFY_ENDPOINT,
        help="Override public verification ledger endpoint",
    )

    p_mcp = sub.add_parser(
        "mcp-config",
        help="Print ready-to-paste remote MCP connection snippet (32 atomic GEO tools)",
    )
    p_mcp.add_argument(
        "--client",
        choices=("json", "cursor", "claude"),
        default="json",
        help="Target MCP client format (default: json)",
    )

    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.selftest:
        return run_selftest()

    if args.command == "check":
        sub_argv = [args.url, "--timeout", str(args.timeout)]
        if args.json:
            sub_argv.append("--json")
        return crawler_check.main(sub_argv)

    if args.command == "verify":
        sub_argv = [args.pack_file, "--endpoint", args.endpoint]
        if args.ledger:
            sub_argv.append("--ledger")
        return verify_evidence.main(sub_argv)

    if args.command == "mcp-config":
        return print_mcp_config(args.client)

    parser.print_help(sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
