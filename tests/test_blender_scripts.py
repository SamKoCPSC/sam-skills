"""Unit tests for pure-Python logic in blender_audit.py and blender_render_views.py."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "skills" / "3d-verify" / "scripts"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


blender_audit = _load_module("blender_audit", SCRIPTS_DIR / "blender_audit.py")
blender_render = _load_module("blender_render_views", SCRIPTS_DIR / "blender_render_views.py")


def clean_metrics() -> dict:
    return {
        "all_object_names": ["Speaker_Body", "Dial_Pivot"],
        "mesh_objects": [
            {
                "name": "Speaker_Body",
                "scale": [1.0, 1.0, 1.0],
                "evaluated_triangles": 4200,
                "non_manifold_edges": 0,
                "loose_verts": 0,
                "loose_edges": 0,
                "interior_faces": 0,
                "degenerate_faces": 0,
                "ngon_faces": 0,
                "has_uv": True,
                "max_subsurf_level": 1,
                "materials": ["CeramicIvory"],
                "has_double_sided_material": False,
                "is_linked_instance": False,
            }
        ],
        "world_bounds_size": [0.18, 0.18, 0.24],
        "missing_texture_files": [],
        "max_texture_dim": 1024,
        "estimated_vram_mb": 10.67,
        "unbaked_procedural_materials": [],
        "animations": ["TurnDial"],
    }


class TestBlenderAudit(unittest.TestCase):
    def test_gate_30_passes_clean_blockout(self) -> None:
        m = clean_metrics()
        # Gate 30 does not require UVs yet
        m["mesh_objects"][0]["has_uv"] = False
        report = blender_audit.evaluate_gate(
            m,
            30,
            expected_size=(0.18, 0.18, 0.24),
            size_tolerance=0.01,
            require_objects=["Speaker_Body", "Dial_Pivot"],
        )
        self.assertTrue(report["ok"], report["errors"])

    def test_gate_30_catches_bounds_and_scale_issues(self) -> None:
        m = clean_metrics()
        m["mesh_objects"][0]["scale"] = [1.0, 1.0, -1.0]
        m["world_bounds_size"] = [1.5, 0.18, 0.24]
        report = blender_audit.evaluate_gate(
            m,
            30,
            expected_size=(0.18, 0.18, 0.24),
            size_tolerance=0.02,
            require_objects=["Missing_Anchor"],
        )
        self.assertFalse(report["ok"])
        joined = "\n".join(report["errors"])
        self.assertIn("Negative scale", joined)
        self.assertIn("Bounds X=", joined)
        self.assertIn("Missing_Anchor", joined)

    def test_gate_60_catches_topology_uv_and_efficiency_flags(self) -> None:
        m = clean_metrics()
        m["mesh_objects"] = [
            {
                "name": f"Bolt_{i}",
                "scale": [1.0, 1.0, 1.0],
                "evaluated_triangles": 1500,
                "non_manifold_edges": 3 if i == 0 else 0,
                "loose_verts": 1 if i == 1 else 0,
                "loose_edges": 0,
                "interior_faces": 2 if i == 2 else 0,
                "degenerate_faces": 1 if i == 3 else 0,
                "ngon_faces": 4 if i == 0 else 0,
                "has_uv": i != 0,
                "max_subsurf_level": 3 if i == 0 else 0,
                "materials": ["Steel"],
                "has_double_sided_material": i == 1,
                "is_linked_instance": False,
            }
            for i in range(4)
        ]
        report = blender_audit.evaluate_gate(
            m, 60, max_triangles=5000, require_animations=["TurnDial", "MissingClip"]
        )
        self.assertFalse(report["ok"])
        err_text = "\n".join(report["errors"])
        warn_text = "\n".join(report["warnings"])
        self.assertIn("Non-manifold edges", err_text)
        self.assertIn("Loose vertices", err_text)
        self.assertIn("Interior faces", err_text)
        self.assertIn("missing UV maps", err_text)
        self.assertIn("exceeds budget 5000", err_text)
        self.assertIn("MissingClip", err_text)
        self.assertIn("Subdivision Surface", warn_text)
        self.assertIn("N-gons", warn_text)
        self.assertIn("double-sided", warn_text)
        self.assertIn("4+ separate uninstanced meshes", warn_text)

    def test_gate_90_checks_textures_vram_and_procedural_nodes(self) -> None:
        m = clean_metrics()
        m["missing_texture_files"] = ["WoodAlbedo (//textures/wood.png)"]
        m["max_texture_dim"] = 4096
        m["estimated_vram_mb"] = 89.3
        m["unbaked_procedural_materials"] = ["NoiseMetal"]
        report = blender_audit.evaluate_gate(m, 90, max_vram_mb=48.0, max_texture_dim=2048)
        self.assertFalse(report["ok"])
        err_text = "\n".join(report["errors"])
        self.assertIn("Missing or unpacked/unloaded texture images", err_text)
        self.assertIn("exceeds budget 48.00 MB", err_text)
        self.assertIn("4096px exceeds budget 2048px", err_text)
        self.assertTrue(any("Cycles procedural nodes" in w for w in report["warnings"]))

    def test_default_exclusions_and_unbaked_mix_nodes(self) -> None:
        self.assertIn("COL_Collision", blender_audit.default_excluded_collections(30))
        self.assertIn("COL_Collision", blender_audit.default_excluded_collections(60))
        self.assertNotIn("COL_Blockout", blender_audit.default_excluded_collections(30))
        self.assertIn("COL_Blockout", blender_audit.default_excluded_collections(60))
        self.assertIn("COL_Collision", blender_render.default_excluded_collections(clay=True))
        self.assertIn("COL_Collision", blender_render.default_excluded_collections(clay=False))
        self.assertIn("MIX", blender_audit.UNBAKED_CYCLES_NODES)
        self.assertIn("MIX_RGB", blender_audit.UNBAKED_CYCLES_NODES)

    def test_blender_cli_arg_parsing_after_double_dash_and_validation(self) -> None:
        args = blender_audit.parse_cli_args(
            [
                "--background",
                "asset.blend",
                "--",
                "--gate",
                "60",
                "--max-triangles",
                "12000",
                "--expected-size",
                "0.2,0.3,0.4",
            ]
        )
        self.assertEqual(args.gate, 60)
        self.assertEqual(args.max_triangles, 12000)
        self.assertEqual(args.expected_size, (0.2, 0.3, 0.4))

        import contextlib
        import io

        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ctx:
            blender_audit.parse_cli_args(["--gate", "30", "--expected-size", "bad,size"])
        self.assertEqual(ctx.exception.code, 2)


class TestBlenderRenderFraming(unittest.TestCase):
    def test_ortho_and_hero_framing_math(self) -> None:
        bbox_min = (1.0, 2.0, 0.0)
        bbox_max = (3.0, 4.0, 2.0)

        front = blender_render.compute_camera_framing(bbox_min, bbox_max, "front")
        self.assertEqual(front["camera_type"], "ORTHO")
        self.assertEqual(front["target"], [2.0, 3.0, 1.0])
        self.assertLess(front["location"][1], 3.0)
        self.assertGreater(front["ortho_scale"], 2.0)
        self.assertLess(front["clip_start"], front["clip_end"])

        hero = blender_render.compute_camera_framing(bbox_min, bbox_max, "hero")
        self.assertEqual(hero["camera_type"], "PERSP")
        self.assertIsNone(hero["ortho_scale"])
        self.assertGreater(hero["location"][0], 2.0)
        self.assertLess(hero["location"][1], 3.0)
        self.assertGreater(hero["location"][2], 1.0)

    def test_invalid_view_raises(self) -> None:
        with self.assertRaises(ValueError):
            blender_render.compute_camera_framing((0, 0, 0), (1, 1, 1), "isometric_invalid")


if __name__ == "__main__":
    unittest.main()
