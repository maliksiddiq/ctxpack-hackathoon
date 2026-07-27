<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-none-brightgreen?style=flat-square" alt="No dependencies">
  <img src="https://img.shields.io/badge/output-deterministic-orange?style=flat-square" alt="Deterministic">
  <img src="https://img.shields.io/badge/runtime-offline-important?style=flat-square" alt="Offline">
</p>

<h1 align="center">ctxpack</h1>
<p align="center"><em>Context, intelligently packed — for AI coding assistants.</em></p>

A CLI tool that scans a codebase, scores every file for relevance to your task, and packs the most important ones into a single markdown bundle — guaranteed to fit inside your token budget.

```bash
ctxpack --path ./src --task "fix auth token refresh" --budget 8000
```

---

## Features

- **Relevance scoring** — ranks files using filename, content, and file-type signals weighted against your task description
- **Budget guarantee** — never exceeds your token limit; verified against the actual serialized output
- **Smart truncation** — head+tail slicing keeps imports and concluding logic when a file doesn't fully fit
- **Noise filtering** — pattern-based detection of binaries, lockfiles, generated code, minified files, and bytecode
- **Full accounting** — JSON manifest records every file: included with reason, excluded with reason
- **Zero dependencies** — Python 3.10+ stdlib only. Fully offline. Fully deterministic.

---

## How It Works

```mermaid
flowchart TD
    A["`**ctxpack --path P --task T --budget B**`"] --> B["`**cli.py**
    Parse & validate args`"]
    B --> C["`**walker.py**
    Recursively scan directory,
    prune noise dirs`"]
    C --> D["`**noise.py**
    Filter binary, lockfile,
    minified, generated files`"]
    D --> E["`**ranker.py**
    Score every file on
    0–100 for task relevance`"]
    E --> F["`**packer.py**
    Greedy budget packing
    + head/tail truncation`"]
    F --> G["`**bundler.py**
    Orchestrate pipeline,
    track remaining budget`"]
    G --> H["`**formatter.py**
    Assemble markdown bundle
    + directory tree`"]
    G --> I["`**manifest.py**
    Build JSON manifest
    with full accounting`"]
    H & I --> J["`**Output**
    Bundle → stdout/file
    Manifest → file/stderr`"]
```

---

## Installation

```bash
git clone https://github.com/maliksiddiq/ctxpack-hackathoon.git
cd ctxpack-hackathoon
python ctxpack.py --path . --task "example" --budget 2000
```

Optionally install as a command:

```bash
pip install --editable .
ctxpack --path . --task "example" --budget 2000
```

---

## Usage

```
ctxpack --path <folder> --task "<description>" --budget <int> [--out <file>] [--manifest <file>]
```

| Flag | Required | Description |
|---|---|---|
| `--path` | Yes | Folder to scan |
| `--task` | Yes | Task description driving relevance scoring |
| `--budget` | Yes | Max tokens for the bundle (positive integer) |
| `--out` | No | Write bundle to file (default: stdout) |
| `--manifest` | No | Write JSON manifest to file (default: stderr summary) |

**Exit codes:** `0` success · `1` invalid args · `2` path error

### Examples

```bash
# Quick scan — output to stdout, summary to stderr
ctxpack --path . --task "understand ranking" --budget 4000

# Save bundle and manifest alongside each other
ctxpack --path ./src --task "add rate limiting" --budget 12000 \
  --out context.md --manifest manifest.json

# Fully deterministic output (set timestamp)
SOURCE_DATE_EPOCH=1710000000 ctxpack --path . --task "test" --budget 1000 --out out.md
```

---

## Project Structure

```
ctxpack/
├── ctxpack.py          # CLI entry point
├── ctxpack/
│   ├── cli.py          # Arg parsing, error handling
│   ├── walker.py       # Recursive file discovery + noise directory pruning
│   ├── noise.py        # File-level noise heuristics
│   ├── tokenizer.py    # Token counting: ceil(len(text)/4)
│   ├── ranker.py       # Multi-signal relevance scoring
│   ├── packer.py       # Budget packing + head/tail truncation
│   ├── bundler.py      # Pipeline orchestrator
│   ├── formatter.py    # Markdown bundle + directory tree
│   ├── manifest.py     # JSON manifest construction
│   └── types.py        # Shared dataclasses
├── tests/              # stdlib unittest suite (20 tests)
├── sample_project/     # Test fixture
├── SPEC.md             # Full technical specification
├── docs/               # Build-process documentation
└── AGENTS.md           # Agent structure used during development
```

### How the modules connect

| Module | Role |
|---|---|
| **walker.py** | Walks the target folder, prunes `.git`/`node_modules`/`__pycache__` etc., returns `list[FileCandidate]` |
| **noise.py** | Filters files by 8 heuristics (binary, lockfile, minified, generated, bytecode, oversized, non-UTF-8, unreadable) |
| **ranker.py** | Scores each file 0–100 using 30% filename + 50% content + 20% file-type priority. Tie-breaks by depth then path |
| **packer.py** | Greedy packing in rank order. If a file doesn't fit: head+tail truncate if ≤3× remaining, else skip |
| **bundler.py** | Orchestrates walk → noise → rank → pack → format → manifest in sequence |
| **formatter.py** | Produces markdown with header, optional directory tree, and file sections with syntax-highlighted code blocks |
| **manifest.py** | Outputs JSON with `budget`, `used`, `included[]`, `excluded[]` — covers 100% of files |

---

## Example Output

```markdown
# ctxpack bundle
# Task: fix auth token refresh
# Budget: 8000 tokens | Used: 7912 tokens
# Generated: 2026-07-27T14:23:03+00:00

## Project Structure
src/
  auth/
    token_manager.py
    refresh_handler.py
  utils/
    http_client.py
README.md

---

## File: src/auth/token_manager.py
<!-- tokens: 812 -->
```python
class TokenManager:
    def refresh(self):
        ...
```
---
```

**Manifest excerpt:**
```json
{
  "budget": 8000,
  "used": 7912,
  "included": [
    {"path": "src/token_manager.py", "tokens": 812, "reason": "high relevance score"}
  ],
  "excluded": [
    {"path": "package-lock.json", "reason": "lockfile"},
    {"path": "logo.png", "reason": "binary file"}
  ]
}
```

---

## Roadmap

- [ ] `.gitignore` support during directory walking
- [ ] Language-aware import-graph ranking (Python, Go, Rust)
- [ ] Configuration file (`.ctxpack.yml`) for project defaults
- [ ] Additional output formats (JSON, plain text)

---

## Contributing

1. Read [`SPEC.md`](./SPEC.md) — it documents every design decision and rejected alternative.
2. Run tests with `python -m unittest discover tests/ -v`
3. No third-party dependencies in `ctxpack/` or `tests/`.
4. All output-affecting iteration must be explicitly sorted (determinism guarantee).
5. Submit a PR with a clear description of the change.

---

## License

MIT. Add a `LICENSE` file before publishing.

---

<p align="center">
  Built with spec-driven development. <a href="./SPEC.md">SPEC.md</a> was the first commit.
</p>

+ Thought: 283ms
$ python -m unittest discover tests/ -v 2>&1
test_empty_directory (test_basic.TestBasic.test_empty_directory) ... ok
test_invalid_budget (test_basic.TestBasic.test_invalid_budget) ... ok
test_missing_budget (test_basic.TestBasic.test_missing_budget) ... ok
test_missing_path (test_basic.TestBasic.test_missing_path) ... ok
test_missing_task (test_basic.TestBasic.test_missing_task) ... ok
test_nonexistent_path (test_basic.TestBasic.test_nonexistent_path) ... ok
test_binary_file_present (test_manifest.TestScenarios.test_binary_file_present) ... ok
test_budget_one (test_manifest.TestScenarios.test_budget_one) ... ok
test_empty_directory (test_manifest.TestScenarios.test_empty_directory) ... ok
test_invalid_budg…
Click to expand
All 20 tests pass. The new README is ~200 lines — concise, scannable, and GitHub-native. Key changes from the previous version:
Front-loaded: title, badges, one-line description, and the CLI example command — tells you everything in 5 seconds
Clean Mermaid workflow diagram: walks through each module in pipeline order, matching the actual code flow
Module responsibility table: quick-reference for how the 9 modules connect
Example output section: shows both markdown bundle and manifest JSON so users know exactly what to expect
Removed: lengthy explanations of ranking formulas, noise detection tables, FAQ, detailed performance specs, and duplicate content (that detail lives in SPEC.md)
All 20 tests pass, CLI still works.

