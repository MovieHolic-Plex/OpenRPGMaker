#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b03.

Slug: gm01_victorian_manor_salon / Batch: gm01_b03
Title: 고딕 대서재 마호가니 서가·사다리·지구본·독서 책상 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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
# 1. gm-w01-lib-shf (3x4 = 48x64, Class A)
# Towering carved dark-oak gothic bookcase packed with leather-bound burgundy, navy, and gold tomes.
# ---------------------------------------------------------------------------
def make_lib_shf() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    nv = R["navy"]
    fl = R["foliage"]
    ch = R["cha"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # Class A 3/4 Top Slab (7px parallel horizontal top plane: x=4..43, y=3..9)
    c.rect(4, 3, 43, 9, wd[2])
    c.rect(6, 4, 41, 8, dw[3])
    c.hline(4, 43, 3, fw[3])
    c.vline(4, 3, 9, fw[2])
    # Stepped gothic cornice lip (y=10) + carved dentil frieze & eave shadow (y=11..12)
    c.hline(3, 44, 10, fw[3])
    c.hline(4, 43, 11, dw[2])
    for gx in range(6, 42, 4):
        c.px(gx, 11, wd[4])
    c.hline(5, 42, 12, dw[0])

    # Towering Dark-Oak Bookcase Body (x=5..42, y=13..59)
    c.rect(5, 13, 42, 59, dw[1])
    # Fluted outer pilasters & center mullion column
    c.vline(6, 13, 58, wd[3])
    c.vline(41, 13, 58, wd[2])
    c.rect(23, 13, 24, 54, dw[2])
    c.vline(23, 13, 54, wd[3])
    c.px(23, 14, ch[6])  # brass finial boss on center pilaster

    # 4 Shelf Tiers across Left Bay (x=8..22) and Right Bay (x=25..39)
    tiers = [(15, 24), (26, 34), (36, 44), (46, 54)]
    book_palettes = [
        (mp[2], rd[3], ch[6]),
        (nv[2], nv[4], ch[6]),
        (ch[3], ch[5], ch[7]),
        (fl[2], fl[4], ch[6]),
        (mp[1], mp[3], cd[5]),
        (nv[1], nv[3], ch[5]),
    ]

    for t_idx, (sy0, sy1) in enumerate(tiers):
        for b_idx, (bx0, bx1) in enumerate(((8, 22), (25, 39))):
            # Deep shadow alcove behind books
            c.rect(bx0, sy0, bx1, sy1 - 1, dw[0])
            # 2px 3/4 shelf plank front edge & top lip
            c.hline(bx0, bx1, sy1, fw[2])
            c.hline(bx0, bx1, sy1 + 1, dw[2])

            # Pack leather-bound tomes of varying heights & widths
            x = bx0
            k = t_idx * 5 + b_idx * 3
            while x <= bx1 - 2:
                bw = 2 if (k % 3 != 0) else 3
                if x + bw - 1 > bx1:
                    bw = bx1 - x + 1
                bh = 6 + (k % 3)
                by_top = max(sy0 + 1, sy1 - bh)
                base_col, hi_col, band_col = book_palettes[k % len(book_palettes)]

                # Special detail on tier 1 right bay: brass curiosity orb/skull bookend
                if t_idx == 1 and b_idx == 1 and x >= bx1 - 4:
                    c.rect(x, sy1 - 2, x + 2, sy1 - 1, ch[5])
                    c.ellipse(x + 1, sy1 - 3.5, 1.5, 1.5, cd[5])
                    c.px(x + 1, sy1 - 4, cd[6])
                    break

                c.rect(x, by_top, x + bw - 1, sy1 - 1, base_col)
                c.vline(x, by_top, sy1 - 1, hi_col)  # top-left spine highlight
                c.hline(x, x + bw - 1, by_top, cd[5])  # cream top page-edge visible in 3/4!
                # Gilded horizontal spine ribs
                c.hline(x, x + bw - 1, by_top + 2, band_col)
                if sy1 - 2 > by_top + 3:
                    c.hline(x, x + bw - 1, sy1 - 2, band_col)
                x += bw
                k += 1

            # Pointed Gothic lancet-arch wooden spandrels framing top of tier 0
            if t_idx == 0:
                c.poly([(bx0, sy0), (bx0 + 4, sy0), (bx0, sy0 + 4)], dw[2])
                c.poly([(bx1 - 4, sy0), (bx1, sy0), (bx1, sy0 + 4)], dw[2])
                c.line(bx0, sy0 + 4, bx0 + 4, sy0, wd[3])
                c.line(bx1 - 4, sy0, bx1, sy0 + 4, wd[2])

    # Carved lower base drawers & heavy plinth feet (y=55..61)
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 56, dx1, 58, dw[2])
        c.hline(dx0, dx1, 56, wd[3])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 57, ch[6])
    c.hline(4, 43, 59, fw[2])
    c.rect(4, 60, 10, 61, dw[2])
    c.rect(37, 60, 43, 61, dw[2])

    c.outline_silhouette(dw[0], 2, 2, 45, 62)
    c.shadow_under(6, 45, 61, 62, sh)
    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-lib-dsk (4x2 = 64x32, Class B)
# Heavy pedestal Victorian executive desk topped with green-shade banker lamp, quill, and ledger.
# ---------------------------------------------------------------------------
def make_lib_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    fl = R["foliage"]
    gr = R["green"]
    ch = R["cha"]
    og = R["orange"]
    cd = R["cedar"]
    wh = R["white"]
    rd = R["red"]
    mp = R["maple"]
    sh = R["asphalt"][0]

    # Deep kneehole recessed shadow between twin pedestals (x=22..41, y=18..27)
    c.rect(22, 18, 41, 26, dw[0])
    # Modesty back panel inside kneehole
    c.rect(24, 21, 39, 25, dw[1])

    # Twin Heavy Mahogany Drawer Pedestals (left: x=5..22, right: x=41..58, y=17..29)
    for px0, px1 in ((5, 22), (41, 58)):
        c.rect(px0, 17, px1, 28, dw[1])
        c.vline(px0 + 1, 17, 27, wd[3])
        for dy in (18, 22, 25):
            c.rect(px0 + 3, dy, px1 - 3, dy + 2, dw[2])
            c.hline(px0 + 3, px1 - 3, dy, wd[3])
            mx = (px0 + px1) // 2
            c.hline(mx - 1, mx + 1, dy + 1, ch[6])
        # Bracket plinth feet
        c.rect(px0 - 1, 28, px0 + 3, 29, dw[2])
        c.rect(px1 - 3, 28, px1 + 1, 29, dw[2])

    # Center kneehole drawer under desktop (x=23..40, y=17..20)
    c.rect(23, 17, 40, 20, dw[2])
    c.hline(24, 39, 17, wd[3])
    c.hline(30, 33, 19, ch[6])
    c.px(31, 18, ch[7])  # brass keyhole

    # Broad 3/4 Rectangular Mahogany Desktop (12px deep top plane: x=3..60, y=4..15)
    c.rect(3, 4, 60, 15, wd[2])
    c.rect(5, 5, 58, 14, dw[3])
    c.hline(3, 60, 4, fw[3])
    c.vline(3, 4, 15, fw[2])
    # Front molded edge lip (y=16)
    c.hline(3, 60, 16, fw[3])

    # Tooled Dark-Emerald Leather Writing Blotter Inlay (x=9..54, y=6..13)
    c.rect(9, 6, 54, 13, fl[1])
    c.rect(10, 7, 53, 12, fl[2])
    # Gold corner tooling on blotter
    for cx_b, cy_b in ((10, 7), (53, 7), (10, 12), (53, 12)):
        c.px(cx_b, cy_b, ch[6])

    # Warm golden light pool cast on left of blotter by banker's lamp
    c.ellipse(15.5, 10.5, 4.2, 2.0, fl[4])
    c.ellipse(15.5, 10.5, 2.2, 1.0, ch[6])

    # 1) Emerald-Glass Brass Banker's Lamp on left (x=11..19, y=2..11)
    c.ellipse(15.0, 11.0, 2.6, 1.2, ch[6])
    c.vline(15, 6, 10, ch[6])
    c.vline(14, 6, 10, ch[7])
    # Cylindrical emerald glass shade (x=11..19, y=2..6)
    c.chamfer_rect(11, 2, 19, 6, 1, gr[2])
    c.rect(12, 3, 18, 5, gr[3])
    c.hline(12, 17, 3, gr[4])
    c.hline(13, 15, 2, wh[6])  # glossy emerald glass highlight
    c.hline(12, 18, 6, og[5])  # warm bulb glow along lower rim

    # 2) Open Double-Page Estate Ledger in center (x=25..38, y=7..13)
    c.rect(25, 7, 38, 13, mp[1])  # burgundy leather cover edges
    c.rect(26, 7, 31, 12, cd[6])  # left parchment page
    c.rect(32, 7, 37, 12, cd[5])  # right parchment page
    c.vline(31, 7, 12, cd[3])     # center gutter
    for ly in (8, 10, 11):
        c.hline(27, 30, ly, dw[3])
        c.hline(33, 36, ly, dw[3])
    c.vline(33, 11, 14, rd[3])    # crimson silk bookmark ribbon

    # 3) Brass Inkwell, White Feather Quill & Stacked Letters on right (x=42..53, y=3..12)
    # Inkwell + sweeping white goose quill
    c.rect(43, 9, 45, 11, ch[6])
    c.px(44, 9, dw[0])
    c.line(44, 9, 48, 3, wh[6])
    c.line(45, 8, 49, 4, wh[5])
    c.px(48, 4, wh[6])
    # Wax-sealed correspondence stack
    c.rect(48, 9, 52, 12, cd[6])
    c.px(50, 10, rd[3])  # red wax seal

    c.outline_silhouette(dw[0], 2, 1, 61, 30)
    c.shadow_under(5, 24, 29, 30, sh)
    c.shadow_under(41, 60, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-lib-glb (2x3 = 32x48, Class A)
# Turned walnut floor cradle holding an antique parchment-and-navy brass meridian globe.
# ---------------------------------------------------------------------------
def make_lib_glb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    nv = R["navy"]
    tl = R["tile"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Turned walnut 4-legged floor cradle stand + lower compass stretcher (y=28..45)
    # Recessed back legs (darker/higher)
    c.rect(11, 29, 12, 41, dw[0])
    c.rect(19, 29, 20, 41, dw[0])
    # Cross-stretcher + brass compass rose at cy=39
    c.line(7, 41, 24, 38, dw[2])
    c.line(7, 38, 24, 41, dw[2])
    c.ellipse(15.5, 39.5, 3.2, 1.8, ch[5])
    c.ellipse(15.5, 39.5, 2.0, 1.1, cd[6])
    c.px(15, 39, rd[3])  # compass needle
    c.px(16, 40, nv[2])

    # Front turned walnut legs (x=6..8 & x=23..25, y=27..45) + central baluster
    c.rect(14, 31, 17, 38, dw[2])
    c.vline(15, 31, 38, wd[3])
    for lx in (6, 23):
        c.rect(lx, 27, lx + 2, 44, dw[1])
        c.vline(lx + 1, 27, 43, wd[3])
        for ry in (31, 36, 42):
            c.hline(lx, lx + 2, ry, fw[2])
        c.px(lx + 1, 44, ch[5])  # brass caster foot

    # Back half of 3/4 Elliptical Walnut Horizon Ring (cx=15.5, cy=25.0, rx=12.5, ry=4.6)
    c.ellipse_ring(15.5, 25.0, 12.5, 4.6, dw[2], steps=72)
    c.ellipse_ring(15.5, 25.0, 11.5, 3.8, wd[3], steps=72)

    # Large Spherical Antique Globe (cx=15.5, cy=21.0, r=9.2)
    for y in range(11, 32):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 21.0) / 9.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # 3D sphere normal shading from top-left (-0.45, -0.5)
                light = -dx * 0.5 - dy * 0.55 + math.sqrt(max(0.0, 1.0 - d2)) * 0.65
                # Procedural antique continents vs Prussian-navy oceans
                is_land = (
                    (-0.55 <= dx <= 0.15 and -0.55 <= dy <= 0.25 and (x + y) % 7 != 0)
                    or (0.15 < dx <= 0.75 and -0.25 <= dy <= 0.55)
                    or (-0.65 <= dx <= -0.20 and 0.20 < dy <= 0.68)
                )
                if is_land:
                    if light > 0.68:
                        col = ch[7]
                    elif light > 0.42:
                        col = cd[5]
                    else:
                        col = ch[4]
                else:
                    if light > 0.72:
                        col = tl[4]
                    elif light > 0.42:
                        col = nv[3]
                    elif light > 0.18:
                        col = nv[2]
                    else:
                        col = nv[1]
                c.px(x, y, col)

    # Specular glint & tilted equator band on globe
    c.px(11, 16, wh[5])
    c.px(12, 15, wh[5])
    for x in range(7, 25):
        eq_y = int(round(21.5 + 2.2 * math.sin((x - 7) / 18.0 * math.pi)))
        c.px(x, eq_y, ch[5])

    # Gleaming Brass Meridian Arc arching over top-left to bottom-right of globe + top finial
    for i in range(44):
        ang = -math.pi * 0.72 + (math.pi * 1.28) * (i / 43.0)
        mx = int(round(15.5 + 10.2 * math.cos(ang) * 0.65))
        my = int(round(21.0 + 10.2 * math.sin(ang)))
        c.px(mx, my, ch[7] if my < 21 else ch[5])
    c.vline(15, 8, 11, ch[6])
    c.px(15, 8, ch[7])

    # Front half of 3/4 Walnut Horizon Ring overlapping front of globe (y=25..30)
    for i in range(48):
        ang = math.pi * (i / 47.0)  # front lower half 0..pi
        hx = int(round(15.5 + 12.5 * math.cos(ang)))
        hy = int(round(25.0 + 4.6 * math.sin(ang)))
        c.px(hx, hy, fw[3] if i % 4 == 0 else wd[3])
        c.px(hx, hy + 1, dw[2])

    c.outline_silhouette(dw[0], 2, 7, 29, 46)
    c.shadow_ellipse(16.5, 44.0, 9.8, 2.5, sh)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-lib-lad (2x4 = 32x64, Class A)
# Tall leaning dark-oak library rolling ladder with polished brass hooks.
# ---------------------------------------------------------------------------
def make_lib_lad() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Top horizontal brass rolling library rail segment (x=7..27, y=5..6)
    c.hline(7, 27, 5, ch[7])
    c.hline(7, 27, 6, ch[4])
    c.rect(7, 4, 8, 7, ch[5])
    c.rect(26, 4, 27, 7, ch[5])

    # Leaning 3/4 geometry: top-back at (xl=11, xr=23, y=6) leaning forward-left to (xl=6, xr=19, y=57)
    # Plus 3px side-rail depth (front lit face + right-hand dark thickness) & back support brace!
    c.line(23, 10, 25, 55, dw[0])  # subtle rear stabiliser shadow rod

    # Draw 7 deep 3/4 horizontal wooden step treads first (between left & right rails)
    step_ys = [13, 20, 27, 34, 41, 48, 54]
    for sy in step_ys:
        t = (sy - 6) / 51.0
        xl = int(round(11 - 5 * t))
        xr = int(round(23 - 4 * t))
        # 3px 3/4 top tread surface + 1px front nosing + 1px underside shadow
        c.rect(xl + 1, sy - 2, xr, sy, wd[3])
        c.hline(xl + 1, xr, sy - 2, fw[3])
        c.hline(xl + 1, xr, sy, fw[2])
        c.hline(xl + 1, xr, sy + 1, dw[0])
        # Polished brass corner step brackets
        c.px(xl + 2, sy, ch[6])
        c.px(xr - 1, sy, ch[5])

    # Left & Right Leaning Mahogany Side Rails (3px 3/4 thickness each)
    for y in range(6, 58):
        t = (y - 6) / 51.0
        xl = int(round(11 - 5 * t))
        xr = int(round(23 - 4 * t))
        # Left rail
        c.px(xl, y, fw[3])
        c.px(xl + 1, y, wd[2])
        c.px(xl + 2, y, dw[1])
        # Right rail
        c.px(xr, y, fw[2])
        c.px(xr + 1, y, wd[2])
        c.px(xr + 2, y, dw[1])

    # Curved Polished Brass Hook Rollers clasping top brass rail (y=3..9)
    for hx in (11, 23):
        c.rect(hx, 3, hx + 2, 5, ch[6])
        c.px(hx, 3, ch[7])
        c.vline(hx, 6, 9, ch[7])
        c.vline(hx + 1, 6, 9, ch[5])
    # Brass handrail grab bars along upper middle of ladder (y=16..32)
    c.line(9, 16, 7, 31, ch[7])
    c.line(21, 16, 19, 31, ch[6])

    # Bottom Brass Caster Wheel Forks & Rollers (y=58..61)
    for wx in (6, 19):
        c.rect(wx, 58, wx + 2, 59, ch[5])
        c.ellipse(wx + 1, 60.2, 1.6, 1.6, ch[6])
        c.px(wx + 1, 60, ch[7])

    c.outline_silhouette(dw[0], 4, 2, 29, 63)
    c.shadow_under(7, 26, 60, 62, sh)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-lib-lct (2x3 = 32x48, Class A)
# Carved ebony gothic lectern supporting an open red-ribboned illuminated manuscript.
# ---------------------------------------------------------------------------
def make_lib_lct() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    sh = R["asphalt"][0]

    # Stepped 3/4 Ebony Pedestal Base (view34-pairs RIGHT lectern: clear 5px 3/4 top step + riser!)
    # Lower plinth top plane (y=38..42, x=7..24) + front vertical riser (y=43..45)
    c.chamfer_rect(7, 38, 24, 42, 1, wd[2])
    c.chamfer_rect(8, 38, 23, 41, 1, dw[3])
    c.hline(8, 23, 38, fw[3])
    c.hline(7, 24, 42, fw[2])
    c.rect(7, 43, 24, 45, dw[1])
    c.hline(9, 22, 44, wd[2])
    # Upper collar step (x=10..21, y=35..38)
    c.rect(10, 35, 21, 38, dw[2])
    c.hline(10, 21, 35, fw[2])

    # Carved Ebony Octagonal Column Shaft (x=13..18, y=24..35)
    c.rect(13, 24, 18, 35, dw[1])
    c.vline(14, 24, 35, wd[3])
    c.vline(15, 24, 35, dw[3])
    c.hline(12, 19, 29, ch[5])  # gilded brass shaft ring
    c.px(13, 29, ch[7])

    # Sculpted Gilded-Bronze / Carved Eagle Supporting Desk (x=6..25, y=18..25)
    # Outspread feathered eagle wings under desk
    c.poly([(15, 22), (6, 18), (8, 22), (13, 24)], ch[5])
    c.poly([(16, 22), (25, 18), (23, 22), (18, 24)], ch[4])
    c.line(7, 19, 13, 21, ch[7])
    c.line(24, 19, 18, 21, ch[6])
    # Sculpted eagle head & hooked beak in center
    c.rect(14, 19, 17, 23, ch[6])
    c.px(15, 19, ch[7])
    c.px(15, 21, ch[7])  # hooked beak tip

    # Sloped 3/4 Rectangular Ebony Reading Desk (12px deep plane: x=5..26, y=6..17)
    c.rect(5, 6, 26, 17, dw[2])
    c.rect(6, 7, 25, 15, wd[2])
    c.hline(5, 26, 6, fw[3])
    # Raised book-stop lip along front edge (y=16..17)
    c.hline(5, 26, 16, fw[3])
    c.hline(5, 26, 17, dw[1])

    # Open Illuminated Manuscript on Sloped Desk (x=7..24, y=7..15)
    c.rect(7, 7, 24, 15, mp[1])   # crimson leather binding edge
    c.rect(8, 7, 15, 14, cr[6])   # left vellum page
    c.rect(16, 7, 23, 14, cd[5])  # right vellum page
    c.vline(15, 7, 14, cd[3])     # center spine crease
    # Illuminated gilded & crimson drop-cap miniature on left page
    c.rect(9, 8, 11, 10, rd[3])
    c.px(9, 8, ch[7])
    c.px(11, 10, bl[3])
    # Calligraphic text lines
    for ly in (9, 11, 13):
        c.hline(12 if ly <= 10 else 9, 14, ly, dw[3])
        c.hline(17, 22, ly, dw[3])
    c.rect(18, 8, 21, 9, bl[3])   # illuminated blue header on right page
    c.px(18, 8, ch[6])

    # Twin Crimson Silk Ribbon Bookmarks draping down over front book-stop lip!
    c.vline(13, 14, 21, rd[3])
    c.px(13, 22, ch[6])
    c.vline(18, 14, 20, rd[2])
    c.px(18, 21, ch[6])

    c.outline_silhouette(dw[0], 4, 5, 27, 46)
    c.shadow_under(8, 26, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-lib-tbl (3x2 = 48x32, Class B)
# Broad walnut reading table strewn with rolled estate maps, magnifying glass, and stacked books.
# ---------------------------------------------------------------------------
def make_lib_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cr = R["cream"]
    ch = R["cha"]
    nv = R["navy"]
    mp = R["maple"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Recessed back legs (3/4 depth)
    c.rect(9, 20, 10, 26, dw[0])
    c.rect(37, 20, 38, 26, dw[0])

    # Carved walnut drawer apron (y=17..21, x=5..42)
    c.rect(5, 17, 42, 21, dw[1])
    c.hline(5, 42, 17, dw[0])
    for dx0, dx1 in ((9, 22), (25, 38)):
        c.rect(dx0, 18, dx1, 20, dw[2])
        c.hline(dx0, dx1, 18, wd[3])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 19, ch[6])

    # Four sturdy turned walnut front legs (x=5..7 & x=40..42, y=18..29)
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 29, dw[1])
        c.vline(lx + 1, 18, 28, wd[3])
        c.hline(lx, lx + 2, 23, fw[2])
        c.hline(lx, lx + 2, 28, fw[2])

    # Broad 3/4 Rectangular Walnut Tabletop (12px deep plane: x=3..44, y=4..15)
    c.rect(3, 4, 44, 15, wd[2])
    c.rect(5, 5, 42, 14, dw[3])
    c.hline(3, 44, 4, fw[3])
    c.vline(3, 4, 15, fw[2])
    # Wood plank grain lines
    c.hline(6, 41, 8, wd[2])
    c.hline(6, 41, 12, wd[2])
    # Front molded tabletop lip (y=16)
    c.hline(3, 44, 16, fw[3])

    # 1) Unrolled Estate Map Parchment across center-left (x=10..28, y=6..14)
    c.rect(10, 7, 28, 13, cd[5])
    c.rect(11, 8, 27, 12, cd[6])
    # Curled parchment scroll ends at left & right edges of map
    c.vline(10, 6, 13, cr[6])
    c.vline(28, 6, 13, cd[4])
    # Drawn manor river, gothic compass & red estate plot lines on map
    c.line(13, 12, 20, 8, nv[3])
    c.line(20, 8, 25, 11, nv[3])
    c.frame(17, 9, 21, 11, rd[2])
    c.px(14, 9, ch[5])

    # 2) Rolled Map Tube tied with crimson ribbon at back-left (x=6..14, y=5..6)
    c.rect(6, 5, 14, 6, cd[5])
    c.hline(6, 14, 5, cr[6])
    c.vline(10, 5, 6, rd[3])

    # 3) Brass-Rimmed Magnifying Glass resting on map (x=23..30, y=10..14)
    c.ellipse(25.5, 11.5, 2.4, 1.8, ch[6])
    c.ellipse(25.5, 11.5, 1.5, 1.0, gl[5])
    c.px(25, 11, wh[6])
    c.line(27, 12, 30, 14, dw[1])  # turned ebony handle
    c.px(27, 12, ch[7])

    # 4) 3/4 Stack of Reference Tomes on right (x=33..41, y=4..13)
    # Bottom navy tome
    c.rect(33, 9, 41, 13, nv[2])
    c.rect(34, 9, 40, 11, nv[3])
    c.hline(34, 40, 12, cr[5])  # cream page block
    # Top burgundy tome slightly rotated
    c.rect(34, 5, 40, 9, mp[2])
    c.rect(34, 5, 39, 7, rd[2])
    c.px(36, 6, ch[6])          # gold cover crest
    c.hline(35, 40, 8, cr[6])   # cream page block

    c.outline_silhouette(dw[0], 2, 3, 45, 30)
    c.shadow_under(6, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-lib-pil (2x2 = 32x32, Class B)
# Teetering stacks of weathered leather-bound grimoires and parchment folios.
# ---------------------------------------------------------------------------
def make_lib_pil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    mp = R["maple"]
    rd = R["red"]
    nv = R["navy"]
    fl = R["foliage"]
    ch = R["cha"]
    cd = R["cedar"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    def draw_34_book(x0: int, y_top: int, w: int, d_top: int, thick: int, cov: list[RGBA], spine_left: bool) -> None:
        # 3/4 rectangular book: top cover plane (d_top px) + front thickness (thick px: spine or cream pages)
        c.rect(x0, y_top, x0 + w - 1, y_top + d_top - 1, cov[2])
        c.hline(x0, x0 + w - 1, y_top, cov[3])
        fy0 = y_top + d_top
        fy1 = fy0 + thick - 1
        if spine_left:
            # Spine facing front with gold ribs, cream page block peek on right
            c.rect(x0, fy0, x0 + w - 3, fy1, cov[1])
            for rx in range(x0 + 2, x0 + w - 3, 3):
                c.vline(rx, fy0, fy1, ch[6])
            c.rect(x0 + w - 2, fy0, x0 + w - 1, fy1, cr[5])
        else:
            # Cream weathered page block facing front, leather cover overhanging 1px top & bottom
            c.rect(x0 + 1, fy0, x0 + w - 2, fy1, cd[5])
            c.hline(x0 + 1, x0 + w - 2, fy0, cr[6])
            c.vline(x0, fy0, fy1, cov[1])
            c.hline(x0, x0 + w - 1, fy1, cov[1])

    # LEFT TALL TEETERING STACK (5 heavy grimoires from bottom y=24 up to top y=4)
    draw_34_book(4, 22, 13, 4, 3, dw, True)
    draw_34_book(5, 18, 12, 4, 3, mp, False)
    c.px(10, 22, rd[3])  # protruding red ribbon bookmark
    draw_34_book(3, 14, 13, 4, 3, nv, True)
    draw_34_book(5, 10, 12, 4, 3, fl, False)
    # Crown grimoire on left stack (full 5px 3/4 ornate gilded & ruby-clasped cover!)
    draw_34_book(4, 5, 12, 5, 3, mp, True)
    c.px(5, 6, ch[7])
    c.px(14, 6, ch[6])
    c.px(5, 9, ch[6])
    c.px(14, 9, ch[6])
    c.rect(9, 7, 10, 8, ch[7])  # golden arcane crest on top grimoire
    c.px(9, 7, rd[3])

    # RIGHT SHORTER FOLIO STACK (3 wide folios + diagonal rolled parchment scroll on top)
    draw_34_book(17, 23, 11, 4, 3, nv, False)
    draw_34_book(18, 19, 10, 4, 3, ch, True)
    draw_34_book(17, 14, 11, 5, 3, dw, False)
    # Loose parchment folio & wax-sealed scroll resting atop right stack (y=11..15)
    c.poly([(19, 14), (26, 11), (27, 13), (20, 16)], cd[6])
    c.line(19, 14, 26, 11, cr[6])
    c.px(23, 13, rd[3])  # crimson wax seal on scroll
    c.px(23, 14, rd[2])

    c.outline_silhouette(dw[0], 1, 3, 30, 30)
    c.shadow_under(5, 29, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-lib-cab (2x3 = 32x48, Class A)
# Tall narrow mahogany index-card cabinet fitted with rows of tiny brass label pulls.
# ---------------------------------------------------------------------------
def make_lib_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    cr = R["cream"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # Class A 3/4 Horizontal Top Slab (6px parallel top plane: x=4..27, y=4..9)
    c.rect(4, 4, 27, 9, wd[2])
    c.rect(6, 5, 25, 8, dw[3])
    c.hline(4, 27, 4, fw[3])
    c.vline(4, 4, 9, fw[2])
    # Small wooden sorting tray with cream index cards on top-left corner (x=7..13, y=2..6)
    c.rect(7, 3, 13, 6, dw[2])
    c.rect(8, 2, 12, 4, cr[6])
    c.hline(8, 12, 3, cd[4])
    # Front cornice lip (y=10) + eave shadow (y=11)
    c.hline(3, 28, 10, fw[3])
    c.hline(5, 26, 11, dw[0])

    # Main Mahogany Index Cabinet Body (x=5..26, y=12..42)
    c.rect(5, 12, 26, 42, dw[1])
    c.vline(5, 12, 41, wd[3])
    c.vline(26, 12, 41, wd[2])

    # 3 Columns x 6 Rows = 18 Miniature Index-Card Drawers (y=13..36)
    cols_x = [(7, 11), (13, 18), (20, 24)]
    for r_idx in range(6):
        dy = 13 + r_idx * 4
        for c_idx, (dx0, dx1) in enumerate(cols_x):
            # One drawer (row 2, center col) pulled out 2px in 3/4 showing white index cards!
            if r_idx == 2 and c_idx == 1:
                c.rect(dx0, dy - 1, dx1, dy, cr[6])     # fanned white index cards inside!
                c.hline(dx0 + 1, dx1 - 1, dy, cd[4])
                c.rect(dx0, dy + 1, dx1, dy + 3, wd[3])  # protruding drawer front
                c.hline(dx0 + 1, dx1 - 1, dy + 2, ch[7])
            else:
                c.rect(dx0, dy, dx1, dy + 2, dw[2])
                c.hline(dx0, dx1, dy, wd[3])
                # Tiny gleaming brass label holder + white card pixel
                mx = (dx0 + dx1) // 2
                c.hline(mx - 1, mx + 1, dy + 1, ch[6])
                c.px(mx, dy + 1, cr[5])

    # Pull-out reference shelf lip + lower carved base & legs (y=37..45)
    c.hline(5, 26, 37, fw[3])
    c.px(15, 37, ch[7])
    c.px(16, 37, ch[6])
    c.rect(7, 39, 24, 41, dw[2])
    c.hline(4, 27, 42, wd[3])
    c.rect(5, 43, 8, 45, dw[2])
    c.rect(23, 43, 26, 45, dw[2])

    c.outline_silhouette(dw[0], 2, 1, 29, 46)
    c.shadow_under(6, 28, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-lib-chr (2x2 = 32x32, Class B)
# Tufted dark-burgundy leather Victorian swivel study chair on brass casters.
# ---------------------------------------------------------------------------
def make_lib_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    br = R["brick"]
    rd = R["red"]
    ch = R["cha"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Curved wrap-around tufted burgundy-leather barrel backrest (x=6..25, y=3..13)
    c.chamfer_rect(6, 3, 25, 11, 2, mp[1])
    c.chamfer_rect(7, 4, 24, 10, 2, br[3])
    c.hline(9, 22, 3, br[4])
    for bx in (10, 14, 17, 21):
        c.px(bx, 7, mp[0])
        c.px(bx, 6, br[5])

    # Turned walnut spindle gallery connecting backrest to curved armrests (y=11..15)
    c.hline(6, 25, 11, fw[2])
    for sx in (7, 10, 13, 18, 21, 24):
        c.vline(sx, 12, 15, wd[3] if sx < 16 else dw[2])
    # Forward-curving 3/4 armrests on left (x=5..8) & right (x=23..26)
    c.rect(5, 11, 8, 17, dw[2])
    c.hline(5, 8, 11, fw[3])
    c.rect(23, 11, 26, 17, dw[2])
    c.hline(23, 26, 11, fw[2])

    # Deep 3/4 Cushioned Burgundy Leather Seat Plane (6px visible plane: x=7..24, y=15..20)
    c.chamfer_rect(7, 15, 24, 20, 1, mp[2])
    c.rect(8, 15, 23, 18, br[3])
    c.hline(9, 22, 15, br[4])
    c.hline(8, 23, 19, rd[2])
    # Mahogany seat rail studded with brass tacks (y=20..21)
    c.hline(7, 24, 20, dw[2])
    for tx in range(8, 24, 3):
        c.px(tx, 20, ch[6])
    c.hline(8, 23, 21, dw[1])

    # Central Brass/Iron Swivel Screw Hub + 4 Splayed Spider Legs on Brass Casters (y=22..29)
    c.rect(14, 22, 17, 25, kr[2])
    c.hline(14, 17, 23, ch[6])
    c.px(15, 24, ch[7])
    # 4 splayed mahogany legs (2 front-outer lower, 2 rear-inner slightly higher)
    c.line(14, 25, 8, 28, wd[3])
    c.line(14, 26, 8, 29, dw[2])
    c.line(17, 25, 23, 28, wd[2])
    c.line(17, 26, 23, 29, dw[1])
    c.line(14, 25, 11, 27, dw[1])
    c.line(17, 25, 20, 27, dw[1])
    # Gleaming brass caster wheels at all 4 leg tips
    for cx_w, cy_w in ((8, 29), (23, 29), (11, 27), (20, 27)):
        c.px(cx_w, cy_w, ch[7])
        c.px(cx_w + (1 if cx_w < 16 else -1), cy_w, ch[5])

    c.outline_silhouette(dw[0], 4, 2, 27, 30)
    c.shadow_ellipse(16.0, 29.0, 9.5, 2.0, sh)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-lib-lmp (2x3 = 32x48, Class A)
# Ornate brass floor reading stand crowned with twin glowing emerald glass shades.
# ---------------------------------------------------------------------------
def make_lib_lmp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ch = R["cha"]
    kr = R["kuro"]
    sn = R["stone"]
    gr = R["green"]
    fl = R["foliage"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Stepped Dark-Marble & Brass 3/4 Circular Base (cx=15.5, cy=42.5, rx=7.2, ry=2.8)
    c.ellipse(15.5, 43.0, 7.2, 2.8, kr[2])
    c.ellipse(15.5, 42.4, 6.4, 2.3, kr[4])
    c.hline(11, 17, 41, sn[5])
    c.ellipse(15.5, 41.6, 4.2, 1.5, ch[6])
    c.px(14, 41, ch[7])

    # Fluted Brass Central Column + Small Mid-Height Round Accessory Tray (y=13..41)
    c.rect(15, 12, 16, 41, ch[5])
    c.vline(15, 12, 41, ch[7])
    for ky in (19, 34):
        c.hline(14, 17, ky, ch[6])
        c.px(14, ky, ch[7])
    # Mid-height 3/4 elliptical brass book/spectacles tray at cy=27.5
    c.ellipse(15.5, 27.8, 5.2, 2.1, ch[4])
    c.ellipse(15.5, 27.3, 4.4, 1.6, ch[6])
    c.hline(12, 16, 26, ch[7])
    # Central spire finial at top of stem (y=7..11)
    c.vline(15, 8, 11, ch[7])
    c.vline(16, 8, 11, ch[5])
    c.px(15, 7, og[5])

    # Twin S-Curved Gooseneck Brass Branches arching left (x=6..14) & right (x=17..25)
    c.line(14, 15, 11, 13, ch[6])
    c.line(11, 13, 8, 8, ch[7])
    c.line(17, 15, 20, 13, ch[5])
    c.line(20, 13, 23, 8, ch[6])
    # Filigree scroll loops under arms
    c.px(12, 16, ch[6])
    c.px(19, 16, ch[5])

    # Twin Cased Emerald-Green Glass Shades (left cx=7.5, right cx=23.5, y=9..15)
    for sx in (7, 23):
        # Brass socket cap
        c.hline(sx, sx + 1, 9, ch[7])
        # Conical/domed emerald glass shade
        c.poly([(sx - 1, 10), (sx + 2, 10), (sx + 4, 14), (sx - 3, 14)], gr[2])
        c.poly([(sx - 1, 10), (sx + 1, 10), (sx + 2, 14), (sx - 2, 14)], gr[3])
        c.line(sx - 1, 11, sx - 2, 13, gr[4])
        c.px(sx - 1, 11, wh[6])  # crisp glass specular highlight
        c.px(sx + 3, 13, fl[1])  # deep emerald edge shade

    c.outline_silhouette(kr[0], 2, 6, 29, 46)
    c.shadow_ellipse(16.5, 44.0, 7.8, 2.4, sh)

    # Warm glowing bulbs peeking under each emerald glass shade (drawn AFTER outline)
    for sx in (7, 23):
        c.hline(sx - 2, sx + 3, 15, og[4])
        c.hline(sx - 1, sx + 2, 15, og[5])
        c.px(sx, 15, wh[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-lib-shf", 3, 4, "Class A", make_lib_shf),
    ("gm-w01-lib-dsk", 4, 2, "Class B", make_lib_dsk),
    ("gm-w01-lib-glb", 2, 3, "Class A", make_lib_glb),
    ("gm-w01-lib-lad", 2, 4, "Class A", make_lib_lad),
    ("gm-w01-lib-lct", 2, 3, "Class A", make_lib_lct),
    ("gm-w01-lib-tbl", 3, 2, "Class B", make_lib_tbl),
    ("gm-w01-lib-pil", 2, 2, "Class B", make_lib_pil),
    ("gm-w01-lib-cab", 2, 3, "Class A", make_lib_cab),
    ("gm-w01-lib-chr", 2, 2, "Class B", make_lib_chr),
    ("gm-w01-lib-lmp", 2, 3, "Class A", make_lib_lmp),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM01 Victorian Gothic Manor - Batch gm01_b03 Grand Gothic Library (4x QA | gothic-manor.json)",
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
        stage_zone_h = 268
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

        short_id = item_id.replace("gm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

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

    verify_against_catalog("gm01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
