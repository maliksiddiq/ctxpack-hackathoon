# determinism-checklist.md

## Checklist

Run through every item before marking any module as commit-ready:

- [ ] **Does this code sort explicitly before any output-affecting step?**
  - `os.walk` results sorted at every directory level.
  - File lists sorted alphabetically before iteration.
  - Ranking output sorted (score descending, then depth ascending, then path ascending).

- [ ] **Does it avoid mtime/hash/set iteration order?**
  - No dependency on `os.stat`-style timestamps, `hash()` values, or filesystem inode order anywhere in ranking or output.
  - No `set` or `dict` iteration that affects output ordering.

- [ ] **Does it avoid randomness?**
  - No calls to `random`, `secrets`, `shuffle`, etc.
  - No UUID or nonce generation in output paths.

- [ ] **Does it avoid environment-dependent strings?**
  - No absolute paths in bundle output (always relative).
  - No hostname, username, or `os.environ` values in output (except optional `SOURCE_DATE_EPOCH` for the timestamp, §10).
  - Timestamp is the one intentionally non-deterministic element; respect `SOURCE_DATE_EPOCH` for repeat-run comparison.

## Repeat-run test

Run twice with identical args, diff outputs (ignoring `Generated:` line), assert empty diff.
