---
name: design
description: >-
  Caller-first architecture and feature design before writing code. Use as
  Phase 2 of feature-dev or whenever asked to design, architect, or plan a
  non-trivial feature, API, data model, or multi-file change. Compares concrete
  design shapes, defines boundaries and edge cases, and produces an upfront
  TDD test plan and verification plan.
---

# Design

Settle the shape of the data, contracts, boundaries, test plan, and
verification plan before modifying code. A good design makes the
implementation small, obvious, testable, and difficult to misuse.

## Hard Constraints

- **Ground first**: Do not design from assumptions. If the touched codebase has
  not been traced yet, run the **investigate** skill first.
- **Zero code edits**: Design produces a spec, test plan, and verification
  plan — write neither production nor test files until design is approved.
- **No strawman alternatives**: Compare at least two genuinely viable shapes so
  tradeoffs are real, not theater.

## Design Procedure

### 1. Start From the Caller Inward
- Define the experience and contract from the outside in:
  - **Full-stack / UI**: User interaction flow, visible states (loading, empty,
    error, optimistic/confirmed), and URL/navigation behavior first; then the
    API request/response/error contract; then backend logic and schema.
  - **Backend / CLI / Library**: Write the exact caller invocation, input/output
    types, and error shapes first; let internal modules follow.
- Keep callers insulated from internal storage layouts and implementation
  details.

### 2. Model the Domain & Boundaries
- **Single state ownership**: Name the single authoritative owner for each
  piece of state (DB column, server session, URL param, client store, derived
  value). Avoid duplicated state that can drift.
- **Make invalid states unrepresentable**: Prefer discriminated unions, strict
  types, enums, and DB/schema constraints over loose optional fields and
  ad-hoc boolean flags.
- **Boundary Discipline**: Specify exactly where untrusted inputs (HTTP bodies,
  query params, form data, webhooks, external APIs, env vars) are validated and
  parsed so internal logic stays pure.
- **Subtract Before You Add**: Identify dead paths, one-caller wrappers, or
  duplicated code in scope that should be removed or simplified first.

### 3. Compare Concrete Shapes
- Sketch **at least two meaningfully different options** (Option A and Option B)
  covering data shape, ownership, and module boundaries.
- Evaluate both honestly against:
  - **Smallest Complete Change**: Total diff size and cognitive load for a
    future reader.
  - **Invariant strength**: How hard it is to introduce bugs or drift.
  - **Blast radius & reversibility**: Impact on existing callers, migrations,
    and rollback safety.
- Recommend one option clearly and explain why the alternative lost. Push back
  candidly if the requested requirement itself has a simpler or cleaner framing.

### 4. Map Edge Cases & Failure Modes
Explicitly decide behavior for every applicable case:
- Missing, malformed, or extreme inputs (empty, huge, duplicate, unicode/tz).
- Authentication, authorization, and tenant/ownership boundaries.
- Concurrency, retries, idempotency, and partial failures across services/DB.
- Backwards compatibility (existing DB rows, rolling deploys, old clients).
- Failure UX (what the user sees and how they recover).

### 5. Sequence Into Verifiable Units & Test Plan (TDD)
- Break implementation into small, ordered vertical units (typically 2–6 steps)
  where each unit compiles, leaves the repo coherent, and runs through a
  vertical Red -> Green -> Refactor cycle.
- Name exact files to create, modify, or delete with a one-line responsibility
  for each.
- For every unit, specify its **Test Plan**:
  - **Test layer**: `unit` (pure domain/parsing/state), `integration` (API +
    DB + auth boundaries), or `component` / `e2e` (interactive UI journeys).
  - **Observable behaviors to test first**: concrete happy-path, boundary, and
    failure assertions — never internal implementation details.
  - **Live-Verified carve-out**: mark pure visual layout, CSS styling, or
    static copy units explicitly as `Live-Verified` (proved in **verify**
    rather than brittle test-first assertions).

### 6. Write the Upfront Verification Plan
- Complement the automated TDD Test Plan with concrete, live end-to-end checks
  **before** writing code.
- Cover every touched surface (rendered UI flow, live API calls, DB migration
  and read-back, CLI run, regressions). Do not write "verify tests pass" as the
  sole plan.

### 7. State the Friction Rule Triggers
- Note the core assumptions of the chosen design. During implementation, if
  fitting code or clean behavioral tests into this design requires repeated
  type casts, excessive mocking, unexpected optional fields, or awkward
  cross-layer glue, stop implementing and revisit the design instead of piling
  on workarounds.

## Output Format

Present a concise **Design Spec**:
- **Recommended Shape (Option A) vs. Alternative (Option B)** + tradeoffs and
  anything to subtract/simplify first.
- **Interfaces, Boundaries & File Plan**: Key types/contracts/schemas,
  boundary validation points, and exact file list.
- **Edge Cases & Failure Modes**: Concrete edge case → expected behavior list.
- **Ordered Implementation Units & Test Plan (TDD)**: Numbered vertical units,
  each paired with its test layer and behavioral test cases (or `Live-Verified`
  reason).
- **Verification Plan**: Checklist of real live end-to-end checks and expected
  observed results.

When running inside **feature-dev**, stop here at **Checkpoint 2** and wait for
user sign-off before writing any test or production code.
