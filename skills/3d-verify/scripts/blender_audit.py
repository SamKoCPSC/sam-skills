#!/usr/bin/env python3
"""Headless Blender 30/60/90 gate geometry, topology, and efficiency auditor."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_NAME_RE = re.compile(r"^(Cube|Sphere|Cylinder|Plane|Cone|Torus|Icosphere|Circle)(\.\d+)?$")
UNBAKED_CYCLES_NODES = {
    "TEX_NOISE",
    "TEX_VORONOI",
    "TEX_WAVE",
    "TEX_MUSGRAVE",
    "TEX_MAGIC",
    "TEX_BRICK",
    "TEX_CHECKER",
    "VALTORGB",
    "AMBIENT_OCCLUSION",
    "MIX_SHADER",
    "MIX",
    "MIX_RGB",
    "BUMP",
}
MIPMAP_FACTOR = 4.0 / 3.0


def default_excluded_collections(gate: int) -> set[str]:
    """Return collections excluded by default for a given gate."""
    if gate == 30:
        return {"COL_Reference", "COL_Collision"}
    return {"COL_Reference", "COL_Blockout", "COL_Collision"}


def evaluate_gate(
    metrics: dict[str, Any],
    gate: int,
    *,
    expected_size: tuple[float, float, float] | None = None,
    size_tolerance: float = 0.05,
    max_triangles: int | None = None,
    max_vram_mb: float | None = None,
    max_texture_dim: int | None = None,
    require_objects: list[str] | None = None,
    require_animations: list[str] | None = None,
    allow_open_mesh: bool = False,
) -> dict[str, Any]:
    """Evaluate collected Blender scene metrics against gate 30, 60, or 90."""
    if gate not in (30, 60, 90):
        raise ValueError(f"Unsupported gate {gate}; expected 30, 60, or 90")

    errors: list[str] = []
    warnings: list[str] = []

    objects: list[dict[str, Any]] = metrics.get("mesh_objects", [])
    all_object_names = set(metrics.get("all_object_names", []))
    all_object_names.update(o["name"] for o in objects)

    # Gate 30: existence, bounds, scale, required anchors
    if not objects:
        errors.append("Scene contains zero exportable mesh objects")

    if require_objects:
        missing_objs = [name for name in require_objects if name not in all_object_names]
        if missing_objs:
            errors.append(f"Missing required objects/anchors: {missing_objs}")

    bounds = metrics.get("world_bounds_size")
    if expected_size is not None:
        if not bounds or len(bounds) != 3:
            errors.append("Cannot verify expected size: world_bounds_size is unavailable")
        else:
            for axis, actual, expected in zip(("X", "Y", "Z"), bounds, expected_size):
                if abs(actual - expected) > size_tolerance:
                    errors.append(
                        f"Bounds {axis}={actual:.3f}m differs from expected {expected:.3f}m "
                        f"(tolerance ±{size_tolerance:.3f}m)"
                    )

    unapplied_scale: list[str] = []
    negative_scale: list[str] = []
    default_names: list[str] = []
    for obj in objects:
        sx, sy, sz = obj.get("scale", (1.0, 1.0, 1.0))
        if sx < 0 or sy < 0 or sz < 0:
            negative_scale.append(obj["name"])
        elif any(abs(s - 1.0) > 1e-3 for s in (sx, sy, sz)):
            unapplied_scale.append(obj["name"])
        if DEFAULT_NAME_RE.match(obj["name"]):
            default_names.append(obj["name"])

    if negative_scale:
        errors.append(f"Negative scale (flips normals on export): {negative_scale}")
    if unapplied_scale:
        errors.append(f"Unapplied non-identity scale on meshes: {unapplied_scale}")
    if default_names:
        warnings.append(f"Default Blender placeholder names found: {default_names}")

    # Gate 60: topology, UVs, polycount, animations, geometry efficiency
    total_tris = sum(int(o.get("evaluated_triangles", 0)) for o in objects)
    if gate >= 60:
        if max_triangles is not None and total_tris > max_triangles:
            errors.append(
                f"Evaluated triangle count {total_tris} exceeds budget {max_triangles}"
            )

        non_manifold = [
            f"{o['name']}({o.get('non_manifold_edges', 0)})"
            for o in objects
            if o.get("non_manifold_edges", 0) > 0
        ]
        if non_manifold and not allow_open_mesh:
            errors.append(f"Non-manifold edges found: {non_manifold}")
        elif non_manifold:
            warnings.append(f"Open/non-manifold edges (allowed by flag): {non_manifold}")

        loose_geo = [
            o["name"]
            for o in objects
            if o.get("loose_verts", 0) > 0 or o.get("loose_edges", 0) > 0
        ]
        if loose_geo:
            errors.append(f"Loose vertices or edges found on: {loose_geo}")

        interior_faces = [
            f"{o['name']}({o.get('interior_faces', 0)})"
            for o in objects
            if o.get("interior_faces", 0) > 0
        ]
        if interior_faces:
            errors.append(f"Interior faces found on: {interior_faces}")

        degenerate = [
            f"{o['name']}({o.get('degenerate_faces', 0)})"
            for o in objects
            if o.get("degenerate_faces", 0) > 0
        ]
        if degenerate:
            warnings.append(f"Zero-area/degenerate faces found on: {degenerate}")

        missing_uvs = [o["name"] for o in objects if not o.get("has_uv", False)]
        if missing_uvs:
            errors.append(f"Meshes missing UV maps: {missing_uvs}")

        if require_animations:
            present_anims = set(metrics.get("animations", []))
            missing_anims = [a for a in require_animations if a not in present_anims]
            if missing_anims:
                errors.append(f"Missing required animation clips/actions: {missing_anims}")

        # Geometry & rendering efficiency diagnostics
        high_subsurf = [
            f"{o['name']}(lvl={o.get('max_subsurf_level', 0)})"
            for o in objects
            if o.get("max_subsurf_level", 0) >= 3
        ]
        if high_subsurf:
            warnings.append(
                f"High Subdivision Surface level (>=3) may explode export polycount: {high_subsurf}"
            )

        high_ngons = [
            f"{o['name']}({o.get('ngon_faces', 0)})"
            for o in objects
            if o.get("ngon_faces", 0) > 0
        ]
        if high_ngons:
            warnings.append(f"N-gons present (check curved/deforming shading): {high_ngons}")

        double_sided_closed = [
            o["name"]
            for o in objects
            if o.get("non_manifold_edges", 0) == 0 and o.get("has_double_sided_material", False)
        ]
        if double_sided_closed:
            warnings.append(
                "Closed meshes with double-sided materials (prefer backface culling + outward normals): "
                f"{double_sided_closed}"
            )

        mat_mesh_counts: dict[str, int] = defaultdict(int)
        for obj in objects:
            if not obj.get("is_linked_instance", False):
                for mat_name in obj.get("materials", []):
                    mat_mesh_counts[mat_name] += 1
        unjoined = {m: c for m, c in mat_mesh_counts.items() if c >= 4}
        if unjoined:
            warnings.append(
                f"4+ separate uninstanced meshes share one material (consider joining static parts): {unjoined}"
            )

    # Gate 90: textures, VRAM, Cycles-to-glTF material readiness
    if gate >= 90:
        missing_textures = metrics.get("missing_texture_files", [])
        if missing_textures:
            errors.append(f"Missing or unpacked/unloaded texture images: {missing_textures}")

        vram_mb = float(metrics.get("estimated_vram_mb", 0.0))
        if max_vram_mb is not None and vram_mb > max_vram_mb:
            errors.append(f"Estimated texture VRAM {vram_mb:.2f} MB exceeds budget {max_vram_mb:.2f} MB")

        max_dim = int(metrics.get("max_texture_dim", 0))
        if max_texture_dim is not None and max_dim > max_texture_dim:
            errors.append(f"Max texture dimension {max_dim}px exceeds budget {max_texture_dim}px")

        unbaked_mats = metrics.get("unbaked_procedural_materials", [])
        if unbaked_mats:
            warnings.append(
                "Materials contain Cycles procedural nodes that may not export cleanly to glTF "
                f"(bake to Principled BSDF image maps if needed): {unbaked_mats}"
            )

    top_hogs = sorted(
        (
            {
                "name": o["name"],
                "evaluated_triangles": int(o.get("evaluated_triangles", 0)),
                "share_pct": round((int(o.get("evaluated_triangles", 0)) / total_tris) * 100.0, 1)
                if total_tris > 0
                else 0.0,
            }
            for o in objects
        ),
        key=lambda x: x["evaluated_triangles"],
        reverse=True,
    )[:5]

    return {
        "ok": len(errors) == 0,
        "gate": gate,
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "mesh_object_count": len(objects),
            "evaluated_triangles": total_tris,
            "world_bounds_size": bounds,
            "max_texture_dim": metrics.get("max_texture_dim", 0),
            "estimated_vram_mb": metrics.get("estimated_vram_mb", 0.0),
            "top_triangle_hogs": top_hogs,
            "animations": metrics.get("animations", []),
        },
    }


def _collect_blender_metrics(exclude_collections: set[str]) -> dict[str, Any]:
    """Collect geometry, material, texture, and animation metrics inside Blender."""
    import bmesh  # type: ignore[import-not-found]
    import bpy  # type: ignore[import-not-found]
    from mathutils import Vector  # type: ignore[import-not-found]

    excluded_objs: set[str] = set()
    for col in bpy.data.collections:
        if col.name in exclude_collections:
            for obj in col.all_objects:
                excluded_objs.add(obj.name)

    depsgraph = bpy.context.evaluated_depsgraph_get()
    all_object_names: list[str] = []
    mesh_objects: list[dict[str, Any]] = []
    min_pt = Vector((math.inf, math.inf, math.inf))
    max_pt = Vector((-math.inf, -math.inf, -math.inf))

    mesh_users: dict[str, int] = defaultdict(int)
    for obj in bpy.context.scene.objects:
        if obj.name in excluded_objs:
            continue
        if obj.type == "MESH" and obj.hide_render:
            continue
        all_object_names.append(obj.name)
        if obj.type == "MESH" and obj.data:
            mesh_users[obj.data.name] += 1

    unbaked_procedural: set[str] = set()
    used_images: set[Any] = set()

    for obj in bpy.context.scene.objects:
        if obj.name in excluded_objs or obj.type != "MESH" or not obj.data or obj.hide_render:
            continue

        eval_obj = obj.evaluated_get(depsgraph)
        eval_mesh = eval_obj.to_mesh()
        bm = bmesh.new()
        try:
            bm.from_mesh(eval_mesh)
            bm.verts.ensure_lookup_table()
            bm.edges.ensure_lookup_table()
            bm.faces.ensure_lookup_table()

            eval_tris = sum(max(0, len(f.verts) - 2) for f in bm.faces)
            non_manifold_edges = sum(1 for e in bm.edges if not e.is_manifold)
            loose_verts = sum(1 for v in bm.verts if len(v.link_edges) == 0)
            loose_edges = sum(1 for e in bm.edges if len(e.link_faces) == 0)
            interior_faces = sum(1 for f in bm.faces if all(len(e.link_faces) > 2 for e in f.edges))
            degenerate_faces = sum(1 for f in bm.faces if f.calc_area() <= 1e-10)
            ngon_faces = sum(1 for f in bm.faces if len(f.verts) > 4)
        finally:
            bm.free()
            eval_obj.to_mesh_clear()

        for corner in eval_obj.bound_box:
            world_c = eval_obj.matrix_world @ Vector(corner)
            min_pt.x = min(min_pt.x, world_c.x)
            min_pt.y = min(min_pt.y, world_c.y)
            min_pt.z = min(min_pt.z, world_c.z)
            max_pt.x = max(max_pt.x, world_c.x)
            max_pt.y = max(max_pt.y, world_c.y)
            max_pt.z = max(max_pt.z, world_c.z)

        max_subsurf = 0
        for mod in obj.modifiers:
            if mod.type == "SUBSURF":
                max_subsurf = max(max_subsurf, int(mod.levels), int(mod.render_levels))

        mat_names: list[str] = []
        has_double_sided = False
        for slot in obj.material_slots:
            mat = slot.material
            if not mat:
                continue
            mat_names.append(mat.name)
            if not getattr(mat, "use_backface_culling", True):
                has_double_sided = True
            if mat.use_nodes and mat.node_tree:
                node_types = {n.type for n in mat.node_tree.nodes}
                if node_types & UNBAKED_CYCLES_NODES:
                    unbaked_procedural.add(mat.name)
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and getattr(node, "image", None):
                        used_images.add(node.image)

        mesh_objects.append(
            {
                "name": obj.name,
                "scale": [round(float(v), 5) for v in obj.scale],
                "evaluated_triangles": eval_tris,
                "non_manifold_edges": non_manifold_edges,
                "loose_verts": loose_verts,
                "loose_edges": loose_edges,
                "interior_faces": interior_faces,
                "degenerate_faces": degenerate_faces,
                "ngon_faces": ngon_faces,
                "has_uv": len(obj.data.uv_layers) > 0,
                "max_subsurf_level": max_subsurf,
                "materials": mat_names,
                "has_double_sided_material": has_double_sided,
                "is_linked_instance": mesh_users[obj.data.name] > 1,
            }
        )

    missing_textures: list[str] = []
    max_tex_dim = 0
    vram_bytes = 0.0
    for img in used_images:
        w, h = int(img.size[0]), int(img.size[1])
        if w > 0 and h > 0:
            max_tex_dim = max(max_tex_dim, w, h)
            vram_bytes += w * h * 4.0 * MIPMAP_FACTOR
        if not img.packed_file and not img.filepath:
            missing_textures.append(f"{img.name} (unpacked in-memory image — pack or save before export)")
        elif not img.packed_file and img.filepath:
            abs_path = Path(bpy.path.abspath(img.filepath))
            if not abs_path.exists():
                missing_textures.append(f"{img.name} ({img.filepath})")
        elif w <= 0 or h <= 0:
            missing_textures.append(f"{img.name} (zero-sized/unloaded image)")

    # Only collect animations bound to non-excluded objects (not orphan bpy.data.actions)
    anim_names: set[str] = set()
    for obj in bpy.context.scene.objects:
        if obj.name in excluded_objs or not obj.animation_data:
            continue
        if obj.type == "MESH" and obj.hide_render:
            continue
        if obj.animation_data.action:
            anim_names.add(obj.animation_data.action.name)
        for track in obj.animation_data.nla_tracks:
            if track.name:
                anim_names.add(track.name)
            for strip in track.strips:
                if getattr(strip, "action", None):
                    anim_names.add(strip.action.name)
    animations = sorted(anim_names)

    world_bounds_size = (
        [round(max_pt.x - min_pt.x, 4), round(max_pt.y - min_pt.y, 4), round(max_pt.z - min_pt.z, 4)]
        if mesh_objects and math.isfinite(min_pt.x)
        else None
    )

    return {
        "all_object_names": sorted(all_object_names),
        "mesh_objects": mesh_objects,
        "world_bounds_size": world_bounds_size,
        "missing_texture_files": sorted(missing_textures),
        "max_texture_dim": max_tex_dim,
        "estimated_vram_mb": round(vram_bytes / (1024 * 1024), 2),
        "unbaked_procedural_materials": sorted(unbaked_procedural),
        "animations": animations,
    }


def _parse_expected_size(raw: str) -> tuple[float, float, float]:
    try:
        parts = [float(p.strip()) for p in raw.split(",")]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("--expected-size must be three positive numbers: W,D,H") from exc
    if len(parts) != 3 or any(p <= 0 or not math.isfinite(p) for p in parts):
        raise argparse.ArgumentTypeError("--expected-size must be three positive numbers: W,D,H")
    return (parts[0], parts[1], parts[2])


def parse_cli_args(argv: list[str]) -> argparse.Namespace:
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    parser = argparse.ArgumentParser(description="Audit a Blender scene against 30/60/90 gates.")
    parser.add_argument("--gate", type=int, choices=(30, 60, 90), required=True)
    parser.add_argument(
        "--expected-size",
        type=_parse_expected_size,
        default=None,
        help="Expected W,D,H in meters",
    )
    parser.add_argument("--size-tolerance", type=float, default=0.05)
    parser.add_argument("--max-triangles", type=int, default=None)
    parser.add_argument("--max-vram-mb", type=float, default=None)
    parser.add_argument("--max-texture-dim", type=int, default=None)
    parser.add_argument("--require-object", action="append", default=[])
    parser.add_argument("--require-animation", action="append", default=[])
    parser.add_argument("--allow-open-mesh", action="store_true")
    parser.add_argument("--exclude-collection", action="append", default=None)
    parser.add_argument("--output", type=Path, default=None)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_cli_args(sys.argv[1:] if argv is None else argv)
    exclude = (
        set(args.exclude_collection)
        if args.exclude_collection is not None
        else default_excluded_collections(args.gate)
    )

    metrics = _collect_blender_metrics(exclude)
    report = evaluate_gate(
        metrics,
        args.gate,
        expected_size=args.expected_size,
        size_tolerance=args.size_tolerance,
        max_triangles=args.max_triangles,
        max_vram_mb=args.max_vram_mb,
        max_texture_dim=args.max_texture_dim,
        require_objects=args.require_object or None,
        require_animations=args.require_animation or None,
        allow_open_mesh=args.allow_open_mesh,
    )

    text = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
