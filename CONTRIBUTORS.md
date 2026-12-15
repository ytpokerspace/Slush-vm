# Contributors and attribution

## Project leadership

- **William Gunnell Cox** — founder, architect, and project lead.

## Emoji-language collaboration

- **Nathaniel Baker Rudd** — co-creator and contributor to the broader emoji-language work, including emoji coding, EmojiGlyphics integration, and symbolic visual-language design.

This attribution records the collaboration and contributor credit supplied by the project lead. It does not assign exclusive authorship of every file, commit, registry entry, benchmark, or implementation to either contributor. File-level and commit-level authorship remains determined by the relevant source history and documented contributions.

## Repository-specific contribution map

The following locations implement or document the emoji-native language concepts in this repository. They are listed as relevant project areas, **not as a claim that Nathaniel personally authored each file**:

| Area | Repository path | What it contains |
|---|---|---|
| Emoji vocabulary | `registry/vocabulary.json` | Emoji symbols, canonical IDs, categories, meanings, platform scope, and alias-resolution rules. |
| Workflow aliases | `registry/workflow_aliases.json` | Explicit namespace-scoped emoji aliases for the offline workflow demo. |
| Alias resolution | `tools/workflow_engine.py` | Resolves emoji aliases to exact canonical capability IDs and versions. |
| C dispatch reference | `c/shush_capability_vm.c` | Validates namespace, symbol, canonical ID, version, permissions, and capability status. |
| Language specification | `docs/SHUSHOS_SPEC.md` | Describes the proposed emoji-native surface language and runtime architecture. |
| Workflow documentation | `docs/WORKFLOW_ENGINE.md` | Documents vocabulary-backed alias resolution and failure behavior. |
| Benchmark protocol | `docs/BENCHMARK_PROTOCOL.md` | Defines comparison of conventional instructions, emoji shorthand, and semantic references. |

## Broader ecosystem attribution

The broader collaboration also includes the AIC emoji subsystem and EmojiGlyphics integration discussed in the project's design history. Those artifacts are not present in this repository snapshot, so they are credited here as broader project contributions without pretending that this repository contains their implementation. When those source files are added or their repository is identified, add direct file links and preserve their original history.

## License

This repository remains licensed under **GNU GPL v3.0 or later (GPL-3.0-or-later)** as stated in `LICENSE`. This attribution update does not change the repository license to MIT or relicense any contributor's work. Preserve all existing license and copyright notices.
