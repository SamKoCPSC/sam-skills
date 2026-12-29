---
name: fd-verify
description: >-
  Prove that implemented software features actually work end to end against the
  real artifact across general and full-stack web surfaces (UI, API, DB, auth,
  CLI, regressions), including visual proof (screenshots/video), run by a fresh
  source-read-only verifier subagent when supported. Use when invoked by
  feature-dev or when the user explicitly asks to verify a change or diff (do
  not trigger on general "build/implement feature" requests — route those to
  feature-dev).
---

# Verify (`fd-verify`)

Independently prove the change works on the real artifact before calling it
done. Compiling, linting, typechecking, and passing mocked unit tests are
necessary baselines — never sufficient proof (see **engineering-principles**
skill #7).

## Fresh Verifier Subagent Execution (Required When Supported)

An independent verifier prevents author blind spots and keeps bulky build,
test, and browser logs out of the primary context (see
**engineering-principles** skill #11):
- **Delegate the initial pass to a fresh verifier subagent** when your harness
  supports subagents. Give it **command and browser execution access** (so it
  can run tests, start local servers, call APIs/DBs, and capture
  screenshots/video), while keeping it **strictly report-only on repository
  files** (never editing tracked source or test files).
- **Reuse on scoped re-verification**: You may **resume/reuse that same
  verifier subagent** for scoped re-verification passes (so it does not
  re-learn how to boot the app); spawn a fresh one only if your harness does
  not support resuming subagents.
- **Give the subagent only**:
  1. Restated user-facing intent and expected observable behavior,
  2. The approved Verification Plan (plus any `Live-Verified` units and visual
     proof scope),
  3. The scoped diff pointer (`<feature-start-sha>..HEAD` plus feature paths,
     excluding off-limits files) so it knows what surfaces and regressions to
     probe,
  4. Any saved pre-edit "Before" baseline screenshot paths plus their capture
     context (URL/route, viewport, data/auth state, interaction steps) and the
     off-limits file list,
  5. Known test, build, dev-server, or DB/CLI commands (if discovered earlier),
  6. The PR number (if open) and its signature (`— fd-verify (agent)`).
  Never pass the author's claims that it already passes or author
  rationalizations.
- **Keep it separate from `fd-simplify` and `fd-review`**: Run verification on
  its own subagent, distinct from both the simplifier and reviewer.
- **Post the ledger on the PR when one is open**: Post the signed Verification
  Ledger as a top-level PR comment (a new one per re-verification round), per
  the **feature-dev** skill's PR review loop reference. Reference visual proof
  by label (hosted URLs only, never local paths) and return the capture paths
  to the caller for presentation in chat.
- **Single-context fallback**: When subagents are unavailable, run the full
  Verification Plan directly with the same report-only discipline before
  applying any fixes.

## Core Rules

1. **Match the check to every touched surface**: Exercise every changed layer
   through its real interface (rendered UI, live HTTP/RPC endpoint, real
   database read-back, real CLI run), not only mocks.
2. **Exercise negative and boundary paths**: Verify invalid inputs, error
   states, auth/permission checks, and edge cases alongside the happy path.
3. **Never fabricate or infer results (and distinguish flaky vs. blocked)**:
   Label every check strictly `Proven`, `Failed`, `Failed (Flaky)`, or
   `Unverified`. Environment or tooling blockers are strictly `Unverified`,
   never `Failed` (so they never trigger a code-fix loop). Re-run any failing
   check **once** to separate deterministic failures from flakiness; if
   outcomes differ, report it as `Failed (Flaky)` with both outputs (`Failed
   (Flaky)` counts as an unresolved `Failed` check).
4. **Report-only on repository files (concrete hygiene)**: Never edit
   repository source files, test files, or assertions — not even for a "quick
   fix". Snapshot `git status --porcelain` **before and after** verification
   and report any unexpected diff. Run tests in non-mutating/CI mode (e.g.,
   `--ci`, never `-u` snapshot writes), install dependencies only in
   lockfile-preserving mode (`npm ci` or equivalent), and keep temporary repro
   scripts, logs, traces, and captures strictly outside the repository. Record
   every failure with exact commands, outputs, and symptoms (explicitly
   flagging suspected *design* flaws per **engineering-principles** skill #9).
5. **Tear down before returning**: Stop any dev servers or browser sessions and
   clean up any test data, database rows, or temporary fixtures you created
   *before returning the report* so follow-up runs never collide with stale
   state or ports, without disturbing pre-existing user state.

## Verification Procedure

### 1. Gather the Verification Plan & Mode
- **Full verification (default)**: Use the Verification Plan approved in
  **fd-design** (plus any units marked `Live-Verified`). When deriving or
  cross-checking checks from git history, scope strictly to
  `<feature-start-sha>..HEAD` plus only the feature's touched paths — never
  pull in pre-existing commits or off-limits user working-tree files. Fall back
  to `git diff <base>...HEAD` plus working tree only when invoked standalone
  without a recorded start commit or off-limits list.
- **Scoped re-verification**: When resuming the verifier subagent (or
  dispatching a fresh one) after fixes resolve prior `Failed` checks or
  follow-up review edits, re-run every previously failed check, affected
  regression checks, and affected "After" visual captures (reusing the original
  "Before" baseline). Evidence collected before the final edit is stale.

### 2. Run Baseline Static & Automated Checks
Run existing repository gates first so basic breakage fails fast:
- Typecheck / build
- Linter / formatter check
- Automated test suites (including newly added TDD tests) in non-mutating mode

### 3. Verify Real End-to-End Behavior by Surface
For full-stack web apps (UI, APIs, DB/migrations, auth, background jobs),
consult [references/fullstack-verification.md](./references/fullstack-verification.md)
and execute every applicable surface check. During the same browser pass,
follow [references/visual-proof.md](./references/visual-proof.md) to capture
screenshots or video recordings (matching any pre-edit "Before" capture
context) as evidence for UI and `Live-Verified` ledger rows.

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

## Output Format (Verification Ledger)

```markdown
## Verification Ledger

**Mode**: <full verification | scoped re-verification>

| Check | Surface | Method / Command | Status | Observed Evidence |
| :---- | :------ | :--------------- | :----- | :---------------- |
| Create item flow | UI + API + DB | Submitted form in browser, queried DB | Proven | HTTP 201, row persisted with expected status, rendered in list with 0 console errors |
| Reject invalid payload | API | `curl -X POST ...` | Proven | HTTP 400 with `{ error: "invalid_email" }`, no DB row created |
| Concurrent submit | API | Two parallel `POST` requests (re-run once) | Failed (Flaky) | Run 1: HTTP 500 deadlock; Run 2: HTTP 201 |
| Production webhook | External | Live webhook delivery | Unverified | No test webhook secret configured in local env |

**Visual Proof**: <labeled screenshots/recordings & before/after pairs with shared artifact paths outside git, or `N/A (<reason>)` / `Unverified (<blocker>)`>
**Suspected Design Flaws**: <concrete evidence if a failure invalidates the design, or "None">
**Git Status Check**: `Unchanged` (before/after `git status --porcelain` match) or `<unexpected diff paths>`
Cleanup: <processes, browsers, test data/DB rows, and fixtures cleaned up before returning, or "None started">.
**Verified Head**: `<commit sha the checks ran against>`

— fd-verify (agent)
```
