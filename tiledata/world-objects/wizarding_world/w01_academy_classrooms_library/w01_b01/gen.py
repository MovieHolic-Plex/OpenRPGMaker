#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W01 batch w01_b01.

Slug: w01_academy_classrooms_library / Batch: w01_b01
Title: 대연회장·만찬 식탁·교수석·촛대 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_brass_goblet(c: Canvas, x: int, y_top: int) -> None:
    """Draw a tiny 3x5 gleaming 3/4 brass goblet at (x..x+2, y_top..y_top+4)."""
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    wod = R["wood"]
    # Rim & cup bowl
    c.px(x, y_top, cre[6])
    c.px(x + 1, y_top, yel[4])
    c.px(x + 2, y_top, yel[2])
    c.px(x, y_top + 1, yel[5])
    c.px(x + 1, y_top + 1, yel[3])
    c.px(x + 2, y_top + 1, ora[2])
    c.px(x + 1, y_top + 2, yel[2])
    # Stem & base
    c.px(x + 1, y_top + 3, yel[4])
    c.px(x, y_top + 4, yel[4])
    c.px(x + 1, y_top + 4, yel[3])
    c.px(x + 2, y_top + 4, wod[1])


# ---------------------------------------------------------------------------
# 1. wz-w01-hall-high-table (4x2 = 64x32, Class A)
# Ornate gothic oak headmasters dais banquet table draped in crimson velvet
# runner with brass goblets.
# ---------------------------------------------------------------------------
def make_hall_high_table() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    stn = R["stone"]
    red = R["red"]
    mapl = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Soft bottom-right contact shadow
    c.rect(3, 29, 62, 30, asp[0])
    c.hline(5, 61, 31, pav[0])

    # Raised gothic stone dais platform (x=1..61, y=21..29)
    c.rect(1, 21, 61, 29, stn[0])
    # 3/4 top deck of stone dais visible around sides & front tread (y=22..25)
    c.rect(2, 22, 60, 25, stn[4])
    c.hline(2, 60, 22, stn[5])
    c.vline(2, 22, 25, stn[5])
    c.vline(60, 22, 25, stn[2])
    c.hline(2, 60, 25, stn[6])  # sunlit front step nosing
    # Dais front stone riser (y=26..28)
    c.rect(2, 26, 60, 28, stn[3])
    c.hline(2, 60, 26, stn[2])
    c.hline(2, 60, 28, stn[1])
    for jx in (11, 21, 42, 52):
        c.vline(jx, 26, 28, stn[1])
        c.vline(jx + 1, 26, 27, stn[4])
        c.px(jx, 23, stn[3])

    # Central crimson dais stair carpet strip (x=22..41, y=24..29)
    c.rect(22, 25, 41, 28, mapl[2])
    c.hline(23, 40, 25, red[2])
    c.vline(22, 25, 28, yel[3])
    c.vline(41, 25, 28, yel[2])
    c.hline(23, 40, 26, yel[3])  # brass stair-rod

    # Main Gothic Oak Banquet Table body (x=5..57, y=4..25)
    c.rect(5, 4, 57, 24, dkw[0])

    # 3/4 Tabletop plane (x=6..56, y=5..13 -> 9px tall top plane)
    c.rect(6, 5, 56, 13, wod[4])
    c.hline(6, 56, 5, ced[4])   # rear sunlit chamfer
    c.vline(6, 5, 13, ced[5])   # left sunlit edge
    c.vline(56, 5, 13, wod[2])  # right shaded edge
    # Oak plank grain lines across tabletop
    for py, col in [(7, wod[5]), (8, flw[3]), (10, wod[3]), (11, wod[5])]:
        c.hline(7, 55, py, col)
    for gx, gy in [(9, 6), (10, 9), (53, 8), (54, 11)]:
        c.px(gx, gy, ced[4])
    c.hline(6, 56, 13, ced[5])  # crisp front oak lip
    c.hline(6, 56, 14, dkw[0])  # overhang shadow under tabletop

    # Lush crimson velvet table runner along tabletop (x=11..51, y=7..13)
    c.rect(11, 7, 51, 12, red[2])
    c.hline(11, 51, 7, yel[3])   # rear gold trim
    c.hline(11, 51, 12, yel[4])  # front gold trim
    c.vline(11, 7, 12, yel[4])
    c.vline(51, 7, 12, ora[3])
    # Subtle velvet weave dither on runner
    for rx in range(13, 50, 3):
        c.px(rx, 8, red[3])
        c.px(rx + 1, 10, mapl[2])
    c.hline(12, 50, 13, red[3])

    # Front Gothic Oak Elevation (x=6..56, y=15..24)
    c.rect(6, 15, 56, 24, dkw[2])
    # Heavy carved corner legs (x=6..9 and x=53..56) & inner pilasters (x=21..22, 40..41)
    for lx in (6, 53):
        c.rect(lx, 15, lx + 3, 24, wod[3])
        c.vline(lx, 15, 24, wod[5])
        c.vline(lx + 3, 15, 24, dkw[1])
        c.px(lx + 1, 16, yel[4])  # brass rosette stud
        c.hline(lx, lx + 3, 24, wod[4])  # carved foot block

    # Gothic trefoil blind-arch panels on left (x=10..21) and right (x=41..52)
    for side_x0 in (10, 41):
        c.hline(side_x0, side_x0 + 11, 15, wod[3])
        c.hline(side_x0, side_x0 + 11, 23, wod[4])
        c.hline(side_x0, side_x0 + 11, 24, dkw[1])
        for ai in range(3):
            ax = side_x0 + ai * 4
            c.vline(ax, 16, 22, wod[3])
            c.vline(ax + 3, 16, 22, dkw[1])
            # Pointed gothic arch recess
            c.rect(ax + 1, 17, ax + 2, 22, dkw[0])
            c.px(ax + 1, 16, dkw[1])
            c.px(ax + 2, 16, dkw[0])
            c.px(ax + 1, 22, wod[2])

    # Central crimson & gold gothic frontal banner hanging over front (x=23..39, y=13..24)
    c.rect(23, 13, 39, 22, mapl[2])
    c.hline(23, 39, 13, red[3])
    c.hline(23, 39, 14, mapl[0])  # fold shadow at table lip
    c.rect(24, 15, 38, 21, red[2])
    # Gold embroidered border & triple gothic pointed hem with fringe
    c.vline(23, 13, 22, yel[4])
    c.vline(39, 13, 22, ora[3])
    for px_off, tip_y in [(25, 24), (31, 25), (37, 24)]:
        c.hline(px_off - 1, px_off + 1, 22, red[2])
        c.px(px_off, 23, yel[4])
        c.px(px_off - 1, 23, ora[3])
        c.px(px_off + 1, 23, ora[3])
        c.px(px_off, tip_y, yel[5])
    c.hline(24, 38, 22, yel[3])
    # Embroidered gold academy crest in center of banner (x=29..33, y=16..20)
    c.rect(29, 16, 33, 19, yel[4])
    c.px(29, 16, cre[6])
    c.px(31, 20, yel[4])
    c.rect(30, 17, 32, 18, red[3])
    c.px(31, 17, yel[5])

    # Tableware: pewter plates, brass goblets, flagon, and headmaster candelabra
    for px_plate in (13, 21, 39, 47):
        c.rect(px_plate, 9, px_plate + 3, 10, stl[4])
        c.px(px_plate, 9, cwh[5])
        c.px(px_plate + 3, 10, stl[2])

    # Headmaster central golden charger plate (x=29..33, y=8..11)
    c.rect(29, 8, 33, 10, yel[4])
    c.hline(30, 32, 8, cre[6])
    c.rect(30, 9, 32, 10, ora[3])
    c.px(31, 9, yel[5])

    # Brass goblets along the table
    for gx in (9, 17, 44):
        draw_brass_goblet(c, gx, 5)

    # Grand jeweled headmaster chalice at x=35..37, y=4..9
    c.hline(35, 37, 4, cre[6])
    c.rect(35, 5, 37, 6, yel[4])
    c.px(35, 5, yel[5])
    c.px(36, 6, red[3])  # ruby gem on chalice
    c.px(37, 6, ora[2])
    c.px(36, 7, yel[3])
    c.px(36, 8, yel[4])
    c.hline(35, 37, 9, yel[4])
    c.px(37, 9, wod[1])

    # Brass wine flagon on right (x=52..54, y=4..10)
    c.px(53, 4, cre[6])
    c.hline(52, 53, 5, yel[4])
    c.rect(52, 6, 54, 9, yel[3])
    c.vline(52, 6, 9, yel[5])
    c.vline(54, 6, 9, ora[2])
    c.px(55, 6, yel[3])  # handle
    c.px(55, 7, yel[2])
    c.hline(52, 54, 10, ora[2])

    # 3-branch headmaster table candelabrum (x=24..28, y=1..9)
    c.vline(26, 5, 8, yel[4])
    c.hline(25, 27, 9, yel[4])
    c.hline(24, 28, 6, yel[3])
    for cx_c, cy_top in [(24, 2), (26, 1), (28, 2)]:
        c.px(cx_c, cy_top, ora[4])          # flame tip
        c.px(cx_c, cy_top + 1, yel[5])      # bright flame
        c.vline(cx_c, cy_top + 2, 5, cre[6])  # ivory candle

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-hall-house-bench (3x1 = 48x16, Class A)
# Heavy dark carved oak long banquet bench with gothic trefoil side supports.
# ---------------------------------------------------------------------------
def make_hall_house_bench() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 13, 45, 14, asp[0])
    c.hline(5, 12, 15, asp[0])
    c.hline(36, 43, 15, asp[0])

    # 3/4 Heavy Oak Seat Top Plane (x=2..45, y=2..7 -> 6px tall = 43% of bench height)
    c.rect(2, 2, 45, 8, dkw[0])
    c.rect(3, 3, 44, 7, wod[4])
    c.hline(3, 44, 2, dkw[2])   # soft dark oak rear edge
    c.hline(3, 44, 3, ced[4])   # sunlit rear-top bevel
    c.vline(3, 3, 7, ced[5])    # sunlit left end-grain
    c.vline(44, 3, 7, wod[2])   # shaded right end-grain

    # Twin heavy plank seam + mortise dowel pegs + natural oak grain
    c.hline(4, 43, 5, dkw[2])
    c.hline(4, 43, 6, wod[5])
    c.hline(3, 44, 7, ced[4])   # crisp front bullnose highlight
    for px_d in (7, 9, 38, 40):
        c.px(px_d, 4, ced[5])
        c.px(px_d, 6, dkw[3])
    for gx, gy, gc in [(14, 4, wod[5]), (15, 4, ced[4]), (23, 6, wod[3]), (31, 4, wod[3]), (33, 6, ced[4])]:
        c.px(gx, gy, gc)

    # Carved gothic scalloped apron under seat (x=5..42, y=9..10)
    c.rect(5, 9, 42, 10, dkw[3])
    for nx in range(13, 36, 4):
        c.px(nx, 10, dkw[0])
        c.px(nx + 2, 9, yel[3])  # small brass stud

    # Low mortise-and-tenon stretcher beam (x=11..36, y=11..12) + wedged outer tusks
    c.hline(11, 36, 11, wod[3])
    c.hline(11, 36, 12, dkw[1])
    c.rect(3, 11, 4, 12, wod[4])
    c.px(3, 12, dkw[1])
    c.rect(43, 11, 44, 12, wod[2])

    # Left & Right Gothic Trefoil Slab Trestle Supports (x=5..11 and x=36..42, y=9..14)
    for lx in (5, 36):
        c.rect(lx, 9, lx + 6, 13, dkw[0])
        c.rect(lx + 1, 9, lx + 5, 13, wod[3])
        c.vline(lx + 1, 9, 13, wod[4])
        c.vline(lx + 5, 9, 13, dkw[2])
        # Pierced gothic trefoil cutout inside slab leg
        c.vline(lx + 3, 10, 12, asp[0])
        c.px(lx + 2, 11, asp[0])
        c.px(lx + 4, 11, asp[0])
        # Splayed carved gothic trestle shoe foot (y=13..14)
        c.rect(lx - 1, 13, lx + 7, 14, dkw[0])
        c.hline(lx, lx + 6, 13, wod[4])
        c.hline(lx, lx + 6, 14, dkw[2])
        c.px(lx + 3, 13, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-hall-owl-lectern (2x3 = 32x48, Class A)
# Tall brass owl-winged podium lectern standing on an octagonal carved stone base.
# ---------------------------------------------------------------------------
def make_hall_owl_lectern() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    cre = R["cream"]
    kin = R["kinari"]
    stn = R["stone"]
    wod = R["wood"]
    red = R["red"]
    mapl = R["maple"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.ellipse(16.5, 44.5, 10.5, 2.2, asp[0])
    c.hline(8, 25, 46, pav[0])

    # Octagonal Carved Stone Base (x=5..26, y=30..45)
    # Stepped lower octagonal plinth (x=5..26, y=40..45)
    c.rect(6, 40, 25, 44, stn[0])
    c.hline(8, 23, 39, stn[0])
    c.hline(8, 23, 45, stn[0])
    # 3/4 top octagonal bevels (y=40..41)
    c.rect(7, 40, 11, 41, stn[6])
    c.rect(12, 40, 19, 41, stn[5])
    c.rect(20, 40, 24, 41, stn[3])
    # Vertical octagonal plinth facets (y=42..44)
    c.rect(7, 42, 11, 44, stn[5])
    c.rect(12, 42, 19, 44, stn[4])
    c.rect(20, 42, 24, 44, stn[2])
    c.vline(11, 40, 44, stn[3])
    c.vline(20, 40, 44, stn[1])

    # Carved octagonal gothic stone shaft (x=8..23, y=31..39)
    c.rect(8, 31, 23, 39, stn[0])
    c.rect(9, 31, 11, 39, stn[5])
    c.rect(12, 31, 19, 39, stn[4])
    c.rect(20, 31, 22, 39, stn[2])
    # Twin recessed gothic lancet niches on front stone face
    for nx in (13, 17):
        c.rect(nx, 33, nx + 1, 38, stn[1])
        c.px(nx, 33, stn[0])
        c.px(nx + 1, 38, stn[3])

    # Upper stone capital & gleaming brass collar (x=7..24, y=28..31)
    c.hline(7, 24, 31, stn[6])
    c.rect(8, 29, 23, 30, yel[0])
    c.hline(9, 15, 29, yel[5])
    c.hline(16, 22, 29, yel[3])
    c.hline(9, 22, 30, ora[2])

    # Brass perch sphere & gripping owl talons (x=11..20, y=26..28)
    c.rect(11, 26, 20, 28, yel[0])
    c.rect(12, 26, 15, 28, yel[4])
    c.rect(16, 26, 19, 28, ora[2])
    c.px(13, 27, cre[6])
    # Talons
    for tx in (12, 13, 18, 19):
        c.px(tx, 26, yel[5])
        c.px(tx, 27, ora[3])

    # Outstretched Sculpted Brass Owl Wings (x=2..29, y=12..24)
    # Wing silhouette stepping upward & outward to support lectern tray
    for dx in range(1, 8):
        lx = 12 - dx  # 11 down to 5
        rx = 19 + dx  # 20 up to 26
        y_top = 13
        y_bot = 25 - dx
        # Left wing (sunlit gold)
        c.vline(lx, y_top, y_bot + 1, yel[0])
        c.vline(lx, y_top + 1, y_bot, yel[4] if dx % 2 == 1 else yel[5])
        c.px(lx, y_top + 1, cre[5])
        if y_bot - y_top >= 4:
            c.px(lx, y_top + 4, ora[2])  # feather tier groove
        # Right wing (shaded antique brass)
        c.vline(rx, y_top, y_bot + 1, yel[0])
        c.vline(rx, y_top + 1, y_bot, yel[3] if dx % 2 == 1 else strw[3])
        c.px(rx, y_top + 1, yel[4])
        if y_bot - y_top >= 4:
            c.px(rx, y_top + 4, ora[1])
    # Wingtip outer primaries at x=3..4 and x=27..28
    for wx, col_hi, col_mid in [(4, cre[5], yel[4]), (3, yel[5], ora[3]), (27, yel[4], ora[2]), (28, yel[3], yel[1])]:
        c.vline(wx, 12, 17, yel[0])
        c.px(wx, 13, col_hi)
        c.vline(wx, 14, 16, col_mid)

    # Sculpted Brass Owl Torso & Head (x=11..20, y=13..25)
    c.rect(11, 14, 20, 25, yel[0])
    # Scalloped golden breast plumage (y=19..25)
    c.rect(12, 19, 19, 25, yel[3])
    for py in range(19, 26):
        for px_b in range(12, 20):
            if (px_b + py) % 2 == 0:
                c.px(px_b, py, yel[4] if px_b <= 15 else ora[2])
            else:
                c.px(px_b, py, cre[5] if px_b == 13 and py < 23 else yel[2])

    # Owl Head, Ear Tufts, Amber Eyes & Hooked Beak (x=11..20, y=13..19)
    c.rect(12, 14, 19, 18, yel[4])
    c.rect(16, 14, 19, 18, yel[3])
    # Ear tufts
    c.px(11, 13, cre[6])
    c.px(12, 13, yel[5])
    c.px(20, 13, yel[4])
    c.px(19, 13, yel[3])
    # Owl eyes
    c.rect(13, 15, 14, 16, ora[4])
    c.px(13, 15, cre[6])
    c.px(14, 16, wod[0])
    c.rect(17, 15, 18, 16, ora[4])
    c.px(17, 15, cre[6])
    c.px(18, 16, wod[0])
    # Hooked brass beak
    c.px(15, 16, cre[6])
    c.px(16, 16, yel[5])
    c.px(15, 17, yel[5])
    c.px(16, 17, ora[3])
    c.px(15, 18, ora[2])

    # 3/4 Slanted Brass Reading Desk & Open Enchanted Tome (x=4..27, y=2..13)
    c.rect(4, 2, 27, 12, wod[0])
    c.rect(5, 3, 26, 11, yel[3])
    c.hline(5, 26, 2, yel[4])
    c.vline(5, 3, 11, yel[5])
    c.vline(26, 3, 11, ora[2])
    # Raised front brass book-stop ledge (y=11..12)
    c.hline(4, 27, 11, cre[5])
    c.hline(4, 27, 12, ora[2])
    for fx in range(6, 26, 3):
        c.px(fx, 12, yel[4])

    # Open Two-Page Spell Tome resting on lectern (x=7..24, y=3..10)
    c.rect(7, 3, 24, 10, mapl[1])   # dark crimson leather cover edge
    c.rect(8, 4, 15, 9, cre[6])     # sunlit left parchment page
    c.rect(16, 4, 23, 9, cre[5])    # right parchment page
    c.vline(15, 4, 9, kin[3])       # center spine gutter
    c.vline(16, 4, 9, cre[4])
    # Illuminated rubric & rune script lines
    c.rect(9, 5, 10, 6, red[3])
    c.px(9, 5, yel[4])
    for ry in (5, 7, 8):
        c.hline(11 if ry == 5 else 9, 14, ry, strw[2])
        c.hline(17, 22, ry, strw[2])
    # Crimson & gold silk bookmark ribbon draping over front ledge (x=15..16, y=10..15)
    c.vline(15, 10, 14, red[3])
    c.vline(16, 10, 13, mapl[2])
    c.px(15, 15, yel[5])
    c.px(16, 14, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-hall-candelabra (1x3 = 16x48, Class A)
# Tall wrought-iron and brass floor candelabra holding seven glowing ivory
# candles with wax drips.
# ---------------------------------------------------------------------------
def make_hall_candelabra() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 44, 14, 45, asp[0])
    c.hline(5, 12, 46, asp[0])

    # Tripod Wrought-Iron & Brass Base (x=2..13, y=38..45)
    # Left & right scrolled iron legs
    for lx, dx in [(5, -1), (10, 1)]:
        c.px(lx, 40, kur[2])
        c.px(lx + dx, 41, stl[3] if dx < 0 else kur[2])
        c.px(lx + 2 * dx, 42, stl[4] if dx < 0 else kur[2])
        c.rect(lx + 2 * dx, 43, lx + 3 * dx, 44, kur[0])
        c.px(lx + 3 * dx, 43, yel[4] if dx < 0 else yel[3])  # brass ball foot
    # Central projecting 3/4 front tripod foot (x=7..8, y=41..45)
    c.rect(6, 38, 9, 41, kur[0])
    c.rect(6, 39, 7, 40, yel[4])
    c.rect(8, 39, 9, 40, ora[2])
    c.rect(7, 41, 8, 45, kur[0])
    c.px(7, 42, stl[4])
    c.px(7, 44, yel[5])
    c.px(8, 44, ora[3])

    # Tall Fluted Wrought-Iron & Brass Shaft (x=6..9, y=18..38)
    c.vline(7, 18, 38, stl[3])
    c.vline(8, 18, 38, kur[1])
    for ky in (22, 28, 34):
        c.hline(6, 9, ky, yel[4])
        c.px(6, ky, cre[5])
        c.px(9, ky, ora[2])
        c.hline(6, 9, ky + 1, ora[2])
        c.px(7, ky + 1, yel[3])

    # Gothic Scrolling Wrought-Iron & Brass 7-Branch Arms (x=1..14, y=12..22)
    # Outer arms curving from (1,17) and (14,17) down to central hub y=21
    arm_pixels = [
        # Outer pair arms
        (1, 17, stl[3]), (1, 18, kur[1]), (2, 19, stl[3]), (3, 20, yel[3]), (4, 21, stl[3]), (5, 21, yel[4]), (6, 21, kur[1]),
        (14, 17, kur[2]), (14, 18, kur[1]), (13, 19, kur[2]), (12, 20, ora[2]), (11, 21, kur[2]), (10, 21, yel[3]), (9, 21, kur[1]),
        # Mid pair arms
        (3, 15, stl[3]), (3, 16, kur[1]), (4, 17, stl[3]), (5, 18, yel[4]), (6, 19, kur[1]),
        (12, 15, kur[2]), (12, 16, kur[1]), (11, 17, kur[2]), (10, 18, yel[3]), (9, 19, kur[1]),
        # Inner pair arms
        (5, 13, stl[3]), (5, 14, yel[3]), (6, 15, stl[3]), (6, 16, kur[1]),
        (10, 13, kur[2]), (10, 14, ora[2]), (9, 15, kur[2]), (9, 16, kur[1]),
        # Decorative gothic under-scrolls
        (3, 22, yel[3]), (4, 22, kur[1]), (12, 22, ora[2]), (11, 22, kur[1]),
    ]
    for ax, ay, acol in arm_pixels:
        c.px(ax, ay, acol)

    # 6 Flanking Ivory Candles (x = 1, 3, 5, 10, 12, 14) with wax drips & flames
    flanking = [
        (1, 7, 16, True),
        (3, 5, 14, False),
        (5, 3, 12, True),
        (10, 3, 12, False),
        (12, 5, 14, True),
        (14, 7, 16, False),
    ]
    for cx_c, y_flame, y_cup, has_drip in flanking:
        # Glowing flame (2px tall)
        c.px(cx_c, y_flame, ora[4])
        c.px(cx_c, y_flame + 1, yel[5])
        # Ivory candle body
        for wy in range(y_flame + 2, y_cup):
            c.px(cx_c, wy, cre[6] if wy < y_flame + 5 else cre[5])
        c.px(cx_c, y_cup - 1, kin[3])
        # Brass bobeche drip saucer
        c.px(cx_c, y_cup, yel[4] if cx_c < 8 else yel[3])
        if has_drip:
            c.px(cx_c, y_cup + 1, cre[5])  # trailing wax icicle drip

    # 7th Center Pinnacle Master Candle (x=7..8, y=1..11)
    c.px(7, 1, ora[4])
    c.px(7, 2, cre[6])
    c.px(8, 2, yel[5])
    c.px(7, 3, yel[5])
    c.px(8, 3, ora[4])
    for wy in range(4, 11):
        c.px(7, wy, cre[6])
        c.px(8, wy, cre[4])
    c.px(7, 7, cre[5])
    c.hline(6, 9, 11, yel[4])
    c.px(6, 11, cre[5])
    c.px(9, 11, ora[2])
    c.px(7, 12, cre[6])  # center wax drip over bobeche
    c.vline(7, 13, 17, yel[4])
    c.vline(8, 13, 17, ora[2])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-hall-feast-roast (3x2 = 48x32, Class A)
# Oak banquet side-table loaded with golden roast platter, bread basket,
# and pewter pitchers.
# ---------------------------------------------------------------------------
def make_hall_feast_roast() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    strw = R["straw"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cre = R["cream"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 46, 30, asp[0])

    # Lower oak stretcher shelf & rear leg peeks (x=6..41, y=21..27)
    c.rect(7, 21, 9, 27, dkw[1])
    c.rect(38, 21, 40, 27, dkw[0])
    c.rect(6, 23, 41, 26, dkw[0])
    c.rect(7, 24, 40, 25, wod[3])
    c.hline(7, 40, 24, wod[4])
    # Stacked spare pewter serving trays on lower shelf (x=15..29, y=22..25)
    c.rect(15, 22, 29, 24, stl[1])
    c.hline(16, 28, 22, cwh[4])
    c.hline(16, 28, 23, stl[4])
    c.hline(16, 28, 24, stl[2])

    # Oak Banquet Side-Table Top & Apron (x=2..45, y=6..21)
    c.rect(2, 6, 45, 20, dkw[0])
    # 3/4 Tabletop plane (x=3..44, y=7..16 -> 10px deep top plane)
    c.rect(3, 7, 44, 16, wod[4])
    c.hline(3, 44, 7, ced[4])
    c.vline(3, 7, 16, ced[5])
    c.vline(44, 7, 16, wod[2])
    c.hline(4, 43, 10, wod[5])
    c.hline(4, 43, 13, wod[3])
    c.hline(3, 44, 16, ced[5])  # crisp front lip
    c.hline(3, 44, 17, dkw[0])  # under-lip shadow

    # Carved front oak apron & sturdy front turned legs (y=18..29)
    c.rect(3, 18, 44, 20, wod[2])
    c.hline(4, 43, 19, dkw[2])
    for bx in (9, 38):
        c.px(bx, 19, yel[4])
    for lx in (3, 40):
        c.rect(lx, 18, lx + 4, 29, dkw[0])
        c.rect(lx + 1, 18, lx + 3, 28, wod[3])
        c.vline(lx + 1, 18, 28, wod[5])
        c.vline(lx + 3, 18, 28, dkw[1])
        c.hline(lx + 1, lx + 3, 22, ced[4])  # turned ring knop
        c.hline(lx + 1, lx + 3, 27, ced[4])

    # Cream & gold embroidered linen runner across center (x=13..33, y=7..20)
    c.rect(13, 7, 33, 20, cre[2])
    c.rect(14, 7, 32, 16, cre[5])
    c.vline(14, 7, 19, yel[4])
    c.vline(32, 7, 19, yel[3])
    c.hline(14, 32, 17, cre[2])  # fold over lip
    c.rect(15, 18, 31, 19, cre[4])
    c.hline(14, 32, 20, yel[4])

    # 1) Left: Woven Wicker Bread Basket brimming with golden loaves (x=4..12, y=6..15)
    c.rect(4, 10, 12, 14, wod[0])
    c.rect(5, 10, 11, 14, strw[3])
    for wx in range(5, 12):
        for wy in range(11, 14):
            c.px(wx, wy, strw[4] if (wx + wy) % 2 == 0 else ced[3])
    c.hline(5, 11, 10, strw[5])
    # Crusty golden bread loaves & rolls inside basket (y=6..10)
    c.rect(5, 7, 8, 9, flw[4])
    c.hline(6, 7, 6, flw[5])
    c.px(6, 7, cre[6])  # scored crust slash
    c.rect(8, 7, 11, 9, ora[3])
    c.hline(9, 10, 7, flw[5])
    c.px(9, 8, cre[5])

    # 2) Center: Gleaming Oval Silver Platter & Golden Glazed Roast (x=13..33, y=3..15)
    c.ellipse(23.0, 11.5, 9.5, 3.6, stl[1])
    c.ellipse(23.0, 11.2, 8.8, 3.0, stl[5])
    c.ellipse(23.0, 11.2, 7.5, 2.2, stl[3])
    c.hline(16, 26, 8, cwh[5])
    c.hline(17, 27, 14, cwh[5])

    # Herb & roasted apple garnish around platter rim
    for gx, gy, gcol in [
        (15, 11, fol[3]), (16, 12, fol[5]), (17, 12, red[3]),
        (29, 12, fol[4]), (30, 11, fol[3]), (28, 12, red[4]), (20, 13, fol[4]),
    ]:
        c.px(gx, gy, gcol)

    # Plump Golden Roast Bird/Joint (x=16..29, y=3..12)
    c.ellipse(22.0, 8.0, 5.8, 4.2, wod[0])
    c.ellipse(22.0, 8.0, 5.0, 3.4, flw[3])
    c.ellipse(21.2, 7.2, 3.8, 2.5, ora[4])
    c.ellipse(20.5, 6.3, 2.3, 1.4, yel[4])
    c.px(20, 6, cre[6])  # crispy honey-glaze specular highlight
    c.px(21, 6, yel[5])
    # Roast drumstick & white paper bone frill on right (x=25..31, y=7..10)
    c.rect(25, 7, 28, 9, flw[4])
    c.hline(25, 27, 7, ora[4])
    c.hline(25, 28, 10, wod[1])
    c.rect(29, 7, 30, 9, whi[6])  # chef paper frill cuff
    c.px(30, 8, cwh[4])

    # 3) Right: Tall Pewter Flagon, Gravy Ewer & Brass Goblet (x=34..43, y=2..15)
    # Tall bulbous pewter pitcher (x=35..40, y=2..13)
    c.px(37, 2, cwh[5])              # lid finial
    c.hline(36, 38, 3, stl[5])       # domed lid
    c.hline(36, 38, 4, stl[2])
    c.rect(36, 5, 38, 6, stl[4])     # narrow neck
    c.px(36, 5, cwh[5])
    c.rect(35, 7, 39, 12, stl[0])    # belly contour
    c.rect(35, 7, 36, 11, stl[5])    # left metallic sheen
    c.vline(36, 7, 11, cwh[5])
    c.vline(37, 7, 11, stl[3])
    c.vline(38, 7, 11, ibu[2])
    c.hline(35, 39, 12, stl[4])
    c.hline(35, 39, 13, stl[1])
    # Curved pewter handle (x=40, y=4..9)
    c.px(39, 4, stl[4])
    c.vline(40, 5, 8, stl[4])
    c.px(39, 9, stl[2])

    # Smaller pewter gravy pitcher in foreground right (x=39..43, y=9..15)
    c.rect(40, 10, 42, 14, stl[1])
    c.vline(40, 10, 13, cwh[4])
    c.vline(41, 10, 13, stl[4])
    c.px(39, 10, stl[5])  # pouring spout
    c.vline(43, 11, 13, stl[3])
    c.hline(40, 42, 14, stl[2])

    # Small brass goblet beside platter (x=32..34, y=10..14)
    draw_brass_goblet(c, 32, 10)

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-hall-dessert-tr (2x2 = 32x32, Class A)
# Two-tier brass-trimmed wooden serving trolley stacked with treacle tarts,
# custard pies, and pudding.
# ---------------------------------------------------------------------------
def make_hall_dessert_tr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    mapl = R["maple"]
    strw = R["straw"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    fol = R["foliage"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asp[0])

    # Rear wheel peeks & rear posts for 3/4 depth
    for rwx in (8, 21):
        c.rect(rwx, 25, rwx + 2, 27, kur[1])
        c.px(rwx + 1, 26, yel[3])
    c.vline(7, 15, 20, dkw[1])
    c.vline(24, 15, 20, dkw[0])

    # Lower Tier 3/4 Mahogany & Brass Shelf (x=4..27, y=19..25)
    c.rect(4, 19, 27, 25, dkw[0])
    c.rect(5, 20, 26, 23, wod[3])
    c.hline(5, 26, 20, wod[4])
    c.hline(5, 26, 24, yel[4])  # front brass trim bar
    c.px(5, 24, cre[5])
    c.px(26, 24, ora[2])

    # Lower Tier Desserts & Porcelain Stack (y=17..23)
    # Stack of porcelain dessert plates (x=6..10, y=19..22)
    c.rect(6, 20, 10, 22, cwh[2])
    c.hline(6, 10, 20, whi[6])
    c.hline(6, 10, 21, cwh[4])
    # Berry & strawberry cream tartlets (x=12..19, y=19..22)
    for tx, bcol in [(12, red[3]), (16, pnk[3])]:
        c.rect(tx, 21, tx + 2, 22, strw[4])
        c.hline(tx, tx + 2, 20, cre[6])
        c.px(tx + 1, 19, bcol)
    # Gleaming brass cream/custard pitcher on lower right (x=21..24, y=17..22)
    c.hline(21, 23, 17, cre[5])
    c.rect(21, 18, 23, 22, yel[3])
    c.vline(21, 18, 21, yel[5])
    c.vline(23, 18, 21, ora[2])
    c.vline(24, 18, 20, yel[3])

    # Upper Tier 3/4 Tray & Brass Gallery Rail (x=4..27, y=5..15)
    # Curved brass push handles on left & right (x=1..3 and x=28..29, y=8..13)
    c.hline(2, 3, 8, yel[5])
    c.vline(1, 9, 12, yel[4])
    c.px(1, 9, cre[6])
    c.hline(2, 3, 13, ora[2])
    c.px(28, 8, yel[4])
    c.vline(29, 9, 12, yel[3])
    c.px(28, 13, ora[2])

    # Brass rear/side gallery rail (x=4..27, y=5..7)
    c.hline(5, 26, 5, yel[4])
    for sx in range(5, 27, 3):
        c.px(sx, 6, yel[3])

    c.rect(4, 7, 27, 15, dkw[0])
    c.rect(5, 8, 26, 13, mapl[2])  # rich polished mahogany tray deck
    c.hline(5, 26, 8, wod[5])
    c.hline(5, 26, 13, ced[4])
    c.hline(4, 27, 14, yel[4])     # front brass gallery trim
    c.hline(5, 14, 14, yel[5])
    c.hline(4, 27, 15, dkw[1])

    # Front Turned Corner Posts (x=4..5 and x=26..27, y=15..26)
    for px_p in (4, 26):
        c.rect(px_p, 15, px_p + 1, 26, dkw[0])
        c.vline(px_p, 15, 25, wod[4])
        c.vline(px_p + 1, 15, 25, dkw[2])
        c.px(px_p, 18, yel[4])  # brass collar ring
        c.px(px_p, 24, yel[5])

    # Front Spoked Brass-Rimmed Caster Wheels (x=5..8 and x=23..26, y=26..30)
    for wx in (5, 23):
        c.rect(wx, 26, wx + 3, 30, kur[0])
        c.rect(wx + 1, 27, wx + 2, 29, yel[4])
        c.px(wx + 1, 27, cre[5])
        c.px(wx + 2, 29, ora[2])

    # Upper Tier Desserts (y=2..12):
    # 1) Golden Lattice Treacle Tart (x=6..11, y=8..12)
    c.rect(6, 9, 11, 12, strw[2])
    c.hline(6, 11, 8, strw[5])
    c.rect(7, 9, 10, 11, ora[3])
    for lx, ly in [(7, 9), (9, 9), (8, 10), (10, 10), (7, 11), (9, 11)]:
        c.px(lx, ly, yel[5])

    # 2) Elevated Domed Plum/Chocolate Pudding with Icing & Holly (x=13..18, y=2..12)
    c.hline(14, 17, 12, stl[3])
    c.hline(13, 18, 11, cwh[5])  # silver pedestal cake plate
    c.rect(13, 6, 18, 10, dkw[1])
    c.rect(14, 5, 17, 10, cha[3])
    c.vline(14, 6, 9, cha[4])
    # Snowy white icing drizzle across pudding dome
    c.hline(14, 17, 5, whi[6])
    c.hline(13, 18, 6, whi[6])
    c.px(14, 7, whi[6])
    c.px(16, 7, cwh[4])
    c.px(18, 7, cwh[4])
    # Holly leaves & bright red berry crown at y=3..4
    c.px(14, 4, fol[4])
    c.px(17, 4, fol[3])
    c.px(15, 3, red[4])
    c.px(16, 4, red[3])

    # 3) Creamy Custard Pie with Ruby Berries (x=20..25, y=8..12)
    c.rect(20, 9, 25, 12, ced[3])
    c.hline(20, 25, 8, ced[5])
    c.rect(21, 9, 24, 11, yel[5])
    c.px(21, 9, cre[6])
    c.px(22, 10, red[3])
    c.px(24, 10, red[4])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-hall-hourglass (2x3 = 32x48, Class A)
# Tall gothic brass frame holding twin glass hourglass columns filled with
# glowing ruby and emerald gems.
# ---------------------------------------------------------------------------
def make_hall_hourglass() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    red = R["red"]
    pnk = R["pink"]
    mapl = R["maple"]
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 29, 46, asp[0])

    # Carved Gothic Plinth Base (x=3..28, y=38..45)
    c.rect(3, 38, 28, 45, dkw[0])
    # 3/4 top plinth shelf (y=38..40)
    c.hline(4, 27, 38, ced[4])
    c.hline(4, 27, 39, wod[4])
    c.hline(4, 27, 40, yel[4])  # brass molding strip
    # Front base panels with House Crest shields (y=41..44)
    c.rect(4, 41, 27, 44, dkw[2])
    # Left Ruby House shield (x=8..12, y=41..43)
    c.rect(8, 41, 12, 43, yel[3])
    c.rect(9, 41, 11, 43, red[3])
    c.px(9, 41, pnk[4])
    # Right Emerald House shield (x=19..23, y=41..43)
    c.rect(19, 41, 23, 43, stl[5])
    c.rect(20, 41, 22, 43, grn[3])
    c.px(20, 41, grn[5])
    # Brass claw feet at bottom corners & center
    for fx in (3, 14, 25):
        c.rect(fx, 44, fx + 3, 45, yel[0])
        c.hline(fx + 1, fx + 2, 44, yel[4])
        c.px(fx + 1, 45, yel[5])

    # 3/4 Gothic Canopy Cap & Three Pointed Brass Finials (x=3..28, y=1..9)
    c.rect(3, 4, 28, 9, dkw[0])
    c.rect(4, 4, 27, 7, wod[4])
    c.hline(4, 27, 4, ced[5])
    c.hline(4, 27, 7, yel[4])  # brass cornice molding
    c.hline(4, 27, 8, ora[2])
    # Three gothic brass spire finials (left x=4..5, center x=15..16, right x=26..27)
    for sx in (4, 15, 26):
        c.px(sx, 1, cre[6])
        c.px(sx, 2, yel[5])
        c.px(sx + 1, 2, ora[3])
        c.px(sx, 3, yel[4])
        c.px(sx + 1, 3, yel[2])

    # Three Vertical Gothic Brass Colonnettes (x=4..5, 15..16, 26..27, y=8..38)
    for px_col in (4, 15, 26):
        c.vline(px_col, 8, 38, yel[4])
        c.vline(px_col + 1, 8, 38, ora[2])
        for ry in (9, 16, 23, 30, 37):
            c.px(px_col, ry, cre[6])
            c.px(px_col + 1, ry, yel[3])

    # Recessed dark gothic backplane behind glass columns (x=6..14 and x=17..25, y=9..37)
    for bx0 in (6, 17):
        c.rect(bx0, 9, bx0 + 8, 37, gls[0])
        # Pointed gothic brass arch tracery at top of bay (y=9..10)
        c.hline(bx0, bx0 + 8, 9, yel[3])
        c.px(bx0, 10, yel[4])
        c.px(bx0 + 1, 10, yel[3])
        c.px(bx0 + 7, 10, ora[2])
        c.px(bx0 + 8, 10, ora[2])

    def draw_hourglass_column(x0: int, gem_cols: list[tuple[int, int, int, int]], mound_top_y: int) -> None:
        """Draw a sculpted tall twin-bulb glass hourglass at x0..x0+8, y=10..37."""
        # Brass top & bottom end-caps (y=10 and y=37)
        c.hline(x0 + 1, x0 + 7, 10, yel[4])
        c.hline(x0 + 1, x0 + 7, 37, yel[4])
        # Brass waist clamp at y=23
        c.hline(x0, x0 + 8, 23, ora[2])
        c.hline(x0 + 2, x0 + 6, 23, yel[4])

        for y in range(11, 37):
            if y == 23:
                half = 1
            elif y in (22, 24):
                half = 2
            elif y in (11, 21, 25, 36):
                half = 3
            else:
                half = 4
            cx = x0 + 4
            lx = cx - half
            rx = cx + half

            # Glass wall outlines & interior cool glass sheen
            c.px(lx, y, gls[3])
            c.px(rx, y, gls[2])
            for gx in range(lx + 1, rx):
                c.px(gx, y, gls[1])

            # Upper gem reserve (y=16..22)
            if 16 <= y <= 22:
                for gx in range(lx + 1, rx):
                    if y == 16 and gx in (lx + 1, rx - 1):
                        continue
                    idx = (gx * 3 + y * 5) % len(gem_cols)
                    c.px(gx, y, gem_cols[idx])

            # Lower gem score mound (y=mound_top_y..36)
            if mound_top_y <= y <= 36:
                for gx in range(lx + 1, rx):
                    # Pyramidal top peak of gem mound
                    dist = abs(gx - cx)
                    if y - mound_top_y < dist - 1:
                        continue
                    idx = (gx * 5 + y * 3) % len(gem_cols)
                    c.px(gx, y, gem_cols[idx])

            # Crisp vertical glass specular reflection along left curvature
            if half >= 3 and y not in (11, 36):
                c.px(lx + 1, y, cwh[5] if y % 4 != 0 else gls[6])

        # Trickling gem mid-drop through the narrow waist!
        c.px(x0 + 4, 23, gem_cols[-1])
        c.px(x0 + 4, 26, gem_cols[-2])

    ruby_gems = [mapl[2], red[2], red[3], red[4], pnk[4], cre[6]]
    emerald_gems = [grn[1], tea[3], grn[3], grn[4], fol[5], cre[6]]

    draw_hourglass_column(6, ruby_gems, mound_top_y=28)
    draw_hourglass_column(17, emerald_gems, mound_top_y=29)

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-hall-goblet-rack (3x3 = 48x48, Class A)
# Carved oak gothic sideboard cabinet displaying polished gold goblets,
# plates, and wine decanters.
# ---------------------------------------------------------------------------
def make_hall_goblet_rack() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    ora = R["orange"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    gls = R["glass"]
    red = R["red"]
    mapl = R["maple"]
    grn = R["green"]
    tea = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 46, 47, asp[0])

    # Top 3/4 Canopy Roof & Carved Gothic Cornice (x=2..45, y=2..10)
    c.rect(2, 2, 45, 10, dkw[0])
    c.rect(3, 3, 44, 7, wod[4])     # 5px deep visible 3/4 top oak roof
    c.hline(3, 44, 3, ced[5])       # sunlit rear-top bevel
    c.vline(3, 3, 7, ced[5])
    c.vline(44, 3, 7, wod[2])
    c.hline(4, 43, 5, wod[5])       # plank grain
    c.hline(3, 44, 7, ced[4])       # front cornice bullnose lip
    # Carved gothic frieze with brass quatrefoil studs (y=8..10)
    c.rect(3, 8, 44, 9, wod[2])
    c.hline(3, 44, 10, dkw[0])
    for fx in range(6, 43, 6):
        c.px(fx, 8, yel[5])
        c.px(fx + 1, 9, ora[3])
        c.px(fx + 3, 9, dkw[1])

    # Upper Open Display Hutch (x=4..43, y=11..27)
    c.rect(4, 11, 43, 27, dkw[0])
    # Carved oak side stiles (x=4..6 and x=41..43)
    for sx in (4, 41):
        c.rect(sx + 1, 11, sx + 2, 27, wod[3])
        c.vline(sx + 1, 11, 27, wod[4])
    # Tongue-and-groove dark oak backwall (x=7..40, y=11..27)
    c.rect(7, 11, 40, 27, dkw[1])
    for gx in range(10, 40, 4):
        c.vline(gx, 11, 27, dkw[0])
        c.vline(gx + 1, 11, 27, dkw[2])

    # Mid hutch shelf (x=6..41, y=19..20)
    c.hline(6, 41, 19, ced[4])
    c.hline(6, 41, 20, dkw[0])

    # Shelf 1 Displays (y=12..18): 3 Upright Ceremonial Plates + 2 Gold Chalices
    # Left Gold Solar Charger Plate (x=9..15, y=12..18)
    c.ellipse(12.0, 15.0, 3.2, 3.2, ora[2])
    c.ellipse(12.0, 15.0, 2.4, 2.4, yel[4])
    c.px(11, 13, cre[6])
    c.px(12, 15, yel[5])
    # Center Silver Moon Charger Plate (x=21..26, y=12..18)
    c.ellipse(23.5, 15.0, 3.0, 3.2, stl[3])
    c.ellipse(23.5, 15.0, 2.1, 2.2, stl[5])
    c.px(22, 13, cwh[5])
    c.px(23, 15, cwh[5])
    # Right Embossed Gold Charger Plate (x=32..38, y=12..18)
    c.ellipse(35.0, 15.0, 3.2, 3.2, ora[2])
    c.ellipse(35.0, 15.0, 2.4, 2.4, yel[4])
    c.px(34, 13, cre[6])
    c.px(35, 15, ora[3])
    # Flanking brass chalices on Shelf 1 (x=17..19 and x=28..30, y=14..18)
    draw_brass_goblet(c, 17, 14)
    draw_brass_goblet(c, 28, 14)

    # Protruding 3/4 Oak Sideboard Counter Deck (x=2..45, y=28..32)
    c.rect(2, 28, 45, 33, dkw[0])
    c.rect(3, 28, 44, 32, wod[4])
    c.hline(3, 44, 28, wod[5])
    c.vline(3, 28, 32, ced[5])
    c.vline(44, 28, 32, wod[2])
    c.hline(3, 44, 32, ced[5])  # crisp front counter lip

    # Shelf 2 / Back Counter Displays (y=21..28): 4 Gold Goblets + 2 Crystal Wine Decanters
    for gx in (8, 13, 18, 23):
        draw_brass_goblet(c, gx, 23)

    # Ruby Crystal Wine Decanter (x=28..32, y=21..28)
    c.px(30, 21, yel[5])             # gold stopper
    c.vline(30, 22, 23, cwh[5])      # glass neck
    c.rect(28, 24, 32, 27, gls[3])   # crystal bulb
    c.rect(29, 25, 31, 27, red[3])   # crimson wine fill
    c.px(29, 24, cwh[5])             # crystal specular
    c.px(31, 27, mapl[1])
    c.hline(29, 31, 28, gls[4])

    # Emerald Vintage Elixir Decanter (x=35..38, y=22..28)
    c.hline(36, 37, 22, yel[4])
    c.rect(36, 23, 37, 24, gls[5])
    c.rect(35, 25, 38, 28, tea[3])
    c.rect(36, 26, 37, 27, grn[4])
    c.px(35, 25, cwh[5])

    # Forward 3/4 Counter Props: Silver tray on left & folded crimson velvet napkin on right
    c.rect(6, 29, 14, 31, stl[2])
    c.hline(7, 13, 29, cwh[5])
    c.hline(7, 13, 30, stl[5])
    c.rect(35, 29, 41, 31, red[2])
    c.hline(35, 41, 29, red[3])
    c.px(41, 31, yel[4])

    # Lower Enclosed Gothic Cupboard Doors & Bracket Feet (x=3..44, y=34..45)
    c.rect(3, 34, 44, 43, dkw[0])
    c.rect(4, 34, 43, 42, wod[3])
    # Three recessed gothic linenfold cupboard doors
    for dx0, handle_x in [(6, 14), (19, 27), (32, 33)]:
        c.rect(dx0, 35, dx0 + 9, 41, dkw[0])
        c.rect(dx0 + 1, 35, dx0 + 8, 41, dkw[2])
        # Gothic linenfold vertical ridges inside panel
        for lx in (dx0 + 2, dx0 + 4, dx0 + 6):
            c.vline(lx, 36, 40, wod[2])
            c.px(lx, 36, wod[3])
        # Wrought-iron strap hinges
        hx = dx0 if handle_x > dx0 + 4 else dx0 + 8
        c.hline(hx, hx + 1, 36, stl[2])
        c.hline(hx, hx + 1, 40, stl[2])
        # Gleaming brass ring pull
        c.px(handle_x, 38, yel[5])
        c.px(handle_x, 39, ora[3])

    # Molded oak base skirt & sturdy bracket feet (y=43..45)
    c.hline(3, 44, 43, ced[4])
    for fx0 in (3, 21, 39):
        c.rect(fx0, 44, fx0 + 5, 45, dkw[0])
        c.hline(fx0 + 1, fx0 + 4, 44, wod[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-hall-brazier (2x2 = 32x32, Class A)
# Heavy wrought-iron tripod fire brazier filled with bright glowing amber coals.
# ---------------------------------------------------------------------------
def make_hall_brazier() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    brk = R["brick"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow + warm hearth under-glow
    c.ellipse(16.0, 28.0, 11.0, 2.3, asp[0])
    c.ellipse(15.5, 27.5, 4.5, 1.3, brk[0])
    c.hline(14, 17, 27, brk[1])

    # Lower forged iron stretcher ring (x=8..23, y=23..24)
    c.hline(8, 23, 23, stl[3])
    c.hline(8, 23, 24, kur[1])

    # Heavy Wrought-Iron Tripod Legs (left, right, front-center)
    # Left scrolled leg (x=4..9, y=16..28)
    for dy, lx in enumerate([8, 8, 7, 7, 6, 6, 5, 5, 5, 4, 4, 5]):
        yy = 16 + dy
        c.px(lx, yy, stl[4] if dy < 9 else kur[2])
        c.px(lx + 1, yy, kur[2])
        c.px(lx + 2, yy, kur[0])
    c.rect(4, 26, 6, 28, kur[0])
    c.px(4, 26, stl[4])
    c.px(5, 27, yel[3])  # scrolled foot brass rivet

    # Right scrolled leg (x=22..27, y=16..28)
    for dy, rx in enumerate([21, 21, 22, 22, 23, 23, 24, 24, 24, 25, 25, 24]):
        yy = 16 + dy
        c.px(rx, yy, kur[0])
        c.px(rx + 1, yy, stl[2])
        c.px(rx + 2, yy, kur[1])
    c.rect(25, 26, 27, 28, kur[0])
    c.px(26, 26, stl[3])
    c.px(26, 27, ora[2])

    # 3/4 Ribbed Wrought-Iron Fire Basket / Bowl (x=4..27, y=7..20)
    c.ellipse(15.5, 14.5, 9.8, 5.2, kur[0])
    c.ellipse(15.5, 14.2, 8.8, 4.4, kur[2])
    # Glowing amber embers peeking between vertical iron cage slats (y=14..18)
    for gx in (9, 12, 15, 18, 21):
        c.vline(gx, 14, 17, red[2])
        c.px(gx, 15, ora[4])
        c.px(gx, 16, red[3])
    # Vertical forged iron cage ribs around lower bowl
    for rx_rib in (7, 10, 13, 16, 19, 22, 24):
        c.vline(rx_rib, 13, 18, stl[3] if rx_rib < 16 else kur[2])
        c.px(rx_rib + 1, 15, kur[0])

    # 3/4 Elliptical Upper Rim Band with Brass Rivets (cx=15.5, cy=10.5)
    c.ellipse(15.5, 10.5, 11.5, 4.2, kur[0])
    c.ellipse(15.5, 10.3, 10.6, 3.4, stl[3])
    c.hline(7, 21, 7, stl[5])
    c.hline(7, 23, 13, stl[4])
    c.hline(7, 23, 14, kur[1])
    for rvx in (7, 11, 15, 19, 23):
        c.px(rvx, 13, yel[4] if rvx <= 15 else ora[3])

    # Front-center projecting tripod leg overlapping bowl bottom (x=14..17, y=18..29)
    c.rect(14, 18, 17, 29, kur[0])
    c.vline(15, 18, 28, stl[4])
    c.vline(16, 18, 28, kur[2])
    c.px(15, 20, yel[4])  # brass rivet boss
    c.hline(14, 17, 28, stl[3])

    # Heaped Glowing Amber Coals & Flickering Flame Tongues in 3/4 Basin (x=6..25, y=3..12)
    c.ellipse(15.5, 10.2, 9.2, 2.8, kur[1])
    coal_pixels = [
        # Outer dark charred coal chunks + red fissures
        (7, 10, kur[1]), (8, 9, brk[1]), (8, 10, red[2]), (9, 8, kur[2]), (9, 11, brk[2]),
        (22, 9, kur[1]), (23, 10, brk[1]), (21, 11, red[2]), (22, 10, kur[2]),
        # Mid-ring glowing crimson & orange coals
        (10, 9, red[3]), (10, 10, ora[3]), (11, 8, brk[1]), (11, 9, ora[4]), (11, 11, red[3]),
        (12, 8, ora[4]), (12, 10, yel[4]), (12, 11, ora[3]),
        (13, 7, red[3]), (13, 8, yel[4]), (13, 9, cre[6]), (13, 10, ora[4]), (13, 11, red[3]),
        (14, 7, kur[1]), (14, 8, ora[4]), (14, 9, yel[5]), (14, 10, yel[4]), (14, 11, ora[3]),
        (15, 7, ora[4]), (15, 8, yel[5]), (15, 9, ora[4]), (15, 10, cre[6]), (15, 11, red[4]),
        (16, 7, red[3]), (16, 8, cre[6]), (16, 9, yel[5]), (16, 10, ora[4]), (16, 11, kur[1]),
        (17, 7, brk[1]), (17, 8, ora[4]), (17, 9, ora[3]), (17, 10, yel[4]), (17, 11, red[3]),
        (18, 8, cre[6]), (18, 9, yel[4]), (18, 10, red[3]), (18, 11, brk[1]),
        (19, 8, red[3]), (19, 9, ora[4]), (19, 10, ora[3]), (20, 9, red[3]), (20, 10, kur[1]),
        # Licking small flame tongues & floating sparks
        (11, 6, ora[4]), (11, 7, yel[5]),
        (15, 3, ora[3]), (15, 4, ora[4]), (15, 5, yel[5]), (15, 6, cre[6]),
        (16, 5, ora[4]), (16, 6, yel[5]),
        (19, 5, ora[3]), (19, 6, ora[4]), (19, 7, yel[5]),
        (13, 4, ora[4]), (21, 5, yel[5]),
    ]
    for cx_p, cy_p, ccol in coal_pixels:
        c.px(cx_p, cy_p, ccol)

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-hall-velvet-rug (4x2 = 64x32, Class C, decal=true)
# Walkable crimson woven carpet runner edged with ornate gold gothic embroidery.
# ---------------------------------------------------------------------------
def make_hall_velvet_rug() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    cha = R["cha"]
    cre = R["cream"]

    # Knotted Gold Silk Fringe Tassels on Left (x=0..2) and Right (x=61..63) ends
    for fy in range(3, 29):
        if fy % 2 == 1:
            # Long knotted gold tassel strand
            c.px(0, fy, strw[4])
            c.px(1, fy, yel[4])
            c.px(2, fy, cha[4])
            c.px(61, fy, cha[4])
            c.px(62, fy, yel[3])
            c.px(63, fy, strw[3])
        else:
            # Recessed knot root at rug edge (fringe separation!)
            c.px(2, fy, strw[2])
            c.px(61, fy, strw[2])

    # Flat Walkable Carpet Runner Body (x=3..60, y=2..29)
    # 1px soft woven burgundy selvage (no heavy shadow, flat ground decal)
    c.rect(3, 2, 60, 29, mapl[0])
    c.hline(3, 60, 2, mapl[2])   # top sunlit woven edge
    c.vline(3, 2, 29, mapl[2])   # left sunlit woven edge

    # Outer crimson binding border (x=4..59, y=3..28)
    c.rect(4, 3, 59, 28, mapl[1])

    # Ornate Gold Gothic Embroidered Border Frame (x=5..58, y=4..27)
    # Double golden guide rails with woven thread variation
    for x in range(5, 59):
        top_rail = yel[3] if x % 2 == 0 else strw[4]
        bot_rail = strw[3] if x % 2 == 0 else yel[2]
        c.px(x, 4, top_rail)
        c.px(x, 7, bot_rail)
        c.px(x, 24, top_rail)
        c.px(x, 27, bot_rail)
    for y in range(4, 28):
        l_rail = yel[3] if y % 2 == 0 else strw[4]
        r_rail = strw[3] if y % 2 == 0 else yel[2]
        c.px(5, y, l_rail)
        c.px(8, y, r_rail)
        c.px(55, y, l_rail)
        c.px(58, y, r_rail)

    # Repeating gothic gold scrollwork fret inside top & bottom border tracks (y=5..6 and y=25..26)
    for x in range(9, 55):
        m = (x - 9) % 6
        for by in (5, 25):
            if m in (0, 3):
                c.px(x, by, yel[4])
                c.px(x, by + 1, ora[3])
            elif m == 1:
                c.px(x, by, strw[4])
                c.px(x, by + 1, mapl[1])
            elif m == 4:
                c.px(x, by, mapl[1])
                c.px(x, by + 1, strw[4])
            else:
                c.px(x, by, mapl[1])
                c.px(x, by + 1, mapl[1])

    # Side end-border gothic gold fret (x=6..7 and x=56..57, y=8..23)
    for y in range(8, 24):
        m = (y - 8) % 4
        for bx in (6, 56):
            if m == 0:
                c.px(bx, y, yel[4])
                c.px(bx + 1, y, ora[3])
            elif m == 2:
                c.px(bx, y, ora[3])
                c.px(bx + 1, y, strw[4])

    # Four ornate gold corner quatrefoil knots
    for cx0, cy0 in [(5, 4), (55, 4), (5, 24), (55, 24)]:
        c.rect(cx0, cy0, cx0 + 3, cy0 + 3, yel[3])
        c.rect(cx0 + 1, cy0 + 1, cx0 + 2, cy0 + 2, red[2])
        c.px(cx0 + 1, cy0 + 1, yel[5])

    # Lush Crimson Velvet Center Field with Subtle Woven Pile Texture (x=9..54, y=8..23)
    for y in range(8, 24):
        for x in range(9, 55):
            if (x + y) % 4 == 0:
                c.px(x, y, red[2])
            elif (x * 3 + y) % 5 == 0:
                c.px(x, y, aka[2])
            else:
                c.px(x, y, mapl[2] if (x + y) % 2 == 0 else red[1])

    # Subtle inner crimson hairline frame (x=10..53, y=9..22)
    c.frame(10, 9, 53, 22, mapl[1])

    # Horizontal gold filigree arabesque linking the 3 gothic medallions (y=15..16)
    for x in range(12, 52):
        if x % 3 == 0:
            c.px(x, 15, strw[3])
            c.px(x, 16, ora[2])

    # Central Grand Gothic Quatrefoil Heraldic Medallion (cx=31..32, y=10..21)
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            adx, ady = abs(dx), abs(dy)
            px_m, py_m = 32 + dx, 15 + (1 if dy >= 0 else 0) + (dy if dy < 0 else dy)
            py_m = 15 + dy if dy <= 0 else 16 + (dy - 1)
            dist = adx + ady
            if dist == 6:
                c.px(px_m, py_m, yel[3] if dx + dy <= 0 else ora[3])
            elif dist == 5:
                c.px(px_m, py_m, yel[4] if dx <= 0 else strw[3])
            elif dist <= 4:
                c.px(px_m, py_m, mapl[1])
    # Golden 4-point gothic star crest inside center medallion
    c.hline(30, 34, 15, yel[4])
    c.hline(30, 34, 16, ora[3])
    c.vline(32, 13, 18, yel[4])
    c.rect(31, 15, 32, 16, yel[5])
    c.px(31, 15, cre[5])

    # Flanking Gothic Lozenge Medallions at cx=17 and cx=46
    for mcx in (17, 46):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dist = abs(dx) + abs(dy)
                py_m = 15 + dy if dy <= 0 else 16 + (dy - 1)
                px_m = mcx + dx
                if dist == 4:
                    c.px(px_m, py_m, yel[3] if dx + dy <= 0 else ora[3])
                elif dist == 3:
                    c.px(px_m, py_m, strw[4])
                elif dist <= 2:
                    c.px(px_m, py_m, red[2])
        c.px(mcx, 15, yel[5])
        c.px(mcx, 16, yel[4])
        c.px(mcx - 1, 15, yel[4])
        c.px(mcx + 1, 16, ora[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-hall-high-table", 4, 2, "Class A", make_hall_high_table),
    ("wz-w01-hall-house-bench", 3, 1, "Class A", make_hall_house_bench),
    ("wz-w01-hall-owl-lectern", 2, 3, "Class A", make_hall_owl_lectern),
    ("wz-w01-hall-candelabra", 1, 3, "Class A", make_hall_candelabra),
    ("wz-w01-hall-feast-roast", 3, 2, "Class A", make_hall_feast_roast),
    ("wz-w01-hall-dessert-tr", 2, 2, "Class A", make_hall_dessert_tr),
    ("wz-w01-hall-hourglass", 2, 3, "Class A", make_hall_hourglass),
    ("wz-w01-hall-goblet-rack", 3, 3, "Class A", make_hall_goblet_rack),
    ("wz-w01-hall-brazier", 2, 2, "Class A", make_hall_brazier),
    ("wz-w01-hall-velvet-rug", 4, 2, "Class C", make_hall_velvet_rug),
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
        "W01 Wizarding Academy - Batch w01_b01 Great Hall, Feast Tables, Lectern & Candelabra (4x QA + 1x | fable-city.json)",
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

        short_id = item_id.replace("wz-w01-", "")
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
