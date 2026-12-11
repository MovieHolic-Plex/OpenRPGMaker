#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b01.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b01
Title: 캠퍼스 중앙광장 시계탑 기단·분수대·동상·안내도 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "mc03_b01"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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


def draw_organic_clump(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.28,
) -> None:
    """Multi-lobed irregular foliage/blossom cluster (zero smooth oval blobs)."""
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.45) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.73) % 6.28
    p2 = (seed * 3.19) % 6.28
    p3 = (seed * 4.57) % 6.28
    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            scallop = (
                spikiness * 0.50 * abs(math.sin(ang * 4.5 + p1))
                - spikiness * 0.24
                + spikiness * 0.38 * math.cos(ang * 9.0 + p2)
                + spikiness * 0.22 * math.sin(ang * 15.0 + p3)
            )
            if math.hypot(dx, dy) <= 1.0 + scallop:
                mask.add((x, y))

    for x, y in mask:
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if is_edge:
            if dx + dy < -0.45:
                c.px(x, y, c2)
            elif dx + dy < 0.15:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue
        tuft = (((x // 2) * 29 + (y // 2) * 19 + seed * 11) % 17) / 17.0 - 0.5
        illum = -(dx * 0.55 + dy * 0.65) + tuft * 0.42
        if illum > 0.62:
            c.px(x, y, c5)
        elif illum > 0.30:
            c.px(x, y, c4)
        elif illum > 0.02:
            c.px(x, y, c3)
        elif illum > -0.28:
            c.px(x, y, c2)
        else:
            c.px(x, y, c1)


# ---------------------------------------------------------------------------
# 1. mc-w03-plz-fnt (4x4 = 64x64, Class C)
# Grand carved limestone circular campus plaza fountain with two tiers and sparkling cyan water arcs.
# ---------------------------------------------------------------------------
def make_plz_fnt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    stn = R["stone"]
    cr = R["cream"]
    gl = R["glass"]
    tl = R["teal"]
    md = R["midori"]
    ch = R["cha"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Stepped circular limestone plaza plinth (cx=31.5, cy=48.0)
    c.ellipse(31.5, 49.0, 28.5, 11.5, stn[1])
    c.ellipse(31.5, 47.8, 27.8, 11.0, stn[3])
    # Sculpted vertical exterior wall of lower basin (y=39..50)
    for dy in range(0, 8):
        c.ellipse(31.5, 47.0 - dy, 26.2, 10.2, stn[2])
    # Left-side lit limestone curvature & carved vertical fluting on front basin wall
    for x in range(6, 58):
        dx_n = (x - 31.5) / 26.2
        if abs(dx_n) <= 0.98:
            y_rim = int(round(39.5 + 10.0 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
            y_bot = min(58, y_rim + 7)
            shade = stn[5] if dx_n < -0.35 else (stn[4] if dx_n < 0.15 else (stn[3] if dx_n < 0.58 else stn[2]))
            c.vline(x, y_rim, y_bot, shade)
            # Carved limestone relief panels every 5px
            if x % 5 == 0 and y_bot - y_rim >= 4:
                c.vline(x, y_rim + 2, y_bot - 2, stn[1] if dx_n >= 0 else stn[3])
            c.px(x, y_bot, stn[1])

    # Wide carved limestone coping rim of lower circular pool (cx=31.5, cy=39.5)
    c.ellipse(31.5, 39.5, 26.8, 10.6, stn[4])
    c.ellipse(31.0, 39.2, 26.0, 10.0, cr[4])
    c.ellipse(30.5, 38.9, 24.8, 9.4, cr[5])
    # Inner limestone shadow lip & deep sparkling cyan water pool
    c.ellipse(31.5, 39.8, 22.8, 8.2, stn[2])
    c.ellipse(31.5, 40.2, 22.2, 7.6, gl[2])
    c.ellipse(31.5, 40.4, 20.5, 6.8, tl[2])
    c.ellipse(31.0, 40.2, 17.5, 5.6, tl[3])
    # Concentric water ripple rings in lower basin
    c.ellipse_ring(31.5, 40.3, 18.8, 6.0, tl[4], steps=64)
    c.ellipse_ring(31.5, 40.3, 13.5, 4.3, gl[5], steps=52)

    # Carved patina-bronze & limestone central column rising from lower pool (x=27..36, y=26..40)
    c.ellipse(31.5, 40.2, 6.5, 2.3, stn[3])
    c.rect(28, 27, 35, 39, md[2])
    c.rect(29, 27, 32, 39, md[4])
    c.vline(29, 28, 38, md[5])
    c.hline(27, 36, 34, ch[4])
    c.hline(28, 35, 33, ch[5])

    # Second Tier Carved Bowl (cx=31.5, cy=24.0, rx=14.8, ry=5.6)
    c.ellipse(31.5, 26.8, 12.2, 4.8, stn[2])
    c.ellipse(30.8, 26.5, 9.5, 3.8, stn[4])
    for fx in range(21, 43, 3):
        c.vline(fx, 25, 28, stn[5] if fx < 31 else stn[2])
    c.ellipse(31.5, 23.8, 14.8, 5.5, stn[4])
    c.ellipse(31.0, 23.5, 14.0, 5.0, cr[5])
    c.ellipse(31.5, 23.9, 11.8, 3.9, gl[3])
    c.ellipse(31.5, 24.0, 10.2, 3.2, tl[3])
    c.ellipse_ring(31.5, 24.0, 8.2, 2.5, tl[5], steps=40)

    # Cascading water streams falling from Tier 2 rim into Tier 1 pool
    for sx, sy0, sy1 in ((19, 25, 39), (23, 27, 41), (27, 28, 42), (36, 28, 42), (40, 27, 41), (44, 25, 39)):
        c.vline(sx, sy0, sy1, gl[4])
        c.vline(sx, sy0 + 1, sy1 - 2, tl[4] if sx > 31 else tl[5])

    # Upper Patina-Bronze Finial Pedestal & Crown Spout (y=10..23)
    c.rect(29, 14, 34, 23, md[2])
    c.vline(30, 14, 23, md[4])
    c.vline(31, 14, 23, md[5])
    c.ellipse(31.5, 14.2, 5.5, 2.2, ch[4])
    c.ellipse(31.5, 13.6, 4.8, 1.8, ch[6])
    c.rect(30, 10, 33, 13, md[3])
    c.vline(31, 9, 13, md[5])
    c.px(31, 8, ch[6])
    c.px(32, 8, ch[5])

    c.outline_silhouette(stn[0], 1, 5, 62, 61)
    c.shadow_ellipse(33.0, 50.8, 28.5, 11.2, sh)

    # Sparkling cyan water arcs, crown plume & splash foam drawn AFTER outline_silhouette
    # Top crown fountain jet & side parabolic arcs
    for jy in range(4, 9):
        c.px(31, jy, wh[6] if jy <= 6 else tl[5])
        c.px(32, jy + 1, gl[6])
    top_arcs = [
        [(30, 5), (27, 6), (25, 9), (23, 14), (22, 22)],
        [(33, 5), (36, 6), (38, 9), (40, 14), (41, 22)],
        [(30, 7), (28, 9), (26, 15), (25, 23)],
        [(33, 7), (35, 9), (37, 15), (38, 23)],
    ]
    for arc in top_arcs:
        for i in range(len(arc) - 1):
            x0, y0 = arc[i]
            x1, y1 = arc[i + 1]
            col = wh[6] if i == 0 else (gl[6] if i == 1 else tl[5])
            c.line(x0, y0, x1, y1, col)

    # Outer plaza water jets arcing from lower pool inward toward tier 2 column
    lower_arcs = [
        [(13, 39), (15, 33), (18, 30), (21, 32), (23, 38)],
        [(50, 39), (48, 33), (45, 30), (42, 32), (40, 38)],
    ]
    for arc in lower_arcs:
        for i in range(len(arc) - 1):
            c.line(arc[i][0], arc[i][1], arc[i + 1][0], arc[i + 1][1], gl[6] if i < 2 else tl[5])

    # Sparkling splash foam droplets on both pools
    for fx, fy in ((19, 39), (23, 41), (27, 42), (31, 42), (36, 42), (40, 41), (44, 39), (22, 23), (41, 23)):
        c.px(fx, fy, wh[6])
        c.px(fx - 1, fy, gl[6])
        c.px(fx + 1, fy, tl[5])

    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-plz-st (2x4 = 32x64, Class C)
# Patina-bronze statue of a robed scholar holding a book atop a stepped granite pedestal.
# ---------------------------------------------------------------------------
def make_plz_st() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    con = R["concrete"]
    ib = R["ibushi"]
    md = R["midori"]
    ch = R["cha"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Two-tier stepped gray granite pedestal base (y=50..59)
    # Bottom granite step (x=4..27, y=54..59)
    c.rect(4, 54, 27, 56, con[4])  # 3/4 top ledge
    c.hline(4, 27, 54, con[5])
    c.rect(4, 57, 27, 59, con[2])  # front riser
    c.rect(4, 57, 15, 59, con[3])
    # Second granite step (x=6..25, y=50..54)
    c.rect(6, 50, 25, 52, con[4])
    c.hline(6, 25, 50, con[5])
    c.rect(6, 53, 25, 54, con[2])
    c.hline(6, 16, 53, con[3])

    # Main granite pedestal shaft (x=8..23, y=34..50)
    # 3/4 top granite cap plane (y=33..37, x=7..24)
    c.rect(7, 33, 24, 36, con[4])
    c.hline(7, 24, 33, con[6])
    c.vline(7, 33, 36, con[5])
    c.hline(7, 24, 37, con[2])  # cornice lip
    c.hline(8, 23, 38, ib[1])   # eave shadow under cornice
    # Shaft front face (x=8..23, y=39..50)
    c.rect(8, 39, 23, 50, con[3])
    c.rect(8, 39, 13, 50, con[4])
    c.vline(22, 39, 50, con[2])
    # Bronze dedication plaque inlaid on front face (x=11..20, y=41..47)
    c.rect(11, 41, 20, 47, ch[2])
    c.rect(12, 42, 19, 46, ch[4])
    c.hline(13, 18, 43, yl[4])
    c.hline(13, 17, 45, ch[6])

    # Bronze statue footplate on top of granite cap (x=10..21, y=33..35)
    c.rect(10, 33, 21, 35, md[1])
    c.hline(10, 20, 33, md[3])

    # Patina-bronze robed founder scholar statue (y=5..33)
    # Flowing academic gown skirt & vertical folds (y=21..33, x=11..20)
    c.poly([(12, 20), (19, 20), (21, 33), (10, 33)], md[2])
    c.poly([(12, 20), (16, 20), (16, 33), (10, 33)], md[3])
    # Sculpted bronze robe pleats & highlights
    c.vline(12, 21, 32, md[5])
    c.vline(13, 22, 32, md[4])
    c.vline(15, 22, 33, md[1])
    c.vline(17, 21, 32, md[3])
    c.vline(19, 22, 32, md[1])
    # Bronze boot tips peeking under hem
    c.rect(12, 32, 14, 33, ch[3])
    c.rect(17, 32, 19, 33, ch[2])

    # Upper torso, academic stole/lapels & shoulders (x=10..21, y=13..21)
    c.rect(11, 13, 20, 21, md[2])
    c.rect(11, 13, 15, 20, md[4])
    c.vline(11, 14, 19, md[5])
    # Academic stole V-collar in burnished bronze
    c.line(13, 13, 15, 18, ch[5])
    c.line(18, 13, 16, 18, ch[4])

    # Left arm cradling open bronze tome/book (x=8..14, y=16..21)
    c.rect(9, 15, 11, 20, md[4])
    c.rect(8, 17, 14, 20, ch[4])   # bronze book cover
    c.rect(9, 17, 13, 19, md[6])   # open sunlit pages
    c.vline(11, 17, 19, md[3])     # book spine crease

    # Right arm raised in inspiring gesture (x=20..24, y=11..17)
    c.line(20, 15, 23, 12, md[3])
    c.line(20, 16, 23, 13, md[2])
    c.rect(22, 10, 23, 12, md[5])  # raised bronze hand

    # Sculpted scholar head & academic mortarboard cap (x=13..18, y=5..12)
    c.rect(14, 8, 17, 12, md[3])
    c.vline(14, 8, 11, md[5])      # sunlit brow/cheek
    c.px(15, 9, md[6])
    c.hline(14, 17, 12, md[2])     # beard/chin shadow
    # Diamond mortarboard cap on top (y=5..7, x=11..20)
    c.poly([(11, 6), (15.5, 4.5), (20, 6), (15.5, 7.5)], md[4])
    c.hline(12, 17, 5, md[6])
    c.vline(19, 6, 9, ch[5])       # bronze cap tassel

    c.outline_silhouette(ib[0], 2, 3, 29, 61)
    c.shadow_under(6, 29, 59, 61, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-plz-map (3x3 = 48x48, Class B)
# Covered dark-steel campus directory kiosk displaying a color-coded building map and legend.
# ---------------------------------------------------------------------------
def make_plz_map() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    st = R["steel"]
    nv = R["navy"]
    cr = R["cream"]
    lw = R["lawn"]
    br = R["brick"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    wh = R["white"]
    con = R["concrete"]
    sh = R["asphalt"][0]

    # Concrete anchor pads & twin dark-steel support posts (x=6..9 and x=38..41, y=12..43)
    for px0 in (6, 38):
        c.rect(px0 - 1, 41, px0 + 4, 43, con[3])
        c.hline(px0 - 1, px0 + 4, 41, con[5])
        c.rect(px0, 12, px0 + 3, 41, kr[2])
        c.vline(px0 + 1, 12, 41, kr[4])
        c.vline(px0 + 3, 12, 41, kr[1])

    # Lower steel cross-brace & brochure shelf (x=10..37, y=36..38)
    c.rect(10, 36, 37, 38, kr[2])
    c.hline(10, 37, 36, st[4])

    # Overhanging 3/4 Sloped Dark-Steel Canopy Roof (x=3..44, y=3..13)
    c.poly([(5, 3), (42, 3), (44, 10), (3, 10)], kr[3])
    c.hline(5, 42, 3, kr[5])
    # Standing-seam roof ribs across 3/4 top plane
    for rx in range(8, 41, 6):
        c.line(rx, 4, rx - 1 if rx < 24 else rx + 1, 9, kr[4])
        c.px(rx + 1, 5, kr[2])
    # Front navy university fascia header band (x=3..44, y=10..13)
    c.rect(3, 10, 44, 13, nv[2])
    c.hline(3, 44, 10, st[5])
    # Gold crest emblem + white header bar ("CAMPUS MAP")
    c.rect(14, 11, 16, 12, yl[4])
    for tx in (19, 21, 23, 25, 28, 30, 32):
        c.px(tx, 11, wh[6])
        c.px(tx, 12, wh[4])
    c.hline(6, 41, 14, kr[0])  # deep eave shadow under canopy

    # Illuminated Glass-Fronted Campus Map Cabinet (x=9..38, y=15..35)
    c.rect(9, 15, 38, 35, st[3])
    c.frame(9, 15, 38, 35, st[5])
    # Map cream paper board (x=11..30, y=17..33)
    c.rect(11, 17, 30, 33, cr[5])
    # Green quad lawn blocks on map
    c.rect(12, 18, 19, 24, lw[4])
    c.rect(22, 18, 29, 23, lw[3])
    c.rect(12, 27, 20, 32, lw[4])
    # Campus lake / fountain circle on map
    c.rect(20, 24, 22, 26, tl[4])
    c.px(21, 25, wh[6])
    # Color-coded campus buildings on map
    c.rect(13, 19, 17, 21, br[4])  # Main red-brick hall
    c.rect(24, 19, 28, 22, nv[3])  # Central library
    c.rect(24, 27, 29, 31, bl[4])  # Science center
    c.rect(14, 28, 18, 30, og[4])  # Student union
    # Red "YOU ARE HERE" pin
    c.rect(20, 28, 21, 29, rd[3])
    c.px(20, 28, wh[6])

    # Dark navy legend sidebar (x=31..36, y=17..33)
    c.rect(31, 17, 36, 33, nv[1])
    for ly, col in ((19, br[4]), (22, nv[4]), (25, bl[4]), (28, og[4]), (31, rd[3])):
        c.px(32, ly, col)
        c.hline(34, 35, ly, wh[5])

    # Subtle diagonal glass sheen across map case
    c.line(12, 32, 20, 24, wh[6])
    c.line(13, 32, 21, 24, cr[6])

    c.outline_silhouette(kr[0], 1, 1, 46, 45)
    c.shadow_under(6, 43, 43, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-plz-bnc (3x2 = 48x32, Class B)
# Architectural curved warm-wood and dark-iron campus plaza seating bench.
# ---------------------------------------------------------------------------
def make_plz_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Crescent curve offset dy(x): gentle forward bow at outer wings (x=4..43)
    def curve_dy(x: int) -> int:
        u = (x - 23.5) / 19.5
        return int(round(3.4 * (u * u)))

    # Rear dark cast-iron spine frames at x=7, x=23, x=40
    for fx in (7, 23, 40):
        dy = curve_dy(fx)
        c.rect(fx, 5 + dy, fx + 1, 24 + dy, kr[1])
        c.vline(fx, 5 + dy, 23 + dy, kr[3])

    # Curved backrest warm cedar slats (3 curved horizontal slats, y_base = 5..12)
    for x in range(5, 43):
        dy = curve_dy(x)
        lit = x < 31
        # Top cap rail of backrest (2px 3/4 top thickness)
        c.px(x, 5 + dy, cd[6] if x < 24 else cd[5])
        c.px(x, 6 + dy, cd[4] if lit else cd[3])
        c.px(x, 7 + dy, dw[1])  # gap
        # Mid backrest slat
        c.px(x, 8 + dy, cd[5] if lit else cd[4])
        c.px(x, 9 + dy, fw[3] if lit else cd[2])
        c.px(x, 10 + dy, dw[1])  # gap
        # Lower backrest slat
        c.px(x, 11 + dy, cd[4] if lit else cd[3])
        c.px(x, 12 + dy, cd[2])

    # Deep 3/4 Curved Slatted Seat Plane (y_base = 13..20, x=4..43)
    for x in range(4, 44):
        dy = curve_dy(x)
        lit = x < 32
        c.px(x, 13 + dy, dw[0])  # backrest-to-seat shadow crease
        c.px(x, 14 + dy, cd[5] if lit else cd[4])
        c.px(x, 15 + dy, cd[4] if lit else cd[3])
        c.px(x, 16 + dy, dw[1])  # slat gap
        c.px(x, 17 + dy, cd[6] if x < 26 else cd[5])
        c.px(x, 18 + dy, cd[4] if lit else cd[3])
        c.px(x, 19 + dy, fw[3] if lit else cd[2])
        # Front bullnose lip of bench seat
        c.px(x, 20 + dy, fw[2])
        c.px(x, 21 + dy, dw[1])

    # Cast-iron curved armrests & front legs at left (x=4..6), center (x=23..24), right (x=41..43)
    for lx, has_arm in ((5, True), (23, False), (41, True)):
        dy = curve_dy(lx)
        if has_arm:
            c.rect(lx, 11 + dy, lx + 1, 19 + dy, kr[2])
            c.hline(lx - 1, lx + 1, 11 + dy, kr[5])
            c.px(lx, 12 + dy, kr[4])
        # Front cast-iron leg & flared footpad
        c.rect(lx, 21 + dy, lx + 1, 26 + dy, kr[2])
        c.vline(lx, 21 + dy, 25 + dy, kr[4])
        c.hline(lx - 1, lx + 2, 26 + dy, kr[3])

    c.outline_silhouette(dw[0], 1, 3, 46, 30)
    # Curved ground shadow following crescent footprint
    for x in range(5, 45):
        dy = curve_dy(min(43, max(4, x)))
        c.shadow_under(x, x, 25 + dy, min(30, 27 + dy), sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-plz-lmp (2x4 = 32x64, Class C)
# Tall dark-iron campus lamppost branching into twin glowing warm-glass globe lanterns.
# ---------------------------------------------------------------------------
def make_plz_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Octagonal/elliptical 3/4 heavy cast-iron base plinth (cx=15.5, y=50..59)
    c.ellipse(15.5, 57.5, 6.2, 2.5, kr[1])
    c.ellipse(15.5, 56.8, 5.5, 2.1, kr[3])
    c.rect(12, 50, 19, 56, kr[2])
    c.rect(13, 50, 15, 56, kr[4])
    c.hline(12, 19, 50, kr[5])
    c.hline(13, 18, 53, ch[5])  # brass university heritage band

    # Tapered fluted cast-iron column (x=14..17, y=16..49)
    c.rect(14, 16, 17, 49, kr[2])
    c.vline(14, 16, 49, kr[4])
    c.vline(15, 16, 49, st[4])
    # Decorative mid-post collars & banner crossbar lug
    for cy in (24, 35, 45):
        c.hline(13, 18, cy, kr[4])
        c.px(13, cy, st[5])
        c.hline(13, 18, cy + 1, kr[1])

    # Central finial spire top (x=15..16, y=10..16)
    c.vline(15, 11, 16, kr[4])
    c.vline(16, 11, 16, kr[2])
    c.px(15, 10, ch[6])

    # Twin wrought-iron S-scroll branches (left to x=6, right to x=25, y=15..22)
    c.line(14, 21, 9, 19, kr[3])
    c.line(9, 19, 6, 16, kr[4])
    c.line(17, 21, 22, 19, kr[2])
    c.line(22, 19, 25, 16, kr[3])
    # Ornamental iron scroll curls beneath brackets
    c.px(10, 21, kr[4])
    c.px(11, 22, kr[3])
    c.px(21, 21, kr[3])
    c.px(20, 22, kr[2])

    # Twin lantern pedestals & iron crown caps (left cx=6.5, right cx=24.5)
    for lx in (6, 24):
        c.hline(lx - 2, lx + 3, 15, kr[4])
        c.hline(lx - 1, lx + 2, 16, kr[2])
        # Glass globe shell (filled fully warm after outline)
        c.ellipse(lx + 0.5, 10.5, 4.2, 4.4, og[3])
        # Iron finial dome on top of globe
        c.hline(lx - 1, lx + 2, 6, kr[3])
        c.hline(lx, lx + 1, 5, kr[5])
        c.px(lx, 4, ch[6])

    c.outline_silhouette(kr[0], 0, 2, 31, 61)
    c.shadow_ellipse(16.8, 58.8, 6.8, 2.4, sh)

    # Warm glowing globe lanterns drawn AFTER outline_silhouette
    for lx in (6, 24):
        c.ellipse(lx + 0.5, 10.5, 3.8, 3.9, og[4])
        c.ellipse(lx + 0.3, 10.3, 2.9, 3.0, yl[4])
        c.ellipse(lx + 0.1, 10.0, 2.0, 2.1, yl[5])
        c.rect(lx, 9, lx + 1, 10, wh[6])
        c.px(lx - 1, 9, cr[6])
        # Delicate vertical iron cage ribs over glass
        c.vline(lx - 3, 9, 12, kr[2])
        c.vline(lx + 4, 9, 12, kr[1])

    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-plz-sun (2x2 = 32x32, Class B)
# Decorative bronze armillary sphere sundial monument set on a carved stone plinth.
# ---------------------------------------------------------------------------
def make_plz_sun() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    md = R["midori"]
    sh = R["asphalt"][0]

    # Stepped carved limestone plinth (y=19..29)
    c.rect(7, 26, 24, 28, stn[2])
    c.hline(7, 24, 26, stn[4])
    # Plinth column body (x=9..22, y=19..26)
    c.rect(9, 19, 22, 21, stn[5])  # 3/4 top stone plane
    c.hline(9, 22, 19, cr[5])
    c.rect(10, 22, 21, 25, stn[3])
    c.rect(10, 22, 14, 25, stn[4])
    # Engraved Roman numeral compass plate on plinth top
    c.ellipse(15.5, 20.0, 4.5, 1.5, ch[3])

    # Patina-bronze cradle bracket (y=16..19)
    c.line(12, 17, 15, 19, md[3])
    c.line(19, 17, 16, 19, md[2])
    c.rect(14, 18, 17, 19, ch[4])

    # Bronze & Gilded Brass Armillary Sphere (cx=15.5, cy=10.5)
    # Back verdigris colure ring
    c.ellipse_ring(15.5, 10.5, 5.2, 7.2, md[3], steps=48)
    # Outer sculpted bronze meridian ring
    c.ellipse_ring(15.5, 10.5, 7.8, 7.5, ch[4], steps=64)
    c.ellipse_ring(15.2, 10.2, 7.6, 7.3, ch[6], steps=48)
    # Sunlit top-left arc on outer meridian
    for ang_d in range(190, 285, 8):
        rad = math.radians(ang_d)
        c.px(int(round(15.5 + 7.7 * math.cos(rad))), int(round(10.5 + 7.4 * math.sin(rad))), yl[4])

    # Central brass Earth sphere inside armillary rings
    c.ellipse(15.5, 10.5, 2.2, 2.2, md[4])
    c.px(15, 10, yl[5])

    # Tilted broad equatorial sundial band wrapping across front
    for i in range(48):
        ang = 2.0 * math.pi * i / 48.0
        ex = 15.5 + 8.4 * math.cos(ang)
        ey = 10.5 + 2.8 * math.sin(ang) - 1.5 * math.cos(ang)
        col = yl[4] if math.sin(ang) > 0 else ch[3]
        c.px(int(round(ex)), int(round(ey)), col)
        if math.sin(ang) > 0.2:
            c.px(int(round(ex)), int(round(ey)) + 1, ch[5])

    # Diagonal celestial gnomon arrow shaft piercing from bottom-left (8, 17) to top-right (24, 3)
    c.line(8, 17, 24, 3, yl[5])
    c.line(9, 17, 24, 4, ch[4])
    # Arrowhead top-right & fletching tail bottom-left
    c.hline(22, 24, 3, yl[5])
    c.vline(24, 3, 5, yl[4])
    c.px(8, 16, ch[6])
    c.px(9, 18, ch[5])

    c.outline_silhouette(stn[0], 4, 1, 27, 30)
    c.shadow_under(8, 26, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-plz-flg (2x5 = 32x80, Class C)
# Tall white tapered outdoor flagpole with fluttering navy university crest banner on stone base.
# ---------------------------------------------------------------------------
def make_plz_flg() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    stn = R["stone"]
    con = R["concrete"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Heavy octagonal 3/4 granite monument base (x=4..19, y=65..76)
    c.rect(4, 72, 19, 73, con[4])
    c.hline(4, 19, 72, con[5])
    c.rect(4, 74, 19, 76, con[2])
    c.rect(4, 74, 11, 76, con[3])
    # Upper granite plinth block (x=6..17, y=65..72)
    c.rect(6, 65, 17, 67, stn[5])
    c.hline(6, 17, 65, stn[6])
    c.rect(6, 68, 17, 71, stn[3])
    c.rect(6, 68, 11, 71, stn[4])
    # Bronze pole collar & base flange
    c.ellipse(11.5, 65.5, 3.2, 1.4, ch[4])
    c.hline(10, 13, 64, ch[6])

    # Tall gleaming white tapered flagpole mast (x=10..13 tapering to 11..12, y=6..64)
    c.rect(10, 36, 13, 64, cw[3])
    c.vline(10, 36, 64, wh[6])
    c.vline(11, 36, 64, cw[5])
    c.vline(13, 36, 64, cw[1])

    c.rect(11, 6, 12, 35, cw[4])
    c.vline(11, 6, 35, wh[6])
    c.vline(12, 6, 35, cw[2])
    # Halyard rope & cleat at y=50..56
    c.vline(13, 25, 54, cw[4])
    c.hline(13, 14, 53, cw[5])
    c.px(14, 54, cw[2])

    # Gilded brass ball finial at pole summit (y=3..5)
    c.rect(10, 3, 13, 5, yl[3])
    c.rect(10, 3, 12, 4, yl[5])
    c.px(11, 3, wh[6])

    # Fluttering Navy University Crest Banner (x=13..29, y=8..25)
    for x in range(13, 30):
        u = (x - 13) / 16.0
        wave = int(round(1.8 * math.sin(u * math.pi * 2.1)))
        taper = int(round(1.5 * u))
        yt = 8 + wave + (taper // 2)
        yb = 24 + wave - (taper // 2)
        fold_shade = math.cos(u * math.pi * 2.1)
        body_col = nv[3] if fold_shade > 0.25 else (nv[2] if fold_shade > -0.3 else nv[1])
        c.vline(x, yt, yb, body_col)
        # Gold top & bottom flag trim borders
        c.px(x, yt, yl[4] if fold_shade >= 0 else yl[2])
        c.px(x, yb, yl[3] if fold_shade >= 0 else yl[1])
        if x == 29:
            c.vline(x, yt, yb, yl[4])

    # University shield & open-book gold/white crest in center of banner (x=17..23, y=12..20)
    c.poly([(17, 13), (23, 13), (23, 17), (20, 20), (17, 17)], yl[4])
    c.poly([(18, 14), (22, 14), (22, 17), (20, 19), (18, 17)], bl[3])
    # Open white book & gold star inside shield
    c.rect(19, 15, 21, 16, wh[6])
    c.px(20, 14, yl[5])
    # Grommets tying flag to halyard
    c.px(13, 9, wh[6])
    c.px(13, 23, wh[6])

    c.outline_silhouette(con[0], 2, 1, 31, 78)
    c.shadow_under(6, 22, 76, 78, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-plz-pgl (4x3 = 64x48, Class C)
# Timber campus courtyard pergola trellis draped with cascading lavender wisteria blossoms.
# ---------------------------------------------------------------------------
def make_plz_pgl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    stn = R["stone"]
    fl = R["foliage"]
    pk = R["pink"]
    kn = R["kinari"]
    wh = R["white"]
    ink = R["ink"]
    sh = R["asphalt"][0]

    # Recessed back cedar posts & stone plinths (3/4 depth: x=11..13, x=50..52, y=13..37)
    for bx in (11, 50):
        c.rect(bx - 1, 35, bx + 3, 37, stn[2])
        c.hline(bx - 1, bx + 3, 35, stn[4])
        c.rect(bx, 13, bx + 2, 34, wd[2])
        c.vline(bx, 13, 34, wd[4])
        # Twining woody wisteria vine climbing rear post
        for vy in range(18, 34, 4):
            c.px(bx + 1, vy, dw[2])
            c.px(bx + 2, vy + 1, fl[2])

    # Back longitudinal support beam (x=5..58, y=10..12)
    c.rect(5, 10, 58, 12, wd[2])
    c.hline(5, 58, 10, cd[4])

    # 3/4 Overhead Timber Trellis Rafters & Purlins (y=5..18, x=3..60)
    # Cross purlins across top plane
    for py in (7, 11, 15):
        c.hline(4, 59, py, wd[3])
        c.hline(4, 59, py + 1, dw[2])
    # 9 main front-to-back 3/4 rafters with notched decorative tails
    for rx in range(6, 59, 6):
        c.rect(rx, 5, rx + 2, 19, cd[3])
        c.vline(rx, 5, 18, cd[5])
        c.hline(rx, rx + 2, 5, cd[6])
        c.px(rx + 1, 19, dw[1])

    # Front main longitudinal cedar beam (x=3..60, y=16..18)
    c.rect(3, 16, 60, 18, cd[3])
    c.hline(3, 60, 16, cd[5])
    c.hline(3, 60, 18, dw[1])
    # Chamfered rafter tail ends left & right
    c.rect(2, 16, 3, 17, cd[4])
    c.rect(60, 16, 61, 17, cd[2])

    # Front timber columns & carved stone foot pedestals (x=6..9 and x=54..57, y=19..43)
    for fx in (6, 54):
        # Diagonal knee braces under front beam
        c.line(fx + 3, 22, fx + 7, 18, cd[4])
        c.line(fx, 22, fx - 3 if fx > 20 else fx + 6, 18, cd[3])
        # Cedar post shaft
        c.rect(fx, 19, fx + 3, 40, cd[3])
        c.vline(fx, 19, 40, cd[5])
        c.vline(fx + 1, 19, 40, cd[4])
        c.vline(fx + 3, 19, 40, wd[2])
        # Twisting woody vine wrapping front posts
        for vy in range(21, 39, 5):
            c.hline(fx, fx + 2, vy, wd[3])
            c.px(fx + 2, vy + 1, dw[2])
            c.px(fx - 1, vy + 1, fl[3])
            c.px(fx + 3, vy + 2, fl[2])
        # Stone column base plinth (y=40..43)
        c.rect(fx - 1, 40, fx + 4, 41, stn[5])
        c.rect(fx - 1, 42, fx + 4, 43, stn[3])

    # Multi-lobed organic wisteria foliage clumps sprawling across the trellis canopy (NO smooth ovals!)
    leaf_cols = [fl[0], fl[1], fl[2], fl[4], fl[5], fl[6]]
    canopy_clumps = [
        (14.0, 9.5, 6.5, 4.2, 3),
        (23.5, 8.0, 7.2, 4.5, 7),
        (33.0, 10.0, 7.8, 4.4, 11),
        (43.0, 8.5, 6.8, 4.2, 15),
        (50.5, 11.0, 5.8, 3.8, 19),
        (19.0, 14.0, 6.2, 3.6, 23),
        (38.5, 13.8, 6.6, 3.8, 29),
    ]
    for cx, cy, rx, ry, sd in canopy_clumps:
        draw_organic_clump(c, cx, cy, rx, ry, leaf_cols, seed=sd, spikiness=0.32)

    # Irregular multi-lobed blossom clusters on top canopy + cascading pendulous wisteria racemes!
    blossom_cols = [ink[1], pk[1], pk[2], pk[3], pk[4], pk[5]]
    for bx, by, brx, bry, sd in ((16, 11, 4.5, 3.0, 5), (27, 10, 5.0, 3.2, 9), (41, 11, 4.8, 3.0, 13), (49, 13, 4.0, 2.8, 17)):
        draw_organic_clump(c, bx, by, brx, bry, blossom_cols, seed=sd, spikiness=0.34)

    # Cascading tapered wisteria flower racemes hanging below front & inner trellis beams (y=17..30)
    racemes = [
        (12, 17, 9), (15, 16, 11), (18, 18, 7), (22, 17, 12), (25, 18, 8),
        (29, 17, 10), (33, 17, 12), (36, 18, 8), (40, 17, 11), (44, 17, 9),
        (47, 18, 7), (51, 17, 10),
    ]
    for rx, ry0, rlen in racemes:
        # Leafy calyx cap at top of flower raceme
        c.px(rx, ry0, fl[4])
        c.px(rx - 1, ry0, fl[2])
        c.px(rx + 1, ry0, fl[5])
        for dy in range(1, rlen + 1):
            y = ry0 + dy
            t = dy / rlen
            # Clustered florets wider at top, tapering to delicate bud tip
            if t < 0.45:
                c.px(rx - 1, y, pk[4] if dy % 2 == 0 else pk[3])
                c.px(rx, y, pk[5] if dy <= 3 else pk[3])
                c.px(rx + 1, y, pk[2] if dy % 2 == 0 else ink[2])
            elif t < 0.80:
                jit = -1 if (dy + rx) % 3 == 0 else 0
                c.px(rx + jit, y, pk[4] if dy % 2 == 1 else pk[3])
                c.px(rx + jit + 1, y, pk[2])
            else:
                c.px(rx, y, pk[5] if dy == rlen else kn[4])
        # Sunlit petal sparkle near top of raceme
        c.px(rx - 1, ry0 + 2, wh[5])

    c.outline_silhouette(dw[0], 1, 2, 62, 45)
    c.shadow_under(6, 12, 43, 45, sh)
    c.shadow_under(50, 59, 43, 45, sh)
    c.shadow_under(12, 51, 37, 38, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-plz-bin (2x2 = 32x32, Class B)
# Outdoor campus waste and recycling station clad in vertical cedar wood slats.
# ---------------------------------------------------------------------------
def make_plz_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    cd = R["cedar"]
    dw = R["darkwood"]
    bl = R["blue"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Twin-bin 3/4 dark-steel top hood plane (x=4..27, y=5..12)
    c.rect(4, 5, 27, 11, kr[3])
    c.hline(4, 27, 5, kr[5])
    c.vline(4, 5, 11, kr[4])
    # Center divider ridge on top lid
    c.vline(15, 5, 12, kr[1])
    c.vline(16, 5, 12, kr[4])
    # Left General Waste disposal chute (x=7..13, y=7..9)
    c.rect(6, 6, 14, 10, st[4])
    c.rect(7, 7, 13, 9, kr[0])
    # Right Blue Recycling disposal chute (x=18..24, y=7..9)
    c.rect(17, 6, 25, 10, bl[4])
    c.hline(17, 25, 6, bl[5])
    c.rect(18, 7, 24, 9, kr[0])
    # Front steel hood overhang lip (y=12..13)
    c.hline(4, 27, 12, st[4])
    c.hline(4, 27, 13, kr[0])

    # Front Elevation Clad in Vertical Cedar Wood Louver Slats (x=5..26, y=14..26)
    c.rect(5, 14, 26, 26, dw[1])
    for sx in range(6, 26, 2):
        if sx in (15, 16):
            continue
        col = cd[5] if sx < 13 else (cd[4] if sx < 21 else cd[3])
        c.vline(sx, 14, 26, col)
        c.px(sx, 14, cd[2])  # top eave shadow under hood
    # Central steel frame mullion & outer corner steel channels
    c.vline(5, 14, 26, kr[3])
    c.rect(15, 14, 16, 26, kr[2])
    c.vline(26, 14, 26, kr[1])

    # Crisp graphic waste & recycling signage plates (y=16..21)
    # Left dark waste icon plaque (x=8..13, y=16..21)
    c.rect(8, 16, 13, 21, kr[2])
    c.rect(10, 18, 11, 20, wh[5])
    c.px(9, 17, wh[6])
    # Right green/blue recycling icon plaque (x=18..23, y=16..21)
    c.rect(18, 16, 23, 21, gr[2])
    c.px(20, 17, wh[6])
    c.px(21, 17, gr[5])
    c.px(19, 19, wh[6])
    c.px(22, 19, wh[5])
    c.hline(20, 21, 20, gr[5])

    # Recessed dark steel plinth & leveling feet (y=27..28)
    c.rect(5, 27, 26, 27, kr[1])
    c.rect(6, 28, 9, 28, kr[3])
    c.rect(22, 28, 25, 28, kr[2])

    c.outline_silhouette(kr[0], 2, 3, 29, 30)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-plz-med (4x3 = 64x48, Class C, decal=True)
# Flat circular granite plaza inlay medallion featuring an engraved gold-and-navy campus seal.
# ---------------------------------------------------------------------------
def make_plz_med() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    pv = R["pavement"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]

    # Flat flush ground decal (NO vertical plinth wall, NO cast drop shadow!)
    cx, cy = 31.5, 23.5
    # Outer granite curb ring (rx=28.5, ry=19.8)
    c.ellipse(cx, cy, 28.5, 19.8, pv[1])
    c.ellipse(cx, cy, 27.5, 19.0, stn[3])
    # Radial granite wedge joint lines across outer granite ring
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        x0 = int(round(cx + 21.0 * math.cos(ang)))
        y0 = int(round(cy + 14.5 * math.sin(ang)))
        x1 = int(round(cx + 27.2 * math.cos(ang)))
        y1 = int(round(cy + 18.8 * math.sin(ang)))
        c.line(x0, y0, x1, y1, pv[2])
        # Subtle alternating granite block shading
        mx = int(round(cx + 24.5 * math.cos(ang + 0.19)))
        my = int(round(cy + 16.8 * math.sin(ang + 0.19)))
        c.px(mx, my, stn[4] if i % 2 == 0 else stn[2])

    # Outer inlaid brass/gold ring + deep navy university motto band
    c.ellipse(cx, cy, 22.8, 15.8, ch[5])
    c.ellipse(cx, cy, 21.6, 14.9, nv[1])
    c.ellipse(cx, cy, 20.8, 14.3, nv[2])
    # 12 engraved gold star/laurel studs around the navy seal ring
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        sx = int(round(cx + 18.6 * math.cos(ang)))
        sy = int(round(cy + 12.8 * math.sin(ang)))
        c.px(sx, sy, yl[4])
        if i % 3 == 0:
            c.px(sx + (1 if sx < cx else -1), sy, ch[6])

    # Inner gold bezel & polished pale limestone central field
    c.ellipse(cx, cy, 16.2, 11.2, yl[3])
    c.ellipse(cx, cy, 15.0, 10.3, cr[3])
    c.ellipse(cx, cy, 13.8, 9.4, cr[4])

    # Compass rose cardinal points behind shield
    c.vline(31, 14, 33, ch[5])
    c.vline(32, 14, 33, ch[4])
    c.hline(18, 45, 23, ch[5])
    c.hline(18, 45, 24, ch[4])

    # Central Engraved Heraldic University Shield (x=24..39, y=17..30)
    c.poly([(24, 17), (39, 17), (39, 25), (31.5, 30.5), (24, 25)], yl[3])
    c.poly([(25, 18), (38, 18), (38, 24.5), (31.5, 29.5), (25, 24.5)], nv[2])
    # Upper shield chief band in royal blue + 3 gold stars
    c.rect(26, 19, 37, 21, bl[3])
    for sx in (28, 31, 35):
        c.px(sx, 20, yl[5])
    c.hline(25, 38, 22, yl[4])
    # Engraved open book & torch emblem in lower shield
    c.rect(28, 23, 35, 26, cr[5])
    c.rect(29, 23, 31, 25, wh[5])
    c.vline(31, 23, 26, nv[2])
    c.vline(32, 23, 26, ch[5])
    c.hline(30, 33, 28, yl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-plz-fnt", 4, 4, "Class C", make_plz_fnt),
    ("mc-w03-plz-st", 2, 4, "Class C", make_plz_st),
    ("mc-w03-plz-map", 3, 3, "Class B", make_plz_map),
    ("mc-w03-plz-bnc", 3, 2, "Class B", make_plz_bnc),
    ("mc-w03-plz-lmp", 2, 4, "Class C", make_plz_lmp),
    ("mc-w03-plz-sun", 2, 2, "Class B", make_plz_sun),
    ("mc-w03-plz-flg", 2, 5, "Class C", make_plz_flg),
    ("mc-w03-plz-pgl", 4, 3, "Class C", make_plz_pgl),
    ("mc-w03-plz-bin", 2, 2, "Class B", make_plz_bin),
    ("mc-w03-plz-med", 4, 3, "Class C (decal)", make_plz_med),
]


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
    cell_w, cell_h = 360, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b01 Central Quad & Plaza (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: failed objectgen_v2 verify: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
