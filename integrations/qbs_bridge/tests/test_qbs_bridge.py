# Copyright (c) 2026 William Gunnell Cox
# SPDX-License-Identifier: GPL-3.0-or-later

import io
import json
import unittest

from integrations.qbs_bridge.qbs_bridge import (
    PROTOCOL_VERSION,
    handle_request,
    resolve_command,
    serve_stdio,
)


def request(operation, payload=None, approval=None):
    value = {
        "protocol": PROTOCOL_VERSION,
        "request_id": "test-001",
        "operation": operation,
        "payload": payload or {},
    }
    if approval is not None:
        value["approval"] = approval
    return value


class BridgeTests(unittest.TestCase):
    def test_read_only_operation_dispatches(self):
        calls = []

        def dispatch(operation, payload, request_id):
            calls.append((operation, payload, request_id))
            return {"job_id": "job-1"}

        result = handle_request(request("qbs.job.get"), dispatch)
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"]["job_id"], "job-1")
        self.assertEqual(calls[0][0], "qbs.job.get")

    def test_mutation_requires_human_approval(self):
        calls = []
        result = handle_request(
            request("qbs.job.create"),
            lambda *args: calls.append(args) or {"created": True},
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "E_HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(calls, [])

    def test_approval_must_be_verified_by_host(self):
        calls = []
        approval = {"approved": True, "approval_id": "approval-7"}
        result = handle_request(
            request("qbs.evidence.append", {"evidence_id": "e-1"}, approval),
            lambda *args: calls.append(args) or {"appended": True},
            lambda approval_id, operation, payload: False,
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "E_APPROVAL_UNVERIFIED")
        self.assertEqual(calls, [])

    def test_verified_approval_allows_host_dispatch(self):
        approval = {"approved": True, "approval_id": "approval-7"}
        result = handle_request(
            request("qbs.artifact.propose", {"artifact_id": "a-1"}, approval),
            lambda operation, payload, request_id: {"accepted_for_review": True},
            lambda approval_id, operation, payload: approval_id == "approval-7",
        )
        self.assertTrue(result["ok"])
        self.assertTrue(result["result"]["accepted_for_review"])

    def test_stop_is_not_blocked_by_approval(self):
        result = handle_request(
            request("qbs.job.stop"),
            lambda operation, payload, request_id: {"stop_requested": True},
        )
        self.assertTrue(result["ok"])

    def test_disconnected_host_fails_closed(self):
        result = handle_request(request("qbs.persona.search"))
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"]["code"], "E_HOST_NOT_CONNECTED")

    def test_rejects_unknown_operation_and_extra_fields(self):
        bad_operation = handle_request(request("os.shell.execute"))
        self.assertEqual(bad_operation["error"]["code"], "E_OPERATION_NOT_ALLOWED")
        extra = request("qbs.job.get")
        extra["shell"] = "anything"
        self.assertEqual(
            handle_request(extra)["error"]["code"], "E_UNKNOWN_FIELD"
        )

    def test_exact_emoji_aliases(self):
        self.assertEqual(resolve_command("🧬🔎"), "qbs.persona.search")
        self.assertEqual(resolve_command("✋🛑"), "qbs.job.stop")
        with self.assertRaises(ValueError):
            resolve_command("unknown")

    def test_jsonl_stdio_returns_correlated_response(self):
        source = io.StringIO(json.dumps(request("qbs.job.get")) + "\n")
        sink = io.StringIO()
        serve_stdio(stdin=source, stdout=sink)
        response = json.loads(sink.getvalue())
        self.assertEqual(response["request_id"], "test-001")
        self.assertEqual(response["error"]["code"], "E_HOST_NOT_CONNECTED")


if __name__ == "__main__":
    unittest.main()
