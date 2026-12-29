#!/usr/bin/env python3
"""Headless Blender Cycles CPU multi-view renderer for visual 3D QA."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

SUPPORTED_VIEWS = ("front", "back", "right", "left", "top", "hero")


def default_excluded_collections(clay: bool) -> set[str]:
    """Return collections excluded from QA renders by default."""
    if clay:
        return {"COL_Reference", "COL_Collision"}
    return {"COL_Reference", "COL_Blockout", "COL_Collision"}


def compute_camera_framing(
    bbox_min: tuple[float, float, float],
    bbox_max: tuple[float, float, float],
    view: str,
    *,
    fov_deg: float = 40.0,
    margin: float = 1.25,
) -> dict[str, Any]:
    """Compute deterministic camera position, target, projection, and clip range."""
    if view not in SUPPORTED_VIEWS:
        raise ValueError(f"Unsupported view {view!r}; expected one of {SUPPORTED_VIEWS}")

    cx = (bbox_min[0] + bbox_max[0]) * 0.5
    cy = (bbox_min[1] + bbox_max[1]) * 0.5
    cz = (bbox_min[2] + bbox_max[2]) * 0.5
    dx = max(bbox_max[0] - bbox_min[0], 1e-3)
    dy = max(bbox_max[1] - bbox_min[1], 1e-3)
    dz = max(bbox_max[2] - bbox_min[2], 1e-3)
    radius = max(math.sqrt(dx * dx + dy * dy + dz * dz) * 0.5, 0.05)

    half_fov = math.radians(fov_deg * 0.5)
    persp_dist = (radius * margin) / math.sin(half_fov)
    ortho_dist = radius * 3.0

    if view == "front":
        pos = (cx, cy - ortho_dist, cz)
        ortho_scale = max(dx, dz) * margin
        camera_type = "ORTHO"
    elif view == "back":
        pos = (cx, cy + ortho_dist, cz)
        ortho_scale = max(dx, dz) * margin
        camera_type = "ORTHO"
    elif view == "right":
        pos = (cx + ortho_dist, cy, cz)
        ortho_scale = max(dy, dz) * margin
        camera_type = "ORTHO"
    elif view == "left":
        pos = (cx - ortho_dist, cy, cz)
        ortho_scale = max(dy, dz) * margin
        camera_type = "ORTHO"
    elif view == "top":
        pos = (cx, cy - 1e-4, cz + ortho_dist)
        ortho_scale = max(dx, dy) * margin
        camera_type = "ORTHO"
    else:  # hero 3/4 view (azimuth ~35 deg from -Y toward +X, elevation ~25 deg)
        az = math.radians(35.0)
        el = math.radians(25.0)
        horiz = persp_dist * math.cos(el)
        pos = (
            cx + horiz * math.sin(az),
            cy - horiz * math.cos(az),
            cz + persp_dist * math.sin(el),
        )
        ortho_scale = None
        camera_type = "PERSP"

    dist = math.dist(pos, (cx, cy, cz))
    clip_start = max(radius / 1000.0, 0.001)
    clip_end = max(dist + radius * 10.0, 100.0)

    return {
        "view": view,
        "camera_type": camera_type,
        "location": [round(v, 5) for v in pos],
        "target": [round(v, 5) for v in (cx, cy, cz)],
        "ortho_scale": round(ortho_scale, 5) if ortho_scale is not None else None,
        "fov_deg": fov_deg,
        "clip_start": round(clip_start, 5),
        "clip_end": round(clip_end, 3),
        "radius": round(radius, 5),
    }


def parse_cli_args(argv: list[str]) -> argparse.Namespace:
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    parser = argparse.ArgumentParser(description="Render multi-view headless Cycles CPU previews.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory outside git for PNGs")
    parser.add_argument(
        "--views",
        type=str,
        default="front,right,back,top,hero",
        help=f"Comma-separated views from {','.join(SUPPORTED_VIEWS)}",
    )
    parser.add_argument("--res", type=int, default=768, help="Square resolution in pixels")
    parser.add_argument("--samples", type=int, default=24, help="Cycles CPU sample count")
    parser.add_argument("--clay", action="store_true", help="Override all meshes with neutral clay material")
    parser.add_argument("--use-scene-lights", action="store_true", help="Keep scene lights and world HDRI")
    parser.add_argument("--exclude-collection", action="append", default=None)
    return parser.parse_args(argv)


def _render_in_blender(args: argparse.Namespace, views: list[str]) -> dict[str, Any]:
    import bpy  # type: ignore[import-not-found]
    from mathutils import Vector  # type: ignore[import-not-found]

    scene = bpy.context.scene
    exclude = (
        set(args.exclude_collection)
        if args.exclude_collection is not None
        else default_excluded_collections(args.clay)
    )

    excluded_objs: set[str] = set()
    for col in bpy.data.collections:
        if col.name in exclude:
            col.hide_render = True
            for obj in col.all_objects:
                excluded_objs.add(obj.name)

    depsgraph = bpy.context.evaluated_depsgraph_get()
    min_pt = Vector((math.inf, math.inf, math.inf))
    max_pt = Vector((-math.inf, -math.inf, -math.inf))
    target_meshes = [
        o for o in scene.objects
        if o.type == "MESH" and o.name not in excluded_objs and not o.hide_render
    ]
    if not target_meshes:
        raise RuntimeError("No renderable mesh objects found outside excluded collections")

    for obj in target_meshes:
        eval_obj = obj.evaluated_get(depsgraph)
        for corner in eval_obj.bound_box:
            wc = eval_obj.matrix_world @ Vector(corner)
            min_pt.x = min(min_pt.x, wc.x)
            min_pt.y = min(min_pt.y, wc.y)
            min_pt.z = min(min_pt.z, wc.z)
            max_pt.x = max(max_pt.x, wc.x)
            max_pt.y = max(max_pt.y, wc.y)
            max_pt.z = max(max_pt.z, wc.z)

    # Configure headless Cycles CPU + OpenImageDenoise (avoid OPTIX crash on CPU-only VMs)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = max(4, args.samples)
    scene.cycles.use_adaptive_sampling = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.use_denoising = True
    except Exception:
        scene.cycles.use_denoising = False

    scene.render.resolution_x = args.res
    scene.render.resolution_y = args.res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    if args.clay:
        clay = bpy.data.materials.new(name="__QA_Clay__")
        clay.use_nodes = True
        bsdf = next((n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.62, 0.62, 0.64, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.55
        bpy.context.view_layer.material_override = clay

    has_lights = any(o.type == "LIGHT" and not o.hide_render for o in scene.objects)
    if not args.use_scene_lights or not has_lights:
        # Hide existing scene lights so the QA studio rig does not double-light the render
        for obj in scene.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        center = (min_pt + max_pt) * 0.5
        radius = max((max_pt - min_pt).length * 0.5, 0.25)
        light_specs = [
            ("__QA_Key__", (radius * 2.5, -radius * 2.5, radius * 2.8), 60.0 * radius * radius, radius * 1.2),
            ("__QA_Fill__", (-radius * 2.8, -radius * 1.6, radius * 1.4), 22.0 * radius * radius, radius * 1.8),
            ("__QA_Rim__", (0.0, radius * 2.8, radius * 2.2), 30.0 * radius * radius, radius * 1.2),
        ]
        for lname, offset, energy, size in light_specs:
            ldata = bpy.data.lights.new(name=lname, type="AREA")
            ldata.energy = energy
            ldata.size = size
            lobj = bpy.data.objects.new(name=lname, object_data=ldata)
            lobj.location = center + Vector(offset)
            direction = center - lobj.location
            lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
            scene.collection.objects.link(lobj)

    if not args.use_scene_lights or scene.world is None:
        # Assign a clean QA world so linked HDRIs on the existing world are overridden cleanly
        qa_world = bpy.data.worlds.new("__QA_World__")
        qa_world.use_nodes = True
        bg = next((n for n in qa_world.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg:
            bg.inputs["Color"].default_value = (0.14, 0.15, 0.17, 1.0)
            bg.inputs["Strength"].default_value = 0.7
        scene.world = qa_world

    cam_data = bpy.data.cameras.new("__QA_Camera__")
    cam_obj = bpy.data.objects.new("__QA_Camera__", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rendered: list[dict[str, Any]] = []

    bbox_min = (min_pt.x, min_pt.y, min_pt.z)
    bbox_max = (max_pt.x, max_pt.y, max_pt.z)

    for view in views:
        framing = compute_camera_framing(bbox_min, bbox_max, view)
        cam_data.type = framing["camera_type"]
        if framing["camera_type"] == "ORTHO":
            cam_data.ortho_scale = framing["ortho_scale"]
        else:
            cam_data.angle = math.radians(framing["fov_deg"])
        cam_data.clip_start = framing["clip_start"]
        cam_data.clip_end = framing["clip_end"]
        cam_obj.location = Vector(framing["location"])
        direction = Vector(framing["target"]) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

        suffix = "_clay" if args.clay else ""
        out_path = args.output_dir / f"view_{view}{suffix}.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        rendered.append({"view": view, "path": str(out_path), "framing": framing})

    manifest = {
        "ok": True,
        "clay": args.clay,
        "resolution": args.res,
        "samples": args.samples,
        "renders": rendered,
    }
    (args.output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    args = parse_cli_args(sys.argv[1:] if argv is None else argv)
    views = [v.strip() for v in args.views.split(",") if v.strip()]
    invalid = [v for v in views if v not in SUPPORTED_VIEWS]
    if invalid or not views:
        print(json.dumps({"ok": False, "error": f"Invalid views {invalid}; supported: {SUPPORTED_VIEWS}"}))
        return 1

    manifest = _render_in_blender(args, views)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
