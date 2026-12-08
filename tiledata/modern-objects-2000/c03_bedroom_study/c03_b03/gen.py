#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2,000 — Batch c03_b03.

Batch c03_b03: 화장대·전신거울·액세서리 10종
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_4X_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c03-vanity-hollywood (2x3 = 32x48, Class B)
#    Modern white vanity dressing table with deep cosmetics top (brushes,
#    perfumes), slim bulb-lit Hollywood mirror above, and tucked cushioned stool.
# ---------------------------------------------------------------------------
def gen_vanity_hollywood() -> Path:
    c = Canvas(2, 3)  # 32x48
    W = P["white"]
    CW = P["coolwhite"]
    GL = P["glass"]
    YL = P["yellow"]
    CR = P["cream"]
    OR = P["orange"]
    PK = P["pink"]
    TL = P["teal"]
    RD = P["red"]
    KR = P["kuro"]
    PV = P["pavement"]
    WD = P["wood"]
    KN = P["kinari"]

    # Ground shadows (bottom-right light cast)
    c.rect(3, 44, 7, 46, PV[0])
    c.rect(25, 44, 30, 46, PV[0])
    c.rect(10, 45, 24, 47, PV[0])
    c.hline(11, 23, 44, PV[1])

    # --- Upper SLIM Hollywood Mirror (x=5..26, y=2..20) ---
    # Slim 2px matte-white mirror bezel (no bloated roof!)
    c.box(5, 2, 26, 20, CW[0], W[5])
    c.hline(6, 25, 3, W[6])
    c.vline(6, 3, 19, W[6])
    c.vline(25, 3, 19, W[3])

    # Mirror glass interior (x=7..24, y=4..19)
    for y in range(4, 20):
        for x in range(7, 25):
            d = (x - 7) + (y - 4)
            if d < 9:
                col = GL[4]
            elif d < 19:
                col = GL[3]
            else:
                col = GL[2]
            # Crisp diagonal glass reflections
            s = x + y
            if s in (16, 17):
                col = W[6]
            elif s in (15, 18):
                col = GL[6]
            elif s == 23:
                col = GL[5]
            elif s == 24:
                col = GL[4]
            c.set(x, y, col)
    # Inner glass 1px shadow rim along top & left
    c.hline(7, 24, 4, GL[1])
    c.vline(7, 4, 19, GL[2])

    # Glowing warm Hollywood LED bulbs mounted along slim top, left, right bezel
    top_bulbs = [7, 11, 15, 19, 23]
    for bx in top_bulbs:
        # 2x2 glowing warm bulb
        c.set(bx, 2, CR[6])
        c.set(bx + 1, 2, YL[5])
        c.set(bx, 3, YL[5])
        c.set(bx + 1, 3, OR[4])
        # Subtle warm glow on frame
        if bx - 1 >= 6:
            c.set(bx - 1, 3, CR[5])
    side_bulbs_y = [6, 11, 16]
    for by in side_bulbs_y:
        # Left bezel bulb
        c.set(5, by, CR[6])
        c.set(6, by, YL[5])
        c.set(5, by + 1, YL[5])
        c.set(6, by + 1, OR[4])
        # Right bezel bulb
        c.set(25, by, CR[6])
        c.set(26, by, YL[5])
        c.set(25, by + 1, YL[5])
        c.set(26, by + 1, OR[4])

    # --- Deep 7px 3/4 Vanity Tabletop (x=2..29, y=21..27 + lip y=28 + shadow y=29) ---
    c.hline(2, 29, 20, CW[0])  # back edge of tabletop
    c.rect(3, 21, 28, 27, W[5])
    c.rect(3, 21, 16, 23, W[6])  # top-left warm light plane
    c.hline(3, 28, 27, W[4])
    c.hline(3, 28, 28, W[6])  # crisp 1px front lip highlight
    c.hline(3, 28, 29, CW[1])  # 1px under-lip eave shadow

    # Strict vertical left/right outer contour of desk
    c.vline(2, 21, 45, CW[0])
    c.vline(29, 21, 45, CW[0])

    # --- Vanity Drawer Fascia & Side Legs (y=30..45) ---
    # Two wide drawers across y=30..34
    c.rect(3, 30, 28, 34, W[4])
    c.hline(3, 28, 30, W[5])
    c.hline(3, 28, 34, CW[1])
    c.vline(15, 30, 34, CW[1])
    c.vline(16, 30, 34, W[5])
    # Brushed gold drawer handles
    c.hline(8, 10, 32, YL[4])
    c.set(8, 32, YL[5])
    c.hline(21, 23, 32, YL[4])
    c.set(21, 32, YL[5])

    # Left & right vertical slab legs (x=2..5 and x=26..29, y=35..45)
    c.rect(3, 35, 5, 44, W[4])
    c.vline(3, 35, 44, W[5])
    c.vline(5, 35, 44, CW[1])
    c.hline(2, 5, 45, CW[0])
    # Recessed inner knee-well back leg shadow
    c.vline(6, 35, 42, CW[0])
    c.vline(25, 35, 42, CW[0])

    c.rect(26, 35, 28, 44, W[3])
    c.vline(26, 35, 44, CW[1])
    c.vline(28, 35, 44, W[4])
    c.hline(26, 29, 45, CW[0])

    # --- Cosmetics Packed on the 7px 3/4 Tabletop (y=17..27) ---
    # 1) Gold brush cup + fluffy pink brushes (x=4..6, y=18..25)
    c.rect(4, 22, 6, 25, YL[3])
    c.vline(4, 22, 25, YL[4])
    c.hline(4, 6, 25, YL[1])
    # Brush stems & bristle tips
    c.set(4, 20, WD[3]); c.set(4, 21, WD[2]); c.set(4, 19, PK[4]); c.set(4, 18, PK[5])
    c.set(5, 20, KR[2]); c.set(5, 21, KR[1]); c.set(5, 19, KN[4])
    c.set(6, 21, WD[3]); c.set(6, 19, PK[3]); c.set(6, 20, PK[4])

    # 2) Open makeup palette on left-center (x=8..12, y=23..26)
    c.rect(8, 23, 12, 26, KR[2])
    c.set(9, 24, PK[4]); c.set(10, 24, CR[5]); c.set(11, 24, OR[4])
    c.set(9, 25, KN[3]); c.set(10, 25, PK[3]); c.set(11, 25, YL[4])

    # 3) Rose glass perfume bottle (x=19..21, y=20..25)
    c.rect(19, 22, 21, 25, PK[3])
    c.vline(19, 22, 25, PK[4])
    c.set(19, 22, W[6])  # glass highlight
    c.vline(21, 22, 25, PK[1])
    c.set(20, 20, YL[5]); c.set(20, 21, YL[3])  # gold spray cap

    # 4) Teal serum/lotion pump bottle + ruby lipstick on right (x=23..27)
    c.rect(23, 21, 25, 26, TL[3])
    c.vline(23, 21, 26, TL[4])
    c.set(24, 23, W[6]); c.set(24, 24, W[5])  # clean white label
    c.set(24, 19, W[6]); c.set(25, 19, CW[4]); c.set(24, 20, CW[3])  # pump head
    # Tiny ruby lipstick
    c.set(27, 25, KR[1]); c.set(27, 24, YL[4]); c.set(27, 23, RD[3])

    # --- Tucked Cushioned Vanity Stool (x=9..22, y=34..46) ---
    # 5px deep 3/4 blush-pink cushion seat (y=34..38) + front edge y=39
    c.hline(10, 21, 34, PK[0])
    c.rect(10, 35, 21, 38, PK[4])
    c.hline(10, 20, 35, PK[5])
    c.vline(9, 35, 39, PK[0])
    c.vline(22, 35, 39, PK[0])
    # Button tufts on cushion top
    c.set(13, 36, PK[2]); c.set(18, 36, PK[2])
    c.hline(10, 21, 38, PK[3])
    c.hline(10, 21, 39, PK[2])  # cushion front thickness
    c.hline(10, 21, 40, W[4])   # white stool frame rail
    c.hline(9, 22, 41, CW[0])

    # Back stool legs (recessed & darker for 3/4 depth)
    c.vline(12, 41, 44, CW[1]); c.set(12, 44, YL[2])
    c.vline(19, 41, 44, CW[1]); c.set(19, 44, YL[2])
    # Front stool legs with gold tips
    c.rect(10, 41, 11, 45, W[5]); c.vline(11, 41, 45, CW[2])
    c.hline(10, 11, 45, YL[4]); c.hline(10, 11, 46, CW[0])
    c.rect(20, 41, 21, 45, W[4]); c.vline(21, 41, 45, CW[1])
    c.hline(20, 21, 45, YL[3]); c.hline(20, 21, 46, CW[0])

    return c.save("mo2k-c03-vanity-hollywood")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-vanity-wood-round (2x3 = 32x48, Class B)
#    Warm oak minimalist vanity desk with round thin-framed mirror,
#    skincare bottles, and velvet pouf stool.
# ---------------------------------------------------------------------------
def gen_vanity_wood_round() -> Path:
    c = Canvas(2, 3)  # 32x48
    CD = P["cedar"]
    WD = P["wood"]
    DW = P["darkwood"]
    GL = P["glass"]
    W = P["white"]
    CR = P["cream"]
    YL = P["yellow"]
    OR = P["orange"]
    MD = P["midori"]
    FL = P["foliage"]
    KN = P["kinari"]
    TL = P["teal"]
    PV = P["pavement"]

    # Ground shadows
    c.rect(3, 44, 7, 46, PV[0])
    c.rect(25, 44, 30, 46, PV[0])
    c.rect(11, 45, 23, 47, PV[0])

    # --- Slim Round Thin-Framed Oak Mirror (center=(15.5, 11.0), r=9.2) ---
    # Oak support stem connecting mirror to desk
    c.rect(14, 19, 17, 21, WD[3])
    c.vline(13, 20, 21, WD[0])
    c.vline(18, 20, 21, WD[0])

    cx, cy = 15.5, 11.0
    for y in range(1, 22):
        for x in range(5, 27):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 9.3:
                if dist >= 8.3:
                    # Outer 1px dark oak contour
                    c.set(x, y, WD[0] if (x + y > 26) else WD[1])
                elif dist >= 7.1:
                    # Slim 1.2px warm oak circular bezel
                    if (x - cx) + (y - cy) < -1.5:
                        c.set(x, y, CD[5])
                    elif (x - cx) + (y - cy) < 3.5:
                        c.set(x, y, CD[4])
                    else:
                        c.set(x, y, CD[2])
                else:
                    # Mirror glass with diagonal crisp sheen
                    d = (x - 8) + (y - 4)
                    col = GL[4] if d < 9 else (GL[3] if d < 16 else GL[2])
                    s = x + y
                    if s in (23, 24):
                        col = W[6]
                    elif s in (22, 25):
                        col = GL[6]
                    elif s == 29:
                        col = GL[5]
                    # Inner top-left rim shadow under slim oak frame
                    if dist >= 6.2 and (x - cx) + (y - cy) < 0:
                        col = GL[2]
                    c.set(x, y, col)

    # --- Deep 7px 3/4 Warm Oak Tabletop (x=2..29, y=21..27 + lip y=28 + shadow y=29) ---
    c.hline(2, 29, 20, WD[0])
    for y in range(21, 28):
        base = CD[5] if y <= 22 else CD[4]
        c.hline(3, 28, y, base)
    # Subtle oak woodgrain lines on top
    c.hline(5, 11, 22, CD[6])
    c.hline(14, 22, 24, CD[3])
    c.hline(6, 15, 26, CD[3])
    c.hline(19, 26, 22, CD[5])
    # Front 1px bright oak bevel + 1px under-eave shadow
    c.hline(3, 28, 28, CD[6])
    c.hline(3, 28, 29, WD[1])

    # Strict vertical outer edges
    c.vline(2, 21, 45, WD[0])
    c.vline(29, 21, 45, WD[0])

    # --- Two Warm-Oak Front Drawers (y=30..34) ---
    c.rect(3, 30, 28, 34, CD[3])
    c.hline(3, 28, 30, CD[4])
    c.hline(3, 28, 33, CD[2])
    c.hline(3, 28, 34, WD[1])
    c.vline(15, 30, 34, WD[1])
    c.vline(16, 30, 34, CD[4])
    # Recessed dark wood finger-groove pulls
    c.hline(8, 10, 31, WD[0]); c.hline(8, 10, 32, CD[5])
    c.hline(21, 23, 31, WD[0]); c.hline(21, 23, 32, CD[5])

    # --- Solid Vertical Oak Legs with 3/4 Back-Leg Depth (y=35..45) ---
    # Left front leg (x=2..4) & recessed back leg (x=5..6)
    c.rect(3, 35, 4, 44, CD[4])
    c.vline(3, 35, 44, CD[5])
    c.vline(5, 35, 44, WD[0])
    c.hline(2, 5, 45, WD[0])
    c.vline(6, 35, 42, WD[1])
    c.vline(7, 35, 42, DW[0])

    # Right front leg (x=27..29) & recessed back leg (x=25..26)
    c.rect(27, 35, 28, 44, CD[3])
    c.vline(28, 35, 44, CD[4])
    c.vline(26, 35, 44, WD[0])
    c.hline(26, 29, 45, WD[0])
    c.vline(25, 35, 42, WD[1])
    c.vline(24, 35, 42, DW[0])

    # --- Skincare Bottles & Botanical Accent on 7px Tabletop ---
    # 1) Frosted green botanical toner bottle (x=4..6, y=18..25)
    c.rect(4, 20, 6, 25, MD[4])
    c.vline(4, 20, 25, MD[6])
    c.vline(6, 20, 25, MD[2])
    c.set(5, 22, CR[6]); c.set(5, 23, CR[5])  # apothecary label
    c.hline(4, 6, 19, CD[4]); c.set(5, 18, CD[5])  # wooden cap

    # 2) Amber glass serum dropper (x=8..9, y=21..26)
    c.rect(8, 23, 9, 26, OR[3])
    c.set(8, 23, OR[4]); c.set(9, 26, OR[1])
    c.set(8, 22, YL[4]); c.set(9, 22, YL[3])
    c.set(8, 21, W[6]); c.set(9, 21, W[4])

    # 3) Round cream moisturizer jar (x=11..13, y=23..26)
    c.hline(11, 13, 23, CR[6])
    c.hline(11, 13, 24, CR[4])
    c.hline(11, 13, 25, W[5])
    c.hline(11, 13, 26, W[2])

    # 4) Brass ring dish + ceramic bud vase with eucalyptus sprig (x=21..27)
    c.hline(20, 22, 25, YL[4]); c.set(21, 24, YL[5]); c.set(21, 26, YL[2])
    # Ceramic vase
    c.rect(24, 21, 26, 25, KN[4])
    c.vline(24, 21, 25, KN[5])
    c.vline(26, 21, 25, KN[2])
    c.set(25, 20, KN[3])
    # Eucalyptus leaves
    c.set(25, 19, FL[3]); c.set(24, 18, FL[5]); c.set(26, 18, FL[4]); c.set(25, 17, FL[5])

    # --- Tucked Pleated Sage-Teal Velvet Pouf Stool (x=10..21, y=34..46) ---
    # 5px 3/4 elliptical velvet top (y=34..38)
    c.hline(12, 19, 34, TL[0])
    c.hline(11, 20, 35, TL[4]); c.set(10, 35, TL[0]); c.set(21, 35, TL[0])
    c.hline(11, 20, 36, TL[4]); c.hline(12, 16, 35, TL[5]); c.set(15, 36, TL[2])
    c.hline(11, 20, 37, TL[3])
    c.hline(11, 20, 38, TL[4])
    # Pleated vertical velvet cylinder (y=39..43)
    c.vline(10, 36, 44, TL[0])
    c.vline(21, 36, 44, TL[0])
    pleat_cols = [TL[4], TL[3], TL[1], TL[4], TL[3], TL[1], TL[3], TL[2], TL[1], TL[2]]
    for i, px_x in enumerate(range(11, 21)):
        c.vline(px_x, 39, 43, pleat_cols[i])
    # Brushed brass base ring (y=44..45)
    c.hline(11, 20, 44, YL[4])
    c.hline(11, 14, 44, YL[5])
    c.hline(18, 20, 44, YL[2])
    c.hline(11, 20, 45, YL[0])

    return c.save("mo2k-c03-vanity-wood-round")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-vanity-compact (2x2 = 32x32, Class A)
#    Compact walnut flip-top vanity table with open lid revealing interior
#    mirror and neat makeup organizer.
# ---------------------------------------------------------------------------
def gen_vanity_compact() -> Path:
    c = Canvas(2, 2)  # 32x32
    WD = P["wood"]
    DW = P["darkwood"]
    CD = P["cedar"]
    GL = P["glass"]
    W = P["white"]
    CR = P["cream"]
    YL = P["yellow"]
    PK = P["pink"]
    RD = P["red"]
    TL = P["teal"]
    KN = P["kinari"]
    KR = P["kuro"]
    PV = P["pavement"]

    # Ground shadows under 4 legs
    c.rect(3, 29, 8, 31, PV[0])
    c.rect(24, 29, 30, 31, PV[0])
    c.hline(8, 24, 30, PV[1])

    # --- Raised Flip-Top Walnut Lid with Slim Interior Mirror (x=10..21, y=1..11) ---
    c.box(10, 1, 21, 11, DW[0], WD[3])
    c.hline(11, 20, 2, WD[5])
    c.vline(11, 2, 10, WD[4])
    # Interior mirror pane (x=12..19, y=3..9)
    for y in range(3, 10):
        for x in range(12, 20):
            s = x + y
            col = GL[4] if (x - 12 + y - 3) < 6 else GL[3]
            if s in (19, 20):
                col = W[6]
            elif s == 21:
                col = GL[6]
            elif s == 24:
                col = GL[5]
            c.set(x, y, col)
    # Brass hinges connecting open lid to vanity well
    c.set(12, 10, YL[4]); c.set(19, 10, YL[4])

    # --- Deep 7px 3/4 Walnut Top Wings + Open Makeup Organizer Well (x=2..29, y=11..18) ---
    c.hline(2, 9, 11, DW[0])
    c.hline(22, 29, 11, DW[0])
    # Left closed walnut wing (x=3..9, y=12..17)
    c.rect(3, 12, 9, 17, WD[4])
    c.rect(3, 12, 8, 13, WD[5])
    c.hline(3, 9, 14, WD[3])
    c.hline(3, 9, 18, CD[5])  # crisp 1px front lip

    # Right closed walnut wing (x=22..28, y=12..17)
    c.rect(22, 12, 28, 17, WD[4])
    c.hline(22, 27, 12, WD[5])
    c.hline(22, 28, 15, WD[3])
    c.hline(22, 28, 18, CD[5])  # crisp 1px front lip

    # Center open 7px 3/4 recessed organizer compartment (x=10..21, y=11..17)
    c.vline(10, 11, 18, DW[1])
    c.vline(21, 11, 18, DW[1])
    c.rect(11, 11, 20, 17, CR[3])  # birch/cream tray dividers
    c.hline(11, 20, 11, DW[2])     # inner back wall shadow
    c.hline(11, 20, 14, CR[4])     # horizontal divider
    c.vline(14, 12, 17, CR[4])     # vertical divider 1
    c.vline(17, 12, 17, CR[4])     # vertical divider 2
    # Cosmetics neatly organized inside cubbies:
    # Top-left cubby (x=11..13, y=12..13): lipsticks
    c.set(11, 12, RD[4]); c.set(11, 13, KR[1])
    c.set(12, 12, PK[4]); c.set(12, 13, YL[4])
    c.set(13, 13, RD[3])
    # Top-mid cubby (x=15..16, y=12..13): blush compact
    c.rect(15, 12, 16, 13, PK[3]); c.set(15, 12, PK[5])
    # Top-right cubby (x=18..20, y=12..13): perfume & dropper
    c.set(18, 12, YL[5]); c.set(18, 13, TL[4])
    c.set(19, 12, TL[5]); c.set(19, 13, TL[3])
    c.set(20, 13, W[6])
    # Bottom cubbies (y=15..17): powder, brushes, gold watch/rings
    c.rect(11, 15, 13, 17, KN[4]); c.set(12, 16, KN[3])
    c.set(15, 15, PK[4]); c.set(15, 16, WD[3]); c.set(16, 15, KN[5]); c.set(16, 16, KR[2])
    c.set(18, 16, YL[5]); c.set(19, 16, YL[4]); c.set(20, 15, PK[4]); c.set(20, 16, PK[2])
    # Front walnut sill of open well at y=18
    c.hline(10, 21, 18, CD[4])

    # Small accessories resting on closed left/right walnut wings
    # Left wing: pink ceramic lotion bottle (x=5..6, y=10..15)
    c.rect(5, 11, 6, 15, PK[4]); c.set(5, 11, PK[5]); c.set(6, 15, PK[2]); c.set(5, 10, W[6])
    # Right wing: tiny gold ring box (x=24..26, y=13..15)
    c.rect(24, 13, 26, 15, YL[3]); c.hline(24, 26, 13, YL[5])

    # Strict vertical outer edges of table (x=2, x=29)
    c.vline(2, 11, 30, DW[0])
    c.vline(29, 11, 30, DW[0])

    # --- Front Walnut Cabinet Apron & Drawers (y=19..24) ---
    c.hline(3, 28, 19, DW[1])  # 1px under-eave shadow
    c.rect(3, 20, 28, 23, WD[2])
    c.hline(3, 28, 20, WD[3])
    # Drawer/panel seams
    c.vline(9, 20, 23, DW[1]); c.vline(22, 20, 23, DW[1])
    # Brass knobs on left/right side drawers + center brass clasp
    c.set(6, 21, YL[5])
    c.hline(15, 16, 21, YL[4])
    c.set(25, 21, YL[4])
    c.hline(3, 28, 24, DW[0])

    # --- Straight Vertical Walnut Legs + Offset Back Legs (y=25..30) ---
    # Front-left leg (x=2..4) + back-left leg (x=6..7)
    c.rect(3, 25, 4, 29, WD[3]); c.vline(3, 25, 29, WD[4]); c.vline(5, 25, 29, DW[0])
    c.hline(2, 5, 30, DW[0])
    c.rect(6, 25, 7, 28, DW[1]); c.hline(6, 7, 28, DW[0])

    # Front-right leg (x=27..29) + back-right leg (x=24..25)
    c.rect(27, 25, 28, 29, WD[2]); c.vline(28, 25, 29, WD[3]); c.vline(26, 25, 29, DW[0])
    c.hline(26, 29, 30, DW[0])
    c.rect(24, 25, 25, 28, DW[1]); c.hline(24, 25, 28, DW[0])

    return c.save("mo2k-c03-vanity-compact")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-mirror-full-arch (1x3 = 16x48, Class B)
#    Tall slim arched-oak floor standing full-length mirror with crisp
#    diagonal glass reflection.
# ---------------------------------------------------------------------------
def gen_mirror_full_arch() -> Path:
    c = Canvas(1, 3)  # 16x48
    CD = P["cedar"]
    WD = P["wood"]
    GL = P["glass"]
    W = P["white"]
    TL = P["tile"]
    PV = P["pavement"]

    # Ground shadow (bottom-right)
    c.rect(3, 44, 14, 46, PV[0])
    c.hline(4, 15, 45, PV[1])

    # 3/4 Rear A-Frame Easel Support Leg peeking cleanly on right (x=12..14, y=22..43)
    for y in range(22, 44):
        rx = 12 if y < 30 else (13 if y < 38 else 14)
        c.set(rx, y, WD[2])
        if rx - 1 >= 12:
            c.set(rx - 1, y, WD[1])
        if rx + 1 <= 14 and y < 38:
            c.set(rx + 1, y, WD[0])
    c.set(14, 43, WD[0])
    c.hline(12, 13, 33, WD[0])  # easel brass/wood hinge stay

    # --- Slim Arched-Oak Mirror Frame (x=2..11, y=2..44, width=10px) ---
    arch_rows = {
        2: (5, 8),
        3: (3, 10),
        4: (3, 10),
        5: (2, 11),
    }
    for y in range(2, 45):
        lx, rx = arch_rows.get(y, (2, 11))
        for x in range(lx, rx + 1):
            is_outer = (
                x == lx
                or x == rx
                or y == 2
                or y == 44
                or (y == 3 and x in (3, 4, 9, 10))
                or (y == 5 and x in (2, 11))
            )
            if is_outer:
                c.set(x, y, WD[0])
                continue
            is_bezel = (
                x == lx + 1
                or x == rx - 1
                or y == 3
                or y == 43
                or (y == 4 and x in (4, 9))
                or (y == 5 and x in (3, 10))
            )
            if is_bezel:
                if x <= 6 and y <= 30:
                    c.set(x, y, CD[5])
                elif x <= 6 or y <= 8:
                    c.set(x, y, CD[4])
                else:
                    c.set(x, y, CD[2])
                continue

            # --- Crisp Full-Length Mirror Glass Interior (x=4..9, y=4..42) ---
            if y < 14:
                col = GL[5] if x <= 6 else GL[4]
            elif y < 28:
                col = GL[4] if x <= 6 else GL[3]
            elif y < 37:
                col = GL[3]
            else:
                col = TL[4] if y >= 38 else GL[2]

            if x == 4 or y == 4 or (y == 5 and x == 4):
                col = GL[2]

            s = x + y
            if s in (16, 17):
                col = W[6]
            elif s in (15, 18):
                col = GL[6]
            elif s == 22:
                col = W[6]
            elif s == 23:
                col = GL[5]
            elif s in (34, 35):
                col = GL[6]
            elif s == 36:
                col = GL[5]

            c.set(x, y, col)

    # Small oak floor feet (y=45)
    c.set(2, 45, WD[0]); c.set(3, 45, CD[3])
    c.set(10, 45, CD[2]); c.set(11, 45, WD[0])

    return c.save("mo2k-c03-mirror-full-arch")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-mirror-full-wave (1x3 = 16x48, Class B)
#    Trendy pastel-butter curvy wavy-frame full-length floor mirror leaning
#    with clean sheen.
# ---------------------------------------------------------------------------
def gen_mirror_full_wave() -> Path:
    c = Canvas(1, 3)  # 16x48
    CR = P["cream"]
    YL = P["yellow"]
    ST = P["straw"]
    GL = P["glass"]
    W = P["white"]
    PK = P["pink"]
    PV = P["pavement"]

    # Ground shadow
    c.rect(3, 44, 14, 46, PV[0])
    c.hline(4, 15, 45, PV[1])

    # Subtle rear kickstand peeking bottom-right
    c.vline(13, 33, 43, ST[1])
    c.vline(14, 38, 43, ST[0])

    # Hand-sculpted 1px-step smooth curvy S-wave bounds (y=2..44) — zero pinching!
    wave_table: dict[int, tuple[int, int]] = {
        2: (5, 9),
        3: (3, 11),
        4: (2, 12),
        5: (1, 12),
        6: (1, 13),
        7: (1, 13),
        8: (1, 13),
        9: (2, 13),
        10: (2, 12),
        11: (3, 12),
        12: (3, 11),
        13: (3, 11),
        14: (3, 11),
        15: (2, 12),
        16: (2, 12),
        17: (1, 13),
        18: (1, 13),
        19: (1, 13),
        20: (1, 12),
        21: (2, 12),
        22: (2, 11),
        23: (3, 11),
        24: (3, 11),
        25: (3, 12),
        26: (2, 12),
        27: (2, 13),
        28: (1, 13),
        29: (1, 13),
        30: (1, 13),
        31: (1, 12),
        32: (2, 12),
        33: (2, 11),
        34: (3, 11),
        35: (3, 11),
        36: (2, 12),
        37: (2, 12),
        38: (1, 13),
        39: (1, 13),
        40: (1, 13),
        41: (1, 12),
        42: (2, 12),
        43: (2, 11),
        44: (4, 10),
    }

    for y in range(2, 45):
        lx, rx = wave_table[y]
        prev_lx, prev_rx = wave_table.get(y - 1, (lx + 2, rx - 2))
        next_lx, next_rx = wave_table.get(y + 1, (lx + 2, rx - 2))

        for x in range(lx, rx + 1):
            is_outer = (
                x == lx
                or x == rx
                or y == 2
                or y == 44
                or x < prev_lx
                or x > prev_rx
                or x < next_lx
                or x > next_rx
            )
            if is_outer:
                c.set(x, y, ST[1] if (x <= 7 and y <= 34) else YL[0])
                continue

            # Continuous plush 1.5-2px pastel-butter wave cushion bezel
            is_frame = (
                x <= lx + 2 and (x == lx + 1 or x <= prev_lx or x <= next_lx)
                or x >= rx - 2 and (x == rx - 1 or x >= prev_rx or x >= next_rx)
                or y <= 4
                or y >= 42
            )
            if is_frame:
                if x <= lx + 2 and y < 38:
                    col = CR[6] if ((y // 4) % 2 == 0) else YL[5]
                elif y <= 4:
                    col = CR[6]
                elif x >= rx - 2 and y > 8:
                    col = YL[3] if ((y // 4) % 2 == 0) else CR[4]
                else:
                    col = YL[4]
                c.set(x, y, col)
                continue

            # --- Clean Bright Mirror Glass with Diagonal Sheen ---
            if y < 16:
                col = GL[5]
            elif y < 31:
                col = GL[4]
            else:
                col = GL[3]
            if 34 <= y <= 38 and x <= lx + 3:
                col = PK[5] if y <= 36 else GL[4]

            s = x + y
            if s in (17, 18):
                col = W[6]
            elif s in (16, 19):
                col = GL[6]
            elif s in (29, 30):
                col = W[6]
            elif s == 31:
                col = GL[6]
            elif s == 41:
                col = GL[6]
            c.set(x, y, col)

    return c.save("mo2k-c03-mirror-full-wave")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-jewelry-cabinet (1x2 = 16x32, Class A)
#    Compact walnut tabletop/stand jewelry display chest with velvet-lined
#    watch and necklace compartments.
# ---------------------------------------------------------------------------
def gen_jewelry_cabinet() -> Path:
    c = Canvas(1, 2)  # 16x32
    WD = P["wood"]
    DW = P["darkwood"]
    CD = P["cedar"]
    MP = P["maple"]
    GL = P["glass"]
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    YL = P["yellow"]
    RD = P["red"]
    PV = P["pavement"]

    # Ground shadow
    c.rect(2, 29, 15, 30, PV[0])
    c.hline(3, 14, 31, PV[1])

    # Strict vertical outer walls (x=1..14, y=2..29)
    c.vline(1, 2, 29, DW[0])
    c.vline(14, 2, 29, DW[0])
    c.hline(1, 14, 2, DW[0])

    # --- 6px Deep 3/4 Glass-Top Watch & Ring Display Lid (y=3..8) ---
    c.rect(2, 3, 13, 7, WD[4])
    c.hline(2, 13, 3, WD[5])
    # Glass window on top lid (x=3..12, y=4..7) peering into velvet watch slots
    c.rect(3, 4, 12, 7, MP[1])  # burgundy velvet liner under glass
    # 3 plush cream watch/ring cushions inside top glass
    c.rect(4, 5, 5, 6, CR[5]); c.set(4, 5, YL[5]); c.set(5, 6, YL[3])    # gold watch
    c.rect(7, 5, 8, 6, CR[5]); c.set(7, 5, CW[5]); c.set(8, 6, CW[3])    # silver watch
    c.rect(10, 5, 11, 6, CR[4]); c.set(10, 5, RD[4]); c.set(11, 5, YL[4])  # ruby ring
    # Glass reflection streak across top lid
    c.set(5, 4, GL[5]); c.set(6, 4, W[6]); c.set(4, 5, W[6]); c.set(9, 4, GL[5])

    # Crisp 1px bright walnut front bevel (y=8) + 1px eave shadow (y=9)
    c.hline(2, 13, 8, CD[5])
    c.hline(2, 13, 9, DW[1])

    # --- Front Upper Velvet Necklace Showcase Window (y=10..18) ---
    c.rect(2, 10, 13, 18, WD[3])
    c.vline(2, 10, 18, WD[4])
    c.vline(13, 10, 18, WD[2])
    # Recessed velvet jewelry display window (x=3..12, y=11..17)
    c.rect(3, 11, 12, 17, MP[0])
    c.hline(3, 12, 11, DW[1])
    # Hanging gold pendant necklace + diamond drop + pearl studs
    c.set(5, 12, YL[4]); c.set(10, 12, YL[4])
    c.set(6, 13, YL[5]); c.set(9, 13, YL[4])
    c.set(7, 14, YL[5]); c.set(8, 14, YL[5])
    c.set(7, 15, W[6]); c.set(8, 15, GL[6])  # sparkling pendant
    # Pearl & emerald earrings on side cards
    c.set(4, 13, W[6]); c.set(4, 15, YL[3])
    c.set(11, 13, W[6]); c.set(11, 15, YL[3])
    # Subtle glass corner sheen
    c.set(3, 12, GL[5]); c.set(4, 11, GL[5]); c.set(12, 16, GL[4])

    # --- Two Lower Walnut Velvet-Lined Drawers (y=19..26) ---
    c.hline(2, 13, 19, DW[1])
    # Drawer 1 (y=20..22)
    c.rect(2, 20, 13, 22, WD[3])
    c.hline(2, 13, 20, WD[4])
    c.hline(7, 8, 21, YL[5])  # brass pull
    c.hline(2, 13, 23, DW[1])
    # Drawer 2 (y=24..26)
    c.rect(2, 24, 13, 26, WD[2])
    c.hline(2, 13, 24, WD[3])
    c.hline(7, 8, 25, YL[4])  # brass pull
    c.hline(1, 14, 27, DW[0])

    # --- Walnut Cabinet Feet (y=28..29) ---
    c.rect(2, 28, 3, 29, WD[3]); c.set(1, 28, DW[0]); c.set(4, 28, DW[0])
    c.rect(12, 28, 13, 29, WD[2]); c.set(11, 28, DW[0]); c.set(14, 28, DW[0])
    c.hline(1, 3, 29, DW[0]); c.hline(12, 14, 29, DW[0])

    return c.save("mo2k-c03-jewelry-cabinet")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-perfume-tray (1x1 = 16x16, Class B)
#    Acrylic 2-tier skincare and perfume carousel organizer with amber
#    dropper bottles and lipsticks.
# ---------------------------------------------------------------------------
def gen_perfume_tray() -> Path:
    c = Canvas(1, 1)  # 16x16
    GL = P["glass"]
    CW = P["coolwhite"]
    W = P["white"]
    YL = P["yellow"]
    OR = P["orange"]
    BR = P["brick"]
    PK = P["pink"]
    RD = P["red"]
    TL = P["teal"]
    CR = P["cream"]
    KR = P["kuro"]
    PV = P["pavement"]

    # Ground shadow (bottom-right)
    c.hline(3, 14, 14, PV[0])
    c.hline(5, 13, 15, PV[1])

    # --- Lower 3/4 Elliptical Clear Acrylic & Brass Tray (x=1..14, y=10..14) ---
    c.hline(3, 12, 10, CW[1])
    c.hline(2, 13, 11, GL[5])
    c.hline(2, 13, 12, CW[5])
    c.hline(3, 12, 13, W[6])   # crisp acrylic front rim highlight
    c.set(1, 11, CW[0]); c.set(1, 12, CW[0])
    c.set(14, 11, CW[0]); c.set(14, 12, CW[0])
    c.set(2, 13, CW[1]); c.set(13, 13, CW[1])
    # Tiny brass ball feet under carousel
    c.set(3, 14, YL[4]); c.set(12, 14, YL[3])
    c.hline(4, 11, 14, CW[0])

    # Lower-tier bottles & jars sitting on lower tray (y=8..12)
    # Left: cream moisturizer jar (x=3..5, y=9..12)
    c.hline(3, 5, 9, CR[6])
    c.hline(3, 5, 10, CR[4])
    c.hline(3, 5, 11, W[5])
    c.hline(3, 5, 12, CW[2])
    # Center-left: central brass carousel pillar (x=7..8, y=7..11)
    c.vline(7, 7, 11, YL[5])
    c.vline(8, 7, 11, YL[2])
    # Right-mid: teal essence bottle (x=9..10, y=9..12)
    c.set(9, 9, YL[4]); c.set(10, 9, YL[3])
    c.rect(9, 10, 10, 12, TL[4]); c.set(9, 10, TL[5]); c.set(10, 12, TL[2])
    # Far-right: mini rose serum/balm (x=11..12, y=10..12)
    c.set(11, 10, W[6]); c.set(12, 10, CW[4])
    c.set(11, 11, PK[4]); c.set(12, 11, PK[3])
    c.set(11, 12, PK[2]); c.set(12, 12, PK[1])

    # --- Upper 3/4 Elliptical Clear Acrylic Tray (x=2..13, y=5..8) ---
    c.hline(4, 11, 5, CW[1])
    c.hline(3, 12, 6, GL[5])
    c.hline(3, 12, 7, W[6])    # bright acrylic top rim
    c.hline(4, 11, 8, CW[1])   # under-tray edge
    c.set(2, 6, CW[0]); c.set(2, 7, CW[1])
    c.set(13, 6, CW[0]); c.set(13, 7, CW[1])
    # Brass side struts supporting upper tray
    c.vline(2, 8, 10, YL[3]); c.vline(13, 8, 10, YL[2])

    # --- Upper-Tier Cosmetics: Amber Dropper, Pink Perfume, Lipsticks (y=1..6) ---
    # 1) Amber glass serum dropper bottle (x=3..5, y=1..6)
    c.set(4, 1, W[6])                       # white rubber pipette tip
    c.hline(3, 5, 2, YL[4]); c.set(3, 2, YL[5])  # gold dropper collar
    c.rect(3, 3, 5, 6, OR[3])
    c.vline(3, 3, 6, OR[4])
    c.set(3, 3, YL[5])                      # amber glass highlight
    c.vline(5, 3, 6, BR[2])

    # 2) Faceted rose Eau de Parfum bottle (x=6..9, y=1..6)
    c.set(7, 1, YL[5]); c.set(8, 1, YL[3])  # gold spray nozzle
    c.hline(7, 8, 2, YL[4])
    c.rect(6, 3, 9, 6, PK[3])
    c.vline(6, 3, 6, PK[4]); c.set(6, 3, W[6])
    c.set(7, 4, PK[5])
    c.vline(9, 3, 6, PK[1])

    # 3) Two lipsticks (crimson & coral, x=10..12, y=2..6)
    c.set(10, 2, RD[4]); c.set(10, 3, RD[3]); c.set(10, 4, YL[4]); c.set(10, 5, KR[1]); c.set(10, 6, KR[1])
    c.set(12, 3, PK[4]); c.set(12, 4, PK[3]); c.set(12, 5, YL[4]); c.set(12, 6, KR[2])
    c.set(11, 5, CW[4]); c.set(11, 6, CW[2])

    return c.save("mo2k-c03-perfume-tray")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-hairdryer-stand (1x2 = 16x32, Class C)
#    Sleek modern metallic-pink supersonic hairdryer resting on a slim
#    chrome floor/table stand.
# ---------------------------------------------------------------------------
def gen_hairdryer_stand() -> Path:
    c = Canvas(1, 2)  # 16x32
    ST = P["steel"]
    CW = P["coolwhite"]
    W = P["white"]
    PK = P["pink"]
    KR = P["kuro"]
    PV = P["pavement"]

    # Ground shadow (bottom-right)
    c.rect(4, 27, 14, 29, PV[0])
    c.hline(5, 13, 30, PV[1])

    # --- 3/4 Elliptical Heavy Brushed-Chrome Base (x=3..13, y=24..29) ---
    c.hline(5, 11, 24, ST[1])
    c.hline(4, 12, 25, ST[6]); c.set(3, 25, ST[1]); c.set(13, 25, ST[1])
    c.hline(4, 12, 26, ST[5]); c.set(4, 26, W[6]); c.set(12, 26, ST[3]); c.set(3, 26, ST[1]); c.set(13, 26, ST[1])
    c.hline(4, 12, 27, ST[4]); c.set(3, 27, ST[0]); c.set(13, 27, ST[0])
    c.hline(4, 12, 28, ST[2])  # 1px metallic base rim thickness
    c.hline(5, 11, 29, ST[0])

    # --- Slender Curved Brushed-Chrome Stand Pillar with Clear Air Gap! ---
    # Stand stem rises cleanly on the right (x=10..11, y=11..25) and curves to cradle neck (x=8..10, y=10..12)
    c.vline(10, 11, 25, ST[6])
    c.vline(11, 11, 25, ST[3])
    c.vline(12, 12, 24, ST[1])
    c.vline(9, 13, 24, ST[1])   # crisp dark left edge leaving air gap at x=8!
    c.set(10, 25, ST[5]); c.set(11, 25, ST[3])
    # Magnetic top cradle bridge (x=7..10, y=11..12)
    c.hline(7, 10, 11, ST[5])
    c.hline(8, 10, 12, ST[3])

    # Magnetic dark-gunmetal concentrator nozzle docked on right of stand (x=12..14, y=17..20)
    c.rect(12, 17, 14, 20, KR[2])
    c.hline(12, 13, 17, KR[4])
    c.vline(14, 17, 20, KR[0])
    c.set(13, 21, KR[1])

    # --- Iconic Metallic-Pink Supersonic Hairdryer (y=3..19) ---
    # Satin-gunmetal & metallic-pink handle hanging cleanly in air (x=5..7, y=10..19)
    # Note x=8 is transparent CLEAR for y=13..23 so handle & slim chrome stem read as distinct parts!
    c.vline(4, 11, 18, KR[0])
    c.vline(5, 10, 18, KR[5])
    c.vline(6, 10, 18, KR[3])
    c.vline(7, 11, 18, KR[1])
    # Metallic-pink control collar & bottom cord strain-relief on handle
    c.hline(5, 6, 11, PK[4]); c.set(7, 11, PK[2])
    c.hline(5, 6, 18, PK[3]); c.set(5, 19, KR[0]); c.set(6, 19, KR[0])
    # Thin power cord curving gently down to behind base
    c.set(6, 20, KR[2]); c.set(7, 21, KR[2]); c.set(8, 22, KR[1])

    # Cylindrical hollow-ring supersonic head in 3/4 view (x=2..12, y=3..10)
    c.hline(4, 11, 3, PK[0])
    c.hline(4, 11, 10, PK[0])
    c.vline(12, 4, 9, PK[0])
    for x in range(6, 12):
        c.set(x, 4, PK[5])  # bright metallic rose top specular line
        c.set(x, 5, PK[4])
        c.set(x, 6, PK[3])
        c.set(x, 7, PK[3])
        c.set(x, 8, PK[2])
        c.set(x, 9, PK[1])
    # Tiny glowing white & rose control LEDs on rear face
    c.set(10, 6, W[6]); c.set(10, 7, PK[5])

    # Front 3/4 circular Air-Multiplier nozzle ring with hollow center (x=2..6, y=3..10)
    c.hline(3, 5, 3, KR[0])
    c.hline(3, 5, 10, KR[0])
    c.vline(2, 4, 9, KR[0])
    c.vline(6, 4, 9, KR[1])
    for y in range(4, 10):
        for x in range(3, 6):
            c.set(x, y, KR[3] if (x + y <= 9) else KR[2])
    c.set(3, 4, CW[4])
    # Genuine hollow bladeless aperture (x=4, y=6..7)
    c.set(4, 5, CW[5])
    c.set(4, 6, CLEAR)
    c.set(4, 7, CLEAR)
    c.set(4, 8, ST[3])

    return c.save("mo2k-c03-hairdryer-stand")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-valet-stand (1x3 = 16x48, Class C)
#    Classic mahogany gentleman's suit valet stand holding a navy blazer,
#    crisp shirt, and leather oxfords below.
# ---------------------------------------------------------------------------
def gen_valet_stand() -> Path:
    c = Canvas(1, 3)  # 16x48
    NV = P["navy"]
    W = P["white"]
    CW = P["coolwhite"]
    RD = P["red"]
    MP = P["maple"]
    WD = P["wood"]
    DW = P["darkwood"]
    FW = P["floorwood"]
    CD = P["cedar"]
    YL = P["yellow"]
    KR = P["kuro"]
    PV = P["pavement"]

    # Ground shadow (bottom-right)
    c.rect(3, 44, 14, 46, PV[0])
    c.hline(4, 15, 45, PV[1])

    # --- 3/4 Mahogany Valet Shoe-Rack Base Platform (x=2..13, y=40..45) ---
    c.hline(2, 13, 40, DW[0])
    c.rect(3, 41, 12, 43, MP[2])
    c.hline(3, 12, 41, MP[3])   # mahogany slatted platform
    c.hline(3, 12, 44, MP[1])   # front plinth rim
    c.hline(2, 13, 45, DW[0])
    c.vline(2, 40, 44, DW[0])
    c.vline(13, 40, 44, DW[0])
    # Center mahogany gap visible between left & right oxford shoes (x=7..8)
    c.vline(7, 41, 43, MP[2])
    c.vline(8, 41, 43, DW[1])

    # --- Mahogany Valet Vertical Uprights & Trouser Bar (y=26..40) ---
    c.vline(3, 27, 40, MP[0]); c.vline(4, 27, 39, MP[3])
    c.vline(11, 27, 39, MP[2]); c.vline(12, 27, 40, MP[0])
    c.hline(4, 11, 29, MP[4])

    # Folded charcoal wool dress trousers draped over mid-bar (x=5..10, y=28..36)
    c.rect(5, 28, 10, 35, KR[4])
    c.vline(5, 28, 35, KR[5])
    c.vline(7, 29, 35, KR[2])
    c.vline(10, 28, 35, KR[2])
    c.hline(5, 10, 36, KR[1])

    # --- Distinct Pair of Polished Chestnut Leather Oxford Shoes (y=38..43) ---
    # Left Oxford shoe (x=3..6, y=38..43) — clearly separated from right shoe!
    c.hline(4, 5, 38, DW[0])                      # dark collar opening
    c.set(3, 39, DW[0]); c.set(4, 39, WD[3]); c.set(5, 39, DW[1]); c.set(6, 39, DW[0])
    c.set(3, 40, DW[0]); c.set(4, 40, FW[3]); c.set(5, 40, FW[2]); c.set(6, 40, DW[0])
    c.set(3, 41, DW[0]); c.set(4, 41, FW[4]); c.set(5, 41, FW[3]); c.set(6, 41, WD[1])
    c.set(3, 42, WD[1]); c.set(4, 42, CD[5]); c.set(5, 42, FW[3]); c.set(6, 42, DW[0])  # toe shine
    c.hline(3, 6, 43, DW[0])                      # dark welt sole

    # Right Oxford shoe (x=9..12, y=38..43)
    c.hline(10, 11, 38, DW[0])
    c.set(9, 39, DW[0]); c.set(10, 39, WD[3]); c.set(11, 39, DW[1]); c.set(12, 39, DW[0])
    c.set(9, 40, DW[0]); c.set(10, 40, FW[3]); c.set(11, 40, FW[2]); c.set(12, 40, DW[0])
    c.set(9, 41, DW[0]); c.set(10, 41, FW[4]); c.set(11, 41, FW[3]); c.set(12, 41, WD[1])
    c.set(9, 42, WD[1]); c.set(10, 42, CD[5]); c.set(11, 42, FW[3]); c.set(12, 42, DW[0])
    c.hline(9, 12, 43, DW[0])

    # --- Top Mahogany Hanger Crest, Brass Finial, Crisp Shirt & Silk Tie ---
    c.set(7, 2, YL[5]); c.set(8, 2, YL[3])
    c.hline(6, 9, 3, MP[3]); c.set(7, 3, MP[4])

    # Crisp white dress shirt collar & V-placket (x=6..9, y=4..13)
    c.hline(6, 9, 4, CW[1])
    c.set(6, 5, W[6]); c.set(9, 5, W[5])
    c.set(6, 6, W[6]); c.set(9, 6, CW[4])
    c.rect(7, 5, 8, 12, W[5])
    # Burgundy silk necktie
    c.set(7, 5, RD[2]); c.set(8, 5, MP[1])
    for ty in range(6, 13):
        c.set(7, ty, RD[3] if ty % 2 == 0 else RD[4])
        c.set(8, ty, RD[2])

    # --- Tailored Deep-Navy Gentleman's Suit Blazer (x=1..14 shoulders -> x=2..13 hem) ---
    c.hline(4, 5, 5, NV[0]); c.hline(10, 11, 5, NV[0])
    c.hline(2, 5, 6, NV[4]); c.set(2, 6, NV[0])
    c.hline(10, 13, 6, NV[3]); c.set(13, 6, NV[0])
    # Broad structured shoulders at y=7..12 (x=1..14) tapering smoothly to x=2..13
    for y in range(7, 27):
        wide = y <= 13
        lx_s = 1 if wide else 2
        rx_s = 14 if wide else 13
        c.set(lx_s, y, NV[0])
        c.set(rx_s, y, NV[0])
        if y == 7:
            c.hline(2, 5, 7, NV[5])
            c.hline(10, 13, 7, NV[3])
            continue
        # Left sleeve
        for sx in range(lx_s + 1, 4):
            c.set(sx, y, NV[4] if (sx == 2 and y <= 12) else (NV[3] if y < 22 else NV[2]))
        # Right sleeve
        for sx in range(12, rx_s):
            c.set(sx, y, NV[2] if (sx == 12 and y <= 12) else NV[1])
        # Blazer chest & waist (x=4..11)
        for x in range(4, 12):
            if y <= 12 and x in (7, 8):
                continue
            if y == 13 and x == 7:
                c.set(x, y, RD[3])
                continue
            c.set(x, y, NV[3] if x <= 7 else NV[2])
        if 10 <= y <= 24:
            c.set(4, y, NV[1])
            c.set(11, y, NV[0])

    # Close outer step at y=13->14
    c.set(1, 13, NV[0]); c.set(14, 13, NV[0])

    # Notched lapels (x=5..6 and x=9..10, y=6..14)
    for ly in range(6, 14):
        lx_lapel = 5 if ly <= 9 else 6
        rx_lapel = 10 if ly <= 9 else 9
        c.set(lx_lapel, ly, NV[4])
        c.set(rx_lapel, ly, NV[3])
    c.set(5, 9, NV[0]); c.set(10, 9, NV[0])

    # Crisp white pocket square + two gold blazer buttons
    c.set(9, 11, W[6]); c.set(10, 11, CW[4])
    c.hline(9, 10, 12, NV[1])
    c.set(7, 16, YL[4])
    c.set(7, 19, YL[4])
    c.vline(8, 15, 26, NV[1])
    c.hline(5, 6, 21, NV[1]); c.hline(9, 10, 21, NV[1])

    # Crisp white shirt cuffs peeking 1px at sleeve bottoms (y=25) & blazer hem (y=27)
    c.set(3, 25, W[6]); c.set(12, 25, CW[4])
    c.set(3, 26, NV[0]); c.set(12, 26, NV[0])
    c.hline(4, 11, 27, NV[0])
    c.set(7, 26, NV[0]); c.set(8, 26, NV[0])

    return c.save("mo2k-c03-valet-stand")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-vanity-stool-velv (1x1 = 16x16, Class A)
#     Round dusty-rose pleated velvet vanity stool with brushed brass base ring.
# ---------------------------------------------------------------------------
def gen_vanity_stool_velv() -> Path:
    c = Canvas(1, 1)  # 16x16
    PK = P["pink"]
    KN = P["kinari"]
    YL = P["yellow"]
    PV = P["pavement"]

    # Ground shadow (bottom-right)
    c.hline(4, 14, 14, PV[0])
    c.hline(12, 14, 13, PV[0])
    c.hline(6, 13, 15, PV[1])

    # --- 5px Deep 3/4 Elliptical Dusty-Rose Velvet Cushion Top (y=2..6) ---
    c.hline(5, 10, 2, PK[0])
    # y=3
    c.set(3, 3, PK[0]); c.set(4, 3, PK[1])
    c.hline(5, 9, 3, PK[5]); c.set(10, 3, PK[4])
    c.set(11, 3, PK[1]); c.set(12, 3, PK[0])
    # y=4
    c.set(2, 4, PK[0])
    c.hline(3, 12, 4, PK[4])
    c.hline(4, 7, 4, PK[5]); c.set(5, 4, KN[4])  # plush velvet sheen
    c.set(7, 4, PK[2]); c.set(8, 4, PK[3])       # central tufted button dimple
    c.set(13, 4, PK[0])
    # y=5
    c.set(2, 5, PK[0])
    c.hline(3, 12, 5, PK[3])
    c.hline(4, 8, 5, PK[4])
    c.set(13, 5, PK[0])
    # y=6 (front rounded crown of 3/4 top cushion)
    c.set(2, 6, PK[0])
    c.hline(3, 12, 6, PK[4])
    c.hline(4, 8, 6, PK[5])
    c.hline(10, 12, 6, PK[3])
    c.set(13, 6, PK[0])

    # --- Vertical Channel-Pleated Dusty-Rose Velvet Drum Body (y=7..11) ---
    # 5 rounded vertical pleats across x=3..12
    pleat_top = [PK[4], PK[3], PK[1], PK[4], PK[3], PK[1], PK[3], PK[2], PK[1], PK[2]]
    pleat_bot = [PK[3], PK[2], PK[0], PK[3], PK[2], PK[0], PK[2], PK[1], PK[0], PK[1]]
    for y in range(7, 12):
        c.set(2, y, PK[0])
        c.set(13, y, PK[0])
        row_pal = pleat_top if y <= 9 else pleat_bot
        for idx, x in enumerate(range(3, 13)):
            col = row_pal[idx]
            if y == 7 and col == PK[4]:
                col = PK[5]  # upper velvet catchlight on left ribs
            c.set(x, y, col)

    # --- Brushed Brass Circular Base Ring (y=12..13) ---
    c.set(2, 12, YL[0]); c.set(13, 12, YL[0])
    brass_cols = [YL[4], YL[5], YL[5], YL[4], YL[4], YL[3], YL[3], YL[2], YL[2], YL[1]]
    for idx, x in enumerate(range(3, 13)):
        c.set(x, 12, brass_cols[idx])
    # Curved bottom rim of brass ring (y=13..14)
    c.set(3, 13, YL[0]); c.set(12, 13, YL[0])
    for idx, x in enumerate(range(4, 12)):
        c.set(x, 13, brass_cols[idx + 1] if idx < 5 else YL[1])
    c.hline(4, 11, 14, YL[0])

    return c.save("mo2k-c03-vanity-stool-velv")


# ---------------------------------------------------------------------------
# 4x Preview Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c03-vanity-hollywood", "B (2x3)", gen_vanity_hollywood),
    ("mo2k-c03-vanity-wood-round", "B (2x3)", gen_vanity_wood_round),
    ("mo2k-c03-vanity-compact", "A (2x2)", gen_vanity_compact),
    ("mo2k-c03-mirror-full-arch", "B (1x3)", gen_mirror_full_arch),
    ("mo2k-c03-mirror-full-wave", "B (1x3)", gen_mirror_full_wave),
    ("mo2k-c03-jewelry-cabinet", "A (1x2)", gen_jewelry_cabinet),
    ("mo2k-c03-perfume-tray", "B (1x1)", gen_perfume_tray),
    ("mo2k-c03-hairdryer-stand", "C (1x2)", gen_hairdryer_stand),
    ("mo2k-c03-valet-stand", "C (1x3)", gen_valet_stand),
    ("mo2k-c03-vanity-stool-velv", "A (1x1)", gen_vanity_stool_velv),
]


def render_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 220, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, cls_tag, png_path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        x0, y0 = col * cell_w, row * cell_h
        # Dual light/dark checkerboard stage so silhouettes & dark outlines are crystal clear
        stage_x0, stage_y0 = x0 + 8, y0 + 34
        stage_x1, stage_y1 = x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([stage_x0, stage_y0, stage_x1, stage_y1], fill=(56, 62, 76, 255), outline=(88, 96, 116, 255))
        # Subtle 16px*4 = 64px tile grid lines inside stage
        im = Image.open(png_path).convert("RGBA")
        scaled = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = stage_x0 + ((stage_x1 - stage_x0) - scaled.width) // 2
        py = stage_y0 + ((stage_y1 - stage_y0) - scaled.height) // 2
        # Draw subtle 4x tile footprint guide behind sprite
        for gx in range(0, scaled.width + 1, 64):
            draw.line([(px + gx, py), (px + gx, py + scaled.height)], fill=(72, 79, 96, 255))
        for gy in range(0, scaled.height + 1, 64):
            draw.line([(px, py + gy), (px + scaled.width, py + gy)], fill=(72, 79, 96, 255))
        sheet.alpha_composite(scaled, (px, py))

        short = item_id.replace("mo2k-c03-", "")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {short}", fill=(238, 242, 250, 255))
        draw.text((x0 + 10, y0 + 19), f"Class {cls_tag}  [{im.width}x{im.height}]", fill=(168, 182, 208, 255))

    sheet.save(PREVIEW_4X_PATH)
    return PREVIEW_4X_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, cls_tag, fn in ITEMS:
        out = fn()
        generated.append((item_id, cls_tag, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = render_preview_4x(generated)
    print(f"Rendered 4x preview -> {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
