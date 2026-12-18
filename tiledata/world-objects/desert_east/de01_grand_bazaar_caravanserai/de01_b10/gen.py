#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b10.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b10
Title: 사막 도시 아치 가로등·타일 벤치·분수·이정표·그늘막 (10)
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

BATCH_NAME = "de01_b10"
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
# 1. de-w01-str-lmp (2x4 = 32x64, Class A)
# Curved wrought-iron Moorish streetlamp suspending a glowing amber hexagonal lantern.
# ---------------------------------------------------------------------------
def make_str_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    ku = R["kuro"]
    yl = R["yellow"]
    orng = R["orange"]
    wh = R["white"]

    c.shadow_ellipse(10, 60, 7.0, 2.2, st[0])

    # Carved sandstone & teal-tile pedestal base (x=5..15, y=49..60)
    c.chamfer_rect(5, 49, 15, 59, 2, st[2])
    c.chamfer_rect(6, 49, 14, 53, 1, cr[4])
    c.hline(7, 13, 49, cr[5])
    c.rect(6, 54, 14, 58, cr[3])
    c.hline(7, 13, 56, tl[3])
    c.px(8, 56, tl[5])

    # Tall wrought-iron lamp column with brass collars (x=9..11, y=11..49)
    c.rect(9, 11, 11, 49, ku[2])
    c.vline(9, 11, 49, ku[5])
    for ry in (18, 32, 46):
        c.hline(8, 12, ry, yl[4])
    c.ellipse(10, 10, 1.8, 1.8, yl[4])

    # Curved Moorish wrought-iron arch neck & arabesque scroll (x=11..24, y=5..16)
    arch_pts = [(11, 12), (14, 7), (19, 5), (23, 8), (23, 13)]
    for i in range(len(arch_pts) - 1):
        x0, y0 = arch_pts[i]
        x1, y1 = arch_pts[i + 1]
        c.line(x0, y0, x1, y1, ku[5])
        c.line(x0, y0 + 1, x1, y1 + 1, ku[2])
    # Arabesque curl brace under arch
    c.line(12, 17, 17, 10, ku[4])
    c.ellipse_ring(16, 13, 2.0, 2.0, ku[4])

    # Suspended hexagonal Moorish brass & amber lantern (cx=23, y=13..29)
    c.vline(23, 13, 15, yl[4])
    # Onion-dome lantern cap
    c.poly([(19, 18), (27, 18), (25, 15), (21, 15)], ku[3])
    c.hline(20, 26, 17, yl[4])
    # Hexagonal glass cage body
    c.poly([(19, 19), (27, 19), (26, 26), (20, 26)], orng[3])
    c.vline(19, 19, 25, ku[3])
    c.vline(23, 19, 26, ku[3])
    c.vline(27, 19, 25, ku[2])
    # Lower brass finial drop
    c.hline(20, 26, 27, yl[4])
    c.vline(23, 28, 30, yl[4])

    c.outline_silhouette(ink)

    # Warm glowing amber/gold/white lantern light AFTER outline
    for lx in (20, 21, 22, 24, 25, 26):
        c.vline(lx, 20, 25, yl[4] if lx in (20, 26) else yl[5])
    c.px(21, 22, wh[6])
    c.px(24, 22, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-str-bnc (3x2 = 48x32, Class B)
# Sunlit carved sandstone plaza bench inlaid with turquoise-and-white geometric tilework.
# ---------------------------------------------------------------------------
def make_str_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    wh = R["white"]
    yl = R["yellow"]

    c.shadow_under(5, 43, 27, 29, st[0])

    # Three carved sandstone bracket legs (y=20..27)
    for lx in (6, 22, 38):
        c.rect(lx, 20, lx + 3, 27, st[3])
        c.vline(lx, 20, 27, cr[4])
        c.hline(lx - 1, lx + 4, 27, st[2])

    # Low stepped sandstone backrest with mosaic tile frieze (x=5..42, y=6..14)
    c.chamfer_rect(5, 6, 42, 14, 2, st[2])
    c.rect(7, 6, 40, 8, cr[5])
    c.hline(8, 39, 6, cr[6])
    c.rect(6, 9, 41, 13, tl[3])
    for tx in range(8, 40, 4):
        c.px(tx, 11, wh[6])
        c.px(tx + 1, 10, tl[5])
        c.px(tx + 2, 11, yl[4])
        c.px(tx + 1, 12, wh[5])

    # Sunlit sandstone bench seat top plane (x=4..43, y=14..19) + carved front molding (y=20..21)
    c.chamfer_rect(4, 14, 43, 21, 1, st[2])
    c.rect(5, 14, 42, 18, cr[4])
    c.hline(5, 42, 14, cr[6])
    # Subtle inlaid turquoise & white tile runner along center of seat
    for tx in range(8, 40, 2):
        c.px(tx, 16, tl[4] if (tx // 2) % 2 == 0 else wh[6])
    # Front molding & carved sandstone armrests on ends (x=4..6, x=41..43, y=11..19)
    c.rect(5, 19, 42, 20, cr[3])
    for ax in (4, 41):
        c.rect(ax, 11, ax + 2, 19, cr[4])
        c.hline(ax, ax + 2, 11, cr[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-str-fnt (3x3 = 48x48, Class A)
# Tiled horseshoe-arch sandstone street drinking fountain pouring cool clear water.
# ---------------------------------------------------------------------------
def make_str_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]

    c.shadow_under(6, 42, 43, 44, st[0])

    # Stepped sandstone architectural fountain wall with visible 3/4 top cornice (x=6..41, y=4..38)
    c.poly([(6, 8), (41, 8), (38, 4), (9, 4)], cr[5])
    c.hline(9, 38, 4, cr[6])
    c.rect(6, 8, 41, 37, cr[3])
    c.vline(7, 8, 36, cr[5])
    c.hline(6, 41, 8, cr[6])
    # Flanking carved sandstone pilasters
    c.rect(7, 10, 10, 34, cr[4])
    c.rect(37, 10, 40, 34, st[3])

    # Iconic Moorish HORSESHOE ARCH mosaic recess (cx=23.5, cy=18)
    # Spandrel mosaic frame (x=12..35, y=10..29)
    c.rect(12, 10, 35, 29, tl[3])
    c.frame(12, 10, 35, 29, yl[4])
    c.px(14, 12, yl[5])
    c.px(33, 12, yl[5])
    # Horseshoe arch: wide circular bulb (rx=9.5, ry=7.5 at cy=18) pinching inward at y=23..26, then straight jambs!
    c.ellipse(23.5, 18.0, 9.2, 7.2, cr[5])
    c.ellipse(23.5, 18.2, 7.6, 5.8, nv[2])
    # Pinched horseshoe waist & lower niche (x=18..29, y=22..29)
    c.rect(17, 23, 30, 29, nv[2])
    c.vline(17, 23, 29, yl[4])
    c.vline(30, 23, 29, yl[4])
    # Mosaic radial star pattern inside deep blue horseshoe tympanum
    for mx, my in ((20, 16), (27, 16), (23, 14), (24, 14), (19, 19), (28, 19)):
        c.px(mx, my, tl[5])
    c.hline(22, 25, 18, yl[4])

    # Brass rosette & lion-head spout pouring water stream (cx=23.5, y=22..33)
    c.ellipse(23.5, 23, 2.2, 2.2, yl[4])
    c.px(23, 23, yl[5])
    c.vline(23, 24, 33, gl[5])
    c.vline(24, 24, 33, wh[6])

    # Projecting 3/4 half-octagonal sandstone & turquoise-tiled catch basin (x=9..38, y=29..43)
    c.chamfer_rect(9, 29, 38, 43, 4, st[2])
    c.chamfer_rect(9, 29, 38, 36, 4, cr[5])
    # Front stone faces of basin
    c.chamfer_rect(10, 37, 37, 42, 3, cr[3])
    for tx in range(14, 34, 3):
        c.px(tx, 39, tl[3])
        c.px(tx + 1, 39, yl[4])
    # Shimmering cool clear water pool inside basin top plane (x=12..35, y=30..35)
    c.chamfer_rect(12, 30, 35, 35, 3, tl[3])
    c.chamfer_rect(14, 31, 33, 34, 2, gl[5])

    # Chained brass drinking cup resting on right basin coping
    c.rect(35, 28, 36, 30, yl[4])
    c.px(35, 28, yl[5])

    c.outline_silhouette(ink)

    # Post-outline water splash & surface sparkles
    c.hline(22, 25, 33, wh[6])
    c.px(18, 32, wh[6])
    c.px(29, 33, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-str-plt (2x3 = 32x48, Class A)
# Carved sandstone street planter bursting with bright crimson-pink desert bougainvillea.
# ---------------------------------------------------------------------------
def make_str_plt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    yl = R["yellow"]
    so = R["soil"]
    cd = R["cedar"]
    fl = R["foliage"]
    pk = R["pink"]
    rd = R["red"]
    wh = R["white"]

    c.shadow_under(6, 26, 43, 44, st[0])

    # Carved sandstone 3/4 planter box (x=6..25, y=26..43)
    c.chamfer_rect(6, 26, 25, 43, 1, st[2])
    # Top stone coping rim & rich dark soil bed (y=26..31)
    c.rect(6, 26, 25, 31, cr[4])
    c.hline(6, 25, 26, cr[6])
    c.rect(8, 27, 23, 30, so[2])
    # Front carved sandstone elevation inlaid with turquoise tile diamond (y=32..42)
    c.rect(7, 32, 24, 42, cr[3])
    c.vline(7, 32, 42, cr[5])
    c.frame(10, 34, 21, 40, st[2])
    c.rect(12, 35, 19, 39, tl[3])
    c.px(15, 37, yl[5])
    c.px(16, 37, wh[6])

    # Woody desert bougainvillea trunks rising from soil (y=18..29)
    c.line(14, 28, 12, 18, cd[3])
    c.line(15, 28, 16, 16, cd[4])
    c.line(17, 28, 20, 19, cd[2])

    # Lush deep-green foliage canopy crown (cx=15.5, y=6..28)
    leaf_blobs = (
        (15, 16, 9.0, 8.5, fl[2]),
        (13, 14, 7.5, 7.0, fl[3]),
        (18, 18, 7.0, 6.0, fl[2]),
        (11, 21, 5.5, 4.5, fl[3]),
        (14, 11, 6.0, 5.0, fl[4]),
    )
    for bx, by, rx, ry, lcol in leaf_blobs:
        c.ellipse(bx, by, rx, ry, lcol)

    # Bursting clusters of crimson-magenta-pink bougainvillea bracts + cascading vine over left rim
    blooms = (
        (12, 9, 3.2, 2.4, pk[3], pk[5]),
        (18, 10, 3.4, 2.5, rd[3], pk[4]),
        (9, 15, 3.5, 2.8, pk[3], pk[5]),
        (16, 15, 3.8, 2.8, pk[2], pk[4]),
        (22, 16, 3.0, 2.5, rd[3], pk[4]),
        (12, 20, 3.4, 2.6, pk[3], pk[5]),
        (19, 21, 3.2, 2.4, rd[2], pk[3]),
        (9, 26, 2.6, 2.4, pk[3], pk[5]),
        (8, 30, 2.0, 2.0, pk[2], pk[4]),
    )
    for bx, by, rx, ry, c_main, c_hi in blooms:
        c.ellipse(bx, by, rx, ry, c_main)
        c.ellipse(bx - 0.6, by - 0.5, rx * 0.55, ry * 0.55, c_hi)
        c.px(int(bx), int(by), wh[6] if int(bx + by) % 2 == 0 else yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-str-sgn (2x3 = 32x48, Class A)
# Weathered cedar plaza signpost pointing toward Grand Bazaar, Palace, and Oasis.
# ---------------------------------------------------------------------------
def make_str_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    yl = R["yellow"]

    c.shadow_ellipse(15, 44, 8.0, 2.2, st[0])

    # Carved sandstone & teal-tile plaza cairn base (x=9..20, y=35..44)
    c.chamfer_rect(9, 35, 20, 43, 1, st[2])
    c.rect(10, 35, 19, 38, cr[4])
    c.hline(10, 19, 35, cr[5])
    c.rect(10, 39, 19, 42, cr[3])
    c.hline(11, 18, 40, tl[3])

    # Weathered cedar central post (x=13..16, y=5..36) + brass onion-dome finial (y=3..6)
    c.rect(13, 6, 16, 36, wd[3])
    c.vline(13, 6, 36, cd[4])
    c.vline(14, 6, 36, cd[5])
    c.ellipse(14.5, 5, 2.0, 1.8, yl[4])
    c.px(14, 3, yl[5])

    # Top arrow plank pointing RIGHT ("Palace" - crimson & gold tip, x=11..27, y=9..14)
    c.poly([(11, 9), (24, 9), (27, 11.5), (24, 14), (11, 14)], cd[4])
    c.hline(11, 24, 9, cd[6])
    c.poly([(22, 9), (24, 9), (27, 11.5), (24, 14), (22, 14)], rd[3])
    c.hline(13, 20, 11, wd[1])
    c.px(23, 11, yl[5])

    # Middle arrow plank pointing LEFT ("Oasis" - turquoise accent tip, x=4..19, y=16..21)
    c.poly([(7, 16), (19, 16), (19, 21), (7, 21), (4, 18.5)], cd[3])
    c.hline(7, 19, 16, cd[5])
    c.poly([(7, 16), (9, 16), (9, 21), (7, 21), (4, 18.5)], tl[3])
    c.hline(11, 17, 18, wd[1])
    c.px(7, 18, tl[5])

    # Lower arrow plank pointing RIGHT-FORWARD ("Grand Bazaar" - saffron gold emblem + tiny brass bell, x=10..26, y=23..28)
    c.poly([(10, 23), (23, 23), (26, 25.5), (23, 28), (10, 28)], cd[4])
    c.hline(10, 23, 23, cd[6])
    c.rect(11, 24, 13, 27, yl[4])
    c.hline(15, 22, 25, wd[1])
    # Tiny brass bazaar bell hanging under lower sign tip
    c.px(23, 29, yl[4])
    c.rect(22, 30, 24, 31, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-str-brd (3x3 = 48x48, Class A)
# Sandstone-and-tile horseshoe-arch town bulletin board pinned with royal decrees.
# ---------------------------------------------------------------------------
def make_str_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    rd = R["red"]
    cd = R["cedar"]
    wd = R["wood"]

    c.shadow_under(5, 43, 43, 44, st[0])

    # Stepped sandstone plaza plinth base (x=5..42, y=36..43)
    c.chamfer_rect(5, 36, 42, 43, 1, st[2])
    c.rect(6, 36, 41, 39, cr[4])
    c.hline(6, 41, 36, cr[5])
    c.rect(6, 40, 41, 42, st[3])

    # Twin sandstone & cedar side pillars + horseshoe-arch mosaic canopy hood (x=6..41, y=4..36)
    c.poly([(6, 10), (41, 10), (38, 4), (9, 4)], tl[3])
    for sx in range(9, 39, 3):
        c.vline(sx, 4, 9, tl[4] if (sx // 3) % 2 == 0 else tl[2])
    c.hline(9, 38, 4, tl[5])
    c.hline(6, 41, 10, yl[4])

    # Main sandstone surround frame
    c.rect(7, 11, 40, 36, cr[3])
    c.vline(7, 11, 36, cr[5])

    # Horseshoe-arch mosaic border framing the recessed cedar noticeboard (cx=23.5, cy=18)
    c.ellipse(23.5, 18.0, 13.5, 6.8, tl[3])
    c.ellipse_ring(23.5, 18.0, 13.5, 6.8, yl[4])
    # Recessed dark cedar bulletin board interior (x=11..36, y=15..34)
    c.ellipse(23.5, 18.5, 11.5, 5.2, wd[2])
    c.rect(12, 18, 35, 34, wd[2])
    c.frame(12, 19, 35, 34, cd[3])

    # Pinned parchment royal decrees & market notices!
    # 1. Center-left large royal decree with navy-gold header & crimson wax seal (x=14..23, y=17..29)
    c.rect(14, 17, 23, 29, cr[5])
    c.rect(14, 17, 23, 19, nv[3])
    c.hline(15, 22, 18, yl[4])
    for ly in (21, 23, 25):
        c.hline(15, 21, ly, wd[2])
    c.rect(20, 27, 21, 28, rd[3])
    c.px(20, 27, rd[4])

    # 2. Top-right notice scroll with brass pin (x=25..33, y=18..25)
    c.rect(25, 18, 33, 25, kn[5])
    c.px(29, 18, yl[5])
    c.hline(26, 32, 20, rd[3])
    c.hline(26, 31, 22, wd[2])

    # 3. Bottom-right small notice (x=26..33, y=27..32)
    c.rect(26, 27, 33, 32, cr[4])
    c.px(29, 27, rd[4])
    c.hline(27, 32, 29, wd[2])
    c.hline(27, 31, 31, wd[2])

    # 4. Bottom-left small caravan tariff tag (x=15..20, y=30..33)
    c.rect(15, 30, 20, 33, cr[6])
    c.hline(16, 19, 31, tl[3])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-str-urn (2x3 = 32x48, Class A)
# Tall glazed terracotta-and-teal street urn accented with brass rim handles.
# ---------------------------------------------------------------------------
def make_str_urn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    br = R["brick"]
    rt = R["rooftile"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]

    c.shadow_ellipse(16, 44, 10.5, 2.4, st[0])

    # Square carved sandstone plaza plinth (x=6..25, y=37..43)
    c.chamfer_rect(6, 37, 25, 43, 1, st[2])
    c.rect(7, 37, 24, 39, cr[4])
    c.hline(7, 24, 37, cr[5])
    c.rect(7, 40, 24, 42, cr[3])

    # Monumental amphora street urn foot & lower terracotta belly (cx=15.5, y=14..38)
    c.ellipse(15.5, 36.5, 5.5, 2.0, br[2])
    c.rect(12, 33, 19, 36, br[3])
    c.ellipse(15.5, 23.0, 8.8, 10.5, br[3])
    c.ellipse(14.5, 22.0, 6.8, 8.8, br[4])
    c.ellipse(13.2, 20.0, 3.8, 5.5, br[6])

    # Glazed Persian turquoise, white & gold geometric bands across wide shoulder (y=16..25)
    for y in range(16, 26):
        # Compute urn width at y
        dy = (y - 23.0) / 10.5
        rx_y = int(round(8.6 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        x0, x1 = 15 - rx_y + 1, 16 + rx_y - 1
        if y in (16, 25):
            c.hline(x0, x1, y, yl[4])
        elif y in (17, 24):
            c.hline(x0, x1, y, tl[2])
        else:
            for x in range(x0, x1 + 1):
                if y == 20 and (x % 3 == 0):
                    c.px(x, y, wh[6])
                elif y == 21 and ((x + 1) % 3 == 0):
                    c.px(x, y, yl[5])
                else:
                    c.px(x, y, tl[4] if x < 16 else tl[3])

    # Flared urn neck & 3/4 elliptical brass-rimmed mouth (cx=15.5, y=5..15)
    c.rect(12, 9, 19, 15, tl[3])
    c.rect(12, 9, 15, 15, tl[4])
    c.ellipse(15.5, 7.5, 5.6, 2.3, yl[4])
    c.ellipse(15.5, 7.5, 4.2, 1.4, br[0])
    c.px(12, 7, yl[5])

    # Twin scrolled hammered brass S-curve handles flanking neck & shoulder (y=9..20)
    for side in (-1, 1):
        hx = 15.5 + side * 7.5
        c.ellipse_ring(hx, 14, 2.2, 4.5, yl[4] if side < 0 else rt[5])
        c.px(int(round(hx)), 10, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-str-arc (4x4 = 64x64, Class A)
# Sunlit timber-and-sandstone bazaar lane arch draped with colorful woven shade cloth.
# ---------------------------------------------------------------------------
def make_str_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    yl = R["yellow"]
    orng = R["orange"]

    # Ground contact shadows ONLY under left & right piers (center lane x=17..46 stays cleanly open!)
    c.shadow_under(4, 16, 58, 60, st[0])
    c.shadow_under(47, 59, 58, 60, st[0])

    # Left & right carved sandstone pier bases (x=4..15 and x=48..59, y=38..58)
    for px0 in (4, 48):
        px1 = px0 + 11
        c.chamfer_rect(px0, 38, px1, 58, 1, st[2])
        c.rect(px0 + 1, 38, px1 - 1, 42, cr[5])
        c.hline(px0 + 1, px1 - 1, 38, cr[6])
        c.rect(px0 + 1, 43, px1 - 1, 57, cr[3])
        c.vline(px0 + 1, 43, 57, cr[5])
        # Inlaid turquoise & gold mosaic band on stone pier
        c.rect(px0 + 1, 48, px1 - 1, 50, tl[3])
        for tx in range(px0 + 2, px1 - 1, 3):
            c.px(tx, 49, yl[4])
            c.px(tx + 1, 48, tl[5])

    # Upper carved cedar timber posts & corbelled Moorish arch spandrels (y=15..38)
    for px0 in (6, 50):
        c.rect(px0, 15, px0 + 7, 38, wd[2])
        c.rect(px0 + 1, 15, px0 + 5, 38, cd[4])
        c.vline(px0 + 1, 15, 38, cd[6])

    # Overhead arch beam & Moorish cusped spandrel brackets spanning x=6..57, y=15..29
    c.rect(6, 15, 57, 20, wd[2])
    c.rect(7, 15, 56, 18, cd[4])
    # Left & right curved arch spandrels leaving a tall horseshoe/pointed opening (x=14..49)
    c.poly([(13, 20), (25, 20), (17, 24), (13, 31)], cd[3])
    c.poly([(38, 20), (50, 20), (50, 31), (46, 24)], cd[3])
    c.line(13, 31, 25, 20, yl[4])
    c.line(50, 31, 38, 20, yl[4])

    # Small hanging pierced-brass bazaar lantern suspended under center keystone (cx=31.5, y=20..27)
    c.vline(31, 20, 22, yl[4])
    c.rect(30, 22, 33, 26, orng[3])
    c.frame(30, 22, 33, 26, yl[4])
    c.px(31, 27, yl[4])

    # Overhead 3/4 pergola crossbeams & billowing colorful woven Silk Road shade cloths (x=3..60, y=4..17)
    # Visible 3/4 top roof plane converging slightly from front (x=3..60, y=15) to rear (x=7..56, y=5)
    stripe_palette = (
        (rd[3], rd[4]),
        (cr[4], cr[6]),
        (tl[3], tl[4]),
        (yl[3], yl[5]),
        (rd[2], rd[4]),
        (cr[4], cr[5]),
        (tl[3], tl[5]),
    )
    n_stripes = len(stripe_palette)
    for i, (c_main, c_hi) in enumerate(stripe_palette):
        fx0 = 4 + i * 8
        fx1 = min(59, fx0 + 7)
        bx0 = 7 + int(i * 7.0)
        bx1 = min(56, bx0 + 6)
        c.poly([(fx0, 15), (fx1, 15), (bx1, 5), (bx0, 5)], c_main)
        c.poly([(fx0 + 1, 13), (fx1 - 1, 13), (bx1 - 1, 6), (bx0 + 1, 6)], c_hi)
        # Scalloped draped cloth swag hanging below front beam (y=16..19)
        c.chamfer_rect(fx0, 15, fx1, 18, 1, c_main)
        c.px((fx0 + fx1) // 2, 19, yl[4])

    # Cedar timber pergola end-rafters protruding along front & back
    for i in range(n_stripes + 1):
        rx = min(59, 4 + i * 8)
        c.rect(rx - 1, 14, rx, 16, wd[3])
        c.px(rx - 1, 14, cd[5])

    c.outline_silhouette(ink)
    c.rect(31, 23, 32, 25, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-str-bol (1x2 = 16x32, Class A)
# Short carved sandstone dome-capped street bollard inlaid with tiny teal tile band.
# ---------------------------------------------------------------------------
def make_str_bol() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    yl = R["yellow"]

    c.shadow_ellipse(8, 28.5, 5.5, 1.8, st[0])

    # Chamfered square sandstone plinth base (x=3..12, y=22..28)
    c.chamfer_rect(3, 22, 12, 28, 1, st[2])
    c.rect(4, 22, 11, 24, cr[4])
    c.hline(4, 11, 22, cr[5])
    c.rect(4, 25, 11, 27, cr[3])

    # Carved cylindrical/octagonal sandstone shaft (x=4..11, y=10..22)
    c.rect(4, 10, 11, 22, cr[3])
    c.rect(5, 10, 8, 22, cr[4])
    c.vline(5, 11, 21, cr[5])
    # Inlaid tiny turquoise-and-gold mosaic tile band (y=13..15)
    c.rect(4, 13, 11, 15, tl[3])
    c.px(5, 14, tl[5])
    c.px(7, 14, yl[4])
    c.px(9, 14, tl[5])

    # Hemispherical sunlit sandstone dome cap & brass button finial (cx=7.5, cy=10)
    c.ellipse(7.5, 10.0, 3.8, 3.6, cr[4])
    c.ellipse(6.8, 9.2, 2.4, 2.2, cr[5])
    c.px(6, 8, cr[6])
    c.rect(7, 5, 8, 6, yl[4])
    c.px(7, 5, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-str-cag (2x3 = 32x48, Class A)
# Ornamental brass onion-dome birdcage hanging from a scrolled street bracket.
# ---------------------------------------------------------------------------
def make_str_cag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    ku = R["kuro"]
    yl = R["yellow"]
    orng = R["orange"]
    fl = R["foliage"]
    tl = R["teal"]

    c.shadow_ellipse(10, 44, 6.5, 2.0, st[0])

    # Carved sandstone & cedar post base (x=5..14, y=35..43)
    c.chamfer_rect(5, 35, 14, 43, 1, st[2])
    c.rect(6, 35, 13, 38, cr[4])
    c.hline(6, 13, 35, cr[5])
    c.rect(6, 39, 13, 42, cr[3])

    # Tall turned cedar & wrought-iron stand post (x=8..10, y=5..35)
    c.rect(8, 6, 10, 35, wd[3])
    c.vline(8, 6, 35, cd[5])
    c.ellipse(9, 5, 1.6, 1.6, yl[4])

    # Scrolled wrought-iron street bracket arm extending right (x=11..23, y=7..13)
    c.hline(11, 22, 7, ku[5])
    c.hline(11, 22, 8, ku[2])
    c.line(11, 13, 16, 8, ku[4])
    c.ellipse_ring(15, 11, 1.8, 1.8, ku[4])
    c.vline(20, 9, 12, yl[4])

    # Suspended ornamental brass onion-dome birdcage (cx=20, y=12..35)
    # Fluted brass onion-dome roof (y=12..19)
    c.ellipse(20, 17.5, 5.8, 3.0, orng[3])
    c.ellipse(19.5, 17.0, 4.6, 2.5, yl[4])
    c.ellipse(20, 14.8, 3.2, 2.2, yl[4])
    c.px(19, 14, yl[5])
    c.px(20, 12, yl[5])

    # Cage interior backdrop (dark warm shadow so bright golden wire bars & emerald parakeet pop!)
    c.rect(15, 19, 25, 30, wd[0])

    # Little emerald-and-turquoise desert parakeet sitting on inner perch (x=18..22, y=22..27)
    c.hline(16, 24, 26, cd[4])
    c.ellipse(20, 24.5, 1.8, 2.0, fl[5])
    c.px(19, 23, yl[5])
    c.px(18, 23, orng[4])
    c.px(21, 25, tl[4])
    c.line(21, 26, 22, 28, tl[5])

    # Fine golden brass cage bars & scalloped brass tray base (y=19..33)
    for bx in (15, 18, 22, 25):
        c.vline(bx, 19, 30, yl[4] if bx < 22 else orng[3])
    c.hline(14, 26, 19, yl[5])
    c.rect(14, 30, 26, 32, orng[3])
    c.hline(14, 26, 30, yl[5])
    c.hline(16, 24, 33, yl[4])
    # Hanging brass tassel beneath cage
    c.vline(20, 34, 36, yl[4])
    c.px(20, 36, yl[5])

    c.outline_silhouette(ink)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-str-lmp", 2, 4, "Class A", make_str_lmp),
    ("de-w01-str-bnc", 3, 2, "Class B", make_str_bnc),
    ("de-w01-str-fnt", 3, 3, "Class A", make_str_fnt),
    ("de-w01-str-plt", 2, 3, "Class A", make_str_plt),
    ("de-w01-str-sgn", 2, 3, "Class A", make_str_sgn),
    ("de-w01-str-brd", 3, 3, "Class A", make_str_brd),
    ("de-w01-str-urn", 2, 3, "Class A", make_str_urn),
    ("de-w01-str-arc", 4, 4, "Class A", make_str_arc),
    ("de-w01-str-bol", 1, 2, "Class A", make_str_bol),
    ("de-w01-str-cag", 2, 3, "Class A", make_str_cag),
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
    cols, rows = 5, 2
    cell_w, cell_h = 336, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"DE01 Grand Bazaar & Caravanserai - Batch {BATCH_NAME} Moorish Streetscape & Fountains (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 40, 255),
            outline=(84, 72, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 88, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 88, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 52, 255), outline=(122, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 166, 255))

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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
