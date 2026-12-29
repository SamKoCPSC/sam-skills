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
| Balancing diff size, readability, and comments | 13. **Minimal Diff, Clear Code** |
| Writing user-facing copy, errors, logs, docs, or PR text | 14. **Plain, Concrete Prose** |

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
  3. Phase 3: Implement (`fd-tdd`) -> open PR, Simplify (`fd-simplify`), Verify (`fd-verify`), Review (`fd-review`) -> Checkpoint 3
  4. Phase 4: Ship (`fd-ship`)

## The Four Phases

Read [references/checkpoints.md](./references/checkpoints.md) for exit gates,
Smart Checkpoint 1 criteria, Checkpoint 2b format, and checkpoint assembly, and
[references/transitions.md](./references/transitions.md) for backtrack paths.

### Phase 1: Understand
- Follow the **fd-investigate** skill (strictly read-only).
- Apply **Smart Checkpoint 1** per
  [references/checkpoints.md](./references/checkpoints.md).

### Phase 2: Design
- Follow the **fd-design** skill (still zero production or test code edits).
- **STOP at Checkpoint 2** per
  [references/checkpoints.md](./references/checkpoints.md) before writing any
  test or production code.

### Phase 3: Implement (TDD), Simplify, Verify & Self-Review

#### 3a. Implement (`fd-tdd`)
- Work on a dedicated feature branch off the base branch (never directly on
  `main`/`master` unless asked). Once on the branch (after any Pre-Flight stash
  or commit is settled), run `git rev-parse HEAD` and record the **literal
  commit hash** (`<feature-start-sha>`) in the checklist — not a shell variable
  — so 3b–3d and Phase 4 scope strictly to `<feature-start-sha>..HEAD` and this
  feature's paths.
- If the Phase 2 Verification Plan calls for **before/after** visual proof,
  capture the "Before" baseline now (untouched at `<feature-start-sha>`, before
  edits or DB migrations) per the **fd-verify** skill's visual proof guide,
  record capture context (URL, viewport, data/auth state, steps) alongside the
  saved paths for 3c, and stop any dev server started in 3a to avoid port
  clashes.
- Follow the **fd-tdd** skill for each approved unit (vertical Red -> Green ->
  Refactor + `wip: <unit>` commit unless opted out). Stay strictly within the
  approved design and never touch Pre-Flight off-limits files.
- **Open the PR once all units are green** (pre-push safety gate, push,
  ready-for-review PR) per
  [references/pr-review-loop.md](./references/pr-review-loop.md). From here
  on, 3b–3d post signed feedback on the PR; you fix, push, and reply.

#### 3b. Simplify (`fd-simplify`)
- Delegate **fd-simplify** to a **fresh subagent** when supported (separate
  from `fd-verify` and `fd-review`), scoped to changed hunks plus symbols/files
  added by the feature within `<feature-start-sha>..HEAD` (excluding off-limits
  files). It only posts suggestions (skill #13, #14, hygiene); you apply them.

#### 3c. Verify (`fd-verify`)
- Delegate **fd-verify** to a **fresh verifier subagent** when supported
  (source-read-only, separate from `fd-simplify` and `fd-review`, with command
  and browser execution) on the Phase 2 Verification Plan, `Live-Verified`
  units, and any saved 3a "Before" paths; it posts its ledger on the PR. Route
  `Failed` checks or design flaws per [references/transitions.md](./references/transitions.md).

#### 3d. Adversarial Self-Review (`fd-review`)
- Delegate **fd-review** to a **fresh read-only subagent** (separate from
  `fd-simplify` and `fd-verify`) on `<feature-start-sha>..HEAD` plus feature
  paths (excluding off-limits files); it posts inline PR findings. Route
  `Must Fix` findings per [references/transitions.md](./references/transitions.md).
- **STOP at Checkpoint 3** per
  [references/checkpoints.md](./references/checkpoints.md) before shipping.

### Phase 4: Ship
- Follow the **fd-ship** skill (strictly **read-only for source code**): run
  the hygiene gate, package visual proof, and finalize the PR without
  rewriting pushed history. On hygiene leftovers, stop and route back per
  [references/transitions.md](./references/transitions.md).

## Mode Overrides

- **Explicit user override**: Honor explicit checkpoint overrides (e.g., "skip
  Checkpoint 3 and stop only for design approval at Checkpoint 2") while still
  running every underlying discipline (`fd-investigate` -> `fd-design` ->
  `fd-tdd` -> `fd-simplify` -> `fd-verify` -> `fd-review`).
- **Always pause for irreversible actions**: Never force-push shared branches,
  delete production/user data, run destructive migrations on live databases, or
  deploy without explicit confirmation, even under an autonomy override.
