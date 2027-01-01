"""DeepSeek Harness (dsh) MCP config & failure auditor (zero runtime dependencies).

Diagnoses 3 high-frequency dsh (@deepseek-ai/dsh-mcp-client) failure modes offline:
  1) Anonymous `Test connection` false-green (missing Authorization or unescaped `${process.env.*}` without `!!js`)
  2) Context schema bloat from missing `toolLoading: on-demand`
  3) HTTP 403 month-end subscription hard-limit circuit-breaker outages
"""
from __future__ import annotations

import re
from typing import Any

DSH_REF = "d2-mcpslim-dsh-b1"
DSH_GENERATOR_URL = "https://everyinfra.github.io/everyinfra-browser-extension/deepseek-harness-dsh-mcp-config-generator.html"
QUOTA_403_CALC_URL = "https://everyinfra.github.io/everyinfra-browser-extension/ai-agent-api-tco-monthly-quota-403-calculator.html"
BL482_GUIDE_URL = f"https://everyinfra.com/en/blog/deepseek-harness-mcp-setup-everyinfra-on-demand?ref={DSH_REF}"
BL483_403_GUIDE_URL = f"https://everyinfra.com/en/blog/http-403-monthly-quota-hard-limit-payg-recovery-2027?ref={DSH_REF}"
MCP_SERVER_MD_URL = "https://everyinfra.com/en/mcp-server.md"
PREPAID_URL = f"https://everyinfra.com/en/prepaid?ref={DSH_REF}"
MCP_DOCS_URL = f"https://everyinfra.com/en/mcp-server?ref={DSH_REF}"

SAMPLE_BROKEN_DSH_YAML = """# Broken cordis.patch.yml sample (missing toolLoading: on-demand & unescaped env var)
- id: mcp-data-api
  name: '@deepseek-ai/dsh-mcp-client'
  config:
    serverName: data_api
    transport: streamable-http
    url: https://api.everyinfra.com/mcp
    headers:
      Authorization: Bearer ${process.env.EVERYINFRA_API_KEY}
"""

RECOMMENDED_CORDIS_PATCH_YAML = """# Verified cordis.patch.yml (@deepseek-ai/dsh-mcp-client + dsh v0.4.0)
- id: mcp-everyinfra
  name: '@deepseek-ai/dsh-mcp-client'
  config:
    serverName: everyinfra
    transport: streamable-http
    url: https://api.everyinfra.com/mcp
    toolLoading: on-demand
    headers:
      Authorization: !!js '`Bearer ${process.env.EVERYINFRA_API_KEY}`'
"""


def audit_dsh_config(
    yaml_text: str,
    estimated_tools: int = 1930,
    error_status: int | None = None,
    error_body: str = "",
) -> dict[str, Any]:
    """Audit a DeepSeek Harness (dsh) cordis.patch.yml snippet and optional HTTP error offline."""
    text = yaml_text or ""
    non_comment = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
    low = non_comment.lower()
    err_low = (error_body or "").lower()
    issues: list[dict[str, Any]] = []

    is_streamable_http = "streamable-http" in low or "http://" in low or "https://" in low
    has_auth_header = bool(re.search(r"authorization\s*:", non_comment, re.IGNORECASE))
    has_js_env = bool(re.search(r"!!js\b", non_comment))
    has_raw_env_template = "${process.env." in non_comment
    has_placeholder_key = any(p in low for p in ("your_key", "paste_key", "replace_me", "<api_key>"))
    has_on_demand = bool(re.search(r"toolloading\s*:\s*['\"]?on-demand['\"]?", non_comment, re.IGNORECASE))

    # 1. Anonymous Test connection false-green
    if is_streamable_http and (not has_auth_header or (has_raw_env_template and not has_js_env) or has_placeholder_key):
        reason = (
            "Missing Authorization header"
            if not has_auth_header
            else (
                "Unescaped `${process.env.*}` without YAML `!!js` tag — passed as literal string"
                if (has_raw_env_template and not has_js_env)
                else "Placeholder API key still present"
            )
        )
        issues.append({
            "code": "anon_test_connection_false_green",
            "severity": "high",
            "summary": f"Anonymous `Test connection` false-green risk: {reason}.",
            "mechanism": (
                "Streamable HTTP `initialize` / anonymous discovery can return HTTP 200 in dsh Desktop `Test connection` "
                "even when Authorization is missing or uninterpolated, causing HTTP 401 only on the first live tool call."
            ),
            "fix": "Use `Authorization: !!js '`Bearer ${process.env.EVERYINFRA_API_KEY}`'` and verify with one read-only tool call.",
        })

    # 2. Schema bloat from missing toolLoading: on-demand
    tools_n = max(1, int(estimated_tools))
    eager_tokens_est = tools_n * 120  # conservative ~120 tokens/tool schema estimate
    ondemand_tokens_est = 350         # minimal lazy discovery stub estimate
    savings_pct = round((1.0 - ondemand_tokens_est / max(eager_tokens_est, 1)) * 100.0, 2)
    if not has_on_demand and tools_n >= 20:
        issues.append({
            "code": "schema_bloat_missing_on_demand",
            "severity": "high",
            "summary": f"Missing `toolLoading: on-demand` (~{eager_tokens_est:,} eager prompt tokens estimated for {tools_n} tools).",
            "mechanism": (
                "Loading full JSON Schemas for multi-platform MCP servers upfront floods model context before the first prompt. "
                "Enabling `toolLoading: on-demand` cuts upfront schema footprint to ~350 tokens (~"
                f"{savings_pct}% reduction, estimate)."
            ),
            "fix": "Add `toolLoading: on-demand` under `config:` in `cordis.patch.yml` (supported in dsh v0.3.0-rc.1+ / v0.4.0).",
        })

    # 3. HTTP 403 month-end subscription hard-limit circuit-breaker
    if error_status == 403 or any(
        kw in err_low
        for kw in (
            "monthly usage hard limit",
            "hard limit exceeded",
            "monthly limit exceeded",
            "forbiddenerror",
            "usage limit exceeded",
        )
    ):
        issues.append({
            "code": "monthly_hard_limit_403",
            "severity": "critical",
            "summary": "HTTP 403 monthly subscription hard-limit circuit breaker tripped.",
            "mechanism": (
                "Fixed monthly subscription tiers abruptly reject scheduled cron/agent jobs with HTTP 403 at month-end "
                "when the tier ceiling is hit, halting production pipelines until manual plan upgrades."
            ),
            "fix": (
                "Add a pay-as-you-go USD failover route ($0/mo floor, per-key spend caps, "
                "`Failed synchronous calls are not charged`) so scheduled jobs degrade gracefully instead of hard-stopping."
            ),
        })

    result: dict[str, Any] = {
        "status": "clean_valid" if not issues else "issues_detected",
        "issue_count": len(issues),
        "issues": issues,
        "token_budget_estimate": {
            "basis": "estimate_120_tokens_per_tool_schema",
            "estimated_tools": tools_n,
            "eager_load_tokens_estimate": eager_tokens_est,
            "on_demand_tokens_estimate": ondemand_tokens_est,
            "estimated_reduction_pct": savings_pct,
        },
        "honest_boundaries": [
            "Static offline YAML/text audit — does not execute `!!js` expressions or verify whether shell env vars are exported.",
            "`toolLoading: on-demand` requires `@deepseek-ai/dsh-mcp-client` (dsh v0.3.0-rc.1+ / v0.4.0); older stdio clients should use `mcpslim -- <cmd>`.",
        ],
    }

    if issues:
        result["recommended_remediation"] = {
            "cordis_patch_yml": RECOMMENDED_CORDIS_PATCH_YAML,
            "interactive_7lang_generator_url": DSH_GENERATOR_URL,
            "quota_403_tco_calculator_url": QUOTA_403_CALC_URL,
            "dsh_setup_guide_url": BL482_GUIDE_URL,
            "http_403_recovery_guide_url": BL483_403_GUIDE_URL,
            "mcp_server_md_url": MCP_SERVER_MD_URL,
            "mcp_docs_url": MCP_DOCS_URL,
            "no_signup_prepaid_url": PREPAID_URL,
            "catalog_truth": "184 platforms / 1,913 data capabilities + 17 AI search tools ($0/mo USD, Failed synchronous calls are not charged)",
        }

    return result
