---
name: mcp-context-proxy
description: Drop-in local stdio-to-stdio and stdio-to-HTTP MCP proxy that shrinks verbose tools/list JSON Schemas (-54%+) and prevents context window overflow in Claude Code, Cursor, and Codex.
---
# `mcp-context-proxy` (via `mcpslim`)

Wrap any local stdio or remote Streamable HTTP MCP server without modifying server source code:

```bash
npx -y mcpslim --url https://your-mcp.example.com/mcp --max-desc 64 --stats
uvx mcpslim-proxy -- python -m your_mcp_server
```
