# SHUSHOS research capability runtime (solver-independent)

## Scope

This package extracts reusable, non-solver capabilities from an earlier
unified-runtime prototype. It intentionally contains no solver adapter,
solver dependency, benchmark, fixture, import, or command.

The runtime is a Python 3.11+ host-side MCP stdio server. It is not a native
SHUSH parser or bytecode VM. It uses only the Python standard library.

## Included capabilities

| Capability | Behavior | Important limit |
|---|---|---|
| QBS hypothesis ranking | Validates separate metrics and computes non-dominated Pareto fronts | No aggregate probability or calibrated likelihood |
| Glyphic path creation | Versioned event records and SHA-256 evidence integrity | Not lossless compression |
| Glyphic retrieval | Tag Jaccard matching | Not embedding-based semantic search |
| Glyphic hybridization | Suffix/prefix event stitching | Output remains an unverified hypothesis |
| CSC-LCH ingest | Preserves source bytes and SHA-256; validates graph references | Caller supplies graph nodes and ranges |
| CSC-LCH compression | Active views and lazy stubs with byte accounting | Source remains stored; active-context reduction is not total-storage reduction |
| CSC-LCH hydration | Tag-ranked graph traversal with byte budget and hop limit | Byte-range selection, not semantic retrieval |
| CSC-LCH reconstruction | Exact source bytes after SHA-256 verification | Integrity check does not establish correctness of source |

## Run locally

~~~sh
python -m compileall -q runtime
PYTHONPATH=runtime python -m unittest discover -s runtime/tests -v
python runtime/shushos_runtime.py
~~~

The server communicates using newline-delimited JSON-RPC on standard input and
output. Keep stdout reserved for protocol messages. No network, shell, or
arbitrary Python execution tool is exposed.

## Safety and evidence boundaries

- Capability names map to fixed functions; unknown names fail closed.
- Inputs are validated and failures use stable error codes.
- Data is passed explicitly in tool arguments/results; this prototype does not
  silently persist a hidden database.
- Glyphic hybrids are hypotheses until independently tested.
- CSC-LCH preserves the original source bytes and verifies hashes before
  hydration/reconstruction.
- QBS metrics remain separate; Pareto rank is not a probability.
- The runtime is a host-side capability server, not the complete SHUSH VM.

## License and attribution

The files in this runtime directory are Copyright (c) 2026 William Gunnell
Cox and licensed under MIT. This scoped license does not relicense the root
Slush-vm repository, its GPL-3.0-or-later files, or separately maintained
projects.
