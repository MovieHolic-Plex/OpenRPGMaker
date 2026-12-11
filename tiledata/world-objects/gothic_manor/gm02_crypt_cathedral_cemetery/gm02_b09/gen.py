#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b09.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b09
Title: 어두운 연못·이끼 돌다리·무너진 성당 아치·폐허 조각 (10)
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

BATCH_NAME = "gm02_b09"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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
# 1. gm-w02-rui-brg (5x2 = 80x32, Class B)
# Weathered arched grey-stone gothic garden bridge draped with dark ivy and tiny lanterns.
# ---------------------------------------------------------------------------
def make_rui_brg() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    st = R["stone"]
    fg = R["flagstone"]
    fl = R["foliage"]
    ms = R["moss"]
    ku = R["kuro"]
    og = R["orange"]
    wh = R["white"]
    ink = R["ink"]

    # Arched bridge profile across x=4..75
    for x in range(4, 76):
        t = (x - 4) / 71.0
        arch = int(round(math.sin(t * math.pi) * 4.2))
        y_back = 7 - arch
        y_deck0 = 10 - arch
        y_deck1 = 16 - arch
        y_par0 = 15 - arch
        y_bot = 27

        # Back stone parapet top & face
        c.px(x, y_back, st[5])
        c.vline(x, y_back + 1, y_deck0 - 1, st[2])

        # 3/4 Cobblestone bridge walkway deck (7px visible depth)
        c.vline(x, y_deck0, y_deck1, fg[3] if (x // 6) % 2 == 0 else fg[2])
        if x % 6 == 0:
            c.vline(x, y_deck0, y_deck1, fg[1])

        # Front stone parapet coping (2px 3/4 top lip) + bridge spandrel wall
        c.px(x, y_par0, st[6])
        c.px(x, y_par0 + 1, st[4])
        c.vline(x, y_par0 + 2, y_bot, st[2])
        if (x % 8 == 0) and (16 < x < 64):
            c.vline(x, y_par0 + 3, y_bot - 2, st[1])

    # Carve out central semicircular gothic water-arch tunnel underneath (x=23..56, y=20..28)
    for x in range(23, 57):
        dx = (x - 39.5) / 17.0
        if abs(dx) <= 1.0:
            ah = int(round(math.sqrt(max(0.0, 1.0 - dx * dx)) * 7.5))
            if ah > 0:
                y_arch_top = 28 - ah
                c.vline(x, y_arch_top, 28, None)
                # Stone arch voussoir ring above tunnel
                c.px(x, y_arch_top - 1, st[4])
                c.px(x, y_arch_top - 2, st[1])
                # 3/4 Inner arch vault wall visible on left inside arch
                if x < 30:
                    c.vline(x, y_arch_top, 27, fg[0])

    # Four sturdy square stone end-piers (back-left, back-right, front-left, front-right)
    for px0 in (4, 70):
        # Back pier + tiny iron lantern post
        c.rect(px0 + 1, 5, px0 + 4, 11, st[3])
        c.hline(px0 + 1, px0 + 4, 5, st[5])
        c.rect(px0 + 2, 2, px0 + 3, 4, ku[2])  # mini lantern housing
        # Front pier (lower, brighter 3/4 depth)
        c.rect(px0, 14, px0 + 5, 28, st[3])
        c.rect(px0, 14, px0 + 5, 16, st[5])
        c.vline(px0 + 5, 15, 28, st[1])

    # Creeping dark ivy & moss hanging over front spandrel & piers
    for ix, iy in ((15, 18), (17, 20), (19, 22), (22, 19), (55, 18), (58, 21), (61, 24), (36, 13)):
        c.rect(ix, iy, ix + 2, iy + 2, fl[2])
        c.px(ix, iy, ms[3])

    c.outline_silhouette(st[0])
    c.shadow_under(5, 23, 29, 30, ink[0])
    c.shadow_under(57, 76, 29, 30, ink[0])

    # Warm glowing bridge post lanterns AFTER outline
    for lx in (6, 72):
        c.px(lx, 3, wh[6])
        c.px(lx + 1, 3, og[5])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-rui-arc (4x4 = 64x64, Class A)
# Half-collapsed gothic cathedral stone archway overgrown with dark roses and emerald moss.
# ---------------------------------------------------------------------------
def make_rui_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fg = R["flagstone"]
    fl = R["foliage"]
    ms = R["moss"]
    rd = R["red"]
    mp = R["maple"]
    ink = R["ink"]

    # Left standing cathedral pier (x=6..19, y=9..58) with shattered 3/4 top fracture plane
    c.poly([(6, 11), (13, 8), (19, 10), (19, 15), (6, 15)], st[5])  # rough 3/4 broken top plane
    c.hline(8, 15, 10, fg[3])
    c.rect(6, 15, 19, 53, st[2])
    c.rect(7, 15, 11, 53, st[4])
    c.vline(7, 15, 53, st[5])
    c.vline(18, 15, 53, st[1])
    for my in (22, 30, 38, 46):
        c.hline(6, 19, my, st[1])
    # Left stepped plinth (y=53..59)
    c.chamfer_rect(4, 53, 21, 55, 1, st[4])
    c.rect(4, 56, 21, 59, st[2])

    # Half-standing pointed gothic arch springing from left pier and snapping off mid-air at x=36!
    for x in range(19, 37):
        t = (x - 19) / 18.0
        y_top = int(round(14 - 8 * math.sin(t * 1.35)))
        y_bot = int(round(26 - 11 * math.sin(t * 1.25)))
        if x >= 34:
            # Jagged broken fracture face at snapped arch end
            y_top += (x - 33)
        c.vline(x, y_top, y_top + 3, st[5])  # 4px 3/4 upper stone back of arch
        c.px(x, y_top, st[6])
        if y_top + 4 <= y_bot:
            c.vline(x, y_top + 4, y_bot, st[2])
            c.px(x, y_bot, st[1])
        if x % 4 == 0 and y_top + 3 <= y_bot:
            c.vline(x, y_top + 1, y_bot - 1, st[1])

    # Right collapsed pier stump (x=44..57, y=28..58) broken halfway down
    c.poly([(44, 30), (50, 27), (57, 29), (57, 34), (44, 34)], st[5])  # 3/4 broken stump top
    c.hline(47, 54, 30, fg[3])
    c.rect(44, 34, 57, 53, st[2])
    c.rect(45, 34, 49, 53, st[4])
    c.vline(56, 34, 53, st[1])
    for my in (39, 46):
        c.hline(44, 57, my, st[1])
    c.chamfer_rect(42, 53, 59, 55, 1, st[4])
    c.rect(42, 56, 59, 59, st[2])

    # Fallen carved arch voussoir blocks piled beside right base (x=34..45, y=50..59)
    c.poly([(34, 53), (41, 51), (43, 55), (35, 56)], st[4])
    c.rect(34, 56, 43, 59, st[2])
    c.rect(29, 55, 34, 59, st[3])
    c.hline(29, 34, 55, st[5])

    # Lush creeping dark ivy, emerald moss & deep crimson gothic roses climbing the ruins
    vines = [
        (8, 49), (9, 44), (11, 39), (10, 34), (12, 28), (14, 22),
        (17, 17), (21, 13), (26, 10), (46, 50), (48, 45), (50, 33), (36, 53),
    ]
    for vx, vy in vines:
        c.rect(vx, vy, vx + 3, vy + 2, fl[2])
        c.px(vx, vy, ms[4])
        c.px(vx + 2, vy + 1, fl[3])
    # Blooming dark crimson gothic roses on the vines
    for rx, ry in ((10, 42), (13, 26), (20, 14), (27, 11), (47, 48), (37, 54)):
        c.rect(rx, ry, rx + 1, ry + 1, rd[2])
        c.px(rx, ry, rd[4])
        c.px(rx + 1, ry + 1, mp[1])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 22, 61, 62, ink[0])
    c.shadow_under(30, 60, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-rui-pnd (4x3 = 64x48, Class B)
# Cracked octagonal gothic garden pond holding dark ink-blue water and pale water lilies.
# ---------------------------------------------------------------------------
def make_rui_pnd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    fg = R["flagstone"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    fl = R["foliage"]
    md = R["midori"]
    cr = R["cream"]
    pk = R["pink"]
    ms = R["moss"]
    ink = R["ink"]

    # Outer octagonal stone pond base elevation (x=3..60, y=6..43)
    c.chamfer_rect(3, 10, 60, 43, 9, st[2])
    # 3/4 Flat octagonal stone coping rim top plane (x=3..60, y=5..38)
    c.chamfer_rect(3, 5, 60, 38, 9, st[4])
    c.hline(12, 51, 5, st[5])
    c.hline(12, 51, 38, st[5])  # bright front coping lip

    # Inner octagonal basin cutout (x=8..55, y=9..34)
    # First paint 3/4 north vertical inner basin stone wall (4px visible height y=9..13)
    c.chamfer_rect(8, 9, 55, 34, 7, fg[1])
    c.hline(15, 48, 9, st[1])
    # Nocturnal ink-blue pond water surface below inner wall (y=13..34)
    c.chamfer_rect(8, 13, 55, 34, 6, nv[0])
    c.chamfer_rect(10, 15, 53, 33, 5, bl[0])
    c.ellipse(31.5, 24.0, 17.0, 7.0, bl[1])

    # Pale moonlight reflection & calm horizontal ripples on dark water
    c.ellipse(24.0, 21.0, 4.5, 2.2, bl[2])
    c.hline(22, 26, 20, gl[4])
    c.hline(23, 25, 21, gl[6])
    c.hline(34, 41, 27, bl[3])
    c.hline(16, 21, 28, gl[3])

    # Floating dark-emerald lily pads + pale moonlit water-lily blooms
    pads = [(18, 19, True), (39, 21, True), (30, 29, False), (45, 26, False)]
    for lx, ly, has_bloom in pads:
        c.ellipse(lx, ly, 3.2, 1.8, fl[2])
        c.hline(lx - 2, lx + 1, ly - 1, md[4])
        c.px(lx + 2, ly, bl[0])  # lily-pad V-notch
        if has_bloom:
            c.rect(lx - 1, ly - 2, lx + 1, ly - 1, pk[4])
            c.px(lx, ly - 2, cr[6])

    # Stone mortar joints, cracks & emerald moss patches around octagonal coping
    for jx in (20, 32, 44):
        c.vline(jx, 5, 8, st[2])
        c.vline(jx, 35, 43, st[1])
    c.line(14, 36, 16, 42, st[0])  # cracked front rim block
    for mx, my in ((13, 7), (47, 8), (9, 24), (52, 20), (17, 37), (43, 38)):
        c.rect(mx, my, mx + 3, my + 1, ms[2])
        c.px(mx + 1, my, ms[4])

    c.outline_silhouette(st[0])
    c.shadow_under(11, 54, 45, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-rui-ang (3x2 = 48x32, Class B)
# Toppled moss-covered broken gothic angel sculpture resting amid weeds.
# ---------------------------------------------------------------------------
def make_rui_ang() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    cn = R["concrete"]
    fg = R["flagstone"]
    fl = R["foliage"]
    ms = R["moss"]
    ink = R["ink"]

    # Dark churchyard weeds & mossy earth bed underneath fallen statue (x=4..44, y=17..27)
    c.ellipse(24.0, 22.5, 19.0, 5.0, fl[0])
    c.ellipse(23.0, 21.5, 17.0, 4.0, fl[1])
    for wx in (6, 11, 20, 29, 36, 42):
        c.line(wx, 25, wx - 1, 21, fl[3])
        c.px(wx + 1, 23, ms[3])

    # Toppled carved stone angel head, torso & draped robe lying on its side (x=7..30, y=10..24)
    # Bowed stone head & halo/hair on left (x=7..13, y=14..21)
    c.ellipse(10.5, 17.5, 3.2, 3.2, st[4])
    c.ellipse(10.0, 16.5, 2.5, 2.2, st[5])
    c.px(9, 18, st[2])   # closed eye/brow shadow
    c.hline(8, 11, 15, cn[5])
    # Draped stone torso & flowing robe folds extending right to jagged waist break (x=13..30, y=12..23)
    c.poly([(13, 14), (29, 13), (30, 21), (13, 23)], st[3])
    c.hline(14, 28, 14, st[5])  # 3/4 sunlit top ridge of fallen torso
    # Carved robe folds
    c.line(15, 17, 28, 16, st[4])
    c.line(15, 19, 29, 18, st[2])
    c.line(14, 21, 28, 20, st[4])
    # Jagged snapped cross-section at waist (x=29..30, y=14..21)
    c.vline(29, 14, 21, fg[3])
    c.vline(30, 15, 20, st[2])

    # Attached upper stone wing arching above the fallen angel's shoulder (x=14..27, y=7..14)
    c.poly([(14, 14), (18, 7), (27, 9), (24, 14)], st[4])
    c.line(14, 13, 18, 7, st[6])
    c.line(18, 7, 27, 9, cn[5])
    for fx in (18, 21, 24):
        c.line(fx, 9, fx - 1, 13, st[2])

    # Detached broken second stone wing fragment lying separately on right (x=33..43, y=11..23)
    c.poly([(33, 19), (37, 11), (43, 14), (41, 22), (34, 23)], st[3])
    c.line(33, 18, 37, 11, st[5])
    c.line(37, 11, 43, 14, st[5])
    c.line(36, 15, 41, 17, st[2])
    c.line(35, 19, 40, 20, st[4])

    # Emerald moss blankets over the weathered stone contours
    for mx, my in ((15, 13), (20, 8), (25, 14), (36, 13), (38, 21)):
        c.hline(mx, mx + 2, my, ms[3])
        c.px(mx + 1, my + 1, ms[2])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 44, 28, 29, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-rui-wal (4x2 = 64x32, Class B)
# Crumbling dark stone estate wall segment with bent rusted iron railings.
# ---------------------------------------------------------------------------
def make_rui_wal() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    ms = R["moss"]
    ink = R["ink"]

    # Left intact square stone estate pier (x=3..12, y=7..27)
    # 5px deep 3/4 stone cap (y=7..11)
    c.chamfer_rect(3, 7, 12, 11, 1, st[4])
    c.hline(4, 11, 7, st[6])
    c.hline(3, 12, 11, st[5])
    c.rect(4, 12, 11, 27, st[2])
    c.vline(5, 12, 27, st[4])
    c.hline(4, 11, 19, st[1])

    # Left stone dwarf-wall section (x=12..34, y=16..27) with 4px 3/4 top coping (y=16..19)
    c.rect(12, 16, 33, 19, st[4])
    c.hline(12, 32, 16, st[5])
    c.rect(12, 20, 35, 27, fg[2])
    c.hline(12, 33, 20, fg[1])
    for jx in (19, 27):
        c.vline(jx, 20, 27, fg[0])

    # Collapsed breach in middle (x=34..45): lower jagged broken stone wall & tumbled blocks
    c.poly([(33, 20), (39, 23), (45, 19), (45, 27), (33, 27)], fg[1])
    c.line(33, 20, 39, 23, st[4])  # broken 3/4 fracture ridge
    c.line(39, 23, 45, 19, st[4])
    # Tumbled stone blocks in front of breach (y=24..28)
    c.rect(35, 25, 40, 28, st[3])
    c.hline(35, 40, 25, st[5])
    c.rect(42, 26, 46, 28, fg[3])

    # Right stone wall remnant (x=45..60, y=16..27)
    c.rect(45, 16, 59, 19, st[4])
    c.hline(46, 58, 16, st[5])
    c.rect(45, 20, 60, 27, fg[2])
    c.vline(52, 20, 27, fg[0])

    # Wrought-iron spiked railings atop left wall (x=14..32) + bent twisted bars near breach!
    c.hline(12, 30, 10, ku[2])
    c.hline(12, 29, 9, stl[3])
    for bx in (15, 19, 23, 27):
        c.vline(bx, 6, 16, stl[3])
        c.px(bx, 5, stl[5])
        c.px(bx + 1, 12, ch[4])  # rust
    # Bent & broken iron spears leaning over the collapsed gap
    c.line(31, 16, 34, 8, ku[3])
    c.px(34, 7, ch[5])
    c.line(33, 18, 38, 12, ch[4])
    # Right side surviving railings (x=48, 52, 56)
    c.hline(47, 58, 10, ku[2])
    c.line(45, 13, 47, 10, ch[4])  # snapped rail end
    for bx in (48, 52, 56):
        c.vline(bx, 6, 16, stl[3])
        c.px(bx, 5, stl[4])
        c.px(bx, 11, ch[4])

    # Moss patches
    c.hline(14, 18, 18, ms[2])
    c.hline(48, 53, 18, ms[3])
    c.hline(5, 9, 25, ms[2])

    c.outline_silhouette(ku[0])
    c.shadow_under(5, 61, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-rui-fnt (3x3 = 48x48, Class A)
# Dry cracked gothic gargoyle courtyard fountain filled with dead leaves and moss.
# ---------------------------------------------------------------------------
def make_rui_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fg = R["flagstone"]
    pv = R["pavement"]
    ch = R["cha"]
    bk = R["brick"]
    ms = R["moss"]
    ink = R["ink"]

    # Wide octagonal dry stone lower fountain basin (x=4..43, y=22..42)
    c.chamfer_rect(4, 26, 43, 42, 6, st[2])  # outer front masonry
    c.chamfer_rect(4, 22, 43, 38, 6, st[4])  # 3/4 stone coping rim
    c.hline(10, 37, 22, st[5])
    c.hline(10, 37, 38, st[5])
    # Inner dry basin wall & cracked dry stone floor (NO water!)
    c.chamfer_rect(8, 25, 39, 35, 4, fg[1])  # north inner basin wall
    c.chamfer_rect(8, 28, 39, 35, 4, pv[1])  # dry dusty basin floor
    c.line(13, 29, 17, 34, pv[0])            # dry floor crack

    # Drifts of dead autumn leaves & emerald moss pooled inside the dry basin
    leaves = [
        (11, 31, ch[5]), (12, 32, bk[3]), (14, 33, ch[6]), (16, 32, ch[4]),
        (30, 30, ch[5]), (32, 31, bk[4]), (34, 32, ch[6]), (28, 33, ch[4]),
        (20, 34, bk[3]), (25, 34, ch[5]),
    ]
    for lx, ly, col in leaves:
        c.px(lx, ly, col)
        c.px(lx + 1, ly, ch[3])
    c.hline(10, 14, 27, ms[2])
    c.hline(33, 37, 36, ms[3])

    # Central fluted stone pedestal rising out of dry basin (x=19..28, y=14..32)
    c.rect(19, 20, 28, 32, st[2])
    c.rect(20, 20, 23, 32, st[4])
    c.vline(27, 20, 32, st[1])

    # Cracked upper scalloped stone fountain bowl (x=13..34, y=15..21, chipped on right!)
    c.ellipse(23.5, 18.5, 10.5, 3.2, st[2])
    c.ellipse(23.5, 17.5, 10.5, 2.8, st[4])
    c.ellipse(23.5, 17.5, 8.0, 1.8, pv[1])   # dry upper bowl interior
    # Broken missing chip on right lip of upper bowl + dead leaves
    c.rect(31, 16, 34, 18, None)
    c.px(21, 17, ch[5])
    c.px(26, 18, bk[3])

    # Eroded crouching stone gargoyle finial atop fountain center (x=19..28, y=4..16)
    c.rect(20, 7, 27, 16, st[3])
    c.rect(20, 7, 23, 15, st[5])
    # Gargoyle wings & horned head
    c.line(19, 8, 17, 5, st[5])
    c.line(28, 8, 30, 5, st[3])
    c.hline(21, 26, 5, st[5])
    c.px(22, 8, ink[0])  # stone eye
    c.px(25, 8, ink[0])
    c.px(23, 10, ink[0]) # dry open gargoyle spout mouth
    c.px(24, 10, ink[0])
    c.hline(21, 24, 6, ms[3])

    # Outer basin masonry joints & front crack
    for jx in (15, 24, 33):
        c.vline(jx, 39, 42, st[1])
    c.line(29, 37, 31, 42, st[0])

    c.outline_silhouette(st[0])
    c.shadow_under(9, 40, 44, 45, ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-rui-wel (3x3 = 48x48, Class A)
# Mossy circular stone manor well topped with scrolled black wrought-iron bucket arch.
# ---------------------------------------------------------------------------
def make_rui_wel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    stl = R["steel"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    ms = R["moss"]
    fl = R["foliage"]
    ink = R["ink"]

    # Cylindrical stone well base wall (x=9..38, y=28..41)
    for y in range(29, 42):
        c.hline(9, 38, y, st[2])
        c.hline(10, 20, y, st[3])
        c.hline(11, 15, y, st[4])
        c.hline(34, 38, y, st[1])
    # Rounded bottom contour of cylindrical stone well
    c.ellipse(23.5, 40.5, 14.8, 3.2, st[2])
    c.ellipse(21.0, 40.2, 11.0, 2.5, st[3])
    # Staggered cobblestone joints on well cylinder
    for my, off in ((33, 0), (37, 3), (40, 1)):
        c.hline(10, 37, my, st[1])
        for mx in range(12 + off, 36, 6):
            c.vline(mx, my, min(42, my + 3), st[1])

    # 3/4 Elliptical mossy stone well curb top rim & pitch-dark shaft abyss (cy=28.5)
    c.ellipse(23.5, 28.5, 15.0, 5.2, st[4])
    c.ellipse_ring(23.5, 28.2, 14.8, 5.0, st[5])
    # Inner stone shaft wall + dark abyss
    c.ellipse(23.5, 28.8, 11.2, 3.4, fg[1])
    c.ellipse(23.5, 29.6, 10.5, 2.6, ink[0])

    # Moss & creeping ivy on the damp stone well curb
    for mx, my in ((11, 29), (14, 35), (16, 36), (31, 32), (33, 38), (24, 33)):
        c.rect(mx, my, mx + 2, my + 1, ms[3])
        c.px(mx, my + 1, fl[2])

    # Scrolled black wrought-iron gothic arch frame rising from left & right curb (x=10..37, y=3..29)
    c.vline(11, 13, 28, stl[4])
    c.vline(12, 13, 28, ku[2])
    c.vline(35, 13, 28, stl[3])
    c.vline(36, 13, 28, ku[1])
    # Pointed gothic iron arch + side scroll volutes
    c.line(11, 13, 23, 5, stl[4])
    c.line(12, 14, 23, 6, ku[2])
    c.line(36, 13, 24, 5, stl[3])
    c.line(35, 14, 24, 6, ku[2])
    # Gothic fleur-de-lis iron finial at apex (y=2..6)
    c.vline(23, 2, 6, stl[5])
    c.hline(22, 24, 4, stl[4])
    # Decorative iron S-scrolls at shoulders
    c.frame(8, 14, 10, 17, ku[3])
    c.frame(37, 14, 39, 17, ku[3])

    # Wooden windlass roller axle & hand crank (y=18..19)
    c.hline(12, 35, 18, wd[4])
    c.hline(12, 35, 19, dw[2])
    # Iron hand-crank on right (x=37..40, y=18..22)
    c.vline(38, 18, 22, stl[4])
    c.hline(38, 40, 22, wd[4])

    # Pulley wheel, iron chain, and suspended wooden well bucket (x=20..26, y=8..27)
    c.ellipse(23.5, 9.5, 2.0, 2.0, stl[4])
    for cy in range(11, 22):
        c.px(23, cy, stl[5] if cy % 2 == 0 else ku[3])
    # Iron-banded oak bucket hanging over the dark shaft (x=20..26, y=22..28)
    c.rect(20, 22, 26, 27, wd[3])
    c.vline(21, 22, 27, wd[4])
    c.hline(20, 26, 22, dw[1])  # open bucket mouth
    c.hline(20, 26, 24, ku[3])  # iron hoop
    c.hline(20, 26, 27, ku[2])
    c.px(22, 23, ch[4])

    c.outline_silhouette(ku[0])
    c.shadow_under(11, 39, 44, 45, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-rui-rub (3x2 = 48x32, Class B)
# Rubble heap of tumbled carved gothic stonework glinting with colored glass shards.
# ---------------------------------------------------------------------------
def make_rui_rub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    rd = R["red"]
    bl = R["blue"]
    tl = R["teal"]
    og = R["orange"]
    gl = R["glass"]
    ms = R["moss"]
    ink = R["ink"]

    # Base bed of crushed slate & gravel fragments
    c.ellipse(24.0, 22.5, 18.5, 5.2, fg[1])
    c.ellipse(23.5, 21.5, 16.5, 4.4, fg[2])

    # 1) Tumbled carved gothic window-tracery arch segment on left (x=7..22, y=10..23)
    c.poly([(7, 17), (14, 10), (22, 13), (20, 22), (8, 23)], st[3])
    c.poly([(7, 17), (14, 10), (21, 13), (15, 17)], st[5])  # 3/4 top face of carved block
    # Carved gothic trefoil cusp recess in stone block
    c.ellipse(14.5, 17.5, 2.8, 2.0, st[1])
    c.px(14, 18, ku[1])

    # 2) Toppled square carved gothic ashlar/capital block on right (x=24..38, y=11..24)
    # 3/4 Top plane + front face
    c.poly([(24, 13), (36, 11), (38, 16), (26, 18)], st[5])
    c.poly([(26, 18), (38, 16), (38, 23), (26, 24)], st[2])
    c.line(24, 13, 26, 18, st[4])
    c.vline(26, 18, 23, st[3])
    c.hline(29, 35, 20, st[1])  # carved moulding groove

    # Smaller broken masonry blocks in front (x=17..26, y=19..26 & x=36..42)
    c.rect(17, 20, 24, 25, st[4])
    c.hline(17, 24, 20, st[6])
    c.rect(17, 23, 24, 25, st[2])
    c.rect(37, 20, 42, 24, fg[3])
    c.hline(37, 42, 20, st[4])

    # Bent lead window came lattice & vivid glinting stained-glass shards (ruby, sapphire, emerald, gold)
    c.line(20, 15, 26, 19, ku[2])
    c.line(22, 14, 23, 20, ku[2])

    # Ruby crimson glass shard
    c.poly([(11, 21), (15, 19), (14, 24)], rd[3])
    c.px(13, 21, rd[5])
    # Sapphire blue glass shard
    c.poly([(22, 15), (26, 14), (25, 18)], bl[4])
    c.px(24, 15, gl[6])
    # Emerald-teal glass shard
    c.poly([(29, 22), (33, 21), (32, 25)], tl[4])
    c.px(31, 22, tl[5])
    # Amber-gold glass shard
    c.rect(19, 17, 20, 18, og[4])
    c.px(19, 17, og[5])

    # Creeping moss
    c.hline(9, 12, 16, ms[3])
    c.hline(34, 37, 16, ms[2])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 43, 27, 28, ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-rui-col (2x3 = 32x48, Class A)
# Snapped grey-stone gothic pillar stump wrapped in creeping ivy tendrils.
# ---------------------------------------------------------------------------
def make_rui_col() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cn = R["concrete"]
    fg = R["flagstone"]
    fl = R["foliage"]
    ms = R["moss"]
    ink = R["ink"]

    # Clustered gothic column shaft stump (x=8..23, y=14..35)
    c.rect(8, 15, 23, 35, st[2])
    c.rect(9, 15, 13, 35, st[4])
    c.vline(10, 15, 35, st[5])
    c.vline(15, 15, 35, st[1])
    c.vline(16, 15, 35, st[3])
    c.vline(21, 15, 35, fg[1])

    # Obliquely snapped 3/4 jagged fracture cross-section top plane (x=8..23, y=9..17)
    # Four-lobed gothic clustered-shaft plan clearly readable on broken top!
    c.poly([(8, 13), (14, 9), (23, 12), (23, 16), (15, 18), (8, 15)], st[5])
    c.hline(12, 18, 10, st[6])
    c.hline(10, 20, 13, cn[5])
    c.px(14, 12, fg[3])
    c.px(17, 13, st[3])
    c.line(8, 15, 15, 18, st[6])  # bright front fracture lip

    # Stepped 3/4 octagonal stone plinth base (x=4..27, y=35..43)
    c.chamfer_rect(6, 35, 25, 37, 1, st[4])
    c.hline(7, 24, 35, st[5])
    c.chamfer_rect(4, 38, 27, 40, 1, st[4])
    c.rect(4, 41, 27, 43, st[2])
    c.vline(5, 41, 43, st[3])
    c.vline(26, 41, 43, st[1])

    # Spiralling dark gothic ivy vine & leaf clusters wrapping from base up to broken top
    c.line(21, 40, 10, 27, fl[1])
    c.line(10, 27, 19, 17, fl[1])
    ivy_leaves = [
        (20, 39), (17, 35), (14, 32), (11, 29), (9, 26),
        (12, 23), (15, 20), (18, 17), (16, 14),
    ]
    for ix, iy in ivy_leaves:
        c.rect(ix, iy, ix + 2, iy + 1, fl[2])
        c.px(ix, iy, ms[4])
        c.px(ix + 2, iy + 1, fl[3])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 29, 45, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-rui-pit (3x2 = 48x32, Class B, decal=True)
# Ragged stone floor collapse revealing pitch-dark catacomb stairs beneath.
# ---------------------------------------------------------------------------
def make_rui_pit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fg = R["flagstone"]
    pv = R["pavement"]
    st = R["stone"]
    sl = R["soil"]
    ku = R["kuro"]
    ms = R["moss"]
    ink = R["ink"]

    # Outer ragged fractured flagstone rim flush with floor (x=3..44, y=3..28)
    outer_pts = [
        (8, 3), (24, 2), (39, 4), (44, 10), (45, 21),
        (39, 28), (22, 29), (9, 27), (3, 20), (4, 9),
    ]
    c.poly(outer_pts, pv[2])
    # Paver joint lines & radial floor cracks on rim
    c.hline(6, 42, 6, pv[1])
    c.hline(5, 43, 25, pv[1])
    c.vline(16, 3, 28, pv[1])
    c.vline(32, 3, 28, pv[1])

    # Ragged collapsed hole opening (x=7..40, y=6..24)
    hole_pts = [
        (11, 6), (25, 5), (37, 7), (41, 13), (40, 21),
        (34, 25), (19, 25), (9, 23), (7, 16), (8, 10),
    ]
    c.poly(hole_pts, ink[0])

    # 3/4 Broken north & left floor-slab cross-section thickness (4px vertical broken edge!)
    for x in range(8, 39):
        # Find top y of ink[0] in column x
        top_y = None
        for y in range(4, 20):
            if tuple(c.buf[y, x]) == ink[0]:
                top_y = y
                break
        if top_y is not None:
            c.px(x, top_y - 1, fg[4])       # bright broken upper slab edge
            c.px(x, top_y, st[2])           # broken stone cross-section
            c.px(x, top_y + 1, st[1])
            c.px(x, top_y + 2, sl[1])       # dark sub-floor earth layer

    # Descending narrow stone catacomb steps inside left half of pit disappearing right into darkness!
    # Step 1 (highest, left x=9..14, y=12..22)
    c.rect(9, 12, 13, 21, fg[2])
    c.vline(13, 12, 21, fg[3])
    c.vline(14, 12, 22, pv[0])   # riser 1
    # Step 2 (x=15..19, y=13..23)
    c.rect(15, 13, 18, 22, fg[1])
    c.vline(18, 13, 22, fg[2])
    c.vline(19, 13, 23, ku[1])   # riser 2
    # Step 3 (x=20..24, y=14..23)
    c.rect(20, 14, 23, 23, pv[1])
    c.vline(23, 14, 23, fg[1])
    c.vline(24, 14, 23, ku[0])   # riser 3
    # Step 4 fading into pitch-dark catacomb abyss (x=25..28, y=15..23)
    c.rect(25, 15, 27, 23, ku[1])
    c.vline(28, 15, 23, ku[0])

    # Moss & tiny fallen stone shards around rim
    c.hline(12, 16, 4, ms[2])
    c.hline(34, 38, 26, ms[2])
    c.px(11, 19, ms[2])

    # decal=True -> flush dark stone seam, NO drop shadow!
    c.outline_silhouette(pv[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-rui-brg", 5, 2, "B", make_rui_brg),
    ("gm-w02-rui-arc", 4, 4, "A", make_rui_arc),
    ("gm-w02-rui-pnd", 4, 3, "B", make_rui_pnd),
    ("gm-w02-rui-ang", 3, 2, "B", make_rui_ang),
    ("gm-w02-rui-wal", 4, 2, "B", make_rui_wal),
    ("gm-w02-rui-fnt", 3, 3, "A", make_rui_fnt),
    ("gm-w02-rui-wel", 3, 3, "A", make_rui_wel),
    ("gm-w02-rui-rub", 3, 2, "B", make_rui_rub),
    ("gm-w02-rui-col", 2, 3, "A", make_rui_col),
    ("gm-w02-rui-pit", 3, 2, "B (decal)", make_rui_pit),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"GM02 Gothic Manor Crypt & Cemetery - Batch {BATCH_NAME} Pond, Bridge & Cathedral Ruins (4x QA | gothic-manor.json)",
        fill=(224, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 46, 255),
            outline=(64, 76, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 330
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 59, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(104, 118, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 176, 198, 255))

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
