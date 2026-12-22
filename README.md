<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-light.png" />
    <img alt="mcpslim — Cut Noisy MCP Tool Payloads Up to 94.8%" src="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-light.png" width="100%" />
  </picture>
</p>

# mcpslim

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-38BDF8.svg)](#quick-start)
[![Zero API Key](https://img.shields.io/badge/API_Key-Not_Required_(100%25_Free)-2EA043.svg)](#real-measured-benchmarks)
[![CI](https://github.com/open-data-benchmarks/mcpslim/actions/workflows/ci.yml/badge.svg)](https://github.com/open-data-benchmarks/mcpslim/actions/workflows/ci.yml)

**English** · [中文](./README.zh-CN.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md) · [Español](./README.es.md) · [Agent Skills (3 skills)](./skills/mcpslim/SKILL.md)

<!-- exclusive-sponsor-banner -->
> **Exclusive Sponsor — [EveryInfra](https://everyinfra.com/app?ref=d2-mag-mcpslim-b1&ui_locales=en)**
> `mcpslim` is **100% free & MIT licensed** for wrapping any stdio or HTTP MCP server.
> Building AI agents that need clean, structured social, search & e-commerce JSON without bloated HTML? **EveryInfra** gives you **145 platforms / 1,274 data capabilities & 17 AI search tools** behind one REST API & Hosted MCP from **`$0.56 / 1K`** (`$0/mo` subscription, per-key caps & transparent pay-as-you-go). **[Get Free API Key (`/app`) →](https://everyinfra.com/app?ref=d2-mag-mcpslim-b1&ui_locales=en)**

**Stop burning 20,000 context tokens on a single MCP tool call.** `mcpslim` is a **zero-dependency transparent proxy wrapper** for ANY stdio or Streamable HTTP MCP server that automatically compresses `tools/list` schemas and slims `tools/call` JSON responses — saving **70%–90%+ context tokens** in Claude Code, Cursor, and Codex with zero server code changes.

> **Why schema & payload slimming matters (`arXiv:2602.14878v3`):** Empirical analysis of production MCP servers found **`97.1%`** of tool descriptions contain description smells, and blindly bloating tool documentation increases agent reasoning steps by **`+67.46%`** with **`16.67%`** task regressions. Keeping `tools/list` crisp and `tools/call` payloads lean directly improves both speed and accuracy.

<p align="center">
  <img src="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/hero-demo.gif" alt="mcpslim benchmark demo" width="820" />
</p>


<!-- meka-ux-1click -->
### 1-Click MCP Install & Instant Preview

<p>
  <a href="https://cursor.com/en/install-mcp?name=mcpslim&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJtY3BzbGltLXByb3h5IiwiLS0iLCJucHgiLCIteSIsIkBtb2RlbGNvbnRleHRwcm90b2NvbC9zZXJ2ZXItZXZlcnl0aGluZyJdfQ=="><img src="https://img.shields.io/badge/Install%20MCP-Cursor-000000?style=for-the-badge&logo=cursor&logoColor=white" alt="Install in Cursor"></a>
  <a href="https://vscode.dev/redirect/mcp/install?name=mcpslim&config=%7B%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22mcpslim-proxy%22%2C%22--%22%2C%22npx%22%2C%22-y%22%2C%22%40modelcontextprotocol/server-everything%22%5D%7D"><img src="https://img.shields.io/badge/Install%20MCP-VS%20Code-007ACC?style=for-the-badge&logo=visualstudiocode&logoColor=white" alt="Install in VS Code"></a>
  <a href="https://everyinfra.com/app?ref=d2-mag-mcpslim-b1&ui_locales=en"><img src="https://img.shields.io/badge/Cloud%20Scale%20(139%20Platforms)-%240%2Fmo%20Key-2EA043?style=for-the-badge" alt="Get Pay-as-You-Go Key"></a>
</p>

```text
$ uvx mcpslim-proxy slim bloated_tool_response.json
{"items":[{"id":"1","title":"Compact JSON"}],"_trimmed_pct":84.2}
```
<!-- /meka-ux-1click -->

## Why Developers Hit Context Limits Before Their First Prompt

| Real-World MCP Setup | Startup / Single-Call Token Tax | Source / Measured Context |
|---|---:|---|
| **`firecrawl-mcp` `3.46.0`** (on startup) | **`27,317` tok** | Consumed immediately on connect before prompt #1 |
| **GitHub MCP (`93` tools)** vs `gh` CLI (`~200` tok) | **`55,000` tok (`275×`)** | Community audit (`r/AI_Agents` / HN `47208398`) |
| **4 stacked MCP servers** | **`150,000+` tok** | Leaves almost zero working room in a 200K window |
| **Oqoqo 600-trial benchmark** (`CLI + SKILL.md`) | **`+6.7pp` pass / `-15.1%` time** | Claude Code rises `83.3% → 90.0%` with lean tool surfaces |

`mcpslim` gives you the best of both worlds: keep your existing MCP servers, compress `tools/list` (`-54.6%`) and `tools/call` (`-70% to -94.8%`) transparently, or pair slim `<=5`-tool MCPs with `CLI + SKILL.md` ([lean MCP & CLI experiment notes](https://everyinfra.com/app?ref=r1-i4-mcp-slim-g&ui_locales=en)).

## Real Measured Benchmarks (`npx -y mcpslim bench`)

| Benchmark Workload | Raw MCP Output | After `mcpslim` | Token Reduction |
|---|---:|---:|---:|
| GitHub MCP `list_repos` (30 repos) | `26,322` tok | `1,380` tok | **`-94.8%`** |
| Verbose `tools/list` (25 tool schemas) | `6,944` tok | `3,153` tok | **`-54.6%`** |
| Support/Linear MCP `list_tickets` (40 items) | `25,180` tok | `1,433` tok | **`-94.3%`** |

## Quick Start (Drop-In Wrapper in 10 Seconds)

Prefix **any** existing MCP server command with `uvx mcpslim-proxy --` (PyPI) or `npx -y github:open-data-benchmarks/mcpslim --` (Node.js):

```json
{
  "mcpServers": {
    "github": {
      "command": "uvx",
      "args": ["mcpslim-proxy", "--", "npx", "-y", "@modelcontextprotocol/server-github"]
    }
  }
}
```

Or run the Node.js proxy (supports remote Streamable HTTP MCP, `--max-items`, `--stats`, and `bench`):

```bash
# Run measured benchmark suite locally
npx -y github:open-data-benchmarks/mcpslim bench

# Wrap remote Streamable HTTP MCP
npx -y github:open-data-benchmarks/mcpslim --url https://your-mcp-server.example.com/mcp --stats

# Wrap any Python or Node stdio MCP via PyPI uvx
uvx mcpslim-proxy -- python -m your_mcp_server

# Pipe any bloated JSON file
cat github_response.json | uvx mcpslim-proxy slim

# Install all 3 vertical Agent Skills (Claude Code / Cursor / Codex)
npx -y skills add open-data-benchmarks/mcpslim
```

## Zero-Install Remote MCP & Live Directory Badges

- **Hosted Streamable HTTP MCP (`11/11` Verified, `$0`):** `https://mcpslim.bestdataapi.com/mcp` ([MCP Checkup Live Report](https://mcpcheckup.com/check/bestdataapi/mcpslim))
- **Agent Skills Directory:** [skills.sh](https://skills.sh/open-data-benchmarks/mcpslim) · [Agensi Marketplace](https://www.agensi.io/skills/mcpslim-cut-mcp-context-token-usage-by-70-94) · [GitMCP](https://gitmcp.io/open-data-benchmarks/mcpslim)

## Try Asking Your AI Agent (Zero-Config Prompts)

- "Benchmark how many tokens my GitHub MCP list_repos response burns before and after mcpslim."
- "Wrap my local stdio MCP server with uvx mcpslim-proxy -- and show the tools/list schema reduction."
- "Slim this 25KB JSON tool response with mcpslim keeping only title, url, and status fields."

## Architecture

<p align="center">
  <img src="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/architecture.svg" alt="mcpslim architecture" width="880" />
</p>

## Security & License

See [SECURITY.md](./SECURITY.md). Licensed under [MIT](./LICENSE).

<!-- d2-g1-benchmarks-2026-12-23:start -->
## Live Production Benchmarks & Guides (2026)

Verified against EveryInfra's live catalog (**145 platforms · 1,274 data capabilities · 17 AI search tools**, pay-as-you-go USD from `$0.56/1K`, `$0/mo` subscription — [open `/app`](https://everyinfra.com/app?ref=d2-mag-mcpslim-b1&ui_locales=en)):

- [Claude Code MCP Context Bloat: mcpslim vs. 10-Tool MCP Benchmark](https://everyinfra.com/en/blog/claude-code-mcp-context-bloat-mcpslim-vs-10-tool-mcp?ref=d2-mag-mcpslim-b1)
- [Python AI Visibility Dashboard Across 6 Engines](https://everyinfra.com/en/blog/python-ai-visibility-dashboard-6-engines?ref=d2-mag-mcpslim-b1)
<!-- d2-g1-benchmarks-2026-12-23:end -->

<!-- mcp-name: io.github.open-data-benchmarks/mcpslim -->
