#!/usr/bin/env python3
"""1-Pass pixel-art generator for WL05 batch wl05_b03.

World: wasteland_ruins / Pack: wl05_convoy_oasis_radio_arena / Batch: wl05_b03
Title: 황무지 해적 라디오 송신탑·방송부스·레이더·지도탁자 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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
# 1. wl-w05-rad-twr (3x5 = 48x80, Class C)
# Tall welded-rebar wasteland pirate radio broadcast tower bristling with
# dishes and glowing red beacon.
# ---------------------------------------------------------------------------
def make_rad_twr() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    con = R["concrete"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(24.0, 75.5, 19.0, 2.8, R["ink"][1])

    # Concrete anchor blocks & transmitter feed cabinet at base (y=66..76)
    for fx in (8, 34):
        c.rect(fx, 72, fx + 5, 76, con[3])
        c.hline(fx, fx + 5, 72, con[5])
    c.rect(18, 67, 29, 75, stl[2])
    c.hline(18, 29, 67, ibu[5])  # 3/4 top lid of RF junction cabinet
    c.rect(21, 70, 26, 73, cha[5])  # high-voltage warning plaque

    # Tension guy-wires stabilizing tower left & right
    c.line(20, 28, 5, 72, stl[2])
    c.line(27, 28, 42, 72, stl[2])
    c.rect(4, 72, 6, 75, cha[4])
    c.rect(41, 72, 43, 75, cha[4])

    # --- Tapered Welded-Rebar Radio Lattice Mast (y=9..73) ---
    tiers = [11, 19, 28, 37, 46, 55, 64, 73]
    for i in range(len(tiers) - 1):
        ya, yb = tiers[i], tiers[i + 1]
        xla = int(round(22 - (ya - 11) * 0.19))
        xra = int(round(25 + (ya - 11) * 0.19))
        xlb = int(round(22 - (yb - 11) * 0.19))
        xrb = int(round(25 + (yb - 11) * 0.19))
        # Red-and-white aviation paint bands alternating with rusted rebar!
        band_col = red[3] if (i % 2 == 0) else wht[4]
        c.line(xla, ya, xrb, yb, cha[3])
        c.line(xra, ya, xlb, yb, stl[3])
        c.hline(xla, xra, ya, ibu[5])
        for yy in range(ya, yb):
            t = (yy - ya) / max(1, yb - ya)
            lx = int(round(xla + (xlb - xla) * t))
            rx = int(round(xra + (xrb - xra) * t))
            c.px(lx, yy, band_col if yy % 5 != 0 else cha[4])
            c.px(lx + 1, yy, stl[2])
            c.px(rx, yy, band_col if yy % 4 != 0 else cha[3])

    # Mid-tower catwalk service platform (x=14..33, y=35..38)
    c.rect(14, 35, 33, 37, stl[3])
    c.hline(14, 33, 35, ibu[6])

    # --- Bristling Pirate Broadcast Yagi Crossbars & Microwave Relay Dishes ---
    # Upper Yagi dipole antenna array (y=14..18, x=9..38)
    c.hline(9, 38, 16, ibu[6])
    for dx in (11, 15, 19, 28, 32, 36):
        c.vline(dx, 13, 19, ibu[5])
    # Left circular microwave drum dish (cx=14, cy=27)
    c.ellipse(14.0, 27.0, 4.5, 5.2, wht[4])
    c.ellipse(13.5, 27.0, 3.0, 3.8, wht[5])
    c.px(12, 27, cha[5])  # rust center feed cap
    # Right lower parabolic relay dish (cx=33, cy=45)
    c.ellipse(33.5, 45.0, 4.2, 5.0, stl[4])
    c.ellipse(34.0, 45.0, 2.8, 3.5, ibu[6])
    c.line(34, 45, 37, 43, cha[5])
    # Pirate skull pennant fluttering below upper catwalk (x=28..36, y=36..40)
    c.poly([(28, 36), (36, 38), (28, 40)], kur[1])
    c.px(30, 38, wht[6])

    # Top beacon spike housing (x=22..25, y=2..10)
    c.vline(23, 2, 10, ibu[6])
    c.vline(24, 4, 10, stl[3])
    c.rect(22, 4, 25, 7, red[2])

    c.outline_silhouette(ink)

    # Bright glowing red pirate-broadcast beacon at tower apex AFTER outline_silhouette!
    c.rect(22, 3, 25, 6, red[4])
    c.rect(23, 4, 24, 5, red[5])
    c.px(23, 4, aka[7])
    c.px(21, 4, red[3])
    c.px(26, 4, red[3])
    c.px(23, 2, red[4])
    # Status LED on base RF cabinet
    c.px(20, 69, R["green"][5])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w05-rad-dsk (4x2 = 64x32, Class B)
# Cluttered scrap-wood wasteland radio broadcast desk packed with glowing
# vacuum tubes, dials, and mic.
# ---------------------------------------------------------------------------
def make_rad_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    grn = R["green"]
    yel = R["yellow"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(32.0, 28.5, 28.0, 2.4, R["ink"][1])

    # Snaking audio & power cables under desk
    c.line(18, 23, 25, 28, kur[1])
    c.line(26, 28, 34, 24, red[2])
    c.line(33, 23, 40, 28, cha[3])

    # --- Scrap-Wood & Cinder-Block Pirate DJ Desk (x=4..59, y=11..28) ---
    # Left & Right stacked concrete cinder-block & crate pedestals (y=19..28)
    for px0 in (5, 46):
        c.rect(px0, 19, px0 + 11, 28, R["concrete"][2])
        c.vline(px0, 19, 28, R["concrete"][4])
        c.rect(px0 + 2, 21, px0 + 4, 26, kur[0])  # cinder block hollow cells
        c.rect(px0 + 7, 21, px0 + 9, 26, kur[0])
    # 3/4 Patched Scrap-Plank Tabletop (x=3..60, y=11..19)
    c.rect(3, 11, 60, 19, wod[3])
    c.hline(3, 60, 11, ced[4])
    c.hline(3, 60, 14, dwd[2])  # plank seam
    c.hline(3, 60, 15, ced[3])
    c.hline(3, 60, 19, dwd[1])  # front edge thickness

    # --- Left: Open-Chassis Vintage Vacuum-Tube Transmitter Amp (x=8..26, y=5..16) ---
    c.rect(8, 7, 26, 16, stl[2])
    c.rect(9, 7, 25, 10, stl[4])  # 3/4 top chassis deck holding glass tubes!
    # 4 Tall glass vacuum tube envelopes protruding from top chassis (x=11, 15, 19, 23)
    for tx in (11, 15, 19, 23):
        c.rect(tx, 4, tx + 2, 8, kur[2])
        c.px(tx, 4, ibu[6])
    # Front control face of tube amp: tuning dial + twin VU meters + knobs (y=11..15)
    c.rect(9, 11, 25, 15, kur[1])
    c.rect(10, 12, 16, 14, grn[1])  # green tuning scale
    c.rect(18, 12, 20, 13, yel[4])  # VU meter 1
    c.rect(22, 12, 24, 13, yel[4])  # VU meter 2
    for kx in (11, 14, 19, 23):
        c.px(kx, 15, ibu[6])

    # --- Center: Articulated Scissor-Arm Broadcast Microphone & "ON AIR" Box (x=27..37) ---
    c.line(29, 12, 27, 6, ibu[5])
    c.line(27, 6, 33, 5, ibu[6])
    # Suspended studio condenser mic on shockmount (x=32..35, y=6..10)
    c.rect(32, 6, 34, 9, stl[4])
    c.px(32, 6, ibu[7])
    # Small boxy red 'ON AIR' lamp sign sitting on center of desk (x=28..35, y=13..17)
    c.rect(28, 13, 35, 17, red[2])
    c.hline(28, 35, 13, ibu[5])

    # --- Right: Salvaged Vinyl DJ Turntable & Headphones (x=38..58, y=9..18) ---
    c.rect(38, 10, 51, 17, stl[3])
    c.hline(38, 51, 10, ibu[6])
    # Spinning dark vinyl LP record on platter + red center label + chrome tonearm
    c.ellipse(43.5, 13.5, 4.5, 2.5, kur[0])
    c.ellipse(43.5, 13.5, 3.2, 1.7, kur[2])
    c.ellipse(43.5, 13.5, 1.4, 0.9, red[4])
    c.line(49, 11, 46, 14, ibu[7])  # tonearm
    # Coiled DJ headphones & vinyl sleeve on far right (x=52..58, y=11..18)
    c.hline(53, 57, 13, kur[1])
    c.rect(52, 14, 53, 16, cha[5])
    c.rect(57, 14, 58, 16, cha[4])

    c.outline_silhouette(ink)

    # Emissive glowing vacuum-tube filaments, green dial & bright red ON-AIR sign AFTER outline!
    for tx in (11, 15, 19, 23):
        c.px(tx + 1, 5, aka[7])
        c.px(tx + 1, 6, red[4])
        c.px(tx, 6, cha[6])
    c.hline(11, 15, 13, grn[5])
    c.px(13, 12, red[4])
    c.hline(29, 34, 15, red[5])
    c.px(30, 15, wht[6])
    c.px(33, 15, aka[7])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w05-rad-dsh (3x3 = 48x48, Class B)
# Salvaged battered white-and-rust parabolic satellite dish bolted onto a
# reinforced concrete mount.
# ---------------------------------------------------------------------------
def make_rad_dsh() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    grn = R["green"]

    # Ground contact shadow
    c.ellipse(24.0, 43.5, 16.5, 2.8, R["ink"][1])

    # --- Reinforced Concrete Pedestal Block & Bolted Steel Turret Yoke (y=26..44) ---
    c.poly([(15, 34), (33, 34), (35, 37), (13, 37)], con[4])  # 3/4 top concrete bevel
    c.hline(15, 33, 34, con[5])
    c.rect(13, 37, 35, 43, con[2])
    c.vline(13, 37, 43, con[4])
    # Exposed rusted rebar & crack on concrete base
    c.line(27, 38, 30, 42, kur[2])
    c.hline(16, 19, 40, cha[4])
    # Heavy steel elevation turret & actuator jack (x=19..29, y=26..35)
    c.rect(20, 27, 28, 35, stl[2])
    c.vline(20, 27, 35, ibu[5])
    c.rect(22, 30, 26, 33, cha[3])

    # --- Large Tilted Battered White-and-Rust Solid Parabolic Dish (cx=24.5, cy=16.5) ---
    cx, cy = 24.5, 16.5
    rx, ry = 17.5, 13.0
    for y in range(3, 31):
        for x in range(6, 43):
            u = (x - cx) * 0.95 + (y - cy) * 0.24
            v = -(x - cx) * 0.22 + (y - cy) * 0.96
            d2 = (u / rx) ** 2 + (v / ry) ** 2
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                is_rust = ((x * 5 + y * 7) % 19 < 3) or (x > 31 and 14 <= y <= 20)
                if dist >= 0.90:
                    # Rolled steel dish lip
                    c.px(x, y, cha[4] if is_rust else (wht[6] if u + v < 0 else cwh[2]))
                else:
                    # Concave white dish bowl shading (upper-left inner shadow -> lower-right bright sun bounce)
                    shade = (u / rx) * 0.5 + (v / ry) * 0.65
                    if is_rust:
                        col = cha[3] if shade < 0 else cha[5]
                    else:
                        if shade < -0.32:
                            col = cwh[1]
                        elif shade < -0.05:
                            col = cwh[3]
                        elif shade < 0.28:
                            col = wht[4]
                        else:
                            col = wht[6]
                    c.px(x, y, col)

    # Radial stamped petal seams & faded red agency stencil inside dish
    hx, hy = 23, 16
    for sx, sy in ((9, 12), (17, 5), (30, 5), (39, 13), (36, 25), (22, 28), (11, 22)):
        c.line(hx, hy, sx, sy, cwh[2])
    # Faded red stripe mark on upper-right dish petal
    c.line(28, 9, 34, 11, red[3])
    c.line(28, 10, 34, 12, red[4])

    # Central hub collar & 3-strut LNB feedhorn projecting forward-up-left to (15, 9)
    c.ellipse(23.5, 16.0, 2.8, 2.0, stl[3])
    fx, fy = 15, 9
    c.line(10, 17, fx, fy, ibu[5])
    c.line(23, 5, fx, fy, ibu[6])
    c.line(31, 23, fx, fy, cha[4])
    c.rect(fx - 2, fy - 2, fx + 1, fy + 1, stl[3])

    c.outline_silhouette(ink)

    # Emissive LNB signal lock LED & turret power LED after outline_silhouette
    c.px(fx - 1, fy - 1, grn[5])
    c.px(fx, fy - 2, red[4])
    c.px(21, 31, grn[4])
    return c


# ---------------------------------------------------------------------------
# 4. wl-w05-rad-gen (3x2 = 48x32, Class B)
# Weathered olive-and-rust portable diesel generator chugging power cables to
# a radio shack.
# ---------------------------------------------------------------------------
def make_rad_gen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mid = R["midori"]
    red = R["red"]
    yel = R["yellow"]
    stn = R["stone"]
    grn = R["green"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.0, 28.0, 18.5, 2.5, R["ink"][1])

    # Heavy power cables snaking out right side toward radio shack (x=37..46, y=22..28)
    c.line(37, 22, 45, 25, kur[1])
    c.line(37, 23, 46, 27, cha[6])  # yellow power cord

    # --- Generator Roll-Cage Skid Frame & Transport Wheels (x=6..39, y=7..28) ---
    # Two small solid-rubber transport wheels on left axle + rubber foot pads on right
    c.ellipse(11, 25, 3.2, 3.2, kur[1])
    c.px(11, 25, ibu[5])
    c.rect(33, 25, 36, 27, kur[1])

    # Internal Engine Block & Alternator Drum (x=9..25, y=13..25)
    c.rect(9, 14, 25, 24, stl[2])
    # Cooling fins & recoil pull-cord housing on left engine side
    for fy in range(15, 22, 2):
        c.hline(10, 16, fy, ibu[5])
    c.ellipse(14.0, 21.0, 3.2, 3.2, cha[4])  # rusted recoil starter cover
    c.px(14, 21, ibu[6])

    # --- 3/4 Top Olive-Drab & Rust Diesel Fuel Tank (x=9..36, y=8..14) ---
    c.rect(9, 8, 36, 13, mid[3])
    c.hline(9, 36, 8, mid[5])  # sunlit 3/4 top plane
    c.hline(9, 36, 9, mid[4])
    c.rect(19, 9, 26, 13, cha[3])  # rust patch on tank
    c.rect(13, 6, 16, 8, red[3])   # red fuel filler cap
    c.hline(13, 16, 6, red[5])

    # Vertical diesel exhaust muffler stack & 2 crisp smoke puffs on top-left (x=7..10, y=1..14)
    c.rect(7, 6, 9, 15, cha[3])
    c.vline(7, 6, 15, cha[5])
    c.ellipse(6.0, 3.0, 2.0, 1.5, stn[4])
    c.ellipse(9.5, 1.8, 1.6, 1.2, stn[5])

    # Right Control Breaker & Outlet Panel (x=25..37, y=14..24)
    c.rect(25, 14, 37, 24, kur[1])
    c.rect(26, 15, 29, 18, wht[5])  # analog voltage dial
    c.px(27, 16, red[3])
    c.rect(31, 19, 35, 22, yel[4])  # covered 240V twist-lock outlets

    # Tubular Rusted Orange-Steel Roll-Cage Framing Front & Top
    c.frame(6, 7, 38, 25, cha[5])
    c.hline(6, 38, 7, cha[6])
    c.vline(24, 8, 25, cha[4])

    c.outline_silhouette(ink)

    # Glowing green AC output LED & red breaker switch after outline_silhouette
    c.px(32, 16, grn[5])
    c.px(34, 16, red[4])
    return c


# ---------------------------------------------------------------------------
# 5. wl-w05-rad-map (3x2 = 48x32, Class B)
# Battered metal folding table spread with a tattered wasteland highway map
# marked with red pushpins.
# ---------------------------------------------------------------------------
def make_rad_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    blu = R["blue"]
    mid = R["midori"]

    # Ground contact shadow
    c.ellipse(24.0, 28.5, 20.0, 2.2, R["ink"][1])

    # Splayed tubular steel folding table legs & cross-brace struts (y=18..28)
    for lx_t, lx_b in ((8, 6), (13, 12), (34, 35), (39, 41)):
        c.line(lx_t, 19, lx_b, 28, stl[3] if lx_t in (8, 39) else stl[1])
    c.line(10, 19, 16, 24, cha[3])
    c.line(37, 19, 31, 24, cha[3])

    # --- Battered Olive-Slate Metal Folding Tabletop in 3/4 View (x=4..43, y=7..19) ---
    c.poly([(7, 7), (41, 7), (44, 17), (4, 17)], mid[2])
    c.hline(7, 41, 7, ibu[5])
    c.rect(4, 17, 44, 19, stl[2])  # front steel apron rim
    c.hline(4, 44, 17, ibu[5])
    # Rust scuff on left corner of metal table
    c.rect(6, 12, 10, 15, cha[3])

    # --- Tattered Unfolded Wasteland Highway Map Spread Across Tabletop (x=10..37, y=8..16) ---
    c.poly([(12, 8), (35, 8), (37, 15), (27, 16), (25, 15), (10, 16)], yel[4])
    c.hline(13, 34, 9, yel[5])
    # Fold creases, blue dry-riverbed line & dark interstate highway grid on map
    c.vline(20, 8, 15, yel[3])
    c.vline(28, 8, 15, yel[3])
    c.line(13, 14, 33, 10, kur[2])   # main wasteland highway route
    c.line(17, 9, 25, 15, blu[3])    # oasis river line
    # Circled red raider danger zone on map
    c.ellipse_ring(29.0, 12.0, 3.0, 1.8, red[3], steps=16)

    # Field binoculars / brass compass on left & glowing camp lantern on right corner (x=38..42, y=5..13)
    c.rect(6, 9, 9, 11, kur[2])
    c.px(7, 9, ibu[6])
    # Small brass/steel hurricane lantern on back-right corner
    c.rect(38, 6, 41, 12, cha[4])
    c.hline(38, 41, 6, cha[6])

    c.outline_silhouette(ink)

    # Crisp tactical red & amber pushpins on map + warm lantern glow AFTER outline_silhouette!
    for px_m, py_m in ((15, 13), (22, 11), (29, 12), (32, 10)):
        c.px(px_m, py_m, red[4])
        c.px(px_m, py_m - 1, red[5])
    c.px(19, 10, aka[7])
    c.rect(39, 8, 40, 10, aka[7])
    return c


# ---------------------------------------------------------------------------
# 6. wl-w05-rad-bat (2x2 = 32x32, Class B)
# Wooden crate rack wiring six salvaged car batteries together with heavy
# red-and-black jumper cables.
# ---------------------------------------------------------------------------
def make_rad_bat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 13.0, 2.2, R["ink"][1])

    # --- Stepped Two-Tier Nailed Scrap-Wood Battery Crate Rack (x=3..28, y=8..28) ---
    c.rect(4, 10, 27, 27, wod[2])
    c.vline(4, 10, 27, ced[4])
    c.vline(27, 10, 27, dwd[2])

    # --- Upper-Back Row: 3 Salvaged Car Batteries (y=6..14, x=6..11, 13..18, 20..25) ---
    upper_specs = [(6, blu[2], blu[4]), (13, kur[2], stl[4]), (20, mid[2], mid[4])]
    for bx, body_col, top_col in upper_specs:
        c.rect(bx, 7, bx + 5, 14, body_col)
        c.rect(bx, 6, bx + 5, 8, top_col)  # 3/4 battery top plane
        c.px(bx + 1, 6, red[4])            # + terminal
        c.px(bx + 4, 6, ibu[6])            # - terminal
        c.px(bx + 2, 7, yel[4])            # acid cell cap

    # Middle wooden shelf lip separating upper and lower tiers (y=14..15)
    c.hline(4, 27, 14, ced[4])
    c.hline(4, 27, 15, dwd[1])

    # --- Lower-Front Row: 3 Salvaged Car Batteries (y=16..25, x=6..11, 13..18, 20..25) ---
    lower_specs = [(6, kur[1], stl[3]), (13, red[2], red[4]), (20, blu[2], blu[4])]
    for bx, body_col, top_col in lower_specs:
        c.rect(bx, 17, bx + 5, 25, body_col)
        c.rect(bx, 16, bx + 5, 18, top_col)
        c.px(bx + 1, 16, red[4])
        c.px(bx + 4, 16, ibu[6])
        c.hline(bx + 1, bx + 4, 21, yel[4])

    # Front bottom wooden retaining slat across crate base (y=25..27)
    c.rect(4, 25, 27, 27, wod[3])
    c.hline(4, 27, 25, ced[4])

    # --- Heavy Series-Wired Red & Dark Jumper Cables Linking All 6 Batteries ---
    c.line(10, 6, 14, 6, red[4])
    c.line(17, 6, 21, 6, kur[1])
    c.line(24, 6, 24, 16, red[4])
    c.line(10, 16, 14, 16, kur[1])
    c.line(17, 16, 21, 16, red[4])
    # Main output leads looping out front-left
    c.line(7, 16, 3, 22, red[4])
    c.line(7, 7, 3, 19, kur[1])

    c.outline_silhouette(ink)

    # Tiny glowing green charge-indicator LED on clip-on meter (top-left) AFTER outline
    c.px(8, 10, grn[5])
    return c


# ---------------------------------------------------------------------------
# 7. wl-w05-rad-spk (2x4 = 32x64, Class C)
# Leaning timber pole rigged with three weathered metal horn loudspeakers and
# tangled wire.
# ---------------------------------------------------------------------------
def make_rad_spk() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stn = R["stone"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(16.0, 59.5, 11.5, 2.5, R["ink"][1])

    # Base rocks & rusted steel anchor collar (y=53..60)
    c.rect(9, 55, 13, 59, stn[3])
    c.hline(9, 13, 55, stn[5])
    c.rect(18, 56, 22, 59, stn[2])

    # --- Slight-Leaning Weathered Creosote Timber Pole (y=6..59) ---
    for y in range(6, 60):
        px_c = 15 + (y - 30) // 18  # subtle wasteland lean!
        c.px(px_c - 1, y, ced[3])
        c.px(px_c, y, wod[3])
        c.px(px_c + 1, y, wod[2])
        c.px(px_c + 2, y, dwd[2])
        if y in (16, 26, 40, 53):
            c.hline(px_c - 1, px_c + 2, y, cha[4])  # steel strapping bands
    # 3/4 Top cut end of timber pole
    c.ellipse(14.5, 6.0, 2.2, 1.1, ced[4])

    # Rusted audio junction box mid-pole + looping tangled speaker wires (y=24..48)
    c.rect(13, 38, 18, 44, cha[3])
    c.hline(13, 18, 38, cha[5])
    c.line(12, 14, 10, 26, kur[1])
    c.line(10, 26, 13, 39, kur[2])
    c.line(19, 20, 21, 31, kur[1])
    c.line(21, 31, 18, 40, red[2])

    # --- 3 Weathered Flared Metal Horn Loudspeakers Bolted at Staggered Angles ---
    # Horn 1 (Top-Left, pointing upper-left-front: x=4..14, y=7..16)
    c.poly([(14, 10), (14, 13), (6, 16), (5, 7)], stl[3])
    c.line(13, 10, 6, 8, ibu[6])
    c.ellipse(5.5, 11.5, 2.0, 4.2, kur[1])   # open horn bell mouth
    c.ellipse(6.0, 11.5, 1.0, 1.8, ibu[5])   # inner driver dome

    # Horn 2 (Upper-Right, pointing right-front: x=17..27, y=12..21)
    c.poly([(17, 15), (17, 18), (25, 21), (26, 12)], cha[4])
    c.line(18, 15, 25, 13, cha[6])
    c.ellipse(25.5, 16.5, 2.0, 4.2, kur[1])
    c.ellipse(25.0, 16.5, 1.0, 1.8, ibu[5])

    # Horn 3 (Lower-Left, pointing down-left toward street: x=5..14, y=19..28)
    c.poly([(14, 21), (14, 24), (7, 28), (5, 20)], stl[4])
    c.line(13, 21, 6, 20, ibu[7])
    c.ellipse(6.0, 24.0, 2.0, 3.8, kur[1])
    c.px(6, 24, red[3])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. wl-w05-rad-rec (2x3 = 32x48, Class B)
# Salvaged steel shelf stuffed with dusty vinyl records, cassette tapes, and
# a working boombox.
# ---------------------------------------------------------------------------
def make_rad_rec() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    tel = R["teal"]
    grn = R["green"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow
    c.ellipse(16.0, 44.0, 12.5, 2.2, R["ink"][1])

    # --- Bolted 3-Tier Salvaged Steel Shelving Rack (x=4..27, y=11..44) ---
    c.rect(5, 12, 26, 43, kur[1])  # dark shelf interior cavities
    # 3/4 Top Steel Deck Plane (x=4..27, y=11..14)
    c.poly([(6, 11), (26, 11), (27, 14), (4, 14)], stl[4])
    c.hline(6, 26, 11, ibu[6])

    # --- Top Deck Prop: Working Retro Dual-Cassette Boombox + Whip Antenna (x=7..24, y=2..13) ---
    c.line(21, 5, 25, 1, ibu[6])  # telescoping whip antenna
    c.hline(11, 20, 4, stl[4])    # folding carry handle
    c.rect(7, 6, 24, 13, stl[3])
    c.hline(7, 24, 6, ibu[6])
    # Twin round black speaker grilles left & right + center cassette window
    c.ellipse(10.0, 9.5, 2.3, 2.3, kur[0])
    c.px(10, 9, ibu[5])
    c.ellipse(21.0, 9.5, 2.3, 2.3, kur[0])
    c.px(21, 9, ibu[5])
    c.rect(14, 8, 17, 11, kur[2])
    c.hline(14, 17, 7, cha[6])  # tuner scale

    # --- Middle Shelf (y=16..27): Tightly Packed Vertical Vinyl Record Sleeves ---
    sleeve_cols = [
        red[3], yel[4], blu[3], cha[5], tel[3], yel[5],
        red[4], ibu[5], blu[4], cha[4], grn[3], yel[3], red[2],
    ]
    for idx, sx in enumerate(range(7, 20)):
        top_y = 17 + (idx % 2)
        c.vline(sx, top_y, 26, sleeve_cols[idx % len(sleeve_cols)])
    # One black vinyl LP disc tilted out on right side of middle shelf (x=20..25, y=18..26)
    c.ellipse(22.5, 22.0, 2.5, 4.0, kur[0])
    c.px(22, 22, red[4])
    c.hline(5, 26, 27, ibu[5])  # middle shelf steel lip
    c.hline(5, 26, 28, cha[3])

    # --- Bottom Shelf (y=30..41): Stacked Cassette Tape Cases & Wooden Tape Box ---
    for cx_s, col_a, col_b in ((7, blu[4], yel[4]), (12, red[3], ibu[6])):
        for ty in range(32, 41, 2):
            c.hline(cx_s, cx_s + 3, ty, col_a if ty % 4 == 0 else col_b)
    # Wooden milk-crate of spare magnetic tape reels on bottom-right (x=17..25, y=33..41)
    c.rect(17, 34, 25, 41, wod[3])
    c.hline(17, 25, 34, ced[4])
    c.ellipse(21.0, 33.5, 2.8, 1.4, ibu[5])

    # Foreground angle-iron vertical corner posts & bottom lip
    c.vline(4, 14, 44, ibu[5])
    c.vline(5, 14, 44, stl[3])
    c.vline(26, 14, 44, cha[4])
    c.vline(27, 14, 44, stl[2])
    c.hline(5, 26, 42, ibu[5])

    c.outline_silhouette(ink)

    # Boombox glowing green/red LED VU bar after outline_silhouette
    c.px(14, 12, grn[5])
    c.px(15, 12, grn[5])
    c.px(17, 12, red[4])
    return c


# ---------------------------------------------------------------------------
# 9. wl-w05-rad-mon (2x2 = 32x32, Class B, hang=True)
# Wall-mounted boxy retro-industrial CRT radar monitor glowing crisp green
# sweep lines. (hang=True: wall brackets, NO floor shadow!)
# ---------------------------------------------------------------------------
def make_rad_mon() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mid = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]

    # Bolted steel wall-mounting flange ears left & right (NO ground floor shadow — hang=True!)
    for bx in (3, 27):
        c.rect(bx, 9, bx + 1, 22, stl[3])
        c.px(bx, 10, ibu[6])  # top wall bolt
        c.px(bx, 21, ibu[5])  # bottom wall bolt

    # --- Boxy 3/4 Retro-Industrial CRT Radar Housing (x=5..26, y=4..27) ---
    # 3/4 Top metal casing hood plane with cooling vent slots (y=4..7)
    c.poly([(7, 4), (25, 4), (26, 7), (5, 7)], mid[3])
    c.hline(7, 25, 4, mid[5])
    for vx in range(10, 23, 3):
        c.hline(vx, vx + 1, 5, kur[1])

    # Front steel bezel & right instrument control strip (x=5..26, y=8..26)
    c.rect(5, 8, 26, 26, stl[2])
    c.hline(5, 26, 8, ibu[6])
    c.vline(5, 8, 26, ibu[5])
    c.rect(22, 10, 25, 24, kur[2])  # right control dial column
    c.px(23, 12, ibu[6])            # rotary gain knob 1
    c.px(23, 16, ibu[5])            # rotary range knob 2
    c.rect(22, 24, 25, 26, cha[4])  # rust corner plate
    # Hanging short armored conduit stub under wall monitor (x=13..18, y=27..28)
    c.rect(13, 27, 17, 28, cha[3])

    # Recessed Deep Dark-Green Phosphor CRT Screen Well (x=7..20, y=10..23)
    c.rect(7, 10, 20, 23, kur[0])
    c.ellipse(13.5, 16.5, 6.2, 6.2, fol[0])
    c.ellipse(13.5, 16.5, 5.2, 5.2, fol[1])

    c.outline_silhouette(ink)

    # Crisp glowing green CRT radar polar ring, crosshairs, sweep beam & blips AFTER outline!
    c.ellipse_ring(13.5, 16.5, 4.8, 4.8, fol[3], steps=28)
    c.hline(9, 18, 16, fol[2])
    c.vline(13, 12, 21, fol[2])
    # Active phosphor radar sweep ray & trailing afterglow wedge (pointing upper-right)
    c.line(13, 16, 17, 14, fol[4])
    c.line(13, 16, 17, 13, grn[5])
    c.px(13, 16, fol[6])  # bright center radar origin
    # Glowing target blips + power LED
    c.px(16, 13, fol[6])
    c.px(11, 14, grn[5])
    c.px(23, 21, red[4])
    return c


# ---------------------------------------------------------------------------
# 10. wl-w05-rad-wir (3x2 = 48x32, Class B, decal=True)
# Flat snaking bundle of taped black-and-yellow power cords running across
# dusty concrete floor.
# ---------------------------------------------------------------------------
def make_rad_wir() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — flat ground decal (NO outline_silhouette box!)
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    cwh = R["coolwhite"]

    # Snaking S-curve bundle of 3 intertwined heavy insulated cables across x=2..45
    for x in range(2, 46):
        t = (x - 2) / 43.0
        cy = 16.0 + 5.2 * math.sin(t * 2.0 * math.pi)

        # Cable 1: Thick dark rubber coax trunk (2px thick)
        y1 = int(round(cy - 1.5))
        c.px(x, y1, kur[2])
        c.px(x, y1 + 1, kur[0])

        # Cable 2: Yellow-amber high-voltage generator cord (weaving over/under)
        y2 = int(round(cy + 1.2 * math.cos(t * 3.0 * math.pi)))
        c.px(x, y2, aka[7] if x % 3 != 0 else cha[6])
        c.px(x, y2 + 1, cha[4])

        # Cable 3: Secondary red signal wire branching out on right end
        y3 = int(round(cy + 2.5 + (2.5 * max(0.0, t - 0.65) * 3.0)))
        c.px(x, y3, red[3] if x % 2 == 0 else red[2])

    # Silver & tan duct-tape binding wraps holding cable bundle flat to floor at intervals!
    for tx in (9, 19, 30, 39):
        ty_c = int(round(16.0 + 5.2 * math.sin(((tx - 2) / 43.0) * 2.0 * math.pi)))
        c.rect(tx, ty_c - 3, tx + 2, ty_c + 3, cwh[4] if tx % 2 == 1 else yel[3])
        c.vline(tx, ty_c - 3, ty_c + 3, cwh[5] if tx % 2 == 1 else yel[4])

    # Flat metal 4-socket floor junction box inline at x=22..28
    jy = int(round(16.0 + 5.2 * math.sin(((25 - 2) / 43.0) * 2.0 * math.pi)))
    c.rect(22, jy - 3, 28, jy + 2, stl[2])
    c.hline(22, 28, jy - 3, ibu[5])
    c.px(24, jy - 1, kur[0])
    c.px(26, jy - 1, kur[0])
    c.px(23, jy, red[4])  # tiny neon power indicator on floor strip

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w05-rad-twr", 3, 5, "Class C", make_rad_twr),
    ("wl-w05-rad-dsk", 4, 2, "Class B", make_rad_dsk),
    ("wl-w05-rad-dsh", 3, 3, "Class B", make_rad_dsh),
    ("wl-w05-rad-gen", 3, 2, "Class B", make_rad_gen),
    ("wl-w05-rad-map", 3, 2, "Class B", make_rad_map),
    ("wl-w05-rad-bat", 2, 2, "Class B", make_rad_bat),
    ("wl-w05-rad-spk", 2, 4, "Class C", make_rad_spk),
    ("wl-w05-rad-rec", 2, 3, "Class B", make_rad_rec),
    ("wl-w05-rad-mon", 2, 2, "Class B (hang)", make_rad_mon),
    ("wl-w05-rad-wir", 3, 2, "Class B (decal)", make_rad_wir),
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
    cell_w, cell_h = 360, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WL05 Wasteland Ruins - Batch wl05_b03 Pirate Radio Tower, Tube DJ Desk, Satellite & CRT Radar (4x QA | wasteland-ruins.json)",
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
            outline=(65, 72, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 52, 255))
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
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 52, 255), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w05-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wl05_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
