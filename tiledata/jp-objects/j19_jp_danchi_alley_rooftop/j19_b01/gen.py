#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J19 batch j19_b01.

Slug: j19_jp_danchi_alley_rooftop / Batch: j19_b01
Title: 일본 주택가 대문·담장·현관·우편함 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. jp-j19-house-block-wall (4x2 = 64x32, Class A)
# Classic grey Japanese residential concrete-block perimeter wall (blokkubei)
# with weathered top coping, sukashi-burokku pierced row, and moss base.
# ---------------------------------------------------------------------------
def make_house_block_wall() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    con = R["concrete"]
    pav = R["pavement"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground drop shadow (bottom-right)
    c.rect(3, 29, 62, 30, asp[0])
    c.hline(4, 61, 31, asp[1])

    # Main wall bounding outline (x=1..61, y=3..29)
    c.rect(1, 3, 61, 29, con[0])

    # Top 3/4 coping slab (y=3..9 -> 7px deep flat top surface!)
    c.hline(2, 60, 3, con[1])  # back outline
    c.rect(2, 4, 60, 8, con[5])  # sunlit flat concrete coping top
    c.hline(2, 60, 4, con[4])  # slight rear bevel
    c.hline(2, 60, 9, con[6])  # crisp 1px front lip highlight
    c.hline(2, 60, 10, con[1])  # 1px overhang eave shadow

    # Coping slab joints (every 15px) + weathering speckles & moss spots
    for jx in (16, 31, 46):
        c.vline(jx, 4, 8, con[3])
        c.px(jx + 1, 5, con[6])
        c.px(jx, 9, con[4])
    for wx, wy, wc in [
        (6, 6, con[4]), (7, 6, con[4]), (12, 5, con[6]), (21, 7, con[4]),
        (26, 5, mos[2]), (27, 6, mos[3]), (36, 6, con[4]), (41, 7, con[6]),
        (51, 5, mos[2]), (55, 7, con[4]), (58, 6, con[4]),
    ]:
        c.px(wx, wy, wc)

    # End pilasters (slightly proud thicker block columns at x=2..7 and x=55..60)
    # Center block courses (x=2..60, y=11..28)
    c.rect(2, 11, 60, 28, con[3])

    # Course 1 (y=11..15): Iconic Japanese sukashi-burokku (pierced decorative breeze blocks)
    # 6 block cells across
    block_w = 10
    for bi in range(6):
        bx0 = 2 + bi * block_w
        bx1 = min(60, bx0 + block_w - 1)
        # Top-left block highlight
        c.hline(bx0 + 1, bx1 - 1, 11, con[4])
        c.vline(bx0, 11, 15, con[2])
        # Pierced diamond/slot opening inside intermediate blocks (bi=1..4)
        if 1 <= bi <= 4:
            cx = (bx0 + bx1) // 2
            # Recessed dark cutout showing sky/shadow depth + sunlit lower sill
            c.rect(cx - 2, 12, cx + 2, 14, con[1])
            c.hline(cx - 1, cx + 1, 13, asp[0])
            c.px(cx, 12, asp[0])
            c.hline(cx - 1, cx + 1, 14, con[5])  # inner bottom sill catching top-left sun
            # Rain streak below pierced block
            c.vline(cx - 1, 16, 18, con[2])
        else:
            # Solid end-pier block face with recessed panel detail
            c.rect(bx0 + 2, 12, bx1 - 2, 14, con[4])
            c.px(bx0 + 2, 12, con[5])

    c.hline(2, 60, 16, con[1])  # horizontal mortar joint 1

    # Course 2 (y=17..21): Staggered standard CMU blocks (offset by 5px)
    for mx in range(7, 60, 10):
        c.vline(mx, 17, 21, con[1])
        c.vline(mx + 1, 17, 21, con[4])
    c.hline(2, 60, 17, con[4])
    # Subtle block texture & rain stains
    for sx, sy in [(5, 19), (14, 20), (15, 19), (24, 18), (33, 20), (44, 19), (53, 20)]:
        c.px(sx, sy, con[2])
    for hx, hy in [(9, 18), (20, 18), (39, 18), (50, 18)]:
        c.px(hx, hy, con[5])

    c.hline(2, 60, 22, con[1])  # horizontal mortar joint 2

    # Course 3 (y=23..26): Aligned CMU blocks
    for mx in range(12, 60, 10):
        c.vline(mx, 23, 26, con[1])
        c.vline(mx + 1, 23, 26, con[4])
    c.hline(2, 60, 23, con[4])
    c.hline(2, 60, 26, con[2])

    # Base concrete plinth curb (y=27..28)
    c.hline(2, 60, 27, pav[3])
    c.hline(2, 60, 28, pav[1])

    # Creeping damp moss patches along lower blocks & mortar base
    moss_clusters = [
        (4, 27, 4), (5, 26, 3), (6, 27, 2), (11, 27, 3), (12, 25, 2), (13, 26, 4),
        (14, 27, 3), (22, 27, 2), (23, 26, 3), (24, 27, 4), (25, 25, 2), (26, 27, 3),
        (35, 27, 3), (36, 26, 4), (37, 27, 2), (47, 26, 2), (48, 25, 3), (49, 26, 4),
        (50, 27, 3), (51, 27, 2), (57, 27, 3), (58, 26, 2),
    ]
    for mx, my, mi in moss_clusters:
        c.px(mx, my, mos[mi])
    # Tiny bright green weed tufts at footing
    for tx in (13, 24, 49):
        c.px(tx, 28, fol[3])
        c.px(tx + 1, 28, mos[4])

    return c


# ---------------------------------------------------------------------------
# 2. jp-j19-house-sliding-gt (4x3 = 64x48, Class A)
# Japanese suburban house dark-wood-and-aluminum slatted sliding entry gate
# set between concrete gateposts.
# ---------------------------------------------------------------------------
def make_house_sliding_gt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    pav = R["pavement"]
    asp = R["asphalt"]
    yel = R["yellow"]
    cre = R["cream"]
    mos = R["moss"]

    # Ground shadow & stone threshold track (y=41..46)
    c.rect(3, 44, 62, 46, asp[0])
    # Threshold stone & sliding track between posts (x=12..51, y=38..44)
    c.rect(12, 38, 51, 44, pav[2])
    c.hline(12, 51, 39, pav[4])
    c.hline(12, 51, 41, stl[1])  # recessed steel guide rail groove
    c.hline(12, 51, 42, stl[4])  # sunlit stainless rail bar
    c.hline(12, 51, 43, pav[1])

    # Sliding slatted wood-and-aluminum gate (x=12..51, y=9..42)
    # 3/4 Top aluminum header bar (y=9..14: 5px visible flat top + 1px front highlight)
    c.hline(12, 51, 9, stl[1])
    c.rect(12, 10, 51, 13, ibu[5])  # brushed aluminum top plane
    c.hline(12, 51, 10, ibu[4])
    c.hline(12, 51, 13, ibu[6])  # crisp front edge of top rail
    c.hline(12, 51, 14, stl[2])  # front upper fascia of aluminum frame
    c.hline(12, 51, 15, dkw[0])  # under-header shadow

    # Gate perimeter vertical stiles & bottom aluminum rail
    c.rect(12, 14, 14, 41, stl[3])
    c.vline(13, 14, 41, ibu[5])
    c.rect(49, 14, 51, 41, stl[2])
    c.vline(50, 14, 41, stl[4])
    # Bottom aluminum kickplate (y=37..41)
    c.rect(13, 37, 50, 40, stl[3])
    c.hline(13, 50, 37, ibu[5])
    c.hline(13, 50, 40, stl[1])
    # Gate wheel rollers peeking at bottom
    c.rect(16, 41, 18, 42, stl[2])
    c.rect(45, 41, 47, 42, stl[2])

    # Vertical dark-wood koushi slats (x=15..48, y=16..36)
    c.rect(15, 16, 48, 36, dkw[0])  # dark gap between slats
    for sx in range(15, 48, 3):
        # 2px wide rich cedar/walnut slat + 1px gap
        c.vline(sx, 16, 36, ced[3])      # sunlit left face of slat
        c.vline(sx + 1, 16, 36, wod[3])  # shaded right face of slat
        # Subtle wood grain variations
        c.px(sx, 18 + (sx % 5), ced[4])
        c.px(sx + 1, 29 - (sx % 4), wod[2])

    # Middle horizontal aluminum cross-bar (y=25..27)
    c.hline(14, 49, 25, ibu[5])
    c.hline(14, 49, 26, stl[3])
    c.hline(14, 49, 27, dkw[0])

    # Vertical modern sliding handle & lock plate on right side (x=44..47, y=21..31)
    c.rect(44, 21, 47, 31, stl[1])
    c.rect(45, 22, 46, 30, ibu[6])
    c.px(45, 26, stl[2])  # cylinder keyhole
    c.px(45, 28, yel[4])  # tiny brass latch indicator

    # Left & Right Concrete Gateposts (monchuu): x=2..12 and x=51..61, y=5..44
    for px0, px1 in ((2, 12), (51, 61)):
        # Outer dark contour
        c.rect(px0, 5, px1, 44, con[0])
        # 3/4 Top stone cap (y=6..11 -> 6px flat top surface)
        c.rect(px0 + 1, 6, px1 - 1, 10, con[5])
        c.hline(px0 + 1, px1 - 1, 6, con[4])
        c.hline(px0 + 1, px1 - 1, 11, con[6])  # front cap edge
        c.hline(px0 + 1, px1 - 1, 12, con[1])  # cap overhang shadow

        # Small warm frosted porch-lamp cube mounted on left gatepost top!
        if px0 == 2:
            c.rect(5, 2, 9, 7, stl[1])
            c.hline(6, 8, 3, cre[6])   # lamp top
            c.rect(6, 4, 8, 6, yel[4]) # warm glowing frosted glass
            c.px(6, 4, yel[5])
            c.hline(5, 9, 7, stl[2])   # lamp base plinth
            c.hline(6, 9, 8, con[3])   # cast shadow on pillar cap

        # Front elevation of concrete pillar (y=13..43)
        c.rect(px0 + 1, 13, px1 - 1, 43, con[3])
        c.vline(px0 + 1, 13, 43, con[4])  # left sunlit edge
        c.vline(px1 - 1, 13, 43, con[2])  # right shaded edge
        # Horizontal decorative block joints
        for jy in (19, 26, 33, 39):
            c.hline(px0 + 1, px1 - 1, jy, con[2])
            c.hline(px0 + 1, px1 - 2, jy + 1, con[4])
        # Small brass/wood nameplate on left pillar
        if px0 == 2:
            c.rect(4, 15, 10, 17, dkw[2])
            c.hline(5, 9, 16, cre[5])
            c.px(6, 16, dkw[2])
            c.px(8, 16, dkw[2])
        # Plinth & subtle moss at base
        c.rect(px0 + 1, 41, px1 - 1, 43, pav[2])
        c.px(px0 + 2, 42, mos[2])
        c.px(px0 + 3, 43, mos[3])

    return c


# ---------------------------------------------------------------------------
# 3. jp-j19-house-intercom-p (2x3 = 32x48, Class A)
# Slim modern Japanese residential entry pillar combining family nameplate,
# camera intercom, porch light, and mail slot.
# ---------------------------------------------------------------------------
def make_house_intercom_p() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    ced = R["cedar"]
    wod = R["wood"]
    gls = R["glass"]
    yel = R["yellow"]
    red = R["red"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    fol = R["foliage"]
    pnk = R["pink"]

    # Ground contact shadow
    c.rect(6, 44, 28, 46, asp[0])

    # Low stone planter curb base around pillar foot (x=4..26, y=38..44)
    c.rect(4, 38, 26, 44, con[0])
    c.rect(5, 39, 25, 41, con[5])  # curb 3/4 top rim
    c.rect(5, 42, 25, 43, con[3])  # curb front face
    c.hline(5, 25, 41, con[6])

    # Main functional pillar body (x=7..23, y=6..41)
    c.rect(7, 6, 23, 41, kur[1])  # crisp dark charcoal frame

    # 3/4 Top surface of pillar (y=7..11 -> 5px deep visible top plane!)
    c.rect(8, 7, 11, 11, ced[4])   # left timber strip top
    c.rect(12, 7, 22, 11, cwh[4])  # right ceramic white panel top
    c.hline(8, 11, 11, ced[5])     # front top edge wood
    c.hline(12, 22, 11, whi[6])    # front top edge white
    c.hline(8, 22, 12, cwh[1])     # 1px top overhang shadow

    # Modern frosted glass porch lamp mounted on top-right of pillar (x=13..21, y=2..8)
    c.rect(13, 2, 21, 8, kur[1])
    c.rect(14, 3, 20, 4, whi[6])   # lamp 3/4 top cap
    c.rect(14, 5, 20, 7, yel[4])   # glowing warm LED diffuser
    c.hline(14, 19, 5, yel[5])
    c.hline(13, 21, 8, stl[2])     # brushed metal collar

    # Front elevation (y=13..40): Left cedar slat accent (x=8..11) + Right white ceramic face (x=12..22)
    c.rect(8, 13, 11, 40, ced[3])
    c.vline(8, 13, 40, ced[4])
    c.vline(10, 13, 40, wod[3])
    c.vline(11, 13, 40, wod[1])  # vertical shadow groove

    c.rect(12, 13, 22, 40, whi[5])
    c.vline(22, 13, 40, cwh[3])
    # Subtle ceramic tile horizontal joints
    for ty in (20, 29, 36):
        c.hline(12, 22, ty, cwh[2])

    # 1) Family Nameplate (hyousatsu) at y=14..18, x=13..21 (asymmetric surname strokes)
    c.rect(13, 14, 21, 18, kur[2])
    c.hline(13, 21, 14, stl[4])  # silver top trim
    for kx, ky in [(14, 16), (15, 15), (15, 16), (15, 17), (17, 16), (18, 16), (19, 17), (20, 16)]:
        c.px(kx, ky, whi[6])

    # 2) Camera Intercom unit at y=21..27, x=14..20
    c.rect(14, 21, 20, 27, kur[1])
    c.rect(15, 22, 19, 26, stl[2])
    # Camera lens window
    c.rect(16, 22, 18, 24, gls[1])
    c.px(16, 22, gls[5])  # lens reflection glint
    c.px(17, 23, gls[3])
    # Call button + red status LED
    c.hline(16, 18, 25, stl[5])
    c.px(15, 25, red[4])

    # 3) Built-in stainless mail slot & drop box front (y=30..35, x=13..21)
    c.rect(13, 30, 21, 35, stl[2])
    c.rect(14, 31, 20, 32, stl[5])  # mail flap
    c.hline(14, 20, 31, whi[6])
    c.hline(14, 20, 33, kur[0])     # dark slot shadow
    c.hline(14, 20, 34, stl[4])

    # Tiny decorative greenery & flowers planted at the base curb corners!
    for fx, fy, fc in [
        (5, 38, fol[3]), (6, 37, fol[4]), (6, 39, fol[2]), (7, 38, fol[5]), (5, 37, pnk[4]),
        (24, 38, fol[4]), (25, 37, fol[5]), (25, 39, fol[2]), (23, 39, fol[3]), (24, 37, red[4]),
    ]:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 4. jp-j19-house-porch-roof (4x3 = 64x48, Class A)
# Small dark-clay tiled Japanese residential front-door porch canopy roof
# supported by timber brackets.
# ---------------------------------------------------------------------------
def make_house_porch_roof() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kaw = R["kawara"]
    ibu = R["ibushi"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    kin = R["kinari"]
    stn = R["stone"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground shadow under stone porch step & side posts
    c.rect(5, 44, 60, 46, asp[0])

    # Backing house doorway wall section (x=5..58, y=4..43) — strictly orthographic vertical sides
    c.rect(5, 4, 58, 43, dkw[1])
    # Wall top coping (3/4 top thickness y=5..7 behind roof flashing)
    c.rect(6, 5, 57, 6, cre[5])
    c.hline(6, 57, 7, cre[6])
    # Warm stucco wall below canopy (y=25..41)
    c.rect(6, 25, 57, 41, cre[4])
    # Deep eave cast shadow across upper wall under canopy (y=25..29)
    c.rect(6, 25, 57, 28, kin[0])
    c.hline(6, 57, 29, cre[2])

    # Recessed slatted cedar genkan entrance doorway centered under canopy (x=22..41, y=27..41)
    c.rect(21, 26, 42, 41, dkw[1])
    c.rect(22, 27, 41, 41, wod[3])
    # Frosted glass + wood lattice panels (koushi-do)
    for gx in range(24, 40, 3):
        c.vline(gx, 28, 39, gls[4])
        c.vline(gx + 1, 28, 39, ced[3])
        c.px(gx, 29, gls[5])
    # Horizontal muntin bars
    for gy in (31, 35, 39):
        c.hline(23, 40, gy, wod[2])
    # Door handle on right
    c.rect(38, 33, 39, 36, ibu[5])

    # Warm glowing wooden genkan wall lantern on left of door (x=15..18, y=29..34)
    c.rect(15, 29, 18, 34, dkw[1])
    c.rect(16, 30, 17, 33, yel[4])
    c.px(16, 30, yel[5])
    c.px(17, 33, org[3])

    # Stone genkan porch step at base (x=16..47, y=40..44 -> 3px top plane + 2px riser)
    c.rect(16, 40, 47, 44, stn[0])
    c.rect(17, 41, 46, 42, stn[5])
    c.hline(17, 46, 42, stn[6])
    c.hline(17, 46, 43, stn[3])

    # Heavy Cedar Timber Pilasters & Diagonal Knee-Brace Brackets (ude-gi / houzue)
    # Left bracket assembly (x=7..11) & Right bracket assembly (x=52..56)
    for bx0, bx1, is_left in ((7, 11, True), (52, 56, False)):
        # Vertical wall pilaster post
        c.rect(bx0, 25, bx1, 43, dkw[1])
        c.rect(bx0 + 1, 25, bx1 - 1, 42, ced[3])
        c.vline(bx0 + 1, 25, 42, ced[4])
        # Stone plinth block at post foot
        c.rect(bx0, 41, bx1, 43, stn[2])
        c.hline(bx0 + 1, bx1 - 1, 41, stn[4])
        # Projecting horizontal bracket arm & diagonal knee brace under eave
        if is_left:
            c.rect(5, 24, 13, 26, wod[2])
            c.hline(6, 12, 25, ced[4])
            for d in range(6):
                c.rect(6 + (d * 3) // 5, 26 + d, 8 + (d * 3) // 5, 27 + d, ced[3])
                c.px(6 + (d * 3) // 5, 26 + d, ced[5])
        else:
            c.rect(50, 24, 58, 26, wod[2])
            c.hline(51, 57, 25, ced[4])
            for d in range(6):
                c.rect(55 - (d * 3) // 5, 26 + d, 57 - (d * 3) // 5, 27 + d, ced[2])
                c.px(55 - (d * 3) // 5, 26 + d, ced[4])

    # Copper rainwater downspout on right edge (x=57..58, y=24..43)
    c.vline(57, 24, 43, cha[3])
    c.vline(58, 24, 43, cha[1])
    for band_y in (28, 35, 41):
        c.hline(57, 58, band_y, cha[5])

    # -----------------------------------------------------------------------
    # Prominent 3/4 Dark-Clay Tiled Canopy Roof (hisashi) (x=4..59, y=7..25)
    # Strictly orthographic parallel vertical sides (lx=4, rx=59) — ZERO trapezoid!
    # -----------------------------------------------------------------------
    # Copper flashing bar along rear wall junction (y=7..8)
    c.rect(4, 7, 59, 8, cha[2])
    c.hline(5, 58, 8, cha[4])

    lx, rx = 4, 59
    for ry in range(9, 23):
        c.px(lx, ry, kaw[0])
        c.px(rx, ry, kaw[0])
        # Base pan-tile (hiragawara) tone graded by top-left sunlight
        base_idx = 4 if ry < 14 else (3 if ry < 19 else 2)
        c.hline(lx + 1, rx - 1, ry, kaw[base_idx])
        # Straight vertical keraba gable cap tiles on left & right edges
        c.px(lx + 1, ry, ibu[5])
        c.px(lx + 2, ry, kaw[2])
        c.px(rx - 2, ry, ibu[4])
        c.px(rx - 1, ry, kaw[1])

    # Horizontal overlapping tile course steps every 4px
    for cy in (12, 16, 20):
        c.hline(6, 57, cy, kaw[1])
        c.hline(6, 57, cy + 1, kaw[4])

    # Vertical semi-cylindrical ridge ribs (marugawara) every 5px across the canopy
    for rx_col in range(8, 56, 5):
        for ry in range(9, 22):
            c.px(rx_col, ry, kaw[5] if ry % 4 != 3 else kaw[3])
            c.px(rx_col + 1, ry, kaw[1])

    # Front eave drips, cedar fascia beam & copper eave gutter (y=22..25)
    c.hline(4, 59, 22, kaw[1])
    for rx_col in range(8, 56, 5):
        c.px(rx_col, 22, ibu[6])
        c.px(rx_col + 1, 22, ibu[4])
    c.hline(4, 59, 23, ced[4])  # sunlit cedar fascia board
    c.hline(4, 59, 24, cha[3])  # copper rain gutter front lip
    c.hline(4, 59, 25, dkw[0])  # crisp eave bottom edge

    return c


# ---------------------------------------------------------------------------
# 5. jp-j19-house-hedge-trim (4x2 = 64x32, Class B)
# Neatly trimmed lush green Japanese suburban privet hedge fence (ikegaki)
# bordered by low curb stones.
# ---------------------------------------------------------------------------
def make_house_hedge_trim() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]
    con = R["concrete"]
    stn = R["stone"]
    wod = R["wood"]
    sol = R["soil"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(3, 29, 62, 30, asp[0])

    # Low soil bed & wooden stake feet under hedge (x=3..60, y=22..25)
    c.rect(3, 22, 60, 25, sol[0])
    for wx in (10, 23, 39, 52):
        c.rect(wx, 22, wx + 1, 24, wod[2])
        c.px(wx, 23, wod[4])

    # Box-pruned 3/4 Hedge Volume (x=2..61, y=4..23)
    # Dark outer leafy silhouette with organic 1px notches (no flat plastic box!)
    c.rect(3, 4, 60, 23, fol[0])
    c.rect(2, 6, 61, 22, fol[0])

    # Carve tiny organic leaf notches on outer edge
    for nx in (8, 19, 31, 44, 55):
        c.px(nx, 4, None)
    for ny in (9, 16):
        c.px(2, ny, None)
        c.px(61, ny + 2, None)

    # 1) Flat Trimmed 3/4 Top Plane (y=5..12 -> 8px deep sunlit leafy top!)
    c.rect(3, 5, 60, 12, fol[4])
    # Sculpt multi-pixel leaf clusters across top plane (2~4px clusters, never 1px noise)
    top_bright_clusters = [
        (4, 6, 4, 2), (10, 5, 5, 3), (17, 7, 4, 2), (23, 5, 5, 2), (30, 6, 4, 3),
        (36, 5, 5, 2), (43, 7, 4, 2), (49, 5, 5, 3), (55, 6, 4, 2),
        (6, 10, 5, 2), (14, 10, 5, 2), (22, 10, 6, 2), (32, 10, 5, 2),
        (40, 10, 6, 2), (50, 10, 6, 2),
    ]
    for cx0, cy0, cw, ch in top_bright_clusters:
        c.rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1, fol[5])
        c.px(cx0 + 1, cy0, fol[6])
        if cw >= 5:
            c.px(cx0 + 3, cy0 + 1, fol[6])

    # Mid-green dimples between top clusters for rich leafy depth
    for dx, dy in [(9, 8), (15, 6), (21, 8), (28, 7), (35, 8), (42, 6), (48, 8), (54, 9)]:
        c.rect(dx, dy, dx + 1, dy + 1, lwn[2])

    # Crisp sunlit front-top pruned shoulder (y=12..13)
    for sx in range(4, 59, 4):
        c.hline(sx, sx + 2, 12, fol[5])
        c.px(sx + 1, 12, fol[6])
        c.px(sx + 3, 12, fol[3])

    # 2) Vertical Trimmed Front Face (y=13..22 -> 10px shaded vertical leaf wall)
    c.rect(3, 13, 60, 22, fol[2])
    c.rect(3, 19, 60, 22, fol[1])  # deeper lower shade near curb

    # Layered 3D leaf pockets & sunlit mid-clusters on front wall
    front_clusters = [
        (4, 14, 4, 3, fol[3]), (10, 15, 4, 3, grn[2]), (16, 14, 5, 3, fol[3]),
        (23, 15, 4, 3, fol[4]), (29, 14, 5, 3, grn[2]), (36, 15, 4, 3, fol[3]),
        (42, 14, 5, 3, fol[4]), (49, 15, 4, 3, grn[2]), (55, 14, 4, 3, fol[3]),
        (7, 18, 4, 2, fol[2]), (19, 18, 4, 2, grn[1]), (32, 18, 4, 2, fol[2]),
        (45, 18, 4, 2, grn[1]), (53, 18, 4, 2, fol[2]),
    ]
    for cx0, cy0, cw, ch, col in front_clusters:
        c.rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1, col)
        c.px(cx0, cy0, fol[4] if col == fol[3] else fol[5])
        # Deep leaf pocket directly under cluster
        c.hline(cx0 + 1, cx0 + cw - 1, cy0 + ch, fol[0])

    # 3) Low Border Curb Stones (x=1..62, y=24..29)
    c.rect(1, 24, 62, 29, con[0])
    c.rect(2, 25, 61, 26, stn[5])  # 2px 3/4 stone curb top ledge
    c.hline(2, 61, 26, stn[6])     # crisp front bevel
    c.rect(2, 27, 61, 28, con[3])  # stone curb front face
    # 4 granite block joints + tiny moss accents
    for jx in (16, 31, 46):
        c.vline(jx, 25, 28, con[1])
        c.vline(jx + 1, 25, 28, stn[4])
        c.px(jx - 1, 28, mos[2])
    c.px(6, 28, mos[3])
    c.px(38, 28, mos[2])

    return c


# ---------------------------------------------------------------------------
# 6. jp-j19-house-hose-reel (2x2 = 32x32, Class A)
# Japanese suburban yard concrete standpipe faucet paired with a coiled
# blue garden hose on a compact reel.
# ---------------------------------------------------------------------------
def make_house_hose_reel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    con = R["concrete"]
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    gls = R["glass"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]
    mos = R["moss"]

    # Ground shadow under basin & hose reel
    c.rect(3, 28, 30, 30, asp[0])

    # --- Left: Concrete Drain Pan (suisen-pan) & Standpipe Pillar (tachisuisen) ---
    # Drain catch basin (x=1..14, y=19..28)
    c.rect(1, 19, 14, 28, con[0])
    # Basin 3/4 outer rim top (y=20..24)
    c.rect(2, 20, 13, 24, con[5])
    # Recessed wet dark basin interior (x=4..11, y=21..23)
    c.rect(4, 21, 11, 23, con[1])
    c.px(9, 22, stl[3])   # drain grate
    c.px(10, 22, gls[4])  # wet puddle glint
    c.px(8, 23, gls[3])
    # Front rim lip & front vertical wall of basin (y=24..27)
    c.hline(2, 13, 24, con[6])
    c.rect(2, 25, 13, 27, con[3])
    c.px(3, 27, mos[2])

    # Tall square concrete standpipe post rising from rear-left of basin (x=4..9, y=3..22)
    c.rect(4, 3, 9, 22, con[0])
    # 3/4 square top cap (y=4..7 -> 4px top surface)
    c.rect(5, 4, 8, 6, con[5])
    c.hline(5, 8, 7, con[6])   # front cap edge
    c.hline(5, 8, 8, con[2])   # cap shadow
    # Front vertical post face (y=9..21)
    c.rect(5, 9, 8, 21, con[4])
    c.vline(8, 9, 21, con[3])

    # Silver garden tap faucet + red valve wheel on right of standpipe (x=8..13, y=9..14)
    c.hline(9, 11, 9, red[4])   # red top handle wheel
    c.px(10, 10, stl[5])        # valve stem
    c.rect(8, 11, 12, 12, stl[5])
    c.px(12, 12, stl[6])
    c.px(12, 13, stl[3])        # downward spout nozzle
    c.px(12, 15, gls[5])        # tiny falling water drop!

    # Feeder blue hose connecting standpipe side tap to hose reel (x=11..16, y=17..23)
    for hx, hy in [(10, 16), (11, 17), (12, 19), (13, 21), (14, 22), (15, 22), (16, 21)]:
        c.px(hx, hy, blu[3])
        c.px(hx, hy - 1, blu[1])

    # --- Right: Compact Japanese Portable Blue Hose Reel (x=16..30, y=10..28) ---
    # Outer housing / side A-frames in light grey/white plastic + top carry handle
    c.rect(16, 10, 28, 28, kur[1])
    # Top 3/4 carry handle & upper casing bar (y=11..14 -> 4px 3/4 top plane)
    c.rect(17, 11, 27, 13, cwh[4])
    c.hline(19, 25, 12, kur[1])  # handle grip cutout gap
    c.hline(17, 27, 13, whi[6])  # front top edge highlight

    # Side frame cheeks (x=17..18 and x=26..27, y=14..27)
    c.rect(17, 14, 18, 27, cwh[4])
    c.vline(17, 14, 27, whi[5])
    c.rect(26, 14, 27, 27, cwh[2])

    # Coiled bright-blue garden hose drum inside reel (x=19..25, y=14..26)
    c.rect(19, 14, 25, 26, blu[0])
    # 4 vertical hose coil loops with distinct 3D cylindrical highlights (top-left light!)
    for cx_coil in (19, 21, 23, 25):
        c.vline(cx_coil, 14, 25, blu[3])
        c.vline(cx_coil, 15, 19, blu[4])
        c.px(cx_coil, 15, blu[5])  # bright top-front coil sheen
        c.px(cx_coil, 16, blu[5])
        c.px(cx_coil, 24, blu[2])
        c.px(cx_coil, 25, blu[1])
    # Dark coil grooves between wraps
    for gx_coil in (20, 22, 24):
        c.vline(gx_coil, 14, 25, blu[1])
        c.vline(gx_coil, 16, 18, blu[2])

    # Bottom plastic foot bar (y=26..27)
    c.hline(17, 27, 27, stl[2])

    # Folding hand crank on right side (x=28..30, y=17..22)
    c.rect(28, 18, 29, 20, stl[4])
    c.px(29, 18, stl[6])
    c.rect(29, 20, 30, 21, kur[2])

    # White & blue trigger spray nozzle clipped on front-left (x=15..17, y=16..19)
    c.rect(15, 16, 17, 18, whi[5])
    c.px(15, 16, blu[4])
    c.px(16, 19, blu[3])

    return c


# ---------------------------------------------------------------------------
# 7. jp-j19-house-milk-box (2x2 = 32x32, Class A)
# Nostalgic white-and-blue wooden Japanese home milk-delivery box mounted on
# a low post beside a red newspaper tube.
# ---------------------------------------------------------------------------
def make_house_milk_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    blu = R["blue"]
    red = R["red"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stl = R["steel"]
    con = R["concrete"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(4, 28, 30, 30, asp[0])

    # --- Left: Retro Showa Wooden Milk Box (gyuunyuu-bako) on Low Timber Post ---
    # Concrete base block & wooden post (x=7..14, y=20..29)
    c.rect(7, 26, 14, 29, con[1])
    c.hline(8, 13, 27, con[4])
    c.hline(8, 13, 28, con[2])
    c.rect(9, 20, 12, 27, dkw[1])
    c.vline(10, 21, 26, wod[4])
    c.vline(11, 21, 26, wod[2])

    # Milk Box Cabinet (x=2..18, y=4..21)
    # 3/4 Sloped Sky-Blue Painted Wooden Lid/Roof (y=4..10 -> 7px deep top plane!)
    c.rect(2, 4, 18, 11, blu[0])
    c.rect(3, 5, 17, 9, blu[4])
    c.hline(3, 17, 5, blu[3])   # rear roof edge
    c.hline(3, 17, 9, blu[5])   # bright front eave edge
    # Nostalgic weathered paint chips on wooden lid
    c.px(5, 6, whi[5])
    c.px(6, 6, blu[5])
    c.px(14, 7, blu[3])
    c.px(15, 8, cre[4])
    c.hline(3, 17, 10, blu[1])  # under-lid overhang shadow

    # Milk Box Wooden Body & Hinged Front Door (x=3..17, y=11..21)
    c.rect(3, 11, 17, 21, blu[1])
    c.rect(4, 11, 16, 20, whi[5])
    c.vline(4, 11, 20, whi[6])   # sunlit left wood stile
    c.vline(16, 11, 20, cre[3])  # weathered right edge
    c.hline(4, 16, 20, cre[2])

    # Classic retro asymmetric dairy branding: left milk bottle icon + right horizontal dairy label bars
    c.hline(5, 15, 12, blu[4])   # thin blue top pinstripe
    # Left mini milk bottle silhouette (x=6..8, y=14..19)
    c.px(7, 14, blu[4])
    c.rect(6, 15, 8, 19, blu[3])
    c.px(7, 16, whi[6])
    c.px(7, 17, whi[6])
    # Right dairy label lines (x=10..14, y=14..18)
    c.hline(10, 14, 14, blu[3])
    c.hline(10, 13, 16, blu[4])
    c.hline(10, 12, 18, blu[2])

    # Metal door latch on right & hinges on left
    c.px(4, 13, stl[3])
    c.px(4, 18, stl[3])
    c.rect(15, 16, 16, 17, stl[5])

    # --- Right: Red Metal Newspaper Tube / Post Stand (x=19..30, y=9..29) ---
    # Steel pipe stand & foot flange
    c.rect(21, 27, 27, 29, stl[1])
    c.hline(22, 26, 28, stl[4])
    c.rect(23, 20, 25, 28, stl[1])
    c.vline(24, 20, 27, stl[4])

    # Red enameled newspaper holder box/tube (x=19..29, y=9..21)
    c.rect(19, 9, 29, 21, red[0])
    # 5px 3/4 rounded red top plane (y=10..14)
    c.rect(20, 10, 28, 13, red[4])
    c.hline(21, 27, 10, red[3])
    c.hline(20, 28, 13, red[5])  # bright top-front highlight
    c.px(21, 11, red[5])
    c.px(22, 11, red[5])

    # Front body & open newspaper slot pocket (y=14..20)
    c.rect(20, 14, 28, 20, red[3])
    c.vline(28, 14, 20, red[2])
    # Rolled morning newspaper tucked inside open front pocket (x=21..27, y=14..17)
    c.rect(21, 14, 27, 17, red[0])
    c.rect(21, 14, 27, 16, whi[6])
    c.hline(22, 26, 15, cwh[3])  # newsprint lines
    c.px(22, 14, red[4])         # tiny red headline accent on folded paper
    c.hline(21, 27, 16, whi[4])
    # White slot label strip on lower red face
    c.hline(22, 26, 19, whi[5])

    return c


# ---------------------------------------------------------------------------
# 8. jp-j19-house-entry-pots (3x2 = 48x32, Class A)
# Two-tier cedar flower stand outside a Japanese house doorway filled with
# colorful geranium and pansy pots.
# ---------------------------------------------------------------------------
def make_house_entry_pots() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    brk = R["brick"]
    whi = R["white"]
    til = R["tile"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])

    # --- Upper Rear Cedar Shelf (x=5..42, y=11..28) ---
    # Rear legs visible at ends
    c.rect(5, 13, 7, 27, dkw[1])
    c.vline(6, 14, 26, wod[3])
    c.rect(40, 13, 42, 27, dkw[1])
    c.vline(41, 14, 26, wod[2])

    # Upper shelf 3/4 plank top (y=11..15 -> 5px deep visible cedar shelf!)
    c.rect(4, 11, 43, 16, dkw[2])
    c.rect(5, 12, 42, 14, ced[4])
    c.hline(5, 42, 13, ced[3])   # slat seam
    c.hline(5, 42, 15, ced[5])   # crisp front plank edge
    c.hline(5, 42, 16, wod[2])   # front apron under upper shelf

    # --- 3 Lush Potted Plants on Upper Tier ---
    # Pot U1 (Left, x=7..16): Terracotta pot (3/4 curved rim) + bright crimson geraniums
    c.rect(8, 8, 15, 13, brk[1])
    c.rect(9, 9, 14, 13, brk[4])
    c.vline(9, 9, 13, brk[5])
    c.hline(8, 15, 8, brk[5])    # rear/side rim
    c.hline(9, 14, 9, sol[1])    # visible 3/4 potting soil crescent
    c.hline(9, 14, 10, brk[6])   # curved front pot rim lip!
    # Geranium leaf mound & red flower clusters (y=2..9)
    c.ellipse(11.5, 6.2, 5.2, 3.6, fol[1])
    c.ellipse(11.2, 5.9, 4.4, 2.8, fol[3])
    for lx, ly in [(8, 6), (9, 5), (11, 6), (13, 5), (14, 7), (10, 8)]:
        c.px(lx, ly, fol[5])
    for fx, fy, fc in [
        (9, 3, red[4]), (10, 2, red[5]), (10, 3, red[3]), (8, 4, pnk[4]),
        (13, 3, red[4]), (14, 2, red[5]), (14, 4, red[3]), (11, 4, red[5]), (12, 4, red[4]),
    ]:
        c.px(fx, fy, fc)

    # Pot U2 (Center, x=20..27): White ceramic pot (3/4 curved rim) + lush trailing green fern/ivy
    c.rect(20, 8, 27, 13, R["concrete"][1])
    c.rect(21, 9, 26, 13, whi[5])
    c.vline(21, 9, 13, whi[6])
    c.hline(20, 27, 8, whi[5])
    c.hline(21, 26, 9, sol[1])
    c.hline(21, 26, 10, whi[6])  # curved front ceramic rim
    # Lush fern & trailing ivy fronds
    c.ellipse(23.5, 5.5, 5.0, 3.6, grn[1])
    c.ellipse(23.2, 5.2, 4.2, 2.8, grn[3])
    for fx, fy, fc in [
        (20, 4, grn[4]), (21, 3, fol[5]), (23, 2, fol[6]), (24, 3, grn[4]),
        (26, 4, grn[4]), (22, 5, fol[5]), (25, 6, fol[4]),
        (22, 10, grn[3]), (22, 11, fol[5]), (23, 12, grn[2]), (25, 10, fol[4]),
    ]:
        c.px(fx, fy, fc)

    # Pot U3 (Right, x=31..40): Glazed blue-tile ceramic pot (3/4 curved rim) + yellow/orange blooms
    c.rect(32, 8, 39, 13, til[0])
    c.rect(33, 9, 38, 13, til[4])
    c.vline(33, 9, 13, til[5])
    c.hline(32, 39, 8, til[5])
    c.hline(33, 38, 9, sol[1])
    c.hline(33, 38, 10, til[6])  # curved front glazed rim
    c.ellipse(35.5, 6.2, 4.8, 3.3, fol[1])
    c.ellipse(35.2, 5.9, 4.0, 2.6, fol[4])
    for fx, fy, fc in [
        (33, 3, yel[5]), (34, 4, org[4]), (33, 4, org[3]),
        (37, 3, yel[5]), (36, 4, yel[4]), (38, 4, org[4]),
        (35, 5, yel[5]), (35, 6, org[3]),
    ]:
        c.px(fx, fy, fc)

    # --- Lower Stepped-Forward Cedar Shelf (x=2..45, y=20..29) ---
    # Deep cast shadow from upper tier onto rear of lower tier
    c.rect(4, 17, 43, 19, dkw[1])

    # Lower 3/4 cedar slatted shelf top (y=20..25 -> 6px deep plank surface!)
    c.rect(2, 20, 45, 26, dkw[1])
    c.rect(3, 21, 44, 24, ced[4])
    c.hline(3, 44, 22, wod[3])   # slat groove
    c.hline(3, 44, 24, ced[6])   # bright sunlit front edge of lower shelf
    c.hline(3, 44, 25, ced[2])   # front fascia board

    # Front short cedar legs (left, center, right) down to y=29
    for lx0 in (3, 22, 42):
        c.rect(lx0, 26, lx0 + 2, 29, dkw[1])
        c.vline(lx0 + 1, 26, 28, ced[4])

    # --- Potted Pansies on Lower Front Shelf ---
    # Lower Left Rectangular Terracotta Planter (x=5..19, y=16..23): Purple & Yellow Pansies
    c.rect(5, 18, 19, 23, brk[1])
    c.rect(6, 19, 18, 22, brk[4])
    c.hline(5, 19, 18, brk[6])
    c.ellipse(12.0, 17.0, 7.0, 2.5, fol[2])
    for px_f, py_f, c1, c2 in [
        (7, 16, nav[4], yel[5]), (10, 15, yel[5], org[4]),
        (13, 16, nav[5], whi[6]), (16, 15, pnk[4], yel[5]),
    ]:
        c.rect(px_f, py_f, px_f + 1, py_f + 1, c1)
        c.px(px_f + 1, py_f + 1, c2)
        c.px(px_f - 1, py_f + 1, fol[4])

    # Lower Center Small Round Clay Pot (x=22..27, y=17..23): Pink Pansies
    c.rect(22, 19, 27, 23, brk[1])
    c.rect(23, 20, 26, 22, brk[5])
    c.hline(22, 27, 19, brk[6])
    c.rect(22, 17, 27, 18, fol[3])
    c.px(23, 16, pnk[5])
    c.px(24, 17, pnk[3])
    c.px(25, 16, whi[6])
    c.px(26, 17, pnk[4])

    # Lower Right Rectangular Cedar/Cream Planter (x=30..42, y=16..23): Orange & White Pansies
    c.rect(30, 18, 42, 23, R["stone"][1])
    c.rect(31, 19, 41, 22, R["cream"][5])
    c.hline(30, 42, 18, whi[6])
    c.ellipse(36.0, 17.0, 6.0, 2.4, fol[2])
    for px_f, py_f, c1, c2 in [
        (32, 16, org[4], yel[5]), (35, 15, whi[6], yel[4]), (39, 16, org[5], red[4]),
    ]:
        c.rect(px_f, py_f, px_f + 1, py_f + 1, c1)
        c.px(px_f, py_f + 1, c2)
        c.px(px_f + 2, py_f + 1, fol[5])

    return c


# ---------------------------------------------------------------------------
# 9. jp-j19-house-trash-cage (3x2 = 48x32, Class A)
# Folding blue steel-mesh neighborhood Japanese household garbage cage
# containing neatly tied translucent trash bags.
# ---------------------------------------------------------------------------
def make_house_trash_cage() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    blu = R["blue"]
    nav = R["navy"]
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 29, 45, 30, asp[0])

    # Main cage outer silhouette (x=3..43, y=4..29)
    c.rect(3, 4, 43, 29, nav[0])

    # --- 1) 3/4 Top Hinged Mesh Lid Plane (y=4..12 -> 9px deep flat rectangular top!) ---
    c.rect(4, 5, 42, 11, nav[1])  # dark interior visible through top mesh
    # Glimpses of white garbage bag tops beneath top wire mesh
    c.ellipse(12.0, 9.0, 5.5, 2.5, cwh[3])
    c.ellipse(23.5, 8.8, 6.0, 2.6, whi[4])
    c.ellipse(35.0, 9.2, 5.0, 2.4, cwh[3])

    # Galvanized/blue wire-mesh grid across top lid (y=5..11)
    for mx in range(6, 42, 3):
        c.vline(mx, 5, 11, blu[3])
    for my in (6, 8, 10):
        c.hline(5, 41, my, stl[4])
    # Center lid hinge bar
    c.vline(23, 5, 11, blu[4])

    # Top lid perimeter blue angle-iron frame
    c.hline(4, 42, 4, blu[3])    # rear top frame bar
    c.vline(4, 4, 12, blu[4])    # left top frame bar
    c.vline(42, 4, 12, blu[2])   # right top frame bar
    c.hline(4, 42, 11, blu[5])   # bright sunlit front top frame bar
    c.hline(4, 42, 12, blu[3])   # front lip thickness of lid
    c.hline(4, 42, 13, nav[0])   # 1px lid overhang shadow

    # --- 2) Front Vertical Steel-Mesh Wall & Interior Tied Trash Bags (y=14..28) ---
    c.rect(4, 14, 42, 27, nav[1])  # shaded cage interior

    # Draw 3 plump neatly-tied translucent white Japanese household trash bags inside!
    bags = [
        (11.5, 22.0, 5.8, 5.2, org[4], blu[4]),
        (23.0, 21.5, 6.2, 5.6, pnk[4], yel[4]),
        (34.5, 22.2, 5.6, 5.0, blu[4], org[3]),
    ]
    for bcx, bcy, brx, bry, hint1, hint2 in bags:
        # Plump rounded plastic bag body
        c.ellipse(bcx, bcy, brx, bry, cwh[3])
        c.ellipse(bcx - 0.8, bcy - 0.8, brx - 1.2, bry - 1.2, whi[5])
        c.ellipse(bcx - 1.5, bcy - 1.6, brx - 2.6, bry - 2.4, whi[6])
        # Subtle muted color hints inside translucent PE bag
        c.px(int(bcx - 1), int(bcy + 1), hint1)
        c.px(int(bcx + 2), int(bcy), hint2)
        # Tied rabbit-ear knot at top of each bag!
        kx, ky = int(bcx), int(bcy - bry)
        c.px(kx - 1, ky, whi[6])
        c.px(kx + 1, ky, whi[5])
        c.px(kx, ky + 1, cwh[4])
        c.px(kx, ky + 2, red[3])  # tied drawstring / garbage bag print band

    # Overlay crisp front blue/steel wire mesh bars over the bags (y=14..27)
    for mx in range(7, 41, 4):
        for my in range(14, 28):
            # Interrupted 1px wire look so bags clearly read behind the mesh!
            if (my + mx) % 2 == 0:
                c.px(mx, my, blu[3])
            else:
                c.px(mx, my, stl[3])
    for my in (16, 20, 24):
        for mx in range(5, 42):
            if mx % 2 == 0:
                c.px(mx, my, blu[3])

    # Structural blue painted steel vertical posts (left, center, right) & bottom frame
    for px0 in (4, 23, 41):
        c.vline(px0, 13, 28, blu[4])
        c.vline(px0 + 1, 13, 28, blu[2])
    c.hline(4, 42, 27, blu[3])
    c.hline(4, 42, 28, blu[1])
    # Short caster/angle feet at corners
    c.rect(4, 28, 6, 29, stl[2])
    c.rect(23, 28, 24, 29, stl[2])
    c.rect(40, 28, 42, 29, stl[2])

    # Authentic Japanese yellow/white sorting & crow-net notice placard on front-left mesh (x=7..16, y=15..19)
    c.rect(7, 15, 16, 19, nav[0])
    c.rect(8, 16, 15, 18, whi[6])
    c.hline(8, 15, 16, yel[4])  # yellow warning header ("燃えるごみ")
    c.px(9, 17, blu[3])
    c.px(11, 17, kur[2])
    c.px(13, 17, red[4])

    return c


# ---------------------------------------------------------------------------
# 10. jp-j19-house-gutter-dc (4x1 = 64x16, Class C)
# Walkable ground decal of a classic Japanese residential street concrete
# side ditch topped with steel grating slabs.
# ---------------------------------------------------------------------------
def make_house_gutter_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    pav = R["pavement"]
    con = R["concrete"]
    lan = R["lane"]
    tar = R["tarmac"]
    stl = R["steel"]
    mos = R["moss"]

    # Flat walkable decal spanning x=0..63, y=1..14 (calm contrast, flush with road)
    # Outer asphalt-transition bevel lines (y=1 and y=14)
    c.hline(0, 63, 1, tar[2])
    c.hline(0, 63, 14, tar[1])

    # Concrete U-ditch side cheek curbs (y=2..3 upper curb, y=12..13 lower curb)
    c.hline(0, 63, 2, lan[4])
    c.hline(0, 63, 3, lan[2])
    c.hline(0, 63, 12, lan[3])
    c.hline(0, 63, 13, pav[2])

    # Curb expansion joints every 16px + subtle moss specks
    for jx in (0, 16, 32, 48):
        c.vline(jx, 2, 3, pav[1])
        c.vline(jx, 12, 13, pav[1])
    for mx, my in [(5, 2), (29, 13), (34, 2), (59, 13)]:
        c.px(mx, my, mos[2])

    # Recessed seating lip line (y=4 and y=11)
    c.hline(0, 63, 4, tar[1])
    c.hline(0, 63, 11, tar[2])

    # 4 Modular 16px Ditch Covers across x=0..63 (y=5..10):
    # Panels 0, 2, 3: Galvanized steel mesh grating (gureechingu)
    # Panel 1 (x=16..31): Classic precast concrete lid (sokkou-buta) with 2 oval finger holes!
    for seg in range(4):
        sx0 = seg * 16
        sx1 = sx0 + 15
        if seg == 1:
            # Precast concrete sokkou-buta slab
            c.rect(sx0, 5, sx1, 10, lan[3])
            c.hline(sx0 + 1, sx1 - 1, 5, lan[5])  # top-left light bevel
            c.vline(sx0, 5, 10, pav[2])
            c.vline(sx1, 5, 10, pav[1])
            c.hline(sx0 + 1, sx1 - 1, 10, lan[1])
            # Iconic pair of dark oval hand-hook holes at left & right of concrete lid
            for hx in (sx0 + 3, sx1 - 4):
                c.rect(hx, 7, hx + 1, 8, tar[0])
                c.hline(hx, hx + 1, 9, lan[5])  # sunlit bottom inner rim of hole
            # Subtle concrete grain
            c.px(sx0 + 8, 6, lan[4])
            c.px(sx0 + 10, 8, lan[2])
        else:
            # Galvanized steel grating slab
            c.rect(sx0, 5, sx1, 10, stl[3])
            c.vline(sx0, 5, 10, stl[4])       # left steel end-plate
            c.vline(sx1, 5, 10, stl[2])       # right steel end-plate
            c.hline(sx0, sx1, 5, stl[4])      # upper bearing bar
            c.hline(sx0, sx1, 10, stl[2])     # lower bearing bar
            c.hline(sx0 + 1, sx1 - 1, 7, stl[4])  # center cross-rod
            # Dark drainage slots between vertical steel grate bars (every 2px)
            for gx in range(sx0 + 2, sx1 - 1, 2):
                c.px(gx, 6, tar[0])
                c.px(gx, 8, tar[0])
                c.px(gx, 9, tar[1])
                c.px(gx + 1, 6, stl[5])  # crisp metallic glint on bearing bar
                c.px(gx + 1, 8, stl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("jp-j19-house-block-wall", 4, 2, "Class A", make_house_block_wall),
    ("jp-j19-house-sliding-gt", 4, 3, "Class A", make_house_sliding_gt),
    ("jp-j19-house-intercom-p", 2, 3, "Class A", make_house_intercom_p),
    ("jp-j19-house-porch-roof", 4, 3, "Class A", make_house_porch_roof),
    ("jp-j19-house-hedge-trim", 4, 2, "Class B", make_house_hedge_trim),
    ("jp-j19-house-hose-reel", 2, 2, "Class A", make_house_hose_reel),
    ("jp-j19-house-milk-box", 2, 2, "Class A", make_house_milk_box),
    ("jp-j19-house-entry-pots", 3, 2, "Class A", make_house_entry_pots),
    ("jp-j19-house-trash-cage", 3, 2, "Class A", make_house_trash_cage),
    ("jp-j19-house-gutter-dc", 4, 1, "Class C", make_house_gutter_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J19 Japanese Danchi, Alley & Rooftop - Batch j19_b01 Residential Gates, Walls & Porch (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("jp-j19-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
