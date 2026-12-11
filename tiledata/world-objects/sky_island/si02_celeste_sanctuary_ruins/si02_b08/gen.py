#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b08.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b08
Title: 천공 의회 홀·황금 옥좌·날개 배너·의식용 향로 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects hang:true on thr-bnr and decal:true on thr-crp)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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
# 1. si-w02-thr-kng (3x4 = 48x64, Class A)
# Grand white-marble and gold-leaf celestial throne upholstered in deep sky-blue velvet.
# ---------------------------------------------------------------------------
def make_thr_kng() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    ink = R["ink"]

    # Two-tier octagonal white-marble dais with royal azure runner carpet (y=44..59)
    # Tier 1 lower step (x=4..43, y=49..59)
    c.chamfer_rect(4, 50, 43, 59, 4, cw[1])
    c.chamfer_rect(5, 49, 42, 56, 4, wh[5])
    c.hline(9, 38, 49, wh[6])
    c.hline(8, 39, 57, og[4])
    # Tier 2 upper step (x=8..39, y=44..52)
    c.chamfer_rect(8, 45, 39, 52, 3, cw[2])
    c.chamfer_rect(9, 44, 38, 49, 3, wh[5])
    c.hline(12, 35, 44, wh[6])
    c.hline(11, 36, 50, og[4])

    # Royal azure velvet stair runner cascading down center of dais (x=18..29, y=44..59)
    c.rect(18, 44, 29, 59, bl[2])
    c.rect(19, 44, 28, 59, bl[3])
    c.vline(18, 44, 59, og[4])
    c.vline(29, 44, 59, og[4])
    c.hline(19, 28, 49, bl[4])
    c.hline(19, 28, 54, bl[4])
    c.hline(18, 29, 59, yl[4])

    # Sweeping golden angel wings fanning behind throne backrest (x=4..43, y=10..29)
    for side in (-1, 1):
        bx = 23 + side * 9
        wing_tiers = [
            (10, 11, yl[5] if side < 0 else og[4]),
            (11, 14, og[4]),
            (10, 17, yl[4] if side < 0 else og[3]),
            (8, 20, og[4]),
            (6, 23, og[3]),
            (4, 26, og[2]),
        ]
        for wlen, wy, wcol in wing_tiers:
            x_tip = bx + side * wlen
            c.hline(bx, x_tip, wy, wcol)
            c.hline(bx, x_tip - side, wy + 1, og[3] if side < 0 else og[2])
            c.px(x_tip, wy - 1, yl[5] if side < 0 else og[4])

    # Towering arched white-marble & gold-leaf backrest (x=13..34, y=7..37)
    c.rect(13, 15, 34, 37, wh[4])
    c.ellipse(23.5, 15.0, 10.5, 8.5, wh[5])
    # Gold leaf outer frame around backrest
    c.vline(13, 15, 36, og[4])
    c.vline(14, 15, 36, yl[5])
    c.vline(33, 15, 36, og[4])
    c.vline(34, 15, 36, og[2])
    c.ellipse_ring(23.5, 15.0, 10.2, 8.2, og[4], 64)

    # Tufted deep sky-blue velvet backrest upholstery (x=16..31, y=12..35)
    c.rect(16, 16, 31, 35, bl[2])
    c.ellipse(23.5, 16.0, 7.5, 6.0, bl[3])
    c.rect(17, 16, 29, 34, bl[3])
    c.rect(18, 15, 25, 29, bl[4])
    # Diamond gold tufting buttons
    for ty in (16, 22, 28):
        for tx in (20, 24, 28):
            c.px(tx, ty, yl[5])
            c.px(tx, ty + 1, nv[1])

    # Radiant golden sunburst & cyan star jewel crown at apex (cx=23.5, y=4..10)
    c.ellipse(23.5, 7.5, 4.0, 3.2, og[4])
    c.ellipse(23.5, 7.5, 2.5, 2.0, yl[5])
    c.px(23, 7, tl[5])
    c.px(24, 7, wh[6])
    for rx_d, ry_d in ((-5, 7), (5, 7), (-3, 4), (3, 4), (0, 3)):
        c.px(23 + rx_d, ry_d, yl[5])

    # Plush sky-blue velvet 3/4 seat cushion & gold piping (x=15..32, y=33..41)
    c.rect(15, 33, 32, 39, bl[4])
    c.hline(15, 32, 33, bl[5])
    c.rect(15, 39, 32, 41, bl[2])
    c.hline(15, 32, 40, og[4])
    # Throne base apron under cushion (y=41..45)
    c.rect(15, 41, 32, 45, wh[4])
    c.rect(21, 42, 26, 44, og[4])
    c.px(23, 43, tl[5])

    # Sculpted white-marble & gilded armrests with lion-paw fronts (x=11..15 and x=32..36, y=29..46)
    for ax, is_left in ((11, True), (32, False)):
        # Top armrest scroll (3/4 top plane y=29..33)
        c.rect(ax, 29, ax + 4, 33, wh[6] if is_left else wh[5])
        c.hline(ax, ax + 4, 30, bl[4])  # padded blue velvet arm pad
        # Front armrest pillar & gilded claw foot
        c.rect(ax, 34, ax + 4, 45, wh[4] if is_left else cw[2])
        c.vline(ax + 1, 34, 43, wh[6] if is_left else wh[4])
        c.rect(ax, 34, ax + 4, 36, og[4])
        c.px(ax + 1, 35, yl[5])
        c.rect(ax, 44, ax + 4, 46, og[4])
        c.hline(ax + 1, ax + 3, 45, yl[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 2. si-w02-thr-pod (3x2 = 48x32, Class B)
# Curved white-marble senate podium embossed with golden sunburst emblem and scroll.
# ---------------------------------------------------------------------------
def make_thr_pod() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    cx = 23.5
    # Stepped semi-circular marble podium base (cy=22, rx=18, ry=6.5)
    c.ellipse(cx, 23.0, 18.2, 6.2, cw[1])
    c.ellipse(cx, 22.0, 17.5, 5.8, wh[4])

    # Curved front marble rostrum body (x=7..40, y=11..22 + elliptical sag)
    for x in range(7, 41):
        nx = (x - cx) / 17.0
        sag = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * 5.2))
        yt = 11 + sag
        yb = 21 + sag
        if nx < -0.5:
            col = wh[5]
        elif nx < 0.2:
            col = wh[4]
        elif nx < 0.65:
            col = cw[3]
        else:
            col = cw[1]
        c.vline(x, yt, yb, col)
        # Gilded upper & lower frieze moldings
        c.px(x, yt + 1, og[4] if nx < 0.3 else og[3])
        c.px(x, yb - 1, og[4] if nx < 0.3 else og[2])
        # Fluted pilasters on flanks
        if x in (10, 13, 34, 37):
            c.vline(x, yt + 3, yb - 2, cw[2] if x < 24 else cw[0])

    # Embossed azure-and-gold sunburst senate medallion on center front (cx=23.5, cy=20.5)
    c.ellipse(cx, 20.5, 5.5, 3.5, bl[2])
    c.ellipse_ring(cx, 20.5, 5.5, 3.5, og[4], 40)
    c.ellipse(cx, 20.5, 2.6, 1.8, og[4])
    c.ellipse(cx, 20.3, 1.6, 1.2, yl[5])
    for dx, dy in ((-4, 0), (4, 0), (-3, -2), (3, -2), (-3, 2), (3, 2)):
        c.px(int(cx + dx), int(20.5 + dy), yl[4])

    # Curved 3/4 top reading ledge & royal-azure desk pad (cy=10.5, rx=17.5, ry=5.5)
    c.ellipse(cx, 10.5, 17.5, 5.5, wh[5])
    c.ellipse_ring(cx, 10.5, 17.2, 5.3, wh[6], 80)
    c.ellipse(cx, 10.8, 13.8, 4.0, bl[3])
    # Raised inner speaker cuff lip along back curve (y=5..8)
    for x in range(11, 37):
        nx = (x - cx) / 15.0
        if abs(nx) <= 1.0:
            by = int(round(9.0 - math.sqrt(1.0 - nx * nx) * 3.5))
            c.vline(x, by, by + 2, wh[6] if x < 26 else wh[4])
            c.px(x, by + 1, og[4])

    # Unrolled cream parchment scroll with gold rods & cyan crystal inkwell on desk!
    c.rect(17, 9, 28, 13, cr[6])
    c.vline(16, 9, 13, og[4])
    c.vline(29, 9, 13, og[4])
    c.px(16, 8, yl[5])
    c.px(29, 8, yl[5])
    # Tiny golden script lines on scroll
    c.hline(19, 26, 10, og[3])
    c.hline(19, 25, 12, cw[2])
    # Cyan crystal inkwell on right of desk
    c.rect(32, 10, 34, 12, tl[4])
    c.px(32, 10, tl[5])
    c.px(33, 9, wh[6])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 3. si-w02-thr-bnc (4x2 = 64x32, Class B)
# Tiered white-marble assembly bench cushioned in plush azure-and-gold velvet.
# ---------------------------------------------------------------------------
def make_thr_bnc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    ink = R["ink"]

    def curve_y(x: int) -> int:
        nx = (x - 31.5) / 28.0
        return int(round((1.0 - min(1.0, nx * nx)) * 2.5))

    # Lower tiered white-marble footrest step (x=4..59, y=23..28)
    for x in range(4, 60):
        cy = curve_y(x)
        c.vline(x, 22 + cy, 24 + cy, wh[5])
        c.px(x, 22 + cy, wh[6])
        c.vline(x, 25 + cy, 26 + cy, cw[2])
        c.px(x, 25 + cy, og[4])

    # Carved high white-marble backrest & gilded crest rail (x=5..58, y=4..14)
    for x in range(5, 59):
        cy = curve_y(x)
        yt = 4 + cy
        c.px(x, yt, yl[5] if x % 2 == 0 else og[4])
        c.px(x, yt + 1, og[3])
        c.vline(x, yt + 2, yt + 9, wh[5] if x < 38 else wh[4])
        # Paneled azure backrest cushion inset
        if 8 <= x <= 55 and (x - 8) % 12 != 0:
            c.vline(x, yt + 3, yt + 7, bl[3])
            c.px(x, yt + 3, bl[4])

    # Plush royal-azure velvet 3/4 seat cushion (x=5..58, y=13..18)
    for x in range(5, 59):
        cy = curve_y(x)
        sy = 13 + cy
        c.vline(x, sy, sy + 4, bl[4])
        c.px(x, sy, bl[5])
        c.px(x, sy + 4, bl[2])
        c.px(x, sy + 5, og[4])  # gold piping & fringe
        if x % 8 == 0:
            c.vline(x, sy + 1, sy + 3, nv[2])  # cushion seam
            c.px(x, sy + 5, yl[5])

    # White-marble bench front apron & 4 sculpted gilded lion-paw legs
    for x in range(5, 59):
        cy = curve_y(x)
        ay = 19 + cy
        c.vline(x, ay, ay + 3, wh[4] if x < 35 else cw[2])
        if x % 6 == 3:
            c.px(x, ay + 1, cw[1])

    # Side curved marble armrests & 4 gilded paw legs
    for lx in (4, 21, 41, 57):
        cy = curve_y(lx)
        c.rect(lx, 18 + cy, lx + 2, 24 + cy, wh[5])
        c.rect(lx, 23 + cy, lx + 2, 25 + cy, og[4])
        c.px(lx + 1, 23 + cy, yl[5])
    for ax in (4, 57):
        cy = curve_y(ax)
        c.rect(ax, 10 + cy, ax + 3, 19 + cy, wh[5])
        c.hline(ax, ax + 3, 10 + cy, og[4])
        c.px(ax + 1, 9 + cy, yl[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 4. si-w02-thr-bnr (2x4 = 32x64, Class A, hang: true)
# Long vertical royal-blue silk wall banner embroidered with golden wings and stars.
# ---------------------------------------------------------------------------
def make_thr_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64 (hang: true — wall-mounted vertical silk tapestry, no floor pedestal!)
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    ink = R["ink"]

    # Gilded brass wall-mounting brackets & horizontal crossbar rod at top (y=4..8)
    c.rect(8, 3, 10, 7, og[3])
    c.rect(21, 3, 23, 7, og[3])
    c.hline(4, 27, 5, yl[5])
    c.hline(4, 27, 6, og[4])
    # Winged golden spearhead finials on both ends of crossbar
    c.poly([(1, 5), (4, 3), (4, 8)], yl[5])
    c.poly([(30, 5), (27, 3), (27, 8)], og[4])
    c.px(28, 4, yl[5])

    # Golden hanging tabs along crossbar (y=7..8)
    for tx in range(7, 25, 3):
        c.rect(tx, 7, tx + 1, 8, og[4])

    # Main vertical royal-blue silk banner body (x=6..25, y=9..48) tapering to V-tail at (15.5, 56)
    for y in range(9, 57):
        if y <= 46:
            x0, x1 = 6, 25
        else:
            shrink = y - 46
            x0 = 6 + shrink
            x1 = 25 - shrink
        if x0 > x1:
            continue
        for x in range(x0, x1 + 1):
            # Subtle vertical silk fold shading
            if x in (8, 9, 15, 16):
                col = bl[4]
            elif x in (12, 21, 22):
                col = nv[2]
            else:
                col = bl[3] if x < 19 else bl[2]
            c.px(x, y, col)

        # Embroidered double gold fretwork side & V-hem borders
        c.px(x0, y, og[4])
        if x0 + 1 <= x1:
            c.px(x0 + 1, y, yl[5] if y % 3 != 0 else bl[2])
        c.px(x1, y, og[3])
        if x1 - 1 >= x0:
            c.px(x1 - 1, y, og[4] if y % 3 != 0 else nv[2])

    # Top horizontal gold border band
    c.hline(6, 25, 9, og[4])
    c.hline(7, 24, 10, yl[4])

    # Central golden embroidered winged-sun & celestial star crest (y=15..42)
    # Upper & lower 4-point golden stars
    for sy in (14, 41):
        c.px(15, sy, wh[6])
        c.px(16, sy, yl[5])
        for dx, dy in ((-1, 0), (2, 0), (0, -1), (0, 1), (1, -1), (1, 1)):
            c.px(15 + dx, sy + dy, yl[4])
    c.px(11, 17, yl[5])
    c.px(20, 17, yl[5])
    c.px(11, 37, yl[4])
    c.px(20, 37, yl[4])

    # Radiant central sun disc & cyan core (cx=15.5, cy=27)
    c.ellipse(15.5, 27.0, 3.6, 3.6, og[4])
    c.ellipse(15.5, 27.0, 2.3, 2.3, yl[5])
    c.rect(15, 26, 16, 27, tl[5])
    c.px(15, 26, wh[6])

    # Sweeping embroidered golden angel wings curving up & down inside banner!
    for side in (-1, 1):
        cx_b = 15 if side < 0 else 16
        # Upward sweeping plumes
        c.line(cx_b + side * 2, 25, cx_b + side * 6, 19, yl[5])
        c.line(cx_b + side * 2, 26, cx_b + side * 6, 22, og[4])
        c.line(cx_b + side * 3, 27, cx_b + side * 6, 25, yl[4])
        # Downward sweeping plumes
        c.line(cx_b + side * 3, 28, cx_b + side * 6, 29, og[4])
        c.line(cx_b + side * 2, 29, cx_b + side * 5, 32, yl[4])
        c.line(cx_b + side * 2, 30, cx_b + side * 4, 35, og[3])

    # Golden fringe along V-hem & central swinging gold cord tassel (y=47..60)
    for shrink in range(0, 10, 2):
        fy = 47 + shrink
        c.vline(6 + shrink, fy, fy + 2, yl[4])
        c.vline(25 - shrink, fy, fy + 2, og[4])
    c.rect(15, 56, 16, 58, og[4])
    c.rect(14, 58, 17, 60, yl[5])
    c.vline(16, 58, 60, og[4])

    # Subtle right-side wall drop shadow before silhouette outline
    c.vline(26, 9, 46, nv[0])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 5. si-w02-thr-inc (2x3 = 32x48, Class A)
# Tall gilded brass tripod censer wafting serene pale-cyan aromatic incense curls.
# ---------------------------------------------------------------------------
def make_thr_inc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    cx = 15.5
    # Circular carved white-marble floor trivet (cy=42, rx=9.5, ry=3.0)
    c.ellipse(cx, 42.5, 9.8, 3.0, cw[1])
    c.ellipse(cx, 41.8, 9.2, 2.7, wh[5])
    c.ellipse_ring(cx, 41.8, 7.2, 2.0, og[4], 48)

    # Three tall curved gilded-brass tripod legs with lion-paw feet (y=26..42)
    # Left leg
    c.line(11, 27, 8, 36, yl[5])
    c.line(12, 27, 9, 41, og[4])
    c.rect(7, 40, 9, 42, yl[5])
    # Right leg
    c.line(20, 27, 23, 36, og[4])
    c.line(19, 27, 22, 41, og[3])
    c.rect(22, 40, 24, 42, og[4])
    # Center-front leg + stretcher ring
    c.vline(15, 28, 42, yl[5])
    c.vline(16, 28, 42, og[4])
    c.rect(14, 41, 17, 43, yl[5])
    c.hline(10, 21, 34, og[3])
    c.hline(10, 21, 33, yl[4])

    # Ornate gilded brass censer bowl (cy=25, rx=8.5, ry=3.5) & hanging side chain rings
    c.ellipse(cx, 26.0, 8.2, 3.5, og[2])
    c.ellipse(cx, 25.0, 8.5, 3.4, og[4])
    c.ellipse(cx, 24.2, 7.5, 2.8, yl[4])
    # Side chain loops
    for sx in (6, 25):
        c.vline(sx, 23, 27, og[4])
        c.px(sx, 24, yl[5])

    # Glowing cyan-gold incense coals visible along pierced rim (y=22..24)
    c.hline(9, 22, 23, tl[4])
    for gx in (11, 14, 17, 20):
        c.px(gx, 23, tl[5])
        c.px(gx + 1, 23, yl[5])

    # Pierced-filigree domed golden censer lid & spire finial (y=15..23)
    c.ellipse(cx, 21.0, 7.2, 3.8, og[3])
    c.ellipse(cx, 20.5, 6.4, 3.4, og[4])
    c.ellipse(cx, 19.5, 4.8, 2.5, yl[4])
    # Filigree vents glowing softly with cyan incense light
    for vx, vy in ((12, 20), (15, 19), (19, 20), (14, 21), (17, 21)):
        c.px(vx, vy, tl[5])
    # Lid spire finial
    c.rect(15, 15, 16, 17, yl[5])
    c.px(15, 14, wh[6])

    c.outline_silhouette(ink[1])

    # Serene pale-cyan & pearl-white aromatic incense smoke curls drawn AFTER outlining!
    smoke_main = [
        (15, 12), (14, 11), (13, 10), (13, 9), (14, 8), (16, 7),
        (17, 6), (18, 5), (17, 4), (16, 3), (15, 2),
    ]
    for idx, (sx, sy) in enumerate(smoke_main):
        c.px(sx, sy, tl[5] if idx % 2 == 0 else wh[6])
        if idx < 8:
            c.px(sx + 1, sy, gl[6] if idx % 2 == 0 else tl[4])
    # Secondary delicate wisp
    for sx, sy, col in ((18, 11, tl[4]), (19, 10, tl[5]), (19, 9, gl[6]), (12, 6, tl[4]), (13, 5, gl[6])):
        c.px(sx, sy, col)
    return c


# ---------------------------------------------------------------------------
# 6. si-w02-thr-tbl (4x3 = 64x48, Class B)
# Broad circular white-marble council table inlaid with a central golden compass emblem.
# ---------------------------------------------------------------------------
def make_thr_tbl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    cx = 31.5
    # Stepped octagonal-round marble pedestal base underneath table (cy=38, rx=17, ry=5.8)
    c.ellipse(cx, 39.5, 17.5, 5.8, cw[1])
    c.ellipse(cx, 38.5, 16.5, 5.2, wh[4])
    c.ellipse_ring(cx, 38.5, 14.5, 4.4, og[4], 64)

    # Central fluted marble drum & 4 radiating carved console legs (y=26..39)
    c.rect(24, 26, 39, 38, cw[2])
    c.rect(26, 26, 36, 38, wh[4])
    c.rect(27, 26, 31, 38, wh[5])
    # Left & right sculpted scroll consoles
    c.poly([(14, 25), (24, 26), (22, 38), (15, 37)], wh[5])
    c.line(14, 26, 15, 37, og[4])
    c.poly([(49, 25), (39, 26), (41, 38), (48, 37)], cw[2])
    c.line(49, 26, 48, 37, og[3])

    # Thick bevelled 3/4 table edge apron (cy=20..24, rx=27, ry=11.5)
    for x in range(5, 59):
        nx = (x - cx) / 27.0
        if abs(nx) <= 1.0:
            sag = int(round(math.sqrt(1.0 - nx * nx) * 11.2))
            yt = 19 + sag
            c.vline(x, yt, yt + 3, wh[4] if nx < 0.2 else cw[2])
            c.px(x, yt + 2, og[4] if nx < 0.3 else og[3])
            c.px(x, yt + 3, cw[1])

    # Expansive circular white-marble tabletop (cy=19.0, rx=27.0, ry=11.2)
    c.ellipse(cx, 19.0, 27.0, 11.2, wh[5])
    c.ellipse_ring(cx, 19.0, 26.7, 11.0, wh[6], 120)
    # Outer inlaid royal-azure & gold ring
    c.ellipse_ring(cx, 19.0, 22.5, 9.2, og[4], 100)
    c.ellipse(cx, 19.0, 21.5, 8.7, bl[2])
    c.ellipse(cx, 19.0, 19.5, 7.8, wh[5])
    c.ellipse_ring(cx, 19.0, 19.5, 7.8, yl[4], 96)

    # Central 8-point inlaid golden celestial compass rose (cx=31.5, cy=19.0)
    c.ellipse(cx, 19.0, 7.5, 3.2, bl[3])
    # Cardinal long golden compass rays
    c.poly([(31, 13), (33, 19), (31, 25), (29, 19)], og[4])
    c.poly([(19, 19), (31, 17), (44, 19), (31, 21)], og[4])
    c.hline(21, 42, 19, yl[5])
    c.vline(31, 14, 24, yl[5])
    # Diagonal short rays
    for dx, dy in ((-6, -3), (6, -3), (-6, 3), (6, 3)):
        c.line(31, 19, 31 + dx, 19 + dy, yl[4])
    # Glowing cyan aether jewel at compass center
    c.rect(30, 18, 32, 20, tl[4])
    c.px(31, 19, tl[5])
    c.px(30, 18, wh[6])

    # Four neat council parchment tablets placed around the table rim
    for sx, sy in ((13, 18), (48, 18), (30, 10), (30, 26)):
        c.rect(sx, sy, sx + 3, sy + 2, cr[6])
        c.hline(sx, sx + 3, sy, og[4])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 7. si-w02-thr-chr (2x2 = 32x32, Class B)
# Carved ivory-and-gold ceremonial chair padded with powder-blue silk.
# ---------------------------------------------------------------------------
def make_thr_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    gl = R["glass"]
    ink = R["ink"]

    # Back legs visible slightly behind (x=9, 22, y=22..27)
    c.rect(9, 22, 10, 27, cw[2])
    c.rect(21, 22, 22, 27, cw[1])

    # Carved ivory-and-gold arched backrest (x=9..22, y=4..18)
    c.rect(9, 8, 22, 18, cr[5])
    c.ellipse(15.5, 8.5, 6.5, 4.2, cr[6])
    # Gilded frame & twin winged finials at top corners
    c.vline(9, 7, 17, og[4])
    c.vline(10, 8, 17, yl[5])
    c.vline(21, 8, 17, og[4])
    c.vline(22, 7, 17, og[3])
    c.ellipse_ring(15.5, 8.5, 6.2, 4.0, og[4], 48)
    c.px(9, 5, yl[5])
    c.px(10, 6, og[4])
    c.px(22, 5, yl[5])
    c.px(21, 6, og[4])

    # Powder-blue silk padded backrest oval (cx=15.5, cy=11.5)
    c.ellipse(15.5, 11.5, 4.2, 4.5, bl[4])
    c.ellipse(15.0, 11.0, 3.0, 3.2, bl[5])
    c.px(14, 10, gl[6])
    c.px(16, 12, bl[3])

    # Powder-blue silk 3/4 seat cushion (x=8..23, y=17..22)
    c.rect(8, 17, 23, 21, bl[5])
    c.hline(9, 22, 17, gl[6])
    c.hline(8, 23, 21, bl[3])
    # Ivory & gold carved seat apron (y=22..23)
    c.hline(8, 23, 22, cr[5])
    c.hline(8, 23, 23, og[4])
    c.px(15, 22, yl[5])
    c.px(16, 22, og[4])

    # Curved gilded & ivory armrests (left x=6..9, right x=22..25, y=14..22)
    for ax, is_left in ((6, True), (22, False)):
        c.rect(ax, 14, ax + 3, 16, cr[6] if is_left else cr[5])
        c.hline(ax + 1, ax + 2, 14, bl[5])
        c.vline(ax + (0 if is_left else 3), 15, 22, og[4])
        c.vline(ax + 1, 16, 22, yl[5] if is_left else og[3])

    # Front carved ivory cabriole legs with golden feet (x=7..9 and x=22..24, y=23..28)
    for lx in (7, 22):
        c.rect(lx, 23, lx + 2, 28, cr[5])
        c.vline(lx, 23, 27, wh[6])
        c.rect(lx, 27, lx + 2, 28, og[4])
        c.px(lx, 27, yl[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. si-w02-thr-crp (3x4 = 48x64, Class B, decal: true)
# Flat royal-azure ceremonial runner carpet trimmed with gold fretwork borders.
# ---------------------------------------------------------------------------
def make_thr_crp() -> Canvas:
    c = Canvas(3, 4)  # 48x64 (decal: true — flat ceremonial floor runner carpet!)
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    ink = R["ink"]

    # Crisp 1px outer hem outline around main woven rectangle (x=6..41, y=4..59)
    c.rect(6, 4, 41, 59, ink[2])

    # Golden silk tassels / fringe along top (y=1..3) and bottom (y=60..62) edges
    for tx in range(7, 41, 2):
        c.vline(tx, 1, 3, yl[5] if (tx // 2) % 2 == 0 else og[4])
        c.px(tx + 1, 3, og[3])
        c.vline(tx, 60, 62, yl[5] if (tx // 2) % 2 == 0 else og[4])
        c.px(tx + 1, 60, og[3])

    # Royal-azure plush woven carpet field (x=7..40, y=5..58)
    for y in range(5, 59):
        for x in range(7, 41):
            # Subtle woven silk texture
            if (x + y) % 4 == 0:
                col = bl[2]
            elif (x * 3 + y) % 7 == 0:
                col = bl[4]
            else:
                col = bl[3]
            c.px(x, y, col)

    # Outer ivory-white & double golden Greek-key fretwork borders
    c.frame(7, 5, 40, 58, og[4])
    c.frame(8, 6, 39, 57, yl[5])
    c.frame(9, 7, 38, 56, nv[2])
    c.frame(11, 9, 36, 54, og[4])
    # Fretwork step teeth between x=9..11 and x=36..38
    for fy in range(9, 54, 4):
        c.px(10, fy, yl[5])
        c.px(10, fy + 1, og[4])
        c.px(37, fy + 2, yl[5])
        c.px(37, fy + 3, og[4])
    for fx in range(12, 36, 4):
        c.px(fx, 8, yl[5])
        c.px(fx + 1, 55, yl[5])

    # Three golden winged-sun medallions woven down centerline (cy=17, 31.5, 46)
    for cy_m in (17, 32, 46):
        c.ellipse(23.5, cy_m, 7.5, 4.5, nv[2])
        c.ellipse_ring(23.5, cy_m, 7.5, 4.5, og[4], 48)
        # Golden wings inside medallion
        c.hline(17, 30, cy_m, yl[5])
        c.hline(18, 29, cy_m - 1, og[4])
        c.hline(19, 28, cy_m + 1, og[4])
        # Sun disc & cyan star center
        c.ellipse(23.5, cy_m, 2.5, 2.2, yl[5])
        c.rect(23, cy_m - 1, 24, cy_m, tl[5])
        c.px(23, cy_m - 1, wh[6])

    # Golden diamond star links between medallions
    for ly in (24, 39):
        c.px(23, ly, yl[5])
        c.px(24, ly, yl[5])
        c.hline(21, 26, ly, og[4])

    return c


# ---------------------------------------------------------------------------
# 9. si-w02-thr-chs (3x2 = 48x32, Class B)
# Ornate winged gilded reliquary ark resting on carved marble lion feet.
# ---------------------------------------------------------------------------
def make_thr_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    # Four carved white-marble lion-paw feet (front & back corners, y=23..28)
    for lx in (9, 35):
        c.rect(lx, 24, lx + 3, 28, wh[4])
        c.hline(lx, lx + 3, 24, og[4])
        c.vline(lx, 25, 28, wh[6])
        c.px(lx + 1, 28, cw[2])
        c.px(lx + 3, 28, cw[1])
    # Subtle rear marble feet peeking behind
    c.rect(12, 24, 14, 26, cw[2])
    c.rect(33, 24, 35, 26, cw[1])

    # Reliquary ark chest body (x=10..37, y=14..25) — gilded brass framing royal-azure enamel panels
    c.rect(10, 14, 37, 25, og[3])
    c.rect(11, 15, 36, 24, og[4])
    # Left & right royal-azure recessed enamel panels + central golden clasp lock
    c.rect(13, 17, 20, 22, bl[2])
    c.rect(14, 17, 19, 21, bl[3])
    c.hline(15, 18, 19, yl[5])
    c.rect(27, 17, 34, 22, bl[2])
    c.rect(28, 17, 33, 21, bl[3])
    c.hline(29, 32, 19, yl[5])
    # Central golden sunburst lock escutcheon
    c.rect(22, 15, 25, 23, yl[4])
    c.rect(23, 17, 24, 20, tl[5])
    # Carrying pole rings on left & right ends
    c.rect(7, 18, 9, 21, og[4])
    c.px(7, 18, yl[5])
    c.rect(38, 18, 40, 21, og[3])
    c.px(39, 18, yl[4])

    # Bevelled 3/4 coffered golden ark lid (x=9..38, y=10..15)
    c.poly([(9, 14), (13, 10), (34, 10), (38, 14)], og[4])
    c.poly([(11, 13), (14, 10), (33, 10), (36, 13)], yl[4])
    c.hline(13, 34, 10, yl[5])
    c.hline(9, 38, 14, yl[5])

    # Twin inward-arching gilded seraph wings crowning the mercy-seat lid (y=3..11)
    # Left wing bowing right toward center
    c.poly([(12, 11), (11, 6), (16, 4), (21, 6), (17, 8), (15, 11)], yl[5])
    c.line(13, 7, 20, 6, og[4])
    c.line(14, 9, 18, 8, og[4])
    # Right wing bowing left toward center
    c.poly([(35, 11), (36, 6), (31, 4), (26, 6), (30, 8), (32, 11)], og[4])
    c.line(35, 6, 27, 6, yl[5])
    c.line(33, 8, 29, 8, yl[4])

    # Radiant cyan sunstone orb cradled between the wingtips (cx=23.5, cy=7.5)
    c.ellipse(23.5, 7.5, 2.3, 2.3, tl[4])
    c.rect(23, 7, 24, 8, tl[5])
    c.px(23, 6, wh[6])

    c.outline_silhouette(ink[1])
    c.px(23, 3, wh[6])
    c.px(20, 4, tl[5])
    c.px(27, 4, tl[5])
    return c


# ---------------------------------------------------------------------------
# 10. si-w02-thr-lmp (2x4 = 32x64, Class A)
# Floor-standing brass-and-crystal hall lamp tree glowing with warm golden orbs.
# ---------------------------------------------------------------------------
def make_thr_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    cx = 15.5
    # Stepped white-marble & gilded-brass octagonal pedestal base (y=51..60)
    c.ellipse(cx, 58.0, 9.5, 3.2, cw[1])
    c.ellipse(cx, 57.0, 9.0, 2.8, wh[5])
    c.rect(10, 53, 21, 57, wh[4])
    c.rect(11, 53, 15, 57, wh[6])
    c.hline(10, 21, 53, og[4])
    c.hline(10, 21, 56, og[3])
    c.ellipse(cx, 52.0, 4.8, 1.8, yl[4])

    # Tall slender fluted brass-and-marble candelabrum shaft (x=14..17, y=13..52)
    c.rect(14, 13, 17, 52, og[3])
    c.vline(14, 13, 52, yl[5])
    c.vline(15, 13, 52, og[4])
    # Marble & cyan-crystal decorative nodes along shaft
    for ny in (43, 33, 23):
        c.rect(13, ny, 18, ny + 2, wh[5])
        c.px(13, ny, wh[6])
        c.hline(14, 17, ny + 1, tl[5])

    def draw_glowing_orb(ox: int, oy: int) -> None:
        # Brass cup socket below orb
        c.hline(ox - 1, ox + 2, oy + 3, og[4])
        c.hline(ox, ox + 1, oy + 4, yl[5])
        # Hanging cyan crystal prism teardrop beneath cup
        c.vline(ox, oy + 5, oy + 7, tl[4])
        c.px(ox, oy + 6, tl[5])
        # Warm glowing golden-glass lantern orb
        c.ellipse(ox + 0.5, oy + 0.5, 2.8, 2.8, og[4])
        c.ellipse(ox + 0.5, oy + 0.3, 2.1, 2.1, yl[5])
        c.rect(ox, oy, ox + 1, oy + 1, wh[6])

    # Scrolling gilded branches (lower wide pair + upper mid pair)
    # Lower branches (y=24..31 -> orbs at x=5, 25, y=22)
    c.line(14, 30, 8, 28, og[4])
    c.line(8, 28, 6, 25, yl[5])
    c.line(17, 30, 23, 28, og[3])
    c.line(23, 28, 25, 25, og[4])

    # Upper branches (y=16..22 -> orbs at x=8, 22, y=13)
    c.line(14, 21, 10, 19, og[4])
    c.line(10, 19, 9, 16, yl[5])
    c.line(17, 21, 21, 19, og[3])
    c.line(21, 19, 22, 16, og[4])

    # Five glowing golden orbs (lower L/R, upper L/R, and apex crown!)
    draw_glowing_orb(5, 21)
    draw_glowing_orb(25, 21)
    draw_glowing_orb(8, 12)
    draw_glowing_orb(22, 12)
    draw_glowing_orb(15, 6)
    # Apex spire tip
    c.px(15, 3, yl[5])
    c.px(16, 3, og[4])

    c.outline_silhouette(ink[1])

    # Warm golden & cyan light glints AFTER outlining
    for gx, gy, gcol in ((5, 17, yl[5]), (26, 17, yl[5]), (8, 8, yl[5]), (23, 8, yl[5]), (15, 2, wh[6])):
        c.px(gx, gy, gcol)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-thr-kng", 3, 4, "Class A", make_thr_kng),
    ("si-w02-thr-pod", 3, 2, "Class B", make_thr_pod),
    ("si-w02-thr-bnc", 4, 2, "Class B", make_thr_bnc),
    ("si-w02-thr-bnr", 2, 4, "Class A (hang)", make_thr_bnr),
    ("si-w02-thr-inc", 2, 3, "Class A", make_thr_inc),
    ("si-w02-thr-tbl", 4, 3, "Class B", make_thr_tbl),
    ("si-w02-thr-chr", 2, 2, "Class B", make_thr_chr),
    ("si-w02-thr-crp", 3, 4, "Class B (decal)", make_thr_crp),
    ("si-w02-thr-chs", 3, 2, "Class B", make_thr_chs),
    ("si-w02-thr-lmp", 2, 4, "Class A", make_thr_lmp),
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
    cell_w, cell_h = 340, 396
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI02 Celeste Sanctuary & Ruins - Batch si02_b08 Celestial Council Hall & Golden Throne (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 52, 255),
            outline=(64, 86, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 86, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 64, 255), outline=(102, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 214, 255))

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

    verify_against_catalog("si02_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
