# Emoji work attribution and implementation map

**Project:** Slush-vm / SHUSHOS  
**Project founder, architect, and lead:** William Gunnell Cox  
**Emoji-language co-creator and contributor:** Nathaniel Baker Rudd

## Attribution scope

Nathaniel Baker Rudd is credited for contributions to the broader emoji-language work:
- Emoji coding and symbolic representation.
- EmojiGlyphics integration.
- Symbolic visual-language design.

This is a contributor/co-creator acknowledgment based on the project lead's prior confirmation. It is not a blanket claim that Nathaniel authored every SHUSHOS source file or every item in the current repository.

## Implementation map in this repository

The following files are the concrete SHUSHOS implementation surfaces that use or define emoji language constructs:

1. `registry/vocabulary.json` — maps symbols to canonical language/type/operator/compiler/runtime/control/diagnostic IDs.
2. `registry/workflow_aliases.json` — defines explicit workflow aliases and exact capability versions.
3. `tools/workflow_engine.py` — resolves aliases in a declared namespace and rejects ambiguous or mismatched references.
4. `c/shush_capability_vm.c` — standalone C dispatcher validates symbol, namespace, canonical ID, version, status, permission, and typed argument.
5. `docs/SHUSHOS_SPEC.md` — records proposed grammar/runtime semantics and distinguishes design from implementation.
6. `docs/WORKFLOW_ENGINE.md` — documents actual offline resolver behavior and limitations.
7. `docs/BENCHMARK_PROTOCOL.md` and `docs/RUN_LIVE_BENCHMARK.md` — define how emoji shorthand and semantic references are evaluated against conventional prompts.

**Important authorship boundary:** these are repository components related to the collaborative emoji-language project. The attribution record does not assign each file or commit to Nathaniel without commit history or a specific contribution record. This prevents an inaccurate authorship claim while making the collaboration visible.

## Broader ecosystem

The AIC emoji subsystem (including the previously identified `AIC/emoji/` codec, pack/unpack/hash/grid, renderers, decoder, CLI, and conformance fixtures) and EmojiGlyphics integration are part of the broader contribution scope. They are not present in this repository snapshot. Add their exact repository paths and source links when that code is located; do not fabricate paths or imply the current SHUSHOS repository contains those modules.

## Licensing

The repository's existing license is **GNU GPL-3.0-or-later**. This file does not change that license. The separate Notion skill collection's MIT terms apply only to William Gunnell Cox-authored original material within that collection, subject to its third-party contribution exclusions. No new license is granted here to third-party material.
