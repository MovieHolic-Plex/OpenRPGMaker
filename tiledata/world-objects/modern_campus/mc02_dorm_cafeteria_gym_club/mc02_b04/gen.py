#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b04.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b04
Title: 캠퍼스 카페·매점 에스프레소바·빵진열대·편의선반 (10)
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


# ---------------------------------------------------------------------------
# 1. mc-w02-str-bar (4x2 = 64x32, Class B)
# Warm-wood campus coffee bar counter with chrome dual-group espresso machine, pastry dome, and POS terminal.
# ---------------------------------------------------------------------------
def make_str_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    st = R["steel"]
    wh = R["white"]
    mp = R["maple"]
    gl = R["glass"]
    ku = R["kuro"]
    gr = R["green"]
    yl = R["yellow"]
    fw = R["floorwood"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Slatted Warm-Wood Front Coffee Bar Elevation (x=4..59, y=16..28)
    c.rect(4, 16, 59, 27, wd[3])
    c.hline(4, 59, 16, wd[1])  # under-counter lip shadow
    for sx in range(6, 58, 3):
        c.vline(sx, 17, 26, cd[4])
        c.vline(sx + 1, 17, 26, cd[3])
    # Circular Emerald Campus-Cafe Crest Medallion in Center Front (cx=31.5, cy=21.5)
    c.ellipse(31.5, 21.5, 4.0, 3.6, gr[2])
    c.ellipse_ring(31.5, 21.5, 3.8, 3.4, yl[4], steps=28)
    c.hline(30, 33, 21, wh[6])
    c.rect(4, 27, 59, 28, ku[2])  # dark steel kickplate

    # Smooth Cream-Stone 3/4 Countertop (x=3..60, y=9..15 -> 7px deep plane)
    c.rect(3, 9, 60, 15, cr[5])
    c.rect(4, 10, 59, 14, cr[6])
    c.hline(3, 60, 9, wh[6])
    c.hline(3, 60, 15, cr[3])

    # Left: Chrome Dual-Group Commercial Espresso Machine + Burr Grinder (x=6..26, y=3..13)
    # Espresso cup warmer top deck + tiny white demitasse cups (y=3..5)
    c.rect(7, 4, 20, 6, st[5])
    c.hline(7, 20, 4, st[6])
    for cx_c in (9, 12, 16, 18):
        c.px(cx_c, 3, wh[6])
    # Machine body with burgundy side cheek & stainless group bay (y=6..13)
    c.rect(6, 6, 21, 13, st[4])
    c.rect(6, 6, 8, 13, mp[3])  # burgundy side panel
    c.vline(6, 6, 13, mp[4])
    c.rect(9, 8, 19, 12, ku[1])  # dark recessed brew chamber
    # Twin chrome group heads, portafilter handles & white espresso cups
    for gx in (11, 16):
        c.rect(gx, 8, gx + 1, 9, st[6])
        c.px(gx - 1, 9, ku[3])  # portafilter handle
        c.rect(gx, 11, gx + 1, 12, wh[6])
    c.vline(19, 8, 11, st[6])  # steam wand
    c.hline(9, 19, 13, st[5])  # stainless drip grate

    # Burr coffee grinder with clear bean hopper (x=23..26, y=4..13)
    c.rect(23, 8, 26, 13, ku[2])
    c.rect(23, 4, 26, 7, gl[4])
    c.rect(24, 5, 25, 7, wd[2])  # dark roasted coffee beans

    # Center: Glass Pedestal Pastry Dome & Takeout Cup Stack (x=30..45, y=5..13)
    c.ellipse(35.0, 12.5, 4.5, 1.5, wh[6])
    # Golden croissants inside dome
    c.rect(33, 10, 35, 11, fw[4])
    c.px(34, 10, yl[4])
    c.rect(36, 10, 37, 11, fw[5])
    # Clear cloche dome arch
    c.ellipse_ring(35.0, 10.5, 4.2, 3.2, gl[5], steps=32)
    c.px(35, 7, gl[6])
    # Two stacks of paper takeout cups with kraft sleeves (x=41..45, y=5..13)
    c.rect(41, 6, 42, 13, wh[6])
    c.hline(41, 42, 9, cd[4])
    c.rect(44, 7, 45, 13, wh[5])
    c.hline(44, 45, 10, cd[4])

    # Right: Touchscreen POS Terminal & Card Pad (x=49..57, y=6..13)
    c.rect(50, 11, 55, 13, ku[2])
    c.rect(49, 6, 56, 11, ku[1])
    c.rect(50, 7, 55, 10, gl[4])

    c.outline_silhouette(wd[0], 1, 1, 62, 30)
    c.shadow_under(4, 61, 29, 30, sh)

    # Glowing espresso indicator LEDs & POS screen UI drawn AFTER outline
    c.px(10, 7, rd[4])
    c.px(12, 7, gr[5])
    c.hline(51, 54, 8, gl[6])
    c.hline(51, 53, 9, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-str-ref (3x3 = 48x48, Class B)
# Brightly lit open-front refrigerated display cooler packed with triangle kimbap, sandwiches, and milk cartons.
# ---------------------------------------------------------------------------
def make_str_ref() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    rd = R["red"]
    yl = R["yellow"]
    pk = R["pink"]
    bl = R["blue"]
    og = R["orange"]
    cr = R["cream"]
    wd = R["wood"]
    sh = R["asphalt"][0]

    # 3/4 Dark-Charcoal Top Canopy & Fresh Teal Fascia (x=3..44, y=3..10)
    c.rect(3, 3, 44, 7, ku[3])
    c.hline(3, 44, 3, ku[5])
    c.rect(3, 8, 44, 10, tl[3])
    c.hline(4, 43, 8, tl[4])

    # Outer Side Cheek Walls with Glass Windows (x=3..5, x=42..44, y=11..44)
    c.rect(3, 11, 44, 44, ku[2])
    c.rect(4, 13, 5, 36, gl[3])
    c.rect(42, 13, 43, 36, gl[2])

    # Brightly Lit Open Refrigerated Interior Cavity (x=6..41, y=11..38)
    c.rect(6, 11, 41, 38, cw[4])
    for sy in (17, 24, 31, 38):
        c.hline(6, 41, sy, st[5])      # stainless shelf lip
        c.hline(6, 41, sy + 1, tl[4])  # green price-tag strip

    # Shelf 1 (y=12..16): Rows of Nori Triangle Kimbap (Samgak-kimbap)
    for kx in range(8, 39, 5):
        c.poly([(kx, 16), (kx + 2, 12), (kx + 4, 16)], fl[0])
        tear_col = rd[4] if (kx // 5) % 2 == 0 else yl[4]
        c.vline(kx + 2, 13, 16, tear_col)

    # Shelf 2 (y=19..23): Club Sandwich Triangle Packs (bread + tomato/lettuce/egg)
    for sx in range(8, 39, 6):
        c.rect(sx, 19, sx + 4, 23, cr[6])
        c.line(sx, 23, sx + 4, 19, rd[4])
        c.line(sx + 1, 23, sx + 4, 20, fl[5])
        c.px(sx + 2, 21, yl[4])

    # Shelf 3 (y=26..30): Colorful Gable-Top Milk Cartons (strawberry, banana, fresh milk, cocoa)
    milks = [
        (8, pk[4], pk[5]), (12, pk[4], pk[5]),
        (16, yl[4], yl[5]), (20, yl[4], yl[5]),
        (24, wh[6], bl[4]), (28, wh[6], bl[4]),
        (32, bl[4], wh[6]), (36, wd[4], cr[5]),
    ]
    for mx, mcol, mtop in milks:
        c.rect(mx, 27, mx + 2, 30, mcol)
        c.hline(mx, mx + 2, 26, mtop)

    # Shelf 4 (y=33..37): Chilled Bottled Teas, Juices & Canned Coffees
    drinks = [gr_c for gr_c in (fl[4], fl[5], og[4], og[5], bl[4], tl[4], rd[3], wd[3], yl[4])]
    for idx, dcol in enumerate(drinks):
        dx = 8 + idx * 3 + (idx // 3)
        if dx + 1 <= 40:
            c.rect(dx, 34, dx + 1, 37, dcol)
            c.px(dx, 33, wh[6])

    # Lower Compressor Louvered Base & Digital Temp Window (x=3..44, y=39..45)
    c.rect(3, 39, 44, 44, ku[1])
    for lx in range(6, 32, 4):
        c.hline(lx, lx + 2, 41, ku[3])
        c.hline(lx, lx + 2, 43, ku[3])
    c.rect(35, 40, 41, 43, ku[0])

    c.outline_silhouette(ku[0], 1, 1, 46, 46)
    c.shadow_under(4, 45, 45, 46, sh)

    # Under-canopy bright white LED strips & cyan cooler digital temp readout drawn AFTER outline
    c.hline(7, 40, 11, wh[6])
    for sy in (18, 25, 32):
        for lx in range(8, 40, 4):
            c.px(lx, sy, wh[6])
    c.hline(19, 28, 9, wh[6])
    c.hline(36, 39, 41, gl[6])
    c.px(40, 42, gl[5])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-str-shf (3x2 = 48x32, Class B)
# Double-sided campus convenience store retail gondola shelf stocked with colorful snack bags and cup noodles.
# ---------------------------------------------------------------------------
def make_str_shf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    rd = R["red"]
    yl = R["yellow"]
    bl = R["blue"]
    gr = R["green"]
    og = R["orange"]
    pk = R["pink"]
    wd = R["wood"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Rear-Side Merchandise Tops peeking behind central gondola spine for 3/4 double-sided depth (y=4..7)
    for rx, rcol in ((7, bl[4]), (11, rd[4]), (15, yl[4]), (20, gr[4]), (25, og[4]), (30, pk[4]), (35, bl[4])):
        c.rect(rx, 4, rx + 3, 6, rcol)
        c.hline(rx, rx + 3, 4, wh[5])

    # Central Steel Gondola Spine Cap & Side Endcaps (x=3..44, y=6..28)
    c.rect(3, 6, 44, 8, cw[5])
    c.hline(3, 44, 6, wh[6])
    c.rect(3, 8, 44, 28, cw[3])
    c.rect(3, 8, 5, 28, cw[4])
    c.rect(42, 8, 44, 28, cw[2])

    # Three Front Retail Shelves with Yellow Price-Tag Rails (y=14, 20, 26)
    for sy in (9, 15, 21):
        c.rect(6, sy, 41, sy + 4, st[1])
    for ry in (14, 20, 26):
        c.hline(6, 41, ry, cw[5])
        if ry < 26:
            c.hline(6, 41, ry + 1, yl[4])

    # Top Shelf (y=9..13): Stacked Cup-Ramen Bowls
    cups = [rd[4], rd[3], yl[4], yl[5], bl[4], og[4], rd[4], gr[4], pk[4]]
    for idx, ccol in enumerate(cups):
        cx_n = 7 + idx * 4
        if cx_n + 2 <= 40:
            c.rect(cx_n, 10, cx_n + 2, 13, ccol)
            c.hline(cx_n, cx_n + 2, 9, wh[6])  # paper lid

    # Middle Shelf (y=16..19): Puffy Colorful Foil Potato-Chip & Snack Bags
    chips = [yl[4], rd[4], gr[4], bl[4], og[4], pk[4], yl[5], tl_c := R["teal"][4]]
    for idx, scol in enumerate(chips):
        sx = 7 + idx * 4 + (idx // 4)
        if sx + 3 <= 40:
            c.rect(sx, 16, sx + 3, 19, scol)
            c.hline(sx + 1, sx + 2, 17, wh[6])

    # Bottom Shelf (y=22..25): Multipack Ramen Bricks & Biscuit Boxes
    boxes = [(7, 11, rd[3]), (13, 17, og[4]), (19, 23, wd[4]), (25, 29, yl[4]), (31, 35, bl[3]), (37, 40, gr[3])]
    for bx0, bx1, bcol in boxes:
        c.rect(bx0, 22, bx1, 25, bcol)
        c.hline(bx0, bx1, 22, wh[5])

    # Dark Steel Gondola Base Kick-Plinth (y=27..28)
    c.rect(3, 27, 44, 28, ku[2])

    c.outline_silhouette(ku[0], 1, 2, 46, 30)
    c.shadow_under(4, 45, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-str-frz (3x2 = 48x32, Class B)
# Horizontal glass-lid chest freezer packed with colorful ice cream bars and cones.
# ---------------------------------------------------------------------------
def make_str_frz() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    gl = R["glass"]
    pk = R["pink"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    wd = R["wood"]
    ku = R["kuro"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # White Insulated Lower Chest Freezer Body (x=3..44, y=16..28)
    c.rect(3, 16, 44, 28, cw[4])
    c.rect(4, 17, 42, 26, wh[6])
    c.vline(3, 16, 28, wh[6])
    c.vline(44, 16, 28, cw[2])
    # Cheerful sky-blue & pink "ICE CREAM" graphic wave stripe across front (y=19..23)
    c.rect(5, 20, 32, 23, bl[4])
    c.hline(5, 32, 19, pk[4])
    for wx in (8, 14, 20, 26):
        c.rect(wx, 21, wx + 2, 22, wh[6])
    # Compressor vent louver & dark digital thermometer panel on bottom-right (x=34..42, y=19..26)
    c.rect(34, 19, 41, 21, ku[0])
    for ly in (23, 25):
        c.hline(34, 41, ly, st[3])
    c.rect(4, 28, 43, 28, ku[2])

    # 3/4 Slanted Twin Sliding-Glass Lid Top (x=3..44, y=6..15 -> 10px deep glass top!)
    c.rect(3, 6, 44, 15, bl[4])  # blue rubber bumper collar
    c.hline(3, 44, 6, bl[5])
    # Left & Right Sliding Glass Panes (x=5..23 and x=24..42, y=7..14)
    c.rect(5, 7, 42, 14, gl[3])

    # Wire Baskets & Colorful Ice Cream Bars/Cones visible inside freezer!
    ice_bins = [
        (6, 10, pk[4], pk[5]),    # strawberry bars
        (12, 16, gr[4], gr[5]),   # melon popsicles
        (18, 22, yl[4], yl[5]),   # banana/mango cones
        (25, 29, og[4], wh[6]),   # orange sherbet cups
        (31, 35, wd[3], cr := R["cream"][5]),  # choco crunch cones
        (37, 41, bl[5], wh[6]),   # soda ice pops
    ]
    for ix0, ix1, icol, ihi in ice_bins:
        c.rect(ix0, 8, ix1, 13, icol)
        c.hline(ix0, ix1, 8, ihi)
        c.vline(ix1 + 1, 7, 14, wh[5])  # white wire basket divider

    # Center sliding glass frame mullion, handles & diagonal frost/glass glints
    c.vline(23, 7, 14, cw[5])
    c.vline(24, 7, 14, st[4])
    c.vline(7, 9, 12, st[5])   # left slide handle
    c.vline(40, 9, 12, st[5])  # right slide handle
    for gx in (10, 17, 28, 36):
        c.line(gx, 13, gx + 3, 10, gl[6])

    c.outline_silhouette(bl[0], 1, 4, 46, 30)
    c.shadow_under(4, 45, 29, 30, sh)

    # Glowing "-18°" cyan freezer temperature LED drawn AFTER outline
    c.hline(35, 39, 20, gl[6])
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-str-bkr (2x2 = 32x32, Class B)
# Countertop glass bakery pastry display cabinet stocked with golden croissants, bagels, and muffins.
# ---------------------------------------------------------------------------
def make_str_bkr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    ch = R["cha"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    pk = R["pink"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Warm Oak Lower Pedestal Counter (x=4..27, y=19..28)
    c.rect(4, 19, 27, 28, cd[3])
    c.vline(4, 19, 28, cd[5])
    c.vline(27, 19, 28, wd[2])
    c.rect(6, 21, 25, 26, cd[4])
    c.frame(6, 21, 25, 26, wd[3])
    # Small brass bakery emblem plate in center
    c.rect(13, 23, 18, 24, ch[6])
    c.hline(4, 27, 28, wd[2])

    # 3/4 Glass Bakery Vitrine Case on Top (x=4..27, y=5..18)
    # 4px 3/4 flat glass top deck (x=5..26, y=5..8) with kraft pastry bag stack & tongs tray
    c.rect(5, 5, 26, 8, gl[4])
    c.frame(5, 5, 26, 8, ch[5])
    c.rect(8, 4, 13, 6, cd[5])   # kraft paper bags
    c.hline(17, 22, 6, st[6])    # silver pastry tongs

    # Glass front showcase body (x=4..27, y=8..18)
    c.rect(5, 9, 26, 18, gl[2])
    c.frame(4, 8, 27, 18, ch[5])
    c.hline(5, 26, 13, ch[5])  # middle pastry shelf

    # Upper Tray (y=10..12): Golden croissants & sesame bagels
    for px_c in (7, 12, 17, 22):
        c.rect(px_c, 10, px_c + 2, 12, fw[4])
        c.px(px_c + 1, 10, yl[5])

    # Lower Tray (y=15..17): Frosted berry & chocolate muffins on white parchment
    c.hline(6, 25, 17, wh[6])
    muffins = [(7, pk[4]), (11, wd[3]), (15, yl[4]), (19, pk[5]), (23, fw[5])]
    for mx, mtop in muffins:
        c.rect(mx, 16, mx + 1, 17, cd[4])
        c.hline(mx, mx + 1, 15, mtop)

    # Diagonal glass reflection streaks
    c.line(6, 12, 9, 9, gl[6])
    c.line(21, 17, 24, 14, gl[6])

    c.outline_silhouette(wd[0], 2, 2, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)

    # Warm golden bakery LED strip under top frame drawn AFTER outline
    for lx in range(7, 25, 3):
        c.px(lx, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-str-ram (2x2 = 32x32, Class B)
# Campus snack-bar counter fitted with dual induction instant-ramen cookers and hot water tap.
# ---------------------------------------------------------------------------
def make_str_ram() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # Snack-Bar Lower Cabinet with Red "RAMEN BAR" Graphic & Foil-Bowl Cubby (x=3..28, y=16..28)
    c.rect(3, 16, 28, 28, cw[4])
    c.vline(3, 16, 28, wh[6])
    c.vline(28, 16, 28, cw[2])
    c.rect(4, 17, 27, 19, rd[3])
    c.hline(6, 15, 18, wh[6])
    # Open lower cubby stacked with clean square foil ramen bowls (x=6..18, y=21..26)
    c.rect(6, 21, 18, 26, ku[1])
    for sx in (8, 13):
        c.rect(sx, 22, sx + 3, 25, st[5])
        c.hline(sx, sx + 3, 22, wh[6])
    c.rect(20, 21, 26, 26, cw[3])
    c.rect(3, 28, 28, 28, ku[2])

    # 3/4 Brushed-Steel Ramen Countertop (x=3..28, y=8..15 -> 8px top surface)
    c.rect(3, 8, 28, 15, st[5])
    c.hline(3, 28, 8, st[6])
    c.hline(3, 28, 15, st[3])

    # Cooker 1 (Left, x=5..11, y=9..14): Induction plate holding square foil bowl of simmering spicy ramen!
    c.rect(5, 9, 11, 14, ku[1])
    c.rect(6, 9, 10, 13, st[6])  # square foil ramen tray rim
    c.rect(7, 10, 9, 12, rd[3])  # spicy red broth
    c.px(7, 11, yl[4])           # curly noodles
    c.px(8, 10, fl[5])           # green onion garnish
    c.px(9, 11, wh[6])           # egg slice

    # Cooker 2 (Center, x=13..19, y=9..14): Black-glass induction cooker plate ready to cook
    c.rect(13, 9, 19, 14, ku[1])
    c.ellipse_ring(16.0, 11.5, 2.0, 1.3, ku[4], steps=20)

    # Tall Stainless Hot-Water Dispenser Tower on Right (x=21..26, y=3..13)
    c.rect(21, 3, 26, 5, st[6])
    c.rect(21, 5, 26, 13, st[4])
    c.vline(21, 4, 13, wh[6])
    c.rect(22, 8, 25, 12, ku[1])  # hot water alcove
    c.px(23, 8, rd[4])            # safety hot tap

    c.outline_silhouette(ku[0], 1, 1, 30, 30)
    c.shadow_under(4, 29, 29, 30, sh)

    # Glowing red induction burner ring, timer LEDs & water boiler lights drawn AFTER outline
    c.px(8, 14, rd[4])
    c.px(16, 11, rd[4])
    c.px(16, 14, gr[5])
    c.px(22, 6, rd[4])
    c.px(24, 6, gr[5])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-str-tbl (2x2 = 32x32, Class B)
# Bistro-style round white cafe table with two iced-coffee cups and slender chairs.
# ---------------------------------------------------------------------------
def make_str_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    ku = R["kuro"]
    ch = R["cha"]
    gr = R["green"]
    pk = R["pink"]
    fw = R["floorwood"]
    sh = R["asphalt"][0]

    # Left & Right Slender Bentwood Bistro Chairs facing inward (x=2..9 and x=22..29, y=9..27)
    # Left chair
    c.vline(3, 18, 27, ku[2])
    c.vline(7, 19, 27, ku[3])
    c.rect(2, 9, 4, 16, cd[4])
    c.vline(2, 9, 16, cd[5])
    c.ellipse(6.0, 17.5, 3.4, 1.8, cd[4])
    c.hline(4, 8, 17, cd[5])

    # Right chair
    c.vline(24, 19, 27, ku[3])
    c.vline(28, 18, 27, ku[2])
    c.rect(27, 9, 29, 16, cd[3])
    c.vline(28, 9, 16, cd[4])
    c.ellipse(25.0, 17.5, 3.4, 1.8, cd[3])
    c.hline(23, 27, 17, cd[4])

    # Central Matte-Charcoal Pedestal Column & Disc Foot (x=11..20, y=17..28)
    c.ellipse(15.5, 27.2, 4.5, 1.8, ku[2])
    c.hline(13, 17, 26, ku[4])
    c.rect(15, 17, 16, 26, ku[2])
    c.vline(15, 17, 26, ku[4])

    # Round White Carrara-Marble 3/4 Bistro Tabletop (cx=15.5, cy=13.5, rx=7.8, ry=4.4)
    c.ellipse(15.5, 14.3, 7.8, 4.4, ch[5])  # warm brass rim edge
    c.ellipse(15.5, 13.5, 7.6, 4.2, wh[6])
    # Subtle soft grey Carrara marble veining
    c.line(10, 13, 13, 11, cw[3])
    c.line(17, 15, 20, 13, cw[3])

    # Two Clear Iced-Latte Cups with Straws + Pastry Plate on Tabletop:
    # Left iced latte (x=12..13, y=8..13)
    c.rect(12, 10, 13, 13, wd[4])
    c.hline(12, 13, 10, wh[6])  # cold foam cap
    c.px(12, 8, gr[4])          # green straw
    c.px(12, 9, gr[4])

    # Right iced strawberry/caramel latte (x=18..19, y=9..14)
    c.rect(18, 11, 19, 14, cd[5])
    c.hline(18, 19, 11, wh[6])
    c.px(19, 9, pk[4])          # pink straw
    c.px(19, 10, pk[4])

    # Small white pastry saucer in center (x=14..16, y=14..15)
    c.hline(14, 16, 15, cw[4])
    c.hline(14, 15, 14, fw[4])

    c.outline_silhouette(ku[0], 0, 6, 31, 30)
    c.shadow_ellipse(15.8, 28.8, 5.0, 1.5, sh)
    c.shadow_under(3, 9, 27, 28, sh)
    c.shadow_under(23, 29, 27, 28, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-str-stl (1x2 = 16x32, Class A)
# Tall wooden-seat cafe counter barstool with dark steel footrest ring.
# ---------------------------------------------------------------------------
def make_str_stl() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cd = R["cedar"]
    wd = R["wood"]
    ku = R["kuro"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Four Splayed Matte-Dark Steel Legs (y=12..29)
    c.line(5, 12, 3, 29, ku[3])
    c.line(10, 12, 12, 29, ku[2])
    c.line(6, 12, 5, 27, ku[1])   # back-left leg
    c.line(9, 12, 10, 27, ku[1])  # back-right leg

    # Circular Steel Footrest Ring (cx=7.5, cy=22.0, rx=4.4, ry=1.6)
    c.ellipse_ring(7.5, 22.0, 4.4, 1.6, st[4], steps=32)
    c.hline(5, 9, 23, st[5])

    # Thick Turned Oak/Birch 3/4 Seat Disc (cx=7.5, cy=10.0, rx=5.2, ry=2.6)
    c.ellipse(7.5, 11.2, 5.2, 2.5, wd[3])  # turned front thickness
    c.ellipse(7.5, 10.0, 5.2, 2.5, cd[4])  # 3/4 wood seat top plane
    c.ellipse(7.2, 9.7, 3.8, 1.6, cd[5])
    c.hline(5, 9, 9, cd[6])
    # Low curved dark-steel backrest hoop at rear of seat (y=6..8)
    c.hline(5, 10, 6, ku[4])
    c.vline(4, 7, 9, ku[3])
    c.vline(11, 7, 9, ku[2])

    c.outline_silhouette(ku[0], 1, 4, 14, 30)
    c.shadow_ellipse(8.0, 29.0, 5.0, 1.6, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-str-chk (1x2 = 16x32, Class A)
# Sidewalk wooden chalkboard A-frame cafe sign advertising iced latte and pastries.
# ---------------------------------------------------------------------------
def make_str_chk() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cd = R["cedar"]
    wd = R["wood"]
    ku = R["kuro"]
    fl = R["foliage"]
    wh = R["white"]
    yl = R["yellow"]
    pk = R["pink"]
    tl = R["teal"]
    og = R["orange"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Rear A-Frame Folding Leg visible at 3/4 right angle (x=11..13, y=6..27)
    c.line(10, 6, 13, 27, wd[2])
    c.line(11, 6, 13, 26, wd[3])
    c.hline(10, 12, 19, ch[6])  # brass folding spreader bar

    # Front Wooden Chalkboard Frame tilted back slightly (x=2..11, y=4..29)
    c.rect(3, 4, 10, 25, cd[4])
    c.vline(3, 4, 28, cd[5])
    c.vline(2, 18, 29, cd[4])   # front-left foot flare
    c.vline(10, 4, 28, wd[3])
    c.vline(10, 25, 29, wd[3])  # front-right foot
    c.hline(3, 10, 4, cd[6])    # top 3/4 thickness bar

    # Dark Slate Chalkboard Face (x=4..9, y=6..23)
    c.rect(4, 6, 9, 23, fl[0])
    c.vline(4, 6, 23, ku[1])

    # Handwritten Pastel Chalk Art ("CAFE" + Iced Cup Icon + Menu Lines)
    c.hline(5, 8, 7, yl[5])     # "CAFE" chalk header
    # Tiny chalk coffee-cup doodle (x=5..7, y=10..14)
    c.rect(5, 11, 7, 14, wh[6])
    c.hline(5, 7, 12, og[4])
    c.px(7, 9, pk[4])           # straw
    c.px(7, 10, pk[4])
    # Menu & price chalk lines below
    c.hline(5, 8, 17, tl[5])
    c.hline(5, 7, 19, pk[5])
    c.hline(5, 8, 21, yl[4])

    c.outline_silhouette(wd[0], 0, 2, 15, 30)
    c.shadow_under(3, 14, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-str-pos (2x2 = 32x32, Class B)
# Compact campus store self-checkout terminal with glowing touchscreen, scanner glass, and bag rack.
# ---------------------------------------------------------------------------
def make_str_pos() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    bl = R["blue"]
    gl = R["glass"]
    tl = R["teal"]
    gr = R["green"]
    rd = R["red"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # Status Beacon Pole rising behind monitor (x=17..18, y=3..12)
    c.vline(17, 5, 12, st[4])
    c.rect(17, 3, 18, 4, gr[3])

    # Main Self-Checkout Pedestal Cabinet (x=4..19, y=16..28)
    c.rect(4, 16, 19, 28, cw[4])
    c.vline(4, 16, 28, wh[6])
    c.rect(5, 17, 18, 18, bl[4])  # campus store blue accent stripe
    # Receipt printer & coin/card slot on front cabinet
    c.rect(7, 20, 11, 23, ku[2])
    c.rect(8, 22, 10, 24, wh[6])  # paper receipt tail
    c.rect(4, 28, 19, 28, ku[2])

    # 3/4 Brushed-Stainless Barcode-Scanner Scale Deck (x=4..19, y=12..15)
    c.rect(4, 12, 19, 15, st[5])
    c.hline(4, 19, 12, st[6])
    # Inset emerald-glass flatbed barcode scanner window
    c.rect(7, 13, 14, 14, tl[2])

    # Pole-Mounted Touchscreen Monitor & Card Reader (x=6..16, y=5..12)
    c.rect(6, 5, 15, 11, ku[1])
    c.hline(6, 15, 5, ku[4])
    c.rect(7, 6, 14, 10, wh[6])
    # Side NFC/IC card PIN pad (x=16..18, y=9..12)
    c.rect(16, 9, 18, 12, ku[2])

    # Attached Right-Side Bagging Scale Platform & Hanging Shopping Bags (x=20..27, y=14..28)
    c.rect(20, 19, 27, 28, cw[3])
    c.rect(20, 17, 27, 18, st[5])
    # Chrome bag-rack arms & hanging white/kraft bags (y=13..24)
    c.hline(20, 27, 14, st[5])
    c.vline(21, 14, 17, st[4])
    c.vline(26, 14, 17, st[4])
    c.rect(21, 15, 24, 22, wh[6])  # white plastic T-shirt bag
    c.vline(24, 15, 22, cw[4])
    c.rect(25, 15, 26, 21, cd[5])  # paper bag

    c.outline_silhouette(ku[0], 2, 1, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)

    # Glowing lane-open green beacon, touchscreen UI, NFC LED & red laser scanner line drawn AFTER outline
    c.rect(17, 3, 18, 4, gr[5])
    c.hline(8, 13, 7, bl[4])
    c.hline(8, 11, 9, gr[4])
    c.hline(9, 12, 13, rd[4])  # red barcode laser line
    c.px(17, 10, gl[6])        # card reader cyan LED
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-str-bar", 4, 2, "Class B", make_str_bar),
    ("mc-w02-str-ref", 3, 3, "Class B", make_str_ref),
    ("mc-w02-str-shf", 3, 2, "Class B", make_str_shf),
    ("mc-w02-str-frz", 3, 2, "Class B", make_str_frz),
    ("mc-w02-str-bkr", 2, 2, "Class B", make_str_bkr),
    ("mc-w02-str-ram", 2, 2, "Class B", make_str_ram),
    ("mc-w02-str-tbl", 2, 2, "Class B", make_str_tbl),
    ("mc-w02-str-stl", 1, 2, "Class A", make_str_stl),
    ("mc-w02-str-chk", 1, 2, "Class A", make_str_chk),
    ("mc-w02-str-pos", 2, 2, "Class B", make_str_pos),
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
    cell_w, cell_h = 368, 404
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b04 Campus Cafe & Convenience Store (4x QA | fable-city.json)",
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

        stage_top = y0 + 12
        stage_zone_h = 276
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
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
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
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
