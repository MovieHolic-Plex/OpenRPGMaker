#!/usr/bin/env python3
"""1-Pass pixel-art generator for Murim Wuxia batch mu03_b10.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b10
Title: 무림 저택 연회장·신방·정원 조각 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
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

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-man-tbl — 64x48px (4x3, Class A)
# 명문세가 대연회 12인 원목 만찬상 — Lavish rosewood banquet table heaped with
# roast meats, wine ewers, and porcelain.
# ---------------------------------------------------------------------------
def make_man_tbl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    wht = R["white"]
    blu = R["blue"]
    tel = R["teal"]
    fol = R["foliage"]
    pnk = R["pink"]
    kur = R["kuro"]

    # Ground contact shadow underneath table legs & stretcher rails
    c.ellipse(31.5, 43.0, 29.0, 3.2, kur[0])
    c.rect(5, 42, 58, 44, kur[0])
    c.hline(7, 56, 45, kur[1])

    # Rear table legs glimpsed beneath apron (shaded dark rosewood)
    for lx in (9, 25, 38, 53):
        c.rect(lx, 33, lx + 2, 39, dwd[0])
        c.vline(lx + 1, 34, 38, dwd[2])

    # Horizontal lower foot/stretcher rail between rear and front legs
    c.rect(7, 38, 56, 40, dwd[0])
    c.hline(8, 55, 39, dwd[3])

    # Front 4 carved rosewood legs (x=5..8, 21..24, 39..42, 55..58, y=29..44)
    for lx in (5, 21, 39, 55):
        c.rect(lx, 29, lx + 3, 44, dwd[0])
        c.vline(lx + 1, 30, 43, aka[2])
        c.vline(lx + 2, 30, 43, dwd[3])
        # Top knee scroll highlight + brass foot ferrule
        c.px(lx + 1, 31, aka[4])
        c.px(lx + 1, 32, aka[3])
        c.hline(lx + 1, lx + 2, 42, org[3])
        c.px(lx + 1, 42, org[4])
        c.hline(lx + 1, lx + 2, 43, dwd[2])

    # Front carved rosewood waist & scalloped apron (y=28..34)
    c.rect(4, 28, 59, 33, dwd[0])
    c.hline(5, 58, 28, dwd[2])  # recessed waist groove under tabletop overhang
    c.rect(5, 29, 58, 32, aka[1])
    c.hline(5, 58, 29, aka[3])
    # Gold fretwork cloud scrolls along three apron bays
    for bx0, bx1 in ((9, 20), (25, 38), (43, 54)):
        c.hline(bx0, bx1, 33, dwd[0])
        c.hline(bx0 + 1, bx1 - 1, 32, aka[2])
        mid = (bx0 + bx1) // 2
        c.hline(mid - 3, mid + 3, 30, org[3])
        c.px(mid - 1, 30, org[5])
        c.px(mid, 30, org[4])
        c.px(mid + 1, 30, org[5])
        c.px(bx0 + 2, 31, org[3])
        c.px(bx1 - 2, 31, org[3])
        # Cloud-bracket corner knees beside legs
        c.rect(bx0, 33, bx0 + 1, 34, dwd[0])
        c.px(bx0, 33, aka[2])
        c.rect(bx1 - 1, 33, bx1, 34, dwd[0])
        c.px(bx1, 33, dwd[2])

    # --- Grand 3/4 Rosewood Tabletop (x=2..61, y=7..28) ---
    c.rect(2, 7, 61, 28, dwd[0])
    # Rounded outer corners
    for cx_c, cy_c in ((2, 7), (61, 7), (2, 28), (61, 28)):
        c.px(cx_c, cy_c, None)
    c.hline(3, 60, 7, dwd[0])
    c.hline(3, 60, 28, dwd[0])

    # Tabletop outer mitered rosewood frame (lit top-left)
    c.rect(3, 8, 60, 26, aka[2])
    c.hline(3, 60, 8, aka[4])
    c.vline(3, 8, 26, aka[4])
    c.hline(4, 59, 9, aka[3])
    c.vline(59, 9, 26, dwd[3])
    c.hline(3, 60, 27, aka[1])  # front lip thickness

    # Inset dark polished rosewood floating panel (x=5..58, y=10..25)
    c.frame(5, 10, 58, 25, dwd[1])
    for ty in range(11, 25):
        for tx in range(6, 58):
            base = dwd[4] if (tx + ty * 2) < 62 else dwd[3]
            if (ty - 11) % 3 == 0 and (tx + ty) % 7 in (0, 1):
                base = wod[4]
            c.px(tx, ty, base)

    # Crimson & Gold Brocade Banquet Runner across center (x=4..59, y=15..20)
    c.hline(4, 59, 15, org[3])
    c.hline(4, 59, 20, org[2])
    for ry in range(16, 20):
        for rx in range(4, 60):
            col = red[2] if ry < 18 else mpl[2]
            if (rx + ry) % 6 == 0:
                col = org[4]
            elif (rx - ry) % 5 == 0:
                col = red[3]
            c.px(rx, ry, col)
    # Hanging brocade runner flap over left & right ends
    for ex in (3, 60):
        c.vline(ex, 15, 21, red[1])
        c.px(ex, 16, org[4])
        c.px(ex, 19, org[3])

    # --- 12 Place Settings (6 along north edge y=9..11, 6 along south edge y=23..26) ---
    seat_xs = (8, 17, 26, 36, 45, 54)
    for sx in seat_xs:
        # North setting: tiny porcelain saucer + teacup + ivory chopsticks
        c.rect(sx, 9, sx + 1, 10, wht[5])
        c.px(sx, 9, wht[6])
        c.px(sx + 1, 10, blu[4])
        c.vline(sx + 3, 9, 11, cha[7])
        # South setting: porcelain bowl/cup + chopsticks
        c.rect(sx, 24, sx + 1, 25, wht[5])
        c.px(sx, 24, wht[6])
        c.px(sx + 1, 25, blu[4])
        c.vline(sx + 3, 23, 25, cha[7])

    # --- Lavish Banquet Dishes ---
    # 1) Centerpiece: Golden Roast Duck / Suckling Pig on Large Celadon Oval Platter (x=25..38, y=12..22)
    c.ellipse(31.5, 17.5, 6.8, 4.5, dwd[0])
    c.ellipse(31.5, 17.2, 6.0, 3.8, tel[4])
    c.ellipse(31.5, 17.0, 5.2, 3.0, wht[5])
    # Garnish greens around roast
    for gx, gy in ((27, 17), (28, 19), (35, 19), (36, 17), (29, 15), (34, 15)):
        c.px(gx, gy, fol[4])
        c.px(gx, gy - 1, fol[5])
    # Plump glossy glazed roast body
    c.ellipse(31.5, 16.5, 4.0, 2.4, aka[2])
    c.ellipse(31.3, 16.2, 3.3, 1.9, org[3])
    c.hline(29, 33, 15, org[4])
    c.hline(30, 32, 15, org[5])  # crispy glazed skin highlight
    c.px(31, 16, cha[7])
    c.px(34, 16, aka[4])
    c.px(35, 15, org[4])  # drumstick/neck curve

    # 2) Upper-Left: Whole Steamed Fish on Blue-and-White Porcelain Platter (x=10..20, y=11..16)
    c.ellipse(15.0, 14.0, 5.0, 2.5, blu[1])
    c.ellipse(15.0, 13.8, 4.3, 1.9, wht[5])
    c.px(11, 14, blu[4])
    c.px(19, 14, blu[4])
    # Steamed silver-white fish with scallion threads & soy glaze
    c.hline(12, 18, 13, cha[4])
    c.hline(13, 17, 13, wht[6])
    c.hline(13, 17, 14, cha[5])
    c.px(18, 13, red[3])  # tail garnish
    c.px(14, 13, fol[5])
    c.px(16, 13, fol[4])

    # 3) Lower-Left: Braised Pork Belly (Dongpo Rou) in Jade Bowl (x=12..19, y=18..23)
    c.ellipse(15.5, 20.8, 3.6, 2.3, tel[1])
    c.ellipse(15.5, 20.4, 2.9, 1.7, tel[4])
    c.rect(14, 19, 17, 20, aka[3])
    c.px(14, 19, aka[5])
    c.px(15, 19, org[4])
    c.px(16, 20, red[3])

    # 4) Left-Center Tall Celadon & Gold Wine Ewer (x=21..24, y=9..16)
    c.rect(21, 11, 24, 16, tel[1])
    c.rect(22, 11, 23, 15, tel[4])
    c.px(22, 12, tel[5])  # belly highlight
    c.vline(22, 9, 10, tel[4])
    c.px(22, 9, org[5])   # gold lid finial
    c.px(20, 12, tel[3])  # curved spout left
    c.px(20, 11, org[4])
    c.px(24, 12, org[3])  # handle right
    c.px(24, 13, org[3])

    # 5) Upper-Right: Bamboo Steamer Basket with Peach Longevity Buns (x=42..50, y=10..16)
    c.ellipse(46.0, 14.0, 4.2, 2.4, dwd[0])
    c.ellipse(46.0, 13.3, 3.6, 2.0, cha[5])
    c.hline(43, 49, 15, cha[4])  # bamboo rim side
    c.ellipse(46.0, 12.8, 3.0, 1.5, cha[3])
    # Three plump white-and-pink peach buns inside
    for bx, by in ((45, 12), (47, 12), (46, 13)):
        c.px(bx, by, wht[6])
        c.px(bx, by - 1, pnk[4])

    # 6) Lower-Right: Tiered Porcelain Plate of Honey Pastries & Fruits (x=45..53, y=18..23)
    c.ellipse(49.0, 21.0, 4.2, 2.3, blu[2])
    c.ellipse(49.0, 20.6, 3.5, 1.7, wht[6])
    for fx, fy, fc in ((47, 20, red[3]), (48, 19, red[4]), (49, 19, org[5]), (50, 20, fol[5]), (49, 20, org[4])):
        c.px(fx, fy, fc)

    # 7) Right-Center Gilded Porcelain Wine Ewer + Goblets (x=39..43, y=17..23)
    c.rect(40, 19, 43, 23, blu[1])
    c.rect(41, 19, 42, 22, wht[5])
    c.px(41, 20, blu[4])
    c.vline(41, 17, 18, wht[6])
    c.px(41, 17, org[5])
    c.px(39, 19, wht[5])  # spout
    c.px(43, 20, org[4])  # handle

    # Far-left & far-right small condiment / fruit bowls (x=6..9, x=54..57)
    c.ellipse(7.5, 17.5, 1.8, 1.3, wht[5])
    c.px(7, 17, org[4])
    c.ellipse(56.0, 17.5, 1.8, 1.3, tel[4])
    c.px(56, 17, red[4])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-man-wed — 48x48px (3x3, Class A)
# 붉은 희(囍)자 비단 혼례 신방 침대 — Ornate wedding canopy bed hung with
# crimson silk drapes and gold double-happiness motif.
# ---------------------------------------------------------------------------
def make_man_wed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    wht = R["white"]
    kur = R["kuro"]

    # Ground contact shadow underneath bed & front step-stool
    c.rect(4, 42, 43, 45, kur[0])
    c.rect(12, 44, 35, 46, kur[0])
    c.hline(6, 41, 46, kur[1])

    # --- Bed Platform Base & Carved Rosewood Apron (x=4..43, y=34..44) ---
    c.rect(4, 34, 43, 40, dwd[0])
    c.hline(5, 42, 34, aka[4])  # front platform edge rail highlight
    c.rect(5, 35, 42, 39, aka[1])
    c.hline(6, 41, 36, aka[2])
    # Gold floral & auspicious scroll relief on bed apron
    for ax in (9, 16, 23, 30, 37):
        c.px(ax, 37, org[4])
        c.px(ax + 1, 37, org[5])
        c.px(ax, 38, org[3])
    # Left & right sturdy cabriole bed legs (y=39..44)
    for lx in (4, 40):
        c.rect(lx, 39, lx + 3, 44, dwd[0])
        c.vline(lx + 1, 39, 43, aka[3])
        c.vline(lx + 2, 39, 43, dwd[3])
        c.hline(lx + 1, lx + 2, 43, org[4])

    # --- Interior Rear Headboard & Crimson Silk Double-Happiness (囍) Tapestry (y=12..25) ---
    c.rect(6, 12, 41, 25, dwd[0])
    # Rich dark crimson brocade backdrop
    for y in range(13, 25):
        for x in range(7, 41):
            col = mpl[1] if (x + y) % 4 != 0 else mpl[2]
            c.px(x, y, col)

    # Central Gold-Framed Medallion Banner (x=17..30, y=13..21) with Double-Happiness 囍
    c.rect(17, 13, 30, 21, red[1])
    c.frame(17, 13, 30, 21, org[3])
    c.px(17, 13, org[5])
    c.px(30, 13, org[5])
    # Crisp pixel-art Double-Happiness (囍) motif (two symmetric 喜 glyphs at x=19..23 & x=24..28, y=14..20)
    for gx in (19, 25):
        c.hline(gx, gx + 3, 14, org[5])      # top horizontal stroke
        c.vline(gx + 1, 14, 16, org[5])      # upper vertical stem
        c.hline(gx, gx + 3, 16, org[4])      # middle crossbar
        c.frame(gx, 17, gx + 3, 18, org[5])  # upper mouth box
        c.hline(gx, gx + 3, 20, org[5])      # bottom base stroke
        c.px(gx + 1, 19, org[4])
        c.px(gx + 2, 19, org[4])
    # Shared central bridge connecting double happiness
    c.hline(22, 25, 16, org[5])
    c.hline(22, 25, 18, org[4])

    # --- Lush Embroidered Wedding Pillows & Crimson Silk Quilt (y=21..34) ---
    # Two plump paired wedding pillows (x=10..21 and x=26..37, y=21..25)
    for px0, px1 in ((10, 21), (26, 37)):
        c.rect(px0, 21, px1, 25, mpl[0])
        c.rect(px0 + 1, 22, px1 - 1, 24, red[3])
        c.hline(px0 + 2, px1 - 2, 22, red[4])
        c.px(px0 + 3, 22, pnk[4])
        # Gold brocade end caps & central phoenix stitch
        c.vline(px0 + 1, 22, 24, org[4])
        c.vline(px1 - 1, 22, 24, org[3])
        mid_p = (px0 + px1) // 2
        c.px(mid_p, 23, org[5])
        c.px(mid_p + 1, 23, org[4])

    # White silk inner sheet fold along top of quilt (y=25..26)
    c.hline(8, 39, 25, wht[4])
    c.hline(9, 38, 26, wht[6])

    # Padded Crimson Brocade Wedding Mattress & Quilt (x=6..41, y=27..33)
    for y in range(27, 34):
        for x in range(7, 41):
            if y == 27:
                col = red[4]
            elif y < 31:
                col = red[3] if x < 34 else red[2]
            else:
                col = red[2] if y == 31 else mpl[2]
            # Gold & pink peony brocade pattern across quilt top
            if 28 <= y <= 31 and (x % 6 == 2 and y % 2 == 0):
                col = org[5]
            elif 28 <= y <= 31 and (x % 6 == 3 and y % 2 == 1):
                col = pnk[4]
            c.px(x, y, col)

    # --- Parted & Tied-Back Crimson Silk Bed Drapes (Left x=6..13, Right x=34..41, y=12..37) ---
    for is_left in (True, False):
        for y in range(12, 38):
            # Pinch inward at waist tie y=26..27
            dist_tie = abs(y - 26)
            width = 4 + min(3, dist_tie // 3)
            if is_left:
                x_start, x_end = 6, 6 + width
            else:
                x_start, x_end = 41 - width, 41
            for x in range(x_start, x_end + 1):
                rel = (x - x_start) if is_left else (x_end - x)
                if x == x_end and is_left:
                    col = mpl[0]
                elif x == x_start and not is_left:
                    col = mpl[0]
                elif rel % 2 == 0:
                    col = red[4] if is_left else red[3]
                else:
                    col = red[2] if is_left else mpl[2]
                c.px(x, y, col)
            # Scalloped bottom drape hem
            if y == 37:
                for x in range(x_start, x_end + 1):
                    c.px(x, y, org[4] if x % 2 == 0 else mpl[0])

        # Gold silk tie-back cord & hanging tassel at y=26..31
        tx = 9 if is_left else 38
        c.hline(6, 10, 26, org[4]) if is_left else c.hline(37, 41, 26, org[4])
        c.px(tx, 26, org[5])
        c.vline(tx, 27, 30, org[4])
        c.px(tx, 31, red[4])

    # --- Four Tall Carved Rosewood Canopy Posts (Front x=4..6 & x=41..43, y=8..40) ---
    for px0, lit in ((4, True), (41, False)):
        c.rect(px0, 9, px0 + 2, 39, dwd[0])
        c.vline(px0 + 1, 9, 39, aka[4] if lit else aka[3])
        if lit:
            c.vline(px0 + 2, 10, 39, aka[2])
        else:
            c.vline(px0, 10, 39, dwd[2])
        # Gold ring collars along posts
        for ry in (13, 25, 34):
            c.hline(px0, px0 + 2, ry, org[4])

    # --- 3/4 Top Rosewood Lattice Canopy & Embroidered Valance (x=3..44, y=2..13) ---
    # 3/4 Top roof plane (x=4..43, y=2..8)
    c.rect(4, 2, 43, 8, dwd[0])
    c.px(4, 2, None)
    c.px(43, 2, None)
    # Outer mitered rosewood canopy roof beams
    c.frame(5, 3, 42, 8, aka[3])
    c.hline(5, 42, 3, aka[5])
    # Stretched translucent crimson silk canopy panels divided by wooden cross-ribs
    c.rect(6, 4, 41, 7, red[2])
    for rx in (15, 24, 32):
        c.vline(rx, 4, 7, aka[3])
    c.hline(6, 41, 5, red[3])
    for gx in (10, 20, 28, 37):
        c.px(gx, 5, org[4])
        c.px(gx + 1, 6, org[3])

    # Gilded corner finials atop canopy posts
    for fx in (4, 42):
        c.rect(fx, 1, fx + 1, 2, org[4])
        c.px(fx, 1, org[5])

    # Front carved rosewood & gold-embroidered silk valance (x=5..42, y=9..13)
    c.rect(5, 9, 42, 11, dwd[0])
    c.hline(6, 41, 9, aka[4])
    for vx in range(6, 42):
        c.px(vx, 10, org[5] if vx % 3 == 0 else red[3])
    # Hanging scalloped crimson silk valance fringe with gold beads (y=11..13)
    for vx in range(7, 41):
        if vx % 4 in (0, 1):
            c.px(vx, 12, red[3])
            c.px(vx, 13, org[5])
        else:
            c.px(vx, 12, org[4])

    # --- Low Carved Rosewood Wedding Footstep Stool in Front (x=13..34, y=39..45) ---
    c.rect(13, 39, 34, 45, dwd[0])
    # 3/4 top surface of step-stool with crimson brocade runner pad
    c.rect(14, 40, 33, 41, aka[4])
    c.rect(17, 40, 30, 41, red[3])
    c.hline(18, 29, 40, red[4])
    c.px(23, 40, org[5])
    c.px(24, 40, org[5])
    # Front face & little feet of step-stool
    c.rect(14, 42, 33, 43, aka[2])
    c.hline(17, 30, 42, org[3])
    c.rect(17, 44, 30, 45, kur[0])  # hollow under-stool shadow

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-man-gate — 64x48px (4x3, Class A)
# 명문세가 정원 붉은 둥근 화창 담장 — White estate courtyard wall with an
# octagonal lattice window and dark tile cap.
# ---------------------------------------------------------------------------
def make_man_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kaw = R["kawara"]
    ibu = R["ibushi"]
    rft = R["rooftile"]
    wht = R["white"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    flg = R["flagstone"]
    dwd = R["darkwood"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    mos = R["moss"]
    kur = R["kuro"]

    # Ground contact shadow along base plinth
    c.rect(2, 43, 61, 45, kur[0])
    c.hline(4, 59, 46, kur[1])

    # --- Carved Blue-Grey Granite Plinth Base (x=2..61, y=37..44) ---
    c.rect(2, 37, 61, 44, stn[0])
    # 3/4 top stone coping ledge (y=37..38)
    c.hline(3, 60, 38, stn[5])
    c.hline(3, 30, 37, stn[6])
    c.hline(31, 60, 37, stn[4])
    # Front carved granite plinth blocks & recessed relief panels (y=39..43)
    c.rect(3, 39, 60, 43, stn[2])
    for bx0, bx1 in ((10, 28), (35, 53)):
        c.frame(bx0, 40, bx1, 42, stn[1])
        c.hline(bx0 + 1, bx1 - 1, 41, stn[3])
    # Subtle courtyard moss tufts along stone joint near ground
    for mx in (9, 10, 29, 46, 47, 54):
        c.px(mx, 43, mos[2])
        c.px(mx, 42, mos[3])

    # --- Whitewashed Jiangnan Plaster Wall & Flanking Stone Pilasters (y=15..37) ---
    c.rect(3, 15, 60, 37, stn[0])
    # White plaster wall expanse (x=8..55, y=16..36)
    for y in range(16, 37):
        for x in range(8, 56):
            if y <= 17:
                col = cwh[2]  # crisp 2px eave shadow under dark tile overhang
            elif y == 18:
                col = cwh[4]
            elif y >= 35:
                col = wht[3] if (x + y) % 5 == 0 else wht[4]  # subtle weathered lime base
            else:
                col = wht[6] if (x * 2 + y) < 84 else wht[5]
                if (x * 7 + y * 13) % 29 == 0:
                    col = cwh[4]
            c.px(x, y, col)

    # Flanking grey stone pilasters on left (x=3..8) & right (x=55..60)
    for px0, lit in ((3, True), (55, False)):
        c.rect(px0, 15, px0 + 5, 37, stn[0])
        for y in range(16, 37):
            shade = flg[1] if y <= 17 else (flg[4] if lit else flg[3])
            c.hline(px0 + 1, px0 + 4, y, shade)
            if lit:
                c.px(px0 + 1, y, stn[5] if y > 17 else stn[2])
            else:
                c.px(px0 + 4, y, stn[1])
            if y in (21, 27, 33):
                c.hline(px0 + 1, px0 + 4, y, stn[1])  # ashlar block mortar course

    # --- Octagonal Crimson Lattice Window (Huachuang 花窗, center=(31.5, 26.5), rx=10.5, ry=9.5) ---
    cx, cy = 31.5, 26.5

    def oct_dist(x: int, y: int) -> float:
        dx = abs(x - cx) / 10.5
        dy = abs(y - cy) / 9.5
        return max(dx, dy, (dx + dy) * 0.72)

    # Carve octagonal opening with 1px dark grey mortar rim, 2px crimson frame, and open lattice interior
    for y in range(16, 37):
        for x in range(19, 45):
            d = oct_dist(x, y)
            if d <= 1.04:
                if d > 0.94:
                    # Outer plaster reveal / dark outline border
                    c.px(x, y, stn[1] if (x < cx and y < cy) else stn[4])
                elif d > 0.76:
                    # Crimson lacquered octagonal wooden frame
                    if d > 0.88:
                        c.px(x, y, dwd[0])
                    else:
                        lit_frame = (x - cx) + (y - cy) < 0
                        c.px(x, y, red[3] if lit_frame else mpl[2])
                else:
                    # Punch open window void (strictly binary alpha=0) before drawing lattice bars!
                    c.px(x, y, None)

    # 3/4 Inner bottom-right masonry wall thickness visible inside the window opening
    for y in range(18, 35):
        for x in range(21, 43):
            if c.get_alpha(x, y) == 0:
                # If shifted (-2, -2) hits the solid frame, draw 3/4 inner depth sill/jamb
                d_shift = oct_dist(x + 1, y + 2)
                if d_shift > 0.76:
                    c.px(x, y, cwh[3] if y > cy else stn[2])

    # Intricate Crimson Endless-Knot & Floral Lattice Bars inside Window Opening
    ix_c, iy_c = 31, 26
    # Central open octagonal floral medallion ring (r ~ 3..4)
    for y in range(iy_c - 4, iy_c + 5):
        for x in range(ix_c - 4, ix_c + 5):
            if oct_dist(x, y) <= 0.76:
                md = max(abs(x - ix_c), abs(y - iy_c))
                sd = abs(x - ix_c) + abs(y - iy_c)
                if md in (3, 4) and sd in (4, 5, 6):
                    c.px(x, y, red[3] if (x + y) < (ix_c + iy_c) else mpl[1])
                elif md == 2 and sd == 3:
                    c.px(x, y, org[4])  # gilded inner floral corner studs

    # Cardinal & stepped fretwork lattice struts connecting medallion to outer octagonal frame
    for x in range(22, 42):
        if oct_dist(x, iy_c - 3) <= 0.77 and abs(x - ix_c) >= 4:
            c.px(x, iy_c - 3, red[3])
            c.px(x, iy_c - 2, dwd[0])
        if oct_dist(x, iy_c + 3) <= 0.77 and abs(x - ix_c) >= 4:
            c.px(x, iy_c + 2, red[3])
            c.px(x, iy_c + 3, mpl[1])
    for y in range(18, 35):
        if oct_dist(ix_c - 3, y) <= 0.77 and abs(y - iy_c) >= 4:
            c.px(ix_c - 3, y, red[3])
            c.px(ix_c - 2, y, mpl[1])
        if oct_dist(ix_c + 3, y) <= 0.77 and abs(y - iy_c) >= 4:
            c.px(ix_c + 2, y, red[3])
            c.px(ix_c + 3, y, dwd[0])
    # Corner fretwork L-hooks in the 4 quadrants
    for sx in (-1, 1):
        for sy in (-1, 1):
            qx = ix_c + sx * 6
            qy = iy_c + sy * 4
            if oct_dist(qx, qy) <= 0.76:
                c.px(qx, qy, red[3])
                c.px(qx - sx, qy, org[4])
                c.px(qx, qy - sy, red[2])

    # --- Dark Glazed Qingwa (青瓦) Tile Wall Cap Roof (x=1..62, y=3..15) ---
    # Upturned ridge finials at left (x=1..4) and right (x=59..62)
    c.rect(2, 3, 4, 6, kaw[0])
    c.px(3, 3, kaw[5])
    c.px(3, 4, kaw[4])
    c.rect(59, 3, 61, 6, kaw[0])
    c.px(60, 3, kaw[4])
    c.px(60, 4, kaw[3])

    # Main central horizontal roof ridge beam (x=3..60, y=4..6)
    c.rect(3, 4, 60, 6, kaw[0])
    c.hline(4, 59, 4, kaw[6])  # bright top ridge highlight
    for x in range(4, 60):
        c.px(x, 5, kaw[4] if x % 3 != 0 else kaw[5])
        c.px(x, 6, kaw[1])

    # Sloped 3/4 front bamboo-tube tile courses (x=1..62, y=7..14)
    c.rect(1, 7, 62, 14, kaw[0])
    c.px(1, 7, None)
    c.px(62, 7, None)
    for y in range(7, 14):
        for x in range(2, 62):
            mod = x % 4
            if mod == 0:
                # Raised cylindrical convex roof tile rib (lit left)
                col = kaw[5] if y < 11 else kaw[4]
            elif mod == 1:
                col = kaw[3] if y < 12 else kaw[2]
            elif mod == 2:
                # Concave pan tile valley
                col = kaw[1] if y % 2 == 0 else rft[1]
            else:
                col = kaw[2]
            c.px(x, y, col)

    # Scalloped round drip-tile eaves (瓦當, y=14..15)
    c.hline(1, 62, 14, kaw[0])
    for x in range(2, 62):
        if x % 4 in (0, 1):
            c.px(x, 14, ibu[5] if x % 4 == 0 else ibu[3])
            c.px(x, 15, kaw[0])
        else:
            c.px(x, 15, stn[1] if 3 <= x <= 60 else None)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-man-crane — 32x48px (2x3, Class A)
# 정원 청동 학(선학) 한 쌍 조각상 — Graceful patinated bronze cranes poised on
# a carved stone garden plinth.
# ---------------------------------------------------------------------------
def make_man_crane() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    tel = R["teal"]
    mid = R["midori"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    mos = R["moss"]
    kur = R["kuro"]

    # Ground contact shadow underneath stone plinth
    c.ellipse(15.5, 44.0, 12.5, 2.5, kur[0])
    c.hline(6, 25, 46, kur[1])

    # --- Carved Grey Granite Garden Plinth (x=5..26, y=32..44) ---
    # Bottom flared stone base (x=5..26, y=39..44)
    c.rect(5, 39, 26, 44, stn[0])
    c.px(5, 39, None)
    c.px(26, 39, None)
    c.hline(6, 25, 39, stn[5])
    c.rect(6, 40, 25, 43, stn[2])
    c.hline(8, 23, 41, stn[3])
    c.vline(6, 40, 43, stn[4])
    c.px(7, 43, mos[3])
    c.px(23, 43, mos[2])

    # Waisted lotus-carved middle neck (x=7..24, y=36..38)
    c.rect(7, 36, 24, 38, stn[0])
    for x in range(8, 24):
        c.px(x, 37, stn[4] if x % 3 == 0 else stn[2])
    c.hline(8, 23, 38, stn[1])

    # 3/4 Top stone platform slab (x=6..25, y=31..36)
    c.rect(6, 31, 25, 35, stn[0])
    c.px(6, 31, None)
    c.px(25, 31, None)
    # Lit top plane of plinth (y=32..34)
    c.rect(7, 32, 24, 34, stn[4])
    c.hline(7, 23, 32, stn[6])
    c.vline(7, 32, 34, stn[5])
    c.hline(7, 24, 35, stn[3])  # front lip

    # Cast bronze cloud/rock mounting pad atop stone plinth (x=8..23, y=31..33)
    c.ellipse(15.5, 32.3, 7.2, 1.8, mid[0])
    c.ellipse(15.5, 32.0, 6.3, 1.2, cha[4])
    c.hline(11, 18, 32, tel[3])

    # --- Left Taller Patinated Bronze Crane (standing proud, facing right: x=5..17, y=3..32) ---
    # Slender bronze legs (y=23..32)
    c.vline(10, 23, 32, mid[0])
    c.vline(11, 23, 32, cha[5])
    c.vline(13, 24, 32, mid[0])
    c.px(13, 27, org[4])  # knee joint glint

    # Sculpted body & folded layered wing plumage (cx=10.5, cy=19.5, rx=4.8, ry=3.8)
    c.ellipse(10.5, 19.8, 5.0, 3.8, mid[0])
    # Dark tail plume drooping slightly down-left (x=5..8, y=20..24)
    c.rect(5, 20, 7, 23, mid[0])
    c.px(6, 21, cha[3])
    c.px(6, 22, mid[2])
    c.px(5, 23, mid[1])
    # Verdigris patinated bronze wing feathers with warm gold-bronze sheen
    c.ellipse(10.8, 19.5, 4.0, 2.8, tel[2])
    c.hline(8, 13, 18, tel[4])
    c.hline(8, 12, 19, tel[5])  # verdigris top highlight
    c.px(10, 18, org[4])        # warm polished bronze glint
    c.px(11, 19, cha[5])
    c.hline(8, 13, 21, mid[2])  # lower wing feather layering
    c.px(9, 20, cha[4])
    c.px(12, 20, tel[3])

    # Graceful S-curved slender bronze neck rising from chest (x=13,y=17) -> (x=11,y=11) -> (x=12,y=5)
    neck_pts = [(13, 17), (14, 15), (13, 13), (12, 11), (11, 9), (11, 7), (12, 5)]
    for nx, ny in neck_pts:
        c.rect(nx - 1, ny, nx + 1, ny + 1, mid[0])
    for nx, ny in neck_pts:
        c.px(nx, ny, tel[4] if ny < 12 else cha[5])
        if ny in (8, 14):
            c.px(nx, ny, org[4])

    # Left crane head, red-bronze crown & pointed golden beak pointing right-up (y=3..6)
    c.rect(11, 3, 14, 5, mid[0])
    c.px(12, 3, red[3])  # cinnabar/red-lacquered immortal crane crown
    c.px(13, 3, red[4])
    c.px(12, 4, tel[5])
    c.px(13, 4, org[5])
    # Long slender beak extending right (x=15..18, y=4..5)
    c.hline(15, 18, 4, org[4])
    c.px(15, 4, org[5])
    c.hline(15, 17, 5, mid[0])

    # --- Right Companion Bronze Crane (poised forward-right, neck arched inward: x=15..27, y=12..32) ---
    # Slender bronze legs (y=25..32)
    c.vline(19, 25, 32, mid[0])
    c.vline(20, 25, 32, cha[4])
    c.vline(22, 25, 32, mid[0])
    c.px(20, 28, org[4])

    # Sculpted body & upturned fanned tail feathers on right (x=16..26, y=19..26)
    c.ellipse(21.0, 22.2, 4.8, 3.3, mid[0])
    # Upturned ornamental tail plume on far right (x=24..27, y=18..22)
    c.rect(24, 18, 26, 22, mid[0])
    c.px(25, 18, tel[4])
    c.px(25, 19, cha[5])
    c.px(26, 19, mid[1])
    c.px(25, 20, mid[3])
    # Companion wing plumage
    c.ellipse(20.8, 22.0, 3.8, 2.3, tel[2])
    c.hline(18, 23, 21, tel[4])
    c.px(19, 20, tel[5])
    c.px(20, 21, org[4])
    c.px(21, 22, cha[5])
    c.hline(19, 23, 23, mid[2])

    # Arched neck curving up from left chest (x=17,y=21) -> (x=18,y=15) -> bowing left toward taller crane
    r_neck = [(17, 20), (17, 18), (18, 16), (19, 14), (18, 13)]
    for nx, ny in r_neck:
        c.rect(nx - 1, ny, nx + 1, ny + 1, mid[0])
    for nx, ny in r_neck:
        c.px(nx, ny, tel[4] if ny < 16 else cha[5])

    # Companion crane head & beak facing left toward taller crane (x=14..19, y=12..14)
    c.rect(16, 12, 19, 14, mid[0])
    c.px(17, 12, red[3])
    c.px(18, 12, tel[5])
    c.px(17, 13, org[4])
    c.hline(14, 15, 13, org[5])  # beak pointing left
    c.px(15, 14, mid[0])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-man-bons — 32x48px (2x3, Class A)
# 대형 화분 철쭉·소나무 명품 분재대 — Carved rosewood pedestal holding a glazed
# pot with a sculpted flowering bonsai.
# ---------------------------------------------------------------------------
def make_man_bons() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    aka = R["aka"]
    cha = R["cha"]
    ced = R["cedar"]
    til = R["tile"]
    blu = R["blue"]
    wht = R["white"]
    mos = R["moss"]
    lwn = R["lawn"]
    stn = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadow underneath pedestal legs
    c.ellipse(15.5, 44.0, 10.5, 2.3, kur[0])
    c.hline(7, 24, 46, kur[1])

    # --- Tall Carved Rosewood Bonsai Pedestal (x=6..25, y=28..45) ---
    # Rear legs glimpsed in depth (x=9, 21, y=35..41)
    c.rect(9, 35, 10, 41, dwd[0])
    c.vline(9, 36, 40, dwd[2])
    c.rect(21, 35, 22, 41, dwd[0])

    # Lower horizontal display stretcher shelf (x=8..23, y=39..41)
    c.rect(8, 39, 23, 41, dwd[0])
    c.hline(9, 22, 39, aka[3])
    c.hline(9, 22, 40, dwd[3])

    # Front left & right carved cabriole legs (x=6..8 & x=23..25, y=31..44)
    for lx, lit in ((6, True), (23, False)):
        c.rect(lx, 31, lx + 2, 44, dwd[0])
        c.vline(lx + 1, 31, 43, aka[3] if lit else aka[2])
        c.px(lx + 1, 43, org[3])  # brass foot tip

    # Pierced carved rosewood apron & 3/4 top stand platform (x=6..25, y=28..35)
    c.rect(6, 28, 25, 34, dwd[0])
    # 3/4 stand top surface (y=28..30)
    c.rect(7, 29, 24, 30, aka[3])
    c.hline(7, 22, 29, aka[4])
    # Pierced front apron (y=31..34) with gold scroll accent
    c.rect(8, 31, 23, 33, aka[1])
    c.hline(9, 22, 32, aka[2])
    c.px(15, 32, org[4])
    c.px(16, 32, org[5])
    # Open cutout arches under apron
    c.rect(11, 34, 14, 34, None)
    c.rect(17, 34, 20, 34, None)

    # --- Glazed Cobalt-Celadon Hexagonal Bonsai Pot (x=5..26, y=20..29) ---
    c.rect(6, 21, 25, 28, til[0])
    c.px(6, 28, None)
    c.px(25, 28, None)
    # Pot front body with hand-painted blue-and-white scroll motif (y=23..27)
    for y in range(23, 28):
        for x in range(7, 25):
            shade = til[5] if x < 12 else (til[4] if x < 20 else til[2])
            if 24 <= y <= 26 and 10 <= x <= 21:
                # White porcelain reserve cartel with cobalt cloud motif
                if y in (24, 26) or x in (10, 21):
                    shade = blu[3]
                else:
                    shade = blu[3] if x % 3 == 0 else wht[6]
            c.px(x, y, shade)
    # Pot bottom little glazed feet resting on wood stand
    c.rect(8, 28, 10, 28, til[3])
    c.rect(21, 28, 23, 28, til[2])

    # 3/4 Top Rim & Lush Moss Soil Bed (x=5..26, y=19..23)
    c.ellipse(15.5, 21.0, 10.2, 2.3, til[0])
    c.ellipse(15.5, 20.8, 9.4, 1.8, til[5])
    c.hline(8, 20, 19, til[6])
    # Velvet green moss & soil dome inside pot
    c.ellipse(15.5, 21.0, 8.0, 1.4, mos[2])
    c.hline(9, 21, 20, lwn[3])
    c.hline(10, 18, 20, lwn[4])
    # Miniature scholar's viewing rock (suiseki) nestled on right of soil bed (x=19..22, y=18..21)
    c.rect(19, 18, 22, 21, stn[0])
    c.px(19, 18, None)
    c.px(20, 18, stn[5])
    c.px(20, 19, stn[4])
    c.px(21, 19, stn[2])
    c.px(20, 20, stn[3])
    c.px(21, 20, stn[1])

    # --- Gnarled Aged Bonsai Trunk & Sweeping Branches (y=8..21) ---
    # Thick root flare (nebari) & S-curving weathered pine/azalea trunk
    trunk_segs = [
        (13, 20, 4), (12, 19, 4), (11, 18, 3), (10, 16, 3),
        (11, 14, 3), (13, 12, 3), (15, 10, 3), (16, 8, 2),
    ]
    for tx, ty, tw in trunk_segs:
        c.rect(tx - 1, ty, tx + tw, ty + 1, dwd[0])
    for tx, ty, tw in trunk_segs:
        c.px(tx, ty, cha[6] if ty % 2 == 0 else ced[5])  # top-left bark ridge highlight
        for bx in range(tx + 1, tx + tw):
            c.px(bx, ty, cha[4] if bx == tx + 1 else wod[2])
            c.px(bx, ty + 1, wod[3] if bx == tx + 1 else dwd[2])

    # Exposed bleached deadwood *jin* spur jutting up-left at (x=9..10, y=11..13)
    c.px(9, 12, ced[6])
    c.px(10, 13, ced[5])

    # Right cascading branch extending to flowering azalea pad (x=15..23, y=14..16)
    c.line(14, 14, 22, 15, dwd[0])
    c.line(14, 15, 22, 16, cha[5])

    # --- Sculpted Cloud Foliage Pads + Blooming Crimson-Pink Azalea Clusters ---
    def draw_pine_pad(cx_p: float, cy_p: float, rx_p: float, ry_p: float) -> None:
        # Dark emerald silhouette outline with organic bumpy needle edges
        c.ellipse(cx_p, cy_p, rx_p + 0.8, ry_p + 0.7, fol[0])
        for y in range(int(cy_p - ry_p - 1), int(cy_p + ry_p + 2)):
            for x in range(int(cx_p - rx_p - 1), int(cx_p + rx_p + 2)):
                dx = (x - cx_p) / rx_p
                dy = (y - cy_p) / ry_p
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Top-left directional needle clusters
                    light = -dx * 0.55 - dy * 0.75
                    tex = ((x * 5 + y * 3) % 4 == 0)
                    if light > 0.35:
                        col = fol[5] if tex else fol[4]
                    elif light > -0.1:
                        col = fol[4] if tex else fol[3]
                    elif light > -0.45:
                        col = fol[2] if not tex else grn[2]
                    else:
                        col = fol[1]
                    c.px(x, y, col)

    # 1) Lower-left cloud pad (cx=7.5, cy=14.5, rx=4.8, ry=2.6)
    draw_pine_pad(7.5, 14.5, 4.8, 2.6)
    # 2) Sweeping right cascade pad (cx=23.0, cy=14.5, rx=5.5, ry=2.8)
    draw_pine_pad(23.0, 14.5, 5.5, 2.8)
    # 3) Mid-back depth pad (cx=18.5, cy=9.8, rx=4.5, ry=2.4)
    draw_pine_pad(18.5, 9.8, 4.5, 2.4)
    # 4) Grand upper apex crown pad (cx=14.0, cy=5.8, rx=6.5, ry=3.0)
    draw_pine_pad(14.0, 5.8, 6.5, 3.0)

    # Crisp needle specular highlights on upper crown & left pad
    for hx, hy in ((11, 4), (13, 4), (15, 5), (5, 13), (7, 13), (21, 13)):
        c.px(hx, hy, fol[6])

    # Vibrant Royal Azalea (철쭉) Blossom Clusters woven across pads
    blossoms = [
        (6, 14), (8, 15),           # left pad blooms
        (12, 5), (16, 6), (18, 9),  # crown & mid blooms
        (20, 14), (22, 13), (24, 15), (26, 14), (23, 16),  # rich right cascade blooms
    ]
    for bx, by in blossoms:
        c.px(bx, by, pnk[4])
        c.px(bx - 1, by, pnk[5])
        c.px(bx, by + 1, red[3])
        c.px(bx + 1, by, red[4])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-man-lamp — 32x48px (2x3, Class A)
# 대저택 회랑 황동 유리 6각 정원등 — Tall carved stone-and-brass courtyard lamp
# glowing warmly behind painted glass.
# ---------------------------------------------------------------------------
def make_man_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    crm = R["cream"]
    red = R["red"]
    dwd = R["darkwood"]
    kur = R["kuro"]

    # Ground contact shadow + soft warm ambient lantern glow hint on base stone
    c.ellipse(15.5, 44.0, 9.5, 2.3, kur[0])
    c.hline(8, 23, 46, kur[1])

    # --- Stepped Carved Granite Octagonal Base & Pedestal Column (y=24..45) ---
    # Wide stepped bottom stone base (x=8..23, y=38..44)
    c.rect(8, 38, 23, 44, stn[0])
    c.px(8, 38, None)
    c.px(23, 38, None)
    c.hline(9, 22, 39, stn[5])
    c.rect(9, 40, 22, 43, stn[2])
    c.hline(10, 21, 41, stn[3])
    c.vline(9, 40, 43, stn[4])

    # Lotus-carved stone collar (x=10..21, y=35..38)
    c.rect(10, 35, 21, 38, stn[0])
    c.hline(11, 20, 36, stn[5])
    for lx in range(11, 21):
        c.px(lx, 37, stn[4] if lx % 2 == 0 else stn[2])

    # Carved granite central pillar shaft (x=13..18, y=24..35) with brass bands
    c.rect(13, 24, 18, 35, stn[0])
    for y in range(25, 35):
        c.px(14, y, stn[5])
        c.px(15, y, stn[4])
        c.px(16, y, flg[3])
        c.px(17, y, stn[2])
    # Cast brass decorative bands & cloud-scroll support brackets (y=23..26, y=30)
    c.rect(12, 30, 19, 31, dwd[0])
    c.hline(13, 18, 30, org[4])
    c.px(14, 30, org[5])

    # Ornate brass bracket arms supporting the hexagonal lantern tray (x=9..22, y=21..25)
    c.rect(11, 23, 20, 25, dwd[0])
    c.hline(12, 19, 24, org[3])
    c.px(13, 24, org[5])
    # Left & right brass cloud-scroll brackets under tray
    c.rect(10, 23, 11, 24, cha[3])
    c.px(10, 23, org[4])
    c.rect(20, 23, 21, 24, cha[2])
    c.px(21, 23, org[3])

    # Lower hexagonal brass tray & miniature balustrade (x=8..23, y=20..22)
    c.rect(8, 20, 23, 22, dwd[0])
    c.hline(9, 22, 20, org[5])
    for bx in range(9, 23):
        c.px(bx, 21, org[4] if bx % 2 == 0 else cha[3])
    c.hline(9, 22, 22, cha[4])

    # --- Hexagonal Brass & Warm Glowing Painted Glass Chamber (x=8..23, y=10..19) ---
    c.rect(8, 10, 23, 19, dwd[0])
    # Brass vertical corner mullions dividing 3 visible hexagonal facets:
    # Left angled facet: x=9..11 | Center front facet: x=13..18 | Right angled facet: x=20..22
    for mx in (8, 12, 19, 23):
        c.vline(mx, 10, 19, dwd[0])
    c.vline(12, 11, 19, cha[4])
    c.vline(19, 11, 19, cha[3])

    # Warm radial lantern flame glow across the 3 painted glass panes
    for y in range(11, 20):
        for x in range(9, 23):
            if x in (12, 19):
                continue
            dist = math.hypot((x - 15.5) * 0.85, (y - 15.5) * 1.1)
            if dist < 1.6:
                col = crm[6]  # brilliant white-gold wick core
            elif dist < 3.0:
                col = org[5]  # bright warm golden glow
            elif dist < 4.8:
                col = aka[7] if x < 16 else org[4]
            else:
                col = org[3] if y > 13 else cha[6]
            c.px(x, y, col)

    # Delicate hand-painted red plum-blossom branch silhouette on center & side glass panes
    for px_b, py_b in ((14, 17), (15, 16), (17, 14)):
        c.px(px_b, py_b, cha[3])
    c.px(16, 13, red[3])  # painted blossom on glowing glass
    c.px(17, 13, red[4])
    c.px(14, 14, red[3])
    c.px(10, 15, red[2])
    c.px(21, 15, red[2])

    # Brass lattice fretwork header at top of glass panes (y=11)
    for x in (9, 11, 13, 15, 16, 18, 20, 22):
        c.px(x, 11, cha[4])

    # --- Hexagonal Upturned Bronze-and-Tile Pagoda Roof & Crimson Tassels (y=2..11) ---
    # Swept upturned eaves spanning x=4..27 at y=8..10
    c.hline(4, 27, 9, kaw[0])
    c.px(4, 8, org[5])   # upturned left dragon-tail eave tip
    c.px(5, 8, org[4])
    c.px(27, 8, org[4])  # upturned right eave tip
    c.px(26, 8, org[3])

    # Hanging crimson silk tassels with gold beads from left & right eave tips (x=5 & x=26, y=10..15)
    for tx in (5, 26):
        c.px(tx, 10, org[5])
        c.vline(tx, 11, 14, red[3])
        c.px(tx, 12, red[4])
        c.px(tx, 15, dwd[0])

    # Sloped hexagonal roof tiers (y=4..10) with gilded hip ridges
    roof_spans = [
        (4, 13, 18),
        (5, 11, 20),
        (6, 9, 22),
        (7, 7, 24),
        (8, 6, 25),
        (9, 5, 26),
    ]
    for ry, rx0, rx1 in roof_spans:
        c.hline(rx0, rx1, ry, kaw[0])
        for rx in range(rx0 + 1, rx1):
            # Dark青瓦 facets separated by warm gilded brass hip ribs
            if rx in (rx0 + 1, 12, 19, rx1 - 1):
                col = org[4] if rx < 16 else org[3]
            else:
                col = kaw[4] if rx < 15 else (kaw[3] if rx < 19 else kaw[1])
            c.px(rx, ry, col)
    c.hline(7, 24, 10, kaw[0])

    # Gilded brass lotus-bud finial crowning the lantern apex (x=14..17, y=1..4)
    c.rect(14, 2, 17, 3, dwd[0])
    c.px(15, 1, org[5])
    c.px(16, 1, org[4])
    c.px(15, 2, crm[6])
    c.px(16, 2, org[5])
    c.hline(14, 17, 3, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-man-fnt — 48x48px (3x3, Class A)
# 청석 잉어 조각 정원 연못 수반 — Tiered carved grey granite garden pool with
# jumping stone carp centerpiece.
# ---------------------------------------------------------------------------
def make_man_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    wht = R["white"]
    mos = R["moss"]
    kur = R["kuro"]

    cx, cy = 23.5, 25.5

    def oct_pool(x: int, y: int, rx: float, ry: float, cy_o: float) -> float:
        dx = abs(x - cx) / rx
        dy = abs(y - cy_o) / ry
        return max(dx, dy, (dx + dy) * 0.72)

    # Ground contact shadow around octagonal granite basin base
    for y in range(32, 47):
        for x in range(2, 46):
            if oct_pool(x, y, 21.0, 10.5, 36.0) <= 1.0:
                c.px(x, y, kur[0])
    c.hline(10, 37, 46, kur[1])

    # --- Front Vertical Carved Granite Basin Wall & Plinth Feet (y=26..44) ---
    for y in range(26, 45):
        # Taper slightly inward below coping lip, then flare at bottom plinth y=41..43
        flare = 0.8 if y >= 41 else 0.0
        for x in range(3, 45):
            # Extrude octagonal rim downward to form thick 3/4 stone basin tub
            rel_y = min(26, y)
            d = oct_pool(x, 26.0, 19.5 + flare, 9.8, 25.5)
            # Only draw within front cylinder projection matching octagonal width & lower octagon floor
            d_bot = oct_pool(x, y, 19.8 + flare, 9.5, 34.5)
            if d <= 1.0 and d_bot <= 1.05:
                if d_bot > 0.96 or x <= 4 or x >= 43 or y == 44:
                    c.px(x, y, stn[0])
                else:
                    # Directional shading from top-left across front octagonal facets
                    if x < 15:
                        col = stn[4]
                    elif x <= 32:
                        col = stn[3]
                    else:
                        col = stn[1]
                    # Recessed carved relief frames on front 3 octagonal facets
                    if 31 <= y <= 39:
                        if (7 <= x <= 13) or (17 <= x <= 30) or (34 <= x <= 40):
                            if y in (31, 39) or x in (7, 13, 17, 30, 34, 40):
                                col = stn[1]
                            elif y == 35 and x % 2 == 0:
                                col = stn[4] if x < 31 else stn[2]  # lotus scroll relief
                    if y == 41:
                        col = stn[5] if x < 28 else stn[3]  # lower plinth ledge highlight
                    c.px(x, y, col)

    # Mossy garden patina along lower stone basin joints
    for mx, my in ((9, 41), (10, 42), (18, 43), (19, 42), (33, 42), (34, 41)):
        c.px(mx, my, mos[2])
        c.px(mx, my - 1, mos[3])

    # --- 3/4 Octagonal Stone Coping Rim & Deep Jade Courtyard Water (y=15..36) ---
    for y in range(15, 37):
        for x in range(2, 46):
            d_out = oct_pool(x, y, 20.5, 10.2, cy)
            d_in = oct_pool(x, y, 16.5, 7.6, cy + 0.3)
            if d_out <= 1.0:
                if d_out > 0.93:
                    c.px(x, y, stn[0])  # crisp outer stone rim outline
                elif d_in > 1.0:
                    # Flat top stone coping ledge (lit top-left)
                    lit = (x - cx) * 0.6 + (y - cy) < 0
                    if d_in <= 1.08:
                        c.px(x, y, stn[1] if y < cy else stn[6])  # inner rim bevel
                    else:
                        c.px(x, y, stn[5] if lit else stn[3])
                        if x < 22 and y < 22 and (x + y) % 5 == 0:
                            c.px(x, y, stn[6])
                else:
                    # Inside basin: visible inner rear stone wall (2px deep) + jade-blue water
                    d_water = oct_pool(x, y - 2, 16.5, 7.6, cy + 0.3)
                    if y < cy + 2 and d_water > 1.0:
                        c.px(x, y, stn[1] if x < cx else stn[0])  # inner back wall above water line
                    else:
                        # Translucent jade-teal courtyard water graded from deep center to lighter edge
                        wd = math.hypot((x - cx) / 16.0, (y - (cy + 1.0)) / 7.2)
                        if wd < 0.42:
                            col = gls[2]
                        elif wd < 0.75:
                            col = tel[2] if (x + y) % 3 != 0 else gls[3]
                        else:
                            col = tel[3]
                        c.px(x, y, col)

    # Floating miniature emerald lotus pads & pink lotus bud on pool water
    # Left-front lotus pad (x=11..15, y=26..28) + pink bud
    c.ellipse(13.0, 27.2, 2.5, 1.3, fol[2])
    c.hline(12, 14, 27, fol[4])
    c.px(12, 26, pnk[4])
    c.px(12, 25, pnk[5])
    # Right-rear lotus pad (x=32..36, y=23..25)
    c.ellipse(34.0, 24.0, 2.3, 1.2, fol[2])
    c.hline(33, 35, 24, grn[4])

    # Concentric sparkling water ripples around centerpiece pedestal
    for rx_r, ry_r, rcol in ((11.5, 4.6, gls[4]), (7.8, 3.2, gls[5])):
        for deg in range(0, 360, 12):
            if (deg // 24) % 2 == 0:
                rad = math.radians(deg)
                px_r = int(round(cx + rx_r * math.cos(rad)))
                py_r = int(round((cy + 1.0) + ry_r * math.sin(rad)))
                c.px(px_r, py_r, rcol)

    # --- Centerpiece Lotus Pedestal & Sculpted Leaping Stone Carp (y=3..28) ---
    # Submerged & emerging carved stone wave/lotus pedestal (x=18..29, y=21..27)
    c.ellipse(23.5, 25.5, 5.2, 2.4, stn[0])
    c.ellipse(23.5, 24.8, 4.5, 1.9, stn[3])
    for lx in range(19, 29):
        c.px(lx, 24, stn[5] if lx % 2 == 0 else stn[2])  # carved lotus petals
    # White water foam collar swirling around pedestal base
    for fx, fy in ((18, 26), (19, 27), (21, 27), (26, 27), (28, 26), (29, 25)):
        c.px(fx, fy, gls[6])

    # Sculpted Leaping Granite Carp (청석 잉어 조각, S-curving upward y=4..24)
    # Bifurcated fanned tail splashing out of the lotus waves (x=17..23, y=19..24)
    c.rect(17, 20, 22, 23, stn[0])
    c.px(18, 20, stn[5])
    c.px(19, 21, stn[4])
    c.px(18, 22, stn[3])
    c.px(21, 22, stn[2])

    # Muscular arched carp body curving from (x=22,y=21) -> right belly (x=27,y=15) -> upturned head (x=23,y=6)
    body_slices = [
        (21, 20, 5),
        (22, 19, 6),
        (22, 17, 7),
        (22, 15, 7),
        (21, 13, 7),
        (20, 11, 7),
        (20, 9, 6),
        (21, 7, 5),
        (21, 5, 4),
    ]
    for bx, by, bw in body_slices:
        c.rect(bx - 1, by, bx + bw, by + 1, stn[0])
    for bx, by, bw in body_slices:
        for ix in range(bx, bx + bw):
            rel = ix - bx
            if rel == 0:
                col = stn[6] if by < 15 else stn[5]  # bright top-left carved granite highlight
            elif rel <= 2:
                # Carved overlapping fish-scale texture!
                col = stn[5] if (ix + by) % 2 == 0 else stn[3]
            elif rel <= bw - 2:
                col = stn[3] if (ix + by) % 2 == 0 else flg[2]
            else:
                col = stn[1]  # right shadow side
            c.px(ix, by, col)
            c.px(ix, by + 1, stn[4] if rel == 0 else (stn[2] if rel < bw - 1 else stn[1]))

    # Flared dorsal fin on left curve (x=18..20, y=12..17) & pectoral fin on right (x=28..30, y=12..15)
    for dy in range(12, 18):
        c.px(18, dy, stn[0])
        c.px(19, dy, stn[5] if dy % 2 == 0 else stn[3])
    c.rect(28, 12, 30, 15, stn[0])
    c.px(29, 13, stn[4])
    c.px(29, 14, stn[2])

    # Carp sculpted head, eye, barbels, and upturned spouting mouth at apex (x=21..25, y=4..8)
    c.px(22, 7, stn[0])   # carved round carp eye socket
    c.px(22, 6, wht[5])   # eye rim glint
    c.px(20, 6, kaw[5])   # left stone whisker barbel
    c.px(26, 6, kaw[3])   # right stone whisker barbel
    c.hline(22, 24, 4, stn[6])  # open upturned stone mouth rim
    c.px(23, 4, gls[3])         # water spout throat

    # Sparkling Fountain Water Arcs Spouting Left & Right into the Pool!
    c.px(23, 3, wht[6])
    c.px(22, 2, wht[6])
    c.px(24, 2, gls[6])
    # Left parabolic water jet (from mouth (22,3) -> arc peak (16,4) -> splash (11,22))
    left_jet = [
        (21, 3, wht[6]), (19, 3, gls[6]), (17, 4, wht[6]), (15, 6, gls[6]),
        (14, 8, gls[5]), (13, 11, gls[6]), (12, 14, gls[5]), (12, 17, gls[6]),
        (11, 20, wht[6]), (11, 22, wht[6]),
    ]
    # Right parabolic water jet (from mouth (24,3) -> arc peak (30,4) -> splash (36,22))
    right_jet = [
        (25, 3, wht[6]), (27, 3, gls[6]), (29, 4, wht[6]), (31, 6, gls[6]),
        (33, 8, gls[5]), (34, 11, gls[6]), (35, 14, gls[5]), (35, 17, gls[6]),
        (36, 20, wht[6]), (36, 22, wht[6]),
    ]
    for wx, wy, wcol in left_jet + right_jet:
        c.px(wx, wy, wcol)
    # Splash droplets where fountain jets hit the water surface
    for sx, sy in ((10, 21), (12, 23), (11, 23), (35, 23), (37, 21), (36, 23)):
        c.px(sx, sy, wht[6] if sy % 2 == 1 else gls[5])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-man-chair — 48x32px (3x2, Class A)
# 대가집 응접실 자단목 교의자 2석·찻상 — Pair of carved rosewood armchairs
# flanking a small marble-topped side tea table.
# ---------------------------------------------------------------------------
def make_man_chair() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    wht = R["white"]
    cwh = R["coolwhite"]
    tel = R["teal"]
    kur = R["kuro"]

    def draw_armchair(x0: int) -> None:
        """Draw a 15px-wide 3/4 rosewood Taishiyi armchair at x0..x0+14, y=4..28."""
        # Ground contact shadow
        c.rect(x0 + 1, 26, x0 + 13, 29, kur[0])
        c.hline(x0 + 2, x0 + 12, 30, kur[1])

        # Rear legs & bottom box-stretcher rungs (y=22..26)
        c.rect(x0 + 2, 21, x0 + 3, 25, dwd[0])
        c.rect(x0 + 11, 21, x0 + 12, 25, dwd[0])
        c.hline(x0 + 2, x0 + 12, 25, dwd[2])  # rear/side stretcher

        # Backrest vertical stiles (x0+2..x0+3 and x0+11..x0+12, y=5..17)
        c.rect(x0 + 2, 5, x0 + 3, 17, dwd[0])
        c.vline(x0 + 2, 6, 16, aka[3])
        c.rect(x0 + 11, 5, x0 + 12, 17, dwd[0])
        c.vline(x0 + 11, 6, 16, aka[2])

        # Central carved rosewood back-splat (x0+5..x0+9, y=6..16) with open air gaps on either side!
        c.rect(x0 + 5, 6, x0 + 9, 16, dwd[0])
        c.rect(x0 + 6, 7, x0 + 8, 15, aka[2])
        c.vline(x0 + 6, 7, 15, aka[3])
        # Inset celadon jade & gold auspicious plaque in splat center (y=9..12)
        c.rect(x0 + 6, 9, x0 + 8, 12, org[3])
        c.px(x0 + 7, 10, tel[5])
        c.px(x0 + 7, 11, tel[4])
        c.px(x0 + 6, 9, org[5])

        # Winged official's hat crestrail (관모형 머릿장, x0..x0+14, y=4..6)
        c.hline(x0, x0 + 14, 5, dwd[0])
        c.hline(x0 + 1, x0 + 13, 4, dwd[0])
        c.hline(x0 + 2, x0 + 12, 5, aka[4])
        c.px(x0, 4, aka[4])     # upturned left wing tip
        c.px(x0 + 1, 5, aka[5])
        c.px(x0 + 14, 4, aka[3])  # upturned right wing tip
        c.px(x0 + 13, 5, aka[3])
        c.hline(x0 + 3, x0 + 11, 6, dwd[1])

        # 3/4 Seat frame & crimson silk brocade seat cushion (x0+1..x0+13, y=16..21)
        c.rect(x0 + 1, 16, x0 + 13, 21, dwd[0])
        # Crimson silk brocade cushion top plane (y=16..19)
        c.rect(x0 + 2, 16, x0 + 12, 19, red[3])
        c.hline(x0 + 3, x0 + 11, 16, red[4])
        c.px(x0 + 6, 17, org[5])  # gold brocade center knot
        c.px(x0 + 8, 18, org[4])
        c.hline(x0 + 2, x0 + 12, 19, mpl[2])
        # Rosewood front seat rail & carved apron (y=20..22)
        c.hline(x0 + 2, x0 + 12, 20, aka[4])
        c.hline(x0 + 3, x0 + 11, 21, aka[2])
        c.px(x0 + 7, 21, org[4])
        c.hline(x0 + 3, x0 + 11, 22, dwd[0])

        # Left & Right Curved Rosewood Armrests & Front Arm Posts (y=12..20)
        # Left armrest (lit)
        c.rect(x0 + 1, 12, x0 + 2, 20, dwd[0])
        c.vline(x0 + 1, 12, 19, aka[4])
        c.px(x0 + 2, 12, aka[5])
        c.px(x0, 14, dwd[0])
        c.px(x0 + 1, 14, aka[5])  # scrolled front armrest knuckle
        # Right armrest (slightly shaded)
        c.rect(x0 + 12, 12, x0 + 13, 20, dwd[0])
        c.vline(x0 + 12, 12, 19, aka[3])
        c.px(x0 + 13, 14, aka[3])
        c.px(x0 + 14, 14, dwd[0])

        # Front legs & front foot-stretcher rail (y=21..28)
        for lx, lcol in ((x0 + 1, aka[3]), (x0 + 12, aka[2])):
            c.rect(lx, 21, lx + 1, 28, dwd[0])
            c.vline(lx, 21, 27, lcol)
            c.px(lx, 27, org[3])
        # Front footrest stretcher bar at y=26
        c.rect(x0 + 2, 26, x0 + 12, 27, dwd[0])
        c.hline(x0 + 3, x0 + 11, 26, cha[5])

    # Draw left & right armchairs (x=2..16 and x=31..45)
    draw_armchair(2)
    draw_armchair(31)

    # --- Center Rosewood & Cloud-Marble Side Tea Table (찻상, x=18..29, y=9..28) ---
    c.rect(19, 26, 28, 29, kur[0])
    c.hline(20, 27, 30, kur[1])

    # Slender rosewood legs (x=18..19 and x=28..29, y=17..28) + lower shelf
    for lx, lcol in ((18, aka[3]), (28, aka[2])):
        c.rect(lx, 17, lx + 1, 28, dwd[0])
        c.vline(lx, 18, 27, lcol)
        c.px(lx, 27, org[3])

    # Lower rosewood display shelf (x=19..28, y=23..25) holding a tiny tea caddy
    c.rect(19, 23, 28, 25, dwd[0])
    c.hline(20, 27, 24, aka[3])
    c.rect(23, 21, 25, 23, dwd[0])  # small porcelain tea canister on lower shelf
    c.px(24, 22, wht[5])
    c.px(24, 21, org[4])

    # 3/4 Tabletop frame & waisted carved apron (x=18..29, y=12..19)
    c.rect(18, 12, 29, 18, dwd[0])
    # Rosewood mitered top border + inset cloud-veined white marble slab (y=13..16)
    c.frame(19, 13, 28, 16, aka[4])
    c.rect(20, 14, 27, 15, wht[6])
    c.px(21, 14, cwh[3])  # grey cloud-marble veining
    c.px(22, 15, cwh[4])
    c.px(25, 14, cwh[3])
    # Front carved apron with gold ruyi stud (y=17..19)
    c.hline(19, 28, 17, aka[3])
    c.hline(20, 27, 18, aka[2])
    c.px(23, 18, org[5])
    c.px(24, 18, org[4])
    c.hline(20, 27, 19, dwd[0])

    # Celadon Jade Teapot & Two Tiny Porcelain Teacups Atop Tea Table (y=9..15)
    # Celadon teapot (x=20..24, y=9..14)
    c.rect(21, 10, 24, 14, tel[1])
    c.rect(21, 11, 23, 13, tel[4])
    c.px(22, 11, tel[5])  # glossy celadon highlight
    c.px(22, 10, org[5])  # gold lid knob
    c.px(20, 11, tel[4])  # spout left
    c.px(24, 11, tel[2])  # handle right
    c.px(24, 12, tel[2])
    # Tiny white porcelain teacups on right side of marble top (x=26..27, y=12..14)
    c.rect(26, 12, 27, 13, tel[1])
    c.px(26, 12, wht[6])
    c.px(27, 12, tel[4])  # green tea inside cup

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-man-cab — 48x48px (3x3, Class A)
# 진귀한 옥기·서책 보관 고급 다보격 — Intricate multi-tiered hardwood curio
# cabinet displaying jade bowls and scrolls.
# ---------------------------------------------------------------------------
def make_man_cab() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    tel = R["teal"]
    fol = R["foliage"]
    red = R["red"]
    mpl = R["maple"]
    blu = R["blue"]
    wht = R["white"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadow underneath cabinet base & corner legs
    c.rect(4, 43, 43, 45, kur[0])
    c.hline(6, 41, 46, kur[1])

    # --- Main Outer Cabinet Frame & 3/4 Top Plane (x=4..43, y=3..44) ---
    # 3/4 Rosewood top plane (x=4..43, y=3..7)
    c.rect(4, 3, 43, 7, dwd[0])
    c.px(4, 3, None)
    c.px(43, 3, None)
    c.rect(5, 4, 42, 6, aka[3])
    c.hline(5, 41, 4, aka[4])
    c.hline(6, 32, 5, wod[5])  # top-left polished wood sheen
    c.hline(5, 42, 7, aka[4])  # front cornice edge highlight

    # Subtle decorative carved rosewood gallery cresting on top corners (y=2..3)
    for gx0, gx1 in ((6, 13), (34, 41)):
        c.hline(gx0, gx1, 2, dwd[0])
        for gx in range(gx0 + 1, gx1):
            c.px(gx, 3, aka[4] if gx % 2 == 0 else dwd[1])

    # --- Lower Closed Rosewood Base Cabinet & Drawers (x=4..43, y=33..44) ---
    c.rect(4, 33, 43, 42, dwd[0])
    c.hline(5, 42, 33, aka[4])  # counter ledge separating upper curio grid from lower cabinet
    c.hline(5, 42, 34, aka[2])

    # Three lower cabinet bays: Left door (6..16), Center twin drawers (18..29), Right door (31..41)
    # Left & Right double-panel doors with round brass moon-lock plates
    for dx0, dx1 in ((6, 16), (31, 41)):
        c.rect(dx0, 35, dx1, 40, aka[1])
        c.frame(dx0, 35, dx1, 40, dwd[1])
        mid_d = (dx0 + dx1) // 2
        c.vline(mid_d, 35, 40, dwd[0])  # door seam
        c.hline(dx0 + 1, dx1 - 1, 35, aka[3])
        # Round brass lock escutcheon
        c.rect(mid_d - 1, 37, mid_d + 1, 38, org[4])
        c.px(mid_d - 1, 37, org[5])
        c.px(mid_d, 38, dwd[0])

    # Center stacked rosewood drawers with brass ring pulls (x=18..29, y=35..40)
    for dy0 in (35, 38):
        c.rect(18, dy0, 29, dy0 + 2, aka[2])
        c.hline(18, 29, dy0, aka[3])
        c.hline(18, 29, dy0 + 2, dwd[0])
        c.px(23, dy0 + 1, org[5])
        c.px(24, dy0 + 1, org[4])

    # Carved base apron & sturdy corner feet (y=41..44)
    c.hline(5, 42, 41, aka[3])
    c.rect(4, 42, 7, 44, dwd[0])
    c.vline(5, 42, 43, aka[3])
    c.rect(40, 42, 43, 44, dwd[0])
    c.vline(41, 42, 43, aka[2])
    c.rect(8, 42, 39, 43, kur[0])  # recessed shadow under apron
    c.rect(22, 42, 25, 43, dwd[1])  # center bracket foot

    # --- Upper Stepped Asymmetric Duobaoge (다보격) Curio Grid (x=4..43, y=8..32) ---
    # Deep recessed dark-rosewood & silk-backed interior panel (with 3/4 side wall depth!)
    c.rect(4, 8, 43, 32, dwd[0])
    for y in range(8, 33):
        for x in range(6, 42):
            # Subtle dark silk/wood back panel texture
            c.px(x, y, dwd[2] if (x + y) % 5 != 0 else dwd[1])
        # 3/4 inner left side wall thickness visible on left edge
        c.px(6, y, dwd[3])
        c.px(7, y, dwd[2])

    # Outer left & right vertical rosewood stiles (x=4..5 and x=42..43)
    for y in range(8, 33):
        c.px(4, y, dwd[0])
        c.px(5, y, aka[3])
        c.px(42, y, aka[2])
        c.px(43, y, dwd[0])

    # Helper for crisp 2px-thick 3/4 horizontal & vertical rosewood partition shelves
    def h_shelf(x0: int, x1: int, y: int) -> None:
        c.hline(x0, x1, y, aka[4])      # lit 3/4 front-top lip
        c.hline(x0, x1, y + 1, dwd[0])  # dark underside edge
        if y + 2 <= 32:
            for sx in range(x0 + 1, x1):
                if c.buf[y + 2, sx, 3] == 255:
                    c.px(sx, y + 2, dwd[1])  # shelf cast shadow

    def v_part(x: int, y0: int, y1: int) -> None:
        c.vline(x, y0, y1, aka[3])
        c.vline(x + 1, y0, y1, dwd[0])

    # Asymmetric interlocking Duobaoge shelf partitions creating 6 distinct treasure niches:
    # 1) Top-left tall niche: x=6..16, y=8..20
    # 2) Bottom-left niche:   x=6..16, y=22..32
    # 3) Top-center niche:    x=18..30, y=8..15
    # 4) Grand center niche:  x=18..30, y=17..32
    # 5) Top-right niche:     x=32..41, y=8..18
    # 6) Bottom-right niche:  x=32..41, y=20..32
    v_part(16, 8, 32)
    v_part(30, 8, 32)
    h_shelf(5, 16, 20)
    h_shelf(17, 30, 15)
    h_shelf(31, 42, 18)

    # Mini fretwork corner spandrels inside the grand center niche (x=18..29, y=17..19)
    c.px(18, 17, aka[3])
    c.px(19, 17, org[3])
    c.px(18, 18, org[3])
    c.px(29, 17, aka[3])
    c.px(28, 17, org[3])
    c.px(29, 18, org[3])

    # --- 6 Curated Wuxia Noble Curios & Jade/Scroll Treasures ---
    # Niche 1 (Top-Left, x=7..15, y=9..19): Tall Celadon Jade Vase with Red Coral Branch
    c.hline(9, 12, 19, cha[4])  # tiny wooden stand
    c.rect(9, 14, 12, 18, tel[2])
    c.rect(9, 15, 11, 17, tel[4])
    c.px(10, 15, tel[5])        # jade belly sheen
    c.vline(10, 12, 13, tel[4])
    c.hline(9, 11, 12, tel[5])  # flared vase lip
    # Red coral sprig emerging from vase mouth (y=9..11)
    c.px(11, 11, red[3])
    c.px(12, 10, red[4])
    c.px(13, 9, red[4])
    c.px(10, 10, red[4])
    c.px(9, 9, red[5])

    # Niche 2 (Bottom-Left, x=7..15, y=23..32): Porcelain Brush Pot & Rolled Martial Scrolls
    # Blue-and-white cylindrical scroll pot (x=8..12, y=27..32)
    c.rect(8, 27, 12, 32, blu[2])
    c.rect(9, 27, 11, 31, wht[5])
    c.px(10, 29, blu[4])
    c.px(9, 28, wht[6])
    # Three rolled silk/paper scrolls sticking diagonally out of pot (y=23..27)
    c.vline(8, 24, 26, crm[5])
    c.px(8, 24, cha[6])  # wooden scroll roller tip
    c.px(8, 25, red[3])  # red silk ribbon tie
    c.vline(10, 23, 26, crm[6])
    c.px(10, 23, org[5])
    c.px(10, 25, red[4])
    c.vline(12, 24, 26, cha[7])
    c.px(12, 24, red[3])
    # Flat jade seal box beside scroll pot (x=13..15, y=30..32)
    c.rect(13, 30, 15, 32, red[2])
    c.hline(13, 15, 30, red[4])
    c.px(14, 30, org[5])

    # Niche 3 (Top-Center, x=19..29, y=9..14): Stacked Silk-Bound Secret Manuals (서책)
    # Bottom indigo tome (x=19..26, y=13..14)
    c.rect(19, 13, 26, 14, blu[2])
    c.hline(20, 25, 14, crm[5])  # white paper page fore-edge
    c.hline(19, 25, 13, blu[4])
    # Middle crimson manual (x=20..26, y=11..12)
    c.rect(20, 11, 26, 12, mpl[2])
    c.hline(21, 25, 12, crm[6])
    c.hline(20, 25, 11, red[3])
    # Top thinner jade-green tome (x=20..25, y=10) + leaning small gold tablet on right (x=27..28)
    c.hline(20, 25, 10, tel[4])
    c.px(22, 10, org[5])
    c.rect(27, 11, 28, 14, org[4])
    c.px(27, 11, org[5])

    # Niche 4 (Grand Center Niche, x=18..29, y=18..32): Carved Emerald Bi-Jade Disc & Jade Bowl
    # Left item in center niche: Circular carved Emerald Bi-Jade Disc (옥벽) on rosewood stand (x=19..24, y=22..32)
    c.hline(20, 23, 32, aka[3])  # carved stand
    c.vline(21, 30, 31, dwd[1])
    c.vline(22, 30, 31, aka[3])
    c.ellipse(21.5, 26.5, 2.8, 3.0, fol[2])
    c.ellipse(21.5, 26.5, 2.1, 2.2, tel[4])
    c.px(20, 25, tel[5])  # luminous jade highlight
    c.px(21, 24, fol[6])
    c.rect(21, 26, 22, 27, dwd[2])  # authentic central hole of Bi-disc showing dark cabinet back!

    # Right item in center niche: Mutton-Fat / Pale Celadon Jade Bowl on Stand (x=25..29, y=27..32)
    c.hline(26, 28, 32, aka[3])
    c.rect(25, 28, 29, 31, tel[3])
    c.hline(25, 29, 28, wht[6])  # gleaming jade-white bowl rim
    c.hline(26, 28, 29, tel[5])

    # Niche 5 (Top-Right, x=33..40, y=9..17): Gilded Bronze Tripod Incense Censer (향로)
    c.px(35, 17, cha[4])  # left tripod leg
    c.px(38, 17, cha[3])  # right tripod leg
    c.rect(34, 13, 39, 16, cha[4])
    c.hline(35, 38, 14, org[4])
    c.px(35, 14, org[5])  # polished bronze highlight
    c.px(33, 13, org[4])  # left ear handle
    c.px(40, 13, org[3])  # right ear handle
    c.hline(35, 38, 12, cha[5])  # pierced lid
    c.px(36, 11, org[5])         # gold lid finial
    c.px(37, 9, crm[4])          # faint wisp of incense
    c.px(36, 10, crm[5])

    # Niche 6 (Bottom-Right, x=33..40, y=21..32): Blue-and-White Double-Gourd Porcelain Elixir Bottle
    c.hline(35, 38, 32, aka[3])
    # Lower gourd bulb (x=34..39, y=27..31)
    c.ellipse(36.5, 29.2, 2.7, 2.2, blu[2])
    c.ellipse(36.5, 29.0, 2.0, 1.6, wht[5])
    c.px(36, 28, wht[6])
    c.px(37, 29, blu[4])  # cobalt dragon/cloud brushstroke
    c.px(35, 30, blu[3])
    # Waisted tie with red silk cord (y=26)
    c.hline(35, 38, 26, red[3])
    c.px(39, 27, red[4])
    # Upper gourd bulb & stopper (x=35..38, y=22..25)
    c.rect(35, 23, 38, 25, wht[5])
    c.px(35, 23, wht[6])
    c.px(37, 24, blu[4])
    c.hline(36, 37, 22, org[5])  # gold/cork stopper

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-man-tile — 48x32px (3x2, Class C, decal)
# 세가 정원 백자갈·청석 모자이크(바닥) — Walkable ornate courtyard pebble
# mosaic patterned with traditional auspicious clouds.
# ---------------------------------------------------------------------------
def make_man_tile() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    rft = R["rooftile"]
    wht = R["white"]
    crm = R["cream"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    mos = R["moss"]

    # Class C flat ground decal: zero drop shadow, zero vertical front wall, flush cut-stone curb!
    # Outer chamfered rectangle footprint (x=1..46, y=1..30)
    c.rect(1, 1, 46, 30, stn[0])
    for cx_c, cy_c in ((1, 1), (46, 1), (1, 30), (46, 30)):
        c.px(cx_c, cy_c, None)

    # --- Flush Cut Blue-Grey Granite Border Curb (2..45, 2..29, thickness 3px) ---
    for y in range(2, 30):
        for x in range(2, 46):
            if 5 <= x <= 42 and 5 <= y <= 26:
                continue
            # Mitered stone border slabs with mortar joints & top-left planar lighting
            is_top_left = (y <= 4 and x < 38) or (x <= 4 and y < 24)
            col = stn[4] if is_top_left else flg[3]
            if y == 2 or x == 2:
                col = stn[5]  # crisp flush stone highlight
            elif y == 29 or x == 45:
                col = stn[2]
            # Ashlar stone block joints around curb perimeter
            if (y in (2, 3, 4, 27, 28, 29) and x in (12, 24, 35)) or (
                x in (2, 3, 4, 43, 44, 45) and y in (10, 21)
            ):
                col = stn[1]
            c.px(x, y, col)

    # Corner carved lotus/square granite keystones (2..5 x 2..5 at all 4 corners)
    for kx0, ky0 in ((2, 2), (42, 2), (2, 26), (42, 26)):
        c.frame(kx0, ky0, kx0 + 3, ky0 + 3, stn[1])
        c.rect(kx0 + 1, ky0 + 1, kx0 + 2, ky0 + 2, stn[5])
        c.px(kx0 + 1, ky0 + 1, wht[5])

    # Tiny moss flecks tucked into two mortar seams for organic garden realism
    c.px(12, 3, mos[3])
    c.px(35, 28, mos[2])

    # Inner dark-slate border groove framing the pebble bed (x=5..42, y=5..26)
    c.frame(5, 5, 42, 26, kaw[0])

    # --- Interior River-Pebble Mosaic Bed (x=6..41, y=6..25) ---
    # 1) Tightly packed dark blue-grey river pebble matrix (each pebble 2px wide, brick-staggered rows)
    for y in range(6, 26):
        stagger = (y % 2)
        for x in range(6, 42):
            phase = (x + stagger) % 3
            if phase == 0:
                col = kaw[3] if (x + y * 3) % 5 != 0 else rft[3]  # lit left pebble dome
            elif phase == 1:
                col = kaw[2]
            else:
                col = kaw[0] if (x + y) % 2 == 0 else stn[0]      # mortar crevice between pebbles
            c.px(x, y, col)

    # Helper to inlay white-quartz / jade / ochre-gold river pebbles while preserving pebble grain!
    def pebble_tone(x: int, y: int, ramp: list[RGBA], hi: int, mid: int, lo: int) -> RGBA:
        phase = (x + (y % 2)) % 3
        if phase == 0:
            return ramp[hi]
        if phase == 1:
            return ramp[mid]
        return ramp[lo]

    # 2) Outer white-quartz pebble border frame + Greek-key / fret corners inside mosaic (x=7..40, y=7..24)
    for x in range(7, 41):
        c.px(x, 7, pebble_tone(x, 7, wht, 6, 4, 2))
        c.px(x, 24, pebble_tone(x, 24, wht, 5, 4, 1))
    for y in range(7, 25):
        c.px(7, y, pebble_tone(7, y, wht, 6, 4, 2))
        c.px(40, y, pebble_tone(40, y, wht, 5, 4, 1))

    # Four corner auspicious fretwork / cloud curls in white & celadon pebbles
    for sx, cx0 in ((1, 8), (-1, 39)):
        for sy, cy0 in ((1, 8), (-1, 23)):
            for dx, dy in ((1, 1), (2, 1), (3, 1), (1, 2), (1, 3), (3, 2)):
                px_f = cx0 + sx * dx
                py_f = cy0 + sy * dy
                c.px(px_f, py_f, pebble_tone(px_f, py_f, crm, 6, 4, 2))
            c.px(cx0 + sx * 2, cy0 + sy * 2, tel[4])

    # 3) Central Auspicious Lotus-Cloud Medallion (cx=23.5, cy=15.5)
    cx_m, cy_m = 23.5, 15.5
    for y in range(8, 24):
        for x in range(14, 34):
            d = math.hypot((x - cx_m) / 7.2, (y - cy_m) / 6.2)
            angle = math.atan2(y - cy_m, x - cx_m)
            petals = 0.12 * math.cos(8.0 * angle)
            if 0.80 + petals <= d <= 1.03 + petals:
                # Scalloped 8-lobed white quartz outer medallion ring
                c.px(x, y, pebble_tone(x, y, wht, 6, 5, 2))
            elif 0.45 <= d <= 0.65:
                # Celadon jade inner ring
                c.px(x, y, pebble_tone(x, y, tel, 5, 4, 2))
            elif d < 0.30:
                # Golden-ochre auspicious flower core
                c.px(x, y, org[5] if (x + y) % 2 == 0 else cha[6])

    # 4) Left & Right Symmetric Flowing Auspicious Cloud Volutes (祥雲/운문) flanking medallion
    cloud_offsets = [
        # Main S-cloud scroll body & double spiral heads
        (9, 0, True), (10, -1, True), (11, -2, True), (12, -2, True), (13, -1, True),
        (13, 0, True), (12, 1, True), (11, 1, False),
        (9, 1, True), (10, 2, True), (11, 3, True), (12, 3, True), (13, 2, False),
        (8, -2, True), (9, -3, True), (10, -3, False),
        (8, 2, True), (9, 3, True),
    ]
    for dx_c, dy_c, is_white in cloud_offsets:
        for sign in (-1, 1):
            px_c = int(round(cx_m + sign * dx_c))
            py_c = int(round(cy_m + dy_c))
            if is_white:
                c.px(px_c, py_c, pebble_tone(px_c, py_c, wht, 6, 5, 3))
            else:
                c.px(px_c, py_c, tel[4])

    # Cardinal ochre-gold pebble accent dots linking medallion to outer border
    for gx, gy in ((23, 8), (24, 8), (23, 23), (24, 23), (15, 15), (15, 16), (32, 15), (32, 16)):
        c.px(gx, gy, cha[7] if (gx + gy) % 2 == 0 else org[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-man-tbl", 4, 3, "Class A", make_man_tbl),
    ("mu-w03-man-wed", 3, 3, "Class A", make_man_wed),
    ("mu-w03-man-gate", 4, 3, "Class A", make_man_gate),
    ("mu-w03-man-crane", 2, 3, "Class A", make_man_crane),
    ("mu-w03-man-bons", 2, 3, "Class A", make_man_bons),
    ("mu-w03-man-lamp", 2, 3, "Class A", make_man_lamp),
    ("mu-w03-man-fnt", 3, 3, "Class A", make_man_fnt),
    ("mu-w03-man-chair", 3, 2, "Class A", make_man_chair),
    ("mu-w03-man-cab", 3, 3, "Class A", make_man_cab),
    ("mu-w03-man-tile", 3, 2, "Class C (decal)", make_man_tile),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b10 Noble Estate Banquet, Bridal & Garden (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
