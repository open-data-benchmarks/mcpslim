"""Neutral Streamable HTTP MCP Handshake Compatibility Checker.

Diagnoses stateless vs stateful Streamable HTTP handshake pitfalls affecting strict clients
(such as Rust `rmcp` / Codex CLI / Desktop clients) without modifying remote state:
1. POST initialize (`2025-11-25`) -> expects HTTP 200 + valid JSON-RPC InitializeResult
2. POST notifications/initialized (no `id`) -> expects HTTP 202 Accepted (warns on 200/406/400)
3. POST notifications/initialized with `Accept: text/event-stream` only -> detects overly strict 406
4. POST tools/list with negotiated `MCP-Protocol-Version` -> expects HTTP 200 + `result.tools`
5. GET endpoint (standalone SSE probe) -> expects HTTP 405 Method Not Allowed or 200 text/event-stream
6. POST tools/list with legacy `MCP-Protocol-Version: 2024-11-05` -> detects strict header rejection
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from . import __version__

SAMPLE_TRANSCRIPT: list[dict[str, Any]] = [
    {
        "step": "initialize",
        "method": "POST",
        "http_status": 200,
        "content_type": "application/json",
        "mcp_session_id": None,
        "negotiated_protocol": "2025-11-25",
    },
    {
        "step": "notifications_initialized_json_sse",
        "method": "POST",
        "http_status": 200,
        "content_type": "application/json",
    },
    {
        "step": "notifications_initialized_sse_only_accept",
        "method": "POST",
        "http_status": 406,
        "content_type": "application/json",
    },
    {
        "step": "tools_list",
        "method": "POST",
        "http_status": 200,
        "content_type": "application/json",
        "tools_count": 12,
    },
    {
        "step": "get_sse_stream",
        "method": "GET",
        "http_status": 405,
        "content_type": "application/json",
    },
    {
        "step": "tools_list_legacy_protocol_header",
        "method": "POST",
        "http_status": 200,
        "content_type": "application/json",
        "protocol_header": "2024-11-05",
    },
]

_REMEDIATION_BY_CODE: dict[str, str] = {
    "initialize_failed": "Verify POST /mcp accepts JSON-RPC 2.0 initialize and returns HTTP 200 with protocolVersion and capabilities.",
    "notification_non_202": "Return HTTP 202 Accepted with an empty body for JSON-RPC notifications (requests without an `id` field).",
    "notification_strict_accept_406": "Bypass Accept content-type rejection for JSON-RPC notifications since HTTP 202 carries no response payload.",
    "tools_list_failed": "Accept negotiated MCP-Protocol-Version headers on POST tools/list and return HTTP 200 with result.tools.",
    "get_stream_unexpected_status": "Return HTTP 405 Method Not Allowed (with Allow: POST) when server-initiated GET SSE streams are not enabled.",
    "protocol_version_header_rejected": "Accept older supported MCP-Protocol-Version headers (such as 2024-11-05) or negotiate gracefully instead of returning 400/406.",
    "stateless_no_session_id": "Optional: emit an opaque Mcp-Session-Id header if supporting older stateful-assuming clients.",
}


def evaluate_handshake_steps(steps: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate a sequence of Streamable HTTP probe results and flag strict-client risks."""
    by_step = {s["step"]: s for s in steps}
    findings: list[dict[str, str]] = []

    init = by_step.get("initialize") or {}
    if init.get("http_status") == 401:
        findings.append({
            "code": "auth_required_on_initialize",
            "severity": "info",
            "detail": "Endpoint requires Bearer/OAuth auth on initialize (HTTP 401). Supply --bearer or complete OAuth discovery first.",
        })
    elif init.get("http_status") != 200:
        findings.append({
            "code": "initialize_failed",
            "severity": "critical",
            "detail": f"POST initialize returned HTTP {init.get('http_status')} instead of 200.",
        })
    else:
        if not init.get("mcp_session_id"):
            findings.append({
                "code": "stateless_no_session_id",
                "severity": "info",
                "detail": (
                    "Server is stateless (no Mcp-Session-Id header on initialize). Spec-compliant (MAY), "
                    "but some strict Streamable HTTP clients (e.g. older rmcp/Codex builds) may reconnect per turn or fail if stateful mode is assumed."
                ),
            })

    notif = by_step.get("notifications_initialized_json_sse") or {}
    if notif and notif.get("http_status") not in (202, 204):
        findings.append({
            "code": "notification_non_202",
            "severity": "high",
            "detail": (
                f"POST notifications/initialized returned HTTP {notif.get('http_status')} instead of 202 Accepted. "
                "Strict clients (e.g. rmcp / Codex) often close the transport and loop initialize when notifications return 200 with a JSON body or 4xx."
            ),
        })

    notif_sse = by_step.get("notifications_initialized_sse_only_accept") or {}
    if notif_sse and notif_sse.get("http_status") == 406:
        findings.append({
            "code": "notification_strict_accept_406",
            "severity": "medium",
            "detail": (
                "POST notifications/initialized with Accept: text/event-stream returned HTTP 406. "
                "Since 202 Accepted carries no response body, rejecting notifications on Accept negotiation can break strict HTTP clients."
            ),
        })

    tlist = by_step.get("tools_list") or {}
    if tlist and tlist.get("http_status") not in (200, 401):
        findings.append({
            "code": "tools_list_failed",
            "severity": "high",
            "detail": f"POST tools/list returned HTTP {tlist.get('http_status')} (check MCP-Protocol-Version header handling).",
        })

    get_sse = by_step.get("get_sse_stream") or {}
    if get_sse and get_sse.get("http_status") not in (200, 401, 405):
        findings.append({
            "code": "get_stream_unexpected_status",
            "severity": "medium",
            "detail": f"GET standalone SSE probe returned HTTP {get_sse.get('http_status')} (spec expects 200 text/event-stream or 405 Method Not Allowed).",
        })

    legacy = by_step.get("tools_list_legacy_protocol_header") or {}
    if legacy and legacy.get("http_status") in (400, 406):
        findings.append({
            "code": "protocol_version_header_rejected",
            "severity": "medium",
            "detail": (
                f"POST tools/list with MCP-Protocol-Version: {legacy.get('protocol_header', '2024-11-05')} "
                f"returned HTTP {legacy.get('http_status')}; older MCP clients may fail immediately after initialize."
            ),
        })

    severities = {f["severity"] for f in findings}
    high_cnt = sum(1 for f in findings if f["severity"] == "high")
    med_cnt = sum(1 for f in findings if f["severity"] == "medium")
    if "critical" in severities:
        status = "critical"
        grade = "F"
    elif high_cnt >= 2:
        status = "warnings"
        grade = "D"
    elif high_cnt == 1:
        status = "warnings"
        grade = "C"
    elif med_cnt >= 1:
        status = "warnings"
        grade = "B"
    else:
        status = "ok"
        grade = "A"

    remediation_steps = [
        _REMEDIATION_BY_CODE[f["code"]]
        for f in findings
        if f["code"] in _REMEDIATION_BY_CODE
    ]

    return {
        "tool": "mcpslim-handshake-check",
        "status": status,
        "compatibility_grade": grade,
        "steps": steps,
        "finding_count": len(findings),
        "findings": findings,
        "remediation_steps": remediation_steps,
    }


def _http_probe(
    method: str,
    url: str,
    body: dict | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 12.0,
) -> tuple[int, dict[str, str], str]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    hdrs = {"User-Agent": f"mcpslim-handshake-check/{__version__}", **(headers or {})}
    if data is not None:
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read().decode("utf-8", "ignore")


def check_streamable_http_endpoint(
    url: str,
    *,
    bearer: str = "",
    protocol_version: str = "2025-11-25",
    timeout: float = 12.0,
) -> dict[str, Any]:
    """Run read-only Streamable HTTP handshake checks against a live MCP endpoint."""
    auth_hdr = {"Authorization": f"Bearer {bearer}"} if bearer else {}
    steps: list[dict[str, Any]] = []

    st1, h1, b1 = _http_probe(
        "POST",
        url,
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": protocol_version,
                "capabilities": {},
                "clientInfo": {"name": "mcpslim-handshake-check", "version": __version__},
            },
        },
        {**auth_hdr, "Accept": "application/json, text/event-stream"},
        timeout=timeout,
    )
    sess_id = h1.get("mcp-session-id")
    negotiated = protocol_version
    try:
        j1 = json.loads(b1)
        negotiated = ((j1.get("result") or {}).get("protocolVersion")) or protocol_version
    except Exception:
        pass
    steps.append({
        "step": "initialize",
        "method": "POST",
        "http_status": st1,
        "content_type": h1.get("content-type", ""),
        "mcp_session_id": sess_id,
        "negotiated_protocol": negotiated,
    })

    sess_hdr = {"Mcp-Session-Id": sess_id} if sess_id else {}
    proto_hdr = {"MCP-Protocol-Version": negotiated}

    st2, h2, _ = _http_probe(
        "POST",
        url,
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {**auth_hdr, **sess_hdr, **proto_hdr, "Accept": "application/json, text/event-stream"},
        timeout=timeout,
    )
    steps.append({
        "step": "notifications_initialized_json_sse",
        "method": "POST",
        "http_status": st2,
        "content_type": h2.get("content-type", ""),
    })

    st3, h3, _ = _http_probe(
        "POST",
        url,
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {**auth_hdr, **sess_hdr, **proto_hdr, "Accept": "text/event-stream"},
        timeout=timeout,
    )
    steps.append({
        "step": "notifications_initialized_sse_only_accept",
        "method": "POST",
        "http_status": st3,
        "content_type": h3.get("content-type", ""),
    })

    st4, h4, b4 = _http_probe(
        "POST",
        url,
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {**auth_hdr, **sess_hdr, **proto_hdr, "Accept": "application/json, text/event-stream"},
        timeout=timeout,
    )
    tools_count = None
    try:
        j4 = json.loads(b4)
        if isinstance((j4.get("result") or {}).get("tools"), list):
            tools_count = len(j4["result"]["tools"])
    except Exception:
        pass
    steps.append({
        "step": "tools_list",
        "method": "POST",
        "http_status": st4,
        "content_type": h4.get("content-type", ""),
        "tools_count": tools_count,
    })

    st5, h5, _ = _http_probe(
        "GET",
        url,
        None,
        {**auth_hdr, **sess_hdr, "Accept": "text/event-stream"},
        timeout=timeout,
    )
    steps.append({
        "step": "get_sse_stream",
        "method": "GET",
        "http_status": st5,
        "content_type": h5.get("content-type", ""),
    })

    if negotiated != "2024-11-05":
        st6, h6, _ = _http_probe(
            "POST",
            url,
            {"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}},
            {**auth_hdr, **sess_hdr, "MCP-Protocol-Version": "2024-11-05", "Accept": "application/json, text/event-stream"},
            timeout=timeout,
        )
        steps.append({
            "step": "tools_list_legacy_protocol_header",
            "method": "POST",
            "http_status": st6,
            "content_type": h6.get("content-type", ""),
            "protocol_header": "2024-11-05",
        })

    res = evaluate_handshake_steps(steps)
    res["target_url"] = url
    return res
