#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b07.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b07
Title: 지하 정비 덕트·폐기물 처리·슬럼 구역 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-und-pipe (4x2 = 64x32, Class A)
# Heavy weathered industrial utility conduits wrapped with patched clamps and valves.
# ---------------------------------------------------------------------------
def make_und_pipe() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]
    mid = R["midori"]
    tea = R["teal"]
    gla = R["glass"]
    kin = R["kinari"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow under pipe rack & stanchions
    c.rect(5, 28, 61, 29, asp[0])
    for sx in (8, 30, 50):
        c.rect(sx + 1, 29, sx + 6, 30, asp[0])
        c.hline(sx + 2, sx + 5, 31, asp[1])

    # Rear saddle stanchion uprights (x=8..13, 30..35, 50..55)
    for sx in (8, 30, 50):
        c.rect(sx, 4, sx + 5, 29, kur[0])
        c.rect(sx + 1, 5, sx + 4, 28, kur[2])
        c.vline(sx + 1, 5, 28, stl[3])

    # --- Tier 1 (Rear-Top, y=4..13): Heavy Rusted Primary Sewage/Drain Conduit ---
    pipe1_rows = [
        kur[0],  # y=4  top dark outline
        stl[4],  # y=5  upper bevel
        ibu[6],  # y=6  sunlit top-left cylindrical ridge
        stl[5],  # y=7  broad top plane
        stl[3],  # y=8  mid cylinder
        stl[2],  # y=9  lower mid
        kur[2],  # y=10 core shadow
        kur[1],  # y=11 lower curve
        kur[0],  # y=12 bottom outline
    ]
    for dy, col in enumerate(pipe1_rows):
        c.hline(3, 60, 4 + dy, col)
    # Rounded end-flange caps at left (x=1..3) and right (x=60..62)
    for fx0, fx1 in ((1, 3), (60, 62)):
        c.rect(fx0, 3, fx1, 13, kur[0])
        c.rect(fx0 + (1 if fx0 == 1 else 0), 4, fx1 - (0 if fx0 == 1 else 1), 12, stl[3])
        c.hline(fx0 + 1, fx1 - 1, 5, ibu[6])
        c.hline(fx0 + 1, fx1 - 1, 6, stl[5])
        c.px(fx0 + 1, 4, whi[5])

    # Rust & oxidation patches on primary pipe
    for rx, ry, rc in [
        (7, 6, cha[5]), (8, 7, cha[4]), (9, 8, cha[3]), (10, 7, cha[4]),
        (19, 8, cha[3]), (20, 9, cha[2]), (21, 7, cha[4]),
        (43, 6, cha[5]), (44, 7, cha[4]), (45, 8, cha[3]), (46, 9, cha[2]),
        (55, 7, cha[4]), (56, 8, cha[3]),
    ]:
        c.px(rx, ry, rc)

    # --- Tier 2 (Mid-Forward, y=11..17): Oxidized Copper/Amber High-Pressure Steam Line ---
    pipe2_rows = [
        cha[1],  # y=11
        org[4],  # y=12 sunlit copper top
        org[5],  # y=13 bright specular highlight
        org[3],  # y=14 mid copper
        cha[3],  # y=15 lower oxidized bronze
        cha[1],  # y=16 bottom shadow
    ]
    for dy, col in enumerate(pipe2_rows):
        c.hline(3, 60, 11 + dy, col)
    # Fiberglass insulation tape wrap patch at x=45..50
    for wx in range(45, 51):
        c.vline(wx, 11, 16, kin[1] if wx in (45, 50) else (kin[4] if wx % 2 == 0 else kin[3]))
        if wx not in (45, 50):
            c.px(wx, 12, kin[5])

    # --- Tier 3 (Front-Bottom, y=16..25): Thick Weathered Slate-Teal Coolant Conduit ---
    pipe3_rows = [
        mid[0],  # y=16 back-top groove shadow
        mid[3],  # y=17 upper bevel
        tea[3],  # y=18 sunlit 3/4 top band
        mid[4],  # y=19 bright teal-steel sheen
        mid[3],  # y=20 front upper face
        mid[2],  # y=21 front mid
        mid[1],  # y=22 core shadow
        kur[1],  # y=23 reflected under-curve
        kur[0],  # y=24 bottom outline
    ]
    for dy, col in enumerate(pipe3_rows):
        c.hline(3, 60, 16 + dy, col)
    for fx0, fx1 in ((1, 3), (60, 62)):
        c.rect(fx0, 15, fx1, 25, kur[0])
        c.rect(fx0 + (1 if fx0 == 1 else 0), 16, fx1 - (0 if fx0 == 1 else 1), 24, mid[2])
        c.hline(fx0 + 1, fx1 - 1, 17, mid[4])
        c.hline(fx0 + 1, fx1 - 1, 18, tea[3])

    # Grime & rust streaks on lower conduit
    for gx, gy, gc in [
        (14, 20, cha[3]), (15, 21, cha[2]), (26, 19, cha[3]), (27, 20, cha[3]),
        (27, 21, cha[2]), (38, 20, cha[3]), (39, 21, cha[2]), (48, 20, mid[1]),
    ]:
        c.px(gx, gy, gc)

    # Heavy Bolted Floor Saddle Brackets & Clamp Straps (x=8..13, 30..35, 50..55)
    for sx in (8, 30, 50):
        # Vertical steel U-straps clamping all 3 pipes
        c.vline(sx + 1, 4, 25, kur[1])
        c.vline(sx + 2, 4, 25, ibu[5])
        c.vline(sx + 3, 4, 25, stl[3])
        c.px(sx + 2, 6, whi[5])
        c.px(sx + 2, 18, whi[5])
        # Heavy 3/4 floor anchor footplate (y=25..29)
        c.rect(sx - 1, 25, sx + 6, 29, kur[0])
        c.hline(sx, sx + 5, 26, ibu[5])
        c.hline(sx, sx + 5, 27, stl[3])
        c.hline(sx, sx + 5, 28, kur[2])
        c.px(sx, 26, whi[5])
        c.px(sx + 5, 26, whi[5])

    # Bolted Intermediate Flange Rings at x=18..20 and x=41..43
    for fx in (18, 41):
        c.rect(fx, 3, fx + 2, 25, kur[0])
        c.vline(fx + 1, 4, 12, ibu[5])
        c.vline(fx + 1, 16, 24, stl[4])
        for by in (5, 9, 17, 22):
            c.px(fx + 1, by, whi[5])

    # Patched Sheet-Metal Repair Clamp Plate on Upper Pipe (x=23..29, y=5..11)
    c.rect(23, 5, 29, 11, cha[1])
    c.rect(24, 6, 28, 10, cha[4])
    c.hline(24, 28, 6, aka[6])
    for rx, ry in ((24, 7), (28, 7), (24, 9), (28, 9)):
        c.px(rx, ry, whi[5])

    # Top-Mounted Analog Pressure Gauge (x=13..17, y=1..6)
    c.vline(15, 5, 7, org[4])  # brass stem
    c.rect(13, 1, 17, 5, kur[0])
    c.rect(14, 2, 16, 4, whi[6])
    c.px(15, 3, red[3])  # gauge needle
    c.px(16, 2, red[3])

    # Red Shutoff Handwheel Valve in 3/4 View (x=34..40, y=4..11)
    c.rect(36, 9, 38, 12, org[3])  # brass valve bonnet
    c.ellipse(37.0, 7.0, 3.2, 2.8, red[1])
    c.ellipse(37.0, 7.0, 2.4, 2.0, red[3])
    c.px(35, 6, red[4])
    c.px(36, 5, aka[6])
    c.px(37, 5, red[4])
    c.px(37, 7, whi[5])  # central spindle nut
    c.px(36, 7, kur[0])
    c.px(38, 7, kur[0])

    # Small Bleed Petcock & Glowing Cyan Coolant Drip on Right (x=56..58, y=18..28)
    c.rect(56, 18, 58, 21, kur[0])
    c.px(57, 19, org[5])
    c.px(57, 20, org[3])
    c.px(57, 25, tea[4])
    c.px(57, 27, gla[5])
    c.hline(56, 58, 29, tea[2])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-und-comp (3x3 = 48x48, Class A)
# Gritty dark-steel trash compactor housing with warning stripes and crushed scrap bin.
# ---------------------------------------------------------------------------
def make_und_comp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    gre = R["green"]
    gla = R["glass"]
    tea = R["teal"]
    til = R["tile"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 43, 32, 45, asp[0])
    c.rect(31, 44, 46, 46, asp[0])
    c.hline(33, 45, 47, asp[1])

    # --- Main Hydraulic Compactor Housing (x=2..31, y=5..43) ---
    c.rect(2, 5, 31, 43, kur[0])

    # 3/4 Top Roof Deck (x=3..30, y=6..16 -> 11px deep top plane)
    c.rect(3, 6, 30, 15, stl[3])
    c.hline(3, 30, 6, ibu[5])    # sunlit back-left bevel
    c.vline(3, 6, 15, ibu[5])
    c.rect(4, 7, 29, 14, kur[3])
    c.hline(3, 30, 16, ibu[6])   # crisp 3/4 front roof lip
    c.hline(3, 30, 17, kur[0])   # overhang shadow seam

    # Recessed exhaust louver vent on upper-right roof (x=24..28, y=8..13)
    c.rect(24, 8, 28, 13, kur[1])
    for ly in (9, 11, 13):
        c.hline(25, 27, ly, kur[0])
        c.hline(25, 27, ly - 1, stl[4])

    # Twin Top-Mounted Hydraulic Ram Cylinders & Chrome Pistons (x=6..12 and x=16..22, y=2..14)
    for cx0 in (6, 16):
        # Upper hydraulic cap protruding above roof silhouette (y=2..6)
        c.rect(cx0, 2, cx0 + 5, 8, kur[0])
        c.rect(cx0 + 1, 3, cx0 + 4, 7, kur[2])
        c.hline(cx0 + 1, cx0 + 4, 3, org[4])  # orange cylinder crown
        c.vline(cx0 + 1, 4, 7, stl[4])
        # Gleaming vertical chrome piston rods plunging into roof deck (y=8..13)
        c.rect(cx0 + 1, 8, cx0 + 4, 13, kur[1])
        c.vline(cx0 + 2, 8, 12, whi[6])
        c.vline(cx0 + 3, 8, 12, ibu[5])
        c.rect(cx0, 12, cx0 + 5, 14, kur[0])
        c.hline(cx0 + 1, cx0 + 4, 13, stl[4])

    # Braided amber hydraulic hose connecting twin cylinders
    c.hline(12, 15, 5, cha[1])
    c.hline(12, 15, 4, org[4])

    # --- Front Elevation of Compactor (x=3..30, y=18..42) ---
    c.rect(3, 18, 30, 42, kur[2])
    c.vline(3, 18, 42, stl[3])   # sunlit left edge
    c.vline(30, 18, 42, kur[1])  # shaded right edge

    # Hazard Warning Chevron Header Bar (x=4..29, y=18..21)
    for hy in range(18, 22):
        for hx in range(4, 30):
            stripe = ((hx + hy) // 3) % 2
            if stripe == 0:
                c.px(hx, hy, org[5] if hy == 18 else org[4])
            else:
                c.px(hx, hy, kur[1] if hy < 21 else kur[0])
    c.hline(3, 30, 22, kur[0])

    # Armored Compaction Hopper Window (x=5..22, y=23..32)
    c.rect(5, 23, 22, 32, kur[0])
    c.rect(6, 24, 21, 31, gla[0])
    # Heavy yellow-orange press ram plate crushing scrap inside chamber!
    c.rect(7, 24, 20, 26, org[3])
    c.hline(7, 20, 26, org[5])
    # Crushed metallic debris visible below ram inside chamber (y=27..31)
    for sx, sy, sc in [
        (7, 29, stl[4]), (8, 28, ibu[5]), (9, 30, cha[3]), (10, 29, tea[3]),
        (11, 28, stl[3]), (12, 30, org[3]), (13, 29, til[4]), (14, 28, ibu[4]),
        (15, 30, tea[4]), (16, 29, cha[4]), (17, 28, stl[5]), (18, 30, stl[3]),
        (19, 29, org[4]), (20, 30, kur[2]),
    ]:
        c.px(sx, sy, sc)
    # Protective vertical steel window bars & glass glare
    for bx in (10, 14, 18):
        c.vline(bx, 24, 31, stl[3])
    c.px(7, 25, gla[5])
    c.px(8, 24, gla[6])
    c.hline(6, 21, 32, stl[4])  # sunlit bottom window sill

    # Side Operator Control Box (x=24..29, y=23..33)
    c.rect(24, 23, 29, 33, kur[0])
    c.rect(25, 24, 28, 32, stl[2])
    c.px(26, 25, gre[4])        # green active LED
    c.px(27, 25, org[4])        # amber pressure LED
    c.rect(26, 27, 27, 28, red[3])  # emergency stop button
    c.px(26, 27, red[4])
    c.hline(25, 28, 30, kur[0])
    c.px(27, 31, whi[5])        # key switch

    # Lower Heavy Ribbed Access Hatch & Rust Grime (x=5..28, y=34..41)
    c.rect(5, 34, 28, 41, kur[0])
    c.rect(6, 35, 27, 40, kur[3])
    for ry in (36, 38, 40):
        c.hline(7, 26, ry, stl[3])
        c.hline(7, 26, ry - 1, kur[1])
    # Rust & oil streaks down front
    for rx, ry, rc in [
        (8, 33, cha[3]), (8, 34, cha[2]), (19, 33, cha[3]), (19, 35, cha[3]),
        (20, 36, cha[2]), (12, 39, cha[2]), (13, 40, cha[3]),
    ]:
        c.px(rx, ry, rc)

    # Heavy Bolted Leveling Feet (y=42..44)
    for fx in (3, 26):
        c.rect(fx, 42, fx + 4, 44, kur[0])
        c.hline(fx + 1, fx + 3, 43, stl[4])

    # --- Docked Open-Top Crushed Scrap Roll-Out Bin (x=30..45, y=18..45) ---
    # Discharge chute collar linking compactor to bin (x=29..32, y=24..34)
    c.rect(29, 24, 32, 35, kur[0])
    c.vline(30, 25, 34, stl[3])

    # Bin 3/4 Open Rim & Interior (x=31..45, y=18..28)
    c.rect(31, 18, 45, 43, kur[0])
    c.rect(32, 19, 44, 27, kur[1])  # dark bin interior
    c.hline(31, 45, 18, stl[4])     # rear bin rim
    c.vline(31, 18, 28, stl[5])     # left rim

    # Overflowing Compressed Scrap Metal Cubes inside Open Bin Mouth (y=17..27)
    # Cube 1 (left-rear metallic bale)
    c.rect(33, 18, 38, 23, stl[3])
    c.hline(33, 38, 18, whi[5])
    c.px(35, 20, tea[3])
    c.px(36, 21, cha[4])
    # Cube 2 (right-rear rusted copper/alloy bale protruding slightly above rim!)
    c.rect(38, 17, 43, 23, cha[3])
    c.hline(38, 43, 17, org[4])
    c.px(40, 19, stl[5])
    c.px(41, 20, kur[1])
    # Cube 3 (front compressed scrap layer)
    c.rect(33, 22, 43, 27, til[2])
    c.hline(34, 39, 22, ibu[6])
    c.px(35, 24, org[4])
    c.px(38, 25, tea[4])
    c.px(41, 24, stl[5])
    c.px(42, 26, cha[3])

    # Front lip of bin mouth (y=28)
    c.hline(31, 45, 28, ibu[6])
    c.hline(31, 45, 29, kur[0])

    # Ribbed Front Wall of Scrap Bin (x=32..44, y=30..42)
    c.rect(32, 30, 44, 42, stl[2])
    c.vline(32, 30, 42, stl[4])
    c.vline(44, 30, 42, kur[1])
    for vx in (35, 38, 41):
        c.vline(vx, 31, 41, kur[1])
        c.vline(vx + 1, 31, 41, stl[3])
    # Stenciled amber recycling/hazard mark on bin side
    c.rect(36, 33, 40, 36, org[4])
    c.px(38, 34, kur[1])
    c.px(37, 35, kur[1])

    # Heavy Swivel Caster Wheels under Bin (y=43..45)
    for wx in (33, 41):
        c.rect(wx, 43, wx + 2, 45, kur[0])
        c.px(wx + 1, 44, stl[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-und-scrap (3x2 = 48x32, Class A)
# Jumbled salvage pile of cracked hull plating, tangled cables, and broken bot shells.
# ---------------------------------------------------------------------------
def make_und_scrap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gla = R["glass"]
    blu = R["blue"]
    tea = R["teal"]
    gre = R["green"]
    til = R["tile"]
    asp = R["asphalt"]
    tar = R["tarmac"]

    # Organic mound ground contact shadow (non-rectangular!)
    c.ellipse(23.5, 24.5, 19.5, 5.5, asp[0])
    c.ellipse(34.0, 25.0, 10.0, 4.2, asp[0])
    c.ellipse(12.0, 25.5, 9.5, 4.0, tar[0])

    # --- 1) Rear Struts & Tangled Under-Pile Conduit Loops ---
    c.line(8, 10, 18, 4, kur[0])
    c.line(8, 11, 18, 5, stl[3])
    c.line(9, 11, 18, 6, ibu[5])
    # Bent copper pipe sticking out back-center (x=19..26, y=3..9)
    c.line(20, 9, 24, 3, cha[1])
    c.line(20, 8, 23, 3, org[4])
    c.px(24, 3, kur[0])

    # --- 2) Left Mound: Tilted Cracked Hull Armor Plate (x=4..24, y=6..22) ---
    # Stepped diagonal polygon plate in 3/4 view (not a rectangle!)
    for py in range(6, 22):
        lx = max(4, 9 - (py - 6) // 2)
        rx = min(24, 20 + (py - 6) // 3)
        c.hline(lx, rx, py, kur[0])
        if 7 <= py <= 20:
            # 3/4 tilted plate surface shading
            surf = ibu[6] if py <= 9 else (stl[5] if py <= 13 else (stl[4] if py <= 17 else stl[2]))
            c.hline(lx + 1, rx - 1, py, surf)
    # Thick front-bottom armor bevel lip (y=19..21)
    c.hline(5, 22, 19, whi[5])
    c.hline(5, 22, 20, stl[2])
    c.hline(6, 23, 21, kur[1])

    # Faded orange hull sector stripe across armor plate
    for py in range(10, 14):
        c.hline(8, 20, py, org[4] if py < 12 else org[3])
    # Jagged plasma-crack fissure splitting the hull plate diagonally
    for cx_f, cy_f in [(13, 7), (14, 8), (14, 9), (15, 10), (15, 11), (16, 12), (15, 13), (16, 14), (17, 15), (17, 16)]:
        c.px(cx_f, cy_f, kur[0])
        c.px(cx_f - 1, cy_f, cha[2])  # scorched edge
        c.px(cx_f + 1, cy_f, whi[5])  # chipped metal glint
    # Rivet dots along hull plate left edge
    for ry in (9, 12, 15, 18):
        c.px(7, ry, kur[1])

    # --- 3) Right Mound: Broken Maintenance Drone Carapace & Bent Servo Arm (x=22..44, y=6..22) ---
    # Bent articulated manipulator arm jutting out to right (x=37..45, y=10..18)
    c.line(37, 14, 43, 10, kur[0])
    c.line(37, 13, 42, 10, stl[5])
    c.rect(42, 9, 44, 11, org[3])   # orange servo elbow joint
    c.line(43, 11, 45, 16, kur[1])  # broken claw pincer
    c.line(42, 12, 43, 17, stl[4])

    # Rounded domed bot head/chassis shell tilted 3/4 (cx=31, cy=14, rx=8.5, ry=7.0)
    c.ellipse(31.0, 14.0, 8.6, 7.0, kur[0])
    c.ellipse(31.0, 13.8, 7.6, 6.0, cwh[2])
    c.ellipse(29.8, 12.0, 6.0, 4.2, cwh[4])
    c.ellipse(28.5, 10.5, 3.8, 2.4, whi[6])  # sunlit dome highlight
    # Blue-slate drone trim band
    c.hline(25, 37, 15, til[3])
    c.hline(25, 37, 16, til[2])

    # Cracked dark optic visor across drone face (x=26..36, y=12..15)
    c.rect(26, 12, 36, 15, kur[0])
    c.rect(27, 13, 35, 14, gla[0])
    # Left optic flickering bright cyan; right optic shattered & dead
    c.rect(28, 13, 29, 14, gla[5])
    c.px(28, 13, whi[6])
    c.px(33, 13, cha[3])  # burnt out spark socket
    # Cracked shell fracture on top-right of dome
    c.px(33, 9, kur[0])
    c.px(34, 10, kur[0])
    c.px(34, 11, kur[1])

    # --- 4) Foreground Salvage Clutter: Busted PCB, Ribbed Canister & Tangled Cables ---
    # Dented ribbed thruster canister at front-left (x=6..16, y=20..27)
    c.rect(6, 20, 16, 26, kur[0])
    c.rect(7, 21, 15, 25, kur[3])
    c.hline(7, 15, 21, ibu[5])
    for rx in (9, 11, 13):
        c.vline(rx, 21, 25, kur[1])
        c.vline(rx + 1, 21, 24, stl[4])
    c.px(8, 23, cha[4])

    # Exposed green circuit board slab in center-front (x=17..26, y=19..26)
    c.rect(17, 19, 26, 26, kur[0])
    c.rect(18, 20, 25, 25, gre[1])
    c.hline(18, 24, 20, gre[3])
    # Gold/amber IC pins & dark microchip
    c.rect(20, 22, 22, 24, kur[1])
    for gx, gy in [(19, 21), (23, 21), (24, 23), (19, 24), (23, 24)]:
        c.px(gx, gy, org[5])
    c.px(21, 21, tea[4])

    # Snaking tangled blue, cyan & orange cables spilling across deck
    for cx_w, cy_w, wc in [
        (3, 24, kur[1]), (4, 25, blu[3]), (5, 26, blu[4]), (6, 27, blu[3]),
        (15, 26, org[4]), (16, 27, org[5]), (17, 27, org[4]), (18, 28, cha[3]),
        (26, 24, gla[4]), (27, 25, gla[5]), (28, 26, gla[5]), (29, 27, gla[4]),
        (30, 27, tea[3]), (31, 26, tea[4]), (32, 25, gla[5]),
        (34, 22, org[3]), (35, 23, org[4]), (36, 24, org[4]), (37, 25, org[3]),
        (38, 25, stl[5]),  # loose metal plug tip
        (39, 21, kur[1]), (40, 22, blu[3]), (41, 23, blu[4]), (42, 23, ibu[5]),
    ]:
        c.px(cx_w, cy_w, wc)

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-und-gen (2x2 = 32x32, Class A)
# Patched dark-metal auxiliary generator trailing jury-rigged glowing cyan wires.
# ---------------------------------------------------------------------------
def make_und_gen() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    gla = R["glass"]
    blu = R["blue"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow under skid frame
    c.rect(5, 26, 27, 28, asp[0])
    c.hline(6, 26, 29, asp[1])

    # Stubby Exhaust Stack protruding top-left (x=6..9, y=1..6)
    c.rect(6, 1, 9, 6, kur[0])
    c.vline(7, 2, 5, stl[4])
    c.vline(8, 2, 5, kur[2])
    c.hline(7, 8, 1, kur[1])  # dark soot rim

    # --- Main Generator Housing (x=4..25, y=5..26) ---
    c.rect(4, 5, 25, 26, kur[0])

    # 3/4 Top Plane of Generator (x=5..24, y=6..13 -> 8px visible top deck)
    c.rect(5, 6, 24, 12, kur[3])
    c.hline(5, 24, 6, stl[4])
    c.vline(5, 6, 12, stl[4])
    c.hline(5, 24, 13, ibu[6])  # crisp front bevel of top deck
    c.hline(5, 24, 14, kur[0])

    # Riveted copper-rust patch plate bolted onto left-center top (x=9..14, y=7..11)
    c.rect(9, 7, 14, 11, cha[2])
    c.rect(10, 8, 13, 10, cha[4])
    c.hline(10, 13, 8, org[4])
    c.px(9, 7, whi[5])
    c.px(14, 7, whi[5])
    # Red fuel cap at (6..7, 9..10)
    c.rect(6, 9, 7, 10, red[3])
    c.px(6, 9, red[4])

    # Exposed Jury-Rigged Glowing Cyan Capacitor Core on Right Top (x=16..23, y=7..11)
    c.rect(16, 7, 23, 11, gla[0])
    for gx in (17, 19, 21):
        c.vline(gx, 8, 10, gla[5])
        c.px(gx, 8, whi[6])
    c.vline(18, 8, 10, gla[3])
    c.vline(20, 8, 10, gla[4])
    c.px(22, 9, tea[4])

    # --- Front Elevation (x=5..24, y=15..25) ---
    c.rect(5, 15, 24, 25, kur[2])

    # Left Engine Louvered Radiator Bay (x=6..13, y=16..23)
    c.rect(6, 16, 13, 23, kur[0])
    for ly in (17, 19, 21):
        c.hline(7, 12, ly, stl[3])
        c.hline(7, 12, ly + 1, kur[1])
    # Warm copper coil glint inside radiator
    c.px(9, 18, cha[4])
    c.px(10, 20, org[3])

    # Right Hacked Breaker & Power Tap Panel (x=15..23, y=16..23)
    c.rect(15, 16, 23, 23, kur[0])
    c.rect(16, 17, 22, 22, stl[1])
    # Analog mini-voltmeter dial (x=16..18, y=17..19)
    c.rect(16, 17, 18, 19, whi[6])
    c.px(17, 18, red[3])
    # Toggle switch & glowing cyan output sockets (x=20..22, y=17..22)
    c.px(20, 18, red[4])
    c.rect(19, 20, 22, 22, gla[1])
    c.px(20, 21, gla[6])
    c.px(21, 21, whi[6])
    c.px(17, 21, tea[4])

    # Tubular Weathered-Orange Roll-Cage Frame & Skid Feet wrapping Housing
    c.vline(4, 6, 25, org[3])
    c.vline(5, 14, 25, org[4])   # sunlit left cage upright
    c.vline(24, 14, 25, org[3])  # right cage upright
    c.hline(4, 25, 25, stl[3])   # heavy steel bottom skid bar
    c.rect(4, 25, 7, 27, kur[0])
    c.hline(5, 6, 26, stl[4])
    c.rect(22, 25, 25, 27, kur[0])
    c.hline(23, 24, 26, stl[4])

    # --- Trailing Jury-Rigged Glowing Cyan Wires Snaking Across Floor ---
    # Wire 1: thick bright cyan jumper looping right & forward (x=20..30, y=21..30)
    wire1 = [
        (20, 22, gla[5]), (21, 23, gla[6]), (22, 24, whi[6]), (23, 24, gla[5]),
        (24, 25, gla[5]), (25, 25, gla[4]), (26, 26, gla[5]), (27, 27, gla[6]),
        (28, 28, gla[5]), (29, 28, tea[4]), (30, 28, ibu[6]),  # metallic coupler tip
    ]
    # Wire 2: secondary sapphire-cyan cable curling lower-right (x=18..27, y=23..30)
    wire2 = [
        (18, 22, tea[4]), (18, 23, blu[4]), (19, 24, blu[5]), (19, 25, gla[4]),
        (20, 26, gla[5]), (21, 27, gla[5]), (22, 28, blu[4]), (23, 29, gla[5]),
        (24, 29, gla[6]), (25, 29, gla[4]), (26, 29, kur[1]),
    ]
    # Wire 3: auxiliary power tap trailing out bottom-left (x=1..5, y=24..28)
    wire3 = [
        (4, 24, gla[4]), (3, 25, gla[5]), (2, 26, gla[5]), (1, 27, tea[3]), (2, 27, kur[1]),
    ]
    for wx, wy, wc in wire1 + wire2 + wire3:
        c.px(wx, wy, wc)
    # Dark cable shadow pixels directly under trailing wires
    for sx, sy in [(23, 25), (25, 26), (27, 28), (23, 30), (25, 30), (3, 26)]:
        if c.get_a(sx, sy) == 0:
            c.px(sx, sy, asp[0])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-und-bed (2x2 = 32x32, Class A)
# Spartan steel frame cot with worn grey blanket beside a battered toolbox.
# ---------------------------------------------------------------------------
def make_und_bed() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    pav = R["pavement"]
    kin = R["kinari"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    til = R["tile"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft ground contact shadow beneath cot frame & toolbox
    c.rect(3, 24, 23, 26, asp[0])
    c.rect(20, 27, 30, 29, asp[0])
    c.hline(21, 29, 30, asp[1])

    # --- Folding X-Scissor Steel Legs under Cot (y=18..26) ---
    for lx0 in (4, 15):
        c.line(lx0, 18, lx0 + 4, 25, kur[1])
        c.line(lx0 + 1, 18, lx0 + 5, 25, stl[4])
        c.line(lx0 + 4, 18, lx0, 25, kur[0])
        c.line(lx0 + 5, 18, lx0 + 1, 25, stl[3])
        c.px(lx0 + 2, 21, whi[5])  # central scissor hinge rivet
        # Rubber floor caps
        c.px(lx0, 25, kur[0])
        c.px(lx0 + 5, 25, kur[0])

    # --- Cot 3/4 Top Sleeping Surface & Tubular Frame (x=1..24, y=4..19) ---
    # Raised tubular steel head rail (left, x=1..3, y=4..17) & foot rail (right, x=22..24, y=5..17)
    c.rect(1, 4, 3, 17, kur[0])
    c.vline(2, 5, 16, ibu[6])
    c.px(2, 4, whi[5])

    c.rect(22, 5, 24, 17, kur[0])
    c.vline(23, 6, 16, stl[4])

    # Mattress canvas perimeter & taut olive-slate under-sheet (x=3..22, y=5..17)
    c.rect(3, 5, 22, 18, kur[0])
    c.rect(4, 6, 21, 16, pav[2])
    c.hline(4, 21, 6, pav[3])

    # Flattened Worn Pillow at Head of Cot (x=4..9, y=7..14)
    c.rect(4, 7, 9, 14, kin[1])
    c.rect(5, 7, 8, 13, kin[3])
    c.hline(5, 8, 7, kin[5])
    c.vline(5, 7, 12, kin[4])
    c.hline(6, 7, 10, kin[2])  # worn head crease

    # Worn Grey Wool Blanket Draped Across Right Two-Thirds (x=9..21, y=6..19)
    c.rect(9, 6, 21, 16, ibu[3])
    c.hline(10, 20, 6, ibu[5])    # sunlit upper fold
    c.hline(10, 20, 7, ibu[4])
    # Subtle woven wool stripe near foot end (x=18..19)
    c.vline(18, 6, 16, til[2])
    c.vline(19, 6, 16, til[3])
    # Rumpled diagonal blanket crease folds
    c.line(11, 8, 14, 14, ibu[2])
    c.line(12, 8, 15, 14, ibu[4])
    # Hand-sewn brown cloth patch on worn blanket (x=14..16, y=9..11)
    c.rect(14, 9, 16, 11, cha[3])
    c.px(14, 9, cha[4])
    c.px(16, 11, cha[2])

    # Front steel side-rail (y=17..18) partially overlapped by overhanging blanket corner!
    c.hline(3, 22, 17, stl[5])
    c.hline(3, 22, 18, kur[1])
    # Overhanging front blanket drape (x=10..19, y=16..19)
    c.rect(10, 16, 19, 18, ibu[2])
    c.hline(10, 19, 16, ibu[4])
    c.hline(11, 18, 19, kur[1])

    # --- Battered Mechanic's Red Cantilever Toolbox (x=19..30, y=18..28) ---
    # Top carry handle (x=23..26, y=18..19)
    c.hline(23, 26, 18, kur[0])
    c.px(24, 18, stl[5])
    c.px(25, 18, stl[4])
    c.px(23, 19, kur[1])
    c.px(26, 19, kur[1])

    # Toolbox outer shell (x=19..30, y=19..28)
    c.rect(19, 19, 30, 28, kur[0])
    # 3/4 Top Lid Plane (x=20..29, y=20..23 -> 4px visible top lid)
    c.rect(20, 20, 29, 22, red[3])
    c.hline(20, 29, 20, aka[5])   # sunlit top-left bevel
    c.hline(20, 29, 23, red[4])   # crisp lid front lip
    # Chipped bare-steel paint scratches on lid
    c.px(21, 21, ibu[6])
    c.px(22, 21, stl[4])
    c.px(27, 22, stl[5])

    # Toolbox Front Elevation (x=20..29, y=24..27)
    c.hline(20, 29, 24, kur[0])   # lid seam
    c.rect(20, 25, 29, 27, red[2])
    c.vline(20, 25, 27, red[3])
    c.vline(29, 25, 27, red[1])
    # Twin bright chrome toggle clasps at x=22 and x=27
    for cx_l in (22, 27):
        c.vline(cx_l, 24, 25, whi[5])
        c.px(cx_l, 26, stl[3])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-und-barrel (2x2 = 32x32, Class A)
# Perforated metal drum radiating warm amber electric-coil heat.
# ---------------------------------------------------------------------------
def make_und_barrel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.ellipse(17.5, 28.0, 9.0, 2.8, asp[0])
    c.rect(3, 26, 9, 28, asp[0])

    # Welded Scrap-Steel Tripod Feet under Drum (y=26..29)
    for fx in (9, 15, 22):
        c.rect(fx, 26, fx + 2, 29, kur[0])
        c.px(fx + 1, 27, stl[4])
        c.px(fx + 1, 28, org[3])  # warm reflected amber glow

    # --- Cylindrical 55-Gallon Drum Body (x=8..24, y=6..27) ---
    for py in range(7, 27):
        # Slight rounded bottom curvature at y=26
        x0 = 9 if py == 26 else 8
        x1 = 23 if py == 26 else 24
        for px_i in range(x0, x1 + 1):
            if px_i in (x0, x1):
                col = kur[0]
            elif px_i <= 10:
                col = stl[4] if py < 22 else stl[3]  # sunlit left cylinder edge
            elif px_i <= 13:
                col = cha[3] if (px_i + py) % 5 == 0 else ibu[3]
            elif px_i <= 18:
                col = kur[2] if (px_i * 3 + py) % 7 != 0 else cha[2]
            elif px_i <= 21:
                col = kur[1]
            else:
                col = cha[1]
            c.px(px_i, py, col)
    c.hline(10, 22, 27, kur[0])

    # Curved Horizontal Rolled Barrel Ribs (y=15 and y=21, dipping +1px in center for 3/4 cylinder!)
    for ry in (15, 21):
        for rx in range(9, 24):
            cy_r = ry + (1 if 12 <= rx <= 20 else 0)
            c.px(rx, cy_r - 1, org[3] if 12 <= rx <= 19 else stl[4])  # warm/sunlit top of rib
            c.px(rx, cy_r, kur[0])

    # --- Top 3/4 Elliptical Open Mouth & Glowing Spiral Electric Coils (cx=16, cy=6.8) ---
    c.ellipse(16.0, 6.8, 8.2, 3.6, kur[0])
    c.ellipse(16.0, 6.8, 7.2, 2.8, stl[4])   # steel drum rim
    c.ellipse(16.0, 7.0, 6.2, 2.1, aka[1])   # dark heated inner cavity
    # Glowing concentric electric heating coil rings inside top mouth
    c.ellipse(16.0, 7.2, 4.8, 1.5, org[4])
    c.ellipse(16.0, 7.2, 3.0, 0.9, org[5])
    c.hline(15, 17, 7, whi[6])               # white-hot central coil core
    # Sunlit front-left rim highlight + top warming grate bars
    c.hline(11, 18, 9, ibu[6])
    c.line(11, 6, 21, 8, kur[2])
    c.line(12, 8, 20, 5, stl[4])
    c.px(16, 6, org[4])

    # --- Perforated Side Ventilation Holes Radiating Warm Amber Heat ---
    # Upper row (y=11..13) & mid row (y=17..19)
    glow_holes = [
        (10, 12, org[4]), (13, 12, org[5]), (16, 13, whi[6]), (19, 12, org[5]), (22, 12, org[3]),
        (11, 18, org[5]), (14, 18, whi[6]), (17, 19, org[5]), (20, 18, org[4]),
        (12, 23, org[3]), (16, 24, org[4]), (19, 23, org[3]),
    ]
    for hx, hy, hcol in glow_holes:
        c.px(hx, hy, hcol)
        c.px(hx, hy - 1, kur[0])      # upper hole shadow thickness
        c.px(hx, hy + 1, org[3])      # warm glowing bottom lip of hole
        if hcol == whi[6]:
            c.px(hx - 1, hy, org[4])  # radiant heat halo on metal

    # --- External Jury-Rigged Power Regulator Box & Feed Cable (x=2..8, y=20..27) ---
    c.rect(3, 20, 7, 26, kur[0])
    c.rect(4, 21, 6, 25, stl[2])
    c.hline(4, 6, 21, ibu[5])     # 3/4 top of junction box
    c.px(5, 23, tea[4])           # tiny cyan power-on indicator LED
    # Heavy insulated cable entering barrel base + trailing cord left
    c.hline(7, 9, 24, org[4])
    c.hline(7, 9, 25, kur[0])
    c.px(2, 25, kur[1])
    c.px(1, 26, org[3])
    c.px(2, 26, kur[0])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-und-vent (3x2 = 48x32, Class A)
# Heavy recessed steel floor exhaust vent puffing pale condensation mist.
# ---------------------------------------------------------------------------
def make_und_vent() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    gla = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow around chamfered steel floor curb
    for sy in range(10, 30):
        c.hline(6, 46, sy, asp[0])
    c.hline(8, 44, 30, asp[1])
    # Clear top-left corners so chamfered silhouette stays crisp
    for cy_c in range(7, 12):
        c.hline(0, 6, cy_c, None)

    # --- Chamfered Heavy Steel Exhaust Curb Housing (x=2..44, y=7..28) ---
    for py in range(7, 29):
        cham = max(0, 10 - py) if py < 10 else (max(0, py - 26) if py > 26 else 0)
        x0 = 2 + cham
        x1 = 44 - cham
        c.hline(x0, x1, py, kur[0])
        if 8 <= py <= 21:
            # 3/4 Top Beveled Steel Curb Deck (y=8..21 -> 14px top plane)
            c.hline(x0 + 1, x1 - 1, py, ibu[5] if py <= 9 else (stl[4] if py <= 19 else ibu[6]))
        elif py == 22:
            c.hline(x0 + 1, x1 - 1, py, whi[5])  # crisp front curb edge highlight
        elif 23 <= py <= 27:
            # Front Vertical Curb Wall (y=23..27 -> 5px thick armored elevation)
            c.hline(x0 + 1, x1 - 1, py, stl[2] if py < 26 else kur[2])

    # Hex anchor bolts around top steel flange
    for bx, by in [(6, 9), (23, 8), (40, 9), (5, 20), (23, 21), (41, 20)]:
        c.px(bx, by, whi[6])
        c.px(bx + 1, by, kur[1])

    # --- Deep Recessed Twin Exhaust Grate Bays (x=6..21 and x=25..40, y=10..19) ---
    for gx0, gx1 in ((6, 21), (25, 40)):
        c.rect(gx0, 10, gx1, 19, kur[0])
        # Inner shaft side wall catching top-left light on right/bottom inner face
        c.vline(gx1, 10, 19, stl[2])
        c.hline(gx0, gx1, 19, stl[3])
        # Angled heavy louver slats every 3px with deep dark shaft & faint sub-deck glow between
        for ly in (11, 14, 17):
            c.hline(gx0 + 1, gx1 - 1, ly, stl[4])
            c.hline(gx0 + 1, gx1 - 1, ly + 1, kur[1])
        # Vertical cross-bar stiffeners
        for vx in (gx0 + 5, gx0 + 10):
            c.vline(vx, 10, 19, stl[3])
        # Faint sub-deck cyan/amber machinery glow deep inside shaft
        c.px(gx0 + 3, 13, gla[2])
        c.px(gx0 + 8, 16, gla[3])
        c.px(gx0 + 12, 13, org[2])

    # Front Elevation Details: Worn Amber Hazard Chevrons & Rust Weep Slots (y=24..27)
    for hx0, hx1 in ((6, 16), (30, 40)):
        c.rect(hx0, 24, hx1, 26, kur[1])
        for hx in range(hx0, hx1 + 1):
            if ((hx + 24) // 2) % 2 == 0:
                c.px(hx, 24, org[4])
                c.px(hx, 25, org[3])
    # Center bolted maintenance badge & rust streaks
    c.rect(19, 24, 27, 27, kur[1])
    c.rect(20, 25, 26, 26, stl[3])
    c.px(13, 27, cha[3])
    c.px(34, 27, cha[2])

    # --- Billowing Pale Condensation Mist Puffs (100% binary alpha=255 pixel clusters) ---
    def draw_mist_puff(blobs: list[tuple[float, float, float, float]]) -> None:
        # Base cool shadow layer
        for cx_m, cy_m, rx_m, ry_m in blobs:
            c.ellipse(cx_m + 0.5, cy_m + 0.6, rx_m, ry_m, gla[5])
        # Mid cool-white vapour body
        for cx_m, cy_m, rx_m, ry_m in blobs:
            c.ellipse(cx_m, cy_m, rx_m * 0.85, ry_m * 0.85, cwh[4])
        # Crisp sunlit top-left vapour highlights
        for cx_m, cy_m, rx_m, ry_m in blobs:
            c.ellipse(cx_m - 0.6, cy_m - 0.5, rx_m * 0.55, ry_m * 0.55, whi[6])

    # Plume 1: rising from left grate bay (x=10..19, y=2..12)
    draw_mist_puff([
        (13.0, 10.5, 2.4, 1.8),
        (14.5, 7.5, 3.6, 2.5),
        (16.8, 4.8, 3.0, 2.2),
    ])
    # Plume 2: taller plume drifting up-right from right grate bay (x=28..38, y=1..12)
    draw_mist_puff([
        (31.0, 10.5, 2.5, 1.8),
        (32.8, 7.2, 3.8, 2.6),
        (35.2, 4.0, 3.2, 2.2),
    ])
    # Plume 3: small low wisp curling over center girder (x=21..26, y=12..16)
    draw_mist_puff([
        (23.5, 14.0, 2.4, 1.6),
    ])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-und-cage (3x3 = 48x48, Class A)
# Chain-link industrial security cage holding stacked alloy crates and canisters.
# ---------------------------------------------------------------------------
def make_und_cage() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    pav = R["pavement"]
    org = R["orange"]
    red = R["red"]
    gla = R["glass"]
    mid = R["midori"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow under cage base & corner posts
    c.rect(4, 43, 46, 45, asp[0])
    c.hline(5, 45, 46, asp[1])

    # --- 1) Cage Interior Floor Deck Skid (x=4..43, y=34..42) ---
    # Upper-rear of cage stays genuinely transparent behind wire mesh!
    c.rect(4, 34, 43, 42, pav[1])
    c.hline(4, 43, 34, pav[2])
    for gx in range(8, 42, 6):
        c.vline(gx, 35, 41, asp[1])

    # --- 2) Interior Stored Cargo (Visible THROUGH Roof & Front Chain-Link Mesh!) ---
    # A. Bottom-Left Heavy Ribbed Alloy Cargo Crate (x=6..21, y=24..40)
    c.rect(6, 24, 21, 40, kur[0])
    c.rect(7, 25, 20, 29, stl[4])   # crate 3/4 top
    c.hline(7, 20, 25, ibu[6])
    c.rect(7, 30, 20, 39, stl[2])   # crate front
    c.hline(7, 20, 30, kur[1])
    c.frame(8, 31, 19, 38, stl[3])
    c.line(9, 32, 18, 37, kur[1])

    # B. Upper-Left Stacked Hazard-Orange Tech Crate (x=8..19, y=15..25)
    c.rect(8, 15, 19, 25, kur[0])
    c.rect(9, 16, 18, 18, org[4])   # 3/4 top
    c.hline(9, 18, 16, org[5])
    c.rect(9, 19, 18, 24, org[2])   # front
    c.hline(9, 18, 21, kur[1])
    c.px(13, 21, whi[5])            # crate clasp

    # C. Right Tall Pressurized Cryo-Cyan Gas Cylinder (x=27..33, y=15..40)
    c.rect(27, 17, 33, 40, kur[0])
    c.rect(29, 14, 31, 17, stl[4])  # top valve guard collar
    c.px(30, 14, whi[5])
    for py in range(18, 40):
        c.px(28, py, gla[5])
        c.px(29, py, gla[6] if py < 23 else gla[4])
        c.px(30, py, gla[3])
        c.px(31, py, gla[2])
        c.px(32, py, gla[1])
    c.hline(28, 32, 24, org[4])     # orange pressure hazard band

    # D. Far-Right Olive-Teal Chemical Drum (x=34..41, y=22..40)
    c.rect(34, 22, 41, 40, kur[0])
    c.rect(35, 23, 40, 25, mid[4])  # 3/4 drum top
    c.rect(35, 26, 40, 39, mid[2])
    c.vline(35, 26, 39, mid[3])
    c.hline(35, 40, 32, kur[1])

    # --- 3) 3/4 Top Roof Frame & Overhead Chain-Link Mesh (x=2..45, y=2..14) ---
    # Rear & side steel angle-iron roof bars
    c.rect(2, 2, 45, 4, kur[0])
    c.hline(3, 44, 3, stl[4])
    c.vline(2, 2, 14, kur[0])
    c.vline(3, 3, 14, ibu[5])
    c.vline(44, 3, 14, stl[3])
    c.vline(45, 2, 14, kur[0])
    # Center roof structural cross-beam (x=23..24, y=3..14)
    c.vline(23, 3, 14, kur[1])
    c.vline(24, 3, 14, stl[4])

    # Woven diamond chain-link roof mesh across (x=4..22 and x=25..43, y=4..13)
    for ry in range(4, 14):
        for rx in range(4, 44):
            if rx in (23, 24):
                continue
            d1 = (rx + ry) % 4 == 0
            d2 = (rx - ry) % 4 == 0
            if d1 and d2:
                c.px(rx, ry, ibu[5])
            elif d1 or d2:
                c.px(rx, ry, stl[3])

    # Front roof lintel girder (x=2..45, y=13..15)
    c.rect(2, 13, 45, 15, kur[0])
    c.hline(3, 44, 14, ibu[6])  # bright sunlit 3/4 front top edge

    # --- 4) Front Elevation Chain-Link Mesh, Gate Frame & Padlock (y=16..44) ---
    # Front diamond chain-link wire mesh overlaid across stored crates & canisters!
    for my in range(16, 41):
        for mx in range(5, 43):
            if mx in (23, 24):
                continue
            d1 = (mx + my) % 4 == 0
            d2 = (mx - my) % 4 == 0
            if d1 and d2:
                c.px(mx, my, whi[5])  # bright galvanized wire knot
            elif d1:
                c.px(mx, my, ibu[5])
            elif d2:
                c.px(mx, my, stl[3])

    # Mid-height horizontal gate tension bar (y=28..29)
    c.hline(4, 43, 28, stl[4])
    c.hline(4, 43, 29, kur[0])

    # Weathered Hazard-Striped Bottom Steel Kickplate (x=4..43, y=41..43)
    c.rect(4, 40, 43, 44, kur[0])
    for ky in range(41, 44):
        for kx in range(5, 43):
            if ((kx + ky) // 3) % 2 == 0:
                c.px(kx, ky, org[4] if ky == 41 else org[3])
            else:
                c.px(kx, ky, kur[1])

    # Three Heavy Vertical Angle-Iron Stanchion Posts (Left x=2..4, Center Gate x=22..25, Right x=43..45)
    for px0, px1 in ((2, 4), (22, 25), (43, 45)):
        c.rect(px0, 13, px1, 44, kur[0])
        c.vline(px0 + 1, 14, 43, ibu[5])
        if px1 - px0 >= 3:
            c.vline(px0 + 2, 14, 43, stl[3])
        # Bolted floor anchor foot
        c.rect(max(1, px0 - 1), 43, min(46, px1 + 1), 44, kur[0])
        c.px(px0 + 1, 43, whi[5])

    # Red/White "RESTRICTED" Warning Placard on Left Mesh Bay (x=11..17, y=19..23)
    c.rect(11, 19, 17, 23, kur[0])
    c.rect(12, 20, 16, 22, whi[6])
    c.hline(12, 16, 20, red[3])
    c.px(14, 21, kur[2])

    # Center Sliding-Gate Lock Box & Heavy Brass Padlock (x=21..26, y=26..32)
    c.rect(21, 26, 26, 32, kur[0])
    c.rect(22, 27, 25, 31, stl[2])
    c.px(23, 28, ibu[5])
    # Hanging brass/amber padlock
    c.rect(23, 29, 25, 31, org[4])
    c.px(23, 29, org[5])
    c.px(24, 28, whi[5])  # padlock shackle

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-und-light (1x3 = 16x48, Class A)
# Rugged pole-mounted caged work lamp emitting bright industrial light.
# ---------------------------------------------------------------------------
def make_und_light() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    gre = R["green"]
    gla = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right of octagonal flange base)
    c.rect(4, 44, 14, 46, asp[0])
    c.hline(5, 13, 47, asp[1])

    # --- 1) Heavy Bolted Octagonal Cast-Steel Base Pedestal (x=2..13, y=36..45) ---
    # Chamfered 3/4 baseplate (y=39..45)
    c.hline(4, 11, 39, kur[0])
    c.rect(2, 40, 13, 44, kur[0])
    c.hline(4, 11, 45, kur[0])
    # Sunlit 3/4 top bevel of baseplate (y=40..42)
    c.hline(4, 11, 40, ibu[5])
    c.rect(3, 41, 12, 42, stl[4])
    # 4 bright corner anchor bolts
    for bx, by in ((4, 41), (11, 41), (4, 43), (11, 43)):
        c.px(bx, by, whi[6])
    # Front baseplate vertical rim (y=43..44)
    c.hline(3, 12, 43, stl[2])
    c.hline(4, 11, 44, kur[2])

    # Hazard Amber-and-Kuro Collar Sleeve at Mast Foot (x=5..10, y=35..39)
    c.rect(5, 35, 10, 39, kur[0])
    for cy_h in range(36, 39):
        for cx_h in range(6, 10):
            c.px(cx_h, cy_h, org[4] if (cx_h + cy_h) % 2 == 0 else kur[1])

    # --- 2) Vertical Steel Mast & Mid-Pole Waterproof Switch Box (y=17..35) ---
    c.rect(6, 17, 9, 35, kur[0])
    c.vline(7, 17, 35, ibu[5])  # sunlit left side of pole
    c.vline(8, 17, 35, stl[2])  # shaded right side of pole
    # Downward lamp light spill on upper pole neck (y=17..20)
    c.px(7, 17, whi[6])
    c.px(7, 18, cwh[5])
    c.px(8, 18, ibu[5])
    # Spiraling orange power cord wrapping down mast
    for cy_w in (20, 23, 33):
        c.px(7, cy_w, org[4])
        c.px(8, cy_w + 1, org[3])

    # Strapped Weatherproof Junction/Switch Box (x=4..11, y=25..31)
    c.rect(4, 25, 11, 31, kur[0])
    c.hline(5, 10, 26, ibu[6])  # 3/4 top lip catching overhead worklight!
    c.rect(5, 27, 10, 30, stl[2])
    c.px(6, 28, gre[4])         # glowing green power LED
    c.rect(8, 28, 9, 29, org[4])  # tiny high-voltage label

    # --- 3) Heavy Caged Industrial Work Lamp Head (x=2..13, y=2..17) ---
    # Top mounting finial cap (x=6..9, y=2..3)
    c.rect(6, 2, 9, 3, kur[0])
    c.hline(7, 8, 2, stl[5])

    # 3/4 Domed Cast-Metal Reflector Hood (x=2..13, y=3..8)
    c.hline(4, 11, 3, kur[0])
    c.hline(3, 12, 4, kur[0])
    c.rect(2, 5, 13, 8, kur[0])
    c.hline(4, 11, 4, stl[4])
    c.hline(3, 12, 5, ibu[5])
    c.hline(3, 12, 6, stl[3])
    c.hline(3, 12, 7, kur[2])
    # Top-left reflector specular shine
    c.hline(4, 7, 4, whi[5])
    c.px(4, 5, whi[6])

    # Blazing Industrial Lamp Globe inside Protective Wire Guard Cage (x=3..12, y=8..16)
    c.rect(3, 8, 12, 15, kur[0])
    # Outer glass cylinder glow
    c.rect(4, 8, 11, 15, gla[6])
    c.rect(5, 8, 10, 14, cwh[5])
    # Blazing white-hot halogen/LED core + warm filament center
    c.rect(6, 9, 9, 13, whi[6])
    c.px(7, 11, org[5])
    c.px(8, 11, org[5])

    # Heavy Protective Steel Wire Guard Cage Bars wrapping the Glowing Bulb!
    # Vertical cage ribs at x=3, x=7, x=12
    c.vline(3, 8, 15, kur[1])
    c.vline(7, 8, 15, stl[3])   # front center guard wire silhouetted over bright bulb
    c.vline(12, 8, 15, kur[0])
    # Horizontal cage guard rings at y=10 and y=13
    c.hline(3, 12, 10, stl[3])
    c.px(4, 10, ibu[5])
    c.hline(3, 12, 13, kur[2])
    c.px(4, 13, stl[4])

    # Bottom Steel Cage End-Cap Bowl (x=5..10, y=16..17)
    c.rect(5, 16, 10, 17, kur[0])
    c.hline(6, 9, 16, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-und-pdl-dc (2x2 = 32x32, Class C, decal=True)
# Walkable grimy metal floor decal with dark oil-and-coolant puddle.
# Lies completely flat on deck — zero vertical extrusion, zero drop shadow.
# ---------------------------------------------------------------------------
def make_und_pdl_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    tar = R["tarmac"]
    pav = R["pavement"]
    cha = R["cha"]
    tea = R["teal"]
    gla = R["glass"]
    til = R["tile"]
    mid = R["midori"]

    # --- 1) Flat Corroded Deck-Seam Drain Patch at Top-Left (x=5..13, y=5..11) ---
    # Flush walkable deck plate corner from which oil & coolant seep out
    c.rect(6, 5, 13, 10, tar[2])
    c.hline(6, 12, 5, pav[2])
    c.vline(6, 5, 9, pav[2])
    # Three flat micro-drainage slots + rust stain around seam
    for sx in (8, 10, 12):
        c.vline(sx, 7, 8, asp[0])
    c.px(7, 9, cha[2])
    c.px(13, 7, cha[2])
    c.px(11, 10, cha[1])

    # --- 2) Organic Multi-Lobed Grimy Oil Stain Outer Rim (Flat on Deck) ---
    c.ellipse(16.0, 16.5, 10.2, 7.6, tar[1])
    c.ellipse(21.5, 19.5, 6.4, 4.8, tar[1])
    c.ellipse(10.0, 20.0, 5.4, 4.0, tar[1])
    c.ellipse(12.0, 11.5, 4.5, 3.2, tar[2])

    # Carve organic concave bays along outer perimeter so silhouette feels liquid
    for nx, ny in [
        (5, 16), (6, 15), (18, 9), (19, 9), (26, 14), (27, 15),
        (16, 24), (15, 24), (7, 23),
    ]:
        c.px(nx, ny, None)

    # Grimy rust/sludge oxidation flecks on outer damp floor rim
    for rx, ry, rc in [
        (7, 13, cha[1]), (15, 9, cha[2]), (22, 13, tar[2]), (25, 16, cha[1]),
        (24, 23, tar[2]), (18, 23, cha[1]), (10, 23, tar[2]), (5, 19, cha[1]),
    ]:
        c.px(rx, ry, rc)

    # --- 3) Viscous Dark Oil Puddle Body ---
    c.ellipse(16.0, 16.5, 8.6, 6.2, asp[1])
    c.ellipse(21.2, 19.5, 5.0, 3.6, asp[1])
    c.ellipse(10.2, 19.8, 4.0, 2.8, asp[1])

    c.ellipse(15.8, 16.5, 6.8, 4.8, asp[0])
    c.ellipse(21.0, 19.5, 3.6, 2.5, asp[0])
    c.ellipse(11.5, 12.0, 2.5, 2.0, asp[0])

    # --- 4) Iridescent Leaked Cryo-Coolant Swirls Inside the Dark Oil Slick ---
    # Deep teal-blue chemical sheen ribbon curving from drain slot through puddle center
    coolant_swirl = [
        # Seepage stream from top-left drain
        (10, 10, tea[1]), (11, 11, tea[2]), (12, 12, tea[2]), (12, 13, tea[3]),
        # Main central iridescent crescent swirl
        (13, 14, tea[2]), (14, 14, tea[3]), (15, 14, gla[3]), (16, 14, tea[2]),
        (13, 15, tea[3]), (14, 15, tea[4]), (15, 15, gla[4]), (16, 15, tea[3]), (17, 15, til[2]),
        (12, 16, til[1]), (13, 16, tea[2]), (17, 16, tea[3]), (18, 16, tea[2]),
        (14, 17, mid[2]), (18, 17, tea[3]), (19, 17, gla[3]), (20, 17, tea[1]),
        (15, 18, tea[1]), (16, 18, tea[2]), (19, 18, tea[2]), (20, 18, tea[3]),
        # Secondary swirl in lower-right lobe
        (20, 19, tea[2]), (21, 19, gla[3]), (22, 19, tea[3]), (23, 20, tea[2]),
        (21, 20, tea[1]), (22, 21, mid[2]),
        # Small pocket in lower-left lobe
        (9, 19, til[1]), (10, 19, tea[2]), (11, 20, tea[3]), (10, 20, tea[1]),
    ]
    for cx_s, cy_s, scol in coolant_swirl:
        c.px(cx_s, cy_s, scol)

    # Subtle wet liquid meniscus glints (calm contrast so decal stays cleanly walkable)
    for gx, gy, gcol in [
        (14, 14, gla[5]), (15, 14, gla[4]), (21, 19, gla[4]), (10, 19, tea[3]),
    ]:
        c.px(gx, gy, gcol)

    # --- 5) Detached Small Satellite Oil & Coolant Droplets on Surrounding Deck ---
    # Droplet 1 (upper-right)
    c.rect(25, 9, 26, 10, asp[1])
    c.px(25, 9, tea[2])
    # Droplet 2 (bottom-right)
    c.rect(26, 24, 27, 25, tar[1])
    c.px(26, 24, asp[0])
    # Droplet 3 (bottom-left)
    c.rect(5, 24, 6, 25, asp[1])
    c.px(5, 24, tea[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-und-pipe", 4, 2, "Class A", make_und_pipe),
    ("sf-w03-und-comp", 3, 3, "Class A", make_und_comp),
    ("sf-w03-und-scrap", 3, 2, "Class A", make_und_scrap),
    ("sf-w03-und-gen", 2, 2, "Class A", make_und_gen),
    ("sf-w03-und-bed", 2, 2, "Class A", make_und_bed),
    ("sf-w03-und-barrel", 2, 2, "Class A", make_und_barrel),
    ("sf-w03-und-vent", 3, 2, "Class A", make_und_vent),
    ("sf-w03-und-cage", 3, 3, "Class A", make_und_cage),
    ("sf-w03-und-light", 1, 3, "Class A", make_und_light),
    ("sf-w03-und-pdl-dc", 2, 2, "Class C (decal)", make_und_pdl_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF03 Orbital Plaza & Industry - Batch sf03_b07 Underdeck Ducts, Waste & Slums (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
