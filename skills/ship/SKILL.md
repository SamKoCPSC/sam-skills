---
name: ship
description: >-
  Prepare verified feature work for delivery: sweep diff and comment hygiene,
  structure clean atomic git commits, run a final sanity check, and push or
  open a concise evidence-backed Pull Request. Use as Phase 4 of feature-dev or
  whenever cleaning up commits and shipping a branch.
---

# Ship

Turn a verified working tree into clean, reviewable commits and a high-signal
Pull Request (or ready-to-push local branch).

## Safety Rails

- **Never force-push** a shared or protected branch, rewrite shared remote
  history, or merge/deploy without explicit user confirmation.
- **Never commit directly to `main`/`master`** unless the user explicitly asks
  to. Create a clean feature branch first if needed.
- **Never commit secrets or scratch artifacts**: Check `git status` and staged
  diffs for `.env` files, tokens, credentials, local scratch scripts, or
  accidental build artifacts.

## Shipping Procedure

### 1. Diff & Comment Hygiene Sweep
Inspect `git status` and the full diff against the base branch:
- Remove debug statements (`console.log`, `print`, temporary timers),
  commented-out dead code, unused imports, and stray scratch files.
- **Strip noisy comments**: Delete comments that simply narrate *what* the next
  line does. Keep only concise comments that explain *why* a non-obvious
  invariant, workaround, or external constraint exists. Where a "do not change"
  comment can be enforced by a type, assertion, or test instead, prefer
  enforcing it in code.
- Revert any accidental unrelated edits or formatting churn outside scope.

### 2. Final Sanity Check (If Cleanup Touched Code)
- If Step 1 modified anything beyond prose/docs, re-run the fast automated
  verification suite (typecheck, lint, tests) so the committed tree is proven
  green.

### 3. Structure Atomic, Ordered Commits
- Check recent repository commit style (`git log -n 10 --oneline`) and match
  it. If no convention exists, use Conventional Commits (`feat:`, `fix:`,
  `refactor:`, `test:`, `chore:`) with concise imperative subjects (≤72 chars).
- Organize changes into clean logical commits:
  - Keep a single crisp commit when the feature is small and cohesive.
  - Split into ordered atomic commits when distinct units exist (for example:
    preparatory cleanup/refactor → schema/backend → UI → tests/docs), ensuring
    each commit compiles and makes sense on its own.
- Write commit bodies only when non-obvious context or tradeoffs help future
  readers (`git blame`).

### 4. Sync, Push & Open PR (or Local Handoff)
- Check whether the branch is behind the base branch and note if a rebase is
  needed (ask before rebasing if the branch was already pushed and shared).
- If the user wants a Pull Request (and remote/CLI access is available):
  - Push the branch (`git push -u origin <branch>`).
  - Open the PR (e.g., `gh pr create`) using the template below.
- If the user prefers not to push or open a PR yet (or remote push is
  unavailable), leave the branch cleanly committed locally and report the exact
  branch name, commit list, and ready-to-run push command.

## Pull Request Template

Keep PR descriptions short, direct, and free of filler. Lead with what changes
for the user or caller:

```markdown
## Summary
- <1-3 concise bullets on what changed and why — user/system impact first>

## Design & Tradeoffs
- <key architectural choice, rejected alternative, or notable constraint — omit if trivial>

## Verification
- <exact checks run and observed outcomes (e.g., UI flow, API calls, DB read-back, test suite)>
- <explicitly note anything `Unverified` and why>

## Reviewer Notes
- <highest-risk files to scrutinize, migration/deploy steps, or planned follow-ups — omit if none>
```

## Final Report

Confirm to the user:
- Branch name and ordered commit list (`<sha> <subject>`)
- Link to the created PR (or local branch status if not pushed)
- Any remaining manual follow-ups or `Unverified` items
