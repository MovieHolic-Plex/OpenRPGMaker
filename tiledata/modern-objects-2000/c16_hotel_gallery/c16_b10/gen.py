#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c16_b10
도심 럭셔리 쇼품·샹들리에·연회 기물 10종
1-Pass Blank-Slate Pixel Art Generator (fable-city.json locked, Form-Class A/B/C 3/4 orthographic)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, cols in data["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in cols]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            if (r, g, b) == (0, 0, 0):
                raise ValueError("Pure black found in palette!")
            allowed.add((r, g, b))
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        only_empty: bool = False,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    if not only_empty or self.get(x, y)[3] == 0:
                        self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c16-marble-pillar (2x3 = 32x48, Form-Class A)
# Grand hotel ballroom cream fluted marble architectural column with gilded
# brass capital and stepped plinth base
# ---------------------------------------------------------------------------
def gen_marble_pillar() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    st = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][1]
    sh2 = R["pavement"][0]

    # Ground shadow (bottom-right offset, opaque)
    c.rect(6, 45, 28, 46, sh)
    c.rect(26, 41, 28, 45, sh)
    c.hline(7, 27, 47, sh2)

    # --- Stepped 3/4 Plinth Base (y=35..45) ---
    # Lower square marble plinth matching abacus width: x=4..26, 3/4 top ledge y=39..41, front face y=42..45
    c.rect(4, 39, 26, 45, st[1])  # outer dark stone border
    # 3/4 top ledge of lower plinth
    c.rect(5, 40, 25, 41, cr[5])
    c.hline(5, 20, 40, cr[6])
    c.hline(21, 25, 41, cr[4])
    # Front lip & vertical riser of lower plinth
    c.hline(5, 23, 42, cr[6])
    c.hline(24, 25, 42, cr[4])
    for y in range(43, 45):
        c.hline(5, 11, y, cr[4])
        c.hline(12, 19, y, cr[3])
        c.hline(20, 25, y, cr[2])
    # Subtle marble vein on plinth front
    c.set(9, 43, cr[5])
    c.set(10, 44, cr[2])
    c.set(18, 43, cr[2])

    # Upper plinth block + gilded brass torus ring (y=35..40)
    # Upper marble step x=7..23, y=37..40
    c.hline(7, 23, 37, st[2])
    c.hline(8, 22, 38, cr[5])
    c.hline(8, 17, 38, cr[6])
    c.hline(8, 22, 39, cr[3])
    c.vline(7, 38, 40, st[1])
    c.vline(23, 38, 40, st[1])
    c.hline(8, 22, 40, st[2])

    # Molded gilded brass torus collar at shaft foot (y=35..37, curved cylindrical wrap)
    c.hline(8, 22, 35, yl[1])
    c.hline(7, 23, 36, yl[2])
    c.hline(9, 14, 36, yl[5])
    c.hline(15, 19, 36, yl[4])
    c.hline(20, 22, 36, yl[2])
    c.set(7, 36, yl[1])
    c.set(23, 36, yl[0])
    c.hline(8, 22, 37, yl[1])
    c.hline(10, 17, 37, yl[3])

    # --- Cylindrical Fluted Cream-Marble Column Shaft (y=12..34, x=8..22) ---
    # 15px wide cylinder (x=8..22) with 5 distinct vertical flutes and cylindrical falloff
    flute_cols = [
        st[1],   # x=8  left outer outline
        cr[4],   # x=9  left highlight rim
        cr[5],   # x=10 flute 1 lit
        cr[3],   # x=11 flute 1 groove
        cr[6],   # x=12 ridge bright
        cr[5],   # x=13 flute 2 lit
        cr[3],   # x=14 flute 2 groove
        cr[6],   # x=15 center-left ridge peak
        cr[4],   # x=16 flute 3 mid
        cr[2],   # x=17 flute 3 groove
        cr[4],   # x=18 right-mid ridge
        cr[3],   # x=19 flute 4 shaded
        cr[1],   # x=20 flute 4 groove
        cr[2],   # x=21 right cylinder turn
        st[1],   # x=22 right outer outline
    ]
    for y in range(12, 35):
        for i, col in enumerate(flute_cols):
            c.set(8 + i, y, col)

    # Rounded flute arches at top (y=13) and bottom (y=34) of flutes + collar shadow (y=12)
    for fx in (10, 13, 16, 19):
        c.set(fx, 13, cr[2])
        c.set(fx + 1, 13, cr[1])
        c.set(fx, 34, cr[4])
    # Capital shadow cast onto upper shaft
    c.hline(9, 21, 12, cr[1])
    c.hline(18, 21, 12, st[2])

    # Subtle natural diagonal marble veining across shaft
    veins = [
        (10, 18, cr[4]), (11, 19, cr[2]), (12, 20, cr[4]), (13, 21, cr[3]),
        (15, 25, cr[4]), (16, 26, cr[2]), (17, 27, cr[1]), (18, 28, cr[2]),
        (11, 29, cr[4]), (12, 30, cr[4]),
    ]
    for vx, vy, vc in veins:
        c.set(vx, vy, vc)

    # --- Gilded Brass Corinthian/Ionic Scroll Capital (y=8..11) ---
    # Necking astragal ring (y=11)
    c.hline(7, 23, 11, yl[1])
    c.hline(9, 15, 11, yl[4])
    c.hline(16, 20, 11, yl[3])
    c.set(23, 11, yl[0])

    # Acanthus leaves & corner volute scrolls (y=8..10, x=5..25)
    c.rect(6, 8, 24, 10, yl[2])
    c.vline(5, 8, 10, yl[1])
    c.vline(25, 8, 10, yl[0])
    # Left bright scroll volute
    c.set(6, 8, yl[5])
    c.set(7, 8, yl[5])
    c.set(6, 9, yl[4])
    c.set(7, 9, yl[1])  # scroll eye
    c.set(8, 9, yl[5])
    c.set(6, 10, yl[3])
    c.set(7, 10, yl[4])
    # Right shaded scroll volute
    c.set(23, 8, yl[4])
    c.set(24, 8, yl[3])
    c.set(22, 9, yl[4])
    c.set(23, 9, yl[0])  # scroll eye
    c.set(24, 9, yl[2])
    c.set(23, 10, yl[2])
    c.set(24, 10, yl[1])
    # Center carved acanthus leaf relief
    for lx in (10, 13, 16, 19):
        c.set(lx, 8, yl[5])
        c.set(lx + 1, 8, yl[3])
        c.set(lx, 9, yl[4])
        c.set(lx + 1, 9, og[3])
        c.set(lx, 10, yl[3])
        c.set(lx + 1, 10, yl[1])

    # --- Class A 3/4 Square Abacus Top Slab (y=1..7, 6px deep flat 3/4 top face!) ---
    # x=4..26, y=1..7 (parallel straight vertical sides, crisp 6px top plane + 1px front lip)
    c.box(4, 1, 26, 7, st[1], cr[5])
    # Top surface shading (NW lit)
    c.rect(5, 2, 25, 5, cr[5])
    c.rect(5, 2, 18, 3, cr[6])
    c.hline(6, 23, 2, cr[6])
    # Inset gilded brass inlay border on top face
    c.box(7, 3, 23, 5, yl[3], cr[5])
    c.hline(8, 18, 4, cr[6])
    c.set(7, 3, yl[5])
    c.hline(8, 16, 3, yl[4])
    # Front 1px bright marble lip at y=6 + dark brass/stone under-edge at y=7
    c.hline(5, 22, 6, cr[6])
    c.hline(23, 25, 6, cr[4])
    c.hline(5, 25, 7, yl[1])
    c.hline(7, 17, 7, yl[3])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c16-crystal-lamp-fl (2x3 = 32x48, Form-Class C)
# Tall ornate standing brass-and-crystal candelabra floor lamp radiating
# warm golden chandelier shimmer
# ---------------------------------------------------------------------------
def gen_crystal_lamp_fl() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    st = R["stone"]
    sh = R["asphalt"][1]

    # Ground shadow under weighted round base
    c.ellipse_fill(17.0, 44.5, 8.0, 2.5, sh)

    # --- Weighted 3/4 Elliptical Brass & Cream-Marble Pedestal Base (y=39..45) ---
    c.ellipse_fill(15.5, 43.0, 7.5, 2.6, yl[0])
    c.ellipse_fill(15.5, 42.3, 7.2, 2.3, yl[2])
    c.ellipse_fill(15.2, 41.8, 6.4, 1.9, yl[4])
    c.ellipse_fill(14.8, 41.5, 5.0, 1.4, cr[5])  # cream marble inlay disc
    c.ellipse_fill(15.5, 40.8, 3.2, 1.1, yl[3])
    c.hline(12, 16, 40, yl[5])

    # --- Slender Turned Brass Central Column (y=19..40, x=14..17) ---
    for y in range(19, 40):
        c.set(14, y, yl[1])
        c.set(15, y, yl[5])
        c.set(16, y, yl[3])
        c.set(17, y, yl[0])
    # Ornamental brass knop nodes along stem
    for ky in (23, 29, 35):
        c.hline(13, 18, ky, yl[2])
        c.set(13, ky, yl[1])
        c.set(14, ky, yl[5])
        c.set(15, ky, cr[6])
        c.set(16, ky, yl[4])
        c.set(17, ky, yl[2])
        c.set(18, ky, yl[0])
        c.hline(14, 17, ky + 1, yl[1])
    # Hanging central crystal basket & finial drop below hub (y=19..24)
    c.hline(13, 18, 19, yl[4])
    c.set(14, 20, gl[6])
    c.set(17, 20, cw[5])
    c.set(13, 21, wh[6])
    c.set(18, 21, gl[5])
    c.set(11, 22, cw[5])
    c.set(20, 22, cw[4])

    # --- Chandelier Main Hub & 3/4 Elliptical Scroll Arms (y=4..22) ---
    # Top finial crown (y=1..5)
    c.set(15, 1, yl[4])
    c.set(16, 1, yl[2])
    c.hline(14, 17, 2, yl[4])
    c.set(15, 2, cr[6])
    c.hline(15, 16, 3, cw[5])
    c.hline(14, 17, 4, gl[6])
    c.hline(15, 16, 5, yl[3])

    # Upper Crown Ring of 4 Petite Candle Lights (3/4 ellipse around y=7..10)
    upper_arms = [9, 13, 18, 22]
    # Connecting brass crown ring
    c.hline(10, 21, 9, yl[3])
    c.hline(11, 19, 8, yl[2])
    for idx, ax in enumerate(upper_arms):
        ay = 7 if idx in (1, 2) else 8
        # Flame glow
        c.set(ax, ay - 3, og[4])
        c.set(ax, ay - 2, yl[5])
        c.set(ax, ay - 1, cr[6])
        # Wax sleeve
        c.set(ax, ay, wh[6])
        c.set(ax, ay + 1, cr[4])
        # Brass bobeche saucer
        c.hline(ax - 1, ax + 1, ay + 2, yl[4] if ax < 17 else yl[3])
        c.set(ax, ay + 3, yl[2])

    # Central Brass Spine inside Chandelier Cage (y=6..19)
    for y in range(6, 19):
        c.set(15, y, yl[5])
        c.set(16, y, yl[3])

    # Sweeping Brass Scroll Arms to Lower Grand Ring (6 candle arms in 3/4 depth!)
    # Rear arms (slightly higher, softer brass): x=6, x=25 -> candle tips at y=10
    # Front-side arms: x=3, x=28 -> bobeches at y=15
    # Front-center arms (lowest in 3/4 ellipse): x=10, x=21 -> bobeches at y=17
    # Draw curved brass scroll branches from center hub (15..16, 16..18)
    arm_paths = [
        # Left wide scroll arm
        [(14, 16), (12, 17), (9, 18), (6, 17), (4, 16), (3, 15)],
        # Right wide scroll arm
        [(17, 16), (19, 17), (22, 18), (25, 17), (27, 16), (28, 15)],
        # Left rear arm
        [(14, 13), (11, 13), (8, 13), (6, 12)],
        # Right rear arm
        [(17, 13), (20, 13), (23, 13), (25, 12)],
        # Front-left arm
        [(14, 17), (12, 18), (10, 17)],
        # Front-right arm
        [(17, 17), (19, 18), (21, 17)],
    ]
    for path in arm_paths:
        for px_x, px_y in path:
            c.set(px_x, px_y, yl[4] if px_x < 17 else yl[3])
            c.set(px_x, px_y + 1, yl[1])

    # Faceted Crystal Garland Swags & Teardrop Prisms (draping between crown & arms!)
    crystal_swags = [
        # Upper canopy crystal strands from y=5 to y=11
        (13, 6, cw[5]), (12, 7, gl[6]), (11, 8, wh[6]),
        (18, 6, cw[4]), (19, 7, gl[5]), (20, 8, cw[5]),
        # Mid draped crystal bead chains
        (5, 16, cw[5]), (7, 18, wh[6]), (8, 19, gl[6]), (9, 19, cw[4]),
        (26, 16, cw[4]), (24, 18, gl[6]), (23, 19, cw[5]), (22, 19, gl[5]),
        (11, 19, wh[6]), (12, 20, gl[6]), (13, 20, cw[4]),
        (20, 19, cw[5]), (19, 20, gl[5]), (18, 20, cw[4]),
    ]
    for cx, cy, cc in crystal_swags:
        c.set(cx, cy, cc)

    # Hanging Crystal Teardrop Pendants below each arm bobeche
    pendant_xs = [(3, 17), (6, 19), (10, 19), (13, 21), (18, 21), (21, 19), (25, 19), (28, 17)]
    for px_x, py in pendant_xs:
        c.set(px_x, py, cw[5])
        c.set(px_x, py + 1, wh[6] if px_x < 18 else gl[6])
        c.set(px_x, py + 2, gl[5])

    # Draw the 6 Main Tier Candles (back first, then front so front overlaps cleanly)
    candles = [
        (6, 12, False),   # rear-left
        (25, 12, False),  # rear-right
        (3, 15, True),    # mid-left
        (28, 15, True),   # mid-right
        (10, 17, True),   # front-left
        (21, 17, True),   # front-right
    ]
    for cx, by, is_front in candles:
        # Bobeche cup
        c.hline(cx - 1, cx + 1, by, yl[5] if is_front else yl[3])
        c.hline(cx - 1, cx + 1, by + 1, yl[2] if is_front else yl[1])
        # Ivory candle sleeve (2px tall)
        c.set(cx, by - 1, cr[5] if is_front else cr[4])
        c.set(cx, by - 2, wh[6] if is_front else cr[5])
        # Glowing flame + warm halo shimmer pixel
        c.set(cx, by - 3, cr[6])
        c.set(cx, by - 4, yl[5])
        if is_front:
            c.set(cx, by - 5, og[4])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c16-banquet-easel (2x3 = 32x48, Form-Class C)
# Polished-brass tripod hotel banquet easel holding a crisp dark-navy framed
# event welcome directory board
# ---------------------------------------------------------------------------
def gen_banquet_easel() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    yl = R["yellow"]
    nv = R["navy"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    sh = R["asphalt"][1]

    # Tripod ground shadows (connecting rear leg at y=40 and front legs at y=45)
    c.hline(8, 12, 45, sh)
    c.hline(7, 11, 46, sh)
    c.hline(21, 26, 45, sh)
    c.hline(22, 27, 46, sh)
    c.hline(16, 20, 41, sh)
    c.hline(12, 21, 44, sh)

    # --- Rear 3rd Tripod Support Leg (offset higher & darker for 3/4 depth! y=30..40) ---
    for i, y in enumerate(range(30, 41)):
        rx = 16 + (i // 4)
        c.set(rx, y, yl[0])
        c.set(rx + 1, y, yl[2])
        c.set(rx + 2, y, yl[0])
    # Brass chain linking rear leg to front crossbar
    c.hline(13, 17, 36, yl[2])
    c.set(15, 37, yl[3])

    # --- Front Two Splayed Polished-Brass Tripod Legs (y=30..45) ---
    for i, y in enumerate(range(30, 46)):
        # Left front leg slopes gently from x=10 -> x=7
        lx = 10 - (i * 3) // 15
        c.set(lx - 1, y, yl[1])
        c.set(lx, y, yl[5])
        c.set(lx + 1, y, yl[3])
        # Right front leg slopes gently from x=21 -> x=24
        rx = 21 + (i * 3) // 15
        c.set(rx - 1, y, yl[1])
        c.set(rx, y, yl[4])
        c.set(rx + 1, y, yl[0])
    # Rubber/brass ball feet on front legs
    c.hline(6, 8, 45, yl[3])
    c.hline(23, 25, 45, yl[2])

    # --- Ornate Top Brass Finial Crest above Board (y=1..5) ---
    c.hline(15, 16, 1, yl[5])
    c.hline(14, 17, 2, yl[4])
    c.set(15, 2, cr[6])
    c.hline(13, 18, 3, yl[3])
    c.hline(15, 16, 3, yl[5])
    c.hline(12, 19, 4, yl[2])
    c.set(12, 4, yl[4])
    c.set(19, 4, yl[3])

    # --- Framed Dark-Navy Event Welcome Directory Board (y=5..29, x=5..26) ---
    # 3/4 Top thickness edge of the brass frame (y=5, 1px bright top bevel + right 1px depth)
    c.hline(6, 25, 5, yl[5])
    c.set(5, 5, yl[3])
    c.vline(26, 6, 28, yl[0])  # subtle right outer frame thickness

    # Main brass outer frame (x=5..25, y=6..28)
    c.rect(5, 6, 25, 28, yl[3])
    c.hline(5, 24, 6, yl[5])
    c.vline(5, 6, 28, yl[4])
    c.vline(25, 6, 28, yl[1])
    c.hline(5, 25, 28, yl[1])

    # Inner beaded fillet (x=7..23, y=8..26) + deep dark-navy velvet/matte board
    c.box(6, 7, 24, 27, yl[1], nv[1])
    c.rect(7, 8, 23, 26, nv[0])
    # Subtle diagonal sheen on navy board
    for d in range(8):
        c.set(8 + d, 9 + d, nv[1])
        c.set(9 + d, 9 + d, nv[1])

    # Gold Hotel Crest Emblem at top of board (y=9..11)
    c.hline(14, 16, 9, yl[5])
    c.hline(13, 17, 10, yl[4])
    c.set(15, 10, cr[6])
    c.hline(9, 21, 12, yl[3])  # gold divider rule

    # Crisp Directory Header Typography ("GALA" / Welcome Header block y=14..16)
    for tx in (9, 12, 15, 18, 21):
        c.set(tx, 14, cr[6])
        c.set(tx + 1, 14, yl[4])
        c.set(tx, 15, yl[5])

    # Clean Banquet Event Schedule Rows (y=18..24)
    for ry, w_len in ((18, 10), (20, 8), (22, 11), (24, 7)):
        c.set(9, ry, yl[4])  # gold diamond bullet
        c.hline(11, 11 + w_len, ry, wh[5])
        c.set(11, ry, wh[6])

    # Tiny ivory rose corsage accent on top-left corner of frame (x=5..8, y=5..8)
    c.set(6, 6, wh[6])
    c.set(7, 6, cr[5])
    c.set(5, 7, R["foliage"][4])
    c.set(7, 7, R["pink"][4])

    # --- Brass Horizontal Support Ledge Bar, Center Mast & Scroll Hooks (y=28..34, x=3..27) ---
    c.hline(3, 27, 29, yl[4])
    c.hline(4, 18, 29, yl[5])
    c.hline(3, 27, 30, yl[1])
    # Central vertical mast extension & height-lock thumbscrew under tray
    for my in range(31, 35):
        c.set(15, my, yl[4])
        c.set(16, my, yl[1])
    c.set(14, 33, yl[5])
    # Decorative scroll hooks holding the board
    for hx in (8, 22):
        c.set(hx, 28, yl[5])
        c.set(hx + 1, 28, yl[3])
        c.set(hx, 30, yl[4])
        c.set(hx, 31, yl[2])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c16-champagne-bucket (1x2 = 16x32, Form-Class C)
# Tall gleaming silver-plated pedestal wine and champagne ice bucket chilling
# a foil-necked champagne bottle
# ---------------------------------------------------------------------------
def gen_champagne_bucket() -> Image.Image:
    c = Canvas(1, 2)  # 16x32
    sl = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    yl = R["yellow"]
    fo = R["foliage"]
    sh = R["asphalt"][1]

    # Ground shadow under weighted silver disc foot
    c.ellipse_fill(8.8, 29.0, 5.2, 1.8, sh)

    # --- Weighted 3/4 Elliptical Silver Pedestal Foot (y=26..30, 4px tall ellipse) ---
    c.ellipse_fill(7.5, 28.2, 4.8, 1.9, sl[0])
    c.ellipse_fill(7.5, 27.8, 4.4, 1.6, sl[3])
    c.ellipse_fill(7.2, 27.5, 3.6, 1.2, sl[5])
    c.hline(5, 8, 27, cw[5])

    # --- Slender Turned Silver Stem (y=19..26, x=6..9) ---
    for y in range(19, 27):
        c.set(6, y, sl[1])
        c.set(7, y, cw[5])
        c.set(8, y, sl[4])
        c.set(9, y, sl[0])
    # Stem knop collar at y=22
    c.hline(5, 10, 22, sl[2])
    c.set(6, 22, cw[5])
    c.set(7, 22, wh[6])
    c.set(8, 22, sl[4])

    # --- Tapered Silver Urn Ice Bucket Body (y=10..19) ---
    for y in range(11, 20):
        t = (y - 11) / 8.0
        half_w = int(round(5.5 - 2.3 * t))
        x0 = 7 - half_w
        x1 = 8 + half_w
        for x in range(x0, x1 + 1):
            if x == x0:
                col = sl[1]
            elif x == x1:
                col = sl[0]
            elif x in (x0 + 1, x0 + 2):
                col = cw[5] if x == x0 + 2 else sl[5]
            elif x == x0 + 3:
                col = wh[6] if y < 16 else cw[4]
            elif x <= 8:
                col = sl[4]
            elif x <= 10:
                col = sl[3]
            else:
                col = sl[2]
            c.set(x, y, col)

    # Horizontal engraved silver band on bucket waist (y=15)
    c.hline(4, 11, 15, sl[2])
    c.set(5, 15, cw[4])
    c.set(6, 15, cw[5])

    # Silver lion-ring side handles (x=1..2 and x=13..14, y=12..15)
    c.set(1, 12, sl[4])
    c.set(1, 13, cw[5])
    c.set(1, 14, sl[2])
    c.set(2, 14, sl[1])
    c.set(14, 12, sl[3])
    c.set(14, 13, sl[4])
    c.set(14, 14, sl[1])
    c.set(13, 14, sl[0])

    # --- 3/4 Elliptical Bucket Rim & Crushed Ice Bath (y=7..11, 5px tall ellipse!) ---
    c.ellipse_fill(7.5, 9.2, 5.8, 2.2, sl[1])
    c.ellipse_fill(7.5, 9.0, 5.2, 1.8, cw[5])
    # Crushed sparkling ice cubes inside rim
    c.ellipse_fill(7.5, 9.0, 4.3, 1.3, gl[5])
    for ix, iy, ic in [
        (4, 9, wh[6]), (5, 8, gl[6]), (6, 9, cw[5]), (7, 10, wh[6]),
        (9, 9, gl[6]), (10, 8, wh[6]), (11, 9, gl[4]), (8, 10, gl[6]),
    ]:
        c.set(ix, iy, ic)
    # Crisp bright front lip of elliptical silver rim
    c.hline(4, 9, 11, wh[6])
    c.hline(10, 11, 11, sl[4])

    # --- Angled Foil-Necked Champagne Bottle Chilling in Ice (y=1..9) ---
    # Bottle leans slightly right (x=7..12) emerging from ice
    # Dark emerald glass shoulder (y=6..9)
    c.rect(6, 7, 10, 9, fo[1])
    c.set(6, 7, fo[3])
    c.set(7, 7, fo[4])
    c.set(7, 8, fo[3])
    c.set(6, 8, fo[2])
    c.set(10, 8, fo[0])
    c.set(8, 9, cr_label := R["cream"][5])  # tiny peek of cream vintage neck band
    c.set(9, 9, yl[4])

    # Gold foil wrapped neck & muselet wire hood (y=1..6)
    c.hline(7, 10, 6, yl[3])
    c.set(7, 6, yl[5])
    c.hline(8, 10, 5, yl[4])
    c.set(8, 5, R["cream"][6])
    c.hline(8, 10, 4, yl[3])
    c.set(8, 4, yl[5])
    c.hline(9, 11, 3, yl[4])
    c.set(9, 3, yl[5])
    # Cork hood crown (y=1..2)
    c.hline(9, 11, 2, yl[5])
    c.set(11, 2, yl[2])
    c.hline(9, 10, 1, R["cream"][6])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c16-fireplace-marble (3x3 = 48x48, Form-Class A)
# Carved ivory-marble luxury hotel lounge hearth fireplace glowing with warm
# golden embers beneath a gilded mantel mirror
# ---------------------------------------------------------------------------
def gen_fireplace_marble() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    cw = R["coolwhite"]
    dw = R["darkwood"]
    br = R["brick"]
    ink = R["ink"]
    sh = R["asphalt"][1]

    # Ground shadow (bottom-right)
    c.rect(3, 46, 46, 47, sh)
    c.vline(46, 22, 46, sh)
    c.vline(45, 23, 46, sh)

    # --- Upper Ornate Gilded Mantel Mirror (y=1..18, x=9..38) ---
    # Carved Baroque gold crest at top center (y=1..3)
    c.hline(21, 26, 1, yl[4])
    c.hline(22, 25, 1, yl[5])
    c.hline(18, 29, 2, yl[3])
    c.hline(20, 27, 2, yl[5])
    c.set(23, 2, cr[6])

    # Arched / shouldered gilded brass mirror frame (x=9..38, y=3..18)
    c.rect(10, 3, 37, 18, yl[2])
    c.rect(9, 5, 38, 18, yl[2])
    # Outer dark bronze contour
    c.hline(11, 36, 3, yl[1])
    c.vline(9, 5, 18, yl[1])
    c.vline(38, 5, 18, yl[0])
    # Lit gold molding bevel
    c.hline(11, 35, 4, yl[5])
    c.vline(10, 5, 17, yl[5])
    c.vline(37, 5, 17, yl[3])
    # Inner dark recess fillet
    c.box(11, 5, 36, 17, yl[0], gl[2])

    # Mirror Glass Interior (x=12..35, y=6..16) with foyer reflections & diagonal highlights
    for y in range(6, 17):
        for x in range(12, 36):
            # Subtle vertical luxury lounge reflection gradient
            base = gl[2] if y < 10 else (gl[3] if y < 14 else gl[4])
            d1 = (x - 12) + (y - 6)
            if d1 in (7, 8, 9):
                col = cw[5] if d1 == 8 else gl[6]
            elif d1 in (12, 13):
                col = gl[5]
            elif d1 in (20, 21):
                col = gl[5]
            else:
                col = base
            c.set(x, y, col)
    # Warm golden chandelier bokeh reflected inside upper mirror glass
    for bx, by, bc in [
        (22, 8, yl[4]), (23, 7, cr[6]), (24, 8, yl[5]), (25, 8, og[4]),
        (20, 9, yl[4]), (26, 9, yl[4]), (23, 9, yl[5]),
    ]:
        c.set(bx, by, bc)

    # --- CLASS A Deep 3/4 Carved Ivory-Marble Mantel Shelf (y=18..24, 6px flat top!) ---
    # Straight parallel vertical sides x=3..44 (NO trapezoidal taper!)
    c.box(3, 18, 44, 24, st[1], cr[5])
    # 6px deep 3/4 horizontal top surface (y=18..23)
    c.rect(4, 19, 43, 22, cr[5])
    c.rect(4, 19, 34, 20, wh[6])
    c.hline(4, 42, 18, st[2])
    # Subtle veined marble detail on mantel top
    for vx, vy in [(9, 20), (10, 21), (28, 19), (29, 20), (30, 21), (38, 20)]:
        c.set(vx, vy, cr[4])
    # Small luxury mantel accessories resting on top plane:
    # Left & right petite brass candlesticks (x=7, x=40) + center antique brass clock (x=22..25)
    for cx_s in (7, 40):
        c.set(cx_s, 15, og[4])
        c.set(cx_s, 16, cr[6])
        c.set(cx_s, 17, wh[6])
        c.hline(cx_s - 1, cx_s + 1, 19, yl[4])
        c.set(cx_s, 18, yl[5])
        c.set(cx_s + 1, 20, cr[3])  # tiny contact shadow on shelf
    # Center gilded carriage clock on mantel top (x=22..25, y=16..20)
    c.rect(22, 16, 25, 20, yl[3])
    c.hline(22, 25, 16, yl[5])
    c.rect(23, 17, 24, 19, wh[6])
    c.set(23, 18, st[1])  # clock hands

    # Crisp 1px bright front bullnose edge of mantel at y=23 + 2px carved dentil eave shadow y=24..25
    c.hline(4, 39, 23, wh[6])
    c.hline(40, 43, 23, cr[5])
    c.hline(4, 43, 24, st[2])
    # Carved frieze & dentil molding under mantel overhang (x=5..42, y=25..27)
    c.vline(5, 25, 41, st[1])
    c.vline(42, 25, 41, st[1])
    c.hline(6, 41, 25, st[1])  # deep eave shadow under mantel!
    for x in range(6, 42):
        c.set(x, 26, cr[4] if x % 2 == 0 else st[2])  # carved dentils
    c.hline(6, 41, 27, cr[5])
    # Gold scroll medallion centered on frieze (x=21..26, y=26..27)
    c.hline(21, 26, 26, yl[4])
    c.hline(22, 25, 27, yl[3])
    c.set(23, 26, yl[5])

    # --- Carved Fluted Ivory-Marble Pilasters & Surround (y=28..41, x=5..42) ---
    # Left pilaster x=6..12, Right pilaster x=35..41 (straight parallel vertical sides!)
    for px0, is_left in ((6, True), (35, False)):
        for y in range(28, 42):
            c.set(px0, y, cr[6] if is_left else cr[4])
            c.set(px0 + 1, y, cr[5] if is_left else cr[3])
            c.set(px0 + 2, y, cr[3] if is_left else cr[2])  # flute 1
            c.set(px0 + 3, y, cr[5] if is_left else cr[4])
            c.set(px0 + 4, y, cr[3] if is_left else cr[2])  # flute 2
            c.set(px0 + 5, y, cr[5] if is_left else cr[3])
            c.set(px0 + 6, y, st[2])
        # Carved rosette capital block at y=28..30
        c.box(px0, 28, px0 + 6, 30, st[3], cr[5])
        c.set(px0 + 3, 29, yl[4])
        c.set(px0 + 2, 29, yl[5])

    # --- Recessed Firebox & Glowing Warm Golden Embers / Logs (x=13..34, y=28..41) ---
    # Brass trim arch/surround around firebox opening
    c.box(13, 28, 34, 41, yl[2], ink[0])
    c.hline(13, 33, 28, yl[4])
    c.vline(13, 28, 41, yl[3])
    # Soot-darkened firebrick back wall with warm radial firelight glow (x=14..33, y=29..40)
    for y in range(29, 41):
        for x in range(14, 34):
            dist = math.hypot((x - 23.5) / 1.3, y - 36.5)
            is_mortar = (y % 2 == 1) or ((x + (y // 2) * 2) % 4 == 0)
            if dist < 4.5:
                brick_col = br[1] if is_mortar else rd[1]
            elif dist < 7.2:
                brick_col = br[0] if is_mortar else br[2]
            else:
                brick_col = ink[0] if is_mortar else br[0]
            c.set(x, y, brick_col)

    # Charred oak logs & glowing ember bed (y=37..40, x=17..30)
    c.rect(17, 38, 30, 40, dw[1])
    c.hline(18, 29, 38, dw[2])
    c.hline(19, 27, 37, dw[2])
    c.set(17, 39, dw[3])  # cut log end ring left
    c.set(30, 39, dw[2])  # cut log end ring right
    # Glowing crimson-orange ember cracks along logs
    for ex, ey, ec in [
        (19, 39, rd[3]), (20, 39, og[4]), (21, 40, rd[4]), (22, 39, yl[5]),
        (23, 40, og[5]), (24, 39, cr[6]), (25, 40, og[4]), (26, 39, rd[4]),
        (27, 39, og[3]), (28, 40, rd[3]),
    ]:
        c.set(ex, ey, ec)

    # Dancing asymmetric warm golden flames (y=30..37)
    flame_pixels = [
        # Asymmetric licking tips (tall center-left peak + secondary right tongue)
        (22, 30, og[4]), (22, 31, og[5]), (23, 31, og[3]),
        (20, 32, rd[3]), (26, 32, rd[4]), (26, 33, og[4]),
        (19, 34, rd[3]), (20, 33, og[3]), (21, 32, og[4]), (24, 32, og[4]),
        (25, 33, og[3]), (27, 34, rd[3]),
        # Mid bright orange body
        (19, 35, og[3]), (20, 34, og[4]), (21, 33, og[5]), (23, 32, og[5]),
        (25, 34, og[4]), (26, 34, og[4]), (27, 35, og[3]),
        (18, 36, rd[4]), (19, 36, og[4]), (27, 36, og[4]), (28, 36, rd[3]),
        # Golden yellow inner flame tongues
        (20, 36, yl[4]), (21, 35, yl[5]), (22, 33, yl[5]), (22, 34, yl[5]), (23, 33, yl[5]),
        (24, 34, yl[5]), (25, 35, yl[5]), (26, 36, yl[4]),
        (20, 37, og[5]), (21, 36, yl[5]), (25, 36, yl[5]), (26, 37, og[5]),
        # White-hot cream core at base of flame
        (22, 35, cr[6]), (22, 36, wh[6]), (23, 35, cr[6]), (24, 36, cr[6]),
        (21, 37, yl[5]), (22, 37, cr[6]), (23, 36, wh[6]), (23, 37, wh[6]),
        (24, 37, cr[6]), (25, 37, yl[5]),
        # Tiny rising sparks
        (21, 29, og[3]), (27, 31, og[3]),
    ]
    for fx, fy, fc in flame_pixels:
        c.set(fx, fy, fc)

    # Brass fireplace andirons (fire dogs) flanking the logs (x=16, x=31, y=36..40)
    for ax in (16, 31):
        c.set(ax, 36, yl[5])
        c.set(ax, 37, yl[4])
        c.set(ax, 38, yl[3])
        c.hline(ax - 1, ax + 1, 39, yl[2])
        c.set(ax, 40, yl[1])

    # --- Projecting 3/4 Ivory-Marble Floor Hearth Slab (y=41..45, x=3..44) ---
    c.box(3, 41, 44, 45, st[1], cr[4])
    # 3px visible 3/4 hearth top surface (y=41..43) with warm firelight reflection in center!
    c.rect(4, 41, 43, 43, cr[5])
    c.hline(4, 43, 43, wh[6])  # crisp front lip of hearth slab
    # Warm golden firelight pool cast onto center of marble hearth top
    c.hline(17, 30, 41, og[4])
    c.hline(19, 28, 41, yl[5])
    c.hline(16, 31, 42, og[5])
    c.hline(20, 27, 42, cr[6])
    c.hline(18, 29, 43, cr[6])
    # Front stone edge of hearth slab (y=44)
    c.hline(4, 32, 44, cr[3])
    c.hline(33, 43, 44, cr[2])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c16-console-table-ht (3x2 = 48x32, Form-Class A)
# Slender marble-and-brass hallway console table decorated with twin
# blue-and-white ceramic table lamps and a reed diffuser
# ---------------------------------------------------------------------------
def gen_console_table_ht() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    wd = R["wood"]
    st = R["stone"]
    sh = R["asphalt"][1]

    # Floor shadow under table frame (bottom-right offset)
    c.rect(5, 29, 45, 30, sh)
    c.hline(6, 44, 28, sh)

    # --- Rear Brass Legs (offset higher & darker for 3/4 depth! y=19..27) ---
    for rx in (7, 23, 39):
        c.vline(rx, 19, 27, yl[1])
        c.vline(rx + 1, 19, 27, yl[2])

    # --- Lower 3/4 Stretcher Marble/Brass Shelf (y=23..26, x=5..42) ---
    c.box(5, 23, 42, 26, yl[1], cw[4])
    c.rect(6, 24, 41, 25, wh[5])  # 2px visible 3/4 shelf top plane
    c.hline(6, 35, 24, wh[6])
    c.hline(6, 41, 26, yl[3])     # brass front trim of lower shelf
    # Neat decorative stacked coffee-table books on lower shelf (x=18..28, y=22..25)
    c.rect(18, 22, 28, 24, nv[2])
    c.hline(18, 28, 22, nv[4])
    c.hline(19, 27, 23, wh[5])  # book pages edge
    c.hline(19, 26, 21, R["red"][2])
    c.hline(19, 26, 22, yl[4])

    # --- Front Polished-Brass Slender Vertical Legs (y=19..29, straight parallel!) ---
    for fx in (4, 21, 42):
        c.vline(fx, 19, 29, yl[1])
        c.vline(fx + 1, 19, 29, yl[5])
        c.set(fx + 1, 29, yl[3])

    # --- CLASS A Marble Tabletop & Brushed-Brass Apron (x=3..44, y=11..19) ---
    # 6px deep flat parallel rectangular 3/4 marble tabletop (y=11..16) + 1px front lip (y=17)
    c.box(3, 11, 44, 17, st[2], wh[5])
    c.rect(4, 12, 43, 16, wh[6])
    c.hline(4, 43, 12, cw[4])
    # Subtle Carrara grey marble veining across top plane
    for vx, vy, vc in [
        (14, 13, cw[3]), (15, 14, cw[4]), (16, 15, cw[3]),
        (27, 12, cw[3]), (28, 13, cw[4]), (29, 14, cw[3]), (30, 15, cw[4]),
        (36, 14, cw[3]), (37, 15, cw[4]),
    ]:
        c.set(vx, vy, vc)
    # Crisp 1px bright marble front edge at y=16 + brushed-brass apron drawer frieze y=17..19
    c.hline(4, 40, 16, wh[6])
    c.hline(41, 43, 16, cw[4])
    # Brushed-brass apron frame (y=17..19, straight vertical outer edges x=3..44)
    c.rect(3, 17, 44, 19, yl[2])
    c.hline(4, 43, 17, yl[4])
    c.hline(4, 36, 17, yl[5])
    c.hline(4, 43, 19, yl[0])  # under-apron shadow line
    c.vline(3, 12, 19, yl[2])
    c.vline(44, 12, 19, yl[0])
    # Twin drawer panels & tiny bright brass pulls on apron (y=18)
    c.box(6, 17, 22, 19, yl[1], yl[3])
    c.box(25, 17, 41, 19, yl[1], yl[3])
    c.hline(7, 21, 17, yl[5])
    c.hline(26, 40, 17, yl[4])
    c.hline(13, 15, 18, cr[6])  # left brass pull
    c.hline(32, 34, 18, cr[6])  # right brass pull

    # --- Twin Blue-and-White Porcelain Table Lamps on Left & Right (cx=10, cx=37) ---
    for lcx in (10, 37):
        # Contact shadow on marble top
        c.hline(lcx - 2, lcx + 3, 15, cw[3])
        # Brass lamp base disc (y=14)
        c.hline(lcx - 2, lcx + 2, 14, yl[3])
        c.set(lcx - 1, 14, yl[5])
        # Blue-and-white ginger-jar porcelain body (y=8..13, x=lcx-3..lcx+3)
        c.ellipse_fill(lcx, 11.0, 3.2, 2.8, wh[5])
        # Porcelain shading & cobalt-blue Ming floral motifs
        for py in range(9, 14):
            for px_x in range(lcx - 3, lcx + 4):
                if c.get(px_x, py)[3] > 0 and py < 14:
                    if px_x == lcx - 3:
                        c.set(px_x, py, cw[2])
                    elif px_x == lcx + 3:
                        c.set(px_x, py, bl[1])
                    elif px_x == lcx - 1:
                        c.set(px_x, py, wh[6])
        # Cobalt blue painted pattern dots
        for bx, by, bc in [
            (lcx - 2, 10, bl[3]), (lcx, 9, bl[3]), (lcx + 1, 10, bl[2]),
            (lcx - 1, 11, bl[4]), (lcx + 2, 11, bl[2]),
            (lcx - 2, 12, bl[2]), (lcx, 12, bl[3]), (lcx + 1, 13, bl[2]),
        ]:
            c.set(bx, by, bc)

        # Warm lamp neck glow at y=8
        c.hline(lcx - 1, lcx + 1, 8, yl[5])

        # Pleated Cream Silk Drum Lampshade (y=2..7, x=lcx-4..lcx+4)
        # 3/4 elliptical top opening of shade (y=2..3)
        c.hline(lcx - 3, lcx + 3, 2, cr[3])
        c.hline(lcx - 2, lcx + 2, 3, yl[5])  # warm bulb glow inside top ring!
        c.set(lcx, 2, yl[4])                 # brass harp finial
        # Drum shade front wall (y=4..7)
        for sy in range(4, 8):
            w_s = 4 if sy >= 5 else 3
            for sx in range(lcx - w_s, lcx + w_s + 1):
                if sx == lcx - w_s:
                    sc = cr[2]
                elif sx == lcx + w_s:
                    sc = cr[1]
                elif sx < lcx:
                    sc = cr[6] if (sx + sy) % 2 == 0 else cr[5]
                elif sx == lcx:
                    sc = cr[5]
                else:
                    sc = cr[4] if (sx + sy) % 2 == 0 else cr[3]
                c.set(sx, sy, sc)
        # Warm light rim along bottom of shade
        c.hline(lcx - 3, lcx + 2, 7, cr[6])

    # --- Center Brass Tray & Glass Reed Diffuser + Floral Bud (x=20..27, y=5..15) ---
    # Small oval brass tray on marble top (x=19..28, y=13..15)
    c.rect(19, 13, 28, 15, yl[2])
    c.rect(20, 13, 27, 14, yl[4])
    c.hline(20, 25, 14, yl[5])
    # Faceted glass diffuser bottle (x=21..24, y=9..13)
    c.rect(21, 10, 24, 13, gl[4])
    c.set(21, 10, cw[5])
    c.set(22, 11, wh[6])
    c.set(24, 11, gl[2])
    c.hline(22, 23, 12, yl[4])  # amber perfume oil inside glass
    c.hline(22, 23, 9, yl[4])   # gold bottle collar
    # Slender dark reed sticks fanning upward (y=5..8)
    c.set(21, 7, wd[2])
    c.set(20, 5, wd[3])
    c.set(21, 6, wd[2])
    c.set(22, 6, wd[1])
    c.set(22, 5, wd[2])
    c.set(23, 7, wd[2])
    c.set(24, 6, wd[3])
    c.set(25, 5, wd[2])
    # Petite white ceramic bud cup next to diffuser (x=25..26, y=11..13)
    c.rect(25, 12, 26, 13, wh[6])
    c.set(26, 11, R["pink"][4])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c16-mirror-gilded (2x3 = 32x48, Form-Class B)
# Full-height arched brass-framed luxury hotel foyer mirror with crisp
# diagonal glass highlight reflections
# ---------------------------------------------------------------------------
def gen_mirror_gilded() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    gl = R["glass"]
    tl = R["tile"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["stone"]
    sh = R["asphalt"][1]

    # Floor shadow (bottom-right)
    c.rect(4, 45, 29, 46, sh)
    c.vline(28, 14, 45, sh)

    # --- Ornate Baroque Gilded Crest at Top of Arch (y=1..5) ---
    c.hline(14, 17, 1, yl[5])
    c.hline(12, 19, 2, yl[4])
    c.hline(14, 17, 2, cr[6])
    c.hline(10, 21, 3, yl[3])
    c.set(11, 3, yl[5])
    c.set(20, 3, yl[4])
    c.set(15, 3, og[4])
    c.set(16, 3, yl[5])

    # --- Full-Height Semicircular Arched Brass Frame & Glass (x=4..27, y=4..43) ---
    cx, cy = 15.5, 15.5
    rx_out, ry_out = 11.6, 11.6
    rx_in, ry_in = 8.8, 8.8

    for y in range(4, 43):
        for x in range(4, 28):
            if y <= 15:
                dx_o = (x - cx) / rx_out
                dy_o = (y - cy) / ry_out
                d_out = dx_o * dx_o + dy_o * dy_o
                if d_out > 1.0:
                    continue
                dx_i = (x - cx) / rx_in
                dy_i = (y - cy) / ry_in
                d_in = dx_i * dx_i + dy_i * dy_i
                is_glass = d_in <= 1.0
                is_outer_edge = d_out > 0.84
                is_inner_bevel = (not is_glass) and (d_in < 1.25)
            else:
                is_glass = 7 <= x <= 24
                is_outer_edge = x in (4, 27)
                is_inner_bevel = x in (6, 25)

            if not is_glass:
                # Carved gilded-brass arch & upright molding (Class B slim 3px frame)
                if is_outer_edge:
                    col = yl[1] if x < 18 else yl[0]
                elif is_inner_bevel:
                    # 3/4 recessed inner shadow on top/left, lit inner rim on right
                    if y < 10 or x == 6:
                        col = yl[1]
                    else:
                        col = yl[3]
                else:
                    # Rich metallic gold highlight on upper-left arch, warm bronze on lower-right
                    if (x + y) < 26:
                        col = yl[5] if (x + y) % 3 != 0 else cr[6]
                    elif x < 16:
                        col = yl[4]
                    else:
                        col = yl[3] if y < 30 else yl[2]
                c.set(x, y, col)
            else:
                # Mirror Glass Interior: subtle architectural reflection + crisp diagonal highlights
                # Hinted background foyer columns & warm chandelier reflection
                if y < 14:
                    base = tl[3]
                elif y < 28:
                    base = gl[3] if 10 <= x <= 21 else tl[2]
                else:
                    base = gl[2] if y > 36 else tl[3]

                # Diagonal crisp glass reflection streaks (slope x + y)
                diag = (x - 7) + (y - 7)
                if diag in (10, 11, 12):
                    col = wh[6] if diag == 11 else cw[5]
                elif diag in (15, 16):
                    col = gl[6]
                elif diag in (26, 27, 28):
                    col = cw[5] if diag == 27 else gl[5]
                elif diag in (32,):
                    col = gl[5]
                else:
                    col = base

                # Subtle inner shadow directly under top arch frame (1px 3/4 glass recess!)
                if y <= 8 and ((x - cx) / rx_in) ** 2 + ((y - 1 - cy) / ry_in) ** 2 > 1.0:
                    col = gl[1]
                elif x == 7:
                    col = gl[1]

                c.set(x, y, col)

    # Subtle warm foyer sconce / chandelier reflection inside upper mirror glass
    for bx, by, bc in [
        (18, 10, cr[6]), (19, 10, yl[5]), (18, 11, yl[4]), (17, 11, og[4]),
        (13, 12, yl[4]), (14, 12, cr[5]),
    ]:
        c.set(bx, by, bc)

    # Carved corner rosettes on lower frame shoulders (y=40..41)
    for rx_c in (5, 26):
        c.set(rx_c, 40, cr[6] if rx_c == 5 else yl[4])
        c.set(rx_c, 41, yl[4] if rx_c == 5 else yl[2])

    # --- Grounded Brass & Marble Plinth Kick-Base (y=42..45, x=3..28) ---
    # 2px 3/4 top sill ledge (y=42..43) + 2px front brass molding (y=44..45)
    c.box(3, 42, 28, 45, yl[0], yl[3])
    c.hline(4, 24, 42, yl[5])   # 3/4 sill top plane
    c.hline(4, 22, 43, cr[6])   # bright front lip
    c.hline(23, 27, 43, yl[4])
    c.hline(4, 27, 44, yl[2])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c16-ashtray-urn-ht (1x2 = 16x32, Form-Class A)
# Upscale matte-black marble and brushed-brass hotel vestibule waste bin with
# sand-dish top tray
# ---------------------------------------------------------------------------
def gen_ashtray_urn_ht() -> Image.Image:
    c = Canvas(1, 2)  # 16x32
    kr = R["kuro"]
    ap = R["asphalt"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["stone"]
    ink = R["ink"]
    sh = ap[0]

    # Floor shadow (bottom-right)
    c.rect(3, 29, 14, 30, sh)
    c.vline(14, 26, 29, sh)

    # --- Stepped Brushed-Brass Plinth Base (y=26..29, x=2..13) ---
    c.rect(2, 26, 13, 29, yl[0])
    c.hline(3, 12, 26, yl[3])
    c.hline(3, 9, 27, yl[5])
    c.hline(10, 12, 27, yl[3])
    c.hline(3, 12, 28, yl[2])

    # --- Matte-Black Nero Marquina Marble Cylindrical/Faceted Body (y=10..26, x=2..13) ---
    body_cols = [
        kr[0],  # x=2  left outline
        kr[2],  # x=3  left edge
        yl[4],  # x=4  vertical brushed-brass inlay strip (lit)
        kr[3],  # x=5  lit black marble highlight facet
        kr[4],  # x=6  specular matte-black marble peak
        kr[2],  # x=7  mid black marble
        kr[2],  # x=8  mid black marble
        kr[1],  # x=9  shaded black marble
        kr[1],  # x=10 shaded black marble
        yl[2],  # x=11 vertical brushed-brass inlay strip (shaded)
        kr[1],  # x=12 right turn
        kr[0],  # x=13 right outline
    ]
    for y in range(10, 26):
        for i, col in enumerate(body_cols):
            c.set(2 + i, y, col)

    # Collar overhang shadow at y=11
    c.hline(3, 12, 11, kr[0])
    c.set(4, 11, yl[2])
    c.set(11, 11, yl[1])

    # Delicate white/silver Nero Marquina marble veins on black stone
    for vx, vy, vc in [
        (5, 20, kr[5]), (6, 21, kr[6]), (7, 22, kr[4]), (8, 23, kr[5]),
        (9, 21, kr[4]), (10, 22, kr[3]), (6, 24, kr[4]),
    ]:
        c.set(vx, vy, vc)

    # --- Brushed-Brass Framed Waste Chute Opening on Front Face (x=5..10, y=13..18) ---
    c.box(5, 13, 10, 18, yl[3], ink[0])
    c.hline(5, 9, 13, yl[5])
    c.vline(5, 13, 18, yl[4])
    c.hline(6, 9, 18, yl[4])  # lit lower lip of chute
    # Deep dark interior recess inside chute
    c.rect(6, 14, 9, 17, kr[0])
    c.hline(6, 9, 14, ink[0])

    # --- CLASS A 6px 3/4 Elliptical/Octagonal Brass Sand-Dish Top Cap (y=4..10, x=2..13) ---
    # Outer brushed-brass crown rim clearly framing the recessed white silica sand dish!
    c.rect(3, 4, 12, 10, yl[3])
    c.rect(2, 5, 13, 9, yl[3])
    c.hline(4, 11, 4, yl[4])
    c.vline(2, 5, 9, yl[2])
    c.vline(3, 5, 8, yl[4])
    c.vline(12, 5, 8, yl[2])
    c.vline(13, 5, 9, yl[0])

    # Recessed white silica sand tray top plane (x=4..11, y=5..8 -> distinct cool-white/ivory sand inside gold bezel)
    wh = R["white"]
    c.rect(4, 5, 11, 8, wh[5])
    c.hline(4, 11, 5, st[3])  # inner back rim shadow showing recessed sand dish!
    c.hline(5, 10, 6, wh[6])
    c.hline(4, 10, 7, wh[5])
    c.hline(4, 11, 8, st[5])
    # Stamped hotel crest ridges & tiny brass snuffer grid in center of silica sand
    c.set(5, 7, st[4])
    c.set(10, 7, st[4])
    c.set(7, 6, yl[4])
    c.set(8, 6, yl[2])

    # Crisp 1px bright brushed-brass front lip at y=9 + dark brass bevel at y=10
    c.hline(3, 10, 9, yl[5])
    c.hline(4, 8, 9, cr[6])
    c.hline(11, 12, 9, yl[3])
    c.hline(3, 12, 10, yl[1])
    c.hline(4, 9, 10, yl[2])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c16-shoe-polisher (2x2 = 32x32, Form-Class A)
# Brass-and-walnut hotel lobby electric shoe-shine polisher machine with twin
# fluffy buffing rollers and vertical hand bar
# ---------------------------------------------------------------------------
def gen_shoe_polisher() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]
    br = R["brick"]
    sl = R["steel"]
    ap = R["asphalt"]
    kr = R["kuro"]
    sh = ap[0]

    # Floor shadow (bottom-right)
    c.rect(4, 29, 29, 30, sh)
    c.vline(28, 15, 29, sh)

    # --- Projecting 3/4 Ribbed Rubber Footrest Mat Base (y=26..29, x=4..27) ---
    c.box(4, 26, 27, 29, kr[0], ap[2])
    for x in range(5, 27):
        c.set(x, 27, ap[3] if x % 2 == 0 else ap[1])
    c.hline(5, 26, 28, yl[3])  # brass front toe-kick strip
    c.hline(5, 19, 28, yl[4])

    # --- CLASS A Walnut & Brushed-Brass Machine Cabinet Housing (x=4..27, y=11..27) ---
    # Straight parallel vertical side walls (NO trapezoidal taper!)
    c.rect(4, 11, 27, 27, dw[1])
    c.vline(4, 11, 27, dw[0])
    c.vline(27, 11, 27, dw[0])

    # 6px Deep Flat Parallel Rectangular 3/4 Top Hood (y=11..16)
    c.box(4, 11, 27, 17, yl[2], wd[4])
    c.rect(5, 12, 26, 15, wd[5])
    # Rich walnut wood grain lines across 3/4 top hood
    c.hline(5, 22, 12, cd[5])
    c.hline(6, 25, 13, wd[4])
    c.hline(5, 20, 14, wd[6])
    c.hline(8, 26, 15, wd[4])
    # Brushed-brass corner accents & top power switch plate
    c.rect(7, 13, 10, 14, yl[4])
    c.set(8, 13, rd[4])  # tiny red power indicator LED
    c.rect(21, 13, 24, 14, yl[3])

    # Crisp 1px bright brushed-brass front lip at y=16 + 1px overhang eave shadow at y=17
    c.hline(5, 23, 16, yl[5])
    c.hline(24, 26, 16, yl[3])
    c.hline(5, 26, 17, dw[0])  # eave shadow

    # Walnut side cheeks framing the open roller bay (x=5..6 and x=25..26, y=18..26)
    for y in range(18, 27):
        c.set(5, y, wd[4])
        c.set(6, y, yl[3])   # brass bay inner trim
        c.set(25, y, yl[2])
        c.set(26, y, wd[2])

    # --- Recessed Dark Motor Bay & Twin Fluffy Buffing Rollers (x=7..24, y=18..26) ---
    c.rect(7, 18, 24, 26, kr[0])
    # Horizontal chrome drive axle behind rollers (y=22)
    c.hline(7, 24, 22, sl[4])

    # Left Fluffy Dark-Horsehair / Brown Polish Roller (x=8..13, y=19..26)
    for y in range(19, 27):
        for x in range(8, 14):
            # Fluffy textured wool/bristle cylinder shading (bright top-front, dark top/bottom tuck)
            if y == 19:
                col = dw[2] if (x % 2 == 0) else dw[1]
            elif y in (20, 21):
                col = wd[5] if (x + y) % 2 == 0 else wd[4]
            elif y in (22, 23):
                col = cd[5] if x in (9, 11) else wd[5]
            elif y in (24, 25):
                col = dw[4] if (x + y) % 2 == 0 else dw[3]
            else:
                col = dw[1]
            if x in (8, 13) and y in (19, 26):
                col = kr[0]  # rounded roller corners
            c.set(x, y, col)

    # Center Polish Cream Dispenser Nozzle (x=15..16, y=19..24)
    c.rect(15, 19, 16, 23, sl[4])
    c.set(15, 20, sl[6])
    c.hline(15, 16, 24, yl[4])  # brass tap tip

    # Right Fluffy Crimson- & Cream-Lambswool High-Gloss Buffing Roller (x=18..23, y=19..26)
    for y in range(19, 27):
        for x in range(18, 24):
            # Two-tone plush burgundy/cream lambswool bonnets typical of luxury hotel polishers
            is_cream_band = x in (20, 21)
            if y == 19:
                col = cr[3] if is_cream_band else br[1]
            elif y in (20, 21):
                col = cr[6] if is_cream_band else (rd[4] if (x + y) % 2 == 0 else rd[3])
            elif y in (22, 23):
                col = R["white"][6] if is_cream_band else (rd[5] if x == 19 else rd[4])
            elif y in (24, 25):
                col = cr[4] if is_cream_band else br[2]
            else:
                col = cr[2] if is_cream_band else br[0]
            if x in (18, 23) and y in (19, 26):
                col = kr[0]
            c.set(x, y, col)

    # --- Upright Polished-Brass Hand Support Pole & Walnut T-Grip (y=1..13) ---
    # Base collar mounted on rear-center of top hood (x=14..17, y=12..13)
    c.rect(14, 12, 17, 13, yl[2])
    c.set(15, 12, yl[5])
    c.set(15, 14, wd[2])  # pole cast shadow on walnut hood
    # Vertical brass pole (x=15..16, y=4..12)
    for y in range(4, 13):
        c.set(14, y, yl[1])
        c.set(15, y, cr[6] if y < 8 else yl[5])
        c.set(16, y, yl[3])
        c.set(17, y, yl[0])
    # Ergonomic walnut-and-brass T-handle bar at top (x=10..21, y=1..3)
    c.rect(10, 1, 21, 3, dw[2])
    c.hline(11, 20, 1, wd[6])   # top highlight on walnut grip
    c.hline(11, 20, 2, wd[4])
    c.hline(11, 20, 3, dw[1])
    # Brass center T-joint & end caps + fingertip starter button
    c.rect(14, 1, 17, 3, yl[4])
    c.hline(15, 16, 1, cr[6])
    c.rect(10, 1, 11, 3, yl[4])
    c.rect(20, 1, 21, 3, yl[3])
    c.set(15, 2, rd[4])  # thumb power button on T-handle

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c16-valet-key-box (2x2 = 32x32, Form-Class A)
# Outdoor weatherproof dark-navy and brass hotel valet-parking podium with
# numbered key-hook drawer and small 'VALET' sign
# ---------------------------------------------------------------------------
def gen_valet_key_box() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    nv = R["navy"]
    kr = R["kuro"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    rd = R["red"]
    sl = R["steel"]
    sh = R["asphalt"][0]

    # Floor shadow (bottom-right)
    c.rect(5, 29, 29, 30, sh)
    c.vline(28, 10, 29, sh)

    # --- Weatherproof Stepped Brass & Dark-Navy Plinth Base (y=27..29, x=4..27) ---
    c.rect(4, 27, 27, 29, nv[0])
    c.hline(5, 26, 27, yl[4])
    c.hline(5, 19, 27, yl[5])
    c.hline(5, 26, 28, nv[1])
    c.hline(4, 27, 29, kr[0])

    # --- Straight Parallel Vertical Cabinet Body (x=5..26, y=9..26, Form-Class A!) ---
    c.rect(5, 9, 26, 26, nv[1])
    c.vline(5, 9, 26, yl[3])   # brushed-brass left corner post
    c.vline(6, 9, 26, nv[2])
    c.vline(25, 9, 26, nv[0])
    c.vline(26, 9, 26, yl[1])  # brushed-brass right corner post

    # --- CLASS A 6px Deep 3/4 Podium Countertop & Brass Gallery Rail (y=2..9, x=4..27) ---
    # 6px deep flat parallel rectangular 3/4 top surface (y=3..8) + 1px front lip (y=9)
    c.box(4, 3, 27, 9, yl[2], nv[2])
    c.rect(5, 4, 26, 8, nv[3])
    # Dark leather desk blotter pad inset on top plane (x=7..20, y=4..7)
    c.rect(7, 4, 20, 7, kr[2])
    c.hline(7, 20, 4, kr[1])
    # Valet claim ticket pad & gold pen on podium top
    c.rect(9, 5, 13, 7, cr[6])
    c.hline(9, 13, 5, og[4])   # orange valet ticket stub header!
    c.hline(16, 18, 6, yl[5])  # brass pen
    # Small brass hotel bell on right side of top (x=22..24, y=4..6)
    c.hline(22, 24, 6, yl[3])
    c.hline(22, 24, 5, yl[5])
    c.set(23, 4, cr[6])

    # Raised 2px brushed-brass weatherproof gallery rail along back & sides of top (y=1..4)
    c.hline(4, 27, 1, yl[5])
    c.hline(4, 27, 2, yl[2])
    c.vline(4, 1, 8, yl[4])
    c.vline(27, 1, 8, yl[2])

    # Crisp 1px bright brushed-brass front bullnose lip at y=9 + 1px eave shadow at y=10
    c.hline(4, 23, 9, yl[5])
    c.hline(24, 27, 9, yl[3])
    c.hline(6, 25, 10, nv[0])
    c.hline(7, 24, 10, kr[0])  # deep 1px overhang shadow

    # --- Upper Brushed-Brass Framed 'VALET' Sign Plaque (x=6..25, y=11..17) ---
    c.box(6, 11, 25, 17, yl[3], nv[0])
    c.hline(6, 24, 11, yl[4])
    # 5 crisp 3x5 pixel letters: V A L E T inside x=7..24, y=12..16!
    # V: x=7..9, A: x=11..13, L: x=15..17, E: x=19..20, T: x=22..24 (total x=7..24 = 18px!)
    gold_hi = cr[6]
    gold_lo = yl[5]
    # V (x=7..9, y=12..16)
    for dy in range(3):
        c.set(7, 12 + dy, gold_hi)
        c.set(9, 12 + dy, gold_lo)
    c.set(8, 15, gold_lo)
    c.set(8, 16, gold_hi)
    # A (x=11..13, y=12..16)
    c.set(12, 12, gold_hi)
    for dy in range(1, 5):
        c.set(11, 12 + dy, gold_hi if dy < 3 else gold_lo)
        c.set(13, 12 + dy, gold_lo)
    c.set(12, 14, gold_lo)
    # L (x=15..17, y=12..16)
    for dy in range(5):
        c.set(15, 12 + dy, gold_hi if dy < 3 else gold_lo)
    c.set(16, 16, gold_lo)
    c.set(17, 16, gold_lo)
    # E (x=19..20, y=12..16)
    for dy in range(5):
        c.set(19, 12 + dy, gold_hi if dy < 3 else gold_lo)
    c.set(20, 12, gold_hi)
    c.set(20, 14, gold_lo)
    c.set(20, 16, gold_lo)
    # T (x=22..24, y=12..16)
    c.hline(22, 24, 12, gold_hi)
    for dy in range(1, 5):
        c.set(23, 12 + dy, gold_lo)

    # --- Lower Numbered Key-Hook Cabinet Compartment (x=6..25, y=18..26) ---
    c.box(6, 18, 25, 26, yl[2], kr[1])
    c.hline(7, 24, 18, kr[0])  # recessed cabinet shadow
    # Two rows of gleaming brass key hooks & hanging car key fobs / numbered tags!
    # Row 1 hooks at y=19, hanging fobs/tags at y=20..21
    for kx, tag_col in ((8, wh[6]), (11, og[4]), (14, wh[5]), (17, rd[4]), (20, cr[5])):
        c.set(kx, 19, yl[5])       # brass hook
        c.set(kx, 20, tag_col)     # numbered tag
        c.set(kx, 21, kr[0])       # black smart-key fob
        c.set(kx + 1, 21, sl[4])   # silver key blade glint
    # Row 2 hooks at y=23, hanging fobs/tags at y=24..25
    for kx, tag_col in ((9, cr[6]), (12, wh[5]), (15, og[4]), (18, wh[6]), (21, sl[5])):
        c.set(kx, 23, yl[4])
        c.set(kx, 24, tag_col)
        c.set(kx, 25, kr[0])
    # Brass keylock cylinder & pull handle on right stile (x=23..24, y=21..23)
    c.set(23, 22, yl[5])
    c.set(24, 22, cr[6])
    c.set(23, 23, yl[3])

    return c.img


# ---------------------------------------------------------------------------
# Strict Self-Verification & 4x Labeled QA Preview Sheet
# ---------------------------------------------------------------------------
GENERATORS = [
    ("mo2k-c16-marble-pillar", gen_marble_pillar),
    ("mo2k-c16-crystal-lamp-fl", gen_crystal_lamp_fl),
    ("mo2k-c16-banquet-easel", gen_banquet_easel),
    ("mo2k-c16-champagne-bucket", gen_champagne_bucket),
    ("mo2k-c16-fireplace-marble", gen_fireplace_marble),
    ("mo2k-c16-console-table-ht", gen_console_table_ht),
    ("mo2k-c16-mirror-gilded", gen_mirror_gilded),
    ("mo2k-c16-ashtray-urn-ht", gen_ashtray_urn_ht),
    ("mo2k-c16-shoe-polisher", gen_shoe_polisher),
    ("mo2k-c16-valet-key-box", gen_valet_key_box),
]


def verify_sprite(item_id: str, img: Image.Image, expected_w: int, expected_h: int) -> None:
    assert img.size == (expected_w * 16, expected_h * 16), (
        f"{item_id}: size {img.size} != ({expected_w*16}, {expected_h*16})"
    )
    pv = 0
    av = 0
    blk = 0
    opaque = 0
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                blk += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert pv == 0 and av == 0 and blk == 0 and opaque > 0, (
        f"{item_id}: pv={pv}, av={av}, blk={blk}, opaque={opaque}"
    )


def render_preview_4x(items_meta: dict[str, dict], generated: list[tuple[str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 264
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c16_b10 (Luxury Hotel Ballroom, Chandelier & Banquet Props 10) [4x QA]",
        fill=(242, 232, 196, 255),
        font=font,
    )

    for idx, (item_id, img) in enumerate(generated):
        meta = items_meta[item_id]
        col_i = idx % cols
        row_i = idx // cols
        cx0 = pad + col_i * cell_w
        cy0 = header_h + row_i * cell_h

        # Card background with subtle checker grid inside sprite box
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(44, 42, 58, 255), outline=(90, 84, 108, 255))

        up_w, up_h = img.width * scale, img.height * scale
        bx = cx0 + (cell_w - up_w) // 2
        by = cy0 + 18 + (192 - up_h) // 2

        # Checkerboard behind 4x sprite
        chk = 8
        for yy in range(0, up_h, chk):
            for xx in range(0, up_w, chk):
                cc = (62, 60, 78, 255) if ((xx // chk) + (yy // chk)) % 2 == 0 else (52, 50, 66, 255)
                draw.rectangle([bx + xx, by + yy, min(bx + up_w, bx + xx + chk) - 1, min(by + up_h, by + yy + chk) - 1], fill=cc)
        # 16px tile grid lines at 4x (64px)
        for gx in range(0, up_w + 1, 16 * scale):
            draw.line([(bx + gx, by), (bx + gx, by + up_h)], fill=(78, 74, 96, 255))
        for gy in range(0, up_h + 1, 16 * scale):
            draw.line([(bx, by + gy), (bx + up_w, by + gy)], fill=(78, 74, 96, 255))

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (bx, by))

        # Also show 1x actual size in top-right corner of card
        sheet.alpha_composite(img, (cx0 + cell_w - img.width - 14, cy0 + 12))

        label1 = f"{idx+1}. {item_id.replace('mo2k-c16-', '')}"
        label2 = f"{meta['w']}x{meta['h']} ({img.width}x{img.height}) | Class {meta['formClass']}"
        draw.text((cx0 + 12, cy0 + cell_h - 40), label1, fill=(250, 243, 220, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 24), label2, fill=(180, 176, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = catalog["batches"]["c16_b10"]["items"]
    items_meta = {it["id"]: it for it in batch_items}

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, Image.Image]] = []

    for item_id, fn in GENERATORS:
        meta = items_meta[item_id]
        img = fn()
        verify_sprite(item_id, img, meta["w"], meta["h"])
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        generated.append((item_id, img))
        print(f"OK {item_id}.png ({img.width}x{img.height}, Class {meta['formClass']})")

    render_preview_4x(items_meta, generated)
    print(f"Saved {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
