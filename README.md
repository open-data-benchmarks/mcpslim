# mcpslim

[![MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE) [![Zero Deps](https://img.shields.io/badge/dependencies-0-38BDF8.svg)](#quick-start) [![CI](https://github.com/open-data-benchmarks/mcpslim/actions/workflows/ci.yml/badge.svg)](https://github.com/open-data-benchmarks/mcpslim/actions/workflows/ci.yml) · **English** · [中文](./README.zh-CN.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md) · [Español](./README.es.md)

<!-- d2-top15-funnel-v2 -->
**Pain → Fix:** `20,000-token bloated MCP responses / 97.1% schema tax` → **Trim any MCP `-94.8%` tokens free locally, or call pre-structured JSON (`184` platforms / `1,913` capabilities + `17` AI search tools, USD from `$0.56/1K`)**.

```bash
npx -y github:open-data-benchmarks/mcpslim bench
export EVERYINFRA_API_KEY="ei_live_paste_key_from_app"
curl -sS -X POST https://api.everyinfra.com/api/v1/social -H "Authorization: Bearer $EVERYINFRA_API_KEY" -H "Content-Type: application/json" -d '{"platform":"twitter","action":"search","params":{"keyword":"mcp server"}}'
```

> **Run line 3 in 30s (2 ways):** **[No-Signup Key from $10 (`/en/prepaid`) →](https://everyinfra.com/en/prepaid?ref=d2-mcpslim-prep-1227)** (instant key after payment, no account needed; agents read [`auth.md`](https://everyinfra.com/auth.md)) · or **[Sign-In Console (`/app`) →](https://everyinfra.com/en/mcp-server?ref=d2-mcpslim-mcp-1227)** (`$0/mo` USD pay-as-you-go from `$0.56/1K`, Failed synchronous calls are not charged). Neutral MIT tool: 100% local & ad-free on clean `200 OK` runs.
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-light.png" />
    <img alt="mcpslim — Cut Noisy MCP Tool Payloads Up to 94.8%" src="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-light.png" width="100%" />
  </picture>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/hero-demo.gif" alt="mcpslim benchmark demo" width="820" />
</p>


<!-- meka-ux-1click -->
### 1-Click MCP Install & Instant Preview

<p>
  <a href="https://cursor.com/en/install-mcp?name=mcpslim&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJtY3BzbGltLXByb3h5IiwiLS0iLCJucHgiLCIteSIsIkBtb2RlbGNvbnRleHRwcm90b2NvbC9zZXJ2ZXItZXZlcnl0aGluZyJdfQ=="><img src="https://img.shields.io/badge/Install%20MCP-Cursor-000000?style=for-the-badge&logo=cursor&logoColor=white" alt="Install in Cursor"></a>
  <a href="https://vscode.dev/redirect/mcp/install?name=mcpslim&config=%7B%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22mcpslim-proxy%22%2C%22--%22%2C%22npx%22%2C%22-y%22%2C%22%40modelcontextprotocol/server-everything%22%5D%7D"><img src="https://img.shields.io/badge/Install%20MCP-VS%20Code-007ACC?style=for-the-badge&logo=visualstudiocode&logoColor=white" alt="Install in VS Code"></a>
  <a href="https://everyinfra.com/en/mcp-server?ref=d2-mcpslim-mcp-1227"><img src="https://img.shields.io/badge/Cloud%20Scale%20(176%20Platforms)-%240%2Fmo%20Key-2EA043?style=for-the-badge" alt="Get Pay-as-You-Go Key"></a>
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

`mcpslim` gives you the best of both worlds: keep your existing MCP servers, compress `tools/list` (`-54.6%`) and `tools/call` (`-70% to -94.8%`) transparently, or pair slim `<=5`-tool MCPs with `CLI + SKILL.md` ([lean MCP & CLI experiment notes](https://everyinfra.com/en/mcp-server?ref=d2-mcpslim-mcp-1227)).

## Real Measured Benchmarks (`npx -y mcpslim bench`)

See [BENCHMARKS.md](./BENCHMARKS.md) for the full neutral **MCP Per-Turn Token Tax**, **Strict Tool-Schema Compatibility** (`$defs`/`$ref`, `anyOf`, `not`, empty `properties: {}`), and **Streamable HTTP Stateless Handshake** (`202` vs `200`/`406`, `Mcp-Session-Id`, `GET 405`) reference.

```bash
# Quantify per-turn & 20-turn compounding token tax + lint strict JSON Schema pitfalls
uvx mcpslim-proxy tax-audit --sample

# Check Streamable HTTP handshake compatibility (offline sample or any live --url)
uvx mcpslim-proxy handshake-check --sample
```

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

<!-- d2-json-drift-hn410:start -->
## Diagnose LLM JSON Schema Drift (Retry-Billing Audit)

When frontier models deprecate guaranteed JSON output modes and still bill tokens on malformed or truncated JSON, raw HTML-to-JSON extraction pipelines hit silent **8%–18% retry-billing spikes**. Run `mcpslim`'s zero-dependency offline auditor on any LLM output:

```bash
# Audit built-in Claude 5.6 malformed/truncated JSON drift fixture (or pass your own file)
python3 -m mcpslim.cli json-drift --sample
```

- **Clean valid JSON** emits `status: "clean_valid"` with **zero remediation or promotional fields**.
- **Drifted / truncated JSON** flags exact failure modes (`markdown_code_fence`, `prose_preamble_or_suffix`, `trailing_comma`, `truncated_json_eof`, `missing_required_keys`, `type_mismatch`) and compares billed LLM retry spend (`~$434.80` / 10K records at 8% fail rate on Opus 5.6) vs deterministic pre-structured API JSON (`from $5.60` / 10K records across **184 platforms / 1,913 data capabilities + 17 AI search tools**, Failed synchronous calls are not charged — [no-signup `$10` key (`/en/prepaid`)](https://everyinfra.com/en/prepaid?ref=d2-pf-jsondrift-b1) · agent spec [`auth.md`](https://everyinfra.com/auth.md) · or [console (`/app`)](https://everyinfra.com/en/mcp-server?ref=d2-mcpslim-mcp-1227)).
<!-- d2-json-drift-hn410:end -->

<!-- d2-g1-benchmarks-2026-12-23:start -->
## Live Production Benchmarks & Guides (2026)

Verified against EveryInfra's live catalog (**184 platforms / 1,913 data capabilities · 17 AI search tools**, pay-as-you-go USD from `$0.56/1K`, `$0/mo` subscription — [open `/app`](https://everyinfra.com/en/mcp-server?ref=d2-mcpslim-mcp-1227)):

- [Claude Code MCP Context Bloat: mcpslim vs. 10-Tool MCP Benchmark](https://everyinfra.com/en/blog/claude-code-mcp-context-bloat-mcpslim-vs-10-tool-mcp?ref=d2-mag-mcpslim-b1)
- [Python AI Visibility Dashboard Across 6 Engines](https://everyinfra.com/en/blog/python-ai-visibility-dashboard-6-engines?ref=d2-mag-mcpslim-b1)
<!-- d2-g1-benchmarks-2026-12-23:end -->

<!-- mcp-name: io.github.open-data-benchmarks/mcpslim -->

## DeepSeek Harness (`dsh`) MCP Auditor (`mcpslim dsh-audit`)

Using **DeepSeek Harness (`dsh` v0.4.0+ / `@deepseek-ai/dsh-mcp-client`)**? Run offline diagnostics on your `cordis.patch.yml` before hitting silent failures:

```bash
uvx --from mcpslim-proxy mcpslim dsh-audit ./cordis.patch.yml --tools 1930
uvx --from mcpslim-proxy mcpslim dsh-audit --sample --status 403 --error "Monthly usage hard limit exceeded"
```

- **Anonymous `Test connection` false-green**: flags missing `Authorization` or unescaped `${process.env.*}` missing the YAML `!!js` tag (causes HTTP 200 on discovery followed by HTTP 401 on first live tool call).
- **Schema bloat → `toolLoading: on-demand`**: estimates upfront prompt bloat (~120 tokens/tool) vs lazy discovery (~350 tokens, `>99%` reduction) and outputs a verified `cordis.patch.yml` snippet.
- **HTTP 403 month-end subscription hard-limit circuit breaker**: flags fixed-tier monthly ceiling halts and points to `$0/mo` pay-as-you-go USD failover (`Failed synchronous calls are not charged`).
- Interactive tools & guides: [DeepSeek Harness 7-Lang Config Generator](https://everyinfra.github.io/everyinfra-browser-extension/deepseek-harness-dsh-mcp-config-generator.html) · [Monthly Quota 403 TCO Calculator](https://everyinfra.github.io/everyinfra-browser-extension/ai-agent-api-tco-monthly-quota-403-calculator.html) · [DeepSeek Harness `on-demand` Setup Guide](https://everyinfra.com/en/blog/deepseek-harness-mcp-setup-everyinfra-on-demand?ref=d2-mcpslim-dsh-b1) · [HTTP 403 Monthly Limit Recovery Guide](https://everyinfra.com/en/blog/http-403-monthly-quota-hard-limit-payg-recovery-2027?ref=d2-mcpslim-dsh-b1) · [MCP Spec `.md`](https://everyinfra.com/en/mcp-server.md) · [Prepaid Key (`$0/mo`, from `$10`)](https://everyinfra.com/en/prepaid?ref=d2-mcpslim-dsh-b1).
