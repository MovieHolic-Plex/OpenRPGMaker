#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM01 batch fm01_b01.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b01
Title: 봄·여름 밭작물 두둑·채소 군락 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left daylight;
             formClass=C decal lies flat and walkable on ground).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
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

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared 3/4 Organic Tilled Soil Bed Helper (for Class B raised crop mounds)
# ---------------------------------------------------------------------------
def draw_mounded_bed(
    c: Canvas,
    *,
    x0: int = 2,
    x1: int = 45,
    y_top: int = 8,
    y_bot: int = 29,
    two_ridges: bool = True,
    warm_straw: bool = False,
    stone_curb: bool = False,
    seed: int = 1,
) -> None:
    """Render an organic, non-rectangular 3/4 mounded garden bed with top plane,
    furrow channel, front soil slope, crumbs, and soft bottom-right ground shadow."""
    sol = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    wod = R["wood"]
    stn = R["stone"]
    strw = R["straw"]
    mos = R["moss"]

    # Soft bottom-right contact shadow (shifted +1,+1 with rounded corners)
    for y in range(y_top + 4, y_bot + 2):
        inset = 0
        if y <= y_top + 5:
            inset = 4
        elif y >= y_bot + 1:
            inset = 5
        elif y == y_bot:
            inset = 3
        c.hline(x0 + 2 + inset, min(c.w - 2, x1 + 1 - max(0, inset - 1)), y, wod[0])

    # Organic mounded soil silhouette with scalloped row ends & undulating top/bottom
    mid_y = (y_top + y_bot) // 2
    for y in range(y_top, y_bot + 1):
        # Taper corners organically so bed is never a sharp rectangle
        dy_t = y - y_top
        dy_b = y_bot - y
        taper = 0
        if dy_t == 0:
            taper = 5
        elif dy_t == 1:
            taper = 3
        elif dy_t == 2:
            taper = 1
        if dy_b == 0:
            taper = max(taper, 4)
        elif dy_b == 1:
            taper = max(taper, 2)
        elif dy_b == 2:
            taper = max(taper, 1)

        # Pinch slightly at furrow waist when two_ridges is True
        if two_ridges and abs(y - mid_y) <= 1:
            taper = max(taper, 2)

        lx = x0 + taper
        rx = x1 - taper
        for x in range(lx, rx + 1):
            # Subtle wave on top and bottom edges
            wave = ((x + seed * 3) % 7 == 0)
            if dy_t == 0 and wave:
                continue
            if dy_b == 0 and ((x + seed * 5) % 9 == 0):
                continue

            # Outer material-colored dark earth contour
            if x == lx or x == rx or y == y_bot:
                col = sol[0]
            elif y == y_top:
                col = sol[1]
            elif y >= y_bot - 2:
                # 3/4 front downward soil elevation slope
                col = sol[1] if y == y_bot - 1 else sol[2]
            elif y == y_bot - 3:
                # Front ridge brow catching top-left sun
                col = sol[4] if (x + y) % 3 != 0 else ear[3]
            elif two_ridges and y == mid_y:
                # Deep moist furrow trench between back & front mounds
                col = sol[1] if (x % 4 != 0) else sol[0]
            elif two_ridges and y == mid_y - 1:
                # Lower front slope of back ridge
                col = sol[2]
            elif two_ridges and y == mid_y + 1:
                # Sunlit upper shoulder of front ridge
                col = sol[4] if (x % 3 != 0) else sol[3]
            elif y <= y_top + 2:
                # Sunlit crown of back ridge
                col = sol[4] if ((x + y + seed) % 3 != 0) else ear[4]
            else:
                # Rich tilled top plane mid-tone
                col = sol[3] if ((x * 3 + y + seed) % 4 != 0) else ear[2]
            c.px(x, y, col)

    # Organic soil clods, humus crumbs, tiny pebbles & edge weeds
    for i in range(28):
        px = x0 + 3 + ((i * 11 + seed * 7) % max(1, (x1 - x0 - 6)))
        py = y_top + 2 + ((i * 7 + seed * 5) % max(1, (y_bot - y_top - 4)))
        if c.get_a(px, py) == 255:
            if two_ridges and abs(py - mid_y) <= 1:
                continue
            mode = (i + seed) % 5
            if mode == 0:
                c.px(px, py, sol[5])
            elif mode == 1:
                c.px(px, py, cha[3])
            elif mode == 2:
                c.px(px, py, sol[1])
            elif mode == 3 and warm_straw:
                c.px(px, py, strw[3])
                c.px(px + 1, py, strw[4])
            elif mode == 4:
                c.px(px, py, ear[4])

    # Optional straw mulch wisps on top plane
    if warm_straw:
        for sx, sy in [
            (7, y_top + 3), (13, y_top + 5), (20, y_top + 4), (27, y_top + 5),
            (34, y_top + 3), (40, y_top + 5), (9, y_bot - 6), (17, y_bot - 5),
            (25, y_bot - 6), (33, y_bot - 5), (39, y_bot - 6),
        ]:
            if c.get_a(sx, sy) == 255:
                c.px(sx, sy, strw[3])
                c.px(sx + 1, sy, strw[4])
                c.px(sx + 2, sy + (sx % 2), strw[2])

    # Optional rustic river-stone corner markers (for tidy kitchen garden rows)
    if stone_curb:
        for sx, sy in [(x0 + 2, y_bot - 2), (x0 + 5, y_bot - 1), (x1 - 5, y_bot - 1), (x1 - 2, y_bot - 2)]:
            c.rect(sx, sy - 1, sx + 2, sy, stn[1])
            c.px(sx, sy - 1, stn[5])
            c.px(sx + 1, sy - 1, stn[4])
            c.px(sx + 2, sy, stn[2])
        # Tiny moss fleck beside stone
        c.px(x0 + 4, y_bot - 2, mos[3])
        c.px(x1 - 3, y_bot - 2, mos[4])


# ---------------------------------------------------------------------------
# 1. fm-w01-crp-cabbage (3x2 = 48x32, Class B)
# Tilled rich brown garden bed growing rows of crisp layered emerald cabbages.
# ---------------------------------------------------------------------------
def draw_cabbage_head(c: Canvas, cx: int, cy: int, big: bool = True) -> None:
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    sol = R["soil"]
    whi = R["white"]

    rx = 6 if big else 5
    ry = 4.6 if big else 4.0

    # Damp contact shadow on soil beneath wrapper leaves
    c.ellipse(cx + 1, cy + 2, rx + 0.5, ry - 0.5, sol[0])

    # Spreading scalloped outer emerald wrapper leaves (6 broad petals)
    leaf_offsets = [
        (-rx + 1, -1, 2.6, 2.0, fol[2], fol[4]),
        (rx - 1, -1, 2.6, 2.0, fol[1], fol[3]),
        (-rx + 2, 2, 2.8, 2.0, fol[1], fol[3]),
        (rx - 2, 2, 2.8, 2.0, fol[0], fol[2]),
        (-2, -ry + 1, 2.8, 1.8, fol[2], grn[3]),
        (2, -ry + 1, 2.6, 1.8, fol[1], fol[4]),
    ]
    for ox, oy, lrx, lry, dark_c, mid_c in leaf_offsets:
        c.ellipse(cx + ox, cy + oy, lrx + 0.6, lry + 0.6, fol[0])
        c.ellipse(cx + ox, cy + oy, lrx, lry, dark_c)
        c.ellipse(cx + ox - 0.4, cy + oy - 0.4, lrx * 0.65, lry * 0.65, mid_c)

    # Outer leaf midribs & ruffled pale edges
    c.px(cx - rx + 1, cy - 1, grn[4])
    c.px(cx - rx + 2, cy, mid[5])
    c.px(cx + rx - 2, cy - 1, fol[4])
    c.px(cx - 3, cy + int(ry) - 1, fol[4])
    c.px(cx + 3, cy + int(ry) - 1, fol[3])

    # Plump round inner cabbage head (3/4 sunlit top + shaded front belly)
    hrx = 3.8 if big else 3.2
    hry = 3.2 if big else 2.8
    c.ellipse(cx, cy - 0.5, hrx + 0.7, hry + 0.7, fol[1])
    c.ellipse(cx, cy - 0.5, hrx, hry, grn[3])
    # Front-bottom shaded belly
    c.ellipse(cx + 0.5, cy + 0.8, hrx - 0.5, hry - 1.0, fol[3])
    # Top-left sunlit crown dome
    c.ellipse(cx - 0.6, cy - 1.2, hrx * 0.72, hry * 0.65, grn[4])
    c.ellipse(cx - 0.8, cy - 1.5, hrx * 0.45, hry * 0.42, grn[5])

    # Crisp overlapping curved leaf seams & pale heart curl on top plane
    c.px(cx - 1, cy - 2, mid[7])
    c.px(cx, cy - 2, grn[5])
    c.px(cx + 1, cy - 1, fol[2])
    c.px(cx, cy, fol[2])
    c.px(cx - 2, cy, grn[4])
    c.px(cx - 1, cy + 1, grn[4])
    c.px(cx + 2, cy, fol[4])
    if big and (cx % 2 == 0):
        # Morning dewdrop glint
        c.px(cx - 2, cy - 2, whi[6])


def make_crp_cabbage() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=8, y_bot=29, two_ridges=True, seed=1)

    # Back row (3 crisp cabbages breaking the upper soil silhouette up to y=3)
    for bx, by in [(10, 10), (24, 9), (38, 10)]:
        draw_cabbage_head(c, bx, by, big=False)

    # Front row (3 larger foreground cabbages staggered slightly)
    for fx, fy in [(11, 21), (25, 22), (38, 21)]:
        draw_cabbage_head(c, fx, fy, big=True)

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-crp-carrot (3x2 = 48x32, Class B)
# Mounded soil bed sprouting feathery green carrot tops with bright orange shoulders peeking out.
# ---------------------------------------------------------------------------
def draw_carrot_plant(c: Canvas, cx: int, cy: int, tall: bool = True) -> None:
    aka = R["aka"]
    ora = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    sol = R["soil"]

    # Cracked dark soil collar around emerging root shoulder
    c.hline(cx - 3, cx + 3, cy + 1, sol[0])
    c.hline(cx - 2, cx + 2, cy + 2, sol[1])

    # Plump bright orange carrot shoulder peeking out of soil mound
    c.rect(cx - 2, cy - 1, cx + 2, cy + 1, aka[3])
    c.hline(cx - 2, cx + 1, cy - 1, aka[5])
    c.hline(cx - 1, cx + 1, cy, aka[5])
    c.px(cx - 1, cy - 1, aka[6])  # top-left sunlit orange crown
    c.px(cx, cy - 1, ora[5])
    c.px(cx + 2, cy, aka[2])      # right-side shaded curve
    c.px(cx, cy + 1, aka[4])      # horizontal root-ring ridge

    # Central stem base
    c.px(cx, cy - 2, grn[2])
    c.px(cx - 1, cy - 2, grn[3])
    c.px(cx + 1, cy - 2, fol[2])

    # Feathery pinnate green carrot fronds fanning upward & outward (airy, lacy pixels!)
    h = 8 if tall else 7
    # Center plume
    for dy in range(3, h + 1):
        y = cy - dy
        sway = -1 if dy >= h - 1 else 0
        c.px(cx + sway, y, grn[3] if dy < 6 else grn[4])
        if dy % 2 == 1:
            c.px(cx + sway - 1, y, grn[5] if dy >= 5 else grn[4])
            c.px(cx + sway + 1, y, fol[3])
    c.px(cx - 1, cy - h, mid[6])

    # Left arching feathery frond
    for step, (ox, oy, col) in enumerate([
        (-1, -3, grn[2]), (-2, -4, grn[3]), (-3, -5, grn[4]),
        (-4, -6, grn[5]), (-5, -5, grn[4]), (-3, -6, mid[6]), (-2, -5, fol[3]),
    ]):
        if not tall and step >= 5:
            continue
        c.px(cx + ox, cy + oy, col)

    # Right arching feathery frond
    for step, (ox, oy, col) in enumerate([
        (1, -3, fol[2]), (2, -4, fol[3]), (3, -5, grn[3]),
        (4, -6, grn[4]), (5, -5, fol[3]), (3, -6, grn[5]), (2, -3, fol[1]),
    ]):
        if not tall and step >= 5:
            continue
        c.px(cx + ox, cy + oy, col)


def make_crp_carrot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=9, y_bot=29, two_ridges=True, seed=2)

    # Back mound row (4 feathery carrot plants)
    for bx, by in [(9, 12), (19, 11), (29, 12), (39, 11)]:
        draw_carrot_plant(c, bx, by, tall=True)

    # Front mound row (3 upright carrots + 1 freshly pulled diagonal carrot on right ridge)
    for fx, fy in [(10, 22), (20, 23), (30, 22)]:
        draw_carrot_plant(c, fx, fy, tall=True)

    # Hero storytelling detail: 1 freshly loosened whole carrot resting diagonally on front-right mound
    aka = R["aka"]
    ora = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    sol = R["soil"]
    c.line(36, 25, 42, 27, sol[0])  # shadow under pulled carrot
    # Tapered conical orange root from shoulder (37,23) down-right to tip (43,26)
    c.rect(36, 22, 38, 24, aka[5])
    c.px(36, 22, ora[5])
    c.rect(39, 23, 40, 25, aka[5])
    c.px(39, 23, aka[6])
    c.px(40, 25, aka[3])
    c.px(41, 24, aka[4])
    c.px(41, 25, aka[3])
    c.px(42, 25, aka[4])
    c.px(43, 26, aka[3])
    # Leafy green top tuft pointing up-left from (36,22)
    for ox, oy, col in [
        (35, 21, grn[2]), (34, 20, grn[4]), (33, 19, grn[5]), (35, 19, grn[4]),
        (36, 18, grn[5]), (34, 21, fol[3]), (33, 21, grn[4]),
    ]:
        c.px(ox, oy, col)

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-crp-radish (3x2 = 48x32, Class B)
# Neat garden rows of plump red-and-white radishes with lush green leaves.
# ---------------------------------------------------------------------------
def draw_radish_bulb(c: Canvas, cx: int, cy: int, altari: bool = False) -> None:
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    grn = R["green"]
    fol = R["foliage"]
    sol = R["soil"]

    # Soil dimple shadow
    c.hline(cx - 3, cx + 3, cy + 2, sol[0])

    if altari:
        # Plump Korean altari / chonggak style radish: white lower waist + ruby upper crown
        c.rect(cx - 2, cy - 2, cx + 2, cy + 2, red[0])
        # Crisp white lower half emerging from soil
        c.hline(cx - 1, cx + 1, cy + 2, whi[4])
        c.hline(cx - 2, cx + 1, cy + 1, whi[5])
        c.px(cx - 1, cy + 1, whi[6])
        c.px(cx + 2, cy + 1, whi[3])
        # Blush transition band
        c.hline(cx - 2, cx + 1, cy, pnk[4])
        c.px(cx + 2, cy, red[2])
        # Ruby-crimson upper shoulder
        c.hline(cx - 2, cx + 1, cy - 1, red[3])
        c.hline(cx - 1, cx + 1, cy - 2, red[4])
        c.px(cx - 1, cy - 2, pnk[5])  # wet specular highlight
    else:
        # Classic round scarlet-and-white globe radish
        c.ellipse(cx, cy, 3.0, 2.5, red[0])
        # White root bottom crescent
        c.hline(cx - 1, cx + 1, cy + 2, whi[5])
        c.px(cx - 1, cy + 2, whi[6])
        c.hline(cx - 2, cx + 1, cy + 1, pnk[4])
        c.px(cx - 1, cy + 1, whi[5])
        # Glossy crimson upper globe
        c.hline(cx - 2, cx + 1, cy, red[3])
        c.hline(cx - 2, cx + 1, cy - 1, red[4])
        c.px(cx + 2, cy, red[1])
        c.px(cx - 1, cy - 1, pnk[5])  # crisp 1px gloss

    # Lush spoon-shaped green radish leaf rosette arching left, center, right
    # Left spoon leaf
    c.px(cx - 1, cy - 3, grn[2])
    c.rect(cx - 4, cy - 5, cx - 2, cy - 4, grn[4])
    c.px(cx - 3, cy - 6, grn[5])
    c.px(cx - 4, cy - 4, fol[3])
    # Center upright leaf
    c.vline(cx, cy - 6, cy - 3, grn[3])
    c.px(cx, cy - 7, grn[5])
    c.px(cx + 1, cy - 6, grn[4])
    # Right spoon leaf
    c.px(cx + 1, cy - 3, fol[2])
    c.rect(cx + 2, cy - 5, cx + 4, cy - 4, fol[4])
    c.px(cx + 3, cy - 5, grn[4])
    c.px(cx + 4, cy - 4, fol[2])


def make_crp_radish() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=9, y_bot=29, two_ridges=True, stone_curb=True, seed=3)

    # Back row (4 neat radishes)
    for idx, (bx, by) in enumerate([(9, 12), (19, 11), (29, 12), (39, 11)]):
        draw_radish_bulb(c, bx, by, altari=(idx % 2 == 1))

    # Front row (4 plump foreground radishes, alternating globe & altari)
    for idx, (fx, fy) in enumerate([(10, 22), (20, 23), (30, 22), (39, 23)]):
        draw_radish_bulb(c, fx, fy, altari=(idx % 2 == 0))

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-crp-melon (3x2 = 48x32, Class B)
# Sprawling vine patch bearing big dark-striped watermelons and golden cantaloupes.
# ---------------------------------------------------------------------------
def draw_watermelon(c: Canvas, cx: int, cy: int, rx: float, ry: float) -> None:
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    sol = R["soil"]
    strw = R["straw"]

    # Heavy ground shadow
    c.ellipse(cx + 1, cy + 2, rx + 0.4, ry * 0.85, sol[0])
    # Outer dark emerald contour
    c.ellipse(cx, cy, rx + 0.6, ry + 0.6, fol[0])
    # Base melon sphere shading
    c.ellipse(cx, cy, rx, ry, fol[3])
    c.ellipse(cx + 0.6, cy + 0.8, rx * 0.85, ry * 0.72, fol[2])
    c.ellipse(cx - 0.8, cy - 0.9, rx * 0.72, ry * 0.65, grn[4])
    c.ellipse(cx - 1.2, cy - 1.3, rx * 0.42, ry * 0.38, grn[5])

    # Curved dark-forest tiger stripes wrapping 3D melon contour
    irx = int(rx)
    iry = int(ry)
    for sx_off in (-irx + 2, 0, irx - 2):
        for dy in range(-iry + 1, iry):
            bend = -1 if abs(dy) >= iry - 1 and sx_off < 0 else (1 if abs(dy) >= iry - 1 and sx_off > 0 else 0)
            px = cx + sx_off + bend
            py = cy + dy
            dx_n = (px - cx) / max(rx, 0.1)
            dy_n = (py - cy) / max(ry, 0.1)
            if dx_n * dx_n + dy_n * dy_n <= 0.92:
                c.px(px, py, fol[1] if dy < 0 else fol[0])
                if dy % 2 == 0 and abs(dx_n) < 0.7:
                    c.px(px + (1 if sx_off <= 0 else -1), py, fol[1])

    # Glossy sun highlight & curly stem pigtail
    c.px(cx - 2, cy - 2, mid[7])
    c.px(cx - 1, cy - 2, grn[5])
    c.px(cx - irx, cy - 1, strw[4])
    c.px(cx - irx - 1, cy - 2, strw[3])


def draw_cantaloupe(c: Canvas, cx: int, cy: int, rx: float, ry: float) -> None:
    cha = R["cha"]
    ora = R["orange"]
    yel = R["yellow"]
    strw = R["straw"]
    mid = R["midori"]
    sol = R["soil"]

    c.ellipse(cx + 1, cy + 2, rx + 0.4, ry * 0.85, sol[0])
    # Warm golden-ochre outer contour
    c.ellipse(cx, cy, rx + 0.6, ry + 0.6, cha[2])
    c.ellipse(cx, cy, rx, ry, ora[3])
    c.ellipse(cx + 0.6, cy + 0.8, rx * 0.8, ry * 0.7, cha[5])
    c.ellipse(cx - 0.7, cy - 0.8, rx * 0.72, ry * 0.65, yel[3])
    c.ellipse(cx - 1.0, cy - 1.2, rx * 0.45, ry * 0.4, yel[4])

    # Corky pale netting lattice & sage-gold melon rib sutures
    irx = int(rx)
    iry = int(ry)
    for dy in range(-iry + 1, iry):
        for dx in range(-irx + 1, irx):
            if (dx * dx) / (rx * rx) + (dy * dy) / (ry * ry) <= 0.82:
                if (dx + dy) % 2 == 0 and dx % 2 == 0:
                    c.px(cx + dx, cy + dy, yel[5] if (dx + dy < 0) else strw[4])
                elif dx == 0:
                    c.px(cx + dx, cy + dy, mid[5] if dy < 0 else cha[4])
    c.px(cx - 1, cy - 2, yel[5])


def make_crp_melon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=7, y_bot=29, two_ridges=False, warm_straw=True, seed=4)

    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]

    # Sprawling winding melon vines across the straw-mulched patch
    vine_pts = [
        (5, 14), (9, 12), (14, 13), (19, 15), (24, 14), (29, 12), (35, 14), (41, 16),
        (8, 22), (16, 23), (22, 20), (27, 22), (37, 23), (42, 21),
    ]
    for i in range(6):
        x0, y0 = vine_pts[i]
        x1, y1 = vine_pts[i + 1]
        c.line(x0, y0, x1, y1, fol[2])
    c.line(18, 15, 25, 22, grn[2])
    c.line(28, 13, 33, 20, grn[2])

    # Broad lobed melon leaves scattered around vines (breaking top & side bed edges)
    leaf_spots = [
        (7, 10), (17, 9), (28, 8), (41, 10),
        (6, 20), (21, 17), (25, 25), (41, 23),
    ]
    for lx, ly in leaf_spots:
        c.ellipse(lx, ly, 2.8, 2.1, fol[1])
        c.ellipse(lx - 0.3, ly - 0.3, 2.1, 1.5, grn[3])
        c.px(lx - 1, ly - 1, grn[4])
        c.px(lx, ly - 1, grn[5])

    # Tiny yellow 5-petal melon blossoms on vines
    for fx, fy in [(18, 13), (27, 16), (40, 18), (7, 16)]:
        c.px(fx, fy, yel[4])
        c.px(fx - 1, fy, yel[5])
        c.px(fx + 1, fy, yel[4])
        c.px(fx, fy - 1, yel[5])

    # Back-row fruits (smaller 3/4 depth): golden cantaloupe + striped watermelon
    draw_cantaloupe(c, 23, 11, 3.8, 3.2)
    draw_watermelon(c, 35, 12, 4.8, 3.9)

    # Foreground hero fruits: big plump striped watermelon + netted golden cantaloupe
    draw_watermelon(c, 14, 20, 5.8, 4.6)
    draw_cantaloupe(c, 32, 21, 4.6, 3.9)

    # One foreground vine leaf & tendril overlapping front soil lip
    c.ellipse(22, 26, 2.4, 1.7, fol[1])
    c.ellipse(22, 26, 1.7, 1.1, grn[4])
    c.px(24, 27, grn[3])
    c.px(25, 28, grn[4])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-crp-pepper (3x2 = 48x32, Class B)
# Staked summer pepper plants laden with glossy crimson and sunny yellow bell peppers.
# ---------------------------------------------------------------------------
def draw_bell_pepper(c: Canvas, x: int, y: int, is_red: bool) -> None:
    """Draw a blocky 3-lobed glossy bell pepper (4x5 px) with green calyx."""
    grn = R["green"]
    if is_red:
        red = R["red"]
        pnk = R["pink"]
        out, shd, mid_c, lit, gls = red[0], red[1], red[3], red[4], pnk[5]
    else:
        cha = R["cha"]
        ora = R["orange"]
        yel = R["yellow"]
        out, shd, mid_c, lit, gls = cha[3], ora[3], yel[3], yel[4], yel[5]

    # Blocky 3-lobed bell body (x-1..x+2, y..y+3)
    c.rect(x - 1, y, x + 2, y + 3, out)
    c.rect(x - 1, y, x + 1, y + 2, mid_c)
    c.px(x - 1, y, lit)
    c.px(x, y, lit)
    c.px(x - 1, y + 1, lit)
    c.px(x - 1, y + 1, gls)  # glossy bell sheen
    c.px(x + 1, y + 2, shd)
    # Bottom 2-lobe dimple
    c.px(x - 1, y + 3, mid_c)
    c.px(x + 1, y + 3, shd)
    # Green calyx cap & short stem
    c.hline(x, x + 1, y - 1, grn[4])
    c.px(x, y - 2, grn[2])


def make_crp_pepper() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=12, y_bot=29, two_ridges=True, seed=5)

    fol = R["foliage"]
    grn = R["green"]
    strw = R["straw"]
    cha = R["cha"]
    whi = R["white"]
    sol = R["soil"]

    # 4 staked summer pepper plants across the bed
    plants = [
        (8, 22, [(6, 17, True), (10, 18, False)]),
        (19, 23, [(17, 18, False), (21, 17, True)]),
        (29, 22, [(27, 17, True), (31, 18, False)]),
        (40, 23, [(38, 18, False), (41, 17, True)]),
    ]

    for sx, base_y, peppers in plants:
        # Base soil shadow
        c.ellipse(sx + 1, base_y + 1, 4.5, 2.2, sol[0])

        # Upright wooden/bamboo garden stake (protruding clearly at top y=2..4 & base)
        c.vline(sx, 2, base_y + 1, cha[2])
        c.vline(sx + 1, 2, base_y + 1, strw[4])
        c.px(sx + 1, 2, strw[5])

        # Lower woody main stem beside stake
        c.vline(sx - 1, base_y - 5, base_y, fol[1])

        # Tiered 3/4 bushy pepper canopy (y=5..17)
        c.ellipse(sx, 12, 5.2, 5.0, fol[0])
        c.ellipse(sx, 12, 4.5, 4.3, fol[2])
        # Upper sunlit leaf clusters
        c.ellipse(sx - 1.2, 9.5, 3.3, 2.8, grn[3])
        c.ellipse(sx + 1.5, 10.5, 2.8, 2.5, fol[3])
        c.ellipse(sx - 1.5, 8.5, 2.2, 1.8, grn[4])
        c.px(sx - 2, 8, grn[5])
        c.px(sx + 1, 9, grn[4])

        # Re-expose top tip of bamboo stake + hemp twine tie around stem at y=11
        c.vline(sx, 2, 6, cha[2])
        c.vline(sx + 1, 2, 6, strw[4])
        c.hline(sx - 1, sx + 1, 11, strw[5])

        # Tiny white pepper flower bud near top canopy
        c.px(sx + 2, 8, whi[6])
        c.px(sx + 3, 8, whi[4])

        # Hang glossy crimson & sunny yellow bell peppers clearly in front/under leaves
        for px, py, is_red in peppers:
            draw_bell_pepper(c, px, py, is_red=is_red)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-crp-eggplt (3x2 = 48x32, Class B)
# Bushy dark-green eggplant rows hung with shiny deep-violet eggplants.
# ---------------------------------------------------------------------------
def draw_eggplant_fruit(c: Canvas, x: int, y: int, curve_dir: int = 1) -> None:
    """Draw a shiny deep-violet curved teardrop eggplant (4x7 px) with green star calyx."""
    cha = R["cha"]
    aka = R["aka"]
    pnk = R["pink"]
    rft = R["rooftile"]
    nav = R["navy"]
    grn = R["green"]
    fol = R["foliage"]

    # Curved club/teardrop fruit body (y..y+5)
    # Upper neck (y..y+1)
    c.rect(x, y, x + 2, y + 2, cha[0])
    c.px(x, y + 1, rft[1])
    c.px(x + 1, y + 1, pnk[1])
    # Plump lower bulb (y+2..y+5), shifted by curve_dir
    bx = x + (0 if curve_dir >= 0 else -1)
    c.rect(bx, y + 2, bx + 3, y + 5, cha[0])
    c.px(bx, y + 5, None)  # round bottom-left corner
    # Rich aubergine purple shading
    c.rect(bx + 1, y + 2, bx + 2, y + 4, rft[1])
    c.px(bx + 2, y + 3, nav[1])
    c.px(bx + 2, y + 4, aka[0])
    c.px(bx + 1, y + 5, pnk[0])
    c.px(bx + 2, y + 5, cha[0])
    # Signature glossy top-left aubergine specular streak
    c.px(bx + 1, y + 2, pnk[3])
    c.px(bx + 1, y + 3, pnk[5])
    c.px(bx, y + 3, pnk[2])

    # Crisp green star-shaped calyx cap gripping top of fruit
    c.hline(x, x + 2, y, grn[3])
    c.px(x, y - 1, grn[4])
    c.px(x + 1, y - 1, grn[3])
    c.px(x + 2, y + 1, fol[3])


def make_crp_eggplt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=12, y_bot=29, two_ridges=True, seed=6)

    fol = R["foliage"]
    tea = R["teal"]
    mid = R["midori"]
    grn = R["green"]
    pnk = R["pink"]
    rft = R["rooftile"]
    nav = R["navy"]
    yel = R["yellow"]
    sol = R["soil"]
    wod = R["wood"]

    # 3 broad, velvety dark-green & purple-stemmed eggplant bushes
    bushes = [
        (10, 22, [(6, 17, -1), (12, 18, 1)]),
        (24, 23, [(20, 18, -1), (26, 17, 1), (23, 12, 1)]),
        (38, 22, [(34, 17, -1), (40, 18, 1)]),
    ]

    for bx, base_y, fruits in bushes:
        c.ellipse(bx + 1, base_y + 2, 5.5, 2.5, sol[0])

        # Short sturdy dark-wood support stake & violet main stem
        c.vline(bx - 1, 5, base_y, wod[2])
        c.vline(bx, base_y - 6, base_y, rft[1])

        # Broad lobed dark-green eggplant foliage canopy (velvety deep blue-green tones)
        c.ellipse(bx, 12, 6.2, 5.8, fol[0])
        c.ellipse(bx - 2, 12, 4.2, 4.2, fol[1])
        c.ellipse(bx + 2, 13, 4.0, 4.0, tea[1])
        c.ellipse(bx - 1, 9.5, 4.5, 3.6, fol[2])
        # Sunlit top leaf lobes
        c.ellipse(bx - 2, 8.5, 2.8, 2.2, fol[3])
        c.ellipse(bx + 1.5, 9.5, 2.6, 2.0, tea[2])
        c.px(bx - 3, 8, mid[5])
        c.px(bx - 2, 8, grn[4])
        c.px(bx + 2, 9, fol[4])

        # Characteristic purple leaf-vein ribs on broad eggplant leaves
        c.px(bx - 2, 10, rft[2])
        c.px(bx - 1, 11, pnk[1])
        c.px(bx + 2, 11, rft[2])

        # Charming lavender-violet star eggplant blossom with yellow stamen
        c.px(bx + 3, 8, nav[5])
        c.px(bx + 4, 9, nav[5])
        c.px(bx + 2, 9, pnk[3])
        c.px(bx + 3, 9, yel[4])

        # Hang shiny deep-violet eggplants prominently
        for fx, fy, cdir in fruits:
            draw_eggplant_fruit(c, fx, fy, curve_dir=cdir)

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-crp-beans (3x3 = 48x48, Class B)
# Tall A-frame bamboo trellis climbed by flowering green bean vines.
# ---------------------------------------------------------------------------
def draw_bamboo_line(c: Canvas, x0: int, y0: int, x1: int, y1: int, front: bool = True) -> None:
    strw = R["straw"]
    yel = R["yellow"]
    cha = R["cha"]
    dark_c = cha[2] if front else strw[0]
    lit_c = yel[4] if front else strw[2]
    node_c = strw[5] if front else strw[3]

    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t)
        c.px(x, y, dark_c)
        if abs(y1 - y0) >= abs(x1 - x0):
            # Mostly vertical pole: 2px thick (shadow left/right + sunlit cane face)
            c.px(x + 1, y, node_c if (i % 7 == 0) else lit_c)
        else:
            # Mostly horizontal rail: 2px thick (sunlit top + shaded underside)
            c.px(x, y - 1, node_c if (i % 8 == 0) else lit_c)


def make_crp_beans() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    # Raised 3/4 double-ridge soil bed at base of 48x48 frame (y=33..45)
    draw_mounded_bed(c, x0=3, x1=44, y_top=33, y_bot=45, two_ridges=True, seed=7)

    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    strw = R["straw"]
    yel = R["yellow"]
    cha = R["cha"]
    wod = R["wood"]
    whi = R["white"]
    pnk = R["pink"]

    # 1) Rear A-frame bamboo legs (planted in back soil ridge y=36, leaning forward to ridgepole y=6)
    rear_poles = [
        (12, 36, 9, 6),
        (22, 36, 19, 6),
        (31, 36, 28, 6),
        (41, 36, 38, 6),
    ]
    for rx0, ry0, rx1, ry1 in rear_poles:
        draw_bamboo_line(c, rx0, ry0, rx1, ry1, front=False)
    # Rear horizontal stabilizer rail (visible in hollow interior at y=22)
    c.hline(10, 40, 22, strw[1])
    c.hline(10, 40, 21, strw[2])

    # 2) Front A-frame bamboo poles (planted in front soil ridge y=42, angling up to ridgepole y=5)
    front_poles = [
        (6, 42, 9, 4),
        (17, 42, 19, 4),
        (27, 42, 28, 4),
        (38, 42, 38, 4),
    ]
    # Horizontal bamboo cross-lattice rails on front slope (leaving airy open lattice squares!)
    for ry, lx, rx in [(15, 7, 40), (26, 5, 41), (35, 5, 41)]:
        c.hline(lx, rx, ry, cha[2])
        c.hline(lx, rx, ry - 1, strw[4])

    for fx0, fy0, fx1, fy1 in front_poles:
        draw_bamboo_line(c, fx0, fy0, fx1, fy1, front=True)

    # Top bamboo ridgepole spanning full width with rustic protruding tips (x=4..43, y=5..6)
    c.hline(4, 43, 6, cha[2])
    c.hline(4, 43, 5, yel[4])
    for nx in range(8, 42, 7):
        c.px(nx, 5, strw[5])

    # Dark hemp twine X-lashings at ridgepole & rail intersections
    for tx in (9, 19, 28, 38):
        c.rect(tx, 5, tx + 1, 6, wod[1])
        c.px(tx, 5, strw[3])

    # 3) Climbing flowering green bean vines spiraling up poles & draping top ridge
    # Keep ~35% of bamboo lattice visible so the A-frame structure reads unmistakably!
    vine_clusters = [
        # Left pole vine spiral
        (7, 38, 3.0, 2.5), (8, 32, 3.2, 2.8), (8, 25, 3.5, 3.0), (9, 18, 3.6, 3.0), (9, 11, 3.8, 2.8),
        # Second pole vine spiral
        (18, 39, 3.0, 2.4), (18, 31, 3.4, 2.8), (19, 23, 3.8, 3.2), (19, 15, 3.6, 3.0), (19, 8, 4.2, 2.8),
        # Third pole vine spiral
        (28, 38, 3.0, 2.5), (28, 30, 3.3, 2.6), (28, 20, 3.6, 3.0), (28, 12, 3.8, 3.0), (28, 7, 4.0, 2.6),
        # Right pole vine spiral
        (39, 39, 3.0, 2.5), (39, 29, 3.4, 2.8), (38, 19, 3.6, 3.0), (38, 10, 3.6, 2.8),
        # Lush bridging garlands along top ridge & middle cross-rail
        (14, 7, 3.6, 2.4), (24, 7, 3.6, 2.4), (33, 8, 3.5, 2.4),
        (13, 24, 3.0, 2.2), (33, 25, 3.2, 2.2),
    ]
    for vx, vy, vrx, vry in vine_clusters:
        c.ellipse(vx, vy, vrx + 0.5, vry + 0.5, fol[0])
        c.ellipse(vx, vy, vrx, vry, fol[2])
        c.ellipse(vx - 0.6, vy - 0.6, vrx * 0.68, vry * 0.65, grn[3])
        c.px(int(vx - 1), int(vy - 1), grn[4])
        if vy <= 16:
            c.px(int(vx - 1), int(vy - 2), grn[5])

    # Dangling slender green bean pods (crisp bright spring green hanging vertically!)
    bean_pods = [
        (11, 13, 4), (12, 14, 4), (15, 9, 4), (21, 17, 5), (22, 18, 4),
        (25, 9, 4), (30, 14, 5), (31, 15, 4), (35, 27, 4), (14, 26, 4),
        (20, 33, 4), (37, 21, 5),
    ]
    for px, py, plen in bean_pods:
        for dy in range(plen):
            bend = 1 if dy == plen - 1 else 0
            c.px(px + bend, py + dy, mid[6] if dy < 2 else grn[4])
            c.px(px + bend + 1, py + dy, fol[2])

    # Delicate white & blush-pink sweet bean blossoms dotting the vines
    blossoms = [
        (8, 16, True), (14, 6, False), (19, 13, True), (23, 21, False),
        (29, 10, True), (34, 8, False), (38, 16, True), (17, 29, False),
    ]
    for bx, by, is_white in blossoms:
        main_col = whi[6] if is_white else pnk[5]
        sub_col = pnk[4] if is_white else pnk[3]
        c.px(bx, by, main_col)
        c.px(bx + 1, by, sub_col)
        c.px(bx, by - 1, main_col)

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-crp-potato (3x2 = 48x32, Class B)
# Dug earthen furrow showing freshly unearthed golden potatoes beside a wicker basket.
# ---------------------------------------------------------------------------
def draw_potato_tuber(c: Canvas, cx: int, cy: int, big: bool = True) -> None:
    cha = R["cha"]
    yel = R["yellow"]
    sol = R["soil"]

    if big:
        c.rect(cx - 2, cy - 1, cx + 2, cy + 1, cha[2])
        c.px(cx - 2, cy - 1, sol[1])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, cha[6])
        c.px(cx - 1, cy - 1, yel[4])
        c.px(cx, cy - 1, yel[5])
        c.px(cx + 1, cy, cha[5])
        c.px(cx, cy + 1, cha[4])
        c.px(cx + 1, cy - 1, cha[3])  # tiny potato eye dimple
    else:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, cha[3])
        c.px(cx - 1, cy - 1, yel[4])
        c.px(cx, cy - 1, yel[5])
        c.px(cx, cy, cha[6])
        c.px(cx + 1, cy + 1, cha[2])


def make_crp_potato() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    stl = R["steel"]
    wod = R["wood"]

    # 1) Left-to-center tilled & freshly dug potato ridge (x=2..32, y=9..29)
    draw_mounded_bed(c, x0=2, x1=33, y_top=9, y_bot=29, two_ridges=False, seed=8)

    # Excavated dark moist trench pit across center-front (x=8..28, y=16..25)
    c.ellipse(18, 21, 10.5, 4.6, cha[3])  # heaped loose dirt rim around pit
    c.ellipse(18, 19, 9.8, 3.8, sol[4])   # sunlit back dirt lip
    c.ellipse(18, 21, 8.8, 3.5, sol[1])   # deep moist dug pit
    c.ellipse(18, 21.5, 7.5, 2.5, sol[0])

    # Unharvested leafy green potato haulm plants on upper-left mound (x=5..17, y=4..15)
    for px, py in [(9, 10), (16, 9)]:
        c.ellipse(px, py, 4.2, 3.4, fol[0])
        c.ellipse(px, py, 3.5, 2.8, fol[2])
        c.ellipse(px - 0.8, py - 0.8, 2.4, 1.9, grn[3])
        c.px(px - 1, py - 2, grn[4])
        c.px(px, py - 2, grn[5])
        c.px(px + 2, py - 1, fol[4])
    # Tiny white potato blossom on back plant
    c.px(16, 6, R["white"][6])
    c.px(17, 6, yel[4])

    # Small hand garden digging fork resting beside trench (x=23..29, y=8..14)
    c.line(23, 8, 26, 11, cha[5])   # wooden handle
    c.px(23, 8, cha[3])
    c.line(26, 11, 29, 14, stl[4])  # steel fork prongs
    c.px(28, 15, stl[5])
    c.px(29, 13, stl[3])

    # Freshly unearthed golden potatoes scattered inside & on lip of dug furrow!
    for tx, ty, is_big in [
        (11, 20, True), (15, 22, True), (19, 19, False),
        (22, 22, True), (25, 20, False), (13, 25, False), (20, 25, True),
    ]:
        draw_potato_tuber(c, tx, ty, big=is_big)

    # 2) Right foreground: Brimming 3/4 woven wicker harvest basket (x=31..45, y=12..29)
    # Ground shadow under basket
    c.ellipse(39, 28, 7.2, 2.6, wod[0])

    # Woven tapered cylindrical basket body (x=32..44, y=18..28)
    for y in range(18, 29):
        inward = 1 if y >= 26 else (2 if y == 28 else 0)
        lx = 32 + inward
        rx = 44 - inward
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 28:
                c.px(x, y, cha[1])
            else:
                # Basketweave alternating checkerboard pattern shaded left-to-right (3/4 cylinder!)
                checker = ((x + y) % 2 == 0)
                if x <= 35:
                    col = cha[6] if checker else cha[4]
                elif x <= 40:
                    col = cha[5] if checker else cha[3]
                else:
                    col = cha[4] if checker else cha[2]
                c.px(x, y, col)

    # Overflowing golden potato heap crowning the basket top (y=12..18)
    for tx, ty, is_big in [
        (36, 15, True), (40, 15, True), (38, 13, True),
        (34, 16, False), (42, 16, False), (38, 16, True),
    ]:
        draw_potato_tuber(c, tx, ty, big=is_big)

    # Braided 3/4 oval wicker basket rim & side ear handles (wrapping front at y=18..19)
    c.hline(32, 44, 18, cha[2])
    c.hline(33, 43, 18, strw[4])
    c.hline(34, 42, 19, cha[5])
    c.px(33, 17, cha[5])
    c.px(43, 17, cha[4])
    # Side wicker loop handles
    c.vline(31, 18, 20, cha[4])
    c.px(31, 17, strw[4])
    c.vline(45, 18, 20, cha[2])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-crp-onion (3x2 = 48x32, Class B)
# Tidy rows of upright green scallion stalks and pale golden onion bulbs.
# ---------------------------------------------------------------------------
def draw_scallion_clump(c: Canvas, cx: int, cy: int) -> None:
    whi = R["white"]
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    sol = R["soil"]

    # Hilled soil collar around blanched white scallion base
    c.hline(cx - 2, cx + 2, cy + 1, sol[0])
    c.px(cx - 2, cy, sol[3])
    c.px(cx + 2, cy, sol[2])

    # Crisp blanched white lower stalks (2 twin stems)
    for sx, h_off in [(cx - 1, 0), (cx + 1, 1)]:
        c.vline(sx, cy - 2, cy, whi[5] if sx < cx else whi[4])
        c.px(sx, cy - 2, whi[6] if sx < cx else whi[5])
        # Pale lime transition node
        c.px(sx, cy - 3, grn[5])

    # Upright hollow blue-green tubular scallion blades forking gracefully in Y-shapes
    # Left stalk blades
    c.vline(cx - 1, cy - 7, cy - 4, grn[3])
    c.px(cx - 2, cy - 8, grn[4])
    c.px(cx - 3, cy - 9, grn[5])
    c.px(cx - 1, cy - 8, tea[3])
    c.px(cx, cy - 9, tea[4])
    # Right stalk blades
    c.vline(cx + 1, cy - 6, cy - 4, fol[3])
    c.px(cx + 1, cy - 7, tea[3])
    c.px(cx + 2, cy - 8, grn[4])
    c.px(cx + 3, cy - 7, fol[3])


def draw_onion_bulb(c: Canvas, cx: int, cy: int, bent_top: bool = False) -> None:
    cha = R["cha"]
    ora = R["orange"]
    yel = R["yellow"]
    strw = R["straw"]
    tea = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    sol = R["soil"]

    # Soil dimple shadow
    c.hline(cx - 3, cx + 3, cy + 2, sol[0])

    # Plump papery golden-amber onion bulb sitting 2/3 above soil
    c.ellipse(cx, cy, 2.8, 2.2, cha[2])
    c.rect(cx - 2, cy - 1, cx + 1, cy + 1, cha[6])
    c.px(cx + 2, cy, cha[4])
    c.px(cx - 1, cy - 1, yel[4])
    c.px(cx - 2, cy, yel[3])
    c.px(cx, cy - 1, yel[5])      # crisp papery sheen
    c.px(cx, cy, ora[4])          # vertical papery tunic rib
    c.px(cx - 1, cy + 1, strw[4])

    # Tubular blue-green onion shoots above dry neck
    c.px(cx, cy - 2, strw[4])
    c.vline(cx, cy - 6, cy - 3, tea[3])
    c.px(cx - 1, cy - 5, grn[4])
    c.px(cx - 1, cy - 7, grn[5])
    if bent_top:
        # Classic ripening summer onion shoot gently folded over to the right
        c.px(cx + 1, cy - 6, tea[4])
        c.px(cx + 2, cy - 5, grn[4])
        c.px(cx + 3, cy - 4, fol[3])
    else:
        c.px(cx, cy - 7, tea[4])
        c.px(cx + 1, cy - 6, fol[3])


def make_crp_onion() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    draw_mounded_bed(c, x0=2, x1=45, y_top=10, y_bot=29, two_ridges=True, seed=9)

    sol = R["soil"]
    # Subtle cross-furrow divider between scallion bed (left) and golden onion bed (right)
    c.vline(23, 11, 27, sol[1])
    c.vline(24, 11, 27, sol[2])

    # Left half: 6 upright blanched-white & emerald-green scallion clumps (대파)
    for sx, sy in [(7, 13), (13, 12), (19, 13), (8, 23), (14, 24), (20, 23)]:
        draw_scallion_clump(c, sx, sy)

    # Right half: 6 plump papery golden onion bulbs (양파)
    for idx, (ox, oy) in enumerate([(28, 13), (34, 12), (40, 13), (28, 23), (34, 24), (40, 23)]):
        draw_onion_bulb(c, ox, oy, bent_top=(idx % 2 == 1))

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-crp-sprout (3x2 = 48x32, Class C, decal=true)
# Walkable tilled dark soil patch dotted with tiny twin green seedling sprouts.
# STRICT DECAL: Lies completely flat on ground — no vertical box wall, no cast drop shadow.
# ---------------------------------------------------------------------------
def draw_tiny_sprout(c: Canvas, x: int, y: int, variant: int = 0) -> None:
    sol = R["soil"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]

    # Tiny moist root dimple in flat soil
    c.px(x, y + 1, sol[0])
    # 1px tender pale hypocotyl stem
    c.px(x, y, mid[6])
    # Tiny twin opposite cotyledon baby leaves lying low & walkable (3-4px span)
    if variant % 3 == 0:
        c.px(x - 1, y - 1, grn[5])
        c.px(x - 2, y - 1, grn[3])
        c.px(x + 1, y - 1, grn[4])
        c.px(x + 2, y, fol[3])
    elif variant % 3 == 1:
        c.px(x - 1, y, grn[4])
        c.px(x - 1, y - 1, grn[5])
        c.px(x + 1, y - 1, grn[4])
        c.px(x + 1, y, fol[3])
    else:
        c.px(x - 1, y - 1, mid[6])
        c.px(x - 2, y, grn[3])
        c.px(x + 1, y - 1, grn[5])
        c.px(x + 2, y - 1, grn[3])


def make_crp_sprout() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    stn = R["stone"]

    # Flat walkable raked dark humus patch (x=2..45, y=3..28) with organic feathered edges
    for y in range(3, 29):
        dy_edge = min(y - 3, 28 - y)
        taper = 0
        if dy_edge == 0:
            taper = 6
        elif dy_edge == 1:
            taper = 3
        elif dy_edge == 2:
            taper = 1

        # Gentle scalloped edge indentations between the 3 raked seedbed strips
        if y in (11, 19):
            taper = max(taper, 2)

        lx = 2 + taper + ((y * 3) % 2)
        rx = 45 - taper - ((y * 5) % 2)
        for x in range(lx, rx + 1):
            if dy_edge == 0 and (x % 4 == 0):
                continue
            # Soft feathered flat border (no thick drop shadow!)
            if x == lx or x == rx or y == 3 or y == 28:
                col = sol[1] if ((x + y) % 2 == 0) else ear[0]
            elif y in (11, 19):
                # Shallow raked furrow groove between the 3 flat seed rows
                col = sol[0] if (x % 3 != 0) else sol[1]
            elif y in (6, 14, 22):
                # Slightly sunlit raked crown of each flat seedbed strip
                col = sol[3] if ((x + y) % 3 != 0) else ear[2]
            else:
                # Moist dark tilled seedbed soil
                col = sol[2] if ((x * 5 + y) % 4 != 0) else sol[1]
            c.px(x, y, col)

    # Fine raked humus crumbs & tiny flat pebbles
    for sx, sy, col in [
        (7, 5, sol[4]), (15, 9, cha[2]), (24, 5, ear[3]), (33, 9, sol[4]), (40, 6, stn[3]),
        (9, 13, ear[3]), (19, 17, sol[4]), (29, 13, cha[2]), (38, 17, stn[4]),
        (8, 25, stn[3]), (17, 21, sol[4]), (26, 26, ear[3]), (36, 21, sol[4]), (41, 25, cha[2]),
    ]:
        if c.get_a(sx, sy) == 255:
            c.px(sx, sy, col)

    # 3 tidy rows x 5 tiny twin green seedling sprouts (15 sprouts total)
    row_ys = [7, 15, 23]
    col_xs = [8, 16, 24, 32, 40]
    idx = 0
    for r_i, ry in enumerate(row_ys):
        for c_i, rx in enumerate(col_xs):
            jx = rx + ((r_i + c_i) % 2) - (r_i % 2)
            jy = ry + ((c_i % 2) if r_i == 1 else 0)
            draw_tiny_sprout(c, jx, jy, variant=idx)
            idx += 1

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-crp-cabbage", 3, 2, "Class B", make_crp_cabbage),
    ("fm-w01-crp-carrot", 3, 2, "Class B", make_crp_carrot),
    ("fm-w01-crp-radish", 3, 2, "Class B", make_crp_radish),
    ("fm-w01-crp-melon", 3, 2, "Class B", make_crp_melon),
    ("fm-w01-crp-pepper", 3, 2, "Class B", make_crp_pepper),
    ("fm-w01-crp-eggplt", 3, 2, "Class B", make_crp_eggplt),
    ("fm-w01-crp-beans", 3, 3, "Class B", make_crp_beans),
    ("fm-w01-crp-potato", 3, 2, "Class B", make_crp_potato),
    ("fm-w01-crp-onion", 3, 2, "Class B", make_crp_onion),
    ("fm-w01-crp-sprout", 3, 2, "Class C (decal)", make_crp_sprout),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley Crops, Orchard & Greenhouse - Batch fm01_b01 Spring/Summer Crop Beds (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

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
