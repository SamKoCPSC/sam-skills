# Blender-to-glTF & Headless Cloud Gotchas

Reference these concrete failure modes when authoring `bpy` scripts, materials,
and exports for web and native targets.

## 1. Headless Cloud Rendering (Cycles CPU vs. EEVEE)
- **Avoid EEVEE in headless Linux containers**: EEVEE requires an OpenGL/EGL
  context; without a mounted desktop GPU it either fails with `Unable to open a
  display` / `EGL_BAD_MATCH` or silently falls back to `llvmpipe` CPU software
  OpenGL (often 20–40x slower than Cycles CPU).
- **Use Cycles CPU + denoising for headless previews**:
  ```python
  scene.render.engine = "CYCLES"
  scene.cycles.device = "CPU"
  scene.cycles.samples = 24
  scene.cycles.use_adaptive_sampling = True
  scene.cycles.use_denoising = True
  ```
- **Always pass `--python-exit-code 1`**: Without it, Blender prints a Python
  traceback and still exits with code `0`, fooling automation into thinking a
  broken script succeeded.

## 2. Coordinate Axes & Scale Traps
- **Do NOT manually pre-rotate Z-up to Y-up**: Blender's glTF 2.0 exporter
  (`export_yup=True`, default) automatically converts Blender Z-up into glTF
  Y-up. Pre-rotating meshes in Blender causes double-rotated assets in Three.js,
  Godot, and glTF viewers.
- **Unapplied scale breaks normals, bevels, and physics**: Non-uniform scale
  (e.g., `(1.0, 1.0, 0.01)`) warps bevels and exports skewed transforms. Always
  apply scale (`bpy.ops.object.transform_apply(location=False, rotation=False,
  scale=True)`) on static meshes before booleans and export.
- **Negative scale flips face normals**: Mirroring with `scale.x = -1` inverts
  winding order. Apply scale and run `bmesh.ops.recalc_face_normals` afterward.
- **Animated / rigged objects**: Apply scale on the armature and mesh at rest
  pose *before* parenting and keyframing; do not apply non-identity rotation or
  location onto animated pivots that rely on local axes.

## 3. Procedural Cycles Materials Do Not Export to glTF
- The glTF 2.0 exporter supports `Principled BSDF` inputs connected directly to
  constants, `Image Texture`, `Normal Map`, `UV Map`, `Mapping`, and packed
  ORM (`Occlusion`/`Roughness`/`Metallic`) channel-split nodes.
- **What silently drops or turns flat grey/white on export**:
  - Cycles procedural chains (`Noise Texture`, `Voronoi`, `Musgrave`,
    `ColorRamp`, `ShaderNodeMix`, `Bump` without baked normal image, `Ambient
    Occlusion` shader node, `Mix Shader` combining two BSDFs).
- **Fix**: Bake procedural channels to image textures (Cycles `DIFFUSE` color
  only, `ROUGHNESS`, `NORMAL`, `EMIT`, `AO`) using a clean UV map, wire the
  baked `Image Texture` nodes directly into a single `Principled BSDF`, pack
  images (`bpy.ops.file.pack_all()`), and verify color spaces:
  - `sRGB`: Base Color, Emission
  - `Non-Color`: Normal, Roughness, Metallic, Ambient Occlusion

## 4. Mesh Topology, Normals & Draw Calls
- **Blender operators returning `FINISHED` prove nothing**: Applying a boolean
  with an empty selection or exporting with an empty selection filter returns
  `{'FINISHED'}` while changing nothing or writing a zero-mesh file. Always
  verify counts programmatically and read exported files back.
- **No `doubleSided` cover-ups**: Turning off backface culling (`use_backface_culling = False` / `doubleSided = True`) hides inverted normals while doubling
  fragment work. Fix normal winding on closed meshes; reserve double-sided only
  for genuinely thin open sheets (leaves, paper, fabric).
- **Static mesh consolidation**: Every distinct `(mesh, material)` primitive
  adds a draw call in WebGL. Join static parts sharing a material (`bpy.ops.object.join`)
  unless individual parts must move or receive separate pointer events.
- **Instancing repeated elements**: Create repeated bolts, chairs, or pillars by
  sharing one `bpy.data.meshes` data-block across objects (not copying mesh
  data) so `glTF` exports shared meshes cleanly and web apps can turn them into
  `InstancedMesh`.

## 5. Animation & Interactive Node Export
- **Exact names**: Keep interactive node and armature/bone names ASCII,
  predictable (`Door_Pivot`, `Screen_Display`, `Knob_Volume`), and free of
  auto-suffixed duplicates (`Cube.001`) unless intentionally numbered.
- **Multi-clip export**: Push every finished action onto its object/armature NLA
  stack (`animation_data.nla_tracks`) with the exact clip name from the Asset
  Contract; otherwise Blender exports only the currently active action.
- **Constraints and drivers**: Bake constrained or driven motion into keyframes
  (`export_bake_animation=True` or explicit bake) because Blender constraints do
  not exist in glTF or Three.js.
