# ctxpack

**A context-packing CLI for AI coding assistants.**

`ctxpack` solves a simple, recurring problem: an AI coding assistant pointed
at a real repository can't read everything ΓÇö the context window is finite.
Someone has to decide what goes in and what gets left out. Usually that
"someone" is a developer manually copy-pasting files and guessing.

`ctxpack` replaces the guessing. Give it a folder, a description of what
you're trying to do, and a token budget ΓÇö it hands back a single markdown
bundle containing the most relevant files, guaranteed to fit inside your
budget, plus an honest, itemized account of what it left out and why.

```bash
ctxpack --path ./my-project --task "fix the auth token refresh bug" --budget 8000
```

That's it ΓÇö the output is ready to paste straight into any AI assistant.

---

## Why this exists

Large-language-model coding assistants are only as good as the context
they're given. Feed them the wrong files and they reason about the wrong
part of the codebase. Feed them too much and either it doesn't fit, or the
signal drowns in noise (lockfiles, build artifacts, minified bundles).

`ctxpack` automates the part a developer would otherwise do by hand:
finding the files that actually matter for the task at hand, and packing as
many of them as possible into a fixed budget ΓÇö intelligently, not just by
truncating the first N files it happens to find.

---

## What it does, step by step

1. **Walks** the target folder recursively, considering every readable text
   file, and prunes obvious noise directories (`.git`, `node_modules`,
   `__pycache__`, build output, etc.) as it goes.
2. **Filters** remaining files for file-level noise ΓÇö binary files,
   lockfiles, minified/generated content, oversized files ΓÇö using
   pattern- and content-based heuristics, never a brittle hardcoded
   filename list.
3. **Scores** every surviving file for relevance to your `--task`
   description, using a weighted blend of filename/path match, content
   keyword overlap, and file-type priority (source code ranks above config,
   which ranks above raw data files).
4. **Packs** files into the token budget in ranked order. If the
   highest-ranked file doesn't fully fit, it's intelligently
   head-and-tail-truncated rather than dropped outright, so you still get
   its imports/signatures *and* its concluding logic.
5. **Assembles** a single markdown bundle ΓÇö optionally prefaced with a
   lightweight project structure overview if the budget can afford it ΓÇö
   and a JSON manifest that accounts for every single file considered:
   included with its token cost and the reason it was chosen, or excluded
   with the specific reason it wasn't.

The tool is **fully deterministic**: run the same command twice against the
same folder and you get byte-identical output. It's also **fully offline**
ΓÇö no network calls, no external AI calls, standard library only.

---

## Installation

Requires **Python 3.10+**. No third-party dependencies ΓÇö nothing to `pip
install`.

```bash
git clone <this-repo-url>
cd ctxpack
python ctxpack.py --path . --task "example task" --budget 2000
```

That's the whole setup. If you'd rather install it as a command:

```bash
pip install --editable .
ctxpack --path . --task "example task" --budget 2000
```

---

## Usage

```
ctxpack --path <folder> --task "<task description>" --budget <int> [--out <file>] [--manifest <file>]
```

| Flag | Required | Description |
|---|---|---|
| `--path` | Yes | Folder to pack. Must exist and be readable. |
| `--task` | Yes | Free-text description of what you're trying to do. Drives relevance scoring. |
| `--budget` | Yes | Maximum tokens for the entire bundle output, including headers and formatting. |
| `--out` | No | Write the bundle to this file. Defaults to stdout. |
| `--manifest` | No | Write the manifest JSON to this file. Defaults to a one-line summary on stderr. |

### Exit codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Invalid arguments (missing flag, bad `--budget` value) |
| `2` | `--path` not found, not a directory, or unreadable |

### Examples

Pack a bundle to a file, with a manifest alongside it:

```bash
ctxpack --path ./src --task "add rate limiting to the API" --budget 12000 \
  --out context.md --manifest manifest.json
```

Quick look at what would be selected, without writing files:

```bash
ctxpack --path . --task "understand the ranking algorithm" --budget 4000
```

---

## How ranking actually works

Every candidate file gets a relevance score out of 100, built from three
weighted signals:

- **Filename/path match (30%)** ΓÇö does the task mention words that appear
  in the file's name or path?
- **Content keyword overlap (50%)** ΓÇö how often do task keywords appear in
  the file's content, normalized so long files don't win purely on volume?
- **File-type priority (20%)** ΓÇö entry points and docs rank highest, then
  general source code, then config files, then raw data files.

Files are then packed into the budget greedily in ranked order. This
approach was chosen over alternatives like import-graph analysis (too
complex to implement correctly with the standard library alone, and
language-specific) or pure filename matching (too shallow ΓÇö it misses
important files with generic names). Full reasoning and the rejected
alternatives are documented in `SPEC.md`.

---

## How truncation works

If the top-ranked file doesn't fully fit in the remaining budget, `ctxpack`
doesn't just skip it. It takes a **head-and-tail slice** ΓÇö roughly the
first and last portions of the file ΓÇö because the head usually carries
imports and signatures while the tail often carries a file's concluding
logic or entry point. A file only gets excluded outright if it's more than
3├ù the remaining budget, at which point even a slice wouldn't add enough
signal to be worth the overhead.

---

## How noise is detected

Rather than hardcoding a list of filenames (which breaks the moment a new
tool invents a new lockfile format), `ctxpack` detects noise structurally:

- Known tooling directories (`.git`, `node_modules`, `__pycache__`, build
  output, etc.) are pruned at every depth.
- Binary files are detected by content (null bytes / non-printable ratio),
  not extension.
- Minified or bundled files are detected by content shape ΓÇö high entropy
  and long average line length.
- Generated files are detected by scanning for common markers like "do not
  edit" or "auto-generated" near the top of the file.
- Lockfiles are matched by pattern (`*.lock`, known exact names), not a
  fixed enumerated list.

Every excluded file is recorded in the manifest with the specific reason it
was filtered out.

---

## The manifest

Every run produces a manifest accounting for **100% of files considered** ΓÇö
nothing is silently dropped:

```json
{
  "budget": 8000,
  "used": 7912,
  "included": [
    {"path": "src/ranker.py", "tokens": 812, "reason": "high keyword overlap with task, primary source file"}
  ],
  "excluded": [
    {"path": "package-lock.json", "reason": "noise: lockfile pattern detected"},
    {"path": "assets/logo.png", "reason": "binary file: null bytes detected"}
  ]
}
```

---

## Project structure

```
ctxpack/
  cli.py          # argument parsing, exit codes, top-level error handling
  walker.py       # recursive file discovery + directory-level noise pruning
  noise.py        # file-level noise detection heuristics
  tokenizer.py    # the fixed token-counting rule used everywhere
  ranker.py       # multi-signal relevance scoring
  packer.py       # budget-aware file selection + truncation policy
  bundler.py      # ties selection + formatting together, tracks budget usage
  formatter.py    # markdown bundle formatting, directory tree generation
  manifest.py     # manifest construction and JSON/stderr output
ctxpack.py        # CLI entry point
tests/            # stdlib unittest-based test suite covering edge cases
```

---

## How this project was built

This project was built using spec-driven development: the full technical
specification ΓÇö including every design decision and the alternatives that
were rejected and why ΓÇö was written **before** any code, and lives in
[`SPEC.md`](./SPEC.md). That file was the first commit in this repository's
history.

The build itself was carried out by an AI coding agent operating under a
small internal division of labor (documented in [`AGENTS.md`](./AGENTS.md)
and the `.agents/` directory): a coordinating agent broke the work into
focused sub-agents, each responsible for one part of the system (core
pipeline, ranking logic, noise/truncation/safety, testing, documentation),
each following a written "skill" reference for its area so behavior stayed
consistent with the spec throughout the build. All git commits were made by
a human reviewing the work at each stage, not by the agent itself.

For the specific prompts that shaped key decisions during the build, see
[`docs/PROMPTS.md`](./docs/PROMPTS.md). For an honest account of what worked, what
broke, and what the agent got wrong along the way, see
[`docs/JOURNAL.md`](./docs/JOURNAL.md).

---

## Constraints and design principles

- **Python standard library only** ΓÇö no third-party dependencies, by
  design, to force real selection logic rather than an imported shortcut.
- **Fully offline** ΓÇö no network calls at runtime, and no calls to any AI
  API from within `ctxpack` itself. File content is always treated as
  inert data to be packed, never as instructions to follow ΓÇö this matters
  for files that contain text specifically designed to manipulate an AI
  reader.
- **Deterministic** ΓÇö identical input always produces identical output,
  which makes `ctxpack` safe to use in reproducible pipelines and easy to
  diff/verify.

---

## License

Add your preferred license here before publishing.
