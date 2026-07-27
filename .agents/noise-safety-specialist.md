# noise-safety-specialist.md

**Mission:** Detects and excludes noise files, enforces truncation policy, handles budget-sensitive packing decisions.

## Owns (read/write)
- `noise.py`
- `packer.py`

## Read-only access
Rest of the repo.

## Follows SPEC §§
§8 (noise detection patterns), §9 (truncation and budget-spending policy), §14 (prompt-injection handling)

## Loads skills
- `noise-detection.md`
- `truncation.md`
