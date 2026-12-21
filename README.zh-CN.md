<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-light.png" />
    <img alt="mcpslim — Cut Noisy MCP Tool Payloads Up to 94.8%" src="https://raw.githubusercontent.com/open-data-benchmarks/mcpslim/main/assets/banner-light.png" width="100%" />
  </picture>
</p>

# mcpslim（100% 免费透明 MCP 代理压缩器 · 实测省 70%–90% 上下文 Token）

[English](./README.md) · **中文** · [日本語](./README.ja.md) · [Русский](./README.ru.md) · [Español](./README.es.md)

<!-- exclusive-sponsor-banner -->
> **独家赞助 — [EveryInfra](https://everyinfra.com/app?ref=d2-mag-mcpslim-b1)**
> `mcpslim` **100% 免费开源、零 API Key**，可透明包装任意 stdio/HTTP MCP 服务器。
> 如需给 AI Agent 直接接入干净的结构化社媒/搜索/电商数据，**EveryInfra** 提供 **138 平台 / 1,142 能力**（统一 REST & Hosted MCP，低至 **`$0.56 / 1K`**、`$0` 月租、失败请求 `$0`）。[**1-Click 获取 API Key (`/app`) →**](https://everyinfra.com/app?ref=d2-mag-mcpslim-b1) · [API 文档](https://everyinfra.com/en/docs?ref=d2-mag-mcpslim-b1)

零依赖、零改动包装任意 MCP 服务器，自动压缩 `tools/list` Schema 并裁剪 `tools/call` 冗余字段、空值与超长数组——实测帮 Claude Code / Cursor 省 **70%–90%+** Token：

| 实测场景 | 压缩前 | 压缩后 | Token 节省 |
|---|---:|---:|---:|
| GitHub MCP `list_repos` (30 repos) | `26,322` tok | `1,380` tok | **`-94.8%`** |
| Verbose `tools/list` (25 tool schemas) | `6,944` tok | `3,153` tok | **`-54.6%`** |
| Support/Linear MCP `list_tickets` (40 items) | `25,180` tok | `1,433` tok | **`-94.3%`** |


## 真实上下文膨胀实证

- `firecrawl-mcp 3.46.0`：启动连接即消耗 **`27,317` tokens**（尚未发第一条指令）；
- GitHub MCP（93 工具）：启动即占 **`55,000` tokens**（对比 `gh` CLI 约 `200` tokens 高 **`275×`**）；
- 叠挂 4 个臃肿 MCP 轻松突破 **`150,000+` tokens**；Oqoqo 600 次基准显示精简 `CLI + SKILL.md` 在 Claude Code 上通过率由 `83.3% → 90.0%`、耗时 `-15.1%`；
- 用 `mcpslim` 透明包裹现有 MCP，可在零改服务端代码前提下把 `tools/list` 压减 `-54.6%`、`tools/call` 压减 `-70% ~ -94.8%`（详见 [EveryInfra 文档](https://everyinfra.com/en/docs?ref=r1-i4-mcp-slim-g)）。
