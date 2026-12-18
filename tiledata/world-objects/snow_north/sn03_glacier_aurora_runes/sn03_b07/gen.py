#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b07.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b07
Title: 북방 주술사·세이드르 예언 제단·룬 주사위·사슴뿔 지팡이 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respecting decal=true on sei-run and sei-cir)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "sn03_b07"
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
# 1. sn-w03-sei-alt (3x2 = 48x32, Class B)
# Fur-draped dark slate altar set with bone rune tiles, white candles, and smoking bowl.
# ---------------------------------------------------------------------------
def make_sei_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["stone"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    rd = R["red"]
    ch = R["cha"]
    tl = R["teal"]
    ink = R["ink"]

    # Stepped slate base plinth (y=24..28)
    c.chamfer_rect(4, 24, 43, 28, 1, kr[2])
    c.hline(5, 42, 24, kr[4])
    # Slate altar front elevation (y=16..24)
    c.rect(6, 16, 41, 24, kr[2])
    c.rect(7, 17, 13, 23, kr[3])
    c.rect(34, 17, 40, 23, kr[1])
    # Slate 3/4 top slab (y=9..16)
    c.chamfer_rect(5, 9, 42, 16, 2, kr[4])
    c.hline(7, 40, 9, st[4])
    c.hline(5, 42, 16, kr[1])

    # Shaggy reindeer/wolf fur runner draped across top & hanging down center front!
    c.poly([(15, 9), (32, 9), (34, 16), (31, 24), (27, 22), (24, 25), (20, 22), (16, 24), (14, 16)], cd[3])
    c.poly([(16, 9), (31, 9), (32, 15), (29, 22), (24, 23), (18, 22), (15, 15)], cd[5])
    c.poly([(18, 10), (29, 10), (30, 15), (26, 20), (21, 20), (17, 15)], cr[4])
    # Fur texture flecks
    for fx, fy in ((19, 12), (23, 11), (27, 13), (21, 18), (25, 19)):
        c.px(fx, fy, cd[4])

    # Scattered ivory bone rune tiles on the fur runner
    for bx, by in ((20, 12), (24, 13), (27, 11), (22, 15), (26, 14)):
        c.rect(bx, by, bx + 1, by + 1, yl[5])
        c.px(bx, by, rd[3] if bx % 2 == 0 else tl[4])

    # Left cluster of white tallow ritual candles (x=8..13, y=4..14)
    c.rect(9, 8, 10, 13, wh[5])
    c.vline(9, 8, 13, wh[6])
    c.rect(12, 10, 13, 14, cr[5])
    # Candle flames
    c.vline(9, 5, 7, og[4])
    c.px(9, 6, og[5])
    c.vline(12, 7, 9, og[4])
    c.px(12, 8, og[5])

    # Right bronze offering bowl with rising cyan spirit smoke (x=34..39)
    c.ellipse(36.5, 13.0, 3.2, 1.8, ch[4])
    c.ellipse(36.5, 12.2, 2.6, 1.2, ch[6])
    c.hline(35, 38, 12, tl[4])

    # Snow touches at base corners
    c.ellipse(7.5, 27.5, 3.5, 1.2, wh[5])
    c.ellipse(39.5, 27.5, 3.2, 1.2, cw[4])
    # Carved rune glyphs on slate front wings
    c.vline(10, 19, 22, tl[4])
    c.px(11, 20, tl[4])
    c.vline(37, 19, 22, tl[3])
    c.px(36, 20, tl[3])

    c.outline_silhouette(ink[0])

    # Wispy cyan spirit smoke & bright candle cores post-outline
    c.px(9, 6, wh[6])
    c.px(12, 8, wh[6])
    for sx, sy in ((36, 10), (37, 8), (36, 6), (38, 5)):
        c.px(sx, sy, tl[5])
    c.px(37, 9, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-sei-stf (2x3 = 32x48, Class A)
# Carved birch stand holding tall antler-crowned Nordic seer staffs hung with charms.
# ---------------------------------------------------------------------------
def make_sei_stf() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    cr = R["cream"]
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Carved 3/4 birch & dark-spruce rack base (y=32..44)
    c.chamfer_rect(5, 39, 26, 44, 1, wd[2])
    c.chamfer_rect(6, 38, 25, 42, 1, cd[4])
    c.hline(7, 24, 38, cd[6])
    # Side uprights & front rail of staff stand
    c.rect(7, 30, 8, 41, wd[3])
    c.rect(23, 30, 24, 41, wd[2])
    c.hline(7, 24, 32, cd[5])
    c.hline(7, 24, 33, wd[3])

    # Staff 1 (Left, x=10): Iron Volva distaff cage & dark raven feathers
    c.vline(10, 14, 40, wd[4])
    c.vline(9, 15, 40, cd[5])
    # Iron distaff basket head (y=9..15)
    c.ellipse_ring(9.5, 11.5, 2.5, 3.0, st[4], 24)
    c.vline(9, 8, 14, st[5])
    # Hanging red cord & raven feather
    c.vline(7, 14, 18, rd[3])
    c.vline(7, 18, 21, kr[2])

    # Staff 3 (Right, x=21): Curved bone horn & talisman beads
    c.vline(21, 15, 40, wd[3])
    c.vline(20, 15, 40, cd[4])
    c.line(21, 14, 24, 10, yl[4])
    c.line(21, 14, 19, 11, yl[5])
    c.vline(23, 15, 19, rd[4])
    c.px(23, 20, yl[5])

    # Staff 2 (Center prominent, x=15..16): Tall Antler-Crowned Seidr Staff with Aurora Orb!
    c.vline(15, 13, 41, cd[5])
    c.vline(16, 13, 41, wd[3])
    # Red & bone bindings on shaft
    for by in (17, 24, 32):
        c.hline(15, 16, by, rd[3])
        c.px(15, by + 1, yl[5])
    # Wide branching bleached reindeer antlers crowning top (y=4..13)
    c.line(15, 12, 10, 8, yl[4])
    c.line(10, 8, 9, 4, yl[5])
    c.line(12, 10, 12, 5, yl[5])
    c.line(16, 12, 21, 8, yl[3])
    c.line(21, 8, 22, 4, yl[5])
    c.line(19, 10, 19, 5, yl[4])
    # Dangling feather & bone charm under left antler
    c.vline(12, 12, 16, kr[2])
    c.px(12, 17, yl[5])

    # Snow at stand base
    c.ellipse(9.0, 43.2, 3.5, 1.3, wh[5])
    c.ellipse(22.5, 43.5, 3.0, 1.2, cw[4])

    c.outline_silhouette(ink[0])

    # Glowing aurora crystal orb cradled between the center antlers
    c.ellipse(15.5, 8.5, 2.0, 2.0, tl[4])
    c.px(15, 8, tl[5])
    c.px(16, 9, fl[6])
    c.px(15, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-sei-drm (2x2 = 32x32, Class B)
# Oval reindeer-hide shaman frame drum painted with red ochre solar symbols on stand.
# ---------------------------------------------------------------------------
def make_sei_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Wooden cradle stand legs (y=20..28)
    c.chamfer_rect(6, 24, 25, 28, 1, wd[2])
    c.hline(7, 24, 24, cd[4])
    c.line(8, 26, 11, 19, wd[4])
    c.line(9, 26, 12, 19, cd[5])
    c.line(23, 26, 20, 19, wd[2])
    c.line(22, 26, 19, 19, wd[3])

    # Oval bent-birch shaman drum tilted in 3/4 view (cx=15.0, cy=14.5, rx=7.8, ry=9.5)
    # Back 3D depth rim
    c.ellipse(16.2, 15.0, 7.6, 9.4, ch[3])
    # Bent wood outer hoop
    c.ellipse(15.0, 14.5, 7.6, 9.4, ch[5])
    # Stretched pale reindeer-hide head
    c.ellipse(14.8, 14.5, 6.4, 8.0, yl[4])
    c.ellipse(14.3, 13.8, 5.2, 6.6, yl[5])
    # Rawhide rim lacing ticks
    for ang_deg in range(0, 360, 36):
        ar = math.radians(ang_deg)
        lx = int(round(15.0 + 7.0 * math.cos(ar)))
        ly = int(round(14.5 + 8.7 * math.sin(ar)))
        c.px(lx, ly, cr[5])

    # Red ochre painted Nordic/Sami solar wheel & horned reindeer motifs!
    # Central solar diamond & cardinal rays
    c.hline(10, 19, 14, rd[3])
    c.vline(15, 8, 20, rd[3])
    c.frame(14, 13, 16, 15, rd[2])
    # Tiny red ochre reindeer motif in upper-left quadrant & sun dots
    c.hline(11, 13, 11, rd[2])
    c.px(11, 10, rd[3])
    c.px(13, 12, rd[2])
    c.px(17, 11, rd[3])
    c.px(12, 17, rd[3])
    c.px(17, 17, rd[2])

    # Bone T-mallet drumstick leaning on lower right (x=21..26, y=18..27)
    c.line(22, 19, 25, 27, yl[4])
    c.rect(20, 18, 23, 19, cr[5])
    c.px(20, 18, wh[6])

    # Frost dust at base
    c.ellipse(8.0, 27.5, 2.8, 1.0, wh[5])
    c.ellipse(23.5, 27.5, 2.5, 1.0, cw[4])

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-sei-pot (2x2 = 32x32, Class B)
# Suspended iron pot bubbling with glowing pale-teal frost elixir over pale embers.
# ---------------------------------------------------------------------------
def make_sei_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    og = R["orange"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Hearth stone ring & snow rim (y=21..28)
    c.ellipse(15.5, 25.0, 10.5, 3.4, st[2])
    c.ellipse(15.5, 24.8, 7.5, 2.2, kr[1])
    # Individual hearth cobbles
    for hx, hy in ((7, 25), (10, 27), (15, 27), (20, 27), (24, 25), (8, 23), (23, 23)):
        c.ellipse(hx, hy, 2.2, 1.4, st[3])
        c.px(hx - 1, hy - 1, wh[5])
    # Glowing pale embers inside hearth
    c.ellipse(15.5, 25.0, 5.2, 1.5, rd[2])
    for ex, ey in ((13, 25), (15, 25), (17, 25), (16, 24)):
        c.px(ex, ey, og[4])
    c.px(15, 25, og[5])

    # Tripod wooden/iron poles meeting at apex (y=4..27)
    c.line(5, 26, 15, 4, wd[3])
    c.line(6, 26, 15, 5, cd[4])
    c.line(26, 26, 16, 4, wd[2])
    c.line(16, 5, 16, 12, sl[4])  # Iron hanging chain

    # Suspended forged-iron cauldron (x=10..21, y=13..22)
    c.ellipse(15.5, 18.0, 5.8, 4.5, kr[2])
    c.ellipse(14.8, 17.8, 4.6, 3.8, kr[3])
    c.px(12, 17, sl[4])
    c.px(12, 18, sl[4])
    # Cauldron 3/4 open rim (y=13..16)
    c.ellipse(15.5, 14.5, 5.5, 2.0, sl[3])
    c.ellipse(15.5, 14.5, 4.4, 1.3, tl[3])

    # Tripod front-left pole lashings at top
    c.rect(14, 5, 17, 6, rd[3])

    c.outline_silhouette(ink[0])

    # Bubbling luminous pale-teal frost elixir & rising vapor (post-outline!)
    c.hline(12, 19, 14, tl[4])
    c.hline(13, 18, 15, tl[5])
    c.px(14, 14, fl[6])
    c.px(17, 14, wh[6])
    c.px(15, 13, fl[6])
    # Rising magic steam motes
    c.px(13, 11, tl[5])
    c.px(18, 10, tl[4])
    c.px(14, 9, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-sei-tot (2x4 = 32x64, Class A)
# Tall snow-dusted carved cedar spirit pole topped with antler crown and hanging feathers.
# ---------------------------------------------------------------------------
def make_sei_tot() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["stone"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Stone & snow cairn footing (y=51..60)
    c.ellipse(15.5, 58.0, 11.0, 3.2, cw[1])
    c.chamfer_rect(7, 52, 24, 58, 2, st[2])
    c.chamfer_rect(8, 51, 23, 56, 2, st[4])
    c.ellipse(10.0, 57.5, 4.5, 1.8, wh[5])
    c.ellipse(21.5, 57.8, 4.0, 1.6, wh[4])

    # Main carved cedar totem trunk (x=11..20, y=15..53)
    c.rect(11, 16, 20, 53, wd[3])
    c.vline(11, 16, 53, cd[4])
    c.vline(12, 16, 53, cd[5])
    c.vline(19, 16, 53, wd[2])
    c.vline(20, 16, 53, dw[1])

    # Lower Carving: Snarling Wolf Spirit Head (y=36..50)
    c.chamfer_rect(10, 37, 21, 49, 1, cd[3])
    # Wolf ears
    c.poly([(10, 38), (12, 34), (14, 38)], cd[5])
    c.poly([(17, 38), (19, 34), (21, 38)], wd[3])
    # Wolf snout & fangs
    c.rect(13, 43, 18, 48, cd[4])
    c.rect(14, 43, 17, 45, cd[5])
    c.rect(14, 46, 17, 48, dw[1])
    c.px(14, 47, yl[5])
    c.px(17, 47, yl[5])

    # Painted Red Ochre & Bone Knotwork Band (y=31..35)
    c.rect(11, 31, 20, 35, rd[2])
    for kx in range(12, 20, 2):
        c.px(kx, 32, yl[4])
        c.px(kx + 1, 34, yl[4])

    # Upper Carving: Odin's Raven Spirit with Outstretched Wing Shoulders (y=17..30)
    # Carved wooden wing projections on sides + dangling feather charms!
    c.poly([(5, 20), (11, 19), (11, 25), (7, 24)], kr[3])
    c.hline(6, 10, 20, kr[5])
    c.poly([(20, 19), (26, 20), (24, 24), (20, 25)], kr[2])
    # Hanging feathers & bone beads under wings
    for fx in (7, 9):
        c.vline(fx, 25, 31, kr[2])
        c.px(fx, 26, rd[4])
        c.px(fx, 32, yl[5])
    for fx in (22, 24):
        c.vline(fx, 25, 31, kr[1])
        c.px(fx, 26, rd[3])
        c.px(fx, 32, yl[4])

    # Raven head & curved beak protruding in 3/4 relief
    c.chamfer_rect(11, 17, 20, 29, 1, kr[2])
    c.vline(12, 18, 28, kr[4])
    # Curved raven beak
    c.poly([(14, 21), (17, 21), (16, 27), (15, 27)], yl[3])
    c.vline(15, 21, 26, yl[5])

    # Top Antler Crown & Snow Cap (y=4..17)
    c.chamfer_rect(10, 14, 21, 17, 1, cd[5])
    c.hline(11, 19, 14, wh[6])
    # Grand branching bleached reindeer antlers
    c.line(13, 14, 7, 8, yl[4])
    c.line(7, 8, 6, 4, yl[5])
    c.line(9, 10, 9, 5, yl[5])
    c.line(12, 12, 12, 6, yl[5])
    c.line(18, 14, 24, 8, yl[3])
    c.line(24, 8, 25, 4, yl[5])
    c.line(22, 10, 22, 5, yl[4])
    c.line(19, 12, 19, 6, yl[4])

    c.outline_silhouette(ink[0])

    # Glowing spirit eyes on Raven & Wolf carvings
    c.px(13, 20, tl[5])
    c.px(18, 20, tl[5])
    c.px(13, 40, fl[6])
    c.px(18, 40, fl[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-sei-run (2x2 = 32x32, Class B, decal=true)
# Flat pale sheepskin cloth spread with scattered ivory rune stones and crystal pendant.
# ---------------------------------------------------------------------------
def make_sei_run() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    fl = R["foliage"]
    st = R["steel"]
    ink = R["ink"]

    # Flat organic leg-flapped sheepskin pelt (no vertical walls, crisp flat decal)
    c.ellipse(15.5, 16.0, 9.8, 8.2, cr[3])
    # Four corner leg flaps of natural pelt
    for lx, ly in ((6, 9), (25, 9), (6, 23), (25, 23)):
        c.ellipse(lx, ly, 3.0, 2.2, cr[3])
        c.ellipse(lx, ly, 2.0, 1.4, cr[5])
    # Soft fluffy sheepskin interior
    c.ellipse(15.5, 15.8, 8.6, 7.0, cr[5])
    c.ellipse(15.0, 15.2, 7.2, 5.8, wh[5])
    # Fleece curl texture dots
    for fx, fy in ((10, 13), (21, 14), (11, 19), (20, 19), (15, 21), (16, 10)):
        c.px(fx, fy, cw[3])

    # Painted faint crimson divination ring on the hide
    c.ellipse_ring(15.0, 15.8, 5.5, 4.4, rd[3], 40)

    # Scattered flat ivory rune stones with tiny glyphs
    stones = [
        (12, 13, rd[2]),
        (16, 12, tl[3]),
        (18, 16, rd[2]),
        (13, 17, tl[3]),
        (15, 15, rd[3]),
        (10, 16, rd[2]),
    ]
    for sx, sy, gcol in stones:
        c.rect(sx, sy, sx + 1, sy + 1, yl[5])
        c.px(sx + 1, sy + 1, yl[3])
        c.px(sx, sy, gcol)

    # Silver-corded aurora crystal pendant lying flat on upper-right flap
    c.line(19, 10, 23, 8, st[3])
    c.line(20, 12, 23, 8, st[3])
    c.rect(21, 10, 23, 12, tl[4])

    c.outline_silhouette(ink[1])

    # Crisp crystal pendant glint & glowing rune accents
    c.px(22, 11, fl[6])
    c.px(21, 10, wh[6])
    c.px(16, 12, tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-sei-hrb (3x3 = 48x48, Class A)
# Birch pole frame hung with dried snow-herbs, rowan berries, and small bone amulets.
# ---------------------------------------------------------------------------
def make_sei_hrb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kn = R["kinari"]
    cr = R["cream"]
    wd = R["wood"]
    ch = R["cha"]
    md = R["midori"]
    ms = R["moss"]
    rd = R["red"]
    gl = R["glass"]
    yl = R["yellow"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Stone footing blocks & snow patches at base of A-frame poles (y=39..44)
    for bx in (8, 39):
        c.ellipse(bx, 42.5, 4.8, 2.0, st[2])
        c.ellipse(bx, 41.8, 3.8, 1.5, st[4])
        c.ellipse(bx - 1, 43.0, 2.8, 1.1, wh[5])

    # Back diagonal brace poles (shaded birch)
    c.line(11, 41, 14, 8, kn[2])
    c.line(36, 41, 33, 8, kn[2])

    # Two horizontal birch crossbars (y=11..12 and y=25..26)
    for cy in (11, 25):
        c.hline(6, 41, cy, cr[5])
        c.hline(6, 41, cy + 1, kn[3])
        for lx in range(9, 40, 6):
            c.px(lx, cy, wd[2])  # Birch bark lenticels

    # Hanging items on Upper Crossbar (y=13..23)
    # 1. Dried sage herb bundle (x=14..17)
    c.vline(15, 11, 13, ch[5])
    c.poly([(15, 13), (17, 13), (18, 21), (13, 21)], md[4])
    c.vline(15, 14, 21, md[6])
    c.vline(17, 14, 21, md[2])
    # 2. Scarlet rowan-berry cluster (x=20..23)
    c.vline(21, 11, 14, ch[4])
    c.line(21, 14, 19, 17, md[3])
    c.line(21, 14, 23, 17, md[3])
    for rx, ry in ((19, 18), (21, 17), (23, 18), (20, 20), (22, 20), (21, 21)):
        c.px(rx, ry, rd[4])
        c.px(rx + 1, ry, rd[2])
    c.px(20, 18, rd[5])
    # 3. Small bone skull amulet (x=26..28)
    c.vline(27, 11, 15, rd[3])
    c.rect(26, 16, 28, 18, yl[5])
    c.px(26, 17, wd[1])
    c.px(28, 17, wd[1])
    c.vline(27, 19, 21, yl[4])
    # 4. Dried frost-herb bundle (x=31..34)
    c.vline(32, 11, 13, ch[5])
    c.poly([(32, 13), (33, 13), (35, 22), (30, 22)], ms[4])
    c.vline(32, 14, 22, ms[5])

    # Hanging items on Lower Crossbar (y=27..38)
    # 1. Blue frost-mushroom string (x=13..15)
    c.vline(14, 25, 36, ch[4])
    for my in (29, 33, 36):
        c.hline(13, 15, my, gl[5])
        c.px(14, my - 1, gl[6])
        c.px(14, my + 1, yl[4])
    # 2. Wide rosemary/juniper bundle (x=19..23)
    c.vline(21, 25, 27, rd[3])
    c.poly([(20, 27), (22, 27), (24, 37), (18, 37)], md[3])
    c.vline(20, 28, 37, md[5])
    c.vline(22, 28, 36, md[4])
    # 3. Antler & bone ring talisman (x=27..30)
    c.vline(28, 25, 28, ch[5])
    c.ellipse_ring(28.5, 31.5, 2.5, 2.5, yl[5], 20)
    c.vline(28, 34, 37, rd[4])
    # 4. Rowan berry & herb bunch (x=33..36)
    c.vline(34, 25, 28, ch[4])
    c.poly([(34, 28), (35, 28), (36, 35), (32, 35)], ms[3])
    for rx, ry in ((33, 35), (35, 35), (34, 37)):
        c.px(rx, ry, rd[4])

    # Front main birch upright poles & rawhide lashings
    for px_top, px_bot in ((10, 7), (37, 40)):
        c.line(px_bot, 42, px_top, 6, kn[3])
        c.line(px_bot + 1, 42, px_top + 1, 6, cr[5])
        for ly in range(10, 40, 6):
            t = (ly - 6) / 36.0
            bx = int(round(px_top + (px_bot - px_top) * t))
            c.px(bx + 1, ly, wd[2])
    # Rawhide lashings at crossbar intersections & snow caps on pole tips
    for ix, iy in ((9, 11), (38, 11), (8, 25), (39, 25)):
        c.rect(ix, iy, ix + 2, iy + 2, rd[3])
    c.hline(10, 12, 6, wh[6])
    c.hline(37, 39, 6, wh[6])

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-sei-inc (2x2 = 32x32, Class B)
# Interlocked bleached antlers cradling a steaming bronze censer with cyan smoke.
# ---------------------------------------------------------------------------
def make_sei_inc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["stone"]
    yl = R["yellow"]
    cr = R["cream"]
    ch = R["cha"]
    og = R["orange"]
    ms = R["moss"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    ink = R["ink"]

    # Slate disk base (y=23..28)
    c.ellipse(15.5, 26.0, 9.5, 2.5, kr[2])
    c.ellipse(15.5, 25.2, 8.5, 2.0, st[3])
    c.ellipse(9.0, 27.2, 3.0, 1.1, wh[5])

    # Back antler tines
    c.line(15, 23, 8, 15, yl[3])
    c.line(8, 15, 7, 11, yl[5])
    c.line(16, 23, 23, 15, yl[3])
    c.line(23, 15, 24, 11, yl[4])

    # Spherical patinated bronze spirit censer nestled in the center (x=11..20, y=12..21)
    c.ellipse(15.5, 17.0, 4.8, 4.2, ch[4])
    c.ellipse(14.8, 16.5, 3.6, 3.2, ch[6])
    c.px(17, 18, ms[3])
    c.px(18, 17, ms[2])
    # Pierced bronze lid & glowing cyan vents
    c.ellipse(15.5, 13.5, 3.8, 1.6, og[4])
    c.rect(15, 11, 16, 12, og[5])

    # Front interlocked bleached reindeer antlers wrapping around censer lower belly!
    c.line(7, 25, 14, 20, yl[4])
    c.line(7, 24, 14, 19, yl[5])
    c.line(10, 22, 9, 17, cr[5])
    c.line(24, 25, 17, 20, yl[3])
    c.line(24, 24, 17, 19, yl[4])
    c.line(21, 22, 22, 17, yl[5])

    c.outline_silhouette(ink[0])

    # Glowing vents & curling cyan spirit incense smoke (post-outline!)
    c.px(14, 14, tl[5])
    c.px(16, 14, fl[6])
    c.px(18, 14, tl[4])
    for sx, sy, scol in (
        (15, 9, tl[5]),
        (16, 9, fl[6]),
        (14, 8, tl[4]),
        (15, 7, wh[6]),
        (17, 6, tl[5]),
        (16, 5, fl[6]),
        (14, 4, tl[4]),
    ):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-sei-shf (3x2 = 48x32, Class B)
# Dark wooden seer cabinet stocked with glowing blue vials, skulls, and birch scrolls.
# ---------------------------------------------------------------------------
def make_sei_shf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    ink = R["ink"]

    # Main 3/4 dark spruce cabinet carcass (x=5..42, y=6..28)
    # Top plank plane (y=6..10)
    c.chamfer_rect(5, 6, 42, 10, 1, wd[4])
    c.hline(6, 41, 6, cd[5])
    c.hline(5, 42, 10, dw[2])
    # Cabinet front frame & dark recessed back wall
    c.rect(6, 11, 41, 27, dw[2])
    c.rect(9, 12, 38, 18, dw[0])   # Upper shelf recess
    c.rect(9, 20, 38, 26, dw[0])   # Lower shelf recess
    # Middle divider shelf & vertical stile
    c.hline(8, 39, 19, wd[4])
    c.vline(23, 12, 26, dw[3])
    c.vline(24, 12, 26, dw[1])
    # Side carved Nordic posts & feet
    c.rect(6, 11, 8, 28, wd[3])
    c.vline(6, 11, 28, cd[4])
    c.rect(39, 11, 41, 28, dw[2])
    c.hline(9, 38, 27, wd[3])

    # Items on top of cabinet: Small horned skull & lit candle + snow patch on left
    c.poly([(5, 8), (11, 6), (14, 8), (9, 9)], wh[5])
    c.hline(7, 12, 6, wh[6])
    # Small skull on top-right (x=31..35, y=4..8)
    c.rect(32, 5, 35, 8, yl[5])
    c.px(32, 7, dw[1])
    c.px(34, 7, dw[1])
    c.line(31, 5, 29, 4, yl[4])
    c.line(36, 5, 38, 4, yl[4])
    # Candle on top-center (x=21, y=3..8)
    c.vline(21, 5, 8, wh[5])
    c.px(21, 4, og[5])

    # Upper Shelf Left (x=10..22, y=13..18): Glowing blue & cyan elixir vials!
    for vx, vcol, hcol in ((11, bl[4], bl[5]), (15, tl[4], tl[5]), (19, bl[3], gl_c := R["glass"][5])):
        c.rect(vx, 15, vx + 2, 18, vcol)
        c.px(vx + 1, 14, yl[4])  # Cork stopper
        c.px(vx, 16, hcol)

    # Upper Shelf Right (x=26..37, y=13..18): Raven skull & bound grimoire
    c.rect(27, 15, 30, 18, yl[4])
    c.hline(28, 31, 16, yl[5])
    c.px(28, 16, dw[0])
    c.rect(33, 13, 37, 18, rd[2])
    c.vline(34, 13, 18, og[4])

    # Lower Shelf Left (x=10..22, y=21..26): Stacked pale-birch rune scrolls tied with red ribbons
    for sx, sy in ((11, 24), (15, 24), (19, 24), (13, 22), (17, 22)):
        c.rect(sx, sy, sx + 2, sy + 1, cr[5])
        c.px(sx + 1, sy, rd[3])

    # Lower Shelf Right (x=26..37, y=21..26): Amber jar & glowing frost orb jar
    c.rect(27, 22, 30, 26, og[3])
    c.hline(27, 30, 21, wd[4])
    c.px(28, 23, og[5])
    c.rect(33, 22, 36, 26, tl[3])
    c.hline(33, 36, 21, wd[4])

    c.outline_silhouette(ink[0])

    # Post-outline potion glows & candle flame spark
    c.px(15, 16, fl[6])
    c.px(11, 15, wh[6])
    c.px(34, 24, fl[6])
    c.px(34, 23, wh[6])
    c.px(21, 3, og[4])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-sei-cir (3x3 = 48x48, Class B, decal=true)
# Flat painted crimson ochre ritual ring edged with tiny frost candles.
# ---------------------------------------------------------------------------
def make_sei_cir() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    tl = R["teal"]
    ink = R["ink"]

    cx, cy = 23.5, 24.0
    # Flat trampled ritual snow patch (subtle ground ellipse decal)
    c.ellipse(cx, cy, 19.5, 17.5, cw[3])
    c.ellipse(cx, cy, 17.8, 15.8, wh[4])
    c.ellipse(cx - 0.5, cy - 0.5, 15.0, 13.2, wh[5])

    # Painted crimson-red ochre concentric ritual rings on the snow
    c.ellipse_ring(cx, cy, 15.5, 13.8, mp[3], 120)
    c.ellipse_ring(cx, cy, 14.8, 13.1, rd[3], 120)
    c.ellipse_ring(cx, cy, 10.8, 9.5, rd[2], 96)

    # 8 Vegvisir-style Nordic rune staves radiating from center!
    for ang_deg in range(0, 360, 45):
        ar = math.radians(ang_deg)
        x1 = int(round(cx + 3.0 * math.cos(ar)))
        y1 = int(round(cy + 2.6 * math.sin(ar)))
        x2 = int(round(cx + 10.0 * math.cos(ar)))
        y2 = int(round(cy + 8.8 * math.sin(ar)))
        c.line(x1, y1, x2, y2, rd[2])
        # Crossbar prong at stave tip
        px_p = int(round(-2.0 * math.sin(ar)))
        py_p = int(round(2.0 * math.cos(ar)))
        c.line(x2 - px_p, y2 - py_p, x2 + px_p, y2 + py_p, mp[3])

    # Outer rune ticks between the two outer crimson rings
    for ang_deg in range(15, 360, 30):
        ar = math.radians(ang_deg)
        rx = int(round(cx + 13.0 * math.cos(ar)))
        ry = int(round(cy + 11.5 * math.sin(ar)))
        c.px(rx, ry, rd[3])
        c.px(rx + 1, ry, mp[2])

    # Central crimson diamond bind-rune
    c.frame(22, 22, 25, 25, rd[2])
    c.px(23, 23, rd[4])
    c.px(24, 24, rd[4])

    # 6 tiny squat frost candles melted into the snow perimeter
    candle_angles = [0, 60, 120, 180, 240, 300]
    candle_pts: list[tuple[int, int]] = []
    for ang_deg in candle_angles:
        ar = math.radians(ang_deg)
        kx = int(round(cx + 16.5 * math.cos(ar)))
        ky = int(round(cy + 14.5 * math.sin(ar)))
        candle_pts.append((kx, ky))
        c.rect(kx - 1, ky, kx + 1, ky + 2, cr[5])
        c.px(kx - 1, ky, wh[6])

    c.outline_silhouette(ink[2])

    # Tiny flickering candle flames (post-outline so tops glow cleanly!)
    for kx, ky in candle_pts:
        c.px(kx, ky - 1, og[5])
        c.px(kx, ky - 2, og[3])
    c.px(23, 23, tl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-sei-alt", 3, 2, "Class B", make_sei_alt),
    ("sn-w03-sei-stf", 2, 3, "Class A", make_sei_stf),
    ("sn-w03-sei-drm", 2, 2, "Class B", make_sei_drm),
    ("sn-w03-sei-pot", 2, 2, "Class B", make_sei_pot),
    ("sn-w03-sei-tot", 2, 4, "Class A", make_sei_tot),
    ("sn-w03-sei-run", 2, 2, "Class B (decal)", make_sei_run),
    ("sn-w03-sei-hrb", 3, 3, "Class A", make_sei_hrb),
    ("sn-w03-sei-inc", 2, 2, "Class B", make_sei_inc),
    ("sn-w03-sei-shf", 3, 2, "Class B", make_sei_shf),
    ("sn-w03-sei-cir", 3, 3, "Class B (decal)", make_sei_cir),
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
        f"SN03 Glacier Aurora Runes - Batch {BATCH_NAME} Seidr Shaman Altars & Totems (4x QA | snow-north.json)",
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
