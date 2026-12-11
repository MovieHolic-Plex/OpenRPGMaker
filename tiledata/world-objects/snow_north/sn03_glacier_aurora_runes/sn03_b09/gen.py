#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b09.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b09
Title: 설원 광산·빙정 광맥·미스릴 원석·설원 광차·랜턴 기둥 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respecting decal=true on min-trk)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "sn03_b09"
BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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
# 1. sn-w03-min-mth (3x2 = 48x32, Class B)
# Dark fjord rock outcrop gleaming with bright silvery-blue mithril ore seams.
# ---------------------------------------------------------------------------
def make_min_mth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["stone"]
    sl = R["steel"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Angular dark fjord-basalt rock mass (3/4 faceted outcrop x=4..43, y=5..28)
    c.poly([(4, 22), (9, 11), (21, 5), (34, 8), (43, 19), (40, 27), (8, 27)], kr[2])
    # Left & upper-left lit rock planes
    c.poly([(5, 21), (10, 11), (21, 6), (23, 15), (14, 24)], kr[3])
    c.poly([(11, 11), (21, 6), (26, 9), (19, 14)], st[3])
    # Right shaded rock planes
    c.poly([(26, 9), (34, 9), (42, 19), (39, 26), (25, 26)], kr[1])

    # Gleaming silvery-blue Mithril Ore Seams & Raw Metallic Nuggets!
    # Main diagonal mithril vein sweeping across center rock face
    c.line(12, 23, 24, 11, bl[4])
    c.line(13, 23, 25, 11, sl[5])
    c.line(14, 23, 26, 12, sl[6])
    # Branching secondary mithril seam on right rock lobe
    c.line(25, 16, 35, 21, bl[4])
    c.line(25, 15, 35, 20, sl[5])
    # Protruding raw mithril crystal nuggets along the seams
    for nx, ny in ((17, 17), (21, 13), (29, 17), (33, 20), (14, 21)):
        c.rect(nx, ny, nx + 2, ny + 2, sl[5])
        c.px(nx, ny, cw[5])
        c.px(nx + 2, ny + 2, bl[3])

    # Snow caps on upper rock shelves & base corners
    c.poly([(16, 7), (21, 5), (26, 7), (21, 9)], wh[5])
    c.hline(18, 24, 6, wh[6])
    c.ellipse(10.0, 26.8, 4.8, 1.5, wh[5])
    c.ellipse(36.5, 27.0, 4.5, 1.4, cw[4])

    c.outline_silhouette(ink[0])

    # Post-outline dazzling metallic mithril star-glints
    for gx, gy in ((18, 17), (22, 13), (30, 17), (15, 21)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-min-cry (3x2 = 48x32, Class B)
# Fractured basalt vein embedded with glowing cyan frost-crystal clusters.
# ---------------------------------------------------------------------------
def make_min_cry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["stone"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Fractured dark basalt boulder split open down center (x=4..43, y=8..28)
    c.poly([(4, 22), (8, 13), (19, 10), (23, 17), (18, 27), (7, 27)], kr[3])
    c.poly([(6, 17), (9, 13), (17, 11), (15, 18)], st[3])
    c.poly([(24, 17), (29, 10), (39, 12), (43, 21), (40, 27), (25, 27)], kr[1])
    c.poly([(27, 15), (30, 11), (37, 13), (34, 18)], kr[2])
    # Deep cleft in middle
    c.rect(18, 16, 28, 26, ink[1])

    # Bursting Hexagonal Cyan Frost-Crystal Clusters jutting out of the basalt cleft!
    # Left angled crystal prism
    c.poly([(14, 21), (15, 8), (19, 6), (21, 21)], gl[4])
    c.poly([(15, 20), (15, 9), (18, 7), (18, 20)], gl[6])
    # Tall central-right primary crystal spire
    c.poly([(20, 24), (23, 4), (27, 5), (27, 24)], tl[3])
    c.poly([(21, 23), (23, 5), (25, 5), (24, 23)], tl[5])
    # Right angled crystal shard
    c.poly([(26, 23), (32, 9), (35, 11), (30, 23)], gl[3])
    c.poly([(27, 22), (32, 10), (33, 11), (28, 22)], tl[4])
    # Small front crystal sprout
    c.poly([(18, 26), (21, 17), (24, 26)], fl[5])

    # Front basalt rock lip & snow patches
    c.poly([(11, 27), (17, 24), (30, 24), (35, 27)], kr[2])
    c.ellipse(9.5, 26.8, 4.5, 1.5, wh[5])
    c.ellipse(37.5, 27.0, 4.2, 1.4, cw[4])
    c.poly([(8, 13), (14, 10), (16, 12), (10, 14)], wh[5])

    c.outline_silhouette(ink[0])

    # Post-outline glowing cyan rock veins & crystal highlights
    c.line(10, 21, 14, 19, tl[4])
    c.line(32, 20, 37, 23, tl[4])
    c.px(23, 6, wh[6])
    c.px(24, 7, fl[6])
    c.px(17, 8, wh[6])
    c.px(32, 11, wh[6])
    c.px(21, 19, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-min-crt (3x2 = 48x32, Class B)
# Iron-wheeled timber mine cart piled with silver ore chunks and frosted coal.
# ---------------------------------------------------------------------------
def make_min_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    sl = R["steel"]
    bl = R["blue"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Short iron rail & timber sleeper base underneath wheels (x=5..42, y=25..28)
    for sx in (9, 17, 25, 33, 39):
        c.rect(sx, 26, sx + 2, 28, wd[3])
    c.hline(5, 42, 26, sl[4])
    c.hline(5, 42, 27, kr[2])

    # Heap of frosted dark coal, gleaming silver-mithril ore & snow rising above cart rim (y=5..13)
    c.ellipse(23.5, 10.5, 13.5, 4.8, kr[2])
    # Frosted coal & dark rock chunks
    for cx_o, cy_o in ((14, 10), (19, 8), (28, 9), (33, 10), (24, 7)):
        c.ellipse(cx_o, cy_o, 3.0, 2.2, kr[3])
    # Bright silver/mithril ore chunks mixed in the load!
    for mx, my in ((16, 9), (22, 8), (27, 7), (31, 10), (20, 11)):
        c.rect(mx, my, mx + 2, my + 2, sl[5])
        c.px(mx, my, sl[6])
        c.px(mx + 2, my + 1, bl[4])
    # Snow drift resting on upper-left of ore pile
    c.poly([(11, 11), (15, 7), (21, 7), (18, 10), (13, 11)], wh[5])
    c.hline(14, 19, 7, wh[6])

    # Trapezoidal Timber & Iron-Bound Minecart Body (3/4 perspective x=8..39, y=11..23)
    # 3/4 rim frame
    c.chamfer_rect(7, 11, 40, 14, 1, sl[4])
    c.hline(8, 39, 11, sl[5])
    # Tapered spruce plank tub front elevation (y=14..22)
    c.poly([(8, 14), (39, 14), (36, 22), (11, 22)], wd[3])
    c.poly([(9, 14), (24, 14), (23, 22), (11, 22)], cd[3])
    # Horizontal plank seams
    c.hline(9, 38, 17, wd[1])
    c.hline(10, 37, 20, wd[1])
    # Vertical forged-iron reinforcement straps & corner bumper handles
    for ix in (11, 19, 28, 36):
        c.vline(ix, 12, 22, sl[3])
        c.px(ix, 15, sl[5])
        c.px(ix, 19, sl[5])
    c.rect(5, 13, 7, 15, sl[3])   # Left push-handle bracket
    c.rect(40, 13, 42, 15, sl[2])  # Right coupler bracket

    # Heavy Iron Under-Chassis & Two Flanged Forged-Iron Wheels (y=21..27)
    c.rect(11, 22, 36, 24, kr[1])
    for wx in (15, 32):
        c.ellipse(wx, 24.0, 3.4, 3.4, kr[2])
        c.ellipse_ring(wx, 24.0, 3.0, 3.0, sl[4], 24)
        c.rect(wx - 1, 23, wx + 1, 25, ch[5])  # Brass/iron axle hub

    c.outline_silhouette(ink[0])

    # Crisp ore glints
    c.px(22, 8, wh[6])
    c.px(27, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-min-ent (4x3 = 64x48, Class A)
# Heavy timber-shored mine portal set into rocky snowbank with glowing lantern overhead.
# ---------------------------------------------------------------------------
def make_min_ent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    kr = R["kuro"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ink = R["ink"]

    # Rocky Fjord Cliff & Snowbank Mound surrounding the portal (x=3..60, y=5..43)
    c.poly([(3, 39), (7, 18), (16, 8), (47, 8), (57, 19), (60, 39), (55, 43), (8, 43)], kr[2])
    # Rock crags on left & right shoulders
    c.poly([(5, 38), (9, 19), (18, 12), (17, 41), (7, 42)], st[2])
    c.poly([(7, 29), (10, 19), (16, 15), (15, 32)], st[3])
    c.poly([(46, 12), (55, 20), (58, 39), (46, 41)], kr[1])
    # Thick sculpted snowbank blanketing the top & upper slopes of the rockface!
    c.poly([(7, 20), (16, 7), (47, 7), (56, 19), (49, 21), (44, 14), (19, 14), (13, 21)], cw[4])
    c.poly([(9, 18), (17, 7), (46, 7), (52, 16), (45, 13), (18, 13), (12, 19)], wh[5])
    c.hline(18, 44, 7, wh[6])
    c.hline(15, 46, 8, wh[6])

    # Pitch-dark Receding Mine Tunnel Interior (x=21..42, y=16..43)
    c.rect(21, 16, 42, 43, ink[0])
    # Inner receding secondary timber frame inside the dark tunnel for 3D depth!
    c.rect(24, 20, 26, 41, dw[1])
    c.rect(37, 20, 39, 41, dw[1])
    c.rect(24, 19, 39, 21, dw[2])
    # Short iron mine rails emerging out of the dark tunnel floor (y=39..44)
    for sy in (40, 43):
        c.hline(23, 40, sy, dw[2])
    c.line(27, 37, 25, 44, sl[3])
    c.line(36, 37, 38, 44, sl[3])
    c.line(28, 37, 26, 44, sl[5])
    c.line(35, 37, 37, 44, sl[4])

    # Heavy Timber-Shored Portal Frame (posts x=16..21 & x=42..47, collar beam y=12..16)
    # Left upright timber post
    c.rect(16, 16, 21, 43, wd[3])
    c.vline(16, 16, 43, cd[5])
    c.vline(17, 16, 43, cd[4])
    c.vline(21, 16, 43, dw[1])
    # Right upright timber post
    c.rect(42, 16, 47, 43, wd[2])
    c.vline(42, 16, 43, cd[3])
    c.vline(47, 16, 43, dw[0])
    # Diagonal corner knee-braces
    c.line(22, 22, 26, 17, wd[4])
    c.line(22, 23, 27, 17, cd[4])
    c.line(41, 22, 37, 17, wd[2])
    c.line(41, 23, 36, 17, wd[3])
    # Massive horizontal timber collar lintel (x=14..49, y=11..16)
    c.chamfer_rect(14, 11, 49, 16, 1, wd[3])
    c.hline(15, 48, 11, cd[5])
    c.hline(15, 48, 12, cd[4])
    c.hline(14, 49, 16, dw[1])
    # Forged-iron corner bolt plates
    c.rect(16, 13, 20, 15, sl[3])
    c.px(18, 14, sl[5])
    c.rect(43, 13, 47, 15, sl[2])
    c.px(45, 14, sl[4])

    # Icicles dripping from snow overhang & lintel corners
    for ix, ilen in ((14, 4), (49, 5), (52, 3)):
        c.vline(ix, 17, 17 + ilen, gl[5])
        c.px(ix, 17, wh[6])

    # Basal snowdrifts flanking the tunnel mouth
    c.ellipse(11.5, 42.5, 6.5, 2.0, wh[5])
    c.ellipse(52.0, 42.5, 6.0, 2.0, cw[4])

    # Overhead Brass Miner's Lantern hanging from center of lintel (x=30..33, y=16..23)
    c.vline(31, 16, 17, sl[4])
    c.hline(30, 33, 18, kr[3])
    c.rect(30, 19, 33, 22, og[4])
    c.hline(30, 33, 23, kr[2])
    # Warm lantern light cast on inner edges of timber posts
    c.vline(21, 18, 25, og[3])
    c.vline(42, 18, 25, og[2])

    c.outline_silhouette(ink[0])

    # Bright glowing lantern core
    c.rect(31, 19, 32, 21, yl[5])
    c.px(31, 20, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-min-pck (2x2 = 32x32, Class B)
# Wooden mine tool rack holding iron pickaxes, shovels, and brass oil lamps.
# ---------------------------------------------------------------------------
def make_min_pck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    sl = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Sturdy 3/4 wooden tool rack & bottom tray box (x=4..27, y=10..28)
    c.chamfer_rect(4, 22, 27, 28, 1, wd[2])
    c.rect(5, 23, 26, 26, wd[3])
    c.hline(5, 26, 22, cd[4])
    # Upright rack side posts & upper notched crossbar (y=10..23)
    c.rect(6, 10, 7, 23, wd[4])
    c.rect(24, 10, 25, 23, wd[2])
    c.hline(5, 26, 11, cd[5])
    c.hline(5, 26, 12, wd[3])

    # Tool 1 (Left, x=10): Heavy Iron Miner's Pickaxe upright in rack
    c.vline(10, 7, 25, cd[5])
    c.vline(11, 7, 25, wd[3])
    # Curved forged-steel pickaxe head (x=6..15, y=6..9)
    c.line(6, 9, 10, 6, sl[5])
    c.line(6, 10, 10, 7, sl[4])
    c.line(11, 6, 15, 9, sl[4])
    c.line(11, 7, 15, 10, kr[3])
    c.rect(10, 6, 11, 8, sl[6])

    # Tool 2 (Center, x=16..17): Iron-Bladed Miner's Shovel (blade down in tray)
    c.vline(16, 7, 20, cd[4])
    c.hline(15, 17, 6, cd[5])  # D-handle top
    c.rect(14, 20, 18, 25, sl[4])
    c.vline(14, 20, 24, sl[5])
    c.hline(15, 17, 25, sl[3])

    # Tool 3 (Right-center, x=21): Second angled Pickaxe
    c.line(21, 9, 20, 25, cd[4])
    c.line(18, 10, 24, 8, sl[5])
    c.line(18, 11, 24, 9, kr[3])

    # Lit Brass Miner's Oil Lamp sitting on right tray ledge (x=22..26, y=17..23)
    c.rect(22, 19, 25, 22, og[4])
    c.hline(22, 25, 18, og[3])
    c.hline(22, 25, 22, og[2])

    # Snow touches on crossbar & base corners
    c.hline(5, 8, 10, wh[6])
    c.ellipse(7.0, 27.5, 3.0, 1.1, wh[5])
    c.ellipse(24.5, 27.5, 2.5, 1.0, cw[4])

    c.outline_silhouette(ink[0])

    # Bright lamp glow
    c.px(23, 20, yl[5])
    c.px(23, 19, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-min-trk (3x2 = 48x32, Class B, decal=true)
# Short snow-dusted iron mine rail track laid over rough spruce sleepers.
# ---------------------------------------------------------------------------
def make_min_trk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fl_s = R["flagstone"]
    wd = R["wood"]
    cd = R["cedar"]
    sl = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Flat crushed-stone & frost track ballast bed (decal=true, flat ground strip y=7..24)
    c.chamfer_rect(2, 8, 45, 23, 2, fl_s[1])
    c.chamfer_rect(4, 9, 43, 22, 2, fl_s[2])
    # Subtle gravel pebbles
    for px_x, py_y in ((6, 15), (13, 16), (20, 14), (27, 16), (34, 15), (41, 14)):
        c.px(px_x, py_y, fl_s[3])

    # 6 Rough-hewn transverse spruce timber sleepers (y=6..25)
    for sx in (5, 12, 19, 26, 33, 40):
        c.rect(sx, 6, sx + 3, 25, wd[2])
        c.vline(sx, 6, 25, cd[4])
        c.vline(sx + 1, 6, 25, wd[3])
        c.hline(sx, sx + 2, 6, cd[5])

    # Two Parallel Forged-Iron Rails running horizontally across the sleepers (y=10..12 & y=19..21)
    for ry in (10, 19):
        c.hline(1, 46, ry, sl[5])       # Bright top steel rail head
        c.hline(1, 46, ry + 1, sl[3])   # Rail web
        c.hline(1, 46, ry + 2, kr[1])   # Dark rail flange shadow
        # Iron rail spikes on each sleeper
        for sx in (5, 12, 19, 26, 33, 40):
            c.px(sx + 2, ry - 1, kr[2])
            c.px(sx + 2, ry + 2, sl[4])
    # Metallic specular highlights along upper rail edge
    c.hline(8, 22, 10, sl[6])
    c.hline(25, 38, 19, sl[6])

    # Crisp flat snow patches drifted across corners of track sleepers
    c.ellipse(11.0, 8.0, 4.2, 1.8, wh[5])
    c.hline(9, 13, 7, wh[6])
    c.ellipse(34.5, 23.2, 5.0, 1.8, cw[4])
    c.hline(32, 37, 23, wh[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-min-win (3x3 = 48x48, Class A)
# Timber A-frame mine hoist drum suspending an iron ore bucket over a dark shaft.
# ---------------------------------------------------------------------------
def make_min_win() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    sr = R["straw"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Collared Square Vertical Mine Shaft Mouth on the ground (x=8..39, y=30..44)
    c.chamfer_rect(7, 30, 40, 44, 1, st[2])
    # Timber shaft collar curb
    c.rect(9, 31, 38, 42, wd[3])
    c.hline(9, 38, 31, cd[5])
    # Pitch-dark vertical shaft pit opening!
    c.rect(12, 33, 35, 40, ink[0])
    c.hline(12, 35, 33, dw[1])  # Inner back wall thickness of shaft
    c.hline(12, 35, 34, dw[0])

    # Back diagonal A-frame timber legs (x=10..15 and x=32..37)
    c.line(11, 32, 14, 8, wd[2])
    c.line(12, 32, 15, 8, wd[3])
    c.line(36, 32, 33, 8, dw[2])
    c.line(35, 32, 32, 8, wd[2])

    # Overhead crossbeam & forged-iron pulley wheel (y=6..12)
    c.rect(10, 6, 37, 8, wd[3])
    c.hline(10, 37, 6, cd[5])
    c.hline(11, 18, 5, wh[6])  # Snow dust on top beam
    c.ellipse(23.5, 10.0, 2.5, 2.5, sl[4])
    c.px(23, 10, kr[1])

    # Horizontal Windlass Winding Drum with coiled rope & iron crank handle (y=14..18)
    c.rect(11, 15, 36, 18, wd[3])
    c.hline(11, 36, 15, cd[4])
    # Coiled hemp cable spool in center (x=18..29)
    for rx in range(18, 30):
        c.vline(rx, 14, 18, sr[4] if rx % 2 == 0 else sr[2])
    # Iron crank arm on right side (x=37..41, y=15..21)
    c.hline(36, 39, 16, sl[4])
    c.vline(39, 16, 20, sl[3])
    c.hline(39, 41, 20, cd[5])

    # Vertical hoist rope & Suspended Iron Ore Bucket hovering over the dark shaft! (y=11..35)
    c.vline(23, 11, 24, sr[4])
    c.vline(24, 11, 24, sr[2])
    # Wire bail handle of bucket
    c.line(20, 26, 23, 23, sl[4])
    c.line(27, 26, 24, 23, sl[3])
    # Banded iron ore bucket (x=19..28, y=26..35)
    c.poly([(19, 26), (28, 26), (27, 35), (20, 35)], kr[2])
    c.poly([(20, 26), (24, 26), (23, 35), (20, 35)], sl[3])
    c.hline(19, 28, 26, sl[5])
    c.hline(20, 27, 31, sl[4])
    # Sparkling mithril & frost-crystal ore heaped inside bucket rim
    c.hline(21, 26, 25, sl[6])
    c.px(22, 25, tl[5])
    c.px(25, 25, tl[4])

    # Front A-frame timber legs straddling the shaft foreground (y=8..43)
    c.line(8, 42, 13, 8, cd[4])
    c.line(9, 42, 14, 8, wd[3])
    c.line(39, 42, 34, 8, wd[2])
    c.line(38, 42, 33, 8, wd[3])

    # Snowdrifts around shaft collar corners
    c.ellipse(10.5, 43.2, 4.5, 1.5, wh[5])
    c.ellipse(37.5, 43.2, 4.2, 1.5, cw[4])

    c.outline_silhouette(ink[0])
    c.px(23, 25, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-min-keg (2x2 = 32x32, Class B)
# Pair of banded wooden blasting-powder kegs stamped red beside coiled fuse.
# ---------------------------------------------------------------------------
def make_min_keg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    sl = R["steel"]
    kr = R["kuro"]
    ms = R["moss"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Snow-dusted wooden plank pallet base (x=4..27, y=24..28)
    c.chamfer_rect(4, 24, 27, 28, 1, wd[2])
    c.hline(5, 26, 24, cd[4])

    # Keg 1 (Left, larger upright blasting-powder barrel x=5..16, y=8..25)
    for y in range(9, 26):
        bulge = 1 if 13 <= y <= 21 else 0
        c.hline(6 - bulge, 15 + bulge, y, wd[3])
        c.hline(6 - bulge, 10, y, cd[4])
        c.px(15 + bulge, y, wd[1])
    # Iron barrel hoops on Keg 1
    for hy in (11, 22):
        c.hline(5, 16, hy, sl[3])
        c.hline(6, 10, hy, sl[5])
    # Red blasting-powder warning diamond/band stamped on Keg 1 front!
    c.rect(9, 15, 12, 18, rd[3])
    c.px(10, 16, og[5])
    c.px(11, 17, rd[4])
    # Waterproof olive tarpaulin cloth draped over top of Keg 1 + snow cap
    c.poly([(5, 12), (7, 8), (15, 8), (17, 12), (14, 13), (10, 11), (7, 13)], ms[3])
    c.hline(7, 14, 8, wh[5])
    c.hline(8, 13, 7, wh[6])

    # Keg 2 (Right, slightly shorter banded powder keg x=16..26, y=12..26)
    for y in range(13, 26):
        bulge = 1 if 16 <= y <= 22 else 0
        c.hline(17 - bulge, 25 + bulge, y, wd[3])
        c.hline(17 - bulge, 20, y, cd[3])
        c.px(25 + bulge, y, wd[1])
    # Top 3/4 lid of Keg 2
    c.ellipse(21.0, 13.0, 4.2, 1.6, cd[4])
    c.px(22, 13, kr[1])  # Bung plug
    # Iron hoops & red danger stripe on Keg 2
    c.hline(16, 26, 15, sl[3])
    c.hline(16, 26, 23, sl[3])
    c.hline(16, 26, 19, rd[3])
    c.hline(17, 21, 19, rd[4])

    # Coiled pale-hemp blasting fuse sitting on front-left pallet corner (x=11..18, y=24..27)
    c.ellipse(14.5, 26.0, 3.2, 1.5, yl[3])
    c.ellipse_ring(14.5, 25.8, 2.4, 1.0, yl[5], 20)
    c.line(17, 26, 20, 27, yl[4])

    # Frost clump at base
    c.ellipse(7.0, 27.5, 2.8, 1.0, wh[5])
    c.ellipse(25.0, 27.5, 2.5, 1.0, cw[4])

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-min-sm1 (3x3 = 48x48, Class A)
# Stout stone-and-brick field smelter furnace glowing orange through lower slag vent.
# ---------------------------------------------------------------------------
def make_min_sm1() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    br = R["brick"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Heavy granite hearth foundation slab (x=7..41, y=36..44)
    c.chamfer_rect(7, 37, 41, 44, 2, st[1])
    c.chamfer_rect(8, 36, 40, 42, 2, st[3])
    c.hline(10, 35, 36, st[4])

    # Stout Tapered Cylindrical Stone-and-Brick Bloomery Furnace Stack (x=11..34, y=8..38)
    for y in range(9, 39):
        t = (y - 9) / 29.0
        hw = int(round(7.5 + 4.0 * t))
        cx = 22
        xl, xr = cx - hw, cx + hw
        for x in range(xl, xr + 1):
            nx = (x - xl) / max(1, xr - xl)
            # Alternating masonry courses of refractory brick & dark fjord stone
            is_brick = ((y // 3) + (x // 4)) % 2 == 0
            if nx < 0.30:
                col = br[4] if is_brick else st[4]
            elif nx < 0.68:
                col = br[3] if is_brick else st[3]
            else:
                col = br[1] if is_brick else st[1]
            c.px(x, y, col)
        # Horizontal mortar lines every 4px
        if y % 4 == 0:
            c.hline(xl, xr, y, kr[1])

    # Heavy Forged-Iron Tension Hoops binding the furnace stack
    for hy, hw in ((14, 8), (24, 10)):
        c.hline(22 - hw, 22 + hw, hy, kr[2])
        c.hline(22 - hw, 22, hy - 1, sl[4])

    # Top 3/4 Furnace Chimney Collar & Glowing Throat (y=6..10)
    c.ellipse(22.0, 8.5, 8.2, 2.6, st[4])
    c.ellipse(22.0, 8.5, 6.0, 1.6, rd[2])
    c.ellipse(22.0, 8.5, 4.0, 1.0, og[4])

    # Side Iron Ingot Casting Trough on lower-right (x=33..41, y=35..41)
    c.rect(33, 36, 41, 41, kr[2])
    c.rect(34, 37, 40, 39, og[4])  # Glowing molten metal ingot!
    c.hline(35, 39, 38, og[5])

    # Arched Lower Front Firebox / Slag Vent blazing orange-white! (x=17..27, y=27..38)
    c.ellipse(22.0, 31.0, 5.5, 4.0, st[1])
    c.rect(17, 31, 27, 38, st[1])
    c.ellipse(22.0, 32.0, 4.0, 3.2, rd[3])
    c.rect(18, 32, 26, 38, rd[3])
    c.rect(19, 33, 25, 38, og[4])
    c.rect(20, 34, 24, 38, og[5])
    # Warm glow spilling onto hearth stones in front of vent
    c.hline(18, 26, 39, og[3])
    c.hline(19, 25, 40, br[4])

    # Unmelted snow patches only on cold outer corners of foundation
    c.ellipse(9.5, 43.2, 3.5, 1.2, wh[5])
    c.ellipse(39.0, 43.5, 2.8, 1.0, cw[4])

    c.outline_silhouette(ink[0])

    # White-hot furnace core & rising chimney ember sparks post-outline
    c.rect(21, 35, 23, 37, yl[5])
    c.px(22, 36, wh[6])
    c.px(21, 5, og[5])
    c.px(24, 4, rd[4])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-min-lmp (2x3 = 32x48, Class A)
# Braced timber mine signpost hanging a bright golden brass miner's lantern.
# ---------------------------------------------------------------------------
def make_min_lmp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    sl = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Stone & snow footing (x=5..21, y=38..45)
    c.chamfer_rect(5, 39, 18, 44, 1, st[2])
    c.hline(6, 17, 39, st[4])
    c.ellipse(11.5, 43.5, 6.5, 1.8, wh[5])
    c.hline(7, 15, 42, wh[6])

    # Tall squared spruce upright post (x=9..12, y=6..41)
    c.rect(9, 6, 12, 41, wd[3])
    c.vline(9, 6, 41, cd[5])
    c.vline(10, 6, 41, cd[4])
    c.vline(12, 6, 41, dw[1])

    # Horizontal upper gallows arm & diagonal timber knee-brace (y=8..18)
    c.rect(7, 9, 25, 11, wd[3])
    c.hline(7, 25, 9, cd[5])
    # Snow cap along top of signpost arm & post cap!
    c.hline(8, 24, 8, wh[5])
    c.hline(9, 21, 7, wh[6])
    # Diagonal knee brace (x=13..18, y=12..17)
    c.line(13, 17, 18, 12, cd[4])
    c.line(13, 18, 19, 12, wd[3])
    # Iron bolt bracket
    c.rect(9, 9, 12, 11, sl[3])
    c.px(10, 10, sl[5])

    # Nailed directional wooden mine signboard on middle of post (x=5..16, y=24..28)
    c.poly([(5, 24), (15, 24), (17, 26), (15, 28), (5, 28)], cd[4])
    c.hline(5, 15, 24, cd[6])
    c.hline(7, 13, 26, dw[2])  # Carved text/arrow line
    c.px(10, 26, sl[5])

    # Hanging Golden-Brass Miner's Lantern (x=20..26, y=12..23)
    c.vline(23, 12, 13, sl[4])
    # Brass dome hood
    c.poly([(21, 14), (25, 14), (26, 16), (20, 16)], ch[6])
    c.hline(21, 24, 14, og[5])
    # Bright glowing lantern glass cylinder & protective brass wire cage
    c.rect(21, 17, 25, 21, og[4])
    c.vline(20, 17, 21, ch[4])
    c.vline(26, 17, 21, ch[3])
    # Brass base cup
    c.rect(21, 22, 25, 23, ch[5])

    c.outline_silhouette(ink[0])

    # Radiant golden-white lantern core
    c.rect(22, 18, 24, 20, yl[5])
    c.px(23, 19, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-min-mth", 3, 2, "Class B", make_min_mth),
    ("sn-w03-min-cry", 3, 2, "Class B", make_min_cry),
    ("sn-w03-min-crt", 3, 2, "Class B", make_min_crt),
    ("sn-w03-min-ent", 4, 3, "Class A", make_min_ent),
    ("sn-w03-min-pck", 2, 2, "Class B", make_min_pck),
    ("sn-w03-min-trk", 3, 2, "Class B (decal)", make_min_trk),
    ("sn-w03-min-win", 3, 3, "Class A", make_min_win),
    ("sn-w03-min-keg", 2, 2, "Class B", make_min_keg),
    ("sn-w03-min-sm1", 3, 3, "Class A", make_min_sm1),
    ("sn-w03-min-lmp", 2, 3, "Class A", make_min_lmp),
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
    cell_w, cell_h = 360, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"SN03 Glacier Aurora Runes - Batch {BATCH_NAME} Snowfield Mithril Mine & Hoist (4x QA | snow-north.json)",
        fill=(230, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 33, 50, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 48, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 60, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 128, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 44, 64, 255), outline=(96, 128, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 208, 255))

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
