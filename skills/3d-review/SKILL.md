---
name: 3d-review
description: >-
  Run an independent, read-only adversarial review comparing final 3D renders
  and live app screenshots against approved Phase 1 concepts while auditing
  geometry efficiency, rendering techniques, and integration code. Use when
  invoked by 3d-workflow or when explicitly asked to review a 3D asset or scene
  against concept designs (do not trigger on general code review or "build a
  3D scene" requests — route those to fd-review or 3d-workflow).
---

# 3D Concept & Efficiency Review (`3d-review`)

Interrogate the finished 3D asset, live scene, and `bpy`/app code with fresh,
skeptical eyes. Compare the final rendered output directly against the approved
Phase 1 concept(s) and challenge wasteful geometry or rendering techniques.

## Hard Constraints

1. **Read-only audit**: Inspect concept images, renders, audit JSON, and source
   files — never silently edit `.blend`, `bpy`, `.glb`, or app code during the
   review pass.
2. **Separate fresh subagent**: Run on a fresh read-only subagent **separate
   from the builder and from `3d-verify`**. Provide *only*:
   - Approved Phase 1 concept image(s) (and turnaround if any),
   - The locked Asset Contract,
   - Final Blender multi-view renders and live web/app screenshots,
   - Deterministic `blender_audit.py` / `glb_audit.py` JSON outputs,
   - Scoped `bpy` and app integration diffs (excluding off-limits git files),
   - The PR number (if open) and its signature (`— 3d-review (agent)`).
   Never pass the builder's rationalizations or excuses.
3. **No fabricated nitpicks**: "No `Must Fix` findings" is a valid result. Do
   not invent style churn to look thorough.
4. **Post on the PR when one is open**: Post the report as one signed review
   (`event: COMMENT`, per the **3d-workflow** skill's PR review loop reference):
   put `Must Fix` and `Worth Considering` findings on `bpy` script or app diff
   lines as inline comments starting with their bold bucket, and put visual
   Concept-vs-Final, binary-asset, out-of-diff, and `Dismissed` findings in the
   review body. Without a PR, return the same report.

## Review Procedure

### 1. Frame Mode & Scope
- **Full review (default)**: Audit all four lenses below against the approved
  concept(s), Asset Contract, final renders, and scoped diffs.
- **Scoped re-review**: When auditing fixes after prior `Must Fix` findings,
  inspect the fix diff, refreshed renders, and updated audit JSON to confirm
  each root cause is resolved without regressions. On a PR, read the builder's
  reply on each of your threads: resolve it when the fix or rationale holds up,
  otherwise reply and leave it open.

### 2. Audit Four Mandatory Lenses

#### Lens 1: Concept Fidelity (Approved Concept vs. Final Result)
Compare the approved Phase 1 concept image(s) directly against **both** the
Blender multi-view renders and the live target-viewport screenshots (skip
concept comparison and note `N/A (existing asset integration)` when invoked via
Entry Mode 3 on an existing `.glb` with no Phase 1 concept):
- **Silhouette & proportions**: Verify overall outline, part ratios, and
  asymmetry across front/side/back/top/3/4 views match the concept rather than
  drifting into generic primitives.
- **Materials, palette & surface finish**: Check metallic vs. matte finish,
  roughness response, color palette, and texture legibility in the *actual*
  web/native viewport — catch Cycles-vs-WebGL divergence (e.g., black PBR
  metals from missing IBL, blown-out tone mapping, washed-out colors).
- **Framing & interactive states**: Confirm camera framing, focal readability,
  and all defining functional/interactive elements from the concept are present
  and visually clear.

#### Lens 2: Geometry & Rendering Efficiency
Use `blender_audit.py`, `glb_audit.py`, and runtime `renderer.info` numbers to
challenge *how* the asset and scene were built:
- **Geometry construction**: Challenge disproportionate poly hogs, excessive
  segment counts on small details, Subsurf level `>= 3` on flat hard-surface
  parts, hidden interior faces, or modeled micro-detail that belongs in normal
  or roughness maps.
- **Draw calls & instancing**: Challenge unjoined static meshes sharing a
  material and uninstanced repeated parts (`Shift+D` instead of linked mesh
  data / `InstancedMesh`).
- **Textures & GPU VRAM**: Challenge oversized textures on small props, wasted
  UV space, and uncompressed RGBA VRAM exceeding device budgets.
- **Rendering techniques**: Challenge `DoubleSide` on closed meshes (check for
  inverted normals), `alphaMode=BLEND` on cutouts where `MASK`/`alphaTest`
  belongs, multiple real-time shadow-casting lights, unjustified post-processing
  or transmission passes, uncapped DPR (`> 2`), or continuous 60fps loops on
  idle viewers.

#### Lens 3: Asset Contract & Runtime Integration
- Verify dimensions, pivot placement, named interactive nodes/clips, and
  axis/scale conventions match the Asset Contract.
- Confirm any compressed glTF extensions (`Draco`, `Meshopt`, `KTX2`) match the
  app's configured loaders and transcoder paths.
- Check for GPU and loader-worker disposal leaks (`.dispose()` on geometries,
  materials, textures, PMREM targets, controls, and workers) plus loading and
  `webglcontextlost` handling.

#### Lens 4: Script & Code Quality
- Audit `bpy` build/patch scripts and 3D integration code against
  **engineering-principles** skill #2, #3, #13, and #14 (minimal diff, clear
  code, plain error copy, reproducible headless execution). For broader non-3D
  feature code in the same repo, pair with **fd-review**.

### 3. Triage Into Visible Buckets
Cite concrete `file:line`, audit metric, or render view name for every item:
- **Must Fix**: Missing or broken defining feature from the approved concept
  (when Phase 1 ran), major proportion/silhouette drift, wrong material class or
  broken lighting (e.g., black PBR metal in WebGL), budget violation
  (triangles, draw calls, VRAM, GLB size), `DoubleSide` hiding inverted normals,
  `BLEND` sorting defect, broken interactive node/clip or loader mismatch, GPU
  disposal leak, Lens 4 hygiene/error-handling defects (such as unexplained
  error-swallowing handlers or leftover debug logs in render loops), or a
  non-reproducible `bpy` build script (when authoring/editing in Blender).
- **Worth Considering**: Subtle palette/lighting/proportion polish, or optional
  geometry/rendering optimizations that are still cleanly within budget, left
  for human judgment at Checkpoint 3.
- **Dismissed**: Expected real-time simplifications (within budget) or
  candidates examined and ruled out, with a one-line reason.

## Output Format (3D Review Report)

```markdown
## 3D Review Report

**Scope & Mode**: <full 3D review | scoped re-review> — <concept ref + asset/scene summary>

### Concept vs. Final Fidelity
- **Silhouette & Proportions**: <Match | Drift — specific view citations>
- **Materials, Palette & Viewport Lighting**: <Match | Drift — Blender vs. web/native parity>
- **Interactive Elements & Framing**: <Match | Missing>

### Must Fix
- `<view / metric / file:line>` — **<title>**: <concrete impact + evidence + suggested fix>
(or "None.")

### Worth Considering
- `<view / metric / file:line>` — **<title>**: <tradeoff + why optional>
(or "None.")

### Dismissed
- <count> candidate(s) examined and ruled out:
  - <candidate> — <one-line reason dismissed>
```
