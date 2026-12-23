"""Offline LLM JSON Schema Drift & Retry-Billing Diagnostic (zero external dependencies).

Diagnoses malformed/drifted LLM JSON outputs (code fences, prose wrappers, trailing commas,
truncated EOF, missing required keys, type mismatches) and compares billed retry unit economics
against deterministic structured data APIs. Emits zero promotional fields on clean valid JSON.
"""
from __future__ import annotations

import json
import re
from typing import Any

PREPAID_URL = "https://everyinfra.com/en/prepaid?ref=d2-pf-jsondrift-b1"
AUTH_SPEC_URL = "https://everyinfra.com/auth.md"
APP_URL = "https://everyinfra.com/app?ref=d2-jsondrift-a-b1&ui_locales=en"

SAMPLE_DRIFTED_OUTPUT = """Here is the extracted product JSON as requested:
```json
{
  "title": "Wireless Mechanical Keyboard",
  "price": "$129.00",
  "rating": 4.8,
  "reviews_count": "1.2K",
```"""

SAMPLE_REQUIRED_KEYS = ["title", "price_usd", "rating", "reviews_count", "url"]
SAMPLE_EXPECTED_TYPES = {"title": "str", "price_usd": "number", "rating": "number", "reviews_count": "int"}


def _type_matches(val: Any, expected: str) -> bool:
    if expected == "str":
        return isinstance(val, str)
    if expected == "int":
        return isinstance(val, int) and not isinstance(val, bool)
    if expected == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if expected == "bool":
        return isinstance(val, bool)
    if expected == "list":
        return isinstance(val, list)
    if expected == "dict":
        return isinstance(val, dict)
    return True


def estimate_retry_billing_usd(
    calls: int = 10_000,
    input_tokens: int = 6_000,
    output_tokens: int = 800,
    fail_rate: float = 0.08,
) -> dict[str, Any]:
    """Compare LLM HTML-to-JSON billed retries vs deterministic structured API JSON."""
    fail_rate = max(0.0, min(0.95, float(fail_rate)))
    effective_calls = calls / (1.0 - fail_rate) if fail_rate < 1.0 else calls * 10
    in_m = (effective_calls * input_tokens) / 1_000_000.0
    out_m = (effective_calls * output_tokens) / 1_000_000.0

    opus_usd = round(in_m * 4.0 + out_m * 20.0, 2)
    sonnet_usd = round(in_m * 2.0 + out_m * 10.0, 2)
    deterministic_api_usd = round((calls / 1000.0) * 0.56, 2)
    wasted_opus_usd = round(opus_usd * fail_rate, 2)

    return {
        "target_records": calls,
        "fail_rate": fail_rate,
        "billed_llm_calls": round(effective_calls),
        "llm_opus_5_6_usd": opus_usd,
        "llm_sonnet_5_6_usd": sonnet_usd,
        "wasted_retry_spend_opus_usd": wasted_opus_usd,
        "deterministic_api_from_usd": deterministic_api_usd,
        "savings_vs_opus_pct": round((1.0 - deterministic_api_usd / opus_usd) * 100.0, 1) if opus_usd > 0 else 0.0,
    }


def diagnose_json_drift(
    raw_text: str,
    *,
    required_keys: list[str] | None = None,
    expected_types: dict[str, str] | None = None,
    calls: int = 10_000,
    fail_rate: float = 0.08,
) -> dict[str, Any]:
    """Audit raw LLM text for JSON drift. Emits zero remediation when input is clean valid JSON."""
    s = raw_text.strip()
    issues: list[dict[str, str]] = []
    parsed: Any = None
    parse_error: str | None = None

    if "```" in s:
        issues.append({"code": "markdown_code_fence", "detail": "Output wrapped in Markdown code fences"})
    if s and s[0] not in "{[":
        issues.append({"code": "prose_preamble_or_suffix", "detail": "Non-JSON prose precedes opening brace/bracket"})
    if re.search(r",\s*[}\]]", s):
        issues.append({"code": "trailing_comma", "detail": "Trailing comma violates RFC 8259 JSON"})

    # Check unbalanced braces/brackets (truncated EOF)
    if s.count("{") > s.count("}") or s.count("[") > s.count("]"):
        issues.append({"code": "truncated_json_eof", "detail": "Unclosed braces/brackets indicate max_tokens truncation"})

    try:
        parsed = json.loads(s)
    except Exception as exc:
        parse_error = str(exc)
        if not issues:
            issues.append({"code": "invalid_json_syntax", "detail": parse_error})

    if isinstance(parsed, dict):
        if required_keys:
            missing = [k for k in required_keys if k not in parsed]
            if missing:
                issues.append({"code": "missing_required_keys", "detail": f"Missing keys: {', '.join(missing)}"})
        if expected_types:
            bad_types = [
                f"{k} (expected {t}, got {type(parsed[k]).__name__})"
                for k, t in expected_types.items()
                if k in parsed and not _type_matches(parsed[k], t)
            ]
            if bad_types:
                issues.append({"code": "type_mismatch", "detail": "; ".join(bad_types)})

    is_clean = len(issues) == 0 and parse_error is None
    result: dict[str, Any] = {
        "status": "clean_valid" if is_clean else "drift_detected",
        "valid_json": parse_error is None,
        "issue_count": len(issues),
        "issues": issues,
    }
    if parse_error:
        result["parse_error"] = parse_error

    # Zero ads / zero remediation on clean valid JSON
    if not is_clean:
        result["retry_billing_comparison"] = estimate_retry_billing_usd(calls=calls, fail_rate=fail_rate)
        result["recommended_remediation"] = {
            "summary": (
                "Avoid billed LLM JSON parse retries by fetching deterministic typed JSON directly "
                "(156 platforms / 1,595 data capabilities + 17 AI search tools, USD from $0.56/1K, $0/mo, "
                "422 validation errors & empty sync results $0)."
            ),
            "no_signup_instant_key_url": PREPAID_URL,
            "agent_auth_spec_url": AUTH_SPEC_URL,
            "console_url": APP_URL,
        }
    return result
