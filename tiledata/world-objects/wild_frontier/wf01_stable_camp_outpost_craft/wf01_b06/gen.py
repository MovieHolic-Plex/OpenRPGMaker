#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b06.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b06
Title: 개척 마을 오두막 가구·벽난로·식탁·책장·직조기 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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
# 1. wf-w01-hut-fpl (3x3 = 48x48, formClass B)
# Cozy river-stone frontier cabin fireplace blazing warm orange embers with iron kettle and mantelpiece.
# ---------------------------------------------------------------------------
def make_hut_fpl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    pv = R["pavement"]
    fg = R["flagstone"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["steel"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    br = R["brick"]

    # Upper chimney stack (3/4 top cap + tapered river-stone breast)
    c.poly([(14, 2), (33, 2), (35, 5), (12, 5)], st[5])
    c.rect(16, 3, 31, 4, pv[1])  # Dark flue opening on top
    c.poly([(12, 6), (35, 6), (38, 14), (9, 14)], st[3])
    # River-stone cobble courses on upper chimney
    cobbles_top = [
        (14, 8, 3, 2, st[5]), (21, 8, 4, 2, fg[4]), (29, 8, 3, 2, st[4]),
        (12, 12, 3, 2, fg[4]), (19, 12, 3, 2, st[5]), (26, 12, 4, 2, st[4]), (33, 12, 3, 2, pv[4]),
    ]
    for cx, cy, rx, ry, col in cobbles_top:
        c.ellipse(cx, cy, rx, ry, pv[1])
        c.ellipse(cx, cy, rx - 0.5, ry - 0.4, col)
        c.px(cx - 1, cy - 1, st[6])

    # Hewn cedar mantelpiece shelf (3/4 top plane y=14..16, front timber beam y=17..19)
    c.poly([(6, 14), (41, 14), (43, 16), (4, 16)], cd[5])
    c.hline(6, 41, 14, cd[6])
    c.rect(4, 17, 43, 19, wd[4])
    c.hline(4, 43, 17, cd[4])
    c.hline(4, 43, 19, dw[2])
    # Mantel corbels
    c.rect(8, 20, 11, 21, wd[3])
    c.rect(36, 20, 39, 21, wd[3])

    # Small brass candle holder (left) & glazed stoneware mug/jar (right) on mantelpiece
    c.rect(9, 13, 11, 14, yl[3])
    c.vline(10, 10, 12, R["cream"][5])
    c.px(10, 9, og[4])
    c.rect(35, 11, 38, 14, R["teal"][3])
    c.hline(35, 38, 11, R["cream"][5])

    # Main river-stone hearth body (x=6..41, y=20..39)
    c.rect(6, 20, 41, 39, pv[2])
    side_cobbles = [
        (9, 23, st[5]), (9, 28, fg[4]), (10, 33, st[4]), (9, 37, pv[4]),
        (38, 23, st[4]), (38, 28, pv[4]), (37, 33, fg[3]), (38, 37, st[3]),
        (15, 22, st[5]), (23, 21, fg[4]), (31, 22, st[4]),
    ]
    for cx, cy, col in side_cobbles:
        c.ellipse(cx, cy, 2.8, 2.0, pv[1])
        c.ellipse(cx, cy, 2.2, 1.5, col)
        c.px(cx - 1, cy - 1, st[6])

    # Raised stone hearth floor slab extending forward (y=38..44)
    c.poly([(5, 38), (42, 38), (44, 42), (3, 42)], st[4])
    c.hline(5, 42, 38, st[5])
    c.rect(3, 43, 44, 44, pv[2])
    for sx in (12, 23, 34):
        c.vline(sx, 39, 43, pv[2])

    # Arched dark firebox interior (x=14..33, y=24..38)
    c.rect(14, 26, 33, 38, R["kuro"][0])
    c.ellipse(23.5, 26, 9.5, 3.2, R["kuro"][0])
    # Arch stone voussoirs around firebox mouth
    for i in range(7):
        ang = math.pi * (0.1 + 0.8 * i / 6.0)
        vx = int(round(23.5 - 10.5 * math.cos(ang)))
        vy = int(round(26 - 3.6 * math.sin(ang)))
        c.rect(vx - 1, vy - 1, vx + 1, vy, st[4] if i < 4 else st[3])
    # Soot-darkened firebrick back wall
    for by in range(26, 36, 3):
        c.hline(16, 31, by, br[0])

    # Crossed split logs + glowing bed of coals inside firebox
    c.ellipse(23.5, 37, 7.5, 2.0, rd[2])
    c.line(16, 36, 26, 33, dw[3])
    c.line(16, 37, 26, 34, wd[3])
    c.line(29, 36, 19, 33, dw[2])
    # Base flame tongues (bright cores added post-outline)
    c.poly([(18, 36), (21, 28), (24, 36)], rd[3])
    c.poly([(21, 36), (24, 27), (27, 36)], og[3])
    c.poly([(19, 36), (22, 30), (25, 36)], og[4])

    # Cast-iron swinging crane & simmering iron kettle on right of firebox (x=27..32, y=27..35)
    c.hline(25, 32, 27, sl[2])
    c.vline(29, 27, 30, sl[3])
    c.ellipse(29, 33, 3.0, 2.5, sl[1])
    c.ellipse(28.5, 32.5, 2.0, 1.6, sl[2])
    c.hline(27, 31, 30, sl[3])  # Kettle bail handle
    c.px(26, 32, sl[3])  # Kettle spout

    # Small split-firewood stack & iron poker on front-left hearth apron
    c.ellipse(9, 40, 3, 1.8, wd[4])
    c.ellipse(8, 39, 2.5, 1.5, cd[4])
    c.px(11, 40, cd[6])
    c.line(39, 31, 41, 41, sl[2])
    c.px(39, 30, yl[3])

    c.shadow_under(3, 44, 45, 45, pv[0])
    c.outline_silhouette(R["ink"][0])

    # Post-outline blazing embers, flames, candle flame & kettle glint
    for fx, fy, fcol in (
        (22, 35, yl[5]), (23, 34, yl[5]), (21, 34, og[5]), (24, 33, yl[4]),
        (22, 32, yl[4]), (23, 30, og[5]), (20, 35, og[4]), (25, 35, rd[4]),
        (22, 36, R["white"][6]), (19, 37, og[5]), (25, 37, og[4]),
    ):
        c.px(fx, fy, fcol)
    c.px(10, 9, yl[5])
    c.px_if_opaque(28, 32, sl[4])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-hut-tbl (3x2 = 48x32, formClass B)
# Thick pine cabin dining table set with steaming ceramic stew bowl, crusty bread loaf, and tallow candle.
# ---------------------------------------------------------------------------
def make_hut_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]

    # Rear legs & stretcher bar peeking beneath table (3/4 depth)
    c.rect(8, 19, 10, 24, wd[1])
    c.rect(37, 19, 39, 24, wd[1])
    c.hline(10, 37, 23, dw[2])

    # Stout square pine front legs & carved apron (y=19..28)
    c.rect(5, 19, 42, 22, wd[3])
    c.hline(5, 42, 22, dw[2])
    c.rect(5, 20, 8, 28, wd[4])
    c.vline(5, 20, 28, cd[4])
    c.vline(8, 20, 28, wd[2])
    c.rect(39, 20, 42, 28, wd[3])
    c.vline(39, 20, 28, cd[3])
    c.vline(42, 20, 28, wd[1])

    # Thick 3/4 pine tabletop (top plane y=6..17, thick front lip y=18..19)
    c.poly([(6, 6), (41, 6), (44, 17), (3, 17)], cd[4])
    c.hline(6, 41, 6, cd[6])
    # Horizontal plank seams & woodgrain highlights
    for py in (10, 14):
        c.hline(5, 42, py, fw[3])
        c.hline(5, 42, py + 1, cd[5])
    # Wooden dowel pegs at tabletop ends
    for px0, py0 in ((7, 8), (7, 12), (7, 16), (40, 8), (40, 12), (40, 16)):
        c.px(px0, py0, wd[3])
    # Thick front slab edge
    c.rect(3, 18, 44, 19, wd[4])
    c.hline(3, 44, 18, fw[4])

    # Woven cream-and-crimson cabin table runner down center (x=19..28, y=6..21)
    c.poly([(20, 6), (27, 6), (28, 17), (19, 17)], cr[4])
    c.vline(21, 6, 17, rd[3])
    c.vline(26, 6, 17, rd[3])
    c.rect(19, 18, 28, 21, cr[3])
    c.vline(21, 18, 20, rd[2])
    c.vline(26, 18, 20, rd[2])
    for tx in range(20, 28, 2):
        c.px(tx, 21, cr[5])

    # Left: Wide glazed stoneware stew bowl brimming with hot frontier stew (cx=14, cy=12)
    c.ellipse(14, 13, 5.5, 3.2, R["brick"][2])
    c.ellipse(14, 12, 5.2, 2.8, cr[4])
    c.ellipse(14, 11.5, 4.2, 2.0, og[3])
    c.px(13, 11, og[4])
    c.px(15, 12, rd[3])
    c.px(14, 11, R["foliage"][5])  # Herb garnish
    # Wooden ladle handle resting out of stew bowl
    c.line(10, 10, 8, 8, cd[5])
    # Subtle rising steam wisps above stew
    c.px(13, 7, cr[6])
    c.px(15, 6, cr[5])
    c.px(14, 4, cr[6])

    # Center-right: Wooden cutting board with scored golden crusty bread loaf & cheese
    c.ellipse(30, 14, 5.5, 2.6, wd[3])
    c.ellipse(29.5, 12.5, 4.0, 2.2, fw[4])
    c.ellipse(29, 12, 3.2, 1.6, cd[5])
    # Diagonal bread crust score slashes
    c.px(28, 11, cr[5])
    c.px(30, 11, cr[5])
    # Wedge of yellow cabin cheese beside bread
    c.poly([(33, 13), (36, 13), (35, 15)], yl[4])

    # Right rear: Tallow candle in brass saucer holder (x=37..39, y=5..11)
    c.ellipse(38, 11, 2.2, 1.2, yl[3])
    c.rect(37, 7, 38, 10, cr[5])
    c.px(37, 5, og[4])

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(wd[0])

    # Post-outline glowing tallow candle flame & stew shimmer
    c.px(37, 5, yl[5])
    c.px(38, 6, og[5])
    c.px_if_opaque(13, 11, yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-hut-shf (2x3 = 32x48, formClass B)
# Rustic wooden frontier cottage cupboard filled with stoneware crocks, dried herbs, and leather journals.
# ---------------------------------------------------------------------------
def make_hut_shf() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    fl = R["foliage"]
    sl = R["steel"]

    # 3/4 Top roof board of hutch cupboard (y=4..8) + cornice molding (y=9..10)
    c.poly([(6, 4), (25, 4), (27, 8), (4, 8)], cd[5])
    c.hline(6, 25, 4, cd[6])
    c.rect(4, 9, 27, 10, wd[4])
    c.hline(4, 27, 10, dw[2])

    # Stoneware pickle crock & woven basket resting on top of cupboard
    c.rect(8, 2, 11, 6, cr[4])
    c.hline(8, 11, 2, wd[3])
    c.hline(8, 11, 4, R["blue"][3])
    c.ellipse(21, 5, 3.5, 2.0, R["straw"][3])
    c.hline(19, 23, 4, R["straw"][5])

    # Upper open hutch frame & dark tongue-and-groove back wall (y=11..27)
    c.rect(5, 11, 26, 27, dw[1])
    for vx in range(7, 26, 3):
        c.vline(vx, 11, 27, dw[2])
    c.rect(5, 11, 6, 27, wd[4])
    c.vline(5, 11, 27, cd[5])
    c.rect(25, 11, 26, 27, wd[3])
    # Middle shelf plank (y=18..19)
    c.rect(6, 18, 25, 19, cd[4])
    c.hline(6, 25, 19, wd[2])

    # Shelf 1 contents (y=12..17): green & ruby apothecary herb bottles, stoneware jar, hanging herb bundle
    c.rect(8, 14, 10, 17, tl[3])
    c.px(8, 15, tl[5])
    c.px(9, 13, cd[4])  # Cork
    c.rect(12, 13, 14, 17, rd[3])
    c.px(12, 14, rd[5])
    c.px(13, 12, cd[4])
    c.rect(16, 13, 19, 17, cr[4])
    c.hline(16, 19, 15, tl[3])
    # Hanging dried sage/herb sprig on right hook
    c.vline(22, 11, 13, R["straw"][4])
    c.poly([(21, 13), (24, 13), (22, 17)], fl[3])
    c.px(22, 14, fl[5])

    # Shelf 2 contents (y=20..26): leather-bound frontier journals + stacked ceramic bowls
    books = [(7, 21, R["maple"][3]), (9, 20, R["navy"][3]), (11, 21, wd[4]), (13, 20, fl[2]), (15, 21, rd[2])]
    for bx, by, bcol in books:
        c.rect(bx, by, bx + 1, 26, bcol)
        c.px(bx, by + 2, yl[4])
    # Stacked cream ceramic bowls on right of shelf 2
    c.hline(19, 23, 26, cr[3])
    c.hline(18, 24, 25, cr[5])
    c.hline(19, 23, 23, cr[4])
    c.hline(18, 24, 22, tl[4])

    # Lower wider counter waist & closed double-door base cabinet (y=27..44)
    c.poly([(4, 27), (27, 27), (28, 29), (3, 29)], cd[5])
    c.rect(4, 30, 27, 42, wd[3])
    # Left & right recessed cabinet doors
    c.rect(6, 31, 14, 40, wd[4])
    c.frame(6, 31, 14, 40, dw[2])
    c.rect(8, 33, 12, 38, cd[3])
    c.rect(17, 31, 25, 40, wd[4])
    c.frame(17, 31, 25, 40, dw[2])
    c.rect(19, 33, 23, 38, cd[3])
    # Iron strap hinges & brass door knobs
    for hy in (33, 38):
        c.hline(5, 7, hy, sl[2])
        c.hline(24, 26, hy, sl[2])
    c.px(13, 35, yl[4])
    c.px(18, 35, yl[4])

    # Bracket feet at bottom (y=42..44)
    c.rect(4, 42, 7, 44, wd[2])
    c.rect(24, 42, 27, 44, wd[2])
    c.hline(8, 23, 42, dw[1])

    c.shadow_under(4, 27, 45, 45, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-hut-lom (3x3 = 48x48, formClass B)
# Handcrafted timber frontier weaving loom strung with crimson-and-cream patterned wool cloth.
# ---------------------------------------------------------------------------
def make_hut_lom() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]

    # Heavy 3/4 floor skid base rails & rear crossbeam (y=35..44)
    c.hline(10, 37, 35, dw[2])
    # Left & right 3/4 base runners extending forward
    c.poly([(8, 34), (11, 34), (9, 43), (6, 43)], wd[4])
    c.vline(7, 35, 43, cd[5])
    c.poly([(36, 34), (39, 34), (41, 43), (38, 43)], wd[3])
    c.vline(38, 35, 43, cd[4])
    # Front stretcher & three wooden foot treadle pedals in center
    c.hline(8, 39, 40, wd[2])
    for px0 in (18, 23, 28):
        c.poly([(px0, 36), (px0 + 2, 36), (px0 + 2, 43), (px0 - 1, 43)], cd[4])
        c.px(px0, 42, cd[5])

    # Angled rear brace struts (3/4 depth behind upright posts)
    c.line(11, 10, 14, 35, wd[2])
    c.line(36, 10, 33, 35, wd[2])

    # Upper warp beam wrapped in thick cream wool yarn (x=10..37, y=6..10)
    c.rect(7, 7, 40, 9, wd[3])
    c.rect(12, 6, 35, 10, cr[4])
    c.hline(12, 35, 6, cr[6])
    for wx in range(13, 35, 2):
        c.vline(wx, 7, 9, cr[3])
    # Wooden ratchet gear wheels on ends of warp beam
    c.ellipse(7, 8, 2.2, 2.5, cd[4])
    c.ellipse(40, 8, 2.2, 2.5, cd[3])

    # Vertical taut cream warp threads (x=13..34, y=11..21)
    for wx in range(13, 35):
        col_w = cr[5] if wx % 2 == 0 else cr[2]
        c.vline(wx, 11, 21, col_w)

    # Woven crimson-and-cream geometric frontier blanket section (x=13..34, y=21..33)
    c.rect(13, 21, 34, 33, rd[2])
    # Crisp woven stripes & diamond motif bands
    c.hline(13, 34, 22, yl[4])
    c.hline(13, 34, 24, cr[5])
    c.hline(13, 34, 25, cr[4])
    for dx in range(15, 34, 4):
        c.px(dx, 24, tl[3])
        c.px(dx + 1, 25, tl[3])
        # Crimson & gold diamond medallions on main band
        c.px(dx, 28, yl[4])
        c.px(dx - 1, 29, cr[5])
        c.px(dx, 29, yl[5])
        c.px(dx + 1, 29, cr[5])
        c.px(dx, 30, yl[4])
    c.hline(13, 34, 32, cr[4])

    # Suspended wooden heddle/beater reed bar across middle (x=10..37, y=19..21)
    c.hline(10, 37, 19, cd[5])
    c.hline(10, 37, 21, wd[3])
    for rx in range(12, 36, 2):
        c.px(rx, 20, cd[3])

    # Wooden boat shuttle with red yarn bobbin resting on right cloth edge
    c.poly([(27, 20), (33, 20), (34, 21), (26, 21)], cd[5])
    c.hline(29, 31, 20, rd[4])

    # Lower cloth breast roller beam (x=10..37, y=32..35)
    c.rect(11, 33, 36, 35, rd[3])
    c.hline(11, 36, 33, rd[4])
    c.rect(8, 33, 11, 35, wd[3])
    c.rect(36, 33, 39, 35, wd[3])

    # Main vertical timber upright posts (drawn over beam ends for crisp joinery)
    c.rect(8, 4, 11, 41, wd[4])
    c.vline(8, 4, 41, cd[5])
    c.vline(11, 4, 41, dw[2])
    c.hline(8, 11, 4, cd[6])

    c.rect(36, 4, 39, 41, wd[3])
    c.vline(36, 4, 41, cd[4])
    c.vline(39, 4, 41, dw[1])
    c.hline(36, 39, 4, cd[5])

    c.shadow_under(6, 41, 44, 45, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-hut-chr (2x2 = 32x32, formClass B)
# Curved-runner pine cabin rocking chair draped with a warm woven plaid blanket.
# ---------------------------------------------------------------------------
def make_hut_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    rd = R["red"]
    fl = R["foliage"]
    yl = R["yellow"]
    cr = R["cream"]

    # Curved pine rocker runners at base (back-to-front curve y=24..28)
    # Rear/left runner
    for dx, dy in ((5, 25), (6, 26), (7, 27), (8, 27), (9, 28), (10, 28), (11, 28), (12, 27), (13, 27), (14, 26)):
        c.px(dx, dy, wd[3])
        c.px(dx, dy - 1, cd[4])
    # Front/right runner
    for dx, dy in ((15, 26), (16, 27), (17, 28), (18, 28), (19, 29), (20, 29), (21, 29), (22, 29), (23, 28), (24, 28), (25, 27), (26, 26)):
        c.px(dx, dy, wd[2])
        c.px(dx, dy - 1, cd[4])

    # Four turned legs + cross stretchers (y=19..27)
    c.vline(8, 19, 26, wd[3])
    c.vline(13, 20, 26, wd[2])
    c.vline(18, 20, 27, cd[4])
    c.vline(24, 19, 27, wd[3])
    c.line(8, 23, 18, 24, dw[2])
    c.line(13, 23, 24, 23, wd[3])

    # High spindled pine backrest tilted slightly in 3/4 view (x=6..20, y=3..17)
    c.poly([(7, 3), (19, 4), (19, 6), (7, 5)], cd[5])  # Curved crest rail
    c.vline(7, 4, 17, cd[5])
    c.vline(8, 4, 17, wd[3])
    c.vline(19, 5, 17, wd[3])
    for sx in (10, 12, 15, 17):
        c.vline(sx, 6, 16, cd[3])

    # 3/4 Contoured pine seat plank (y=16..20)
    c.poly([(7, 16), (20, 16), (25, 19), (11, 19)], cd[4])
    c.hline(11, 25, 20, wd[3])

    # Warm woven crimson-and-forest-green plaid blanket draped over backrest & spilling onto seat!
    # Backrest drape (x=9..18, y=4..16)
    c.rect(10, 4, 18, 16, rd[3])
    for py in (6, 10, 14):
        c.hline(10, 18, py, fl[2])
        c.hline(10, 18, py + 1, fl[3])
    for px0 in (12, 16):
        c.vline(px0, 4, 16, yl[4])
    # Blanket fold spilling across seat & front apron (x=12..22, y=16..23)
    c.poly([(11, 16), (19, 16), (22, 19), (14, 19)], rd[4])
    c.hline(13, 20, 18, fl[3])
    c.rect(14, 19, 21, 22, rd[2])
    c.hline(14, 21, 20, fl[2])
    c.vline(17, 17, 22, yl[4])
    for fx in range(14, 22, 2):
        c.px(fx, 23, cr[5])  # Cream wool fringe tassels

    # Sculpted curved wooden armrests & front support spindles (drawn after seat/blanket)
    c.line(7, 12, 12, 14, cd[5])
    c.vline(12, 14, 18, cd[4])
    c.line(19, 12, 25, 14, cd[5])
    c.line(19, 13, 25, 15, wd[3])
    c.vline(24, 15, 19, cd[4])

    c.shadow_under(6, 25, 29, 30, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-hut-stf (2x2 = 32x32, formClass B, hang=True)
# Wall-mounted carved oak frontier plaque displaying curved stag antlers and a hunting bow.
# ---------------------------------------------------------------------------
def make_hut_stf() -> Canvas:
    c = Canvas(2, 2)  # 32x32, hang: True (no floor shadow)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    st = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    sl = R["steel"]

    # Carved shield-shaped dark oak trophy plaque centered on wall (cx=15.5, y=8..21)
    c.poly([(10, 8), (21, 8), (22, 15), (16, 21), (15, 21), (9, 15)], wd[3])
    c.poly([(11, 9), (20, 9), (21, 14), (16, 19), (15, 19), (10, 14)], cd[3])
    c.hline(11, 20, 8, cd[5])
    c.px(11, 10, yl[4])
    c.px(20, 10, yl[4])

    # Sweeping multi-tined stag antlers rising left & right from skull mount
    # Left antler main beam + 3 upward tines
    left_beam = [(13, 12), (10, 12), (7, 10), (5, 8), (4, 5), (5, 3)]
    for i in range(len(left_beam) - 1):
        c.line(left_beam[i][0], left_beam[i][1], left_beam[i + 1][0], left_beam[i + 1][1], cr[4])
    c.line(10, 11, 9, 7, cr[5])
    c.line(7, 9, 7, 5, cr[5])
    c.px(5, 3, cr[6])
    c.px(7, 4, cr[6])
    c.px(9, 6, cr[6])

    # Right antler main beam + 3 upward tines
    right_beam = [(18, 12), (21, 12), (24, 10), (26, 8), (27, 5), (26, 3)]
    for i in range(len(right_beam) - 1):
        c.line(right_beam[i][0], right_beam[i][1], right_beam[i + 1][0], right_beam[i + 1][1], st[4])
    c.line(21, 11, 22, 7, cr[4])
    c.line(24, 9, 24, 5, cr[4])
    c.px(26, 3, cr[5])
    c.px(24, 4, cr[5])
    c.px(22, 6, cr[5])

    # Carved stag skull frontal bone & crimson velvet medallion in center of plaque
    c.ellipse(15.5, 14, 3.0, 3.2, rd[2])
    c.poly([(13, 11), (18, 11), (17, 16), (15, 17), (14, 16)], cr[5])
    c.vline(15, 11, 15, cr[6])
    c.px(14, 13, dw[2])
    c.px(17, 13, dw[2])

    # Twin wrought-iron hooks under plaque holding a recurve yew hunting bow + feathered arrow (y=21..28)
    c.vline(11, 20, 24, sl[2])
    c.vline(20, 20, 24, sl[2])
    # Taut bowstring
    c.hline(5, 26, 25, cr[3])
    # Recurve bow limbs arcing gracefully
    bow_pts = [(4, 25), (6, 23), (10, 23), (14, 24), (17, 24), (21, 23), (25, 23), (27, 25)]
    for i in range(len(bow_pts) - 1):
        c.line(bow_pts[i][0], bow_pts[i][1], bow_pts[i + 1][0], bow_pts[i + 1][1], cd[4])
    c.hline(14, 17, 24, rd[3])  # Stitched red leather bow grip
    c.px(4, 25, cr[5])  # Horn nocks
    c.px(27, 25, cr[5])

    # Feathered hunting arrow resting across lower pegs (y=27)
    c.hline(7, 24, 27, st[5])
    c.poly([(24, 26), (26, 27), (24, 28)], sl[5])  # Steel broadhead
    c.hline(6, 8, 26, rd[4])  # Crimson fletching feathers
    c.hline(6, 8, 28, cr[5])

    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-hut-bth (2x2 = 32x32, formClass B)
# Simple frontier wooden washstand holding a copper water pitcher, ceramic bowl, and folded linen.
# ---------------------------------------------------------------------------
def make_hut_bth() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    og = R["orange"]
    rt = R["rooftile"]
    bl = R["blue"]
    yl = R["yellow"]

    # Low wooden splashback gallery rail at rear of washstand (x=6..23, y=7..9)
    c.rect(6, 8, 23, 10, wd[4])
    c.hline(6, 23, 7, cd[5])

    # 3/4 Pine washstand tabletop (y=10..15) + drawer apron (y=16..20)
    c.poly([(6, 10), (23, 10), (25, 15), (4, 15)], cd[4])
    c.hline(6, 23, 10, cd[6])
    c.rect(5, 16, 24, 20, wd[3])
    c.frame(7, 17, 22, 19, dw[2])
    c.rect(8, 18, 21, 18, wd[4])
    c.px(14, 18, yl[4])  # Brass drawer pull

    # Four wooden washstand legs & lower slatted linen shelf (y=21..28)
    c.rect(5, 21, 7, 28, wd[4])
    c.vline(5, 21, 28, cd[4])
    c.rect(22, 21, 24, 28, wd[3])
    c.rect(7, 24, 22, 25, cd[3])
    c.hline(7, 22, 25, wd[2])

    # Folded cream-and-blue striped linen towel stack & soap bar on lower shelf
    c.rect(9, 22, 16, 24, cr[5])
    c.hline(9, 16, 23, bl[3])
    c.rect(18, 23, 20, 24, R["pink"][4])  # Rose/herb soap bar

    # Side towel rail on right with hanging white cabin hand-towel (x=25..28, y=13..24)
    c.hline(24, 28, 13, cd[4])
    c.rect(25, 14, 28, 23, wh[5])
    c.vline(25, 14, 23, wh[6])
    c.hline(25, 28, 21, bl[3])
    c.hline(25, 28, 23, cr[4])

    # Wide white-glazed ceramic washbasin on tabletop filled with clear water (cx=13, cy=12)
    c.ellipse(13, 13, 5.5, 2.6, wh[3])
    c.ellipse(13, 12, 5.2, 2.3, wh[6])
    c.ellipse(13, 12, 4.0, 1.5, gl[4])
    c.hline(11, 14, 12, gl[6])

    # Gleaming hammered copper water pitcher standing on right side of washbasin (x=15..21, y=5..13)
    c.ellipse(18, 10, 2.8, 3.0, rt[3])
    c.ellipse(17.5, 9.5, 2.0, 2.2, og[4])
    c.rect(17, 6, 19, 8, og[3])
    c.hline(16, 19, 5, og[5])  # Spout lip
    # Curved copper pitcher handle on right
    c.line(20, 6, 22, 8, rt[3])
    c.line(22, 8, 20, 11, rt[2])

    c.shadow_under(5, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(wd[0])

    # Post-outline copper specular glint & water sparkle
    c.px_if_opaque(17, 9, yl[5])
    c.px_if_opaque(12, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-hut-chs (2x2 = 32x32, formClass B)
# Sturdy iron-hinged cedar traveler storage chest secured with a brass clasp.
# ---------------------------------------------------------------------------
def make_hut_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    sl = R["steel"]
    yl = R["yellow"]

    # 3/4 Domed cedar plank chest lid (top plane y=8..15, lid rim y=16)
    c.poly([(6, 8), (25, 8), (27, 15), (4, 15)], cd[4])
    c.hline(6, 25, 8, cd[6])
    c.hline(5, 26, 10, cd[5])
    c.hline(5, 26, 12, fw[3])
    c.hline(4, 27, 15, cd[5])
    c.hline(4, 27, 16, dw[1])  # Lid seam shadow

    # Front vertical chest body (x=4..27, y=17..27)
    c.rect(4, 17, 27, 27, wd[4])
    c.hline(4, 27, 17, cd[4])
    c.hline(4, 27, 21, wd[3])
    c.hline(4, 27, 24, wd[3])
    c.hline(4, 27, 27, dw[2])

    # Forged dark-steel corner reinforcements & strap bands wrapping over lid & front
    # Corner brackets
    for cx0 in (4, 26):
        c.rect(cx0, 14, cx0 + 1, 18, sl[2])
        c.rect(cx0, 25, cx0 + 1, 28, sl[2])
    # Twin iron strap hinges across lid (perspective-slanted) & vertical front straps
    c.poly([(9, 8), (11, 8), (10, 15), (8, 15)], sl[3])
    c.rect(8, 16, 10, 27, sl[2])
    c.vline(8, 16, 27, sl[4])

    c.poly([(20, 8), (22, 8), (23, 15), (21, 15)], sl[3])
    c.rect(21, 16, 23, 27, sl[2])
    c.vline(21, 16, 27, sl[3])

    # Iron rivets along bands
    for ry in (18, 22, 25):
        c.px(9, ry, sl[5])
        c.px(22, ry, sl[5])

    # Side iron carry ring handles
    c.vline(3, 19, 22, sl[3])
    c.vline(28, 19, 22, sl[2])

    # Buckled leather traveler tag/strap draped over right lid corner
    c.line(24, 9, 25, 19, R["brick"][3])
    c.px(25, 18, yl[4])

    # Central gleaming brass escutcheon lockplate & padlock clasp (x=14..17, y=15..21)
    c.rect(14, 15, 17, 20, yl[3])
    c.frame(14, 15, 17, 20, yl[4])
    c.px(15, 18, dw[0])  # Keyhole
    c.px(15, 21, yl[2])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(wd[0])

    # Post-outline polished brass clasp & steel rivet glints
    c.px_if_opaque(14, 15, R["white"][6])
    c.px_if_opaque(15, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-hut-crp (2x2 = 32x32, formClass B, hang=True)
# Hanging wooden ceiling rafter rack suspended with braided garlic, golden corn ears, and herbs.
# ---------------------------------------------------------------------------
def make_hut_crp() -> Canvas:
    c = Canvas(2, 2)  # 32x32, hang: True (no floor shadow)
    wd = R["wood"]
    cd = R["cedar"]
    sl = R["steel"]
    st = R["straw"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    ms = R["moss"]
    fl = R["foliage"]
    rd = R["red"]

    # Twin wrought-iron ceiling hooks & chains at top (y=1..5)
    for hx in (7, 24):
        c.hline(hx - 1, hx + 1, 1, sl[3])
        c.vline(hx, 2, 5, sl[2])
        c.px(hx, 3, sl[4])

    # Horizontal rough-hewn cedar rafter pole (x=3..28, y=5..8)
    c.rect(3, 5, 28, 8, wd[4])
    c.hline(3, 28, 5, cd[5])
    c.hline(3, 28, 8, wd[2])
    # Hemp twine lashing knots along pole
    for tx in (6, 13, 19, 25):
        c.vline(tx, 5, 8, st[4])
        c.vline(tx, 9, 10, st[3])

    # Bundle 1 (Left, x=4..8, y=10..26): Braided white garlic bulb strand
    c.vline(6, 10, 25, st[3])
    garlic_bulbs = [(5, 12), (7, 14), (5, 16), (7, 18), (5, 20), (7, 22), (6, 24)]
    for gx, gy in garlic_bulbs:
        c.ellipse(gx, gy, 1.8, 1.5, cr[4])
        c.px(gx, gy, wh[6])
        c.px(gx - 1, gy, wh[5])

    # Bundle 2 (Center-left, x=11..16, y=10..28): Pair of husked golden corn ears
    # Peeled-back dry pale-green husks tied at top
    c.poly([(11, 10), (15, 10), (16, 15), (10, 15)], ms[4])
    c.vline(12, 11, 14, ms[5])
    # Left golden corn cob
    c.rect(11, 15, 13, 25, yl[4])
    c.vline(11, 15, 25, yl[5])
    c.px(12, 26, yl[3])
    for ky in range(16, 25, 2):
        c.px(12, ky, og[4])
    # Right amber-gold corn cob slightly lower
    c.rect(14, 17, 16, 27, og[4])
    c.vline(14, 17, 27, yl[4])
    c.px(15, 28, og[3])

    # Bundle 3 (Center-right, x=18..22, y=10..25): Upside-down fragrant emerald & lavender herb bouquet
    c.hline(19, 20, 11, rd[3])  # Red twine bow
    c.poly([(19, 12), (20, 12), (23, 22), (17, 22)], fl[3])
    c.vline(19, 13, 23, fl[4])
    c.vline(20, 14, 24, fl[2])
    for px0, py0 in ((18, 21), (20, 23), (22, 21), (19, 24), (21, 24)):
        c.px(px0, py0, R["pink"][4])  # Dried heather/lavender blossoms

    # Bundle 4 (Right, x=24..27, y=10..26): Glossy crimson dried chili pepper ristra
    chilis = [(25, 12), (26, 15), (24, 17), (26, 20), (25, 23)]
    for cx0, cy0 in chilis:
        c.px(cx0, cy0 - 1, fl[4])
        c.line(cx0, cy0, cx0 + (1 if cx0 % 2 == 0 else -1), cy0 + 2, rd[3])
        c.px(cx0, cy0, rd[5])

    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-hut-rug (3x2 = 48x32, formClass B, decal=True)
# Flat warm tanned-pelt frontier cabin hearth floor rug laid neatly on wood planks.
# ---------------------------------------------------------------------------
def make_hut_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal: True (flat floor pelt, soft wood[1] rim, no vertical wall)
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]

    # Tanned hide outer pale-cream scalloped backing under main fur pelt
    # Four splayed leg flaps
    c.poly([(11, 9), (16, 10), (11, 4), (8, 5)], cr[4])     # Front-top paw
    c.poly([(11, 22), (16, 21), (11, 27), (8, 26)], cr[3])  # Front-bottom paw
    c.poly([(32, 10), (37, 11), (40, 5), (37, 4)], cr[4])   # Rear-top paw
    c.poly([(32, 21), (37, 20), (40, 26), (37, 27)], cr[3]) # Rear-bottom paw
    # Main torso backing + head & short tail
    c.ellipse(24.5, 15.5, 14.5, 8.8, cr[4])
    c.ellipse(9.5, 15.5, 5.5, 4.2, cr[4])
    c.ellipse(40, 15.5, 3.0, 1.8, cr[3])

    # Plush warm chestnut-cedar fur pelt interior
    c.poly([(12, 10), (16, 11), (11, 5), (9, 6)], cd[3])
    c.poly([(12, 21), (16, 20), (11, 26), (9, 25)], cd[2])
    c.poly([(32, 11), (36, 12), (39, 6), (37, 5)], cd[3])
    c.poly([(32, 20), (36, 19), (39, 25), (37, 26)], cd[2])

    c.ellipse(24.5, 15.5, 13.0, 7.3, cd[3])
    c.ellipse(24.0, 15.0, 11.2, 5.8, ch[4])
    c.ellipse(23.5, 14.5, 9.0, 4.2, cd[4])

    # Flat sculpted bear/stag pelt head & ears on left (x=4..14, y=11..20)
    c.ellipse(11, 11, 2.0, 1.5, cd[3])  # Top ear
    c.px(11, 11, ch[5])
    c.ellipse(11, 20, 2.0, 1.5, cd[2])  # Bottom ear
    c.ellipse(9.5, 15.5, 4.5, 3.3, cd[3])
    c.ellipse(7.0, 15.5, 2.8, 2.0, cd[4])  # Snout bridge
    c.px(5, 15, wd[1])  # Nose tip
    c.px(5, 16, wd[1])
    c.px(9, 14, wd[1])  # Closed stitched eye marks
    c.px(9, 17, wd[1])

    # Short fur tail tuft on right
    c.ellipse(39.5, 15.5, 2.2, 1.3, cd[2])

    # Darker rich dorsal spine stripe & clustered 2-3px directional fur grain runs (never 1px pepper noise)
    c.hline(12, 37, 15, wd[2])
    c.hline(14, 36, 16, ch[2])
    fur_tufts = [
        (17, 12, cd[5]), (18, 12, cd[5]), (23, 11, cd[5]), (24, 11, cd[5]), (29, 12, cd[5]), (30, 12, cd[5]),
        (19, 13, ch[5]), (20, 13, ch[5]), (26, 13, ch[5]), (27, 13, ch[5]),
        (18, 18, ch[3]), (19, 18, ch[3]), (25, 19, ch[3]), (26, 19, ch[3]), (31, 18, ch[3]), (32, 18, ch[3]),
    ]
    for fx, fy, fcol in fur_tufts:
        c.px(fx, fy, fcol)

    # Claw tips at the 4 paw ends
    for cx0, cy0 in ((8, 4), (9, 3), (8, 27), (9, 28), (39, 3), (40, 4), (39, 28), (40, 27)):
        c.px(cx0, cy0, cr[5])

    # Soft dark-wood 1px flush floor contour (no black box, no drop shadow wall)
    c.outline_silhouette(wd[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-hut-fpl", 3, 3, "formClass B", make_hut_fpl),
    ("wf-w01-hut-tbl", 3, 2, "formClass B", make_hut_tbl),
    ("wf-w01-hut-shf", 2, 3, "formClass B", make_hut_shf),
    ("wf-w01-hut-lom", 3, 3, "formClass B", make_hut_lom),
    ("wf-w01-hut-chr", 2, 2, "formClass B", make_hut_chr),
    ("wf-w01-hut-stf", 2, 2, "formClass B | hang", make_hut_stf),
    ("wf-w01-hut-bth", 2, 2, "formClass B", make_hut_bth),
    ("wf-w01-hut-chs", 2, 2, "formClass B", make_hut_chs),
    ("wf-w01-hut-crp", 2, 2, "formClass B | hang", make_hut_crp),
    ("wf-w01-hut-rug", 3, 2, "formClass B | decal", make_hut_rug),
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
    cell_w, cell_h = 340, 392
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 Frontier Cabin & Craft - Batch wf01_b06 Cabin Furniture & Hearth (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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

    verify_against_catalog("wf01_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
