#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W01 batch w01_b07.

Slug: w01_academy_classrooms_library / Batch: w01_b07
Title: 기숙사 침실·트렁크·부엉이새장·책상 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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


def _draw_bed_pillows(c: Canvas, main_ramp: list[RGBA], hi_col: RGBA, trim_col: RGBA) -> None:
    """Two plump 3/4 pillows resting against the headboard at y=21..25."""
    for px0, px1 in ((8, 14), (17, 23)):
        c.rect(px0, 21, px1, 25, main_ramp[3])
        c.hline(px0 + 1, px1 - 1, 21, hi_col)
        c.hline(px0 + 1, px1 - 1, 22, main_ramp[4])
        c.vline(px0, 22, 24, main_ramp[4])
        c.vline(px1, 22, 24, main_ramp[2])
        c.hline(px0 + 1, px1 - 1, 25, trim_col)
        c.px(px0, 21, main_ramp[1])
        c.px(px1, 21, main_ramp[1])
        c.px(px0, 25, main_ramp[1])
        c.px(px1, 25, main_ramp[1])


# ---------------------------------------------------------------------------
# 1. wz-w01-drm-grn-bed (2x3 = 32x48, Class A)
# Four-poster dark mahogany bed hung with deep emerald velvet curtains and silver trim.
# ---------------------------------------------------------------------------
def make_drm_grn_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    grn = R["green"]
    tea = R["teal"]
    mid = R["midori"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 45, 29, 46, asp[0])
    c.hline(6, 28, 47, asp[1])
    c.vline(29, 39, 45, asp[0])

    # 3/4 Canopy roof plane (x=3..28, y=3..13 -> 11px visible top canopy + finials)
    c.rect(4, 3, 27, 13, dkw[1])
    c.vline(3, 4, 12, dkw[0])
    c.vline(28, 4, 12, dkw[0])
    c.hline(4, 27, 3, dkw[0])
    c.hline(4, 26, 4, dkw[4])       # sunlit top-left mahogany molding
    c.vline(4, 4, 12, dkw[3])
    c.vline(27, 4, 12, dkw[1])
    c.hline(4, 27, 12, wod[3])      # front cornice highlight
    c.hline(4, 27, 13, dkw[0])      # deep cornice underside

    # Inset silver fillet & stretched emerald velvet canopy top (x=6..25, y=5..11)
    c.frame(5, 5, 26, 11, stl[3])
    c.hline(6, 25, 5, stl[5])
    c.rect(6, 6, 25, 10, grn[1])
    c.rect(7, 6, 19, 9, grn[2])
    c.hline(7, 15, 6, tea[3])       # top-left sunlit velvet sheen
    # Silver cross-piping & serpent-crest diamond medallion on canopy top
    c.hline(7, 24, 8, mid[3])
    c.vline(15, 6, 10, stl[4])
    c.vline(16, 6, 10, stl[3])
    for dx, dy, col in [
        (15, 7, stl[5]), (16, 7, stl[4]), (14, 8, stl[5]), (15, 8, grn[4]),
        (16, 8, tea[4]), (17, 8, stl[4]), (15, 9, stl[4]), (16, 9, stl[3]),
    ]:
        c.px(dx, dy, col)

    # Four gothic silver-spired corner finials (rear y=1..3, front y=10..13)
    for fx in (4, 27):
        c.px(fx, 1, stl[6])
        c.px(fx, 2, stl[4])
        c.px(fx, 3, dkw[3])
        c.px(fx, 10, stl[6])
        c.px(fx, 11, stl[4])
        c.px(fx, 12, dkw[4] if fx == 4 else dkw[2])

    # Scalloped emerald velvet front pelmet / valance (y=14..17) with silver trim & tassels
    c.rect(4, 14, 27, 16, grn[1])
    c.hline(5, 26, 14, grn[3])
    for sx in (5, 10, 16, 21):
        c.hline(sx + 1, sx + 3, 17, grn[2])
        c.px(sx, 16, grn[0])
        c.px(sx + 4, 16, grn[0])
        c.hline(sx + 1, sx + 3, 16, stl[4])
    for tx in (7, 12, 18, 23):
        c.px(tx, 17, stl[5])
        c.px(tx, 18, cwh[4])

    # Interior dark recess & gothic mahogany headboard (x=6..25, y=17..24)
    c.rect(6, 17, 25, 24, dkw[0])
    c.rect(8, 18, 23, 23, dkw[2])
    c.hline(9, 22, 18, dkw[4])
    c.hline(12, 19, 17, dkw[3])     # pointed gothic headboard crest
    c.px(15, 18, stl[5])            # silver serpent shield emblem
    c.px(16, 18, grn[3])
    c.px(15, 19, grn[4])
    c.px(16, 19, stl[4])

    # Twin pale-silver/white pillows (y=21..25)
    _draw_bed_pillows(c, cwh, whi[6], stl[3])

    # 3/4 Bed Mattress, Silver-White Turn-Down Sheet & Quilted Emerald Coverlet (y=26..39)
    c.rect(7, 26, 24, 27, cwh[4])
    c.hline(8, 22, 26, whi[6])
    c.hline(7, 24, 28, stl[4])      # silver piping border
    c.rect(7, 29, 24, 38, grn[2])
    # Top-left lighting & diamond velvet quilting
    c.rect(8, 29, 18, 34, grn[3])
    c.rect(20, 29, 24, 38, grn[1])
    for qy in range(29, 38):
        for qx in range(8, 24):
            if (qx + qy) % 4 == 0:
                c.px(qx, qy, mid[2] if qx > 18 else tea[2])
            elif (qx - qy) % 4 == 0 and qx < 18 and qy < 34:
                c.px(qx, qy, grn[4])
    # Silver-embroidered foot runner across blanket (y=35..36)
    c.hline(7, 24, 35, stl[4])
    for rx in range(8, 24, 3):
        c.px(rx, 35, cwh[5])
        c.px(rx + 1, 36, tea[4])
    c.hline(7, 24, 37, grn[1])

    # Tied-back lush emerald velvet curtains wrapping outer posts (y=15..40)
    # Left drape (x=2..8, gathered at y=28..29)
    for y in range(15, 41):
        if y < 21:
            x0, x1 = 3, 8
        elif y < 27:
            x0, x1 = 2, 7
        elif y <= 29:
            x0, x1 = 3, 6
        elif y < 36:
            x0, x1 = 2, 7
        else:
            x0, x1 = 3, 7
        c.hline(x0, x1, y, grn[2])
        c.px(x0, y, grn[0])
        c.px(x0 + 1, y, grn[3] if y < 33 else grn[2])
        if x0 + 2 <= x1 - 1:
            c.px(x0 + 2, y, tea[3] if y < 27 else grn[1])
        c.px(x1, y, grn[0])
    # Left silver tie-back cord & tassel
    c.hline(3, 6, 28, stl[5])
    c.hline(3, 6, 29, stl[3])
    c.px(6, 30, cwh[5])
    c.px(6, 31, stl[4])

    # Right drape (x=23..29, gathered at y=28..29, shaded side)
    for y in range(15, 41):
        if y < 21:
            x0, x1 = 23, 28
        elif y < 27:
            x0, x1 = 24, 29
        elif y <= 29:
            x0, x1 = 25, 28
        elif y < 36:
            x0, x1 = 24, 29
        else:
            x0, x1 = 24, 28
        c.hline(x0, x1, y, grn[1])
        c.px(x0, y, grn[0])
        c.px(x0 + 1, y, grn[2])
        if x0 + 2 <= x1 - 1:
            c.px(x0 + 2, y, mid[1])
        c.px(x1, y, grn[0])
    # Right silver tie-back cord & tassel
    c.hline(25, 28, 28, stl[4])
    c.hline(25, 28, 29, stl[2])
    c.px(25, 30, cwh[4])
    c.px(25, 31, stl[3])

    # Carved Gothic Mahogany Footboard & Front Post Legs (y=38..45)
    c.rect(6, 38, 25, 43, dkw[1])
    c.hline(6, 25, 38, wod[3])      # sunlit mahogany top rail
    c.hline(7, 19, 38, wod[4])
    c.hline(6, 25, 43, dkw[0])
    # Gothic pointed arch panels in footboard
    for px0 in (8, 13, 18):
        c.rect(px0, 40, px0 + 3, 42, dkw[2])
        c.hline(px0 + 1, px0 + 2, 39, dkw[3])
        c.px(px0, 42, dkw[0])
    c.px(7, 39, stl[4])
    c.px(24, 39, stl[3])
    # Sturdy front corner post legs (x=3..5 and x=26..28, y=40..45)
    for lx0, hi in ((3, dkw[3]), (26, dkw[2])):
        c.rect(lx0, 40, lx0 + 2, 45, dkw[1])
        c.vline(lx0, 40, 44, dkw[0])
        c.vline(lx0 + 1, 40, 44, hi)
        c.vline(lx0 + 2, 40, 45, dkw[0])
        c.px(lx0 + 1, 40, stl[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-drm-blu-bed (2x3 = 32x48, Class A)
# Four-poster walnut bed draped in royal sapphire curtains patterned with faint bronze stars.
# ---------------------------------------------------------------------------
def make_drm_blu_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    cha = R["cha"]
    dkw = R["darkwood"]
    blu = R["blue"]
    nav = R["navy"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 45, 29, 46, asp[0])
    c.hline(6, 28, 47, asp[1])
    c.vline(29, 39, 45, asp[0])

    # 3/4 Arched Walnut Canopy Roof (x=3..28, y=3..13) + celestial front pediment crest (y=1..3)
    c.rect(4, 3, 27, 13, wod[2])
    c.vline(3, 4, 12, wod[0])
    c.vline(28, 4, 12, wod[0])
    c.hline(4, 27, 3, wod[0])
    c.hline(4, 26, 4, cha[5])       # warm sunlit walnut molding
    c.vline(4, 4, 12, wod[4])
    c.vline(27, 4, 12, wod[1])
    c.hline(4, 27, 12, cha[5])
    c.hline(4, 27, 13, wod[0])

    # Celestial arched walnut crest at rear/top center (x=11..20, y=1..3)
    c.hline(12, 19, 2, wod[3])
    c.hline(11, 20, 3, cha[5])
    c.hline(13, 18, 1, wod[1])
    c.px(15, 1, yel[4])             # bronze star/crescent crown finial
    c.px(16, 1, ora[4])

    # Inset bronze fillet & royal sapphire canopy top with celestial compass motif (x=6..25, y=5..11)
    c.frame(5, 5, 26, 11, ora[2])
    c.hline(6, 25, 5, yel[3])
    c.rect(6, 6, 25, 10, nav[2])
    c.rect(7, 6, 19, 9, blu[2])
    c.hline(7, 15, 6, blu[3])
    # Bronze compass star on canopy cloth
    for sx, sy, col in [
        (15, 6, yel[3]), (16, 10, yel[2]), (13, 8, yel[3]), (18, 8, yel[2]),
        (15, 8, yel[5]), (16, 8, yel[4]), (15, 7, ora[4]), (16, 9, ora[3]),
        (9, 7, yel[3]), (22, 9, ora[3]), (10, 9, cre[3]), (21, 7, yel[3]),
    ]:
        c.px(sx, sy, col)

    # Turned bronze corner finials
    for fx in (4, 27):
        c.px(fx, 1, yel[5] if fx == 4 else yel[4])
        c.px(fx, 2, ora[3])
        c.px(fx, 3, wod[3])
        c.px(fx, 10, yel[5] if fx == 4 else yel[4])
        c.px(fx, 11, ora[3])
        c.px(fx, 12, cha[5] if fx == 4 else wod[3])

    # Pointed sapphire pelmet / swags (y=14..17) with bronze braid
    c.rect(4, 14, 27, 16, blu[2])
    c.hline(5, 25, 14, blu[3])
    for px in (6, 12, 19, 25):
        c.hline(px - 1, px + 1, 17, nav[2])
        c.px(px, 18, yel[4])        # bronze drop bead
    c.hline(4, 27, 16, ora[3])
    for bx in range(5, 27, 2):
        c.px(bx, 16, yel[4])

    # Interior dark recess & arched walnut spindle headboard (x=6..25, y=17..24)
    c.rect(6, 17, 25, 24, nav[0])
    c.rect(8, 18, 23, 23, wod[2])
    c.hline(9, 22, 18, cha[5])
    for sx in range(10, 22, 2):
        c.vline(sx, 19, 21, cha[4])
        c.vline(sx + 1, 19, 21, dkw[1])

    # Twin cream & sky-piped pillows (y=21..25)
    _draw_bed_pillows(c, cre, cre[6], blu[4])

    # Folded sky-blue top sheet & Star-Patterned Royal Sapphire Duvet (y=26..38)
    c.rect(7, 26, 24, 27, blu[5])
    c.hline(8, 21, 26, cwh[5])
    c.hline(7, 24, 28, yel[3])      # bronze piping
    c.rect(7, 29, 24, 38, blu[2])
    c.rect(8, 29, 18, 34, blu[3])
    c.rect(20, 29, 24, 38, nav[2])
    # Faint bronze stars scattered across sapphire quilt
    for sx, sy, col in [
        (10, 30, yel[4]), (14, 32, cre[4]), (18, 30, yel[3]), (22, 32, ora[3]),
        (9, 33, ora[4]), (16, 34, yel[4]), (12, 37, yel[3]), (20, 37, ora[3]),
    ]:
        c.px(sx, sy, col)
    # Bronze-and-navy tapestry runner across foot of bed (y=35..36)
    c.hline(7, 24, 35, nav[1])
    c.hline(7, 24, 36, ora[3])
    for rx in range(8, 24, 2):
        c.px(rx, 35, yel[4])
        c.px(rx + 1, 36, yel[3])

    # Flowing Royal Sapphire Curtains with faint bronze star speckles (y=15..40)
    left_stars = {(4, 19), (6, 22), (4, 25), (5, 33), (4, 37)}
    for y in range(15, 41):
        if y < 20:
            x0, x1 = 3, 9
        elif y < 27:
            x0, x1 = 2, 7
        elif y <= 28:
            x0, x1 = 3, 6
        elif y < 36:
            x0, x1 = 2, 7
        else:
            x0, x1 = 3, 7
        c.hline(x0, x1, y, blu[2])
        c.px(x0, y, nav[0])
        c.px(x0 + 1, y, blu[4] if y < 27 else blu[3])
        if x0 + 2 <= x1 - 1:
            c.px(x0 + 2, y, blu[3] if y < 25 else nav[2])
        c.px(x1, y, nav[0])
    for sx, sy in left_stars:
        c.px(sx, sy, yel[4] if sy < 30 else ora[4])
    c.hline(3, 6, 27, yel[4])
    c.hline(3, 6, 28, ora[3])
    c.px(6, 29, yel[5])
    c.px(6, 30, ora[3])

    right_stars = {(26, 19), (25, 23), (27, 25), (26, 32), (27, 36)}
    for y in range(15, 41):
        if y < 20:
            x0, x1 = 22, 28
        elif y < 27:
            x0, x1 = 24, 29
        elif y <= 28:
            x0, x1 = 25, 28
        elif y < 36:
            x0, x1 = 24, 29
        else:
            x0, x1 = 24, 28
        c.hline(x0, x1, y, nav[2])
        c.px(x0, y, nav[0])
        c.px(x0 + 1, y, blu[2])
        if x0 + 2 <= x1 - 1:
            c.px(x0 + 2, y, nav[1])
        c.px(x1, y, nav[0])
    for sx, sy in right_stars:
        c.px(sx, sy, yel[3] if sy < 26 else ora[3])
    c.hline(25, 28, 27, yel[3])
    c.hline(25, 28, 28, ora[2])
    c.px(25, 29, yel[4])
    c.px(25, 30, ora[3])

    # Carved Walnut Footboard & Turned Posts (y=38..45)
    c.rect(6, 38, 25, 43, wod[2])
    c.hline(6, 25, 38, cha[5])
    c.hline(7, 19, 38, cha[6])
    c.hline(6, 25, 43, wod[0])
    for px0 in (8, 16):
        c.rect(px0, 40, px0 + 6, 42, wod[3])
        c.hline(px0 + 1, px0 + 5, 39, cha[4])
        c.px(px0 + 3, 41, yel[4])   # bronze star medallion
    for lx0, hi in ((3, cha[5]), (26, wod[3])):
        c.rect(lx0, 40, lx0 + 2, 45, wod[2])
        c.vline(lx0, 40, 44, wod[0])
        c.vline(lx0 + 1, 40, 44, hi)
        c.vline(lx0 + 2, 40, 45, wod[0])
        c.px(lx0 + 1, 40, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-drm-ylw-bed (2x3 = 32x48, Class A)
# Warm honey-oak four-poster bed with cozy ochre-gold curtains and patchwork quilt.
# ---------------------------------------------------------------------------
def make_drm_ylw_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    cre = R["cream"]
    kin = R["kinari"]
    mos = R["moss"]
    roo = R["rooftile"]
    bri = R["brick"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 45, 29, 46, asp[0])
    c.hline(6, 28, 47, asp[1])
    c.vline(29, 39, 45, asp[0])

    # 3/4 Warm Honey-Oak Timbered Canopy Roof (x=3..28, y=3..13)
    c.rect(4, 3, 27, 13, ced[3])
    c.vline(3, 4, 12, ced[0])
    c.vline(28, 4, 12, ced[0])
    c.hline(4, 27, 3, ced[0])
    c.hline(4, 26, 4, ced[6])       # bright sunlit honey-oak top bevel
    c.vline(4, 4, 12, ced[5])
    c.vline(27, 4, 12, ced[2])
    c.hline(4, 27, 12, ced[5])
    c.hline(4, 27, 13, ced[0])

    # Four coffered ochre-gold fabric panels divided by honey-oak cross-beams (x=6..25, y=5..11)
    for bx0, bx1, by0, by1, tone in [
        (6, 14, 5, 7, yel[4]),
        (17, 25, 5, 7, yel[3]),
        (6, 14, 9, 11, yel[3]),
        (17, 25, 9, 11, ora[3]),
    ]:
        c.rect(bx0, by0, bx1, by1, tone)
        c.hline(bx0, bx1, by0, yel[5] if tone == yel[4] else yel[4])
        c.hline(bx0, bx1, by1, ora[2])
    # Honey-oak cross-beam muntins
    c.hline(6, 25, 8, ced[4])
    c.vline(15, 5, 11, ced[5])
    c.vline(16, 5, 11, ced[3])

    # Rounded honey-oak acorn corner finials
    for fx in (4, 27):
        c.px(fx, 1, ced[5] if fx == 4 else ced[4])
        c.px(fx, 2, flw[4])
        c.px(fx, 3, ced[2])
        c.px(fx, 10, ced[6] if fx == 4 else ced[4])
        c.px(fx, 11, flw[4])
        c.px(fx, 12, ced[3])

    # Cozy ruffled ochre-gold cottage valance with cream lace border (y=14..17)
    c.rect(4, 14, 27, 16, yel[3])
    c.hline(5, 25, 14, yel[4])
    for rx in range(5, 27, 3):
        c.vline(rx, 14, 16, ora[3])
        c.px(rx + 1, 17, cre[5])
        c.px(rx + 2, 17, cre[4])
    c.hline(5, 26, 16, cre[5])

    # Interior warm alcove & honey-oak cottage slatted headboard (x=6..25, y=17..24)
    c.rect(6, 17, 25, 24, wod[0])
    c.rect(8, 18, 23, 23, ced[3])
    c.hline(9, 22, 18, ced[5])
    for sx in range(9, 23, 3):
        c.vline(sx, 19, 22, ced[1])
        c.vline(sx + 1, 19, 22, ced[4])

    # Plump warm kinari/cream pillows (y=21..25)
    _draw_bed_pillows(c, cre, cre[6], kin[3])

    # Cream sheet fold & Cozy Multi-Square Patchwork Quilt (y=26..38)
    c.rect(7, 26, 24, 27, cre[5])
    c.hline(8, 22, 26, cre[6])
    # 4 columns x 3 rows patchwork squares across x=7..24, y=28..38
    patches = [
        [(yel[4], yel[3]), (roo[5], roo[4]), (cre[5], cre[4]), (mos[4], mos[3])],
        [(mos[4], mos[3]), (yel[4], ora[4]), (bri[5], bri[4]), (yel[3], ora[3])],
        [(cre[5], strw[4]), (mos[3], mos[2]), (yel[4], yel[3]), (roo[4], bri[3])],
    ]
    col_ranges = [(7, 11), (12, 15), (16, 19), (20, 24)]
    row_ranges = [(28, 31), (32, 34), (35, 38)]
    for ri, (ry0, ry1) in enumerate(row_ranges):
        for ci, (cx0, cx1) in enumerate(col_ranges):
            hi_c, base_c = patches[ri][ci]
            c.rect(cx0, ry0, cx1, ry1, base_c)
            c.hline(cx0, cx1 - 1, ry0, hi_c)
            c.vline(cx0, ry0, ry1 - 1, hi_c)
            c.vline(cx1, ry0, ry1, wod[2])  # cozy quilt seam stitch
        c.hline(7, 24, ry1, wod[2])

    # Cozy Ochre-Gold Gathered Curtains with dark leather tie loops (y=15..40)
    for y in range(15, 41):
        if y < 21:
            x0, x1 = 3, 8
        elif y < 28:
            x0, x1 = 2, 7
        elif y <= 29:
            x0, x1 = 3, 6
        elif y < 36:
            x0, x1 = 2, 7
        else:
            x0, x1 = 3, 7
        c.hline(x0, x1, y, yel[3])
        c.px(x0, y, yel[0])
        c.px(x0 + 1, y, yel[4] if y < 32 else yel[3])
        if x0 + 2 <= x1 - 1:
            c.px(x0 + 2, y, yel[5] if y < 24 else ora[3])
        c.px(x1, y, ora[1])
    c.hline(3, 6, 28, wod[2])
    c.hline(3, 6, 29, wod[1])

    for y in range(15, 41):
        if y < 21:
            x0, x1 = 23, 28
        elif y < 28:
            x0, x1 = 24, 29
        elif y <= 29:
            x0, x1 = 25, 28
        elif y < 36:
            x0, x1 = 24, 29
        else:
            x0, x1 = 24, 28
        c.hline(x0, x1, y, ora[3])
        c.px(x0, y, ora[1])
        c.px(x0 + 1, y, yel[3])
        if x0 + 2 <= x1 - 1:
            c.px(x0 + 2, y, ora[2])
        c.px(x1, y, yel[0])
    c.hline(25, 28, 28, wod[2])
    c.hline(25, 28, 29, wod[1])

    # Honey-Oak Cottage Footboard & Turned Legs (y=38..45)
    c.rect(6, 38, 25, 43, ced[3])
    c.hline(6, 25, 38, ced[5])
    c.hline(7, 19, 38, ced[6])
    c.hline(6, 25, 43, ced[0])
    for sx in range(8, 24, 3):
        c.vline(sx, 39, 42, ced[4])
        c.vline(sx + 1, 39, 42, flw[2])
    for lx0, hi in ((3, ced[5]), (26, ced[3])):
        c.rect(lx0, 40, lx0 + 2, 45, ced[2])
        c.vline(lx0, 40, 44, ced[0])
        c.vline(lx0 + 1, 40, 44, hi)
        c.vline(lx0 + 2, 40, 45, ced[0])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-drm-trunk (2x2 = 32x32, Class A)
# Sturdy leather-bound student steamer trunk with brass corner clasps and colorful travel stickers.
# ---------------------------------------------------------------------------
def make_drm_trunk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    blu = R["blue"]
    tea = R["teal"]
    grn = R["green"]
    cre = R["cream"]
    bri = R["brick"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.rect(3, 27, 30, 29, asp[0])
    c.hline(5, 29, 30, asp[1])
    c.vline(30, 20, 28, asp[0])

    # Side leather carry handles protruding at x=1 and x=30 (y=18..22)
    c.vline(1, 18, 21, dkw[1])
    c.px(1, 19, cha[4])
    c.vline(30, 18, 21, dkw[0])

    # Main trunk body contour (x=2..29, y=5..27) with beveled upper lid
    c.hline(4, 27, 5, dkw[1])
    c.rect(2, 6, 29, 27, dkw[0])

    # 3/4 Top Lid Plane (x=3..28, y=6..15 -> 10px deep flat/slightly arched lid)
    c.rect(3, 6, 28, 14, cha[4])
    c.hline(4, 27, 6, cha[5])       # top-left sunlit leather sheen
    c.rect(3, 7, 17, 11, cha[5])
    c.rect(21, 9, 28, 14, cha[3])
    c.hline(3, 28, 15, cha[6])      # crisp front leather lid bevel

    # Dark iron-leather perimeter binding around top lid
    c.vline(3, 6, 14, dkw[2])
    c.vline(28, 6, 14, dkw[1])

    # Brass L-corner bumper plates on all 4 corners of top lid
    for cx0, cy0, hi in ((2, 6, yel[5]), (26, 6, yel[4]), (2, 13, yel[5]), (26, 13, yel[3])):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 2, yel[3])
        c.px(cx0 + 1, cy0, hi)
        c.px(cx0, cy0 + 1, hi)
        c.px(cx0 + 3, cy0 + 2, ora[2])

    # Two wooden reinforcement battens running front-to-back across lid (x=9..10, x=21..22)
    for bx in (9, 21):
        c.vline(bx, 6, 15, ced[4])
        c.vline(bx + 1, 6, 15, wod[3])
        for ry in (7, 11, 14):
            c.px(bx, ry, yel[4])    # brass rivets

    # Colorful travel stickers on leather lid
    # 1) Crimson crest sticker on left panel (x=5..7, y=8..10)
    c.rect(5, 8, 7, 10, red[3])
    c.px(5, 8, red[4])
    c.px(6, 9, yel[4])
    # 2) Tilted teal-and-cream diamond academy label in center (x=13..17, y=8..11)
    c.rect(14, 8, 16, 11, tea[3])
    c.hline(13, 17, 9, tea[4])
    c.px(15, 9, cre[5])
    c.px(15, 10, cre[4])
    # 3) Royal blue pennant sticker on right panel (x=24..26, y=9..11)
    c.rect(24, 9, 26, 10, blu[4])
    c.px(25, 10, cre[5])
    c.px(24, 11, blu[3])

    # Lid seam shadow & brass trim strip (y=16..17)
    c.hline(2, 29, 16, ora[3])
    c.hline(3, 18, 16, yel[3])
    c.hline(3, 28, 17, dkw[0])

    # Front Elevation of Steamer Trunk (x=3..28, y=18..26)
    c.rect(3, 18, 28, 26, cha[3])
    c.rect(3, 18, 15, 24, cha[4])
    c.rect(22, 19, 28, 26, cha[2])
    c.hline(3, 28, 26, dkw[2])      # reinforced lower wooden curb

    # Front travel sticker (ochre & emerald shield at x=5..7, y=20..22)
    c.rect(5, 20, 7, 22, yel[4])
    c.px(6, 21, grn[3])
    c.px(7, 22, cre[5])

    # Twin buckled russet leather cinch straps (x=9..10 and x=21..22, y=16..26)
    for sx in (9, 21):
        c.vline(sx, 16, 26, bri[2])
        c.vline(sx + 1, 16, 26, bri[1])
        # Gleaming brass strap buckle at y=19..21
        c.frame(sx - 1, 19, sx + 2, 21, yel[4])
        c.px(sx - 1, 19, yel[5])
        c.px(sx + 2, 21, ora[2])

    # Ornate central heavy brass lock hasp & escutcheon plate (x=13..18, y=15..22)
    c.rect(13, 15, 18, 21, yel[3])
    c.hline(14, 17, 15, yel[5])
    c.vline(13, 16, 20, yel[4])
    c.vline(18, 16, 21, ora[2])
    c.hline(14, 17, 22, ora[3])
    # Keyhole slot
    c.px(15, 18, ink[0])
    c.px(16, 18, ink[0])
    c.px(15, 19, ink[0])
    c.px(16, 20, yel[4])

    # Heavy brass bottom corner guards (x=2..5 and x=26..29, y=24..27)
    for bx0, hi in ((2, yel[4]), (26, yel[3])):
        c.rect(bx0, 24, bx0 + 3, 27, ora[3])
        c.hline(bx0, bx0 + 2, 24, hi)
        c.vline(bx0, 24, 26, hi)
        c.px(bx0 + 3, 27, yel[1])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-drm-wardrobe (2x3 = 32x48, Class A)
# Tall carved oak double-door wardrobe with gothic pointed panel moldings.
# ---------------------------------------------------------------------------
def make_drm_wardrobe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 29, 46, asp[0])
    c.hline(5, 28, 47, asp[1])
    c.vline(29, 36, 45, asp[0])

    # 3/4 Top Roof Slab of Wardrobe (x=3..28, y=4..11 -> clear 8px top plane + gothic crown)
    c.hline(5, 26, 3, dkw[1])
    c.rect(3, 4, 28, 11, wod[4])
    c.vline(3, 4, 10, dkw[1])
    c.vline(28, 4, 10, dkw[0])
    c.rect(4, 4, 20, 8, ced[4])     # sunlit top-left oak roof plane
    c.hline(5, 25, 4, ced[5])
    # Subtle oak plank seam lines across top plane
    c.hline(4, 27, 7, wod[3])
    c.hline(4, 27, 9, wod[3])

    # Carved gothic gable finial crowning the front cornice center (x=11..20, y=2..12)
    c.hline(15, 16, 2, dkw[1])
    c.hline(14, 17, 3, ced[5])
    c.hline(13, 18, 9, dkw[2])
    c.hline(12, 19, 10, ced[5])
    c.px(15, 9, yel[4])             # tiny brass crest stud
    c.px(16, 9, ora[3])

    # Overhanging molded gothic cornice (x=2..29, y=11..13)
    c.hline(2, 29, 11, ced[5])
    c.px(2, 11, dkw[1])
    c.px(29, 11, dkw[0])
    c.hline(2, 29, 12, wod[3])
    c.hline(3, 28, 13, dkw[0])      # deep overhang shadow

    # Main Wardrobe Case & Corner Fluted Pilasters (x=3..28, y=14..42)
    c.rect(3, 14, 28, 42, wod[3])
    c.vline(3, 14, 42, dkw[1])
    c.vline(4, 14, 37, ced[4])      # sunlit left pilaster
    c.vline(27, 14, 37, wod[1])     # shaded right pilaster
    c.vline(28, 14, 42, dkw[0])

    # Center double-door seam (x=15..16, y=14..37)
    c.vline(15, 14, 37, dkw[0])
    c.vline(16, 14, 37, ced[4])

    # Left Door (x=6..14) & Right Door (x=17..25) with Gothic Pointed Arch Panel Moldings (y=15..36)
    for dx0, dx1, sunlit in ((6, 14, True), (17, 25, False)):
        # Recessed gothic lancet arch panel
        cx = (dx0 + dx1) // 2
        # Pointed arch apex (y=16..20)
        c.px(cx, 16, dkw[1])
        c.hline(cx - 1, cx + 1, 17, dkw[1])
        c.hline(cx - 2, cx + 2, 18, dkw[1])
        c.hline(cx - 3, cx + 3, 19, dkw[1])
        c.rect(dx0 + 1, 20, dx1 - 1, 35, wod[2] if sunlit else wod[1])
        # Inner gothic trefoil & vertical linenfold carving
        c.px(cx, 18, dkw[2])
        c.hline(cx - 1, cx + 1, 19, wod[2])
        c.vline(dx0 + 1, 20, 35, dkw[1])
        c.vline(dx1 - 1, 20, 35, ced[4] if sunlit else wod[3])  # inner right bevel catches top-left light
        c.hline(dx0 + 1, dx1 - 1, 35, ced[4] if sunlit else wod[3])  # inner bottom sill catches sun
        # Vertical linenfold ridges inside panel
        c.vline(cx - 1, 21, 34, cha[4] if sunlit else wod[2])
        c.vline(cx, 20, 34, wod[3] if sunlit else wod[2])
        c.vline(cx + 1, 21, 34, dkw[2])

    # Wrought-iron gothic strap hinges on outer edges (y=18 and y=33)
    for hy in (18, 33):
        c.hline(4, 7, hy, stl[1])
        c.px(7, hy, stl[3])
        c.hline(24, 27, hy, stl[1])
        c.px(24, hy, stl[2])

    # Twin brass door handles & escutcheons (x=13 and x=18, y=25..27)
    for hx, hi in ((13, yel[5]), (18, yel[4])):
        c.vline(hx, 25, 27, ora[3])
        c.px(hx, 26, hi)

    # Waist molding & Full-Width Lower Linen Drawer (y=37..42)
    c.hline(2, 29, 37, ced[5])
    c.hline(3, 28, 38, dkw[1])
    c.rect(5, 39, 26, 41, wod[2])
    c.hline(5, 26, 41, ced[4])
    c.vline(5, 39, 41, dkw[1])
    # Brass drop pulls on lower drawer
    for px in (10, 21):
        c.px(px, 40, yel[5])
        c.px(px + 1, 40, ora[3])
    c.hline(3, 28, 42, dkw[0])

    # Carved Gothic Bracket Feet & Arched Apron Cutout (y=43..45)
    for fx0, fx1, hi in ((3, 7, ced[4]), (24, 28, wod[2])):
        c.rect(fx0, 43, fx1, 45, wod[2])
        c.vline(fx0, 43, 45, dkw[1])
        c.vline(fx1, 43, 45, dkw[0])
        c.hline(fx0 + 1, fx1 - 1, 43, hi)
    c.hline(8, 23, 43, dkw[1])
    c.px(8, 44, dkw[1])
    c.px(23, 44, dkw[0])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-drm-study-dk (2x2 = 32x32, Class A)
# Compact wooden student desk with open spellbook, stacked parchment, and candle lamp.
# ---------------------------------------------------------------------------
def make_drm_study_dk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    mpl = R["maple"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 30, 29, asp[0])
    c.hline(5, 29, 30, asp[1])

    # Low carved back gallery rail along rear of desktop (x=3..28, y=5..7)
    c.hline(3, 28, 5, dkw[1])
    c.hline(3, 28, 6, ced[4])
    c.px(3, 6, dkw[1])
    c.px(28, 6, dkw[0])

    # 3/4 Oak Desktop Surface (x=2..29, y=7..17 -> 11px deep top plane)
    c.rect(2, 7, 29, 17, wod[4])
    c.vline(2, 7, 17, dkw[1])
    c.vline(29, 7, 17, dkw[0])
    c.rect(3, 7, 22, 15, ced[4])
    # Warm golden pool of candlelight on upper-left oak surface
    c.rect(4, 8, 10, 13, flw[5])
    c.hline(3, 28, 16, ced[5])      # crisp front bevel highlight
    c.hline(3, 28, 17, dkw[0])      # desktop overhang shadow

    # 1) Brass Candle Lamp on upper-left (x=4..8, y=1..12)
    c.rect(5, 10, 8, 11, ora[3])    # brass saucer base
    c.hline(5, 7, 10, yel[4])
    c.px(8, 11, ora[2])
    c.vline(6, 5, 9, cre[6])        # ivory beeswax candle
    c.vline(7, 6, 9, cre[4])
    # Glowing candle flame (y=1..4)
    c.px(6, 1, ora[4])
    c.px(6, 2, yel[5])
    c.px(7, 2, ora[4])
    c.px(5, 3, ora[4])
    c.px(6, 3, cre[6])
    c.px(7, 3, yel[5])
    c.px(6, 4, yel[4])

    # 2) Open Leather-Bound Spellbook in center of desktop (x=9..19, y=8..15)
    c.rect(9, 8, 19, 15, mpl[1])    # crimson-mahogany leather cover rim
    c.rect(10, 8, 13, 14, cre[5])   # left parchment page
    c.rect(15, 8, 18, 14, cre[4])   # right parchment page
    c.vline(14, 8, 14, cre[2])      # center spine gutter
    c.hline(10, 13, 8, cre[6])
    # Tiny illuminated arcane diagram & rune script on pages
    c.px(11, 10, red[3])
    c.px(12, 10, yel[3])
    c.hline(11, 12, 12, ink[2])
    c.px(16, 9, blu[3])
    c.px(17, 10, blu[3])
    c.hline(16, 17, 12, ink[2])
    # Red bookmark ribbon draping over desk lip
    c.vline(14, 14, 17, red[3])
    c.px(14, 16, red[4])

    # 3) Stacked Parchment Sheets, Inkwell & Feather Quill on right (x=20..28, y=4..15)
    c.rect(20, 10, 26, 14, cre[3])  # parchment stack shadow edge
    c.rect(20, 10, 25, 13, cre[5])  # top sheet
    c.hline(21, 24, 11, cre[2])     # handwritten note line
    # Cobalt glass inkpot at (25..26, 7..9)
    c.rect(25, 8, 26, 9, nav[1])
    c.px(25, 8, gls[5])
    c.px(25, 7, yel[4])             # brass inkpot rim
    # White feather quill angled up-right (x=26..28, y=4..7)
    c.px(26, 7, cwh[3])
    c.px(26, 6, whi[5])
    c.px(27, 6, whi[6])
    c.px(27, 5, whi[6])
    c.px(28, 5, cwh[4])
    c.px(28, 4, whi[5])

    # Lower Desk Frame: Left Leg, Dark Kneehole & Right 2-Drawer Pedestal (y=18..28)
    # Left desk leg (x=3..4)
    c.vline(3, 18, 28, dkw[1])
    c.vline(4, 18, 28, ced[4])
    # Dark kneehole recess (x=5..16, y=18..26)
    c.rect(5, 18, 16, 25, dkw[0])
    c.hline(5, 16, 24, dkw[2])      # rear stretcher bar

    # Right 2-drawer oak pedestal (x=17..28, y=18..28)
    c.rect(17, 18, 28, 28, wod[3])
    c.vline(17, 18, 28, dkw[1])
    c.vline(28, 18, 28, dkw[0])
    for dy0, dy1 in ((19, 22), (24, 27)):
        c.rect(18, dy0, 27, dy1, wod[2])
        c.hline(18, 26, dy0, ced[4])
        c.hline(18, 27, dy1, dkw[1])
        c.px(22, dy0 + 1, yel[5])   # brass drawer pull
        c.px(23, dy0 + 1, ora[3])

    # Compact carved oak student chair tucked in front of kneehole (x=6..15, y=16..29)
    c.hline(7, 14, 16, dkw[1])
    c.hline(7, 14, 17, ced[5])      # sunlit curved top rail of chair backrest
    c.rect(6, 18, 15, 22, wod[3])
    c.vline(6, 17, 28, dkw[1])
    c.vline(7, 18, 28, ced[4])
    c.vline(14, 18, 28, wod[2])
    c.vline(15, 17, 28, dkw[0])
    # Chair backrest spindles & burgundy seat cushion peeking at sides
    c.rect(8, 19, 13, 21, dkw[2])
    c.vline(9, 19, 21, ced[4])
    c.vline(12, 19, 21, wod[4])
    c.hline(8, 13, 22, mpl[3])      # burgundy velvet seat cushion
    c.hline(8, 13, 23, dkw[1])
    # Open space under chair legs (x=8..13, y=24..28)
    c.rect(8, 24, 13, 27, asp[0])
    c.hline(8, 13, 25, wod[2])      # chair stretcher rung
    c.rect(8, 28, 13, 28, asp[0])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-drm-owl-cage (1x2 = 16x32, Class A)
# Domed brass birdcage resting on a narrow oak side stand with perched white owl.
# ---------------------------------------------------------------------------
def make_drm_owl_cage() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 13, 30, asp[0])
    c.hline(5, 12, 31, asp[1])

    # Top brass hanging ring & finial (x=7..8, y=1..2)
    c.px(7, 1, yel[5])
    c.px(8, 1, ora[3])
    c.px(7, 2, yel[4])
    c.px(8, 2, yel[2])

    # Domed Brass Birdcage Crown (y=3..7, sculpted dome curve)
    dome_rows = [
        (3, 5, 10),
        (4, 4, 11),
        (5, 3, 12),
        (6, 2, 13),
        (7, 2, 13),
    ]
    for y, x0, x1 in dome_rows:
        c.hline(x0, x1, y, ink[0])
        c.px(x0, y, yel[1] if x0 == 2 else ora[2])
        c.px(x0 + 1, y, yel[5])     # bright sunlit left brass rib
        if x0 + 3 <= x1 - 2:
            c.px(7, y, yel[4])      # center brass dome rib
            c.px(8, y, ora[3])
        c.px(x1 - 1, y, yel[3])
        c.px(x1, y, yel[0])

    # 3/4 Upper Brass Collar Ring (y=8, x=2..13)
    c.hline(2, 13, 8, yel[3])
    c.hline(3, 8, 8, yel[5])
    c.px(2, 8, ora[2])
    c.px(13, 8, yel[0])

    # Cage Cylindrical Interior (x=2..13, y=9..15)
    c.rect(2, 9, 13, 15, ink[0])
    c.vline(2, 9, 15, yel[4])       # left sunlit brass frame bar
    c.vline(13, 9, 15, yel[0])      # right dark brass contour
    c.vline(12, 9, 15, ora[2])      # right inner brass bar
    c.vline(4, 9, 15, yel[3])       # front-left wire bar

    # Wooden perch rod across cage at y=14 (x=3..12)
    c.hline(3, 12, 14, wod[4])
    c.px(3, 14, ced[5])
    c.px(12, 14, dkw[2])

    # Perched Snowy White Owl inside cage (x=5..10, y=9..15)
    # Round snowy owl head (x=6..9, y=9..10)
    c.hline(6, 9, 9, whi[6])
    c.px(9, 9, cwh[4])
    # Expressive amber-gold owl eyes & tiny beak
    c.px(6, 10, yel[4])
    c.px(7, 10, whi[5])
    c.px(8, 10, ora[4])             # tiny orange beak
    c.px(9, 10, yel[4])
    # Plump snowy chest & dappled wing (x=5..10, y=11..13)
    c.rect(5, 11, 10, 13, whi[5])
    c.vline(5, 11, 13, whi[6])      # sunlit left breast
    c.px(7, 12, cwh[3])             # snowy grey wing fleck
    c.px(9, 11, cwh[3])
    c.vline(10, 11, 13, cwh[2])     # shaded right wing
    # Talons gripping perch & tail tip below perch
    c.px(6, 14, ora[4])
    c.px(9, 14, ora[4])
    c.px(8, 15, cwh[4])
    c.px(9, 15, cwh[2])

    # Subtle front-right brass wire glint at x=11 without covering owl face
    for wy in (9, 11, 13, 15):
        c.px(11, wy, yel[2])

    # 3/4 Brass Cage Tray Base (x=2..13, y=16..18)
    c.hline(2, 13, 16, yel[4])
    c.hline(3, 9, 16, cre[5])       # bright brass rim highlight
    c.hline(2, 13, 17, ora[3])
    c.px(2, 17, yel[3])
    c.px(13, 17, yel[0])
    c.hline(3, 12, 18, yel[1])

    # Narrow Turned Oak Side Stand (x=2..13, y=19..30)
    # Round 3/4 oak stand tabletop (y=19..20)
    c.hline(2, 13, 19, ced[4])
    c.hline(3, 9, 19, ced[5])
    c.px(2, 19, dkw[1])
    c.px(13, 19, dkw[0])
    c.hline(3, 12, 20, dkw[1])

    # Turned central oak pedestal column (x=6..9, y=21..26)
    c.rect(6, 21, 9, 26, wod[3])
    c.vline(6, 21, 26, dkw[1])
    c.vline(7, 21, 26, ced[4])
    c.vline(9, 21, 26, dkw[0])
    c.hline(5, 10, 23, wod[4])      # turned baluster ring
    c.px(5, 23, ced[5])
    c.px(10, 23, dkw[1])

    # Three splayed tripod cabriole oak legs (y=26..30)
    # Left leg
    c.px(5, 26, ced[4])
    c.px(4, 27, ced[4])
    c.px(5, 27, wod[2])
    c.px(3, 28, ced[4])
    c.px(4, 28, dkw[1])
    c.px(3, 29, dkw[1])
    # Center-front leg
    c.vline(7, 27, 30, ced[4])
    c.vline(8, 27, 30, dkw[1])
    # Right leg
    c.px(10, 26, wod[2])
    c.px(10, 27, wod[3])
    c.px(11, 27, dkw[1])
    c.px(11, 28, wod[2])
    c.px(12, 28, dkw[0])
    c.px(12, 29, dkw[0])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-drm-vanity (2x3 = 32x48, Class A)
# Vintage oak washstand with porcelain pitcher, basin, and oval gilded mirror.
# ---------------------------------------------------------------------------
def make_drm_vanity() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    pnk = R["pink"]
    tea = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 29, 46, asp[0])
    c.hline(6, 28, 47, asp[1])
    c.vline(29, 36, 45, asp[0])

    # Carved oak side mirror uprights (x=5..6 and x=25..26, y=10..21)
    for ux, hi in ((5, ced[4]), (25, wod[3])):
        c.vline(ux, 11, 21, dkw[1])
        c.vline(ux + 1, 11, 21, hi)
        c.px(ux, 10, yel[4])        # brass finial tip
    c.px(4, 12, yel[5])             # left brass swivel pin
    c.px(27, 12, ora[3])            # right brass swivel pin

    # Ornate Oval Gilded Mirror (cx=15.5, cy=11.0, rx=7.5, ry=8.5, y=2..19)
    # Baroque gold crown crest at y=1..3
    c.hline(14, 17, 1, ora[3])
    c.hline(13, 18, 2, yel[5])
    for y in range(2, 20):
        for x in range(7, 25):
            dx = (x - 15.5) / 7.5
            dy = (y - 11.0) / 8.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.74:
                    # Gilded frame bevel shaded top-left to bottom-right
                    if dx + dy < -0.3:
                        c.px(x, y, yel[5])
                    elif dx + dy < 0.35:
                        c.px(x, y, yel[3])
                    else:
                        c.px(x, y, ora[2] if d2 < 0.9 else yel[0])
                else:
                    # Shimmering angled mirror glass reflection
                    diag = (x - 15.5) + (y - 11.0)
                    if -2.2 <= diag <= -0.8:
                        c.px(x, y, whi[6])
                    elif -0.8 < diag <= 1.0:
                        c.px(x, y, gls[6])
                    elif 2.5 <= diag <= 3.6:
                        c.px(x, y, gls[5])
                    elif dy < 0:
                        c.px(x, y, gls[4])
                    else:
                        c.px(x, y, gls[3])

    # Low oak splashback & 3/4 Marble-Topped Washstand Deck (x=2..29, y=20..30)
    c.rect(4, 20, 27, 21, wod[3])
    c.hline(5, 26, 20, ced[5])
    c.rect(2, 22, 29, 30, wod[3])
    c.vline(2, 22, 30, dkw[1])
    c.vline(29, 22, 30, dkw[0])
    c.hline(3, 28, 22, ced[4])
    # Inset pale Carrara marble wash-slab (x=4..27, y=23..28)
    c.rect(4, 23, 27, 28, whi[5])
    c.hline(4, 22, 23, whi[6])
    c.hline(4, 27, 28, cwh[3])
    for vx, vy in [(7, 24), (8, 25), (21, 24), (22, 25)]:
        c.px(vx, vy, cwh[3])        # subtle marble vein
    c.hline(3, 28, 29, ced[5])      # front oak tabletop lip
    c.hline(3, 28, 30, dkw[0])

    # Small porcelain soap dish with rose soap on left (x=5..8, y=25..27)
    c.rect(5, 26, 8, 27, cwh[3])
    c.hline(6, 7, 25, pnk[4])
    c.px(6, 25, pnk[5])

    # Teal glass perfume/lotion bottle with gold stopper on right (x=23..25, y=23..27)
    c.rect(23, 24, 25, 27, tea[3])
    c.px(23, 25, tea[5])
    c.px(24, 23, yel[5])

    # Glazed White-and-Cobalt Porcelain Basin & Water Pitcher in center (x=9..21, y=17..28)
    # Flared porcelain washbasin (x=9..21, y=24..28)
    c.hline(9, 21, 25, whi[6])
    c.hline(10, 20, 24, cwh[4])
    c.hline(10, 20, 26, blu[3])     # cobalt blue floral rim stripe
    for bx in range(11, 20, 2):
        c.px(bx, 26, whi[5])
    c.hline(11, 19, 27, cwh[4])
    c.hline(12, 18, 28, cwh[2])

    # Tall curved porcelain ewer pitcher standing inside basin (x=12..19, y=17..26)
    c.hline(12, 16, 17, whi[6])     # flared pouring spout on left
    c.px(11, 17, whi[5])
    c.rect(13, 18, 17, 20, whi[5])  # narrow neck
    c.rect(12, 21, 18, 25, whi[5])  # bulbous porcelain belly
    c.vline(12, 21, 25, whi[6])     # sunlit left glaze
    c.vline(18, 21, 25, cwh[2])     # shaded right glaze
    # Delicate curved porcelain handle on right (x=19..20, y=18..23)
    c.px(18, 18, whi[5])
    c.vline(19, 19, 22, cwh[3])
    c.px(18, 23, cwh[2])
    # Cobalt-blue floral motif painted on pitcher belly
    c.px(15, 22, blu[4])
    c.px(14, 23, blu[3])
    c.px(16, 23, blu[3])

    # Washstand Cabinet Body: Frieze Drawer + Double Oak Doors (x=3..28, y=31..42)
    c.rect(3, 31, 28, 42, wod[3])
    c.vline(3, 31, 42, dkw[1])
    c.vline(28, 31, 42, dkw[0])

    # Upper frieze drawer (y=31..34)
    c.rect(5, 31, 26, 33, wod[2])
    c.hline(5, 25, 31, ced[4])
    c.hline(4, 27, 34, dkw[1])
    c.px(10, 32, yel[5])
    c.px(21, 32, yel[4])

    # Double cabinet doors below (y=35..41)
    c.vline(15, 35, 41, dkw[0])
    c.vline(16, 35, 41, ced[4])
    for dx0, dx1, hi in ((6, 14, ced[4]), (17, 25, wod[3])):
        c.rect(dx0, 36, dx1, 40, wod[2])
        c.hline(dx0, dx1, 40, hi)
        c.vline(dx0, 36, 40, dkw[1])
    c.px(13, 38, yel[4])
    c.px(18, 38, ora[3])
    c.hline(3, 28, 42, dkw[0])

    # Folded white linen hand towel draped over left brass side-front bar (x=2..6, y=32..40)
    c.px(2, 32, yel[5])             # brass towel holder knob
    c.rect(2, 33, 6, 40, whi[5])
    c.vline(2, 33, 39, whi[6])
    c.vline(6, 33, 40, cwh[2])
    c.hline(2, 6, 38, blu[3])       # woven blue stripe near hem
    c.hline(2, 6, 40, cwh[3])

    # Turned oak legs & arched lower apron (y=43..45)
    for lx0, hi in ((4, ced[4]), (25, wod[3])):
        c.rect(lx0, 43, lx0 + 2, 45, wod[2])
        c.vline(lx0, 43, 45, dkw[1])
        c.vline(lx0 + 1, 43, 45, hi)
        c.vline(lx0 + 2, 43, 45, dkw[0])
    c.hline(7, 24, 43, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-drm-woodstove (2x2 = 32x32, Class A)
# Black cast-iron potbelly stove glowing warm orange inside beside a small log bucket.
# ---------------------------------------------------------------------------
def make_drm_woodstove() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    flg = R["flagstone"]
    pav = R["pavement"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    bri = R["brick"]
    cre = R["cream"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow under slate hearth pad
    c.rect(3, 29, 30, 30, asp[0])
    c.hline(5, 29, 31, asp[1])

    # 3/4 Dark Slate Fire-Hearth Pad (x=2..29, y=21..29)
    c.hline(4, 27, 21, pav[1])
    c.rect(2, 22, 29, 28, pav[2])
    c.vline(2, 22, 28, pav[0])
    c.vline(29, 22, 28, pav[0])
    c.hline(3, 28, 22, pav[3])
    c.hline(3, 28, 28, flg[1])
    c.hline(3, 28, 29, pav[0])
    # Slate tile joints & warm orange firelight bounce in front of stove door
    c.vline(16, 22, 28, pav[1])
    c.rect(8, 24, 14, 26, bri[3])
    c.hline(9, 13, 25, ora[2])

    # Cast-Iron Flue Stovepipe rising at top-left-center (x=9..13, y=1..7)
    c.hline(10, 12, 1, kur[2])
    c.hline(9, 13, 2, kur[0])       # 3/4 oval pipe opening
    c.px(10, 2, stl[3])
    for py in range(3, 8):
        c.px(9, py, kur[0])
        c.px(10, py, stl[3])        # sunlit cast-iron pipe highlight
        c.px(11, py, kur[3])
        c.px(12, py, kur[1])
        c.px(13, py, kur[0])

    # 3/4 Cast-Iron Potbelly Stove Cooking Top Lid (x=5..17, y=6..11)
    c.ellipse(11.0, 8.5, 6.2, 2.6, kur[0])
    c.ellipse(11.0, 8.5, 5.3, 2.0, kur[3])
    c.hline(7, 13, 7, stl[4])       # sunlit top-left iron rim
    c.hline(8, 14, 9, kur[2])       # recessed burner lid groove
    c.px(14, 8, yel[4])             # small brass lid lifter finial

    # Bulbous Cast-Iron Potbelly Body (x=4..18, y=11..23) — zero #000000!
    belly_rows = [
        (11, 6, 16),
        (12, 5, 17),
        (13, 4, 18),
        (14, 4, 18),
        (15, 3, 19),
        (16, 3, 19),
        (17, 3, 19),
        (18, 3, 19),
        (19, 4, 18),
        (20, 4, 18),
        (21, 5, 17),
        (22, 6, 16),
    ]
    for y, x0, x1 in belly_rows:
        c.hline(x0, x1, y, kur[2])
        c.px(x0, y, kur[0])
        c.px(x0 + 1, y, kur[4] if y in (12, 21) else kur[3])
        if x0 + 2 < x1:
            c.px(x0 + 2, y, stl[4] if 13 <= y <= 18 else kur[3])
        c.px(x1 - 1, y, kur[1])
        c.px(x1, y, kur[0])

    # Cast-iron collar moldings at y=12 and y=21
    c.hline(6, 15, 12, stl[3])
    c.hline(6, 15, 21, ora[2])      # warm firelight rim on lower iron ash-lip!

    # Arched Firebox Grate Window Glowing Warm Orange-Gold Inside (x=7..15, y=14..19)
    c.rect(7, 14, 15, 19, kur[0])
    c.hline(8, 14, 14, red[2])
    c.rect(8, 15, 14, 19, red[3])
    c.rect(8, 16, 14, 19, ora[4])
    c.rect(9, 17, 13, 19, yel[4])
    c.hline(10, 12, 18, yel[5])     # white-hot glowing heart of fire
    c.px(11, 17, cre[5])
    # Vertical dark cast-iron grate teeth across the glowing fire (x=10 and x=12)
    c.vline(10, 15, 19, kur[0])
    c.vline(12, 15, 19, kur[0])
    # Iron firebox door latch on right
    c.px(16, 16, stl[4])
    c.px(16, 17, kur[1])

    # Four curved cast-iron cabriole legs resting on slate pad (y=22..26)
    for lx, hi in ((5, stl[3]), (8, kur[3]), (14, kur[2]), (17, kur[2])):
        c.vline(lx, 22, 26, kur[0])
        c.px(lx, 23, hi)
        c.px(lx, 26, kur[1])

    # Small Copper-Banded Log Bucket packed with Split Firewood on right (x=20..28, y=13..27)
    # 3 split birch/oak logs poking up out of bucket at lively angles (y=13..18)
    # Log 1 (left-leaning, x=21..23, y=14..18)
    c.rect(21, 15, 23, 18, wod[3])
    c.hline(21, 22, 14, cre[5])     # bright cut end-grain
    c.px(23, 14, ced[4])
    # Log 2 (tall center log, x=23..25, y=13..18)
    c.rect(23, 14, 25, 18, dkw[3])
    c.hline(23, 25, 13, ced[5])     # cut wood top
    c.px(24, 13, cre[5])
    # Log 3 (right-leaning split log showing pale heartwood, x=25..28, y=15..18)
    c.rect(25, 16, 27, 18, ced[5])
    c.px(27, 15, cre[4])
    c.vline(28, 16, 18, wod[2])

    # Cylindrical iron & stave bucket body (x=20..28, y=18..27)
    c.hline(21, 27, 18, kur[0])
    c.rect(20, 19, 28, 26, kur[2])
    c.vline(20, 19, 26, kur[0])
    c.vline(21, 19, 26, kur[3])
    c.vline(22, 19, 26, stl[3])     # sunlit left metallic highlight
    c.vline(27, 19, 26, kur[1])
    c.vline(28, 19, 26, kur[0])
    c.hline(21, 27, 27, kur[0])
    # Two gleaming copper/brass hoops around bucket (y=20 and y=25)
    for hy in (20, 25):
        c.hline(21, 27, hy, ora[3])
        c.hline(21, 24, hy, yel[4])
        c.px(27, hy, ora[2])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-drm-bedside-rg (2x2 = 32x32, Class C, decal=True)
# Walkable woven circular wool rug in burgundy and cream stripes.
# ---------------------------------------------------------------------------
def make_drm_bedside_rg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mpl = R["maple"]
    aka = R["aka"]
    cre = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]

    cx, cy = 15.5, 15.5
    rx, ry = 13.5, 11.2

    for y in range(4, 28):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if d > 1.0:
                continue

            # Subtle directional room warmth (top-left slightly brighter, low-contrast walkable)
            lit = (dx + dy) < 0.15
            knit = (x + y) % 2 == 0

            if d > 0.91:
                # Soft braided burgundy wool selvedge edge (never pure black!)
                col = mpl[1] if lit else mpl[0]
            elif d > 0.77:
                # Outer braided burgundy wool border ring
                if knit:
                    col = mpl[3] if lit else mpl[2]
                else:
                    col = aka[3] if lit else mpl[1]
            elif d > 0.69:
                # Antique gold & cream woven inner trim ring
                col = yel[3] if knit else (cre[4] if lit else cre[3])
            else:
                # Interior woven horizontal burgundy & cream wool stripes
                band = (y - 6) % 6
                if band in (0, 1, 2):
                    # Rich burgundy wool stripe
                    if band == 1 and knit:
                        col = aka[4] if lit else aka[3]
                    else:
                        col = mpl[3] if (lit and knit) else (mpl[2] if lit else mpl[1])
                elif band == 3:
                    # Fine ochre-cream transition stitch row
                    col = cre[4] if knit else yel[3]
                else:
                    # Warm cream wool stripe
                    if knit:
                        col = cre[5] if lit else cre[4]
                    else:
                        col = kin[4] if lit else cre[3]

            c.px(x, y, col)

    # Delicate woven cream wool fringe tassels on left & right ends (x=1 and x=30)
    for fy in range(12, 20, 2):
        c.px(1, fy, cre[4])
        c.px(1, fy + 1, kin[2])
        c.px(30, fy, cre[3])
        c.px(30, fy + 1, kin[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-drm-grn-bed", 2, 3, "Class A", make_drm_grn_bed),
    ("wz-w01-drm-blu-bed", 2, 3, "Class A", make_drm_blu_bed),
    ("wz-w01-drm-ylw-bed", 2, 3, "Class A", make_drm_ylw_bed),
    ("wz-w01-drm-trunk", 2, 2, "Class A", make_drm_trunk),
    ("wz-w01-drm-wardrobe", 2, 3, "Class A", make_drm_wardrobe),
    ("wz-w01-drm-study-dk", 2, 2, "Class A", make_drm_study_dk),
    ("wz-w01-drm-owl-cage", 1, 2, "Class A", make_drm_owl_cage),
    ("wz-w01-drm-vanity", 2, 3, "Class A", make_drm_vanity),
    ("wz-w01-drm-woodstove", 2, 2, "Class A", make_drm_woodstove),
    ("wz-w01-drm-bedside-rg", 2, 2, "Class C (decal)", make_drm_bedside_rg),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> dict[str, int]:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    av = sum(1 for a in buf[:, :, 3].ravel().tolist() if a not in (0, 255))
    assert alphas.issubset({0, 255}) and av == 0, f"{name}: non-binary alpha {alphas}"

    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"

    pv = 0
    pure_black = 0
    for r, g, b in opaque:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += 1
        if rgb not in allowed_rgbs:
            pv += 1
    assert pure_black == 0, f"{name}: {pure_black} pure #000000 pixels!"
    assert pv == 0, f"{name}: {pv} off-palette pixels!"
    return {
        "opaque_px": int(len(opaque)),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 260, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b07 Dormitory Beds, Trunk, Owl Cage & Desk (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 37, 49, 255),
            outline=(58, 66, 84, 255),
        )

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
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 94, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 50, 64, 255),
            outline=(88, 98, 122, 255),
        )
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
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        stats = verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"Generated {out_path.name:26s} | {canvas.w:2d}x{canvas.h:2d}px | "
            f"opaque={stats['opaque_px']:4d} | pv={stats['pv']} av={stats['av']} pure_black={stats['pure_black']}"
        )

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} ({len(generated)} pieces verified)")


if __name__ == "__main__":
    main()
