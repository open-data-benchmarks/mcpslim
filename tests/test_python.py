import unittest
from mcpslim import slim_rpc_message, slim_value


class TestMcpSlim(unittest.TestCase):
    def test_slim_value_and_rpc(self):
        v = slim_value({"id": 1, "node_id": "X", "empty": "", "arr": list(range(20))}, max_items=3)
        self.assertNotIn("node_id", v)
        self.assertEqual(len(v["arr"]), 4)
        rpc = slim_rpc_message({"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": '{"id":1,"etag":"drop","a":""}'}]}})
        self.assertEqual(rpc["result"]["content"][0]["text"], '{"id":1}')


if __name__ == "__main__":
    unittest.main()
