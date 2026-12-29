# PR Review Loop

Once 3a is green, the implementor opens a ready-for-review Pull Request. From
then on, every Phase 3 pass leaves its feedback on the PR, and the implementor
fixes and replies there. The PR becomes the visible record of the whole loop.

## Roles & Signatures

Every agent posts through the user's GitHub account, so each comment and reply
must end with that agent's signature line so readers can tell who wrote it:

| Agent | Posts | Signature (last line) |
| :---- | :---- | :-------------------- |
| Implementor (main agent, **fd-tdd**) | PR, fix replies, Checkpoint 3 summary | `— feature-dev implementor (agent)` |
| **fd-simplify** subagent | Inline suggestions + Simplification Summary | `— fd-simplify (agent)` |
| **fd-verify** subagent | Verification Ledger comment | `— fd-verify (agent)` |
| **fd-review** subagent | Inline findings + Self-Review Report | `— fd-review (agent)` |

- The PR shares the user's account, so it cannot be formally approved or have
  changes requested. Post reviews with `event: COMMENT` and state severity in
  the comment text (e.g., `**Must Fix**`).
- Give each subagent the PR number, the scoped diff, and its signature. Never
  point it at the PR description or pass the implementor's rationale (the
  independence rules in each stage skill still apply).

## 1. Open the PR (End of 3a)

1. **Pre-push safety gate**: Before the first push, inspect the files in
   `<feature-start-sha>..HEAD`. Stop if they include secrets, `.env` files,
   credentials, visual proof captures, build outputs, or Pre-Flight off-limits
   paths, because pushed history is hard to scrub. (Debug leftovers are fine
   here; 3b and 3d catch them.)
2. Push without force: `git push -u origin <branch>`.
3. Open the PR ready for review (draft only if the user asked):
   `gh pr create --base <base> --head <branch> --title "<conventional title>" --body-file <file>`,
   using the **fd-ship** PR template with Verification marked `Pending (3c)`.
4. Record the PR number in the checklist.

**Fallback**: If the user declined a PR, or there is no remote or `gh` access,
skip this section. Each pass then returns the same signed content as a report,
and the implementor answers each item in the Checkpoint 3 Change Summary.

## 2. Posting Feedback (3b, 3c, 3d)

- **Inline comments**: Post one review per pass so findings arrive together:
  `gh api repos/{owner}/{repo}/pulls/<n>/reviews --input review.json` with
  `{"commit_id": "<head-sha>", "event": "COMMENT", "body": "<summary report>", "comments": [{"path": "<file>", "line": <n>, "side": "RIGHT", "body": "<finding>"}]}`.
  Inline comments must target lines in the PR diff. Put findings about
  unchanged code (e.g., blast-radius callers) in the review body with
  `file:line`.
- **Suggestions**: Use GitHub `suggestion` blocks for small concrete edits.
- **Top-level comments**: `gh pr comment <n> --body-file <file>` (used for the
  Verification Ledger).

## 3. Implementor Fixes & Replies

- Address every thread. Fix it, or push back with a concrete reason. Never
  leave a thread unanswered.
- After each fix round, re-run the relevant tests, commit (`wip: <fix>`), push
  without force, then reply on each thread:
  `gh api repos/{owner}/{repo}/pulls/<n>/comments/<comment-id>/replies -f body="Fixed in <sha>: <one line> ..."`.
  Find comment IDs with `gh api repos/{owner}/{repo}/pulls/<n>/comments --paginate`.
- **Only the commenting side resolves threads**. The implementor never resolves
  a thread itself. **fd-review** resolves its own threads during scoped
  re-review, and resolves **fd-simplify** threads during its full pass once it
  has audited the applied change. Resolve with the GraphQL
  `resolveReviewThread(input: {threadId})` mutation, using thread IDs from
  `pullRequest { reviewThreads { nodes { id isResolved comments(first: 1) { nodes { databaseId } } } } }`.
  If a reply does not hold up, reply on the thread and leave it open.

## 4. Ready for Checkpoint 3

Before presenting Checkpoint 3, confirm:
- every thread has an implementor reply,
- every `Must Fix` thread is resolved by **fd-review**,
- the latest **fd-verify** ledger comment reflects the final pushed head.

Then post the Checkpoint 3 summary as a signed PR comment and link the PR in
chat. The user can answer in chat or on the PR. Read PR feedback with
`gh pr view <n> --comments` and the review comments API above.
