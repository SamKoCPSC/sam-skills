---
name: feature-dev
description: >-
  End-to-end, checkpoint-driven framework for developing software features with
  high engineering rigor. Use when the user asks to build, implement, or plan a
  new software feature or non-trivial enhancement. Guides work through four
  explicit phases — Understand, Design, Implement & Verify, and Ship — pausing
  for user approval at each phase boundary.
---

# Feature Development Framework

Drive feature work through four disciplined phases with explicit human
checkpoints between phases. The goal is less code, sharper design, proven
behavior, and clean, reviewable commits.

## Non-Negotiable Rules

1. **Track the workflow visibly**: Immediately initialize your checklist or task
   tracker with all four phases and checkpoints before doing anything else. Keep
   every step visible; if a step is skipped, mark why instead of dropping it.
2. **Respect hard phase gates**: Make **zero** production or test code edits
   during Phase 1 (Understand) and Phase 2 (Design). Pause at Checkpoints 1, 2,
   and 3 and wait for explicit user approval before advancing.
3. **Fast-track trivial edits**: If the request is genuinely tiny (e.g., a
   single-file change under ~20 lines with zero design, contract, or
   blast-radius ambiguity), say so upfront and ask the user whether to skip
   straight to implementation and verification instead of running full ceremony.
4. **Never fabricate proof**: Every TDD failure/pass and every verification
   item must be executed against the real artifact or explicitly marked
   `Unverified` with the reason.
5. **Honor the Friction Rule**: During Phase 3, if implementing or testing the
   approved design forces repeated workarounds (type casts, excessive mocking,
   unexpected optional fields, awkward adapters, leaking abstractions),
   **stop** and surface a revised design option to the user instead of hacking
   around it.

## Principles Quick-Index

Load the **engineering-principles** skill for full definitions and decision
tests. Apply the matching principle whenever its trigger fires:

| When... | Apply |
| :------ | :---- |
| Starting in an existing codebase | **Understand Before Changing** |
| Scoping code or considering an abstraction | **Smallest Complete Change**, **Subtract Before You Add** |
| Defining UI, API, or module contracts | **Design From the Caller Inward** |
| Adding state, flags, or branching logic | **Single State Ownership & Domain Modeling** |
| Parsing input, HTTP, DB, or external data | **Boundary Discipline** |
| Claiming anything works | **Prove Real Behavior** |
| Planning, writing, or updating tests | **Test Behavior, Not Implementation** |
| Hitting bugs or repeated design workarounds | **Fix Root Causes and Respect Friction** |
| Splitting edits and git commits | **Sequence Into Verifiable Units** |
| Scanning large areas or reviewing diffs | **Guard the Context Window** |
| Evaluating tradeoffs or reporting status | **Candor Over Sycophancy** |

## The Four Phases

Read [references/checkpoints.md](./references/checkpoints.md) for the exact
output structure and exit gates required at each checkpoint.

### Phase 0: Frame the Request (Lightweight)
- Restate the desired outcome, constraints, and non-goals in 2–4 plain
  sentences.
- Check repository status (`git status`, current branch, base branch) without
  modifying files.
- Initialize the visible phase checklist:
  1. Phase 1: Understand (`investigate`) → Checkpoint 1
  2. Phase 2: Design (`design`) → Checkpoint 2
  3. Phase 3: Implement (`tdd`), Verify (`verify`), & Review (`review`) → Checkpoint 3
  4. Phase 4: Ship (`ship`)

### Phase 1: Understand
- Follow the **investigate** skill. Stay strictly read-only.
- Map the existing runtime flow, ownership, local conventions, reusable
  primitives, and blast radius.
- **STOP at Checkpoint 1**: Present the Understanding Brief per
  [references/checkpoints.md](./references/checkpoints.md), including any open
  questions or ambiguities. Do not begin designing or editing until the user
  confirms.

### Phase 2: Design
- Follow the **design** skill. Still make zero production or test code edits.
- Design from the caller/user experience inward, compare at least two concrete
  shapes, define boundaries and edge cases, sequence verifiable units paired
  with a **TDD Test Plan**, and write an explicit Verification Plan.
- **STOP at Checkpoint 2**: Present the Design Spec and Test Plan per
  [references/checkpoints.md](./references/checkpoints.md). Do not write any
  test or production code until the user approves.

### Phase 3: Implement (TDD), Verify & Self-Review

#### 3a. Implement (Test-Driven)
- Ensure work happens on a dedicated feature branch off the base branch (do not
  edit directly on `main`/`master` unless the user explicitly asks to).
- Follow the **tdd** skill to execute the approved Phase 2 units in order via
  vertical **Red -> Green -> Refactor** cycles (observing each behavioral test
  fail for the expected reason before implementing it; deferring explicitly
  marked `Live-Verified` visual/CSS units to Phase 3b).
- Keep diffs tightly scoped to the approved design. Do not bundle unrelated
  refactors, formatting churn, or speculative abstractions.
- Apply the **Friction Rule**: if repeated hacks or heavy mocking signal a
  flawed design shape, pause immediately and escalate to the user with the
  concrete friction and a cleaner alternative.

#### 3b. Verify
- Follow the **verify** skill to execute every check in the Phase 2
  Verification Plan against the real artifact (UI flow, live API, DB read-back,
  CLI, and regression suite).
- Record exact commands/actions and observed outcomes. Fix failures at their
  root cause and re-run.

#### 3c. Adversarial Self-Review
- Follow the **review** skill on the full diff (`<base>...HEAD` plus working
  tree), ideally in a fresh subagent context to avoid confirmation bias.
- Resolve all `Must Fix` findings and re-run affected verification checks.
- Keep `Worth Considering` and `Dismissed` findings visible for the user.

- **STOP at Checkpoint 3**: Present the Implementation, TDD Summary,
  Verification Ledger, and Self-Review Report per
  [references/checkpoints.md](./references/checkpoints.md). Do not commit final
  history, push, or open a PR until the user approves.

### Phase 4: Ship
- Follow the **ship** skill:
  - Sweep the diff for noisy comments, debug leftovers, and dead code.
  - Organize changes into clean, logical, atomic commits matching repo
    conventions.
  - Re-run a quick sanity check if cleanup modified code.
  - Push and open a high-signal PR with verification evidence (or leave the
    branch ready locally if the user prefers not to open a PR).

## Mode Overrides

- **Explicit user override**: If the user explicitly asks to skip a checkpoint
  or run multiple phases continuously (e.g., "skip Checkpoint 1 and go straight
  to a design proposal" or "implement and verify without pausing until ship"),
  honor that instruction for the current task while still executing every
  underlying discipline (understand → design → tdd → verify → review).
- **Always pause for irreversible actions**: Never force-push shared branches,
  delete production/user data, run destructive migrations on live databases, or
  deploy without explicit confirmation, even under an autonomy override.
