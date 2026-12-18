#!/usr/bin/env python3
"""
Blank-slate 1-Pass Carbon Medium pixel-art generator for Batch c06_b06:
레스토랑 홀·파인다이닝·뷔페 10종 (Modern Objects 2,000 - c06_dining_bar)

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha 0 or 255 only (av=0)
- Pure black #000000 = 0px
- Material-colored dark outlines, top-left warm lighting, bottom-right opaque ground shadow
- Form-Class Physical-Depth 3/4 orthographic projection (NO trapezoid, NO iso side wall)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


R: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_rgba(c) for c in v] for k, v in PAL_DATA.items()
}


class Canvas:
    def __init__(self, tiles_w: int, tiles_h: int) -> None:
        self.w = tiles_w * 16
        self.h = tiles_h * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


def draw_side_chair_left(c: Canvas, x0: int, y0: int) -> None:
    """3/4 fine-dining walnut & burgundy-velvet chair tucked on left facing right."""
    dw = R["darkwood"]
    wd = R["wood"]
    mp = R["maple"]
    # Ground shadow under chair
    c.rect(x0 + 1, y0 + 17, x0 + 5, y0 + 18, R["kuro"][1])
    # Chair backrest (left vertical post + velvet pad)
    c.rect(x0, y0, x0 + 2, y0 + 11, dw[1])
    c.vline(x0 + 1, y0 + 1, y0 + 9, wd[4])
    c.set(x0 + 1, y0, wd[5])
    # Burgundy velvet back insert
    c.vline(x0 + 2, y0 + 2, y0 + 8, mp[3])
    c.set(x0 + 2, y0 + 2, mp[4])
    # Seat cushion (3/4 top 3px + 1px front edge)
    c.rect(x0 + 1, y0 + 9, x0 + 5, y0 + 11, mp[3])
    c.hline(x0 + 1, x0 + 4, y0 + 9, mp[4])
    c.hline(x0 + 1, x0 + 5, y0 + 12, dw[2])
    # Legs (back leg higher, front legs down to y0+17)
    c.vline(x0 + 1, y0 + 13, y0 + 17, dw[1])
    c.vline(x0 + 4, y0 + 13, y0 + 17, dw[2])
    c.set(x0 + 4, y0 + 13, wd[3])


def draw_side_chair_right(c: Canvas, x0: int, y0: int) -> None:
    """3/4 fine-dining walnut & burgundy-velvet chair tucked on right facing left."""
    dw = R["darkwood"]
    wd = R["wood"]
    mp = R["maple"]
    c.rect(x0, y0 + 17, x0 + 5, y0 + 18, R["kuro"][1])
    # Seat cushion
    c.rect(x0, y0 + 9, x0 + 4, y0 + 11, mp[2])
    c.hline(x0, x0 + 3, y0 + 9, mp[3])
    c.hline(x0, x0 + 4, y0 + 12, dw[1])
    # Chair backrest on right
    c.rect(x0 + 3, y0, x0 + 5, y0 + 11, dw[0])
    c.vline(x0 + 4, y0 + 1, y0 + 9, wd[3])
    c.set(x0 + 4, y0, wd[4])
    c.vline(x0 + 3, y0 + 2, y0 + 8, mp[2])
    # Front legs
    c.vline(x0 + 1, y0 + 13, y0 + 17, dw[2])
    c.vline(x0 + 4, y0 + 13, y0 + 17, dw[0])


# ---------------------------------------------------------------------------
# 1. mo2k-c06-finedining-tbl-2 (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def gen_finedining_tbl_2() -> Path:
    c = Canvas(2, 2)
    wh = R["white"]
    cr = R["cream"]
    st = R["steel"]
    gl = R["glass"]
    rd = R["red"]
    yl = R["yellow"]
    fo = R["foliage"]
    mp = R["maple"]
    kr = R["kuro"]

    # Ground shadow (bottom-right offset)
    c.rect(7, 28, 28, 30, kr[1])
    c.hline(8, 27, 30, kr[0])

    # Flanking fine-dining walnut & velvet chairs
    draw_side_chair_left(c, 1, 9)
    draw_side_chair_right(c, 25, 9)

    # Central Class A Table Body (x=6..25, y=6..28)
    # Burgundy under-cloth peeking at bottom corners
    c.rect(6, 25, 25, 28, mp[1])
    c.hline(7, 24, 27, mp[2])

    # Outer linen outline (material-matched cool slate-linen dark white[0], never pure black)
    c.box_outline(6, 6, 25, 28, wh[0])

    # Deep 3/4 Rectangular Tabletop (y=7..15 -> 9px interior + borders = 10px top!)
    c.rect(7, 7, 24, 14, wh[6])
    # Subtle damask satin border stitch inside tabletop
    c.hline(8, 23, 7, wh[5])
    c.vline(24, 7, 14, wh[5])
    # Crisp 1px front table edge (y=15) + 1px overhang crease shadow (y=16)
    c.hline(7, 22, 15, wh[6])
    c.hline(23, 24, 15, wh[4])
    c.hline(7, 24, 16, wh[1])

    # Floor-length pleated white linen skirt (y=17..27)
    for x in range(7, 25):
        # Vertical pleat rhythm, brighter on left, deeper on right
        rel = x - 7
        if rel % 4 == 0:
            col = wh[5] if x < 18 else wh[4]
        elif rel % 4 == 1:
            col = wh[6] if x < 15 else wh[5]
        elif rel % 4 == 2:
            col = wh[3] if x < 18 else wh[2]
        else:
            col = wh[4] if x < 18 else wh[3]
        c.vline(x, 17, 26, col)

    # Scalloped upper valance overlay fold at y=20..21
    for x in range(7, 25):
        wy = 20 if ((x - 7) // 3) % 2 == 0 else 21
        c.set(x, wy, wh[2])
        c.set(x, wy - 1, wh[5])
    # Linen bottom hem with corner drape reveal
    c.hline(7, 24, 27, wh[1])
    c.set(7, 27, mp[2])
    c.set(24, 27, mp[1])

    # Place settings on tabletop:
    # Left charger plate (x=8..11, y=10..13)
    c.rect(8, 10, 11, 13, wh[3])
    c.hline(8, 11, 13, wh[2])
    c.rect(9, 10, 10, 12, cr[6])
    c.set(8, 9, mp[3])  # folded crimson napkin
    c.set(9, 9, mp[4])
    c.vline(7, 10, 12, st[4])   # silver fork
    c.set(7, 10, st[6])
    c.vline(12, 10, 12, st[5])  # silver knife

    # Right charger plate (x=20..23, y=10..13)
    c.rect(20, 10, 23, 13, wh[3])
    c.hline(20, 23, 13, wh[2])
    c.rect(21, 10, 22, 12, cr[6])
    c.set(22, 9, mp[3])
    c.set(23, 9, mp[2])
    c.vline(19, 10, 12, st[5])
    c.vline(24, 10, 12, st[3])

    # Two crystal red-wine glasses (upper left & upper right of plates)
    # Left wine glass (x=10..11, y=5..9)
    c.rect(10, 5, 11, 6, gl[6])
    c.set(10, 6, rd[3])
    c.set(11, 6, rd[2])
    c.set(10, 7, gl[4])
    c.set(10, 8, gl[5])
    # Right wine glass (x=20..21, y=5..9)
    c.rect(20, 5, 21, 6, gl[6])
    c.set(20, 6, rd[3])
    c.set(21, 6, rd[2])
    c.set(21, 7, gl[4])
    c.set(21, 8, gl[5])

    # Centerpiece: Glowing candle (x=14, y=5..11) + Silver bud vase with single rose (x=16..18)
    c.set(14, 11, yl[3])       # brass candle holder
    c.set(13, 11, yl[2])
    c.vline(14, 7, 10, cr[6])  # ivory taper candle
    c.set(14, 5, yl[5])        # bright flame tip
    c.set(14, 6, R["orange"][4])

    # Silver bud vase & single crimson rose
    c.vline(17, 10, 12, st[5])
    c.set(16, 11, st[6])
    c.set(17, 12, st[3])
    c.vline(17, 7, 9, fo[3])   # green stem
    c.set(18, 8, fo[5])        # rose leaf
    c.rect(16, 5, 17, 6, rd[3])  # rose bloom
    c.set(16, 5, rd[4])
    c.set(17, 6, rd[1])

    return c.save("mo2k-c06-finedining-tbl-2")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-finedining-tbl-4 (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def gen_finedining_tbl_4() -> Path:
    c = Canvas(3, 2)
    wh = R["white"]
    cr = R["cream"]
    st = R["steel"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    fo = R["foliage"]
    mp = R["maple"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]

    # Ground shadow
    c.rect(7, 29, 43, 30, kr[1])
    c.hline(8, 42, 30, kr[0])

    # Two rear chair crests peeking behind the 3/4 tabletop (y=1..5)
    for cx in (12, 29):
        c.rect(cx, 1, cx + 6, 5, dw[1])
        c.hline(cx + 1, cx + 5, 1, wd[4])
        c.rect(cx + 1, 2, cx + 5, 5, mp[2])
        c.hline(cx + 1, cx + 4, 2, mp[3])

    # Two side chairs tucked at left and right
    draw_side_chair_left(c, 1, 10)
    draw_side_chair_right(c, 41, 10)

    # Grand 4-seat Rectangular Table Body (x=6..41, y=6..29, Class A)
    c.rect(6, 26, 41, 29, mp[1])
    c.box_outline(6, 6, 41, 29, wh[0])

    # 11px deep 3/4 Rectangular Tabletop (y=7..16)
    c.rect(7, 7, 40, 15, wh[6])
    c.hline(7, 40, 7, wh[5])
    c.vline(40, 7, 15, wh[4])
    # Cream-gold table runner across center (y=10..12)
    c.rect(8, 10, 39, 12, cr[6])
    c.hline(8, 39, 12, cr[4])

    # Front lip (y=16) & eave crease (y=17)
    c.hline(7, 36, 16, wh[6])
    c.hline(37, 40, 16, wh[4])
    c.hline(7, 40, 17, wh[1])

    # Floor-length pleated skirt (y=18..28)
    for x in range(7, 41):
        rel = x - 7
        m = rel % 5
        if m in (0, 1):
            col = wh[6] if x < 24 else wh[5]
        elif m == 2:
            col = wh[4] if x < 28 else wh[3]
        elif m == 3:
            col = wh[2] if x < 28 else wh[1]
        else:
            col = wh[4]
        c.vline(x, 18, 27, col)

    # Box-pleated upper overhang valance (y=21..22)
    for x in range(7, 41):
        step = ((x - 7) // 4) % 2
        vy = 21 if step == 0 else 22
        c.set(x, vy, wh[1] if x > 28 else wh[2])
        c.set(x, vy - 1, wh[5])

    c.hline(7, 40, 28, wh[1])

    # 4 Fine-dining Place Settings (2 back, 2 front)
    plate_coords = [(10, 7), (34, 7), (10, 13), (34, 13)]
    for px0, py0 in plate_coords:
        c.rect(px0, py0, px0 + 3, py0 + 2, wh[3])
        c.hline(px0, px0 + 3, py0 + 2, wh[2])
        c.rect(px0 + 1, py0, px0 + 2, py0 + 1, cr[6])
        c.vline(px0 - 1, py0, py0 + 2, st[4])  # silver fork
        c.vline(px0 + 4, py0, py0 + 2, st[5])  # silver knife
        c.set(px0 + 1, py0 + 1, mp[3])         # tiny folded napkin accent

    # 4 Champagne flutes
    for fx, fy in ((15, 5), (32, 5), (15, 11), (32, 11)):
        c.vline(fx, fy, fy + 2, gl[6])
        c.set(fx, fy + 1, yl[5])  # golden bubbly
        c.set(fx, fy + 3, gl[4])

    # Centerpiece 1: Woven Bread Basket (x=18..22, y=9..13)
    c.rect(18, 10, 22, 13, cd[2])
    c.rect(19, 10, 21, 12, cd[4])
    c.set(18, 10, wh[6])  # linen basket liner corner
    c.set(22, 10, wh[5])
    # Golden brioche rolls & baguette tip
    c.rect(19, 9, 20, 11, og[4])
    c.set(19, 9, yl[4])
    c.rect(21, 9, 22, 10, og[5])

    # Centerpiece 2: Twin Brass Taper Candelabra (x=23..26, y=3..12)
    c.hline(23, 26, 12, yl[2])
    c.vline(24, 8, 11, yl[3])
    c.hline(23, 26, 8, yl[4])
    # Two ivory taper candles
    c.vline(23, 5, 7, cr[6])
    c.vline(26, 5, 7, cr[5])
    c.set(23, 3, yl[5])
    c.set(23, 4, og[4])
    c.set(26, 3, yl[5])
    c.set(26, 4, og[4])

    # Centerpiece 3: Silver Champagne Bucket on table (x=28..31, y=6..12)
    c.rect(28, 8, 31, 12, st[2])
    c.vline(29, 8, 12, st[6])
    c.vline(30, 8, 12, st[4])
    c.hline(28, 31, 8, R["coolwhite"][5])  # ice rim
    # Tilted green champagne bottle with gold foil neck
    c.rect(29, 6, 30, 8, fo[2])
    c.set(30, 5, yl[4])
    c.set(30, 4, yl[5])

    return c.save("mo2k-c06-finedining-tbl-4")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-buffet-chafing-2 (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def gen_buffet_chafing_2() -> Path:
    c = Canvas(3, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    br = R["brick"]
    fo = R["foliage"]
    kr = R["kuro"]

    # Ground shadow
    c.rect(4, 29, 46, 30, kr[1])
    c.hline(5, 45, 30, kr[0])

    # Luxury Marble Buffet Counter (x=2..45, y=8..29, Class A)
    # Counter top outline (cool slate)
    c.box_outline(2, 8, 45, 17, cw[0])
    # Deep 3/4 Carrara White Marble Slab (y=9..16 -> 10px total top!)
    c.rect(3, 9, 44, 16, wh[6])
    c.hline(3, 44, 9, cw[5])
    c.vline(44, 9, 16, cw[4])
    # Subtle Carrara marble veins
    veins = [
        (5, 11), (6, 12), (7, 12), (8, 13),
        (21, 14), (22, 15), (23, 15),
        (41, 10), (42, 11), (43, 11),
    ]
    for vx, vy in veins:
        c.set(vx, vy, cw[3])

    # Crisp 1px marble front bullnose edge (y=17) + 1px overhang shadow (y=18)
    c.hline(3, 38, 17, wh[5])
    c.hline(39, 44, 17, cw[3])
    c.hline(3, 44, 18, dw[0])

    # Dark Walnut & Brass Front Facade (x=3..44, y=19..29)
    c.rect(3, 19, 44, 29, dw[1])
    c.box_outline(3, 19, 44, 29, dw[0])
    # Three architectural recessed walnut panels with antique brass frames
    for px0, px1 in ((5, 16), (18, 29), (31, 42)):
        c.box_outline(px0, 20, px1, 26, yl[2])
        c.hline(px0, px1, 20, yl[3])
        c.rect(px0 + 1, 21, px1 - 1, 25, dw[3])
        c.hline(px0 + 1, px1 - 1, 21, dw[2])
        c.hline(px0 + 1, px1 - 1, 25, wd[3])
    # Dark stone kick-plinth (y=28..29)
    c.rect(3, 28, 44, 29, kr[1])
    c.hline(3, 44, 29, kr[0])

    # Two Gleaming Stainless Roll-Top Chafing Dishes: Left (x=5..22), Right (x=25..42)
    for idx, cx0 in enumerate((5, 25)):
        cx1 = cx0 + 17
        # Chafing stand legs & sterno burner housing (y=13..15)
        c.vline(cx0 + 1, 13, 15, st[2])
        c.vline(cx1 - 1, 13, 15, st[1])
        c.hline(cx0 + 2, cx1 - 2, 15, cw[2])  # shadow on marble
        # Twin sterno burners underneath
        for bx in (cx0 + 5, cx0 + 11):
            c.rect(bx, 14, bx + 1, 15, st[3])
            c.set(bx, 14, R["glass"][5])
            c.set(bx + 1, 14, og[4])

        # Rolled-back half-cylinder stainless dome hood (y=2..8) with rounded top corners
        c.hline(cx0 + 2, cx1 - 2, 2, st[1])
        c.vline(cx0 + 1, 3, 8, st[1])
        c.vline(cx1 - 1, 3, 8, st[1])
        c.hline(cx0 + 1, cx1 - 1, 8, st[1])
        c.hline(cx0 + 2, cx1 - 2, 3, st[4])
        c.hline(cx0 + 2, cx1 - 2, 4, cw[5])  # bright specular reflection band
        c.hline(cx0 + 2, cx1 - 2, 5, st[6])
        c.hline(cx0 + 2, cx1 - 2, 6, st[4])
        c.hline(cx0 + 2, cx1 - 2, 7, st[2])
        # Brass side trunnion knobs & front roll-handle bar
        c.vline(cx0, 5, 7, yl[3])
        c.vline(cx1, 5, 7, yl[2])
        c.hline(cx0 + 4, cx1 - 4, 7, yl[4])
        c.set(cx0 + 4, 7, yl[3])
        c.set(cx1 - 4, 7, yl[3])

        # Open 3/4 Rectangular Gastronorm Food Pan (y=8..13)
        c.box_outline(cx0 + 1, 8, cx1 - 1, 13, st[1])
        c.hline(cx0 + 1, cx1 - 1, 8, st[5])
        c.hline(cx0 + 1, cx1 - 1, 13, st[5])
        c.hline(cx0 + 1, cx1 - 1, 14, st[2])  # front stainless pan skirt

        # Food inside!
        if idx == 0:
            # Left Dish: Creamy golden penne pasta with tomato marinara & basil
            c.rect(cx0 + 2, 9, cx1 - 2, 12, yl[4])
            for fx in range(cx0 + 2, cx1 - 1, 2):
                c.set(fx, 9, yl[5])
                c.set(fx + 1 if fx + 1 <= cx1 - 2 else fx, 11, og[4])
            # Rich red marinara ribbons & fresh basil leaves
            c.rect(cx0 + 4, 10, cx0 + 7, 11, rd[3])
            c.rect(cx0 + 10, 9, cx0 + 13, 11, rd[2])
            c.set(cx0 + 11, 10, rd[4])
            c.set(cx0 + 6, 10, fo[5])
            c.set(cx0 + 12, 11, fo[4])
            c.set(cx0 + 8, 11, wh[6])  # shaved parmesan
        else:
            # Right Dish: Herb-crusted carved roast beef medallions, jus & glazed carrots
            c.rect(cx0 + 2, 9, cx1 - 2, 12, dw[3])  # rich dark roast jus
            # Sliced roast beef medallions overlapping
            for rx in (cx0 + 3, cx0 + 6, cx0 + 9):
                c.rect(rx, 9, rx + 2, 12, br[3])
                c.vline(rx + 1, 10, 11, rd[4])  # medium-rare rosy center
                c.set(rx, 9, wd[5])             # seared crust highlight
            # Glazed baby carrots & green beans on right side of pan
            c.rect(cx0 + 12, 9, cx0 + 14, 10, og[4])
            c.set(cx0 + 13, 9, og[5])
            c.rect(cx0 + 12, 11, cx0 + 14, 12, fo[4])
            c.set(cx0 + 13, 11, fo[5])

        # Silver serving tongs resting on front rim
        c.hline(cx0 + 6, cx0 + 9, 15, st[6])
        c.set(cx0 + 5, 15, st[4])

    return c.save("mo2k-c06-buffet-chafing-2")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-salad-bar-island (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def gen_salad_bar_island() -> Path:
    c = Canvas(4, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    st = R["steel"]
    gl = R["glass"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fo = R["foliage"]
    gr = R["green"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    mp = R["maple"]
    pk = R["pink"]
    kr = R["kuro"]

    # Ground shadow
    c.rect(4, 29, 62, 30, kr[1])
    c.hline(5, 61, 30, kr[0])

    # Main Island Counter Body (x=2..61, y=9..29, Class A)
    # 10px deep 3/4 Stone & Chilled-Well Countertop (y=9..18)
    c.box_outline(2, 9, 61, 17, R["stone"][1])
    c.rect(3, 10, 60, 16, cr[5])
    c.hline(3, 60, 10, cr[6])
    # Front stone counter edge (y=17)
    c.hline(3, 52, 17, cr[4])
    c.hline(53, 60, 17, cr[2])

    # Fluted Warm Oak-Slat & Dark-Slate Island Base (x=3..60, y=18..29)
    c.rect(3, 18, 60, 29, dw[0])
    # Vertical oak slats (y=20..27)
    for x in range(4, 60):
        m = (x - 4) % 3
        if m == 0:
            col = cd[5] if x < 42 else cd[4]
        elif m == 1:
            col = wd[4] if x < 42 else wd[3]
        else:
            col = dw[1]
        c.vline(x, 20, 27, col)
    # Under-counter shadow band (y=19..20)
    c.hline(4, 59, 20, dw[2])
    # Front stainless customer tray-slide rail (x=4..59, y=18..19)
    c.hline(4, 59, 18, st[6])
    c.hline(4, 59, 19, st[3])
    for bx in (8, 24, 39, 55):
        c.vline(bx, 18, 20, st[2])
    # Slate kick-plinth (y=28..29)
    c.rect(3, 28, 60, 29, kr[1])
    c.hline(3, 60, 29, kr[0])

    # Chilled Crushed-Ice Well (x=5..58, y=10..16)
    c.box_outline(5, 10, 58, 16, st[2])
    c.rect(6, 11, 57, 15, gl[6])
    for ix in range(6, 58, 2):
        c.set(ix, 11 + (ix % 3), cw[5])

    # Left section (x=6..11): Two stacks of crisp white ceramic salad bowls
    for bx in (6, 9):
        c.rect(bx, 10, bx + 2, 15, wh[3])
        c.rect(bx, 10, bx + 2, 12, wh[6])
        c.set(bx + 1, 11, wh[4])
        c.hline(bx, bx + 2, 14, wh[5])

    # Center 5 Gastronorm Salad Pans bursting with fresh produce (x=13..47)
    pans = [
        (13, 19, "greens"),
        (20, 26, "tomato"),
        (27, 33, "corn"),
        (34, 40, "cuke_beet"),
        (41, 47, "carrot_egg"),
    ]
    for x0, x1, kind in pans:
        c.vline(x0, 10, 16, st[4])
        c.vline(x1, 10, 16, st[3])
        if kind == "greens":
            c.rect(x0 + 1, 11, x1 - 1, 15, fo[4])
            for gx, gy, gc in (
                (x0 + 1, 11, fo[6]), (x0 + 3, 11, gr[4]), (x0 + 4, 12, fo[5]),
                (x0 + 2, 13, fo[3]), (x0 + 5, 13, gr[5]), (x0 + 1, 14, fo[5]),
                (x0 + 3, 14, fo[2]), (x0 + 4, 15, fo[6]),
            ):
                c.set(gx, gy, gc)
        elif kind == "tomato":
            c.rect(x0 + 1, 11, x1 - 1, 15, rd[2])
            for tx, ty, tc in (
                (x0 + 1, 11, rd[4]), (x0 + 2, 12, wh[6]), (x0 + 4, 11, rd[5]),
                (x0 + 5, 12, rd[3]), (x0 + 1, 14, wh[6]), (x0 + 3, 13, rd[4]),
                (x0 + 4, 14, wh[5]), (x0 + 2, 15, rd[5]),
            ):
                c.set(tx, ty, tc)
        elif kind == "corn":
            c.rect(x0 + 1, 11, x1 - 1, 15, yl[4])
            for cx_, cy_, cc in (
                (x0 + 1, 11, yl[5]), (x0 + 3, 12, og[4]), (x0 + 5, 11, yl[5]),
                (x0 + 2, 13, yl[3]), (x0 + 4, 14, yl[5]), (x0 + 1, 15, og[4]),
                (x0 + 5, 14, yl[3]),
            ):
                c.set(cx_, cy_, cc)
        elif kind == "cuke_beet":
            c.rect(x0 + 1, 11, x0 + 3, 15, gr[3])
            c.set(x0 + 2, 12, gr[5])
            c.set(x0 + 1, 14, gr[5])
            c.rect(x0 + 4, 11, x1 - 1, 15, mp[2])
            c.set(x0 + 4, 11, pk[4])
            c.set(x0 + 5, 13, pk[3])
            c.set(x0 + 4, 15, mp[4])
        elif kind == "carrot_egg":
            c.rect(x0 + 1, 11, x0 + 3, 15, og[4])
            c.set(x0 + 1, 11, og[5])
            c.set(x0 + 2, 13, og[3])
            # Boiled egg halves (white + golden yolk)
            c.rect(x0 + 4, 11, x1 - 1, 15, wh[6])
            c.set(x0 + 4, 12, yl[4])
            c.set(x0 + 5, 14, yl[4])

    # Right section (x=49..57): 3 Chilled Ceramic Dressing Crocks with Silver Ladles
    dressings = [
        (49, wh[6]),   # Ranch / Caesar
        (52, mp[1]),   # Balsamic Vinaigrette
        (55, og[4]),   # Thousand Island
    ]
    for dx, dcol in dressings:
        c.rect(dx, 12, dx + 1, 15, wh[4])
        c.hline(dx, dx + 1, 12, dcol)
        c.set(dx + 1, 10, st[6])  # ladle handle poking up
        c.set(dx + 1, 11, st[5])

    # Sleek Class B Slim Overhead Brass & Glass Sneeze-Guard Canopy (x=6..57, y=2..10)
    # 3 slim 1px antique-brass stanchion posts (back/side anchors)
    for px_ in (7, 32, 56):
        c.vline(px_, 4, 10, yl[3])
        c.set(px_, 10, yl[2])
    # Side glass end-shields hinting 3/4 canopy depth
    c.vline(6, 3, 7, gl[4])
    c.vline(57, 3, 7, gl[3])
    # Top brass spine & thin translucent-feel glass canopy (y=2..6, leaving y=7..16 completely visible!)
    c.hline(6, 57, 2, yl[4])
    c.hline(6, 57, 3, gl[5])
    c.hline(6, 57, 4, gl[6])
    c.hline(6, 57, 5, cw[5])  # crisp front glass sneeze-lip highlight
    c.vline(6, 2, 5, yl[3])
    c.vline(57, 2, 5, yl[2])
    # Diagonal specular glass reflection glints on canopy
    for gx in (12, 22, 38, 48):
        c.set(gx, 3, wh[6])
        c.set(gx - 1, 4, wh[6])

    return c.save("mo2k-c06-salad-bar-island")


# ---------------------------------------------------------------------------
# 5. mo2k-c06-host-podium-rest (1x2 = 16x32, Class A)
# ---------------------------------------------------------------------------
def gen_host_podium_rest() -> Path:
    c = Canvas(1, 2)
    dw = R["darkwood"]
    wd = R["wood"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    kr = R["kuro"]

    # Ground shadow
    c.rect(3, 29, 14, 30, kr[1])
    c.hline(3, 13, 30, kr[0])

    # Upper Lectern Desk Box (x=2..13, y=5..16, Class A: 7px deep 3/4 top y=5..11!)
    c.box_outline(2, 5, 13, 16, dw[0])
    c.rect(3, 6, 12, 11, wd[4])
    c.hline(3, 12, 5, wd[5])
    # Brass book-stop front lip (y=12) + 1px overhang shadow (y=13)
    c.hline(3, 10, 12, yl[4])
    c.hline(11, 12, 12, yl[3])
    c.hline(3, 12, 13, dw[0])
    # Walnut upper desk frieze (y=14..15)
    c.rect(3, 14, 12, 15, dw[3])
    c.hline(4, 11, 15, wd[3])

    # Open 2-Page Cream Reservation Ledger on top (x=3..8, y=6..10)
    c.rect(3, 6, 5, 10, cr[6])  # left page
    c.rect(6, 6, 8, 10, cr[5])  # right page
    c.vline(6, 6, 10, R["stone"][3])  # center binding crease
    # Tiny ink reservation lines
    for ly in (7, 9):
        c.hline(4, 5, ly, wd[3])
        c.hline(7, 8, ly, wd[3])
    # Red silk bookmark ribbon hanging over front brass lip
    c.vline(5, 10, 13, rd[3])
    c.set(5, 10, rd[4])

    # Upright burgundy leather menus in side slot (x=9..11, y=7..10)
    c.rect(9, 7, 11, 10, mp[2])
    c.hline(9, 10, 7, mp[3])
    c.set(10, 8, yl[4])  # gold crest

    # Warm miniature brass host lamp at back-right corner (x=10..12, y=2..6)
    c.set(11, 6, yl[3])          # lamp base
    c.vline(11, 4, 5, yl[4])     # stem
    c.hline(10, 12, 3, yl[4])    # brass dome shade
    c.set(12, 3, yl[2])          # shaded dome right lip
    c.hline(10, 11, 2, yl[5])    # top highlight
    c.set(12, 2, yl[2])
    c.set(10, 4, yl[5])          # warm downward glow
    c.set(12, 4, og[4])

    # Lower Polished Walnut Pedestal Cabinet (x=3..12, y=17..25)
    c.box_outline(3, 16, 12, 25, dw[0])
    c.rect(4, 17, 11, 25, dw[2])
    c.vline(4, 17, 25, wd[3])
    # Recessed front panel + brass concierge crest
    c.box_outline(5, 18, 10, 24, dw[1])
    c.rect(6, 19, 9, 23, dw[3])
    c.rect(7, 20, 8, 21, yl[4])
    c.set(8, 21, yl[3])

    # Stepped 3/4 Plinth Base (x=2..13, y=26..29 — visible 2px 3/4 top step ledge!)
    c.box_outline(2, 26, 13, 29, dw[0])
    c.hline(3, 12, 26, wd[5])
    c.hline(3, 12, 27, wd[3])
    c.hline(3, 12, 28, yl[3])  # brass kick trim

    return c.save("mo2k-c06-host-podium-rest")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-serving-cart-lux (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def gen_serving_cart_lux() -> Path:
    c = Canvas(2, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    yl = R["yellow"]
    fo = R["foliage"]
    cr = R["cream"]
    gl = R["glass"]
    rd = R["red"]
    kr = R["kuro"]

    # Ground shadow connecting wheels
    c.rect(5, 27, 28, 29, kr[1])
    c.hline(6, 27, 29, kr[0])

    # Class C Rear Brass Legs & Rear Casters (offset higher & darker for 3/4 depth)
    for rx in (7, 23):
        c.vline(rx, 15, 24, yl[1])
        c.rect(rx - 1, 24, rx, 26, kr[1])
        c.set(rx, 24, yl[2])

    # Lower 3/4 Walnut Tier Shelf (x=5..25, y=19..24 -> 5px top + 1px front edge)
    c.box_outline(5, 19, 25, 24, dw[0])
    c.rect(6, 20, 24, 23, wd[3])
    c.hline(6, 24, 20, wd[4])
    c.hline(6, 24, 24, dw[2])

    # Items on Lower Shelf: Stack of white porcelain plates + silver coffee pot
    c.rect(8, 17, 13, 22, wh[3])
    c.rect(8, 17, 13, 19, wh[6])
    c.hline(9, 12, 18, wh[4])
    c.hline(8, 13, 21, wh[5])
    # Silver pot & folded napkin on right of lower shelf
    c.rect(17, 17, 20, 22, st[4])
    c.vline(18, 17, 21, st[6])
    c.set(18, 16, yl[4])
    c.set(21, 18, st[3])  # handle
    c.set(16, 18, st[5])  # spout

    # Curved Brass Push Handle on left (x=2..4, y=6..14)
    c.hline(2, 4, 6, yl[4])
    c.vline(2, 7, 12, yl[5])
    c.hline(2, 4, 13, yl[3])

    # Upper 3/4 Walnut & White-Linen Tray (x=4..26, y=8..16 -> 8px deep!)
    # Rear brass gallery rail (y=6..8)
    c.hline(5, 25, 6, yl[4])
    for gx in range(6, 26, 4):
        c.vline(gx, 6, 8, yl[3])

    c.box_outline(4, 8, 26, 16, dw[0])
    # White linen tray cloth inside walnut rim
    c.rect(5, 9, 25, 14, wh[6])
    c.hline(5, 25, 9, wh[5])
    # Front walnut rim + brass trim (y=15..16)
    c.hline(5, 25, 15, wd[5])
    c.hline(5, 25, 16, yl[3])

    # Hero Item 1: Gleaming Domed Silver Cloche on Platter (x=6..17, y=2..14)
    # Silver platter base (y=12..14)
    c.hline(6, 17, 13, st[5])
    c.hline(7, 16, 14, st[2])
    # Hemispherical cloche dome (x=7..16, y=4..12)
    dome_rows = [
        (4, 10, 13),
        (5, 8, 15),
        (6, 7, 16),
        (7, 7, 16),
        (8, 7, 16),
        (9, 7, 16),
        (10, 7, 16),
        (11, 7, 16),
        (12, 6, 17),
    ]
    for dy, dx0, dx1 in dome_rows:
        for dx in range(dx0, dx1 + 1):
            if dx == dx0 or dx == dx1 or dy == 4:
                col = st[1]
            elif dx <= dx0 + 2 and dy <= 9:
                col = cw[5]  # bright top-left specular crescent
            elif dx <= (dx0 + dx1) // 2:
                col = st[6]
            elif dx <= dx1 - 2:
                col = st[4]
            else:
                col = st[2]
            c.set(dx, dy, col)
    # Brass top ring finial knob (x=11..12, y=2..3)
    c.rect(11, 2, 12, 3, yl[4])
    c.set(11, 2, yl[5])

    # Hero Item 2: Tall Bordeaux Wine Bottle & Crystal Wine Glass (x=19..24)
    c.vline(20, 3, 5, rd[3])      # crimson foil capsule
    c.rect(19, 6, 21, 13, fo[1])  # dark green bottle
    c.vline(19, 6, 12, fo[3])     # bottle left highlight
    c.rect(19, 9, 20, 11, cr[5])  # cream vintage label
    # Stemmed wine glass (x=23..24, y=8..13)
    c.rect(23, 8, 24, 10, gl[6])
    c.set(23, 9, rd[3])
    c.set(24, 9, rd[2])
    c.vline(23, 11, 13, gl[5])

    # Class C Front Polished Brass Legs & Front Casters (x=5, 25 -> sleek tubular brass descending to y=28)
    for fx in (5, 25):
        c.vline(fx, 16, 25, yl[4] if fx == 5 else yl[3])
        c.set(fx, 16, yl[5])
        # Caster wheel
        c.rect(fx - 1, 26, fx + 1, 28, kr[1])
        c.set(fx, 25, yl[3])
        c.set(fx, 27, kr[3])

    return c.save("mo2k-c06-serving-cart-lux")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-champagne-stand (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_champagne_stand() -> Path:
    c = Canvas(1, 2)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    yl = R["yellow"]
    fo = R["foliage"]
    kr = R["kuro"]

    # Ground shadow under circular base
    c.rect(4, 29, 13, 30, kr[1])
    c.hline(5, 12, 30, kr[0])

    # Weighted 3/4 Elliptical Chrome Disc Base (x=3..12, y=25..29 -> 5px deep ellipse!)
    base_rows = [
        (25, 5, 10),
        (26, 3, 12),
        (27, 3, 12),
        (28, 3, 12),
        (29, 5, 10),
    ]
    for by, bx0, bx1 in base_rows:
        for bx in range(bx0, bx1 + 1):
            if by == 29 or bx == bx0 or bx == bx1:
                col = st[1]
            elif by == 25:
                col = st[3]
            elif bx <= 6:
                col = cw[5]
            elif bx <= 9:
                col = st[5]
            else:
                col = st[3]
            c.set(bx, by, col)

    # Slender Chrome Column Stand (x=7..8, y=18..26)
    c.vline(7, 18, 26, st[6])
    c.vline(8, 18, 26, st[2])
    # Turned chrome collar ring at y=21
    c.hline(6, 9, 21, st[4])
    c.set(7, 21, cw[5])

    # Tilted Foil-Necked Prestige Champagne Bottle (x=6..11, y=2..10)
    # Gold foil neck & cork tilted upper-right with crisp dark foil outline
    c.rect(9, 2, 10, 3, yl[5])
    c.set(10, 2, yl[3])
    c.rect(8, 4, 10, 5, yl[4])
    c.set(8, 3, yl[3])
    c.set(10, 4, yl[2])
    c.set(10, 5, R["darkwood"][1])
    # Dark emerald bottle shoulder submerging into ice
    c.rect(6, 6, 9, 9, fo[2])
    c.vline(6, 6, 9, fo[3])
    c.vline(9, 6, 9, fo[0])
    c.set(7, 7, yl[4])  # gold neck medallion

    # Flared Silver/Chrome Ice Bucket (x=3..12, y=7..18)
    # 5px deep 3/4 Elliptical Open Rim + Crushed Ice (y=7..11)
    c.hline(5, 10, 7, st[4])
    c.rect(4, 8, 11, 10, gl[6])
    c.set(5, 9, cw[5])
    c.set(8, 9, cw[5])
    c.set(10, 8, gl[5])
    # Front elliptical chrome lip (y=10..11)
    c.hline(3, 12, 9, st[5])
    c.hline(4, 11, 11, cw[5])
    c.set(3, 10, st[2])
    c.set(12, 10, st[2])

    # Tapered cylindrical chrome bucket body (y=12..18)
    for y in range(12, 19):
        x0 = 4 if y < 16 else 5
        x1 = 11 if y < 16 else 10
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 18:
                col = st[1]
            elif y == 15:
                col = st[3] if x > 7 else cw[5]  # horizontal decorative beading rib
            elif x == x0 + 1:
                col = cw[5]
            elif x <= 7:
                col = st[6]
            elif x <= 9:
                col = st[4]
            else:
                col = st[2]
            c.set(x, y, col)

    # Right chrome ring handle (x=12..13, y=12..14)
    c.set(12, 12, st[5])
    c.set(13, 13, st[4])
    c.set(12, 14, st[2])

    # Crisp White Sommelier Serviette Cloth Draped Over Left Rim (x=2..4, y=10..16)
    c.rect(2, 10, 4, 15, wh[6])
    c.vline(4, 11, 15, wh[3])
    c.vline(2, 10, 15, wh[2])
    c.hline(2, 3, 16, wh[4])

    return c.save("mo2k-c06-champagne-stand")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-waiter-station (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def gen_waiter_station() -> Path:
    c = Canvas(2, 2)
    dw = R["darkwood"]
    wd = R["wood"]
    stn = R["stone"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    yl = R["yellow"]
    gr = R["green"]
    mp = R["maple"]
    kr = R["kuro"]

    # Ground shadow
    c.rect(4, 29, 30, 30, kr[1])
    c.hline(5, 29, 30, kr[0])

    # Main Dark-Wood Service Credenza Body (x=2..29, y=6..29, Class A)
    # 3-sided low gallery backsplash (y=6..8) + 9px deep 3/4 worktop (y=7..15)
    c.box_outline(2, 6, 29, 15, dw[0])
    c.hline(3, 28, 6, wd[4])
    # Charcoal slate inlaid worktop inside walnut border (x=4..27, y=8..14)
    c.rect(3, 7, 28, 14, wd[3])
    c.rect(4, 8, 27, 13, stn[1])
    c.hline(4, 27, 8, stn[2])
    # Crisp front walnut bullnose (y=15) + 1px overhang shadow (y=16)
    c.hline(3, 24, 15, wd[4])
    c.hline(25, 28, 15, wd[2])
    c.hline(3, 28, 16, dw[0])

    # Front Cabinet Body (x=3..28, y=17..29)
    c.rect(3, 17, 28, 29, dw[1])
    c.box_outline(3, 17, 28, 29, dw[0])

    # Twin Upper Cutlery Drawers (y=17..20)
    for dx0, dx1 in ((4, 15), (16, 27)):
        c.rect(dx0, 17, dx1, 19, dw[3])
        c.hline(dx0, dx1, 17, dw[4])
        c.hline(dx0, dx1, 20, dw[0])
        mid = (dx0 + dx1) // 2
        c.hline(mid - 1, mid + 1, 18, yl[4])  # brass drawer pull

    # Lower-Left Open Linen & Menu Cubby (x=4..15, y=21..27)
    c.rect(4, 21, 15, 27, dw[0])
    c.hline(4, 15, 27, dw[2])
    # Two crisp stacks of folded white linen napkins (x=5..10, y=22..26)
    for nx in (5, 8):
        c.rect(nx, 22, nx + 2, 26, wh[4])
        c.hline(nx, nx + 2, 22, wh[6])
        c.hline(nx, nx + 2, 24, wh[6])
        c.hline(nx, nx + 2, 26, wh[5])
    # Upright burgundy check presenters / menu folders (x=12..14, y=22..26)
    c.rect(12, 22, 14, 26, mp[2])
    c.vline(12, 22, 26, mp[3])
    c.set(13, 23, yl[4])

    # Lower-Right Framed Walnut Cabinet Door (x=16..27, y=21..27)
    c.box_outline(16, 21, 27, 27, dw[2])
    c.rect(17, 22, 26, 26, dw[3])
    c.hline(17, 26, 22, dw[1])
    c.set(18, 24, yl[4])  # brass door knob

    # Solid plinth base (y=28..29)
    c.rect(3, 28, 28, 29, dw[1])
    c.hline(3, 28, 29, dw[0])

    # Top Worksurface Stock:
    # 1. Compact Tilted Touchscreen Waiter POS Terminal (x=4..11, y=3..11, Class B slim screen)
    c.rect(6, 10, 9, 12, kr[2])   # POS stand base
    c.box_outline(4, 3, 11, 10, kr[0])
    c.hline(4, 11, 3, kr[3])      # 1px slim top bezel
    c.rect(5, 4, 10, 9, gl[1])    # illuminated dark floorplan UI
    c.rect(5, 5, 6, 6, gr[4])     # green open table icon
    c.rect(8, 5, 9, 6, yl[4])     # seated table icon
    c.rect(5, 8, 7, 8, gl[5])
    c.set(9, 8, gr[4])

    # 2. Thermal Receipt Printer beside POS (x=12..15, y=8..12)
    c.rect(12, 9, 15, 12, kr[2])
    c.hline(12, 15, 9, kr[4])
    c.rect(13, 7, 14, 9, wh[6])   # white receipt paper sticking out

    # 3. Two Crystal Water Carafes with Lemon (x=18..20 and x=23..25, y=4..10)
    for wx in (18, 23):
        c.hline(wx, wx + 2, 4, cw[5])       # carafe lip
        c.rect(wx, 5, wx + 2, 10, gl[5])    # chilled water body
        c.vline(wx, 5, 10, cw[5])           # left glass highlight
        c.vline(wx + 2, 5, 10, gl[3])
        c.set(wx + 1, 7, yl[4])             # floating lemon slice

    # 4. Partitioned Wooden Cutlery Organizer Bin in front (x=16..27, y=11..14)
    c.box_outline(16, 11, 27, 14, dw[1])
    c.rect(17, 12, 26, 13, wd[2])
    for sx in (18, 21, 24):
        c.hline(sx, sx + 1, 12, st[6])      # gleaming silver forks/knives/spoons
        c.hline(sx, sx + 1, 13, st[4])
        if sx < 24:
            c.vline(sx + 2, 11, 14, dw[2])

    return c.save("mo2k-c06-waiter-station")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-wine-trolley-bar (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def gen_wine_trolley_bar() -> Path:
    c = Canvas(2, 2)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    fo = R["foliage"]
    gl = R["glass"]
    cw = R["coolwhite"]
    cr = R["cream"]
    st = R["steel"]
    kr = R["kuro"]

    # Ground shadow
    c.rect(4, 27, 28, 29, kr[1])
    c.hline(5, 27, 29, kr[0])

    # Class C Rear Turned-Walnut Legs & Rear Casters (offset higher)
    for rx in (7, 23):
        c.vline(rx, 15, 24, dw[1])
        c.rect(rx - 1, 24, rx, 26, kr[1])
        c.set(rx, 24, yl[2])

    # Lower Sommelier Angled Vintage Wine-Cradle Rack (x=5..25, y=19..24)
    c.box_outline(5, 19, 25, 24, dw[0])
    c.rect(6, 20, 24, 23, dw[2])
    # 4 Horizontal Vintage Wine Bottles lying in 3/4 view with foil necks protruding frontward!
    bottles_low = [
        (7, fo[1], fo[3], rd[3]),
        (11, mp[1], mp[3], yl[4]),
        (16, fo[1], fo[3], yl[4]),
        (20, fo[0], fo[2], rd[3]),
    ]
    for bx, bdark, blight, foil in bottles_low:
        c.rect(bx, 19, bx + 2, 22, bdark)
        c.vline(bx, 19, 21, blight)
        c.set(bx + 1, 23, foil)  # capsule neck poking out front scallop
        c.set(bx + 1, 24, foil)

    # Curved Walnut & Brass Push Handle on Right (x=26..29, y=7..14)
    c.hline(26, 29, 7, yl[4])
    c.vline(29, 8, 12, wd[5])
    c.vline(28, 8, 12, wd[3])
    c.hline(26, 29, 13, yl[3])

    # Upper 3/4 Walnut Sommelier Presentation Deck (x=4..26, y=8..16 -> 8px deep!)
    # Low antique-bronze bottle rail along back & sides
    c.hline(5, 25, 6, yl[2])
    for gx in (5, 12, 18, 25):
        c.vline(gx, 6, 8, dw[2])

    c.box_outline(4, 8, 26, 16, dw[0])
    c.rect(5, 9, 25, 14, wd[4])
    c.hline(5, 25, 9, wd[5])
    c.hline(5, 25, 15, wd[3])
    c.hline(5, 25, 16, dw[2])

    # Left on Deck (x=5..12): Pale Oak Cheese Board + Artisanal Cheese Wheel + Red Grapes
    c.rect(5, 10, 12, 14, cd[5])
    c.hline(5, 12, 14, cd[3])
    # Golden aged cheese wheel with cut wedge revealing creamy pate (x=6..10, y=8..12)
    c.box_outline(6, 8, 10, 12, og[2])
    c.rect(6, 8, 9, 10, yl[4])
    c.hline(7, 9, 8, yl[5])
    c.rect(6, 11, 8, 12, og[4])   # golden wax rind front
    c.rect(9, 10, 10, 12, cr[6])  # cut triangular wedge interior
    c.hline(6, 8, 14, st[6])      # cheese knife
    # Cluster of red wine grapes (x=10..12, y=11..13)
    c.set(11, 11, fo[5])
    for gx, gy, gc in ((10, 12, mp[3]), (11, 12, pk[2]), (12, 12, mp[2]), (11, 13, mp[1])):
        c.set(gx, gy, gc)

    # Center on Deck (x=13..18, y=4..14): Sculpted Wide-Bulb Crystal Wine Decanter
    c.hline(15, 16, 4, cw[5])     # flared crystal pouring lip
    c.vline(15, 5, 8, cw[5])      # narrow crystal neck
    c.vline(16, 5, 8, gl[5])
    # Wide decanter belly swirling with deep ruby vintage wine (x=13..18, y=9..13)
    c.rect(14, 9, 17, 10, gl[6])
    c.set(14, 9, cw[5])
    c.rect(13, 11, 18, 13, mp[2])
    c.hline(14, 17, 11, rd[3])    # wine meniscus glow
    c.set(14, 12, rd[4])
    c.hline(14, 17, 14, gl[4])

    # Right on Deck (x=19..25): Two Vintage Wine Bottles + Tasting Glass
    # Bottle 1: Grand Cru Bordeaux (x=19..21, y=3..13)
    c.vline(20, 3, 5, yl[4])      # gold foil neck
    c.rect(19, 6, 21, 13, fo[1])
    c.vline(19, 6, 12, fo[3])
    c.rect(19, 9, 20, 11, cr[6])  # cream chateau label
    c.set(20, 9, rd[3])
    # Bottle 2: Vintage Burgundy (x=22..23, y=4..12)
    c.set(22, 4, rd[3])
    c.set(22, 5, rd[2])
    c.rect(22, 6, 23, 12, mp[1])
    c.rect(22, 9, 23, 10, yl[4])
    # Stemmed tasting glass (x=24..25, y=9..14)
    c.rect(24, 9, 25, 11, gl[6])
    c.set(24, 10, rd[3])
    c.set(25, 10, mp[2])
    c.vline(24, 12, 14, gl[5])

    # Class C Front Walnut Legs + Brass Ferrules & Casters (x=5, 25)
    for fx in (5, 25):
        c.vline(fx, 16, 25, wd[4])
        c.set(fx, 25, yl[4])
        c.rect(fx - 1, 26, fx + 1, 28, kr[1])
        c.set(fx, 27, kr[3])

    return c.save("mo2k-c06-wine-trolley-bar")


# ---------------------------------------------------------------------------
# 10. mo2k-c06-menu-easel-rest (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_menu_easel_rest() -> Path:
    c = Canvas(1, 2)
    dw = R["darkwood"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    mp = R["maple"]
    kr = R["kuro"]

    # Tripod ground shadow connecting rear leg (y=26) and front legs (y=29)
    c.rect(7, 26, 10, 28, kr[1])
    c.hline(3, 13, 29, kr[1])
    c.set(4, 30, kr[0])
    c.set(12, 30, kr[0])

    # Class C Rear Third Tripod Leg (x=7..8, y=20..26 — receding back in 3/4 depth!)
    c.vline(7, 20, 26, dw[2])
    c.vline(8, 20, 26, dw[0])

    # Top Overhanging Brass Picture-Light Hood (x=5..10, y=2..4)
    c.hline(5, 10, 2, yl[3])
    c.hline(6, 9, 2, yl[5])
    c.hline(5, 10, 3, yl[2])
    c.hline(6, 9, 4, yl[5])  # warm glowing LED strip under hood

    # Slim Brass-Framed Illuminated Menu Display Board (x=2..13, y=4..18, Class C/B slim)
    # Dark walnut outer case outline (x=2..13) enclosing bright inner brass frame (x=3..12)
    c.box_outline(2, 4, 13, 17, dw[1])
    c.hline(3, 12, 4, yl[4])
    c.hline(6, 9, 4, yl[5])
    c.box_outline(3, 5, 12, 17, yl[2])
    c.vline(3, 5, 16, yl[4])     # lit left inner brass molding
    c.hline(3, 12, 5, yl[4])     # lit top inner brass molding
    c.vline(12, 5, 16, yl[1])    # shaded right inner brass molding

    # Illuminated Fine-Dining Parchment Menu Inside (x=4..11, y=6..16)
    c.rect(4, 6, 11, 8, cr[6])   # bright lamp-lit upper zone
    c.hline(5, 10, 6, yl[5])     # warm golden light pool at very top
    c.rect(4, 9, 11, 16, cr[5])  # warm cream lower parchment
    c.vline(11, 9, 16, cr[4])

    # Burgundy & gold restaurant emblem header (y=7)
    c.hline(6, 9, 7, mp[2])
    c.set(7, 7, yl[4])
    c.set(8, 7, og[4])

    # Fine-dining multi-course typography rows (left dish name, right price dot)
    for my in (9, 11, 13, 15):
        c.hline(5, 8, my, wd[2])
        c.set(10, my, wd[3])
    # Gold divider flourish at y=12
    c.hline(6, 9, 12, yl[3])

    # Sculpted Walnut Crossbar Ledge Shelf (x=2..13, y=18..19)
    c.hline(2, 13, 18, wd[5])
    c.hline(2, 13, 19, dw[1])
    c.set(2, 18, wd[4])
    c.set(13, 18, wd[3])

    # Front Walnut Easel Legs + Horizontal Tie-Bar (y=20..29)
    c.hline(4, 11, 24, wd[3])
    c.hline(4, 11, 25, dw[1])

    # Left front leg (x=3..4) & Right front leg (x=11..12)
    for lx in (3, 11):
        c.vline(lx, 20, 28, wd[4] if lx == 3 else wd[3])
        c.vline(lx + 1, 20, 28, dw[1])
        # Polished brass foot tip (y=28..29)
        c.set(lx, 28, yl[4])
        c.set(lx + 1, 28, yl[2])
        c.set(lx, 29, dw[0])
        c.set(lx + 1, 29, dw[0])

    return c.save("mo2k-c06-menu-easel-rest")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 4x nearest-neighbor inspection grid of all 10 pieces."""
    scale = 4
    pad = 20
    cell_w = 64 * scale + 24
    cell_h = 32 * scale + 36
    cols = 5
    rows = 2
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (42, 40, 56, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = pad + row * cell_h

        # Checkerboard backdrop inside cell so silhouette & binary alpha are unmistakable
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        ox = cx + (cell_w - up.width) // 2
        oy = cy + 6 + (32 * scale - up.height) // 2

        for ty in range(0, up.height, 8):
            for tx in range(0, up.width, 8):
                chk = (58, 56, 72, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle([ox + tx, oy + ty, ox + tx + 7, oy + ty + 7], fill=chk)

        sheet.alpha_composite(up, (ox, oy))
        label = p.stem.replace("mo2k-c06-", "")
        draw.text((cx + 8, cy + 32 * scale + 12), f"{label} ({im.width}x{im.height})", fill=(238, 242, 242, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_finedining_tbl_2,
        gen_finedining_tbl_4,
        gen_buffet_chafing_2,
        gen_salad_bar_island,
        gen_host_podium_rest,
        gen_serving_cart_lux,
        gen_champagne_stand,
        gen_waiter_station,
        gen_wine_trolley_bar,
        gen_menu_easel_rest,
    ]
    paths = [fn() for fn in generators]
    prev = render_preview_4x(paths)
    print(f"Generated {len(paths)} pieces in {PIECES_DIR}")
    print(f"Rendered 4x preview -> {prev}")


if __name__ == "__main__":
    main()
