# sam-skills

Personal agentic skills and engineering workflows built as a native
**Antigravity plugin** using portable, harness-agnostic `SKILL.md` files.

Inspired by disciplined engineering skill frameworks like `pstack`, adapted for
a **checkpoint-driven workflow** across general software and full-stack web
applications: less code, sharper upfront design, proven real behavior, and
clean, reviewable commits.

## Feature Development Workflow

The core `feature-dev` skill drives non-trivial features through four explicit
phases with hard human approval gates between every phase:

```text
Request
  │
  ▼
Phase 1: Understand (investigate)   ── read-only trace, conventions, blast radius
  │
  ├─▶ [Checkpoint 1: Confirm mental model & open questions]
  ▼
Phase 2: Design (design)            ── caller-first contract, 2 options, TDD test plan & verify plan
  │
  ├─▶ [Checkpoint 2: Approve design, test plan & change scope]
  ▼
Phase 3: Implement (TDD), Verify & Review
  ├── 3a. Implement (tdd)           ── vertical Red -> Green -> Refactor units + Friction Rule
  ├── 3b. Verify (verify)           ── real UI / API / DB / CLI proof
  └── 3c. Self-Review (review)      ── skeptical 5-lens audit + visible triage
  │
  ├─▶ [Checkpoint 3: Approve diff, TDD summary, verification ledger & review findings]
  ▼
Phase 4: Ship (ship)                ── hygiene sweep, atomic commits, PR with proof
```

Every phase skill also works **standalone** when you only want one piece of the
loop.

## Skills Included

| Skill | Role | Purpose |
| :---- | :--- | :------ |
| [`feature-dev`](./skills/feature-dev/SKILL.md) | Orchestrator | End-to-end 4-phase checkpoint-driven feature development workflow and [checkpoint templates](./skills/feature-dev/references/checkpoints.md). |
| [`engineering-principles`](./skills/engineering-principles/SKILL.md) | Principles | 12 actionable principles covering scope, architecture, verification, and delivery hygiene. |
| [`investigate`](./skills/investigate/SKILL.md) | Phase 1 | Strictly read-only codebase trace, conventions lookup, and blast-radius mapping. |
| [`design`](./skills/design/SKILL.md) | Phase 2 | Caller-first architecture, 2-option tradeoff comparison, edge cases, upfront TDD test plan, and verification plan. |
| [`tdd`](./skills/tdd/SKILL.md) | Phase 3a | Vertical Red -> Green -> Refactor implementation with test-layer guidance and `Live-Verified` carve-outs for pure visual/CSS work. |
| [`verify`](./skills/verify/SKILL.md) | Phase 3b | Real behavioral proof across touched surfaces, plus a [full-stack verification checklist](./skills/verify/references/fullstack-verification.md) (UI, API, DB, auth, jobs). |
| [`review`](./skills/review/SKILL.md) | Phase 3c | Skeptical adversarial self-review (prefers fresh subagent context) with `Must Fix` / `Worth Considering` / `Dismissed` triage. |
| [`ship`](./skills/ship/SKILL.md) | Phase 4 | Comment/diff hygiene sweep, atomic ordered commits, and evidence-backed PR handoff. |

## Repository Layout

```text
sam-skills/
├── plugin.json                     # Native Antigravity plugin manifest
├── README.md
├── scripts/
│   └── validate_skills.py          # Zero-dependency structural validator
└── skills/
    ├── feature-dev/
    │   ├── SKILL.md
    │   └── references/
    │       └── checkpoints.md
    ├── engineering-principles/
    │   └── SKILL.md
    ├── investigate/
    │   └── SKILL.md
    ├── design/
    │   └── SKILL.md
    ├── tdd/
    │   └── SKILL.md
    ├── verify/
    │   ├── SKILL.md
    │   └── references/
    │       └── fullstack-verification.md
    ├── review/
    │   └── SKILL.md
    └── ship/
        └── SKILL.md
```

## Installation

### Option 1: Antigravity (Native Plugin — Recommended)

Clone or symlink this repository into Antigravity's global plugins directory so
all skills load automatically across workspaces:

```bash
git clone https://github.com/SamKoCPSC/sam-skills.git ~/.gemini/config/plugins/sam-skills
```

Or register the parent directory containing `sam-skills` in a project or global
`plugins.json` (`~/.gemini/config/plugins.json` or `<repo>/.agents/plugins.json`),
since `entries` scan one level deep for plugin directories:

```json
{
  "entries": [
    {
      "path": "~/path/to/parent-dir",
      "include_only": ["sam-skills"]
    }
  ]
}
```

To load only specific skills via `skills.json` (`~/.gemini/config/skills.json`
or `<repo>/.agents/skills.json`):

```json
{
  "entries": [
    { "path": "~/path/to/sam-skills/skills" }
  ]
}
```

### Option 2: Other `SKILL.md`-Compatible Agents (Claude Code, Cursor, Codex)

Every skill under `skills/` follows the standard `SKILL.md` directory convention
and keeps its references self-contained. Symlink or copy `skills/*` into your
agent's skills directory (for example `~/.claude/skills/`, `.claude/skills/`,
`.cursor/skills/`, or `.agents/skills/`):

```bash
for skill in /path/to/sam-skills/skills/*; do
  ln -s "$skill" ~/.agents/skills/"$(basename "$skill")"
done
```

## Usage Examples

**Full checkpoint-driven feature:**
> Use `feature-dev` to add CSV export for filtered invoices. Keep existing PDF
> export unchanged.

**Single stage standalone:**
> Use `investigate` to trace how session refresh and token revocation currently
> work. Do not edit any files.

> Use `review` on my current branch against `main` and focus on auth blast
> radius and unnecessary abstractions.

**Steer with a principle directly:**
> Apply **Subtract Before You Add** and **Boundary Discipline** to this handler
> refactor.

**Override checkpoints when you want a continuous run:**
> Use `feature-dev` to add dark-mode persistence. Pause at Checkpoint 2 for my
> design sign-off, then implement, verify, and review before pausing again.

## Extending & Validating

Run the validator after adding or editing any skill:

```bash
python3 scripts/validate_skills.py
```

When adding future workflow skills (such as `bug-fix`, `refactor`, or
project-specific verification generators):
1. Create `skills/<kebab-case-name>/SKILL.md` with clear `name` and
   `description` frontmatter stating *what* it does and *when* to activate it.
2. Keep `SKILL.md` concise (~150 lines or fewer); offload long checklists and
   templates into `references/` inside that skill's own directory so each skill
   stays portable.
3. Reuse `engineering-principles` rather than duplicating principles across
   skills.
4. Run `python3 scripts/validate_skills.py` to check manifests, frontmatter, and
   relative links.
