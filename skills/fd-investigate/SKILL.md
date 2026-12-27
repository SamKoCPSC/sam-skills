---
name: fd-investigate
description: >-
  Strictly read-only codebase investigation for mapping runtime paths, state
  ownership, conventions, test setup, and blast radius. Use when invoked by
  feature-dev or when the user explicitly asks to investigate or trace existing
  code without making edits (do not trigger on general "build/implement feature"
  requests — route those to feature-dev).
---

# Investigate (`fd-investigate`)

Build an accurate, evidence-backed mental model of the existing system before
designing or changing code.

## Hard Constraints

- **Strictly read-only**: Never create, edit, or delete repository files, and
  never run mutating commands.
- **No guessing from filenames**: Read the actual source files along the live
  execution path. Every architectural claim must cite a file path and symbol.
- **Separate facts from inferences**: Distinguish verified code behavior from
  hypotheses, empty searches, and open questions.

## Investigation Procedure

### 1. Scope the Question
- Restate what feature or question is being investigated, what existing
  behavior must remain intact, and what is explicitly out of scope.
- Check recent git history on the relevant paths (`git log -n 10 --oneline --
  <paths>`) to spot recent refactors, conventions, and historical constraints.

### 2. Trace the Live Execution Path
- Guard the context window (see **engineering-principles** skill #11): for
  multi-layer or unfamiliar subsystems, delegate parallel read-only lookups to
  subagents when available (e.g., UI/callers, API/domain, persistence/tests)
  and synthesize cited findings.
- Trace end-to-end across every relevant layer:
  - **Entry points**: UI components/pages, routes, API handlers, CLI commands,
    webhooks, or scheduled jobs.
  - **Boundaries & validation**: Request schemas, auth/permission checks,
    serialization, error mapping.
  - **Core logic & state**: Authoritative state owners, transformations, side
    effects, external calls.
  - **Persistence & contracts**: Database models, migrations, indexes, shared
    DTOs/types, caches, queues.
  - **Test & verification infrastructure**: Existing test runners, commands,
    fixtures, linters, typecheckers, dev servers — or explicitly note if the
    repository has no test runner.

### 3. Capture Conventions & Reusable Primitives
- Identify existing helpers, UI components, API wrappers, validation schemas,
  and test utilities in the touched area so new code reuses them instead of
  inventing parallel patterns.
- Note naming, folder structure, error-handling, and state-management
  conventions the codebase already follows.

### 4. Map Blast Radius & Invariants
- Find all callers, consumers, and dependents of symbols, endpoints,
  components, or tables likely to change.
- List invariants (ordering guarantees, idempotency, caching keys, permission
  gates, backwards-compatibility constraints) that must not break.

### 5. Surface Unknowns
- List genuine product or technical ambiguities requiring a human decision.
- Report empty searches explicitly (e.g., "No rate-limit middleware found under
  `src/middleware/`") so gaps stay visible.

## Output Format (Understanding Brief)

```markdown
## Understanding Brief

**Goal & Constraints**
- Outcome: <1-2 sentences on what changes for the user/system>
- Must preserve: <existing behaviors, contracts, or invariants>
- Non-goals: <what is explicitly out of scope>

**Current System Behavior**
- Entry points & flow: <concise trace with file/symbol references>
- Ownership & state: <where the authoritative data/state lives>
- Conventions & reusable primitives: <patterns/helpers to reuse>
- Test & verification setup: <test runner/commands/fixtures, or "None found">

**Blast Radius**
- Touched surfaces: <UI / API / DB / CLI / shared types / tests>
- Callers & dependents at risk: <specific files/modules>

**Open Questions / Assumptions**
- <numbered decisions requiring user input, or "None">
```
