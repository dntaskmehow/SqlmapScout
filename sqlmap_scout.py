#!/usr/bin/env python3
"""
SQLMap Scout — signal-only URL & form crawler TUI (@dntaskmehow).

Sqlmap-inspired palette (syringe red · dark console · green hits).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from collections import Counter, deque
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse
from urllib.request import Request, urlopen

from rich import box
from rich.align import Align
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# Sqlmap logo palette (syringe red + console greens / ambers)
C_PRIMARY = "bold #FF1744"  # neon syringe crimson
C_ACCENT = "bold #F8FAFC"
C_GOLD = "bold #FBBF24"
C_OK = "bold #34D399"
C_DIM = "#64748B"
C_BORDER = "#334155"
C_PANEL = "on #0B0E14"

STATIC_EXTS: Tuple[str, ...] = (
    ".css",
    ".js",
    ".mjs",
    ".map",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".mp4",
    ".mp3",
    ".avi",
    ".mov",
    ".webm",
    ".wav",
    ".pdf",
    ".zip",
    ".tar",
    ".gz",
    ".rar",
    ".7z",
    ".env",
    ".bak",
    ".sql",
    ".md",
    ".txt",
    ".secret",
    ".old",
    ".xml",
    ".json",
    ".hidden",
    ".cjs",
    ".ts",
    ".tsx",
    ".jsx",
    ".scss",
    ".sass",
    ".less",
    ".wasm",
    ".bmp",
    ".tiff",
    ".tif",
    ".avif",
    ".heic",
    ".heif",
    ".raw",
    ".psd",
    ".ai",
    ".eps",
    ".otf",
    ".fon",
    ".fnt",
    ".mkv",
    ".flv",
    ".wmv",
    ".m4v",
    ".3gp",
    ".mpeg",
    ".mpg",
    ".ogv",
    ".flac",
    ".aac",
    ".ogg",
    ".wma",
    ".m4a",
    ".opus",
    ".mid",
    ".midi",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".odt",
    ".ods",
    ".odp",
    ".rtf",
    ".csv",
    ".tsv",
    ".epub",
    ".mobi",
    ".bz2",
    ".xz",
    ".tgz",
    ".lz",
    ".lzma",
    ".zst",
    ".cab",
    ".iso",
    ".dmg",
    ".pkg",
    ".deb",
    ".rpm",
    ".exe",
    ".msi",
    ".apk",
    ".ipa",
    ".bin",
    ".dll",
    ".so",
    ".dylib",
    ".jar",
    ".war",
    ".ear",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".config",
    ".properties",
    ".lock",
    ".log",
    ".tmp",
    ".temp",
    ".swp",
    ".swo",
    ".orig",
    ".save",
    ".backup",
    ".copy",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".mdb",
    ".accdb",
    ".dbf",
    ".dump",
    ".pem",
    ".crt",
    ".cer",
    ".der",
    ".key",
    ".p12",
    ".pfx",
    ".pub",
    ".asc",
    ".gpg",
    ".sh",
    ".bash",
    ".zsh",
    ".ps1",
        # PHP & PHP Templates
    ".php",
    ".php3",
    ".php4",
    ".php5",
    ".php7",
    ".php8",
    ".phtml",
    ".pht",
    ".phps",
    ".phar",
    ".inc",
    ".tpl",
    ".twig",
    ".blade.php",
    ".latte",
    ".mustache",
    ".hbs",
    # Microsoft .NET / ASP
    ".asp",
    ".aspx",
    ".ashx",
    ".asmx",
    ".axd",
    ".ascx",
    ".master",
    ".svc",
    ".vbhtml",
    ".cshtml",
    ".razor",
    ".dll",
    # Java / JVM / Enterprise
    ".jsp",
    ".jspx",
    ".jsf",
    ".do",
    ".action",
    ".faces",
    ".seam",
    ".vm",
    ".ftl",
    ".gsp",
    ".groovy",
    ".kt",
    ".kts",
    ".scala",
    ".jws",
    ".wss",
    # Python Web & Templates
    ".py",
    ".pyw",
    ".wsgi",
    ".asgi",
    ".j2",
    ".jinja",
    ".jinja2",
    ".mako",
    ".djhtml",
    # Node.js / Modern JS Frameworks
    ".mjs",
    ".cjs",
    ".ts",
    ".mts",
    ".cts",
    ".jsx",
    ".tsx",
    ".ejs",
    ".pug",
    ".jade",
    ".njk",
    ".nunjucks",
    ".liquid",
    ".astro",
    ".svelte",
    ".vue",
    # Ruby
    ".rb",
    ".rhtml",
    ".erb",
    ".haml",
    ".slim",
    ".ru",
    # Perl & CGI
    ".pl",
    ".pm",
    ".cgi",
    ".fcgi",
    # ColdFusion / Lucee
    ".cfm",
    ".cfml",
    ".cfc",
    # Go, Rust, C/C++ & WebAssembly
    ".go",
    ".tmpl",
    ".gotmpl",
    ".rs",
    ".wasm",
    # Legacy / Enterprise Web & RPC
    ".lasso",
    ".dhtml",
    ".shtml",
    ".shtm",
    ".stm",
    ".xsp",
    ".xq",
    ".xquery",
    ".wsdl",
    ".wadl",
    ".soap",
    ".graphql",
)

DYNAMIC_PATH_HINTS: Tuple[str, ...] = (
    "/api/",
    "/graphql",
    "/search",
    "/item",
    "/items",
    "/product",
    "/products",
    "/user",
    "/users",
    "/profile",
    "/order",
    "/orders",
    "/post",
    "/posts",
    "/article",
    "/articles",
    "/category",
    "/categories",
    "/auth",
    "/login",
    "/v1/",
    "/v2/",
    "/v3/",
    "/rest/",
    "/gql",
    "/query",
    "/queries",
    "/filter",
    "/filters",
    "/browse",
    "/catalog",
    "/collection",
    "/collections",
    "/tag",
    "/tags",
    "/topic",
    "/topics",
    "/thread",
    "/threads",
    "/comment",
    "/comments",
    "/review",
    "/reviews",
    "/rating",
    "/ratings",
    "/account",
    "/accounts",
    "/member",
    "/members",
    "/customer",
    "/customers",
    "/client",
    "/clients",
    "/admin",
    "/dashboard",
    "/settings",
    "/preferences",
    "/billing",
    "/invoice",
    "/invoices",
    "/payment",
    "/payments",
    "/checkout",
    "/cart",
    "/basket",
    "/wishlist",
    "/favorite",
    "/favorites",
    "/bookmark",
    "/bookmarks",
    "/subscription",
    "/subscriptions",
    "/plan",
    "/plans",
    "/project",
    "/projects",
    "/workspace",
    "/workspaces",
    "/team",
    "/teams",
    "/org",
    "/orgs",
    "/organization",
    "/organizations",
    "/group",
    "/groups",
    "/role",
    "/roles",
    "/permission",
    "/permissions",
    "/token",
    "/tokens",
    "/oauth",
    "/sso",
    "/callback",
    "/webhook",
    "/webhooks",
    "/event",
    "/events",
    "/notification",
    "/notifications",
    "/message",
    "/messages",
    "/chat",
    "/inbox",
    "/feed",
    "/stream",
    "/activity",
    "/history",
    "/log",
    "/logs",
    "/audit",
    "/report",
    "/reports",
    "/analytics",
    "/stats",
    "/metrics",
    "/status",
    "/health",
    "/file",
    "/files",
    "/upload",
    "/uploads",
    "/download",
    "/downloads",
    "/media",
    "/image",
    "/images",
    "/video",
    "/videos",
    "/document",
    "/documents",
    "/asset",
    "/assets",
    "/page",
    "/pages",
    "/view",
    "/detail",
    "/details",
    "/edit",
    "/create",
    "/update",
    "/delete",
    "/remove",
    "/export",
    "/import",
    "/sync",
    "/preview",
    "/session",
    "/sessions",
    "/v4/",
    "/v5/",
    "/rpc",
    "/jsonrpc",
    "/trpc",
    "/socket",
    "/ws",
    "/wss",
    "/sse",
    "/live",
    "/realtime",
    "/subscribe",
    "/unsubscribe",
    "/publish",
    "/dispatch",
    "/trigger",
    "/job",
    "/jobs",
    "/task",
    "/tasks",
    "/queue",
    "/queues",
    "/worker",
    "/workers",
    "/cron",
    "/schedule",
    "/schedules",
    "/workflow",
    "/workflows",
    "/pipeline",
    "/pipelines",
    "/run",
    "/runs",
    "/build",
    "/builds",
    "/deploy",
    "/deploys",
    "/deployment",
    "/deployments",
    "/release",
    "/releases",
    "/version",
    "/versions",
    "/commit",
    "/commits",
    "/branch",
    "/branches",
    "/repo",
    "/repos",
    "/repository",
    "/repositories",
    "/pull",
    "/pulls",
    "/merge",
    "/issue",
    "/issues",
    "/ticket",
    "/tickets",
    "/support",
    "/help",
    "/faq",
    "/kb",
    "/wiki",
    "/doc",
    "/docs",
    "/guide",
    "/guides",
    "/tutorial",
    "/tutorials",
    "/course",
    "/courses",
    "/lesson",
    "/lessons",
    "/module",
    "/modules",
    "/quiz",
    "/quizzes",
    "/exam",
    "/exams",
    "/test",
    "/tests",
    "/result",
    "/results",
    "/score",
    "/scores",
    "/leaderboard",
    "/rank",
    "/ranks",
    "/badge",
    "/badges",
    "/reward",
    "/rewards",
    "/point",
    "/points",
    "/credit",
    "/credits",
    "/wallet",
    "/wallets",
    "/balance",
    "/transaction",
    "/transactions",
    "/transfer",
    "/transfers",
    "/payout",
    "/payouts",
    "/refund",
    "/refunds",
    "/dispute",
    "/disputes",
    "/charge",
    "/charges",
    "/coupon",
    "/coupons",
    "/promo",
    "/promos",
    "/discount",
    "/discounts",
    "/deal",
    "/deals",
    "/offer",
    "/offers",
    "/campaign",
    "/campaigns",
    "/affiliate",
    "/affiliates",
    "/referral",
    "/referrals",
    "/invite",
    "/invites",
    "/invitation",
    "/invitations",
    "/register",
    "/signup",
    "/signin",
    "/signout",
    "/logout",
    "/verify",
    "/verification",
    "/confirm",
    "/confirmation",
    "/activate",
    "/activation",
    "/reset",
    "/recover",
    "/recovery",
    "/password",
    "/mfa",
    "/2fa",
    "/otp",
    "/captcha",
    "/challenge",
    "/consent",
    "/grant",
    "/revoke",
    "/scope",
    "/scopes",
    "/key",
    "/keys",
    "/apikey",
    "/apikeys",
    "/secret",
    "/secrets",
    "/credential",
    "/credentials",
    "/cert",
    "/certs",
    "/certificate",
    "/certificates",
    "/domain",
    "/domains",
    "/subdomain",
    "/subdomains",
    "/dns",
    "/zone",
    "/zones",
    "/record",
    "/records",
    "/endpoint",
    "/endpoints",
    "/route",
    "/routes",
    "/proxy",
    "/gateway",
    "/node",
    "/nodes",
    "/cluster",
    "/clusters",
    "/server",
    "/servers",
    "/host",
    "/hosts",
    "/instance",
    "/instances",
    "/container",
    "/containers",
    "/pod",
    "/pods",
    "/service",
    "/services",
    "/app",
    "/apps",
    "/application",
    "/applications",
    "/plugin",
    "/plugins",
    "/extension",
    "/extensions",
    "/addon",
    "/addons",
    "/integration",
    "/integrations",
    "/connector",
    "/connectors",
    "/channel",
    "/channels",
    "/room",
    "/rooms",
    "/call",
    "/calls",
    "/meeting",
    "/meetings",
    "/calendar",
    "/booking",
    "/bookings",
    "/reservation",
    "/reservations",
    "/slot",
    "/slots",
    "/availability",
    "/location",
    "/locations",
    "/address",
    "/addresses",
    "/place",
    "/places",
    "/store",
    "/stores",
    "/shop",
    "/shops",
    "/vendor",
    "/vendors",
    "/merchant",
    "/merchants",
    "/seller",
    "/sellers",
    "/buyer",
    "/buyers",
    "/listing",
    "/listings",
    "/inventory",
    "/stock",
    "/sku",
    "/skus",
    "/variant",
    "/variants",
    "/option",
    "/options",
    "/attribute",
    "/attributes",
    "/spec",
    "/specs",
    "/feature",
    "/features",
    "/flag",
    "/flags",
    "/config",
    "/configs",
    "/env",
    "/theme",
    "/themes",
    "/template",
    "/templates",
    "/layout",
    "/layouts",
    "/widget",
    "/widgets",
    "/component",
    "/components",
    "/form",
    "/forms",
    "/submit",
    "/survey",
    "/surveys",
    "/poll",
    "/polls",
    "/vote",
    "/votes",
)

SYRINGE_MINI = r"""
  ___
 |###|
 |###|  sqlmap
 |___|
"""


def explain_signal(reason: str, method: str, params: List[str]) -> str:
    """Human-readable rationale for markdown / TUI detail."""
    if reason.startswith("query-params"):
        return (
            f"GET request exposes query parameters ({', '.join(params) or 'unknown'}). "
            "Classic injection surface for sqlmap `-u` with default testing."
        )
    if reason == "dynamic-endpoint":
        return (
            "Path looks dynamic (numeric/UUID segment or known API pattern). "
            "May still accept injected query or POST bodies on follow-up."
        )
    if reason.startswith("post-form"):
        return (
            f"HTML form POST with fields ({', '.join(params) or 'unknown'}). "
            "Use sqlmap `--data` with the encoded body below."
        )
    if reason.startswith("get-form"):
        return (
            f"Form submits via GET; parameters merged into URL ({', '.join(params) or 'unknown'})."
        )
    return f"Signal: {reason} via {method}."


class PageExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: List[str] = []
        self.forms: List[Dict[str, object]] = []
        self._current_form: Optional[Dict[str, object]] = None

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs if k}
        t = tag.lower()
        if t == "a" and attr_map.get("href"):
            self.links.append(attr_map["href"].strip())
        elif t == "form":
            self._current_form = {
                "action": attr_map.get("action", "").strip(),
                "method": (attr_map.get("method", "GET") or "GET").upper(),
                "inputs": [],
            }
        elif t in ("input", "select", "textarea") and self._current_form is not None:
            name = attr_map.get("name", "").strip()
            if name:
                inputs_list = self._current_form["inputs"]
                if isinstance(inputs_list, list) and name not in inputs_list:
                    inputs_list.append(name)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "form" and self._current_form is not None:
            self.forms.append(self._current_form)
            self._current_form = None


@dataclass
class SignalTarget:
    url: str
    method: str
    params: List[str]
    post_data: str
    signal_reason: str
    status: str


class SQLMapScoutTUI:
    def __init__(
        self,
        start_url: str,
        max_depth: int = 2,
        max_pages: int = 80,
        concurrency: int = 6,
        timeout: float = 6.0,
        export_mode: str = "links-only",
        out_path: str = "sqlmap_targets.txt",
        export_formats: Optional[List[str]] = None,
    ) -> None:
        parsed = urlparse(start_url.strip())
        self.origin_host = (parsed.netloc or "").lower()
        self.origin_scheme = (parsed.scheme or "http").lower()
        self.start_url = self._normalize_url(start_url.strip())
        self.max_depth = max(0, max_depth)
        self.max_pages = max(1, max_pages)
        self.concurrency = max(1, concurrency)
        self.timeout = max(2.0, timeout)
        self.export_mode = export_mode
        self.out_path = out_path
        self.export_formats = export_formats or []

        self.visited: Set[str] = set()
        self.queued: Set[str] = {self.start_url}
        self.queue: deque[Tuple[str, int]] = deque([(self.start_url, 0)])
        self.signals: Dict[str, SignalTarget] = {}
        self.status_counts: Counter[str] = Counter()
        self.recent_log: List[Tuple[str, str, str]] = []
        self.crawled_count = 0
        self.filtered_noise_count = 0
        self.done_event = asyncio.Event()
        self.export_status = "Not exported"

    def _normalize_url(self, raw_url: str) -> str:
        p = urlparse(raw_url)
        pairs = sorted(parse_qsl(p.query, keep_blank_values=True))
        clean_q = urlencode(pairs)
        clean_path = p.path or "/"
        return urlunparse((p.scheme.lower(), p.netloc.lower(), clean_path, "", clean_q, ""))

    def _is_static_noise(self, url: str) -> bool:
        path_lower = urlparse(url).path.lower()
        return any(path_lower.endswith(ext) for ext in STATIC_EXTS)

    def _is_in_scope(self, url: str) -> bool:
        p = urlparse(url)
        if p.scheme.lower() not in ("http", "https"):
            return False
        if self.origin_host and p.netloc.lower() != self.origin_host:
            return False
        return not self._is_static_noise(url)

    def _fetch_page(self, url: str) -> Tuple[str, str]:
        req = Request(
            url,
            method="GET",
            headers={
                "User-Agent": "SQLMapScout/2.0 (@dntaskmehow)",
                "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
            },
        )
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                code = str(resp.status)
                ctype = resp.headers.get("Content-Type", "").lower()
                if any(
                    skip in ctype
                    for skip in ("image/", "audio/", "video/", "font/", "application/octet-stream")
                ):
                    return code, ""
                raw = resp.read(524288)
                return code, raw.decode("utf-8", errors="ignore")
        except HTTPError as exc:
            body = exc.read(65536).decode("utf-8", errors="ignore") if exc.fp else ""
            return str(exc.code), body
        except URLError:
            return "NET_ERR", ""
        except Exception:
            return "ERR", ""

    def _record_signal(
        self,
        target_url: str,
        method: str,
        params: List[str],
        post_data: str,
        reason: str,
        status: str,
    ) -> None:
        key = f"{method}:{target_url}:{post_data}"
        if key not in self.signals:
            self.signals[key] = SignalTarget(
                url=target_url,
                method=method,
                params=sorted(set(params)),
                post_data=post_data,
                signal_reason=reason,
                status=status,
            )

    def _process_page(self, url: str, depth: int) -> None:
        status, body = self._fetch_page(url)
        self.crawled_count += 1
        self.status_counts[status] += 1

        parsed = urlparse(url)
        q_keys = [k for k, _ in parse_qsl(parsed.query, keep_blank_values=True)]
        path_lower = parsed.path.lower()
        has_dynamic_path = any(h in path_lower for h in DYNAMIC_PATH_HINTS) or bool(
            re.search(r"/(?:[0-9]+|[a-f0-9-]{8,})(?:/|$)", path_lower)
        )

        if q_keys:
            self._record_signal(url, "GET", q_keys, "", f"query-params({','.join(q_keys[:4])})", status)
            self.recent_log.append((status, "SIGNAL", f"GET params on {url}"))
        elif has_dynamic_path and status.startswith("2"):
            self._record_signal(url, "GET", [], "", "dynamic-endpoint", status)
            self.recent_log.append((status, "SIGNAL", f"Dynamic path {url}"))
        else:
            self.filtered_noise_count += 1
            self.recent_log.append((status, "FILTERED", url))

        if not body or depth >= self.max_depth:
            return

        parser = PageExtractor()
        try:
            parser.feed(body)
        except Exception:
            return

        for href in parser.links:
            if len(self.visited) + len(self.queued) >= self.max_pages * 3:
                break
            joined = urljoin(url, href)
            norm = self._normalize_url(joined)
            if self._is_in_scope(norm) and norm not in self.visited and norm not in self.queued:
                self.queued.add(norm)
                self.queue.append((norm, depth + 1))

        for form in parser.forms:
            action_raw = str(form.get("action") or url)
            method = str(form.get("method") or "GET").upper()
            inputs_raw = form.get("inputs")
            input_names = [str(x) for x in inputs_raw] if isinstance(inputs_raw, list) else []
            if not input_names:
                continue
            form_url = self._normalize_url(urljoin(url, action_raw))
            if not self._is_in_scope(form_url):
                continue
            if method == "POST":
                encoded_body = urlencode({k: "1" for k in input_names})
                self._record_signal(
                    form_url,
                    "POST",
                    input_names,
                    encoded_body,
                    f"post-form({','.join(input_names[:4])})",
                    status,
                )
            else:
                existing_pairs = dict(parse_qsl(urlparse(form_url).query, keep_blank_values=True))
                for k in input_names:
                    existing_pairs.setdefault(k, "1")
                p = urlparse(form_url)
                get_target = urlunparse(
                    (p.scheme, p.netloc, p.path or "/", "", urlencode(existing_pairs), "")
                )
                self._record_signal(
                    get_target,
                    "GET",
                    list(existing_pairs.keys()),
                    "",
                    f"get-form({','.join(input_names[:4])})",
                    status,
                )

    async def run(self) -> None:
        loop = asyncio.get_running_loop()
        while self.queue and self.crawled_count < self.max_pages:
            batch: List[Tuple[str, int]] = []
            while (
                self.queue
                and len(batch) < self.concurrency
                and (self.crawled_count + len(batch)) < self.max_pages
            ):
                u, d = self.queue.popleft()
                if u in self.visited:
                    continue
                self.visited.add(u)
                batch.append((u, d))
            if not batch:
                break
            await asyncio.gather(
                *[loop.run_in_executor(None, self._process_page, u, d) for u, d in batch],
                return_exceptions=True,
            )
        self.done_event.set()

    def build_sqlmap_command(self, item: SignalTarget) -> str:
        cmd = f'sqlmap -u "{item.url}" --batch'
        if item.method == "POST" and item.post_data:
            cmd += f' --data="{item.post_data}"'
        if item.params:
            cmd += f' -p "{",".join(item.params)}"'
        return cmd

    def _resolve_export_paths(self) -> List[Tuple[str, Path]]:
        """Derive output paths from -o suffix and --formats."""
        base = Path(self.out_path)
        if self.export_formats:
            stems = [f.lower().replace("markdown", "md") for f in self.export_formats]
            name = base.stem if base.suffix else (base.name or "sqlmap_targets")
            parent = base.parent if str(base.parent) not in ("", ".") else Path(".")
            return [(fmt, parent / f"{name}.{self._ext(fmt)}") for fmt in stems]
        suffix = base.suffix.lower()
        if suffix == ".json":
            return [("json", base)]
        if suffix in (".md", ".markdown"):
            return [("md", base)]
        if not base.suffix:
            return [("txt", base.with_suffix(".txt"))]
        return [("txt", base)]

    @staticmethod
    def _ext(fmt: str) -> str:
        if fmt in ("md", "markdown"):
            return "md"
        if fmt == "json":
            return "json"
        return "txt"

    def _write_txt(self, path: Path, items: List[SignalTarget]) -> None:
        lines: List[str] = []
        for it in items:
            if self.export_mode == "links-only":
                lines.append(it.url)
            else:
                lines.append(f"# {it.url} [{it.method} | {it.signal_reason}]")
                lines.append(explain_signal(it.signal_reason, it.method, it.params))
                lines.append(self.build_sqlmap_command(it))
                lines.append("")
        path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    def _write_json(self, path: Path, items: List[SignalTarget]) -> None:
        if self.export_mode == "links-only":
            data_obj: object = {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "mode": "links-only",
                "origin": f"{self.origin_scheme}://{self.origin_host}",
                "count": len(items),
                "links": [it.url for it in items],
            }
        else:
            data_obj = {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "mode": "with-commands",
                "origin": f"{self.origin_scheme}://{self.origin_host}",
                "count": len(items),
                "targets": [
                    {
                        **asdict(it),
                        "explanation": explain_signal(it.signal_reason, it.method, it.params),
                        "sqlmap_command": self.build_sqlmap_command(it),
                    }
                    for it in items
                ],
            }
        path.write_text(json.dumps(data_obj, indent=2), encoding="utf-8")

    def _write_markdown(self, path: Path, items: List[SignalTarget]) -> None:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        parts = [
            "# SQLMap Scout — signal report",
            "",
            f"- **Origin:** `{self.origin_scheme}://{self.origin_host}`",
            f"- **Generated:** {ts}",
            f"- **Signals:** {len(items)}",
            f"- **Export mode:** `{self.export_mode}`",
            f"- **Attribution:** @dntaskmehow",
            "",
            "Use only on systems you are authorized to test.",
            "",
            "---",
            "",
        ]
        for i, it in enumerate(items, 1):
            parts.append(f"## Target {i}: `{it.signal_reason}`")
            parts.append("")
            parts.append(f"| Field | Value |")
            parts.append(f"|-------|-------|")
            parts.append(f"| URL | `{it.url}` |")
            parts.append(f"| Method | **{it.method}** |")
            parts.append(f"| HTTP status | `{it.status}` |")
            parts.append(f"| Parameters | `{', '.join(it.params) if it.params else '—'}` |")
            if it.post_data:
                parts.append(f"| POST body (sample) | `{it.post_data}` |")
            parts.append("")
            parts.append("### Why this link")
            parts.append("")
            parts.append(explain_signal(it.signal_reason, it.method, it.params))
            parts.append("")
            if self.export_mode == "with-commands":
                parts.append("### Suggested sqlmap command")
                parts.append("")
                parts.append("```bash")
                parts.append(self.build_sqlmap_command(it))
                parts.append("```")
                parts.append("")
            parts.append("### Link combo")
            parts.append("")
            parts.append(
                f"- Crawl entry: `{self.start_url}` → discovered via **{it.signal_reason}** on same host scope."
            )
            parts.append("")
        path.write_text("\n".join(parts), encoding="utf-8")

    def export_findings(self) -> str:
        items = list(self.signals.values())
        paths = self._resolve_export_paths()
        written: List[str] = []
        for fmt, path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            if fmt == "json":
                self._write_json(path, items)
            elif fmt in ("md", "markdown"):
                self._write_markdown(path, items)
            else:
                self._write_txt(path, items)
            written.append(str(path))
        self.export_status = f"Exported ({self.export_mode}) → {', '.join(written)}"
        return self.export_status

    def render(self) -> Layout:
        layout = Layout()
        layout.split_column(
            Layout(name="top", size=5),
            Layout(name="body"),
            Layout(name="bottom", size=3),
        )
        layout["body"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="right", ratio=2),
        )
        layout["left"].split_column(
            Layout(name="stats", size=13),
            Layout(name="codes", size=8),
            Layout(name="feed"),
        )

        hdr_grid = Table.grid(expand=True)
        hdr_grid.add_column(justify="left", ratio=2)
        hdr_grid.add_column(justify="right", ratio=1)

        exp_style = C_OK if "Exported" in self.export_status else C_GOLD
        left_hdr = Text.assemble(
            (" ╭─╮\n", "#FF1744"),
            ("  💉 ", "bold #FF1744"),
            ("S Q L M A P   S C O U T", "bold #F8FAFC"),
            ("  ", ""),
            ("v2.0", "bold #38BDF8"),
            (" · ", "#334155"),
            ("@dntaskmehow", "bold #34D399"),
            ("\n ╰─╯ ", "#FF1744"),
            ("EXPORT // ", "bold #64748B"),
            (self.export_status, exp_style),
        )

        right_hdr = Text.assemble(
            ("CRAWLED // ", "bold #64748B"),
            (f"{self.crawled_count}/{self.max_pages}", "bold #F8FAFC"),
            ("\nSIGNALS // ", "bold #64748B"),
            (f"{len(self.signals)} HITS", "bold #34D399"),
            (" · ", "#334155"),
            (f"{self.filtered_noise_count} NOISE", "#64748B"),
            ("\nMODE // ", "bold #64748B"),
            (self.export_mode.upper(), "bold #FBBF24"),
        )

        hdr_grid.add_row(left_hdr, right_hdr)
        layout["top"].update(
            Panel(hdr_grid, border_style="#FF1744", style=C_PANEL, box=box.ROUNDED, padding=(0, 1))
        )

        stat_tbl = Table.grid(padding=(0, 1))
        stat_tbl.add_column(style=C_GOLD)
        stat_tbl.add_column(style=C_ACCENT)
        stat_tbl.add_row("Origin", f"{self.origin_scheme}://{self.origin_host}")
        stat_tbl.add_row("Queue", str(len(self.queue)))
        stat_tbl.add_row("Signals", str(len(self.signals)))
        stat_tbl.add_row("Filtered", str(self.filtered_noise_count))
        stat_tbl.add_row("Export", self.export_mode)
        stat_tbl.add_row("Output", self.out_path)
        fmts = ",".join(self.export_formats) if self.export_formats else "(auto)"
        stat_tbl.add_row("Formats", fmts)
        layout["stats"].update(Panel(stat_tbl, border_style=C_BORDER, title="[bold #FFB000]TELEMETRY[/]", box=box.ROUNDED))

        code_tbl = Table(box=box.SIMPLE_HEAVY, expand=True, border_style=C_BORDER, header_style=C_GOLD)
        code_tbl.add_column("STATUS", style=C_GOLD)
        code_tbl.add_column("COUNT", justify="right", style=C_OK, width=7)
        for k, v in sorted(self.status_counts.items()):
            code_tbl.add_row(k, str(v))
        if not self.status_counts:
            code_tbl.add_row("INIT", "0")
        layout["codes"].update(Panel(code_tbl, border_style="#8B0000", title="[bold #E4002B]HTTP STATUS[/]"))

        feed = Table(box=None, expand=True, show_header=False, padding=(0, 1))
        feed.add_column(style=C_DIM, width=6)
        feed.add_column(style=C_PRIMARY, width=8)
        feed.add_column(style="#CBD5E1", no_wrap=True, overflow="ellipsis")
        for status, kind, msg in self.recent_log[-14:]:
            kind_style = C_OK if kind == "SIGNAL" else C_DIM
            feed.add_row(status, Text(kind, style=kind_style), msg[:72])
        if not self.recent_log:
            feed.add_row("-", "WAIT", "Crawling...")
        layout["feed"].update(Panel(feed, border_style=C_BORDER, title="[bold white]LIVE FEED[/]", box=box.ROUNDED))

        sig_tbl = Table(box=box.ROUNDED, expand=True, border_style=C_OK, header_style=C_GOLD)
        sig_tbl.add_column("METH", style=C_PRIMARY, width=5, no_wrap=True)
        sig_tbl.add_column("CODE", style=C_GOLD, width=4, no_wrap=True)
        sig_tbl.add_column("SIGNAL", style=C_OK, width=15, no_wrap=True, overflow="ellipsis")
        sig_tbl.add_column("PARAMS", style="bold #38BDF8", width=12, no_wrap=True, overflow="ellipsis")
        sig_tbl.add_column("TARGET URL", style="#F8FAFC", no_wrap=True, overflow="ellipsis")

        signal_rows = list(self.signals.values())[-20:]
        for item in signal_rows:
            sig_tbl.add_row(
                item.method,
                item.status,
                item.signal_reason[:22],
                ",".join(item.params[:3])[:14] or "—",
                item.url[:80],
            )
        if not signal_rows:
            sig_tbl.add_row("-", "-", "Scanning…", "—", self.start_url[:80])

        layout["right"].update(
            Panel(sig_tbl, border_style=C_OK, title="[bold #00C853]◎ VERIFIED SIGNAL LINKS ◎[/]", box=box.ROUNDED)
        )

        if self.done_event.is_set():
            foot = (
                "[#00C853]Crawl complete.[/#00C853] Press [bold]Enter[/bold] to export (txt/json/md) & exit, "
                "or Ctrl+C to quit without exporting."
            )
        else:
            foot = (
                "[bold #FBBF24]◈ Crawling[/] [#94A3B8] parameterized & dynamic targets… "
                "[dim]Ctrl+C stop[/dim]"
            )
        layout["bottom"].update(Panel(Text.from_markup(foot), border_style=C_BORDER, title="[bold #E4002B]STATUS[/]"))
        return layout


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="SQLMap Scout — signal-only crawler TUI (@dntaskmehow)")
    parser.add_argument("-u", "--url", required=True, help="Starting target URL")
    parser.add_argument("--max-depth", type=int, default=2, help="Crawl link depth (default: 2)")
    parser.add_argument("--max-pages", type=int, default=80, help="Maximum pages to crawl (default: 80)")
    parser.add_argument("-c", "--concurrency", type=int, default=6, help="Concurrent workers (default: 6)")
    parser.add_argument("-t", "--timeout", type=float, default=6.0, help="Request timeout in seconds")
    export_group = parser.add_mutually_exclusive_group()
    export_group.add_argument("--links-only", action="store_true", help="Export only signal URLs")
    export_group.add_argument(
        "--with-commands",
        action="store_true",
        help="Export sqlmap commands + explanations",
    )
    parser.add_argument(
        "-o",
        "--out",
        default="sqlmap_targets.txt",
        help="Output path (.txt, .json, .md) or basename with --formats",
    )
    parser.add_argument(
        "--formats",
        default="",
        help="Comma list: txt,json,md (writes multiple files; uses -o as basename if no extension)",
    )
    parser.add_argument(
        "--export-all",
        action="store_true",
        help="Shorthand for --formats txt,json,md",
    )
    parser.add_argument(
        "--auto-export",
        action="store_true",
        help="Export when crawl finishes without waiting for Enter",
    )
    return parser.parse_args()


async def wait_for_export(
    done_event: asyncio.Event,
    scout: SQLMapScoutTUI,
    auto_export: bool,
) -> None:
    await done_event.wait()
    if auto_export:
        scout.export_findings()
        return
    loop = asyncio.get_running_loop()
    if sys.stdin and sys.stdin.isatty():
        await loop.run_in_executor(None, sys.stdin.readline)
        scout.export_findings()
    else:
        await asyncio.Event().wait()


async def main_async() -> None:
    args = parse_args()
    mode = "with-commands" if args.with_commands else "links-only"
    formats: List[str] = []
    if args.export_all:
        formats = ["txt", "json", "md"]
    elif args.formats:
        formats = [x.strip().lower() for x in args.formats.split(",") if x.strip()]

    scout = SQLMapScoutTUI(
        start_url=args.url,
        max_depth=args.max_depth,
        max_pages=args.max_pages,
        concurrency=args.concurrency,
        timeout=args.timeout,
        export_mode=mode,
        out_path=args.out,
        export_formats=formats or None,
    )

    console = Console()
    crawl_task = asyncio.create_task(scout.run())
    export_task = asyncio.create_task(wait_for_export(scout.done_event, scout, args.auto_export))

    try:
        with Live(scout.render(), console=console, refresh_per_second=10, screen=True) as live:
            while not export_task.done():
                live.update(scout.render())
                await asyncio.sleep(0.1)
            live.update(scout.render())
            await asyncio.sleep(0.4)
    except KeyboardInterrupt:
        pass
    finally:
        crawl_task.cancel()
        export_task.cancel()
        await asyncio.gather(crawl_task, export_task, return_exceptions=True)


def main() -> int:
    asyncio.run(main_async())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
