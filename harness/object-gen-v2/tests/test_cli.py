"""Smoke tests for object-gen-v2 verify, sheet, pack, and init-batch."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from objectgen_v2.cli import main

ROOT = Path(__file__).resolve().parent.parent
PALETTE = ROOT / "palettes" / "fable-city.json"
REFS = ROOT / "references"


class ObjectGenV2CliTest(unittest.TestCase):
    def test_verify_bundled_references_zero_violations(self) -> None:
        rc = main(["verify", str(REFS), "--palette", str(PALETTE)])
        self.assertEqual(rc, 0)

    def test_sheet_and_pack_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            qa_dir = t / "qa"
            self.assertEqual(main(["sheet", str(REFS), "--out", str(qa_dir), "--html"]), 0)
            self.assertTrue((qa_dir / "qa-sheet-1.png").exists())
            self.assertTrue((qa_dir / "gallery.html").exists())

            batch = t / "demo-batch"
            self.assertEqual(main(["init-batch", str(batch), "--palette", str(PALETTE)]), 0)
            ref_idx = json.loads((REFS / "index.json").read_text(encoding="utf-8"))
            spec_path = batch / "spec.json"
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            spec["piecesDir"] = str(REFS)
            spec["items"] = [
                {
                    "id": entry["id"],
                    "name": entry["name"],
                    "w": entry["w"],
                    "h": entry["h"],
                    "tags": entry["tags"],
                }
                for entry in ref_idx["references"]
            ]
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")

            pack_dir = t / "out-pack"
            self.assertEqual(main(["pack", str(spec_path), "--out", str(pack_dir)]), 0)
            manifest = json.loads((pack_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema"], "oprn-store-pack/1")
            self.assertEqual(len(manifest["content"]["tilesets"]["ts_demo-batch"]["structureKits"]), len(ref_idx["references"]))
            for blob in manifest["blobs"]:
                self.assertTrue((pack_dir / "blobs" / f"{blob['sha256']}.png").exists())

    def test_decal_ground_lower_layer_and_pure_black_rejection(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            batch = t / "nested" / "sub-batch"
            # Relative default palette from repo root resolves cleanly relative to spec.json
            self.assertEqual(main(["init-batch", str(batch)]), 0)
            spec_path = batch / "spec.json"
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            im = Image.open(REFS / "mc-c-campus-bench.png").convert("RGBA")
            im.save(batch / "pieces" / "mat-decal.png")
            spec["items"] = [{"id": "mat-decal", "name": "Mat Decal", "w": 2, "h": 1, "place": "ground"}]
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")

            pack_dir = t / "decal-pack"
            self.assertEqual(main(["pack", str(spec_path), "--out", str(pack_dir)]), 0)
            manifest = json.loads((pack_dir / "manifest.json").read_text(encoding="utf-8"))
            ts = manifest["content"]["tilesets"]["ts_sub-batch"]
            kit = ts["structureKits"][0]
            self.assertTrue(any(tid >= 0 for tid in kit["rows"][0]["tiles"]))
            self.assertEqual(kit["rows"][0]["upperTiles"], [-1, -1])
            self.assertTrue(all(all(p.values()) for p in ts["passability"]))

            # Pure #000000 sprite must be rejected during pack even if palette allows #000000
            black_pal = t / "black-pal.json"
            black_pal.write_text(json.dumps({"colors": ["#000000"]}), encoding="utf-8")
            Image.new("RGBA", (16, 16), (0, 0, 0, 255)).save(batch / "pieces" / "mat-decal.png")
            with self.assertRaises(ValueError):
                main(["pack", str(spec_path), "--out", str(t / "bad-pack"), "--palette", str(black_pal)])

    def test_low_contrast_terrain_verify_and_blocked_ground_pack(self) -> None:
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            calm = Image.new("RGBA", (16, 16), (0x6F, 0x6A, 0x7C, 255))
            calm.putpixel((2, 2), (0x85, 0x80, 0x8D, 255))
            calm_p = t / "calm.png"
            calm.save(calm_p)
            self.assertEqual(
                main(["verify", str(calm_p), "--palette", str(PALETTE), "--max-oklab-dl", "20.0", "--max-adj-dl", "3.2"]),
                0,
            )

            harsh = Image.new("RGBA", (16, 16), (0x1C, 0x1C, 0x2C, 255))
            harsh.putpixel((2, 2), (0xCD, 0xD2, 0xD0, 255))
            harsh_p = t / "harsh.png"
            harsh.save(harsh_p)
            self.assertEqual(
                main(["verify", str(harsh_p), "--palette", str(PALETTE), "--max-oklab-dl", "20.0"]),
                1,
            )

            batch = t / "lake-batch"
            self.assertEqual(main(["init-batch", str(batch), "--palette", str(PALETTE)]), 0)
            calm.save(batch / "pieces" / "lake.png")
            spec_path = batch / "spec.json"
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            spec["items"] = [{"id": "lake", "name": "Lake", "w": 1, "h": 1, "place": "ground", "passage": "blocked"}]
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
            pack_dir = t / "lake-pack"
            self.assertEqual(main(["pack", str(spec_path), "--out", str(pack_dir)]), 0)
            manifest = json.loads((pack_dir / "manifest.json").read_text(encoding="utf-8"))
            ts = manifest["content"]["tilesets"]["ts_lake-batch"]
            self.assertEqual(ts["tileMeta"][0]["defaultLayer"], "lower")
            self.assertEqual(ts["tileMeta"][0]["passage"], "blocked")
            self.assertFalse(any(ts["passability"][0].values()))

            # Ground item with explicit `block` coordinates (no `passage: blocked`) also emits blocked lower cells
            spec["items"] = [{"id": "lake", "name": "LakeBlock", "w": 1, "h": 1, "place": "ground", "block": [[0, 0]]}]
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
            pack_dir2 = t / "lake-block-pack"
            self.assertEqual(main(["pack", str(spec_path), "--out", str(pack_dir2)]), 0)
            mf2 = json.loads((pack_dir2 / "manifest.json").read_text(encoding="utf-8"))
            ts2 = mf2["content"]["tilesets"]["ts_lake-batch"]
            self.assertEqual(ts2["tileMeta"][0]["defaultLayer"], "lower")
            self.assertEqual(ts2["tileMeta"][0]["passage"], "blocked")
            self.assertFalse(any(ts2["passability"][0].values()))

    def test_urban_scale_classes_enforced_in_verify_and_pack(self) -> None:
        self.assertEqual(
            main(["verify", str(REFS / "mc-prop-kr-porter-blue-r.png"), "--palette", str(PALETTE), "--urban-class", "truck-side"]),
            0,
        )
        self.assertEqual(
            main(["verify", str(REFS / "mc-prop-kr-porter-nose.png"), "--palette", str(PALETTE), "--urban-class", "truck-nose"]),
            0,
        )
        self.assertEqual(
            main(["verify", str(REFS / "mc-c-city-tree-keyaki.png"), "--palette", str(PALETTE), "--urban-class", "tree-boulevard"]),
            0,
        )
        # Mismatched class (5x2 truck checked as 4x2 car-side) must fail
        self.assertEqual(
            main(["verify", str(REFS / "mc-prop-kr-porter-blue-r.png"), "--palette", str(PALETTE), "--urban-class", "car-side"]),
            1,
        )

    def test_verify_terrain_shared_seam_and_vqa_receipt_gate(self) -> None:
        from PIL import Image
        from objectgen_v2.palette import pixel_sha256
        from objectgen_v2.terrain import BasinRimSpec, render_dual_context_qa_card, synthesize_basin_47

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # Valid 64x64 shared-seam terrain: 8px stone courses (2 courses/tile) with matching 16-periodic borders
            good = Image.new("RGBA", (64, 64), (0x76, 0x70, 0x84, 255))
            for ty in range(4):
                for tx in range(4):
                    ox, oy = tx * 16, ty * 16
                    for ly in range(16):
                        for lx in range(16):
                            if ly in (3, 11):
                                good.putpixel((ox + lx, oy + ly), (0x5A, 0x54, 0x6C, 255))
                            elif ly in (4, 12) and 2 <= lx <= 13:
                                good.putpixel((ox + lx, oy + ly), (0x94, 0x8E, 0x98, 255))
                            elif lx in (5 if (3 <= ly < 11) else 11,):
                                good.putpixel((ox + lx, oy + ly), (0x5A, 0x54, 0x6C, 255))
                    # Interior per-subcell variation well inside (2..13, 2..13)
                    good.putpixel((ox + 3 + tx, oy + 6 + (ty % 3)), (0x5A, 0x54, 0x6C, 255))
                    good.putpixel((ox + 10 - tx, oy + 13 + (ty % 2)), (0x94, 0x8E, 0x98, 255))
            good_p = t / "ter-good.png"
            good.save(good_p)
            self.assertEqual(main(["verify-terrain", str(good_p), "--palette", str(PALETTE)]), 0)

            # Broken 4x-squished b00 vs smooth interior must fail b00_body_grad_ratio / seam check
            bad = Image.new("RGBA", (64, 64), (0x6F, 0x6A, 0x7C, 255))
            for y in range(16):
                for x in range(16):
                    if (x + y) % 2 == 0:
                        bad.putpixel((x, y), (0x85, 0x80, 0x8D, 255))
            for ty in range(4):
                for tx in range(4):
                    if (tx, ty) != (0, 0):
                        bad.putpixel((tx * 16 + 5 + tx, ty * 16 + 5 + ty), (0x85, 0x80, 0x8D, 255))
            bad_p = t / "ter-squished.png"
            bad.save(bad_p)
            self.assertEqual(main(["verify-terrain", str(bad_p), "--palette", str(PALETTE)]), 1)

            # Basin synthesizer + dual-context QA card + SHA-bound Carbon 4 Medium VQA receipt check
            rim = BasinRimSpec(
                lip_light=(0xA0, 0x9B, 0xA1, 255),
                lip_mid=(0x85, 0x80, 0x8D, 255),
                lip_dark=(0x4C, 0x4A, 0x5A, 255),
                face_top=(0x6F, 0x6A, 0x7C, 255),
                face_mid=(0x61, 0x5F, 0x6E, 255),
                face_dark=(0x3A, 0x38, 0x48, 255),
                waterline=(0x27, 0x26, 0x36, 255),
                foam=(0xC4, 0xCA, 0xD6, 255),
            )
            cells, bodies = synthesize_basin_47(good, rim, frame_idx=0)
            self.assertEqual(len(cells), 47)
            self.assertEqual(len(bodies), 16)
            bg = Image.new("RGBA", (16, 16), (0x4B, 0x8C, 0x3C, 255))
            card = render_dual_context_qa_card("ter-good", "Test Basin", [(cells, bodies)], bg, bg)
            card_p = t / "qa-card.png"
            card.save(card_p)

            manifest_p = t / "manifest.json"
            manifest_p.write_text(
                json.dumps({"terrains": [{"id": "ter-good", "qaCard": "qa-card.png"}]}),
                encoding="utf-8",
            )
            vqa_p = t / "vqa.json"
            vqa_p.write_text(
                json.dumps(
                    {
                        "model": "gemini-4-carbon (thought_level: medium)",
                        "items": [{"id": "ter-good", "verdict": "PASS", "score": 8.5, "sha256": pixel_sha256(card_p)}],
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(good_p),
                        "--palette",
                        str(PALETTE),
                        "--manifest",
                        str(manifest_p),
                        "--require-vqa",
                        str(vqa_p),
                    ]
                ),
                0,
            )
            # Stale SHA must fail
            vqa_p.write_text(
                json.dumps(
                    {
                        "model": "gemini-4-carbon (thought_level: medium)",
                        "items": [{"id": "ter-good", "verdict": "PASS", "score": 9.0, "sha256": "deadbeef"}],
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(good_p),
                        "--palette",
                        str(PALETTE),
                        "--manifest",
                        str(manifest_p),
                        "--require-vqa",
                        str(vqa_p),
                    ]
                ),
                1,
            )


if __name__ == "__main__":
    unittest.main()
