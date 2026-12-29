# 3D Workflow Transitions & Loops

3D asset creation and real-time integration often loop between geometry,
materials, export, and app rendering. Follow these backtrack paths whenever a
gate, verifier, reviewer, or user sends work backward. When the optional PR
Review Loop is active and the PR is open, push every fix without force-pushing
and answer it on its PR thread per [pr-review-loop.md](./pr-review-loop.md).

## 1. Concept or Budget Conflict Mid-Build
**Trigger**: The Friction Rule (**engineering-principles** skill #9) fires in
Phase 2–4, or **3d-verify** / **3d-review** produces evidence that the approved
concept or Asset Contract budgets cannot be met cleanly without unacceptable
visual loss or runtime bloat.
- Stop modeling or patching immediately.
- Present **Checkpoint 2b (Concept / Asset Contract Revision)** per
  [checkpoints.md](./checkpoints.md).
- Wait for user approval before resuming (re-run **3d-concept** only if the
  visual direction itself changes).

## 2. Verification Failure Loop (30%, 60%, or 90% Gate)
**Trigger**: **3d-verify** reports one or more `Failed` checks (broken bounds,
unapplied scale, non-manifold geometry, empty/corrupt GLB, over-budget triangles
or VRAM, WebGL console errors, decoder 404, broken interaction). Environment or
missing-SDK blockers are strictly `Unverified`, not `Failed`, and never enter
this loop.
- Route the fix to the owning stage:
  - Geometry, pivot, UV, material, or animation defect -> **3d-blender** (update
    the reproducible `bpy` script, re-save `.blend`) -> re-export via
    **3d-web-integrate**.
  - Compression, loader, lighting/tone-mapping, interaction, or disposal defect
    -> **3d-web-integrate**.
- When a PR is open, commit (`wip: <fix>`), push without force, and reply to
  the **3d-verify** ledger comment with the fix commit SHA.
- Resume the **3d-verify** subagent (or dispatch a fresh one if resuming is
  unsupported) in **scoped re-verification mode** — re-running every failed
  audit check, affected renders, and affected live browser checks (posting an
  updated ledger comment when a PR is open).
- **Loop cap**: After **two** total scoped re-verification rounds still leave
  any check `Failed` or `Failed (Flaky)`, **stop and escalate to the user** with
  measured JSON output and renders from both rounds.

## 3. Review Fix Loop (`3d-review` Reports `Must Fix`)
**Trigger**: **3d-review** flags `Must Fix` findings (major concept fidelity
mismatch, over-budget geometry/draw-call/VRAM inefficiency, `DoubleSide` hiding
inverted normals, black PBR lighting in WebGL, broken interaction, or GPU
disposal leak).
- Fix each root cause in the owning stage (**3d-blender** and/or
  **3d-web-integrate**). When a PR is open, push without force and reply on
  every thread with the fix commit SHA; answer `Worth Considering` threads too
  (apply or explain why not).
- Re-run **3d-verify** in scoped re-verification mode (including re-capturing
  affected Blender renders and live app screenshots so proof matches the final
  artifact).
- Run a **scoped `3d-review`** (on a separate fresh read-only subagent) checking
  the fix diff, builder replies, updated audit JSON, and refreshed renders
  against the approved concept. When a PR is open, **3d-review** resolves
  threads whose fix or rationale holds up and replies on any that do not before
  Checkpoint 3.

## 4. User Requests Changes at Checkpoint 3
Feedback may arrive in chat or as PR comments; reply on the PR when one is
open. Route strictly by feedback type:
- **Design direction, major silhouette, or budget change**: **Checkpoint 1**
  (`3d-concept`) or **Checkpoint 2b** -> rebuild affected phases.
- **Geometry, UV, material, or animation tweak**: **3d-blender** -> re-export in
  **3d-web-integrate** -> scoped **3d-verify** -> scoped **3d-review** ->
  Checkpoint 3.
- **Web/native lighting, camera, interaction, or optimization tweak**:
  **3d-web-integrate** -> scoped **3d-verify** -> scoped **3d-review** ->
  Checkpoint 3.
- **Additional camera angle or verification evidence only**: **3d-verify** ->
  Checkpoint 3.

## 5. Read-Only Hygiene Gate Fails in `fd-ship`
**Trigger**: **fd-ship** Step 1 detects debug logs, commented-out code, stray
render/concept scratch files, accidental out-of-scope edits, or comment
violations in the scoped diff.
- Do **not** edit code inside **fd-ship**, rewrite pushed history, or finalize
  the PR.
- Stop shipping, clean up the leftovers in the owning stage, push if a PR is
  open, run scoped **3d-verify** -> scoped **3d-review** -> Checkpoint 3, then
  re-run **fd-ship** once approved.
