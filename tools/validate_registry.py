#!/usr/bin/env python3
"""Validate SHUSHOS registry JSON using only Python's standard library."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "registry" / "vocabulary.json"
CAPS = ROOT / "registry" / "capabilities.json"


def load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError("missing file: " + str(path.relative_to(ROOT))) from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{path.relative_to(ROOT)}:{exc.lineno}:{exc.colno}: {exc.msg}"
        ) from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path.relative_to(ROOT)}: top-level JSON value must be an object")
    return data


def validate_data(vocab: Any, caps: Any) -> list[str]:
    """Return all registry schema errors without raising on malformed input."""
    errors: list[str] = []
    if not isinstance(vocab, dict):
        errors.append("vocabulary: top-level value must be an object")
        vocab = {}
    if not isinstance(caps, dict):
        errors.append("capabilities: top-level value must be an object")
        caps = {}

    entries = vocab.get("entries")
    if not isinstance(entries, list):
        errors.append("vocabulary: entries must be a list")
        entries = []
    vocab_ids: list[str] = []
    aliases: dict[str, list[str]] = {}
    for index, entry in enumerate(entries):
        label = f"vocabulary entry {index}"
        if not isinstance(entry, dict):
            errors.append(f"{label}: must be an object")
            continue
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not entry_id.strip():
            errors.append(f"{label}: id must be a non-empty string")
        else:
            vocab_ids.append(entry_id)
        for field in ("symbol", "category", "meaning", "platform"):
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{entry_id or label}: {field} must be a non-empty string")
        symbol = entry.get("symbol")
        if isinstance(symbol, str) and symbol:
            aliases.setdefault(symbol, []).append(entry_id if isinstance(entry_id, str) else label)
    if len(vocab_ids) != len(set(vocab_ids)):
        errors.append("duplicate vocabulary canonical IDs")

    contracts = caps.get("capabilities")
    if not isinstance(contracts, list):
        errors.append("capabilities: capabilities must be a list")
        contracts = []
    allowed_raw = caps.get("status_values", [])
    if not isinstance(allowed_raw, list) or any(not isinstance(x, str) for x in allowed_raw):
        errors.append("capabilities: status_values must be a list of strings")
        allowed: set[str] = set()
    else:
        allowed = set(allowed_raw)

    cap_ids: list[str] = []
    required = ("version", "inputs", "outputs", "implementation", "permissions", "platforms", "status")
    for index, cap in enumerate(contracts):
        label = f"capability {index}"
        if not isinstance(cap, dict):
            errors.append(f"{label}: must be an object")
            continue
        cid = cap.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"{label}: id must be a non-empty string")
            cid = label
        else:
            cap_ids.append(cid)
        for field in required:
            if field not in cap:
                errors.append(f"{cid}: missing {field}")
        version = cap.get("version")
        if not isinstance(version, str) or not version.strip():
            errors.append(f"{cid}: version must be a non-empty string")
        status = cap.get("status")
        if not isinstance(status, str) or status not in allowed:
            errors.append(f"{cid}: invalid status")
        if status == "tested":
            tests = cap.get("tests")
            if not isinstance(tests, dict) or tests.get("status") not in ("passed", "passed_with_notes"):
                errors.append(f"{cid}: tested status requires passing tests")
        for field in ("inputs", "outputs"):
            if not isinstance(cap.get(field), dict):
                errors.append(f"{cid}: {field} must be an object")
        for field in ("permissions", "platforms"):
            value = cap.get(field)
            if not isinstance(value, list) or not value or any(not isinstance(x, str) or not x for x in value):
                errors.append(f"{cid}: {field} must be a non-empty list of strings")
        if not isinstance(cap.get("implementation"), str) or not cap["implementation"].strip():
            errors.append(f"{cid}: implementation must be a non-empty string")

    if len(cap_ids) != len(set(cap_ids)):
        errors.append("duplicate capability IDs")

    return errors


def main() -> int:
    try:
        vocab = load(VOCAB)
        caps = load(CAPS)
    except ValueError as exc:
        print("ERROR:", exc, file=sys.stderr)
        return 1

    errors = validate_data(vocab, caps)
    if errors:
        for error in errors:
            print("ERROR:", error, file=sys.stderr)
        return 1

    entries = vocab["entries"]
    contracts = caps["capabilities"]
    aliases: dict[str, list[str]] = {}
    for entry in entries:
        aliases.setdefault(entry["symbol"], []).append(entry["id"])
    collisions = {symbol: targets for symbol, targets in aliases.items() if len(targets) > 1}
    print(f"OK: {len(entries)} vocabulary entries; {len(contracts)} capability contracts.")
    if collisions:
        print(f"NOTICE: {len(collisions)} reused emoji aliases; resolver must disambiguate by namespace/context.")
        for symbol, targets in sorted(collisions.items()):
            print(f"  {symbol}: {', '.join(targets)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
