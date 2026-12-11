#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b05.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b05
Title: 고물 시장·물물교환 노점 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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
# 1. wl-w01-mkt-stl — 64x48px (4x3, Class A)
# 천막 고철 노점대 — Tattered canvas awning stall displaying gears, circuit boards, and tins.
# ---------------------------------------------------------------------------
def make_mkt_stl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    grn = R["green"]
    mos = R["moss"]

    # Ground contact shadow across 4-tile booth footprint
    c.ellipse(31.5, 44.5, 29.5, 2.5, ink[0])
    c.rect(5, 43, 58, 45, kur[0])

    # Back support poles & dark shadowed interior backdrop (x=7..56, y=12..26)
    c.rect(8, 13, 55, 26, ink[0])
    for px0 in (7, 55):
        c.rect(px0, 4, px0 + 2, 43, kur[0])
        c.vline(px0 + 1, 5, 42, stl[3])
    # Hanging salvage chains, saw blade & small amber bulb wire under awning (y=14..22)
    c.hline(10, 53, 15, kur[2])
    for lx in (18, 32, 46):
        c.px(lx, 16, cha[7])  # strung barter bulbs
        c.px(lx, 17, cha[5])
    # Hanging rusted circular saw blade & pipe parts on back rack
    c.ellipse(24.0, 19.0, 3.0, 3.0, stl[3])
    c.px(24, 19, ink[0])
    c.rect(38, 17, 42, 22, wod[3])
    c.hline(39, 41, 18, cha[5])

    # --- 3/4 Sloped Tattered Canvas & Patched Tarp Awning Roof (x=3..60, y=2..16) ---
    c.rect(4, 2, 59, 13, kur[0])
    # Main sun-bleached canvas roof panels sloping forward (y=3..12)
    for y in range(3, 13):
        xl = 5 - (1 if y >= 8 else 0)
        xr = 58 + (1 if y >= 8 else 0)
        c.px(xl - 1, y, kur[0])
        c.px(xr + 1, y, kur[0])
        for x in range(xl, xr + 1):
            stripe = ((x - 4) // 7) % 2 == 0
            if stripe:
                col = yel[4] if y < 7 else (yel[3] if y < 11 else yel[2])
            else:
                col = brk[4] if y < 7 else (brk[3] if y < 11 else brk[2])
            c.px(x, y, col)
    c.hline(5, 58, 3, yel[5])  # top-back ridge highlight

    # Sewn olive-drab & corrugated-tin patches over torn awning holes
    c.rect(16, 5, 24, 9, kur[0])
    c.rect(17, 6, 23, 8, mos[3])
    c.hline(17, 23, 6, mos[4])
    c.rect(41, 4, 49, 10, kur[0])
    c.rect(42, 5, 48, 9, stl[3])
    c.vline(44, 5, 9, stl[5])
    c.vline(46, 5, 9, stl[5])

    # Tattered Scalloped Front Awning Valance Flap (y=13..16, x=3..60) with missing rips!
    for x in range(4, 60):
        if x in (14, 15, 36, 37, 51):
            c.px(x, 13, kur[0])  # ripped notch gap in valance
            continue
        stripe = ((x - 4) // 7) % 2 == 0
        vcol = yel[3] if stripe else brk[3]
        c.px(x, 13, yel[5] if stripe else brk[5])  # crisp awning crease!
        c.px(x, 14, vcol)
        if x % 3 != 0:
            c.px(x, 15, kur[0])

    # Front-Left & Front-Right Welded Pipe Posts supporting awning front corners (x=5..7, x=56..58)
    for fx in (5, 56):
        c.rect(fx, 14, fx + 2, 44, kur[0])
        c.vline(fx + 1, 15, 43, stl[4])

    # --- 3/4 Scrap-Plank & Corrugated-Drum Barter Counter (x=6..57, y=24..44) ---
    # 1) 3/4 Countertop Display Deck (x=6..57, y=24..33)
    c.rect(6, 24, 57, 33, kur[0])
    c.rect(7, 25, 56, 32, flw[3])
    c.hline(7, 56, 25, flw[4])
    c.hline(7, 56, 28, wod[2])  # plank seam
    c.hline(7, 56, 32, flw[4])  # front table lip catchlight
    c.hline(6, 57, 33, kur[0])

    # 2) Front Vertical Skirt of Stall Counter: Patchwork Corrugated Iron, Oil Drum & Wood Planks (y=34..44)
    c.rect(7, 34, 56, 44, kur[0])
    # Left section: rusted blue/steel flattened oil drum sheet (x=8..23, y=34..43)
    c.rect(8, 34, 23, 43, R["tile"][2])
    c.hline(8, 23, 37, R["tile"][4])
    c.hline(8, 23, 40, R["tile"][1])
    c.rect(18, 35, 22, 42, wod[3])
    # Center section: vertical corrugated iron panels (x=24..41, y=34..43)
    for cx_p in range(24, 42):
        c.vline(cx_p, 34, 43, stl[3] if cx_p % 2 == 0 else stl[1])
    # Painted yellow barter sign board nailed to front center (x=27..38, y=36..41)
    c.rect(27, 36, 38, 41, kur[0])
    c.rect(28, 37, 37, 40, cha[6])
    c.hline(29, 35, 38, red[3])
    c.hline(30, 36, 39, kur[1])
    # Right section: nailed scrap wood planks (x=42..55, y=34..43)
    c.rect(42, 34, 55, 43, ced[3])
    c.hline(42, 55, 37, wod[2])
    c.hline(42, 55, 40, wod[2])

    # --- Merchandise Displayed on 3/4 Countertop (Gears, Green Circuit Boards, Ration Tins) ---
    # A) Left: Pair of Heavy Toothed Iron & Brass Salvage Gears on oily rag (x=9..22, y=24..31)
    c.rect(9, 26, 22, 31, ced[5])  # display cloth
    c.ellipse(13.5, 28.0, 3.6, 2.6, kur[0])
    c.ellipse(13.5, 28.0, 2.7, 1.9, stl[4])
    c.px(13, 28, kur[0])  # gear hub hole
    c.px(12, 26, stl[6])
    c.ellipse(19.0, 29.0, 2.8, 2.1, kur[0])
    c.ellipse(19.0, 29.0, 2.0, 1.4, cha[5])
    c.px(19, 29, kur[0])

    # B) Center: Green Salvaged Circuit Boards with Gold Pins & Capacitors (x=24..39, y=25..31)
    for bx, by in ((25, 26), (33, 27)):
        c.rect(bx, by, bx + 6, by + 4, kur[0])
        c.rect(bx + 1, by + 1, bx + 5, by + 3, grn[2])
        c.hline(bx + 1, bx + 5, by + 1, grn[4])
        c.px(bx + 2, by + 2, kur[0])  # IC chip
        c.px(bx + 3, by + 2, kur[0])
        c.px(bx + 5, by + 3, cha[6])  # gold edge connector

    # C) Right: Pyramid of Colorful Ration Tins & Brass Valve Parts (x=42..54, y=22..31)
    for tx, col_t in ((43, red[3]), (47, mos[3]), (51, cha[5])):
        c.rect(tx, 26, tx + 3, 31, kur[0])
        c.hline(tx + 1, tx + 2, 26, stl[6])
        c.rect(tx + 1, 27, tx + 2, 30, col_t)
    for tx in (45, 49):
        c.rect(tx, 22, tx + 3, 26, kur[0])
        c.hline(tx + 1, tx + 2, 22, stl[6])
        c.rect(tx + 1, 23, tx + 2, 25, aka[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-mkt-crt — 48x32px (3x2, Class B)
# 물통 운반 손수레 — Welded handcart loaded with strapped plastic jerrycans of water.
# ---------------------------------------------------------------------------
def make_mkt_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]
    blu = R["blue"]
    gls = R["glass"]
    mos = R["moss"]
    cha = R["cha"]
    red = R["red"]
    wod = R["wood"]

    # Ground contact shadow under wheels & front support leg
    c.ellipse(24.0, 28.5, 20.5, 2.4, ink[0])
    c.hline(7, 41, 28, kur[0])

    # Back wheel peeking behind far side of cart bed (cx=23, cy=23)
    c.ellipse(23.0, 23.0, 4.5, 4.5, kur[0])
    c.ellipse(23.0, 23.0, 3.2, 3.2, asp[2])

    # Angled Welded Pipe Push Handle extending up-left (x=2..12, y=6..19)
    c.line(3, 8, 11, 18, kur[0])
    c.line(4, 8, 12, 18, stl[4])
    c.line(5, 7, 13, 17, kur[0])
    c.rect(2, 6, 6, 9, kur[0])  # wrapped grip bar
    c.hline(3, 5, 7, cha[5])

    # --- 3/4 Welded Steel Angle-Iron Cart Bed Tray (x=9..42, y=16..24) ---
    c.rect(9, 16, 42, 23, kur[0])
    c.rect(10, 17, 41, 19, wod[3])  # plank bed interior rim
    c.hline(10, 41, 20, stl[4])  # front welded side rail highlight
    c.hline(10, 41, 21, stl[2])
    c.hline(15, 21, 21, wod[3])  # rust patch
    # Front-right folded steel resting prop leg touching ground at x=36..39, y=23..28
    c.rect(36, 23, 39, 28, kur[0])
    c.vline(37, 23, 27, stl[4])

    # --- Loaded Cluster of Strapped Plastic Water Jerrycans in Cart Bed (x=11..40, y=5..19) ---
    # Back row jerrycans peeking 2px higher (x=13..38, y=5..12)
    for bx, bcol in ((13, gls[3]), (21, blu[3]), (29, mos[3])):
        c.rect(bx, 5, bx + 7, 12, kur[0])
        c.rect(bx + 1, 6, bx + 6, 11, bcol)
        c.hline(bx + 2, bx + 4, 5, red[3] if bx == 21 else R["white"][5])  # screw cap

    # Front row of 4 molded plastic water jerrycans (x=11..40, y=7..19)
    front_cans = [
        (11, blu[3], blu[5], R["white"][5]),
        (18, gls[3], gls[5], red[3]),
        (25, blu[3], blu[5], R["white"][5]),
        (32, cha[5], cha[7], red[3]),  # one yellow-tan emergency water can
    ]
    for jx, body_c, hi_c, cap_c in front_cans:
        c.rect(jx, 8, jx + 7, 19, kur[0])
        # Molded carry handle & angled spout cap at top (y=7..9)
        c.rect(jx + 1, 7, jx + 3, 8, cap_c)
        c.hline(jx + 4, jx + 6, 8, hi_c)
        # Body with X-rib stiffener indentation
        c.rect(jx + 1, 9, jx + 6, 18, body_c)
        c.vline(jx + 1, 9, 18, hi_c)
        c.px(jx + 3, 13, hi_c)
        c.px(jx + 4, 14, kur[1])
        c.px(jx + 4, 13, kur[1])
        c.px(jx + 3, 14, hi_c)

    # Heavy Orange-Tan Ratchet Cargo Straps lashing all jerrycans down to cart rails!
    c.hline(11, 39, 12, kur[0])
    c.hline(11, 39, 13, cha[6])
    for vx_s in (16, 30):
        c.vline(vx_s, 8, 20, cha[6])
        c.px(vx_s, 15, stl[6])  # metal ratchet buckle

    # --- Foreground Salvaged Rubber Tire & Spoked Steel Wheel (cx=20.5, cy=24.0, r=5.2) ---
    c.ellipse(20.5, 24.0, 5.5, 5.2, kur[0])
    c.ellipse(20.5, 24.0, 4.5, 4.2, asp[2])
    c.px(18, 21, asp[4])  # rubber tread highlight
    c.px(19, 20, asp[4])
    # Rusted steel wheel rim & center axle nut
    c.ellipse(20.5, 24.0, 2.6, 2.5, stl[3])
    c.hline(19, 22, 24, stl[5])
    c.vline(20, 22, 26, stl[5])
    c.px(20, 24, cha[5])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-mkt-scl — 48x32px (3x2, Class B)
# 고물 계량 저울 카운터 — Scrap-plank barter counter with hanging brass scale and cap jar.
# ---------------------------------------------------------------------------
def make_mkt_scl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    gls = R["glass"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.3, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # --- 3/4 Scrap-Plank Barter Counter (x=3..44, y=13..29) ---
    # 3/4 Top Plank Surface (x=3..44, y=13..20)
    c.rect(3, 13, 44, 20, kur[0])
    c.rect(4, 14, 43, 19, flw[3])
    c.hline(4, 43, 14, flw[4])
    c.vline(4, 14, 19, flw[4])
    c.hline(4, 43, 16, wod[2])  # plank joint
    c.hline(4, 43, 19, flw[4])  # crisp 3/4 front lip
    c.hline(3, 44, 20, kur[0])

    # Front Face of Counter: Patched Vertical Boards + Bolted Steel Corner Plates (y=21..28)
    c.rect(4, 21, 43, 28, kur[0])
    for px0 in range(5, 43, 4):
        col_b = ced[3] if (px0 // 4) % 2 == 0 else flw[2]
        c.rect(px0, 21, min(42, px0 + 2), 27, col_b)
        c.vline(min(42, px0 + 3), 21, 27, wod[1])
    # Diagonal nail brace board & metal patch plate
    c.line(8, 27, 22, 21, flw[4])
    c.line(9, 27, 23, 21, ced[3])
    c.rect(31, 22, 38, 26, stl[2])
    c.frame(31, 22, 38, 26, kur[0])
    c.px(32, 23, stl[5])
    c.px(37, 23, stl[5])

    # --- 1) Prominent Twin-Pan Hanging Brass Balance Scale on Left-Center (x=8..26, y=1..18) ---
    # Heavy brass pedestal base resting on counter (x=14..20, y=15..18)
    c.rect(14, 15, 20, 18, kur[0])
    c.rect(15, 16, 19, 17, cha[5])
    c.hline(16, 18, 15, cha[7])
    # Central vertical brass pillar & finial (x=17, y=2..15)
    c.vline(16, 3, 15, kur[0])
    c.vline(17, 2, 15, cha[6])
    c.vline(18, 3, 15, kur[0])
    c.px(17, 1, cha[7])
    # Slightly tilted brass balance crossbeam (left pan heavier with scrap! x=10..24, y=4..5)
    c.line(10, 5, 24, 3, kur[0])
    c.line(10, 4, 24, 2, cha[7])

    # Left Hanging Pan (x=7..13, y=5..14) holding dark scrap metal bolt
    c.line(10, 5, 8, 11, cha[4])
    c.line(10, 5, 12, 11, cha[4])
    c.rect(7, 12, 13, 14, kur[0])
    c.hline(8, 12, 12, cha[6])
    c.hline(9, 11, 11, stl[4])  # scrap iron chunk inside left pan

    # Right Hanging Pan (x=21..27, y=3..12) holding brass weights
    c.line(24, 3, 22, 9, cha[4])
    c.line(24, 3, 26, 9, cha[4])
    c.rect(21, 10, 27, 12, kur[0])
    c.hline(22, 26, 10, cha[7])
    c.px(24, 9, cha[5])  # brass weight

    # --- 2) Clear Glass Bottle-Cap Currency Jar on Right-Center (x=29..36, y=7..17) ---
    c.rect(29, 8, 36, 17, kur[0])
    c.rect(30, 7, 35, 8, stl[4])  # screw tin lid
    c.rect(30, 9, 35, 16, gls[3])
    c.vline(30, 9, 16, gls[6])  # bright glass highlight
    # Pile of red & gold Nuka/soda bottle caps visible inside glass jar!
    for cx_c, cy_c, cap_col in (
        (31, 15, red[3]),
        (33, 15, cha[6]),
        (34, 14, red[4]),
        (32, 13, red[3]),
        (33, 12, cha[7]),
        (31, 12, aka[5]),
    ):
        c.px(cx_c, cy_c, cap_col)
    # Loose bottle caps scattered on counter beside jar
    c.px(27, 17, red[4])
    c.px(28, 18, cha[6])

    # --- 3) Small Open Barter Ledger Book on Far Right (x=37..42, y=14..18) ---
    c.rect(37, 14, 42, 18, kur[0])
    c.rect(38, 15, 41, 17, yel[4])
    c.vline(39, 15, 17, wod[2])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-mkt-bin — 48x32px (3x2, Class C)
# 부품 분류 고철통 — Divided metal scrap bin overflowing with pipes, springs, and coils.
# ---------------------------------------------------------------------------
def make_mkt_bin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wod = R["wood"]
    mos = R["moss"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 22.0, 2.4, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # --- 3/4 Open-Top Divided Rusted Steel Scrap Trough (x=3..44, y=8..28) ---
    # Back top rim of trough (y=8..9) & dark interior cavity (y=9..17)
    c.rect(4, 8, 43, 18, kur[0])
    c.hline(5, 42, 8, stl[4])
    c.rect(5, 9, 42, 17, ink[0])

    # Left & Right 3/4 angled side rims + 2 internal welded divider plates (x=17, x=30)
    c.rect(3, 9, 5, 18, stl[4])
    c.rect(42, 9, 44, 18, stl[3])
    for dx in (17, 30):
        c.rect(dx, 9, dx + 1, 18, stl[3])
        c.vline(dx, 9, 17, stl[5])

    # --- Overflowing Salvage in the 3 Compartments ---
    # Compartment 1 (Left, x=6..16): Angled Steel Pipes, Red Valve Wheel & Pipe Elbows jutting up (y=3..17)
    c.line(8, 16, 11, 4, kur[0])
    c.line(9, 16, 12, 4, stl[5])
    c.line(10, 16, 13, 5, stl[2])
    c.line(13, 16, 7, 7, stl[4])
    # Red valve wheel sticking out top-left
    c.ellipse(14.0, 11.0, 2.5, 2.5, kur[0])
    c.ellipse(14.0, 11.0, 1.8, 1.8, red[3])
    c.px(13, 10, red[4])

    # Compartment 2 (Center, x=19..29): Gleaming Copper Wire Coils & Brass Fittings (y=5..17)
    for cx_c, cy_c in ((22.0, 12.0), (26.5, 13.0), (24.0, 9.5)):
        c.ellipse(cx_c, cy_c, 3.2, 2.4, kur[0])
        c.ellipse(cx_c, cy_c, 2.4, 1.6, cha[5])
        c.px(int(cx_c) - 1, int(cy_c) - 1, aka[6])
        c.px(int(cx_c), int(cy_c), ink[0])  # hollow center of copper spool

    # Compartment 3 (Right, x=32..41): Heavy Suspension Springs, Toothed Gears & Scrap Plates (y=5..17)
    # Coiled steel suspension spring jutting diagonally up-right (x=33..38, y=5..15)
    for sy in range(6, 16, 2):
        c.hline(33, 37, sy, stl[5])
        c.hline(33, 37, sy + 1, kur[0])
    # Toothed salvage gear leaning against right rim (x=37..41, y=10..16)
    c.ellipse(39.0, 13.0, 2.8, 2.8, kur[0])
    c.ellipse(39.0, 13.0, 2.0, 2.0, ibu[5])
    c.px(39, 13, kur[0])

    # --- Crisp 3/4 Front Rolled Steel Lip & Bolted Front Trough Wall (x=3..44, y=17..28) ---
    c.rect(3, 17, 44, 19, kur[0])
    c.hline(4, 43, 18, stl[5])  # bright front rim highlight!
    c.rect(4, 20, 43, 28, kur[0])
    c.rect(5, 20, 42, 27, mos[1])  # faded industrial olive-steel body
    c.vline(5, 20, 27, mos[3])
    # Welded vertical seam ribs matching the 3 compartments + stenciled yellow labels
    for sx in (17, 30):
        c.vline(sx, 20, 27, kur[0])
        c.vline(sx + 1, 20, 27, stl[3])
    for lx in (9, 22, 35):
        c.rect(lx, 22, lx + 4, 24, cha[5])
        c.hline(lx + 1, lx + 3, 23, kur[1])
    # Rust patches along bottom skid feet
    c.rect(11, 25, 15, 27, wod[3])
    c.rect(32, 25, 38, 27, cha[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-mkt-clo — 48x48px (3x3, Class A)
# 방독면·가죽옷 행거 — Pipe clothing rack hanging patched leather coats and gas masks.
# ---------------------------------------------------------------------------
def make_mkt_clo() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    mos = R["moss"]
    gls = R["glass"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(23.5, 44.5, 21.0, 2.4, ink[0])
    c.rect(5, 43, 42, 45, kur[0])

    # --- 3/4 Galvanized Iron Pipe Garment Rack Frame (x=5..42, y=4..44) ---
    # Bottom 3/4 Shoe/Gear Base Rails & Caster Feet (y=39..44)
    c.rect(5, 40, 42, 43, kur[0])
    c.hline(6, 41, 41, stl[4])
    # Splayed front/back pipe feet on left & right (x=4..9, x=38..43)
    for fx in (5, 39):
        c.rect(fx - 1, 39, fx + 3, 44, kur[0])
        c.hline(fx, fx + 2, 40, stl[5])
        c.px(fx, 44, asp[3])

    # Left & Right Vertical Pipe Uprights (x=6..8, x=39..41, y=5..41)
    for px0 in (6, 39):
        c.rect(px0, 5, px0 + 2, 41, kur[0])
        c.vline(px0 + 1, 6, 40, stl[4])

    # Top Horizontal Hanging Crossbar Pipe with Elbow Joints (x=6..41, y=4..6)
    c.rect(6, 4, 41, 6, kur[0])
    c.hline(7, 40, 5, stl[5])
    # Wire S-hooks along top bar
    for hx in (14, 25, 34):
        c.vline(hx, 6, 8, stl[5])

    # --- 1) Hanging Patched Wasteland Brown Leather Duster Coat on Left (x=9..20, y=8..36) ---
    # Wire coat hanger shoulders
    c.line(14, 8, 10, 11, stl[4])
    c.line(14, 8, 18, 11, stl[4])
    # Duster coat silhouette (shoulders, hanging sleeves, long split hem)
    c.rect(9, 11, 19, 35, kur[0])
    c.rect(10, 12, 18, 34, cha[3])
    # Top-left lit shoulder & lapel collar
    c.vline(10, 12, 33, cha[5])
    c.hline(10, 14, 12, cha[5])
    c.vline(14, 13, 34, kur[1])  # center button placket seam
    # Sewn tan leather knee/chest patch & armored shoulder pad!
    c.rect(10, 12, 13, 15, stl[3])  # riveted scrap shoulder pauldron
    c.px(11, 13, stl[5])
    c.rect(15, 23, 18, 27, cha[5])  # light leather patch
    c.px(13, 35, ink[0])  # duster coat bottom vent split

    # --- 2) Hanging Olive-Drab Wasteland Ranger Poncho / Armored Vest in Center (x=21..30, y=9..32) ---
    c.line(25, 8, 22, 11, stl[4])
    c.line(25, 8, 29, 11, stl[4])
    c.rect(21, 11, 30, 31, kur[0])
    c.rect(22, 12, 29, 30, mos[2])
    c.vline(22, 12, 30, mos[4])
    c.hline(23, 28, 19, cha[4])  # utility ammo belt buckled around waist
    c.px(25, 19, cha[6])
    # Red armband patch on sleeve
    c.rect(22, 15, 23, 17, red[3])

    # --- 3) Pair of Hanging Rubber Gas Masks with Goggle Lenses & Filter Canisters on Right (x=31..38, y=9..31) ---
    for gy, filt_col in ((10, mos[3]), (22, cha[5])):
        # Hanging strap from rack/hook
        c.vline(34, gy - 2, gy, wod[3])
        # Dark rubber mask facepiece (x=31..38, y=gy..gy+7)
        c.rect(31, gy, 38, gy + 7, kur[0])
        c.rect(32, gy + 1, 37, gy + 6, asp[2])
        # Twin round cyan/glass eye lenses!
        c.rect(32, gy + 2, 33, gy + 3, gls[5])
        c.rect(35, gy + 2, 36, gy + 3, gls[4])
        # Snout filter canister hanging below chin
        c.rect(33, gy + 6, 36, gy + 9, kur[0])
        c.rect(34, gy + 7, 35, gy + 8, filt_col)

    # --- Scavenged Combat Boots Resting on Bottom Pipe Shelf (x=12..23, y=37..42) ---
    for bx in (13, 18):
        c.rect(bx, 37, bx + 3, 41, kur[0])
        c.rect(bx + 1, 38, bx + 2, 40, wod[3])
        c.px(bx, 40, wod[4])  # boot toe pointing left

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-mkt-sol — 48x32px (3x2, Class B)
# 휴대용 태양광 판넬 거치대 — Folding dust-covered solar panel wired to a battery box.
# ---------------------------------------------------------------------------
def make_mkt_sol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]
    nav = R["navy"]
    blu = R["blue"]
    til = R["tile"]
    cha = R["cha"]
    red = R["red"]
    grn = R["green"]
    yel = R["yellow"]
    ert = R["earth"]

    # Ground contact shadow
    c.ellipse(23.5, 28.0, 21.5, 2.5, ink[0])
    c.hline(4, 43, 28, kur[0])

    # Rear Steel A-Frame Folding Kickstand Props behind Solar Panel (x=8..31, y=14..27)
    c.line(11, 8, 7, 26, kur[0])
    c.line(12, 8, 8, 26, stl[3])
    c.line(28, 8, 31, 25, kur[0])
    c.hline(7, 31, 25, kur[1])

    # --- 3/4 Tilted Folding Twin-Leaf Photovoltaic Solar Panel Array (x=3..32, y=5..27) ---
    # Parallelepiped aluminum frame tilted toward top-left sky (top y=5..7, bottom y=24..26)
    for y in range(5, 26):
        shift = (y - 5) // 5  # subtle 3/4 forward slope lean
        xl = 4 + shift
        xr = 29 + shift
        c.px(xl - 1, y, kur[0])
        c.px(xr + 1, y, kur[0])
        if y in (5, 25):
            c.hline(xl, xr, y, stl[5] if y == 5 else stl[3])
        else:
            c.px(xl, y, stl[5])  # left aluminum bezel
            c.px(xr, y, stl[3])  # right aluminum bezel
            # Center folding hinge bar dividing left & right solar leaves
            mid_x = (xl + xr) // 2
            for x in range(xl + 1, xr):
                if x == mid_x:
                    c.px(x, y, stl[4])
                elif (y - 5) % 5 == 0 or (x - xl) % 4 == 0:
                    c.px(x, y, til[4])  # silver photovoltaic busbar grid lines
                else:
                    # Deep monocrystalline solar cell blue with diagonal sky reflection!
                    diag = (x + y)
                    if 21 <= diag <= 24 or 31 <= diag <= 32:
                        c.px(x, y, blu[4])
                    else:
                        c.px(x, y, nav[2] if y < 16 else nav[1])

    # Bottom thickness lip of aluminum frame
    c.hline(7, 33, 26, stl[2])
    c.hline(7, 33, 27, kur[0])

    # Wasteland Dust & Sand Film accumulated on lower-right corner of solar glass!
    c.rect(23, 20, 31, 24, ert[3])
    c.hline(21, 29, 23, yel[3])
    c.px(26, 19, ert[4])

    # --- Thick Red & Black Jumper Cables snaking from Panel Junction to Battery Box (x=30..36, y=21..27) ---
    c.line(31, 22, 35, 25, red[3])
    c.line(31, 24, 35, 27, kur[0])

    # --- Rugged 3/4 Portable Charge Controller & Battery Box on Right (x=34..45, y=14..28) ---
    # 3/4 Top Lid Plane with Carry Handle (x=34..45, y=14..19)
    c.rect(34, 14, 45, 19, kur[0])
    c.rect(35, 15, 44, 18, cha[5])
    c.hline(35, 44, 15, cha[6])
    c.rect(38, 13, 41, 15, kur[0])  # top carry handle
    c.px(36, 17, red[4])  # + terminal cap
    c.px(43, 17, blu[4])  # - terminal cap
    # Front Vertical Face of Battery Box with Charge Meter & Glowing Green LED (y=20..28)
    c.rect(34, 20, 45, 28, kur[0])
    c.rect(35, 20, 44, 27, asp[2])
    c.hline(35, 44, 21, cha[5])  # yellow hazard stripe
    c.px(37, 24, grn[5])  # bright green charging LED
    c.px(39, 24, grn[4])
    c.rect(41, 23, 43, 25, til[4])  # mini LCD meter

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-mkt-tin — 48x32px (3x2, Class B)
# 탄약·잡화 진열대 — Stepped crate display holding batteries, canned food, and flares.
# ---------------------------------------------------------------------------
def make_mkt_tin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    mos = R["moss"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    blu = R["blue"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.4, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # --- Two-Tier Stepped Wooden & Ammo-Crate Riser Display ---
    # Upper Back Crate Tier (x=5..42, y=7..18)
    c.rect(5, 7, 42, 18, kur[0])
    c.rect(6, 8, 41, 12, flw[4])  # upper 3/4 top shelf plane
    c.rect(6, 13, 41, 17, mos[2])  # olive ammo-crate front riser face
    c.hline(6, 41, 12, flw[5])

    # Lower Front Crate Tier projecting forward (x=3..44, y=16..28)
    c.rect(3, 16, 44, 28, kur[0])
    c.rect(4, 17, 43, 21, ced[4])  # lower 3/4 top shelf plane
    c.hline(4, 43, 17, ced[5])
    c.hline(4, 43, 21, ced[5])  # crisp front lip
    c.hline(3, 44, 22, kur[0])
    # Front slatted wooden crate skirt (y=23..27)
    c.rect(4, 23, 43, 27, flw[2])
    c.hline(4, 43, 25, wod[1])
    for vx_n in (6, 23, 24, 41):
        c.vline(vx_n, 23, 27, flw[3])

    # --- Upper Tier Merchandise (y=2..12): Salvaged Batteries & Pyramid of Canned Food ---
    # Left: Two chunky blue/black salvaged 12V batteries with brass posts (x=7..20, y=3..11)
    for bx in (7, 14):
        c.rect(bx, 4, bx + 5, 11, kur[0])
        c.hline(bx + 1, bx + 4, 5, blu[4])  # blue battery top cap
        c.rect(bx + 1, 6, bx + 4, 10, kur[2])
        c.px(bx + 1, 4, red[4])  # + post
        c.px(bx + 4, 4, stl[5])  # - post
        c.hline(bx + 1, bx + 4, 8, cha[6])  # voltage label

    # Center-Right: Stacked Ration Tins (4 bottom cans + 2 top cans, x=22..40, y=2..11)
    for tx, tcol in ((22, red[3]), (27, cha[5]), (32, mos[3]), (37, red[3])):
        c.rect(tx, 6, tx + 3, 11, kur[0])
        c.hline(tx + 1, tx + 2, 6, stl[6])
        c.rect(tx + 1, 7, tx + 2, 10, tcol)
    for ux in (24, 30):
        c.rect(ux, 2, ux + 3, 6, kur[0])
        c.hline(ux + 1, ux + 2, 2, stl[6])
        c.rect(ux + 1, 3, ux + 2, 5, aka[5])

    # --- Lower Tier Merchandise (y=13..21): Olive Ammo Boxes, Red Road Flares & Small Cells ---
    # Left: Pair of stenciled olive steel .308 ammo boxes (x=6..18, y=14..20)
    for ax in (6, 13):
        c.rect(ax, 14, ax + 5, 20, kur[0])
        c.hline(ax + 1, ax + 4, 15, mos[4])
        c.rect(ax + 1, 16, ax + 4, 19, mos[2])
        c.hline(ax + 2, ax + 3, 17, yel[4])

    # Center: Bundle of Bright Red Emergency Signal Flares with White Striker Caps (x=20..31, y=15..20)
    c.rect(20, 15, 31, 20, kur[0])
    for fy in (16, 18, 19):
        c.hline(21, 28, fy, red[3] if fy != 18 else red[4])
        c.hline(29, 30, fy, R["white"][5])  # white ignition cap
    c.vline(25, 16, 19, cha[6])  # yellow bundling tape

    # Right: Assorted Yellow D-Cell Battery Pack & Brass Cartridges (x=33..41, y=15..20)
    c.rect(33, 15, 41, 20, kur[0])
    c.rect(34, 16, 37, 19, cha[6])
    c.rect(38, 16, 40, 19, cha[5])
    c.px(35, 16, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-mkt-bnn — 32x48px (2x3, Class A)
# 교역소 깃발 표지 기둥 — Scrap signpost pole with painted arrow boards and tattered cloth.
# ---------------------------------------------------------------------------
def make_mkt_bnn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]
    con = R["concrete"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    tel = R["teal"]
    yel = R["yellow"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 10.5, 2.4, ink[0])
    c.hline(7, 24, 45, kur[0])

    # Weighted Concrete-Filled Rubber Tire Base anchoring Signpost (x=7..24, y=38..45)
    c.ellipse(15.5, 42.0, 8.2, 3.0, kur[0])
    c.ellipse(15.5, 41.5, 7.2, 2.3, asp[2])
    c.ellipse(15.5, 40.5, 6.5, 1.8, asp[3])
    c.ellipse(15.5, 40.2, 4.2, 1.1, con[3])  # poured concrete hub

    # Tall Welded Scrap Iron Pipe Post (x=14..17, y=2..40)
    c.rect(14, 3, 17, 40, kur[0])
    c.vline(15, 4, 39, stl[4])
    c.vline(16, 4, 39, stl[2])
    # Welded pipe coupling joint & top skull/gear finial cap
    c.rect(13, 25, 18, 27, stl[3])
    c.ellipse(15.5, 3.0, 2.5, 2.0, kur[0])
    c.px(15, 2, cha[6])
    c.px(16, 3, cha[5])

    # --- Tattered Crimson & Ochre Barter Pennant Flag Fluttering Left/Right (x=17..29, y=5..22) ---
    for fy in range(5, 22):
        xr = 28 - (fy - 5) // 2 + (1 if fy % 3 == 0 else 0)
        if xr >= 18:
            c.hline(17, xr, fy, kur[0])
            if xr >= 19:
                c.hline(18, xr - 1, fy, red[3] if fy < 13 else brk[3])
                c.px(18, fy, red[4])
    c.hline(18, 25, 8, cha[6])  # painted gold barter stripe on flag

    # --- 3 Crooked Painted Scrap Arrow Boards nailed across Post ---
    # Arrow 1 (Upper, pointing RIGHT -> x=5..29, y=9..15): Hazard Yellow "TRADE ->"
    c.rect(6, 9, 26, 15, kur[0])
    c.rect(7, 10, 25, 14, cha[6])
    # Pointed right arrowhead (x=26..29, y=8..16)
    for dx_a in range(0, 4):
        c.vline(26 + dx_a, 9 + dx_a, 15 - dx_a, cha[6] if dx_a < 3 else kur[0])
        c.px(26 + dx_a, 8 + dx_a, kur[0])
        c.px(26 + dx_a, 16 - dx_a, kur[0])
    c.hline(7, 25, 10, cha[7])
    # Stenciled pixel lettering marks ("MKT")
    for lx in (9, 11, 14, 16, 19, 22):
        c.vline(lx, 11, 13, kur[0])

    # Arrow 2 (Middle, pointing LEFT <- x=2..25, y=18..24): Faded Teal/Blue "<- WATER"
    c.rect(6, 18, 24, 24, kur[0])
    c.rect(7, 19, 23, 23, tel[3])
    for dx_a in range(0, 4):
        c.vline(5 - dx_a, 18 + dx_a, 24 - dx_a, tel[3] if dx_a < 3 else kur[0])
        c.px(5 - dx_a, 17 + dx_a, kur[0])
        c.px(5 - dx_a, 25 - dx_a, kur[0])
    c.hline(7, 23, 19, tel[4])
    for lx in (9, 12, 15, 18, 21):
        c.vline(lx, 20, 22, yel[5])

    # Arrow 3 (Lower, tilted wood plank pointing RIGHT -> x=7..27, y=28..33): Rust Red "AMMO"
    c.rect(7, 28, 25, 33, kur[0])
    c.rect(8, 29, 24, 32, wod[4])
    c.vline(25, 29, 32, wod[4])
    c.px(26, 30, wod[4])
    c.px(26, 31, wod[4])
    c.px(27, 30, kur[0])
    c.hline(10, 21, 30, red[4])
    c.px(15, 30, stl[6])  # nail head into pole

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-mkt-chk — 32x32px (2x2, Class C)
# 고철 닭장 거래 우리 — Wire-mesh salvage cage crate with feed bowl.
# ---------------------------------------------------------------------------
def make_mkt_chk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 13.5, 2.2, ink[0])
    c.rect(4, 27, 27, 29, kur[0])

    # --- 3/4 Wood-and-Angle-Iron Wire-Mesh Salvage Cage Crate (x=3..28, y=5..28) ---
    # 1) 3/4 Top Frame & Hinged Mesh Trapdoor Hatch (x=3..28, y=5..11)
    c.rect(3, 5, 28, 11, kur[0])
    c.frame(4, 6, 27, 10, flw[3])
    c.hline(4, 27, 6, flw[4])
    # Top mesh interior showing dark cavity below
    for ty in range(7, 10):
        for tx in range(5, 27):
            c.px(tx, ty, stl[4] if (tx + ty) % 2 == 0 else ink[0])
    # Small bolted wooden latch plate on top hatch center
    c.rect(13, 7, 18, 9, ced[4])
    c.px(15, 8, stl[6])

    c.hline(4, 27, 11, flw[4])  # crisp 3/4 front top rail
    c.hline(3, 28, 12, kur[0])

    # 2) Interior Straw Bedding, Tin Feed/Water Bowls & Dark Depth Cavity (x=5..26, y=13..26)
    c.rect(4, 13, 27, 27, ink[0])
    # Golden straw bedding scattered across bottom floor of cage (y=22..26)
    for sx in range(6, 26):
        c.px(sx, 25, cha[6] if sx % 2 == 0 else cha[4])
        if sx % 3 != 0:
            c.px(sx, 24, cha[5])
    # Red tin grain bowl (left: x=7..12, y=21..24) & blue water dish (right: x=19..24, y=22..24) inside cage!
    c.rect(7, 22, 12, 24, red[3])
    c.hline(8, 11, 21, cha[7])  # heaped yellow grain feed
    c.rect(19, 22, 24, 24, stl[3])
    c.hline(20, 23, 22, gls[5])  # glinting water

    # 3) Foreground Galvanized Wire-Mesh Grid & Rusted Angle-Iron Corner Posts (y=13..28)
    for my in range(13, 26):
        for mx in range(6, 26):
            if mx % 3 == 0 or my % 3 == 1:
                # Semi-open pixel wire lattice letting straw & feed bowls read clearly behind!
                if (mx + my) % 2 == 0:
                    c.px(mx, my, stl[4])
    # Heavy angle-iron corner posts & bottom wooden baseboard rail
    for px0 in (3, 26):
        c.rect(px0, 12, px0 + 2, 28, kur[0])
        c.vline(px0 + 1, 13, 27, stl[3] if px0 == 26 else stl[4])
    # Center cage door frame & sliding bolt latch
    c.vline(15, 13, 26, stl[3])
    c.rect(14, 18, 17, 20, cha[5])
    # Bottom wooden base rail
    c.rect(5, 26, 26, 28, kur[0])
    c.hline(5, 26, 27, flw[3])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-mkt-rug — 48x32px (3x2, Class D, decal: true)
# 해어진 누더기 시장 깔개 — Flat sun-faded woven bazaar rug decal on dirt.
# ---------------------------------------------------------------------------
def make_mkt_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    brk = R["brick"]
    rft = R["rooftile"]
    cha = R["cha"]
    yel = R["yellow"]
    kaw = R["kawara"]
    ert = R["earth"]
    sol = R["soil"]

    # Flat sun-faded woven kilim rug decal (x=4..43, y=3..28) with frayed left/right fringes & torn notches
    # Frayed warp threads / tassels along left (x=1..4) and right (x=43..46) ends
    for y in range(4, 28):
        if y in (11, 12, 21):
            continue  # worn missing fringe gaps
        if y % 2 == 0:
            c.hline(2 - (y % 3 == 0), 4, y, yel[3] if y % 4 == 0 else ert[4])
            c.hline(43, 45 + (y % 3 == 0), y, yel[3] if y % 4 == 2 else ert[3])

    # Subtle 1px dark dirt contact rim around flat rug body (no tall 3D extrusion)
    c.rect(4, 3, 43, 28, sol[1])
    # Main sun-bleached crimson/terracotta woven field (x=5..42, y=4..27)
    for y in range(4, 28):
        for x in range(5, 43):
            # Subtle horizontal weft weave texture
            weave = (x + y) % 2 == 0
            c.px(x, y, rft[3] if weave else brk[3])

    # Outer Dusty Indigo & Ochre Geometric Kilim Border (x=6..41, y=5..26)
    c.frame(6, 5, 41, 26, yel[3])
    c.frame(7, 6, 40, 25, kaw[2])
    for bx in range(8, 40, 3):
        c.px(bx, 6, cha[6])
        c.px(bx, 25, cha[5])
    c.frame(8, 7, 39, 24, yel[4])

    # Twin Woven Diamond Medallions across Bazaar Rug Center (cx=17 & cx=30, cy=15.5)
    for mcx in (17, 30):
        for dy in range(-5, 6):
            span = 5 - abs(dy)
            y = 15 + dy
            c.hline(mcx - span, mcx + span, y, kaw[2])
            if span >= 2:
                c.hline(mcx - span + 1, mcx + span - 1, y, cha[6])
            if span >= 4:
                c.hline(mcx - span + 3, mcx + span - 3, y, rft[4])
        c.px(mcx, 15, yel[5])

    # Sewn Burlap Patch & Sun-Faded Dirt Smudges + Ripped Edge Bite for Wasteland Authenticity
    # Sewn tan burlap patch over worn hole on lower-left (x=10..16, y=19..23)
    c.rect(10, 19, 16, 23, sol[1])
    c.rect(11, 20, 15, 22, ert[3])
    c.px(11, 19, yel[4])  # stitch marks
    c.px(13, 19, yel[4])
    c.px(15, 19, yel[4])

    # Dusty dirt wear smudge on upper-right & torn notch along bottom edge
    c.rect(33, 8, 38, 11, ert[2])
    c.hline(34, 37, 9, ert[3])
    c.rect(23, 26, 26, 28, None)  # ragged torn bite out of bottom hem
    c.px(22, 27, sol[1])
    c.px(27, 27, sol[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-mkt-stl", 4, 3, "Class A", make_mkt_stl),
    ("wl-w01-mkt-crt", 3, 2, "Class B", make_mkt_crt),
    ("wl-w01-mkt-scl", 3, 2, "Class B", make_mkt_scl),
    ("wl-w01-mkt-bin", 3, 2, "Class C", make_mkt_bin),
    ("wl-w01-mkt-clo", 3, 3, "Class A", make_mkt_clo),
    ("wl-w01-mkt-sol", 3, 2, "Class B", make_mkt_sol),
    ("wl-w01-mkt-tin", 3, 2, "Class B", make_mkt_tin),
    ("wl-w01-mkt-bnn", 2, 3, "Class A", make_mkt_bnn),
    ("wl-w01-mkt-chk", 2, 2, "Class C", make_mkt_chk),
    ("wl-w01-mkt-rug", 3, 2, "Class D (decal)", make_mkt_rug),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b05 Scrap Barter Market (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(66, 76, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
