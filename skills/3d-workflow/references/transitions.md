# 3D Workflow Transitions & Loops

3D asset creation and real-time integration often loop between geometry,
materials, export, and app rendering. Follow these backtrack paths whenever a
gate, verifier, reviewer, or user sends work backward:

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
- Resume the **3d-verify** subagent (or dispatch a fresh one if resuming is
  unsupported) in **scoped re-verification mode** — re-running every failed
  audit check, affected renders, and affected live browser checks.
- **Loop cap**: After **two** total scoped re-verification rounds still leave
  any check `Failed` or `Failed (Flaky)`, **stop and escalate to the user** with
  measured JSON output and renders from both rounds.

## 3. Review Fix Loop (`3d-review` Reports `Must Fix`)
**Trigger**: **3d-review** flags `Must Fix` findings (major concept fidelity
mismatch, over-budget geometry/draw-call/VRAM inefficiency, `DoubleSide` hiding
inverted normals, black PBR lighting in WebGL, broken interaction, or GPU
disposal leak).
- Fix each root cause in the owning stage (**3d-blender** and/or
  **3d-web-integrate**).
- Re-run **3d-verify** in scoped re-verification mode (including re-capturing
  affected Blender renders and live app screenshots so proof matches the final
  artifact).
- Run a **scoped `3d-review`** (on a separate fresh read-only subagent) checking
  the fix diff, updated audit JSON, and refreshed renders against the approved
  concept before advancing to Checkpoint 3.

## 4. User Requests Changes at Checkpoint 3
Route strictly by feedback type:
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
