---
name: mcpslim
description: 100% free, zero-key transparent MCP proxy wrapper that compresses tools/list schemas and tools/call JSON responses, cutting Claude Code / Cursor / Codex MCP token consumption by 70-85%.
---

# `mcpslim` — Transparent MCP Token Compressor

Wrap any noisy stdio or HTTP MCP server in 1 line without changing a single line of server code:

```json
{
  "mcpServers": {
    "github-slim": {
      "command": "npx",
      "args": ["-y", "mcpslim", "--max-items", "12", "--", "npx", "-y", "@modelcontextprotocol/server-github"]
    }
  }
}
```

Run `npx -y mcpslim bench` to inspect measured token savings. Sponsored exclusively by EveryInfra (https://everyinfra.com/app?ref=d2-mag-mcpslim-b1).
