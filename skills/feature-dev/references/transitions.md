# Feature Development Transitions & Loops

Feature work is rarely strictly linear. Follow these exact backtrack paths
whenever a gate, check, or human decision sends work backward:

## 1. Design Flaw Mid-Phase 3
**Trigger**: The Friction Rule (**engineering-principles** skill #9) fires in
3a, or **fd-verify** (3c) proves the *design* is wrong rather than a localized
bug.
- Stop implementing immediately.
- Present **Checkpoint 2b (Design Revision)** per
  [checkpoints.md](./checkpoints.md), showing only the changed spec/test-plan
  sections and whether each finished unit is `keep`, `update`, or `revert`.
- Wait for user approval before resuming 3a.

## 2. Review Fix Loop
**Trigger**: **fd-review** (3d) reports `Must Fix` findings.
- Fix each root cause (adding a failing regression test via **fd-tdd** when
  appropriate).
- Re-run **fd-simplify** (via a fresh subagent) only if the fix introduced
  multi-file complexity.
- Re-run affected **fd-verify** checks (including re-capturing affected "After"
  visual proof if rendered UI changed).
- Run a **scoped `fd-review`** on just the fix diff so the fix itself is
  independently audited before Checkpoint 3.

## 3. User Requests Changes at Checkpoint 3
Route strictly by feedback type:
- **Design, contract, or scope change**: **Checkpoint 2b** -> Phase 3.
- **Code or behavior adjustment**: **3a (`fd-tdd`) -> (3b `fd-simplify` if
  non-trivial) -> 3c (`fd-verify`) -> scoped 3d (`fd-review`) -> Checkpoint 3**.
- **Missing verification evidence only**: **3c (`fd-verify`) -> Checkpoint 3**.

## 4. Read-Only Hygiene Gate Fails in `fd-ship`
**Trigger**: **fd-ship** Step 1 detects debug logs, dead imports, commented-out
code, stray scratch files, accidental out-of-scope edits, or comment violations
in the scoped feature diff.
- Do **not** edit code inside `fd-ship`, rewrite commits, push, or open the PR.
- Stop shipping and route back through **3b (`fd-simplify`) -> 3c (`fd-verify`)
  -> scoped 3d (`fd-review`) -> Checkpoint 3**, then re-run **fd-ship** once
  approved.
