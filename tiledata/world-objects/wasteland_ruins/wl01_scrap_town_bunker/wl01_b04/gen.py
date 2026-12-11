#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b04.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b04
Title: 지하 벙커·방공호 생활실 (10)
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

    def ring(self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx_o = (x - cx) / max(rx_out, 0.1)
                dy_o = (y - cy) / max(ry_out, 0.1)
                dx_i = (x - cx) / max(rx_in, 0.1)
                dy_i = (y - cy) / max(ry_in, 0.1)
                if dx_o * dx_o + dy_o * dy_o <= 1.0 and dx_i * dx_i + dy_i * dy_i >= 1.0:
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
# 1. wl-w01-bnk-dor — 48x48px (3x3, Class A)
# 원형 기어 벙커 방폭문 — Thick steel circular blast vault door with heavy locking wheel.
# ---------------------------------------------------------------------------
def make_bnk_dor() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wod = R["wood"]
    grn = R["green"]

    # Ground contact shadow
    c.ellipse(23.5, 45.0, 21.5, 2.2, ink[0])
    c.rect(4, 43, 43, 45, kur[0])

    # Reinforced concrete/steel bunker bulkhead portal frame (x=3..44, y=2..44)
    # 3/4 Top slab plane (y=2..8)
    c.rect(4, 2, 43, 8, kur[0])
    c.rect(5, 3, 42, 7, con[3])
    c.hline(5, 42, 3, con[5])
    c.hline(5, 42, 4, con[4])
    c.hline(4, 43, 7, con[2])
    c.hline(3, 44, 8, kur[0])
    # Top slab expansion seams & rust patches
    c.vline(15, 3, 7, con[1])
    c.vline(32, 3, 7, con[1])
    c.rect(35, 4, 38, 6, wod[3])

    # Front vertical bulkhead wall & heavy steel jambs (x=3..44, y=9..44)
    c.rect(3, 9, 44, 44, kur[0])
    c.rect(4, 9, 43, 43, con[2])
    # Top-left highlight on concrete piers
    c.vline(4, 9, 41, con[4])
    c.hline(4, 43, 9, con[4])
    c.vline(43, 9, 42, con[0])
    # Side chamfered steel armor plates (x=5..9 and x=38..42)
    for sx, lit in ((5, True), (38, False)):
        c.rect(sx, 11, sx + 4, 40, stl[2] if lit else stl[1])
        c.frame(sx, 11, sx + 4, 40, kur[0])
        c.vline(sx + 1, 12, 39, stl[4] if lit else stl[2])
        for ry in (14, 20, 26, 32, 38):
            c.px(sx + 2, ry, stl[5] if lit else stl[3])
            c.px(sx + 2, ry + 1, kur[1])

    # Threshold base plate with yellow/black hazard chevrons (y=40..44, x=4..43)
    c.rect(4, 40, 43, 44, kur[0])
    c.hline(5, 42, 40, stl[4])
    for hx in range(5, 43):
        stripe = ((hx + 1) // 3) % 2 == 0
        c.px(hx, 41, cha[6] if stripe else kur[1])
        c.px(hx, 42, cha[5] if stripe else kur[0])
        c.px(hx, 43, cha[3] if stripe else kur[0])

    # Status indicator box at top-right of portal (x=37..41, y=10..14)
    c.rect(37, 10, 41, 14, kur[0])
    c.px(38, 11, red[4])
    c.px(38, 12, red[3])
    c.px(40, 11, grn[2])

    # Circular Gear-Tooth Vault Frame & Recessed Blast Door (cx=23.5, cy=25.0)
    # Outer dark vault recess
    c.ellipse(23.5, 25.0, 15.6, 15.2, kur[0])
    # Heavy outer steel ring flange
    c.ellipse(23.5, 25.0, 14.6, 14.2, stl[2])
    c.ring(23.5, 25.0, 14.6, 14.2, 12.2, 11.8, stl[3])
    # Top-left directional rim catchlight & bottom-right deep bevel
    for ang_d in range(0, 360, 10):
        rad = math.radians(ang_d)
        rx = int(round(23.5 + 13.5 * math.cos(rad)))
        ry = int(round(25.0 + 13.1 * math.sin(rad)))
        if 195 <= ang_d <= 315:
            c.px(rx, ry, stl[5])
        elif 15 <= ang_d <= 135:
            c.px(rx, ry, stl[1])

    # Gear teeth / radial locking lugs around vault circumference (8 heavy lugs)
    for ang_d in range(0, 360, 45):
        rad = math.radians(ang_d)
        lx = int(round(23.5 + 12.2 * math.cos(rad)))
        ly = int(round(25.0 + 11.8 * math.sin(rad)))
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, kur[0])
        c.px(lx, ly, cha[5] if ang_d in (180, 225, 270) else stl[4])

    # Deep circular seam & inner thick blast door plate (rx=11.5, ry=11.2)
    c.ellipse(23.5, 25.0, 11.6, 11.2, kur[0])
    c.ellipse(23.5, 25.0, 10.6, 10.2, ibu[3])
    # Upper-left lit bevel across convex steel vault face
    c.ellipse(22.6, 24.0, 8.6, 8.2, ibu[4])
    c.ellipse(24.2, 25.8, 7.6, 7.2, ibu[2])
    c.ellipse(23.5, 25.0, 7.2, 6.8, ibu[3])

    # Rust streaks & stenciled bunker number ("04" / stripe) on upper vault door
    c.hline(17, 30, 18, cha[5])
    c.hline(18, 29, 19, cha[4])
    c.vline(19, 20, 24, aka[3])
    c.px(19, 25, wod[3])

    # Massive Right-Side Twin Hinges anchoring the vault door (x=34..39, y=17..20 & y=29..32)
    for hy in (17, 29):
        c.rect(33, hy, 39, hy + 3, kur[0])
        c.rect(34, hy + 1, 38, hy + 2, stl[3])
        c.hline(34, 38, hy + 1, stl[5])
        c.px(37, hy + 2, cha[4])

    # Heavy Central 4-Spoke Locking Handwheel casting 3/4 drop shadow (cx=23, cy=25)
    # Offset drop shadow down-right
    c.ring(24.5, 26.5, 5.6, 5.6, 3.6, 3.6, kur[0])
    c.line(20, 26, 29, 26, kur[0])
    c.line(24, 22, 24, 31, kur[0])

    # Handwheel outer ring & 4 spokes
    c.ring(23.5, 25.0, 5.6, 5.6, 3.6, 3.6, kur[0])
    c.ring(23.5, 25.0, 5.1, 5.1, 4.0, 4.0, aka[4])
    c.px(20, 21, aka[6])
    c.px(21, 20, aka[6])
    c.px(19, 23, aka[5])
    # Spokes
    c.line(19, 25, 28, 25, stl[4])
    c.line(23, 20, 23, 30, stl[4])
    c.line(20, 22, 27, 28, stl[3])
    c.line(20, 28, 27, 22, stl[3])
    # Central locking hub cap
    c.rect(22, 24, 25, 26, kur[0])
    c.rect(22, 24, 24, 25, cha[6])
    c.px(22, 24, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-bnk-bed — 48x48px (3x3, Class A)
# 철제 2층 벙커 침대 — Double-decker military steel bunk bed with drab wool blankets.
# ---------------------------------------------------------------------------
def make_bnk_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mos = R["moss"]
    mid = R["midori"]
    strw = R["straw"]
    crm = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    wod = R["wood"]

    # Ground contact shadow under all 4 corner posts
    c.ellipse(23.5, 44.5, 21.5, 2.6, ink[0])
    c.rect(5, 43, 42, 45, kur[0])

    # Back-left & Back-right tubular steel corner posts (x=7..9, x=39..41, y=3..40)
    for bx in (7, 39):
        c.rect(bx, 3, bx + 2, 40, kur[0])
        c.vline(bx + 1, 4, 39, stl[3])
        c.px(bx + 1, 3, stl[5])

    # Back headboard & upper safety rail (y=5..8 & y=22..25)
    c.hline(9, 39, 5, kur[0])
    c.hline(9, 39, 6, stl[3])
    c.hline(9, 39, 23, kur[0])
    c.hline(9, 39, 24, stl[2])

    # --- LOWER BUNK (3/4 Top Mattress Plane y=27..35 + Front Steel Rail y=36..39) ---
    # Dark under-bed shadow cavity (y=40..43)
    c.rect(8, 39, 40, 42, ink[0])
    # Small stowed metal footlocker box under lower bunk (x=13..24, y=39..43)
    c.rect(13, 39, 24, 43, kur[0])
    c.rect(14, 40, 23, 42, mos[1])
    c.hline(14, 23, 40, mos[3])
    c.px(18, 41, cha[5])  # brass latch

    # Lower mattress 3/4 top surface (x=6..41, y=27..35)
    c.rect(6, 27, 41, 36, kur[0])
    # White/kinari sheet head section + pillow on left (x=7..16, y=28..34)
    c.rect(7, 28, 17, 35, kin[3])
    c.hline(7, 17, 28, kin[4])
    # Plump pillow on left (x=8..14, y=28..33)
    c.rect(8, 28, 14, 33, kur[0])
    c.rect(9, 29, 13, 32, crm[4])
    c.hline(9, 12, 29, crm[6])
    # Olive-drab wool military blanket covering right 2/3 of lower mattress (x=16..40, y=28..35)
    c.rect(16, 28, 40, 35, mid[2])
    c.hline(17, 40, 28, mid[4])
    c.vline(16, 28, 35, crm[4])  # crisp folded sheet turnover cuff
    c.vline(17, 28, 35, mid[4])
    # Wool blanket folds & darker shadow cast by upper bunk
    c.rect(18, 29, 39, 31, mid[1])
    c.hline(19, 38, 33, mid[3])
    c.hline(18, 40, 35, mid[1])

    # Lower bunk front steel frame rail (x=5..42, y=36..39)
    c.rect(5, 36, 42, 39, kur[0])
    c.hline(6, 41, 37, stl[3])
    c.hline(6, 41, 38, stl[2])
    # Rust spots & bolts on lower rail
    c.hline(22, 26, 38, wod[3])
    c.px(9, 37, stl[5])
    c.px(38, 37, stl[5])

    # --- UPPER BUNK (3/4 Top Mattress Plane y=9..18 + Front Steel Rail y=19..22) ---
    c.rect(6, 9, 41, 19, kur[0])
    # Sheet & pillow on left (x=7..17, y=10..17)
    c.rect(7, 10, 17, 18, kin[4])
    c.rect(8, 10, 14, 15, kur[0])
    c.rect(9, 11, 13, 14, crm[5])
    c.hline(9, 13, 11, crm[6])
    # Olive-drab wool blanket with stitched stripes on upper bunk (x=16..40, y=10..18)
    c.rect(16, 10, 40, 18, mos[2])
    c.hline(17, 40, 10, mos[4])  # bright top-left light on upper blanket
    c.hline(17, 39, 11, mos[3])
    c.vline(16, 10, 18, crm[5])  # folded white sheet cuff
    c.vline(17, 10, 18, mos[4])
    # Military wool blanket woven dark stripe near foot end (x=35..37)
    c.vline(35, 10, 18, mos[1])
    c.vline(36, 10, 18, kur[2])
    # Subtle crease & drape overhang
    c.hline(20, 33, 14, mos[3])
    c.hline(21, 34, 15, mos[1])
    c.hline(17, 40, 18, mos[1])

    # Upper bunk front steel frame rail + safety guardrail (y=19..22 & y=14..18)
    c.rect(5, 19, 42, 22, kur[0])
    c.hline(6, 41, 20, stl[4])
    c.hline(6, 41, 21, stl[2])
    c.hline(14, 18, 21, wod[3])  # rust patch
    # Safety guardrail along front-left of upper bunk (x=12..29, y=15..19)
    c.rect(12, 15, 29, 16, kur[0])
    c.hline(13, 28, 15, stl[5])
    c.vline(13, 16, 19, stl[3])
    c.vline(21, 16, 19, stl[3])
    c.vline(28, 16, 19, stl[3])

    # Left headboard curved pipe arch connecting back-left (x=7) to front-left (x=4)
    c.line(4, 7, 7, 3, kur[0])
    c.line(5, 7, 8, 4, stl[5])
    c.line(4, 24, 7, 21, stl[3])
    # Right footboard pipe arch connecting back-right (x=39) to front-right (x=42)
    c.line(41, 3, 43, 7, kur[0])
    c.line(40, 4, 42, 7, stl[4])

    # Front-left & Front-right vertical steel posts (x=4..6, x=41..43, y=6..45)
    for fx, hi in ((4, stl[5]), (41, stl[4])):
        c.rect(fx, 6, fx + 2, 45, kur[0])
        c.vline(fx + 1, 7, 44, hi)
        c.px(fx + 1, 6, stl[6])  # post cap highlight
        c.hline(fx, fx + 2, 45, kur[0])

    # Welded Steel Access Ladder on Front-Right (x=31..39, y=16..44)
    for lx in (31, 38):
        c.rect(lx, 16, lx + 2, 44, kur[0])
        c.vline(lx + 1, 17, 43, stl[4])
    for ry in (20, 25, 30, 35, 40):
        c.hline(33, 37, ry, kur[0])
        c.hline(33, 37, ry + 1, stl[5])
        c.hline(33, 37, ry + 2, kur[0])

    # Draped drab towel hanging over left footboard rail (x=6..10, y=20..26)
    c.rect(6, 20, 10, 26, kur[0])
    c.rect(7, 20, 9, 25, strw[3])
    c.vline(7, 20, 25, strw[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-bnk-air — 48x48px (3x3, Class A)
# 공기 정화 필터 유닛 — Boxy industrial air scrubber with intake louvers and status dial.
# ---------------------------------------------------------------------------
def make_bnk_air() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    grn = R["green"]
    wht = R["white"]
    wod = R["wood"]
    til = R["tile"]

    # Ground contact shadow
    c.ellipse(23.5, 44.5, 21.0, 2.5, ink[0])
    c.rect(5, 43, 42, 45, kur[0])

    # Main Industrial Scrubber Housing (x=5..34, y=7..44) + Side HEPA Drum Canister (x=34..43, y=13..43)
    # 1) Top Exhaust Duct Collar & Fan Hood above unit (x=12..27, y=2..9)
    c.rect(12, 3, 27, 9, kur[0])
    c.ellipse(19.5, 3.5, 7.5, 2.2, kur[0])
    c.ellipse(19.5, 3.5, 6.5, 1.5, kur[1])
    # Spinning fan blades inside top duct mouth
    c.hline(15, 24, 3, stl[3])
    c.px(19, 3, stl[5])
    c.rect(13, 5, 26, 8, stl[3])
    c.vline(14, 5, 8, stl[5])
    c.hline(12, 27, 8, stl[4])  # bolted collar flange

    # 2) 3/4 Top Plane of Main Scrubber Box (x=5..34, y=7..15)
    c.rect(5, 7, 34, 15, kur[0])
    c.rect(6, 8, 33, 14, ibu[4])
    c.hline(6, 33, 8, ibu[6])  # bright top-back highlight
    c.vline(6, 8, 14, ibu[6])  # left top rim highlight
    # Bolted inspection hatch on right half of top plane (x=24..31, y=9..13)
    c.frame(24, 9, 31, 13, ibu[2])
    c.rect(25, 10, 30, 12, ibu[5])
    c.hline(5, 34, 14, ibu[5])  # crisp 3/4 front top crease
    c.hline(5, 34, 15, kur[0])

    # 3) Front Vertical Face of Scrubber Box (x=5..34, y=16..44)
    c.rect(5, 16, 34, 44, kur[0])
    c.rect(6, 16, 33, 42, ibu[3])
    c.vline(6, 16, 42, ibu[5])
    c.vline(33, 16, 42, ibu[1])
    # Heavy bolted base feet & dark kickplate (y=41..44)
    c.rect(6, 41, 33, 43, kur[1])
    c.rect(6, 42, 10, 44, stl[2])
    c.rect(29, 42, 33, 44, stl[2])

    # Upper Control Header Panel (x=8..31, y=17..25)
    c.rect(8, 17, 31, 25, kur[0])
    c.rect(9, 18, 30, 24, stl[1])
    # Round Analog Pressure/Airflow Status Dial (x=10..17, y=18..24)
    c.ellipse(13.5, 21.0, 3.6, 3.2, kur[0])
    c.ellipse(13.5, 21.0, 2.6, 2.3, wht[5])
    c.px(12, 20, grn[3])  # safe green zone arc
    c.px(13, 19, grn[4])
    c.px(15, 20, red[3])  # red danger zone
    c.line(13, 21, 14, 19, kur[0])  # needle
    # Status LEDs & hazard plate + toggle switches (x=19..29, y=19..23)
    c.px(20, 19, grn[4])
    c.px(20, 20, grn[3])
    c.px(22, 19, cha[6])
    c.px(24, 19, red[2])
    c.rect(26, 19, 29, 23, til[2])  # small filter life readout
    c.hline(27, 28, 20, grn[5])
    c.hline(27, 28, 22, grn[4])
    c.hline(19, 24, 22, stl[4])  # toggle switches

    # Large Recessed Intake Louver Slats Grille (x=8..31, y=27..39)
    c.rect(8, 27, 31, 39, kur[0])
    for ly in range(28, 39, 2):
        c.hline(9, 30, ly, stl[4])
        c.hline(9, 30, ly + 1, kur[1])
        c.px(9, ly, stl[5])
    # Rust grime drip below louvers & yellow caution stencil
    c.vline(12, 38, 41, wod[3])
    c.vline(27, 37, 40, cha[3])
    c.hline(16, 23, 40, cha[5])

    # 4) Strapped External Cylindrical HEPA Filter Canister on Right (x=34..43, y=13..42)
    # Upper copper/steel elbow pipe connecting main scrubber to canister (y=11..15)
    c.rect(32, 11, 39, 14, kur[0])
    c.hline(33, 38, 12, cha[5])
    c.hline(33, 38, 13, cha[3])
    # Cylindrical filter body (x=34..43, y=15..42)
    c.rect(34, 15, 43, 42, kur[0])
    c.ellipse(38.5, 15.5, 4.5, 1.8, kur[0])
    c.ellipse(38.5, 15.5, 3.6, 1.2, til[5])  # top cap of blue-steel filter tank
    for fx in range(35, 43):
        rel = (fx - 35) / 7.0
        col = til[4] if rel < 0.28 else (til[3] if rel < 0.6 else (til[2] if rel < 0.85 else til[1]))
        c.vline(fx, 17, 41, col)
    # Two rusted steel clamping bands strapping the filter drum (y=22..23 & y=34..35)
    for by in (22, 34):
        c.hline(34, 43, by, kur[0])
        c.hline(35, 42, by + 1, stl[4])
        c.px(36, by + 1, aka[4])
    # Drain valve cock at bottom of filter
    c.rect(38, 42, 40, 44, aka[4])
    c.px(39, 42, aka[6])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-bnk-can — 48x48px (3x3, Class A)
# 비상 식량 통조림 선반 — Steel shelving unit stocked with rows of ration tins and water jugs.
# ---------------------------------------------------------------------------
def make_bnk_can() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mos = R["moss"]
    blu = R["blue"]
    gls = R["glass"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow
    c.ellipse(23.5, 45.0, 21.5, 2.2, ink[0])
    c.rect(5, 43, 42, 45, kur[0])

    # Back upright angle-iron posts (x=8, x=39, y=3..41) & dark back shadow grid
    c.rect(7, 5, 40, 42, kur[0])
    c.rect(8, 6, 39, 41, kur[1])
    # Cross-brace X wires on back of rack
    c.line(9, 8, 38, 39, stl[1])
    c.line(38, 8, 9, 39, stl[1])

    # Helper to draw a 3/4 steel shelf deck (top plane depth 4px + front lip 2px)
    def draw_shelf(y_top: int) -> None:
        c.rect(5, y_top, 42, y_top + 5, kur[0])
        c.rect(6, y_top + 1, 41, y_top + 3, stl[3])
        c.hline(6, 41, y_top + 1, stl[4])
        c.hline(5, 42, y_top + 4, stl[5])  # front lip highlight
        c.hline(5, 42, y_top + 5, stl[2])

    # 4 Shelf Tiers: Top roof shelf (y=3), Upper shelf (y=15), Mid shelf (y=27), Bottom shelf (y=39)
    draw_shelf(3)
    draw_shelf(15)
    draw_shelf(27)
    draw_shelf(39)

    # --- Top Roof Shelf Props (y=1..5): MRE Cardboard Ration Box & Loose Tin ---
    c.rect(10, 1, 24, 5, kur[0])
    c.rect(11, 1, 23, 2, cha[6])  # top plane of cardboard MRE carton
    c.rect(11, 3, 23, 4, cha[4])  # front face
    c.hline(13, 19, 3, wod[1])  # "MRE" stencil line
    # Spare tin cans on top-right
    for tx in (29, 34):
        c.rect(tx, 1, tx + 3, 5, kur[0])
        c.hline(tx + 1, tx + 2, 1, stl[6])
        c.rect(tx + 1, 2, tx + 2, 4, red[3] if tx == 29 else mos[3])

    # --- Tier 1 (Upper Shelf, y=9..16): Dense Double Row of Ration Tins (Olive, Red, Yellow labels) ---
    tin_specs = [
        (8, red[3], red[4]),
        (13, red[3], red[4]),
        (18, mos[3], mos[4]),
        (23, mos[3], mos[4]),
        (28, cha[5], cha[6]),
        (33, aka[4], aka[5]),
        (37, stl[3], stl[4]),
    ]
    for tx, body_c, hi_c in tin_specs:
        # Back row tin peeking 2px higher
        c.rect(tx, 9, tx + 3, 12, kur[0])
        c.hline(tx + 1, tx + 2, 9, stl[5])
        # Front row tin (y=10..16)
        c.rect(tx, 10, tx + 4, 16, kur[0])
        c.hline(tx + 1, tx + 3, 10, stl[6])  # gleaming tin lid
        c.rect(tx + 1, 11, tx + 3, 15, body_c)
        c.vline(tx + 1, 11, 15, hi_c)
        c.hline(tx + 1, tx + 3, 13, yel[4])  # paper label band

    # --- Tier 2 (Middle Shelf, y=20..28): Stacked Tall Spam/Bean Cans & Military Biscuit Tins ---
    # Left: 2 tall olive military spam/ration tins (x=8..14, x=15..21)
    for sx in (8, 15):
        c.rect(sx, 20, sx + 6, 28, kur[0])
        c.hline(sx + 1, sx + 5, 20, mos[5])  # top plane
        c.rect(sx + 1, 21, sx + 5, 27, mos[2])
        c.vline(sx + 1, 21, 27, mos[3])
        c.hline(sx + 2, sx + 4, 24, yel[4])  # stencil mark
    # Right: Pyramid stack of round ration cans (3 bottom + 2 top, x=23..39)
    for bx in (23, 28, 33):
        c.rect(bx, 23, bx + 4, 28, kur[0])
        c.hline(bx + 1, bx + 3, 23, stl[6])
        c.rect(bx + 1, 24, bx + 3, 27, red[2] if bx != 28 else cha[4])
        c.vline(bx + 1, 24, 27, red[4] if bx != 28 else cha[6])
    for ux in (25, 31):
        c.rect(ux, 19, ux + 4, 23, kur[0])
        c.hline(ux + 1, ux + 3, 19, stl[6])
        c.rect(ux + 1, 20, ux + 3, 22, red[3])

    # --- Tier 3 (Bottom Shelf, y=31..40): Heavy Blue Water Jugs & Wooden Ration Crate ---
    # Three 5-gallon translucent blue/cyan water jugs (x=8..14, 16..22, 24..30)
    for jx in (8, 16, 24):
        # White/red screw cap at top
        c.rect(jx + 2, 31, jx + 4, 32, red[3] if jx == 16 else wht_cap())
        # Jug shoulder & ribbed body
        c.rect(jx, 33, jx + 6, 40, kur[0])
        c.hline(jx + 1, jx + 5, 33, gls[5])
        c.rect(jx + 1, 34, jx + 5, 39, gls[3] if jx != 24 else blu[3])
        c.vline(jx + 1, 34, 39, gls[5])  # bright liquid/plastic highlight
        c.hline(jx + 1, jx + 5, 36, gls[2])  # molded rib
        c.px(jx + 5, 34, gls[1])  # handle hollow
    # Small wooden ration crate on bottom-right (x=32..39, y=33..40)
    c.rect(32, 33, 39, 40, kur[0])
    c.hline(33, 38, 33, ced[5])
    c.rect(33, 34, 38, 39, ced[3])
    c.hline(33, 38, 36, wod[2])

    # Front-left & Front-right Slotted Steel Uprights drawn last over shelf edges (x=4..6, x=41..43, y=3..45)
    for fx in (4, 41):
        c.rect(fx, 3, fx + 2, 45, kur[0])
        c.vline(fx + 1, 4, 44, stl[4] if fx == 4 else stl[3])
        for hy in range(6, 44, 3):
            c.px(fx + 1, hy, kur[1])  # slotted punch holes
        c.px(fx + 1, 18, wod[3])  # rust spot

    return c


def wht_cap() -> RGBA:
    return R["coolwhite"][5]


# ---------------------------------------------------------------------------
# 5. wl-w01-bnk-gen — 48x32px (3x2, Class B)
# 디젤 비상 발전기 — Heavy yellow-and-rust diesel generator block with exhaust muffler.
# ---------------------------------------------------------------------------
def make_bnk_gen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    wod = R["wood"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 22.0, 2.5, ink[0])
    c.rect(3, 27, 44, 29, kur[0])

    # Heavy I-beam steel skid base rails (x=3..44, y=24..29)
    c.rect(3, 24, 44, 28, kur[0])
    c.hline(4, 43, 25, stl[3])
    c.hline(4, 43, 26, kur[2])
    c.hline(4, 43, 27, stl[1])
    # Rubber vibration mounts & yellow/black hazard tips
    for mx in (6, 20, 32, 40):
        c.rect(mx, 25, mx + 2, 27, cha[5] if mx in (6, 40) else stl[4])

    # Vertical Exhaust Stack & Dark Steel Cylindrical Muffler on Left-Back (x=5..12, y=1..14)
    c.rect(6, 1, 8, 7, kur[0])  # vertical tailpipe with angled rain flap
    c.vline(7, 2, 6, stl[3])
    c.hline(5, 8, 1, stl[5])  # hinged exhaust rain cap
    # Horizontal ribbed cylindrical muffler (x=7..19, y=5..10)
    c.rect(7, 5, 19, 10, kur[0])
    c.hline(8, 18, 6, stl[4])
    c.hline(8, 18, 7, stl[2])
    c.hline(8, 18, 8, wod[2])  # heat-scorched rust underside
    c.vline(11, 6, 9, kur[1])
    c.vline(15, 6, 9, kur[1])

    # --- Main Yellow-and-Rust Diesel Engine Housing (x=5..31, y=8..24) ---
    # 3/4 Top Hood Plane (x=5..31, y=8..14)
    c.rect(5, 8, 31, 14, kur[0])
    c.rect(6, 9, 30, 13, cha[6])
    c.hline(6, 30, 9, cha[7])  # top-left bright yellow edge
    c.vline(6, 9, 13, cha[7])
    # Black/red fuel tank cap on top hood (x=23..26, y=9..11) + rust patches
    c.rect(23, 9, 26, 11, kur[0])
    c.rect(24, 9, 25, 10, red[3])
    c.rect(14, 11, 18, 13, cha[4])
    c.px(16, 12, wod[3])
    c.hline(6, 30, 13, cha[7])  # crisp 3/4 front top crease
    c.hline(5, 31, 14, kur[0])

    # Front Face of Diesel Housing (x=5..31, y=15..24)
    c.rect(5, 15, 31, 24, kur[0])
    c.rect(6, 15, 30, 23, cha[5])
    c.vline(6, 15, 23, cha[6])
    # Left radiator cooling louver grille (x=7..14, y=16..22)
    c.rect(7, 16, 14, 22, kur[0])
    for gy in range(17, 22, 2):
        c.hline(8, 13, gy, stl[3])
    # Center recessed engine inspection window showing cylinder block & pipes (x=16..22, y=16..22)
    c.rect(16, 16, 22, 22, kur[0])
    c.rect(17, 17, 21, 21, stl[2])
    c.hline(17, 21, 18, stl[4])
    c.hline(17, 20, 20, aka[4])  # copper fuel line
    # Right control panel on housing with dual analog volt/amp gauges & breaker (x=24..29, y=16..22)
    c.rect(24, 16, 29, 22, kur[0])
    c.rect(25, 17, 26, 18, wht[5])  # left gauge
    c.rect(28, 17, 28, 18, wht[5])  # right gauge
    c.px(25, 20, grn[4])
    c.px(27, 20, red[4])
    # Heavy rust weathering along bottom seam
    c.hline(13, 19, 23, cha[3])
    c.hline(25, 30, 23, wod[3])

    # --- Coupled Cylindrical Gunmetal Alternator Drum on Right (x=31..43, y=11..24) ---
    c.rect(31, 11, 43, 24, kur[0])
    # 3/4 Top curved barrel of alternator (y=12..16) with cooling fins
    c.rect(32, 12, 42, 14, stl[5])
    c.rect(32, 15, 42, 19, stl[3])
    c.rect(32, 20, 42, 23, stl[1])
    for fx in range(33, 41, 2):
        c.vline(fx, 13, 22, kur[1])
    # End bearing cap & thick orange/black power cables snaking out right
    c.rect(41, 14, 43, 21, stl[2])
    c.px(42, 17, cha[5])
    c.line(37, 23, 42, 27, kur[0])
    c.line(38, 23, 43, 27, aka[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-bnk-crt — 48x32px (3x2, Class B)
# 구형 CRT 벙커 단말기 — Steel console desk with glowing green phosphor CRT monitor.
# ---------------------------------------------------------------------------
def make_bnk_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kin = R["kinari"]
    grn = R["green"]
    fol = R["foliage"]
    cha = R["cha"]
    red = R["red"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.3, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # --- Heavy Steel Bunker Console Desk (x=3..44, y=11..29) ---
    # 3/4 Top Desktop Plane (x=3..44, y=11..19)
    c.rect(3, 11, 44, 19, kur[0])
    c.rect(4, 12, 43, 18, stl[3])
    c.hline(4, 43, 12, stl[5])  # top-back bevel
    c.vline(4, 12, 18, stl[5])  # left bevel
    c.hline(4, 43, 18, stl[4])  # crisp 3/4 front desk lip
    c.hline(3, 44, 19, kur[0])

    # Left & Right Steel Pedestal Cabinets + Center Kneehole Cavity (y=20..29)
    # Center kneehole shadow with hanging power cables (x=15..32, y=21..28)
    c.rect(15, 20, 32, 28, ink[0])
    c.line(18, 20, 23, 26, kur[2])
    c.line(29, 20, 25, 25, cha[4])
    # Left pedestal (x=4..14, y=20..29): 2 drawers
    c.rect(4, 20, 14, 29, kur[0])
    c.rect(5, 20, 13, 23, stl[2])
    c.rect(5, 25, 13, 28, stl[2])
    c.vline(5, 20, 28, stl[4])
    c.hline(8, 10, 21, stl[5])  # drawer pull
    c.hline(8, 10, 26, stl[5])
    # Right pedestal (x=33..43, y=20..29): mainframe tape/drive bay with blinking lights
    c.rect(33, 20, 43, 29, kur[0])
    c.rect(34, 20, 42, 28, stl[2])
    c.rect(35, 21, 41, 24, kur[1])  # floppy/tape drive slot
    c.hline(36, 40, 22, stl[4])
    c.px(36, 26, grn[4])
    c.px(38, 26, red[4])
    c.hline(39, 42, 27, wod[3])  # rust corner

    # --- Chunky Retro Bunker CRT Monitor on Left-Center of Desk (x=8..28, y=1..15) ---
    # 3/4 Top Casing of CRT (x=9..27, y=1..4)
    c.rect(9, 1, 27, 4, kur[0])
    c.rect(10, 2, 26, 3, kin[3])
    c.hline(10, 26, 2, kin[4])
    for vx in range(13, 25, 2):
        c.px(vx, 3, kin[1])  # top cooling vent slots
    # Front CRT Bezel Frame (x=8..28, y=4..15)
    c.rect(8, 4, 28, 15, kur[0])
    c.rect(9, 5, 27, 14, kin[2])
    c.vline(9, 5, 14, kin[4])
    c.hline(9, 27, 5, kin[4])

    # Glowing Green Phosphor Curved CRT Screen (x=11..24, y=6..12)
    c.rect(10, 6, 24, 13, kur[0])
    c.rect(11, 6, 23, 12, fol[0])
    c.rect(12, 7, 22, 11, grn[1])
    # Crisp glowing green phosphor terminal prompt lines & radar blip
    c.hline(12, 17, 7, grn[5])
    c.hline(12, 20, 9, grn[4])
    c.hline(12, 15, 11, grn[4])
    c.px(17, 11, grn[5])  # blinking cursor block
    c.rect(20, 7, 22, 9, fol[4])  # mini sector box
    c.px(21, 8, grn[5])
    # Subtle green phosphor ambient spill onto desk lip & keyboard below
    c.hline(12, 23, 15, grn[2])
    # Monitor power knob & green power LED on right bezel (x=25..26)
    c.px(26, 7, kin[0])
    c.px(26, 9, kin[0])
    c.px(26, 12, grn[5])

    # --- Clunky Mechanical Keyboard in Front of CRT (x=10..26, y=15..18) ---
    c.rect(10, 15, 26, 18, kur[0])
    c.rect(11, 16, 25, 17, kin[3])
    for kx in range(12, 25, 2):
        c.px(kx, 16, kin[5])
        c.px(kx, 17, kin[1])

    # --- Side Auxiliary Comms Box, Red Warning Beacon & Coffee Tin on Right (x=30..42, y=8..17) ---
    c.rect(30, 9, 39, 15, kur[0])
    c.hline(31, 38, 10, ibu[5])  # top plane
    c.rect(31, 11, 38, 14, ibu[2])
    c.px(32, 12, red[4])
    c.px(34, 12, cha[6])
    c.hline(36, 37, 12, grn[4])
    # Chipped enamel mug on front-right corner of desk (x=39..42, y=14..17)
    c.rect(39, 14, 42, 17, kur[0])
    c.rect(40, 15, 41, 16, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-bnk-lck — 48x48px (3x3, Class A)
# 벙커 군용 사물함 열 — Bank of three dented olive-gray metal lockers, one slightly ajar.
# ---------------------------------------------------------------------------
def make_bnk_lck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    strw = R["straw"]
    mos = R["moss"]
    cha = R["cha"]
    aka = R["aka"]
    wod = R["wood"]
    kin = R["kinari"]

    # Ground contact shadow
    c.ellipse(23.5, 45.0, 21.5, 2.2, ink[0])
    c.rect(5, 43, 42, 45, kur[0])

    # Main 3-Locker Bank Cabinet (x=5..42, y=4..44)
    # 3/4 Top Roof Plane (x=5..42, y=4..10)
    c.rect(5, 4, 42, 10, kur[0])
    c.rect(6, 5, 41, 9, strw[3])
    c.hline(6, 41, 5, strw[4])
    c.vline(6, 5, 9, strw[4])
    c.vline(17, 5, 9, strw[2])  # locker unit top seam 1
    c.vline(29, 5, 9, strw[2])  # locker unit top seam 2
    c.hline(5, 42, 9, strw[4])
    c.hline(5, 42, 10, kur[0])

    # Stowed military helmet & small taped ammo box sitting on top of lockers (y=1..7)
    # Olive combat helmet on left top (x=9..15, y=2..6)
    c.ellipse(12.0, 4.5, 3.5, 2.5, kur[0])
    c.ellipse(12.0, 4.2, 2.5, 1.7, mos[3])
    c.px(11, 3, mos[4])
    # Dented cardboard/tin box on right top (x=31..39, y=1..6)
    c.rect(31, 1, 39, 6, kur[0])
    c.hline(32, 38, 2, cha[6])
    c.rect(32, 3, 38, 5, cha[4])

    # Front Elevation of Three Lockers (x=5..42, y=11..44)
    c.rect(5, 11, 42, 44, kur[0])
    # Short steel legs at corners & center
    for lx in (6, 17, 29, 40):
        c.rect(lx, 42, lx + 1, 44, stl[2])
    c.rect(8, 43, 39, 44, ink[0])

    # Locker 1 (Left: x=6..17) & Locker 2 (Center: x=18..29) — Closed dented olive-gray doors
    for idx, x0 in enumerate((6, 18)):
        x1 = x0 + 11
        c.rect(x0, 11, x1, 41, kur[0])
        c.rect(x0 + 1, 12, x1 - 1, 40, strw[2])
        c.vline(x0 + 1, 12, 40, strw[3])
        c.hline(x0 + 1, x1 - 1, 12, strw[3])
        # Brass/white number plate near top
        c.rect(x0 + 4, 14, x0 + 7, 15, kin[4])
        # Upper louver vents (3 slots)
        for vy in (17, 19, 21):
            c.hline(x0 + 3, x1 - 3, vy, kur[1])
            c.hline(x0 + 3, x1 - 3, vy + 1, strw[3])
        # Recessed handle & padlock hasp on right edge of door
        c.rect(x1 - 3, 25, x1 - 2, 28, kur[1])
        c.px(x1 - 2, 26, stl[5])
        # Lower louver vents (3 slots)
        for vy in (33, 35, 37):
            c.hline(x0 + 3, x1 - 3, vy, kur[1])
            c.hline(x0 + 3, x1 - 3, vy + 1, strw[3])
        # Dents & rust streaks
        if idx == 0:
            c.line(x0 + 2, 26, x0 + 6, 29, strw[1])
            c.hline(x0 + 3, x0 + 6, 27, strw[3])
            c.vline(x0 + 2, 37, 40, wod[3])
        else:
            c.rect(x0 + 2, 23, x0 + 4, 24, mos[2])  # faded sticker
            c.vline(x1 - 2, 35, 40, cha[3])

    # Locker 3 (Right: x=30..41) — Slightly Ajar! Door swings forward-right revealing dark interior
    # Dark interior gap on left side of locker 3 opening (x=30..33, y=12..40)
    c.rect(30, 11, 41, 41, kur[0])
    c.rect(31, 12, 34, 40, ink[0])
    # Glimpse of hanging orange/brown jacket sleeve & yellow hazard strap inside dark crack!
    c.vline(32, 18, 28, cha[5])
    c.vline(33, 19, 29, aka[4])
    c.rect(31, 37, 33, 39, wod[4])  # boot toe peeking at bottom

    # Angled ajar locker door projecting 2px forward/down on left edge (x=34..43, y=12..42)
    c.rect(34, 12, 43, 42, kur[0])
    c.rect(35, 13, 42, 41, strw[2])
    c.vline(35, 13, 41, strw[4])  # bright lit edge of swung-out door!
    c.rect(37, 15, 40, 16, kin[4])
    for vy in (18, 20, 22, 34, 36, 38):
        c.hline(36, 41, vy, kur[1])
        c.hline(36, 41, vy + 1, strw[3])
    c.rect(35, 26, 36, 29, stl[5])  # latch edge on left of right-hinged ajar door

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-bnk-aid — 32x32px (2x2, Class C)
# 응급 구급 벽장 — White-enamel metal first-aid cabinet with chipped red cross emblem.
# ---------------------------------------------------------------------------
def make_bnk_aid() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    wod = R["wood"]
    gls = R["glass"]

    # Ground/base shadow
    c.ellipse(15.5, 29.0, 12.0, 2.0, ink[0])
    c.rect(5, 27, 26, 29, kur[0])

    # 3/4 White-Enamel Metal First-Aid Cabinet (x=4..27, y=3..28)
    # 3/4 Top Plane (x=4..27, y=3..8)
    c.rect(4, 3, 27, 8, kur[0])
    c.rect(5, 4, 26, 7, wht[5])
    c.hline(5, 26, 4, wht[6])
    c.vline(5, 4, 7, wht[6])
    # Chipped enamel rust spot on top-right corner + small antiseptic bottle sitting on top left
    c.rect(23, 5, 26, 7, wod[3])
    c.px(25, 6, cha[3])
    # Small amber iodine bottle & bandage roll resting on top-left corner (x=7..12, y=1..5)
    c.rect(7, 1, 10, 5, kur[0])
    c.px(8, 1, wht[6])
    c.rect(8, 2, 9, 4, cha[5])
    c.rect(11, 3, 14, 5, kur[0])
    c.rect(12, 3, 13, 4, cwh[5])

    c.hline(4, 27, 8, wht[6])  # crisp 3/4 front top crease
    c.hline(4, 27, 9, kur[0])

    # Front Vertical Cabinet Body & Recessed Door (x=4..27, y=10..28)
    c.rect(4, 10, 27, 28, kur[0])
    c.rect(5, 10, 26, 27, cwh[3])
    c.vline(5, 10, 27, wht[5])
    c.vline(26, 10, 27, cwh[1])

    # Inset cabinet door frame (x=7..24, y=11..25)
    c.frame(7, 11, 24, 25, cwh[1])
    c.rect(8, 12, 23, 24, wht[4])
    c.vline(8, 12, 24, wht[5])
    c.hline(8, 23, 12, wht[5])

    # Bold Chipped Red Cross Emblem in center of door (cx=15..16, cy=18)
    c.rect(14, 14, 17, 22, mpl[3])
    c.rect(11, 17, 20, 19, mpl[3])
    c.rect(14, 14, 16, 21, red[3])
    c.rect(11, 17, 19, 18, red[3])
    c.hline(14, 16, 14, red[4])
    c.hline(11, 13, 17, red[4])
    # Chipped paint scratch cutting across lower-right arm of red cross
    c.px(18, 18, cwh[3])
    c.px(16, 20, cwh[2])

    # Metal thumb-turn latch on right of door + hinges on left
    c.rect(22, 17, 23, 19, kur[0])
    c.px(22, 18, stl[6])
    c.rect(6, 13, 7, 14, stl[3])
    c.rect(6, 22, 7, 23, stl[3])

    # Rust chips & grime along bottom corners of white enamel
    c.rect(5, 25, 8, 27, wod[3])
    c.px(6, 26, cha[3])
    c.rect(23, 26, 26, 27, wod[2])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-bnk-shw — 32x48px (2x3, Class A)
# 녹슨 간이 샤워 부스 — Corrugated metal bunker shower stall with overhead copper pipe.
# ---------------------------------------------------------------------------
def make_bnk_shw() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wod = R["wood"]
    kin = R["kinari"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(15.5, 45.0, 13.5, 2.2, ink[0])
    c.rect(4, 43, 27, 45, kur[0])

    # --- 3/4 Corrugated Metal Stall Walls (Back wall + Left side wall + Right post) ---
    # Top rim thickness of U-shaped stall walls (x=4..27, y=5..9)
    c.rect(4, 5, 27, 9, kur[0])
    c.hline(5, 26, 6, stl[5])  # back wall top thickness
    c.vline(5, 6, 39, stl[5])  # left side wall outer highlight
    c.vline(6, 7, 39, stl[3])
    c.vline(26, 6, 39, stl[3])  # right side post

    # Back interior corrugated iron wall visible inside open stall front (x=7..25, y=8..38)
    for x in range(7, 26):
        rib = (x % 3)
        col = stl[2] if rib == 0 else (stl[3] if rib == 1 else kur[2])
        c.vline(x, 8, 38, col)
    # Rust patches & water stain streaks down back corrugated wall
    c.rect(9, 28, 13, 37, wod[2])
    c.vline(11, 24, 37, cha[3])
    c.rect(19, 31, 23, 38, wod[2])

    # Overhead Copper Water Supply Pipe & Conical Brass Showerhead (y=2..13)
    # Riser pipe coming up left side & arching over top into center showerhead
    c.vline(8, 3, 36, kur[0])
    c.vline(9, 3, 36, cha[5])
    c.vline(10, 4, 36, aka[3])
    c.rect(8, 2, 17, 4, kur[0])
    c.hline(9, 16, 3, cha[6])
    # Downspout & flared showerhead bell at cx=16, y=4..9
    c.vline(16, 4, 7, cha[5])
    c.rect(14, 7, 18, 9, kur[0])
    c.hline(15, 17, 8, cha[6])
    c.hline(14, 18, 9, stl[5])
    # Two glinting water droplets beneath showerhead
    c.px(15, 11, gls[6])
    c.px(17, 13, gls[5])

    # Red Valve Handwheel on Left Interior Pipe (x=8..12, y=21..24) + Small Soap Shelf
    c.rect(8, 21, 12, 24, kur[0])
    c.rect(9, 22, 11, 23, red[3])
    c.px(10, 22, red[4])
    # Small welded soap tray on back wall (x=18..22, y=23..25)
    c.rect(18, 24, 22, 25, stl[4])
    c.hline(19, 21, 23, cha[6])  # yellow soap bar

    # Drawn-aside Tattered Translucent/Dirty Plastic Shower Curtain on Right (x=20..26, y=8..38)
    c.hline(7, 25, 8, stl[5])  # curtain rod across front opening
    for rx in range(9, 25, 3):
        c.px(rx, 8, cha[6])  # curtain rings
    c.rect(20, 9, 25, 38, kur[0])
    for cx_c in range(21, 25):
        c.vline(cx_c, 9, 37, kin[3] if cx_c % 2 == 1 else kin[2])
    c.hline(21, 24, 23, cha[5])  # tie-back strap holding curtain gathered right
    # Jagged tattered hem at bottom of curtain
    c.px(22, 37, kur[1])
    c.px(24, 36, wod[3])

    # --- Bottom 3/4 Rusted Steel Shower Pan Basin & Drain Grate (x=4..27, y=38..44) ---
    c.rect(4, 38, 27, 44, kur[0])
    # Basin interior floor with dark drain grate
    c.rect(6, 38, 25, 40, con[2])
    c.rect(13, 38, 18, 40, kur[0])
    c.px(14, 39, stl[3])
    c.px(16, 39, stl[3])
    # Front raised curb lip of shower tray (y=41..43)
    c.hline(5, 26, 41, stl[5])
    c.hline(5, 26, 42, stl[3])
    c.hline(5, 26, 43, wod[3])  # rusted bottom seam

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-bnk-vnt — 32x32px (2x2, Class D, decal: true)
# 벙커 바닥 환풍구 — Flat bolted steel ventilation grate decal.
# ---------------------------------------------------------------------------
def make_bnk_vnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    wod = R["wood"]

    # Flat flush-mounted floor grate decal (soft beveled concrete/grime perimeter, zero vertical box wall)
    c.rect(3, 3, 28, 28, kur[1])
    # Chipped outer concrete/dirt transition pixels so decal sits flush on floor
    for corner_x, corner_y in ((3, 3), (28, 3), (3, 28), (28, 28)):
        c.px(corner_x, corner_y, None)
    c.hline(8, 23, 2, con[1])
    c.hline(9, 22, 29, kur[0])
    c.vline(2, 8, 23, con[1])
    c.vline(29, 9, 22, kur[0])

    # Wide Bolted Steel Outer Flange Frame (x=4..27, y=4..27)
    c.rect(4, 4, 27, 27, stl[2])
    c.hline(4, 27, 4, stl[4])  # subtle top-left flush bevel catchlight
    c.vline(4, 4, 27, stl[4])
    c.hline(4, 27, 27, kur[0])
    c.vline(27, 4, 27, kur[0])

    # Rust stains on steel flange
    c.rect(19, 4, 24, 6, wod[3])
    c.rect(5, 22, 9, 26, wod[2])
    c.px(21, 5, cha[3])

    # 8 Flush Hex Bolts around outer steel flange
    for bx, by in ((6, 6), (15, 6), (25, 6), (6, 15), (25, 15), (6, 25), (16, 25), (25, 25)):
        c.px(bx, by, stl[5])
        c.px(bx + 1, by, kur[0])

    # Recessed Dark Ventilation Shaft Pit (x=8..23, y=8..23)
    c.rect(8, 8, 23, 23, ink[0])
    c.hline(8, 23, 8, kur[0])
    c.vline(8, 8, 23, kur[0])
    c.hline(9, 23, 23, stl[3])  # inner bottom rim catchlight
    c.vline(23, 9, 23, stl[3])

    # Heavy Horizontal Steel Grate Louver Bars + Center Cross Support Rib
    for gy in range(10, 23, 3):
        c.hline(9, 22, gy, stl[3])
        c.hline(9, 22, gy + 1, stl[1])
    # Vertical support Spine bars at x=13 and x=18
    for vx in (13, 18):
        c.vline(vx, 9, 22, stl[2])
        for gy in range(10, 23, 3):
            c.px(vx, gy, stl[4])
    # Small rust spot on center grate bar
    c.hline(14, 16, 16, wod[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-bnk-dor", 3, 3, "Class A", make_bnk_dor),
    ("wl-w01-bnk-bed", 3, 3, "Class A", make_bnk_bed),
    ("wl-w01-bnk-air", 3, 3, "Class A", make_bnk_air),
    ("wl-w01-bnk-can", 3, 3, "Class A", make_bnk_can),
    ("wl-w01-bnk-gen", 3, 2, "Class B", make_bnk_gen),
    ("wl-w01-bnk-crt", 3, 2, "Class B", make_bnk_crt),
    ("wl-w01-bnk-lck", 3, 3, "Class A", make_bnk_lck),
    ("wl-w01-bnk-aid", 2, 2, "Class C", make_bnk_aid),
    ("wl-w01-bnk-shw", 2, 3, "Class A", make_bnk_shw),
    ("wl-w01-bnk-vnt", 2, 2, "Class D (decal)", make_bnk_vnt),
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
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b04 Underground Bunker Quarters (4x QA + 1x | wasteland-ruins.json)",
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
