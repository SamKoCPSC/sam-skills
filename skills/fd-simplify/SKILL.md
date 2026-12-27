---
name: fd-simplify
description: >-
  Behavior-preserving whole-diff simplification and readability pass that keeps
  diffs minimal, improves clarity through structure and naming, and avoids
  implementation-explaining comments. Use when invoked by feature-dev or when
  the user explicitly asks to simplify or clean up a diff, branch, or files
  without changing behavior (do not trigger on general "build/implement
  feature" requests — route those to feature-dev).
---

# Simplify (`fd-simplify`)

Review the combined feature diff with fresh eyes to make it as **minimal** and
**readable** as possible without changing observable behavior or adding
implementation-explaining comments (see **engineering-principles** skill #2 and
#3).

## Hard Constraints

1. **Minimal diff, high readability**: Optimize for *both* a small diff
   footprint and low reader load. Shrink or clarify code inside the diff —
   never reformat, reorder, or refactor untouched surrounding code for
   aesthetics. Every edit must make the final diff easier to review and
   maintain, not bigger.
2. **Self-documenting code, zero implementation-explaining comments**: Never
   add comments that narrate *what* the code does or explain implementation
   mechanics (e.g., `// validate input`, `// loop over items`). If a block
   needs a comment to explain *what* it does, simplify its structure or naming
   instead. Delete narrating comments introduced in the diff; keep only rare,
   concise *why* comments for non-obvious invariants or external constraints.
3. **Strictly behavior-preserving**: Change zero public contracts, observable
   behaviors, or error semantics. Never weaken tests or assertions to make a
   cleanup pass.
4. **Strictly scoped**: When a feature start commit (`<feature-start-sha>`) is
   recorded, inspect and edit **only** `<feature-start-sha>..HEAD` plus the
   feature's touched paths, excluding any pre-existing off-limits files. Fall
   back to `<base>...HEAD` or explicitly named files only when invoked
   standalone.
5. **Clarity over cleverness**: Never compress clear multi-line logic into
   dense one-liners or extract speculative helpers that add indirection.
6. **"No simplification needed" is a valid result**: If the diff is already
   minimal and clear, make zero edits and move on. Do not churn code to look
   busy.

## Simplification Procedure

### 1. Inspect the Scoped Diff
- Read the complete scoped diff (`git diff <feature-start-sha>..HEAD` plus
  unstaged feature paths, or user-named scope when standalone) as a single
  whole rather than unit by unit.
- Confirm the relevant test suite (and typecheck/lint if available) is green
  before editing. When invoked standalone on code with **no** automated tests,
  warn the user before making structural edits or keep changes strictly local
  and mark `Behavior Preservation: Unverified (no automated tests)`.

### 2. Apply High-Signal Simplifications
Target only improvements that clearly reduce diff size or reader load:
- **Flatten deep nesting**: Replace nested conditionals with guard clauses and
  early returns.
- **Collapse unnecessary indirection**: Inline one-caller wrappers, redundant
  pass-through helpers, or speculative flags/parameters introduced mid-build.
- **Remove cross-unit duplication & glue**: Consolidate genuine repetition or
  temporary glue that accumulated across sequential implementation units.
- **Shrink mutable state & clarify names**: Narrow variable scope, prefer
  direct data flow over mutation, and sharpen ambiguous names on newly added
  symbols.
- **Delete redundant checks & dead paths**: Remove unused branches or defensive
  re-validation already enforced at system boundaries (see
  **engineering-principles** skill #6).
- **Strip implementation-explaining comments**: Remove narrating comments in
  the diff and let clear code carry the intent.

### 3. Verify & WIP Commit
- If edits were made:
  - Re-run the relevant automated test suite (plus typecheck/lint) and confirm
    everything passes cleanly. If a simplification breaks a test or forces a
    test rewrite, revert that edit — simplification must be strictly
    behavior-preserving.
  - Check `git diff --stat <feature-start-sha>..HEAD` (plus unstaged feature
    paths, excluding off-limits files) to confirm the pass simplified rather
    than bloated the diff.
  - Stage **only** the explicit paths touched by simplification
    (`git add <paths>` — never `-A`, `.`, or `commit -a`) and commit
    `wip: simplify` on the local feature branch (unless the user opted out of
    intermediate commits or you are on a standalone non-WIP branch).

## Output Format (Simplification Summary)

```markdown
## Simplification Summary
- `<file>` — <what was simplified/removed and why it improves readability or shrinks the diff>
- Net diff impact: <e.g., "-18 lines across 2 files">
- Verification: `<test/check command>` -> Passed (or `Unverified (<reason>)`)
- Commit: `<sha> wip: simplify` (or `None — no edits needed` / `opt-out`)
```
