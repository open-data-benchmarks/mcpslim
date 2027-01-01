import io
import unittest
from contextlib import redirect_stdout
from mcpslim import __version__, slim_rpc_message, slim_value
from mcpslim.cli import main as cli_main
from mcpslim.drift import SAMPLE_DRIFTED_OUTPUT, SAMPLE_EXPECTED_TYPES, SAMPLE_REQUIRED_KEYS, diagnose_json_drift
from mcpslim.dsh_audit import RECOMMENDED_CORDIS_PATCH_YAML, SAMPLE_BROKEN_DSH_YAML, audit_dsh_config
from mcpslim.handshake_check import SAMPLE_TRANSCRIPT, evaluate_handshake_steps
from mcpslim.tax_audit import SAMPLE_TOOLS_LIST, audit_tools_tax


class TestMcpSlim(unittest.TestCase):
    def test_slim_value_and_rpc(self):
        v = slim_value({"id": 1, "node_id": "X", "empty": "", "arr": list(range(20))}, max_items=3)
        self.assertNotIn("node_id", v)
        self.assertEqual(len(v["arr"]), 4)
        rpc = slim_rpc_message({"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": '{"id":1,"etag":"drop","a":""}'}]}})
        self.assertEqual(rpc["result"]["content"][0]["text"], '{"id":1}')

    def test_json_drift_clean_emits_zero_remediation(self):
        res = diagnose_json_drift(
            '{"title":"Keyboard","price_usd":129.0,"rating":4.8,"reviews_count":1200,"url":"https://example.com"}',
            required_keys=SAMPLE_REQUIRED_KEYS,
            expected_types=SAMPLE_EXPECTED_TYPES,
        )
        self.assertEqual(res["status"], "clean_valid")
        self.assertTrue(res["valid_json"])
        self.assertEqual(res["issue_count"], 0)
        self.assertNotIn("recommended_remediation", res)

    def test_json_drift_detects_malformed_and_computes_retry_cost(self):
        res = diagnose_json_drift(
            SAMPLE_DRIFTED_OUTPUT,
            required_keys=SAMPLE_REQUIRED_KEYS,
            expected_types=SAMPLE_EXPECTED_TYPES,
        )
        self.assertEqual(res["status"], "drift_detected")
        self.assertFalse(res["valid_json"])
        codes = {i["code"] for i in res["issues"]}
        self.assertIn("markdown_code_fence", codes)
        self.assertIn("prose_preamble_or_suffix", codes)
        self.assertIn("truncated_json_eof", codes)
        self.assertGreater(res["retry_billing_comparison"]["savings_vs_opus_pct"], 95.0)
        self.assertIn("everyinfra.com/en/prepaid?ref=d2-pf-jsondrift-b1", res["recommended_remediation"]["no_signup_instant_key_url"])
        self.assertIn("everyinfra.com/auth.md", res["recommended_remediation"]["agent_auth_spec_url"])

    def test_dsh_audit_clean_emits_zero_remediation(self):
        res = audit_dsh_config(RECOMMENDED_CORDIS_PATCH_YAML, estimated_tools=1930)
        self.assertEqual(res["status"], "clean_valid")
        self.assertEqual(res["issue_count"], 0)
        self.assertNotIn("recommended_remediation", res)
        self.assertEqual(len(res["honest_boundaries"]), 2)

    def test_dsh_audit_detects_false_green_bloat_and_403_hard_limit(self):
        res = audit_dsh_config(
            SAMPLE_BROKEN_DSH_YAML,
            estimated_tools=1930,
            error_status=403,
            error_body="ForbiddenError: Monthly usage hard limit exceeded",
        )
        self.assertEqual(res["status"], "issues_detected")
        codes = {i["code"] for i in res["issues"]}
        self.assertIn("anon_test_connection_false_green", codes)
        self.assertIn("schema_bloat_missing_on_demand", codes)
        self.assertIn("monthly_hard_limit_403", codes)
        self.assertGreater(res["token_budget_estimate"]["estimated_reduction_pct"], 99.0)
        self.assertIn("deepseek-harness-dsh-mcp-config-generator.html", res["recommended_remediation"]["interactive_7lang_generator_url"])
        self.assertIn("d2-mcpslim-dsh-b1", res["recommended_remediation"]["no_signup_prepaid_url"])

    def test_tax_audit_detects_compounding_tax_and_schema_pitfalls_neutrally(self):
        self.assertEqual(__version__, "0.1.6")
        res = audit_tools_tax(SAMPLE_TOOLS_LIST, turns=20, budget_tokens=100)
        self.assertEqual(res["tools_count"], 2)
        self.assertEqual(res["compounding_token_tax"]["20_turns"], res["est_tokens_per_turn"] * 20)
        self.assertIn("output_schema_breakdown", res)
        self.assertFalse(res["budget_check"]["passed_raw"])
        codes = set(res["schema_compatibility"]["by_code"].keys())
        self.assertIn("schema_defs_or_ref", codes)
        self.assertIn("schema_anyof_oneof", codes)
        self.assertIn("schema_not_keyword", codes)
        self.assertIn("empty_nested_properties", codes)
        self.assertIn("missing_root_type_object", codes)
        self.assertIn("oversized_description", codes)
        # Strict neutrality guard: zero main-site or cross-layer URLs in tax-audit output
        self.assertNotIn("everyinfra.com", str(res).lower())
        self.assertNotIn("bestdataapi", str(res).lower())

    def test_tax_audit_output_schema_bloat_and_cli_budget_gate(self):
        heavy_out = {
            "tools": [
                {
                    "name": "read_graph",
                    "description": "Read entity graph.",
                    "annotations": {"readOnlyHint": True},
                    "inputSchema": {"type": "object", "properties": {}},
                    "outputSchema": {
                        "type": "object",
                        "properties": {
                            f"field_{i}": {"type": "string", "description": "Verbose repeated output field description."}
                            for i in range(12)
                        },
                    },
                }
            ]
        }
        res = audit_tools_tax(heavy_out, turns=20, budget_tokens=50)
        self.assertGreater(res["output_schema_breakdown"]["share_of_total_pct"], 50.0)
        self.assertIn("oversized_output_schema", res["schema_compatibility"]["by_code"])
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["tax-audit", "--sample", "--budget", "50"])
        self.assertEqual(rc, 2)

    def test_tax_audit_clean_flat_schema(self):
        clean = {
            "tools": [
                {
                    "name": "get_weather",
                    "description": "Fetch current weather by city.",
                    "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True},
                    "inputSchema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
                }
            ]
        }
        res = audit_tools_tax(clean, turns=10, budget_tokens=500)
        self.assertEqual(res["schema_compatibility"]["status"], "clean")
        self.assertEqual(res["schema_compatibility"]["issue_count"], 0)
        self.assertTrue(res["budget_check"]["passed_raw"])

    def test_handshake_check_flags_non_202_and_strict_406_neutrally(self):
        res = evaluate_handshake_steps(SAMPLE_TRANSCRIPT)
        self.assertEqual(res["status"], "warnings")
        self.assertEqual(res["compatibility_grade"], "C")
        self.assertGreaterEqual(len(res["remediation_steps"]), 2)
        codes = {f["code"] for f in res["findings"]}
        self.assertIn("stateless_no_session_id", codes)
        self.assertIn("notification_non_202", codes)
        self.assertIn("notification_strict_accept_406", codes)
        self.assertNotIn("everyinfra.com", str(res).lower())
        self.assertNotIn("bestdataapi", str(res).lower())
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["handshake-check", "--sample", "--strict"])
        self.assertEqual(rc, 2)

    def test_handshake_check_flags_legacy_protocol_rejection(self):
        steps = [
            {"step": "initialize", "http_status": 200, "mcp_session_id": "sess-1"},
            {"step": "notifications_initialized_json_sse", "http_status": 202},
            {"step": "notifications_initialized_sse_only_accept", "http_status": 202},
            {"step": "tools_list", "http_status": 200},
            {"step": "get_sse_stream", "http_status": 405},
            {"step": "tools_list_legacy_protocol_header", "http_status": 400, "protocol_header": "2024-11-05"},
        ]
        res = evaluate_handshake_steps(steps)
        self.assertEqual(res["compatibility_grade"], "B")
        self.assertIn("protocol_version_header_rejected", {f["code"] for f in res["findings"]})


if __name__ == "__main__":
    unittest.main()
