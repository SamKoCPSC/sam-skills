---
name: fd-ship
description: >-
  Prepare verified, approved feature work for delivery without editing source
  code: run a read-only hygiene gate, consolidate unpushed WIP commits (or
  recommend squash-merge for a pushed PR branch), package verified visual
  proof, and finalize (or open) an evidence-backed Pull Request. Use when
  invoked by feature-dev or when the
  user explicitly asks to clean up commits and ship a branch (do not trigger on
  general "build/implement feature" requests — route those to feature-dev).
---

# Ship (`fd-ship`)

Finalize a verified, approved feature branch: a passing hygiene gate, packaged
visual proof (when applicable), and a high-signal Pull Request (usually the one
opened at the end of 3a, or a ready-to-push local branch) without modifying
source code post-approval.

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
- **If any leftovers are found**: **stop before touching commits, pushing, or
  finalizing the PR**, and report the exact `file:line` findings so they are
  cleaned up and re-verified before shipping.

### 2. Commit History
- **Already pushed (PR opened in 3a)**: Keep the pushed commits intact — never
  rewrite them. Recommend **Squash and merge** with the PR title (Conventional
  Commits style) as the squash subject so `main` still gets one clean commit.
- **Local only (fallback or standalone)**: Check recent commit style
  (`git log -n 10 --oneline`) and match it (default to Conventional Commits:
  `feat:`, `fix:`, `refactor:`, `test:`, `chore:` with imperative subjects
  <= 72 chars). Record the pre-reorganization `HEAD` hash, then reorganize
  **only** `<feature-start-sha>..HEAD` with `git reset --mixed
  <feature-start-sha>` (or, when invoked standalone without a recorded start
  commit, `git reset --mixed` to the parent of the earliest contiguous
  trailing local `wip:` commit — never blindly to `merge-base`). Using
  `--mixed` keeps working-tree edits intact while unstaging them so you can
  explicitly stage **only** the feature's file paths per atomic commit
  (`git add <paths>`, never `-A`, `.`, or `commit -a`). Pre-existing user
  commits and off-limits working-tree files must remain untouched. Keep a
  single crisp commit for small cohesive features, or split by logical unit
  (preparatory cleanup -> core logic/schema -> UI -> tests/docs) where each
  commit makes sense on its own (run a quick build/typecheck on intermediate
  commits when cheap; otherwise treat intermediate compilability as
  best-effort). Confirm `git diff <pre-reorg-sha>..HEAD` is empty so the final
  committed tree is byte-for-byte identical to the verified, approved tree.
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

### 4. Finalize the PR (or Local Handoff)
- Check whether the branch is behind the base branch and note if a rebase is
  needed (ask before rebasing already-pushed shared branches).
- **PR already open**: Rewrite its description with the template below
  (`gh pr edit <n> --body-file <file>`), replacing `Pending` verification with
  the final ledger results, and confirm every review thread is answered. Leave
  merging to the user.
- **No PR yet** (standalone, or the 3a step was skipped): Checkpoint 3 approval
  covers pushing and opening one, so do not stop to ask again. Push
  (`git push -u origin <branch>`) and open it against the base branch
  (`gh pr create --base <base> --head <branch>`) with the template below,
  ready for review unless the user asked for a draft.
- Write PR text in plain, concrete prose per **engineering-principles** skill
  #14, and sign agent-written PR text and comments per the **feature-dev**
  skill's PR review loop reference.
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
- <exact checks run and observed outcomes (UI flow, API calls, DB read-back, test suite), or `Pending (3c)` when opening the PR at the end of 3a>
- **Visual Proof**: <summary of captured screenshots/recordings & before/after comparisons (hosted URLs only — never broken local paths), or `N/A (<reason>)` / `Unverified (<blocker>)`>
- <explicitly note anything else `Unverified` and why>

## Review Loop
- <one line per pass, e.g. "fd-simplify: 4 suggestions, 3 applied, 1 declined"; "fd-review: 2 Must Fix fixed and resolved" — omit when opening the PR>

## Reviewer Notes
- <highest-risk files to scrutinize, migration/deploy steps, or follow-ups — omit if none>

— feature-dev implementor (agent)
```

### Final Report
Report concisely:
- Branch name and ordered commit list (`<sha> <subject>`)
- Link to the PR (or local branch status if not pushed), and for pushed `wip:` history, a **Squash and merge** recommendation with the suggested squash subject
- **Visual Proof**: present/embed captured screenshots or recordings (including before/after pairs) with labels and exact artifact paths, or `N/A` / `Unverified` with reason
- Any remaining manual follow-ups or `Unverified` items
- If changes were stashed during Pre-Flight or Checkpoint 2/2b, report the stash ref (`git stash list`) and offer `git stash pop`
