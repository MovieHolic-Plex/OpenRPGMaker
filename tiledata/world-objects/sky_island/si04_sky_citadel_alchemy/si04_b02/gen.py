#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI04 batch si04_b02.

Slug: si04_sky_citadel_alchemy / Batch: si04_b02
Title: 천공 귀족 백대리석 정원·파고라·티테이블·분재 화분 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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


def draw_rose_cluster(c: Canvas, cx: int, cy: int, main_col: RGBA, hi_col: RGBA, leaf_col: RGBA) -> None:
    """Paint a crisp 3x3 sky-rose blossom with emerald sepal."""
    c.px(cx - 1, cy, leaf_col)
    c.px(cx + 1, cy + 1, leaf_col)
    c.rect(cx, cy - 1, cx + 1, cy, main_col)
    c.px(cx - 1, cy - 1, main_col)
    c.px(cx, cy - 1, hi_col)


# ---------------------------------------------------------------------------
# 1. si-w04-grd-prg (4x4 = 64x64, Class A)
# Airy white-marble garden pergola trellised with lush emerald vines and pink sky-roses.
# ---------------------------------------------------------------------------
def make_grd_prg() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    fl = R["foliage"]
    gn = R["green"]
    pk = R["pink"]
    bl = R["blue"]
    tl = R["teal"]
    st = R["stone"]

    # Raised white-marble octagonal garden terrace deck (x=6..57, y=44..59)
    c.chamfer_rect(6, 46, 57, 59, 4, cw[2])
    c.chamfer_rect(7, 44, 56, 56, 4, wh[5])
    c.hline(11, 52, 44, wh[6])
    c.hline(10, 53, 57, cw[3])
    c.hline(11, 52, 59, st[3])
    # Celestial azure & gold compass medallion inlaid on patio floor (cx=31.5, cy=50.0)
    c.ellipse(31.5, 50.0, 11.0, 3.6, cw[4])
    c.ellipse(31.5, 50.0, 8.0, 2.5, bl[4])
    c.ellipse(31.5, 50.0, 4.5, 1.4, tl[4])
    c.hline(29, 34, 50, ch[6])

    # Low rear white-marble balustrade connecting rear columns (x=15..48, y=38..45)
    c.hline(15, 48, 38, wh[5])
    c.hline(15, 48, 39, cw[3])
    c.hline(15, 48, 44, cw[3])
    for bx in range(18, 46, 4):
        c.vline(bx, 40, 43, cw[4])
        c.vline(bx + 1, 40, 43, cw[2])

    # Rear marble columns (x=12..16 and x=47..51, y=15..46)
    for rx in (12, 47):
        c.rect(rx, 15, rx + 4, 46, cw[3])
        c.vline(rx + 1, 15, 46, wh[5])
        c.vline(rx + 3, 15, 46, cw[2])
        c.hline(rx - 1, rx + 5, 16, ch[5])
        c.hline(rx - 1, rx + 5, 45, cw[4])

    # Overhead 3/4 pergola roof lattice & cross-rafters (x=3..60, y=5..22)
    # Rear cross-beam (y=7..9)
    c.rect(6, 7, 57, 9, cw[3])
    c.hline(6, 57, 7, wh[6])
    # Longitudinal 3/4 rafters running back-to-front
    for tx in range(9, 56, 6):
        c.rect(tx, 5, tx + 2, 21, wh[5])
        c.vline(tx, 5, 21, wh[6])
        c.vline(tx + 2, 5, 21, cw[3])
    # Horizontal trellis slats across top plane
    for ty in (10, 14):
        c.hline(5, 58, ty, wh[6])
        c.hline(5, 58, ty + 1, cw[3])
    # Prominent front sculpted marble & gilded architrave beam (x=3..60, y=17..22)
    c.chamfer_rect(3, 17, 60, 21, 1, wh[5])
    c.hline(4, 59, 17, wh[6])
    c.hline(4, 59, 20, ch[6])
    c.hline(5, 58, 21, cw[2])

    # Front fluted white-marble columns with gilded Corinthian capitals & plinths (y=21..56)
    for fx in (7, 51):
        # Plinth base
        c.rect(fx - 1, 52, fx + 6, 56, cw[3])
        c.hline(fx - 1, fx + 6, 52, wh[6])
        c.hline(fx - 1, fx + 6, 54, ch[6])
        # Fluted shaft
        c.rect(fx, 22, fx + 5, 51, wh[5])
        c.vline(fx, 22, 51, wh[6])
        c.vline(fx + 2, 22, 51, cw[3])
        c.vline(fx + 4, 22, 51, cw[3])
        c.vline(fx + 5, 22, 51, cw[2])
        # Gilded capital
        c.rect(fx - 1, 21, fx + 6, 23, ch[6])
        c.hline(fx - 1, fx + 6, 21, yl[5])

    # Lush emerald climbing vines & trailing garlands across roof & columns
    vine_blobs = [
        (12, 12, 5, 3), (20, 10, 6, 3), (30, 11, 7, 3), (42, 10, 6, 3), (51, 12, 5, 3),
        (16, 18, 5, 3), (27, 19, 6, 2), (38, 18, 6, 3), (48, 19, 4, 2),
    ]
    for vx, vy, rx, ry in vine_blobs:
        c.ellipse(float(vx), float(vy), float(rx), float(ry), fl[3])
        c.ellipse(float(vx - 1), float(vy - 1), float(max(2, rx - 1)), float(max(1, ry - 1)), fl[5])
    # Climbing vine spirals wrapping front columns
    for cy_v in range(25, 49, 4):
        c.rect(7, cy_v, 10, cy_v + 2, fl[4])
        c.px(8, cy_v, gn[5])
        c.rect(52, cy_v + 1, 55, cy_v + 3, fl[3])
        c.px(53, cy_v + 1, fl[5])
    # Hanging emerald vine tendrils under front beam
    for hx in (15, 22, 31, 41, 47):
        hlen = 4 + (hx % 3)
        c.vline(hx, 21, 21 + hlen, fl[4])
        c.px(hx, 21 + hlen, fl[6])

    # Clusters of blooming pastel pink & cream sky-roses
    roses = [
        (11, 12, pk[4], pk[5]), (17, 17, pk[3], pk[5]), (23, 10, pk[4], wh[6]),
        (29, 18, pk[4], pk[5]), (34, 11, pk[3], pk[5]), (41, 17, pk[4], wh[6]),
        (46, 10, pk[4], pk[5]), (52, 14, pk[3], pk[5]),
        (8, 30, pk[4], pk[5]), (9, 40, pk[3], pk[5]),
        (53, 28, pk[4], pk[5]), (54, 38, pk[3], wh[6]),
    ]
    for rx, ry, mc, hc in roses:
        draw_rose_cluster(c, rx, ry, mc, hc, fl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(31.5, 60.2, 26.0, 2.5, st[1])

    # Post-outline floral & gold highlights
    for rx, ry, _, _ in roses[::2]:
        c.px(rx, ry - 1, wh[6])
    c.px(31, 50, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. si-w04-grd-tea (3x2 = 48x32, Class B)
# Delicate white-and-gold garden table set with fine azure porcelain tea service and pastries.
# ---------------------------------------------------------------------------
def make_grd_tea() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    st = R["stone"]

    # Delicate curved white-and-gold filigree cabriole legs (y=17..28)
    # Rear legs
    c.vline(17, 18, 25, cw[2])
    c.vline(30, 18, 25, cw[2])
    # Front cabriole legs + golden stretcher hoop
    c.line(14, 18, 11, 28, wh[5])
    c.line(15, 18, 12, 28, cw[3])
    c.line(33, 18, 36, 28, wh[4])
    c.line(32, 18, 35, 28, cw[2])
    c.ellipse_ring(23.5, 23.5, 9.0, 2.0, ch[5], steps=64)
    c.px(11, 28, ch[6])
    c.px(36, 28, ch[6])

    # 3/4 Oval white-marble tabletop with gilded scalloped rim (cx=23.5, cy=13.5, rx=18.5, ry=6.0)
    c.ellipse(23.5, 14.8, 18.5, 5.8, ch[5])
    c.ellipse(23.5, 14.0, 18.5, 5.8, cw[3])
    c.ellipse(23.5, 13.0, 18.0, 5.5, wh[5])
    c.ellipse(22.5, 12.5, 15.5, 4.5, wh[6])
    # Embroidered powder-blue silk runner across center of table
    c.chamfer_rect(11, 11, 36, 15, 2, bl[5])
    c.frame(12, 11, 35, 15, ch[6])

    # LEFT: Fine azure-and-gold porcelain teapot (x=12..19, y=6..13)
    c.ellipse(15.5, 10.5, 3.2, 2.6, bl[3])
    c.ellipse(15.0, 10.0, 2.4, 2.0, bl[4])
    c.hline(14, 17, 8, ch[6])
    c.px(15, 7, yl[5])  # golden finial
    c.line(12, 9, 10, 8, bl[4])  # spout
    c.vline(19, 9, 11, ch[6])  # handle

    # FRONT-CENTER: Two delicate azure porcelain teacups on white saucers
    for cx_cup, cy_cup in ((21, 13), (26, 14)):
        c.hline(cx_cup - 1, cx_cup + 2, cy_cup + 1, wh[6])
        c.rect(cx_cup, cy_cup - 1, cx_cup + 1, cy_cup, bl[4])
        c.px(cx_cup, cy_cup - 1, tl[5])

    # RIGHT: Two-tier gilded pastry stand with pink macarons & golden tarts (x=30..37, y=5..13)
    c.vline(33, 5, 13, ch[6])
    c.px(33, 4, yl[5])
    # Lower plate (y=11)
    c.hline(29, 37, 11, wh[6])
    c.hline(30, 36, 12, ch[5])
    c.px(30, 10, pk[4]); c.px(31, 10, pk[5])
    c.px(35, 10, og[4]); c.px(36, 10, yl[5])
    # Upper plate (y=7)
    c.hline(30, 36, 7, wh[6])
    c.px(31, 6, pk[5])
    c.px(35, 6, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 29.0, 17.5, 2.0, st[1])

    # Post-outline porcelain gleam
    c.px(14, 9, wh[6])
    c.px(31, 10, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. si-w04-grd-bnc (3x2 = 48x32, Class B)
# Curved classical white-marble garden bench framed by blooming sky-blue flower pots.
# ---------------------------------------------------------------------------
def make_grd_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    st = R["stone"]

    # CENTRAL CURVED CLASSICAL WHITE-MARBLE BENCH (x=11..36, y=6..27)
    # Carved lion-paw marble bench supports
    for lx in (13, 31):
        c.rect(lx, 19, lx + 3, 27, cw[3])
        c.vline(lx, 19, 27, wh[5])
        c.hline(lx - 1, lx + 4, 27, wh[6])
        c.px(lx + 1, 26, ch[6])

    # Curved backrest & scroll armrests (y=6..16)
    c.chamfer_rect(12, 6, 35, 16, 2, cw[3])
    c.chamfer_rect(13, 7, 34, 15, 2, wh[5])
    c.hline(15, 32, 6, wh[6])
    # Gilded winged rosette emblem in center of backrest
    c.rect(22, 9, 25, 12, ch[6])
    c.hline(19, 28, 10, ch[6])
    c.rect(23, 10, 24, 11, tl[5])
    # Scroll armrests on left & right ends
    for ax in (11, 34):
        c.rect(ax, 12, ax + 2, 18, wh[5])
        c.vline(ax, 12, 18, wh[6])
        c.px(ax + 1, 13, ch[6])

    # 3/4 Marble seat slab & plush sky-blue velvet cushion (x=12..35, y=15..20)
    c.rect(12, 16, 35, 20, wh[5])
    c.hline(12, 35, 19, cw[3])
    c.hline(12, 35, 20, cw[2])
    c.chamfer_rect(14, 15, 33, 18, 1, bl[4])
    c.hline(15, 32, 15, bl[5])
    c.hline(14, 33, 18, ch[6])

    # FLANKING SKY-BLUE FLOWER URNS (left x=2..9, right x=38..45, y=10..28)
    for ux in (2, 38):
        # Marble urn pedestal & bowl
        c.rect(ux + 2, 25, ux + 5, 28, cw[3])
        c.hline(ux + 1, ux + 6, 28, wh[5])
        c.chamfer_rect(ux + 1, 19, ux + 6, 25, 1, wh[5])
        c.vline(ux + 1, 19, 24, wh[6])
        c.vline(ux + 6, 19, 24, cw[2])
        c.hline(ux, ux + 7, 18, ch[6])
        # Lush emerald leaves & blooming sky-blue hydrangea clusters (y=11..18)
        c.ellipse(ux + 3.5, 15.5, 3.8, 3.2, fl[3])
        c.ellipse(ux + 3.0, 14.5, 3.4, 2.8, fl[5])
        for bx, by, bc in ((ux + 2, 13, bl[5]), (ux + 5, 14, bl[4]), (ux + 3, 15, tl[5]), (ux + 1, 15, bl[4])):
            c.rect(bx, by, bx + 1, by + 1, bc)

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 29.0, 21.0, 1.8, st[1])

    # Post-outline blossom & gold highlights
    for hx, hy in ((4, 13), (40, 13), (23, 10)):
        c.px(hx, hy, wh[6])
    c.px(22, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w04-grd-bon (2x2 = 32x32, Class B)
# Miniature wind-swept flowering sky-tree cultivated in a gilded azure ceramic bowl.
# ---------------------------------------------------------------------------
def make_grd_bon() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    pk = R["pink"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["stone"]

    # Carved low white-marble stand (x=7..24, y=24..29)
    c.chamfer_rect(7, 24, 24, 28, 1, cw[3])
    c.hline(8, 23, 24, wh[6])
    c.rect(8, 28, 10, 29, cw[2])
    c.rect(21, 28, 23, 29, cw[2])

    # Gilded azure ceramic bonsai bowl (x=6..25, y=18..24)
    c.ellipse(15.5, 21.5, 9.2, 2.8, bl[2])
    c.ellipse(15.5, 20.5, 9.5, 2.8, bl[4])
    c.ellipse(15.5, 19.5, 9.2, 2.2, ch[6])
    # Mossy garden soil bed inside bowl
    c.ellipse(15.5, 19.5, 7.6, 1.6, fl[3])
    c.hline(11, 19, 19, fl[5])

    # Wind-swept S-curved pale cedar bonsai trunk & branches (y=8..20)
    # Trunk base sweeping left then gracefully right
    c.line(15, 19, 12, 15, cd[4])
    c.line(16, 19, 13, 15, wd[3])
    c.line(12, 15, 18, 10, cd[5])
    c.line(13, 15, 19, 10, cd[3])
    # Secondary left branch
    c.line(13, 14, 8, 12, cd[4])
    # Right windswept branch
    c.line(17, 11, 23, 12, cd[4])

    # Three layered cloud-like foliage & blossom pads
    pads = [
        (8.5, 11.5, 4.5, 2.4),   # lower-left pad
        (22.5, 11.5, 5.0, 2.4),  # sweeping right pad
        (15.5, 6.8, 6.8, 3.2),   # upper crown pad
    ]
    for px_c, py_c, rx, ry in pads:
        c.ellipse(px_c, py_c + 0.6, rx, ry, fl[3])
        c.ellipse(px_c - 0.5, py_c, rx - 0.6, ry - 0.4, fl[5])
        c.ellipse(px_c - 1.0, py_c - 0.5, max(2.0, rx - 2.0), max(1.2, ry - 1.0), fl[6])

    # Pastel pink & luminous sky-cyan blossoms dotting the bonsai crown
    for bx, by, col in (
        (12, 5, pk[5]), (15, 4, wh[6]), (18, 6, pk[4]), (14, 7, tl[5]),
        (7, 10, pk[5]), (9, 11, tl[5]),
        (21, 10, pk[5]), (24, 11, tl[5]), (22, 12, pk[4]),
    ):
        c.px(bx, by, col)
        c.px(bx + 1, by, pk[4] if col == wh[6] else col)

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 29.5, 10.5, 1.6, st[1])

    # Post-outline highlights on bowl rim & blossoms
    c.px(9, 20, bl[5])
    c.px(10, 19, yl[5])
    c.px(15, 5, wh[6])
    c.px(21, 10, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w04-grd-urn (2x3 = 32x48, Class A)
# Sculpted white-marble swan planter overflowing with pastel pink and cyan blossoms.
# ---------------------------------------------------------------------------
def make_grd_urn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    fl = R["foliage"]
    gn = R["green"]
    pk = R["pink"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["stone"]

    # Octagonal stepped white-marble & gold pedestal plinth (x=7..24, y=33..44)
    c.chamfer_rect(6, 41, 25, 44, 2, cw[2])
    c.hline(7, 24, 41, wh[5])
    c.rect(9, 34, 22, 40, cw[3])
    c.rect(10, 34, 19, 40, wh[5])
    c.vline(10, 34, 40, wh[6])
    c.hline(8, 23, 33, ch[6])
    c.hline(8, 23, 40, ch[5])

    # Sculpted white-marble swan urn bowl & unfurled feather wings (x=4..27, y=18..33)
    c.ellipse(16.0, 26.5, 9.5, 6.2, wh[5])
    c.ellipse(14.5, 25.5, 7.5, 5.0, wh[6])
    # Right shadow on bowl
    for y in range(22, 32):
        for x in range(21, 26):
            if c.get_alpha(x, y) == 255:
                c.px(x, y, cw[3])
    # Layered sculpted swan wing feathers sweeping up on right & back (x=14..27, y=19..29)
    for wy, wx1 in ((21, 27), (24, 26), (27, 24)):
        c.hline(14, wx1, wy, wh[6])
        c.hline(15, wx1 - 1, wy + 1, cw[3])

    # Graceful S-curved sculpted white-marble swan neck & golden beak on front-left (x=4..11, y=13..26)
    c.line(9, 25, 5, 19, wh[6])
    c.line(10, 25, 6, 19, wh[5])
    c.line(5, 19, 7, 13, wh[6])
    c.line(6, 19, 8, 13, cw[3])
    # Swan head & golden beak arching forward
    c.rect(6, 12, 9, 14, wh[6])
    c.px(5, 14, ch[6])
    c.px(4, 15, yl[5])
    c.px(7, 11, ch[6])  # tiny golden swan crown

    # Overflowing emerald foliage & trailing ivy tendrils (x=6..26, y=5..21)
    c.ellipse(16.5, 14.0, 9.5, 6.5, fl[3])
    c.ellipse(15.5, 12.5, 8.2, 5.5, fl[5])
    c.ellipse(14.5, 10.5, 6.5, 4.0, gn[4])
    # Trailing ivy vines cascading over rim
    c.vline(13, 19, 25, fl[4])
    c.vline(19, 20, 27, fl[3])
    c.px(13, 25, fl[6])

    # Pastel pink sky-roses & luminous cyan blossoms overflowing the swan planter
    blooms = [
        (12, 9, pk[4], pk[5]), (17, 8, tl[4], tl[5]), (21, 11, pk[4], wh[6]),
        (10, 14, tl[4], gl[6]), (15, 13, pk[3], pk[5]), (20, 15, tl[4], tl[5]),
        (24, 15, pk[4], pk[5]), (13, 17, pk[4], wh[6]), (18, 18, gl[5], wh[6]),
    ]
    for bx, by, mc, hc in blooms:
        draw_rose_cluster(c, bx, by, mc, hc, fl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 45.0, 11.0, 1.8, st[1])

    # Post-outline floral & marble sparkles
    c.px(12, 8, wh[6])
    c.px(17, 7, wh[6])
    c.px(20, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. si-w04-grd-lnt (1x3 = 16x48, Class A)
# Delicate gilded-brass garden lamp post topped with a frosted crystal blossom globe.
# ---------------------------------------------------------------------------
def make_grd_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]
    pk = R["pink"]
    st = R["stone"]

    # Fluted white-marble & gilded pedestal base (x=4..11, y=35..44)
    c.rect(4, 42, 11, 44, cw[3])
    c.hline(4, 11, 42, wh[6])
    c.rect(5, 36, 10, 41, wh[5])
    c.vline(5, 36, 41, wh[6])
    c.vline(10, 36, 41, cw[2])
    c.hline(5, 10, 35, ch[6])
    c.hline(4, 11, 41, ch[5])
    # Tiny garden rose tuft at base corner
    c.px(4, 43, fl[4])
    c.px(3, 43, pk[4])

    # Slender gilded-brass lamp post with decorative collars (x=7..8, y=15..34)
    c.vline(7, 15, 34, ch[6])
    c.vline(8, 15, 34, ch[4])
    for cy_ring in (21, 28):
        c.hline(6, 9, cy_ring, yl[5])
        c.hline(6, 9, cy_ring + 1, ch[5])

    # Outward-curving brass blossom calyx cradling the crystal globe (x=4..11, y=13..16)
    c.hline(5, 10, 15, ch[6])
    c.px(4, 13, yl[5]); c.px(5, 14, ch[6])
    c.px(11, 13, ch[5]); c.px(10, 14, ch[4])

    # Frosted crystal blossom globe (x=3..12, y=4..13)
    c.ellipse(7.5, 9.0, 4.6, 4.6, gl[5])
    c.ellipse(7.5, 9.0, 3.4, 3.4, tl[5])
    c.ellipse(7.5, 9.0, 2.0, 2.0, wh[6])
    # Gilded crown cap & spire finial (y=2..4)
    c.hline(6, 9, 4, ch[6])
    c.vline(7, 2, 3, yl[5])
    c.px(8, 3, ch[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(7.5, 45.2, 5.2, 1.5, st[1])

    # Post-outline luminous warm-cyan lantern core & petal shine
    c.px(7, 9, yl[5])
    c.px(8, 9, wh[6])
    c.px(5, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w04-grd-tre (3x3 = 48x48, Class A)
# White-painted filigree iron garden trellis bursting with sky-blue and cream roses.
# ---------------------------------------------------------------------------
def make_grd_tre() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    fl = R["foliage"]
    gn = R["green"]
    bl = R["blue"]
    gl = R["glass"]
    st = R["stone"]

    # Twin white-marble planter boxes anchoring left & right arch legs (y=34..44)
    for px0 in (5, 32):
        c.chamfer_rect(px0, 35, px0 + 10, 44, 1, cw[3])
        c.rect(px0 + 1, 35, px0 + 8, 43, wh[5])
        c.vline(px0 + 1, 35, 43, wh[6])
        c.hline(px0, px0 + 10, 34, ch[6])
        c.hline(px0, px0 + 10, 44, cw[2])

    # 3/4 Double-plane white filigree iron arch (rear arch + front arch)
    # Rear arch posts (x=12 and x=35, y=15..34)
    c.vline(12, 15, 34, cw[3])
    c.vline(35, 15, 34, cw[3])
    # Front arch posts (x=8 and x=39, y=16..34)
    c.vline(8, 16, 34, wh[6])
    c.vline(9, 16, 34, cw[4])
    c.vline(38, 16, 34, wh[5])
    c.vline(39, 16, 34, cw[3])
    # Filigree diamond lattice rungs between front & rear posts on left and right sides
    for ly in range(18, 33, 4):
        c.line(9, ly, 12, ly - 2, wh[5])
        c.line(9, ly, 12, ly + 2, cw[3])
        c.line(35, ly - 2, 38, ly, wh[5])
        c.line(35, ly + 2, 38, ly, cw[3])

    # Upper semi-circular filigree arch Vault (cx=23.5, cy=16.5)
    for ang_i in range(0, 91):
        ang = math.pi * ang_i / 90.0
        # Rear arch ring
        rx_r = int(round(23.5 - 11.5 * math.cos(ang)))
        ry_r = int(round(16.0 - 10.0 * math.sin(ang)))
        c.px(rx_r, ry_r, cw[3])
        # Front outer & inner arch rings
        fx1 = int(round(23.5 - 15.5 * math.cos(ang)))
        fy1 = int(round(16.5 - 12.0 * math.sin(ang)))
        fx2 = int(round(23.5 - 13.0 * math.cos(ang)))
        fy2 = int(round(16.5 - 9.8 * math.sin(ang)))
        c.px(fx1, fy1, wh[6])
        c.px(fx2, fy2, wh[5])
        if ang_i % 10 == 0:
            c.line(fx1, fy1, rx_r, ry_r, cw[4])

    # Golden celestial fleur finial crowning the arch apex (x=22..25, y=2..4)
    c.vline(23, 2, 4, yl[5])
    c.vline(24, 2, 4, ch[6])
    c.hline(22, 25, 3, ch[6])

    # Bursting climbing emerald rose foliage up both sides and across the arch crown
    foliage_clusters = [
        (9, 31, 4, 3), (10, 25, 4, 3), (10, 19, 4, 4), (13, 12, 5, 4),
        (19, 7, 5, 3), (28, 7, 5, 3), (34, 12, 5, 4),
        (37, 19, 4, 4), (37, 26, 4, 3), (38, 32, 4, 3),
    ]
    for fx, fy, rx, ry in foliage_clusters:
        c.ellipse(float(fx), float(fy), float(rx), float(ry), fl[3])
        c.ellipse(float(fx - 0.6), float(fy - 0.6), float(max(2, rx - 1)), float(max(2, ry - 1)), fl[5])

    # Sky-blue & warm cream-white blooming roses all over the trellis
    roses = [
        (8, 31, bl[4], bl[5]), (10, 26, cr[5], wh[6]), (9, 20, bl[4], gl[6]),
        (12, 14, bl[3], bl[5]), (15, 10, cr[5], yl[5]), (20, 7, bl[4], gl[6]),
        (26, 6, cr[5], wh[6]), (31, 9, bl[4], bl[5]), (35, 13, cr[5], yl[5]),
        (38, 19, bl[4], gl[6]), (37, 25, bl[3], bl[5]), (38, 31, cr[5], wh[6]),
    ]
    for rx, ry, mc, hc in roses:
        draw_rose_cluster(c, rx, ry, mc, hc, gn[4])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(10.0, 45.0, 6.5, 1.5, st[1])
    c.shadow_ellipse(37.0, 45.0, 6.5, 1.5, st[1])

    # Post-outline crisp rose highlights
    for rx, ry in ((20, 6), (26, 5), (9, 19), (38, 18)):
        c.px(rx, ry, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. si-w04-grd-fnt (2x3 = 32x48, Class A)
# Charming white-marble courtyard wall fountain trickling clear turquoise water.
# ---------------------------------------------------------------------------
def make_grd_fnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]
    st = R["stone"]

    # Tall arched white-marble wall stele / backplate (x=6..25, y=4..32)
    c.chamfer_rect(6, 5, 25, 32, 4, cw[3])
    c.chamfer_rect(7, 5, 24, 31, 4, wh[5])
    c.hline(10, 21, 4, wh[6])
    c.vline(7, 8, 30, wh[6])
    # Gilded arch moulding & recessed azure mosaic niche (x=9..22, y=8..28)
    c.chamfer_rect(9, 8, 22, 28, 3, ch[5])
    c.chamfer_rect(10, 9, 21, 27, 2, bl[2])
    c.chamfer_rect(11, 10, 20, 26, 2, bl[3])

    # Sculpted white-marble winged cherub / angel relief holding golden spout (x=11..20, y=11..22)
    # Golden wings behind cherub shoulders
    c.line(11, 13, 13, 15, ch[6])
    c.line(20, 13, 18, 15, ch[6])
    c.px(11, 12, yl[5])
    c.px(20, 12, yl[5])
    # Cherub head & draped marble torso
    c.rect(14, 11, 17, 14, wh[6])
    c.px(17, 13, cw[4])
    c.rect(13, 15, 18, 20, wh[5])
    c.vline(13, 15, 19, wh[6])
    # Golden shell pitcher spout at y=20..22
    c.rect(14, 20, 17, 22, ch[6])
    c.hline(14, 17, 20, yl[5])

    # Lower 3/4 semi-circular white-marble courtyard basin (x=4..27, y=29..44)
    c.ellipse(15.5, 41.0, 10.5, 3.2, cw[2])
    c.rect(5, 33, 26, 41, cw[3])
    c.rect(6, 33, 22, 41, wh[5])
    c.vline(6, 33, 40, wh[6])
    # Fluted carving & gilded trim on front of basin
    for fx in (9, 13, 18, 22):
        c.vline(fx, 36, 40, cw[3])
    c.hline(6, 25, 35, ch[5])

    # 3/4 Elliptical marble basin rim & shimmering turquoise water pool (cx=15.5, cy=32.0)
    c.ellipse(15.5, 32.0, 11.2, 3.8, wh[6])
    c.ellipse(15.5, 32.0, 9.2, 2.6, tl[3])
    c.ellipse(15.5, 32.0, 7.2, 1.9, tl[4])

    # Trickling turquoise-cyan water stream from golden spout into pool (x=15..16, y=22..32)
    c.vline(15, 22, 32, tl[5])
    c.vline(16, 22, 32, gl[5])

    # Tiny emerald ivy accents on upper corners of marble stele
    c.rect(6, 9, 8, 12, fl[4]); c.px(7, 9, fl[6])
    c.rect(23, 25, 25, 28, fl[3]); c.px(24, 25, fl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 45.0, 11.5, 1.8, st[1])

    # Post-outline water sparkles & concentric splash ripples
    c.px(15, 24, wh[6])
    c.px(15, 28, wh[6])
    c.hline(13, 18, 32, wh[6])
    c.px(11, 32, tl[5])
    c.px(20, 32, tl[5])
    return c


# ---------------------------------------------------------------------------
# 9. si-w04-grd-chs (2x2 = 32x32, Class B)
# Carved white-and-navy checkered marble garden chess table with tiny gold pieces.
# ---------------------------------------------------------------------------
def make_grd_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    nv = R["navy"]
    tl = R["teal"]
    st = R["stone"]

    # Fluted classical white-marble central pedestal & octagonal foot (y=17..28)
    c.chamfer_rect(9, 25, 22, 28, 2, cw[3])
    c.hline(10, 21, 25, wh[6])
    c.rect(12, 18, 19, 24, wh[5])
    c.vline(12, 18, 24, wh[6])
    c.vline(15, 18, 24, cw[3])
    c.vline(18, 18, 24, cw[2])
    c.hline(11, 20, 18, ch[6])
    c.hline(11, 20, 24, ch[5])

    # Carved octagonal 3/4 white-marble chess tabletop (x=4..27, y=6..17)
    c.chamfer_rect(4, 8, 27, 17, 3, cw[3])
    c.chamfer_rect(4, 6, 27, 15, 3, wh[5])
    c.hline(7, 24, 6, wh[6])
    c.hline(6, 25, 16, ch[6])

    # Inlaid gold-bordered white-and-navy checkered chessboard (x=8..23, y=8..14)
    c.frame(8, 7, 23, 14, ch[5])
    for row_i in range(3):
        for col_i in range(7):
            sx = 9 + col_i * 2
            sy = 8 + row_i * 2
            sq_col = wh[6] if (row_i + col_i) % 2 == 0 else nv[1]
            c.rect(sx, sy, sx + 1, sy + 1, sq_col)

    # Tiny gleaming gold & silver-cyan chess pieces mid-match
    # Gold side (left/back)
    for gx, gy in ((10, 7), (13, 8), (11, 10), (15, 9)):
        c.px(gx, gy, yl[5])
        c.px(gx, gy + 1, ch[6])
    # Silver-cyan side (right/front)
    for sx, sy in ((18, 9), (21, 8), (19, 11), (16, 12)):
        c.px(sx, sy, wh[6])
        c.px(sx, sy + 1, tl[4])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 29.2, 9.5, 1.6, st[1])

    c.px(13, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. si-w04-grd-swg (3x3 = 48x48, Class A)
# Cushioned white-wood garden swing bench shaded by a fringed powder-blue canopy.
# ---------------------------------------------------------------------------
def make_grd_swg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    gl = R["glass"]
    pk = R["pink"]
    st = R["stone"]

    # Rear legs of white-wood A-frame stand (drawn first so swing sits in front/inside)
    c.line(10, 15, 14, 42, cw[3])
    c.line(11, 15, 15, 42, cw[2])
    c.line(37, 15, 33, 42, cw[3])
    c.line(36, 15, 32, 42, cw[2])
    # Rear top crossbar
    c.hline(10, 37, 16, cw[3])

    # Gleaming brass suspension chains hanging from frame (x=13 and x=34, y=15..29)
    for cx_ch in (13, 34):
        for cy_ch in range(15, 29):
            c.px(cx_ch, cy_ch, ch[6] if cy_ch % 2 == 0 else yl[4])

    # Suspended white-wood swing bench with powder-blue cushions (x=12..35, y=22..36)
    # White slatted backrest & side armrests
    c.rect(13, 22, 34, 31, wh[5])
    c.hline(13, 34, 22, wh[6])
    # Plush powder-blue backrest & seat cushions
    c.rect(15, 24, 32, 29, bl[4])
    c.hline(15, 32, 24, bl[5])
    c.vline(23, 24, 29, bl[3])  # cushion seam
    # Pastel pink & cream throw pillows tucked in corners
    c.rect(15, 26, 18, 29, pk[4]); c.px(16, 26, pk[5])
    c.rect(29, 26, 32, 29, cr[6]); c.px(30, 27, ch[6])
    # 3/4 Seat cushion & white-wood front apron (y=30..35)
    c.rect(13, 30, 34, 33, bl[5])
    c.hline(13, 34, 33, bl[3])
    c.rect(12, 34, 35, 35, wh[5])
    c.hline(12, 35, 35, cw[3])
    # Sculpted white armrests on ends of swing
    c.rect(12, 27, 14, 34, wh[6])
    c.rect(33, 27, 35, 34, wh[5])

    # Front legs of white-wood A-frame stand (straddling forward to y=44)
    c.line(9, 15, 5, 44, wh[6])
    c.line(10, 15, 6, 44, wh[5])
    c.line(11, 15, 7, 44, cw[3])
    c.line(38, 15, 42, 44, wh[5])
    c.line(37, 15, 41, 44, cw[3])
    # Brass foot shoes
    c.rect(5, 43, 7, 44, ch[6])
    c.rect(40, 43, 42, 44, ch[5])

    # Pitched 3/4 powder-blue & crisp-white striped canopy roof (x=4..43, y=4..16)
    for y in range(5, 14):
        inset = (13 - y) // 2
        for x in range(4 + inset, 44 - inset):
            stripe = ((x - 4) // 4) % 2 == 0
            if y < 7:
                col = wh[6] if stripe else bl[5]
            else:
                col = wh[5] if stripe else (gl[5] if x < 24 else bl[4])
            c.px(x, y, col)
    # Canopy ridge beam & gilded end finials
    c.hline(9, 38, 4, wh[6])
    c.rect(8, 3, 9, 5, ch[6]); c.px(8, 3, yl[5])
    c.rect(38, 3, 39, 5, ch[6]); c.px(38, 3, yl[5])
    # Scalloped powder-blue valance & golden tassel fringe along front eave (y=14..16)
    c.hline(4, 43, 14, bl[3])
    for sx in range(4, 43):
        if (sx % 4) in (0, 1, 2):
            c.px(sx, 15, bl[4] if ((sx - 4) // 4) % 2 == 1 else wh[5])
        else:
            c.px(sx, 15, ch[6])
            c.px(sx, 16, yl[5])

    c.outline_silhouette(ink[0])
    # Shadow underneath the suspended swing and A-frame feet
    c.shadow_ellipse(23.5, 43.5, 17.5, 2.2, st[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w04-grd-prg", 4, 4, "A", make_grd_prg),
    ("si-w04-grd-tea", 3, 2, "B", make_grd_tea),
    ("si-w04-grd-bnc", 3, 2, "B", make_grd_bnc),
    ("si-w04-grd-bon", 2, 2, "B", make_grd_bon),
    ("si-w04-grd-urn", 2, 3, "A", make_grd_urn),
    ("si-w04-grd-lnt", 1, 3, "A", make_grd_lnt),
    ("si-w04-grd-tre", 3, 3, "A", make_grd_tre),
    ("si-w04-grd-fnt", 2, 3, "A", make_grd_fnt),
    ("si-w04-grd-chs", 2, 2, "B", make_grd_chs),
    ("si-w04-grd-swg", 3, 3, "A", make_grd_swg),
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
    cell_w, cell_h = 336, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI04 Sky Citadel Alchemy - Batch si04_b02 Noble Marble Sky Garden (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(68, 90, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 84, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 84, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(108, 136, 170, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 184, 212, 255))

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

    verify_against_catalog("si04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
