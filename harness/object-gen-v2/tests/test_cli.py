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


if __name__ == "__main__":
    unittest.main()
