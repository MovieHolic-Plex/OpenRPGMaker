#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b01.

Slug: gm01_victorian_manor_salon / Batch: gm01_b01
Title: 대연회장 진홍 만찬 식탁·은촛대·포도주 장식장·집사 카트 (10)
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
# 1. gm-w01-din-tbl (5x2 = 80x32, Class B)
# Long ebony gothic banquet table draped with crimson velvet runner, silver platters, and goblets.
# ---------------------------------------------------------------------------
def make_din_tbl() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Recessed back legs (3/4 depth offset, darker)
    for lx in (11, 29, 49, 66):
        c.rect(lx, 21, lx + 2, 26, dw[0])
        c.vline(lx + 1, 21, 25, dw[1])

    # Carved gothic front apron with pointed trefoil arches (y=17..22)
    c.rect(6, 17, 73, 22, dw[1])
    c.hline(6, 73, 17, dw[0])  # eave shadow under table lip
    c.hline(6, 73, 22, dw[0])
    for ax in range(12, 68, 9):
        c.rect(ax, 18, ax + 5, 21, dw[2])
        c.hline(ax + 1, ax + 4, 18, wd[3])
        c.px(ax + 2, 19, dw[0])
        c.px(ax + 3, 19, dw[0])
        c.hline(ax + 1, ax + 4, 20, dw[0])

    # Heavy turned ebony front legs (4 pillars) + stretcher rail
    c.hline(9, 70, 26, dw[2])
    c.hline(9, 70, 27, dw[0])
    for lx in (6, 25, 51, 70):
        c.rect(lx, 18, lx + 3, 29, dw[1])
        c.vline(lx + 1, 18, 28, wd[3])
        c.vline(lx + 2, 18, 28, dw[2])
        # Turned rings
        for ry in (20, 24, 28):
            c.hline(lx, lx + 3, ry, wd[4])
            c.px(lx + 3, ry, dw[2])

    # Wide parallel rectangular 3/4 table top plane (x=3..76, y=4..16 -> 13px top + 2px front bevel)
    c.rect(3, 4, 76, 16, dw[2])
    c.rect(5, 5, 74, 14, wd[2])
    # Top-left lit bevel molding
    c.hline(3, 76, 4, wd[4])
    c.vline(3, 4, 15, wd[3])
    # Subtle mahogany plank grain lines
    for py in (7, 10, 13):
        c.hline(6, 73, py, dw[3])
    for gx in (18, 36, 55, 66):
        c.hline(gx, gx + 5, 6, wd[3])
        c.hline(gx - 4, gx + 2, 12, wd[3])
    # Front molded edge lip (y=15..16)
    c.hline(3, 76, 15, fw[2])
    c.hline(3, 76, 16, dw[3])

    # Plush crimson velvet banquet runner across table length + front & end overhangs
    c.rect(3, 7, 76, 12, mp[2])
    c.hline(4, 75, 8, rd[2])
    c.hline(4, 75, 9, rd[3])
    c.hline(4, 75, 11, mp[1])
    # Gold brocade border lines along runner
    for rx in range(5, 75, 2):
        c.px(rx, 7, ch[6])
        c.px(rx + 1, 12, ch[5])
    # Left & right end velvet drapes hanging over table edge
    c.rect(2, 8, 4, 20, mp[1])
    c.vline(3, 8, 19, rd[2])
    c.hline(2, 4, 20, ch[6])
    c.rect(75, 8, 77, 20, mp[0])
    c.vline(76, 8, 19, mp[2])
    c.hline(75, 77, 20, ch[5])

    # Central front banner drape with gold crest & tassels (x=35..44, y=15..24)
    c.rect(35, 15, 44, 22, mp[2])
    c.rect(36, 16, 43, 21, rd[2])
    c.vline(35, 15, 22, ch[6])
    c.vline(44, 15, 22, ch[5])
    c.hline(36, 43, 23, mp[1])
    for tx in (36, 38, 41, 43):
        c.px(tx, 24, ch[7])
    # Gold diamond emblem on front banner
    c.px(39, 18, ch[7])
    c.px(40, 18, ch[6])
    c.px(38, 19, ch[6])
    c.px(41, 19, ch[5])
    c.px(39, 20, ch[6])
    c.px(40, 20, ch[5])

    # Banquet feast tableware on 3/4 top plane:
    # Centerpiece silver platter + roast cloche dome (x=34..45, y=5..12)
    c.ellipse(39.5, 9.5, 6.5, 2.8, st[3])
    c.ellipse(39.5, 9.2, 5.2, 2.0, st[5])
    # Domed silver cloche
    c.ellipse(39.5, 7.8, 4.2, 2.6, st[4])
    c.ellipse(38.5, 7.0, 2.5, 1.6, st[6])
    c.px(38, 6, wh[6])
    c.px(39, 5, ch[6])  # gold finial knob

    # Four silver place plates + cutlery along front & back edges
    for px_c in (14, 26, 53, 65):
        # Front place setting
        c.ellipse(px_c, 12.5, 3.2, 1.6, st[5])
        c.ellipse(px_c, 12.5, 2.0, 1.0, wh[4])
        c.vline(px_c - 4, 11, 13, st[4])
        c.vline(px_c + 4, 11, 13, st[4])
        # Back place setting
        c.ellipse(px_c, 6.2, 2.8, 1.3, st[4])
        c.ellipse(px_c, 6.2, 1.7, 0.8, st[6])

    # Ruby wine goblets (silver stem, ruby bowl)
    for gx, gy in ((20, 8), (31, 11), (48, 8), (59, 11)):
        c.hline(gx - 1, gx + 1, gy + 2, st[4])
        c.px(gx, gy + 1, st[5])
        c.hline(gx - 1, gx + 1, gy, st[5])
        c.hline(gx - 1, gx + 1, gy - 1, rd[3])
        c.px(gx - 1, gy - 1, wh[5])

    # Twin silver banquet candlesticks at x=21 & x=58
    for cx_s in (21, 58):
        c.hline(cx_s - 1, cx_s + 1, 10, st[3])
        c.px(cx_s, 9, st[5])
        c.px(cx_s, 8, st[6])
        c.vline(cx_s, 5, 7, cr[5])

    c.outline_silhouette(dw[0], 1, 3, 78, 30)

    # Ground shadow bottom-right (after outline so shadow sits cleanly on floor)
    c.shadow_under(8, 77, 29, 30, sh)
    for lx in (6, 25, 51, 70):
        c.shadow_under(lx + 1, lx + 5, 29, 30, sh)

    # Warm flickering candle flames drawn AFTER outline so no dark shell wraps the glow
    for cx_s in (21, 58):
        c.px(cx_s, 4, og[4])
        c.px(cx_s, 3, og[5])
        c.px(cx_s, 4, wh[6])
        c.px(cx_s + 1, 4, og[3])

    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-din-chr (2x2 = 32x32, Class B)
# Tall carved mahogany dining chair with pointed gothic arch back and crimson cushion.
# ---------------------------------------------------------------------------
def make_din_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Recessed back legs visible slightly higher/darker for 3/4 depth
    c.rect(10, 23, 11, 27, dw[0])
    c.rect(20, 23, 21, 27, dw[0])
    c.hline(11, 20, 25, dw[1])

    # Tall pointed Gothic arch backrest posts (x=8..23, y=2..18)
    c.rect(8, 4, 10, 18, dw[1])
    c.vline(9, 4, 17, wd[3])
    c.rect(21, 4, 23, 18, dw[1])
    c.vline(22, 4, 17, wd[2])
    # Spire finials on outer posts
    c.px(9, 2, wd[4])
    c.hline(8, 10, 3, ch[5])
    c.px(22, 2, wd[3])
    c.hline(21, 23, 3, ch[4])

    # Pointed Gothic arch cresting (y=2..8)
    c.poly([(10, 7), (15.5, 2), (21, 7), (21, 17), (10, 17)], dw[2])
    c.line(10, 6, 15, 2, wd[4])
    c.line(16, 2, 21, 6, wd[2])
    c.px(15, 1, ch[6])
    c.px(16, 1, ch[5])

    # Inner tufted crimson velvet backrest pad (x=11..20, y=6..16)
    c.poly([(11, 8), (15.5, 4.5), (20, 8), (20, 16), (11, 16)], mp[1])
    c.poly([(12, 8.5), (15.5, 5.5), (19, 8.5), (19, 15), (12, 15)], rd[2])
    # Diamond tufting & gold buttons
    for bx, by in ((14, 9), (17, 9), (15, 12), (13, 14), (18, 14)):
        c.px(bx, by, mp[0])
        c.px(bx, by - 1, rd[3])
    c.px(15, 7, ch[6])

    # 3/4 Seat Cushion Top Plane (6px deep: y=17..22, x=7..24)
    c.rect(7, 17, 24, 22, dw[2])
    c.rect(8, 17, 23, 21, mp[2])
    c.rect(9, 18, 22, 20, rd[2])
    c.hline(9, 21, 18, rd[3])  # top-left plush sheen
    c.px(13, 19, mp[1])
    c.px(18, 19, mp[1])

    # Carved mahogany front seat rail with brass studs (y=22..24)
    c.rect(7, 22, 24, 24, dw[1])
    c.hline(7, 24, 22, fw[2])
    for sx in range(9, 24, 3):
        c.px(sx, 23, ch[6])

    # Front carved legs (y=25..29) + front stretcher
    c.rect(8, 25, 10, 29, dw[1])
    c.vline(9, 25, 28, wd[3])
    c.hline(8, 10, 27, fw[2])
    c.rect(21, 25, 23, 29, dw[1])
    c.vline(22, 25, 28, wd[2])
    c.hline(21, 23, 27, wd[3])
    c.hline(10, 21, 27, dw[2])

    c.outline_silhouette(dw[0], 6, 1, 25, 30)
    c.shadow_under(9, 25, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-din-buf (4x2 = 64x32, Class B)
# Ornate dark-oak buffet sideboard displaying silver tea service, ruby wine decanters, and mirror.
# ---------------------------------------------------------------------------
def make_din_buf() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    st = R["steel"]
    wh = R["white"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Low carved gothic mirror gallery back-rail (y=2..8, x=6..57)
    c.rect(6, 3, 57, 8, dw[1])
    c.hline(6, 57, 3, wd[3])
    # Central arched crest
    c.rect(24, 2, 39, 4, dw[2])
    c.hline(26, 37, 1, wd[4])
    c.px(31, 1, ch[6])
    c.px(32, 1, ch[5])
    # Beveled low mirror strip (x=9..54, y=4..7)
    c.rect(9, 4, 54, 7, gl[2])
    c.hline(9, 54, 4, gl[1])
    # Diagonal mirror reflections
    for rx in (14, 28, 44):
        c.line(rx, 7, rx + 3, 4, gl[4])
        c.line(rx + 1, 7, rx + 4, 4, gl[5])
    # Mirror mullions
    c.vline(23, 3, 8, dw[2])
    c.vline(40, 3, 8, dw[2])

    # Deep 3/4 Counter Top Slab (6px top plane: y=8..13, x=4..59)
    c.rect(4, 8, 59, 13, wd[2])
    c.hline(4, 59, 8, fw[3])
    c.vline(4, 8, 13, fw[2])
    c.rect(6, 9, 57, 12, dw[3])
    # Marble/linen inlay runner in center of sideboard top
    c.rect(9, 9, 54, 12, wd[2])
    # Front counter lip (y=14) + eave shadow (y=15)
    c.hline(4, 59, 14, fw[3])
    c.hline(4, 59, 15, dw[0])

    # Front Cabinet Body (x=5..58, y=16..28)
    c.rect(5, 16, 58, 28, dw[1])
    # Top row: 3 silverware drawers (y=16..19)
    for dx0, dx1 in ((8, 21), (24, 39), (42, 55)):
        c.rect(dx0, 16, dx1, 19, dw[2])
        c.hline(dx0, dx1, 16, wd[3])
        mid = (dx0 + dx1) // 2
        c.hline(mid - 1, mid + 1, 18, ch[6])
    c.hline(5, 58, 20, dw[0])

    # Lower row: 4 gothic pointed-arch cupboard doors (y=21..27)
    for bx0, bx1 in ((7, 18), (20, 31), (32, 43), (45, 56)):
        c.rect(bx0, 21, bx1, 27, dw[2])
        c.frame(bx0, 21, bx1, 27, wd[2])
        # Recessed gothic arch inside door
        mx = (bx0 + bx1) // 2
        c.rect(bx0 + 2, 23, bx1 - 2, 26, dw[0])
        c.hline(mx - 1, mx + 1, 22, dw[0])
        c.px(bx1 - 2, 24, ch[6])

    # Carved bracket feet (y=28..29)
    for fx in (5, 21, 41, 55):
        c.rect(fx, 28, fx + 3, 29, dw[2])
        c.hline(fx, fx + 2, 28, wd[3])

    # Display objects sitting on the 3/4 counter plane:
    # Left: Silver tea tray + tall Victorian teapot + creamer + sugar bowl (x=9..23, y=5..12)
    c.ellipse(16, 11, 7, 1.8, st[4])
    c.ellipse(16, 11, 5.5, 1.2, st[6])
    # Silver teapot
    c.ellipse(14, 9, 2.6, 2.4, st[5])
    c.px(13, 8, wh[6])
    c.px(14, 6, ch[6])  # finial
    c.line(11, 9, 10, 7, st[5])  # spout
    c.vline(17, 8, 10, st[3])  # handle
    # Sugar bowl & creamer
    c.rect(19, 9, 21, 11, st[5])
    c.px(20, 8, wh[5])

    # Center: Silver fruit compote dish with dark plums/grapes (x=28..35, y=7..12)
    c.hline(30, 33, 12, st[4])
    c.vline(31, 10, 11, st[5])
    c.ellipse(31.5, 9, 3.8, 1.4, st[6])
    c.px(30, 8, mp[3])
    c.px(31, 8, rd[3])
    c.px(32, 8, mp[2])
    c.px(33, 8, rd[2])

    # Right: Twin crystal ruby wine decanters & stemmed goblets (x=42..54, y=4..12)
    for cx_d, top_y in ((45, 4), (50, 5)):
        c.ellipse(cx_d, 10, 2.3, 2.0, mp[2])
        c.ellipse(cx_d - 0.4, 9.8, 1.4, 1.3, rd[3])
        c.px(cx_d - 1, 9, rd[4])
        c.vline(cx_d, top_y + 2, 8, gl[5])
        c.px(cx_d, top_y + 1, wh[6])  # crystal stopper
    # Two stemmed glasses
    for gx in (42, 54):
        c.px(gx, 12, st[5])
        c.px(gx, 11, gl[4])
        c.px(gx, 10, rd[3])

    c.outline_silhouette(dw[0], 3, 0, 60, 30)
    c.shadow_under(6, 60, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-din-cnd (1x3 = 16x48, Class A)
# Tall gleaming silver five-branch floor candelabrum dripping pale wax from flickering candles.
# ---------------------------------------------------------------------------
def make_din_cnd() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    ch = R["cha"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Heavy 3/4 elliptical tiered silver pedestal base (y=39..45, ≥5px ellipse cap)
    c.ellipse(7.5, 42.5, 5.8, 2.6, st[2])
    c.ellipse(7.5, 41.8, 5.2, 2.2, st[4])
    c.ellipse(7.2, 41.2, 3.8, 1.5, st[6])
    c.px(5, 41, wh[6])
    # Claw feet accents
    c.px(2, 44, st[4])
    c.px(7, 45, st[5])
    c.px(13, 44, st[3])

    # Fluted gleaming silver vertical shaft (x=6..9, y=18..40)
    c.rect(7, 18, 8, 40, st[3])
    c.vline(7, 18, 40, st[5])
    c.vline(6, 28, 39, st[4])
    # Ornate silver knops / rings along shaft
    for ky in (22, 29, 36):
        c.hline(6, 9, ky, st[5])
        c.px(6, ky, wh[5])
        c.px(9, ky, st[2])
        c.hline(6, 9, ky + 1, st[2])

    # Sweeping S-scroll silver branches for 5 candles arranged in 3/4 crown
    # Outer left (x=2, bobeche y=16), inner left (x=5, y=13), center (x=8, y=11), inner right (x=10, y=14), outer right (x=13, y=16)
    c.line(7, 21, 3, 19, st[4])
    c.line(3, 19, 2, 16, st[5])
    c.line(8, 21, 12, 19, st[3])
    c.line(12, 19, 13, 16, st[4])
    c.line(7, 19, 5, 14, st[5])
    c.line(8, 19, 10, 15, st[4])
    # Scroll filigree curls under arms
    c.px(4, 21, st[5])
    c.px(11, 21, st[3])

    branches = [
        (2, 16, 4),   # outer left
        (5, 13, 4),   # back-left
        (8, 11, 5),   # central tall
        (10, 14, 4),  # front-right
        (13, 16, 4),  # outer right
    ]
    for bx, by, ch_len in branches:
        # Silver drip-pan bobeche
        c.hline(bx - 1, bx + 1, by, st[5])
        c.px(bx - 1, by, wh[5])
        c.px(bx, by + 1, st[3])
        # Pale cream wax candle + wax drip
        c.vline(bx, by - ch_len, by - 1, cr[5])
        if bx in (2, 8):
            c.px(bx - 1, by - 2, cr[6])  # dripping wax bead
        c.px(bx, by - ch_len, wh[6])

    c.outline_silhouette(st[0], 0, 4, 15, 46)
    c.shadow_ellipse(8.5, 44.5, 6.2, 2.2, sh)

    # Warm flickering candle flames drawn AFTER outline
    for bx, by, ch_len in branches:
        fy = by - ch_len - 1
        c.px(bx, fy, wh[6])
        c.px(bx, fy - 1, og[5])
        c.px(bx, fy - 2, og[3])
        if bx == 8:
            c.px(bx - 1, fy - 1, og[4])
            c.px(bx, fy - 3, og[2])
        else:
            c.px(bx, fy - 1, ch[7])

    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-din-crt (2x2 = 32x32, Class B)
# Rolling dark-wood butler serving trolley carrying silver cloche dome and crimson wine bottle.
# ---------------------------------------------------------------------------
def make_din_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    st = R["steel"]
    wh = R["white"]
    mp = R["maple"]
    rd = R["red"]
    fl = R["foliage"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Rear caster wheels (3/4 depth offset: higher & darker)
    for wx in (10, 23):
        c.ellipse(wx, 25.5, 1.8, 1.8, dw[0])
        c.px(wx, 25, ch[4])

    # Lower mahogany shelf plane (3/4 visible top: x=7..26, y=19..24)
    c.rect(7, 19, 26, 24, dw[2])
    c.rect(8, 19, 25, 22, wd[2])
    c.hline(7, 26, 23, fw[2])
    c.hline(7, 26, 24, dw[0])
    # Stacked white porcelain plates & folded crimson napkin on lower shelf
    c.ellipse(13, 20.5, 3.2, 1.4, wh[4])
    c.ellipse(13, 19.8, 3.0, 1.2, wh[6])
    c.rect(19, 19, 23, 21, mp[2])
    c.hline(19, 22, 19, rd[3])

    # Turned corner posts (front & back pairs)
    c.vline(9, 15, 23, dw[1])
    c.vline(24, 15, 23, dw[1])

    # Brass push-handle on left (x=3..6, y=9..14)
    c.hline(3, 6, 10, ch[6])
    c.hline(3, 6, 13, ch[4])
    c.vline(3, 10, 13, ch[7])

    # Upper Serving Tray Top Plane (x=6..27, y=8..14 -> 7px deep 3/4 tray!)
    c.rect(6, 8, 27, 14, wd[2])
    c.rect(7, 9, 26, 13, dw[3])
    c.hline(6, 27, 8, fw[3])
    # Brass gallery rail around upper tray
    c.hline(6, 27, 7, ch[6])
    c.vline(6, 7, 13, ch[6])
    c.vline(27, 7, 13, ch[5])
    # Front tray molding (y=14..15)
    c.hline(6, 27, 14, fw[2])
    c.hline(6, 27, 15, dw[1])

    # Front corner legs down to wheels
    c.rect(6, 14, 7, 26, dw[1])
    c.vline(6, 15, 25, wd[3])
    c.rect(25, 14, 26, 26, dw[1])
    c.vline(25, 15, 25, wd[2])

    # Front spoked brass wheels (y=26..29)
    for wx in (7, 25):
        c.ellipse(wx, 27.5, 2.3, 2.3, ch[4])
        c.ellipse_ring(wx, 27.5, 2.0, 2.0, ch[6], steps=24)
        c.px(wx, 27, ch[7])

    # Silver cloche dome & platter on upper tray (x=8..19, y=4..12)
    c.ellipse(13.5, 11.2, 5.2, 1.8, st[4])
    c.ellipse(13.5, 10.8, 4.4, 1.3, st[6])
    c.ellipse(13.5, 8.8, 4.0, 3.0, st[4])
    c.ellipse(12.5, 7.8, 2.4, 1.8, st[6])
    c.px(12, 7, wh[6])
    c.px(11, 8, wh[6])
    c.px(13, 5, ch[7])  # brass finial on cloche

    # Dark green vintage wine bottle with crimson wax seal + goblet (x=21..25, y=3..12)
    c.rect(21, 7, 23, 12, fl[1])
    c.vline(21, 7, 11, fl[3])
    c.vline(22, 4, 6, fl[1])
    c.hline(21, 23, 9, cr[5])  # vintage paper label
    c.px(22, 9, rd[2])
    c.vline(22, 3, 4, rd[3])  # crimson wax seal

    c.outline_silhouette(dw[0], 2, 2, 29, 30)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-din-wnc (3x3 = 48x48, Class A)
# Tall dark mahogany wine cabinet latticed with vintage crimson-sealed bottles.
# ---------------------------------------------------------------------------
def make_din_wnc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    fl = R["foliage"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Class A 3/4 Top Plane (6px horizontal slab: x=4..43, y=3..8)
    c.rect(4, 3, 43, 8, wd[2])
    c.rect(6, 4, 41, 7, dw[3])
    c.hline(4, 43, 3, fw[3])
    c.vline(4, 3, 8, fw[2])
    # Stepped gothic cornice front lip (y=9) + dentil molding & eave shadow (y=10..11)
    c.hline(3, 44, 9, fw[3])
    c.hline(4, 43, 10, dw[2])
    for dx in range(6, 42, 3):
        c.px(dx, 10, wd[4])
    c.hline(5, 42, 11, dw[0])

    # Main Cabinet Body (x=5..42, y=12..43)
    c.rect(5, 12, 42, 43, dw[1])
    # Outer fluted pilasters (x=5..7, x=40..42) and center mullion (x=23..24)
    c.vline(6, 12, 42, wd[3])
    c.vline(41, 12, 42, wd[2])
    c.rect(23, 12, 24, 32, dw[2])
    c.vline(23, 13, 31, wd[3])

    # Twin Gothic Arched Wine Lattice Bays (left: x=8..22, right: x=25..39, y=13..31)
    for bx0, bx1 in ((8, 22), (25, 39)):
        c.rect(bx0, 15, bx1, 31, dw[0])
        # Pointed arch header
        mx = (bx0 + bx1) // 2
        c.hline(bx0 + 2, bx1 - 2, 14, dw[0])
        c.hline(mx - 2, mx + 2, 13, dw[0])
        c.line(bx0, 16, mx, 13, wd[3])
        c.line(mx, 13, bx1, 16, wd[2])

        # Diagonal mahogany lattice strips
        for d in range(-12, 18, 5):
            for y in range(15, 32):
                lx1 = bx0 + ((y - 15) + d)
                lx2 = bx1 - ((y - 15) + d)
                if bx0 <= lx1 <= bx1:
                    c.px(lx1, y, wd[2])
                if bx0 <= lx2 <= bx1:
                    c.px(lx2, y, dw[3])

        # Protruding vintage bottle shoulders & crimson wax seals nestled in diamond slots
        rows_y = [17, 21, 25, 29]
        for r_idx, ry in enumerate(rows_y):
            xs = [bx0 + 3, bx0 + 7, bx0 + 11] if r_idx % 2 == 0 else [bx0 + 5, bx0 + 9]
            for wx in xs:
                # Dark green/ebony glass bottle shoulder
                c.rect(wx - 1, ry - 1, wx + 1, ry + 1, fl[0])
                c.px(wx - 1, ry - 1, fl[2])
                # Protruding crimson wax-sealed cork tip + glint
                c.px(wx, ry, rd[3])
                c.px(wx, ry - 1, rd[4])
                if (wx + ry) % 3 == 0:
                    c.px(wx + 1, ry, ch[6])  # gold foil vintage reserve

    # Mid waist rail + 2 sommelier drawers (y=32..36)
    c.hline(5, 42, 32, fw[2])
    c.hline(5, 42, 33, dw[0])
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 34, dx1, 36, dw[2])
        c.hline(dx0, dx1, 34, wd[3])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 35, ch[6])

    # Lower double doors for magnum decanters (y=37..42)
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 38, dx1, 42, dw[2])
        c.rect(dx0 + 2, 39, dx1 - 2, 41, dw[0])
        c.hline(dx0 + 1, dx1 - 1, 38, wd[3])
    c.px(21, 40, ch[6])
    c.px(26, 40, ch[6])

    # Heavy carved bracket plinth feet (y=43..45)
    c.hline(4, 43, 43, wd[3])
    c.rect(4, 44, 9, 45, dw[2])
    c.rect(38, 44, 43, 45, dw[2])
    c.px(23, 44, st[4])

    c.outline_silhouette(dw[0], 2, 2, 45, 46)
    c.shadow_under(6, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-din-fnt (2x3 = 32x48, Class A)
# Ornate tiered silver banquet fountain cascading deep ruby vintage wine into chalice bowl.
# ---------------------------------------------------------------------------
def make_din_fnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["steel"]
    wh = R["white"]
    mp = R["maple"]
    rd = R["red"]
    pk = R["pink"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Stepped circular silver pedestal base (y=39..45, elliptical 3/4 foot)
    c.ellipse(15.5, 42.5, 9.5, 3.2, st[2])
    c.ellipse(15.5, 41.8, 8.5, 2.6, st[4])
    c.ellipse(15.0, 41.2, 6.5, 1.8, st[6])
    c.hline(11, 16, 41, wh[5])
    # Fluted lower stem (y=34..40)
    c.rect(13, 35, 18, 40, st[3])
    c.vline(14, 35, 40, st[5])
    c.vline(15, 35, 40, wh[5])
    c.hline(12, 19, 38, st[5])

    # Lower Grand Chalice Basin (cx=15.5, cy=28.5, rx=12.5, ry=5.0 -> 10px tall 3/4 ellipse!)
    # Bowl underside
    c.ellipse(15.5, 31.0, 11.5, 5.2, st[3])
    c.ellipse(14.5, 31.0, 8.5, 4.2, st[5])
    # Fluted ribs on lower bowl exterior
    for fx in (7, 10, 13, 16, 19, 22, 24):
        c.vline(fx, 31, 34, st[2] if fx > 16 else st[6])
    # Rim & deep ruby wine pool inside lower basin
    c.ellipse(15.5, 28.0, 12.8, 5.0, st[5])
    c.ellipse(15.5, 28.0, 11.2, 4.0, mp[1])
    c.ellipse(15.5, 28.2, 9.8, 3.2, rd[2])
    # Rippling wine rings
    c.ellipse_ring(15.5, 28.2, 7.5, 2.3, rd[4], steps=40)
    c.ellipse_ring(15.5, 28.2, 4.5, 1.4, pk[4], steps=28)
    # Bright top-left silver rim highlight
    for hx in range(6, 18):
        c.px(hx, 23 if hx > 11 else 24, wh[6])

    # Central silver column rising from lower pool (x=14..17, y=20..28)
    c.rect(14, 20, 17, 28, st[3])
    c.vline(14, 20, 28, st[6])
    c.vline(15, 20, 28, wh[5])

    # Middle Tier Basin (cx=15.5, cy=17.5, rx=8.5, ry=3.5 -> 7px 3/4 ellipse)
    c.ellipse(15.5, 19.2, 7.8, 3.5, st[3])
    c.ellipse(15.5, 17.2, 8.6, 3.4, st[6])
    c.ellipse(15.5, 17.3, 7.2, 2.5, mp[2])
    c.ellipse(15.5, 17.4, 5.5, 1.8, rd[3])

    # Cascading ruby wine streams from middle basin into lower basin!
    for sx, sy0, sy1 in ((8, 19, 27), (11, 20, 28), (15, 20, 29), (20, 20, 28), (23, 19, 27)):
        c.vline(sx, sy0, sy1, rd[2])
        c.vline(sx, sy0 + 1, sy1 - 1, rd[4] if sx <= 15 else mp[3])
        c.px(sx, sy1, pk[4])  # splash foam droplet

    # Upper silver neck + Top Crown Chalice (cx=15.5, cy=9.0, rx=5.2, ry=2.3)
    c.rect(14, 11, 17, 17, st[4])
    c.vline(15, 11, 17, wh[5])
    c.ellipse(15.5, 10.2, 4.8, 2.4, st[3])
    c.ellipse(15.5, 8.8, 5.4, 2.2, st[6])
    c.ellipse(15.5, 8.9, 4.0, 1.5, rd[2])
    # Wine streams from top tier to middle tier
    for sx in (11, 14, 17, 20):
        c.vline(sx, 10, 16, rd[3])
        c.px(sx, 16, pk[4])

    # Gilded gargoyle/rose finial spout & bubbling ruby crown at top (y=4..8)
    c.vline(15, 5, 8, ch[6])
    c.vline(16, 5, 8, ch[5])
    c.px(15, 4, ch[7])
    c.px(14, 6, rd[4])
    c.px(17, 6, rd[3])
    c.px(13, 7, rd[3])
    c.px(18, 7, rd[2])

    c.outline_silhouette(st[0], 1, 3, 30, 46)
    c.shadow_ellipse(16.5, 43.8, 10.2, 3.0, sh)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-din-scr (3x3 = 48x48, Class A)
# Three-panel carved ebony folding screen inlaid with crimson damask silk.
# ---------------------------------------------------------------------------
def make_din_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ak = R["aka"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Zig-zag 3/4 folding geometry:
    # Panel 1 (left, x=5..17): angled from back-left (y_top=5, y_bot=41) to front hinge (y_top=8, y_bot=44)
    # Panel 2 (mid, x=18..30): recessed back from front hinge (y=8..44) to back hinge (y=5..41)
    # Panel 3 (right, x=31..43): angled forward from back hinge (y=5..41) to front-right (y=8..44)
    panels = [
        (5, 17, 5, 8, True),    # left panel (lit front-left)
        (18, 30, 8, 5, False),  # center panel (angled into shadow)
        (31, 43, 5, 8, True),   # right panel (angled forward)
    ]

    for x0, x1, yt0, yt1, is_lit in panels:
        w_span = max(1, x1 - x0)
        frame_col = dw[2] if is_lit else dw[1]
        top_edge_col = fw[3] if is_lit else wd[3]
        silk_base = mp[2] if is_lit else mp[1]
        silk_hi = rd[2] if is_lit else mp[2]
        silk_pat = ak[4] if is_lit else rd[2]

        for x in range(x0, x1 + 1):
            t = (x - x0) / w_span
            yt = int(round(yt0 + (yt1 - yt0) * t))
            yb = yt + 35

            # Visible 2px 3/4 top thickness bevel of the carved ebony panel
            c.px(x, yt, top_edge_col)
            c.px(x, yt + 1, wd[3] if is_lit else dw[2])

            # Outer ebony stiles or interior rails
            is_stile = (x <= x0 + 1) or (x >= x1 - 1)
            if is_stile:
                c.vline(x, yt + 2, yb + 2, frame_col)
                if x == x0:
                    c.vline(x, yt + 2, yb + 1, wd[3] if is_lit else dw[2])
            else:
                # Top carved gothic arch crest rail
                c.vline(x, yt + 2, yt + 5, frame_col)
                # Pointed gothic arch cutout in upper silk
                arch_dip = abs(x - (x0 + x1) // 2) // 2
                silk_y0 = yt + 5 + arch_dip
                silk_y1 = yb - 7
                c.vline(x, silk_y0, silk_y1, silk_base)
                # Upper-left plush sheen on silk
                if x < (x0 + x1) // 2:
                    c.vline(x, silk_y0 + 1, silk_y0 + 8, silk_hi)

                # Damask brocade diamond & fleur-de-lis motif inside silk
                rx = x - (x0 + 2)
                for sy in range(silk_y0 + 2, silk_y1 - 1):
                    ry = sy - silk_y0
                    if (rx + ry) % 6 == 0 and (rx - ry) % 6 == 0:
                        c.px(x, sy, ch[6] if is_lit else ch[5])
                        c.px(x, sy - 1, silk_pat)
                        c.px(x, sy + 1, silk_pat)
                    elif (rx + ry) % 6 == 3 and 1 < rx < (w_span - 3):
                        c.px(x, sy, silk_pat)

                # Waist rail + carved ebony kick-panel at bottom
                c.px(x, yb - 6, top_edge_col)
                c.vline(x, yb - 5, yb, frame_col)
                if (x0 + 3) <= x <= (x1 - 3):
                    c.vline(x, yb - 4, yb - 2, dw[0])

        # Gothic spire finials atop outer stiles & panel peaks
        mx = (x0 + x1) // 2
        myt = int(round((yt0 + yt1) / 2.0))
        c.px(mx, myt - 1, ch[6] if is_lit else ch[5])
        c.px(mx, myt - 2, wd[4])

    # Brass hinges joining panels at x=17..18 and x=30..31
    for hx, hy_base in ((17, 8), (30, 5)):
        for dy in (6, 17, 28):
            c.hline(hx, hx + 1, hy_base + dy, ch[6])
            c.px(hx, hy_base + dy + 1, ch[4])

    c.outline_silhouette(dw[0], 3, 1, 45, 46)
    # Zig-zag ground shadow matching folded base
    c.shadow_under(6, 19, 43, 46, sh)
    c.shadow_under(19, 32, 41, 44, sh)
    c.shadow_under(32, 45, 43, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-din-urn (1x2 = 16x32, Class A)
# Fluted pedestal silver champagne cooler chilling a dark gothic wine bottle.
# ---------------------------------------------------------------------------
def make_din_urn() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    st = R["steel"]
    wh = R["white"]
    gl = R["glass"]
    fl = R["foliage"]
    rd = R["red"]
    ch = R["cha"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Elliptical 3/4 silver pedestal base (y=25..29)
    c.ellipse(7.5, 27.5, 5.2, 2.2, st[2])
    c.ellipse(7.5, 27.0, 4.5, 1.8, st[5])
    c.hline(5, 8, 26, wh[5])

    # Baluster silver pedestal stem (x=6..9, y=20..26)
    c.rect(6, 20, 9, 26, st[3])
    c.vline(7, 20, 26, st[6])
    c.hline(5, 10, 23, st[5])
    c.px(6, 23, wh[6])

    # Fluted silver urn cooler body (y=10..20)
    c.poly([(3, 10), (12, 10), (10, 20), (5, 20)], st[3])
    c.poly([(3, 10), (8, 10), (7, 20), (5, 20)], st[5])
    # Fluted vertical highlights & shadows
    c.vline(5, 11, 19, wh[5])
    c.vline(7, 11, 19, st[6])
    c.vline(9, 11, 19, st[4])
    c.vline(11, 11, 18, st[2])
    # Side lion-ring silver handles
    c.vline(2, 13, 16, st[5])
    c.px(1, 14, st[6])
    c.px(1, 15, st[4])
    c.vline(13, 13, 16, st[3])
    c.px(14, 14, st[4])
    c.px(14, 15, st[2])

    # 3/4 Elliptical open urn mouth (cx=7.5, cy=10.0, rx=5.2, ry=2.4 -> ~5px ellipse cap!)
    c.ellipse(7.5, 10.0, 5.2, 2.4, st[6])
    c.ellipse(7.5, 10.0, 4.2, 1.6, gl[3])
    # Sparkling crushed ice cubes inside rim
    for ix, iy, col in ((5, 10, gl[6]), (6, 9, wh[6]), (7, 11, gl[5]), (10, 10, wh[5]), (11, 9, gl[6])):
        c.px(ix, iy, col)

    # Tilted dark vintage champagne/wine bottle protruding from ice (y=2..10)
    c.poly([(6, 10), (10, 10), (11, 6), (8, 5)], fl[0])
    c.line(7, 9, 9, 5, fl[2])
    # Neck & crimson wax foil capsule tilting top-right
    c.line(9, 5, 11, 2, rd[2])
    c.line(10, 5, 12, 2, rd[3])
    c.px(11, 2, ch[6])  # gold cork wire
    c.px(8, 8, cr[5])   # corner of vintage label peeking above ice
    c.px(9, 8, ch[6])

    c.outline_silhouette(st[0], 0, 1, 15, 30)
    c.shadow_ellipse(8.2, 28.5, 5.5, 2.0, sh)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-din-rug (4x3 = 64x48, Class B, decal=True)
# Flat plush crimson-and-gold brocade banquet carpet with ornate gothic corner scrolls.
# ---------------------------------------------------------------------------
def make_din_rug() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    mp = R["maple"]
    rd = R["red"]
    ak = R["aka"]
    ch = R["cha"]
    dw = R["darkwood"]

    # Gold fringe tassels on left & right short ends (flat floor decal, no elevated cast shadow)
    for y in range(4, 44, 2):
        c.hline(1, 2, y, ch[5])
        c.px(1, y, ch[6])
        c.hline(61, 62, y, ch[4])
        c.px(62, y, ch[5])

    # Outer dark burgundy selvedge binding (x=3..60, y=3..44)
    c.rect(3, 3, 60, 44, mp[0])
    c.rect(4, 4, 59, 43, mp[1])

    # Antique gold outer guard border (x=5..58, y=5..42)
    c.frame(5, 5, 58, 42, ch[5])
    c.frame(8, 8, 55, 39, ch[4])
    # Brocade scroll vine inside border band (6..7, 40..41)
    c.rect(6, 6, 57, 7, mp[2])
    c.rect(6, 40, 57, 41, mp[2])
    c.rect(6, 8, 7, 39, mp[2])
    c.rect(56, 8, 57, 39, mp[2])
    for x in range(7, 57, 4):
        c.px(x, 6, ch[6])
        c.px(x + 1, 7, ch[4])
        c.px(x, 41, ch[5])
        c.px(x + 1, 40, ch[4])
    for y in range(9, 39, 4):
        c.px(6, y, ch[6])
        c.px(7, y + 1, ch[4])
        c.px(57, y, ch[5])
        c.px(56, y + 1, ch[4])

    # Plush crimson velvet main field (x=9..54, y=9..38)
    c.rect(9, 9, 54, 38, mp[2])
    # Subtle woven pile texture (low-contrast damask weave so characters read clearly on top)
    for y in range(10, 38):
        for x in range(10, 54):
            if (x + y) % 4 == 0:
                c.px(x, y, rd[1])
            elif (x - y) % 6 == 0:
                c.px(x, y, ak[2])

    # Ornate Gothic corner scrolls in all 4 corners
    corners = [(10, 10, 1, 1), (53, 10, -1, 1), (10, 37, 1, -1), (53, 37, -1, -1)]
    for cx0, cy0, sx, sy in corners:
        for i in range(7):
            c.px(cx0 + sx * i, cy0, ch[5])
            c.px(cx0, cy0 + sy * i, ch[5])
        c.px(cx0 + sx * 2, cy0 + sy * 2, ch[6])
        c.px(cx0 + sx * 3, cy0 + sy * 1, ch[5])
        c.px(cx0 + sx * 1, cy0 + sy * 3, ch[5])
        c.px(cx0 + sx * 4, cy0 + sy * 3, ch[4])
        c.px(cx0 + sx * 3, cy0 + sy * 4, ch[4])
        c.px(cx0 + sx * 2, cy0 + sy * 1, rd[2])
        c.px(cx0 + sx * 1, cy0 + sy * 2, rd[2])

    # Central Victorian Gothic Medallion Rosette (cx=31.5, cy=23.5)
    c.ellipse(31.5, 23.5, 12.5, 7.5, mp[1])
    c.ellipse_ring(31.5, 23.5, 12.5, 7.5, ch[5], steps=56)
    c.ellipse(31.5, 23.5, 9.0, 5.2, rd[2])
    c.ellipse_ring(31.5, 23.5, 9.0, 5.2, ch[4], steps=44)
    c.ellipse(31.5, 23.5, 4.5, 2.8, mp[1])
    c.ellipse_ring(31.5, 23.5, 4.5, 2.8, ch[6], steps=28)
    # Cardinal fleur-de-lis finials pointing out from medallion
    for dx in (-15, -14, 14, 15):
        c.px(31 + dx, 23, ch[5])
        c.px(31 + dx, 24, ch[5])
    c.hline(30, 33, 23, ch[6])
    c.hline(30, 33, 24, ch[5])

    # Thin outer woven hem (darkwood[1], flat on floor)
    c.frame(3, 3, 60, 44, dw[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-din-tbl", 5, 2, "Class B", make_din_tbl),
    ("gm-w01-din-chr", 2, 2, "Class B", make_din_chr),
    ("gm-w01-din-buf", 4, 2, "Class B", make_din_buf),
    ("gm-w01-din-cnd", 1, 3, "Class A", make_din_cnd),
    ("gm-w01-din-crt", 2, 2, "Class B", make_din_crt),
    ("gm-w01-din-wnc", 3, 3, "Class A", make_din_wnc),
    ("gm-w01-din-fnt", 2, 3, "Class A", make_din_fnt),
    ("gm-w01-din-scr", 3, 3, "Class A", make_din_scr),
    ("gm-w01-din-urn", 1, 2, "Class A", make_din_urn),
    ("gm-w01-din-rug", 4, 3, "Class B (decal)", make_din_rug),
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
        "GM01 Victorian Gothic Manor - Batch gm01_b01 Grand Banquet Hall (4x QA | gothic-manor.json)",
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

    verify_against_catalog("gm01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
