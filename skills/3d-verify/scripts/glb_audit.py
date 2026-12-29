#!/usr/bin/env python3
"""Pure-Python GLB 2.0 structural, contract, and rendering-efficiency auditor."""

from __future__ import annotations

import argparse
import json
import shutil
import struct
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

GLB_MAGIC = b"glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
KTX2_MAGIC = b"\xabKTX 20\xbb\r\n\x1a\n"
JPEG_SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3,
    0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB,
    0xCD, 0xCE, 0xCF,
}
MIPMAP_FACTOR = 4.0 / 3.0


def parse_glb(data: bytes) -> tuple[dict[str, Any], bytes]:
    """Parse a GLB 2.0 byte buffer into (gltf_json, bin_chunk)."""
    if len(data) < 12:
        raise ValueError("File is smaller than the 12-byte GLB header")

    magic, version, declared_len = struct.unpack("<4sII", data[:12])
    if magic != GLB_MAGIC:
        raise ValueError(f"Invalid GLB magic {magic!r} (expected b'glTF')")
    if version != 2:
        raise ValueError(f"Unsupported GLB version {version} (expected 2)")
    if declared_len > len(data):
        raise ValueError(
            f"Truncated GLB: header declares {declared_len} bytes, file has {len(data)}"
        )

    offset = 12
    gltf_json: dict[str, Any] | None = None
    bin_chunk = b""

    while offset + 8 <= declared_len:
        chunk_len, chunk_type = struct.unpack("<II", data[offset : offset + 8])
        offset += 8
        if offset + chunk_len > declared_len:
            raise ValueError(f"Chunk at offset {offset - 8} exceeds declared GLB length")
        chunk_data = data[offset : offset + chunk_len]
        offset += chunk_len

        if chunk_type == CHUNK_JSON:
            if gltf_json is None:
                try:
                    gltf_json = json.loads(chunk_data.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ValueError(f"Invalid JSON chunk: {exc}") from exc
        elif chunk_type == CHUNK_BIN and not bin_chunk:
            bin_chunk = chunk_data

    if not isinstance(gltf_json, dict):
        raise ValueError("GLB is missing a valid JSON object chunk")
    return gltf_json, bin_chunk


def parse_image_dimensions(img: bytes) -> tuple[int, int, str] | None:
    """Return (width, height, format_name) for PNG, JPEG, WebP, or KTX2 bytes."""
    if len(img) >= 24 and img[:8] == PNG_MAGIC:
        w, h = struct.unpack(">II", img[16:24])
        return (w, h, "png")

    if len(img) >= 28 and img[:12] == KTX2_MAGIC:
        w, h = struct.unpack("<II", img[20:28])
        return (w, h, "ktx2")

    if len(img) >= 25 and img[:4] == b"RIFF" and img[8:12] == b"WEBP":
        fourcc = img[12:16]
        if fourcc == b"VP8 " and len(img) >= 30 and img[23:26] == b"\x9d\x01\x2a":
            w, h = struct.unpack("<HH", img[26:30])
            return (w & 0x3FFF, h & 0x3FFF, "webp")
        if fourcc == b"VP8L" and img[20] == 0x2F:
            bits = struct.unpack("<I", img[21:25])[0]
            return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1, "webp")
        if fourcc == b"VP8X" and len(img) >= 30:
            w = int.from_bytes(img[24:27], "little") + 1
            h = int.from_bytes(img[27:30], "little") + 1
            return (w, h, "webp")

    if len(img) >= 4 and img[:2] == b"\xff\xd8":
        pos = 2
        n = len(img)
        while pos < n:
            while pos < n and img[pos] == 0xFF:
                pos += 1
            if pos >= n:
                break
            marker = img[pos]
            pos += 1
            if marker in (0xD9, 0xDA):
                break
            if marker == 0x01 or (0xD0 <= marker <= 0xD7):
                continue
            if pos + 2 > n:
                break
            seg_len = struct.unpack(">H", img[pos : pos + 2])[0]
            if seg_len < 2 or pos + seg_len > n:
                break
            if marker in JPEG_SOF_MARKERS and seg_len >= 7:
                h, w = struct.unpack(">HH", img[pos + 3 : pos + 7])
                return (w, h, "jpeg")
            pos += seg_len

    return None


def _primitive_triangle_count(
    prim: dict[str, Any], accessors: list[dict[str, Any]]
) -> tuple[int, bool]:
    """Return (triangle_count, draco_unexact) for a glTF mesh primitive."""
    mode = prim.get("mode", 4)
    if mode in (0, 1, 2, 3):
        return (0, False)

    count: int | None = None
    if "indices" in prim:
        idx = prim["indices"]
        if isinstance(idx, int) and 0 <= idx < len(accessors):
            count = accessors[idx].get("count")
    else:
        pos_idx = prim.get("attributes", {}).get("POSITION")
        if isinstance(pos_idx, int) and 0 <= pos_idx < len(accessors):
            count = accessors[pos_idx].get("count")

    has_draco = "KHR_draco_mesh_compression" in prim.get("extensions", {})
    if not isinstance(count, int) or count <= 0:
        return (0, has_draco)

    if mode == 4:
        return (count // 3, False)
    if mode in (5, 6):
        return (max(0, count - 2), False)
    return (0, False)


def _node_instance_count(node: dict[str, Any], accessors: list[dict[str, Any]]) -> tuple[int, bool]:
    ext = node.get("extensions", {}).get("EXT_mesh_gpu_instancing")
    if not isinstance(ext, dict):
        return (1, False)
    attrs = ext.get("attributes", {})
    for key in ("TRANSLATION", "ROTATION", "SCALE"):
        acc_idx = attrs.get(key)
        if isinstance(acc_idx, int) and 0 <= acc_idx < len(accessors):
            cnt = accessors[acc_idx].get("count", 1)
            if isinstance(cnt, int) and cnt > 0:
                return (cnt, True)
    return (1, True)


def _active_scene_nodes(gltf: dict[str, Any]) -> list[int]:
    nodes = gltf.get("nodes", [])
    scenes = gltf.get("scenes", [])
    if not nodes:
        return []
    if scenes:
        scene_idx = gltf.get("scene", 0)
        if not (isinstance(scene_idx, int) and 0 <= scene_idx < len(scenes)):
            scene_idx = 0
        roots = [n for n in scenes[scene_idx].get("nodes", []) if isinstance(n, int)]
    else:
        roots = list(range(len(nodes)))

    visited: list[int] = []
    seen: set[int] = set()

    def walk(node_idx: int) -> None:
        if node_idx in seen or not (0 <= node_idx < len(nodes)):
            return
        seen.add(node_idx)
        visited.append(node_idx)
        for child in nodes[node_idx].get("children", []):
            if isinstance(child, int):
                walk(child)

    for root in roots:
        walk(root)
    return visited


def audit_glb_bytes(
    data: bytes,
    *,
    max_triangles: int | None = None,
    max_draw_calls: int | None = None,
    max_mb: float | None = None,
    max_vram_mb: float | None = None,
    max_texture_dim: int | None = None,
    require_nodes: list[str] | None = None,
    require_animations: list[str] | None = None,
    allow_extensions: list[str] | None = None,
) -> dict[str, Any]:
    """Audit raw GLB bytes and return structured JSON verdict + metrics."""
    errors: list[str] = []
    warnings: list[str] = []

    try:
        gltf, bin_chunk = parse_glb(data)
    except ValueError as exc:
        return {
            "ok": False,
            "errors": [str(exc)],
            "warnings": [],
            "metrics": {"file_bytes": len(data)},
        }

    accessors = gltf.get("accessors", [])
    meshes = gltf.get("meshes", [])
    nodes = gltf.get("nodes", [])
    materials = gltf.get("materials", [])
    animations = gltf.get("animations", [])
    images = gltf.get("images", [])
    buffer_views = gltf.get("bufferViews", [])
    ext_required = list(gltf.get("extensionsRequired", []))
    ext_used = list(gltf.get("extensionsUsed", []))

    mesh_stats: list[dict[str, Any]] = []
    total_primitives = 0
    draco_unexact = False
    for idx, mesh in enumerate(meshes):
        prims = mesh.get("primitives", [])
        total_primitives += len(prims)
        tris = 0
        mat_indices: list[int | None] = []
        for prim in prims:
            p_tris, p_draco = _primitive_triangle_count(prim, accessors)
            tris += p_tris
            draco_unexact = draco_unexact or p_draco
            mat_indices.append(prim.get("material"))
        mesh_stats.append(
            {
                "index": idx,
                "name": mesh.get("name") or f"mesh_{idx}",
                "primitives": len(prims),
                "triangles": tris,
                "materials": mat_indices,
            }
        )

    active_nodes = _active_scene_nodes(gltf)
    mesh_node_refs: dict[int, int] = defaultdict(int)
    draw_calls = 0
    scene_triangles = 0
    gpu_instanced_nodes = 0
    uninstanced_material_draws: dict[int, int] = defaultdict(int)

    for node_idx in active_nodes:
        node = nodes[node_idx]
        mesh_idx = node.get("mesh")
        if isinstance(mesh_idx, int) and 0 <= mesh_idx < len(mesh_stats):
            ms = mesh_stats[mesh_idx]
            instances, is_gpu_instanced = _node_instance_count(node, accessors)
            if is_gpu_instanced:
                gpu_instanced_nodes += 1
            mesh_node_refs[mesh_idx] += 1
            draw_calls += ms["primitives"]
            scene_triangles += ms["triangles"] * instances
            if not is_gpu_instanced:
                for mat_idx in ms["materials"]:
                    if isinstance(mat_idx, int):
                        uninstanced_material_draws[mat_idx] += 1

    # Fallback if meshes exist without scene node references (still count unique meshes)
    unique_mesh_triangles = sum(m["triangles"] for m in mesh_stats)
    effective_triangles = scene_triangles if active_nodes and draw_calls > 0 else unique_mesh_triangles
    effective_draw_calls = draw_calls if draw_calls > 0 else total_primitives
    shared_mesh_reuses = sum(max(0, cnt - 1) for cnt in mesh_node_refs.values())

    # Material audit
    blend_materials: list[str] = []
    double_sided_materials: list[str] = []
    for idx, mat in enumerate(materials):
        mat_name = mat.get("name") or f"material_{idx}"
        if mat.get("alphaMode") == "BLEND":
            blend_materials.append(mat_name)
        if mat.get("doubleSided") is True:
            double_sided_materials.append(mat_name)

    # Embedded texture audit & GPU VRAM estimate
    texture_reports: list[dict[str, Any]] = []
    external_image_uris: list[str] = []
    total_vram_bytes = 0.0
    max_found_dim = 0
    for idx, img_def in enumerate(images):
        img_name = img_def.get("name") or f"image_{idx}"
        mime = img_def.get("mimeType", "unknown")
        bv_idx = img_def.get("bufferView")
        uri = img_def.get("uri")
        dims = None
        byte_len = 0
        if isinstance(bv_idx, int) and 0 <= bv_idx < len(buffer_views):
            bv = buffer_views[bv_idx]
            start = bv.get("byteOffset", 0)
            byte_len = bv.get("byteLength", 0)
            if 0 <= start and start + byte_len <= len(bin_chunk):
                dims = parse_image_dimensions(bin_chunk[start : start + byte_len])
        elif isinstance(uri, str) and uri and not uri.startswith("data:"):
            external_image_uris.append(f"{img_name} ({uri})")

        entry: dict[str, Any] = {
            "name": img_name,
            "mime_type": mime,
            "bytes": byte_len,
            "width": dims[0] if dims else None,
            "height": dims[1] if dims else None,
            "gpu_compressed": (dims[2] == "ktx2") if dims else (mime == "image/ktx2"),
        }
        if dims:
            w, h, fmt = dims
            max_found_dim = max(max_found_dim, w, h)
            bpp = 1.0 if fmt == "ktx2" else 4.0
            vram = w * h * bpp * MIPMAP_FACTOR
            total_vram_bytes += vram
            entry["estimated_vram_mb"] = round(vram / (1024 * 1024), 2)
        texture_reports.append(entry)

    file_mb = round(len(data) / (1024 * 1024), 3)
    vram_mb = round(total_vram_bytes / (1024 * 1024), 2)
    node_names = sorted({n["name"] for n in nodes if isinstance(n.get("name"), str) and n["name"]})
    anim_names = [a.get("name") or f"animation_{i}" for i, a in enumerate(animations)]

    # Blocking checks
    if not meshes or total_primitives == 0:
        errors.append("Exported GLB contains zero mesh primitives (possible empty-selection export)")

    if require_nodes:
        node_set = set(node_names)
        missing_nodes = [name for name in require_nodes if name not in node_set]
        if missing_nodes:
            errors.append(f"Missing required Asset Contract nodes: {missing_nodes}")

    if require_animations:
        anim_set = set(anim_names)
        missing_anims = [name for name in require_animations if name not in anim_set]
        if missing_anims:
            errors.append(f"Missing required animation clips: {missing_anims}")

    if allow_extensions is not None:
        allowed = set(allow_extensions)
        disallowed = [ext for ext in ext_required if ext not in allowed]
        if disallowed:
            errors.append(
                f"GLB requires extensions not configured in target loader: {disallowed}"
            )

    if max_triangles is not None and effective_triangles > max_triangles:
        errors.append(
            f"Triangle count {effective_triangles} exceeds budget {max_triangles}"
        )
    if max_draw_calls is not None and effective_draw_calls > max_draw_calls:
        errors.append(
            f"Estimated draw calls {effective_draw_calls} exceeds budget {max_draw_calls}"
        )
    if max_mb is not None and file_mb > max_mb:
        errors.append(f"GLB size {file_mb} MB exceeds budget {max_mb} MB")
    if max_vram_mb is not None and vram_mb > max_vram_mb:
        errors.append(
            f"Estimated GPU texture VRAM {vram_mb} MB exceeds budget {max_vram_mb} MB"
        )
    if max_texture_dim is not None and max_found_dim > max_texture_dim:
        errors.append(
            f"Max texture dimension {max_found_dim}px exceeds budget {max_texture_dim}px"
        )

    # Efficiency & rendering warnings
    if draco_unexact:
        warnings.append(
            "One or more Draco primitives omit accessor count; triangle count may be under-reported without Draco decode"
        )
    if blend_materials:
        warnings.append(
            f"Materials using alphaMode=BLEND (check overdraw/sorting; prefer MASK for cutouts): {blend_materials}"
        )
    if double_sided_materials:
        warnings.append(
            f"Materials marked doubleSided=true (verify intentional thin sheets, not inverted normals): {double_sided_materials}"
        )
    if max_texture_dim is None and max_found_dim > 2048:
        warnings.append(
            f"Found texture at {max_found_dim}px (>2048px); verify GPU VRAM budget on web/mobile"
        )

    if external_image_uris:
        warnings.append(
            f"GLB references external URI textures instead of embedded buffers: {external_image_uris}"
        )

    unjoined_material_clusters = {
        (materials[m_idx].get("name") or f"material_{m_idx}"): cnt
        for m_idx, cnt in uninstanced_material_draws.items()
        if cnt >= 4
    }
    if unjoined_material_clusters:
        warnings.append(
            "Multiple separate draw calls share the same material without GPU instancing "
            f"(consider joining static parts or InstancedMesh): {unjoined_material_clusters}"
        )

    top_meshes = sorted(mesh_stats, key=lambda m: m["triangles"], reverse=True)[:5]

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "metrics": {
            "file_bytes": len(data),
            "file_mb": file_mb,
            "mesh_count": len(meshes),
            "total_primitives": total_primitives,
            "estimated_draw_calls": effective_draw_calls,
            "unique_mesh_triangles": unique_mesh_triangles,
            "scene_triangles": effective_triangles,
            "shared_mesh_reuses": shared_mesh_reuses,
            "gpu_instanced_nodes": gpu_instanced_nodes,
            "material_count": len(materials),
            "blend_materials": blend_materials,
            "double_sided_materials": double_sided_materials,
            "texture_count": len(images),
            "max_texture_dim": max_found_dim,
            "estimated_gpu_vram_mb": vram_mb,
            "textures": texture_reports,
            "extensions_required": ext_required,
            "extensions_used": ext_used,
            "node_names": node_names,
            "animations": anim_names,
            "top_meshes": top_meshes,
        },
    }


def _run_external_validator(glb_path: Path) -> dict[str, Any] | None:
    validator = shutil.which("gltf_validator")
    if not validator:
        return None
    proc = subprocess.run(
        [validator, "-o", str(glb_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    num_errors: int | None = None
    try:
        parsed = json.loads(proc.stdout)
        if isinstance(parsed, dict) and isinstance(parsed.get("issues"), dict):
            val = parsed["issues"].get("numErrors")
            if isinstance(val, int):
                num_errors = val
    except json.JSONDecodeError:
        pass
    return {
        "tool": "gltf_validator",
        "exit_code": proc.returncode,
        "num_errors": num_errors,
        "stdout": proc.stdout.strip()[:2000],
        "stderr": proc.stderr.strip()[:2000],
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit a GLB 2.0 file against 3D budgets and contract.")
    parser.add_argument("glb_path", type=Path, help="Path to the exported .glb file")
    parser.add_argument("--max-triangles", type=int, default=None)
    parser.add_argument("--max-draw-calls", type=int, default=None)
    parser.add_argument("--max-mb", type=float, default=None)
    parser.add_argument("--max-vram-mb", type=float, default=None)
    parser.add_argument("--max-texture-dim", type=int, default=None)
    parser.add_argument("--require-node", action="append", default=[])
    parser.add_argument("--require-animation", action="append", default=[])
    parser.add_argument(
        "--allow-extension",
        action="append",
        default=None,
        help="Allowed extensionsRequired entry (pass --allow-extension '' to forbid all extensions)",
    )
    parser.add_argument("--run-external", action="store_true", help="Run gltf_validator if installed")
    parser.add_argument("--output", type=Path, default=None, help="Optional JSON output path")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if not args.glb_path.is_file():
        report = {"ok": False, "errors": [f"File not found: {args.glb_path}"], "warnings": [], "metrics": {}}
        print(json.dumps(report, indent=2))
        return 1

    allow_ext: list[str] | None = None
    if args.allow_extension is not None:
        allow_ext = [ext for ext in args.allow_extension if ext]

    report = audit_glb_bytes(
        args.glb_path.read_bytes(),
        max_triangles=args.max_triangles,
        max_draw_calls=args.max_draw_calls,
        max_mb=args.max_mb,
        max_vram_mb=args.max_vram_mb,
        max_texture_dim=args.max_texture_dim,
        require_nodes=args.require_node or None,
        require_animations=args.require_animation or None,
        allow_extensions=allow_ext,
    )

    if args.run_external:
        ext_res = _run_external_validator(args.glb_path)
        if ext_res is not None:
            report["external_validator"] = ext_res
            if ext_res["exit_code"] != 0 or (ext_res["num_errors"] or 0) > 0:
                report["ok"] = False
                report["errors"].append(
                    f"gltf_validator reported failure (exit={ext_res['exit_code']}, errors={ext_res['num_errors']})"
                )

    text = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
