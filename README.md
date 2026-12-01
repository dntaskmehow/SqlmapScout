<div align="center">
  <h1>💉 SQLMap Scout</h1>
  <h3>Candidate URL and form-input discovery for authorized security assessments</h3>
  <p><strong>A terminal-first Python crawler with a SQLMap-inspired Rich dashboard.</strong></p>

  [Quick start](#-quick-start) · [What’s new](#-whats-new-in-v210) · [How it works](#-how-it-works) · [CLI reference](#-cli-reference) · [Outputs](#-outputs) · [Safety](#-authorization-and-safe-use)

  [![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
  [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat)](LICENSE)
  [![GitHub issues](https://img.shields.io/github/issues/dntaskmehow/SqlmapScout?style=flat)](https://github.com/dntaskmehow/SqlmapScout/issues)
</div>

---

> **🆕 SQLMap Scout v2.1.0:** Multi-format exports now include TXT, JSON, and Markdown, with `--formats` and `--export-all` shortcuts. The dashboard is corrected to report v2.1.0, richer signal tables now include HTTP status and parameter details, and export handling has been expanded for Markdown reports, basename output, and unattended runs.

> **MIT License:** SQLMap Scout is distributed under the [MIT License](LICENSE). It is provided **“as is,” without warranty of any kind**. Use it only on systems you own or are explicitly authorized to assess.

## What is SQLMap Scout?

SQLMap Scout is a same-origin web crawler that identifies likely SQL-injection review targets. It collects URLs with query parameters, dynamic-looking paths, and named HTML form fields, then presents live crawl progress in a Rich terminal interface.

It can export candidate links or generated SQLMap command suggestions as text, JSON, or Markdown. SQLMap Scout **does not execute SQLMap**, submit form requests, authenticate with credentials, or verify exploitable vulnerabilities.

⭐ If SQLMap Scout is useful to you, please star and fork the repository. Use GitHub’s **Watch** control to follow updates.

> **Authorized use only:** Crawling sends real HTTP requests to the supplied origin. Confirm written authorization, target scope, request limits, and testing windows before use.

## Contents

- [What’s new in v2.1.0](#-whats-new-in-v210)
- [Highlights](#-highlights)
- [Preview](#-preview)
- [Requirements and installation](#-requirements-and-installation)
- [Quick start](#-quick-start)
- [How it works](#-how-it-works)
- [CLI reference](#-cli-reference)
- [Output modes](#-output-modes)
- [Outputs](#-outputs)
- [Troubleshooting](#-troubleshooting)
- [Authorization and safe use](#-authorization-and-safe-use)
- [Bug reports and contributions](#-bug-reports-and-contributions)
- [Project layout](#-project-layout)
- [License and disclaimer](#-license-and-disclaimer)

## 🆕 What’s new in v2.1.0

| Update | What it provides |
|---|---|
| Versioned release update | SQLMap Scout identifies itself consistently as v2.1.0 in the TUI and HTTP request attribution. |
| Multi-format export | Write TXT, JSON, and Markdown reports from one run. |
| `--formats` | Select a comma-separated export list such as `txt,json,md`. |
| `--export-all` | Convenience shortcut for TXT, JSON, and Markdown output. |
| Markdown signal reports | Generates structured target tables, explanations, POST data samples, and suggested SQLMap commands. |
| Expanded export naming | An `-o` basename produces one file per selected format when `--formats` or `--export-all` is used. |
| Improved TUI telemetry | Live panels show the crawl count, signal count, filtered count, mode, output path, export formats, HTTP status counts, and recent activity. |
| Dynamic endpoint coverage | Recognizes numeric/UUID segments and a broad set of API, application, and routing path patterns. |
| Static and noise filtering | Filters a large set of assets, archives, source files, media, document, framework, and template extensions. |
| Form discovery | Identifies named fields for GET and POST forms without submitting the form. |
| Unattended export | `--auto-export` writes findings immediately after the crawl finishes. |

Implementation status: v2.1.0 is a signal-discovery release, not an active SQLMap runner. Candidates remain heuristic and require manual validation.

## ✨ Highlights

- **Same-origin crawling:** Refuses out-of-origin hosts and unsupported URL schemes.
- **Configurable crawl limits:** Control depth, page count, concurrency, and timeout.
- **Query-string discovery:** Records named GET parameters and dynamic-looking endpoints.
- **Form discovery:** Inspects named HTML inputs and captures POST sample bodies without submitting requests.
- **Live Rich TUI:** Shows telemetry, status counts, live feed activity, and verified signal targets.
- **Multiple export modes:** Choose links only or detailed command suggestions.
- **Multiple formats:** Export text, JSON, Markdown, or all three formats together.
- **Atomic signal deduplication:** Records targets by method, URL, and POST body.
- **Static-noise filtering:** Keeps crawls focused on likely application surfaces.

## 🖥️ Preview

The current interface uses a dark SQLMap-inspired palette with red, cyan, amber, green, and gray status panels.

<table>
  <tr>
    <td align="center"><strong>SQLMap Scout Rich TUI</strong></td>
  </tr>
  <tr>
    <td><img src="https://github.com/user-attachments/assets/258c9fb2-dd62-40cb-9b41-f8a0d2d75eef" alt="SQLMap Scout v2.1.0 Rich terminal interface showing telemetry, HTTP statuses, live feed, and verified signal links" width="100%"></td>
  </tr>
</table>

## 📋 Requirements and installation

### Requirements

- Python 3.9 or newer.
- [`rich`](https://pypi.org/project/rich/) for the terminal dashboard.
- Network access to the authorized origin and pages you intend to crawl.

### Install from GitHub

```bash
git clone https://github.com/dntaskmehow/SqlmapScout.git
cd SqlmapScout
python3 -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install rich
```

Verify the CLI:

```bash
python sqlmap_scout.py --help
```

On Windows, use `python sqlmap_scout.py ...` if `python3` is not available.

## 🚀 Quick start

Start with a local lab or an origin covered by explicit written authorization. Replace the example URL below with an in-scope target.

```bash
python sqlmap_scout.py \
  --url http://127.0.0.1:8000 \
  --max-depth 2 \
  --max-pages 80 \
  --concurrency 6 \
  --auto-export
```

By default, the output is `sqlmap_targets.txt` in links-only mode.

### Export suggestions interactively

```bash
python sqlmap_scout.py --url http://127.0.0.1:8000 --with-commands
```

After the crawl finishes, press Enter to export or Ctrl+C to leave without exporting.

### Export to multiple formats

```bash
python sqlmap_scout.py \
  --url http://127.0.0.1:8000 \
  --with-commands \
  --out findings \
  --formats txt,json,md \
  --auto-export
```

This produces `findings.txt`, `findings.json`, and `findings.md`.

### Export everything

```bash
python sqlmap_scout.py \
  --url http://127.0.0.1:8000 \
  --export-all \
  --out ./results/sqlmap_targets \
  --auto-export
```

## 🧭 How it works

### Crawl flow

```mermaid
flowchart TD
    A[Operator supplies an authorized origin] --> B[Normalize and validate the starting URL]
    B --> C[Queue the start page]
    C --> D[Fetch pages concurrently]
    D --> E[Check HTTP status and content type]
    E --> F[Filter static assets and out-of-origin links]
    F --> G{Candidate signal?}
    G -- Query parameters --> H[Record GET signal]
    G -- Dynamic path --> H
    G -- HTML form --> I[Record GET or POST form signal]
    G -- Ordinary page --> J[Increment noise count]
    H --> K[Deduplicate method URL and POST body]
    I --> K
    K --> L[Update Rich dashboard]
    J --> L
    L --> M{More pages and depth available?}
    M -- Yes --> D
    M -- No --> N[Wait for Enter or auto-export]
    N --> O[Write TXT JSON and/or Markdown]
```

### Detection stages

| Stage | Behavior |
|---|---|
| Scope check | Keeps HTTP/HTTPS URLs on the origin host. |
| Static filtering | Skips extensions associated with assets, archives, source files, documents, media, templates, and framework resources. |
| Query discovery | Records named query-string parameters from the URL. |
| Dynamic path discovery | Flags numeric/UUID path segments or known application/API path hints. |
| HTML form discovery | Reads named `input`, `select`, and `textarea` fields. Form submissions are not performed. |
| Signal deduplication | Uses method, target URL, and POST body as the key. |
| Export generation | Generates links-only or command-oriented findings, plus explanations. |

Candidate signals are heuristic. A match does not prove SQL injection or even that an endpoint is worth testing.

## 🧰 CLI reference

Run `python sqlmap_scout.py --help` for parser-generated usage.

| Option | Description |
|---|---|
| `-u`, `--url URL` | Starting HTTP or HTTPS URL. Required. |
| `--max-depth N` | Maximum link depth. Default: `2`. |
| `--max-pages N` | Maximum crawled pages. Default: `80`. |
| `-c`, `--concurrency N` | Concurrent page workers. Default: `6`. |
| `-t`, `--timeout SECONDS` | Request timeout. Default: `6`. |
| `--links-only` | Export only candidate URLs. This is the default. |
| `--with-commands` | Export target details and generated SQLMap command suggestions. |
| `-o`, `--out PATH` | Output path or basename. TXT/JSON/Markdown suffix selection applies. Default: `sqlmap_targets.txt`. |
| `--formats txt,json,md` | Write selected formats. With a no-extension `-o` basename, multiple files are written. |
| `--export-all` | Shorthand for `--formats txt,json,md`. |
| `--auto-export` | Export automatically after crawling, without waiting for Enter. |
| `-h`, `--help` | Show CLI help. |

### Usage examples

```bash
# Conservative local crawl
python sqlmap_scout.py -u http://127.0.0.1:8000 --max-depth 1 --max-pages 40

# Detailed command suggestions in JSON
python sqlmap_scout.py -u https://AUTHORIZED_HOST/ --with-commands -o findings.json

# Markdown report
python sqlmap_scout.py -u https://AUTHORIZED_HOST/ -o findings.md

# Three formats with a shared basename
python sqlmap_scout.py -u https://AUTHORIZED_HOST/ --export-all -o ./reports/targets --auto-export
```

Depth, page count, concurrency, and timeout are operational limits, not authorization controls. Keep every request within the permission granted for the target.

## 📤 Output modes

### Links only

- Text output lists one URL per line.
- JSON output provides a `links` array, with origin, count, mode, and generation timestamp.
- Markdown output is a structured target report.

### With commands

- Text output includes each URL, signal reason, explanation, and suggested SQLMap command.
- JSON output includes target details, HTTP status, parameters, POST sample data, explanation, and command suggestion.
- Markdown output includes a target table and individual command blocks.

Generated SQLMap commands are suggestions only. SQLMap Scout never runs them. Review scope, flags, authentication needs, and target behavior before using any command independently.

## 📁 Outputs

| Artifact | Contents |
|---|---|
| `sqlmap_targets.txt` | Default links-only text export unless `-o` selects another path. |
| `*.json` | Structured report in links-only or with-commands mode. |
| `*.md` | Human-readable Markdown signal report. |
| `*.txt` | Text signal export; format depends on `--links-only` or `--with-commands`. |
| TUI only | Live crawl state is held in memory unless export is requested. |

When `--formats` or `--export-all` is used with a basename such as `-o findings`, the output directory is created if needed and format-specific files are written alongside it.

Protect exported URLs and POST samples. Reports may expose application structure, parameter names, internal paths, or other assessment-sensitive information.

## 🛠️ Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| `-u/--url` is required | No starting URL was supplied. | Add `-u` or `--url` with an authorized HTTP/HTTPS origin. |
| Missing `rich` module | Dependencies are not installed in the active Python environment. | Activate `.venv` and run `python -m pip install rich`. |
| No signals are shown | Pages have no supported parameters/forms, dynamic paths are not recognized, or HTTP requests failed. | Review the live feed/status counts and target responses. |
| A page is not crawled | It is out of scope, a static asset, filtered by depth/page limits, or was already visited. | Confirm same-host scope and crawl settings. |
| TUI does not render correctly | Terminal dimensions or terminal capability may not support Rich live rendering. | Resize the terminal or run in a compatible terminal. |
| JSON export is wrong format | `-o` suffix determines auto format unless `--formats` is used. | Use `-o findings.json`, `-o findings.md`, or `--formats`. |
| Multiple export files are not created | `--formats` or `--export-all` is missing. | Supply `--formats txt,json,md` or `--export-all`. |
| Export waits for Enter | Interactive export is enabled by default. | Use `--auto-export` for unattended export. |
| Network or timeout errors | Host is unreachable, TLS/DNS failed, or timeout is too low. | Verify connectivity and target scope; adjust timeout conservatively. |

When reporting a bug, include OS, Python version, command with sensitive values redacted, expected behavior, actual behavior, and sanitized terminal output.

## 🔐 Authorization and safe use

1. Crawl only systems you own or assess under explicit written authorization.
2. Confirm the exact hosts, paths, protocols, rate limits, and testing window.
3. Keep same-origin scope enabled and use conservative concurrency/timeouts.
4. Do not submit forms, execute generated commands, or authenticate unless separately authorized.
5. Stop if the target behaves unexpectedly or the approved scope becomes uncertain.
6. Restrict access to exported findings and reported target details.

**Disclaimer:** SQLMap Scout is provided for lawful, authorized security assessment and educational use. The author and contributors are not responsible for misuse or for activity against targets without authorization.

## 🤝 Bug reports and contributions

- **Maintenance & bug reports:** Some things are updated regularly. Please report bugs or suggestions by [opening a GitHub issue](https://github.com/dntaskmehow/SqlmapScout/issues/new).
- **Updates:** Use GitHub’s **Watch** control and revisit this README for new behavior.
- **Support:** If SQLMap Scout helps you, leave a ⭐ and consider forking it.
- **Contributions:** Focused fixes, documentation, and safe tests are welcome. Open a pull request with concise validation notes. Do not commit credentials or private target data.

## 🗂️ Project layout

```text
SqlmapScout/
├── README.md             # Project landing page and usage guide
├── LICENSE               # MIT License
└── sqlmap_scout.py       # CLI, crawler, TUI, signal export, and rendering
```

## 📄 License and disclaimer

Copyright © 2026 dntaskmehow. SQLMap Scout is distributed under the [MIT License](LICENSE). The license permits use, copying, modification, merging, publication, distribution, sublicensing, and sale subject to its terms.

Use SQLMap Scout only on systems you own or are explicitly authorized to assess. The maintainer is not responsible for unauthorized use, target damage, or consequences arising from use of the software.
