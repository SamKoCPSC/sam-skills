# Feature Development Checkpoints

Use these exact templates and exit gates when pausing between phases in
`feature-dev`. Keep every checkpoint concise, scannable, and backed by file
paths, symbols, or command output — never vague prose.

---

## Checkpoint 1 — Understanding Gate (After Phase 1: Understand)

### Exit Gate (Verify Before Presenting)
- [ ] Zero files modified in the repository.
- [ ] Relevant runtime paths, data shapes, and callers traced with exact file/symbol citations.
- [ ] Local conventions and reusable primitives identified.
- [ ] Blast radius mapped across all affected layers (UI, API, DB, shared types, background jobs, tests).
- [ ] Unknowns and ambiguities separated from verified facts.

### Presentation Format

```markdown
## Checkpoint 1: Understanding Brief

**Goal & Constraints**
- Outcome: <1-2 sentences on what changes for the user/system>
- Must preserve: <existing behaviors, contracts, or invariants>
- Non-goals: <what is explicitly out of scope>

**Current System Behavior**
- Entry points & flow: <concise trace with file/symbol references>
- Ownership & state: <where the authoritative data/state lives>
- Conventions & reusable primitives: <patterns/helpers to follow instead of reinventing>

**Blast Radius**
- Touched surfaces: <UI / API / DB / CLI / shared types / tests>
- Callers & dependents at risk: <specific files/modules>

**Open Questions / Assumptions**
- <numbered questions requiring user input, or "None — ready to design">

-> Reply to confirm or adjust before I move to **Phase 2: Design**.
```

---

## Checkpoint 2 — Design Gate (After Phase 2: Design)

### Exit Gate (Verify Before Presenting)
- [ ] Zero production or test code written.
- [ ] Design started from caller/user experience inward.
- [ ] At least 2 concrete shapes compared with honest tradeoffs.
- [ ] State ownership, data shapes, and boundary validation explicitly defined.
- [ ] Edge cases and failure modes accounted for.
- [ ] Implementation ordered into small, verifiable units paired with a TDD Test Plan (observable behaviors + test layer, with any `Live-Verified` carve-outs explicit).
- [ ] Verification Plan specifies real end-to-end behavioral checks (not just build/lint).

### Presentation Format

```markdown
## Checkpoint 2: Design Spec

**Recommended Shape (Option A) vs. Alternative (Option B)**
- **Option A (Recommended)**: <concise summary of caller contract, data shapes, and ownership>
- **Option B (Rejected)**: <meaningfully different shape — e.g., thinner or more decoupled>
- **Why A wins**: <concrete tradeoffs: diff size, reader load, invariants, extensibility>
- **What we subtract/simplify first**: <dead code or wrappers removed, or "None">

**Interfaces, Boundaries & File Plan**
- Contracts / types / schema changes: <concise signatures or payload shapes>
- Boundary validation: <what is validated where>
- Files to create / modify / delete:
  - `path/to/file` — <single-line responsibility>

**Edge Cases & Failure Modes**
- <edge case> -> <expected behavior>

**Ordered Implementation Units & Test Plan (TDD)**
1. **<Unit 1>** (`unit` / `integration` / `component` / `e2e`) — test first: <observable happy + boundary/failure cases>
2. **<Unit 2>** (`Live-Verified` if pure visual/CSS) — <reason deferred to live verify>

**Verification Plan (Real End-to-End Proof)**
- [ ] <surface: UI / API / DB / CLI / regression> — <exact live check & expected observed result>

-> Reply to approve or tweak this design and test plan before I start **Phase 3: Implement (TDD) & Verify**.
```

---

## Checkpoint 3 — Implementation, Verification & Review Gate (After Phase 3)

### Exit Gate (Verify Before Presenting)
- [ ] Implementation matches approved Phase 2 design (or any deviation is explicitly explained).
- [ ] Every TDD unit completed Red -> Green -> Refactor (failing behavioral test observed before implementation); any `Live-Verified` units proved in `verify`.
- [ ] Every Verification Plan item executed and recorded as `Proven`, `Failed`, or `Unverified`.
- [ ] Adversarial self-review (`review`) completed on the full diff.
- [ ] All `Must Fix` review findings resolved and affected checks re-run.
- [ ] No unintended edits outside approved scope.

### Presentation Format

```markdown
## Checkpoint 3: Ready to Ship Review

**What Changed**
- <concise bullet list of changes + `git diff --stat` summary>
- Design deviations: <"None" or exact reason for any change from Checkpoint 2>

**TDD Execution Summary**
- <Unit 1> (`unit`/`integration`/`e2e`): <test file> — Red observed (<failure>) -> Green (<command>)
- <Unit N> (`Live-Verified`): verified live in ledger below

**Verification Ledger**
| Check | Surface | Method / Command | Status | Observed Evidence |
| :---- | :------ | :--------------- | :----- | :---------------- |
| ...   | UI/API/DB/Tests | ... | Proven / Failed / Unverified | <concrete output/result> |

**Adversarial Self-Review Summary**
- **Must Fix (Resolved)**: <list of real issues caught and fixed, or "None">
- **Worth Considering (Your Call)**: <optional tradeoffs/improvements with file citations>
- **Dismissed**: <count + one-line summary of filtered non-issues so nothing is hidden>

-> Reply to approve shipping (clean commits + PR / branch handoff), or request changes first.
```
