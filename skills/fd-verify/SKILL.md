---
name: fd-verify
description: >-
  Prove that implemented software features actually work end to end against the
  real artifact across general and full-stack web surfaces (UI, API, DB, auth,
  CLI, regressions), including visual proof (screenshots/video) when applicable.
  Use when invoked by feature-dev or when the user explicitly asks to verify a
  change or diff (do not trigger on general "build/implement feature" requests
  — route those to feature-dev).
---

# Verify (`fd-verify`)

Prove the change works on the real artifact before calling it done. Compiling,
linting, typechecking, and passing mocked unit tests are necessary baselines —
never sufficient proof (see **engineering-principles** skill #7).

## Core Rules

1. **Match the check to every touched surface**: Exercise every changed layer
   through its real interface (rendered UI, live HTTP/RPC endpoint, real
   database read-back, real CLI run), not only mocks.
2. **Exercise negative and boundary paths**: Verify invalid inputs, error
   states, auth/permission checks, and edge cases alongside the happy path.
3. **Never fabricate or infer results**: Label every check strictly `Proven`,
   `Failed`, or `Unverified`. If an environment constraint blocks a check, mark
   it `Unverified` with the exact blocker — never downgrade it to a pass.
4. **Fix root causes, not assertions**: If verification fails on a localized
   bug, fix the root cause and re-run. If verification reveals the *design*
   itself is flawed, stop and report the design flaw instead of hacking a
   workaround (see **engineering-principles** skill #9).
5. **Clean up only what you started**: Tear down dev servers, test processes,
   or temporary fixtures you spawned without disturbing pre-existing user state.

## Verification Procedure

### 1. Gather the Verification Plan
- Use the Verification Plan approved in **fd-design** (plus any units marked
  `Live-Verified`).
- When deriving or cross-checking checks from git history, scope strictly to
  `<feature-start-sha>..HEAD` plus only the feature's touched paths — never
  pull in pre-existing commits or off-limits user working-tree files. Fall back
  to `git diff <base>...HEAD` plus working tree only when invoked standalone
  without a recorded start commit or off-limits list.

### 2. Run Baseline Static & Automated Checks
Run existing repository gates first so basic breakage fails fast:
- Typecheck / build
- Linter / formatter check
- Automated test suites (including newly added TDD tests)

### 3. Verify Real End-to-End Behavior by Surface
For full-stack web apps (UI, APIs, DB/migrations, auth, background jobs),
consult [references/fullstack-verification.md](./references/fullstack-verification.md)
and execute every applicable surface check. During the same browser pass,
follow [references/visual-proof.md](./references/visual-proof.md) to capture
screenshots or video recordings (paired with any pre-edit "Before" baseline) as
evidence for UI and `Live-Verified` ledger rows.

For general software surfaces:
- **CLI / Scripts**: Run the real command with realistic flags, inputs, and bad
  arguments; inspect stdout, stderr, exit codes, and written files.
- **Libraries / Packages**: Exercise the public API from an external caller
  perspective against realistic data.
- **State / Persistence / Files**: Write through the feature path, then read
  back independently (fresh query, fresh process, or direct file inspection) to
  prove durability and persisted shape.
- **Regressions**: Exercise neighboring existing flows sharing the touched
  module, schema, or endpoint.

### 4. Re-Verify After Fixes
Evidence collected before the final edit is stale. Whenever a fix is applied,
re-run the failing check, re-run affected regression checks, and re-capture any
affected "After" visual proof after the last edit.

## Output Format (Verification Ledger)

```markdown
## Verification Ledger

| Check | Surface | Method / Command | Status | Observed Evidence |
| :---- | :------ | :--------------- | :----- | :---------------- |
| Create item flow | UI + API + DB | Submitted form in browser, queried DB | Proven | HTTP 201, row persisted with expected status, rendered in list with 0 console errors |
| Reject invalid payload | API | `curl -X POST ...` | Proven | HTTP 400 with `{ error: "invalid_email" }`, no DB row created |
| Production webhook | External | Live webhook delivery | Unverified | No test webhook secret configured in local env |

**Visual Proof**: <labeled screenshots/recordings & before/after pairs with artifact paths (stored outside git), or `N/A (<reason>)` / `Unverified (<blocker>)`>
Cleanup: <one-line note of processes/fixtures stopped or "None started">.
```
