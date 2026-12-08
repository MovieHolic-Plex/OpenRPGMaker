#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c12_transit_airport — Batch c12_b10 (여행·수하물·이동 소품 비네트 10종)

100% locked to fable-city.json (pv=0, av=0, pure black #000000 = 0px).
Strictly follows Form-Class A/B/C physical-depth 3/4 orthographic projection rules.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

with PALETTE_PATH.open("r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)

RAMPS: dict[str, list[str]] = PAL_DATA["ramps"]


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


ALLOWED_RGB: set[tuple[int, int, int]] = set()
C: dict[str, list[tuple[int, int, int, int]]] = {}
for rname, hex_list in RAMPS.items():
    C[rname] = []
    for hx in hex_list:
        rgba = hex_to_rgba(hx)
        assert rgba[:3] != (0, 0, 0), f"Pure black found in palette: {hx}"
        ALLOWED_RGB.add(rgba[:3])
        C[rname].append(rgba)

TRANSPARENT = (0, 0, 0, 0)
SHADOW = C["pavement"][0]      # #2a2640
SHADOW_DEEP = C["asphalt"][0]  # #1c1a2c


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                assert col[:3] in ALLOWED_RGB, f"Illegal color {col}"
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y0, col)
            self.set(x, y1, col)
        for y in range(y0, y1 + 1):
            self.set(x0, y, col)
            self.set(x1, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def shadow_oval(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] = SHADOW) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(1.0, (x1 - x0 + 1) / 2.0)
        ry = max(1.0, (y1 - y0 + 1) / 2.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.05:
                    self.set_if_empty(x, y, col)

    def verify(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Non-binary alpha at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"


# ---------------------------------------------------------------------------
# 1. mo2k-c12-suitcase-trio (2x2 = 32x32, Class A)
# Cluster of 3 stylish sticker-covered polycarbonate rolling suitcases
# in mustard, navy, and cream with telescoping handles
# ---------------------------------------------------------------------------
def draw_suitcase_trio() -> Image.Image:
    cv = Canvas(32, 32)
    nv = C["navy"]
    cr = C["cream"]
    yl = C["yellow"]
    st = C["steel"]
    kr = C["kuro"]
    ch = C["cha"]
    rd = C["red"]
    tl = C["teal"]
    bl = C["blue"]
    pk = C["pink"]
    wh = C["white"]
    gn = C["green"]

    # Ground shadow under trio
    cv.rect(4, 27, 29, 29, SHADOW)
    cv.rect(8, 29, 23, 30, SHADOW)
    cv.hline(10, 22, 31, SHADOW)

    # --- A) Back-Left Large Navy Polycarbonate Suitcase (x=2..14, y=6..27) ---
    # Telescoping handle (x=5..11, y=1..5)
    cv.hline(5, 11, 1, kr[1])
    cv.hline(6, 10, 2, kr[2])
    cv.vline(6, 2, 5, st[5])
    cv.vline(10, 2, 5, st[3])
    # Top 3/4 plane (5px deep: y=6..10) - strict vertical outer sides x=2..14
    cv.rect(2, 6, 14, 10, nv[3])
    cv.rect_outline(2, 6, 14, 10, nv[0])
    cv.hline(3, 13, 7, nv[4])
    cv.hline(3, 10, 8, nv[4])
    # Top recessed carry handle
    cv.hline(6, 10, 8, kr[1])
    cv.set(6, 7, st[4])
    cv.set(10, 7, st[4])
    # Corner bumpers + 1px bright front rim (y=10)
    cv.set(2, 6, kr[1]); cv.set(14, 6, kr[1])
    cv.hline(3, 13, 10, nv[5])
    cv.set(2, 10, kr[2]); cv.set(14, 10, kr[2])
    # 1px eave / zipper seam (y=11)
    cv.hline(2, 14, 11, nv[0])
    cv.hline(3, 13, 11, nv[1])
    cv.set(5, 11, st[5]); cv.set(6, 11, st[4])  # zipper pulls
    # Front polycarbonate ribbed face (y=12..25)
    cv.rect(2, 12, 14, 25, nv[2])
    cv.vline(2, 12, 25, nv[0])
    cv.vline(14, 12, 25, nv[0])
    cv.hline(2, 14, 25, nv[0])
    # Left lit sheen + polycarbonate horizontal ribs
    cv.vline(3, 12, 24, nv[3])
    for ry in (14, 17, 20, 23):
        cv.hline(3, 13, ry, nv[3])
        cv.hline(4, 13, ry + 1, nv[1])
    # Stickers on Navy suitcase:
    # Red-white airline routing tag + yellow sun sticker + cyan triangle decal
    cv.rect(4, 13, 6, 15, wh[6])
    cv.hline(4, 6, 13, rd[3])
    cv.rect(4, 19, 6, 21, yl[4])
    cv.set(5, 20, rd[3])
    cv.rect(5, 22, 7, 23, tl[4])
    # Wheels (y=26..27)
    cv.rect(3, 26, 4, 27, kr[0]); cv.set(3, 26, st[4])
    cv.rect(11, 26, 12, 27, kr[0]); cv.set(11, 26, st[4])

    # --- B) Back-Right Medium Cream Leather-Strapped Suitcase (x=17..29, y=7..27) ---
    # Telescoping handle (x=21..25, y=3..6)
    cv.hline(21, 25, 3, ch[2])
    cv.hline(22, 24, 3, ch[4])
    cv.vline(21, 4, 6, st[5])
    cv.vline(25, 4, 6, st[3])
    # Top 3/4 plane (5px deep: y=7..11) - strict vertical outer sides x=17..29
    cv.rect(17, 7, 29, 11, cr[4])
    cv.rect_outline(17, 7, 29, 11, cr[0])
    cv.hline(18, 28, 8, cr[5])
    cv.hline(18, 25, 9, cr[5])
    # Leather corner guards & top handle
    cv.rect(17, 7, 18, 8, ch[3]); cv.rect(28, 7, 29, 8, ch[2])
    cv.hline(22, 24, 9, ch[3])
    # 1px bright front rim (y=11) + leather straps crossing rim
    cv.hline(18, 28, 11, cr[6])
    cv.set(17, 11, ch[3]); cv.set(29, 11, ch[2])
    # 1px eave / frame band (y=12)
    cv.hline(17, 29, 12, cr[1])
    cv.set(20, 12, yl[4]); cv.set(26, 12, yl[4])  # brass clasps
    # Front shell (y=13..26)
    cv.rect(17, 13, 29, 26, cr[4])
    cv.vline(17, 13, 26, cr[0])
    cv.vline(29, 13, 26, cr[0])
    cv.hline(17, 29, 26, cr[0])
    cv.vline(28, 13, 25, cr[2])  # right shade
    cv.vline(18, 13, 25, cr[5])  # left highlight
    # Two vertical tan leather belt straps with brass buckles
    for sx in (20, 26):
        cv.vline(sx, 8, 25, ch[3])
        cv.set(sx, 11, ch[4])
        cv.set(sx, 18, yl[4])  # gold buckle
    # Travel stickers on Cream suitcase (pink blossom, blue globe, green badge)
    cv.rect(22, 14, 24, 16, bl[3]); cv.set(23, 15, gn[4])
    cv.rect(23, 19, 24, 20, pk[3]); cv.set(22, 20, pk[4])
    cv.rect(22, 22, 24, 23, rd[3]); cv.set(23, 22, wh[6])
    # Wheels (y=27..28)
    cv.rect(18, 27, 19, 28, kr[0]); cv.set(18, 27, st[4])
    cv.rect(27, 27, 28, 28, kr[0]); cv.set(27, 27, st[3])

    # --- C) Front-Center Cabin Mustard-Gold Polycarbonate Carry-On (x=9..21, y=12..29) ---
    # Telescoping chrome handle rising behind/above top (x=13..17, y=8..11)
    cv.hline(13, 17, 8, kr[1])
    cv.hline(14, 16, 8, kr[3])
    cv.vline(13, 9, 11, st[5])
    cv.vline(17, 9, 11, st[3])
    # Top 3/4 plane (5px deep: y=12..16) - strict vertical outer sides x=9..21
    cv.rect(9, 12, 21, 16, yl[3])
    cv.rect_outline(9, 12, 21, 16, yl[0])
    cv.hline(10, 20, 13, yl[4])
    cv.hline(10, 18, 14, yl[4])
    cv.hline(13, 17, 14, kr[1])  # top carry grip
    # 1px bright front rim (y=16)
    cv.hline(10, 20, 16, yl[5])
    cv.set(9, 16, kr[1]); cv.set(21, 16, kr[1])
    # 1px eave / zipper + TSA lock band (y=17)
    cv.hline(9, 21, 17, yl[1])
    cv.set(9, 17, yl[0]); cv.set(21, 17, yl[0])
    cv.set(15, 17, kr[1]); cv.set(14, 17, rd[3])  # red TSA diamond
    # Front polycarbonate face (y=18..28)
    cv.rect(9, 18, 21, 28, yl[3])
    cv.vline(9, 18, 28, yl[0])
    cv.vline(21, 18, 28, yl[0])
    cv.hline(9, 21, 28, yl[0])
    cv.vline(10, 18, 27, yl[4])
    cv.vline(20, 18, 27, yl[2])
    # Molded horizontal ribs
    for ry in (20, 23, 26):
        cv.hline(11, 19, ry, yl[4])
        cv.hline(11, 19, ry + 1, yl[2])
    # Hanging white barcode bag tag + vibrant travel stickers
    cv.rect(11, 17, 12, 21, wh[6])
    cv.set(11, 19, kr[1]); cv.set(12, 20, bl[3])
    # Stickers: airline wing decal (navy/white), red heart/flag, teal stamp
    cv.rect(16, 19, 18, 20, nv[2]); cv.set(17, 19, wh[6])
    cv.rect(13, 22, 14, 23, rd[3]); cv.set(14, 22, wh[6])
    cv.rect(17, 24, 19, 25, tl[3]); cv.set(18, 24, tl[5])
    # Dark corner wheel housings & dual spinner casters (y=29..30)
    cv.rect(10, 29, 11, 30, kr[0]); cv.set(10, 29, st[5])
    cv.rect(19, 29, 20, 30, kr[0]); cv.set(19, 29, st[4])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c12-lost-luggage-st (2x2 = 32x32, Class C)
# Traveler waiting pile: hiking backpack, hard-shell acoustic guitar case,
# and small wheeled cabin duffel
# ---------------------------------------------------------------------------
def draw_lost_luggage_st() -> Image.Image:
    cv = Canvas(32, 32)
    tl = C["teal"]
    og = C["orange"]
    kr = C["kuro"]
    st = C["steel"]
    ch = C["cha"]
    rd = C["red"]
    nv = C["navy"]
    cr = C["cream"]
    yl = C["yellow"]
    bl = C["blue"]
    wh = C["white"]

    # Ground shadow
    cv.rect(3, 27, 29, 29, SHADOW)
    cv.rect(8, 29, 27, 30, SHADOW)
    cv.hline(10, 25, 31, SHADOW)

    # --- A) Back-Right Hard-Shell Acoustic Guitar Case (x=16..30, y=1..28) ---
    # Warm oxblood/dark-walnut Tolex guitar hard-case with arched lid & brass latches
    dw = C["darkwood"]
    # Headstock top (x=20..25, y=1..6) with tuning-peg flare & 3/4 top edge
    cv.rect(20, 1, 25, 6, dw[3])
    cv.rect_outline(20, 1, 25, 6, dw[0])
    cv.hline(21, 24, 2, ch[4])   # 3/4 top bevel highlight
    cv.hline(21, 24, 3, dw[4])
    cv.set(19, 3, dw[2]); cv.set(26, 3, dw[1])  # headstock ear flares
    cv.set(25, 5, yl[4])         # upper brass latch
    # Slim neck shaft (x=21..24, y=7..12)
    cv.rect(21, 7, 24, 12, dw[3])
    cv.vline(21, 7, 12, dw[0]); cv.vline(24, 7, 12, dw[0])
    cv.vline(22, 7, 12, dw[5])   # neck ridge sheen
    # Molded leather side carry handle on neck (x=25..26, y=9..12)
    cv.vline(25, 9, 12, ch[4]); cv.set(26, 10, ch[3]); cv.set(26, 11, ch[3])
    # Dreadnought Upper Bout (x=17..28, y=13..17)
    cv.rect(18, 13, 27, 17, dw[3])
    cv.vline(17, 14, 17, dw[0]); cv.vline(28, 14, 17, dw[0])
    cv.hline(18, 27, 13, dw[0])
    cv.hline(19, 26, 14, ch[4])  # 3/4 upper bout shoulder highlight
    cv.rect(18, 15, 25, 17, dw[4])
    cv.vline(27, 14, 17, st[4])  # chrome valence rim on right
    # Dreadnought C-Waist (x=19..26, y=18..19)
    cv.rect(19, 18, 26, 19, dw[3])
    cv.vline(18, 18, 19, dw[0]); cv.vline(27, 18, 19, dw[0])
    cv.vline(26, 18, 19, st[4])
    cv.set(26, 18, yl[5])        # waist brass latch
    # Wide Dreadnought Lower Bout (x=16..30, y=20..28)
    cv.rect(17, 20, 29, 28, dw[3])
    cv.vline(16, 21, 27, dw[0]); cv.vline(30, 21, 27, dw[0])
    cv.hline(17, 29, 20, dw[0]); cv.hline(17, 29, 28, dw[0])
    cv.hline(18, 28, 21, ch[4])  # lower bout shoulder highlight
    cv.rect(18, 22, 26, 26, dw[4])  # arched acoustic lid dome
    cv.vline(29, 21, 27, st[4])     # silver valence edge
    cv.set(29, 23, yl[5]); cv.set(29, 26, yl[4])  # dual lower brass latches
    # Guitar case stickers: red/white FRAGILE + gold tour star decal
    cv.rect(23, 15, 26, 16, rd[3]); cv.hline(24, 25, 15, wh[6])
    cv.rect(25, 23, 27, 25, yl[4]); cv.set(26, 24, og[4])

    # --- B) Left Hiking / Trekking Backpack (x=2..15, y=4..28) ---
    # Rolled orange foam sleeping pad strapped on top (x=4..14, y=4..7)
    cv.rect(4, 4, 14, 7, og[3])
    cv.hline(5, 13, 4, og[0]); cv.hline(5, 13, 7, og[1])
    cv.vline(4, 5, 6, og[0]); cv.vline(14, 5, 6, og[0])
    cv.hline(5, 13, 5, og[5])  # sunlit roll top
    cv.hline(5, 12, 6, og[4])
    cv.set(13, 5, og[2]); cv.set(13, 6, og[1])  # roll spiral end
    # Two dark webbing straps around roll
    cv.vline(7, 4, 7, kr[1]); cv.vline(11, 4, 7, kr[1])
    # Pack top brain lid (x=4..14, y=8..12)
    cv.rect(4, 8, 14, 12, tl[3])
    cv.vline(4, 8, 12, tl[0]); cv.vline(14, 8, 12, tl[0])
    cv.hline(5, 13, 8, tl[4])
    cv.hline(5, 11, 9, tl[5])
    cv.hline(5, 13, 12, tl[1])  # brain lid overhang seam
    # Main backpack body (x=3..14, y=13..25)
    cv.rect(3, 13, 14, 25, tl[2])
    cv.vline(3, 13, 25, tl[0]); cv.vline(14, 13, 25, tl[0])
    cv.vline(4, 13, 24, tl[3])
    # Front zippered pouch + compression straps & silver buckles
    cv.rect(5, 15, 12, 22, tl[3])
    cv.hline(5, 12, 15, tl[4])
    cv.vline(7, 12, 23, kr[1]); cv.set(7, 14, st[5])
    cv.vline(11, 12, 23, kr[1]); cv.set(11, 14, st[5])
    # Yellow carabiner / luggage tag hanging from loop
    cv.set(9, 16, yl[4]); cv.set(9, 17, yl[5])
    # Left mesh side pocket with blue water bottle (x=2..3, y=17..24)
    cv.rect(2, 17, 3, 20, bl[4]); cv.set(2, 16, wh[6])  # bottle cap
    cv.rect(2, 21, 3, 24, kr[2])  # mesh pocket
    # Tan leather/suede reinforced bottom boot (x=3..14, y=25..28)
    cv.rect(4, 25, 13, 28, ch[3])
    cv.hline(4, 13, 28, ch[0])
    cv.vline(3, 25, 27, ch[0]); cv.vline(14, 25, 27, ch[0])
    cv.hline(5, 10, 25, ch[4])  # leather patch diamond/highlight

    # --- C) Front-Center Small Wheeled Cabin Duffel (x=9..24, y=20..30) ---
    # Rounded crimson-and-navy cylindrical duffel resting across foreground
    cv.rect(10, 20, 23, 29, rd[2])
    cv.hline(11, 22, 19, rd[0])
    cv.hline(10, 23, 30, kr[0])
    cv.vline(9, 21, 29, rd[0])
    cv.vline(24, 21, 29, kr[0])
    # Top 3/4 rounded barrel highlight (y=20..23)
    cv.hline(11, 22, 20, rd[4])
    cv.hline(10, 22, 21, rd[3])
    cv.hline(10, 21, 22, rd[3])
    # Top zipper track + silver sliders
    cv.hline(11, 22, 20, kr[1])
    cv.set(15, 20, st[5]); cv.set(16, 20, st[6])
    cv.hline(11, 22, 21, rd[4])
    # Navy end caps + cream sporty webbing carry straps
    cv.rect(10, 22, 11, 29, nv[1])
    cv.rect(22, 22, 23, 29, nv[1])
    for wx in (13, 19):
        cv.vline(wx, 20, 29, cr[5])
        cv.set(wx, 28, cr[3])
    # Arched carry grip on top
    cv.hline(14, 18, 19, kr[1])
    # Hanging white "LOST / CLAIM" paper tag
    cv.rect(15, 23, 17, 26, wh[6])
    cv.set(16, 24, rd[3]); cv.set(16, 25, kr[2])
    # Right wheeled end-housing (x=23..24, y=27..30)
    cv.rect(23, 28, 24, 30, kr[0])
    cv.set(23, 29, st[4])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c12-taxi-dispatch-ph (2x3 = 32x48, Class B)
# Sleek tourist-hub interactive city-guide and taxi-call totem
# with glowing colorful city map
# ---------------------------------------------------------------------------
def draw_taxi_dispatch_ph() -> Image.Image:
    cv = Canvas(32, 48)
    kr = C["kuro"]
    st = C["steel"]
    nv = C["navy"]
    yl = C["yellow"]
    og = C["orange"]
    gl = C["glass"]
    tl = C["teal"]
    gn = C["green"]
    fl = C["foliage"]
    rd = C["red"]
    wh = C["white"]
    cr = C["cream"]
    bl = C["blue"]

    # Ground shadow (bottom-right)
    cv.rect(6, 44, 28, 46, SHADOW)
    cv.hline(8, 27, 47, SHADOW)

    # --- Top 3/4 Canopy Cap (Class B top thickness: 5px deep y=2..6, x=6..25) ---
    # Strict vertical outer edges x=6..25
    cv.rect(6, 2, 25, 6, kr[3])
    cv.rect_outline(6, 2, 25, 6, kr[0])
    # Solar/glass top insert on roof plane
    cv.rect(8, 3, 23, 5, nv[2])
    cv.hline(8, 22, 3, gl[4])
    cv.set(9, 4, gl[5]); cv.set(10, 4, gl[4])
    # Top amber taxi beacon dome on left-top corner (x=8..11, y=1..2)
    cv.hline(8, 11, 1, yl[4]); cv.set(9, 1, yl[5])
    # 1px bright metallic front edge (y=6) + 1px eave shadow (y=7)
    cv.hline(7, 24, 6, st[5])
    cv.hline(6, 25, 7, kr[0])

    # --- Main Totem Body Frame (x=6..25, y=8..42, strictly vertical sides!) ---
    cv.rect(6, 8, 25, 42, kr[2])
    cv.vline(6, 8, 42, kr[0])
    cv.vline(25, 8, 42, kr[0])
    cv.vline(7, 8, 42, st[3])   # left brushed aluminum vertical trim
    cv.vline(24, 8, 42, kr[1])  # right shaded trim

    # --- Illuminated Header Fascia (x=8..23, y=8..13) ---
    # Left: Bright Taxi-Yellow "TAXI" badge (x=8..16, y=9..12)
    cv.rect(8, 9, 16, 12, yl[4])
    cv.hline(8, 16, 9, yl[5])
    # Tiny pixel taxi cab front/checker motif in dark kuro
    for cx in (9, 11, 13, 15):
        cv.set(cx, 12, kr[0])
    cv.hline(10, 14, 10, kr[0])
    cv.set(12, 11, kr[0])
    # Right: Tourist "i" Info Glowing Blue Badge (x=17..23, y=9..12)
    cv.rect(17, 9, 23, 12, bl[3])
    cv.hline(17, 23, 9, bl[4])
    cv.set(20, 9, wh[6])       # dot of 'i'
    cv.vline(20, 11, 12, wh[6])  # stem of 'i'

    # --- Slim-Bezel Glowing Interactive City Map Screen (x=8..23, y=14..31) ---
    cv.rect(8, 14, 23, 31, kr[0])   # 1px dark glass bezel
    cv.rect(9, 15, 22, 30, nv[1])   # map base canvas
    # Green city parks on map
    cv.rect(10, 16, 13, 19, fl[4])
    cv.set(11, 17, gn[4])
    cv.rect(19, 21, 21, 24, fl[3])
    # Winding cyan river diagonally across map
    for rx, ry in [(9, 22), (10, 22), (11, 21), (12, 21), (13, 20), (14, 20),
                   (15, 20), (16, 19), (17, 19), (18, 18), (19, 18), (20, 17), (21, 17), (22, 16)]:
        cv.set(rx, ry, gl[5])
        if ry + 1 <= 26:
            cv.set(rx, ry + 1, gl[3])
    # Major arterial city roads (cream/gold grid lines)
    cv.vline(15, 15, 26, cr[5])
    cv.hline(9, 22, 23, cr[5])
    cv.vline(19, 15, 26, cr[4])
    # Orange metro transit route line + station dots
    cv.hline(10, 21, 18, og[4])
    cv.set(12, 18, wh[6]); cv.set(15, 18, wh[6]); cv.set(19, 18, wh[6])
    # Red "YOU ARE HERE" pin marker in center (x=15, y=20..22)
    cv.set(15, 20, rd[4]); cv.set(15, 21, rd[3]); cv.set(15, 19, wh[6])
    # Bottom touchscreen UI action buttons (y=27..29):
    # [TAXI CALL] yellow button (x=10..15, y=27..29)
    cv.rect(10, 27, 15, 29, yl[4])
    cv.hline(10, 15, 27, yl[5])
    cv.hline(11, 14, 28, kr[1])
    # [GUIDE] cyan button (x=17..21, y=27..29)
    cv.rect(17, 27, 21, 29, tl[4])
    cv.hline(17, 21, 27, tl[5])
    cv.hline(18, 20, 28, nv[0])

    # --- Physical Taxi-Call Console Ledge & Speaker/Reader (y=32..38) ---
    # 2px stepped stainless console shelf (y=32..33)
    cv.hline(7, 24, 32, st[5])
    cv.hline(7, 24, 33, st[3])
    # Physical hardware controls (y=34..38)
    cv.rect(8, 34, 23, 38, kr[1])
    # Big glowing yellow/orange physical "CALL TAXI" domed button (x=9..12, y=35..37)
    cv.rect(9, 35, 12, 37, yl[4])
    cv.set(9, 35, yl[5]); cv.set(12, 37, og[3])
    # Cyan contactless IC/NFC tap pad (x=14..17, y=35..37)
    cv.rect(14, 35, 17, 37, gl[3])
    cv.set(15, 36, gl[6]); cv.set(16, 36, tl[4])
    # Thermal queue-ticket printer slot with white paper stub (x=19..22, y=35..37)
    cv.hline(19, 22, 35, kr[0])
    cv.rect(20, 36, 21, 37, wh[6])

    # --- Lower Taxi Checker Accent & Heavy Flanged Base Plinth (y=39..45) ---
    # Iconic taxi yellow-and-dark checker stripe at y=40
    for tx in range(8, 24):
        cv.set(tx, 40, yl[4] if tx % 2 == 0 else kr[0])
    # 3px 3/4 Flanged Steel Baseplate (x=5..26, y=42..45)
    cv.rect(5, 42, 26, 45, st[3])
    cv.rect_outline(5, 42, 26, 45, kr[0])
    cv.hline(6, 25, 43, st[5])  # 3/4 base top bevel
    cv.set(7, 44, st[1]); cv.set(24, 44, st[1])  # anchor bolts

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c12-luggage-scale-ap (2x2 = 32x32, Class A)
# Airport lobby check-in stainless luggage weighing scale platform
# with upright LED weight column reading 21.4kg
# ---------------------------------------------------------------------------
def draw_luggage_scale_ap() -> Image.Image:
    cv = Canvas(32, 32)
    st = C["steel"]
    kr = C["kuro"]
    gn = C["green"]
    yl = C["yellow"]
    bl = C["blue"]
    wh = C["white"]
    asph = C["asphalt"]

    # Ground shadow
    cv.rect(4, 28, 29, 30, SHADOW)
    cv.hline(6, 28, 31, SHADOW)

    # --- A) Upright Digital LED Readout Head & Column (Class A) ---
    # Head box (x=7..24, y=1..12) - strictly vertical sides x=7 & x=24
    # 5px 3/4 Top Plane (y=1..5)
    cv.rect(7, 1, 24, 5, st[4])
    cv.rect_outline(7, 1, 24, 5, kr[0])
    cv.hline(8, 23, 2, st[5])
    cv.hline(8, 20, 3, st[5])
    # Green status beacon jewel on top-right of head
    cv.rect(21, 2, 22, 3, gn[4]); cv.set(21, 2, gn[5])
    # 1px bright specular front edge (y=5)
    cv.hline(8, 23, 5, st[6])
    # 1px eave shadow (y=6) + Front LED Display Housing (y=6..12)
    cv.rect(7, 6, 24, 12, st[2])
    cv.vline(7, 6, 12, kr[0]); cv.vline(24, 6, 12, kr[0])
    cv.hline(7, 24, 12, kr[0])
    cv.hline(8, 23, 6, st[1])
    # Dark LED screen window (x=9..22, y=7..11)
    cv.rect(9, 7, 22, 11, kr[0])
    # Crisp glowing green pixel readout "21.4" + amber "kg" dot
    # '2' at x=10..12, y=7..11:
    cv.hline(10, 12, 7, gn[5])
    cv.set(12, 8, gn[4])
    cv.hline(10, 12, 9, gn[5])
    cv.set(10, 10, gn[4])
    cv.hline(10, 12, 11, gn[5])
    # '1' at x=14, y=7..11:
    cv.vline(14, 7, 11, gn[5])
    cv.set(13, 8, gn[3])
    # '.' decimal point at x=16, y=11:
    cv.set(16, 11, gn[5])
    # '4' at x=18..20, y=7..11:
    cv.vline(18, 7, 9, gn[5])
    cv.hline(18, 20, 9, gn[5])
    cv.vline(20, 7, 11, gn[5])
    # Tiny amber 'kg' unit indicator at x=22, y=9..10
    cv.set(22, 9, yl[4]); cv.set(22, 10, yl[3])

    # Vertical Brushed-Stainless Neck Pillar (x=14..17, y=13..17)
    cv.rect(14, 13, 17, 17, st[3])
    cv.vline(14, 13, 17, kr[0]); cv.vline(17, 13, 17, kr[0])
    cv.vline(15, 13, 17, st[5])  # bright cylindrical sheen

    # --- B) Heavy Stainless Airport Weighing Scale Platform (Class A, x=3..28, y=17..29) ---
    # Strictly rectangular 9px-deep 3/4 Top Plane (x=3..28, y=17..25) — NO trapezoid!
    cv.rect(3, 17, 28, 25, st[4])
    cv.rect_outline(3, 17, 28, 25, kr[0])
    cv.hline(4, 27, 18, st[5])
    cv.vline(4, 18, 24, st[5])
    # Pillar collar mount shadow on rear center of deck
    cv.rect(13, 17, 18, 18, st[2])
    cv.hline(14, 17, 17, st[4])
    # Recessed anti-slip dark rubber weighing mat (x=5..26, y=19..24)
    cv.rect(5, 19, 26, 24, asph[2])
    cv.hline(5, 26, 19, asph[0])  # recessed inner lip
    # Stainless grip ribs across weighing mat
    for ry in (20, 22, 24):
        for rx in range(7, 25, 2):
            cv.set(rx, ry, asph[4])
    # High-vis yellow L-corner target guides on the platform
    cv.set(6, 20, yl[4]); cv.set(7, 20, yl[4]); cv.set(6, 21, yl[4])
    cv.set(25, 20, yl[4]); cv.set(24, 20, yl[4]); cv.set(25, 21, yl[4])
    cv.set(6, 23, yl[4]); cv.set(6, 24, yl[4]); cv.set(7, 24, yl[4])
    cv.set(25, 23, yl[4]); cv.set(25, 24, yl[4]); cv.set(24, 24, yl[4])
    # Small blue/white airline "MAX 32KG" placard on front-left of deck frame
    cv.rect(8, 22, 11, 23, bl[3]); cv.set(9, 22, wh[6]); cv.set(10, 22, wh[6])

    # 1px crisp bright specular front steel edge (y=25)
    cv.hline(4, 27, 25, st[6])

    # Front vertical stainless skirt + hazard trim & load-cell feet (y=26..29)
    cv.rect(3, 26, 28, 28, st[2])
    cv.vline(3, 26, 28, kr[0]); cv.vline(28, 26, 28, kr[0])
    cv.hline(4, 27, 26, st[1])  # 1px eave shadow under rim
    cv.hline(3, 28, 28, kr[0])
    # Yellow/dark safety ticks along lower front apron (y=27)
    for sx in range(5, 27, 3):
        cv.set(sx, 27, yl[4]); cv.set(sx + 1, 27, st[3])
    # Rubber load-cell leveling feet (y=29)
    cv.rect(5, 29, 7, 29, kr[1])
    cv.rect(24, 29, 26, 29, kr[1])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c12-passport-ticket-p (2x1 = 32x16, Class C)
# Compact travel vignette: navy passport, printed boarding pass,
# plush U-shaped neck pillow, and sunglasses
# ---------------------------------------------------------------------------
def draw_passport_ticket_p() -> Image.Image:
    cv = Canvas(32, 16)
    tl = C["teal"]
    nv = C["navy"]
    yl = C["yellow"]
    wh = C["white"]
    bl = C["blue"]
    kr = C["kuro"]
    gl = C["glass"]
    wd = C["wood"]
    rd = C["red"]
    cr = C["cream"]
    og = C["orange"]

    # Ground/tabletop contact shadows
    cv.rect(3, 12, 14, 14, SHADOW)
    cv.rect(14, 12, 30, 14, SHADOW)

    # --- A) Left: Plush U-Shaped Travel Neck Pillow (x=2..13, y=2..13) ---
    # Horseshoe outer contour in plush mint-teal velour
    cv.rect(3, 2, 12, 12, tl[3])
    cv.set(2, 2, TRANSPARENT); cv.set(13, 2, TRANSPARENT)
    cv.vline(2, 4, 10, tl[3]); cv.vline(13, 4, 10, tl[3])
    # Carve inner U-hole + bottom front opening so U-shape is super clear!
    cv.rect(6, 6, 9, 13, TRANSPARENT)
    cv.rect(6, 11, 9, 12, SHADOW)
    # Outline around U-pillow
    cv.hline(4, 11, 1, tl[0])
    cv.set(3, 2, tl[0]); cv.set(12, 2, tl[0])
    cv.vline(1, 4, 10, tl[0]); cv.set(2, 3, tl[0]); cv.set(2, 11, tl[0])
    cv.vline(14, 4, 10, tl[0]); cv.set(13, 3, tl[0]); cv.set(13, 11, tl[0])
    cv.hline(3, 5, 12, tl[0]); cv.hline(10, 12, 12, tl[0])
    # Inner U-neck cutout outline
    cv.hline(6, 9, 5, tl[1])
    cv.vline(5, 6, 11, tl[1]); cv.vline(10, 6, 11, tl[1])
    # Plush 3/4 top-left cushion highlights
    cv.hline(4, 10, 2, tl[5])
    cv.hline(3, 11, 3, tl[4])
    cv.vline(2, 4, 8, tl[4]); cv.vline(3, 4, 9, tl[5])
    cv.vline(12, 5, 10, tl[2]); cv.vline(13, 5, 10, tl[1])
    cv.hline(3, 5, 11, tl[2]); cv.hline(10, 12, 11, tl[2])
    # Front snap-button strap bridging the two U-tips (x=6..9, y=11)
    cv.hline(6, 9, 11, cr[4]); cv.set(7, 11, yl[4])

    # --- B) Center-Right Back: Printed Airline Boarding Pass (x=14..29, y=2..8) ---
    cv.rect(14, 2, 29, 8, wh[6])
    cv.rect_outline(14, 2, 29, 8, wh[1])
    # Sky-blue airline boarding-pass top header stripe (y=3)
    cv.hline(15, 28, 3, bl[3])
    cv.set(25, 3, og[3]); cv.set(26, 3, og[4])  # priority gate color tab
    # Printed flight details & vertical barcode stub on right (x=25..28)
    cv.hline(16, 22, 5, bl[2])
    cv.vline(24, 3, 7, wh[2])  # perforated tear line
    cv.vline(26, 4, 7, kr[1])  # barcode bars
    cv.vline(28, 4, 7, kr[2])

    # --- C) Center-Foreground: Navy Biometric Hardcover Passport (x=15..23, y=5..13) ---
    cv.rect(15, 5, 23, 13, nv[1])
    cv.rect_outline(15, 5, 23, 13, nv[0])
    cv.vline(16, 6, 12, nv[3])  # book spine highlight
    cv.hline(16, 22, 6, nv[2])
    # Cream paper page block visible at bottom 3/4 thickness (y=13)
    cv.hline(16, 22, 13, cr[5])
    cv.hline(15, 23, 14, nv[0])
    # Embossed Gold National Crest + Biometric E-Passport Symbol
    cv.set(19, 7, yl[5])
    cv.hline(18, 20, 8, yl[4]); cv.set(19, 8, yl[5])
    cv.set(19, 9, yl[4])
    cv.hline(18, 20, 11, yl[4]); cv.set(19, 11, yl[5])  # biometric icon
    # Tiny red baggage claim sticker on top corner
    cv.set(22, 6, rd[3])

    # --- D) Foreground Right: Stylish Gold-Bridge Tortoiseshell Sunglasses (x=21..30, y=9..14) ---
    # Folded temples tucked behind (x=22..29, y=9)
    cv.hline(22, 29, 9, wd[3])
    cv.set(23, 9, wd[5]); cv.set(28, 9, wd[4])
    # Left & right lens rims with warm amber-tortoise brow bar + gold nose bridge!
    cv.rect(21, 10, 25, 13, kr[0])
    cv.hline(21, 25, 10, wd[4]); cv.set(22, 10, yl[4])
    cv.set(25, 11, yl[5]); cv.set(26, 11, yl[4])  # gleaming gold bridge
    cv.rect(26, 10, 30, 13, kr[0])
    cv.hline(26, 30, 10, wd[4]); cv.set(27, 10, yl[4])
    # 2x2 Tinted Reflective Lenses with crisp diagonal sky specular!
    cv.rect(22, 11, 24, 12, gl[2])
    cv.set(22, 11, gl[6]); cv.set(23, 11, gl[4]); cv.set(22, 12, gl[4])
    cv.rect(27, 11, 29, 12, gl[2])
    cv.set(27, 11, gl[6]); cv.set(28, 11, gl[4]); cv.set(27, 12, gl[4])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c12-stroller-rental (2x2 = 32x32, Class C)
# Clean modern charcoal-and-sky-blue airport loaner baby stroller
# with sun canopy and under-basket (3/4 front-facing view, NO 2D side profile!)
# ---------------------------------------------------------------------------
def draw_stroller_rental() -> Image.Image:
    cv = Canvas(32, 32)
    bl = C["blue"]
    kr = C["kuro"]
    st = C["steel"]
    cw = C["coolwhite"]
    wh = C["white"]
    nv = C["navy"]
    cr = C["cream"]
    pk = C["pink"]
    yl = C["yellow"]

    # Ground shadow pads under rear & front axles (leaving airy floor gap in middle!)
    cv.rect(5, 26, 27, 28, SHADOW)
    cv.rect(8, 29, 12, 30, SHADOW)
    cv.rect(20, 29, 24, 30, SHADOW)

    # --- Rear Push Handlebar & Airport Loaner Placard (x=10..21, y=1..5) ---
    cv.hline(11, 20, 1, kr[1])
    cv.hline(10, 21, 2, kr[3])   # curved ergonomic foam push grip
    cv.set(10, 1, kr[2]); cv.set(21, 1, kr[1])
    cv.vline(10, 2, 5, st[5])    # left aluminum handle tube
    cv.vline(21, 2, 5, st[3])    # right aluminum handle tube
    # Sky-blue "AIRPORT LOANER" tag hanging on pushbar center (x=14..17, y=2..3)
    cv.rect(14, 2, 17, 3, bl[3])
    cv.hline(15, 16, 2, wh[6])

    # --- Rounded 3/4 Arched Sky-Blue Sun Canopy Hood (x=7..24, y=4..13) ---
    # True domed buggy hood (tapered crown y=4..5 -> rounded arch y=6..11)
    cv.hline(11, 20, 4, bl[1])
    cv.hline(9, 22, 5, bl[4]); cv.set(9, 5, bl[1]); cv.set(22, 5, bl[1])
    cv.hline(11, 18, 5, bl[5])
    cv.rect(8, 6, 23, 11, bl[4])
    cv.vline(7, 7, 12, bl[1]); cv.vline(24, 7, 12, bl[1])
    cv.set(8, 6, bl[1]); cv.set(23, 6, bl[1])
    # Top-left sunlit canopy dome + curved rib seam
    cv.rect(9, 6, 19, 8, bl[5])
    cv.hline(11, 16, 6, cw[5])
    cv.hline(9, 22, 8, bl[3])    # folding canopy rib
    cv.hline(10, 20, 9, bl[4])
    # Arched front visor trim curving up slightly in center (y=10..12)
    cv.hline(9, 22, 10, cw[5])
    cv.set(8, 11, cw[5]); cv.set(23, 11, cw[4])
    cv.set(8, 12, bl[3]); cv.set(23, 12, bl[2])

    # --- Arched Dark Hood Alcove + Contoured Sky-Blue Baby Seat (y=11..21) ---
    cv.rect(9, 11, 22, 14, nv[0])   # deep shaded hood alcove!
    cv.hline(10, 21, 12, nv[1])
    # Padded sky-blue reclining seat cushion + curved side bolsters (x=9..22, y=14..20)
    cv.rect(10, 14, 21, 19, bl[3])
    cv.vline(9, 13, 19, kr[2]); cv.vline(22, 13, 19, kr[1])   # charcoal side shell
    cv.vline(8, 13, 18, kr[0]); cv.vline(23, 13, 18, kr[0])
    cv.rect(11, 14, 19, 17, bl[4])  # plush padded backrest & headrest pillow
    cv.hline(13, 18, 13, bl[5])     # baby headrest cushion top
    # 5-point safety harness straps + yellow center buckle
    cv.vline(13, 14, 18, cw[4])
    cv.vline(18, 14, 18, cw[4])
    cv.rect(15, 17, 16, 18, kr[1]); cv.set(15, 17, yl[4])

    # Curved Charcoal Snack-Tray / Front Bumper Bar (x=8..23, y=18..19)
    cv.hline(9, 22, 18, kr[3])
    cv.hline(9, 22, 19, kr[0])
    cv.set(8, 18, st[5]); cv.set(23, 18, st[4])  # silver folding hinge buttons
    cv.set(19, 18, cw[5])  # tiny cup-holder / toy accent on tray

    # Narrower Tapered Calf-Rest & Footrest (x=12..19, y=20..22) — unmistakable stroller taper!
    cv.rect(12, 20, 19, 22, kr[2])
    cv.hline(12, 19, 20, bl[3])
    cv.hline(12, 19, 22, kr[0])

    # --- Open Tubular Aluminum A-Frame Legs & Mesh Under-Basket (y=19..26) ---
    # Outer rear frame struts sloping down to wide rear wheels (x=6 & x=25)
    for dy, lx, rx in [(19, 7, 24), (20, 7, 24), (21, 6, 25), (22, 6, 25), (23, 6, 25)]:
        cv.set(lx, dy, st[5]); cv.set(rx, dy, st[3])
    # Inner front frame forks dropping to twin front swivel casters (x=9..10 & x=21..22)
    cv.vline(9, 20, 26, st[5]); cv.vline(10, 20, 26, kr[1])
    cv.vline(22, 20, 26, st[4]); cv.vline(21, 20, 26, kr[1])
    # Suspended mesh under-basket slung between frame rails (x=11..20, y=23..25)
    cv.rect(11, 23, 20, 25, kr[2])
    cv.hline(11, 20, 25, kr[0])
    cv.rect(12, 23, 15, 24, cr[5])  # tucked cream baby blanket
    cv.rect(17, 23, 18, 24, pk[4])  # pink bottle

    # --- 4 Wheels with Clear Floor Gap & 3/4 Depth Offset ---
    # Rear wider axle wheels (x=5..6 & x=25..26, y=23..27)
    cv.rect(5, 23, 6, 27, kr[0]); cv.set(5, 24, st[4]); cv.set(5, 25, st[3])
    cv.rect(25, 23, 26, 27, kr[0]); cv.set(26, 24, st[3]); cv.set(26, 25, st[2])
    # Front dual swivel caster wheels (x=8..10 & x=21..23, y=26..30)
    cv.rect(8, 26, 10, 30, kr[0])
    cv.set(9, 26, bl[4]); cv.set(9, 28, st[6])
    cv.rect(21, 26, 23, 30, kr[0])
    cv.set(22, 26, bl[4]); cv.set(22, 28, st[5])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c12-wet-floor-cone (2x2 = 32x32, Class C)
# Transit station janitor yellow wringer mop bucket paired with
# an A-frame yellow 'CAUTION WET FLOOR' sign
# ---------------------------------------------------------------------------
def draw_wet_floor_cone() -> Image.Image:
    cv = Canvas(32, 32)
    yl = C["yellow"]
    kr = C["kuro"]
    st = C["steel"]
    bl = C["blue"]
    gl = C["glass"]
    cr = C["cream"]
    cw = C["coolwhite"]
    rd = C["red"]

    # Ground shadows under bucket & A-frame sign
    cv.rect(3, 27, 16, 29, SHADOW)
    cv.rect(17, 27, 30, 29, SHADOW)
    cv.hline(5, 29, 30, SHADOW)

    # --- A) Left: Yellow Wringer Mop Bucket + Upright Mop (x=2..15, y=2..29) ---
    # Upright anodized aluminum mop handle (x=6..7, y=2..15)
    cv.rect(6, 2, 7, 4, bl[3])   # blue hanging grip cap
    cv.set(6, 2, bl[4])
    cv.vline(6, 5, 15, st[5])
    cv.vline(7, 5, 15, st[3])

    # Raised Side-Press Yellow Wringer Housing (x=3..11, y=11..17)
    cv.rect(3, 11, 11, 17, yl[3])
    cv.rect_outline(3, 11, 11, 17, yl[0])
    cv.hline(4, 10, 12, yl[5])   # 3/4 top rim of wringer
    cv.hline(4, 9, 13, yl[4])
    # Cotton mop head strands nestled in wringer jaws (x=5..9, y=13..16)
    cv.rect(5, 13, 9, 15, cw[4])
    cv.set(6, 14, cr[5]); cv.set(8, 14, cw[5]); cv.set(7, 15, cr[4])
    # Perforated wringer holes on front
    cv.set(5, 16, yl[1]); cv.set(7, 16, yl[1]); cv.set(9, 16, yl[1])
    # Black-tipped steel wringer press lever sticking up at x=12..13, y=9..14
    cv.rect(12, 9, 13, 10, kr[1])
    cv.vline(12, 11, 14, st[4])

    # Wheeled Yellow Mop Bucket Basin (x=2..15, y=16..27)
    # 4px deep 3/4 open top rim (y=16..19) showing soapy blue water on right half!
    cv.rect(2, 16, 15, 27, yl[3])
    cv.rect_outline(2, 16, 15, 27, yl[0])
    # Re-stamp wringer overlap neatly on left-back of bucket rim
    cv.rect(4, 15, 10, 17, yl[3])
    cv.hline(4, 10, 17, yl[1])
    # Soapy blue water pool inside right half of open bucket mouth (x=9..14, y=17..19)
    cv.rect(10, 17, 14, 19, gl[4])
    cv.set(11, 18, gl[6]); cv.set(13, 17, wh := C["white"][6])  # soap bubbles!
    # Bright front rim of bucket mouth (y=20)
    cv.hline(3, 14, 20, yl[5])
    # Bucket front body shading & wave caution icon
    cv.vline(3, 21, 26, yl[4])
    cv.vline(14, 21, 26, yl[2])
    cv.vline(13, 21, 26, yl[2])
    # Tiny dark hazard symbol on bucket front
    cv.set(8, 23, kr[1]); cv.hline(7, 9, 24, kr[1])
    # Wire bail carry handle resting along front rim (y=21)
    cv.hline(5, 12, 21, st[4])
    # 4 Gray swivel caster wheels under bucket corners (y=28..29)
    cv.rect(3, 28, 4, 29, kr[1]); cv.set(3, 28, st[4])
    cv.rect(13, 28, 14, 29, kr[1]); cv.set(13, 28, st[3])

    # --- B) Right: Folding Yellow A-Frame 'CAUTION WET FLOOR' Sign (x=17..29, y=9..29) ---
    # Rear hinged A-frame board peeking behind on right (x=27..29, y=11..27) for 3/4 depth!
    cv.vline(28, 12, 26, yl[2])
    cv.vline(29, 14, 27, yl[0])
    cv.vline(27, 13, 26, yl[1])  # dark A-tent interior gap

    # Main Front Yellow Signboard (x=17..27, y=9..29)
    cv.rect(17, 10, 27, 27, yl[4])
    cv.vline(17, 10, 29, yl[0])
    cv.vline(27, 10, 29, yl[0])
    cv.hline(18, 26, 9, yl[0])
    # Top carry handle cutout slot (x=21..23, y=11)
    cv.hline(18, 26, 10, yl[5])
    cv.hline(21, 23, 11, kr[1])
    # Left lit edge
    cv.vline(18, 11, 27, yl[5])
    cv.vline(26, 12, 27, yl[3])
    # "CAUTION" dark header bar (x=19..25, y=13)
    cv.hline(19, 25, 13, kr[0])
    # Bold Red Warning Triangle with slipping/exclamation figure (y=15..22)
    cv.set(22, 15, rd[3])
    cv.hline(21, 23, 16, rd[3])
    cv.hline(20, 24, 17, rd[3]); cv.set(22, 17, wh)
    cv.hline(20, 24, 18, rd[3]); cv.set(22, 18, kr[0])
    cv.hline(19, 25, 19, rd[3]); cv.hline(21, 23, 19, yl[4]); cv.set(22, 19, kr[0])
    cv.hline(19, 25, 20, rd[3]); cv.hline(20, 24, 20, yl[4]); cv.set(21, 20, kr[0]); cv.set(23, 20, kr[0])
    cv.hline(19, 25, 21, rd[2])
    # "WET FLOOR" lower text lines (y=23, 25)
    cv.hline(20, 24, 23, kr[1])
    cv.hline(19, 25, 25, kr[1])
    # Notched A-frame standing feet at bottom (y=28..29)
    cv.hline(18, 26, 27, yl[0])
    cv.rect(18, 27, 19, 29, yl[3]); cv.hline(17, 19, 29, yl[0]); cv.vline(20, 28, 29, yl[0])
    cv.rect(25, 27, 26, 29, yl[3]); cv.hline(25, 27, 29, yl[0]); cv.vline(24, 28, 29, yl[0])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c12-transit-pet-crate (2x2 = 32x32, Class A)
# IATA-approved cream-and-blue ventilated hard plastic pet air-travel kennel
# with steel grille door and 'LIVE' tag
# ---------------------------------------------------------------------------
def draw_transit_pet_crate() -> Image.Image:
    cv = Canvas(32, 32)
    cr = C["cream"]
    bl = C["blue"]
    nv = C["navy"]
    st = C["steel"]
    kr = C["kuro"]
    gn = C["green"]
    wh = C["white"]
    rd = C["red"]
    pk = C["pink"]

    # Ground shadow
    cv.rect(4, 28, 29, 30, SHADOW)
    cv.hline(6, 28, 31, SHADOW)

    # --- Class A Rectangular Kennel Body (x=3..28, y=4..29) — strictly vertical walls! ---
    # 1) Deep 7px 3/4 Molded Cream Roof Plane (x=3..28, y=4..10)
    cv.rect(3, 4, 28, 10, cr[4])
    cv.rect_outline(3, 4, 28, 10, cr[0])
    cv.hline(4, 27, 5, cr[5])
    cv.hline(4, 25, 6, cr[5])
    # Molded rib grooves & recessed slate-blue ergonomic carry handle on roof
    cv.hline(6, 11, 7, cr[3]); cv.hline(20, 25, 7, cr[3])
    cv.rect(13, 6, 18, 8, bl[2])
    cv.hline(14, 17, 6, bl[4])
    cv.hline(14, 17, 8, nv[0])
    # 1px crisp bright front lip of roof (y=10)
    cv.hline(4, 27, 10, cr[6])

    # 2) Upper Cream Clamshell Front Wall (x=3..28, y=11..18)
    cv.rect(3, 11, 28, 18, cr[4])
    cv.vline(3, 11, 18, cr[0]); cv.vline(28, 11, 18, cr[0])
    cv.hline(4, 27, 11, cr[2])  # 1px eave shadow under top rim
    cv.vline(4, 12, 18, cr[5])
    cv.vline(27, 12, 18, cr[3])

    # 3) Mid Bolted IATA Clamshell Seam Flange (x=2..29, y=19..20)
    cv.rect(2, 19, 29, 20, bl[3])
    cv.vline(2, 19, 20, nv[0]); cv.vline(29, 19, 20, nv[0])
    cv.hline(3, 28, 19, bl[4])
    cv.hline(3, 28, 20, bl[1])
    # Silver thumbscrew bolts on flange
    for bx in (4, 7, 24, 27):
        cv.set(bx, 19, st[6])

    # 4) Lower Slate-Blue Tub Base (x=3..28, y=21..28)
    cv.rect(3, 21, 28, 28, bl[2])
    cv.vline(3, 21, 28, nv[0]); cv.vline(28, 21, 28, nv[0])
    cv.hline(3, 28, 28, nv[0])
    cv.vline(4, 21, 27, bl[3])
    cv.vline(27, 21, 27, bl[1])
    # Molded kennel corner skids (y=29)
    cv.rect(4, 29, 6, 29, nv[1])
    cv.rect(25, 29, 27, 29, nv[1])

    # 5) IATA "LIVE ANIMALS" Green-and-White Label (left pillar x=4..8, y=13..17)
    cv.rect(4, 13, 8, 17, wh[6])
    cv.hline(4, 8, 13, gn[3])
    cv.hline(4, 8, 14, gn[4])   # bright green "LIVE" banner
    cv.set(5, 16, gn[3]); cv.set(7, 16, gn[3])  # green orientation arrows

    # Right pillar ventilation slots + red/white priority cargo tag (x=23..26)
    cv.rect(24, 13, 26, 15, rd[3]); cv.hline(24, 26, 15, wh[6])
    cv.set(24, 17, kr[1]); cv.set(26, 17, kr[1])
    cv.set(5, 23, nv[0]); cv.set(7, 23, nv[0])
    cv.set(24, 23, nv[0]); cv.set(26, 23, nv[0])

    # 6) Central Recessed Steel Wire-Grille Kennel Door (x=9..22, y=13..27)
    cv.rect(9, 13, 22, 27, kr[0])     # dark cozy interior cavity
    cv.rect_outline(9, 13, 22, 27, st[2])
    # Soft cream pet pad visible at bottom of interior
    cv.hline(10, 21, 26, cr[3])
    # Chrome wire mesh bars (vertical & horizontal)
    for gx in (11, 13, 15, 16, 18, 20):
        cv.vline(gx, 14, 26, st[4])
    for gy in (15, 18, 21, 24):
        cv.hline(10, 21, gy, st[3])
    # Bright specular intersections + central spring squeeze-latch
    for gx in (11, 13, 18, 20):
        cv.set(gx, 15, st[6]); cv.set(gx, 21, st[5])
    # Clip-on pink travel water/food dish hooked onto lower-left grille (x=10..13, y=22..24)
    cv.rect(10, 22, 13, 24, pk[3])
    cv.hline(10, 13, 22, pk[5])
    cv.set(11, 22, gl := C["glass"][5]); cv.set(12, 22, gl)  # water glint!
    # Center dual-pin security door latch (x=15..16, y=19..21)
    cv.rect(15, 19, 16, 21, st[5])
    cv.set(15, 20, rd[3])  # red safety lock indicator

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c12-boarding-sign-a (1x3 = 16x48, Class C)
# Sleek navy-and-gold airport boarding lane pedestal sign displaying
# 'PRIORITY' above a red velvet carpet strip
# ---------------------------------------------------------------------------
def draw_boarding_sign_a() -> Image.Image:
    cv = Canvas(16, 48)
    nv = C["navy"]
    yl = C["yellow"]
    rd = C["red"]
    mp = C["maple"]
    wh = C["white"]
    bl = C["blue"]
    kr = C["kuro"]

    # --- A) Red Velvet VIP Boarding Carpet Strip on Floor (x=2..13, y=25..46) ---
    # Orthogonal floor runner extending behind pedestal so pedestal sits ON lush red velvet!
    cv.vline(14, 26, 46, SHADOW)
    cv.hline(3, 14, 47, SHADOW)
    # Carpet outer dark burgundy binding (x=2..13, y=25..46)
    cv.rect(2, 25, 13, 46, mp[3])
    cv.rect_outline(2, 25, 13, 46, mp[0])
    # Plush crimson velvet center pile (x=4..11, y=26..45)
    cv.rect(4, 26, 11, 45, rd[2])
    cv.rect(4, 27, 7, 44, rd[3])   # warm velvet sheen on left half
    # Gleaming gold woven border stripes along left/right edges + top/bottom fringe hems!
    cv.vline(3, 26, 45, yl[3])
    cv.vline(12, 26, 45, yl[3])
    cv.hline(3, 12, 26, yl[3])
    cv.hline(3, 12, 45, yl[4])
    # Gold directional boarding chevron / VIP emblem woven into lower carpet (y=39..43)
    cv.hline(7, 8, 39, yl[5])
    cv.set(6, 40, yl[4]); cv.set(9, 40, yl[4])
    cv.set(5, 41, yl[4]); cv.set(10, 41, yl[3])
    cv.hline(7, 8, 42, yl[4])

    # --- B) Weighted Brushed-Gold Pedestal Base Seated ON Red Carpet (x=4..11, y=30..35) ---
    # Deep burgundy cast shadow onto red velvet carpet
    cv.hline(5, 11, 36, mp[0])
    cv.set(11, 35, mp[0])
    # 3/4 elliptical gold dome base with dark navy collar ring
    cv.rect(5, 31, 10, 34, yl[3])
    cv.vline(4, 32, 34, yl[2]); cv.vline(11, 32, 34, yl[1])
    cv.hline(5, 10, 30, yl[4])
    cv.hline(5, 8, 31, yl[5])    # bright specular gold highlight
    cv.hline(5, 10, 35, kr[0])   # weighted rubber bottom gasket on carpet

    # --- C) Slender Cylindrical Brushed-Brass Stanchion Pole (x=7..8, y=19..30) ---
    cv.vline(7, 19, 30, yl[5])  # sunlit left side of brass tube
    cv.vline(8, 19, 30, yl[2])  # shaded right side of brass tube
    # Brass collar rings at top & bottom of post
    cv.hline(6, 9, 20, yl[3]); cv.set(6, 20, yl[5])
    cv.hline(6, 9, 30, nv[1]); cv.set(7, 30, yl[5])

    # --- D) Upper Navy-and-Gold 'PRIORITY' Sign Frame (x=1..14, y=2..19) ---
    # Top decorative gold finial & 2px 3/4 frame cap (y=2..4)
    cv.hline(6, 9, 2, yl[4]); cv.hline(7, 8, 2, yl[5])
    cv.rect(1, 3, 14, 19, yl[3])
    cv.rect_outline(1, 3, 14, 19, yl[0])
    cv.hline(2, 13, 3, yl[5])   # top 3/4 gold bezel thickness
    cv.hline(2, 13, 4, yl[4])
    cv.vline(2, 4, 18, yl[4])   # left lit gold frame
    cv.vline(13, 5, 18, yl[2])  # right shaded gold frame
    cv.hline(2, 13, 18, yl[2])

    # Deep Royal-Navy Enamel Sign Face (x=3..12, y=5..17)
    cv.rect(3, 5, 12, 17, nv[1])
    cv.hline(3, 12, 5, nv[0])   # recessed inner shadow
    # 1) Gold Airline Winged-Star VIP Crown Emblem (y=6..8)
    cv.hline(7, 8, 6, yl[5])
    cv.hline(4, 11, 7, yl[4]); cv.hline(7, 8, 7, wh[6])
    cv.hline(6, 9, 8, yl[3])
    # 2) Crisp Gold "PRIORITY" Micro-Typography Band across x=4..11, y=10..11
    # Balanced 8px micro-word rhythm: P R I O R I T Y
    cv.hline(4, 11, 10, yl[5])
    for gx in (4, 6, 7, 9, 11):
        cv.set(gx, 11, yl[4])
    cv.set(8, 11, yl[5]); cv.set(5, 11, nv[2]); cv.set(10, 11, nv[2])
    # Gold divider rule at y=12
    cv.hline(5, 10, 12, yl[2])
    # 3) Sky-Blue & White "LANE 1" Sub-badge with upward boarding arrow (x=4..11, y=14..16)
    cv.rect(4, 14, 11, 16, bl[3])
    cv.hline(5, 8, 15, wh[6])
    cv.set(10, 14, yl[5]); cv.hline(9, 10, 15, yl[5])

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c12-helipad-beacon (2x2 = 32x32, Class A)
# Rooftop helipad safety corner pairing a red foam-extinguisher box,
# glowing green perimeter beacon, and mini windsock
# ---------------------------------------------------------------------------
def draw_helipad_beacon() -> Image.Image:
    cv = Canvas(32, 32)
    rd = C["red"]
    gn = C["green"]
    og = C["orange"]
    yl = C["yellow"]
    st = C["steel"]
    kr = C["kuro"]
    gl = C["glass"]
    wh = C["white"]
    cc = C["concrete"]

    # Ground shadow across rooftop corner safety cluster
    cv.rect(3, 28, 30, 30, SHADOW)
    cv.hline(5, 29, 31, SHADOW)

    # --- A) Back-Right Mini Helipad Windsock & Steel Mast (x=20..30, y=2..28) ---
    # Bolted concrete/steel mast pad (x=19..23, y=26..28)
    cv.rect(19, 26, 23, 28, cc[3])
    cv.hline(19, 23, 26, cc[5])
    # Slim galvanized steel mast (x=20..21, y=2..26)
    cv.set(20, 2, rd[4]); cv.set(21, 2, rd[3])  # red obstruction tip
    cv.vline(20, 3, 26, st[5])
    cv.vline(21, 3, 26, st[2])
    # Swivel throat ring (x=22, y=4..8)
    cv.vline(22, 4, 8, st[4])
    # Billowing Mini Orange-and-White Striped Windsock Cone (x=23..30, y=4..8)
    # 5 alternating 1-2px rings tapering horizontally
    # Ring 1 (orange, x=23..24, y=4..8):
    cv.rect(23, 4, 24, 8, og[3])
    cv.hline(23, 24, 4, og[5]); cv.hline(23, 24, 8, og[1])
    # Ring 2 (white, x=25..26, y=4..8):
    cv.rect(25, 4, 26, 8, wh[5])
    cv.hline(25, 26, 4, wh[6]); cv.hline(25, 26, 8, wh[2])
    # Ring 3 (orange, x=27..28, y=5..8):
    cv.rect(27, 5, 28, 8, og[3])
    cv.hline(27, 28, 5, og[5]); cv.hline(27, 28, 8, og[1])
    # Ring 4 (white, x=29, y=5..7):
    cv.vline(29, 5, 7, wh[6]); cv.set(29, 7, wh[3])
    # Ring 5 (orange tail tip, x=30, y=5..7):
    cv.set(30, 5, og[4]); cv.set(30, 6, og[3]); cv.set(30, 7, og[1])

    # --- B) Left/Center Class A Red Foam-Extinguisher Box (x=2..18, y=9..29) ---
    # Strictly vertical left/right walls x=2..18, zero diagonal side wall!
    # 6px Deep Weatherproof Roof Plane (x=2..18, y=9..14)
    cv.rect(2, 9, 18, 14, rd[3])
    cv.rect_outline(2, 9, 18, 14, rd[0])
    cv.hline(3, 17, 10, rd[4])
    cv.hline(3, 15, 11, rd[4])
    cv.hline(5, 15, 12, rd[2])  # roof rain-shedding stiffening rib
    # 1px bright specular front lip (y=14)
    cv.hline(3, 17, 14, rd[5])
    # Front Vertical Cabinet Body (x=2..18, y=15..27)
    cv.rect(2, 15, 18, 27, rd[2])
    cv.vline(2, 15, 27, rd[0]); cv.vline(18, 15, 27, rd[0])
    cv.hline(2, 18, 27, rd[0])
    cv.hline(3, 17, 15, rd[1])  # 1px eave overhang shadow
    cv.vline(3, 16, 26, rd[3])  # left warm highlight
    # Inspection Glass Window showing yellow coiled foam hose & red tank inside (x=5..11, y=17..24)
    cv.rect(5, 17, 11, 24, gl[1])
    cv.rect_outline(5, 17, 11, 24, rd[0])
    # Coiled yellow foam hose + white gauge inside window
    cv.rect(6, 19, 8, 23, yl[4])
    cv.set(7, 21, gl[1])        # center of hose reel
    cv.rect(9, 19, 10, 23, rd[3])
    cv.set(9, 18, wh[6])        # pressure gauge
    cv.set(6, 18, gl[5])        # glass corner reflection
    # Bold white/red "FOAM / H" fire safety placard + chrome T-latch on right (x=13..16)
    cv.rect(13, 17, 16, 19, wh[6])
    cv.hline(14, 15, 18, rd[3])
    cv.rect(14, 21, 15, 23, st[5]); cv.set(14, 22, st[6])  # chrome T-handle
    # Yellow/dark hazard chevron strip along cabinet bottom edge (y=26)
    for hx in range(4, 17):
        cv.set(hx, 26, yl[4] if hx % 2 == 0 else kr[1])
    # Short galvanized steel cabinet legs (y=28..29)
    cv.rect(3, 28, 5, 29, st[3]); cv.set(3, 28, st[5])
    cv.rect(15, 28, 17, 29, st[2]); cv.set(15, 28, st[4])

    # --- C) Front-Right Glowing Green Helipad Perimeter Beacon (x=21..29, y=16..29) ---
    # Heavy Aviation-Yellow Bolted Pedestal Base (x=21..29, y=23..29)
    # 3px 3/4 top collar plane (y=23..25)
    cv.rect(21, 23, 29, 28, yl[3])
    cv.rect_outline(21, 23, 29, 28, kr[0])
    cv.hline(22, 28, 23, yl[5])
    cv.hline(22, 28, 24, yl[4])
    # Green light reflection cast onto top of yellow collar!
    cv.hline(24, 26, 23, gn[5])
    # Black hazard stripes + lower bolted steel flange (y=26..29)
    for bx in (22, 24, 26, 28):
        cv.set(bx, 26, kr[1])
    cv.rect(20, 28, 30, 29, st[3])
    cv.hline(21, 29, 28, st[5])
    cv.hline(20, 30, 29, kr[0])

    # Glowing Emerald-Green Fresnel Helipad Beacon Dome (x=23..27, y=16..22)
    cv.rect(23, 17, 27, 22, gn[3])
    cv.hline(24, 26, 16, gn[2])
    cv.vline(22, 18, 22, gn[1]); cv.vline(28, 18, 22, gn[1])  # protective guard ribs
    # Radiant glowing green core & specular highlight
    cv.rect(24, 17, 26, 21, gn[4])
    cv.rect(24, 18, 25, 20, gn[5])
    cv.set(24, 18, wh[6])  # intense beacon sparkle!
    cv.hline(23, 27, 22, st[4])  # metallic lens ring clamp

    cv.verify()
    return cv.img


# ---------------------------------------------------------------------------
# Registry & Contact Sheet Renderer
# ---------------------------------------------------------------------------
BATCH_ITEMS = [
    ("mo2k-c12-suitcase-trio",   "2x2 (32x32)", "Class A", "Stickered Suitcase Trio",     draw_suitcase_trio),
    ("mo2k-c12-lost-luggage-st", "2x2 (32x32)", "Class C", "Backpack, Guitar & Duffel",   draw_lost_luggage_st),
    ("mo2k-c12-taxi-dispatch-ph","2x3 (32x48)", "Class B", "City Map & Taxi Totem",       draw_taxi_dispatch_ph),
    ("mo2k-c12-luggage-scale-ap","2x2 (32x32)", "Class A", "Airport 21.4kg Scale",        draw_luggage_scale_ap),
    ("mo2k-c12-passport-ticket-p","2x1 (32x16)","Class C", "Passport, Ticket & Pillow",   draw_passport_ticket_p),
    ("mo2k-c12-stroller-rental", "2x2 (32x32)", "Class C", "Airport Loaner Stroller",     draw_stroller_rental),
    ("mo2k-c12-wet-floor-cone",  "2x2 (32x32)", "Class C", "Mop Bucket & Caution Sign",   draw_wet_floor_cone),
    ("mo2k-c12-transit-pet-crate","2x2 (32x32)","Class A", "IATA Pet Travel Crate",       draw_transit_pet_crate),
    ("mo2k-c12-boarding-sign-a", "1x3 (16x48)", "Class C", "PRIORITY Sign & Red Carpet",  draw_boarding_sign_a),
    ("mo2k-c12-helipad-beacon",  "2x2 (32x32)", "Class A", "Helipad Box, Beacon & Sock",  draw_helipad_beacon),
]


def build_preview_sheet(rendered: list[tuple[str, str, str, str, Image.Image]]) -> Image.Image:
    cols = 5
    rows = 2
    card_w = 224
    card_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c12_b10 (Travel, Luggage & Transit Vignettes 10) | 4x Nearest QA [fable-city]",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, dim_str, fclass, subtitle, sprite) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        cx = pad + c * (card_w + 12)
        cy = header_h + r * (card_h + 12)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(40, 38, 56, 255), outline=(84, 76, 104, 255))

        # Checkerboard backdrop for 4x sprite
        up = sprite.resize((sprite.width * 4, sprite.height * 4), Image.Resampling.NEAREST)
        bx = cx + (card_w - up.width) // 2
        by = cy + 16 + (192 - up.height) // 2

        chk_pad = 12
        gx0, gy0 = bx - chk_pad, by - chk_pad
        gx1, gy1 = bx + up.width + chk_pad, by + up.height + chk_pad
        for ty in range(gy0, gy1, 8):
            for tx in range(gx0, gx1, 8):
                ccol = (52, 50, 68, 255) if ((tx // 8) + (ty // 8)) % 2 == 0 else (44, 42, 60, 255)
                draw.rectangle([tx, ty, min(tx + 7, gx1 - 1), min(ty + 7, gy1 - 1)], fill=ccol)

        sheet.alpha_composite(up, (bx, by))

        # 1x actual size preview in top-right of card
        sheet.alpha_composite(sprite, (cx + card_w - sprite.width - 10, cy + 10))

        short_id = item_id.replace("mo2k-c12-", "")
        draw.text((cx + 10, cy + card_h - 46), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 10, cy + card_h - 31), subtitle, fill=(196, 202, 214, 255), font=font)
        draw.text((cx + 10, cy + card_h - 16), f"{dim_str} [{fclass}]", fill=(108, 188, 160, 255), font=font)

    return sheet


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, str, Image.Image]] = []

    for item_id, dim_str, fclass, subtitle, fn in BATCH_ITEMS:
        img = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        rendered.append((item_id, dim_str, fclass, subtitle, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height}, {fclass})")

    sheet = build_preview_sheet(rendered)
    sheet.save(PREVIEW_PATH, format="PNG")
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
