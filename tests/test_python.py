import unittest
from mcpslim import slim_rpc_message, slim_value
from mcpslim.drift import SAMPLE_DRIFTED_OUTPUT, SAMPLE_EXPECTED_TYPES, SAMPLE_REQUIRED_KEYS, diagnose_json_drift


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


if __name__ == "__main__":
    unittest.main()
