---
name: fd-ship
description: >-
  Prepare verified, approved feature work for delivery without editing source
  code: run a read-only hygiene gate, reorganize local WIP commits into clean
  atomic commits, package verified visual proof, and push and open an
  evidence-backed Pull Request. Use when invoked by feature-dev or when the
  user explicitly asks to clean up commits and ship a branch (do not trigger on
  general "build/implement feature" requests — route those to feature-dev).
---

# Ship (`fd-ship`)

Turn a verified, approved feature branch into clean atomic commits, packaged
visual proof (when applicable), and a high-signal Pull Request (or
ready-to-push local branch) without modifying source code post-approval.

## Safety Rails

- **Strictly read-only for source code**: Never edit source files inside
  `fd-ship`. Code cleanup belongs in **fd-simplify** before verification and
  review; if leftovers appear here, stop and report them instead of applying
  unreviewed post-approval edits.
- **Never force-push** a shared or protected branch, rewrite already-pushed
  shared remote history, or merge/deploy without explicit user confirmation.
- **Never commit directly to `main`/`master`** unless explicitly requested.
- **Never commit secrets, scratch files, or visual proof binaries**: Inspect
  `git status` and staged diffs for `.env` files, tokens, credentials, scratch
  scripts, screenshots/recordings, or accidental build outputs.

## Shipping Procedure

### 1. Read-Only Hygiene Gate
Inspect `git status` and the scoped feature diff — `<feature-start-sha>..HEAD`
plus only the feature's touched paths (falling back to `<base>...HEAD` only
when invoked standalone without a recorded start commit or off-limits list) —
never inspecting or touching Pre-Flight off-limits files:
- Check for leftover debug logs, commented-out code, unused imports, stray
  scratch files, accidental out-of-scope edits introduced by the feature, or
  comment violations per **engineering-principles** skill #13.
- **If any leftovers are found**: **stop before reorganizing commits, pushing,
  or opening the PR**, and report the exact `file:line` findings so they are
  cleaned up and re-verified before shipping.

### 2. Reorganize Into Clean Atomic Commits
- Check recent commit style (`git log -n 10 --oneline`) and match it (default
  to Conventional Commits: `feat:`, `fix:`, `refactor:`, `test:`, `chore:` with
  imperative subjects <= 72 chars).
- **Consolidating local `wip:` commits**: Record the pre-reorganization
  `HEAD` hash, then reorganize **only** `<feature-start-sha>..HEAD` with
  `git reset --mixed <feature-start-sha>` (or, when invoked standalone without
  a recorded start commit, `git reset --mixed` to the parent of the earliest
  contiguous trailing local `wip:` commit — never blindly to `merge-base`).
  Using `--mixed` keeps working-tree edits intact while unstaging them so you
  can explicitly stage **only** the feature's file paths per atomic commit
  (`git add <paths>`, never `-A`, `.`, or `commit -a`). Pre-existing user
  commits and off-limits working-tree files must remain untouched. Keep a
  single crisp commit for small cohesive features, or split by logical unit
  (preparatory cleanup -> core logic/schema -> UI -> tests/docs) where each
  commit makes sense on its own (run a quick build/typecheck on intermediate
  commits when cheap; otherwise treat intermediate compilability as
  best-effort).
- Confirm `git diff <pre-reorg-sha>..HEAD` is empty so the final committed tree
  is byte-for-byte identical to the verified, approved tree.
- If the branch is already pushed and shared, keep existing commits intact and
  add clean follow-up commits instead of rewriting history.
- Add commit bodies only when non-obvious context or tradeoffs help future
  readers (`git blame`), following **engineering-principles** skill #14.

### 3. Package Visual Proof (Reuse From `fd-verify`)
- Reuse the screenshots or video recordings (and before/after pairs) already
  captured during **fd-verify** — do **not** re-run the browser.
- Capture visual proof (following the **fd-verify** skill's visual proof guide,
  including its standalone temporary-worktree fallback for "Before" baselines)
  **only** if `fd-ship` was invoked standalone on a user-facing change with no
  earlier captures. Stop before pushing if a standalone capture reveals a
  visual defect.
- If visual proof does not apply, record `Visual Proof: N/A (<reason>)`.

### 4. Sync, Push & Open PR (or Local Handoff)
- Check whether the branch is behind the base branch and note if a rebase is
  needed (ask before rebasing already-pushed shared branches).
- **Open a PR by default**: Checkpoint 3 approval already covers pushing the
  feature branch and opening a PR, so do not stop to ask again. When a remote
  and CLI access are available:
  - Push the branch (`git push -u origin <branch>`).
  - Open the PR against the base branch (e.g., `gh pr create --base <base>`)
    using the template below, writing plain, concrete prose per
    **engineering-principles** skill #14. Open it as a draft only if the user
    asked for one.
- Fall back to a local handoff **only** if the user declined a PR, or the push
  or PR creation fails (no remote, no CLI auth). Leave the branch cleanly
  committed locally and report the exact blocker, branch name, commit list, and
  push command.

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
