#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b09.

World: hunter_gate / Slug: hg01_association_guild_hq / Batch: hg01_b09
Title: 길드 휴게 라운지·카페·숙소 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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
            self.buf[y, x] = (0, 0, 0, 0) if col is None else col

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-lng-bar (4x2 = 64x32, Class B)
# Modern wood-and-steel coffee bar with espresso machine and pastry case.
# ---------------------------------------------------------------------------
def make_lng_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    dwd, wod, ced, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    cwh, whi, gls, red, org, asp = (
        R["coolwhite"], R["white"], R["glass"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(4, 29, 61, 30, 2, asp[0])
    c.hline(6, 59, 31, asp[1])

    # Main Cafe Counter Body (x=2..61, y=10..29)
    c.chamfer_rect(2, 10, 61, 29, 1, dwd[0])
    # 7px Deep 3/4 Brushed-Steel & Cedar Countertop (y=11..17)
    c.rect(3, 11, 60, 16, ced[4])
    c.hline(3, 60, 11, ced[5])
    c.rect(4, 12, 33, 16, stl[4])  # stainless barista prep zone on left
    c.hline(3, 60, 17, whi[6])
    c.hline(3, 60, 18, dwd[0])

    # --- 1) Dual-Group Chrome Commercial Espresso Machine (x=6..23, y=2..15) ---
    c.chamfer_rect(6, 3, 23, 15, 1, kur[0])
    # 3/4 Top Cup-Warmer Deck with stacked white espresso demitasse cups (y=2..6)
    c.rect(7, 4, 22, 6, ibu[6])
    c.hline(8, 21, 3, stl[5])
    for cx_cup in (9, 13, 18):
        c.rect(cx_cup, 2, cx_cup + 2, 4, whi[6])
        c.px(cx_cup + 2, 3, cwh[3])
    # Machine front brew head & pressure gauge bay (y=7..14)
    c.rect(7, 7, 22, 14, stl[3])
    c.vline(7, 7, 14, whi[6])
    c.px(14, 8, org[5])  # brass boiler pressure gauge
    c.px(15, 8, red[4])
    # Twin brew group heads, black portafilter handles & cups underneath
    for gx in (10, 17):
        c.rect(gx, 9, gx + 2, 10, kur[1])
        c.hline(gx - 1, gx, 10, kur[0])  # angled portafilter handle
        c.rect(gx, 12, gx + 2, 13, whi[6])
    # Drip tray grille (y=14) & steam wand on right
    c.hline(8, 21, 14, kur[2])
    c.vline(21, 9, 13, whi[6])

    # Burr Coffee Grinder beside machine (x=26..31, y=4..15)
    c.rect(27, 4, 30, 8, gls[4])     # clear bean hopper
    c.rect(27, 6, 30, 8, dwd[3])     # roasted coffee beans inside hopper!
    c.hline(27, 30, 4, kur[1])
    c.rect(26, 9, 31, 15, kur[2])
    c.vline(27, 9, 14, stl[4])
    c.px(28, 11, org[5])

    # --- 2) Illuminated Glass Pastry Showcase (x=36..57, y=4..16) ---
    c.rect(36, 4, 57, 16, kur[1])
    c.rect(37, 5, 56, 7, gls[3])     # 3/4 glass case top pane
    c.hline(37, 56, 7, whi[6])
    c.rect(37, 8, 56, 15, gls[1])    # lit interior
    c.hline(38, 55, 11, stl[4])      # middle glass pastry shelf
    # Upper row: golden croissants (`cha[6..7]`, `org[4]`)
    for px_p in (39, 45, 51):
        c.rect(px_p, 9, px_p + 3, 10, cha[6])
        c.hline(px_p + 1, px_p + 2, 9, cha[7])
    # Lower row: berry tarts & cream cakes (`whi[6]`, `red[4]`)
    for px_p in (39, 45, 51):
        c.rect(px_p, 13, px_p + 3, 14, whi[5])
        c.px(px_p + 1, 13, red[4])
        c.px(px_p + 2, 13, org[5])
    c.line(39, 14, 44, 9, whi[6])    # glass reflection

    # --- 3) Front Vertical Slatted Cedar Wood & Steel Kickplate (y=19..28) ---
    c.rect(3, 19, 60, 27, wod[2])
    for sx in range(4, 59, 3):
        c.vline(sx, 19, 27, ced[3])
        c.vline(sx + 1, 19, 27, dwd[2])
    # Warm indirect LED toe-kick & steel base (y=27..28)
    c.hline(4, 59, 27, cha[6])
    c.hline(3, 60, 28, stl[3])
    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-lng-sof (4x3 = 64x48, Class A)
# Plush slate-blue sectional sofa with accent cushions and side table.
# ---------------------------------------------------------------------------
def make_lng_sof() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl = R["kuro"], R["steel"]
    til, blu, nav = R["tile"], R["blue"], R["navy"]
    crm, cha, dwd, ced = R["cream"], R["cha"], R["darkwood"], R["cedar"]
    whi, gls, org, asp = R["white"], R["glass"], R["orange"], R["asphalt"]

    # Ground contact shadow under L-sofa & side table
    c.chamfer_rect(4, 29, 47, 32, 2, asp[0])
    c.chamfer_rect(4, 42, 23, 45, 2, asp[0])
    c.chamfer_rect(49, 41, 61, 44, 2, asp[0])

    # --- 1) Rear Main 3-Seat Sofa Backrest (x=3..46, y=5..16) ---
    c.chamfer_rect(3, 5, 46, 16, 2, til[0])
    # 5px deep 3/4 Padded Backrest Top Plane (y=6..10)
    c.chamfer_rect(4, 6, 45, 10, 1, til[4])
    c.hline(5, 44, 6, til[5])
    # Cushion tuft seams dividing 3 backrest pillows (x=18, x=32)
    for sx in (18, 32):
        c.vline(sx, 6, 16, til[1])
        c.vline(sx + 1, 7, 15, til[4])
    c.hline(5, 44, 10, til[5])  # front-top crest of backrest
    # Front padded face of backrest cushions (y=11..16)
    c.rect(5, 11, 44, 16, til[3])
    for sx in (18, 32):
        c.vline(sx, 11, 16, til[1])

    # --- 2) Main Horizontal Seat Deck (x=19..45, y=16..29) + Left Chaise Wing (x=3..21, y=15..43) ---
    # Right 2-Seat Cushion Deck & Front Apron (x=19..46, y=16..30)
    c.rect(19, 16, 46, 29, til[0])
    # 7px deep 3/4 Seat Cushion Top Plane (y=16..22)
    c.rect(20, 16, 44, 22, til[4])
    c.hline(20, 44, 16, til[2])  # crease under backrest
    c.vline(32, 16, 27, til[1])  # seam between middle & right seat
    c.hline(20, 44, 22, til[5])  # plump seat front roll
    # Front vertical seat fascia & chrome legs (y=23..30)
    c.rect(20, 23, 44, 27, til[2])
    c.vline(32, 23, 27, til[0])
    c.hline(20, 45, 28, kur[2])
    c.rect(43, 29, 45, 30, stl[5])
    c.rect(22, 29, 23, 30, stl[4])

    # Right Armrest Bolster (x=43..47, y=12..28)
    c.chamfer_rect(43, 12, 47, 28, 1, til[0])
    c.rect(44, 13, 46, 20, til[4])
    c.vline(44, 13, 20, til[5])
    c.rect(44, 21, 46, 27, til[2])

    # Forward-Projecting Left Chaise Lounge L-Section (x=3..21, y=13..43)
    c.chamfer_rect(3, 13, 21, 43, 1, til[0])
    # Left outer padded armrest running down chaise (x=3..6, y=13..35)
    c.rect(4, 13, 6, 29, til[4])
    c.vline(4, 13, 29, til[5])
    c.rect(4, 30, 6, 41, til[2])
    # Long 3/4 Chaise Cushion Top Plane (x=7..20, y=16..36)
    c.rect(7, 16, 20, 36, til[4])
    c.hline(7, 20, 16, til[2])
    c.hline(8, 19, 26, til[3])  # subtle quilted chaise stitch
    c.hline(7, 20, 36, til[5])  # plump chaise front lip
    # Chaise Front Vertical Cushion Face & Chrome Legs (y=37..43)
    c.rect(4, 37, 20, 41, til[2])
    c.hline(4, 20, 42, kur[2])
    c.rect(5, 42, 7, 44, stl[5])
    c.rect(18, 42, 20, 44, stl[4])

    # --- 3) Accent Throw Pillows on Sectional ---
    # Cream pillow in L-corner (x=7..13, y=13..18)
    c.chamfer_rect(7, 13, 13, 18, 1, crm[2])
    c.rect(8, 14, 12, 17, crm[5])
    c.px(9, 14, whi[6])
    # Warm amber-gold accent cushion on right corner (x=37..42, y=13..18)
    c.chamfer_rect(37, 13, 42, 18, 1, cha[4])
    c.rect(38, 14, 41, 17, org[4])
    c.hline(38, 40, 14, org[5])

    # --- 4) Walnut & Brushed-Steel End Table with Coffee & Magazine (x=49..60, y=24..42) ---
    # Steel legs & lower shelf
    c.rect(50, 32, 59, 41, kur[1])
    c.rect(51, 34, 58, 39, kur[0])
    c.hline(51, 58, 38, ced[3])  # lower magazine shelf
    # 3/4 Walnut Tabletop (x=49..60, y=24..32)
    c.chamfer_rect(49, 24, 60, 32, 1, dwd[0])
    c.rect(50, 25, 59, 30, ced[4])
    c.hline(50, 59, 25, ced[5])
    c.hline(50, 59, 31, cha[6])
    # Ceramic mug + glowing tablet/coaster on side table
    c.rect(52, 25, 54, 27, whi[6])
    c.px(53, 25, dwd[2])
    c.rect(56, 27, 58, 29, gls[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-lng-pol (4x3 = 64x48, Class A)
# Sleek dark-framed billiards table with crisp teal felt and cues.
# ---------------------------------------------------------------------------
def make_lng_pol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    dwd, wod, cha = R["darkwood"], R["wood"], R["cha"]
    tel, whi, red, org, blu, asp = R["teal"], R["white"], R["red"], R["orange"], R["blue"], R["asphalt"]

    # Ground contact shadow under 4 heavy legs & table belly
    c.chamfer_rect(5, 41, 59, 45, 3, asp[0])
    c.hline(8, 56, 46, asp[1])

    # --- 1) Heavy Sculpted Darkwood & Chrome Pedestal Legs (y=31..44) ---
    for lx0 in (6, 51):
        c.rect(lx0, 32, lx0 + 6, 43, dwd[0])
        c.rect(lx0 + 1, 33, lx0 + 5, 41, dwd[2])
        c.vline(lx0 + 1, 33, 41, wod[3])
        c.hline(lx0 + 1, lx0 + 5, 42, ibu[6])  # chrome leveling foot
    # Deep Slate Ball-Return Apron under table (x=12..51, y=32..38)
    c.rect(12, 32, 51, 38, dwd[1])
    c.rect(22, 34, 41, 36, kur[1])
    # Colored billiard balls visible in front ball-return tray!
    for bx, bcol in [(24, red[4]), (27, org[5]), (30, blu[4]), (33, whi[6])]:
        c.px(bx, 35, bcol)

    # --- 2) Large 3/4 Darkwood & Chrome Billiards Table Body (x=3..60, y=5..33) ---
    c.chamfer_rect(3, 5, 60, 33, 2, dwd[0])
    # Wide 3/4 Polished Darkwood Rails (y=6..28)
    c.chamfer_rect(4, 6, 59, 28, 1, dwd[3])
    c.hline(5, 58, 6, wod[4])
    c.vline(4, 7, 27, wod[4])
    # Diamond sight inlays along rails
    for sx in (17, 25, 38, 46):
        c.px(sx, 7, whi[5])
        c.px(sx, 27, whi[5])

    # Chrome Corner Caps & 6 Leather/Steel Pockets
    pockets = [(5, 7), (31, 6), (57, 7), (5, 26), (31, 27), (57, 26)]
    for px_p, py_p in pockets:
        c.rect(px_p - 1, py_p - 1, px_p + 1, py_p + 1, ibu[5])

    # --- 3) Crisp Vibrant Teal Billiards Felt Bed (x=7..56, y=9..25) ---
    c.rect(7, 9, 56, 25, tel[1])      # cushion bank shadow under top/left rails
    c.rect(8, 10, 55, 24, tel[2])     # main championship teal baize
    c.rect(9, 11, 52, 22, tel[3])     # sunlit center-left felt highlight
    # Re-punch dark pocket holes inside the 6 pockets
    for px_p, py_p in [(7, 9), (31, 9), (55, 9), (7, 24), (31, 24), (55, 24)]:
        c.rect(px_p, py_p, px_p + 1, py_p + 1, kur[0])

    # Subtle head-string line on left felt
    c.vline(19, 11, 23, tel[2])

    #Cue Ball on left (x=16, y=17)
    c.rect(16, 17, 17, 18, whi[6])
    c.px(17, 18, tel[1])

    # Triangle Rack Cluster of Colorful Pool Balls on right (x=39..46, y=14..20)
    balls = [
        (39, 17, org[5]),
        (41, 16, red[4]), (41, 18, blu[4]),
        (43, 15, red[5]), (43, 17, kur[0]), (43, 19, org[4]),
        (45, 14, blu[5]), (45, 16, whi[6]), (45, 18, red[3]), (45, 20, org[5]),
    ]
    for bx, by, bcol in balls:
        c.rect(bx, by, bx + 1, by + 1, bcol)
        c.px(bx, by, whi[6] if bcol != whi[6] else whi[5])

    # Two Maple/Ash Pool Cues resting diagonally across left rail & felt!
    c.line(10, 26, 29, 12, cha[7])
    c.line(10, 26, 15, 22, dwd[1])    # dark butt wrap
    c.px(29, 12, blu[5])              # chalked blue cue tip!
    c.line(22, 26, 36, 19, cha[6])
    c.px(36, 19, whi[6])

    # Front Table Rail Lip (y=28) & Sculpted Front Fascia (y=29..32)
    c.hline(5, 58, 28, wod[5])
    c.rect(4, 29, 59, 32, dwd[2])
    c.hline(5, 58, 30, ibu[5])        # sleek chrome trim strip

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-lng-vnd (2x3 = 32x48, Class A)
# Bright glowing modern vending machine stocked with hunter energy cans.
# ---------------------------------------------------------------------------
def make_lng_vnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, nav, red, org, asp = (
        R["glass"], R["teal"], R["blue"], R["navy"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(4, 44, 29, 46, 2, asp[0])
    c.hline(6, 27, 47, asp[1])

    # Main Sleek Modern Vending Machine Chassis (x=3..28, y=2..45)
    c.chamfer_rect(3, 2, 28, 45, 1, kur[0])

    # 6px deep 3/4 Top Roof Plane (y=3..8)
    c.rect(4, 3, 27, 7, nav[3])
    c.hline(4, 27, 3, nav[4])
    c.vline(4, 3, 7, blu[4])
    c.rect(8, 4, 23, 6, kur[2])       # top refrigeration condenser grille
    c.hline(4, 27, 8, whi[6])         # crisp top-front lip

    # Front Cabinet Body (y=9..44): Navy-Blue & Porcelain Trim
    c.rect(4, 9, 27, 43, nav[2])
    c.vline(4, 9, 43, blu[4])
    c.rect(21, 9, 26, 42, kur[2])     # right selection control column

    # --- Bright Illuminated Glass Beverage Showcase (x=6..19, y=10..32) ---
    c.rect(6, 10, 19, 32, gls[5])
    c.frame(6, 10, 19, 32, kur[1])
    c.rect(7, 11, 18, 31, whi[5])     # bright interior LED backlight!

    # 3 Stocked Rows of Hunter Mana / Stamina / Recovery Energy Cans
    shelf_rows = [
        (16, [gls[4], blu[4], tel[4], blu[3]]),    # Row 1: Mana Boost Cans
        (23, [red[3], red[4], org[4], org[5]]),    # Row 2: HP & Berserk Energy Cans
        (30, [tel[3], tel[4], gls[5], nav[3]]),    # Row 3: Stamina Elixir Cans
    ]
    for sy, cols_row in shelf_rows:
        c.hline(7, 18, sy, stl[3])
        for idx, can_col in enumerate(cols_row):
            cx_can = 8 + idx * 3
            c.rect(cx_can, sy - 4, cx_can + 1, sy - 1, can_col)
            c.px(cx_can, sy - 4, whi[6])  # silver pull-tab top

    # Diagonal glass window reflection
    c.line(8, 16, 13, 11, whi[6])

    # --- Right Control Panel: Digital Screen, NFC Tap & Glowing Buttons (x=22..25) ---
    c.rect(22, 12, 25, 15, gls[0])
    c.hline(22, 24, 13, gls[6])       # glowing price readout
    c.rect(22, 17, 25, 20, blu[3])    # blue Hunter Card NFC tap pad
    c.px(23, 18, whi[6])
    for by in (22, 24, 26):
        c.px(22, by, tel[5])
        c.px(24, by, tel[5])
    c.px(23, 29, org[5])              # coin return lever

    # --- Lower Dispense Chute Flap & Leveling Feet (y=35..45) ---
    c.rect(6, 35, 19, 41, kur[0])
    c.rect(7, 36, 18, 40, kur[2])
    c.hline(8, 17, 36, stl[4])        # push-flap hinge highlight
    c.hline(10, 15, 38, gls[5])       # ambient cyan pickup slot light
    c.hline(4, 27, 43, stl[3])
    c.rect(5, 44, 7, 45, kur[1])
    c.rect(24, 44, 26, 45, kur[1])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-lng-bed (3x3 = 48x48, Class A)
# Clean dark-steel dormitory bunk bed with neat blue-gray bedding.
# ---------------------------------------------------------------------------
def make_lng_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    til, blu, cwh, whi, asp = R["tile"], R["blue"], R["coolwhite"], R["white"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 43, 45, 46, 2, asp[0])

    # Rear Steel Corner Posts (x=5..6 & x=41..42, y=2..38)
    c.rect(5, 2, 6, 38, kur[2])
    c.rect(41, 2, 42, 38, kur[1])
    # Headboard & Footboard crossbars
    c.hline(6, 41, 4, kur[2])
    c.hline(6, 41, 25, kur[1])

    # --- 1) Lower Bunk Mattress & Bedding (x=5..42, y=27..41) ---
    c.rect(5, 28, 42, 40, kur[0])
    # 7px deep 3/4 Lower Mattress Top Plane (y=28..34)
    c.rect(6, 28, 16, 34, cwh[4])     # fitted white sheet & pillow zone on left
    c.rect(7, 28, 13, 32, whi[5])     # plump lower pillow
    c.rect(16, 28, 41, 34, til[3])    # neat slate-blue folded duvet
    c.vline(16, 28, 37, whi[5])       # crisp folded sheet turn-down collar!
    # Lower Mattress Front Side & Dark-Steel Bed Frame Rail (y=35..40)
    c.rect(6, 35, 15, 37, cwh[2])
    c.rect(16, 35, 41, 37, til[2])
    c.rect(5, 38, 42, 40, kur[2])
    c.hline(5, 42, 38, stl[4])

    # --- 2) Upper Bunk Mattress, Bedding & Safety Guardrail (x=4..43, y=7..22) ---
    c.rect(4, 8, 43, 21, kur[0])
    # 8px deep 3/4 Upper Mattress Top Plane (y=8..15)
    c.rect(6, 8, 17, 15, cwh[5])      # sunlit crisp white sheet
    c.chamfer_rect(7, 8, 14, 13, 1, whi[6])  # plump sunlit upper pillow
    c.hline(8, 13, 13, cwh[3])
    c.rect(17, 8, 41, 15, til[4])     # sunlit blue-gray guild duvet
    c.hline(18, 40, 8, til[5])
    c.vline(17, 8, 18, whi[6])        # crisp white sheet turn-down fold
    c.hline(17, 41, 15, til[5])       # plump duvet front edge
    # Upper Mattress Front Side & Heavy Steel Bunk Deck Rail (y=16..21)
    c.rect(6, 16, 16, 18, cwh[3])
    c.rect(17, 16, 41, 18, til[3])
    c.rect(4, 19, 43, 21, kur[2])
    c.hline(4, 43, 19, stl[5])

    # Front Upper Safety Guardrail (x=6..33, y=13..18)
    c.hline(6, 33, 13, kur[1])
    c.hline(6, 33, 14, ibu[6])
    for gx in (10, 21, 32):
        c.vline(gx, 14, 18, kur[2])

    # --- 3) Front Corner Steel Posts & Welded Climbing Ladder (y=4..45) ---
    # Front-Left Post (x=3..5, y=4..45) & Front-Right Post (x=42..44, y=4..45)
    for px0 in (3, 42):
        c.rect(px0, 4, px0 + 2, 45, kur[0])
        c.vline(px0 + 1, 5, 44, kur[3])
        c.hline(px0, px0 + 2, 4, ibu[6])   # top post cap

    # Welded Steel Bunk Ladder on Right Front (x=34..40, y=14..44)
    c.vline(34, 14, 44, kur[0])
    c.vline(35, 14, 44, stl[4])
    c.vline(39, 14, 44, kur[0])
    c.vline(40, 14, 44, stl[3])
    for ry in (18, 23, 28, 33, 38, 42):
        c.hline(35, 39, ry, ibu[6])
        c.hline(35, 39, ry + 1, kur[1])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-lng-lck (2x3 = 32x48, Class A)
# Tall sleek dark wardrobe with glass upper display for hunter gear.
# ---------------------------------------------------------------------------
def make_lng_lck() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel, blu, nav, cha, asp = (
        R["white"], R["glass"], R["teal"], R["blue"], R["navy"], R["cha"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(4, 44, 29, 46, 2, asp[0])
    c.hline(6, 27, 47, asp[1])

    # Main Sleek Dark-Steel & Walnut-Trimmed Wardrobe (x=3..28, y=2..45)
    c.chamfer_rect(3, 2, 28, 45, 1, kur[0])

    # 6px deep 3/4 Top Roof Plane (y=3..8)
    c.rect(4, 3, 27, 7, kur[3])
    c.hline(4, 27, 3, kur[4])
    c.vline(4, 3, 7, stl[4])
    c.hline(4, 27, 8, ibu[6])
    c.hline(4, 27, 9, kur[0])

    # --- 1) Upper Smoked-Glass Gear Display Compartment (x=5..26, y=10..27) ---
    c.rect(5, 10, 26, 27, gls[0])
    c.frame(5, 10, 26, 27, stl[3])
    c.hline(6, 25, 11, gls[5])        # warm/cyan closet LED bar
    # Center glass door mullion (x=15..16)
    # Left Bay: Hung Navy-Black Tactical Hunter Coat on hanger (x=7..14, y=12..25)
    c.px(10, 12, ibu[6])
    c.chamfer_rect(7, 13, 14, 24, 1, nav[2])
    c.vline(8, 14, 23, blu[4])
    c.vline(10, 14, 24, gls[5])       # glowing lapel trim
    # Right Bay: Tactical Helmet Visor & Sheathed Mana Wakizashi (x=17..24, y=13..25)
    c.rect(18, 13, 23, 17, kur[3])    # combat helmet on shelf
    c.hline(19, 22, 15, gls[6])       # glowing cyan visor!
    c.hline(17, 24, 18, stl[3])       # shelf
    c.line(18, 25, 23, 20, gls[6])    # diagonal mana blade on rack
    c.px(23, 20, cha[6])
    # Center door seam & glass sheen
    c.vline(15, 10, 27, kur[1])
    c.vline(16, 10, 27, stl[3])
    c.line(7, 16, 11, 12, whi[6])

    # --- 2) Lower Twin Matte-Kuro Storage Doors & Drawer (y=28..44) ---
    c.rect(5, 28, 26, 38, kur[2])
    c.vline(5, 28, 43, kur[3])
    c.vline(15, 28, 38, kur[0])
    c.vline(16, 28, 38, kur[3])
    # Sleek vertical brushed-chrome handles + green biometric unlock LED
    c.vline(13, 31, 35, ibu[6])
    c.vline(18, 31, 35, ibu[6])
    c.px(13, 30, tel[5])
    # Bottom boot drawer (y=39..43)
    c.hline(5, 26, 39, kur[0])
    c.rect(5, 40, 26, 43, kur[2])
    c.hline(12, 19, 41, stl[5])
    c.hline(4, 27, 44, stl[2])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-lng-tv (4x2 = 64x32, Class B)
# Minimalist console holding a wide flat-screen TV showing breaking news.
# ---------------------------------------------------------------------------
def make_lng_tv() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    dwd, ced, cha = R["darkwood"], R["cedar"], R["cha"]
    cwh, whi, gls, tel, blu, nav, red, org, ink, asp = (
        R["coolwhite"], R["white"], R["glass"], R["teal"], R["blue"],
        R["navy"], R["red"], R["orange"], R["ink"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(4, 29, 60, 30, 2, asp[0])
    c.hline(6, 58, 31, asp[1])

    # --- 1) Wide Flat-Screen Hunter News TV (x=8..55, y=1..18) ---
    c.rect(8, 1, 55, 16, kur[0])
    # 2px 3/4 Ultra-Slim Brushed Titanium Top Bezel (y=1..2)
    c.hline(9, 54, 1, stl[4])
    c.hline(9, 54, 2, whi[5])

    # Crisp 16:9 Live "BREAKING: RED GATE ALERT" Broadcast Screen (x=10..53, y=3..15)
    c.rect(10, 3, 53, 15, nav[1])
    # Left Anchor Studio Split-Screen (x=10..27, y=3..12)
    c.rect(10, 3, 27, 12, blu[1])
    # News anchor silhouette in suit & tie behind news desk
    c.rect(17, 5, 19, 7, cha[7])      # anchor head
    c.hline(17, 19, 4, kur[1])        # hair
    c.rect(15, 8, 21, 11, kur[1])     # suit shoulders
    c.vline(18, 8, 11, red[4])        # red tie
    c.hline(11, 26, 11, cwh[4])       # studio anchor desk

    # Right Live Gate Alert Radar Map Inset (x=28..53, y=3..12)
    c.rect(28, 3, 53, 12, ink[0])
    c.vline(28, 3, 12, whi[5])
    # City grid & pulsing crimson S-Rank Red Gate vortex icon!
    c.hline(29, 52, 7, nav[2])
    c.vline(41, 3, 12, nav[2])
    c.ellipse(41.0, 7.5, 3.5, 3.0, red[3])
    c.ellipse_ring(41.0, 7.5, 5.0, 3.8, red[4], steps=24)
    c.rect(40, 7, 42, 8, whi[6])
    c.hline(30, 34, 4, red[4])        # "LIVE" badge

    # Bottom Breaking News Ticker Crawl Bar (x=10..53, y=13..15)
    c.rect(10, 13, 53, 15, red[3])
    c.rect(10, 13, 17, 15, org[5])    # yellow "ALERT" tag
    c.hline(19, 32, 14, whi[6])
    c.hline(35, 44, 14, whi[6])
    c.hline(47, 51, 14, gls[6])

    # Brushed Aluminum Center TV Pedestal Neck (x=28..35, y=16..19)
    c.rect(29, 16, 34, 18, stl[4])
    c.hline(26, 37, 18, ibu[6])

    # --- 2) Minimalist Walnut & Dark-Steel Media Console (x=3..60, y=17..29) ---
    c.chamfer_rect(3, 17, 60, 28, 1, dwd[0])
    # 4px deep 3/4 Walnut Top Deck (y=17..20)
    c.rect(4, 17, 59, 20, ced[4])
    c.hline(4, 59, 17, ced[5])
    # Re-stamp TV stand base & Sleek Black Soundbar sitting in front of TV!
    c.rect(19, 18, 44, 20, kur[1])
    c.hline(20, 43, 19, stl[4])
    c.px(31, 19, gls[6])              # soundbar cyan status dot
    # Game controller / remote on left top
    c.rect(9, 18, 12, 19, kur[2])
    c.px(11, 18, tel[5])

    c.hline(4, 59, 21, cha[6])        # crisp front console edge
    # Front Media Cabinet Doors & Center Open AV Receiver Slot (y=22..27)
    c.rect(4, 22, 59, 27, dwd[2])
    c.rect(5, 23, 21, 26, ced[2])
    c.rect(42, 23, 58, 26, ced[2])
    c.rect(23, 23, 40, 26, kur[0])    # center media bay
    c.hline(25, 31, 24, gls[5])
    c.px(38, 24, tel[5])
    # Short angled dark-steel legs (y=28..29)
    c.rect(6, 28, 8, 29, kur[2])
    c.rect(55, 28, 57, 29, kur[2])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-lng-plt (2x3 = 32x48, Class A)
# Modern white ceramic planter holding a lush clustered broad-leaf plant.
# STRICT RULE: Irregular clustered multi-lobed leaf puffs (NO smooth lollipop ellipses!).
# ---------------------------------------------------------------------------
def make_lng_plt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cwh, whi, stl = R["coolwhite"], R["white"], R["steel"]
    sol, wod, cha = R["soil"], R["wood"], R["cha"]
    fol, grn, asp = R["foliage"], R["green"], R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.0, 44.5, 10.5, 2.5, asp[0])
    c.hline(8, 24, 47, asp[1])

    # --- 1) Modern White Ceramic Planter on Walnut Stand Legs (x=7..24, y=29..45) ---
    # Short modern walnut stand legs at bottom corners (y=42..45)
    c.rect(8, 42, 10, 45, wod[2])
    c.px(8, 43, cha[5])
    c.rect(21, 42, 23, 45, wod[1])
    c.hline(10, 21, 43, wod[2])

    # Tapered Cool-White Ceramic Pot Body (x=7..24, y=30..43)
    for y in range(31, 43):
        taper = 1 if y >= 39 else 0
        x0, x1 = 7 + taper, 24 - taper
        c.hline(x0, x1, y, cwh[0])
        for x in range(x0 + 1, x1):
            if x <= 11:
                col = whi[6] if x in (9, 10) else cwh[5]
            elif x <= 17:
                col = cwh[4]
            elif x <= 21:
                col = cwh[3]
            else:
                col = cwh[2]
            c.px(x, y, col)
    c.hline(9, 22, 42, cwh[1])

    # 3/4 Open Ceramic Planter Rim & Rich Dark Soil Bed (y=28..32)
    c.ellipse(15.5, 30.5, 8.6, 2.6, cwh[1])
    c.ellipse(15.5, 30.5, 7.8, 2.0, whi[6])
    c.ellipse(15.5, 30.6, 6.6, 1.5, sol[1])
    c.hline(11, 19, 30, sol[2])
    c.px(13, 31, sol[3])
    c.px(17, 30, sol[0])

    # --- 2) Woody Branching Stems rising out of Soil (y=17..30) ---
    c.line(15, 30, 12, 19, wod[3])
    c.line(16, 30, 16, 15, wod[2])
    c.line(17, 30, 21, 21, wod[1])
    c.line(15, 23, 9, 15, wod[3])
    c.line(16, 21, 23, 14, wod[2])

    # --- 3) Irregular Clustered Multi-Lobed Broad-Leaf Canopy (y=3..30) ---
    # Helper to stamp irregular notched hand-crafted broad-leaf clusters (zero circles!)
    def stamp_leaf_cluster(ox: int, oy: int, rows: list[str], pal_map: dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in pal_map:
                    c.px(ox + dx, oy + dy, pal_map[ch])

    pm = {
        "0": fol[0],  # deepest interior shadow recess
        "1": fol[1],  # dark cool under-leaf
        "2": fol[2],  # deep emerald shade
        "3": fol[3],  # mid-dark leaf blade
        "4": fol[4],  # rich mid-emerald
        "5": fol[5],  # sunlit top-left leaf puff
        "6": fol[6],  # bright specular leaf tip
        "g": grn[3],  # warm secondary chlorophyll midtone
        "G": grn[4],  # bright young shoot highlight
    }

    # Back-layer deep shadow foliage pockets (creates organic depth & gaps between lobes)
    stamp_leaf_cluster(5, 7, [
        "....112...122....",
        "..112201.12211...",
        ".12000110012201..",
        "..10011000010011.",
        ".120000100001120.",
        "..110011.100011..",
    ], pm)

    # Cluster 1 (Upper-Left Sunlit Crown Puff, x=5..15, y=4..12)
    stamp_leaf_cluster(5, 4, [
        "...5665...",
        ".5665543..",
        "56554.443.",
        "554433321.",
        ".4432.210.",
        "..321..1..",
    ], pm)

    # Cluster 2 (Top Apex Multi-Notched Shoot, x=12..22, y=2..10)
    stamp_leaf_cluster(12, 2, [
        "....6G5...",
        "..566544..",
        ".56544.32.",
        ".54433321.",
        "..3320121.",
        "...210.1..",
    ], pm)

    # Cluster 3 (Upper-Right Angled Broad Blade, x=18..28, y=6..14)
    stamp_leaf_cluster(18, 6, [
        "...5543...",
        ".45544321.",
        "45443.3210",
        "343322210.",
        ".22110.10.",
    ], pm)

    # Cluster 4 (Far-Left Drooping Notched Monstera Lobe, x=2..12, y=12..21)
    stamp_leaf_cluster(2, 12, [
        "..56543...",
        ".5654.432.",
        "564433321.",
        "5443.3210.",
        ".4332210..",
        "..3210....",
    ], pm)

    # Cluster 5 (Center-Left Lush Sunlit Heart Leaf, x=9..19, y=11..19)
    stamp_leaf_cluster(9, 11, [
        "..56G65...",
        ".5665543..",
        "565g44332.",
        "45443.321.",
        ".3432210..",
        "..2210....",
    ], pm)

    # Cluster 6 (Far-Right Mid-Height Broad Lobe, x=19..29, y=13..22)
    stamp_leaf_cluster(19, 13, [
        "..45543...",
        ".45443321.",
        "34432.2210",
        "233221210.",
        ".1221100..",
        "...110....",
    ], pm)

    # Cluster 7 (Lower-Left Overhanging Leaf Tuft above Pot Rim, x=4..14, y=21..29)
    stamp_leaf_cluster(4, 21, [
        "..55443...",
        ".5544321..",
        "4543.3210.",
        ".4332210..",
        "..32110...",
    ], pm)

    # Cluster 8 (Center-Front Overlapping Broad Leaf draping over Rim, x=11..21, y=19..28)
    stamp_leaf_cluster(11, 19, [
        "..56543...",
        ".55g4432..",
        "454433221.",
        ".3432.210.",
        "..232110..",
        "...210....",
    ], pm)

    # Cluster 9 (Lower-Right Shade Leaf Cluster, x=18..27, y=21..29)
    stamp_leaf_cluster(18, 21, [
        "..44332...",
        ".34432210.",
        "23322.110.",
        ".1221100..",
        "...110....",
    ], pm)

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-lng-tbl (2x2 = 32x32, Class C)
# Round marble-top bistro table with two coffee mugs and tablet.
# ---------------------------------------------------------------------------
def make_lng_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, dwd = R["coolwhite"], R["white"], R["darkwood"]
    gls, blu, org, asp = R["glass"], R["blue"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 9.5, 2.5, asp[0])

    # --- 1) Weighted Circular Brushed-Steel Base & Central Column (y=19..29) ---
    c.ellipse(15.5, 27.0, 8.0, 2.6, kur[0])
    c.ellipse(15.5, 26.5, 7.0, 2.0, stl[4])
    c.hline(11, 20, 26, ibu[6])
    # Central chrome pedestal column
    c.rect(14, 18, 17, 26, kur[1])
    c.vline(15, 19, 26, ibu[6])
    c.vline(16, 19, 26, stl[3])

    # --- 2) Round 3/4 Cool-White Carrara Marble Tabletop (cx=15.5, cy=12.0) ---
    # 2px Front Slab Thickness & Rim Shadow (y=13..19)
    c.ellipse(15.5, 13.5, 12.5, 6.6, kur[1])
    c.ellipse(15.5, 13.0, 12.2, 6.3, cwh[2])
    # Main 3/4 Sunlit Marble Top Surface
    c.ellipse(15.5, 11.8, 12.0, 6.0, cwh[5])
    c.ellipse(14.5, 11.0, 9.5, 4.5, whi[6])
    # Subtle natural Carrara grey marble veins across tabletop
    c.line(8, 12, 13, 9, cwh[3])
    c.line(18, 14, 24, 11, cwh[3])
    c.line(13, 15, 17, 13, cwh[4])

    # --- 3) Props on Table: Two Ceramic Coffee Mugs & Glowing Tablet ---
    # Left Mug (x=8..11, y=8..11)
    c.rect(8, 9, 10, 11, org[4])
    c.hline(8, 10, 8, whi[6])
    c.px(9, 8, dwd[2])               # dark espresso surface
    c.px(11, 10, org[5])             # mug handle

    # Right Mug (x=20..23, y=10..13)
    c.rect(20, 11, 22, 13, blu[4])
    c.hline(20, 22, 10, whi[6])
    c.px(21, 10, dwd[2])
    c.px(23, 12, blu[5])

    # Glowing Hunter Quest Tablet resting flat in front-center (x=12..18, y=12..15)
    c.rect(12, 12, 18, 15, kur[1])
    c.rect(13, 13, 17, 14, gls[5])
    c.px(14, 13, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-lng-rug (4x2 = 64x32, Class D, decal=true)
# Flat soft-slate geometric lounge carpet decal (low-contrast calm walkable).
# ---------------------------------------------------------------------------
def make_lng_rug() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    pav, til, lan, stn = R["pavement"], R["tile"], R["lane"], R["stone"]

    # Flat woven lounge carpet with calm low-dL Bauhaus geometric blocks (x=2..61, y=4..27)
    # Left & Right subtle woven fringe ticks
    for fy in range(6, 26, 2):
        c.px(1, fy, lan[2])
        c.px(62, fy, lan[2])

    c.rect(2, 4, 61, 27, pav[2])
    c.rect(3, 5, 60, 26, pav[3])
    c.frame(3, 5, 60, 26, lan[2])

    # Soft muted-slate & blue-grey geometric Bauhaus panels (strictly close lightness steps!)
    c.rect(5, 7, 24, 16, til[3])
    c.rect(25, 7, 42, 13, lan[3])
    c.rect(43, 7, 58, 24, pav[4])
    c.rect(5, 17, 18, 24, stn[3])
    c.rect(19, 14, 42, 24, til[4])
    c.rect(28, 17, 38, 22, lan[2])

    # Clean stitched divider lines in calm mid-tone
    c.vline(24, 7, 16, pav[2])
    c.vline(42, 7, 24, pav[2])
    c.hline(5, 24, 16, pav[2])
    c.hline(25, 42, 13, pav[2])

    # Subtle 2px woven wool texture flecks
    for y in range(8, 24, 3):
        for x in range(7, 57, 6):
            c.hline(x, x + 1, y, lan[3] if ((x + y) % 2 == 0) else pav[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-lng-bar", 4, 2, "Class B", make_lng_bar),
    ("hg-w01-lng-sof", 4, 3, "Class A", make_lng_sof),
    ("hg-w01-lng-pol", 4, 3, "Class A", make_lng_pol),
    ("hg-w01-lng-vnd", 2, 3, "Class A", make_lng_vnd),
    ("hg-w01-lng-bed", 3, 3, "Class A", make_lng_bed),
    ("hg-w01-lng-lck", 2, 3, "Class A", make_lng_lck),
    ("hg-w01-lng-tv", 4, 2, "Class B", make_lng_tv),
    ("hg-w01-lng-plt", 2, 3, "Class A", make_lng_plt),
    ("hg-w01-lng-tbl", 2, 2, "Class C", make_lng_tbl),
    ("hg-w01-lng-rug", 4, 2, "Class D (decal)", make_lng_rug),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG01 Hunter Association & Guild HQ - Batch hg01_b09 Guild Lounge, Cafe & Dorm (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 75, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
