#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b07.

World: hunter_gate / Slug: hg01_association_guild_hq / Batch: hg01_b07
Title: 마력 공학 연구소·게이트 관측실 (10)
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

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-lab-osc (4x2 = 64x32, Class B)
# Multi-screen research desk displaying dimensional rift wave graphs.
# ---------------------------------------------------------------------------
def make_lab_osc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, nav = R["glass"], R["teal"], R["blue"], R["navy"]
    org, red, ink, asp = R["orange"], R["red"], R["ink"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 29, 61, 30, 2, asp[0])
    c.hline(6, 59, 31, asp[1])

    # Triple Monitor Hood & Rift Oscilloscope Bank (x=4..59, y=1..13)
    c.chamfer_rect(4, 1, 59, 13, 1, kur[0])
    # 4px deep 3/4 monitor hood top plane (y=2..5)
    c.rect(5, 2, 58, 4, ibu[5])
    c.hline(5, 58, 2, stl[4])
    c.rect(5, 2, 13, 4, cwh[4])
    c.rect(50, 2, 58, 4, cwh[3])
    c.hline(5, 58, 5, whi[6])

    # Screen 1 (Left, x=6..20, y=6..12): Dimensional Rift Frequency Waterfall
    c.rect(6, 6, 20, 12, ink[0])
    for gx in range(8, 20, 3):
        c.vline(gx, 6, 12, nav[1])
    for ix, bh in enumerate([2, 4, 5, 3, 6, 4, 2]):
        bx = 7 + ix * 2
        c.vline(bx, 12 - bh, 11, tel[4] if bh < 5 else gls[5])
        c.px(bx, 12 - bh, whi[6])

    # Screen 2 (Center Wide, x=22..41, y=6..12): Primary Rift Wave Interference Graph
    c.rect(22, 6, 41, 12, ink[0])
    c.hline(23, 40, 9, gls[2])
    c.vline(31, 6, 12, gls[1])
    wave_a = [9, 8, 7, 8, 10, 11, 9, 6, 7, 11, 12, 8, 6, 8, 10, 9, 8, 9]
    for i, wy in enumerate(wave_a):
        wx = 23 + i
        c.vline(wx, min(wy, 9), max(wy, 9), gls[5])
        c.px(wx, wy, whi[6] if wy <= 7 else blu[5])
    # Secondary red-shift spike overlay
    c.px(30, 7, org[5])
    c.px(31, 6, red[4])
    c.px(32, 8, org[4])

    # Screen 3 (Right, x=43..57, y=6..12): Portal Phase Torus & Alert Telemetry
    c.rect(43, 6, 57, 12, ink[0])
    c.ellipse_ring(48.0, 9.0, 3.5, 2.2, blu[4], steps=28)
    c.px(48, 9, whi[6])
    c.hline(53, 56, 7, tel[5])
    c.hline(53, 55, 9, org[4])
    c.hline(53, 56, 11, red[4])

    # Main 3/4 Lab Desk Body (x=2..61, y=13..29)
    c.chamfer_rect(2, 13, 61, 29, 1, kur[0])
    # 6px deep 3/4 Desk Worktop Plane (y=13..18)
    c.rect(3, 13, 60, 17, cwh[4])
    c.hline(3, 60, 13, stl[3])
    c.vline(3, 14, 17, whi[6])
    # Left oscilloscope rotary dial deck
    c.rect(6, 14, 17, 16, kur[1])
    for dx, col in [(8, gls[6]), (11, tel[5]), (14, org[5])]:
        c.rect(dx, 14, dx + 1, 15, stl[5])
        c.px(dx, 14, col)
    # Center dark-slate keyboard & glowing touchpad
    c.rect(22, 14, 37, 16, kur[2])
    c.hline(23, 35, 15, stl[5])
    c.rect(39, 14, 43, 16, gls[2])
    c.px(41, 15, gls[6])
    # Right crystal sample dock & probe notepad
    c.rect(47, 14, 52, 16, kur[2])
    c.rect(49, 13, 50, 15, gls[6])
    c.px(49, 13, whi[6])
    c.rect(54, 14, 58, 16, whi[5])
    c.hline(55, 57, 15, blu[3])

    # Crisp 1px front desk lip & overhang shadow
    c.hline(3, 60, 18, whi[6])
    c.hline(3, 60, 19, kur[1])

    # Front Elevation (y=20..28): Left Rack, Knee-Well, Right Instrument Drawer Bank
    # Left rack bay (x=3..18)
    c.rect(3, 20, 18, 27, cwh[3])
    c.vline(3, 20, 27, whi[5])
    c.rect(5, 21, 16, 25, kur[1])
    c.hline(6, 15, 22, gls[5])
    c.hline(6, 12, 24, tel[4])
    c.px(14, 24, org[5])

    # Center operator knee-well (x=19..44)
    c.rect(19, 20, 44, 27, kur[1])
    c.rect(20, 21, 43, 26, ink[0])
    c.hline(20, 43, 20, gls[5])  # ambient under-desk mana strip
    c.vline(25, 21, 25, stl[2])
    c.vline(38, 21, 25, stl[2])

    # Right white-steel drawer bank (x=45..60)
    c.rect(45, 20, 60, 27, cwh[2])
    c.hline(46, 59, 23, stl[2])
    c.hline(50, 55, 21, stl[5])
    c.hline(50, 55, 25, stl[5])

    # Brushed steel plinth (y=28)
    c.hline(3, 60, 28, stl[3])
    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-lab-sph (3x3 = 48x48, Class A)
# Armored magnetic containment ring suspending a pulsing blue rift orb.
# ---------------------------------------------------------------------------
def make_lab_sph() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, nav = R["glass"], R["teal"], R["blue"], R["navy"]
    org, asp = R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(6, 43, 43, 46, 4, asp[0])
    c.hline(10, 39, 47, asp[1])

    # --- 1) Heavy Octagonal Containment Pedestal (x=6..41, y=32..45) ---
    c.chamfer_rect(6, 32, 41, 45, 4, kur[0])
    # 3/4 Top Platform of Pedestal (y=33..38)
    c.chamfer_rect(7, 33, 40, 38, 3, stl[4])
    c.chamfer_rect(9, 34, 38, 37, 2, cwh[4])
    # Recessed lower magnetic emitter well under the sphere
    c.ellipse(23.5, 35.5, 9.0, 2.2, kur[1])
    c.ellipse_ring(23.5, 35.5, 7.5, 1.6, gls[5], steps=48)
    c.hline(19, 28, 35, whi[6])
    # Front lip & elevation of pedestal (y=38..44)
    c.hline(9, 38, 38, whi[6])
    c.hline(8, 39, 39, kur[1])
    c.rect(8, 40, 39, 44, kur[2])
    # Hazard amber chevrons on left & right base panels
    for hx in (10, 13, 33, 36):
        c.vline(hx, 41, 43, org[4])
        c.px(hx, 41, org[5])
    # Central power core readout on front face
    c.rect(19, 40, 28, 43, kur[0])
    c.hline(20, 27, 41, gls[6])
    c.hline(21, 26, 42, tel[4])

    # --- 2) Outer Armored Magnetic Containment Gimbal Ring (cx=23.5, cy=18.5) ---
    # Thick armored ring forged from brushed titanium & white ceramic plates
    for r_step, col in [
        (17.5, kur[0]),
        (16.6, kur[2]),
        (15.6, stl[4]),
        (14.6, cwh[4]),
        (13.6, kur[1]),
    ]:
        c.ellipse_ring(23.5, 18.5, r_step, r_step * 0.94, col, steps=160)

    # Clear out inner cavity cleanly so ring thickness is crisp 4px
    for y in range(4, 33):
        for x in range(8, 40):
            dx = (x - 23.5) / 13.0
            dy = (y - 18.5) / 12.2
            if dx * dx + dy * dy < 1.0:
                c.px(x, y, None)

    # Re-anchor pedestal connection struts (x=13..16 & x=31..34, y=30..35)
    for sx0 in (12, 32):
        c.rect(sx0, 30, sx0 + 3, 34, kur[0])
        c.rect(sx0 + 1, 30, sx0 + 2, 34, stl[4])

    # Top-left highlight arc on outer containment ring
    for ang_deg in range(195, 295, 3):
        rad = math.radians(ang_deg)
        rx = int(round(23.5 + 15.2 * math.cos(rad)))
        ry = int(round(18.5 + 14.3 * math.sin(rad)))
        c.px(rx, ry, whi[6])

    # 4 Magnetic Emitter Shoes at N, S, W, E poles pointing inward
    # Top emitter shoe (x=20..27, y=3..8)
    c.rect(20, 2, 27, 8, kur[0])
    c.rect(21, 3, 26, 5, cwh[5])
    c.rect(22, 6, 25, 8, stl[3])
    c.hline(22, 25, 8, gls[6])
    # Bottom emitter shoe (x=21..26, y=29..34)
    c.rect(21, 29, 26, 33, kur[1])
    c.hline(22, 25, 29, gls[6])
    # West & East emitter shoes
    c.rect(6, 16, 12, 21, kur[0])
    c.rect(7, 17, 10, 20, cwh[4])
    c.vline(12, 17, 20, gls[6])
    c.rect(35, 16, 41, 21, kur[0])
    c.rect(37, 17, 40, 20, cwh[3])
    c.vline(35, 17, 20, gls[6])

    # --- 3) Pulsing Dimensional Blue Rift Orb & Plasma Tethers (cx=23.5, cy=18.5) ---
    # Magnetic plasma tethers from N/S/E/W shoes to orb
    c.vline(23, 9, 11, gls[5])
    c.vline(24, 9, 11, blu[4])
    c.vline(23, 26, 28, gls[5])
    c.hline(13, 15, 18, gls[5])
    c.hline(13, 15, 19, tel[4])
    c.hline(32, 34, 18, gls[5])

    # Layered Rift Orb
    c.ellipse(23.5, 18.5, 7.6, 7.4, nav[1])
    c.ellipse(23.5, 18.5, 6.6, 6.4, blu[2])
    c.ellipse(23.2, 18.2, 5.3, 5.1, blu[4])
    c.ellipse(22.8, 17.8, 3.8, 3.6, gls[5])
    c.ellipse(22.3, 17.3, 2.2, 2.0, whi[6])
    # Swirling dimensional rift crack filaments across sphere
    c.line(18, 21, 28, 15, gls[6])
    c.line(20, 14, 27, 22, tel[5])
    c.px(21, 16, whi[6])
    c.px(22, 16, whi[6])
    # Orbiting energy ring around rift core
    c.ellipse_ring(23.5, 18.5, 9.5, 3.0, gls[5], steps=48)
    c.px(15, 19, whi[6])
    c.px(32, 18, whi[6])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-lab-anl (3x2 = 48x32, Class B)
# White-and-steel lab analyzer scanning a glowing blue crystal sample.
# ---------------------------------------------------------------------------
def make_lab_anl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, org, ink, asp = R["glass"], R["teal"], R["blue"], R["orange"], R["ink"], R["asphalt"]

    # Ground shadow
    c.chamfer_rect(4, 29, 45, 30, 2, asp[0])
    c.hline(6, 43, 31, asp[1])

    # --- 1) Main White-and-Steel Lab Benchtop Chassis (x=2..45, y=10..29) ---
    c.chamfer_rect(2, 10, 45, 29, 1, kur[0])
    # 3/4 Top Work Deck (y=11..17)
    c.rect(3, 11, 44, 16, cwh[4])
    c.hline(3, 44, 11, stl[4])
    c.vline(3, 11, 16, whi[6])
    c.hline(3, 44, 17, whi[6])
    c.hline(3, 44, 18, kur[1])

    # --- 2) Left Raised Laser Crystal Scanning Hood (x=4..23, y=2..17) ---
    c.chamfer_rect(4, 2, 23, 17, 1, kur[0])
    # 5px deep 3/4 top cap of scanner chamber (y=3..7)
    c.rect(5, 3, 22, 6, cwh[5])
    c.hline(5, 22, 3, cwh[3])
    c.rect(10, 4, 17, 5, stl[3])
    c.hline(11, 16, 4, gls[6])  # top laser emitter bar
    c.hline(5, 22, 7, whi[6])
    # Recessed Dark-Glass Scanning Chamber Window (x=6..21, y=8..16)
    c.rect(6, 8, 21, 16, ink[0])
    c.frame(6, 8, 21, 16, stl[3])
    # Rotary steel chuck at bottom of chamber
    c.rect(10, 15, 17, 16, stl[4])
    # Faceted glowing blue mana crystal sample (x=11..16, y=10..14)
    c.line(13, 10, 11, 13, blu[4])
    c.line(14, 10, 16, 13, blu[3])
    c.rect(12, 11, 15, 14, blu[4])
    c.vline(13, 10, 14, gls[6])
    c.px(13, 11, whi[6])
    c.px(14, 12, gls[5])
    # Vertical cyan laser beam & horizontal scan line hitting crystal
    c.vline(13, 8, 10, tel[5])
    c.hline(8, 19, 12, tel[4])
    c.px(13, 12, whi[6])
    # Diagonal chamber glass glint
    c.line(7, 10, 9, 8, gls[4])

    # --- 3) Right Analytical Console Screen & Vial Rack (x=25..43, y=5..16) ---
    # Raised angled spectrometer screen housing (x=25..42, y=5..12)
    c.rect(25, 5, 42, 12, kur[0])
    c.rect(26, 6, 41, 7, ibu[5])
    c.hline(26, 41, 7, whi[5])
    c.rect(26, 8, 41, 11, ink[0])
    # Purity spectrum peaks
    c.hline(27, 40, 11, gls[2])
    for px_x, pk_y in [(29, 9), (32, 8), (35, 10), (38, 9)]:
        c.vline(px_x, pk_y, 11, gls[5] if pk_y > 8 else whi[6])
    c.px(39, 9, org[5])

    # Keypad & 3 micro-vial slots on right worktop (y=13..16)
    c.rect(26, 13, 34, 16, kur[2])
    for kx in (27, 29, 31, 33):
        c.px(kx, 14, stl[5])
        c.px(kx, 15, gls[5] if kx == 27 else stl[4])
    c.rect(36, 13, 42, 16, stl[2])
    for vx, vcol in [(37, gls[6]), (39, blu[5]), (41, tel[5])]:
        c.vline(vx, 13, 15, vcol)
        c.px(vx, 13, whi[6])

    # --- 4) Front Vertical Elevation of Lab Analyzer (y=19..28) ---
    c.rect(3, 19, 44, 27, cwh[3])
    c.vline(3, 19, 27, whi[5])
    c.vline(24, 19, 27, stl[2])
    # Left front chamber latch & hazard badge
    c.rect(8, 20, 19, 25, stl[2])
    c.rect(9, 21, 18, 24, kur[1])
    c.hline(10, 17, 22, gls[5])
    c.rect(5, 21, 6, 23, org[4])
    # Right front ventilation louvers & power LED
    for vy in (21, 23, 25):
        c.hline(27, 39, vy, stl[2])
    c.rect(41, 21, 42, 22, tel[5])
    c.hline(3, 44, 28, kur[1])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-lab-srv (2x3 = 32x48, Class A)
# Tall dark server cabinet blinking with orderly cyan status LEDs.
# ---------------------------------------------------------------------------
def make_lab_srv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, org, ink, asp = R["glass"], R["teal"], R["blue"], R["orange"], R["ink"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 44, 29, 46, 2, asp[0])
    c.hline(6, 28, 47, asp[1])

    # Main 3/4 Tall Server Rack Chassis (x=3..28, y=2..45)
    c.chamfer_rect(3, 2, 28, 45, 1, kur[0])

    # 7px deep 3/4 Roof Plane of Cabinet (y=3..9)
    c.rect(4, 3, 27, 8, kur[3])
    c.hline(4, 27, 3, kur[4])
    c.vline(4, 3, 8, stl[4])
    # Twin roof exhaust fan grilles & rear cable bus port
    c.rect(7, 4, 14, 7, kur[1])
    c.hline(8, 13, 5, stl[3])
    c.hline(8, 13, 6, kur[0])
    c.rect(17, 4, 24, 7, kur[1])
    c.hline(18, 23, 5, stl[3])
    c.hline(19, 22, 4, gls[5])  # top fiber-optic trunk glow
    # Crisp 1px front roof bevel (y=9) & shadow (y=10)
    c.hline(4, 27, 9, stl[5])
    c.hline(4, 27, 10, kur[0])

    # Front Armored Side Uprights (x=4..5 & x=26..27, y=11..43)
    c.rect(4, 11, 5, 43, kur[3])
    c.vline(4, 11, 43, stl[4])
    c.rect(26, 11, 27, 43, kur[2])
    # Glowing vertical cyan mana-cooling busbar on left inner rail (x=6)
    c.vline(6, 12, 41, gls[3])
    for ly in range(13, 41, 4):
        c.px(6, ly, gls[6])

    # Recessed Dark Glass & Mesh Server Bay Interior (x=7..25, y=11..42)
    c.rect(7, 11, 25, 42, ink[0])

    # 7 Stacked 1U/2U Mana-Computation Blade Units
    for idx, sy in enumerate(range(12, 40, 4)):
        c.rect(8, sy, 24, sy + 2, kur[2])
        c.hline(8, 24, sy, stl[2])
        # Drive bay slots on left
        for dx in (9, 11, 13):
            c.vline(dx, sy + 1, sy + 2, kur[0])
        # Orderly blinking cyan / teal / white status LEDs
        c.px(16, sy + 1, whi[6] if idx % 2 == 0 else gls[6])
        c.px(18, sy + 1, gls[5])
        c.px(20, sy + 1, tel[5])
        c.px(22, sy + 1, org[5] if idx == 4 else gls[6])
        # Blade telemetry bar on row 2
        if idx == 2:
            c.hline(15, 23, sy + 2, blu[4])
            c.px(19, sy + 2, whi[6])

    # Subtle diagonal smoked-glass door specular highlight
    c.line(9, 16, 14, 11, gls[4])
    c.line(10, 26, 19, 17, gls[3])
    # Door handle latch on right rail (x=24..25, y=24..28)
    c.rect(24, 24, 25, 28, ibu[6])
    c.px(24, 26, tel[5])

    # Heavy Leveling Plinth & Feet (y=43..45)
    c.hline(4, 27, 43, stl[3])
    c.rect(5, 44, 8, 45, kur[1])
    c.rect(23, 44, 26, 45, kur[1])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-lab-tub (2x3 = 32x48, Class A)
# Illuminated glass stasis cylinder holding a preserved glowing specimen.
# ---------------------------------------------------------------------------
def make_lab_tub() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, pnk, org, asp = R["glass"], R["teal"], R["blue"], R["pink"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.0, 44.5, 12.0, 2.8, asp[0])
    c.hline(7, 25, 47, asp[1])

    # --- 1) Top Armored Cylinder Cap (x=5..26, y=2..11) ---
    c.chamfer_rect(5, 3, 26, 11, 3, kur[0])
    # 3/4 Elliptical Top Dome & Coolant Manifold (y=2..7)
    c.ellipse(15.5, 5.5, 9.5, 3.2, cwh[4])
    c.ellipse(15.5, 5.0, 6.5, 2.0, stl[4])
    c.rect(13, 2, 18, 4, kur[2])
    c.hline(14, 17, 2, ibu[6])
    c.px(15, 3, gls[6])
    # Top cap rim & downlight ring (y=8..10)
    c.hline(6, 25, 8, whi[6])
    c.hline(6, 25, 9, stl[3])
    c.hline(7, 24, 10, gls[6])

    # --- 2) Illuminated Glass Stasis Cylinder (x=6..25, y=11..35) ---
    c.vline(6, 11, 35, kur[1])
    c.vline(25, 11, 35, kur[1])
    # Vertical cylindrical fluid shading (left->center->right)
    for x in range(7, 25):
        dist = abs(x - 15.0)
        if dist > 7.0:
            col = tel[1]
        elif dist > 4.5:
            col = tel[2]
        elif dist > 2.0:
            col = gls[4]
        else:
            col = gls[5]
        c.vline(x, 11, 35, col)

    # Top meniscus ellipse of stasis fluid (y=11..13)
    c.ellipse_ring(15.5, 12.0, 8.2, 1.4, gls[6], steps=36)

    # Preserved Glowing Mana-Beast Core Specimen suspended in center (y=16..29)
    # Upper nutrient tether tube
    c.vline(15, 12, 16, stl[2])
    c.vline(16, 12, 16, gls[3])
    # Specimen carapace & glowing arcane core (curled horned mana-larva / core)
    c.ellipse(15.5, 21.5, 4.4, 5.2, pnk[1])
    c.ellipse(15.2, 21.0, 3.4, 4.0, pnk[3])
    c.ellipse(14.8, 20.2, 2.0, 2.3, pnk[5])
    c.rect(14, 19, 15, 20, whi[6])  # radiant specimen core nucleus
    # Bioluminescent tendrils & spines below specimen
    c.line(13, 25, 12, 29, pnk[2])
    c.line(15, 26, 15, 30, pnk[4])
    c.line(18, 25, 19, 28, pnk[2])
    c.px(13, 17, whi[5])  # tiny horn/eye glint
    c.px(17, 18, gls[6])

    # Rising stasis oxygen/mana bubbles
    for bx, by in [(10, 15), (11, 24), (20, 17), (19, 29), (12, 32)]:
        c.px(bx, by, whi[6])

    # Crisp Cylindrical Glass Specular Highlight Bars (left-front x=8..9, right rim x=23)
    c.vline(8, 12, 34, gls[6])
    c.vline(9, 13, 28, whi[6])
    c.vline(23, 13, 33, tel[3])

    # --- 3) Heavy Base Pedestal & Bio-Telemetry Console (x=4..27, y=34..45) ---
    c.chamfer_rect(4, 34, 27, 45, 3, kur[0])
    # 3/4 Upper Ring Collar around tube base (y=34..37)
    c.hline(7, 24, 34, gls[6])
    c.chamfer_rect(5, 35, 26, 37, 2, cwh[4])
    c.hline(6, 25, 37, whi[6])
    # Front vertical pedestal housing (y=38..44)
    c.rect(5, 38, 26, 44, kur[2])
    c.rect(6, 39, 10, 43, cwh[3])
    c.rect(21, 39, 25, 43, cwh[2])
    # Front digital bio-status monitor inset (x=11..20, y=39..43)
    c.rect(11, 39, 20, 43, kur[0])
    c.hline(12, 17, 40, tel[5])
    c.hline(12, 15, 42, gls[6])
    c.px(19, 40, org[5])
    c.px(19, 42, whi[6])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-lab-shd (4x3 = 64x48, Class A)
# Reinforced steel-framed transparent blast partition with warning trim.
# ---------------------------------------------------------------------------
def make_lab_shd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, org, asp = R["glass"], R["teal"], R["blue"], R["orange"], R["asphalt"]

    # Ground contact shadow under wide outrigger feet & bulkhead
    c.rect(3, 44, 61, 46, asp[0])
    c.hline(5, 59, 47, asp[1])

    # Heavy Outrigger Stabilizer Feet (Left x=3..12, Center x=27..36, Right x=51..60, y=39..45)
    for fx0 in (3, 27, 51):
        c.chamfer_rect(fx0, 39, fx0 + 9, 45, 1, kur[0])
        c.rect(fx0 + 1, 40, fx0 + 8, 42, stl[4])
        c.hline(fx0 + 1, fx0 + 8, 42, whi[5])
        c.rect(fx0 + 1, 43, fx0 + 8, 44, kur[2])

    # Main Reinforced Blast Partition Frame (x=2..61, y=3..41)
    c.chamfer_rect(2, 3, 61, 41, 1, kur[0])

    # 6px deep 3/4 Top Armored Header Beam (y=4..9)
    c.rect(3, 4, 60, 8, ibu[5])
    c.hline(3, 60, 4, stl[3])
    c.rect(3, 4, 11, 8, cwh[4])
    c.rect(52, 4, 60, 8, cwh[3])
    # Top clamping bolts & status bar
    for bx in (15, 23, 40, 48):
        c.rect(bx, 5, bx + 1, 6, kur[2])
    c.rect(28, 5, 35, 7, kur[1])
    c.hline(29, 34, 6, gls[6])
    c.hline(3, 60, 9, whi[6])

    # Thick Vertical Steel End Pillars & Center Mullion
    c.rect(3, 10, 7, 40, stl[3])
    c.vline(3, 10, 40, stl[5])
    c.rect(56, 10, 60, 40, stl[2])
    c.rect(30, 10, 33, 33, stl[3])
    c.vline(31, 10, 33, ibu[6])

    # --- Twin Reinforced Mana-Shield Ballistic Glass Panes (y=10..32) ---
    for px0, px1 in ((8, 29), (34, 55)):
        c.rect(px0, 10, px1, 32, gls[1])
        c.frame(px0, 10, px1, 32, kur[1])
        c.hline(px0 + 1, px1 - 1, 11, gls[3])
        # Etched cyan mana-warding grid lines & corner reticles
        for gx in range(px0 + 5, px1 - 2, 6):
            c.vline(gx, 12, 30, gls[2])
        for gy in (16, 22, 28):
            c.hline(px0 + 2, px1 - 2, gy, gls[2])
        # Glowing cyan mana-barrier corner nodes
        for cx_p, cy_p in [(px0 + 2, 12), (px1 - 2, 12), (px0 + 2, 30), (px1 - 2, 30)]:
            c.px(cx_p, cy_p, tel[5])
        # Crisp diagonal ballistic glass reflections
        c.line(px0 + 3, 21, px0 + 11, 13, gls[5])
        c.line(px0 + 4, 21, px0 + 12, 13, whi[6])
        c.line(px0 + 9, 28, px0 + 18, 19, gls[4])

    # --- Lower Bulkhead Steel Kick-Wall & Hazard Warning Trim (y=33..40) ---
    c.hline(8, 55, 33, whi[5])
    # Bold diagonal amber-and-kuro warning stripe band (y=34..37)
    c.rect(8, 34, 55, 37, kur[1])
    for x in range(8, 56):
        for y in range(34, 38):
            if ((x + y) // 3) % 2 == 0:
                c.px(x, y, org[4] if y > 34 else org[5])
    # Bottom armored sill (y=38..40)
    c.rect(8, 38, 55, 40, stl[3])
    c.hline(8, 55, 40, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-lab-drn (2x2 = 32x32, Class C)
# Compact metallic landing pad charging a sleek white quad-rotor drone.
# ---------------------------------------------------------------------------
def make_lab_drn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, org, asp = R["glass"], R["teal"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 28, 29, 30, 4, asp[0])
    c.hline(7, 25, 31, asp[1])

    # --- 1) Octagonal Metallic Inductive Charging Pad (x=2..29, y=12..29) ---
    c.chamfer_rect(2, 12, 29, 29, 5, kur[0])
    # 3/4 Top Pad Surface (y=13..25)
    c.chamfer_rect(3, 13, 28, 25, 4, stl[3])
    c.chamfer_rect(5, 14, 26, 24, 3, kur[2])
    # Glowing cyan inductive charging ring on deck
    c.ellipse_ring(15.5, 19.0, 7.5, 3.8, gls[5], steps=48)
    c.hline(12, 19, 23, gls[6])
    # 4 corner landing beacon LEDs
    c.px(6, 15, org[5])
    c.px(25, 15, org[5])
    c.px(6, 23, tel[5])
    c.px(25, 23, tel[5])
    # Front beveled pad lip & plinth (y=26..28)
    c.hline(6, 25, 26, ibu[6])
    c.hline(7, 24, 27, stl[2])
    c.hline(12, 19, 27, tel[5])  # front charge status bar
    c.hline(7, 24, 28, kur[1])

    # --- 2) Sleek White Quad-Rotor Observation Drone (perched at y=4..22) ---
    # 4 Circular Rotor Shrouds & Blades (NW, NE, SW, SE in 3/4 perspective)
    rotors = [
        (7.5, 8.5, 4.2, 2.5),
        (23.5, 8.5, 4.2, 2.5),
        (6.5, 17.5, 4.4, 2.7),
        (24.5, 17.5, 4.4, 2.7),
    ]
    # Diagonal carbon-kuro rotor arms connecting center pod to 4 rotors
    c.line(15, 13, 8, 9, kur[1])
    c.line(16, 13, 23, 9, kur[1])
    c.line(15, 14, 7, 17, kur[1])
    c.line(16, 14, 24, 17, kur[1])

    for rcx, rcy, rrx, rry in rotors:
        c.ellipse(rcx, rcy, rrx, rry, kur[1])
        c.ellipse_ring(rcx, rcy, rrx, rry, stl[5], steps=32)
        # Crisp twin rotor blades & silver hub
        c.hline(int(rcx - rrx + 1), int(rcx + rrx - 1), int(rcy), ibu[6])
        c.px(int(rcx), int(rcy), whi[6])

    # Landing skids under drone fuselage
    c.vline(12, 17, 20, kur[0])
    c.vline(19, 17, 20, kur[0])
    c.hline(11, 13, 20, stl[4])
    c.hline(18, 20, 20, stl[4])

    # Sculpted Porcelain-White Central Drone Fuselage Pod (x=11..20, y=9..18)
    c.chamfer_rect(11, 9, 20, 18, 2, kur[0])
    # 3/4 sunlit white carapace top (y=10..14)
    c.chamfer_rect(12, 10, 19, 14, 1, cwh[5])
    c.hline(13, 18, 10, whi[6])
    c.hline(14, 17, 12, gls[6])  # top GPS / mana-link strip
    # Front gimbal camera nose (y=15..17)
    c.rect(12, 15, 19, 17, cwh[3])
    c.rect(14, 15, 17, 17, kur[1])
    c.rect(15, 16, 16, 17, gls[6])  # glowing cyan optical lens
    c.px(15, 16, whi[6])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-lab-brd (3x3 = 48x48, Class A)
# Illuminated glass research board scribbled with cyan equations.
# ---------------------------------------------------------------------------
def make_lab_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, org, red, asp = R["glass"], R["teal"], R["blue"], R["orange"], R["red"], R["asphalt"]

    # Ground contact shadow under rolling caster legs
    c.rect(4, 44, 43, 46, asp[0])

    # --- 1) Rolling Brushed-Steel Stand & Outrigger Feet (y=34..45) ---
    # Left & Right 3/4 T-base caster legs
    for lx in (6, 39):
        c.rect(lx - 2, 40, lx + 3, 43, kur[0])
        c.hline(lx - 1, lx + 2, 41, stl[5])
        c.rect(lx - 2, 44, lx - 1, 45, kur[2])
        c.rect(lx + 2, 44, lx + 3, 45, kur[2])
        c.rect(lx, 34, lx + 1, 40, stl[4])
    # Lower structural crossbar & marker tray (y=34..36, y=39)
    c.hline(8, 39, 39, stl[3])
    c.hline(8, 39, 40, kur[1])

    # --- 2) Edge-Lit Glass Research Board Frame (x=4..43, y=3..35) ---
    c.chamfer_rect(4, 3, 43, 35, 1, kur[0])
    # 3/4 Top Aluminum Light-Bar Frame (y=4..7)
    c.rect(5, 4, 42, 6, cwh[4])
    c.hline(5, 42, 4, stl[4])
    c.hline(5, 42, 7, whi[6])
    # Side vertical aluminum rails
    c.rect(5, 8, 6, 34, stl[4])
    c.rect(41, 8, 42, 34, stl[3])

    # Deep Sapphire Edge-Lit Glass Surface (x=7..40, y=8..32)
    c.rect(7, 8, 40, 32, gls[0])
    c.frame(7, 8, 40, 32, gls[5])  # glowing cyan LED edge-light border!
    c.hline(8, 39, 8, whi[6])

    # --- 3) Scribbled Cyan Dimensional Equations & Rift Diagrams ---
    # Left: Dimensional Portal Torus & Coordinate Axes (x=10..22, y=11..22)
    c.vline(11, 11, 21, gls[3])
    c.hline(10, 21, 20, gls[3])
    c.ellipse_ring(16.0, 15.5, 4.2, 3.0, gls[6], steps=32)
    c.px(16, 15, whi[6])
    c.line(16, 15, 20, 12, tel[5])  # vector arrow

    # Top-Right: Glowing Cyan Integral & Matrix Equations (x=24..38, y=11..19)
    # Integral sign + wave terms
    c.vline(25, 12, 16, whi[6])
    c.px(26, 11, whi[6])
    c.px(24, 17, whi[6])
    c.hline(28, 32, 13, gls[6])
    c.hline(28, 31, 15, tel[5])
    c.px(34, 14, whi[6])
    c.hline(36, 38, 13, gls[6])
    c.hline(36, 38, 15, gls[5])

    # Lower-Left: Scribbled Wave Decay FormulaRows (y=24..30)
    c.hline(10, 16, 24, gls[6])
    c.px(18, 24, whi[6])
    c.hline(20, 26, 24, tel[5])
    c.hline(10, 14, 27, gls[5])
    c.hline(16, 23, 27, blu[5])
    c.hline(11, 21, 30, gls[4])

    # Lower-Right: Pinned Amber & Red Sticky Notes + Connecting Arrow
    c.line(23, 17, 29, 23, tel[5])
    c.rect(30, 22, 34, 26, org[5])
    c.hline(31, 33, 24, kur[1])
    c.rect(35, 25, 38, 29, red[4])
    c.px(36, 26, whi[6])

    # Subtle diagonal glass sheen
    c.line(9, 14, 13, 10, gls[3])

    # Marker Tray Shelf along bottom of board (y=33..35)
    c.rect(5, 33, 42, 35, cwh[4])
    c.hline(5, 42, 33, whi[6])
    # Glowing cyan/red stylus pens resting on tray
    c.hline(13, 17, 33, gls[6])
    c.hline(20, 23, 33, red[4])
    c.rect(28, 32, 31, 33, kur[2])  # board eraser

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-lab-box (3x2 = 48x32, Class C)
# Heavy shielded yellow-and-black containment chest with digital lock.
# ---------------------------------------------------------------------------
def make_lab_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi = R["white"]
    gls, tel, org, red, asp = R["glass"], R["teal"], R["orange"], R["red"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 28, 45, 30, 2, asp[0])
    c.hline(6, 43, 31, asp[1])

    # Main Heavy Shielded Containment Chest (x=3..44, y=6..29)
    c.chamfer_rect(3, 6, 44, 29, 2, kur[0])

    # --- 1) 10px Deep 3/4 Armored Lid Top Plane (y=7..16) ---
    # Yellow-amber shielded top shell (`orange[4..5]`) with heavy kuro corner bumpers
    c.chamfer_rect(4, 7, 43, 16, 1, org[4])
    c.hline(5, 42, 7, org[5])
    c.vline(4, 8, 15, org[5])

    # Heavy matte-kuro armored corner bumpers on top plane
    for bx0, bx1 in ((4, 9), (38, 43)):
        c.rect(bx0, 7, bx1, 10, kur[2])
        c.rect(bx0, 13, bx1, 16, kur[2])
        c.px(bx0 + 1, 8, stl[5])
        c.px(bx0 + 1, 14, stl[5])

    # Structural top lid reinforcement ribs & glowing core window slit (x=12..35, y=9..14)
    c.rect(12, 9, 35, 14, kur[1])
    for rx in (15, 19, 28, 32):
        c.vline(rx, 9, 14, stl[3])
    # Thick shielded sapphire viewing port in center of lid showing stored mana core!
    c.rect(21, 10, 26, 13, gls[1])
    c.rect(22, 11, 25, 12, gls[6])
    c.px(23, 11, whi[6])

    # Crisp 1px Front Lid Lip (y=16) &Lid Seam Shadow (y=17)
    c.hline(5, 42, 16, org[5])
    c.hline(4, 43, 17, kur[0])

    # --- 2) Front Vertical Elevation: Hazard Stripes, Latches & Digital Lock (y=18..28) ---
    c.rect(4, 18, 43, 27, org[3])
    # Heavy kuro end armor columns & side carry handles
    c.rect(4, 18, 9, 27, kur[2])
    c.vline(4, 18, 27, kur[3])
    c.rect(5, 21, 8, 23, stl[4])
    c.rect(38, 18, 43, 27, kur[1])
    c.rect(39, 21, 42, 23, stl[3])

    # Diagonal black-and-amber hazard stripe bands on front panels (x=10..17 & x=30..37)
    for sx0, sx1 in ((10, 17), (30, 37)):
        for x in range(sx0, sx1 + 1):
            for y in range(19, 26):
                if ((x + y) // 2) % 2 == 0:
                    c.px(x, y, kur[1])
                else:
                    c.px(x, y, org[4])

    # Twin heavy steel compression latches (x=13..14 & x=33..34, y=16..20)
    for lx in (13, 33):
        c.rect(lx, 16, lx + 1, 20, ibu[6])
        c.px(lx, 16, whi[6])

    # Central Digital Biometric Lock & Status Panel (x=18..29, y=18..26)
    c.rect(18, 18, 29, 26, kur[0])
    c.frame(18, 18, 29, 26, stl[3])
    # Glowing cyan digital code readout + red armed lock LED
    c.rect(20, 19, 25, 21, gls[1])
    c.hline(20, 24, 20, gls[6])
    c.px(27, 20, red[4])
    c.px(27, 23, tel[5])
    # Keypad dots
    for kx in (20, 22, 24):
        c.px(kx, 23, stl[5])
        c.px(kx, 24, stl[4])

    # Heavy shock-absorbing skid feet (y=28..29)
    c.hline(4, 43, 28, kur[1])
    c.rect(6, 28, 12, 29, kur[2])
    c.rect(35, 28, 41, 29, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-lab-cbl (3x2 = 48x32, Class D, decal=true)
# Flat modular floor cable-channel panel decal (low-contrast walkable surface).
# ---------------------------------------------------------------------------
def make_lab_cbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar, lan, pav = R["tarmac"], R["lane"], R["pavement"]
    gls, cha = R["glass"], R["cha"]

    # Flat modular floor cable-duct plates (x=1..46, y=4..27)
    c.chamfer_rect(1, 4, 46, 27, 2, tar[0])
    c.chamfer_rect(2, 5, 45, 26, 1, tar[2])

    # Outer brushed-slate floor deck flanges (top y=5..9, bottom y=22..26)
    c.rect(3, 5, 44, 9, tar[4])
    c.hline(3, 44, 5, lan[1])
    c.rect(3, 22, 44, 26, tar[3])
    c.hline(3, 44, 26, tar[1])

    # 3 Modular 14px Plate Seams & Flush Corner Hex Bolts
    for sx in (16, 31):
        c.vline(sx, 5, 26, tar[1])
        c.vline(sx + 1, 5, 26, tar[4])
    for bx in (5, 14, 18, 29, 33, 42):
        c.px(bx, 7, pav[2])
        c.px(bx, 24, pav[2])

    # Central Recessed Cable-Channel Cover Trench (y=10..21)
    c.rect(2, 10, 45, 21, tar[1])
    # Muted hazard-ochre safety edge strips (calm contrast so characters pop!)
    c.hline(3, 44, 11, cha[5])
    c.hline(3, 44, 20, cha[4])
    for x in range(3, 45):
        if (x // 3) % 2 == 0:
            c.px(x, 11, tar[1])
            c.px(x, 20, tar[1])

    # Ribbed dark-metal cable cover center with faint fiber-optic inspection slits
    c.rect(3, 12, 44, 19, tar[2])
    for gy in (13, 15, 18):
        c.hline(4, 43, gy, tar[3])
    # Subtle recessed cyan mana-conduit slit windows per module
    for wx in (8, 22, 36):
        c.hline(wx, wx + 4, 16, gls[3])
        c.px(wx + 2, 16, gls[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-lab-osc", 4, 2, "Class B", make_lab_osc),
    ("hg-w01-lab-sph", 3, 3, "Class A", make_lab_sph),
    ("hg-w01-lab-anl", 3, 2, "Class B", make_lab_anl),
    ("hg-w01-lab-srv", 2, 3, "Class A", make_lab_srv),
    ("hg-w01-lab-tub", 2, 3, "Class A", make_lab_tub),
    ("hg-w01-lab-shd", 4, 3, "Class A", make_lab_shd),
    ("hg-w01-lab-drn", 2, 2, "Class C", make_lab_drn),
    ("hg-w01-lab-brd", 3, 3, "Class A", make_lab_brd),
    ("hg-w01-lab-box", 3, 2, "Class C", make_lab_box),
    ("hg-w01-lab-cbl", 3, 2, "Class D (decal)", make_lab_cbl),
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
        "HG01 Hunter Association & Guild HQ - Batch hg01_b07 Mana Engineering Lab (4x QA + 1x | hunter-gate.json)",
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
