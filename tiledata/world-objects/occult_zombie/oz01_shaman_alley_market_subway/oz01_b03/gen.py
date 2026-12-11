#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b03.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b03
Title: 한국 24시 편의점·약탈된 마트·자판기 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult / urban zombie apocalypse RPG top-down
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w01-cvs-shelf — 48x32px (3x2, Class A)
# 절반쯤 털린 편의점 라면·과자 진열대 — Disheveled convenience store gondola
# with scattered cup noodles and empty gaps.
# ---------------------------------------------------------------------------
def make_cvs_shelf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    blu = R["blue"]
    grn = R["green"]
    pnk = R["pink"]
    tel = R["teal"]
    cha = R["cha"]
    mpl = R["maple"]

    # Ground contact shadow
    c.rect(3, 28, 44, 30, kur[0])
    c.hline(4, 43, 30, ink[0])
    c.px(2, 29, kur[0])
    c.px(45, 29, kur[0])

    # Main gondola outer silhouette (x=3..44, y=3..28)
    c.rect(3, 3, 44, 28, ink[0])
    c.px(3, 3, None)
    c.px(44, 3, None)

    # --- 3/4 Top Horizontal Cap Plane (y=4..8, x=4..43) ---
    c.rect(4, 4, 43, 8, cwh[3])
    c.hline(4, 43, 4, wht[5])       # top-left bright rim
    c.hline(4, 30, 5, cwh[4])
    c.hline(4, 43, 8, stl[2])       # front bevel under top cap
    # Convenience store brand header trim along front edge of top cap (y=7)
    c.hline(4, 23, 7, tel[3])
    c.hline(24, 43, 7, blu[3])
    c.px(11, 7, tel[4])
    c.px(12, 7, tel[4])
    c.px(32, 7, blu[4])

    # Top-shelf overstock clutter: tilted cardboard ramyeon carton + 2 cup noodles
    # Small ripped cardboard box on left top (x=6..14, y=1..6)
    c.rect(6, 1, 14, 6, ink[0])
    c.rect(7, 2, 13, 3, cha[6])     # box top plane
    c.rect(7, 4, 13, 5, cha[4])     # box front face
    c.hline(8, 12, 4, red[3])       # red ramyeon brand stripe on box
    c.px(10, 5, wht[5])
    # Two spare cup noodles perched on right top (x=33..39, y=2..6)
    for cx0, col_cup in ((33, red[3]), (37, blu[3])):
        c.rect(cx0, 2, cx0 + 2, 6, ink[0])
        c.hline(cx0, cx0 + 2, 2, wht[5])
        c.hline(cx0, cx0 + 2, 3, col_cup)
        c.hline(cx0, cx0 + 2, 4, wht[4])
        c.hline(cx0, cx0 + 2, 5, col_cup)

    # --- Upright Steel Frame Posts (left x=4, center x=23..24, right x=43) ---
    for px0 in (4, 23, 24, 43):
        c.vline(px0, 8, 27, stl[2] if px0 in (4, 23) else stl[1])
    c.vline(4, 9, 25, stl[4])
    c.vline(23, 9, 25, stl[3])

    # --- Dark Perforated Pegboard Backing inside Left (5..22) & Right (25..42) Bays ---
    for bx0, bx1 in ((5, 22), (25, 42)):
        c.rect(bx0, 9, bx1, 26, kur[1])
        for py in range(10, 26, 2):
            for px_h in range(bx0 + 1, bx1, 3):
                c.px(px_h, py, ink[0])

    # --- Shelf Tiers (y=14..15, y=20..21, bottom base deck y=26..27) ---
    for sy in (14, 20, 26):
        # Left bay shelf
        c.hline(5, 22, sy, cwh[3])      # 3/4 shelf top surface
        c.hline(5, 22, sy + 1, stl[2])  # front price-rail lip
        # Right bay shelf (middle right shelf slightly sagging/askew at right end!)
        if sy == 20:
            c.hline(25, 36, sy, cwh[3])
            c.hline(25, 36, sy + 1, stl[2])
            c.hline(37, 42, sy + 1, cwh[2])
            c.hline(37, 42, sy + 2, stl[1])
        else:
            c.hline(25, 42, sy, cwh[3])
            c.hline(25, 42, sy + 1, stl[2])

    # Yellow & red promo price tags clipped onto shelf rails
    for tx, ty, tcol in (
        (7, 15, yel[4]), (8, 15, yel[4]), (16, 15, red[4]),
        (10, 21, yel[4]), (19, 21, wht[4]),
        (27, 15, yel[4]), (35, 15, yel[4]), (36, 15, red[3]),
        (29, 21, yel[4]), (40, 22, yel[3]),
    ):
        c.px(tx, ty, tcol)

    # --- Looted Merchandise & Empty Gaps ---
    # Bay 1, Tier 1 (y=9..13, x=5..22): Shin-cup noodles + knocked-over cup + looted gap
    # Upright spicy red cups (x=6..8, 9..11)
    for cx0, body_c in ((6, red[3]), (9, aka[4])):
        c.hline(cx0, cx0 + 1, 10, wht[5])  # foil lid
        c.rect(cx0, 11, cx0 + 1, 13, body_c)
        c.px(cx0, 12, wht[4])
    # Tipped sideways cup at x=12..15, y=12..13
    c.rect(12, 12, 14, 13, red[3])
    c.vline(15, 12, 13, wht[5])
    # Empty gap x=16..19, single blue mild cup at x=20..21
    c.hline(20, 21, 10, wht[5])
    c.rect(20, 11, 21, 13, blu[3])
    c.px(20, 12, yel[4])

    # Bay 1, Tier 2 (y=16..19, x=5..22): Heavily looted! Dried blood smudge + 1 crooked yellow snack bag
    c.px(8, 17, mpl[1])
    c.px(9, 17, mpl[2])
    c.px(9, 18, mpl[1])
    # Crooked yellow honey-butter chip bag at x=14..17, y=16..19
    c.rect(14, 16, 16, 19, yel[4])
    c.px(14, 16, yel[5])
    c.px(15, 18, cha[4])
    c.vline(17, 17, 19, yel[2])

    # Bay 1, Tier 3 (y=22..25, x=5..22): Big 5-pack ramyeon bundle + gap + fallen bottle
    c.rect(6, 22, 11, 25, red[2])
    c.rect(6, 22, 10, 24, red[3])
    c.hline(7, 9, 23, yel[4])
    c.px(8, 24, wht[5])
    # Toppled dark green bottle on bottom right of bay 1
    c.hline(17, 20, 25, grn[3])
    c.px(21, 25, wht[4])

    # Bay 2, Tier 1 (y=9..13, x=25..42): Snack bags (green & pink) on left, wide empty looted gap on right
    c.rect(26, 9, 28, 13, grn[3])
    c.px(26, 9, grn[4])
    c.px(27, 11, wht[5])
    c.rect(30, 10, 32, 13, pnk[3])
    c.px(30, 10, pnk[4])
    c.px(31, 12, wht[5])
    # Single lone snack box far right (x=40..41)
    c.rect(40, 10, 41, 13, cha[5])
    c.px(40, 11, red[3])

    # Bay 2, Tier 2 (y=16..20, x=25..42): Scattered cup noodles & fallen box on sagging shelf
    c.hline(27, 28, 17, wht[5])
    c.rect(27, 18, 28, 19, red[3])
    c.rect(32, 18, 35, 19, aka[5])
    c.px(33, 18, wht[5])

    # Bay 2, Tier 3 (y=22..25, x=25..42): Half-ripped cardboard snack carton + empty right
    c.rect(26, 22, 31, 25, cha[4])
    c.hline(26, 30, 22, cha[6])
    c.px(28, 24, blu[3])

    # Bottom scuffed kickplate (y=27..28)
    c.hline(4, 43, 27, kur[2])
    c.hline(11, 16, 27, stl[1])

    # Scattered fallen cup noodles & snack wrapper on floor in front of gondola (y=28..31)
    # Fallen red ramyeon cup (x=13..16, y=28..30)
    c.rect(13, 28, 16, 30, ink[0])
    c.px(14, 29, red[3])
    c.px(15, 29, wht[5])
    # Crushed pink chip bag on floor (x=31..35, y=28..30)
    c.rect(31, 28, 35, 30, ink[0])
    c.hline(32, 34, 29, pnk[4])
    c.px(33, 29, wht[5])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-cvs-frid — 48x48px (3x3, Class A)
# 불 꺼지고 금 간 유리문 음료 냉장고 — Dimly flickering cracked glass convenience
# cooler with tipped bottles inside.
# ---------------------------------------------------------------------------
def make_cvs_frid() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    yel = R["yellow"]
    mpl = R["maple"]
    ibu = R["ibushi"]

    # Ground contact shadow + dark leaked coolant/beverage puddle on right front
    c.rect(4, 43, 43, 46, kur[0])
    c.px(3, 44, kur[0])
    c.px(44, 44, kur[0])
    c.ellipse(34.5, 45.2, 6.5, 1.8, gls[0])
    c.hline(31, 38, 45, gls[1])
    c.px(33, 45, gls[3])

    # Main upright cooler cabinet silhouette (x=4..43, y=2..44)
    c.rect(4, 2, 43, 44, ink[0])
    c.px(4, 2, None)
    c.px(43, 2, None)

    # --- 3/4 Top Roof Plane (y=3..9, x=5..42) ---
    c.rect(5, 3, 42, 9, cwh[2])
    c.hline(5, 42, 3, cwh[4])       # top-left bright rim
    c.hline(5, 28, 4, cwh[3])
    c.hline(5, 42, 9, stl[2])       # front roof step
    # Rooftop condenser fan housing & vent grille (x=8..23, y=3..7)
    c.rect(8, 3, 23, 7, ibu[1])
    c.rect(9, 4, 22, 6, ibu[3])
    c.hline(9, 22, 4, ibu[5])
    for vx in range(10, 22, 2):
        c.vline(vx, 5, 6, kur[1])
    # Dusty grime / cables on right roof
    c.hline(27, 37, 6, stl[3])
    c.px(35, 5, kur[2])
    c.px(36, 5, kur[2])

    # --- Upper Brand Canopy Header (y=10..14, x=5..42) ---
    c.rect(5, 10, 42, 14, stl[1])
    # Left side dead/burned-out fluorescent sign (x=6..23, y=11..13)
    c.rect(6, 11, 23, 13, gls[1])
    c.hline(7, 13, 12, gls[2])
    # Right side dimly flickering cold cyan-teal sign tube (x=24..41, y=11..13)
    c.rect(24, 11, 41, 13, gls[3])
    c.hline(26, 37, 12, tel[4])
    c.hline(28, 33, 12, gls[6])
    c.px(39, 12, gls[1])            # dead dark flicker spot at corner

    # --- Insulated White/Steel Front Frame around Double Glass Doors (y=15..38) ---
    c.rect(5, 15, 42, 38, cwh[2])
    c.vline(5, 15, 38, cwh[4])      # left lit pillar
    c.vline(42, 15, 38, stl[2])     # right shaded pillar
    c.vline(23, 15, 38, stl[1])     # center mullion divider
    c.vline(24, 15, 38, cwh[3])

    # --- Left Glass Door (x=7..22, y=16..37): Power OFF dark interior ---
    c.rect(7, 16, 22, 37, ink[0])
    c.rect(8, 17, 21, 36, gls[0])
    # 3 interior wire shelves (y=22, 28, 34)
    for sy in (22, 28, 34):
        c.hline(8, 21, sy, stl[2])
    # Dimly visible remaining drinks inside dark left cooler:
    # Top shelf (y=18..21): banana milk jugs + cola can + gap
    c.rect(9, 19, 10, 21, yel[3])
    c.px(9, 19, yel[4])
    c.rect(12, 18, 13, 21, red[2])
    c.px(12, 19, wht[3])
    c.hline(17, 20, 21, blu[2])     # tipped blue can
    # Mid shelf (y=23..27): green soju bottles (2 upright, 1 tipped!)
    c.rect(9, 24, 10, 27, grn[2])
    c.px(9, 23, grn[3])
    c.rect(12, 24, 13, 27, grn[2])
    c.px(12, 25, wht[3])
    c.hline(15, 19, 27, grn[2])     # fallen green bottle
    # Bottom shelf (y=29..33): large dark PET bottle
    c.rect(16, 30, 18, 33, blu[2])
    c.px(17, 29, wht[3])
    # Subtle glass reflection + bloody hand smudge on left glass
    c.line(9, 18, 13, 26, gls[2])
    c.px(15, 24, mpl[1])
    c.px(16, 24, mpl[2])
    c.px(16, 25, mpl[1])
    c.px(15, 26, mpl[0])

    # --- Right Glass Door (x=25..40, y=16..37): Dimly flickering & CRACKED! ---
    c.rect(25, 16, 40, 37, ink[0])
    c.rect(26, 17, 39, 36, gls[1])
    # Flickering vertical cold LED strip along inner mullion (x=26)
    c.vline(26, 18, 35, tel[3])
    c.vline(27, 19, 33, gls[3])
    for sy in (22, 28, 34):
        c.hline(26, 39, sy, stl[3])
    # Tipped & sparse bottles bathed in cold cyan-blue flicker
    c.hline(28, 32, 21, tel[4])     # fallen mint can
    c.rect(35, 18, 36, 21, blu[3])  # upright ion drink
    c.px(35, 19, wht[4])
    c.hline(29, 33, 27, red[3])     # tipped cola bottle
    c.rect(36, 30, 37, 33, grn[3])  # lone soju bottle on bottom
    # Spiderweb Glass Crack radiating from impact point (33, 25)!
    c.px(33, 25, ink[0])
    c.px(34, 25, ink[0])
    c.px(33, 26, ink[0])
    c.line(33, 24, 28, 18, gls[6])
    c.line(34, 25, 39, 20, gls[5])
    c.line(34, 26, 38, 33, gls[6])
    c.line(32, 26, 27, 31, gls[5])
    c.line(33, 24, 34, 18, gls[4])
    c.px(32, 24, wht[6])

    # Door Handles (x=21, 26 at y=24..29)
    c.vline(21, 24, 29, stl[5])
    c.vline(25, 24, 29, stl[5])

    # --- Lower Louvered Compressor Base Grille (y=39..43, x=5..42) ---
    c.rect(5, 39, 42, 43, kur[1])
    for gy in (40, 42):
        c.hline(7, 22, gy, stl[2])
        c.hline(25, 40, gy, stl[1])
    # Rust / dirt stain near bottom corner + power status LED dead/red
    c.px(7, 39, red[3])
    c.rect(38, 41, 41, 43, mpl[0])

    # Rolled green glass bottle on floor in front-left (x=10..14, y=44..45)
    c.rect(10, 44, 14, 45, ink[0])
    c.hline(11, 13, 44, grn[3])
    c.px(14, 44, wht[4])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-cvs-cash — 48x32px (3x2, Class A)
# 편의점 계산대·POS 단말기·담배 진열장 — Cluttered checkout counter with
# glowing register screen, scanner, and barrier.
# ---------------------------------------------------------------------------
def make_cvs_cash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    kin = R["kinari"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]
    pnk = R["pink"]
    org = R["orange"]
    mpl = R["maple"]

    # Ground contact shadow
    c.rect(3, 28, 44, 30, kur[0])
    c.px(2, 29, kur[0])
    c.px(45, 29, kur[0])

    # --- Main Checkout Counter Cabinet (x=3..44, y=10..28) ---
    c.rect(3, 10, 44, 28, ink[0])
    # 3/4 Countertop Horizontal Plane (y=11..16, x=4..43)
    c.rect(4, 11, 43, 15, kin[4])
    c.hline(4, 43, 11, wht[5])      # crisp top-left counter edge
    c.hline(4, 30, 12, kin[5])
    c.hline(4, 43, 16, stl[3])      # front bullnose trim
    # Front Vertical Panel of CVS Counter (y=17..27, x=4..43)
    c.rect(4, 17, 43, 25, cwh[3])
    c.vline(4, 17, 25, cwh[4])
    c.vline(43, 17, 25, cwh[1])
    c.vline(24, 17, 25, stl[2])     # cabinet panel seam
    # Iconic Korean 24h Convenience Store Dual Brand Stripes (y=18..20: teal + blue!)
    c.hline(4, 43, 18, tel[3])
    c.hline(4, 23, 18, tel[4])
    c.hline(4, 43, 19, wht[5])
    c.hline(4, 43, 20, blu[3])
    c.hline(4, 23, 20, blu[4])
    # Dark kick-plate along bottom (y=26..27)
    c.rect(4, 26, 43, 27, kur[1])

    # Front-mounted impulse gum/candy wire rack (x=6..15, y=21..26)
    c.rect(6, 21, 15, 26, ink[0])
    c.rect(7, 22, 14, 25, kur[2])
    c.px(7, 22, pnk[4])
    c.px(8, 22, pnk[3])
    c.px(10, 22, yel[4])
    c.px(11, 22, yel[5])
    c.px(13, 22, grn[4])
    c.px(7, 24, org[4])
    c.px(8, 24, org[5])
    c.px(12, 24, blu[4])
    c.hline(7, 14, 23, stl[4])      # wire lip
    c.hline(7, 14, 25, stl[3])

    # Blood/grime splatter on right front panel (x=31..35, y=22..25)
    c.px(32, 22, mpl[2])
    c.px(33, 22, mpl[1])
    c.px(33, 23, mpl[2])
    c.px(34, 24, mpl[1])
    c.px(32, 24, mpl[0])

    # --- Left Countertop: Mini Cigarette / Tobacco Display Case (x=5..16, y=2..14) ---
    c.rect(5, 2, 16, 14, ink[0])
    # 3/4 top cap of cigarette case (y=3..4)
    c.rect(6, 3, 15, 4, kur[3])
    c.hline(6, 14, 3, stl[4])
    # Dark interior shelves with colorful Korean cigarette packs & looted gaps (y=5..13)
    c.rect(6, 5, 15, 13, kur[1])
    c.hline(6, 15, 9, stl[3])       # mid shelf
    # Upper row packs (y=6..8)
    c.rect(7, 6, 8, 8, blu[4])
    c.px(7, 6, wht[5])
    c.rect(10, 6, 11, 8, wht[5])
    c.px(10, 7, red[3])
    c.rect(13, 6, 14, 8, grn[4])    # menthol pack
    # Lower row packs (y=10..12) - half empty
    c.rect(7, 10, 8, 12, yel[4])
    c.rect(12, 10, 13, 12, blu[3])
    # Acrylic sheen across tobacco case front
    c.line(7, 5, 10, 11, gls[4])

    # --- Center Countertop: Popped Cash Drawer + Glowing POS Screen + Scanner ---
    # Cash register base (x=19..30, y=10..15) + popped-open cash drawer front (y=15..17)
    c.rect(19, 10, 30, 15, ink[0])
    c.rect(20, 11, 29, 14, kur[2])
    # Popped drawer sticking out forward over counter lip (x=20..29, y=14..17)
    c.rect(20, 14, 29, 17, ink[0])
    c.rect(21, 15, 28, 16, kur[1])
    c.px(22, 15, grn[4])            # 10,000-won green bill peeking out!
    c.px(23, 15, grn[5])
    c.px(26, 15, yel[4])            # 50,000-won yellow bill corner
    c.hline(21, 28, 16, stl[3])     # drawer front face

    # Tilted POS Monitor facing customer/clerk (x=20..29, y=3..11)
    c.rect(20, 3, 29, 11, ink[0])
    c.hline(21, 28, 3, kur[4])      # top bezel edge
    # Glowing cyan-teal POS screen (x=21..28, y=4..9)
    c.rect(21, 4, 28, 9, gls[2])
    c.rect(22, 5, 27, 8, tel[4])
    c.hline(22, 25, 5, gls[6])      # bright UI header bar
    c.hline(22, 26, 7, tel[5])
    c.px(27, 8, red[4])             # blinking red POS alert button

    # Card signature pad (x=17..18, y=12..14) & Barcode scanner with red laser (x=31..33, y=11..14)
    c.rect(17, 12, 18, 14, kur[1])
    c.px(17, 13, blu[4])
    c.rect(31, 11, 33, 13, kur[2])
    c.px(32, 11, stl[4])
    c.px(31, 14, red[4])            # tiny active red laser dot on counter!

    # --- Right Countertop: Cracked Acrylic Droplet Shield + Spilled Receipts (x=35..42, y=3..14) ---
    # Side vertical support posts of acrylic shield
    c.vline(35, 4, 14, stl[3])
    c.vline(42, 6, 14, stl[2])      # right top corner chipped off!
    c.hline(35, 40, 3, gls[5])      # top acrylic edge (broken after x=40)
    c.px(41, 4, gls[5])
    c.px(42, 5, gls[4])
    # Semi-clear acrylic surface highlights & diagonal crack
    c.rect(36, 4, 41, 13, gls[2])
    c.rect(37, 10, 40, 13, kin[4])  # pass-through cutout window at bottom of shield!
    c.hline(37, 40, 10, gls[5])
    c.line(36, 5, 39, 9, gls[6])
    c.line(40, 4, 38, 8, wht[5])    # crack glint

    # Crumpled receipt paper on counter & floor
    c.px(34, 13, wht[5])
    c.px(35, 14, wht[4])
    c.rect(36, 28, 39, 29, wht[5])
    c.px(38, 29, cwh[2])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-cvs-table — 48x32px (3x2, Class A)
# 편의점 야외 흰색 플라스틱 파라솔 테이블 — Iconic Korean convenience store
# outdoor plastic table with mismatched chairs and cans.
# ---------------------------------------------------------------------------
def make_cvs_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    yel = R["yellow"]
    cha = R["cha"]
    mpl = R["maple"]
    stl = R["steel"]

    # Ground contact shadows under table & 3 plastic chairs
    c.ellipse(23.5, 26.5, 10.5, 2.8, kur[0])
    c.ellipse(8.5, 25.5, 5.5, 2.2, kur[0])
    c.ellipse(39.0, 27.0, 5.5, 2.2, kur[0])

    # --- 1) Back Tucked Blue Molded Plastic Chair (x=19..28, y=2..11) ---
    c.rect(19, 2, 28, 10, ink[0])
    c.px(19, 2, None)
    c.px(28, 2, None)
    c.rect(20, 3, 27, 9, blu[3])
    c.hline(20, 27, 3, blu[5])      # curved top rim highlight
    c.hline(21, 26, 5, kur[1])      # iconic horizontal ventilation cutout in plastic backrest!
    c.hline(21, 26, 7, kur[1])

    # --- 2) Left White Molded Plastic Patio Chair facing right-front (x=3..13, y=9..26) ---
    # Backrest (x=3..8, y=9..18)
    c.rect(3, 9, 8, 18, ink[0])
    c.px(3, 9, None)
    c.rect(4, 10, 7, 17, cwh[3])
    c.hline(4, 7, 10, wht[5])
    c.vline(4, 10, 17, wht[4])
    c.hline(5, 6, 13, kur[1])       # backrest vent slot
    # 3/4 Seat pan (x=4..12, y=16..20)
    c.rect(4, 16, 12, 20, ink[0])
    c.rect(5, 17, 11, 18, wht[4])
    c.hline(5, 11, 19, cwh[2])
    # Splayed plastic legs (y=20..26)
    c.vline(4, 20, 25, ink[0])
    c.vline(5, 20, 25, cwh[2])
    c.vline(11, 20, 26, cwh[3])
    c.vline(12, 20, 26, ink[0])
    c.vline(8, 20, 24, cwh[1])

    # --- 3) Center Iconic White Molded Plastic CVS Table (x=13..34, y=8..28) ---
    # Table legs beneath top (drawn before tabletop apron so overlap is natural)
    for lx, ly1, lcol in ((15, 27, cwh[3]), (20, 25, cwh[1]), (27, 25, cwh[1]), (32, 27, cwh[2])):
        c.vline(lx - 1, 19, ly1, ink[0])
        c.vline(lx, 19, ly1, lcol)
        c.vline(lx + 1, 19, ly1, ink[0])
    # Center parasol pole stabilizer ring under table (x=21..26, y=22..23)
    c.hline(16, 31, 22, cwh[1])
    c.rect(22, 20, 25, 24, cwh[2])

    # Rounded-square 3/4 Molded White Plastic Tabletop (x=13..34, y=8..19)
    c.rect(13, 8, 34, 19, ink[0])
    # Round off the 4 corners cleanly
    for cx_c, cy_c in ((13, 8), (34, 8), (13, 19), (34, 19)):
        c.px(cx_c, cy_c, None)
    c.px(14, 9, ink[0])
    c.px(33, 9, ink[0])
    c.px(14, 18, ink[0])
    c.px(33, 18, ink[0])

    # Tabletop surface (y=9..16) + 2px front molded rim apron (y=17..18)
    c.rect(14, 9, 33, 16, wht[4])
    c.hline(15, 32, 9, wht[6])      # top-left bright plastic sheen
    c.vline(14, 10, 16, wht[5])
    c.rect(15, 10, 25, 13, wht[5])
    c.hline(14, 33, 17, cwh[3])     # molded lip bevel
    c.hline(15, 32, 18, cwh[2])     # front vertical apron

    # Center parasol umbrella hole at (23..24, 13)
    c.rect(23, 13, 24, 13, kur[1])
    c.px(22, 13, cwh[2])
    c.px(25, 13, cwh[2])

    # --- Authentic Korean CVS Late-Night Table Clutter! ---
    # 1) Upright green glass Soju bottle (x=19..20, y=7..12)
    c.rect(19, 7, 20, 12, ink[0])
    c.px(19, 7, wht[5])             # bottle cap
    c.vline(19, 8, 11, grn[4])
    c.vline(20, 8, 11, grn[2])
    c.px(19, 10, wht[5])            # Chamisul-style white label square!
    # 2) Tipped empty green soju bottle on right-back (x=26..30, y=10..11)
    c.rect(26, 10, 30, 11, grn[3])
    c.px(27, 10, grn[4])
    c.px(30, 10, wht[5])
    # 3) Blue beer can on front-left (x=16..17, y=12..15)
    c.rect(16, 12, 17, 15, blu[3])
    c.hline(16, 17, 12, stl[5])     # aluminum pull-tab top
    c.px(16, 13, blu[5])
    # 4) Half-eaten spicy red Cup Ramyeon + wooden chopsticks (x=27..30, y=13..16)
    c.rect(27, 13, 30, 16, red[3])
    c.hline(27, 30, 13, wht[5])
    c.px(28, 13, aka_or := R["aka"][5])  # orange broth inside open cup
    c.px(29, 13, aka_or)
    c.line(29, 12, 32, 14, cha[6])  # wooden chopsticks resting across rim!
    # 5) Dirty spilled broth / ash stain on white plastic top
    c.px(22, 15, mpl[2])
    c.px(23, 15, cha[5])

    # --- 4) Right Mismatched Blue Plastic Stool/Chair pushed askew (x=35..45, y=12..28) ---
    # Angled backrest on right-rear (x=40..45, y=12..21)
    c.rect(40, 12, 45, 21, ink[0])
    c.px(45, 12, None)
    c.rect(41, 13, 44, 20, blu[2])
    c.hline(41, 44, 13, blu[4])
    c.hline(42, 43, 16, kur[1])
    # Seat pan (x=35..43, y=18..22)
    c.rect(35, 18, 43, 22, ink[0])
    c.rect(36, 19, 42, 20, blu[4])
    c.hline(36, 42, 21, blu[2])
    # 4 Plastic legs (y=22..28)
    c.vline(36, 22, 27, ink[0])
    c.vline(37, 22, 27, blu[3])
    c.vline(42, 22, 28, blu[1])
    c.vline(43, 22, 28, ink[0])
    c.vline(39, 22, 25, blu[1])

    # Crushed silver/red soda can lying on pavement near (30..32, 27..28)
    c.rect(29, 27, 31, 28, ink[0])
    c.px(30, 27, red[4])
    c.px(31, 27, stl[5])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-cvs-hot — 32x32px (2x2, Class A)
# 전원 나간 호빵 찜기·전자레인지 코너 — Countertop glass bun warmer beside a
# stained microwave and hot-water dispenser.
# ---------------------------------------------------------------------------
def make_cvs_hot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    gls = R["glass"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    blu = R["blue"]
    mpl = R["maple"]
    cha = R["cha"]

    # Ground contact shadow
    c.rect(2, 28, 29, 30, kur[0])
    c.px(1, 29, kur[0])
    c.px(30, 29, kur[0])

    # --- Lower Utility Counter & Trash-Chute Cabinet (x=2..29, y=15..28) ---
    c.rect(2, 15, 29, 28, ink[0])
    # 3/4 Countertop surface strip (y=16..17)
    c.hline(3, 28, 16, kin[4])
    c.hline(3, 28, 17, stl[3])
    # Front cabinet body (y=18..27)
    c.rect(3, 18, 28, 27, cwh[2])
    c.vline(3, 18, 26, cwh[4])
    c.vline(14, 18, 26, stl[1])     # cabinet door divider
    c.hline(3, 28, 27, kur[1])      # dark toe-kick
    # Left Trash-Chute Drop Hole (overflowing cup/napkin!) (x=5..11, y=20..24)
    c.rect(5, 20, 11, 24, kur[0])
    c.frame(5, 20, 11, 24, stl[3])
    c.px(7, 21, wht[5])             # jammed paper cup rim sticking out of trash hole
    c.px(8, 21, red[3])
    c.px(9, 22, wht[4])
    # Stained ramyeon broth drips running down cabinet front (x=18..20, y=18..23)
    c.vline(19, 18, 22, cha[4])
    c.px(20, 19, aka[4])
    c.px(19, 23, mpl[1])
    c.vline(16, 21, 23, stl[4])     # cabinet door handle

    # --- 1) Left: Iconic Red-Domed Korean Glass Hoppang (호빵) Bun Steamer (x=3..11, y=2..16) ---
    c.rect(3, 3, 11, 16, ink[0])
    c.px(3, 3, None)
    c.px(11, 3, None)
    # Red stepped dome hood (y=2..5)
    c.hline(5, 9, 2, ink[0])
    c.hline(4, 10, 3, red[3])
    c.hline(5, 8, 3, red[4])        # top-left highlight
    c.rect(4, 4, 10, 5, red[2])
    c.px(6, 4, yel[5])              # tiny yellow "호빵" promo sticker badge!
    c.px(7, 4, yel[4])
    # Foggy unpowered glass chamber (x=4..10, y=6..13) with 2 tiers of pale hoppang buns!
    c.rect(4, 6, 10, 13, gls[1])
    c.vline(4, 6, 13, gls[4])       # glass cylinder left specular highlight
    c.vline(10, 6, 13, gls[2])
    # Upper rack buns (y=7..8) & Lower rack buns (y=10..11)
    for by in (8, 11):
        c.hline(5, 9, by + 1, stl[3])   # metal wire rack
        c.px(5, by, crm[5])             # round white steamed bun 1
        c.px(6, by, crm[4])
        c.px(8, by, crm[5])             # round white steamed bun 2 (or red-bean/pizza tint)
        c.px(9, by, aka[6] if by == 11 else crm[3])
    # Red base heater plinth (x=3..11, y=14..15)
    c.hline(4, 10, 14, red[3])
    c.hline(4, 10, 15, red[1])
    c.px(5, 15, kur[1])             # power switch OFF

    # --- 2) Center: Stained Convenience Store Microwave (x=12..22, y=7..16) ---
    c.rect(12, 7, 22, 16, ink[0])
    # 3/4 Top plane of microwave (y=8..9)
    c.rect(13, 8, 21, 9, crm[5])
    c.hline(13, 19, 8, wht[5])
    c.px(16, 9, cha[4])             # grease stain on top
    # Front face of microwave (y=10..15)
    c.rect(13, 10, 21, 15, crm[3])
    # Dark microwave door window with orange soup splatter inside (x=14..18, y=11..14)
    c.rect(14, 11, 18, 14, kur[0])
    c.px(15, 12, gls[3])
    c.px(16, 13, aka[4])            # exploded tteokbokki/soup stain on window
    c.px(17, 13, cha[5])
    # Control keypad strip on right (x=20..21, y=11..14)
    c.vline(20, 11, 14, kur[2])
    c.px(20, 11, gls[1])            # dead LED clock
    c.px(20, 13, crm[5])

    # --- 3) Right: Tall Hot-Water Dispenser for Cup Ramyeon (x=23..29, y=4..16) ---
    c.rect(23, 4, 29, 16, ink[0])
    # 3/4 Brushed steel top lid (y=5..6)
    c.rect(24, 5, 28, 6, stl[5])
    c.px(26, 5, kur[2])             # lid knob
    # Vertical cylindrical brushed steel boiler body (y=7..15)
    for y in range(7, 15):
        c.px(24, y, stl[5])
        c.px(25, y, cwh[3])
        c.px(26, y, cwh[2])
        c.px(27, y, stl[3])
        c.px(28, y, stl[2])
    # Water sight-glass gauge & twin red/blue hot/ambient taps
    c.vline(26, 7, 10, gls[3])
    c.px(25, 11, red[4])            # hot tap
    c.px(27, 11, blu[4])            # water tap
    # Dark recessed drip tray at bottom (y=13..15)
    c.rect(24, 13, 28, 15, kur[1])
    c.hline(25, 27, 15, stl[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-cvs-ice — 48x32px (3x2, Class A)
# 열려 있는 아이스크림 냉동고·성애 — Sliding-glass frozen chest ajar with
# frost haze and scattered wrappers.
# ---------------------------------------------------------------------------
def make_cvs_ice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    yel = R["yellow"]
    grn = R["green"]
    tel = R["teal"]
    red = R["red"]
    cha = R["cha"]
    sol = R["soil"]

    # Ground contact shadow + melted water puddle & discarded ice-cream wrappers
    c.rect(3, 27, 44, 30, kur[0])
    c.px(2, 28, kur[0])
    c.px(45, 28, kur[0])
    c.ellipse(32.0, 29.0, 5.5, 1.5, gls[1])

    # Main horizontal chest freezer body (x=3..44, y=5..27)
    c.rect(3, 5, 44, 27, ink[0])
    c.px(3, 5, None)
    c.px(44, 5, None)

    # --- Back Promo Price Signboard clipped to rear rim (x=8..16, y=2..6) ---
    c.rect(8, 2, 16, 6, ink[0])
    c.rect(9, 3, 15, 5, yel[4])
    c.hline(9, 15, 3, yel[5])
    c.px(10, 4, red[3])             # "2+1" red promo pixel glyphs!
    c.px(12, 4, red[4])
    c.px(14, 4, red[3])

    # --- 3/4 Top Collar Frame (Iconic Korean Ice-Cream Freezer Blue Plastic Bumper!) ---
    # y=6..15, x=4..43
    c.rect(4, 6, 43, 15, blu[3])
    c.hline(4, 43, 6, blu[5])       # top-left bright blue bumper highlight
    c.vline(4, 6, 15, blu[4])
    c.vline(43, 6, 15, blu[2])
    c.hline(4, 43, 15, blu[2])      # front bumper lip

    # Inner recessed freezer well (x=6..41, y=7..14)
    c.rect(6, 7, 41, 14, nav[0])

    # --- Left Half (x=6..25, y=7..14): Closed Sliding Glass Lid Thick with Frost Haze! ---
    c.rect(6, 7, 25, 14, gls[3])
    c.frame(6, 7, 25, 14, cwh[4])   # sliding lid aluminum/plastic sash
    # Crystalline white frost/rime clinging around glass perimeter & corners
    c.rect(7, 8, 12, 10, gls[5])
    c.hline(7, 15, 8, wht[5])
    c.px(8, 9, wht[6])
    c.px(10, 8, wht[6])
    c.rect(18, 11, 24, 13, gls[5])
    c.hline(20, 24, 13, wht[5])
    c.px(23, 12, wht[6])
    # Blurred colored ice-cream tubs glimpsed beneath frosted glass
    c.px(14, 10, pnk[3])
    c.px(15, 10, pnk[4])
    c.px(12, 12, grn[4])
    c.px(17, 9, yel[4])
    # Diagonal specular frost streak
    c.line(9, 13, 16, 8, gls[6])
    # Sliding handle bar at right edge of lid (x=24, y=9..12)
    c.vline(24, 9, 12, stl[2])

    # --- Right Half (x=26..41, y=7..14): SLID AJAR / OPEN FREEZER WELL! ---
    # Deep dark icy interior + frosted white inner walls + wire basket dividers
    c.rect(26, 7, 41, 14, gls[0])
    c.hline(26, 41, 7, wht[5])      # thick white frost crust along exposed back wall!
    c.hline(26, 40, 8, gls[6])
    c.vline(41, 7, 14, gls[5])      # frosted right inner wall
    # Wire divider grid inside open well (x=33)
    c.vline(33, 8, 14, stl[4])
    # Rummaged leftover ice-cream bars, Melona green bar, pink cone & frost clumps inside
    c.rect(28, 10, 30, 11, grn[4])  # melon bar
    c.px(31, 10, cha[6])            # wooden popsicle stick!
    c.rect(29, 12, 31, 13, pnk[4])  # strawberry bar
    c.rect(35, 9, 37, 11, yel[4])   # yellow vanilla tub
    c.px(36, 10, wht[5])
    c.rect(36, 12, 39, 13, cha[4])  # choco bar
    c.px(27, 13, wht[6])            # loose ice crystal clump
    c.px(39, 10, wht[6])

    # --- Front Vertical Freezer Wall (y=16..26, x=4..43) ---
    c.rect(4, 16, 43, 26, cwh[3])
    c.vline(4, 16, 26, wht[5])      # lit left edge
    c.vline(5, 16, 26, cwh[4])
    c.vline(42, 16, 26, cwh[2])
    c.vline(43, 16, 26, cwh[1])
    c.hline(4, 43, 26, stl[2])      # bottom base trim

    # Faded, scratched Korean ice-cream wave decal across front (x=7..33, y=18..23)
    c.rect(7, 18, 33, 23, wht[5])
    c.hline(7, 33, 18, blu[4])
    c.hline(7, 33, 23, blu[3])
    # Cute pixel ice-cream scoop graphic + wave
    c.rect(10, 19, 12, 21, pnk[4])
    c.px(11, 22, cha[6])
    c.rect(14, 19, 16, 21, tel[4])
    c.px(15, 22, cha[6])
    c.hline(19, 30, 20, blu[3])
    c.hline(20, 28, 21, pnk[3])
    # Dirty apocalypse scuffs & frost drip streaks over front panel
    c.vline(26, 16, 22, gls[5])     # cold condensation/frost drip beneath open right side!
    c.vline(29, 16, 20, wht[5])
    c.line(18, 18, 22, 24, sol[2])  # boot/scrape mark

    # Right-bottom compressor louver grille (x=35..41, y=19..24)
    c.rect(35, 19, 41, 24, stl[2])
    for gy in (20, 22, 24):
        c.hline(36, 40, gy, kur[1])
    c.px(36, 19, red[3])            # temperature warning LED

    # Scattered colorful ice-cream wrappers on floor (y=28..30)
    c.rect(10, 28, 13, 29, ink[0])
    c.px(11, 28, pnk[4])
    c.px(12, 28, wht[5])
    c.rect(35, 28, 38, 30, ink[0])
    c.px(36, 29, tel[4])
    c.px(37, 29, yel[4])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-cvs-vend — 32x48px (2x3, Class A)
# 기울어진 캔커피·음료 길거리 자판기 — Flickering vintage Korean beverage
# vending machine with scratched front panel.
# ---------------------------------------------------------------------------
def make_cvs_vend() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    red = R["red"]
    aka = R["aka"]
    blu = R["blue"]
    grn = R["green"]
    yel = R["yellow"]
    tel = R["teal"]
    cha = R["cha"]
    mpl = R["maple"]
    con = R["concrete"]

    # Ground contact shadow + concrete shim under left foot
    c.rect(3, 43, 28, 46, kur[0])
    c.px(2, 44, kur[0])
    c.px(29, 44, kur[0])
    # Cracked concrete block wedged under left foot causing subtle 1px lean right at top!
    c.rect(3, 42, 8, 44, ink[0])
    c.hline(4, 7, 43, con[3])

    # Subtle 1px tilt right: upper half (y=2..23) spans x=5..27; lower half (y=24..43) spans x=4..26
    c.rect(5, 2, 27, 23, ink[0])
    c.px(5, 2, None)
    c.px(27, 2, None)
    c.rect(4, 23, 26, 43, ink[0])

    # --- 3/4 Top Roof Plane (y=3..8, x=6..26) ---
    c.rect(6, 3, 26, 8, red[2])
    c.hline(6, 26, 3, red[4])       # top-left red metal highlight
    c.rect(8, 4, 24, 7, cwh[3])     # weathered painted white roof sheet
    c.hline(8, 20, 4, cwh[4])
    # Rust patches on roof
    c.rect(19, 5, 22, 6, aka[3])
    c.px(20, 5, mpl[2])
    c.hline(6, 26, 8, red[1])       # roof front lip

    # --- Upper Cabinet & Sample Can Showcase Window (y=9..23, x=6..26) ---
    c.rect(6, 9, 26, 23, red[2])
    c.vline(6, 9, 23, red[4])       # left lit red pillar
    c.vline(26, 9, 23, red[1])      # right shaded red pillar
    # Showcase window bezel (x=7..25, y=10..22)
    c.rect(7, 10, 25, 22, ink[0])
    # Left half dim/unlit (x=8..15), right half flickering warm-cyan fluorescent (x=16..24)
    c.rect(8, 11, 15, 21, gls[1])
    c.rect(16, 11, 24, 21, gls[3])
    c.hline(17, 23, 11, wht[5])     # flickering top fluorescent tube!

    # Row 1 Sample Cans (y=12..15): iconic Korean Let's-Be blue coffee, brown coffee, red cola, green cider
    c.hline(8, 24, 15, stl[3])      # upper sample shelf + button strip
    # Cans on Row 1
    c.rect(9, 12, 10, 14, blu[3])   # mild blue coffee can
    c.px(9, 13, wht[4])
    c.rect(12, 12, 13, 14, cha[5])  # rich brown coffee can
    c.hline(15, 17, 14, red[3])     # fallen sample cola can!
    c.rect(19, 12, 20, 14, grn[4])  # cider can
    c.px(19, 13, wht[5])
    c.rect(22, 12, 23, 14, yel[4])  # vitamin drink
    # Tiny glowing red/teal selection buttons along y=15
    for bx, bcol in ((9, red[4]), (12, kur[1]), (16, red[4]), (19, tel[4]), (22, tel[4])):
        c.px(bx, 15, bcol)

    # Row 2 Sample Cans (y=17..20)
    c.hline(8, 24, 20, stl[3])
    c.rect(9, 17, 10, 19, aka[4])   # warm hot-coffee can
    c.rect(12, 17, 13, 19, blu[4])
    c.rect(17, 17, 18, 19, wht[4])  # milk tea can
    c.px(17, 18, pnk := R["pink"][3])
    c.hline(20, 23, 19, cha[4])     # knocked-over can
    for bx, bcol in ((9, red[4]), (12, tel[4]), (17, red[4]), (21, kur[1])):
        c.px(bx, 20, bcol)

    # Diagonal crack/scratch across showcase acrylic
    c.line(10, 12, 15, 19, gls[5])

    # --- Lower Cabinet (shifted 1px left: x=5..25, y=24..42) ---
    c.rect(5, 24, 25, 42, red[2])
    c.vline(5, 24, 42, red[3])
    c.vline(25, 24, 42, red[0])

    # Mid Decorative White Panel (left, x=6..16, y=25..32) + Coin/Bill Control Unit (right, x=17..24, y=25..32)
    c.rect(6, 25, 16, 32, cwh[3])
    # Retro Korean beverage stripe wave (blue + teal + red)
    c.hline(6, 16, 27, blu[3])
    c.hline(6, 16, 28, tel[4])
    c.hline(6, 14, 29, red[3])
    # Deep diagonal crowbar / claw scratches gouging across front panel!
    c.line(8, 25, 14, 31, kur[1])
    c.line(9, 25, 15, 31, stl[5])
    c.line(7, 28, 11, 32, kur[1])

    # Coin/Bill Validator Panel (x=17..24, y=25..32)
    c.rect(17, 25, 24, 32, kur[1])
    c.hline(18, 20, 26, red[4])     # glowing red LED price/error readout "Err"
    c.hline(18, 21, 28, tel[4])     # glowing bill acceptor slot
    c.px(23, 27, stl[5])            # coin slot
    c.px(22, 30, stl[4])            # coin return cup

    # --- Bottom Pried Dispense Flap & Rusted Skirt (y=34..42) ---
    c.rect(7, 34, 22, 39, ink[0])
    c.rect(8, 35, 21, 38, kur[1])
    c.hline(8, 21, 35, stl[4])      # metal hinge bar
    # Crooked pried-open flap showing a jammed blue coffee can inside!
    c.hline(9, 17, 37, kur[2])
    c.px(18, 37, blu[4])
    c.px(19, 37, wht[5])

    # Rusted bottom kick-skirt (y=40..42)
    c.hline(5, 25, 41, red[1])
    c.hline(6, 13, 42, mpl[1])
    c.hline(19, 24, 42, aka[2])

    # Two spilled tin coffee cans lying on the ground in front (y=44..45)
    c.rect(10, 44, 13, 45, ink[0])
    c.px(11, 44, blu[4])
    c.px(12, 44, wht[5])
    c.rect(22, 44, 25, 45, ink[0])
    c.px(23, 44, cha[5])
    c.px(24, 44, stl[5])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-cvs-atm — 32x48px (2x3, Class A)
# 파손된 편의점 코너 현금인출기(ATM) — Damaged dark-blue bank ATM terminal
# with glitching screen and scattered receipts.
# ---------------------------------------------------------------------------
def make_cvs_atm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]
    aka = R["aka"]
    mpl = R["maple"]

    # Ground contact shadow
    c.rect(4, 43, 27, 46, kur[0])
    c.px(3, 44, kur[0])
    c.px(28, 44, kur[0])

    # Main ATM kiosk silhouette (x=4..27, y=2..43)
    c.rect(4, 2, 27, 43, ink[0])
    c.px(4, 2, None)
    c.px(27, 2, None)

    # --- 3/4 Top Hood Plane (y=3..7, x=5..26) ---
    c.rect(5, 3, 26, 7, nav[2])
    c.hline(5, 26, 3, blu[4])       # top-left bright rim
    c.hline(5, 19, 4, nav[3])
    c.hline(5, 26, 7, nav[1])

    # --- Illuminated Bank "365 / ATM" Header Signbox (y=8..12, x=5..26) ---
    c.rect(5, 8, 26, 12, blu[2])
    c.rect(6, 9, 20, 11, blu[4])    # lit left/center portion
    c.rect(21, 9, 25, 11, kur[1])   # smashed dark right corner of signbox!
    c.line(19, 9, 22, 11, gls[5])   # fracture edge
    # Crisp pixel "ATM" glyph cue on glowing blue sign (y=9..11, x=8..17)
    # 'A' (8..9), 'T' (11..13), 'M' (15..17)
    c.vline(8, 10, 11, wht[6])
    c.px(9, 9, wht[6])
    c.vline(9, 10, 11, wht[5])
    c.hline(11, 13, 9, wht[6])
    c.vline(12, 9, 11, wht[6])
    c.vline(15, 9, 11, tel[5])
    c.px(16, 10, tel[5])
    c.vline(17, 9, 11, tel[4])

    # --- Recessed Screen & Card Reader Alcove (y=13..26, x=5..26) ---
    # Dark-navy side privacy wings (x=5..6 and x=25..26)
    c.rect(5, 13, 6, 26, nav[3])
    c.vline(5, 13, 26, blu[4])
    c.rect(25, 13, 26, 26, nav[1])
    # Metallic silver recessed backplate (x=7..24, y=13..22)
    c.rect(7, 13, 24, 22, stl[2])

    # Glitching Cracked Monitor (x=8..19, y=14..21)
    c.rect(8, 14, 19, 21, ink[0])
    c.rect(9, 15, 18, 20, blu[3])   # BSOD / bank screen blue
    c.hline(9, 18, 15, red[4])      # red fatal error banner across top of screen!
    c.hline(10, 15, 17, tel[5])     # cyan glitch scanline
    c.hline(13, 18, 18, wht[5])     # static glitch bar
    c.px(10, 19, yel[4])
    c.px(11, 19, tel[4])
    # Impact crack across LCD screen
    c.line(12, 15, 17, 20, wht[6])
    c.px(15, 17, kur[0])

    # Card Slot + Receipt Printer on right of screen (x=20..24, y=14..21)
    c.rect(20, 14, 24, 21, stl[3])
    # Blinking amber/red jammed card slot (y=19)
    c.hline(21, 23, 19, kur[0])
    c.px(21, 18, aka[5])
    c.px(23, 18, red[4])
    # Receipt slot at y=15 with long unspooled white paper ribbon hanging down to y=25!
    c.hline(21, 23, 15, kur[0])
    c.rect(21, 16, 22, 22, wht[5])
    c.rect(22, 21, 23, 25, wht[6])
    c.px(22, 18, cwh[2])            # printed text dots on hanging receipt
    c.px(22, 20, cwh[2])
    c.px(23, 23, cwh[2])

    # --- 3/4 Angled Stainless Steel PIN Keypad Deck (y=23..26, x=7..24) ---
    c.rect(7, 23, 24, 26, stl[4])
    c.hline(7, 21, 23, stl[5])
    c.hline(7, 24, 26, stl[2])
    # Recessed PIN pad (x=11..17, y=24..25)
    c.rect(11, 24, 15, 25, kur[2])
    c.px(16, 24, red[4])            # Cancel key
    c.px(16, 25, yel[4])            # Clear key
    c.px(17, 25, grn[4])            # Enter key

    # --- Heavy Lower Cash Vault Safe (y=27..42, x=5..26) ---
    c.rect(5, 27, 26, 42, nav[1])
    c.vline(5, 27, 42, nav[3])
    c.vline(26, 27, 42, nav[0])
    # Vault door inset frame (x=7..24, y=28..41)
    c.frame(7, 28, 24, 41, ink[0])
    c.rect(8, 29, 23, 40, stl[1])
    c.vline(8, 29, 40, stl[3])

    # Pried Cash Dispenser Shutter (x=10..19, y=29..32) with jammed 10,000-won bill!
    c.rect(10, 29, 19, 32, kur[0])
    c.hline(10, 19, 29, stl[4])
    c.px(13, 31, grn[4])
    c.px(14, 31, grn[5])
    # Crowbar pry gouges & dent scratches around vault seam
    c.line(9, 33, 13, 36, stl[5])
    c.line(10, 34, 14, 37, kur[0])
    c.line(18, 32, 21, 35, stl[4])
    # Dark dried blood smear near lower-right vault corner
    c.rect(19, 37, 21, 39, mpl[1])
    c.px(20, 38, mpl[2])
    c.px(18, 39, mpl[0])

    # --- Scattered White Thermal Receipts on Floor around Base (y=42..46) ---
    for rx, ry in ((5, 44), (10, 45), (17, 44), (23, 45)):
        c.rect(rx, ry, rx + 2, ry + 1, ink[0])
        c.px(rx + 1, ry, wht[5])
        c.px(rx + 2, ry, cwh[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-cvs-cart — 32x32px (2x2, Class A)
# 생수·통조림 가득 실은 마트 쇼핑카트 — Steel supermarket cart packed with
# bottled water packs and emergency canned food.
# ---------------------------------------------------------------------------
def make_cvs_cart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    cha = R["cha"]
    grn = R["green"]

    # Ground contact shadow beneath 4 caster wheels
    c.ellipse(16.5, 28.0, 11.5, 2.2, kur[0])

    # --- Rear-Left Raised Push Handle & Rear Upright Struts (facing right-forward 3/4) ---
    # Rear steel struts (x=5..8, y=6..24)
    c.line(5, 7, 8, 24, ink[0])
    c.line(6, 7, 9, 24, stl[4])
    # Iconic Korean Supermarket Red Plastic Push-Handle Bar (x=3..9, y=5..8)
    c.rect(3, 5, 9, 8, ink[0])
    c.hline(4, 8, 6, red[4])
    c.hline(4, 8, 7, red[2])
    c.px(5, 6, pnk[4])              # specular plastic glint

    # --- Protruding Emergency Supplies Packed High Above Basket Rim (y=4..13, x=8..26) ---
    # 1) Left-back: Pink/Blue Shrink-Wrapped 6-Pack of 2L Bottled Spring Water (x=8..17, y=4..12)
    c.rect(8, 4, 17, 12, ink[0])
    c.px(8, 4, None)
    c.px(17, 4, None)
    # 3 visible blue bottle caps poking out on top row (y=5)
    for cap_x in (10, 13, 15):
        c.px(cap_x, 5, blu[4])
    # Clear PET bottle shoulders (y=6..7) + pink/blue shrink-wrap band (y=8..11)
    c.rect(9, 6, 16, 7, gls[5])
    c.px(10, 6, wht[6])
    c.px(13, 6, wht[6])
    c.rect(9, 8, 16, 10, pnk[3])    # iconic Korean pink shrink-wrap 2L water bundle!
    c.hline(9, 15, 8, pnk[4])
    c.hline(10, 15, 9, wht[5])      # brand stripe

    # 2) Right-front: Emergency Cardboard Carton + Stacked Yellow Tuna & Ham Tins (x=17..26, y=6..13)
    c.rect(17, 6, 26, 13, ink[0])
    c.px(26, 6, None)
    # Cardboard box flap (x=18..22, y=7..11)
    c.rect(18, 7, 22, 11, cha[5])
    c.hline(18, 22, 7, cha[7])
    c.px(20, 9, red[3])
    # Stacked yellow Dongwon-style tuna cans & blue luncheon-meat can on right (x=22..25, y=7..12)
    c.hline(23, 25, 7, stl[6])      # shiny tin lid
    c.rect(23, 8, 25, 9, yel[4])    # yellow tuna can 1
    c.hline(23, 25, 10, stl[5])
    c.rect(23, 11, 25, 12, blu[4])  # blue ham tin

    # --- Tapered 3/4 Steel Wire Shopping Basket (x=6..28, y=10..21) ---
    # Basket outer dark outline
    c.line(6, 10, 8, 21, ink[0])    # rear slanted edge
    c.line(28, 11, 26, 21, ink[0])  # front nose slanted edge
    c.hline(6, 28, 10, ink[0])
    c.hline(8, 26, 21, ink[0])

    # Top bright tubular steel basket rim + red plastic corner bumpers!
    c.hline(7, 27, 11, stl[6])
    c.hline(7, 10, 10, red[3])      # rear child-seat red plastic guard
    c.rect(26, 11, 28, 12, red[4])  # front nose red bumper!

    # Fill interior cargo visible behind wire mesh (y=12..20, x=8..26)
    for y in range(12, 21):
        x_left = 7 + (y - 10) // 5
        x_right = 27 - (y - 10) // 5
        for x in range(x_left, x_right + 1):
            # Cargo colors inside basket: water bottles left, cardboard center, cans right
            if x < 15:
                cargo = gls[4] if (x + y) % 2 == 0 else blu[3]
            elif x < 21:
                cargo = cha[4] if y < 17 else grn[3]
            else:
                cargo = yel[4] if y % 3 != 0 else red[3]
            c.px(x, y, cargo)

    # Crisp Chrome/Steel Wire Lattice Bars over the cargo!
    for wy in (14, 17, 20):
        xl = 7 + (wy - 10) // 5
        xr = 27 - (wy - 10) // 5
        c.hline(xl, xr, wy, stl[5] if wy < 20 else stl[3])
    for wx in range(9, 27, 3):
        c.vline(wx, 12, 20, stl[4] if wx < 22 else stl[5])
    # Front-right vertical corner divider separating side wall (x=8..21) and front nose wall (x=22..26)
    c.vline(22, 12, 20, stl[6])

    # --- Lower Tubular Chassis & Extra Water Pack on Bottom Rack (y=22..26) ---
    c.hline(8, 26, 24, ink[0])
    c.hline(8, 25, 23, stl[4])      # lower tubular rail
    c.vline(9, 21, 24, stl[3])
    c.vline(24, 21, 24, stl[4])
    # Extra blue water bottle pack stashed on bottom rack (x=12..20, y=22..23)
    c.rect(12, 22, 20, 23, blu[3])
    c.hline(13, 19, 22, gls[5])

    # --- Four Swivel Caster Wheels (back-left, back-right, front-left, front-right) ---
    for wx, wy in ((8, 26), (13, 25), (20, 25), (24, 26)):
        c.px(wx, wy - 1, stl[5])    # caster fork
        c.rect(wx - 1, wy, wx + 1, wy + 2, ink[0])
        c.px(wx, wy + 1, kur[3])    # wheel hub

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-cvs-mess — 48x32px (3x2, Class C, decal)
# 깨진 유리병·흘린 물품 매장 바닥(바닥) — Walkable tiled store floor scattered
# with spilled boxes, wrappers, and glass shards.
# ---------------------------------------------------------------------------
def make_cvs_mess() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    wht = R["white"]
    til = R["tile"]
    con = R["concrete"]
    gls = R["glass"]
    grn = R["green"]
    red = R["red"]
    yel = R["yellow"]
    blu = R["blue"]
    pnk = R["pink"]
    tel = R["teal"]
    cha = R["cha"]
    mpl = R["maple"]
    sol = R["soil"]

    # Organic broken linoleum store-tile patch mask (flat walkable Class C decal, ragged outer borders)
    cx_mid, cy_mid = 23.5, 15.5
    for y in range(2, 30):
        for x in range(2, 46):
            nx = (x - cx_mid) / 21.0
            ny = (y - cy_mid) / 13.2
            # Organic stepped tile-edge perturbation so patch has ragged broken-tile edges
            wobble = 0.08 * math.sin(x * 0.45 + y * 0.3) + 0.06 * math.cos(y * 0.7 - x * 0.25)
            dist = nx * nx + ny * ny + wobble
            if dist <= 0.96:
                # 8x8 Korean convenience store checkered linoleum tile grid!
                gx = x % 8
                gy = y % 8
                checker = ((x // 8) + (y // 8)) % 2
                if dist > 0.88:
                    col = til[2]    # subtle flush perimeter mortar/bevel (no tall wall!)
                elif gx == 0 or gy == 0:
                    col = til[3]    # tile grout seam
                else:
                    if checker == 0:
                        col = cwh[3] if (x * 7 + y * 11) % 13 != 0 else cwh[2]
                    else:
                        col = til[5] if (x * 5 + y * 9) % 11 != 0 else til[4]
                c.px(x, y, col)

    # Cracks across store floor tiles
    c.line(8, 7, 15, 11, til[1])
    c.line(15, 11, 18, 15, til[2])
    c.line(31, 19, 39, 24, til[1])

    # --- 1) Spilled Dark Cola / Soju & Dried Blood Puddle (center-left, x=11..24, y=11..21) ---
    c.ellipse(17.5, 16.0, 6.2, 4.0, gls[2])
    c.ellipse(16.5, 15.5, 4.5, 2.8, mpl[1])
    c.ellipse(20.0, 17.0, 3.2, 2.0, gls[3])
    c.hline(14, 17, 14, gls[5])     # wet specular sheen on puddle

    # --- 2) Shattered Green Glass Soju Bottle Neck & Sharp Glass Shards (x=12..25, y=10..23) ---
    # Broken green bottle neck + jagged base ring
    c.rect(13, 12, 16, 14, grn[2])
    c.px(13, 12, wht[5])            # bottle cap still on broken neck!
    c.px(14, 13, grn[4])
    c.px(15, 12, grn[5])
    # Scattered sharp green & clear glass shards glittering across puddle & tiles
    for sx, sy, scol in (
        (18, 12, grn[4]), (19, 12, wht[6]),
        (21, 14, gls[6]), (22, 15, grn[3]),
        (15, 18, grn[5]), (16, 19, wht[6]),
        (20, 19, gls[5]), (23, 18, grn[4]),
        (12, 16, gls[6]), (24, 13, wht[6]),
    ):
        c.px(sx, sy, scol)

    # --- 3) Flattened Spilled Cardboard Snack Carton (upper-right, x=26..37, y=7..15) ---
    c.rect(26, 8, 36, 14, cha[2])   # flat contact shadow edge
    c.rect(26, 7, 35, 13, cha[5])
    c.hline(27, 34, 8, cha[6])
    c.vline(30, 7, 13, cha[3])      # box fold crease
    c.hline(27, 29, 10, red[3])     # printed red snack logo on flattened box
    c.hline(31, 34, 10, yel[4])
    # Open torn cardboard flaps sticking out
    c.rect(36, 9, 38, 12, cha[4])
    c.rect(24, 9, 25, 11, cha[6])

    # --- 4) Tipped Cup Ramyeon & Spilled Noodle Strands (lower-left, x=6..12, y=18..23) ---
    c.rect(6, 19, 9, 22, red[3])
    c.vline(10, 19, 22, wht[5])     # open cup rim facing right
    c.px(7, 20, wht[5])
    # Spilled curly yellow noodles on tile outside the cup!
    c.px(11, 20, yel[4])
    c.px(12, 20, yel[5])
    c.px(11, 21, yel[5])
    c.px(13, 21, yel[4])

    # --- 5) Iconic Korean Triangle-Kimbap (삼각김밥) & Snack Wrappers + Boot Prints! ---
    # Dark seaweed triangle-kimbap on right-bottom (x=28..31, y=20..22)
    c.hline(28, 30, 22, kur[1])
    c.hline(28, 29, 21, kur[2])
    c.px(29, 20, kur[1])
    c.px(29, 21, red[4])            # tiny red center label strip on samgak-kimbap!
    c.px(31, 22, wht[6])            # spilled white rice grains

    # Crushed pink & teal snack wrappers + blue milk carton
    c.rect(35, 16, 38, 18, pnk[4])
    c.px(36, 17, wht[5])
    c.rect(20, 7, 22, 9, tel[4])
    c.px(21, 8, wht[5])
    c.rect(39, 12, 41, 14, blu[4])
    c.px(40, 13, wht[6])

    # Muddy zombie/survivor boot prints tracking diagonally across tiles
    for bx, by in ((10, 9), (12, 10), (24, 22), (26, 23), (33, 24), (35, 25)):
        c.px(bx, by, sol[2])
        c.px(bx + 1, by, sol[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-cvs-shelf", 3, 2, "Class A", make_cvs_shelf),
    ("oz-w01-cvs-frid", 3, 3, "Class A", make_cvs_frid),
    ("oz-w01-cvs-cash", 3, 2, "Class A", make_cvs_cash),
    ("oz-w01-cvs-table", 3, 2, "Class A", make_cvs_table),
    ("oz-w01-cvs-hot", 2, 2, "Class A", make_cvs_hot),
    ("oz-w01-cvs-ice", 3, 2, "Class A", make_cvs_ice),
    ("oz-w01-cvs-vend", 2, 3, "Class A", make_cvs_vend),
    ("oz-w01-cvs-atm", 2, 3, "Class A", make_cvs_atm),
    ("oz-w01-cvs-cart", 2, 2, "Class A", make_cvs_cart),
    ("oz-w01-cvs-mess", 3, 2, "Class C (decal)", make_cvs_mess),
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
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b03 Korean 24h CVS, Looted Mart & Vending (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
