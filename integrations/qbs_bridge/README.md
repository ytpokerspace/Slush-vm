# QBS Bridge for SHUSHOS

Copyright (c) 2026 William Gunnell Cox  
SPDX-License-Identifier: GPL-3.0-or-later

## Purpose

This package is the narrow interface between SHUSHOS and the shared QBS
research workforce. It is a transport and validation boundary, not a second
research orchestrator and not a QBS database.

The bridge is deliberately dependency-free and works with Python 3.11+,
including Termux. It uses JSON Lines over standard input/output. It opens no
network connection, runs no shell commands, loads no plugins, and performs no
research by itself.

## Separation of responsibilities

- **QBS** owns persona records, team proposals, research jobs, evidence,
  reviews, artifact versions, approval records, audit history, and stop state.
- **SHUSHOS / Slush-vm** owns emoji command resolution and its capability
  runtime. This adapter converts approved canonical requests to the QBS
  protocol; it does not import QBS internals.
- **EMOJI∞** remains a separate language/runtime. It may use the same protocol
  later through its own adapter; this package does not import EMOJI∞ code.

## Protocol

See [protocol.schema.json](protocol.schema.json). Every request carries
protocol, request_id, operation, and an object-valued payload.
Responses preserve request_id and return either result or a structured error.

The bridge allowlist is intentionally small:

| Operation | Gate |
|---|---|
| qbs.persona.search | Read-only |
| qbs.team.propose | Proposal only; no agent is started |
| qbs.job.get | Read-only |
| qbs.job.stop | Safety operation; never blocked by approval |
| qbs.job.create | Verified human approval required |
| qbs.evidence.append | Verified human approval required |
| qbs.review.submit | Verified human approval required |
| qbs.artifact.propose | Verified human approval required |
| qbs.approval.request | Verified human approval required |
| qbs.approval.record | Verified human approval required |

The host must inject both a dispatch function and, for gated operations, an
approval validator. A request cannot perform a write merely by setting
approved: true: the host must verify the approval ID against QBS state.
With no host connected, every request fails closed with
E_HOST_NOT_CONNECTED.

## Emoji aliases

Aliases are presentation syntax, not executable code. The bridge maps only
these exact strings to canonical operations:

- 🧭🔬 — create research job (approval gated)
- 🧬🔎 — search personas
- 🧠👥 — propose a team (does not start workers)
- 📚🧾 — append evidence (approval gated)
- 🧪📐 — submit review (approval gated)
- 🏗️📦 — propose artifact (approval gated)
- 📊📍 — get job status
- ✋🛑 — stop a job
- 🙋✅ — record approval (approval gated)

Unknown commands are rejected. No string is evaluated as code.

## Local smoke test

From the repository root:

~~~sh
python3 -m unittest discover -s integrations/qbs_bridge/tests -v
~~~

Run the disconnected JSONL boundary:

~~~sh
python3 integrations/qbs_bridge/qbs_bridge.py
~~~

It will accept JSONL input but cannot reach or change QBS state without an
explicit host adapter. This is intentional.

## Current implementation boundary

Implemented here: protocol version check, operation allowlist, payload shape
check, bounded JSONL input, request correlation, exact emoji alias mapping,
approval verification hook, structured errors, and disconnected-by-default
behavior.

Not implemented here: QBS persistence, persona selection, job scheduling,
external research, worker execution, network transport, retries, durable
idempotency, or user-interface approval prompts. Those belong to QBS or to a
separately reviewed host integration.

## ARC isolation

This integration contains no ARC-specific code, dependency, command,
benchmark, fixture, or adapter. Solver research belongs in its own workspace
and is not a Slush-vm capability family.
