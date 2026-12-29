---
name: 3d-blender
description: >-
  Author reproducible headless-first Blender (bpy) 3D models, UVs, glTF-safe PBR
  materials, and animations from an approved concept and Asset Contract across
  30% blockout and 60% detail passes. Use when invoked by 3d-workflow or when
  explicitly asked to build or edit a Blender model (do not trigger on general
  "build a 3D web scene" requests — route those to 3d-workflow).
---

# Blender Authoring (`3d-blender`)

Build clean, efficient, real-time-ready `.blend` assets from reproducible Python
(`bpy`) scripts that run identically in headless Linux cloud sandboxes and on
local workstations (with optional GPU or Blender MCP).

Read [references/blender-gltf-gotchas.md](./references/blender-gltf-gotchas.md)
before authoring materials, modifiers, animations, or export code.

## Cloud-First & Local-Compatible Execution

1. **Always run headless via CLI as the baseline**:
   ```bash
   blender --background --factory-startup --python-exit-code 1 --python <script.py> -- <args>
   ```
   Using `--python-exit-code 1` ensures Python exceptions fail the command
   instead of exiting `0`.
2. **Cycles CPU in headless Linux**: Default preview renders to **Cycles CPU**
   with denoising (EEVEE frequently crashes or stalls under software OpenGL in
   headless containers). Locally, use GPU Cycles or Blender MCP if available,
   while keeping the Python (`bpy`) script as the reproducible source of truth.
3. **If `blender` is not installed**: Check `which blender`. In a cloud VM where
   package installation is allowed, install headless Blender cleanly (or ask the
   user / project setup script). If installation is blocked or unavailable,
   author the `bpy` script cleanly and mark runtime Blender execution
   `Unverified (blender CLI unavailable)`.
4. **Never clobber existing user scenes**: When patching an existing `.blend`,
   open it without `--factory-startup` wiping user data (or work on a copy),
   inspect collections/objects first, and edit only targeted objects.

## Scene Structure & Non-Destructive Discipline

Organize every scene immediately into explicit collections:
```text
COL_Asset
├── COL_Reference   # Approved concept planes / scale guides (exclude from export)
├── COL_Blockout    # 30% proxy shapes (hidden/excluded at export)
├── COL_Geo         # Final exportable meshes (named per Asset Contract)
├── COL_Rig         # Armatures and interactive Empty anchors
└── COL_Collision   # Simplified proxy colliders (only if target requires them)
```
- **Real-world scale & orientation**: `1 Blender unit = 1 meter`, with the
  asset's **front facing `-Y`** (so `blender_render_views.py --views front`
  frames the front and glTF export aligns `+Z` forward automatically). Never
  model at arbitrary scale and fix it later.
- **Explicit pivots**: Place each object's origin intentionally (bottom-center
  for grounded props, exact rotation axis for doors, knobs, or wheels).
- **Modifier stack order** (evaluated **top to bottom**, kept non-destructive
  until export prep): `Mirror -> Array -> Solidify -> Boolean -> Bevel ->
  Subdivision -> Weighted Normal` (keep `Weighted Normal` last because
  `Subdivision` wipes custom split normals generated earlier).

## Phase 2: 30% Blockout Pass

Build fast, low-complexity geometry matching the approved Phase 1 concept:
1. Establish overall bounding box (`W x D x H` m), silhouette proportions,
   pivots, and every named interactive node/empty from the Asset Contract.
2. Save the reproducible blockout script and `.blend` file.
3. Run the **3d-verify** skill's 30% gate (`blender_audit.py --gate 30` and
   `blender_render_views.py --clay`) and compare silhouette angles against the
   approved concept before adding detail.

## Phase 3: 60% Modeling, UVs, PBR Materials & Animation

### Efficient Geometry & Construction Rules
- **Match segments to silhouette size**: Use lean cylinder/sphere segment counts
  (e.g., 8–16 for small bolts/pins, 24–32 for medium hero curves) instead of
  defaulting to 64+ everywhere.
- **Weighted normals + lean bevels over Subsurf bloat**: On hard-surface parts,
  prefer 1–2 segment bevels with weighted normals instead of Subdivision Surface
  level 3+. Keep Subsurf `<= 2` unless justified by silhouette curvature.
- **Delete unseen geometry**: Remove internal hidden faces, back-faces sealed
  inside solid housings, and stray vertices/edges.
- **Minimize draw calls**: Join static parts that share a material into one mesh
  object. Use linked duplicates (shared mesh data-block) for repeated identical
  parts so exporters/engines can instance them.
- **Geometry vs. texture detail**: Bake micro-detail (vents, grooves, knurling,
  fabric grain) into normal/roughness maps rather than modeling thousands of
  tiny triangles for web/mobile targets.
- **Single-sided closed meshes**: Blender's `mat.use_backface_culling` defaults
  to `False` (which exports `doubleSided: true`). Explicitly set
  `mat.use_backface_culling = True` on closed solids and fix inverted normals
  instead of relying on double-sided rendering.

### UVs, glTF-Safe PBR Materials & Animation
- **UVs**: Unwrap cleanly with consistent texel density, minimal stretch, and
  non-overlapping islands when baking AO/normal maps. Size textures to actual
  screen footprint (avoid 4K textures on small props).
- **glTF-safe PBR**: Build materials around `Principled BSDF` (`Base Color`,
  `Metallic`, `Roughness`, `Normal`, `Emission`, optional `Ambient Occlusion`).
  Bake Cycles-only procedural shaders (Noise/Voronoi/MixRGB chains) into image
  textures before export; set `sRGB` for color/emission and `Non-Color` for
  normal/roughness/metallic/AO.
- **Animations**: Keep clip names exact to the Asset Contract, push actions down
  to NLA tracks for clean multi-clip glTF export, and avoid unbaked drivers or
  constraints that do not export.

### Pre-Export Cleanup (Before Running 60% Audit)
- Apply scale/rotation (`Ctrl+A` / `bpy.ops.object.transform_apply`) on static
  meshes (never leave negative scale).
- Merge by distance (`0.0001 m`), remove loose vertices/edges and interior faces,
  and recalculate outward normals.
- Pack external textures (or verify relative paths) and run
  `blender_audit.py --gate 60` before handing off to **3d-web-integrate**.

## Output Format (Blender Build Summary)

```markdown
## Blender Build Summary (<30% Blockout | 60% Asset>)
- Script & source file: `<path/to/build_asset.py>`, `<path/to/asset.blend>`
- Command run: `blender --background --factory-startup --python-exit-code 1 ...`
- Geometry & technique notes: <key silhouette, instancing/joining, material/bake, and animation choices>
- Gate audit (`30%` | `60%`): `<blender_audit.py result>` + `<clay/preview render paths outside git>`
```
