#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c07_b04 — 마트 신선식품·청과·정육·수산 10종 (fable-city.json 100% locked).

Strict 3/4 Orthographic Form-Class A/C rules:
- Class A displays/coolers/tanks/pallets: strictly vertical outer silhouettes,
  5-8px 3/4 top deck + front bevel + eave shadow + vertical front face.
- Class C hanging produce scale: slender chrome pole stand, hanging round dial
  & pan, side roll-bag dispenser, oval base & contact shadow.
- 100% locked fable-city.json palette (pv=0), binary alpha (av=0), zero #000000.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGBA = {c for ramp in PAL.values() for c in ramp}
assert (0, 0, 0, 255) not in ALLOWED_RGBA, "Pure black must never exist in palette"


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        if c is None or c[3] == 0:
            self.px[x, y] = (0, 0, 0, 0)
            return
        if c not in ALLOWED_RGBA:
            raise ValueError(f"Palette violation: {c}")
        self.px[x, y] = c

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def frame(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c07-produce-island-fr (64x32, Class A)
# Slanted wooden supermarket produce display bursting with crates of
# red apples, oranges, yellow bananas, and green grapes
# ---------------------------------------------------------------------------
def gen_produce_island_fr() -> Canvas:
    c = Canvas(64, 32)
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    rd = PAL["red"]
    ak = PAL["aka"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    fl = PAL["foliage"]
    gr = PAL["green"]
    wh = PAL["white"]
    kn = PAL["kinari"]
    kr = PAL["kuro"]
    st = PAL["straw"]
    sh = PAL["asphalt"][0]

    # Ground contact shadow (strictly cleanly tucked under base)
    c.hline(3, 61, 30, sh)
    c.hline(4, 60, 31, sh)

    # Outer strictly vertical wooden island silhouette: x=2..61, y=2..29
    c.rect(2, 2, 61, 29, wd[1])

    # Top flat 3/4 wooden rear deck / shelf (y=2..8, 7px deep top plane)
    c.hline(2, 61, 2, wd[2])
    c.rect(3, 3, 60, 7, cd[4])
    c.hline(3, 60, 3, cd[5])
    # Subtle wood grain planks on top deck
    c.hline(4, 59, 5, cd[3])
    for gx in (14, 29, 44):
        c.set(gx, 4, cd[3])
        c.set(gx + 7, 6, cd[3])

    # Small mini chalkboard toppers on top deck (2 neat signs leaving wide flat wood plane visible)
    for tx in (11, 45):
        c.rect(tx, 1, tx + 7, 5, kr[1])
        c.frame(tx, 1, tx + 7, 5, wd[3])
        c.hline(tx + 1, tx + 4, 2, yl[4])
        c.hline(tx + 1, tx + 6, 3, wh[5])
    # Small reserve wooden apple basket on center-left of top deck
    c.rect(26, 3, 35, 6, fw[2])
    c.hline(26, 35, 3, cd[5])
    for ax in (27, 30, 33):
        c.set(ax, 3, rd[4])
        c.set(ax + 1, 3, og[4])

    # 1px crisp top-deck front bevel + 1px eave shadow
    c.hline(3, 60, 8, cd[6])
    c.hline(3, 60, 9, wd[1])

    # Slanted crate bay frame (y=10..20)
    c.rect(3, 10, 60, 20, dw[1])
    # Side cheeks (2px vertical warm cedar rails)
    c.rect(2, 2, 3, 29, wd[1])
    c.vline(3, 3, 28, cd[3])
    c.rect(60, 2, 61, 29, wd[1])
    c.vline(60, 3, 28, cd[2])

    # 4 Wooden crates inside bay:
    # Crate 1: x=4..16 (Red Apples)
    # Crate 2: x=18..30 (Oranges)
    # Crate 3: x=32..44 (Yellow Bananas)
    # Crate 4: x=46..59 (Green Grapes)
    crates = [(4, 16), (18, 30), (32, 44), (46, 59)]
    for cx0, cx1 in crates:
        c.rect(cx0, 10, cx1, 19, wd[2])
        c.hline(cx0, cx1, 10, cd[3])
        c.hline(cx0, cx1, 19, cd[4])
    # Dividers between crates
    for dx in (17, 31, 45):
        c.vline(dx, 10, 20, cd[3])
        c.set(dx, 10, cd[5])

    # Helper for plump fruit sphere (3x3 with highlight & shadow)
    def draw_ball(bx: int, by: int, dark, mid, bright, spec, leaf=None):
        c.rect(bx, by, bx + 2, by + 2, mid)
        c.set(bx + 2, by + 2, dark)
        c.set(bx + 1, by + 2, dark)
        c.set(bx, by + 1, bright)
        c.set(bx + 1, by, bright)
        c.set(bx, by, spec)
        if leaf is not None:
            c.set(bx + 2, by, leaf)

    # Crate 1: Red Apples (rich clustered rows)
    apple_pos = [
        (5, 10), (8, 10), (11, 10), (14, 10),
        (4, 13), (7, 13), (10, 13), (13, 13),
        (5, 16), (8, 16), (11, 16), (14, 16),
    ]
    c.rect(5, 11, 15, 18, rd[0])
    for i, (ax, ay) in enumerate(apple_pos):
        leaf_c = fl[4] if i % 3 == 0 else None
        draw_ball(ax, ay, rd[1], rd[3], ak[5], kn[5], leaf_c)

    # Crate 2: Bright Oranges
    orange_pos = [
        (19, 10), (22, 10), (25, 10), (28, 10),
        (18, 13), (21, 13), (24, 13), (27, 13),
        (19, 16), (22, 16), (25, 16), (28, 16),
    ]
    c.rect(19, 11, 29, 18, og[0])
    for i, (ox, oy) in enumerate(orange_pos):
        stem_c = fl[3] if i % 4 == 1 else None
        draw_ball(ox, oy, og[1], og[3], og[4], yl[5], stem_c)

    # Crate 3: Yellow Banana bunches (curved crescent hands)
    c.rect(33, 11, 43, 18, yl[0])
    banana_bunches = [(33, 10), (38, 10), (33, 14), (38, 14)]
    for bx, by in banana_bunches:
        # Stem crown
        c.set(bx + 1, by, st[0])
        c.set(bx + 2, by, fl[3])
        # 3 curved fingers
        for f_off in range(3):
            fx = bx + f_off * 1
            c.set(fx, by + 1, yl[4])
            c.set(fx, by + 2, yl[4])
            c.set(fx + 1, by + 2, yl[3])
            c.set(fx + 1, by + 3, yl[5])
            c.set(fx + 2, by + 3, yl[2])
            c.set(fx + 2, by + 4, st[1])
        c.set(bx + 1, by + 1, yl[5])

    # Crate 4: Green Shine-Muscat Grape bunches
    c.rect(47, 11, 58, 18, fl[1])
    grape_bunches = [(47, 10), (51, 10), (55, 10), (48, 14), (53, 14)]
    for gx, gy in grape_bunches:
        c.set(gx + 1, gy, wd[4])  # stem
        berries = [
            (gx, gy + 1), (gx + 1, gy + 1), (gx + 2, gy + 1),
            (gx, gy + 2), (gx + 1, gy + 2), (gx + 2, gy + 2),
            (gx + 1, gy + 3), (gx + 2, gy + 3),
            (gx + 1, gy + 4),
        ]
        for j, (px, py) in enumerate(berries):
            col = fl[5] if j in (0, 1, 3) else (fl[4] if j < 6 else fl[3])
            c.set(px, py, col)
        c.set(gx, gy + 1, fl[6])
        c.set(gx + 1, gy + 2, wh[6])

    # Front slanted lip rail + clip-on price tags (y=20..21)
    c.hline(3, 60, 20, cd[5])
    c.hline(3, 60, 21, wd[2])
    for px in (8, 22, 36, 50):
        c.rect(px, 20, px + 4, 22, kr[1])
        c.hline(px + 1, px + 3, 21, yl[4])

    # Front vertical wooden cabinet skirt (y=22..29)
    c.rect(3, 22, 60, 27, cd[3])
    c.hline(3, 60, 22, cd[4])
    # 4 recessed slatted wood panels
    for px0, px1 in [(5, 16), (19, 30), (33, 44), (47, 58)]:
        c.frame(px0, 23, px1, 27, wd[2])
        c.rect(px0 + 1, 24, px1 - 1, 26, fw[3])
        c.hline(px0 + 1, px1 - 1, 24, cd[4])
        for sx in range(px0 + 3, px1 - 1, 3):
            c.vline(sx, 24, 26, wd[3])

    # Recessed dark wood kickplate (y=28..29)
    c.rect(3, 28, 60, 29, dw[1])
    c.hline(4, 59, 28, dw[2])
    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c07-produce-veg-chill (48x48, Class A)
# Chilled supermarket open misted vegetable display packed with
# cabbages, carrots, bell peppers, and leafy greens
# ---------------------------------------------------------------------------
def gen_produce_veg_chill() -> Canvas:
    c = Canvas(48, 48)
    kr = PAL["kuro"]
    md = PAL["midori"]
    gr = PAL["green"]
    fl = PAL["foliage"]
    sl = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    gl = PAL["glass"]
    og = PAL["orange"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    mp = PAL["maple"]
    pk = PAL["pink"]
    cr = PAL["cream"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 46, sh)

    # Outer strictly vertical body: x=2..45, y=2..45
    c.rect(2, 2, 45, 45, kr[1])

    # Top flat 3/4 refrigerated canopy deck (y=2..8, 7px deep)
    c.hline(2, 45, 2, kr[2])
    c.rect(3, 3, 44, 7, md[2])
    c.hline(3, 44, 3, md[3])
    # Top condenser grille & chiller duct box
    c.rect(7, 4, 21, 6, kr[2])
    for vx in range(9, 20, 2):
        c.vline(vx, 4, 6, kr[1])
    c.rect(26, 4, 40, 6, sl[3])
    c.hline(27, 39, 4, sl[5])
    # Canopy front bevel + green FRESH header fascia
    c.hline(2, 45, 8, sl[5])
    c.rect(3, 9, 44, 10, gr[1])
    c.hline(3, 44, 9, gr[2])
    # Header badge ticks ("FRESH VEG")
    c.hline(17, 30, 9, gr[3])
    for tx in (19, 21, 23, 25, 27, 29):
        c.set(tx, 9, wh[6])
    # Under-canopy glowing mist LED strip (y=11)
    c.hline(4, 43, 11, cw[5])
    for mx in range(6, 43, 5):
        c.set(mx, 12, gl[6])
        c.set(mx + 2, 13, gl[5])

    # Vertical side cheek walls (x=2..4 and x=43..45)
    c.rect(2, 8, 4, 45, kr[1])
    c.vline(3, 9, 44, md[2])
    c.vline(4, 11, 36, sl[4])
    c.rect(43, 8, 45, 45, kr[1])
    c.vline(44, 9, 44, md[1])
    c.vline(43, 11, 36, sl[3])

    # Open chilled dark interior cavity (y=12..35)
    c.rect(5, 12, 42, 35, kr[0])

    # --- TIER 1 (y=12..18): Leafy greens, broccoli, napa cabbage ---
    # Left (x=5..16): Spinach & curly kale bunches
    for bx in range(5, 16, 3):
        c.rect(bx, 13, bx + 2, 17, fl[2])
        c.set(bx, 13, fl[4])
        c.set(bx + 1, 12, fl[5])
        c.set(bx + 1, 14, gr[3])
        c.hline(bx, bx + 1, 17, cr[5])  # tied white stem band
    # Center (x=18..29): Dense broccoli crowns
    for bx in (18, 22, 26):
        c.rect(bx, 13, bx + 3, 16, gr[1])
        c.rect(bx, 13, bx + 2, 15, gr[2])
        c.set(bx + 1, 13, gr[4])
        c.set(bx, 14, fl[4])
        c.rect(bx + 1, 16, bx + 2, 17, fl[5])
    # Right (x=31..42): Half & whole Napa cabbages (baechu)
    for nx in (31, 35, 39):
        c.rect(nx, 12, nx + 2, 17, fl[5])
        c.vline(nx + 1, 13, 17, cr[5])
        c.set(nx + 1, 16, wh[6])
        c.set(nx, 12, fl[6])
        c.set(nx + 2, 14, fl[3])
    # Shelf 1 rail (y=18)
    c.hline(5, 42, 18, sl[3])
    for px in (8, 21, 34):
        c.hline(px, px + 3, 18, wh[5])

    # --- TIER 2 (y=19..26): Bell peppers (red/yellow/green) & Carrots ---
    # Left (x=5..17): Red & Yellow Bell Peppers
    peppers = [
        (5, 20, rd), (8, 19, rd), (11, 20, yl), (14, 19, yl),
        (6, 23, rd), (9, 23, yl), (12, 23, rd), (15, 23, yl),
    ]
    for px, py, ramp in peppers:
        c.rect(px, py, px + 2, py + 2, ramp[3])
        c.set(px + 2, py + 2, ramp[1])
        c.set(px, py, ramp[5])
        c.set(px + 1, py, fl[3])  # green stem
    c.vline(17, 19, 25, kr[2])

    # Center (x=18..28): Glossy Green Bell Peppers & Cucumbers
    for px, py in [(18, 20), (21, 19), (24, 20), (19, 23), (22, 23), (25, 23)]:
        c.rect(px, py, px + 2, py + 2, gr[3])
        c.set(px, py, gr[5])
        c.set(px + 2, py + 2, gr[1])
        c.set(px + 1, py, fl[5])
    c.vline(28, 19, 25, kr[2])

    # Right (x=29..42): Tapered Orange Carrot Bunches with leafy green tops
    carrot_rows = [(29, 20), (30, 22), (29, 24), (35, 21), (36, 23)]
    for cx, cy in carrot_rows:
        c.hline(cx, cx + 3, cy, og[4])
        c.set(cx, cy, og[5])
        c.set(cx + 3, cy, og[3])
        c.set(cx + 2, cy, rd[3])  #捆 tie band / root shadow
        c.hline(cx + 4, cx + 5, cy, fl[4])
        c.set(cx + 5, cy - 1, fl[5])
    # Shelf 2 rail (y=26)
    c.hline(5, 42, 26, sl[3])
    for px in (9, 21, 33):
        c.hline(px, px + 3, 26, yl[4])

    # --- TIER 3 (y=27..35): Round green cabbages & red radishes/onions ---
    # Left & Center (x=5..28): Plump round 4x4 green cabbages
    cabbages = [
        (5, 28), (10, 28), (15, 28), (20, 28), (24, 28),
        (6, 31), (11, 31), (16, 31), (21, 31), (25, 31),
    ]
    for cx, cy in cabbages:
        c.rect(cx, cy, cx + 3, cy + 3, fl[3])
        c.rect(cx, cy, cx + 2, cy + 2, fl[4])
        c.set(cx + 1, cy, fl[6])
        c.set(cx, cy + 1, gr[4])
        c.set(cx + 2, cy + 1, fl[5])
        c.set(cx + 3, cy + 3, fl[1])
    c.vline(29, 27, 34, kr[2])

    # Right (x=30..42): Red onions / radishes & romaine
    radishes = [
        (30, 28), (33, 28), (36, 28), (39, 28),
        (31, 31), (34, 31), (37, 31), (40, 31),
    ]
    for rx, ry in radishes:
        c.rect(rx, ry, rx + 2, ry + 2, mp[3])
        c.set(rx, ry, pk[4])
        c.set(rx + 1, ry + 2, wh[5])
        c.set(rx + 1, ry - 1, fl[4])

    # Clear acrylic front veg guard + green price rail (y=34..36)
    c.hline(5, 42, 34, gl[5])
    c.hline(5, 42, 35, gr[2])
    c.hline(5, 42, 36, kr[2])
    for px in (8, 17, 26, 35):
        c.hline(px, px + 3, 35, wh[6])

    # Lower chilled cabinet front (y=37..45)
    c.rect(3, 37, 44, 44, md[2])
    # Brushed steel cart bumper rail (y=38..39)
    c.hline(3, 44, 38, sl[5])
    c.hline(3, 44, 39, sl[3])
    # Dark intake louver grilles (y=41..44)
    c.rect(4, 41, 43, 44, kr[1])
    for gx in (6, 19, 32):
        c.rect(gx, 42, gx + 9, 43, kr[0])
        c.hline(gx, gx + 9, 41, md[1])
    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c07-butcher-case-meat (48x32, Class A)
# Illuminated refrigerated butcher display counter showing marbled beef
# steaks, pork cuts, and sausages on trays
# ---------------------------------------------------------------------------
def gen_butcher_case_meat() -> Canvas:
    c = Canvas(48, 32)
    sl = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    gl = PAL["glass"]
    kr = PAL["kuro"]
    rd = PAL["red"]
    ak = PAL["aka"]
    pk = PAL["pink"]
    mp = PAL["maple"]
    br = PAL["brick"]
    kn = PAL["kinari"]
    yl = PAL["yellow"]
    fl = PAL["foliage"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 30, sh)

    # Outer strictly vertical counter silhouette: x=2..45, y=3..29
    c.rect(2, 3, 45, 29, sl[1])

    # Top flat 3/4 stainless counter deck (y=3..8, 6px deep)
    c.hline(2, 45, 3, sl[3])
    c.rect(3, 4, 44, 7, sl[5])
    c.hline(3, 44, 4, sl[6])
    # Small digital butcher scale & wrap pad on top-left counter
    c.rect(6, 3, 13, 6, cw[4])
    c.hline(6, 13, 3, wh[6])
    c.rect(7, 4, 10, 5, kr[1])
    c.set(8, 4, rd[4])
    # Stacked butcher tray / paper dispenser on right
    c.rect(34, 4, 41, 6, kn[4])
    c.hline(34, 41, 4, kn[5])
    # 1px crisp specular front edge + 1px under-lip eave shadow
    c.hline(2, 45, 8, cw[5])
    c.hline(3, 44, 9, sl[2])

    # Illuminated glass butcher showcase window (y=10..21)
    c.rect(4, 10, 43, 21, kr[0])
    # Warm pink-lit top strip inside case
    c.hline(4, 43, 10, kn[5])
    # Vertical chrome mullions
    c.vline(3, 9, 21, sl[4])
    c.vline(44, 9, 21, sl[3])

    # 3 Columns x 2 Rows of black meat trays
    # Col 1 (x=5..16): Marbled Hanwoo Beef Steaks
    for ty in (11, 16):
        c.rect(5, ty, 16, ty + 4, kr[1])
        # Two rich marbled ribeye steaks per tray
        for sx in (6, 11):
            c.rect(sx, ty + 1, sx + 4, ty + 3, rd[2])
            c.hline(sx, sx + 3, ty + 1, rd[3])
            # White/pink marbling veins!
            c.set(sx + 1, ty + 1, kn[5])
            c.set(sx + 2, ty + 2, pk[5])
            c.set(sx + 3, ty + 1, pk[4])
            c.set(sx, ty + 2, pk[5])
        c.set(15, ty + 3, fl[4])  # parsley garnish

    # Col 2 (x=18..29): Layered Pork Belly (Samgyeopsal) & Loin Cuts
    for ty in (11, 16):
        c.rect(18, ty, 29, ty + 4, kr[1])
        # Layered pink/white pork belly strips
        for sy in range(ty + 1, ty + 4):
            col = pk[4] if (sy - ty) % 2 == 1 else wh[5]
            c.hline(19, 27, sy, col)
        c.hline(19, 27, ty + 2, rd[3])
        c.set(20, ty + 1, wh[6])
        c.set(25, ty + 1, wh[6])
        c.set(28, ty + 3, fl[4])

    # Col 3 (x=31..42): Plump Curved Linked Sausages
    for ty in (11, 16):
        c.rect(31, ty, 42, ty + 4, kr[1])
        # Curved sausage loop links
        for lx in (32, 37):
            c.hline(lx, lx + 3, ty + 1, ak[5])
            c.set(lx, ty + 2, br[3])
            c.set(lx + 3, ty + 2, br[3])
            c.hline(lx + 1, lx + 2, ty + 3, br[4])
            c.set(lx + 1, ty + 1, kn[5])  # glossy casing highlight
            c.set(lx + 3, ty + 3, br[1])

    # Subtle diagonal front-glass reflection pixels & price tags
    for gx, gy in [(7, 13), (8, 12), (9, 11), (23, 14), (24, 13), (25, 12), (38, 12), (39, 11)]:
        c.set(gx, gy, gl[6])
    for px in (7, 20, 33):
        c.rect(px, 20, px + 3, 21, yl[4])
        c.set(px + 1, 20, rd[3])

    # Front vertical stainless bumper + burgundy butcher base (y=22..29)
    c.hline(2, 45, 22, sl[5])
    c.hline(3, 44, 23, sl[3])
    c.rect(3, 24, 44, 27, mp[2])
    for px0, px1 in [(4, 16), (18, 29), (31, 43)]:
        c.frame(px0, 24, px1, 27, mp[1])
        c.hline(px0 + 1, px1 - 1, 24, mp[4])
        c.rect(px0 + 1, 25, px1 - 1, 26, mp[3])
    # Dark stainless kickplate
    c.rect(3, 28, 44, 29, sl[1])
    for vx in range(8, 40, 6):
        c.hline(vx, vx + 2, 28, sl[0])
    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c07-seafood-ice-bed (48x32, Class A)
# Sloped stainless supermarket fishmonger bed packed with crushed ice
# displaying silver mackerel, salmon fillets, and shrimp
# ---------------------------------------------------------------------------
def gen_seafood_ice_bed() -> Canvas:
    c = Canvas(48, 32)
    sl = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    gl = PAL["glass"]
    tl = PAL["tile"]
    bl = PAL["blue"]
    og = PAL["orange"]
    rd = PAL["red"]
    pk = PAL["pink"]
    kn = PAL["kinari"]
    yl = PAL["yellow"]
    fl = PAL["foliage"]
    ik = PAL["ink"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 30, sh)

    # Outer vertical stainless silhouette: x=2..45, y=3..29
    c.rect(2, 3, 45, 29, sl[1])

    # Top flat 3/4 stainless rear deck (y=3..8, 6px deep)
    c.hline(2, 45, 3, sl[3])
    c.rect(3, 4, 44, 7, sl[5])
    c.hline(3, 44, 4, sl[6])
    # Blue seafood sign plate & yellow lemon bowl on top deck
    c.rect(6, 3, 18, 6, bl[2])
    c.hline(7, 17, 4, bl[4])
    for sx in (8, 10, 12, 14, 16):
        c.set(sx, 4, wh[6])
    c.rect(34, 4, 40, 6, sl[3])
    c.hline(35, 39, 4, yl[4])
    c.set(36, 4, yl[5])
    c.set(38, 4, yl[5])
    # Specular front edge of top shelf + shadow
    c.hline(2, 45, 8, cw[5])
    c.hline(3, 44, 9, sl[2])

    # Stainless side rims enclosing the crushed-ice bed (y=10..20)
    c.vline(3, 10, 20, sl[4])
    c.vline(44, 10, 20, sl[3])

    # Crushed ice bed (sparkling white + coolwhite + icy cyan facets)
    c.rect(4, 10, 43, 19, cw[4])
    for iy in range(10, 20):
        for ix in range(4, 44):
            h = (ix * 7 + iy * 13) % 7
            if h == 0:
                c.set(ix, iy, wh[6])
            elif h == 1:
                c.set(ix, iy, gl[6])
            elif h == 2:
                c.set(ix, iy, gl[5])
            elif h == 3:
                c.set(ix, iy, cw[5])

    # Section dividers in ice
    c.vline(17, 10, 19, sl[3])
    c.vline(31, 10, 19, sl[3])

    # Left (x=5..16): 3 Whole Silver-Blue Mackerel Fish
    for fy in (11, 14, 17):
        # Subtle ice indentation shadow beneath fish
        c.hline(7, 15, fy + 1, gl[4])
        # Tail fin on left, head on right
        c.set(5, fy - 1, tl[2])
        c.set(5, fy + 1, tl[2])
        c.set(6, fy, tl[3])
        c.hline(7, 14, fy - 1, bl[2])      # blue dorsal back
        c.hline(7, 15, fy, cw[5])          # bright silver lateral line
        c.hline(8, 13, fy + 1, tl[5])      # belly
        for mx in (8, 10, 12):
            c.set(mx, fy - 1, tl[1])       # mackerel stripes
        c.set(14, fy, ik[0])               # crisp dark eye
        c.set(11, fy, wh[6])               # wet gleam

    # Center (x=19..29): 2 Thick Bright Coral-Orange Salmon Fillets
    for sy in (11, 15):
        c.hline(19, 29, sy + 3, gl[4])     # icy shadow under fillet
        c.rect(19, sy, 29, sy + 2, og[4])
        c.hline(19, 29, sy, og[5])
        c.hline(19, 29, sy + 2, rd[3])
        c.vline(29, sy, sy + 2, tl[2])     # silver skin edge
        # White fat marbling chevrons
        for mx in (21, 24, 27):
            c.set(mx, sy, kn[5])
            c.set(mx - 1, sy + 1, wh[6])
            c.set(mx, sy + 2, kn[4])
    c.set(20, 18, fl[4])
    c.set(21, 18, fl[5])

    # Right (x=33..42): Curled Pink-Orange Jumbo Shrimp & Lemon Slices
    shrimps = [(33, 11), (38, 11), (33, 15), (38, 15)]
    for sx, sy in shrimps:
        c.hline(sx, sx + 2, sy, og[4])
        c.set(sx + 1, sy, pk[5])
        c.set(sx + 3, sy + 1, og[3])
        c.set(sx + 2, sy + 2, pk[4])
        c.set(sx, sy + 2, rd[3])           # red tail fan
    c.rect(41, 17, 42, 18, yl[5])          # lemon wedge
    c.set(36, 18, fl[4])

    # Clear sneeze-guard lip + stainless drip rail (y=20..21)
    c.hline(4, 43, 20, gl[6])
    c.hline(2, 45, 21, sl[5])
    c.hline(3, 44, 22, sl[3])

    # Ocean-blue fishmonger front cabinet skirt (y=23..29)
    c.rect(3, 23, 44, 27, bl[2])
    for px0, px1 in [(4, 16), (18, 29), (31, 43)]:
        c.frame(px0, 23, px1, 27, bl[1])
        c.hline(px0 + 1, px1 - 1, 23, bl[4])
        c.rect(px0 + 1, 24, px1 - 1, 26, bl[3])
    # Stainless drain kickplate
    c.rect(3, 28, 44, 29, sl[2])
    c.hline(4, 43, 29, sl[1])
    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c07-seafood-live-tank (48x48, Class A)
# Commercial tiered blue-lit glass live-seafood aquarium tank bubbling
# with flounder, crabs, and shellfish
# ---------------------------------------------------------------------------
def gen_seafood_live_tank() -> Canvas:
    c = Canvas(48, 48)
    sl = PAL["steel"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    tl = PAL["teal"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    rd = PAL["red"]
    og = PAL["orange"]
    st = PAL["straw"]
    ea = PAL["earth"]
    sn = PAL["stone"]
    cr = PAL["cream"]
    kr = PAL["kuro"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 46, sh)

    # Outer strictly vertical commercial stainless frame: x=2..45, y=2..45
    c.rect(2, 2, 45, 45, sl[1])

    # --- UPPER TANK 3/4 TOP DECK (y=2..8, 7px deep water + filter rim) ---
    c.hline(2, 45, 2, sl[3])
    c.rect(3, 3, 44, 7, sl[4])
    # Open glowing blue water surface inside top rim
    c.rect(5, 4, 42, 7, gl[4])
    c.hline(5, 42, 4, gl[3])
    c.hline(6, 41, 6, gl[5])
    # Overhead PVC aeration pipe & filter box on top-left
    c.rect(6, 3, 15, 5, sl[5])
    c.hline(16, 40, 4, bl[3])
    for bx in (19, 27, 35):
        c.set(bx, 5, wh[6])
        c.set(bx + 1, 6, gl[6])
    # Crisp 1px front stainless rim of upper tank (y=8)
    c.hline(2, 45, 8, sl[6])
    c.hline(3, 44, 9, bl[4])  # blue LED aquarium light bar

    # --- UPPER GLASS CHAMBER (y=10..21): Flounder & Sea Bream ---
    c.rect(4, 10, 43, 21, gl[2])
    c.hline(4, 43, 10, gl[3])
    # Pebble/sand bottom substrate strip in upper tank
    c.hline(4, 43, 20, sn[2])
    for sx in range(5, 43, 4):
        c.set(sx, 20, st[3])
    c.hline(4, 43, 21, tl[1])  # tank bottom glass
    # Stainless side corner posts
    c.vline(3, 9, 36, sl[4])
    c.vline(44, 9, 36, sl[3])
    c.vline(23, 10, 21, gl[4])  # center glass divider

    # Bubble columns in upper tank
    for bx in (7, 20, 27, 40):
        for by in (11, 14, 17, 19):
            c.set(bx + (by % 2), by, gl[6] if by > 12 else wh[6])

    # Left bay: 2 Olive-brown Live Flounder (광어)
    for fx, fy in [(9, 13), (11, 18)]:
        c.hline(fx, fx + 6, fy, st[2])
        c.hline(fx + 1, fx + 5, fy - 1, st[3])
        c.hline(fx + 1, fx + 5, fy + 1, ea[1])
        c.set(fx + 2, fy, st[4])
        c.set(fx + 5, fy - 1, kr[0])  # eye
        c.set(fx - 1, fy, st[1])      # tail

    # Right bay: 2 Silver-Pink Sea Bream / Rockfish (도미/우럭)
    for fx, fy in [(29, 12), (33, 17)]:
        c.hline(fx, fx + 5, fy, cw[4])
        c.hline(fx + 1, fx + 4, fy - 1, tl[4])
        c.hline(fx + 1, fx + 4, fy + 1, cw[3])
        c.set(fx + 2, fy, wh[6])
        c.set(fx + 4, fy, kr[0])
        c.set(fx - 1, fy - 1, cw[3])
        c.set(fx - 1, fy + 1, cw[3])

    # --- MID-TIER 3/4 STEP LEDGE (y=22..24) ---
    c.hline(2, 45, 22, sl[5])
    c.hline(3, 44, 23, gl[5])
    c.hline(3, 44, 24, sl[6])

    # --- LOWER GLASS CHAMBER (y=25..36): Snow Crabs & Shellfish ---
    c.rect(4, 25, 43, 36, gl[1])
    c.hline(4, 43, 25, gl[3])
    c.vline(23, 25, 36, gl[4])

    # Rising bubbles
    for bx in (6, 19, 26, 41):
        for by in (26, 29, 32, 34):
            c.set(bx, by, gl[6])

    # Left bay (x=5..22): 2 Bright Red-Orange King/Snow Crabs
    for cx, cy in [(8, 28), (13, 33)]:
        c.rect(cx, cy, cx + 3, cy + 1, rd[3])
        c.hline(cx + 1, cx + 2, cy, og[4])
        # Claws & legs
        c.set(cx - 1, cy - 1, rd[4])
        c.set(cx + 4, cy - 1, rd[4])
        c.set(cx - 2, cy + 1, og[3])
        c.set(cx + 5, cy + 1, og[3])
        c.set(cx - 1, cy + 2, rd[2])
        c.set(cx + 4, cy + 2, rd[2])

    # Right bay (x=25..42): Blue mesh baskets of Abalone, Scallops & Clams
    for bx, by in [(25, 28), (34, 28), (25, 33), (34, 33)]:
        c.rect(bx, by, bx + 6, by + 2, bl[3])
        c.set(bx + 1, by, cr[4])
        c.set(bx + 2, by, cr[5])
        c.set(bx + 4, by, sn[5])
        c.set(bx + 5, by, cr[3])
        c.hline(bx + 1, bx + 5, by + 1, sn[3])

    # Diagonal glass specular glints
    for gx, gy in [(14, 11), (15, 10), (36, 26), (37, 25)]:
        c.set(gx, gy, wh[6])

    # --- HEAVY STAINLESS FILTRATION BASE CABINET (y=37..45) ---
    c.hline(2, 45, 37, sl[5])
    c.rect(3, 38, 44, 44, sl[3])
    # Left chiller louver door
    c.frame(4, 39, 20, 44, sl[2])
    for ly in (40, 42):
        c.hline(6, 18, ly, sl[1])
    # Center digital temp controller
    c.rect(22, 39, 26, 42, kr[1])
    c.hline(23, 25, 40, gl[6])
    c.set(23, 41, rd[4])
    # Right stainless access door
    c.frame(28, 39, 43, 44, sl[2])
    c.rect(29, 40, 42, 43, sl[4])
    c.vline(30, 41, 42, sl[2])  # door handle
    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c07-dairy-milk-cooler (48x48, Class A)
# Tall chilled supermarket dairy wall stocked with milk cartons,
# yogurt cups, cheese blocks, and brown egg cartons
# ---------------------------------------------------------------------------
def gen_dairy_milk_cooler() -> Canvas:
    c = Canvas(48, 48)
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    sl = PAL["steel"]
    bl = PAL["blue"]
    gr = PAL["green"]
    pk = PAL["pink"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    rd = PAL["red"]
    cr = PAL["cream"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    ea = PAL["earth"]
    gl = PAL["glass"]
    kr = PAL["kuro"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 46, sh)

    # Outer strictly vertical cabinet silhouette: x=2..45, y=2..45
    c.rect(2, 2, 45, 45, cw[0])

    # Top flat 3/4 insulated roof deck (y=2..8, 7px deep)
    c.hline(2, 45, 2, cw[2])
    c.rect(3, 3, 44, 7, cw[4])
    c.hline(3, 44, 3, cw[5])
    # Top refrigeration condenser unit & pipe conduit
    c.rect(8, 4, 24, 6, sl[3])
    c.hline(8, 24, 4, sl[5])
    for vx in range(10, 23, 3):
        c.vline(vx, 5, 6, sl[1])
    c.rect(29, 4, 39, 6, cw[3])
    # Front roof bevel (y=8) + Fresh Blue Dairy Fascia (y=9..11)
    c.hline(2, 45, 8, wh[6])
    c.rect(3, 9, 44, 11, bl[3])
    c.hline(3, 44, 9, bl[4])
    # White milk-drop & header lettering dots
    c.rect(15, 9, 16, 10, wh[6])
    for tx in range(19, 33, 2):
        c.set(tx, 10, wh[6])
    # Bright white LED strip (y=12)
    c.hline(5, 42, 12, wh[6])

    # Clean white vertical side walls (x=2..4 and x=43..45)
    c.rect(2, 8, 4, 45, cw[1])
    c.vline(3, 9, 44, cw[4])
    c.vline(4, 12, 37, cw[5])
    c.rect(43, 8, 45, 45, cw[1])
    c.vline(44, 9, 44, cw[3])
    c.vline(43, 12, 37, cw[4])

    # Chilled dark blue-navy open interior cavity (y=13..37)
    c.rect(5, 13, 42, 37, gl[0])

    # --- SHELF 1 (y=13..18): Gable-Top Milk Cartons & Banana Milk ---
    cartons = [
        (6, gr[4], gr[3]), (9, gr[4], gr[3]), (12, gr[4], gr[3]),
        (16, bl[4], bl[3]), (19, bl[4], bl[3]), (22, bl[4], bl[3]),
        (26, pk[4], pk[3]), (29, pk[4], pk[3]),
    ]
    for mx, top_c, band_c in cartons:
        c.hline(mx, mx + 1, 13, top_c)       # gable spout roof
        c.rect(mx, 14, mx + 1, 17, wh[6])    # white milk carton body
        c.hline(mx, mx + 1, 15, band_c)      # colored brand band
    # Iconic Korean round banana-milk bottles on right (x=33..41)
    for bx in (33, 36, 39):
        c.hline(bx, bx + 1, 14, gr[3])       # green foil cap
        c.rect(bx, 15, bx + 1, 17, yl[4])
        c.set(bx, 16, yl[5])
    c.hline(5, 42, 18, cw[4])

    # --- SHELF 2 (y=19..24): Yogurt Multipack Cups & Cream ---
    yogurt_groups = [
        (6, rd[4]), (10, rd[4]),
        (15, bl[4]), (19, bl[4]),
        (24, pk[4]), (28, pk[4]),
    ]
    for yx, lid_c in yogurt_groups:
        c.hline(yx, yx + 2, 20, lid_c)       # foil lid
        c.rect(yx, 21, yx + 2, 23, wh[5])    # white cup
        c.set(yx, 21, wh[6])
        c.set(yx + 1, 22, lid_c)             # fruit dot
    # Whipping cream & Greek yogurt tubs (x=33..41)
    for tx in (33, 38):
        c.rect(tx, 20, tx + 3, 23, cw[5])
        c.hline(tx, tx + 3, 20, bl[3])
        c.hline(tx + 1, tx + 2, 22, yl[4])
    c.hline(5, 42, 24, cw[4])

    # --- SHELF 3 (y=25..30): Cheese Blocks, Cheddar Slices & Butter ---
    # Golden cheese wheels/wedges (x=6..18)
    for cx in (6, 11, 16):
        c.rect(cx, 26, cx + 3, 29, yl[4])
        c.hline(cx, cx + 3, 26, yl[5])
        c.set(cx + 1, 28, og[3])             # Swiss cheese hole
        c.set(cx + 3, 27, og[3])
    # Sliced orange cheddar packs (x=21..29)
    for sx in (21, 26):
        c.rect(sx, 26, sx + 3, 29, og[4])
        c.hline(sx, sx + 3, 26, og[5])
        c.hline(sx + 1, sx + 2, 27, wh[6])
    # Gourmet butter bricks in gold/cream foil (x=32..41)
    for bx in (32, 37):
        c.rect(bx, 27, bx + 4, 29, cr[5])
        c.hline(bx, bx + 4, 27, yl[5])
        c.rect(bx + 1, 28, bx + 2, 28, rd[3])
    c.hline(5, 42, 30, cw[4])

    # --- SHELF 4 (y=31..37): Stacked Brown Egg Cartons (30-egg & 10-egg) ---
    for ex in (6, 18, 30):
        # 2 stacked pulp trays of brown eggs
        c.rect(ex, 32, ex + 10, 36, ea[2])
        for ey in (32, 34):
            for bx in range(ex + 1, ex + 10, 2):
                c.set(bx, ey, cd[5])         # brown egg crown
                c.set(bx + 1, ey, fw[3])
        # Crisp farm label sleeve across middle
        c.rect(ex + 3, 33, ex + 7, 35, wh[5])
        c.hline(ex + 4, ex + 6, 34, gr[3])
    c.hline(5, 42, 37, sl[4])

    # Price tags along shelf rails
    for sy in (18, 24, 30, 37):
        for px in (8, 20, 34):
            c.hline(px, px + 2, sy, yl[4])

    # Lower chilled cabinet base (y=38..45)
    c.hline(3, 44, 38, bl[4])
    c.hline(3, 44, 39, bl[2])
    c.rect(3, 40, 44, 41, cw[4])
    c.rect(4, 42, 43, 44, sl[1])
    for gx in (6, 19, 32):
        c.hline(gx, gx + 9, 43, kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c07-deli-rotisserie (32x32, Class A)
# Glowing hot-deli counter glass warmer stocked with golden whole
# roasted chickens in domed containers
# ---------------------------------------------------------------------------
def gen_deli_rotisserie() -> Canvas:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    mp = PAL["maple"]
    rd = PAL["red"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    fw = PAL["floorwood"]
    sl = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    rt = PAL["rooftile"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 29, 30, sh)

    # Outer strictly vertical hot-case silhouette: x=2..29, y=2..29
    c.rect(2, 2, 29, 29, kr[0])

    # Top flat 3/4 warmer hood deck (y=2..7, 6px deep)
    c.hline(2, 29, 2, kr[2])
    c.rect(3, 3, 28, 6, kr[3])
    c.hline(3, 28, 3, kr[4])
    # Top stainless heat-vent grille
    c.rect(8, 4, 23, 5, sl[3])
    for vx in range(10, 22, 3):
        c.set(vx, 4, kr[1])
    # Warm crimson header lip + bright steel edge (y=6..7)
    c.hline(3, 28, 6, mp[4])
    c.hline(2, 29, 7, sl[5])

    # Glowing amber heat-lamp strip (y=8)
    c.hline(4, 27, 8, yl[5])
    for lx in (7, 15, 23):
        c.set(lx, 8, wh[6])

    # Warm glowing glass chamber (y=9..21)
    c.rect(4, 9, 27, 21, mp[0])
    c.hline(4, 27, 9, rt[2])
    c.hline(4, 27, 15, sl[4])   # upper wire rack
    c.hline(4, 27, 21, sl[4])   # lower wire rack

    # Vertical dark steel corner posts
    c.vline(3, 8, 22, kr[3])
    c.vline(28, 8, 22, kr[2])

    # Helper: Plump golden whole roasted chicken in black tray + clear dome lid
    def draw_rotisserie_dome(dx: int, dy: int):
        # Clear plastic cloche dome outline / specular arc
        c.hline(dx + 2, dx + 6, dy, cw[4])
        c.set(dx + 2, dy, wh[6])
        c.set(dx + 3, dy, wh[6])
        c.set(dx + 1, dy + 1, cw[5])
        c.set(dx + 7, dy + 1, cw[3])
        c.set(dx, dy + 2, cw[4])
        c.set(dx + 8, dy + 2, cw[2])
        # Golden roasted whole chicken inside (breast + drumstick)
        c.rect(dx + 2, dy + 2, dx + 6, dy + 3, og[3])
        c.hline(dx + 2, dx + 5, dy + 1, og[4])
        c.set(dx + 3, dy + 1, yl[5])       # crispy golden glaze shine
        c.set(dx + 4, dy + 2, og[4])
        c.set(dx + 6, dy + 2, fw[4])       # roasted drumstick
        c.set(dx + 7, dy + 2, yl[4])       # wing/leg bone tip
        c.set(dx + 2, dy + 3, fw[2])
        c.set(dx + 6, dy + 3, fw[2])
        # Black deli base tray + red/yellow HOT sticker
        c.hline(dx, dx + 8, dy + 4, kr[1])
        c.set(dx + 4, dy + 4, rd[4])
        c.set(dx + 5, dy + 4, yl[4])

    # 2 chickens on upper shelf, 2 chickens on lower shelf
    draw_rotisserie_dome(5, 10)
    draw_rotisserie_dome(17, 10)
    draw_rotisserie_dome(5, 16)
    draw_rotisserie_dome(17, 16)

    # Heated deli base counter (y=22..29)
    c.hline(2, 29, 22, sl[5])
    c.rect(3, 23, 28, 27, kr[2])
    c.rect(4, 24, 20, 26, mp[3])
    c.hline(4, 20, 24, mp[4])
    # Glowing power switch & thermostat dial on right
    c.set(23, 25, rd[4])
    c.set(25, 25, yl[4])
    c.set(26, 25, sl[5])
    # Stainless kickplate (y=28..29)
    c.rect(3, 28, 28, 29, sl[2])
    c.hline(4, 27, 29, kr[1])
    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c07-produce-scale-hang (16x32, Class C)
# Supermarket produce weighing stand with hanging dial scale and clear
# plastic roll-bag dispenser
# ---------------------------------------------------------------------------
def gen_produce_scale_hang() -> Canvas:
    c = Canvas(16, 32)
    sl = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    gl = PAL["glass"]
    rd = PAL["red"]
    gr = PAL["green"]
    fl = PAL["foliage"]
    kr = PAL["kuro"]
    sh = PAL["asphalt"][0]

    # Ground contact shadow
    c.hline(4, 13, 29, sh)
    c.hline(5, 12, 30, sh)

    # Heavy 3/4 oval steel floor base plate (x=3..11, y=26..29)
    c.hline(5, 9, 26, sl[5])
    c.hline(3, 11, 27, sl[4])
    c.hline(3, 11, 28, sl[2])
    c.hline(4, 10, 29, kr[1])
    c.set(4, 27, sl[6])

    # Slender cylindrical vertical stand pole (x=8..9, y=3..27)
    c.vline(8, 3, 27, sl[5])
    c.vline(9, 3, 27, sl[2])

    # Top curved cantilever bracket arm (x=4..10, y=2..4)
    c.hline(4, 9, 2, sl[5])
    c.hline(4, 9, 3, sl[3])
    c.set(5, 4, sl[4])  # scale suspension hook

    # Hanging round analog dial scale (x=2..8, y=5..11 — circular silhouette)
    c.hline(3, 7, 5, sl[4])
    c.hline(3, 7, 11, sl[2])
    c.vline(2, 6, 10, sl[4])
    c.vline(8, 6, 10, sl[2])
    # Crisp white circular dial face
    c.rect(3, 6, 7, 10, wh[6])
    c.set(3, 6, sl[4])
    c.set(7, 6, sl[3])
    c.set(3, 10, sl[3])
    c.set(7, 10, sl[2])
    # Red pointer needle & dial ticks
    c.set(5, 8, rd[3])
    c.set(6, 7, rd[4])
    c.set(5, 6, cw[3])
    c.set(3, 8, cw[3])
    c.set(7, 8, cw[3])

    # Twin V-chains holding the stainless weighing pan (y=12..15)
    c.set(5, 12, sl[3])
    c.set(3, 13, sl[4])
    c.set(7, 13, sl[3])
    c.set(2, 14, sl[4])
    c.set(8, 14, sl[3])

    # Produce fruit inside pan (a bright red apple + green pear)
    c.rect(3, 14, 4, 15, rd[3])
    c.set(3, 14, rd[5])
    c.rect(5, 14, 6, 15, fl[5])

    # Elliptical 3/4 stainless weighing bowl/pan (x=1..8, y=15..18)
    c.hline(2, 7, 15, sl[6])
    c.hline(1, 8, 16, sl[4])
    c.hline(2, 7, 17, sl[3])
    c.hline(3, 6, 18, sl[1])

    # Side-mounted clear plastic roll-bag dispenser (x=9..14, y=12..22)
    c.hline(9, 13, 12, gr[3])          # green top hood/cutter bar
    c.hline(10, 13, 13, gr[4])
    # Horizontal translucent white roll of produce bags
    c.rect(10, 14, 14, 16, cw[5])
    c.hline(10, 14, 14, wh[6])
    c.set(14, 15, gr[2])               # roll spindle cap
    # Fluttering clear plastic bag hanging from roll (y=17..22)
    c.rect(11, 17, 13, 21, gl[6])
    c.vline(11, 17, 21, wh[6])
    c.set(12, 19, cw[4])
    c.hline(11, 13, 22, cw[5])
    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c07-rice-sack-pallet (48x32, Class A)
# Low blue retail pallet stacked high with plump 20kg cream-and-green
# Korean rice bags and price placard
# ---------------------------------------------------------------------------
def gen_rice_sack_pallet() -> Canvas:
    c = Canvas(48, 32)
    bl = PAL["blue"]
    nv = PAL["navy"]
    cr = PAL["cream"]
    kn = PAL["kinari"]
    sn = PAL["stone"]
    gr = PAL["green"]
    fl = PAL["foliage"]
    yl = PAL["yellow"]
    rd = PAL["red"]
    sl = PAL["steel"]
    kr = PAL["kuro"]
    wh = PAL["white"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 30, sh)

    # --- LOW BLUE INDUSTRIAL RETAIL PALLET (x=2..45, y=23..29) ---
    # 3/4 top rim of blue pallet peeking around sacks
    c.rect(2, 23, 45, 29, nv[1])
    c.hline(2, 45, 23, bl[4])
    c.hline(3, 44, 24, bl[5])
    # Front vertical pallet deck + 3 forklift openings
    c.rect(3, 25, 44, 29, bl[3])
    c.hline(3, 44, 25, bl[4])
    c.hline(3, 44, 29, bl[1])
    for fx0, fx1 in [(6, 13), (20, 27), (34, 41)]:
        c.rect(fx0, 26, fx1, 28, nv[0])
        c.hline(fx0, fx1, 28, bl[2])

    # --- 3 STACKED TIERS OF PLUMP 20kg KOREAN RICE SACKS (x=3..44, y=6..24) ---
    # Helper to draw one stack column of 3 plump 20kg sacks (x0..x1)
    def draw_sack_column(x0: int, x1: int):
        # Bottom sack belly (y=20..24)
        c.rect(x0, 20, x1, 24, cr[3])
        c.hline(x0 + 1, x1 - 1, 20, cr[5])
        c.hline(x0 + 1, x1 - 1, 21, cr[4])
        c.hline(x0 + 2, x1 - 2, 22, gr[3])  # green rice stripe
        c.set(x0, 24, sn[1])
        c.set(x1, 24, sn[1])
        c.hline(x0 + 1, x1 - 1, 24, cr[1])  # bottom crease

        # Middle sack belly (y=15..19)
        c.rect(x0, 15, x1, 19, cr[4])
        c.hline(x0 + 1, x1 - 1, 15, cr[5])
        c.hline(x0 + 2, x1 - 2, 17, gr[3])
        c.set(x1 - 2, 17, rd[3])            # red 20kg corner stamp
        c.hline(x0, x1, 19, cr[1])          # deep inter-sack shadow crease
        c.set(x0, 15, sn[2])
        c.set(x1, 18, sn[2])

        # Top sack full 3/4 pillow top face + front belly (y=6..14, 7px top!)
        c.rect(x0, 6, x1, 14, cr[2])
        # Crimped heat-sealed top & front edges + rounded pillow corners
        c.hline(x0 + 1, x1 - 1, 6, cr[4])
        c.rect(x0 + 1, 7, x1 - 1, 12, cr[5])
        c.hline(x0 + 2, x1 - 2, 7, cr[6])
        # Traditional Korean green & gold rice label graphic on 3/4 top face
        c.rect(x0 + 3, 8, x1 - 3, 11, gr[3])
        c.hline(x0 + 3, x1 - 3, 8, fl[5])
        mid_x = (x0 + x1) // 2
        c.rect(mid_x - 1, 9, mid_x + 1, 10, yl[4])  # golden rice sheaf emblem
        c.set(mid_x, 9, yl[5])
        c.set(x1 - 3, 10, rd[3])                    # red quality seal
        # Top sack front pillow roll (y=12..14)
        c.hline(x0 + 1, x1 - 1, 12, cr[6])
        c.hline(x0 + 1, x1 - 1, 13, cr[4])
        c.hline(x0, x1, 14, cr[1])
        # Pillowy side indentations between stacked layers
        c.vline(x0, 7, 23, cr[2])
        c.vline(x1, 7, 23, cr[1])
        for cy_crease in (14, 19):
            c.set(x0, cy_crease, sn[1])
            c.set(x1, cy_crease, sn[0])
        c.set(x0, 6, sn[2])
        c.set(x1, 6, sn[1])

    # 3 side-by-side sack columns across the pallet (strictly vertical outer x=3..44)
    draw_sack_column(3, 16)
    draw_sack_column(17, 30)
    draw_sack_column(31, 44)

    # Pop-up Korean supermarket yellow/red SALE price placard on back-right (x=33..43, y=1..8)
    c.vline(38, 6, 8, sl[4])
    c.rect(33, 1, 43, 6, kr[1])
    c.rect(34, 2, 42, 2, rd[3])
    c.rect(34, 3, 42, 5, yl[4])
    c.hline(34, 42, 3, yl[5])
    # Bold dark price digits ("20kg / SALE")
    c.set(35, 4, kr[1])
    c.set(36, 4, kr[1])
    c.set(38, 4, rd[3])
    c.set(40, 4, kr[1])
    c.set(41, 4, kr[1])
    c.set(36, 2, wh[6])
    c.set(39, 2, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c07-bakery-corner-mart (48x32, Class A)
# Warm supermarket bakery self-serve display filled with clear-packed
# morning rolls, muffins, and sliced loaves
# ---------------------------------------------------------------------------
def gen_bakery_corner_mart() -> Canvas:
    c = Canvas(48, 32)
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    cr = PAL["cream"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    rd = PAL["red"]
    bl = PAL["blue"]
    wh = PAL["white"]
    gl = PAL["glass"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    c.hline(3, 45, 30, sh)

    # Outer strictly vertical warm-oak bakery cabinet: x=2..45, y=2..29
    c.rect(2, 2, 45, 29, dw[1])

    # Top flat 3/4 honey-oak canopy deck (y=2..8, 7px deep)
    c.hline(2, 45, 2, wd[2])
    c.rect(3, 3, 44, 7, cd[4])
    c.hline(3, 44, 3, cd[5])
    c.hline(4, 43, 5, cd[3])
    # Wicker bread basket & wooden tong holder on top-left
    c.rect(6, 3, 14, 6, fw[3])
    c.hline(7, 13, 3, og[4])   # baguette tips in top basket
    c.set(9, 3, yl[5])
    c.rect(35, 3, 40, 6, dw[2])
    c.hline(36, 39, 4, cr[5])  # parchment sheets / tongs
    # Front bevel of top deck (y=8) + Espresso "BAKERY" header (y=9)
    c.hline(2, 45, 8, cd[6])
    c.hline(3, 44, 9, dw[2])
    for lx in range(17, 31, 2):
        c.set(lx, 9, cr[5])
    # Warm golden bakery LED strip (y=10)
    c.hline(4, 43, 10, yl[5])

    # Warm cedar vertical side pillars (x=2..3 and x=44..45)
    c.vline(3, 3, 28, cd[4])
    c.vline(44, 3, 28, cd[3])

    # Warm backlit interior (y=11..21)
    c.rect(4, 11, 43, 21, dw[2])

    # --- UPPER SHELF (y=11..16): Morning rolls, Muffins, Croissants ---
    # Left (x=5..16): Clear-packed golden morning dinner rolls (2 bags)
    for bx in (5, 11):
        c.rect(bx, 12, bx + 4, 15, og[3])
        c.set(bx + 1, 12, og[4])
        c.set(bx + 3, 12, og[4])
        c.set(bx + 1, 14, fw[4])
        c.set(bx + 3, 14, fw[4])
        c.set(bx, 12, wh[6])       # clear plastic bag crinkle glint
        c.set(bx + 4, 13, gl[6])
        c.set(bx + 2, 11, rd[4])   # red twist-tie

    # Center (x=18..29): Plump domed chocolate & golden muffins in paper liners
    muffins = [(18, dw[3], dw[4]), (22, og[3], og[4]), (26, dw[3], fw[3])]
    for mx, m_dark, m_top in muffins:
        c.hline(mx, mx + 2, 12, m_top)
        c.hline(mx, mx + 2, 13, m_dark)
        c.set(mx + 1, 12, yl[4] if m_top == og[4] else fw[4])
        c.hline(mx, mx + 2, 14, cr[5])  # white fluted paper cup
        c.hline(mx, mx + 2, 15, cr[3])

    # Right (x=31..42): Golden curved croissants
    for cx in (31, 36, 40):
        c.hline(cx, cx + 2, 13, og[4])
        c.set(cx + 1, 12, yl[4])
        c.set(cx, 14, fw[3])
        c.set(cx + 2, 14, fw[3])

    # Clear acrylic sneeze-door sheen & upper wood shelf lip (y=15..16)
    for gx in (9, 24, 38):
        c.hline(gx, gx + 2, 13, gl[6])
    c.hline(4, 43, 16, cd[5])

    # --- LOWER SHELF (y=17..22): Sliced Milk-Bread Loaves & Baguettes ---
    # Left & Center (x=5..28): 4 Squared Shokupan Sliced Loaves in clear bags
    for lx in (5, 11, 17, 23):
        c.rect(lx, 17, lx + 4, 21, fw[3])      # golden crust border
        c.rect(lx + 1, 18, lx + 3, 20, cr[5])  # soft cream-white bread crumb
        c.set(lx + 1, 18, cr[6])
        c.set(lx, 17, wh[6])                   # cellophane bag highlight
        c.set(lx + 2, 17, bl[4] if lx % 2 else rd[4])  # bag clip tag

    # Right (x=30..42): Golden mini-baguettes & sesame bagels
    for by in (18, 20):
        c.hline(30, 36, by, og[4])
        c.set(31, by, yl[5])
        c.set(33, by, yl[5])
        c.set(35, by, yl[5])
    for bx in (38, 41):
        c.rect(bx, 18, bx + 1, 20, cd[5])
        c.set(bx, 18, yl[4])

    # Lower shelf rail + cream price tags (y=22)
    c.hline(4, 43, 22, wd[3])
    for px in (7, 19, 32):
        c.hline(px, px + 2, 22, cr[5])

    # --- LOWER WARM-OAK CABINET DOORS (y=23..29) ---
    c.rect(3, 23, 44, 27, cd[3])
    c.hline(3, 44, 23, cd[4])
    for px0, px1 in [(4, 16), (18, 29), (31, 43)]:
        c.frame(px0, 24, px1, 27, wd[2])
        c.rect(px0 + 1, 25, px1 - 1, 26, cd[4])
        c.set(px1 - 2, 25, yl[4])  # brass pull knob
    c.rect(3, 28, 44, 29, dw[1])
    c.hline(4, 43, 28, dw[2])
    return c


GENERATORS = [
    ("mo2k-c07-produce-island-fr", "4x2 Class A", gen_produce_island_fr),
    ("mo2k-c07-produce-veg-chill", "3x3 Class A", gen_produce_veg_chill),
    ("mo2k-c07-butcher-case-meat", "3x2 Class A", gen_butcher_case_meat),
    ("mo2k-c07-seafood-ice-bed", "3x2 Class A", gen_seafood_ice_bed),
    ("mo2k-c07-seafood-live-tank", "3x3 Class A", gen_seafood_live_tank),
    ("mo2k-c07-dairy-milk-cooler", "3x3 Class A", gen_dairy_milk_cooler),
    ("mo2k-c07-deli-rotisserie", "2x2 Class A", gen_deli_rotisserie),
    ("mo2k-c07-produce-scale-hang", "1x2 Class C", gen_produce_scale_hang),
    ("mo2k-c07-rice-sack-pallet", "3x2 Class A", gen_rice_sack_pallet),
    ("mo2k-c07-bakery-corner-mart", "3x2 Class A", gen_bakery_corner_mart),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 4
    rows = 3
    cell_w = 290
    cell_h = 250
    pad = 20
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c07_b04 (Supermarket Fresh Produce / Butcher / Seafood / Bakery) 4x QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        # Card background (neutral mid-dark + subtle checkerboard stage)
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 8, cy0 + cell_h - 10],
            fill=(48, 50, 66, 255),
            outline=(86, 88, 108, 255),
        )

        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        stage_x = cx0 + (cell_w - up.width) // 2
        stage_y = cy0 + 26 + (192 - up.height) // 2

        # Checkerboard behind sprite to reveal binary alpha cleanly
        chk = 8
        for yy in range(0, up.height, chk):
            for xx in range(0, up.width, chk):
                shade = (64, 66, 82, 255) if ((xx // chk + yy // chk) % 2 == 0) else (56, 58, 74, 255)
                draw.rectangle(
                    [
                        stage_x + xx,
                        stage_y + yy,
                        min(stage_x + up.width - 1, stage_x + xx + chk - 1),
                        min(stage_y + up.height - 1, stage_y + yy + chk - 1),
                    ],
                    fill=shade,
                )

        sheet.alpha_composite(up, (stage_x, stage_y))

        short_id = item_id.replace("mo2k-c07-", "")
        draw.text(
            (cx0 + 12, cy0 + 10),
            f"{idx + 1}. {short_id}",
            fill=(252, 250, 244, 255),
            font=font,
        )
        draw.text(
            (cx0 + 12, cy0 + cell_h - 28),
            f"{meta} ({im.width}x{im.height}px)",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        cat = json.load(f)["batches"]["c07_b04"]["items"]
    expected = {it["id"]: (it["w"] * 16, it["h"] * 16) for it in cat}

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []

    for item_id, meta, fn in GENERATORS:
        canvas = fn()
        exp_w, exp_h = expected[item_id]
        assert (canvas.w, canvas.h) == (exp_w, exp_h), (
            f"Size mismatch for {item_id}: got {canvas.w}x{canvas.h}, expected {exp_w}x{exp_h}"
        )
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rendered.append((item_id, meta, canvas.im))
        print(f"[OK] {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
