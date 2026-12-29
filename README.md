# sam-skills

Personal agentic skills and engineering workflows built as a native
**Antigravity plugin** using portable, harness-agnostic `SKILL.md` files.

Inspired by disciplined engineering skill frameworks like `pstack`, adapted for
a **checkpoint-driven, test-driven workflow** across general software and
full-stack web applications: less code, sharper upfront design, proven real
behavior, and clean, reviewable commits.

## Feature Development Workflow

The `feature-dev` skill drives non-trivial features through a lightweight
**Pre-Flight** check followed by **four explicit phases** with human
checkpoints and structured revision loops:

```text
Request -> Pre-Flight (frame goal, check dirty git state, init checklist)
  │
  ▼
Phase 1: Understand (fd-investigate) ── read-only trace, test setup, blast radius
  │
  ├─▶ [Smart Checkpoint 1: pause if open questions or risky blast radius;
  │                        otherwise fold brief into Checkpoint 2]
  ▼
Phase 2: Design (fd-design)          ── caller-first contract, 2 options, TDD & verify plans
  │
  ├─▶ [Checkpoint 2: approve design, test plan & change scope]
  ▼
Phase 3: Implement (TDD), Simplify, Verify & Review
  ├── 3a. Implement (fd-tdd)         ── Before baseline (if UI) + Red->Green->Refactor + WIP commits
  │       └─ open ready-for-review PR ── 3b–3d comment on it; implementor fixes, pushes & replies
  ├── 3b. Simplify (fd-simplify)     ── fresh subagent: comment-only suggestions (minimal diff, hygiene)
  ├── 3c. Verify (fd-verify)         ── fresh verifier subagent: live UI/API/DB/CLI + ledger comment
  └── 3d. Self-Review (fd-review)    ── separate fresh subagent: inline findings + resolves threads
  │       ▲                           └─ Friction Rule / design flaw ─▶ [Checkpoint 2b delta]
  │       └───────────────────────────── CP3 changes requested ─────────┘
  │
  ├─▶ [Checkpoint 3: review the PR, TDD summary, verification ledger + visuals & review]
  ▼
Phase 4: Ship (fd-ship)              ── read-only hygiene gate, final PR description, squash-merge advice
```

Every `fd-*` stage skill also works **standalone** when explicitly requested.
Stage skills carry the `fd-` prefix and narrowed trigger descriptions so they
do not collide with built-in commands (such as `/review`) or accidentally
bypass `feature-dev` gates on broad "implement feature X" prompts.

## Skills Included

| Skill | Role | Purpose |
| :---- | :--- | :------ |
| [`feature-dev`](./skills/feature-dev/SKILL.md) | Orchestrator | End-to-end 4-phase checkpoint-driven TDD workflow, [checkpoint gates](./skills/feature-dev/references/checkpoints.md), and [backtrack transitions](./skills/feature-dev/references/transitions.md), and the [PR review loop](./skills/feature-dev/references/pr-review-loop.md) (PR opened after 3a, signed agent comments, implementor replies). |
| [`engineering-principles`](./skills/engineering-principles/SKILL.md) | Principles | Single authoritative home for 14 actionable principles (including Friction Rule, Minimal Diff/Clear Code, and Plain, Concrete Prose). |
| [`fd-investigate`](./skills/fd-investigate/SKILL.md) | Phase 1 | Strictly read-only codebase trace, conventions/test-setup lookup, and blast-radius mapping. |
| [`fd-design`](./skills/fd-design/SKILL.md) | Phase 2 | Caller-first architecture, 2-option tradeoff comparison (with optional independent alternative subagent for high-stakes designs), edge cases, upfront TDD test plan, and verification plan. |
| [`fd-tdd`](./skills/fd-tdd/SKILL.md) | Phase 3a | Vertical Red -> Green -> Refactor implementation with green WIP commits per unit and `Live-Verified` carve-outs for pure visual/CSS work. |
| [`fd-simplify`](./skills/fd-simplify/SKILL.md) | Phase 3b | Fresh-subagent, comment-only suggestions for behavior-preserving simplification, readability, deslop, and hygiene cleanup scoped to changed hunks and newly added symbols (the implementor applies them). |
| [`fd-verify`](./skills/fd-verify/SKILL.md) | Phase 3c | Fresh source-read-only verifier subagent proving real behavior across touched surfaces, with a [full-stack verification checklist](./skills/fd-verify/references/fullstack-verification.md) and [visual proof guide](./skills/fd-verify/references/visual-proof.md) (screenshots/video + before/after). |
| [`fd-review`](./skills/fd-review/SKILL.md) | Phase 3d | Skeptical adversarial self-review (separate fresh subagent), scoped re-review on fixes, and `Must Fix` / `Worth Considering` / `Dismissed` triage. |
| [`fd-ship`](./skills/fd-ship/SKILL.md) | Phase 4 | Read-only hygiene gate (no source edits post-approval), final PR description with verified visual proof, squash-merge advice for pushed WIP history (or local commit consolidation when nothing was pushed). |

## 3D Modeling & Interactive Scene Workflow

The `3d-workflow` skill orchestrates **cloud-first, local-compatible** Blender
3D asset creation and interactive scene integration for web (Three.js / React
Three Fiber / Babylon / `<model-viewer>`) and native apps (Unity / Unreal /
Godot / Apple RealityKit):

```text
Request -> Pre-Flight (detect cloud/local Blender, target runtime, git state)
  │
  ▼
Phase 1: Concept & Contract (3d-concept)       ── 2–3 visual directions -> refine until approved
  ├─▶ [Checkpoint 1: Approve visual concept & Asset Contract (scale, nodes, budgets)]
  ▼
Phase 2: 30% Blockout (3d-blender + 3d-verify) ── headless bpy silhouette + clay multi-view renders
  ├─▶ [Smart Checkpoint 2: pause on complex hero assets or concept silhouette drift]
  ▼
Phase 3: 60% Asset Detail (3d-blender)         ── efficient geometry, UVs, glTF-safe PBR, animations
  ▼
Phase 4: 90% Export & Integrate (3d-web-integrate) ── baseline .glb -> loader-safe opt -> Web/Native
  │                                                   └─ optional PR open (repo-backed projects)
  ▼
Phase 5: Verify & Review (separate fresh subagents; signed PR comments when PR is open)
  ├── 5a. Verify (3d-verify)  ── blender_audit.py, glb_audit.py, multi-view renders, live browser QA
  └── 5b. Review (3d-review)  ── Concept vs. Final fidelity + geometry/rendering efficiency audit
  ├─▶ [Checkpoint 3: Approve concept vs. final proof, 3D ledger & review report]
  ▼
Phase 6: Ship / Handoff (fd-ship in code repos, or verified asset handoff)
```

| Skill | Role | Purpose |
| :---- | :--- | :------ |
| [`3d-workflow`](./skills/3d-workflow/SKILL.md) | Orchestrator | End-to-end 6-phase checkpoint-driven 3D workflow, [checkpoint gates](./skills/3d-workflow/references/checkpoints.md), [optional PR review loop](./skills/3d-workflow/references/pr-review-loop.md), and [backtrack transitions](./skills/3d-workflow/references/transitions.md). |
| [`3d-concept`](./skills/3d-concept/SKILL.md) | Phase 1 | Iterative 2D concept design loop (zero geometry edits) and locked Asset Contract (dimensions, pivots, interactive nodes/clips, budgets). |
| [`3d-blender`](./skills/3d-blender/SKILL.md) | Phases 2–3 | Headless-first reproducible `bpy` + Cycles CPU authoring, efficient geometry rules, glTF-safe PBR materials, and [Blender-to-glTF gotchas](./skills/3d-blender/references/blender-gltf-gotchas.md). |
| [`3d-web-integrate`](./skills/3d-web-integrate/SKILL.md) | Phase 4 | Conservative `.glb` export, loader-matched `gltf-transform` optimization, efficient Three.js/R3F/WebGL integration, and [native target conventions](./skills/3d-web-integrate/references/native-targets.md). |
| [`3d-verify`](./skills/3d-verify/SKILL.md) | Phase 5a | Fresh verifier subagent running bundled `blender_audit.py`, `blender_render_views.py`, and pure-Python `glb_audit.py` plus live browser QA. |
| [`3d-review`](./skills/3d-review/SKILL.md) | Phase 5b | Separate fresh read-only reviewer comparing final renders against approved concepts and auditing geometry/rendering efficiency and integration code. |

## Repository Layout

```text
sam-skills/
├── .github/
│   └── workflows/
│       └── validate.yml            # CI check running validate_skills.py + unittest
├── plugin.json                     # Native Antigravity plugin manifest
├── README.md
├── scripts/
│   └── validate_skills.py          # Manifest, link, cross-ref & script syntax validator
├── tests/
│   ├── test_glb_audit.py           # Binary GLB fixture tests for glb_audit.py
│   └── test_blender_scripts.py     # Gate & camera framing tests for Blender scripts
└── skills/
    ├── engineering-principles/
    │   └── SKILL.md
    ├── feature-dev/
    │   ├── SKILL.md
    │   └── references/
    │       ├── checkpoints.md
    │       ├── pr-review-loop.md
    │       └── transitions.md
    ├── fd-investigate/SKILL.md
    ├── fd-design/SKILL.md
    ├── fd-tdd/SKILL.md
    ├── fd-simplify/SKILL.md
    ├── fd-verify/
    │   ├── SKILL.md
    │   └── references/
    │       ├── fullstack-verification.md
    │       └── visual-proof.md
    ├── fd-review/SKILL.md
    ├── fd-ship/SKILL.md
    ├── 3d-workflow/
    │   ├── SKILL.md
    │   └── references/
    │       ├── checkpoints.md
    │       ├── pr-review-loop.md
    │       └── transitions.md
    ├── 3d-concept/SKILL.md
    ├── 3d-blender/
    │   ├── SKILL.md
    │   └── references/
    │       └── blender-gltf-gotchas.md
    ├── 3d-web-integrate/
    │   ├── SKILL.md
    │   └── references/
    │       └── native-targets.md
    ├── 3d-verify/
    │   ├── SKILL.md
    │   └── scripts/
    │       ├── blender_audit.py
    │       ├── blender_render_views.py
    │       └── glb_audit.py
    └── 3d-review/SKILL.md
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

**End-to-end 3D asset & interactive web scene:**
> Use `3d-workflow` to design and build an interactive minimalist ceramic
> speaker in Blender with a clickable volume dial and integrate it into our
> React Three Fiber product page.

**Audit an exported GLB or review against concepts standalone:**
> Use `3d-verify` to audit `public/models/speaker.glb` against a 40k triangle,
> 12 draw-call, and 32 MB GPU VRAM budget.

> Use `3d-review` to compare these final Three.js screenshots against our
> approved concept art and check for geometry or rendering inefficiencies.

**Single software stage standalone:**
> Use `fd-investigate` to trace how session refresh and token revocation
> currently work. Do not edit any files.

> Use `fd-review` on my current branch against `main` and focus on auth blast
> radius and unnecessary abstractions.

> Use `fd-tdd` to reproduce and fix the duplicate webhook email bug with a
> failing test first.

> Use `fd-simplify` on my current branch against `main` to keep the diff
> minimal and improve readability without changing behavior.

**Steer with a principle directly:**
> Apply **Subtract Before You Add** and **Boundary Discipline** to this handler
> refactor.

**Override checkpoints when you want fewer stops:**
> Use `feature-dev` to add dark-mode persistence. Skip Checkpoint 1 and
> Checkpoint 3 — pause only at Checkpoint 2 for my design approval, and open
> the PR as a draft.

## Extending & Validating

Run the validator and bundled script tests after adding or editing any skill
(also enforced in CI):

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

When adding future workflow skills (such as `bug-fix`, `refactor`, or
project-specific verification generators):
1. Create `skills/<kebab-case-name>/SKILL.md` with clear `name` and
   `description` frontmatter stating *what* it does and *when* to activate it.
2. Keep each rule and output template in **one** authoritative skill or
   reference file so copies never drift.
3. Keep `SKILL.md` concise (~150 lines or fewer); offload long checklists and
   templates into `references/` and deterministic helpers into `scripts/` inside
   that skill's own directory so each skill stays portable.
4. Reuse `engineering-principles` rather than duplicating principles across
   skills.
5. Run `python3 scripts/validate_skills.py` and `python3 -m unittest discover -s tests -v`
   to verify manifests, frontmatter, relative links, cross-skill references, and
   bundled helper scripts.
