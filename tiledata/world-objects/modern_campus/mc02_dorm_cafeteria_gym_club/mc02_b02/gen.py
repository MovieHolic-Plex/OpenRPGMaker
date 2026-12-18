#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b02.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b02
Title: 기숙사 공용 세탁실·탕비실·우편함·라운지 (10)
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
# 1. mc-w02-lnd-wsh (3x2 = 48x32, Class B)
# Pair of stainless-and-white commercial coin-op front-loading dorm washing machines with soap suds visible.
# ---------------------------------------------------------------------------
def make_lnd_wsh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    pk = R["pink"]
    gr = R["green"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    for idx, (ux0, ux1) in enumerate(((3, 23), (24, 44))):
        # 3/4 Stainless & White Top Deck (y=5..10 -> 6px top plane)
        c.rect(ux0, 5, ux1, 10, cw[4])
        c.rect(ux0 + 1, 6, ux1 - 1, 9, wh[6])
        c.hline(ux0, ux1, 5, wh[6])
        # Coin-meter box mounted at back-right of each top deck
        c.rect(ux1 - 6, 3, ux1 - 2, 8, st[4])
        c.hline(ux1 - 6, ux1 - 2, 3, st[6])
        c.vline(ux1 - 4, 5, 7, ku[1])  # coin slot

        # Brushed-steel upper control fascia (y=11..14)
        c.rect(ux0, 11, ux1, 14, st[4])
        c.hline(ux0, ux1, 11, st[6])
        c.hline(ux0, ux1, 14, st[2])
        # Soap drawer on left, rotary knob in center, digital display on right
        c.rect(ux0 + 2, 12, ux0 + 6, 13, cw[5])
        c.rect(ux0 + 10, 12, ux0 + 11, 13, st[6])
        c.rect(ux1 - 6, 12, ux1 - 2, 13, ku[1])

        # White Enamel Lower Cabinet (y=15..28)
        c.rect(ux0, 15, ux1, 28, cw[3])
        c.rect(ux0 + 1, 15, ux1 - 2, 27, wh[5])
        c.vline(ux0, 15, 28, wh[6])
        c.vline(ux1, 15, 28, cw[1])
        c.hline(ux0 + 1, ux1 - 1, 28, st[2])  # kick plate

        # Round Chrome Porthole Door with Churning Water & Soap Suds
        cx_p = (ux0 + ux1) / 2.0
        cy_p = 21.5
        c.ellipse(cx_p, cy_p, 5.8, 5.4, st[3])
        c.ellipse_ring(cx_p, cy_p, 5.6, 5.2, st[6], steps=44)
        # Interior drum + churning water + colorful tumbling clothes + white soap suds
        c.ellipse(cx_p, cy_p, 4.3, 4.0, gl[2])
        # Lower half blue wash water & tumbling fabric
        for dy in range(0, 4):
            c.hline(int(cx_p - 3), int(cx_p + 3), int(cy_p + dy), bl[3 if dy < 2 else 2])
        if idx == 0:
            c.rect(int(cx_p - 2), int(cy_p), int(cx_p), int(cy_p + 2), rd[3])
            c.px(int(cx_p + 2), int(cy_p + 1), yl[4])
        else:
            c.rect(int(cx_p - 1), int(cy_p), int(cx_p + 2), int(cy_p + 2), yl[3])
        # Frothy white soap suds wave across mid-window
        for sx in range(int(cx_p - 3), int(cx_p + 4)):
            sy = int(cy_p - 1 + ((sx + idx) % 2))
            c.px(sx, sy, wh[6])
            c.px(sx, sy + 1, gl[6])
        # Door latch handle on right of ring
        c.rect(int(cx_p + 5), int(cy_p - 1), int(cx_p + 6), int(cy_p + 1), st[2])

    # Small blue plastic laundry caddy & pink softener bottle sitting on left washer top (x=6..14, y=2..8)
    c.rect(6, 5, 11, 8, bl[4])
    c.hline(6, 11, 5, bl[5])
    c.rect(12, 3, 14, 8, pk[4])
    c.hline(12, 13, 2, wh[6])

    c.outline_silhouette(st[0], 1, 1, 46, 30)
    c.shadow_under(4, 45, 29, 30, sh)

    # Glowing wash-cycle LEDs drawn AFTER outline
    c.px(18, 12, gr[5])
    c.px(20, 12, gl[6])
    c.px(39, 12, gr[5])
    c.px(41, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-lnd-dry (2x3 = 32x48, Class B)
# Stacked commercial dual tumble dryer unit with round glass doors and digital timer LEDs.
# ---------------------------------------------------------------------------
def make_lnd_dry() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    gl = R["glass"]
    yl = R["yellow"]
    pk = R["pink"]
    cr = R["cream"]
    rd = R["red"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # 3/4 Top Plane of Dryer Tower (x=4..27, y=4..8) + Galvanized Exhaust Collar (x=13..18, y=2..6)
    c.rect(4, 4, 27, 8, cw[4])
    c.rect(5, 5, 26, 7, wh[6])
    c.hline(4, 27, 4, wh[6])
    c.ellipse(15.5, 4.5, 3.0, 1.5, st[4])
    c.rect(13, 2, 18, 4, st[4])
    c.hline(13, 18, 2, st[6])

    # Main Tower Body (x=4..27, y=9..45)
    c.rect(4, 9, 27, 45, cw[3])
    c.rect(5, 9, 25, 44, wh[5])
    c.vline(4, 9, 45, wh[6])
    c.vline(27, 9, 45, cw[1])

    # Upper & Lower Round Glass Tumble Doors (cy=16.0 and cy=35.5)
    for idx, cy_d in enumerate((16.0, 35.5)):
        c.ellipse(15.5, cy_d, 6.4, 5.8, ku[2])
        c.ellipse_ring(15.5, cy_d, 6.2, 5.6, st[5], steps=48)
        c.ellipse(15.5, cy_d, 4.8, 4.3, ku[1])
        # Warm tumbling clothes inside drum
        if idx == 0:
            c.poly([(12, 16), (16, 14), (19, 17), (14, 19)], yl[4])
            c.poly([(15, 17), (19, 15), (20, 18), (16, 19)], pk[4])
            c.px(13, 14, gl[5])
            c.px(14, 13, wh[6])
        else:
            c.poly([(12, 35), (17, 34), (19, 38), (13, 38)], cr[5])
            c.poly([(15, 36), (19, 35), (19, 38), (16, 39)], R["blue"][4])
            c.px(13, 33, gl[5])
            c.px(14, 32, wh[6])
        # Door handle tab on right
        c.rect(21, int(cy_d - 1), 22, int(cy_d + 1), ku[3])

    # Central Shared Coin-Op & Digital Timer Panel (x=4..27, y=24..28)
    c.rect(4, 24, 27, 28, st[3])
    c.hline(4, 27, 24, st[5])
    c.hline(4, 27, 28, st[1])
    # Dual digital timer windows + coin slots
    c.rect(6, 25, 11, 27, ku[0])
    c.rect(14, 25, 19, 27, ku[0])
    c.vline(23, 25, 27, ku[1])
    c.vline(25, 25, 27, ku[1])

    # Bottom louvered kick grille (y=43..45)
    c.rect(5, 43, 26, 44, st[2])
    for lx in range(7, 25, 3):
        c.hline(lx, lx + 1, 43, st[4])

    c.outline_silhouette(st[0], 2, 1, 29, 46)
    c.shadow_under(5, 29, 45, 46, sh)

    # Glowing digital timer LEDs drawn AFTER outline
    c.hline(7, 8, 26, rd[4])
    c.px(10, 26, gr[5])
    c.hline(15, 16, 26, yl[5])
    c.px(18, 26, gr[5])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-lnd-tbl (3x2 = 48x32, Class B)
# Laminate laundry-room folding table topped with neatly folded towels and detergent jugs.
# ---------------------------------------------------------------------------
def make_lnd_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    bl = R["blue"]
    pk = R["pink"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    nv = R["navy"]
    sh = R["asphalt"][0]

    # Recessed back steel legs & lower wire storage rack (y=17..28)
    for lx in (9, 38):
        c.rect(lx, 17, lx + 1, 26, st[1])
    c.rect(7, 23, 40, 25, st[3])
    c.hline(7, 40, 23, st[5])
    for wx in range(9, 40, 3):
        c.vline(wx, 23, 25, st[2])

    # Front tubular steel folding legs (x=5..6, x=41..42, y=17..29)
    for lx in (5, 41):
        c.rect(lx, 17, lx + 1, 29, st[3])
        c.vline(lx, 17, 28, st[5])

    # Wide 3/4 White Laminate Tabletop (x=3..44, y=8..16 -> 9px top surface)
    c.rect(3, 8, 44, 16, cw[4])
    c.rect(4, 9, 43, 15, wh[6])
    c.hline(3, 44, 8, wh[6])
    # Brushed-aluminum bumper edge trim (y=16..17)
    c.hline(3, 44, 16, st[5])
    c.hline(3, 44, 17, st[2])

    # Stack 1: Neatly folded sky-blue & white bath towels (x=7..15, y=4..13)
    c.rect(7, 11, 15, 13, bl[3])
    c.hline(7, 15, 11, bl[4])
    c.rect(7, 8, 15, 10, wh[5])
    c.hline(7, 15, 8, wh[6])
    c.rect(7, 5, 15, 7, bl[4])
    c.rect(8, 4, 14, 5, bl[5])

    # Stack 2: Folded pastel coral-pink & cream hand towels (x=17..24, y=6..14)
    c.rect(17, 12, 24, 14, cr[4])
    c.hline(17, 24, 12, cr[6])
    c.rect(17, 9, 24, 11, pk[3])
    c.hline(17, 24, 9, pk[4])
    c.rect(17, 7, 24, 8, yl[4])
    c.hline(18, 23, 6, yl[5])

    # Folded navy T-shirt in front-center (x=25..30, y=11..14)
    c.rect(25, 11, 30, 14, nv[3])
    c.hline(25, 30, 11, nv[4])

    # Heavy Blue Detergent Jug with Orange Measuring Cap (x=32..36, y=5..13)
    c.rect(32, 7, 36, 13, bl[3])
    c.vline(32, 7, 13, bl[4])
    c.px(36, 9, wh[6])  # handle cutout
    c.rect(33, 9, 34, 11, og[4])  # front label
    c.hline(33, 35, 5, og[4])
    c.hline(33, 35, 6, og[3])

    # Pink Fabric Softener Bottle on Right (x=38..41, y=6..13)
    c.rect(38, 8, 41, 13, pk[4])
    c.vline(38, 8, 13, pk[5])
    c.hline(39, 40, 6, wh[6])
    c.hline(39, 40, 7, wh[5])

    c.outline_silhouette(st[0], 1, 2, 46, 30)
    c.shadow_under(5, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-lnd-irn (2x2 = 32x32, Class B)
# Fold-out striped cloth ironing board holding an upright teal steam iron.
# ---------------------------------------------------------------------------
def make_lnd_irn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    ku = R["kuro"]
    cr = R["cream"]
    bl = R["blue"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Crossed Folding Tubular Steel X-Legs (x=8..23, y=16..29)
    c.line(8, 28, 22, 16, st[3])
    c.line(8, 29, 23, 16, st[2])
    c.line(9, 16, 23, 28, st[5])
    c.line(9, 17, 22, 29, st[4])
    # Center pivot bolt & rubber floor caps
    c.px(15, 22, wh[6])
    c.rect(7, 28, 9, 29, ku[2])
    c.rect(22, 28, 24, 29, ku[2])

    # Tapered 3/4 Surfboard-Shaped Ironing Board Top (x=2..25, y=11..16)
    c.poly([(2, 13.5), (6, 11), (25, 11), (25, 16), (6, 16)], cr[5])
    c.hline(6, 25, 16, st[3])  # board steel rim underneath
    # Pastel sky-blue woven stripes across ironing cover
    for sx in range(5, 25, 3):
        y_top = 12 if sx < 7 else 11
        y_bot = 15
        c.vline(sx, y_top, y_bot, bl[5])
    c.hline(7, 24, 11, cr[6])

    # Crisp white shirt sleeve draped over center of board (x=11..17, y=11..19)
    c.rect(11, 11, 17, 18, wh[5])
    c.rect(12, 12, 16, 17, wh[6])
    c.hline(11, 17, 18, wh[3])

    # Chrome Wire Iron Rest Tray on Right End (x=25..29, y=11..16)
    c.frame(25, 11, 29, 16, st[5])
    c.hline(25, 29, 13, st[3])

    # Upright Teal-and-White Steam Iron parked on right rest (x=24..28, y=5..14)
    c.poly([(25, 5), (27, 5), (28, 13), (24, 13)], tl[4])
    c.vline(25, 6, 12, tl[5])
    c.vline(26, 6, 12, wh[6])
    c.vline(28, 7, 12, st[5])  # vertical chrome soleplate
    c.hline(24, 28, 13, ku[2])  # heel rest

    c.outline_silhouette(st[0], 0, 3, 31, 30)
    c.shadow_under(7, 26, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-lnd-kch (4x2 = 64x32, Class B)
# Compact dorm kitchenette counter featuring microwave oven, electric toaster, sink, and dish rack.
# ---------------------------------------------------------------------------
def make_lnd_kch() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl_r = R["tile"]
    ku = R["kuro"]
    rd = R["red"]
    bl = R["blue"]
    gr = R["green"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Ceramic tile low backsplash strip along back edge (x=3..60, y=7..9)
    c.rect(3, 7, 60, 9, tl_r[5])
    c.hline(3, 60, 7, tl_r[6])
    for tx in range(7, 59, 4):
        c.vline(tx, 7, 9, tl_r[4])

    # 3/4 Light-Stone / Laminate Countertop (x=3..60, y=10..15 -> 6px deep top plane)
    c.rect(3, 10, 60, 15, cr[5])
    c.hline(3, 60, 10, cr[6])
    c.hline(3, 60, 15, cr[3])
    c.hline(3, 60, 16, wd[2])  # counter overhang shadow

    # Birch Lower Kitchenette Cabinets (x=4..59, y=17..29)
    c.rect(4, 17, 59, 28, cd[3])
    # Four lower cabinet bays (doors + silverware drawers)
    for bx0, bx1, has_drw in ((6, 17, True), (19, 30, True), (32, 44, False), (46, 57, True)):
        if has_drw:
            c.rect(bx0, 17, bx1, 19, cd[4])
            c.hline(bx0, bx1, 17, cd[5])
            mx = (bx0 + bx1) // 2
            c.hline(mx - 1, mx + 1, 18, st[5])
            c.rect(bx0, 21, bx1, 27, cd[4])
            c.frame(bx0, 21, bx1, 27, cd[2])
            c.vline(bx1 - 2, 23, 25, st[5])
        else:
            # Under-sink double doors
            mx = (bx0 + bx1) // 2
            c.rect(bx0, 18, mx - 1, 27, cd[4])
            c.rect(mx + 1, 18, bx1, 27, cd[4])
            c.vline(mx - 2, 21, 23, st[5])
            c.vline(mx + 2, 21, 23, st[5])
    c.rect(4, 28, 59, 29, wd[2])  # recessed toe-kick

    # Station 1 (Left): Countertop Microwave Oven (x=5..17, y=4..13)
    c.rect(5, 4, 17, 6, cw[5])  # 3/4 microwave top
    c.hline(5, 17, 4, wh[6])
    c.rect(5, 7, 17, 13, cw[3])
    c.rect(6, 8, 13, 12, ku[1])  # dark window
    c.rect(14, 8, 16, 12, ku[2])  # keypad strip
    c.vline(13, 8, 12, st[5])    # pull handle

    # Station 2 (Mid-Left): Red 2-Slice Electric Toaster with Toast (x=20..26, y=7..13)
    c.rect(21, 6, 22, 7, cd[5])  # toast slice 1
    c.rect(24, 6, 25, 7, cd[5])  # toast slice 2
    c.rect(20, 8, 26, 13, rd[3])
    c.hline(20, 26, 8, st[6])
    c.vline(20, 9, 12, rd[4])
    c.px(26, 10, ku[2])  # lever

    # Station 3 (Mid-Right): Inset Stainless Sink & Gooseneck Faucet (x=30..44, y=3..14)
    c.rect(30, 11, 43, 14, st[4])
    c.rect(31, 11, 42, 13, st[2])
    c.hline(31, 42, 11, st[1])
    c.px(36, 13, ku[1])  # drain
    # High-arch chrome faucet
    c.vline(36, 4, 10, st[5])
    c.hline(36, 38, 4, st[6])
    c.vline(38, 4, 6, st[5])
    # Blue dish-soap dispenser bottle
    c.rect(44, 9, 45, 13, bl[4])
    c.px(44, 8, wh[6])

    # Station 4 (Right): Wire Dish Rack with Plates & Mugs (x=47..58, y=7..14)
    c.rect(47, 11, 58, 14, st[3])
    c.frame(47, 10, 58, 14, st[5])
    # Upright ceramic plates in rack slots
    for px_d, pcol in ((49, wh[6]), (51, wh[5]), (53, bl[5]), (55, wh[6])):
        c.vline(px_d, 7, 12, pcol)
    # Yellow mug on end of rack
    c.rect(56, 10, 57, 12, yl[4])

    c.outline_silhouette(wd[0], 1, 2, 62, 30)
    c.shadow_under(5, 60, 29, 30, sh)

    # Glowing microwave interior warm light & green LED clock drawn AFTER outline
    c.rect(8, 9, 11, 11, yl[4])
    c.px(9, 10, yl[5])
    c.hline(15, 16, 8, gr[5])
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-lnd-tv (3x2 = 48x32, Class B, hang=True)
# Sleek wall-mounted 65-inch flatscreen lounge television showing a bright sports broadcast.
# ---------------------------------------------------------------------------
def make_lnd_tv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    lw = R["lawn"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    wh = R["white"]
    yl = R["yellow"]
    gl = R["glass"]

    # hang=True: Wall-mounted flatscreen + soundbar, ZERO floor cast shadow!
    # Rear steel VESA wall-mount bracket peeking 1px behind top/sides
    c.rect(16, 3, 31, 4, st[2])

    # Sleek ultra-thin 65-inch Charcoal Bezel with 2px 3/4 top rim (x=3..44, y=4..24)
    c.rect(3, 4, 44, 5, ku[4])
    c.hline(3, 44, 4, ku[5])
    c.rect(3, 5, 44, 24, ku[1])
    c.frame(3, 5, 44, 24, ku[2])

    # Active 16:9 Sports Broadcast Screen (x=5..42, y=7..22)
    # Upper stadium crowd & floodlit banners (y=7..10)
    c.rect(5, 7, 42, 9, nv[2])
    for sx in range(6, 42, 3):
        c.px(sx, 8, nv[4])
        c.px(sx + 1, 9, bl[4])
    c.hline(5, 42, 10, rd[3])  # stadium perimeter ad board

    # Lush green soccer pitch in perspective (y=11..22)
    for py in range(11, 23):
        stripe = lw[4] if ((py - 11) // 2) % 2 == 0 else lw[3]
        c.hline(5, 42, py, stripe)
    # Crisp white pitch markings (touchline, halfway line, center circle, penalty box)
    c.vline(23, 11, 22, wh[5])
    c.ellipse_ring(23.5, 16.5, 4.5, 2.5, wh[5], steps=28)
    c.frame(5, 13, 10, 20, wh[5])
    c.frame(37, 13, 42, 20, wh[5])

    # Tiny soccer players on pitch (red team vs blue team + white ball)
    for rx_p, ry_p in ((14, 15), (20, 18), (29, 14)):
        c.px(rx_p, ry_p, rd[4])
        c.px(rx_p, ry_p + 1, wh[6])
    for bx_p, by_p in ((17, 13), (26, 17), (34, 16)):
        c.px(bx_p, by_p, bl[5])
        c.px(bx_p, by_p + 1, nv[1])

    # Wall-mounted slim soundbar speaker directly below TV (x=11..36, y=26..28)
    c.rect(11, 26, 36, 28, ku[2])
    c.hline(11, 36, 26, ku[4])
    for gx in range(13, 35, 2):
        c.px(gx, 27, ku[1])

    c.outline_silhouette(ku[0], 1, 2, 46, 30)

    # Broadcast score bug, stadium floodlight glints & power LED drawn AFTER outline
    c.rect(7, 8, 13, 9, ku[0])
    c.px(8, 8, rd[4])
    c.px(10, 8, wh[6])
    c.px(12, 8, bl[5])
    for fx in (11, 23, 36):
        c.px(fx, 7, wh[6])
    c.px(25, 16, wh[6])  # glowing soccer ball
    c.px(42, 24, rd[4])  # TV bezel status LED
    c.px(23, 27, gl[6])  # soundbar cyan LED
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-lnd-gme (3x2 = 48x32, Class B)
# Classic wooden dorm-lounge foosball table soccer game with chrome rods and miniature players.
# ---------------------------------------------------------------------------
def make_lnd_gme() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    lw = R["lawn"]
    st = R["steel"]
    ku = R["kuro"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Protruding rear rod tips & handles behind back rim (y=4..6)
    rod_xs = [12, 17, 22, 26, 31, 36]
    for idx, rx in enumerate(rod_xs):
        c.vline(rx, 5, 7, st[5])
        if idx % 2 == 0:
            c.rect(rx, 3, rx + 1, 5, ku[2])  # rear grip handle for opposing side

    # Sturdy Angled Wood Legs (x=6..9, x=38..41, y=19..29) + back legs
    c.rect(10, 19, 12, 26, wd[1])
    c.rect(35, 19, 37, 26, wd[1])
    for lx in (6, 38):
        c.rect(lx, 19, lx + 3, 28, wd[3])
        c.vline(lx, 19, 28, cd[4])
        c.hline(lx, lx + 3, 29, st[5])  # chrome leg leveler foot
    c.hline(9, 38, 24, wd[2])  # cross brace

    # Foosball Table 3/4 Rim & Recessed Green Pitch (x=5..42, y=6..15)
    c.rect(5, 6, 42, 15, cd[4])
    c.hline(5, 42, 6, cd[6])
    # Recessed green field inside wooden walls (x=8..39, y=8..14)
    c.rect(8, 8, 39, 14, lw[3])
    c.hline(8, 39, 8, lw[1])  # inner back wall shadow
    # White pitch lines & goal boxes
    c.vline(23, 9, 14, wh[5])
    c.frame(8, 10, 10, 13, wh[5])
    c.frame(37, 10, 39, 13, wh[5])
    # Abacus score beads on left & right end rails
    c.hline(6, 7, 10, rd[4])
    c.hline(40, 41, 10, bl[4])

    # Six Chrome Rods spanning across pitch with Red & Blue Miniature Players
    for idx, rx in enumerate(rod_xs):
        c.vline(rx, 8, 14, st[6])
        pcol = rd[4] if idx % 2 == 0 else bl[4]
        for py in (9, 11, 13):
            c.px(rx, py, pcol)
            c.px(rx + 1, py, wh[6] if idx % 2 == 0 else bl[5])
    # Tiny white foosball mid-field
    c.px(24, 12, wh[6])

    # Oak Cabinet Front Side Apron (x=5..42, y=15..20)
    c.rect(5, 15, 42, 20, wd[3])
    c.hline(5, 42, 15, cd[5])
    c.hline(5, 42, 20, wd[1])
    # Center ball-return pocket slot
    c.rect(21, 17, 26, 19, ku[1])
    # Protruding front chrome rods & black grip handles (y=16..20)
    for idx, rx in enumerate(rod_xs):
        c.px(rx, 16, st[6])
        if idx % 2 == 1:
            c.rect(rx, 17, rx + 1, 19, ku[2])
            c.px(rx, 17, ku[4])
        else:
            c.px(rx, 17, st[5])

    c.outline_silhouette(wd[0], 3, 2, 44, 30)
    c.shadow_under(6, 43, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-lnd-ml (3x3 = 48x48, Class B)
# Brushed-steel bank of numbered dormitory student mail slots with parcel locker doors below.
# ---------------------------------------------------------------------------
def make_lnd_ml() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["steel"]
    cw = R["coolwhite"]
    wd = R["wood"]
    cd = R["cedar"]
    ku = R["kuro"]
    yl = R["yellow"]
    wh = R["white"]
    rd = R["red"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Architectural wood-and-steel surround frame + 3/4 Top Hood (x=3..44, y=3..8)
    c.rect(3, 3, 44, 8, cd[3])
    c.rect(4, 4, 43, 7, st[5])
    c.hline(3, 44, 3, cd[5])
    c.hline(3, 44, 8, wd[2])

    # Main Brushed-Steel Mailbox Cabinet Body (x=4..43, y=9..44)
    c.rect(4, 9, 43, 44, st[3])
    c.vline(4, 9, 44, cd[4])
    c.vline(43, 9, 44, wd[2])

    # Upper Section: 6 cols x 4 rows = 24 Numbered Student Mail Cubbies (y=10..29)
    for row in range(4):
        ry0 = 10 + row * 5
        for col in range(6):
            cx0 = 6 + col * 6
            cx1 = cx0 + 4
            c.rect(cx0, ry0, cx1, ry0 + 3, st[4])
            c.hline(cx0, cx1, ry0, st[6])
            # Dark horizontal mail viewing slot
            c.hline(cx0 + 1, cx1 - 1, ry0 + 2, ku[1])
            # Brass room-number tag top-left
            c.px(cx0 + 1, ry0 + 1, yl[4])
            # White letter / red flyer / manila envelope peeking inside selected slots
            if (row * 6 + col) in (1, 4, 8, 11, 14, 19, 21):
                col_mail = wh[6] if (col % 2 == 0) else (rd[4] if col == 1 else cr[5])
                c.hline(cx0 + 1, cx0 + 2, ry0 + 2, col_mail)

    # Divider ledge between mail slots & parcel lockers (y=30..31)
    c.hline(5, 42, 30, st[6])
    c.hline(5, 42, 31, st[1])

    # Lower Section: 4 Heavy Parcel Locker Doors (y=32..42)
    for px0, px1 in ((6, 13), (15, 22), (25, 32), (34, 41)):
        c.rect(px0, 32, px1, 42, st[4])
        c.frame(px0, 32, px1, 42, st[2])
        c.vline(px0 + 1, 33, 41, st[5])
        c.hline(px0 + 1, px1 - 1, 33, cw[5])
        # Keyhole & parcel locker number plate
        c.rect(px0 + 2, 34, px0 + 3, 35, yl[4])
        c.vline(px1 - 2, 36, 38, ku[2])
        c.px(px1 - 2, 36, wh[6])

    # Dark recessed steel plinth kick-base (y=43..45)
    c.rect(4, 43, 43, 45, ku[2])
    c.hline(5, 42, 43, st[2])

    c.outline_silhouette(st[0], 1, 1, 46, 46)
    c.shadow_under(5, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-lnd-drk (2x2 = 32x32, Class B)
# Compact wall-side laundry detergent box dispenser vending machine with coin mechanism.
# ---------------------------------------------------------------------------
def make_lnd_drk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    ku = R["kuro"]
    og = R["orange"]
    pk = R["pink"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # 3/4 Royal-Blue Vending Cabinet Top Plane (x=5..26, y=3..7 -> 5px top plane)
    c.rect(5, 3, 26, 7, bl[4])
    c.hline(5, 26, 3, bl[5])
    c.vline(5, 3, 7, bl[5])

    # Main Cabinet Body (x=5..26, y=8..28)
    c.rect(5, 8, 26, 28, bl[3])
    c.vline(5, 8, 28, bl[4])
    c.vline(26, 8, 28, nv[2])
    # Top header marquee bar ("SOAP" badge stripe)
    c.rect(7, 8, 24, 9, wh[6])
    c.hline(9, 15, 8, bl[4])
    c.hline(17, 21, 8, og[4])

    # Left Glass Showcase Window displaying 3 columns of mini detergent boxes (x=7..18, y=11..21)
    c.rect(7, 11, 18, 21, gl[1])
    c.frame(7, 11, 18, 21, cw[4])
    # Col 1: Orange detergent boxes; Col 2: Sky-blue pods; Col 3: Pink softener sheets
    for sy in (12, 15, 18):
        c.rect(8, sy, 10, sy + 1, og[4])
        c.px(8, sy, og[5])
        c.rect(12, sy, 14, sy + 1, bl[5])
        c.px(12, sy, wh[6])
        c.rect(16, sy, 17, sy + 1, pk[4])
        c.px(16, sy, pk[5])

    # Right Brushed-Steel Coin Mechanism & Selection Knobs (x=20..24, y=11..22)
    c.rect(20, 11, 24, 22, st[4])
    c.vline(20, 11, 22, st[5])
    c.vline(22, 13, 14, ku[1])  # coin slot
    for ky in (16, 18, 20):
        c.px(21, ky, st[6])
        c.px(23, ky, ku[2])

    # Lower Delivery Push-Flap Bin (x=7..18, y=23..26)
    c.rect(7, 23, 18, 26, ku[1])
    c.hline(7, 18, 23, st[4])
    c.hline(8, 17, 24, ku[3])

    # Leveling feet (y=29)
    c.rect(6, 29, 8, 29, ku[2])
    c.rect(23, 29, 25, 29, ku[2])

    c.outline_silhouette(nv[0], 3, 1, 28, 30)
    c.shadow_under(6, 27, 29, 30, sh)

    # Glowing window backlight glint & green coin-ready LED drawn AFTER outline
    c.line(8, 13, 10, 11, gl[6])
    c.px(22, 12, gr[5])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-lnd-rac (2x2 = 32x32, Class B)
# Collapsible chrome wing drying rack draped with freshly washed shirts and socks.
# ---------------------------------------------------------------------------
def make_lnd_rac() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    bl = R["blue"]
    rd = R["red"]
    wh = R["white"]
    nv = R["navy"]
    yl = R["yellow"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Collapsible Chrome Crossed A/X-Legs & Floor Bars (x=8..23, y=14..29)
    c.hline(8, 23, 28, st[3])  # back floor bar
    c.line(9, 28, 20, 14, st[3])
    c.line(22, 28, 11, 14, st[3])
    c.line(8, 14, 21, 29, st[5])
    c.line(23, 14, 10, 29, st[5])
    c.hline(9, 22, 29, st[5])  # front floor bar

    # Center Horizontal Wire Drying Grid (x=8..23, y=11..14)
    c.frame(8, 11, 23, 14, st[5])
    c.hline(8, 23, 12, st[4])
    c.hline(8, 23, 13, st[4])

    # Left & Right Raised Gull-Wing Extensions (x=2..8 and x=23..29, y=7..14)
    # Left wing
    c.line(8, 11, 2, 7, st[6])
    c.line(8, 14, 2, 10, st[5])
    c.vline(2, 7, 10, st[6])
    c.line(5, 9, 5, 12, st[4])
    # Right wing
    c.line(23, 11, 29, 7, st[5])
    c.line(23, 14, 29, 10, st[4])
    c.vline(29, 7, 10, st[5])
    c.line(26, 9, 26, 12, st[4])
    # Blue plastic hinge joints
    c.px(8, 14, bl[4])
    c.px(23, 14, bl[4])

    # Freshly Washed Clothes Draped on Rack:
    # 1) Coral-red T-shirt hanging from center-left bar (x=9..13, y=12..21)
    c.rect(9, 12, 13, 21, rd[3])
    c.vline(9, 12, 20, rd[4])
    c.hline(9, 13, 12, rd[5])
    c.hline(9, 13, 20, wh[5])  # hem stripe

    # 2) Crisp white & sky-blue striped towel in center (x=15..19, y=12..22)
    c.rect(15, 12, 19, 22, wh[5])
    c.vline(15, 12, 22, wh[6])
    c.hline(15, 19, 15, bl[4])
    c.hline(15, 19, 19, bl[4])

    # 3) Navy gym shorts on center-right (x=20..22, y=12..18)
    c.rect(20, 12, 22, 18, nv[3])
    c.vline(20, 12, 18, nv[4])

    # 4) Colorful socks clipped to raised wings (yellow socks left, teal socks right)
    c.rect(3, 9, 4, 13, yl[4])
    c.px(3, 13, wh[6])
    c.rect(6, 10, 7, 14, yl[4])
    c.rect(25, 10, 26, 14, tl[4])
    c.rect(27, 9, 28, 13, tl[4])
    c.px(28, 13, wh[6])

    c.outline_silhouette(st[0], 0, 5, 31, 30)
    c.shadow_under(8, 24, 29, 30, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-lnd-wsh", 3, 2, "Class B", make_lnd_wsh),
    ("mc-w02-lnd-dry", 2, 3, "Class B", make_lnd_dry),
    ("mc-w02-lnd-tbl", 3, 2, "Class B", make_lnd_tbl),
    ("mc-w02-lnd-irn", 2, 2, "Class B", make_lnd_irn),
    ("mc-w02-lnd-kch", 4, 2, "Class B", make_lnd_kch),
    ("mc-w02-lnd-tv", 3, 2, "Class B (hang)", make_lnd_tv),
    ("mc-w02-lnd-gme", 3, 2, "Class B", make_lnd_gme),
    ("mc-w02-lnd-ml", 3, 3, "Class B", make_lnd_ml),
    ("mc-w02-lnd-drk", 2, 2, "Class B", make_lnd_drk),
    ("mc-w02-lnd-rac", 2, 2, "Class B", make_lnd_rac),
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
        "MC02 Modern Campus - Batch mc02_b02 Dorm Laundry, Kitchenette & Lounge (4x QA | fable-city.json)",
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

    verify_against_catalog("mc02_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
