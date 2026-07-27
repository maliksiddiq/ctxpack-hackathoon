# truncation.md

## Decision Tree (SPEC §9)

Given remaining budget `R` and file token cost `F`:

| Condition | Action |
|---|---|
| `F ≤ R` | Include the entire file. |
| `R < 50 tokens` | Skip entirely, reason `"insufficient budget remaining"`. |
| `F > R` and `F ≤ 3 × R` | Apply **head+tail slicing**: split the available slice budget roughly 50/50 between first lines and last lines, with a token-counted marker in between: `\n... [truncated: showing first and last portions, M total lines] ...\n`. |
| `F > 3 × R` | Exclude entirely, reason `"too large: F tokens, only R remaining"`. |

**Edge case:** file whose cost exactly equals remaining budget → included whole (never *exceed* budget, exact match is valid).

**If `--budget` is smaller than the tool's own minimal header overhead:** still exit 0, produce smallest valid bundle, exclude everything with reason `"budget too small to include any content"`.

## Worked Examples

### Example 1 — Head+tail truncation

- File `log_analyzer.py`: 800 tokens, remaining budget `R = 400`
- `F (800) > R (400)` and `F (800) ≤ 3 × R (1200)` → YES, apply head+tail slicing
- Available slice: 400 tokens → ~200 tokens for head, ~200 tokens for tail
- Output shows first ~50 lines, then `... [truncated: showing first and last portions, 240 total lines] ...`, then last ~50 lines

### Example 2 — Outright exclusion

- File `huge_data_dump.json`: 5000 tokens, remaining budget `R = 1000`
- `F (5000) > R (1000)` and `F (5000) > 3 × R (3000)` → EXCLUDE
- Reason: `"too large: 5000 tokens, only 1000 remaining"`
