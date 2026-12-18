#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for c05_b08 (Cafe Dessert & Drink Table Props 10종).

100% locked to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations == 0
- alpha_violations == 0 (strict binary alpha 0 or 255)
- pure_black_pixels == 0 (#000000 forbidden; material-colored dark outlines)
- Strict 3/4 top-down orthographic projection (Class A/B/C physical depth)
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_to_rgba(c) for c in v] for k, v in data["ramps"].items()}


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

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

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c05-tray-latte-cake (1x1 = 16x16, Class B)
#    Oval wooden café serving tray with heart-art latte mug, fork, and slice of strawberry shortcake
# ---------------------------------------------------------------------------
def gen_tray_latte_cake() -> Path:
    c = Canvas(16, 16)
    wood = R["wood"]
    cedar = R["cedar"]
    white = R["white"]
    cw = R["coolwhite"]
    kin = R["kinari"]
    cream = R["cream"]
    cha = R["cha"]
    red = R["red"]
    fol = R["foliage"]
    steel = R["steel"]
    kuro = R["kuro"]

    # Ground drop shadow (bottom-right)
    c.hline(3, 14, 15, kuro[1])
    c.p(15, 13, kuro[1])
    c.p(14, 14, kuro[1])

    # Oval 3/4 warm cedar serving tray (y=4..14)
    c.hline(3, 8, 4, wood[3])
    c.hline(9, 12, 4, wood[2])
    c.p(1, 5, wood[2]); c.p(2, 5, cedar[2]); c.hline(3, 12, 5, cedar[3]); c.p(13, 5, wood[2]); c.p(14, 5, wood[1])
    for y in range(6, 13):
        c.p(0, y, wood[2] if y < 10 else wood[1])
        c.p(15, y, wood[1] if y < 10 else wood[0])
        base = cedar[5] if y in (6, 7, 10) else cedar[4]
        c.hline(1, 14, y, base)
        if y == 9:
            c.hline(2, 13, 9, cedar[3])
    # Raised front tray rim (y=13) + 1px front tray thickness (y=14)
    c.p(1, 13, wood[2])
    c.hline(2, 8, 13, cedar[6])
    c.hline(9, 13, 13, cedar[5])
    c.p(14, 13, wood[1])
    c.hline(2, 8, 14, wood[2])
    c.hline(9, 12, 14, wood[1])
    c.p(13, 14, wood[0])

    # Contact shadows inside tray
    c.hline(3, 7, 10, wood[2])
    c.hline(9, 13, 10, wood[2])

    # --- Left: Ceramic Mug with Crisp Heart Latte Art (x=0..7, y=1..10) ---
    # Ceramic outer contour so mug reads crisply on both dark & light café tables
    c.hline(2, 6, 1, cw[2])
    c.p(0, 6, cw[3]); c.p(0, 7, cw[3]); c.p(0, 8, cw[1]); c.p(1, 8, cw[2])
    c.p(1, 7, white[6])  # ear handle highlight
    # 5px-tall 3/4 oval cup mouth (y=2..6)
    c.p(1, 2, cw[3]); c.hline(2, 5, 2, white[6]); c.p(6, 2, cw[4]); c.p(7, 2, cw[2])
    # y=3: rich espresso crema + upper lobes of white heart
    c.p(1, 3, white[6]); c.p(2, 3, cha[2]); c.p(3, 3, cream[6]); c.p(4, 3, cha[2]); c.p(5, 3, cream[6]); c.p(6, 3, cha[2]); c.p(7, 3, cw[3])
    # y=4: full heart body
    c.p(1, 4, white[6]); c.p(2, 4, cha[3]); c.p(3, 4, white[6]); c.p(4, 4, white[6]); c.p(5, 4, cream[6]); c.p(6, 4, cha[2]); c.p(7, 4, cw[3])
    # y=5: heart bottom point
    c.p(1, 5, cw[4]); c.p(2, 5, cha[3]); c.p(3, 5, cha[4]); c.p(4, 5, white[6]); c.p(5, 5, cha[3]); c.p(6, 5, cha[1]); c.p(7, 5, cw[2])
    # y=6: front ceramic lip
    c.p(1, 6, cw[3]); c.hline(2, 4, 6, white[6]); c.p(5, 6, white[5]); c.p(6, 6, cw[3]); c.p(7, 6, cw[1])
    # y=7..9: shaded ceramic mug cylinder
    for y in (7, 8, 9):
        c.p(2, y, white[6])
        c.p(3, y, white[5])
        c.p(4, y, white[5] if y < 9 else cw[4])
        c.p(5, y, cw[3])
        c.p(6, y, cw[1])
    c.p(3, 10, cw[3]); c.p(4, 10, cw[2]); c.p(5, 10, cw[1])

    # --- Right: Slice of Strawberry Shortcake (x=8..14, y=2..9) ---
    # Subtle outer cream edge so wedge pops on light tabletops too
    c.hline(10, 13, 3, kin[2])
    c.p(14, 4, kin[2]); c.p(14, 5, kin[2]); c.p(14, 6, kin[1]); c.p(14, 7, kin[1]); c.p(14, 8, kin[1]); c.p(14, 9, wood[2])
    # 3/4 whipped-cream top wedge (pointing front-left x=8, wide back-right x=13)
    c.hline(10, 12, 4, white[6]); c.p(13, 4, white[5])
    c.hline(9, 12, 5, white[6]); c.p(13, 5, cw[4])
    c.hline(8, 11, 6, white[6]); c.p(12, 6, cream[6]); c.p(13, 6, cw[4])
    # Glossy ruby strawberry + green leaf perched atop cake back
    c.p(12, 2, fol[5]); c.p(13, 2, fol[3])
    c.p(10, 3, red[4]); c.p(11, 3, red[5]); c.p(12, 3, red[3])
    c.p(10, 4, red[3]); c.p(11, 4, red[4]); c.p(12, 4, red[2])
    # Layered sponge & ruby strawberry-cream front cut face (y=7..9)
    c.p(8, 7, cream[5]); c.p(9, 7, cream[5]); c.p(10, 7, cream[4]); c.p(11, 7, cream[4]); c.p(12, 7, cream[3]); c.p(13, 7, cw[3])
    c.p(8, 8, white[6]); c.p(9, 8, red[3]); c.p(10, 8, white[6]); c.p(11, 8, red[4]); c.p(12, 8, white[5]); c.p(13, 8, cw[3])
    c.p(8, 9, cream[4]); c.p(9, 9, cream[4]); c.p(10, 9, cream[3]); c.p(11, 9, cream[3]); c.p(12, 9, cream[2]); c.p(13, 9, cw[2])

    # --- Front: Sleek Stainless Dessert Fork (x=4..11, y=11..12) ---
    c.p(4, 12, steel[6]); c.p(5, 12, steel[6]); c.p(6, 12, steel[5]); c.p(7, 12, steel[4])
    c.p(8, 12, steel[5])
    c.p(9, 11, steel[6]); c.p(10, 11, steel[4]); c.p(11, 11, steel[5])
    c.p(9, 12, steel[5]); c.p(10, 12, wood[3]); c.p(11, 12, steel[4])

    return c.save("mo2k-c05-tray-latte-cake")


# ---------------------------------------------------------------------------
# 2. mo2k-c05-tray-iced-croiss (1x1 = 16x16, Class B)
#    Clean café tray holding tall layered iced latte with straw and flaky golden butter croissant
# ---------------------------------------------------------------------------
def gen_tray_iced_croiss() -> Path:
    c = Canvas(16, 16)
    dw = R["darkwood"]
    wood = R["wood"]
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    cream = R["cream"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    fw = R["floorwood"]
    grn = R["green"]
    kuro = R["kuro"]

    # Ground shadow
    c.hline(2, 14, 15, kuro[1])
    c.p(15, 14, kuro[1])

    # Clean rectangular-rounded dark walnut café tray (x=0..15, y=6..14)
    c.hline(1, 14, 6, dw[4])
    for y in range(7, 13):
        c.p(0, y, dw[2] if y < 11 else dw[1])
        c.p(15, y, dw[1] if y < 11 else dw[0])
        c.hline(1, 14, y, dw[3] if y % 2 == 0 else dw[4])
    # Raised polished walnut front lip (y=13) + front tray thickness (y=14)
    c.p(0, 13, dw[2])
    c.hline(1, 8, 13, wood[5])
    c.hline(9, 14, 13, wood[4])
    c.p(15, 13, dw[1])
    c.hline(1, 8, 14, dw[2])
    c.hline(9, 13, 14, dw[1])
    c.p(14, 14, dw[0])

    # --- Left: Tall Layered Iced Latte Glass with Green Straw (x=1..6, y=0..12) ---
    # Café green straw angling up-left
    c.p(2, 0, grn[4]); c.p(2, 1, grn[4]); c.p(3, 1, grn[3])
    # 3/4 Glass top rim (y=2..4) with crisp outer glass contour
    c.p(2, 2, glass[3]); c.p(3, 2, grn[4]); c.p(4, 2, glass[4]); c.p(5, 2, glass[3])
    c.p(1, 3, glass[3]); c.p(2, 3, white[6]); c.p(3, 3, grn[3]); c.p(4, 3, cw[5]); c.p(5, 3, glass[5]); c.p(6, 3, glass[2])
    c.p(1, 4, glass[4]); c.p(2, 4, white[6]); c.p(3, 4, cw[5]); c.p(4, 4, cw[5]); c.p(5, 4, glass[4]); c.p(6, 4, glass[2])
    # Glass vertical walls (x=1 crisp cool contour/highlight, x=6 dark glass contour)
    for y in range(5, 12):
        c.p(1, y, glass[4] if y < 9 else glass[3])
        c.p(6, y, glass[1])
    # Layer 1 (y=5..6): Rich dark espresso float + floating ice cube
    c.p(2, 5, white[6]); c.p(3, 5, white[6]); c.p(4, 5, wood[2]); c.p(5, 5, wood[1])
    c.p(2, 6, cha[4]); c.p(3, 6, cha[3]); c.p(4, 6, cream[5]); c.p(5, 6, wood[2])
    # Layer 2 (y=7..8): Marbled caramel-milk swirl
    c.p(2, 7, white[6]); c.p(3, 7, cha[5]); c.p(4, 7, cha[4]); c.p(5, 7, cha[3])
    c.p(2, 8, cream[6]); c.p(3, 8, cha[6]); c.p(4, 8, white[6]); c.p(5, 8, cha[4])
    # Layer 3 (y=9..10): Pure cold milk base
    c.p(2, 9, white[6]); c.p(3, 9, cream[6]); c.p(4, 9, white[5]); c.p(5, 9, cw[3])
    c.p(2, 10, white[6]); c.p(3, 10, white[5]); c.p(4, 10, cream[5]); c.p(5, 10, cw[3])
    # Thick clear glass bottom (y=11..12)
    c.p(2, 11, glass[6]); c.p(3, 11, cw[5]); c.p(4, 11, glass[5]); c.p(5, 11, glass[3])
    c.p(2, 12, glass[4]); c.p(3, 12, glass[4]); c.p(4, 12, glass[3]); c.p(5, 12, glass[2])

    # --- Right: Wide Curved Flaky Golden Butter Croissant (x=7..14, y=7..12) ---
    # Subtle folded café parchment napkin tucked behind right corner (no distracting bottom square feet)
    c.p(12, 7, cream[5]); c.p(13, 7, white[6]); c.p(13, 8, cream[4])
    # Croissant contact shadow on dark walnut tray
    c.hline(8, 13, 11, dw[1])
    c.p(7, 11, dw[2]); c.p(14, 11, dw[1])

    # Wide crescent croissant: plump golden center segment (x=9..12, y=7..9) + two curved front horns (x=7..8 & x=13..14)
    c.p(9, 7, org[4]); c.p(10, 7, yel[5]); c.p(11, 7, org[5]); c.p(12, 7, org[3])
    c.p(8, 8, org[4]); c.p(9, 8, fw[2]); c.p(10, 8, yel[5]); c.p(11, 8, org[4]); c.p(12, 8, fw[2]); c.p(13, 8, org[4])
    c.p(7, 9, yel[4]); c.p(8, 9, org[4]); c.p(9, 9, fw[3]); c.p(10, 9, org[4]); c.p(11, 9, org[3]); c.p(12, 9, fw[2]); c.p(13, 9, org[4]); c.p(14, 9, org[3])
    # Curved crescent tips curling slightly forward at y=10..11
    c.p(7, 10, org[3]); c.p(8, 10, fw[3])
    c.p(10, 10, fw[2]); c.p(11, 10, fw[2])
    c.p(13, 10, org[3]); c.p(14, 10, fw[2])
    c.p(7, 11, fw[2]); c.p(14, 11, wood[2])

    return c.save("mo2k-c05-tray-iced-croiss")


# ---------------------------------------------------------------------------
# 3. mo2k-c05-afternoontea-3t (1x2 = 16x32, Class C)
#    Elegant gold 3-tier afternoon-tea tower loaded with finger sandwiches, scones, and pastel macarons
# ---------------------------------------------------------------------------
def gen_afternoontea_3t() -> Path:
    c = Canvas(16, 32)
    yel = R["yellow"]
    org = R["orange"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    pink = R["pink"]
    grn = R["green"]
    fol = R["foliage"]
    red = R["red"]
    wood = R["wood"]
    fw = R["floorwood"]
    kuro = R["kuro"]

    # --- Top Ornate Brushed-Gold Loop Handle (y=1..5) ---
    c.p(7, 1, yel[4]); c.p(8, 1, yel[2])
    c.p(6, 2, yel[4]); c.p(9, 2, yel[2])
    c.p(6, 3, yel[3]); c.p(9, 3, org[2])
    c.p(7, 4, yel[4]); c.p(8, 4, yel[2])
    c.p(7, 5, yel[4]); c.p(8, 5, yel[2])

    # --- Tier 1: Top Porcelain Plate (x=3..12, y=6..11) + Pastel Macarons ---
    # Porcelain rim w/ subtle coolwhite[2] outer contour so plate pops on light backgrounds
    c.p(3, 8, cw[2]); c.hline(4, 11, 8, white[5]); c.p(12, 8, cw[2])
    c.p(3, 9, cw[3]); c.hline(4, 9, 9, white[6]); c.hline(10, 11, 9, cw[4]); c.p(12, 9, cw[2])
    c.p(4, 10, cw[3]); c.hline(5, 8, 10, cw[3]); c.hline(9, 11, 10, cw[2])
    c.hline(5, 10, 11, cw[1])
    # Rose-pink macaron (left, x=4..6, y=6..8)
    c.p(4, 6, pink[4]); c.p(5, 6, pink[3])
    c.p(4, 7, white[6]); c.p(5, 7, pink[5]); c.p(6, 7, pink[3])
    c.p(4, 8, pink[4]); c.p(5, 8, pink[2])
    # Pistachio-mint macaron (right, x=9..11, y=6..8)
    c.p(10, 6, grn[4]); c.p(11, 6, grn[3])
    c.p(9, 7, grn[4]); c.p(10, 7, cream[6]); c.p(11, 7, grn[3])
    c.p(10, 8, grn[3]); c.p(11, 8, grn[2])
    # Lemon-berry petit-four (center-front, x=6..9, y=6..9)
    c.p(7, 6, red[4]); c.p(8, 6, red[3])
    c.p(6, 7, yel[5]); c.p(7, 7, yel[5]); c.p(8, 7, yel[4])
    c.p(6, 8, cream[6]); c.p(7, 8, yel[4]); c.p(8, 8, org[4])

    # --- Upper-Mid Gold Spindle (y=11..13) ---
    c.p(7, 11, yel[4]); c.p(8, 11, yel[1])
    c.p(7, 12, yel[5]); c.p(8, 12, yel[2])
    c.p(7, 13, yel[4]); c.p(8, 13, yel[1])

    # --- Tier 2: Middle Porcelain Plate (x=2..13, y=14..19) + Scones & Berry Tart ---
    c.p(2, 15, cw[2]); c.hline(3, 12, 15, white[5]); c.p(13, 15, cw[2])
    c.p(2, 16, cw[3]); c.hline(3, 12, 16, white[5]); c.p(13, 16, cw[2])
    c.p(2, 17, cw[3]); c.hline(3, 9, 17, white[6]); c.hline(10, 12, 17, cw[4]); c.p(13, 17, cw[2])
    c.hline(3, 8, 18, cw[3]); c.hline(9, 12, 18, cw[2])
    c.hline(5, 10, 19, cw[1])
    # Golden British scone w/ clotted cream & ruby jam (left, x=3..6, y=13..16)
    c.p(4, 13, org[4]); c.p(5, 13, org[3])
    c.p(3, 14, org[4]); c.p(4, 14, white[6]); c.p(5, 14, white[6]); c.p(6, 14, red[3])
    c.p(3, 15, cream[5]); c.p(4, 15, red[4]); c.p(5, 15, red[3]); c.p(6, 15, org[3])
    c.p(4, 16, org[4]); c.p(5, 16, fw[3])
    # Glossy strawberry custard tartlet (right, x=9..12, y=13..16)
    c.p(10, 13, red[4]); c.p(11, 13, red[3])
    c.p(9, 14, red[4]); c.p(10, 14, red[3]); c.p(11, 14, fol[5]); c.p(12, 14, red[2])
    c.p(9, 15, white[6]); c.p(10, 15, cream[6]); c.p(11, 15, cream[5]); c.p(12, 15, cream[4])
    c.p(9, 16, org[4]); c.p(10, 16, org[4]); c.p(11, 16, org[3]); c.p(12, 16, fw[2])
    # Petite chocolate éclair (front center, x=6..9, y=14..16)
    c.p(7, 14, yel[4]); c.p(8, 14, yel[2])
    c.p(6, 15, wood[2]); c.p(7, 15, white[6]); c.p(8, 15, wood[1])
    c.p(6, 16, org[5]); c.p(7, 16, cream[4]); c.p(8, 16, org[3])

    # --- Lower-Mid Gold Spindle (y=19..21) ---
    c.p(7, 19, yel[4]); c.p(8, 19, yel[1])
    c.p(7, 20, yel[5]); c.p(8, 20, yel[2])
    c.p(7, 21, yel[4]); c.p(8, 21, yel[1])

    # --- Tier 3: Grand Bottom Porcelain Plate (x=1..14, y=22..28) + Finger Sandwiches ---
    c.p(1, 23, cw[2]); c.hline(2, 13, 23, white[5]); c.p(14, 23, cw[2])
    c.p(1, 24, cw[3]); c.hline(2, 13, 24, white[5]); c.p(14, 24, cw[2])
    c.p(1, 25, cw[3]); c.hline(2, 13, 25, white[5]); c.p(14, 25, cw[2])
    c.p(1, 26, cw[3]); c.hline(2, 9, 26, white[6]); c.hline(10, 13, 26, cw[4]); c.p(14, 26, cw[2])
    c.hline(2, 8, 27, cw[3]); c.hline(9, 13, 27, cw[2])
    # Cucumber & herb tea sandwiches (left, x=2..6, y=21..25)
    c.hline(3, 5, 21, cream[4])
    c.p(2, 22, cream[5]); c.p(3, 22, fol[5]); c.p(4, 22, grn[4]); c.p(5, 22, cream[5])
    c.p(2, 23, white[6]); c.p(3, 23, white[6]); c.p(4, 23, cream[5]); c.p(5, 23, fol[4])
    c.p(2, 24, fol[5]); c.p(3, 24, grn[4]); c.p(4, 24, white[6]); c.p(5, 24, cream[4])
    c.hline(3, 5, 25, cream[5])
    # Smoked salmon & cream cheese finger sandwiches (right, x=10..13, y=21..25)
    c.hline(10, 12, 21, cream[4])
    c.p(10, 22, cream[5]); c.p(11, 22, org[4]); c.p(12, 22, pink[4]); c.p(13, 22, cream[3])
    c.p(10, 23, white[6]); c.p(11, 23, cream[6]); c.p(12, 23, cream[5]); c.p(13, 23, org[3])
    c.p(10, 24, org[4]); c.p(11, 24, pink[4]); c.p(12, 24, cream[5]); c.p(13, 24, cream[3])
    c.hline(10, 12, 25, cream[4])
    # Egg-salad ribbon sandwich (center-front, x=6..9, y=22..25)
    c.p(7, 22, yel[4]); c.p(8, 22, yel[2])
    c.hline(6, 9, 23, white[6])
    c.p(6, 24, yel[5]); c.p(7, 24, yel[4]); c.p(8, 24, fol[5]); c.p(9, 24, yel[3])
    c.hline(6, 8, 25, cream[6]); c.p(9, 25, cream[4])

    # --- Brushed-Gold Pedestal Base & Splayed Feet (y=28..30) ---
    c.p(4, 28, yel[5]); c.hline(5, 7, 28, yel[4]); c.hline(8, 10, 28, yel[2]); c.p(11, 28, yel[1])
    c.p(3, 29, yel[4]); c.p(4, 29, yel[3]); c.hline(5, 10, 29, kuro[1]); c.p(11, 29, yel[2]); c.p(12, 29, yel[1])
    c.hline(3, 13, 30, kuro[1])

    return c.save("mo2k-c05-afternoontea-3t")


# ---------------------------------------------------------------------------
# 4. mo2k-c05-bingsu-bowl-mango (1x1 = 16x16, Class A)
#    Brass bowl piled high with golden cubed mango bingsu topped with ice cream scoop and mini pitcher
# ---------------------------------------------------------------------------
def gen_bingsu_bowl_mango() -> Path:
    c = Canvas(16, 16)
    yel = R["yellow"]
    org = R["orange"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    fol = R["foliage"]
    dw = R["darkwood"]
    wood = R["wood"]
    kuro = R["kuro"]

    # Ground drop shadow
    c.hline(2, 14, 15, kuro[1])

    # Dark wooden bingsu coaster under brass bowl (x=1..10, y=13..14)
    c.hline(1, 9, 13, dw[4]); c.p(10, 13, dw[2])
    c.hline(1, 8, 14, dw[2]); c.p(9, 14, dw[1])

    # --- Korean Hammered Brass Footed Bowl (유기그릇, x=1..10, y=8..13) ---
    # Brass rim (y=8..9)
    c.p(1, 8, yel[3]); c.p(10, 8, yel[1])
    c.p(1, 9, yel[4]); c.p(2, 9, yel[5]); c.hline(3, 7, 9, yel[3]); c.p(8, 9, yel[2]); c.p(9, 9, yel[1]); c.p(10, 9, yel[0])
    # Rounded brass bowl belly (y=10..11)
    c.p(1, 10, yel[3]); c.p(2, 10, yel[4]); c.p(3, 10, yel[5]); c.hline(4, 6, 10, yel[3]); c.p(7, 10, org[2]); c.p(8, 10, yel[1]); c.p(9, 10, yel[0])
    c.p(2, 11, yel[2]); c.p(3, 11, yel[4]); c.hline(4, 6, 11, yel[2]); c.p(7, 11, yel[1]); c.p(8, 11, yel[0])
    # Brass bowl pedestal foot (y=12..13)
    c.p(4, 12, yel[3]); c.p(5, 12, yel[4]); c.p(6, 12, yel[2]); c.p(7, 12, yel[1])
    c.p(3, 13, yel[4]); c.hline(4, 6, 13, yel[3]); c.p(7, 13, yel[2]); c.p(8, 13, wood[1])

    # --- Snowy Shaved Milk-Ice Bed + Chunky Golden-Orange Mango Cubes (x=2..9, y=1..8) ---
    # Crisp snowy shaved milk-ice collar at y=7..8 cleanly separating golden mango pile from brass rim!
    c.p(2, 7, cw[3]); c.p(3, 7, white[6]); c.p(8, 7, white[6]); c.p(9, 7, cw[3])
    c.p(2, 8, white[6]); c.p(3, 8, white[6]); c.p(4, 8, cw[5]); c.p(7, 8, white[6]); c.p(8, 8, cw[5]); c.p(9, 8, cw[4])

    # Rich diced golden-orange mango cubes heaped over snow-ice (y=4..8)
    c.p(3, 4, org[3]); c.p(4, 4, yel[5]); c.p(5, 4, org[4]); c.p(6, 4, yel[5]); c.p(7, 4, org[3]); c.p(8, 4, org[2])
    c.p(3, 5, yel[5]); c.p(4, 5, org[4]); c.p(5, 5, org[2]); c.p(6, 5, org[4]); c.p(7, 5, org[3]); c.p(8, 5, org[2])
    c.p(2, 6, org[3]); c.p(3, 6, org[4]); c.p(4, 6, yel[5]); c.p(5, 6, org[4]); c.p(6, 6, org[2]); c.p(7, 6, yel[5]); c.p(8, 6, org[3]); c.p(9, 6, org[2])
    c.p(4, 7, org[4]); c.p(5, 7, yel[5]); c.p(6, 7, org[4]); c.p(7, 7, org[3])
    c.p(5, 8, org[4]); c.p(6, 8, org[3])

    # Top Vanilla Ice Cream Scoop + Fresh Mint Leaf (y=1..3, x=4..9)
    c.p(4, 1, cw[3]); c.p(5, 1, white[6]); c.p(6, 1, cw[3])
    c.p(4, 2, white[6]); c.p(5, 2, white[6]); c.p(6, 2, cream[5]); c.p(7, 2, cw[3])
    c.p(4, 3, cream[6]); c.p(5, 3, white[6]); c.p(6, 3, cream[4]); c.p(7, 3, fol[4])
    # Mint leaf sprig
    c.p(7, 1, fol[5]); c.p(8, 2, fol[6]); c.p(9, 2, fol[3])

    # --- Right: Mini Porcelain Condensed-Milk Pitcher w/ Crisp Contour (x=11..15, y=8..14) ---
    c.hline(12, 14, 8, cw[2])
    c.p(11, 9, cw[3]); c.p(12, 9, white[6]); c.p(13, 9, cream[5]); c.p(14, 9, cw[3])
    c.p(11, 10, white[6]); c.p(12, 10, cream[5]); c.p(13, 10, cream[6]); c.p(14, 10, cw[2])
    for y in (11, 12, 13):
        c.p(11, y, cw[3])
        c.p(12, y, white[6])
        c.p(13, y, white[5] if y < 13 else cw[4])
        c.p(14, y, cw[2])
    c.p(15, 10, cw[3]); c.p(15, 11, cw[3]); c.p(15, 12, cw[1])  # tiny handle
    c.hline(12, 14, 14, cw[1])

    return c.save("mo2k-c05-bingsu-bowl-mango")


# ---------------------------------------------------------------------------
# 5. mo2k-c05-waffle-icecream (1x1 = 16x16, Class B)
#    Ceramic dessert plate with crispy caramelized croffle topped with vanilla scoop and berries
# ---------------------------------------------------------------------------
def gen_waffle_icecream() -> Path:
    c = Canvas(16, 16)
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    fw = R["floorwood"]
    wood = R["wood"]
    red = R["red"]
    navy = R["navy"]
    blue = R["blue"]
    fol = R["foliage"]
    kuro = R["kuro"]

    # Ground shadow
    c.hline(3, 13, 15, kuro[1])
    c.p(14, 14, kuro[1])

    # --- Wide Round 3/4 Ceramic Dessert Plate w/ Clean Outer Rim Contour (x=0..15, y=4..14) ---
    c.hline(4, 11, 4, cw[3])
    c.p(2, 5, cw[3]); c.hline(3, 12, 5, white[6]); c.p(13, 5, cw[3])
    for y in range(6, 12):
        lx = 0 if 7 <= y <= 10 else 1
        rx = 15 if 7 <= y <= 10 else 14
        c.p(lx, y, cw[3])
        c.p(lx + 1, y, white[6])
        c.hline(lx + 2, rx - 1, y, white[5] if y < 10 else cw[4])
        c.p(rx, y, cw[2])
    # Front plate rim highlight (y=12..13) + 1px ceramic base edge (y=14)
    c.p(1, 12, cw[3]); c.hline(2, 10, 12, white[6]); c.hline(11, 13, 12, cw[4]); c.p(14, 12, cw[2])
    c.p(2, 13, cw[3]); c.hline(3, 9, 13, cw[3]); c.hline(10, 13, 13, cw[2])
    c.hline(4, 11, 14, cw[1])

    # --- Crispy Caramelized Waffle-Pressed Croffle (x=2..13, y=6..11) ---
    for y in range(6, 11):
        for x in range(3, 13):
            if (x == 3 or x == 12) and y in (6, 10):
                continue
            is_pocket = ((x + y) % 2 == 1) and (4 <= x <= 11) and (6 <= y <= 9)
            if is_pocket:
                c.p(x, y, fw[1] if x > 8 else fw[2])
            else:
                c.p(x, y, yel[4] if (x + y < 13) else org[4])
    c.p(2, 8, org[4]); c.p(2, 9, fw[3])
    c.p(13, 8, org[3]); c.p(13, 9, fw[2])
    c.hline(4, 7, 11, org[3]); c.hline(8, 11, 11, fw[2])
    c.p(3, 10, fw[2]); c.p(12, 10, wood[2])

    # --- Plump Vanilla Ice Cream Scoop + Mint Leaf + Fresh Berries ---
    # Subtle warm contour around top of vanilla scoop so it pops cleanly on light backgrounds
    c.p(6, 1, cream[3]); c.p(7, 1, cream[3])
    c.p(5, 2, cream[3]); c.p(6, 2, white[6]); c.p(7, 2, cream[6]); c.p(8, 2, cream[3])
    c.p(4, 3, cream[3]); c.p(5, 3, white[6]); c.p(6, 3, white[6]); c.p(7, 3, cream[6]); c.p(8, 3, cream[5])
    c.p(5, 4, white[6]); c.p(6, 4, cream[6]); c.p(7, 4, cream[5]); c.p(8, 4, cream[4]); c.p(9, 4, cw[4])
    c.p(5, 5, cream[6]); c.p(6, 5, white[6]); c.p(7, 5, cream[5]); c.p(8, 5, cream[4]); c.p(9, 5, cw[3])
    c.p(6, 6, white[6]); c.p(7, 6, cream[5]); c.p(8, 6, cream[3])
    c.p(6, 7, cream[6])

    # Fresh green mint leaf garnish
    c.p(9, 2, fol[6]); c.p(10, 2, fol[4]); c.p(9, 3, fol[4])

    # Glossy strawberries/raspberries & dark blueberries
    c.p(3, 6, red[5]); c.p(4, 6, red[3])
    c.p(3, 7, red[3]); c.p(4, 7, red[2])
    c.p(9, 7, red[5]); c.p(10, 7, red[3])
    c.p(9, 8, red[3]); c.p(10, 8, red[2])
    c.p(5, 8, blue[3]); c.p(5, 9, navy[2])
    c.p(11, 6, blue[3]); c.p(11, 7, navy[1])

    return c.save("mo2k-c05-waffle-icecream")


# ---------------------------------------------------------------------------
# 6. mo2k-c05-cake-whole-box (1x1 = 16x16, Class A)
#    Crisp pastel-cream patisserie square cake box tied with crimson satin ribbon bow
# ---------------------------------------------------------------------------
def gen_cake_whole_box() -> Path:
    c = Canvas(16, 16)
    cream = R["cream"]
    kin = R["kinari"]
    white = R["white"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    pink = R["pink"]
    kuro = R["kuro"]

    # Ground drop shadow
    c.hline(3, 14, 15, kuro[1])
    c.vline(14, 11, 14, kuro[1])

    # --- Strict Class A Orthogonal 3/4 Square Patisserie Cake Box (x=2..13, y=3..14) ---
    c.hline(3, 12, 3, kin[1])  # back top edge
    c.vline(2, 4, 13, kin[1])  # left vertical contour
    c.vline(13, 4, 13, kin[0]) # right vertical contour
    c.hline(3, 12, 14, kin[0]) # bottom front contour

    # Top lid flat 3/4 surface (5px deep: y=4..8)
    for y in range(4, 9):
        c.hline(3, 12, y, cream[6] if y < 7 else kin[5])
        c.p(3, y, white[6])
        c.p(12, y, kin[4])
    # 1px bright front lid edge (y=8) + 1px lid overhang eave shadow (y=9)
    c.hline(3, 12, 8, white[6])
    c.hline(3, 12, 9, kin[1])

    # Vertical front box face (y=10..13)
    for y in range(10, 14):
        c.hline(3, 6, y, kin[5] if y < 13 else kin[4])
        c.hline(9, 12, y, kin[4] if y < 13 else kin[3])
    # Gold patisserie seal sticker on front-left panel
    c.p(4, 11, yel[4]); c.p(5, 11, yel[3])
    c.p(4, 12, yel[3]); c.p(5, 12, yel[2])

    # --- Crimson Satin Cross-Ribbon & Plump Balanced Top Bow ---
    c.p(2, 6, maple[1])
    c.hline(3, 6, 6, red[3])
    c.hline(9, 12, 6, red[2])
    c.p(13, 6, maple[0])

    c.p(7, 3, maple[2]); c.p(8, 3, maple[1])
    for y in range(4, 9):
        c.p(7, y, red[4]); c.p(8, y, red[3])
    c.p(7, 8, red[5]); c.p(8, 8, red[4])
    c.p(7, 9, maple[1]); c.p(8, 9, maple[0])
    for y in range(10, 14):
        c.p(7, y, red[3]); c.p(8, y, red[2])
    c.p(7, 14, maple[0]); c.p(8, 14, maple[0])

    # Balanced dimensional crimson satin bow on top center (x=4..11, y=2..6)
    c.p(5, 2, red[3]); c.p(6, 2, maple[2])
    c.p(4, 3, red[3]); c.p(5, 3, red[5]); c.p(6, 3, red[4])
    c.p(4, 4, maple[2]); c.p(5, 4, red[4]); c.p(6, 4, maple[2])

    c.p(9, 2, red[3]); c.p(10, 2, maple[2])
    c.p(9, 3, red[4]); c.p(10, 3, red[5]); c.p(11, 3, maple[2])
    c.p(9, 4, maple[2]); c.p(10, 4, red[3]); c.p(11, 4, maple[1])

    c.p(7, 3, red[2]); c.p(8, 3, maple[2])
    c.p(7, 4, red[4]); c.p(8, 4, red[3])
    c.p(6, 5, red[3]); c.p(9, 5, maple[2])

    # Neat birthday candle pouch tucked under ribbon on lid front-right (inside clean box silhouette!)
    c.p(10, 5, yel[4])  # tiny gold wick tip
    c.p(10, 6, white[6]); c.p(11, 6, pink[4])
    c.p(10, 7, pink[4]); c.p(11, 7, white[6])

    return c.save("mo2k-c05-cake-whole-box")


# ---------------------------------------------------------------------------
# 7. mo2k-c05-drink-carrier-4 (1x1 = 16x16, Class A)
#    Kraft cardboard 4-cup café drink carrier holding two hot sleeved cups and two iced drinks
# ---------------------------------------------------------------------------
def gen_drink_carrier_4() -> Path:
    c = Canvas(16, 16)
    cedar = R["cedar"]
    wood = R["wood"]
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    cream = R["cream"]
    cha = R["cha"]
    grn = R["green"]
    org = R["orange"]
    pink = R["pink"]
    mid = R["midori"]
    kuro = R["kuro"]

    # Ground drop shadow
    c.hline(2, 14, 15, kuro[1])
    c.p(15, 13, kuro[1]); c.p(15, 14, kuro[1])

    # --- Back Row: Two Tall Iced Drinks Offset Slightly Outer/Upper for Crisp 4-Cup Read (y=0..7) ---
    # Back-Left: Iced Latte w/ Clear Dome Lid & Green Straw (x=1..5, y=0..7)
    c.p(3, 0, grn[4]); c.p(3, 1, grn[4])
    c.p(2, 2, glass[4]); c.p(3, 2, grn[3]); c.p(4, 2, glass[4])
    c.p(1, 3, glass[4]); c.p(2, 3, white[6]); c.p(3, 3, cw[5]); c.p(4, 3, glass[5]); c.p(5, 3, glass[2])
    c.p(1, 4, glass[3]); c.p(2, 4, cha[4]); c.p(3, 4, white[6]); c.p(4, 4, cha[3]); c.p(5, 4, wood[2])
    c.p(1, 5, glass[3]); c.p(2, 5, cream[6]); c.p(3, 5, cha[5]); c.p(4, 5, cream[5]); c.p(5, 5, cha[3])

    # Back-Right: Iced Strawberry-Ade / Iced Berry Tea w/ Straw (x=10..14, y=0..7)
    c.p(12, 0, org[4]); c.p(12, 1, org[4])
    c.p(11, 2, glass[4]); c.p(12, 2, org[3]); c.p(13, 2, glass[4])
    c.p(10, 3, glass[4]); c.p(11, 3, white[6]); c.p(12, 3, cw[5]); c.p(13, 3, glass[5]); c.p(14, 3, glass[2])
    c.p(10, 4, glass[3]); c.p(11, 4, wood[2]); c.p(12, 4, white[6]); c.p(13, 4, cha[3]); c.p(14, 4, wood[1])
    c.p(10, 5, glass[3]); c.p(11, 5, cha[3]); c.p(12, 5, cha[4]); c.p(13, 5, wood[2]); c.p(14, 5, wood[1])

    # Central Kraft Cardboard Handle Arch Rising Clearly Between Back & Front Cups (x=6..9, y=2..9)
    c.hline(6, 9, 2, wood[2])
    c.p(6, 3, cedar[5]); c.p(7, 3, cedar[5]); c.p(8, 3, cedar[4]); c.p(9, 3, wood[2])
    c.p(6, 4, cedar[4]); c.p(7, 4, wood[1]); c.p(8, 4, wood[1]); c.p(9, 4, cedar[3])  # finger grip hole!
    c.p(6, 5, cedar[4]); c.p(7, 5, cedar[4]); c.p(8, 5, cedar[3]); c.p(9, 5, wood[2])
    c.hline(6, 9, 6, wood[2])  # cross divider bar

    # --- Front Row: Two Distinct Hot Sleeved Cups Clearly Separated in Front (y=5..10) ---
    # Front-Left Hot Cup (x=2..6, y=5..10) — Sage Green Sleeve
    c.hline(3, 5, 5, cw[2])  # crisp top contour separating front lid from back iced drink!
    c.p(2, 6, cw[3]); c.p(3, 6, white[6]); c.p(4, 6, white[6]); c.p(5, 6, kuro[2]); c.p(6, 6, cw[3])
    c.p(2, 7, white[5]); c.hline(3, 5, 7, cw[4]); c.p(6, 7, cw[2])
    c.p(2, 8, white[6]); c.hline(3, 5, 8, white[5]); c.p(6, 8, cw[3])
    c.p(2, 9, mid[5]); c.p(3, 9, mid[6]); c.p(4, 9, grn[3]); c.p(5, 9, mid[4]); c.p(6, 9, mid[2])
    c.p(2, 10, mid[4]); c.hline(3, 5, 10, mid[4]); c.p(6, 10, mid[2])

    # Center vertical kraft divider strip (x=7..8, y=7..10)
    for y in range(7, 11):
        c.p(7, y, cedar[4]); c.p(8, y, wood[2])

    # Front-Right Hot Cup (x=9..13, y=5..10) — Warm Kraft/Terracotta Sleeve
    c.hline(10, 12, 5, cw[2])  # crisp top contour separating front lid from back iced drink!
    c.p(9, 6, cw[3]); c.p(10, 6, white[6]); c.p(11, 6, white[6]); c.p(12, 6, kuro[2]); c.p(13, 6, cw[3])
    c.p(9, 7, white[5]); c.hline(10, 12, 7, cw[4]); c.p(13, 7, cw[2])
    c.p(9, 8, white[6]); c.hline(10, 12, 8, white[5]); c.p(13, 8, cw[3])
    c.p(9, 9, org[4]); c.p(10, 9, org[5]); c.p(11, 9, pink[3]); c.p(12, 9, org[3]); c.p(13, 9, wood[2])
    c.p(9, 10, org[3]); c.hline(10, 12, 10, org[3]); c.p(13, 10, wood[2])

    # --- Kraft Cardboard 4-Cup Carrier Base Tray (Class A orthogonal walls x=1..14, y=8..14) ---
    c.vline(1, 8, 13, wood[2])
    c.vline(14, 8, 13, wood[1])
    # 1px crisp front carrier tray rim highlight (y=11)
    c.p(1, 11, wood[2]); c.hline(2, 7, 11, cedar[6]); c.hline(8, 13, 11, cedar[5]); c.p(14, 11, wood[1])
    # Front vertical kraft carrier wall (y=12..13) + bottom edge (y=14)
    for y in (12, 13):
        c.hline(2, 6, y, cedar[4] if y == 12 else cedar[3])
        c.p(7, y, cedar[3]); c.p(8, y, wood[3])
        c.hline(9, 13, y, cedar[3] if y == 12 else cedar[2])
    c.p(4, 12, wood[2]); c.p(11, 12, wood[2])
    c.hline(1, 7, 14, wood[2]); c.hline(8, 14, 14, wood[1])

    return c.save("mo2k-c05-drink-carrier-4")


# ---------------------------------------------------------------------------
# 8. mo2k-c05-pancake-souffle (1x1 = 16x16, Class B)
#    Fluffy jiggly Japanese soufflé pancake stack dusted with powdered sugar, butter pat, and maple syrup
# ---------------------------------------------------------------------------
def gen_pancake_souffle() -> Path:
    c = Canvas(16, 16)
    tile = R["tile"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    fw = R["floorwood"]
    red = R["red"]
    fol = R["foliage"]
    kuro = R["kuro"]

    # Ground drop shadow
    c.hline(3, 13, 15, kuro[1])
    c.p(14, 14, kuro[1])

    # --- Slate-Blue Rimmed Café Brunch Plate (x=0..15, y=6..14) ---
    c.hline(3, 12, 6, tile[4])
    for y in range(7, 13):
        x0 = 0 if 8 <= y <= 11 else 1
        x1 = 15 if 8 <= y <= 11 else 14
        c.p(x0, y, tile[5] if y < 11 else tile[4])
        c.hline(x0 + 1, x1 - 1, y, white[5] if y < 11 else cw[4])
        c.p(x1, y, tile[2])
    c.p(1, 13, tile[4]); c.hline(2, 9, 13, tile[6]); c.hline(10, 13, 13, tile[4]); c.p(14, 13, tile[2])
    c.hline(3, 8, 14, tile[3]); c.hline(9, 12, 14, tile[2])

    # --- Bottom Plump Fluffy Soufflé Pancake Disk (x=1..10, y=8..12) ---
    # Seared golden top crease clearly separating top & bottom pancakes (y=8..9)
    c.p(1, 9, org[4]); c.hline(2, 9, 8, fw[3]); c.p(10, 9, fw[2])
    c.p(2, 9, org[4]); c.hline(3, 8, 9, org[4]); c.p(9, 9, org[3])
    # Thick airy custard side of bottom pancake (y=10..11) + soft base (y=12)
    for y in (10, 11):
        c.p(1, y, org[4])
        c.p(2, y, cream[6])
        c.hline(3, 7, y, yel[5] if y == 10 else cream[5])
        c.p(8, y, cream[4])
        c.p(9, y, cream[3])
        c.p(10, y, org[3])
    c.hline(2, 8, 12, cream[4]); c.p(9, 12, org[3])

    # --- Top Plump Fluffy Soufflé Pancake Disk (x=2..10, y=2..8) ---
    # 4px-tall 3/4 elliptical golden-seared pancake cap (y=2..5) + snowy powdered sugar clusters!
    c.p(4, 2, org[4]); c.p(5, 2, white[6]); c.p(6, 2, org[4]); c.p(7, 2, org[4]); c.p(8, 2, fw[3])
    c.p(3, 3, white[6]); c.p(4, 3, org[5]); c.p(5, 3, org[4]); c.p(8, 3, white[6]); c.p(9, 3, org[3])
    c.p(2, 4, org[4]); c.p(3, 4, org[5]); c.p(4, 4, white[6]); c.p(5, 4, org[4]); c.p(8, 4, org[4]); c.p(9, 4, org[3]); c.p(10, 4, fw[2])
    c.p(3, 5, org[5]); c.p(4, 5, org[4]); c.p(8, 5, org[3]); c.p(9, 5, fw[3])
    # Thick jiggly pale-custard vertical puff wall of top pancake (y=6..7)
    for y in (6, 7):
        c.p(2, y, org[4])
        c.p(3, y, cream[6])
        c.p(4, y, yel[5])
        c.p(5, y, yel[5])
        c.p(6, y, cream[5])
        c.p(7, y, cream[5])
        c.p(8, y, cream[4])
        c.p(9, y, cream[3])
        c.p(10, y, org[3])

    # --- Melting Square Golden Butter Pat & Glossy Amber Maple Syrup Cascade ---
    c.p(6, 3, white[6]); c.p(7, 3, yel[5])
    c.p(6, 4, yel[5]); c.p(7, 4, yel[4])
    # Maple syrup pool + twin glossy drips across the 2-pancake stack
    c.p(5, 5, fw[2]); c.p(6, 5, org[2]); c.p(7, 5, fw[2])
    c.p(5, 6, org[2]); c.p(5, 7, fw[2])
    c.p(7, 6, fw[2]); c.p(7, 7, org[2]); c.p(7, 8, fw[1]); c.p(7, 9, fw[2]); c.p(7, 10, org[2])

    # --- Right Side of Plate: Whipped Cream Swirl & Fresh Red Berry + Mint (x=11..14, y=7..12) ---
    c.p(12, 7, cw[3])
    c.p(11, 8, white[6]); c.p(12, 8, white[6]); c.p(13, 8, cw[4])
    c.p(11, 9, white[6]); c.p(12, 9, cw[5]); c.p(13, 9, cw[3])
    c.p(13, 10, fol[5])
    c.p(11, 10, red[5]); c.p(12, 10, red[3])
    c.p(11, 11, red[3]); c.p(12, 11, red[2])

    return c.save("mo2k-c05-pancake-souffle")


# ---------------------------------------------------------------------------
# 9. mo2k-c05-matcha-whisk-set (1x1 = 16x16, Class B)
#    Dark stoneware chawan bowl with vibrant green frothy matcha beside bamboo chasen whisk
# ---------------------------------------------------------------------------
def gen_matcha_whisk_set() -> Path:
    c = Canvas(16, 16)
    cedar = R["cedar"]
    wood = R["wood"]
    straw = R["straw"]
    kuro = R["kuro"]
    ibu = R["ibushi"]
    fol = R["foliage"]
    grn = R["green"]
    cream = R["cream"]

    # Ground drop shadow
    c.hline(2, 14, 15, kuro[1])
    c.p(15, 14, kuro[1])

    # --- Natural Hinoki Wooden Tea Tray Coaster (x=0..15, y=8..14) ---
    c.hline(1, 14, 8, cedar[4])
    for y in range(9, 13):
        c.p(0, y, wood[2]); c.p(15, y, wood[1])
        c.hline(1, 14, y, cedar[5] if y < 11 else cedar[4])
    c.p(0, 13, wood[2]); c.hline(1, 9, 13, cedar[6]); c.hline(10, 14, 13, cedar[5]); c.p(15, 13, wood[1])
    c.hline(1, 9, 14, wood[2]); c.hline(10, 14, 14, wood[1])
    c.hline(3, 9, 12, cedar[2])
    c.hline(12, 14, 12, cedar[2])

    # --- Left: Handcrafted Dark Stoneware Chawan Matcha Bowl (x=1..10, y=3..12) ---
    c.hline(3, 8, 3, kuro[4])
    c.p(2, 4, kuro[4]); c.p(3, 4, grn[4]); c.p(4, 4, fol[5]); c.p(5, 4, fol[6]); c.p(6, 4, fol[5]); c.p(7, 4, grn[4]); c.p(8, 4, grn[3]); c.p(9, 4, kuro[2])
    c.p(1, 5, kuro[4]); c.p(2, 5, fol[5]); c.p(3, 5, fol[6]); c.p(4, 5, cream[6]); c.p(5, 5, grn[5]); c.p(6, 5, fol[6]); c.p(7, 5, fol[5]); c.p(8, 5, grn[3]); c.p(9, 5, grn[2]); c.p(10, 5, kuro[2])
    c.p(1, 6, kuro[3]); c.p(2, 6, grn[4]); c.p(3, 6, fol[5]); c.p(4, 6, grn[5]); c.p(5, 6, cream[6]); c.p(6, 6, grn[4]); c.p(7, 6, fol[4]); c.p(8, 6, grn[3]); c.p(9, 6, kuro[2]); c.p(10, 6, kuro[1])
    c.p(2, 7, kuro[4]); c.hline(3, 6, 7, kuro[3]); c.hline(7, 8, 7, kuro[2]); c.p(9, 7, kuro[1])

    c.p(1, 8, kuro[3]); c.p(2, 8, kuro[5]); c.p(3, 8, ibu[3]); c.hline(4, 7, 8, kuro[2]); c.p(8, 8, kuro[1]); c.p(9, 8, kuro[1]); c.p(10, 8, kuro[0])
    c.p(1, 9, kuro[2]); c.p(2, 9, kuro[4]); c.p(3, 9, kuro[3]); c.hline(4, 7, 9, kuro[2]); c.p(8, 9, kuro[1]); c.p(9, 9, kuro[0])
    c.p(2, 10, kuro[3]); c.p(3, 10, kuro[3]); c.hline(4, 7, 10, kuro[1]); c.p(8, 10, kuro[0])
    c.p(3, 11, kuro[2]); c.hline(4, 7, 11, kuro[1]); c.p(8, 11, kuro[0])
    c.hline(4, 7, 12, kuro[0])

    # --- Right: Standing Bamboo Chasen Matcha Whisk (x=11..14, y=2..12) ---
    c.p(12, 2, straw[4]); c.p(13, 2, straw[3])
    c.p(11, 3, straw[4]); c.p(12, 3, straw[2]); c.p(13, 3, cream[5]); c.p(14, 3, straw[2])
    c.p(11, 4, cream[5]); c.p(12, 4, straw[2]); c.p(13, 4, straw[4]); c.p(14, 4, straw[1])
    c.p(11, 5, straw[4]); c.p(12, 5, straw[4]); c.p(13, 5, straw[2]); c.p(14, 5, straw[2])
    c.p(11, 6, straw[3]); c.p(12, 6, cream[4]); c.p(13, 6, straw[3]); c.p(14, 6, straw[1])
    c.p(12, 7, straw[4]); c.p(13, 7, straw[2])
    c.p(12, 8, kuro[1]); c.p(13, 8, kuro[0])
    c.p(12, 9, straw[5]); c.p(13, 9, straw[3])
    c.p(12, 10, straw[4]); c.p(13, 10, straw[2])
    c.p(12, 11, straw[3]); c.p(13, 11, straw[1])

    return c.save("mo2k-c05-matcha-whisk-set")


# ---------------------------------------------------------------------------
# 10. mo2k-c05-cookie-jar-glass (1x1 = 16x16, Class C)
#     Round clear glass apothecary counter jar overflowing with chunky chocolate-chip cookies
# ---------------------------------------------------------------------------
def gen_cookie_jar_glass() -> Path:
    c = Canvas(16, 16)
    glass = R["glass"]
    white = R["white"]
    cw = R["coolwhite"]
    org = R["orange"]
    yel = R["yellow"]
    cedar = R["cedar"]
    wood = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    kuro = R["kuro"]

    # Ground drop shadow
    c.hline(4, 13, 15, kuro[1])
    c.p(13, 14, kuro[1])

    # --- Top Clear-Glass Apothecary Finial Knob & 3/4 Domed Lid (y=0..4) ---
    c.p(7, 0, glass[4]); c.p(8, 0, glass[3])
    c.p(7, 1, white[6]); c.p(8, 1, glass[3])
    c.p(5, 2, glass[4]); c.p(6, 2, white[6]); c.p(7, 2, cw[5]); c.p(8, 2, glass[5]); c.p(9, 2, glass[4]); c.p(10, 2, glass[2])
    c.p(4, 3, glass[4]); c.p(5, 3, white[6]); c.hline(6, 9, 3, cw[5]); c.p(10, 3, glass[4]); c.p(11, 3, glass[2])
    c.p(4, 4, glass[3]); c.hline(5, 9, 4, glass[3]); c.p(10, 4, glass[2]); c.p(11, 4, glass[1])

    # --- Plump Cylindrical Clear Glass Jar Body (x=2..13, y=5..14) ---
    c.p(3, 5, glass[4]); c.p(4, 5, white[6]); c.hline(5, 11, 5, glass[5]); c.p(12, 5, glass[2])
    for y in range(6, 13):
        c.p(2, y, glass[3] if y < 10 else glass[2])
        c.p(13, y, glass[1])

    # --- Chunky Golden Chocolate-Chip Cookies Packed Inside Jar (x=3..12, y=6..12) ---
    for y in range(6, 13):
        for x in range(3, 13):
            c.p(x, y, cedar[5] if (x + y) % 3 == 0 else org[4])

    # Cookie 1 (upper-left)
    c.p(5, 6, yel[5]); c.p(6, 6, org[5])
    c.p(4, 7, org[5]); c.p(5, 7, dw[1]); c.p(6, 7, org[4]); c.p(7, 7, dw[2])
    c.p(5, 8, org[4]); c.p(6, 8, fw[3]); c.p(7, 8, wood[2])
    # Cookie 2 (upper-right)
    c.p(9, 6, org[5]); c.p(10, 6, dw[1])
    c.p(8, 7, yel[4]); c.p(9, 7, org[4]); c.p(10, 7, org[3]); c.p(11, 7, cedar[4])
    c.p(8, 8, dw[1]); c.p(9, 8, org[4]); c.p(10, 8, dw[2]); c.p(11, 8, fw[2])
    c.p(9, 9, wood[2]); c.p(10, 9, wood[2])
    # Cookie 3 (lower-left front)
    c.p(5, 9, yel[5]); c.p(6, 9, org[5])
    c.p(4, 10, org[5]); c.p(5, 10, org[4]); c.p(6, 10, dw[1]); c.p(7, 10, org[4])
    c.p(4, 11, dw[2]); c.p(5, 11, org[4]); c.p(6, 11, org[3]); c.p(7, 11, dw[1])
    c.p(5, 12, fw[3]); c.p(6, 12, wood[2])
    # Cookie 4 (lower-right front)
    c.p(8, 10, org[5]); c.p(9, 10, dw[1]); c.p(10, 10, org[4])
    c.p(8, 11, org[4]); c.p(9, 11, org[3]); c.p(10, 11, dw[2]); c.p(11, 11, fw[2])
    c.p(8, 12, fw[3]); c.p(9, 12, wood[2]); c.p(10, 12, wood[2])

    # --- Crisp Clear-Glass Specular Reflection & Thick Glass Bottom Overlay ---
    c.p(3, 6, white[6]); c.p(3, 7, white[6]); c.p(3, 8, glass[6]); c.p(3, 9, white[6]); c.p(3, 10, glass[6]); c.p(3, 11, glass[5])
    c.p(4, 6, white[6])
    for y in range(6, 13):
        c.p(12, y, glass[5] if y < 9 else glass[4])
    c.p(3, 13, glass[4]); c.p(4, 13, white[6]); c.hline(5, 9, 13, cw[5]); c.hline(10, 11, 13, glass[4]); c.p(12, 13, glass[2])
    c.hline(4, 9, 14, glass[3]); c.hline(10, 11, 14, glass[2])

    return c.save("mo2k-c05-cookie-jar-glass")


def build_preview_4x(paths: list[Path]) -> None:
    """Render clean 4x visual inspection sheet on both dark & warm-cafe checker cards."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 136
    cell_h = 168
    pad = 16
    board = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(board)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h

        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(42, 38, 60, 255), outline=(84, 76, 104, 255))

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        sw_y = oy + 14
        dx = ox + 10
        draw.rectangle([dx, sw_y, dx + 54, sw_y + 132], fill=(24, 22, 36, 255))
        board.alpha_composite(up, (dx + (54 - up.width) // 2, sw_y + (132 - up.height) // 2))

        lx = ox + 70
        draw.rectangle([lx, sw_y, lx + 54, sw_y + 132], fill=(214, 196, 180, 255))
        board.alpha_composite(up, (lx + (54 - up.width) // 2, sw_y + (132 - up.height) // 2))

        label = p.stem.replace("mo2k-c05-", "")
        draw.text((ox + 10, oy + cell_h - 18), label, fill=(242, 238, 234, 255))

    board.save(PREVIEW_PATH, "PNG")


def main() -> None:
    paths = [
        gen_tray_latte_cake(),
        gen_tray_iced_croiss(),
        gen_afternoontea_3t(),
        gen_bingsu_bowl_mango(),
        gen_waffle_icecream(),
        gen_cake_whole_box(),
        gen_drink_carrier_4(),
        gen_pancake_souffle(),
        gen_matcha_whisk_set(),
        gen_cookie_jar_glass(),
    ]
    build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
