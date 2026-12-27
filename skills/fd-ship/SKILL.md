---
name: fd-ship
description: >-
  Prepare verified feature work for delivery: sweep diff and comment hygiene,
  reorganize local WIP commits into clean atomic commits, re-run fast sanity
  checks, capture visual proof (screenshots or video, including before/after
  when relevant), and push or open an evidence-backed Pull Request. Use when
  invoked by feature-dev or when the user explicitly asks to clean up commits
  and ship a branch (do not trigger on general "build/implement feature"
  requests — route those to feature-dev).
---

# Ship (`fd-ship`)

Turn a verified feature branch into clean, reviewable atomic commits, visual
proof (when applicable), and a high-signal Pull Request (or ready-to-push local
branch).

## Safety Rails

- **Never force-push** a shared or protected branch, rewrite already-pushed
  shared remote history, or merge/deploy without explicit user confirmation.
- **Never commit directly to `main`/`master`** unless explicitly requested.
- **Never commit secrets, scratch files, or visual proof binaries**: Inspect
  `git status` and staged diffs for `.env` files, tokens, credentials, scratch
  scripts, screenshots/recordings, or accidental build outputs.

## Shipping Procedure

### 1. Diff & Comment Hygiene Sweep
Inspect `git status` and the scoped feature diff — `<feature-start-sha>..HEAD`
plus only the feature's touched paths (falling back to `<base>...HEAD` only
when invoked standalone without a recorded start commit or off-limits list):
- Remove debug logs (`console.log`, `print`, temporary timers), commented-out
  code, unused imports, and stray scratch files introduced by this feature.
- **Strip noisy comments**: Delete comments that narrate *what* the code does.
  Keep only concise comments explaining *why* a non-obvious invariant or
  external constraint exists; prefer enforcing constraints via types,
  assertions, or tests where practical.
- Revert only accidental edits *this feature* introduced outside approved scope
  — **never** revert or modify pre-existing off-limits user files.

### 2. Reorganize Into Clean Atomic Commits
- Check recent commit style (`git log -n 10 --oneline`) and match it (default
  to Conventional Commits: `feat:`, `fix:`, `refactor:`, `test:`, `chore:` with
  imperative subjects <= 72 chars).
- **Consolidating local `wip:` commits**: If Phase 3 produced unpushed local
  `wip:` unit commits, reorganize **only** `<feature-start-sha>..HEAD` with
  `git reset --mixed <feature-start-sha>` (or, when invoked standalone without
  a recorded start commit, `git reset --mixed` to the parent of the earliest
  contiguous trailing local `wip:` commit — never blindly to `merge-base`).
  Using `--mixed` keeps working-tree edits intact while unstaging them so you
  can explicitly stage **only** the feature's file paths per atomic commit
  (`git add <paths>`, never `-A`, `.`, or `commit -a`). Pre-existing user
  commits and off-limits working-tree files must remain untouched. Keep a
  single crisp commit for small cohesive features, or split by logical unit
  (preparatory cleanup -> core logic/schema -> UI -> tests/docs) where each
  commit compiles and makes sense on its own. If the branch is already pushed
  and shared, keep existing commits intact and add clean follow-up commits
  instead of rewriting history.
- Add commit bodies only when non-obvious context or tradeoffs help future
  readers (`git blame`).

### 3. Final Sanity Check
- If Step 1 edited executable code or Step 2 reorganized commits, re-run the
  fast automated check suite (typecheck, lint, tests) on the final committed
  tree to prove it is green.

### 4. Capture Visual Proof (When Applicable)
- When the feature has a visible user-facing surface (or the Phase 2
  Verification Plan calls for visual proof), follow
  [references/visual-proof.md](./references/visual-proof.md) on the final
  committed tree before pushing or opening the PR.
- Include before/after comparisons when modifying existing UI, store captures
  strictly outside the git tree, and tear down any server or temporary worktree
  you started.
- **Stop before pushing** if visual capture reveals a defect so it can be fixed
  and re-verified first.
- If visual proof does not apply (pure backend, library, or DB-only change),
  note `Visual Proof: N/A (<reason>)` and proceed.

### 5. Sync, Push & Open PR (or Local Handoff)
- Check whether the branch is behind the base branch and note if a rebase is
  needed (ask before rebasing already-pushed shared branches).
- If opening a Pull Request (and remote/CLI access is available):
  - Push the branch (`git push -u origin <branch>`).
  - Open the PR (e.g., `gh pr create`) using the template below.
- If the user prefers not to open a PR yet (or remote push is unavailable),
  leave the branch cleanly committed locally and report the exact branch name,
  commit list, and push command.

## Output Format (PR Template & Final Report)

### Pull Request Template

```markdown
## Summary
- <1-3 concise bullets on what changed and why — user/system impact first>

## Design & Tradeoffs
- <key architectural choice, rejected alternative, or notable constraint — omit if trivial>

## Verification
- <exact checks run and observed outcomes (UI flow, API calls, DB read-back, test suite)>
- **Visual Proof**: <summary of captured screenshots/recordings & before/after comparisons (hosted URLs only — never broken local paths), or `N/A (<reason>)` / `Unverified (<blocker>)`>
- <explicitly note anything else `Unverified` and why>

## Reviewer Notes
- <highest-risk files to scrutinize, migration/deploy steps, or follow-ups — omit if none>
```

### Final Report
Report concisely:
- Branch name and ordered commit list (`<sha> <subject>`)
- Link to the created PR (or local branch status if not pushed)
- **Visual Proof**: present/embed captured screenshots or recordings (including before/after pairs) with labels and exact artifact paths, or `N/A` / `Unverified` with reason
- Any remaining manual follow-ups or `Unverified` items
- If changes were stashed during Pre-Flight or Checkpoint 2/2b, report the stash ref (`git stash list`) and offer `git stash pop`
