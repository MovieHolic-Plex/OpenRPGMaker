#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b04.

Slug: gm01_victorian_manor_salon / Batch: gm01_b04
Title: 귀족 침실 사주 캐노피 침대·화장대·병풍·옷장·트렁크 (10)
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
# 1. gm-w01-bed-can (4x4 = 64x64, Class A)
# Opulent dark-ebony four-poster canopy bed draped in heavy crimson velvet curtains and gold tassels.
# ---------------------------------------------------------------------------
def make_bed_can() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # 1) Interior Back Curtain Backdrop & Carved Gothic Headboard (visible under canopy: x=10..53, y=15..31)
    c.rect(10, 15, 53, 30, mp[0])
    for vx in range(12, 52, 4):
        c.vline(vx, 15, 26, mp[1])
    # Pointed Gothic Arch Carved Ebony Headboard (x=14..49, y=18..31)
    c.rect(14, 21, 49, 31, dw[1])
    c.poly([(22, 21), (31.5, 16), (41, 21)], dw[2])
    c.line(22, 21, 31, 16, fw[3])
    c.px(31, 15, ch[7])  # gilded headboard crest
    # Tufted crimson headboard insert
    c.rect(17, 23, 46, 29, mp[2])
    for bx in range(20, 45, 6):
        c.px(bx, 25, mp[0])
        c.px(bx, 24, rd[3])

    # 2) Twin Plump Lace-Trimmed Pillows + Turned-Down White Linen Sheet (y=27..35)
    for px0, px1 in ((15, 30), (33, 48)):
        c.chamfer_rect(px0, 27, px1, 32, 1, cr[4])
        c.rect(px0 + 1, 27, px1 - 1, 30, wh[6])
        c.hline(px0 + 1, px1 - 1, 31, cr[5])
    # Crisp white linen sheet fold across upper mattress
    c.rect(10, 32, 53, 35, cr[5])
    c.hline(11, 52, 32, wh[6])
    c.hline(11, 52, 35, ch[6])  # gold embroidery hem on sheet

    # 3) Sumptuous 3/4 Crimson & Gold Quilted Velvet Mattress Plane (x=9..54, y=36..51)
    c.rect(9, 36, 54, 51, mp[2])
    c.rect(11, 36, 52, 49, rd[2])
    c.hline(11, 51, 36, rd[3])
    # Diamond gold brocade quilting across mattress top plane
    for qy in range(38, 49, 4):
        off = 0 if ((qy - 38) // 4) % 2 == 0 else 3
        for qx in range(14 + off, 50, 6):
            c.px(qx, qy, mp[1])
            c.px(qx + 1, qy + 1, ch[5])
            c.px(qx - 1, qy + 1, rd[3])
    # Side velvet bedspread drapes + gold fringe along left/right mattress edges
    c.rect(8, 35, 10, 53, mp[1])
    c.vline(8, 52, 53, ch[6])
    c.rect(53, 35, 55, 53, mp[1])
    c.vline(55, 52, 53, ch[5])

    # 4) Carved Ebony Gothic Footboard at Front (x=8..55, y=49..60)
    c.rect(8, 49, 55, 57, dw[1])
    c.hline(8, 55, 49, fw[3])  # 2px 3/4 top rail of footboard
    c.hline(8, 55, 50, wd[2])
    for ax in range(13, 50, 9):
        c.rect(ax, 52, ax + 6, 55, dw[2])
        c.hline(ax + 1, ax + 5, 52, wd[3])
        c.rect(ax + 2, 53, ax + 4, 55, dw[0])
        c.px(ax + 3, 53, ch[5])

    # 5) Four Tall Turned Ebony Canopy Posts + Tied-Back Heavy Crimson Velvet Curtains!
    # Back-left & back-right curtains behind front posts (x=5..14 & x=49..58, y=15..49)
    # Left tied-back velvet curtain swag
    c.poly([(6, 15), (15, 15), (12, 31), (13, 47), (6, 47)], mp[2])
    c.poly([(7, 15), (12, 15), (10, 31), (10, 46), (7, 46)], rd[2])
    c.vline(8, 16, 30, rd[3])
    c.hline(6, 12, 31, ch[6])  # golden tie-back cord & tassel
    c.vline(12, 32, 35, ch[7])

    # Right tied-back velvet curtain swag
    c.poly([(48, 15), (57, 15), (57, 47), (50, 47), (51, 31)], mp[1])
    c.poly([(51, 15), (56, 15), (56, 46), (52, 46), (53, 31)], mp[2])
    c.vline(54, 16, 30, rd[2])
    c.hline(51, 57, 31, ch[6])  # golden tie-back cord & tassel
    c.vline(51, 32, 35, ch[7])

    # Front Left & Front Right Carved Ebony Posts (x=8..10 & x=53..55, y=12..60)
    for px0 in (8, 53):
        c.rect(px0, 13, px0 + 2, 60, dw[1])
        c.vline(px0 + 1, 13, 59, wd[3])
        for ry in (19, 28, 39, 48, 58):
            c.hline(px0, px0 + 2, ry, fw[2])

    # 6) Class A 3/4 Canopy Tester Roof Frame (8px parallel top slab: x=6..57, y=4..11)
    c.rect(6, 4, 57, 11, dw[2])
    c.rect(8, 5, 55, 10, mp[1])  # crimson damask upholstered tester roof top
    c.frame(9, 6, 54, 9, ch[5])
    c.hline(6, 57, 4, fw[3])
    c.vline(6, 4, 11, fw[2])
    c.hline(6, 57, 11, fw[3])    # bright front cornice lip

    # Four Gilded Gothic Spire Finials at the 4 corners of the 3/4 canopy roof
    for fx, fy in ((7, 2), (56, 2), (8, 9), (55, 9)):
        c.vline(fx, fy, fy + 2, ch[6])
        c.px(fx, fy, ch[7])

    # Scalloped Crimson Velvet Pelmet Valance & Gold Bullion Tassels (y=12..16)
    c.rect(6, 12, 57, 15, mp[2])
    c.hline(7, 56, 13, rd[2])
    for sx in range(7, 57):
        dip = 1 if (sx % 6 in (2, 3, 4)) else 0
        c.px(sx, 15 + dip, ch[6])
        if sx % 6 == 3:
            c.px(sx, 17, ch[7])  # hanging gold bullion tassel

    c.outline_silhouette(dw[0], 4, 1, 59, 62)
    c.shadow_under(9, 58, 60, 62, sh)
    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-bed-van (3x3 = 48x48, Class A)
# Carved walnut vanity dresser with arched triple mirror, perfume atomizers, and lace runner.
# ---------------------------------------------------------------------------
def make_bed_van() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # 1) Arched Triptych Folding Mirror (center x=17..30, angled left wing x=8..16, right wing x=31..39)
    # Center arched mirror (y=3..22)
    c.poly([(17, 7), (23.5, 3), (30, 7), (30, 22), (17, 22)], dw[2])
    c.line(17, 7, 23, 3, fw[3])
    c.px(23, 2, ch[6])  # gilded rose crest
    c.px(24, 2, ch[5])
    c.poly([(19, 8), (23.5, 5), (28, 8), (28, 21), (19, 21)], gl[2])
    c.line(20, 14, 26, 8, gl[5])
    c.line(20, 15, 27, 8, wh[6])
    c.line(22, 20, 27, 15, gl[4])

    # Left wing mirror angled forward toward left (x=8..16, y=6..23)
    c.poly([(8, 8), (16, 6), (16, 22), (8, 24)], dw[2])
    c.line(8, 8, 16, 6, fw[3])
    c.poly([(10, 9), (15, 8), (15, 21), (10, 22)], gl[3])
    c.line(10, 16, 14, 12, wh[6])

    # Right wing mirror angled forward toward right (x=31..39, y=6..23)
    c.poly([(31, 6), (39, 8), (39, 24), (31, 22)], dw[1])
    c.line(31, 6, 39, 8, wd[3])
    c.poly([(32, 8), (37, 9), (37, 22), (32, 21)], gl[2])
    c.line(33, 17, 36, 14, gl[5])

    # 2) Deep 3/4 Walnut Vanity Tabletop (7px horizontal plane: x=5..42, y=22..28)
    c.rect(5, 22, 42, 28, wd[2])
    c.rect(7, 23, 40, 27, dw[3])
    c.hline(5, 42, 22, fw[3])
    c.hline(5, 42, 29, fw[3])  # front lip

    # White scalloped lace runner across vanity center (x=12..35, y=23..28)
    c.rect(12, 24, 35, 27, cr[5])
    c.hline(13, 34, 24, wh[6])
    for lx in range(13, 35, 3):
        c.px(lx, 28, wh[6])

    # Perfume atomizer with ruby glass bottle & gold bulb tassel on left (x=10..15, y=20..26)
    c.ellipse(12.5, 24.5, 2.0, 1.6, rd[3])
    c.px(12, 23, rd[4])
    c.px(12, 21, ch[7])  # brass spray nozzle
    c.hline(14, 15, 22, ch[6])
    c.px(15, 23, rd[2])  # squeeze bulb
    # Crystal powder jar & velvet jewelry casket on right (x=31..38, y=21..26)
    c.rect(33, 23, 37, 26, mp[2])
    c.hline(33, 37, 23, ch[6])
    c.px(35, 24, wh[6])  # pearl necklace glint
    c.rect(28, 24, 30, 26, gl[5])
    c.px(29, 23, ch[7])

    # 3) Kneehole Vanity Drawer Apron & 4 Graceful Cabriole Legs (y=30..44)
    # Recessed back legs
    c.rect(9, 34, 10, 41, dw[0])
    c.rect(37, 34, 38, 41, dw[0])
    # Left, center kneehole, and right drawers
    c.rect(6, 30, 17, 35, dw[1])
    c.rect(8, 31, 15, 34, dw[2])
    c.hline(11, 12, 32, ch[6])

    c.rect(18, 30, 29, 33, dw[1])
    c.hline(22, 25, 31, ch[6])

    c.rect(30, 30, 41, 35, dw[1])
    c.rect(32, 31, 39, 34, dw[2])
    c.hline(35, 36, 32, ch[6])

    # Front cabriole walnut legs (x=6..8 & x=39..41, y=35..44)
    for lx in (6, 39):
        c.rect(lx, 35, lx + 2, 44, dw[1])
        c.vline(lx + 1, 35, 43, wd[3])
        c.px(lx + 1, 44, fw[2])

    c.outline_silhouette(dw[0], 3, 1, 44, 46)
    c.shadow_under(7, 43, 44, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-bed-wdr (3x4 = 48x64, Class A)
# Imposing double-door gothic armoire carved with trefoil tracery and iron lockplate.
# ---------------------------------------------------------------------------
def make_bed_wdr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Class A 3/4 Horizontal Top Slab (7px parallel top plane: x=4..43, y=4..10)
    c.rect(4, 4, 43, 10, wd[2])
    c.rect(6, 5, 41, 9, dw[3])
    c.hline(4, 43, 4, fw[3])
    c.vline(4, 4, 10, fw[2])
    # Tiny Gothic spire finials at front corners & center crest
    c.px(5, 3, wd[4])
    c.px(42, 3, wd[3])
    c.vline(23, 2, 4, fw[3])
    c.vline(24, 2, 4, wd[3])
    # Stepped front cornice lip (y=11) + gothic dentil molding & eave shadow (y=12..14)
    c.hline(3, 44, 11, fw[3])
    c.rect(4, 12, 43, 13, dw[2])
    for tx in range(7, 41, 4):
        c.px(tx, 12, wd[4])
        c.px(tx + 1, 13, dw[0])
    c.hline(5, 42, 14, dw[0])

    # Imposing Double-Door Armoire Body (x=5..42, y=15..57)
    c.rect(5, 15, 42, 57, dw[1])
    c.vline(6, 15, 56, wd[3])
    c.vline(41, 15, 56, wd[2])
    c.vline(23, 16, 50, dw[0])  # center door seam

    # Left Door (x=8..22) & Right Door (x=25..39) carved with Gothic Lancet & Trefoil Tracery
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 16, dx1, 50, dw[2])
        c.frame(dx0, 16, dx1, 50, wd[2])
        mx = (dx0 + dx1) // 2

        # Upper pointed Gothic lancet arch panel (y=18..35)
        c.poly([(dx0 + 2, 23), (mx, 18), (dx1 - 2, 23), (dx1 - 2, 35), (dx0 + 2, 35)], dw[0])
        c.line(dx0 + 2, 23, mx, 18, wd[3])
        c.line(mx, 18, dx1 - 2, 23, wd[2])
        # Carved trefoil rose motif inside arch head (y=20..25)
        c.ellipse_ring(mx, 23.0, 2.6, 2.4, wd[3], steps=16)
        c.px(mx, 21, fw[2])
        # Twin vertical lancet mullion ribs inside panel
        c.vline(mx - 2, 25, 34, dw[2])
        c.vline(mx, 25, 34, wd[3])
        c.vline(mx + 2, 25, 34, dw[2])

        # Lower carved linenfold panel (y=38..48)
        c.rect(dx0 + 2, 38, dx1 - 2, 48, dw[0])
        for lx in range(dx0 + 3, dx1 - 2, 3):
            c.vline(lx, 39, 47, dw[3])
            c.vline(lx + 1, 39, 47, wd[3])

    # Blackened-Iron & Antique-Silver Gothic Diamond Lockplate + Hinges!
    # Outer wrought-iron strap hinges
    for hy in (20, 45):
        c.hline(6, 10, hy, kr[3])
        c.px(10, hy, st[5])
        c.hline(37, 41, hy, kr[2])
        c.px(37, hy, st[4])
    # Central ornate iron & silver diamond lockplate (x=21..26, y=31..37)
    c.poly([(23.5, 30), (26.5, 33.5), (23.5, 37), (20.5, 33.5)], kr[3])
    c.poly([(23.5, 31), (25.5, 33.5), (23.5, 36), (21.5, 33.5)], st[4])
    c.px(23, 32, st[6])
    c.vline(23, 33, 35, dw[0])  # keyhole slot
    c.px(25, 34, ch[6])         # brass drop handle

    # Bottom Blanket Drawer (y=52..56) + Heavy Carved Gothic Bracket Feet (y=58..61)
    c.hline(5, 42, 51, fw[2])
    c.rect(8, 52, 39, 56, dw[2])
    c.hline(8, 39, 52, wd[3])
    for rx in (15, 32):
        c.rect(rx - 1, 53, rx + 1, 55, kr[3])
        c.px(rx, 54, st[5])
    c.hline(4, 43, 57, fw[2])
    c.rect(4, 58, 10, 61, dw[2])
    c.hline(4, 9, 58, wd[3])
    c.rect(37, 58, 43, 61, dw[2])
    c.hline(38, 43, 58, wd[2])

    c.outline_silhouette(dw[0], 2, 1, 45, 62)
    c.shadow_under(6, 45, 61, 62, sh)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-bed-chs (3x2 = 48x32, Class B)
# Dark leather-and-brass studded Victorian travel trunk draped with folded velvet shawl.
# ---------------------------------------------------------------------------
def make_bed_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    br = R["brick"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # 3/4 Steamer Trunk Top Lid Plane (9px deep rectangular top: x=5..42, y=6..14)
    c.rect(5, 6, 42, 14, dw[2])
    c.rect(6, 7, 41, 13, wd[2])
    c.hline(5, 42, 6, fw[2])
    # Leather side carry handles (x=3..4, x=43..44, y=17..21)
    c.rect(3, 18, 4, 21, dw[2])
    c.px(3, 18, ch[6])
    c.rect(43, 18, 44, 21, dw[1])
    c.px(44, 18, ch[5])

    # Trunk Front Elevation (x=5..42, y=15..27)
    c.rect(5, 15, 42, 27, dw[1])
    c.rect(6, 16, 41, 26, dw[2])
    c.hline(5, 42, 15, ch[5])  # brass lid rim molding
    c.hline(5, 42, 16, dw[0])

    # Brass-bound wooden strapping bands running across 3/4 top lid & down front face
    for sx in (11, 23, 35):
        # Across top plane
        c.rect(sx, 6, sx + 1, 14, fw[2])
        c.px(sx, 8, ch[7])
        c.px(sx, 12, ch[7])
        # Down front face
        c.rect(sx, 15, sx + 1, 27, wd[3])
        for ry in (18, 22, 25):
            c.px(sx, ry, ch[6])

    # Heavy Polished-Brass Corner Reinforcements & Studded Borders
    for cx0 in (5, 40):
        c.rect(cx0, 6, cx0 + 2, 8, ch[6])
        c.rect(cx0, 13, cx0 + 2, 17, ch[6])
        c.rect(cx0, 25, cx0 + 2, 28, ch[5])
        c.px(cx0, 6, ch[7])
        c.px(cx0, 14, ch[7])
    for rx in range(8, 40, 3):
        c.px(rx, 26, ch[5])

    # Ornate Central Brass Hasp Lockplate (x=22..25, y=14..20)
    c.rect(22, 14, 25, 20, ch[6])
    c.rect(22, 14, 24, 16, ch[7])
    c.vline(23, 17, 18, dw[0])  # keyhole

    # Folded Plush Crimson Velvet Shawl Draped Diagonally Across Right Top & Front Edge! (x=27..39, y=6..23)
    c.poly([(28, 6), (37, 6), (39, 14), (27, 14)], mp[2])
    c.poly([(29, 6), (35, 6), (37, 14), (28, 14)], rd[2])
    c.line(30, 7, 31, 13, rd[3])
    c.line(34, 7, 35, 13, mp[1])
    # Front drape of velvet shawl hanging down over trunk clasp rail (y=15..22)
    c.poly([(27, 15), (39, 15), (37, 21), (29, 22)], mp[2])
    c.poly([(29, 15), (36, 15), (35, 20), (30, 21)], rd[2])
    # Gold brocade border & hanging fringe tassels along bottom of shawl
    c.line(29, 22, 37, 21, ch[6])
    for tx, ty in ((29, 23), (31, 23), (33, 23), (35, 22), (37, 22)):
        c.px(tx, ty, ch[7])

    c.outline_silhouette(dw[0], 2, 5, 45, 29)
    c.shadow_under(6, 44, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-bed-man (2x3 = 32x48, Class A)
# Turned-wood dressmaker form fitted with a laced burgundy-and-black Victorian corset gown.
# ---------------------------------------------------------------------------
def make_bed_man() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Turned Walnut Tripod Stand Base peeking under gown hem (y=40..45)
    c.rect(15, 38, 16, 44, dw[2])
    c.line(15, 41, 10, 44, wd[3])
    c.line(15, 42, 10, 45, dw[2])
    c.line(16, 41, 21, 44, dw[2])
    c.line(16, 42, 21, 45, dw[1])
    c.vline(15, 42, 45, fw[2])

    # Turned Walnut Neck Finial & Brass Collar at Top (x=14..17, y=3..8)
    c.vline(15, 3, 7, fw[3])
    c.vline(16, 3, 7, wd[2])
    c.hline(14, 17, 4, wd[3])
    c.hline(14, 17, 7, ch[6])

    # Sculpted Victorian Gown Shoulders & Laced Hourglass Corset Bodice (y=8..21)
    # Tailored shoulders & sweetheart neckline
    c.poly([(11, 9), (20, 9), (19, 15), (12, 15)], kr[2])
    c.poly([(12, 15), (19, 15), (18, 21), (13, 21)], kr[1])
    # Cream lace sweetheart collar trim
    c.hline(12, 19, 9, cr[5])
    c.px(13, 10, wh[6])
    c.px(18, 10, wh[5])
    # Burgundy velvet front stomacher panel with golden criss-cross corset lacing!
    c.poly([(13, 10), (18, 10), (17, 21), (14, 21)], mp[2])
    c.vline(14, 11, 20, rd[2])
    for ly in (11, 13, 15, 17, 19):
        c.hline(15, 16, ly, ch[7])
        c.px(14, ly + 1, ch[5])

    # Voluminous Bell-Shaped Victorian Bustle Skirt (x=5..26, y=21..41)
    # 3/4 Layered black-lace & crimson-velvet draped overskirt swags
    c.poly([(13, 21), (18, 21), (26, 39), (5, 39)], mp[1])
    c.poly([(13, 21), (16, 21), (19, 38), (7, 38)], mp[2])
    # Pleated vertical velvet highlights & shadows
    c.line(13, 22, 8, 38, rd[2])
    c.line(14, 22, 11, 39, rd[3])
    c.line(16, 22, 16, 39, rd[2])
    c.line(18, 22, 23, 38, mp[0])

    # Black satin & lace bustle overskirt swags draped across upper hips (y=21..31)
    c.poly([(12, 21), (19, 21), (23, 29), (18, 27), (15.5, 29), (13, 27), (8, 29)], kr[2])
    c.line(12, 22, 9, 28, kr[4])
    c.line(19, 22, 22, 28, kr[1])
    # Tiny gold ribbon bows pinning bustle swags
    for bx, by in ((9, 29), (15, 29), (22, 29)):
        c.px(bx, by, ch[7])
        c.px(bx + 1, by, ch[5])

    # Elliptical 3/4 Ruffled Black Lace & Gold Hem Flounce at Bottom of Skirt (y=38..41)
    c.hline(6, 25, 39, kr[2])
    for hx in range(6, 26):
        dip = 1 if hx % 2 == 0 else 0
        c.px(hx, 40 + dip, kr[1])
        if hx % 3 == 0:
            c.px(hx, 38, ch[6])

    c.outline_silhouette(dw[0], 4, 2, 27, 46)
    c.shadow_ellipse(16.0, 44.0, 8.5, 2.2, sh)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-bed-crb (2x2 = 32x32, Class B)
# Ornate carved dark-wood rocking cradle draped with sheer cream-and-crimson canopy.
# ---------------------------------------------------------------------------
def make_bed_crb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Curved Mahogany Crescent Rocker Runners at Base (x=4..27, y=26..29)
    c.hline(6, 25, 28, dw[2])
    c.hline(7, 24, 29, dw[1])
    c.hline(7, 24, 27, fw[2])
    c.px(4, 26, fw[3])
    c.px(5, 27, wd[3])
    c.px(27, 26, wd[3])
    c.px(26, 27, dw[2])
    # Rocker support struts
    c.rect(9, 24, 10, 27, dw[1])
    c.rect(21, 24, 22, 27, dw[1])

    # 3/4 Open Crib Interior Bedding Plane (visible top of mattress: x=8..25, y=12..17)
    c.rect(8, 12, 25, 17, mp[2])
    # Tiny cream lace baby pillow on left + quilted crimson baby blanket on right
    c.rect(10, 13, 15, 16, wh[6])
    c.rect(15, 13, 24, 16, rd[2])
    c.hline(15, 24, 13, rd[3])
    c.vline(15, 13, 16, cr[5])  # lace turnover sheet edge

    # Carved Mahogany Boat-Shaped Crib Front Rail & Spindles (x=6..26, y=15..24)
    c.hline(7, 26, 16, fw[3])   # bright 3/4 front top rail
    c.rect(6, 22, 26, 24, dw[1])
    c.hline(7, 25, 22, wd[3])
    # Vertical turned crib spindles with peek-through to crimson bedding behind
    for sx in range(8, 26, 2):
        c.vline(sx, 17, 21, wd[3] if sx < 18 else dw[2])
        if sx + 1 <= 24:
            c.vline(sx + 1, 17, 21, mp[1])
    # Right footboard post + brass finial
    c.rect(25, 12, 26, 24, dw[2])
    c.vline(25, 12, 23, fw[2])
    c.px(25, 11, ch[6])

    # Arched Gothic Hood Canopy on Left Head-End Draped in Sheer Cream Lace & Crimson Trim (x=4..16, y=3..22)
    c.poly([(5, 10), (10, 4), (15, 6), (15, 14), (5, 16)], mp[2])
    c.line(5, 10, 10, 4, fw[3])
    c.line(10, 4, 15, 6, ch[6])
    c.px(10, 2, ch[7])  # golden spire finial atop cradle canopy
    c.px(10, 3, ch[5])
    # Cascading sheer cream lace veil draping down front of hood (x=6..15, y=6..22)
    c.poly([(11, 5), (15, 7), (14, 19), (10, 21), (8, 15)], cr[5])
    c.line(11, 6, 10, 19, wh[6])
    c.line(14, 7, 13, 18, wh[5])
    # Crimson ribbon bow & trim edge along lace drape
    c.line(15, 7, 14, 19, rd[3])
    c.px(11, 5, ch[7])

    c.outline_silhouette(dw[0], 3, 1, 28, 30)
    c.shadow_under(7, 26, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-bed-wsh (2x2 = 32x32, Class B)
# Marble-top mahogany washstand holding floral porcelain pitcher, washbasin, and linen towel.
# ---------------------------------------------------------------------------
def make_bed_wsh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    sn = R["stone"]
    wh = R["white"]
    bl = R["blue"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Recessed back legs + lower 3/4 open mahogany shelf (y=21..27)
    c.rect(8, 19, 9, 26, dw[0])
    c.rect(23, 19, 24, 26, dw[0])
    c.rect(7, 22, 25, 25, dw[2])
    c.rect(8, 22, 24, 24, wd[2])
    c.hline(7, 25, 25, fw[2])
    # Folded spare white towels on lower shelf
    c.rect(10, 21, 16, 23, cr[5])
    c.hline(10, 16, 21, wh[6])

    # Upper mahogany drawer apron & turned front legs (y=15..29)
    c.rect(6, 15, 26, 19, dw[1])
    c.rect(8, 16, 24, 18, dw[2])
    c.hline(8, 24, 16, wd[3])
    c.px(12, 17, ch[6])
    c.px(20, 17, ch[6])
    for lx in (6, 25):
        c.rect(lx, 15, lx + 1, 29, dw[1])
        c.vline(lx, 16, 28, wd[3])
        c.px(lx, 29, ch[5])

    # White Linen Hand-Towel with Crimson Stripe Hanging on Left Brass Towel Bar (x=2..5, y=13..24)
    c.hline(2, 5, 13, ch[6])
    c.rect(3, 14, 5, 23, cr[5])
    c.vline(3, 14, 22, wh[6])
    c.hline(3, 5, 21, rd[3])  # embroidered crimson band
    c.hline(3, 5, 23, wh[6])  # fringe

    # Low Marble Splashback Gallery + 7px 3/4 Veined White-Marble Washstand Top (x=5..27, y=5..14)
    c.rect(6, 5, 26, 8, cr[4])
    c.hline(6, 26, 5, wh[6])
    c.rect(5, 8, 27, 14, cr[5])
    c.hline(5, 27, 8, wh[6])
    c.line(8, 13, 12, 9, sn[4])
    c.line(21, 13, 25, 9, sn[4])
    c.hline(5, 27, 14, cr[3])

    # Wide 3/4 Elliptical Floral Porcelain Washbasin + Tall Ewer Pitcher (cx=16, y=2..12)
    c.ellipse(16.0, 11.2, 6.2, 2.4, cr[4])
    c.ellipse(16.0, 10.6, 5.8, 2.1, wh[6])
    c.ellipse(16.0, 10.7, 4.4, 1.4, cr[4])
    c.px(11, 10, bl[4])
    c.px(20, 10, bl[4])
    # Tall curved floral porcelain water pitcher standing inside basin
    c.ellipse(16.0, 8.2, 2.6, 2.6, wh[6])
    c.vline(18, 7, 9, cr[4])
    c.px(15, 8, bl[3])   # blue floral motif
    c.px(16, 9, bl[4])
    c.rect(15, 4, 17, 6, wh[6])
    c.hline(14, 17, 3, wh[6])  # flared pouring lip
    c.px(16, 3, ch[6])         # gold rim accent
    c.vline(19, 4, 8, wh[5])   # curved porcelain handle
    c.px(18, 4, wh[6])

    c.outline_silhouette(dw[0], 1, 2, 28, 30)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-bed-hgr (2x3 = 32x48, Class A)
# Tall turned ebony coat tree hung with Victorian top hat, opera cape, and silver-tipped cane.
# ---------------------------------------------------------------------------
def make_bed_hgr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    st = R["steel"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Splayed 4-Legged Carved Ebony Tripod/Quad Base + Brass Umbrella Ring (y=35..45)
    c.ellipse_ring(15.5, 36.5, 5.5, 2.0, ch[5], steps=32)
    c.line(15, 39, 9, 44, wd[3])
    c.line(15, 40, 9, 45, dw[2])
    c.line(16, 39, 22, 44, dw[2])
    c.line(16, 40, 22, 45, dw[1])
    c.line(14, 39, 11, 42, dw[1])
    c.line(17, 39, 20, 42, dw[1])

    # Tall Turned Ebony Central Post (x=15..16, y=5..43)
    c.rect(15, 5, 16, 43, dw[1])
    c.vline(15, 5, 42, wd[3])
    for ry in (15, 26, 39):
        c.hline(14, 17, ry, fw[2])
    c.px(15, 4, ch[7])  # top brass spire finial

    # S-Scroll Polished Brass Coat Hooks at Top (y=7..14)
    c.line(14, 11, 10, 8, ch[6])
    c.px(10, 7, ch[7])
    c.line(17, 11, 21, 8, ch[5])
    c.line(14, 14, 11, 13, ch[6])
    c.line(17, 14, 20, 13, ch[5])

    # 1) Draped Victorian Black Opera Cape with Blood-Crimson Satin Lining on Left (x=7..15, y=11..35)
    c.poly([(11, 11), (15, 12), (14, 34), (7, 33), (8, 20)], kr[2])
    c.poly([(11, 11), (13, 12), (10, 32), (8, 32), (9, 19)], kr[3])
    # Parted cape fold revealing gleaming crimson satin inner lining & gold clasp chain!
    c.poly([(12, 14), (14, 15), (14, 33), (11, 34)], mp[2])
    c.vline(12, 16, 32, rd[2])
    c.vline(13, 18, 30, rd[3])
    c.hline(11, 13, 14, ch[7])  # golden collar chain

    # 2) Glossy Black Victorian Silk Top Hat Perched Jauntily on Upper-Right Hook (x=17..25, y=3..11)
    # Tilted 3/4 brim
    c.ellipse(21.0, 9.5, 4.2, 1.6, kr[1])
    c.hline(18, 23, 9, kr[4])
    # Tall silk crown + 3/4 elliptical top + crimson satin hatband
    c.poly([(18, 4), (23, 5), (23, 9), (19, 9)], kr[2])
    c.line(19, 4, 19, 8, kr[5])  # glossy silk specular highlight
    c.hline(19, 23, 8, rd[3])    # crimson hatband
    c.ellipse(20.5, 4.5, 2.5, 1.0, kr[4])

    # 3) Silver-Tipped Ebony Gentleman's Walking Cane Resting in Umbrella Stand on Right (x=18..21, y=24..44)
    c.line(21, 25, 19, 43, dw[2])
    c.line(20, 25, 18, 43, wd[3])
    # Gleaming silver pommel handle & silver ferrule tip
    c.rect(20, 23, 21, 24, st[6])
    c.px(20, 23, wh[6])
    c.px(18, 44, st[6])

    c.outline_silhouette(dw[0], 5, 2, 26, 46)
    c.shadow_ellipse(16.0, 44.5, 8.2, 2.2, sh)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-bed-nst (1x2 = 16x32, Class B)
# Compact carved dark-oak nightstand topped with brass candlestick and open pocket watch.
# ---------------------------------------------------------------------------
def make_bed_nst() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # 3/4 Square Dark-Oak Tabletop Plane (7px deep: x=2..13, y=9..15)
    c.rect(2, 9, 13, 15, wd[2])
    c.rect(3, 10, 12, 14, dw[3])
    c.hline(2, 13, 9, fw[3])
    c.vline(2, 9, 15, fw[2])
    c.hline(2, 13, 16, fw[3])  # front lip

    # Compact Carved Cabinet Body (x=3..12, y=17..29)
    c.rect(3, 17, 12, 27, dw[1])
    c.vline(3, 17, 27, wd[3])
    # Top drawer (y=17..19)
    c.rect(4, 18, 11, 19, dw[2])
    c.hline(7, 8, 18, ch[6])
    # Lower gothic arched cupboard door (y=21..26)
    c.rect(4, 21, 11, 26, dw[2])
    c.rect(5, 22, 10, 25, dw[0])
    c.px(9, 23, ch[6])
    # Carved bracket feet (y=27..29)
    c.rect(3, 27, 5, 29, dw[2])
    c.rect(10, 27, 12, 29, dw[2])

    # 1) Brass Chamberstick + Cream Candle on Back-Left of Tabletop (x=4..7, y=5..12)
    c.hline(4, 7, 12, ch[6])
    c.px(4, 12, ch[7])
    c.vline(5, 6, 11, cr[6])
    c.vline(6, 6, 11, cr[4])
    c.px(5, 6, wh[6])

    # 2) Open Gold Pocket Watch & Trailing Gold Chain on Front-Right (x=8..12, y=11..17)
    c.rect(9, 12, 11, 14, ch[6])
    c.px(10, 13, wh[6])          # white watch dial
    c.hline(9, 11, 11, ch[7])    # hinged open gold lid
    # Fine gold watch chain dangling over front-right lip
    c.px(11, 15, ch[6])
    c.px(12, 16, ch[7])
    c.px(11, 17, ch[5])

    c.outline_silhouette(dw[0], 1, 4, 14, 30)
    c.shadow_under(4, 14, 29, 30, sh)

    # Warm flickering candle flame drawn AFTER outline
    c.px(5, 5, wh[6])
    c.px(5, 4, og[5])
    c.px(6, 4, og[4])
    c.px(5, 3, og[3])

    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-bed-tub (3x2 = 48x32, Class B)
# Deep cream-enamel Victorian clawfoot bathtub gleaming with polished brass faucet fixtures.
# ---------------------------------------------------------------------------
def make_bed_tub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Recessed back brass claw feet (3/4 depth)
    c.rect(12, 24, 13, 26, ch[4])
    c.rect(35, 24, 36, 26, ch[4])

    # Curved Cream-Enamel Bathtub Exterior Belly (x=6..42, y=11..26)
    c.chamfer_rect(6, 13, 42, 25, 3, cr[3])
    c.chamfer_rect(7, 13, 41, 23, 2, cr[5])
    c.hline(9, 39, 16, wh[5])   # glossy porcelain highlight band across front belly
    c.hline(10, 38, 24, cr[2])  # cool moonlit underside belly shade
    c.hline(11, 37, 25, cr[1])

    # 3/4 Open Stadium/Elliptical Rolled Tub Rim & Shimmering Bathwater Interior (x=4..43, y=7..15 -> 9px deep!)
    c.chamfer_rect(4, 7, 43, 15, 3, cr[5])
    c.hline(7, 40, 7, wh[6])
    # Shaded inner porcelain wall + warm crystal bathwater pool
    c.chamfer_rect(6, 8, 41, 13, 2, cr[3])
    c.chamfer_rect(7, 10, 40, 13, 2, gl[4])
    c.hline(9, 37, 11, gl[5])
    c.hline(14, 24, 11, wh[6])  # water surface sparkle
    c.hline(29, 35, 12, gl[6])
    # Rolled front porcelain rim lip (y=14..15)
    c.hline(6, 41, 14, wh[6])
    c.hline(6, 41, 15, cr[4])

    # Draped Plush Crimson Velvet/Terry Bath Towel over Front-Right Rim (x=29..36, y=13..22)
    c.rect(29, 13, 35, 21, mp[2])
    c.rect(30, 13, 34, 20, rd[2])
    c.hline(29, 35, 13, rd[3])
    c.hline(29, 35, 20, ch[6])  # gold towel border stripe
    for tx in (29, 31, 33, 35):
        c.px(tx, 22, cr[5])     # fringe

    # Four Sculpted Brass Lion's-Paw Claw Feet at Front (x=8..10 & x=37..39, y=24..29)
    for fx in (8, 37):
        c.rect(fx, 24, fx + 2, 28, ch[5])
        c.vline(fx, 24, 28, ch[7])
        c.hline(fx - 1, fx + 2, 29, ch[6])
        c.px(fx - 1, 29, ch[7])

    # Tall Polished-Brass Victorian Telephone Mixer Faucet & Standpipes at Left End (x=4..10, y=3..14)
    c.vline(5, 5, 25, ch[6])    # exterior brass supply standpipe
    c.vline(6, 5, 12, ch[7])
    c.hline(5, 9, 5, ch[7])     # arched brass spout & handheld shower cradle
    c.hline(6, 10, 6, ch[6])
    c.px(10, 7, ch[5])          # faucet nozzle over water
    c.px(10, 9, gl[6])          # falling water droplet!
    c.px(4, 4, wh[6])           # white porcelain hot/cold handles
    c.px(7, 3, wh[6])

    c.outline_silhouette(kr[0], 2, 2, 45, 30)
    c.shadow_under(8, 43, 28, 30, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-bed-can", 4, 4, "Class A", make_bed_can),
    ("gm-w01-bed-van", 3, 3, "Class A", make_bed_van),
    ("gm-w01-bed-wdr", 3, 4, "Class A", make_bed_wdr),
    ("gm-w01-bed-chs", 3, 2, "Class B", make_bed_chs),
    ("gm-w01-bed-man", 2, 3, "Class A", make_bed_man),
    ("gm-w01-bed-crb", 2, 2, "Class B", make_bed_crb),
    ("gm-w01-bed-wsh", 2, 2, "Class B", make_bed_wsh),
    ("gm-w01-bed-hgr", 2, 3, "Class A", make_bed_hgr),
    ("gm-w01-bed-nst", 1, 2, "Class B", make_bed_nst),
    ("gm-w01-bed-tub", 3, 2, "Class B", make_bed_tub),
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
        "GM01 Victorian Gothic Manor - Batch gm01_b04 Noble Bedchamber (4x QA | gothic-manor.json)",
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

    verify_against_catalog("gm01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
