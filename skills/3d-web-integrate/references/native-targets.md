# Native Engine & Platform Targets (`3d-web-integrate`)

Use this reference when targeting native applications alongside or instead of
web browsers. Never guess engine conventions — wrong axis or unit conversions
are the most common cause of pancake-scaled or double-rotated imports.

## Target Conventions Matrix

| Target | Format | Up / Forward | Units | Typical Real-Time Budget (Hero / Scene) | Key Export & Import Gotcha |
| :----- | :----- | :----------- | :---- | :-------------------------------------- | :------------------------- |
| **Web (Three.js / R3F / Babylon)** | `.glb` | Y-up / +Z | `1 unit = 1 m` | `30k–150k` tris, `10–50` draw calls, `32–128 MB` VRAM | Blender glTF exporter converts Z-up automatically (`export_yup=True`); do not pre-rotate. Match Draco/KTX2 decoders to loader version. |
| **Godot 4** | `.glb` | Y-up / -Z | `1 unit = 1 m` | `<= 150k` tris (desktop), `<= 50k` (mobile) | glTF 2.0 is native; keep `export_yup=True` and avoid FBX unless forced. |
| **Unity** | `.glb` (glTFast) or `.fbx` | Y-up / +Z (left-handed) | `1 unit = 1 m` | `<= 100k` tris (desktop), `<= 30k` (mobile) | Prefer `.glb` via Unity `glTFast` for clean PBR parity; if using `.fbx`, apply transforms in Blender and set `Apply Scalings = FBX All` to avoid `100x` scale mismatch. |
| **Unreal Engine 5** | `.glb` (Interchange) or `.fbx` | Z-up / +X | `1 uu = 1 cm` | `<= 250k` tris (non-Nanite) | Export at real-world meters (`scale = 1.0`) and let Unreal's glTF/FBX importer apply meter-to-centimeter scaling (`100x`) — do not manually scale by 100 in Blender *and* in import settings. |
| **Apple RealityKit / iOS / visionOS** | `.usdz` (from `.glb` or Blender USD) | Y-up / +Z | `1 unit = 1 m` | `<= 50k–100k` tris, `<= 64 MB` VRAM | Prefer `USDZ` (`realitytool` / `usd_from_gltf` / Blender `.usdc` -> `.usdz`); check metallic/roughness channel packing and note RealityKit does not support all glTF KHR extensions (avoid KHR_materials_transmission workarounds without testing). |

## Native Export Verification Rules

1. **Always verify the file on disk first**:
   - For `.glb` targets (Godot, Unity glTFast, Unreal glTF): run `glb_audit.py`
     with the Asset Contract's required nodes, animation clips, and budgets.
   - For `.fbx` or `.usdz` / `.usdc`: re-import into a fresh headless Blender
     scene (`--factory-startup`) and run `blender_audit.py --gate 90` to confirm
     non-zero meshes, bounds, applied scale, normals, UVs, and animations
     survived export cleanly.
2. **Cloud Linux VM honesty rule (Principle #12)**:
   - Unity Editor, Unreal Editor, and Xcode / RealityKit simulators are
     typically unavailable inside headless Linux cloud sandboxes.
   - Complete and prove all Blender + export read-back checks in the cloud, then
     explicitly mark engine-side import, shader lookdev, and Play Mode checks as
     `Unverified (<target engine/SDK unavailable in Linux cloud environment>)`
     and provide the exact local verification checklist for the user's machine.
