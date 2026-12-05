import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services/control-plane"))
from receiver import NexusReceiver


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {
            "NEXUS_USER_TOKEN": "fixture-user",
            "NEXUS_PROVIDER_TOKEN": "fixture-provider",
            "NEXUS_EXPIRES_AT": "2000",
            "NEXUS_PROVIDER_ID": "test-provider",
        })
        env.start()
        self.addCleanup(env.stop)
        clock = patch("time.time", return_value=1000)
        clock.start()
        self.addCleanup(clock.stop)

    def validate(self, nodes, edges):
        return NexusReceiver.validate_workflow("fixture-user", json.dumps(dict(nodes=nodes, edges=edges)))

    def test_newly_ready_node_can_sort_before_initially_ready_node(self):
        result = self.validate(["C", "B", "A"], [["A", "B"]])
        self.assertTrue(result.valid)
        self.assertEqual(json.loads(result.order_json), ["A", "B", "C"])

    def test_fork_join(self):
        result = self.validate(list("DBAC"), ["AB", "AC", "BD", "CD"])
        self.assertEqual(result.error_code, "INVALID_EDGE")
        result = self.validate(list("DBAC"), [list(edge) for edge in ["AB", "AC", "BD", "CD"]])
        self.assertEqual(json.loads(result.order_json), list("ABCD"))

    def test_invalid_graphs_have_distinct_codes(self):
        for nodes, edges, code in [
            ([], [], "EMPTY_GRAPH"), (["A", "A"], [], "DUPLICATE_NODE"),
            (["A"], [["A", "X"]], "UNKNOWN_NODE"), (["A"], [["A", "A"]], "CYCLE"),
            ([{}], [], "INVALID_NODE"), (["A"], [[{}, "A"]], "INVALID_EDGE"),
        ]:
            with self.subTest(code=code):
                result = self.validate(nodes, edges)
                self.assertFalse(result.valid)
                self.assertEqual(result.error_code, code)
                self.assertEqual(json.loads(result.order_json), [])
        self.assertEqual(NexusReceiver.validate_workflow("fixture-user", "{").error_code, "INVALID_JSON")

    def test_provider_identity(self):
        result = NexusReceiver.probe_provider("fixture-provider", "fresh-nonce")
        self.assertEqual((result.challenge, result.provider_id), ("fresh-nonce", "test-provider"))

    def test_unusable_configuration_fails_closed(self):
        for changes in [{"NEXUS_EXPIRES_AT": "invalid"}, {"NEXUS_PROVIDER_TOKEN": "fixture-user"},
                        {"NEXUS_USER_TOKEN": ""}]:
            with self.subTest(changes=changes), patch.dict(os.environ, changes):
                with self.assertRaisesRegex(PermissionError, "^Unauthorized$"):
                    NexusReceiver.validate_workflow("fixture-user", "{")

    def test_provider_requires_a_challenge_and_configured_identity(self):
        with self.assertRaisesRegex(ValueError, "Missing challenge"):
            NexusReceiver.probe_provider("fixture-provider", " ")
        with patch.dict(os.environ, NEXUS_PROVIDER_ID=""):
            with self.assertRaisesRegex(RuntimeError, "identity is not configured"):
                NexusReceiver.probe_provider("fixture-provider", "nonce")

    def test_workflow_shape(self):
        for raw in ["null", "[]", "{}", '{"nodes":["a"],"edges":null}']:
            with self.subTest(raw=raw):
                self.assertEqual(NexusReceiver.validate_workflow("fixture-user", raw).error_code,
                                 "INVALID_GRAPH")

    def test_authentication_precedes_payload_handling(self):
        for call, correct, other in [
            (NexusReceiver.validate_workflow, "fixture-user", "fixture-provider"),
            (NexusReceiver.probe_provider, "fixture-provider", "fixture-user"),
        ]:
            for token in ["", "wrong", other, "é"]:
                with self.assertRaisesRegex(PermissionError, "^Unauthorized$"):
                    call(token, "")
            with patch.dict(os.environ, NEXUS_EXPIRES_AT="1000"):
                with self.assertRaisesRegex(PermissionError, "^Unauthorized$"):
                    call(correct, "")
