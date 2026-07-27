# AGENTS.md — agent and skill structure used to build ctxpack

This file documents the actual agent/sub-agent/skill structure used during the build of `ctxpack`, as specified in §2 of `SPEC.md`. It doubles as the required "context engineering artifact."

## Orchestrator
- **File:** `.agents/orchestrator.md`
- **Role:** Hands out work based on the phase-gated plan; performs spec-conformance checks; never writes `ctxpack/` code.
- **Owns:** `docs/PLAN.md`, phase-gating decisions

## Sub-agents

| Sub-agent | File | Owns (read/write) | Follows SPEC §§ | Loads skills |
|---|---|---|---|---|
| core-builder | `.agents/core-builder.md` | `cli.py`, `walker.py`, `tokenizer.py`, `bundler.py`, `formatter.py`, `manifest.py`, `types.py` | §4, §5, §9, §10, §11 | `token-counting.md`, `determinism-checklist.md` |
| ranking-specialist | `.agents/ranking-specialist.md` | `ranker.py` | §7 | `ranking-scoring.md`, `determinism-checklist.md` |
| noise-safety-specialist | `.agents/noise-safety-specialist.md` | `noise.py`, `packer.py` | §8, §9, §14 | `noise-detection.md`, `truncation.md` |
| test-engineer | `.agents/test-engineer.md` | `tests/` only | §15 | all skills |
| docs-agent | `.agents/docs-agent.md` | `AGENTS.md`, `docs/PROMPTS.md`, `docs/JOURNAL.md`, keeps `README.md` accurate | §2 (Phase 9–10) | none |

## Skills

| Skill | File | Derived from SPEC § |
|---|---|---|
| token-counting | `.agents/skills/token-counting.md` | §4 |
| noise-detection | `.agents/skills/noise-detection.md` | §8 |
| ranking-scoring | `.agents/skills/ranking-scoring.md` | §7 |
| truncation | `.agents/skills/truncation.md` | §9 |
| determinism-checklist | `.agents/skills/determinism-checklist.md` | §13 |

## Deviations from SPEC.md architecture
- `types.py` was added to `ctxpack/` during implementation to break a circular import between `packer.py` and `formatter.py`. This was not in the original §11 module list but is a shared dataclass file (PackedFile, PackResult) that both modules import. It is owned by core-builder alongside the other core modules.
- `PackedFile` and `PackResult` dataclasses were moved from `packer.py` to `types.py`.

## Coordination
- Orchestrator invokes sub-agents per phase in §3.
- Sub-agents update `docs/PLAN.md` after completing work.
- `docs/PLAN.md` is the shared surface — no sub-agent needs another's conversation history.
- Test failures routed back to owning sub-agent via `docs/PLAN.md`.
