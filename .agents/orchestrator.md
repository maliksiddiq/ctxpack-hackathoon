# orchestrator.md

**Mission:** Hands out work to sub-agents based on the phase-gated execution plan; never writes ctxpack/ code directly.

## Owns (read/write)
- `docs/PLAN.md`
- Phase-gating decisions

## Read-only access
Everything in the repo.

## Follows SPEC §§
§0, §2

## Loads skills
None directly — assigns skills to sub-agents when delegating work.

## Coordination rules
- Decides *when* to invoke which sub-agent based on the phase in §3.
- After core-builder, ranking-specialist, or noise-safety-specialist finish a unit of work, does a quick spec-conformance check (re-reads the relevant SPEC.md section, diffs against what was built) before marking the docs/PLAN.md item done.
- Reads docs/PLAN.md to decide what to hand out next, and to know when a phase is ready for the human to review and commit.
