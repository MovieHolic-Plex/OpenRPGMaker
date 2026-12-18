#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b10.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b10
Title: 얼음 룬 마법진·서리 꽃·청빙 바닥 균열·오로라 결정 데칼 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: Flat ground decals (all 10 items have decal=true)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "sn03_b10"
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 128) -> None:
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
# 1. sn-w03-dec-rng (4x4 = 64x64, Class B, decal=true)
# Flat glowing cyan-emerald concentric Norse runic magic circle etched onto ice.
# ---------------------------------------------------------------------------
def make_dec_rng() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    ink = R["ink"]

    cx, cy = 31.5, 31.5
    # Etched translucent dark-glacier ice disc bed so glowing runes read crisply on snow or stone
    for y in range(3, 61):
        for x in range(3, 61):
            dist = math.hypot(x - cx, y - cy)
            if 22.5 <= dist <= 27.8:
                c.px(x, y, gl[1])
            elif 12.0 <= dist < 22.5:
                if abs(dist - 17.5) <= 1.8:
                    c.px(x, y, gl[1])
            elif dist < 8.5:
                c.px(x, y, gl[1])

    # Concentric dark-teal etched channels for hexagram & spokes
    for i in range(6):
        a1 = math.radians(i * 60 - 90)
        a2 = math.radians(((i + 2) % 6) * 60 - 90)
        x1, y1 = int(round(cx + 22.0 * math.cos(a1))), int(round(cy + 22.0 * math.sin(a1)))
        x2, y2 = int(round(cx + 22.0 * math.cos(a2))), int(round(cy + 22.0 * math.sin(a2)))
        c.line(x1, y1, x2, y2, tl[1])
        # Spoke to center
        c.line(int(cx), int(cy), x1, y1, gl[2])

    c.outline_silhouette(ink[1])

    # Post-outline crisp glowing cyan-emerald aurora rings, hexagram & Elder Futhark glyphs!
    c.ellipse_ring(cx, cy, 27.0, 27.0, tl[4], 180)
    c.ellipse_ring(cx, cy, 23.0, 23.0, fl[5], 160)
    c.ellipse_ring(cx, cy, 17.5, 17.5, tl[3], 128)
    c.ellipse_ring(cx, cy, 8.0, 8.0, fl[6], 72)

    # Interwoven 6-pointed aurora hexagram
    for i in range(6):
        a1 = math.radians(i * 60 - 90)
        a2 = math.radians(((i + 2) % 6) * 60 - 90)
        x1, y1 = int(round(cx + 22.0 * math.cos(a1))), int(round(cy + 22.0 * math.sin(a1)))
        x2, y2 = int(round(cx + 22.0 * math.cos(a2))), int(round(cy + 22.0 * math.sin(a2)))
        col = fl[6] if i % 2 == 0 else tl[5]
        c.line(x1, y1, x2, y2, col)

    # 12 Elder Futhark rune glyphs around the outer rune band (r=25.0)
    for idx in range(12):
        ang = math.radians(idx * 30)
        rx = int(round(cx + 25.0 * math.cos(ang)))
        ry = int(round(cy + 25.0 * math.sin(ang)))
        c.px(rx, ry, fl[6])
        c.px(rx + (1 if idx % 2 == 0 else -1), ry, tl[5])
        c.px(rx, ry + (1 if idx % 3 == 0 else -1), wh[6] if idx % 3 == 0 else tl[5])

    # 6 Vertex star-nodes & radiant central Norse bind-rune
    for i in range(6):
        ar = math.radians(i * 60 - 90)
        vx = int(round(cx + 22.0 * math.cos(ar)))
        vy = int(round(cy + 22.0 * math.sin(ar)))
        c.rect(vx - 1, vy - 1, vx + 1, vy + 1, tl[5])
        c.px(vx, vy, wh[6])

    c.vline(31, 26, 37, fl[6])
    c.vline(32, 26, 37, tl[5])
    c.hline(26, 37, 31, fl[6])
    c.hline(26, 37, 32, tl[5])
    c.frame(29, 29, 34, 34, wh[6])
    c.rect(31, 31, 32, 32, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-dec-flw (2x2 = 32x32, Class B, decal=true)
# Delicate crystalline white-and-cyan frost flower patterns blooming on stone.
# ---------------------------------------------------------------------------
def make_dec_flw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]
    ink = R["ink"]

    def draw_frost_rosette(cx: int, cy: int, rad: int) -> None:
        # Translucent cyan ice petal backing
        c.ellipse(cx, cy, rad * 0.55, rad * 0.55, gl[3])
        for i in range(6):
            ar = math.radians(i * 60 + 15)
            px1 = int(round(cx + rad * math.cos(ar)))
            py1 = int(round(cy + rad * math.sin(ar)))
            c.line(cx, cy, px1, py1, gl[5])
            # Feathery crystal side-barbs midway along each arm
            mx = int(round(cx + (rad * 0.58) * math.cos(ar)))
            my = int(round(cy + (rad * 0.58) * math.sin(ar)))
            for sign in (-1, 1):
                ba = ar + sign * math.radians(45)
                bx = int(round(mx + max(2, rad * 0.35) * math.cos(ba)))
                by = int(round(my + max(2, rad * 0.35) * math.sin(ba)))
                c.line(mx, my, bx, by, cw[4])

    # Three blooming frost flowers on the ground
    draw_frost_rosette(11, 12, 7)
    draw_frost_rosette(21, 18, 6)
    draw_frost_rosette(11, 23, 4)

    c.outline_silhouette(gl[1])

    # Crisp pure-white & pale-cyan crystal dendrites on top
    for cx, cy, rad in ((11, 12, 6), (21, 18, 5), (11, 23, 3)):
        for i in range(6):
            ar = math.radians(i * 60 + 15)
            px1 = int(round(cx + rad * math.cos(ar)))
            py1 = int(round(cy + rad * math.sin(ar)))
            c.line(cx, cy, px1, py1, wh[5])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, tl[5])
        c.px(cx, cy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-dec-shd (2x2 = 32x32, Class B, decal=true)
# Sparkling scatter of translucent blue crystal shards over dark slate.
# ---------------------------------------------------------------------------
def make_dec_shd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    wh = R["white"]
    ink = R["ink"]

    # 6 distinct angular broken ice-crystal shards lying flat at varied angles
    shards = [
        ([(6, 11), (12, 7), (14, 10), (9, 14)], gl[4], gl[6]),
        ([(17, 7), (24, 9), (22, 13), (16, 11)], bl[4], gl[5]),
        ([(12, 16), (19, 15), (21, 19), (14, 21)], tl[4], tl[5]),
        ([(5, 20), (10, 18), (11, 23), (6, 24)], gl[3], gl[5]),
        ([(20, 21), (26, 18), (27, 23), (22, 25)], bl[3], gl[5]),
        ([(13, 24), (17, 23), (18, 27), (14, 27)], gl[4], wh[5]),
    ]
    for pts, base_c, hi_c in shards:
        c.poly(pts, base_c)
        x0, y0 = int(pts[0][0]), int(pts[0][1])
        x1, y1 = int(pts[1][0]), int(pts[1][1])
        c.line(x0, y0, x1, y1, hi_c)

    c.outline_silhouette(ink[1])

    # Crisp internal specular glints on each shard
    for gx, gy in ((11, 9), (20, 9), (16, 17), (8, 20), (24, 20), (15, 25)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-dec-run (2x2 = 32x32, Class B, decal=true)
# Single radiant cyan Elder Futhark rune carved cleanly into granite floor.
# ---------------------------------------------------------------------------
def make_dec_run() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    fl_s = R["flagstone"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    ink = R["ink"]

    # Chiseled octagonal granite floor rune-tile plate (x=5..26, y=5..26)
    c.chamfer_rect(5, 5, 26, 26, 5, fl_s[2])
    c.chamfer_rect(6, 6, 25, 25, 4, st[3])
    c.hline(10, 21, 6, st[4])
    # Chiseled dark inner recess for the giant Othala-Algiz rune
    c.chamfer_rect(8, 8, 23, 23, 3, fl_s[1])

    # Deep rune groove channels (dark glacier bevel)
    c.poly([(15, 8), (22, 14), (15, 20), (9, 14)], gl[1])
    c.line(15, 19, 10, 24, gl[1])
    c.line(16, 19, 21, 24, gl[1])
    c.vline(15, 9, 23, gl[1])
    c.vline(16, 9, 23, gl[1])

    c.outline_silhouette(ink[1])

    # Blazing Radiant Cyan Elder Futhark Othala/Algiz Bind-Rune!
    # Diamond loop of Othala
    c.line(15, 9, 21, 14, tl[5])
    c.line(16, 9, 21, 15, fl[5])
    c.line(21, 14, 16, 19, tl[5])
    c.line(15, 19, 10, 14, tl[5])
    c.line(10, 14, 15, 9, fl[6])
    # Crossed lower legs of Othala
    c.line(16, 18, 11, 23, fl[6])
    c.line(15, 18, 20, 23, tl[5])
    # Central Algiz vertical stave
    c.vline(15, 9, 22, fl[6])
    c.vline(16, 10, 22, tl[4])
    # Brilliant white energy core intersections
    for wx, wy in ((15, 9), (15, 14), (15, 18), (11, 14), (20, 14)):
        c.px(wx, wy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-dec-crk (3x2 = 48x32, Class B, decal=true)
# Jagged ice fissure glowing faintly emerald-cyan from deep below.
# ---------------------------------------------------------------------------
def make_dec_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    cw = R["coolwhite"]
    wh = R["white"]
    ink = R["ink"]

    # Main jagged fissure spine coordinates across 48x32 ground
    spine = [(4, 19), (11, 15), (18, 18), (25, 12), (33, 16), (40, 11), (44, 13)]
    branches = [
        [(11, 15), (8, 9), (6, 7)],
        [(18, 18), (21, 24), (24, 26)],
        [(25, 12), (27, 7), (30, 5)],
        [(33, 16), (36, 22), (40, 24)],
    ]

    # Broad frosted ice-shelf fracture lips around the fissure
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        for dy in range(-3, 4):
            for dx in range(-2, 3):
                c.line(x0 + dx, y0 + dy, x1 + dx, y1 + dy, gl[3] if dy < 0 else cw[4])
    for br in branches:
        for i in range(len(br) - 1):
            for dy in (-1, 0, 1):
                c.line(br[i][0], br[i][1] + dy, br[i + 1][0], br[i + 1][1] + dy, gl[3])

    # Deep dark glacier chasm trench
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        for dy in (-1, 0, 1):
            c.line(x0, y0 + dy, x1, y1 + dy, ink[0])
    for br in branches:
        for i in range(len(br) - 1):
            c.line(br[i][0], br[i][1], br[i + 1][0], br[i + 1][1], gl[1])

    c.outline_silhouette(gl[2])

    # Luminous emerald-cyan aurora glow seeping up from deep inside the fissure!
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        c.line(x0, y0, x1, y1, fl[5])
        c.line(x0, y0 + 1, x1, y1 + 1, tl[3])
    for br in branches:
        c.line(br[0][0], br[0][1], br[1][0], br[1][1], tl[4])
        c.line(br[1][0], br[1][1], br[2][0], br[2][1], tl[3])

    # Bright white-emerald hotspots & crisp ice-lip highlights
    for hx, hy in ((11, 15), (18, 18), (25, 12), (33, 16)):
        c.px(hx, hy, wh[6])
        c.px(hx + 1, hy, fl[6])
        c.px(hx, hy + 2, wh[5])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-dec-aur (3x2 = 48x32, Class B, decal=true)
# Fine iridescent teal and pale-gold frost dust glittering across snow.
# ---------------------------------------------------------------------------
def make_dec_aur() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    yl = R["yellow"]
    og = R["orange"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Sweeping S-curve wind-drifted frost dust ribbons (cohesive soft patches)
    patches = [
        (11.0, 18.5, 6.5, 3.5),
        (19.5, 14.5, 7.0, 3.8),
        (28.5, 16.5, 7.0, 3.8),
        (37.0, 12.5, 5.8, 3.2),
        (23.5, 22.0, 5.2, 2.5),
    ]
    for cx, cy, rx, ry in patches:
        c.ellipse(cx, cy, rx, ry, cw[3])
        c.ellipse(cx, cy, rx * 0.78, ry * 0.78, gl[5])
        c.ellipse(cx - 0.5, cy - 0.4, rx * 0.50, ry * 0.50, wh[5])

    c.outline_silhouette(gl[2])

    # Iridescent teal, emerald, and pale-gold frost crystal sparkles across the drift!
    teal_stars = [(10, 18), (18, 13), (27, 16), (37, 12), (23, 22)]
    for sx, sy in teal_stars:
        c.hline(sx - 1, sx + 1, sy, tl[5])
        c.vline(sx, sy - 1, sy + 1, fl[6])
        c.px(sx, sy, wh[6])

    gold_glints = [(14, 16), (22, 15), (32, 15), (35, 14), (12, 20), (26, 19), (39, 11)]
    for gx, gy in gold_glints:
        c.px(gx, gy, yl[5])
        c.px(gx + 1, gy, og[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-dec-slb (3x2 = 48x32, Class B, decal=true)
# Broken weathered rune-carved temple floor flagstones emerging from snow.
# ---------------------------------------------------------------------------
def make_dec_slb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fl_s = R["flagstone"]
    st = R["stone"]
    ms = R["moss"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Dark mortar bed beneath broken temple flagstones
    c.poly([(5, 10), (19, 6), (39, 7), (43, 18), (35, 25), (11, 25), (4, 19)], fl_s[0])

    # 4 Broken Fitted Temple Floor Flagstones
    # Slab 1 (top-left)
    c.poly([(6, 11), (19, 7), (22, 14), (7, 16)], st[3])
    c.line(7, 11, 18, 8, st[5])
    # Slab 2 (top-right)
    c.poly([(21, 7), (38, 8), (41, 16), (24, 15)], fl_s[3])
    c.hline(22, 37, 8, st[4])
    # Slab 3 (bottom-left)
    c.poly([(6, 18), (21, 16), (20, 24), (11, 24)], fl_s[2])
    c.hline(7, 20, 17, fl_s[4])
    # Slab 4 (bottom-right)
    c.poly([(23, 17), (41, 18), (35, 24), (22, 24)], st[2])
    c.hline(24, 39, 18, st[4])

    # Tundra moss growing along the flagstone cracks
    for mx, my in ((20, 10), (22, 15), (21, 20), (14, 16), (30, 16), (23, 16)):
        c.px(mx, my, ms[3])
        c.px(mx + 1, my, ms[2])

    # Soft snow patches creeping over the broken outer edges
    c.ellipse(9.0, 10.0, 4.0, 2.0, wh[5])
    c.hline(7, 11, 9, wh[6])
    c.ellipse(38.0, 22.0, 4.5, 2.2, cw[4])
    c.hline(36, 40, 21, wh[5])

    c.outline_silhouette(ink[1])

    # Broken ancient carved cyan rune fragments across the flagstones
    c.line(12, 11, 15, 13, tl[4])
    c.vline(13, 10, 14, tl[5])
    c.line(28, 10, 32, 13, tl[4])
    c.line(32, 10, 28, 13, fl[5])
    c.vline(28, 19, 22, tl[4])
    c.px(13, 12, fl[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-dec-cnd (2x2 = 32x32, Class B, decal=true)
# Small flat ring of tiny flickering beeswax vigil candles melted into snow.
# ---------------------------------------------------------------------------
def make_dec_cnd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    yl = R["yellow"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    ink = R["ink"]

    cx, cy = 15.5, 16.5
    # Melted ring trough in snow
    c.ellipse(cx, cy, 11.5, 10.2, cw[3])
    c.ellipse(cx, cy, 10.0, 8.8, wh[5])
    # Inner snow island with subtle etched frost ring
    c.ellipse_ring(cx, cy, 6.2, 5.2, gl[4], 48)

    # 8 tiny squat beeswax vigil candles melted into the snow circle
    candle_coords: list[tuple[int, int]] = []
    for i in range(8):
        ar = math.radians(i * 45 + 22.5)
        kx = int(round(cx + 8.5 * math.cos(ar)))
        ky = int(round(cy + 7.4 * math.sin(ar)))
        candle_coords.append((kx, ky))
        # Pooled warm wax & short beeswax stub
        c.ellipse(kx, ky + 1, 1.8, 1.2, ch[6])
        c.rect(kx - 1, ky - 1, kx + 1, ky + 1, yl[4])
        c.px(kx - 1, ky - 1, yl[5])

    c.outline_silhouette(ink[2])

    # Tiny flickering warm golden flames post-outline
    for kx, ky in candle_coords:
        c.px(kx, ky - 2, og[5])
        c.px(kx, ky - 3, rd[4])
        c.px(kx, ky - 1, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-dec-sig (3x2 = 48x32, Class B, decal=true)
# Enormous frost-crusted giant footprint stamped deeply into cracked stone.
# ---------------------------------------------------------------------------
def make_dec_sig() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl_s = R["flagstone"]
    kr = R["kuro"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    ink = R["ink"]

    # Cracked granite & frost crater rim around the colossal horizontal footprint (x=4..43, y=4..27)
    c.poly([(5, 12), (11, 7), (35, 5), (43, 10), (43, 22), (35, 27), (11, 25), (5, 20)], fl_s[2])
    c.poly([(7, 13), (12, 8), (34, 6), (41, 11), (41, 21), (34, 25), (12, 23), (7, 19)], st[3])

    # Radial impact cracks in the stone rim
    for x0, y0, x1, y1 in ((12, 8, 9, 5), (24, 7, 25, 4), (22, 24, 20, 27), (7, 16, 4, 16)):
        c.line(x0, y0, x1, y1, kr[1])

    # Deep Sunken Giant Heel & Forefoot Sole Impression (heel left x=9..18, sole x=18..33)
    # Dark top-left inner cliff shadow (3/4 sunken depth!)
    c.ellipse(14.0, 16.0, 5.2, 5.0, kr[1])
    c.ellipse(26.5, 16.0, 6.8, 6.8, kr[1])
    c.rect(14, 12, 26, 20, kr[1])
    # Frost-crusted sunken crater floor (shifted +1,+1 down-right from shadow cliff)
    c.ellipse(14.8, 16.8, 4.4, 4.2, gl[3])
    c.ellipse(27.2, 16.8, 5.8, 5.8, gl[3])
    c.rect(15, 13, 27, 19, gl[2])
    # Ice crystal sheen inside the deep print
    c.ellipse(27.5, 17.2, 4.0, 4.0, gl[4])
    c.ellipse(15.0, 17.0, 2.8, 2.6, gl[4])

    # 5 Distinct Sunken Giant Toe Craters on the right (x=35..40, y=7..24)
    toes = [
        (36.0, 9.0, 2.4, 1.8),    # Little/outer top toe
        (38.0, 12.2, 2.5, 1.8),
        (39.0, 15.8, 2.6, 1.9),
        (38.2, 19.5, 2.6, 1.9),
        (36.2, 23.0, 2.8, 2.1),   # Big bottom toe
    ]
    for tx, ty, trx, try_ in toes:
        c.ellipse(tx, ty, trx, try_, kr[1])
        c.ellipse(tx + 0.6, ty + 0.6, trx * 0.72, try_ * 0.72, gl[4])

    # Frost & snow rime catching the lit bottom-right crater edges
    c.line(12, 22, 31, 23, wh[5])
    c.px(28, 18, wh[6])
    c.px(15, 18, cw[5])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-dec-icp (3x2 = 48x32, Class B, decal=true)
# Slick glossy dark-blue thin ice sheen across cobblestone path.
# ---------------------------------------------------------------------------
def make_dec_icp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gl = R["glass"]
    bl = R["blue"]
    tl_r = R["tile"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Organic puddle silhouette of thin black-ice frozen over cobblestones
    c.poly([
        (5, 16), (9, 9), (19, 6), (32, 7), (41, 11),
        (43, 18), (38, 24), (25, 26), (13, 24), (6, 21),
    ], cw[4])  # Feathery frost rime outer border
    c.poly([
        (7, 16), (11, 10), (20, 7), (31, 8), (39, 12),
        (41, 18), (36, 23), (25, 24), (14, 23), (8, 20),
    ], gl[2])
    c.poly([
        (10, 16), (14, 11), (22, 9), (32, 10), (38, 14),
        (37, 20), (26, 22), (15, 21),
    ], bl[1])

    # Faint submerged cobblestone grid lines visible beneath the dark thin ice!
    for gx in range(12, 38, 6):
        for y in range(9, 23):
            if (y // 4 + gx // 6) % 2 == 0 and c.buf[y, gx, 3] == 255:
                c.px(gx, y, gl[1])
    for gy in (12, 16, 20):
        for x in range(10, 39):
            if c.buf[gy, x, 3] == 255:
                c.px(x, gy, tl_r[1])

    c.outline_silhouette(gl[1])

    # Razor-sharp diagonal mirror-glossy specular glare streaks across the black ice!
    c.line(12, 18, 22, 10, gl[5])
    c.line(13, 18, 23, 10, wh[6])
    c.line(21, 21, 33, 11, gl[6])
    c.line(22, 21, 34, 11, wh[6])
    c.line(31, 21, 38, 15, gl[5])
    # Crisp white rime highlights on top-left rim
    c.line(11, 9, 19, 6, wh[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-dec-rng", 4, 4, "Class B (decal)", make_dec_rng),
    ("sn-w03-dec-flw", 2, 2, "Class B (decal)", make_dec_flw),
    ("sn-w03-dec-shd", 2, 2, "Class B (decal)", make_dec_shd),
    ("sn-w03-dec-run", 2, 2, "Class B (decal)", make_dec_run),
    ("sn-w03-dec-crk", 3, 2, "Class B (decal)", make_dec_crk),
    ("sn-w03-dec-aur", 3, 2, "Class B (decal)", make_dec_aur),
    ("sn-w03-dec-slb", 3, 2, "Class B (decal)", make_dec_slb),
    ("sn-w03-dec-cnd", 2, 2, "Class B (decal)", make_dec_cnd),
    ("sn-w03-dec-sig", 3, 2, "Class B (decal)", make_dec_sig),
    ("sn-w03-dec-icp", 3, 2, "Class B (decal)", make_dec_icp),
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
        f"SN03 Glacier Aurora Runes - Batch {BATCH_NAME} Aurora Magic Circles & Frost Decals (4x QA | snow-north.json)",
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
