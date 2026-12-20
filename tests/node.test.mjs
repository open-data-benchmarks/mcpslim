import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { runBenchmarks, slimRpcMessage, slimValue } from "../src/core.js";

test("slimValue removes boilerplate keys, empties & caps arrays", () => {
  const dirty = { id: 1, node_id: "DROP", avatar_url: "DROP", empty: "", nulls: null, list: [1, 2, 3, 4, 5] };
  const clean = slimValue(dirty, { maxItems: 2 });
  assert.equal(clean.id, 1);
  assert.equal(clean.node_id, undefined);
  assert.equal(clean.empty, undefined);
  assert.equal(clean.list.length, 3);
  assert.equal(clean.list[2]._omitted_items, 3);
});

test("benchmarks achieve >= 70% token reduction on bloated MCP payloads", () => {
  const rows = runBenchmarks();
  assert.equal(rows.length, 3);
  assert.ok(rows[0].tokens_saved_pct >= 80, `GitHub savings too low: ${rows[0].tokens_saved_pct}%`);
  assert.ok(rows[2].tokens_saved_pct >= 80, `Ticket savings too low: ${rows[2].tokens_saved_pct}%`);
});

test("transparent stdio proxy compresses live child MCP JSON-RPC output end-to-end", () => {
  const childScript = 'const payload = Array.from({length: 25}, (_, i) => ({id: i, node_id: "N"+i, avatar_url: "https://example.com/"+i, empty: ""})); process.stdin.on("data", () => { process.stdout.write(JSON.stringify({jsonrpc:"2.0", id:1, result:{content:[{type:"text", text: JSON.stringify(payload, null, 2)}]}}) + String.fromCharCode(10)); process.exit(0); });';
  const res = spawnSync("node", ["bin/cli.js", "--max-items", "5", "--", "node", "-e", childScript], {
    input: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call" }) + "\n",
    encoding: "utf8"
  });
  assert.equal(res.status, 0, res.stderr);
  const rpc = JSON.parse(res.stdout.trim());
  const arr = JSON.parse(rpc.result.content[0].text);
  assert.equal(arr.length, 6);
  assert.equal(arr[0].node_id, undefined);
  assert.equal(arr[5]._omitted_items, 20);
});
