"""Unit tests for objectgen_v2.terrain_packs and `object-gen-v2 terrain` CLI."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from objectgen_v2.cli import main as cli_main
from objectgen_v2.terrain_packs import (
    DEFAULT_PALETTE_PATH,
    ROAD_AUTOTILE_SPECS,
    build_terrain_pack,
    list_terrain_packs,
    rc,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)


class TerrainPacksTest(unittest.TestCase):
    def test_list_terrain_packs_includes_roads(self) -> None:
        packs = list_terrain_packs()
        by_id = {p["packId"]: p for p in packs}
        self.assertIn("roads", by_id)
        self.assertEqual(by_id["roads"]["slugs"], 16)
        self.assertEqual(by_id["roads"]["topology"], "47-blob")
        self.assertEqual(len(ROAD_AUTOTILE_SPECS), 16)

    def test_verify_rejects_high_contrast_zebra_floor_and_passes_calm_floor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            loud_dir = root / "loud_boardwalk"
            loud_dir.mkdir()
            # High-contrast zebra stripes (kuro[0]=20 vs white[6]=250) -> must FAIL calmness gate!
            arr = np.zeros((16, 16, 4), dtype=np.uint8)
            for y in range(16):
                arr[y, :] = rc("kuro", 0) if y % 4 == 0 else rc("white", 6)
            Image.fromarray(arr, "RGBA").save(loud_dir / "m_255.png")
            ok_loud, _m_loud, errs_loud = verify_terrain_pack_dir(loud_dir, kind="road", palette_path=DEFAULT_PALETTE_PATH)
            self.assertFalse(ok_loud)
            self.assertTrue(any("luma_std" in e for e in errs_loud), errs_loud)

            # Calm +/-1 step wood floor (earth[1]=99, earth[2]=114, cedar[3]=120) -> must PASS!
            calm_dir = root / "calm_boardwalk"
            calm_dir.mkdir()
            arr2 = np.zeros((16, 16, 4), dtype=np.uint8)
            for y in range(16):
                arr2[y, :] = rc("earth", 1) if y % 4 == 0 else rc("cedar", 3)
            Image.fromarray(arr2, "RGBA").save(calm_dir / "m_255.png")
            std, _rng, grad = tile_contrast_metrics(calm_dir / "m_255.png")
            self.assertLessEqual(std, 12.5)
            self.assertLessEqual(grad, 10.5)
            ok_calm, _m_calm, errs_calm = verify_terrain_pack_dir(calm_dir, kind="road", palette_path=DEFAULT_PALETTE_PATH)
            self.assertTrue(ok_calm, errs_calm)

    def test_cli_terrain_list_build_verify_sheet_roundtrip(self) -> None:
        self.assertEqual(cli_main(["terrain", "list", "--json"]), 0)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "roads_out"
            vqa_dir = root / "vqa"
            # Build all 16 roads into temp dir and verify via CLI
            res = build_terrain_pack("roads", out_root=out_dir, vqa_dir=vqa_dir)
            self.assertEqual(len(res), 16)
            self.assertTrue(all(info["ok"] for info in res.values()))
            self.assertTrue((vqa_dir / "boardwalk_sheet.png").is_file())

            # Verify folder via CLI
            self.assertEqual(cli_main(["terrain", "verify", str(out_dir / "boardwalk"), "--kind", "road"]), 0)

            # Render single QA sheet via CLI
            single_qa = root / "single_qa.png"
            self.assertEqual(
                cli_main(["terrain", "sheet", str(out_dir / "boardwalk"), "--out", str(single_qa), "--topology", "47-blob"]),
                0,
            )
            self.assertTrue(single_qa.is_file())
            im = Image.open(single_qa)
            self.assertEqual(im.size, (20 * 16 * 3, 14 * 16 * 3))

    def test_packs_a_through_f_registry_and_build_verify(self) -> None:
        packs = {p["packId"]: p for p in list_terrain_packs()}
        expected = {
            "pack-a-water": (10, "water"),
            "pack-b-fences": (12, "fence"),
            "pack-c-cliffs": (8, "cliff"),
            "pack-d-tracks": (6, "track"),
            "pack-e-biomes": (12, "biome"),
            "pack-f-props": (40, "prop"),
        }
        for pid, (count, kind) in expected.items():
            self.assertIn(pid, packs)
            self.assertEqual(packs[pid]["slugs"], count)
            self.assertEqual(packs[pid]["kind"], kind)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for pid, (count, _kind) in expected.items():
                out_dir = root / pid
                res = build_terrain_pack(pid, out_root=out_dir)
                self.assertEqual(len(res), count)
                self.assertTrue(all(info["ok"] for info in res.values()), f"{pid} failed: {res}")


if __name__ == "__main__":
    unittest.main()
