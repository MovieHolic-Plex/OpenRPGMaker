#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b09.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b09
Title: 사막 성문 경비대·언월도 거치대·방벽·깃발·신호 화로 (10)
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

BATCH_NAME = "de01_b09"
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
# 1. de-w01-grd-wep (3x3 = 48x48, Class A)
# Carved cedar desert guard rack holding curved scimitars, tasseled spears, and brass shields.
# ---------------------------------------------------------------------------
def make_grd_wep() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    yl = R["yellow"]
    orng = R["orange"]
    rd = R["red"]
    tl = R["teal"]

    c.shadow_under(5, 43, 43, 44, wd[0])

    # Planked 3/4 base platform (x=5..42, y=33..43)
    c.chamfer_rect(5, 33, 42, 43, 1, wd[2])
    c.rect(6, 33, 41, 38, cd[4])
    c.hline(6, 41, 33, cd[6])
    c.rect(6, 39, 41, 42, cd[2])
    for rx in (10, 23, 37):
        c.px(rx, 40, yl[4])

    # Carved cedar upright posts & arched top crossbeam (x=8..39, y=10..36)
    for px_p in (8, 37):
        c.rect(px_p, 10, px_p + 2, 36, wd[2])
        c.vline(px_p, 10, 36, cd[4])
    c.rect(8, 11, 39, 14, cd[3])
    c.hline(8, 39, 11, cd[5])
    c.rect(10, 23, 37, 25, cd[3])
    c.hline(10, 37, 23, cd[5])

    # Left & right tall tasseled desert guard spears (x=12, 15, 33, 36, y=3..36)
    for sx in (12, 15, 33, 36):
        c.vline(sx, 8, 36, cd[3])
        # Leaf-shaped steel spearhead
        c.vline(sx, 3, 7, st[5])
        c.px(sx - 1, 6, st[4])
        c.px(sx + 1, 6, st[3])
        c.px(sx, 3, st[6])
        # Crimson & gold silk tassel below spearhead
        c.rect(sx - 1, 8, sx + 1, 9, rd[4])
        c.px(sx, 8, yl[4])

    # Two curved Damascus steel scimitars racked across center pegs (y=16..22)
    for sy_base in (16, 20):
        # Gold crescent hilt on left
        c.rect(18, sy_base, 20, sy_base + 1, yl[4])
        c.px(20, sy_base - 1, yl[5])
        c.px(20, sy_base + 2, yl[3])
        # Curved gleaming scimitar blade sweeping right & up
        c.hline(21, 28, sy_base + 1, st[4])
        c.hline(22, 29, sy_base, st[6])
        c.px(30, sy_base - 1, st[6])
        c.px(29, sy_base + 1, st[3])

    # Twin embossed brass-and-turquoise round Saracen buckler shields at front (y=26..37)
    for cx in (19, 29):
        c.ellipse(cx, 32, 5.2, 5.2, orng[3])
        c.ellipse(cx - 0.5, 31.5, 4.2, 4.2, yl[4])
        c.ellipse_ring(cx, 32, 4.8, 4.8, yl[3])
        c.ellipse(cx, 32, 2.2, 2.2, tl[3])
        c.px(cx, 32, yl[5])
        c.px(cx - 2, 30, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-grd-par (4x2 = 64x32, Class B)
# Warm sandstone desert city crenelated merlon wall topped with geometric stepped trim.
# ---------------------------------------------------------------------------
def make_grd_par() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    br = R["brick"]
    yl = R["yellow"]

    c.shadow_under(3, 60, 28, 29, st[0])

    # Main wall body: 3/4 top wall thickness plane (y=10..14) + front sandstone elevation (y=15..28)
    c.rect(3, 10, 60, 28, st[2])
    c.rect(4, 10, 59, 14, cr[4])
    c.hline(4, 59, 10, cr[5])

    # Four classic Arabian stepped merlons rising along top (y=3..13)
    merlon_centers = (10, 24, 39, 53)
    for mcx in merlon_centers:
        # Lower merlon tier (width 11, y=7..13) with 3/4 top ledge
        c.rect(mcx - 5, 7, mcx + 5, 13, cr[3])
        c.rect(mcx - 5, 7, mcx + 5, 9, cr[5])
        c.hline(mcx - 5, mcx + 5, 7, cr[6])
        # Middle stepped tier (width 7, y=5..10)
        c.rect(mcx - 3, 5, mcx + 3, 10, cr[3])
        c.rect(mcx - 3, 5, mcx + 3, 7, cr[5])
        # Top cap tier (width 3, y=3..8)
        c.rect(mcx - 1, 3, mcx + 1, 8, cr[4])
        c.hline(mcx - 1, mcx + 1, 3, cr[6])
        # Front face inner recessed relief
        c.rect(mcx - 2, 9, mcx + 2, 12, cr[2])
        c.px(mcx, 10, tl[3])

    # Geometric turquoise, terracotta & gold mosaic frieze across wall face (y=15..17)
    c.rect(4, 15, 59, 17, tl[3])
    for tx in range(5, 59, 4):
        c.px(tx, 16, yl[4])
        c.px(tx + 1, 15, tl[5])
        c.px(tx + 2, 16, br[4])
    c.hline(4, 59, 14, cr[2])
    c.hline(4, 59, 18, st[1])

    # Ashlar sandstone masonry courses (y=19..25) + battered plinth base (y=26..28)
    c.rect(4, 19, 59, 25, cr[3])
    c.hline(4, 59, 19, cr[4])
    c.hline(4, 59, 22, st[2])
    for gx in range(11, 58, 10):
        c.vline(gx, 19, 22, st[2])
        c.px(gx + 1, 20, cr[5])
    for gx in range(6, 58, 10):
        c.vline(gx, 22, 25, st[2])
        c.px(gx + 1, 23, cr[4])
    c.rect(3, 26, 60, 28, st[3])
    c.hline(3, 60, 26, cr[4])
    c.hline(3, 60, 28, st[1])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-grd-bnr (2x4 = 32x64, Class A)
# Tall brass-tipped lance pole flying a swallowtail crimson-and-teal desert emirate banner.
# ---------------------------------------------------------------------------
def make_grd_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    orng = R["orange"]
    cd = R["cedar"]

    c.shadow_ellipse(11, 60, 7.5, 2.2, st[0])

    # Carved sandstone & brass octagonal pedestal base (x=5..16, y=50..60)
    c.chamfer_rect(5, 50, 16, 59, 2, st[2])
    c.chamfer_rect(6, 50, 15, 54, 1, cr[4])
    c.hline(7, 14, 50, cr[5])
    c.rect(6, 55, 15, 58, cr[3])
    c.hline(7, 14, 56, tl[3])
    c.rect(8, 47, 13, 50, yl[3])
    c.hline(8, 13, 47, yl[5])

    # Tall lance pole shaft (x=10..11, y=7..47) + gilded crescent-spear finial (y=2..8)
    c.rect(10, 7, 11, 47, cd[3])
    c.vline(10, 7, 47, cd[5])
    for ry in (11, 26, 38):
        c.hline(9, 12, ry, yl[4])
    # Brass crescent & spear finial at top
    c.ellipse_ring(10.5, 6, 2.5, 2.0, yl[4])
    c.vline(10, 2, 6, yl[5])
    c.vline(11, 3, 6, yl[4])

    # Left hanging gold tassel cords (x=7..8, y=12..21)
    c.line(9, 11, 7, 18, yl[4])
    c.rect(7, 18, 8, 20, rd[4])
    c.px(7, 18, yl[5])

    # Flowing swallowtail crimson-and-teal desert emirate banner (x=12..28, y=11..42)
    # Main crimson silk body with slight wave ripple & twin swallowtail points at bottom/right
    c.poly([(12, 11), (27, 13), (27, 23), (22, 26), (28, 30), (26, 39), (19, 34), (14, 41), (12, 41)], rd[3])
    c.poly([(12, 12), (25, 14), (20, 25), (12, 34)], rd[4])
    # Royal turquoise top & bottom border bands + gold trim lines
    c.line(12, 11, 27, 13, yl[4])
    c.line(12, 12, 27, 14, tl[3])
    c.line(12, 13, 26, 15, tl[4])
    c.line(12, 14, 26, 16, yl[4])
    # Lower swallowtail teal trim
    c.line(13, 39, 19, 33, tl[3])
    c.line(19, 33, 26, 38, tl[3])

    # Radiant golden crescent & sun star emblem in center of crimson field (cx=18, cy=23)
    c.ellipse_ring(18, 23, 3.2, 3.2, yl[4])
    c.px(16, 22, yl[5])
    c.px(16, 23, yl[5])
    c.px(16, 24, yl[5])
    # Erase right side of ring back to crimson so crescent faces right
    c.vline(20, 21, 25, rd[3])
    c.vline(21, 21, 25, rd[3])
    # Golden star inside crescent
    c.hline(18, 20, 23, yl[5])
    c.vline(19, 22, 24, yl[5])
    c.px(19, 23, orng[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-grd-brz (2x3 = 32x48, Class A)
# Fluted sandstone gate pedestal cradling a riveted bronze fire bowl ablaze with amber flame.
# ---------------------------------------------------------------------------
def make_grd_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    ch = R["cha"]
    ku = R["kuro"]
    rd = R["red"]
    orng = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    c.shadow_ellipse(16, 44, 11, 2.5, st[0])

    # Stepped sandstone gate pedestal base (x=6..25, y=36..44)
    c.chamfer_rect(6, 36, 25, 43, 1, st[2])
    c.rect(7, 36, 24, 39, cr[4])
    c.hline(7, 24, 36, cr[5])
    c.rect(7, 40, 24, 42, cr[2])

    # Fluted sandstone column shaft (x=9..22, y=22..36) + turquoise tile neck band
    c.rect(9, 22, 22, 36, cr[3])
    for fx in (10, 13, 16, 19):
        c.vline(fx, 25, 35, cr[5])
        c.vline(fx + 1, 25, 35, st[2])
    c.rect(8, 22, 23, 24, tl[3])
    c.hline(8, 23, 22, tl[5])

    # Riveted bronze/iron cauldron fire bowl (cx=15.5, cy=18, rx=10.5, ry=4.8)
    c.ellipse(15.5, 19.0, 10.2, 4.6, ch[2])
    c.ellipse(15.0, 18.0, 9.6, 4.2, ch[4])
    # Brass rim & rivets + side ring handles
    c.ellipse(15.5, 16.5, 10.2, 3.6, ch[5])
    for rx in range(8, 24, 3):
        c.px(rx, 19, yl[4])
    c.ellipse_ring(5, 18, 1.5, 1.8, yl[3])
    c.ellipse_ring(26, 18, 1.5, 1.8, yl[3])
    # Bed of glowing coals inside cauldron top plane
    c.ellipse(15.5, 16.5, 8.4, 2.6, ku[1])
    c.ellipse(15.5, 16.5, 6.8, 2.0, rd[2])

    # Flame silhouette body (so outline hugs outer fire bowl & base cleanly; inner bright flame drawn post-outline!)
    c.poly([(9, 16), (22, 16), (20, 10), (18, 12), (16, 5), (13, 11), (11, 9)], rd[3])

    c.outline_silhouette(ink)

    # Roaring layered amber/gold/white beacon flames & sparks AFTER outline
    c.poly([(10, 16), (21, 16), (19, 11), (16, 6), (13, 11), (11, 10)], orng[3])
    c.poly([(12, 16), (19, 16), (18, 12), (16, 8), (14, 12)], orng[4])
    c.poly([(13, 16), (18, 16), (16, 10), (14, 13)], yl[4])
    c.rect(15, 13, 16, 16, yl[5])
    c.px(15, 14, wh[6])
    # Rising sparks
    for sx, sy, scol in ((12, 6, orng[4]), (19, 7, yl[4]), (15, 3, yl[5]), (17, 4, orng[4])):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-grd-tnt (3x3 = 48x48, Class A)
# Shaded navy-and-cream striped guard pavilion shielding a sentry bench and spear stand.
# ---------------------------------------------------------------------------
def make_grd_tnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    cd = R["cedar"]
    wd = R["wood"]
    stl = R["steel"]

    c.shadow_under(4, 44, 43, 44, st[0])

    # Sandstone sentry platform base (x=5..42, y=31..43)
    c.chamfer_rect(5, 31, 42, 43, 2, st[2])
    c.chamfer_rect(6, 31, 41, 38, 1, cr[3])
    c.hline(7, 40, 31, cr[4])
    c.rect(6, 39, 41, 42, st[3])
    for gx in (14, 24, 34):
        c.vline(gx, 39, 42, st[1])

    # Rear posts & interior shadow
    c.vline(9, 15, 32, wd[2])
    c.vline(38, 15, 32, wd[2])

    # Interior sentry bench (x=10..27, y=27..36) + guard buckler shield on bench
    c.rect(10, 28, 27, 32, cd[4])
    c.hline(10, 27, 28, cd[5])
    c.rect(11, 32, 13, 36, wd[2])
    c.rect(24, 32, 26, 36, wd[2])
    c.ellipse(22, 28.5, 3.2, 1.8, yl[4])
    c.px(22, 28, yl[5])

    # Interior upright spear stand on right (x=31..37, y=17..36)
    c.rect(31, 32, 37, 36, wd[3])
    for sx in (32, 34, 36):
        c.vline(sx, 17, 33, cd[4])
        c.vline(sx, 15, 17, stl[5])
        c.px(sx, 20, rd[4])

    # Front pavilion corner posts (x=6..8, x=39..41, y=15..40) + hanging lantern
    c.rect(6, 15, 8, 39, cd[3])
    c.vline(6, 15, 39, cd[5])
    c.rect(39, 15, 41, 39, cd[3])
    c.vline(39, 15, 39, cd[4])
    # Hanging brass sentry lantern under eaves
    c.vline(13, 17, 19, yl[3])
    c.rect(12, 19, 14, 22, yl[4])

    # Pitched navy-and-cream striped pavilion canopy roof (y=4..16)
    for sx in range(4, 43, 4):
        is_navy = ((sx - 4) // 4) % 2 == 0
        col_m = nv[3] if is_navy else cr[4]
        col_h = nv[4] if is_navy else cr[5]
        x_end = min(43, sx + 3)
        # Converge toward roof ridge (x=16..31, y=5)
        t0 = (sx - 4) / 39.0
        t1 = (x_end - 4) / 39.0
        rx0 = 15 + t0 * 17
        rx1 = 15 + t1 * 17
        c.poly([(sx, 14), (x_end, 14), (rx1, 5), (rx0, 5)], col_m)
        c.hline(int(rx0), int(rx1), 6, col_h)

    # Scalloped crimson-and-gold valance along front eaves (y=14..17)
    c.hline(4, 43, 14, yl[4])
    c.rect(4, 15, 43, 16, rd[3])
    for vx in range(5, 42, 4):
        c.hline(vx, vx + 2, 17, nv[2] if (vx // 4) % 2 == 0 else cr[4])
        c.px(vx + 1, 18, yl[4])

    # Brass crescent roof finial at peak (cx=23.5, y=2..5)
    c.hline(16, 31, 5, yl[4])
    c.vline(23, 2, 5, yl[5])
    c.px(24, 3, yl[4])

    c.outline_silhouette(ink)
    c.px(13, 20, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-grd-can (3x2 = 48x32, Class B)
# Engraved antique bronze citadel cannon mounted on heavy red-painted timber wheels.
# ---------------------------------------------------------------------------
def make_grd_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    ch = R["cha"]
    yl = R["yellow"]
    orng = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    cd = R["cedar"]
    wd = R["wood"]
    ku = R["kuro"]
    sw = R["straw"]

    c.shadow_under(8, 43, 27, 29, wd[0])

    # Far-side spoked wheel rim peeking behind barrel (cx=22, cy=15, r=4.5)
    c.ellipse(22, 15, 4.6, 4.6, mp[1])
    c.ellipse_ring(22, 15, 4.4, 4.4, ku[3])

    # Stepped crimson-painted oak gun carriage cheek & trail (x=13..39, y=13..25)
    c.poly([(13, 14), (27, 14), (39, 23), (39, 26), (13, 23)], rd[2])
    c.poly([(14, 14), (26, 14), (37, 22), (14, 21)], rd[3])
    c.line(14, 14, 26, 14, yl[4])
    for bx, by in ((16, 17), (22, 18), (29, 21), (35, 24)):
        c.px(bx, by, yl[4])

    # Engraved antique bronze cannon barrel angled slightly up-left (x=4..35, y=6..17)
    c.poly([(5, 8), (33, 12), (33, 18), (5, 13)], ch[4])
    c.poly([(5, 8), (33, 12), (33, 14), (5, 10)], ch[6])
    c.line(6, 9, 32, 13, yl[5])
    # Flared bronze muzzle ring & dark bore mouth on left (x=4..7, y=7..14)
    c.ellipse(5.5, 10.5, 2.0, 3.6, yl[4])
    c.ellipse(4.8, 10.5, 1.2, 2.2, ku[1])
    # Decorative gold arabesque reinforcement bands along barrel + cascabel knob on right
    for rx, ry0, ry1 in ((12, 9, 14), (20, 10, 16), (28, 11, 17)):
        c.vline(rx, ry0, ry1, yl[4])
        c.px(rx, ry0, yl[5])
    c.ellipse(35, 15, 2.0, 2.0, yl[4])
    c.px(35, 14, yl[5])
    # Coiled linstock fuse cord at breech
    c.px(31, 11, sw[5])
    c.px(32, 10, orng[4])

    # Foreground heavy red-painted spoked wheel with iron tire (cx=19, cy=23, r=5.5)
    c.ellipse(19, 23, 5.6, 5.6, ku[2])
    c.ellipse(19, 23, 4.5, 4.5, rd[3])
    c.ellipse(19, 23, 3.3, 3.3, mp[1])
    c.hline(15, 23, 23, rd[4])
    c.vline(19, 19, 27, rd[4])
    c.line(16, 20, 22, 26, rd[3])
    c.line(16, 26, 22, 20, rd[3])
    c.ellipse(19, 23, 1.6, 1.6, yl[4])
    c.px(18, 22, yl[5])

    # Pyramid of 3 iron cannonballs beside carriage trail (x=37..43, y=22..27)
    for cx_b, cy_b in ((38, 26), (42, 26), (40, 23)):
        c.ellipse(cx_b, cy_b, 2.0, 2.0, ku[2])
        c.px(cx_b - 1, cy_b - 1, ku[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-grd-bar (3x2 = 48x32, Class B)
# Sandstone-weighted spiked timber gate checkpoint barrier with hanging lantern.
# ---------------------------------------------------------------------------
def make_grd_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    so = R["soil"]
    sw = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    stl = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]

    c.shadow_under(4, 44, 27, 29, wd[0])

    # Twin sandstone anchor blocks & burlap sandbags at base (y=20..28)
    for bx in (5, 33):
        c.chamfer_rect(bx, 21, bx + 8, 28, 1, st[2])
        c.rect(bx + 1, 21, bx + 7, 24, cr[4])
        c.hline(bx + 1, bx + 7, 21, cr[5])
        c.rect(bx + 1, 25, bx + 7, 27, cr[3])
    # Stacked desert sandbags in center-underneath (x=15..31, y=22..28)
    for sx, sy in ((16, 26), (23, 26), (29, 26), (19, 23), (26, 23)):
        c.ellipse(sx, sy, 3.8, 2.0, so[3])
        c.ellipse(sx - 0.5, sy - 0.4, 2.8, 1.3, sw[4])

    # Vertical end timber uprights (x=8..10, x=36..38, y=10..23)
    for px_u in (8, 36):
        c.rect(px_u, 10, px_u + 2, 23, wd[2])
        c.vline(px_u, 10, 23, cd[4])

    # Heavy horizontal checkpoint beam painted with crimson-and-cream warning chevrons (x=5..39, y=13..17)
    c.rect(5, 13, 39, 17, wd[2])
    for cx_s in range(6, 38, 4):
        col_c = rd[3] if ((cx_s - 6) // 4) % 2 == 0 else cr[5]
        c.rect(cx_s, 13, min(38, cx_s + 3), 16, col_c)
    c.hline(6, 38, 13, cr[6])

    # Crossed sharpened timber & steel-tipped pikes jutting through beam (y=5..22)
    for px_s in (12, 18, 24, 30):
        # Forward-leaning pike (top-left to bottom-right)
        c.line(px_s - 2, 6, px_s + 2, 21, cd[4])
        c.line(px_s - 1, 6, px_s + 3, 21, wd[3])
        c.px(px_s - 2, 5, stl[6])
        c.px(px_s - 2, 6, stl[5])
        c.px(px_s - 1, 5, stl[4])
        # Iron binding strap at beam intersection
        c.rect(px_s - 1, 14, px_s + 1, 16, ku[3])

    # Right iron bracket arm & hanging amber checkpoint lantern (x=38..43, y=10..21)
    c.hline(38, 42, 11, ku[4])
    c.vline(41, 11, 14, ku[3])
    c.rect(40, 14, 42, 19, yl[3])
    c.hline(39, 43, 14, ku[4])
    c.hline(39, 43, 19, ku[3])

    c.outline_silhouette(ink)
    c.rect(40, 15, 42, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-grd-drm (2x2 = 32x32, Class B)
# Pair of hemispherical hammered copper desert kettledrums (naqqara) on carved stand.
# ---------------------------------------------------------------------------
def make_grd_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    ak = R["aka"]
    orng = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    sw = R["straw"]
    rd = R["red"]

    c.shadow_ellipse(16, 28, 12, 2.4, wd[0])

    # Carved X-frame cedar drum stand & crimson tassel cloth (x=4..27, y=18..28)
    c.line(5, 19, 13, 27, wd[2])
    c.line(6, 19, 14, 27, cd[4])
    c.line(13, 19, 5, 27, cd[3])
    c.line(18, 20, 25, 27, wd[2])
    c.line(19, 20, 26, 27, cd[4])
    c.line(25, 20, 18, 27, cd[3])
    c.hline(6, 25, 23, wd[3])
    # Crimson guard banneret between drums
    c.poly([(13, 18), (18, 18), (17, 24), (15.5, 22), (14, 24)], rd[3])
    c.hline(13, 18, 18, yl[4])

    # Left larger bass copper kettledrum (cx=10, cy=14.5)
    c.ellipse(10, 17, 6.2, 5.2, ak[2])
    c.ellipse(9.5, 16.2, 5.5, 4.6, ak[4])
    c.ellipse(8.5, 15.8, 3.2, 3.0, orng[4])
    # Criss-cross rawhide tension lacing over copper bowl
    for lx in range(6, 15, 3):
        c.line(lx, 14, lx + 1, 20, sw[4])
        c.line(lx + 1, 14, lx, 20, sw[3])
    # Taut rawhide top drumhead plane
    c.ellipse(10, 13, 6.4, 3.0, sw[3])
    c.ellipse(10, 12.8, 5.6, 2.5, cr[5])
    c.ellipse(10, 12.8, 2.5, 1.1, cr[4])
    c.px(8, 12, cr[6])

    # Right medium tenor copper kettledrum (cx=22, cy=16)
    c.ellipse(22, 18, 5.2, 4.5, ak[2])
    c.ellipse(21.5, 17.5, 4.4, 3.8, ak[4])
    c.px(20, 17, orng[4])
    for lx in range(19, 26, 3):
        c.line(lx, 15, lx + 1, 21, sw[4])
    c.ellipse(22, 14.5, 5.3, 2.5, sw[3])
    c.ellipse(22, 14.3, 4.6, 2.0, cr[5])
    c.px(21, 14, cr[6])

    # Pair of curved wooden naqqara beaters resting across the drumheads
    c.line(6, 9, 13, 13, cd[5])
    c.px(13, 13, yl[4])
    c.line(25, 10, 20, 14, cd[5])
    c.px(20, 14, yl[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-grd-chk (2x2 = 32x32, Class B)
# Shaded wooden customs desk holding scroll register, coin box, and brass inkpot.
# ---------------------------------------------------------------------------
def make_grd_chk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    sw = R["straw"]

    c.shadow_under(4, 28, 28, 29, wd[0])

    # Sturdy customs desk: top plane (x=3..28, y=9..18) + carved front panel with official emirate seal (y=19..28)
    c.chamfer_rect(3, 9, 28, 28, 1, wd[2])
    c.rect(4, 9, 27, 17, cd[4])
    c.hline(4, 27, 9, cd[6])
    c.rect(4, 18, 27, 27, cd[2])
    for lx in (4, 25):
        c.rect(lx, 18, lx + 2, 28, wd[2])
        c.vline(lx, 18, 28, cd[4])
    # Official turquoise & gold customs plaque on front apron
    c.rect(11, 20, 20, 25, tl[2])
    c.frame(11, 20, 20, 25, yl[4])
    c.hline(14, 17, 22, yl[5])
    c.px(15, 23, yl[4])

    # Open customs toll register ledger on left of desktop (x=5..15, y=10..16)
    c.rect(5, 10, 15, 16, rd[2])
    c.rect(6, 10, 9, 15, cr[5])
    c.rect(11, 10, 14, 15, cr[5])
    c.vline(10, 10, 15, rd[3])
    c.hline(7, 8, 12, wd[2])
    c.hline(7, 8, 14, wd[2])
    c.hline(12, 13, 12, rd[3])
    c.hline(12, 13, 14, wd[2])

    # Center-right iron-bound customs toll strongbox with gold coin stack (x=17..23, y=8..14)
    c.rect(17, 8, 23, 14, dw[2])
    c.rect(18, 8, 22, 11, dw[4])
    c.frame(17, 8, 23, 14, yl[3])
    c.px(20, 12, yl[5])
    c.rect(17, 15, 18, 16, yl[4])
    c.px(17, 15, yl[5])

    # Far-right brass inkpot & upright reed pen (x=24..27, y=6..16)
    c.ellipse(25, 15, 1.6, 1.3, yl[4])
    c.px(25, 14, ink)
    c.line(25, 14, 27, 6, sw[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-grd-qvr (2x2 = 32x32, Class B)
# Leather-bound desert archery barrel bristling with fletched arrows and recurve bows.
# ---------------------------------------------------------------------------
def make_grd_qvr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    ch = R["cha"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]
    cr = R["cream"]
    sw = R["straw"]

    c.shadow_ellipse(16, 28, 11, 2.4, wd[0])

    # Brass-hooped crimson-tooled leather archery barrel (cx=12.5, y=12..28)
    c.ellipse(12.5, 26.5, 6.2, 2.4, ch[1])
    c.rect(7, 13, 18, 26, ch[3])
    c.rect(8, 13, 12, 26, ch[5])
    # Embossed crimson leather middle band + top & bottom brass hoops
    c.rect(7, 18, 18, 22, rd[2])
    c.rect(8, 18, 12, 22, rd[3])
    c.px(11, 20, yl[4])
    c.px(14, 20, yl[4])
    c.hline(7, 18, 15, yl[4])
    c.hline(7, 18, 24, yl[4])
    # Open dark interior rim of barrel at y=13
    c.ellipse(12.5, 13, 5.8, 2.2, yl[4])
    c.ellipse(12.5, 13, 4.6, 1.5, wd[0])

    # Bristling cluster of fletched desert arrows sticking up out of barrel (y=4..13)
    arrows = (
        (9, 13, 7, 5, rd[4], wh[6]),
        (11, 13, 10, 4, wh[6], rd[4]),
        (13, 13, 13, 4, tl[4], yl[5]),
        (15, 13, 16, 5, rd[4], wh[6]),
        (16, 13, 18, 6, yl[4], rd[4]),
    )
    for ax0, ay0, ax1, ay1, fcol1, fcol2 in arrows:
        c.line(ax0, ay0, ax1, ay1, sw[4])
        # Feather fletching near top end
        c.px(ax1, ay1, fcol1)
        c.px(ax1 - 1 if ax1 <= 12 else ax1 + 1, ay1 + 1, fcol2)
        c.px(ax1, ay1 + 1, fcol1)

    # Two composite desert recurve bows leaning against right side of barrel (x=18..26, y=6..27)
    # Bowstring (taut vertical-diagonal cream cord)
    c.line(19, 7, 19, 26, cr[5])
    # Double-curved horn & cedar recurve bow limbs
    pts_bow = [(19, 7), (23, 9), (22, 15), (24, 17), (22, 19), (24, 24), (19, 26)]
    for i in range(len(pts_bow) - 1):
        x0, y0 = pts_bow[i]
        x1, y1 = pts_bow[i + 1]
        c.line(x0, y0, x1, y1, cd[5])
        c.line(x0 + 1, y0, x1 + 1, y1, wd[3])
    # Brass grip & horn nock tips
    c.rect(23, 16, 24, 18, yl[4])
    c.px(19, 7, yl[5])
    c.px(19, 26, yl[5])

    c.outline_silhouette(ink)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-grd-wep", 3, 3, "Class A", make_grd_wep),
    ("de-w01-grd-par", 4, 2, "Class B", make_grd_par),
    ("de-w01-grd-bnr", 2, 4, "Class A", make_grd_bnr),
    ("de-w01-grd-brz", 2, 3, "Class A", make_grd_brz),
    ("de-w01-grd-tnt", 3, 3, "Class A", make_grd_tnt),
    ("de-w01-grd-can", 3, 2, "Class B", make_grd_can),
    ("de-w01-grd-bar", 3, 2, "Class B", make_grd_bar),
    ("de-w01-grd-drm", 2, 2, "Class B", make_grd_drm),
    ("de-w01-grd-chk", 2, 2, "Class B", make_grd_chk),
    ("de-w01-grd-qvr", 2, 2, "Class B", make_grd_qvr),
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
        f"DE01 Grand Bazaar & Caravanserai - Batch {BATCH_NAME} City Gate Guard & Fortifications (4x QA | fable-city.json)",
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
