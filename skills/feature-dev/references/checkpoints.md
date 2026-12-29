# Feature Development Checkpoints

Each stage skill owns its own output format. This file defines **only** the
orchestration exit gates, Smart Checkpoint 1 trigger criteria, checkpoint
assembly order, and the Checkpoint 2b design-revision delta.

---

## Checkpoint 1 — Smart Understanding Gate (After Phase 1: Understand)

### Exit Gate (Verify Before Advancing or Pausing)
- [ ] Zero files modified in the repository.
- [ ] Live execution paths, state ownership, and callers traced with exact file/symbol citations.
- [ ] Local conventions, test infrastructure, and reusable primitives identified.
- [ ] Blast radius mapped across all affected layers.
- [ ] Facts separated from inferences and open questions.

### Smart Trigger Rule
- **Pause at Checkpoint 1** when **any** of the following holds:
  - Open product or technical questions require a human decision before designing.
  - Requirements conflict with existing system invariants or conventions.
  - Investigation reveals unexpected or high-risk blast radius (e.g., auth, shared schema/migrations, breaking external contracts).
  - The user explicitly asked to stop after Phase 1.
- **Otherwise (clear, bounded, zero open questions)**: Do **not** pause — proceed straight to Phase 2 (`fd-design`) and include the Understanding Brief at the top of **Checkpoint 2**.

### When Pausing
Present the **fd-investigate** skill's Understanding Brief verbatim, then ask:
> Reply to confirm or resolve the open questions before I move to **Phase 2: Design**.

---

## Checkpoint 2 — Design & Test Plan Gate (After Phase 2: Design)

### Exit Gate (Verify Before Presenting)
- [ ] Zero production or test code written.
- [ ] Design starts from caller/user experience inward.
- [ ] At least two genuinely viable shapes compared with honest tradeoffs.
- [ ] State ownership, data shapes, and boundary validation explicitly defined.
- [ ] Edge cases and failure modes mapped.
- [ ] Ordered vertical units paired with a TDD Test Plan (including test layer and any `Live-Verified` carve-outs, or an explicit decision if the repo has no test runner).
- [ ] Upfront live Verification Plan covers every touched surface (not just build/lint).
- [ ] If Pre-Flight recorded off-limits dirty paths, checked the Design Spec's file plan for overlap — any overlapping paths are called out so the user can stash or commit before Phase 3.

### Assembly
1. If Checkpoint 1 did not pause, present the **fd-investigate** Understanding Brief first (compactly).
2. Present the **fd-design** Design Spec verbatim.
3. If any planned files overlap Pre-Flight off-limits dirty paths, list those overlapping files explicitly and ask the user to stash or commit them before Phase 3. After the user stashes or commits, re-run `git status --porcelain` and refresh the off-limits list.
4. Stop and ask:
   > Reply to approve or adjust this design and test plan before I start **Phase 3: Implement (TDD), Simplify, Verify & Review**. Once tests pass, I'll push the branch and open a ready-for-review PR for the review loop. Say so if you want a draft PR or prefer to keep everything local.

---

## Checkpoint 2b — Design Revision Delta Gate (Triggered Mid-Phase 3)

Use when the **Friction Rule** (see **engineering-principles** skill #9), live
verification, or Checkpoint 3 feedback exposes a flaw in the approved design.

### Exit Gate (Verify Before Presenting)
- [ ] Implementation paused; no further speculative patches applied.
- [ ] Concrete friction or failed assumption cited with file/test evidence.
- [ ] Explicit disposition declared for every already-completed unit (`keep`, `update`, or `revert`).
- [ ] Any newly added files in the revised plan checked against Pre-Flight off-limits dirty paths (overlap flagged for user to stash/commit, then `git status --porcelain` re-run to refresh the off-limits list before resuming).

### Presentation Format

```markdown
## Checkpoint 2b: Design Revision

**Why the Approved Design Needs Revision**
- <concrete friction, broken assumption, or verification finding with file/test citation>

**Spec & Test Plan Delta** (changed sections only)
- <updated contract, data shape, file plan, or test/verification units>

**Impact on Completed Units**
- `<unit / commit>` — `keep` | `update` | `revert` (<one-line reason>)

-> Reply to approve this revision before I resume Phase 3.
```

---

## Checkpoint 3 — Ready to Ship Gate (After Phase 3: Implement, Simplify, Verify & Review)

### Exit Gate (Verify Before Presenting)
- [ ] Implementation matches approved design (or every deviation was approved at Checkpoint 2b / explicitly explained).
- [ ] Every TDD unit completed Red -> Green -> Refactor with a green WIP commit per unit (unless the user opted out of intermediate commits), and any `Live-Verified` units proved in `fd-verify`.
- [ ] Whole-diff simplification, readability, and hygiene pass (**fd-simplify**, via a fresh subagent when supported) completed with tests green (or noted as unnecessary).
- [ ] Every Verification Plan item executed via **fd-verify** (on a fresh verifier subagent when supported) and labeled `Proven`, `Failed`, `Failed (Flaky)`, or `Unverified` with zero unresolved `Failed` checks (including `Failed (Flaky)`), and applicable visual proof (including before/after pairs when planned) captured against the final post-fix state.
- [ ] Any `Suspected Design Flaws` flagged by **fd-verify** were either routed through Checkpoint 2b or surfaced verbatim in Change Summary with rationale for treating them as localized bugs.
- [ ] **fd-review** completed on the scoped feature diff (`<feature-start-sha>..HEAD` plus feature paths); all `Must Fix` findings fixed, re-verified, and covered by a scoped re-review on the fix diff.
- [ ] No unintended edits outside approved scope, and all Pre-Flight off-limits files remain untouched.
- [ ] PR loop (unless in local fallback): every PR thread has a signed implementor reply, every `Must Fix` thread is resolved by **fd-review**, and the latest **fd-verify** ledger comment matches the final pushed head (see [pr-review-loop.md](./pr-review-loop.md)).

### Assembly
Present the following blocks in order (and post them as a signed PR comment when a PR is open), then stop and ask for approval before Phase 4 (`fd-ship`):
1. **Change Summary**: PR link, concise bullets, `git diff --stat <feature-start-sha>..HEAD` (plus any unstaged feature paths, excluding off-limits files), WIP commit list, concise **fd-simplify** note (suggestions applied or pushed back, or "No simplification needed"), any design deviations (`None` if exact), and any verifier `Suspected Design Flaws` treated as localized bugs (verbatim flag + rationale).
2. **fd-tdd** TDD Execution Summary.
3. **fd-verify** Verification Ledger (including presented/embedded visual proof and before/after pairs when applicable).
4. **fd-review** Self-Review Report (including scoped re-review outcome if `Must Fix` edits were made).

> Review the PR on GitHub or reply here. Approve to run **Phase 4: Ship** (read-only hygiene gate, final PR description with verification and visual proof), or request changes first. Merging stays with you.
