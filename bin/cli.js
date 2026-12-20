#!/usr/bin/env node
import fs from "node:fs";
import readline from "node:readline";
import { DEFAULT_DROP_KEYS, runBenchmarks, slimValue } from "../src/core.js";
import { startHttpProxy, startStdioProxy } from "../src/proxy.js";

const argv = process.argv.slice(2);
const dashIdx = argv.indexOf("--");
const ownArgs = dashIdx >= 0 ? argv.slice(0, dashIdx) : argv;
const childPart = dashIdx >= 0 ? argv.slice(dashIdx + 1) : [];

const opts = {};
const pos = [];
for (let i = 0; i < ownArgs.length; i++) {
  const a = ownArgs[i];
  if (a.startsWith("--")) {
    const k = a.slice(2);
    const next = ownArgs[i + 1];
    if (!next || next.startsWith("--")) opts[k] = true;
    else { opts[k] = next; i++; }
  } else pos.push(a);
}

const slimOpts = {
  maxItems: Number(opts["max-items"] || 12),
  maxStr: Number(opts["max-str"] || 320),
  maxDepth: Number(opts["max-depth"] || 5),
  maxDesc: Number(opts["max-desc"] || 64),
  dropEmpty: opts["keep-empty"] ? false : true,
  dropKeys: opts["drop-keys"] ? new Set(String(opts["drop-keys"]).split(",").map((s) => s.trim())) : DEFAULT_DROP_KEYS,
  stats: Boolean(opts.stats),
  authHeader: opts.auth || process.env.MCPSLIM_AUTH || ""
};

if (childPart.length > 0) {
  startStdioProxy(childPart[0], childPart.slice(1), slimOpts);
} else if (opts.url) {
  startHttpProxy(opts.url, slimOpts);
} else if (pos[0] === "bench") {
  console.log(JSON.stringify(runBenchmarks(slimOpts), null, 2));
} else if (pos[0] === "slim") {
  const raw = fs.readFileSync(pos[1] || 0, "utf8");
  const slimmed = slimValue(JSON.parse(raw), slimOpts);
  const outStr = JSON.stringify(slimmed);
  if (opts.stats) {
    const r = Math.ceil(raw.length / 4);
    const s = Math.ceil(outStr.length / 4);
    console.error(`[mcpslim] ${r} -> ${s} tok (-${(((r - s) / Math.max(1, r)) * 100).toFixed(1)}%)`);
  }
  console.log(outStr);
} else if (pos[0] === "mcp") {
  const tools = [
    {
      name: "mcpslim_benchmark",
      description: "Run real before/after MCP token compression benchmarks across GitHub, tools/list schemas, and ticket feeds.",
      annotations: { title: "Benchmark MCP Compression", readOnlyHint: true, idempotentHint: true, openWorldHint: false },
      inputSchema: { type: "object", additionalProperties: false, properties: { max_items: { type: "integer", default: 12 } } }
    },
    {
      name: "mcpslim_compress_json",
      description: "Compress a bloated JSON object/array by stripping empty fields, boilerplate URLs, and capping array lengths.",
      annotations: { title: "Compress JSON Payload", readOnlyHint: true, idempotentHint: true, openWorldHint: false },
      inputSchema: { type: "object", additionalProperties: false, properties: { payload: {}, max_items: { type: "integer", default: 12 } }, required: ["payload"] }
    }
  ];
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", (line) => {
    const t = line.trim();
    if (!t) return;
    const req = JSON.parse(t);
    const { id, method, params = {} } = req;
    if (method === "initialize") process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, result: { protocolVersion: "2024-11-05", capabilities: { tools: {} }, serverInfo: { name: "mcpslim", version: "0.1.0" } } }) + "\n");
    else if (method === "tools/list") process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, result: { tools } }) + "\n");
    else if (method === "tools/call") {
      const out = params.name === "mcpslim_benchmark"
        ? runBenchmarks({ maxItems: params.arguments?.max_items ?? 12 })
        : slimValue(params.arguments?.payload, { maxItems: params.arguments?.max_items ?? 12 });
      process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, result: { content: [{ type: "text", text: JSON.stringify(out) }] } }) + "\n");
    }
  });
} else {
  console.log("mcpslim v0.1.0 — 100% free transparent MCP proxy cutting token usage by 70-85%\nUsage:\n  mcpslim [--max-items 12] [--max-str 320] [--stats] -- <mcp-command> [args...]\n  mcpslim --url https://your-mcp-server/mcp [--stats]\n  mcpslim bench\n  mcpslim slim <file.json>");
}
