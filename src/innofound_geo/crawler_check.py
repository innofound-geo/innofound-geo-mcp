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
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any, Callable, Sequence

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

HTML_SNIFF_RE = re.compile(r"^(?:<!doctype\s+html(?=[\s>])|<(?:html|head|body|meta)(?=[\s>/]|$))", re.IGNORECASE)
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]\n]{1,160})\]\(((?:[^()\s]|\([^()\s]*\)){1,500})\)")
FENCED_CODE_RE = re.compile(r"```[\s\S]*?```|~~~[\s\S]*?~~~")
INLINE_CODE_RE = re.compile(r"`[^`\n]{0,500}`")
LOC_TAG_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.IGNORECASE)
_BLOCKED_V4 = (
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.0.0.0/24"),
    ipaddress.ip_network("192.0.2.0/24"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("198.18.0.0/15"),
    ipaddress.ip_network("224.0.0.0/4"),
    ipaddress.ip_network("240.0.0.0/4"),
)
_BLOCKED_V6 = (
    ipaddress.ip_network("::/128"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
    ipaddress.ip_network("ff00::/8"),
    ipaddress.ip_network("64:ff9b::/96"),
    ipaddress.ip_network("2001:db8::/32"),
    ipaddress.ip_network("2002::/16"),
)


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
    head = (body or "").lstrip("\ufeff")[:4096].lstrip()
    for _ in range(16):
        if not head.startswith("<!--"):
            break
        end = head.find("-->", 4)
        if end < 0:
            break
        head = head[end + 3 :].lstrip()
    return bool(HTML_SNIFF_RE.match(head[:512]))


def _strip_markdown_code(text: str) -> str:
    return INLINE_CODE_RE.sub(" ", FENCED_CODE_RE.sub(" ", text))


def _is_blocked_ip(addr: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(addr, ipaddress.IPv6Address):
        if addr.ipv4_mapped is not None:
            return _is_blocked_ip(addr.ipv4_mapped)
        if addr.sixtofour is not None:
            return _is_blocked_ip(addr.sixtofour)
        if any(addr in net for net in _BLOCKED_V6):
            return True
    elif any(addr in net for net in _BLOCKED_V4):
        return True
    return bool(addr.is_private or addr.is_reserved or addr.is_loopback or addr.is_link_local or addr.is_unspecified or addr.is_multicast)


def _resolve_public_ip(host: str, port: int) -> str | None:
    """Resolve `host` and return first IP only if ALL A/AAAA records are public."""
    clean = host[1:-1] if host.startswith("[") and host.endswith("]") else host
    try:
        lit = ipaddress.ip_address(clean)
        return None if _is_blocked_ip(lit) else str(lit)
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(clean, port, type=socket.SOCK_STREAM)
    except OSError:
        return None
    ips: list[str] = []
    for _fam, _typ, _pro, _can, sockaddr in infos:
        ip_s = str(sockaddr[0])
        try:
            addr = ipaddress.ip_address(ip_s)
        except ValueError:
            return None
        if _is_blocked_ip(addr):
            return None
        if ip_s not in ips:
            ips.append(ip_s)
    return ips[0] if ips else None


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, pinned_ip: str, host: str, port: int, timeout: float, context: ssl.SSLContext) -> None:
        super().__init__(host, port, timeout=timeout, context=context)
        self._pinned_ip = pinned_ip

    def connect(self) -> None:
        sock = socket.create_connection((self._pinned_ip, self.port), self.timeout, self.source_address)
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)


class _PinnedHTTPConnection(http.client.HTTPConnection):
    def __init__(self, pinned_ip: str, host: str, port: int, timeout: float) -> None:
        super().__init__(host, port, timeout=timeout)
        self._pinned_ip = pinned_ip

    def connect(self) -> None:
        self.sock = socket.create_connection((self._pinned_ip, self.port), self.timeout, self.source_address)


def _single_pinned_hop(url: str, method: str, timeout_s: float) -> tuple[int, str]:
    """Perform one IP-pinned HTTP(S) hop (ports 80/443 only, no userinfo, capped read)."""
    parsed = urllib.parse.urlsplit(url)
    scheme = (parsed.scheme or "").lower()
    if scheme not in ("http", "https") or not parsed.hostname:
        return 0, ""
    if parsed.username or parsed.password or "@" in (parsed.netloc or ""):
        return 0, ""
    try:
        port = parsed.port if parsed.port is not None else (443 if scheme == "https" else 80)
    except ValueError:
        return 0, ""
    if port not in (80, 443):
        return 0, ""
    pinned_ip = _resolve_public_ip(parsed.hostname, port)
    if not pinned_ip:
        return 0, ""
    target = parsed.path or "/"
    if parsed.query:
        target = f"{target}?{parsed.query}"
    conn: http.client.HTTPConnection
    if scheme == "https":
        ctx = ssl.create_default_context()
        conn = _PinnedHTTPSConnection(pinned_ip, parsed.hostname, port, timeout_s, ctx)
    else:
        conn = _PinnedHTTPConnection(pinned_ip, parsed.hostname, port, timeout_s)
    try:
        conn.request(method, target, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
        resp = conn.getresponse()
        st = int(resp.status)
        loc = str(resp.getheader("Location") or "").strip()
        if method == "GET" and st not in (301, 302, 303, 307, 308):
            resp.read(16384)
        return st, loc
    except (OSError, http.client.HTTPException, ValueError):
        return -2, ""
    finally:
        try:
            conn.close()
        except Exception:
            pass


def probe_link_status(
    url: str,
    *,
    deadline: float,
    per_req_timeout: float = 3.0,
    max_redirects: int = 5,
) -> int:
    """Safely probe a `/llms.txt` link (SSRF-pinned, http/https & 80/443 only, per-hop deadline).

    Returns HTTP status code, `-1` when total deadline is exhausted (caller should break),
    `-2` on transient network timeout/error (skip without false dead-link alert),
    or `0` when blocked by scheme/port/private-IP/loop checks.
    """
    cur = url
    method = "HEAD"
    seen: set[str] = set()
    for _ in range(max_redirects + 2):
        rem = deadline - time.monotonic()
        if rem <= 0.05:
            return -1
        if cur in seen:
            return 0
        st, loc = _single_pinned_hop(cur, method, min(per_req_timeout, rem))
        if st in (0, -2):
            return st
        if method == "HEAD" and st in (405, 501):
            method = "GET"
            continue
        if st in (301, 302, 303, 307, 308) and loc and len(loc) <= 2048 and len(seen) < max_redirects:
            seen.add(cur)
            cur = urllib.parse.urljoin(cur, loc)
            if st in (301, 302, 303):
                method = "GET"
            continue
        return st
    return 0


def audit_llms_txt_spec(
    raw_text: str | None,
    *,
    origin: str = "",
    content_type: str = "",
    probe_links: bool = False,
    http_probe_fn: Callable[[str], int] | None = None,
    max_probe_links: int = 15,
) -> dict[str, Any]:
    """Structural & link-drift auditor for `/llms.txt` (H1, relative, duplicate, dead links)."""
    cleaned = (raw_text or "").lstrip("\ufeff")
    stripped = cleaned.strip()
    if not stripped:
        return {
            "spec_tier": "missing_or_empty",
            "score": 0,
            "has_h1_title": False,
            "has_blockquote_summary": False,
            "section_count": 0,
            "link_count": 0,
            "relative_link_count": 0,
            "relative_links": [],
            "duplicate_link_count": 0,
            "probed_link_count": 0,
            "dead_link_count": 0,
            "drifted_links": [],
            "issues": ["missing_or_empty"],
        }
    if looks_like_html(cleaned, content_type):
        return {
            "spec_tier": "html_soft_404",
            "score": 0,
            "has_h1_title": False,
            "has_blockquote_summary": False,
            "section_count": 0,
            "link_count": 0,
            "relative_link_count": 0,
            "relative_links": [],
            "duplicate_link_count": 0,
            "probed_link_count": 0,
            "dead_link_count": 0,
            "drifted_links": [],
            "issues": ["html_soft_404"],
        }

    non_empty_lines = [ln.strip() for ln in stripped.splitlines() if ln.strip()]
    has_h1 = bool(non_empty_lines and non_empty_lines[0].startswith("# ") and len(non_empty_lines[0]) >= 4)
    has_quote = any(ln.startswith("> ") and len(ln) >= 6 for ln in non_empty_lines[1:12])
    section_count = sum(1 for ln in non_empty_lines if ln.startswith("## "))
    links = MD_LINK_RE.findall(_strip_markdown_code(stripped))

    relative_links: list[dict[str, str]] = []
    relative_link_count = 0
    seen_all_hrefs: set[str] = set()
    duplicate_link_count = 0
    for anchor, raw_href in links:
        href = raw_href.strip()
        href_low = href.lower()
        if not href_low or href_low.startswith(("#", "mailto:", "tel:")):
            continue
        is_abs = href_low.startswith(("http://", "https://"))
        if not is_abs:
            relative_link_count += 1
            if len(relative_links) < 10:
                relative_links.append({"anchor": anchor[:80], "url": href[:200]})
        norm_href = urllib.parse.urljoin(origin.rstrip("/") + "/", href) if (origin and not is_abs) else href
        if norm_href in seen_all_hrefs:
            duplicate_link_count += 1
        else:
            seen_all_hrefs.add(norm_href)

    drifted_links: list[dict[str, Any]] = []
    probed = 0
    if probe_links and http_probe_fn is not None and links:
        seen_probe_urls: set[str] = set()
        for anchor, raw_href in links:
            href = raw_href.strip()
            href_low = href.lower()
            if not href_low or href_low.startswith(("#", "mailto:", "tel:")):
                continue
            is_abs = href_low.startswith(("http://", "https://"))
            full_href = urllib.parse.urljoin(origin.rstrip("/") + "/", href) if (origin and not is_abs) else href
            probe_href = full_href.split("#", 1)[0]
            if not probe_href.lower().startswith(("http://", "https://")) or probe_href in seen_probe_urls:
                continue
            seen_probe_urls.add(probe_href)
            st = int(http_probe_fn(probe_href))
            if st == -1:
                break
            if st < 0:
                continue
            probed += 1
            if st in (404, 410) or st >= 500 or st == 0:
                drifted_links.append({"anchor": anchor[:80], "url": probe_href, "http_status": st})
            if probed >= max_probe_links:
                break

    score = 20
    if has_h1:
        score += 25
    if has_quote:
        score += 20
    if section_count >= 1:
        score += 15
    if len(links) >= 3:
        score += 20
    elif len(links) >= 1:
        score += 10
    if relative_link_count:
        score = max(10, score - 10)
    if drifted_links:
        score = max(10, score - 15 * len(drifted_links))

    issues: list[str] = []
    if not has_h1:
        issues.append("missing_h1_title")
    if relative_link_count > 0:
        issues.append("relative_links")
    if drifted_links:
        issues.append("dead_links")
    if duplicate_link_count > 0:
        issues.append("duplicate_links")

    spec_tier = (
        "v2_compliant"
        if (has_h1 and has_quote and section_count >= 1 and len(links) >= 3 and not drifted_links and relative_link_count == 0)
        else "v1_minimal"
    )
    return {
        "spec_tier": spec_tier,
        "score": min(100, score),
        "has_h1_title": has_h1,
        "has_blockquote_summary": has_quote,
        "section_count": section_count,
        "link_count": len(links),
        "relative_link_count": relative_link_count,
        "relative_links": relative_links,
        "duplicate_link_count": duplicate_link_count,
        "probed_link_count": probed,
        "dead_link_count": len(drifted_links),
        "drifted_links": drifted_links,
        "issues": issues,
    }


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

    llms = report["llms_txt"]
    llms_kind = llms.get("status_kind") or ("ok" if llms.get("present") else "missing")
    if llms_kind == "ok":
        score += 10
    elif llms_kind == "format_issues":
        score += 4
        details = _llms_issue_summary(llms)
        recs.append(f"Fix /llms.txt format/link issues at {report['origin']}/llms.txt: {details}.")
    elif llms_kind == "blocked":
        recs.append(
            f"Access to {report['origin']}/llms.txt was denied/blocked by a firewall (HTTP {llms['http_status']}); "
            "allow AI crawlers (this is a block, not a missing file)."
        )
    elif llms_kind == "html_fallback":
        recs.append(f"{report['origin']}/llms.txt returned an HTML SPA soft-200 fallback; deploy a plain Markdown file.")
    elif llms_kind == "too_short":
        recs.append(f"{report['origin']}/llms.txt is empty or too short (under 20 characters); add a title, summary, and key docs links.")
    elif llms_kind == "unreachable":
        recs.append(f"Could not reach {report['origin']}/llms.txt; check DNS, TLS, and firewall reachability.")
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


def _llms_issue_summary(llms: dict[str, Any]) -> str:
    parts: list[str] = []
    if llms.get("has_h1_title") is False:
        parts.append("missing # H1 title")
    rel_n = int(llms.get("relative_link_count") or 0)
    if rel_n > 0:
        rel_ex = ", ".join(r["url"] for r in (llms.get("relative_links") or [])[:3])
        parts.append(f"{rel_n} relative link(s) ({rel_ex})")
    dead_n = int(llms.get("dead_link_count") or 0)
    if dead_n > 0:
        dead_ex = ", ".join(
            (f"blocked {d['url']}" if d["http_status"] == 0 else f"HTTP {d['http_status']} {d['url']}")
            for d in (llms.get("drifted_links") or [])[:3]
        )
        parts.append(f"{dead_n} dead/blocked link(s) ({dead_ex})")
    return "; ".join(parts) or ", ".join(llms.get("issues") or [])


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

    clean_llms = (llms_res.body or "").lstrip("\ufeff").strip()
    llms_spec: dict[str, Any] = {
        "spec_tier": "missing_or_empty",
        "score": 0,
        "has_h1_title": False,
        "has_blockquote_summary": False,
        "section_count": 0,
        "link_count": 0,
        "relative_link_count": 0,
        "relative_links": [],
        "duplicate_link_count": 0,
        "probed_link_count": 0,
        "dead_link_count": 0,
        "drifted_links": [],
        "issues": ["missing_or_empty"],
    }
    if llms_res.status is None:
        llms_kind, llms_present, llms_valid = "unreachable", False, False
    elif llms_res.status in (401, 403, 429):
        llms_kind, llms_present, llms_valid = "blocked", False, False
        llms_spec["issues"] = ["http_blocked"]
    elif llms_res.status == 200 and looks_like_html(llms_res.body, llms_res.content_type):
        llms_kind, llms_present, llms_valid = "html_fallback", False, False
        llms_spec["spec_tier"] = "html_soft_404"
        llms_spec["issues"] = ["html_soft_404"]
    elif llms_res.status == 200 and clean_llms and len(clean_llms) >= 20:
        probe_deadline = time.monotonic() + 6.0
        llms_spec = audit_llms_txt_spec(
            llms_res.body,
            origin=origin,
            content_type=llms_res.content_type,
            probe_links=True,
            http_probe_fn=lambda u: probe_link_status(u, deadline=probe_deadline, per_req_timeout=3.0),
            max_probe_links=15,
        )
        has_blocking_issue = (
            not llms_spec["has_h1_title"]
            or llms_spec["relative_link_count"] > 0
            or llms_spec["dead_link_count"] > 0
        )
        llms_kind = "format_issues" if has_blocking_issue else "ok"
        llms_present = True
        llms_valid = not has_blocking_issue
    elif llms_res.status == 200 and len(clean_llms) < 20:
        llms_kind, llms_present, llms_valid = "too_short", False, False
        llms_spec["issues"] = ["too_short"]
    else:
        llms_kind, llms_present, llms_valid = "missing", False, False

    sitemap_url = declared_sitemaps[0] if declared_sitemaps else f"{origin}/sitemap.xml"
    sitemap_res = fetch_url(sitemap_url, timeout=timeout)
    sitemap_is_xml = (
        sitemap_res.status == 200
        and not looks_like_html(sitemap_res.body, sitemap_res.content_type)
        and ("<urlset" in sitemap_res.body.lower() or "<sitemapindex" in sitemap_res.body.lower())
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
            "status_kind": llms_kind,
            "present": llms_present,
            "valid": llms_valid,
            "bytes": len(llms_res.body.encode("utf-8")) if llms_present else 0,
            "spec_tier": llms_spec["spec_tier"],
            "spec_score": llms_spec["score"],
            "has_h1_title": llms_spec["has_h1_title"],
            "has_blockquote_summary": llms_spec["has_blockquote_summary"],
            "section_count": llms_spec["section_count"],
            "link_count": llms_spec["link_count"],
            "relative_link_count": llms_spec["relative_link_count"],
            "relative_links": llms_spec["relative_links"],
            "duplicate_link_count": llms_spec["duplicate_link_count"],
            "probed_link_count": llms_spec["probed_link_count"],
            "dead_link_count": llms_spec["dead_link_count"],
            "drifted_links": llms_spec["drifted_links"],
            "issues": llms_spec["issues"],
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
    llms_kind = llms.get("status_kind") or ("ok" if llms.get("present") else "missing")
    if llms_kind == "ok":
        llms_line = f"OK ({llms['bytes']} B, {llms.get('link_count', 0)} links, {llms.get('probed_link_count', 0)} probed)"
    elif llms_kind == "format_issues":
        llms_line = f"FORMAT-ISSUES ({_llms_issue_summary(llms)})"
    elif llms_kind == "blocked":
        llms_line = f"BLOCKED (HTTP {llms['http_status']} — firewall/access denied, not missing)"
    elif llms_kind == "html_fallback":
        llms_line = "HTML-FALLBACK (SPA soft-200 HTML)"
    elif llms_kind == "too_short":
        llms_line = "FORMAT-ISSUES (empty or too short, HTTP 200)"
    elif llms_kind == "unreachable":
        llms_line = "UNREACHABLE"
    else:
        llms_line = f"MISSING (HTTP {llms['http_status']})"
    print(f"[llms.txt] {llms_line} ({llms['url']})")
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

    # 5. SPA HTML guard with Content-Type, BOM, and leading HTML comments
    assert looks_like_html("\ufeff<!-- spa --><!-- v2 --> <!doctype html><html></html>", "text/plain")
    assert looks_like_html("<!DOCTYPE   html><html></html>", "text/plain")
    assert looks_like_html("# Fake heading", "text/html; charset=utf-8")
    assert looks_like_html("plain", "application/xhtml+xml")
    assert not looks_like_html("<html-doc>not html</html-doc>", "text/plain")
    assert not looks_like_html("<!-- unclosed", "text/plain")

    # 6. /llms.txt format & link audit (6 fault classes + compliant zero false positives)
    plain = audit_llms_txt_spec("Plain text without H1 heading or markdown links.")
    assert plain["has_h1_title"] is False and "missing_h1_title" in plain["issues"]

    rel_dup = audit_llms_txt_spec(
        "# Acme\n> Summary.\n\n## Docs\n"
        "- ![Logo](/logo.png)\n- [Docs](/docs)\n- [Guide](guide.md)\n"
        "- `[Ignored](/ignored-inline)`\n"
        "```\n[IgnoredFence](/ignored-fence)\n```\n"
        "- [Wiki](https://en.wikipedia.org/wiki/Foo_(bar))\n"
        "- [Home](https://acme.example/)\n- [Home2](https://acme.example/)\n"
        "- [Sec](#faq)\n- [Mail](MAILTO:hi@acme.example)\n- [Tel](TEL:+12345)\n",
        origin="https://acme.example",
    )
    assert rel_dup["relative_link_count"] == 2
    assert [r["url"] for r in rel_dup["relative_links"]] == ["/docs", "guide.md"]
    assert rel_dup["duplicate_link_count"] == 1
    assert "relative_links" in rel_dup["issues"] and "duplicate_links" in rel_dup["issues"]

    # 8. probe_link_status SSRF, scheme, port, redirect & deadline protections
    future_dl = time.monotonic() + 5.0
    assert probe_link_status("http://127.0.0.1/secret", deadline=future_dl) == 0
    assert probe_link_status("https://169.254.169.254/latest/meta-data/", deadline=future_dl) == 0
    assert probe_link_status("https://[::ffff:127.0.0.1]/", deadline=future_dl) == 0
    assert probe_link_status("ftp://example.com/a", deadline=future_dl) == 0
    assert probe_link_status("https://example.com:8443/", deadline=future_dl) == 0
    assert probe_link_status("https://user:pass@example.com/", deadline=future_dl) == 0
    assert probe_link_status("https://example.com/", deadline=time.monotonic() - 1.0) == -1
    orig_hop = globals()["_single_pinned_hop"]
    try:
        hop_calls: list[tuple[str, str]] = []
        def _fake_hop(url: str, method: str, timeout_s: float) -> tuple[int, str]:
            del timeout_s
            hop_calls.append((method, url))
            if url == "https://a.test/405":
                return (405, "") if method == "HEAD" else (200, "")
            if url == "https://a.test/redir-ftp":
                return 302, "ftp://evil.test/x"
            if url == "https://a.test/redir-meta":
                return 302, "http://169.254.169.254/latest/"
            if url.startswith("ftp://") or "169.254.169.254" in url:
                return 0, ""
            return -2, ""
        globals()["_single_pinned_hop"] = _fake_hop
        assert probe_link_status("https://a.test/405", deadline=time.monotonic() + 5.0) == 200
        assert ("HEAD", "https://a.test/405") in hop_calls and ("GET", "https://a.test/405") in hop_calls
        assert probe_link_status("https://a.test/redir-ftp", deadline=time.monotonic() + 5.0) == 0
        assert probe_link_status("https://a.test/redir-meta", deadline=time.monotonic() + 5.0) == 0
        assert probe_link_status("https://a.test/slow", deadline=time.monotonic() + 5.0) == -2
    finally:
        globals()["_single_pinned_hop"] = orig_hop

    dead_map = {
        "https://acme.example/ok": 200,
        "https://acme.example/dead": 404,
        "https://acme.example/gone": 410,
        "https://acme.example/boom": 502,
        "https://acme.example/slow": -2,
    }
    dead_spec = audit_llms_txt_spec(
        "# Acme\n> Summary.\n\n## Docs\n"
        "- [OK](https://acme.example/ok)\n"
        "- [OK Frag](https://acme.example/ok#part)\n"
        "- [Dead](https://acme.example/dead)\n"
        "- [Gone](https://acme.example/gone)\n"
        "- [Boom](https://acme.example/boom)\n"
        "- [Slow](https://acme.example/slow)\n",
        probe_links=True,
        http_probe_fn=lambda u: dead_map.get(u, -1),
        max_probe_links=15,
    )
    assert dead_spec["dead_link_count"] == 3
    assert dead_spec["probed_link_count"] == 4
    assert "dead_links" in dead_spec["issues"]

    good_spec = audit_llms_txt_spec(
        "# Acme\n> Official documentation index.\n\n## Docs\n"
        "- [Overview](https://acme.example/overview)\n"
        "- [API](https://acme.example/api)\n"
        "- [Pricing](https://acme.example/pricing)\n",
        probe_links=True,
        http_probe_fn=lambda _u: 200,
        max_probe_links=15,
    )
    assert good_spec["spec_tier"] == "v2_compliant"
    assert good_spec["issues"] == [] and good_spec["dead_link_count"] == 0 and good_spec["relative_link_count"] == 0

    # 7. audit_url distinguishes HTTP 403 (blocked) vs 404 (missing) vs HTML-FALLBACK vs FORMAT-ISSUES
    orig_fetch = globals()["fetch_url"]
    try:
        def _fake_fetch(url: str, timeout: float = 10.0) -> HttpFetchResult:
            del timeout
            if url.endswith("/robots.txt"):
                return HttpFetchResult(url, 200, "text/plain", "User-agent: *\nAllow: /\n", url)
            if url.endswith("/sitemap.xml"):
                return HttpFetchResult(url, 200, "application/xml", "<urlset><url><loc>https://x.test/</loc></url></urlset>", url)
            if url.endswith("/llms.txt"):
                if "blocked." in url:
                    return HttpFetchResult(url, 403, "text/plain", "Forbidden", url, error="HTTP 403")
                if "missing." in url:
                    return HttpFetchResult(url, 404, "text/plain", "Not Found", url, error="HTTP 404")
                if "spa." in url:
                    return HttpFetchResult(url, 200, "text/html", "<!doctype html><html></html>", url)
                return HttpFetchResult(url, 200, "text/plain", "Plain text index without H1 heading at all.", url)
            return HttpFetchResult(url, 200, "text/html", "<html><title>X</title><body>" + "word " * 120 + "</body></html>", url)

        globals()["fetch_url"] = _fake_fetch
        r_blk = audit_url("https://blocked.test")
        assert r_blk["llms_txt"]["status_kind"] == "blocked"
        assert any("denied/blocked" in rec for rec in r_blk["recommendations"])
        r_mis = audit_url("https://missing.test")
        assert r_mis["llms_txt"]["status_kind"] == "missing"
        r_spa = audit_url("https://spa.test")
        assert r_spa["llms_txt"]["status_kind"] == "html_fallback"
        r_fmt = audit_url("https://fmt.test")
        assert r_fmt["llms_txt"]["status_kind"] == "format_issues"
    finally:
        globals()["fetch_url"] = orig_fetch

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
