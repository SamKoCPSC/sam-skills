---
name: tdd
description: >-
  Test-driven development workflow using vertical Red -> Green -> Refactor
  cycles. Use as Phase 3a of feature-dev or standalone when implementing a
  feature, fixing a bug (failing reproduction test first), or refactoring
  behavior with high confidence.
---

# Test-Driven Development (TDD)

Drive implementation through small, vertical **Red -> Green -> Refactor**
cycles that prove observable behavior at every step.

## Core Rules

1. **Vertical slices, never horizontal batches**: Write tests for **one**
   verifiable unit at a time, turn them green, refactor, and only then move to
   the next unit. Never dump a full suite of unverified tests before
   implementing anything.
2. **Prove Red for the right reason**: Run every new test before writing the
   implementation and confirm it fails on the **expected behavioral assertion**
   (missing behavior or wrong result) — not a syntax error, broken import, or
   misconfigured test runner. In statically typed languages, add only the
   minimal stub signature needed to compile so the test fails on behavior.
3. **Minimal Green**: Write the smallest production code that makes the failing
   test(s) pass. Never weaken assertions, hardcode test-only branches, or mock
   away the logic under test just to force a green run.
4. **Refactor while green**: Once green, simplify structure, naming, or
   duplication while re-running tests to prove observable behavior did not
   change.
5. **Honor the Friction Rule**: If writing clean behavior-focused tests
   requires heavy mocking, peeking into private internals, or fighting awkward
   signatures, treat that as a design smell — stop and simplify the interface
   (or escalate to the user inside `feature-dev`) rather than writing brittle
   tests.

## Choosing the Right Test Layer

Match each unit to the layer that tests observable behavior with the fewest
mocks:

- **Unit**: Pure domain logic, state transitions, validation/parsing,
  calculations, and error mapping.
- **Integration**: API handlers, boundary validation, auth/permission checks,
  and database queries/migrations against a real local test DB or test server
  where practical (avoid mocking the ORM or HTTP router when an integration path
  exists).
- **Component / E2E behavioral**: Interactive UI flows, form validation,
  loading/error states, and multi-step user journeys. Assert visible output,
  accessible roles, and state/network outcomes — not internal component state
  or CSS class names.
- **Pragmatic carve-out (Live-Verified surfaces)**: Pure visual layout, CSS
  styling, animations, static copy, or throwaway spikes do not benefit from
  brittle test-first assertions. Mark those units explicitly as
  `Live-Verified` and prove them on the running app during **verify**.

## Per-Unit Cycle

For each ordered implementation unit (from the Phase 2 Test Plan, or framed in
1–2 lines when invoked standalone):

1. **Pick the unit & layer**: Confirm the observable behavior(s) to prove
   (happy path plus relevant boundary or failure case) and whether the unit is
   TDD or `Live-Verified`.
2. **Red**:
   - Write the smallest clear test(s) asserting observable behavior.
   - Run the targeted test command and confirm it fails on the expected
     assertion.
3. **Green**:
   - Implement the minimal production code to satisfy the failing test(s).
   - Run the targeted test command and confirm it passes.
4. **Refactor**:
   - Clean up code and tests (remove duplication, clarify names, tighten types)
     without changing behavior.
   - Re-run the unit's tests plus closely related tests to catch regressions
     early.
5. Move to the next unit and repeat.

### Standalone Bug-Fix Mode
When invoked directly to fix a bug:
1. Write the smallest failing test that reproduces the exact reported symptom.
2. Run it and verify it fails for the reported cause.
3. Fix the root cause with the smallest complete change.
4. Re-run the reproduction test and surrounding suite to confirm the fix and no
   regressions.

## Output Evidence

Summarize each completed unit concisely (feeds into Checkpoint 3 when running
inside `feature-dev`):

- **Unit**: name + test file/case(s) and layer (`unit` / `integration` /
  `component` / `e2e` / `Live-Verified`)
- **Red**: exact failure observed before implementation
- **Green**: test command + passing result after implementation and refactor
