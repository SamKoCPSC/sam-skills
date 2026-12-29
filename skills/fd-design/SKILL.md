---
name: fd-design
description: >-
  Caller-first software architecture and technical design specification with
  upfront TDD test plan and verification plan. Use when invoked by feature-dev
  or when the user explicitly asks for a technical architecture design before
  coding (do not trigger on visual/UI styling requests or general
  "build/implement feature" prompts — route feature prompts to feature-dev).
---

# Design (`fd-design`)

Settle data shapes, contracts, boundaries, test plan, and verification plan
before writing any code. A sharp design keeps implementation small, obvious,
testable, and difficult to misuse.

## Hard Constraints

- **Ground first**: Do not design from assumptions. If the touched codebase has
  not been traced yet, run the **fd-investigate** skill first.
- **Zero code edits**: Produce a spec, test plan, and verification plan — write
  neither production nor test files during design.
- **No strawman alternatives**: Compare at least two genuinely viable shapes so
  tradeoffs are real, not theater.

## Design Procedure

### 1. Start From the Caller Inward
Apply **engineering-principles** skill #4 (and #14 when specifying user-facing
copy or error messages):
- **Full-stack / UI**: Define user interaction flow, visible states (loading,
  empty, error, optimistic/confirmed), and URL/navigation behavior first; then
  API request/response/error contracts; then backend logic and schema.
- **Backend / CLI / Library**: Define caller invocation, public input/output
  types, and error shapes first; let internal modules follow.

### 2. Model the Domain & Boundaries
Apply **engineering-principles** skill #2, #3, #5, and #6:
- **Single state ownership**: Name the authoritative owner for each piece of
  state (DB, server session, URL, client store, derived value).
- **Make invalid states unrepresentable**: Prefer discriminated unions, strict
  types, enums, and schema constraints over loose booleans and optional fields.
- **Boundary Discipline**: Specify exactly where untrusted inputs are validated
  and parsed so internal logic stays pure.
- **Subtract Before You Add**: Identify dead paths, one-caller wrappers, or
  duplicated code in scope to delete or simplify first.

### 3. Compare Concrete Shapes
- Sketch **two candidate shapes** with meaningfully different data shapes,
  ownership, or module boundaries.
- **Optional independent alternative subagent (high-stakes or contested
  designs)**: When the feature introduces a new subsystem, schema redesign,
  cross-cutting state/auth boundary, or high-cost tradeoff — or when the user
  asks for a second opinion — delegate sketching an independent candidate shape
  to a **fresh read-only subagent** (when supported). Give it **only** the
  goal/constraints and the **fd-investigate** Understanding Brief — **never**
  show it your own candidate shape or preferred direction.
  - If it produces a genuinely distinct shape, compare both candidly (you may
    make the subagent's shape the Recommended Shape or adopt its strongest
    boundary/type ideas).
  - If it converges on the same core shape, report that convergence honestly
    rather than inventing a strawman alternative.
  - Skip this subagent on routine, well-bounded features to avoid unnecessary
    latency and token overhead.
- Evaluate both shapes on diff size / reader load, invariant strength, and
  blast radius / reversibility. Pick the Recommended Shape clearly, and push
  back candidly if the requirement itself has a cleaner framing.

### 4. Map Edge Cases & Failure Modes
Decide explicit behavior for every applicable case: missing/malformed/extreme
inputs, auth/authorization and tenant boundaries, concurrency/retries/idempotency,
partial failures, backwards compatibility with existing rows/clients, and
failure UX.

### 5. Sequence Verifiable Units & Test Plan (TDD)
- Break implementation into small, ordered vertical units (typically 2–6 steps)
  that each run cleanly through **fd-tdd** (`Red -> Green -> Refactor`).
- Name exact files to create, modify, or delete with a one-line responsibility
  each.
- Pair every unit with its **Test Plan**:
  - **Test layer**: `unit`, `integration`, `component`, `e2e`, or
    `Live-Verified` (for pure visual layout, CSS styling, animations, or static
    copy verified live in **fd-verify**).
  - **Observable behaviors to test first**: concrete happy-path, boundary, and
    failure assertions — never internal implementation details.
- **If the repository has no test runner**: Decide explicitly here — either add
  minimal test-runner setup as Unit 1, or mark units `Live-Verified` with clear
  justification — never defer this silently to implementation.

### 6. Write the Upfront Live Verification Plan
- Complement automated TDD tests with concrete live end-to-end checks across
  every touched surface (UI flow, live API calls, DB migration and read-back,
  CLI run, regressions). Never write "tests pass" as the sole plan.
- Specify whether visual proof applies in **fd-verify** (`screenshots`,
  `video`, `before/after` with a pre-edit baseline, or `N/A`) and list which
  key flows/states should be captured.

### 7. Note Key Assumptions (Friction Triggers)
- List the 1–3 core assumptions of the chosen design that, if violated during
  implementation or testing, invoke the **Friction Rule** (see
  **engineering-principles** skill #9).

## Output Format (Design Spec)

```markdown
## Design Spec

**Recommended Shape vs. Alternative Shape**
- **Recommended Shape** *(source: `main agent` | `independent subagent` | `converged` — omit source if single-agent)*: <caller contract, data shapes, ownership>
- **Alternative Shape** *(source: `main agent` | `independent subagent` — omit if single-agent)*: <meaningfully different viable shape>
- **Why Recommended wins**: <concrete tradeoffs: diff size, reader load, invariants, reversibility>
- **What we subtract/simplify first**: <dead code/wrappers removed, or "None">

**Interfaces, Boundaries & File Plan**
- Contracts / types / schema changes: <concise signatures or payload shapes>
- Boundary validation: <what is validated where>
- Test infrastructure decision: <existing runner used, minimal setup in Unit 1, or `Live-Verified`-only rationale>
- Files to create / modify / delete:
  - `path/to/file` — <single-line responsibility>

**Edge Cases & Failure Modes**
- <edge case> -> <expected behavior>

**Ordered Implementation Units & Test Plan (TDD)**
1. **<Unit 1>** (`unit` | `integration` | `component` | `e2e`) — test first: <observable happy + boundary/failure cases>
2. **<Unit N>** (`Live-Verified`) — <reason deferred to live verification>

**Verification Plan (Real End-to-End Proof)**
- [ ] <surface: UI / API / DB / CLI / regression> — <exact live check & expected observed result>
- Visual proof (`fd-verify`): <`screenshots` / `video` / `before/after` (pre-edit baseline) + key states/flows to capture, or `N/A (<reason>)`>

**Key Assumptions (Friction Triggers)**
- <assumption that, if broken during implementation/testing, requires revising the design>
```
