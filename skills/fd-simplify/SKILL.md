---
name: fd-simplify
description: >-
  Behavior-preserving whole-diff simplification, readability, and hygiene
  review run by a fresh subagent (when supported) that only comments: it posts
  suggestions (on the PR when one is open) and the implementor applies them.
  Keeps diffs minimal within changed hunks and newly added symbols, targets
  debug/comment/dead code leftovers, and preserves tests. Use when invoked by
  feature-dev or when the user explicitly asks to simplify or clean up a diff,
  branch, or files without changing behavior (do not trigger on general
  "build/implement feature" requests — route those to feature-dev).
---

# Simplify (`fd-simplify`)

Review the combined feature diff with truly fresh eyes and suggest how to make
it as minimal, readable, and clean as possible without changing observable
behavior.

## Fresh Subagent Execution (Required When Supported)

The agent that wrote the code is the worst at spotting its own over-engineering:
- **Delegate to a fresh subagent** when your harness supports subagents. The
  subagent **never edits files**. It posts its suggestions as one signed PR
  review (inline `suggestion` comments + the Simplification Summary as the
  review body, per the **feature-dev** skill's PR review loop reference) or,
  without a PR, returns them as a report. The implementor applies them.
- **Give the subagent only**:
  1. Restated intent,
  2. Approved design spec (if any),
  3. Scoped diff (`<feature-start-sha>..HEAD` plus unstaged feature paths:
     changed hunks plus symbols/files added by the feature, excluding
     off-limits files),
  4. The off-limits file list, test/typecheck/lint commands, the PR number,
     and its signature (`— fd-simplify (agent)`).
  Never pass the author's rationale for why helpers, wrappers, or flags exist.
- **Keep it separate from `fd-verify` and `fd-review`**: **fd-verify** and
  **fd-review** must each run on their own *different* fresh subagent so the
  applied suggestions receive independent verification and audit.
- **Single-context fallback**: When subagents are unavailable, cold-read the
  scoped diff directly (`git diff <feature-start-sha>..HEAD` plus unstaged
  feature paths) rather than relying on memory, and write the suggestions down
  before applying any.

## Hard Constraints

1. **Follow Principles #13 & #14**: Apply **engineering-principles** skill #13
   (*Minimal Diff, Clear Code* — smaller diff first, clearer code when it does
   not grow the diff, short comment only as fallback), #14 (*Plain, Concrete
   Prose*), and #2/#3.
2. **Changed hunks & newly added symbols only**: Scope strictly to the **changed
   hunks plus symbols/files added by the feature** within
   `<feature-start-sha>..HEAD` (plus unstaged feature paths), excluding any
   pre-existing off-limits files. Pre-existing code adjacent to the diff stays
   off-limits even inside a touched file. Fall back to `<base>...HEAD` or
   explicitly named files only when invoked standalone.
3. **Strictly behavior-preserving**: Change zero public contracts, observable
   behaviors, or error semantics (tightening sloppy prose per
   **engineering-principles** skill #14 is allowed **only** on newly added UI
   copy or newly added docs that are not specified verbatim in the approved
   Design Spec and not locked by a contract, localization key, or test
   assertion). When inlining an unnecessary wrapper, updating test imports or
   call targets is allowed **only** while behavioral assertions stay identical;
   never weaken or alter assertions. If an edit breaks an assertion, revert it.
4. **Clarity over cleverness**: Never compress clear multi-line logic into
   dense one-liners or extract speculative helpers.
5. **"No simplification needed" is a valid result**: If the diff is already
   minimal, readable, and clean, post no suggestions, say so in the summary,
   and move on.

## Simplification & Hygiene Procedure

### 1. Inspect the Scoped Diff
- Read the complete scoped diff as a single whole rather than unit by unit.
- Confirm the relevant test suite (and typecheck/lint if available) passes
  before suggesting changes. When invoked standalone on code with **no**
  automated tests, warn the user before suggesting structural edits or keep
  suggestions strictly local and mark
  `Behavior Preservation: Unverified (no automated tests)`.

### 2. Suggest High-Signal Simplifications & Hygiene Cleanup
Within changed hunks and newly added symbols only, post one inline suggestion
per change (with a `suggestion` block when the edit is small):
- **Flatten deep nesting**: Replace nested conditionals with guard clauses and
  early returns.
- **Collapse unnecessary indirection**: Inline one-caller wrappers, redundant
  pass-through helpers, or speculative flags/parameters introduced mid-build.
- **Remove cross-unit duplication & glue**: Consolidate genuine repetition or
  temporary glue that accumulated across sequential implementation units.
- **Shrink mutable state & clarify new names**: Narrow variable scope, prefer
  direct data flow over mutation, and sharpen ambiguous names on newly added
  symbols.
- **Delete redundant checks & dead paths**: Remove unused branches or defensive
  re-validation already enforced at system boundaries (see
  **engineering-principles** skill #6).
- **Strip code-deslop tells**: Remove truly no-op `try/catch` blocks
  (catch-and-rethrow with no added context **only** when no broader or later
  handler would otherwise catch the error) and redundant type casts (**only**
  when typecheck still passes without the cast). Leave non-redundant casts
  (such as `as any` masking a type error) and error-swallowing `try/catch`
  fallbacks alone — list them under `Follow-ups` in the Simplification
  Summary so **fd-review** can judge whether they hide a defect.
- **Deslop newly added UI copy & docs**: Tighten sloppy prose in newly added
  UI copy (toasts, notifications, empty states, form hints, descriptions) and
  newly added docs per **engineering-principles** skill #14 **only** when not
  specified verbatim in the approved Design Spec and not locked by a contract,
  localization key, or test assertion. Treat logs, CLI output, API error
  messages, and spec-/contract-/test-locked copy as off-limits here — suggest
  no rewording and list any sloppy wording under `Follow-ups`.
- **Clean up hygiene leftovers**: Remove debug logs (`console.log`, `print`,
  temporary timers), commented-out code, unused imports, stray scratch files,
  accidental out-of-scope edits introduced by the feature, and redundant
  comments per **engineering-principles** skill #13.

### 3. Implementor Applies, Verifies & Replies
The implementor (or, when invoked standalone, the invoking agent) handles each
suggestion:
- Apply it, or reply with a concrete reason for declining. Re-run the relevant
  automated test suite (plus typecheck/lint) and revert any applied suggestion
  that breaks an assertion, saying so on its thread.
- Check `git diff --stat <feature-start-sha>..HEAD` (plus unstaged feature
  paths, excluding off-limits files) to confirm the result simplified rather
  than bloated the diff.
- Stage **only** the explicit paths touched (`git add <paths>` — never `-A`,
  `.`, or `commit -a`), commit `wip: simplify` (unless the user opted out of
  intermediate commits), push when a PR is open, and reply on every thread
  with the commit or reason, signed `— feature-dev implementor (agent)`.

## Output Format (Simplification Summary)

```markdown
## Simplification Summary
- `<file>:<line>` — <suggested simplification/cleanup and why it improves clarity or shrinks the diff>
- Expected diff impact: <e.g., "about -18 lines across 2 files">
- Baseline checks: `<test/check command>` -> Passed (or `Unverified (<reason>)`)
- Follow-ups: <non-redundant casts, error-swallowing handlers, or off-limits/locked sloppy copy left alone, or "None">
- Result: <N suggestions posted, or "No simplification needed">

— fd-simplify (agent)
```
