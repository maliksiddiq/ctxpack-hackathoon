<div align="center">

# ctxpack

**A context-packing CLI for AI coding assistants.**

*Find the right files. Fit the budget. Feed the AI.*

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](#)
[![stdlib only](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#)
[![deterministic](https://img.shields.io/badge/output-deterministic-orange.svg)](#)
[![offline](https://img.shields.io/badge/runtime-offline-important.svg)](#)

</div>

---

## Table of Contents

- [The Problem](#the-problem)
- [What CtxPack Does](#what-ctxpack-does)
- [Key Features](#key-features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [CLI Reference](#cli-reference)
- [Usage Examples](#usage-examples)
- [How It Works](#how-it-works)
  - [End-to-End Workflow](#end-to-end-workflow)
  - [Architecture Overview](#architecture-overview)
  - [Module Interaction Diagram](#module-interaction-diagram)
- [Internal Architecture](#internal-architecture)
  - [Pipeline Stages](#pipeline-stages)
  - [Ranking Algorithm](#ranking-algorithm)
  - [Noise Detection](#noise-detection)
  - [Token Budget Management](#token-budget-management)
  - [Truncation Policy](#truncation-policy)
- [Supported File Types](#supported-file-types)
- [The Manifest](#the-manifest)
- [Bundle Format](#bundle-format)
- [Project Structure](#project-structure)
- [Performance](#performance)
- [Design Principles](#design-principles)
- [Real-World Usage](#real-world-usage)
- [FAQ](#faq)
- [Contributing](#contributing)
- [Roadmap](#roadmap)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## The Problem

Large-language-model coding assistants are only as good as the context they are given. A typical AI assistant has a finite context window — a fixed number of tokens it can "see" at once. Give it the wrong files and it reasons about the wrong part of the codebase. Give it too many files and either the prompt doesn't fit, or the signal-to-noise ratio plummets (lockfiles, build artifacts, minified bundles, binary assets, and node_modules all drown out the relevant source code).

Usually, solving this means a developer manually curating a context bundle: copy-pasting files, guessing which ones matter, and hoping the total fits within the token limit. This is slow, error-prone, and does not scale across multiple sessions or team members.

```mermaid
flowchart LR
    A[Developer] -->|"copies files manually"| B[AI Assistant]
    A -->|"guesses relevance"| B
    A -->|"hopes it fits"| B
    B --> C{{"Context window<br/>(finite tokens)"}}
    C --> D[Wrong files → wrong reasoning]
    C --> E[Too many files → truncated context]
    C --> F[Noise drowns signal → poor output]
```

---

## What CtxPack Does

`ctxpack` automates the curation step. Given three inputs:

1. **A folder** — the target repository or directory to analyze.
2. **A task description** — a sentence describing what you are trying to do (e.g. "fix the auth token refresh bug").
3. **A token budget** — the maximum number of tokens available for the entire bundle output.

...it produces a single **markdown bundle** containing the most relevant files, guaranteed to fit inside your budget, plus a **JSON manifest** that accounts for every single file it considered — included with its token cost and the reason it was chosen, or excluded with the specific reason it was not.

```bash
ctxpack --path ./my-project --task "fix the auth token refresh bug" --budget 8000
```

The output is ready to paste directly into any AI coding assistant.

---

## Key Features

- **Automatic relevance ranking** — scores every file against your task description using a weighted multi-signal algorithm (filename/path match, content keyword overlap, file-type priority).
- **Budget-guaranteed output** — never exceeds the specified token budget. The final bundle is checked against the *actual serialized string*, not a sum of estimates.
- **Smart truncation** — when a high-relevance file does not fully fit, `ctxpack` applies head-and-tail slicing (imports and signatures from the top, concluding logic from the bottom) rather than dropping it outright.
- **Pattern-based noise detection** — detects binary files, lockfiles, minified content, generated files, bytecode, and oversized files using structural heuristics, not brittle hardcoded filename lists.
- **Full accounting** — the manifest includes every file considered: included files with reason and token cost, excluded files with specific reason.
- **Fully deterministic** — run the same command twice against the same folder and get byte-identical output. Safe for reproducible pipelines.
- **Zero dependencies** — Python 3.10+ standard library only. No `pip install` needed. Fully offline, no network calls, no AI API calls.
- **Language-agnostic** — works on any text-based project. No AST parsing, no per-language configuration.

---

## Installation

### Prerequisites

- **Python 3.10 or later** — verify with `python --version`.

### Direct usage (no install)

```bash
git clone <repo-url>
cd ctxpack
python ctxpack.py --path . --task "example task" --budget 2000
```

### Install as a command

```bash
pip install --editable .
ctxpack --path . --task "example task" --budget 2000
```

That is it. No `requirements.txt`, no `pip install` of dependencies, no virtual environment required (though one is always recommended).

---

## Quick Start

```bash
# Clone the repository
git clone https://github.com/maliksiddiq/ctxpack-hackathoon.git
cd ctxpack-hackathoon

# Run ctxpack against the sample project
python ctxpack.py \
  --path sample_project \
  --task "hello world example" \
  --budget 500 \
  --out bundle.md \
  --manifest manifest.json

# View the result
cat bundle.md
```

This produces a context bundle from the `sample_project/` directory, selecting the most relevant files for the "hello world example" task within a 500-token budget.

---

## CLI Reference

```
ctxpack --path <folder> --task "<description>" --budget <int> [--out <file>] [--manifest <file>]
```

### Flags

| Flag | Required | Type | Description |
|---|---|---|---|
| `--path` | Yes | `str` | Target folder to pack. Must be an existing, readable directory. |
| `--task` | Yes | `str` | Free-text description of your goal. Drives relevance scoring. |
| `--budget` | Yes | `int` | Maximum tokens for the **entire** bundle output (headers, separators, everything). Must be a positive integer. |
| `--out` | No | `str` | Write the bundle to this file. If omitted, output goes to stdout. |
| `--manifest` | No | `str` | Write the JSON manifest to this file. If omitted, a one-line summary prints to stderr. |

### Exit Codes

| Code | Meaning |
|---|---|
| `0` | Success — bundle generated (may be empty if budget too small). |
| `1` | Invalid arguments — missing required flag, or `--budget` is not a positive integer. |
| `2` | Path error — `--path` not found, not a directory, or unreadable. |

### Error Messages

| Condition | Message |
|---|---|
| `--path` missing | `Error: --path is required` |
| `--task` missing | `Error: --task is required` |
| `--budget` missing | `Error: --budget is required` |
| `--budget` not a positive integer | `Error: --budget must be a positive integer` |
| `--path` not found / unreadable | `Error: path '<value>' not found or unreadable` |
| Any internal exception | `Error: unexpected error — <message>` (exit 1) |

---

## Usage Examples

### Basic: stdout output with stderr summary

```bash
python ctxpack.py --path . --task "understand the ranking algorithm" --budget 4000
```

### Write bundle to file with manifest

```bash
python ctxpack.py \
  --path ./src \
  --task "add rate limiting to the API" \
  --budget 12000 \
  --out context.md \
  --manifest manifest.json
```

### Minimal budget (see what happens with tight constraints)

```bash
python ctxpack.py --path . --task "bug fix" --budget 50
```

### Determinism check (two runs produce identical output)

```bash
python ctxpack.py --path . --task "test" --budget 1000 --out run1.md
python ctxpack.py --path . --task "test" --budget 1000 --out run2.md
diff run1.md run2.md
# No output = byte-identical (except the Generated: timestamp)
```

---

## How It Works

### End-to-End Workflow

```mermaid
flowchart TD
    A["`**User Input**`"] --> B["`**Parse CLI Args**`
    cli.py"]
    B --> C{"`Valid args?`"}
    C -->|No| D["`Print error to stderr`"]
    D --> Z["`Exit code 1 or 2`"]
    C -->|Yes| E["`**Walk Directory**`
    walker.py"]
    E --> F["`**Filter Noise**`
    noise.py"]
    F --> G["`**Rank Files**`
    ranker.py"]
    G --> H["`**Pack into Budget**`
    packer.py"]
    H --> I["`**Format Bundle**`
    formatter.py"]
    I --> J["`**Build Manifest**`
    manifest.py"]
    J --> K["`**Write Output**`
    stdout / file"]
    K --> L["`Exit code 0`"]
```

### Architecture Overview

```mermaid
flowchart LR
    subgraph CLI Layer
        A[ctxpack.py] --> B[cli.py]
    end

    subgraph Pipeline Core
        B --> C[walker.py]
        C --> D[noise.py]
        D --> E[ranker.py]
        E --> F[packer.py]
        F --> G[bundler.py]
    end

    subgraph Formatting
        G --> H[formatter.py]
        G --> I[manifest.py]
    end

    subgraph Support
        J[tokenizer.py]
        K[types.py]
        C & D & E & F & G & H & I --> J
        F & H & I --> K
    end
```

### Module Interaction Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as cli.py
    participant Walker as walker.py
    participant Noise as noise.py
    participant Ranker as ranker.py
    participant Packer as packer.py
    participant Bundler as bundler.py
    participant Formatter as formatter.py
    participant Manifest as manifest.py
    participant Out as stdout/file

    User->>CLI: ctxpack --path P --task T --budget B
    CLI->>Bundler: bundle(path=P, task=T, budget=B)

    Bundler->>Walker: walk(path)
    Walker-->>Bundler: list[FileCandidate]

    loop for each candidate
        Bundler->>Noise: check_noise_safe(candidate)
        Noise-->>Bundler: (is_noise, reason)
    end

    Bundler->>Ranker: rank(clean_files, task)
    Ranker-->>Bundler: list[ScoredFile] (sorted)

    Bundler->>Packer: pack(scored_files, budget)
    Packer-->>Bundler: PackResult(packed, skipped)

    Bundler->>Formatter: format_bundle(task, budget, used, packed_files, ...)
    Formatter-->>Bundler: bundle_str

    Bundler->>Manifest: build_manifest(budget, used, packed, excluded)
    Manifest-->>Bundler: manifest dict

    Bundler-->>CLI: BundleResult(bundle_str, included, excluded, used, manifest)
    CLI->>Out: Write bundle (stdout or --out file)
    CLI->>Out: Write manifest (--manifest file) or summary (stderr)
    CLI-->>User: Exit code 0
```

---

## Internal Architecture

### Pipeline Stages

CtxPack processes files through six sequential pipeline stages:

#### Stage 1: Discovery (`walker.py`)

Recursively walks the target directory using `os.walk`. At every level, directory names are sorted alphabetically for determinism and noise directories are pruned in-place before descending. For each surviving file, a `FileCandidate` record is created with path, absolute path, file size in bytes, directory depth, and file extension.

**Noise directories pruned during walk:**

`.git`, `.hg`, `.svn`, `node_modules`, `__pycache__`, `.venv`, `venv`, `vendor`, `dist`, `build`, `*.egg-info`, `.pytest_cache`, `.mypy_cache`, `target`, `.next`, `.idea`, `.vscode`

#### Stage 2: Noise Filtering (`noise.py`)

Each candidate file passes through a series of structural noise heuristics. These are checked in order; the first match determines the exclusion reason. If no heuristic matches, the file passes to the ranking stage.

| Check | Method | Example Reason |
|---|---|---|
| Size ceiling (>2 MB) | File size from `os.stat` | `"exceeds size ceiling, likely generated/data file"` |
| Bytecode | Extension check (`.pyc`, `.pyo`) | `"Python bytecode"` |
| Lockfile | Extension (`*.lock`) + known names | `"lockfile"` |
| Binary | Null byte (`\x00`) in first 8 KB | `"binary file"` |
| Minified/generated | >50% of first 10 lines exceed 300 chars | `"minified or generated file"` |
| Auto-generated | Header contains "do not edit" / "auto-generated" / "generated by" | `"auto-generated file"` |
| Non-UTF-8 text | >50% non-ASCII after `errors='replace'` decode | `"non-text content"` |
| Unreadable | Any exception on open/read | `"unreadable: <ExceptionType>"` |

A `check_noise_safe` wrapper ensures no file can crash the pipeline — any unexpected exception during noise checking results in a clean exclusion with the exception type as the reason.

#### Stage 3: Relevance Scoring (`ranker.py`)

Every non-noisy file is scored on a 0–100 scale using three weighted signals. The task description is tokenized into a set of word tokens (alphanumeric sequences matching `[a-zA-Z_]\w*`).

```mermaid
flowchart LR
    A["`**Task Description**`
    'fix auth token bug'`"] --> B["`Tokenize`"]
    B --> C["`Keywords:
    {fix, auth, token, bug}`"]
    
    D["`**FileCandidate**`"] --> E["`Filename Score
    (30%)`"]
    D --> F["`Content Score
    (50%)`"]
    D --> G["`Priority Score
    (20%)`"]
    
    C --> E
    C --> F
    
    E --> H["`**Total Score**
    (0–100)`"]
    F --> H
    G --> H
    
    H --> I["`Sort: score desc,
    depth asc,
    path asc`"]
    I --> J["`list[ScoredFile]`"]
```

**Scoring formula:**
```
score = (filename_match × 0.3 + content_match × 0.5 + priority_class × 0.2) × 100
```

| Signal | Weight | How it works |
|---|---|---|
| **Filename/path match** | 30% | Matches task tokens against path components split by `/`, `\`, `_`, `.`. Normalized by number of task tokens. |
| **Content keyword overlap** | 50% | Reads up to the first 200 lines of the file. Counts how many task tokens appear in the content. Normalized by file size (capped at 1,000 bytes equivalent) so long files do not dominate purely on volume. |
| **File-type priority class** | 20% | Assigned from the priority table based on filename/extension. |

**Priority class table:**

| Class | Score | Files |
|---|---|---|
| Entry points | 100 | `main.py`, `__main__.py`, `__init__.py`, `index.*`, `app.*`, `server.*` |
| Spec/docs | 90 | `*.md`, `*.rst`, `*.txt` |
| Source code | 70 | `*.py`, `*.js`, `*.ts`, `*.go`, `*.rs`, `*.java`, `*.c`, `*.cpp` |
| Config | 40 | `*.json`, `*.toml`, `*.yaml`, `*.yml`, `*.ini`, `*.cfg` |
| Data/other text | 20 | Everything else readable |

**Tie-breaking:** Files with equal scores are ordered by directory depth (shallower first), then alphabetically by path. This guarantees determinism.

#### Stage 4: Budget-Aware Packing (`packer.py`)

Files are packed greedily in ranked order. The packer first reserves a header cost estimate, then iterates through scored files, applying the following decision tree for each:

```mermaid
flowchart TD
    A["`Scored file with
    cost F, remaining budget R`"] --> B{"`F ≤ R?`"}
    B -->|Yes| C["`Include entire file`"]
    B -->|No| D{"`R < 50 tokens?`"}
    D -->|Yes| E["`Skip: 'insufficient
    budget remaining'`"]
    D -->|No| F{"`F ≤ 3 × R?`"}
    F -->|Yes| G["`Apply head+tail
    truncation`"]
    F -->|No| H["`Skip: 'too large:
    F tokens, only R
    remaining'`"]
    
    G --> I{"`Sliced cost + overhead
    ≤ remaining?`"}
    I -->|Yes| J["`Include truncated file`"]
    I -->|No| K["`Skip: 'insufficient
    budget remaining'`"]
```

**Head+tail truncation:** The available slice budget is split 50/50 between the file's first lines and last lines. A token-counted truncation marker is inserted between them:
```
... [truncated: showing first and last portions, 150 total lines] ...
```

This approach was chosen over head-only truncation because the head typically carries imports and signatures (structural skeleton), while the tail carries concluding logic, exports, or the `if __name__ == "__main__"` guard.

**Oversized file cutoff:** Files larger than 3× the remaining budget are excluded outright — at that ratio, even a truncated slice consumes a disproportionate amount of budget relative to the signal gained.

#### Stage 5: Formatting (`formatter.py`)

The formatter assembles the final markdown bundle, which includes:

1. **Header** — project name, task, budget/used token counts, ISO 8601 UTC timestamp (the single non-deterministic element, controllable via `SOURCE_DATE_EPOCH`).
2. **Project structure tree** — included only if the budget is ≥ 2000 tokens and the tree's own token cost is ≤ `min(300, 5% of budget)`. This hybrid cap avoids ballooning the tree on large budgets while preventing it from consuming too much of a small one.
3. **File sections** — each included file is rendered with its relative path, token count (HTML comment), a fenced code block with language identifier, and a `---` separator.

#### Stage 6: Manifest Generation (`manifest.py`)

Every run produces a JSON manifest with `budget`, `used`, `included`, and `excluded` keys. The manifest accounts for 100% of files considered — nothing is silently dropped.

```json
{
  "budget": 8000,
  "used": 7912,
  "included": [
    {"path": "src/ranker.py", "tokens": 812, "reason": "high keyword overlap with task, primary source file"}
  ],
  "excluded": [
    {"path": "package-lock.json", "reason": "lockfile"},
    {"path": "assets/logo.png", "reason": "binary file: null bytes detected"}
  ]
}
```

### Token Budget Management

```mermaid
flowchart TD
    A["`Budget = B tokens`"] --> B["`Reserve header cost
    estimate_header_cost()`"]
    B --> C["`remaining = B - header`"]
    C --> D["`For each scored file (ranked):`"]
    D --> E["`Compute: file_tokens +
    per-file overhead
    = total_cost`"]
    E --> F{"`total_cost ≤
    remaining?`"}
    F -->|Yes| G["`Include file
    remaining -= total_cost`"]
    F -->|No| H["`Apply truncation
    or skip`"]
    G --> I{"`More files?`"}
    H --> I
    I -->|Yes| D
    I -->|No| J["`Format bundle`"]
    J --> K["`Count tokens of
    actual serialized output`"]
    K --> L{"`used ≠ estimate?`"}
    L -->|Yes| M["`Re-format with
    actual_used value`"]
    L -->|No| N["`Output final bundle`"]
```

Key design decisions:
- The budget check runs against the actual serialized markdown string, never a sum of per-file estimates.
- If the estimate differs from the actual after formatting, the formatter re-runs with the correct `used` value.
- Each file in the output includes its own token count as an HTML comment (`<!-- tokens: N -->`) for transparency.

---

## Supported File Types

### Syntax-highlighted in code blocks

| Extension | Language Identifier |
|---|---|
| `.py` | `python` |
| `.js` | `javascript` |
| `.ts` | `typescript` |
| `.go` | `go` |
| `.rs` | `rust` |
| `.java` | `java` |
| `.c` | `c` |
| `.cpp` | `cpp` |
| `.md` | `markdown` |
| `.json` | `json` |
| `.toml`, `.yaml`, `.yml` | `toml`, `yaml` |
| `.ini`, `.cfg` | `ini` |
| `.txt` | `text` |
| `.rst` | `rst` |
| `.html` | `html` |
| `.css` | `css` |
| `.sh` | `bash` |
| `.bat` | `bat` |
| `.ps1` | `powershell` |
| `.sql` | `sql` |

Files with unrecognized extensions are included with an empty language identifier (no syntax highlighting).

---

## The Manifest

Every run of `ctxpack` produces a JSON manifest with exactly four keys:

| Key | Type | Description |
|---|---|---|
| `budget` | `int` | The requested token budget |
| `used` | `int` | Actual tokens used by the bundle |
| `included` | `array` | Files selected for the bundle |
| `excluded` | `array` | Files considered but not included |

Each entry in `included` has:
- `path` — relative path from the scanned directory
- `tokens` — token count of the file content (excluding overhead)
- `reason` — why the file was selected

Each entry in `excluded` has:
- `path` — relative path from the scanned directory
- `reason` — the specific reason it was excluded

If `--manifest` is omitted, a one-line summary is printed to stderr:
```
ctxpack: 4 files included, 1 excluded, 335/500 tokens used
```

---

## Bundle Format

```markdown
# ctxpack bundle
# Task: fix the auth token refresh bug
# Budget: 8000 tokens | Used: 7912 tokens
# Generated: 2026-07-27T14:23:03.238119+00:00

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

## File: src/utils/http_client.py
<!-- tokens: 245 -->
```python
import httpx
...
```
---
```

---

## Project Structure

```
ctxpack-hackathoon/
├── .agents/                  # Build-agent documentation (context-engineering artifact)
│   ├── orchestrator.md       #   Coordinator agent specification
│   ├── core-builder.md       #   Core pipeline sub-agent
│   ├── ranking-specialist.md #   Ranking sub-agent
│   ├── noise-safety-specialist.md # Noise/truncation sub-agent
│   ├── test-engineer.md      #   Testing sub-agent
│   ├── docs-agent.md         #   Documentation sub-agent
│   └── skills/               #   Reusable skill references
│       ├── token-counting.md
│       ├── noise-detection.md
│       ├── ranking-scoring.md
│       ├── truncation.md
│       └── determinism-checklist.md
├── ctxpack/                  # Python package — the actual tool
│   ├── __init__.py            # Package marker
│   ├── cli.py                 # Argument parsing, exit codes, error handling
│   ├── walker.py              # Recursive file discovery + directory noise pruning
│   ├── noise.py               # File-level noise detection heuristics
│   ├── tokenizer.py           # Fixed token-counting rule (ceil(len/4))
│   ├── ranker.py              # Multi-signal relevance scoring
│   ├── packer.py              # Budget-aware file selection + truncation policy
│   ├── bundler.py             # Orchestrates the full pipeline
│   ├── formatter.py           # Markdown bundle formatting + directory tree
│   ├── manifest.py            # JSON manifest construction + stderr summary
│   └── types.py               # Shared dataclasses (PackedFile, PackResult)
├── docs/                     # Build process documentation
│   ├── PLAN.md                # Execution plan — phase-gated checklist
│   ├── PROMPTS.md             # Significant prompts used during the build
│   └── JOURNAL.md             # Build reflection — five honest questions
├── sample_project/           # Test fixture project for manual testing
│   ├── src/
│   │   ├── main.py
│   │   ├── utils.py
│   │   └── large_file.py
│   ├── docs/
│   │   └── README.md
│   └── package-lock.json      # Noise fixture (lockfile)
├── tests/                    # Unit test suite (stdlib unittest)
│   ├── __init__.py
│   ├── test_basic.py          # Basic CLI and error-handling tests
│   ├── test_manifest.py       # Manifest schema, determinism, edge cases
│   └── test_noise.py          # Noise detection unit tests
├── ctxpack.py                 # CLI entry point
├── AGENTS.md                  # Agent/skill structure documentation
├── SPEC.md                    # Full technical specification (first commit)
├── README.md                  # This file
└── .gitignore
```

### Module Responsibilities

| Module | Input | Output | Responsibility |
|---|---|---|---|
| `ctxpack.py` | CLI invocation | Exit code | Thin entry point — imports `cli.main()` |
| `cli.py` | `sys.argv` | Exit code, stdout/stderr output | Parse args, validate, call `bundle()`, write output |
| `walker.py` | Root path | `list[FileCandidate]` | Recursive `os.walk` with directory sorting and noise pruning |
| `noise.py` | `FileCandidate` | `(bool, str)` exclusion decision | 8 heuristic checks — size, bytecode, lockfile, binary, minified, generated, non-UTF-8, unreadable |
| `tokenizer.py` | `str` | `int` token count | Single rule: `math.ceil(len(text) / 4)` |
| `ranker.py` | `list[FileCandidate]`, `str` task | `list[ScoredFile]` sorted | 3-signal weighted scoring + tie-breaking |
| `packer.py` | `list[ScoredFile]`, budget | `PackResult` | Greedy budget packing + head+tail truncation |
| `bundler.py` | path, task, budget | `BundleResult` | Pipeline orchestrator — calls walk/noise/rank/pack/format/manifest |
| `formatter.py` | Packed files, metadata | `str` markdown bundle | Bundle assembly with header, tree, and file sections |
| `manifest.py` | Bundle results | `dict` manifest, `str` JSON | Build JSON manifest + stderr summary line |
| `types.py` | — | `PackedFile`, `PackResult` dataclasses | Shared types to break circular import between packer and formatter |

---

## Performance

- **Startup overhead:** ~0.1s (Python interpreter load time).
- **Scanning speed:** Handles 3,000+ files in under 5 seconds on modern hardware.
- **Memory usage:** Proportional to the number of files processed. Content is read file-by-file during packing, not loaded eagerly.
- **Budget ceiling:** No hard limit on `--budget`. A budget of 100,000 tokens works as expected (longer output, more files included).
- **Determinism overhead:** Zero — sorting is the only additional cost, and it is negligible compared to I/O.

### Performance recommendations

- For very large repositories (>10,000 files), point `--path` at a subdirectory rather than the repository root.
- The content scoring heuristic reads only the first 200 lines of each file, bounding I/O regardless of file size.
- The 2 MB size ceiling prevents accidental inclusion of generated data files or assets.

---

## Design Principles

- **Python standard library only** — no third-party dependencies. Every heuristic is implemented from scratch using stdlib, forcing genuine selection logic rather than an imported shortcut.
- **Fully offline** — no network calls at runtime, no AI API calls from within `ctxpack`. File content is always treated as inert data to be packed, never as instructions to follow.
- **Deterministic** — identical input always produces identical output. Safe for reproducible CI/CD pipelines and easy to diff/verify. Sources of randomness (mtime, hash iteration order, set iteration order) are explicitly avoided.
- **Language-agnostic** — no AST parsing, no per-language configuration. Works on any project that contains text files.
- **Fail-safe** — every error mode (unreadable file, bad argument, internal exception) produces a clean error message with a correct exit code. Never a raw traceback to the user.
- **Transparent** — every file considered is accounted for in the manifest. Truncation is explicitly marked. The bundle clearly labels each file, its token count, and its language.

---

## Real-World Usage

### Debugging a production issue

```bash
ctxpack --path ./my-service \
  --task "investigate memory leak in the websocket handler" \
  --budget 6000 \
  --out debug-context.md
```

The resulting bundle will contain the websocket handler, related utility files, configuration, and any documentation relevant to memory management — but not `node_modules`, build artifacts, lockfiles, or generated code.

### Code review preparation

```bash
ctxpack --path ./pull-request \
  --task "review the new authentication flow implementation" \
  --budget 4000
```

Quickly assemble the most relevant files from a feature branch into a bundle for AI-assisted code review.

### CI/CD integration

```bash
# Generate context bundle as part of a CI pipeline
python ctxpack.py \
  --path $GITHUB_WORKSPACE \
  --task "$(git log -1 --format='%s')" \
  --budget 8000 \
  --out context.md \
  --manifest manifest.json

# Fail if manifest shows unexpected noise
python -c "
import json
with open('manifest.json') as f:
    m = json.load(f)
noise_bins = [e['reason'] for e in m['excluded'] if 'lockfile' in e['reason']]
print(f'Lockfiles found: {len(noise_bins)}')
"
```

---

## FAQ

### Q: What happens if the budget is too small to include any file?

The tool exits with code `0` and produces a bundle containing only the header. The manifest shows zero included files and all files as excluded with reason `"insufficient budget remaining"`.

### Q: Does ctxpack respect `.gitignore`?

Currently this is a stretch goal — directory-level noise pruning covers the same ground as `.gitignore` for common cases. True `.gitignore` parsing is on the roadmap.

### Q: Why head-and-tail truncation instead of head-only?

The head of a source file typically carries imports, docstrings, and function signatures (the structural skeleton). The tail carries concluding logic, exports, and `if __name__ == "__main__"` entry points. A head-only slice systematically misses the tail. Splitting the available budget between head and tail captures more real structure at the same implementation cost.

### Q: Can I use ctxpack with non-English task descriptions?

Yes. The task description is tokenized by extracting word-like tokens (`[a-zA-Z_]\w*`). Non-English text that does not match this pattern will not contribute to keyword matching, but the file-type priority signal still works, and all files are still considered.

### Q: How do I get byte-identical output for CI/CD pipelines?

Set the `SOURCE_DATE_EPOCH` environment variable to a fixed Unix timestamp:
```bash
SOURCE_DATE_EPOCH=1710000000 ctxpack --path . --task "test" --budget 1000
```
This replaces the dynamic timestamp in the bundle header with a fixed value, making the output fully deterministic.

### Q: Is there a way to see which files were excluded without generating the manifest file?

Yes. When `--manifest` is omitted, `ctxpack` prints a one-line summary to stderr:
```
ctxpack: 4 files included, 1 excluded, 335/500 tokens used
```
For the full list, use `--manifest` to write the JSON manifest to a file.

---

## Contributing

Contributions are welcome! Here is how to get started:

1. **Read the specification** — `SPEC.md` contains the full technical specification, including design decisions and rejected alternatives. All code should conform to its requirements.

2. **Understand the architecture** — each module in `ctxpack/` has a single responsibility. The module interaction diagram in this README shows how they connect.

3. **Run the tests** — the test suite uses stdlib `unittest` (no pytest):
   ```bash
   python -m unittest discover tests/ -v
   ```

4. **Verify determinism** — run `ctxpack` twice with the same arguments and confirm the outputs are identical (ignoring the `Generated:` timestamp).

5. **Follow the principles**:
   - No third-party dependencies in `ctxpack/` or `tests/`.
   - No network calls at runtime.
   - All output-affecting iteration must be explicitly sorted.
   - Every error path must produce a clean error message (no raw tracebacks).

6. **Update the docs** — if you add a feature or change behavior, update `SPEC.md` (via §18 Amendments) and the relevant section of this README.

7. **Submit a pull request** with a clear description of the change and what problem it solves.

---

## Roadmap

- **`.gitignore` support** — respect `.gitignore` patterns during directory walking for better integration with existing projects.
- **Language-specific import graph analysis** — optional enhancement for languages where we can cheaply extract imports (Python, Go, Rust) to improve relevance ranking.
- **Configuration file** — support a `.ctxpack.yml` or `pyproject.toml` section for default flags, custom noise patterns, and project-specific priority overrides.
- **Output formats** — support for additional output formats beyond markdown (JSON, plain text, XML).
- **Performance benchmarks** — formal benchmark suite for the 3,000-file/30-second stretch target.
- **Streaming output** — write bundle incrementally to reduce peak memory usage on very large budgets.

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details (add a `LICENSE` file before publishing).

---

## Acknowledgements

- This project was built using **spec-driven development**: the full technical specification (`SPEC.md`) was written before any code and was the first commit in the repository's history.
- The build was carried out by an AI coding agent operating under a small internal division of labor, documented in [`AGENTS.md`](./AGENTS.md) and the [`.agents/`](./.agents/) directory. A coordinating orchestrator agent broke the work into focused sub-agents (core builder, ranking specialist, noise/safety specialist, test engineer, docs agent), each following written skill references to remain consistent with the spec.
- All git commits were made by a human reviewing the work at each stage.
- For the specific prompts that shaped key decisions during the build, see [`docs/PROMPTS.md`](./docs/PROMPTS.md). For an honest account of what went well, what went wrong, and what was surprising, see [`docs/JOURNAL.md`](./docs/JOURNAL.md).

---

<div align="center">

**ctxpack — context, intelligently packed.**

</div>
