#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W03 batch w03_b04.

Slug: w03_herbology_forest_grounds / Batch: w03_b04
Title: 검은 호수 부두·나룻배·갈대·돌다리 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% visible top plane + front elevation, top-left daylight)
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

    def px_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w03-lk-pier-sec (4x2 = 64x32, Class A)
# Weathered plank wooden lakeside pier supported on dark mossy pilings
# with iron mooring cleats and waterline ripples.
# ---------------------------------------------------------------------------
def make_pier_sec() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    stl = R["steel"]
    mos = R["moss"]
    mid = R["midori"]
    gls = R["glass"]
    tel = R["teal"]
    stw = R["straw"]
    ink = R["ink"]

    # Recessed dark lake shadow under the pier deck (y=19..28)
    c.rect(3, 19, 60, 27, gls[0])
    c.hline(4, 59, 28, gls[1])

    # 4 heavy cylindrical timber pilings descending into dark lake water
    piling_xs = [6, 21, 37, 52]
    for px0 in piling_xs:
        # Submerged water ripple ring around piling base (y=28..30)
        c.hline(px0 - 2, px0 + 7, 29, gls[2])
        c.hline(px0 - 1, px0 + 6, 30, tel[1])
        c.px(px0 - 2, 29, gls[4])
        c.px(px0 + 7, 29, gls[3])
        c.px(px0 + 1, 30, gls[5])

        # Cylindrical timber column (width 6: px0..px0+5, y=18..29)
        c.vline(px0, 18, 28, dkw[1])       # left dark-wood outline
        c.vline(px0 + 1, 18, 28, wod[4])   # sunlit left highlight
        c.vline(px0 + 2, 18, 28, wod[3])   # mid-left timber
        c.vline(px0 + 3, 18, 28, dkw[4])   # mid-right timber
        c.vline(px0 + 4, 18, 28, dkw[2])   # core shadow
        c.vline(px0 + 5, 18, 28, dkw[0])   # right dark outline
        # Under-deck cast shadow band
        c.hline(px0 + 1, px0 + 4, 19, dkw[1])
        c.hline(px0 + 1, px0 + 4, 20, dkw[2])
        # Damp moss & dark algae waterline collar (y=25..28)
        c.hline(px0 + 1, px0 + 4, 25, mos[2])
        c.hline(px0 + 1, px0 + 4, 26, mos[3])
        c.px(px0 + 1, 25, mos[4])
        c.px(px0 + 4, 26, mos[1])
        c.hline(px0 + 1, px0 + 4, 27, mid[1])
        c.hline(px0 + 1, px0 + 4, 28, mos[0])

    # Diagonal timber under-braces visible beneath the deck joists
    c.line(11, 20, 21, 25, dkw[2])
    c.line(11, 21, 21, 26, dkw[1])
    c.line(42, 25, 52, 20, dkw[2])
    c.line(42, 26, 52, 21, dkw[1])

    # Front timber stringer joist apron (x=1..62, y=16..19)
    c.rect(1, 16, 62, 19, dkw[1])
    c.hline(2, 61, 16, wod[5])   # crisp sunlit front lip of deck
    c.hline(2, 61, 17, wod[3])   # upper joist face
    c.hline(2, 61, 18, dkw[3])   # lower joist face
    c.hline(2, 61, 19, dkw[0])   # bottom dark-wood edge
    # Iron bolt plates above each piling on the stringer beam
    for px0 in piling_xs:
        bx = px0 + 2
        c.rect(bx, 17, bx + 1, 18, stl[2])
        c.px(bx, 17, stl[4])

    # Pier top deck plane in true 3/4 view (x=1..62, y=3..15 -> 13px deep ~41% height)
    # Slightly scalloped/irregular weathered plank ends (not a dead flat box)
    c.rect(1, 3, 62, 15, dkw[1])
    # Rear rubbing curb beam (y=3..4)
    c.hline(2, 61, 3, dkw[1])
    c.hline(2, 61, 4, wod[5])

    # Transverse weathered oak deck planks (4px wide each across x=2..61)
    plank_tones = [
        (wod[4], wod[5], wod[3]),
        (ced[3], ced[4], wod[3]),
        (wod[3], wod[4], dkw[4]),
        (wod[4], ced[4], wod[3]),
        (dkw[4], wod[4], dkw[3]),
    ]
    plank_idx = 0
    for px in range(2, 61, 4):
        pw = min(3, 61 - px)
        base_c, hi_c, sh_c = plank_tones[plank_idx % len(plank_tones)]
        # Slight 1px stagger at rear/front plank tips for weathered realism
        y_top = 4 if (plank_idx % 3 != 1) else 5
        if y_top == 5:
            c.hline(px, px + pw - 1, 3, (0, 0, 0, 0))
            c.hline(px, px + pw - 1, 4, dkw[1])
        c.rect(px, y_top, px + pw - 1, 15, base_c)
        c.vline(px, y_top, 15, hi_c)  # top-left sunlit plank bevel
        if px + pw <= 61:
            c.vline(px + pw, 4, 15, dkw[1])  # dark gap between planks
        # Wood grain streaks & iron nail pairs
        gy = 7 + (plank_idx * 3) % 6
        c.vline(px + 1, gy, min(14, gy + 2), sh_c)
        c.px(px + 1, 5, stl[1])
        c.px(px + 1, 14, stl[1])
        plank_idx += 1

    # Creeping damp moss tufts along weathered deck edges & seams
    moss_pts = [
        (3, 5, 3), (4, 5, 4), (5, 6, 2), (17, 14, 3), (18, 15, 4), (19, 14, 2),
        (29, 5, 3), (30, 5, 4), (31, 6, 2), (43, 14, 2), (44, 15, 3), (45, 14, 4),
        (56, 5, 2), (57, 5, 3), (58, 15, 3), (59, 17, 2), (8, 17, 3), (38, 17, 3),
    ]
    for mx, my, mi in moss_pts:
        c.px(mx, my, mos[mi])

    # Two cast-iron T-shaped mooring cleats bolted to deck edge
    # Rear-left cleat (x=11..16, y=2..5)
    c.rect(12, 4, 15, 5, stl[1])
    c.hline(10, 17, 2, stl[2])
    c.hline(10, 17, 3, stl[1])
    c.hline(11, 16, 2, stl[5])  # sunlit top bar of cleat
    # Front-right cleat (x=47..52, y=13..16) with looped hemp rope tail
    c.rect(48, 14, 51, 15, stl[1])
    c.hline(46, 53, 13, stl[5])
    c.hline(46, 53, 14, stl[2])
    # Hemp rope loop around front-right cleat trailing over stringer edge
    for rx, ry, ri in [
        (47, 12, 4), (48, 12, 5), (51, 12, 3), (52, 13, 4),
        (50, 15, 4), (51, 16, 3), (51, 17, 4), (52, 18, 2), (52, 19, 3),
    ]:
        c.px(rx, ry, stw[ri])

    # Gentle shimmer glints on dark water between pilings
    for gx, gy in [(14, 26), (15, 26), (30, 27), (31, 27), (46, 25)]:
        c.px(gx, gy, gls[3])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-lk-rowboat (3x2 = 48x32, Class A)
# Dark-timber flat-bottomed school lake boat with wooden oars and
# glowing brass bow lantern on an arched Gothic stempost.
# ---------------------------------------------------------------------------
def make_rowboat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]

    # Hull horizontal span x=7..45, tapered pointed prow at left (x=7) and tucked transom stern at right (x=45)
    def boat_bounds(x: int) -> tuple[int, int, int]:
        """Return (y_back_rim, y_front_rim, y_keel) for column x in 7..45."""
        # Normalized position t in [-1, 1] centered at x=27
        if x < 27:
            u = (27 - x) / 20.0  # 0 at center -> 1 at bow x=7
            y_back = int(round(9 + 4.5 * (u ** 1.7)))
            y_front = int(round(19 - 3.5 * (u ** 1.6)))
            y_keel = int(round(27 - 6.0 * (u ** 1.8)))
            # Upturned prow sweep at x=7..11
            if x <= 11:
                lift = (12 - x) // 2
                y_back -= lift
                y_front -= lift
                y_keel -= lift
        else:
            u = (x - 27) / 18.0  # 0 at center -> 1 at stern x=45
            y_back = int(round(9 + 3.2 * (u ** 1.8)))
            y_front = int(round(19 - 2.6 * (u ** 1.7)))
            y_keel = int(round(27 - 4.0 * (u ** 1.9)))
        return y_back, max(y_back + 2, y_front), max(y_front + 2, y_keel)

    # Waterline dark shadow & gentle ripple reflections under hull (y=24..30)
    for x in range(8, 46):
        _, _, yk = boat_bounds(x)
        c.px(x, min(30, yk + 1), gls[0])
        if 11 <= x <= 43:
            c.px(x, min(31, yk + 2), gls[1])
    for wx, wy, wc in [
        (6, 26, gls[3]), (7, 27, gls[4]), (12, 29, gls[4]), (13, 29, gls[5]),
        (22, 30, tel[2]), (23, 30, gls[4]), (34, 29, gls[3]), (35, 29, gls[4]),
        (44, 27, gls[3]), (45, 28, gls[2]),
        # Warm golden lantern reflection on water under bow!
        (2, 26, yel[2]), (3, 26, yel[4]), (4, 26, org[3]), (3, 28, yel[3]), (5, 28, org[2]),
    ]:
        c.px(wx, wy, wc)

    # Paint 3/4 boat interior cavity + clinker-planked dark-wood front hull
    for x in range(7, 46):
        yb, yf, yk = boat_bounds(x)
        # Back gunwale outline & sunlit rim
        c.px(x, yb, dkw[0])
        if yb + 1 < yf:
            c.px(x, yb + 1, wod[5])
        # Recessed boat interior floor & ribs (yb+2 .. yf-1)
        for y in range(yb + 2, yf):
            if y == yb + 2:
                c.px(x, y, dkw[1])  # inner wall shadow under back rail
            else:
                # Subtle ribbed floorboard pattern every 4px
                col = dkw[3] if (x % 4 != 0) else dkw[2]
                if y == yf - 1:
                    col = dkw[2]
                c.px(x, y, col)
        # Front gunwale rail (sunlit top edge + dark lip)
        c.px(x, yf, ced[4] if x < 38 else wod[4])
        # Clinker-planked front hull elevation (yf+1 .. yk)
        hull_h = max(1, yk - yf)
        for y in range(yf + 1, yk + 1):
            rel = y - (yf + 1)
            if y == yk:
                c.px(x, y, dkw[0])  # keel dark-wood outline
            elif rel == 0:
                c.px(x, y, dkw[1])  # shadow under gunwale rub-rail
            elif rel == 1:
                c.px(x, y, wod[3] if x < 34 else dkw[4])  # upper strake sunlit bevel
            elif rel == 3 and hull_h >= 6:
                c.px(x, y, dkw[1])  # lapstrake clinker seam
            elif rel == 4 and hull_h >= 6:
                c.px(x, y, dkw[4] if x < 32 else dkw[3])  # lower strake bevel
            else:
                c.px(x, y, dkw[2] if x < 36 else dkw[1])
            # Damp mossy patina near stern waterline
            if y == yk - 1 and x in (18, 19, 30, 31, 38):
                c.px(x, y, mos[1])

    # Bow & stern end outlines + brass trim cap on stern transom
    yb7, yf7, yk7 = boat_bounds(7)
    c.vline(7, yb7, yk7, dkw[0])
    yb45, yf45, yk45 = boat_bounds(45)
    c.vline(45, yb45, yk45, dkw[0])
    c.vline(44, yb45 + 1, yk45 - 1, dkw[1])

    # Three transverse wooden thwarts (benches) inside the boat hull
    for bx in (15, 25, 36):
        yb, yf, _ = boat_bounds(bx)
        top_y = yb + 2
        bot_y = yf - 1
        if bot_y > top_y:
            c.rect(bx - 1, top_y, bx + 2, bot_y, wod[4])
            c.vline(bx - 1, top_y, bot_y, ced[5])   # sunlit left edge of seat plank
            c.vline(bx + 2, top_y, bot_y, dkw[2])   # right edge + shadow
            if bx + 3 < 44:
                c.vline(bx + 3, top_y + 1, bot_y, dkw[1])

    # Pair of long wooden oars resting inside boat & across brass oarlock
    # Far oar resting neatly inside hull (x=14..38, y=13..14)
    c.hline(19, 38, 13, ced[4])
    c.hline(13, 19, 13, ced[5])  # blade
    c.hline(13, 18, 14, wod[3])
    # Near oar resting on front gunwale brass oarlock (angled slightly, blade at stern right)
    c.px(23, 18, yel[3])  # brass oarlock pin on front gunwale
    c.px(24, 18, yel[4])
    c.line(16, 17, 33, 21, ced[5])
    c.line(16, 18, 33, 22, wod[3])
    # Broad wooden paddle blade hanging slightly outside hull side (x=33..40, y=20..23)
    c.rect(33, 21, 39, 23, ced[4])
    c.hline(33, 39, 20, ced[5])
    c.hline(34, 39, 24, dkw[1])
    c.px(40, 21, ced[4])
    c.px(40, 22, wod[3])

    # Iconic Hogwarts curved Gothic timber bow stempost & hanging brass lantern!
    # Stempost curving upward and forward from bow (x=4..9, y=3..13)
    stem_pts = [
        (8, 12), (7, 11), (7, 10), (7, 9), (6, 8), (6, 7), (6, 6),
        (5, 5), (4, 4), (3, 4),
    ]
    for sx, sy in stem_pts:
        c.px(sx, sy, wod[4])
        c.px(sx + 1, sy, dkw[1])
    c.px(6, 5, ced[5])
    c.px(5, 4, ced[5])
    # Wrought-iron hook dropping at x=3, y=5..7
    c.vline(3, 5, 7, stl[2])
    c.px(2, 5, stl[4])

    # Hanging glowing brass bow lantern (x=1..5, y=8..16)
    c.px(3, 8, yel[4])                 # brass ring finial
    c.hline(2, 4, 9, yel[3])           # lantern pagoda hood top
    c.hline(1, 5, 10, yel[2])          # hood eave
    c.px(1, 10, yel[4])
    # Glowing amber glass cage (x=2..4, y=11..14)
    c.rect(2, 11, 4, 14, yel[4])
    c.vline(1, 11, 14, dkw[2])         # left iron frame bar
    c.vline(5, 11, 14, dkw[1])         # right iron frame bar
    c.px(3, 12, cre[6])                # bright flame heart
    c.px(3, 13, yel[5])
    c.px(2, 11, yel[5])
    c.px(4, 14, org[3])
    # Brass base tray & bottom finial (y=15..16)
    c.hline(1, 5, 15, yel[2])
    c.px(2, 15, yel[4])
    c.px(3, 16, dkw[2])

    # Warm lantern bounce light on bow stempost & prow wood
    c.px(6, 10, flw[4])
    c.px(6, 11, flw[3])
    c.px(7, 12, flw[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-lk-dock-lamp (2x3 = 32x48, Class A)
# Heavy timber mooring piling wrapped with coiled hemp rope and topped
# by a glowing Victorian brass & iron lakeside lantern.
# ---------------------------------------------------------------------------
def make_dock_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stw = R["straw"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    mos = R["moss"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow on dock/shore (y=42..46)
    c.ellipse(17, 44, 11, 2.6, asp[0])
    c.ellipse(16, 43, 9.5, 2.2, pav[0])

    # Heavy bolted stone/timber dock collar plinth (x=7..24, y=39..45)
    c.rect(8, 39, 23, 44, pav[1])
    c.hline(9, 22, 39, pav[4])    # 3/4 sunlit top bevel of stone footing
    c.hline(8, 23, 40, pav[3])
    c.hline(8, 23, 41, pav[2])
    c.hline(9, 22, 45, pav[0])
    c.vline(7, 40, 44, pav[1])
    c.vline(24, 40, 44, pav[0])
    # Iron base flange & anchor bolts (x=9..22, y=38..40)
    c.hline(10, 21, 38, stl[3])
    c.hline(10, 21, 39, stl[1])
    c.px(11, 38, stl[5])
    c.px(20, 38, stl[4])

    # Massive octagonal weathered oak piling column (x=10..21, y=17..39)
    for y in range(17, 39):
        c.px(10, y, dkw[1])       # left dark-wood outline
        c.px(11, y, ced[4])       # sunlit left facet
        c.px(12, y, wod[4])       # sunlit front-left
        c.px(13, y, wod[4])
        c.px(14, y, wod[3])       # front center
        c.px(15, y, wod[3])
        c.px(16, y, dkw[4])       # front-right
        c.px(17, y, dkw[3])
        c.px(18, y, dkw[2])       # right shadow facet
        c.px(19, y, dkw[2])
        c.px(20, y, dkw[1])
        c.px(21, y, dkw[0])       # right dark outline

    # Vertical wood grain cracks & warm lantern under-glow at top of post (y=17..21)
    c.vline(13, 20, 37, dkw[3])
    c.vline(17, 19, 36, dkw[1])
    c.hline(11, 20, 17, dkw[1])
    c.hline(11, 19, 18, flw[4])   # warm golden bounce light under lantern pedestal!
    c.hline(12, 18, 19, flw[3])

    # Wrought-iron mooring ring mounted on left side of piling (x=7..10, y=20..24)
    c.px(10, 21, stl[4])
    c.px(9, 21, stl[5])
    c.px(8, 22, stl[4])
    c.px(8, 23, stl[3])
    c.px(9, 24, stl[2])
    c.px(10, 24, stl[1])

    # 4 thick braided hemp rope coils tightly wrapped around piling (x=9..22, y=24..34)
    for band in range(4):
        by = 24 + band * 2 + (band // 2)
        # Slight diagonal slant (left side 1px higher than right side)
        for rx in range(9, 23):
            ry = by + (1 if rx >= 16 else 0)
            if rx in (9, 22):
                col = stw[0]
            elif rx in (10, 11):
                col = stw[5]
            elif rx in (12, 13, 14):
                col = stw[4]
            elif rx in (15, 16, 17):
                col = stw[3]
            elif rx in (18, 19):
                col = stw[2]
            else:
                col = stw[1]
            # Diagonal rope twist strand notches every 3px
            if (rx + band) % 3 == 0 and 11 <= rx <= 19:
                col = stw[2] if rx < 16 else stw[1]
            c.px(rx, ry, col)
            # Bottom thickness of each thick rope turn
            c.px(rx, ry + 1, stw[1] if rx >= 15 else stw[2])
    # Cast shadow directly beneath rope wrap
    c.hline(11, 20, 34, dkw[1])

    # Extra coiled mooring rope loop resting on dock base at bottom-right (x=17..28, y=40..45)
    c.ellipse(22.5, 42.8, 5.2, 2.4, stw[1])
    c.ellipse(22.5, 42.4, 4.4, 1.9, stw[4])
    c.ellipse(22.5, 42.5, 2.3, 1.0, pav[1])  # inner hole of rope coil
    c.hline(19, 25, 41, stw[5])              # sunlit upper coil arc
    # Trailing rope tail up from piling wrap to ground coil
    c.line(20, 33, 23, 40, stw[3])
    c.line(21, 33, 24, 40, stw[1])

    # Damp emerald moss clinging to lower piling & stone collar (y=35..44)
    for mx, my, mi in [
        (11, 36, 3), (12, 37, 4), (13, 37, 2), (11, 38, 2),
        (9, 41, 3), (10, 42, 4), (11, 42, 3), (12, 43, 2),
        (15, 43, 2), (16, 44, 3),
    ]:
        c.px(mx, my, mos[mi])

    # Ornate Gothic wrought-iron & brass lantern crowning the piling (x=9..22, y=2..17)
    # Iron pedestal cap collar (x=9..22, y=15..17)
    c.hline(9, 22, 16, stl[1])
    c.hline(10, 21, 15, stl[3])
    c.hline(10, 15, 15, stl[4])
    # Tapered glass lantern chamber (x=10..21, y=7..14)
    c.rect(11, 7, 20, 14, yel[4])
    # Warm radial glow gradient inside glass panes
    c.rect(12, 8, 19, 13, yel[5])
    c.rect(14, 9, 17, 12, cre[6])   # brilliant white-gold flame core
    c.px(15, 8, cre[6])
    # Warm orange lower-right glass falloff
    c.vline(19, 8, 13, org[4])
    c.vline(20, 7, 14, org[3])
    c.hline(11, 20, 14, org[3])
    # Wrought-iron vertical mullions & cross-bar (dark steel, never #000000)
    c.vline(10, 7, 14, stl[1])
    c.vline(21, 7, 14, stl[0])
    c.vline(15, 7, 14, stl[2])      # front center vertical mullion bar
    c.hline(11, 20, 7, stl[1])

    # Stepped brass & dark-iron pagoda lantern hood + spire finial (y=1..6)
    c.hline(8, 23, 6, stl[1])       # wide eave rim
    c.hline(8, 16, 6, yel[3])       # sunlit brass left eave
    c.hline(10, 21, 5, yel[2])
    c.hline(10, 16, 5, yel[4])
    c.hline(12, 19, 4, yel[2])
    c.hline(12, 16, 4, yel[5])
    c.hline(14, 17, 3, stl[2])
    c.px(14, 3, yel[4])
    c.px(15, 2, yel[5])             # top brass finial spire
    c.px(16, 2, stl[2])
    c.px(15, 1, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-lk-stone-br (4x3 = 64x48, Class A)
# Humped grey cobblestone Gothic arch footbridge with low crenellated
# parapets, mossy keystone, and dark stream water under the vault.
# ---------------------------------------------------------------------------
def make_stone_br() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    con = R["concrete"]
    pav = R["pavement"]
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    mos = R["moss"]
    fol = R["foliage"]
    gls = R["glass"]
    tel = R["teal"]
    ink = R["ink"]

    # Humped arch elevation curve: rises 6px in the center (x=31.5) vs ends (x=2, 61)
    def hump(x: int) -> int:
        t = (x - 31.5) / 30.0
        return int(round(6.0 * max(0.0, 1.0 - t * t)))

    # 1. Rear crenellated stone parapet (visible behind the 3/4 cobblestone deck)
    for x in range(2, 62):
        h = hump(x)
        # Crenellation merlons every 8px (5px merlon, 3px embrasure notch)
        is_merlon = ((x - 2) % 8) < 5 or x <= 5 or x >= 58
        y_top = (9 - h) if is_merlon else (11 - h)
        y_bot = 14 - h
        c.px(x, y_top, con[1])               # dark stone upper outline
        c.px(x, y_top + 1, con[5])           # sunlit 3/4 coping stone top
        if y_top + 2 <= y_bot:
            c.vline(x, y_top + 2, y_bot, con[3] if (x % 6 != 0) else con[2])
        c.px(x, y_bot, pav[1])               # base shadow on deck

    #Left/right end outlines of rear parapet
    c.vline(2, 9 - hump(2), 16 - hump(2), con[0])
    c.vline(61, 9 - hump(61), 16 - hump(61), con[0])

    # 2. Visible 3/4 humped cobblestone walkway deck (11px deep top plane!)
    for x in range(1, 63):
        h = hump(x)
        yd0 = 15 - h
        yd1 = 25 - h
        for y in range(yd0, yd1 + 1):
            # Radial cobblestone rows following the arch slope
            rel_y = y - yd0
            row_band = rel_y // 3
            stag = (row_band * 3) % 5
            is_joint = (rel_y % 3 == 0) or ((x + stag) % 5 == 0)
            if x in (1, 62):
                col = pav[2]
            elif is_joint:
                col = pav[1] if rel_y > 2 else pav[2]
            else:
                # Subtle varied stone cobbles (concrete, pavement, flagstone)
                sel = (x // 5 + row_band) % 4
                if sel == 0:
                    col = con[4]
                elif sel == 1:
                    col = pav[4]
                elif sel == 2:
                    col = flg[4]
                else:
                    col = con[5] if rel_y in (4, 5) else pav[3]
            c.px(x, y, col)
        # Sunlit cobblestone crown highlight down center of walkway
        c.px(x, yd0 + 4, con[5] if (x % 5 != 0) else pav[2])

    # 3. Stream water & Gothic vault shadow beneath the center arch (x=15..48, y=27..46)
    c.rect(15, 28, 48, 46, gls[0])
    # Shimmering dark-lake creek water flowing under the arch (y=39..46)
    for y in range(39, 47):
        c.hline(14, 49, y, gls[1] if y < 43 else tel[0])
    for wx, wy, wc in [
        (20, 42, gls[3]), (21, 42, gls[4]), (22, 42, gls[3]),
        (28, 44, tel[3]), (29, 44, gls[5]), (30, 44, gls[4]),
        (36, 41, gls[3]), (37, 41, gls[4]), (25, 46, gls[3]), (39, 45, tel[2]),
    ]:
        c.px(wx, wy, wc)
    # Far Gothic arch ring visible in deep vault shadow (gives true 3D bridge thickness!)
    for x in range(19, 45):
        dx = abs(x - 31.5)
        y_far = int(round(32 + (dx / 12.5) ** 1.6 * 10))
        if y_far <= 42:
            c.vline(x, 28, y_far, ink[0])
            c.px(x, y_far + 1, kaw[1])

    # 4. Front spandrel masonry wall, Gothic pointed arch opening & side abutments
    def gothic_arch_y(x: int) -> int | None:
        """Pointed Gothic arch intrados y for x in 17..46 (apex at x=31.5, y=27)."""
        dx = abs(x - 31.5)
        if dx > 14.5:
            return None
        # Pointed two-centered Gothic curve (sharper at apex dx->0)
        u = dx / 14.5
        return int(round(27.0 + 16.0 * (0.35 * u + 0.65 * (u ** 2.1))))

    for x in range(2, 62):
        h = hump(x)
        # Front crenellated parapet sits at y_p0 .. y_p1 right in front of deck
        is_merlon = ((x - 2) % 8) < 5 or x <= 6 or x >= 57
        yp_top = (22 - h) if is_merlon else (24 - h)
        yp_deck_join = 26 - h

        # Draw front parapet coping + upper face
        c.px(x, yp_top, con[1])              # back outline of front parapet
        c.px(x, yp_top + 1, con[6] if is_merlon else con[5])  # bright sunlit coping top!
        c.px(x, yp_top + 2, con[4])          # front lip of coping
        for y in range(yp_top + 3, yp_deck_join + 1):
            c.px(x, y, con[3])

        # Spandrel & abutment masonry below yp_deck_join down to arch or ground (y=44)
        arch_y = gothic_arch_y(x)
        y_limit = (arch_y - 1) if arch_y is not None else 44

        # End buttress pilasters (x=3..9 and x=54..60) extend 1px deeper to y=45
        is_buttress = (3 <= x <= 9) or (54 <= x <= 60)
        if is_buttress and arch_y is None:
            y_limit = 45

        # Moulded stringcourse cornice band along deck level (yp_deck_join + 1 .. +2)
        if yp_deck_join + 1 <= y_limit:
            c.px(x, yp_deck_join + 1, con[1])  # overhang shadow
        if yp_deck_join + 2 <= y_limit:
            c.px(x, yp_deck_join + 2, con[5])  # sunlit stringcourse molding

        for y in range(yp_deck_join + 3, y_limit + 1):
            # Ashlar stone block courses (4px high staggered blocks)
            course = y // 4
            stag = (course % 2) * 4
            if y == y_limit and arch_y is None:
                col = pav[0]  # base dark outline
            elif y % 4 == 0 or (x + stag) % 8 == 0:
                col = pav[1]  # mortar joint
            else:
                shade = con[4] if (is_buttress and x in (4, 5, 55, 56)) else con[3]
                if x > 45:
                    shade = pav[3] if shade == con[3] else con[3]
                if y >= 41:
                    shade = pav[2]
                col = shade
            c.px(x, y, col)

            # Carved Gothic lancet blind-arcade recess on left & right buttresses
            if x in (6, 7, 56, 57) and (32 <= y <= 39):
                c.px(x, y, pav[1] if x in (6, 56) else pav[2])

        # Radially cut Gothic arch voussoir ring (3px thick stone arch ring!)
        if arch_y is not None:
            c.px(x, arch_y, ink[0])          # crisp arch underside outline
            if arch_y - 1 >= yp_deck_join + 2:
                c.px(x, arch_y - 1, con[5] if x < 34 else con[4])
            if arch_y - 2 >= yp_deck_join + 2:
                # Radial voussoir joints every 3px
                v_col = pav[1] if (x % 3 == 0) else (con[4] if x < 34 else stn[3])
                c.px(x, arch_y - 2, v_col)
            if arch_y - 3 >= yp_deck_join + 2:
                c.px(x, arch_y - 3, pav[1])  # extrados ring seam

    # Outer vertical stone outlines at bridge ends (x=2, x=61)
    c.vline(2, 16, 44, pav[0])
    c.vline(61, 16, 44, pav[0])
    # Ground contact shadow under left & right stone abutments
    c.hline(3, 17, 45, ink[0])
    c.hline(4, 16, 46, ink[0])
    c.hline(46, 61, 45, ink[0])
    c.hline(47, 60, 46, ink[0])

    # Proud carved mossy Gothic keystone at center arch crown (x=30..33, y=22..28)
    c.rect(30, 22, 33, 27, con[4])
    c.vline(29, 22, 26, pav[1])
    c.vline(34, 22, 26, pav[0])
    c.hline(30, 33, 22, con[6])  # sunlit top cap of keystone
    c.vline(30, 23, 26, con[5])
    c.hline(30, 33, 28, ink[0])

    # Lush damp emerald moss patches on keystone, parapets, and water-level abutments
    moss_spots = [
        # Keystone moss
        (31, 23, 4), (32, 24, 3), (31, 25, 2),
        # Deck & parapet crevices
        (10, 23, 3), (11, 24, 4), (21, 19, 3), (43, 20, 3), (44, 21, 2), (52, 24, 3),
        # Damp water-level stone footings
        (4, 43, 2), (5, 42, 3), (6, 43, 4), (13, 42, 3), (14, 41, 4), (15, 43, 2),
        (16, 42, 3), (47, 42, 3), (48, 41, 4), (49, 43, 2), (57, 43, 3), (58, 42, 2),
    ]
    for mx, my, mi in moss_spots:
        c.px(mx, my, mos[mi])
    c.px(14, 40, fol[3])
    c.px(48, 40, fol[2])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-lk-reeds (2x2 = 32x32, Class B)
# Tall lakeside cattails (부들) and swaying dark-green reeds emerging
# from shallow slate pebbles and calm dark water.
# ---------------------------------------------------------------------------
def make_reeds() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stw = R["straw"]
    kaw = R["kawara"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]

    # Shallow dark-water base shadow & concentric ripple ring (y=24..30)
    c.ellipse(16, 27, 12.5, 3.2, gls[0])
    c.ellipse(16, 27, 10.5, 2.4, tel[0])
    for wx, wy, wc in [
        (4, 28, gls[3]), (5, 29, gls[4]), (10, 30, gls[4]), (11, 30, gls[5]),
        (21, 30, tel[3]), (22, 30, gls[4]), (27, 28, gls[3]), (28, 27, gls[2]),
    ]:
        c.px(wx, wy, wc)

    # Back-layer dark forest-green & teal reed blades (organic varied heights, no boxy border)
    back_blades = [
        [(7, 26), (6, 22), (5, 18), (4, 14), (3, 11)],
        [(10, 26), (9, 21), (8, 16), (7, 11), (6, 7)],
        [(13, 26), (13, 20), (12, 14), (12, 9), (11, 5)],
        [(16, 26), (16, 20), (17, 14), (17, 9), (18, 5)],
        [(19, 26), (20, 21), (21, 16), (22, 11), (23, 8)],
        [(22, 26), (23, 22), (25, 18), (27, 14), (28, 12)],
        [(24, 26), (25, 23), (27, 20), (29, 18)],
    ]
    for pts in back_blades:
        for i in range(len(pts) - 1):
            col = fol[1] if i < 2 else mid[2]
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col)
            c.px(pts[i][0] + 1, pts[i][1], fol[0])

    # Mid-layer swaying emerald & olive reed leaves arching gracefully
    mid_blades = [
        ([(8, 26), (7, 22), (5, 17), (3, 14), (2, 13)], fol[3], fol[2]),
        ([(11, 26), (11, 20), (10, 14), (9, 9)], grn[2], fol[1]),
        ([(15, 26), (15, 19), (15, 13), (16, 7)], fol[3], grn[1]),
        ([(18, 26), (19, 20), (20, 14), (22, 9)], grn[2], fol[1]),
        ([(21, 26), (22, 21), (24, 16), (26, 12), (28, 10)], fol[2], mid[1]),
        ([(6, 27), (4, 23), (2, 20)], mos[3], fol[1]),
    ]
    for pts, hi_c, sh_c in mid_blades:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], hi_c)
            c.px(pts[i][0] + 1, min(27, pts[i][1] + 1), sh_c)

    # 4 tall cattail (부들/Typha) stalks with velvety dark-brown cigar seed spikes!
    # (x_stem, y_head_top, y_head_bot, sway_dx)
    cattails = [
        (9, 6, 12, -1),
        (14, 3, 10, 0),
        (20, 5, 11, 1),
        (24, 9, 14, 1),
    ]
    for sx, yt, yb, sdx in cattails:
        # Stem from pebble base up to head
        c.line(sx - sdx, 26, sx, yb + 1, mos[3])
        c.vline(sx + 1, yb + 2, 25, fol[1])
        # Slender golden-straw spike tip emerging 2px above brown cattail head
        c.px(sx, yt - 2, stw[4])
        c.px(sx, yt - 1, stw[3])
        # Plump 3px-wide cigar-shaped velvety brown seed head (sx-1 .. sx+1, yt .. yb)
        for hy in range(yt, yb + 1):
            if hy in (yt, yb):
                c.px(sx, hy, wod[3])
                c.px(sx + 1, hy, dkw[1])
            else:
                c.px(sx - 1, hy, wod[5] if hy < yt + 3 else wod[4])  # top-left sunlit velvet edge
                c.px(sx, hy, wod[2])                                  # rich brown core
                c.px(sx + 1, hy, dkw[1])                              # dark-wood right edge

    # Front sunlit reed blades catching top-left daylight
    front_blades = [
        [(12, 27), (11, 22), (9, 17), (7, 14)],
        [(16, 27), (16, 22), (17, 17), (19, 13)],
        [(18, 27), (20, 23), (22, 19), (25, 17)],
    ]
    for pts in front_blades:
        for i in range(len(pts) - 1):
            col = fol[5] if i >= 1 else fol[4]
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col)

    # Cluster of damp shallow-water slate pebbles around reed roots (y=24..29)
    pebbles = [
        (7, 27, 2.2, 1.4, kaw[4], kaw[2], kur[1]),
        (12, 28, 2.8, 1.6, kaw[5], kaw[3], kur[1]),
        (18, 28, 2.5, 1.5, kur[5], kur[3], kur[1]),
        (23, 27, 2.2, 1.4, kaw[4], kaw[2], kur[0]),
        (15, 26, 1.8, 1.2, mos[3], mos[2], fol[0]),
    ]
    for cx, cy, rx, ry, hi_c, mid_c, out_c in pebbles:
        c.ellipse(cx, cy, rx + 0.5, ry + 0.5, out_c)
        c.ellipse(cx, cy, rx, ry, mid_c)
        c.px(int(cx - 1), int(cy - 1), hi_c)
        c.px(int(cx), int(cy - 1), hi_c)

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-lk-lilypads (2x2 = 32x32, Class C, decal=true)
# Walkable water-surface decal of clustered green lily pads and
# pale white water-lily / lotus blossoms.
# ---------------------------------------------------------------------------
def make_lilypads() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    wht = R["white"]
    cwh = R["coolwhite"]
    pnk = R["pink"]
    yel = R["yellow"]
    gls = R["glass"]
    tel = R["teal"]

    def draw_pad(cx: float, cy: float, rx: float, ry: float, notch_dir: tuple[int, int]) -> None:
        # 1px dark-teal water contact shadow shifted +1y beneath pad
        c.ellipse(cx, cy + 1.0, rx + 0.4, ry + 0.4, tel[0])
        # Dark emerald rim
        c.ellipse(cx, cy, rx + 0.3, ry + 0.3, fol[1])
        # Main pad leaf surface
        c.ellipse(cx, cy, rx - 0.5, ry - 0.5, grn[2])
        # Sunlit top-left leaf zone
        c.ellipse(cx - rx * 0.22, cy - ry * 0.22, rx * 0.62, ry * 0.58, fol[4])
        # Subtle radial leaf veins
        icx, icy = int(round(cx)), int(round(cy))
        c.px(icx, icy, mos[3])
        for vx, vy in [(-2, -1), (2, -1), (-2, 1), (2, 1)]:
            c.px(icx + vx, icy + vy, grn[3])

        # Carve authentic V-shaped pie notch out of the lily pad!
        ndx, ndy = notch_dir
        for step in range(1, int(max(rx, ry)) + 3):
            nx = icx + ndx * step
            ny = icy + ndy * step
            c.px(nx, ny, None)
            if step >= 2:
                if ndx != 0 and ndy == 0:
                    c.px(nx, ny - (step // 3), None)
                    c.px(nx, ny + (step // 3), None)
                elif ndy != 0 and ndx == 0:
                    c.px(nx - (step // 3), ny, None)
                    c.px(nx + (step // 3), ny, None)
                else:
                    c.px(nx + ndx, ny, None)
        # Re-outline inner edges of notch with dark leaf rim so there's no raw cut
        c.px(icx + ndx, icy + ndy, tel[0])

    # 5 clustered 3/4 foreshortened elliptical lily pads across 32x32
    draw_pad(10.0, 10.0, 6.8, 4.6, (-1, 0))
    draw_pad(22.5, 12.5, 6.2, 4.3, (1, -1))
    draw_pad(14.5, 22.0, 7.4, 5.0, (0, 1))
    draw_pad(5.5, 20.5, 3.8, 2.6, (-1, 1))
    draw_pad(25.5, 23.5, 4.2, 2.8, (1, 0))

    # Delicate broken water ripple arcs hugging the pads (transparent water background)
    for rx, ry, rc in [
        (3, 6, gls[3]), (4, 5, gls[4]), (16, 5, gls[3]), (28, 9, gls[3]),
        (29, 10, gls[2]), (2, 24, gls[3]), (3, 25, gls[4]),
        (20, 28, gls[4]), (21, 28, gls[3]), (29, 26, gls[3]),
    ]:
        c.px_if_empty(rx, ry, rc)

    # Blooming white water-lily / lotus blossom #1 on upper-left pad (center 11, 9)
    def draw_lotus_full(bx: int, by: int) -> None:
        # Soft dark base shadow on pad
        c.ellipse(bx, by + 1, 3.6, 2.3, fol[1])
        # Outer petal ring (soft cool-white & blush pink-cream base)
        for dx, dy, col in [
            (-3, 0, cwh[3]), (3, 0, cwh[2]), (-2, -1, wht[4]), (2, -1, cwh[3]),
            (0, -2, wht[5]), (-1, -2, wht[5]), (1, -2, cwh[4]),
            (-2, 1, pnk[3]), (2, 1, pnk[3]), (-1, 2, cwh[3]), (0, 2, wht[4]), (1, 2, cwh[2]),
        ]:
            c.px(bx + dx, by + dy, col)
        # Inner upright sunlit white petals
        for dx, dy, col in [
            (-1, -1, wht[6]), (0, -1, wht[6]), (1, -1, wht[5]),
            (-2, 0, wht[5]), (-1, 0, wht[6]), (1, 0, wht[5]), (2, 0, wht[4]),
            (-1, 1, wht[5]), (0, 1, wht[5]), (1, 1, cwh[4]),
        ]:
            c.px(bx + dx, by + dy, col)
        # Golden stamen heart
        c.px(bx, by, yel[4])
        c.px(bx, by - 1, yel[5])

    draw_lotus_full(11, 9)

    # Half-open white lotus blossom #2 on lower-center pad (center 16, 20)
    draw_lotus_full(16, 20)

    # Delicate unopened pale-white/pink lotus bud on upper-right pad (22, 12)
    for dx, dy, col in [
        (0, 1, fol[1]), (-1, 1, fol[2]), (1, 1, fol[1]),
        (-1, 0, pnk[4]), (0, 0, wht[5]), (1, 0, cwh[3]),
        (0, -1, wht[6]), (-1, -1, wht[5]), (0, -2, wht[6]),
    ]:
        c.px(22 + dx, 12 + dy, col)

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-lk-boathouse-r (2x2 = 32x32, Class A)
# Lakeside wooden rack holding spare oars, coiled mooring rope,
# life-ring buoy, and gleaming brass boathouse bell.
# ---------------------------------------------------------------------------
def make_boathouse_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    stw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    red = R["red"]
    stl = R["steel"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground drop shadow (bottom-right)
    c.rect(4, 28, 29, 29, asp[0])
    c.hline(5, 28, 30, asp[1])

    # 3/4 Timber skid base feet (left skid x=3..8, right skid x=22..27, y=24..29)
    for sx in (3, 22):
        c.rect(sx, 24, sx + 5, 29, dkw[1])
        c.rect(sx + 1, 24, sx + 4, 26, wod[5])   # visible 3/4 sunlit top plane of skid foot
        c.hline(sx + 1, sx + 4, 27, wod[3])      # front face of skid
        c.hline(sx + 1, sx + 4, 28, dkw[3])
        # Damp moss on skid corners
        c.px(sx + 1, 28, mos[3])
        c.px(sx + 4, 28, mos[2])

    # Lower 3/4 slatted wooden shelf deck connecting the uprights (x=6..25, y=21..25)
    c.rect(6, 21, 25, 25, dkw[1])
    c.rect(7, 21, 24, 23, wod[4])                # 3/4 visible top planks of shelf
    c.hline(7, 24, 21, wod[5])                   # rear sunlit plank edge
    c.hline(7, 24, 24, dkw[3])                   # front apron of shelf

    # Left & right sturdy timber upright posts (x=4..7 and x=23..26, y=5..26)
    for px0 in (4, 23):
        c.vline(px0, 5, 26, dkw[1])
        c.vline(px0 + 1, 5, 26, wod[5])          # sunlit left face
        c.vline(px0 + 2, 5, 26, wod[3])          # mid timber
        c.vline(px0 + 3, 5, 26, dkw[1])          # right dark outline
        # Pyramid cap top on upright post (y=4..5)
        c.hline(px0 + 1, px0 + 2, 4, ced[5])
        c.hline(px0, px0 + 3, 5, dkw[1])
        c.px(px0 + 1, 5, ced[5])

    # Upper notched horizontal crossbar holding the oars (x=6..24, y=9..12)
    c.rect(7, 9, 23, 12, dkw[1])
    c.hline(7, 23, 9, wod[5])                    # 3/4 top surface of crossbar
    c.hline(7, 23, 10, wod[4])
    c.hline(7, 23, 11, dkw[3])
    # Iron corner brackets
    c.px(7, 10, stl[4])
    c.px(23, 10, stl[3])

    # 3 spare wooden lake oars leaning vertically in the rack slots (x=9..18, y=2..24)
    # Oar 1 (x=9..11): broad paddle blade up top (y=2..8), shaft down to shelf (y=9..23)
    c.vline(10, 8, 23, ced[5])
    c.vline(11, 8, 23, wod[3])
    c.rect(9, 2, 11, 7, ced[4])
    c.vline(9, 2, 7, ced[6])                     # sunlit blade bevel
    c.vline(11, 2, 7, wod[3])
    c.px(10, 1, ced[5])
    c.hline(9, 11, 8, red[2])                    # painted regatta collar stripe

    # Oar 2 (x=13..15): inverted oar (T-handle at y=3..5, broad blade resting on lower shelf y=16..23)
    c.hline(13, 15, 3, ced[5])                   # T-grip handle
    c.vline(14, 4, 16, ced[4])
    c.vline(15, 4, 16, dkw[4])
    c.rect(13, 16, 15, 22, ced[4])
    c.vline(13, 16, 22, ced[5])
    c.hline(13, 15, 15, red[3])

    # Oar 3 (x=17..19): broad paddle blade up top (y=3..9)
    c.vline(18, 9, 22, ced[5])
    c.vline(19, 9, 22, dkw[4])
    c.rect(17, 3, 19, 8, ced[4])
    c.vline(17, 3, 8, ced[5])
    c.px(18, 2, ced[4])
    c.hline(17, 19, 9, dkw[2])                   # leather oarlock sleeve

    # Coiled hemp mooring rope sitting on left of lower shelf (x=7..13, y=20..24)
    c.ellipse(10.0, 22.5, 3.2, 1.8, stw[1])
    c.ellipse(10.0, 22.0, 2.6, 1.4, stw[4])
    c.hline(9, 11, 21, stw[5])
    c.px(10, 22, dkw[2])

    # Classic red-and-white life-ring buoy hung on front-right of rack (center 21, 18, r=5)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            dist2 = dx * dx + (dy * 1.1) ** 2
            if 5.2 <= dist2 <= 24.5:
                bx, by = 21 + dx, 18 + dy
                if dist2 >= 19.5 or dist2 <= 7.0:
                    # Soft dark outline
                    is_red_band = (abs(dx) <= 1) or (abs(dy) <= 1)
                    c.px(bx, by, red[1] if is_red_band else stl[2])
                else:
                    # 4 red cardinal bands + 4 white canvas quadrants
                    is_red_band = (abs(dx) <= 1) or (abs(dy) <= 1)
                    if is_red_band:
                        c.px(bx, by, red[4] if (dx + dy <= 0) else red[2])
                    else:
                        c.px(bx, by, wht[6] if (dx + dy <= 0) else wht[4])

    # Gleaming cast-brass boathouse bell on wrought-iron bracket (right post x=26..30, y=5..12)
    c.hline(26, 29, 6, stl[2])                   # iron wall arm
    c.px(27, 5, stl[4])                          # scroll brace
    # Bell dome & flared lip (x=27..30, y=7..10)
    c.hline(28, 29, 7, yel[5])
    c.rect(27, 8, 30, 9, yel[4])
    c.px(27, 8, yel[5])                          # top-left brass specular glint
    c.px(30, 9, org[2])
    c.hline(26, 30, 10, yel[3])                  # flared bell rim
    c.px(26, 10, yel[5])
    c.px(28, 11, dkw[2])                         # iron clapper ball
    c.vline(28, 12, 14, stw[4])                  # braided bell pull cord

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-lk-mer-statue (2x3 = 32x48, Class A)
# Mossy carved stone fountain statue of a Black Lake merperson
# holding an ornate three-pronged stone trident above a brimming basin.
# ---------------------------------------------------------------------------
def make_mer_statue() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    con = R["concrete"]
    pav = R["pavement"]
    kaw = R["kawara"]
    mos = R["moss"]
    mid = R["midori"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Bottom-right ground drop shadow (y=42..46)
    c.ellipse(17.0, 44.0, 12.5, 3.0, asp[0])

    # Octagonal 3/4 carved-stone fountain plinth & water basin (x=3..28, y=31..45)
    # Lower stepped stone pedestal front elevation (y=38..45)
    c.ellipse(15.5, 42.5, 12.2, 3.0, pav[0])     # bottom plinth outline
    c.ellipse(15.5, 41.8, 11.4, 2.5, con[2])     # lower step stone
    c.rect(5, 36, 26, 42, pav[1])
    for x in range(5, 27):
        # Octagonal shading across basin front wall (top-left sunlit -> right shadow)
        if x in (5, 26):
            col = pav[0]
        elif x <= 10:
            col = con[4]
        elif x <= 17:
            col = con[3]
        elif x <= 22:
            col = pav[2]
        else:
            col = pav[1]
        c.vline(x, 36, 42, col)
        # Vertical stone panel joints on octagonal faces
        if x in (10, 21):
            c.vline(x, 37, 42, pav[1])

    # 3/4 Elliptical brimming fountain basin rim & dark-teal water surface (y=30..37)
    c.ellipse(15.5, 34.0, 11.8, 4.2, pav[0])     # outer coping outline
    c.ellipse(15.5, 33.8, 11.0, 3.6, con[4])     # 3/4 stone coping top plane
    c.ellipse(14.8, 33.4, 10.2, 3.1, con[5])     # sunlit top-left rim highlight
    # Shimmering dark-teal fountain water pool inside rim
    c.ellipse(15.5, 34.2, 9.0, 2.5, tel[1])
    c.ellipse(15.0, 34.0, 7.6, 1.9, tel[2])
    # Water ripples & white foam ring around central pedestal
    c.ellipse(15.0, 33.8, 4.8, 1.3, gls[4])
    c.px(9, 34, gls[5])
    c.px(10, 34, cwh[5])
    c.px(20, 35, gls[4])

    # Carved front gargoyle/fish water spout trickling into lower trough (x=14..17, y=38..43)
    c.rect(14, 38, 17, 40, con[4])
    c.px(14, 38, con[5])
    c.px(15, 39, gls[5])                         # trickling water jet!
    c.px(15, 40, cwh[5])
    c.px(15, 41, gls[4])
    c.px(16, 41, tel[3])

    # Central rocky stone pedestal emerging from fountain water (x=11..19, y=28..34)
    c.rect(11, 29, 19, 34, pav[1])
    c.rect(12, 29, 18, 33, con[3])
    c.vline(12, 29, 33, con[4])
    c.hline(12, 18, 34, gls[4])                  # water splash line at pedestal base

    # Coiled scaled merperson fish-tail draped in a dynamic S-curve (x=8..20, y=20..31)
    # Tail fin flukes flaring gracefully on left (x=7..11, y=25..30)
    tail_fluke = [
        (8, 25, con[5]), (9, 25, con[4]), (7, 26, con[5]), (8, 26, con[4]), (9, 26, mid[4]),
        (7, 27, kaw[2]), (8, 27, con[3]), (9, 27, mid[3]), (10, 27, con[3]),
        (8, 28, pav[1]), (9, 28, kaw[3]), (10, 28, con[3]),
        (7, 25, pav[1]), (6, 26, pav[1]),
    ]
    for tx, ty, tc in tail_fluke:
        c.px(tx, ty, tc)

    # Coiled lower tail body (x=10..19, y=21..30) with weathered patina scales
    for y in range(21, 31):
        x0 = 11 if y < 26 else 10
        x1 = 18 if y < 27 else 19
        c.px(x0, y, pav[1])
        c.px(x1, y, pav[0])
        for x in range(x0 + 1, x1):
            # Scaled stone relief + blue-green lake patina
            if x == x0 + 1:
                col = con[5] if y < 26 else con[4]
            elif (x + y) % 3 == 0:
                col = mid[3] if x < 15 else kaw[3]
            else:
                col = con[3] if x < 16 else pav[2]
            c.px(x, y, col)

    # Sculpted stone merperson torso, shoulders & arms (x=10..21, y=13..21)
    c.rect(11, 14, 18, 20, con[3])
    c.vline(10, 14, 20, pav[1])                  # left torso outline
    c.vline(11, 14, 19, con[5])                  # sunlit left shoulder & chest
    c.vline(12, 14, 20, con[4])
    c.vline(18, 15, 20, pav[1])                  # right torso shadow
    c.px(13, 16, con[5])                         # sculpted chest relief
    c.px(15, 16, pav[2])
    # Left arm resting on hip / coiled tail (x=8..11, y=15..19)
    c.vline(9, 15, 18, con[5])
    c.vline(8, 15, 18, pav[1])
    c.px(10, 19, con[4])
    # Right arm extended outward gripping the tall stone trident (x=18..23, y=15..17)
    c.hline(18, 22, 15, con[5])
    c.hline(18, 22, 16, con[3])
    c.hline(19, 22, 17, pav[1])

    # Noble merperson head with swept-back finned crest & flowing stone hair (x=11..18, y=6..13)
    c.rect(12, 8, 17, 12, con[4])
    c.vline(11, 8, 12, pav[1])
    c.vline(18, 8, 13, pav[0])
    # Swept fin-crown & ear-fins (y=6..10)
    c.hline(12, 16, 6, pav[1])
    c.hline(12, 15, 7, con[6])                   # sunlit crown crest
    c.px(16, 7, mid[4])
    c.px(17, 7, pav[1])
    c.px(10, 9, con[5])                          # left gill-fin
    c.px(10, 10, mid[3])
    c.px(18, 9, kaw[3])                          # right gill-fin
    # Sculpted stone face features (x=13..16, y=9..12)
    c.px(13, 9, con[6])                          # brow highlight
    c.px(13, 10, pav[2])                         # left eye socket
    c.px(16, 10, pav[1])                         # right eye socket
    c.px(14, 11, con[5])                         # nose bridge
    c.hline(13, 16, 13, pav[2])                  # chin shadow

    # Tall carved stone & patinated-bronze trident (x=20..27, y=2..33)
    # Trident shaft descending into the basin rim (x=23..24, y=10..33)
    c.vline(23, 10, 33, con[5])                  # sunlit shaft edge
    c.vline(24, 10, 33, pav[1])                  # shadowed shaft edge
    c.px(23, 16, con[6])                         # statue hand grip highlight
    # Ornate three-pronged barbed Gothic trident head (x=20..27, y=2..10)
    c.hline(20, 27, 9, pav[1])                   # lower cross-guard shadow
    c.hline(20, 26, 8, con[5])                   # sunlit cross-guard bar
    # Center tallest prong (x=23..24, y=2..8)
    c.vline(23, 2, 8, con[6])
    c.vline(24, 3, 8, pav[2])
    c.px(22, 3, con[5])                          # center barb left
    c.px(25, 3, kaw[3])                          # center barb right
    # Left outer prong (x=20..21, y=4..8)
    c.vline(20, 4, 8, con[6])
    c.vline(21, 5, 8, pav[2])
    c.px(19, 5, con[4])
    # Right outer prong (x=26..27, y=4..8)
    c.vline(26, 4, 8, con[4])
    c.vline(27, 5, 8, pav[1])

    # Lush emerald moss blankets on statue shoulder, tail bend, and damp fountain base
    for mx, my, mi in [
        (11, 13, 4), (12, 14, 3), (17, 22, 3), (18, 23, 2),
        (12, 29, 4), (13, 30, 3), (7, 35, 4), (8, 36, 3), (6, 40, 3), (7, 41, 4),
        (8, 42, 2), (22, 42, 2), (23, 41, 3), (24, 42, 2),
    ]:
        c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-lk-shore-rock (3x2 = 48x32, Class B)
# Cluster of damp slate lakeside boulders fringed with dark moss and pebbles.
# ---------------------------------------------------------------------------
def make_shore_rock() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kaw = R["kawara"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    gls = R["glass"]

    # Damp waterline & contact shadow underneath the boulder cluster (y=24..30)
    c.ellipse(24.0, 26.5, 20.5, 3.8, kur[0])
    c.ellipse(11.0, 26.5, 8.5, 2.6, kur[0])
    c.ellipse(37.0, 26.0, 8.5, 2.6, kur[0])

    def draw_slate_boulder(
        cx: int, cy: int, rx: int, ry: int, top_shift: int, moss_density: int
    ) -> None:
        """Render a faceted 3/4 layered slate boulder with flat cleavage plateau & moss cap."""
        # Outer dark-slate silhouette (non-rectangular faceted polygon approximation)
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                # Perturbed faceted distance for angular Scottish slate cleavage
                nx = (x - cx) / max(rx, 1)
                ny = (y - cy) / max(ry, 1)
                facet = 0.08 * math.sin(x * 0.7 + y * 0.4) + 0.06 * math.cos(x * 0.4 - y * 0.9)
                d = (nx * nx) + (ny * ny) + facet
                if d <= 1.05:
                    if d >= 0.86 or y >= cy + ry:
                        c.px(x, y, kur[0] if x > cx else kur[1])
                    else:
                        # Separate 3/4 upper cleavage top plane vs fractured vertical front strata
                        top_boundary = (cy - ry // 5) + int((x - cx) * 0.15) + top_shift
                        if y <= top_boundary:
                            # Sunlit 3/4 upper slate plateau
                            col = kaw[5] if (x < cx + 2) else kaw[4]
                            if y == cy - ry + 1:
                                col = kaw[6]
                            c.px(x, y, col)
                        elif y == top_boundary + 1:
                            # Crisp sunlit rock ridge lip!
                            c.px(x, y, kaw[6] if x <= cx + 3 else kaw[4])
                        else:
                            # Steep fractured slate front face with diagonal cleavage strata
                            strata = (x + y * 2) % 7
                            if x < cx - rx // 3:
                                col = kaw[4] if strata != 0 else kaw[2]
                            elif x <= cx + rx // 4:
                                col = kaw[3] if strata != 0 else kur[2]
                            else:
                                col = kur[2] if strata != 0 else kur[1]
                            # Wet dark glistening base band near water/ground
                            if y >= cy + ry - 2:
                                col = kur[1] if x > cx else kaw[1]
                            c.px(x, y, col)

        # Carpet upper-left 3/4 shelf with lush damp moss & highland lichen
        for my in range(cy - ry, cy + 1):
            for mx in range(cx - rx + 1, cx + rx // 2 + 2):
                if c.get_a(mx, my) == 255:
                    m_val = (mx * 3 + my * 5) % 11
                    if m_val < moss_density and my <= cy - 1:
                        if my <= cy - ry // 2 and mx < cx:
                            c.px(mx, my, mos[4] if (mx + my) % 2 == 0 else mos[3])
                        else:
                            c.px(mx, my, mos[2] if (mx % 2 == 0) else fol[2])

    # Back-right medium slate boulder (x=29..45, y=10..26)
    draw_slate_boulder(37, 19, 8, 7, 0, 6)

    # Secondary left angled slate boulder (x=3..18, y=11..27)
    draw_slate_boulder(10, 20, 7, 7, 0, 7)

    # Primary tall tiered slate boulder in center (x=12..34, y=4..27)
    draw_slate_boulder(23, 16, 11, 11, -1, 8)

    # Extra hand-crafted slate fracture crevices, bright wet ridges & overhanging moss fringes
    # Sharp diagonal fracture crack across main boulder front face
    c.line(18, 16, 23, 24, kur[0])
    c.line(19, 16, 24, 24, kaw[4])
    c.line(26, 15, 29, 22, kur[1])
    # Hanging moss fringe dripping over the main rock brow (y=13..16)
    for mx, my, mc in [
        (16, 13, mos[4]), (17, 14, mos[3]), (18, 13, mos[4]), (20, 14, mos[3]),
        (21, 15, mos[2]), (22, 14, fol[3]), (24, 14, mos[3]),
        (7, 17, mos[4]), (8, 18, mos[3]), (34, 16, mos[3]), (35, 17, mos[2]),
    ]:
        c.px(mx, my, mc)

    # Wet glistening slate highlights & scattered shore pebbles around base (y=24..30)
    pebbles = [
        (4, 27, ibu[4], kur[1]), (6, 28, kaw[4], kur[0]),
        (15, 28, kaw[5], kur[1]), (17, 29, ibu[3], kur[0]),
        (28, 28, kaw[4], kur[0]), (31, 29, kaw[5], kur[1]),
        (42, 27, ibu[4], kur[0]), (44, 26, kaw[3], kur[1]),
    ]
    for px0, py0, hi_c, sh_c in pebbles:
        c.rect(px0, py0, px0 + 1, py0 + 1, sh_c)
        c.px(px0, py0, hi_c)

    # Tiny damp lakeside fern / grass tuft tucked between left & center boulders (x=14..16, y=23..27)
    c.line(15, 27, 13, 23, fol[3])
    c.line(15, 27, 16, 22, mos[4])
    c.px(14, 26, fol[1])
    # Damp water-sheen glints at lower waterline edge
    for gx, gy in [(12, 27), (22, 27), (23, 27), (38, 26)]:
        c.px(gx, gy, gls[3])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-lk-ripples-dc (2x1 = 32x16, Class C, decal=true)
# Walkable calm water surface glint and gentle ripple decal.
# ---------------------------------------------------------------------------
def make_ripples_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]

    # Delicate foreshortened elliptical ripple ring #1 (left-upper: center 11, 7)
    # Using broken pixel-art arcs (paired trough + crest) so it blends smoothly on water
    ring1_outer = [
        (4, 7, gls[3]), (5, 5, gls[3]), (6, 5, gls[4]), (7, 4, gls[4]), (8, 4, gls[5]),
        (13, 4, gls[4]), (14, 4, gls[3]), (16, 5, gls[3]), (17, 6, gls[4]), (18, 7, gls[3]),
        (17, 9, gls[3]), (15, 10, gls[4]), (14, 10, gls[5]), (13, 10, gls[4]),
        (8, 10, gls[4]), (7, 10, gls[3]), (5, 9, gls[3]),
    ]
    for rx, ry, col in ring1_outer:
        c.px(rx, ry, col)
        c.px_if_empty(rx, ry + 1, gls[2])  # subtle dark water trough directly under crest

    # Inner ripple arc #1 + central surface glint
    for rx, ry, col in [
        (8, 7, gls[4]), (9, 6, gls[5]), (10, 6, gls[5]), (12, 6, gls[4]),
        (13, 7, tel[3]), (12, 8, gls[4]), (10, 8, gls[5]),
        (11, 7, cwh[5]),
    ]:
        c.px(rx, ry, col)

    # Secondary gentle ripple wave & moonlight/sunlight glints (right-lower: center 23, 10)
    ring2 = [
        (18, 11, gls[3]), (19, 10, gls[4]), (20, 9, gls[4]), (21, 9, gls[5]),
        (25, 9, gls[4]), (26, 9, gls[3]), (28, 10, gls[4]), (29, 11, gls[3]),
        (27, 13, gls[4]), (26, 13, gls[5]), (24, 13, gls[4]),
        (21, 13, gls[4]), (20, 13, gls[3]),
        (22, 11, gls[5]), (23, 11, cwh[5]), (24, 11, gls[5]),
    ]
    for rx, ry, col in ring2:
        c.px(rx, ry, col)
        c.px_if_empty(rx, ry + 1, gls[2])

    # Crisp diamond water-surface sparkle glints
    for sx, sy in [(3, 3), (26, 4), (15, 13)]:
        c.px(sx, sy, cwh[5])
        c.px_if_empty(sx - 1, sy, gls[5])
        c.px_if_empty(sx + 1, sy, gls[5])
        c.px_if_empty(sx, sy - 1, gls[4])
        c.px_if_empty(sx, sy + 1, tel[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-lk-pier-sec", 4, 2, "Class A", make_pier_sec),
    ("wz-w03-lk-rowboat", 3, 2, "Class A", make_rowboat),
    ("wz-w03-lk-dock-lamp", 2, 3, "Class A", make_dock_lamp),
    ("wz-w03-lk-stone-br", 4, 3, "Class A", make_stone_br),
    ("wz-w03-lk-reeds", 2, 2, "Class B", make_reeds),
    ("wz-w03-lk-lilypads", 2, 2, "Class C (Decal)", make_lilypads),
    ("wz-w03-lk-boathouse-r", 2, 2, "Class A", make_boathouse_rack),
    ("wz-w03-lk-mer-statue", 2, 3, "Class A", make_mer_statue),
    ("wz-w03-lk-shore-rock", 3, 2, "Class B", make_shore_rock),
    ("wz-w03-lk-ripples-dc", 2, 1, "Class C (Decal)", make_ripples_dc),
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
        "W03 Herbology, Forest & Grounds - Batch w03_b04 Black Lake Pier, Boat, Reeds & Bridge (4x QA + 1x | fable-city.json)",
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

        short_id = item_id.replace("wz-w03-", "")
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
