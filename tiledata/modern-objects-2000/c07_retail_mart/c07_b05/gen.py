#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c07_retail_mart — Batch c07_b05 (의류 매장·패션 부티크·편집숍 10종)

Strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
and Form-Class A/B/C 3/4 orthographic physical-depth perspective rules.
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


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c07-cloth-rack-round (32x32, Class C)
# Circular chrome boutique clothing carousel packed with colorful pastel
# jackets, blouses, and dresses
# ---------------------------------------------------------------------------
def gen_cloth_rack_round() -> Canvas:
    c = Canvas(32, 32)
    st = P["steel"]
    sh = P["pavement"][0]

    # Soft elliptical ground contact shadow (down-right bias)
    c.ellipse_fill(16.5, 28.0, 10.5, 2.4, sh)

    # 4-star / weighted circular chrome base on floor
    c.hline(9, 22, 28, st[1])
    c.hline(8, 23, 27, st[3])
    c.hline(10, 21, 26, st[4])
    c.hline(12, 18, 26, st[6])
    # Star feet accents with front/back 3/4 offset
    c.rect(7, 27, 8, 28, st[2])
    c.rect(23, 27, 24, 28, st[1])
    c.rect(11, 29, 13, 29, st[4])
    c.rect(19, 29, 21, 29, st[2])

    # Central chrome pole rising from base
    c.vline(14, 21, 26, st[2])
    c.vline(15, 21, 26, st[6])
    c.vline(16, 21, 26, st[4])
    c.vline(17, 21, 26, st[1])

    # Back-arc pastel garments peeking behind the upper carousel ring (y=4..8)
    back_cols = [
        (6, 9, P["blue"]),
        (10, 13, P["white"]),
        (14, 17, P["teal"]),
        (18, 21, P["pink"]),
        (22, 25, P["yellow"]),
    ]
    for x0, x1, rmp in back_cols:
        c.rect(x0, 5, x1, 8, rmp[3])
        c.hline(x0, x1, 4, rmp[4])
        c.vline(x0, 5, 8, rmp[1])

    # 3/4 Elliptical Chrome Carousel Ring (y=3..9, x=5..26)
    # Back arc of ring
    c.hline(9, 22, 3, st[2])
    c.hline(7, 24, 4, st[5])
    c.set(6, 5, st[5])
    c.set(5, 6, st[4])
    c.set(25, 5, st[4])
    c.set(26, 6, st[3])
    # Radial chrome spokes inside ring
    c.hline(7, 24, 6, st[3])
    c.hline(13, 18, 5, st[4])

    # Boutique round oak/brass topper sign disc in center (y=1..5)
    cd = P["cedar"]
    cr = P["cream"]
    c.hline(13, 18, 1, cd[2])
    c.rect(12, 2, 19, 4, cr[5])
    c.hline(13, 18, 2, cr[6])
    c.vline(12, 2, 4, cd[2])
    c.vline(19, 2, 4, cd[1])
    c.hline(13, 18, 5, cd[3])
    # Mini rose/gold accent text mark on plaque
    c.hline(14, 17, 3, P["pink"][2])
    c.set(15, 4, st[5])
    c.set(16, 4, st[3])

    # Front arc of chrome ring (y=7..9)
    c.set(5, 7, st[2])
    c.set(6, 8, st[5])
    c.set(26, 7, st[1])
    c.set(25, 8, st[4])
    c.hline(7, 24, 8, st[6])
    c.hline(9, 22, 9, st[2])

    # Helper to draw rich overlapping hanging pastel garments around front arc
    def draw_garment(x0: int, y_top: int, w: int, h: int, rmp: list, style: str) -> None:
        x1 = x0 + w - 1
        yb = y_top + h - 1
        # Chrome hanger hook onto ring
        hx = x0 + w // 2
        c.set(hx, y_top - 1, st[6])
        # Wooden hanger shoulder tip
        c.hline(x0 + 1, x1 - 1, y_top, cd[5])

        # Garment body with cylindrical 3/4 fabric shading + vertical fold valley
        for y in range(y_top + 1, yb + 1):
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = rmp[1]
                elif x == x1:
                    col = rmp[0]
                elif x == x0 + 1:
                    col = rmp[5]
                elif x == x0 + 2:
                    col = rmp[4]
                elif x == x1 - 1:
                    col = rmp[2]
                else:
                    col = rmp[3]
                c.set(x, y, col)

        # Top shoulder contour softening
        c.set(x0, y_top + 1, TRANSPARENT)
        c.set(x1, y_top + 1, TRANSPARENT)
        c.set(x0 + 1, y_top + 1, rmp[2])
        c.set(x1 - 1, y_top + 1, rmp[1])
        # Bottom hem outline & subtle wave
        for x in range(x0, x1 + 1):
            c.set(x, yb, rmp[1] if x < x1 else rmp[0])

        if style == "cardigan":
            # Button placket & pocket
            bx = x0 + w // 2
            c.vline(bx, y_top + 2, yb - 1, rmp[2])
            for by in range(y_top + 3, yb - 1, 3):
                c.set(bx, by, cr[6])
        elif style == "tweed":
            # Notched lapel + brass buttons + tweed fleck
            c.set(x0 + 2, y_top + 2, cr[5])
            c.set(x0 + 3, y_top + 3, cr[4])
            c.set(x0 + 2, y_top + 5, P["yellow"][4])
            c.set(x0 + 2, y_top + 8, P["yellow"][4])
            c.hline(x0 + 1, x0 + 3, y_top + 9, rmp[2])
        elif style == "dress":
            # Pleated waist & flared skirt folds
            wy = y_top + 5
            c.hline(x0 + 1, x1 - 1, wy, P["yellow"][4])
            for y in range(wy + 1, yb):
                c.set(x0 + 2, y, rmp[5])
                c.set(x0 + 3, y, rmp[2])
                if x0 + 4 < x1:
                    c.set(x0 + 4, y, rmp[4])
        elif style == "blouse":
            # Silk tie bow at collar
            c.set(x0 + 2, y_top + 2, cr[6])
            c.set(x0 + 3, y_top + 2, cr[5])
            c.set(x0 + 2, y_top + 3, cr[4])

    # Outer side garments (slightly higher on the carousel curve)
    draw_garment(3, 8, 5, 13, P["blue"], "cardigan")      # Powder-blue cardigan
    draw_garment(24, 8, 5, 13, P["aka"], "blouse")        # Coral-peach blouse
    # Mid-curve garments
    draw_garment(6, 9, 6, 14, P["pink"], "tweed")         # Blush-pink tweed jacket
    draw_garment(20, 9, 6, 14, P["yellow"], "cardigan")   # Butter-yellow blazer
    # Front-most centerpiece garments
    draw_garment(10, 10, 6, 14, P["cream"], "blouse")     # Ivory silk trench-blouse
    draw_garment(15, 10, 6, 15, P["teal"], "dress")       # Mint pleated midi dress

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c07-cloth-rack-long (48x48, Class C)
# Minimalist matte-black and brass boutique clothing rack displaying curated
# coats, knit sweaters, and folded denim
# ---------------------------------------------------------------------------
def gen_cloth_rack_long() -> Canvas:
    c = Canvas(48, 48)
    ku = P["kuro"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(4, 43, 45, 45, sh)
    c.hline(5, 44, 46, sh)

    # Back uprights of matte-black steel A/box frame (recessed & darker for Class C 3/4 depth)
    c.vline(6, 5, 41, ku[0])
    c.vline(7, 5, 41, ku[2])
    c.vline(40, 5, 41, ku[0])
    c.vline(41, 5, 41, ku[1])

    # Lower 3/4 Oak & Matte-Black Platform Shelf (y=36..42)
    # 4px 3/4 oak deck (y=36..39)
    c.rect(5, 36, 42, 39, cd[4])
    c.hline(5, 42, 36, wd[1])
    c.hline(6, 41, 37, cd[5])
    # Subtle plank grain
    c.hline(8, 22, 38, cd[3])
    c.hline(28, 39, 39, cd[3])
    # 1px crisp front oak lip (y=40) + 2px matte-black steel frame (y=41..42)
    c.hline(4, 43, 40, cd[6])
    c.hline(4, 43, 41, ku[2])
    c.hline(4, 43, 42, ku[0])

    # Folded selvedge & light-wash denim stacks + white boutique sneakers on lower deck
    def denim_stack(x0: int, rmp: list) -> None:
        # 3/4 top folded plane (y=32..34)
        c.rect(x0, 32, x0 + 6, 34, rmp[4])
        c.hline(x0, x0 + 6, 32, rmp[2])
        c.hline(x0 + 1, x0 + 5, 33, rmp[5])
        # Tan leather jeans patch
        c.rect(x0 + 4, 33, x0 + 5, 33, P["cha"][5])
        # Stacked folded denim front ribs (y=35..38)
        c.hline(x0, x0 + 6, 35, rmp[5])
        c.hline(x0, x0 + 6, 36, rmp[2])
        c.hline(x0, x0 + 6, 37, rmp[4])
        c.hline(x0, x0 + 6, 38, rmp[1])
        c.vline(x0, 33, 38, rmp[1])
        c.vline(x0 + 6, 33, 38, rmp[0])

    denim_stack(8, P["navy"])
    denim_stack(17, P["blue"])
    denim_stack(26, P["tile"])

    # Minimalist white leather sneakers pair on right side of bottom shelf (x=35..40)
    wh = P["white"]
    c.rect(35, 35, 37, 38, wh[5])
    c.hline(35, 37, 36, wh[6])
    c.set(36, 35, P["midori"][3])
    c.hline(35, 37, 38, wh[2])
    c.rect(38, 35, 40, 38, wh[4])
    c.hline(38, 40, 36, wh[6])
    c.set(39, 35, P["midori"][3])
    c.hline(38, 40, 38, wh[2])

    # Top minimalist matte-black header bar (y=4..5) & depth connectors (x=3..6, x=41..44)
    c.hline(6, 41, 4, ku[3])
    c.hline(6, 41, 5, ku[1])
    # Left & right 3/4 depth arms linking back upright to front upright
    c.set(5, 5, ku[2])
    c.set(4, 6, ku[3])
    c.set(42, 5, ku[2])
    c.set(43, 6, ku[2])

    # Gleaming brushed-brass hanging rail (y=8..9) with brass collar joints
    c.hline(5, 42, 8, yl[5])
    c.hline(5, 42, 9, yl[2])
    c.rect(4, 7, 5, 10, yl[3])
    c.rect(42, 7, 43, 10, yl[3])
    c.set(4, 7, yl[5])
    c.set(42, 7, yl[5])

    # Curated boutique garments hanging in angled 3/4 overlapping profile along brass rail
    # Draw right-to-left so each foreground garment overlaps the one to its right naturally!
    def hang_piece_34(x0: int, w: int, h: int, rmp: list, kind: str) -> None:
        x1 = x0 + w - 1
        yt = 11
        yb = yt + h - 1
        hx = x0 + w // 2
        # Brass hook over rail + sloped 3/4 wooden hanger shoulders
        c.set(hx, 7, yl[5])
        c.set(hx, 10, yl[4])
        c.hline(x0 + 2, x1 - 2, 10, cd[5])
        c.set(x0 + 3, 10, cd[6])
        c.hline(x0 + 1, x1 - 1, 11, rmp[4])

        # Main 3/4 garment body with left-lit shoulder, front chest plane, and right drop shadow edge
        for y in range(yt + 1, yb + 1):
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = rmp[1]
                elif x == x1:
                    col = rmp[0]
                elif x == x0 + 1:
                    col = rmp[5]
                elif x <= x0 + 3:
                    col = rmp[4]
                elif x == x1 - 1:
                    col = rmp[1]
                else:
                    col = rmp[3]
                c.set(x, y, col)

        # Taper top shoulder corners cleanly
        c.set(x0, yt + 1, TRANSPARENT)
        c.set(x1, yt + 1, rmp[1])
        # Bottom hem outline
        for x in range(x0, x1 + 1):
            c.set(x, yb, rmp[0] if x >= x1 - 1 else rmp[1])

        # Distinct 3/4 foreground left sleeve (shorter than coat hem, with cuff & crease!)
        sl_b = min(yb - 2, yt + 12)
        c.vline(x0 + 1, yt + 2, sl_b, rmp[5])
        c.vline(x0 + 2, yt + 2, sl_b, rmp[4])
        c.vline(x0 + 3, yt + 3, sl_b, rmp[2])  # Sleeve-to-chest shadow seam
        c.hline(x0 + 1, x0 + 2, sl_b, rmp[2])  # Sleeve cuff

        if kind == "trench":
            # Long camel wool overcoat with notched cream collar, lapels, waist belt & buttons
            c.rect(x0 + 3, yt, x0 + 4, yt + 1, P["cream"][5])
            c.vline(x0 + 4, yt + 2, yt + 5, rmp[6] if len(rmp) > 6 else rmp[5])
            c.hline(x0 + 1, x1 - 1, yt + 9, rmp[2])
            c.hline(x0 + 2, x1 - 2, yt + 8, rmp[5])
            c.set(x0 + 4, yt + 9, yl[4])
            c.set(x0 + 5, yt + 6, wd[0])
            c.set(x0 + 5, yt + 12, wd[0])
        elif kind == "cableknit":
            # Chunky cream cable-knit sweater with cosy raglan sleeve & braided cable column
            c.hline(x0 + 2, x1 - 2, yt + 1, rmp[2])
            for y in range(yt + 3, yb - 1, 2):
                c.set(x0 + 4, y, rmp[6] if len(rmp) > 6 else rmp[5])
                c.set(x0 + 5, y, rmp[2])
                c.set(x0 + 4, y + 1, rmp[3])
            c.hline(x0 + 1, x1 - 1, yb - 1, rmp[4])
        elif kind == "quilted":
            # Sage-olive quilted boutique liner jacket with horizontal baffle ribs & brass snaps
            for y in range(yt + 3, yb - 1, 3):
                c.hline(x0 + 1, x1 - 1, y, rmp[2])
            for y in range(yt + 4, yb - 1, 3):
                c.set(x0 + 5, y, yl[4])
        elif kind == "blouse":
            # Dusty-rose silk blouse with ivory tie-neck bow & soft fluid pleats
            c.rect(x0 + 3, yt + 1, x0 + 4, yt + 2, P["cream"][6])
            c.set(x0 + 4, yt + 3, P["cream"][4])
            c.vline(x0 + 5, yt + 3, yb - 2, rmp[4])
        elif kind == "navycoat":
            # Tailored navy wool blazer-coat with crisp lapel & gold buttons
            c.rect(x0 + 3, yt + 1, x0 + 4, yt + 2, P["cream"][6])
            c.set(x0 + 5, yt + 6, yl[4])
            c.set(x0 + 5, yt + 9, yl[4])
            c.hline(x0 + 4, x0 + 6, yt + 11, rmp[1])
        elif kind == "cardigan":
            # Terracotta V-neck knit cardigan with horn/pearl buttons
            c.rect(x0 + 3, yt + 1, x0 + 4, yt + 2, P["cream"][5])
            c.vline(x0 + 5, yt + 3, yb - 1, rmp[2])
            c.set(x0 + 5, yt + 5, P["cream"][6])
            c.set(x0 + 5, yt + 8, P["cream"][6])

    hang_piece_34(34, 8, 16, P["aka"], "cardigan")
    hang_piece_34(28, 8, 19, P["navy"], "navycoat")
    hang_piece_34(23, 7, 15, P["pink"], "blouse")
    hang_piece_34(18, 8, 17, P["midori"], "quilted")
    hang_piece_34(12, 8, 15, P["cream"], "cableknit")
    hang_piece_34(6, 8, 20, P["cha"], "trench")

    # Front uprights of matte-black steel frame (drawn in front for crisp foreground framing)
    c.vline(3, 6, 44, ku[0])
    c.vline(4, 6, 44, ku[3])
    c.set(4, 6, ku[4])
    c.vline(43, 6, 44, ku[2])
    c.vline(44, 6, 44, ku[0])
    # Brass leveling feet caps
    c.hline(3, 4, 44, yl[3])
    c.hline(43, 44, 44, yl[3])
    c.hline(6, 7, 41, yl[2])
    c.hline(40, 41, 41, yl[2])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c07-cloth-fold-table (48x32, Class A)
# Warm oak retail folding display table neatly stacked with rainbow-sorted
# cotton tees, hoodies, and jeans
# ---------------------------------------------------------------------------
def gen_cloth_fold_table() -> Canvas:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(3, 28, 46, 30, sh)

    # Recessed back table legs (y=21..27)
    c.rect(6, 21, 7, 27, wd[1])
    c.rect(40, 21, 41, 27, wd[1])

    # Lower 3/4 slatted oak shelf (x=4..43, y=23..27)
    c.rect(4, 23, 43, 25, cd[3])
    c.hline(4, 43, 23, wd[2])
    c.hline(4, 43, 26, cd[4])
    c.hline(4, 43, 27, wd[1])

    # Folded denim & knit stacks tucked on the lower shelf (y=21..25)
    for sx, rmp in [(9, P["navy"]), (18, P["blue"]), (27, P["tile"]), (34, P["stone"])]:
        c.rect(sx, 21, sx + 5, 22, rmp[3])
        c.hline(sx, sx + 5, 23, rmp[4])
        c.hline(sx, sx + 5, 24, rmp[2])
        c.hline(sx, sx + 5, 25, rmp[1])

    # Strictly vertical front Class A square oak legs (x=2..4 and x=43..45, y=20..29)
    c.rect(2, 20, 4, 29, cd[3])
    c.vline(2, 20, 29, wd[0])
    c.vline(3, 20, 28, cd[4])
    c.hline(2, 4, 29, wd[0])

    c.rect(43, 20, 45, 29, cd[2])
    c.vline(43, 20, 28, cd[3])
    c.vline(45, 20, 29, wd[0])
    c.hline(43, 45, 29, wd[0])

    # Class A Warm-Oak Tabletop:
    # 10px rectangular 3/4 top deck (x=2..45, y=8..17) — zero trapezoid, strictly vertical sides!
    c.rect(2, 8, 45, 17, cd[5])
    c.hline(2, 45, 8, wd[1])
    c.hline(3, 44, 9, cd[6])
    c.vline(2, 8, 20, wd[0])
    c.vline(45, 8, 20, wd[0])
    # Subtle warm oak grain streaks on visible deck
    c.hline(5, 16, 12, cd[4])
    c.hline(24, 38, 15, cd[4])
    c.hline(8, 30, 17, cd[4])

    # 1px crisp front bevel edge (y=18) + 2px front apron (y=19..20) + 1px eave shadow (y=21)
    c.hline(3, 44, 18, cd[6])
    c.hline(3, 44, 19, cd[3])
    c.hline(3, 44, 20, wd[2])
    c.hline(5, 42, 21, wd[0])

    # 5 Rainbow-sorted 3/4 flat-folded tee / hoodie stacks on the broad oak table deck
    def shirt_stack(x0: int, y_top: int, rmp: list, accent: list, is_hoodie: bool = False) -> None:
        w = 7
        x1 = x0 + w - 1
        # 4px flat 3/4 top folded garment plane (y_top .. y_top+3)
        c.rect(x0, y_top, x1, y_top + 3, rmp[4])
        c.hline(x0, x1, y_top, rmp[1])
        c.hline(x0 + 1, x1 - 1, y_top + 1, rmp[5])
        c.vline(x0, y_top, y_top + 7, rmp[1])
        c.vline(x1, y_top, y_top + 7, rmp[0])
        # Collar / hood detail on top folded shirt
        if is_hoodie:
            c.rect(x0 + 2, y_top, x0 + 4, y_top + 1, rmp[5])
            c.set(x0 + 3, y_top + 1, rmp[2])
            c.set(x0 + 2, y_top + 2, P["cream"][6])
            c.set(x0 + 4, y_top + 2, P["cream"][6])
        else:
            c.hline(x0 + 2, x0 + 4, y_top + 1, rmp[2])
            c.hline(x0 + 2, x0 + 4, y_top + 2, accent[5])

        # 1px front fold crease highlight (y_top+4) + 3 stacked garment edges (y_top+5..7)
        c.hline(x0 + 1, x1 - 1, y_top + 4, rmp[5])
        c.hline(x0 + 1, x1 - 1, y_top + 5, rmp[2])
        c.hline(x0 + 1, x1 - 1, y_top + 6, accent[4])
        c.hline(x0 + 1, x1 - 1, y_top + 7, rmp[3])
        c.hline(x0, x1, y_top + 8, rmp[1])
        # Crisp white vertical retail size-sticker tape ("S / M / L")
        c.vline(x1 - 2, y_top + 2, y_top + 7, P["white"][6])
        c.set(x1 - 2, y_top + 4, P["kuro"][2])
        # Soft contact shadow on oak tabletop to the right
        c.vline(x1 + 1, y_top + 2, y_top + 8, cd[3])

    shirt_stack(4, 7, P["red"], P["pink"], False)          # Coral & rose cotton tees
    shirt_stack(12, 6, P["orange"], P["yellow"], True)     # Marigold & ochre hoodies
    shirt_stack(20, 6, P["cream"], P["kinari"], False)     # Ecru & oat graphic tees
    shirt_stack(28, 6, P["midori"], P["teal"], True)       # Sage & mint hoodies
    shirt_stack(36, 7, P["blue"], P["navy"], False)        # Sky & indigo sweatshirts

    # Small brass tabletop POP price card frame on front-right corner (x=40..43, y=15..17)
    c.rect(40, 15, 43, 17, P["yellow"][3])
    c.rect(41, 15, 42, 16, P["white"][6])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c07-mannequin-pair (32x48, Class C)
# Pair of stylish boutique display mannequins dressed in a camel trench coat
# and a navy tailored blazer on pedestals
# ---------------------------------------------------------------------------
def gen_mannequin_pair() -> Canvas:
    c = Canvas(32, 48)
    sh = P["pavement"][0]
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    yl = P["yellow"]
    cr = P["cream"]

    # Ground contact shadows for staggered pair
    c.ellipse_fill(9.5, 44.5, 6.2, 2.0, sh)
    c.ellipse_fill(22.5, 42.5, 6.0, 2.0, sh)

    # --- RIGHT MANNEQUIN (slightly stepped back 2px: x=16..29, y=3..43) ---
    # 3/4 Oak & Brass boutique pedestal plinth (x=18..27, y=38..42)
    c.rect(18, 38, 27, 40, cd[4])
    c.hline(18, 27, 38, wd[1])
    c.hline(19, 26, 39, cd[5])
    c.hline(18, 27, 41, yl[4])
    c.hline(18, 27, 42, wd[0])
    c.vline(18, 38, 42, wd[0])
    c.vline(27, 38, 42, wd[0])
    # Chrome support rod
    c.vline(22, 30, 39, st[6])
    c.vline(23, 30, 39, st[2])

    # Turned brass finial & ivory mannequin neck (x=21..24, y=3..7)
    c.hline(22, 23, 3, yl[5])
    c.hline(21, 24, 4, yl[3])
    c.rect(22, 5, 23, 7, cr[5])
    c.set(22, 5, cr[6])

    # Tailored trousers / pencil skirt lower torso (x=19..26, y=23..30)
    cc = P["concrete"]
    c.rect(19, 23, 26, 30, cc[4])
    c.vline(19, 23, 30, cc[1])
    c.vline(20, 23, 29, cc[5])
    c.vline(22, 24, 30, cc[2])
    c.vline(23, 24, 30, cc[3])
    c.vline(26, 23, 30, cc[0])
    c.hline(19, 26, 30, cc[1])

    # Navy Tailored Boutique Blazer (x=17..28, y=7..23)
    nv = P["navy"]
    c.rect(17, 8, 28, 22, nv[3])
    c.hline(18, 27, 7, nv[4])
    # Tailored sleeves
    c.vline(17, 9, 21, nv[1])
    c.vline(18, 8, 21, nv[4])
    c.vline(27, 8, 21, nv[2])
    c.vline(28, 9, 21, nv[0])
    # Sleeve separation creases
    c.vline(19, 12, 21, nv[1])
    c.vline(26, 12, 21, nv[1])
    # Crisp cream turtleneck & V-lapel
    c.rect(21, 7, 24, 9, cr[6])
    c.rect(22, 10, 23, 13, cr[5])
    # Sharp blazer lapels
    c.vline(20, 8, 13, nv[5])
    c.set(21, 10, nv[5])
    c.set(21, 11, nv[4])
    c.vline(25, 8, 13, nv[4])
    c.set(24, 10, nv[4])
    c.set(24, 11, nv[2])
    # Coral silk pocket square + double brass blazer buttons
    c.set(25, 12, P["pink"][4])
    c.set(25, 13, nv[1])
    c.set(22, 15, yl[4])
    c.set(23, 15, yl[3])
    c.set(22, 18, yl[4])
    c.set(23, 18, yl[3])
    # Tailored cutaway blazer hem
    c.hline(18, 21, 23, nv[1])
    c.hline(24, 27, 23, nv[1])
    c.set(22, 22, cc[5])
    c.set(23, 22, cc[4])

    # --- LEFT MANNEQUIN (foreground: x=2..15, y=5..45) ---
    # 3/4 Oak & Brass boutique pedestal plinth (x=4..13, y=40..44)
    c.rect(4, 40, 13, 42, cd[4])
    c.hline(4, 13, 40, wd[1])
    c.hline(5, 12, 41, cd[5])
    c.hline(4, 13, 43, yl[4])
    c.hline(4, 13, 44, wd[0])
    c.vline(4, 40, 44, wd[0])
    c.vline(13, 40, 44, wd[0])
    # Chrome support rod
    c.vline(8, 33, 41, st[6])
    c.vline(9, 33, 41, st[2])

    # Turned walnut finial & mannequin neck (x=7..10, y=5..9)
    ch = P["cha"]
    c.hline(8, 9, 5, wd[3])
    c.hline(7, 10, 6, wd[2])
    c.rect(8, 7, 9, 9, cr[5])
    c.set(8, 7, cr[6])

    # Iconic Camel Double-Breasted Trench Coat (x=2..15, y=9..33)
    c.hline(4, 13, 9, ch[5])
    c.rect(3, 10, 14, 21, ch[5])
    # Flared A-line trench skirt (y=21..33)
    c.rect(2, 21, 15, 32, ch[5])
    c.hline(3, 14, 33, ch[1])
    # Left-lit camel wool shading & outer contours
    c.vline(3, 10, 20, ch[1])
    c.vline(2, 21, 32, ch[1])
    c.vline(4, 10, 20, ch[6])
    c.vline(3, 21, 32, ch[6])
    c.vline(13, 10, 20, ch[3])
    c.vline(14, 10, 20, ch[1])
    c.vline(14, 21, 32, ch[3])
    c.vline(15, 21, 32, ch[0])
    # Sleeve seams & cuffs
    c.vline(5, 13, 22, ch[3])
    c.vline(12, 13, 22, ch[2])
    c.hline(3, 4, 22, ch[3])
    c.hline(13, 14, 22, ch[2])
    # Crisp white shirt collar & wide trench storm flaps / lapels
    c.rect(8, 9, 9, 11, P["white"][6])
    c.rect(6, 10, 7, 14, ch[7])
    c.rect(10, 10, 11, 14, ch[6])
    c.hline(5, 7, 14, ch[3])
    c.hline(10, 12, 14, ch[3])
    # Double-breasted dark horn buttons
    for by in (15, 18, 23):
        c.set(7, by, wd[0])
        c.set(10, by, wd[0])
    # Cinched waist belt with brass buckle, tailored waist pinch & hanging tie tail
    c.hline(4, 13, 20, ch[3])
    c.hline(4, 13, 19, ch[6])
    c.rect(8, 19, 9, 20, yl[4])
    c.set(3, 19, TRANSPARENT)
    c.set(14, 19, TRANSPARENT)
    c.set(4, 19, ch[1])
    c.set(13, 19, ch[1])
    c.vline(7, 21, 25, ch[6])
    # Deep center coat pleat / overlap shadow
    c.vline(9, 21, 32, ch[3])
    c.vline(11, 24, 32, ch[4])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c07-fitting-room-curt (32x48, Class B)
# Warm wood-framed clothing-store fitting room doorway with sage velvet
# privacy curtain and 'FITTING' plaque
# ---------------------------------------------------------------------------
def gen_fitting_room_curt() -> Canvas:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    ku = P["kuro"]
    yl = P["yellow"]
    md = P["midori"]
    cr = P["cream"]
    gl = P["glass"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(3, 45, 30, 46, sh)

    # Strictly vertical architectural wood booth frame (x=2..29, y=2..45)
    # Class B 6px deep 3/4 rectangular top booth ceiling slab (y=2..7)
    c.rect(2, 2, 29, 7, cd[4])
    c.hline(2, 29, 2, wd[1])
    c.hline(3, 28, 3, cd[5])
    # Subtle recessed booth roof trim panel
    c.rect(5, 4, 26, 6, cd[3])
    c.hline(5, 26, 4, wd[2])
    # 1px crisp front cornice edge (y=8) + 1px eave shadow (y=9)
    c.hline(2, 29, 8, cd[6])
    c.hline(2, 29, 9, wd[0])

    # Warm oak header lintel (y=10..15) & thick vertical side jambs (x=2..5, x=26..29)
    c.rect(2, 10, 29, 15, cd[3])
    c.rect(2, 10, 5, 45, cd[3])
    c.rect(26, 10, 29, 45, cd[2])

    # Outer & inner wood architectural bevels (colored material outlines, zero black)
    c.vline(2, 2, 45, wd[0])
    c.vline(29, 2, 45, wd[0])
    c.vline(3, 10, 44, cd[5])
    c.vline(5, 15, 44, wd[1])
    c.vline(26, 15, 44, wd[1])
    c.vline(28, 10, 44, cd[3])
    c.hline(2, 5, 45, wd[0])
    c.hline(26, 29, 45, wd[0])
    c.hline(6, 25, 15, wd[0])

    # Sleek matte-black & brass 'FITTING' plaque on lintel (x=7..24, y=10..14)
    c.rect(7, 10, 24, 14, yl[3])
    c.hline(7, 24, 10, yl[5])
    c.rect(8, 11, 23, 13, ku[1])
    # Clean editorial micro-glyphs for "F I T" centered on plaque
    # 'F' (x=11..12)
    c.vline(11, 11, 13, cr[6])
    c.set(12, 11, cr[6])
    c.set(12, 12, cr[5])
    # 'I' (x=15)
    c.vline(15, 11, 13, cr[6])
    # 'T' (x=18..20)
    c.hline(18, 20, 11, cr[6])
    c.vline(19, 11, 13, cr[6])
    # Brass corner rivets on plaque
    c.set(9, 12, yl[4])
    c.set(22, 12, yl[4])
    # Glowing green vacancy indicator light on right jamb
    c.set(27, 12, P["green"][5])
    c.set(27, 13, P["green"][3])

    # Doorway opening interior (x=6..25, y=16..45)
    # Warm-lit interior booth glimpse on the left (x=6..10, y=17..44)
    c.rect(6, 17, 10, 41, cr[4])
    # Illuminated full-length interior wall mirror strip (x=6..9, y=19..38)
    c.rect(6, 19, 9, 38, gl[5])
    c.vline(9, 19, 38, yl[3])
    c.hline(6, 9, 19, yl[4])
    c.hline(6, 9, 38, yl[2])
    # Diagonal mirror reflection highlights
    for d in range(4):
        c.set(6 + (d % 3), 22 + d, gl[6])
        c.set(6 + (d % 3), 29 + d, P["white"][6])
    # Brass wall hook + hanging pink try-on garment edge inside booth
    c.set(10, 21, yl[4])
    c.vline(10, 22, 28, P["pink"][4])
    # Warm oak booth floor & plush cream threshold mat (x=6..25, y=42..45)
    c.rect(6, 42, 25, 45, P["floorwood"][3])
    c.hline(6, 25, 42, P["floorwood"][1])
    c.rect(7, 43, 23, 44, cr[5])
    c.hline(8, 22, 43, cr[6])

    # Gleaming brushed-brass curtain rod & ring eyelets (x=6..25, y=16..17)
    c.hline(6, 25, 16, yl[5])
    c.hline(6, 25, 17, yl[2])
    for rx in range(11, 25, 3):
        c.set(rx, 15, yl[4])
        c.set(rx, 16, yl[6 - 1])

    # Lush Sage-Green Velvet Privacy Curtain (x=10..25, y=17..43)
    # 4 sculptural cylindrical velvet pleat columns gathered slightly right
    fold_cols = [
        md[1],  # x=10 outer left edge
        md[5], md[6], md[4], md[2],  # Fold 1 (x=11..14)
        md[5], md[4], md[3], md[1],  # Fold 2 (x=15..18)
        md[5], md[6], md[4], md[2],  # Fold 3 (x=19..22)
        md[5], md[3], md[1],         # Fold 4 (x=23..25)
    ]
    for dx, col in enumerate(fold_cols):
        x = 10 + dx
        # Wavy draped bottom hem (crests 1px lower than valleys)
        is_crest = col in (md[5], md[6])
        yb = 43 if is_crest else 42
        c.vline(x, 18, yb, col)
        c.set(x, yb, md[1] if is_crest else md[0])
        # Top header gather shadow under brass rings
        c.set(x, 17, md[2] if is_crest else md[0])

    # Subtle brass velvet tie-back cord accent on right third (y=29..30, x=17..25)
    c.hline(18, 25, 29, yl[4])
    c.hline(19, 25, 30, yl[2])
    c.vline(21, 31, 33, yl[4])  # Brass tassel

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c07-shoe-wall-sneaker (48x48, Class A)
# Illuminated modern sneaker-boutique wall shelving showcasing crisp colorful
# high-top trainers and runners
# ---------------------------------------------------------------------------
def gen_shoe_wall_sneaker() -> Canvas:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    ku = P["kuro"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(3, 45, 46, 47, sh)

    # Strictly vertical Class A Sneaker Wall Cabinet (x=2..45, y=2..45)
    # 6px deep 3/4 cabinet top deck (y=2..7, modeled on bookshelf RIGHT gold rule)
    c.rect(2, 2, 45, 7, cd[4])
    c.hline(2, 45, 2, wd[1])
    c.hline(3, 44, 3, cd[5])
    # Sleek inset matte-charcoal LED driver top panel
    c.rect(5, 4, 42, 6, ku[2])
    c.hline(5, 42, 4, ku[1])
    # 1px crisp front cornice highlight (y=8) + 1px eave shadow (y=9)
    c.hline(2, 45, 8, cd[6])
    c.hline(2, 45, 9, wd[0])

    # Vertical warm-oak outer side pilasters (x=2..4 and x=43..45, y=9..45)
    c.rect(2, 9, 4, 45, cd[3])
    c.rect(43, 9, 45, 45, cd[2])
    c.vline(2, 2, 45, wd[0])
    c.vline(45, 2, 45, wd[0])
    c.vline(3, 9, 44, cd[5])
    c.vline(44, 9, 44, cd[3])

    # Solid lower drawer plinth (y=41..45)
    c.rect(5, 41, 42, 45, ku[2])
    c.hline(5, 42, 41, ku[3])
    c.hline(2, 45, 45, ku[0])
    # 3 subtle cabinet drawer seams & brass pulls
    c.vline(17, 41, 44, ku[0])
    c.vline(30, 41, 44, ku[0])
    for px in (10, 23, 36):
        c.hline(px, px + 2, 43, yl[4])

    # Illuminated interior display backdrop (x=5..42, y=10..40)
    # 3 Horizontal Bays:
    #   Bay 1: y=10..18, shelf at y=19..20
    #   Bay 2: y=21..29, shelf at y=30..31
    #   Bay 3: y=32..39, shelf at y=40
    bay_ranges = [(10, 18, 19), (21, 29, 30), (32, 39, 40)]
    for yt, yb, ys in bay_ranges:
        # Warm backlit cream acrylic backwall gradient
        c.hline(5, 42, yt, yl[5])          # Under-cabinet warm LED strip glow!
        c.hline(5, 42, yt + 1, cr[6])
        c.rect(5, yt + 2, 42, yb - 1, cr[5])
        c.hline(5, 42, yb, cr[3])          # Back-corner wall-to-shelf crease
        # Shelf 3/4 depth + crisp oak front lip
        if ys < 40:
            c.hline(5, 42, ys, cd[5])
            c.hline(5, 42, ys + 1, wd[2])
        else:
            c.hline(5, 42, ys, cd[5])

    # Slim vertical brass/charcoal bay dividers creating 3x3 = 9 illuminated sneaker cubbies
    for vx in (17, 30):
        c.vline(vx, 10, 40, cd[2])

    # Helper to draw crisp iconic side/3-4 profile boutique sneakers (facing right)
    def draw_sneaker(x0: int, yb: int, main: list, sec: list, sole: tuple, high_top: bool = False) -> None:
        # Sneaker width = 9px (x0 .. x0+8), resting cleanly on shelf bottom yb
        # Rubber sole (1px outsole + 1px crisp white midsole)
        c.hline(x0, x0 + 8, yb, sole)
        c.hline(x0, x0 + 8, yb - 1, wh[6])
        c.set(x0 + 8, yb - 1, wh[4])  # Toe bumper curve

        # Upper shoe body
        c.hline(x0, x0 + 7, yb - 2, main[4])
        c.hline(x0 + 1, x0 + 6, yb - 3, sec[5])
        # Toebox & vamp
        c.set(x0 + 7, yb - 2, main[3])
        c.set(x0 + 8, yb - 2, sec[5])
        # Heel counter & side swoosh/stripe accent
        c.vline(x0, yb - 3, yb - 2, main[2])
        c.set(x0 + 2, yb - 2, sec[5])
        c.set(x0 + 3, yb - 2, wh[6])
        c.set(x0 + 4, yb - 3, wh[6])
        # Laces along throat
        c.set(x0 + 4, yb - 4, wh[6])
        c.set(x0 + 5, yb - 3, wh[6])

        if high_top:
            # High-top ankle collar (2px taller at heel/ankle: x0..x0+3)
            c.rect(x0, yb - 5, x0 + 3, yb - 4, main[4])
            c.set(x0, yb - 5, main[2])
            c.set(x0 + 1, yb - 5, sec[5])
            c.set(x0 + 3, yb - 5, wh[6])  # Tongue top
        else:
            # Low-top padded collar & tongue peak
            c.set(x0 + 1, yb - 4, main[3])
            c.set(x0 + 3, yb - 4, sec[4])

    # Row 1 — High-Tops (yb = 18)
    draw_sneaker(6, 18, P["red"], wh, ku[1], True)               # Chicago Red/White High
    draw_sneaker(19, 18, P["blue"], wh, P["blue"][2], True)      # Royal Blue/White High
    draw_sneaker(32, 18, yl, P["navy"], P["navy"][1], True)      # Varsity Maize/Navy High

    # Row 2 — Chunky Runners & Mids (yb = 29)
    draw_sneaker(6, 29, P["teal"], P["orange"], ku[2], False)    # Mint/Orange Wave Runner
    draw_sneaker(19, 29, P["pink"], cr, P["pink"][2], True)      # Blush Pink Mid
    draw_sneaker(32, 29, P["midori"], P["orange"], P["cha"][4], False)  # Olive/Gum Trail

    # Row 3 — Classic Court Lows (yb = 39)
    draw_sneaker(6, 39, wh, P["green"], wh[3], False)            # Stan-Smith White/Green
    draw_sneaker(19, 39, P["steel"], wh, ku[1], False)           # Grey Suede Runner
    draw_sneaker(32, 39, P["aka"], cr, P["cha"][3], False)       # Terracotta Retro Low

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c07-shoe-bench-mirror (32x32, Class A)
# Cushioned leather shoe-store try-on bench paired with an angled floor-level
# shoe mirror and shoehorn
# ---------------------------------------------------------------------------
def gen_shoe_bench_mirror() -> Canvas:
    c = Canvas(32, 32)
    ch = P["cha"]
    wd = P["wood"]
    cd = P["cedar"]
    ku = P["kuro"]
    yl = P["yellow"]
    gl = P["glass"]
    sh = P["pavement"][0]

    # Ground contact shadows for bench + angled mirror
    c.rect(3, 27, 22, 29, sh)
    c.rect(23, 27, 30, 29, sh)

    # --- LEFT/CENTER: Class A Cushioned Leather Try-On Bench (x=2..21, y=10..28) ---
    # Recessed back legs (y=22..26)
    c.rect(5, 22, 6, 26, ku[0])
    c.rect(17, 22, 18, 26, ku[0])

    # Lower brass shoe-rest bars (y=25) & tucked boutique loafers underneath (x=8..15)
    c.hline(4, 19, 25, yl[3])
    # Pair of burgundy leather try-on loafers beneath bench
    ak = P["aka"]
    c.rect(8, 23, 10, 25, ak[4])
    c.set(9, 23, ak[6])
    c.hline(8, 10, 26, wd[0])
    c.rect(12, 23, 14, 25, ak[3])
    c.set(13, 23, ak[5])
    c.hline(12, 14, 26, wd[0])

    # Front matte-black & brass-tipped vertical bench legs (x=2..3 and x=20..21, y=21..28)
    c.rect(2, 21, 3, 27, ku[2])
    c.vline(2, 21, 27, ku[0])
    c.hline(2, 3, 28, yl[4])

    c.rect(20, 21, 21, 27, ku[1])
    c.vline(21, 21, 27, ku[0])
    c.hline(20, 21, 28, yl[3])

    # Class A 6px deep 3/4 rectangular tufted cognac-leather seat cushion top (x=2..21, y=10..15)
    c.rect(2, 10, 21, 15, ch[5])
    c.hline(2, 21, 10, ch[2])
    c.hline(3, 20, 11, ch[6])
    c.vline(2, 10, 20, ch[1])
    c.vline(21, 10, 20, ch[0])
    # 3 recessed button tufts + subtle crease lines on 3/4 leather top
    for tx in (6, 11, 16):
        c.set(tx, 13, ch[2])
        c.set(tx + 1, 13, ch[6])
        c.set(tx, 12, ch[4])
    # 1px crisp front leather piping welt (y=16)
    c.hline(3, 20, 16, ch[7])
    # 3px plump leather cushion front face (y=17..19)
    c.rect(3, 17, 20, 19, ch[4])
    c.hline(3, 20, 19, ch[3])
    for tx in (6, 11, 16):
        c.vline(tx, 17, 18, ch[3])
    # 2px solid walnut & brass base apron (y=20..21) + under-shadow (y=22)
    c.hline(2, 21, 20, wd[3])
    c.hline(2, 21, 21, wd[1])
    c.set(3, 20, yl[4])
    c.set(20, 20, yl[4])
    c.hline(4, 19, 22, ku[0])

    # Gleaming brass shoehorn with crimson leather loop resting diagonally on cushion top
    c.set(15, 11, P["red"][4])     # Crimson leather lanyard loop
    c.set(16, 12, yl[5])           # Brass handle
    c.set(17, 13, yl[5])
    c.set(18, 14, yl[4])
    c.rect(18, 15, 19, 16, yl[5])  # Curved shoehorn spoon resting over cushion front edge
    c.set(19, 17, yl[3])

    # --- RIGHT: Floor-Level Boutique Tilted Shoe Try-On Mirror (x=23..30, y=12..28) ---
    # Back easel support leg (x=29..30, y=17..27) for clear 3/4 floor-mirror depth
    c.vline(30, 18, 27, wd[1])
    c.set(30, 27, wd[0])

    # Warm-oak mirror frame with 2px 3/4 top bevel (x=23..29, y=12..28)
    c.hline(23, 29, 12, wd[1])
    c.hline(23, 29, 13, cd[6])     # 3/4 top oak frame plane
    c.rect(23, 14, 29, 27, cd[4])
    c.vline(23, 13, 28, wd[1])
    c.vline(29, 13, 28, wd[0])
    c.hline(23, 29, 27, wd[1])
    # Oak trestle feet
    c.set(23, 28, wd[0])
    c.set(24, 28, cd[3])
    c.set(28, 28, cd[2])
    c.set(29, 28, wd[0])

    # Mirror glass interior (x=24..28, y=14..26) with crisp diagonal reflections
    c.rect(24, 14, 28, 26, gl[5])
    c.hline(24, 28, 14, gl[3])
    c.vline(24, 14, 26, gl[4])
    # Crisp diagonal white/ice specular streaks
    for i in range(4):
        c.set(24 + i, 16 + i, P["white"][6])
        c.set(25 + min(i, 3), 20 + i, gl[6])
    # Subtle warm wood-floor reflection at bottom of shoe mirror
    c.hline(24, 28, 25, P["cream"][4])
    c.hline(24, 28, 26, cd[4])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c07-hat-bag-display (32x48, Class A)
# Boutique tiered display shelf showcasing structured leather handbags, caps,
# and folded silk scarves
# ---------------------------------------------------------------------------
def gen_hat_bag_display() -> Canvas:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    yl = P["yellow"]
    cr = P["cream"]
    ku = P["kuro"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(4, 45, 29, 47, sh)

    # Strictly vertical Class A Boutique Tiered Display Vitrine (x=3..28, y=2..45)
    # 6px deep 3/4 cabinet top crown deck (y=2..7)
    c.rect(3, 2, 28, 7, cd[4])
    c.hline(3, 28, 2, wd[1])
    c.hline(4, 27, 3, cd[6])
    # Brass inlaid top crown detail
    c.box_outline(6, 4, 25, 6, yl[3])
    c.rect(7, 5, 24, 5, cd[5])
    # 1px crisp front cornice edge (y=8) + 1px eave shadow (y=9)
    c.hline(3, 28, 8, cd[6])
    c.hline(3, 28, 9, wd[0])

    # Vertical warm-oak side frames (x=3..4 and x=27..28, y=9..45)
    c.rect(3, 9, 4, 45, cd[3])
    c.rect(27, 9, 28, 45, cd[2])
    c.vline(3, 2, 45, wd[0])
    c.vline(28, 2, 45, wd[0])
    c.vline(4, 9, 44, cd[5])
    c.vline(27, 9, 44, cd[3])

    # Lower boutique storage cabinet base (y=41..45) with twin paneled doors & brass knobs
    c.rect(5, 41, 26, 44, cd[3])
    c.hline(5, 26, 41, cd[5])
    c.hline(3, 28, 45, wd[0])
    c.vline(15, 41, 44, wd[1])
    c.vline(16, 41, 44, cd[4])
    c.set(14, 43, yl[4])
    c.set(17, 43, yl[4])

    # 3 Illuminated Boutique Shelves (x=5..26):
    #   Tier 1 (Hats & Caps): y=10..18, shelf at y=19..20
    #   Tier 2 (Handbags):    y=21..29, shelf at y=30..31
    #   Tier 3 (Scarves):     y=32..39, shelf at y=40
    for yt, yb, ys in [(10, 18, 19), (21, 29, 30), (32, 39, 40)]:
        c.hline(5, 26, yt, yl[5])
        c.rect(5, yt + 1, 26, yb, cr[5])
        c.hline(5, 26, yt + 1, cr[6])
        c.hline(5, 26, yb, cr[3])
        c.hline(5, 26, ys, cd[5])
        if ys < 40:
            c.hline(5, 26, ys + 1, wd[2])

    # --- TIER 1: Millinery & Caps (y=11..18) ---
    # Left (x=6..14): Camel wool wide-brim fedora perched on brass mini-stand
    ch = P["cha"]
    c.vline(10, 16, 18, yl[4])
    c.hline(9, 11, 18, yl[3])
    c.hline(6, 14, 15, ch[5])      # Wide fedora brim
    c.hline(7, 13, 16, ch[3])
    c.rect(8, 12, 12, 14, ch[5])   # Fedora crown
    c.hline(8, 12, 12, ch[6])
    c.set(10, 12, ch[3])           # Crown pinch
    c.hline(8, 12, 14, ku[1])      # Black grosgrain ribbon band
    c.set(11, 14, yl[4])

    # Right (x=17..25): Structured navy cap + blush-pink beret
    nv = P["navy"]
    c.rect(17, 15, 21, 17, nv[3])
    c.hline(18, 20, 14, nv[4])
    c.set(19, 15, P["white"][6])   # Embroidered monogram
    c.hline(17, 22, 18, nv[1])     # Curved cap visor
    c.set(22, 17, nv[4])
    # Blush beret beside it
    pk = P["pink"]
    c.rect(23, 16, 25, 18, pk[4])
    c.hline(23, 25, 16, pk[5])
    c.set(24, 15, pk[2])

    # --- TIER 2: Structured Designer Handbags (y=21..29) ---
    # Left (x=6..14): Crimson/burgundy structured Kelly top-handle bag with gold clasp
    ak = P["aka"]
    # Arched top leather handle (y=22..23)
    c.hline(9, 11, 22, ak[2])
    c.set(8, 23, ak[3])
    c.set(12, 23, ak[2])
    # Structured bag body (x=7..13, y=24..29)
    c.rect(7, 24, 13, 29, ak[4])
    c.vline(7, 24, 29, ak[1])
    c.vline(8, 24, 28, ak[5])
    c.vline(13, 24, 29, ak[0])
    c.hline(7, 13, 29, ak[1])
    # Flap edge & gleaming gold turn-lock hardware
    c.hline(8, 12, 26, ak[2])
    c.hline(8, 12, 25, ak[5])
    c.set(10, 26, yl[5])
    c.set(10, 27, yl[3])

    # Right (x=16..25): Ivory & cognac-trimmed canvas/leather tote bag
    c.vline(19, 22, 24, ch[3])
    c.vline(22, 22, 24, ch[2])
    c.hline(20, 21, 21, ch[4])
    c.rect(17, 24, 24, 29, cr[6])
    c.rect(18, 25, 23, 28, cr[5])
    # Cognac leather corner trim, straps & bottom base
    c.vline(17, 24, 29, ch[3])
    c.vline(24, 24, 29, ch[2])
    c.hline(17, 24, 29, ch[2])
    c.vline(19, 24, 27, ch[4])
    c.vline(22, 24, 27, ch[3])
    c.set(19, 25, yl[4])
    c.set(22, 25, yl[4])

    # --- TIER 3: Folded Silk Scarves & Quilted Clutch (y=33..39) ---
    # Left (x=6..12): Folded turquoise-and-gold silk scarf stack
    tl = P["teal"]
    c.rect(6, 35, 11, 39, tl[4])
    c.hline(6, 11, 35, tl[5])
    c.hline(7, 10, 36, yl[4])      # Silk border motif
    c.hline(6, 11, 37, tl[2])
    c.hline(6, 11, 38, tl[5])
    c.hline(6, 11, 39, tl[1])
    # Drape corner cascading 1px over shelf lip
    c.rect(8, 39, 10, 40, tl[4])
    c.set(9, 40, yl[4])

    # Center (x=12..17): Folded rose-and-cream silk scarf stack
    c.rect(12, 35, 17, 39, pk[4])
    c.hline(12, 17, 35, pk[5])
    c.hline(13, 16, 36, cr[6])
    c.hline(12, 17, 37, pk[2])
    c.hline(12, 17, 38, pk[5])
    c.hline(12, 17, 39, pk[1])

    # Right (x=19..25): Quilted black leather evening clutch with gold chain
    c.rect(19, 35, 25, 39, ku[2])
    c.hline(19, 25, 35, ku[3])
    c.vline(19, 35, 39, ku[0])
    c.vline(25, 35, 39, ku[0])
    c.hline(19, 25, 39, ku[0])
    # Diamond quilt highlights & gold CC/bar clasp + chain
    c.set(20, 36, ku[4])
    c.set(24, 36, ku[4])
    c.hline(21, 23, 37, yl[4])
    c.hline(20, 24, 34, yl[3])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c07-garment-steamer-st (16x32, Class C)
# Commercial retail clothing steamer beside a hanging denim jacket ready for
# the sales floor
# ---------------------------------------------------------------------------
def gen_garment_steamer_st() -> Canvas:
    c = Canvas(16, 32)
    st = P["steel"]
    ku = P["kuro"]
    yl = P["yellow"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(1, 28, 14, 30, sh)

    # Rolling commercial steamer base & caster track (x=2..12, y=28..29)
    c.hline(2, 12, 28, ku[2])
    c.hline(8, 12, 27, st[3])
    c.set(2, 29, ku[0])
    c.set(7, 29, ku[0])
    c.set(12, 29, ku[0])

    # Telescopic chrome upright pole (x=4, y=3..22) + secondary garment rack foot (x=10, y=20..28)
    c.vline(4, 3, 22, st[5])
    c.vline(10, 20, 28, st[3])
    c.vline(9, 20, 27, st[5])

    # Commercial steamer boiler & translucent water reservoir unit (x=2..7, y=21..28)
    # 3px 3/4 rounded dome cap (y=21..23)
    c.hline(3, 6, 21, yl[4])       # Brass top collar
    c.rect(2, 22, 7, 23, ku[3])
    c.hline(3, 6, 22, ku[4])
    # Boiler housing & blue water-level window (y=24..27)
    c.rect(2, 24, 7, 27, ku[2])
    c.vline(2, 22, 27, ku[0])
    c.vline(7, 22, 27, ku[0])
    c.rect(3, 24, 5, 26, gl[5])    # Translucent water tank window
    c.hline(3, 5, 24, gl[6])       # Water meniscus highlight
    c.set(6, 25, P["green"][4])    # Glowing green power LED
    c.set(6, 26, yl[4])            # Brass steam dial

    # Yellow retail tag-gun clipped to pole caddy (x=5..6, y=21..22)
    c.set(5, 21, yl[5])
    c.set(6, 21, yl[4])
    c.set(5, 22, yl[3])

    # Flexible braided steam hose looping down-left (x=1..2, y=7..23)
    c.vline(1, 8, 22, ku[1])
    c.set(2, 23, ku[1])
    c.set(2, 8, ku[2])
    # Parked T-shaped brass/steel steam nozzle head (x=1..3, y=5..7)
    c.rect(1, 5, 3, 6, st[5])
    c.hline(1, 3, 5, st[6])
    c.set(2, 7, yl[4])
    # Delicate crisp white steam wisps rising (x=1..2, y=1..4)
    cw = P["coolwhite"]
    c.set(2, 4, cw[5])
    c.set(1, 3, cw[4])
    c.set(2, 2, cw[5])
    c.set(1, 1, cw[3])

    # Top chrome hanger arm & wooden hanger holding indigo denim jacket (x=4..14, y=3..20)
    c.hline(4, 11, 3, st[5])
    c.set(10, 4, st[4])
    c.hline(7, 12, 5, P["cedar"][5])

    # Indigo Denim Trucker Jacket (x=5..14, y=6..20)
    # Sleeves (x=5..6 left sleeve, x=13..14 right sleeve)
    c.rect(5, 7, 6, 19, bl[3])
    c.vline(5, 7, 19, nv[1])
    c.vline(6, 7, 18, bl[4])
    c.hline(5, 6, 19, nv[2])       # Left cuff

    c.rect(13, 7, 14, 19, bl[2])
    c.vline(14, 7, 19, nv[0])
    c.hline(13, 14, 19, nv[1])     # Right cuff

    # Denim torso body (x=7..12, y=6..20)
    c.rect(7, 6, 12, 20, bl[3])
    c.vline(7, 7, 19, bl[4])
    c.vline(12, 7, 19, bl[2])
    c.hline(7, 12, 20, nv[1])      # Waistband hem
    # Pointed denim collar & dark neck interior
    c.hline(8, 11, 6, nv[3])
    c.set(9, 6, nv[1])
    c.set(10, 6, nv[1])
    c.set(8, 7, bl[5])
    c.set(11, 7, bl[4])
    # Center placket with copper trucker buttons + twin chest pockets
    c.vline(9, 8, 20, nv[2])
    for by in (9, 12, 15, 18):
        c.set(9, by, P["orange"][4])
    # Chest pocket flaps
    c.hline(7, 8, 10, bl[5])
    c.hline(11, 12, 10, bl[4])
    # Vertical denim felling seams
    c.vline(8, 11, 19, bl[2])
    c.vline(11, 11, 19, bl[2])

    # Crisp white & red retail price hang-tag dangling from jacket hem (x=12..13, y=20..23)
    c.set(12, 20, P["white"][3])
    c.rect(12, 21, 13, 23, P["white"][6])
    c.hline(12, 13, 21, P["red"][4])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c07-boutique-cashwrap (48x32, Class B)
# Sculptural cream travertine boutique checkout counter with slim tablet POS,
# paper shopping bags, and vase
# ---------------------------------------------------------------------------
def gen_boutique_cashwrap() -> Canvas:
    c = Canvas(48, 32)
    cr = P["cream"]
    kn = P["kinari"]
    sn = P["stone"]
    yl = P["yellow"]
    ku = P["kuro"]
    md = P["midori"]
    sh = P["pavement"][0]

    # Ground contact shadow
    c.rect(4, 28, 46, 30, sh)

    # Strictly vertical sculptural Cream Travertine Counter (x=3..44, y=9..29)
    # Class B 7px deep 3/4 rectangular travertine stone countertop (y=9..15)
    c.rect(3, 9, 44, 15, cr[5])
    c.hline(3, 44, 9, sn[2])
    c.hline(4, 43, 10, cr[6])
    # Organic horizontal travertine stone veining on top slab
    c.hline(7, 16, 12, kn[3])
    c.hline(23, 33, 11, cr[4])
    c.hline(14, 26, 14, kn[3])
    c.hline(31, 41, 13, cr[6])

    # 1px crisp travertine bullnose front edge (y=16) + 1px warm LED recess (y=17)
    c.hline(3, 44, 16, cr[6])
    c.hline(3, 44, 17, cr[2])
    c.hline(8, 39, 17, yl[3])      # Subtle warm architectural cove glow under lip!

    # Sculptural fluted travertine front facade (x=3..44, y=18..27)
    c.rect(3, 18, 44, 27, cr[4])
    # Smooth monolithic stone corner piers (x=4..7 and x=40..43)
    c.rect(4, 18, 7, 27, cr[5])
    c.vline(4, 18, 27, cr[6])
    c.rect(40, 18, 43, 27, cr[3])
    # Architectural vertical stone fluting across center panel (x=8..39)
    for fx in range(8, 40):
        m = (fx - 8) % 3
        if m == 0:
            c.vline(fx, 18, 27, cr[5])
        elif m == 1:
            c.vline(fx, 18, 27, cr[4])
        else:
            c.vline(fx, 18, 27, cr[2])
            c.set(fx, 18, cr[1])

    # Inset brushed-brass boutique brand emblem plaque on front (x=21..26, y=21..23)
    c.rect(21, 21, 26, 23, yl[4])
    c.hline(21, 26, 21, yl[5])
    c.hline(22, 25, 22, ku[2])

    # Outer vertical colored stone contours (strictly vertical x=3 and x=44)
    c.vline(3, 9, 29, sn[1])
    c.vline(44, 9, 29, sn[1])

    # Recessed brushed-brass & stone plinth toe-kick (y=28..29)
    c.hline(4, 43, 28, yl[3])
    c.hline(10, 28, 28, yl[4])
    c.hline(3, 44, 29, sn[0])

    # --- UPPER PROPS ON COUNTERTOP (Class B slim proportions) ---

    # 1. Left (x=6..15): Two luxury boutique paper shopping bags staggered in 3/4 depth
    # Larger ivory shopping bag (x=6..11, y=4..13)
    c.hline(8, 9, 2, ku[2])        # Cord handle arch
    c.set(7, 3, ku[2])
    c.set(10, 3, ku[2])
    c.hline(6, 11, 4, cr[2])       # 3/4 open bag mouth
    c.hline(7, 10, 4, P["white"][6])  # Crisp white tissue paper peeking out
    c.rect(6, 5, 11, 13, cr[6])
    c.vline(6, 5, 13, kn[1])
    c.vline(11, 5, 13, kn[2])
    c.hline(6, 11, 13, kn[1])
    c.hline(8, 9, 9, ku[2])        # Minimalist boutique wordmark
    # Smaller sage-green gift bag in front-right (x=11..15, y=6..14)
    c.hline(12, 14, 5, cr[5])      # Cream ribbon handle
    c.hline(11, 15, 6, md[2])
    c.rect(11, 7, 15, 14, md[5])
    c.vline(11, 7, 14, md[2])
    c.vline(12, 7, 13, md[6])
    c.vline(15, 7, 14, md[1])
    c.hline(11, 15, 14, md[1])
    c.set(13, 10, yl[4])           # Gold foil seal

    # 2. Center (x=19..32): Slim angled iPad/Tablet POS stand + contactless card reader
    # Aluminum pedestal stand base on counter (x=21..25, y=11..13)
    st = P["steel"]
    c.rect(21, 12, 25, 13, st[4])
    c.hline(21, 25, 13, st[2])
    c.rect(22, 10, 24, 11, st[5])
    # Slim 1px-bezel tablet screen (x=19..27, y=4..10) — strictly slim Class B, no thick roof!
    c.rect(19, 4, 27, 10, ku[1])
    c.hline(19, 27, 4, st[5])      # 1px top aluminum edge highlight
    # Glowing boutique POS interface screen (x=20..26, y=5..9)
    c.rect(20, 5, 26, 9, P["white"][6])
    c.vline(24, 5, 9, P["coolwhite"][3])
    c.hline(20, 23, 6, P["blue"][4])
    c.hline(20, 22, 8, P["concrete"][3])
    c.rect(25, 7, 26, 8, P["green"][4])  # Green checkout button
    # Contactless NFC tap card reader beside tablet (x=29..32, y=11..13)
    c.rect(29, 11, 32, 13, ku[2])
    c.hline(29, 32, 11, ku[3])
    c.set(30, 12, P["teal"][5])    # Glowing tap LED

    # 3. Right (x=34..43): Lookbook card + sculptural ceramic vase with botanicals
    # Small brass tray / lookbook cards (x=33..35, y=12..14)
    c.rect(33, 12, 35, 14, yl[4])
    c.set(34, 13, P["white"][6])

    # Sculptural terracotta ceramic vase (x=37..41, y=7..13)
    ak = P["aka"]
    c.hline(38, 40, 7, ak[2])      # Vase lip
    c.hline(38, 40, 8, ak[6])      # Neck
    c.rect(37, 9, 41, 12, ak[5])   # Rounded amphora belly
    c.vline(37, 9, 12, ak[3])
    c.vline(38, 9, 12, ak[6])
    c.vline(41, 9, 12, ak[2])
    c.hline(38, 40, 13, ak[2])     # Vase foot
    c.set(42, 13, cr[3])           # Soft countertop shadow

    # Airy eucalyptus sprigs & golden billy-ball dried botanicals (x=35..43, y=1..7)
    c.vline(39, 3, 6, md[2])
    c.set(38, 5, md[3])
    c.set(40, 5, md[3])
    # Eucalyptus leaves
    for lx, ly, col in [
        (36, 4, md[5]), (37, 4, md[4]), (35, 3, md[6]),
        (38, 2, md[5]), (39, 1, md[6]),
        (41, 4, md[5]), (42, 3, md[4]), (43, 4, md[3]),
        (40, 3, md[6]),
    ]:
        c.set(lx, ly, col)
    # Golden dried craspedia accents
    c.set(37, 2, yl[5])
    c.set(41, 2, yl[4])

    return c


GENERATORS = [
    ("mo2k-c07-cloth-rack-round", 2, 2, "C", gen_cloth_rack_round),
    ("mo2k-c07-cloth-rack-long", 3, 3, "C", gen_cloth_rack_long),
    ("mo2k-c07-cloth-fold-table", 3, 2, "A", gen_cloth_fold_table),
    ("mo2k-c07-mannequin-pair", 2, 3, "C", gen_mannequin_pair),
    ("mo2k-c07-fitting-room-curt", 2, 3, "B", gen_fitting_room_curt),
    ("mo2k-c07-shoe-wall-sneaker", 3, 3, "A", gen_shoe_wall_sneaker),
    ("mo2k-c07-shoe-bench-mirror", 2, 2, "A", gen_shoe_bench_mirror),
    ("mo2k-c07-hat-bag-display", 2, 3, "A", gen_hat_bag_display),
    ("mo2k-c07-garment-steamer-st", 1, 2, "C", gen_garment_steamer_st),
    ("mo2k-c07-boutique-cashwrap", 3, 2, "B", gen_boutique_cashwrap),
]


def build_preview_sheet(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c07_b05 (Boutique & Fashion Retail 10pcs) | 4x QA Preview | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background with subtle checkerboard inside sprite box
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(44, 41, 58, 255), outline=(84, 76, 104, 255))

        up_w = img.width * scale
        up_h = img.height * scale
        bx = cx0 + (cell_w - up_w) // 2
        by = cy0 + 18 + (192 - up_h) // 2

        # 8px checkerboard backdrop behind 4x sprite to verify binary alpha & silhouette
        for yy in range(0, up_h, 8):
            for xx in range(0, up_w, 8):
                chk = (58, 54, 74, 255) if ((xx // 8 + yy // 8) % 2 == 0) else (50, 46, 64, 255)
                draw.rectangle([bx + xx, by + yy, min(bx + up_w - 1, bx + xx + 7), min(by + up_h - 1, by + yy + 7)], fill=chk)

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + up_w, by + up_h], outline=(112, 106, 128, 255))

        # Also paste 1x actual size in top-right of card
        sheet.alpha_composite(img, (cx0 + cell_w - img.width - 14, cy0 + 12))

        short_id = item_id.replace("mo2k-c07-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 24),
            f"{tw}x{th} ({img.width}x{img.height}px) | Class {fcls}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    expected = {it["id"]: it for it in cat["batches"]["c07_b05"]["items"]}
    assert len(GENERATORS) == 10

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []

    for item_id, tw, th, fcls, fn in GENERATORS:
        assert item_id in expected, f"Missing from catalog: {item_id}"
        spec = expected[item_id]
        assert (tw, th, fcls) == (spec["w"], spec["h"], spec["formClass"]), f"Spec mismatch for {item_id}"
        canvas = fn()
        assert (canvas.w, canvas.h) == (tw * 16, th * 16), f"Size mismatch for {item_id}"
        out_file = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_file)
        rendered.append((item_id, tw, th, fcls, canvas.img))
        print(f"Wrote {out_file.name} ({canvas.w}x{canvas.h}, Class {fcls})")

    build_preview_sheet(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
