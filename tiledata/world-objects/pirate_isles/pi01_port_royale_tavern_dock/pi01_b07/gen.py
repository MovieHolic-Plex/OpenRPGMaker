#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b07.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b07
Title: 해적선 갑판 기물 돛대·사다리·타륜대·해치·구명정 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects decal=true on pi-w01-shd-cln)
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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
# 1. pi-w01-shd-mst (2x5 = 32x80, formClass C)
# Massive iron-banded pine mainmast base lashed with belaying pins, coiled halyards, and rope shrouds.
# ---------------------------------------------------------------------------
def make_shd_mst() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    rw = R["straw"]
    yl = R["yellow"]

    # Diagonal rope shrouds & ratlines descending from upper mast to left/right sides
    c.line(11, 8, 3, 56, rw[3])
    c.line(12, 12, 6, 56, rw[2])
    c.line(20, 8, 28, 56, rw[3])
    c.line(19, 12, 25, 56, rw[2])
    for ry in range(18, 54, 7):
        t = (ry - 8) / 48.0
        xl0 = int(round(11 - 8 * t))
        xl1 = int(round(12 - 6 * t))
        xr0 = int(round(19 + 6 * t))
        xr1 = int(round(20 + 8 * t))
        c.hline(xl0, xl1, ry, rw[4])
        c.hline(xr0, xr1, ry, rw[4])

    # Deck mast-partners octagonal oak base plinth (y=68..76)
    c.ellipse(15.5, 73, 12, 4.2, dw[2])
    c.ellipse(15.5, 71, 11.5, 3.8, wd[3])
    c.ellipse(15.5, 70, 10.5, 3.2, fw[3])

    # Cylindrical pine mainmast trunk (x=11..20, y=3..71) with cylindrical shading
    for y in range(3, 72):
        xl = 12 if y < 22 else 11
        xr = 19 if y < 22 else 20
        for x in range(xl, xr + 1):
            if x <= xl + 1:
                col = cd[5]
            elif x <= xl + 3:
                col = fw[4]
            elif x <= xr - 2:
                col = fw[3]
            else:
                col = wd[2]
            c.px(x, y, col)
    # Cut-off mast top cross-section at y=2..4
    c.ellipse(15.5, 3, 3.8, 1.4, cd[6])

    # Riveted dark-iron mast hoops & rope woolding lashings along mast
    for hy in (10, 21, 34, 47, 63):
        xl = 12 if hy < 22 else 11
        xr = 19 if hy < 22 else 20
        c.rect(xl, hy, xr, hy + 1, st[2])
        c.px(xl + 1, hy, st[4])
        c.px(xr - 1, hy, st[1])
    # Thick hemp woolding lashing wraps (y=25..29, y=39..43)
    for wy0 in (25, 39):
        for wy in range(wy0, wy0 + 5):
            c.hline(11, 20, wy, rw[4] if (wy % 2 == 0) else rw[2])
            c.px(12, wy, rw[5])

    # Pulley block & tackle hung on upper mast front (x=14..17, y=14..19)
    c.rect(14, 14, 17, 17, dw[3])
    c.px(15, 15, yl[4])
    c.vline(15, 18, 54, rw[4])

    # Teak Fife-Rail Collar surrounding lower mast (x=5..26, y=54..69)
    # Rear rail bar & side stanchions
    c.rect(6, 56, 8, 70, wd[3])
    c.rect(23, 56, 25, 70, wd[2])
    # 3/4 Horseshoe fife-rail top rim
    c.hline(6, 25, 55, fw[4])
    c.hline(5, 26, 58, fw[5])
    c.hline(5, 26, 59, wd[3])
    c.rect(8, 60, 9, 71, wd[3])
    c.rect(22, 60, 23, 71, wd[2])

    # Brass-tipped belaying pins & hanging golden halyard rope loops along front fife-rail
    for px0 in (7, 11, 15, 19, 23):
        c.vline(px0, 53, 57, yl[4])
        c.px(px0, 53, yl[5])
        # Looped halyard coil hanging down front of fife rail
        c.ellipse_ring(px0, 62, 1.5, 3.0, rw[4], 20)
        c.px(px0 - 1, 61, rw[5])

    c.shadow_under(5, 26, 76, 77, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(15, 53, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-shd-htc (3x2 = 48x32, formClass B)
# Raised timber ship deck cargo hatch fitted with wooden ventilation grating and iron ring lift.
# ---------------------------------------------------------------------------
def make_shd_htc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]

    # Raised 3/4 oak hatch coaming outer frame (top plane y=5..20, front coaming wall y=21..27)
    c.poly([(6, 5), (41, 5), (44, 20), (3, 20)], fw[4])
    c.hline(6, 41, 5, cd[5])
    c.hline(3, 44, 20, fw[5])
    c.rect(3, 21, 44, 27, wd[3])
    c.hline(3, 44, 21, dw[2])
    c.hline(3, 44, 27, dw[1])

    # Forged iron corner L-brackets & bolt heads on coaming front & top corners
    c.rect(3, 21, 7, 27, st[2])
    c.vline(4, 22, 26, st[4])
    c.rect(40, 21, 44, 27, st[2])
    c.vline(43, 22, 26, st[1])
    c.rect(22, 21, 25, 27, st[2])
    c.px(5, 6, st[3])
    c.px(42, 6, st[3])

    # Recessed twin cargo grating panels (left x=8..22, right x=25..39, y=7..18)
    for gx0, gx1 in ((8, 22), (25, 39)):
        # Deep dark cargo hold shadow beneath lattice
        c.rect(gx0, 7, gx1, 18, dw[0])
        # Horizontal teak grating slats every 3px
        for gy in range(7, 19, 3):
            c.hline(gx0, gx1, gy, fw[3])
        # Vertical teak grating battens every 3px with sunlit top-left intersection
        for gx in range(gx0, gx1 + 1, 3):
            c.vline(gx, 7, 18, fw[4])
            for gy in range(7, 19, 3):
                c.px(gx, gy, cd[5])
        # Inner frame bevel
        c.frame(gx0, 7, gx1, 18, wd[4])

    # Central heavy oak hatch strongback beam (x=23..24, y=6..19)
    c.rect(23, 6, 24, 19, fw[4])
    c.vline(23, 6, 19, cd[5])

    # Forged iron ring-lifts resting on left & right grating covers
    for rx in (15, 32):
        c.rect(rx - 1, 15, rx + 1, 16, st[3])
        c.ellipse_ring(rx, 17, 2.0, 1.4, st[4], 20)

    c.shadow_under(4, 44, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(14, 17, st[6])
    c.px_if_opaque(31, 17, st[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-shd-bin (2x2 = 32x32, formClass B)
# Polished mahogany and brass ship binnacle housing illuminated magnetic compass and twin compensating spheres.
# ---------------------------------------------------------------------------
def make_shd_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    fl = R["foliage"]
    gl = R["glass"]
    cr = R["cream"]

    # Brass deck mounting plate & bolts (y=26..28)
    c.ellipse(15.5, 27, 6.5, 2.0, yl[2])
    c.hline(10, 21, 27, yl[4])

    # Octagonal polished mahogany pedestal column (x=11..20, y=15..26)
    c.rect(11, 15, 20, 26, wd[3])
    c.rect(12, 15, 15, 26, fw[3])
    c.vline(12, 15, 26, fw[4])
    c.vline(19, 15, 26, dw[2])
    # Brass collar bands & tie-down rings on pedestal
    c.hline(10, 21, 15, yl[4])
    c.hline(11, 20, 21, yl[3])

    # Side cast-iron bracket arms holding Port (Red) & Starboard (Green) compensating spheres
    c.hline(7, 11, 14, R["steel"][3])
    c.hline(20, 24, 14, R["steel"][2])
    # Port red iron sphere (cx=7, cy=12)
    c.ellipse(7, 12, 2.4, 2.4, rd[3])
    c.px(6, 11, rd[4])
    # Starboard green iron sphere (cx=24, cy=12)
    c.ellipse(24, 12, 2.4, 2.4, fl[3])
    c.px(23, 11, fl[5])

    # Gleaming domed brass binnacle helmet hood (cx=15.5, y=4..14)
    c.ellipse(15.5, 10, 5.2, 5.2, yl[3])
    c.ellipse(14.5, 9, 3.6, 3.6, yl[4])
    c.rect(11, 11, 20, 14, yl[3])
    c.vline(12, 10, 14, yl[4])
    c.vline(19, 10, 14, og[2])
    # Top brass vent cap
    c.rect(15, 4, 16, 5, yl[4])
    # Side brass binnacle oil-lamp housing (x=21..22, y=7..11)
    c.rect(20, 7, 22, 11, og[3])
    c.px(21, 6, yl[4])

    # Oval glass viewing window revealing illuminated white compass rose & red north pointer
    c.ellipse(15.5, 11, 3.5, 2.5, gl[2])
    c.ellipse(15.5, 11.3, 2.8, 1.8, cr[5])
    c.px(15, 11, rd[3])
    c.px(16, 12, dw[1])

    c.shadow_under(9, 22, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline illuminated compass lamp & polished brass glints
    c.px_if_opaque(13, 7, R["white"][6])
    c.px_if_opaque(14, 8, yl[5])
    c.px_if_opaque(16, 11, cr[6])
    c.px_if_opaque(21, 9, yl[5])
    c.px_if_opaque(6, 11, rd[5])
    c.px_if_opaque(23, 11, fl[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-shd-hmk (3x2 = 48x32, formClass B)
# Slung cream-canvas sailor hammock tied with clew ropes between two dark ship bulkhead posts.
# ---------------------------------------------------------------------------
def make_shd_hmk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    kn = R["kinari"]
    rw = R["straw"]
    bl = R["blue"]
    rd = R["red"]
    st = R["steel"]

    # Left & Right heavy dark-oak bulkhead deck posts (y=4..28)
    for px0 in (4, 40):
        c.ellipse(px0 + 1.5, 28, 3.2, 1.4, dw[2])
        c.rect(px0, 4, px0 + 3, 27, dw[3])
        c.vline(px0, 4, 27, wd[4])
        c.vline(px0 + 1, 4, 27, wd[3])
        c.hline(px0, px0 + 3, 4, cd[4])
        # Iron collar & hammock ring-hook at y=10
        c.hline(px0, px0 + 3, 10, st[3])

    c.px(8, 10, st[4])
    c.px(39, 10, st[4])

    # Fan-shaped hemp clew net lines connecting iron hooks to wooden spreader bars (x=13 and x=34)
    for ty in (13, 15, 17):
        c.line(8, 10, 13, ty, rw[4])
        c.line(39, 10, 34, ty, rw[4])
    c.vline(13, 12, 18, cd[4])
    c.vline(34, 12, 18, cd[4])

    # Slung catenary cream-canvas hammock body (x=13..34, y=12..23)
    for x in range(13, 35):
        u = (x - 23.5) / 10.5  # -1..1
        sag = int(round(4.0 * (1.0 - u * u)))
        y_top = 12 + int(round(2.0 * (1.0 - u * u)))
        y_bot = 18 + sag
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = cr[6]
            elif y <= y_top + 2:
                col = cr[5]
            elif y < y_bot - 1:
                col = cr[4]
            else:
                col = kn[2]
            c.px(x, y, col)

    # Sailor's pillow on left & folded blue-and-crimson striped wool blanket inside hammock
    c.ellipse(17, 15, 2.5, 1.5, cr[6])
    c.poly([(20, 15), (30, 15), (29, 19), (21, 19)], bl[3])
    c.vline(23, 15, 19, rd[3])
    c.vline(27, 15, 19, cr[5])
    # Front canvas rolled lip seam along hammock lower curve
    for x in range(15, 33):
        u = (x - 23.5) / 10.5
        y_lip = 16 + int(round(3.2 * (1.0 - u * u)))
        c.px(x, y_lip, cr[5])

    # Soft shadow cast on deck directly beneath slung hammock + post bases
    c.shadow_under(3, 9, 29, 29, R["stone"][1])
    c.shadow_under(39, 44, 29, 29, R["stone"][1])
    c.shadow_under(16, 31, 27, 28, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-shd-gal (3x2 = 48x32, formClass B)
# Compact cast-iron ship galley stove bolted to deck with simmering brass stew pot and stovepipe.
# ---------------------------------------------------------------------------
def make_shd_gal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    br = R["brick"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]

    # Fireproof brick & iron-rimmed deck hearth tray bolted to planks (x=5..42, y=25..28)
    c.poly([(7, 24), (41, 24), (43, 28), (4, 28)], br[3])
    c.hline(4, 43, 28, st[2])
    for bx in range(8, 40, 5):
        c.vline(bx, 25, 27, br[2])

    # Cast-iron Brodie galley stove box: 3/4 hotplate top (y=10..17), front doors (y=18..26)
    c.poly([(8, 10), (39, 10), (41, 17), (6, 17)], kr[3])
    c.hline(8, 39, 10, st[4])
    c.hline(6, 41, 17, kr[5])
    c.rect(6, 18, 41, 26, kr[2])
    c.vline(6, 18, 26, kr[4])
    c.vline(41, 18, 26, kr[1])

    # Raised iron sea-fiddle guard rail around stove top to hold pots in rough seas
    c.hline(7, 32, 9, st[4])
    c.hline(6, 41, 16, st[4])
    c.vline(6, 10, 16, st[4])
    c.vline(41, 10, 16, st[3])

    # Rear-right riveted cast-iron stovepipe chimney flue (x=33..38, y=2..12)
    c.rect(33, 3, 38, 12, kr[2])
    c.vline(34, 3, 12, kr[4])
    c.vline(35, 3, 12, st[4])
    c.hline(32, 39, 3, st[3])
    c.hline(33, 38, 7, kr[4])

    # Front left firebox grate showing glowing red-orange coals (x=9..21, y=19..24)
    c.rect(9, 19, 21, 24, rd[1])
    for gx in range(11, 20, 2):
        c.vline(gx, 20, 23, og[4])
        c.vline(gx + 1, 20, 23, kr[1])
    c.frame(9, 19, 21, 24, st[3])

    # Front right iron oven door with brass latch handle (x=24..38, y=19..24)
    c.rect(24, 19, 38, 24, kr[3])
    c.frame(24, 19, 38, 24, kr[1])
    c.rect(25, 20, 26, 22, yl[4])

    # Simmering wide brass/copper stew cauldron on left burner (x=10..21, y=7..15)
    c.ellipse(15.5, 12, 5.0, 3.2, og[3])
    c.ellipse(15, 11.5, 3.8, 2.3, yl[3])
    c.ellipse(15.5, 9.5, 4.2, 1.6, cr[4])  # Bubbling chowder stew + steam
    c.px(14, 9, og[4])
    c.px(17, 9, yl[4])
    c.px(9, 11, yl[4])   # Pot ear handle
    c.px(22, 11, yl[4])
    # Wisp of hot steam above stew pot
    c.px(14, 6, cr[5])
    c.px(16, 5, cr[4])

    # Iron skillet frying pan on center-right burner (x=23..31, y=12..15)
    c.ellipse(26.5, 13.5, 3.2, 1.8, kr[1])
    c.ellipse(26.5, 13.5, 2.2, 1.1, og[3])
    c.line(29, 13, 32, 12, st[4])

    c.shadow_under(5, 43, 29, 29, R["stone"][1])
    c.outline_silhouette(kr[0])

    # Post-outline live coal ember glow & polished brass kettle glints
    c.px_if_opaque(13, 21, yl[5])
    c.px_if_opaque(15, 22, og[5])
    c.px_if_opaque(17, 21, yl[5])
    c.px_if_opaque(12, 11, yl[5])
    c.px_if_opaque(13, 11, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-shd-lnt (2x3 = 32x48, formClass B)
# Ornate hexagonal gilded-brass galleon stern lantern glowing warm amber light atop carved mount.
# ---------------------------------------------------------------------------
def make_shd_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    # Carved mahogany & gilded-scroll stern mounting pedestal (x=8..23, y=32..44)
    c.rect(8, 41, 23, 44, wd[3])
    c.hline(8, 23, 41, fw[4])
    c.rect(10, 36, 21, 40, dw[3])
    c.rect(12, 31, 19, 35, fw[3])
    # Gilded brass scroll brackets flanking stem
    c.poly([(9, 40), (12, 33), (12, 40)], yl[3])
    c.poly([(22, 40), (19, 33), (19, 40)], og[3])
    c.hline(10, 21, 31, yl[4])

    # Lower gilded cup & finial collar of hexagonal lantern (y=27..30)
    c.poly([(9, 27), (22, 27), (19, 30), (12, 30)], og[3])
    c.hline(9, 22, 27, yl[4])

    # Tapered hexagonal glass lantern body (top width x=6..25 at y=13, bottom width x=9..22 at y=26)
    c.poly([(6, 13), (25, 13), (22, 26), (9, 26)], rt[4])
    # Warm glowing core gradient inside glass panes
    c.poly([(9, 14), (22, 14), (20, 25), (11, 25)], og[4])
    c.poly([(12, 15), (19, 15), (18, 24), (13, 24)], rt[6])

    # Four gilded brass hexagonal mullions + horizontal leaded transoms
    c.line(6, 13, 9, 26, yl[4])
    c.line(12, 13, 13, 26, yl[4])
    c.line(19, 13, 18, 26, yl[3])
    c.line(25, 13, 22, 26, og[3])
    c.hline(8, 23, 19, yl[3])

    # Ornate tiered gilded-brass hexagonal crown dome & spire finial (y=3..12)
    c.hline(5, 26, 12, yl[4])
    c.hline(5, 26, 13, og[3])
    # Tiny decorative crown finials at hexagonal eaves
    for fx in (6, 12, 19, 25):
        c.px(fx, 11, yl[5])
    c.poly([(7, 11), (24, 11), (20, 7), (11, 7)], yl[3])
    c.poly([(8, 11), (16, 11), (15, 7), (11, 7)], yl[4])
    c.hline(11, 20, 6, yl[5])
    c.rect(14, 4, 17, 5, og[4])
    c.rect(15, 2, 16, 3, yl[5])

    c.shadow_under(8, 23, 45, 45, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline glowing amber candle core & gilded crown specular glints
    c.rect(15, 17, 16, 21, R["white"][6])
    c.px_if_opaque(14, 18, yl[5])
    c.px_if_opaque(17, 18, yl[5])
    c.px_if_opaque(15, 16, yl[5])
    c.px_if_opaque(15, 2, R["white"][6])
    c.px_if_opaque(10, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-shd-bel (2x2 = 32x32, formClass B)
# Carved deck belfry post holding a gleaming brass ship bell and twin-globe watch hourglass.
# ---------------------------------------------------------------------------
def make_shd_bel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    cr = R["cream"]

    # Deck sill plinth across bottom (x=4..27, y=26..28)
    c.rect(4, 26, 27, 28, wd[3])
    c.hline(4, 27, 26, fw[4])

    # Three carved teak belfry posts (left x=5..6, divider x=16..17, right x=25..26, y=8..25)
    for px0 in (5, 16, 25):
        c.rect(px0, 8, px0 + 1, 25, wd[3])
        c.vline(px0, 8, 25, fw[4])

    # 3/4 Pitched teak-and-copper mini belfry roof hood (y=3..8)
    c.poly([(6, 3), (25, 3), (28, 8), (3, 8)], fw[3])
    c.hline(6, 25, 3, cd[5])
    c.hline(5, 26, 4, fw[4])
    c.hline(3, 28, 8, yl[3])  # Brass drip trim

    # Left Bay (x=7..15): Gleaming flared brass ship watch bell + white knotted bell-rope
    c.vline(11, 9, 10, yl[3])
    c.poly([(10, 11), (12, 11), (14, 17), (8, 17)], yl[4])
    c.vline(12, 11, 17, og[3])
    c.hline(7, 15, 18, yl[5])
    c.px(11, 19, og[4])  # Brass clapper ball
    # Knotted white cotton bell lanyard dangling to y=24
    c.vline(11, 20, 24, cr[5])
    c.px(12, 22, cr[6])
    c.px(11, 24, cr[6])

    # Right Bay (x=18..24): Brass-mounted twin-bulb marine watch hourglass
    c.hline(19, 23, 11, yl[4])
    c.hline(19, 23, 21, yl[4])
    c.vline(19, 11, 21, yl[2])
    c.vline(23, 11, 21, yl[2])
    # Upper & lower glass bulbs
    c.rect(20, 12, 22, 15, gl[4])
    c.px(21, 16, gl[5])  # Pinch waist
    c.rect(20, 17, 22, 20, gl[4])
    # Golden sand trickling inside
    c.hline(20, 22, 15, og[4])
    c.px(21, 18, og[4])
    c.hline(20, 22, 20, yl[4])

    c.shadow_under(4, 27, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(10, 13, R["white"][6])
    c.px_if_opaque(20, 13, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-shd-flg (2x4 = 32x64, formClass C)
# Weathered spar flagpole flying a tattered charcoal Jolly Roger skull-and-cutlass pirate flag.
# ---------------------------------------------------------------------------
def make_shd_flg() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ap = R["asphalt"]
    cr = R["cream"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    rw = R["straw"]
    st = R["steel"]

    # Heavy iron-bolted oak deck tabernacle mount at base (x=3..12, y=50..60)
    c.poly([(4, 51), (11, 51), (12, 54), (3, 54)], fw[4])
    c.rect(3, 55, 12, 60, wd[3])
    c.hline(3, 12, 56, st[2])
    c.hline(3, 12, 59, st[2])
    # Coiled halyard rope hung on mast cleat
    c.ellipse_ring(11, 47, 1.5, 2.5, rw[4], 18)

    # Tall weathered pine flagpole spar (x=6..8, y=4..52) + brass ball truck at y=2..3
    c.rect(6, 4, 8, 52, fw[3])
    c.vline(6, 4, 52, cd[5])
    c.vline(8, 4, 52, wd[2])
    c.rect(6, 2, 8, 3, yl[4])
    # Taut halyard rope down mast
    c.vline(9, 27, 46, rw[3])

    # Billowing Tattered Charcoal Jolly Roger Flag (x=9..29, y=5..26)
    for x in range(9, 30):
        wave = int(round(1.4 * math.sin((x - 9) * 0.35)))
        y_top = 5 + wave
        y_bot = 24 + wave
        # Tattered ragged swallowtail notches at right fly edge (x >= 26)
        if x >= 27 and 11 + wave <= 15 + wave:
            pass
        for y in range(y_top, y_bot + 1):
            # Carve ragged wind-torn notches on right fly edge
            if x >= 27 and (12 + wave <= y <= 16 + wave):
                continue
            if x == 29 and (y - y_top) % 4 in (1, 2):
                continue
            # Ripple cloth shading in charcoal kuro/asphalt (strictly zero #000000)
            fold = (x - 9) % 7
            if y == y_top:
                col = kr[3]
            elif fold in (1, 2):
                col = kr[2]
            elif fold in (4, 5):
                col = ap[1]
            else:
                col = kr[1]
            c.px(x, y, col)

    # Flag hoist grommets & rope ties at x=9
    for gy in (6, 12, 18, 23):
        c.px(9, gy, cr[5])

    # Crisp Emblazoned Ivory Skull (cx=18, cy=11..16)
    c.rect(16, 10, 20, 13, cr[6])
    c.hline(17, 19, 9, cr[6])
    c.hline(17, 19, 14, cr[5])  # Jaw & teeth
    c.px(16, 10, cr[5])
    # Skull dark eye sockets & nasal cavity
    c.px(17, 12, kr[0])
    c.px(19, 12, kr[0])
    c.px(18, 13, kr[1])

    # Crossed curved steel-ivory Pirate Cutlasses beneath skull (x=13..23, y=16..22)
    c.line(13, 21, 23, 16, cw[5])
    c.line(13, 16, 23, 21, cw[5])
    c.px(13, 21, yl[4])  # Brass cutlass guard hilts
    c.px(14, 21, yl[4])
    c.px(23, 21, yl[4])
    c.px(22, 21, yl[4])

    c.shadow_under(3, 13, 61, 61, R["stone"][1])
    c.outline_silhouette(kr[0])
    c.px_if_opaque(6, 2, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-shd-crw (2x2 = 32x32, formClass B)
# Circular timber ship crow's-nest lookout basket banded in iron with lashed brass spyglass.
# ---------------------------------------------------------------------------
def make_shd_crw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    rw = R["straw"]
    yl = R["yellow"]
    gl = R["glass"]

    # Mast trestletree timber platform cross-beams under basket (x=4..27, y=25..29)
    c.poly([(6, 24), (25, 24), (27, 27), (4, 27)], wd[3])
    c.rect(5, 27, 26, 28, dw[2])
    c.rect(13, 28, 18, 29, fw[3])  # Masthead stub

    # Tapered circular oak-stave lookout tub body (top rx=10 at y=9, bottom rx=7.5 at y=25)
    for y in range(10, 26):
        t = (y - 10) / 15.0
        rx = 9.8 - 2.3 * t
        xl = int(round(15.5 - rx))
        xr = int(round(15.5 + rx))
        for x in range(xl, xr + 1):
            # Vertical stave seams every 3px
            if (x - 7) % 3 == 0:
                col = dw[2]
            elif x < 12:
                col = cd[4]
            elif x < 18:
                col = fw[3]
            else:
                col = wd[2]
            c.px(x, y, col)

    # Riveted dark-iron barrel hoops around crow's-nest tub (y=14..15 and y=22..23)
    for hy, hrx in ((14, 9.2), (22, 8.0)):
        xl = int(round(15.5 - hrx))
        xr = int(round(15.5 + hrx))
        c.rect(xl, hy, xr, hy + 1, st[2])
        c.px(xl + 2, hy, st[4])
        c.px(15, hy, st[4])
        c.px(xr - 2, hy, st[1])

    # 3/4 Open circular rim & recessed dark lookout well at top (cy=9, rx=10, ry=3.5)
    c.ellipse(15.5, 9, 10.0, 3.6, cd[5])
    c.ellipse(15.5, 9.3, 8.2, 2.5, dw[1])
    # Coiled lookout line visible inside floor edge & mast pole stub rising slightly in back
    c.hline(12, 18, 10, rw[3])
    c.rect(14, 5, 17, 10, fw[3])
    c.vline(14, 5, 10, cd[5])
    c.ellipse(15.5, 5, 1.6, 0.8, cd[6])

    # Lashed extendable brass spyglass telescope resting diagonally across front-right rim (x=16..26, y=7..12)
    c.line(16, 11, 25, 7, yl[4])
    c.line(16, 12, 22, 9, R["orange"][3])
    c.px(26, 7, gl[5])  # Objective glass lens
    # Hemp rope lashing holding spyglass to rim
    c.vline(20, 9, 12, rw[4])
    c.vline(21, 9, 12, rw[3])

    c.shadow_under(5, 26, 30, 30, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(26, 7, R["white"][6])
    c.px_if_opaque(23, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-shd-cln (2x2 = 32x32, formClass B, decal=true)
# Flat neatly Flemish-coiled golden hemp nautical rope spiral resting flat on wooden ship deck.
# ---------------------------------------------------------------------------
def make_shd_cln() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rw = R["straw"]
    yl = R["yellow"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]

    # Flat ground decal (decal=true): ZERO cast shadow, ZERO 3D vertical wall extrusion.
    # Tight concentric Flemish spiral coil centered at (15, 15.5) with radius up to 11.5px
    cx, cy = 15.0, 15.5
    for y in range(3, 29):
        for x in range(3, 29):
            dx = x - cx
            dy = (y - cy) * 1.06  # Subtle 3/4 ground foreshortening
            ang = math.atan2(dy, dx)  # -pi..pi
            # Archimedean spiral offset so turns wind outward continuously
            r_eff = math.hypot(dx, dy) + (ang / (2.0 * math.pi)) * 2.2
            if r_eff <= 11.2:
                # 2.2px per rope turn: outer groove seam + sunlit braided hemp strand
                phase = r_eff % 2.2
                twist = int(round((ang + math.pi) * 7.0 + r_eff * 2.0)) % 3
                if r_eff < 1.6:
                    col = wd[2] if phase < 0.7 else rw[4]
                elif phase < 0.62:
                    # Dark rope inter-coil crease (soft warm wood/straw dark, no black!)
                    col = wd[1] if (dx + dy > 0) else rw[1]
                elif phase < 1.45:
                    # Sunlit top-left strand twist
                    if twist == 0 and (dx + dy < 4):
                        col = yl[4]
                    elif twist == 1:
                        col = rw[4]
                    else:
                        col = yl[3]
                else:
                    col = rw[3] if (dx + dy < 0) else cd[2]
                c.px(x, y, col)

    # Soft outer rope-colored contour around spiral perimeter (warm dark hemp wood[1])
    c.outline_silhouette(wd[1], 2, 2, 28, 28)

    # Curving bitter-end rope tail exiting bottom-right with red sailmaker twine whipping & frayed hemp tip
    tail_pts = [(19, 25), (21, 25), (23, 26), (25, 26), (26, 25)]
    for tx, ty in tail_pts:
        c.px(tx, ty, rw[4])
        c.px(tx, ty + 1, wd[2])
        c.px(tx, ty - 1, wd[1])
    # Red twine whipping band near bitter end
    c.vline(25, 25, 26, rd[3])
    # Frayed golden hemp fibers at tip
    c.px(27, 24, rw[5])
    c.px(28, 25, yl[4])
    c.px(27, 27, rw[3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-shd-mst", 2, 5, "formClass C", make_shd_mst),
    ("pi-w01-shd-htc", 3, 2, "formClass B", make_shd_htc),
    ("pi-w01-shd-bin", 2, 2, "formClass B", make_shd_bin),
    ("pi-w01-shd-hmk", 3, 2, "formClass B", make_shd_hmk),
    ("pi-w01-shd-gal", 3, 2, "formClass B", make_shd_gal),
    ("pi-w01-shd-lnt", 2, 3, "formClass B", make_shd_lnt),
    ("pi-w01-shd-bel", 2, 2, "formClass B", make_shd_bel),
    ("pi-w01-shd-flg", 2, 4, "formClass C", make_shd_flg),
    ("pi-w01-shd-crw", 2, 2, "formClass B", make_shd_crw),
    ("pi-w01-shd-cln", 2, 2, "formClass B (decal)", make_shd_cln),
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
    cell_w, cell_h = 336, 432
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (19, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b07 Ship Deck Masts, Hatches & Lanterns (4x QA | pirate-isles.json)",
        fill=(238, 232, 218, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 37, 50, 255),
            outline=(68, 82, 102, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 65, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 118, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 48, 62, 255), outline=(112, 128, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 180, 196, 255))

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
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi01_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
