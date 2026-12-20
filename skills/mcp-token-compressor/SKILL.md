---
name: mcp-token-compressor
description: Cut bloated MCP JSON payloads (GitHub repos, Linear/Jira tickets, Slack threads) by 70-94% tokens by stripping null/empty keys, boilerplate URLs, and capping arrays with omitted-item markers.
---
# `mcp-token-compressor` (via `mcpslim`)

Pipe any bloated JSON tool output or benchmark real compression savings locally (100% offline, $0):

```bash
cat response.json | npx -y mcpslim slim --max-items 10 --max-str 300 --stats
npx -y mcpslim bench
```
