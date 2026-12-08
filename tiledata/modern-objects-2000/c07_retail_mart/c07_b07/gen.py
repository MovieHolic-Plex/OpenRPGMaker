#!/usr/bin/env python3
"""
Blank-slate 1-Pass Carbon Medium pixel-art generator for Modern Objects 2,000:
Batch c07_b07 — 서점·음반·문구·굿즈·토이숍 10종 (Bookstore, Records, Stationery, Goods & Toys)

Strict compliance:
- 100% locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha only: 0 or 255 (av=0), zero pure black #000000 (0px)
- Form-Class A/B/C physical-depth 3/4 top-down orthographic perspective:
  * Class A: strictly vertical outer silhouettes, 5-8px+ parallel rectangular top deck,
    1px specular front edge, 1-2px eave shadow, front elevation, zero isometric side walls.
  * Class B: deep 5-7px lower body/counter top deck + physically slim 1-2px flat screen bezel.
  * Class C: open revolving wire/tubular chrome frame + depth-offset caster base + ground shadow.
- Warm top-left lighting, colored material outlines, rich retail merchandise variety.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black found in palette {name}")
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)


def draw_ground_shadow(c: Canvas, x0: int, x1: int, y_base: int, depth: int = 1) -> None:
    """Opaque bottom-right ground drop shadow under top-left light."""
    sh_dark = R["asphalt"][0]
    sh_mid = R["pavement"][0]
    for dy in range(depth):
        yy = y_base + 1 + dy
        col = sh_dark if dy == 0 else sh_mid
        c.hline(x0 + 2 + dy, min(c.w - 1, x1 + 2), yy, col)
    for rx in range(x1 + 1, min(c.w, x1 + 3)):
        c.set(rx, y_base, sh_dark)
        if y_base - 1 >= 0 and rx == x1 + 1:
            c.set(rx, y_base - 1, sh_mid)


# ---------------------------------------------------------------------------
# 1. mo2k-c07-bookstore-island (4x2 = 64x32, Class A)
# Generous warm-oak bookstore flat display table neatly tiled with colorful
# face-up hardcover bestsellers and POP signs
# ---------------------------------------------------------------------------
def gen_bookstore_island() -> Image.Image:
    c = Canvas(64, 32)
    x0, x1 = 2, 60
    y_top, y_bot = 4, 29

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    oak_out = R["wood"][1]
    oak_mid = R["cedar"][4]
    oak_lit = R["cedar"][5]
    oak_hi = R["cedar"][6]

    # Clean strictly vertical outer table silhouette + 14px deep top deck (y=4..17)
    c.box(x0, y_top, x1, 20, oak_mid, oak_out)
    c.hline(x0 + 1, x1 - 1, y_top + 1, oak_lit)
    c.vline(x0 + 1, y_top + 1, 17, oak_lit)
    # Subtle warm oak plank grain on table top
    for gx in (10, 25, 40, 52):
        c.hline(gx, gx + 4, 10, R["cedar"][3])
        c.hline(gx + 1, gx + 5, 16, R["cedar"][3])

    # Crisp 1px front lip bevel (y=18), 2px oak apron (y=19..20), 1px eave shadow (y=21)
    c.hline(x0 + 1, x1 - 1, 18, oak_hi)
    c.hline(x0 + 1, x1 - 1, 19, R["cedar"][3])
    c.hline(x0 + 1, x1 - 1, 20, R["wood"][3])
    c.hline(x0, x1, 21, oak_out)

    # Sturdy corner & center oak legs + recessed lower overstock book bay (y=22..29)
    for lx0, lx1 in ((2, 5), (30, 32), (57, 60)):
        c.box(lx0, 22, lx1, y_bot, R["cedar"][3], oak_out)
        c.vline(lx0 + 1, 22, y_bot - 1, R["cedar"][4])

    c.rect(6, 22, 29, 27, R["darkwood"][1])
    c.rect(33, 22, 56, 27, R["darkwood"][1])
    c.hline(6, 29, 28, R["cedar"][3])
    c.hline(33, 56, 28, R["cedar"][3])
    c.hline(6, 29, 29, oak_out)
    c.hline(33, 56, 29, oak_out)

    under_stacks = [
        (7, 13, R["navy"][3], R["red"][3]),
        (15, 21, R["teal"][3], R["yellow"][3]),
        (23, 28, R["maple"][3], R["blue"][3]),
        (34, 40, R["green"][3], R["orange"][3]),
        (42, 48, R["blue"][3], R["pink"][3]),
        (50, 55, R["red"][3], R["navy"][2]),
    ]
    for sx0, sx1, c_top, c_bot in under_stacks:
        c.hline(sx0, sx1, 23, c_top)
        c.hline(sx0, sx1, 24, R["cream"][5])
        c.hline(sx0, sx1, 25, c_bot)
        c.hline(sx0, sx1, 26, R["white"][5])
        c.hline(sx0, sx1, 27, R["wood"][2])

    # Face-up tiled hardcover bestsellers on top deck (2 rows x 6 stacks)
    row1_books = [
        ("red", 3, 5, "cream", True),
        ("navy", 3, 5, "yellow", False),
        ("teal", 3, 5, "white", True),
        ("yellow", 3, 5, "navy", False),
        ("pink", 3, 5, "white", True),
        ("blue", 3, 5, "cream", False),
    ]
    row2_books = [
        ("green", 3, 5, "yellow", False),
        ("cream", 4, 6, "red", True),
        ("orange", 3, 5, "white", False),
        ("maple", 3, 5, "cream", True),
        ("blue", 2, 4, "yellow", False),
        ("teal", 2, 4, "pink", True),
    ]

    xs = [5, 14, 23, 33, 42, 51]
    for idx, bx in enumerate(xs):
        # Back row (y=5..10)
        ramp_n, dark_i, hi_i, acc_n, tall_stack = row1_books[idx]
        by = 5
        c.rect(bx, by, bx + 6, by + 3, R[ramp_n][dark_i])
        c.hline(bx, bx + 6, by, R[ramp_n][hi_i])
        c.vline(bx, by, by + 4, R[ramp_n][max(0, dark_i - 1)])
        c.hline(bx + 2, bx + 5, by + 1, R[acc_n][5])
        c.rect(bx + 2, by + 2, bx + 4, by + 3, R[acc_n][4])
        # Visible white/cream page block thickness for realistic hardcover stack!
        c.hline(bx + 1, bx + 6, by + 4, R["cream"][5])
        if tall_stack:
            c.hline(bx, bx + 6, by + 5, R[ramp_n][dark_i])
            c.hline(bx + 1, bx + 6, by + 5, R["white"][6])
        else:
            c.hline(bx, bx + 6, by + 5, R["wood"][2])

        # Front row (y=11..16)
        ramp2, dark2, hi2, acc2, tall2 = row2_books[idx]
        by2 = 11
        c.rect(bx, by2, bx + 6, by2 + 4, R[ramp2][dark2])
        c.hline(bx, bx + 6, by2, R[ramp2][hi2])
        c.vline(bx, by2, by2 + 4, R[ramp2][max(0, dark2 - 1)])
        # Obi belly-band & cover motif
        c.hline(bx + 1, bx + 6, by2 + 3, R["white"][6])
        c.hline(bx + 2, bx + 5, by2 + 1, R[acc2][4])
        c.set(bx + 3, by2 + 2, R[acc2][5])
        c.hline(bx + 1, bx + 6, by2 + 5, R["white"][5])
        c.set(bx, by2 + 5, R[ramp2][max(0, dark2 - 1)])
        if tall2:
            c.set(bx + 6, by2 + 4, R["cream"][4])

    # Two standing POP bestseller signs cleanly mounted between book columns!
    # Left POP card ("BEST #1", x=18..25, y=1..5, brass post at x=21..22)
    c.box(18, 1, 25, 5, R["yellow"][4], R["orange"][1])
    c.hline(19, 24, 2, R["yellow"][5])
    c.hline(19, 21, 3, R["red"][3])
    c.set(23, 3, R["navy"][2])
    c.vline(21, 5, 7, R["steel"][3])
    c.hline(20, 22, 7, R["steel"][4])

    # Right POP card ("NEW", x=45..52, y=1..5, brass post at x=49)
    c.box(45, 1, 52, 5, R["white"][6], R["navy"][2])
    c.hline(46, 51, 2, R["red"][3])
    c.hline(46, 49, 3, R["navy"][3])
    c.vline(49, 5, 7, R["steel"][3])
    c.hline(48, 50, 7, R["steel"][4])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c07-bookstore-aisle (3x3 = 48x48, Class A)
# Tall dark-oak bookstore shelving packed tight with color-coded novels,
# essays, and glowing section header sign
# ---------------------------------------------------------------------------
def gen_bookstore_aisle() -> Image.Image:
    c = Canvas(48, 48)
    x0, x1 = 2, 44
    y_top, y_bot = 2, 45

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    dw_out = R["darkwood"][0]
    dw_shadow = R["darkwood"][1]
    dw_dark = R["darkwood"][2]
    dw_mid = R["darkwood"][3]
    dw_lit = R["darkwood"][4]
    dw_hi = R["darkwood"][5]
    oak_accent = R["wood"][4]

    c.box(x0, y_top, x1, y_bot, dw_mid, dw_out)

    # Class A Top Deck (y=2..7, 6px parallel rectangular dark-oak top surface)
    c.rect(x0 + 1, y_top + 1, x1 - 1, 6, dw_lit)
    c.hline(x0 + 1, x1 - 1, y_top + 1, dw_hi)
    c.hline(x0 + 3, x0 + 16, 4, dw_mid)
    c.hline(x0 + 22, x1 - 4, 5, dw_mid)
    c.hline(x0 + 1, x1 - 1, 7, oak_accent)
    c.hline(x0 + 1, x1 - 1, 8, dw_shadow)

    # Glowing backlit bookstore wayfinding header sign (y=9..12)
    # Left panel: crimson category badge + dark serif glyph "NOVEL"
    c.rect(x0 + 2, 9, 22, 12, R["cream"][5])
    c.hline(x0 + 2, 22, 9, R["yellow"][5])
    c.rect(5, 10, 7, 11, R["red"][3])  # section color code square
    for gx0, gx1 in ((9, 10), (12, 14), (16, 17), (19, 20)):
        c.hline(gx0, gx1, 10, R["darkwood"][1])
    c.set(9, 11, R["darkwood"][2])
    c.set(13, 11, R["darkwood"][2])
    c.set(19, 11, R["darkwood"][2])

    # Right panel: teal category badge + dark serif glyph "ESSAY"
    c.rect(24, 9, x1 - 2, 12, R["cream"][5])
    c.hline(24, x1 - 2, 9, R["yellow"][5])
    c.rect(26, 10, 28, 11, R["teal"][3])  # section color code square
    for gx0, gx1 in ((30, 31), (33, 35), (37, 38), (40, 41)):
        c.hline(gx0, gx1, 10, R["navy"][1])
    c.set(30, 11, R["navy"][2])
    c.set(34, 11, R["navy"][2])
    c.set(38, 11, R["navy"][2])

    c.hline(x0 + 1, x1 - 1, 13, dw_dark)
    c.vline(x0 + 1, 8, y_bot - 1, dw_lit)
    c.vline(x1 - 1, 8, y_bot - 1, dw_dark)

    shelf_ranges = [(14, 22), (24, 32), (34, 42)]
    for sy0, sy1 in shelf_ranges:
        c.rect(x0 + 2, sy0, 22, sy1, dw_shadow)
        c.rect(24, sy0, x1 - 2, sy1, dw_shadow)
        py = sy1 + 1
        c.hline(x0 + 1, x1 - 1, py, oak_accent)
        if py + 1 < y_bot:
            c.hline(x0 + 2, x1 - 2, py + 1, dw_out)
    c.vline(23, 9, 43, dw_mid)
    c.hline(x0 + 1, x1 - 1, 43, oak_accent)
    c.hline(x0 + 1, x1 - 1, 44, dw_dark)

    def draw_spine_bay(bx0: int, bx1: int, sy1: int, palette_plan: list[tuple[str, int, int, int]]) -> None:
        cur_x = bx0
        for ramp_name, w_sp, h_sp, shade in palette_plan:
            if cur_x + w_sp - 1 > bx1:
                break
            top_y = sy1 - h_sp + 1
            col_main = R[ramp_name][shade]
            col_hi = R[ramp_name][min(len(R[ramp_name]) - 1, shade + 1)]
            col_sh = R[ramp_name][max(0, shade - 1)]
            c.rect(cur_x, top_y, cur_x + w_sp - 1, sy1, col_main)
            c.vline(cur_x, top_y, sy1, col_hi)
            if w_sp >= 2:
                c.vline(cur_x + w_sp - 1, top_y, sy1, col_sh)
            c.hline(cur_x, cur_x + w_sp - 1, top_y + 1, R["cream"][5])
            if h_sp >= 7:
                c.set(cur_x, sy1 - 1, R["yellow"][4])
            cur_x += w_sp

    draw_spine_bay(4, 22, 22, [
        ("navy", 2, 8, 3), ("navy", 2, 8, 2), ("blue", 3, 7, 3), ("navy", 2, 8, 4),
        ("blue", 2, 8, 2), ("teal", 2, 7, 3), ("navy", 3, 8, 3), ("blue", 2, 7, 4),
    ])
    draw_spine_bay(25, 42, 22, [
        ("cream", 2, 7, 4), ("kinari", 3, 8, 3), ("cream", 2, 8, 5), ("midori", 2, 7, 4),
        ("green", 3, 8, 2), ("midori", 2, 8, 3), ("cream", 2, 7, 4), ("straw", 2, 8, 3),
    ])

    draw_spine_bay(4, 15, 32, [
        ("red", 2, 8, 2), ("maple", 3, 8, 3), ("red", 2, 7, 3),
        ("orange", 2, 8, 3), ("brick", 3, 7, 4),
    ])
    c.box(17, 25, 21, 32, R["cream"][5], R["maple"][2])
    c.hline(18, 20, 27, R["red"][3])
    c.rect(18, 29, 20, 30, R["yellow"][4])

    draw_spine_bay(25, 42, 32, [
        ("teal", 2, 8, 2), ("teal", 3, 7, 3), ("yellow", 2, 8, 3), ("yellow", 2, 7, 4),
        ("white", 2, 8, 4), ("blue", 3, 8, 3), ("teal", 2, 7, 4), ("navy", 2, 8, 3),
    ])

    draw_spine_bay(4, 22, 42, [
        ("cha", 3, 8, 4), ("darkwood", 2, 8, 5), ("aka", 3, 8, 4), ("yellow", 2, 7, 3),
        ("navy", 3, 8, 2), ("green", 2, 8, 3), ("cream", 2, 8, 4), ("red", 2, 8, 3),
    ])
    c.box(25, 35, 29, 42, R["teal"][4], R["teal"][1])
    c.hline(26, 28, 37, R["white"][6])
    c.hline(26, 28, 40, R["yellow"][4])
    draw_spine_bay(31, 42, 42, [
        ("pink", 2, 7, 3), ("aka", 2, 8, 3), ("cha", 3, 8, 5),
        ("straw", 2, 7, 4), ("navy", 3, 8, 3),
    ])

    # Staff-pick shelf-talker cards hanging over shelf lips
    c.rect(10, 23, 13, 24, R["yellow"][4])
    c.set(11, 23, R["red"][3])
    c.rect(34, 33, 37, 34, R["cream"][6])
    c.set(35, 33, R["teal"][3])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c07-record-shop-bins (3x2 = 48x32, Class A)
# Classic birch vinyl record-store flip-through browser bins packed with
# illustrated album covers and genre dividers
# ---------------------------------------------------------------------------
def gen_record_shop_bins() -> Image.Image:
    c = Canvas(48, 32)
    x0, x1 = 2, 44
    y_top, y_bot = 3, 29

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    b_out = R["wood"][1]
    b_dark = R["cedar"][2]
    b_mid = R["cedar"][4]
    b_lit = R["cedar"][5]
    b_hi = R["cream"][5]

    c.box(x0, y_top, x1, y_bot, b_mid, b_out)

    # Upper birch browser frame & dividers (13px-deep 3/4 flip-through LP bin top deck y=3..16)
    c.rect(x0 + 1, y_top + 1, x1 - 1, 5, b_lit)
    c.hline(x0 + 1, x1 - 1, y_top + 1, b_hi)
    c.rect(3, 4, 4, 16, b_lit)
    c.rect(22, 4, 24, 16, b_lit)
    c.vline(22, 4, 16, b_dark)
    c.vline(24, 4, 16, b_hi)
    c.rect(42, 4, 43, 16, b_mid)

    # Digging bin interiors
    c.rect(5, 5, 21, 15, R["darkwood"][1])
    c.rect(25, 5, 41, 15, R["darkwood"][1])

    # Back genre divider tabs sticking above bin top ("ROCK", "JAZZ")
    c.box(6, 1, 12, 4, R["yellow"][4], R["wood"][1])
    c.hline(7, 11, 2, R["red"][3])
    c.box(33, 1, 39, 4, R["white"][6], R["navy"][1])
    c.hline(34, 38, 2, R["blue"][3])

    # Layered flip-through LP jacket top edges inside Left well
    for ly, lcol in ((5, R["teal"][4]), (6, R["white"][5]), (7, R["orange"][4]), (8, R["pink"][4])):
        c.hline(6, 20, ly, lcol)
        c.set(6, ly, R["white"][6])
    # Mid genre divider tab ("CITY POP")
    c.rect(14, 5, 19, 7, R["cream"][6])
    c.hline(15, 18, 6, R["teal"][2])

    # Front-most 12" LP Album Cover in Left well + black vinyl disc peeking out to x=20
    c.rect(17, 9, 20, 14, R["kuro"][1])
    c.set(19, 10, R["steel"][5])
    c.set(18, 11, R["red"][3])
    c.box(6, 8, 17, 15, R["navy"][2], R["navy"][0])
    c.hline(7, 16, 9, R["pink"][3])
    c.hline(7, 16, 10, R["orange"][4])
    c.rect(10, 10, 13, 12, R["yellow"][4])
    c.hline(10, 13, 10, R["yellow"][5])
    c.hline(7, 16, 13, R["teal"][3])
    c.hline(7, 16, 14, R["navy"][1])

    # Layered flip-through LP jacket top edges + mid "SOUL" divider tab inside Right well
    for ry, rcol in ((5, R["red"][4]), (6, R["yellow"][4]), (7, R["cream"][5]), (8, R["green"][4])):
        c.hline(26, 40, ry, rcol)
        c.set(26, ry, R["white"][6])
    c.rect(27, 4, 32, 6, R["yellow"][5])
    c.hline(28, 31, 5, R["orange"][2])

    # Front-most 12" LP Album Cover in Right well (Blue-Note Jazz sleeve + price sticker)
    c.box(27, 8, 39, 15, R["blue"][3], R["blue"][0])
    c.hline(28, 38, 9, R["white"][6])
    c.rect(29, 10, 33, 14, R["teal"][4])
    c.rect(34, 11, 37, 14, R["orange"][3])
    c.rect(37, 9, 38, 10, R["yellow"][5])

    # Front birch retaining rail of upper bin (y=16..19) with brass-framed genre nameplates
    c.hline(x0 + 1, x1 - 1, 16, b_hi)
    c.hline(x0 + 1, x1 - 1, 17, b_lit)
    c.hline(x0 + 1, x1 - 1, 18, b_mid)
    c.hline(5, 9, 18, R["cedar"][3])
    c.hline(37, 41, 18, R["cedar"][3])
    c.box(10, 17, 17, 18, R["kuro"][1], R["yellow"][3])
    c.hline(11, 16, 17, R["yellow"][4])
    c.box(29, 17, 36, 18, R["kuro"][1], R["yellow"][3])
    c.hline(30, 35, 17, R["teal"][4])
    c.hline(x0 + 1, x1 - 1, 19, b_out)

    # Lower vinyl crate storage cubbies (3 cubbies packed with vertical 12" LP spines)
    cubbies = [(4, 15), (17, 29), (31, 42)]
    c.vline(16, 20, 28, b_lit)
    c.vline(30, 20, 28, b_lit)
    spine_cols = [
        R["red"][3], R["cream"][5], R["navy"][3], R["yellow"][4], R["teal"][3], R["kuro"][2],
        R["orange"][3], R["white"][6], R["blue"][3], R["green"][3], R["pink"][3], R["cha"][4],
    ]
    for ci, (cx0, cx1) in enumerate(cubbies):
        c.rect(cx0, 20, cx1, 27, R["darkwood"][0])
        for sx in range(cx0, cx1 + 1):
            sc = spine_cols[(sx + ci * 5) % len(spine_cols)]
            top_s = 21 if (sx % 4 != 0) else 22
            c.vline(sx, top_s, 27, sc)
            if sx % 3 == 0:
                c.set(sx, top_s + 1, R["white"][6])
        c.hline(cx0, cx1, 28, b_dark)

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c07-listening-station (2x2 = 32x32, Class B)
# Modern record-store listening kiosk with slim album display screen and
# two hanging studio headphones
# ---------------------------------------------------------------------------
def gen_listening_station() -> Image.Image:
    c = Canvas(32, 32)
    bx0, bx1 = 4, 26
    y_bot = 29

    draw_ground_shadow(c, bx0, bx1, y_bot, depth=1)

    # --- Upper Slim Album Display Screen (Class B: physically slim 1-2px bezel!) ---
    sx0, sx1 = 6, 24
    sy0, sy1 = 2, 12
    c.box(sx0, sy0, sx1, sy1, R["kuro"][1], R["kuro"][0])
    c.hline(sx0 + 1, sx1 - 1, sy0, R["steel"][4])  # 1px top aluminum rim
    c.vline(sx0, sy0 + 1, sy1 - 1, R["kuro"][2])

    # Screen active OLED player UI (x=7..23, y=4..11)
    c.rect(7, 4, 23, 11, R["navy"][0])
    # Mini glowing album cover square
    c.rect(8, 5, 13, 10, R["red"][3])
    c.rect(9, 6, 12, 8, R["yellow"][4])
    c.set(10, 7, R["white"][6])
    # Equalizer bars + progress track
    eq_heights = [3, 5, 4, 6, 3, 5, 2, 4]
    for i, eh in enumerate(eq_heights):
        ex = 15 + i
        for ey in range(9 - eh + 1, 10):
            c.set(ex, ey, R["teal"][5] if ey <= 6 else R["teal"][3])
    c.hline(15, 22, 10, R["steel"][2])
    c.hline(15, 19, 10, R["yellow"][4])

    # --- Two Studio Headphones cleanly hung on Left (x=1..5) & Right (x=25..29) Chrome Hooks ---
    # Left hook bar extending from screen side at y=5
    c.hline(3, 5, 5, R["steel"][5])
    # Continuous curved headband + plump padded studio earcup (orange ring)
    c.hline(2, 4, 4, R["kuro"][2])
    c.set(3, 4, R["kuro"][3])
    c.vline(1, 5, 9, R["kuro"][2])
    c.vline(4, 6, 8, R["kuro"][1])
    c.rect(1, 8, 4, 12, R["kuro"][2])  # outer earcup shell
    c.rect(2, 9, 3, 11, R["orange"][4])  # orange studio driver ring
    c.vline(4, 8, 12, R["kuro"][0])  # inner plush earpad cushion
    # Coiled cable looping cleanly into front jack on counter
    c.vline(2, 13, 14, R["kuro"][1])
    c.hline(3, 4, 15, R["kuro"][1])

    # Right hook bar extending from screen side at y=5
    c.hline(25, 27, 5, R["steel"][4])
    # Continuous curved headband + plump padded studio earcup (cyan/teal ring)
    c.hline(26, 28, 4, R["kuro"][2])
    c.set(27, 4, R["kuro"][3])
    c.vline(29, 5, 9, R["kuro"][2])
    c.vline(26, 6, 8, R["kuro"][1])
    c.rect(26, 8, 29, 12, R["kuro"][2])
    c.rect(27, 9, 28, 11, R["teal"][4])  # cyan studio driver ring
    c.vline(26, 8, 12, R["kuro"][0])  # inner plush earpad cushion
    c.vline(28, 13, 14, R["kuro"][1])
    c.hline(26, 27, 15, R["kuro"][1])

    # --- Lower Countertop Body (Class B: deep 6px 3/4 top deck y=13..18!) ---
    c.box(bx0, 13, bx1, y_bot, R["kuro"][2], R["kuro"][0])
    c.rect(bx0 + 1, 13, bx1 - 1, 17, R["cedar"][4])
    c.hline(bx0 + 1, bx1 - 1, 13, R["cedar"][3])
    c.hline(bx0 + 1, bx1 - 1, 14, R["cedar"][5])
    c.hline(bx0 + 1, bx1 - 1, 18, R["cream"][5])  # 1px bright front bevel

    # Elliptical 3/4 vinyl platter on left-center of deck (x=7..14, y=14..17) + silver tonearm
    c.hline(8, 13, 14, R["kuro"][1])
    c.rect(7, 15, 14, 16, R["kuro"][1])
    c.hline(8, 13, 17, R["kuro"][0])
    c.rect(10, 15, 11, 16, R["red"][3])  # spinning record center label
    c.set(8, 15, R["steel"][5])  # vinyl groove sheen
    c.vline(15, 14, 16, R["steel"][5])  # silver tonearm

    # Brushed aluminum DAC control plate with 2 rotary knobs (x=17..24, y=14..17)
    c.rect(17, 14, 24, 17, R["steel"][3])
    c.rect(18, 15, 19, 16, R["kuro"][1])
    c.set(18, 15, R["steel"][6])
    c.rect(21, 15, 22, 16, R["kuro"][1])
    c.set(21, 15, R["yellow"][4])

    # 1px under-counter eave shadow + acoustic wood-slat cabinet front (y=19..28)
    c.hline(bx0 + 1, bx1 - 1, 19, R["kuro"][0])
    c.rect(bx0 + 1, 20, bx1 - 1, 28, R["kuro"][1])
    for lx in range(bx0 + 2, bx1 - 1, 2):
        c.vline(lx, 21, 27, R["cedar"][3])
        c.set(lx, 21, R["cedar"][4])
    c.box(11, 22, 19, 25, R["navy"][1], R["kuro"][0])
    c.hline(13, 17, 23, R["teal"][4])
    c.set(12, 23, R["yellow"][4])
    c.hline(13, 16, 24, R["white"][5])
    c.hline(bx0 + 1, bx1 - 1, 28, R["steel"][2])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c07-stationery-penwall (3x3 = 48x48, Class A)
# Rainbow-sorted stationery store wall display packed with pastel fountain
# pens, markers, notebooks, and washi tape
# ---------------------------------------------------------------------------
def gen_stationery_penwall() -> Image.Image:
    c = Canvas(48, 48)
    x0, x1 = 2, 44
    y_top, y_bot = 2, 45

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    f_out = R["stone"][1]
    f_dark = R["cream"][2]
    f_mid = R["cream"][4]
    f_lit = R["cream"][5]
    f_hi = R["white"][6]

    c.box(x0, y_top, x1, y_bot, f_mid, f_out)

    # Class A Top Deck (y=2..7, 6px parallel rectangular top surface)
    c.rect(x0 + 1, y_top + 1, x1 - 1, 6, f_lit)
    c.hline(x0 + 1, x1 - 1, y_top + 1, f_hi)
    c.hline(x0 + 4, x1 - 4, 5, R["cream"][3])
    c.hline(x0 + 1, x1 - 1, 7, f_hi)
    c.hline(x0 + 1, x1 - 1, 8, R["stone"][2])

    # Pastel mint stationery header sign (y=9..12) with horizontal pencil icon + word glyphs
    c.rect(x0 + 2, 9, x1 - 2, 12, R["teal"][4])
    c.hline(x0 + 2, x1 - 2, 9, R["teal"][5])
    # Mini yellow pencil icon (x=6..11, y=10..11)
    c.rect(6, 10, 7, 11, R["pink"][4])  # eraser
    c.rect(8, 10, 10, 11, R["yellow"][4])  # barrel
    c.set(11, 10, R["cream"][5])  # tip
    # Word-grouped pixel lettering ("STATIONERY")
    for wx0, wx1 in ((15, 17), (19, 20), (22, 24), (27, 29), (31, 33), (35, 36), (38, 40)):
        c.hline(wx0, wx1, 10, R["white"][6])
    for dx in (15, 19, 23, 27, 32, 35, 39):
        c.set(dx, 11, R["white"][5])
    c.hline(x0 + 1, x1 - 1, 13, f_dark)

    c.vline(x0 + 1, 8, y_bot - 1, f_hi)
    c.vline(x1 - 1, 8, y_bot - 1, f_dark)

    # --- Tier 1 (y=14..22): Rainbow-Sorted Pen & Pastel Marker Acrylic Cubbies ---
    c.rect(4, 14, 42, 22, R["stone"][1])
    rainbow_ramps = ["red", "orange", "yellow", "green", "teal", "blue", "pink"]
    for idx, rname in enumerate(rainbow_ramps):
        if idx == 6:
            cx, w_slot = 39, 4
        else:
            cx, w_slot = 4 + idx * 6, 5
        if cx + w_slot <= 42:
            c.vline(cx + w_slot, 14, 22, R["glass"][5])
        for px_off in range(w_slot):
            px = cx + px_off
            top_p = 15 if (px_off % 2 == 0) else 16
            shade = 4 if (px_off % 2 == 0) else 3
            c.vline(px, top_p + 1, 21, R[rname][shade])
            c.set(px, top_p, R["white"][6] if px_off != 2 else R[rname][5])
        c.hline(cx, cx + w_slot - 1, 21, R["glass"][6])
        c.hline(cx, cx + w_slot - 1, 22, R[rname][4])

    c.hline(x0 + 1, x1 - 1, 23, f_hi)

    # --- Tier 2 (y=24..32): Washi Tape Spools (left) + Bright Velvet Fountain Pen & Ink Shelf (right) ---
    c.rect(4, 24, 22, 32, R["wood"][2])
    c.vline(23, 24, 32, f_lit)
    c.rect(24, 24, 42, 32, R["tile"][2])

    washi_colors = [
        ("pink", 4), ("yellow", 4), ("teal", 4), ("blue", 4), ("green", 4),
        ("orange", 4), ("cream", 5), ("red", 4), ("midori", 5), ("pink", 5),
    ]
    for row in range(2):
        wy = 25 + row * 4
        for col_i in range(5):
            wx = 5 + col_i * 3 + (1 if col_i >= 3 else 0)
            rn, sh = washi_colors[row * 5 + col_i]
            c.rect(wx, wy, wx + 2, wy + 2, R[rn][sh])
            c.set(wx + 1, wy + 1, R["wood"][3])
            c.set(wx, wy, R[rn][min(len(R[rn]) - 1, sh + 1)])

    # Right bay: Open cream presentation tray with 2 pastel/gold fountain pens + 3 jewel glass ink bottles
    c.box(25, 25, 34, 28, R["cream"][5], R["wood"][3])
    c.hline(26, 31, 26, R["teal"][3])  # mint fountain pen
    c.set(32, 26, R["yellow"][5])  # gold nib
    c.hline(26, 31, 27, R["pink"][3])  # rose fountain pen
    c.set(32, 27, R["yellow"][5])  # gold nib

    # 3 jewel-like bottled fountain pen inks (cobalt, crimson, emerald) with white labels & gold caps
    for bx, by, ink_r in ((36, 25, "blue"), (39, 25, "red"), (36, 29, "teal"), (39, 29, "orange")):
        c.rect(bx, by + 1, bx + 2, by + 2, R[ink_r][4])
        c.set(bx + 1, by + 1, R["white"][6])  # tiny label square
        c.set(bx + 1, by, R["yellow"][4])  # brass cap
    # Mini seal wax stamp set at x=26..33, y=30..31
    c.rect(26, 30, 29, 31, R["yellow"][4])
    c.rect(31, 30, 33, 31, R["red"][4])

    c.hline(x0 + 1, x1 - 1, 33, f_hi)

    # --- Tier 3 (y=34..43): Pastel Hardcover Notebooks & Sketchbooks with Elastic Bands ---
    c.rect(4, 34, 42, 43, R["stone"][1])
    notebooks = [
        (5, "pink", 4, "white"),
        (11, "yellow", 4, "navy"),
        (17, "teal", 4, "cream"),
        (23, "blue", 4, "white"),
        (29, "midori", 5, "yellow"),
        (35, "orange", 4, "white"),
    ]
    for nx, nramp, nsh, band_r in notebooks:
        c.rect(nx, 35, nx + 4, 42, R[nramp][nsh])
        c.vline(nx, 35, 42, R[nramp][max(0, nsh - 1)])
        c.hline(nx + 1, nx + 4, 35, R[nramp][min(len(R[nramp]) - 1, nsh + 1)])
        c.hline(nx + 1, nx + 3, 38, R[band_r][5])
        c.hline(nx + 1, nx + 3, 39, R["white"][6])
        c.vline(nx + 3, 35, 42, R[nramp][max(0, nsh - 2)])

    c.hline(x0 + 1, x1 - 1, 44, f_lit)

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c07-toy-shop-shelf (3x3 = 48x48, Class A)
# Bright toy-store shelf stocked with colorful building-block boxes,
# robot kits, and plush characters
# ---------------------------------------------------------------------------
def gen_toy_shop_shelf() -> Image.Image:
    c = Canvas(48, 48)
    x0, x1 = 2, 44
    y_top, y_bot = 2, 45

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    t_out = R["navy"][1]
    c.box(x0, y_top, x1, y_bot, R["white"][5], t_out)

    # Class A Top Deck (y=2..7, 6px parallel rectangular sunny-yellow top canopy)
    c.rect(x0 + 1, y_top + 1, x1 - 1, 6, R["yellow"][4])
    c.hline(x0 + 1, x1 - 1, y_top + 1, R["yellow"][5])
    c.hline(x0 + 3, x1 - 3, 5, R["yellow"][3])
    c.hline(x0 + 1, x1 - 1, 7, R["cream"][6])
    c.hline(x0 + 1, x1 - 1, 8, R["orange"][1])

    # Playful toy-store header banner (y=9..12): red fascia with colorful alphabet blocks
    c.rect(x0 + 2, 9, x1 - 2, 12, R["red"][3])
    c.hline(x0 + 2, x1 - 2, 9, R["red"][4])
    for bx, br in ((11, "yellow"), (17, "blue"), (23, "green"), (29, "teal"), (35, "yellow")):
        c.rect(bx, 10, bx + 3, 11, R[br][4])
        c.set(bx + 1, 10, R["white"][6])

    c.vline(x0 + 1, 8, y_bot - 1, R["white"][6])
    c.vline(x1 - 1, 8, y_bot - 1, R["coolwhite"][3])
    c.hline(x0 + 1, x1 - 1, 13, R["coolwhite"][4])

    # --- Top Shelf (y=14..22): Rounded Huggable Plush Characters! ---
    c.rect(4, 14, 42, 22, R["navy"][1])

    # 1) Plump Golden Teddy Bear plush (x=5..12, y=15..22) with rounded head & ears
    c.rect(6, 17, 11, 22, R["cedar"][4])
    c.hline(7, 10, 16, R["cedar"][5])  # rounded top of head
    c.rect(5, 15, 6, 16, R["cedar"][4])  # round ear L
    c.set(6, 15, R["cedar"][5])
    c.rect(11, 15, 12, 16, R["cedar"][4])  # round ear R
    c.set(11, 15, R["cedar"][5])
    c.rect(8, 18, 9, 19, R["cream"][5])  # cream snout
    c.set(7, 17, R["darkwood"][0])
    c.set(10, 17, R["darkwood"][0])
    c.set(6, 18, R["pink"][4])  # rosy cheek
    c.set(11, 18, R["pink"][4])
    c.hline(7, 10, 20, R["red"][3])  # red ribbon bow
    c.set(5, 21, R["cedar"][3])
    c.set(12, 21, R["cedar"][3])

    # 2) Pastel Pink Bunny plush (x=15..21, y=14..22)
    c.vline(16, 14, 16, R["pink"][4])
    c.vline(20, 14, 16, R["pink"][4])
    c.set(16, 15, R["pink"][5])
    c.set(20, 15, R["pink"][5])
    c.hline(17, 19, 16, R["pink"][5])  # rounded head crown
    c.rect(16, 17, 20, 22, R["pink"][4])
    c.set(17, 18, R["ink"][0])
    c.set(19, 18, R["ink"][0])
    c.set(16, 19, R["red"][4])  # blush
    c.set(20, 19, R["red"][4])
    c.rect(17, 20, 19, 21, R["white"][6])

    # 3) Mint-Green Dino plush (x=24..31, y=15..22)
    c.hline(26, 29, 15, R["green"][5])
    c.rect(25, 16, 30, 22, R["green"][4])
    c.set(24, 17, R["yellow"][4])
    c.set(24, 19, R["yellow"][4])
    c.set(24, 21, R["green"][3])  # tail
    c.set(26, 17, R["ink"][0])
    c.set(29, 17, R["ink"][0])
    c.rect(26, 19, 29, 21, R["yellow"][5])

    # 4) Round Sky-Blue Penguin plush (x=34..40, y=16..22)
    c.hline(35, 39, 16, R["blue"][5])  # rounded crown
    c.rect(34, 17, 40, 22, R["blue"][4])
    c.rect(35, 18, 39, 21, R["white"][6])
    c.set(35, 18, R["ink"][0])
    c.set(39, 18, R["ink"][0])
    c.set(37, 19, R["orange"][4])  # beak
    c.set(35, 22, R["orange"][4])  # webbed foot L
    c.set(39, 22, R["orange"][4])  # webbed foot R

    c.hline(x0 + 1, x1 - 1, 23, R["white"][6])
    for px in (8, 18, 28, 37):
        c.hline(px, px + 2, 23, R["yellow"][4])

    # --- Middle Shelf (y=24..33): Robot Model Kits & Posed Mecha Figures ---
    c.rect(4, 24, 42, 33, R["tile"][1])

    c.box(5, 25, 15, 33, R["navy"][2], R["navy"][0])
    c.hline(6, 14, 26, R["white"][6])
    c.rect(8, 28, 12, 31, R["white"][5])
    c.hline(7, 13, 28, R["yellow"][4])
    c.set(10, 28, R["red"][3])
    c.hline(9, 11, 29, R["green"][4])
    c.rect(6, 31, 7, 32, R["red"][3])
    c.rect(13, 31, 14, 32, R["blue"][4])

    c.hline(18, 22, 25, R["yellow"][4])
    c.rect(19, 26, 21, 27, R["white"][6])
    c.set(20, 27, R["teal"][4])
    c.rect(18, 28, 22, 30, R["blue"][3])
    c.hline(19, 21, 29, R["red"][3])
    c.vline(17, 28, 30, R["white"][5])
    c.vline(23, 28, 30, R["white"][5])
    c.vline(23, 29, 31, R["red"][4])
    c.vline(19, 31, 33, R["white"][5])
    c.vline(21, 31, 33, R["white"][5])

    c.set(28, 25, R["red"][4])
    c.rect(26, 26, 30, 28, R["teal"][4])
    c.set(27, 27, R["yellow"][5])
    c.set(29, 27, R["yellow"][5])
    c.rect(25, 29, 31, 32, R["teal"][3])
    c.rect(27, 30, 29, 31, R["orange"][4])
    c.set(26, 33, R["steel"][4])
    c.set(30, 33, R["steel"][4])

    c.box(33, 25, 41, 33, R["red"][3], R["red"][1])
    c.hline(34, 40, 26, R["yellow"][4])
    c.rect(35, 28, 39, 31, R["steel"][5])
    c.hline(36, 38, 29, R["yellow"][5])
    c.hline(34, 40, 32, R["navy"][2])

    c.hline(x0 + 1, x1 - 1, 34, R["white"][6])
    for px in (9, 20, 30, 38):
        c.hline(px, px + 2, 34, R["yellow"][4])

    # --- Bottom Shelf (y=35..43): Colorful Building-Block Set Boxes ---
    c.rect(4, 35, 42, 43, R["navy"][1])

    c.box(5, 36, 16, 43, R["yellow"][4], R["yellow"][1])
    c.rect(6, 37, 8, 38, R["red"][3])
    c.rect(10, 38, 14, 42, R["blue"][3])
    for sx in (10, 12, 14):
        c.set(sx, 37, R["red"][4])
    c.rect(6, 40, 8, 42, R["green"][4])
    c.set(7, 39, R["green"][5])  # brick stud!

    c.box(18, 36, 29, 43, R["blue"][3], R["navy"][1])
    c.rect(19, 37, 21, 38, R["red"][3])
    c.hline(22, 27, 39, R["white"][6])
    c.hline(23, 26, 38, R["teal"][4])
    c.hline(21, 28, 41, R["orange"][4])

    c.box(31, 36, 41, 43, R["red"][3], R["red"][0])
    c.rect(32, 37, 34, 38, R["yellow"][4])
    c.rect(35, 39, 39, 41, R["white"][6])
    c.set(36, 38, R["white"][6])  # brick stud
    c.set(38, 38, R["white"][6])
    c.hline(33, 39, 42, R["green"][4])

    c.hline(x0 + 1, x1 - 1, 44, R["yellow"][4])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c07-blindbox-display (2x2 = 32x32, Class A)
# Trendy pop-store display counter stacked with colorful mystery blind-box
# figurines and acrylic showcase topper
# ---------------------------------------------------------------------------
def gen_blindbox_display() -> Image.Image:
    c = Canvas(32, 32)
    x0, x1 = 2, 28
    y_bot = 29

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    # --- Upper Acrylic Showcase Vitrine Topper (x=4..26, y=2..11) ---
    # Class A 5px parallel top face on clear acrylic showcase (y=2..6)
    c.box(4, 2, 26, 11, R["glass"][2], R["teal"][1])
    c.rect(5, 3, 25, 5, R["glass"][5])
    c.hline(5, 25, 2, R["glass"][4])
    c.hline(6, 13, 4, R["white"][6])
    c.hline(5, 25, 6, R["white"][6])  # crisp 1px front acrylic top edge

    # Lit vitrine interior (x=5..25, y=7..10) with 3 designer art-toy chibi figures
    c.rect(5, 7, 25, 10, R["navy"][1])
    c.hline(5, 25, 11, R["yellow"][4])  # bright yellow showcase plinth base

    # Chibi Figure 1 (x=7..10): Pink cat-ear astronaut
    c.set(7, 7, R["pink"][5])
    c.set(10, 7, R["pink"][5])
    c.rect(7, 8, 10, 9, R["pink"][4])
    c.hline(8, 9, 9, R["cream"][6])
    c.hline(8, 9, 10, R["white"][6])

    # Chibi Figure 2 (x=14..17): Secret Golden-Crown Bear
    c.hline(14, 17, 7, R["yellow"][5])
    c.rect(14, 8, 17, 9, R["orange"][4])
    c.set(15, 9, R["ink"][0])
    c.set(17, 9, R["ink"][0])
    c.hline(14, 17, 10, R["red"][3])

    # Chibi Figure 3 (x=20..23): Mint-Teal Monster chibi
    c.set(21, 7, R["yellow"][4])
    c.rect(20, 8, 23, 9, R["teal"][5])
    c.set(21, 9, R["ink"][0])
    c.set(23, 9, R["ink"][0])
    c.hline(20, 23, 10, R["teal"][3])

    c.vline(5, 7, 10, R["glass"][6])
    c.vline(25, 7, 10, R["glass"][5])

    # --- Stepped Pop-Store Counter Deck + 2-Row Stacked Mystery Blind Boxes (y=12..29) ---
    c.box(x0, 12, x1, y_bot, R["yellow"][4], R["orange"][0])
    # Warm cream/yellow counter top deck & PDQ display tray well (y=12..19)
    c.rect(x0 + 1, 12, x1 - 1, 19, R["cream"][4])
    c.hline(x0 + 1, x1 - 1, 12, R["yellow"][5])
    c.rect(4, 13, 26, 19, R["stone"][1])  # recessed display tray cavity

    # Back row of blind-box 3/4 tops peeking at y=12..14!
    back_boxes = [(4, "teal"), (9, "pink"), (14, "orange"), (19, "yellow"), (23, "red")]
    for bx, br in back_boxes:
        w_b = 3 if bx == 23 else 4
        c.rect(bx, 12, bx + w_b - 1, 13, R[br][4])
        c.hline(bx, bx + w_b - 1, 14, R[br][2])

    # Front row of 5 colorful mystery blind-box cubes (y=14..19)
    blind_boxes = [
        (4, "pink"),
        (9, "yellow"),
        (14, "teal"),
        (19, "blue"),
        (23, "orange"),
    ]
    for idx, (bx, br) in enumerate(blind_boxes):
        w_b = 4 if idx < 4 else 4
        # 3/4 cube top lid (y=14..15)
        c.rect(bx, 14, bx + w_b - 1, 15, R[br][5])
        # Cube front face (y=16..19)
        c.rect(bx, 16, bx + w_b - 1, 19, R[br][3])
        c.vline(bx + w_b - 1, 15, 19, R[br][2])
        # Crisp white mystery '?' / face graphic on box front
        c.rect(bx + 1, 17, bx + 2, 18, R["white"][6])
        c.set(bx + 2, 18, R[br][4])

    # Crisp 1px counter front bevel (y=20) + 1px eave shadow (y=21)
    c.hline(x0 + 1, x1 - 1, 20, R["white"][6])
    c.hline(x0 + 1, x1 - 1, 21, R["orange"][1])

    # Trendy yellow & coral-red Pop-Store front cabinet graphic (y=22..28)
    c.rect(x0 + 1, 22, x1 - 1, 28, R["yellow"][4])
    c.hline(x0 + 1, x1 - 1, 22, R["yellow"][5])
    c.box(7, 23, 23, 26, R["red"][3], R["navy"][1])
    # Crisp "POP!" pixel letters
    for lx in (9, 10, 13, 14, 15, 17, 18, 21):
        c.set(lx, 24, R["white"][6])
    for lx in (9, 13, 15, 17, 21):
        c.set(lx, 25, R["yellow"][5])
    c.hline(x0 + 1, x1 - 1, 28, R["kuro"][2])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c07-comic-manga-rack (3x3 = 48x48, Class A)
# High-density comic-book & manga retail shelf bursting with numbered manga
# volumes and promotional standee
# ---------------------------------------------------------------------------
def gen_comic_manga_rack() -> Image.Image:
    c = Canvas(48, 48)
    x0, x1 = 2, 44
    y_top, y_bot = 2, 45

    draw_ground_shadow(c, x0, x1, y_bot, depth=1)

    m_out = R["kuro"][0]
    m_dark = R["kuro"][1]
    m_mid = R["kuro"][2]
    m_lit = R["kuro"][4]
    m_hi = R["kuro"][5]

    c.box(x0, y_top, x1, y_bot, m_mid, m_out)

    # Class A Top Deck (y=2..7, 6px parallel rectangular matte-steel top surface)
    c.rect(x0 + 1, y_top + 1, x1 - 1, 6, R["kuro"][3])
    c.hline(x0 + 1, x1 - 1, y_top + 1, m_lit)
    c.hline(x0 + 4, x1 - 4, 5, m_mid)
    c.hline(x0 + 1, x1 - 1, 7, m_hi)
    c.hline(x0 + 1, x1 - 1, 8, m_out)

    # Bold Comic-Shop Illuminated Lightbox Header Sign (y=9..12):
    # Glowing sunny yellow left banner with bold red speech-star + "MANGA" word blocks,
    # paired with crimson "NEW!" badge on right — distinct from book spines below!
    c.rect(x0 + 2, 9, 31, 12, R["yellow"][4])
    c.hline(x0 + 2, 31, 9, R["yellow"][5])
    # Red comic burst icon at x=5..8
    c.rect(5, 10, 8, 11, R["red"][3])
    c.set(6, 10, R["white"][6])
    # Bold horizontal comic title word blocks ("MANGA")
    for wx0, wx1 in ((11, 13), (15, 16), (18, 20), (22, 24), (26, 28)):
        c.hline(wx0, wx1, 10, R["kuro"][0])
        c.set(wx0, 11, R["red"][3])
    # Right crimson badge ("HOT")
    c.rect(32, 9, x1 - 2, 12, R["red"][3])
    c.hline(34, 40, 10, R["white"][6])
    c.hline(35, 39, 11, R["yellow"][5])

    c.vline(x0 + 1, 8, y_bot - 1, m_lit)
    c.vline(x1 - 1, 8, y_bot - 1, m_dark)
    c.hline(x0 + 1, x1 - 1, 13, m_lit)

    tiers = [(14, 19, 20), (21, 26, 27), (28, 34, 35), (36, 43, 44)]
    for ty0, ty1, py in tiers:
        c.rect(4, ty0, 42, ty1, m_out)
        c.hline(x0 + 1, x1 - 1, py, m_lit)

    def draw_manga_series(x_start: int, count: int, y0: int, y1: int, spine_col, num_col, mural_col) -> int:
        for i in range(count):
            sx = x_start + i * 2
            if sx + 1 > 42:
                return sx
            c.vline(sx, y0, y1, spine_col)
            c.vline(sx + 1, y0, y1, R["white"][4] if spine_col == R["white"][6] else spine_col)
            c.set(sx, y0 + 1, num_col)
            c.set(sx, y1 - 1 if i % 2 == 0 else y1 - 2, mural_col)
        return x_start + count * 2

    # Tier 1: White Jump run, Yellow run, Mint/Teal run
    nx = draw_manga_series(4, 7, 14, 19, R["white"][6], R["red"][3], R["orange"][4])
    c.vline(nx, 14, 19, m_out)
    nx = draw_manga_series(nx + 1, 6, 14, 19, R["yellow"][4], R["kuro"][1], R["red"][3])
    c.vline(nx, 14, 19, m_out)
    draw_manga_series(nx + 1, 6, 14, 19, R["teal"][5], R["navy"][2], R["pink"][3])

    # Tier 2: Pastel Pink shojo run, Orange shonen run, Navy dark-fantasy run
    nx = draw_manga_series(4, 6, 21, 26, R["pink"][5], R["red"][3], R["yellow"][4])
    c.vline(nx, 21, 26, m_out)
    nx = draw_manga_series(nx + 1, 7, 21, 26, R["orange"][4], R["white"][6], R["navy"][2])
    c.vline(nx, 21, 26, m_out)
    draw_manga_series(nx + 1, 6, 21, 26, R["navy"][3], R["yellow"][4], R["teal"][4])

    # Tier 3: Numbered white & green series
    nx = draw_manga_series(4, 7, 29, 34, R["white"][6], R["blue"][3], R["red"][3])
    c.vline(nx, 28, 34, m_out)
    draw_manga_series(nx + 1, 8, 29, 34, R["green"][4], R["yellow"][5], R["navy"][1])

    # Tier 4 (left-center): Face-out colorful weekly manga magazines & graphic novels
    comic_covers = [
        (5, "red", "yellow"),
        (11, "blue", "white"),
        (17, "yellow", "red"),
        (23, "teal", "pink"),
    ]
    for cx, cr1, cr2 in comic_covers:
        c.box(cx, 36, cx + 4, 43, R[cr1][3], R[cr1][1])
        c.hline(cx + 1, cx + 3, 37, R[cr2][5])
        c.rect(cx + 1, 39, cx + 3, 41, R["cream"][5])
        c.set(cx + 2, 40, R[cr2][4])

    # --- Contoured Die-Cut Anime Hero Promotional Standee (x=31..43, y=25..45)! ---
    # Instead of a plain rectangle, give it a true contoured die-cut white cardboard halo
    # following the spiky hair, flowing cape/shoulders, and floor stand base!
    # Head/hair die-cut contour (y=26..33, x=33..41)
    c.rect(34, 26, 40, 33, R["white"][6])
    c.vline(33, 28, 32, R["white"][6])
    c.vline(41, 28, 32, R["white"][6])
    # Torso/cape die-cut contour widening at shoulders/cape (y=34..42, x=32..42)
    c.rect(32, 34, 42, 42, R["white"][6])
    # Floor easel stand pedestal (y=43..45, x=33..42)
    c.box(33, 43, 42, 45, R["red"][3], R["navy"][1])
    c.hline(34, 41, 44, R["yellow"][5])

    # Spiky golden anime hero hair inside die-cut border
    c.set(34, 27, R["yellow"][5])
    c.set(37, 27, R["yellow"][5])
    c.set(40, 27, R["yellow"][5])
    c.hline(34, 40, 28, R["yellow"][4])
    c.hline(34, 40, 29, R["orange"][4])
    # Hero face (y=30..32)
    c.rect(35, 30, 39, 32, R["kinari"][4])
    c.set(36, 31, R["navy"][1])
    c.set(38, 31, R["navy"][1])
    # Red hero scarf + dynamic blue coat & cape (y=33..41)
    c.hline(34, 40, 33, R["red"][3])
    c.rect(33, 34, 41, 41, R["blue"][3])
    c.vline(33, 35, 41, R["red"][3])  # flowing red cape edge L
    c.vline(41, 35, 41, R["red"][3])  # flowing red cape edge R
    c.vline(37, 34, 40, R["white"][6])  # bright tunic stripe
    c.hline(35, 39, 37, R["yellow"][4])  # hero belt buckle

    # Starburst "VOL.1!" POP speech bubble overlapping standee shoulder (x=29..34, y=25..28)
    c.box(29, 25, 34, 28, R["yellow"][4], R["red"][3])
    c.hline(30, 33, 26, R["red"][3])
    c.set(31, 27, R["white"][6])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c07-book-search-pc (1x2 = 16x32, Class B)
# Compact standing bookstore book-finder terminal with slim monitor,
# keyboard, and receipt-location printer
# ---------------------------------------------------------------------------
def gen_book_search_pc() -> Image.Image:
    c = Canvas(16, 32)
    y_bot = 29

    draw_ground_shadow(c, 1, 13, y_bot, depth=1)

    # --- Upper Slim Monitor (Class B: physically slim 1px bezel, x=2..13, y=2..11) ---
    c.box(2, 2, 13, 11, R["kuro"][1], R["kuro"][0])
    c.hline(3, 12, 2, R["steel"][4])
    c.rect(3, 3, 12, 10, R["white"][5])
    c.hline(3, 12, 3, R["green"][3])  # emerald bookstore search header
    c.hline(4, 11, 4, R["white"][6])  # search bar
    c.set(11, 4, R["yellow"][4])
    c.rect(4, 6, 6, 9, R["blue"][3])  # book cover result
    c.set(5, 7, R["yellow"][4])
    c.hline(8, 11, 6, R["kuro"][2])
    c.hline(8, 10, 8, R["green"][3])
    c.hline(8, 11, 9, R["steel"][3])

    c.rect(6, 12, 9, 12, R["steel"][3])
    c.set(7, 12, R["steel"][5])

    # --- Class B Deep Desk Shelf (5px deep, y=13..17, x=1..14) ---
    c.box(1, 13, 14, 17, R["cedar"][4], R["wood"][1])
    c.rect(2, 13, 13, 16, R["cedar"][5])
    c.hline(2, 13, 17, R["cream"][5])

    # Mini dark keyboard (x=2..8, y=14..16)
    c.rect(2, 14, 8, 16, R["kuro"][1])
    for kx in (3, 5, 7):
        c.set(kx, 14, R["coolwhite"][4])
        c.set(kx, 15, R["coolwhite"][5])
    c.hline(4, 6, 16, R["coolwhite"][4])

    # Thermal location-slip receipt printer on right (x=10..13, y=14..16) + white call-slip!
    c.rect(10, 14, 13, 16, R["kuro"][2])
    c.hline(10, 13, 14, R["kuro"][3])
    c.set(12, 15, R["green"][4])  # printer ready LED
    c.rect(11, 12, 12, 14, R["white"][6])  # printed call-number slip sticking up
    c.set(11, 13, R["steel"][3])

    # --- Standing Podium Pedestal (x=2..13, y=18..29) ---
    c.hline(2, 13, 18, R["wood"][0])
    c.box(2, 19, 13, 27, R["cedar"][3], R["wood"][1])
    c.vline(3, 19, 27, R["cedar"][4])
    c.rect(4, 20, 11, 26, R["green"][2])
    c.hline(4, 11, 20, R["green"][3])
    # Crisp magnifying glass search icon on green bookstore pedestal
    c.hline(6, 7, 21, R["cream"][6])
    c.hline(6, 7, 24, R["cream"][5])
    c.vline(5, 22, 23, R["cream"][6])
    c.vline(8, 22, 23, R["cream"][5])
    c.set(9, 24, R["yellow"][4])
    c.set(10, 25, R["yellow"][5])

    c.box(1, 28, 14, y_bot, R["steel"][3], R["kuro"][0])
    c.hline(2, 13, 28, R["steel"][5])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c07-card-gift-rack (1x3 = 16x48, Class C)
# Tall 4-sided spinning retail greeting-card and sticker display tower
# bursting with illustrated cards
# ---------------------------------------------------------------------------
def gen_card_gift_rack() -> Image.Image:
    c = Canvas(16, 48)

    # --- Top Spinner Header Card ("CARDS", x=4..11, y=1..5) ---
    c.box(4, 1, 11, 5, R["yellow"][4], R["orange"][1])
    c.hline(5, 10, 2, R["yellow"][5])
    c.set(5, 3, R["red"][3])
    c.set(7, 3, R["navy"][2])
    c.set(9, 3, R["navy"][2])
    c.set(10, 3, R["red"][3])

    # Central chrome pole neck (x=7..8, y=6)
    c.set(7, 6, R["steel"][5])
    c.set(8, 6, R["steel"][2])

    # --- 3/4 Wire Spider Top Ring of 4-Sided Carousel (y=7..8, x=3..12) ---
    c.hline(4, 11, 7, R["steel"][4])
    c.set(3, 8, R["steel"][3])
    c.set(12, 8, R["steel"][3])
    c.hline(5, 10, 8, R["steel"][5])

    # --- 5 Tiers of Revolving Wire Pockets (y=9..38) ---
    card_tiers = [
        (9, ("pink", "red"), ("teal", "yellow"), "yellow", "blue"),
        (15, ("blue", "white"), ("yellow", "orange"), "red", "green"),
        (21, ("cream", "red"), ("green", "yellow"), "teal", "pink"),
        (27, ("orange", "white"), ("pink", "yellow"), "blue", "yellow"),
        (33, ("teal", "white"), ("red", "yellow"), "pink", "cream"),
    ]
    for ty, (fl_main, fl_acc), (fr_main, fr_acc), side_l, side_r in card_tiers:
        c.rect(4, ty, 11, ty + 4, R["kuro"][1])

        # Perpendicular left-side card edge sticking out (x=2..3)
        c.vline(2, ty + 1, ty + 4, R[side_l][3])
        c.vline(3, ty, ty + 4, R[side_l][4])
        c.set(2, ty + 4, R["steel"][4])

        # Perpendicular right-side card edge sticking out (x=12..13)
        c.vline(12, ty, ty + 4, R[side_r][3])
        c.vline(13, ty + 1, ty + 4, R[side_r][2])
        c.set(13, ty + 4, R["steel"][3])

        # Front-Left greeting card / sticker sheet (x=4..7)
        c.rect(4, ty, 7, ty + 3, R[fl_main][4])
        c.hline(4, 7, ty, R[fl_main][5])
        c.rect(5, ty + 1, 6, ty + 2, R[fl_acc][4])
        c.set(5, ty + 1, R["white"][6])

        c.vline(7, ty, ty + 4, R["steel"][3])

        # Front-Right greeting card / sticker sheet (x=8..11)
        c.rect(8, ty, 11, ty + 3, R[fr_main][4])
        c.hline(8, 11, ty, R[fr_main][5])
        c.rect(9, ty + 1, 10, ty + 2, R[fr_acc][4])
        c.set(10, ty + 2, R["white"][6])

        # Crisp 1px horizontal chrome wire pocket retainer bar (ty+4)
        c.hline(4, 11, ty + 4, R["steel"][5])
        c.set(4, ty + 4, R["steel"][6])
        c.set(11, ty + 4, R["steel"][3])

    # --- Class C Open Revolving X-Spider Chrome Caster Base (y=39..46) ---
    # Centered elliptical ground shadow underneath open legs
    c.hline(4, 12, 45, R["asphalt"][0])
    c.hline(5, 13, 46, R["asphalt"][0])

    # Central tubular chrome column (x=7..8, y=38..42)
    c.vline(7, 38, 42, R["steel"][5])
    c.vline(8, 38, 42, R["steel"][2])
    c.hline(6, 9, 41, R["steel"][4])  # spider hub collar

    # Depth-offset Back Spider Legs (higher & darker: radiating up-outward to y=41..42)
    c.set(5, 41, R["steel"][2])
    c.set(4, 41, R["steel"][2])
    c.set(4, 42, R["kuro"][1])  # back-left caster wheel
    c.set(10, 41, R["steel"][2])
    c.set(11, 41, R["steel"][2])
    c.set(11, 42, R["kuro"][1])  # back-right caster wheel

    # Depth-offset Front Spider Legs (lower & brighter: diagonal X-arms to y=44 + casters at y=45)
    c.set(6, 42, R["steel"][5])
    c.hline(4, 5, 43, R["steel"][5])
    c.set(3, 44, R["steel"][6])
    c.rect(2, 45, 3, 45, R["kuro"][2])  # front-left caster wheel

    c.set(9, 42, R["steel"][4])
    c.hline(10, 11, 43, R["steel"][4])
    c.set(12, 44, R["steel"][4])
    c.rect(12, 45, 13, 45, R["kuro"][1])  # front-right caster wheel

    return c.img


# ---------------------------------------------------------------------------
# Batch Manifest & 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c07-bookstore-island", "bookstore-island", 4, 2, "A", gen_bookstore_island),
    ("mo2k-c07-bookstore-aisle", "bookstore-aisle", 3, 3, "A", gen_bookstore_aisle),
    ("mo2k-c07-record-shop-bins", "record-shop-bins", 3, 2, "A", gen_record_shop_bins),
    ("mo2k-c07-listening-station", "listening-station", 2, 2, "B", gen_listening_station),
    ("mo2k-c07-stationery-penwall", "stationery-penwall", 3, 3, "A", gen_stationery_penwall),
    ("mo2k-c07-toy-shop-shelf", "toy-shop-shelf", 3, 3, "A", gen_toy_shop_shelf),
    ("mo2k-c07-blindbox-display", "blindbox-display", 2, 2, "A", gen_blindbox_display),
    ("mo2k-c07-comic-manga-rack", "comic-manga-rack", 3, 3, "A", gen_comic_manga_rack),
    ("mo2k-c07-book-search-pc", "book-search-pc", 1, 2, "B", gen_book_search_pc),
    ("mo2k-c07-card-gift-rack", "card-gift-rack", 1, 3, "C", gen_card_gift_rack),
]


def assert_locked_palette(sprite_id: str, img: Image.Image, exp_w: int, exp_h: int) -> None:
    if img.size != (exp_w, exp_h):
        raise AssertionError(f"{sprite_id}: expected {exp_w}x{exp_h}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                raise AssertionError(f"{sprite_id} ({x},{y}): non-binary alpha {a}")
            if (r, g, b) == (0, 0, 0):
                raise AssertionError(f"{sprite_id} ({x},{y}): pure black #000000 forbidden")
            if (r, g, b) not in ALLOWED_RGB:
                raise AssertionError(f"{sprite_id} ({x},{y}): off-palette RGB {(r, g, b)}")


def build_preview_4x(rendered: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    cols, rows = 5, 2
    card_w, card_h = 280, 276
    pad, gap = 20, 14
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * gap
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * gap + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2,000 - c07_b07 (Bookstore, Records, Stationery, Goods & Toys 10/10) @ 4x + 1x [fable-city]",
        fill=(232, 234, 240, 255),
        font=font,
    )

    for idx, (_full_id, short_name, tw, th, fclass, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * (card_w + gap)
        cy0 = header_h + row * (card_h + gap)
        cx1 = cx0 + card_w - 1
        cy1 = cy0 + card_h - 1

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(35, 38, 49, 255), outline=(66, 72, 90, 255))
        draw.text((cx0 + 10, cy0 + 10), f"{idx + 1}. {short_name}", fill=(240, 242, 248, 255), font=font)

        # 1x inset box at top-right of card
        ix1 = cx1 - 10
        ix0 = ix1 - im.width - 5
        iy0 = cy0 + 8
        iy1 = iy0 + im.height + 5
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(26, 28, 36, 255), outline=(74, 80, 98, 255))
        sheet.alpha_composite(im, (ix0 + 3, iy0 + 3))

        # 4x scaled sprite centered on subtle 16px (64px @ 4x) checkerboard grid
        im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        gx0 = cx0 + (card_w - im4.width) // 2
        gy0 = cy0 + 44 + (card_h - 74 - im4.height) // 2
        for ty in range(th):
            for tx in range(tw):
                cell_col = (43, 47, 60, 255) if (tx + ty) % 2 == 0 else (39, 43, 55, 255)
                bx0 = gx0 + tx * 64
                by0 = gy0 + ty * 64
                draw.rectangle([bx0, by0, bx0 + 63, by0 + 63], fill=cell_col)
        draw.rectangle(
            [gx0 - 1, gy0 - 1, gx0 + im4.width, gy0 + im4.height],
            outline=(56, 61, 76, 255),
        )
        sheet.alpha_composite(im4, (gx0, gy0))

        meta = f"{tw}x{th} ({im.width}x{im.height}px) [Class {fclass}]"
        draw.text((cx0 + 10, cy1 - 20), meta, fill=(162, 170, 188, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, int, int, str, Image.Image]] = []
    for full_id, short_name, tw, th, fclass, fn in ITEMS:
        im = fn()
        assert_locked_palette(full_id, im, tw * 16, th * 16)
        out_p = PIECES_DIR / f"{full_id}.png"
        im.save(out_p)
        rendered.append((full_id, short_name, tw, th, fclass, im))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({im.width}x{im.height}, Class {fclass})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
