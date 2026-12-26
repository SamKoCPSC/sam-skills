---
name: verify
description: >-
  Prove that implemented software features actually work end to end against the
  real artifact. Use as Phase 3b of feature-dev or whenever verifying a feature,
  bug fix, migration, or refactor before review or shipping. Covers general
  software and full-stack web apps (UI, API, database, auth, regressions).
---

# Verify

Prove the change works on the real artifact before calling it done. Compiling,
linting, typechecking, and passing heavily mocked unit tests are necessary
baselines — never sufficient proof.

## Core Rules

1. **Match the check to the touched surface**: Verify every layer you changed
   through its real interface (rendered UI, live HTTP/RPC endpoint, real
   database read-back, real CLI execution), not only through mocks.
2. **Test failure and boundary paths**: Verify at least one invalid input,
   error state, permission check, or edge case alongside the happy path.
3. **Never fabricate or infer results**: Every item in your report must be
   labeled strictly `Proven`, `Failed`, or `Unverified`. If an environment
   limitation blocks a check, mark it `Unverified` with the exact reason —
   never quietly downgrade it to a pass.
4. **Fix root causes, not assertions**: If a verification check fails, do not
   weaken tests or tweak assertions to hide the mismatch. Trace the root cause,
   fix it, and re-run the check cleanly.
5. **Clean up only what you started**: Tear down dev servers, test processes,
   or temporary fixtures you spawned without disturbing pre-existing user state
   or data.

## Verification Procedure

### 1. Gather the Verification Plan
- Use the Verification Plan approved in **design** (Phase 2).
- If invoked standalone without a plan, derive concrete checks from the git
  diff (`git diff <base>...HEAD` plus working tree) covering every changed
  entry point, contract, data path, and caller.

### 2. Run Baseline Static & Automated Checks
Run the repository's existing quality gates first so basic breakage fails fast:
- Typecheck / build
- Linter / formatter check
- Relevant unit and integration test suites (including newly added behavioral
  tests)

### 3. Verify Real End-to-End Behavior by Surface
For full-stack web apps (UI, APIs, database/migrations, auth, background jobs),
consult [references/fullstack-verification.md](./references/fullstack-verification.md)
and execute every applicable surface check.

For general software surfaces:
- **CLI / Scripts**: Invoke the built/real command with realistic flags,
  piped/file inputs, and bad arguments. Inspect stdout, stderr, exit codes,
  and written files.
- **Libraries / Packages**: Exercise the public API from an external caller
  perspective (integration test or runnable script against realistic data, not
  private internals).
- **State / Persistence / Files**: Write through the real feature path, then
  read back independently (fresh query, fresh process, or direct file
  inspection) to prove durability and exact persisted shape.
- **Regressions**: Exercise neighboring existing flows that share the touched
  module, schema, or endpoint to confirm untouched behavior still works.

### 4. Re-Verify After Fixes
- Whenever verification exposes a defect and you apply a fix, re-run **both**
  the failing check and any affected regression checks after the final edit.
  Evidence from before the last edit is stale.

## Output Format

Produce a **Verification Ledger** with concrete observed evidence:

```markdown
| Check | Surface | Method / Command | Status | Observed Evidence |
| :---- | :------ | :--------------- | :----- | :---------------- |
| Create item flow | UI + API + DB | Submitted form in browser, queried DB | Proven | HTTP 201, row persisted with expected status, rendered in list with 0 console errors |
| Reject invalid payload | API | `curl -X POST ...` | Proven | HTTP 400 with `{ error: "invalid_email" }`, no DB row created |
| Production webhook | External | Live Stripe callback | Unverified | No test webhook secret configured in local env |
```

Include a one-line summary of any processes or temporary test data cleaned up.
