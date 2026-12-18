#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W02 batch w02_b02.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b02
Title: 마법 과자점·사탕통·케이크장·버터맥주 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; Class C flat decal)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-sw-candy-jar (3x3 = 48x48, Class A)
# Mint-painted wooden sweetshop shelves packed with big glass jars of colorful
# magical beans and drops.
# ---------------------------------------------------------------------------
def _draw_apothecary_jar(
    c: Canvas,
    x0: int,
    y_bot: int,
    candies: list[tuple[int, int, int, int]],
    lid_gold: bool = True,
) -> None:
    """Draw a 7x9 glass candy jar sitting at y_bot with colored sweets & glass shine."""
    gls = R["glass"]
    wht = R["white"]
    yel = R["yellow"]
    # Jar body: x0..x0+6, y_bot-6..y_bot
    c.rect(x0 + 1, y_bot - 6, x0 + 5, y_bot, gls[2])
    c.vline(x0, y_bot - 5, y_bot - 1, gls[1])
    c.vline(x0 + 6, y_bot - 5, y_bot - 1, gls[1])
    c.hline(x0 + 1, x0 + 5, y_bot, gls[1])

    # Candy fill inside belly (x0+1..x0+5, y_bot-5..y_bot-1)
    for dy in range(5):
        y = y_bot - 1 - dy
        for dx in range(5):
            x = x0 + 1 + dx
            col = candies[(dx * 3 + dy * 5) % len(candies)]
            c.px(x, y, col)
    # Glass shoulder & neck (y_bot-7)
    c.hline(x0 + 1, x0 + 5, y_bot - 6, gls[4])
    c.hline(x0 + 2, x0 + 4, y_bot - 7, gls[3])
    # Lid (y_bot-8..y_bot-7)
    if lid_gold:
        c.hline(x0 + 1, x0 + 5, y_bot - 7, yel[2])
        c.hline(x0 + 2, x0 + 4, y_bot - 8, yel[4])
        c.px(x0 + 3, y_bot - 9, yel[5])
    else:
        c.hline(x0 + 1, x0 + 5, y_bot - 7, gls[5])
        c.px(x0 + 3, y_bot - 8, wht[6])

    # Top-left curved glass specular highlight & cream label
    c.vline(x0 + 1, y_bot - 5, y_bot - 3, wht[6])
    c.px(x0 + 2, y_bot - 5, gls[6])
    c.rect(x0 + 2, y_bot - 3, x0 + 4, y_bot - 2, R["cream"][5])
    c.px(x0 + 3, y_bot - 3, candies[0])


def make_candy_jar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    tel = R["teal"]
    mid = R["midori"]
    cre = R["cream"]
    pnk = R["pink"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    gls = R["glass"]
    wht = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(5, 45, 45, 46, asp[0])
    c.hline(6, 44, 47, asp[1])

    # Carved arched sweetshop pediment crown (y=1..5)
    c.hline(18, 29, 1, tel[0])
    c.hline(13, 34, 2, tel[0])
    c.hline(19, 28, 2, tel[4])
    c.hline(8, 39, 3, tel[0])
    c.hline(14, 33, 3, tel[4])
    c.hline(4, 43, 4, tel[0])
    c.hline(9, 38, 4, tel[3])
    # Gold & pink confectionery medallion on crown
    c.rect(22, 2, 25, 4, yel[3])
    c.rect(23, 3, 24, 3, pnk[4])
    c.px(22, 2, yel[5])
    # Turned brass corner finials at x=4 and x=43
    for fx in (4, 43):
        c.px(fx, 2, yel[5])
        c.px(fx, 3, yel[3])
        c.px(fx, 4, yel[1])

    # 3/4 Top Cornice Plane (y=5..10, 6px deep sunlit mint wooden top!)
    c.frame(2, 5, 45, 10, tel[0])
    c.rect(3, 6, 44, 9, tel[4])
    c.hline(3, 44, 6, tel[5])  # top-left lit edge
    c.hline(3, 44, 9, tel[3])
    c.hline(3, 44, 10, cre[5])  # cream & mint front cornice molding lip
    c.hline(3, 44, 11, tel[1])  # cornice overhang shadow

    # Decorative candy tins & gumball bell-jar resting on top cornice plane
    # Left pink-and-gold biscuit tin (x=8..13, y=3..8)
    c.frame(8, 4, 13, 8, pnk[0])
    c.rect(9, 5, 12, 7, pnk[3])
    c.hline(9, 12, 4, yel[4])
    c.px(10, 3, yel[5])
    c.px(9, 6, pnk[5])
    # Right glass gumball dome on top shelf (x=34..39, y=3..8)
    c.rect(35, 4, 38, 7, gls[3])
    c.hline(35, 38, 8, yel[3])
    c.px(35, 5, red[4])
    c.px(37, 6, yel[4])
    c.px(36, 5, grn[4])
    c.px(35, 4, wht[6])

    # Main cabinet outer frame (x=3..44, y=12..42)
    c.rect(3, 12, 44, 42, tel[0])
    # Left sunlit pilaster (x=4..5) & right shaded pilaster (x=42..43)
    c.rect(4, 12, 5, 41, tel[4])
    c.vline(4, 12, 41, tel[5])
    c.rect(42, 12, 43, 41, tel[2])
    c.vline(43, 12, 41, tel[1])

    # Wallpapered candy-stripe interior back panel across 3 shelf bays (x=6..41)
    for x in range(6, 42):
        stripe_hi = ((x - 6) // 2) % 2 == 0
        bg_col = cre[4] if stripe_hi else pnk[2]
        c.vline(x, 12, 41, bg_col)

    # Shelf 1 bay (y=12..20) + under-cornice interior shadow
    c.hline(6, 41, 12, mid[1])
    _draw_apothecary_jar(c, 7, 20, [red[3], red[4], pnk[4], red[5]], lid_gold=True)
    _draw_apothecary_jar(c, 16, 20, [yel[3], yel[4], org[4], yel[5]], lid_gold=False)
    _draw_apothecary_jar(c, 25, 20, [grn[2], grn[3], grn[4], wht[5]], lid_gold=True)
    _draw_apothecary_jar(c, 34, 20, [blu[2], blu[4], nav[4], blu[5]], lid_gold=False)

    # Shelf 1 wooden plank (y=21..22)
    c.hline(4, 43, 21, tel[5])
    c.hline(4, 43, 22, tel[2])
    for tx in (10, 19, 28, 37):
        c.hline(tx, tx + 1, 21, cre[6])  # tiny shelf price tags

    # Shelf 2 bay (y=23..31): 4 plump tilted penny-candy jars
    c.hline(6, 41, 23, mid[1])
    _draw_apothecary_jar(c, 7, 31, [red[4], yel[4], grn[4], blu[4], pnk[4]], lid_gold=False)
    _draw_apothecary_jar(c, 16, 31, [pnk[3], wht[6], pnk[4], cre[5]], lid_gold=True)
    _draw_apothecary_jar(c, 25, 31, [org[2], org[4], yel[4], org[5]], lid_gold=False)
    _draw_apothecary_jar(c, 34, 31, [cha[2], cha[4], yel[4], cha[5]], lid_gold=True)

    # Shelf 2 wooden plank (y=32..33)
    c.hline(4, 43, 32, tel[5])
    c.hline(4, 43, 33, tel[2])

    # Shelf 3 bay (y=34..41): 3 glass-front bulk sweet hopper drawers
    bins = [
        (6, 16, [pnk[3], pnk[4], pnk[5], wht[5]]),
        (18, 29, [tel[3], grn[4], grn[5], yel[4]]),
        (31, 41, [org[3], org[4], cre[5], cha[3]]),
    ]
    for bx0, bx1, bcols in bins:
        c.frame(bx0, 34, bx1, 41, tel[1])
        c.hline(bx0 + 1, bx1 - 1, 34, tel[4])
        # Glass hopper window
        c.frame(bx0 + 1, 35, bx1 - 1, 39, gls[2])
        for wy in range(36, 39):
            for wx in range(bx0 + 2, bx1 - 1):
                c.px(wx, wy, bcols[(wx + wy) % len(bcols)])
        c.px(bx0 + 2, 36, wht[6])
        c.px(bx0 + 3, 36, gls[6])
        # Lower mint drawer strip + brass pull knob
        c.hline(bx0 + 1, bx1 - 1, 40, tel[3])
        mx = (bx0 + bx1) // 2
        c.hline(mx - 1, mx + 1, 40, yel[4])
    c.vline(17, 34, 41, tel[3])
    c.vline(30, 34, 41, tel[3])

    # Scalloped bottom molding & 3 carved bracket feet (non-rectangular lower silhouette)
    c.hline(3, 44, 42, tel[3])
    c.hline(3, 44, 43, tel[0])
    for fx0, fx1 in [(3, 9), (20, 27), (38, 44)]:
        c.rect(fx0, 43, fx1, 45, tel[0])
        c.rect(fx0 + 1, 43, fx1 - 1, 44, tel[3])
        c.px(fx0 + 1, 43, tel[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-sw-cake-case (3x2 = 48x32, Class A)
# Pastel mint and brass glass pastry showcase filled with cauldron cakes and
# frosted cupcakes.
# ---------------------------------------------------------------------------
def make_cake_case() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tel = R["teal"]
    cre = R["cream"]
    pnk = R["pink"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    blu = R["blue"]
    cha = R["cha"]
    kuro = R["kuro"]
    gls = R["glass"]
    wht = R["white"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(4, 29, 45, 30, asp[0])
    c.hline(6, 44, 31, asp[1])

    # Curved upper glass & brass showcase silhouette:
    # tapers at y=4..6 for curved Victorian patisserie glass shoulders
    c.hline(5, 42, 4, yel[1])
    c.hline(3, 44, 5, yel[1])
    c.rect(2, 6, 45, 27, tel[0])

    # 3/4 Top Glass Plane (y=4..11, 8px deep!) framed in gleaming brass
    c.hline(5, 42, 5, yel[4])
    c.rect(4, 6, 43, 10, gls[4])
    c.hline(4, 43, 6, gls[5])
    c.vline(3, 6, 10, yel[4])
    c.vline(44, 6, 10, yel[2])
    c.hline(3, 44, 11, yel[5])  # bright front brass top rail
    # Diagonal specular white glass reflections across top glass
    for sx in (8, 16, 33, 39):
        c.line(sx, 9, sx + 3, 6, gls[6])
    c.line(10, 9, 12, 7, wht[6])
    c.line(35, 9, 37, 7, wht[6])

    # Featured glass cloche cake-stand sitting on top center (x=19..28, y=1..8)
    # breaks the upper silhouette!
    c.hline(20, 27, 8, pnk[3])  # pink lace doily
    c.hline(19, 28, 7, wht[5])  # porcelain cake stand rim
    c.rect(22, 8, 25, 9, wht[3])  # pedestal foot
    # Glass dome & mini pink-frosted golden cake inside
    c.hline(21, 26, 2, gls[3])
    c.px(23, 1, wht[6])
    c.px(24, 1, gls[5])
    c.rect(20, 3, 27, 6, gls[4])
    c.rect(22, 4, 25, 6, org[4])  # sponge
    c.hline(22, 25, 4, pnk[5])    # pink icing
    c.px(23, 3, red[4])           # cherry on top!
    c.vline(21, 3, 5, wht[6])     # cloche glint

    # Front Glass Display Interior (x=3..44, y=12..22)
    c.rect(3, 12, 44, 22, gls[0])
    c.vline(2, 6, 22, yel[2])
    c.vline(3, 12, 22, yel[4])   # left brass mullion
    c.vline(23, 12, 22, yel[3])  # center brass mullion
    c.vline(44, 12, 22, yel[3])  # right brass mullion
    c.vline(45, 6, 22, yel[1])

    # Upper interior glass shelf line (y=16)
    c.hline(4, 22, 16, gls[5])
    c.hline(24, 43, 16, gls[5])

    # Shelf 1 Left: 3 Iconic Cauldron Cakes (x=5..21, y=12..15)
    cauldrons = [
        (6, pnk[4], pnk[5]),
        (11, cre[5], wht[6]),
        (16, tel[4], tel[5]),
    ]
    for cx, f_mid, f_hi in cauldrons:
        # Dark chocolate mini cauldron body with rim ears
        c.rect(cx, 14, cx + 3, 15, cha[2])
        c.px(cx - 1, 14, kuro[3])
        c.px(cx + 4, 14, kuro[2])
        c.px(cx + 1, 15, cha[4])
        # Fluffy frosting bubbling out top
        c.hline(cx, cx + 3, 13, f_mid)
        c.hline(cx + 1, cx + 2, 12, f_hi)

    # Shelf 1 Right: 4 Pastel Frosted Cupcakes (x=25..42, y=12..15)
    cupcakes = [
        (25, pnk[4], red[4]),
        (30, yel[4], org[4]),
        (35, blu[4], wht[6]),
        (39, tel[4], pnk[4]),
    ]
    for ux, ice_col, top_col in cupcakes:
        c.rect(ux, 14, ux + 2, 15, cre[4])  # fluted liner
        c.px(ux + 1, 15, cre[2])
        c.hline(ux, ux + 2, 13, ice_col)    # frosting swirl
        c.px(ux + 1, 12, top_col)           # cherry / pearl topper

    # Lower Marble Display Deck (y=22) + Pies, Pasties & Tarts (y=18..21)
    c.hline(4, 43, 22, cre[5])
    # Glazed berry lattice pie (x=5..12)
    c.hline(5, 12, 21, wht[5])
    c.rect(6, 19, 11, 20, org[4])
    c.hline(7, 10, 18, red[3])
    c.px(8, 19, red[4])
    c.px(10, 19, red[4])
    # Golden pumpkin pasties (x=14..21)
    c.hline(14, 21, 21, wht[5])
    c.rect(15, 19, 17, 20, org[4])
    c.px(16, 18, org[5])
    c.rect(18, 19, 20, 20, org[3])
    c.px(19, 18, org[5])
    # Layered chocolate & mint gateau (x=25..32)
    c.hline(25, 32, 21, wht[5])
    c.rect(26, 18, 31, 20, cha[3])
    c.hline(26, 31, 19, tel[4])
    c.hline(26, 31, 18, pnk[4])
    # Cream puffs & strawberry tarts (x=34..42)
    c.hline(34, 42, 21, wht[5])
    for tx, tc in [(35, pnk[4]), (38, yel[4]), (40, red[4])]:
        c.rect(tx, 19, tx + 1, 20, cre[4])
        c.px(tx, 18, tc)

    # Front glass subtle diagonal reflection glints
    c.line(5, 20, 8, 17, gls[5])
    c.px(7, 18, wht[6])
    c.line(40, 20, 42, 18, gls[5])

    # Lower Pastel-Mint & Brass Wainscot Base (y=23..27)
    c.hline(2, 45, 23, yel[3])
    c.px(3, 23, yel[5])
    c.rect(3, 24, 44, 27, tel[3])
    c.hline(3, 44, 24, tel[4])
    c.hline(3, 44, 27, tel[1])
    for px0, px1 in [(5, 14), (19, 28), (33, 42)]:
        c.frame(px0, 25, px1, 26, tel[2])
        c.hline(px0 + 1, px1 - 1, 25, cre[4])
        c.px(px0, 25, yel[4])
        c.px(px1, 25, yel[3])

    # Carved bun feet (y=28..29)
    for fx0, fx1 in [(4, 8), (22, 25), (39, 43)]:
        c.rect(fx0, 28, fx1, 29, tel[0])
        c.hline(fx0 + 1, fx1 - 1, 28, yel[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-sw-choco-frog (2x2 = 32x32, Class A)
# Stepped wooden retail stand stacked with royal-blue and gold pentagonal
# chocolate frog boxes.
# ---------------------------------------------------------------------------
def _draw_frog_pentagon_box(c: Canvas, cx: int, ty: int) -> None:
    """Draw a 7x7 3/4 royal-blue & gold pentagonal Chocolate Frog box."""
    blu = R["blue"]
    nav = R["navy"]
    yel = R["yellow"]
    # Pentagon top face (y = ty .. ty+4)
    # Row 0: apex
    c.hline(cx - 1, cx + 1, ty, blu[0])
    c.px(cx, ty, yel[4])
    # Row 1: upper sloped shoulders
    c.hline(cx - 2, cx + 2, ty + 1, yel[4])
    c.px(cx - 3, ty + 1, blu[0])
    c.px(cx + 3, ty + 1, blu[0])
    c.px(cx, ty + 1, blu[4])
    # Row 2: widest pentagon corners
    c.hline(cx - 3, cx + 3, ty + 2, blu[3])
    c.px(cx - 3, ty + 2, yel[4])
    c.px(cx + 3, ty + 2, yel[3])
    c.px(cx, ty + 2, yel[5])  # central golden star/frog crest!
    # Row 3: inward taper
    c.hline(cx - 3, cx + 3, ty + 3, blu[0])
    c.hline(cx - 2, cx + 2, ty + 3, blu[2])
    c.px(cx - 2, ty + 3, yel[4])
    c.px(cx + 2, ty + 3, yel[3])
    # Row 4: front gold pentagon base edge
    c.hline(cx - 2, cx + 2, ty + 4, yel[4])
    c.px(cx - 3, ty + 4, nav[0])
    c.px(cx + 3, ty + 4, nav[0])
    # Rows 5..6: 3/4 front box side wall
    c.hline(cx - 2, cx + 2, ty + 5, blu[1])
    c.px(cx - 2, ty + 5, yel[2])
    c.px(cx + 2, ty + 5, yel[2])
    c.hline(cx - 2, cx + 2, ty + 6, nav[0])


def make_choco_frog() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    blu = R["blue"]
    nav = R["navy"]
    yel = R["yellow"]
    cha = R["cha"]
    cre = R["cream"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, asp[0])
    c.hline(5, 28, 31, asp[1])

    # Ornate pentagonal royal-blue & gold display header crest (x=9..22, y=1..6)
    c.hline(14, 17, 1, yel[3])
    c.hline(11, 20, 2, yel[4])
    c.rect(10, 3, 21, 5, blu[2])
    c.vline(9, 3, 5, yel[3])
    c.vline(22, 3, 5, yel[2])
    # Tiny golden leaping frog emblem on crest
    c.hline(15, 16, 3, yel[5])
    c.hline(14, 17, 4, yel[4])

    # Stepped wooden stand side-cheeks & shelves (x=2..29, y=6..27)
    # Tier 1 back shelf (y=6..12)
    c.rect(3, 6, 28, 12, wod[0])
    c.rect(4, 7, 27, 11, ced[3])
    c.vline(3, 6, 27, wod[0])
    c.vline(28, 6, 27, wod[0])
    # Tier 2 middle step widening/stepping forward (y=12..18)
    c.rect(2, 12, 29, 27, wod[0])
    c.rect(3, 12, 28, 18, ced[3])
    c.vline(3, 12, 26, ced[5])   # sunlit left wooden cheek
    c.vline(28, 12, 26, wod[2])  # shaded right wooden cheek
    # Tier 3 front display deck (y=18..24)
    c.rect(4, 18, 27, 23, ced[4])
    c.hline(4, 27, 18, wod[1])

    # Stack 3 pentagonal boxes on Top Step (ty=5)
    for cx in (8, 16, 23):
        _draw_frog_pentagon_box(c, cx, 5)

    # Stack 3 pentagonal boxes on Middle Step (ty=11)
    for cx in (7, 15, 23):
        _draw_frog_pentagon_box(c, cx, 11)

    # Front Step (ty=17): 2 closed boxes on left/center + 1 OPEN box with Chocolate Frog!
    _draw_frog_pentagon_box(c, 7, 17)
    _draw_frog_pentagon_box(c, 15, 17)

    # Open pentagonal box at x=20..27, y=17..23 revealing sculpted Chocolate Frog & Gold Card!
    c.rect(20, 18, 26, 22, yel[3])      # gold foil box rim
    c.rect(21, 19, 25, 21, cre[5])      # cream satin lining
    c.hline(20, 26, 23, blu[1])         # front royal-blue box lip
    # Propped-back lid behind open box
    c.hline(21, 25, 16, blu[3])
    c.hline(20, 26, 17, yel[4])
    # Tiny collectible wizard card leaning at x=20..21
    c.rect(19, 19, 20, 21, yel[5])
    c.px(20, 20, red[3])
    # Glossy brown sculpted Chocolate Frog sitting at x=22..25, y=18..21!
    c.rect(22, 19, 25, 21, cha[3])
    c.hline(23, 24, 18, cha[4])         # frog head
    c.px(23, 18, cha[6])                # glossy chocolate sheen
    c.px(25, 19, cha[1])                # frog eye/shadow
    c.px(22, 21, cha[2])                # hind leg
    c.px(25, 21, cha[2])                # front foot

    # Front carved mahogany apron & golden plaque (y=24..27)
    c.hline(3, 28, 24, ced[5])
    c.rect(4, 25, 27, 26, wod[3])
    c.rect(11, 25, 20, 26, yel[3])      # brass retail plaque
    c.hline(12, 19, 25, yel[5])
    c.hline(3, 28, 27, wod[0])

    # Carved bracket feet (y=27..29)
    for fx0, fx1 in [(3, 7), (24, 28)]:
        c.rect(fx0, 27, fx1, 29, wod[0])
        c.hline(fx0 + 1, fx1 - 1, 28, wod[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-sw-lollipop (2x2 = 32x32, Class A)
# Striped wooden display tub bristling with giant red-and-white swirled lollipops.
# ---------------------------------------------------------------------------
def _draw_swirl_lollipop(
    c: Canvas,
    cx: int,
    cy: int,
    r: float,
    sx: int,
    sy: int,
    ramp_a: list[tuple[int, int, int, int]],
    ramp_b: list[tuple[int, int, int, int]],
    bow_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a lollipop stick to (sx, sy) and a pinwheel swirled candy disc at (cx, cy)."""
    cre = R["cream"]
    wht = R["white"]
    # Stick first
    c.line(cx, int(cy + r), sx, sy, cre[5])
    c.line(cx + 1, int(cy + r), sx + 1, sy, cre[2])

    # Disc pixels with true spiral pinwheel angle
    ir = int(math.ceil(r)) + 1
    for dy in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            dist = math.hypot(dx, dy)
            if dist <= r + 0.25:
                x, y = cx + dx, cy + dy
                if dist >= r - 0.75:
                    # Soft dark material outline (brighter top-left, darker bottom-right)
                    out_c = ramp_a[1] if (dx + dy) < 0 else ramp_a[0]
                    c.px(x, y, out_c)
                else:
                    # Spiral pinwheel sector: angle + radial twist!
                    ang = math.atan2(dy, dx) + dist * 0.55
                    sector = int(math.floor((ang + math.pi * 2) / (math.pi / 3))) % 2
                    light = 1 if (dx + dy) <= 0 else 0
                    if sector == 0:
                        col = ramp_a[4 if light else 3]
                    else:
                        col = ramp_b[-1 if light else -3]
                    c.px(x, y, col)

    # Center swirl dot & top-left sugar gloss highlight
    c.px(cx, cy, ramp_b[-1])
    c.px(cx - int(r * 0.45), cy - int(r * 0.45), wht[6])

    # Optional cute ribbon bow at neck
    if bow_col is not None:
        ny = int(cy + r) + 1
        c.px(cx - 1, ny, bow_col)
        c.px(cx + 1, ny, bow_col)
        c.px(cx, ny, wht[5])


def make_lollipop() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    red = R["red"]
    pnk = R["pink"]
    tel = R["teal"]
    yel = R["yellow"]
    cre = R["cream"]
    wht = R["white"]
    ced = R["cedar"]
    wod = R["wood"]
    asp = R["asphalt"]

    # Ground elliptical contact shadow
    c.shadow_ellipse(16.5, 29.0, 11.5, 2.2, asp[0])

    # Back-layer lollipops (drawn behind front pops)
    _draw_swirl_lollipop(c, 5, 11, 3.2, 9, 16, tel, wht)
    _draw_swirl_lollipop(c, 26, 11, 3.2, 22, 16, yel, wht)
    _draw_swirl_lollipop(c, 10, 5, 3.6, 12, 16, pnk, cre)
    _draw_swirl_lollipop(c, 21, 5, 3.6, 19, 16, red, wht)

    # 3/4 Elliptical open top of wooden tub (cx=15.5, cy=16.2, rx=11.2, ry=3.5)
    c.ellipse(15.5, 16.2, 11.2, 3.6, wod[0])
    c.ellipse(15.5, 16.2, 10.2, 2.8, ced[4])
    # Crinkled pink & sugar-straw cushion filling inside tub mouth
    c.ellipse(15.5, 16.4, 8.8, 2.0, cre[4])
    for bx, by, bc in [
        (9, 16, pnk[3]), (11, 17, cre[6]), (14, 16, pnk[4]),
        (17, 17, cre[6]), (20, 16, pnk[3]), (22, 16, cre[5]),
    ]:
        c.px(bx, by, bc)

    # Hero foreground red-and-white swirled lollipops (sticks anchor into tub cushion!)
    _draw_swirl_lollipop(c, 9, 10, 3.8, 11, 16, red, wht, bow_col=tel[4])
    _draw_swirl_lollipop(c, 22, 10, 3.8, 20, 16, red, wht, bow_col=pnk[4])
    _draw_swirl_lollipop(c, 15, 6, 4.4, 15, 17, red, wht, bow_col=yel[4])

    # Front rim of tub overlapping bottom of stick bases (y=18..19 curved arc)
    for x in range(5, 27):
        dx = (x - 15.5) / 11.0
        curve = int(round((1.0 - dx * dx) * 2.2))
        y_top = 17 + curve
        y_bot = 27 + curve
        # Vertical candy-striped wooden staves (alternating cream & red/pink)
        stave_idx = (x - 5) // 2
        is_red_stave = (stave_idx % 2 == 0)
        right_shade = 1 if x >= 20 else 0
        if x in (5, 26):
            c.vline(x, y_top - 1, y_bot, wod[0])
            continue
        for y in range(y_top, y_bot):
            if is_red_stave:
                col = red[3 - right_shade] if x > 9 else red[4]
            else:
                col = cre[4 - right_shade] if x > 9 else cre[6]
            c.px(x, y, col)
        # Top front wooden rim & curved bottom outline
        c.px(x, y_top - 1, ced[5 if x < 18 else 3])
        c.px(x, y_bot, wod[0])

    # Two curved brass cooperage hoops wrapping around tub cylinder
    for hoop_base in (20, 25):
        for x in range(6, 26):
            dx = (x - 15.5) / 11.0
            cy_h = hoop_base + int(round((1.0 - dx * dx) * 1.8))
            shade = yel[4] if x < 14 else (yel[3] if x < 21 else yel[1])
            c.px(x, cy_h, shade)
            c.px(x, cy_h + 1, yel[1] if x >= 18 else yel[2])
            if x in (8, 15, 22):
                c.px(x, cy_h, yel[5])  # brass rivets

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-sw-fudge-cnt (3x2 = 48x32, Class A)
# Cream-and-mint sweetshop checkout counter with brass register, candy scale,
# and paper bags.
# ---------------------------------------------------------------------------
def make_fudge_cnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tel = R["teal"]
    cre = R["cream"]
    kin = R["kinari"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cha = R["cha"]
    ced = R["cedar"]
    stl = R["steel"]
    wht = R["white"]
    kuro = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])
    c.hline(5, 44, 31, asp[1])

    # 3/4 Cream-Marble & Mint Countertop (x=2..45, y=8..16 -> 9px deep top plane!)
    c.frame(2, 8, 45, 16, tel[0])
    c.px(2, 8, None)
    c.px(45, 8, None)
    c.hline(3, 44, 8, tel[1])
    c.rect(3, 9, 44, 15, cre[5])
    c.hline(3, 44, 9, cre[4])     # rear bevel
    c.hline(3, 44, 15, cre[6])    # crisp sunlit front lip
    c.hline(3, 44, 16, tel[3])    # mint under-lip trim
    c.hline(3, 44, 17, tel[0])    # overhang eave shadow

    # Front Elevation: Pastel-mint & cream paneled shop counter (x=3..44, y=18..28)
    c.rect(3, 18, 44, 27, tel[0])
    c.rect(4, 18, 43, 26, tel[3])
    c.vline(4, 18, 26, tel[4])
    c.vline(43, 18, 26, tel[1])
    # 3 Cream-and-pink decorative wainscot panels
    for px0, px1 in [(6, 15), (19, 28), (32, 41)]:
        c.frame(px0, 19, px1, 25, tel[1])
        c.rect(px0 + 1, 20, px1 - 1, 24, cre[4])
        c.hline(px0 + 1, px1 - 1, 20, cre[5])
        c.hline(px0 + 2, px1 - 2, 22, pnk[3])
        c.px(px0 + 1, 20, yel[4])
        c.px(px1 - 1, 20, yel[3])

    # Carved counter feet (y=27..29)
    for fx0, fx1 in [(4, 8), (21, 26), (39, 43)]:
        c.rect(fx0, 27, fx1, 29, tel[0])
        c.hline(fx0 + 1, fx1 - 1, 28, tel[4])

    # --- Prop 1: Ornate Vintage Brass Cash Register (x=5..15, y=2..14) ---
    # Top price indicator window
    c.frame(7, 2, 13, 5, yel[1])
    c.rect(8, 3, 12, 4, wht[6])
    c.px(9, 3, kuro[2])
    c.px(11, 3, red[3])
    c.px(10, 1, yel[5])  # top brass crest finial
    # Stepped brass register body & angled key bank (y=5..11)
    c.rect(6, 5, 14, 11, yel[2])
    c.vline(6, 5, 11, yel[4])
    c.hline(7, 13, 6, yel[4])
    for ky in (7, 9):
        for kx in (7, 9, 11, 13):
            c.px(kx, ky, cre[6] if (kx + ky) % 4 == 0 else yel[5])
    # Register cash drawer base (y=11..13) + hand crank (x=15)
    c.frame(5, 11, 14, 14, yel[0])
    c.rect(6, 12, 13, 13, yel[3])
    c.hline(9, 11, 13, yel[5])
    c.vline(15, 7, 10, yel[3])
    c.px(16, 7, ced[4])

    # --- Prop 2: Handmade Fudge & Caramel Cutting Slab (x=17..26, y=10..14) ---
    c.rect(17, 11, 26, 14, ced[3])
    c.hline(17, 26, 14, ced[1])
    c.rect(18, 11, 25, 13, wht[6])  # wax paper
    # Stacked chocolate fudge & golden caramel squares
    c.rect(18, 10, 20, 12, cha[2])
    c.px(19, 10, cha[4])
    c.rect(21, 10, 23, 12, org[4])
    c.px(22, 10, yel[5])
    c.rect(23, 11, 24, 12, pnk[4])
    # Tiny steel fudge knife
    c.hline(24, 26, 13, stl[5])

    # --- Prop 3: Brass Confectionery Balance Scale (x=28..36, y=3..14) ---
    c.rect(30, 12, 34, 14, yel[1])
    c.hline(31, 33, 13, yel[4])
    c.vline(32, 4, 12, yel[4])
    c.px(32, 3, yel[5])
    c.rect(31, 7, 33, 9, wht[6])    # central dial face
    c.px(32, 8, red[3])
    c.hline(28, 36, 5, yel[4])      # balance beam
    # Left brass candy scoop pan heaped with pink & lemon sweets
    c.vline(29, 6, 8, yel[2])
    c.hline(27, 30, 9, yel[4])
    c.hline(28, 29, 10, yel[2])
    c.px(28, 8, pnk[4])
    c.px(29, 8, yel[5])
    # Right brass weight pan
    c.vline(35, 6, 8, yel[2])
    c.hline(34, 37, 9, yel[4])
    c.px(35, 8, stl[4])

    # --- Prop 4: Pastel Striped Paper Candy Bags & Twine (x=38..44, y=5..14) ---
    # Back tall kraft bag
    c.frame(40, 5, 44, 13, kin[1])
    c.rect(41, 6, 43, 12, kin[4])
    c.vline(42, 6, 12, pnk[4])
    c.hline(41, 43, 5, kin[5])
    # Front pink-striped sweet bag
    c.frame(38, 7, 42, 14, pnk[1])
    c.rect(39, 8, 41, 13, cre[5])
    c.vline(40, 8, 13, pnk[4])
    c.hline(39, 41, 7, pnk[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-sw-taffy-pull (2x2 = 32x32, Class A)
# Whimsical brass and copper candy-pulling machine stretching pink sugar ribbons.
# ---------------------------------------------------------------------------
def make_taffy_pull() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    kin = R["kinari"]
    wht = R["white"]
    red = R["red"]
    kuro = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 29, 28, 30, asp[0])
    c.hline(6, 27, 31, asp[1])

    # 3/4 Machine Pedestal Base (x=4..26, y=19..28)
    # 3/4 Top Copper Catch-Deck (y=19..22)
    c.frame(4, 19, 26, 22, yel[1])
    c.rect(5, 20, 25, 21, org[3])
    c.hline(5, 25, 19, yel[4])
    c.hline(5, 25, 22, yel[5])
    # White marble taffy-folding slab on top deck + folded pink taffy coil!
    c.rect(9, 20, 21, 21, wht[5])
    c.hline(11, 19, 20, pnk[4])
    c.hline(12, 17, 19, pnk[5])
    c.px(14, 19, wht[6])

    # Front Cast-Iron & Copper Gearbox Housing (y=23..27)
    c.rect(4, 23, 26, 27, kuro[0])
    c.rect(5, 23, 25, 26, kuro[2])
    c.rect(6, 24, 24, 25, org[2])
    # Round white pressure gauge (left)
    c.rect(7, 24, 9, 26, wht[6])
    c.px(8, 25, red[3])
    # Brass gear inspection window (center)
    c.frame(12, 24, 18, 26, yel[3])
    c.hline(13, 17, 25, yel[4])
    c.px(15, 25, yel[1])
    # Red lever switch (right)
    c.px(21, 24, red[4])
    c.px(21, 25, stl[4])

    # Splayed cast-iron claw feet (y=27..29)
    for fx0, fx1 in [(4, 7), (23, 26)]:
        c.rect(fx0, 27, fx1, 29, kuro[0])
        c.hline(fx0 + 1, fx1 - 1, 28, kuro[3])

    # Twin Ornate Brass Uprights & Arched Copper Gear-Head (y=1..19)
    # Left upright column (x=6..8) & right upright column (x=22..24)
    for ux in (6, 22):
        c.rect(ux, 6, ux + 2, 19, yel[1])
        c.vline(ux, 6, 19, yel[4] if ux == 6 else yel[2])
        c.vline(ux + 1, 6, 19, yel[3])
    # Arched copper & brass crown bridge (x=6..24, y=4..7)
    c.rect(7, 5, 23, 7, org[2])
    c.hline(8, 22, 4, yel[4])
    c.hline(7, 23, 5, org[4])
    c.hline(7, 23, 7, yel[2])
    # Whimsical top copper sugar hopper / steam whistle (x=13..17, y=1..4)
    c.hline(12, 18, 1, yel[4])
    c.rect(13, 2, 17, 3, org[4])
    c.vline(13, 2, 3, org[5])
    c.px(15, 2, pnk[4])  # melted pink sugar visible in hopper!
    # Tiny whimsical pink sparkle above hopper
    c.px(10, 2, pnk[5])
    c.px(20, 2, wht[6])

    # Spoked Brass Flywheel & Wooden Hand-Crank on Right Side (x=25..29, y=8..16)
    c.vline(25, 11, 13, stl[3])
    c.vline(26, 9, 15, yel[3])
    c.vline(27, 8, 16, yel[4])
    c.px(27, 12, yel[1])
    c.hline(28, 29, 12, ced[4])
    c.px(29, 12, ced[6])

    # --- Action Centerpiece: Stretched Figure-8 Pastel Pink Taffy Ribbons! ---
    # Back darker pink ribbon pass
    c.line(10, 10, 20, 15, pnk[2])
    c.line(10, 11, 20, 16, pnk[3])
    c.line(20, 10, 11, 15, pnk[2])
    # Front thick glossy stretched pink sugar ribbons across 3 revolving pegs:
    # Pegs at (10, 10), (20, 10), and (15, 15)
    c.line(10, 9, 20, 9, pnk[4])
    c.line(10, 10, 20, 10, pnk[5])
    c.line(11, 10, 18, 10, kin[5])   # silky pulled-sugar sheen
    c.line(9, 11, 14, 16, pnk[4])
    c.line(10, 11, 15, 16, pnk[5])
    c.line(21, 11, 16, 16, pnk[3])
    c.line(20, 11, 15, 15, pnk[4])
    # Drooping warm ribbon feeding down toward marble slab
    c.vline(15, 16, 18, pnk[4])
    c.vline(14, 16, 18, pnk[5])
    c.px(14, 17, wht[6])

    # Three polished brass taffy-pulling pegs protruding through the ribbons
    for px_c, py_c in [(10, 10), (20, 10), (15, 15)]:
        c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, yel[1])
        c.px(px_c - 1, py_c - 1, wht[6])
        c.px(px_c, py_c, yel[5])
        c.px(px_c + 1, py_c, yel[3])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-sw-soda-fnt (2x2 = 32x32, Class A)
# Polished brass soda fountain bar tap with frosted glass mugs and orange
# pumpkin bottles.
# ---------------------------------------------------------------------------
def make_soda_fnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    cre = R["cream"]
    wht = R["white"]
    gls = R["glass"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, asp[0])
    c.hline(5, 28, 31, asp[1])

    # 3/4 Cream-Marble & Oak Bar Dispenser Deck (x=3..28, y=12..18 -> 7px deep!)
    c.frame(3, 12, 28, 18, wod[0])
    c.rect(4, 13, 27, 17, cre[5])
    c.hline(4, 27, 13, cre[4])
    c.hline(4, 27, 17, cre[6])
    c.hline(4, 27, 18, wod[2])

    # Slotted Stainless Drip Grate under soda taps (x=5..18, y=14..16)
    c.rect(5, 14, 18, 16, stl[2])
    for gx in range(6, 18, 2):
        c.vline(gx, 14, 16, stl[4])
        c.px(gx + 1, 15, stl[0])

    # Front Dark-Oak & Brass Bar Station Cabinet (x=3..28, y=19..27)
    c.rect(3, 19, 28, 27, wod[0])
    c.rect(4, 19, 27, 26, wod[3])
    c.vline(4, 19, 26, ced[4])
    c.hline(4, 27, 19, yel[3])  # brass trim band
    # Left carved door panel (x=6..13, y=21..25)
    c.frame(6, 21, 13, 25, wod[1])
    c.rect(7, 22, 12, 24, wod[4])
    c.px(12, 23, yel[4])
    # Right open cubby storing extra pumpkin juice bottles (x=15..25, y=21..25)
    c.rect(15, 21, 25, 25, dkw[0])
    for bx in (17, 20, 23):
        c.rect(bx, 23, bx + 1, 25, org[4])
        c.px(bx, 22, grn[4])

    # Oak feet (y=27..29)
    for fx0, fx1 in [(4, 8), (23, 27)]:
        c.rect(fx0, 27, fx1, 29, wod[0])
        c.hline(fx0 + 1, fx1 - 1, 28, wod[4])

    # --- Polished Brass Twin-Tap Soda Fountain Tower (x=7..17, y=1..14) ---
    # Stepped brass pedestal
    c.rect(10, 12, 14, 14, yel[2])
    c.hline(10, 14, 13, yel[4])
    # Fluted vertical brass column (x=11..13, y=5..12)
    c.rect(11, 5, 13, 12, yel[3])
    c.vline(11, 5, 12, yel[5])
    c.vline(13, 5, 12, yel[1])
    c.hline(11, 13, 8, org[3])  # copper collar ring
    # Glowing amber butterbeer globe finial at top (x=10..14, y=1..4)
    c.rect(10, 2, 14, 4, org[4])
    c.hline(11, 13, 1, yel[4])
    c.px(11, 2, wht[6])
    c.px(12, 3, yel[5])
    # Twin ivory porcelain tap levers (x=9 and x=15, y=4..6)
    c.vline(9, 4, 6, cre[6])
    c.vline(15, 4, 6, cre[5])
    # Twin curved brass gooseneck spigots (left x=7..10, right x=14..17)
    c.hline(7, 10, 7, yel[4])
    c.px(7, 8, yel[3])
    c.hline(14, 17, 7, yel[4])
    c.px(17, 8, yel[2])
    # Active golden butterbeer stream pouring into left mug!
    c.vline(7, 9, 10, org[4])

    # --- Two Frosted Glass Butterbeer Mugs (x=5..9 and x=13..18, y=10..16) ---
    for mx, handle_side in [(5, -1), (14, 1)]:
        # Frosted glass mug body + amber butterbeer + thick white foam head!
        c.frame(mx, 11, mx + 3, 16, gls[3])
        c.rect(mx + 1, 12, mx + 2, 15, org[4])
        c.px(mx + 1, 13, yel[5])
        c.vline(mx, 12, 15, gls[6])  # frosted glass glint
        # Fluffy overflowing cream foam head
        c.hline(mx, mx + 3, 11, cre[6])
        c.hline(mx + 1, mx + 2, 10, wht[6])
        # Frosted glass mug handle
        hx = mx - 1 if handle_side < 0 else mx + 4
        c.vline(hx, 12, 15, gls[5])

    # --- Two Fluted Round Orange Pumpkin Juice Bottles (x=20..27, y=7..16) ---
    # Back-left pumpkin bottle (x=19..23, y=7..14)
    c.rect(19, 10, 23, 14, org[2])
    c.rect(20, 9, 22, 14, org[4])
    c.vline(20, 10, 13, org[5])
    c.px(21, 8, grn[3])
    c.px(21, 7, grn[4])
    # Front-right plump ribbed pumpkin bottle (x=22..27, y=9..16)
    c.rect(22, 12, 27, 16, org[1])
    c.rect(23, 11, 26, 16, org[4])
    c.vline(23, 12, 15, org[5])  # sunlit gourd rib
    c.vline(25, 12, 15, org[2])  # rib crease
    c.px(24, 12, wht[6])         # orange glass shine
    c.hline(24, 25, 14, cre[5])  # tiny parchment label
    c.hline(24, 25, 10, org[3])  # bottle neck
    c.hline(24, 25, 9, grn[4])   # pumpkin-leaf glass stopper
    c.px(24, 8, grn[5])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-sw-cafe-tbl (2x2 = 32x32, Class A)
# Cute wrought-iron bistro table with pastel pink striped tablecloth and pastry
# plates (+ tilted outdoor sweetshop pink parasol).
# ---------------------------------------------------------------------------
def make_cafe_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    pnk = R["pink"]
    cre = R["cream"]
    wht = R["white"]
    tel = R["teal"]
    yel = R["yellow"]
    red = R["red"]
    cha = R["cha"]
    kuro = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Soft ground contact shadow under tripod legs
    c.shadow_ellipse(16.5, 29.0, 9.5, 1.8, asp[0])

    # --- Wrought-Iron Bistro Scroll Legs & Stretcher Ring (y=22..29) ---
    # Center pedestal & 3 scrolling cabriole legs
    c.vline(16, 22, 27, kuro[1])
    c.hline(11, 21, 26, kuro[2])  # iron stretcher ring
    # Left scroll leg
    c.line(14, 22, 9, 28, kuro[1])
    c.line(13, 22, 8, 28, kuro[3])
    c.px(7, 28, kuro[2])
    c.px(7, 29, kuro[1])
    # Right scroll leg
    c.line(18, 22, 23, 28, kuro[1])
    c.line(19, 22, 24, 28, kuro[2])
    c.px(25, 28, kuro[1])
    c.px(25, 29, kuro[0])
    # Front center leg foot
    c.vline(16, 27, 29, kuro[2])
    c.px(15, 29, kuro[3])

    # --- 3/4 Round Bistro Tabletop with Pastel Pink Striped Tablecloth ---
    # Tabletop ellipse: cx=16.0, cy=17.0, rx=12.0, ry=4.8
    # First draw scalloped overhanging pleated skirt along front/sides (y=17..23)
    for x in range(4, 29):
        dx = (x - 16.0) / 12.0
        if abs(dx) <= 1.0:
            y_rim = int(round(17.0 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 4.6))
            scallop = (x // 2) % 2
            y_hem = y_rim + 2 + scallop
            is_pink = ((x - 4) // 2) % 2 == 0
            right_dark = 1 if x > 19 else 0
            for y in range(17, y_hem):
                if is_pink:
                    c.px(x, y, pnk[3 - right_dark])
                else:
                    c.px(x, y, cre[4 - right_dark])
            c.px(x, y_hem, pnk[0] if is_pink else cre[1])

    # Top flat 3/4 striped tablecloth surface (cx=16.0, cy=16.6, rx=11.8, ry=4.4)
    for y in range(12, 22):
        for x in range(4, 29):
            dx = (x - 16.0) / 11.8
            dy = (y - 16.6) / 4.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                is_pink = ((x + y // 2) // 2) % 2 == 0
                if d2 >= 0.84:
                    c.px(x, y, pnk[1] if dy > 0 else pnk[2])
                else:
                    c.px(x, y, pnk[4] if is_pink else cre[6])

    # --- Pastry Plates & Teacup Clearly Displayed on Tabletop! ---
    # Right porcelain plate with pink-frosted strawberry layer cake (x=18..25, y=14..18)
    c.ellipse(21.5, 16.5, 3.6, 1.8, wht[3])
    c.ellipse(21.5, 16.3, 2.8, 1.3, wht[6])
    c.rect(20, 14, 23, 16, cre[5])   # sponge slice
    c.hline(20, 23, 14, pnk[4])      # pink frosting top
    c.hline(20, 23, 15, pnk[3])      # berry filling layer
    c.px(21, 13, red[4])             # fresh strawberry topper!

    # Left porcelain plate with chocolate cauldron puff / berry tart (x=6..11, y=15..18)
    c.ellipse(8.8, 16.8, 2.8, 1.5, wht[3])
    c.ellipse(8.8, 16.6, 2.1, 1.0, wht[6])
    c.rect(8, 15, 10, 16, cha[2])
    c.px(9, 14, pnk[5])
    c.px(8, 15, cha[4])

    # Front-center mint porcelain teacup & saucer (x=13..16, y=18..20)
    c.hline(13, 16, 20, wht[5])
    c.rect(14, 18, 15, 19, tel[4])
    c.px(14, 18, wht[6])
    c.px(16, 19, tel[3])

    # --- Cute Compact Tilted Pink-and-Cream Sweetshop Parasol (x=2..22, y=1..9) ---
    # Slender brass/iron parasol pole behind left-center (x=12..13, y=9..15) so pastries stay 100% clear!
    c.vline(12, 9, 15, kuro[2])
    c.vline(13, 9, 15, stl[4])
    c.px(12, 15, pnk[2])  # tiny pole contact shadow on cloth

    # Scalloped 8-ribbed dome canopy (x=2..22, y=2..9)
    for y in range(2, 9):
        half_w = min(10, 2 + int((y - 1) * 1.45))
        x_lo = 12 - half_w
        x_hi = 12 + half_w
        for x in range(x_lo, x_hi + 1):
            gore = ((x - x_lo) // 3) % 2
            lit = 1 if x <= 13 else 0
            if x in (x_lo, x_hi) or y == 2:
                c.px(x, y, pnk[1])
            elif gore == 0:
                c.px(x, y, pnk[5 if lit and y < 6 else (4 if lit else 3)])
            else:
                c.px(x, y, cre[6 if lit else 4])
    # Scalloped parasol valance fringe at y=8..9
    for x in range(2, 23):
        is_tab = ((x - 2) // 2) % 2 == 0
        c.px(x, 8, pnk[4] if is_tab else cre[5])
        if is_tab:
            c.px(x, 9, pnk[2])
    # Brass finial tip at top of parasol (12, 1)
    c.px(12, 1, yel[5])
    c.px(12, 2, yel[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-sw-cart-sweet (3x2 = 48x32, Class A)
# Striped-awning wooden sweets cart loaded with licorice wands, candy jars,
# and caramel apples.
# ---------------------------------------------------------------------------
def make_cart_sweet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pnk = R["pink"]
    cre = R["cream"]
    tel = R["teal"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    kuro = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(8, 29, 43, 30, asp[0])
    c.hline(10, 42, 31, asp[1])

    # --- 3/4 Striped Fabric Canopy Awning (x=6..42, y=1..9) ---
    for y in range(1, 8):
        inset = max(0, (5 - y) // 2)
        x0, x1 = 6 + inset, 42 - inset
        for x in range(x0, x1 + 1):
            stripe = ((x - 6) // 3) % 3
            if x in (x0, x1) or y == 1:
                c.px(x, y, pnk[0] if stripe == 0 else (tel[0] if stripe == 2 else cre[1]))
            else:
                hi = 1 if (y <= 4 and x < 34) else 0
                if stripe == 0:
                    c.px(x, y, pnk[4 + hi])
                elif stripe == 1:
                    c.px(x, y, cre[5 + hi])
                else:
                    c.px(x, y, tel[4 + hi])

    # Scalloped awning valance fringe (y=8..9) + brass corner finials
    c.px(8, 1, yel[5])
    c.px(40, 1, yel[4])
    for x in range(6, 43):
        stripe = ((x - 6) // 3) % 3
        vcol = pnk[3] if stripe == 0 else (cre[4] if stripe == 1 else tel[3])
        ocol = pnk[1] if stripe == 0 else (cre[2] if stripe == 1 else tel[1])
        c.px(x, 8, vcol)
        if ((x - 6) // 2) % 2 == 0:
            c.px(x, 9, ocol)

    # Rear brass canopy posts (drawn behind treats)
    for px_post in (12, 36):
        c.vline(px_post, 9, 14, yel[2])

    # --- 3/4 Open Wooden Cart Tray Deck (x=6..42, y=13..18) ---
    c.frame(6, 13, 42, 18, wod[0])
    c.rect(7, 14, 41, 17, ced[4])
    c.hline(7, 41, 14, ced[2])

    # 1) Left Merchandise: Barrel of Twisted Licorice Wands (x=8..16, y=10..17)
    c.rect(9, 13, 15, 17, wod[2])
    c.hline(9, 15, 13, ced[5])
    c.hline(9, 15, 15, yel[3])  # brass hoop
    # Bristling dark licorice wands with magical sugar-spark tips!
    for lx, ly_top, tip_c in [(9, 10, yel[5]), (11, 9, pnk[5]), (13, 10, wht[6]), (15, 11, yel[4])]:
        c.line(lx, ly_top + 1, lx + 1, 13, kuro[1])
        c.px(lx, ly_top + 2, cha[2])
        c.px(lx, ly_top, tip_c)

    # 2) Center Merchandise: 3 Colorful Glass Candy Jars (x=18..30, y=10..17)
    jar_specs = [
        (18, [grn[3], grn[4], grn[5]]),
        (22, [red[3], pnk[4], red[5]]),
        (26, [yel[3], org[4], yel[5]]),
    ]
    for jx, jcols in jar_specs:
        c.rect(jx, 12, jx + 3, 16, gls[2])
        for jy in range(13, 16):
            c.px(jx + 1, jy, jcols[(jy + jx) % 3])
            c.px(jx + 2, jy, jcols[(jy + 1) % 3])
        c.px(jx + 1, 13, wht[6])
        c.hline(jx + 1, jx + 2, 11, yel[4])  # brass lid

    # 3) Right Merchandise: Glossy Red Caramel Apples on Sticks (x=31..40, y=10..17)
    c.hline(31, 40, 16, yel[3])  # brass serving tray
    for ax, ay in [(32, 14), (35, 13), (38, 14)]:
        c.rect(ax, ay, ax + 2, ay + 2, red[3])
        c.hline(ax, ax + 2, ay, org[4])      # golden caramel drip top!
        c.px(ax, ay + 1, wht[6])             # candy gloss shine
        c.vline(ax + 1, ay - 2, ay - 1, cre[6])  # upright apple stick

    # Front brass canopy corner posts (x=8, 40) + front cedar cart rail (y=17..18)
    for px_post in (8, 40):
        c.vline(px_post, 9, 17, yel[4])
        c.px(px_post, 12, yel[5])
    c.hline(7, 41, 17, ced[5])
    c.hline(6, 42, 18, wod[1])

    # --- Wooden Push-Bar Handle on Left (x=1..6, y=15..19) ---
    c.hline(2, 6, 16, ced[5])
    c.hline(2, 6, 17, wod[2])
    c.rect(1, 15, 2, 18, ced[6])
    c.px(1, 18, wod[2])
    c.px(6, 16, yel[4])

    # --- Paneled Mint & Cedar Cart Body (x=6..42, y=19..25) ---
    c.rect(6, 19, 42, 25, wod[0])
    c.rect(7, 19, 41, 24, tel[3])
    c.hline(7, 41, 19, tel[4])
    # Cream & gold sweetshop signboard panel on side
    c.frame(10, 20, 38, 23, yel[3])
    c.rect(11, 21, 37, 22, cre[5])
    for sx in range(13, 36, 3):
        c.px(sx, 21, pnk[3])
        c.px(sx + 1, 22, tel[3])

    # Front-left wooden prop stand leg (x=9..11, y=25..29)
    c.rect(9, 25, 11, 29, wod[0])
    c.vline(10, 25, 28, ced[4])
    c.hline(9, 11, 29, kuro[2])

    # Rear wheel partially visible behind axle (cx=22, cy=26, r=4)
    c.ellipse(22, 26, 4.0, 4.0, kuro[1])
    c.ellipse(22, 26, 2.8, 2.8, wod[2])
    c.px(22, 26, yel[2])

    # Large Foreground Spoked Wooden & Iron-Rimmed Cart Wheel (cx=31, cy=25, r=5.2)
    wx_c, wy_c = 31, 25
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            dist = math.hypot(dx, dy)
            if 4.1 <= dist <= 5.3:
                # Outer iron tire + cedar felloe rim
                col = kuro[1] if dist >= 4.7 else ced[4 if (dx + dy) <= 0 else 2]
                c.px(wx_c + dx, wy_c + dy, col)
    # 8 wooden spokes + polished brass central hub
    for sdx, sdy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)]:
        c.line(wx_c, wy_c, wx_c + sdx, wy_c + sdy, ced[4])
    c.rect(wx_c - 1, wy_c - 1, wx_c + 1, wy_c + 1, yel[2])
    c.px(wx_c, wy_c, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-sw-sugar-dc (2x1 = 32x16, Class C, decal=True)
# Walkable decal of scattered colorful every-flavor jelly beans and pastel wrappers.
# ---------------------------------------------------------------------------
def _draw_jelly_bean(
    c: Canvas,
    x: int,
    y: int,
    ramp: list[tuple[int, int, int, int]],
    horiz: bool = True,
) -> None:
    """Draw a tiny 3x2 / 2x3 kidney-shaped jelly bean lying flat on ground."""
    wht = R["white"]
    if horiz:
        c.px(x, y, ramp[4])
        c.px(x + 1, y, ramp[3])
        c.px(x + 2, y + 1, ramp[2])
        c.px(x + 1, y + 1, ramp[1])  # subtle 1px bottom contact edge
        c.px(x, y, wht[5] if ramp is R["cream"] else ramp[5])
    else:
        c.px(x, y, ramp[5])
        c.px(x, y + 1, ramp[3])
        c.px(x + 1, y + 1, ramp[2])
        c.px(x + 1, y + 2, ramp[1])


def make_sugar_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16, transparent walkable floor decal
    pnk = R["pink"]
    tel = R["teal"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    cre = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    wht = R["white"]
    mid = R["midori"]

    # 1) Twisted pastel-pink & white candy wrapper (x=4..10, y=4..7)
    c.px(4, 4, pnk[3])
    c.px(4, 6, pnk[2])
    c.px(5, 5, wht[5])
    c.rect(6, 5, 8, 6, pnk[4])
    c.px(7, 5, wht[6])
    c.hline(6, 8, 7, kin[0])  # subtle 1px flat ground shadow
    c.px(9, 5, wht[5])
    c.px(10, 4, pnk[4])
    c.px(10, 6, pnk[2])

    # 2) Crinkled mint-and-gold foil sweet wrapper (x=18..24, y=9..12)
    c.px(18, 10, tel[3])
    c.px(18, 11, yel[3])
    c.rect(19, 9, 22, 11, tel[4])
    c.px(20, 9, tel[5])
    c.px(21, 10, yel[5])      # gold foil stripe
    c.hline(19, 22, 12, mid[1])
    c.px(23, 10, tel[3])
    c.px(24, 9, tel[4])
    c.px(24, 11, tel[2])

    # 3) Tiny lavender-blue toffee wrapper twist (x=23..27, y=3..5)
    c.px(23, 3, cre[5])
    c.hline(24, 26, 4, nav[4])
    c.px(25, 3, blu[5])
    c.px(27, 5, cre[4])
    c.hline(24, 26, 5, nav[1])

    # Scattered Every-Flavor Jelly Beans across the floor
    beans = [
        (12, 3, red, True),
        (16, 5, yel, True),
        (8, 10, grn, True),
        (14, 11, blu, False),
        (19, 5, org, True),
        (26, 8, pnk, False),
        (4, 10, cre, True),
        (11, 7, tel, False),
        (22, 6, cha, True),
        (25, 12, red, True),
        (16, 2, nav, True),
        (28, 6, grn, True),
        (2, 7, org, False),
    ]
    for bx, by, bramp, bhoriz in beans:
        _draw_jelly_bean(c, bx, by, bramp, horiz=bhoriz)

    # Tiny glistening sugar crumbs & nonpareils
    for sx, sy, sc in [
        (7, 3, cre[5]),
        (10, 9, yel[5]),
        (15, 8, pnk[5]),
        (17, 13, cre[5]),
        (21, 3, wht[5]),
        (29, 10, yel[4]),
    ]:
        c.px(sx, sy, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-sw-candy-jar", 3, 3, "Class A", make_candy_jar),
    ("wz-w02-sw-cake-case", 3, 2, "Class A", make_cake_case),
    ("wz-w02-sw-choco-frog", 2, 2, "Class A", make_choco_frog),
    ("wz-w02-sw-lollipop", 2, 2, "Class A", make_lollipop),
    ("wz-w02-sw-fudge-cnt", 3, 2, "Class A", make_fudge_cnt),
    ("wz-w02-sw-taffy-pull", 2, 2, "Class A", make_taffy_pull),
    ("wz-w02-sw-soda-fnt", 2, 2, "Class A", make_soda_fnt),
    ("wz-w02-sw-cafe-tbl", 2, 2, "Class A", make_cafe_tbl),
    ("wz-w02-sw-cart-sweet", 3, 2, "Class A", make_cart_sweet),
    ("wz-w02-sw-sugar-dc", 2, 1, "Class C (decal)", make_sugar_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon & Hogsmeade Shops - Batch w02_b02 Magical Sweetshop, Pastry Case & Butterbeer (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
