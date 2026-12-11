#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b08.

Slug: de02_sultan_palace_courtyard / Batch: de02_b08
Title: 사암 조각 기둥·말굽 아치·모자이크 벽면·창문 격자 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respecting hang=True wall mounts & decal=True steps)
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
# 1. de-w02-arc-win (3x3 = 48x48, Class A, hang=True)
# Ornate carved cedar mashrabiya lattice window panel backed by warm glowing amber light.
# ---------------------------------------------------------------------------
def make_arc_win() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    nv = R["navy"]
    wh = R["white"]

    # Projecting Carved Cedar & Sandstone Window Surround (hang=True wall piece)
    # 3px 3/4 Top Hood Cornice
    c.rect(5, 3, 42, 6, cr[5])
    c.hline(5, 42, 3, cr[6])
    c.hline(5, 42, 6, yl[3])
    # Sandstone outer arch frame & turquoise mosaic spandrels
    c.rect(6, 7, 41, 41, cr[4])
    c.vline(6, 7, 41, cr[5])
    c.vline(41, 7, 41, cr[2])
    c.rect(8, 8, 39, 19, nv[2])
    # Spandrel corner turquoise arabesques
    for sx, sy in ((9, 9), (36, 9)):
        c.rect(sx, sy, sx + 2, sy + 2, tl[4])
        c.px(sx + 1, sy + 1, yl[4])

    # Pointed Moorish Horseshoe Arch Opening filled with Warm Glowing Amber Backlight
    c.ellipse(23.5, 19.0, 13.5, 10.5, og[3])
    c.poly([(17, 11), (23.5, 8), (30, 11)], og[3])
    c.rect(10, 19, 37, 40, og[3])
    # Inner radiant lantern glow gradient (brightest warm gold in center)
    c.ellipse(23.5, 24.0, 10.5, 11.0, yl[4])
    c.ellipse(23.5, 24.0, 6.5, 7.0, yl[5])

    # Carved Cedar Mashrabiya Geometric Lattice Screen over the glowing window!
    # Outer cedar window frame & central mullion
    c.frame(10, 19, 37, 40, cd[2])
    c.vline(23, 9, 40, cd[2])
    c.vline(24, 9, 40, cd[3])
    c.hline(10, 37, 20, cd[2])
    c.hline(10, 37, 30, cd[2])
    # Diagonal & star mashrabiya turned-wood lattice grid
    for d in range(-18, 28, 5):
        for y in range(10, 40):
            x1 = 12 + y - 10 + d
            x2 = 35 - (y - 10) - d
            for x in (x1, x2):
                if 11 <= x <= 36:
                    # Only draw inside the arched window opening
                    in_lower = y >= 19
                    dx = (x - 23.5) / 13.0
                    dy = (y - 19.0) / 10.0
                    if in_lower or (dx * dx + dy * dy <= 0.95):
                        c.px(x, y, cd[2] if (x + y) % 2 == 0 else dw[3])

    # 8-pointed carved cedar star medallions at pane centers
    for cx, cy in ((16, 25), (31, 25), (16, 35), (31, 35)):
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, cd[3])
        c.px(cx, cy, yl[5])

    # Projecting 3/4 Carved Cedar Window Sill Ledge & Corbel Brackets (y=41..45)
    c.rect(4, 41, 43, 43, cd[4])
    c.hline(4, 43, 41, cd[5])
    c.hline(4, 43, 43, cd[2])
    c.rect(7, 44, 11, 45, cd[2])
    c.rect(36, 44, 40, 45, cd[2])

    c.outline_silhouette(dw[1])
    # Post-outline glowing inner light core glints
    c.px(21, 24, wh[6])
    c.px(26, 24, wh[6])
    c.px(23, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-arc-til (3x3 = 48x48, Class A, hang=True)
# Glazed geometric turquoise, cobalt, and gold Arabian palace tile mosaic panel.
# ---------------------------------------------------------------------------
def make_arc_til() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]

    # Molded Sandstone Frame around Zellige Wall Panel (hang=True)
    c.rect(3, 3, 44, 44, cr[4])
    c.hline(3, 44, 3, cr[6])
    c.vline(3, 3, 44, cr[5])
    c.hline(3, 44, 44, cr[2])
    c.vline(44, 3, 44, cr[2])

    # Cobalt Lapis Lazuli Glazed Mosaic Field (x=6..41, y=6..41)
    c.frame(5, 5, 42, 42, yl[3])
    c.rect(6, 6, 41, 41, nv[2])
    # Interlocking geometric border chain of turquoise & gold diamonds
    for i in range(7, 41, 4):
        c.rect(i, 7, i + 1, 8, tl[4])
        c.rect(i, 39, i + 1, 40, tl[3])
        c.rect(7, i, 8, i + 1, tl[4])
        c.rect(39, i, 40, i + 1, tl[3])
        c.px(i + 2, 7, yl[4])
        c.px(i + 2, 40, yl[3])
        c.px(7, i + 2, yl[4])
        c.px(40, i + 2, yl[3])

    c.frame(10, 10, 37, 37, wh[5])
    c.rect(11, 11, 36, 36, bl[2])

    # Four Corner Quarter-Rosettes in Turquoise, Cream & Gold
    for cx, cy in ((12, 12), (35, 12), (12, 35), (35, 35)):
        c.ellipse(cx, cy, 4.2, 4.2, yl[3])
        c.ellipse(cx, cy, 2.8, 2.8, tl[4])
        c.px(cx, cy, wh[6])

    # Grand Central 8-Pointed Islamic Girih Star Medallion (cx=23.5, cy=23.5)
    # Outer white strapwork octagon + rotated square = 8-pointed star!
    c.rect(16, 16, 31, 31, wh[5])
    c.poly([(23.5, 13), (34, 23.5), (23.5, 34), (13, 23.5)], wh[5])
    # Inner glazed turquoise & gold layers
    c.rect(17, 17, 30, 30, tl[3])
    c.poly([(23.5, 14.5), (32.5, 23.5), (23.5, 32.5), (14.5, 23.5)], tl[4])
    # Radiating cobalt & gold petal ring
    c.ellipse(23.5, 23.5, 6.2, 6.2, nv[2])
    c.rect(19, 19, 28, 28, yl[3])
    c.poly([(23.5, 17.5), (29.5, 23.5), (23.5, 29.5), (17.5, 23.5)], yl[4])
    # Innermost jewel star rosette
    c.ellipse(23.5, 23.5, 3.5, 3.5, tl[5])
    c.rect(22, 22, 25, 25, og[4])
    c.rect(23, 23, 24, 24, wh[6])

    # Clip corners back to inner border cleanly
    c.frame(10, 10, 37, 37, wh[5])

    c.outline_silhouette(st[1])
    # Specular glaze sparkles on ceramic tiles
    c.px(23, 15, wh[6])
    c.px(15, 23, wh[6])
    c.px(23, 23, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-arc-dor (4x4 = 64x64, Class A)
# Monumental carved cedar horseshoe-arch palace double door studded with gleaming brass bosses.
# ---------------------------------------------------------------------------
def make_arc_dor() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    st = R["stone"]
    br = R["brick"]
    yl = R["yellow"]
    tl = R["teal"]
    nv = R["navy"]
    wh = R["white"]
    ink = R["ink"]

    # Class A 3/4 Sandstone Entablature Roof Top Plane (y=3..9, 7px deep!)
    c.rect(5, 3, 58, 9, cr[4])
    c.hline(5, 58, 3, cr[6])
    c.rect(7, 4, 56, 8, cr[5])
    # Stepped merlon crest accents along front cornice lip
    for mx in range(8, 56, 8):
        c.rect(mx, 2, mx + 4, 4, cr[5])
        c.px(mx + 2, 3, tl[4])
    c.hline(4, 59, 9, wh[6])   # crisp 1px front cornice edge
    c.hline(5, 58, 10, cr[2])  # eave shadow
    c.hline(6, 57, 11, st[1])

    # Main Sandstone Portal Piers & Mosaic Spandrel Alfiz Frame (y=12..57)
    c.rect(6, 12, 57, 57, cr[4])
    c.vline(6, 12, 57, cr[5])
    c.vline(57, 12, 57, cr[2])
    # Turquoise & lapis spandrel panel (alfiz)
    c.rect(10, 14, 53, 33, nv[2])
    c.frame(10, 14, 53, 33, yl[3])
    for sx, sy in ((13, 17), (48, 17)):
        c.chamfer_rect(sx - 1, sy - 1, sx + 3, sy + 3, 1, tl[4])
        c.px(sx + 1, sy + 1, yl[4])

    # Striped Terracotta & Cream Horseshoe-Arch Voussoirs (y=15..36)
    for i in range(18):
        ang0 = math.pi * (-0.12 + 1.24 * i / 18.0)
        ang1 = math.pi * (-0.12 + 1.24 * (i + 1) / 18.0)
        col = br[4] if i % 2 == 0 else cr[6]
        pts = [
            (31.5 + 15.0 * math.cos(ang0), 29.0 - 11.5 * math.sin(ang0)),
            (31.5 + 19.5 * math.cos(ang0), 29.0 - 14.5 * math.sin(ang0)),
            (31.5 + 19.5 * math.cos(ang1), 29.0 - 14.5 * math.sin(ang1)),
            (31.5 + 15.0 * math.cos(ang1), 29.0 - 11.5 * math.sin(ang1)),
        ]
        c.poly(pts, col)

    # Recessed Monumental Carved Cedar Double Doors (x=16..47, y=19..56)
    c.ellipse(31.5, 29.0, 15.0, 11.2, cd[2])
    c.rect(16, 29, 47, 56, cd[2])
    # Deep arch shadow reveal
    c.ellipse(31.5, 29.5, 14.2, 10.4, wd[3])
    c.rect(17, 30, 46, 56, wd[3])
    # Central vertical door meeting stile with gilded astragal bar
    c.vline(31, 19, 56, dw[1])
    c.vline(32, 19, 56, yl[3])

    # Geometric carved panels & rows of gleaming brass dome bosses on both leaves
    for lx0, lx1 in ((19, 29), (34, 44)):
        c.frame(lx0, 31, lx1, 43, cd[1])
        c.frame(lx0, 46, lx1, 54, cd[1])
        # Studded brass bosses grid
        for by in (25, 29, 34, 40, 49, 52):
            for bx in (lx0 + 2, lx0 + 5, lx0 + 8):
                dx = (bx - 31.5) / 13.5
                dy = (by - 29.5) / 10.0
                if by >= 30 or (dx * dx + dy * dy <= 0.85):
                    c.px(bx, by, yl[4])

    # Twin Ornate Brass Star Knockers at y=39..43
    for kx in (27, 36):
        c.rect(kx - 1, 38, kx + 1, 40, yl[4])
        c.ellipse(kx, 41.5, 1.8, 1.8, yl[3])
        c.px(kx, 41, dw[1])

    # Cream-Marble Threshold Step at Base (y=57..60)
    c.rect(4, 57, 59, 58, wh[5])
    c.rect(4, 59, 59, 60, cr[3])
    for tx in range(10, 54, 6):
        c.px(tx, 59, tl[4])

    c.outline_silhouette(dw[1])
    # Post-outline bright brass boss & knocker glints
    for kx in (27, 36):
        c.px(kx, 38, yl[5])
    c.px(21, 34, yl[5])
    c.px(36, 34, yl[5])
    c.shadow_under(6, 61, 61, 62, ink[0])
    c.shadow_under(59, 61, 14, 60, ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-arc-rln (4x2 = 64x32, Class B)
# Carved warm-sandstone pierced star-lattice palace balustrade rail.
# ---------------------------------------------------------------------------
def make_arc_rln() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Pierced Sandstone Geometric Lattice Screen between Newel Posts (x=10..53, y=11..24)
    # Note: Keep actual transparent openings inside lattice cells for authentic pierced stone!
    # Horizontal & vertical primary lattice stone bars
    c.rect(9, 11, 54, 12, cr[3])
    c.rect(9, 23, 54, 24, cr[4])
    for bx in range(10, 55, 11):
        c.rect(bx, 12, bx + 1, 23, cr[4])
    # Diagonal crisscrossed sandstone lattice ribs + central turquoise-inlaid star bosses
    for bay_x in (11, 22, 33, 44):
        c.line(bay_x, 13, bay_x + 8, 22, cr[4])
        c.line(bay_x + 1, 13, bay_x + 8, 21, cr[5])
        c.line(bay_x + 8, 13, bay_x, 22, cr[4])
        c.line(bay_x + 7, 13, bay_x, 21, cr[3])
        # Star medallion at intersection
        mx, my = bay_x + 4, 17
        c.rect(mx - 1, my - 1, mx + 1, my + 1, cr[5])
        c.px(mx, my, tl[4])

    # 5px Deep 3/4 Warm-Sandstone Top Handrail (y=6..10)
    c.rect(9, 6, 54, 10, cr[5])
    c.hline(9, 54, 6, wh[5])
    c.hline(9, 54, 10, cr[6])
    c.hline(9, 54, 11, cr[2])  # under-rail shadow

    # Stepped 3/4 Sandstone Base Curb Plinth (y=24..28)
    c.rect(3, 24, 60, 26, cr[5])
    c.hline(3, 60, 24, wh[5])
    c.rect(3, 27, 60, 28, cr[3])

    # Left & Right Square Sandstone Newel Pillars with 3/4 Caps & Gilded Turquoise Finials
    for nx0 in (3, 53):
        # Finial orb on top (y=2..5)
        c.rect(nx0 + 2, 2, nx0 + 5, 4, tl[4])
        c.px(nx0 + 3, 2, tl[5])
        c.hline(nx0 + 2, nx0 + 5, 5, yl[4])
        # 5px 3/4 Pillar Cap (y=5..9)
        c.rect(nx0, 5, nx0 + 7, 9, cr[5])
        c.hline(nx0, nx0 + 7, 5, wh[6])
        c.hline(nx0, nx0 + 7, 10, cr[2])
        # Pillar front elevation (y=11..27)
        c.rect(nx0, 11, nx0 + 7, 27, cr[4])
        c.vline(nx0, 11, 27, cr[5])
        c.vline(nx0 + 7, 11, 27, cr[2])
        c.rect(nx0 + 2, 14, nx0 + 5, 22, cr[3])
        c.rect(nx0 + 3, 17, nx0 + 4, 19, yl[4])

    c.outline_silhouette(st[1])
    c.px(6, 2, yl[5])
    c.px(56, 2, yl[5])
    c.shadow_under(5, 62, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-arc-nch (2x3 = 32x48, Class A, hang=True)
# Honeycomb-vaulted sandstone wall niche cradling a glowing pierced brass lamp.
# ---------------------------------------------------------------------------
def make_arc_nch() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Outer Carved Sandstone Wall Niche Surround (hang=True, x=4..27, y=3..43)
    c.rect(4, 3, 27, 5, cr[5])
    c.hline(4, 27, 3, cr[6])
    c.rect(5, 6, 26, 39, cr[4])
    c.vline(5, 6, 39, cr[5])
    c.vline(26, 6, 39, cr[2])
    # Cobalt & turquoise tile spandrel corners
    c.rect(7, 7, 24, 17, nv[2])
    c.px(8, 8, tl[4])
    c.px(23, 8, tl[4])
    c.px(9, 9, yl[4])
    c.px(22, 9, yl[4])

    # Recessed Niche Alcove Interior illuminated by warm golden lamp glow
    c.poly([(8, 19), (15.5, 8), (23, 19), (23, 38), (8, 38)], st[1])
    c.ellipse(15.5, 28.0, 6.5, 8.5, og[1])
    c.ellipse(15.5, 28.5, 4.8, 6.2, og[2])

    # Stepped Honeycomb Muqarnas Stalactite Vault Cells inside Upper Arch (y=8..21)
    # Tier 1 apex cell
    c.rect(14, 9, 17, 12, cr[3])
    c.hline(14, 17, 9, cr[5])
    # Tier 2 twin cells
    for mx in (12, 16):
        c.rect(mx, 12, mx + 3, 15, cr[2] if mx > 14 else cr[3])
        c.hline(mx, mx + 3, 12, cr[5])
        c.px(mx + 1, 14, st[1])
    # Tier 3 three muqarnas cells
    for mx in (10, 14, 18):
        c.rect(mx, 15, mx + 3, 18, cr[3])
        c.hline(mx, mx + 3, 15, cr[4])
        c.px(mx + 1, 17, st[1])
    # Tier 4 four outer muqarnas pendants
    for mx in (8, 12, 16, 20):
        c.rect(mx, 18, mx + 3, 20, cr[2])
        c.px(mx + 1, 18, yl[3])

    # Glowing Pierced-Brass Mosque/Palace Lamp resting inside Alcove (y=23..37)
    c.vline(15, 19, 23, yl[3])  # fine suspension chain from muqarnas apex
    c.hline(13, 18, 37, yl[3])  # lamp foot on sill
    c.ellipse(15.5, 31.5, 3.8, 4.5, yl[3])
    c.ellipse(15.5, 31.5, 2.8, 3.4, og[4])
    c.rect(14, 30, 17, 33, yl[4])
    c.hline(13, 18, 26, yl[4])
    c.poly([(14, 26), (15.5, 23), (17, 26)], yl[3])
    c.px(13, 31, tl[4])
    c.px(18, 31, rd[4])

    # Projecting 3/4 Marble Niche Sill Ledge & Corbel Molding (y=38..44)
    c.rect(3, 38, 28, 40, wh[5])
    c.hline(3, 28, 38, wh[6])
    c.rect(4, 41, 27, 42, cr[3])
    for tx in range(7, 25, 4):
        c.px(tx, 41, tl[4])
    c.rect(8, 43, 23, 44, cr[2])

    c.outline_silhouette(st[0])
    # Radiant lamp flame core AFTER outline
    c.px(15, 31, wh[6])
    c.px(16, 31, yl[5])
    c.px(15, 32, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-arc-cur (3x4 = 48x64, Class A, hang=True)
# Flowing draped turquoise silk palace curtains gathered with golden tassel ties.
# ---------------------------------------------------------------------------
def make_arc_cur() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    cd = R["cedar"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]

    # Gilded Cedar Pelmet Cornice Box at Top (hang=True, y=3..10)
    c.rect(3, 3, 44, 6, cd[4])
    c.hline(3, 44, 3, cd[6])
    c.hline(3, 44, 6, yl[4])
    c.rect(4, 7, 43, 9, cd[2])
    # Central golden crescent crest on pelmet
    c.chamfer_rect(19, 2, 28, 5, 1, yl[4])
    c.px(23, 3, tl[4])
    c.px(24, 3, tl[4])

    # Scalloped Crimson & Gold Brocade Upper Valance Swags (y=10..17)
    for sx0, sx1 in ((5, 16), (17, 30), (31, 42)):
        mx = (sx0 + sx1) / 2.0
        c.ellipse(mx, 11.5, (sx1 - sx0) / 2.0, 4.5, rd[3])
        c.ellipse(mx, 11.0, (sx1 - sx0) / 2.0 - 1.2, 3.2, rd[4])
        c.px(int(mx), 16, yl[4])
        c.px(int(mx), 17, yl[3])
    c.hline(4, 43, 9, yl[3])

    # Left Flowing Turquoise Silk Curtain gathered at y=39 (leaves central arch transparent!)
    c.poly([(5, 13), (20, 13), (15, 39), (6, 39)], tl[3])
    c.poly([(5, 39), (15, 39), (18, 59), (5, 59)], tl[3])
    # Vertical sculpted silk pleat folds on left curtain
    for fx, top_col, low_col in ((7, tl[5], tl[4]), (10, tl[2], tl[1]), (13, tl[4], tl[5]), (16, tl[1], tl[2])):
        c.line(fx, 14, min(14, fx), 38, top_col)
        c.line(min(14, fx), 40, fx + 1, 58, low_col)
    # Gold brocade bottom hem on left curtain
    c.hline(5, 18, 58, yl[4])
    c.hline(5, 18, 59, yl[3])

    # Right Flowing Turquoise Silk Curtain gathered at y=39
    c.poly([(27, 13), (42, 13), (41, 39), (32, 39)], tl[3])
    c.poly([(32, 39), (42, 39), (42, 59), (29, 59)], tl[2])
    for fx, top_col, low_col in ((40, tl[4], tl[3]), (37, tl[1], tl[1]), (34, tl[4], tl[4]), (31, tl[2], tl[1])):
        c.line(fx, 14, max(33, fx), 38, top_col)
        c.line(max(33, fx), 40, fx - 1, 58, low_col)
    c.hline(29, 42, 58, yl[4])
    c.hline(29, 42, 59, yl[3])

    # Golden Braided Rope Tie-Backs & Hanging Plump Gold Tassels (y=38..46)
    c.rect(5, 38, 15, 40, yl[4])
    c.hline(5, 15, 40, yl[3])
    c.rect(13, 41, 15, 45, yl[4])
    c.px(14, 46, yl[3])

    c.rect(32, 38, 42, 40, yl[4])
    c.hline(32, 42, 40, yl[3])
    c.rect(32, 41, 34, 45, yl[4])
    c.px(33, 46, yl[3])

    c.outline_silhouette(tl[0], 0, 12, 47, 63)
    c.outline_silhouette(dw[1], 0, 0, 47, 12)
    c.px(14, 39, yl[5])
    c.px(33, 39, yl[5])
    c.px(23, 2, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-arc-col (3x4 = 48x64, Class A)
# Paired slender cream-marble columns joined by striped terracotta-and-white horseshoe arch.
# ---------------------------------------------------------------------------
def make_arc_col() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    br = R["brick"]
    yl = R["yellow"]
    tl = R["teal"]
    nv = R["navy"]
    ink = R["ink"]

    # Class A 3/4 Sandstone Entablature Roof Slab (y=3..8, 6px deep!)
    c.rect(3, 3, 44, 8, cr[5])
    c.hline(3, 44, 3, wh[6])
    c.hline(3, 44, 8, wh[5])
    c.hline(4, 43, 9, cr[2])
    # Glazed turquoise & gold tile frieze below cornice (y=10..12)
    c.rect(4, 10, 43, 12, nv[2])
    for tx in range(6, 42, 4):
        c.rect(tx, 10, tx + 1, 11, tl[4])
        c.px(tx + 2, 11, yl[4])

    # Spandrel masonry & Striped Terracotta-and-Cream Horseshoe Arch (y=13..31)
    # Solid spandrel block first, then carve out open transparent horseshoe arch!
    c.rect(5, 13, 42, 30, cr[4])
    for sx in (8, 38):
        c.rect(sx, 15, sx + 1, 16, tl[4])

    # Radial alternating terracotta & white horseshoe voussoirs around cx=23.5, cy=23.5
    for i in range(16):
        ang0 = math.pi * (-0.15 + 1.30 * i / 16.0)
        ang1 = math.pi * (-0.15 + 1.30 * (i + 1) / 16.0)
        col = br[4] if i % 2 == 0 else wh[6]
        pts = [
            (23.5 + 8.5 * math.cos(ang0), 23.5 - 7.8 * math.sin(ang0)),
            (23.5 + 13.5 * math.cos(ang0), 23.5 - 11.2 * math.sin(ang0)),
            (23.5 + 13.5 * math.cos(ang1), 23.5 - 11.2 * math.sin(ang1)),
            (23.5 + 8.5 * math.cos(ang1), 23.5 - 7.8 * math.sin(ang1)),
        ]
        c.poly(pts, col)

    # Clear open interior of horseshoe arch so courtyard shows right through!
    for y in range(15, 32):
        for x in range(13, 35):
            dx = (x - 23.5) / 8.8
            dy = (y - 23.5) / 7.8
            if dx * dx + dy * dy <= 1.0 or (y >= 24 and 16 <= x <= 31):
                c.px(x, y, None)

    # Paired Slender Cream-Marble Columns with Muqarnas Gilded Capitals & 3/4 Plinths
    for cx0 in (6, 34):
        # Gilded muqarnas capital (y=30..35)
        c.rect(cx0 - 1, 30, cx0 + 8, 31, yl[4])
        c.rect(cx0, 32, cx0 + 7, 34, yl[3])
        c.px(cx0 + 2, 33, tl[4])
        c.px(cx0 + 5, 33, tl[4])
        c.hline(cx0 + 1, cx0 + 6, 35, yl[4])

        # Cylindrical polished cream-marble shaft (y=36..53)
        c.rect(cx0 + 1, 36, cx0 + 6, 53, cr[5])
        c.vline(cx0 + 1, 36, 53, wh[5])
        c.vline(cx0 + 2, 36, 53, wh[6])
        c.vline(cx0 + 6, 36, 53, cr[3])
        c.hline(cx0 + 1, cx0 + 6, 44, yl[3])  # delicate brass shaft ring

        # Stepped 3/4 Marble Plinth Base (y=54..60, 4px top bevel + vertical plinth)
        c.hline(cx0, cx0 + 7, 54, yl[3])
        c.rect(cx0 - 1, 55, cx0 + 8, 57, wh[5])
        c.hline(cx0 - 1, cx0 + 8, 55, wh[6])
        c.rect(cx0 - 1, 58, cx0 + 8, 60, cr[3])
        c.px(cx0 + 3, 59, tl[4])
        c.px(cx0 + 4, 59, tl[4])

    c.outline_silhouette(st[1])
    c.px(8, 30, yl[5])
    c.px(36, 30, yl[5])
    c.shadow_under(6, 17, 61, 62, ink[0])
    c.shadow_under(34, 45, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-arc-str (4x2 = 64x32, Class B, decal=True)
# Broad cream-marble palace steps accented with turquoise mosaic risers.
# ---------------------------------------------------------------------------
def make_arc_str() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]

    # Flush architectural staircase decal (decal=True, full-width 4x2 step transition, no puddle shadow)
    # Three broad cream-marble treads + three turquoise-and-gold mosaic vertical risers:
    steps = [
        (1, 7, 8, 10),    # Step 1 (upper): tread y=1..7, riser y=8..10
        (11, 17, 18, 20), # Step 2 (middle): tread y=11..17, riser y=18..20
        (21, 27, 28, 30), # Step 3 (lower): tread y=21..27, riser y=28..30
    ]
    c.rect(2, 0, 61, 31, cr[2])

    for idx, (ty0, ty1, ry0, ry1) in enumerate(steps):
        # Cream marble tread surface (low-contrast calm marble ashlar)
        c.rect(7, ty0, 56, ty1, cr[5])
        c.hline(7, 56, ty0, cr[4])  # subtle step back-crease
        c.hline(7, 56, ty1, wh[6])  # sunlit front marble nosing lip
        # Ashlar stone joints on tread
        off = 6 if idx % 2 == 1 else 0
        for jx in range(15 + off, 52, 12):
            c.vline(jx, ty0 + 1, ty1 - 1, cr[4])

        # Glazed Turquoise & Gold Mosaic Riser Band (3px high)
        c.rect(7, ry0, 56, ry1, nv[2])
        for mx in range(8, 55, 4):
            c.rect(mx, ry0, mx + 1, ry0 + 1, tl[4])
            c.px(mx + 2, ry0 + 1, yl[4])
            c.px(mx + 3, ry1, tl[3])

    # Left & Right Stepped White-Marble Stringer Curbs (x=2..6, x=57..61)
    for sx0, sx1 in ((2, 6), (57, 61)):
        c.rect(sx0, 1, sx1, 30, cr[4])
        c.rect(sx0 + 1, 1, sx1 - 1, 29, wh[5])
        for sy in (6, 16, 26):
            c.hline(sx0, sx1, sy, wh[6])
            c.hline(sx0, sx1, sy + 1, cr[3])
            c.px(sx0 + 2, sy - 2, yl[4])
            c.px(sx0 + 2, sy - 1, tl[4])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-arc-scn (1x2 = 16x32, Class A, hang=True)
# Pierced brass Moroccan wall sconce glowing warm amber and cyan.
# ---------------------------------------------------------------------------
def make_arc_scn() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    # Gilded Moroccan Wall Backplate & Scrolled Arm Bracket (hang=True, y=3..12)
    c.chamfer_rect(6, 3, 9, 10, 1, yl[3])
    c.vline(7, 4, 9, yl[4])
    c.hline(7, 10, 6, yl[4])
    c.px(8, 11, yl[3])

    # Suspended Hexagonal Pierced-Brass & Stained-Glass Lantern (y=8..27)
    # Top onion finial & pierced brass dome
    c.px(7, 8, yl[4])
    c.px(8, 8, yl[3])
    c.poly([(4, 13), (7.5, 9), (11, 13)], yl[3])
    c.vline(7, 10, 13, yl[4])
    c.hline(3, 12, 13, yl[4])

    # Glowing multi-faceted glass lantern body (y=14..22)
    # Left & right facets in luminous cyan glass; center facet in warm glowing amber
    c.rect(4, 14, 11, 22, yl[3])
    c.rect(4, 15, 5, 21, tl[4])
    c.vline(4, 16, 20, gl[5])
    c.rect(10, 15, 11, 21, tl[3])
    c.vline(10, 16, 20, tl[4])
    # Center glowing amber arched pane
    c.rect(6, 15, 9, 21, og[4])
    c.rect(7, 16, 8, 20, yl[4])
    # Vertical brass mullions separating glass panes
    c.vline(6, 14, 22, yl[3])
    c.vline(9, 14, 22, yl[3])

    # Tapered bottom brass cup & pendant finial drop (y=23..28)
    c.hline(4, 11, 22, yl[4])
    c.poly([(5, 23), (10, 23), (8, 27), (7, 27)], yl[3])
    c.px(7, 28, yl[4])

    c.outline_silhouette(dw[1])
    # Radiant center glow & glass sparkle AFTER outline
    c.px(7, 17, wh[6])
    c.px(8, 18, yl[5])
    c.px(7, 18, yl[5])
    c.px(4, 17, gl[6])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-arc-tap (4x3 = 64x48, Class A, hang=True)
# Woven indigo-and-gold palace wall tapestry depicting moonlit domes and shooting stars.
# ---------------------------------------------------------------------------
def make_arc_tap() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    cd = R["cedar"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]

    # Gilded Cedar Hanging Rod & Turned Brass End-Finials (hang=True, y=3..6)
    c.rect(5, 4, 58, 5, cd[4])
    c.hline(5, 58, 4, yl[3])
    c.rect(2, 3, 4, 6, yl[4])
    c.rect(59, 3, 61, 6, yl[3])
    # Gold hanging fabric loops along rod
    for lx in range(8, 57, 6):
        c.rect(lx, 4, lx + 1, 7, yl[4])

    # Outer Crimson & Gold Woven Brocade Tapestry Border (x=6..57, y=7..41)
    c.rect(6, 7, 57, 41, rd[2])
    c.frame(7, 8, 56, 40, yl[3])
    for bx in range(9, 55, 4):
        c.px(bx, 9, yl[4])
        c.px(bx + 2, 9, tl[4])
        c.px(bx, 39, yl[4])
        c.px(bx + 2, 39, tl[4])
    c.frame(10, 11, 53, 37, yl[4])

    # Woven Midnight-Indigo Arabian Nights Sky Field (x=11..52, y=12..36)
    c.rect(11, 12, 52, 22, nv[1])
    c.rect(11, 23, 52, 30, nv[2])
    c.rect(11, 31, 52, 36, bl[2])

    # Golden Crescent Moon (left sky) & Shooting Star Trail (center-right sky)
    c.ellipse(18.0, 18.0, 3.5, 3.5, yl[4])
    c.ellipse(19.5, 17.5, 2.8, 2.8, nv[1])  # carve crescent hollow
    # Shooting star streaking across midnight sky
    c.line(29, 18, 42, 14, yl[3])
    c.line(35, 16, 43, 14, yl[4])
    c.rect(43, 13, 44, 15, yl[5])
    c.px(45, 14, yl[4])
    # Twinkling woven stars
    for sx, sy in ((25, 15), (32, 21), (48, 18), (14, 24), (49, 24)):
        c.px(sx, sy, yl[4])

    # Woven Moonlit Sultan Palace Onion Domes, Minarets & Desert Dunes (y=23..36)
    # Distant golden sand dunes & oasis palms reflection
    c.poly([(11, 36), (19, 33), (30, 36)], og[2])
    c.poly([(36, 36), (46, 32), (52, 35), (52, 36)], og[3])

    # Central Grand Gilded Palace Onion Dome & Flanking Slender Minarets
    c.rect(24, 30, 38, 36, cr[4])
    c.ellipse(31.0, 28.0, 5.2, 4.0, yl[3])
    c.ellipse(30.5, 27.8, 4.0, 3.2, yl[4])
    c.vline(31, 22, 24, yl[4])
    # Glowing arched palace windows
    for wx in (26, 30, 34):
        c.rect(wx, 32, wx + 1, 35, og[4])
    # Left & Right Turquoise-Domed Minarets
    for mx in (20, 41):
        c.rect(mx, 25, mx + 2, 36, cr[5])
        c.hline(mx - 1, mx + 3, 27, yl[3])
        c.rect(mx, 23, mx + 2, 24, tl[4])
        c.px(mx + 1, 21, yl[4])
        c.px(mx + 1, 22, yl[4])

    # Scalloped Golden Silk Fringe & Tassels along Bottom Hem (y=42..45)
    c.hline(6, 57, 41, yl[4])
    for tx in range(7, 57, 3):
        c.vline(tx, 42, 44, yl[3])
        c.px(tx + 1, 42, rd[3])
        if tx % 6 == 1:
            c.px(tx, 45, yl[4])

    c.outline_silhouette(dw[1])
    # Post-outline moon, star & finial glints
    c.px(16, 17, yl[5])
    c.px(44, 14, wh[6])
    c.px(30, 27, yl[5])
    c.px(3, 4, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-arc-win", 3, 3, "Class A (hang)", make_arc_win),
    ("de-w02-arc-til", 3, 3, "Class A (hang)", make_arc_til),
    ("de-w02-arc-dor", 4, 4, "Class A", make_arc_dor),
    ("de-w02-arc-rln", 4, 2, "Class B", make_arc_rln),
    ("de-w02-arc-nch", 2, 3, "Class A (hang)", make_arc_nch),
    ("de-w02-arc-cur", 3, 4, "Class A (hang)", make_arc_cur),
    ("de-w02-arc-col", 3, 4, "Class A", make_arc_col),
    ("de-w02-arc-str", 4, 2, "Class B (decal)", make_arc_str),
    ("de-w02-arc-scn", 1, 2, "Class A (hang)", make_arc_scn),
    ("de-w02-arc-tap", 4, 3, "Class A (hang)", make_arc_tap),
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
    cell_w, cell_h = 340, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b08 Sandstone Arches, Mashrabiya & Mosaic (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 42, 255),
            outline=(82, 70, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 124, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 54, 255), outline=(124, 108, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 192, 255))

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

    verify_against_catalog("de02_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
