#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b05.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b05
Title: 우주 공항 터미널·게이트·탑승 라운지 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
# 1. sf-w03-apt-check (4x2 = 64x32, Class A)
# Clean white-and-cyan spaceport check-in desk with baggage belt and overhead monitor.
# ---------------------------------------------------------------------------
def make_apt_check() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Overhead widescreen check-in monitor gantry (x=6..38, y=1..10)
    for sx in (11, 33):
        c.vline(sx, 7, 10, stl[5])
        c.vline(sx + 1, 7, 10, stl[2])
    # Top 3/4 bevel of overhead monitor bar
    c.hline(8, 36, 1, stl[5])
    c.hline(7, 37, 2, whi[5])
    c.rect(6, 3, 38, 7, stl[1])
    c.px(6, 7, None)
    c.px(38, 7, None)
    # Screen face
    c.rect(7, 3, 37, 6, gls[0])
    c.rect(8, 4, 13, 5, tel[4])
    c.px(9, 4, whi[6])
    c.px(11, 5, gls[6])
    for tx in (16, 18, 20, 23, 25, 27, 29):
        c.px(tx, 4, whi[6])
    c.hline(16, 28, 5, gls[4])
    # Green OPEN status pill on overhead screen
    c.rect(32, 4, 35, 5, grn[4])
    c.px(33, 4, grn[5])

    # Main curved check-in desk (x=2..43, y=10..29)
    # Rounded 3/4 top deck (y=10..17 -> 8px deep counter top)
    c.hline(5, 42, 10, cwh[0])
    c.rect(4, 11, 42, 17, whi[5])
    c.rect(3, 12, 4, 16, whi[5])
    c.vline(2, 13, 16, cwh[1])
    c.px(3, 11, cwh[0])
    c.px(3, 17, cwh[1])
    c.vline(43, 11, 17, cwh[0])
    # Top-left sunlit counter bevel & right-side subtle cool shading
    c.hline(5, 36, 11, whi[6])
    c.vline(4, 12, 16, whi[6])
    c.rect(36, 11, 42, 16, cwh[4])
    c.hline(4, 42, 17, whi[6])  # crisp front lip highlight

    # Biometric passport/ID glass scanner pad on counter top (x=10..17, y=12..15)
    c.rect(10, 12, 17, 15, gls[1])
    c.rect(11, 13, 16, 14, gls[3])
    c.hline(11, 16, 13, tel[5])  # active cyan scan beam
    c.px(16, 15, grn[5])

    # Agent angled terminal monitor (x=21..30, y=9..14)
    c.rect(21, 9, 30, 13, stl[2])
    c.hline(22, 29, 9, whi[6])
    c.rect(22, 10, 29, 12, stl[5])
    c.hline(23, 28, 11, gls[5])  # cyan logo strip on monitor back
    c.rect(24, 13, 27, 14, stl[3])
    c.hline(22, 29, 14, cwh[3])

    # Boarding pass printer & emerging ticket (x=34..39, y=12..15)
    c.rect(34, 12, 39, 15, stl[2])
    c.rect(35, 12, 38, 14, stl[4])
    c.rect(35, 11, 37, 12, whi[6])  # ticket sticking up
    c.px(36, 11, blu[4])

    # Front elevation of check-in desk (x=2..43, y=18..29)
    c.rect(2, 18, 43, 28, cwh[0])
    c.hline(4, 42, 29, stl[1])
    c.hline(3, 42, 18, cwh[2])  # 1px overhang shadow under counter lip
    # Curved white composite upper & lower fascia
    for y in (19, 20, 23, 24, 25, 26):
        c.px(3, y, cwh[3])
        c.hline(4, 10, y, whi[5])
        c.hline(11, 32, y, whi[4])
        c.hline(33, 39, y, cwh[3])
        c.hline(40, 42, y, cwh[2])
    # Recessed glowing cyan LED accent channel (y=21..22)
    c.hline(3, 42, 21, gls[3])
    c.hline(5, 38, 21, tel[5])
    c.hline(8, 28, 21, gls[6])
    c.hline(11, 20, 21, whi[6])
    c.hline(3, 42, 22, tel[3])
    c.hline(6, 36, 22, gls[5])
    # Panel seams & spaceport wing emblem on front fascia
    c.vline(16, 23, 26, cwh[2])
    c.vline(31, 23, 26, cwh[2])
    c.hline(21, 26, 24, blu[4])
    c.hline(22, 27, 25, tel[4])
    c.px(23, 24, gls[6])
    # Brushed titanium kickplate (y=27..28)
    c.hline(3, 42, 27, stl[3])
    c.hline(3, 42, 28, stl[1])

    # Integrated Baggage Weigh & Feeder Belt on right (x=44..61, y=15..29)
    c.rect(44, 15, 60, 29, stl[1])
    c.vline(61, 16, 28, stl[1])
    # Top 3/4 conveyor bed (y=15..22)
    c.hline(44, 60, 15, stl[5])  # rear stainless rail
    for bx in range(45, 60):
        slat_col = asp[2] if (bx % 3 != 0) else kur[1]
        c.vline(bx, 16, 21, slat_col)
        if bx % 3 == 1:
            c.px(bx, 16, asp[3])
    c.hline(44, 60, 22, stl[6])  # sunlit front stainless guide rail
    # Scale base front elevation (y=23..29)
    c.rect(44, 23, 60, 27, stl[3])
    c.hline(44, 59, 23, stl[4])
    c.rect(57, 23, 60, 27, stl[2])
    # Digital baggage weight readout window
    c.rect(47, 24, 54, 26, gls[0])
    for dx in (48, 50, 52, 53):
        c.px(dx, 25, tel[5])
    c.hline(44, 60, 28, kur[2])
    c.hline(44, 59, 29, kur[1])

    # Hard-shell metallic suitcase sitting on the weigh belt (x=48..57, y=9..19)
    c.rect(48, 10, 57, 19, stl[1])
    c.px(48, 10, None)
    c.px(57, 10, None)
    # Telescoping carry handle on top
    c.hline(51, 54, 9, kur[2])
    c.px(51, 10, stl[4])
    c.px(54, 10, stl[4])
    # 3/4 suitcase top lid (y=10..13)
    c.hline(49, 56, 10, blu[5])
    c.rect(49, 11, 56, 13, blu[4])
    c.hline(49, 56, 13, whi[5])  # silver zipper bezel
    # Ribbed front shell (y=14..18)
    c.rect(49, 14, 56, 18, blu[3])
    for rx in (50, 52, 54):
        c.vline(rx, 14, 18, blu[4])
    c.px(49, 14, stl[6])  # chrome corner guards
    c.px(56, 14, stl[5])
    # Red priority baggage tag hanging off right handle
    c.px(58, 14, red[4])
    c.px(58, 15, red[3])

    # Soft bottom-right ground contact shadow
    c.shadow_under(5, 62, 29, 30, asp[0])
    c.shadow_under(7, 61, 31, 31, asp[1])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-apt-seat (4x2 = 64x32, Class A)
# Row of four sleek curved navy-and-chrome departure lounge chairs.
# ---------------------------------------------------------------------------
def make_apt_seat() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    nav = R["navy"]
    stl = R["steel"]
    whi = R["white"]
    tel = R["teal"]
    gls = R["glass"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Suspended floor shadow beneath beam & splayed chrome feet (leaving air gap y=25..28)
    c.rect(8, 29, 58, 30, asp[1])
    c.rect(7, 29, 18, 30, asp[0])
    c.rect(47, 29, 58, 30, asp[0])

    # Main brushed-chrome horizontal structural beam (x=4..59, y=23..24)
    c.hline(4, 59, 23, stl[5])
    c.hline(6, 30, 23, stl[6])
    c.hline(4, 59, 24, stl[2])
    for bx in (9, 23, 39, 53):
        c.rect(bx, 23, bx + 1, 25, stl[1])

    # Twin splayed chrome pedestal legs & oval floor feet (left x=7..16, right x=47..56)
    for lx in (10, 50):
        # Vertical column
        c.vline(lx, 24, 27, stl[2])
        c.vline(lx + 1, 24, 27, stl[6])
        c.vline(lx + 2, 24, 27, stl[4])
        c.vline(lx + 3, 24, 27, stl[1])
        # Flared oval foot pad (y=28..29)
        c.hline(lx - 2, lx + 5, 28, stl[5])
        c.px(lx - 1, 28, whi[6])
        c.px(lx, 28, whi[6])
        c.hline(lx - 3, lx + 6, 29, stl[2])
        c.px(lx - 3, 29, stl[1])
        c.px(lx + 6, 29, stl[1])

    # 4 scalloped ergonomic navy-and-chrome seats
    seat_ranges = [(4, 15), (18, 29), (34, 45), (48, 59)]
    for x0, x1 in seat_ranges:
        # Outer chrome backrest shell crown (y=4..5)
        c.hline(x0 + 2, x1 - 2, 4, stl[5])
        c.px(x0 + 3, 4, whi[6])
        c.px(x0 + 1, 5, stl[4])
        c.px(x1 - 1, 5, stl[3])
        # Angled backrest cushion (y=5..14)
        c.vline(x0, 6, 21, nav[0])
        c.vline(x1, 6, 21, nav[0])
        c.hline(x0 + 2, x1 - 2, 5, nav[4])
        c.rect(x0 + 1, 6, x1 - 1, 14, nav[3])
        # Top-left daylight highlight on curved shoulder
        c.hline(x0 + 2, x0 + 6, 6, nav[5])
        c.vline(x0 + 1, 6, 11, nav[4])
        c.vline(x1 - 1, 7, 14, nav[2])
        # Ergonomic lumbar seam & perforated cushion texture
        c.hline(x0 + 2, x1 - 2, 10, nav[2])
        c.hline(x0 + 2, x1 - 3, 11, nav[4])
        c.px(x0 + 4, 8, nav[2])
        c.px(x0 + 7, 8, nav[2])
        c.hline(x0 + 1, x1 - 1, 14, nav[1])  # backrest-to-seat crease

        # 3/4 horizontal seat cushion top plane (y=15..20 -> 6px deep)
        c.rect(x0 + 1, 15, x1 - 1, 20, nav[4])
        c.hline(x0 + 1, x0 + 7, 15, nav[5])
        c.vline(x0 + 1, 15, 19, nav[5])
        # Contoured seat pan center
        c.rect(x0 + 3, 16, x1 - 3, 18, nav[3])
        c.hline(x0 + 2, x1 - 2, 20, nav[5])  # front waterfall highlight

        # Waterfall front cushion lip & chrome cradle (y=21..22)
        c.hline(x0 + 1, x1 - 1, 21, nav[2])
        c.hline(x0 + 1, x1 - 1, 22, nav[0])
        c.px(x0 + 1, 22, stl[4])
        c.px(x1 - 1, 22, stl[3])

    # Center brushed-platinum mini-table & USB charging console (x=30..33, y=15..22)
    c.rect(30, 15, 33, 19, whi[5])
    c.hline(30, 33, 15, stl[3])
    c.hline(30, 32, 16, whi[6])
    c.px(31, 17, tel[5])  # glowing cyan USB charge port 1
    c.px(32, 17, gls[6])  # glowing cyan USB charge port 2
    c.hline(30, 33, 19, stl[6])
    c.rect(30, 20, 33, 22, stl[3])
    c.vline(33, 20, 22, stl[1])

    # 4 sculpted curved chrome armrests (x=2..3, 16..17, 46..47, 60..61)
    for ax in (2, 16, 46, 60):
        c.hline(ax, ax + 1, 13, kur[3])  # dark padded arm cap top
        c.hline(ax, ax + 1, 14, kur[1])
        c.vline(ax, 15, 22, stl[6])
        c.vline(ax + 1, 15, 22, stl[2])
        c.px(ax, 22, stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-apt-gate (3x3 = 48x48, Class A)
# Illuminated glass-and-titanium boarding gate podium with flight number display.
# ---------------------------------------------------------------------------
def make_apt_gate() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    ora = R["orange"]
    pav = R["pavement"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Recessed boarding lane sensor threshold mat (x=12..36, y=37..44)
    c.rect(12, 37, 36, 44, pav[1])
    c.rect(13, 38, 35, 43, pav[2])
    c.hline(13, 35, 38, pav[3])
    # Illuminated floor guidance chevrons inside gate passage (x=21..27)
    for cy_off in (39, 42):
        c.px(23, cy_off, gls[6])
        c.px(24, cy_off, whi[6])
        c.px(22, cy_off + 1, tel[4])
        c.px(25, cy_off + 1, tel[4])

    # Overhead titanium flight-display portal arch (x=3..44, y=2..16)
    # 3/4 top roof deck (y=2..7 -> 6px deep)
    c.hline(6, 41, 2, stl[2])
    c.rect(5, 3, 42, 7, whi[5])
    c.rect(4, 4, 43, 7, whi[5])
    c.hline(5, 34, 3, whi[6])
    c.rect(35, 3, 42, 6, cwh[4])
    c.vline(3, 5, 14, stl[2])
    c.vline(44, 5, 14, stl[1])
    # Flush cyan beacon bars on portal roof
    c.rect(7, 4, 12, 5, tel[4])
    c.hline(8, 11, 4, gls[6])
    c.rect(35, 4, 40, 5, tel[4])
    c.hline(36, 39, 4, gls[6])
    c.hline(4, 43, 7, whi[6])  # front roof lip

    # Overhead flight number LED screen fascia (x=4..43, y=8..15)
    c.rect(4, 8, 43, 15, stl[2])
    c.hline(5, 42, 8, stl[4])
    c.rect(5, 9, 42, 14, ink[0])
    # Gate badge "G5" on left (x=6..13, y=10..13)
    c.rect(6, 10, 13, 13, tel[3])
    c.rect(7, 10, 9, 13, whi[6])
    c.px(8, 11, tel[3])
    c.px(11, 10, gls[6])
    c.px(11, 12, gls[6])
    c.px(12, 11, whi[6])
    c.px(12, 13, whi[6])
    # Flight number & orbital shuttle route in amber/white (x=16..33)
    c.hline(16, 19, 11, whi[6])  # mini shuttle nose silhouette
    c.px(17, 10, gls[6])
    for fx in (22, 24, 25, 27, 29, 31, 32):
        c.px(fx, 10, ora[5])
    c.hline(16, 32, 12, gls[4])
    for fx in (16, 18, 21, 23, 26, 28, 30):
        c.px(fx, 13, gls[6])
    # Green boarding status indicator on right (x=35..41, y=10..13)
    c.rect(35, 10, 41, 13, grn[3])
    c.hline(36, 40, 11, grn[5])
    c.px(38, 10, whi[6])
    c.px(39, 12, whi[6])
    c.hline(5, 42, 15, stl[1])

    # Portal vertical titanium columns (x=6..10 and x=37..41, y=16..24)
    for px0 in (6, 37):
        c.vline(px0, 16, 24, stl[2])
        c.vline(px0 + 1, 16, 24, stl[5])
        c.vline(px0 + 2, 16, 24, stl[4])
        c.vline(px0 + 3, 16, 24, stl[3])
        c.vline(px0 + 4, 16, 24, stl[1])
        c.hline(px0 + 1, px0 + 3, 16, stl[1])  # arch soffit shadow

    # Twin automated turnstile housings (left inner x=11..16, right full x=34..44, y=23..43)
    # Left inner turnstile flank behind podium
    c.rect(12, 23, 16, 42, cwh[1])
    c.rect(13, 24, 15, 29, whi[5])
    c.rect(13, 30, 15, 40, cwh[3])
    c.vline(14, 32, 37, tel[4])

    # Right full automated turnstile bollard (x=34..44, y=23..43)
    c.rect(34, 24, 44, 42, cwh[0])
    c.hline(35, 43, 23, cwh[1])
    c.hline(35, 43, 43, stl[1])
    # 3/4 sloped white top deck with QR/biometric pass scanner (y=24..29)
    c.rect(35, 24, 43, 29, whi[5])
    c.hline(35, 41, 24, whi[6])
    c.vline(35, 24, 29, whi[6])
    c.rect(37, 25, 41, 27, gls[1])
    c.rect(38, 25, 40, 26, tel[5])
    c.px(39, 26, grn[5])
    c.hline(35, 43, 29, whi[6])
    # Front fascia of right turnstile (y=30..42)
    c.rect(35, 30, 43, 40, whi[4])
    c.vline(42, 30, 40, cwh[3])
    c.vline(43, 30, 40, cwh[2])
    c.hline(35, 43, 31, tel[4])
    c.hline(36, 41, 31, gls[6])
    # Illuminated green pass arrow on turnstile front
    c.rect(38, 34, 40, 38, gls[0])
    c.vline(39, 34, 37, grn[5])
    c.px(38, 36, grn[4])
    c.px(40, 36, grn[4])
    c.hline(35, 43, 41, stl[3])
    c.hline(35, 43, 42, stl[1])

    # Twin sliding cyan-glass barrier wings (left x=16..21, right x=27..33, y=27..40)
    for gx0, gx1 in ((16, 21), (27, 33)):
        c.rect(gx0, 27, gx1, 40, gls[3])
        c.hline(gx0, gx1, 27, whi[6])  # polished top glass edge
        c.hline(gx0, gx1, 40, gls[1])
        c.hline(gx0, gx1, 33, whi[5])  # etched safety line
        # Diagonal glass specular sheen
        for d in range(4):
            if gx0 + 1 + d <= gx1 - 1:
                c.px(gx0 + 1 + d, 29 + d, gls[6])
                c.px(gx0 + 1 + d, 35 + d, gls[5])
    c.vline(21, 28, 39, tel[5])  # glowing inner edge of left sliding leaf
    c.vline(27, 28, 39, tel[5])  # glowing inner edge of right sliding leaf

    # Foreground Gate Agent / Self-Check Podium on left (x=2..14, y=18..45)
    # Angled podium monitor on top (x=4..10, y=17..21)
    c.rect(4, 17, 10, 20, stl[2])
    c.hline(5, 9, 17, whi[6])
    c.rect(5, 18, 9, 19, stl[5])
    c.hline(6, 8, 19, tel[5])
    c.vline(12, 18, 21, kur[2])  # gooseneck boarding mic
    c.px(11, 18, kur[3])

    # Podium 3/4 top deck (x=2..14, y=21..27 -> 7px deep)
    c.hline(3, 13, 20, cwh[0])
    c.rect(2, 21, 14, 27, cwh[0])
    c.rect(3, 21, 13, 26, whi[5])
    c.hline(3, 11, 21, whi[6])
    c.vline(3, 21, 26, whi[6])
    c.rect(6, 23, 11, 25, gls[1])  # flush agent scanner pad
    c.hline(7, 10, 24, tel[5])
    c.hline(3, 13, 27, whi[6])

    # Podium curved white-and-cyan front fascia (x=2..14, y=28..45)
    c.rect(2, 28, 14, 44, cwh[0])
    c.hline(3, 13, 45, stl[1])
    c.hline(3, 13, 28, cwh[2])
    for py in range(29, 43):
        c.hline(3, 6, py, whi[5])
        c.hline(7, 11, py, whi[4])
        c.hline(12, 13, py, cwh[3])
    # Glowing cyan wrap band on podium
    c.hline(3, 13, 31, gls[6])
    c.hline(4, 9, 31, whi[6])
    c.hline(3, 13, 32, tel[4])
    # Spaceport crest badge on podium front
    c.rect(7, 36, 9, 38, blu[4])
    c.px(8, 36, gls[6])
    c.px(8, 37, whi[6])
    # Titanium plinth
    c.hline(3, 13, 43, stl[3])
    c.hline(3, 13, 44, stl[1])

    # Soft bottom-right ground contact shadow
    c.shadow_under(4, 46, 43, 45, asp[0])
    c.shadow_under(3, 16, 45, 46, asp[0])
    c.shadow_under(5, 45, 46, 46, asp[1])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-apt-belt (4x2 = 64x32, Class A)
# Slatted dark-rubber spaceport baggage carousel carrying metallic suitcases.
# ---------------------------------------------------------------------------
def make_apt_belt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    red = R["red"]
    ora = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    def stadium_dist(x: float, y: float, cx0: float, cx1: float, cy: float, rx: float, ry: float) -> float:
        cx = min(max(x, cx0), cx1)
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        return math.hypot(dx, dy)

    # Analytic 3/4 stadium top plane (cx in 14..49, cy=13, rx=12, ry=8 -> x=2..61, y=5..21)
    front_rim_y: dict[int, int] = {}
    for x in range(2, 62):
        col_ys = [y for y in range(5, 22) if stadium_dist(x, y, 14.0, 49.0, 13.0, 12.2, 8.0) <= 1.0]
        if col_ys:
            front_rim_y[x] = max(col_ys)

    # Extruded curved brushed-stainless front apron (8px high below front_rim_y)
    for x, ry_bot in front_rim_y.items():
        apron_end = min(29, ry_bot + 8)
        # Cylindrical horizontal lighting across the curved stadium skirt
        if x < 14:
            body_hi, body_mid = stl[5], stl[4]
        elif x < 44:
            body_hi, body_mid = stl[4], stl[3]
        else:
            body_hi, body_mid = stl[3], stl[2]

        for y in range(ry_bot + 1, apron_end + 1):
            dy = y - ry_bot
            if dy == 1:
                c.px(x, y, kur[2] if x < 42 else kur[1])  # dark rubber rub-rail bumper
            elif dy == 2:
                c.px(x, y, stl[6] if x < 36 else stl[4])  # chrome trim molding
            elif y == apron_end:
                c.px(x, y, stl[1])  # dark-ramp bottom outline
            elif y == apron_end - 1:
                c.px(x, y, gls[5] if 10 <= x <= 53 and (x % 2 == 0) else tel[3])  # cyan floor-wash LED
            elif dy <= 4:
                c.px(x, y, body_hi)
            else:
                c.px(x, y, body_mid)

        # Vertical apron panel seams
        if x in (16, 28, 40, 50) and ry_bot + 3 <= apron_end - 2:
            c.vline(x, ry_bot + 3, apron_end - 2, stl[2])

    # Side dark-ramp contours of stadium apron
    for y in range(13, 26):
        if c.get_a(2, y) > 0:
            c.px(2, y, stl[1])
        if c.get_a(61, y) > 0:
            c.px(61, y, stl[1])

    # Render 3/4 stadium top plane: stainless outer rim, slatted dark-rubber track, & center spine
    for y in range(5, 22):
        for x in range(2, 62):
            d_out = stadium_dist(x, y, 14.0, 49.0, 13.0, 12.2, 8.0)
            if d_out > 1.0:
                continue
            d_in = stadium_dist(x, y, 16.0, 47.0, 13.0, 4.5, 2.7)
            if d_out >= 0.87:
                # Outer stainless steel bumper rim
                if y <= 7 or x <= 5:
                    c.px(x, y, stl[2] if d_out >= 0.94 else stl[5])
                elif y >= 19:
                    c.px(x, y, whi[6] if x < 40 else stl[5])
                else:
                    c.px(x, y, stl[5] if x < 32 else stl[4])
            elif d_in <= 1.0:
                # Raised brushed-titanium center island spine
                if d_in >= 0.78:
                    c.px(x, y, stl[2] if y > 13 else stl[5])
                elif y == 13 and 16 <= x <= 47:
                    c.px(x, y, gls[6] if (x % 4 != 0) else tel[4])  # glowing cyan center beacon strip
                elif y < 13:
                    c.px(x, y, whi[6] if x < 42 else whi[5])
                else:
                    c.px(x, y, stl[4])
            else:
                # Overlapping curved dark-rubber conveyor slats
                cx_ref = min(max(float(x), 15.0), 48.0)
                ang_bucket = int((math.atan2((y - 13.0) * 1.5, x - cx_ref) + math.pi) * 5.2) + (x // 3 if 15 <= x <= 48 else 0)
                if ang_bucket % 3 == 0:
                    c.px(x, y, kur[1])  # overlapping rubber slat seam
                elif y < 13:
                    c.px(x, y, asp[2] if (x + y) % 2 == 0 else asp[3])
                else:
                    c.px(x, y, asp[1] if (x + y) % 2 == 0 else asp[2])

    # Suitcase 1 (rear-right track, x=30..39, y=3..10): angled navy hard-shell case
    c.rect(30, 4, 39, 10, nav[0])
    c.px(30, 4, None)
    c.px(39, 4, None)
    c.hline(33, 36, 3, stl[4])  # side grab handle
    c.rect(31, 4, 38, 6, nav[5])  # 3/4 top face
    c.hline(31, 38, 6, stl[5])  # chrome zipper frame
    c.rect(31, 7, 38, 9, nav[3])  # front elevation
    c.px(32, 7, stl[6])
    c.px(37, 7, stl[6])
    c.rect(34, 8, 35, 9, ora[5])  # bright orange priority claim sticker

    # Suitcase 2 (front-left track, x=11..21, y=12..20): ribbed silver titanium trunk
    c.rect(11, 12, 21, 20, stl[1])
    c.px(11, 12, None)
    c.px(21, 12, None)
    c.hline(15, 17, 11, kur[2])  # top carry handle
    c.rect(12, 12, 20, 14, whi[6])  # sunlit 3/4 top lid
    c.hline(12, 20, 14, stl[4])
    c.rect(12, 15, 20, 19, stl[4])
    for rx in (13, 15, 17, 19):
        c.vline(rx, 15, 19, whi[5])  # signature vertical alloy ribs
    c.px(12, 15, kur[2])  # dark corner bumpers
    c.px(20, 15, kur[2])
    c.px(22, 15, tel[5])  # cyan holographic bag tag
    c.px(22, 16, gls[6])

    # Suitcase 3 (front-right track, x=45..53, y=10..19): upright crimson polycarbonate roller
    c.rect(45, 11, 53, 19, red[0])
    c.hline(48, 50, 9, kur[2])  # telescoping handle bar
    c.px(48, 10, stl[5])
    c.px(50, 10, stl[5])
    c.rect(46, 11, 52, 13, red[4])  # 3/4 top
    c.hline(46, 50, 11, red[5])
    c.rect(46, 14, 52, 18, red[2])  # front face
    c.vline(47, 14, 18, red[3])
    c.vline(50, 14, 18, red[3])
    c.rect(48, 15, 49, 16, whi[6])  # white barcode sticker

    # Soft bottom-right stadium contact shadow
    for x, ry_bot in front_rim_y.items():
        sy = min(30, ry_bot + 9)
        c.shadow_under(x + 2, x + 2, sy, min(31, sy + 1), asp[0])
    c.shadow_under(10, 56, 30, 30, asp[0])
    c.shadow_under(14, 54, 31, 31, asp[1])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-apt-duty (3x2 = 48x32, Class A)
# Brightly lit spaceport boutique showcase displaying perfumes, models, and souvenirs.
# ---------------------------------------------------------------------------
def make_apt_duty() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    ora = R["orange"]
    pnk = R["pink"]
    cha = R["cha"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Chamfered luxury island vitrine counter (x=2..45, y=4..29)
    # 3/4 Top crystal-glass plane (y=4..10 -> 7px deep, chamfered ends)
    c.hline(6, 41, 4, stl[2])
    for dy, inset in enumerate((3, 2, 1, 0, 0, 0)):
        y = 5 + dy
        c.hline(2 + inset, 45 - inset, y, gls[4] if dy < 3 else gls[5])
        c.px(2 + inset, y, stl[3])
        c.px(45 - inset, y, stl[2])
    # Platinum top bezel & diagonal specular glass sheen
    c.hline(6, 41, 5, whi[6])
    c.hline(3, 44, 10, whi[6])
    for sx in (10, 11, 24, 25, 36):
        c.px(sx, 6, whi[6])
        c.px(sx - 1, 7, gls[6])
        c.px(sx - 2, 8, whi[6])

    # Illuminated glass display vitrine box (x=2..45, y=11..19)
    c.rect(2, 11, 45, 19, gls[2])
    c.vline(2, 11, 19, stl[2])
    c.vline(45, 11, 19, stl[1])
    # Warm-white internal LED strip under top bezel & bright backlit shelf deck
    c.hline(3, 44, 11, gls[6])
    c.rect(3, 12, 44, 15, gls[3])
    c.rect(3, 16, 44, 18, whi[5])  # glowing white velvet display deck
    c.hline(4, 43, 16, whi[6])
    # Vertical glass bay mullions (dividing into 3 boutique bays)
    c.vline(17, 11, 18, gls[5])
    c.vline(31, 11, 18, gls[5])

    # Bay 1 (x=5..15): Luxury duty-free perfume flacons
    # Gold crystal flacon
    c.rect(6, 14, 8, 17, ora[4])
    c.px(6, 14, ora[5])
    c.px(7, 13, whi[6])  # diamond glass stopper
    # Rose-pink eau de parfum bottle
    c.rect(10, 14, 12, 17, pnk[4])
    c.px(10, 15, pnk[5])
    c.px(11, 13, stl[6])
    # Sapphire cologne bottle
    c.rect(14, 15, 15, 17, blu[4])
    c.px(14, 14, whi[6])

    # Bay 2 (x=19..29): Collectible silver starship scale model on stand
    c.hline(22, 26, 17, kur[2])  # dark display stand base
    c.px(24, 16, stl[4])
    c.hline(20, 28, 14, whi[6])  # sleek delta fuselage
    c.hline(21, 26, 15, stl[4])  # swept wings
    c.px(27, 14, tel[5])  # glowing cyan cockpit canopy
    c.px(19, 14, tel[5])  # engine thruster glow
    c.px(19, 15, ora[5])

    # Bay 3 (x=33..43): Orbital crystal globe & luxury souvenir gift box
    c.hline(34, 36, 17, cha[6])  # gold pedestal
    c.rect(34, 14, 36, 16, tel[4])
    c.px(35, 14, whi[6])
    c.px(35, 15, tel[5])
    # Navy & gold ribbon gift box
    c.rect(38, 13, 42, 17, nav[3])
    c.hline(38, 42, 13, nav[4])
    c.vline(40, 13, 17, ora[5])  # gold ribbon
    c.hline(38, 42, 15, ora[4])

    # Platinum vitrine sill & glowing cyan under-counter LED strip (y=19..20)
    c.hline(3, 44, 19, whi[6])
    c.hline(3, 44, 20, tel[4])
    c.hline(6, 41, 20, gls[6])
    c.hline(12, 34, 20, whi[6])

    # Lower high-gloss white & platinum cabinet base (x=2..45, y=21..29)
    c.rect(2, 21, 45, 27, cwh[0])
    # Left chamfered facet (x=3..5), center panels (x=6..41), right chamfered facet (x=42..44)
    c.rect(3, 21, 5, 27, whi[5])
    c.rect(6, 21, 30, 27, whi[4])
    c.hline(6, 30, 21, whi[5])
    c.rect(31, 21, 41, 27, cwh[4])
    c.rect(42, 21, 44, 27, cwh[2])
    c.vline(17, 21, 27, cwh[2])
    c.vline(31, 21, 27, cwh[2])
    # Gold boutique star crest on center cabinet door
    c.rect(23, 23, 25, 25, ora[4])
    c.px(24, 23, ora[5])
    c.px(24, 24, whi[6])

    # Recessed dark-titanium kick-plinth (y=28..29)
    c.hline(3, 44, 28, stl[2])
    c.hline(4, 43, 29, stl[1])

    # Soft bottom-right ground contact shadow
    c.shadow_under(5, 46, 29, 30, asp[0])
    c.shadow_under(7, 45, 31, 31, asp[1])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-apt-cafe (3x2 = 48x32, Class A)
# High glossy white charging counter table with glowing USB pads and coffee cups.
# ---------------------------------------------------------------------------
def make_apt_cafe() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    cha = R["cha"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Twin sculptural chrome pedestal legs (left x=6..15, right x=32..41, y=17..29)
    for lx in (9, 35):
        # Mounting collar under tabletop
        c.hline(lx - 1, lx + 4, 17, stl[1])
        # Vertical cylindrical chrome leg column (y=18..26)
        c.vline(lx, 18, 26, stl[2])
        c.vline(lx + 1, 18, 26, whi[6])
        c.vline(lx + 2, 18, 26, stl[4])
        c.vline(lx + 3, 18, 26, stl[1])
        # Flared oval weighted floor base (y=27..29)
        c.hline(lx - 2, lx + 5, 27, stl[5])
        c.hline(lx - 1, lx + 2, 27, whi[6])
        c.hline(lx - 3, lx + 6, 28, stl[3])
        c.px(lx - 3, 28, stl[2])
        c.px(lx + 6, 28, stl[1])
        c.hline(lx - 2, lx + 5, 29, stl[1])

    # Horizontal tubular chrome footrest rail linking the twin legs (x=13..34, y=24..25)
    c.hline(13, 34, 24, stl[6])
    c.hline(13, 34, 25, stl[2])

    # Pill-shaped glossy white high charging tabletop (x=3..44, y=5..16)
    row_spans = {
        5: (7, 40),
        6: (5, 42),
        7: (4, 43),
        8: (3, 44),
        9: (3, 44),
        10: (3, 44),
        11: (3, 44),
        12: (4, 43),
        13: (5, 42),
    }
    for y, (x0, x1) in row_spans.items():
        if y == 5:
            c.hline(x0, x1, y, cwh[1])
        else:
            c.hline(x0, x1, y, whi[5])
            if y == 6:
                c.hline(x0 + 1, x1 - 4, y, whi[6])
            c.px(x0, y, cwh[1])
            c.px(x1, y, cwh[0])
            if x1 - 3 > x0:
                c.hline(x1 - 2, x1 - 1, y, cwh[4])

    # Glossy white front edge bevel + embedded cyan LED accent ring (y=14..16)
    c.hline(4, 43, 13, whi[6])
    c.hline(4, 43, 14, whi[6])
    c.px(4, 14, cwh[2])
    c.px(43, 14, cwh[1])
    c.hline(5, 42, 15, tel[4])
    c.hline(8, 39, 15, gls[6])
    c.hline(6, 41, 16, cwh[1])

    # 3 flush glowing USB / wireless charging pads inlaid in tabletop
    for px0 in (8, 21, 35):
        c.rect(px0, 9, px0 + 4, 11, gls[1])
        c.hline(px0 + 1, px0 + 3, 9, tel[5])
        c.hline(px0 + 1, px0 + 3, 11, tel[4])
        c.px(px0, 10, tel[5])
        c.px(px0 + 4, 10, gls[6])
        c.px(px0 + 2, 10, whi[6])

    # Charging passenger datapad resting on center pad (x=22..25, y=8..11)
    c.rect(22, 8, 25, 11, kur[1])
    c.rect(23, 9, 24, 10, blu[5])
    c.px(23, 9, whi[6])

    # Space-cafe takeaway cup with thermal sleeve on left (x=14..17, y=6..11)
    c.hline(14, 17, 6, kur[3])  # dark sip-lid top
    c.hline(14, 17, 7, kur[1])
    c.rect(14, 8, 17, 11, whi[5])
    c.px(14, 8, whi[6])
    c.hline(14, 17, 9, cha[6])  # warm tan insulating sleeve
    c.hline(14, 17, 10, cha[4])
    c.px(17, 11, cwh[3])

    # Porcelain espresso cup & saucer on right (x=29..33, y=8..11)
    c.hline(29, 33, 11, cwh[3])  # saucer shadow
    c.hline(29, 33, 10, whi[6])  # saucer rim
    c.rect(30, 8, 32, 10, whi[5])
    c.hline(30, 32, 8, whi[6])
    c.px(31, 8, cha[1])  # dark rich espresso crema
    c.px(33, 9, whi[5])  # tiny cup handle

    # Soft bottom-right ground contact shadows under twin bases
    c.shadow_under(8, 17, 29, 30, asp[0])
    c.shadow_under(34, 43, 29, 30, asp[0])
    c.shadow_under(14, 36, 29, 29, asp[1])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-apt-rope (3x1 = 48x16, Class A)
# Sleek stainless queue stanchions linked by crisp blue retractable barriers.
# ---------------------------------------------------------------------------
def make_apt_rope() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stl = R["steel"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    kur = R["kuro"]
    asp = R["asphalt"]

    post_xs = (6, 23, 40)

    # 1. Weighted 3/4 oval chrome floor bases (7px wide around each post, y=11..14)
    for cx in post_xs:
        c.hline(cx - 2, cx + 2, 11, stl[5])
        c.px(cx - 1, 11, whi[6])
        c.hline(cx - 3, cx + 3, 12, stl[4])
        c.px(cx - 3, 12, stl[2])
        c.px(cx - 2, 12, whi[6])
        c.px(cx + 3, 12, stl[2])
        c.hline(cx - 3, cx + 3, 13, stl[2])
        c.px(cx - 2, 13, stl[3])
        c.px(cx + 3, 13, stl[1])
        c.hline(cx - 2, cx + 2, 14, kur[1])  # dark rubberized base ring

    # 2. Taut sapphire-blue retractable barrier belts (y=4..7)
    for bx0, bx1 in ((8, 21), (25, 38)):
        c.hline(bx0, bx1, 4, blu[5])  # crisp sunlit top webbing edge
        c.hline(bx0, bx1, 5, blu[4])
        c.hline(bx0, bx1, 6, blu[3])
        c.hline(bx0, bx1, 7, blu[1])  # crisp bottom shadow edge
        # Spaceport white/cyan safety stripe motif at span center
        mid = (bx0 + bx1) // 2
        c.hline(mid - 1, mid + 1, 5, whi[6])
        c.hline(mid - 2, mid + 2, 6, gls[6])
        # Dark anodized belt end-clips
        c.vline(bx0, 4, 7, kur[2])
        c.vline(bx1, 4, 7, kur[1])

    # 3. Polished cylindrical stainless poles & domed cassette heads (y=1..12)
    for cx in post_xs:
        # Pole shaft (3px wide, y=4..12)
        c.vline(cx - 1, 4, 12, whi[6])
        c.vline(cx, 4, 12, stl[4])
        c.vline(cx + 1, 4, 12, stl[1])
        c.px(cx - 1, 12, stl[5])
        # Retractable cassette collar (y=3..4)
        c.hline(cx - 1, cx + 1, 3, kur[2])
        c.px(cx - 1, 3, kur[4])
        c.px(cx + 1, 3, kur[1])
        # Domed chrome top cap (y=1..2)
        c.hline(cx - 1, cx + 1, 1, stl[5])
        c.px(cx - 1, 1, whi[6])
        c.hline(cx - 2, cx + 2, 2, stl[4])
        c.px(cx - 2, 2, stl[2])
        c.px(cx - 1, 2, whi[6])
        c.px(cx + 2, 2, stl[1])

    # 4. Soft bottom-right ground contact shadows under the 3 circular bases
    for cx in post_xs:
        c.shadow_under(cx - 1, cx + 4, 14, 15, asp[0])
        c.shadow_under(cx + 3, cx + 4, 13, 14, asp[1])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-apt-map (2x3 = 32x48, Class A)
# Tall illuminated cylindrical directory pylon displaying gate map and icons.
# ---------------------------------------------------------------------------
def make_apt_map() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    ora = R["orange"]
    grn = R["green"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Elliptical stepped brushed-titanium floor plinth (x=5..26, y=38..45)
    c.ellipse(15.5, 42.5, 10.2, 3.0, stl[1])
    c.ellipse(15.5, 41.8, 9.8, 2.6, stl[3])
    c.ellipse(14.5, 41.3, 6.5, 1.8, stl[5])
    # Glowing cyan base halo collar (y=38..40)
    for x in range(7, 25):
        curve = 1 if 10 <= x <= 21 else 0
        col = whi[6] if 10 <= x <= 13 else (tel[5] if x <= 18 else tel[3])
        c.px(x, 39 + curve, col)
        c.px(x, 40 + curve, gls[3] if x > 18 else gls[5])

    # Lower cylindrical white-and-platinum body (x=7..24, y=29..39)
    cyl_ramp = [
        cwh[0], cwh[2], cwh[4], whi[6], whi[6], whi[6],
        whi[5], whi[5], whi[5], cwh[4], cwh[4], cwh[3],
        cwh[3], cwh[2], cwh[1], cwh[1], cwh[0], stl[1],
    ]
    for idx, x in enumerate(range(7, 25)):
        curve = 1 if 10 <= x <= 21 else 0
        c.vline(x, 29, 38 + curve, cyl_ramp[idx])
    # Vertical maintenance seam & spaceport emblem on lower cylinder
    c.vline(16, 31, 38, cwh[3])
    c.rect(13, 33, 15, 35, gls[4])
    c.px(14, 34, whi[6])

    # Projecting 3/4 interactive touch-shelf collar (x=6..25, y=27..30)
    c.hline(7, 24, 27, stl[5])
    c.hline(9, 17, 27, whi[6])
    c.hline(6, 25, 28, gls[5])
    c.hline(9, 19, 28, tel[5])
    c.hline(11, 16, 28, whi[6])
    c.px(6, 28, stl[2])
    c.px(25, 28, stl[1])
    c.hline(7, 24, 29, stl[2])
    c.hline(9, 22, 30, cwh[1])

    # Upper wrap-around illuminated holo-glass directory cylinder (x=7..24, y=9..26)
    for y in range(9, 27):
        c.px(7, y, stl[2])
        c.px(8, y, gls[2])
        c.px(9, y, gls[4])  # curved glass left specular ribbon!
        c.hline(10, 21, y, ink[0])
        c.px(22, y, gls[0])
        c.px(23, y, ink[0])
        c.px(24, y, stl[1])

    # Directory header band (y=10..12)
    c.rect(10, 10, 21, 12, tel[2])
    c.rect(10, 10, 12, 12, tel[5])
    c.px(11, 11, whi[6])  # bright info icon
    for hx in (14, 16, 17, 19, 20):
        c.px(hx, 11, gls[6])

    # Holo orbital concourse gate map diagram (y=14..21)
    # Central orbital terminal ring
    c.frame(14, 16, 17, 19, tel[5])
    c.px(14, 16, gls[6])
    c.px(15, 16, whi[6])
    # Radiating gate concourse piers
    c.hline(10, 13, 15, gls[5])
    c.hline(18, 21, 15, gls[5])
    c.vline(15, 14, 15, gls[6])
    c.vline(16, 20, 21, gls[5])
    c.px(10, 15, grn[5])  # Gate A marker
    c.px(21, 15, grn[5])  # Gate B marker
    c.px(16, 18, ora[5])  # Amber "YOU ARE HERE" beacon
    c.px(15, 18, ora[4])

    # Lower wayfinding rows (y=23..25)
    c.px(11, 23, whi[6])  # left arrow
    c.hline(13, 19, 23, tel[5])
    c.px(20, 25, ora[5])  # right arrow
    c.hline(12, 18, 25, gls[6])

    # Cylindrical crown cap with 3/4 elliptical top plane & 360 cyan beacon (x=6..25, y=2..9)
    # 360-degree glowing cyan beacon collar (y=7..8)
    c.hline(7, 24, 8, tel[4])
    c.hline(9, 18, 8, tel[5])
    c.hline(10, 15, 8, whi[6])
    c.hline(7, 24, 9, stl[2])
    # 3/4 elliptical platinum crown dome (y=2..7 -> 6px visible top surface)
    c.ellipse(15.5, 5.2, 9.6, 2.8, stl[2])
    c.ellipse(15.5, 5.0, 8.8, 2.3, whi[5])
    c.ellipse(13.8, 4.6, 5.2, 1.4, whi[6])
    c.hline(8, 23, 7, whi[6])  # crisp front rim of crown disk
    c.px(7, 7, stl[3])
    c.px(24, 7, stl[2])

    # Soft bottom-right elliptical contact shadow
    c.shadow_under(8, 27, 44, 45, asp[0])
    c.shadow_under(10, 26, 46, 46, asp[1])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-apt-cart (3x2 = 48x32, Class A)
# Nested row of sleek aluminum spaceport luggage trolleys in a docking rail.
# ---------------------------------------------------------------------------
def make_apt_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Rear stainless tubular docking guide rail (x=8..44, y=9..11)
    c.hline(8, 44, 9, stl[5])
    c.hline(8, 44, 10, stl[2])
    for post_x in (11, 27, 43):
        c.vline(post_x, 11, 14, stl[3])

    # Left smart-lock / deposit head bollard (x=3..8, y=6..28)
    c.rect(3, 7, 8, 27, stl[1])
    c.hline(4, 7, 6, stl[2])
    # 3/4 sloped white top cap (y=7..10)
    c.rect(4, 7, 7, 10, whi[5])
    c.hline(4, 6, 7, whi[6])
    c.hline(4, 7, 10, whi[6])
    # Bollard front body & glowing cyan/green FREE status screen
    c.rect(4, 11, 7, 26, stl[4])
    c.vline(4, 11, 26, stl[5])
    c.rect(4, 12, 7, 15, gls[0])
    c.hline(5, 6, 13, tel[5])
    c.px(5, 14, grn[5])
    c.px(6, 17, red[4])  # red coupling release latch
    c.hline(3, 8, 27, kur[1])
    c.hline(9, 11, 21, kur[2])  # docking chain/coupler to first cart

    # 4 nested brushed-aluminum spaceport luggage trolleys (facing left into dock)
    for i in range(4):
        tx = 10 + i * 8  # tx = 10, 18, 26, 34

        # Caster wheels on deck (front wheel tx+1..tx+2, rear wheel tx+7..tx+8, y=26..29)
        for wx in (tx + 1, tx + 7):
            c.px(wx, 26, stl[5])  # chrome caster fork
            c.rect(wx, 27, wx + 1, 28, kur[2])
            c.px(wx + 1, 28, kur[1])
            c.px(wx, 29, kur[1])

        # Sloped 3/4 aluminum lower luggage tray frame (x=tx..tx+9, y=17..23)
        c.hline(tx, tx + 8, 18, ibu[6])
        c.hline(tx, tx + 8, 19, stl[3])
        c.hline(tx + 1, tx + 9, 22, whi[6])  # bright front tray tube
        c.hline(tx + 1, tx + 9, 23, stl[2])
        # Tray inner cross-bars
        for gx in (tx + 2, tx + 5, tx + 8):
            c.vline(gx, 19, 21, ibu[5])
        c.vline(tx, 18, 22, kur[2])  # front rubber nose bumper

        # Upper wire-mesh hand-basket (x=tx+2..tx+7, y=11..16)
        c.frame(tx + 2, 11, tx + 7, 16, ibu[6])
        c.hline(tx + 2, tx + 7, 11, whi[6])
        c.hline(tx + 2, tx + 7, 16, stl[3])
        for mx in range(tx + 3, tx + 7):
            for my in range(12, 16):
                if (mx + my) % 2 == 0:
                    c.px(mx, my, ibu[3])

        # Angled upright aluminum handle stanchions & blue ad placard (x=tx+5..tx+9, y=5..17)
        # Rear stanchion
        c.vline(tx + 6, 5, 17, ibu[5])
        # Front stanchion (closer to viewer)
        c.vline(tx + 8, 6, 22, whi[6])
        c.vline(tx + 9, 6, 22, stl[2])
        # 3/4 horizontal push-handle crossbar & dark rubber handgrips (y=5..7)
        c.hline(tx + 6, tx + 8, 5, kur[3])
        c.hline(tx + 6, tx + 9, 6, kur[1])
        # Crisp sapphire-blue spaceport placard between handle bars (y=7..9)
        c.rect(tx + 6, 7, tx + 8, 9, blu[4])
        c.px(tx + 7, 7, blu[5])
        c.px(tx + 7, 8, whi[6])  # tiny plane/shuttle icon dot

    # Foreground stainless tubular guide rail & blue bumper end-cap (x=8..45, y=24..26)
    c.hline(8, 43, 24, whi[6])
    c.hline(8, 43, 25, stl[3])
    c.rect(43, 23, 45, 26, blu[4])  # rounded blue entry bumper guide
    c.px(43, 23, blu[5])
    c.px(45, 26, blu[1])
    for post_x in (15, 30, 44):
        c.vline(post_x, 26, 28, stl[3])
        c.px(post_x + 1, 27, stl[1])

    # Soft bottom-right ground contact shadow
    c.shadow_under(4, 46, 28, 29, asp[0])
    c.shadow_under(6, 45, 30, 30, asp[1])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-apt-path-dc (4x1 = 64x16, Class C, decal=True)
# Walkable crisp white-and-cyan floor guidance lane marking.
# ---------------------------------------------------------------------------
def make_apt_path_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]

    # Flat flush floor inlay strip (y=3..12, horizontally tileable across x=0..63, zero drop shadow)
    c.hline(0, 63, 3, stl[2])
    c.hline(0, 63, 12, stl[2])

    # Crisp white outer composite lane borders (y=4 and y=11)
    c.hline(0, 63, 4, whi[6])
    c.hline(0, 63, 11, whi[5])

    # Recessed dark smart-glass guidance channel (y=5..10)
    c.rect(0, 5, 63, 10, gls[1])
    for y in (5, 10):
        for x in range(0, 64, 2):
            c.px(x, y, gls[2])

    # 4 repeating 16px modules with glowing cyan-and-white directional chevrons (>>>)
    for mx in (0, 16, 32, 48):
        # Flush tile expansion seam ticks
        c.px(mx, 3, stl[3])
        c.px(mx, 12, stl[3])
        c.px(mx + 15, 4, cwh[3])
        c.px(mx + 15, 11, cwh[3])
        c.vline(mx, 5, 10, gls[0])

        # Trailing cyan chevron (mx+3 .. mx+6)
        for dy, dx in ((0, 0), (1, 1), (2, 2)):
            c.px(mx + 3 + dx, 5 + dy, tel[3])
            c.px(mx + 4 + dx, 5 + dy, tel[5] if dy == 2 else gls[5])
            c.px(mx + 3 + dx, 10 - dy, tel[3])
            c.px(mx + 4 + dx, 10 - dy, tel[5] if dy == 2 else gls[5])

        # Lead high-intensity white-and-cyan chevron (mx+8 .. mx+11)
        for dy, dx in ((0, 0), (1, 1), (2, 2)):
            c.px(mx + 8 + dx, 5 + dy, tel[4])
            c.px(mx + 9 + dx, 5 + dy, whi[6] if dy == 2 else gls[6])
            c.px(mx + 8 + dx, 10 - dy, tel[4])
            c.px(mx + 9 + dx, 10 - dy, whi[6] if dy == 2 else gls[6])

        # Pulse guide dot between modules (mx+13..mx+14, y=7..8)
        c.rect(mx + 13, 7, mx + 14, 8, tel[4])
        c.px(mx + 13, 7, gls[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-apt-check", 4, 2, "Class A", make_apt_check),
    ("sf-w03-apt-seat", 4, 2, "Class A", make_apt_seat),
    ("sf-w03-apt-gate", 3, 3, "Class A", make_apt_gate),
    ("sf-w03-apt-belt", 4, 2, "Class A", make_apt_belt),
    ("sf-w03-apt-duty", 3, 2, "Class A", make_apt_duty),
    ("sf-w03-apt-cafe", 3, 2, "Class A", make_apt_cafe),
    ("sf-w03-apt-rope", 3, 1, "Class A", make_apt_rope),
    ("sf-w03-apt-map", 2, 3, "Class A", make_apt_map),
    ("sf-w03-apt-cart", 3, 2, "Class A", make_apt_cart),
    ("sf-w03-apt-path-dc", 4, 1, "Class C", make_apt_path_dc),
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
        "SF03 Orbital Plaza & Spaceport - Batch sf03_b05 Terminal, Gates & Departure Lounge (4x QA + 1x | hunter-gate.json)",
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
