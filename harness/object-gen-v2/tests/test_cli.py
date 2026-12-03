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
        from objectgen_v2.terrain import (
            BasinRimSpec,
            CANON_47,
            compute_terrain_cells_digest,
            render_composite_test_patch,
            render_dual_context_qa_card,
            synthesize_basin_47,
            verify_vqa_receipts,
        )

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

            # Isolated sample at (10, 0) in render_composite_test_patch must select mask 0
            sentinel_cells = dict(cells)
            sentinel_cells[0] = Image.new("RGBA", (16, 16), (0xDB, 0x35, 0x3A, 255))
            patch = render_composite_test_patch(sentinel_cells, bodies, bg)
            self.assertEqual(patch.getpixel((10 * 16 + 8, 8)), (0xDB, 0x35, 0x3A, 255))

            # Single-pixel border mismatch in b15 must fail exact shared-seam border check
            one_px_border_bad = good.copy()
            one_px_border_bad.putpixel((3 * 16 + 0, 3 * 16 + 7), (0x85, 0x80, 0x8D, 255))
            border_bad_p = t / "ter-border-1px.png"
            one_px_border_bad.save(border_bad_p)
            self.assertEqual(main(["verify-terrain", str(border_bad_p), "--palette", str(PALETTE)]), 1)

            # Filename containing 'water' must NOT bypass dry ground contrast caps unless --liquid / liquid manifest
            high_contrast_dry = good.copy()
            high_contrast_dry.putpixel((4, 6), (0x1C, 0x1C, 0x2C, 255))
            high_contrast_dry.putpixel((5, 6), (0xEE, 0xF2, 0xF2, 255))
            waterfront_p = t / "waterfront-plaza.png"
            high_contrast_dry.save(waterfront_p)
            self.assertEqual(main(["verify-terrain", str(waterfront_p), "--palette", str(PALETTE)]), 1)
            self.assertEqual(main(["verify-terrain", str(waterfront_p), "--liquid", "--palette", str(PALETTE)]), 0)

            # Write cells so cellsSha256 is also tested end-to-end
            cdir = t / "cells" / "ter-good"
            cdir.mkdir(parents=True, exist_ok=True)
            for m, cim in cells.items():
                cim.save(cdir / f"m{m:03d}.png")
            for bi, bim in enumerate(bodies):
                bim.save(cdir / f"b{bi:02d}.png")
            good_msha = pixel_sha256(good_p)
            good_csha = compute_terrain_cells_digest(t / "cells", "ter-good", 1)

            manifest_p = t / "manifest.json"
            manifest_p.write_text(
                json.dumps(
                    {
                        "terrains": [
                            {
                                "id": "ter-good",
                                "qaCard": "qa-card.png",
                                "masters": ["ter-good.png"],
                                "masterSha256s": {"ter-good.png": good_msha},
                                "cellsSha256": good_csha,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            valid_item = {
                "id": "ter-good",
                "verdict": "PASS",
                "score": 8.5,
                "sha256": pixel_sha256(card_p),
                "masterSha256s": {"ter-good.png": good_msha},
                "cellsSha256": good_csha,
            }
            vqa_p = t / "vqa.json"
            vqa_p.write_text(
                json.dumps({"model": "gemini-4-carbon (thought_level: medium)", "items": [valid_item]}),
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

            # Unreviewed master passed alongside valid manifest/receipt must fail
            unreviewed_p = t / "unreviewed.png"
            good.save(unreviewed_p)
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(unreviewed_p),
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

            # Non-medium Carbon run must fail
            vqa_p.write_text(
                json.dumps({"model": "gemini-4-carbon (thought_level: low)", "items": [valid_item]}),
                encoding="utf-8",
            )
            self.assertEqual(
                main(["verify-terrain", str(good_p), "--manifest", str(manifest_p), "--require-vqa", str(vqa_p)]),
                1,
            )

            # Non-finite score ('NaN') or non-finite --min-vqa-score must fail
            nan_item = dict(valid_item, score="NaN")
            vqa_p.write_text(
                json.dumps({"model": "gemini-4-carbon (thought_level: medium)", "items": [nan_item]}),
                encoding="utf-8",
            )
            self.assertEqual(
                main(["verify-terrain", str(good_p), "--manifest", str(manifest_p), "--require-vqa", str(vqa_p)]),
                1,
            )
            vqa_p.write_text(
                json.dumps({"model": "gemini-4-carbon (thought_level: medium)", "items": [valid_item]}),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(good_p),
                        "--manifest",
                        str(manifest_p),
                        "--require-vqa",
                        str(vqa_p),
                        "--min-vqa-score",
                        "nan",
                    ]
                ),
                1,
            )

            # Tampered cell pixel must fail cellsSha256 verification
            tampered_cell = cdir / f"m{CANON_47[0]:03d}.png"
            orig_cell_bytes = tampered_cell.read_bytes()
            Image.new("RGBA", (16, 16), (0x5A, 0x54, 0x6C, 255)).save(tampered_cell)
            ok_cells, _ = verify_vqa_receipts(manifest_p, vqa_p, require_cells_digest=True, cells_root=t / "cells")
            self.assertFalse(ok_cells)
            tampered_cell.write_bytes(orig_cell_bytes)

            # Missing qaCard in manifest must fail even if masterSha256 is present
            no_card_manifest = t / "no-card-manifest.json"
            no_card_manifest.write_text(
                json.dumps({"terrains": [{"id": "ter-good", "masters": ["ter-good.png"], "masterSha256": good_msha}]}),
                encoding="utf-8",
            )
            self.assertEqual(
                main(["verify-terrain", str(good_p), "--manifest", str(no_card_manifest), "--require-vqa", str(vqa_p)]),
                1,
            )

            # Receipt omitting masterSha256s must fail when CLI enforces require_master_digests=True
            no_msha_item = {k: v for k, v in valid_item.items() if k != "masterSha256s"}
            vqa_p.write_text(
                json.dumps({"model": "gemini-4-carbon (thought_level: medium)", "items": [no_msha_item]}),
                encoding="utf-8",
            )
            self.assertEqual(
                main(["verify-terrain", str(good_p), "--manifest", str(manifest_p), "--require-vqa", str(vqa_p)]),
                1,
            )

            # Temporal sequence gate: phase-locked orbital 4-frame liquid passes, counter-drifting center fails
            import contextlib
            import io

            seq_dir = t / "liq-seq"
            seq_dir.mkdir()
            orbit = (0, 1, 2, 1)
            for f, ox_shift in enumerate(orbit):
                fim = Image.new("RGBA", (64, 64), (0x16, 0x2A, 0x4A, 255))
                for ty in range(4):
                    for tx in range(4):
                        sx, sy = tx * 16, ty * 16
                        for ly in range(0, 16, 2):
                            for k in range(5):
                                fim.putpixel((sx + ((ly * 3 + ox_shift + k) % 16), sy + ly), (0x22, 0x48, 0x68, 255))
                        if (tx, ty) != (0, 0):
                            fim.putpixel((sx + 5 + ox_shift + (tx % 2), sy + 6 + (ty % 3)), (0x2C, 0x38, 0x58, 255))
                fim.save(seq_dir / f"canal-f{f}.png")
            self.assertEqual(main(["verify-terrain", str(seq_dir), "--liquid", "--palette", str(PALETTE)]), 0)

            # Synchronized +2px/frame highlight on local row 2 (with horizontally uniform rows 3..12) must pass optical-flow parity
            row2_dir = t / "liq-row2-sync"
            row2_dir.mkdir()
            for f in range(8):
                fim = Image.new("RGBA", (64, 64), (0x16, 0x2A, 0x4A, 255))
                for ty in range(4):
                    for tx in range(4):
                        sx, sy = tx * 16, ty * 16
                        for ly in (5, 9):
                            for lx in range(16):
                                fim.putpixel((sx + lx, sy + ly), (0x2C, 0x38, 0x58, 255))
                        for k in range(5):
                            fim.putpixel((sx + ((f * 2 + k) % 16), sy + 2), (0x22, 0x48, 0x68, 255))
                        if (tx, ty) != (0, 0):
                            fim.putpixel((sx + 4 + (tx % 3), sy + 6 + (ty % 3)), (0x2C, 0x38, 0x58, 255))
                fim.save(row2_dir / f"sync-f{f}.png")
            self.assertEqual(main(["verify-terrain", str(row2_dir), "--liquid", "--palette", str(PALETTE)]), 0)

            # Counter-shifted copy using identical highlight palette color (b00_peak_l_gap == 0) must fail optical_flow_desync
            counter_dir = t / "liq-counter"
            counter_dir.mkdir()
            for f in range(8):
                fim = Image.new("RGBA", (64, 64), (0x16, 0x2A, 0x4A, 255))
                for ty in range(4):
                    for tx in range(4):
                        sx, sy = tx * 16, ty * 16
                        shift = (f * 2) if (tx, ty) == (0, 0) else (-f * 2)
                        for ly in (2, 6, 10, 14):
                            for k in range(5):
                                fim.putpixel((sx + ((ly * 3 + shift + k) % 16), sy + ly), (0x22, 0x48, 0x68, 255))
                        if (tx, ty) != (0, 0):
                            fim.putpixel((sx + ((tx + ty - f * 2) % 10) + 3, sy + 8), (0x2C, 0x38, 0x58, 255))
                fim.save(counter_dir / f"counter-f{f}.png")
            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                rc_counter = main(["verify-terrain", str(counter_dir), "--liquid", "--palette", str(PALETTE)])
            self.assertEqual(rc_counter, 1)
            self.assertIn("optical_flow_desync", out_buf.getvalue())
            self.assertNotIn("b00_peak_l_gap", out_buf.getvalue())

            # Incomplete liquid sequences must fail: manifest missing f1..f3, numbered singleton, and numbered frame gap
            partial_dir = t / "liq-partial"
            (partial_dir / "masters").mkdir(parents=True)
            partial_f0 = partial_dir / "masters" / "canal-f0.png"
            Image.open(seq_dir / "canal-f0.png").save(partial_f0)
            partial_manifest = partial_dir / "manifest.json"
            partial_manifest.write_text(
                json.dumps(
                    {
                        "terrains": [
                            {
                                "id": "canal",
                                "frames": 4,
                                "liquid": True,
                                "qaCard": "../qa-card.png",
                                "masters": [f"masters/canal-f{i}.png" for i in range(4)],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(partial_dir / "masters"),
                        "--manifest",
                        str(partial_manifest),
                        "--palette",
                        str(PALETTE),
                    ]
                ),
                1,
            )
            self.assertEqual(
                main(["verify-terrain", str(partial_dir / "masters"), "--liquid", "--palette", str(PALETTE)]),
                1,
            )
            gap_dir = t / "liq-gap"
            gap_dir.mkdir()
            Image.open(seq_dir / "canal-f0.png").save(gap_dir / "canal-f0.png")
            Image.open(seq_dir / "canal-f2.png").save(gap_dir / "canal-f2.png")
            self.assertEqual(main(["verify-terrain", str(gap_dir), "--liquid", "--palette", str(PALETTE)]), 1)

            # Separate non-liquid manifest entries for numbered frames must still undergo temporal check when --liquid is forced
            static_pair_dir = t / "liq-static-manifest"
            static_pair_dir.mkdir()
            Image.open(seq_dir / "canal-f0.png").save(static_pair_dir / "canal-f0.png")
            Image.open(seq_dir / "canal-f0.png").save(static_pair_dir / "canal-f1.png")  # identical frozen frames -> must fail!
            static_pair_manifest = static_pair_dir / "manifest.json"
            static_pair_manifest.write_text(
                json.dumps(
                    {
                        "terrains": [
                            {"id": "c0", "masters": ["canal-f0.png"]},
                            {"id": "c1", "masters": ["canal-f1.png"]},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(static_pair_dir),
                        "--liquid",
                        "--manifest",
                        str(static_pair_manifest),
                        "--palette",
                        str(PALETTE),
                    ]
                ),
                1,
            )

            # Forced sequence sharing base_id with a manifest liquid entry must NOT overwrite the manifest sequence
            collide_dir = t / "liq-collide-key"
            collide_dir.mkdir()
            for fi in range(4):
                Image.open(seq_dir / f"canal-f{fi}.png").save(collide_dir / f"canal-f{fi}.png")  # valid 4f forced group
            Image.open(seq_dir / "canal-f0.png").save(collide_dir / "pool-f0.png")
            Image.open(seq_dir / "canal-f0.png").save(collide_dir / "pool-f1.png")  # frozen 2f manifest group named 'canal'
            collide_manifest = collide_dir / "manifest.json"
            collide_manifest.write_text(
                json.dumps(
                    {
                        "terrains": [
                            {"id": "canal", "frames": 2, "liquid": True, "masters": ["pool-f0.png", "pool-f1.png"]},
                            {"id": "s0", "masters": ["canal-f0.png"]},
                            {"id": "s1", "masters": ["canal-f1.png"]},
                            {"id": "s2", "masters": ["canal-f2.png"]},
                            {"id": "s3", "masters": ["canal-f3.png"]},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "verify-terrain",
                        str(collide_dir),
                        "--liquid",
                        "--manifest",
                        str(collide_manifest),
                        "--palette",
                        str(PALETTE),
                    ]
                ),
                1,
            )

            # Calm shoreline foam must step continuously (<=1px per 8px repeat) across the f7->f0 wrap
            foam_frames = [
                synthesize_basin_47(
                    good,
                    rim,
                    frame_idx=fi,
                    n_frames=8,
                    seed=0,
                    foam_Animated=True,
                    style="ashlar",
                    flow_mode="calm",
                )
                for fi in range(8)
            ]
            # m=110 (E|S|W|SE|SW -> exposed north wall, no W/E curbs, n_lim=5 -> shoreline foam on y=6, x=0..7)
            row_f7 = [foam_frames[7][0][110].getpixel((x, 6)) for x in range(8)]
            row_f0 = [foam_frames[0][0][110].getpixel((x, 6)) for x in range(8)]
            wrap_changes = sum(1 for a, b in zip(row_f7, row_f0) if a != b)
            self.assertEqual(wrap_changes, 1)

            # Animated QA card fits all 8 panels (>=1152px) and samples distinct in-range frames for 9 and 10 frames
            anim_card_8 = render_dual_context_qa_card("liq-8", "8f", foam_frames, bg, bg)
            self.assertGreaterEqual(anim_card_8.width, 1152)
            for test_nf in (9, 10, 12):
                sentinel_seq = []
                for fi in range(test_nf):
                    c_map = {m: Image.new("RGBA", (16, 16), (fi * 15, 40, 80, 255)) for m in CANON_47}
                    b_list = [Image.new("RGBA", (16, 16), (fi * 15, 90, 120, 255)) for _ in range(16)]
                    sentinel_seq.append((c_map, b_list))
                c_nf = render_dual_context_qa_card(f"liq-{test_nf}", f"{test_nf}f", sentinel_seq, bg, bg)
                self.assertGreaterEqual(c_nf.width, 1152)
                # Sample center m=255 pixel of each of the 8 rendered mini basins and verify all 8 source frames are distinct
                seen_r = [c_nf.getpixel((8 + k * 144 + 48, c_nf.height - 10 - 48))[0] for k in range(8)]
                self.assertEqual(len(set(seen_r)), 8)
                self.assertEqual(seen_r, sorted(seen_r))
                self.assertEqual(seen_r[-1], (test_nf - 1) * 15)

            # Stale SHA must fail
            vqa_p.write_text(
                json.dumps(
                    {
                        "model": "gemini-4-carbon (thought_level: medium)",
                        "items": [dict(valid_item, sha256="deadbeef")],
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
