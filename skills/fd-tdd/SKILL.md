---
name: fd-tdd
description: >-
  Test-driven implementation workflow using vertical Red -> Green -> Refactor
  cycles with green WIP commits per unit. Use when invoked by feature-dev or
  when the user explicitly requests TDD or a repro-test-first bug fix (do not
  trigger on general "build/implement feature" requests — route those to
  feature-dev).
---

# Test-Driven Development (`fd-tdd`)

Drive implementation through small, vertical **Red -> Green -> Refactor**
cycles that prove observable behavior at every unit and leave clean local
restore points.

## Core Rules

1. **Vertical slices, never horizontal batches**: Write tests for **one**
   verifiable unit at a time, turn them green, refactor, commit a green WIP
   checkpoint, and then move to the next unit.
2. **Prove Red for the right reason**: Run every new test before writing the
   implementation and confirm it fails on the **expected behavioral assertion**
   (missing behavior or wrong outcome) — not a syntax error, broken import, or
   runner misconfiguration. In statically typed languages, add only the minimal
   stub signature needed to compile so the test fails on behavior.
3. **Minimal Green**: Write the smallest production code that passes the
   failing test(s), applying **engineering-principles** skill #14 to authored
   user-facing copy, error messages, logs, and expected message strings in
   tests. Never weaken assertions, add test-only branches, or mock away the
   logic under test to force a pass.
4. **Refactor while green**: Clean up duplication, naming, or types while
   re-running tests to confirm observable behavior is unchanged.
5. **Green WIP commit per unit**: After each unit is green and refactored on
   your local feature branch, stage **only** the explicit paths touched by that
   unit (`git add <paths>` — never `git add -A`, `git add .`, or `git commit
   -a`, so pre-existing user changes are never swept in) and record a small
   checkpoint commit (`wip: <unit>`) so every unit can be reviewed or reverted
   independently (see **engineering-principles** skill #10). Skip only if the
   user asked not to make intermediate commits.
6. **Respect the Friction Rule**: Follow **engineering-principles** skill #9 —
   if writing clean behavioral tests forces excessive mocking or awkward
   signatures, stop and escalate a design revision instead of writing brittle
   tests.

## Choosing the Right Test Layer

Match each unit to the layer that tests observable behavior with the fewest
mocks:

- **`unit`**: Pure domain logic, state transitions, validation/parsing,
  calculations, and error mapping.
- **`integration`**: API handlers, boundary validation, auth/permission checks,
  and database queries/migrations against a real local test DB or test server
  where practical.
- **`component` / `e2e`**: Interactive UI flows, form validation, loading/error
  states, and multi-step user journeys (assert visible output, accessible
  roles, and state/network outcomes — never private state or CSS classes).
- **`Live-Verified` carve-out**: Pure visual layout, CSS styling, animations,
  static copy, or units in a repo intentionally running without a test runner.
  Mark these explicitly as `Live-Verified` and prove them on the running app in
  **fd-verify**.

## Per-Unit Cycle

For each ordered unit (from the approved **fd-design** Test Plan, or framed in
1–2 lines when invoked standalone):

1. **Confirm unit & layer**: Verify target observable behaviors (happy path +
   key boundary/failure case) and test layer (`unit` / `integration` /
   `component` / `e2e` / `Live-Verified`).
2. **Red**: Write the smallest clear behavioral test(s), run the targeted test
   command, and verify it fails on the expected assertion.
3. **Green**: Implement the minimal code to satisfy the failing test(s), run
   the targeted test command, and confirm green.
4. **Refactor**: Simplify code and tests without changing behavior; re-run unit
   tests and closely related suites to catch regressions early.
5. **WIP checkpoint**: Stage only this unit's touched files (`git add <paths>`)
   and commit (`wip: <unit>`) on the local feature branch before moving to the
   next unit (unless the user opted out of intermediate commits).

### Standalone Bug-Fix Mode
When invoked directly to fix a bug:
1. Write the smallest failing test reproducing the exact reported symptom.
2. Run it and confirm it fails for the reported cause.
3. Apply the minimal root-cause fix and re-run the reproduction test plus
   neighboring tests.

## Output Format (TDD Execution Summary)

```markdown
## TDD Execution Summary
- **<Unit 1>** (`unit` | `integration` | `component` | `e2e`): `<test file>` — Red (<expected failure>) -> Green (`<command>`, commit `<sha>`)
- **<Unit N>** (`Live-Verified`): deferred to live verification (<reason>)
```
