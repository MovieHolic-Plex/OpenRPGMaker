"""Unit tests for object-gen v5 (Global Craft Spine, Chipset Style-Sheets, Primitives & Non-Building Guards)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from objectgen_v2.cli import main
from objectgen_v2.palette import verify_sprite
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, PixelCanvas, make_ramp, tex_brick, tex_cluster, tex_plank

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "references"
PALETTE = ROOT / "palettes" / "fable-city.json"


class ObjectGenV5Test(unittest.TestCase):
    def test_references_are_non_building_only_and_guides_exist(self) -> None:
        idx = json.loads((REFS / "index.json").read_text(encoding="utf-8"))
        self.assertTrue(idx.get("nonBuildingOnly"))
        self.assertNotIn("buildingShop", idx.get("urbanStandards", {}))
        self.assertNotIn("buildingMid", idx.get("urbanStandards", {}))
        for entry in idx["references"]:
            self.assertNotEqual(entry.get("category"), "building", f"Building leaked into references: {entry['id']}")
            self.assertTrue((REFS / entry["file"]).is_file())
        self.assertTrue((REFS / "guides" / "house-craft-sheet.png").is_file())
        self.assertTrue((REFS / "guides" / "hero-scale-24x32.png").is_file())

    def test_primitives_generate_craft_passing_sprite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            wood = make_ramp("#b07246", steps=6)
            glass = make_ramp("#52a4c0", steps=5)
            # Zero #000000 even if caller passes pure black
            self.assertNotIn((0, 0, 0), wood)

            c = PixelCanvas(32, 32)
            c.selout_box(4, 3, 24, 25, 8, wood, seed=13)
            c.glass_pane(8, 14, 16, 10, glass, frame_color=wood[1])
            c.contact_shadow(5, 28, 22, 2)
            out_p = c.save(t / "v5-cabinet.png")

            rep = verify_sprite(out_p, forbid_pure_black=True, check_craft=True, forbid_building_footprint=True)
            self.assertTrue(rep.ok, f"Expected primitives sprite to pass craft gate: {rep.errors}")
            self.assertEqual(rep.alpha_violations, 0)
            self.assertEqual(rep.pure_black_pixels, 0)

            # Locked palette snapping guarantees pv=0
            pr = PaletteRamps.from_json(PALETTE)
            c_locked = PixelCanvas(32, 32, allowed_rgb=pr.allowed, snap_to_palette=True)
            c_locked.cyl_cap(16, 8, 9, 4, 14, wood, seed=5)
            c_locked.contact_shadow(7, 27, 18, 2)
            locked_p = c_locked.save(t / "v5-barrel.png")
            rep_locked = verify_sprite(locked_p, pr.allowed, forbid_pure_black=True, check_craft=True)
            self.assertTrue(rep_locked.ok, f"Expected snapped sprite to pass locked palette: {rep_locked.errors}")
            self.assertEqual(rep_locked.palette_violations, 0)

            # MaterialCanvas ((material, tone) state machine, px.py DNA)
            mc_ramps = {
                "sand": make_ramp("#d8b684", steps=7),
                "teal": make_ramp("#2e9c92", steps=7),
                "leaf": make_ramp("#4a8c46", steps=7),
                "glass": make_ramp("#58a8c8", steps=6),
            }
            mc = MaterialCanvas(48, 32, mc_ramps)
            mc.box3(4, 6, 40, 8, 12, "sand", seed=3)
            mc.F(8, 15, 32, 8, lambda wx, wy, lx, ly: tex_brick(wx, wy, "sand", base=3))
            mc.window(12, 16, 10, 7, frame=("teal", 3), glass_mat="glass", s=2)
            mc.blob([(34, 12, 5.0), (38, 14, 4.0)], "leaf", base=4, s=9)
            mc.outline()
            mc.foot_shadow(5, 26, 38, h=2)
            mc_p = mc.save(t / "v5-material-bench.png")
            rep_mc = verify_sprite(mc_p, forbid_pure_black=True, check_craft=True, forbid_building_footprint=True)
            self.assertTrue(rep_mc.ok, f"Expected MaterialCanvas sprite to pass craft gate: {rep_mc.errors}")
            self.assertGreaterEqual(rep_mc.unique_colors, 18)

    def test_craft_and_building_footprint_gates_reject_regressions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # 1) Giant untextured fillRect must fail flat_rect_ratio
            flat = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            for y in range(2, 30):
                for x in range(2, 30):
                    flat.putpixel((x, y), (140, 110, 90, 255))
            flat_p = t / "flat-box.png"
            flat.save(flat_p)
            rep_flat = verify_sprite(flat_p, forbid_pure_black=True, check_craft=True)
            self.assertFalse(rep_flat.ok)
            self.assertTrue(any("craft_flat_rect_ratio" in e for e in rep_flat.errors))

            # 2) Pitch-dark border around bright body must fail dark_outline_ratio
            harsh = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            for y in range(2, 30):
                for x in range(2, 30):
                    if x in (2, 29) or y in (2, 29):
                        harsh.putpixel((x, y), (6, 6, 8, 255))
                    else:
                        harsh.putpixel((x, y), (190 + ((x + y) % 3) * 10, 170, 140, 255))
            harsh_p = t / "harsh-border.png"
            harsh.save(harsh_p)
            rep_harsh = verify_sprite(harsh_p, forbid_pure_black=True, check_craft=True)
            self.assertFalse(rep_harsh.ok)
            self.assertTrue(any("craft_dark_outline_ratio" in e for e in rep_harsh.errors))

            # 3) Building-sized 64x96 sprite rejected by --forbid-building-footprint unless --allow-large-prop
            big = PixelCanvas(64, 96)
            ramp = make_ramp("#7c8c9c", steps=6)
            big.selout_box(4, 4, 56, 86, 16, ramp, seed=9)
            big.contact_shadow(6, 90, 52, 2)
            big_p = big.save(t / "big-monument.png")
            self.assertEqual(main(["verify", str(big_p), "--free-palette", "--forbid-building-footprint"]), 1)
            self.assertEqual(
                main(["verify", str(big_p), "--free-palette", "--forbid-building-footprint", "--allow-large-prop"]),
                0,
            )

    def test_build_craft_sheet_and_chipset_sheet_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            craft_out = t / "house-craft-sheet.png"
            self.assertEqual(main(["build-craft-sheet", "--out", str(craft_out)]), 0)
            self.assertTrue(craft_out.is_file())

            cs_dir = t / "demo_world"
            self.assertEqual(
                main(
                    [
                        "chipset-sheet",
                        "demo_world",
                        str(REFS / "mc-c-campus-bench.png"),
                        str(REFS / "mc-c-campus-carrel.png"),
                        "--out-dir",
                        str(cs_dir),
                        "--extract-palette",
                    ]
                ),
                0,
            )
            self.assertTrue((cs_dir / "style-sheet.png").is_file())
            self.assertTrue((cs_dir / "palette.json").is_file())
            meta = json.loads((cs_dir / "chipset.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["schema"], "oprn-object-gen-chipset/1")
            self.assertEqual(len(meta["anchors"]), 2)
            # Extracted palette must verify its own anchors with 0 violations
            self.assertEqual(main(["verify", str(cs_dir / "anchors"), "--palette", str(cs_dir / "palette.json"), "--check-craft"]), 0)

            # Reject building-sized anchor in chipset-sheet
            bldg_p = t / "bldg-shop.png"
            Image.new("RGBA", (64, 96), (120, 100, 90, 255)).save(bldg_p)
            self.assertEqual(main(["chipset-sheet", "bad_world", str(bldg_p), "--out-dir", str(t / "bad_world")]), 1)

    def test_init_task_caps_phases_and_non_building_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # Phase 0 free-color seed works for brand-new chipset without style-sheet
            p0_dir = t / "phase0-seed"
            self.assertEqual(
                main(
                    [
                        "init-task",
                        str(p0_dir),
                        "--chipset",
                        "brand_new_world",
                        "--phase",
                        "0",
                        "--items",
                        "nw-crate:32x32:Crate,nw-lamp:16x32:Lamp",
                    ]
                ),
                0,
            )
            brief0 = json.loads((p0_dir / "brief.json").read_text(encoding="utf-8"))
            self.assertEqual(brief0["paletteMode"], "free-palette")
            self.assertIsNone(brief0["referencePack"]["img3_chipsetStyle"])
            self.assertTrue((p0_dir / "gen.py").is_file())

            # Phase 1 fails if chipset style-sheet does not exist yet
            self.assertEqual(
                main(["init-task", str(t / "missing-cs"), "--chipset", "no_such_world", "--items", "a:32x32"]),
                1,
            )

            # Phase 1 succeeds for pilot chipset cyberpunk_city and binds all 3 reference pack images
            p1_dir = t / "phase1-cp"
            self.assertEqual(
                main(
                    [
                        "init-task",
                        str(p1_dir),
                        "--chipset",
                        "cyberpunk_city",
                        "--items",
                        "cp-a:32x32,cp-b:32x48,cp-c:48x48,cp-d:32x32",
                    ]
                ),
                0,
            )
            brief1 = json.loads((p1_dir / "brief.json").read_text(encoding="utf-8"))
            self.assertEqual(brief1["contextBudgetUnits"], 4)
            self.assertIsNotNone(brief1["referencePack"]["img3_chipsetStyle"])

            # Hard-cap rejects 5 standard items (5 > 4) and 3 large items (6 > 4)
            self.assertEqual(
                main(
                    [
                        "init-task",
                        str(t / "over-std"),
                        "--chipset",
                        "cyberpunk_city",
                        "--items",
                        "a:32x32,b:32x32,c:32x32,d:32x32,e:32x32",
                    ]
                ),
                1,
            )
            self.assertEqual(
                main(
                    [
                        "init-task",
                        str(t / "over-large"),
                        "--chipset",
                        "cyberpunk_city",
                        "--items",
                        "a:64x48,b:64x48,c:64x48",
                    ]
                ),
                1,
            )

            # Non-building guard rejects 64x80 item unless --allow-large-prop
            self.assertEqual(
                main(
                    [
                        "init-task",
                        str(t / "bldg-task"),
                        "--chipset",
                        "cyberpunk_city",
                        "--items",
                        "cp-shop:64x80:Shop",
                    ]
                ),
                1,
            )

            # Phase 0 on an EXISTING chipset must still omit img3_chipsetStyle
            p0_existing = t / "phase0-existing"
            self.assertEqual(
                main(
                    [
                        "init-task",
                        str(p0_existing),
                        "--chipset",
                        "cyberpunk_city",
                        "--phase",
                        "0",
                        "--items",
                        "cp-seed:32x32",
                    ]
                ),
                0,
            )
            brief_p0_ex = json.loads((p0_existing / "brief.json").read_text(encoding="utf-8"))
            self.assertIsNone(brief_p0_ex["referencePack"]["img3_chipsetStyle"])

            # Manifest-declared palette resolves for modern_city; unknown chipset fails loudly
            self.assertEqual(
                main(["verify", str(REFS / "mc-c-campus-bench.png"), "--chipset", "modern_city", "--check-craft"]),
                0,
            )
            self.assertEqual(
                main(["verify", str(REFS / "mc-c-campus-bench.png"), "--chipset", "unknown_chipset_xyz"]),
                1,
            )

    def test_v5_edge_cases_ramp_order_locked_shadow_and_duplicate_anchors(self) -> None:
        from objectgen_v2.style_sheet import build_chipset_style_sheet

        # Extreme make_ramp inputs stay ordered dark -> light
        for hx in ("#050505", "#ffffff"):
            r = make_ramp(hx, steps=5)
            lums = [0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] for c in r]
            self.assertEqual(lums, sorted(lums))

        # PixelCanvas rejects empty effective palette
        with self.assertRaises(ValueError):
            PixelCanvas(16, 16, allowed_rgb={(0, 0, 0)})

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # Locked PaletteRamps without an 'ink' ramp keeps foot_shadow inside allowed colors
            pal_p = t / "no-ink-pal.json"
            pal_p.write_text(json.dumps({"ramps": {"wood": [" #442818 ", "#704224", "#a86838", "#d89c60"]}}), encoding="utf-8")
            pr = PaletteRamps.from_json(pal_p)
            mc = MaterialCanvas(16, 16, pr)
            mc.box3(2, 2, 12, 4, 6, "wood", seed=1)
            mc.foot_shadow(3, 12, 10, h=2)
            sp = mc.save(t / "locked-no-ink.png")
            rep = verify_sprite(sp, pr.allowed, forbid_pure_black=True)
            self.assertTrue(rep.ok, f"Expected locked no-ink shadow to stay in palette: {rep.errors}")

            # Small 12x12 solid fillRect fails flat_rect_ratio
            small_flat = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
            for y in range(2, 14):
                for x in range(2, 14):
                    small_flat.putpixel((x, y), (140, 120, 100, 255))
            sf_p = t / "small-flat.png"
            small_flat.save(sf_p)
            rep_sf = verify_sprite(sf_p, forbid_pure_black=True, check_craft=True)
            self.assertFalse(rep_sf.ok)

            # Duplicate anchor filenames rejected before copy
            d1, d2 = t / "a", t / "b"
            d1.mkdir()
            d2.mkdir()
            Image.new("RGBA", (16, 16), (120, 100, 90, 255)).save(d1 / "dup.png")
            Image.new("RGBA", (16, 16), (90, 110, 130, 255)).save(d2 / "dup.png")
            with self.assertRaises(ValueError):
                build_chipset_style_sheet("dup_test", [d1 / "dup.png", d2 / "dup.png"], t / "out")


if __name__ == "__main__":
    unittest.main()
