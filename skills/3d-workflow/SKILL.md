---
name: 3d-workflow
description: >-
  Orchestrate end-to-end Blender 3D asset creation and interactive web or native
  scene integration with iterative concept design, 30/60/90 deterministic gates,
  multi-view verification, and independent review. Use when the user asks to
  design, model, optimize, or integrate a 3D asset or interactive 3D scene using
  Blender for web (Three.js/R3F/WebGL/WebGPU) or native apps.
---

# 3D Asset & Interactive Scene Workflow

Drive 3D asset creation and interactive scene integration through explicit
checkpoints, deterministic geometric audits, multi-view renders, and independent
concept-vs-result review. Works headless-first in Linux cloud sandboxes and
locally (with optional GPU or Blender MCP).

## Non-Negotiable Rules

1. **Track progress visibly**: Initialize a checklist covering Pre-Flight and
   all active phases/checkpoints before starting. Note any skipped phase and
   why.
2. **Concept before geometry**: Make **zero** `.blend`, `bpy`, or app code
   edits during Phase 1 (`3d-concept`). Pause at Checkpoint 1 until the user
   approves the visual direction and Asset Contract.
3. **Verification beats vision**: Neither a zero exit code nor a clean
   screenshot proves a 3D asset works (see **engineering-principles** skill #7).
   Pair deterministic geometry/GLB audits with multi-view renders and live app
   testing.
4. **Never fabricate checks or tool availability**: If Blender, `gltf-transform`,
   a browser, or a native SDK (Unity/Unreal/Xcode) is unavailable, record those
   checks as `Unverified (<exact blocker>)` rather than guessing (see
   **engineering-principles** skill #12).
5. **Respect the Friction Rule**: If Blender geometry, glTF export, or real-time
   budgets cannot satisfy the approved concept cleanly, stop and trigger
   **Checkpoint 2b** instead of shipping bloated geometry or broken shaders (see
   **engineering-principles** skill #9).

## Entry Modes

Pick the narrowest entry mode that fits the request:
- **Net-new asset or interactive scene**: Run Pre-Flight -> Phase 1
  (`3d-concept`) -> Phase 2 (`3d-blender` 30%) -> Phase 3 (`3d-blender` 60%) ->
  Phase 4 (`3d-web-integrate` 90%) -> Phase 5 (`3d-verify` + `3d-review`) ->
  Phase 6 (Ship/Handoff).
- **User-supplied reference image or sketch**: Run Phase 1 (`3d-concept`) in
  reference mode — skip exploratory variations, lock the Asset Contract at
  Checkpoint 1, then run Phases 2–6.
- **Existing `.blend` or `.glb` optimization / integration**: Skip Phase 1
  (and Phases 2–3 if only integrating/optimizing an existing `.glb`), confirm
  the Asset Contract and target budgets in Pre-Flight, then jump straight to
  **3d-blender** (patch script), **3d-web-integrate**, and **3d-verify** +
  **3d-review**.

## Pre-Flight

Before Phase 1:
- Restate the goal, target runtime(s) (Web: Three.js / R3F / Babylon /
  `<model-viewer>`; Native: Unity / Unreal / Godot / Apple RealityKit), and
  non-goals in 2–4 plain sentences.
- Inspect the runtime environment without editing project files:
  - Check Blender availability (`which blender`, `blender --version`), Node/CLI
    tools (`gltf-transform`, `gltf_validator`), and whether running headless
    (Linux cloud VM) or locally (GPU / Blender MCP).
  - If inside a git repository, check `git status --porcelain`, current/base
    branch, and remote/`gh` access (note whether the optional GitHub PR Review
    Loop per [references/pr-review-loop.md](./references/pr-review-loop.md)
    will run after Phase 4, or local-only fallback if outside git, offline, or
    avoiding early binary pushes). If the tree is dirty, ask whether to stash,
    commit, or record pre-existing dirty paths as **off-limits** (matching
    **feature-dev** skill Pre-Flight). Record `<feature-start-sha>` once on the
    working branch.
- Initialize the visible phase checklist:
  1. Phase 1: Concept & Asset Contract (`3d-concept`) -> Checkpoint 1 (iterative loop)
  2. Phase 2: Blockout & Silhouette — 30% Gate (`3d-blender` + `3d-verify`) -> Smart Checkpoint 2
  3. Phase 3: Modeling, UVs, PBR & Animation — 60% Gate (`3d-blender`)
  4. Phase 4: Export, Optimization & App Integration — 90% Gate (`3d-web-integrate`) -> optional PR open
  5. Phase 5: Independent Verify (`3d-verify`) & Concept/Efficiency Review (`3d-review`) -> Checkpoint 3
  6. Phase 6: Ship / Handoff (`fd-ship` in code repos, or verified artifact handoff)

## The Six Phases

Read [references/checkpoints.md](./references/checkpoints.md) for exit gates,
Checkpoint 1 iteration loop, Smart Checkpoint 2 criteria, Checkpoint 2b delta,
and Checkpoint 3 assembly, [references/transitions.md](./references/transitions.md)
for backtrack paths, and [references/pr-review-loop.md](./references/pr-review-loop.md)
for the optional GitHub PR Review Loop.

### Phase 1: Concept Design & Asset Contract
- Follow the **3d-concept** skill (zero `.blend` or app code edits).
- **STOP at Checkpoint 1** per
  [references/checkpoints.md](./references/checkpoints.md) and iterate on
  concept visuals until the user explicitly approves the visual direction and
  Asset Contract.

### Phase 2: Blockout & Silhouette (30% Gate)
- Follow the **3d-blender** skill (30% blockout pass): real-world meter scale,
  major silhouette, named collections, explicit pivots, and interactive anchors.
- Run the **3d-verify** skill's 30% audit (`blender_audit.py --gate 30`) and
  fast clay multi-view renders (`blender_render_views.py --clay`).
- Apply **Smart Checkpoint 2** per
  [references/checkpoints.md](./references/checkpoints.md).

### Phase 3: Modeling, UVs, PBR Materials & Animation (60% Gate)
- Follow the **3d-blender** skill (60% pass): refine geometry efficiently, build
  glTF-safe PBR materials (baking procedural Cycles shaders where required),
  unwrap clean UVs, author animation clips, and clean mesh topology.
- Run `blender_audit.py --gate 60` before advancing to export.

### Phase 4: Export, Optimization & Integration (90% Gate)
- Follow the **3d-web-integrate** skill: export a conservative `.glb` baseline,
  read it back with `glb_audit.py`, apply optional `gltf-transform` compression
  only when target loaders match, and wire the asset into the web or native
  scene with sensible rendering techniques and resource disposal.
- **Optional PR open (when PR Review Loop is active)**: Run the pre-push safety
  gate, push, and open the ready-for-review PR per
  [references/pr-review-loop.md](./references/pr-review-loop.md) so Phase 5
  feedback runs as signed PR comments and threads. Otherwise keep Phase 5
  reports local in-session and open the PR in Phase 6.

### Phase 5: Independent Verify & Concept/Efficiency Review
- **5a. Verify (`3d-verify`)**: Delegate to a **fresh verifier subagent** when
  supported (source-read-only on `.blend`/scripts/app code, with command and
  browser execution) to run the 90% Blender/GLB audits, render final multi-view
  views, and execute live web/app checks (posting its signed ledger on the PR
  when open). Route failures per
  [references/transitions.md](./references/transitions.md).
- **5b. Review (`3d-review`)**: Delegate to a **separate fresh read-only
  reviewer subagent** given *only* the approved Phase 1 concept image(s), the
  Asset Contract, final Blender + live app renders, deterministic audit JSON,
  scoped code/script diffs, and PR number/signature if open — never builder
  rationalizations (posting signed inline findings when a PR is open). Route
  any `Must Fix` findings per
  [references/transitions.md](./references/transitions.md).
- **STOP at Checkpoint 3** per
  [references/checkpoints.md](./references/checkpoints.md) before shipping.

### Phase 6: Ship / Handoff
- **Inside a git software repository**: Follow the **fd-ship** skill (read-only
  hygiene gate, finalizing an already-open PR with squash-merge advice — or
  consolidating unpushed local commits and opening the PR in local-only mode —
  and visual proof handoff). On hygiene leftovers, stop and route back per
  [references/transitions.md](./references/transitions.md). Keep temp multi-view
  renders and concept scratch PNGs out of git unless explicitly requested. If
  this 3D work is part of a broader app feature with non-3D code changes, run
  **fd-review** on the non-3D feature diff alongside **3d-review**.
- **Standalone asset delivery**: Deliver the verified `.blend` + reproducible
  `bpy` script, exported `.glb` (and `.usdz`/`.fbx` if requested), final
  renders, and the Asset Contract summary.

## Mode Overrides

- Honor explicit checkpoint overrides (e.g., "skip Checkpoint 2 and pause only
  after concept approval and final review") while still running deterministic
  30/60/90 audits, **3d-verify**, and **3d-review**.
- Never overwrite an existing user `.blend` or production asset destructively
  without backing up or working on a versioned/git-tracked branch, and never
  force-push, merge, or deploy without confirmation.
