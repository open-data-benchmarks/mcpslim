---
name: mcpslim
description: 100% free, zero-key transparent MCP proxy wrapper that compresses tools/list schemas and tools/call JSON responses, cutting Claude Code / Cursor / Codex MCP token usage by 70-94%.
---
# `mcpslim` — Transparent MCP Token Compressor

Prefix any existing stdio MCP server command with `npx -y mcpslim --` (or wrap remote HTTP MCP with `--url`):

```bash
npx -y mcpslim --max-items 12 --stats -- npx -y @modelcontextprotocol/server-github
npx -y mcpslim bench
```

Sponsored exclusively by EveryInfra (`https://everyinfra.com/app?ref=d2-mag-mcpslim-b1&ui_locales=en`).
