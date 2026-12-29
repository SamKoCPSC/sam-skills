---
name: fd-review
description: >-
  Skeptical, evidence-backed adversarial self-review and blast-radius audit of
  a diff or branch. Use when invoked by feature-dev or when the user explicitly
  asks to audit or interrogate a diff/branch before shipping (do not trigger on
  general "build/implement feature" requests — route those to feature-dev).
---

# Review (`fd-review`)

Interrogate the diff as a skeptical senior engineer trying to break it and
shrink it. Surface real risks with concrete evidence, and keep filtered items
visible so the user can trust the review.

## Hard Constraints

- **Read-only audit**: Inspect code, trace callers, and run non-destructive
  repros or tests to prove bugs — never silently edit files during the review
  pass. Report findings first.
- **Beat confirmation bias**: When your harness supports subagents, delegate
  the review to a **fresh read-only subagent** — separate from any
  **fd-simplify** or **fd-verify** subagent so both the code and the applied
  simplify suggestions receive an independent audit — given only: (1) restated
  intent, (2) approved design spec if any, and (3) the scoped diff (never the
  author's rationalizations). In a single context, cold-read the scoped diff
  directly rather than relying on memory.
- **No fabricated nitpicks**: "No `Must Fix` findings" is a valid result. Do
  not invent filler complaints to look thorough.
- **Post on the PR when one is open**: Post the report as one signed review
  (`event: COMMENT`, per the **feature-dev** skill's PR review loop reference):
  each `Must Fix` and `Worth Considering` finding as an inline comment that
  starts with its bucket in bold, and dismissed or out-of-diff findings in the
  review body. Without a PR, return the same report.

## Review Procedure

### 1. Frame the Scope & Mode
- **Full review (default)**: When a feature start commit (`<feature-start-sha>`)
  is recorded, scope strictly to `<feature-start-sha>..HEAD` plus only the
  feature's touched paths, excluding any off-limits pre-existing files so
  unrelated user work is never flagged or modified. Fall back to merge-base
  with the base branch plus uncommitted/untracked files (or files/PR named by
  the user) only when invoked standalone without a recorded start commit.
  On a PR, also audit how **fd-simplify** suggestions were applied or declined
  and resolve those threads once satisfied.
- **Scoped re-review**: When auditing follow-up fixes applied after a prior
  review's `Must Fix` findings, scope to the fix diff plus its direct callers
  and tests to confirm the root cause is solved without new regressions. On a
  PR, read the implementor's reply on each of your threads: resolve it when
  the fix or rationale holds up, otherwise reply and leave it open.
- State the intended behavior in 2–3 plain sentences before judging the code.

### 2. Audit Five Mandatory Lenses

#### Lens 1: Correctness & Edge Cases
- Trace every changed path for logic bugs, unhandled nulls/empties, boundary
  off-by-ones, race conditions, partial failures, broken error handling, and
  missing auth/authorization checks.
- Verify suspected runtime bugs against real code or a quick repro/test before
  marking them `Must Fix`.

#### Lens 2: Blast Radius & Regressions
- Inspect callers, consumers, API clients, DB queries, migrations, and shared
  types **outside** the diff that interact with modified symbols or schemas.
- Check whether existing contracts, defaults, or stored DB rows could break
  silently.

#### Lens 3: Scope & Anti-Slop
- Challenge every new file, abstraction, helper, parameter, and config flag
  against **engineering-principles** skill #2 and #3: does it earn its place
  right now, or can it be simplified or deleted?
- Flag one-caller wrappers, duplicated state, dead code, unrelated edits,
  unnecessary or unsafe type casts (`as any`, redundant assertions), and
  `try/catch` blocks that silently swallow errors (excluding intentional
  best-effort fallbacks — such as telemetry, storage probes, or cleanup — that
  are logged or explained by a comment) or rethrow without adding context when
  no broader handler would otherwise catch the error.
- Check newly added or edited user-facing copy (toasts, notifications, error
  messages, descriptions, CLI output), logs, and touched docs against
  **engineering-principles** skill #14.

#### Lens 4: Test Quality
- Verify tests assert **observable behavior** rather than mocked internals.
- Flag tautological tests, weakened assertions, or excessive mocking of the
  unit under test that could stay green while real behavior is broken.
- Check whether critical failure modes, boundary validation, and regressions
  from the Test Plan are covered.

#### Lens 5: Diff & Comment Hygiene
- Flag debug logs, commented-out code, unused imports, stray scratch files,
  stray TODOs, unintended files, and violations of **engineering-principles**
  skill #13.

### 3. Triage Into Visible Buckets
Every finding must cite `file:line`, explain concrete impact, and belong to
exactly one bucket:

- **Must Fix**: Proven or high-confidence bug, security/auth flaw, regression,
  broken contract, missing required behavior, an unlogged and unexplained
  error-swallowing `try/catch` hiding a failure the caller or user needs to
  know about, an unsafe cast hiding a type defect, a user-facing error that
  omits safe actionable context or next steps or leaks internal details, clear
  scope/bloat violation, or Lens 5 hygiene leftovers (debug logs,
  commented-out code, unused imports, stray scratch/unintended files, or clear
  **engineering-principles** skill #13 violations — especially during scoped
  re-reviews where **fd-simplify** did not re-run).
- **Worth Considering**: Real tradeoff, maintainability improvement,
  non-blocking edge case, or prose/copy polish per **engineering-principles**
  skill #14 for human judgment.
- **Dismissed**: Candidates examined and ruled out, with a one-line reason why.

## Output Format (Self-Review Report)

```markdown
## Self-Review Report

**Scope & Mode**: <full diff | scoped re-review> — <diff scope + 1-2 sentence intent>

### Must Fix
- `<file>:<line>` — **<title>**: <concrete impact + evidence/repro + suggested fix>
(or "None.")

### Worth Considering
- `<file>:<line>` — **<title>**: <tradeoff + why it's optional>
(or "None.")

### Dismissed
- <count> candidate(s) examined and ruled out:
  - <candidate> — <one-line reason dismissed>

— fd-review (agent)
```
