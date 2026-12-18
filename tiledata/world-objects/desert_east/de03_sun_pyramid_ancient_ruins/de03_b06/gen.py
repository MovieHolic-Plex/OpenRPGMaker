#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b06.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b06
Title: 사막 고고학 탐사 캠프·발굴 천막·측량기·유물 상자 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm sunlit top-left light)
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. de-w03-arc-tnt (4x3 = 64x48, Class A)
# Sun-bleached khaki canvas expedition field tent guyed with ropes beside wooden crates.
# ---------------------------------------------------------------------------
def make_arc_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["straw"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    so = R["soil"]

    # Ground sand drift & cast shadow under tent & crates
    c.ellipse(31, 41, 26, 4, so[2])
    c.ellipse(18, 41, 13, 3, ch[5])
    c.ellipse(46, 42, 13, 3, ch[4])

    # Tent back/side wall (lower shaded wall elevation y=22..39)
    c.rect(11, 23, 46, 39, cr[2])
    c.rect(12, 24, 31, 38, cr[3])
    c.rect(32, 24, 45, 38, cr[1])
    # Horizontal canvas seam & sand dust skirt at bottom
    c.hline(11, 46, 37, st[2])
    c.hline(11, 46, 38, ch[4])
    c.hline(12, 30, 39, ch[5])

    # 3/4 Ridge roof: visible broad sunlit top-front slope + left gable triangle
    # Ridge runs from x=16,y=7 to x=44,y=7; front eaves from x=9,y=23 to x=49,y=23
    c.poly([(16, 7), (44, 7), (49, 23), (9, 23)], cr[4])
    # Top sunlit left-upper plane highlight
    c.poly([(16, 7), (43, 7), (46, 15), (12, 15)], cr[5])
    c.hline(17, 42, 8, cr[6])
    c.hline(15, 40, 10, cr[6])
    # Canvas panel seams & subtle sag folds along roof slope
    for sx_top, sx_bot in ((22, 17), (30, 29), (38, 41)):
        c.line(sx_top, 8, sx_bot, 22, cr[3])
        c.line(sx_top + 1, 9, sx_bot + 1, 22, cr[5])
    # Scalloped canvas eaves valance (y=22..24)
    c.hline(9, 49, 22, cr[3])
    for vx in range(10, 49, 4):
        c.hline(vx, min(48, vx + 2), 23, cr[4])
        c.px(vx + 3, 23, cr[1])
    # Rolled-up canvas side window flap with dark mesh screen on right roof/wall
    c.rect(35, 26, 43, 32, R["kuro"][1])
    c.hline(35, 43, 25, st[4])
    c.hline(35, 43, 26, st[3])
    for wx in range(36, 43, 2):
        c.vline(wx, 27, 31, R["kuro"][3])

    # Front A-frame doorway opening (x=17..31, y=15..39)
    c.poly([(24, 13), (31, 24), (31, 39), (17, 39), (17, 24)], R["darkwood"][1])
    # Interior storytelling: warm expedition lantern glow + cot edge + map scroll inside!
    c.rect(19, 33, 27, 37, cd[3])
    c.hline(19, 27, 33, cr[4])  # cot blanket
    c.rect(25, 22, 27, 25, or_[4])
    c.px(26, 23, yl[5])  # glowing lantern inside tent
    c.ellipse(25, 29, 4, 2, or_[1])
    # Tied-back khaki door flaps on left & right of entrance
    c.poly([(24, 12), (17, 23), (14, 38), (18, 39), (20, 25)], cr[4])
    c.poly([(24, 12), (31, 23), (34, 38), (30, 39), (28, 25)], cr[2])
    c.hline(15, 19, 29, rd[3])  # red tie cord left
    c.hline(29, 33, 29, rd[2])  # red tie cord right

    # Wooden ridge pole jutting out & front pole upright
    c.rect(14, 6, 17, 8, wd[4])
    c.rect(43, 6, 46, 8, wd[3])
    c.vline(24, 9, 15, wd[5])
    c.px(24, 8, yl[4])  # brass pole finial

    # Guy ropes anchored to wooden desert stakes on left (x=3..10) and right (x=48..59)
    c.line(15, 8, 4, 35, st[4])
    c.line(9, 22, 3, 39, st[3])
    c.vline(3, 37, 41, wd[4])
    c.vline(4, 34, 37, wd[4])
    c.line(45, 8, 58, 33, st[3])
    c.line(49, 22, 59, 38, st[2])
    c.vline(58, 32, 36, wd[3])
    c.vline(59, 37, 41, wd[3])

    # Stacked wooden expedition crates beside tent right front (x=41..55, y=29..43)
    # Bottom larger crate (3/4 top + front + right side)
    c.poly([(41, 33), (53, 33), (55, 35), (43, 35)], cd[5])  # top plane
    c.rect(41, 35, 52, 42, cd[3])  # front face
    c.poly([(53, 35), (55, 33), (55, 40), (53, 42)], cd[1])  # shaded side
    c.frame(41, 35, 52, 42, wd[2])
    c.line(42, 36, 51, 41, wd[3])
    # Red expedition stencil mark & rolled map resting on crate
    c.hline(44, 48, 38, rd[3])
    c.rect(43, 31, 50, 33, cr[5])
    c.vline(46, 31, 33, rd[3])

    c.outline_silhouette(ink)
    # Post-outline warm glints
    c.px(24, 8, yl[5])
    c.px(26, 23, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-arc-tbl (3x2 = 48x32, Class B)
# Folding wooden archaeology table spread with broken pottery, brushes, calipers, and notes.
# ---------------------------------------------------------------------------
def make_arc_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    bk = R["brick"]
    tl = R["teal"]
    yl = R["yellow"]
    gl = R["glass"]
    so = R["soil"]

    # Ground shadow under table legs
    c.ellipse(24, 27, 19, 3, so[1])

    # Folding X-frame wooden legs under left and right ends (y=18..28)
    c.line(8, 18, 15, 27, wd[2])
    c.line(15, 18, 8, 27, wd[4])
    c.line(32, 18, 39, 27, wd[2])
    c.line(39, 18, 32, 27, wd[4])
    # Cross stretcher bar
    c.hline(12, 35, 23, wd[2])

    # 3/4 Tabletop: broad sunlit top plane (y=6..16) + front plank apron (y=17..19)
    c.poly([(6, 6), (41, 6), (43, 16), (4, 16)], cd[4])
    c.hline(6, 41, 6, cd[6])
    # Horizontal plank grooves across top plane
    c.hline(6, 41, 9, cd[3])
    c.hline(5, 42, 13, cd[3])
    c.hline(5, 42, 10, cd[5])
    # Front thickness & metal corner brackets
    c.rect(4, 17, 43, 19, fw[2])
    c.hline(4, 43, 17, fw[4])
    c.rect(4, 17, 6, 19, R["kuro"][3])
    c.rect(41, 17, 43, 19, R["kuro"][3])

    # Props on tabletop:
    # 1) Khaki cloth mat on left with broken terracotta & turquoise-banded amphora sherds
    c.rect(8, 8, 19, 15, cr[3])
    c.poly([(10, 9), (15, 8), (16, 12), (11, 13)], bk[4])
    c.hline(11, 15, 10, tl[3])  # painted turquoise band on pottery sherd
    c.px(12, 9, bk[6])
    c.poly([(15, 12), (18, 11), (18, 14), (14, 14)], bk[3])
    c.px(16, 12, bk[5])

    # 2) Open white field notebook / excavation map in center-right (x=21..31, y=8..14)
    c.rect(21, 8, 25, 14, R["white"][5])
    c.rect(26, 8, 30, 14, cr[6])
    c.vline(26, 8, 14, cr[2])  # spine
    c.hline(22, 24, 10, R["ink"][2])
    c.hline(22, 24, 12, R["ink"][2])
    c.rect(27, 9, 29, 11, tl[3])  # sketched glyph diagram
    c.hline(27, 29, 13, R["red"][3])

    # 3) Fine camel-hair dusting brush & small trowel (x=33..39, y=7..11)
    c.line(33, 8, 37, 8, fw[4])
    c.rect(38, 7, 40, 9, cr[5])  # bristles
    # Brass vernier calipers & magnifying loupe (x=33..40, y=12..15)
    c.line(33, 13, 37, 13, yl[3])
    c.px(33, 14, yl[4])
    c.px(36, 14, yl[4])
    c.ellipse(39, 13, 2, 1.5, gl[5])
    c.px(37, 15, wd[3])  # loupe handle

    c.outline_silhouette(ink)
    # Bright lens & brass glints after outline
    c.px(39, 13, gl[6])
    c.px(34, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-arc-crt (3x2 = 48x32, Class B)
# Stamped expedition shipping crates stuffed with straw and a peeking golden artifact.
# ---------------------------------------------------------------------------
def make_arc_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    so = R["soil"]

    c.ellipse(24, 27, 20, 3, so[1])

    # Back-right tall sealed crate (x=25..42, y=6..24)
    c.poly([(25, 9), (40, 9), (42, 6), (28, 6)], cd[5])  # top plane
    c.rect(25, 10, 39, 24, cd[3])  # front slats
    c.poly([(40, 9), (42, 6), (42, 21), (40, 24)], cd[1])  # right side
    c.frame(25, 10, 39, 24, wd[3])
    c.hline(26, 38, 15, wd[2])
    c.hline(26, 38, 19, wd[2])
    c.line(26, 11, 38, 23, wd[4])
    # Red fragile / expedition stamp
    c.rect(29, 12, 33, 14, rd[3])
    c.px(31, 13, cr := R["cream"][5])

    # Left main open artifact crate overflowing with straw & golden Horus/scarab relic (x=5..26, y=8..26)
    # Crate interior hollow
    c.poly([(6, 12), (24, 12), (26, 9), (8, 9)], wd[1])
    # Packing straw bed spilling over rim
    c.ellipse(15, 11, 8, 3, st[4])
    for sx, sy in ((8, 11), (11, 13), (18, 13), (22, 12), (13, 9), (19, 10)):
        c.hline(sx, sx + 2, sy, st[5])
    # Peeking golden & lapis pharaoh falcon/chalice idol inside straw!
    c.ellipse(15, 9, 4, 4, yl[3])
    c.ellipse(14, 8, 2.5, 2.5, yl[4])
    c.hline(13, 17, 10, bl[3])  # lapis collar
    c.px(15, 10, tl[4])         # turquoise gem
    c.px(14, 7, yl[5])          # bright gold crown glint

    # Front elevation of open crate (y=13..26)
    c.rect(6, 13, 23, 26, cd[4])
    c.poly([(24, 13), (26, 10), (26, 23), (24, 26)], cd[2])
    c.frame(6, 13, 23, 26, wd[3])
    c.hline(7, 22, 17, wd[3])
    c.hline(7, 22, 21, wd[3])
    c.vline(7, 13, 26, cd[5])
    # Straw wisps hanging over front lip
    c.px(10, 13, st[5])
    c.px(11, 14, st[4])
    c.px(19, 13, st[5])

    # Small pried-off crate lid & crowbar leaning against front-right (x=28..41, y=19..27)
    c.poly([(29, 22), (40, 22), (42, 26), (31, 26)], fw[4])
    c.hline(31, 42, 27, fw[2])
    c.line(27, 26, 33, 18, R["steel"][3])  # iron prybar
    c.px(34, 18, R["steel"][5])

    c.outline_silhouette(ink)
    c.px(14, 7, yl[5])
    c.px(15, 10, tl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-arc-srv (2x3 = 32x48, Class A)
# Brass optical transit theodolite mounted on wooden survey tripod over desert sand.
# ---------------------------------------------------------------------------
def make_arc_srv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    yl = R["yellow"]
    gl = R["glass"]
    rd = R["red"]
    st = R["stone"]
    so = R["soil"]

    # Small desert benchmark stone & shadow at base
    c.ellipse(16, 43, 10, 3, so[1])
    c.rect(14, 41, 18, 43, st[4])
    c.px(16, 42, rd[3])  # survey benchmark dot

    # Plumb bob line & brass cone hanging from tripod center
    c.vline(16, 23, 37, R["cream"][4])
    c.vline(16, 37, 39, yl[3])
    c.px(15, 37, yl[4])

    # Three splayed wooden survey tripod legs (back leg + left & right front legs)
    c.line(16, 22, 16, 40, wd[2])  # rear center leg
    c.line(14, 22, 5, 43, fw[4])
    c.line(15, 22, 6, 43, cd[5])
    c.line(18, 22, 26, 43, fw[3])
    c.line(17, 22, 25, 43, wd[3])
    # Brass leg clamps & steel spike tips
    c.px(5, 44, R["steel"][4])
    c.px(26, 44, R["steel"][4])
    c.px(9, 34, yl[4])
    c.px(22, 34, yl[3])

    # Brass tribrach leveling head & compass baseplate (y=18..22)
    c.rect(11, 20, 21, 22, yl[2])
    c.hline(12, 20, 19, yl[4])
    c.px(12, 21, yl[5])
    c.px(20, 21, yl[5])  # leveling thumbscrews

    # Theodolite U-standards & vertical degree circle (y=9..18)
    c.vline(13, 11, 18, yl[3])
    c.vline(19, 11, 18, yl[2])
    c.hline(13, 19, 18, yl[4])
    # Vertical brass vernier ring
    c.ellipse(18, 13, 3, 3, yl[3])
    c.px(18, 13, yl[1])

    # Brass optical telescope barrel aimed slightly up-left (x=8..24, y=8..13)
    c.thick_line(9, 10, 23, 12, 1, yl[3])
    c.hline(10, 22, 9, yl[4])
    c.hline(11, 18, 9, yl[5])
    # Front objective hood & bright cyan optical glass lens on left (x=8..9, y=9..11)
    c.vline(8, 9, 11, gl[4])
    c.px(8, 10, gl[6])
    # Eyepiece on right
    c.rect(23, 11, 24, 12, R["kuro"][2])

    c.outline_silhouette(ink)
    c.px(8, 10, gl[6])
    c.px(14, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-arc-sft (2x2 = 32x32, Class B)
# A-frame wire-mesh archaeological sand sifting screen beside shovel and trowels.
# ---------------------------------------------------------------------------
def make_arc_sft() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    sl = R["steel"]
    so = R["soil"]

    # Mound of freshly sifted fine golden sand underneath screen (x=6..24, y=20..28)
    c.ellipse(15, 25, 10, 4, ch[5])
    c.ellipse(15, 24, 8, 3, cr[4])
    c.ellipse(14, 23, 5, 2, cr[5])

    # Rear prop legs holding sifter at 45-degree angle
    c.line(9, 8, 5, 24, wd[3])
    c.line(23, 8, 25, 23, wd[2])

    # Tilted rectangular wooden sifter box frame (3/4 top-front view, x=6..23, y=6..25)
    c.poly([(8, 6), (23, 6), (21, 24), (6, 24)], cd[4])
    # Inner wire-mesh area (x=9..20, y=8..21)
    c.poly([(10, 8), (21, 8), (19, 21), (8, 21)], sl[2])
    # Checkerboard wire mesh crosshatch
    for my in range(8, 22):
        for mx in range(8, 22):
            if c.buf[my, mx, 3] == 255 and tuple(c.buf[my, mx]) in (sl[2],):
                if (mx + my) % 2 == 0:
                    c.px(mx, my, sl[4])
                elif mx % 3 == 0:
                    c.px(mx, my, ch[4])  # sand grains on screen
    # Discovered tiny treasures caught on mesh: gold coin & turquoise bead!
    c.rect(13, 13, 14, 14, yl[4])
    c.rect(16, 16, 17, 17, tl[4])
    # Wooden frame top bevel highlights & handles
    c.hline(8, 23, 6, cd[6])
    c.hline(6, 21, 24, wd[3])
    c.rect(4, 14, 6, 16, wd[4])
    c.rect(22, 14, 24, 16, wd[3])

    # Shovel leaning on right side (x=24..28, y=7..27)
    c.line(26, 8, 25, 21, cd[5])
    c.hline(25, 27, 7, wd[4])  # D-handle
    c.poly([(23, 21), (28, 21), (27, 27), (24, 27)], sl[3])
    c.vline(24, 22, 26, sl[5])

    # Small hand trowel on sand mound front-left
    c.hline(7, 9, 27, wd[4])
    c.poly([(10, 26), (13, 27), (10, 28)], sl[5])

    c.outline_silhouette(ink)
    c.px(13, 13, yl[5])
    c.px(16, 16, tl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-arc-cam (2x3 = 32x48, Class A)
# Vintage brass-lens bellows field camera perched atop wooden tripod with dark cloth.
# ---------------------------------------------------------------------------
def make_arc_cam() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    kr = R["kuro"]
    nv = R["navy"]
    yl = R["yellow"]
    gl = R["glass"]
    rd = R["red"]
    so = R["soil"]

    c.ellipse(16, 44, 10, 2.5, so[1])

    # Wooden tripod legs (y=23..44)
    c.line(16, 24, 16, 42, wd[2])
    c.line(14, 23, 6, 44, fw[4])
    c.line(15, 23, 7, 44, cd[5])
    c.line(18, 23, 25, 44, fw[3])
    c.line(17, 23, 24, 44, wd[3])
    c.px(6, 44, yl[3])
    c.px(25, 44, yl[3])

    # Mahogany camera baseboard & brass rail (y=20..22)
    c.rect(8, 20, 23, 22, fw[2])
    c.hline(8, 23, 20, fw[4])
    c.px(10, 21, yl[4])

    # Dark focusing cloth draped over back-right of camera (x=17..26, y=10..27)
    c.poly([(17, 10), (24, 11), (26, 22), (24, 27), (20, 25), (18, 19)], nv[1])
    c.line(19, 11, 24, 24, nv[2])
    c.line(22, 12, 25, 22, nv[0])
    c.vline(20, 22, 25, rd[2])  # crimson cloth inner hem peek

    # Rear mahogany plate standard (x=17..20, y=10..20)
    c.rect(17, 10, 20, 20, fw[3])
    c.hline(17, 20, 10, fw[5])

    # Pleated accordion bellows (x=11..17, y=11..19)
    c.rect(11, 11, 17, 19, kr[2])
    for bx in range(12, 17, 2):
        c.vline(bx, 11, 19, kr[4])
        c.vline(bx + 1, 12, 18, kr[1])
    c.hline(11, 17, 11, kr[5])

    # Front mahogany lens standard & brass lens barrel facing left-front (x=7..11, y=11..19)
    c.rect(10, 11, 11, 19, fw[4])
    c.px(10, 11, yl[4])
    # Brass lens cylinder & cyan optical glass
    c.rect(7, 13, 10, 17, yl[3])
    c.hline(7, 10, 13, yl[5])
    c.rect(6, 14, 7, 16, gl[4])
    c.px(6, 14, gl[6])

    c.outline_silhouette(ink)
    c.px(6, 14, gl[6])
    c.px(8, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-arc-trp (3x4 = 48x64, Class A)
# Tall lashed cedar tripod hoist suspending a rope-netted stone tablet out of sand.
# ---------------------------------------------------------------------------
def make_arc_trp() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["straw"]
    cr = R["cream"]
    ch = R["cha"]
    tl = R["teal"]
    yl = R["yellow"]
    sl = R["steel"]
    so = R["soil"]

    # Excavated sand pit rim at base (y=48..59)
    c.ellipse(24, 54, 17, 6, ch[4])
    c.ellipse(24, 54, 13, 4, so[2])
    c.ellipse(24, 55, 10, 3, so[0])

    # Rear center tripod pole (drawn behind suspended tablet)
    c.thick_line(24, 7, 24, 49, 1, wd[2])

    # Pulley block & taut vertical hoist rope (x=24, y=10..26)
    c.rect(22, 11, 26, 15, sl[3])
    c.px(24, 13, yl[4])  # brass pulley wheel
    c.vline(24, 15, 26, st[4])
    c.line(25, 13, 35, 53, st[3])  # haul line tied off to right leg

    # Suspended carved sandstone hieroglyph tablet wrapped in rope net (x=17..31, y=26..45)
    c.chamfer_rect(17, 26, 31, 45, 2, cr[3])
    c.chamfer_rect(18, 26, 29, 43, 2, cr[4])
    c.hline(19, 29, 26, cr[6])  # top 3/4 slab thickness highlight
    c.hline(19, 29, 27, cr[5])
    # Carved turquoise & gold solar hieroglyphs on tablet face
    c.ellipse(24, 32, 2.5, 2.5, yl[4])
    c.hline(20, 28, 36, tl[3])
    c.hline(21, 27, 39, wd[3])
    c.px(22, 41, tl[4])
    c.px(26, 41, yl[4])
    # Crisscrossed hemp rope cradle around tablet
    c.hline(17, 31, 30, st[4])
    c.hline(17, 31, 41, st[3])
    c.vline(20, 26, 45, st[4])
    c.vline(28, 26, 45, st[3])
    c.line(20, 26, 24, 23, st[4])
    c.line(28, 26, 24, 23, st[3])

    # Front left and right tall cedar tripod poles (splayed wide to y=58)
    c.thick_line(23, 5, 6, 58, 1, cd[4])
    c.line(22, 5, 5, 58, cd[6])
    c.thick_line(25, 5, 41, 58, 1, fw[3])
    c.line(25, 5, 40, 58, cd[4])

    # Heavy hemp rope lashing collar at apex (y=6..11)
    c.rect(21, 7, 27, 10, st[4])
    c.hline(21, 27, 7, st[5])
    c.hline(21, 27, 9, st[2])
    # Tie-off cleat on right pole
    c.rect(34, 49, 37, 51, st[4])

    c.outline_silhouette(ink)
    c.px(24, 32, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-arc-grd (3x2 = 48x32, Class B, decal=True)
# Four small wooden stakes strung with taut white archaeological grid cord over gravel.
# ---------------------------------------------------------------------------
def make_arc_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32, ground decal!
    er = R["earth"]
    so = R["soil"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]
    wd = R["wood"]
    cd = R["cedar"]
    bk = R["brick"]
    tl = R["teal"]
    rd = R["red"]

    # Flat excavated rectangular trench bed with soft natural sand-gravel border (no heavy wall)
    c.chamfer_rect(4, 5, 43, 26, 3, ch[4])
    c.chamfer_rect(6, 7, 41, 24, 2, er[2])
    # Subtle stepped inner trench floor (1px top/left shadow showing shallow 2-inch scrape)
    c.hline(6, 41, 7, so[2])
    c.vline(6, 7, 24, so[2])
    c.hline(6, 41, 24, ch[5])

    # Gravel & partially uncovered relics lying flat in the grid squares:
    for gx, gy, col in (
        (10, 11, er[4]), (14, 19, ch[3]), (22, 10, er[3]),
        (31, 20, er[4]), (37, 12, ch[3]), (26, 21, er[1]),
    ):
        c.px(gx, gy, col)
    # Square A1: half-exposed painted pottery rim
    c.line(11, 13, 15, 12, bk[4])
    c.px(13, 12, tl[4])
    # Square B1: small white specimen tag & bone fragment
    c.hline(21, 24, 13, cr[5])
    c.rect(33, 10, 35, 11, wh[5])
    c.px(34, 10, rd[3])
    # Square A2: tiny golden scarab glint in dirt
    c.rect(18, 19, 19, 20, R["yellow"][4])

    # Taut white archaeological grid cords dividing area into 3x2 excavation sectors
    # Outer perimeter string (x=6..41, y=7..24) + inner dividers (x=18, x=30, y=15)
    c.hline(6, 41, 8, wh[5])
    c.hline(6, 41, 16, wh[4])
    c.hline(6, 41, 23, wh[5])
    c.vline(7, 7, 24, wh[5])
    c.vline(19, 7, 24, wh[4])
    c.vline(30, 7, 24, wh[4])
    c.vline(40, 7, 24, wh[5])

    # Low wooden corner & midpoint stakes (only 3px tall so it reads strictly as a flat walkable decal)
    for sx, sy in ((6, 7), (19, 7), (30, 7), (40, 7), (6, 23), (19, 23), (30, 23), (40, 23)):
        c.rect(sx, sy - 1, sx + 1, sy + 1, wd[2])
        c.px(sx, sy - 1, cd[5])  # sunlit stake top
    # Little red survey ribbon on top-left corner stake
    c.px(5, 6, rd[4])
    c.px(4, 7, rd[3])

    return c


# ---------------------------------------------------------------------------
# 9. de-w03-arc-wat (2x2 = 32x32, Class B)
# Canvas-shaded wooden water cask with brass tap and hanging leather canteens.
# ---------------------------------------------------------------------------
def make_arc_wat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    sl = R["steel"]
    so = R["soil"]

    c.ellipse(16, 27, 11, 3, so[1])

    # Low wooden X-cradle trestle stand (y=19..27)
    c.rect(7, 21, 9, 27, wd[3])
    c.rect(21, 21, 23, 27, wd[2])
    c.hline(7, 23, 22, wd[4])

    # Horizontal oak water cask barrel (x=7..23, y=9..21)
    c.chamfer_rect(7, 9, 23, 21, 2, fw[3])
    c.chamfer_rect(8, 10, 22, 17, 1, cd[4])
    # Iron barrel hoops
    c.vline(10, 9, 21, sl[2])
    c.vline(20, 9, 21, sl[2])
    c.px(10, 11, sl[4])
    c.px(20, 11, sl[4])

    # Sun-bleached khaki canvas sun-shade cloth draped over top of cask (y=6..14)
    c.poly([(6, 11), (9, 6), (22, 6), (25, 11), (22, 13), (8, 13)], cr[5])
    c.hline(10, 21, 7, cr[6])
    c.hline(8, 22, 12, cr[3])
    # Rope tying shade cloth around barrel
    c.hline(7, 23, 13, R["straw"][3])

    # Brass spigot tap on front face (x=14..16, y=17..20) + small tin water cup/bucket below
    c.rect(14, 17, 16, 19, yl[4])
    c.px(15, 16, yl[5])  # T-valve handle
    c.px(15, 20, bl[4])  # fresh water droplet!
    # Tin bucket catching water (x=12..18, y=23..28)
    c.rect(13, 24, 17, 28, sl[3])
    c.hline(13, 17, 23, bl[4])  # water surface inside bucket
    c.px(14, 23, bl[5])

    # Two round tan-leather expedition canteens hanging on right side (x=22..27, y=13..23)
    c.line(22, 10, 25, 15, wd[3])  # leather strap
    c.ellipse(25, 18, 2.8, 3.0, ch[5])
    c.ellipse(25, 18, 1.5, 1.5, ch[6])
    c.px(25, 14, yl[4])  # canteen brass cap

    c.outline_silhouette(ink)
    c.px(15, 20, bl[5])
    c.px(15, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-arc-lnt (2x3 = 32x48, Class A)
# Tall brass field tripod hanging a bright warm-gold expedition pressure lantern.
# ---------------------------------------------------------------------------
def make_arc_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    cr = R["cream"]
    sl = R["steel"]
    so = R["soil"]

    # Ground shadow + warm lantern light pool on sand
    c.ellipse(16, 43, 10, 3, so[2])
    c.ellipse(19, 43, 6, 2, or_[1])

    # Weighted canvas sandbag stabilizing base of tripod
    c.ellipse(13, 41, 4, 2.5, cr[3])
    c.hline(11, 15, 40, cr[4])

    # Tall tripod mast & curved brass shepherd-hook arm (x=6..23, y=5..44)
    c.line(13, 21, 7, 44, wd[4])
    c.line(13, 21, 13, 43, wd[2])
    c.line(14, 21, 20, 44, cd[4])
    # Vertical brass extension mast (x=13, y=6..22)
    c.vline(13, 6, 22, yl[3])
    c.vline(14, 7, 21, yl[2])
    c.px(13, 21, yl[5])  # brass collar clamp
    # Curved top hanger arm reaching out to x=21
    c.hline(14, 20, 5, yl[4])
    c.px(13, 5, yl[5])
    c.px(21, 6, yl[4])
    c.vline(21, 7, 10, sl[4])  # wire bail

    # Hanging brass pressure lantern (centered at x=21, y=11..25)
    # Red-enameled ventilator hood
    c.poly([(19, 11), (23, 11), (25, 13), (17, 13)], rd[3])
    c.hline(19, 23, 11, rd[4])
    c.px(21, 10, yl[4])  # brass nut
    # Glowing incandescent glass globe (y=14..20)
    c.rect(18, 14, 24, 20, or_[4])
    c.rect(19, 14, 23, 19, yl[4])
    c.rect(20, 15, 22, 18, yl[5])
    c.px(21, 16, cr[6])  # white-hot mantle core
    # Thin brass cage wires
    c.vline(18, 14, 20, yl[2])
    c.vline(24, 14, 20, yl[2])
    # Pressurized brass fount tank at bottom of lantern (y=21..24)
    c.chamfer_rect(17, 21, 25, 24, 1, yl[3])
    c.hline(18, 24, 21, yl[5])
    c.px(18, 22, rd[3])  # pressure valve knob

    c.outline_silhouette(ink)
    # Bright glowing mantle & brass glints after outline
    c.px(21, 16, cr[6])
    c.px(20, 15, yl[5])
    c.px(15, 5, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-arc-tnt", 4, 3, "Class A", make_arc_tnt),
    ("de-w03-arc-tbl", 3, 2, "Class B", make_arc_tbl),
    ("de-w03-arc-crt", 3, 2, "Class B", make_arc_crt),
    ("de-w03-arc-srv", 2, 3, "Class A", make_arc_srv),
    ("de-w03-arc-sft", 2, 2, "Class B", make_arc_sft),
    ("de-w03-arc-cam", 2, 3, "Class A", make_arc_cam),
    ("de-w03-arc-trp", 3, 4, "Class A", make_arc_trp),
    ("de-w03-arc-grd", 3, 2, "Class B (decal)", make_arc_grd),
    ("de-w03-arc-wat", 2, 2, "Class B", make_arc_wat),
    ("de-w03-arc-lnt", 2, 3, "Class A", make_arc_lnt),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b06 Archaeology Expedition Camp (4x QA | fable-city.json)",
        fill=(244, 234, 214, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(38, 31, 38, 255),
            outline=(86, 72, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(66, 56, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 48, 255), outline=(124, 108, 112, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 162, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("de03_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
