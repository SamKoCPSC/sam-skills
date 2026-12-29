---
name: engineering-principles
description: >-
  Core engineering principles governing feature design, implementation,
  verification, and delivery quality. Activate when making architectural
  decisions, reviewing diffs, simplifying bloated code, or whenever the user
  invokes a principle by name (e.g., "Smallest Complete Change", "Boundary
  Discipline", "Prove Real Behavior").
---

# Engineering Principles

These principles govern how software features are investigated, designed,
implemented, verified, and shipped. Do not treat them as decorative slogans:
whenever a principle applies, name the concrete decision it changed.

## Scope & Simplicity

### 1. Understand Before Changing
- **Trigger**: Starting any feature, bug fix, or modification in an existing codebase.
- **Rule**: Trace live execution paths, data flow, ownership, tests, and local conventions before proposing a design or editing a file.
- **Decision test**: Can you cite the exact files, callers, and invariants your change must preserve?

### 2. Smallest Complete Change
- **Trigger**: Scoping a feature, creating abstractions, or reviewing a diff.
- **Rule**: Ship the smallest diff that fully satisfies the requirement. Do not add helpers, configuration flags, indirection layers, or extension points for hypothetical second use cases. Wait for real repetition before abstracting.
- **Decision test**: Could any new file, wrapper, class, or parameter be deleted right now without losing required behavior?

### 3. Subtract Before You Add
- **Trigger**: Adding behavior to an area with dead paths, redundant wrappers, or duplicated logic.
- **Rule**: Remove obsolete code and simplify within scope before layering new logic on top. Less code with clear ownership beats additive patches.
- **Decision test**: Did you check whether deleting or collapsing existing complexity removes part of the new work?

## Architecture & Boundaries

### 4. Design From the Caller Inward
- **Trigger**: Designing a feature, API endpoint, UI component contract, or module interface.
- **Rule**: Start from how the user, UI, API consumer, or calling code uses the feature. Let internal types, data structures, and module boundaries fall out of that contract rather than leaking database or implementation details outward.
- **Decision test**: Does the caller have to know internal storage shapes or lifecycle quirks to use this cleanly?

### 5. Single State Ownership & Domain Modeling
- **Trigger**: Adding state, flags, status fields, or branching logic across files.
- **Rule**: Every piece of state has one authoritative owner. Encode domain rules in explicit structures (discriminated unions, state machines, typed models, schema constraints) instead of scattered booleans and ad-hoc conditionals. Make invalid states unrepresentable.
- **Decision test**: Can two representations drift out of sync, or can an illegal state be created without failing a type or schema check?

### 6. Boundary Discipline
- **Trigger**: Handling user input, HTTP requests/responses, webhooks, env vars, files, or external APIs.
- **Rule**: Parse, validate, and normalize untrusted data once at system boundaries into strict internal types. Keep core domain logic pure and free of defensive re-validation or framework coupling.
- **Decision test**: Are external inputs validated at the edge, with internal functions trusting typed inputs?

## Verification & Rigor

### 7. Prove Real Behavior
- **Trigger**: Claiming a feature, fix, migration, or refactor is complete.
- **Rule**: Compiling, passing typechecks, or passing heavily mocked unit tests is not proof. Exercise the real artifact across every touched surface (rendered UI flow, live API call, persisted DB read-back, CLI invocation). Record every check as `Proven`, `Failed`, or `Unverified`.
- **Decision test**: Did you observe the actual user-facing or system behavior end to end, not a proxy?

### 8. Test Behavior, Not Implementation
- **Trigger**: Planning, writing, modifying, or reviewing automated tests.
- **Rule**: Drive non-visual logic with vertical test-first cycles (Red -> Green -> Refactor) and assert observable outcomes (UI state, HTTP status/body, persisted records, public return values, error contracts) rather than internal call counts, private helpers, or mocked internals.
- **Decision test**: Did the test fail for the right behavioral reason before implementation, and would a clean internal refactor keep it green while a user-visible regression breaks it?

### 9. Fix Root Causes and Respect Friction (Friction Rule)
- **Trigger**: Debugging a failure, or noticing implementation or tests fighting the design.
- **Rule**: Trace failures to where the invariant first broke rather than slapping a guard onto a symptom. During implementation or testing, if fitting code into the design forces repeated workarounds — type casts, unexpected optional fields, awkward adapters, leaking abstractions, excessive mocking, or peeking into private state — treat that friction as evidence the design shape is wrong. **Stop** and revise the design instead of hacking through it.
- **Decision test**: Are you fixing the underlying invariant/shape, or patching around a mismatch?

## Execution & Delivery Hygiene

### 10. Sequence Into Verifiable Units
- **Trigger**: Planning implementation steps, migrations, or git commits.
- **Rule**: Break work into small, ordered vertical units where each unit compiles, passes checks, and leaves the repository coherent. Avoid monolithic diffs that cannot be reviewed or bisected.
- **Decision test**: Can each unit and commit be understood, verified, and reverted independently?

### 11. Guard the Context Window
- **Trigger**: Reading large subsystems, inspecting big logs, or running broad reviews.
- **Rule**: Keep the primary working thread focused on architecture, contracts, and decisions. Delegate bulk codebase exploration and independent adversarial review to subagents when available, returning concise cited summaries instead of raw file dumps.
- **Decision test**: Is the main thread carrying only the facts needed to make the next decision?

### 12. Candor Over Sycophancy
- **Trigger**: Evaluating a proposed requirement, design tradeoff, or verification result.
- **Rule**: Push back directly when an approach has flaws, hidden blast radius, or needless complexity. Distinguish verified facts from inferences and guesses. Never claim a check passed without running it, and never silently skip a planned step.
- **Decision test**: Did you report real tradeoffs, gaps, and unverified areas honestly?

### 13. Minimal Diff, Clear Code
- **Trigger**: Writing new code, simplifying a diff, or deciding whether to add or remove a comment.
- **Rule**: When diff size and readability trade off, follow this exact order: (1) **smaller diff first** — never reshape or rename untouched pre-existing code just for aesthetics; (2) **clearer code when it does not grow the diff** — on changed hunks and newly added symbols, prefer flat control flow, clear names, and minimal scope over comments; (3) **short comment as fallback** — strip comments that narrate obvious mechanics, and add a brief explanatory comment only for non-obvious invariants or when keeping the diff small leaves behavior unclear.
- **Decision test**: Did you keep the diff minimal, clarify code where free, and reserve comments strictly for non-obvious gaps or invariants?

### 14. Plain, Concrete Prose
- **Trigger**: Writing or editing user-facing copy (toasts, notifications, error messages, empty states, form hints, UI descriptions, CLI output), logs, docs, commit messages, or PR descriptions.
- **Rule**: State what happened and what to do next in plain, active-voice wording rather than bare placeholders (*"An unexpected error occurred"*, *"Something went wrong"*). For genuinely unexpected internal/server failures where specifics would leak secrets, auth details, or stack traces, use a generic end-user message paired with a concrete next step (e.g., retry or a request/correlation ID) and log details server-side. Cut AI-writing tells — puffery (*leverage*, *utilize*, *robust*, *seamlessly*, *effortlessly*), *"not just X, but Y"* framing, filler conclusions, and decorative emojis (unless the app's existing UI uses them). Match the codebase's established tone and terminology, but new copy follows #14 even if older copy is vague; never rewrite untouched existing copy for style.
- **Decision test**: Does each new message give a concrete cause or next step in plain words without AI filler or leaked internals, while leaving untouched copy alone?
