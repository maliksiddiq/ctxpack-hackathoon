# ranking-scoring.md

## Formula (SPEC §7)

**Weighted multi-signal scoring, 0–100 scale.**

### Signals and weights

| Signal | Weight | Computation |
|---|---|---|
| Filename/path match | 30% | Task keywords found in filename/path components, normalized 0–1. |
| Content keyword overlap | 50% | Matching task-token occurrences in file content (scanned up to first 200 lines for large files), normalized by file length. |
| File-type priority class | 20% | Assigned by extension/filename per table below. |

**Final score:** `(filename_score × 0.3 + content_score × 0.5 + priority_score × 0.2) × 100`

**Tie-breaking:** shallower path depth first, then alphabetical path.

### Priority class table

| Class | Score | Files |
|---|---|---|
| Entry points | 100 | `main.py`, `__main__.py`, `__init__.py`, `index.*`, `app.*`, `server.*` |
| Spec/docs | 90 | `*.md`, `*.rst`, `*.txt` (non-lockfile) |
| Source code | 70 | `*.py`, `*.js`, `*.ts`, `*.go`, `*.rs`, `*.java`, `*.c`, `*.cpp` |
| Config | 40 | `*.json`, `*.toml`, `*.yaml`, `*.yml`, `*.ini`, `*.cfg` |
| Data/other text | 20 | Everything else readable |

## Worked Example

**Task:** `"api rate limiter"` → task tokens: `["api", "rate", "limiter"]`

**File A:** `src/rate_limiter.py` (depth 1, `.py` → priority 70)
- Path match: `rate_limiter` contains "rate" and "limiter" → 2 of 3 task tokens matched → score 0.67
- Content: contains "api" 5 times, "rate" 10 times, "limiter" 8 times in first 200 lines → high overlap, normalized → score 0.80
- Priority: `.py` → 70

Final: `(0.67 × 0.3 + 0.80 × 0.5 + 0.70 × 0.2) × 100 = (0.201 + 0.400 + 0.140) × 100 = 74.1`

**File B:** `README.md` (depth 0, `.md` → priority 90)
- Path match: no task tokens match filename → score 0.00
- Content: mentions "rate" twice → low overlap, normalized → score 0.10
- Priority: `.md` → 90

Final: `(0.00 × 0.3 + 0.10 × 0.5 + 0.90 × 0.2) × 100 = (0.000 + 0.050 + 0.180) × 100 = 23.0`

Result: File A (74.1) ranked above File B (23.0).
