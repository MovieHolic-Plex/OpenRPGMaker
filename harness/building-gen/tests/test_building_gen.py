"""Unit tests for building-gen gates, macro assembly, and tile-deduplicating store pack."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from building_gen.assemble import load_and_assemble_kit
from building_gen.pack import build_modular_store_pack
from building_gen.palette import load_palette, verify_part_image

SUBREPO = Path(__file__).resolve().parents[1]
PAL_PATH = SUBREPO / "palettes" / "murim-wuxia.json"


def _solid_part(w_tiles: int, h_tiles: int, rgb: tuple[int, int, int]) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (*rgb, 255))


class BuildingGenTests(unittest.TestCase):
    def test_palette_and_dedup_pack_roundtrip(self) -> None:
        pal = load_palette(PAL_PATH)
        c_roof_l = pal.ramps["kawara"][4]
        c_roof_r = pal.ramps["kawara"][2]
        c_wall_a = pal.ramps["stone"][3]
        c_wall_b = pal.ramps["stone"][4]
        c_door = pal.ramps["aka"][3]

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            pdir = root / "parts"
            pdir.mkdir()

            _solid_part(2, 2, c_roof_l).save(pdir / "rl.png")
            _solid_part(1, 2, c_roof_l).save(pdir / "rm_a.png")
            im_rmb = _solid_part(1, 2, c_roof_l)
            im_rmb.putpixel((8, 8), (*pal.ramps["yellow"][4], 255))
            im_rmb.save(pdir / "rm_b.png")
            _solid_part(2, 2, c_roof_r).save(pdir / "rr.png")

            _solid_part(1, 2, c_wall_a).save(pdir / "wl.png")
            _solid_part(1, 2, c_wall_a).save(pdir / "wm_a.png")
            _solid_part(1, 2, c_wall_b).save(pdir / "wm_b.png")
            _solid_part(1, 2, c_wall_a).save(pdir / "wr.png")
            _solid_part(4, 3, c_door).save(pdir / "grand_gate.png")

            # Valley with transparent top corners and brighter left slope than right slope
            val = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
            for y in range(32):
                for x in range(64):
                    dist = abs(x - 31)
                    edge = (dist * 16) // 32
                    if y >= edge:
                        col = c_roof_l if x < 32 else c_roof_r
                        val.putpixel((x, y), (*col, 255))
            val.save(pdir / "val4.png")
            _solid_part(4, 2, c_roof_l).save(pdir / "gf4.png")

            # Skybridge with open bottom center breezeway
            sb = _solid_part(4, 3, c_door)
            for y in range(32, 48):
                for x in range(12, 52):
                    sb.putpixel((x, y), (0, 0, 0, 0))
            sb.save(pdir / "bridge.png")

            rep = verify_part_image(pdir / "grand_gate.png", pal)
            self.assertTrue(rep.ok)

            kit_doc = {
                "kitId": "unit-test-kit",
                "title": "Unit Test Modular Kit",
                "palette": str(PAL_PATH),
                "partsDir": "parts",
                "assembledDir": "assembled",
                "parts": [
                    {"id": "rl", "role": "roof_left", "w": 2, "h": 2},
                    {"id": "rm_a", "role": "roof_mid", "w": 1, "h": 2},
                    {"id": "rm_b", "role": "roof_mid", "w": 1, "h": 2},
                    {"id": "rr", "role": "roof_right", "w": 2, "h": 2},
                    {"id": "val4", "role": "gable_valley", "w": 4, "h": 2},
                    {"id": "gf4", "role": "gable_front", "w": 4, "h": 2},
                    {"id": "wl", "role": "wall_left", "w": 1, "h": 2},
                    {"id": "wm_a", "role": "wall_mid", "w": 1, "h": 2},
                    {"id": "wm_b", "role": "wall_mid", "w": 1, "h": 2},
                    {"id": "wr", "role": "wall_right", "w": 1, "h": 2},
                    {"id": "grand_gate", "role": "grand_portal", "w": 4, "h": 3},
                    {"id": "bridge", "role": "skybridge", "w": 4, "h": 3},
                ],
                "compounds": [
                    {
                        "id": "test-xl-courtyard",
                        "name": "Test U Courtyard",
                        "topology": "courtyard_u",
                        "tier": "xlarge",
                        "w": 16,
                        "h": 10,
                        "door": {"dx": 7, "dy": 5, "w": 2, "h": 1},
                        "stamps": [
                            {"macro": "ridge_span", "x": 0, "y": 0, "w": 16, "left": "rl", "mids": ["rm_a", "rm_b"], "right": "rr"},
                            {"macro": "wall_span", "x": 0, "y": 2, "w": 16, "left": "wl", "mids": ["wm_a", "wm_b"], "right": "wr"},
                            {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "wl", "mids": ["wm_a", "wm_b"], "right": "wr"},
                            {"part": "grand_gate", "x": 6, "y": 3},
                            {"macro": "gable_wing", "x": 0, "y": 1, "valley": "val4", "front": "gf4", "slopeRows": 0},
                            {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "wl", "mids": ["wm_a"], "right": "wr"},
                            {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "wl", "mids": ["wm_a"], "right": "wr"},
                            {"macro": "gable_wing", "x": 12, "y": 1, "valley": "val4", "front": "gf4", "slopeRows": 0},
                            {"macro": "wall_span", "x": 12, "y": 5, "w": 4, "left": "wl", "mids": ["wm_b"], "right": "wr"},
                            {"macro": "wall_span", "x": 12, "y": 7, "w": 4, "left": "wl", "mids": ["wm_b"], "right": "wr"},
                        ],
                    },
                    {
                        "id": "test-lg-skybridge",
                        "name": "Test Skybridge Twin",
                        "topology": "skybridge_twin",
                        "tier": "large",
                        "w": 14,
                        "h": 8,
                        "door": {"dx": 1, "dy": 7, "w": 2, "h": 1},
                        "stamps": [
                            {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "rl", "mids": ["rm_a"], "right": "rr"},
                            {"macro": "wall_span", "x": 0, "y": 2, "w": 5, "left": "wl", "mids": ["wm_a", "wm_b"], "right": "wr"},
                            {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "wl", "mids": ["wm_a", "wm_b"], "right": "wr"},
                            {"part": "grand_gate", "x": 0, "y": 5},
                            {"part": "bridge", "x": 5, "y": 3},
                            {"macro": "ridge_span", "x": 9, "y": 1, "w": 5, "left": "rl", "mids": ["rm_b"], "right": "rr"},
                            {"macro": "wall_span", "x": 9, "y": 3, "w": 5, "left": "wl", "mids": ["wm_b", "wm_a"], "right": "wr"},
                            {"macro": "wall_span", "x": 9, "y": 5, "w": 5, "left": "wl", "mids": ["wm_b", "wm_a"], "right": "wr"},
                        ],
                    },
                ],
            }
            kit_path = root / "kit.json"
            kit_path.write_text(json.dumps(kit_doc), encoding="utf-8")

            _spec, p_ims, comps, errs, _warns = load_and_assemble_kit(kit_path)
            self.assertEqual(errs, [])
            self.assertEqual(len(p_ims), 12)
            self.assertEqual(len(comps), 2)

            stats = build_modular_store_pack(kit_path, root / "dist")
            self.assertLess(stats["uniqueTiles"], stats["rawCells"] // 2)
            manifest = json.loads((root / "dist" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema"], "oprn-store-pack/1")

    def test_c7_wall_slit_and_c8_floating_balustrade_rejected(self) -> None:
        pal = load_palette(PAL_PATH)
        c_roof = pal.ramps["kawara"][4]
        c_wall = pal.ramps["stone"][3]
        c_door = pal.ramps["aka"][3]

        part_defs = {
            "rl": {"id": "rl", "role": "roof_left", "w": 2, "h": 2},
            "rm": {"id": "rm", "role": "roof_mid", "w": 1, "h": 2},
            "rr": {"id": "rr", "role": "roof_right", "w": 2, "h": 2},
            "wl": {"id": "wl", "role": "wall_left", "w": 1, "h": 2},
            "wm": {"id": "wm", "role": "wall_mid", "w": 1, "h": 2},
            "wr": {"id": "wr", "role": "wall_right", "w": 1, "h": 2},
            "gate": {"id": "gate", "role": "grand_portal", "w": 4, "h": 2},
            "tower": {"id": "tower", "role": "tower_shaft", "w": 4, "h": 4},
            "fence": {"id": "fence", "role": "wall_fence", "w": 4, "h": 2},
        }
        # Cylinder tower leaving dx=0..6 transparent on left edge
        tw_im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        for y in range(64):
            for x in range(7, 57):
                tw_im.putpixel((x, y), (*c_wall, 255))
        # Floating balustrade leaving dy=0..8 transparent at top
        fn_im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
        for y in range(9, 28):
            for x in range(64):
                fn_im.putpixel((x, y), (*c_wall, 255))

        part_images = {
            "rl": _solid_part(2, 2, c_roof),
            "rm": _solid_part(1, 2, c_roof),
            "rr": _solid_part(2, 2, c_roof),
            "wl": _solid_part(1, 2, c_wall),
            "wm": _solid_part(1, 2, c_wall),
            "wr": _solid_part(1, 2, c_wall),
            "gate": _solid_part(4, 2, c_door),
            "tower": tw_im,
            "fence": fn_im,
        }
        from building_gen.assemble import assemble_compound

        bad_spec = {
            "id": "bad-arcane-spire",
            "name": "Bad Spire With Slit And Floating Fence",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 11, "left": "rl", "mids": ["rm"], "right": "rr"},
                # Stopped wall at w=9 (x=0..8), leaving x=9 (px 144..150) empty under roof next to cylinder at x=9..12!
                {"macro": "wall_span", "x": 0, "y": 3, "w": 9, "left": "wl", "mids": ["wm"], "right": "wr"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 9, "left": "wl", "mids": ["wm"], "right": "wr"},
                {"part": "gate", "x": 4, "y": 5},
                {"part": "fence", "x": 0, "y": 7},
                {"part": "tower", "x": 9, "y": 3},
            ],
        }
        _comp, errs = assemble_compound(bad_spec, part_defs, part_images)
        self.assertTrue(any("C7 failed" in e for e in errs), f"Expected C7 error, got {errs}")
        self.assertTrue(any("C8 failed" in e for e in errs), f"Expected C8 error, got {errs}")


if __name__ == "__main__":
    unittest.main()
