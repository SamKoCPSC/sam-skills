# 3D PR Review Loop (Optional)

When building 3D assets and web/native integrations inside a GitHub repository
with remote + `gh` access, you can open a ready-for-review Pull Request at the
end of Phase 4 (`3d-web-integrate`) so Phase 5 (`3d-verify` and `3d-review`)
runs directly on the PR as signed comments and review threads — aligned with
the **feature-dev** skill's PR review loop.

**Fallback (local-only / standalone)**: Skip this loop if working outside a git
repo, without remote/`gh` access, or if the user prefers deferring PR creation
to Phase 6 (for example, to avoid pushing large intermediate `.blend`/`.glb`
binary revisions across fix rounds). Each pass then returns the same signed
report in-session for Checkpoint 3.

## Roles & Signatures

Every agent posts through the user's GitHub account, so every comment and reply
must end with that agent's signature line:

| Agent | Posts | Signature (last line) |
| :---- | :---- | :-------------------- |
| Builder / Integrator (main agent, **3d-blender** / **3d-web-integrate**) | PR, fix replies, Checkpoint 3 summary | `— 3d-workflow builder (agent)` |
| **3d-verify** subagent | 3D Verification Ledger comment | `— 3d-verify (agent)` |
| **3d-review** subagent | Inline findings + 3D Review Report | `— 3d-review (agent)` |

- Because the PR uses the user's account, post reviews with `event: COMMENT`
  and state severity in bold (`**Must Fix**` / `**Worth Considering**`).
- Pass each subagent the PR number, the scoped diff, and its signature. Never
  point a subagent at the PR description or pass the builder's rationale.

## 1. Open the PR (End of Phase 4)

1. **Pre-push safety gate**: Inspect `<feature-start-sha>..HEAD`. Stop if it
   includes secrets, `.env` files, credentials, concept scratch PNGs, temp
   multi-view render captures, build outputs, or Pre-Flight off-limits paths.
   Confirm every committed `.blend`/`.glb`/`.usdz`/`.fbx` is an intentional
   project asset (using Git LFS if the repo configures it).
2. Push without force: `git push -u origin <branch>`.
3. Open the PR ready for review (draft only if asked):
   `gh pr create --base <base> --head <branch> --title "<conventional title>" --body-file <file>`,
   using the **fd-ship** PR template with Verification marked `Pending (Phase 5)`.
4. Record the PR number in the checklist.

## 2. Posting Feedback (Phase 5a & 5b)

- **`3d-verify` (top-level comment)**: Post the signed 3D Verification Ledger
  via `gh pr comment <n> --body-file <file>` (a new comment per re-verification
  round). Reference multi-view and browser renders by label or hosted URLs only
  — **never** leave broken local paths in PR markdown — and return local capture
  paths to the caller for chat presentation.
- **`3d-review` (one signed review per pass)**: Post via
  `gh api repos/{owner}/{repo}/pulls/<n>/reviews --input review.json` with
  `{"commit_id": "<head-sha>", "event": "COMMENT", "body": "<3D Review Report>", "comments": [{"path": "<file>", "line": <n>, "side": "RIGHT", "body": "**Must Fix** ..."}]}`.
  - Put findings on `bpy` script or app integration diff lines as inline
    comments (using `suggestion` blocks for small concrete edits).
  - Put visual Concept-vs-Final findings, binary-asset findings, out-of-diff
    callers, and `Dismissed` items in the review body with view/metric citations.

## 3. Builder Fixes & Replies

- Answer every inline thread and review-body finding: fix it, or push back with
  a concrete reason. Answer `Worth Considering` items too (apply or explain why
  not).
- After each fix round, commit (`wip: <fix>`), push without force, reply on
  each inline thread:
  `gh api repos/{owner}/{repo}/pulls/<n>/comments/<comment-id>/replies -f body="Fixed in <sha>: <one line>\n\n— 3d-workflow builder (agent)"`,
  and post a signed top-level PR reply covering any review-body visual or
  binary-asset findings. Find comment IDs with
  `gh api repos/{owner}/{repo}/pulls/<n>/comments --paginate`.
- **Only the commenting side resolves threads**. The builder never resolves a
  thread itself. **3d-review** resolves its own inline threads during scoped
  re-review via GraphQL `resolveReviewThread(input: {threadId})` (and confirms
  review-body `Must Fix` items in its scoped re-review body), or replies and
  leaves a thread open if the fix or rationale does not hold up.

## 4. Ready for Checkpoint 3

Before presenting Checkpoint 3, confirm:
- every PR thread and review-body finding has a builder reply,
- every inline `Must Fix` thread is resolved by **3d-review** (and every
  review-body `Must Fix` item is confirmed resolved in scoped re-review),
- the latest **3d-verify** ledger comment reflects the final pushed `HEAD`.

Post the signed Checkpoint 3 summary comment on the PR and present the PR link
alongside the visual concept-vs-final proof in chat. Read user replies in chat
or on the PR (`gh pr view <n> --comments` and review comments API).
