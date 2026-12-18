#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b05.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b05
Title: 얼음 낚시터·구멍 천막·얼음 톱·잡은 연어 통 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with decal ice-fishing hole, snow-capped
timber shanty, spiral auger & serrated ice saw, silver-blue Arctic char, and canvas shelter.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "sn02_b05"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to snow-north.json RGBA tuples."""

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

    def get_a(self, x: int, y: int) -> int:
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Ice-Fishing Camp Helpers
# ---------------------------------------------------------------------------
def draw_snow_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    ink = R["ink"]
    wht = R["white"]
    cw = R["coolwhite"]
    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 3)), min(c.w, int(cx + rx + 4))):
            if c.get_a(x, y) != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 11.0 + seed)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.74 + jag:
                c.px(x, y, ink[1])
            elif dist <= 0.96 + jag:
                c.px(x, y, cw[0] if (x + y) % 2 == 0 else wht[0])


def draw_small_snow_mound(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            bump = 0.12 * math.sin(x * 0.75 + seed)
            if math.hypot(dx, dy) <= 1.0 + bump:
                mask.add((x, y))
    for x, y in mask:
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            c.px(x, y, ink[1] if dy > 0.2 else (cw[0] if dx > 0.3 else wht[1]))
        elif -dx * 0.4 - dy * 0.7 > 0.20:
            c.px(x, y, wht[6])
        elif -dx * 0.4 - dy * 0.7 > -0.12:
            c.px(x, y, wht[5])
        else:
            c.px(x, y, cw[2])


def draw_smoke_wisp(c: Canvas, x_base: int, y_base: int, height: int, phase: int = 0) -> None:
    wht = R["white"]
    cw = R["coolwhite"]
    for i in range(height):
        y = y_base - i
        if y < 1:
            break
        sway = int(round(1.2 * math.sin(i * 0.65 + phase)))
        x = x_base + sway
        c.px(x, y, wht[5] if i % 2 == 0 else cw[3])


# ---------------------------------------------------------------------------
# 10 Generators for sn02_b05
# ---------------------------------------------------------------------------
def make_ice_hol() -> Canvas:
    """1. sn-w02-ice-hol (2x2 = 32x32, DECAL): Crisp circular hole sawn through translucent blue lake ice."""
    c = Canvas(2, 2)
    gl = R["glass"]
    nvy = R["navy"]
    wht = R["white"]
    cw = R["coolwhite"]

    # DECAL=TRUE: Flush lake-ice surface hole with slush ring & visible 3/4 sheer ice wall thickness!
    cx, cy = 16.0, 16.5
    # 1) Outer ring of sawn crushed ice slush & snow shavings (rx=12.5, ry=9.2)
    for y in range(4, 29):
        for x in range(3, 30):
            dx = (x - cx) / 12.5
            dy = (y - cy) / 9.2
            ang = math.atan2(dy, dx)
            bump = 0.08 * math.sin(ang * 7.0 + 1.2) + 0.05 * math.cos(ang * 13.0)
            r = math.hypot(dx, dy)
            if 0.72 <= r <= 1.02 + bump:
                if r > 0.92 + bump:
                    c.px(x, y, gl[3] if dy > 0 else cw[1])
                elif dx + dy < -0.15:
                    c.px(x, y, wht[6])
                elif dx + dy < 0.35:
                    c.px(x, y, gl[6] if (x + y) % 3 == 0 else wht[5])
                else:
                    c.px(x, y, cw[3])

    # 2) Crisp 3/4 elliptical bored hole (rx=8.6, ry=6.0)
    # Upper crescent inside the hole reveals the 3px vertical wall thickness of translucent cyan lake ice!
    for y in range(9, 24):
        for x in range(7, 26):
            dx = (x - cx) / 8.6
            dy = (y - cy) / 6.0
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if r > 0.88:
                    # Sharp sawn ice rim
                    c.px(x, y, wht[6] if dy < 0 else gl[2])
                else:
                    # Check if point is ALSO inside the water surface shifted 3.2px downward (ice thickness!)
                    dy_water = (y - (cy + 3.0)) / 5.4
                    r_water = math.hypot(dx * 1.03, dy_water)
                    if r_water > 1.0 and y < cy + 2:
                        # Vertical translucent blue-cyan ice thickness wall!
                        c.px(x, y, gl[5] if x < cx else gl[4])
                        if (x % 3 == 0):
                            c.px(x, y, gl[6])
                    else:
                        # Deep cold dark rippling lake water below the ice sheet
                        if r_water > 0.85:
                            c.px(x, y, gl[1])
                        elif r_water < 0.35:
                            c.px(x, y, nvy[0])
                        else:
                            c.px(x, y, gl[0])

    # Delicate concentric cold water ripples inside the dark hole
    c.hline(13, 18, 17, gl[3])
    c.hline(14, 17, 19, gl[4])
    c.px(15, 17, gl[5])

    # Two tiny frost hairline fracture lines radiating into surrounding ice
    c.line(4, 13, 7, 14, gl[5])
    c.line(25, 19, 28, 21, gl[4])
    return c


def make_ice_shk() -> Canvas:
    """2. sn-w02-ice-shk (3x3 = 48x48): Compact snow-capped timber ice-fishing shanty with warm window & stovepipe."""
    c = Canvas(3, 3)
    cha = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    stl = R["steel"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]

    draw_snow_ground_shadow(c, 25.0, 42.5, 20.0, 4.2, seed=21)
    draw_small_snow_mound(c, 24.0, 42.0, 18.5, 3.2, seed=22)

    # Sturdy timber sled skids under the shanty (x=6..42, y=39..42)
    c.hline(6, 35, 41, stl[2])
    c.hline(5, 8, 40, cha[4])  # front-left upturned runner tip
    c.hline(8, 34, 40, cha[3])
    c.line(34, 40, 42, 37, cha[2])

    # 3/4 Front timber plank wall (x=8..33, y=16..40)
    c.rect(8, 16, 33, 40, dw[0])
    for x in range(9, 33):
        seam = (x - 9) % 4 == 0
        for y in range(17, 40):
            if seam:
                c.px(x, y, cha[2])
            elif (x - 9) % 4 == 1:
                c.px(x, y, cha[5] if y > 20 else cha[3])
            else:
                c.px(x, y, cha[4] if y > 20 else cha[2])

    # 3/4 Right side receding plank wall (x=33..42, y=13..37)
    c.polygon([(33, 16), (42, 13), (42, 37), (33, 40)], dw[0])
    for x in range(34, 42):
        sh = (x - 33) // 3
        seam = (x - 34) % 3 == 0
        for y in range(17 - sh, 40 - sh):
            c.px(x, y, dw[2] if seam else wd[2])

    # Timber door on front-left (x=11..19, y=22..39) with cross-brace & iron latch
    c.rect(11, 22, 19, 39, dw[0])
    for x in range(12, 19):
        c.vline(x, 23, 38, cha[3] if (x % 2 == 0) else cha[4])
    c.hline(12, 18, 26, cha[5])
    c.hline(12, 18, 35, cha[5])
    c.rect(17, 30, 18, 31, stl[4])  # iron door handle

    # Tiny warm glowing amber window on front-right (x=23..30, y=22..29) with snow sill!
    c.rect(22, 22, 30, 29, dw[0])
    c.rect(23, 23, 29, 28, org[3])
    c.rect(24, 24, 28, 27, org[5])
    c.px(25, 25, yel[5])
    c.vline(26, 23, 28, dw[1])  # window mullion cross
    c.hline(23, 29, 25, dw[1])
    c.hline(22, 30, 29, wht[6])  # snow-dusted window sill

    # Thick snow-blanketed 3/4 pitched shanty roof overhanging walls (x=6..44, y=8..18)
    c.polygon([(6, 17), (15, 9), (43, 8), (44, 13), (34, 18)], R["ink"][2])
    for x in range(7, 44):
        if x <= 34:
            yt = 10 + (15 - x) * 5 // 9 if x < 15 else 9
            yb = 17 + (1 if x % 4 == 0 else 0)
        else:
            sh = (x - 34) * 4 // 9
            yt = 9 + sh // 2
            yb = 17 - sh
        for y in range(yt, yb + 1):
            if y == yt:
                c.px(x, y, wht[6])
            elif y == yb:
                c.px(x, y, cw[2] if x < 34 else cw[1])
            elif y <= yt + 3 and x < 36:
                c.px(x, y, wht[6])
            else:
                c.px(x, y, wht[5] if x < 35 else cw[3])

    # Iron stovepipe chimney jutting through right roof + puffing warm smoke!
    c.rect(34, 3, 37, 11, stl[0])
    c.vline(35, 4, 10, stl[4])
    c.vline(36, 4, 10, stl[2])
    c.hline(33, 38, 3, stl[3])  # chimney rain cap
    draw_smoke_wisp(c, 36, 2, 3, phase=1)

    # Glistening cyan icicles under the front snow eaves
    for ix, il in ((9, 4), (15, 3), (21, 4), (31, 4)):
        for k in range(il):
            c.px(ix, 18 + k, wht[6] if k == 0 else gl[5])
    return c


def make_ice_rod() -> Canvas:
    """3. sn-w02-ice-rod (2x2 = 32x32): Folding fur-topped fishing stool beside short ice-fishing rods & bucket."""
    c = Canvas(2, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    kin = R["kinari"]
    crm = R["cream"]
    stl = R["steel"]
    red = R["red"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 13.0, 2.8, seed=31)
    draw_small_snow_mound(c, 16.0, 27.0, 12.0, 2.2, seed=32)

    # Left: Folding X-frame wooden camp stool (x=4..16, y=13..27)
    c.line(5, 26, 14, 17, dw[0])
    c.line(6, 26, 15, 17, cha[4])
    c.line(15, 26, 6, 17, dw[0])
    c.line(14, 26, 5, 17, cha[5])
    # Shaggy plush fur seat cushion atop stool (x=3..16, y=12..18)
    for y in range(12, 18):
        for x in range(4, 17):
            if (x in (4, 16)) and (y in (12, 17)):
                continue
            # Fluffy shaggy fur hem along bottom y=17
            if y == 17 and (x % 2 == 1):
                continue
            if y == 12 or x == 4 or x == 16 or y == 17:
                c.px(x, y, kin[1])
            elif (x * 7 + y * 11) % 4 == 0:
                c.px(x, y, kin[3])
            elif y <= 14 and x <= 13:
                c.px(x, y, R["white"][6])
            else:
                c.px(x, y, crm[5])

    # Right: Wooden tackle/bait bucket (x=18..27, y=16..27)
    c.rect(18, 17, 27, 27, dw[0])
    for x in range(19, 27):
        c.vline(x, 18, 26, cha[5] if x < 22 else (cha[3] if x < 25 else cha[1]))
    c.hline(19, 26, 20, stl[3])
    c.hline(19, 26, 24, stl[3])
    c.ellipse(22.5, 17.0, 4.5, 1.6, cha[4])

    # Two short cork-handled jigging ice-fishing rods propped over the bucket!
    # Rod 1 leaning up-left (handle in bucket x=21,y=17 -> tip x=12,y=5)
    c.line(21, 17, 19, 14, cha[6])  # cork grip
    c.px(19, 15, stl[1])            # tiny spinning reel
    c.line(19, 14, 12, 5, stl[4])
    c.px(12, 5, red[4])             # bright red strike-indicator tip
    c.vline(12, 6, 11, R["coolwhite"][4])  # vertical taut fishing line!

    # Rod 2 leaning up-right (handle x=24,y=17 -> tip x=29,y=7)
    c.line(24, 17, 25, 14, cha[5])
    c.line(25, 14, 29, 7, stl[3])
    c.px(29, 7, red[4])
    return c


def make_ice_aug() -> Canvas:
    """4. sn-w02-ice-aug (2x2 = 32x32): Hand-cranked iron ice auger & serrated ice saw planted upright in snow."""
    c = Canvas(2, 2)
    stl = R["steel"]
    blu = R["blue"]
    cha = R["cha"]
    dw = R["darkwood"]
    gl = R["glass"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 12.0, 2.8, seed=41)
    # Mound of snow & chipped blue ice shavings at base where auger & saw are planted
    draw_small_snow_mound(c, 16.0, 26.2, 11.5, 3.0, seed=42)
    for ix, iy in ((10, 25), (14, 26), (19, 25), (22, 26)):
        c.px(ix, iy, gl[5])

    # 1) Left: Hand-cranked spiral iron ice auger (x=6..16, y=3..26)
    # Top wooden grip + offset U-crank brace (y=3..11)
    c.rect(10, 3, 12, 5, dw[0])
    c.px(11, 4, cha[5])             # top palm knob
    c.hline(7, 11, 5, stl[2])
    c.vline(7, 5, 10, stl[4])
    c.rect(6, 7, 8, 9, cha[5])      # mid hand-crank wooden grip
    c.hline(7, 11, 10, stl[2])
    # Central steel auger shaft (x=11, y=10..26)
    c.vline(11, 10, 25, stl[1])
    c.vline(10, 11, 25, stl[4])
    # Unmistakable helical spiral auger flight blades (y=13..25)!
    for sy in (14, 18, 22):
        c.polygon([(8, sy + 1), (11, sy - 1), (14, sy + 1), (11, sy + 3)], stl[0])
        c.line(9, sy + 1, 11, sy, stl[5])
        c.line(11, sy, 13, sy + 1, blu[4])
        c.line(9, sy + 2, 13, sy + 2, stl[2])

    # 2) Right: Long serrated steel ice saw planted upright (x=19..26, y=5..26)
    # Two-hand T-shaped carved wooden handle at top (x=19..26, y=5..7)
    c.rect(19, 5, 26, 7, dw[0])
    c.hline(20, 25, 6, cha[5])
    c.px(22, 7, stl[2])
    # Gleaming wide steel ice-saw blade tapering slightly down into snow, serrated teeth on left edge!
    for y in range(8, 26):
        tooth_out = (y % 2 == 0)
        x_left = 20 if tooth_out else 21
        c.px(x_left, y, stl[1])
        c.px(21 if not tooth_out else 21, y, R["white"][6] if y % 3 == 0 else stl[6])
        c.px(22, y, stl[5])
        c.px(23, y, stl[4])
        c.px(24, y, stl[1])
    return c


def make_ice_bkt() -> Canvas:
    """5. sn-w02-ice-bkt (2x2 = 32x32): Frosted timber bucket packed with crushed ice & silver-blue Arctic char."""
    c = Canvas(2, 2)
    wd = R["wood"]
    cha = R["cha"]
    dw = R["darkwood"]
    stl = R["steel"]
    blu = R["blue"]
    nvy = R["navy"]
    red = R["red"]
    gl = R["glass"]
    wht = R["white"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 11.5, 2.8, seed=51)
    draw_small_snow_mound(c, 16.0, 27.0, 10.5, 2.2, seed=52)

    # Frosted timber catch bucket body (x=7..24, y=13..27)
    for x in range(7, 25):
        u = (x - 15.5) / 8.5
        yb = int(round(25.0 + 2.0 * math.sqrt(max(0.0, 1.0 - u * u))))
        seam = (x - 7) % 3 == 0
        for y in range(13, yb + 1):
            if x in (7, 24) or y == yb:
                c.px(x, y, dw[0])
            elif y in (16, 22):
                c.px(x, y, stl[4] if u < 0 else stl[1])
            elif seam:
                c.px(x, y, wd[1])
            elif u < -0.25:
                c.px(x, y, cha[5])
            elif u < 0.35:
                c.px(x, y, cha[3])
            else:
                c.px(x, y, wd[2])

    # Wire bail handle looping down front of bucket
    c.line(7, 15, 12, 19, stl[4])
    c.hline(12, 19, 19, stl[5])
    c.line(19, 19, 24, 15, stl[2])

    # Bed of sparkling crushed cyan-white ice mounds filling bucket rim (cx=15.5, cy=13, rx=8.5, ry=3.0)
    c.ellipse(15.5, 13.0, 8.2, 2.8, gl[4])
    for ix, iy in ((9, 13), (12, 12), (15, 14), (19, 13), (22, 13), (14, 12), (17, 14)):
        c.px(ix, iy, wht[6])
        c.px(ix + 1, iy, gl[6])

    # 3 plump glistening silver-blue Arctic char / salmon sticking tails & bodies out of the crushed ice!
    def draw_char_fish(x_tail: int, y_tail: int, x_body: int, y_body: int, lean: int) -> None:
        # Forked tail fin at top
        c.px(x_tail - 2, y_tail, nvy[1])
        c.px(x_tail + 2, y_tail, nvy[1])
        c.hline(x_tail - 1, x_tail + 1, y_tail + 1, blu[3])
        c.px(x_tail, y_tail + 2, stl[2])
        # Plump scaly silver-blue body diving into ice + rose-salmon Arctic char belly streak!
        steps = max(1, y_body - (y_tail + 2))
        for i in range(steps + 1):
            t = i / steps
            cx_f = int(round(x_tail + (x_body - x_tail) * t))
            cy_f = y_tail + 2 + i
            c.px(cx_f - 2, cy_f, nvy[1])
            c.px(cx_f - 1, cy_f, wht[6] if i % 2 == 0 else stl[6])  # metallic silver scale sheen
            c.px(cx_f, cy_f, blu[4])
            c.px(cx_f + 1, cy_f, red[4] if t > 0.35 else blu[2])    # Arctic char coral-salmon belly
            c.px(cx_f + 2, cy_f, nvy[0])

    draw_char_fish(10, 6, 12, 13, 1)
    draw_char_fish(16, 4, 16, 13, 0)
    draw_char_fish(22, 6, 20, 13, -1)
    return c


def make_ice_brz() -> Canvas:
    """6. sn-w02-ice-brz (2x2 = 32x32): Compact tripod iron ice-warmer stove glowing over wooden heat shield."""
    c = Canvas(2, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 13.0, 2.8, seed=61)

    # 3/4 Slatted wooden plank heat-shield board protecting lake ice underneath (x=4..27, y=21..27)
    c.polygon([(4, 25), (8, 21), (25, 21), (28, 25), (28, 27), (4, 27)], dw[0])
    c.polygon([(5, 24), (8, 22), (24, 22), (27, 24)], cha[5])
    c.hline(7, 25, 23, cha[2])  # plank joint
    c.hline(5, 27, 26, cha[3])
    # Warm orange firelight reflection cast onto center of wooden board!
    c.hline(13, 19, 24, org[3])

    # 3 splayed forged-iron tripod legs resting on the wooden shield (y=17..25)
    c.line(11, 17, 8, 24, kur[0])
    c.line(12, 17, 9, 24, stl[2])
    c.line(20, 17, 23, 24, kur[0])
    c.line(19, 17, 22, 24, stl[1])
    c.vline(16, 18, 25, kur[0])
    c.vline(15, 18, 24, stl[2])

    # Riveted cast-iron brazier bowl (x=8..23, y=10..19)
    c.polygon([(8, 11), (23, 11), (21, 18), (10, 18)], kur[0])
    for y in range(12, 18):
        for x in range(9 + (y - 12) // 3, 23 - (y - 12) // 3):
            u = (x - 9) / 13.0
            c.px(x, y, stl[3] if u < 0.28 else (kur[2] if u < 0.65 else kur[1]))
    # Glowing draft vent slots pierced in front iron wall
    for vx in (12, 15, 18):
        c.vline(vx, 14, 15, org[4])
        c.px(vx, 14, yel[5])

    # Heaped glowing crimson-amber charcoal bed crowning the open brazier bowl (cx=15.5, cy=10.5)
    c.ellipse(15.5, 10.5, 7.2, 2.5, red[1])
    c.ellipse(15.5, 10.5, 6.2, 2.0, red[3])
    c.ellipse(15.5, 10.2, 4.8, 1.5, org[4])
    for ex, ey, ecol in ((12, 10, yel[5]), (15, 9, yel[5]), (17, 10, org[5]), (14, 11, org[5]), (19, 10, red[4])):
        c.px(ex, ey, ecol)

    draw_smoke_wisp(c, 15, 7, 4, phase=2)
    return c


def make_ice_sld() -> Canvas:
    """7. sn-w02-ice-sld (3x2 = 48x32): Light wooden sled carrying bait box, lantern, spare poles & blanket roll."""
    c = Canvas(3, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    stl = R["steel"]
    nvy = R["navy"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]

    draw_snow_ground_shadow(c, 24.5, 27.5, 20.5, 3.0, seed=71)

    # Back runner & Front runner of Nordic wooden sled (curling up into classic curved horns on left!)
    # Back runner (y=23)
    c.hline(10, 41, 23, stl[2])
    c.line(6, 18, 10, 23, cha[3])
    # Front runner (y=26) + steel runner blade + vertical struts (x=14, 26, 38)
    c.hline(9, 41, 26, stl[4])
    c.hline(9, 41, 25, cha[4])
    # Curved front sled horn curling gracefully at x=4..9, y=15..26
    c.line(5, 17, 9, 25, dw[0])
    c.line(6, 17, 10, 25, cha[5])
    c.px(5, 16, cha[6])
    c.line(5, 16, 11, 18, cha[5])
    for sx in (14, 26, 38):
        c.vline(sx, 20, 25, dw[0])
        c.vline(sx + 1, 20, 25, cha[4])

    # Coiled hemp tow rope resting on snow at front-left (x=3..8, y=24..27)
    c.ellipse(5.5, 26.0, 2.8, 1.4, yel[2])
    c.hline(4, 7, 25, yel[4])

    # Slatted 3/4 wooden sled cargo deck (x=9..42, y=17..21)
    c.polygon([(9, 20), (12, 17), (43, 17), (41, 20), (41, 21), (9, 21)], dw[0])
    c.hline(11, 42, 18, cha[6])
    c.hline(10, 41, 19, cha[4])

    # Cargo 1 (Front-left on deck): Glowing warm amber storm lantern (x=11..16, y=10..18)
    c.rect(11, 11, 16, 18, stl[0])
    c.hline(12, 15, 10, stl[3])
    c.rect(12, 13, 15, 16, org[4])
    c.rect(13, 14, 14, 15, yel[5])
    c.hline(12, 15, 17, stl[2])

    # Cargo 2 (Center on deck): Wooden bait & tackle box with brass clasp (x=18..29, y=11..18)
    c.rect(18, 11, 29, 18, dw[0])
    c.rect(19, 12, 28, 13, cha[6])
    c.rect(19, 14, 28, 17, cha[4])
    c.hline(19, 28, 14, dw[1])
    c.px(23, 14, yel[4])  # brass latch

    # Cargo 3 (Back-right on deck): Rolled navy-and-crimson wool blanket roll (x=31..41, y=10..18)
    c.rect(31, 10, 41, 18, nvy[0])
    c.rect(32, 11, 40, 17, nvy[3])
    c.hline(32, 40, 11, nvy[4])
    c.vline(35, 11, 17, red[3])  # crimson wool stripe & leather strap
    c.vline(38, 11, 17, red[3])
    # Spiral end of blanket roll on right face
    c.rect(39, 12, 40, 16, nvy[2])
    c.px(40, 14, R["cream"][5])

    # Cargo 4 (Across top): Two spare fishing poles strapped diagonally across cargo (x=15..44, y=6..11)
    c.line(15, 11, 43, 6, cha[5])
    c.line(17, 12, 44, 8, stl[4])
    c.px(43, 6, red[4])
    c.px(44, 8, red[4])
    return c


def make_ice_cut() -> Canvas:
    """8. sn-w02-ice-cut (3x2 = 48x32): Translucent pale-cyan harvested ice blocks beside iron ice tongs."""
    c = Canvas(3, 2)
    gl = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    stl = R["steel"]
    cha = R["cha"]

    draw_snow_ground_shadow(c, 24.5, 27.5, 20.0, 3.2, seed=81)
    draw_small_snow_mound(c, 22.0, 26.8, 18.0, 2.5, seed=82)

    def draw_ice_cube_block(x0: int, y0: int, w: int, h: int, d: int) -> None:
        """True 3/4 translucent harvested ice block: top face, cyan front face, deeper blue right side."""
        # Outer silhouette polygon
        pts = [
            (x0, y0 + d),
            (x0 + d, y0),
            (x0 + w + d, y0),
            (x0 + w + d, y0 + h),
            (x0 + w, y0 + h + d),
            (x0, y0 + h + d),
        ]
        c.polygon(pts, gl[1])
        # 1) Gleaming 3/4 top ice face
        c.polygon([(x0 + 1, y0 + d), (x0 + d, y0 + 1), (x0 + w + d - 1, y0 + 1), (x0 + w, y0 + d)], gl[6])
        # 2) Translucent pale-cyan front face
        c.rect(x0 + 1, y0 + d + 1, x0 + w - 1, y0 + h + d - 1, gl[5])
        # Internal refraction gleam & subtle ice depth gradient on front face
        c.hline(x0 + 1, x0 + w - 1, y0 + h + d - 1, gl[4])
        c.line(x0 + 2, y0 + h + d - 2, x0 + w - 3, y0 + d + 2, wht[6])
        # 3) Deeper glacier-blue receding 3/4 right face
        c.polygon(
            [(x0 + w + 1, y0 + d), (x0 + w + d - 1, y0 + 2), (x0 + w + d - 1, y0 + h), (x0 + w + 1, y0 + h + d - 1)],
            blu[3],
        )
        # Crisp bright ice arris edges (drawn AFTER block fill)
        c.hline(x0 + 1, x0 + w, y0 + d, wht[6])
        c.vline(x0 + w, y0 + d, y0 + h + d - 1, gl[6])

    # Bottom tier: 2 side-by-side harvested lake-ice blocks + 1 offset front-right block
    draw_ice_cube_block(6, 14, 10, 8, 4)
    draw_ice_cube_block(18, 14, 10, 8, 4)
    draw_ice_cube_block(25, 16, 9, 8, 4)
    # Upper tier: 1 harvested ice block stacked centered atop the first two!
    draw_ice_cube_block(12, 6, 10, 7, 4)

    # Forged curved iron ice-harvesting tongs leaning on the right (x=35..43, y=11..27)
    # Wooden grip handle at top
    c.rect(38, 11, 41, 13, R["darkwood"][0])
    c.hline(39, 40, 12, cha[5])
    # Scissor pivot & curved iron pincer jaws
    c.px(39, 15, stl[5])
    c.line(39, 13, 36, 20, stl[3])
    c.line(36, 20, 38, 25, stl[1])
    c.line(40, 13, 43, 20, stl[2])
    c.line(43, 20, 41, 25, stl[0])
    c.px(38, 25, stl[4])
    c.px(41, 25, stl[4])
    return c


def make_ice_net() -> Canvas:
    """9. sn-w02-ice-net (2x2 = 32x32): Red-painted wooden ice marker post coiled with fishing line & net."""
    c = Canvas(2, 2)
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]
    asp = R["asphalt"]
    cw = R["coolwhite"]
    yel = R["yellow"]
    dw = R["darkwood"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 12.5, 2.8, seed=91)
    draw_small_snow_mound(c, 16.0, 26.2, 11.5, 2.8, seed=92)

    # Heap of frost-stiffened gillnet mesh draped on snow to the right of the post (x=14..27, y=17..26)
    c.polygon([(14, 17), (25, 19), (27, 25), (15, 26)], asp[1])
    for y in range(18, 26):
        for x in range(15, 27):
            if c.get_a(x, y) != 0 and (x + y) % 2 == 0:
                c.px(x, y, cw[3] if (x * y) % 3 == 0 else asp[3])  # diamond frost-rimmed net mesh!
    # Two bright cork & red-painted net floats attached along the gillnet headline
    for fx, fy, fcol in ((20, 19, yel[4]), (24, 21, red[4])):
        c.rect(fx, fy, fx + 2, fy + 1, dw[0])
        c.px(fx, fy, fcol)
        c.px(fx + 1, fy, wht[5] if fcol == red[4] else yel[5])

    # Upright red-and-white painted Nordic wooden marker post (x=10..15, y=4..26)
    c.rect(10, 5, 15, 26, mpl[0])
    for y in range(6, 26):
        is_white_band = 8 <= y <= 11
        if is_white_band:
            c.px(11, y, wht[6])
            c.px(12, y, wht[5])
            c.px(13, y, cw[3])
            c.px(14, y, cw[1])
        else:
            c.px(11, y, red[4])
            c.px(12, y, red[3])
            c.px(13, y, red[2])
            c.px(14, y, mpl[2])

    # Crisp snow cap perched atop the marker post (y=3..5)
    c.hline(10, 15, 4, wht[6])
    c.hline(11, 14, 3, wht[6])
    c.hline(10, 15, 5, cw[2])

    # Thick coils of frost-stiffened hemp fishing line wrapped around the middle of the post (y=14..18)
    for ry in range(14, 19):
        c.hline(9, 16, ry, yel[1] if ry == 18 else (yel[4] if ry % 2 == 0 else yel[2]))
        c.px(10, ry, yel[5] if ry % 2 == 0 else yel[3])
    # Loose rope loop trailing onto snow on left
    c.line(9, 18, 6, 24, yel[3])
    c.hline(6, 9, 25, yel[2])
    return c


def make_ice_tnt() -> Canvas:
    """10. sn-w02-ice-tnt (3x3 = 48x48): Domed navy-and-cream insulated canvas ice-fishing shelter."""
    c = Canvas(3, 3)
    nvy = R["navy"]
    blu = R["blue"]
    crm = R["cream"]
    kin = R["kinari"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]

    draw_snow_ground_shadow(c, 24.5, 42.0, 20.5, 4.4, seed=101)

    # Anchor snow skirt flange around the base of the dome shelter (y=37..42)
    draw_small_snow_mound(c, 24.0, 40.5, 19.5, 3.6, seed=102)

    # Domed 3/4 insulated canvas shelter body (cx=24, base y=39, crown y=9, half_w=17.5)
    for y in range(9, 40):
        # Smooth dome profile: vertical lower skirt (y=28..39), arched upper dome (y=9..28)
        if y >= 27:
            hw = 17.5 - (y - 35) * 0.15 if y > 35 else 17.5
        else:
            t = (27.0 - y) / 18.0  # 0 at y=27 .. 1 at y=9
            hw = 17.5 * math.sqrt(max(0.0, 1.0 - (t ** 1.85)))
        x0 = int(round(24.0 - hw))
        x1 = int(round(24.0 + hw))
        if x1 < x0:
            continue
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / span  # 0.0 left .. 1.0 right
            if x == x0 or x == x1 or y == 39 or hw < 2.2:
                c.px(x, y, nvy[0])
                continue
            # Segmented navy-and-cream insulated canvas panels:
            # Left wing (u < 0.24): navy, Front-center panel (0.24..0.64): warm cream, Right 3/4 side (u > 0.64): deep navy!
            rib1 = abs(u - 0.24) < 0.035
            rib2 = abs(u - 0.64) < 0.035
            if rib1 or rib2:
                c.px(x, y, stl[1])  # external structural fiberglass/steel hoop rib seam!
            elif u < 0.24:
                c.px(x, y, blu[3] if u < 0.12 and y < 28 else nvy[3])
            elif u <= 0.64:
                # Warm insulated cream canvas front panel + quilted diamond stitching!
                stitch = ((x + y) % 6 == 0) and y > 15
                if stitch:
                    c.px(x, y, kin[2])
                elif y < 18:
                    c.px(x, y, crm[6])
                elif u < 0.45:
                    c.px(x, y, crm[5])
                else:
                    c.px(x, y, crm[3])
            else:
                # Shaded 3/4 right navy side panel
                c.px(x, y, nvy[2] if u < 0.82 else nvy[1])

    # Arched zippered navy entrance doorway on front cream panel (x=15..25, y=22..39)
    for y in range(22, 39):
        arch_dx = 1 if y <= 23 else 0
        for x in range(15 + arch_dx, 26 - arch_dx):
            if x in (15 + arch_dx, 25 - arch_dx) or y == 22:
                c.px(x, y, nvy[0])  # heavy weatherproof zipper track
            elif x == 20:
                c.px(x, y, stl[4] if y % 2 == 0 else nvy[0])  # center vertical zipper teeth
            else:
                c.px(x, y, nvy[3] if x < 20 else nvy[2])

    # Glowing warm interior lantern window on the right 3/4 panel (x=31..37, y=22..28)
    c.rect(30, 22, 37, 28, nvy[0])
    c.rect(31, 23, 36, 27, org[3])
    c.rect(32, 24, 35, 26, org[5])
    c.px(33, 24, yel[5])
    c.vline(34, 23, 27, nvy[1])
    c.hline(31, 36, 25, nvy[1])

    # Windblown snow cap settled atop the shelter dome crown (x=15..32, y=8..13)
    for x in range(15, 33):
        yt = 8 + abs(x - 23) // 3
        c.px(x, yt, cw[1] if x > 28 else wht[6])
        c.px(x, yt + 1, wht[6] if x < 26 else cw[3])
        if abs(x - 23) <= 6:
            c.px(x, yt + 2, wht[5] if x < 25 else cw[2])

    # Red ice-screw guy-line pegs anchored into lake ice left & right (x=4 & x=43)
    c.line(8, 31, 4, 39, cw[3])
    c.vline(4, 38, 40, R["red"][4])
    c.line(40, 31, 44, 39, cw[2])
    c.vline(44, 38, 40, R["red"][3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-ice-hol", 2, 2, "Class B (decal)", make_ice_hol),
    ("sn-w02-ice-shk", 3, 3, "Class A", make_ice_shk),
    ("sn-w02-ice-rod", 2, 2, "Class B", make_ice_rod),
    ("sn-w02-ice-aug", 2, 2, "Class B", make_ice_aug),
    ("sn-w02-ice-bkt", 2, 2, "Class B", make_ice_bkt),
    ("sn-w02-ice-brz", 2, 2, "Class B", make_ice_brz),
    ("sn-w02-ice-sld", 3, 2, "Class B", make_ice_sld),
    ("sn-w02-ice-cut", 3, 2, "Class B", make_ice_cut),
    ("sn-w02-ice-net", 2, 2, "Class B", make_ice_net),
    ("sn-w02-ice-tnt", 3, 3, "Class A", make_ice_tnt),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b05 Ice-Fishing Hole, Shanty, Auger, Arctic Char, Sled & Canvas Shelter (4x QA)",
        fill=(235, 240, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
