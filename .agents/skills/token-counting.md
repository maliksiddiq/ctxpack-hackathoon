# token-counting.md

## Rule (SPEC §4)

```python
import math

def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)
```

Applies to the **complete bundle string** — headers, file path labels, separators, directory tree, code fences, newlines, everything — not just raw file contents.

The budget check runs against the actual serialized output, never a sum of per-file estimates.

## Worked Example

**Text:** `"Hello, world!"` (14 characters including quote marks and punctuation)

**Calculation:** `ceil(14 / 4) = ceil(3.5) = 4` tokens

**Edge case — empty string:** `ceil(0 / 4) = 0` tokens
