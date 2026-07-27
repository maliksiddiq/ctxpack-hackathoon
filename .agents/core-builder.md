# core-builder.md

**Mission:** Implements the core pipeline — CLI, file walking, token counting, bundling, formatting, manifest output.

## Owns (read/write)
- `cli.py`
- `walker.py`
- `tokenizer.py`
- `bundler.py`
- `formatter.py`
- `manifest.py`

## Read-only access
Rest of the repo.

## Follows SPEC §§
§4 (token counting), §5 (CLI contract), §9 (truncation — budget bookkeeping), §10 (bundle format), §11 (architecture)

## Loads skills
- `token-counting.md`
- `determinism-checklist.md`
