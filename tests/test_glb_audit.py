"""Behavioral tests for skills/3d-verify/scripts/glb_audit.py."""

from __future__ import annotations

import importlib.util
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLB_AUDIT_PATH = ROOT / "skills" / "3d-verify" / "scripts" / "glb_audit.py"

spec = importlib.util.spec_from_file_location("glb_audit", GLB_AUDIT_PATH)
assert spec and spec.loader
glb_audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(glb_audit)


def _pad4(data: bytes, pad_byte: bytes) -> bytes:
    rem = len(data) % 4
    return data if rem == 0 else data + pad_byte * (4 - rem)


def build_glb(gltf: dict, bin_data: bytes = b"") -> bytes:
    """Pack a glTF JSON dict and optional BIN buffer into a valid GLB 2.0 payload."""
    json_bytes = _pad4(json.dumps(gltf).encode("utf-8"), b" ")
    chunks = struct.pack("<II", len(json_bytes), glb_audit.CHUNK_JSON) + json_bytes
    if bin_data:
        bin_padded = _pad4(bin_data, b"\x00")
        chunks += struct.pack("<II", len(bin_padded), glb_audit.CHUNK_BIN) + bin_padded
    total_len = 12 + len(chunks)
    header = struct.pack("<4sII", glb_audit.GLB_MAGIC, 2, total_len)
    return header + chunks


def make_png(width: int, height: int) -> bytes:
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return glb_audit.PNG_MAGIC + struct.pack(">I4s", 13, b"IHDR") + ihdr_data + b"\x00\x00\x00\x00"


def make_jpeg(width: int, height: int) -> bytes:
    # SOF0 segment: precision(1) + height(2) + width(2) + components(1) + 1 component spec(3)
    payload = struct.pack(">BHHB", 8, height, width, 3) + b"\x01\x11\x00"
    seg = b"\xff\xc0" + struct.pack(">H", len(payload) + 2) + payload
    return b"\xff\xd8" + seg + b"\xff\xd9"


def make_webp_vp8(width: int, height: int) -> bytes:
    frame_hdr = b"\x00\x00\x00" + b"\x9d\x01\x2a" + struct.pack("<HH", width, height)
    body = b"WEBP" + b"VP8 " + struct.pack("<I", len(frame_hdr)) + frame_hdr
    return b"RIFF" + struct.pack("<I", len(body)) + body


def make_webp_vp8x(width: int, height: int) -> bytes:
    body = b"WEBP" + b"VP8X" + struct.pack("<I", 10) + b"\x00\x00\x00\x00"
    body += (width - 1).to_bytes(3, "little") + (height - 1).to_bytes(3, "little")
    return b"RIFF" + struct.pack("<I", len(body)) + body


def make_webp_vp8l(width: int, height: int) -> bytes:
    bits = ((width - 1) & 0x3FFF) | (((height - 1) & 0x3FFF) << 14)
    chunk = b"\x2f" + struct.pack("<I", bits) + b"\x00"
    body = b"WEBP" + b"VP8L" + struct.pack("<I", len(chunk)) + chunk
    return b"RIFF" + struct.pack("<I", len(body)) + body


def make_ktx2(width: int, height: int) -> bytes:
    header_rest = struct.pack("<IIIIII", 0, 1, width, height, 0, 1)
    return glb_audit.KTX2_MAGIC + header_rest


def base_gltf(tri_count: int = 100) -> dict:
    return {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "Hero_Body", "mesh": 0}],
        "meshes": [
            {
                "name": "HeroMesh",
                "primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}],
            }
        ],
        "materials": [{"name": "BrushedMetal"}],
        "accessors": [
            {"count": tri_count * 2, "type": "VEC3", "componentType": 5126},
            {"count": tri_count * 3, "type": "SCALAR", "componentType": 5123},
        ],
        "animations": [{"name": "OpenLid"}],
    }


class TestGlbAudit(unittest.TestCase):
    def test_valid_glb_passes_contract_and_budgets(self) -> None:
        png = make_png(1024, 1024)
        gltf = base_gltf(tri_count=1200)
        gltf["bufferViews"] = [{"buffer": 0, "byteOffset": 0, "byteLength": len(png)}]
        gltf["images"] = [{"name": "BaseColor", "mimeType": "image/png", "bufferView": 0}]
        data = build_glb(gltf, png)

        report = glb_audit.audit_glb_bytes(
            data,
            max_triangles=5000,
            max_draw_calls=4,
            max_mb=1.0,
            max_vram_mb=10.0,
            max_texture_dim=1024,
            require_nodes=["Hero_Body"],
            require_animations=["OpenLid"],
            allow_extensions=[],
        )

        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["metrics"]["scene_triangles"], 1200)
        self.assertEqual(report["metrics"]["estimated_draw_calls"], 1)
        self.assertEqual(report["metrics"]["max_texture_dim"], 1024)
        # 1024 * 1024 * 4 * (4/3) / 1MiB = 5.33 MB
        self.assertAlmostEqual(report["metrics"]["estimated_gpu_vram_mb"], 5.33, places=2)

    def test_empty_mesh_glb_fails(self) -> None:
        data = build_glb({"asset": {"version": "2.0"}, "scenes": [{"nodes": []}], "nodes": [], "meshes": []})
        report = glb_audit.audit_glb_bytes(data)
        self.assertFalse(report["ok"])
        self.assertTrue(any("zero mesh primitives" in err for err in report["errors"]))

    def test_malformed_glb_fails_cleanly(self) -> None:
        self.assertFalse(glb_audit.audit_glb_bytes(b"short")["ok"])
        self.assertFalse(glb_audit.audit_glb_bytes(b"NOPE" + b"\x00" * 20)["ok"])
        # Valid magic/version 2, but truncated length
        truncated = struct.pack("<4sII", b"glTF", 2, 500) + b"\x00" * 8
        report = glb_audit.audit_glb_bytes(truncated)
        self.assertFalse(report["ok"])
        self.assertTrue(any("Truncated" in err for err in report["errors"]))

    def test_image_dimension_parsers_and_ktx2_vram(self) -> None:
        self.assertEqual(glb_audit.parse_image_dimensions(make_png(512, 256)), (512, 256, "png"))
        self.assertEqual(glb_audit.parse_image_dimensions(make_jpeg(640, 480)), (640, 480, "jpeg"))
        self.assertEqual(glb_audit.parse_image_dimensions(make_webp_vp8(800, 600)), (800, 600, "webp"))
        self.assertEqual(glb_audit.parse_image_dimensions(make_webp_vp8x(2048, 1024)), (2048, 1024, "webp"))
        self.assertEqual(glb_audit.parse_image_dimensions(make_webp_vp8l(300, 200)), (300, 200, "webp"))
        self.assertEqual(glb_audit.parse_image_dimensions(make_ktx2(2048, 2048)), (2048, 2048, "ktx2"))

        ktx2 = make_ktx2(2048, 2048)
        gltf = base_gltf(tri_count=100)
        gltf["bufferViews"] = [{"buffer": 0, "byteOffset": 0, "byteLength": len(ktx2)}]
        gltf["images"] = [
            {"name": "AlbedoKTX", "mimeType": "image/ktx2", "bufferView": 0},
            {"name": "StrayExternal", "uri": "../textures/external.png"},
        ]
        report = glb_audit.audit_glb_bytes(build_glb(gltf, ktx2))
        self.assertTrue(report["ok"])
        self.assertTrue(report["metrics"]["textures"][0]["gpu_compressed"])
        # 2048 * 2048 * 1 * (4/3) / 1MiB = 5.33 MB (1/4 of uncompressed RGBA8)
        self.assertAlmostEqual(report["metrics"]["estimated_gpu_vram_mb"], 5.33, places=2)
        self.assertTrue(any("external URI" in w for w in report["warnings"]))

    def test_contract_and_extension_violations_fail(self) -> None:
        gltf = base_gltf(tri_count=20000)
        gltf["extensionsRequired"] = ["KHR_draco_mesh_compression"]
        report = glb_audit.audit_glb_bytes(
            build_glb(gltf),
            max_triangles=10000,
            require_nodes=["Hero_Body", "Knob_Volume"],
            require_animations=["OpenLid", "SpinDial"],
            allow_extensions=[],
        )
        self.assertFalse(report["ok"])
        joined = "\n".join(report["errors"])
        self.assertIn("Knob_Volume", joined)
        self.assertIn("SpinDial", joined)
        self.assertIn("KHR_draco_mesh_compression", joined)
        self.assertIn("Triangle count 20000 exceeds budget 10000", joined)

    def test_gpu_instancing_and_efficiency_warnings(self) -> None:
        gltf = base_gltf(tri_count=50)
        # Add an instanced node (10 instances, 1 draw call)
        gltf["accessors"].append({"count": 10, "type": "VEC3", "componentType": 5126})
        gltf["nodes"] = [
            {
                "name": "Bolts_Instanced",
                "mesh": 0,
                "extensions": {"EXT_mesh_gpu_instancing": {"attributes": {"TRANSLATION": 2}}},
            }
        ]
        gltf["materials"] = [{"name": "GlassCover", "alphaMode": "BLEND", "doubleSided": True}]
        report = glb_audit.audit_glb_bytes(build_glb(gltf))
        self.assertTrue(report["ok"])
        self.assertEqual(report["metrics"]["estimated_draw_calls"], 1)
        self.assertEqual(report["metrics"]["scene_triangles"], 500)
        self.assertEqual(report["metrics"]["gpu_instanced_nodes"], 1)
        self.assertEqual(report["metrics"]["blend_materials"], ["GlassCover"])
        self.assertEqual(report["metrics"]["double_sided_materials"], ["GlassCover"])
        self.assertGreaterEqual(len(report["warnings"]), 2)

    def test_unjoined_same_material_cluster_warns(self) -> None:
        gltf = base_gltf(tri_count=10)
        gltf["nodes"] = [{"name": f"Part_{i}", "mesh": 0} for i in range(5)]
        gltf["scenes"] = [{"nodes": list(range(5))}]
        report = glb_audit.audit_glb_bytes(build_glb(gltf), max_draw_calls=10)
        self.assertTrue(report["ok"])
        self.assertEqual(report["metrics"]["estimated_draw_calls"], 5)
        self.assertTrue(any("share the same material" in w for w in report["warnings"]))

    def test_cli_exit_codes_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            glb_path = Path(tmp) / "asset.glb"
            out_path = Path(tmp) / "report.json"
            glb_path.write_bytes(build_glb(base_gltf(tri_count=200)))

            ok_proc = subprocess.run(
                [
                    sys.executable,
                    str(GLB_AUDIT_PATH),
                    str(glb_path),
                    "--max-triangles",
                    "500",
                    "--require-node",
                    "Hero_Body",
                    "--output",
                    str(out_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stderr)
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertTrue(saved["ok"])

            fail_proc = subprocess.run(
                [sys.executable, str(GLB_AUDIT_PATH), str(glb_path), "--max-triangles", "50"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(fail_proc.returncode, 1)


if __name__ == "__main__":
    unittest.main()
