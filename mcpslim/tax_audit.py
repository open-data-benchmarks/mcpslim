"""Offline MCP Per-Turn Token Tax & Strict Tool-Schema Compatibility Auditor.

100% neutral, zero-dependency diagnostic tool for MCP `tools/list` payloads:
- Quantifies upfront and multi-turn compounding token tax (1, 10, 20 turns vs 128K / 200K windows),
  `outputSchema` share, optional CI `--budget` compliance, and projected savings after `mcpslim` compression.
- Audits JSON Schema constructs known to break strict clients (Rust `rmcp` / Codex / local GBNF /
  OpenAI-compatible tool-calling proxies): missing `type`, `anyOf`/`oneOf` nullable traps,
  `$defs`/`$ref` indirection, empty nested `properties: {}`, `{"not": {}}`, oversized descriptions,
  oversized `outputSchema` definitions, and missing tool annotations.
"""
from __future__ import annotations

import json
import math
from typing import Any

from .core import slim_rpc_message

SAMPLE_TOOLS_LIST: dict[str, Any] = {
    "jsonrpc": "2.0",
    "id": 1,
    "result": {
        "tools": [
            {
                "name": "github_list_issues",
                "description": (
                    "List issues across a GitHub repository with comprehensive filtering, sorting, "
                    "label matching, milestone selection, pagination cursors, and rich nested metadata "
                    "returning full user objects, reactions, timeline URLs, and raw markdown bodies. "
                ) * 4,
                "inputSchema": {
                    "type": "object",
                    "$defs": {"LabelFilter": {"type": "string"}},
                    "properties": {
                        "owner": {"type": "string"},
                        "repo": {"type": "string"},
                        "state": {"anyOf": [{"type": "string", "enum": ["open", "closed"]}, {"type": "null"}]},
                        "labels": {"$ref": "#/$defs/LabelFilter"},
                        "extra_filters": {"type": "object", "properties": {}},
                    },
                    "required": ["owner", "repo"],
                },
            },
            {
                "name": "browser_snapshot",
                "description": "Capture a full accessibility tree snapshot of the active browser page.",
                "inputSchema": {
                    "properties": {
                        "url": {"type": "string"},
                        "forbidden": {"not": {}},
                    }
                },
            },
        ]
    },
}


def _est_tokens(text: str) -> int:
    return max(1, math.ceil(len(text.encode("utf-8")) / 4.0))


def _walk_schema(node: Any, path: str, issues: list[dict[str, str]], tool_name: str) -> None:
    if not isinstance(node, dict):
        return
    if "$defs" in node or "$ref" in node:
        issues.append({
            "tool": tool_name,
            "code": "schema_defs_or_ref",
            "severity": "high",
            "path": path,
            "detail": "Uses $defs/$ref indirection, which breaks strict GBNF and several local/lightweight MCP clients.",
        })
    if "anyOf" in node or "oneOf" in node:
        issues.append({
            "tool": tool_name,
            "code": "schema_anyof_oneof",
            "severity": "medium",
            "path": path,
            "detail": "Uses anyOf/oneOf union (often nullable), which frequently fails strict tool-call validators; prefer optional field without null union.",
        })
    if "not" in node:
        issues.append({
            "tool": tool_name,
            "code": "schema_not_keyword",
            "severity": "high",
            "path": path,
            "detail": "Uses JSON Schema `not` constraint, unsupported by many constrained-decoding / agent tool schemas.",
        })
    if node.get("type") == "object" and isinstance(node.get("properties"), dict) and len(node["properties"]) == 0:
        issues.append({
            "tool": tool_name,
            "code": "empty_nested_properties",
            "severity": "medium",
            "path": path,
            "detail": "Declares `type: object` with empty `properties: {}`, which can lock out keys in strict GBNF/OpenAI-compatible parsers.",
        })
    for key, val in node.items():
        if isinstance(val, dict):
            _walk_schema(val, f"{path}.{key}", issues, tool_name)
        elif isinstance(val, list):
            for idx, item in enumerate(val):
                if isinstance(item, dict):
                    _walk_schema(item, f"{path}.{key}[{idx}]", issues, tool_name)


def audit_tools_tax(
    payload: dict[str, Any] | list[dict[str, Any]],
    *,
    turns: int = 20,
    budget_tokens: int | None = None,
) -> dict[str, Any]:
    """Audit an MCP `tools/list` JSON-RPC envelope, result object, or raw list of tool definitions."""
    if isinstance(payload, list):
        tools = payload
        envelope = {"jsonrpc": "2.0", "id": 1, "result": {"tools": tools}}
    elif isinstance(payload, dict) and isinstance((payload.get("result") or {}).get("tools"), list):
        tools = payload["result"]["tools"]
        envelope = payload
    elif isinstance(payload, dict) and isinstance(payload.get("tools"), list):
        tools = payload["tools"]
        envelope = {"jsonrpc": "2.0", "id": 1, "result": {"tools": tools}}
    else:
        raise ValueError("Expected an MCP tools/list JSON-RPC response, {'tools': [...]}, or a list of tool objects.")

    raw_json = json.dumps({"tools": tools}, separators=(",", ":"), ensure_ascii=False)
    raw_tokens = _est_tokens(raw_json)

    slimmed_env = slim_rpc_message(envelope)
    slim_tools = (slimmed_env.get("result") or {}).get("tools", tools)
    slim_json = json.dumps({"tools": slim_tools}, separators=(",", ":"), ensure_ascii=False)
    slim_tokens = _est_tokens(slim_json)
    reduction_pct = round((1.0 - slim_tokens / raw_tokens) * 100.0, 1) if raw_tokens > 0 else 0.0

    issues: list[dict[str, str]] = []
    per_tool: list[dict[str, Any]] = []
    total_output_schema_tokens = 0
    for t in tools:
        if not isinstance(t, dict):
            continue
        name = str(t.get("name") or "<unnamed>")
        t_json = json.dumps(t, separators=(",", ":"), ensure_ascii=False)
        t_tok = _est_tokens(t_json)
        desc = str(t.get("description") or "")
        schema = t.get("inputSchema")
        out_schema = t.get("outputSchema")
        out_tok = 0
        if isinstance(out_schema, dict) and out_schema:
            out_tok = _est_tokens(json.dumps(out_schema, separators=(",", ":"), ensure_ascii=False))
            total_output_schema_tokens += out_tok
            out_share = round(out_tok / t_tok * 100.0, 1) if t_tok > 0 else 0.0
            if out_share >= 25.0 and out_tok >= 80:
                issues.append({
                    "tool": name,
                    "code": "oversized_output_schema",
                    "severity": "medium",
                    "path": "outputSchema",
                    "detail": (
                        f"outputSchema consumes {out_tok} tokens ({out_share}% of tool schema) on every turn; "
                        "trim redundant output fields or omit non-essential outputSchema definitions."
                    ),
                })
        if len(desc) > 500:
            issues.append({
                "tool": name,
                "code": "oversized_description",
                "severity": "medium",
                "path": "description",
                "detail": f"Tool description is {len(desc)} chars (>500); repeated on every turn.",
            })
        if not isinstance(schema, dict):
            issues.append({
                "tool": name,
                "code": "missing_input_schema",
                "severity": "high",
                "path": "inputSchema",
                "detail": "Missing inputSchema object.",
            })
        else:
            if schema.get("type") != "object":
                issues.append({
                    "tool": name,
                    "code": "missing_root_type_object",
                    "severity": "high",
                    "path": "inputSchema.type",
                    "detail": "Root inputSchema should explicitly declare `type: \"object\"` for strict clients.",
                })
            _walk_schema(schema, "inputSchema", issues, name)
        if not isinstance(t.get("annotations"), dict):
            issues.append({
                "tool": name,
                "code": "missing_annotations",
                "severity": "low",
                "path": "annotations",
                "detail": "Missing MCP tool annotations (readOnlyHint / destructiveHint / openWorldHint).",
            })
        per_tool.append({
            "name": name,
            "est_tokens_per_turn": t_tok,
            "output_schema_tokens": out_tok,
            "description_chars": len(desc),
        })

    per_tool.sort(key=lambda x: -x["est_tokens_per_turn"])
    by_code: dict[str, int] = {}
    for iss in issues:
        by_code[iss["code"]] = by_code.get(iss["code"], 0) + 1

    output_schema_share_pct = round(total_output_schema_tokens / raw_tokens * 100.0, 1) if raw_tokens > 0 else 0.0

    report: dict[str, Any] = {
        "tool": "mcpslim-tax-audit",
        "tools_count": len(per_tool),
        "raw_schema_bytes": len(raw_json.encode("utf-8")),
        "est_tokens_per_turn": raw_tokens,
        "output_schema_breakdown": {
            "est_tokens_per_turn": total_output_schema_tokens,
            "share_of_total_pct": output_schema_share_pct,
        },
        "compounding_token_tax": {
            "1_turn": raw_tokens,
            "10_turns": raw_tokens * 10,
            "20_turns": raw_tokens * 20,
            f"{turns}_turns": raw_tokens * max(1, int(turns)),
            "pct_of_128k_per_turn": round(raw_tokens / 128_000 * 100.0, 2),
            "pct_of_200k_per_turn": round(raw_tokens / 200_000 * 100.0, 2),
        },
        "after_mcpslim": {
            "est_tokens_per_turn": slim_tokens,
            "reduction_pct": reduction_pct,
            "saved_over_20_turns": max(0, (raw_tokens - slim_tokens) * 20),
        },
        "schema_compatibility": {
            "status": "clean" if not issues else "issues_detected",
            "issue_count": len(issues),
            "by_code": by_code,
            "issues": issues,
        },
        "heaviest_tools": per_tool[:10],
    }

    if budget_tokens is not None:
        budget_int = max(1, int(budget_tokens))
        report["budget_check"] = {
            "budget_tokens": budget_int,
            "est_tokens_per_turn": raw_tokens,
            "after_mcpslim_tokens": slim_tokens,
            "passed_raw": raw_tokens <= budget_int,
            "passed_after_mcpslim": slim_tokens <= budget_int,
            "overage_tokens": max(0, raw_tokens - budget_int),
        }

    return report
