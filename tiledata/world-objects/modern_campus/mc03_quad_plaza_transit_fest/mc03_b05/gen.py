#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b05.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b05
Title: 야외 운동장 축구골대·트랙·스탠드·철봉·야구 덕아웃 (10)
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
# 1. mc-w03-fld-gol (4x3 = 64x48, Class C)
# White aluminum regulation outdoor soccer goal frame strung with crisp white diamond netting.
# ---------------------------------------------------------------------------
def make_fld_gol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Rear ground base frame bar (3/4 recessed depth at y=31, x=10..53)
    c.hline(10, 53, 31, cw[2])
    c.hline(10, 53, 32, cw[1])
    # Side ground runner bars connecting back corners to front goalpost bases
    c.line(10, 31, 5, 42, cw[2])
    c.line(11, 32, 6, 42, cw[1])
    c.line(53, 31, 58, 42, cw[2])
    c.line(52, 32, 57, 42, cw[1])

    # Rear diagonal net support struts (D-brackets behind posts)
    c.line(6, 13, 10, 7, cw[3])
    c.line(10, 7, 10, 31, cw[2])
    c.line(57, 13, 53, 7, cw[3])
    c.line(53, 7, 53, 31, cw[2])
    c.hline(10, 53, 7, cw[3])

    # Crisp diamond mesh netting across:
    # (a) 3/4 Top roof plane of net (trapezoid from y=7..13)
    for y in range(8, 13):
        t = (y - 7) / 6.0
        xl = int(round(10 - 4 * t))
        xr = int(round(53 + 4 * t))
        for x in range(xl + 1, xr):
            if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                c.px(x, y, wh[5] if x < 32 else cw[4])

    # (b) Sloped rear net curtain (y=8..30, x=11..52)
    for y in range(8, 31):
        for x in range(11, 53):
            if (x + y) % 4 == 0:
                c.px(x, y, cw[3] if y > 18 else wh[4])
            elif (x - y) % 4 == 0:
                c.px(x, y, cw[2] if y > 20 else cw[4])

    # (c) Left & right side net cheek panels
    for y in range(13, 41):
        # Left cheek between front post x=6 and back strut x=10
        y_back_bot = 31 + int((10 - 6) * 1.0)
        for x in range(7, 10):
            yb_lim = int(round(41 - (x - 6) * 2.5))
            if y <= yb_lim and ((x + y) % 3 == 0):
                c.px(x, y, cw[3])
        # Right cheek between back strut x=53 and front post x=57
        for x in range(54, 57):
            yb_lim = int(round(31 + (x - 53) * 2.5))
            if y <= yb_lim and ((x - y) % 3 == 0):
                c.px(x, y, cw[2])

    # Classic pentagon soccer ball resting inside back-left goal mouth (cx=17, cy=35)
    c.ellipse(17.5, 35.5, 3.2, 3.0, wh[5])
    c.ellipse(17.0, 34.8, 2.2, 2.0, wh[6])
    for bx, by in ((17, 34), (15, 36), (19, 36), (17, 37)):
        c.px(bx, by, kr[1])
    c.px(16, 33, wh[6])

    # Heavy regulation white aluminum front goalposts & crossbar (x=4..59, y=12..43)
    # Left upright post (x=4..6, y=13..43)
    c.rect(4, 13, 6, 43, wh[4])
    c.vline(4, 13, 43, wh[6])
    c.vline(6, 15, 43, cw[2])
    # Right upright post (x=57..59, y=13..43)
    c.rect(57, 13, 59, 43, wh[4])
    c.vline(57, 15, 43, wh[5])
    c.vline(59, 13, 43, cw[2])

    # Front horizontal crossbar (y=12..14, x=4..59)
    c.hline(4, 59, 12, wh[6])
    c.hline(4, 59, 13, wh[5])
    c.hline(6, 57, 14, cw[2])
    # Red net-clip markers & corner gusset plates
    for nx in range(10, 55, 6):
        c.px(nx, 14, rd[3])
    c.rect(3, 42, 7, 43, st[3])
    c.hline(3, 6, 42, st[5])
    c.rect(56, 42, 60, 43, st[3])
    c.hline(56, 59, 42, st[5])

    c.outline_silhouette(cw[0], 2, 5, 61, 45)
    c.shadow_under(6, 58, 32, 33, sh)
    c.shadow_under(4, 9, 44, 45, sh)
    c.shadow_under(57, 61, 44, 45, sh)
    c.shadow_ellipse(18.5, 38.5, 3.6, 1.3, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-fld-dug (4x2 = 64x32, Class B)
# Covered transparent-polycarbonate team dugout shelter with blue plastic stadium seats.
# ---------------------------------------------------------------------------
def make_fld_dug() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    og = R["orange"]
    kr = R["kuro"]
    pv = R["pavement"]
    sh = R["asphalt"][0]

    # Concrete dugout floor slab (3/4 visible apron y=24..28, x=4..59)
    c.rect(4, 24, 59, 28, pv[4])
    c.hline(4, 59, 24, pv[5])
    c.hline(4, 59, 28, pv[2])

    # Translucent dark-tinted rear polycarbonate wall inside shelter (x=6..57, y=12..24)
    c.rect(6, 12, 57, 24, gl[1])
    for mx in (18, 31, 44):
        c.vline(mx, 12, 24, st[2])
    # Subtle diagonal glass reflections on back panels
    for rx in (10, 23, 36, 49):
        c.line(rx, 20, rx + 4, 13, gl[3])

    # Galvanized steel seat support rail & legs
    c.hline(7, 50, 22, st[4])
    c.hline(7, 50, 23, st[2])
    for lx in (9, 22, 35, 48):
        c.rect(lx, 23, lx + 1, 26, st[3])

    # 5 molded blue plastic bucket stadium seats inside dugout (x=8..48)
    for sx in (8, 16, 24, 32, 40):
        # Curved high backrest (y=14..19)
        c.rect(sx, 15, sx + 5, 19, bl[3])
        c.hline(sx + 1, sx + 4, 14, bl[5])
        c.vline(sx, 15, 19, bl[4])
        c.vline(sx + 5, 15, 19, bl[1])
        c.rect(sx + 1, sx + 0 if False else 16, sx + 4, 18, bl[2])
        # 3/4 horizontal molded seat pan (y=20..22)
        c.rect(sx, 20, sx + 5, 21, bl[4])
        c.hline(sx + 1, sx + 4, 20, bl[5])
        c.hline(sx, sx + 5, 22, nv[2])

    # Orange Gatorade-style team hydration cooler & white cups on side stand (x=50..55, y=16..25)
    c.rect(50, 22, 55, 26, st[3])
    c.rect(50, 16, 54, 22, og[3])
    c.vline(51, 16, 21, og[4])
    c.hline(50, 54, 15, wh[6])  # white screw-top lid
    c.hline(50, 54, 19, wh[5])  # band stripe
    c.px(52, 21, wh[6])         # tap spigot

    # Curved aluminum side frame arches & front corner posts
    c.rect(4, 10, 5, 27, st[4])
    c.vline(4, 10, 27, st[6])
    c.rect(58, 10, 59, 27, st[3])
    c.vline(58, 10, 27, st[5])

    # 3/4 Curved translucent polycarbonate roof canopy (x=3..60, y=3..11 -> 9px deep 3/4 top!)
    c.chamfer_rect(3, 3, 60, 11, 2, st[4])
    c.hline(5, 58, 3, st[6])
    # 4 skylights of tinted cyan polycarbonate separated by aluminum ribs
    bays = [(6, 17), (19, 30), (33, 44), (46, 57)]
    for bx0, bx1 in bays:
        c.rect(bx0, 4, bx1, 9, gl[3])
        c.hline(bx0, bx1, 4, gl[2])
        c.hline(bx0, bx1, 8, gl[4])
        c.hline(bx0, bx1, 9, gl[5])
        # Crisp diagonal specular sky sheen
        c.line(bx0 + 2, 9, bx0 + 7, 4, gl[6])
        c.line(bx0 + 3, 9, bx0 + 8, 4, wh[5])
        c.line(bx0 + 6, 9, bx0 + 9, 6, gl[5])

    # Front aluminum canopy fascia bar (y=10..11) + blue team trim stripe + eave shadow (y=12)
    c.hline(3, 60, 10, bl[4])
    c.hline(3, 60, 11, st[5])
    c.hline(6, 57, 12, kr[1])

    c.outline_silhouette(kr[0], 2, 2, 61, 29)
    c.shadow_under(5, 61, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-fld-bar (3x3 = 48x48, Class B)
# Three-height painted galvanized steel outdoor pull-up horizontal bar set anchored in sand.
# ---------------------------------------------------------------------------
def make_fld_bar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["steel"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    sl = R["soil"]
    wd = R["wood"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # Timber-curbed rectangular sand landing pit (3/4 top plane: x=3..44, y=31..44)
    c.rect(3, 31, 44, 44, wd[3])
    c.hline(3, 44, 31, cd[5])  # top-lit back curb bevel
    c.vline(3, 31, 43, cd[4])
    c.hline(3, 44, 43, cd[4])  # front timber curb top
    c.hline(3, 44, 44, wd[1])  # front curb vertical face

    # Soft raked golden sand interior (x=5..42, y=33..42)
    c.rect(5, 33, 42, 42, cr[3])
    c.hline(5, 42, 33, sl[3])  # inner curb recessed shadow
    for sy in (35, 38, 41):
        for sx in range(6, 41, 4):
            c.hline(sx, sx + 1, sy, cr[4])
            c.px(sx + 2, sy + 1, sl[4])

    # Diagonal bar shadows cast across the sand pit (bottom-right)
    c.hline(8, 41, 39, sl[3])
    c.hline(9, 20, 36, sl[3])

    # Four painted campus-blue vertical steel posts stepped slightly in y for 3/4 depth:
    # Post 0: x=6..8, top y=5, base y=37
    # Post 1: x=19..21, top y=5, base y=38
    # Post 2: x=31..33, top y=12, base y=39
    # Post 3: x=40..42, top y=19, base y=40
    posts = [
        (6, 5, 37),
        (19, 5, 38),
        (31, 12, 39),
        (40, 19, 40),
    ]

    # Draw 3 horizontal brushed galvanized steel pull-up bars first (between posts):
    # High bar (left: x=8..19, y=7..8)
    # Mid bar (center: x=21..31, y=14..15)
    # Low bar (right: x=33..40, y=21..22)
    bars = [
        (8, 19, 7),
        (21, 31, 14),
        (33, 40, 21),
    ]
    for bx0, bx1, by in bars:
        c.hline(bx0, bx1, by, st[6])
        c.hline(bx0 + 1, bx1 - 1, by, wh[6])
        c.hline(bx0, bx1, by + 1, st[3])
        # Collar clamps at ends
        c.vline(bx0 + 1, by - 1, by + 2, nv[3])
        c.vline(bx1 - 1, by - 1, by + 2, nv[3])

    for px0, py_top, py_bot in posts:
        # Steel anchor flange in sand
        c.hline(px0 - 1, px0 + 3, py_bot, st[4])
        c.hline(px0 - 1, px0 + 3, py_bot + 1, st[2])
        # Vertical tubular post (3px wide: highlight left, mid center, shadow right)
        c.vline(px0, py_top + 1, py_bot, bl[4])
        c.vline(px0 + 1, py_top + 1, py_bot, bl[3])
        c.vline(px0 + 2, py_top + 1, py_bot, nv[1])
        # Bright yellow/orange safety finial cap on top of post
        c.hline(px0, px0 + 2, py_top, yl[4])
        c.px(px0, py_top, yl[5])
        c.px(px0 + 2, py_top, og[3])

    c.outline_silhouette(nv[0], 2, 3, 45, 45)
    c.shadow_under(4, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-fld-lgt (2x5 = 32x80, Class C)
# Tall tapered steel sports-field floodlight pole topped with a gleaming six-lamp LED bank.
# ---------------------------------------------------------------------------
def make_fld_lgt() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    st = R["steel"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # Monumental 3/4 concrete octagonal pedestal base (x=8..23, y=67..76)
    c.chamfer_rect(8, 67, 23, 71, 2, cn[5])  # 3/4 top concrete pad
    c.hline(10, 21, 67, cn[6])
    c.rect(8, 71, 23, 75, cn[3])             # front vertical concrete face
    c.hline(8, 23, 71, cn[4])
    c.rect(16, 72, 23, 75, cn[2])            # right-side shade
    c.hline(9, 22, 76, cn[1])

    # Bolted steel base flange & 4 triangular gusset fins (y=61..69)
    c.ellipse(15.5, 68.5, 5.2, 2.0, st[4])
    c.px(11, 68, st[6])
    c.px(20, 68, st[2])
    c.poly([(11, 68), (13, 61), (13, 68)], st[5])
    c.poly([(20, 68), (18, 61), (18, 68)], st[2])

    # Tapered galvanized steel mast:
    # Bottom section (y=46..67, x=13..18 -> 6px wide)
    c.rect(13, 46, 18, 67, st[4])
    c.vline(13, 46, 67, st[5])
    c.vline(14, 46, 67, st[6])
    c.vline(17, 46, 67, st[3])
    c.vline(18, 46, 67, st[2])

    # Mid-upper tapered section (y=21..45, x=14..17 -> 4px wide)
    c.hline(13, 18, 45, st[5])  # slip-joint collar ring
    c.rect(14, 21, 17, 45, st[4])
    c.vline(14, 21, 45, st[6])
    c.vline(15, 21, 45, wh[5])
    c.vline(17, 21, 45, st[2])

    # Alternating climbing step pegs along mast
    for ry in range(27, 60, 6):
        c.hline(11, 12, ry, st[4])
        c.hline(19, 20, ry + 3, st[3])

    # Weatherproof electrical control box on lower mast (x=12..19, y=53..59)
    c.rect(12, 53, 19, 59, st[3])
    c.hline(12, 19, 53, st[5])
    c.vline(12, 53, 59, st[5])
    c.frame(13, 54, 18, 58, st[2])
    c.px(14, 55, yl[4])  # high-voltage warning sticker

    # Upper maintenance catwalk platform & safety handrail (x=6..25, y=19..24)
    c.rect(7, 22, 24, 24, st[3])
    c.hline(7, 24, 22, st[5])  # 3/4 grated deck lip
    # Diagonal under-brackets supporting catwalk
    c.line(14, 28, 8, 24, st[3])
    c.line(17, 28, 23, 24, st[2])
    # Handrail cage
    c.hline(6, 25, 19, st[5])
    for hx in (6, 11, 20, 25):
        c.vline(hx, 19, 23, st[4])

    # Upper floodlight head truss frame (2 tiers x 3 lamps, x=3..28, y=3..18)
    c.rect(14, 7, 17, 19, kr[3])
    c.hline(4, 27, 9, kr[4])
    c.hline(4, 27, 17, kr[4])
    # Lightning rod spike at crown (x=15..16, y=1..3)
    c.vline(15, 1, 4, st[6])
    c.px(15, 1, wh[6])

    # Six die-cast dark-aluminum floodlight housings (each 6x5 px with 3/4 top hood bevel)
    lamp_cols = [4, 13, 22]
    lamp_rows = [4, 12]
    for ly in lamp_rows:
        for lx in lamp_cols:
            c.rect(lx, ly, lx + 5, ly + 5, kr[2])
            c.hline(lx, lx + 5, ly, st[5])      # 3/4 top hood lit bevel
            c.hline(lx, lx + 5, ly + 1, kr[4])  # hood visor lip

    c.outline_silhouette(kr[0], 1, 0, 30, 77)
    c.shadow_under(10, 26, 76, 78, sh)

    # Bright glowing LED emitter arrays & status LED drawn AFTER outline_silhouette
    for ly in lamp_rows:
        for lx in lamp_cols:
            c.rect(lx + 1, ly + 2, lx + 4, ly + 4, yl[5])
            c.rect(lx + 1, ly + 2, lx + 3, ly + 3, wh[6])
            c.px(lx + 4, ly + 4, gl[6])
            # Soft warm-white rim bloom pixel on visor edge
            c.px(lx + 2, ly + 1, yl[4])
    # Tiny green power indicator LED on control box
    c.px(17, 55, gr[5])
    c.px(15, 1, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-fld-lin (1x2 = 16x32, Class A)
# Classic wheeled metal chalk field line-marking hopper filled with white lime powder.
# ---------------------------------------------------------------------------
def make_fld_lin() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Freshly dispensed white chalk line dab beneath roller (y=28..29)
    c.rect(6, 27, 9, 29, wh[5])
    c.vline(7, 27, 29, wh[6])

    # Angled tubular steel push-handle extending up-back (y=2..12)
    c.line(5, 12, 4, 4, st[5])
    c.line(10, 12, 11, 4, st[4])
    c.hline(3, 12, 3, st[6])
    # Black rubber handlebar grips on left & right ends
    c.rect(2, 3, 4, 4, kr[2])
    c.rect(11, 3, 13, 4, kr[2])
    # Flow-control lever & cable on left shaft
    c.px(3, 6, rd[4])
    c.vline(5, 6, 10, st[3])

    # Twin rubber wheels flanking lower axle (x=2..4 and x=11..13, y=21..27)
    for wx in (2, 11):
        c.rect(wx, 21, wx + 2, 27, kr[2])
        c.vline(wx, 22, 26, kr[4])
        c.px(wx + 1, 24, st[6])

    # Chalk dispensing drum between wheels (x=5..10, y=23..26)
    c.rect(5, 23, 10, 26, st[4])
    c.hline(6, 9, 24, wh[6])
    c.hline(6, 9, 25, cw[4])

    # Tapered red-orange painted steel hopper body (y=11..23)
    c.poly([(3, 12), (12, 12), (10, 23), (5, 23)], rd[3])
    c.poly([(3, 12), (7, 12), (7, 23), (5, 23)], og[3])
    c.vline(4, 13, 20, og[4])
    c.vline(11, 13, 20, rd[1])
    # White stencil stripe on hopper front
    c.hline(5, 10, 18, wh[5])

    # 3/4 Rectangular open top hopper rim (x=3..12, y=10..14) filled with mounded white lime chalk!
    c.rect(3, 10, 12, 14, st[5])
    c.rect(4, 11, 11, 13, cw[4])
    # Fluffy white lime powder mound rising in center
    c.rect(5, 10, 10, 13, wh[5])
    c.rect(5, 10, 8, 12, wh[6])
    c.hline(6, 9, 9, wh[6])
    c.frame(3, 10, 12, 14, st[4])
    c.hline(3, 11, 10, st[6])

    c.outline_silhouette(kr[0], 1, 2, 14, 29)
    c.shadow_under(3, 13, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-fld-con (2x1 = 32x16, Class A)
# Cluster of bright orange athletic training traffic cones and agility rings on grass.
# ---------------------------------------------------------------------------
def make_fld_con() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    yl = R["yellow"]
    gl = R["glass"]
    bl = R["blue"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Flat agility speed rings lying on field in 3/4 ellipses (drawn first behind front cone)
    # Cyan agility ring (center-left foreground: cx=13, cy=12)
    c.ellipse_ring(13.0, 12.0, 4.8, 2.2, bl[3], steps=36)
    c.ellipse_ring(13.0, 11.7, 4.5, 2.0, gl[5], steps=36)
    # Bright yellow agility ring (right: cx=24.5, cy=10.5)
    c.ellipse_ring(24.5, 10.5, 5.2, 2.5, yl[3], steps=40)
    c.ellipse_ring(24.5, 10.2, 4.8, 2.2, yl[5], steps=40)

    # Helper to draw a crisp 3/4 traffic cone at (cx, base_y)
    def draw_cone(cx: int, by: int) -> None:
        # 3/4 square base flange
        c.poly([(cx - 4, by - 1), (cx, by - 3), (cx + 4, by - 1), (cx, by + 1)], og[3])
        c.hline(cx - 3, cx + 3, by, rd[2])
        c.px(cx - 3, by - 1, og[4])
        # Tapered cone body (7px tall)
        c.poly([(cx - 3, by - 1), (cx - 1, by - 7), (cx + 1, by - 7), (cx + 3, by - 1)], og[3])
        c.line(cx - 2, by - 1, cx - 1, by - 7, og[4])
        c.line(cx + 2, by - 1, cx + 1, by - 7, rd[2])
        # Reflective white collar band
        c.hline(cx - 2, cx + 2, by - 4, wh[5])
        c.hline(cx - 1, cx + 1, by - 5, wh[6])
        # Top cone tip
        c.hline(cx - 1, cx, by - 7, og[5])

    # Three staggered orange athletic cones
    draw_cone(15, 9)   # back-center cone
    draw_cone(6, 11)   # front-left cone
    draw_cone(20, 13)  # front-center-right cone

    # Small yellow saucer disc-cone at top-right (cx=26, cy=5)
    c.ellipse(26.0, 5.0, 3.0, 1.5, yl[4])
    c.hline(25, 27, 4, yl[5])
    c.px(26, 4, kr[2])  # center hole of saucer cone

    c.outline_silhouette(kr[0], 0, 0, 31, 15)
    c.shadow_under(3, 10, 12, 13, sh)
    c.shadow_under(17, 24, 14, 15, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-fld-ten (3x3 = 48x48, Class B)
# Elevated white outdoor tennis umpire chair beside a taut court net post.
# ---------------------------------------------------------------------------
def make_fld_ten() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gr = R["green"]
    fl = R["foliage"]
    cd = R["cedar"]
    yl = R["yellow"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # --- RIGHT SIDE: Tennis Net Post, Brass Tension Crank & Taut Court Net (x=27..45, y=22..44) ---
    # Taut black/dark-green tennis net mesh extending to right edge (x=31..45, y=25..41)
    for y in range(25, 42):
        for x in range(31, 46):
            if (x + y) % 2 == 0:
                c.px(x, y, kr[2] if y < 34 else kr[1])
    # Dark green court sponsor/windscreen badge panel on net (x=35..43, y=29..36)
    c.rect(35, 29, 43, 36, gr[1])
    c.frame(35, 29, 43, 36, gr[3])
    c.hline(37, 41, 32, wh[5])
    c.hline(38, 40, 33, yl[4])
    # Bottom net tape & steel cable
    c.hline(31, 45, 41, kr[3])
    # Crisp white canvas top net headband (y=24..25)
    c.hline(30, 45, 24, wh[6])
    c.hline(30, 45, 25, cw[4])

    # Heavy forest-green square steel net post (x=28..30, y=22..44)
    c.rect(28, 22, 30, 44, gr[2])
    c.vline(28, 22, 44, gr[4])
    c.vline(30, 22, 44, gr[0])
    # Brass cap pulley & brass hand-crank tensioner on post
    c.hline(28, 30, 22, yl[4])
    c.rect(26, 30, 27, 32, yl[3])
    c.px(26, 30, yl[5])
    c.vline(26, 32, 34, yl[4])
    # Post base plate
    c.hline(27, 31, 44, st[3])

    # Bright optic-yellow tennis ball sitting near net post base (x=34, y=43)
    c.rect(34, 42, 35, 43, yl[5])
    c.px(35, 43, fl[5])

    # --- LEFT SIDE: Tall White Elevated Tennis Umpire High-Chair (x=4..24, y=3..44) ---
    # Rear A-frame legs (recessed & slightly darker coolwhite for 3/4 depth)
    c.line(9, 19, 6, 41, cw[2])
    c.line(19, 19, 22, 41, cw[1])
    c.hline(7, 21, 35, cw[1])

    # Side modesty/sponsor green panels between front & back upper legs (y=19..27)
    c.rect(8, 20, 20, 25, gr[2])
    c.hline(9, 19, 22, wh[6])

    # Front splayed white aluminum ladder legs (left: x=8->4, right: x=20->23, y=18..44)
    c.line(8, 18, 5, 44, wh[6])
    c.line(9, 18, 6, 44, cw[3])
    c.line(19, 18, 22, 44, wh[5])
    c.line(20, 18, 23, 44, cw[2])

    # 4 climbing ladder steps across front legs with dark non-slip treads
    for sy, xl, xr in ((24, 8, 20), (29, 7, 21), (34, 6, 21), (39, 6, 22)):
        c.hline(xl, xr, sy, wh[6])
        c.hline(xl + 1, xr - 1, sy, kr[3])
        c.hline(xl, xr, sy + 1, cw[3])

    # Rubber feet pads
    c.hline(4, 6, 44, kr[2])
    c.hline(22, 24, 44, kr[2])

    # Elevated Umpire Bucket Seat & Armrests (y=9..19, x=8..21)
    # Forest-green padded backrest (y=9..15)
    c.rect(10, 9, 18, 15, gr[2])
    c.hline(10, 18, 9, gr[4])
    c.vline(10, 9, 15, gr[3])
    # 3/4 Green seat cushion top plane (y=15..18)
    c.rect(9, 15, 19, 18, gr[3])
    c.hline(10, 18, 16, gr[4])
    c.hline(8, 20, 18, wh[5])  # white seat frame rail

    # White tubular armrests & cedar writing desk tablet on right arm (x=18..23, y=13..15)
    c.hline(7, 10, 13, wh[6])
    c.vline(7, 13, 17, wh[5])
    c.rect(18, 12, 23, 15, cd[4])
    c.hline(18, 23, 12, cd[6])
    # White scorecard & flexible gooseneck microphone on desk
    c.rect(19, 13, 21, 14, wh[6])
    c.vline(22, 10, 12, kr[3])
    c.px(21, 10, kr[1])

    # Overhead sun-canopy awning supported by rear mast (x=7..21, y=3..8)
    c.vline(10, 6, 9, cw[3])
    c.vline(18, 6, 9, cw[2])
    c.poly([(7, 6), (10, 3), (19, 3), (22, 6)], gr[3])
    c.hline(10, 19, 3, gr[4])
    c.hline(7, 22, 6, wh[6])  # crisp white awning valance trim
    c.hline(7, 22, 7, gr[1])

    c.outline_silhouette(kr[0], 3, 2, 46, 45)
    c.shadow_under(5, 25, 44, 46, sh)
    c.shadow_under(28, 45, 43, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-fld-spr (1x1 = 16x16, Class A)
# Pop-up brass and steel turf sprinkler head spraying fine sparkling cyan water arcs.
# ---------------------------------------------------------------------------
def make_fld_spr() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Circular dark-iron & steel flush ground turf flange (cx=7.5, cy=12.0)
    c.ellipse(7.5, 12.2, 4.2, 2.0, kr[2])
    c.ellipse(7.5, 11.8, 3.4, 1.5, st[4])
    c.px(5, 11, st[6])

    # Pop-up stainless riser cylinder (x=6..9, y=8..11)
    c.rect(6, 8, 9, 11, st[3])
    c.vline(6, 8, 11, st[5])
    c.vline(7, 8, 11, st[6])
    c.vline(9, 8, 11, kr[2])

    # Machined brass rotary turret head at top (x=6..9, y=6..7)
    c.rect(6, 6, 9, 7, yl[3])
    c.hline(6, 8, 6, yl[5])
    c.px(7, 7, yl[4])

    # Outline ONLY the solid mechanical sprinkler body first
    c.outline_silhouette(kr[0], 2, 5, 13, 14)
    c.shadow_ellipse(8.2, 13.5, 4.4, 1.4, sh)

    # Sparkling cyan & white water spray arcs drawn AFTER outline_silhouette!
    # Main high left & right parabolic water jets
    left_arc = [(6, 6, wh[6]), (5, 4, gl[6]), (3, 3, wh[6]), (2, 4, gl[5]), (1, 6, tl[5]), (1, 8, gl[4])]
    right_arc = [(9, 6, wh[6]), (10, 4, wh[6]), (12, 3, gl[6]), (13, 4, gl[5]), (14, 6, tl[5]), (14, 8, gl[4])]
    up_fan = [(7, 4, wh[6]), (8, 3, gl[6]), (6, 2, gl[5]), (9, 2, tl[5]), (4, 6, gl[6]), (11, 6, gl[6])]
    for x, y, col in left_arc + right_arc + up_fan:
        c.px(x, y, col)
    # Glistening wet droplets on ground ring
    c.px(3, 11, gl[5])
    c.px(12, 11, gl[5])
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-fld-rck (2x2 = 32x32, Class B)
# Tubular steel outdoor baseball dugout rack holding aluminum bats, helmets, and catcher mitt.
# ---------------------------------------------------------------------------
def make_fld_rck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear recessed tubular frame bars (3/4 depth)
    c.vline(6, 7, 27, kr[2])
    c.vline(25, 7, 27, kr[2])
    c.hline(6, 25, 25, kr[2])

    # Lower wire equipment tray (3/4 plane: x=5..26, y=23..26)
    c.rect(5, 23, 26, 26, st[2])
    c.hline(5, 26, 23, st[4])
    for gx in range(7, 25, 3):
        c.vline(gx, 23, 26, kr[3])

    # 5 Hanging Baseball Bats suspended from middle slotted rack rail (y=12..26)
    # Alternating brushed aluminum, blue alloy, and ash/maple wood bats
    bats = [
        (8, st[5], st[6], st[3], kr[2]),     # silver aluminum bat
        (11, cd[5], cd[6], wd[4], wh[5]),    # natural ash wood bat
        (14, bl[4], bl[5], nv[2], kr[2]),    # campus blue alloy bat
        (17, fw[4], cd[5], wd[3], wh[5]),    # maple wood bat
        (20, rd[3], rd[4], rd[1], kr[2]),    # crimson alloy bat
    ]
    for bx, c_mid, c_hi, c_sh, c_grip in bats:
        # Thin taped handle protruding above/at rail (y=11..15)
        c.px(bx, 10, c_hi)  # knob
        c.vline(bx, 11, 15, c_grip)
        # Thick cylindrical bat barrel hanging below (y=16..24, 2px wide)
        c.vline(bx, 16, 24, c_hi)
        c.vline(bx + 1, 16, 24, c_mid)
        c.px(bx + 1, 23, c_sh)

    # Rich tan leather catcher's mitt hanging on right side hook + white baseballs (x=21..26, y=17..25)
    c.ellipse(23.5, 20.0, 2.6, 2.8, fw[3])
    c.ellipse(23.2, 19.8, 1.8, 2.0, wd[2])  # deep pocket
    c.px(22, 18, cd[5])
    c.px(24, 19, cd[6])  # rawhide lacing
    # Two white leather baseballs in lower right basket
    for bbx in (22, 25):
        c.rect(bbx, 24, bbx + 1, 25, wh[6])
        c.px(bbx + 1, 25, rd[3])

    # Middle 3/4 slotted bat-holder shelf (x=4..27, y=12..14)
    c.rect(4, 12, 27, 13, kr[4])
    c.hline(4, 27, 12, st[5])
    c.hline(4, 27, 14, kr[1])

    # Upper 3/4 batting-helmet shelf (x=4..27, y=7..9)
    c.rect(4, 7, 27, 9, kr[3])
    c.hline(4, 27, 7, st[5])

    # 3 Glossy Batting Helmets sitting atop upper shelf (y=3..8)
    helmets = [
        (7, nv[3], nv[5], nv[1]),
        (14, rd[3], rd[4], rd[1]),
        (21, nv[3], nv[5], nv[1]),
    ]
    for hx, c_base, c_hi, c_dark in helmets:
        c.rect(hx, 4, hx + 4, 7, c_base)
        c.hline(hx + 1, hx + 3, 3, c_hi)
        c.px(hx + 1, 4, wh[6])      # glossy dome specular
        c.hline(hx - 1, hx + 1, 6, c_hi)  # visor bill pointing left-front
        c.rect(hx + 2, 6, hx + 4, 8, c_dark)  # ear-flap shell

    # Front left & right vertical tubular steel frame posts (x=4..5, x=26..27, y=6..28)
    c.rect(4, 6, 5, 28, kr[3])
    c.vline(4, 6, 28, st[5])
    c.rect(26, 6, 27, 28, kr[2])
    c.vline(26, 6, 28, st[4])

    c.outline_silhouette(kr[0], 2, 2, 29, 29)
    c.shadow_under(5, 28, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-fld-mrk (3x2 = 48x32, Class B, decal=True)
# Flat painted white running-track lane numbers 1-2-3 and start line on terracotta track surface.
# ---------------------------------------------------------------------------
def make_fld_mrk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    br = R["brick"]
    rt = R["rooftile"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Flat terracotta urethane running-track surface (NO vertical wall, NO cast shadow!)
    c.chamfer_rect(1, 2, 46, 29, 2, br[4])
    # Subtle low-contrast rubber-granule texture (br[4], br[5], rt[3])
    for y in range(3, 29):
        for x in range(2, 46):
            h = (x * 7 + y * 13) % 11
            if h == 0:
                c.px(x, y, br[5])
            elif h == 5:
                c.px(x, y, rt[3])
    # Clean flush track border bevel
    c.hline(3, 44, 2, br[3])
    c.hline(3, 44, 29, br[3])
    c.vline(1, 4, 27, br[3])
    c.vline(46, 4, 27, br[3])

    # Crisp white painted horizontal lane boundary stripes (3 lanes: y=3, 11, 20, 28)
    for ly in (3, 11, 20, 28):
        c.hline(2, 45, ly, wh[6])
        for wx in range(4, 44, 5):
            c.px(wx, ly, cw[4])  # subtle urethane grain through paint

    # Bold painted white START / FINISH line on right (x=39..40) + lane sensor ticks
    c.rect(39, 3, 40, 28, wh[6])
    for cy_mid in (7, 15, 24):
        # Small directional chevron arrow pointing right toward start line
        c.px(32, cy_mid - 1, wh[5])
        c.px(33, cy_mid, wh[6])
        c.px(32, cy_mid + 1, wh[5])
        c.hline(29, 32, cy_mid, wh[5])

    # Bold painted track lane numerals '1', '2', '3' (each 5px tall, crisp readable pixel typography)
    # Lane 1 (y=5..9, x=12..16): '1'
    c.px(13, 6, wh[6])
    c.rect(14, 5, 15, 9, wh[6])
    c.hline(13, 16, 9, wh[6])

    # Lane 2 (y=13..18, x=12..16): '2'
    c.hline(12, 16, 13, wh[6])
    c.px(12, 14, cw[4])
    c.vline(16, 14, 15, wh[6])
    c.hline(13, 15, 16, wh[6])
    c.px(12, 17, wh[6])
    c.hline(12, 16, 18, wh[6])

    # Lane 3 (y=22..26, x=12..16): '3'
    c.hline(12, 16, 22, wh[6])
    c.px(16, 23, wh[6])
    c.hline(13, 16, 24, wh[6])
    c.px(16, 25, wh[6])
    c.hline(12, 16, 26, wh[6])

    # Secondary staggered curved-start relay tick marks on left (x=5..6)
    c.vline(5, 5, 9, cw[5])
    c.vline(7, 13, 18, cw[5])
    c.vline(9, 22, 26, cw[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-fld-gol", 4, 3, "Class C", make_fld_gol),
    ("mc-w03-fld-dug", 4, 2, "Class B", make_fld_dug),
    ("mc-w03-fld-bar", 3, 3, "Class B", make_fld_bar),
    ("mc-w03-fld-lgt", 2, 5, "Class C", make_fld_lgt),
    ("mc-w03-fld-lin", 1, 2, "Class A", make_fld_lin),
    ("mc-w03-fld-con", 2, 1, "Class A", make_fld_con),
    ("mc-w03-fld-ten", 3, 3, "Class B", make_fld_ten),
    ("mc-w03-fld-spr", 1, 1, "Class A", make_fld_spr),
    ("mc-w03-fld-rck", 2, 2, "Class B", make_fld_rck),
    ("mc-w03-fld-mrk", 3, 2, "Class B (decal)", make_fld_mrk),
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
    cell_w, cell_h = 360, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b05 Athletic Field & Dugout (4x QA | fable-city.json)",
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
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc03_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
