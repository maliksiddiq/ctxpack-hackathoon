# PROMPTS.md — 5 most significant prompts used during the build

## 1. Bootstrap instruction to orchestrator
- **Phase:** 1
- **Context:** Initialising the build from SPEC.md
- **Prompt summary:** "Read SPEC.md completely, bootstrap .agents/ folder and PLAN.md, then execute the phase-gated plan."
- **Analysis:** This is the overarching prompt that drives the entire build. It references SPEC.md as the single source of truth and delegates via the sub-agent structure. Key success factor: the agent must not re-derive decisions already made in SPEC.md.

## 2. Phase-gated implementation execution
- **Phase:** 1–6
- **Context:** Implementing the full ctxpack pipeline across all modules
- **Prompt summary:** "Follow phase-gated plan in order: create skeleton, wire end-to-end, implement ranking/noise/truncation, add determinism, tree overview, tests."
- **Analysis:** The phase-gated approach prevented scope-creep — each phase had a clear gate check. Modules were built per the ownership table, and the orchestrator checked spec conformance after each sub-agent's work.

## 3. Budget-overrun debugging
- **Phase:** 2
- **Context:** packer.py header estimation was too optimistic, causing bundle to exceed budget
- **Prompt summary:** "Fix budget overrun — make header and per-file overhead estimation conservative."
- **Analysis:** The root cause was the packer using a shorter placeholder header than the formatter's actual header. Fix: estimate_header_cost uses the real task+budget with a buffer; estimate_per_file_overhead uses a conservative estimate including content placeholder.

## 4. Circular import resolution
- **Phase:** 1
- **Context:** packer.py imported from formatter.py which imported from packer.py
- **Prompt summary:** "Break circular import by moving shared dataclasses to types.py."
- **Analysis:** PackedFile and PackResult were defined in packer.py but also needed by formatter.py. Extracting them to types.py broke the cycle cleanly. Documented as a deviation in AGENTS.md.

## 5. Determinism and test hardening
- **Phase:** 4–6
- **Context:** Ensuring repeatable output and comprehensive test coverage
- **Prompt summary:** "Add determinism checks, repeat-run test, and fixtures for all §15 scenarios."
- **Analysis:** Verified all module outputs are sorted before iteration. Added 20 tests covering CLI errors, noise detection, manifest schema, determinism, and edge cases. Repeat-run test confirmed byte-identical output.
