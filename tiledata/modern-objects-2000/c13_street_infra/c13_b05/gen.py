#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c13_b05 (거리 자판기·무인기·포토부스·뽑기 10종)
Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not be in palette"


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        c: tuple[int, int, int, int],
        cut_top_corners: bool = True,
    ) -> None:
        self.hline(x0 + (1 if cut_top_corners else 0), x1 - (1 if cut_top_corners else 0), y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0 + (1 if cut_top_corners else 0), y1, c)
        self.vline(x1, y0 + (1 if cut_top_corners else 0), y1, c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int, right_ext: int = 2) -> None:
        """Top-left light source -> crisp opaque bottom-right grounding shadow."""
        sh_dark = PAL["asphalt"][0]
        sh_mid = PAL["pavement"][0]
        self.rect(x0 + 1, y1, x1 + right_ext - 1, y1 + 1, sh_mid)
        self.rect(x1 + 1, y0, x1 + right_ext, y1, sh_mid)
        self.hline(x0 + 2, x1 + right_ext - 1, y1, sh_dark)
        self.vline(x1 + 1, y0 + 1, y1, sh_dark)
        if right_ext >= 2:
            self.px[x1 + right_ext, y0] = (0, 0, 0, 0)
            self.px[x1 + right_ext, y1 + 1] = (0, 0, 0, 0)


def draw_class_a_cabinet(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_depth: int,
    outline: tuple[int, int, int, int],
    top_main: tuple[int, int, int, int],
    top_hi: tuple[int, int, int, int],
    top_shade: tuple[int, int, int, int],
    lip_c: tuple[int, int, int, int],
    eave_c: tuple[int, int, int, int],
    body_main: tuple[int, int, int, int],
    body_hi: tuple[int, int, int, int],
    body_shade: tuple[int, int, int, int],
) -> int:
    """
    Draws an authentic 3/4 orthographic Class-A rectangular body (strictly vertical sides,
    zero trapezoid, generous top plane + 1px front lip + 1px eave shadow + vertical front).
    Returns y_front_start (first row below eave).
    """
    cv.ground_shadow(x0, y1 - 5, x1, y1, right_ext=2)

    ty1 = y0 + top_depth
    cv.rect(x0 + 1, y0 + 1, x1 - 1, ty1, top_main)
    cv.hline(x0 + 2, x1 - 3, y0 + 1, top_hi)
    cv.vline(x0 + 1, y0 + 1, ty1 - 1, top_hi)
    cv.vline(x1 - 1, y0 + 1, ty1, top_shade)
    if top_depth >= 6:
        cv.box_outline(x0 + 3, y0 + 2, x1 - 3, ty1 - 1, top_shade, cut_top_corners=False)
        cv.hline(x0 + 4, x1 - 4, ty1 - 1, top_hi)

    lip_y = ty1 + 1
    eave_y = ty1 + 2
    cv.hline(x0 + 1, x1 - 1, lip_y, lip_c)
    cv.hline(x0 + 1, x1 - 1, eave_y, eave_c)

    fy0 = eave_y + 1
    cv.rect(x0 + 1, fy0, x1 - 1, y1 - 1, body_main)
    cv.vline(x0 + 1, fy0, y1 - 2, body_hi)
    cv.vline(x1 - 1, fy0, y1 - 1, body_shade)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, body_shade)

    cv.hline(x0 + 1, x1 - 1, y0, outline)
    cv.hline(x0 + 1, x1 - 1, y1, outline)
    cv.vline(x0, y0 + 1, y1 - 1, outline)
    cv.vline(x1, y0 + 1, y1 - 1, outline)
    cv.rect(x0 + 2, y1, x0 + 4, y1 + 1, PAL["kuro"][0])
    cv.rect(x1 - 4, y1, x1 - 2, y1 + 1, PAL["kuro"][0])
    return fy0


# ---------------------------------------------------------------------------
# 1. mo2k-c13-vending-jp-red (2x3 = 32x48, Class A)
#    거리 빨간 캔음료 자판기(야간발광)
# ---------------------------------------------------------------------------
def gen_vending_jp_red() -> Image.Image:
    cv = Canvas(2, 3)
    R = PAL["red"]
    M = PAL["maple"]
    W = PAL["white"]
    CR = PAL["cream"]
    ST = PAL["steel"]
    KU = PAL["kuro"]

    draw_class_a_cabinet(
        cv,
        x0=3,
        y0=2,
        x1=28,
        y1=44,
        top_depth=7,
        outline=M[0],
        top_main=R[3],
        top_hi=R[4],
        top_shade=R[2],
        lip_c=R[5],
        eave_c=R[1],
        body_main=R[3],
        body_hi=R[4],
        body_shade=R[2],
    )

    # Backlit glowing display showcase (x=5..20, y=13..31)
    cv.rect(5, 13, 20, 31, KU[1])
    cv.rect(6, 14, 19, 30, CR[6])
    cv.hline(6, 19, 14, PAL["yellow"][5])
    cv.vline(6, 14, 30, W[6])

    # 3 shelves x 4 evenly spaced 2px cans/bottles across x=7..18 (positions 7, 10, 13, 16 + slim can at 18)
    drink_rows = [
        (
            18,
            [
                (7, 2, R[3], W[6], False),
                (10, 2, PAL["orange"][3], PAL["yellow"][5], True),
                (13, 2, PAL["green"][3], W[6], False),
                (16, 2, PAL["blue"][4], W[5], True),
                (19, 1, PAL["yellow"][4], R[3], False),
            ],
        ),
        (
            24,
            [
                (7, 2, PAL["blue"][3], W[6], True),
                (10, 2, PAL["teal"][4], W[6], False),
                (13, 2, PAL["yellow"][4], R[3], False),
                (16, 2, PAL["pink"][3], W[6], True),
                (19, 1, PAL["green"][4], W[6], False),
            ],
        ),
        (
            30,
            [
                (7, 2, PAL["cha"][3], CR[5], False),
                (10, 2, R[4], W[6], False),
                (13, 2, PAL["green"][4], PAL["yellow"][5], True),
                (16, 2, PAL["navy"][4], W[6], False),
                (19, 1, PAL["orange"][4], W[6], False),
            ],
        ),
    ]
    for sy, cans in drink_rows:
        cv.hline(6, 19, sy, ST[4])
        cv.hline(6, 19, sy + 1, ST[1])
        for idx, (cx, cw, c_body, c_lbl, tall) in enumerate(cans):
            cv.rect(cx, sy - 3, cx + cw - 1, sy - 1, c_body)
            cv.p(cx, sy - 2, c_lbl)
            if tall:
                cv.p(cx, sy - 4, W[5])
            cv.p(cx, sy + 1, PAL["green"][5] if idx != 2 else R[4])

    # Right payment & control column (x=21..26, y=13..34)
    cv.rect(21, 13, 26, 34, KU[1])
    cv.rect(22, 14, 25, 33, ST[2])
    cv.rect(22, 15, 25, 17, KU[0])
    cv.p(23, 16, R[4])
    cv.p(24, 16, R[5])
    cv.hline(22, 24, 20, KU[0])
    cv.p(25, 20, PAL["green"][5])
    cv.rect(22, 23, 25, 25, PAL["yellow"][4])
    cv.p(23, 24, PAL["yellow"][5])
    cv.p(23, 27, ST[6])
    cv.p(24, 27, PAL["orange"][4])
    cv.rect(22, 30, 24, 32, KU[0])

    # Dynamic white/crimson ribbon graphic on lower front (x=5..20, y=33..36)
    cv.hline(6, 14, 34, W[6])
    cv.hline(8, 18, 35, W[6])
    cv.hline(5, 11, 35, R[5])
    cv.hline(13, 20, 36, W[5])

    # Illuminated recessed drink pickup slot (x=6..20, y=38..42)
    cv.rect(6, 38, 20, 42, M[0])
    cv.rect(7, 39, 19, 41, KU[1])
    cv.hline(7, 19, 39, ST[3])
    cv.hline(9, 15, 40, PAL["glass"][4])
    cv.hline(22, 25, 39, R[1])
    cv.hline(22, 25, 41, R[1])
    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c13-vending-jp-blue (2x3 = 32x48, Class A)
#    거리 파란 이온음료·생수 자판기 + 옆 페트병 수거함
# ---------------------------------------------------------------------------
def gen_vending_jp_blue() -> Image.Image:
    cv = Canvas(2, 3)
    BL = PAL["blue"]
    NV = PAL["navy"]
    CW = PAL["coolwhite"]
    W = PAL["white"]
    ST = PAL["steel"]
    KU = PAL["kuro"]

    # Main machine (x=2..21, y=2..44)
    draw_class_a_cabinet(
        cv,
        x0=2,
        y0=2,
        x1=21,
        y1=44,
        top_depth=7,
        outline=NV[0],
        top_main=BL[4],
        top_hi=BL[5],
        top_shade=BL[3],
        lip_c=CW[5],
        eave_c=BL[1],
        body_main=CW[4],
        body_hi=CW[5],
        body_shade=BL[4],
    )
    cv.rect(3, 12, 20, 31, BL[3])
    cv.vline(3, 12, 31, BL[4])

    # Cool ice-lit showcase window (x=4..15, y=13..29)
    cv.rect(4, 13, 15, 29, BL[1])
    cv.rect(5, 14, 14, 28, CW[5])
    cv.hline(5, 14, 14, W[6])

    shelves = [
        (18, [BL[4], PAL["teal"][4], BL[5]]),
        (23, [PAL["green"][4], BL[3], PAL["yellow"][4]]),
        (28, [CW[3], PAL["pink"][4], PAL["teal"][3]]),
    ]
    for sy, cols in shelves:
        cv.hline(5, 14, sy, ST[4])
        for i, col in enumerate(cols):
            bx = 6 + i * 3
            cv.rect(bx, sy - 3, bx + 1, sy - 1, col)
            cv.p(bx, sy - 4, W[6])
            cv.p(bx + 1, sy - 2, W[6])
            cv.p(bx, sy, PAL["teal"][5])

    # Payment panel (x=16..19, y=13..30)
    cv.rect(16, 13, 19, 30, KU[1])
    cv.rect(17, 14, 18, 16, PAL["teal"][5])
    cv.rect(17, 18, 18, 19, PAL["yellow"][4])
    cv.p(17, 22, ST[6])
    cv.rect(17, 25, 18, 27, KU[0])

    # Refreshing blue wave splash across white lower front (y=32..37)
    cv.rect(3, 32, 20, 43, CW[5])
    cv.hline(3, 13, 33, BL[5])
    cv.hline(3, 17, 34, BL[4])
    cv.hline(6, 20, 35, BL[4])
    cv.hline(10, 20, 36, BL[3])
    cv.p(17, 32, BL[4])
    cv.rect(16, 33, 18, 34, BL[5])

    # Dispense slot (x=5..17, y=38..42)
    cv.rect(5, 38, 17, 42, NV[1])
    cv.rect(6, 39, 16, 41, KU[1])
    cv.hline(7, 14, 39, PAL["glass"][5])

    # Matching side bottle-recycle bin snuggled directly against x=21 (x=21..29, y=22..44)
    cv.ground_shadow(21, 40, 29, 44, right_ext=2)
    cv.hline(22, 28, 22, NV[0])
    cv.hline(21, 29, 44, NV[0])
    cv.vline(21, 22, 44, NV[0])  # shared clean 1px dark seam against main machine
    cv.vline(29, 23, 44, NV[0])
    # 5px 3/4 top lid (y=23..27) with twin circular bottle drop holes
    cv.rect(22, 23, 28, 27, BL[4])
    cv.hline(22, 28, 23, BL[5])
    cv.rect(23, 24, 24, 25, KU[0])
    cv.rect(26, 24, 27, 25, KU[0])
    cv.hline(22, 28, 28, CW[5])
    cv.hline(22, 28, 29, BL[2])
    # Bin front body (y=30..43)
    cv.rect(22, 30, 28, 43, CW[4])
    cv.vline(22, 30, 43, CW[3])
    cv.vline(28, 30, 43, CW[2])
    cv.rect(22, 30, 28, 32, BL[3])
    # Green eco-recycle emblem on bin front
    cv.rect(24, 35, 26, 37, PAL["green"][4])
    cv.p(25, 36, CW[5])
    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c13-vending-coffee-kr (2x3 = 32x48, Class A)
#    레트로 율무차·밀크커피 종이컵 자판기
# ---------------------------------------------------------------------------
def gen_vending_coffee_kr() -> Image.Image:
    cv = Canvas(2, 3)
    CR = PAL["cream"]
    WD = PAL["wood"]
    CH = PAL["cha"]
    DW = PAL["darkwood"]
    OR = PAL["orange"]
    YL = PAL["yellow"]
    W = PAL["white"]
    KU = PAL["kuro"]

    draw_class_a_cabinet(
        cv,
        x0=5,
        y0=2,
        x1=26,
        y1=44,
        top_depth=7,
        outline=DW[1],
        top_main=CR[4],
        top_hi=CR[5],
        top_shade=CR[2],
        lip_c=CR[6],
        eave_c=WD[2],
        body_main=CR[5],
        body_hi=CR[6],
        body_shade=CR[3],
    )

    # Warm glowing retro marquee (x=7..24, y=13..18)
    cv.rect(7, 13, 24, 18, DW[2])
    cv.rect(8, 14, 23, 17, YL[5])
    cv.hline(8, 23, 17, OR[4])
    cv.rect(9, 15, 11, 16, W[6])
    cv.p(12, 15, W[5])
    cv.p(10, 14, OR[3])
    for gx in (14, 15, 17, 18, 20, 22):
        cv.p(gx, 15, DW[2])
    for gx in (15, 17, 18, 21, 22):
        cv.p(gx, 16, PAL["red"][2])

    # Drink button selection board (x=7..24, y=19..30)
    cv.rect(7, 19, 24, 30, DW[2])
    cv.rect(8, 20, 20, 29, CH[2])
    card_colors = [
        [CH[4], CR[5], WD[3]],
        [OR[4], PAL["kinari"][4], PAL["green"][4]],
    ]
    for r_idx, row_cols in enumerate(card_colors):
        cy = 21 + r_idx * 4
        for c_idx, cup_c in enumerate(row_cols):
            cx = 9 + c_idx * 4
            cv.rect(cx, cy, cx + 2, cy + 1, CR[6])
            cv.p(cx + 1, cy + 1, cup_c)
            btn_c = PAL["red"][4] if (r_idx + c_idx) % 2 == 0 else PAL["green"][5]
            cv.hline(cx, cx + 2, cy + 2, btn_c)

    # Coin mechanism strip on right (x=21..23, y=20..29)
    cv.rect(21, 20, 23, 29, PAL["steel"][2])
    cv.rect(21, 21, 23, 22, KU[0])
    cv.p(22, 21, PAL["red"][4])
    cv.p(22, 24, PAL["steel"][6])
    cv.p(22, 27, OR[4])

    # Retro Korean brown-orange-gold horizontal stripes (y=32..34)
    cv.hline(6, 25, 32, OR[4])
    cv.hline(6, 25, 33, CH[3])
    cv.hline(6, 25, 34, DW[2])

    # Recessed dark stainless cup chamber (x=11..20, y=34..42) with hot paper cup inside!
    cv.rect(11, 34, 20, 42, DW[1])
    cv.rect(12, 35, 19, 41, KU[1])
    cv.hline(12, 19, 41, PAL["steel"][3])
    cv.hline(15, 16, 36, PAL["steel"][4])
    cv.rect(14, 38, 17, 40, W[6])
    cv.hline(14, 17, 39, OR[4])
    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c13-vending-flower (2x3 = 32x48, Class A)
#    거리 꽃다발 무인 자판기
# ---------------------------------------------------------------------------
def gen_vending_flower() -> Image.Image:
    cv = Canvas(2, 3)
    PK = PAL["pink"]
    KN = PAL["kinari"]
    W = PAL["white"]
    CR = PAL["cream"]
    FL = PAL["foliage"]
    GR = PAL["green"]

    draw_class_a_cabinet(
        cv,
        x0=3,
        y0=2,
        x1=28,
        y1=44,
        top_depth=7,
        outline=PK[0],
        top_main=PK[4],
        top_hi=PK[5],
        top_shade=PK[3],
        lip_c=W[6],
        eave_c=PK[2],
        body_main=PK[4],
        body_hi=PK[5],
        body_shade=PK[3],
    )

    # Boutique floral header strip (x=5..26, y=12..15)
    cv.rect(5, 12, 26, 15, KN[5])
    cv.hline(5, 26, 15, PK[3])
    cv.p(8, 13, PAL["red"][4])
    cv.p(9, 13, PK[4])
    cv.p(7, 14, GR[4])
    for tx in (11, 13, 14, 16, 18, 20, 22):
        cv.p(tx, 13, PK[1])

    # 2 cols x 3 rows of illuminated glass bouquet locker cubbies (x=5..20, y=16..42)
    cv.rect(5, 16, 20, 42, PK[2])
    for col in range(2):
        for row in range(3):
            cx0 = 6 + col * 7
            cy0 = 17 + row * 8
            cv.rect(cx0, cy0, cx0 + 5, cy0 + 6, CR[6])
            cv.hline(cx0, cx0 + 5, cy0, PAL["yellow"][5])
            cv.p(cx0, cy0 + 1, W[6])
            cv.p(cx0 + 5, cy0 + 4, PAL["coolwhite"][3])  # door latch

    # Distinct floral arrangement silhouettes per cubby!
    # (0,0) Lush crimson rose dome in kraft paper cone (cx0=6, cy0=17)
    cv.rect(7, 18, 10, 20, FL[4])
    cv.p(7, 18, PAL["red"][3])
    cv.p(9, 18, PAL["red"][4])
    cv.p(8, 19, PAL["red"][4])
    cv.p(10, 19, PAL["red"][3])
    cv.rect(8, 21, 9, 22, PAL["cedar"][5])
    cv.p(8, 22, PK[3])

    # (1,0) Tall golden sunflower bouquet with dark brown seed center in sky-blue wrap (cx0=13, cy0=17)
    cv.rect(14, 18, 16, 20, PAL["yellow"][4])
    cv.p(15, 18, PAL["yellow"][5])
    cv.p(15, 19, PAL["wood"][1])  # sunflower center!
    cv.p(17, 19, FL[4])
    cv.rect(15, 21, 16, 22, PAL["blue"][5])
    cv.p(14, 21, PAL["blue"][4])

    # (0,1) Diagonal wrapped pastel-pink & white tulip bouquet (cx0=6, cy0=25)
    cv.p(7, 26, PK[4])
    cv.p(9, 26, W[6])
    cv.p(8, 27, PK[3])
    cv.hline(7, 9, 28, GR[4])
    cv.rect(8, 29, 10, 30, W[5])
    cv.p(9, 30, PK[4])

    # (1,1) Round blue-lavender hydrangea puff in cream wrap (cx0=13, cy0=25)
    cv.rect(14, 26, 17, 28, PAL["blue"][5])
    cv.p(15, 26, PAL["navy"][4])
    cv.p(16, 27, PAL["navy"][5])
    cv.p(14, 28, FL[4])
    cv.rect(15, 29, 16, 30, KN[4])

    # (0,2) Terracotta basket of orange marigolds (cx0=6, cy0=33)
    cv.p(7, 35, PAL["orange"][4])
    cv.p(9, 34, PAL["yellow"][4])
    cv.p(8, 35, PAL["orange"][3])
    cv.p(10, 35, FL[4])
    cv.rect(7, 36, 10, 38, PAL["cedar"][4])
    cv.hline(7, 10, 36, PAL["cedar"][5])

    # (1,2) Dainty single long-stem rose gift box (cx0=13, cy0=33)
    cv.vline(15, 35, 38, GR[4])
    cv.rect(15, 34, 16, 35, PAL["red"][4])
    cv.p(17, 37, PK[4])
    cv.p(17, 38, PK[3])

    # Right smart touchscreen kiosk column (x=21..26, y=16..42)
    cv.rect(21, 16, 26, 42, KN[4])
    cv.vline(21, 16, 42, W[6])
    cv.rect(22, 18, 25, 26, PAL["glass"][2])
    cv.rect(22, 19, 25, 24, PAL["glass"][6])
    cv.hline(23, 24, 21, PK[3])
    cv.hline(23, 24, 23, PAL["teal"][4])
    cv.rect(22, 29, 25, 31, PAL["kuro"][1])
    cv.p(24, 30, GR[5])
    cv.rect(22, 34, 25, 36, PAL["steel"][2])
    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c13-photo-booth-4cut (3x3 = 48x48, Class A)
#    인생네컷·즉석 네컷 포토부스
# ---------------------------------------------------------------------------
def gen_photo_booth_4cut() -> Image.Image:
    cv = Canvas(3, 3)
    NV = PAL["navy"]
    PK = PAL["pink"]
    W = PAL["white"]
    CR = PAL["cream"]
    KU = PAL["kuro"]

    draw_class_a_cabinet(
        cv,
        x0=3,
        y0=2,
        x1=44,
        y1=45,
        top_depth=8,
        outline=NV[1],
        top_main=NV[5],
        top_hi=W[4],
        top_shade=NV[4],
        lip_c=W[6],
        eave_c=NV[3],
        body_main=W[3],
        body_hi=W[5],
        body_shade=NV[5],
    )
    # Compact rooftop exhaust/light unit grounded on the 8px deep 3/4 roof slab
    cv.rect(29, 4, 38, 7, W[4])
    cv.hline(29, 38, 4, W[6])
    cv.hline(29, 38, 8, NV[2])  # grounding contact shadow on roof
    cv.rect(31, 5, 36, 6, NV[4])

    # Glowing marquee fascia (x=5..42, y=13..20) with crisp pixel '4CUT' + camera icon
    cv.rect(5, 13, 42, 20, NV[2])
    cv.rect(6, 14, 41, 19, PK[5])
    cv.hline(6, 41, 14, W[6])
    cv.hline(6, 41, 19, PK[4])

    # Cute mini camera icon on marquee left (x=8..13, y=15..18)
    cv.rect(8, 16, 13, 18, NV[2])
    cv.hline(9, 11, 15, NV[2])
    cv.rect(10, 16, 11, 17, W[6])
    cv.p(12, 15, PAL["yellow"][4])

    # Crisp 5px-tall pixel lettering: '4 C U T' (y=15..19)
    glyph_c = NV[1]
    cv.vline(17, 15, 17, glyph_c)
    cv.hline(17, 20, 17, glyph_c)
    cv.vline(19, 15, 19, glyph_c)
    cv.hline(23, 25, 15, glyph_c)
    cv.vline(22, 16, 18, glyph_c)
    cv.hline(23, 25, 19, glyph_c)
    cv.vline(27, 15, 18, glyph_c)
    cv.vline(30, 15, 18, glyph_c)
    cv.hline(28, 29, 19, glyph_c)
    cv.hline(32, 36, 15, glyph_c)
    cv.vline(34, 15, 19, glyph_c)
    # Pink heart accent on marquee right
    cv.p(38, 16, PK[2])
    cv.p(40, 16, PK[2])
    cv.hline(38, 40, 17, PK[2])
    cv.p(39, 18, PK[2])

    # Left/Center Booth Doorway (x=6..25, y=22..44)
    cv.rect(6, 22, 25, 44, NV[1])
    cv.rect(7, 23, 24, 44, CR[6])
    cv.hline(7, 24, 23, PAL["yellow"][5])
    cv.rect(17, 24, 24, 40, PK[5])
    cv.rect(19, 27, 23, 31, W[6])  # bright selfie mirror/ring-light inside
    cv.rect(20, 28, 22, 30, PAL["glass"][5])
    cv.rect(7, 41, 24, 44, PAL["cedar"][5])
    cv.hline(7, 24, 41, PAL["cedar"][3])

    # Silver curtain rod (y=23) + naturally cinched tie-back pleated velvet curtain!
    cv.hline(7, 24, 23, PAL["steel"][5])
    for dy, max_x in [
        (24, 19), (25, 19), (26, 18), (27, 18), (28, 18),
        (29, 17), (30, 17), (31, 16), (32, 16), (33, 15),  # cinched waist at y=33!
        (34, 16), (35, 17), (36, 17), (37, 18), (38, 18), (39, 18), (40, 17),
    ]:
        for cx in range(7, max_x + 1):
            fold = (cx - 7) % 3
            c_pleat = NV[3] if fold == 0 else (NV[4] if fold == 1 else NV[2])
            if dy == 40 and fold == 2:
                continue
            cv.p(cx, dy, c_pleat)
        # Dark right edge fold shadow along curtain contour
        cv.p(max_x, dy, NV[1])

    # Pink tie-back ribbon sash wrapping the cinched waist (y=33)
    cv.hline(7, 15, 33, PK[4])
    cv.p(15, 33, PK[3])
    cv.p(14, 34, PK[3])  # ribbon tail

    # Right Exterior Feature Wall (x=27..42, y=22..43): Sample 4-cut strips board & slot
    cv.rect(27, 22, 42, 43, NV[5])
    cv.rect(28, 23, 41, 42, CR[5])
    cv.rect(29, 24, 40, 35, PK[4])
    cv.rect(30, 25, 39, 34, W[5])
    strip_frames = [
        (31, W[6], [PK[3], PAL["blue"][4], PAL["teal"][4], PK[3]]),
        (34, PK[5], [NV[3], PAL["orange"][4], NV[3], PAL["yellow"][4]]),
        (37, PAL["blue"][5], [PAL["red"][3], PK[3], PAL["green"][4], PAL["red"][3]]),
    ]
    for sx, frame_c, shots in strip_frames:
        cv.rect(sx, 26, sx + 1, 33, frame_c)
        for s_idx, sc in enumerate(shots):
            cv.p(sx, 26 + s_idx * 2, sc)
            cv.p(sx + 1, 26 + s_idx * 2, CR[4])

    # Print dispense slot below board (x=30..39, y=37..40) with printed strip peeking out
    cv.rect(30, 37, 39, 40, NV[2])
    cv.hline(31, 38, 38, KU[0])
    cv.rect(33, 39, 35, 40, W[6])
    cv.p(34, 39, PK[3])
    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c13-gacha-row-4 (3x3 = 48x48, Class A)
#    거리 캡슐토이 가챠폰 4연식 (2단 적층 4열 캡슐 뱅크)
# ---------------------------------------------------------------------------
def gen_gacha_row_4() -> Image.Image:
    cv = Canvas(3, 3)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    ST = PAL["steel"]
    KU = PAL["kuro"]

    cv.ground_shadow(4, 40, 43, 45, right_ext=2)

    unit_themes = [
        (PAL["red"][2], PAL["red"][3], PAL["red"][4], PAL["red"][5], PAL["red"][0]),
        (PAL["yellow"][2], PAL["yellow"][3], PAL["yellow"][4], PAL["yellow"][5], PAL["yellow"][0]),
        (PAL["blue"][2], PAL["blue"][3], PAL["blue"][4], PAL["blue"][5], PAL["blue"][0]),
        (PAL["teal"][2], PAL["teal"][3], PAL["teal"][4], PAL["teal"][5], PAL["teal"][0]),
    ]
    cap_palette = [
        PAL["red"][4],
        PAL["yellow"][4],
        PAL["blue"][4],
        PAL["pink"][4],
        PAL["green"][4],
        PAL["orange"][4],
        PAL["teal"][5],
    ]

    # Shared dark caster base frame (y=44..45)
    cv.rect(4, 44, 43, 45, KU[1])
    for wx in (6, 15, 25, 35, 41):
        cv.rect(wx, 45, wx + 1, 46, KU[0])

    for idx, (c_shade, c_dark, c_mid, c_hi, c_out) in enumerate(unit_themes):
        ux0 = 4 + idx * 10
        ux1 = ux0 + 9

        # Class A 3/4 Top Lid (y=4..10, 7px deep!)
        cv.hline(ux0 + 1, ux1 - 1, 4, c_out)
        cv.rect(ux0 + 1, 5, ux1 - 1, 10, c_mid)
        cv.hline(ux0 + 1, ux1 - 1, 5, c_hi)
        cv.rect(ux0 + 3, 6, ux1 - 3, 8, c_dark)
        cv.hline(ux0 + 1, ux1 - 1, 11, c_hi)     # 1px front lip
        cv.hline(ux0 + 1, ux1 - 1, 12, c_shade)  # 1px eave shadow

        for tier, ty0 in enumerate((13, 29)):
            # Clear acrylic capsule window (ty0 .. ty0+8)
            cv.rect(ux0 + 1, ty0, ux1 - 1, ty0 + 8, CW[4])
            cv.rect(ux0 + 2, ty0 + 1, ux1 - 2, ty0 + 7, PAL["glass"][5])
            cv.hline(ux0 + 2, ux1 - 2, ty0 + 1, W[6])
            cv.p(ux0 + 3, ty0 + 1, cap_palette[(idx + tier) % len(cap_palette)])
            cv.p(ux0 + 6, ty0 + 1, cap_palette[(idx + tier + 2) % len(cap_palette)])

            for cy_off in (3, 5):
                for cx_off in (2, 4, 6):
                    cc = cap_palette[(idx * 3 + tier * 5 + cy_off + cx_off) % len(cap_palette)]
                    cv.p(ux0 + cx_off, ty0 + cy_off, cc)
                    cv.p(ux0 + cx_off, ty0 + cy_off + 1, W[6])
                    if cx_off < 6:
                        cv.p(ux0 + cx_off + 1, ty0 + cy_off + 1, cc)

            cv.p(ux0 + 2, ty0 + 2, W[6])
            cv.p(ux0 + 2, ty0 + 3, W[6])

            # Colored mechanism housing (ty0+9 .. ty0+14)
            my0 = ty0 + 9
            cv.rect(ux0 + 1, my0, ux1 - 1, my0 + 5, c_mid)
            cv.hline(ux0 + 1, ux1 - 1, my0, c_hi)
            cv.hline(ux0 + 1, ux1 - 1, my0 + 5, c_shade)

            # Rounded white/silver crank dial on left (plus-shaped circle inside 3x3)
            cv.rect(ux0 + 2, my0 + 1, ux0 + 4, my0 + 3, c_dark)
            cv.hline(ux0 + 2, ux0 + 4, my0 + 2, W[6])
            cv.vline(ux0 + 3, my0 + 1, my0 + 3, W[6])
            cv.p(ux0 + 3, my0 + 2, ST[3])  # center coin/handle bar
            # Dark capsule dispense flap on right (3x3)
            cv.rect(ux0 + 6, my0 + 2, ux0 + 8, my0 + 4, KU[1])
            cv.hline(ux0 + 6, ux0 + 8, my0 + 2, ST[4])

        # Crisp 2-tier stack divider overhang (y=28)
        cv.hline(ux0 + 1, ux1 - 1, 28, KU[0])

        cv.vline(ux0, 5, 44, c_out)
        cv.vline(ux1, 5, 44, c_out)

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c13-claw-street-mini (2x3 = 32x48, Class A)
#    상가 앞 미니 인형뽑기 기계
# ---------------------------------------------------------------------------
def gen_claw_street_mini() -> Image.Image:
    cv = Canvas(2, 3)
    PK = PAL["pink"]
    YL = PAL["yellow"]
    W = PAL["white"]
    CR = PAL["cream"]
    ST = PAL["steel"]
    KU = PAL["kuro"]

    draw_class_a_cabinet(
        cv,
        x0=4,
        y0=2,
        x1=27,
        y1=44,
        top_depth=7,
        outline=PK[0],
        top_main=PK[4],
        top_hi=PK[5],
        top_shade=PK[3],
        lip_c=YL[5],
        eave_c=PK[2],
        body_main=PK[4],
        body_hi=PK[5],
        body_shade=PK[3],
    )

    # Sunny yellow & pink backlit arcade marquee (x=5..26, y=12..15)
    cv.rect(5, 12, 26, 15, YL[3])
    cv.rect(6, 13, 25, 14, YL[5])
    for sx in (8, 12, 15, 19, 23):
        cv.p(sx, 13, PK[2])
        cv.p(sx + 1, 14, PAL["red"][4])

    # Large bright glass plush showcase (x=5..26, y=16..31)
    cv.rect(5, 16, 26, 31, PK[2])
    cv.rect(6, 17, 25, 30, CR[6])
    cv.vline(6, 17, 30, YL[5])
    cv.vline(25, 17, 30, YL[5])
    cv.p(7, 18, W[6])
    cv.p(8, 19, W[6])
    cv.p(7, 19, W[6])

    # Overhead gantry rail + steel cable + 3-prong claw (center x=15)
    cv.hline(7, 24, 17, ST[4])
    cv.rect(14, 17, 16, 18, ST[2])
    cv.vline(15, 19, 21, ST[3])
    cv.hline(13, 17, 21, ST[5])
    cv.p(13, 22, ST[4])
    cv.p(17, 22, ST[4])
    cv.p(15, 22, ST[3])
    cv.p(14, 23, ST[2])
    cv.p(16, 23, ST[2])

    # Pastel plush dolls heaped inside (y=24..30)
    cv.p(9, 24, PK[4])
    cv.p(11, 24, PK[4])
    cv.rect(8, 25, 12, 30, PK[4])
    cv.rect(9, 26, 11, 29, PK[5])
    cv.p(9, 27, KU[0])
    cv.p(11, 27, KU[0])

    cv.rect(13, 25, 18, 30, YL[4])
    cv.rect(14, 26, 17, 29, YL[5])
    cv.p(14, 27, KU[0])
    cv.p(17, 27, KU[0])
    cv.p(15, 28, PAL["orange"][4])

    cv.p(20, 24, PAL["blue"][4])
    cv.p(23, 24, PAL["blue"][4])
    cv.rect(19, 25, 24, 30, PAL["blue"][5])
    cv.p(20, 27, KU[0])
    cv.p(23, 27, KU[0])

    # Projecting 3/4 control panel deck (x=5..26, y=32..35 + under-deck shadow y=36)
    cv.rect(5, 32, 26, 34, YL[4])
    cv.hline(5, 26, 32, YL[5])
    cv.hline(5, 26, 35, PAL["orange"][3])
    cv.hline(5, 26, 36, PK[2])  # crisp overhang shadow under control deck
    cv.p(10, 33, ST[3])
    cv.rect(9, 31, 11, 32, PAL["red"][4])
    cv.p(9, 31, PAL["red"][5])
    cv.rect(15, 33, 16, 33, PAL["teal"][5])
    cv.p(18, 33, PK[3])
    cv.p(23, 33, KU[0])

    # Lower front cabinet (y=37..43): prize chute on left + star badge on right
    cv.rect(7, 37, 14, 42, PK[1])
    cv.rect(8, 38, 13, 41, KU[1])
    cv.hline(8, 13, 38, ST[3])
    cv.rect(19, 38, 21, 40, YL[5])
    cv.p(20, 37, YL[4])
    cv.p(20, 41, YL[4])
    cv.p(18, 39, YL[4])
    cv.p(22, 39, YL[4])
    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c13-icecream-vm (2x3 = 32x48, Class A)
#    거리 24시 아이스크림·디저트 자판기
# ---------------------------------------------------------------------------
def gen_icecream_vm() -> Image.Image:
    cv = Canvas(2, 3)
    TL = PAL["teal"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    PK = PAL["pink"]
    YL = PAL["yellow"]
    CD = PAL["cedar"]
    KU = PAL["kuro"]

    draw_class_a_cabinet(
        cv,
        x0=3,
        y0=2,
        x1=28,
        y1=44,
        top_depth=7,
        outline=TL[0],
        top_main=TL[4],
        top_hi=TL[5],
        top_shade=TL[3],
        lip_c=W[6],
        eave_c=TL[2],
        body_main=W[5],
        body_hi=W[6],
        body_shade=CW[3],
    )
    cv.vline(4, 12, 43, TL[4])
    cv.vline(27, 12, 43, TL[3])

    for ax in range(5, 27):
        ac = TL[4] if ((ax - 5) // 2) % 2 == 0 else W[6]
        cv.vline(ax, 12, 14, ac)
        cv.p(ax, 15, TL[2] if ac == TL[4] else CW[3])

    cv.rect(5, 16, 20, 31, TL[2])
    cv.rect(6, 17, 19, 30, W[6])
    cv.hline(6, 19, 17, CW[4])
    cv.hline(6, 19, 21, CW[3])
    for i, mc in enumerate((PK[4], YL[4], TL[5], PAL["blue"][5])):
        mx = 7 + i * 3
        cv.rect(mx, 19, mx + 1, 20, mc)
        cv.hline(mx, mx + 1, 20, W[6])
    cv.hline(6, 19, 26, CW[3])
    for i, pc in enumerate((PAL["red"][4], TL[4], PAL["orange"][4], PK[4])):
        px_x = 7 + i * 3
        cv.rect(px_x, 22, px_x + 1, 24, pc)
        cv.p(px_x, 25, CD[5])
    for i, tc in enumerate((PK[5], TL[5], YL[5], PAL["cha"][4])):
        tx = 7 + i * 3
        cv.rect(tx, 28, tx + 1, 29, tc)
        cv.hline(tx, tx + 1, 28, W[6])

    cv.rect(21, 16, 26, 32, TL[4])
    cv.rect(22, 17, 25, 19, PK[4])
    cv.p(23, 18, W[6])
    cv.p(24, 18, YL[5])
    cv.rect(22, 21, 25, 26, CW[5])
    cv.p(23, 22, PK[4])
    cv.p(24, 23, TL[4])
    cv.p(23, 24, YL[4])
    cv.rect(22, 28, 25, 30, KU[1])
    cv.p(24, 29, PAL["green"][5])

    cv.rect(5, 33, 26, 43, TL[5])
    cv.hline(5, 26, 33, W[6])
    cv.rect(6, 36, 15, 41, TL[2])
    cv.rect(7, 37, 14, 40, CW[5])
    cv.hline(9, 12, 38, PAL["steel"][3])
    cv.rect(19, 34, 22, 36, PK[4])
    cv.p(20, 34, PK[5])
    cv.rect(18, 36, 23, 38, YL[5])
    cv.p(22, 36, TL[4])
    cv.rect(19, 39, 22, 40, CD[4])
    cv.rect(20, 41, 21, 42, CD[3])
    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c13-book-swap-box (1x3 = 16x48, Class C)
#    동네 공원 작은 무료 도서관 우체통
# ---------------------------------------------------------------------------
def gen_book_swap_box() -> Image.Image:
    cv = Canvas(1, 3)
    WD = PAL["wood"]
    CD = PAL["cedar"]
    RT = PAL["rooftile"]
    STN = PAL["stone"]
    W = PAL["white"]
    CR = PAL["cream"]

    # Ground shadow around stone base
    cv.rect(5, 45, 13, 46, PAL["pavement"][0])
    cv.hline(6, 12, 46, PAL["asphalt"][0])
    cv.rect(11, 43, 13, 45, PAL["pavement"][0])

    # Stone collar base (x=4..11, y=43..45)
    cv.rect(4, 43, 11, 45, STN[3])
    cv.hline(5, 10, 43, STN[5])
    cv.hline(4, 11, 45, STN[1])
    cv.vline(4, 43, 45, STN[1])
    cv.vline(11, 43, 45, STN[1])

    # Sturdy timber post (x=6..9, y=30..43) + diagonal wooden corbel brackets
    cv.rect(6, 30, 9, 43, WD[3])
    cv.vline(6, 30, 43, WD[1])
    cv.vline(7, 31, 43, CD[4])
    cv.vline(9, 30, 43, WD[1])
    cv.p(5, 31, WD[2])
    cv.p(5, 32, WD[1])
    cv.p(10, 31, WD[2])
    cv.p(10, 32, WD[1])

    # Charming pitched cottage shingle gable roof (y=5..13, stepping from ridge to wide eaves!)
    roof_rows = [
        (5, 5, 10, RT[0], RT[5]),   # top ridge beam
        (6, 4, 11, RT[5], RT[4]),
        (7, 3, 12, RT[4], RT[3]),
        (8, 2, 13, RT[4], RT[3]),
        (9, 2, 13, RT[3], RT[2]),
        (10, 1, 14, RT[3], RT[2]),
        (11, 1, 14, RT[2], RT[1]),
    ]
    for ry, rx0, rx1, c_left, c_right in roof_rows:
        mid = (rx0 + rx1) // 2
        if ry == 5:
            cv.hline(rx0, rx1, ry, RT[0])
        else:
            cv.hline(rx0 + 1, mid, ry, c_left)
            cv.hline(mid + 1, rx1 - 1, ry, c_right)
            cv.p(rx0, ry, RT[0])
            cv.p(rx1, ry, RT[0])
    # Ridge highlight & shingle texture dots
    cv.hline(5, 8, 6, RT[6])
    for sx, sy in ((5, 8), (8, 8), (11, 8), (4, 10), (7, 10), (10, 10), (12, 10)):
        cv.p(sx, sy, RT[2])
    # Triangular cedar front gable trim + tiny attic heart/round vent (y=10..13)
    cv.hline(6, 9, 10, CD[6])
    cv.hline(4, 11, 11, CD[5])
    cv.hline(2, 13, 12, CD[5])
    cv.hline(1, 14, 13, CD[6])
    cv.p(1, 13, WD[1])
    cv.p(14, 13, WD[1])
    cv.rect(7, 11, 8, 12, WD[1])  # cute little gable round louver!
    # Eave shadow (y=14)
    cv.hline(2, 13, 14, WD[1])

    # Wooden book cabinet body (x=2..13, y=15..28)
    cv.rect(2, 15, 13, 28, CD[4])
    cv.vline(2, 15, 28, WD[1])
    cv.vline(13, 15, 28, WD[1])
    cv.vline(3, 15, 28, CD[5])

    # Glass door interior (x=4..11, y=16..27) showing 2 cozy shelves of colorful books!
    cv.rect(4, 16, 11, 27, WD[2])
    cv.hline(4, 11, 21, CD[5])
    upper_books = [
        (4, 17, PAL["red"][4]),
        (5, 18, PAL["blue"][4]),
        (6, 17, CR[6]),
        (7, 17, PAL["green"][4]),
        (8, 18, PAL["yellow"][4]),
        (9, 17, PAL["pink"][4]),
        (10, 18, PAL["teal"][4]),
    ]
    for bx, by, bc in upper_books:
        cv.vline(bx, by, 20, bc)

    cv.hline(4, 11, 27, CD[5])
    lower_books = [
        (4, 23, PAL["orange"][4]),
        (5, 23, PAL["navy"][4]),
        (6, 24, W[6]),
        (7, 23, PAL["red"][3]),
        (8, 23, CR[5]),
        (9, 24, PAL["blue"][5]),
        (10, 24, PAL["green"][3]),
    ]
    for bx, by, bc in lower_books:
        cv.vline(bx, by, 26, bc)

    cv.p(4, 16, W[6])
    cv.p(5, 17, PAL["glass"][6])
    cv.p(12, 22, PAL["yellow"][5])

    # Projecting wooden sill ledge (x=1..14, y=29..30) with tiny brass plaque
    cv.hline(1, 14, 29, CD[5])
    cv.hline(1, 14, 30, WD[1])
    cv.p(1, 29, WD[1])
    cv.p(14, 29, WD[1])
    cv.hline(6, 9, 29, PAL["yellow"][4])
    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c13-news-box-trio (3x2 = 48x32, Class A)
#     거리 무료신문·지역지 배포함 3구 (빨강·파랑·노랑)
# ---------------------------------------------------------------------------
def gen_news_box_trio() -> Image.Image:
    cv = Canvas(3, 2)
    W = PAL["white"]
    CR = PAL["cream"]
    ST = PAL["steel"]
    KU = PAL["kuro"]
    INK = PAL["ink"]

    cv.rect(4, 28, 45, 29, PAL["pavement"][0])
    cv.hline(5, 44, 29, PAL["asphalt"][0])

    boxes = [
        (3, PAL["maple"][0], PAL["red"][2], PAL["red"][3], PAL["red"][4], PAL["red"][5], PAL["blue"][4]),
        (17, PAL["navy"][0], PAL["blue"][2], PAL["blue"][3], PAL["blue"][4], PAL["blue"][5], PAL["red"][4]),
        (31, PAL["wood"][1], PAL["orange"][3], PAL["yellow"][3], PAL["yellow"][4], PAL["yellow"][5], PAL["teal"][4]),
    ]

    for x0, c_out, c_dark, c_mid, c_hi, c_lip, photo_c in boxes:
        x1 = x0 + 12
        cv.ground_shadow(x0, 24, x1, 28, right_ext=1)

        # Class A 3/4 Top Hood (y=3..8, 6px deep top plane!)
        cv.hline(x0 + 1, x1 - 1, 3, c_out)
        cv.rect(x0 + 1, 4, x1 - 1, 8, c_mid)
        cv.hline(x0 + 1, x1 - 2, 4, c_hi)
        cv.vline(x0 + 1, 4, 8, c_hi)
        cv.vline(x1 - 1, 4, 8, c_dark)
        cv.rect(x1 - 4, 5, x1 - 2, 7, ST[4])
        cv.p(x1 - 4, 5, ST[6])

        # 1px crisp front lip (y=9) + 1px under-hood eave shadow (y=10)
        cv.hline(x0 + 1, x1 - 1, 9, c_lip)
        cv.hline(x0 + 1, x1 - 1, 10, c_dark)

        # Upper newspaper masthead bar & silver pull handle (y=11..13)
        cv.rect(x0 + 1, 11, x1 - 1, 13, c_mid)
        cv.hline(x0 + 2, x0 + 7, 12, W[6])
        cv.rect(x1 - 4, 11, x1 - 2, 12, ST[5])

        # Clear front window displaying folded headline newspaper (x0+2..x1-2, y=14..22)
        cv.rect(x0 + 1, 14, x1 - 1, 23, c_dark)
        cv.rect(x0 + 2, 14, x1 - 2, 22, KU[1])
        cv.rect(x0 + 3, 15, x1 - 3, 21, W[6])
        cv.hline(x0 + 4, x1 - 4, 16, INK[1])
        cv.rect(x0 + 4, 18, x0 + 5, 20, photo_c)
        cv.hline(x0 + 7, x1 - 4, 18, PAL["concrete"][3])
        cv.hline(x0 + 7, x1 - 4, 20, PAL["concrete"][4])
        cv.p(x0 + 3, 15, CR[6])

        # Lower cabinet apron & sturdy steel pedestal stand (y=24..28)
        cv.rect(x0 + 1, 24, x1 - 1, 25, c_mid)
        cv.hline(x0 + 1, x1 - 1, 26, c_out)
        cv.vline(x0, 4, 25, c_out)
        cv.vline(x1, 4, 25, c_out)
        # Center steel pedestal column & flanged base plate
        cv.rect(x0 + 5, 26, x0 + 7, 27, ST[2])
        cv.vline(x0 + 5, 26, 27, ST[4])
        cv.hline(x0 + 2, x1 - 2, 28, KU[1])
        cv.hline(x0 + 3, x1 - 3, 27, ST[1])

    return cv.img


GENERATORS = {
    "mo2k-c13-vending-jp-red": gen_vending_jp_red,
    "mo2k-c13-vending-jp-blue": gen_vending_jp_blue,
    "mo2k-c13-vending-coffee-kr": gen_vending_coffee_kr,
    "mo2k-c13-vending-flower": gen_vending_flower,
    "mo2k-c13-photo-booth-4cut": gen_photo_booth_4cut,
    "mo2k-c13-gacha-row-4": gen_gacha_row_4,
    "mo2k-c13-claw-street-mini": gen_claw_street_mini,
    "mo2k-c13-icecream-vm": gen_icecream_vm,
    "mo2k-c13-book-swap-box": gen_book_swap_box,
    "mo2k-c13-news-box-trio": gen_news_box_trio,
}


def verify_sprite(item_id: str, img: Image.Image, expected_w: int, expected_h: int) -> None:
    assert img.size == (expected_w, expected_h), (
        f"{item_id}: expected {(expected_w, expected_h)}, got {img.size}"
    )
    px = img.load()
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert pv == 0, f"{item_id}: palette violations={pv}"
    assert av == 0, f"{item_id}: alpha violations={av}"
    assert pure_black == 0, f"{item_id}: pure black pixels={pure_black}"
    assert opaque > 50, f"{item_id}: too few opaque pixels ({opaque})"


def build_preview_4x(items: list[dict], sprites: dict[str, Image.Image]) -> None:
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 264
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c13_b05 (Vending / Photo Booth / Gachapon / Kiosks)  |  4x QA + 1x Inset",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, item in enumerate(items):
        item_id = item["id"]
        sp = sprites[item_id]
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 10
        cy1 = cy0 + cell_h - 10

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(58, 56, 72, 255), outline=(97, 95, 110, 255))

        sp4 = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)
        stage_cx = (cx0 + cx1) // 2
        stage_cy = cy0 + 16 + 96
        sx = stage_cx - sp4.width // 2
        sy = stage_cy - sp4.height // 2

        draw.rectangle(
            [sx - 1, sy - 1, sx + sp4.width, sy + sp4.height],
            fill=(76, 74, 90, 255),
            outline=(112, 106, 128, 255),
        )
        for gx in range(64, sp4.width, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + sp4.height - 1)], fill=(90, 84, 108, 255))
        for gy in range(64, sp4.height, 64):
            draw.line([(sx, sy + gy), (sx + sp4.width - 1, sy + gy)], fill=(90, 84, 108, 255))

        sheet.alpha_composite(sp4, (sx, sy))

        ix = cx1 - sp.width - 8
        iy = cy0 + 8
        draw.rectangle([ix - 2, iy - 2, ix + sp.width + 1, iy + sp.height + 1], fill=(42, 40, 56, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mo2k-c13-", "")
        meta = f"{item['w']}x{item['h']} ({sp.width}x{sp.height}px) | Class {item['formClass']}"
        draw.text((cx0 + 8, cy1 - 36), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 8, cy1 - 20), meta, fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        batch = json.load(f)["batches"]["c13_b05"]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, Image.Image] = {}

    for item in batch["items"]:
        item_id = item["id"]
        gen_fn = GENERATORS[item_id]
        img = gen_fn()
        verify_sprite(item_id, img, item["w"] * 16, item["h"] * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        sprites[item_id] = img
        print(f"OK {item_id} -> {img.width}x{img.height}px")

    build_preview_4x(batch["items"], sprites)
    print(f"Saved QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
