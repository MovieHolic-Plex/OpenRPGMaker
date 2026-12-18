#!/usr/bin/env python3
"""1-Pass Blank-Slate Generator for Batch c05_b03 (Artisan Bakery Display, Oven & Bakehouse 10 Items).

Follows strict Form-Class A/C 3/4 top-down orthographic projection rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha 0 or 255 (av=0), 0px pure black (#000000)
- Material-colored dark outlines, top-left warm lighting, grounded bottom-right contact shadows
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], corners: bool = True) -> None:
        self.hline(x0 if corners else x0 + 1, x1 if corners else x1 - 1, y0, c)
        self.hline(x0 if corners else x0 + 1, x1 if corners else x1 - 1, y1, c)
        self.vline(x0, y0 if corners else y0 + 1, y1 if corners else y1 - 1, c)
        self.vline(x1, y0 if corners else y0 + 1, y1 if corners else y1 - 1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(0.01, rx)
                dy = (y - cy) / max(0.01, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# --- Mini Bakery Pastry Helpers ---
def draw_sourdough_boule(cv: Canvas, x: int, y: int) -> None:
    """7x5 plump crusty country sourdough loaf with flour-dusted cross score."""
    o = R["orange"]
    cr = R["cream"]
    w = R["white"]
    cv.hline(x + 1, x + 5, y + 4, o[0])
    cv.hline(x, x + 6, y + 3, o[1])
    cv.hline(x, x + 6, y + 2, o[2])
    cv.hline(x + 1, x + 5, y + 1, o[3])
    cv.hline(x + 2, x + 4, y, o[4])
    cv.set(x + 1, y + 2, o[3])
    cv.set(x + 2, y + 1, o[4])
    cv.set(x + 3, y + 1, o[4])
    cv.set(x + 2, y + 2, o[4])
    # Flour-dusted cross score on crown
    cv.set(x + 3, y + 1, cr[6])
    cv.set(x + 2, y + 2, cr[5])
    cv.set(x + 3, y + 2, w[6])
    cv.set(x + 4, y + 2, cr[5])
    cv.set(x + 4, y + 1, o[3])
    cv.set(x + 5, y + 2, o[2])


def draw_croissant(cv: Canvas, x: int, y: int) -> None:
    """6x4 flaky crescent golden croissant."""
    o = R["orange"]
    yl = R["yellow"]
    cv.hline(x + 1, x + 4, y + 3, o[1])
    cv.set(x, y + 2, o[2])
    cv.set(x + 5, y + 2, o[1])
    cv.hline(x + 1, x + 4, y + 2, o[3])
    cv.hline(x + 1, x + 4, y + 1, o[4])
    cv.set(x + 2, y + 1, yl[4])
    cv.set(x + 3, y + 1, o[5])
    cv.set(x + 2, y, o[4])
    cv.set(x + 3, y, o[3])
    cv.set(x, y + 3, o[2])
    cv.set(x + 5, y + 3, o[1])


# 1. mo2k-c05-bread-rack-wood (3x3 = 48x48, Class A)
def gen_bread_rack_wood() -> Path:
    cv = Canvas(3, 3)
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    kn = R["kinari"]
    o = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ap = R["asphalt"]

    # Ground contact shadow (bottom-right)
    cv.rect(4, 45, 46, 46, ap[0])
    cv.rect(45, 10, 46, 45, ap[0])

    # Main vertical frame outer bounding (x=2..44, y=2..45) - STRICT vertical uprights!
    cv.rect(2, 2, 44, 44, wd[1])
    cv.box_outline(2, 2, 44, 44, wd[0], corners=False)
    cv.set(2, 2, CLEAR)
    cv.set(44, 2, CLEAR)

    # Class A 3/4 Pine Top Canopy Shelf (7px deep: y=3..9)
    cv.rect(3, 3, 43, 9, cd[4])
    cv.hline(3, 43, 3, cd[5])
    for py in (5, 7):
        cv.hline(4, 42, py, cd[3])
    for px in (14, 24, 33):
        cv.vline(px, 3, 9, cd[3])

    # Small rustic wicker basket on top-left (x=6..13, y=2..7)
    cv.rect(6, 3, 13, 7, R["straw"][2])
    cv.hline(6, 13, 3, cr[5])
    cv.hline(7, 12, 2, o[4])
    cv.set(9, 2, yl[4])
    cv.set(11, 2, o[3])
    cv.hline(6, 13, 7, wd[2])

    # Small wooden chalkboard bakery sign stand in center of top canopy (x=19..27, y=1..6)
    cv.rect(19, 1, 27, 6, wd[2])
    cv.rect(20, 2, 26, 5, ap[1])
    cv.hline(21, 25, 3, cr[6])  # chalk "BREAD" script
    cv.hline(22, 24, 4, yl[4])
    cv.hline(19, 27, 6, wd[1])

    # Small tied kraft flour sack on top-right (x=34..39, y=2..7)
    cv.rect(34, 3, 39, 7, kn[3])
    cv.hline(35, 38, 2, kn[5])
    cv.hline(35, 38, 3, R["red"][3])  # baker twine ribbon
    cv.vline(39, 4, 7, kn[1])

    # Front highlight rim of top shelf (y=9) + eave overhang shadow (y=10)
    cv.hline(3, 43, 9, cd[6])
    cv.hline(3, 43, 10, wd[0])

    # Vertical Pine Side Uprights (x=2..4 and x=42..44)
    for sx0, sx1 in ((2, 4), (42, 44)):
        cv.rect(sx0, 3, sx1, 45, cd[3])
        cv.vline(sx0, 3, 45, wd[0])
        cv.vline(sx0 + 1, 3, 44, cd[5] if sx0 == 2 else cd[4])
        cv.vline(sx1, 3, 45, wd[1] if sx0 == 2 else wd[0])
    cv.vline(23, 11, 41, wd[2])

    # --- TIER 1 (Top display tier: y=11..20): Sourdough Country Boules ---
    cv.rect(5, 11, 41, 18, cd[2])
    for sy in (13, 15, 17):
        cv.hline(5, 41, sy, cd[3])
    cv.rect(6, 13, 22, 18, kn[4])
    cv.rect(25, 13, 40, 18, kn[4])
    draw_sourdough_boule(cv, 6, 12)
    draw_sourdough_boule(cv, 14, 12)
    draw_sourdough_boule(cv, 25, 12)
    draw_sourdough_boule(cv, 33, 12)
    cv.hline(5, 41, 19, cd[5])
    cv.hline(5, 41, 20, wd[2])
    for tx in (9, 17, 28, 36):
        cv.rect(tx, 19, tx + 2, 20, cr[6])
    cv.hline(5, 41, 21, wd[0])

    # --- TIER 2 (Middle display tier: y=22..31): Golden Croissants & Pain au Chocolat ---
    cv.rect(5, 22, 41, 29, cd[2])
    for sy in (24, 26, 28):
        cv.hline(5, 41, sy, cd[3])
    cv.rect(6, 23, 22, 28, cr[4])
    cv.rect(24, 23, 40, 28, cr[4])
    draw_croissant(cv, 7, 22)
    draw_croissant(cv, 15, 22)
    draw_croissant(cv, 7, 25)
    draw_croissant(cv, 15, 25)
    for bx in (25, 30, 35):
        for by in (23, 26):
            cv.rect(bx, by, bx + 3, by + 2, ch[5])
            cv.hline(bx, bx + 3, by, yl[4])
            cv.set(bx, by + 1, wd[0])
            cv.set(bx + 3, by + 1, wd[1])
    cv.hline(5, 41, 30, cd[5])
    cv.hline(5, 41, 31, wd[2])
    for tx in (10, 18, 27, 35):
        cv.rect(tx, 30, tx + 2, 31, cr[6])
    cv.hline(5, 41, 32, wd[0])

    # --- TIER 3 (Bottom deep bin tier: y=33..42): Golden French Baguettes & Kraft Sleeves ---
    cv.rect(5, 33, 41, 40, wd[2])
    cv.hline(5, 41, 34, cd[2])
    bag_xs = [6, 11, 16, 21, 26, 31, 36]
    for idx, bx in enumerate(bag_xs):
        top_y = 33 if idx % 2 == 0 else 34
        cv.rect(bx, top_y, bx + 3, 40, o[3])
        cv.vline(bx, top_y + 1, 40, o[4])
        cv.vline(bx + 1, top_y, 39, yl[4])
        cv.vline(bx + 3, top_y + 1, 40, o[1])
        cv.set(bx + 1, top_y + 1, cr[6])
        cv.set(bx + 2, top_y + 2, cr[5])
        cv.set(bx + 1, top_y + 4, cr[6])
        cv.set(bx + 2, top_y + 5, cr[5])
        if idx in (0, 2, 4, 6):
            cv.rect(bx, 38, bx + 3, 40, kn[3])
            cv.hline(bx, bx + 3, 38, kn[4])

    # Slatted wooden front bin fence (y=40..43)
    cv.hline(5, 41, 40, cd[5])
    cv.rect(5, 41, 41, 43, cd[3])
    for sx in range(7, 40, 4):
        cv.vline(sx, 41, 43, wd[2])
    cv.hline(3, 43, 44, wd[0])

    # Sturdy Pine Legs at bottom corners (y=44..45)
    cv.rect(3, 44, 6, 45, wd[2])
    cv.vline(3, 44, 45, wd[0])
    cv.vline(4, 44, 45, cd[4])
    cv.rect(40, 44, 43, 45, wd[2])
    cv.vline(43, 44, 45, wd[0])
    cv.vline(41, 44, 45, cd[3])

    return cv.save("mo2k-c05-bread-rack-wood")


# 2. mo2k-c05-bread-island-tbl (3x2 = 48x32, Class A)
def gen_bread_island_tbl() -> Path:
    cv = Canvas(3, 2)
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["straw"]
    cr = R["cream"]
    o = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    wh = R["white"]

    # Ground contact shadow
    cv.rect(4, 29, 46, 30, R["asphalt"][0])
    cv.rect(44, 25, 46, 29, R["asphalt"][0])

    # Back legs subtle inner depth (x=7..9, x=38..40)
    cv.rect(7, 19, 9, 26, wd[1])
    cv.rect(38, 19, 40, 26, wd[1])

    # Lower slatted oak storage shelf (x=6..41, y=22..26)
    cv.rect(6, 22, 41, 25, cd[2])
    cv.hline(6, 41, 22, cd[3])
    cv.hline(6, 41, 26, wd[0])
    # Stacked spare parchment boxes & folded linen bread cloths on lower shelf
    cv.rect(10, 20, 20, 24, cr[4])
    cv.hline(10, 20, 20, cr[6])
    cv.hline(10, 20, 24, cr[2])
    cv.rect(24, 21, 34, 24, R["kinari"][3])
    cv.hline(24, 34, 21, R["kinari"][5])

    # Front sturdy square oak legs (x=3..6 and x=41..44, y=18..29)
    for lx in (3, 41):
        cv.rect(lx, 18, lx + 3, 29, cd[3])
        cv.vline(lx, 18, 29, wd[0])
        cv.vline(lx + 1, 18, 28, cd[5])
        cv.vline(lx + 3, 18, 29, wd[1])
        cv.hline(lx, lx + 3, 29, wd[0])

    # Class A Generous 3/4 Rectangular Oak Tabletop (x=2..45, y=3..16 -> 14px deep top!)
    cv.rect(2, 3, 45, 16, cd[4])
    cv.box_outline(2, 3, 45, 16, wd[0], corners=True)
    cv.hline(3, 44, 4, cd[5])
    for gy in (7, 11, 14):
        cv.hline(3, 44, gy, cd[3])
    cv.hline(3, 44, 16, cd[6])
    cv.hline(3, 44, 17, cd[3])
    cv.hline(2, 45, 18, wd[0])
    cv.hline(7, 40, 19, wd[1])

    # --- Basket 1 (Left: x=5..16, y=4..14): 4 Distinct Plump Salt Breads (소금빵) ---
    cv.rect(5, 4, 16, 14, st[1])
    cv.box_outline(5, 4, 16, 14, wd[1])
    cv.hline(6, 15, 4, st[4])
    cv.hline(6, 15, 14, fw[1])
    cv.rect(6, 5, 15, 13, cr[5])
    # 4 well-separated plump crescent salt breads (3x3 each, 1px parchment gap between!)
    for sx, sy in ((7, 6), (11, 6), (7, 10), (11, 10)):
        cv.rect(sx, sy, sx + 2, sy + 2, o[4])
        cv.hline(sx, sx + 2, sy, yl[4])
        cv.hline(sx, sx + 2, sy + 2, o[2])
        cv.set(sx + 1, sy + 1, wh[6])  # sparkling sea-salt crystal!

    # --- Basket 2 (Center: x=18..29, y=4..14): Glazed Cinnamon Rolls ---
    cv.rect(18, 4, 29, 14, st[1])
    cv.box_outline(18, 4, 29, 14, wd[1])
    cv.hline(19, 28, 4, st[4])
    cv.rect(19, 5, 28, 13, cr[4])
    for rx, ry in ((19, 5), (24, 5), (19, 9), (24, 9)):
        cv.rect(rx, ry, rx + 3, ry + 3, ch[5])
        cv.set(rx + 1, ry + 1, ch[2])
        cv.set(rx + 2, ry + 2, ch[3])
        cv.set(rx + 1, ry, wh[6])
        cv.set(rx + 2, ry + 1, cr[6])
        cv.set(rx, ry + 2, cr[6])

    # --- Basket 3 (Right: x=31..43, y=4..12): Glossy Bavarian Pretzels ---
    cv.rect(31, 4, 43, 12, st[1])
    cv.box_outline(31, 4, 43, 12, wd[1])
    cv.hline(32, 42, 4, st[4])
    cv.rect(32, 5, 42, 11, cr[5])
    # 2 crisp 4x4 twisted Bavarian pretzel knots with twin loop holes!
    for px in (33, 38):
        cv.rect(px, 6, px + 3, 9, fw[2])
        cv.set(px + 1, 7, cr[5])      # left pretzel loop hole
        cv.set(px + 2, 7, cr[5])      # right pretzel loop hole
        cv.hline(px + 1, px + 2, 8, fw[3])  # center knot twist
        cv.set(px, 6, fw[4])
        cv.set(px + 3, 6, fw[4])
        cv.set(px + 1, 9, wh[6])      # coarse pretzel salt crystal
        cv.set(px, 9, cr[5])          # rounded bottom corners
        cv.set(px + 3, 9, cr[5])

    # --- Gleaming Stainless Pastry Tongs on small ceramic rest (x=32..43, y=13..15) ---
    cv.rect(32, 13, 36, 15, cr[6])
    cv.hline(35, 43, 13, sl[6])
    cv.hline(35, 43, 15, sl[5])
    cv.set(43, 14, sl[6])
    cv.set(34, 13, sl[4])
    cv.set(34, 15, sl[4])

    return cv.save("mo2k-c05-bread-island-tbl")


# 3. mo2k-c05-baguette-basket (1x2 = 16x32, Class A Cylinder)
def gen_baguette_basket() -> Path:
    cv = Canvas(1, 2)
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["straw"]
    o = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    kn = R["kinari"]

    # Ground contact shadow
    cv.ellipse_fill(8.2, 29.5, 6.4, 1.8, R["asphalt"][0])

    # Tall Cylindrical Woven Wicker Basket Body (x=2..13, y=12..29)
    for y in range(12, 29):
        x0, x1 = (2, 13) if y < 27 else (3, 12)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, wd[0])
            else:
                weave = (x + y) % 2
                if x <= 4:
                    c = cd[5] if weave == 0 else st[3]
                elif x <= 8:
                    c = cd[4] if weave == 0 else fw[4]
                elif x <= 10:
                    c = cd[3] if weave == 0 else fw[2]
                else:
                    c = wd[3] if weave == 0 else wd[2]
                cv.set(x, y, c)

    # Braided horizontal decorative wicker bands (y=20..21 and base y=28..29)
    cv.hline(3, 12, 20, cd[5])
    cv.hline(3, 12, 21, wd[2])
    cv.hline(3, 12, 28, cd[4])
    cv.hline(4, 11, 29, wd[0])

    # Small rustic cream bakery tag tied on front band (x=6..9, y=22..24)
    cv.rect(6, 22, 9, 24, cr[5])
    cv.set(7, 21, wd[1])
    cv.hline(7, 8, 23, wd[3])

    # Class A 3/4 Elliptical Braided Wicker Mouth (x=1..14, y=10..16 -> 7px tall ellipse!)
    # Clearly exposes back braided rim arc (y=10..11) + dark hollow interior (x=3..12, y=11..14)
    cv.ellipse_fill(7.5, 13.0, 6.4, 3.2, wd[0])   # outer rim dark outline
    cv.ellipse_fill(7.5, 13.0, 5.6, 2.5, cd[5])   # braided rattan rim
    cv.ellipse_fill(7.5, 13.2, 4.6, 1.8, wd[1])   # deep hollow interior visible on sides!

    # --- 3 Distinct Crusty Golden French Baguettes Bristling Upward (leaving side rim & hollow visible!) ---
    baguettes = [
        (4, 3, 14, True),    # left baguette wrapped in kraft paper sleeve
        (7, 1, 14, False),   # center tallest crusty golden baguette
        (10, 4, 14, True),   # right baguette wrapped in kraft paper sleeve
    ]
    for bx, y_top, y_bot, has_kraft in baguettes:
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                cv.set(bx, y, o[4])
                cv.set(bx + 1, y, o[3])
            else:
                cv.set(bx, y, o[4])
                cv.set(bx + 1, y, yl[4] if (y - y_top) % 3 != 1 else cr[6])
                if bx == 7:
                    cv.set(bx + 2, y, o[2])
                else:
                    cv.set(bx + 1, y, cr[6] if (y - y_top) % 3 == 1 else o[3])
        if bx == 7:
            cv.set(bx + 2, y_top + 1, o[1])
        if has_kraft:
            ky0 = y_bot - 3
            w_end = bx + 1
            cv.rect(bx, ky0, w_end, y_bot, kn[3])
            cv.hline(bx, w_end, ky0, kn[5])

    # Front lower curved arc of the 3/4 elliptical braided wicker rim wrapping in front of baguettes (y=14..16)!
    cv.set(2, 13, cd[5])
    cv.set(13, 13, cd[3])
    cv.set(2, 14, cd[5])
    cv.set(3, 14, cd[6])
    cv.set(12, 14, cd[4])
    cv.set(13, 14, wd[2])
    cv.hline(4, 11, 15, cd[6])
    cv.set(3, 15, wd[2])
    cv.set(12, 15, wd[1])
    cv.hline(4, 11, 16, wd[1])

    return cv.save("mo2k-c05-baguette-basket")


# 4. mo2k-c05-deck-oven-3tier (3x3 = 48x48, Class A)
def gen_deck_oven_3tier() -> Path:
    cv = Canvas(3, 3)
    sl = R["steel"]
    ap = R["asphalt"]
    o = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    cr = R["cream"]

    # Ground contact shadow
    cv.rect(4, 45, 46, 46, ap[0])
    cv.rect(45, 10, 46, 45, ap[0])

    # Heavy Stainless Steel Outer Monolith (x=2..44, y=3..42) - STRICT vertical sides!
    cv.rect(2, 3, 44, 42, sl[3])
    cv.box_outline(2, 3, 44, 42, sl[0])

    # Class A 3/4 Brushed-Stainless Roof (8px deep: y=4..10) + Overhanging Canopy Hood Lip (y=11)
    cv.rect(3, 4, 43, 10, sl[5])
    cv.hline(3, 43, 4, sl[6])
    cv.hline(3, 43, 7, sl[4])
    cv.hline(2, 44, 10, sl[6])
    cv.hline(2, 44, 11, sl[3])
    cv.hline(3, 43, 12, sl[0])

    # Cylindrical Stainless Exhaust Flue Collar on 3/4 Roof (x=7..14, y=1..7, 4px elliptical cap + curved base!)
    cv.ellipse_fill(10.5, 7.2, 3.8, 1.5, sl[2])  # rounded collar flange on roof
    cv.rect(7, 3, 14, 7, sl[3])
    cv.vline(7, 3, 6, sl[0])
    cv.vline(8, 3, 7, sl[5])
    cv.vline(9, 3, 7, sl[6])
    cv.vline(13, 3, 7, sl[2])
    cv.vline(14, 3, 6, sl[0])
    cv.hline(8, 13, 7, sl[1])
    # 4px elliptical flue cap (y=1..4)
    cv.ellipse_fill(10.5, 2.5, 3.6, 1.8, sl[0])
    cv.ellipse_fill(10.5, 2.5, 2.8, 1.2, sl[6])
    cv.hline(9, 12, 2, sl[2])

    # Brushed steel vertical side pilasters (x=3..4 and x=42..43)
    cv.vline(3, 13, 41, sl[5])
    cv.vline(4, 13, 41, sl[4])
    cv.vline(43, 13, 41, sl[2])

    # --- 3 Commercial Baking Decks (y=13..21, y=23..31, y=33..41) ---
    deck_ys = [13, 23, 33]
    for d_idx, dy in enumerate(deck_ys):
        cv.rect(5, dy, 33, dy + 8, sl[4])
        cv.hline(5, 33, dy, sl[5])
        cv.hline(5, 33, dy + 8, sl[1])
        cv.vline(33, dy, dy + 8, sl[1])

        # Panoramic Tempered Glass Baking Window (x=7..30, y=dy+1..dy+5)
        cv.rect(7, dy + 1, 30, dy + 5, sl[1])
        # Deep glowing warm amber hearth chamber background (contrasts distinctly with golden loaves!)
        cv.rect(8, dy + 2, 29, dy + 4, rd[3])
        cv.hline(8, 29, dy + 2, o[4])  # top halogen oven light glow
        cv.set(11, dy + 2, yl[5])
        cv.set(24, dy + 2, yl[5])

        # Distinct Individual Rising Loaves inside each glowing window!
        if d_idx == 0:
            # 3 plump rising sourdough boules with bright cross scores
            for lx in (9, 16, 23):
                cv.rect(lx, dy + 3, lx + 4, dy + 4, o[4])
                cv.hline(lx + 1, lx + 3, dy + 2, yl[4])
                cv.set(lx + 2, dy + 3, cr[6])
        elif d_idx == 1:
            # 4 golden French baguettes separated by warm hearth glow
            for lx in (9, 14, 19, 24):
                cv.rect(lx, dy + 3, lx + 3, dy + 4, yl[4])
                cv.hline(lx, lx + 3, dy + 4, o[3])
                cv.set(lx + 1, dy + 3, cr[6])
        else:
            # 3 tall pullman tin loaves rising high out of dark steel pans
            for lx in (9, 16, 23):
                cv.rect(lx, dy + 3, lx + 4, dy + 4, sl[1])   # dark loaf tin
                cv.hline(lx, lx + 4, dy + 2, yl[4])          # golden risen dome!
                cv.set(lx + 2, dy + 2, yl[5])

        # Heavy pull-down oven door handle bar below window (y=dy+6..dy+7)
        cv.hline(8, 30, dy + 7, ap[1])
        cv.hline(9, 29, dy + 6, sl[6])
        cv.set(8, dy + 6, sl[2])
        cv.set(30, dy + 6, sl[2])

        # Right-Side Digital Control Panel (x=35..42, y=dy..dy+8)
        cv.rect(35, dy, 42, dy + 8, ap[1])
        cv.box_outline(35, dy, 42, dy + 8, sl[1])
        cv.rect(36, dy + 1, 41, dy + 2, ap[0])
        cv.set(37, dy + 1, rd[5])
        cv.set(38, dy + 2, rd[4])
        cv.set(40, dy + 1, rd[5])
        cv.set(36, dy + 4, gr[4])
        cv.rect(39, dy + 4, 40, dy + 5, o[4])
        cv.hline(36, 41, dy + 7, sl[3])

        if d_idx < 2:
            cv.hline(3, 43, dy + 9, sl[0])

    # Heavy Stainless Base & Legs (y=43..45)
    cv.rect(4, 43, 8, 45, sl[3])
    cv.box_outline(4, 43, 8, 45, sl[0])
    cv.vline(5, 43, 44, sl[5])

    cv.rect(38, 43, 42, 45, sl[3])
    cv.box_outline(38, 43, 42, 45, sl[0])
    cv.vline(39, 43, 44, sl[5])
    cv.hline(9, 37, 43, ap[0])

    return cv.save("mo2k-c05-deck-oven-3tier")


# 5. mo2k-c05-cooling-rack-tray (2x3 = 32x48, Form-Class C Open Tubular Frame!)
def gen_cooling_rack_tray() -> Path:
    cv = Canvas(2, 3)
    sl = R["steel"]
    ap = R["asphalt"]
    o = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    ch = R["cha"]
    wd = R["wood"]

    # Ground contact shadow under open H-base and 4 casters
    cv.hline(5, 28, 46, ap[0])
    cv.rect(6, 44, 9, 45, ap[0])
    cv.rect(23, 44, 26, 45, ap[0])

    # Form-Class C: Back Vertical Tubular Uprights (x=6..7 and x=24..25, y=2..41)
    cv.vline(6, 2, 41, sl[1])
    cv.vline(7, 2, 41, sl[3])
    cv.vline(24, 2, 41, sl[3])
    cv.vline(25, 2, 41, sl[1])
    cv.hline(6, 25, 2, sl[4])
    cv.hline(6, 25, 1, sl[0])

    # --- TOPMOST SHEET PAN (Tray 1: y=3..8 -> 6px deep 3/4 rectangular tray top!) ---
    cv.rect(5, 3, 26, 8, sl[4])
    cv.box_outline(5, 3, 26, 8, sl[1])
    cv.rect(6, 4, 25, 7, cr[5])
    for cx in (7, 14, 20):
        cv.rect(cx, 3, cx + 3, 4, o[4])
        cv.set(cx + 1, 3, yl[4])
        cv.set(cx + 2, 4, o[2])
        cv.rect(cx, 6, cx + 3, 7, o[4])
        cv.set(cx + 1, 6, yl[4])
        cv.set(cx + 3, 7, o[2])
    cv.hline(5, 26, 8, sl[6])

    # --- 9 SLOTTED SHEET PANS BELOW (Trays 2..10, y=11..39, spaced every 3px with open air gaps!) ---
    tray_ys = [11, 14, 17, 20, 23, 26, 29, 32, 35, 38]
    for idx, ty in enumerate(tray_ys):
        if idx % 3 == 0:
            for px in (7, 12, 17, 21):
                cv.hline(px, px + 2, ty - 1, o[4])
                cv.set(px + 1, ty - 1, yl[4])
        elif idx % 3 == 1:
            for px in (7, 11, 16, 20):
                cv.hline(px, px + 2, ty - 1, ch[6])
                cv.set(px + 1, ty - 1, wd[1])
        else:
            for px in (8, 13, 18, 22):
                cv.hline(px, px + 1, ty - 1, o[5])
                cv.set(px, ty - 2, o[3])

        cv.hline(6, 25, ty, sl[5] if idx % 2 == 0 else sl[6])
        cv.hline(6, 25, ty + 1, sl[2])

    # Form-Class C: Front Vertical Square-Tube Stainless Uprights (x=4..5 and x=26..27, y=5..42)
    cv.vline(4, 5, 42, sl[0])
    cv.vline(5, 5, 42, sl[5])
    cv.vline(26, 5, 42, sl[5])
    cv.vline(27, 5, 42, sl[0])
    # Top side depth bars connecting back post (y=2) to front post (y=5)
    cv.set(5, 3, sl[4])
    cv.set(5, 4, sl[5])
    cv.set(26, 3, sl[4])
    cv.set(26, 4, sl[5])
    # Bottom structural crossbar (y=41..42)
    cv.hline(5, 26, 41, sl[5])
    cv.hline(5, 26, 42, sl[1])

    # --- 4 Swivel Rubber Caster Wheels with Clear 3/4 Depth Offset! ---
    # Back casters (x=7..8 and x=23..24, y=42..44 - higher & distinct steel fork!)
    for wx in (7, 23):
        cv.hline(wx, wx + 1, 42, sl[4])
        cv.rect(wx, 43, wx + 1, 44, ap[3])
        cv.set(wx + 1, 44, ap[1])
    # Front casters (x=4..6 and x=25..27, y=43..46 - lower & brighter fork)
    for wx in (4, 25):
        cv.hline(wx, wx + 2, 43, sl[6])
        cv.rect(wx, 44, wx + 2, 45, ap[3])
        cv.set(wx + 1, 44, sl[4])
        cv.hline(wx, wx + 2, 46, ap[0])

    return cv.save("mo2k-c05-cooling-rack-tray")


# 6. mo2k-c05-dough-mixer-pro (2x2 = 32x32, Class A)
def gen_dough_mixer_pro() -> Path:
    cv = Canvas(2, 2)
    cr = R["cream"]
    sl = R["steel"]
    ap = R["asphalt"]
    wh = R["white"]
    rd = R["red"]
    gr = R["green"]

    # Ground contact shadow
    cv.rect(5, 29, 28, 30, ap[0])
    cv.ellipse_fill(19.5, 28.5, 8.5, 2.2, ap[0])

    # Heavy Cast Cream-Enameled Base Plate (x=4..25, y=24..28)
    cv.rect(4, 24, 25, 28, cr[3])
    cv.box_outline(4, 24, 25, 28, cr[0])
    cv.hline(5, 24, 25, cr[5])
    cv.hline(5, 24, 27, cr[2])
    cv.rect(5, 28, 8, 29, ap[1])
    cv.rect(21, 28, 24, 29, ap[1])

    # Rear/Left Vertical Cream-Enameled Column Pedestal (x=4..13, y=8..25)
    cv.rect(4, 8, 13, 25, cr[4])
    cv.vline(4, 8, 25, cr[0])
    cv.vline(5, 8, 24, cr[6])
    cv.vline(6, 8, 24, cr[5])
    cv.vline(12, 11, 24, cr[2])
    cv.vline(13, 11, 24, cr[1])

    # Class A Overhanging Cream-Enameled Motor Head (x=4..24, y=2..11)
    # 6px deep 3/4 Top Housing Face (y=2..7)
    cv.rect(4, 2, 23, 7, cr[5])
    cv.box_outline(4, 2, 23, 7, cr[0])
    cv.hline(5, 22, 3, cr[6])
    cv.hline(6, 21, 4, cr[6])
    for vx in (7, 9, 11):
        cv.set(vx, 4, cr[2])
    cv.hline(5, 23, 7, wh[6])
    cv.rect(4, 8, 24, 11, cr[3])
    cv.vline(4, 8, 11, cr[0])
    cv.vline(24, 7, 11, cr[0])
    cv.hline(5, 23, 11, cr[1])

    # Industrial Controls on Front-Left of Motor Fascia (x=6..12, y=8..10)
    cv.set(6, 9, gr[4])
    cv.rect(8, 9, 9, 10, rd[4])
    cv.set(11, 9, ap[1])

    # --- Large Cylindrical Stainless Steel Mixing Bowl (x=10..27, y=12..26) ---
    for y in range(15, 27):
        x0 = 10 if y < 25 else 11
        x1 = 27 if y < 25 else 26
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, sl[0])
            elif x <= 12:
                cv.set(x, y, sl[3])
            elif x <= 15:
                cv.set(x, y, sl[5])
            elif x <= 17:
                cv.set(x, y, sl[6])
            elif x <= 21:
                cv.set(x, y, sl[4])
            elif x <= 24:
                cv.set(x, y, sl[3])
            else:
                cv.set(x, y, sl[2])
    cv.hline(12, 25, 26, sl[0])
    cv.rect(27, 17, 28, 19, sl[4])
    cv.vline(29, 16, 20, ap[1])

    # Class A 3/4 Elliptical Mixing Bowl Opening (y=12..17 -> 6px tall ellipse!)
    cv.ellipse_fill(18.5, 14.5, 8.6, 2.8, sl[0])
    cv.ellipse_fill(18.5, 14.5, 7.8, 2.2, sl[5])
    cv.ellipse_fill(18.5, 14.7, 6.8, 1.7, sl[2])

    # Pillowy Mound of Risen Bread Dough inside the Bowl
    cv.ellipse_fill(18.5, 15.1, 5.8, 1.6, cr[5])
    cv.ellipse_fill(17.8, 14.8, 4.3, 1.2, cr[6])
    cv.set(16, 14, wh[6])
    cv.set(17, 14, wh[6])
    cv.set(20, 15, cr[4])

    # Corkscrew Stainless Spiral Dough Hook plunging from motor spindle into dough!
    cv.rect(17, 11, 19, 12, sl[3])  # spindle collar
    cv.set(18, 12, sl[6])
    cv.set(19, 13, sl[5])
    cv.set(18, 14, sl[6])
    cv.set(17, 15, sl[4])

    # Crisp Front Arc of Stainless Bowl Rim
    cv.hline(12, 25, 17, sl[6])
    cv.set(11, 16, sl[5])
    cv.set(26, 16, sl[4])

    return cv.save("mo2k-c05-dough-mixer-pro")


# 7. mo2k-c05-pastry-marble-tbl (3x2 = 48x32, Class A)
def gen_pastry_marble_tbl() -> Path:
    cv = Canvas(3, 2)
    cw = R["coolwhite"]
    wh = R["white"]
    sl = R["steel"]
    ap = R["asphalt"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    yl = R["yellow"]
    o = R["orange"]
    bl = R["blue"]

    # Ground contact shadow
    cv.rect(4, 29, 46, 30, ap[0])
    cv.rect(44, 25, 46, 29, ap[0])

    # Stainless Steel Under-Frame & Legs
    cv.rect(6, 19, 7, 26, sl[1])
    cv.rect(40, 19, 41, 26, sl[1])
    cv.hline(5, 42, 26, sl[3])
    cv.hline(5, 42, 27, sl[1])

    # Two Pull-Out White Commercial Flour & Sugar Ingredient Bins Under Table (y=19..28)
    bins = [
        (8, 23, bl[4]),
        (25, 40, o[4]),
    ]
    for bx0, bx1, tag_c in bins:
        cv.rect(bx0, 19, bx1, 28, cw[4])
        cv.box_outline(bx0, 19, bx1, 28, cw[0])
        cv.hline(bx0 + 1, bx1 - 1, 20, wh[5])
        cv.hline(bx0 + 1, bx1 - 1, 22, cw[2])
        mid = (bx0 + bx1) // 2
        cv.rect(mid - 2, 21, mid + 2, 21, sl[3])
        cv.rect(bx0 + 2, 24, bx0 + 5, 25, tag_c)
        cv.vline(bx0 + 1, 20, 27, wh[6])

    # Front tubular stainless steel legs (x=3..5 and x=42..44, y=18..29)
    for lx in (3, 42):
        cv.rect(lx, 18, lx + 2, 29, sl[4])
        cv.vline(lx, 18, 29, sl[0])
        cv.vline(lx + 1, 18, 28, sl[6])
        cv.vline(lx + 2, 18, 29, sl[1])
        cv.hline(lx, lx + 2, 29, sl[0])

    # --- Class A Cool Carrara White-Marble Slab Tabletop (x=2..45, y=3..15 -> 13px deep!) ---
    cv.rect(2, 3, 45, 15, cw[5])
    cv.box_outline(2, 3, 45, 15, cw[0])
    cv.hline(3, 44, 4, wh[6])
    veins = [
        (5, 7), (6, 7), (7, 8), (8, 8),
        (21, 4), (22, 5), (23, 5),
        (34, 12), (35, 13), (36, 13),
        (11, 13), (12, 14),
    ]
    for vx, vy in veins:
        cv.set(vx, vy, cw[3])
        cv.set(vx + 1, vy, cw[4])

    # Thick 2px Marble Front Slab Edge (y=16..17) + Under-Slab Shadow (y=18)
    cv.hline(3, 44, 16, wh[6])
    cv.hline(3, 44, 17, cw[2])
    cv.hline(2, 45, 18, sl[0])

    # --- Artisan Pastry-Making Details on the Marble Top! ---
    # 1. White flour dusting puffs around dough
    for fx, fy in ((12, 6), (13, 10), (15, 5), (28, 6), (28, 13), (11, 9)):
        cv.set(fx, fy, wh[6])

    # 2. Wooden French Rolling Pin near top-left (x=6..17, y=4..6)
    cv.hline(6, 7, 5, cd[4])
    cv.rect(8, 4, 15, 6, cd[5])
    cv.hline(8, 15, 4, cd[6])
    cv.hline(8, 15, 6, wd[3])
    cv.hline(16, 17, 5, cd[4])

    # 3. Stainless Bench Dough Scraper at front-left (x=6..10, y=11..13)
    cv.rect(6, 12, 10, 13, sl[5])
    cv.hline(6, 10, 11, cd[4])

    # 4. Warm Golden Butter-Laminated Croissant Dough Triangles (x=14..27, y=7..13)
    # 3 distinct cut golden butter-dough triangles side by side on marble!
    # Triangle 1 (pointing down: base x=14..18 at y=8, tip x=16 at y=13)
    for dy in range(6):
        span = max(0, 2 - (dy // 2))
        cv.hline(16 - span, 16 + span, 8 + dy, yl[4] if dy < 4 else o[4])
    # Triangle 2 (pointing up: tip x=20 at y=8, base x=18..22 at y=13)
    for dy in range(6):
        span = dy // 2
        cv.hline(20 - span, 20 + span, 8 + dy, yl[4] if dy < 5 else o[4])
    # Triangle 3 (pointing down: base x=22..26 at y=8, tip x=24 at y=13)
    for dy in range(6):
        span = max(0, 2 - (dy // 2))
        cv.hline(24 - span, 24 + span, 8 + dy, yl[4] if dy < 4 else o[4])

    # 5. Three Freshly Rolled Croissant Crescents on Right (x=30..39, y=7..13)
    for cx, cy in ((30, 7), (30, 11), (35, 9)):
        cv.rect(cx, cy, cx + 3, cy + 2, yl[4])
        cv.hline(cx + 1, cx + 2, cy, yl[5])
        cv.hline(cx, cx + 3, cy + 2, o[4])
        cv.set(cx, cy + 2, o[3])

    # 6. Small Ceramic Bowl of Golden Egg-Wash + Pastry Brush at top-right (x=34..42, y=4..7)
    cv.rect(38, 4, 42, 7, wh[5])
    cv.box_outline(38, 4, 42, 7, cw[1])
    cv.rect(39, 5, 41, 6, o[4])
    cv.set(39, 5, yl[4])
    cv.hline(33, 36, 5, cd[4])
    cv.set(37, 5, yl[4])

    return cv.save("mo2k-c05-pastry-marble-tbl")


# 8. mo2k-c05-bread-slicer (2x2 = 32x32, Class A)
def gen_bread_slicer() -> Path:
    cv = Canvas(2, 2)
    cr = R["cream"]
    sl = R["steel"]
    ap = R["asphalt"]
    o = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    rd = R["red"]
    gr = R["green"]

    # Ground contact shadow
    cv.rect(5, 29, 29, 30, ap[0])
    cv.rect(28, 12, 29, 29, ap[0])

    # Compact Cream-Enameled Commercial Slicer Housing (x=4..26, y=3..28) - STRICT vertical sides!
    cv.rect(4, 3, 26, 28, cr[4])
    cv.box_outline(4, 3, 26, 28, cr[0])

    # Class A 3/4 Cream-Enameled Top Bridge Hood (6px deep: y=3..8)
    cv.rect(5, 4, 25, 8, cr[5])
    cv.hline(5, 25, 4, cr[6])
    cv.hline(5, 25, 8, wh[6])
    cv.hline(5, 25, 9, cr[1])

    # Top-left power switches
    cv.set(6, 6, gr[4])
    cv.set(8, 6, rd[4])

    # Side Cream Pillar Cheeks framing central stainless throat (x=5..7 and x=23..25, y=10..21)
    cv.rect(5, 10, 7, 21, cr[4])
    cv.vline(5, 10, 21, cr[6])
    cv.vline(7, 10, 21, cr[2])
    cv.rect(23, 10, 25, 21, cr[3])
    cv.vline(23, 10, 21, cr[2])

    # Side Manual Pull-Lever on Right (x=27..28, y=7..18) with Red Ball Knob
    cv.vline(27, 10, 18, sl[4])
    cv.set(26, 17, sl[2])
    cv.rect(27, 7, 28, 9, rd[3])
    cv.set(27, 7, rd[5])

    # Central Brushed-Stainless Chute & Reciprocating Blade Throat (x=8..22, y=10..21)
    cv.rect(8, 10, 22, 21, sl[2])
    for bx in range(9, 22):
        cv.vline(bx, 10, 15, sl[6] if bx % 2 == 0 else sl[1])
    cv.rect(7, 17, 23, 21, sl[4])
    cv.hline(7, 23, 21, sl[6])

    # Small stack of kraft/clear bread packaging bags on left of tray (x=8..9, y=18..20)
    cv.rect(8, 18, 9, 20, R["coolwhite"][5])

    # --- Freshly Sliced Golden Square Pullman Milk-Bread Loaf (식빵) on the Front Chute! ---
    cv.rect(11, 13, 21, 20, o[3])
    cv.hline(11, 21, 13, yl[4])
    cv.hline(11, 21, 14, o[4])
    # Front square slice face showing soft fluffy white milk-bread crumb!
    cv.rect(12, 17, 20, 19, wh[6])
    cv.hline(12, 20, 19, cr[5])
    # Crisp vertical slice kerf lines across top crust & top rim of front slice!
    for sx in (13, 15, 17, 19):
        cv.vline(sx, 13, 16, o[1])

    # Lower Cream-Enameled Crumb Drawer Base (y=22..27)
    cv.hline(5, 25, 22, cr[1])
    cv.rect(5, 23, 25, 27, cr[3])
    cv.vline(5, 23, 27, cr[5])
    cv.box_outline(8, 23, 22, 26, cr[2])
    cv.hline(13, 17, 25, sl[6])
    cv.rect(5, 28, 7, 29, ap[1])
    cv.rect(23, 28, 25, 29, ap[1])

    return cv.save("mo2k-c05-bread-slicer")


# 9. mo2k-c05-proofer-cabinet (2x3 = 32x48, Class A)
def gen_proofer_cabinet() -> Path:
    cv = Canvas(2, 3)
    sl = R["steel"]
    ap = R["asphalt"]
    gl = R["glass"]
    cw = R["coolwhite"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    o = R["orange"]

    # Ground contact shadow
    cv.rect(5, 45, 29, 46, ap[0])
    cv.rect(28, 10, 29, 45, ap[0])

    # Tall Brushed-Stainless Proofer Cabinet Body (x=3..27, y=2..42) - STRICT vertical sides!
    cv.rect(3, 2, 27, 42, sl[4])
    cv.box_outline(3, 2, 27, 42, sl[0])

    # Class A 3/4 Brushed-Steel Top Roof (7px deep: y=3..8) with crisp panel bevel & bright front lip
    cv.rect(4, 3, 26, 7, sl[4])
    cv.box_outline(4, 3, 26, 7, sl[5])
    cv.hline(5, 25, 3, sl[5])
    # Top humidity vent/sensor module on roof (x=12..18, y=4..6)
    cv.rect(12, 4, 18, 6, sl[3])
    cv.hline(12, 18, 4, sl[6])
    cv.hline(12, 18, 6, sl[1])
    # Unmistakable 1px bright front roof edge (y=8) + 1px overhang shadow (y=9)
    cv.hline(4, 26, 8, sl[6])
    cv.hline(4, 26, 9, sl[1])

    # Upper Control Fascia Header (x=4..26, y=10..13)
    cv.rect(4, 10, 26, 13, sl[2])
    cv.vline(4, 10, 13, sl[5])
    cv.rect(8, 11, 22, 12, ap[0])
    cv.hline(9, 12, 11, tl[5])
    cv.set(10, 12, tl[4])
    cv.hline(15, 18, 11, o[5])
    cv.set(17, 12, o[4])
    cv.set(21, 11, R["green"][4])
    cv.hline(4, 26, 14, sl[0])

    # Full-Height Insulated Glass Door (x=5..25, y=15..41)
    cv.rect(5, 15, 25, 41, sl[4])
    cv.box_outline(5, 15, 25, 41, sl[1])
    cv.vline(5, 15, 41, sl[5])
    cv.vline(24, 25, 31, sl[6])
    cv.vline(25, 25, 31, sl[1])
    for hy in (18, 37):
        cv.rect(4, hy, 5, hy + 2, sl[5])

    # --- Misted Warm Humid Glass Interior Window (x=7..22, y=17..39) ---
    cv.rect(7, 17, 22, 39, gl[2])
    cv.box_outline(7, 17, 22, 39, sl[1])
    cv.rect(8, 18, 21, 37, gl[3])

    # 6 Horizontal Proofing Trays loaded with Plump Pale-Ivory Risen Dough Balls!
    tray_ys = [20, 23, 26, 29, 32, 35]
    for ty in tray_ys:
        cv.hline(8, 21, ty, sl[4])
        for dx in (9, 13, 17):
            cv.hline(dx, dx + 2, ty - 1, cr[6])
            cv.set(dx + 1, ty - 2, wh[6])

    # Bottom Stainless Water Humidity Pan (y=38)
    cv.hline(9, 20, 38, gl[5])
    cv.hline(8, 21, 39, sl[4])

    # Soft Warm Condensation Mist & Diagonal Glass Fog Streaks
    mist_pixels = [
        (9, 18), (10, 18), (8, 19), (9, 19),
        (18, 21), (19, 21), (17, 22), (18, 22),
        (11, 27), (12, 27), (10, 28),
        (19, 33), (20, 33), (18, 34), (19, 34),
        (8, 36), (9, 37), (10, 37), (15, 37), (16, 37), (20, 37),
    ]
    for mx, my in mist_pixels:
        cv.set(mx, my, gl[6])
    for mx, my in ((11, 18), (16, 23), (13, 28), (11, 36), (17, 36)):
        cv.set(mx, my, cw[5])

    # Locking Casters at Base (y=43..45)
    for cx in (4, 23):
        cv.rect(cx, 43, cx + 2, 45, ap[1])
        cv.hline(cx, cx + 2, 43, sl[4])
    cv.hline(7, 22, 43, ap[0])

    return cv.save("mo2k-c05-proofer-cabinet")


# 10. mo2k-c05-tray-tong-station (1x2 = 16x32, Form-Class C Open Entrance Stand!)
def gen_tray_tong_station() -> Path:
    cv = Canvas(1, 2)
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]
    sl = R["steel"]
    kn = R["kinari"]

    # Ground contact shadow
    cv.hline(3, 14, 30, R["asphalt"][0])
    cv.set(14, 29, R["asphalt"][0])

    # Back legs depth cue at bottom (x=4, x=11, y=25..28)
    cv.vline(4, 25, 28, wd[1])
    cv.vline(11, 25, 28, wd[1])

    # Vertical slim oak side posts (x=2..3 and x=12..13, y=2..29) - STRICT vertical lines!
    for px in (2, 12):
        cv.vline(px, 2, 29, wd[0])
        cv.vline(px + 1, 2, 29, cd[5] if px == 2 else cd[3])
    cv.vline(3, 3, 29, cd[4])
    cv.vline(13, 2, 29, wd[0])

    # Top Wooden Crossbar with 3px 3/4 Top Thickness (y=2..4) + Stainless Tong Rod (y=5)
    cv.hline(3, 12, 2, cd[5])
    cv.hline(3, 12, 3, cd[6])
    cv.hline(3, 12, 4, wd[2])
    cv.hline(4, 11, 5, sl[4])

    # --- 3 Gleaming Stainless Steel Bakery Tongs Hanging in Open Air (y=5..10)! ---
    for tx in (5, 8, 10):
        cv.set(tx, 5, sl[6])
        cv.vline(tx, 6, 9, sl[6])
        if tx < 10:
            cv.vline(tx + 1, 6, 9, sl[3])

    # --- Middle Shelf: Stack of Wooden Bread Trays with 5px Deep 3/4 Top Face (y=11..19)! ---
    cv.rect(3, 11, 12, 15, cd[5])
    cv.box_outline(3, 11, 12, 15, wd[1])
    cv.rect(4, 12, 11, 14, cr[6])
    cv.hline(5, 10, 12, wh[6])
    cv.hline(3, 12, 15, cd[6])
    cv.hline(3, 12, 16, wd[2])
    cv.hline(3, 12, 17, cd[4])
    cv.hline(3, 12, 18, wd[2])
    cv.hline(3, 12, 19, cd[4])
    cv.hline(3, 12, 20, wd[0])

    # --- Lower Open Shelf (y=22..26): Parchment Wax-Paper Dispenser Box ---
    cv.hline(4, 11, 26, cd[3])
    cv.hline(4, 11, 27, wd[1])
    cv.rect(4, 23, 11, 25, kn[3])
    cv.hline(4, 11, 23, kn[5])
    cv.hline(6, 9, 22, wh[6])
    cv.set(7, 21, cr[6])
    cv.set(8, 21, wh[6])

    # Front open feet caps (y=29)
    cv.hline(2, 3, 29, wd[0])
    cv.hline(12, 13, 29, wd[0])

    return cv.save("mo2k-c05-tray-tong-station")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render crisp 4x nearest-neighbor visual QA sheet with dark checkerboard cells & labels."""
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        draw.rectangle([x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6], fill=(36, 40, 52, 255), outline=(68, 76, 96, 255))
        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 28, x0 + cell_w - 12, y0 + cell_h - 12
        for cy in range(sy0, sy1, 8):
            for cx in range(sx0, sx1, 8):
                chk = (44, 49, 64, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (38, 42, 55, 255)
                draw.rectangle([cx, cy, min(cx + 7, sx1), min(cy + 7, sy1)], fill=chk)

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        label = f"{idx + 1}. {p.stem.replace('mo2k-c05-', '')} ({w}x{h})"
        draw.text((x0 + 12, y0 + 11), label, fill=(235, 240, 248, 255))

        up = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_bread_rack_wood,
        gen_bread_island_tbl,
        gen_baguette_basket,
        gen_deck_oven_3tier,
        gen_cooling_rack_tray,
        gen_dough_mixer_pro,
        gen_pastry_marble_tbl,
        gen_bread_slicer,
        gen_proofer_cabinet,
        gen_tray_tong_station,
    ]
    paths = [fn() for fn in generators]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR} and preview {preview}")


if __name__ == "__main__":
    main()
