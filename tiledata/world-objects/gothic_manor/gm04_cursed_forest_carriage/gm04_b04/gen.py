#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM04 batch gm04_b04.

Slug: gm04_cursed_forest_carriage / Batch: gm04_b04
Title: 안개 낀 고딕 마을 거리·우물·분수·벤치·표지판·상점 노점 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible roof/basin/counter top planes + front elevations,
cool moonlight stone/slate lighting + warm gaslamp/brazier/candle glows drawn AFTER outlining).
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
BATCH_KEY = "gm04_b04"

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
    """Crisp pixel-art canvas strictly locked to gothic-manor.json RGBA tuples."""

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
# Gothic Village Street & Plaza Helpers
# ---------------------------------------------------------------------------
def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    for y in range(max(0, int(cy - ry - 1)), min(c.h - 1, int(cy + ry + 1)) + 1):
        for x in range(max(0, int(cx - rx - 1)), min(c.w - 1, int(cx + rx + 1)) + 1):
            if c.buf[y, x, 3] != 0:
                continue
            d = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if d <= 0.78:
                c.px(x, y, ink[0])
            elif d <= 1.0:
                c.px(x, y, asp[0])


def draw_hanging_lantern(c: Canvas, lx: int, ly: int) -> None:
    """Small wrought-iron wayside lantern with warm amber flame drawn AFTER outlining."""
    kr = R["kuro"]
    org = R["orange"]
    ch = R["cha"]
    c.px(lx, ly - 1, ch[6])
    c.hline(lx - 1, lx + 1, ly, kr[2])
    c.rect(lx - 2, ly + 1, lx + 2, ly + 4, R["ink"][0])
    c.hline(lx - 1, lx + 1, ly + 5, kr[1])
    # Warm glow core AFTER frame!
    c.rect(lx - 1, ly + 1, lx + 1, ly + 4, org[3])
    c.px(lx, ly + 2, org[5])
    c.px(lx, ly + 3, org[4])


# ---------------------------------------------------------------------------
# 10 Foggy Gothic Village Street Generators (gm04_b04)
# ---------------------------------------------------------------------------
def make_vil_fnt() -> Canvas:
    """gm-w04-vil-fnt (4x4 = 64x64): Weathered grey-stone gothic lion square fountain."""
    c = Canvas(4, 4)
    draw_ground_shadow(c, 32.0, 49.0, 27.5, 10.5)

    ink = R["ink"]
    st = R["stone"]
    gl = R["glass"]
    ms = R["moss"]
    cw = R["coolwhite"]

    # 1) Lower Wide 3/4 Stone Basin Wall & Coping Rim (cx=32, cy=43, rx=25, ry=11)
    # Front stone wall skirt dropping from y=43 to y=56
    for y in range(36, 58):
        for x in range(6, 58):
            dx = (x - 32.0) / 25.0
            # Lower base ellipse centered at cy=49, upper rim centered at cy=42
            d_top = math.hypot(dx, (y - 42.0) / 10.0)
            d_bot = math.hypot(dx, (y - 49.0) / 10.0)
            if y >= 42 and d_bot <= 1.03 and d_top > 0.92:
                if d_bot >= 0.96:
                    c.px(x, y, ink[0])
                else:
                    joint = (x in (16, 26, 38, 48)) or (y == 51)
                    if joint:
                        c.px(x, y, st[1])
                    elif dx < -0.35:
                        c.px(x, y, st[4])
                    elif dx < 0.35:
                        c.px(x, y, st[3] if y < 52 else st[2])
                    else:
                        c.px(x, y, st[1])

    # 3/4 Upper Basin Coping Ring & Shimmering Moonlight Pool (cy=42, rx=25, ry=10)
    for y in range(31, 53):
        for x in range(6, 58):
            dx = (x - 32.0) / 25.0
            dy = (y - 42.0) / 10.0
            d = math.hypot(dx, dy)
            if d <= 1.03:
                if d >= 0.96:
                    c.px(x, y, ink[0])
                elif d >= 0.80:
                    # Thick sculpted limestone coping rim
                    c.px(x, y, st[5] if (dx + dy < -0.3) else (st[3] if dx < 0.4 else st[2]))
                else:
                    # Deep moonlight-tinted pool water inside basin!
                    rip = abs(d - 0.56) < 0.06 or abs(d - 0.30) < 0.05
                    if dy < -0.52:
                        col = gl[1]  # inner back-rim cast shadow on water
                    elif rip and ((x + y) % 2 == 0):
                        col = gl[5]
                    elif dx + dy < -0.15:
                        col = gl[3]
                    else:
                        col = gl[2]
                    c.px(x, y, col)

    # Moss clumps & drifting cool plaza fog wisps at fountain base
    for mx, my in [(11, 51), (12, 52), (21, 55), (22, 55), (44, 54), (45, 53)]:
        c.px(mx, my, ms[3] if mx % 2 == 0 else ms[2])
    for fx, fy in [(8, 55), (9, 55), (10, 55), (51, 54), (52, 54), (53, 55)]:
        c.px(fx, fy, gl[4])

    # 2) Central Carved Gothic Lion Pedestal (x=27..36, y=24..43)
    c.rect(26, 38, 37, 43, ink[0])
    c.rect(27, 39, 36, 42, st[2])
    c.hline(27, 36, 38, st[4])
    c.rect(28, 25, 35, 38, ink[0])
    for y in range(25, 38):
        c.px(29, y, st[4])
        c.px(30, y, st[3])
        c.px(31, y, st[3])
        c.px(32, y, st[2])
        c.px(33, y, st[2])
        c.px(34, y, st[1])

    # Carved Stone Lion-Head Spouts (Left x=27, Right x=36, Front x=31..32 at y=30..33)
    c.rect(26, 29, 28, 32, st[4])
    c.px(26, 31, ink[0])
    c.rect(35, 29, 37, 32, st[2])
    c.px(37, 31, ink[0])
    c.rect(30, 30, 33, 33, st[4])
    c.px(31, 32, ink[0])  # front lion mouth spout

    # 3) Upper Scalloped Stone Chalice Bowl (cx=32, cy=22, rx=11, ry=4.5) + Gothic Spire (y=7..21)
    c.ellipse(32.0, 22.5, 11.2, 4.6, ink[0])
    c.ellipse(32.0, 22.2, 10.2, 3.8, st[3])
    c.ellipse(32.0, 21.6, 8.8, 2.6, gl[3])  # upper bowl water
    c.hline(25, 38, 20, st[5])  # upper bowl moonlit rim
    # Upper spire finial
    c.rect(30, 12, 33, 21, ink[0])
    c.vline(31, 12, 21, st[4])
    c.vline(32, 12, 21, st[2])
    c.vline(31, 8, 11, st[5])
    c.px(32, 9, ink[0])

    # 4) Cool Moonlight Water Jets & Foam Splashes (drawn AFTER stone outlining!)
    # Crown spray at top spire (y=5..10)
    for wx, wy, wcol in [
        (31, 6, cw[5]), (32, 6, gl[6]), (30, 7, gl[6]), (33, 7, gl[5]),
        (28, 9, gl[5]), (29, 8, gl[6]), (34, 8, gl[5]), (35, 9, gl[4]),
        (26, 12, gl[5]), (25, 16, gl[4]), (24, 19, gl[5]),
        (37, 12, gl[4]), (38, 16, gl[4]), (39, 19, gl[5]),
    ]:
        c.px(wx, wy, wcol)

    # Arching lion-spout water arcs falling into lower pool + foam splash rings!
    for step in range(12):
        t = step / 11.0
        # Left spout arc from (26, 31) -> (16, 42)
        lx = int(round(26 - 10 * t))
        ly = int(round(31 - 2 * math.sin(t * math.pi) + 11 * (t * t)))
        c.px(lx, ly, gl[6] if step % 2 == 0 else gl[4])
        # Right spout arc from (37, 31) -> (47, 42)
        rx = int(round(37 + 10 * t))
        ry = ly
        c.px(rx, ry, gl[5] if step % 2 == 0 else gl[4])
    # Front lion spout stream + splash foam
    for fy in range(33, 45):
        c.px(31, fy, gl[6] if fy % 2 == 0 else gl[4])
    for sx, sy in [(15, 42), (17, 42), (16, 43), (46, 42), (48, 42), (47, 43), (30, 45), (32, 45)]:
        c.px(sx, sy, cw[5])
    return c


def make_vil_stl() -> Canvas:
    """gm-w04-vil-stl (4x3 = 64x48): Dark-wood Victorian street stall with burgundy awning, herbs & candles."""
    c = Canvas(4, 3)
    draw_ground_shadow(c, 32.0, 43.0, 28.0, 3.6)

    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    mp = R["maple"]
    kr = R["kuro"]
    ch = R["cha"]
    mid = R["midori"]
    tl = R["teal"]
    rd = R["red"]
    cr = R["cream"]
    org = R["orange"]

    # Back Corner Timber Posts & Dark Backing Shelf (x=9..54, y=16..31)
    c.rect(10, 17, 53, 30, dw[0])
    c.hline(11, 52, 22, wd[2])  # back apothecary shelf plank
    # Tiny potion jars on back shelf
    for jx, jcol in [(16, tl[3]), (20, rd[2]), (25, ch[5]), (38, tl[4]), (43, mp[3]), (47, ch[6])]:
        c.rect(jx, 19, jx + 1, 21, jcol)

    # Hanging Dried Herb & Lavender Bundles under Eaves
    for hx in (15, 23, 32, 41, 48):
        c.vline(hx, 17, 20, mid[3])
        c.px(hx - 1, 19, mid[4])
        c.px(hx + 1, 20, R["navy"][4] if hx % 2 == 1 else mid[2])

    # Four Turned Dark-Walnut Corner Posts (front posts at x=8..10 and x=53..55)
    for px0 in (8, 53):
        c.rect(px0, 16, px0 + 2, 43, ink[0])
        c.vline(px0 + 1, 16, 42, wd[3] if px0 < 30 else wd[2])

    # 3/4 Dark-Wood Display Counter:
    # 1) Visible 3/4 Counter Top Plane (x=6..57, y=27..32) + Burgundy Velvet Runner
    c.polygon([(8, 27), (55, 27), (57, 32), (6, 32)], ink[0])
    c.rect(8, 28, 55, 31, wd[4])
    c.hline(7, 56, 31, wd[5])
    # Velvet display cloth runner on center counter (x=23..41, y=28..32)
    c.rect(23, 28, 41, 31, mp[2])
    c.hline(24, 40, 28, mp[3])

    # 2) Recessed Paneled Wooden Counter Front Skirt (x=7..56, y=33..43)
    c.rect(7, 33, 56, 43, ink[0])
    c.rect(8, 33, 55, 42, wd[2])
    for bx0, bx1 in [(11, 22), (25, 38), (41, 52)]:
        c.rect(bx0, 35, bx1, 40, ink[0])
        c.rect(bx0 + 1, 36, bx1 - 1, 39, dw[2])
        c.hline(bx0 + 1, bx1 - 1, 39, wd[3])
    # Draped velvet front swag
    c.hline(24, 40, 33, ch[6])
    c.hline(25, 39, 34, mp[3])

    # Goods on 3/4 Counter Top: Lit Candles, Elixir Flasks, Skull/Silver Relic & Herb Basket!
    # Left: Glowing tallow wax candles (x=12..17)
    c.vline(13, 25, 29, cr[5])
    c.px(13, 24, org[5])
    c.px(13, 23, org[3])
    c.vline(16, 26, 29, cr[4])
    c.px(16, 25, org[5])
    # Mid-left: Emerald & Ruby glass potion bottles (x=20..27)
    c.rect(20, 26, 22, 29, ink[0])
    c.rect(20, 27, 21, 29, tl[4])
    c.px(20, 25, ch[6])
    c.rect(25, 26, 27, 29, ink[0])
    c.rect(25, 27, 26, 29, rd[3])
    c.px(25, 26, rd[5])
    # Center velvet cloth: Pale skull relic + antique silver chalice (x=30..38)
    c.rect(30, 26, 33, 29, R["kinari"][4])
    c.px(31, 28, ink[0])
    c.px(33, 28, ink[0])
    c.vline(37, 26, 29, R["steel"][5])
    c.hline(36, 38, 26, R["steel"][6])
    c.hline(36, 38, 29, R["steel"][4])
    # Right: Woven herb basket overflowing with green/crimson herbs (x=44..51)
    c.rect(44, 27, 51, 30, ink[0])
    c.rect(45, 28, 50, 29, ch[5])
    for hx, hcol in [(45, mid[4]), (46, mid[5]), (47, rd[3]), (48, mid[3]), (49, mid[4]), (50, rd[4])]:
        c.px(hx, 26, hcol)
        c.px(hx, 27, mid[2])

    # 3) Sloped 3/4 Striped Burgundy-and-Charcoal Fabric Awning Roof (x=4..59, y=5..18)
    for y in range(6, 16):
        t = (y - 6) / 9.0
        x0 = int(round(9 - 4 * t))
        x1 = int(round(54 + 4 * t))
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            stripe = ((x - x0) // 5) % 2 == 0
            if y == 6:
                col = ch[6] if x % 4 == 0 else ink[0]
            elif stripe:
                col = mp[4] if t < 0.35 else (mp[3] if t < 0.75 else mp[2])
            else:
                col = kr[3] if t < 0.35 else (kr[2] if t < 0.75 else kr[1])
            c.px(x, y, col)

    # Scalloped front awning valance & golden tassels (y=16..18)
    for x in range(5, 59):
        stripe = ((x - 5) // 5) % 2 == 0
        scallop_drop = 18 if ((x % 5) in (1, 2, 3)) else 17
        for y in range(16, scallop_drop + 1):
            if y == scallop_drop:
                c.px(x, y, ch[6] if (x % 5 == 2) else ink[0])
            else:
                c.px(x, y, mp[2] if stripe else kr[1])

    # Brass roof corner finials + Hanging Warm Amber Stall Lantern on front-left post (AFTER outlining!)
    c.px(9, 4, ch[7])
    c.px(9, 5, ch[5])
    c.px(54, 4, ch[7])
    c.px(54, 5, ch[5])
    c.hline(5, 8, 19, kr[3])
    draw_hanging_lantern(c, 5, 20)
    return c


def make_vil_brd() -> Canvas:
    """gm-w04-vil-brd (3x3 = 48x48): Steep-roofed village bounty noticeboard with yellowed posters & lantern."""
    c = Canvas(3, 3)
    draw_ground_shadow(c, 23.0, 43.0, 18.0, 3.2)

    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["stone"]
    kw = R["kawara"]
    kr = R["kuro"]
    kn = R["kinari"]
    ch = R["cha"]
    rd = R["red"]

    # Stone plinth post bases (x=8..13 and x=32..37, y=39..43)
    for sx0 in (8, 32):
        c.rect(sx0, 39, sx0 + 5, 43, ink[0])
        c.hline(sx0 + 1, sx0 + 4, 39, st[4])
        c.rect(sx0 + 1, 40, sx0 + 4, 42, st[2])

    # Heavy Dark-Timber Support Posts (x=9..12 and x=33..36, y=15..39)
    for px0 in (9, 33):
        c.rect(px0, 15, px0 + 3, 39, ink[0])
        c.vline(px0 + 1, 15, 38, wd[3])
        c.vline(px0 + 2, 15, 38, dw[2])

    # Framed Recessed Noticeboard Backing (x=12..33, y=16..35)
    c.rect(12, 16, 33, 35, ink[0])
    c.hline(12, 33, 34, wd[4])  # projecting lower rain sill
    c.rect(13, 17, 32, 33, dw[1])

    # 6 Yellowed & Parchment Monster Bounty Posters pinned on board!
    posters = [
        (14, 18, 19, 25, kn[4], True),   # top-left pale bounty with sketch
        (21, 18, 26, 26, ch[7], True),   # top-mid yellowed monster wanted bill
        (28, 19, 31, 24, kn[3], False),  # top-right small note
        (15, 27, 20, 32, ch[6], False),  # bottom-left aged parchment
        (22, 28, 26, 32, kn[4], False),  # bottom-mid notice
        (28, 26, 31, 32, ch[7], True),   # bottom-right tall scroll
    ]
    for x0, y0, x1, y1, pcol, has_seal in posters:
        c.rect(x0, y0, x1, y1, pcol)
        c.vline(x1, y0 + 1, y1, kn[1])  # paper curl shadow
        # Tiny dark monster silhouette / text lines
        for ty in range(y0 + 2, y1 - 1, 2):
            c.hline(x0 + 1, x1 - 1, ty, dw[2])
        if has_seal:
            c.px(x1 - 1, y1 - 1, rd[3])  # crimson wax bounty seal!
        c.px((x0 + x1) // 2, y0, kr[4])  # iron nail head

    # Steep-Pitched 3/4 Slate-Shingled Gothic Hood Roof (x=4..41, y=5..16)
    for y in range(6, 16):
        t = (y - 6) / 9.0
        x0 = int(round(10 - 5 * t))
        x1 = int(round(35 + 5 * t))
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        shingle_row = (y % 3 == 0)
        for x in range(x0, x1 + 1):
            shingle_col = ((x + (y // 3) * 2) % 4 == 0)
            if shingle_row or shingle_col:
                col = kw[1]
            elif x < 23:
                col = kw[5] if y < 10 else kw[4]
            else:
                col = kw[3] if y < 11 else kw[2]
            c.px(x, y, col)
    c.hline(5, 40, 16, ink[0])
    # Wrought-iron roof ridge crest & gothic finials (y=4..6)
    c.hline(10, 35, 5, kr[4])
    for fx in range(11, 35, 4):
        c.px(fx, 4, kr[5])
    c.px(10, 3, ch[6])
    c.px(35, 3, ch[6])

    # Wrought-Iron Side Bracket & Warm Glowing Amber Bounty Lantern at right (x=37..43, y=18..26)
    c.hline(37, 41, 18, kr[3])
    c.px(38, 19, kr[2])
    draw_hanging_lantern(c, 41, 19)
    return c


def make_vil_bnc() -> Canvas:
    """gm-w04-vil-bnc (3x2 = 48x32): Scrolled black cast-iron & dark-slat Victorian street bench."""
    c = Canvas(3, 2)
    draw_ground_shadow(c, 24.0, 27.5, 19.5, 3.0)

    ink = R["ink"]
    kr = R["kuro"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]

    # Back cast-iron leg posts & ornate scrolled backrest frame (x=8..39, y=8..26)
    c.rect(8, 8, 39, 17, ink[0])
    # Three horizontal dark-mahogany backrest slats (y=9..10, 12..13, 15..16)
    for sy in (9, 12, 15):
        c.hline(10, 37, sy, wd[4])
        c.hline(10, 37, sy + 1, wd[2])
        c.hline(10, 37, sy + 2, ink[0])

    # Ornate Wrought-Iron Central Gothic Medallion & Crest in Backrest (x=21..26, y=7..16)
    c.rect(21, 7, 26, 16, ink[0])
    c.rect(22, 8, 25, 15, kr[2])
    c.hline(22, 25, 7, kr[5])  # moonlit crest arch
    c.px(23, 6, ch[6])
    c.px(24, 6, ch[5])
    c.px(23, 11, ch[6])  # brass rosette in center of iron scroll
    c.px(24, 11, kr[4])

    # True 3/4 Foreshortened Horizontal Wooden Seat Plane (x=7..40, y=17..21)
    c.polygon([(8, 17), (39, 17), (41, 21), (6, 21)], ink[0])
    c.hline(9, 38, 18, wd[4])
    c.hline(8, 39, 19, wd[5])  # bright moonlit front seat slat
    c.hline(7, 40, 20, wd[3])
    c.hline(7, 40, 21, dw[1])

    # Scrolled Black Cast-Iron Armrests & Cabriole Legs (Left x=6..10, Right x=37..41)
    for lx, is_left in [(7, True), (39, False)]:
        # Vertical backrest iron stile
        c.vline(lx + (1 if is_left else -1), 7, 17, kr[4] if is_left else kr[3])
        c.px(lx + (1 if is_left else -1), 6, kr[5])
        # Curved S-scroll armrest (y=13..20)
        c.hline(lx - 1, lx + 2, 14, kr[4])
        c.hline(lx - 1, lx + 2, 15, ink[0])
        c.vline(lx, 15, 27, kr[3] if is_left else kr[2])
        c.vline(lx + 1, 15, 27, ink[0])
        # Back leg foot peeking at y=22..25
        bx = lx + (3 if is_left else -3)
        c.vline(bx, 22, 25, kr[1])
        c.px(lx - 1, 27, kr[4])  # scrolled iron foot pad
        c.px(lx + 1, 27, ink[0])
    # Center under-seat cast-iron stretcher arch
    c.hline(10, 37, 23, kr[2])
    c.hline(10, 37, 24, ink[0])

    # Fallen crimson & autumn leaves resting on bench seat & street below!
    for fx, fy, fcol in [
        (14, 19, rd[4]), (15, 19, mp[3]), (31, 18, ch[6]), (32, 19, rd[3]),
        (12, 27, mp[3]), (19, 28, rd[3]), (34, 28, ch[5]), (42, 27, rd[2]),
    ]:
        c.px(fx, fy, fcol)
    return c


def make_vil_sgn() -> Canvas:
    """gm-w04-vil-sgn (2x3 = 32x48): Ornate wrought-iron hanging tavern post with black raven & moon."""
    c = Canvas(2, 3)
    draw_ground_shadow(c, 11.0, 44.0, 7.5, 2.5)

    ink = R["ink"]
    kr = R["kuro"]
    st = R["stone"]
    ch = R["cha"]
    nav = R["navy"]
    cw = R["coolwhite"]

    # Molded 3/4 Stone & Cast-Iron Curb Base on left (x=5..13, y=38..44)
    c.rect(5, 41, 13, 44, ink[0])
    c.hline(6, 12, 41, st[4])
    c.rect(6, 42, 12, 43, st[2])
    c.rect(7, 35, 11, 40, ink[0])
    c.vline(8, 36, 40, kr[4])
    c.vline(9, 36, 40, kr[2])
    c.vline(10, 36, 40, kr[1])
    c.hline(7, 11, 35, ch[5])

    # Tall Wrought-Iron Mast (x=8..10, y=5..35) + Spear Finial
    c.vline(8, 6, 35, kr[4])
    c.vline(9, 6, 35, kr[2])
    c.vline(10, 6, 35, ink[0])
    c.px(9, 3, ch[7])
    c.hline(8, 10, 4, ch[6])
    c.px(9, 5, ch[5])

    # Ornate Scrolled Wrought-Iron Gallows Arm extending right (x=11..28, y=7..14)
    c.hline(11, 27, 8, kr[4])
    c.hline(11, 28, 9, ink[0])
    c.px(28, 8, ch[6])  # scroll curl tip
    c.px(29, 9, ch[5])
    # Top filigree scroll curves & diagonal iron brace
    c.line(11, 14, 17, 9, kr[3])
    c.line(11, 15, 18, 9, ink[0])
    for sx, sy in [(14, 6), (15, 6), (16, 7), (21, 6), (22, 6), (23, 7)]:
        c.px(sx, sy, kr[3])

    # Two brass suspension rings at x=16 and x=24, y=10..12
    for rx in (16, 24):
        c.vline(rx, 10, 12, ch[6])
        c.px(rx + 1, 11, ink[0])

    # Hanging Gothic Shield Tavern Signboard (x=13..27, y=13..29)
    c.polygon([(13, 13), (27, 13), (27, 24), (20, 29), (13, 24)], ink[0])
    # Antique brass/wood outer shield border
    c.polygon([(14, 14), (26, 14), (26, 24), (20, 28), (14, 24)], ch[5])
    c.hline(14, 26, 14, ch[7])
    # Midnight-indigo painted sign field inside border
    c.polygon([(15, 15), (25, 15), (25, 23), (20, 27), (15, 23)], nav[1])
    c.hline(15, 25, 15, nav[0])

    # Painted Tavern Emblem: Luminous Pale Crescent Moon + Perched Black Raven Silhouette!
    # Pale crescent moon on upper-right of shield (x=21..24, y=16..20)
    for mx, my, mcol in [
        (22, 16, cw[5]), (23, 16, cw[4]), (24, 17, cw[5]),
        (24, 18, cw[5]), (24, 19, cw[4]), (23, 20, cw[5]), (22, 20, cw[3]),
    ]:
        c.px(mx, my, mcol)
    # Perched Black Raven Silhouette facing right toward moon (x=16..21, y=17..24)
    c.rect(18, 19, 20, 22, kr[0])
    c.px(19, 17, kr[1])  # raven head
    c.px(20, 17, kr[0])
    c.px(21, 17, ch[6])  # sharp beak pointing at moon!
    c.px(19, 18, kr[2])
    c.px(18, 19, kr[3])  # wing highlight
    c.px(17, 22, kr[0])  # tail feathers
    c.px(16, 23, ink[0])
    c.hline(16, 23, 23, ch[4])  # painted golden perch branch

    # Tiny warm glowing tavern mini-lamp mounted on post at left (x=5..7, y=16..21)
    c.hline(6, 7, 16, kr[3])
    draw_hanging_lantern(c, 5, 17)
    return c


def make_vil_clk() -> Canvas:
    """gm-w04-vil-clk (2x4 = 32x64): Tall black-and-gold cast-iron Victorian plaza street clock."""
    c = Canvas(2, 4)
    draw_ground_shadow(c, 16.0, 59.0, 9.5, 3.0)

    ink = R["ink"]
    kr = R["kuro"]
    ch = R["cha"]
    org = R["orange"]

    # 1) Molded 3/4 Black-and-Gold Octagonal Cast-Iron Pedestal (x=9..22, y=46..59)
    c.rect(9, 55, 22, 59, ink[0])
    c.hline(10, 21, 55, kr[4])
    c.rect(10, 56, 21, 58, kr[1])
    c.hline(10, 21, 56, ch[5])  # gold base trim strip

    c.rect(11, 46, 20, 54, ink[0])
    c.hline(11, 20, 46, ch[6])  # gold cornice molding
    for y in range(47, 55):
        c.px(12, y, kr[4])
        c.rect(13, y, 18, y, kr[1])
        c.px(19, y, kr[0])
    # Recessed gold-trimmed panel on pedestal
    c.rect(13, 48, 18, 53, ch[5])
    c.rect(14, 49, 17, 52, kr[2])

    # 2) Fluted Black-and-Gold Column Shaft (x=13..18, y=25..45)
    for y in range(25, 46):
        is_ring = y in (28, 37, 45)
        c.px(13, y, ink[0])
        c.px(14, y, ch[7] if is_ring else kr[4])
        c.px(15, y, ch[6] if is_ring else kr[2])
        c.px(16, y, ch[5] if is_ring else kr[2])
        c.px(17, y, ch[4] if is_ring else kr[1])
        c.px(18, y, ink[0])

    # Scrolled Cast-Iron Neck Brackets cradling clock drum (y=21..27)
    for dx, col in [(-3, kr[3]), (-4, kr[4]), (3, kr[2]), (4, kr[1])]:
        c.vline(15 + (dx if dx < 0 else dx + 1), 22, 26, col)
    c.hline(10, 21, 25, ch[5])

    # 3) 3/4 Cylindrical Clock Drum Depth (cx=17.5, cy=15, r=8.5) + Front Gold Bezel (cx=15, cy=15, r=8.5)
    # 3/4 Dark cast-iron drum side extending 3px right for clear 3D cylinder thickness!
    for y in range(6, 25):
        for x in range(8, 26):
            d_side = math.hypot((x - 17.5) / 8.2, (y - 15.0) / 8.5)
            if d_side <= 1.0:
                c.px(x, y, ink[0] if d_side > 0.88 else (kr[3] if y < 12 else kr[1]))

    # Ornate Crown Spire & Acorn Finial atop Clock Drum (x=13..18, y=2..7)
    c.rect(13, 5, 18, 7, ink[0])
    c.hline(14, 17, 5, ch[6])
    c.vline(15, 2, 4, ch[7])
    c.vline(16, 3, 4, ink[0])

    # Front Circular Gold-and-Ebony Clock Bezel + Illuminated Amber Clock Face (drawn AFTER outline!)
    cx, cy = 15, 15
    for y in range(6, 25):
        for x in range(6, 25):
            d = math.hypot(x - cx, y - cy)
            if 7.6 < d <= 8.8:
                c.px(x, y, ink[0])
            elif 6.4 < d <= 7.6:
                # Polished antique gold bezel ring
                c.px(x, y, ch[7] if (x - cx + y - cy < -2) else (ch[5] if x - cx < 3 else ch[4]))
            elif d <= 6.4:
                # Warm amber-lit frosted glass clock dial!
                if d < 2.5:
                    col = org[5]
                elif d < 4.8:
                    col = ch[7]
                else:
                    col = org[4]
                c.px(x, y, col)

    # 12 Crisp Cardinal/Hour Ticks + Midnight Clock Hands (11:55) on Illuminated Face!
    for tx, ty in [
        (cx, cy - 5), (cx, cy + 5), (cx - 5, cy), (cx + 5, cy),
        (cx - 3, cy - 4), (cx + 3, cy - 4), (cx - 4, cy + 3), (cx + 4, cy + 3),
    ]:
        c.px(tx, ty, kr[2])
    # Minute hand pointing straight up (12), Hour hand pointing up-left (11)
    c.vline(cx, cy - 4, cy, ink[0])
    c.line(cx, cy, cx - 3, cy - 2, ink[0])
    c.px(cx, cy, ch[5])  # brass center pin
    return c


def make_vil_brl() -> Canvas:
    """gm-w04-vil-brl (3x2 = 48x32): Weathered stack of dark iron-banded tavern barrels, crates & sacks."""
    c = Canvas(3, 2)
    draw_ground_shadow(c, 24.0, 27.5, 21.0, 3.6)

    ink = R["ink"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    stl = R["steel"]
    ch = R["cha"]
    mp = R["maple"]
    fol = R["foliage"]

    # 1) Back-Left Upright Iron-Banded Dark Oak Wine Barrel (x=6..19, y=7..25)
    for y in range(9, 26):
        bulge = 1 if 13 <= y <= 21 else 0
        x0, x1 = 7 - bulge, 18 + bulge
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        is_hoop = y in (11, 16, 22)
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if is_hoop:
                col = stl[4] if u < 0.35 else (stl[3] if u < 0.72 else stl[1])
            elif (x - x0) % 3 == 0:
                col = dw[1]  # stave seam
            else:
                col = wd[4] if u < 0.32 else (wd[2] if u < 0.72 else dw[1])
            c.px(x, y, col)
    c.hline(7, 18, 25, ink[0])
    # 3/4 Oval Barrel Top Head (cx=12.5, cy=8.5, rx=6, ry=2.2) + dark red wine stain!
    c.ellipse(12.5, 8.5, 6.2, 2.4, ink[0])
    c.ellipse(12.5, 8.5, 5.2, 1.6, wd[4])
    c.px(14, 8, mp[2])  # burgundy wine bung stain
    c.px(15, 8, mp[3])

    # 2) Right 3/4 Slatted Wooden Wine Crate with Green Glass Bottle Necks (x=28..43, y=10..26)
    c.polygon([(28, 13), (31, 10), (43, 10), (43, 23), (40, 26), (28, 26)], ink[0])
    # 3/4 Crate top lid/open bottles compartment (y=11..13)
    c.polygon([(29, 13), (31, 11), (42, 11), (40, 13)], dw[1])
    # Green glass wine bottle necks & corks peeking from open crate top!
    for bx in (32, 35, 38, 40):
        c.vline(bx, 8, 12, fol[3])
        c.px(bx + 1, 10, ink[0])
        c.px(bx, 7, ch[6])  # cork top
    # Crate front slatted face (x=29..39, y=14..25) + 3/4 right side (x=40..42)
    c.rect(29, 14, 39, 25, cd[3])
    c.hline(29, 39, 14, cd[5])  # top crate frame rail
    c.hline(29, 39, 19, ink[0])  # slat gap
    c.hline(29, 39, 22, ink[0])
    c.line(30, 24, 38, 15, cd[4])  # diagonal wooden brace
    c.rect(41, 12, 42, 23, cd[1])

    # 3) Center-Front Horizontal 3/4 Tavern Cask on Chocks (x=15..32, y=15..28)
    for x in range(16, 31):
        bulge = 1 if 20 <= x <= 26 else 0
        y0, y1 = 16 - bulge, 26 + bulge
        c.px(x, y0 - 1, ink[0])
        c.px(x, y1 + 1, ink[0])
        is_hoop = x in (18, 23, 28)
        for y in range(y0, y1 + 1):
            v = (y - y0) / max(1, y1 - y0)
            if is_hoop:
                col = stl[5] if v < 0.35 else (stl[3] if v < 0.75 else stl[1])
            elif (y - y0) % 3 == 0:
                col = dw[1]
            else:
                col = wd[4] if v < 0.32 else (wd[3] if v < 0.68 else dw[2])
            c.px(x, y, col)
    # Front 3/4 oval cask head at left (cx=16, cy=21, rx=2.4, ry=5.2) + brass tap spigot!
    c.ellipse(16.0, 21.0, 2.6, 5.5, ink[0])
    c.ellipse(16.2, 21.0, 1.7, 4.4, wd[3])
    c.hline(13, 15, 22, ch[6])  # brass spigot
    c.px(13, 23, ch[7])

    # 4) Tied Plump Burlap Sack leaning front-left (x=4..13, y=18..28)
    er = R["earth"]
    c.ellipse(8.5, 23.5, 4.6, 4.2, ink[0])
    c.ellipse(8.5, 23.5, 3.6, 3.2, er[2])
    c.ellipse(7.8, 22.8, 2.2, 2.0, er[4])
    # Tied sack neck & twine knot at top (x=7..10, y=17..19)
    c.hline(7, 10, 19, dw[2])
    c.hline(7, 10, 18, er[4])
    c.px(8, 17, er[5])
    return c


def make_vil_brz() -> Canvas:
    """gm-w04-vil-brz (2x2 = 32x32): Perforated iron street watchman brazier glowing orange-red."""
    c = Canvas(2, 2)
    draw_ground_shadow(c, 16.0, 27.5, 11.0, 3.0)
    # Warm orange firelight cast onto ground shadow!
    org = R["orange"]
    rd = R["red"]
    for gx, gy, gcol in [
        (12, 27, org[1]), (14, 28, org[2]), (16, 28, org[3]), (18, 28, org[2]), (20, 27, org[1]),
    ]:
        c.px(gx, gy, gcol)

    ink = R["ink"]
    kr = R["kuro"]

    # Round Iron Ash Pan & Three Tripod Splayed Legs (y=22..28)
    c.ellipse(16.0, 26.0, 6.2, 2.0, ink[0])
    c.ellipse(16.0, 25.8, 5.2, 1.2, kr[2])
    c.px(15, 25, org[2])  # fallen glowing ember on ash pan
    c.px(17, 26, org[3])
    # Left, Right & Center Tripod Legs
    c.line(10, 22, 8, 27, kr[3])
    c.line(11, 22, 9, 27, ink[0])
    c.line(21, 22, 23, 27, kr[2])
    c.line(22, 22, 24, 27, ink[0])
    c.vline(15, 23, 28, kr[3])
    c.vline(16, 23, 28, ink[0])

    # Flared Cylindrical Cast-Iron Fire Basket (x=8..23, y=12..23)
    for y in range(12, 24):
        inset = (y - 12) // 5
        x0, x1 = 9 + inset, 22 - inset
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        is_band = y in (13, 18, 23)
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            if is_band:
                c.px(x, y, kr[4] if u < 0.35 else (kr[2] if u < 0.75 else kr[0]))
            else:
                c.px(x, y, kr[3] if u < 0.25 else (kr[1] if u < 0.70 else kr[0]))
    # Side iron carrying ring handles
    c.rect(7, 15, 8, 17, kr[3])
    c.rect(23, 15, 24, 17, kr[2])

    # 3/4 Oval Top Rim of Fire Basket (cx=15.5, cy=12, rx=7.5, ry=2.2)
    c.ellipse(15.5, 12.0, 7.6, 2.4, ink[0])
    c.ellipse(15.5, 12.0, 6.6, 1.6, rd[1])

    # Glowing Perforated Air-Slots & Roaring Coals/Flames (drawn AFTER iron outlining!)
    # Two rows of glowing square air-slots across the iron drum
    for sy in (15, 16, 20, 21):
        for sx in (11, 14, 17, 20):
            if sy in (20, 21) and sx == 20:
                continue
            c.px(sx, sy, org[5] if sx in (14, 17) else org[3])

    # Heaped glowing embers & dancing fire tongues rising from top basket (y=4..12)
    for cx_e in range(10, 22):
        c.px(cx_e, 12, org[4] if cx_e % 2 == 0 else rd[3])
        c.px(cx_e, 11, org[3] if 12 <= cx_e <= 19 else rd[2])
    flames = [
        # Outer crimson-orange flame licking upward
        (11, 10, rd[3]), (12, 9, org[2]), (12, 10, org[3]),
        (13, 8, org[3]), (13, 9, org[4]), (13, 10, org[4]),
        (14, 6, org[3]), (14, 7, org[4]), (14, 8, org[5]), (14, 9, org[5]), (14, 10, org[5]),
        (15, 5, org[4]), (15, 6, org[4]), (15, 7, org[5]), (15, 8, org[5]), (15, 9, org[5]), (15, 10, org[5]),
        (16, 4, org[3]), (16, 6, org[4]), (16, 7, org[5]), (16, 8, org[5]), (16, 9, org[5]), (16, 10, org[4]),
        (17, 7, org[3]), (17, 8, org[4]), (17, 9, org[5]), (17, 10, org[4]),
        (18, 6, org[2]), (18, 8, org[3]), (18, 9, org[4]), (18, 10, org[3]),
        (19, 9, rd[3]), (19, 10, org[3]), (20, 10, rd[2]),
        # Floating sparks
        (13, 4, org[4]), (18, 4, org[3]),
    ]
    for fx, fy, fcol in flames:
        c.px(fx, fy, fcol)
    return c


def make_vil_crt() -> Canvas:
    """gm-w04-vil-crt (3x2 = 48x32): Two-wheeled gothic peddler cart with elixirs, candles & silver charms."""
    c = Canvas(3, 2)
    draw_ground_shadow(c, 26.0, 28.0, 18.5, 3.2)

    ink = R["ink"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    tl = R["teal"]
    rd = R["red"]
    gl = R["glass"]
    cr = R["cream"]
    org = R["orange"]

    # Far-side depth wheel peeking behind cart bed (cx=25, cy=22, r=5)
    for y in range(17, 28):
        for x in range(20, 31):
            d = math.hypot(x - 25, y - 22)
            if 4.0 <= d <= 5.2:
                c.px(x, y, kr[0])

    # Push handles on left (x=3..13, y=16..20) + front wooden prop stand leg (x=14, y=22..28)
    c.line(4, 17, 13, 19, wd[4])
    c.line(4, 18, 13, 20, ink[0])
    c.line(6, 15, 13, 17, wd[3])  # far handle
    c.px(3, 17, ch[6])
    c.vline(14, 22, 28, wd[3])
    c.vline(15, 22, 28, ink[0])

    # 3/4 Planked Dark-Wood Cart Tray & Side Rails (x=12..40, y=13..23)
    c.polygon([(14, 13), (39, 13), (41, 17), (41, 22), (12, 22), (12, 17)], ink[0])
    c.rect(14, 14, 39, 17, dw[2])  # 3/4 tray floor interior
    c.rect(13, 18, 40, 21, wd[2])  # front planked side elevation
    c.hline(13, 40, 17, wd[4])     # front rail top highlight
    for sx in (19, 26, 33):
        c.vline(sx, 18, 21, dw[1])

    # Stepped Elixir & Curio Display Rack on Cart Bed (x=15..38, y=8..17):
    c.rect(16, 11, 36, 15, dw[1])
    c.hline(16, 36, 11, wd[4])
    # Row of glowing glass elixir bottles (teal, ruby, moonlight-blue, amber)
    bottles = [
        (17, 7, tl[4], tl[5]),
        (20, 8, rd[3], rd[5]),
        (23, 7, gl[4], gl[6]),
        (26, 8, org[3], org[5]),
        (29, 7, tl[3], tl[5]),
    ]
    for bx, by, bcol, hicol in bottles:
        c.rect(bx, by + 1, bx + 2, 11, ink[0])
        c.rect(bx, by + 2, bx + 1, 11, bcol)
        c.px(bx, by + 2, hicol)
        c.px(bx, by, ch[6])  # cork stopper

    # Lit tallow candles on right of rack (x=33..36)
    c.vline(33, 8, 12, cr[5])
    c.px(33, 7, org[5])
    c.vline(35, 9, 12, cr[4])
    c.px(35, 8, org[5])

    # Front row items in tray: velvet cloth + silver charms dangling over front rail!
    c.rect(16, 15, 24, 17, R["maple"][2])
    for cx_s in (18, 21, 24):
        c.px(cx_s, 18, stl[6])  # hanging silver crescent/cross charms
        c.px(cx_s, 19, stl[5])

    # Arched Wrought-Iron Lantern Pole on right front corner (x=39..44, y=5..17) + Warm Lantern!
    c.vline(39, 6, 17, kr[3])
    c.hline(40, 43, 5, kr[4])
    c.px(43, 6, kr[3])
    draw_hanging_lantern(c, 43, 7)

    # Foreground Spoked Wooden Cart Wheel (cx=28, cy=23, r=6)
    for ang_d in range(0, 360, 45):
        ar = math.radians(ang_d)
        c.line(28, 23, int(round(28 + 4.8 * math.cos(ar))), int(round(23 + 4.8 * math.sin(ar))), wd[4])
    for y in range(16, 30):
        for x in range(21, 35):
            d = math.hypot(x - 28, y - 23)
            if 5.2 <= d <= 6.3:
                c.px(x, y, stl[4] if (x - 28 + y - 23 < -2) else ink[0])
            elif 4.3 <= d < 5.2:
                c.px(x, y, wd[3] if (x - 28 < 2) else dw[1])
    c.rect(27, 22, 29, 24, ink[0])
    c.px(28, 23, ch[6])
    return c


def make_vil_new() -> Canvas:
    """gm-w04-vil-new (3x3 = 48x48): Steep-eaved dark-green Victorian newspaper & book street kiosk."""
    c = Canvas(3, 3)
    draw_ground_shadow(c, 24.0, 43.5, 19.0, 3.4)

    ink = R["ink"]
    mid = R["midori"]
    fol = R["foliage"]
    kw = R["kawara"]
    ch = R["cha"]
    kn = R["kinari"]
    mp = R["maple"]
    nav = R["navy"]
    wd = R["wood"]
    org = R["orange"]

    # 1) Dark Bottle-Green Painted Victorian Kiosk Body (x=9..38, y=16..43)
    # Stone threshold plinth (y=41..43)
    c.rect(8, 41, 39, 43, ink[0])
    c.hline(9, 38, 41, R["stone"][4])
    c.hline(9, 38, 42, R["stone"][2])

    # Lower paneled bottle-green wainscoting (x=9..38, y=31..40)
    c.rect(9, 31, 38, 40, ink[0])
    c.rect(10, 32, 37, 39, mid[1])
    # Three recessed Victorian molding panels + broadsheet Headline Poster Boards!
    for px0, px1, has_poster in [(11, 17, True), (19, 28, True), (30, 36, True)]:
        c.rect(px0, 33, px1, 39, ink[0])
        if has_poster:
            c.rect(px0 + 1, 34, px1 - 1, 38, kn[4])
            c.hline(px0 + 1, px1 - 1, 34, mp[2])  # red/burgundy gazette masthead!
            c.hline(px0 + 1, px1 - 1, 36, ink[0])
            c.hline(px0 + 1, px1 - 1, 38, kn[2])

    # Upper Kiosk Pillars & Warmly Lit Interior Book/News Window (x=9..38, y=16..28)
    c.rect(9, 16, 38, 28, ink[0])
    # Left & right green corner pilasters (x=10..13 and x=34..37)
    for y in range(17, 29):
        c.px(10, y, mid[3])
        c.px(11, y, mid[2])
        c.px(12, y, mid[1])
        c.px(35, y, mid[2])
        c.px(36, y, mid[1])
        c.px(37, y, fol[0])
    # Warmly illuminated kiosk interior window (x=14..33, y=17..28) with bookshelves!
    c.rect(14, 17, 33, 28, ch[3])
    c.rect(15, 18, 32, 27, ch[5])
    # Interior warm lamp glow & rows of colorful gothic book spines on back shelves
    c.rect(21, 18, 26, 22, org[4])
    c.px(23, 19, org[5])
    c.px(24, 19, org[5])
    c.hline(15, 32, 23, wd[1])  # book shelf plank
    for bx, bcol in [(16, mp[2]), (17, nav[2]), (18, mid[2]), (20, mp[3]), (27, nav[3]), (29, mp[1]), (30, ch[6]), (31, mid[1])]:
        c.vline(bx, 20, 22, bcol)
        c.vline(bx, 25, 27, bcol)
    # Hanging newspaper sheaves clipped along window sides
    c.rect(14, 19, 16, 25, kn[4])
    c.hline(14, 16, 21, kr := R["kuro"][2])
    c.rect(31, 19, 33, 25, kn[3])
    c.hline(31, 33, 21, kr)

    # Projecting 3/4 Wooden Counter Sill (x=8..39, y=28..31) with Stacked Books & Newspapers!
    c.rect(8, 28, 39, 31, ink[0])
    c.hline(9, 38, 29, wd[4])
    c.hline(9, 38, 30, wd[3])
    # Stacked folded newspapers (left/mid) & crimson-bound gothic tomes (right) on counter!
    c.rect(14, 27, 19, 29, kn[5])
    c.hline(14, 19, 28, kn[2])
    c.rect(22, 27, 26, 29, kn[4])
    c.rect(29, 26, 33, 29, mp[3])  # leather tome stack
    c.hline(30, 32, 27, ch[7])     # gilded page edges!

    # 2) Steep-Eaved 3/4 Pavilion Roof (x=5..42, y=3..16) with Patinated Copper Finial
    for y in range(6, 16):
        t = (y - 6) / 9.0
        hw = int(round(4 + 14 * (t ** 0.85)))
        x0, x1 = 24 - hw, 23 + hw
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            rib = (x in (24 - int(hw * 0.45), 23 + int(hw * 0.45)))
            if rib:
                col = fol[4] if u < 0.5 else fol[2]  # verdigris copper roof ribs!
            elif (y % 3 == 0):
                col = kw[1]
            elif u < 0.35:
                col = kw[5]
            elif u < 0.70:
                col = kw[3]
            else:
                col = kw[2]
            c.px(x, y, col)
    # Scalloped dark-green Victorian eave trim (y=16..17)
    for x in range(6, 42):
        c.px(x, 16, fol[4] if x % 3 != 0 else mid[2])
        if x % 3 == 1:
            c.px(x, 17, ink[0])

    # Patinated Copper Spire Finial at Roof Apex (x=23..24, y=2..5)
    c.vline(23, 2, 5, fol[5])
    c.vline(24, 3, 5, ink[0])
    c.hline(22, 25, 5, ch[6])

    # Warm Brass Kiosk Wall-Lamp on Left Pillar (x=7, y=20..24) drawn AFTER outlining!
    c.px(8, 20, ch[5])
    draw_hanging_lantern(c, 7, 20)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w04-vil-fnt", 4, 4, "Class A", make_vil_fnt),
    ("gm-w04-vil-stl", 4, 3, "Class A", make_vil_stl),
    ("gm-w04-vil-brd", 3, 3, "Class A", make_vil_brd),
    ("gm-w04-vil-bnc", 3, 2, "Class B", make_vil_bnc),
    ("gm-w04-vil-sgn", 2, 3, "Class A", make_vil_sgn),
    ("gm-w04-vil-clk", 2, 4, "Class A", make_vil_clk),
    ("gm-w04-vil-brl", 3, 2, "Class B", make_vil_brl),
    ("gm-w04-vil-brz", 2, 2, "Class B", make_vil_brz),
    ("gm-w04-vil-crt", 3, 2, "Class B", make_vil_crt),
    ("gm-w04-vil-new", 3, 3, "Class A", make_vil_new),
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
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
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

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM04 Cursed Forest & Carriage - Batch gm04_b04 Foggy Village Fountain, Stall, Bounty Board, Clock, Brazier & Kiosk (4x QA)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 31, 44, 255),
            outline=(58, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 56, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(38, 44, 58, 255),
            outline=(90, 100, 124, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(236, 240, 248, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 168, 190, 255))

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
