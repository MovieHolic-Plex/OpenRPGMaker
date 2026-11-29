#!/usr/bin/env python3
"""
1-Pass Carbon Medium pixel-art generator for Fallen Star (atlas_biome_interior P0)
Wave 1: Medieval-fantasy RPG interior containers & storage (6 pieces).
"""

from __future__ import annotations

import json
import os
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
PALETTE_PATH = os.path.join(ROOT, "harness/object-gen-v2/palettes/fable-city.json")
OUT_DIR = os.path.join(ROOT, "tiledata/atlas-biome-interior/ogv2-fallen-p0/pieces")

T = (0, 0, 0, 0)


def load_palette(path: str) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            hx_clean = hx.lstrip("#")
            rgb = (int(hx_clean[0:2], 16), int(hx_clean[2:4], 16), int(hx_clean[4:6], 16))
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_palette(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: list[list[tuple[int, int, int, int]]] = [[T for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            raise ValueError(f"Pixel ({x}, {y}) out of bounds for {self.w}x{self.h}")
        self.grid[y][x] = col

    def row(self, y: int, x_start: int, cols: list[tuple[int, int, int, int]]) -> None:
        for i, col in enumerate(cols):
            self.px(x_start + i, y, col)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, col)

    def save(self, filename: str) -> str:
        os.makedirs(OUT_DIR, exist_ok=True)
        out_path = os.path.join(OUT_DIR, filename)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [col for r in self.grid for col in r]
        im.putdata(flat)
        im.save(out_path, "PNG")
        return out_path


def gen_barrel() -> tuple[str, int, int]:
    """1. fs-p0-barrel.png (16x16): Oak storage barrel with recessed plank lid, bung, 2 riveted steel hoops."""
    c = Canvas(16, 16)
    W = lambda i: C("wood", i)
    CD = lambda i: C("cedar", i)
    DW = lambda i: C("darkwood", i)
    ST = lambda i: C("steel", i)
    KU = lambda i: C("kuro", i)

    # Elliptical 3/4 top rim & recessed lid (y=1..6, ~43% of body height)
    c.row(1, 5, [W(0), W(1), W(1), W(1), W(0), DW(0)])
    c.row(2, 3, [W(0), W(4), CD(5), CD(5), CD(4), CD(4), W(5), W(4), W(2), DW(0)])
    # Recessed wooden head planks + plank seams (x=6, x=9) + cork bung stopper at (8,4)
    c.row(3, 2, [W(0), CD(4), W(2), W(3), DW(2), W(3), W(3), DW(2), W(2), DW(3), W(3), DW(0)])
    c.row(4, 2, [W(0), CD(5), W(4), CD(3), W(2), CD(4), CD(6), DW(2), W(4), W(3), W(3), DW(0)])
    c.row(5, 2, [W(0), CD(5), CD(5), W(4), W(2), W(5), W(4), W(2), W(3), W(4), W(2), DW(0)])

    # Front rim highlight + upper steel hoop starting to curve down from sides (y=6..7)
    c.row(6, 2, [ST(0), ST(3), ST(4), CD(5), CD(6), CD(5), CD(4), W(5), W(4), ST(2), ST(1), ST(0)])
    c.row(7, 2, [W(0), ST(3), ST(4), ST(6), ST(4), ST(3), ST(3), ST(5), ST(2), ST(1), W(2), DW(0)])

    # Curved oak staves with vertical stave seams (x=4, 7, 10) & cylindrical shading
    c.row(8, 2, [W(0), W(3), DW(2), CD(4), W(5), W(2), W(4), W(3), DW(2), W(2), DW(3), DW(0)])
    c.row(9, 2, [W(0), W(4), W(2), CD(5), CD(4), W(2), W(5), W(4), DW(2), W(3), DW(3), DW(0)])
    c.row(10, 2, [W(0), W(4), W(2), CD(4), W(5), W(2), W(4), W(3), DW(2), W(2), DW(2), DW(0)])

    # Lower riveted steel hoop curving in 3/4 arc (y=11..12)
    c.row(11, 2, [ST(0), ST(3), ST(4), W(5), W(4), W(2), W(3), W(3), ST(2), ST(1), ST(1), ST(0)])
    c.row(12, 3, [ST(0), ST(3), ST(5), ST(4), ST(3), ST(2), ST(4), ST(2), ST(1), ST(0), KU(0)])

    # Lower stave taper & soft contour + crisp opaque ground tuck
    c.row(13, 3, [W(0), W(3), W(4), W(4), DW(2), W(3), W(2), DW(2), DW(1), DW(0), KU(0)])
    c.row(14, 4, [W(0), W(1), DW(1), DW(1), DW(1), DW(0), DW(0), DW(0), KU(0)])
    c.hline(6, 11, 15, KU(0))

    c.save("fs-p0-barrel.png")
    return ("fs-p0-barrel.png", 16, 16)


def gen_quench_barrel() -> tuple[str, int, int]:
    """2. fs-p0-quench-barrel.png (16x16): Blacksmith quench water barrel with open wet rim & shimmering water."""
    c = Canvas(16, 16)
    W = lambda i: C("wood", i)
    CD = lambda i: C("cedar", i)
    DW = lambda i: C("darkwood", i)
    ST = lambda i: C("steel", i)
    GL = lambda i: C("glass", i)
    TL = lambda i: C("teal", i)
    TI = lambda i: C("tile", i)
    KU = lambda i: C("kuro", i)

    # Open barrel top rim + dark wet inner stave overhang + shimmering water with crescent highlight
    c.row(1, 5, [W(0), DW(2), DW(2), DW(2), W(0), DW(0)])
    c.row(2, 3, [W(0), W(4), DW(2), GL(0), GL(0), GL(0), DW(1), W(3), W(2), DW(0)])
    c.row(3, 2, [W(0), CD(4), GL(1), GL(6), GL(6), GL(5), TL(3), GL(3), GL(2), GL(1), W(3), DW(0)])
    c.row(4, 2, [W(0), CD(4), GL(2), GL(6), GL(4), TL(3), GL(4), GL(5), GL(3), TI(2), W(2), DW(0)])
    c.row(5, 2, [W(0), CD(4), W(5), GL(3), GL(4), GL(4), TL(2), GL(3), GL(2), W(3), DW(3), DW(0)])

    # Damp front wooden chime + heavy forged iron upper hoop
    c.row(6, 2, [ST(0), ST(2), ST(4), CD(4), CD(5), W(5), W(4), W(4), W(3), ST(2), ST(1), ST(0)])
    c.row(7, 2, [W(0), ST(2), ST(5), ST(3), ST(3), ST(5), ST(2), ST(2), ST(4), ST(1), DW(3), DW(0)])

    # Seasoned smithy oak staves (slightly darker damp streak under water lip at x=6)
    c.row(8, 2, [W(0), W(3), DW(2), CD(3), DW(3), DW(2), W(3), W(3), DW(2), W(2), DW(2), DW(0)])
    c.row(9, 2, [W(0), W(4), DW(2), CD(4), W(5), W(2), W(4), W(3), DW(2), W(2), DW(2), DW(0)])
    c.row(10, 2, [W(0), W(3), DW(2), W(5), W(4), W(2), W(4), W(3), DW(2), DW(3), DW(2), DW(0)])

    # Lower forged iron hoop
    c.row(11, 2, [ST(0), ST(2), ST(4), W(4), W(4), DW(2), W(3), DW(3), ST(2), ST(1), ST(1), ST(0)])
    c.row(12, 3, [ST(0), ST(2), ST(5), ST(3), ST(3), ST(4), ST(2), ST(2), ST(1), ST(0), KU(0)])

    # Bottom taper & ground contact
    c.row(13, 3, [W(0), W(3), W(4), W(3), DW(2), W(3), DW(3), DW(2), DW(1), DW(0), KU(0)])
    c.row(14, 4, [W(0), DW(1), DW(1), DW(1), DW(1), DW(0), DW(0), DW(0), KU(0)])
    c.hline(6, 11, 15, KU(0))

    c.save("fs-p0-quench-barrel.png")
    return ("fs-p0-quench-barrel.png", 16, 16)


def gen_crate() -> tuple[str, int, int]:
    """3. fs-p0-crate.png (16x16): Reinforced wooden shipping crate with 3/4 plank lid, frame, slats & diagonal brace."""
    c = Canvas(16, 16)
    W = lambda i: C("wood", i)
    CD = lambda i: C("cedar", i)
    DW = lambda i: C("darkwood", i)
    ST = lambda i: C("steel", i)
    KU = lambda i: C("kuro", i)

    # 3/4 Top plane (y=1..5, with slight 1px perspective taper at y=1)
    c.row(1, 2, [W(0), W(1), W(1), W(1), W(1), W(1), W(1), W(1), W(1), W(1), W(0), DW(0)])
    # Back bevelled lid frame rail + corner nails
    c.row(2, 1, [W(0), ST(4), CD(5), CD(6), CD(5), CD(5), CD(4), CD(4), CD(4), CD(3), CD(3), ST(3), W(3), DW(0)])
    # Top lid plank 1 + recessed inner frame
    c.row(3, 1, [W(0), CD(5), W(4), CD(4), CD(5), CD(4), CD(4), CD(3), CD(4), CD(3), W(5), W(3), W(3), DW(0)])
    # Top lid horizontal plank seam + plank 2
    c.row(4, 1, [W(0), CD(5), W(3), W(3), CD(2), W(3), CD(2), W(3), W(3), DW(4), W(3), W(2), W(3), DW(0)])
    # Bright bevelled front edge of top lid + corner nails
    c.row(5, 1, [W(0), ST(5), CD(6), CD(6), CD(5), CD(5), CD(5), CD(4), CD(4), CD(4), CD(3), ST(3), W(3), DW(0)])

    # Overhang shadow & top front frame rail (y=6)
    c.row(6, 1, [W(0), ST(3), W(3), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), W(3), ST(2), DW(0)])

    # Front framed body (y=7..13):
    # Vertical stiles at x=2..3 and x=12..13; recessed horizontal slats in x=4..11;
    # Diagonal wooden brace running from top-left (4,7)-(5,7) to bottom-right (10,12)-(11,12)
    # Row 7: Slat 1 + brace start at x=4..5
    c.row(7, 1, [W(0), CD(4), W(5), ST(4), CD(5), DW(3), W(4), W(4), W(3), W(3), DW(3), W(4), W(2), DW(0)])
    # Row 8: Slat seam + brace at x=5..6
    c.row(8, 1, [W(0), CD(4), W(4), DW(2), CD(4), CD(5), DW(2), DW(2), DW(2), DW(2), DW(1), W(4), W(2), DW(0)])
    # Row 9: Slat 2 + brace at x=6..7
    c.row(9, 1, [W(0), CD(4), W(5), DW(3), W(4), DW(2), CD(4), CD(5), W(4), W(3), DW(3), W(3), W(2), DW(0)])
    # Row 10: Slat seam + brace at x=8..9
    c.row(10, 1, [W(0), CD(3), W(4), DW(2), DW(2), DW(2), DW(2), CD(4), CD(5), DW(2), DW(1), W(3), W(2), DW(0)])
    # Row 11: Slat 3 + brace at x=9..10
    c.row(11, 1, [W(0), CD(3), W(4), DW(3), W(4), W(4), W(3), DW(2), CD(4), CD(4), DW(3), W(3), W(2), DW(0)])
    # Row 12: Lower slat recess + brace end at x=10..11 with iron nail
    c.row(12, 1, [W(0), CD(3), W(4), DW(2), DW(3), W(3), W(3), DW(3), DW(2), CD(3), ST(3), W(3), W(1), DW(0)])
    # Row 13: Bottom horizontal frame rail + corner iron nails
    c.row(13, 1, [W(0), ST(3), CD(3), W(5), W(4), W(4), W(4), W(3), W(3), W(3), W(2), W(2), ST(1), DW(0)])
    # Row 14: Soft darkwood contour
    c.row(14, 1, [W(0), DW(1), DW(1), DW(1), DW(1), DW(1), DW(0), DW(0), DW(0), DW(0), DW(0), DW(0), DW(0), DW(0)])
    # Row 15: Crisp 1px opaque ground shadow
    c.hline(2, 14, 15, KU(0))

    c.save("fs-p0-crate.png")
    return ("fs-p0-crate.png", 16, 16)


def gen_chest() -> tuple[str, int, int]:
    """4. fs-p0-chest.png (16x16): Fantasy wooden chest with arched 3/4 lid, twin brass straps & center lockplate."""
    c = Canvas(16, 16)
    W = lambda i: C("wood", i)
    CD = lambda i: C("cedar", i)
    DW = lambda i: C("darkwood", i)
    CH = lambda i: C("cha", i)
    YL = lambda i: C("yellow", i)
    OR = lambda i: C("orange", i)
    ST = lambda i: C("steel", i)
    KU = lambda i: C("kuro", i)

    # Rounded arched 3/4 lid (y=2..6, straps at x=4..5 and x=10..11)
    c.row(2, 3, [W(0), OR(0), OR(0), W(1), W(1), W(1), W(1), OR(0), DW(0), DW(0)])
    c.row(3, 2, [W(0), CH(3), YL(3), OR(3), CH(4), CH(4), CH(3), CH(3), YL(3), OR(2), W(2), DW(0)])
    # Crown highlight strip across arched lid + bright brass specular glints
    c.row(4, 1, [W(0), CD(5), CD(6), YL(5), YL(4), CD(6), CD(5), CD(5), CD(5), YL(4), YL(3), CD(4), W(4), DW(0)])
    c.row(5, 1, [W(0), CD(4), W(5), YL(4), OR(3), W(5), W(5), W(4), W(4), YL(3), OR(2), W(4), W(3), DW(0)])
    c.row(6, 1, [W(0), W(4), CD(4), ST(5), YL(3), CD(4), CD(4), W(5), W(4), ST(4), OR(2), W(3), W(2), DW(0)])

    # Lid-to-box dark seam (y=7) bridged at x=7..8 by top of brass clasp
    c.row(7, 1, [DW(0), DW(1), DW(1), OR(1), DW(1), DW(1), YL(4), YL(3), DW(1), OR(1), DW(1), DW(1), DW(1), DW(0)])

    # Front chest box (y=8..11) with twin straps (x=4..5, 10..11) & center shield lockplate (x=6..9)
    c.row(8, 1, [W(0), CH(4), W(4), YL(3), OR(2), YL(5), YL(4), YL(4), OR(3), YL(3), OR(2), W(3), DW(3), DW(0)])
    c.row(9, 1, [W(0), CH(4), W(4), YL(4), OR(2), YL(4), DW(0), DW(1), YL(2), YL(3), OR(1), W(3), DW(3), DW(0)])
    c.row(10, 1, [W(0), DW(2), DW(2), YL(3), OR(2), YL(3), DW(0), YL(3), OR(2), YL(2), OR(1), DW(2), DW(2), DW(0)])
    c.row(11, 1, [W(0), W(4), W(3), ST(4), OR(2), W(3), YL(2), OR(2), W(3), ST(3), OR(1), W(2), DW(2), DW(0)])

    # Sturdy moulded base trim & brass corner brackets/feet (y=12..14)
    c.row(12, 1, [W(0), YL(3), OR(3), W(5), W(4), W(4), W(4), W(3), W(3), W(3), YL(2), OR(2), W(2), DW(0)])
    c.row(13, 1, [DW(0), YL(2), OR(2), DW(3), W(2), DW(0), DW(0), DW(0), DW(0), DW(2), OR(2), OR(1), DW(1), DW(0)])
    c.row(14, 1, [DW(0), DW(0), DW(0), DW(0), DW(0), KU(0), KU(0), KU(0), KU(0), DW(0), DW(0), DW(0), DW(0), DW(0)])
    c.hline(2, 14, 15, KU(0))

    c.save("fs-p0-chest.png")
    return ("fs-p0-chest.png", 16, 16)


def gen_cupboard() -> tuple[str, int, int]:
    """5. fs-p0-cupboard.png (16x32): 1x2 medieval dresser/cupboard with runner cloth, jug/mug, 3 drawers & feet."""
    c = Canvas(16, 32)
    W = lambda i: C("wood", i)
    CD = lambda i: C("cedar", i)
    DW = lambda i: C("darkwood", i)
    CR = lambda i: C("cream", i)
    SN = lambda i: C("stone", i)
    WH = lambda i: C("white", i)
    TI = lambda i: C("tile", i)
    BL = lambda i: C("blue", i)
    RD = lambda i: C("red", i)
    YL = lambda i: C("yellow", i)
    OR = lambda i: C("orange", i)
    KU = lambda i: C("kuro", i)

    # Top back contour of dresser (y=5, x=2..13 slight 3/4 taper; y=6..12 x=1..14 top surface)
    c.hline(2, 13, 5, W(0))
    c.px(13, 5, DW(0))

    # Fill 3/4 wooden top surface (y=6..11, x=1..14) before placing runner cloth & tabletop ceramics
    for y in range(6, 12):
        c.px(1, y, W(0))
        c.px(2, y, CD(5) if y < 10 else CD(6))
        for x in range(3, 13):
            col = CD(4) if (x + y) % 5 != 0 else W(5)
            if x >= 10:
                col = W(5) if y < 9 else CD(4)
            c.px(x, y, col)
        c.px(13, y, W(4))
        c.px(14, y, DW(0))
    # Subtle wood plank seam across top surface at y=8
    c.hline(2, 13, 8, W(4))

    # Moulded front edge of top surface (y=12) + overhang shadow (y=13)
    c.row(12, 1, [W(0), CD(6), CD(6), CD(5), CD(5), CD(5), CD(5), CD(4), CD(4), CD(4), CD(4), W(5), W(4), DW(0)])
    c.row(13, 1, [W(0), DW(2), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(2), DW(0)])

    # Folded cream runner cloth on left-center of top (x=3..8, y=6..13 with 1px front drape)
    c.row(6, 3, [CR(3), CR(5), CR(5), CR(4), CR(3), W(3)])
    c.row(7, 3, [CR(5), CR(6), CR(5), CR(5), CR(4), W(3)])
    c.row(8, 3, [CR(4), CR(5), CR(5), CR(4), CR(3), W(3)])
    c.row(9, 3, [CR(5), CR(6), CR(5), CR(5), CR(4), W(3)])
    c.row(10, 3, [CR(5), RD(3), RD(3), RD(2), CR(3), W(3)])  # woven red tapestry stripe
    c.row(11, 3, [CR(6), CR(6), CR(5), CR(5), CR(4), W(3)])
    c.row(12, 4, [CR(5), CR(4), CR(4), CR(2)])  # runner draping over front lip
    c.row(13, 4, [RD(2), CR(3), CR(2), DW(1)])  # hem tip overhang

    # Small stoneware mug sitting on runner cloth (x=5..7, y=7..9)
    c.row(7, 5, [DW(2), SN(5), SN(3)])
    c.row(8, 5, [SN(6), SN(4), SN(2)])
    c.px(8, 8, SN(3))  # tiny mug handle
    c.row(9, 5, [SN(4), SN(3), CR(2)])

    # Glazed ceramic jug sitting on right side of top surface (x=9..13, y=3..10)
    c.row(3, 10, [SN(2), DW(1), SN(2)])  # jug spout & dark opening
    c.row(4, 10, [CR(5), CR(4), SN(3)])  # jug neck
    c.row(5, 9, [SN(2), CR(6), CR(5), SN(4), SN(3)])  # shoulder + handle top at x=13
    c.row(6, 9, [CR(5), WH(6), CR(5), SN(4), DW(2), SN(3)])  # specular + handle loop at x=14? Keep within x=13!
    # Keep jug cleanly inside x=9..13 so silhouette stays neat
    c.px(14, 6, DW(0))
    c.row(6, 9, [WH(6), CR(5), CR(4), SN(3), SN(4)])  # x=9..13: body x=9..12 + handle x=13
    c.row(7, 9, [BL(4), BL(3), TI(3), TI(2), SN(3)])  # cobalt ceramic glaze band + handle x=13
    c.row(8, 9, [CR(5), CR(4), SN(4), SN(2), W(4)])  # lower belly
    c.row(9, 9, [SN(3), SN(3), SN(2), W(2), W(4)])  # ceramic foot + contact shadow on oak top
    c.row(10, 10, [W(2), W(2), W(3)])

    # Front dresser body with 3 well-defined recessed drawers (y=14..27)
    drawer_ys = [14, 19, 24]
    for idx, dy in enumerate(drawer_ys):
        # 4 rows per drawer: dy..dy+3
        # Row 0: Recessed top shadow + lit top bevel of drawer face
        c.row(
            dy,
            1,
            [W(0), CD(4), DW(2), CD(5), CD(5), CD(4), CD(4), CD(4), CD(4), W(5), W(5), DW(2), W(3), DW(0)],
        )
        # Row 1: Upper drawer face + top of warm brass knob at x=7..8
        c.row(
            dy + 1,
            1,
            [W(0), CD(4), W(5), W(5), W(5), W(4), YL(5), YL(3), W(4), W(4), W(3), DW(3), W(3), DW(0)],
        )
        # Row 2: Lower drawer face + brass knob shadow
        c.row(
            dy + 2,
            1,
            [W(0), W(5), W(4), W(4), W(4), W(3), OR(2), DW(1), W(3), W(3), DW(4), DW(2), W(2), DW(0)],
        )
        # Row 3: Deep bevelled bottom groove of drawer
        c.row(
            dy + 3,
            1,
            [W(0), W(4), DW(2), DW(2), DW(2), DW(2), DW(1), DW(1), DW(2), DW(2), DW(2), DW(1), W(2), DW(0)],
        )
        # Horizontal frame divider rail between drawers (y=18, y=23)
        if idx < 2:
            ry = dy + 4
            c.row(
                ry,
                1,
                [W(0), CD(4), W(5), W(5), W(4), W(4), W(4), W(4), W(3), W(3), W(3), W(3), W(2), DW(0)],
            )

    # Moulded bottom apron (y=28) & short carved wooden feet (y=29..30)
    c.row(28, 1, [W(0), CD(4), W(5), W(4), W(4), W(4), W(3), W(3), W(3), W(3), W(2), W(2), DW(3), DW(0)])
    c.row(29, 1, [W(0), W(4), W(3), DW(3), DW(0), KU(0), KU(0), KU(0), KU(0), DW(0), DW(3), W(2), DW(2), DW(0)])
    c.row(30, 1, [DW(0), DW(1), DW(1), DW(0), T, T, T, T, T, T, DW(0), DW(1), DW(0), DW(0)])
    c.hline(2, 4, 31, KU(0))
    c.hline(11, 14, 31, KU(0))

    c.save("fs-p0-cupboard.png")
    return ("fs-p0-cupboard.png", 16, 32)


def gen_apothecary_drawers() -> tuple[str, int, int]:
    """6. fs-p0-apothecary-drawers.png (16x32): 1x2 apothecary herb cabinet with 2 glass bottles, mortar & 3x5 drawers."""
    c = Canvas(16, 32)
    W = lambda i: C("wood", i)
    CD = lambda i: C("cedar", i)
    DW = lambda i: C("darkwood", i)
    CR = lambda i: C("cream", i)
    SN = lambda i: C("stone", i)
    GL = lambda i: C("glass", i)
    GR = lambda i: C("green", i)
    TL = lambda i: C("teal", i)
    FL = lambda i: C("foliage", i)
    RD = lambda i: C("red", i)
    PK = lambda i: C("pink", i)
    YL = lambda i: C("yellow", i)
    OR = lambda i: C("orange", i)
    KU = lambda i: C("kuro", i)

    # Upper 3/4 walnut cabinet top surface (y=4..9, x=0..15; slight 1px taper at y=4)
    c.hline(1, 14, 4, DW(0))
    for y in range(5, 10):
        c.px(0, y, DW(0))
        c.px(1, y, W(4))
        for x in range(2, 14):
            c.px(x, y, DW(5) if (x + y) % 4 != 0 else DW(4))
        c.px(14, y, DW(3))
        c.px(15, y, DW(0))

    # Prop 1: Emerald/teal glass herb bottle on top-left (x=2..4, y=2..8)
    c.px(3, 2, CD(5))  # cork stopper
    c.row(3, 2, [GL(4), GL(6), GL(3)])  # glass lip
    c.row(4, 2, [GR(3), TL(5), GR(2)])  # bottle shoulder
    c.row(5, 2, [TL(5), GR(4), GR(1)])  # bright specular + emerald liquid
    c.row(6, 2, [GR(3), CR(5), GR(1)])  # tiny paper bottle label
    c.row(7, 2, [GR(2), GR(3), GR(0)])  # lower glass
    c.row(8, 2, [GR(0), DW(1), DW(1)])  # base & shadow

    # Prop 2: Ruby/amber glass tincture bottle (x=5..7, y=3..9)
    c.px(6, 3, CD(4))  # cork
    c.px(6, 4, GL(5))  # narrow glass neck
    c.row(5, 5, [PK(5), RD(4), RD(2)])  # ruby shoulder + glint
    c.row(6, 5, [RD(4), RD(3), RD(1)])
    c.row(7, 5, [RD(3), CR(4), RD(1)])  # tiny label
    c.row(8, 5, [RD(2), RD(1), RD(0)])
    c.row(9, 5, [DW(1), DW(1), DW(2)])  # contact shadow

    # Prop 3: Carved stone mortar & pestle with crushed green herbs (x=9..13, y=4..9)
    c.px(13, 4, CD(6))  # pestle tip sticking out top-right
    c.px(12, 5, CD(4))  # pestle shaft entering bowl
    c.row(6, 9, [SN(5), FL(5), FL(4), SN(4), SN(2)])  # stone rim + crushed green herbs inside
    c.row(7, 9, [SN(6), SN(5), SN(4), SN(3), SN(1)])  # rounded stone bowl
    c.row(8, 9, [DW(2), SN(4), SN(3), SN(2), DW(1)])  # tapered mortar base
    c.row(9, 10, [DW(1), DW(1), DW(2)])  # contact shadow on top surface

    # Moulded top cornice (y=10..11) + upper frame bar (y=12)
    c.row(10, 0, [DW(0), CD(5), CD(5), W(6), W(5), W(5), W(5), W(5), W(4), W(4), W(4), W(4), W(4), W(3), DW(4), DW(0)])
    c.row(11, 0, [DW(0), DW(2), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(1), DW(2), DW(0)])
    c.row(12, 0, [DW(0), W(3), DW(4), DW(4), DW(4), DW(2), DW(4), DW(4), DW(4), DW(3), DW(2), DW(3), DW(3), DW(3), DW(2), DW(0)])

    # Neat 3-column x 5-row grid of tiny herb drawers (y=13..27)
    # Columns: Col 0 = x 1..4 (4px), div x=5, Col 1 = x 6..9 (4px), div x=10, Col 2 = x 11..14 (4px)
    col_starts = [1, 6, 11]
    for r in range(5):
        y0 = 13 + r * 3
        # Frame sides & vertical dividers for the 2 drawer face rows
        for dy in (y0, y0 + 1):
            c.px(0, dy, DW(0))
            c.px(5, dy, DW(1))
            c.px(10, dy, DW(1))
            c.px(15, dy, DW(0))

        for c_idx, xs in enumerate(col_starts):
            # Subtle warm shading left-to-right across the 3 columns + slight aged parchment variation
            left_bevel = W(5) if c_idx == 0 else (W(4) if c_idx == 1 else DW(5))
            right_bevel = W(3) if c_idx < 2 else DW(3)
            lbl_l = CR(6) if (r + c_idx) % 3 != 2 else CR(5)
            lbl_r = CR(4) if (r + c_idx) % 2 == 0 else CR(3)
            pull = YL(4) if c_idx < 2 else YL(3)
            low_wood = W(3) if c_idx == 0 else (DW(4) if c_idx == 1 else DW(3))

            # Drawer top row: wood bevel + 2px micro cream paper label + right wood edge
            c.row(y0, xs, [left_bevel, lbl_l, lbl_r, right_bevel])
            # Drawer bottom row: wood face + glinting brass pull dot
            c.row(y0 + 1, xs, [low_wood, pull, OR(2) if c_idx == 2 else DW(3), DW(2)])

        # Horizontal recessed divider seam below drawer row
        c.px(0, y0 + 2, DW(0))
        c.hline(1, 14, y0 + 2, DW(1))
        c.px(15, y0 + 2, DW(0))

    # Solid plinth base (y=28..30) + 1px ground shadow (y=31)
    c.row(28, 0, [DW(0), W(5), W(4), W(4), W(4), W(4), W(4), W(3), W(3), W(3), W(3), DW(4), DW(4), DW(3), DW(2), DW(0)])
    c.row(29, 0, [DW(0), DW(4), DW(3), DW(3), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), DW(2), DW(1), DW(1), DW(0)])
    c.row(30, 0, [DW(0), DW(0), DW(0), DW(0), KU(0), KU(0), KU(0), KU(0), KU(0), KU(0), KU(0), KU(0), DW(0), DW(0), DW(0), DW(0)])
    c.hline(1, 15, 31, KU(0))

    c.save("fs-p0-apothecary-drawers.png")
    return ("fs-p0-apothecary-drawers.png", 16, 32)


def verify_outputs(specs: list[tuple[str, int, int]]) -> None:
    all_ok = True
    print("Verification Report:")
    for fname, exp_w, exp_h in specs:
        fpath = os.path.join(OUT_DIR, fname)
        im = Image.open(fpath)
        w, h = im.size
        size_ok = im.mode == "RGBA" and (w, h) == (exp_w, exp_h)
        palette_violations = 0
        alpha_violations = 0
        pure_black = 0
        opaque_px = 0

        for r, g, b, a in im.getdata():
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                opaque_px += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in ALLOWED_RGB:
                    palette_violations += 1

        passed = size_ok and palette_violations == 0 and alpha_violations == 0 and pure_black == 0
        status = "PASS" if passed else "FAIL"
        print(
            f"  [{status}] {fname}: size={w}x{h} (expected {exp_w}x{exp_h}), "
            f"opaque={opaque_px}, palette_violations={palette_violations}, "
            f"alpha_violations={alpha_violations}, pure_black={pure_black}"
        )
        if not passed:
            all_ok = False

    if not all_ok:
        sys.exit(1)


def main() -> None:
    specs = [
        gen_barrel(),
        gen_quench_barrel(),
        gen_crate(),
        gen_chest(),
        gen_cupboard(),
        gen_apothecary_drawers(),
    ]
    verify_outputs(specs)


if __name__ == "__main__":
    main()
