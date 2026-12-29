# Feature Development Transitions & Loops

Feature work is rarely strictly linear. Follow these exact backtrack paths
whenever a gate, check, or human decision sends work backward. Once the PR is
open, every fix is pushed (never force-pushed) and answered on its PR thread
per [pr-review-loop.md](./pr-review-loop.md).

## 1. Design Flaw Mid-Phase 3
**Trigger**: The Friction Rule (**engineering-principles** skill #9) fires in
3a, or **fd-verify** (3c) flags evidence that the *design* is wrong rather than
a localized bug.
- Stop implementing immediately.
- Present **Checkpoint 2b (Design Revision)** per
  [checkpoints.md](./checkpoints.md), showing only the changed spec/test-plan
  sections and whether each finished unit is `keep`, `update`, or `revert`.
- Wait for user approval before resuming 3a.
- **No silent dismissal**: If **fd-verify** reports a non-empty
  `Suspected Design Flaws` entry, the main agent must **either** route here to
  **Checkpoint 2b** **or** surface the verifier's exact flag verbatim at
  **Checkpoint 3** with its rationale for treating it as a localized bug.

## 2. Verification Failure Loop
**Trigger**: **fd-verify** (3c) reports one or more `Failed` checks caused by a
localized bug (not a design flaw). Environment/tooling blockers are strictly
`Unverified`, not `Failed`, and never enter this loop.
- The main agent fixes the root cause via **fd-tdd** (failing regression test
  first when applicable), pushes, and replies to the ledger comment with the
  fix commit. Request a fresh **fd-simplify** pass only if the fix introduced
  multi-file complexity.
- Resume the **fd-verify** subagent (or dispatch a fresh one if resuming is
  unsupported) in scoped re-verification mode — re-running every previously
  failed check, affected regressions, and affected "After" visual proof — and
  have it post an updated ledger before advancing to 3d.
- **Loop cap**: After **two** total scoped re-verification rounds still leave
  any check `Failed` or `Failed (Flaky)` (regardless of which check failed),
  **stop and escalate to the user** with evidence from both rounds instead of
  looping indefinitely.

## 3. Review Fix Loop
**Trigger**: **fd-review** (3d) posts `Must Fix` findings.
- Fix each root cause (adding a failing regression test via **fd-tdd** when
  appropriate), push, and reply on each thread with the fix commit. Answer
  `Worth Considering` threads too: apply the change or explain why not.
- Request a fresh **fd-simplify** pass only if the fix introduced multi-file
  complexity.
- Resume the **fd-verify** subagent (or dispatch a fresh one) in scoped
  re-verification mode (including re-capturing affected "After" visual proof if
  rendered UI changed).
- Run a **scoped `fd-review`** (on a separate fresh read-only subagent) on just
  the fix diff and the replies. It resolves threads whose fix or rationale
  holds up and replies on any that don't, before Checkpoint 3.

## 4. User Requests Changes at Checkpoint 3
Feedback may arrive in chat or as PR comments; reply on the PR either way.
Route strictly by feedback type:
- **Design, contract, or scope change**: **Checkpoint 2b** -> Phase 3.
- **Code or behavior adjustment**: **3a (`fd-tdd`) -> (3b `fd-simplify` if
  non-trivial) -> 3c (scoped `fd-verify`) -> scoped 3d (`fd-review`) ->
  Checkpoint 3**.
- **Missing verification evidence only**: **3c (`fd-verify` verifier subagent)
  -> Checkpoint 3**.

## 5. Read-Only Hygiene Gate Fails in `fd-ship`
**Trigger**: **fd-ship** Step 1 detects debug logs, dead imports, commented-out
code, stray scratch files, accidental out-of-scope edits, or comment violations
in the scoped feature diff.
- Do **not** edit code inside `fd-ship`, rewrite commits, or finalize the PR.
- Stop shipping and route back through **3b (`fd-simplify`) -> 3c (scoped
  `fd-verify`) -> scoped 3d (`fd-review`) -> Checkpoint 3**, then re-run
  **fd-ship** once approved.
