#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp03_b06.

World: cyberpunk_city / Wave: cp03_slum_transit_vehicles / Batch: cp03_b06
Title: 지하 하수도·폐수 처리장·비밀 통로 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + industrial/LED accents)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: tuple[int, int, int, int],
    ) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. cp-w03-sew-valve (3x3 = 48x48, Class A)
# Massive corroded bulkhead pipe mouth fitted with a spoked red iron handwheel.
# ---------------------------------------------------------------------------
def make_sew_valve() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]
    tea = R["teal"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    gls = R["glass"]
    nav = R["navy"]
    whi = R["white"]

    # Ground contact shadow & toxic seepage trickle under bulkhead pipe
    c.rect(4, 43, 44, 45, asp[0])
    c.hline(6, 42, 46, asp[1])
    c.ellipse(25.0, 45.0, 5.5, 1.8, fol[1])
    c.hline(23, 27, 45, fol[3])
    c.px(25, 45, fol[5])

    # --- 1) Massive Reinforced Concrete Culvert Bulkhead Block (x=3..44, y=3..43) ---
    c.rect(3, 3, 44, 43, kur[0])
    for cx, cy in ((3, 3), (4, 3), (3, 4), (44, 3), (43, 3), (44, 4)):
        c.px(cx, cy, None)

    # 8px deep 3/4 horizontal concrete top deck (y=4..11)
    c.rect(4, 4, 43, 11, con[3])
    c.hline(5, 42, 4, con[2])
    c.rect(4, 5, 31, 7, con[4])
    c.vline(4, 5, 10, con[4])
    # Expansion joints & lifting rings on top slab
    for jx in (16, 32):
        c.vline(jx, 4, 10, pav[1])
        c.vline(jx + 1, 5, 10, con[4])
    # Damp moss clusters on rear-right concrete top
    for mx, my, mc in [
        (35, 4, mos[1]), (36, 4, mos[2]), (37, 5, mos[3]), (38, 4, mos[2]),
        (39, 5, mos[1]), (40, 6, mos[2]), (41, 5, mos[1]), (6, 4, mos[1]), (7, 5, mos[2]),
    ]:
        c.px(mx, my, mc)
    # Heavy forged lifting eye brackets on top plane
    for lx in (9, 37):
        c.rect(lx, 6, lx + 2, 8, kur[1])
        c.hline(lx, lx + 2, 6, ibu[5])
        c.px(lx + 1, 7, stl[3])
    # Crisp sunlit front concrete edge (y=11) + eave shadow (y=12)
    c.hline(4, 43, 11, con[5])
    c.hline(4, 30, 11, con[6])
    c.hline(4, 43, 12, kur[0])

    # Front concrete bulkhead elevation (y=13..42)
    c.rect(4, 13, 43, 39, pav[2])
    c.hline(4, 43, 13, pav[0])
    c.vline(4, 14, 38, con[3])
    c.vline(43, 14, 38, pav[1])
    # Masonry block seams & rust stains on front concrete
    for sy in (20, 28, 35):
        c.hline(4, 43, sy, pav[1])
    for bx in (12, 36):
        c.vline(bx, 14, 20, pav[1])
        c.vline(bx + 2, 28, 35, pav[1])
    # Damp dark sewer tidemark & moss along lower concrete (y=36..42)
    c.rect(4, 36, 43, 39, pav[1])
    c.rect(4, 40, 43, 42, pav[0])
    c.hline(4, 43, 39, con[3])  # 3/4 stepped concrete plinth lip
    for mx in (6, 7, 8, 12, 37, 39, 40, 41):
        c.px(mx, 38, mos[1])
        c.px(mx, 41, mos[0])

    # Auxiliary vertical bleed pipe & digital-analog pressure sensor on left pier (x=5..10, y=15..39)
    c.rect(6, 15, 8, 39, kur[0])
    c.vline(6, 15, 39, ibu[5])
    c.vline(7, 15, 39, stl[3])
    c.rect(5, 16, 10, 21, kur[0])
    c.rect(6, 17, 9, 20, nav[0])
    c.px(7, 18, whi[6])
    c.px(8, 18, gls[6])
    c.px(7, 19, tea[4])
    c.px(8, 19, org[5])  # high-pressure amber warning dot

    # --- 2) Protruding 3/4 Cylindrical Cast-Iron Bulkhead Pipe Mouth (cx=25, cy=28) ---
    # Rear 3/4 iron barrel collar emerging forward from concrete wall (y=13..28)
    c.ellipse(25.0, 24.5, 13.6, 11.2, kur[0])
    c.ellipse(25.0, 24.5, 12.6, 10.2, stl[3])
    c.ellipse(24.0, 23.8, 10.5, 8.5, ibu[5])
    # Corroded rust streaks across top barrel collar
    for rx, ry in ((20, 15), (21, 16), (28, 15), (29, 16), (31, 17), (17, 17)):
        c.px(rx, ry, cha[3])

    # Front Heavy Bolted Cast-Iron Flange Ring (cx=25.0, cy=28.0, rx=13.6, ry=12.0)
    c.ellipse(25.0, 28.0, 13.6, 12.0, kur[0])
    c.ellipse(25.0, 28.0, 12.6, 11.0, stl[2])
    c.ring(25.0, 28.0, 12.5, 10.9, 9.6, 8.3, stl[3])
    # Top-left bright metallic bevel & bottom-right rust corrosion on flange
    for y in range(17, 40):
        for x in range(12, 39):
            dx = (x - 25.0) / 12.2
            dy = (y - 28.0) / 10.6
            d2 = dx * dx + dy * dy
            if 0.62 <= d2 <= 0.96:
                if dx + dy < -0.35:
                    c.px(x, y, ibu[5])
                elif dx + dy > 0.55:
                    c.px(x, y, cha[2] if (x + y) % 3 == 0 else kur[2])
    # Heavy cast hinge blocks on left of hatch (x=11..14, y=23..25 & y=31..33)
    for hy in (23, 31):
        c.rect(11, hy, 14, hy + 2, kur[0])
        c.hline(12, 13, hy, ibu[5])
        c.hline(12, 13, hy + 1, cha[3])

    # 12 perimeter hex flange bolts
    for deg in range(15, 360, 30):
        rad = math.radians(deg)
        bx = round(25.0 + 11.0 * math.cos(rad))
        by = round(28.0 + 9.5 * math.sin(rad))
        c.px(bx, by, whi[6] if deg in (195, 225, 255) else ibu[5] if 150 <= deg <= 300 else cha[3])

    # Recessed Sealed Corroded Iron Valve Disc (cx=25.0, cy=28.0, rx=9.4, ry=8.1)
    c.ellipse(25.0, 28.0, 9.4, 8.1, kur[0])
    c.ellipse(25.0, 28.0, 8.5, 7.2, kur[2])
    c.ring(25.0, 28.0, 7.0, 5.8, 5.8, 4.8, kur[1])
    # Rust pitting & green toxic seepage weeping from bottom seal
    for rx, ry in ((19, 25), (20, 26), (30, 29), (29, 31), (22, 32)):
        c.px(rx, ry, cha[2])
    c.vline(25, 37, 43, fol[2])
    c.vline(24, 39, 44, fol[3])
    c.px(25, 41, tea[4])

    # --- 3) Spoked Red Cast-Iron Handwheel Mounted Forward (cx=25.0, cy=28.5) ---
    # Cast drop shadow of handwheel onto dark hatch plate
    c.ring(25.5, 30.0, 8.2, 7.2, 4.6, 4.0, kur[0])

    # 4 sturdy cast-iron spokes (horizontal, vertical, diagonal hub gussets)
    c.rect(18, 28, 32, 29, red[2])
    c.hline(18, 32, 28, red[4])
    c.rect(24, 22, 26, 35, red[2])
    c.vline(24, 22, 35, red[4])
    c.line(20, 24, 30, 33, red[3])
    c.line(20, 33, 30, 24, red[3])

    # Thick circular red iron wheel rim (outer 8.2x7.2, inner 5.0x4.3)
    c.ring(25.0, 28.5, 8.4, 7.4, 4.7, 4.0, aka[0])
    c.ring(25.0, 28.5, 7.6, 6.6, 5.3, 4.6, red[3])
    for y in range(21, 37):
        for x in range(16, 35):
            dx = (x - 25.0) / 7.5
            dy = (y - 28.5) / 6.5
            d2 = dx * dx + dy * dy
            if 0.50 <= d2 <= 1.0:
                if dx + dy < -0.35:
                    c.px(x, y, red[5] if dx + dy < -0.8 else red[4])
                elif dx + dy > 0.45:
                    c.px(x, y, red[1] if (x + y) % 4 != 0 else cha[3])
    # Specular hot-orange glint on top-left curve of red wheel
    c.px(20, 23, org[5])
    c.px(21, 23, red[5])
    c.px(19, 24, red[5])

    # Central protruding brass/steel valve stem hub & hex locknut
    c.rect(23, 26, 27, 30, aka[0])
    c.rect(24, 27, 26, 29, yel[3])
    c.px(24, 27, whi[6])
    c.px(25, 27, yel[5])
    c.px(26, 29, cha[3])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-sew-pump (3x2 = 48x32, Class A)
# Heavy damp cast-iron sewer water pump bolted beside moss-streaked pipes.
# ---------------------------------------------------------------------------
def make_sew_pump() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    til = R["tile"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    nav = R["navy"]
    tea = R["teal"]
    whi = R["white"]

    # Ground contact shadow
    c.rect(3, 28, 45, 30, asp[0])
    c.hline(5, 43, 31, asp[1])

    # --- 1) Rear Moss-Streaked Horizontal Sewer Manifold Pipe (x=1..46, y=3..10) ---
    c.rect(1, 3, 46, 10, kur[0])
    c.px(1, 3, None)
    c.px(46, 3, None)
    c.hline(2, 45, 4, stl[4])
    c.hline(2, 34, 5, ibu[6])  # wet cylindrical pipe top highlight
    c.hline(35, 45, 5, stl[4])
    c.hline(2, 45, 6, stl[3])
    c.hline(2, 45, 7, stl[2])
    c.hline(2, 45, 8, kur[2])
    c.hline(2, 45, 9, kur[1])
    # Pipe flange couplers at x=16..18 and x=41..43
    for fx in (16, 41):
        c.rect(fx, 2, fx + 2, 10, kur[0])
        c.vline(fx + 1, 3, 9, stl[4])
        c.px(fx + 1, 4, ibu[6])
    # Rich damp sewer moss & rust streaks clinging to rear pipe
    moss_pts = [
        (5, 4, mos[2]), (6, 5, mos[3]), (7, 6, mos[2]), (8, 7, mos[1]),
        (11, 6, cha[3]), (12, 7, cha[2]),
        (21, 4, mos[3]), (22, 5, mos[4]), (23, 6, mos[2]), (24, 7, fol[2]),
        (37, 5, mos[2]), (38, 6, mos[3]), (39, 7, mos[1]), (44, 6, mos[2]),
    ]
    for mx, my, mc in moss_pts:
        c.px(mx, my, mc)

    # --- 2) Concrete Pump Mounting Plinth / Skid (x=3..44, y=22..28) ---
    c.rect(3, 22, 44, 28, kur[0])
    # 3px 3/4 concrete plinth top plane (y=22..24)
    c.rect(4, 22, 43, 24, con[3])
    c.hline(4, 36, 22, con[4])
    c.hline(4, 43, 24, con[5])
    # Front damp concrete curb (y=25..27)
    c.rect(4, 25, 43, 27, pav[1])
    c.hline(4, 43, 27, pav[0])
    for mx in (6, 7, 19, 20, 34, 35, 36):
        c.px(mx, 26, mos[1])
    # Anchor bolts on plinth deck
    for bx in (6, 19, 27, 39):
        c.px(bx, 23, ibu[6])

    # --- 3) Heavy Ribbed Cast-Iron Electric Drive Motor (left, x=5..21, y=9..23) ---
    c.rect(5, 9, 21, 23, kur[0])
    c.px(5, 9, None)
    # 6px 3/4 ribbed top motor plane (y=10..15)
    c.rect(6, 10, 20, 15, til[3])
    c.hline(7, 19, 10, kaw[5])
    c.hline(6, 19, 11, til[4])
    c.hline(6, 20, 12, kaw[2])  # cooling fin groove
    c.hline(6, 19, 13, kaw[5])  # sunlit fin ridge
    c.hline(6, 20, 14, til[2])
    c.hline(6, 20, 15, kaw[5])  # front top motor bevel

    # Top-mounted waterproof terminal box with status LEDs (x=10..16, y=6..11)
    c.rect(10, 6, 16, 11, kur[0])
    c.rect(11, 7, 15, 8, stl[4])
    c.hline(11, 14, 7, ibu[6])
    c.rect(11, 9, 15, 10, kur[2])
    c.px(12, 9, grn[5])  # power ON LED
    c.px(14, 9, org[5])  # pump load amber LED

    # Front ribbed motor body & end-bell fan housing (y=16..22)
    c.rect(6, 16, 20, 22, til[1])
    c.rect(6, 16, 8, 22, kaw[3])  # left cast end-bell
    c.vline(6, 16, 21, kaw[5])
    for fy in (17, 19, 21):
        c.hline(9, 19, fy, til[3])
    # Rust streaks & bolted cast feet
    c.px(13, 18, cha[3])
    c.px(13, 19, cha[2])
    c.rect(8, 21, 10, 23, stl[3])
    c.rect(17, 21, 19, 23, stl[3])

    # --- 4) Hazard-Yellow Drive Shaft Coupling Guard (center, x=21..25, y=14..22) ---
    c.rect(21, 14, 25, 22, kur[0])
    c.rect(22, 15, 24, 17, yel[4])  # 3px 3/4 top guard plane
    c.px(22, 15, yel[5])
    c.rect(22, 18, 24, 21, yel[2])  # front face
    c.px(23, 19, kur[1])            # hazard stripe
    c.px(24, 20, cha[3])

    # --- 5) Large Centrifugal Volute Pump Casing & Intake Pipe (right, x=25..45, y=4..23) ---
    # Top vertical discharge neck & 3/4 elliptical bolted pipe flange (x=27..35, y=4..10)
    c.rect(27, 4, 35, 10, kur[0])
    c.hline(28, 34, 4, ibu[6])
    c.rect(28, 5, 34, 6, stl[4])    # 3/4 elliptical flange top
    c.px(29, 5, whi[6])
    c.px(33, 5, stl[5])
    c.rect(29, 7, 33, 9, stl[3])

    # Brass/white analog pressure gauge on upper-right (x=35..40, y=5..10)
    c.rect(35, 5, 40, 10, kur[0])
    c.px(35, 5, None)
    c.px(40, 5, None)
    c.rect(36, 6, 39, 9, yel[3])
    c.rect(37, 7, 38, 8, whi[6])
    c.px(38, 7, red[4])             # red pressure needle

    # Snail-shell cast-iron volute casing (x=25..38, y=9..23)
    c.ellipse(31.5, 16.0, 6.8, 6.8, kur[0])
    c.ellipse(31.5, 16.0, 5.8, 5.8, stl[3])
    # 5px 3/4 top curvature of thick volute scroll (y=10..14)
    c.ellipse(31.0, 13.5, 5.0, 3.5, stl[4])
    c.hline(28, 33, 11, ibu[6])
    # Bolted circular front volute cover & central impeller boss
    c.ring(31.5, 17.0, 4.6, 4.4, 2.2, 2.0, kur[2])
    for bx, by in ((28, 15), (35, 15), (28, 19), (35, 19), (31, 13), (31, 21)):
        c.px(bx, by, ibu[5])
    c.rect(30, 16, 33, 18, stl[4])
    c.px(31, 16, whi[6])
    # Cast volute support legs on plinth
    c.rect(27, 21, 29, 23, stl[2])
    c.rect(34, 21, 36, 23, stl[2])

    # Moss-draped horizontal intake pipe & digital flow sensor clamp on front-right (x=35..46, y=13..22)
    c.rect(35, 13, 46, 22, kur[0])
    c.rect(35, 13, 37, 22, kur[0])  # bolted flange collar
    c.vline(36, 14, 21, ibu[5])
    c.hline(38, 45, 14, stl[4])
    c.hline(38, 43, 15, ibu[6])     # 3/4 pipe top highlight
    c.rect(38, 16, 45, 19, stl[3])
    c.hline(38, 45, 20, kur[2])
    c.hline(38, 45, 21, kur[1])
    # Cyan clamp-on ultrasonic sewer flowmeter (x=40..43, y=13..16)
    c.rect(40, 13, 43, 16, nav[0])
    c.hline(41, 42, 14, gls[6])
    c.px(41, 15, tea[5])
    # Wet green moss hanging off intake pipe
    for mx, my, mc in [(38, 16, mos[3]), (39, 17, mos[2]), (39, 18, mos[1]), (44, 15, mos[3]), (44, 16, mos[2]), (45, 17, fol[2])]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-sew-walk (3x2 = 48x32, Class A)
# Narrow rusted steel catwalk bridge with side handrails spanning a sewer channel.
# ---------------------------------------------------------------------------
def make_sew_walk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    brk = R["brick"]
    mos = R["moss"]
    tea = R["teal"]
    yel = R["yellow"]
    org = R["orange"]
    whi = R["white"]

    # --- 1) Grounded Channel Contact Shadow & Left/Right Concrete Abutment Piers ---
    c.rect(1, 28, 46, 30, asp[0])
    c.hline(3, 44, 31, asp[1])
    # Subtle murky dark sewer channel water shadow between the two piers (x=8..39, y=26..29)
    c.rect(8, 26, 39, 29, kur[0])
    c.hline(10, 37, 28, tea[0])
    c.hline(14, 24, 29, tea[1])

    # Left (x=1..7) & Right (x=40..46) Concrete Sewer Bank Abutment Piers (y=11..29)
    for px0, px1 in ((1, 7), (40, 46)):
        c.rect(px0, 11, px1, 29, kur[0])
        c.rect(px0 + 1, 12, px1 - 1, 18, con[3])   # 3/4 pier top deck
        c.hline(px0 + 1, px1 - 1, 18, con[4])
        c.rect(px0 + 1, 19, px1 - 1, 28, pav[1])   # front pier masonry
        c.hline(px0 + 1, px1 - 1, 23, pav[0])
        c.px(px0 + 2, 26, mos[1])
        c.px(px0 + 3, 27, mos[2])

    # --- 2) North (Rear) Rusted Steel Handrail (x=3..44, y=1..10) ---
    # Top tubular rail (y=1..3)
    c.rect(3, 1, 44, 3, kur[0])
    c.hline(4, 43, 2, cha[4])
    c.hline(6, 22, 2, stl[4])
    c.hline(28, 38, 2, cha[5])
    # Mid safety rail (y=6)
    c.hline(4, 43, 5, kur[0])
    c.hline(4, 43, 6, cha[3])
    for sx in (11, 19, 35):
        c.px(sx, 6, stl[3])
    # 5 vertical angle-iron stanchions along north edge
    for px0 in (4, 14, 24, 33, 43):
        c.vline(px0 - 1, 2, 10, kur[0])
        c.vline(px0, 2, 10, cha[4] if px0 % 2 == 0 else stl[3])
        c.vline(px0 + 1, 2, 10, kur[1])
    # Rusted hazard toe-kick strip at north deck edge (y=9..10)
    c.hline(3, 44, 9, kur[1])
    for hx in range(5, 42, 4):
        c.hline(hx, hx + 1, 9, yel[2])

    # --- 3) 10px Deep 3/4 Horizontal Open-Grid Steel Grating Walkway Deck (x=2..45, y=10..19) ---
    c.rect(2, 10, 45, 20, kur[0])
    # Outer rusted angle-iron deck stringers
    c.hline(3, 44, 10, cha[3])
    c.vline(3, 10, 19, stl[4])
    c.vline(44, 10, 19, cha[2])

    # Crisp woven industrial steel mesh grating across y=11..18
    for gy in range(11, 19):
        for gx in range(4, 44):
            if gy % 2 == 1:
                # Longitudinal load-bearing grating bars with patchy rust corrosion
                if (gx + gy * 3) % 7 == 0:
                    col = cha[4]
                elif (gx * 5 + gy) % 6 == 0:
                    col = cha[3]
                else:
                    col = stl[3] if gx < 30 else stl[2]
                c.px(gx, gy, col)
            else:
                # Transverse cross-bars every 3px; dark sewer void slots between them!
                if gx % 3 == 0:
                    c.px(gx, gy, stl[4] if (gx + gy) % 5 != 0 else cha[3])
                else:
                    c.px(gx, gy, tea[1] if (20 <= gx <= 28 and gy in (14, 16)) else kur[1])

    # Bolted checker-plate steel repair patch on left-center deck (x=15..22, y=12..17)
    c.rect(15, 12, 22, 17, stl[2])
    c.frame(15, 12, 22, 17, kur[1])
    c.hline(16, 21, 13, stl[4])
    for tx, ty in ((17, 14), (19, 14), (16, 15), (20, 15), (18, 16)):
        c.px(tx, ty, ibu[5])
    c.px(16, 16, cha[3])
    c.px(21, 16, mos[2])

    # Bright sunlit front deck angle-iron lip (y=19) + 1px overhang shadow (y=20)
    c.hline(3, 44, 19, stl[5])
    for rx in (9, 10, 18, 27, 28, 37, 38):
        c.px(rx, 19, cha[5])
    c.hline(3, 44, 20, kur[0])

    # --- 4) Front Vertical Riveted I-Beam Girder & Arch Brackets (x=2..45, y=21..27) ---
    c.rect(3, 21, 44, 25, cha[2])
    c.hline(3, 44, 21, brk[1])
    c.hline(3, 44, 25, cha[4])  # bottom I-beam flange
    c.hline(3, 44, 26, kur[0])
    for sx in range(8, 41, 6):
        c.vline(sx, 21, 24, kur[1])
        c.px(sx + 1, 22, stl[4])  # girder web rivets
        c.px(sx + 1, 24, cha[4])
    # Gusset brackets anchoring girder ends into piers
    c.rect(7, 25, 10, 27, cha[1])
    c.line(7, 27, 10, 25, cha[3])
    c.rect(37, 25, 40, 27, cha[1])
    c.line(37, 25, 40, 27, cha[3])

    # --- 5) South (Front) Rusted Steel Handrail (offset down to y=11..23 in true 3/4 depth!) ---
    # Front top rail (y=11..12): brighter sunlit highlight to separate crisply from deck behind
    c.hline(3, 44, 10, kur[0])
    c.hline(4, 43, 11, cha[5])
    c.hline(7, 19, 11, ibu[6])
    c.hline(27, 36, 11, stl[5])
    c.hline(3, 44, 12, kur[0])
    # Front mid-rail (y=15..16)
    c.hline(4, 43, 15, cha[4])
    c.hline(10, 21, 15, stl[4])
    c.hline(4, 43, 16, kur[0])
    # 5 front vertical posts bolted onto the front I-beam fascia (y=11..24)
    for px0 in (4, 14, 24, 33, 43):
        c.vline(px0 - 1, 11, 24, kur[0])
        c.vline(px0, 11, 24, ibu[5] if px0 in (14, 33) else cha[5])
        c.vline(px0 + 1, 11, 24, cha[2])
        c.px(px0, 22, whi[6])  # bright bolt head on girder face

    # Small glowing amber path-marker beacon clipped to center front post (x=23..25, y=11..14)
    c.rect(23, 11, 25, 14, kur[0])
    c.px(24, 12, whi[6])
    c.px(24, 13, org[5])
    c.px(23, 12, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-sew-slime (3x2 = 48x32, Class C, decal)
# Walkable shallow glowing toxic green chemical runoff puddle over wet concrete.
# Flat ground decal: organic silhouette, ZERO upright box, ZERO drop shadow.
# ---------------------------------------------------------------------------
def make_sew_slime() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    asp = R["asphalt"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]
    tea = R["teal"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]
    whi = R["white"]

    # --- 1) Organic Multi-Lobed Chemical Runoff Footprint over Wet Concrete ---
    lobes = [
        (24.0, 16.0, 17.2, 9.4),
        (13.5, 14.0, 9.6, 7.0),
        (34.5, 17.5, 10.0, 7.2),
        (20.5, 21.0, 9.8, 5.8),
        (29.0, 11.2, 8.6, 5.4),
    ]
    # Damp etched concrete outer meniscus
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx, lry, pav[0])
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx - 1.1, lry - 0.9, fol[0])

    # Dark olive-emerald toxic shallow rim
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx - 2.2, lry - 1.7, fol[2])
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx - 3.6, lry - 2.6, fol[3])

    # Small satellite toxic splash droplets on surrounding floor
    c.rect(4, 10, 5, 11, pav[0])
    c.px(5, 10, fol[5])
    c.rect(42, 11, 44, 12, pav[0])
    c.px(43, 11, grn[4])
    c.rect(9, 24, 11, 25, pav[0])
    c.px(10, 24, fol[4])
    c.rect(37, 25, 38, 26, pav[0])
    c.px(37, 25, fol[5])

    # --- 2) Luminous Bioluminescent Chemical Core & Swirling Runoff Currents ---
    c.ellipse(23.5, 15.8, 12.2, 5.8, lwn[4])
    c.ellipse(15.0, 14.2, 5.8, 3.6, fol[4])
    c.ellipse(33.0, 17.5, 6.2, 3.8, grn[3])

    swirls = [
        (9, 26, 32, fol[5]),
        (10, 24, 34, fol[5]),
        (11, 12, 19, fol[5]),
        (12, 10, 22, fol[6]),
        (13, 13, 29, grn[5]),
        (14, 11, 26, fol[5]),
        (15, 16, 35, fol[6]),
        (16, 14, 32, yel[4]),
        (17, 19, 37, fol[5]),
        (18, 15, 35, grn[4]),
        (19, 21, 33, fol[6]),
        (20, 18, 29, fol[5]),
        (21, 17, 26, lwn[5]),
        (22, 19, 25, fol[4]),
    ]
    for sy, sx0, sx1, scol in swirls:
        c.hline(sx0, sx1, sy, scol)

    # Dark eddy breaks inside the glowing pool for authentic liquid depth
    c.hline(17, 22, 14, fol[2])
    c.hline(25, 31, 17, grn[2])
    c.hline(14, 18, 17, tea[2])

    # Blazing radioactive chartreuse-white core highlights
    c.hline(14, 18, 12, yel[5])
    c.hline(21, 27, 15, yel[5])
    c.hline(23, 25, 15, whi[6])
    c.hline(24, 29, 19, yel[5])

    # --- 3) Surface Gas Bubbles & Half-Submerged Hazard Canister Fragment ---
    # Bubble 1 (upper-left pool, x=14..16, y=13..15)
    c.rect(14, 13, 16, 15, fol[2])
    c.px(15, 14, fol[6])
    c.px(14, 13, whi[6])
    # Bubble 2 (right-center large bubble, x=31..34, y=14..16)
    c.rect(31, 14, 34, 16, grn[2])
    c.rect(32, 15, 33, 15, fol[6])
    c.px(32, 14, whi[6])
    # Bubble 3 (tiny popped ring at x=27..28, y=11..12)
    c.px(27, 11, whi[6])
    c.px(28, 12, fol[6])

    # Half-dissolved yellow/steel bio-hazard canister lid stuck flat in lower-left sludge (x=11..17, y=19..23)
    c.rect(11, 19, 17, 23, kur[1])
    c.px(11, 19, fol[2])
    c.px(17, 23, fol[1])
    c.rect(12, 20, 16, 22, stl[3])
    c.hline(12, 15, 20, yel[4])
    c.px(13, 21, kur[0])
    c.px(15, 21, yel[3])
    # Slime lapping partially over the canister edge
    c.hline(14, 17, 22, fol[4])
    c.px(15, 21, fol[5])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-sew-box (2x2 = 32x32, Class A)
# Heavy cast-metal waterproof junction box with glowing amber indicator bulb.
# ---------------------------------------------------------------------------
def make_sew_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    cha = R["cha"]
    mos = R["moss"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    gls = R["glass"]
    nav = R["navy"]
    whi = R["white"]

    # Ground contact shadow + warm amber floor bounce
    c.rect(4, 28, 28, 30, asp[0])
    c.hline(6, 26, 31, asp[1])
    c.hline(12, 19, 29, org[0])

    # --- 1) Damp Concrete Mounting Plinth & Armored Conduit Pipes (y=15..28) ---
    c.rect(6, 24, 25, 28, kur[0])
    c.rect(7, 24, 24, 25, con[4])  # 2px 3/4 plinth shelf
    c.rect(7, 26, 24, 27, pav[1])
    c.px(8, 27, mos[1])
    c.px(22, 27, mos[2])

    # Left & right armored waterproof conduits curving down into floor
    c.rect(3, 15, 6, 28, kur[0])
    c.px(3, 15, None)
    c.vline(4, 16, 27, ibu[5])
    c.vline(5, 16, 27, stl[2])
    for ry in (18, 21, 24):
        c.hline(4, 5, ry, kur[2])
    c.hline(4, 6, 16, yel[3])  # brass gland nut

    c.rect(25, 18, 28, 28, kur[0])
    c.px(28, 18, None)
    c.vline(26, 19, 27, stl[4])
    c.vline(27, 19, 27, kur[2])
    c.hline(25, 27, 19, yel[3])

    # --- 2) Heavy Cast-Metal Junction Box Chassis & 6px 3/4 Top Plane (x=6..25, y=6..24) ---
    c.rect(6, 6, 25, 24, kur[0])
    c.px(6, 6, None)
    c.px(25, 6, None)

    # 6px deep 3/4 ribbed cast-iron top hood (y=6..11)
    c.rect(7, 7, 24, 11, kaw[3])
    c.hline(8, 23, 6, kaw[2])
    c.hline(7, 21, 7, kaw[5])
    c.vline(7, 7, 11, kaw[5])
    # Warm amber bounce light from top bulb onto roof deck
    c.rect(12, 7, 19, 9, org[2])
    c.hline(13, 18, 7, org[4])
    # Sunlit waterproof drip-hood front lip (y=11) + 1px overhang shadow (y=12)
    c.hline(7, 24, 11, ibu[5])
    c.hline(12, 19, 11, yel[4])
    c.hline(7, 24, 12, kur[0])

    # --- 3) Top-Mounted Caged Glowing Amber Indicator Bulb (x=13..18, y=1..7) ---
    c.rect(13, 1, 18, 7, kur[0])
    c.px(13, 1, None)
    c.px(18, 1, None)
    c.hline(13, 18, 6, yel[3])     # brass mounting collar
    c.rect(14, 2, 17, 5, org[4])   # glowing amber glass dome
    c.rect(14, 3, 16, 4, yel[5])
    c.px(15, 3, whi[6])            # blazing filament core
    c.px(16, 2, org[5])
    # Fine protective wire cage bars across bulb
    c.px(13, 3, stl[3])
    c.px(18, 3, stl[2])
    c.hline(14, 17, 1, stl[4])

    # --- 4) Front Gasketed Waterproof Hatch, Telemetry Window & Breaker Switch (y=13..23) ---
    c.rect(7, 13, 24, 23, kaw[2])
    c.vline(7, 13, 23, kaw[4])
    c.vline(24, 13, 23, kur[2])
    c.frame(8, 13, 23, 23, kaw[1])  # heavy rubber gasket seam
    # 4 recessed corner hex bolts + 2 right-hand cam latches
    for bx, by in ((8, 13), (22, 13), (8, 23), (22, 23)):
        c.px(bx, by, ibu[5])
    c.rect(24, 15, 25, 16, ibu[6])
    c.rect(24, 20, 25, 21, ibu[6])

    # Upper-left backlit cyan telemetry gauge window (x=9..14, y=14..17)
    c.rect(9, 14, 14, 17, nav[0])
    c.hline(10, 13, 15, gls[6])
    c.px(10, 15, whi[6])
    c.hline(10, 12, 16, tea[4])
    c.px(13, 16, tea[5])

    # Upper-right rotary waterproof kill-switch (x=16..21, y=14..18)
    c.rect(16, 14, 21, 18, yel[4])
    c.px(16, 14, yel[5])
    c.rect(17, 15, 20, 17, kur[1])
    c.line(17, 17, 20, 15, red[4])
    c.px(19, 15, red[5])

    # Lower-left high-voltage warning badge & lower-right rust streaks (y=19..22)
    c.rect(9, 19, 13, 22, yel[4])
    c.px(10, 19, yel[5])
    c.px(11, 20, kur[0])
    c.px(10, 21, kur[0])
    c.px(11, 21, org[5])
    # Stamped louvers & rust drip on lower-right door
    c.hline(16, 21, 20, kur[1])
    c.hline(16, 21, 22, kur[1])
    c.px(18, 21, cha[3])
    c.px(18, 22, cha[2])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-sew-lad (1x3 = 16x48, Class A)
# Damp galvanized steel vertical wall ladder descending into a dark shaft.
# ---------------------------------------------------------------------------
def make_sew_lad() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    mos = R["moss"]
    gls = R["glass"]
    whi = R["white"]

    # Bottom shaft floor contact shadow
    c.rect(1, 45, 14, 46, asp[0])
    c.hline(2, 13, 47, asp[1])

    # --- 1) Top 3/4 Manhole Curb Block & Galvanized Safety Grab-Hoops (x=1..14, y=1..11) ---
    c.rect(1, 4, 14, 11, kur[0])
    # 6px deep 3/4 concrete manhole landing collar (y=5..10)
    c.rect(2, 5, 13, 10, con[3])
    c.hline(2, 12, 5, con[4])
    c.hline(2, 13, 10, con[5])   # bright sunlit front concrete curb lip
    # Dark shaft entry recess inside top collar
    c.rect(4, 6, 11, 9, ink[0])
    c.hline(4, 11, 6, pav[1])

    # Twin curved galvanized steel grab-rails rising above manhole landing (x=2..4 & x=11..13, y=1..7)
    for gx, dir_in in ((3, 1), (12, -1)):
        c.rect(gx - 1, 1, gx + 1, 7, kur[0])
        c.vline(gx, 2, 7, ibu[6])
        c.px(gx, 2, whi[6])
        c.px(gx + dir_in, 2, stl[4])
        c.px(gx + dir_in, 3, kur[0])

    # --- 2) Damp Recessed Concrete Shaft Pier & Dark Chute Backing (x=1..14, y=11..44) ---
    c.rect(1, 11, 14, 44, kur[0])
    # Left & right concrete shaft cheeks (x=2..3 and x=12..13)
    c.rect(2, 11, 3, 42, pav[2])
    c.vline(2, 11, 41, con[3])
    c.rect(12, 11, 13, 42, pav[1])
    # Deep dark vertical shaft recess behind ladder (x=4..11, y=11..41)
    c.rect(4, 11, 11, 41, ink[0])
    for my in range(15, 41, 6):
        c.hline(2, 3, my, pav[0])
        c.hline(12, 13, my, pav[0])
        c.hline(5, 10, my, kur[0])  # subtle damp masonry course in shaft shadow
    # Damp moss & rust streaks on concrete shaft cheeks
    for mx, my, mc in [(2, 18, mos[2]), (3, 19, mos[1]), (12, 27, mos[2]), (13, 28, mos[1]), (2, 34, cha[2]), (12, 37, mos[1])]:
        c.px(mx, my, mc)

    # Bottom 3/4 concrete shaft step & bolted anchor base (x=1..14, y=41..45)
    c.rect(2, 41, 13, 42, con[3])
    c.hline(2, 11, 41, con[4])
    c.rect(2, 43, 13, 44, pav[1])

    # --- 3) 3/4 Stand-Off Brackets & Damp Galvanized Steel Vertical Ladder (x=3..12, y=6..44) ---
    # 3 pairs of bolted steel stand-off wall brackets projecting the ladder forward
    for by in (13, 25, 37):
        c.rect(2, by, 5, by + 1, stl[2])
        c.px(2, by, ibu[5])
        c.rect(10, by, 13, by + 1, kur[2])
        c.px(13, by, stl[3])

    # Left (x=3..4) & Right (x=11..12) vertical galvanized steel box stringer rails
    c.rect(3, 6, 4, 43, stl[3])
    c.vline(3, 6, 43, ibu[6])     # crisp sunlit galvanized outer edge
    c.rect(11, 6, 12, 43, stl[2])
    c.vline(11, 6, 43, ibu[5])
    # Damp condensation droplets & minor rust spots on rails
    for wy in (12, 22, 31):
        c.px(3, wy, whi[6])
        c.px(11, wy + 3, gls[6])
    c.px(4, 28, cha[3])
    c.px(12, 19, cha[2])

    # Bolted steel base footplates on concrete sill (y=41..43)
    c.rect(2, 42, 5, 43, stl[4])
    c.px(3, 42, whi[6])
    c.rect(10, 42, 13, 43, stl[3])
    c.px(12, 42, ibu[5])

    # 7 cylindrical anti-slip steel rungs (y=9, 14, 19, 24, 29, 34, 39)
    for ry in (9, 14, 19, 24, 29, 34, 39):
        c.hline(5, 10, ry - 1, kur[0])
        c.hline(5, 10, ry, cwh[5])      # bright cylindrical rung top
        c.px(6, ry, whi[6])
        c.px(8, ry, stl[4])             # anti-slip knurled texture
        c.hline(5, 10, ry + 1, stl[2])  # rung underside shade
        if ry == 29:
            c.px(9, ry, cha[4])         # spot of rust on mid rung

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-sew-filt (3x3 = 48x48, Class A)
# Industrial riveted filtration tank with pressure dial and dripping outlet pipe.
# ---------------------------------------------------------------------------
def make_sew_filt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    mid = R["midori"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]
    tea = R["teal"]
    gls = R["glass"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]

    # Ground contact shadow & toxic puddle under dripping right spigot
    c.ellipse(22.0, 43.5, 16.5, 3.2, asp[0])
    c.hline(9, 35, 46, asp[1])
    c.ellipse(41.5, 44.0, 4.8, 2.2, pav[0])
    c.ellipse(41.5, 44.0, 3.6, 1.5, tea[2])
    c.hline(40, 43, 44, fol[5])
    c.px(42, 44, whi[6])  # splash glint

    # --- 1) Concrete Circular Base Pad & Steel Support Legs (x=7..37, y=38..45) ---
    c.ellipse(22.0, 41.5, 15.5, 3.8, kur[0])
    c.ellipse(22.0, 41.0, 14.5, 3.0, con[3])
    c.ellipse(21.0, 40.5, 13.0, 2.2, con[4])
    c.hline(10, 34, 43, pav[1])
    for mx in (11, 12, 31, 32):
        c.px(mx, 43, mos[1])

    # --- 2) Main Cylindrical Verdigris-Steel Filtration Tank (x=7..37, y=6..40, cx=22) ---
    # Vertical cylinder walls (x=7..37, y=10..38) + curved elliptical bottom skirt
    c.ellipse(22.0, 38.0, 15.2, 4.2, kur[0])
    c.rect(7, 10, 37, 38, kur[0])

    # Smooth 3D cylindrical vertical shading across x=8..36
    for x in range(8, 37):
        if x <= 9:
            col = mid[1]
        elif x <= 12:
            col = mid[3]
        elif x <= 16:
            col = mid[5]  # top-left cylindrical highlight band
        elif x <= 22:
            col = mid[3]
        elif x <= 28:
            col = mid[2]
        elif x <= 33:
            col = mid[1]  # core right cylinder shadow
        else:
            col = kaw[2]  # subtle right-edge ambient bounce
        y_bot = int(round(38.0 + 3.2 * math.sqrt(max(0.0, 1.0 - ((x - 22.0) / 14.5) ** 2))))
        c.vline(x, 11, y_bot, col)
        c.px(x, y_bot + 1, kur[0])

    # Bolted tank skirt support legs at left, center, right
    for lx in (9, 21, 32):
        c.rect(lx, 38, lx + 2, 42, kur[0])
        c.vline(lx + 1, 38, 41, stl[4] if lx < 30 else stl[2])

    # --- 3) Prominent 10px 3/4 Elliptical Top Dome & Bolted Manhole Lid (y=5..15) ---
    c.ellipse(22.0, 10.5, 15.2, 5.2, kur[0])
    c.ellipse(22.0, 10.5, 14.2, 4.3, mid[3])
    c.ellipse(20.5, 10.0, 11.5, 3.3, mid[4])
    c.ellipse(18.5, 9.5, 7.5, 2.2, mid[6])
    # Curved top tank rim lip & 1px shadow seam along front arc (y=13..15)
    for x in range(8, 37):
        ry = int(round(10.5 + 4.3 * math.sqrt(max(0.0, 1.0 - ((x - 22.0) / 14.2) ** 2))))
        c.px(x, ry, ibu[5] if x < 26 else stl[3])
        c.px(x, ry + 1, kur[1])

    # Raised elliptical bolted inspection hatch on top dome (cx=22, cy=9.2, rx=6.8, ry=2.5)
    c.ellipse(22.0, 9.2, 6.8, 2.5, kur[0])
    c.ellipse(22.0, 9.0, 5.8, 1.8, stl[4])
    c.hline(18, 24, 8, ibu[6])
    for hx in (17, 20, 24, 27):
        c.px(hx, 9, whi[6] if hx < 23 else stl[3])

    # Brass pressure-relief bleed valve & top-left pipe stub (x=12..15, y=2..8)
    c.rect(12, 2, 15, 8, kur[0])
    c.vline(13, 3, 7, yel[4])
    c.vline(14, 3, 7, yel[2])
    c.px(13, 3, whi[6])

    # --- 4) Curved Elliptical Riveted Steel Girth Bands & Rust Weeping ---
    for base_y in (21, 31):
        for x in range(8, 37):
            curve = int(round(2.2 * math.sqrt(max(0.0, 1.0 - ((x - 22.0) / 14.5) ** 2))))
            gy = base_y + curve
            bcol = ibu[5] if 12 <= x <= 17 else stl[3] if x < 27 else stl[1]
            c.px(x, gy, bcol)
            c.px(x, gy + 1, kur[1])
            if (x - 9) % 4 == 0:
                c.px(x, gy, whi[6] if x <= 18 else stl[4])  # rivet head
                if x in (13, 25, 29) and base_y == 21:
                    c.vline(x, gy + 2, gy + 5, cha[3])      # rust streak below rivet
                    c.px(x, gy + 6, cha[2])

    # --- 5) Recessed Sight-Glass Level Column (x=21..25, y=17..32) & Analog Pressure Dial (x=10..16, y=16..22) ---
    # Sight-glass column showing glowing toxic green-cyan filtered liquid level
    c.rect(21, 17, 25, 32, kur[0])
    c.frame(21, 17, 25, 32, stl[3])
    c.rect(22, 18, 24, 21, gls[0])    # dark air gap at top
    c.rect(22, 22, 24, 31, tea[3])    # filtered liquid column
    c.vline(23, 23, 30, fol[5])
    c.hline(22, 24, 22, gls[6])       # bright liquid meniscus
    c.vline(22, 19, 29, whi[6])       # specular glass reflection line

    # Round brass-bezel analog pressure dial on upper-left front (x=10..16, y=16..22)
    c.rect(10, 16, 16, 22, kur[0])
    c.px(10, 16, mid[3])
    c.px(16, 16, mid[5])
    c.px(10, 22, mid[3])
    c.px(16, 22, mid[4])
    c.frame(11, 17, 15, 21, yel[3])
    c.px(11, 17, yel[5])
    c.rect(12, 18, 14, 20, whi[6])
    c.px(13, 19, red[4])              # red dial needle
    c.px(14, 18, red[3])

    # --- 6) Right Bolted Outlet Pipe, Red T-Valve & Dripping Spigot (x=36..44, y=24..40) ---
    c.rect(36, 27, 43, 32, kur[0])
    c.vline(37, 27, 32, ibu[5])       # tank outlet flange
    c.hline(38, 42, 28, ibu[5])
    c.hline(38, 42, 29, stl[3])
    c.hline(38, 42, 30, stl[2])
    # Red shutoff T-valve handle above pipe (x=38..42, y=24..27)
    c.rect(38, 24, 42, 26, kur[0])
    c.hline(39, 41, 25, red[4])
    c.px(39, 25, red[5])
    c.vline(40, 26, 27, yel[3])
    # Downward elbow spigot nozzle (x=41..43, y=29..36)
    c.rect(41, 29, 44, 36, kur[0])
    c.vline(42, 29, 35, ibu[5])
    c.vline(43, 30, 35, stl[2])
    c.hline(41, 44, 35, stl[4])
    # Mid-air glowing filtered droplet falling at (42, 38..39)
    c.px(42, 38, whi[6])
    c.px(42, 39, fol[5])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-sew-gril (3x2 = 48x32, Class A)
# Thick rusted vertical iron sewer grating blocking a dark concrete culvert.
# ---------------------------------------------------------------------------
def make_sew_gril() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    nav = R["navy"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    brk = R["brick"]
    mos = R["moss"]
    fol = R["foliage"]
    tea = R["teal"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]

    # Ground contact shadow & concrete culvert sill apron (x=2..45, y=25..30)
    c.rect(2, 28, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) Massive 3/4 Concrete Culvert Headwall & 7px Top Deck (x=3..44, y=2..28) ---
    c.rect(3, 2, 44, 28, kur[0])
    c.px(3, 2, None)
    c.px(44, 2, None)

    # 7px deep 3/4 horizontal concrete headwall top slab (y=3..8)
    c.rect(4, 3, 43, 8, con[3])
    c.hline(5, 42, 3, con[2])
    c.rect(4, 4, 31, 6, con[4])
    c.vline(4, 4, 8, con[4])
    # Masonry expansion joints on top slab
    for jx in (14, 33):
        c.vline(jx, 3, 7, pav[1])
        c.vline(jx + 1, 4, 7, con[4])
    # Moss clusters & stenciled orange culvert sector marker on top-left
    for mx, my, mc in [(36, 3, mos[1]), (37, 4, mos[2]), (38, 4, mos[3]), (39, 5, mos[1]), (8, 3, mos[1])]:
        c.px(mx, my, mc)
    c.rect(6, 5, 9, 7, org[4])
    c.px(7, 6, kur[0])
    # Crisp sunlit front concrete headwall edge (y=8) + 1px lintel overhang shadow (y=9)
    c.hline(4, 43, 8, con[5])
    c.hline(4, 29, 8, con[6])
    c.hline(4, 43, 9, kur[0])

    # Left (x=4..10) & Right (x=37..43) Concrete Abutment Piers (y=10..27)
    for px0, px1, lit in ((4, 10, True), (37, 43, False)):
        c.rect(px0, 10, px1, 27, pav[2] if lit else pav[1])
        if lit:
            c.vline(px0, 10, 25, con[3])
        for sy in (15, 21):
            c.hline(px0, px1, sy, pav[0] if not lit else pav[1])
        # Damp dark sewer tidemark & moss at base of piers
        c.rect(px0, 23, px1, 27, pav[0])
        c.px(px0 + 2, 22, mos[1])
        c.px(px0 + 4, 24, mos[2])
        c.px(px0 + 3, 16, cha[2])

    # --- 2) Recessed Dark Culvert Tunnel Mouth & Concrete Sill (x=11..36, y=10..27) ---
    c.rect(11, 10, 36, 25, ink[0])
    # 3/4 inner concrete tunnel lintel soffit (y=10..11) & left inner wall thickness (x=11..12)
    c.rect(11, 10, 36, 11, pav[0])
    c.rect(11, 11, 12, 24, pav[1])
    # Murky dark sewer water inside culvert bottom (y=22..25)
    c.rect(13, 22, 36, 25, tea[0])
    c.hline(15, 33, 23, tea[1])
    c.hline(18, 28, 24, fol[2])

    # Front 3/4 concrete culvert floor sill / spillway step (x=10..37, y=25..28)
    c.rect(10, 25, 37, 26, con[2])
    c.rect(10, 27, 37, 27, pav[0])
    # Murky green-cyan effluent trickling out over the center sill
    c.rect(18, 25, 29, 28, tea[1])
    c.hline(20, 27, 26, fol[3])
    c.hline(22, 25, 27, tea[3])

    # --- 3) Thick Rusted Vertical Iron Sewer Grating Bars & Padlocked Chain (x=11..36, y=10..25) ---
    # Two horizontal riveted flat-iron crossbars (y=13..14 and y=20..21)
    for cy in (13, 20):
        c.hline(11, 36, cy, cha[3])
        c.hline(11, 36, cy + 1, kur[1])

    # 6 heavy 2px-wide rusted wrought-iron vertical bars
    for bx in (13, 17, 21, 25, 29, 33):
        for by in range(10, 26):
            if by >= 23:
                # Wet algae & dark corrosion at water line
                c.px(bx, by, mos[2] if (bx + by) % 2 == 0 else cha[2])
                c.px(bx + 1, by, kur[1])
            else:
                lcol = stl[4] if (bx + by) % 5 == 0 else cha[5] if by < 16 else cha[4]
                rcol = cha[1] if (bx + by) % 3 == 0 else kur[1]
                c.px(bx, by, lcol)
                c.px(bx + 1, by, rcol)
        # Rivet heads where vertical bars cross horizontal flat bars
        c.px(bx, 13, ibu[5] if bx < 25 else cha[5])
        c.px(bx, 20, cha[5])

    # Rusted security chain & brass padlock wrapped across middle two bars (x=21..26, y=16..18)
    c.hline(21, 26, 16, stl[4])
    c.hline(21, 26, 17, kur[2])
    c.rect(23, 17, 24, 18, yel[4])  # brass padlock
    c.px(23, 17, whi[6])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-sew-camp (2x2 = 32x32, Class A)
# Hidden runner stash with glowing LED lantern, ration tins, and dry duffel bag.
# ---------------------------------------------------------------------------
def make_sew_camp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    asp = R["asphalt"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    kaw = R["kawara"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]

    # Ground contact shadow + warm lantern glow on damp floor
    c.rect(2, 27, 29, 29, asp[0])
    c.hline(4, 27, 30, asp[1])

    # --- 1) Low 3/4 Slatted Wooden Duckboard Pallet (x=2..28, y=21..28) ---
    c.rect(2, 21, 28, 28, dwd[0])
    # 3/4 plank slats keeping survival stash off wet sewer floor
    for py in (22, 24):
        c.hline(3, 27, py, ced[3])
        c.hline(4, 19, py, ced[4])
    c.hline(3, 27, 23, dwd[1])
    c.hline(3, 27, 25, ced[5])     # front sunlit pallet edge
    c.rect(3, 26, 27, 27, wod[2])  # front plank thickness
    for gx in (9, 16, 22):
        c.vline(gx, 26, 27, dwd[0])

    # --- 2) Olive-Drab Polymer Survival Supply Crate (back-left, x=3..18, y=9..23) ---
    c.rect(3, 9, 18, 23, kur[0])
    c.px(3, 9, None)
    # 6px deep 3/4 molded crate lid top plane (y=9..14)
    c.rect(4, 10, 17, 14, mid[3])
    c.hline(4, 17, 9, mid[2])
    c.hline(4, 16, 10, mid[4])
    # Warm lantern bounce on right side of crate lid!
    c.rect(13, 10, 17, 13, mid[5])
    c.px(16, 11, yel[4])
    # Stenciled orange/white ration stripe & lid ribs
    c.hline(6, 12, 12, org[4])
    c.px(8, 12, whi[6])
    c.hline(4, 17, 14, mid[5])     # front lid lip
    c.hline(4, 17, 15, kur[0])     # 1px lid overhang shadow

    # Crate front elevation & silver toggle clasps (y=16..22)
    c.rect(4, 16, 17, 22, mid[2])
    c.vline(4, 16, 22, mid[3])
    c.rect(6, 16, 7, 18, ibu[6])   # left clasp
    c.rect(14, 16, 15, 18, ibu[6]) # right clasp
    c.hline(5, 16, 20, mid[1])

    # --- 3) Stacked Metallic Synth-Ration Tins (on crate left & front pallet) ---
    # Tin 1 (x=5..8, y=5..10): tall blue-label protein can
    c.rect(5, 5, 8, 10, kur[0])
    c.hline(6, 7, 5, whi[6])       # shiny 3/4 tin lid
    c.hline(5, 8, 6, cwh[5])
    c.rect(5, 7, 8, 9, blu[4])
    c.px(6, 8, whi[6])
    # Tin 2 (x=9..12, y=6..11): compact red-label ration tin
    c.rect(9, 6, 12, 11, kur[0])
    c.hline(10, 11, 6, whi[6])
    c.hline(9, 12, 7, ibu[5])
    c.rect(9, 8, 12, 10, red[4])
    c.px(10, 9, yel[5])
    # Spare ration tin sitting on pallet front-left (x=4..7, y=20..25)
    c.rect(4, 20, 7, 25, kur[0])
    c.hline(5, 6, 20, whi[6])
    c.hline(4, 7, 21, ibu[5])
    c.rect(4, 22, 7, 24, org[4])
    c.px(5, 23, whi[6])

    # --- 4) Dry Waterproof Tactical Runner Duffel Bag (front-right, x=13..29, y=15..27) ---
    c.rect(13, 15, 29, 26, kur[0])
    for cx, cy in ((13, 15), (14, 15), (29, 15), (28, 15), (13, 26), (29, 26)):
        c.px(cx, cy, None)
    # 6px 3/4 cylindrical tarpaulin bag top (y=16..20)
    c.rect(14, 16, 28, 20, kaw[4])
    c.hline(15, 26, 16, kaw[5])
    # Warm golden-cyan lantern highlight hitting top of duffel bag
    c.hline(17, 24, 16, yel[4])
    c.hline(18, 23, 17, kaw[6])
    # Heavy waterproof zipper track along top-front curve (y=19)
    c.hline(15, 27, 19, kur[1])
    for zx in range(16, 27, 2):
        c.px(zx, 19, ibu[5])
    c.px(20, 19, whi[6])           # metal zipper pull

    # Front rounded duffel belly & end-cap pocket (y=20..25)
    c.rect(14, 20, 28, 25, nav[2])
    c.hline(15, 27, 25, nav[1])
    c.vline(26, 17, 25, kur[1])    # right end-pocket seam
    c.px(27, 21, tea[4])           # cyber runner patch on end pocket

    # Twin high-vis orange webbing straps wrapping over duffel bag (x=17 & x=24)
    for sx in (17, 24):
        c.vline(sx, 16, 25, org[4])
        c.px(sx, 17, org[5])
        c.px(sx, 21, kur[0])       # strap buckle

    # --- 5) Glowing Cyberpunk LED Camping Lantern (upper-right focal hero, x=18..25, y=2..15) ---
    # Wire carry handle (x=20..23, y=2..4)
    c.hline(20, 23, 2, stl[4])
    c.px(19, 3, stl[4])
    c.px(24, 3, stl[3])
    # Lantern hood cap (x=18..25, y=4..6)
    c.rect(18, 4, 25, 6, kur[0])
    c.px(18, 4, None)
    c.px(25, 4, None)
    c.hline(19, 24, 4, stl[4])     # 3/4 cap top bevel
    c.hline(19, 24, 5, kur[2])

    # Blazing dual-tone Amber + Cyan LED Lantern Globe (x=18..25, y=7..12)
    c.rect(18, 7, 25, 12, kur[0])
    c.rect(19, 7, 24, 12, org[4])
    c.rect(20, 7, 23, 11, yel[5])
    c.rect(21, 8, 22, 10, whi[6])  # incandescent white-hot LED core
    c.hline(20, 23, 7, gls[6])     # cyan upper LED ring accent
    # Protective vertical cage struts on left/right of globe
    c.vline(19, 7, 12, org[3])
    c.vline(24, 7, 12, org[3])

    # Lantern battery base sitting on rear crate/box ledge (x=18..25, y=13..15)
    c.rect(18, 13, 25, 15, kur[0])
    c.hline(19, 24, 13, org[4])
    c.hline(19, 24, 14, kur[2])
    c.px(21, 14, tea[5])           # tiny green/cyan charge LED on base

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-sew-man (2x2 = 32x32, Class C, decal)
# Walkable heavy patterned cast-iron city manhole cover set into asphalt (ajar/open).
# Flat ground decal: flush street collar + slid-open patterned lid, ZERO tall box.
# ---------------------------------------------------------------------------
def make_sew_man() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    tar = R["tarmac"]
    pav = R["pavement"]
    brk = R["brick"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    ink = R["ink"]
    cha = R["cha"]
    tea = R["teal"]
    yel = R["yellow"]
    cwh = R["coolwhite"]

    # --- 1) Flush Weathered Circular Asphalt Collar (cx=14.0, cy=15.0, rx=12.2, ry=11.2) ---
    c.ellipse(14.0, 15.0, 12.2, 11.2, asp[1])
    c.ellipse(14.0, 15.0, 11.0, 10.0, tar[1])
    c.ring(14.0, 15.0, 11.2, 10.2, 9.4, 8.5, tar[2])
    # Tarmac expansion cracks & painted yellow utility alignment mark on asphalt collar
    c.px(5, 9, asp[0])
    c.px(4, 10, asp[0])
    c.px(13, 4, yel[4])
    c.px(14, 4, yel[3])
    c.px(7, 23, asp[0])

    # Flush cast-iron seating ring embedded in asphalt (cx=13.5, cy=15.0, rx=9.4, ry=8.5)
    c.ellipse(13.5, 15.0, 9.4, 8.5, kur[0])
    c.ring(13.5, 15.0, 8.8, 7.9, 7.3, 6.5, stl[2])
    # Sunlit bottom-right inner rim bevel & top-left inner shadow
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        rx = round(13.5 + 8.1 * math.cos(rad))
        ry = round(15.0 + 7.2 * math.sin(rad))
        if 15 <= deg <= 145:
            c.px(rx, ry, ibu[4])

    # --- 2) Dark Open Manhole Shaft Mouth & Top Ladder Rungs (cx=13.5, cy=15.0) ---
    c.ellipse(13.5, 15.0, 7.3, 6.5, ink[0])
    # 2px 3/4 north-west brick/concrete shaft throat thickness visible inside opening
    for y in range(9, 17):
        for x in range(7, 18):
            dx = (x - 13.5) / 7.2
            dy = (y - 15.0) / 6.4
            if dx * dx + dy * dy <= 0.98:
                dx_s = (x - 14.2) / 6.8
                dy_s = (y - 16.8) / 5.8
                if dx_s * dx_s + dy_s * dy_s > 0.88:
                    c.px(x, y, brk[1] if (x + y) % 3 == 0 else pav[1])
    # Top two damp galvanized iron ladder rungs glinting inside dark shaft + faint cyan mist deep below
    c.hline(9, 13, 12, stl[4])
    c.px(10, 12, cwh[4])
    c.hline(9, 12, 15, stl[2])
    c.px(11, 18, tea[1])
    c.px(12, 18, tea[2])

    # --- 3) Heavy Patterned Cast-Iron Manhole Cover Slid Ajar onto Lower-Right Asphalt (cx=19.0, cy=17.5) ---
    # Subtle 1px contact crease where heavy iron cover rests on asphalt/ring
    c.ellipse(19.3, 18.2, 9.2, 8.2, asp[0])

    # Cast-iron disc body (rx=9.0, ry=8.0)
    c.ellipse(19.0, 17.5, 9.0, 8.0, kur[0])
    c.ellipse(19.0, 17.5, 8.2, 7.2, ibu[2])
    # Outer metallic rim bevel (sunlit upper-left arc, weathered rust lower-right)
    for y in range(10, 26):
        for x in range(10, 29):
            dx = (x - 19.0) / 8.1
            dy = (y - 17.5) / 7.1
            d2 = dx * dx + dy * dy
            if 0.72 <= d2 <= 1.0:
                if dx + dy < -0.25:
                    c.px(x, y, ibu[5])
                elif dx + dy > 0.35:
                    c.px(x, y, cha[2] if (x + y) % 3 == 0 else kur[2])
            elif d2 < 0.72:
                # Authentic raised waffle / diamond-tread cast-iron pattern
                if (x + y) % 2 == 0:
                    c.px(x, y, ibu[4] if dx + dy < -0.15 else ibu[3])
                else:
                    c.px(x, y, kur[2] if (x * 3 + y) % 5 != 0 else cha[2])

    # Concentric cast ring, central municipal utility emblem & pry-bar notch slots
    c.ring(19.0, 17.5, 4.4, 3.9, 3.3, 2.9, kur[1])
    c.rect(18, 16, 20, 19, stl[3])
    c.frame(18, 16, 20, 19, cha[3])
    c.px(19, 17, ibu[5])
    # Two dark pry-bar lifting slots near opposite edges of cover
    c.px(13, 17, kur[0])
    c.px(25, 18, kur[0])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-sew-valve", 3, 3, "Class A", make_sew_valve),
    ("cp-w03-sew-pump", 3, 2, "Class A", make_sew_pump),
    ("cp-w03-sew-walk", 3, 2, "Class A", make_sew_walk),
    ("cp-w03-sew-slime", 3, 2, "Class C (decal)", make_sew_slime),
    ("cp-w03-sew-box", 2, 2, "Class A", make_sew_box),
    ("cp-w03-sew-lad", 1, 3, "Class A", make_sew_lad),
    ("cp-w03-sew-filt", 3, 3, "Class A", make_sew_filt),
    ("cp-w03-sew-gril", 3, 2, "Class A", make_sew_gril),
    ("cp-w03-sew-camp", 2, 2, "Class A", make_sew_camp),
    ("cp-w03-sew-man", 2, 2, "Class C (decal)", make_sew_man),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp03_slum_transit_vehicles - Batch cp03_b06 Underground Sewers & Treatment (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
