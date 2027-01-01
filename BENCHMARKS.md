# MCP Per-Turn Token Tax, Strict Schema Compatibility & Streamable HTTP Benchmarks

A neutral, reproducible engineering reference for auditing **MCP per-turn prompt token tax**, **strict client JSON Schema compatibility**, and **Streamable HTTP handshake reliability** using `mcpslim`.

---

## 1. Why MCP Schema Bloat Compounds Every Turn ("Per-Turn Token Tax")

Every connected MCP server injects its full `tools/list` schema into the model's system/tool context **on every single turn** of an agent loop:

| Typical MCP Surface | Upfront Schema Tax (1 Turn) | 10-Turn Agent Loop | 20-Turn Agent Loop | Share of 128K Window / Turn |
|---|---:|---:|---:|---:|
| Lean 3–5 tool MCP (`mcpslim` / flat schema) | `~600` tok | `6,000` tok | `12,000` tok | `0.47%` |
| Medium 25-tool verbose MCP (`mcpslim bench`) | `6,944` tok | `69,440` tok | `138,880` tok | `5.43%` |
| Single heavy MCP (`firecrawl-mcp 3.46.0` startup) | `27,317` tok | `273,170` tok | `546,340` tok | `21.34%` |
| Large 93-tool MCP (GitHub MCP full surface) | `~55,000` tok | `550,000` tok | `1,100,000` tok | `42.97%` |

Run a reproducible local audit on any server's `tools/list` JSON:

```bash
# Audit built-in bloated multi-tool fixture offline
uvx mcpslim-proxy tax-audit --sample

# Audit your own captured tools/list JSON (20-turn compounding estimate)
uvx mcpslim-proxy tax-audit ./tools_list.json --turns 20
```

### Measured Payload Reduction (`npx -y github:open-data-benchmarks/mcpslim bench`)

| Workload | Raw MCP Tokens | After `mcpslim` | Reduction |
|---|---:|---:|---:|
| GitHub MCP `list_repos` (30 repos) | `26,322` tok | `1,380` tok | **`-94.8%`** |
| Verbose `tools/list` (25 tool schemas) | `6,944` tok | `3,153` tok | **`-54.6%`** |
| Support/Issue tracker `list_tickets` (40 items) | `25,180` tok | `1,433` tok | **`-94.3%`** |

---

## 2. Strict Client JSON Schema Failure Taxonomy

Community benchmarks across local and constrained-decoding tool-calling stacks (for example, the 840-case CallBrace suite across Ollama, `llama.cpp`, and LM Studio: `423/840 = 50.4%` raw pass rate rising to `825/840 = 98.2%` after schema & protocol normalization) show that most MCP tool-calling failures stem from a small set of recurring JSON Schema patterns:

| Schema Construct | Failure Mode in Strict / Local Clients | Recommended Fix | Checked by `mcpslim tax-audit` |
|---|---|---|---|
| Missing root `type: "object"` | Rejected by strict `serde` / OpenAI-compatible validators | Always declare `"type": "object"` on `inputSchema` | `missing_root_type_object` |
| `$defs` / `$ref` indirection | Breaks GBNF grammar compilers and lightweight clients | Inline flat primitive properties | `schema_defs_or_ref` |
| `anyOf` / `oneOf` nullable unions | Causes `400` or malformed argument coercion | Omit field from `required` instead of `["string", "null"]` | `schema_anyof_oneof` |
| `{"not": {}}` constraint | Unsupported by constrained-decoding backends | Remove `not` and use explicit `enum` / `properties` | `schema_not_keyword` |
| Empty nested `properties: {}` | Locks out object keys under strict GBNF | Omit `properties` when free-form or list explicit keys | `empty_nested_properties` |
| `>500`-char tool descriptions | Inflates per-turn token tax & degrades tool selection | Keep concise 1–2 sentence descriptions | `oversized_description` |

---

## 3. Streamable HTTP Stateless Handshake Compatibility Checklist (`rmcp` / Codex / Claude / Cursor)

When hosting a **stateless Streamable HTTP MCP** server (`2025-11-25` / `2026-07-28`), repeated `initialize 200` loops with `0` subsequent `tools/call` requests typically trace to one of five transport edge cases:

1. **`POST notifications/initialized` returning `200` instead of `202 Accepted`**: Strict Rust `rmcp` clients expect `202` with an empty body on JSON-RPC notifications (no `id`). Returning `200` with a JSON body can close the transport immediately after `initialize`.
2. **Overly strict `Accept` header checks on notifications (`406 Not Acceptable`)**: Some HTTP clients send `Accept: text/event-stream` on `notifications/initialized`. Because `202` carries no body, rejecting notifications on `Accept: application/json` negotiation aborts startup.
3. **Stateless servers omitting `Mcp-Session-Id`**: Allowed (`MAY`) by Streamable HTTP, but certain client builds either open a fresh `initialize` per agent turn/sub-task or error when expecting a session ID.
4. **Standalone `GET` SSE probe (`405 Method Not Allowed`)**: Servers without server-initiated SSE should return `405` with `Allow: POST` (never `500`), and OAuth-protected endpoints must return `401` + RFC 9728 `WWW-Authenticate` metadata before `405`.
5. **`MCP-Protocol-Version` header drift between `initialize` and follow-up calls**: Clients advertising a newer draft version during `initialize` must send the **server-negotiated** version in subsequent `MCP-Protocol-Version` headers; mismatched headers cause `400` immediately after `initialize 200`.

Test any Streamable HTTP endpoint read-only in one command:

```bash
# Offline diagnostic smoke test
uvx mcpslim-proxy handshake-check --sample

# Live read-only check against any Streamable HTTP MCP server
uvx mcpslim-proxy handshake-check --url https://your-mcp-server.example.com/mcp
```
