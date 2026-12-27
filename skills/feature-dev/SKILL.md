---
name: feature-dev
description: >-
  End-to-end, checkpoint-driven, test-driven framework for developing software
  features with high engineering rigor. Primary entrypoint whenever the user
  asks to build, implement, or plan a new software feature or non-trivial
  enhancement. Guides work through four explicit phases — Understand, Design,
  Implement/Verify/Review, and Ship — with human checkpoints and revision loops.
---

# Feature Development Framework

Drive feature work through four disciplined phases with human checkpoints
between phases. Goal: less code, sharper design, test-driven execution, proven
real behavior, and clean, reviewable commits.

## Non-Negotiable Rules

1. **Track the workflow visibly**: Immediately initialize your checklist or task
   tracker with all four phases and checkpoints before starting. Keep every
   step visible; if a step is skipped (e.g., Smart Checkpoint 1), note why.
2. **Respect hard phase gates**: Make **zero** production or test code edits
   during Phase 1 (Understand) and Phase 2 (Design). Pause for user approval at
   every active checkpoint (Smart Checkpoint 1, Checkpoint 2, Checkpoint 2b if
   triggered, and Checkpoint 3).
3. **Fast-track trivial edits**: If the request is genuinely tiny (e.g., a
   single-file change under ~20 lines with zero design, contract, or
   blast-radius ambiguity), say so upfront and ask whether to skip directly to
   **fd-tdd** + **fd-verify** instead of running full ceremony.
4. **Never fabricate proof**: Every TDD failure/pass and every verification
   check must be executed against the real artifact or explicitly marked
   `Unverified` with the reason.
5. **Respect the Friction Rule**: Follow Principle #9 of the
   **engineering-principles** skill — when implementation or tests fight the
   design, stop and trigger **Checkpoint 2b** instead of piling on workarounds.

## Principles Quick-Index

The **engineering-principles** skill is the single authoritative home for
shared engineering rules. Consult it whenever a trigger fires and you need the
full rule or decision test:

| When... | Principle |
| :------ | :-------- |
| Starting in an existing codebase | 1. **Understand Before Changing** |
| Scoping code or considering an abstraction | 2. **Smallest Complete Change**, 3. **Subtract Before You Add** |
| Defining UI, API, or module contracts | 4. **Design From the Caller Inward** |
| Adding state, flags, or branching logic | 5. **Single State Ownership & Domain Modeling** |
| Parsing input, HTTP, DB, or external data | 6. **Boundary Discipline** |
| Claiming anything works | 7. **Prove Real Behavior** |
| Planning, writing, or updating tests | 8. **Test Behavior, Not Implementation** |
| Hitting bugs or design/test friction | 9. **Fix Root Causes and Respect Friction** |
| Splitting edits and git commits | 10. **Sequence Into Verifiable Units** |
| Scanning large areas or reviewing diffs | 11. **Guard the Context Window** |
| Evaluating tradeoffs or reporting status | 12. **Candor Over Sycophancy** |

## Pre-Flight

Before Phase 1:
- Restate the desired outcome, constraints, and non-goals in 2–4 plain
  sentences.
- Inspect repository state (`git status --porcelain`, current branch, base
  branch) without modifying files. **If the working tree is dirty**, pause and
  ask the user whether to stash, commit, or work on top of the existing
  changes. If the user chooses **work on top**, record the exact pre-existing
  dirty paths from `git status --porcelain` in the checklist as **off-limits**
  (never edit, stage, review, or revert them).
- Initialize the visible phase checklist:
  1. Phase 1: Understand (`fd-investigate`) -> Smart Checkpoint 1
  2. Phase 2: Design (`fd-design`) -> Checkpoint 2
  3. Phase 3: Implement (`fd-tdd`), Simplify (`fd-simplify`), Verify (`fd-verify`), Review (`fd-review`) -> Checkpoint 3
  4. Phase 4: Ship (`fd-ship`)

## The Four Phases

Read [references/checkpoints.md](./references/checkpoints.md) for exit gates,
Smart Checkpoint 1 criteria, Checkpoint 2b format, and checkpoint assembly.

### Phase 1: Understand
- Follow the **fd-investigate** skill (strictly read-only).
- Apply **Smart Checkpoint 1** per
  [references/checkpoints.md](./references/checkpoints.md): pause if there are
  open questions, requirement conflicts, or unexpected/high-risk blast radius;
  otherwise proceed straight to Phase 2 and carry the Understanding Brief into
  Checkpoint 2.

### Phase 2: Design
- Follow the **fd-design** skill (still zero production or test code edits).
- **STOP at Checkpoint 2** per
  [references/checkpoints.md](./references/checkpoints.md). Do not write any
  test or production code until the user approves the design and test plan.

### Phase 3: Implement (TDD), Simplify, Verify & Self-Review

#### 3a. Implement (`fd-tdd`)
- Ensure work runs on a dedicated feature branch off the base branch (do not
  edit directly on `main`/`master` unless explicitly asked). Once on the branch
  (after any Pre-Flight stash or commit is settled), run `git rev-parse HEAD`
  and record the **literal commit hash** (`<feature-start-sha>`) in the
  checklist — not a shell variable — so Phase 3b, 3c, 3d, and Phase 4 scope
  strictly to `<feature-start-sha>..HEAD` and this feature's touched paths.
- If the approved Phase 2 Verification Plan calls for **before/after** visual
  proof, capture the "Before" baseline screenshot(s) now — while the tree is
  still untouched at `<feature-start-sha>` (before edits or DB migrations) —
  following the **fd-verify** skill's visual proof guide.
- Follow the **fd-tdd** skill to implement each approved Phase 2 unit in order
  via vertical Red -> Green -> Refactor cycles, creating a clean local WIP
  commit (`wip: <unit>`) after each green unit (unless the user opted out) so
  every unit is a restore point.
- Keep diffs strictly scoped to the approved design and never touch Pre-Flight
  off-limits files.

#### 3b. Simplify (`fd-simplify`)
- Follow the **fd-simplify** skill on the scoped feature diff
  (`<feature-start-sha>..HEAD` plus feature paths, excluding Pre-Flight
  off-limits files) to minimize diff size, improve readability through clean
  structure and naming, and strip implementation-explaining comments without
  changing behavior. Skip edits if the diff is already minimal and clear.

#### 3c. Verify (`fd-verify`)
- Follow the **fd-verify** skill to execute every check in the Phase 2
  Verification Plan against the real artifact (plus any `Live-Verified` units)
  and capture applicable "After" visual proof (screenshots or video, paired
  with any 3a "Before" baseline) during the same browser pass.

#### 3d. Adversarial Self-Review (`fd-review`)
- Follow the **fd-review** skill on the scoped feature diff
  (`<feature-start-sha>..HEAD` plus only the feature's touched paths, excluding
  any Pre-Flight off-limits files), preferring a fresh read-only subagent
  context.
- If `Must Fix` findings appear, apply the fixes and run the **Review Fix
  Loop** below before presenting Checkpoint 3.

- **STOP at Checkpoint 3** per
  [references/checkpoints.md](./references/checkpoints.md). Do not rewrite
  history, push, or open a PR until the user approves.

### Phase 4: Ship
- Follow the **fd-ship** skill to sweep comment/diff hygiene, reorganize local
  WIP commits into clean atomic commits, verify the final tree if code changed,
  reuse the Phase 3 visual proof captures (re-capturing only if hygiene edits
  modified rendered code), and push/open a PR (or hand off the local branch).

## Transitions & Loops

Feature work is rarely strictly linear. Follow these exact backtrack paths:

- **Design flaw mid-Phase 3** (Friction Rule fires in 3a, or `fd-verify` proves
  the *design* is wrong rather than a localized bug): stop implementing and
  present **Checkpoint 2b (Design Revision)** per
  [references/checkpoints.md](./references/checkpoints.md) showing only the
  changed spec/test-plan sections and whether each finished unit is kept,
  updated, or reverted. Wait for approval before resuming 3a.
- **Review Fix Loop** (`fd-review` reports `Must Fix` findings): fix each root
  cause (adding a failing regression test via **fd-tdd** when appropriate;
  re-run **fd-simplify** only if the fix introduced multi-file complexity),
  re-run affected **fd-verify** checks (including re-capturing affected "After"
  visual proof if rendered UI changed), and run a **scoped `fd-review`** on
  just the fix diff so the fix itself is reviewed before Checkpoint 3.
- **User requests changes at Checkpoint 3**:
  - Design, contract, or scope change -> **Checkpoint 2b** -> Phase 3.
  - Code or behavior adjustment -> **3a (`fd-tdd`) -> (3b `fd-simplify` if
    non-trivial) -> 3c (`fd-verify`) -> scoped 3d (`fd-review`) -> Checkpoint
    3**.
  - Missing verification evidence only -> **3c (`fd-verify`) -> Checkpoint 3**.
- **Hygiene edit in `fd-ship` changes rendered code and re-capture exposes a
  visual defect**: stop before pushing or opening the PR and route back through
  **3a (`fd-tdd`) -> 3c (`fd-verify`) -> scoped 3d (`fd-review`) -> Checkpoint
  3**, then re-run **fd-ship** once approved.

## Mode Overrides

- **Explicit user override**: Honor explicit checkpoint overrides (e.g., "skip
  Checkpoint 3 and stop only for design approval at Checkpoint 2") while still
  running every underlying discipline (`fd-investigate` -> `fd-design` ->
  `fd-tdd` -> `fd-simplify` -> `fd-verify` -> `fd-review`).
- **Always pause for irreversible actions**: Never force-push shared branches,
  delete production/user data, run destructive migrations on live databases, or
  deploy without explicit confirmation, even under an autonomy override.
