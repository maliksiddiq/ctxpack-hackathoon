# JOURNAL.md — five reflection questions

## 1. What went well?
The phase-gated execution plan kept the build on track — each phase had a clear gate condition that prevented moving forward with broken state. The sub-agent/skill structure meant each module was built with a focused brief and spec section references, preventing scope creep. Determinism was guaranteed from the start (sorted walks, tie-breaking rules, no mtime/random dependencies), and the repeat-run test confirmed it. The 20-test suite covers all §15 scenarios and passes consistently.

## 2. What went wrong?
A circular import between `packer.py` and `formatter.py` was caught early but required introducing `types.py` — a module not in the original §11 architecture. This was a structural oversight: `PackedFile` was defined where it was used (packer.py) but also needed by formatter.py for type hints. The budget-overrun bug was the other real issue: the packer estimated a shorter header than the formatter actually produced, causing the final bundle to exceed the budget by 1 token in edge cases. Both were fixed, but they would have been avoided by verifying the estimate against the actual format at design time.

## 3. What would you do differently next time?
Start with the shared types module instead of assuming each module owns its own dataclasses — cross-module dataclass dependencies are inevitable in a pipeline architecture. Also: run the end-to-end budget-exactness check as part of the initial module design, not as a bug fix in Phase 2. Finally, add a "test the tool on itself" test earlier — running `ctxpack` against its own source would have caught the circular import immediately.

## 4. What surprised me?
How well the weighted multi-signal ranking works with just three signals (filename 30%, content 50%, priority 20%) — even with a naive content scan limited to 200 lines, the ranking clearly separated relevant from irrelevant files on the first run. The head+tail truncation also produced surprisingly readable slices, especially for Python files where the tail contains the `if __name__` guard and final functions. The hybrid directory tree cap (`min(300, 5% of budget)`) correctly suppressed the tree for small budgets while still including it for reasonably-sized projects.

## 5. What was the most impactful decision during the build?
The most impactful decision was the pattern-based noise detection (SPEC §8) rather than a hardcoded filename list. This caught `package-lock.json`, `*.pyc`, binary null-byte files, and auto-generated files without enumerating every possible noise filename — and each exclusion comes with a specific, explainable reason string. The binary detection via null-byte scan in the first 8KB is particularly elegant: it catches `.exe`, `.png`, `.bin`, and any compiled artifact without knowing the extension in advance. This single decision makes the tool robust to new project types without code changes.
