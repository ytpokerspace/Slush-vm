# Copyright (c) 2026 William Gunnell Cox
# SPDX-License-Identifier: GPL-3.0-or-later
"""Small, dependency-free, fail-closed QBS bridge for SHUSHOS.

This module defines a transport boundary only. It does not implement QBS storage,
research, network access, shell execution, or autonomous approval.
"""
from __future__ import annotations

import json
import sys
from typing import Any, Callable, TextIO

PROTOCOL_VERSION = "1.0.0"
MAX_LINE_BYTES = 1_048_576

READ_ONLY_OPERATIONS = frozenset({
    "qbs.persona.search",
    "qbs.team.propose",
    "qbs.job.get",
})
SAFETY_OPERATIONS = frozenset({"qbs.job.stop"})
APPROVAL_REQUIRED_OPERATIONS = frozenset({
    "qbs.job.create",
    "qbs.evidence.append",
    "qbs.review.submit",
    "qbs.artifact.propose",
    "qbs.approval.request",
    "qbs.approval.record",
})
ALLOWED_OPERATIONS = (
    READ_ONLY_OPERATIONS | SAFETY_OPERATIONS | APPROVAL_REQUIRED_OPERATIONS
)

EMOJI_COMMANDS = {
    "🧭🔬": "qbs.job.create",
    "🧬🔎": "qbs.persona.search",
    "🧠👥": "qbs.team.propose",
    "📚🧾": "qbs.evidence.append",
    "🧪📐": "qbs.review.submit",
    "🏗️📦": "qbs.artifact.propose",
    "📊📍": "qbs.job.get",
    "✋🛑": "qbs.job.stop",
    "🙋✅": "qbs.approval.record",
}


def _error(request_id: str | None, code: str, message: str) -> dict[str, Any]:
    return {
        "protocol": PROTOCOL_VERSION,
        "request_id": request_id,
        "ok": False,
        "error": {"code": code, "message": message},
    }


def resolve_command(command: str) -> str:
    """Resolve a registered emoji alias or canonical operation; never eval."""
    if command in EMOJI_COMMANDS:
        return EMOJI_COMMANDS[command]
    if command in ALLOWED_OPERATIONS:
        return command
    raise ValueError("command is not registered")


def handle_request(
    request: Any,
    dispatch: Callable[[str, dict[str, Any], str], dict[str, Any]] | None = None,
    approval_validator: Callable[[str, str, dict[str, Any]], bool] | None = None,
) -> dict[str, Any]:
    """Validate and route one request. Missing host/approval services fail closed."""
    if not isinstance(request, dict):
        return _error(None, "E_INVALID_REQUEST", "request must be a JSON object")

    request_id = request.get("request_id")
    if not isinstance(request_id, str) or not request_id or len(request_id) > 128:
        request_id = None
        return _error(request_id, "E_INVALID_REQUEST_ID",
                      "request_id must be a non-empty string of at most 128 characters")

    if set(request) - {"protocol", "request_id", "operation", "payload", "approval"}:
        return _error(request_id, "E_UNKNOWN_FIELD", "request contains an unsupported field")

    if request.get("protocol") != PROTOCOL_VERSION:
        return _error(request_id, "E_PROTOCOL_VERSION",
                      "protocol version does not match the supported version")

    operation = request.get("operation")
    if not isinstance(operation, str) or operation not in ALLOWED_OPERATIONS:
        return _error(request_id, "E_OPERATION_NOT_ALLOWED",
                      "operation is not in the QBS bridge allowlist")

    payload = request.get("payload")
    if not isinstance(payload, dict):
        return _error(request_id, "E_INVALID_PAYLOAD", "payload must be a JSON object")

    if operation in APPROVAL_REQUIRED_OPERATIONS:
        approval = request.get("approval")
        if not isinstance(approval, dict) or approval.get("approved") is not True:
            return _error(request_id, "E_HUMAN_APPROVAL_REQUIRED",
                          "this operation requires an explicit human approval record")
        approval_id = approval.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id:
            return _error(request_id, "E_APPROVAL_INVALID",
                          "approval_id must be a non-empty string")
        try:
            verified = approval_validator is not None and approval_validator(
                approval_id, operation, payload
            )
        except Exception:
            verified = False
        if not verified:
            return _error(request_id, "E_APPROVAL_UNVERIFIED",
                          "approval could not be verified by the QBS host")

    if dispatch is None:
        return _error(request_id, "E_HOST_NOT_CONNECTED",
                      "no QBS host adapter is connected; no action was performed")

    try:
        result = dispatch(operation, payload, request_id)
    except Exception:
        return _error(request_id, "E_HOST_FAILURE",
                      "the QBS host adapter failed; details were withheld")

    if not isinstance(result, dict):
        return _error(request_id, "E_INVALID_HOST_RESULT",
                      "QBS host adapter must return a JSON object")

    return {
        "protocol": PROTOCOL_VERSION,
        "request_id": request_id,
        "ok": True,
        "result": result,
    }


def serve_stdio(
    dispatch: Callable[[str, dict[str, Any], str], dict[str, Any]] | None = None,
    approval_validator: Callable[[str, str, dict[str, Any]], bool] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
) -> None:
    """Serve bounded JSONL requests over stdio; no sockets or shell are opened."""
    source = stdin if stdin is not None else sys.stdin
    sink = stdout if stdout is not None else sys.stdout
    for line in source:
        if len(line.encode("utf-8")) > MAX_LINE_BYTES:
            response = _error(None, "E_REQUEST_TOO_LARGE", "request exceeds 1 MiB")
        else:
            try:
                request = json.loads(line)
            except (json.JSONDecodeError, UnicodeError):
                response = _error(None, "E_INVALID_JSON", "request is not valid JSON")
            else:
                response = handle_request(request, dispatch, approval_validator)
        sink.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
        sink.flush()


if __name__ == "__main__":
    # Intentionally disconnected by default. A host adapter must be injected by
    # an explicit embedding application; standalone use cannot mutate QBS state.
    serve_stdio()
