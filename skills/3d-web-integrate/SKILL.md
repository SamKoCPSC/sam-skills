---
name: 3d-web-integrate
description: >-
  Export Blender assets to verified glTF/GLB, apply loader-safe optimization,
  and integrate interactive 3D scenes into web (Three.js/R3F/WebGL/WebGPU) or
  native apps with efficient rendering techniques. Use when invoked by
  3d-workflow or when explicitly asked to export, optimize, or wire a 3D model
  into an application (do not trigger on general "build a 3D scene" requests —
  route those to 3d-workflow).
---

# Export, Optimize & Integrate (`3d-web-integrate`)

Bridge Blender assets into interactive web and native applications without
silent export failures, decoder mismatches, pitch-black PBR lighting, or GPU
memory leaks.

For Unity, Unreal, Godot, or Apple RealityKit (`.usdz`) targets, read
[references/native-targets.md](./references/native-targets.md).

## Step 1: Conservative Baseline Export First

Never jump straight to aggressive compression:
1. Export a clean baseline `.glb` from Blender with explicit settings:
   - `export_format='GLB'`, `export_yup=True`, `export_apply=True` (applies
     live modifiers on export without destroying `.blend`), `export_texcoords=True`,
     `export_normals=True`, `export_materials='EXPORT'`, and animations enabled
     only when the Asset Contract includes clips.
   - Exclude `COL_Reference` and `COL_Blockout` collections (export only final
     geometry, rigs/anchors, and requested colliders).
2. Immediately read the exported `.glb` back using the **3d-verify** skill's
   `glb_audit.py` script (never trust Blender's export exit code alone). Keep
   the baseline `.glb` until the optimized variant is verified visually and
   structurally.

## Step 2: Loader-Matched Optimization (When Needed)

Inspect the `glb_audit.py` byte/VRAM breakdown before optimizing — target the
actual bottleneck (textures vs. geometry vs. draw calls):
- **Safe baseline cleanup** (zero extra decoders required): `gltf-transform`
  `dedup`, `prune`, `weld` (plus resizing oversized textures to the Asset
  Contract max dimension).
- **Texture compression**:
  - **WebP**: Good default for small/medium single-asset viewers (smaller
    download, zero extra GPU transcoder setup, but does *not* reduce GPU VRAM).
  - **KTX2 / Basis Universal** (`ETC1S` for color maps, `UASTC` for normal/roughness
    maps): Use when GPU VRAM matters (mobile, multi-asset scenes, WebXR)
    **only** when the app configures `KTX2Loader` + `setTranscoderPath(...)` +
    `detectSupport(renderer)` with matching versioned transcoder files.
- **Geometry compression (`Draco` or `Meshopt`)**: Enable **only** when the
  target app explicitly configures `DRACOLoader` (with hosted WASM decoder
  files matching the Three.js version) or `MeshoptDecoder`. Never ship a
  compressed `.glb` whose required extension the app cannot decode.
- Re-run `glb_audit.py` (and `gltf_validator` if installed) after every
  optimization step and compare against the Asset Contract budgets.

## Step 3: Web Interactive Scene Integration (Three.js / R3F / Babylon)

### Camera, Lighting & Tone-Mapping Parity
- **Auto-frame from real bounds**: Compute bounding box/sphere after load;
  position camera and orbit target intentionally and scale clip planes to the
  model (`near = max(radius / 1000, 0.001)`, `far = distance + radius * 10`) to
  prevent z-fighting and clipping.
- **IBL + Tone Mapping (No Black PBR Metals)**: PBR metallic/glossy materials
  require an environment map (`PMREMGenerator` + studio/HDRI `RoomEnvironment`
  or `.hdr`/`.exr` IBL) plus `ACESFilmicToneMapping` or `AgX` and sRGB output
  color space. Never rely solely on a single ambient + directional light for
  metallic surfaces.

### Sensible, Efficient Rendering Techniques
- **Shadow discipline**: Enable `castShadow` / `receiveShadow` only on objects
  that visibly need shadows; tighten the directional shadow camera frustum to
  scene bounds; prefer **1 key shadow-casting light + IBL/baked AO** over
  multiple real-time shadow casters.
- **Transparency & culling**: Keep `FrontSide` (single-sided) on closed meshes;
  use `alphaTest` (`MASK`) instead of `transparent: true` (`BLEND`) for hard
  cutouts (foliage, grates, decals) to avoid sorting artifacts and overdraw.
- **Batching & instancing**: Use `InstancedMesh` or `BatchedMesh` for repeated
  props/particles instead of dozens of separate mesh draw calls.
- **Post-processing restraint**: Add bloom, SSAO, or transmission passes only
  when required by the approved concept and verified within target FPS/device
  budgets.
- **Frame loop & DPR**: Cap pixel ratio (`Math.min(window.devicePixelRatio, 2)`).
  For static or user-driven product viewers, render on demand
  (`frameloop="demand"` / `invalidate()`) instead of burning GPU continuously
  when idle.

### Interactive Contract, UX & GPU Disposal
- **Fail loudly on contract drift**: Look up every named node, pivot, material
  slot, and animation clip from the Asset Contract explicitly; surface a clear,
  concrete error (per **engineering-principles** skill #14) rather than silently
  no-oping on `undefined`.
- **Loading & WebGL error states**: Show a clean loading state, handle network
  or decoder load failures, and listen for `webglcontextlost`.
- **Strict GPU & worker disposal**: On unmount/navigation, cancel animation
  loops and `.dispose()` geometries, materials, textures, environment PMREM
  targets, controls, renderer, and shared `DRACOLoader` / `KTX2Loader` worker
  pools (reuse singleton loaders across models rather than spawning new workers
  per load).

## Step 4: Native Target Integration
- Follow [references/native-targets.md](./references/native-targets.md) for
  Unity, Unreal, Godot, or Apple RealityKit (`.usdz`) export settings and axis
  conventions.
- In a headless Linux cloud VM without the native engine/SDK installed, export
  and audit the asset file completely and record native engine import/runtime
  checks as `Unverified (<native SDK unavailable in cloud VM>)` with exact local
  steps.

## Output Format (Integration Summary)

```markdown
## 3D Integration Summary
- Exported asset(s): `<path/to/model.glb>` (baseline vs. optimized size & extensions)
- GLB audit (`glb_audit.py`): <Pass/Fail + tris, draw calls, VRAM MB, required nodes/clips>
- App files touched: `<paths>` — <camera, IBL/tone mapping, interactive bindings, rendering optimizations, disposal>
- Target-specific caveats / `Unverified` native steps: <list or "None">
```
