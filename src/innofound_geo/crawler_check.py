#!/usr/bin/env python3
"""Zero-dependency, zero-API-key AI Crawler & GEO Readability Checkup CLI.

Audits any public webpage or site origin for AI search crawler readiness:
  1. Origin robots.txt & RFC 9309-style access matrix for 9 Global + China AI crawlers
  2. Origin /llms.txt presence (with SPA soft-200 HTML fallback guard)
  3. XML sitemap discovery & URL count
  4. Target page SSR visible text density, <title>, meta description, canonical, <h1>
  5. Structured data (JSON-LD @type extraction)

No InnoFound account, no API key, and no third-party pip packages required.

Usage:
    python3 scripts/ai_crawler_check.py https://example.com
    python3 scripts/ai_crawler_check.py https://example.com/pricing --json
    python3 scripts/ai_crawler_check.py --selftest
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any, Sequence

USER_AGENT = "InnoFound-GEO-Checkup/1.0 (+https://www.innofound.com/tools/ai-crawler-check)"
MAX_BODY_BYTES = 1_500_000

TRACKED_BOTS: tuple[tuple[str, str], ...] = (
    ("OAI-SearchBot", "OpenAI Search"),
    ("ChatGPT-User", "ChatGPT Live Browse"),
    ("GPTBot", "OpenAI Training"),
    ("PerplexityBot", "Perplexity"),
    ("ClaudeBot", "Anthropic Claude"),
    ("Googlebot", "Google / Gemini"),
    ("Bingbot", "Bing / Copilot"),
    ("Bytespider", "Doubao / ByteDance"),
    ("Baiduspider", "Baidu"),
)

HTML_SNIFF_RE = re.compile(r"^\s*(?:<!doctype\s+html\b|<html\b|<head\b|<body\b|<meta\b)", re.IGNORECASE)
LOC_TAG_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.IGNORECASE)


def normalize_target_url(raw: str) -> tuple[str, str, str]:
    """Return (target_url, origin_url, target_path) for any user-supplied URL or domain."""
    cleaned = raw.strip()
    if not cleaned:
        raise ValueError("URL cannot be empty.")
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", cleaned):
        cleaned = f"https://{cleaned}"
    parsed = urllib.parse.urlsplit(cleaned)
    scheme = (parsed.scheme or "").lower()
    if scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError(f"Invalid HTTP(S) URL: {raw}")
    netloc = parsed.netloc
    origin = f"{scheme}://{netloc}"
    path = parsed.path or "/"
    target = urllib.parse.urlunsplit((scheme, netloc, path, parsed.query, ""))
    return target, origin, path


def looks_like_html(body: str, content_type: str = "") -> bool:
    ctype = (content_type or "").lower()
    if "text/html" in ctype or "application/xhtml" in ctype:
        return True
    head = body.lstrip("\ufeff \t\r\n")[:512]
    return bool(HTML_SNIFF_RE.match(head))


@dataclass
class HttpFetchResult:
    url: str
    status: int | None
    content_type: str
    body: str
    final_url: str
    error: str | None = None


def fetch_url(url: str, timeout: float = 10.0) -> HttpFetchResult:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml,text/plain;q=0.9,*/*;q=0.8",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(MAX_BODY_BYTES)
            ctype = resp.headers.get("Content-Type", "")
            body = raw.decode("utf-8", errors="replace")
            return HttpFetchResult(
                url=url,
                status=int(getattr(resp, "status", 200)),
                content_type=ctype,
                body=body,
                final_url=resp.geturl() or url,
            )
    except urllib.error.HTTPError as exc:
        raw = b""
        try:
            raw = exc.read(65536)
        except Exception:
            pass
        return HttpFetchResult(
            url=url,
            status=int(exc.code),
            content_type=exc.headers.get("Content-Type", "") if exc.headers else "",
            body=raw.decode("utf-8", errors="replace"),
            final_url=url,
            error=f"HTTP {exc.code}",
        )
    except Exception as exc:
        return HttpFetchResult(
            url=url,
            status=None,
            content_type="",
            body="",
            final_url=url,
            error=str(exc),
        )


def parse_robots_txt(robots_text: str) -> tuple[dict[str, list[tuple[str, str]]], list[str]]:
    """Parse robots.txt into {agent_lower: [(directive, path), ...]} and sitemap URLs."""
    groups: dict[str, list[tuple[str, str]]] = {}
    sitemaps: list[str] = []
    current_agents: list[str] = []
    seen_rule_in_group = False

    for raw_line in robots_text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        directive = key.strip().lower()
        val = value.strip()
        if directive == "user-agent":
            if seen_rule_in_group:
                current_agents = []
                seen_rule_in_group = False
            agent = val.lower()
            if agent:
                current_agents.append(agent)
                groups.setdefault(agent, [])
        elif directive in ("allow", "disallow"):
            seen_rule_in_group = True
            for agent in current_agents:
                groups.setdefault(agent, []).append((directive, val))
        elif directive == "sitemap" and val:
            sitemaps.append(val)

    return groups, sitemaps


def _robots_rule_matches(path: str, pattern: str) -> bool:
    if pattern == "":
        return False
    anchored_end = pattern.endswith("$")
    core = pattern[:-1] if anchored_end else pattern
    regex = "^" + ".*".join(re.escape(part) for part in core.split("*"))
    if anchored_end:
        regex += "$"
    return bool(re.match(regex, path))


def is_bot_allowed(groups: dict[str, list[tuple[str, str]]], bot_name: str, path: str = "/") -> bool:
    """RFC 9309-style longest-match evaluation (exact agent group beats '*' wildcard)."""
    bot_key = bot_name.lower()
    rules = groups.get(bot_key)
    if rules is None:
        rules = groups.get("*", [])
    if not rules:
        return True

    best_len = -1
    best_allow = True
    for directive, pattern in rules:
        if directive == "disallow" and pattern == "":
            continue
        if _robots_rule_matches(path, pattern):
            plen = len(pattern)
            allow = directive == "allow"
            if plen > best_len or (plen == best_len and allow and not best_allow):
                best_len = plen
                best_allow = allow
    return best_allow


class PageSignalParser(HTMLParser):
    """Lightweight stdlib HTML signal extractor for SSR text, metadata, and JSON-LD."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.meta_description: str = ""
        self.canonical_url: str = ""
        self.h1_count: int = 0
        self.visible_chunks: list[str] = []
        self.jsonld_raw: list[str] = []

        self._in_title = False
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t in ("script", "style", "noscript", "svg"):
            self._skip_depth += 1
            if t == "script" and "ld+json" in attr_map.get("type", "").lower():
                self._in_jsonld = True
                self._jsonld_buf = []
            return

        if t == "title":
            self._in_title = True
        elif t == "h1":
            self.h1_count += 1
        elif t == "meta" and attr_map.get("name", "").lower() == "description" and not self.meta_description:
            self.meta_description = attr_map.get("content", "").strip()
        elif t == "link":
            rels = {r.strip().lower() for r in attr_map.get("rel", "").split()}
            if "canonical" in rels and attr_map.get("href") and not self.canonical_url:
                self.canonical_url = attr_map["href"].strip()

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style", "noscript", "svg"):
            if t == "script" and self._in_jsonld:
                self.jsonld_raw.append("".join(self._jsonld_buf).strip())
                self._in_jsonld = False
                self._jsonld_buf = []
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if t == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            return
        if self._skip_depth > 0:
            return
        if self._in_title:
            self.title_parts.append(data)
        text = " ".join(data.split())
        if text:
            self.visible_chunks.append(text)


def extract_jsonld_types(blocks: list[str]) -> list[str]:
    found: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            raw_type = node.get("@type")
            if isinstance(raw_type, str) and raw_type not in found:
                found.append(raw_type)
            elif isinstance(raw_type, list):
                for item in raw_type:
                    if isinstance(item, str) and item not in found:
                        found.append(item)
            if "@graph" in node:
                walk(node["@graph"])

    for block in blocks:
        if not block:
            continue
        try:
            walk(json.loads(block))
        except Exception:
            continue
    return found


def compute_score(report: dict[str, Any]) -> tuple[int, str, list[str]]:
    score = 0
    recs: list[str] = []

    page = report["page"]
    if page["http_status"] == 200:
        score += 15
    else:
        recs.append(f"Target page returned {page['http_status'] or page['error']}; ensure public HTTP 200.")

    if page["visible_text_chars"] >= 400:
        score += 20
    elif page["visible_text_chars"] >= 150:
        score += 10
        recs.append("Visible SSR HTML text is light (<400 chars); pre-render core copy instead of JS-only hydration.")
    else:
        recs.append("Target HTML appears thin/empty (<150 visible chars); AI crawlers often skip JS-rendered SPAs.")

    if page["title"] and page["meta_description"]:
        score += 10
    else:
        recs.append("Add both a concise <title> and <meta name='description'> for citation snippets.")

    if page["canonical_url"] and page["h1_count"] >= 1:
        score += 5
    else:
        recs.append("Include a canonical link tag and a clear <h1> heading on the page.")

    robots = report["robots"]
    if robots["present"]:
        score += 10
    else:
        recs.append(f"Publish a valid plain-text {report['origin']}/robots.txt (not an HTML fallback).")

    blocked_search_bots = [
        bot["name"]
        for bot in robots["bots"]
        if not bot["allowed"] and bot["name"] in ("OAI-SearchBot", "PerplexityBot", "ClaudeBot", "Googlebot", "Bingbot", "Bytespider", "Baiduspider")
    ]
    if not blocked_search_bots:
        score += 15
    else:
        score += max(0, 15 - 3 * len(blocked_search_bots))
        recs.append(f"Unblock key AI search crawlers in robots.txt: {', '.join(blocked_search_bots)}.")

    if report["llms_txt"]["present"]:
        score += 10
    else:
        recs.append(f"Add {report['origin']}/llms.txt with canonical brand facts, pricing, and key docs URLs.")

    if report["sitemap"]["present"]:
        score += 5
    else:
        recs.append(f"Publish an XML sitemap at {report['origin']}/sitemap.xml and declare it in robots.txt.")

    if page["jsonld_types"]:
        score += 10
    else:
        recs.append("Add JSON-LD structured data (e.g., Organization, SoftwareApplication, FAQPage).")

    grade = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 65 else "D" if score >= 50 else "F"
    return score, grade, recs


def audit_url(raw_url: str, timeout: float = 10.0) -> dict[str, Any]:
    target_url, origin, target_path = normalize_target_url(raw_url)

    page_res = fetch_url(target_url, timeout=timeout)
    robots_res = fetch_url(f"{origin}/robots.txt", timeout=timeout)
    llms_res = fetch_url(f"{origin}/llms.txt", timeout=timeout)

    robots_present = robots_res.status == 200 and bool(robots_res.body.strip()) and not looks_like_html(
        robots_res.body, robots_res.content_type
    )
    groups, declared_sitemaps = parse_robots_txt(robots_res.body) if robots_present else ({}, [])
    bot_matrix = [
        {"name": bot_name, "label": label, "allowed": is_bot_allowed(groups, bot_name, target_path)}
        for bot_name, label in TRACKED_BOTS
    ]

    llms_present = llms_res.status == 200 and bool(llms_res.body.strip()) and not looks_like_html(
        llms_res.body, llms_res.content_type
    )

    sitemap_url = declared_sitemaps[0] if declared_sitemaps else f"{origin}/sitemap.xml"
    sitemap_res = fetch_url(sitemap_url, timeout=timeout)
    sitemap_is_xml = sitemap_res.status == 200 and (
        "<urlset" in sitemap_res.body.lower() or "<sitemapindex" in sitemap_res.body.lower()
    )
    sitemap_urls = len(LOC_TAG_RE.findall(sitemap_res.body)) if sitemap_is_xml else 0

    parser = PageSignalParser()
    if page_res.status == 200 and page_res.body:
        parser.feed(page_res.body)
    visible_text = " ".join(parser.visible_chunks)
    jsonld_types = extract_jsonld_types(parser.jsonld_raw)

    report: dict[str, Any] = {
        "target_url": target_url,
        "origin": origin,
        "page": {
            "http_status": page_res.status,
            "final_url": page_res.final_url,
            "error": page_res.error,
            "title": " ".join(" ".join(parser.title_parts).split()),
            "meta_description": parser.meta_description,
            "canonical_url": parser.canonical_url,
            "h1_count": parser.h1_count,
            "visible_text_chars": len(visible_text),
            "jsonld_types": jsonld_types,
        },
        "robots": {
            "url": f"{origin}/robots.txt",
            "http_status": robots_res.status,
            "present": robots_present,
            "declared_sitemaps": declared_sitemaps,
            "bots": bot_matrix,
        },
        "llms_txt": {
            "url": f"{origin}/llms.txt",
            "http_status": llms_res.status,
            "present": llms_present,
            "bytes": len(llms_res.body.encode("utf-8")) if llms_present else 0,
        },
        "sitemap": {
            "url": sitemap_url,
            "http_status": sitemap_res.status,
            "present": sitemap_is_xml,
            "url_count": sitemap_urls,
        },
    }
    score, grade, recs = compute_score(report)
    report["score"] = score
    report["grade"] = grade
    report["recommendations"] = recs
    return report


def print_human_report(report: dict[str, Any]) -> None:
    page = report["page"]
    robots = report["robots"]
    llms = report["llms_txt"]
    sitemap = report["sitemap"]

    print(f"\nInnoFound GEO — AI Crawler & Readability Checkup")
    print("=" * 60)
    print(f"Target URL : {report['target_url']}")
    print(f"Site Origin: {report['origin']}")
    print(f"Score      : {report['score']}/100 (Grade {report['grade']})")
    print("-" * 60)
    print(f"[Page]     HTTP {page['http_status'] or 'ERR'} | SSR text: {page['visible_text_chars']} chars | H1: {page['h1_count']}")
    print(f"           Title    : {page['title'] or '(missing)'}")
    print(f"           Canonical: {page['canonical_url'] or '(missing)'}")
    print(f"           JSON-LD  : {', '.join(page['jsonld_types']) if page['jsonld_types'] else '(none)'}")
    print(f"[robots]   {'OK' if robots['present'] else 'MISSING/HTML-FALLBACK'} ({robots['url']})")
    print(f"[llms.txt] {'OK (' + str(llms['bytes']) + ' B)' if llms['present'] else 'MISSING'} ({llms['url']})")
    print(f"[sitemap]  {'OK (' + str(sitemap['url_count']) + ' URLs)' if sitemap['present'] else 'MISSING'} ({sitemap['url']})")
    print("-" * 60)
    print("AI & Search Crawler Access Matrix:")
    for bot in robots["bots"]:
        status = "ALLOW  " if bot["allowed"] else "BLOCKED"
        print(f"  - {bot['name']:<15} ({bot['label']:<20}): {status}")

    if report["recommendations"]:
        print("-" * 60)
        print("Actionable Recommendations:")
        for idx, rec in enumerate(report["recommendations"], start=1):
            print(f"  {idx}. {rec}")

    print("-" * 60)
    print("Full browser 10-point checkup : https://www.innofound.com/tools/ai-crawler-check")
    print("21-engine AI visibility radar : https://www.innofound.com\n")


def run_selftest() -> int:
    # 1. URL normalization keeps origin distinct from subpath
    target, origin, path = normalize_target_url("example.com/docs/mcp")
    assert target == "https://example.com/docs/mcp"
    assert origin == "https://example.com"
    assert path == "/docs/mcp"

    # 2. SPA soft-200 HTML guard catches fake robots.txt / llms.txt
    assert looks_like_html("<!DOCTYPE html><html><body>SPA</body></html>", "text/plain")
    assert not looks_like_html("User-agent: *\nAllow: /\n", "text/plain")

    # 3. RFC 9309 longest-match & exact-agent precedence
    groups, sitemaps = parse_robots_txt(
        "User-agent: *\nDisallow: /private\n\n"
        "User-agent: GPTBot\nDisallow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "Sitemap: https://example.com/sitemap.xml\n"
    )
    assert sitemaps == ["https://example.com/sitemap.xml"]
    assert is_bot_allowed(groups, "OAI-SearchBot", "/docs/mcp") is True
    assert is_bot_allowed(groups, "GPTBot", "/docs/mcp") is False
    assert is_bot_allowed(groups, "PerplexityBot", "/docs/mcp") is True
    assert is_bot_allowed(groups, "PerplexityBot", "/private/secret") is False

    # 4. HTML + JSON-LD extraction
    parser = PageSignalParser()
    parser.feed(
        '<!doctype html><html><head><title>Demo</title>'
        '<meta name="description" content="Desc"/>'
        '<link rel="canonical" href="https://example.com/"/>'
        '<script type="application/ld+json">{"@type":"FAQPage"}</script></head>'
        '<body><h1>Hello</h1><p>Visible copy</p><script>var x=1;</script></body></html>'
    )
    assert extract_jsonld_types(parser.jsonld_raw) == ["FAQPage"]
    assert parser.h1_count == 1 and parser.canonical_url == "https://example.com/"

    print("AI_CRAWLER_CHECK_SELFTEST=PASS")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    argp = argparse.ArgumentParser(
        description="Zero-key local AI crawler & GEO readability checkup CLI by InnoFound GEO."
    )
    argp.add_argument("url", nargs="?", help="Public URL or domain to audit (e.g. https://example.com)")
    argp.add_argument("--json", action="store_true", help="Output structured JSON report")
    argp.add_argument("--timeout", type=float, default=10.0, help="HTTP request timeout in seconds (default: 10)")
    argp.add_argument("--selftest", action="store_true", help="Run offline deterministic self-test")
    args = argp.parse_args(list(argv) if argv is not None else None)

    if args.selftest:
        return run_selftest()
    if not args.url:
        argp.error("Provide a URL to audit or pass --selftest.")

    report = audit_url(args.url, timeout=args.timeout)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_report(report)
    return 0 if report["page"]["http_status"] == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
