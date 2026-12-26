---
name: review
description: >-
  Skeptical, evidence-backed adversarial self-review and blast-radius audit of
  a diff or branch. Use as Phase 3c of feature-dev or whenever reviewing code
  changes before committing or opening a PR to catch subtle bugs, regressions,
  bloat, and weak tests.
---

# Review

Interrogate the diff as a skeptical senior engineer trying to break it and
shrink it. Surface real risks with concrete evidence, and keep filtered items
visible so the user can trust the review.

## Hard Constraints

- **Read-only audit**: Inspect, trace callers, and run non-destructive repros
  or tests if needed to prove a bug — do **not** silently edit files during
  the review pass. Report findings first (when running inside `feature-dev`,
  apply fixes only after completing and logging the review).
- **Beat confirmation bias**: When your harness supports subagents, delegate
  the review to a **fresh read-only subagent** given only: (1) the restated
  intent, (2) the approved design spec if any, and (3) the diff/base branch.
  Do not feed it the author's rationalizations. If running in a single context,
  cold-read the full diff directly (`git diff <base>...HEAD` plus working tree)
  instead of relying on memory.
- **No fabricated nitpicks**: "No `Must Fix` findings" is a valid result. Do
  not invent filler comments to look thorough.

## Review Procedure

### 1. Frame the Scope & Intent
- Determine exact scope: branch diff from merge-base with base branch plus any
  uncommitted/untracked files (or the files/PR explicitly named by the user).
- State the intended behavior in 2–3 plain sentences before judging the code.

### 2. Audit Five Mandatory Lenses

#### Lens 1: Correctness & Edge Cases
- Trace every changed code path for logic bugs, unhandled nulls/empties,
  boundary off-by-ones, race conditions, partial failures, broken error
  handling, and missing auth/authorization checks.
- For any suspected runtime bug, verify it against the real code or a quick
  repro/test before elevating it to `Must Fix`.

#### Lens 2: Blast Radius & Regressions
- Inspect callers, consumers, API clients, DB queries, migrations, and shared
  types **outside** the diff that interact with modified symbols or schemas.
- Check whether existing contracts, default behaviors, or existing database
  rows could break silently.

#### Lens 3: Scope & Anti-Slop
- Challenge every new file, abstraction, helper, parameter, and config flag:
  - Does this earn its place right now, or is it speculative?
  - Are there one-caller wrappers, duplicated state, or dead code left behind?
  - Did unrelated refactors or formatting churn sneak into the diff?
- Identify concrete code that can be simplified or deleted.

#### Lens 4: Test Quality
- Verify new and modified tests assert **observable behavior** rather than
  mocked internals or implementation details.
- Flag tautological tests, weakened assertions, or excessive mocking of the
  unit under test that could stay green while the real behavior is broken.
- Check whether critical failure modes, boundary validation, and regressions
  from the design's Test Plan are actually covered.

#### Lens 5: Diff & Comment Hygiene
- Flag debug logs, commented-out code, stray TODOs, redundant comments that
  merely narrate *what* the code does, and unintended files.

### 3. Triage Into Visible Buckets
Every finding must cite `file:line`, explain the concrete impact, and belong
to exactly one bucket:

- **Must Fix**: Proven or high-confidence bug, security/auth flaw, regression,
  broken contract, missing required behavior, or clear scope/bloat violation.
- **Worth Considering**: Real tradeoff, maintainability improvement, or
  non-blocking edge case best left to human judgment.
- **Dismissed**: Candidates investigated and ruled out, with a one-line reason
  why. Keeping this bucket visible prevents silent over-filtering.

## Output Format

```markdown
## Self-Review Report

**Scope & Intent**: <diff scope + 1-2 sentence intent restatement>

### Must Fix
- `<file>:<line>` — **<title>**: <concrete impact + evidence/repro + suggested fix>
(or "None.")

### Worth Considering
- `<file>:<line>` — **<title>**: <tradeoff + why it's optional>
(or "None.")

### Dismissed
- <count> candidate(s) examined and ruled out:
  - <candidate> — <one-line reason dismissed>
```
