#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b07.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b07
Title: 폐공장·보일러실·지하 주차장 기물 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult industrial basement & underground parking RPG top-down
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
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
# 1. oz-w02-fac-boil — 64x48px (4x3, Class A)
# 녹슨 거대 지하 보일러 탱크·배관 — Imposing rusted steel basement boiler tank
# laced with valves and hissing steam pipes.
# ---------------------------------------------------------------------------
def make_fac_boil() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    mos = R["moss"]

    # --- Grounded Basement Shadow & Rusty Condensate Puddle (y=39..46) ---
    c.ellipse(29.0, 42.5, 25.5, 3.8, ink[0])
    c.ellipse(29.0, 42.5, 21.0, 2.5, kur[0])
    c.ellipse(54.5, 43.0, 7.2, 2.6, ink[0])
    # Rust-water condensate puddle near right drain cock
    c.ellipse(50.5, 44.0, 5.5, 1.8, cha[1])
    c.hline(48, 52, 44, gls[2])
    c.px(50, 44, gls[5])

    # --- Two Heavy Concrete & Steel Saddle Cradle Pedestals ---
    for sx in (13, 37):
        # Concrete footing pad
        c.rect(sx - 1, 40, sx + 8, 44, ink[0])
        c.rect(sx, 40, sx + 7, 41, con[4])
        c.rect(sx, 42, sx + 7, 43, con[2])
        c.px(sx + 1, 42, mos[2])
        c.px(sx + 6, 43, mos[1])
        # Steel I-beam saddle neck
        c.rect(sx + 1, 35, sx + 6, 40, ink[0])
        c.rect(sx + 2, 36, sx + 5, 39, stl[2])
        c.vline(sx + 2, 36, 39, stl[4])
        c.px(sx + 1, 40, stl[4])  # anchor bolt left
        c.px(sx + 6, 40, stl[3])  # anchor bolt right

    # --- Overhead Main Steam Header Pipe & Lagging (y=3..7, x=7..59) ---
    c.rect(7, 3, 59, 7, ink[0])
    c.hline(8, 58, 4, stl[5])
    c.hline(8, 58, 5, stl[3])
    c.hline(8, 58, 6, stl[1])
    # Wrapped dirty asbestos/canvas insulation bands along left half of pipe
    for ix in range(10, 32, 4):
        c.rect(ix, 4, ix + 2, 6, ibu[5])
        c.hline(ix, ix + 2, 6, ibu[3])
        c.px(ix + 2, 5, cha[3])
    # Flanged pipe joints
    for fx in (18, 35, 49):
        c.rect(fx, 2, fx + 1, 8, ink[0])
        c.vline(fx, 3, 7, stl[4])
        c.px(fx, 3, stl[6])

    # Vertical steam risers connecting boiler top to overhead header
    for rx in (15, 42):
        c.rect(rx, 6, rx + 3, 13, ink[0])
        c.vline(rx + 1, 6, 12, stl[4])
        c.vline(rx + 2, 6, 12, cha[4] if rx == 42 else stl[2])

    # --- Right Auxiliary Vertical Manifold & Expansion Tank (x=51..60, y=13..43) ---
    c.rect(52, 14, 59, 42, ink[0])
    c.ellipse(55.5, 14.5, 3.8, 2.0, ink[0])
    c.ellipse(55.5, 14.5, 2.8, 1.2, stl[5])
    for y in range(15, 42):
        c.px(53, y, stl[3])
        c.px(54, y, stl[5])
        c.px(55, y, ibu[4])
        c.px(56, y, stl[2])
        c.px(57, y, cha[3] if (y % 5 < 2) else stl[1])
        c.px(58, y, stl[1])
        if y in (22, 33):
            c.hline(53, 58, y, ink[0])
            c.hline(53, 58, y + 1, stl[4])
    # Copper/rusted feed pipe linking main boiler right cap to expansion column
    c.rect(48, 24, 53, 28, ink[0])
    c.hline(48, 52, 25, aka[5])
    c.hline(48, 52, 26, cha[4])
    c.hline(48, 52, 27, cha[2])
    # Drain cock dripping at bottom of expansion tank
    c.rect(50, 38, 52, 40, cha[5])
    c.px(50, 41, gls[5])

    # --- Main Imposing Horizontal Cylindrical Boiler Tank (x=5..50, y=11..37) ---
    # Left & right rounded end-caps + cylindrical body
    c.ellipse(9.5, 24.0, 4.8, 13.0, ink[0])
    c.ellipse(46.5, 24.0, 4.5, 13.0, ink[0])
    c.rect(9, 11, 47, 37, ink[0])

    # Shade cylinder rows (top-left lit 3/4 boiler shell with oxidized steel & flaking rust)
    for y in range(12, 37):
        t = (y - 12) / 24.0  # 0.0 top .. 1.0 bottom
        if t < 0.14:
            base = stl[4]
        elif t < 0.30:
            base = stl[5]  # broad 3/4 top plane highlight
        elif t < 0.48:
            base = ibu[4]
        elif t < 0.68:
            base = stl[3]
        elif t < 0.85:
            base = stl[2]
        else:
            base = stl[1]

        x_left = 6 if 16 <= y <= 32 else (7 if 14 <= y <= 34 else 9)
        x_right = 49 if 16 <= y <= 32 else (48 if 14 <= y <= 34 else 46)
        for x in range(x_left, x_right + 1):
            col = base
            # End-cap curvature shading
            if x >= 46:
                col = stl[2] if t < 0.5 else stl[1]
            elif x <= 8:
                col = stl[3] if t < 0.45 else stl[1]

            # Organic flaking rust patches & dark soot streaks
            noise = ((x * 13 + y * 29) ^ (x * 7)) % 23
            if (21 <= x <= 27 and 15 <= y <= 23) or (36 <= x <= 44 and 24 <= y <= 33):
                if noise < 8:
                    col = aka[4] if t < 0.45 else cha[3]
                elif noise < 14:
                    col = cha[5] if t < 0.35 else cha[2]
            elif noise == 0 and 14 <= y <= 34:
                col = cha[4] if t < 0.45 else cha[2]
            elif noise == 1 and y >= 27:
                col = kur[1]
            c.px(x, y, col)

    # Top boiler manhole turret dome (x=24..32, y=8..13)
    c.rect(24, 9, 32, 13, ink[0])
    c.ellipse(28.0, 9.0, 4.5, 2.0, ink[0])
    c.ellipse(28.0, 9.0, 3.5, 1.2, stl[5])
    for y in range(10, 13):
        c.hline(25, 31, y, stl[4] if y == 10 else stl[3])
        c.px(25, y, stl[5])
        c.px(31, y, cha[3])

    # Riveted vertical boiler plate bands (x=19, x=34)
    for bx in (19, 34):
        c.vline(bx, 12, 36, stl[1])
        c.vline(bx + 1, 12, 36, stl[4])
        for ry in range(14, 36, 3):
            c.px(bx, ry, ink[0])
            c.px(bx + 1, ry, stl[6])

    # Horizontal seam & rust drip streaks along belly
    c.hline(11, 45, 23, stl[2])
    for dx, dy0 in ((16, 24), (25, 23), (39, 24)):
        c.vline(dx, dy0, dy0 + 6, cha[3])
        c.px(dx, dy0 + 7, cha[2])

    # --- Heavy Cast-Iron Left End-Cap Furnace Hatch with Eerie Pilot Glow (cx=9, cy=25) ---
    c.ellipse(9.5, 25.0, 3.8, 7.2, ink[0])
    c.ellipse(9.5, 25.0, 2.8, 6.0, kur[2])
    c.ellipse(9.5, 25.0, 1.8, 4.5, kur[1])
    # Hinges, latch bar & eerie orange-amber furnace ember slit peeking through warped door!
    c.rect(11, 22, 13, 23, stl[3])
    c.rect(11, 27, 13, 28, stl[3])
    c.vline(9, 23, 27, aka[6])
    c.px(9, 25, cha[7])
    c.px(8, 25, aka[4])

    # --- Analog Pressure Gauges & Red Cast-Iron Valve Handwheels ---
    # Left pressure gauge (cx=22, cy=15)
    c.vline(22, 17, 19, cha[5])
    c.ellipse(22.0, 14.5, 2.8, 2.8, ink[0])
    c.ellipse(22.0, 14.5, 1.9, 1.9, wht[5])
    c.px(23, 14, red[3])  # red danger needle
    c.px(22, 15, ink[0])

    # Right pressure gauge (cx=39, cy=17)
    c.vline(39, 19, 21, cha[5])
    c.ellipse(39.0, 16.5, 2.8, 2.8, ink[0])
    c.ellipse(39.0, 16.5, 1.9, 1.9, wht[5])
    c.px(39, 16, red[3])
    c.px(40, 16, red[2])

    # Front copper T-pipe & prominent Red Valve Handwheel (cx=28, cy=24)
    c.rect(26, 21, 30, 31, ink[0])
    c.vline(28, 21, 30, cha[5])
    c.vline(27, 21, 30, aka[5])
    c.ellipse(28.0, 24.5, 3.8, 3.8, ink[0])
    c.ellipse_ring(28.0, 24.5, 3.2, 3.2, 1.5, 1.5, mpl[4])
    c.px(27, 22, mpl[5])
    c.px(26, 23, mpl[5])
    c.px(28, 24, stl[5])  # center valve nut

    # Secondary Red Valve Wheel on right manifold (cx=53, cy=20)
    c.ellipse(53.0, 20.0, 2.8, 3.2, ink[0])
    c.ellipse_ring(53.0, 20.0, 2.1, 2.5, 0.9, 1.1, mpl[4])
    c.px(52, 18, mpl[5])
    c.px(53, 20, stl[5])

    # --- Hissing White Steam Leaks! ---
    # 1) High-pressure jet escaping cracked upper flange at (x=45..52, y=1..6)
    steam_top = [
        (45, 4, wht[6]), (46, 3, wht[6]), (47, 3, cwh[5]), (47, 2, cwh[4]),
        (48, 2, cwh[5]), (49, 1, cwh[4]), (49, 2, cwh[3]), (50, 1, cwh[3]),
        (51, 2, cwh[2]), (46, 4, cwh[4]), (48, 3, cwh[3]),
    ]
    for sx, sy, scol in steam_top:
        c.px(sx, sy, scol)

    # 2) Lower relief valve steam puff at right manifold (x=58..62, y=25..29)
    steam_side = [
        (59, 27, wht[6]), (60, 26, cwh[5]), (60, 27, cwh[4]),
        (61, 25, cwh[4]), (61, 26, cwh[3]), (62, 25, cwh[2]),
        (61, 28, cwh[2]),
    ]
    for sx, sy, scol in steam_side:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-fac-gen — 48x32px (3x2, Class A)
# 소음 나는 낡은 비상 디젤 발전기 — Heavy oil-stained yellow-and-black industrial
# backup generator with fuel jerrycan.
# ---------------------------------------------------------------------------
def make_fac_gen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    mpl = R["maple"]
    red = R["red"]
    grn = R["green"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # --- Grounded Contact Shadow & Spilled Diesel Stain (y=25..30) ---
    c.ellipse(23.5, 27.5, 21.5, 3.2, ink[0])
    c.ellipse(22.0, 27.5, 17.5, 2.2, kur[0])
    # Dark spilled diesel smudge between generator & jerrycan
    c.ellipse(34.0, 28.5, 6.5, 1.8, ink[0])
    c.hline(31, 36, 29, kur[1])

    # --- Heavy Black Steel Skid Base & Vibration Mounts (x=3..34, y=23..28) ---
    c.rect(3, 23, 34, 27, ink[0])
    c.hline(4, 33, 24, kur[3])
    c.hline(4, 33, 25, kur[2])
    c.hline(4, 33, 26, kur[1])
    # Yellow-and-black hazard stripe along front skid rail (x=5..26, y=24..25)
    for x in range(5, 27):
        stripe = ((x + 1) // 2) % 2 == 0
        c.px(x, 25, cha[6] if stripe else kur[1])
    # Rubber anti-vibration feet
    for fx in (5, 16, 26):
        c.rect(fx, 26, fx + 3, 28, ink[0])
        c.hline(fx + 1, fx + 2, 27, kur[2])

    # --- Main 3/4 Industrial Yellow Generator Enclosure (x=4..33, y=6..23) ---
    c.rect(4, 6, 33, 23, ink[0])

    # 1) 3/4 Top Plane (x=5..32, y=7..11)
    for y in range(7, 12):
        for x in range(5, 33):
            col = cha[7] if y <= 8 else cha[6]
            if x >= 28:
                col = cha[5]
            # Soot & oil grime splatters around muffler
            if (x * 11 + y * 17) % 13 == 0:
                col = cha[4]
            c.px(x, y, col)
    # Bright top-left bevel highlight
    c.hline(5, 26, 7, yel[4])
    # Recessed black radiator filler cap & center lifting eye
    c.rect(8, 8, 11, 10, ink[0])
    c.rect(9, 8, 10, 9, kur[3])
    c.rect(17, 6, 19, 8, ink[0])
    c.px(18, 7, stl[5])

    # 2) Front Vertical Face (x=5..27, y=12..22)
    c.hline(5, 27, 12, yel[4])  # front top edge crease highlight
    for y in range(13, 23):
        for x in range(5, 28):
            col = cha[6] if y <= 16 else cha[5]
            if (x + y * 3) % 11 == 0 and y >= 18:
                col = aka[3]  # rust & oil streaks near bottom
            c.px(x, y, col)

    # 3) Right 3/4 Shaded Side Face (x=28..32, y=9..22)
    c.vline(28, 11, 22, ink[0])
    for y in range(9, 23):
        for x in range(29, 33):
            c.px(x, y, cha[4] if x <= 30 else cha[3])
    # Side access panel seam & latch
    c.frame(29, 13, 32, 21, cha[2])
    c.px(30, 17, stl[4])

    # --- Front-Left Dark Louvered Engine Bay & Oily Grime (x=6..16, y=13..22) ---
    c.rect(6, 13, 16, 22, ink[0])
    for ly in range(14, 22, 2):
        c.hline(7, 15, ly, kur[3])
        c.hline(7, 15, ly + 1, ink[0])
    # Copper coil / rusted engine block peek & black oil drip down louvers
    c.px(10, 16, aka[5])
    c.px(11, 16, aka[4])
    c.vline(13, 18, 23, kur[0])
    c.vline(14, 19, 23, kur[1])

    # --- Front-Right Recessed Breaker & Gauge Control Panel (x=18..26, y=13..22) ---
    c.rect(18, 13, 26, 22, ink[0])
    c.rect(19, 14, 25, 21, kur[2])
    # Two miniature analog voltmeter dials
    c.rect(19, 14, 21, 16, wht[5])
    c.px(20, 15, red[3])
    c.rect(23, 14, 25, 16, wht[5])
    c.px(24, 15, ink[0])
    # Glowing green run LED + red emergency stop mushroom button + breaker switch
    c.px(20, 18, grn[4])
    c.rect(23, 18, 24, 19, red[3])
    c.px(23, 18, red[4])
    c.px(20, 20, stl[5])
    # Heavy black power output cable snaking out to left/bottom floor
    c.line(21, 21, 19, 26, ink[0])
    c.line(19, 26, 14, 28, kur[1])

    # --- Top Cast-Iron Exhaust Muffler & Soot Tailpipe (x=21..31, y=2..9) ---
    c.rect(21, 5, 30, 9, ink[0])
    c.hline(22, 29, 6, kur[4])
    c.hline(22, 29, 7, kur[2])
    c.hline(22, 29, 8, cha[2])  # heat-oxidized rust underside
    # Vertical exhaust stack pipe + diesel exhaust wisp
    c.rect(28, 2, 30, 6, ink[0])
    c.vline(29, 2, 5, stl[3])
    c.px(29, 1, cwh[2])
    c.px(30, 0, cwh[1])
    c.px(31, 1, kur[4])

    # --- Pressed-Steel Red Fuel Jerrycan & Siphon Hose (x=35..45, y=13..28) ---
    # Black rubber fuel line arching from jerrycan spout into generator tank side
    c.line(37, 14, 34, 12, ink[0])
    c.line(34, 12, 32, 15, kur[1])
    c.px(35, 12, kur[3])

    # Jerrycan body (x=35..45, y=14..28)
    c.rect(35, 15, 45, 28, ink[0])
    # Triple-bar jerrycan carry handle & yellow brass screw cap
    c.rect(38, 13, 44, 16, ink[0])
    c.hline(39, 43, 14, mpl[4])
    c.px(40, 15, ink[0])
    c.px(42, 15, ink[0])  # handle cut-through gap
    c.rect(36, 13, 38, 15, ink[0])
    c.px(37, 14, cha[7])  # brass spout cap

    # Jerrycan 3/4 front & side faces with stamped X-rib
    for y in range(16, 28):
        for x in range(36, 45):
            if x <= 41:
                col = mpl[4] if y <= 18 else mpl[3]
            else:
                col = mpl[2] if x == 42 else mpl[1]
            c.px(x, y, col)
    # Stamped X-indentation on jerrycan front face (x=37..40, y=18..25)
    c.line(37, 19, 40, 25, mpl[1])
    c.line(40, 19, 37, 25, mpl[1])
    c.px(38, 21, mpl[5])
    c.px(39, 22, mpl[4])
    # Oily grime along bottom of jerrycan
    c.hline(36, 44, 27, kur[1])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-fac-fuse — 32x48px (2x3, Class A)
# 스파크 튀는 벽면 대형 전기 배전반 — Open grey industrial breaker panel with
# red warning sticker and flickering status LED.
# ---------------------------------------------------------------------------
def make_fac_fuse() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]

    # --- Grounded Base Shadow & Lower Conduit Anchor Pedestal (y=41..46) ---
    c.ellipse(15.5, 44.0, 12.5, 2.5, ink[0])
    c.ellipse(15.0, 44.0, 9.5, 1.6, kur[0])

    # Bottom steel conduit pipes & armored cables running into floor
    for cx in (8, 13, 18):
        c.rect(cx, 39, cx + 2, 44, ink[0])
        c.vline(cx + 1, 40, 43, stl[3] if cx != 13 else kur[2])
        c.px(cx + 1, 40, stl[5])

    # --- Top Electrical Conduit Risers & Gland Nuts (y=1..6) ---
    for cx in (8, 16):
        c.rect(cx, 1, cx + 3, 6, ink[0])
        c.vline(cx + 1, 1, 5, stl[5])
        c.vline(cx + 2, 1, 5, stl[3])
        c.hline(cx, cx + 3, 5, stl[4])  # hex locknut collar

    # --- Heavy Grey Steel Breaker Cabinet Body (x=3..22, y=5..40) ---
    c.rect(3, 5, 22, 40, ink[0])
    # 3/4 Top Cabinet Plane (x=4..21, y=6..9)
    c.rect(4, 6, 21, 9, ibu[5])
    c.hline(4, 21, 6, ibu[6])
    c.hline(4, 21, 9, ibu[7])  # crisp front top bevel
    # Rust & dust patch on top corner
    c.px(19, 7, cha[4])
    c.px(20, 7, cha[3])

    # Outer Front Cabinet Bezel Frame (x=4..21, y=10..39)
    c.rect(4, 10, 21, 39, ibu[3])
    c.vline(4, 10, 39, ibu[5])
    c.hline(4, 21, 39, ibu[2])
    # Rust drips at bottom-left cabinet seam
    c.vline(5, 35, 39, cha[3])
    c.px(6, 38, cha[4])

    # --- Exposed Recessed Interior Breaker Bay (x=6..20, y=11..37) ---
    c.rect(6, 11, 20, 37, ink[0])
    c.rect(7, 12, 19, 36, kur[1])

    # Top status bar inside cabinet: Flickering Green & Red Status LEDs!
    c.rect(7, 12, 19, 14, kur[2])
    # Bright flickering green status LED + subtle glow halo
    c.px(8, 13, grn[5])
    c.px(9, 13, grn[3])
    c.px(8, 12, grn[2])
    # Red fault indicator LED
    c.px(11, 13, red[4])
    c.px(12, 13, red[2])
    # Digital meter readout window
    c.rect(14, 12, 18, 13, gls[1])
    c.px(15, 12, gls[5])
    c.px(17, 12, red[3])

    # Central vertical copper busbars (x=12..13, y=16..30)
    c.vline(12, 16, 30, aka[5])
    c.vline(13, 16, 30, cha[5])

    # Rows of Molded-Case Circuit Breakers (left bank x=7..11, right bank x=14..18)
    for by in (16, 20, 24):
        # Left bank breaker module
        c.rect(7, by, 11, by + 2, kur[3])
        c.px(10, by + 1, grn[4] if by == 16 else red[3])
        c.px(8, by + 1, stl[5])
        # Right bank breaker module
        c.rect(14, by, 18, by + 2, kur[3] if by != 24 else kur[1])
        c.px(15, by + 1, red[3] if by == 20 else cha[6])
        c.px(17, by + 1, stl[4])

    # Tangled Colored Wiring Harness dangling in lower bay (y=29..36)
    c.line(8, 28, 10, 35, blu[4])
    c.line(11, 28, 9, 36, red[3])
    c.line(13, 29, 15, 36, cha[6])
    c.line(16, 28, 13, 35, blu[3])
    # Severed dangling wire poking out over bottom lip
    c.line(15, 34, 17, 39, red[3])
    c.px(17, 40, aka[6])

    # --- Swung-Open Foreshortened Steel Cabinet Door (x=22..30, y=7..41) ---
    # Angled 3/4 open door polygon jutting forward-right
    for dx in range(22, 31):
        off = (dx - 22) // 2  # +0..+4 downward perspective shift
        y_top = 8 + off
        y_bot = 38 + off
        c.vline(dx, y_top, y_bot, ink[0])
        if 23 <= dx <= 29:
            shade = ibu[4] if dx <= 26 else ibu[3]
            c.vline(dx, y_top + 1, y_bot - 1, shade)
            c.px(dx, y_top + 1, ibu[6])  # top angled edge highlight

    # Heavy hinges linking cabinet right edge to swung door
    c.rect(21, 13, 23, 15, stl[2])
    c.px(22, 14, stl[5])
    c.rect(21, 32, 23, 34, stl[2])
    c.px(22, 33, stl[5])

    # Chrome T-latch handle on outer door edge (x=28..29, y=25..28)
    c.rect(28, 25, 29, 28, stl[5])
    c.px(28, 26, wht[5])

    # Prominent Red & Yellow High-Voltage Warning Sticker on Door (x=24..28, y=15..22)
    c.rect(24, 15, 28, 22, wht[5])
    c.rect(24, 15, 28, 17, red[3])  # bold red DANGER header
    c.px(25, 16, wht[6])
    c.px(27, 16, wht[6])
    # Yellow high-voltage caution badge & lightning symbol inside sticker
    c.rect(25, 18, 27, 21, cha[7])
    c.px(26, 19, ink[0])
    c.px(26, 20, red[3])

    # --- Active Electric Arc Spark Burst! (centered at shorted breaker x=17, y=26) ---
    # Scorched soot halo
    c.px(16, 25, ink[0])
    c.px(18, 27, ink[0])
    # White-hot arc core
    c.rect(16, 26, 18, 27, wht[6])
    c.px(17, 25, gls[6])
    c.px(17, 28, gls[6])
    # Jagged electric blue-cyan & bright yellow spark rays leaping outward
    spark_pixels = [
        (15, 25, gls[5]), (14, 24, blu[4]), (19, 25, gls[6]), (20, 24, cha[7]),
        (21, 23, yel[5]), (19, 28, gls[5]), (20, 29, cha[7]), (22, 30, aka[6]),
        (15, 28, yel[5]), (14, 30, aka[6]), (21, 26, gls[5]), (23, 26, yel[5]),
        # Falling hot ember sparks near floor
        (19, 34, cha[7]), (20, 38, aka[6]), (18, 43, cha[7]), (21, 44, aka[5]),
    ]
    for sx, sy, scol in spark_pixels:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-fac-shelf — 48x48px (3x3, Class A)
# 창고용 앵글 선반·페인트통·공구함 — Heavy steel warehouse rack loaded with
# paint buckets, chains, and rusted toolboxes.
# ---------------------------------------------------------------------------
def make_fac_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]

    # --- Grounded Contact Shadow & Dried Paint Spill on Floor (y=41..46) ---
    c.ellipse(23.5, 43.5, 20.5, 3.0, ink[0])
    c.ellipse(23.5, 43.5, 16.5, 2.0, kur[0])
    # Dried blue & red paint drips at base
    c.ellipse(13.0, 44.5, 3.0, 1.2, blu[2])
    c.px(12, 44, blu[4])
    c.px(35, 44, mpl[3])

    # --- Back Slotted-Angle Uprights (x=8..9 and x=38..39, y=3..40) ---
    for bx in (8, 38):
        c.rect(bx, 3, bx + 1, 40, ink[0])
        for y in range(4, 40):
            c.px(bx, y, stl[3] if y % 2 == 0 else ink[0])
            c.px(bx + 1, y, stl[2])

    # Helper to draw one 3/4 slotted-angle shelf deck (back y_b .. front y_f)
    def draw_shelf_tier(y_b: int) -> None:
        # Side diagonal depth rails (left x=5..8, right x=39..42)
        c.line(8, y_b, 5, y_b + 4, ink[0])
        c.line(8, y_b + 1, 5, y_b + 5, stl[4])
        c.line(39, y_b, 42, y_b + 4, ink[0])
        c.line(39, y_b + 1, 42, y_b + 5, stl[2])
        # Top plywood/steel deck surface (trapezoid/3/4 rectangle)
        c.rect(8, y_b, 39, y_b + 1, ink[0])
        for dy in range(1, 6):
            xl = 8 - (dy * 3) // 5
            xr = 39 + (dy * 3) // 5
            c.px(xl, y_b + dy, ink[0])
            c.px(xr, y_b + dy, ink[0])
            for x in range(xl + 1, xr):
                # Oil-stained industrial plywood board set inside steel angle frame
                col = wod[5] if dy <= 2 else wod[4]
                if (x * 7 + dy * 13 + y_b) % 11 == 0:
                    col = wod[3]
                c.px(x, y_b + dy, col)
        # Front horizontal slotted-angle steel lip (y_f = y_b + 5..y_b + 7)
        yf = y_b + 5
        c.rect(5, yf, 42, yf + 2, ink[0])
        for x in range(6, 42):
            c.px(x, yf, stl[5] if x < 30 else stl[4])
            c.px(x, yf + 1, ink[0] if x % 3 == 0 else (cha[3] if (x + y_b) % 13 == 0 else stl[3]))

    # Draw Bottom -> Middle -> Top shelves (painter's order: bottom tier & its props first!)
    # === TIER 3: BOTTOM SHELF (y_b=32, front lip y=37..39) ===
    draw_shelf_tier(32)

    # Bottom-Left: 18L Square Tin Can (`신나/페인트 말통`, x=9..17, y=26..36)
    c.rect(9, 26, 17, 36, ink[0])
    c.rect(10, 27, 16, 28, ibu[6])  # 3/4 top lid
    c.px(12, 27, red[3])            # red pour cap
    for y in range(29, 36):
        for x in range(10, 17):
            c.px(x, y, ibu[4] if x <= 14 else ibu[2])
    # Red flammable diamond label & rust dent on tin
    c.rect(11, 31, 13, 33, red[3])
    c.px(12, 32, cha[7])
    c.px(14, 34, cha[3])
    c.px(15, 35, cha[2])

    # Bottom-Center: Heavy Rusted Cast-Iron Toolbox / Parts Bin (x=19..30, y=29..36)
    c.rect(19, 29, 30, 36, ink[0])
    c.rect(20, 30, 29, 31, aka[4])
    c.rect(20, 32, 29, 35, cha[2])
    c.hline(20, 29, 32, aka[3])
    c.rect(23, 32, 25, 33, stl[4])  # steel clasp

    # Bottom-Right: Overturned Paint Can Leaking Red Paint (x=32..38, y=31..36)
    c.rect(32, 31, 38, 36, ink[0])
    c.rect(33, 32, 37, 33, ibu[5])
    c.rect(33, 34, 37, 35, ibu[3])
    c.rect(34, 35, 36, 39, mpl[3])  # thick dried paint drip over front lip!
    c.px(35, 36, mpl[4])

    # === TIER 2: MIDDLE SHELF (y_b=18, front lip y=23..25) ===
    draw_shelf_tier(18)

    # Middle-Left: Wooden Parts Crate with Protruding Crowbar & Wrench (x=9..19, y=14..22)
    # Protruding steel wrench & red crowbar tips above crate
    c.line(11, 14, 13, 11, stl[5])
    c.px(13, 10, stl[6])
    c.line(16, 14, 18, 11, mpl[4])
    c.px(19, 11, mpl[3])
    c.rect(9, 14, 19, 22, ink[0])
    c.rect(10, 15, 18, 16, ced[4])
    for y in range(17, 22):
        c.hline(10, 18, y, ced[3] if y % 2 == 1 else wod[3])
    c.vline(10, 15, 21, ced[5])

    # Middle-Center: Yellow Industrial Socket/Drill Case (x=21..29, y=16..22)
    c.rect(21, 16, 29, 22, ink[0])
    c.rect(22, 17, 28, 18, cha[7])
    c.rect(22, 19, 28, 21, cha[5])
    c.hline(23, 27, 19, kur[1])
    c.px(24, 19, stl[5])
    c.px(26, 19, stl[5])

    # Middle-Right: Two Aerosol Spray / Lubricant Cans (x=31..36, y=14..22)
    c.rect(31, 14, 33, 22, ink[0])
    c.px(32, 15, blu[4])
    c.vline(32, 16, 21, cha[6])
    c.rect(34, 15, 36, 22, ink[0])
    c.px(35, 16, red[3])
    c.vline(35, 17, 21, ibu[5])

    # === TIER 1: TOP SHELF (y_b=4, front lip y=9..11) ===
    draw_shelf_tier(4)

    # Top-Left: Two Cylindrical Metal Paint Buckets (x=9..16 and x=17..23, y=1..8)
    # Bucket 1 (Blue paint dripping down silver can)
    c.rect(9, 1, 16, 8, ink[0])
    c.hline(10, 15, 2, blu[4])  # open blue paint surface
    c.px(11, 2, blu[5])
    for y in range(3, 8):
        c.hline(10, 15, y, ibu[5] if y <= 4 else ibu[4])
        c.px(15, y, ibu[2])
    # Thick blue paint drip down front of can
    c.vline(12, 3, 7, blu[4])
    c.vline(13, 3, 5, blu[3])

    # Bucket 2 (Sealed green-label paint bucket)
    c.rect(17, 2, 23, 8, ink[0])
    c.hline(18, 22, 3, ibu[6])
    c.rect(18, 4, 22, 7, grn[3])
    c.vline(19, 4, 7, grn[4])
    c.hline(18, 22, 5, wht[5])

    # Top-Right: Classic Gabled Rusted Red Steel Toolbox (x=25..38, y=1..8)
    c.rect(25, 2, 38, 8, ink[0])
    c.rect(29, 0, 34, 2, ink[0])  # top carry handle
    c.hline(30, 33, 1, kur[3])
    # Gabled 3/4 lid + front body
    c.hline(26, 37, 3, mpl[5])
    c.hline(26, 37, 4, mpl[4])
    c.hline(26, 37, 5, ink[0])    # lid seam
    c.rect(26, 6, 37, 7, mpl[3])
    # Rust patches & chrome latches
    c.px(27, 6, cha[4])
    c.px(35, 4, aka[4])
    c.px(36, 7, cha[3])
    c.px(29, 5, stl[6])
    c.px(34, 5, stl[6])

    # --- Front Slotted-Angle Steel Uprights & Corner Gussets (x=5..6 and x=41..42, y=7..44) ---
    for fx in (5, 41):
        c.rect(fx, 7, fx + 1, 44, ink[0])
        for y in range(8, 44):
            lit = stl[5] if fx == 5 else stl[4]
            shd = stl[3] if fx == 5 else stl[2]
            c.px(fx, y, ink[0] if y % 3 == 1 else lit)
            c.px(fx + 1, y, cha[3] if (y + fx) % 11 == 0 else shd)
        # Rubber floor foot cap
        c.rect(fx - 1, 43, fx + 2, 44, ink[0])
        c.hline(fx, fx + 1, 44, kur[2])
        # Triangular steel corner gusset plates at each shelf joint
        for gy in (10, 24, 38):
            gx = fx + 2 if fx == 5 else fx - 1
            c.px(gx, gy, stl[4])
            c.px(gx, gy + 1, stl[3])
            c.px(gx, gy + 2, ink[0])

    # --- Heavy Rusted Iron Chain Coiled & Hanging Off Right Middle Shelf (x=35..44, y=21..36) ---
    chain_links = [
        (36, 21), (38, 22), (39, 23), (40, 25), (40, 27),
        (39, 29), (40, 31), (40, 33), (39, 35),
        (43, 25), (44, 27), (43, 29), (44, 31),
    ]
    for lx, ly in chain_links:
        c.rect(lx - 1, ly, lx + 1, ly + 1, ink[0])
        c.px(lx, ly, stl[5] if (lx + ly) % 2 == 0 else cha[5])
        c.px(lx, ly + 1, stl[2])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-fac-drum — 32x32px (2x2, Class A)
# 휘발유·윤활유 녹슨 드럼통 3개 묶음 — Trio of weathered red and blue steel
# fuel drums with hand siphon pump.
# ---------------------------------------------------------------------------
def make_fac_drum() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    mpl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    crm = R["cream"]
    gls = R["glass"]

    # --- Grounded Cluster Shadow & Glossy Spilled Oil Puddle (y=24..30) ---
    c.ellipse(16.0, 27.5, 14.0, 3.2, ink[0])
    c.ellipse(16.0, 27.5, 11.0, 2.2, kur[0])
    # Slick black oil leak pooling at lower-right
    c.ellipse(24.5, 29.0, 5.0, 1.8, ink[0])
    c.hline(22, 27, 29, kur[0])
    c.px(24, 29, gls[3])
    c.px(25, 29, gls[5])

    # Helper to draw a 200L 3/4 ribbed steel drum
    def draw_drum(x0: int, y0: int, w: int, h: int, ramp: list[RGBA], band_col: RGBA | None) -> None:
        cx = x0 + (w - 1) / 2.0
        # Body & bottom ellipse
        c.ellipse(cx, y0 + h - 2.0, w / 2.0, 2.4, ink[0])
        c.rect(x0, y0 + 2, x0 + w - 1, y0 + h - 2, ink[0])
        for y in range(y0 + 2, y0 + h - 1):
            is_band = band_col is not None and (y0 + h // 2 - 2 <= y <= y0 + h // 2 + 1)
            for x in range(x0 + 1, x0 + w - 1):
                rel = (x - (x0 + 1)) / max(1, w - 3)
                if is_band:
                    col = band_col if rel < 0.6 else crm[2]
                else:
                    if rel < 0.18:
                        col = ramp[3]
                    elif rel < 0.48:
                        col = ramp[4]  # top-left cylinder highlight
                    elif rel < 0.76:
                        col = ramp[2]
                    else:
                        col = ramp[1]
                # Weathered rust spots
                if ((x * 17 + y * 23) % 19) == 0:
                    col = cha[4] if rel < 0.55 else cha[2]
                c.px(x, y, col)

        # Two horizontal pressed rolling hoops (ribs)
        for ry in (y0 + 7, y0 + 13):
            if ry < y0 + h - 2:
                c.hline(x0 + 1, x0 + w - 2, ry, ramp[1])
                c.hline(x0 + 2, x0 + int(w * 0.6), ry - 1, ramp[5])

        # 3/4 Elliptical Recessed Chime Top Lid
        c.ellipse(cx, y0 + 2.2, w / 2.0, 2.6, ink[0])
        c.ellipse(cx, y0 + 2.2, w / 2.0 - 1.0, 1.8, stl[4])
        c.ellipse(cx, y0 + 2.4, w / 2.0 - 2.0, 1.2, ramp[2])
        c.px(int(cx) - 2, y0 + 2, stl[6])  # left bung plug

    # 1) Back-Left Weathered Blue Drum (x=2..14, y=6..25)
    draw_drum(2, 6, 13, 20, blu, None)

    # 2) Back-Right Weathered Red Fuel Drum with White/Yellow Band (x=16..29, y=6..26)
    draw_drum(16, 6, 14, 20, mpl, crm[4])
    # Red hazard diamond on band
    c.px(22, 15, mpl[4])
    c.px(23, 15, cha[6])

    # 3) Front-Center Heavily Rusted Blue/Oil Drum (x=9..22, y=10..30)
    draw_drum(9, 10, 14, 20, blu, None)
    # Pooled dark oil on front drum recessed lid + thick black oil drips down front ribs
    c.ellipse(16.0, 12.5, 3.6, 1.0, kur[0])
    c.px(15, 12, gls[3])
    c.vline(17, 14, 24, kur[0])
    c.vline(18, 15, 21, kur[1])
    # Heavy flaking orange-brown rust patch across lower-left belly
    c.rect(11, 21, 14, 25, cha[3])
    c.px(12, 22, aka[4])
    c.px(13, 24, cha[4])

    # --- Rotary Hand Siphon Pump Mounted in Back-Right Red Drum (x=16..28, y=1..13) ---
    # Vertical galvanized standpipe rising from red drum bung (x=23, y=2..8)
    c.rect(22, 2, 24, 8, ink[0])
    c.vline(23, 2, 8, stl[5])
    # Cast-iron rotary pump body & crank arm (x=22..28, y=2..6)
    c.rect(22, 2, 26, 5, ink[0])
    c.rect(23, 3, 25, 4, mpl[4])
    c.px(24, 3, aka[5])
    # Crank handle extending right
    c.line(26, 4, 28, 6, ink[0])
    c.px(27, 5, stl[5])
    c.px(28, 7, cha[5])  # wooden crank grip
    # Curved steel gooseneck discharge spout + black rubber hose feeding into front drum!
    c.hline(19, 22, 2, ink[0])
    c.hline(20, 22, 3, stl[5])
    c.px(19, 3, stl[4])
    # Flexible black siphon hose arching into front drum bung at (17, 12)
    c.line(19, 4, 17, 8, ink[0])
    c.line(17, 8, 17, 12, ink[0])
    c.vline(18, 5, 11, kur[2])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-fac-fork — 48x32px (3x2, Class A)
# 지하 주차장 버려진 노란 지게차 — Dented industrial yellow warehouse forklift
# parked beside broken wooden pallets.
# ---------------------------------------------------------------------------
def make_fac_fork() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    ced = R["cedar"]
    wod = R["wood"]

    # --- Grounded Contact Shadow Under Forklift & Pallets (y=25..30) ---
    c.ellipse(29.0, 27.5, 16.5, 3.0, ink[0])
    c.ellipse(29.0, 27.5, 13.0, 2.0, kur[0])
    c.ellipse(10.0, 27.5, 8.5, 2.5, ink[0])

    # --- Broken Wooden Pallets Resting Beside/Under Lowered Forks (x=2..16, y=19..29) ---
    # Bottom intact-ish weathered pallet (x=2..14, y=23..29)
    c.rect(2, 23, 14, 28, ink[0])
    for py in (24, 26):
        c.hline(3, 13, py, ced[4] if py == 24 else ced[3])
        c.px(5, py, ink[0])   # nail dot
        c.px(11, py, ink[0])
    c.hline(3, 13, 25, wod[2])
    c.hline(3, 13, 27, wod[1])

    # Upper snapped/cracked pallet tilted askew (x=3..15, y=19..24)
    c.rect(3, 19, 9, 23, ink[0])
    c.hline(4, 8, 20, ced[5])
    c.hline(4, 7, 21, ced[3])
    c.hline(4, 8, 22, wod[3])
    # Jagged snapped right half of upper pallet + loose splintered plank
    c.rect(10, 20, 15, 23, ink[0])
    c.hline(11, 14, 21, ced[4])
    c.hline(11, 14, 22, wod[2])
    c.px(9, 21, ink[0])  # crack gap

    # --- Lowered Heavy Steel L-Forks & Vertical Hydraulic Lift Mast (x=8..21, y=3..28) ---
    # Back fork tine (slightly higher in 3/4 depth: x=8..18, y=24..25)
    c.rect(8, 24, 18, 25, ink[0])
    c.hline(9, 17, 24, stl[4])
    # Front fork tine (x=6..19, y=26..28)
    c.rect(6, 26, 19, 28, ink[0])
    c.hline(7, 18, 27, stl[5])
    c.px(7, 27, stl[6])

    # Dual-channel vertical steel lift mast & hydraulic ram (x=16..21, y=3..27)
    c.rect(16, 3, 21, 27, ink[0])
    c.vline(17, 4, 26, kur[3])
    c.vline(18, 4, 26, ink[0])
    c.vline(19, 6, 25, stl[5])  # shiny chrome hydraulic cylinder rod
    c.vline(20, 4, 26, kur[2])
    # Mast cross-braces & top pulley rollers
    for my in (5, 13, 21):
        c.hline(17, 20, my, kur[4])
    c.px(17, 4, stl[5])
    c.px(20, 4, stl[4])

    # --- Open ROPS Overhead Guard Cage & Operator Cab (x=20..38, y=4..16) ---
    # Back-right cab pillar (drawn behind seat)
    c.vline(35, 6, 15, kur[1])
    c.vline(24, 5, 14, kur[1])

    # Steering column, wheel & hydraulic levers (x=21..25, y=10..15)
    c.line(22, 15, 24, 11, ink[0])
    c.hline(23, 25, 10, kur[4])  # tilted steering wheel rim
    c.px(22, 12, red[3])         # red hydraulic shift knob

    # Black vinyl operator seat (x=27..33, y=10..16)
    c.rect(28, 10, 33, 16, ink[0])
    c.rect(30, 11, 32, 14, kur[3])  # seat backrest
    c.rect(28, 14, 31, 15, kur[2])  # seat cushion

    # Overhead ROPS roof frame (3/4 top bars at y=4..6) & front/rear outer pillars
    c.rect(20, 4, 37, 6, ink[0])
    c.hline(21, 36, 5, kur[4])
    # Cut-through roof slots so cab reads open
    for rx in (24, 28, 32):
        c.px(rx, 5, stl[3])
    # Front-left pillar (x=21, y=6..15) & Rear-right pillar (x=36..37, y=6..16)
    c.rect(20, 6, 21, 15, ink[0])
    c.vline(21, 6, 14, kur[3])
    c.rect(36, 6, 37, 16, ink[0])
    c.vline(36, 6, 15, kur[3])

    # Cracked Orange Warning Beacon Dome on Roof (x=33..35, y=2..4)
    c.rect(33, 2, 35, 4, ink[0])
    c.px(34, 2, cha[7])
    c.px(34, 3, org[4])

    # --- Dented Industrial Yellow Chassis & Rear Counterweight (x=20..44, y=14..26) ---
    c.rect(20, 15, 44, 26, ink[0])
    # Rounded rear counterweight silhouette
    c.px(44, 15, None)
    c.px(44, 26, None)

    # 3/4 Engine hood & counterweight top plane (x=26..43, y=15..17)
    c.hline(26, 42, 15, ink[0])
    c.hline(22, 42, 16, yel[4])
    c.hline(21, 43, 17, cha[7])

    # Side body & heavy counterweight shading (y=18..25)
    for y in range(18, 26):
        for x in range(21, 44):
            col = cha[6] if y <= 20 else cha[5]
            if x >= 39:
                col = cha[4]  # curved rear counterweight shadow
            # Dents, scrapes & flaking rust on abandoned body
            if (x in (29, 30, 31) and y in (19, 20)) or (x == 34 and y == 22):
                col = aka[3] if y == 20 else cha[3]
            c.px(x, y, col)

    # Recessed cabin step & dark oily engine vent louvers (x=27..33, y=20..24)
    c.rect(27, 21, 32, 24, ink[0])
    c.hline(28, 31, 22, kur[2])
    c.hline(28, 31, 23, kur[1])

    # Diagonal Black & Yellow Hazard Stripes on Rear Counterweight (x=36..42, y=19..24)
    for y in range(19, 25):
        for x in range(36, 43):
            stripe = ((x + y) // 2) % 2 == 0
            c.px(x, y, cha[6] if stripe else kur[1])
    # Cracked red taillight at rear upper corner
    c.rect(42, 17, 43, 18, red[3])

    # --- Chunky Black Pneumatic Tires (Front Large Drive Wheel + Rear Steer Wheel) ---
    # Front drive wheel (cx=24.0, cy=25.0, rx=4.2, ry=4.2)
    c.ellipse(24.0, 25.0, 4.3, 4.3, ink[0])
    c.ellipse(24.0, 25.0, 3.3, 3.3, kur[2])
    c.ellipse(24.0, 25.0, 1.8, 1.8, cha[6])  # yellow wheel rim hub
    c.px(24, 25, stl[4])

    # Rear steer wheel (cx=38.5, cy=25.8, rx=3.5, ry=3.5)
    c.ellipse(38.5, 25.8, 3.6, 3.5, ink[0])
    c.ellipse(38.5, 25.8, 2.6, 2.5, kur[2])
    c.ellipse(38.5, 25.8, 1.3, 1.3, cha[5])
    c.px(38, 26, stl[3])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-fac-pillar — 32x48px (2x3, Class A)
# 지하 주차장 노랑·검정 기둥·반사경 — Concrete parking garage column striped
# yellow-black with a cracked convex mirror.
# ---------------------------------------------------------------------------
def make_fac_pillar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    blu = R["blue"]
    red = R["red"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # --- Grounded Contact Shadow & Concrete Wheel-Stop Curb Base (y=40..46) ---
    c.ellipse(14.5, 43.5, 11.5, 3.0, ink[0])
    c.ellipse(14.5, 43.5, 8.5, 2.0, kur[0])

    # Molded concrete column plinth collar at base (x=5..22, y=40..44)
    c.rect(5, 40, 22, 44, ink[0])
    c.rect(6, 41, 13, 43, pav[3])
    c.rect(14, 41, 21, 43, pav[1])
    c.hline(6, 13, 41, pav[4])

    # --- Main 3/4 Square Concrete Parking Garage Column (x=6..21, y=3..41) ---
    c.rect(6, 3, 21, 41, ink[0])

    # 3/4 Top Cut-Slab Plane (x=7..20, y=4..7) with exposed rebar stubs
    c.rect(7, 4, 20, 7, con[5])
    c.hline(7, 20, 4, con[6])
    c.hline(7, 20, 7, con[6])  # front corner top lip
    # Cut rebar pins poking out of concrete core
    for rx, ry in ((9, 5), (13, 6), (18, 5)):
        c.px(rx, ry, ink[0])
        c.px(rx, ry - 1, cha[4])

    # Upper Exposed Concrete Shaft (y=8..24): Lit Left Face (x=7..13) + Shaded Right Face (x=15..20)
    for y in range(8, 25):
        for x in range(7, 14):
            col = con[4] if (x + y * 5) % 13 != 0 else con[3]
            c.px(x, y, col)
        c.px(14, y, con[5])  # crisp 3/4 front vertical corner bevel highlight
        for x in range(15, 21):
            col = con[2] if (x * 3 + y) % 11 != 0 else con[1]
            c.px(x, y, col)

    # Korean Underground Parking Zone Level Sign (`B2` blue plaque on left face, x=8..12, y=10..15)
    c.rect(8, 10, 12, 15, blu[2])
    c.hline(8, 12, 10, blu[4])
    # Tiny crisp white 'B2' pixel glyphs
    c.vline(9, 12, 14, wht[6])
    c.px(10, 12, wht[5])
    c.px(10, 14, wht[5])
    c.px(11, 12, wht[6])
    c.px(11, 13, cwh[4])
    c.px(11, 14, wht[6])

    # Spalled concrete damage crack & grim dried blood smudge (y=18..23)
    c.line(9, 18, 12, 21, ink[0])
    c.px(10, 19, con[1])
    c.px(11, 18, con[5])
    # Horror accent: dark crimson hand/scrape smudge on right concrete face
    c.px(16, 21, red[1])
    c.px(17, 21, red[2])
    c.px(16, 22, red[1])
    c.px(17, 23, aka[2])

    # --- Korean Yellow-and-Black Chevron Hazard Skirt & Rubber Corner Guard (y=25..40) ---
    c.hline(7, 20, 25, ink[0])
    for y in range(26, 41):
        # Left face diagonal stripes (down-right toward center corner)
        for x in range(7, 14):
            stripe = ((x - y) // 3) % 2 == 0
            col = cha[7] if stripe else kur[2]
            # Tire bumper scuff marks near bottom
            if y >= 36 and x in (9, 10, 11):
                col = kur[1]
            c.px(x, y, col)

        # Black rubber corner bumper guard down center edge (x=14)
        c.px(14, y, kur[2] if y % 3 != 0 else cha[6])

        # Right shaded face diagonal stripes (mirroring chevron up-right)
        for x in range(15, 21):
            stripe = (((28 - x) - y) // 3) % 2 == 0
            col = cha[5] if stripe else kur[1]
            c.px(x, y, col)

    # --- Mounted Cracked Circular Convex Safety Mirror (`반사경`, x=18..30, y=10..22) ---
    # Galvanized steel clamp band bolted around column at y=15..17
    c.hline(7, 21, 16, stl[2])
    c.hline(7, 14, 16, stl[4])
    c.rect(19, 15, 22, 17, ink[0])
    c.hline(19, 21, 16, stl[5])

    # Bright Safety-Orange Circular Hood Visor (cx=24.5, cy=16.0, rx=5.2, ry=5.8)
    c.ellipse(24.5, 16.0, 5.3, 5.8, ink[0])
    c.ellipse(24.5, 16.0, 4.3, 4.8, aka[5])
    # Top-left bright orange visor highlight
    c.ellipse(24.0, 15.3, 3.8, 4.2, org[4])
    c.px(23, 11, org[5])
    c.px(24, 11, org[5])

    # Bulging Curved Convex Mirror Glass (cx=24.8, cy=16.3, rx=3.4, ry=3.9)
    c.ellipse(24.8, 16.3, 3.6, 4.1, ink[0])
    c.ellipse(24.8, 16.3, 2.9, 3.3, gls[2])
    c.ellipse(24.2, 15.6, 2.0, 2.2, gls[3])
    # Curved warped garage ceiling light reflection arc
    c.px(23, 14, gls[6])
    c.px(24, 14, cwh[5])
    c.px(23, 15, gls[5])
    c.px(26, 18, gls[4])

    # Sharp Spiderweb Crack across Convex Mirror Glass!
    c.line(23, 17, 27, 14, ink[0])
    c.line(25, 16, 27, 18, ink[0])
    c.px(25, 15, wht[6])  # chipped glass fracture glint
    c.px(24, 17, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-fac-vent — 48x32px (3x2, Class A)
# 거대한 지하 환기팬·철제 덕트 유닛 — Heavy industrial square ventilation blower
# fan caked in dust and grime.
# ---------------------------------------------------------------------------
def make_fac_vent() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    til = R["tile"]
    cha = R["cha"]
    soil = R["soil"]
    strw = R["straw"]
    mos = R["moss"]
    crm = R["cream"]

    # --- Grounded Contact Shadow & Dust/Rust Grime Base (y=25..30) ---
    c.ellipse(24.0, 27.5, 22.0, 3.2, ink[0])
    c.ellipse(24.0, 27.5, 18.0, 2.2, kur[0])

    # Heavy bolted steel mounting skids under blower box (x=4..30, y=25..28)
    for fx in (5, 24):
        c.rect(fx, 25, fx + 5, 28, ink[0])
        c.hline(fx + 1, fx + 4, 26, stl[3])
        c.px(fx + 1, 26, stl[5])
        c.px(fx + 4, 27, cha[3])

    # --- Rear-Right Industrial Electric Drive Motor (x=34..42, y=4..10) ---
    c.rect(34, 4, 42, 10, ink[0])
    c.hline(35, 41, 5, til[4])
    for mx in range(35, 42, 2):
        c.vline(mx, 6, 8, til[3])      # blue-grey motor cooling fins
        c.vline(mx + 1, 6, 8, til[1])
    c.rect(32, 6, 34, 8, stl[3])       # drive shaft coupling

    # --- Right Ribbed Galvanized Sheet-Metal Exhaust Duct Trunk (x=30..45, y=8..26) ---
    c.rect(30, 8, 45, 26, ink[0])
    # 3/4 Duct Top Plane (x=31..44, y=9..13) caked in thick basement dust
    for y in range(9, 14):
        for x in range(31, 45):
            col = ibu[5] if y <= 11 else ibu[4]
            if (x * 7 + y * 5) % 5 in (0, 1):
                col = strw[3] if y <= 10 else soil[3]  # caked dust layer
            c.px(x, y, col)
    c.hline(31, 44, 13, ibu[6])  # front duct top crease

    # Duct Front Vertical Face (x=31..44, y=14..25)
    for y in range(14, 26):
        for x in range(31, 45):
            col = ibu[3] if y <= 20 else ibu[2]
            if y >= 23 and (x + y) % 3 == 0:
                col = soil[2]  # lower grime
            c.px(x, y, col)
    # Standing-seam flange ribs at x=37 and x=44
    for rx in (37, 43):
        c.vline(rx, 8, 26, ink[0])
        c.vline(rx + 1, 9, 25, ibu[5])
    # Duct inspection hatch & black latches (x=32..36, y=16..22)
    c.frame(32, 16, 36, 22, ibu[1])
    c.px(33, 17, ibu[5])
    c.px(36, 18, ink[0])
    c.px(36, 21, ink[0])
    # Diagonal sheet-metal X-crease on right duct bay (x=39..42, y=15..23)
    c.line(39, 15, 42, 23, ibu[4])
    c.line(42, 15, 39, 23, ibu[2])

    # --- Main 3/4 Square Industrial Blower Fan Housing (x=3..31, y=3..26) ---
    c.rect(3, 3, 31, 26, ink[0])

    # 1) 3/4 Top Plane of Blower Box (x=4..30, y=4..8)
    for y in range(4, 9):
        for x in range(4, 31):
            col = ibu[5] if x <= 26 else ibu[4]
            # Heavy caked grey-brown basement dust clumps
            if (x * 11 + y * 13) % 7 in (0, 1):
                col = strw[3] if y <= 5 else soil[3]
            c.px(x, y, col)
    c.hline(4, 26, 4, ibu[6])
    c.hline(4, 26, 8, ibu[6])
    # Conduit junction box with yellow caution tag on top-right of blower
    c.rect(22, 4, 26, 7, ink[0])
    c.rect(23, 5, 25, 6, stl[4])
    c.px(24, 5, cha[7])

    # 2) 3/4 Shaded Right Wall of Blower Box (x=27..30, y=6..25)
    c.vline(27, 8, 25, ink[0])
    for y in range(6, 26):
        for x in range(28, 31):
            c.px(x, y, ibu[2] if x <= 29 else ibu[1])

    # 3) Front Riveted Steel Shroud Face (x=4..26, y=9..25)
    for y in range(9, 26):
        for x in range(4, 27):
            col = ibu[4] if y <= 14 else ibu[3]
            if y >= 23:
                col = mos[1] if (x % 5 == 0) else ibu[2]
            c.px(x, y, col)
    # Corner gusset bolts & rust streaks
    for bx, by in ((5, 10), (25, 10), (5, 24), (25, 24)):
        c.px(bx, by, stl[6])
        c.px(bx, by + 1, cha[3])

    # --- Deep Circular Fan Tunnel, 6-Blade Impeller & Dusty Wire Grille (cx=15.0, cy=17.0, r=7.5) ---
    c.ellipse(15.0, 17.0, 7.6, 7.2, ink[0])
    c.ellipse_ring(15.0, 17.0, 7.2, 6.8, 6.0, 5.6, stl[2])
    # Top-left inner tunnel shadow & bottom-right metallic bounce rim
    for ty in range(11, 24):
        for tx in range(8, 23):
            dx = (tx - 15.0) / 6.2
            dy = (ty - 17.0) / 5.8
            d2 = dx * dx + dy * dy
            if 0.72 <= d2 <= 1.0:
                c.px(tx, ty, stl[4] if (tx + ty) >= 33 else kur[1])
            elif d2 < 0.72:
                c.px(tx, ty, ink[0] if (tx + ty) < 31 else kur[0])

    # Six Heavy Dust-Caked Steel Fan Blades radiating from center hub (15, 17)
    blades = [
        # (tip_x, tip_y, mid_x, mid_y, lit_col, dust_col)
        (15, 11, 14, 14, ibu[5], strw[3]),
        (20, 14, 18, 15, ibu[4], strw[2]),
        (20, 20, 18, 19, stl[3], soil[3]),
        (15, 22, 16, 20, stl[2], soil[2]),
        (10, 20, 12, 19, stl[3], strw[2]),
        (10, 14, 12, 15, ibu[5], strw[4]),
    ]
    for tx, ty, mx, my, bcol, dcol in blades:
        c.line(15, 17, tx, ty, bcol)
        c.px(mx, my, bcol)
        c.px(mx + (1 if ty < 17 else 0), my + (1 if tx > 15 else 0), dcol)

    # Protective Cross-Wire Safety Grille across tunnel + Fluttering Dirty Filter Strip
    for gy in (14, 17, 20):
        for gx in range(9, 22):
            dx = (gx - 15.0) / 6.2
            dy = (gy - 17.0) / 5.8
            if dx * dx + dy * dy <= 0.95 and gx % 2 == 1:
                c.px(gx, gy, stl[4] if gy <= 17 else stl[2])
    for gx in (12, 15, 18):
        for gy in range(11, 23):
            dx = (gx - 15.0) / 6.2
            dy = (gy - 17.0) / 5.8
            if dx * dx + dy * dy <= 0.95 and gy % 2 == 0:
                c.px(gx, gy, stl[3])

    # Central bolted impeller nose cone (cx=15, cy=17)
    c.rect(14, 16, 16, 18, ink[0])
    c.rect(14, 16, 15, 17, stl[5])
    c.px(14, 16, ibu[6])
    c.px(15, 17, cha[4])

    # Tattered grimy lint/rag strip caught in lower-left fan grille (x=10..12, y=19..24)
    c.vline(11, 19, 23, crm[3])
    c.px(10, 22, crm[4])
    c.px(11, 24, soil[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-fac-cage — 48x48px (3x3, Class A)
# 철망 창고 출입문·끊어진 자물쇠 — Heavy galvanized industrial wire-mesh
# storage partition with forced latch.
# ---------------------------------------------------------------------------
def make_fac_cage() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wht = R["white"]

    # --- Grounded Contact Shadows Under Posts & Forced Door Leaf (y=40..46) ---
    c.ellipse(13.0, 42.5, 11.0, 2.2, ink[0])
    c.ellipse(33.0, 43.5, 12.5, 2.5, ink[0])
    c.hline(6, 22, 42, kur[0])
    c.line(25, 45, 41, 42, kur[0])

    # --- 3/4 Rear Return Braces at Left & Right Posts (giving unmistakable 3D cage depth, y=3..8) ---
    # Left L-return arm receding up-right (x=5..10, y=3..7)
    c.line(5, 7, 9, 3, ink[0])
    c.line(6, 7, 10, 3, ibu[5])
    c.line(6, 8, 10, 4, stl[2])
    c.rect(8, 3, 10, 7, ink[0])  # short rear stub post
    c.vline(9, 4, 6, stl[3])

    # Right L-return arm receding up-right (x=40..45, y=3..7)
    c.line(40, 7, 44, 3, ink[0])
    c.line(41, 7, 45, 3, ibu[5])
    c.line(41, 8, 45, 4, stl[2])
    c.rect(43, 3, 45, 7, ink[0])
    c.vline(44, 4, 6, stl[3])

    # --- LEFT FIXED GALVANIZED WIRE-MESH PARTITION PANEL (x=7..21, y=7..41) ---
    # Top steel rail (y=7..9), middle rail (y=23..25), bottom kickplate (y=37..41)
    c.rect(7, 7, 21, 9, ink[0])
    c.hline(7, 21, 8, ibu[5])
    c.rect(7, 23, 21, 25, ink[0])
    c.hline(7, 21, 24, ibu[4])
    c.rect(7, 37, 21, 41, ink[0])
    for y in range(38, 41):
        for x in range(7, 21):
            c.px(x, y, cha[3] if (x * 5 + y) % 11 == 0 else (ibu[3] if y == 38 else ibu[2]))

    # Crisp Transparent-Hole Galvanized Diamond Wire Mesh (upper bay y=10..22, lower bay y=26..36)
    for y0, y1 in ((10, 22), (26, 36)):
        for y in range(y0, y1 + 1):
            for x in range(8, 21):
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    c.px(x, y, ibu[6])  # bright galvanized wire knot intersection
                elif d1:
                    c.px(x, y, ibu[4])  # top-left lit diagonal wire
                elif d2:
                    c.px(x, y, stl[2])  # cross shadow wire
                # Otherwise leave alpha=0 so actual basement floor shows through mesh!

    # Mounted "RESTRICTED / 관계자외 출입금지" Metal Sign on Left Mesh (x=10..18, y=13..18)
    c.rect(10, 13, 18, 18, ink[0])
    c.rect(11, 14, 17, 17, wht[5])
    c.hline(11, 17, 14, red[3])  # red DANGER bar
    c.px(12, 16, ink[0])
    c.px(14, 16, ink[0])
    c.px(16, 16, red[2])

    # --- RIGHT FORCED-AJAR SWUNG WIRE-MESH GATE DOOR (x=25..40, swung forward at latch!) ---
    # Right side hinges at x=40 (y=7..41), left latch edge swung forward-down by +4px at x=25 (y=11..45)!
    def door_y_shift(x: int) -> int:
        # x=40 -> 0, x=25 -> +4
        return round((40 - x) * 4.0 / 15.0)

    # Draw swung door diamond wire mesh first (inside door frame x=27..39)
    for x in range(27, 40):
        sh = door_y_shift(x)
        for y_rel in range(3, 30):
            if 15 <= y_rel <= 17:
                continue  # middle rail
            # Pried-apart torn wire hole near forced latch (x=27..30, y_rel=12..20)
            if x <= 30 and 13 <= y_rel <= 19 and (x + y_rel) % 2 == 0:
                continue
            y = 7 + sh + y_rel
            d1 = (x + y_rel) % 4 == 0
            d2 = (x - y_rel) % 4 == 0
            if d1 and d2:
                c.px(x, y, ibu[6])
            elif d1:
                c.px(x, y, ibu[4])
            elif d2:
                c.px(x, y, stl[2])

    # Swung door horizontal/angled top rail, middle rail, and bottom scuffed kickplate
    for x in range(25, 41):
        sh = door_y_shift(x)
        # Top rail
        c.px(x, 7 + sh, ink[0])
        c.px(x, 8 + sh, ibu[6])
        c.px(x, 9 + sh, ink[0])
        # Middle stiffener bar
        c.px(x, 22 + sh, ink[0])
        c.px(x, 23 + sh, ibu[4])
        c.px(x, 24 + sh, ink[0])
        # Bottom kickplate
        c.px(x, 36 + sh, ink[0])
        c.px(x, 37 + sh, ibu[4])
        c.px(x, 38 + sh, cha[3] if x % 4 == 0 else ibu[2])
        c.px(x, 39 + sh, ibu[2])
        c.px(x, 40 + sh, ink[0])

    # Swung door left vertical latch stile (x=25..27, y=11..44)
    c.rect(25, 11, 27, 44, ink[0])
    c.vline(26, 12, 43, ibu[5])
    # Bent/pried latch plate & dangling severed chain on door stile (x=24..28, y=25..33)
    c.rect(24, 25, 28, 29, ink[0])
    c.rect(25, 26, 27, 28, stl[4])
    c.px(24, 27, stl[6])  # twisted steel hasp tongue
    # Dangling broken chain links from door latch
    for cy in range(29, 35, 2):
        c.rect(25, cy, 26, cy + 1, ink[0])
        c.px(25, cy, stl[5])

    # --- Three Heavy Square Galvanized Posts & Bolted Concrete Baseplates ---
    for px0 in (4, 21, 40):
        # 4-bolt floor baseplate
        c.rect(px0 - 1, 40, px0 + 4, 43, ink[0])
        c.rect(px0, 41, px0 + 3, 42, con[3])
        c.px(px0, 41, stl[5])
        c.px(px0 + 3, 41, stl[4])
        # Vertical square tubular steel post (y=6..41)
        c.rect(px0, 6, px0 + 3, 41, ink[0])
        c.vline(px0 + 1, 7, 40, ibu[6])  # lit front-left face
        c.vline(px0 + 2, 7, 40, stl[3])  # shaded right face
        # Post cap top plane
        c.rect(px0, 5, px0 + 3, 7, ink[0])
        c.hline(px0 + 1, px0 + 2, 6, ibu[7])

    # Heavy hinges on right post (x=39..41)
    for hy in (12, 33):
        c.rect(39, hy, 41, hy + 2, ink[0])
        c.px(40, hy + 1, stl[5])

    # Dangling broken chain segment & blood/rust scrape on center post (x=21..24, y=23..32)
    c.rect(22, 23, 24, 26, stl[2])
    c.px(23, 24, red[2])  # dried blood smear from forced entry!
    for cy in range(27, 33, 2):
        c.rect(22, cy, 23, cy + 1, ink[0])
        c.px(23, cy, stl[4])

    # --- Snapped Brass Padlock & Severed Shackle Lying on Floor Below Gap! (x=19..26, y=43..46) ---
    # Severed U-shackle piece
    c.rect(18, 43, 20, 45, ink[0])
    c.px(19, 44, stl[6])
    # Heavy brass padlock body lying flat on floor
    c.rect(21, 43, 25, 46, ink[0])
    c.rect(22, 44, 24, 45, cha[7])
    c.px(23, 45, cha[5])  # keyhole dot
    c.px(25, 44, stl[5])  # snapped shackle stub
    # Dark blood droplets beside forced lock
    c.px(16, 44, red[2])
    c.px(17, 45, aka[2])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-fac-oil — 48x32px (3x2, Class C, decal)
# 지하 바닥 검은 기름 웅덩이·타이어 자국(바닥) — Walkable stained grey garage
# concrete with dark motor-oil spill and skid marks.
# ---------------------------------------------------------------------------
def make_fac_oil() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    kur = R["kuro"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    cwh = R["coolwhite"]

    # --- 1) Flat Irregular Stained Garage Concrete Patch (strictly zero drop shadow) ---
    for y in range(1, 31):
        for x in range(1, 47):
            dx = (x - 23.5) / 21.8
            dy = (y - 15.5) / 14.0
            wobble = (
                0.11 * math.sin(x * 0.55 + y * 0.35)
                + 0.08 * math.cos(y * 0.95 - x * 0.4)
            )
            dist = dx * dx + dy * dy + wobble
            if dist <= 1.02:
                if dist >= 0.87:
                    col = pav[1]  # irregular dark concrete edge transition
                else:
                    h = (x * 19 + y * 31) % 13
                    if h == 0:
                        col = con[3]
                    elif h in (1, 2, 3):
                        col = pav[3]
                    elif h in (4, 5, 6, 7):
                        col = pav[2]
                    else:
                        col = con[1]
                c.px(x, y, col)

    # Garage floor expansion control joints & hairline concrete cracks
    for x in range(5, 43):
        if c.get_alpha(x, 10) == 255:
            c.px(x, 10, pav[0])
            if x % 3 != 0 and c.get_alpha(x, 11) == 255:
                c.px(x, 11, con[3])
    for y in range(3, 29):
        if c.get_alpha(32, y) == 255:
            c.px(32, y, pav[0])
    # Branched floor crack at lower-left
    c.line(8, 16, 13, 20, ink[0])
    c.line(10, 18, 8, 22, pav[0])

    # Faded, peeling yellow parking-bay stripe fragment at upper-left (x=8..19, y=6..7)
    for x in range(8, 20):
        if (x * 3) % 5 != 0 and c.get_alpha(x, 6) == 255:
            c.px(x, 6, cha[6] if x < 14 else cha[5])
        if (x * 7) % 4 != 0 and c.get_alpha(x, 7) == 255:
            c.px(x, 7, cha[5])

    # --- 2) Dual Curved Diagonal Rubber Tire Skid Marks (`타이어 자국`) ---
    # Track A (upper-left track) & Track B (parallel lower-right track) sweeping across decal
    for step in range(80):
        t = step / 79.0
        # Slight S-curve emergency braking skid trajectory
        curve = 2.2 * math.sin(t * math.pi)
        xa = round(5 + t * 35)
        ya = round(24 - t * 18 + curve)
        xb = xa + 5
        yb = ya + 4

        for tx, ty in ((xa, ya), (xb, yb)):
            for ox in (0, 1):
                px_x, px_y = tx + ox, ty
                if c.get_alpha(px_x, px_y) == 255:
                    # Authentic ribbed tire tread stipple
                    tread = ((px_x + px_y) % 2 == 0) or (0.28 <= t <= 0.72)
                    if tread:
                        c.px(px_x, px_y, kur[1] if (px_x + step) % 3 != 0 else asp[0])

    # --- 3) Viscous Glossy Black Motor-Oil Puddle (`검은 기름 웅덩이`, x=14..36, y=11..25) ---
    lobes = [
        (23.5, 17.5, 8.8, 5.4),
        (17.5, 19.5, 4.8, 3.3),
        (30.0, 16.0, 5.2, 3.5),
        (26.5, 21.5, 4.5, 2.6),
    ]
    for y in range(10, 27):
        for x in range(11, 38):
            field = 0.0
            for lcx, lcy, lrx, lry in lobes:
                ddx = (x - lcx) / lrx
                ddy = (y - lcy) / lry
                d2 = ddx * ddx + ddy * ddy
                if d2 < 1.5:
                    field += max(0.0, 1.0 - d2)
            if field >= 0.24:
                if field < 0.36:
                    col = asp[0]   # thin oil-soaked concrete meniscus
                elif field < 0.55:
                    col = kur[1]
                else:
                    col = kur[0] if (x + y) % 5 != 0 else ink[0]  # deep pitch-dark motor oil
                c.px(x, y, col)

    # Satellite splattered black oil droplets around main spill
    for ox, oy in ((11, 22), (12, 22), (10, 18), (36, 19), (37, 19), (33, 23), (20, 25)):
        if c.get_alpha(ox, oy) == 255:
            c.px(ox, oy, kur[0])

    # Iridescent petroleum rainbow sheen + crisp basement fluorescent tube reflection!
    sheen_pixels = [
        (19, 16, gls[2]), (20, 16, tel[2]), (21, 15, gls[3]), (22, 15, gls[5]),
        (23, 15, cwh[4]), (24, 15, gls[4]), (25, 16, pnk[1]), (26, 16, pnk[2]),
        (28, 15, gls[2]), (29, 15, gls[4]),
        (17, 19, gls[2]), (18, 19, tel[1]),
        (25, 20, pnk[1]), (26, 20, gls[2]), (27, 20, gls[4]),
    ]
    for sx, sy, scol in sheen_pixels:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-fac-boil", 4, 3, "Class A", make_fac_boil),
    ("oz-w02-fac-gen", 3, 2, "Class A", make_fac_gen),
    ("oz-w02-fac-fuse", 2, 3, "Class A", make_fac_fuse),
    ("oz-w02-fac-shelf", 3, 3, "Class A", make_fac_shelf),
    ("oz-w02-fac-drum", 2, 2, "Class A", make_fac_drum),
    ("oz-w02-fac-fork", 3, 2, "Class A", make_fac_fork),
    ("oz-w02-fac-pillar", 2, 3, "Class A", make_fac_pillar),
    ("oz-w02-fac-vent", 3, 2, "Class A", make_fac_vent),
    ("oz-w02-fac-cage", 3, 3, "Class A", make_fac_cage),
    ("oz-w02-fac-oil", 3, 2, "Class C (decal)", make_fac_oil),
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
    cell_w, cell_h = 312, 348
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b07 Abandoned Factory, Boiler & Parking Props (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(27, 32, 43, 255),
            outline=(62, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 59, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 45, 58, 255),
            outline=(94, 106, 130, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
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
