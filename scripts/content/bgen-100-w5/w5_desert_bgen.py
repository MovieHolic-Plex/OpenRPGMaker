#!/usr/bin/env python3
"""Wave-5 Desert East Modular Building Kit (`desert-east-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 Silk-Road oasis, golden-dome palace, badgir souk,
glazed-tile madrasa & stepped sandstone ziggurat parts strictly locked to
`harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) and assembles
5 L/XL landmarks across 5 distinct topologies:
  1. `de-bgen-sultan-golden-dome-palace` (`courtyard_u`, XL 16x11)
  2. `de-bgen-grand-souk-bazaar` (`arcade_hall`, L 14x9)
  3. `de-bgen-minaret-madrasa-cloister` (`cloister_quad`, L 14x10)
  4. `de-bgen-sandstone-ziggurat-temple` (`terrace_acropolis`, XL 16x11)
  5. `de-bgen-caravanserai-oasis-inn` (`canopy_annex`, L 12x9)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import load_and_assemble_kit
from building_gen.pack import build_modular_store_pack
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette
from building_gen.sheet import render_qa_sheets

PALETTE_REL = "../../../harness/building-gen/palettes/fable-city.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "desert-east" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
KIT_JSON = OUT_ROOT / "kit.json"

RGB = tuple[int, int, int]


def _h2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `fable-city.json`."""

    def __init__(self, tw: int, th: int, pal: LoadedPalette) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * TILE_SIZE
        self.h = th * TILE_SIZE
        self.pal = pal
        self.r = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa > xb or ya > yb:
            return
        if rgb is None:
            self.buf[ya : yb + 1, xa : xb + 1] = (0, 0, 0, 0)
        else:
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def disc(self, cx: float, cy: float, rx: float, ry: float, rgb: RGB) -> None:
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Desert Sandstone & Samarkand Glazed Tile Shaders
# ---------------------------------------------------------------------------


def sandstone_ashlar_px(cv: Canvas, x: int, y: int, seed: int = 19, shade: int = 0) -> RGB:
    """Warm golden-ochre desert sandstone masonry (`cream`, `cedar`, `straw` — zero dark0 grid)."""
    cr = cv.r["cream"]
    cd = cv.r["cedar"]
    sw = cv.r["straw"]
    row = y // 5
    cy = y % 5
    stag = (row % 2) * 5
    bx = (x + stag) % 10
    h = _h2((x + stag) // 10, row, seed)

    if cy == 4 or bx == 9:
        return cd[2] if shade < 0 else sw[2]
    if shade > 0:
        return cr[6] if cy == 0 else (cr[5] if h % 2 == 0 else cd[6])
    if shade < 0:
        return sw[3] if cy == 0 else (cd[3] if h % 2 == 0 else cr[2])
    if cy == 0:
        return cr[5] if h % 3 != 0 else cd[6]
    return cr[4] if h % 3 == 0 else (cd[5] if h % 2 == 0 else sw[4])


def mosaic_frieze_px(cv: Canvas, x: int, y: int) -> RGB:
    """Glazed Samarkand lapis-blue, turquoise-teal & gold geometric ceramic tile frieze."""
    bl = cv.r["blue"]
    tl = cv.r["teal"]
    yl = cv.r["yellow"]
    gx = x % 4
    gy = y % 4
    if gy == 0:
        return yl[4] if gx in (1, 2) else bl[3]
    if (gx in (1, 2)) and (gy in (1, 2)):
        return tl[4] if (gx + gy) % 2 == 0 else yl[5]
    return bl[2] if (x + y) % 2 == 0 else bl[3]


def paint_dark_sandstone_plinth(cv: Canvas, x0: int, x1: int, h: int) -> None:
    """Dark basalt-and-umber grounded desert plinth (`botLum ~ 46 <= 95` for P8)."""
    fs = cv.r["flagstone"]
    sl = cv.r["soil"]
    yl = cv.r["yellow"]
    cv.hline(x0, x1, h - 6, yl[3])
    cv.hline(x0, x1, h - 5, sl[2])
    for y in range(h - 4, h - 1):
        for x in range(x0, x1 + 1):
            joint = ((x + (y % 2) * 4) % 8 == 0)
            cv.px(x, y, fs[0] if joint else (sl[2] if y == h - 4 else fs[1]))
    cv.hline(x0, x1, h - 1, sl[0])


# ---------------------------------------------------------------------------
# Part Builders (30 Parts)
# ---------------------------------------------------------------------------


def make_deck_9slice_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """9-Slice 3/4 Crenellated Sandstone & Glazed-Tile Flat Parapet Roof (`de_deck_*`, 9 pcs)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    cr, cd, sw, sl = pal.ramps["cream"], pal.ramps["cedar"], pal.ramps["straw"], pal.ramps["soil"]

    def fill_roof_slab(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                joint = (x % 8 == 0) or (y % 8 == 0)
                cv.px(x, y, sw[3] if joint else (cd[5] if (x // 8 + y // 8) % 2 == 0 else cr[3]))

    specs = [
        ("de_deck_nw", "사암 평지붕 파라펫 좌상귀", "deck_corner", 2, 15, True, False, True, False),
        ("de_deck_n", "사암 평지붕 파라펫 북단", "deck_edge", 0, 15, True, False, False, False),
        ("de_deck_ne", "사암 평지붕 파라펫 우상귀", "deck_corner", 0, 13, True, False, False, True),
        ("de_deck_w", "사암 평지붕 파라펫 서단", "deck_edge", 2, 15, False, False, True, False),
        ("de_deck_fill", "사암 평지붕 테라스 상판", "deck_fill", 0, 15, False, False, False, False),
        ("de_deck_e", "사암 평지붕 파라펫 동단", "deck_edge", 0, 13, False, False, False, True),
        ("de_deck_sw", "사암 평지붕 청유리 코니스 좌하귀", "deck_corner", 2, 15, False, True, True, False),
        ("de_deck_s", "사암 평지붕 청유리 코니스 남단", "deck_edge", 0, 15, False, True, False, False),
        ("de_deck_se", "사암 평지붕 청유리 코니스 우하귀", "deck_corner", 0, 13, False, True, False, True),
    ]

    for pid, nm, role, x0, x1, is_n, is_s, is_w, is_e in specs:
        cv = Canvas(1, 1, pal)
        y_top = 3 if is_n else 0
        fill_roof_slab(cv, x0, y_top, x1, 15)

        if is_n:
            # Stepped Persian merlon crenellations on north rim (`y=1..6`, casting inner shadow at y=7..8)
            for x in range(x0, x1 + 1):
                merlon = ((x % 8) in (1, 2, 3, 4, 5))
                if merlon:
                    cv.px(x, 1, cr[6])
                    cv.px(x, 2, cr[5])
                cv.px(x, 3, cr[5])
                cv.px(x, 4, cd[4])
                cv.px(x, 5, cd[3])
                cv.px(x, 6, sl[2])
        if is_w:
            # Sunlit west parapet wall (`x=2..5`) + inner shadow at `x=6`
            cv.vline(2, y_top, 15, sl[2])
            cv.rect(3, y_top, 5, 15, cr[5])
            cv.vline(6, max(y_top, 6 if is_n else 0), 15, sw[2])
        if is_e:
            # Shaded east parapet wall (`x=10..13`)
            cv.rect(10, y_top, 12, 15, cd[4])
            cv.vline(13, y_top, 15, sl[1])
        if is_s:
            # South 3/4 parapet coping (`y=8..10`) + Samarkand blue-tile cornice fascia (`y=11..15`)
            cv.hline(x0, x1, 8, cr[6])
            cv.hline(x0, x1, 9, cr[4])
            cv.hline(x0, x1, 10, cd[3])
            for y in range(11, 15):
                for x in range(x0, x1 + 1):
                    cv.px(x, y, mosaic_frieze_px(cv, x, y - 11))
            cv.hline(x0, x1, 15, sl[1])
            if is_w:
                cv.vline(2, 8, 15, sl[1])
            if is_e:
                cv.vline(13, 8, 15, sl[1])

        out.append(({
            "id": pid,
            "name": nm,
            "role": role,
            "w": 1,
            "h": 1,
        }, cv.to_image()))

    return out


def make_walls_and_band(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    cr, cd, sl, yl = pal.ramps["cream"], pal.ramps["cedar"], pal.ramps["soil"], pal.ramps["yellow"]

    # 10-13. 2F Sandstone & Lapis-Frieze Walls: l, mA, mB (glazed tile medallion), r
    for tag, role, x0, x1 in (
        ("l", "wall_left", 2, 15),
        ("mA", "wall_mid", 0, 15),
        ("mB", "wall_mid", 0, 15),
        ("r", "wall_right", 0, 13),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 27):
            for x in range(x0, x1 + 1):
                cv.px(x, y, sandstone_ashlar_px(cv, x, y, seed=31 + len(tag)))
        if tag == "mB":
            # Recessed geometric turquoise-and-gold tile medallion panel (`x=3..12, y=5..21`)
            for py in range(5, 22):
                for px in range(3, 13):
                    cv.px(px, py, mosaic_frieze_px(cv, px, py))
            cv.rect(5, 9, 10, 17, yl[4])
            cv.rect(6, 10, 9, 16, pal.ramps["teal"][4])
        # Built-in glazed ceramic stringcourse along bottom y=27..31!
        cv.hline(x0, x1, 27, cr[5])
        for y in range(28, 31):
            for x in range(x0, x1 + 1):
                cv.px(x, y, mosaic_frieze_px(cv, x, y))
        cv.hline(x0, x1, 31, sl[2])
        if tag == "l":
            cv.vline(2, 0, 31, sl[2])
            cv.vline(3, 0, 26, cr[5])
        elif tag == "r":
            cv.vline(12, 0, 26, cd[3])
            cv.vline(13, 0, 31, sl[1])
        out.append(({
            "id": f"de_wall_sand2f_{tag}",
            "name": f"사암·청유리 띠장식 2층 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
        }, cv.to_image()))

    # 14-16. 1F Grounded Sandstone & Dark-Basalt Plinth Walls: l, mA, r
    for tag, role, x0, x1 in (
        ("l", "wall_left", 2, 15),
        ("mA", "wall_mid", 0, 15),
        ("r", "wall_right", 0, 13),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 26):
            for x in range(x0, x1 + 1):
                cv.px(x, y, sandstone_ashlar_px(cv, x, y, seed=43))
        if tag == "l":
            cv.vline(2, 0, 25, sl[1])
        elif tag == "r":
            cv.vline(13, 0, 25, sl[1])
        paint_dark_sandstone_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"de_wall_plinth1f_{tag}",
            "name": f"사암 암석주초 1층 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 17. de_band_cloister_m (1x1 = 16x16, band_mid: glazed turquoise merlon eave for Madrasa cloister)
    cv_b = Canvas(1, 1, pal)
    for x in range(16):
        if (x % 8) in (1, 2, 3, 4, 5):
            cv_b.px(x, 2, cr[6])
            cv_b.px(x, 3, cr[5])
        cv_b.vline(x, 4, 7, cr[4])
        for y in range(8, 14):
            cv_b.px(x, y, mosaic_frieze_px(cv_b, x, y))
        cv_b.px(x, 14, yl[4])
        cv_b.px(x, 15, sl[1])
    out.append(({
        "id": "de_band_cloister_m",
        "name": "마드라사 청유리 타일 회랑 처마띠",
        "role": "band_mid",
        "w": 1,
        "h": 1,
    }, cv_b.to_image()))

    return out


def make_openings_portals_arcades(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    bl = pal.ramps["blue"]
    tl = pal.ramps["teal"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    cr = pal.ramps["cream"]
    cd = pal.ramps["cedar"]
    wd = pal.ramps["wood"]
    dw = pal.ramps["darkwood"]
    rd = pal.ramps["red"]
    sl = pal.ramps["soil"]
    fs = pal.ramps["flagstone"]

    # 18. de_win_mashrabiya (2x2 = 32x32): Turquoise horseshoe-arch & carved cedar mashrabiya window
    cv_w = Canvas(2, 2, pal)
    for wx0 in (3, 17):
        cv_w.disc(wx0 + 5.5, 8.5, 6.0, 5.5, tl[4])
        cv_w.rect(wx0, 9, wx0 + 11, 26, bl[3])
        cv_w.disc(wx0 + 5.5, 9.0, 4.4, 4.0, yl[4])
        cv_w.rect(wx0 + 2, 9, wx0 + 9, 25, wd[3])
        # Carved wooden mashrabiya lattice screen with warm amber interior glow
        for py in range(8, 25):
            for px in range(wx0 + 2, wx0 + 10):
                cv_w.px(px, py, yl[5] if (px + py) % 2 == 0 else wd[3])
        cv_w.rect(wx0 + 1, 20, wx0 + 10, 25, wd[4])
    cv_w.rect(2, 26, 29, 28, cr[5])
    cv_w.hline(2, 29, 29, sl[2])
    out.append(({
        "id": "de_win_mashrabiya",
        "name": "청록 말발굽아치·목조 마슈라비야 쌍창",
        "role": "window",
        "w": 2,
        "h": 2,
    }, cv_w.to_image()))

    # 19. de_portal_iwan_pishtaq (4x3 = 64x48, grand_portal, grounded: True, 2px outer margin safe)
    cv_ip = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(2, 62):
            if 6 <= x <= 57 and 2 <= y <= 43:
                cv_ip.px(x, y, mosaic_frieze_px(cv_ip, x, y))
            else:
                cv_ip.px(x, y, sandstone_ashlar_px(cv_ip, x, y, seed=53))
    # Towering gilded Pishtaq border frame (`x=6..57, y=2..43`)
    cv_ip.hline(6, 57, 2, yl[5])
    cv_ip.hline(6, 57, 3, og[3])
    cv_ip.vline(6, 2, 43, yl[4])
    cv_ip.vline(57, 2, 43, og[3])
    # Pointed Horseshoe-Arch Iwan Recess (`x=17..46, y=10..44`)
    for y in range(10, 45):
        if y < 24:
            # Horseshoe arch widens from apex (y=10) to belly (y=19), then pinches slightly at springline (y=23)
            t = (y - 10) / 13.0
            hw = int(round(4 + 12.0 * math.sin(t * 2.35)))
        else:
            hw = 12
        xl, xr = 32 - hw, 31 + hw
        for x in range(xl - 2, xr + 3):
            if x < xl or x > xr:
                col = yl[5] if x < 32 else og[3]
            elif y < 18:
                # Muqarnas honeycomb vault cells in gold & turquoise!
                col = tl[4] if (x + y * 2) % 5 == 0 else (yl[4] if (x + y) % 3 == 0 else bl[1])
            else:
                col = dw[1]
            cv_ip.px(x, y, col)
    # Recessed cedar & brass geometric star double doors (`x=22..41, y=25..44`)
    cv_ip.rect(22, 25, 41, 44, wd[3])
    cv_ip.vline(31, 25, 44, dw[0])
    cv_ip.vline(32, 25, 44, yl[4])
    for dx0 in (24, 34):
        cv_ip.rect(dx0, 28, dx0 + 5, 40, yl[4])
        cv_ip.rect(dx0 + 1, 29, dx0 + 4, 39, tl[3])
    # Non-text Golden Crescent/Lamp Signboard Plaque at dx=3 (`x=48..60, y=8..17`)
    cv_ip.rect(48, 8, 60, 17, bl[1])
    cv_ip.rect(49, 9, 59, 16, yl[4])
    cv_ip.disc(54, 12.5, 2.8, 2.8, bl[1])
    cv_ip.disc(53, 12.5, 2.2, 2.2, yl[5])  # crisp golden crescent icon!
    paint_dark_sandstone_plinth(cv_ip, 2, 19, 48)
    paint_dark_sandstone_plinth(cv_ip, 44, 61, 48)
    cv_ip.rect(20, 44, 43, 45, cr[5])
    cv_ip.rect(20, 46, 43, 47, cd[3])  # C6 safe bright threshold!
    out.append(({
        "id": "de_portal_iwan_pishtaq",
        "name": "청유리 타일 말발굽 아치 이완 대문",
        "role": "grand_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_ip.to_image()))

    # 20. de_portal_sun_sanctuary (4x3 = 64x48, grand_portal, grounded: True — Ancient Ziggurat Golden Gate!)
    cv_sp = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(2, 62):
            # Battered trapezoidal pylon towers on left/right (`x=4..60`)
            batter = (47 - y) // 10
            if x < 2 + batter or x > 61 - batter:
                continue
            cv_sp.px(x, y, sandstone_ashlar_px(cv_sp, x, y, seed=61))
    # Cavetto cornice + Winged Golden Sun-Disc Crest at top (`x=10..53, y=3..13`)
    cv_sp.rect(8, 3, 55, 6, yl[5])
    cv_sp.hline(10, 53, 9, tl[4])
    cv_sp.hline(14, 49, 10, yl[4])
    cv_sp.disc(31.5, 9.5, 4.5, 4.0, og[4])
    cv_sp.disc(31.5, 9.5, 2.8, 2.5, yl[5])
    # Stepped Golden Sanctuary Portal (`x=18..45, y=15..44`)
    cv_sp.rect(18, 15, 45, 44, og[3])
    cv_sp.rect(20, 17, 43, 44, yl[4])
    cv_sp.rect(23, 20, 40, 44, dw[1])
    cv_sp.rect(25, 22, 38, 44, yl[4])
    cv_sp.vline(31, 22, 44, og[2])
    cv_sp.vline(32, 22, 44, yl[5])
    cv_sp.disc(31.5, 31, 3.5, 3.5, tl[4])
    # Non-text Sun-Emblem Plaque at dx=3 (`x=48..59, y=14..22`)
    cv_sp.rect(47, 14, 58, 22, og[2])
    cv_sp.disc(52.5, 18, 3.0, 2.8, yl[5])
    paint_dark_sandstone_plinth(cv_sp, 2, 21, 48)
    paint_dark_sandstone_plinth(cv_sp, 42, 61, 48)
    cv_sp.rect(22, 44, 41, 45, yl[5])
    cv_sp.rect(22, 46, 41, 47, cd[3])
    out.append(({
        "id": "de_portal_sun_sanctuary",
        "name": "고대 지구라트 태양신 황금 성소 대문",
        "role": "grand_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_sp.to_image()))

    # 21. de_canopy_silk_awning (4x3 = 64x48, canopy_portal, grounded: True — Caravanserai Silk Awning!)
    cv_ca = Canvas(4, 3, pal)
    # 3/4 Sloped Crimson, Saffron & Ivory Striped Silk Awning (`y=0..16`)
    for y in range(0, 15):
        inset = max(0, (12 - y) // 3)
        for x in range(inset, 64 - inset):
            stripe = (x // 5) % 3
            if stripe == 0:
                col = rd[4] if y < 9 else rd[3]
            elif stripe == 1:
                col = yl[5] if y < 9 else yl[4]
            else:
                col = cr[6] if y < 9 else cr[4]
            cv_ca.px(x, y, col)
    # Scalloped golden tassel fringe (`y=15..18`)
    cv_ca.hline(0, 63, 15, yl[4])
    for x in range(0, 64):
        if (x % 6) in (1, 2, 3, 4):
            cv_ca.px(x, 16, rd[3] if (x // 6) % 2 == 0 else og[3])
            cv_ca.px(x, 17, yl[5])
    # Shaded sandstone caravanserai vestibule + glowing brass bazaar lanterns (`y=18..42`)
    for y in range(18, 42):
        for x in range(2, 62):
            cv_ca.px(x, y, sandstone_ashlar_px(cv_ca, x, y, seed=67, shade=-1))
    cv_ca.disc(31.5, 28, 10.0, 8.0, wd[3])
    cv_ca.rect(23, 28, 40, 42, wd[4])
    cv_ca.vline(31, 22, 42, dw[1])
    for lx in (12, 51):
        cv_ca.disc(lx, 26, 3.0, 4.0, yl[5])
        cv_ca.hline(lx - 2, lx + 2, 22, og[3])
    # Non-text Camel/Oasis Emblem Plaque (`x=47..59, y=19..25`)
    cv_ca.rect(47, 19, 59, 25, bl[2])
    cv_ca.rect(48, 20, 58, 24, yl[4])
    # Stone veranda deck (`y=41..44`) + dark plinth (`y=45..47`, C6 safe center!)
    cv_ca.rect(2, 41, 61, 44, cr[4])
    paint_dark_sandstone_plinth(cv_ca, 2, 19, 48)
    paint_dark_sandstone_plinth(cv_ca, 44, 61, 48)
    cv_ca.rect(20, 45, 43, 47, cd[3])
    out.append(({
        "id": "de_canopy_silk_awning",
        "name": "카라반사라이 비단 차양 캐노피 현관",
        "role": "canopy_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_ca.to_image()))

    # 22. de_arcade_souk_carpet (4x2 = 64x32, arcade_bay, grounded: True, 2px outer margin safe)
    cv_ac = Canvas(4, 2, pal)
    cv_ac.rect(2, 0, 61, 26, dw[1])
    # Receding 3/4 sandstone bazaar floor (`y=19..26`)
    for y in range(19, 27):
        for x in range(2, 62):
            cv_ac.px(x, y, cd[4] if (x + y) % 4 else sl[3])
    # Left arch (`x=8..27`): Unrolled 3/4 Crimson & Gold Persian Carpet + Brass Ewers!
    cv_ac.rect(9, 19, 25, 25, rd[3])
    cv_ac.rect(11, 20, 23, 24, yl[4])
    cv_ac.rect(13, 21, 21, 23, tl[4])
    cv_ac.disc(12, 16, 2.2, 3.2, yl[5])
    cv_ac.disc(22, 16, 2.2, 3.2, og[4])
    # Right arch (`x=36..55`): Open Spice Sacks (saffron/turmeric/cinnamon mounds in 3/4 top view!)
    for sx, col_top in ((38, yl[5]), (44, og[4]), (50, rd[4])):
        cv_ac.rect(sx, 18, sx + 4, 24, cd[5])
        cv_ac.disc(sx + 2, 18, 2.2, 1.6, col_top)
    # Striped bazaar sun-awnings under horseshoe arches + sandstone columns
    for y in range(3, 9):
        for x in range(4, 60):
            cv_ac.px(x, y, rd[4] if (x // 4) % 2 == 0 else cr[5])
    cv_ac.rect(2, 0, 61, 3, cr[4])
    for px0, px1 in ((2, 7), (29, 34), (56, 61)):
        cv_ac.rect(px0, 3, px1, 25, cr[4])
        cv_ac.vline(px0 + 1, 3, 25, cr[5])
        cv_ac.hline(px0, px1, 9, tl[4])
    paint_dark_sandstone_plinth(cv_ac, 2, 61, 32)
    out.append(({
        "id": "de_arcade_souk_carpet",
        "name": "실크로드 바자르 양탄자·향신료 열주 아케이드",
        "role": "arcade_bay",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_ac.to_image()))

    # 23. de_piloti_cloister_2w (2x2 = 32x32, piloti_bay, grounded: True — bottom >=20px transparent!)
    cv_pl = Canvas(2, 2, pal)
    # Stepped sandstone merlon crest (`y=0..2`) + Glazed lapis-and-turquoise frieze header (`y=3..9`)
    for x in range(0, 32):
        if (x % 8) in (1, 2, 3, 4, 5):
            cv_pl.px(x, 0, cr[6])
            cv_pl.px(x, 1, cr[5])
        cv_pl.px(x, 2, cr[4])
    for y in range(3, 10):
        for x in range(0, 32):
            cv_pl.px(x, y, mosaic_frieze_px(cv_pl, x, y - 3))
    # Pointed horseshoe arch spandrels (`y=10..18`) + slender sandstone twin piers (`x=0..5` & `x=26..31`)
    for y in range(10, 32):
        arch_w = max(6, 15 - int((y - 10) * 1.15)) if y < 19 else 6
        for x in range(0, arch_w):
            cv_pl.px(x, y, cr[5] if x < 3 else cd[4])
        for x in range(32 - arch_w, 32):
            cv_pl.px(x, y, cd[4] if x < 29 else cd[3])
        if y < 18:
            cv_pl.px(arch_w, y, yl[4])
            cv_pl.px(31 - arch_w, y, yl[4])
    # Dark grounded plinth ONLY on the two piers `x=0..5` and `x=26..31` -> `x=6..25` (20px >= 16px) transparent!
    paint_dark_sandstone_plinth(cv_pl, 0, 5, 32)
    paint_dark_sandstone_plinth(cv_pl, 26, 31, 32)
    out.append(({
        "id": "de_piloti_cloister_2w",
        "name": "마드라사 청유리 말발굽아치 개방 회랑 2w",
        "role": "piloti_bay",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_pl.to_image()))

    # 23b. de_arcade_forge_loom (4x2 = 64x32, arcade_bay, grounded: True): Carpet-weaver loom & brass-lamp smithy bay
    cv_fl = Canvas(4, 2, pal)
    cv_fl.rect(2, 0, 61, 26, dw[1])
    for y in range(19, 27):
        for x in range(2, 62):
            cv_fl.px(x, y, cd[4] if (x + y) % 4 else sl[3])
    # Left arch (`x=9..26`): 3/4 Upright Cedar Carpet Loom Frame weaving crimson-gold-turquoise Persian rug!
    cv_fl.rect(10, 9, 11, 24, wd[4])
    cv_fl.rect(23, 9, 24, 24, wd[4])
    cv_fl.hline(10, 24, 9, wd[5])
    cv_fl.rect(12, 11, 22, 22, rd[3])
    cv_fl.rect(14, 13, 20, 20, yl[4])
    cv_fl.rect(16, 15, 18, 18, tl[4])
    # Right arch (`x=36..54`): 3/4 Glowing Charcoal Brazier Forge & Hammered Golden Genie-Lamps on anvil bench
    cv_fl.rect(37, 17, 44, 24, fs[2])
    cv_fl.disc(40.5, 17, 3.2, 1.8, og[5])
    cv_fl.px(40, 16, yl[5])
    cv_fl.rect(46, 18, 53, 24, wd[3])
    cv_fl.disc(48.5, 16.5, 2.2, 1.5, yl[5])
    cv_fl.disc(51.5, 16.5, 2.0, 1.4, og[4])
    # Turquoise-and-lapis mosaic arch header + sandstone columns
    for y in range(3, 8):
        for x in range(4, 60):
            cv_fl.px(x, y, mosaic_frieze_px(cv_fl, x, y))
    cv_fl.rect(2, 0, 61, 3, cr[4])
    for px0, px1 in ((2, 7), (29, 34), (56, 61)):
        cv_fl.rect(px0, 3, px1, 25, cr[4])
        cv_fl.vline(px0 + 1, 3, 25, cr[5])
        cv_fl.hline(px0, px1, 8, yl[4])
    paint_dark_sandstone_plinth(cv_fl, 2, 61, 32)
    out.append(({
        "id": "de_arcade_forge_loom",
        "name": "실크로드 양탄자 직조기·황동램프 세공 아케이드",
        "role": "arcade_bay",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_fl.to_image()))

    return out


def make_domes_minaret_badgir_stairs(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    tl = pal.ramps["teal"]
    bl = pal.ramps["blue"]
    cr = pal.ramps["cream"]
    cd = pal.ramps["cedar"]
    sl = pal.ramps["soil"]
    fs = pal.ramps["flagstone"]

    # 24. de_crown_golden_dome (4x3 = 64x48, crown, projection="radial_34")
    #     Sultan's Golden & Turquoise Onion Dome: xl=6..xr=57 (rx=25.5), outer rim y_bot=30, center drum y_bot=45 (sag=15px!)
    cv_dm = Canvas(4, 3, pal)
    # Golden crescent spire finial (`y=0..8`)
    cv_dm.disc(31.5, 3.5, 3.2, 3.0, yl[5])
    cv_dm.disc(32.5, 3.0, 2.2, 2.0, (0, 0, 0))  # temporary? NO! Never #000000! Clear to transparent!
    cv_dm.rect(31, 1, 35, 5, None)
    cv_dm.vline(31, 1, 8, yl[5])
    cv_dm.px(30, 2, yl[5])
    cv_dm.px(29, 3, yl[5])
    cv_dm.px(30, 5, yl[5])
    cv_dm.disc(31.5, 7, 2.0, 1.5, og[4])
    # Bulbous Onion Dome (`y=8..32`) + Curved Glazed Lapis Drum (`y=30..45`)
    for x in range(6, 58):
        nx = (x - 31.5) / 26.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(24 - 16.0 * ell))
        y_belly = int(round(23 + 7.0 * ell))
        y_bot = int(round(30 + 15.0 * ell))
        for y in range(y_top, y_bot + 1):
            if y <= y_belly:
                # Gold & turquoise chevron-ribbed dome
                chev = ((x + y) // 4) % 3 == 0
                if chev:
                    col = tl[4] if nx < 0.15 else tl[2]
                elif nx < -0.25:
                    col = yl[5] if y < y_top + 7 else yl[4]
                elif nx < 0.25:
                    col = yl[4] if y < y_top + 6 else og[4]
                else:
                    col = og[3] if y < y_belly - 3 else og[2]
            else:
                # Cylindrical turquoise-and-lapis glazed drum with Kufic gold band
                if y <= y_belly + 2:
                    col = yl[5] if nx < 0.2 else og[3]
                elif y >= y_bot - 1:
                    col = sl[2]
                else:
                    col = mosaic_frieze_px(cv_dm, x, y)
            cv_dm.px(x, y, col)
    out.append(({
        "id": "de_crown_golden_dome",
        "name": "술탄 황금·청록 양파돔 크라운",
        "role": "crown",
        "w": 4,
        "h": 3,
        "projection": "radial_34",
    }, cv_dm.to_image()))

    # 25. de_tower_minaret_top (4x4 = 64x64, tower_top, projection="radial_34")
    #     Overhanging Muqarnas Muezzin Balcony xl=8..xr=55 (w_crown=48px) over shaft x=14..49 (w_shaft=36px -> 12px overhang, sag=28px!)
    cv_mn = Canvas(4, 4, pal)
    cv_mn.vline(31, 0, 6, yl[5])
    cv_mn.disc(31.5, 5, 2.2, 1.8, yl[4])
    # Upper turquoise ribbed onion lantern (`x=16..47, y=6..26`)
    for x in range(16, 48):
        nx = (x - 31.5) / 16.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        yt = int(round(17 - 11.0 * ell))
        yb = int(round(18 + 6.0 * ell))
        for y in range(yt, yb + 1):
            cv_mn.px(x, y, tl[5] if nx < -0.2 else (tl[4] if nx < 0.3 else tl[2]))
    cv_mn.rect(19, 19, 44, 29, cr[4])
    for ax in (22, 30, 38):
        cv_mn.rect(ax, 21, ax + 3, 28, yl[5])
    # Overhanging 360-deg Muqarnas Muezzin Balcony (`xl=8..xr=55`, curving to y=39 at center!)
    for x in range(8, 56):
        nx = (x - 31.5) / 24.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        yr = int(round(27 + 6.0 * ell))
        yd = int(round(31 + 7.0 * ell))
        cv_mn.vline(x, yr, yd, yl[4] if x % 2 == 0 else bl[3])
        cv_mn.vline(x, yd, yd + 3, tl[3] if nx < 0.1 else bl[2])
        cv_mn.px(x, yd + 4, sl[1])
    # Slender Cylindrical Sandstone & Glazed-Tile Minaret Shaft (`x=14..49, y=35..62` with curved gold ring + rooftop pedestal!)
    for x in range(14, 50):
        nx = (x - 31.5) / 18.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        ys = int(round(35 + 6.0 * ell))
        y_collar = int(round(56 + 4.5 * ell))
        for y in range(ys, 63):
            band_y = y - int(round(4.0 * ell))
            if y == 62 or x in (14, 49):
                col = sl[2]
            elif y > y_collar:
                # Octagonal sandstone rooftop pedestal beneath curved gold collar
                col = cr[5] if nx < -0.15 else (cr[4] if nx < 0.25 else cd[3])
            elif y >= y_collar - 1:
                col = yl[5] if nx < 0.2 else og[3]
            elif band_y % 12 in (0, 1, 2):
                col = mosaic_frieze_px(cv_mn, x, band_y)
            else:
                col = cr[5] if nx < -0.2 else (cr[4] if nx < 0.25 else cd[3])
            cv_mn.px(x, y, col)
    out.append(({
        "id": "de_tower_minaret_top",
        "name": "청유리 무카르나스 첨탑 미나레트",
        "role": "tower_top",
        "w": 4,
        "h": 4,
        "projection": "radial_34",
    }, cv_mn.to_image()))

    # 26. de_chimney_badgir_wind (2x2 = 32x32, chimney_topdown — P9 Badgir Windcatcher Tower!)
    cv_bg = Canvas(2, 2, pal)
    # 3/4 Sunlit Sandstone Badgir Crown Rim `□` (`x=4..27, y=2..10`, maxL > 220 >= 95)
    # enclosing deep dark vertical wind-catching shafts `■` (`minL ~ 24 <= 50` in upper 12px!)
    cv_bg.rect(4, 2, 27, 10, cr[6])
    cv_bg.rect(5, 3, 26, 9, cd[5])
    for vx in (7, 14, 21):
        cv_bg.rect(vx, 4, vx + 3, 8, sl[0])  # dark cooling flue shafts in upper 12px (P9!)
    # Sandstone windcatcher tower body with front vertical wind louvers & protruding timber cross-poles
    for y in range(11, 32):
        for x in range(5, 27):
            cv_bg.px(x, y, sandstone_ashlar_px(cv_bg, x, y, seed=79))
    for vx in (8, 14, 20):
        cv_bg.rect(vx, 13, vx + 3, 25, sl[1])
    for py in (15, 22):
        cv_bg.hline(2, 5, py, pal.ramps["wood"][3])
        cv_bg.hline(26, 29, py, pal.ramps["wood"][3])
    out.append(({
        "id": "de_chimney_badgir_wind",
        "name": "페르시아 사암 풍탑(바드기르) 통풍구",
        "role": "chimney_topdown",
        "w": 2,
        "h": 2,
    }, cv_bg.to_image()))

    # 27. de_col_sandstone_3h (1x3 = 16x48, porch_column — P10 unbroken >=42px, C5 y=0..43!)
    cv_col = Canvas(1, 3, pal)
    # Carved lotus/muqarnas capital (`y=0..4`) -> fluted sandstone shaft (`y=5..38`) -> pedestal (`y=39..43`)
    cv_col.hline(3, 12, 0, yl[4])
    cv_col.rect(4, 1, 11, 4, tl[4])
    for y in range(5, 39):
        cv_col.px(5, y, sl[2])
        cv_col.px(6, y, cr[6])
        cv_col.px(7, y, cr[5])
        cv_col.px(8, y, cr[4])
        cv_col.px(9, y, cd[4])
        cv_col.px(10, y, sl[2])
        if y in (15, 27):
            cv_col.hline(5, 10, y, yl[4])
    cv_col.rect(4, 39, 11, 40, yl[4])
    cv_col.rect(3, 41, 12, 43, cd[4])
    cv_col.hline(3, 12, 43, fs[1])
    out.append(({
        "id": "de_col_sandstone_3h",
        "name": "사암 연꽃주두 전경 통기둥 3h",
        "role": "porch_column",
        "w": 1,
        "h": 3,
        "minShaftPx": 42,
    }, cv_col.to_image()))

    # 28. de_terrace_ziggurat_2w (2x2 = 32x32, wall_fence, grounded: True — Battered Ziggurat Retaining Wall)
    cv_zg = Canvas(2, 2, pal)
    for y in range(0, 26):
        for x in range(0, 32):
            # Recessed vertical Babylonian buttress niches (`x=6..12, x=19..25`)
            in_niche = (y >= 5) and ((6 <= x <= 12) or (19 <= x <= 25))
            cv_zg.px(x, y, sandstone_ashlar_px(cv_zg, x, y, seed=83, shade=-1 if in_niche else 0))
    cv_zg.hline(0, 31, 0, cr[6])
    cv_zg.hline(0, 31, 1, yl[4])
    paint_dark_sandstone_plinth(cv_zg, 0, 31, 32)
    out.append(({
        "id": "de_terrace_ziggurat_2w",
        "name": "고대 사암 지구라트 감실 단차 축대 2w",
        "role": "wall_fence",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_zg.to_image()))

    # 29. de_stair_obelisk_4w (4x2 = 64x32, terrace_stair, grounded: True — Twin Golden Solar Obelisk Grand Stair!)
    cv_ob = Canvas(4, 2, pal)
    for si in range(6):
        sy0 = si * 5
        cv_ob.rect(10, sy0, 53, sy0 + 2, cr[5] if si < 2 else cr[4])
        cv_ob.rect(10, sy0 + 3, 53, sy0 + 4, cd[3] if si < 5 else sl[2])
    # Twin Flanking Sandstone Obelisks with Blazing Gold Pyramidion Caps (`x=2..9` & `x=54..61`)!
    for ox0 in (2, 54):
        # Gold pyramidion tip (`y=0..6`)
        for py in range(0, 7):
            hw = max(1, py // 2 + 1)
            cv_ob.hline(ox0 + 4 - hw, ox0 + 3 + hw, py, yl[5] if py < 4 else og[4])
        cv_ob.rect(ox0 + 1, 7, ox0 + 6, 29, cr[5] if ox0 < 30 else cr[4])
        cv_ob.vline(ox0 + 3, 9, 25, yl[4])  # carved solar hieroglyph groove
        cv_ob.rect(ox0, 26, ox0 + 7, 29, cd[3])
    cv_ob.hline(0, 63, 30, sl[2])
    cv_ob.hline(0, 63, 31, fs[0])
    out.append(({
        "id": "de_stair_obelisk_4w",
        "name": "황금 오벨리스크 쌍탑 사암 대계단 4w",
        "role": "terrace_stair",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_ob.to_image()))

    # 30. de_stair_sandstone_2w (2x2 = 32x32, terrace_stair, grounded: True — Overbite C6 Safe!)
    cv_st = Canvas(2, 2, pal)
    for si, (y0, y1, tc_c, rc_c) in enumerate((
        (9, 13, cr[6], cd[3]),
        (14, 18, cr[5], cd[3]),
        (19, 24, cr[4], sl[3]),
        (25, 29, cd[5], sl[2]),
    )):
        cv_st.rect(4, y0, 27, y0 + 2, tc_c)
        if si == 0:
            cv_st.hline(5, 26, y0, yl[4])
        cv_st.rect(4, y0 + 3, 27, y1, rc_c)
    for y in range(8, 30):
        cv_st.rect(1, y, 4, y, cr[5])
        cv_st.rect(27, y, 30, y, cd[4])
    cv_st.hline(1, 30, 30, sl[2])
    cv_st.hline(1, 30, 31, fs[1])
    out.append(({
        "id": "de_stair_sandstone_2w",
        "name": "사암 오버바이트 현관 석계단 2w",
        "role": "terrace_stair",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_st.to_image()))

    # 31. de_crown_turquoise_dome (4x3 = 64x48, crown, projection="radial_34" — Glazed Turquoise Hammam/Apothecary Dome)
    cv_td = Canvas(4, 3, pal)
    cv_td.vline(31, 1, 8, yl[5])
    cv_td.disc(31.5, 4.5, 2.5, 2.5, yl[4])
    cv_td.disc(31.5, 4.5, 1.2, 1.2, tl[5])
    for x in range(6, 58):
        nx = (x - 31.5) / 26.0
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(24 - 16.0 * ell))
        y_belly = int(round(23 + 7.0 * ell))
        y_bot = int(round(30 + 15.0 * ell))
        is_rib = abs((nx * 6.0) - round(nx * 6.0)) < 0.14
        for y in range(y_top, y_bot + 1):
            if y <= y_belly:
                if is_rib:
                    col = yl[5] if nx < 0.1 else og[3]
                elif nx < -0.25:
                    col = tl[5] if y < y_top + 7 else tl[4]
                elif nx < 0.25:
                    col = tl[4] if y < y_top + 6 else tl[3]
                else:
                    col = bl[3] if y < y_belly - 3 else bl[2]
            else:
                if y <= y_belly + 2:
                    col = yl[5] if nx < 0.2 else og[3]
                elif y >= y_bot - 1:
                    col = sl[2]
                else:
                    col = sandstone_ashlar_px(cv_td, x, y, seed=91)
            cv_td.px(x, y, col)
    out.append(({
        "id": "de_crown_turquoise_dome",
        "name": "사마르칸트 청록 타일 늑골 돔 크라운",
        "role": "crown",
        "w": 4,
        "h": 3,
        "projection": "radial_34",
    }, cv_td.to_image()))

    # 32. de_addon_oasis_fountain (2x2 = 32x32, prop_addon, grounded: True — 3/4 Turquoise Courtyard Fountain)
    cv_fn = Canvas(2, 2, pal)
    cv_fn.disc(15.5, 19, 12.5, 8.5, cr[5])
    cv_fn.disc(15.5, 18.5, 10.2, 6.8, tl[4])
    cv_fn.disc(15.5, 18.5, 7.5, 4.8, tl[5])
    cv_fn.rect(14, 10, 17, 19, cr[6])
    cv_fn.disc(15.5, 10, 4.0, 2.2, yl[4])
    cv_fn.disc(15.5, 9.5, 2.5, 1.2, tl[5])
    paint_dark_sandstone_plinth(cv_fn, 4, 27, 32)
    out.append(({
        "id": "de_addon_oasis_fountain",
        "name": "오아시스 청록 타일 팔각 분수대",
        "role": "prop_addon",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_fn.to_image()))

    return out


# ---------------------------------------------------------------------------
# Helper Macro for `deck_9slice`
# ---------------------------------------------------------------------------


def deck_macro(x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": "de_deck_nw",
        "n": "de_deck_n",
        "ne": "de_deck_ne",
        "w_edge": "de_deck_w",
        "center": "de_deck_fill",
        "e_edge": "de_deck_e",
        "sw": "de_deck_sw",
        "s": "de_deck_s",
        "se": "de_deck_se",
    }


# ---------------------------------------------------------------------------
# 5 Desert East Multi-Topology Compounds
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    sand_mids = ["de_wall_sand2f_mA", "de_wall_sand2f_mB"]

    # 1. de-bgen-sultan-golden-dome-palace (courtyard_u, xlarge, 16x11 = 176)
    c1_stamps: list[dict[str, Any]] = [
        # North Palace Main Block (`x=0..15, y=1..6`) + Central Sultan's Golden Onion Dome (`x=6, y=0`)
        {"part": "de_chimney_badgir_wind", "x": 2, "y": 0},
        {"part": "de_chimney_badgir_wind", "x": 12, "y": 0},
        deck_macro(0, 1, 16, 2),
        {"part": "de_crown_golden_dome", "x": 6, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 16, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_r"},
        {"part": "de_win_mashrabiya", "x": 4, "y": 3},
        {"part": "de_win_mashrabiya", "x": 10, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 16, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_portal_iwan_pishtaq", "x": 6, "y": 4},
        {"part": "de_stair_sandstone_2w", "x": 7, "y": 6},
        # West & East 4w 2-Storey `deck_9slice` Flat-Roof Courtyard Wings (`x=0..3` & `x=12..15`, `y=3..10`)
        deck_macro(0, 3, 4, 3),
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"part": "de_win_mashrabiya", "x": 1, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_arcade_souk_carpet", "x": 0, "y": 9},
        deck_macro(12, 3, 4, 3),
        {"macro": "wall_span", "x": 12, "y": 6, "w": 4, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"part": "de_win_mashrabiya", "x": 13, "y": 6},
        {"macro": "wall_span", "x": 12, "y": 8, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"macro": "wall_span", "x": 12, "y": 9, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_arcade_souk_carpet", "x": 12, "y": 9},
    ]

    # 2. de-bgen-grand-souk-bazaar (arcade_hall, large, 14x9 = 126)
    c2_stamps: list[dict[str, Any]] = [
        # Twin Badgir Windcatcher Towers (`P9`) cooling the Grand Souk Hall
        {"part": "de_chimney_badgir_wind", "x": 2, "y": 0},
        {"part": "de_chimney_badgir_wind", "x": 10, "y": 0},
        deck_macro(0, 1, 14, 3),
        {"part": "de_crown_golden_dome", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_r"},
        {"part": "de_win_mashrabiya", "x": 1, "y": 4},
        {"part": "de_win_mashrabiya", "x": 11, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        # 1F Open Carpet & Spice Colonnade Arcades on flanks
        {"part": "de_arcade_souk_carpet", "x": 0, "y": 6},
        {"part": "de_arcade_souk_carpet", "x": 10, "y": 6},
        # Central Forward-Stepping Pishtaq Bazaar Entrance (`凸` projecting +1 tile south to y=8)
        deck_macro(5, 3, 4, 3),
        {"part": "de_portal_iwan_pishtaq", "x": 5, "y": 6},
    ]

    # 3. de-bgen-minaret-madrasa-cloister (cloister_quad, large, 14x10 = 140)
    c3_stamps: list[dict[str, Any]] = [
        # North Madrasa Prayer & Library Hall (`x=3..13, y=0..5` — leaves sky open around West Minaret lantern!)
        deck_macro(3, 1, 11, 2),
        {"part": "de_crown_golden_dome", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 3, "y": 3, "w": 11, "left": "de_wall_sand2f_mA", "mids": sand_mids, "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 3, "y": 4, "w": 11, "left": "de_wall_plinth1f_mA", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_portal_iwan_pishtaq", "x": 5, "y": 3},
        # West 2-Storey Wing (`x=0..3, y=0..9`) crowned by Soaring Glazed Turquoise Minaret (`x=0, y=0`)!
        deck_macro(0, 3, 4, 3),
        {"part": "de_tower_minaret_top", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"part": "de_win_mashrabiya", "x": 1, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 1, "y": 8},
        # East 2-Storey Lecture Wing (`x=10..13, y=3..9`)
        deck_macro(10, 3, 4, 3),
        {"macro": "wall_span", "x": 10, "y": 6, "w": 4, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"part": "de_win_mashrabiya", "x": 11, "y": 6},
        {"macro": "wall_span", "x": 10, "y": 8, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 11, "y": 8},
        # South Glazed-Tile Open Horseshoe-Arch Cloister Screen (`x=4..9, y=8..9`) framing spacious 6x2 Open Quad (`x=4..9, y=6..7`)!
        {"part": "de_piloti_cloister_2w", "x": 4, "y": 8},
        {"part": "de_piloti_cloister_2w", "x": 6, "y": 8},
        {"part": "de_piloti_cloister_2w", "x": 8, "y": 8},
    ]

    # 4. de-bgen-sandstone-ziggurat-temple (terrace_acropolis, xlarge, 16x11 = 176)
    c4_stamps: list[dict[str, Any]] = [
        # Tier 3: Apex Solar Sanctuary (`x=5..10, y=0..4`)
        deck_macro(5, 2, 6, 3),
        {"part": "de_crown_golden_dome", "x": 6, "y": 0},
        # Tier 2: Middle Stepped Ziggurat Terrace (`x=2..13, y=4..8`) + Golden Sun-Sanctuary Gate (`x=6..9, y=6..8`)
        deck_macro(2, 4, 12, 3),
        {"macro": "wall_span", "x": 2, "y": 7, "w": 12, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_terrace_ziggurat_2w", "x": 2, "y": 7},
        {"part": "de_terrace_ziggurat_2w", "x": 4, "y": 7},
        {"part": "de_terrace_ziggurat_2w", "x": 10, "y": 7},
        {"part": "de_terrace_ziggurat_2w", "x": 12, "y": 7},
        {"part": "de_portal_sun_sanctuary", "x": 6, "y": 6},
        # Tier 1: Broad Lower Ziggurat Base (`x=0..15, y=9..10`) + Central Twin-Obelisk Grand Stair (`x=6..9, y=9..10`)
        {"part": "de_terrace_ziggurat_2w", "x": 0, "y": 9},
        {"part": "de_terrace_ziggurat_2w", "x": 2, "y": 9},
        {"part": "de_terrace_ziggurat_2w", "x": 4, "y": 9},
        {"part": "de_terrace_ziggurat_2w", "x": 10, "y": 9},
        {"part": "de_terrace_ziggurat_2w", "x": 12, "y": 9},
        {"part": "de_terrace_ziggurat_2w", "x": 14, "y": 9},
        {"part": "de_stair_obelisk_4w", "x": 6, "y": 9},
    ]

    # 5. de-bgen-caravanserai-oasis-inn (canopy_annex, large, 12x9 = 108)
    c5_stamps: list[dict[str, Any]] = [
        # Main 2-Storey Sandstone Caravanserai Block (`x=0..7, y=0..7`)
        {"part": "de_chimney_badgir_wind", "x": 1, "y": 0},
        deck_macro(0, 1, 8, 2),
        {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_mA"},
        {"part": "de_win_mashrabiya", "x": 1, "y": 3},
        {"part": "de_win_mashrabiya", "x": 5, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_mA"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_mA"},
        # South-Projecting Silk Awning Canopy + Full-Height Sandstone Columns (`P10`+`C5`) + Overbite Stair (`C6`)
        {"part": "de_canopy_silk_awning", "x": 2, "y": 5},
        {"part": "de_col_sandstone_3h", "x": 2, "y": 5},
        {"part": "de_col_sandstone_3h", "x": 5, "y": 5},
        {"part": "de_stair_sandstone_2w", "x": 3, "y": 7},
        # Right 4w Camel-Stable & Carpet Annex (`x=8..11, y=3..7`)
        deck_macro(7, 3, 5, 3),
        {"macro": "wall_span", "x": 8, "y": 6, "w": 4, "left": "de_wall_plinth1f_mA", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_arcade_souk_carpet", "x": 8, "y": 6},
    ]

    # 6. de-bgen-carpet-weaver-atelier (arcade_hall, medium, 9x7 = 63)
    c6_stamps: list[dict[str, Any]] = [
        {"part": "de_chimney_badgir_wind", "x": 6, "y": 0},
        deck_macro(0, 1, 9, 2),
        {"macro": "wall_span", "x": 0, "y": 3, "w": 9, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        # Right 1F Open Persian Carpet-Loom & Silk Bazaar Arcade (`x=5..8, y=4..5`)
        {"part": "de_arcade_forge_loom", "x": 5, "y": 4},
        # Left Forward-Stepping Pishtaq Atelier Entrance (`x=1..4`, stepping +1 tile south to y=6)
        deck_macro(1, 2, 4, 2),
        {"part": "de_portal_iwan_pishtaq", "x": 1, "y": 4},
    ]

    # 7. de-bgen-spice-perfume-apothecary (canopy_annex, medium, 8x7 = 56)
    c7_stamps: list[dict[str, Any]] = [
        # Left 6w 2-Storey Turquoise-Domed Apothecary Main Block (`x=0..5, y=0..5`)
        deck_macro(0, 0, 6, 3),
        {"part": "de_crown_turquoise_dome", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_mA"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_mA"},
        # South-Projecting Silk Awning Canopy + Sandstone Columns (P10+C5) + Overbite Stair (C6)
        {"part": "de_canopy_silk_awning", "x": 1, "y": 3},
        {"part": "de_col_sandstone_3h", "x": 1, "y": 3},
        {"part": "de_col_sandstone_3h", "x": 4, "y": 3},
        {"part": "de_stair_sandstone_2w", "x": 2, "y": 5},
        # Stepped-down Right Mashrabiya Spice-Vault Annex (`x=5..7, y=1..5`)
        deck_macro(5, 1, 3, 2),
        {"macro": "wall_span", "x": 5, "y": 3, "w": 3, "left": "de_wall_sand2f_mA", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 5, "y": 4, "w": 3, "left": "de_wall_plinth1f_mA", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 6, "y": 4},
    ]

    # 8. de-bgen-brass-lamp-smithy (arcade_hall, medium, 8x7 = 56)
    c8_stamps: list[dict[str, Any]] = [
        {"part": "de_chimney_badgir_wind", "x": 5, "y": 0},
        deck_macro(0, 1, 8, 2),
        {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        # Right 1F Open Charcoal Brazier & Golden Genie-Lamp Smithy Arcade (`x=4..7, y=4..5`)
        {"part": "de_arcade_forge_loom", "x": 4, "y": 4},
        # Left Forward-Stepping Golden Sun-Emblem Smithy Gate (`x=0..3`, stepping +1 tile south to y=6)
        deck_macro(0, 2, 4, 2),
        {"part": "de_portal_sun_sanctuary", "x": 0, "y": 4},
    ]

    # 9. de-bgen-oasis-bathhouse-hammam (cloister_quad, large, 10x8 = 80)
    c9_stamps: list[dict[str, Any]] = [
        # North Steam-Dome Hammam Caldarium Hall (`x=0..9, y=0..4`)
        {"part": "de_chimney_badgir_wind", "x": 0, "y": 0},
        {"part": "de_chimney_badgir_wind", "x": 8, "y": 0},
        deck_macro(0, 1, 10, 2),
        {"part": "de_crown_turquoise_dome", "x": 3, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 10, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_portal_iwan_pishtaq", "x": 3, "y": 2},
        # West 3w Bathing & Massage Wing (`x=0..2, y=2..7`)
        deck_macro(0, 2, 3, 2),
        {"macro": "wall_span", "x": 0, "y": 4, "w": 3, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 0, "y": 6},
        # East 3w Bathing & Dressing Wing (`x=7..9, y=2..7`)
        deck_macro(7, 2, 3, 2),
        {"macro": "wall_span", "x": 7, "y": 4, "w": 3, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 3, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 7, "y": 6},
        # South Glazed-Tile Open Horseshoe-Arch Cloister Screen (`x=3..6, y=6..7`) + Inner Fountain (`x=4..5, y=4..5`)
        {"part": "de_addon_oasis_fountain", "x": 4, "y": 4},
        {"part": "de_piloti_cloister_2w", "x": 3, "y": 6},
        {"part": "de_piloti_cloister_2w", "x": 5, "y": 6},
    ]

    # 10. de-bgen-astrologer-windtower-house (asymmetric_tower_l, medium, 9x7 = 63)
    c10_stamps: list[dict[str, Any]] = [
        # Left 6w Badgir Windtower Astrologer Residence (`x=0..5, y=0..5`)
        {"part": "de_chimney_badgir_wind", "x": 1, "y": 0},
        deck_macro(0, 1, 6, 2),
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_mA"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_mA"},
        {"part": "de_portal_iwan_pishtaq", "x": 1, "y": 3},
        {"part": "de_stair_sandstone_2w", "x": 2, "y": 5},
        # Right 4w Star-Minaret Observatory Tower stepping +1 tile south (`x=5..8, y=0..6`)
        deck_macro(5, 3, 4, 2),
        {"part": "de_tower_minaret_top", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 5, "y": 5, "w": 4, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 6, "y": 5},
    ]

    # 11. de-bgen-camel-merchant-guild (courtyard_u, large, 10x8 = 80)
    c11_stamps: list[dict[str, Any]] = [
        # North Golden-Domed Merchant Guild Counting-House (`x=0..9, y=0..5`)
        deck_macro(0, 0, 10, 3),
        {"part": "de_crown_golden_dome", "x": 3, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 10, "left": "de_wall_sand2f_l", "mids": sand_mids, "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_portal_iwan_pishtaq", "x": 3, "y": 3},
        {"part": "de_stair_sandstone_2w", "x": 4, "y": 5},
        # West 3w Moneychanger & Caravan Ledger Wing projecting to y=7 (`x=0..2, y=2..7`)
        deck_macro(0, 2, 3, 2),
        {"macro": "wall_span", "x": 0, "y": 4, "w": 3, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 0, "y": 6},
        # East 3w Silk & Bullion Vault Wing projecting to y=7 (`x=7..9, y=2..7`)
        deck_macro(7, 2, 3, 2),
        {"macro": "wall_span", "x": 7, "y": 4, "w": 3, "left": "de_wall_sand2f_l", "mids": ["de_wall_sand2f_mB"], "right": "de_wall_sand2f_r"},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 3, "left": "de_wall_plinth1f_l", "mids": ["de_wall_plinth1f_mA"], "right": "de_wall_plinth1f_r"},
        {"part": "de_win_mashrabiya", "x": 7, "y": 6},
    ]

    return [
        {
            "id": "de-bgen-sultan-golden-dome-palace",
            "name": "술탄 황금 돔 오아시스 대궁전",
            "topology": "courtyard_u",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "술탄 황금궁전",
                "en": "SULTAN PALACE",
                "ja": "スルタン黄金宮",
                "zh": "苏丹黄金宫殿",
            },
            "passableCells": [
                [4, 7], [5, 7], [6, 7], [9, 7], [10, 7], [11, 7],
                [4, 8], [5, 8], [6, 8], [7, 8], [8, 8], [9, 8], [10, 8], [11, 8],
                [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9], [10, 9], [11, 9],
                [4, 10], [5, 10], [6, 10], [7, 10], [8, 10], [9, 10], [10, 10], [11, 10],
            ],
            "tags": ["desert-east", "palace", "sultan", "golden-dome", "courtyard"],
            "description": "3/4 황금·청록 양파돔과 청유리 타일 말발굽 아치 이완 대문이 솟은 북측 대전과 좌·우 9-Slice 평지붕 사암 회랑이 오아시스 중정을 ㄷ자로 감싸는 대궁전.",
            "stamps": c1_stamps,
        },
        {
            "id": "de-bgen-grand-souk-bazaar",
            "name": "실크로드 대상 바자르 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 14,
            "h": 9,
            "door": {"dx": 6, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "실크로드 바자르",
                "en": "GRAND BAZAAR",
                "ja": "大バザール",
                "zh": "丝路大巴扎",
            },
            "tags": ["desert-east", "souk", "bazaar", "market", "badgir"],
            "description": "쌍둥이 사암 풍탑(바드기르)과 황금 돔 아래 1층 비단 차양·페르시아 양탄자·향신료 열주 회랑이 펼쳐지고 중앙 이완 대문이 돌출된 대상 바자르.",
            "stamps": c2_stamps,
        },
        {
            "id": "de-bgen-minaret-madrasa-cloister",
            "name": "청유리 타일 마드라사 대학원",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "청유리 마드라사",
                "en": "ROYAL MADRASA",
                "ja": "青釉マドラサ",
                "zh": "青釉经学院",
            },
            "passableCells": [
                [4, 6], [5, 6], [6, 6], [7, 6], [8, 6], [9, 6],
                [4, 7], [5, 7], [6, 7], [7, 7], [8, 7], [9, 7],
                [5, 9], [8, 9],
            ],
            "tags": ["desert-east", "madrasa", "minaret", "cloister", "academy"],
            "description": "무카르나스 발코니 청유리 첨탑 미나레트와 황금 돔 북측 강당, 동·서 학사동, 남측 말발굽아치 열주 회랑이 안뜰을 ㅁ자로 감싸는 마드라사 대학원.",
            "stamps": c3_stamps,
        },
        {
            "id": "de-bgen-sandstone-ziggurat-temple",
            "name": "고대 태양신 사암 지구라트 신전",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "태양신 지구라트",
                "en": "SUN ZIGGURAT",
                "ja": "太陽神ジッグラト",
                "zh": "太阳神金字形神塔",
            },
            "tags": ["desert-east", "ziggurat", "temple", "ancient", "obelisk"],
            "description": "3단으로 체감되는 사암 감실 단차 테라스와 쌍둥이 황금 오벨리스크 중앙 대계단 위에 날개 달린 태양원반 황금 성소문을 세운 고대 지구라트 신전.",
            "stamps": c4_stamps,
        },
        {
            "id": "de-bgen-caravanserai-oasis-inn",
            "name": "낙타 대상 카라반사라이 여관",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "카라반사라이",
                "en": "CARAVANSERAI",
                "ja": "キャラバンサライ",
                "zh": "沙漠商队驿站",
            },
            "tags": ["desert-east", "caravanserai", "inn", "oasis", "canopy"],
            "description": "사암 풍탑 본관 남향으로 붉은·황금 비단 차양 캐노피와 연꽃주두 사암 통기둥, 오버바이트 석계단이 돌출되고 우측에 낙타·양탄자 행랑을 둔 대상 여관.",
            "stamps": c5_stamps,
        },
        {
            "id": "de-bgen-carpet-weaver-atelier",
            "name": "페르시아 양탄자·비단 직조방",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "양탄자 직조방",
                "en": "CARPET LOOM",
                "ja": "絨毯織物工房",
                "zh": "波斯地毯织坊",
            },
            "tags": ["desert-east", "carpet", "weaver", "silk", "atelier"],
            "description": "바드기르 풍탑 아래 우측 1층 개방 열주 아케이드에 수직 목조 양탄자 직조기가 놓이고 좌측 청유리 타일 이완 대문이 돌출된 직조 공방.",
            "stamps": c6_stamps,
        },
        {
            "id": "de-bgen-spice-perfume-apothecary",
            "name": "사막 향신료·향유 약재상",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "향신료 약재상",
                "en": "SPICE SHOP",
                "ja": "香辛料香油店",
                "zh": "香料香油药铺",
            },
            "tags": ["desert-east", "spice", "perfume", "apothecary", "shop"],
            "description": "청록 늑골 타일 돔과 비단 줄무늬 차양 캐노피, 연꽃주두 사암 통기둥 본채 우측에 마슈라비야 향유·약재 보관 별관을 덧붙인 약재상.",
            "stamps": c7_stamps,
        },
        {
            "id": "de-bgen-brass-lamp-smithy",
            "name": "황동 램프·세공 대장간",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "황동램프 공방",
                "en": "LAMP SMITHY",
                "ja": "真鍮ランプ鍛冶",
                "zh": "黄铜神灯匠坊",
            },
            "tags": ["desert-east", "brass-lamp", "smithy", "metalsmith", "artisan"],
            "description": "사암 풍탑 환기구 아래 숯불 화로와 황금 램프 세공대가 드러나는 우측 개방 아케이드와 좌측 태양문장 황금 대문이 결합된 황동 세공 대장간.",
            "stamps": c8_stamps,
        },
        {
            "id": "de-bgen-oasis-bathhouse-hammam",
            "name": "청록 타일 돔 오아시스 하맘 목욕탕",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 2, "w": 1, "h": 1},
            "labels": {
                "ko": "오아시스 하맘",
                "en": "OASIS HAMMAM",
                "ja": "青釉ハマム浴場",
                "zh": "绿洲青釉浴场",
            },
            "passableCells": [
                [3, 5], [6, 5],
                [3, 7], [6, 7],
            ],
            "tags": ["desert-east", "hammam", "bathhouse", "oasis", "cloister"],
            "description": "청록 늑골 온수 돔과 쌍둥이 환기 풍탑이 솟은 북측 온탕실, 동·서 마슈라비야 탈의동, 팔각 분수 안뜰과 남측 말발굽아치 회랑이 ㅁ자로 둘러싼 하맘 목욕탕.",
            "stamps": c9_stamps,
        },
        {
            "id": "de-bgen-astrologer-windtower-house",
            "name": "바드기르 풍탑 점성술사 저택",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "점성술사 저택",
                "en": "ASTROLOGER",
                "ja": "風塔占星術館",
                "zh": "风塔占星师宅",
            },
            "tags": ["desert-east", "astrologer", "windtower", "badgir", "observatory"],
            "description": "바드기르 사암 풍탑과 청유리 이완 대문을 갖춘 본채 우측에 무카르나스 발코니 청록 천문 관측 첨탑이 남향 돌출된 점성술사 저택.",
            "stamps": c10_stamps,
        },
        {
            "id": "de-bgen-camel-merchant-guild",
            "name": "실크로드 대상 환전·교역소",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "대상 교역소",
                "en": "CAMEL GUILD",
                "ja": "隊商両替商館",
                "zh": "丝路商队钱庄",
            },
            "passableCells": [
                [3, 6], [6, 6],
                [3, 7], [4, 7], [5, 7], [6, 7],
            ],
            "tags": ["desert-east", "merchant-guild", "caravan", "exchange", "courtyard"],
            "description": "황금 양파돔이 얹힌 북측 금고·환전 본관과 좌·우 3칸 마슈라비야 사암 행랑이 대상 거래 중정을 ㄷ자로 감싸는 실크로드 대상 교역소.",
            "stamps": c11_stamps,
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_deck_9slice_parts(pal))
    authored.extend(make_walls_and_band(pal))
    authored.extend(make_openings_portals_arcades(pal))
    authored.extend(make_domes_minaret_badgir_stairs(pal))

    assert 24 <= len(authored) <= 36, f"Expected 24..36 parts, got {len(authored)}"

    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        im.save(PARTS_DIR / fname, format="PNG", optimize=True)
        parts_manifest.append({**pdef, "file": fname})

    kit_doc = {
        "kitId": "desert-east-bgen-v1",
        "title": "사막·동양 실크로드(desert_east) 조립형 중·대형(M·L·XL) 11종 시공 건축 키트 v1",
        "summary": "사암 9-Slice 파라펫·황금/청록 돔·이완 대문·바드기르 풍탑·지구라트 조립 부품 33종 및 랜드마크·오아시스 상점 11종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["desert-east", "oasis", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    KIT_JSON.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(KIT_JSON, write_assembled=True)
    for w in warnings:
        print(f"[WARN] {w}")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1

    render_qa_sheets(spec, part_images, compounds, OUT_ROOT / "qa")
    stats = build_modular_store_pack(KIT_JSON, OUT_ROOT / "dist-pack")
    print(
        f"[OK] desert-east-bgen-v1: {len(part_images)} parts, {len(compounds)} compounds, "
        f"dedup saved {stats['dedupSavingsPct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
