---
name: 3d-concept
description: >-
  Generate iterative 2D concept designs and lock a concrete 3D Asset Contract
  before modeling in Blender. Use when invoked by 3d-workflow or when the user
  explicitly asks to brainstorm 3D concept art, visual direction, or asset
  specs before building geometry (do not trigger on general "build a 3D scene"
  requests — route those to 3d-workflow).
---

# Concept Design & Asset Contract (`3d-concept`)

Align visually on silhouette, proportions, materials, lighting mood, and
technical budgets *before* spending turns authoring Blender geometry. Approved
concept images become the visual ground truth for both **3d-blender** and
**3d-review**.

## Hard Constraints

1. **Zero geometry or app code edits**: Do not create or modify `.blend` files,
   `bpy` scripts, `.glb` assets, or web/native application code in this phase.
2. **Distinct options, not minor palette swaps**: On net-new concepts, propose
   2–3 meaningfully different visual directions (silhouette, proportions,
   surface finish, or framing) so the user has real choices.
3. **Keep concept images outside git**: Save generated concept images in the
   harness artifact directory (or a temp directory outside the repository) —
   never commit scratch concept PNGs into the git tree unless explicitly asked.
4. **No fake frames or clutter**: Generate clean subject/scene concepts on a
   neutral studio backdrop or target environment without surrounding laptop,
   phone, or browser frames unless requested.

## Concept & Contract Procedure

### 1. Choose the Concept Path
- **Net-new asset or scene**: Run Steps 2–4 below (exploratory options ->
  iterative refinement -> lock Asset Contract).
- **User-supplied reference image or sketch**: Inspect the user's reference
  directly, note any missing angles or ambiguous back/side details (generate a
  matching turnaround or clarification image only if helpful), and proceed
  directly to Step 4 to lock the Asset Contract.

### 2. Generate 2–3 Visual Directions
- **When image generation is available** (e.g., `generate_image`):
  - Generate 2–3 distinct 3/4 hero concept images clearly labeled (`Option A`,
    `Option B`, `Option C`) covering silhouette, material feel, color palette,
    and lighting mood.
  - Keep prompts grounded in what real-time WebGL/native PBR can faithfully
    render (Principled BSDF surfaces, readable silhouettes, realistic detail
    scale — avoid impossible painterly strokes or hyper-dense filigree that
    violates the poly/VRAM budget).
- **When image generation is unavailable**:
  - Present a concise visual direction breakdown with orthographic proportion
    sketches (SVG artifact or ASCII ratios), hex palette, material finish table,
    and explicitly note `Concept visuals: Fallback (no image generation tool)`
    so the user can opt into a fast 30% Blender clay silhouette check instead.

### 3. Iterate Until Explicit Approval
- Present the options with concise tradeoffs (visual impact, silhouette
  readability, modeling complexity, real-time budget fit) following
  **engineering-principles** skill #12 and #14.
- When the user asks for changes (e.g., *"Use Option B's silhouette with Option
  A's brushed aluminum finish and warmer lighting"*):
  - Pass the chosen image as reference into image-conditioned editing rather
    than rolling a completely unrelated image from scratch.
  - Repeat until the user explicitly approves a direction.
- **Optional turnaround sheet**: For asymmetric, mechanical, or multi-part hero
  assets, generate a clean orthographic turnaround sheet (front, side, back,
  3/4) conditioned on the approved hero concept before modeling so back and side
  proportions are never guessed.

### 4. Lock the Asset Contract
Apply **engineering-principles** skill #4 (*Design From the Caller Inward*):
start from how the web or native app loads, frames, and interacts with the 3D
asset, then derive exact Blender specs:
- **Approved concept reference(s)**: exact image path(s) saved for **3d-blender**
  and **3d-review**.
- **Physical scale & orientation**: exact real-world bounding dimensions in
  meters (`1 Blender unit = 1 m`), forward/up expectation (glTF exports Y-up,
  +Z forward from Blender Z-up), and pivot/origin rule (e.g., bottom-center for
  grounded props, hinge axis for doors/dials).
- **Interactive contract**: exact node/empty/armature names, animation clip
  names (looping vs. one-shot), material slots or swappable variants, and camera
  anchor names the app code will bind to.
- **Target runtime & budgets**: concrete hard limits tailored to the target
  device/app (fill in defaults when the user has no strict numbers):
  - *Web mobile / embedded hero prop*: <= 30k–50k tris, <= 10–15 draw calls,
    max 1024–2048 px textures, <= 32–48 MB uncompressed GPU VRAM, <= 3–5 MB GLB.
  - *Web desktop interactive scene*: <= 100k–150k tris, <= 30–50 draw calls,
    max 2048 px textures, <= 96–128 MB uncompressed GPU VRAM, <= 10–15 MB GLB.
  - *Native desktop/console*: set per engine target in **3d-web-integrate**
    (`references/native-targets.md`).
- **Allowed compression / loaders**: explicitly state whether the app configures
  `DRACOLoader`, `MeshoptDecoder`, or `KTX2Loader` (default: conservative
  uncompressed/WebP GLB unless decoders are confirmed).

## Output Format (Concept Sheet & Asset Contract)

```markdown
## Concept Sheet & Asset Contract

**Visual Direction Options / Approved Concept**
- **Option A** (`/path/to/concept_a.png`): <silhouette, material finish, palette, lighting mood, budget fit>
- **Option B** (`/path/to/concept_b.png`): <meaningfully different direction + tradeoffs>
- **Approved Concept(s)** *(once approved)*: `<hero path>`, `<turnaround path or None>`

**Asset Contract**
- **Target Runtime(s)**: <e.g., Three.js / React Three Fiber web app (desktop + mobile), or Unity/Godot/RealityKit>
- **Dimensions & Pivot**: `<W x D x H> m` (tolerance `±<X> m`), pivot at `<bottom-center | center | hinge>`
- **Interactive Nodes & Animations**:
  - Nodes/Anchors: `<exact object/empty names, or "Static asset">`
  - Animation Clips: `<exact clip names + loop/one-shot, or "None">`
  - Swappable Materials / Variants: `<material slot names, or "None">`
- **Performance & Rendering Budgets**:
  - Triangles: `<= <N>` | Draw Calls: `<= <N>` | Max Texture Dim: `<N> px`
  - Uncompressed GPU VRAM: `<= <N> MB` | Exported GLB Size: `<= <N> MB`
  - Allowed Extensions / Decoders: `<None (baseline GLB) | Draco | Meshopt | KTX2>`
- **Lighting & Mood**: <IBL/studio/key-light intent, tone-mapping target (`AgX` / `ACESFilmic`), background>
```
