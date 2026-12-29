---
name: 3d-verify
description: >-
  Prove that 3D Blender assets, exported GLB files, and interactive web or
  native scenes pass deterministic 30/60/90 geometry, efficiency, and live
  runtime checks while capturing multi-view and browser visual proof on a fresh
  verifier subagent. Use when invoked by 3d-workflow or when explicitly asked
  to audit or verify a .blend, .glb, or 3D web scene (do not trigger on general
  "build a 3D scene" requests — route those to 3d-workflow).
---

# 3D Verification (`3d-verify`)

Independently prove 3D assets and interactive scenes work on real files and
live runtimes before claiming completion (see **engineering-principles** skill
#7). Neither a Blender `FINISHED` return nor a nice screenshot proves scale,
topology, UVs, VRAM, draw calls, or export integrity.

## Fresh Verifier Subagent Execution (Required When Supported)

- **Delegate Phase 5a verification to a fresh verifier subagent** with command
  and browser execution access, kept **strictly report-only on repository and
  asset files** (never editing `.blend`, `bpy`, `.glb`, or app source files).
- **Reuse on scoped re-verification**: Resume the same verifier subagent after
  fixes (or spawn a fresh one if resuming is unsupported) to re-run failed
  audits, affected renders, and affected live browser checks.
- **Keep it separate from `3d-review`**: The verifier proves objective checks
  and captures renders; a separate fresh **3d-review** subagent performs
  adversarial concept-vs-result and efficiency critique.
- **Give the verifier subagent only**:
  1. The locked Asset Contract (dimensions, pivot, required nodes/clips,
     triangle/draw-call/VRAM/GLB budgets, allowed extensions),
  2. Paths to the `.blend`, exported `.glb` (or `.usdz`/`.fbx`), and app dev
     server / URL,
  3. Any pre-edit "Before" screenshot paths and capture context (when updating
     an existing scene), plus any Pre-Flight off-limits git paths,
  4. The PR number (if open) and its signature (`— 3d-verify (agent)`).
  Never pass builder rationalizations or claims that checks already passed.
- **Post the ledger on the PR when one is open**: Post the signed 3D
  Verification Ledger as a top-level PR comment (a new comment per
  re-verification round) per the **3d-workflow** skill's PR review loop
  reference. Reference visual proof by label or hosted URLs only (never broken
  local paths) and return local capture paths to the caller for chat.

## Bundled Deterministic Scripts

All three scripts live under this skill's `scripts/` directory and require only
Python's standard library (plus Blender's `bpy`/`bmesh` when invoked inside
headless Blender):

1. **Blender 30 / 60 / 90 Gate Audit** — [scripts/blender_audit.py](./scripts/blender_audit.py):
   ```bash
   blender --background --factory-startup <asset.blend> --python-exit-code 1 \
     --python <skill-dir>/scripts/blender_audit.py -- \
     --gate <30|60|90> [--expected-size W,D,H --size-tolerance 0.05] \
     [--max-triangles N] [--max-vram-mb N] [--max-texture-dim N] \
     [--require-object Name ...] [--require-animation Clip ...] \
     [--output /tmp/3d-verify/blender_audit.json]
   ```
   Checks object existence, meter bounds, applied scale, non-manifold edges,
   loose/interior/degenerate faces, N-gons, missing UVs, per-object triangle
   hogs, high Subsurf (`>= 3`), unjoined same-material draw-call clusters,
   double-sided closed meshes, missing textures, unbaked Cycles procedural
   nodes, and required animation clips.

2. **Multi-View Headless Cycles CPU Renders** — [scripts/blender_render_views.py](./scripts/blender_render_views.py):
   ```bash
   blender --background --factory-startup <asset.blend> --python-exit-code 1 \
     --python <skill-dir>/scripts/blender_render_views.py -- \
     --output-dir <artifact-or-tmp-dir> \
     [--views front,right,back,top,hero] [--clay] [--samples 24] [--res 768]
   ```
   Auto-frames target geometry bounds and renders multi-angle PNGs outside git.

3. **Pure-Python Exported GLB Audit** — [scripts/glb_audit.py](./scripts/glb_audit.py):
   ```bash
   python3 <skill-dir>/scripts/glb_audit.py <model.glb> \
     [--max-triangles N] [--max-draw-calls N] [--max-mb N] \
     [--max-vram-mb N] [--max-texture-dim N] \
     [--require-node Name ...] [--require-animation Clip ...] \
     [--no-extensions | --allow-extension KHR_draco_mesh_compression ...] \
     [--output /tmp/3d-verify/glb_audit.json]
   ```
   Reads the actual exported `.glb` binary directly (no Blender or Node needed)
   to verify non-zero rendered scene meshes, draw calls, instancing, per-mesh
   triangle hogs, required nodes/animations, embedded PNG/JPEG/WebP/KTX2
   dimensions (including `data:` URIs), estimated GPU VRAM, `BLEND`/`doubleSided`
   flags, and required extensions (plus optional `gltf_validator` if installed).
   *(Both Blender scripts exclude `COL_Reference` and `COL_Collision` by
   default, plus `COL_Blockout` on non-blockout passes.)*

## Verification Procedure

### 1. Run Deterministic File & Geometry Gates
- **30% Blockout**: Run `blender_audit.py --gate 30` and
  `blender_render_views.py --clay --views front,right,back,top,hero`.
- **60% Detail**: Run `blender_audit.py --gate 60` and inspect per-object
  triangle hogs, N-gons, UVs, and unjoined draw-call warnings.
- **90% Final Export**: Run `blender_audit.py --gate 90`, `glb_audit.py` on the
  final exported `.glb` (or re-import `.fbx`/`.usdz` into headless Blender for
  native targets), and `blender_render_views.py` on final materials.

### 2. Verify Live Web / App Behavior (When Applicable)
For interactive web scenes (Three.js / R3F / Babylon / `<model-viewer>`):
- Start the app locally (or open the running URL via the browser subagent),
  verify the model loads with **0 console errors, 0 WebGL errors, and 0
  decoder/WASM/texture 404s**.
- Exercise every interactive control from the Asset Contract (orbit/zoom,
  click/hover targets, animation clip playback, material/state switches, and
  resize across desktop + narrow/mobile viewports).
- Check runtime draw calls, geometries, and textures (e.g., `renderer.info` or
  dev diagnostics) across mount/unmount or state swaps to catch leaks.
- Capture labeled screenshots (and short recording/sequence for animations) in
  the artifact directory or `/tmp` — **never inside git**.
- Tear down dev servers and browser sessions before returning, and verify
  `git status --porcelain` is unchanged.

### 3. Label Results Strictly
Mark every check `Proven`, `Failed`, `Failed (Flaky)` (re-run once on failure),
or `Unverified (<exact blocker>)` — missing Blender, browser, or native SDKs
are strictly `Unverified`, never `Failed`.

## Output Format (3D Verification Ledger)

```markdown
## 3D Verification Ledger

**Mode**: <30% blockout | 60% detail | 90% full verification | scoped re-verification>

| Check | Surface | Command / Method | Status | Measured Evidence |
| :---- | :------ | :--------------- | :----- | :---------------- |
| Blender Gate 90 | `.blend` | `blender_audit.py --gate 90` | Proven | 0 errors; 24,180 tris; 0 non-manifold; scale (1,1,1) |
| GLB Read-Back | `.glb` | `glb_audit.py model.glb ...` | Proven | 2.1 MB; 6 draw calls; 18.4 MB VRAM; all contract nodes present |
| Web Scene Live QA | Browser | Orbit, click `Lid_Pivot`, play `OpenLid` | Proven | 0 console/WebGL/404 errors; 6 draw calls; clean unmount |
| RealityKit USDZ | iOS Native | Xcode / Simulator check | Unverified | macOS/Xcode unavailable in Linux cloud VM |

**Visual Proof** (all paths outside git):
- Multi-view Blender renders: `<paths + labels>`
- Live web/app captures: `<paths + labels (including desktop/mobile or before/after)>`
**Audit Warnings / Efficiency Flags**: <top poly hogs, `BLEND`/`doubleSided` materials, unjoined meshes, or "None">
**Git Status Check**: `Unchanged` (or `<unexpected diff paths>`)
Cleanup: <servers/browsers stopped before returning, or "None started">.
```
