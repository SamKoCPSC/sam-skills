---
name: investigate
description: >-
  Read-only codebase investigation before designing or changing code. Use as
  Phase 1 of feature-dev or whenever you need to understand how an existing
  feature works, map data flow and ownership, uncover local conventions, and
  assess blast radius before editing.
---

# Investigate

Build an accurate, evidence-backed mental model of the existing system before
designing or editing a single line of code.

## Hard Constraints

- **Strictly read-only**: Do not create, edit, or delete repository files. Do
  not run commands that mutate repository state, databases, or external
  services.
- **No guessing from filenames**: Read the actual source files along the live
  execution path. Every architectural claim must cite a file path and symbol.
- **Separate facts from inferences**: Mark verified behavior from read code
  distinctly from hypotheses or open questions.

## Investigation Procedure

### 1. Scope the Question
- Restate what feature or change is being considered, what existing behavior
  must remain intact, and what is explicitly out of scope.
- Check recent git history on the relevant directories (`git log -n 10
  --oneline -- <paths>`) to spot recent refactors, conventions, and historical
  constraints.

### 2. Trace the Live Execution Path
- Guard the context window: for multi-layer or unfamiliar subsystems, delegate
  parallel read-only lookups to subagents when available (for example: one for
  UI/callers, one for API/domain logic, one for persistence/schema/tests) and
  synthesize their cited findings.
- Trace end-to-end across every relevant layer:
  - **Entry points**: UI components/pages, routes, API handlers, CLI commands,
    webhooks, or scheduled jobs.
  - **Boundaries & validation**: Request schemas, auth/permission checks,
    serialization, error mapping.
  - **Core logic & state**: Authoritative state owners, data transformations,
    side effects, external service calls.
  - **Persistence & contracts**: Database models, migrations, indexes, shared
    DTOs/types, caches, queues.
  - **Verification setup**: Existing test frameworks, fixtures, dev server
    commands, linters, typecheckers.

### 3. Capture Conventions & Reusable Primitives
- Identify existing helpers, UI components, API wrappers, validation schemas,
  and test utilities in the touched area so new code reuses them instead of
  inventing parallel patterns.
- Note naming, folder structure, error-handling, and state-management
  conventions the codebase already follows.

### 4. Map Blast Radius & Invariants
- Search for all callers, consumers, and dependents of symbols, endpoints,
  components, or tables that the feature will touch.
- List hidden invariants (ordering guarantees, idempotency expectations,
  caching keys, permission gates, backwards-compatibility constraints) that
  could break if changed carelessly.

### 5. Surface Unknowns
- List genuine ambiguities in product requirements, edge cases, or system
  behavior that require user input before designing.
- Report empty searches explicitly (for example, "No existing rate-limit
  middleware found under `src/middleware/`") so gaps are visible.

## Output Format

Produce a concise, cited **Understanding Brief**:

- **Goal & Constraints**: 2–4 bullets (outcome, must-preserve invariants, non-goals).
- **Current System Behavior**: Runtime flow with exact file/symbol references,
  authoritative state owners, and local conventions/primitives to reuse.
- **Blast Radius**: Touched surfaces (UI, API, DB, shared types, jobs, tests)
  and callers at risk.
- **Open Questions / Assumptions**: Numbered decisions needed from the user, or
  "None — ready for Design."

When running inside **feature-dev**, stop here at **Checkpoint 1** and wait for
user confirmation before moving to **design**.
