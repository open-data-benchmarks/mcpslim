import { spawn } from "node:child_process";
import readline from "node:readline";
import { slimRpcMessage } from "./core.js";

export function startStdioProxy(childCmd, childArgs, opts = {}) {
  const child = spawn(childCmd, childArgs, { stdio: ["pipe", "pipe", "inherit"] });
  let totalRaw = 0;
  let totalSlim = 0;

  // Forward parent stdin -> child stdin
  process.stdin.pipe(child.stdin);

  // Intercept child stdout line-by-line (JSON-RPC 2.0)
  const rl = readline.createInterface({ input: child.stdout, crlfDelay: Infinity });
  rl.on("line", (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    try {
      const parsed = JSON.parse(trimmed);
      const { msg, stats } = slimRpcMessage(parsed, opts);
      if (stats) {
        totalRaw += stats.raw_tokens_est;
        totalSlim += stats.slim_tokens_est;
        if (opts.stats) {
          process.stderr.write(`[mcpslim] id=${parsed.id ?? "-"} ${stats.raw_tokens_est} -> ${stats.slim_tokens_est} tok (-${stats.tokens_saved_pct}%) | session_saved=${totalRaw - totalSlim} tok\n`);
        }
      }
      process.stdout.write(JSON.stringify(msg) + "\n");
    } catch {
      process.stdout.write(line + "\n");
    }
  });

  child.on("exit", (code) => process.exit(code ?? 0));
  child.on("error", (err) => {
    process.stderr.write(`[mcpslim] Failed to spawn ${childCmd}: ${err.message}\n`);
    process.exit(1);
  });
}

export function startHttpProxy(remoteUrl, opts = {}) {
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", async (line) => {
    const t = line.trim();
    if (!t) return;
    try {
      const headers = { "Content-Type": "application/json", Accept: "application/json" };
      if (opts.authHeader) headers.Authorization = opts.authHeader;
      const resp = await fetch(remoteUrl, { method: "POST", headers, body: t });
      const text = await resp.text();
      try {
        const parsed = JSON.parse(text);
        const { msg, stats } = slimRpcMessage(parsed, opts);
        if (stats && opts.stats) {
          process.stderr.write(`[mcpslim:http] ${stats.raw_tokens_est} -> ${stats.slim_tokens_est} tok (-${stats.tokens_saved_pct}%)\n`);
        }
        process.stdout.write(JSON.stringify(msg) + "\n");
      } catch {
        process.stdout.write(text + "\n");
      }
    } catch (err) {
      process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: null, error: { code: -32000, message: err.message } }) + "\n");
    }
  });
}
