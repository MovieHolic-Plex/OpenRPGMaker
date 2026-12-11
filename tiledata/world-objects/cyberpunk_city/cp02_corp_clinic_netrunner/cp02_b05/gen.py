#!/usr/bin/env python3
"""1-Pass pixel-art generator for Cyberpunk City batch cp02_b05.

World: cyberpunk_city / Wave: cp02_corp_clinic_netrunner / Batch: cp02_b05
Title: 사이버 경찰국(NCPD)·취조실·구치소 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + neon accents)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# Shorthand palette aliases
OUT = R["kuro"][0]        # #14121f deep indigo-slate outline (never #000000)
NAVY = R["navy"]          # 0..5 (#0e1030..#8690c4)
BLUE = R["blue"]          # 0..5 (#101a40..#a0c0e0)
STEEL = R["steel"]        # 0..6 (#1c1c2c..#cdd2d0)
KURO = R["kuro"]          # 0..7 (#14121f..#b9bdbc)
GLASS = R["glass"]        # 0..6 (#0e1630..#c4e0e4) cyan/holo ramp
TEAL = R["teal"]          # 0..5 (#0c2a34..#a4dcc0)
COOL = R["coolwhite"]     # 0..5 (#5c6480..#eef2f2)
WHITE = R["white"]        # 0..6 (#6e6a84..#fcfaf4)
RED = R["red"]            # 0..5 (#3a1030..#ee9a6a)
PINK = R["pink"]          # 0..5 (#3c1c38..#f4c8cc)
YEL = R["yellow"]         # 0..5 (#4a3020..#f8eca0)
ORG = R["orange"]         # 0..5 (#4a2028..#f6cc7c)
GRN = R["green"]          # 0..5 (#0e2a2c..#a0dca0)
TILE = R["tile"]          # 0..6 (#1e2440..#b8c8d0)
PAVE = R["pavement"]      # 0..6


# ---------------------------------------------------------------------------
# 1. cp-w02-pol-desk.png — 64x32 (4x2, Class A)
# 사이버 경찰서 사건 접수 관제 데스크: Armored navy-and-grey precinct desk with dual monitors and blue police light strip.
# ---------------------------------------------------------------------------
def make_pol_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32

    # Ground contact shadow
    c.hline(3, 60, 30, NAVY[0])
    c.hline(5, 58, 31, OUT)

    # Outer desk shell (chamfered armored silhouette: x=2..61, y=7..29)
    c.rect(3, 7, 60, 29, OUT)
    c.vline(2, 9, 28, OUT)
    c.vline(61, 9, 28, OUT)

    # 3/4 Top plane of desk (y=8..16) - top-left directional light
    c.rect(4, 8, 59, 15, STEEL[4])
    c.hline(4, 59, 8, STEEL[6])        # top-edge specular
    c.vline(3, 9, 15, STEEL[5])        # left top bevel
    c.vline(60, 9, 15, STEEL[2])       # right top bevel
    c.hline(4, 59, 15, STEEL[3])
    c.hline(3, 60, 16, OUT)            # crisp top/front plane break

    # Navy armored side shoulders on top deck
    c.rect(4, 9, 9, 14, NAVY[3])
    c.hline(4, 9, 9, NAVY[4])
    c.rect(54, 9, 59, 14, NAVY[2])
    c.hline(54, 59, 9, NAVY[3])

    # Recessed dark desk mat & operator console zone (x=11..44, y=10..14)
    c.rect(11, 10, 44, 14, KURO[1])
    c.hline(11, 44, 14, KURO[3])
    # Illuminated cyber keyboard & fingerprint intake pad
    c.rect(14, 12, 23, 13, STEEL[2])
    for kx in range(15, 23, 2):
        c.px(kx, 12, GLASS[5])
        c.px(kx, 13, COOL[3])
    c.rect(28, 12, 36, 13, STEEL[2])
    for kx in range(29, 36, 2):
        c.px(kx, 12, GLASS[4])
    # Biometric thumb scanner on right counter (intake side)
    c.rect(46, 10, 52, 14, KURO[1])
    c.rect(47, 11, 51, 13, GLASS[4])
    c.px(48, 11, GLASS[6])
    c.px(50, 12, TEAL[5])

    # Dual angled precinct monitors rising from back-top (y=1..11)
    for mx in (12, 27):
        # Monitor stand base
        c.rect(mx + 4, 9, mx + 8, 11, KURO[2])
        # Monitor outer casing (3/4 back/top thickness visible)
        c.rect(mx, 1, mx + 12, 9, OUT)
        c.hline(mx + 1, mx + 11, 1, STEEL[5])  # top bezel plane
        c.rect(mx + 1, 2, mx + 11, 8, KURO[2])
        # Glowing NCPD tactical screen
        c.rect(mx + 2, 3, mx + 10, 7, GLASS[1])
        c.hline(mx + 2, mx + 10, 3, BLUE[4])
        # Screen UI details
        c.rect(mx + 3, 4, mx + 5, 6, GLASS[5])
        c.px(mx + 4, 5, GLASS[6])
        c.hline(mx + 7, mx + 9, 4, GLASS[4])
        c.hline(mx + 7, mx + 9, 6, YEL[4] if mx == 12 else PINK[4])
        # Cyan bounce glow on desk mat directly in front of monitor
        c.hline(mx + 2, mx + 10, 10, GLASS[2])

    # Dispatch gooseneck mic + mini precinct beacon on right-center (x=41..44)
    c.vline(42, 4, 10, KURO[3])
    c.px(43, 4, STEEL[5])
    c.px(44, 4, RED[4])  # live mic indicator

    # Front armored elevation (y=17..29)
    c.rect(3, 17, 60, 27, NAVY[2])
    c.hline(3, 60, 17, NAVY[4])        # upper armor bevel highlight
    # Left & right angled steel armor buttresses
    for bx in (3, 55):
        c.rect(bx, 17, bx + 5, 28, STEEL[2])
        c.vline(bx + 1, 17, 27, STEEL[4])
        c.vline(bx + 5, 17, 27, KURO[1])
        c.px(bx + 2, 19, COOL[4])      # armor bolt
        c.px(bx + 2, 26, COOL[3])

    # Central steel armor shield panel (x=25..38, y=18..27)
    c.rect(25, 18, 38, 27, STEEL[1])
    c.frame(25, 18, 38, 27, STEEL[3])
    # Gold/silver NCPD precinct crest in center
    c.rect(30, 20, 33, 25, YEL[3])
    c.hline(30, 33, 20, YEL[5])
    c.rect(31, 21, 32, 23, BLUE[4])
    c.px(31, 21, GLASS[6])

    # Glowing horizontal blue police light strip across front armor (y=20..22)
    for sx0, sx1 in ((10, 23), (40, 53)):
        c.rect(sx0 - 1, 19, sx1 + 1, 23, NAVY[0])
        c.hline(sx0, sx1, 20, BLUE[4])
        c.hline(sx0, sx1, 21, GLASS[6])
        c.hline(sx0, sx1, 22, BLUE[3])
        # Corner strobe pods (blue/cyan + red pursuit accent at outer tips)
        c.rect(sx0, 20, sx0 + 1, 22, RED[4] if sx0 == 10 else GLASS[5])
        c.px(sx0, 21, PINK[5] if sx0 == 10 else COOL[5])
        # Ambient blue wash on armor below light strip
        c.hline(sx0, sx1, 24, BLUE[2])

    # Lower armored kickplate & floor bolts (y=27..29)
    c.rect(9, 27, 54, 28, KURO[1])
    c.hline(9, 54, 26, NAVY[1])
    for rx in range(12, 53, 8):
        c.px(rx, 28, STEEL[3])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w02-pol-board.png — 48x48 (3x3, Class A)
# 홀로 수배범·범죄 지도 사건 보드: Glowing digital investigation wall linking mugshots, crime pins, and red trace lines.
# ---------------------------------------------------------------------------
def make_pol_board() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # Floor shadow
    c.hline(4, 43, 46, NAVY[0])
    c.hline(6, 41, 47, OUT)

    # Heavy outer console frame (x=3..44, y=2..45)
    c.rect(4, 2, 43, 38, OUT)
    c.vline(3, 4, 38, OUT)
    c.vline(44, 4, 38, OUT)

    # 3/4 Top canopy plane (y=3..6)
    c.rect(5, 3, 42, 5, STEEL[4])
    c.hline(5, 42, 3, STEEL[6])
    c.hline(5, 42, 5, STEEL[3])
    # Top corner status beacons (left police blue, right alert red)
    c.rect(6, 1, 9, 3, OUT)
    c.rect(7, 2, 8, 3, GLASS[6])
    c.px(6, 2, BLUE[4])
    c.rect(38, 1, 41, 3, OUT)
    c.rect(39, 2, 40, 3, RED[4])
    c.px(39, 2, PINK[5])

    # Front header fascia (y=6..8)
    c.rect(4, 6, 43, 8, NAVY[2])
    c.hline(4, 43, 6, NAVY[4])
    # "NCPD // CASE" micro pixel glyph bars
    for gx in (7, 9, 11, 13):
        c.px(gx, 7, COOL[5])
    c.hline(17, 26, 7, GLASS[5])
    c.rect(36, 7, 40, 7, YEL[4])

    # Side armored frame pillars (x=4..5 and x=42..43)
    c.rect(4, 9, 5, 34, STEEL[3])
    c.vline(4, 9, 34, STEEL[5])
    c.rect(42, 9, 43, 34, STEEL[2])

    # Holo investigation screen recess (x=6..41, y=9..33)
    c.rect(6, 9, 41, 33, GLASS[0])
    c.frame(6, 9, 41, 33, BLUE[1])

    # Subtle cyber city sector grid & river map (x=15..32, y=10..32)
    for gx in range(16, 33, 4):
        c.vline(gx, 10, 32, BLUE[1])
    for gy in range(12, 33, 4):
        c.hline(15, 32, gy, BLUE[1])
    # Glowing teal canal / transit line across map
    c.line(16, 29, 24, 21, TEAL[2])
    c.line(24, 21, 31, 19, TEAL[3])
    c.line(20, 11, 25, 31, GLASS[2])

    # Mugshot Card 1 (top-left: x=7..14, y=11..19) - WANTED #1
    c.rect(7, 11, 14, 19, BLUE[2])
    c.hline(7, 14, 11, GLASS[5])
    c.rect(8, 12, 13, 17, GLASS[1])
    c.rect(10, 13, 11, 14, COOL[4])   # head silhouette
    c.rect(9, 15, 12, 17, NAVY[4])    # shoulders
    c.hline(8, 13, 18, RED[4])        # WANTED red bar

    # Mugshot Card 2 (bottom-left: x=7..14, y=22..30) - SUSPECT #2
    c.rect(7, 22, 14, 30, BLUE[2])
    c.hline(7, 14, 22, YEL[4])
    c.rect(8, 23, 13, 28, GLASS[1])
    c.rect(10, 24, 11, 25, YEL[5])
    c.rect(9, 26, 12, 28, TEAL[4])
    c.hline(8, 13, 29, COOL[3])

    # Mugshot / Evidence Card 3 (top-right: x=33..40, y=11..19)
    c.rect(33, 11, 40, 19, BLUE[2])
    c.hline(33, 40, 11, PINK[4])
    c.rect(34, 12, 39, 17, GLASS[1])
    c.rect(36, 13, 37, 14, COOL[4])
    c.rect(35, 15, 38, 17, PINK[3])
    c.hline(34, 39, 18, GLASS[5])

    # Lower-right forensics waveform / fingerprint box (x=33..40, y=23..31)
    c.rect(33, 23, 40, 31, NAVY[1])
    c.frame(33, 23, 40, 31, GLASS[3])
    for wx, wh in ((35, 2), (36, 4), (37, 3), (38, 5)):
        c.vline(wx, 30 - wh, 29, TEAL[4])

    # Red & magenta digital trace lines linking mugshots to map crime pins
    c.line(14, 15, 21, 16, RED[4])
    c.line(21, 16, 27, 23, RED[4])
    c.line(27, 23, 33, 15, PINK[4])
    c.line(14, 26, 20, 27, RED[3])
    c.line(20, 27, 27, 23, RED[4])
    c.line(27, 23, 33, 27, YEL[4])

    # Bright crime pins on map (drawn over trace lines for crispness)
    for px_x, px_y, core, halo in (
        (21, 16, YEL[5], ORG[4]),
        (27, 23, PINK[5], RED[4]),
        (20, 27, GLASS[6], GLASS[4]),
    ):
        c.rect(px_x - 1, px_y - 1, px_x + 1, px_y + 1, halo)
        c.px(px_x, px_y, core)

    # Protruding 3/4 control shelf / keyboard deck (x=3..44, y=34..39)
    c.rect(3, 34, 44, 37, STEEL[4])    # shelf top plane
    c.hline(3, 44, 34, STEEL[6])
    c.rect(8, 35, 22, 36, KURO[2])     # trackpad/keys
    c.hline(9, 21, 35, GLASS[5])
    c.rect(27, 35, 34, 36, YEL[3])     # case folder on ledge
    c.rect(37, 35, 40, 36, RED[4])     # alert key
    c.hline(3, 44, 38, STEEL[2])       # front shelf lip
    c.hline(3, 44, 39, OUT)

    # Heavy twin floor-bolted pedestals & cable spine (y=40..45)
    for lx in (6, 35):
        c.rect(lx, 40, lx + 6, 45, OUT)
        c.rect(lx + 1, 40, lx + 5, 43, NAVY[2])
        c.vline(lx + 1, 40, 43, NAVY[4])
        c.rect(lx, 44, lx + 6, 45, STEEL[3])
        c.px(lx + 1, 44, COOL[4])
        c.px(lx + 5, 44, COOL[3])
    # Central armored cable trunk
    c.rect(21, 40, 26, 44, KURO[2])
    c.vline(22, 40, 44, STEEL[3])
    c.vline(24, 40, 44, GLASS[4])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w02-pol-int.png — 48x32 (3x2, Class A)
# 취조실 스테인리스 테이블·수갑 고리: Bolted brushed-steel interrogation table with glowing recorder and two metal chairs.
# ---------------------------------------------------------------------------
def make_pol_int() -> Canvas:
    c = Canvas(3, 2)  # 48x32

    # Ground shadows under chairs & table
    c.rect(2, 25, 10, 27, NAVY[0])
    c.rect(37, 25, 45, 27, NAVY[0])
    c.rect(12, 27, 35, 29, NAVY[0])

    # Left chair (suspect chair facing right: x=2..10, y=8..26)
    c.rect(2, 8, 4, 25, OUT)           # high metal backrest
    c.rect(3, 9, 4, 18, STEEL[4])
    c.vline(3, 9, 18, STEEL[6])
    c.rect(4, 15, 10, 19, OUT)         # seat pad (3/4 top plane)
    c.rect(4, 16, 9, 18, NAVY[3])
    c.hline(4, 9, 16, NAVY[4])
    # Chair legs
    c.vline(3, 20, 25, STEEL[3])
    c.vline(9, 20, 25, STEEL[3])
    c.vline(8, 20, 25, OUT)
    c.hline(3, 9, 23, STEEL[2])

    # Right chair (detective chair facing left: x=37..45, y=8..26)
    c.rect(43, 8, 45, 25, OUT)         # backrest on right
    c.rect(43, 9, 44, 18, STEEL[3])
    c.vline(43, 9, 18, STEEL[5])
    c.rect(37, 15, 43, 19, OUT)        # seat pad
    c.rect(38, 16, 43, 18, NAVY[2])
    c.hline(38, 43, 16, NAVY[4])
    c.vline(38, 20, 25, STEEL[4])
    c.vline(39, 20, 25, OUT)
    c.vline(44, 20, 25, STEEL[2])
    c.hline(38, 44, 23, STEEL[2])

    # Central bolted brushed-steel interrogation table (x=11..36, y=7..28)
    # Table legs & bolted floor flanges first (y=19..28)
    for lx in (13, 31):
        c.rect(lx, 20, lx + 3, 27, OUT)
        c.rect(lx + 1, 20, lx + 2, 26, STEEL[3])
        c.vline(lx + 1, 20, 26, STEEL[5])
        # Heavy floor bolt flange
        c.rect(lx - 1, 26, lx + 4, 28, OUT)
        c.hline(lx, lx + 3, 27, STEEL[4])
        c.px(lx, 27, COOL[5])
        c.px(lx + 3, 27, COOL[3])
    # Under-table steel crossbeam
    c.rect(16, 23, 31, 24, KURO[2])
    c.hline(16, 31, 23, STEEL[2])

    # Tabletop outer frame (x=11..36, y=7..20)
    c.rect(11, 7, 36, 20, OUT)
    # 3/4 Brushed stainless steel top face (y=8..17)
    c.rect(12, 8, 35, 17, STEEL[5])
    c.hline(12, 35, 8, COOL[5])        # crisp top-left highlight
    c.vline(12, 8, 17, COOL[4])
    c.hline(12, 35, 17, STEEL[4])
    # Subtle diagonal brushed-steel sheen streaks (not pillowed!)
    c.line(15, 9, 19, 13, COOL[4])
    c.line(17, 9, 22, 14, STEEL[6])
    c.line(27, 11, 32, 16, STEEL[4])
    # Front steel apron elevation (y=18..19)
    c.hline(12, 35, 18, STEEL[2])
    c.hline(12, 35, 19, STEEL[3])
    for rx in (14, 23, 33):
        c.px(rx, 19, COOL[4])          # apron rivets

    # Bolted handcuff anchor ring & silver handcuffs on suspect (left) side
    c.rect(14, 12, 16, 14, STEEL[2])   # bolted anchor plate
    c.px(15, 12, COOL[5])              # U-ring highlight
    # Left & right cuff loops + chain link
    c.px(16, 13, STEEL[1])
    c.frame(16, 10, 18, 12, STEEL[1])
    c.px(17, 10, COOL[5])
    c.frame(17, 14, 19, 16, STEEL[1])
    c.px(18, 14, COOL[5])

    # Central glowing cyber interrogation recorder (x=21..26, y=11..15)
    c.rect(21, 11, 26, 15, KURO[1])
    c.hline(21, 26, 11, STEEL[3])
    c.px(22, 12, RED[4])               # REC glowing red dot
    c.px(22, 13, PINK[5])
    c.hline(24, 25, 12, GLASS[6])      # cyan voice level meter
    c.hline(23, 25, 14, TEAL[4])

    # Detective dossier folder & steel mug on right side (x=28..34)
    c.rect(28, 10, 33, 15, YEL[2])
    c.rect(29, 10, 33, 14, YEL[4])
    c.hline(30, 32, 12, RED[3])        # CONFIDENTIAL stamp bar
    # Steel coffee cup at top-right corner
    c.rect(31, 14, 33, 16, KURO[2])
    c.hline(31, 33, 14, COOL[4])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w02-pol-cell.png — 48x48 (3x3, Class A)
# 레이저 에너지 방벽 구치소 감방 문: Heavy armored jail frame projecting glowing translucent cyan plasma bars.
# ---------------------------------------------------------------------------
def make_pol_cell() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # Threshold shadow
    c.hline(2, 45, 46, NAVY[0])
    c.hline(4, 43, 47, OUT)

    # Outer armored bulkhead silhouette (x=2..45, y=2..45)
    c.rect(2, 2, 45, 45, OUT)

    # 3/4 Top bulkhead lintel plane (y=3..7)
    c.rect(3, 3, 44, 7, STEEL[4])
    c.hline(3, 44, 3, STEEL[6])
    c.hline(3, 44, 7, STEEL[3])
    # Top hazard chevrons on lintel deck
    for hx in range(8, 39, 6):
        c.rect(hx, 4, hx + 2, 6, YEL[4])
        c.rect(hx + 3, 4, hx + 5, 6, KURO[2])
    c.hline(3, 44, 8, OUT)             # plane break between top & front header

    # Front header armor beam (y=9..13)
    c.rect(3, 9, 44, 13, NAVY[2])
    c.hline(3, 44, 9, NAVY[4])
    # Central red/amber CELL LOCK status module
    c.rect(19, 9, 28, 12, KURO[1])
    c.rect(20, 10, 23, 11, RED[4])
    c.px(21, 10, PINK[5])
    c.rect(25, 10, 27, 11, YEL[4])
    c.hline(10, 37, 13, OUT)

    # Left armored pillar (x=3..10, y=9..44)
    c.rect(3, 9, 9, 44, STEEL[3])
    c.vline(3, 9, 44, STEEL[5])
    c.vline(9, 9, 44, STEEL[1])
    for py in (15, 25, 35):
        c.rect(4, py, 8, py + 4, NAVY[2])
        c.hline(4, 8, py, NAVY[4])
        c.px(5, py + 2, COOL[4])

    # Right armored pillar with biometric keypad lock (x=37..44, y=9..44)
    c.rect(38, 9, 44, 44, STEEL[2])
    c.vline(38, 9, 44, STEEL[4])
    c.vline(44, 9, 44, STEEL[1])
    # Biometric lock terminal on right pillar (x=39..43, y=20..31)
    c.rect(39, 20, 43, 31, KURO[0])
    c.rect(40, 21, 42, 24, GLASS[5])   # holo scanner screen
    c.px(40, 21, GLASS[6])
    c.px(41, 26, RED[4])               # locked LED
    c.px(42, 26, GRN[3])
    for ky in (28, 30):
        c.px(40, ky, COOL[3])
        c.px(42, ky, COOL[3])

    # Interior doorway recess & threshold floor (x=10..37, y=14..44)
    c.rect(10, 14, 37, 38, GLASS[0])   # deep dark cyan-tinted cell interior air
    # 3/4 Visible steel threshold floor plate (y=39..44)
    c.rect(10, 39, 37, 43, STEEL[2])
    c.hline(10, 37, 39, GLASS[3])      # cyan plasma spill on floor threshold
    c.hline(10, 37, 44, KURO[1])

    # Subtle horizontal containment field scanlines across doorway
    for fy in (19, 26, 33):
        c.hline(11, 36, fy, GLASS[2])
        c.hline(11, 36, fy + 1, TEAL[1])

    # 5 Vertical glowing cyan plasma barrier bars (x = 13, 18, 23, 28, 33)
    for bx in (13, 18, 23, 28, 33):
        # Top & bottom emitter sockets
        c.rect(bx - 1, 14, bx + 2, 15, STEEL[4])
        c.rect(bx - 1, 40, bx + 2, 41, STEEL[3])
        # Outer plasma glow aura (1px each side)
        c.vline(bx - 1, 16, 39, GLASS[3])
        c.vline(bx + 2, 16, 39, GLASS[3])
        # High-energy cyan plasma core (2px wide)
        c.vline(bx, 16, 39, GLASS[6])
        c.vline(bx + 1, 16, 39, GLASS[5])
        # Pure white-cyan hot nodes at emitter mouths & field intersections
        for ny in (16, 19, 26, 33, 39):
            c.px(bx, ny, COOL[5])
            c.px(bx + 1, ny, TEAL[5])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w02-pol-cot.png — 32x32 (2x2, Class A)
# 구치소 벽부형 철제 간이 침상: Spartan grey steel holding-cell bunk with thin navy mattress pad.
# ---------------------------------------------------------------------------
def make_pol_cot() -> Canvas:
    c = Canvas(2, 2)  # 32x32

    # Under-bunk dark floor shadow
    c.rect(3, 25, 28, 28, NAVY[0])
    c.hline(4, 27, 29, OUT)

    # Rear wall-mount steel rail & diagonal suspension brackets (y=3..9)
    c.rect(3, 3, 28, 8, OUT)
    c.rect(4, 4, 27, 7, STEEL[3])
    c.hline(4, 27, 4, STEEL[5])        # top edge of wall cleat
    for rx in (6, 12, 19, 25):
        c.px(rx, 5, COOL[4])           # heavy wall anchor bolts
        c.px(rx, 6, KURO[1])
    # Left & right angled support gussets/chains from wall rail to cot frame
    c.line(5, 6, 5, 10, STEEL[5])
    c.line(6, 6, 6, 10, STEEL[2])
    c.line(25, 6, 25, 10, STEEL[4])
    c.line(26, 6, 26, 10, STEEL[2])

    # Main 3/4 bunk frame (x=2..29, y=8..23)
    c.rect(2, 8, 29, 23, OUT)
    # Outer steel bed deck rim (top plane y=9..19)
    c.rect(3, 9, 28, 19, STEEL[4])
    c.hline(3, 28, 9, STEEL[6])
    c.vline(3, 9, 19, STEEL[5])
    c.vline(28, 9, 19, STEEL[2])

    # Thin institutional navy mattress pad inset (x=4..27, y=10..18)
    c.rect(4, 10, 27, 18, NAVY[3])
    c.hline(4, 27, 10, NAVY[4])        # top-left directional highlight
    c.vline(4, 10, 18, NAVY[4])
    c.hline(4, 27, 18, NAVY[1])        # lower mattress crease
    # Quilted detention pad seam channels
    for sx in (13, 18, 23):
        c.vline(sx, 11, 17, NAVY[2])

    # Flat grey-white institutional pillow on left (x=5..10, y=11..17)
    c.rect(5, 11, 10, 17, COOL[3])
    c.hline(5, 10, 11, COOL[5])
    c.vline(5, 11, 17, COOL[4])
    c.hline(5, 10, 17, COOL[1])
    c.vline(10, 11, 17, COOL[2])

    # Folded dark slate blanket strip on right end (x=23..26, y=10..18)
    c.rect(23, 10, 26, 18, TILE[2])
    c.vline(23, 10, 18, TILE[4])

    # Front steel apron elevation (y=20..22)
    c.hline(3, 28, 19, OUT)            # crisp top/front plane break
    c.rect(3, 20, 28, 22, STEEL[2])
    c.hline(3, 28, 20, STEEL[3])
    # Stenciled yellow cell-bunk ID tag ("B-04") on front rail
    c.rect(13, 20, 18, 21, YEL[3])
    c.px(14, 20, YEL[5])
    c.px(17, 20, KURO[1])
    for rx in (5, 26):
        c.px(rx, 21, COOL[4])

    # Sturdy bolted corner legs (y=23..28)
    for lx in (3, 25):
        c.rect(lx, 23, lx + 3, 28, OUT)
        c.rect(lx + 1, 24, lx + 2, 27, STEEL[3])
        c.vline(lx + 1, 24, 27, STEEL[5])
        c.px(lx + 1, 27, COOL[4])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w02-pol-arm.png — 48x48 (3x3, Class A)
# 특수기동대 진압방패·라이플 무기고 랙: Locked steel tactical rack holding transparent riot shields and pulse carbines.
# ---------------------------------------------------------------------------
def make_pol_arm() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # Floor shadow
    c.hline(3, 44, 46, NAVY[0])
    c.hline(5, 42, 47, OUT)

    # Outer tactical cabinet silhouette (x=3..44, y=2..45)
    c.rect(3, 2, 44, 45, OUT)

    # 3/4 Top armor roof plane (y=3..7)
    c.rect(4, 3, 43, 7, STEEL[4])
    c.hline(4, 43, 3, STEEL[6])
    c.vline(4, 3, 7, STEEL[5])
    c.hline(4, 43, 7, STEEL[3])
    # Top ventilation louvers & tactical amber security beacon
    for vx in range(7, 21, 3):
        c.hline(vx, vx + 1, 5, KURO[2])
    c.rect(37, 4, 40, 6, ORG[4])
    c.px(38, 4, YEL[5])
    c.hline(4, 43, 8, OUT)

    # Front header bar (y=9..11)
    c.rect(4, 9, 43, 11, NAVY[2])
    c.hline(4, 43, 9, NAVY[4])
    c.hline(7, 17, 10, COOL[4])        # "SWAT // ARMORY" stencil bar
    c.hline(32, 40, 10, GLASS[5])

    # Outer vertical steel posts & center divider (y=12..38)
    c.rect(4, 12, 5, 38, STEEL[3])
    c.vline(4, 12, 38, STEEL[5])
    c.rect(42, 12, 43, 38, STEEL[2])
    c.rect(23, 12, 24, 38, STEEL[3])

    # Dark perforated tactical backplate inside both bays (x=6..22, x=25..41, y=12..37)
    for bx0, bx1 in ((6, 22), (25, 41)):
        c.rect(bx0, 12, bx1, 37, KURO[1])
        for py in range(14, 37, 4):
            for px_x in range(bx0 + 2, bx1, 3):
                c.px(px_x, py, KURO[2])

    # LEFT BAY (x=7..21, y=14..36): Two polycarbonate NCPD Riot Shields
    for sx, sy in ((7, 14), (13, 15)):
        # Shield outer dark bumper rim
        c.rect(sx, sy, sx + 7, sy + 19, OUT)
        # Top & bottom navy tactical bumper caps
        c.rect(sx + 1, sy + 1, sx + 6, sy + 3, NAVY[3])
        c.hline(sx + 1, sx + 6, sy + 1, NAVY[5])
        c.rect(sx + 1, sy + 16, sx + 6, sy + 18, NAVY[2])
        # Translucent cyan-tinted ballistic polycarbonate body
        c.rect(sx + 1, sy + 4, sx + 6, sy + 15, GLASS[3])
        c.vline(sx + 1, sy + 4, sy + 15, GLASS[5])
        # Crisp diagonal specular reflection across shield face
        c.line(sx + 2, sy + 5, sx + 5, sy + 8, GLASS[6])
        c.px(sx + 2, sy + 5, COOL[5])
        # Viewport visor slot & white "NCPD" stripe across middle
        c.rect(sx + 2, sy + 6, sx + 5, sy + 7, GLASS[1])
        c.hline(sx + 2, sx + 5, sy + 10, COOL[5])
        c.hline(sx + 2, sx + 5, sy + 11, BLUE[4])

    # RIGHT BAY (x=26..40, y=13..36): Three vertical Pulse Carbines racked cleanly
    c.hline(26, 40, 15, STEEL[2])      # upper barrel rest bracket
    c.hline(26, 40, 35, STEEL[3])      # lower buttstock tray
    for rx in (27, 32, 37):
        # Barrel & muzzle brake
        c.vline(rx + 1, 13, 18, STEEL[4])
        c.px(rx + 1, 13, COOL[5])
        # Handguard & glowing cyan plasma coil
        c.rect(rx, 19, rx + 2, 27, KURO[3])
        c.vline(rx, 19, 27, STEEL[4])
        c.vline(rx + 1, 20, 23, GLASS[6])  # glowing pulse cell!
        c.px(rx + 1, 24, ORG[4])           # chamber status dot
        # Receiver, magazine & tactical stock
        c.rect(rx, 28, rx + 2, 31, STEEL[2])
        c.px(rx + 2, 29, KURO[4])          # angled mag
        c.rect(rx, 32, rx + 2, 35, NAVY[2])
        c.px(rx, 34, NAVY[4])

    # Electronically locked horizontal retention bar across middle (y=25..26)
    c.hline(5, 42, 25, STEEL[5])
    c.hline(5, 42, 26, STEEL[2])
    # Central biometric lock housing (x=21..26, y=23..28)
    c.rect(21, 23, 26, 28, OUT)
    c.rect(22, 24, 25, 27, NAVY[2])
    c.px(22, 25, GLASS[6])
    c.px(23, 25, GLASS[5])
    c.px(25, 25, RED[4])               # ARMED lock LED

    # Lower armored ammo drawer base (y=38..45)
    c.hline(4, 43, 38, OUT)
    c.rect(4, 39, 43, 44, NAVY[2])
    c.hline(4, 43, 39, STEEL[4])
    # Two drawer pulls
    c.rect(11, 41, 17, 42, STEEL[4])
    c.rect(30, 41, 36, 42, STEEL[4])
    # Yellow/dark caution trim at kickplate (y=44)
    for hx in range(5, 42, 4):
        c.hline(hx, hx + 1, 44, YEL[4])
        c.hline(hx + 2, min(42, hx + 3), 44, KURO[1])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w02-pol-mug.png — 32x48 (2x3, Class A)
# 신체 스캔 머그샷 촬영 배경대: Height-chart illuminated booking backdrop with biometric camera tripod.
# ---------------------------------------------------------------------------
def make_pol_mug() -> Canvas:
    c = Canvas(2, 3)  # 32x48

    # Rear height-chart unit shadow & platform base (x=4..27, y=32..39)
    c.rect(4, 32, 27, 39, OUT)
    c.rect(5, 33, 26, 37, KURO[2])     # 3/4 rubberized standing mat top plane
    c.hline(5, 26, 33, STEEL[3])
    c.hline(5, 26, 38, STEEL[2])       # platform front lip
    # Yellow painted foot-placement markers on mat
    c.rect(12, 34, 14, 36, YEL[4])
    c.rect(17, 34, 19, 36, YEL[4])

    # Rear illuminated height-chart wall backdrop (x=4..27, y=2..32)
    c.rect(4, 2, 27, 32, OUT)
    # 3/4 Top light-hood plane (y=3..6)
    c.rect(5, 3, 26, 5, STEEL[4])
    c.hline(5, 26, 3, STEEL[6])
    # Downward LED light bar under hood (y=6)
    c.hline(5, 26, 6, GLASS[6])
    c.hline(7, 24, 6, COOL[5])

    # Side steel pillars of backdrop (x=5..6, x=25..26)
    c.rect(5, 7, 6, 31, NAVY[2])
    c.vline(5, 7, 31, NAVY[4])
    c.rect(25, 7, 26, 31, NAVY[1])

    # Illuminated height chart board (x=7..24, y=7..31)
    c.rect(7, 7, 24, 31, COOL[4])
    c.hline(7, 24, 7, COOL[5])
    # NCPD navy header band (y=8..10)
    c.rect(8, 8, 23, 10, NAVY[2])
    c.hline(9, 14, 9, COOL[5])         # "NCPD" pixel glyph bar
    c.hline(17, 22, 9, GLASS[5])       # "BOOKING" bar

    # Horizontal metric ruler lines & side tick marks (y=12..30)
    for ry in range(13, 31, 3):
        c.hline(8, 23, ry, COOL[2])
        c.hline(8, 9, ry, KURO[2])     # bold left ruler ticks
        c.hline(22, 23, ry, KURO[2])   # bold right ruler ticks
        c.px(10, ry - 1, STEEL[3])     # micro height numerals

    # Glowing cyan biometric body-scan laser & face target reticle (y=14..21)
    c.hline(8, 23, 17, GLASS[5])
    c.hline(11, 20, 17, TEAL[5])
    # Corner reticle brackets
    for rx, ry, dx, dy in ((12, 13, 1, 1), (19, 13, -1, 1), (12, 20, 1, -1), (19, 20, -1, -1)):
        c.px(rx, ry, GLASS[4])
        c.px(rx + dx, ry, GLASS[4])
        c.px(rx, ry + dy, GLASS[4])

    # Foreground 3/4 Biometric Camera on splayed steel tripod (x=9..22, y=26..46)
    # Tripod legs splayed cleanly over platform edge onto floor (y=34..46)
    c.line(15, 34, 9, 45, OUT)
    c.line(16, 34, 10, 45, STEEL[4])
    c.line(16, 34, 22, 45, OUT)
    c.line(15, 34, 21, 45, STEEL[3])
    c.vline(15, 34, 46, OUT)
    c.vline(16, 34, 46, STEEL[5])
    # Rubber tripod feet + ground shadow
    for fx, fy in ((9, 45), (15, 46), (21, 45)):
        c.rect(fx, fy, fx + 1, fy + 1, KURO[1])

    # Camera head housing (3/4 top face + front lens cluster: x=11..20, y=25..33)
    c.rect(11, 25, 20, 33, OUT)
    c.rect(12, 26, 19, 28, STEEL[4])   # camera top plane
    c.hline(12, 19, 26, STEEL[6])
    c.px(18, 27, GRN[4])               # top ready LED
    c.rect(12, 29, 19, 32, NAVY[2])    # camera front face
    # Primary cyan biometric lens + red laser rangefinder
    c.rect(13, 29, 16, 32, KURO[1])
    c.rect(14, 30, 15, 31, GLASS[5])
    c.px(14, 30, COOL[5])
    c.px(18, 30, RED[4])
    c.px(18, 31, PINK[5])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w02-pol-evid.png — 48x48 (3x3, Class A)
# 증거물 밀봉 보관 번호표 선반: Metal evidence shelving lined with barcoded plastic totes and tagged bags.
# ---------------------------------------------------------------------------
def make_pol_evid() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # Floor shadow
    c.hline(3, 44, 46, NAVY[0])
    c.hline(5, 42, 47, OUT)

    # Outer steel shelving rack silhouette (x=3..44, y=3..45)
    c.rect(3, 3, 44, 45, OUT)

    # 3/4 Top shelf roof deck (y=4..9)
    c.rect(4, 4, 43, 8, STEEL[4])
    c.hline(4, 43, 4, STEEL[6])
    c.vline(4, 4, 8, STEEL[5])
    c.hline(4, 43, 8, STEEL[3])
    c.hline(4, 43, 9, OUT)

    # Top-deck items: sealed evidence lockbox + yellow crime-scene marker "#1"
    c.rect(8, 2, 19, 7, OUT)
    c.rect(9, 3, 18, 4, NAVY[4])       # box lid top
    c.rect(9, 5, 18, 6, NAVY[2])       # box front
    c.hline(12, 15, 5, RED[4])         # red tamper seal
    # Yellow A-frame evidence number tent (#1)
    c.rect(25, 3, 29, 7, OUT)
    c.rect(26, 4, 28, 6, YEL[4])
    c.px(26, 4, YEL[5])
    c.vline(27, 5, 6, KURO[1])
    # Top right rolled blueprint / tube container
    c.rect(33, 4, 40, 7, OUT)
    c.rect(34, 5, 39, 6, COOL[3])
    c.vline(35, 5, 6, RED[4])

    # Dark interior backing & rear uprights for 3 shelf bays (y=10..43)
    c.rect(6, 10, 41, 43, KURO[1])
    c.vline(23, 10, 43, KURO[2])       # rear center support post

    # Left & right front steel uprights (x=4..5, x=42..43)
    c.rect(4, 9, 5, 45, STEEL[4])
    c.vline(4, 9, 45, STEEL[5])
    c.rect(42, 9, 43, 45, STEEL[3])
    for py in range(11, 44, 4):
        c.px(5, py, KURO[1])           # punched rack slot holes
        c.px(42, py, KURO[1])

    # Helper to draw crisp shelf deck beam
    def draw_shelf_beam(sy: int) -> None:
        c.hline(6, 41, sy - 1, STEEL[4])  # inner shelf floor lip
        c.hline(4, 43, sy, STEEL[5])      # front beam highlight
        c.hline(4, 43, sy + 1, STEEL[2])  # front beam shadow
        c.hline(4, 43, sy + 2, OUT)
        # Shelf bay barcode stickers
        c.rect(11, sy, 15, sy + 1, COOL[5])
        c.px(12, sy, KURO[1])
        c.px(14, sy, KURO[1])
        c.rect(31, sy, 35, sy + 1, YEL[4])
        c.px(33, sy, KURO[1])

    # --- BAY 1 (y=10..19): Two barcoded navy/blue plastic totes + yellow marker ---
    for tx, col_top, col_body in ((7, BLUE[4], BLUE[2]), (20, NAVY[4], NAVY[2])):
        c.rect(tx, 11, tx + 10, 18, OUT)
        c.rect(tx + 1, 12, tx + 9, 13, col_top)       # lid lip
        c.rect(tx + 1, 14, tx + 9, 18, col_body)      # tote front
        c.vline(tx + 5, 12, 15, RED[4])               # red EVIDENCE tamper tape
        c.rect(tx + 2, 15, tx + 7, 17, COOL[5])       # white barcode sticker
        c.px(tx + 3, 16, KURO[1])
        c.px(tx + 5, 16, KURO[1])
        c.px(tx + 6, 16, KURO[2])
    # Yellow evidence number card #2 on right of Bay 1
    c.rect(34, 13, 39, 18, OUT)
    c.rect(35, 14, 38, 17, YEL[4])
    c.hline(35, 38, 14, YEL[5])
    c.px(36, 15, KURO[1])
    c.px(37, 16, KURO[1])
    draw_shelf_beam(19)

    # --- BAY 2 (y=22..31): Clear/cyan tagged evidence bags + steel pistol box ---
    # Bag 1 (confiscated cyberdeck with magenta chip)
    c.rect(7, 23, 16, 30, OUT)
    c.rect(8, 24, 15, 29, GLASS[3])
    c.hline(8, 15, 24, RED[4])         # heat-seal red zip top
    c.vline(8, 25, 29, GLASS[5])
    c.rect(10, 26, 13, 28, KURO[2])    # item inside bag
    c.px(11, 27, PINK[5])              # glowing neural chip
    c.rect(13, 25, 15, 26, ORG[4])     # orange evidence tag
    # Bag 2 (confiscated sidearm silhouette)
    c.rect(17, 23, 26, 30, OUT)
    c.rect(18, 24, 25, 29, GLASS[4])
    c.hline(18, 25, 24, RED[4])
    c.hline(20, 23, 26, KURO[1])       # pistol barrel inside bag
    c.vline(20, 26, 28, KURO[1])
    c.rect(23, 27, 25, 28, YEL[4])     # yellow tag
    # Steel hardcase lockbox on right (x=28..40)
    c.rect(28, 24, 40, 30, OUT)
    c.rect(29, 25, 39, 26, STEEL[5])
    c.rect(29, 27, 39, 29, STEEL[2])
    c.rect(32, 27, 36, 28, COOL[5])    # barcode
    c.px(34, 27, RED[4])
    draw_shelf_beam(31)

    # --- BAY 3 (y=34..42): Large archive crates with barcodes & bio-seal ---
    # Left teal-slate archive crate
    c.rect(7, 34, 22, 41, OUT)
    c.rect(8, 35, 21, 36, TEAL[3])
    c.rect(8, 37, 21, 41, TEAL[1])
    c.rect(10, 38, 17, 40, COOL[5])    # wide barcode label
    for bx in (11, 13, 14, 16):
        c.vline(bx, 38, 39, KURO[1])
    c.vline(19, 35, 39, ORG[4])        # amber tamper seal
    # Right navy evidence crate
    c.rect(25, 34, 40, 41, OUT)
    c.rect(26, 35, 39, 36, NAVY[4])
    c.rect(26, 37, 39, 41, NAVY[2])
    c.rect(28, 38, 35, 40, COOL[5])
    for bx in (29, 31, 33, 34):
        c.vline(bx, 38, 39, KURO[1])
    c.rect(37, 37, 38, 39, RED[4])
    draw_shelf_beam(42)

    return c


# ---------------------------------------------------------------------------
# 9. cp-w02-pol-bar.png — 48x16 (3x1, Class A)
# 경광등 경찰 통제선 바리케이드: Portable blue-and-white armored police street barrier with flashing beacon.
# ---------------------------------------------------------------------------
def make_pol_bar() -> Canvas:
    c = Canvas(3, 1)  # 48x16

    # Ground contact line
    c.hline(2, 45, 15, OUT)

    # Heavy splayed steel skid feet (left, center, right: y=12..15)
    for fx in (3, 21, 39):
        c.rect(fx, 12, fx + 5, 15, OUT)
        c.rect(fx + 1, 13, fx + 4, 14, STEEL[3])
        c.px(fx + 1, 13, STEEL[5])

    # Main 3/4 armored barrier body (x=2..45, y=3..13)
    c.rect(2, 3, 45, 13, OUT)

    # 3/4 Top rail plane (y=4..5): alternating white & police blue blocks
    for tx in range(3, 45):
        band = ((tx - 3) // 6) % 2
        c.px(tx, 4, COOL[5] if band == 0 else BLUE[4])
        c.px(tx, 5, COOL[3] if band == 0 else BLUE[3])
    c.hline(3, 44, 6, OUT)             # crisp top/front plane break

    # Flashing police beacons mounted on top rail (y=0..4)
    # Left Blue/Cyan Strobe Beacon (x=6..11)
    c.rect(6, 0, 11, 4, OUT)
    c.rect(7, 1, 10, 3, BLUE[4])
    c.rect(8, 1, 9, 2, GLASS[6])       # hot cyan-white flash core
    c.px(8, 1, COOL[5])
    # Right Red/Magenta Pursuit Strobe Beacon (x=36..41)
    c.rect(36, 0, 41, 4, OUT)
    c.rect(37, 1, 40, 3, RED[4])
    c.rect(38, 1, 39, 2, PINK[5])      # hot strobe core
    c.px(38, 1, YEL[5])

    # Front angled armor plate (y=7..12): crisp blue-and-white police chevrons + central cyan LED line
    for y in range(7, 13):
        for x in range(3, 45):
            # Left & right end bumper caps
            if x <= 5 or x >= 42:
                c.px(x, y, STEEL[3] if x <= 5 else STEEL[2])
            else:
                stripe = ((x + (y - 7)) // 5) % 2
                if stripe == 0:
                    col = COOL[4] if y <= 9 else COOL[3]
                else:
                    col = BLUE[3] if y <= 9 else NAVY[2]
                c.px(x, y, col)

    # Central dark-framed glowing cyan "POLICE LINE" holo LED bar (x=11..36, y=8..10)
    c.rect(11, 8, 36, 10, NAVY[0])
    c.hline(12, 35, 9, GLASS[6])
    for dx in (15, 20, 27, 32):
        c.px(dx, 9, BLUE[4])           # segmented police pulse breaks
    # Central silver/gold badge rivet
    c.rect(23, 8, 24, 10, YEL[4])
    c.px(23, 8, YEL[5])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w02-pol-seal.png — 48x32 (3x2, Class C, decal=true)
# 경찰국 로비 바닥 엠블럼(바닥): Walkable inlaid blue-and-silver cyber police precinct floor crest.
# ---------------------------------------------------------------------------
def make_pol_seal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cx, cy = 23.5, 15.5
    rx_out, ry_out = 21.5, 13.8  # foreshortened ~3:2 ellipse for flat 3/4 floor perspective!

    for y in range(c.h):
        for x in range(c.w):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue

            r = math.sqrt(r2)
            # Directional top-left floor sheen bias
            lit = (dx + dy) < -0.15

            if r >= 0.91:
                # Outer inlaid dark grout seam
                c.px(x, y, TILE[0])
            elif r >= 0.78:
                # Brushed silver-steel outer ring with compass ticks
                if abs(dx) < 0.08 or abs(dy) < 0.11:
                    c.px(x, y, YEL[3])         # 4 cardinal brass inlay accents
                else:
                    c.px(x, y, STEEL[4] if lit else STEEL[3])
            elif r >= 0.72:
                # Inner bevel ring
                c.px(x, y, TILE[1])
            else:
                # Deep inlaid NCPD navy-blue floor enamel field
                base = NAVY[2] if lit else NAVY[1]
                # Subtle radial cyber circuit lines
                if abs(abs(dx) - abs(dy)) < 0.055 and r > 0.42:
                    base = BLUE[2]
                c.px(x, y, base)

    # Corner octagonal brass/silver floor studs along outer ring
    for sx, sy in ((9, 6), (38, 6), (9, 25), (38, 25)):
        c.px(sx, sy, COOL[3])

    # Central foreshortened NCPD Shield & Cyber Star Crest (x=15..32, y=7..24)
    # Shield silhouette (wider at top y=8..15, tapering cleanly to bottom point at x=23..24, y=23)
    for y in range(8, 24):
        if y <= 14:
            half = 8
        else:
            half = max(1, 8 - (y - 14))
        x0 = 24 - half
        x1 = 23 + half
        for x in range(x0, x1 + 1):
            is_edge = x in (x0, x1) or y == 8 or (y >= 15 and x in (x0 + 1, x1 - 1) and y == 23)
            if y == 8:
                c.px(x, y, COOL[3])            # top silver inlay border
            elif is_edge:
                c.px(x, y, STEEL[4] if x < 24 else STEEL[3])
            else:
                # Interior of shield: split navy/blue heraldic enamel
                c.px(x, y, BLUE[3] if x < 24 else BLUE[2])

    # Gold/brass inner chevron & star points inside shield
    c.hline(18, 29, 10, YEL[3])
    c.vline(23, 10, 20, COOL[3])
    c.vline(24, 10, 20, STEEL[4])
    c.hline(19, 28, 14, COOL[3])
    c.line(20, 12, 27, 17, STEEL[4])
    c.line(27, 12, 20, 17, STEEL[4])

    # Glowing-inlaid cyan cyber core jewel at center of star (x=22..25, y=13..16)
    c.rect(22, 13, 25, 16, GLASS[3])
    c.rect(23, 14, 24, 15, GLASS[5])
    c.px(23, 14, COOL[4])

    # Lower inlaid silver ribbon banner across crest ("NCPD" pixel ticks: x=14..33, y=20..22)
    c.rect(14, 20, 33, 22, TILE[1])
    c.hline(15, 32, 21, STEEL[4])
    for gx in (17, 19, 22, 25, 28, 30):
        c.px(gx, 21, NAVY[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w02-pol-desk", 4, 2, "Class A", make_pol_desk),
    ("cp-w02-pol-board", 3, 3, "Class A", make_pol_board),
    ("cp-w02-pol-int", 3, 2, "Class A", make_pol_int),
    ("cp-w02-pol-cell", 3, 3, "Class A", make_pol_cell),
    ("cp-w02-pol-cot", 2, 2, "Class A", make_pol_cot),
    ("cp-w02-pol-arm", 3, 3, "Class A", make_pol_arm),
    ("cp-w02-pol-mug", 2, 3, "Class A", make_pol_mug),
    ("cp-w02-pol-evid", 3, 3, "Class A", make_pol_evid),
    ("cp-w02-pol-bar", 3, 1, "Class A", make_pol_bar),
    ("cp-w02-pol-seal", 3, 2, "Class C (decal)", make_pol_seal),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha values {alphas}"
    mask = buf[:, :, 3] == 255
    opaque = buf[mask][:, :3]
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
        "Cyberpunk City cp02_corp_clinic_netrunner - Batch cp02_b05 NCPD Precinct, Interrogation & Cells (4x QA + 1x | fable-city.json)",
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

        short_id = item_id.replace("cp-w02-", "")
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
