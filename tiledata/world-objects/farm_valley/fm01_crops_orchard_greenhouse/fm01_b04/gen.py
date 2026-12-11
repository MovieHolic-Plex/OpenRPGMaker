#!/usr/bin/env python3
"""1-Pass pixel-art generator for Farm Valley FM01 batch fm01_b04.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b04
Title: 유리 온실·화분·모종대·화원 소품 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked RGBA, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane 25-45% height + front elevation, top-left daylight)
"""
from __future__ import annotations

import json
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_clay_pot(c: Canvas, cx: int, y_top: int, w_rim: int, h_pot: int, ramp: list[RGBA], with_soil: bool = True) -> None:
    """Render a 3/4 tapered terracotta or glazed ceramic pot with rolled rim and round shading."""
    x0 = cx - w_rim // 2
    x1 = x0 + w_rim - 1
    # Rolled rim (2px tall)
    c.hline(x0, x1, y_top, ramp[1])
    if x1 - x0 >= 3:
        c.hline(x0 + 1, x1 - 1, y_top, ramp[5])
    c.hline(x0, x1, y_top + 1, ramp[2])
    if x1 - x0 >= 3:
        c.px(x0 + 1, y_top + 1, ramp[6] if len(ramp) > 6 else ramp[5])
        c.hline(x0 + 2, x1 - 1, y_top + 1, ramp[4])
    if with_soil and x1 - x0 >= 3:
        c.hline(x0 + 1, x1 - 1, y_top, R["soil"][1])
        c.px(x0 + 1, y_top, R["soil"][2])
    # Tapered lower body
    for dy in range(2, h_pot):
        y = y_top + dy
        inset = 1 if dy >= max(3, h_pot - 2) and (x1 - x0) >= 4 else 0
        bx0 = x0 + inset
        bx1 = x1 - inset
        if dy == h_pot - 1:
            c.hline(bx0, bx1, y, ramp[1])
        else:
            c.px(bx0, y, ramp[2])
            c.px(bx1, y, ramp[1])
            for x in range(bx0 + 1, bx1):
                rel = (x - bx0) / max(1, bx1 - bx0)
                if rel < 0.38:
                    c.px(x, y, ramp[5])
                elif rel < 0.72:
                    c.px(x, y, ramp[4])
                else:
                    c.px(x, y, ramp[3])


def draw_bloom_cluster(
    c: Canvas,
    points: list[tuple[int, int]],
    petal_ramp: list[RGBA],
    center_col: RGBA | None = None,
) -> None:
    """Paint crisp multi-shaded pixel flower heads."""
    for idx, (bx, by) in enumerate(points):
        c.px(bx - 1, by, petal_ramp[4])
        c.px(bx, by - 1, petal_ramp[5])
        c.px(bx + 1, by, petal_ramp[3])
        c.px(bx, by + 1, petal_ramp[2])
        if center_col is not None and idx % 2 == 0:
            c.px(bx, by, center_col)
        else:
            c.px(bx, by, petal_ramp[4])


# ---------------------------------------------------------------------------
# 1. fm-w01-gh-bench (3x2 = 48x32, Class A)
# 온실 목재 모종 트레이·화분 작업대
# Potting table lined with black seedling trays, terracotta pots, and hand trowel.
# ---------------------------------------------------------------------------
def make_gh_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    kur = R["kuro"]
    soi = R["soil"]
    aka = R["aka"]
    ora = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    stl = R["steel"]
    strw = R["straw"]
    cha = R["cha"]
    wht = R["white"]
    pav = R["pavement"]
    tea = R["teal"]
    mapl = R["maple"]

    # Back legs & slatted lower storage shelf (y=18..28)
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 27, wod[2])
        c.vline(lx, 18, 27, wod[1])
        c.vline(lx + 2, 18, 27, wod[1])

    # Lower slatted shelf (x=5..42, y=22..26)
    c.rect(5, 22, 42, 26, wod[1])
    c.rect(6, 22, 41, 25, wod[3])
    for sy in (22, 24):
        c.hline(6, 41, sy, ced[3])
    c.hline(6, 41, 23, dkw[1])  # slat shadow gap

    # Under-shelf items: open burlap soil sack (left) + spare terracotta pots & scoop (right)
    # Burlap potting soil bag (x=8..18, y=18..25)
    c.rect(8, 19, 18, 25, strw[1])
    c.rect(9, 20, 17, 24, strw[3])
    c.hline(9, 17, 20, strw[4])
    c.hline(9, 16, 19, soi[1])  # dark humus peeking out of bag mouth
    c.hline(10, 15, 19, soi[2])
    c.px(12, 22, grn[3])  # green leaf print on soil sack
    c.px(13, 22, grn[4])
    c.px(13, 23, grn[2])

    # Spare stacked mini pots & teal scoop on lower shelf right (x=28..38, y=19..25)
    draw_clay_pot(c, 31, 19, 5, 6, aka, with_soil=False)
    draw_clay_pot(c, 36, 20, 5, 5, ora, with_soil=False)
    c.rect(23, 22, 26, 24, tea[3])
    c.hline(23, 25, 22, tea[4])
    c.px(22, 23, tea[2])

    # Raised rear splash-board / tool lip along back of workbench (x=2..45, y=3..6)
    c.rect(2, 3, 45, 6, wod[1])
    c.hline(3, 44, 4, ced[5])
    c.hline(3, 44, 5, ced[3])
    c.vline(2, 4, 18, wod[1])
    c.vline(45, 4, 18, wod[1])

    # True 3/4 tabletop plane (x=2..45, y=6..15 -> 10px deep visible top surface)
    c.rect(3, 6, 44, 15, ced[4])
    c.hline(3, 44, 6, wod[3])  # back lip crease
    c.hline(3, 44, 7, ced[5])
    # Wood plank seams & subtle ash-oak grain
    for py in (10, 13):
        c.hline(3, 44, py, flw[2])
        c.hline(3, 44, py + 1, ced[5])
    for gx, gy in [(7, 8), (19, 9), (31, 8), (40, 12), (26, 14)]:
        c.px(gx, gy, flw[3])
    c.hline(3, 44, 15, ced[6])  # crisp sunlit front table edge

    # Front workbench apron fascia & center tool drawer (x=2..45, y=16..18)
    c.rect(2, 16, 45, 18, wod[1])
    c.rect(3, 16, 44, 17, flw[2])
    c.hline(3, 44, 16, flw[3])
    # Small center drawer face (x=20..27, y=16..18)
    c.frame(20, 16, 27, 18, wod[1])
    c.hline(21, 26, 17, ced[3])
    c.px(23, 17, cha[6])  # brass pull knob
    c.px(24, 17, cha[5])

    # Sturdy front corner legs (x=3..6 and x=41..44, y=18..29)
    for lx in (3, 41):
        c.rect(lx, 18, lx + 3, 29, wod[1])
        c.vline(lx + 1, 18, 28, ced[4])
        c.vline(lx + 2, 18, 28, flw[2])
        c.hline(lx + 1, lx + 2, 18, wod[2])

    # --- Tabletop Props ---
    # 1) Two black cellular plastic seedling propagation trays (x=5..14 and x=15..24, y=6..14)
    for tx0 in (5, 15):
        tx1 = tx0 + 9
        c.rect(tx0, 7, tx1, 14, kur[1])
        c.hline(tx0, tx1, 7, kur[4])   # top-left plastic tray rim highlight
        c.vline(tx0, 7, 14, kur[3])
        c.hline(tx0, tx1, 10, kur[3])  # middle divider rib
        c.hline(tx0, tx1, 14, kur[0])  # front base shadow of tray
        # 3x2 grid of dark soil cells + twin green cotyledon sprouts!
        for row_i, cy in enumerate((8, 11)):
            for col_i in range(3):
                cx0 = tx0 + 1 + col_i * 3
                c.rect(cx0, cy, cx0 + 1, cy + 1, soi[0])
                c.px(cx0, cy + 1, soi[1])
                # Crisp green twin seedling leaves rising 1-2px out of each cell
                sy = cy - 1
                c.px(cx0, sy, grn[5] if (col_i + row_i) % 2 == 0 else fol[6])
                c.px(cx0 + 1, sy, grn[3] if (col_i + row_i) % 2 == 0 else fol[4])
                if (col_i + tx0) % 2 == 1:
                    c.px(cx0, cy, grn[2])

    # Tiny white plastic plant-ID label sticking up in tray 1 (x=12..13, y=3..6)
    c.rect(12, 3, 13, 5, wht[6])
    c.px(13, 4, wht[3])
    c.px(12, 6, wht[4])

    # 2) Spilled potting soil pile + potted terracotta herb & tilted empty clay pot (x=25..37)
    # Spilled crumbly dark humus mound on tabletop (x=25..29, y=12..14)
    c.ellipse(27, 13.5, 2.5, 1.3, soi[1])
    c.px(26, 13, soi[2])
    c.px(27, 13, soi[3])
    c.px(29, 14, soi[0])

    # Freshly potted lush seedling in terracotta pot (cx=30, y=6..12)
    draw_clay_pot(c, 30, 6, 7, 7, aka, with_soil=True)
    # Young leafy basil/tomato plant rising to y=1..6
    c.vline(30, 3, 6, grn[2])
    for lx, ly, lc in [
        (28, 4, fol[4]), (29, 4, grn[4]), (27, 3, fol[5]), (28, 3, grn[5]),
        (31, 4, fol[3]), (32, 4, fol[4]), (32, 3, grn[4]),
        (29, 2, grn[5]), (30, 2, fol[4]), (30, 1, fol[6]), (31, 2, grn[3]),
    ]:
        c.px(lx, ly, lc)

    # Smaller secondary terracotta pot beside it (cx=35, y=8..13)
    draw_clay_pot(c, 35, 8, 5, 6, ora, with_soil=True)
    c.px(35, 7, grn[4])
    c.px(34, 6, grn[5])
    c.px(36, 7, fol[4])

    # 3) Metal garden hand trowel angled on right side of bench (x=38..43, y=9..14)
    # Polished steel scoop blade (top-left)
    c.px(38, 9, stl[6])
    c.px(39, 9, stl[5])
    c.px(38, 10, stl[5])
    c.px(39, 10, stl[4])
    c.px(40, 10, stl[3])
    c.px(39, 11, stl[3])
    c.px(40, 11, stl[2])
    # Steel tang + turned red-wood handle (bottom-right)
    c.px(41, 12, stl[4])
    c.px(42, 12, mapl[4])
    c.px(42, 13, mapl[5])
    c.px(43, 13, mapl[3])
    c.px(43, 14, mapl[2])

    # Soft bottom-right ground contact shadows under legs & shelf
    c.shadow_under(4, 8, 29, 30, pav[0])
    c.shadow_under(42, 46, 29, 30, pav[0])
    c.shadow_under(7, 42, 27, 28, pav[1])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-gh-shelf (3x3 = 48x48, Class A)
# 온실 백색 철제 3단 화분 진열대
# Airy white wrought-iron tiered plant stand packed with ferns, succulents, and blooms.
# ---------------------------------------------------------------------------
def make_gh_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    stn = R["stone"]
    pav = R["pavement"]
    aka = R["aka"]
    ora = R["orange"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    lwn = R["lawn"]
    tea = R["teal"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    strw = R["straw"]
    cha = R["cha"]

    # Rear wrought-iron uprights & scrolled finials (x=5..6 and x=41..42, y=8..44)
    for ux in (5, 41):
        c.vline(ux, 9, 44, cwh[0])
        c.vline(ux + 1, 9, 44, wht[5])
        # Delicate scroll curl finial at top (y=7..9)
        c.px(ux, 8, wht[5])
        c.px(ux + 1, 7, wht[6])
        c.px(ux + (2 if ux > 20 else -1), 8, cwh[2])

    # --- TIER 1 (Top / Rear step: x=5..42, y=12..16) ---
    c.rect(5, 12, 42, 16, cwh[0])
    c.rect(6, 12, 41, 15, wht[4])
    for sx in range(7, 41, 2):
        c.vline(sx, 13, 14, cwh[1])  # airy wire-grille slots
    c.hline(6, 41, 15, wht[6])  # front edge highlight of top shelf

    # Top-tier potted plants (sitting on y=12..15, rising to y=2..15):
    # 1A) Left: Cascading emerald Boston fern in terracotta pot (cx=12)
    draw_clay_pot(c, 12, 9, 7, 6, aka, with_soil=True)
    c.ellipse(12, 6.5, 5.5, 3.8, fol[2])
    c.ellipse(11.5, 6.0, 4.5, 3.0, fol[4])
    for fx, fy, fc in [
        (5, 8, fol[4]), (4, 9, fol[5]), (4, 10, grn[4]), (6, 11, fol[3]), (7, 12, grn[4]),
        (8, 4, grn[5]), (10, 3, fol[6]), (12, 2, grn[5]), (14, 3, fol[5]), (16, 5, grn[4]),
        (9, 6, grn[5]), (11, 5, fol[6]), (13, 6, grn[4]), (15, 8, fol[3]), (17, 10, fol[4]),
    ]:
        c.px(fx, fy, fc)

    # 1B) Center: Upright scarlet & coral geraniums in cream ribbed ceramic pot (cx=24)
    draw_clay_pot(c, 24, 9, 7, 6, cre, with_soil=True)
    c.ellipse(24, 7.2, 4.5, 2.5, fol[2])
    for lx, ly in [(21, 7), (22, 6), (24, 7), (26, 6), (27, 8), (23, 8)]:
        c.px(lx, ly, grn[3])
    draw_bloom_cluster(c, [(21, 4), (24, 2), (27, 4), (23, 5)], red, yel[4])

    # 1C) Right: Trailing variegated ivy & sky-blue forget-me-nots in cobalt pot (cx=35)
    draw_clay_pot(c, 35, 9, 7, 6, blu, with_soil=True)
    c.ellipse(35, 6.8, 4.8, 2.8, fol[2])
    for lx, ly, lc in [
        (32, 6, mos[4]), (34, 5, fol[5]), (36, 6, mos[5]), (38, 7, fol[4]),
        (39, 9, fol[4]), (40, 11, mos[4]), (41, 12, fol[5]), (38, 11, grn[4]),
    ]:
        c.px(lx, ly, lc)
    draw_bloom_cluster(c, [(33, 4), (36, 3), (38, 5)], blu, wht[6])

    # --- TIER 2 (Middle step forward: x=4..43, y=23..27) ---
    # Wrought-iron stepped side scroll brackets connecting Tier 1 -> Tier 2
    for sx in (4, 43):
        c.vline(sx, 20, 44, cwh[0])
        c.px(sx, 19, wht[5])
    c.vline(5, 20, 43, wht[5])
    c.vline(42, 20, 43, wht[4])

    c.rect(4, 23, 43, 27, cwh[0])
    c.rect(5, 23, 42, 26, wht[4])
    for sx in range(6, 42, 2):
        c.vline(sx, 24, 25, cwh[1])
    c.hline(5, 42, 26, wht[6])

    # Middle-tier potted plants (sitting on y=23..26, rising to y=15..26):
    # 2A) Left: Plump blue-teal echeveria succulent rosette in shallow clay bowl (cx=10)
    draw_clay_pot(c, 10, 21, 7, 5, ora, with_soil=True)
    c.ellipse(10, 19.5, 3.6, 2.2, tea[2])
    for px_, py_, pc in [
        (10, 17, tea[5]), (8, 19, tea[4]), (12, 19, tea[3]),
        (9, 18, tea[5]), (11, 18, tea[4]), (10, 19, R["glass"][6]),
        (9, 20, tea[3]), (11, 20, tea[2]),
    ]:
        c.px(px_, py_, pc)

    # 2B) Center-left: Sunny yellow marigold/kalanchoe pot in white ceramic pot (cx=19)
    draw_clay_pot(c, 19, 20, 6, 6, wht, with_soil=True)
    c.ellipse(19, 18.5, 3.4, 2.0, grn[2])
    draw_bloom_cluster(c, [(17, 17), (19, 16), (21, 17)], yel, ora[3])

    # 2C) Center-right: Upright striped snake-plant / haworthia in celadon pot (cx=28)
    draw_clay_pot(c, 28, 20, 6, 6, mos, with_soil=True)
    for bx, bh, bc1, bc2 in [(26, 16, fol[4], grn[5]), (28, 14, fol[3], grn[5]), (30, 16, fol[2], fol[5])]:
        c.vline(bx, bh, 20, bc1)
        c.px(bx, bh, bc2)
        c.px(bx, bh + 2, bc2)

    # 2D) Right: Blush-pink cyclamen blooms in terracotta pot (cx=37)
    draw_clay_pot(c, 37, 20, 6, 6, aka, with_soil=True)
    c.ellipse(37, 19.0, 3.5, 1.8, fol[1])
    for lx, ly in [(35, 19), (37, 18), (39, 19)]:
        c.px(lx, ly, fol[4])
    draw_bloom_cluster(c, [(35, 16), (37, 15), (39, 17)], pnk, wht[6])

    # --- TIER 3 (Front / Bottom step forward: x=3..44, y=34..39) ---
    for sx in (3, 44):
        c.vline(sx, 31, 45, cwh[0])
        c.px(sx, 30, wht[5])
    c.vline(4, 31, 45, wht[6])
    c.vline(43, 31, 45, wht[4])

    c.rect(3, 34, 44, 39, cwh[0])
    c.rect(4, 34, 43, 37, wht[4])
    for sx in range(5, 43, 2):
        c.vline(sx, 35, 36, cwh[1])
    c.hline(4, 43, 38, wht[6])

    # Decorative scrolled iron lower apron & intermediate dainty feet (y=39..45)
    c.hline(5, 42, 40, cwh[1])
    for arch_cx in (10, 24, 37):
        c.hline(arch_cx - 3, arch_cx + 3, 41, wht[4])
        c.px(arch_cx - 4, 42, wht[5])
        c.px(arch_cx + 4, 42, cwh[2])
    for fx in (16, 31):
        c.vline(fx, 40, 45, cwh[0])
        c.vline(fx + 1, 40, 45, wht[4])

    # Bottom-tier potted plants & mint watering can (sitting on y=34..38, rising to y=26..38):
    # 3A) Left: Broad variegated hosta / calathea in woven basket planter (cx=10)
    draw_clay_pot(c, 10, 32, 8, 6, strw, with_soil=True)
    c.hline(7, 13, 34, cha[4])
    c.ellipse(10, 29.8, 5.2, 3.0, fol[2])
    for lx, ly, lc in [
        (5, 30, lwn[4]), (6, 29, grn[5]), (8, 28, lwn[5]), (9, 30, fol[3]),
        (10, 27, grn[5]), (12, 28, lwn[4]), (14, 29, fol[4]), (15, 31, grn[4]),
        (7, 31, fol[5]), (11, 31, grn[5]), (13, 30, lwn[5]),
    ]:
        c.px(lx, ly, lc)

    # 3B) Center: Lavender-violet African violets in terracotta pot (cx=21)
    draw_clay_pot(c, 21, 32, 7, 6, aka, with_soil=True)
    c.ellipse(21, 30.8, 4.2, 2.0, fol[1])
    for lx, ly in [(18, 31), (20, 31), (22, 31), (24, 31)]:
        c.px(lx, ly, fol[3])
    draw_bloom_cluster(c, [(19, 29), (21, 28), (23, 29)], nav, yel[5])

    # 3C) Center-right: Cute twin round barrel cacti in mini clay pots (cx=30)
    draw_clay_pot(c, 29, 33, 5, 5, ora, with_soil=True)
    c.ellipse(29, 31.2, 2.0, 2.2, grn[2])
    c.vline(29, 30, 32, grn[4])
    c.px(28, 30, grn[5])
    c.px(29, 29, pnk[4])  # tiny pink cactus crown bud

    draw_clay_pot(c, 34, 34, 4, 4, cre, with_soil=True)
    c.rect(33, 32, 35, 33, tea[3])
    c.px(33, 32, tea[5])

    # 3D) Right: Mint-teal greenhouse metal watering can with brass rose spout (x=37..43, y=30..37)
    c.rect(38, 32, 42, 37, tea[1])
    c.rect(39, 33, 41, 36, tea[3])
    c.vline(39, 32, 36, tea[4])
    c.px(40, 32, stn[1])  # open top fill hole
    # Handle & spout pointing left
    c.hline(39, 42, 30, tea[4])
    c.vline(42, 31, 33, tea[2])
    c.line(38, 35, 36, 33, tea[4])
    c.px(35, 32, yel[4])  # brass sprinkler rose
    c.px(35, 33, yel[5])

    # Airy ground contact shadows only under feet & bottom scroll projection
    for sx0, sx1 in ((3, 6), (15, 18), (30, 33), (42, 45)):
        c.shadow_under(sx0, sx1, 45, 46, pav[0])
    c.shadow_under(6, 42, 44, 45, pav[2])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-gh-coldfr (3x2 = 48x32, Class A)
# 유리 뚜껑 목재 미니 육묘 온상
# Low timber garden cold-frame box with propped-open glass sash over young sprouts.
# ---------------------------------------------------------------------------
def make_gh_coldfr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cre = R["cream"]
    gls = R["glass"]
    wht = R["white"]
    soi = R["soil"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    stl = R["steel"]
    cha = R["cha"]
    pav = R["pavement"]

    # Ground contact shadow (bottom-right)
    c.rect(4, 28, 46, 29, pav[0])
    c.hline(5, 45, 30, pav[1])

    # Cold-frame timber box base (x=2..45, rear y=9..19, front plank wall y=19..28)
    c.rect(2, 9, 45, 28, wod[1])

    # Front timber elevation (2 horizontal cedar courses, y=20..27)
    c.rect(3, 20, 44, 27, flw[3])
    c.hline(3, 44, 20, ced[5])  # top-left lit front sill bevel
    c.hline(3, 44, 23, wod[2])  # horizontal plank seam
    c.hline(3, 44, 24, ced[4])
    c.hline(3, 44, 27, wod[2])
    # Wood grain knots
    for gx, gy in [(9, 21), (10, 21), (18, 25), (30, 22), (38, 25), (39, 25)]:
        c.px(gx, gy, flw[2])
    for hx, hy in [(14, 21), (34, 25)]:
        c.px(hx, hy, ced[5])

    # Galvanized iron corner & center reinforcement brackets (x=2..4, x=23..24, x=43..45)
    for bx in (3, 23, 43):
        c.rect(bx, 19, bx + 1, 21, stl[3])
        c.px(bx, 19, stl[5])
        c.rect(bx, 26, bx + 1, 27, stl[2])
        c.px(bx, 26, stl[4])

    # --- LEFT SASH (x=3..23, y=9..19): Closed sloped glazed sash frame ---
    c.rect(3, 9, 23, 19, cre[1])
    c.frame(3, 9, 23, 18, cre[4])
    c.hline(3, 23, 9, cre[6])     # sunlit rear sash bar
    c.hline(3, 23, 18, cre[5])    # sunlit front sash bar
    c.vline(3, 9, 18, cre[5])
    c.rect(12, 10, 13, 17, cre[4])  # center muntin bar
    c.vline(12, 10, 17, cre[6])

    # Two closed glass panes (x=5..11 and x=14..21, y=11..17)
    for gx0, gx1 in ((5, 11), (14, 21)):
        c.rect(gx0, 11, gx1, 17, gls[2])
        # Muted green seedling rows visible through translucent glass
        for sy in (13, 16):
            for sx in range(gx0 + 1, gx1, 2):
                c.px(sx, sy, mid[3])
                c.px(sx, sy - 1, mid[4])
        # Crisp diagonal sky/sunlight glass reflections
        c.line(gx0 + 1, 15, gx0 + 4, 12, gls[5])
        c.line(gx0 + 2, 16, gx0 + 5, 13, wht[6])
        c.px(gx1 - 1, 12, gls[4])
        c.hline(gx0, gx1, 11, gls[1])  # inner upper frame shadow

    # Small iron lift handle on closed left sash front rail
    c.hline(11, 14, 19, stl[4])

    # --- RIGHT BED INTERIOR (x=24..44, y=11..19): Open dark humus soil & vibrant young sprouts ---
    c.rect(25, 11, 43, 18, soi[0])
    c.hline(25, 43, 11, wod[2])  # inner back plank wall visible inside box
    c.hline(25, 43, 12, wod[1])
    c.vline(43, 11, 18, ced[3])  # inner right wall catching top-left light
    c.rect(25, 13, 42, 18, soi[1])
    for sx, sy in [(27, 15), (32, 14), (36, 17), (40, 15)]:
        c.px(sx, sy, soi[2])

    # 2 lush rows of crisp green sprouts inside open right bed + tiny white row marker
    c.vline(26, 12, 14, wht[6])
    c.px(27, 12, wht[4])
    for sy in (14, 17):
        for sx in range(28, 42, 3):
            c.px(sx, sy, grn[3])
            c.px(sx - 1, sy - 1, grn[5])
            c.px(sx + 1, sy - 1, fol[5])
            c.px(sx, sy - 1, fol[3])

    # --- RIGHT SASH LID PROPPED OPEN UPWARD (x=24..45, y=2..12) ---
    # Tilted up from rear hinge (y=9..10) to raised front rail (y=2..4)!
    #Wait: in 3/4 view, rear hinge is at the back (y=9) and opening the front edge upward lifts the front edge UP and slightly back (y=2..11), OR hinged at back y=9 so the sash rises up above y=2..10!
    # Let's draw the raised sash rising from rear hinge y=10 up to raised front edge at y=2..3 so the open gap (y=11..19) in front is wide open toward the viewer!
    c.rect(24, 2, 45, 10, cre[1])
    c.rect(25, 3, 44, 9, cre[5])
    c.hline(24, 45, 2, cre[6])   # raised top-front sash edge catching full sun!
    c.hline(24, 45, 10, cre[2])  # rear hinge line
    c.rect(34, 3, 35, 9, cre[4])
    c.vline(34, 3, 9, cre[6])

    # Two bright tilted glass panes in propped sash (x=26..33 and x=36..43, y=4..8)
    for gx0, gx1 in ((26, 33), (36, 43)):
        c.rect(gx0, 4, gx1, 8, gls[4])
        c.hline(gx0, gx1, 4, gls[3])
        c.line(gx0 + 1, 8, gx0 + 4, 5, gls[6])
        c.line(gx0 + 2, 8, gx0 + 5, 5, wht[6])
        c.px(gx1 - 1, 7, gls[5])

    # Slender wooden prop stick holding the raised right sash open at right front (x=42, y=10..19)
    c.vline(42, 10, 18, cha[6])
    c.vline(43, 10, 18, wod[2])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-gh-orchids (3x2 = 48x32, Class A)
# 온실 희귀 난초·열대 화분 테이블
# Display bench showcasing potted pastel orchids, monstera leaves, and glass misting bottle.
# ---------------------------------------------------------------------------
def make_gh_orchids() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stn = R["stone"]
    til = R["tile"]
    tea = R["teal"]
    cre = R["cream"]
    aka = R["aka"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    wht = R["white"]
    pnk = R["pink"]
    yel = R["yellow"]
    blu = R["blue"]
    gls = R["glass"]
    cha = R["cha"]
    strw = R["straw"]
    pav = R["pavement"]
    mos = R["moss"]

    # Rear legs & lower H-stretcher bar (y=21..28)
    for lx in (7, 39):
        c.rect(lx, 22, lx + 1, 27, wod[2])
        c.vline(lx, 22, 27, wod[1])
    c.hline(6, 41, 25, wod[1])
    c.hline(6, 41, 26, ced[3])
    # Small mossy kokedama ball resting on lower stretcher (cx=24, y=23..26)
    c.ellipse(24, 24.5, 2.2, 1.8, mos[2])
    c.px(23, 24, mos[4])
    c.px(24, 22, grn[4])
    c.px(25, 21, grn[5])

    # Slatted teak/cedar display bench top (x=4..43, y=14..22 -> 8px 3/4 slatted top + 2px fascia)
    c.rect(4, 14, 43, 22, wod[1])
    for sy in (15, 17, 19):
        c.hline(5, 42, sy, ced[4])
    for sy in (16, 18):
        c.hline(5, 42, sy, wod[2])  # narrow drainage gap between greenhouse slats
    c.hline(5, 42, 20, ced[5])      # bright front edge of tabletop
    c.hline(5, 42, 21, flw[2])      # front apron fascia

    # Front tapered cedar legs (x=5..7 and x=40..42, y=22..29)
    for lx in (5, 40):
        c.rect(lx, 22, lx + 2, 29, wod[1])
        c.vline(lx + 1, 22, 28, ced[4])

    # Recessed dark slate & pebble humidity tray on center of bench (x=16..37, y=15..19)
    c.rect(16, 15, 37, 19, stn[1])
    c.rect(17, 16, 36, 18, til[2])
    for px_, py_, pc in [(19, 17, stn[4]), (22, 18, til[4]), (27, 17, stn[3]), (34, 18, gls[5])]:
        c.px(px_, py_, pc)

    # --- 1) Left Specimen: Lush Fenestrated Monstera Deliciosa in Glazed Teal Pot (x=1..16, y=4..19) ---
    draw_clay_pot(c, 11, 13, 7, 6, tea, with_soil=True)
    # Stems fanning out
    c.line(10, 13, 6, 9, fol[2])
    c.line(11, 13, 11, 7, fol[2])
    c.line(12, 13, 15, 9, fol[1])
    # Broad split emerald Monstera leaves (with dark fenestration slits!)
    # Left arching leaf (x=2..8, y=7..12)
    c.ellipse(5, 9.5, 3.2, 2.5, fol[3])
    c.ellipse(4.5, 9.0, 2.2, 1.8, grn[4])
    c.px(3, 8, grn[5])
    c.px(5, 11, None)  # fenestration notch!
    c.px(3, 10, fol[1])
    # Top crown Monstera leaf (x=7..14, y=4..9)
    c.ellipse(10.5, 6.5, 3.6, 2.6, fol[2])
    c.ellipse(10.0, 6.0, 2.6, 1.8, fol[5])
    c.px(9, 5, grn[5])
    c.px(12, 6, fol[1])  # leaf rib/split
    c.px(8, 7, fol[1])
    # Front-right lower Monstera leaf (x=12..17, y=8..12)
    c.ellipse(14.5, 10.0, 2.6, 2.0, fol[2])
    c.px(14, 9, fol[4])
    c.px(15, 9, grn[4])
    c.px(16, 10, fol[1])

    # --- 2) Center Specimen: Tall Arching Blush-White Phalaenopsis Moth Orchid (x=17..28, y=1..18) ---
    draw_clay_pot(c, 22, 13, 7, 6, cre, with_soil=True)
    # Glossy basal orchid leaves hugging rim
    c.hline(17, 20, 12, fol[4])
    c.hline(18, 21, 13, grn[3])
    c.hline(23, 26, 12, fol[3])
    c.px(27, 13, fol[2])
    # Slender bamboo stake + curving flower spike
    c.vline(21, 4, 12, strw[3])
    c.vline(22, 5, 12, mid[3])
    c.line(22, 5, 26, 2, mid[4])
    c.px(27, 3, mid[4])
    # Butterfly-shaped white & blush-pink Phalaenopsis blossoms along arch
    for ox, oy in [(22, 6), (24, 3), (27, 4)]:
        c.px(ox - 1, oy, wht[6])
        c.px(ox + 1, oy, wht[5])
        c.px(ox, oy - 1, wht[6])
        c.px(ox, oy + 1, pnk[4])
        c.px(ox, oy, pnk[3])
    c.px(28, 5, pnk[5])  # dainty unopened orchid bud at tip

    # --- 3) Center-Right Specimen: Pastel Rose & Periwinkle Cattleya Orchid (x=29..36, y=6..18) ---
    draw_clay_pot(c, 32, 13, 6, 6, aka, with_soil=True)
    c.vline(31, 9, 12, grn[3])
    c.vline(33, 10, 12, fol[3])
    c.px(30, 11, grn[4])
    c.px(34, 11, fol[4])
    # Ruffled rose-pink & soft blue-lavender orchid blooms
    draw_bloom_cluster(c, [(31, 8), (34, 9)], pnk, yel[5])
    draw_bloom_cluster(c, [(33, 6)], blu, pnk[4])

    # --- 4) Right Front: Vintage Faceted Aqua-Glass Plant Mister with Brass Pump (x=38..43, y=9..18) ---
    # Globular glass body (x=38..42, y=13..18)
    c.rect(39, 13, 41, 18, gls[2])
    c.vline(38, 14, 17, gls[3])
    c.vline(42, 14, 17, gls[1])
    c.rect(39, 15, 41, 17, gls[4])  # water level inside glass
    c.px(39, 14, wht[6])            # crisp specular glass gleam
    c.px(39, 16, gls[6])
    # Antique brass collar, plunger, mist nozzle & finger ring (y=9..12)
    c.hline(39, 41, 12, cha[5])
    c.px(40, 11, yel[5])
    c.px(40, 10, cha[6])
    c.px(40, 9, yel[4])   # top thumb plunger
    c.hline(37, 39, 11, yel[5])  # fine mist nozzle pointing left toward orchids
    c.px(42, 11, cha[5])         # brass finger ring on right
    c.px(42, 12, cha[4])

    # Soft ground contact shadows under legs
    c.shadow_under(5, 9, 29, 30, pav[0])
    c.shadow_under(40, 44, 29, 30, pav[0])
    c.shadow_under(8, 40, 28, 28, pav[1])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-gh-hang-r (3x3 = 48x48, Class A)
# 행잉 바스켓 꽃화분 원목 거치 아치
# Wooden garden trellis frame suspending three overflowing floral hanging baskets.
# ---------------------------------------------------------------------------
def make_gh_hang_r() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    strw = R["straw"]
    stl = R["steel"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    pnk = R["pink"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]
    pav = R["pavement"]
    soi = R["soil"]

    # Weighted 3/4 timber box-planter footings at left & right bases (x=3..11 and x=36..44, y=37..44)
    for bx0 in (3, 36):
        bx1 = bx0 + 8
        c.rect(bx0, 37, bx1, 44, wod[1])
        # 3/4 top rim & dark soil bed around post footing
        c.rect(bx0 + 1, 38, bx1 - 1, 39, ced[5])
        c.hline(bx0 + 2, bx1 - 2, 38, soi[1])
        # Front timber plinth elevation (y=40..43)
        c.rect(bx0 + 1, 40, bx1 - 1, 43, flw[3])
        c.hline(bx0 + 1, bx1 - 1, 40, ced[4])
        c.hline(bx0 + 1, bx1 - 1, 42, wod[2])

    # Side vertical trellis posts + wooden lattice cross-bars (x=4..10 and x=37..43, y=9..38)
    for px0 in (4, 37):
        px1 = px0 + 6
        # Left & right vertical stiles of each side trellis panel
        for sx in (px0, px1 - 1):
            c.rect(sx, 9, sx + 1, 38, wod[1])
            c.vline(sx, 9, 38, ced[4])
            c.vline(sx + 1, 9, 38, flw[2])
        # Horizontal lattice rungs every 5px showing airy sky/floor gaps between them
        for ry in range(13, 37, 5):
            c.hline(px0 + 2, px1 - 2, ry, ced[4])
            c.hline(px0 + 2, px1 - 2, ry + 1, wod[2])
        # Center thin vertical lattice lath
        c.vline(px0 + 3, 10, 37, ced[3])

        # Climbing green ivy vine weaving up the side trellis from footing!
        vx = px0 + 2
        for vy, dx in [(37, 0), (36, 1), (35, 2), (34, 1), (33, 0), (31, 1), (29, 2), (27, 1), (25, 0), (22, 1)]:
            c.px(vx + dx, vy, fol[3])
            c.px(vx + dx + 1, vy, grn[4] if vy % 2 == 0 else fol[5])

    # Angled timber corner knee-braces under header beam
    for step in range(4):
        c.px(11 + step, 13 - step, ced[3])
        c.px(11 + step, 14 - step, wod[1])
        c.px(36 - step, 13 - step, ced[3])
        c.px(36 - step, 14 - step, wod[1])

    # Overhead 3/4 Pergola Header Assembly (x=1..46, y=2..10 -> 8px deep 3/4 top structure!)
    # Rear purlin beam (x=3..44, y=3..5)
    c.rect(3, 3, 44, 5, wod[1])
    c.hline(4, 43, 4, ced[4])
    # Front main lintel beam (x=1..46, y=7..10) with notched rafter ends
    c.rect(2, 7, 45, 10, wod[1])
    c.px(1, 8, wod[1])
    c.px(46, 8, wod[1])
    c.hline(2, 45, 7, ced[5])
    c.hline(2, 45, 8, flw[3])
    c.hline(3, 44, 9, flw[2])
    # 7 Transverse 3/4 cross-rafters spanning back-to-front across top (y=2..9)
    for rx in (5, 11, 17, 23, 29, 35, 41):
        c.rect(rx, 2, rx + 2, 8, wod[1])
        c.vline(rx + 1, 2, 7, ced[6])  # bright top-left sunlit rafter spine
        c.px(rx + 1, 9, ced[4])        # projecting rafter tail front tip

    # --- THREE OVERFLOWING FLORAL HANGING BASKETS ---
    baskets = [
        # (cx, y_bowl, main_petal_ramp, accent_ramp, center_col)
        (15, 19, pnk, wht, yel[5]),   # Left: Blush-pink & white trailing petunias
        (24, 21, yel, red, ora[4]),   # Center (hung 2px lower): Golden-yellow & coral begonias
        (33, 19, blu, nav, wht[6]),   # Right: Sky-blue & periwinkle lobelia + white alyssum
    ]
    for bcx, by, pramp, aramp, ccol in baskets:
        # Iron hook + V-chains from lintel (y=10) down to basket rim
        c.px(bcx, 10, stl[4])
        c.line(bcx, 11, bcx - 3, by - 1, stl[2])
        c.line(bcx, 11, bcx + 3, by - 1, stl[3])

        # Woven coco-coir hemispherical basket bowl (y=by..by+4, width 7px)
        c.hline(bcx - 3, bcx + 3, by, cha[3])
        c.hline(bcx - 3, bcx + 3, by + 1, strw[4])
        c.hline(bcx - 3, bcx + 3, by + 2, cha[5])
        c.hline(bcx - 2, bcx + 2, by + 3, cha[3])
        c.hline(bcx - 1, bcx + 1, by + 4, cha[1])
        c.px(bcx - 2, by + 1, strw[5])  # woven coir highlight
        c.px(bcx, by + 2, strw[3])

        # Lush overflowing foliage crown & cascading vine tendrils
        c.ellipse(bcx, by - 1.5, 4.4, 2.6, fol[2])
        for fx, fy, fc in [
            (bcx - 4, by, fol[4]), (bcx - 3, by - 2, grn[4]), (bcx + 3, by - 2, fol[4]),
            (bcx + 4, by, fol[3]), (bcx - 2, by + 2, grn[4]), (bcx + 2, by + 3, fol[3]),
            # Trailing ivy strands hanging gracefully below bowl
            (bcx - 3, by + 3, fol[4]), (bcx - 3, by + 5, grn[4]), (bcx - 4, by + 6, fol[5]),
            (bcx, by + 5, fol[3]), (bcx, by + 7, grn[4]), (bcx + 1, by + 8, fol[5]),
            (bcx + 3, by + 4, fol[3]), (bcx + 3, by + 6, mos[4]),
        ]:
            c.px(fx, fy, fc)

        # Cascading flower blossoms mounded over rim
        draw_bloom_cluster(
            c,
            [(bcx - 2, by - 2), (bcx + 1, by - 3), (bcx + 3, by - 1)],
            pramp,
            ccol,
        )
        draw_bloom_cluster(
            c,
            [(bcx - 1, by), (bcx + 2, by + 1)],
            aramp,
            ccol,
        )

    # Ground contact shadows under timber footings + subtle dappled shadows below baskets
    c.shadow_under(4, 12, 44, 45, pav[0])
    c.shadow_under(37, 45, 44, 45, pav[0])
    for bcx in (15, 24, 33):
        c.hline(bcx - 2, bcx + 2, 44, pav[2])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-gh-pots (2x2 = 32x32, Class A)
# 크기별 테라코타 토분 적재 선반
# Rustic wooden rack stacked with nested orange clay flowerpots and burlap soil sack.
# ---------------------------------------------------------------------------
def make_gh_pots() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    aka = R["aka"]
    ora = R["orange"]
    strw = R["straw"]
    cha = R["cha"]
    soi = R["soil"]
    grn = R["green"]
    fol = R["foliage"]
    pav = R["pavement"]

    # Rustic 2-tier wooden storage rack on left/center (x=2..21, y=6..28)
    # Back uprights
    for ux in (4, 19):
        c.vline(ux, 6, 27, wod[1])

    # Lower 3/4 wooden shelf (x=2..21, y=21..25)
    c.rect(2, 21, 21, 25, wod[1])
    c.rect(3, 21, 20, 23, ced[3])
    c.hline(3, 20, 22, dkw[1])  # slat seam
    c.hline(3, 20, 24, flw[2])

    # Large terracotta tubs & clay pots tucked onto lower shelf (y=16..24)
    draw_clay_pot(c, 8, 16, 7, 7, aka, with_soil=False)
    draw_clay_pot(c, 15, 17, 6, 6, ora, with_soil=False)

    # Upper 3/4 wooden shelf (x=2..21, y=9..14 -> 5px top plane + front apron)
    c.rect(2, 9, 21, 14, wod[1])
    c.rect(3, 10, 20, 12, ced[4])
    c.hline(3, 20, 12, ced[5])
    c.hline(3, 20, 13, flw[3])

    # Front rack uprights (x=2..3 and x=20..21, y=7..28)
    for ux in (2, 20):
        c.rect(ux, 8, ux + 1, 28, wod[1])
        c.vline(ux, 8, 27, ced[4])

    # --- Upper Shelf Nested Terracotta Stacks (y=2..12) ---
    # 1) Tall nested stack of 3 terracotta pots on left (cx=7, y=2..12)
    draw_clay_pot(c, 7, 7, 6, 5, aka, with_soil=False)
    # Nested pot #2 rim sitting inside #1
    c.hline(4, 9, 5, aka[2])
    c.hline(5, 8, 5, aka[6])
    c.hline(4, 9, 6, aka[4])
    # Nested pot #3 rim at very top with dark hollow interior
    c.hline(4, 9, 3, aka[2])
    c.hline(5, 8, 2, aka[5])
    c.hline(5, 8, 3, aka[1])  # hollow top mouth
    c.px(5, 3, aka[6])

    # 2) Tilted medium terracotta pot in middle (x=11..15, y=6..12)
    draw_clay_pot(c, 13, 6, 5, 6, ora, with_soil=False)
    c.hline(12, 14, 6, aka[1])  # hollow interior

    # 3) Neat stack of 4 shallow terracotta saucers on right of upper shelf (x=16..19, y=7..12)
    for sy in (7, 9, 11):
        c.hline(16, 19, sy, aka[5])
        c.px(16, sy, aka[6])
        c.hline(16, 19, sy + 1, aka[2])

    # --- Plump Open Burlap Potting-Soil Sack Leaning at Front-Right (x=18..30, y=14..29) ---
    # Drawn in front of right post bottom for lively overlapping 3/4 depth!
    c.rect(19, 16, 29, 28, strw[0])
    c.vline(18, 19, 27, strw[0])
    c.vline(30, 19, 27, strw[0])
    # Plump burlap belly shading
    c.rect(19, 18, 29, 27, strw[3])
    c.rect(19, 19, 23, 26, strw[4])  # sunlit left swell of sack
    c.vline(20, 20, 25, strw[5])
    c.vline(28, 19, 27, strw[2])     # shaded right swell
    c.vline(29, 19, 27, strw[1])
    # Bottom sack corners ("ears")
    c.px(18, 28, strw[2])
    c.px(30, 28, strw[1])

    # Rolled-open burlap cuff (x=19..29, y=14..18) brimming with rich dark humus soil!
    c.rect(20, 14, 28, 17, strw[1])
    c.hline(20, 28, 17, strw[5])  # front rolled cuff highlight
    c.hline(20, 28, 18, cha[4])   # under-cuff crease
    c.rect(21, 15, 27, 16, soi[0])
    c.hline(22, 26, 15, soi[2])
    c.px(24, 14, soi[3])
    c.px(23, 15, soi[3])

    # Printed green sprout badge on front of burlap sack (x=23..26, y=21..24)
    c.px(24, 24, grn[2])
    c.px(24, 23, grn[3])
    c.px(23, 22, grn[4])
    c.px(22, 22, grn[5])
    c.px(25, 22, fol[4])
    c.px(26, 21, fol[5])

    # Soft bottom-right ground contact shadow
    c.shadow_under(3, 30, 28, 29, pav[0])
    c.shadow_under(19, 30, 29, 30, pav[1])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-gh-hose (2x2 = 32x32, Class A)
# 온실 황동 수도꼭지·감긴 녹색 호스
# Timber garden faucet post paired with a neat wall reel of coiled green water hose.
# ---------------------------------------------------------------------------
def make_gh_hose() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    til = R["tile"]
    stl = R["steel"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    gls = R["glass"]
    wht = R["white"]
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]
    pav = R["pavement"]

    # Wet stone cobble splash apron at post base (x=2..17, y=22..29)
    c.ellipse(9.5, 26.0, 7.5, 3.6, stn[1])
    c.ellipse(9.5, 25.5, 6.8, 3.0, flg[3])
    # Individual cobblestones + wet dark splash center + drain grate
    c.hline(5, 14, 23, stn[5])
    c.vline(8, 23, 28, stn[1])
    c.vline(13, 24, 28, stn[1])
    c.rect(9, 25, 12, 27, til[1])   # wet darkened splash zone
    c.px(10, 26, gls[5])            # water puddle glint
    # Tiny moss tufts hugging wet cobble rim
    c.px(3, 27, mos[3])
    c.px(4, 28, mos[4])
    c.px(15, 28, mos[3])

    # Upright square-cut cedar water post (x=4..10, y=3..26)
    c.rect(4, 5, 10, 26, wod[0])
    # Chamfered pyramidal 3/4 post cap (y=3..6)
    c.hline(6, 8, 3, ced[6])
    c.hline(5, 9, 4, ced[5])
    c.hline(5, 9, 5, ced[4])
    c.hline(5, 9, 6, wod[2])
    # Post shaft shading (left sunlit face x=5..7, right shaded side face x=8..9)
    c.rect(5, 7, 7, 25, ced[4])
    c.vline(5, 7, 25, ced[5])
    c.rect(8, 7, 9, 25, flw[2])
    c.px(6, 14, flw[3])
    c.px(7, 20, flw[3])
    # Iron mounting collars around post (y=11 and y=19)
    for cy in (11, 19):
        c.hline(4, 10, cy, stl[3])
        c.px(5, cy, stl[5])

    # Small galvanized metal catch-bucket sitting on cobble pad below faucet (x=8..14, y=20..27)
    c.rect(8, 21, 14, 27, stl[1])
    c.rect(9, 22, 13, 26, stl[4])
    c.vline(9, 22, 26, stl[6])
    c.vline(13, 22, 26, stl[2])
    c.hline(9, 13, 21, gls[4])  # cool blue water brimming inside pail
    c.px(10, 21, wht[6])

    # Gleaming vintage brass spigot / faucet projecting from post (x=7..13, y=9..15)
    c.hline(8, 11, 9, red[3])   # red-enamel / brass valve T-wheel
    c.px(9, 9, red[5])
    c.px(10, 10, yel[4])
    c.hline(7, 12, 11, cha[6])  # brass faucet neck
    c.hline(7, 12, 12, yel[5])
    c.px(12, 13, cha[5])        # downward nozzle
    c.px(12, 14, yel[4])
    # Sparkling falling water droplet!
    c.px(11, 16, wht[6])
    c.px(11, 17, gls[5])
    c.px(12, 17, gls[3])

    # --- Post-Mounted Iron Reel & Coiled Green Water Hose (x=11..29, y=7..27) ---
    # Heavy iron bracket linking post to reel + lower iron leg strut
    c.rect(11, 14, 14, 16, stl[2])
    c.hline(11, 14, 14, stl[4])
    c.vline(19, 24, 27, stl[1])
    c.vline(24, 24, 27, stl[1])
    c.hline(18, 25, 27, stl[2])

    # 3D Multi-loop Coiled Emerald Garden Hose (cx=21, cy=16)
    # Back/top 3/4 coil depth (y=7..10) showing thick layered hose wraps!
    c.ellipse(21.0, 15.0, 7.2, 7.2, fol[0])
    c.ellipse(21.0, 16.0, 7.2, 7.2, fol[0])
    # Outer green hose ring
    c.ellipse(21.0, 15.5, 6.4, 6.4, grn[2])
    c.ellipse(20.6, 15.0, 5.8, 5.8, grn[4])
    # Dark inter-coil groove ring 1
    c.ellipse(21.0, 16.0, 4.8, 4.8, fol[1])
    # Middle green hose ring
    c.ellipse(21.0, 16.0, 4.2, 4.2, grn[3])
    c.ellipse(20.7, 15.7, 3.6, 3.6, grn[5])
    # Top 3/4 transverse hose ridges across top of drum (y=8..10)
    for hx in (18, 20, 22, 24):
        c.px(hx, 8, grn[5])
        c.px(hx + 1, 8, fol[2])
        c.px(hx, 9, grn[4])

    # Center dark steel reel hub & wooden hand crank (x=19..23, y=14..18)
    c.ellipse(21.0, 16.0, 2.3, 2.3, stl[1])
    c.rect(20, 15, 22, 17, stl[4])
    c.px(20, 15, stl[6])
    c.hline(21, 24, 16, stl[5])  # crank arm
    c.rect(24, 15, 25, 16, cha[6])  # wooden crank handle knob

    # Hanging loose hose end & brass spray nozzle on right (x=27..29, y=15..26)
    c.vline(28, 15, 23, fol[0])
    c.vline(27, 15, 23, grn[4])
    c.px(27, 16, grn[5])
    c.px(27, 19, grn[5])
    # Brass spray nozzle tip (y=23..26)
    c.rect(27, 23, 28, 25, cha[5])
    c.px(27, 23, yel[5])
    c.px(27, 24, yel[4])
    c.px(28, 26, cha[3])

    # Soft bottom-right ground contact shadow under reel & cobbles
    c.shadow_under(16, 29, 27, 29, pav[0])
    c.shadow_under(5, 17, 29, 30, pav[0])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-gh-heater (2x2 = 32x32, Class A)
# 온실 보온용 주철 화목 난로
# Compact vintage cast-iron greenhouse stove with stovepipe and stacked kindling.
# ---------------------------------------------------------------------------
def make_gh_heater() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    flg = R["flagstone"]
    stn = R["stone"]
    aka = R["aka"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    strw = R["straw"]
    pav = R["pavement"]
    wht = R["white"]

    # Fireproof stone hearth pad on greenhouse floor (x=2..29, y=23..29)
    c.rect(2, 23, 29, 29, flg[0])
    c.rect(3, 24, 28, 27, flg[3])
    c.hline(3, 28, 24, stn[5])   # top-left sunlit stone bevel
    c.hline(3, 28, 28, flg[1])   # front thickness curb of stone slab
    # Flagstone mortar joints
    c.vline(12, 24, 28, flg[1])
    c.vline(21, 24, 28, flg[1])
    c.hline(12, 21, 26, flg[2])

    # --- Compact Vintage Cast-Iron Greenhouse Stove (x=4..20, y=8..27) ---
    # 4 curved cast-iron cabriole legs (air visible beneath stove belly at y=24..26!)
    for lx in (5, 18):
        c.vline(lx, 23, 27, kur[0])
        c.vline(lx + 1, 23, 27, kur[3])
        c.px(lx - (1 if lx < 10 else -2), 27, kur[1])
    for blx in (7, 16):
        c.vline(blx, 23, 25, kur[1])

    # Main stove box & front firebox body (x=5..19, y=13..23)
    c.rect(5, 13, 19, 23, kur[0])
    c.rect(6, 14, 18, 22, kur[2])
    c.vline(6, 14, 22, kur[4])  # left cast-iron corner highlight
    # Projecting ash-catcher lip below door (x=5..19, y=22)
    c.hline(5, 19, 22, ibu[3])
    c.px(11, 22, ora[4])  # warm firelight glint reflected on iron ash lip!
    c.px(12, 22, yel[4])

    # Arched cast-iron firebox door with glowing grated ember window (x=7..17, y=15..21)
    c.frame(7, 15, 17, 21, kur[1])
    c.hline(8, 16, 15, kur[4])
    c.px(17, 18, ibu[6])  # silver door latch handle
    # Glowing amber-orange woodfire behind vertical iron grate bars (x=9..15, y=16..20)
    c.rect(9, 16, 15, 20, red[2])
    c.rect(10, 17, 14, 20, ora[4])
    c.hline(10, 13, 18, yel[4])
    c.hline(11, 13, 19, yel[5])
    # 2 vertical cast-iron grate bars across glowing mica window
    c.vline(11, 16, 20, kur[1])
    c.vline(13, 16, 20, kur[1])

    # Broad 3/4 Cast-Iron Stove Hot-Plate Top (x=4..20, y=8..13 -> 6px flat top plane)
    c.rect(4, 8, 20, 13, kur[0])
    c.rect(5, 9, 19, 12, kur[3])
    c.hline(5, 19, 9, ibu[4])   # back bevel
    c.hline(4, 19, 12, ibu[5])  # crisp front cast-iron cornice highlight
    c.vline(4, 9, 12, ibu[4])

    # Vertical Cylindrical Cast-Iron Stovepipe at back-left (x=6..10, y=1..10)
    c.rect(6, 2, 10, 10, kur[0])
    c.vline(7, 2, 10, kur[4])   # lit left cylinder edge
    c.vline(8, 2, 10, kur[3])
    c.vline(9, 2, 10, kur[1])
    # Elliptical 3/4 flue mouth at top (y=1..2)
    c.hline(6, 10, 1, ibu[4])
    c.hline(7, 9, 2, kur[0])
    # Pipe seam & brass damper key (y=5..6)
    c.hline(6, 10, 6, ibu[4])
    c.hline(11, 12, 5, yel[4])
    # Pipe base collar on stove top (y=10)
    c.hline(6, 10, 10, ibu[3])

    # Cute red-copper humidity kettle warming on right side of hot-plate (x=13..18, y=5..11)
    c.rect(13, 7, 17, 11, aka[1])
    c.rect(14, 8, 16, 10, aka[5])
    c.px(14, 8, aka[6])
    c.hline(14, 16, 7, aka[4])
    c.px(15, 6, yel[5])         # brass lid knob
    c.hline(14, 16, 5, kur[3])  # curved iron kettle handle
    c.px(13, 6, kur[3])
    c.px(17, 6, kur[1])
    c.px(18, 8, aka[4])         # little kettle spout
    c.px(19, 6, wht[5])         # tiny puff of warm humidity steam!
    c.px(19, 4, wht[4])

    # --- Stacked Split Kindling Firewood Logs in Iron Hoop Holder (x=21..28, y=16..27) ---
    # Black iron U-rack
    c.vline(21, 18, 26, kur[1])
    c.vline(28, 18, 26, kur[0])
    c.hline(21, 28, 26, kur[1])
    # Pyramid of 5 split logs (dark bark receding back-right + pale cut wood ends facing front-left!)
    logs = [
        (22, 23), (25, 23),
        (22, 20), (25, 20),
        (23, 17),
    ]
    for lx, ly in logs:
        # 3/4 receding bark cylinder
        c.rect(lx, ly, lx + 3, ly + 2, wod[1])
        c.hline(lx + 1, lx + 3, ly, cha[3])
        # Bright cut birch/oak end grain face
        c.rect(lx, ly + 1, lx + 1, ly + 2, ced[5])
        c.px(lx, ly + 1, strw[5])

    # Soft bottom-right ground contact shadow around hearth slab
    c.shadow_under(4, 30, 29, 30, pav[0])
    c.px(30, 28, pav[0])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-gh-florist (3x2 = 48x32, Class A)
# 화원 꽃다발 포장·리본 작업 카운터
# Charming wooden florist shop table with buckets of cut flowers, kraft paper, and shears.
# ---------------------------------------------------------------------------
def make_gh_florist() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    strw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    ora = R["orange"]
    blu = R["blue"]
    wht = R["white"]
    pav = R["pavement"]

    # --- Main Country Florist Wrapping Counter (x=10..45, y=8..28) ---
    # Cream-painted wooden counter cabinet base (x=11..44, y=17..28)
    c.rect(11, 17, 44, 28, wod[1])
    c.rect(12, 18, 43, 26, cre[4])
    c.hline(12, 43, 18, cre[2])  # under-counter overhang shadow
    c.vline(12, 18, 26, cre[6])  # lit left stile
    c.vline(27, 18, 26, cre[5])  # center divider stile
    c.hline(12, 43, 27, wod[2])  # warm wood toe-kick plinth

    # Left cabinet cubby: extra rolled kraft wrapping tubes & tissue stacks (x=14..25, y=20..25)
    c.rect(14, 20, 25, 25, dkw[1])
    # Rolled kraft paper tubes
    c.hline(15, 24, 23, cha[6])
    c.hline(15, 24, 24, cha[4])
    c.px(15, 23, strw[5])
    # Folded pastel floral tissue sheets above
    c.hline(15, 20, 21, pnk[4])
    c.hline(19, 24, 21, wht[5])

    # Right cabinet cubby: Horizontal dowel Ribbon-Spool Dispenser Rack! (x=29..41, y=20..25)
    c.rect(29, 20, 41, 25, dkw[1])
    c.hline(29, 41, 22, ced[4])  # wooden dowel rod
    # 4 vibrant satin ribbon spools mounted on dowel + hanging ribbon tail
    spools = [
        (30, red),
        (33, pnk),
        (36, yel),
        (39, blu),
    ]
    for sx, sramp in spools:
        c.rect(sx, 21, sx + 1, 24, sramp[3])
        c.vline(sx, 21, 23, sramp[5])
    c.vline(31, 25, 27, red[4])  # trailing crimson ribbon tail!
    c.px(30, 27, red[3])

    # Butcher-block 3/4 honey-oak countertop (x=10..45, y=8..17 -> 10px deep 3/4 top plane!)
    c.rect(10, 8, 45, 17, wod[1])
    c.rect(11, 9, 44, 15, ced[4])
    c.hline(11, 44, 9, ced[5])
    c.hline(11, 44, 12, flw[3])
    c.hline(11, 44, 16, ced[6])  # bright sunlit front butcher-block bevel
    c.hline(11, 44, 17, flw[2])

    # --- Two Galvanized Metal Florist Flower Buckets (Floor-left + Counter-left) ---
    # 1) Counter-top Bucket #1 (x=10..17, y=2..15): Crimson & blush roses + sky-blue delphiniums
    c.rect(11, 9, 16, 15, stl[1])
    c.rect(12, 10, 15, 14, ibu[5])
    c.vline(12, 10, 14, ibu[6])
    c.hline(11, 16, 12, stl[3])  # galvanized bucket rib
    # Tall lush bouquet rising from bucket #1 (y=2..10)
    c.ellipse(13.5, 6.8, 4.2, 3.5, fol[2])
    for lx, ly in [(10, 7), (12, 8), (14, 8), (16, 7), (13, 5)]:
        c.px(lx, ly, grn[4])
    draw_bloom_cluster(c, [(11, 5), (14, 6)], red, red[5])
    draw_bloom_cluster(c, [(13, 3), (16, 5)], pnk, wht[6])
    # Tall blue delphinium flower spike at back-right of bucket (x=16..17, y=2..5)
    c.vline(16, 2, 5, blu[4])
    c.px(16, 2, blu[5])
    c.px(17, 3, blu[3])

    # 2) Floor-standing Tall Galvanized Bucket #2 beside counter left (x=2..9, y=9..28): Golden Sunflowers!
    c.rect(3, 18, 9, 28, stl[1])
    c.rect(4, 19, 8, 27, stl[4])
    c.vline(4, 19, 27, ibu[6])
    c.vline(8, 19, 27, stl[2])
    c.hline(3, 9, 22, stl[2])
    c.hline(3, 9, 25, stl[2])
    # Lush green stems & cheerful golden sunflowers rising to y=9..18
    c.ellipse(6.0, 15.0, 4.2, 3.4, fol[2])
    for lx, ly in [(3, 16), (5, 17), (7, 17), (9, 16), (4, 14), (8, 14)]:
        c.px(lx, ly, grn[3])
    # 3 distinct sunflower heads (yellow petals + rich dark-brown cha[2] seed centers!)
    for sx, sy in [(4, 12), (7, 10), (8, 14)]:
        c.px(sx - 1, sy, yel[5])
        c.px(sx + 1, sy, yel[4])
        c.px(sx, sy - 1, yel[5])
        c.px(sx, sy + 1, ora[4])
        c.px(sx - 1, sy - 1, yel[4])
        c.px(sx + 1, sy + 1, yel[3])
        c.px(sx, sy, cha[2])

    # --- Center Tabletop: Diagonal Kraft Wrapping Sheet & Tied Pastel Bouquet (x=19..34, y=9..15) ---
    # Kraft wrapping paper diamond/cone spread on counter
    for dy in range(6):
        y = 10 + dy
        x_start = 20 + (abs(dy - 2) // 2)
        x_end = 33 - (dy // 2)
        c.hline(x_start, x_end, y, cha[6])
    c.hline(21, 32, 10, strw[5])  # sunlit top kraft paper fold
    c.line(21, 14, 31, 14, cha[4])  # paper crease shadow

    # Wrapped bouquet lying diagonally across kraft paper (flowers on top-left, stems bottom-right)
    c.ellipse(24.0, 11.5, 3.0, 2.0, fol[3])
    c.line(27, 12, 31, 14, grn[3])  # trimmed green bouquet stems at cone tip
    c.line(27, 13, 30, 14, fol[4])
    draw_bloom_cluster(c, [(23, 11), (25, 10)], pnk, yel[5])
    c.px(22, 12, wht[6])  # baby's-breath dots
    c.px(25, 12, yel[5])
    # Crimson satin bow tying the bouquet cone at (27..28, 12..14)
    c.px(27, 12, red[4])
    c.px(28, 12, red[3])
    c.px(27, 13, red[5])
    c.px(26, 14, red[3])
    c.px(28, 14, red[2])

    # --- Right Tabletop: Florist Pruning Shears & Natural Twine Spool (x=35..43, y=9..15) ---
    # Upright jute twine spool (x=41..43, y=9..12)
    c.rect(41, 9, 43, 12, strw[2])
    c.hline(41, 43, 9, strw[5])
    c.vline(41, 10, 11, strw[4])
    # Open florist shears (silver crossed blades x=35..38, red handles x=38..40)
    c.px(35, 11, stl[6])
    c.px(36, 12, stl[5])
    c.px(35, 13, stl[5])
    c.px(37, 12, stl[3])
    c.px(38, 11, red[4])
    c.px(39, 11, red[3])
    c.px(38, 13, red[4])
    c.px(39, 14, red[2])

    # Soft bottom-right ground contact shadows under floor bucket & counter
    c.shadow_under(4, 45, 28, 29, pav[0])
    c.shadow_under(12, 45, 29, 30, pav[1])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-gh-water-dc (2x2 = 32x32, Class C, decal: true)
# 온실 바닥 물뿌린 젖은 타일(바닥)
# Walkable greenhouse floor decal with sparkling water droplets and leaf clippings.
# ---------------------------------------------------------------------------
def make_gh_water_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    til = R["tile"]
    gls = R["glass"]
    wht = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    yel = R["yellow"]

    # STRICT Class C flat ground decal: irregular multi-lobed water puddle + droplets + leaf clippings
    # (generous transparent exterior, zero 3D box elevation or drop shadow!)
    lobes = [
        (14.5, 15.0, 7.6, 5.2),
        (19.5, 13.5, 5.2, 4.0),
        (11.0, 18.0, 4.8, 3.4),
        (18.5, 18.5, 4.4, 3.2),
    ]
    # 1) Outer 1px damp wet-floor perimeter ring
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, til[2])
    # 2) Main shallow water film body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.0, ry - 0.9, til[4])
    # 3) Subtle submerged greenhouse tile seam lines refracted beneath water film
    for x in range(8, 24):
        if c.get_a(x, 15) == 255 and 9 <= x <= 22:
            c.px(x, 15, til[3])
    for y in range(10, 22):
        if c.get_a(16, y) == 255 and 11 <= y <= 20:
            c.px(16, y, til[3])
    # 4) Cool sky-tinted inner water sheen
    c.ellipse(14.5, 14.5, 4.8, 3.0, gls[4])
    c.ellipse(19.0, 13.2, 3.0, 2.0, gls[4])
    c.ellipse(14.0, 14.0, 2.8, 1.6, gls[5])

    # 5) Crisp top-left water meniscus & daylight sparkles
    sparkles = [
        (10, 12, gls[6]), (11, 11, wht[6]), (12, 11, gls[6]),
        (17, 10, wht[6]), (18, 10, gls[6]),
        (8, 16, gls[6]), (9, 15, wht[6]),
        (15, 14, wht[6]), (21, 16, gls[5]),
    ]
    for sx, sy, sc in sparkles:
        c.px(sx, sy, sc)

    # 6) Scattered satellite splash droplets & beads on surrounding floor
    droplets = [
        (5, 10, 2), (10, 5, 2), (25, 8, 3),
        (26, 19, 2), (7, 24, 2), (19, 25, 3),
    ]
    for dx, dy, sz in droplets:
        if sz == 3:
            c.rect(dx, dy, dx + 2, dy + 1, til[2])
            c.px(dx + 1, dy, gls[4])
            c.px(dx, dy, wht[6])
        else:
            c.rect(dx, dy, dx + 1, dy + 1, til[2])
            c.px(dx, dy + 1, gls[4])
            c.px(dx, dy, wht[6])

    # 7) Freshly snipped green greenhouse leaf clippings & fallen pastel petals lying flat
    # Leaf clipping #1 resting across left puddle margin (x=5..9, y=17..19)
    for lx, ly, lc in [
        (5, 18, fol[3]), (6, 17, grn[5]), (6, 18, fol[4]), (7, 18, grn[4]),
        (7, 19, fol[2]), (8, 18, fol[5]), (9, 19, fol[2]),
    ]:
        c.px(lx, ly, lc)

    # Twin snipped V-leaf clipping near top-right (x=21..25, y=11..14)
    for lx, ly, lc in [
        (21, 13, fol[2]), (22, 12, grn[4]), (23, 12, grn[5]), (22, 13, fol[4]),
        (23, 14, fol[3]), (24, 14, grn[4]), (25, 13, fol[5]),
    ]:
        c.px(lx, ly, lc)

    # Small leaf clipping near bottom (x=13..16, y=23..24)
    for lx, ly, lc in [(13, 24, fol[3]), (14, 23, grn[5]), (15, 23, grn[4]), (15, 24, fol[2]), (16, 24, fol[4])]:
        c.px(lx, ly, lc)

    # Two tiny fallen flower petals (blush-pink & sunny yellow)
    c.px(18, 13, pnk[5])
    c.px(19, 13, pnk[4])
    c.px(12, 20, yel[5])
    c.px(13, 20, yel[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-gh-bench", 3, 2, "Class A", make_gh_bench),
    ("fm-w01-gh-shelf", 3, 3, "Class A", make_gh_shelf),
    ("fm-w01-gh-coldfr", 3, 2, "Class A", make_gh_coldfr),
    ("fm-w01-gh-orchids", 3, 2, "Class A", make_gh_orchids),
    ("fm-w01-gh-hang-r", 3, 3, "Class A", make_gh_hang_r),
    ("fm-w01-gh-pots", 2, 2, "Class A", make_gh_pots),
    ("fm-w01-gh-hose", 2, 2, "Class A", make_gh_hose),
    ("fm-w01-gh-heater", 2, 2, "Class A", make_gh_heater),
    ("fm-w01-gh-florist", 3, 2, "Class A", make_gh_florist),
    ("fm-w01-gh-water-dc", 2, 2, "Class C (decal)", make_gh_water_dc),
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
        "FM01 Farm Valley - Batch fm01_b04 Glass Greenhouse, Planters, Seedlings & Florist (4x QA + 1x | farm-valley.json)",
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

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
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
