#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W03 batch w03_b09.

Slug: w03_herbology_forest_grounds / Batch: w03_b09
Title: 마법 역·증기기관차 플랫폼·짐수레 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGBA, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% visible top plane + detailed front elevation,
             top-left daylight, soft bottom-right contact shadow; Class C decals flat on ground)
"""
from __future__ import annotations

import json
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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
# 1. wz-w03-stn-trolley (2x2 = 32x32, Class A)
# Brass luggage trolley stacked with leather wizard trunk, books, and white owl cage.
# ---------------------------------------------------------------------------
def make_stn_trolley() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    blu = R["blue"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ink = R["ink"]

    # Soft bottom-right ground contact shadow
    c.ellipse(17.5, 28.5, 12.2, 2.2, asp[1])
    c.ellipse(17.0, 28.2, 10.2, 1.6, asp[0])

    # Far-side rear trolley wheels peeking behind deck
    for rx in (10, 24):
        c.rect(rx - 1, 24, rx + 2, 26, kur[1])
        c.hline(rx, rx + 1, 25, stl[2])

    # Left upright 3/4 arched brass push-handle (x=2..6, y=8..24)
    # Back upright bar
    c.vline(5, 8, 21, yel[0])
    c.vline(6, 9, 21, org[2])
    # Top arched crossbar grip
    c.hline(3, 5, 8, yel[0])
    c.hline(3, 5, 9, yel[5])
    c.px(2, 9, yel[0])
    c.px(6, 8, yel[3])
    # Front sunlit upright bar
    c.vline(2, 10, 24, yel[0])
    c.vline(3, 10, 24, yel[5])
    c.vline(4, 10, 23, yel[2])
    # Horizontal brass mid-brace on handle
    c.hline(3, 5, 15, yel[4])
    c.hline(3, 5, 16, yel[1])

    # Trolley slatted oak & brass flatbed deck (x=3..29, y=21..25)
    # Right curved brass toe bumper
    c.vline(29, 19, 23, yel[0])
    c.vline(28, 18, 24, yel[4])
    c.px(27, 18, yel[5])
    c.px(27, 17, yel[0])
    c.px(28, 17, yel[0])
    # Deck planks & brass side rail
    c.rect(4, 21, 27, 22, ced[3])
    c.hline(4, 27, 21, ced[4])
    c.hline(3, 28, 23, yel[4])  # gleaming sunlit brass deck rail
    c.hline(3, 28, 24, org[1])  # lower brass rail shade
    c.hline(4, 27, 25, kur[0])  # undercarriage shadow

    # Front spoked cast-iron wheels with gleaming brass hubs (cx=9 and cx=23, cy=27)
    for wcx in (9, 23):
        c.ellipse(wcx, 27.0, 3.2, 3.2, kur[0])
        c.ellipse(wcx, 27.0, 2.3, 2.3, kur[3])
        # Spoke gaps & rim highlights
        c.px(wcx - 1, 25, stl[4])
        c.px(wcx, 25, stl[5])
        c.px(wcx - 2, 27, stl[4])
        c.px(wcx + 1, 28, kur[1])
        c.px(wcx - 1, 26, kur[0])
        c.px(wcx + 1, 26, kur[0])
        c.px(wcx - 1, 28, kur[0])
        # Brass axle cap
        c.px(wcx, 27, yel[5])
        c.px(wcx + 1, 27, yel[3])

    # --- Heavy Leather Wizard Steamer Trunk (x=6..26, y=12..22) ---
    c.rect(6, 12, 26, 22, dkw[0])
    # 3/4 Top Lid Surface (y=13..16 -> 4px flat top + 1px front lip)
    c.rect(7, 13, 25, 15, cha[4])
    c.hline(7, 25, 13, cha[5])  # top-left lit bevel
    c.vline(7, 13, 16, cha[5])
    c.hline(7, 25, 16, ced[5])  # crisp front lid lip
    # Front elevation of trunk (y=17..21)
    c.hline(7, 25, 17, dkw[0])  # lid seam
    c.rect(7, 18, 25, 21, wod[2])
    c.hline(7, 25, 18, cha[3])
    c.vline(7, 18, 21, wod[3])

    # Polished brass corner brackets on trunk
    for bx in (7, 24):
        c.rect(bx, 13, bx + 1, 14, yel[4])
        c.px(bx, 13, yel[5])
        c.rect(bx, 16, bx + 1, 17, yel[4])
        c.rect(bx, 20, bx + 1, 21, yel[3])

    # Twin vertical buckled leather straps wrapping 3/4 top + front (x=10..11, x=20..21)
    for sx in (10, 20):
        c.rect(sx, 13, sx + 1, 16, ced[5])  # top strap
        c.vline(sx + 1, 13, 16, ced[4])
        c.rect(sx, 17, sx + 1, 21, ced[3])  # front strap
        c.rect(sx, 18, sx + 1, 19, yel[4])  # brass belt buckle
        c.px(sx, 18, yel[5])

    # Center brass trunk lock clasp & crimson Hogwarts luggage tag
    c.rect(15, 16, 17, 19, yel[4])
    c.px(15, 16, yel[5])
    c.px(16, 18, dkw[0])  # keyhole
    # Tiny crimson-and-gold house tag dangling beside left strap
    c.px(13, 18, red[3])
    c.px(13, 19, red[4])
    c.px(12, 19, yel[4])

    # --- Stack of Two Spellbooks on Right of Trunk Top (x=18..26, y=7..13) ---
    # Lower sapphire-bound spellbook (x=18..26, y=10..13)
    c.rect(18, 10, 26, 13, blu[0])
    c.rect(19, 10, 25, 11, blu[3])  # 3/4 top cover
    c.hline(19, 24, 10, blu[4])
    c.hline(19, 25, 12, cre[5])     # cream page edges
    c.px(19, 12, yel[4])            # gold spine band
    c.px(25, 12, cre[6])
    # Upper crimson grimoire slightly offset (x=19..25, y=7..10)
    c.rect(19, 7, 25, 10, mapl[0])
    c.rect(20, 7, 24, 8, red[3])    # 3/4 top crimson cover
    c.px(20, 7, red[4])
    c.px(22, 8, yel[5])             # tiny gold rune clasp on cover
    c.hline(20, 24, 9, cre[6])      # gilt/cream pages
    c.px(20, 9, yel[4])

    # --- Domed White Wrought-Wire Cage with Snowy Owl (x=7..18, y=1..14) ---
    # Brass tray base resting on trunk lid (x=8..17, y=12..14)
    c.rect(8, 12, 17, 14, yel[0])
    c.hline(9, 16, 12, yel[5])
    c.hline(9, 16, 13, yel[3])
    c.px(8, 13, yel[4])

    # Brass hanging ring finial at cage apex (x=12..13, y=1..2)
    c.hline(12, 13, 1, yel[5])
    c.px(11, 2, yel[3])
    c.hline(12, 13, 2, yel[4])
    c.px(14, 2, yel[2])

    # Domed cage interior silhouette (dark airy depth behind owl & white bars)
    c.ellipse(12.5, 7.5, 4.6, 4.8, ink[1])
    c.rect(8, 7, 17, 11, ink[1])

    # Tiny wooden perch inside cage
    c.hline(9, 16, 10, ced[3])

    # Snowy White Owl perched inside (x=10..15, y=5..11)
    # Plump white body & head
    c.rect(11, 5, 14, 10, whi[5])
    c.hline(11, 13, 5, whi[6])  # bright snowy crown
    c.vline(11, 6, 9, whi[6])   # sunlit breast
    c.vline(14, 7, 10, whi[3])  # shaded folded right wing
    c.px(10, 8, whi[5])         # left wing shoulder
    c.px(10, 9, whi[4])
    c.px(12, 11, whi[4])        # tail tip below perch
    # Snowy owl dark brown wing flecks
    c.px(14, 8, wod[2])
    c.px(13, 9, wod[3])
    c.px(10, 9, wod[2])
    # Big amber-gold owl eyes & tiny dark beak
    c.px(11, 6, yel[4])
    c.px(13, 6, yel[4])
    c.px(12, 7, dkw[1])

    # Delicate white/silver wrought-wire cage dome & vertical bars (drawn crisp over/around)
    # Outer dome contour
    c.hline(10, 15, 3, cwh[4])
    c.px(9, 4, cwh[4])
    c.px(16, 4, cwh[2])
    c.px(8, 5, cwh[5])
    c.px(17, 5, cwh[2])
    c.vline(8, 6, 11, cwh[4])   # sunlit left cage wire
    c.vline(17, 6, 11, cwh[1])  # shaded right cage wire
    # Horizontal wire hoop ring at y=7 (broken slightly across owl face for clarity, bright on sides)
    c.hline(8, 10, 7, cwh[5])
    c.hline(15, 17, 7, cwh[3])
    # Foreground subtle wire rib glints
    for wy in (4, 8, 11):
        c.px(10, wy, cwh[4])
        c.px(15, wy, cwh[2])
    c.px(12, 4, whi[6])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-stn-clock (2x3 = 32x48, Class A)
# Tall dark-green cast-iron station post with ornate double-sided Victorian clockface.
# ---------------------------------------------------------------------------
def make_stn_clock() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    asp = R["asphalt"]
    stn = R["stone"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    mapl = R["maple"]
    red = R["red"]
    ink = R["ink"]

    # Ground contact shadow (bottom-right)
    c.ellipse(14.5, 44.8, 8.8, 2.1, asp[1])
    c.ellipse(14.0, 44.5, 7.0, 1.5, asp[0])
    # Subtle drop shadow of projecting clock drum on ground to the right
    c.ellipse(23.0, 45.2, 4.2, 1.3, asp[1])

    # Stone mounting curb pad (x=6..18, y=42..45)
    c.rect(6, 42, 18, 45, stn[0])
    c.hline(7, 17, 42, stn[5])  # 3/4 top stone surface
    c.hline(7, 17, 43, stn[6])  # front lip
    c.hline(7, 17, 44, stn[3])

    # Octagonal dark-green cast-iron pedestal plinth (x=7..17, y=34..42)
    c.rect(7, 36, 17, 42, grn[0])
    # 3/4 Top beveled iron cap of plinth (y=36..38)
    c.hline(8, 16, 36, mid[4])
    c.hline(8, 16, 37, mid[5])
    # Fluted plinth body (y=38..41)
    c.vline(8, 38, 41, mid[4])
    c.vline(9, 38, 41, grn[2])
    c.rect(10, 38, 14, 41, fol[1])
    c.frame(10, 38, 14, 41, mid[2])
    c.px(12, 39, yel[4])  # small brass foundry emblem
    c.vline(15, 38, 41, mid[1])
    c.vline(16, 38, 41, fol[0])

    # Tapered cast-iron neck & polished brass ring (x=9..15, y=33..35)
    c.rect(9, 34, 15, 35, grn[0])
    c.hline(10, 14, 34, mid[3])
    c.hline(10, 14, 35, fol[1])
    c.hline(9, 15, 33, yel[1])
    c.hline(10, 14, 33, yel[4])
    c.px(10, 33, yel[5])

    # Tall fluted dark-green cast-iron post shaft (x=10..14, y=5..32)
    for y in range(6, 33):
        c.px(10, y, fol[0])
        c.px(11, y, mid[4])  # sunlit left iron flute
        c.px(12, y, mid[2])
        c.px(13, y, fol[1])
        c.px(14, y, fol[0])

    # Decorative cast-iron & brass collars along post
    for cy in (24, 15, 8):
        c.hline(9, 15, cy, fol[0])
        c.hline(10, 14, cy, mid[4])
        c.hline(9, 15, cy + 1, yel[3])
        c.px(10, cy + 1, yel[5])

    # Gothic finial spire & brass orb atop post (x=10..14, y=1..6)
    c.hline(11, 13, 5, mid[3])
    c.rect(11, 3, 13, 4, yel[3])
    c.px(11, 3, yel[5])
    c.px(12, 2, yel[5])
    c.px(12, 1, yel[4])

    # --- Ornate Victorian Scrolled Wrought-Iron Bracket Arm (x=14..29, y=5..25) ---
    # Main horizontal cantilever bar (x=14..28, y=8..9)
    c.hline(15, 28, 8, mid[4])
    c.hline(15, 28, 9, fol[0])
    # Outer curled finial tip at right end of arm (x=28..30, y=7..9)
    c.px(29, 7, yel[5])
    c.px(29, 8, yel[4])
    c.px(30, 8, yel[2])
    c.px(28, 7, mid[4])

    # Upper iron filigree scroll crest above arm (x=15..24, y=5..7)
    for sx, sy, sc in [
        (15, 7, mid[3]), (16, 6, mid[4]), (17, 5, mid[4]), (18, 5, mid[3]),
        (19, 6, mid[2]), (20, 7, fol[1]), (21, 6, mid[3]), (22, 6, mid[4]),
        (23, 7, mid[2]), (17, 6, yel[4]),
    ]:
        c.px(sx, sy, sc)

    # Lower diagonal brace & spiral volute under clock bracket (x=14..18, y=17..25)
    for sx, sy, sc in [
        (15, 17, mid[3]), (16, 18, mid[3]), (17, 19, mid[2]),
        (15, 20, mid[4]), (16, 21, yel[4]), (17, 21, mid[2]),
        (15, 22, mid[3]), (16, 23, fol[1]), (15, 24, fol[0]),
    ]:
        c.px(sx, sy, sc)

    # Twin brass suspension chains/rings at y=10
    c.px(20, 10, yel[4])
    c.px(25, 10, yel[3])

    # --- Double-Sided 3/4 Victorian Drum Clock (x=16..29, y=10..23) ---
    # 3/4 Rear/Top cylindrical dark-green & brass drum thickness (offset 2px top-left)
    c.ellipse(21.6, 15.6, 5.8, 5.6, fol[0])
    c.ellipse(21.8, 15.8, 5.0, 4.8, mid[2])
    # Sunlit 3/4 top drum arc
    c.hline(19, 24, 10, fol[0])
    c.hline(19, 24, 11, mid[4])
    c.px(18, 12, mid[4])
    c.px(17, 13, mid[3])

    # Front gleaming brass clock bezel (cx=23.0, cy=16.8, rx=5.6, ry=5.6)
    c.ellipse(23.0, 16.8, 5.7, 5.7, yel[0])
    c.ellipse(23.0, 16.8, 4.9, 4.9, yel[4])
    # Top-left bright gold bezel sheen & bottom-right antique bronze shade
    for bx in range(20, 26):
        c.px(bx, 12, yel[5])
    c.px(19, 13, yel[5])
    c.px(18, 14, yel[5])
    for bx in range(22, 27):
        c.px(bx, 21, org[2])
    c.px(27, 18, org[2])
    c.px(27, 19, org[2])

    # Crisp Cream-Ivory Clock Dial Face (cx=23.0, cy=16.8, r=3.9)
    c.ellipse(23.0, 16.8, 3.9, 3.9, cre[6])
    c.px(21, 14, whi[6])
    c.px(22, 14, whi[6])
    c.px(20, 15, whi[6])

    # Cardinal hour ticks (12, 3, 6, 9) in dark ink
    c.px(23, 13, ink[2])  # 12
    c.px(26, 17, ink[2])  # 3
    c.px(23, 20, ink[2])  # 6
    c.px(20, 17, ink[2])  # 9
    # Diagonal hour ticks
    c.px(25, 14, cre[2])
    c.px(25, 19, cre[2])
    c.px(21, 19, cre[2])

    # Distinct Clock Hands set to 10:58 (Hogwarts Express 11:00 departure!)
    # Minute hand pointing straight up
    c.vline(23, 14, 17, ink[0])
    # Hour hand pointing upper-left toward 11
    c.px(22, 16, ink[0])
    c.px(21, 15, ink[0])
    # Center brass hand pin
    c.px(23, 17, yel[3])

    # --- Hanging Crimson & Gold "9¾" Platform Plaque Beneath Clock (x=19..27, y=23..27) ---
    c.px(20, 23, yel[4])
    c.px(26, 23, yel[3])
    c.rect(19, 24, 27, 27, mapl[0])
    c.rect(20, 24, 26, 26, red[2])
    c.hline(20, 26, 24, yel[4])  # gold top trim
    # Crisp tiny cream-gold "9 3/4" glyph pixels
    c.px(21, 25, cre[6])
    c.px(22, 25, yel[5])
    c.px(24, 25, cre[6])
    c.px(25, 26, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-stn-bench (3x2 = 48x32, Class A)
# Classic British railway station oak slat bench with scrolled cast-iron armrests.
# ---------------------------------------------------------------------------
def make_stn_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 27, 44, 29, asp[1])
    c.rect(6, 27, 43, 28, asp[0])
    c.px(45, 28, asp[1])

    # Rear & center cast-iron leg frames & gothic under-seat stretcher (y=22..28)
    # Under-seat cast-iron tie bar with gothic arches
    c.hline(7, 40, 23, kur[0])
    c.hline(7, 40, 24, fol[1])
    for ax in (13, 18, 29, 34):
        c.px(ax, 25, fol[0])
    # Center cast-iron support leg (x=22..25, y=22..28)
    c.rect(22, 22, 25, 27, fol[0])
    c.vline(23, 23, 27, mid[3])
    c.hline(22, 25, 28, kur[0])

    # --- High Backrest: Gothic Cast-Iron Crest Rail + 3 Seasoned Oak Slats (x=5..42, y=3..16) ---
    # Top cast-iron crest rail (y=4..6)
    c.rect(6, 4, 41, 6, fol[0])
    c.hline(7, 40, 4, mid[4])  # 3/4 sunlit top edge of iron crest
    c.hline(7, 40, 5, mid[2])
    # Left & right brass ball finials atop backrest posts (x=5..6, x=41..42)
    for fx in (5, 41):
        c.rect(fx, 3, fx + 1, 5, fol[0])
        c.px(fx, 3, yel[5])
        c.px(fx + 1, 3, yel[4])
        c.px(fx, 4, yel[3])

    # Central embossed brass railway crest medallion (x=21..26, y=2..6)
    c.rect(21, 2, 26, 6, yel[0])
    c.rect(22, 3, 25, 5, yel[4])
    c.hline(22, 24, 2, yel[5])
    c.hline(23, 24, 4, red[3])  # crimson enamel center shield
    c.px(21, 4, yel[5])         # left wing tip
    c.px(26, 4, yel[3])         # right wing tip

    # Vertical cast-iron backrest stiles behind slats (x=6..8, 23..24, 39..41)
    for sx0, sx1 in ((6, 8), (23, 24), (39, 41)):
        c.rect(sx0, 6, sx1, 16, fol[0])
        c.vline(sx0 + 1 if sx1 > sx0 + 1 else sx0, 6, 16, mid[2])

    # 3 Horizontal Oak Backrest Slats (y=7..8, y=10..11, y=13..14) with 1px airy gaps!
    for sy in (7, 10, 13):
        c.hline(7, 40, sy, ced[4])      # sunlit upper bevel of oak slat
        c.hline(7, 40, sy + 1, wod[4])  # warm lower oak face
        c.px(6, sy, dkw[0])
        c.px(6, sy + 1, dkw[0])
        c.px(41, sy, dkw[0])
        c.px(41, sy + 1, dkw[0])
        # Subtle wood grain & brass carriage bolts
        c.px(12 + sy, sy, ced[5])
        c.px(31 - (sy // 2), sy + 1, wod[3])
        for bx in (8, 23, 39):
            c.px(bx, sy, yel[4])

    # --- 3/4 Deep Horizontal Oak Seat Plane (x=5..42, y=16..22 -> 7px visible top surface!) ---
    c.rect(5, 16, 42, 22, dkw[0])
    # Plank 1 (rear seat plank, y=16..17, slightly shaded under backrest)
    c.hline(6, 41, 16, wod[3])
    c.hline(6, 41, 17, ced[4])
    # Plank 2 (middle seat plank, y=18..19, brightly sunlit)
    c.hline(6, 41, 18, dkw[2])  # 1px plank groove
    c.hline(6, 41, 19, ced[5])
    # Plank 3 (front bullnose seat plank, y=20..22)
    c.hline(6, 41, 20, ced[5])
    c.hline(6, 41, 21, ced[6])  # bright 3/4 front bullnose highlight
    c.hline(6, 41, 22, wod[2])  # front vertical plank thickness
    # Wood grain highlights & brass bolt lines across seat planks
    for gx, gy, gc in [
        (11, 19, ced[6]), (12, 19, ced[6]), (17, 17, ced[5]), (28, 19, ced[6]),
        (34, 20, ced[6]), (15, 20, ced[4]), (32, 17, wod[4]),
    ]:
        c.px(gx, gy, gc)
    for bx in (8, 23, 39):
        for by in (17, 19, 21):
            c.px(bx, by, yel[3])

    # --- Scrolled Gothic Cast-Iron Armrests & End Legs (drawn foreground at x=3..8 and x=39..44) ---
    # Left armrest (x=3..8, y=11..28)
    # 3/4 curved armrest top bar sloping forward from backrest (6,11) to front scroll (3,15)
    c.rect(5, 11, 7, 13, fol[0])
    c.px(6, 11, mid[4])
    c.px(5, 12, mid[4])
    c.rect(4, 13, 6, 16, fol[0])
    c.px(5, 13, mid[5])
    c.px(4, 14, mid[5])
    # Curled front volute scroll (x=3..6, y=14..18)
    c.rect(3, 14, 6, 18, fol[0])
    c.px(4, 15, mid[5])
    c.px(3, 15, mid[4])
    c.px(3, 16, mid[3])
    c.px(5, 16, yel[4])  # brass rosette center of scroll
    c.px(6, 15, mid[3])
    # Open gothic scrollwork side panel & front/rear legs (y=18..28)
    c.rect(4, 19, 6, 28, fol[0])
    c.vline(5, 19, 27, mid[4])
    c.hline(3, 6, 28, kur[0])  # flared front paw foot
    c.px(4, 28, mid[3])
    c.rect(7, 23, 8, 26, fol[0])  # rear left foot
    c.px(7, 24, mid[2])

    # Right armrest (x=39..44, y=11..28)
    c.rect(40, 11, 42, 13, fol[0])
    c.px(41, 11, mid[4])
    c.px(41, 12, mid[4])
    c.rect(41, 13, 43, 16, fol[0])
    c.px(42, 13, mid[4])
    c.px(42, 14, mid[5])
    # Curled front volute scroll (x=41..44, y=14..18)
    c.rect(41, 14, 44, 18, fol[0])
    c.px(43, 15, mid[4])
    c.px(44, 16, mid[2])
    c.px(42, 16, yel[4])  # brass rosette
    c.px(41, 15, mid[3])
    # Front right leg & flared foot
    c.rect(41, 19, 43, 28, fol[0])
    c.vline(42, 19, 27, mid[3])
    c.hline(41, 44, 28, kur[0])
    c.px(42, 28, mid[3])
    c.rect(39, 23, 40, 26, fol[0])
    c.px(39, 24, mid[1])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-stn-sign (3x2 = 48x32, Class A)
# Cream-and-crimson wooden railway station nameplate board mounted on twin posts.
# ---------------------------------------------------------------------------
def make_stn_sign() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    stn = R["stone"]
    mos = R["moss"]
    mapl = R["maple"]
    red = R["red"]
    cre = R["cream"]
    yel = R["yellow"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]

    # Ground contact shadows under twin posts + faint board shadow bar
    c.ellipse(9.5, 29.0, 5.2, 1.8, asp[0])
    c.ellipse(39.5, 29.0, 5.2, 1.8, asp[0])
    c.rect(12, 29, 36, 30, asp[1])

    # Stone post footings (x=5..12 and x=35..42, y=25..29)
    for px0 in (5, 35):
        c.rect(px0, 25, px0 + 7, 29, stn[0])
        c.hline(px0 + 1, px0 + 6, 25, stn[5])  # 3/4 flat stone collar top
        c.hline(px0 + 1, px0 + 6, 26, stn[6])
        c.rect(px0 + 1, 27, px0 + 6, 28, stn[3])
        c.px(px0 + 1, 27, stn[4])
        c.px(px0 + 5, 28, mos[2])
        c.px(px0 + 2, 28, mos[3])

    # Twin painted wooden posts & brass/crimson finials (x=7..10 and x=37..40, y=1..25)
    for px0 in (7, 37):
        c.rect(px0, 3, px0 + 3, 25, mapl[0])
        c.vline(px0 + 1, 4, 24, cre[5])   # classic cream post face
        c.vline(px0 + 2, 4, 24, cre[3])
        # Crimson collar bands above & below board
        c.rect(px0 + 1, 4, px0 + 2, 5, red[3])
        c.rect(px0 + 1, 22, px0 + 2, 23, red[2])
        # Gleaming 3/4 brass ball finial atop post (y=1..3)
        c.hline(px0 + 1, px0 + 2, 1, yel[5])
        c.px(px0, 2, yel[3])
        c.px(px0 + 1, 2, yel[5])
        c.px(px0 + 2, 2, yel[4])
        c.px(px0 + 3, 2, yel[1])
        c.hline(px0 + 1, px0 + 2, 3, yel[2])

    # --- Wide Victorian Railway Nameplate Board (x=2..45, y=6..21) ---
    # 3/4 Overhanging Pitched Timber Weather-Cap (x=2..45, y=6..9 -> 4px visible top plane!)
    c.rect(2, 6, 45, 9, mapl[0])
    c.hline(3, 44, 6, red[3])
    c.hline(3, 44, 7, red[4])    # sunlit crimson weather-cap top
    c.hline(3, 44, 8, mapl[4])
    c.hline(3, 44, 9, yel[4])    # crisp brass/gold drip-molding lip
    c.px(3, 9, yel[5])

    # Main Signboard Frame (x=3..44, y=10..21)
    c.rect(3, 10, 44, 21, mapl[0])
    c.hline(4, 43, 10, mapl[1])  # 1px eave shadow directly beneath weather-cap
    # Rich crimson outer wooden molding
    c.frame(4, 11, 43, 20, red[2])
    c.hline(4, 42, 11, red[3])
    c.vline(4, 11, 20, red[3])
    # Brass corner rivets
    for bx, by in ((4, 11), (43, 11), (4, 20), (43, 20)):
        c.px(bx, by, yel[4])

    # 1px Gold Pinstripe Fillet (x=5..42, y=12..19)
    c.frame(5, 12, 42, 19, yel[3])
    c.hline(5, 41, 12, yel[4])

    # Warm Cream Enamel Sign Face (x=6..41, y=13..18)
    c.rect(6, 13, 41, 18, cre[5])
    c.hline(6, 41, 13, cre[6])  # bright enamel sheen
    c.hline(6, 41, 18, cre[4])

    # Left & Right Winged Railway Emblems (x=7..9 and x=38..40)
    for ex in (7, 38):
        c.px(ex, 15, yel[4])
        c.px(ex + 1, 15, red[3])
        c.px(ex + 1, 16, red[2])
        c.px(ex + 2, 15, yel[3])

    # Crisp Pixel-Serif "HOGSMEADE" Station Lettering Rhythm (x=11..36, y=14..17)
    # 7 balanced serif letterforms separated by clean cream kerning
    glyph_cols = [
        # H (11..13)
        (11, 14), (11, 15), (11, 16), (11, 17), (12, 15), (13, 14), (13, 15), (13, 16), (13, 17),
        # O (15..17)
        (15, 14), (16, 14), (15, 15), (17, 15), (15, 16), (17, 16), (16, 17), (17, 17),
        # G (19..21)
        (19, 14), (20, 14), (21, 14), (19, 15), (19, 16), (21, 16), (19, 17), (20, 17), (21, 17),
        # S (23..24)
        (23, 14), (24, 14), (23, 15), (24, 16), (23, 17), (24, 17),
        # M (26..28)
        (26, 14), (26, 15), (26, 16), (26, 17), (27, 15), (28, 14), (28, 15), (28, 16), (28, 17),
        # E (30..31)
        (30, 14), (31, 14), (30, 15), (31, 15), (30, 16), (30, 17), (31, 17),
        # D/E (33..35)
        (33, 14), (34, 14), (33, 15), (35, 15), (33, 16), (35, 16), (33, 17), (34, 17),
    ]
    for gx, gy in glyph_cols:
        c.px(gx, gy, mapl[0] if gy < 17 else mapl[1])

    # --- Hanging Secondary Direction Plaque Below Main Board (x=14..33, y=22..26) ---
    # Twin iron chain links (x=17, 30 at y=22)
    c.px(17, 22, stl[4])
    c.px(30, 22, stl[3])
    c.rect(14, 23, 33, 26, mapl[0])
    c.rect(15, 24, 32, 25, red[2])
    c.hline(15, 32, 23, yel[3])  # thin brass top edge
    # Cream sub-text & arrow pointing right toward Hogwarts Castle
    for tx in (17, 18, 20, 21, 22, 24, 25):
        c.px(tx, 24, cre[5])
    # Crisp right-pointing arrow (x=28..31)
    c.hline(28, 31, 24, yel[5])
    c.px(30, 23, yel[5])
    c.px(30, 25, yel[4])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-stn-lamp (2x3 = 32x48, Class A)
# Ornate dark-green iron station lamppost topped with twin glowing globe lanterns.
# ---------------------------------------------------------------------------
def make_stn_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    asp = R["asphalt"]
    stn = R["stone"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 44.8, 7.6, 2.0, asp[1])
    c.ellipse(15.5, 44.5, 6.0, 1.4, asp[0])

    # Stone foundation pad (x=9..22, y=42..45)
    c.rect(9, 42, 22, 45, stn[0])
    c.hline(10, 21, 42, stn[5])  # 3/4 top stone surface
    c.hline(10, 21, 43, stn[6])
    c.hline(10, 21, 44, stn[3])

    # Heavy fluted Victorian dark-green cast-iron base pedestal (x=10..21, y=34..42)
    c.rect(10, 38, 21, 42, fol[0])
    c.hline(11, 20, 38, mid[4])  # lower plinth 3/4 ledge
    for fx, fc in ((11, mid[4]), (12, mid[3]), (13, fol[1]), (14, mid[3]), (15, mid[2]),
                   (16, fol[1]), (17, mid[2]), (18, fol[1]), (19, mid[1]), (20, fol[0])):
        c.vline(fx, 39, 41, fc)
    # Upper pedestal step (x=12..19, y=34..37)
    c.rect(12, 34, 19, 37, fol[0])
    c.hline(13, 18, 34, mid[5])
    c.vline(13, 35, 37, mid[4])
    c.rect(14, 35, 17, 37, mid[2])
    c.vline(18, 35, 37, fol[1])
    # Brass collar ring at y=33
    c.hline(12, 19, 33, yel[1])
    c.hline(13, 18, 33, yel[4])
    c.px(13, 33, yel[5])

    # Central cast-iron column shaft (x=14..17, y=7..32)
    for y in range(7, 33):
        c.px(14, y, fol[0])
        c.px(15, y, mid[4])  # sunlit left side
        c.px(16, y, mid[2])
        c.px(17, y, fol[0])

    # Victorian lamplighter's horizontal ladder crossbar (x=10..21, y=23..24)
    c.hline(10, 21, 23, mid[4])
    c.hline(10, 21, 24, fol[0])
    c.px(9, 23, yel[5])   # left brass ball finial
    c.px(9, 24, yel[2])
    c.px(22, 23, yel[4])  # right brass ball finial
    c.px(22, 24, yel[2])

    # Central gilded finial spear between twin lanterns (x=14..17, y=4..12)
    c.hline(13, 18, 14, yel[3])
    c.px(14, 14, yel[5])
    c.rect(15, 5, 16, 7, yel[4])
    c.px(15, 5, yel[5])
    c.px(15, 4, yel[5])

    # Twin Ornate Scrolled Wrought-Iron S-Brackets (left x=6..14, right x=17..25, y=15..21)
    left_arm = [
        (6, 16, fol[0]), (7, 16, yel[4]), (6, 17, mid[4]), (7, 17, mid[3]),
        (7, 18, mid[4]), (8, 18, fol[0]), (8, 19, mid[4]), (9, 19, mid[2]),
        (10, 19, mid[4]), (11, 18, mid[4]), (12, 17, mid[3]), (13, 17, mid[2]),
        (10, 20, fol[0]), (11, 20, yel[3]), (12, 20, fol[1]), (13, 19, fol[0]),
    ]
    right_arm = [
        (25, 16, fol[0]), (24, 16, yel[4]), (25, 17, fol[1]), (24, 17, mid[3]),
        (24, 18, mid[2]), (23, 18, fol[0]), (23, 19, mid[2]), (22, 19, mid[3]),
        (21, 19, mid[3]), (20, 18, mid[4]), (19, 17, mid[3]), (18, 17, mid[2]),
        (21, 20, fol[0]), (20, 20, yel[3]), (19, 20, fol[1]), (18, 19, fol[0]),
    ]
    for ax, ay, ac in left_arm + right_arm:
        c.px(ax, ay, ac)

    # --- Twin Glowing Victorian Globe Lanterns (Left cx=7, Right cx=24, y=3..16) ---
    for lcx in (7, 24):
        # Brass cup base (y=15..16)
        c.hline(lcx - 2, lcx + 2, 15, yel[4])
        c.px(lcx - 2, 15, yel[5])
        c.hline(lcx - 1, lcx + 1, 16, yel[2])

        # Luminous glass globe (y=8..14, width up to 9px: lcx-4..lcx+4)
        for gy, hw in ((8, 3), (9, 4), (10, 4), (11, 4), (12, 4), (13, 3), (14, 2)):
            for gx in range(lcx - hw, lcx + hw + 1):
                dist = abs(gx - lcx) + abs(gy - 10.5) * 0.8
                if gx == lcx - hw or gx == lcx + hw:
                    col = org[2] if gx == lcx + hw else org[4]
                elif dist <= 1.6:
                    col = whi[6]  # dazzling gas-mantle core
                elif dist <= 2.6:
                    col = yel[5]
                elif dist <= 3.6:
                    col = yel[4]
                else:
                    col = org[4]
                c.px(gx, gy, col)

        # Delicate wrought-iron & brass cage ribs curving over glass globe
        c.vline(lcx - 4, 9, 12, fol[1])
        c.vline(lcx + 4, 9, 12, fol[0])
        c.px(lcx, 8, yel[3])
        c.px(lcx, 14, yel[3])
        # Specular glass reflection dot at top-left of globe
        c.px(lcx - 2, 9, whi[6])

        # 3/4 Domed Dark-Green Ventilator Canopy & Wide Brim (y=3..7)
        # Wide circular rain-brim (y=7, lcx-5..lcx+5)
        c.hline(lcx - 5, lcx + 5, 7, fol[0])
        c.hline(lcx - 4, lcx + 3, 7, mid[4])
        c.px(lcx - 4, 7, mid[5])
        # Domed cap (y=5..6)
        c.rect(lcx - 3, 5, lcx + 3, 6, fol[0])
        c.hline(lcx - 2, lcx + 1, 5, mid[4])
        c.hline(lcx - 2, lcx + 2, 6, mid[3])
        c.px(lcx - 2, 5, mid[5])
        # Brass ventilator finial spike on top (y=3..4)
        c.px(lcx, 4, yel[4])
        c.px(lcx, 3, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-stn-ticket (3x3 = 48x48, Class A)
# Small Victorian timber station ticket booth with barred brass window and slate awning.
# ---------------------------------------------------------------------------
def make_stn_ticket() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]
    mos = R["moss"]
    kaw = R["kawara"]
    til = R["tile"]
    stl = R["steel"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    mapl = R["maple"]
    red = R["red"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    ink = R["ink"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 44, 45, 46, asp[1])
    c.rect(6, 44, 44, 45, asp[0])
    c.px(46, 45, asp[1])

    # --- 3/4 Hipped Blue-Slate Roof & Projecting Slate Awning (y=1..20 -> 40% height!) ---
    # Wrought-iron ridge cresting & twin gothic brass finials (x=14..33, y=1..4)
    for fx in (14, 33):
        c.vline(fx, 1, 4, yel[4])
        c.px(fx, 1, yel[5])
        c.px(fx - 1, 3, yel[3])
        c.px(fx + 1, 3, yel[2])
    c.hline(15, 32, 3, kur[2])
    for rx in range(16, 32, 2):
        c.px(rx, 2, kur[3])
        c.px(rx, 4, stl[4])  # lead ridge roll

    # Main hipped Victorian slate roof (y=5..14, expanding from x=12..35 out to x=4..43)
    for y in range(5, 15):
        grow = int((y - 5) * 0.88)
        lx = 12 - grow
        rx = 35 + grow
        c.px(lx, y, kaw[0])
        c.px(rx, y, kaw[0])
        for x in range(lx + 1, rx):
            # Left hip slope (sunlit), front trapezoid slope (mid-bright), right hip slope (shaded)
            left_hip = 14 - int((y - 5) * 0.35)
            right_hip = 33 + int((y - 5) * 0.35)
            if x < left_hip:
                base = kaw[5]
            elif x == left_hip:
                base = stl[5]  # sunlit lead hip roll
            elif x == right_hip:
                base = kaw[2]  # right lead hip roll
            elif x > right_hip:
                base = kaw[2]
            else:
                base = kaw[4] if (x + y) % 7 != 0 else til[4]

            # Horizontal slate shingle overlap courses every 3px + staggered vertical slate seams
            if y in (7, 10, 13):
                base = kaw[1] if x > right_hip else kaw[2]
            elif (x + (y // 3) * 3) % 6 == 0 and left_hip < x < right_hip:
                base = kaw[3]
            c.px(x, y, base)

    # Projecting Front Slate Awning Canopy (x=2..45, y=15..18)
    for y in range(15, 19):
        lx = 3 if y == 15 else 2
        rx = 44 if y == 15 else 45
        c.px(lx, y, kaw[0])
        c.px(rx, y, kaw[0])
        for x in range(lx + 1, rx):
            col = kaw[5] if x < 30 else kaw[4]
            if y == 15:
                col = kaw[2]  # roof-to-awning pitch break
            elif y == 18:
                col = kaw[6] if x < 32 else kaw[5]  # crisp sunlit slate eave lip
            # Vertical batten ribs every 5px across awning
            if (x - 4) % 5 == 0:
                col = stl[5] if y < 18 else kaw[6]
            elif (x - 5) % 5 == 0:
                col = kaw[2]
            c.px(x, y, col)
    # Subtle moss tufts on slate roof
    for mx, my in ((10, 12), (11, 13), (36, 11), (37, 12)):
        c.px(mx, my, mos[2])

    # Victorian Scalloped Cream-and-Crimson Wooden Valance Trim (x=2..45, y=19..20)
    c.hline(2, 45, 19, mapl[0])
    for x in range(3, 45):
        if x % 3 == 0:
            c.px(x, 19, red[3])
            c.px(x, 20, mapl[0])
        else:
            c.px(x, 19, cre[6] if x < 30 else cre[5])
            c.px(x, 20, cre[4])

    # --- Timber Ticket Booth Body (x=5..42, y=21..44) ---
    c.rect(5, 21, 42, 42, dkw[0])
    # Deep eave shadow directly beneath scalloped valance
    c.hline(6, 41, 21, dkw[0])

    # Corner carved mahogany/oak pilasters (x=5..8 and x=39..42, y=22..41)
    for px0, sun in ((5, True), (39, False)):
        c.vline(px0, 21, 41, dkw[0])
        c.vline(px0 + 3, 21, 41, dkw[0])
        c.vline(px0 + 1, 22, 41, ced[4] if sun else wod[3])
        c.vline(px0 + 2, 22, 41, wod[3] if sun else dkw[3])
        # Brass awning corbel brackets at top of pilasters
        c.rect(px0 + 1, 22, px0 + 2, 23, yel[4] if sun else yel[3])

    # Left & Right Crimson-Mahogany Wall Bays (x=9..13 and x=34..38, y=22..35)
    c.rect(9, 22, 13, 35, mapl[2])
    c.vline(9, 22, 35, mapl[3])
    c.vline(11, 22, 35, mapl[1])
    c.rect(34, 22, 38, 35, mapl[1])
    c.vline(34, 22, 35, mapl[2])
    c.vline(36, 22, 35, mapl[0])

    # Posted Cream Train Timetable Notice on Left Wall Bay (x=9..12, y=25..31)
    c.rect(9, 25, 12, 31, dkw[1])
    c.rect(10, 26, 11, 30, cre[5])
    c.hline(10, 11, 26, red[3])  # crimson timetable header
    c.px(10, 28, ink[2])
    c.px(11, 29, ink[2])

    # Warm Brass Wall Sconce Lamp on Right Wall Bay (x=36..38, y=25..29)
    c.px(37, 25, kur[1])
    c.rect(36, 26, 38, 28, org[4])
    c.px(37, 27, yel[5])
    c.px(37, 29, yel[3])

    # --- Barred Brass Teller Window & "TICKETS" Plaque (x=13..34, y=21..33) ---
    # Molded wooden window architrave
    c.rect(13, 22, 34, 33, dkw[0])
    c.frame(14, 23, 33, 32, ced[4])
    # Enamel "TICKETS" header plaque (x=17..30, y=21..23)
    c.rect(17, 21, 30, 23, mapl[0])
    c.hline(18, 29, 22, red[2])
    for tx in (19, 21, 23, 25, 27, 28):
        c.px(tx, 22, yel[5])

    # Cozy warm lamplit ticket-office interior (x=15..32, y=24..32)
    c.rect(15, 24, 32, 32, org[2])
    c.rect(16, 25, 31, 31, org[3])
    c.rect(18, 26, 28, 30, org[4])
    c.rect(20, 26, 26, 29, yel[4])  # bright interior desk lamp glow
    c.hline(15, 32, 24, wod[1])     # top interior lintel shadow
    # Hint of wooden ticket pigeonhole rack on back wall inside booth
    for rx in (16, 17, 29, 30):
        c.px(rx, 26, wod[2])
        c.px(rx, 28, wod[2])

    # Polished Vertical Brass Teller Bars (every 3px) + Semicircular Ticket Slot Arch!
    for bx in (16, 19, 22, 25, 28, 31):
        y_end = 28 if bx in (22, 25) else 32
        c.vline(bx, 24, y_end, yel[4])
        c.px(bx, 25, yel[5])
    # Horizontal brass mid-rail
    c.hline(15, 32, 28, yel[3])
    # Semicircular brass-rimmed pass-through opening at bottom center (x=21..26, y=29..32)
    c.hline(22, 25, 29, yel[5])
    c.vline(21, 30, 32, yel[4])
    c.vline(26, 30, 32, yel[3])
    c.rect(22, 30, 25, 32, dkw[1])  # dark pass-through slot depth

    # --- Projecting 3/4 Polished Oak Ticket Counter Shelf (x=11..36, y=33..35) ---
    c.rect(11, 33, 36, 35, dkw[0])
    c.hline(12, 35, 33, ced[5])     # 3/4 flat counter top
    c.hline(12, 35, 34, ced[6])     # sunlit front counter lip
    c.hline(12, 35, 35, wod[3])     # counter fascia
    c.hline(11, 36, 36, dkw[0])     # under-counter shadow
    # Tiny stack of cream train tickets & brass call-bell sitting on counter!
    c.hline(17, 19, 33, cre[6])
    c.px(20, 33, red[3])            # ticket stamp pad
    c.px(29, 33, yel[5])            # brass service bell
    c.px(30, 33, yel[3])

    # Lower Victorian Raised Wood Wainscoting Panels (x=9..38, y=36..41)
    c.rect(9, 37, 38, 41, wod[2])
    for wx0, wx1 in ((10, 17), (19, 28), (30, 37)):
        c.rect(wx0, 37, wx1, 40, mapl[2])
        c.hline(wx0, wx1, 37, dkw[1])
        c.vline(wx0, 37, 40, dkw[1])
        c.hline(wx0 + 1, wx1, 40, mapl[4])
        c.vline(wx1, 38, 40, mapl[3])

    # Dressed Stone Foundation Plinth & Threshold Step (x=4..43, y=42..45)
    c.rect(4, 42, 43, 44, stn[0])
    c.hline(5, 42, 42, stn[5])  # 3/4 stone plinth ledge
    c.hline(5, 42, 43, stn[3])
    for jx in (13, 24, 34):
        c.vline(jx, 42, 43, stn[1])
    # Projecting stone customer threshold slab in front of window (x=14..33, y=44..45)
    c.rect(14, 44, 33, 45, pav[0])
    c.hline(15, 32, 44, pav[4])
    # Tiny moss flecks at base corners
    c.px(6, 43, mos[2])
    c.px(41, 43, mos[2])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-stn-signal (2x3 = 32x48, Class A)
# Tall iron railway semaphore signal post with red-and-white arm and glowing signal lamp.
# ---------------------------------------------------------------------------
def make_stn_signal() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    asp = R["asphalt"]
    con = R["concrete"]
    stl = R["steel"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    tel = R["teal"]

    # Ground contact shadow (bottom-right)
    c.ellipse(19.5, 44.8, 8.8, 2.0, asp[1])
    c.ellipse(19.0, 44.5, 7.0, 1.4, asp[0])

    # 3/4 Concrete Signal Foundation Block (x=12..25, y=39..45)
    c.rect(12, 39, 25, 45, con[0])
    c.rect(13, 40, 24, 41, con[5])  # 3/4 sunlit concrete slab top
    c.hline(13, 24, 40, con[4])
    c.hline(13, 24, 42, con[6])     # crisp front slab lip
    c.rect(13, 43, 24, 44, con[3])  # concrete front curb
    c.vline(24, 41, 44, con[2])

    # Bolted Cast-Iron Mast Base Shoe (x=16..22, y=36..41)
    c.rect(16, 37, 22, 41, kur[0])
    c.rect(17, 37, 21, 40, kur[3])
    c.px(17, 40, stl[5])  # anchor bolt glints
    c.px(21, 40, stl[4])

    # Weighted Balance-Lever & Counterweight Disk at Base Left (x=9..16, y=39..43)
    c.hline(12, 16, 40, stl[4])
    c.hline(12, 16, 41, kur[1])
    # Round cast-iron counterweight disk (x=9..12, y=39..43)
    c.rect(9, 40, 12, 42, kur[0])
    c.rect(10, 39, 11, 43, kur[0])
    c.rect(10, 40, 11, 42, kur[3])
    c.px(10, 40, stl[4])

    # Vertical steel operating pull-rod wire running up left of mast (x=15, y=14..39)
    c.vline(15, 14, 39, stl[3])

    # Maintenance Iron Ladder on Right of Mast (x=22..24, y=16..40)
    c.vline(24, 16, 40, kur[1])
    for ry in range(18, 40, 3):
        c.hline(22, 23, ry, stl[4])

    # Tall Signal Mast Column (x=17..21, y=2..36): dark iron collar below y=31, crisp white post above!
    for y in range(6, 37):
        if y >= 32:
            c.px(17, y, kur[0])
            c.px(18, y, kur[4])
            c.px(19, y, kur[3])
            c.px(20, y, kur[2])
            c.px(21, y, kur[0])
        else:
            c.px(17, y, stl[1])
            c.px(18, y, whi[6])  # sunlit white enamel post face
            c.px(19, y, cwh[5])
            c.px(20, y, cwh[3])
            c.px(21, y, stl[1])

    # Cast-iron mast finial spire & ball (x=17..21, y=1..5)
    c.hline(17, 21, 5, kur[0])
    c.hline(18, 20, 5, stl[4])
    c.rect(18, 3, 20, 4, kur[2])
    c.px(18, 3, stl[5])
    c.px(19, 2, stl[4])
    c.px(19, 1, yel[4])  # brass lightning tip

    # 3/4 Upper Iron Inspection Grating Platform & Handrail (x=13..25, y=14..17)
    c.hline(13, 25, 14, stl[3])  # guardrail bar
    c.vline(13, 14, 16, stl[4])
    c.vline(25, 14, 16, stl[2])
    c.rect(13, 16, 25, 17, kur[0])
    c.hline(14, 24, 16, stl[4])  # 3/4 grated platform top

    # --- Iconic Red-and-White Semaphore Signal Blade Arm (x=2..17, y=8..13) ---
    c.rect(2, 8, 17, 13, red[0])
    # 1px 3/4 sunlit top thickness edge of semaphore blade (y=8)
    c.hline(3, 16, 8, red[4])
    # Vivid red enamel blade face (y=9..12)
    c.rect(3, 9, 16, 12, red[3])
    c.hline(3, 16, 9, red[4])
    c.hline(3, 16, 12, red[2])
    # Bold vertical white stripe near blade tip (x=5..7, y=8..12)
    c.hline(5, 7, 8, whi[6])
    c.rect(5, 9, 7, 11, whi[6])
    c.hline(5, 7, 12, cwh[4])

    # --- Pivot Spectacle Casting & Glowing Signal Lantern (x=16..24, y=8..14) ---
    # Pivot casting & dual colored spectacle lenses
    c.rect(16, 9, 20, 14, kur[0])
    c.px(17, 10, stl[5])  # pivot bolt
    # Lower green/cyan "clear" spectacle glass lens waiting below lamp
    c.rect(17, 12, 18, 13, grn[4])
    c.px(17, 12, tel[5])

    # Hooded black-iron signal lamp housing & bright warm-amber aspect glow (x=19..24, y=8..13)
    c.rect(19, 8, 24, 13, kur[0])
    c.hline(20, 23, 8, kur[4])  # 3/4 lamp hood top
    c.px(21, 7, kur[3])         # lamp chimney vent
    # Glowing signal lens facing forward-left (x=19..22, y=9..12)
    c.rect(19, 9, 22, 12, org[4])
    c.rect(20, 10, 21, 11, yel[5])
    c.px(20, 10, whi[6])        # brilliant lens core

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-stn-coal-bin (3x2 = 48x32, Class A)
# Sturdy timber station coal bunker brimming with dark glistening coal lumps and shovel.
# ---------------------------------------------------------------------------
def make_stn_coal_bin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 27, 45, 29, asp[1])
    c.rect(6, 27, 43, 28, asp[0])

    # Stray spilled coal nuggets on ground in front & beside shovel
    for cx_n, cy_n in ((8, 28), (11, 29), (37, 28), (38, 29), (45, 28)):
        c.rect(cx_n, cy_n, cx_n + 1, cy_n, kur[0])
        c.px(cx_n, cy_n, stl[4] if cx_n % 2 == 0 else kur[3])

    # --- Sturdy Timber Coal Bunker Body (x=3..37, y=4..27) ---
    c.rect(3, 5, 37, 27, dkw[0])

    # 3/4 Open-Top Timber Crib Walls (y=5..15 -> 11px deep 3/4 top opening!)
    # Rear backboard top edge (y=5..7)
    c.hline(4, 36, 5, ced[4])
    c.hline(4, 36, 6, wod[3])
    # Thick left & right side walls receding in 3/4 (x=3..6 and x=34..37, y=5..15)
    c.rect(4, 6, 5, 14, ced[4])
    c.vline(4, 6, 14, ced[5])
    c.vline(6, 7, 14, dkw[1])
    c.rect(35, 6, 36, 14, ced[3])
    c.vline(34, 7, 14, dkw[0])

    # --- Brimming Mound of Dark Glistening Anthracite Coal Lumps (x=6..34, y=3..14) ---
    # Base anthracite fill (strictly kuro/asphalt, NEVER #000000!)
    c.rect(6, 7, 34, 14, kur[0])
    c.rect(9, 5, 31, 7, kur[0])
    c.rect(14, 4, 26, 5, kur[0])

    # Sculpted multi-pixel faceted coal lumps with crystalline blue-steel specular glints
    lumps = [
        (8, 7, 3, 2), (12, 5, 4, 3), (17, 4, 4, 3), (22, 4, 4, 3), (27, 6, 4, 2),
        (7, 10, 4, 3), (12, 9, 4, 3), (17, 8, 5, 3), (23, 8, 4, 3), (28, 9, 5, 3),
        (10, 12, 4, 2), (15, 11, 4, 3), (20, 12, 5, 2), (26, 12, 4, 2), (31, 11, 3, 3),
    ]
    for lx, ly, lw, lh in lumps:
        c.rect(lx, ly, lx + lw - 1, ly + lh - 1, kur[1])
        c.hline(lx, lx + lw - 2, ly, kur[3])          # upper facet
        c.px(lx, ly, stl[5])                          # sharp anthracite mineral glint!
        if lw >= 4:
            c.px(lx + 1, ly, kaw[5])
        c.px(lx + lw - 1, ly + lh - 1, asp[0])        # deep crevice between lumps

    # Front timber retaining lip (x=4..36, y=14..15)
    c.hline(4, 36, 14, ced[5])
    c.hline(4, 36, 15, wod[3])
    # Coal smudges spilling slightly over center of front lip
    for sx in (15, 16, 21, 22, 23):
        c.px(sx, 14, kur[1])
    c.px(21, 14, stl[4])

    # --- Front Elevation: Heavy Horizontal Planks, Iron Straps & Chute Hatch (y=16..27) ---
    for py0, py1 in ((16, 19), (20, 23), (24, 26)):
        c.rect(4, py0, 36, py1, wod[3] if py0 < 24 else wod[2])
        c.hline(4, 36, py0, ced[3] if py0 == 16 else wod[4])
        c.hline(4, 36, py1, dkw[2])
    # Coal soot darkening along bottom plank
    for sx in range(5, 36, 2):
        c.px(sx, 26, dkw[1])

    # Low Sliding Coal-Chute Hatch Door on Left-Center (x=8..18, y=19..26)
    c.rect(8, 19, 18, 26, kur[0])
    c.rect(9, 20, 17, 25, dkw[2])
    c.hline(9, 17, 20, dkw[1])
    c.hline(9, 17, 23, dkw[0])
    # Iron chute lift handle & guide rails
    c.vline(9, 20, 25, kur[2])
    c.vline(17, 20, 25, kur[2])
    c.hline(12, 14, 21, stl[5])
    c.hline(12, 14, 22, kur[0])

    # Three Heavy Vertical Black-Iron Binding Straps with Rivets (x=4..5, 20..21, 35..36)
    for ix in (4, 20, 35):
        c.rect(ix, 14, ix + 1, 27, kur[1])
        c.vline(ix, 14, 26, kur[3])
        for ry in (15, 18, 22, 25):
            c.px(ix, ry, stl[5])  # bright rivet heads

    # --- Leaning Fireman's Iron Coal Shovel on Right (x=37..45, y=6..28) ---
    # Wooden D-grip handle at top (x=39..43, y=6..10)
    c.rect(39, 6, 43, 10, dkw[0])
    c.hline(40, 42, 6, ced[5])
    c.vline(39, 7, 9, ced[5])
    c.vline(43, 7, 9, ced[3])
    c.hline(40, 42, 9, ced[4])
    c.px(41, 8, asp[0])  # open D-handle hole

    # Ash-wood shovel shaft (x=40..42, y=10..19)
    for sy in range(10, 19):
        c.px(40, sy, dkw[0])
        c.px(41, sy, ced[5] if sy < 15 else ced[4])
        c.px(42, sy, dkw[1])
    # Steel socket ferrule (y=18..19)
    c.px(41, 18, stl[4])
    c.px(41, 19, stl[3])

    # Broad square-mouthed steel coal scoop resting on ground (x=37..45, y=19..28)
    c.rect(38, 19, 44, 28, kur[0])
    c.vline(37, 21, 27, kur[0])
    c.vline(45, 21, 27, kur[0])
    # Raised left & right scoop side flanges
    c.vline(38, 20, 27, stl[5])  # sunlit left flange
    c.vline(44, 20, 27, stl[2])  # shaded right flange
    # Hollow dished steel scoop pan dusted with coal soot
    c.rect(39, 20, 43, 26, stl[2])
    c.vline(39, 20, 26, stl[3])
    c.rect(40, 22, 42, 25, kur[1])  # coal dust inside pan
    c.px(41, 23, kur[0])
    # Gleaming worn steel front cutting edge along bottom (y=27)
    c.hline(38, 44, 27, stl[5])
    c.hline(39, 42, 27, stl[6])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-stn-water-cr (2x3 = 32x48, Class A)
# Tall cast-iron railway water tower crane with hinged canvas filler spout.
# ---------------------------------------------------------------------------
def make_stn_water_cr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]
    kur = R["kuro"]
    stl = R["steel"]
    cre = R["cream"]
    stw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    gls = R["glass"]
    whi = R["white"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 44, 28, 46, asp[1])
    c.rect(6, 44, 18, 45, asp[0])

    # Recessed Stone & Iron Drain Grate Under Spout (x=19..28, y=40..45)
    c.rect(19, 40, 28, 45, pav[0])
    c.frame(19, 40, 28, 45, pav[3])
    c.hline(20, 27, 40, pav[4])
    c.rect(20, 41, 27, 44, kur[0])
    for gx in (21, 23, 25):
        c.vline(gx, 41, 44, stl[2])
    # Glistening blue-cyan water splash puddle on drain grate
    c.px(24, 42, gls[4])
    c.px(25, 42, gls[6])
    c.px(25, 43, gls[3])

    # Heavy 3/4 Dressed Stone Standpipe Foundation Block (x=4..17, y=39..45)
    c.rect(4, 39, 17, 45, stn[0])
    c.rect(5, 40, 16, 41, stn[5])  # 3/4 flat stone top
    c.hline(5, 16, 42, stn[6])     # crisp front lip
    c.rect(5, 43, 16, 44, stn[3])
    c.vline(5, 40, 44, stn[5])

    # Bolted Circular Cast-Iron Base Flange (x=6..15, y=36..40)
    c.rect(6, 37, 15, 40, kur[0])
    c.rect(7, 37, 14, 39, stl[3])
    c.hline(7, 13, 37, stl[4])
    for bx in (7, 10, 13):
        c.px(bx, 39, stl[5])

    # Crimson Shutoff Valve Handwheel on Left (x=3..7, y=30..34)
    c.hline(6, 8, 32, stl[3])
    c.vline(4, 30, 34, red[0])
    c.vline(5, 30, 34, red[3])
    c.px(4, 31, red[4])
    c.px(4, 33, red[4])

    # Glowing Coke Frost-Prevention Brazier Basket Clamped to Lower Right (x=14..17, y=31..35)
    c.rect(14, 31, 17, 35, kur[0])
    c.px(15, 32, yel[5])  # hot glowing coals inside iron cage
    c.px(16, 32, org[4])
    c.px(15, 33, org[5])
    c.px(16, 34, org[3])
    c.hline(14, 17, 33, kur[2])  # iron cage bar across embers

    # --- Thick Cylindrical Cast-Iron Standpipe Column (x=8..13, y=5..36) ---
    for y in range(6, 37):
        c.px(8, y, kur[0])
        c.px(9, y, stl[5])   # sunlit metallic left edge
        c.px(10, y, stl[4])
        c.px(11, y, stl[2])
        c.px(12, y, kur[2])
        c.px(13, y, kur[0])

    # Bolted horizontal pipe flange joints at y=26..27 and y=16..17
    for fy in (16, 26):
        c.rect(7, fy, 14, fy + 1, kur[0])
        c.hline(8, 13, fy, stl[5])
        c.hline(8, 13, fy + 1, kur[2])

    # 3/4 Domed Revolving Swivel Gland & Brass Finial at Column Top (x=7..14, y=2..8)
    c.rect(7, 5, 14, 8, kur[0])
    c.hline(8, 13, 5, stl[5])
    c.rect(8, 6, 13, 7, stl[3])
    c.px(9, 6, stl[6])
    # Brass grease-cup finial
    c.rect(10, 3, 11, 4, yel[4])
    c.px(10, 2, yel[5])

    # --- Rear Counterweight, Tie-Rod Truss & Horizontal Slewing Jib Pipe (x=2..28, y=3..15) ---
    # Cast-iron counterweight ball on left (x=2..7, y=7..11)
    c.rect(2, 8, 6, 10, kur[0])
    c.rect(3, 7, 5, 11, kur[0])
    c.rect(3, 8, 5, 10, kur[3])
    c.px(3, 8, stl[5])
    c.hline(6, 7, 9, stl[3])

    # Diagonal wrought-iron stay-rod truss above jib (from (11,4) to (22,8))
    for step in range(12):
        tx = 11 + step
        ty = 4 + (step * 4) // 11
        c.px(tx, ty, stl[4] if step < 7 else stl[3])

    # Horizontal cast-iron delivery pipe arm (x=13..26, y=8..11)
    c.rect(13, 8, 25, 11, kur[0])
    c.hline(13, 25, 8, stl[5])   # sunlit top pipe crown
    c.hline(13, 25, 9, stl[4])
    c.hline(13, 25, 10, kur[2])
    # Curved 90-degree cast-iron downward elbow nozzle (x=23..28, y=8..15)
    c.rect(23, 8, 27, 14, kur[0])
    c.px(28, 10, kur[0])
    c.vline(28, 11, 14, kur[0])
    c.rect(24, 9, 26, 13, stl[3])
    c.px(24, 9, stl[5])
    c.vline(24, 10, 14, stl[4])
    c.vline(27, 10, 14, kur[2])

    # Small iron pull-chain dangling beside hose (x=21, y=12..21)
    for cy in range(12, 21, 2):
        c.px(21, cy, stl[4])
        c.px(21, cy + 1, kur[2])
    c.px(21, 21, yel[4])  # brass pull-ring

    # --- Hinged Weathered Canvas Filler Spout ("Water Bag") (x=22..28, y=15..34) ---
    # Iron clamping collar at y=15
    c.rect(22, 15, 28, 16, kur[0])
    c.hline(23, 27, 15, stl[5])

    # Flexible accordion-creased tan canvas hose (x=23..28, y=17..32)
    for y in range(17, 33):
        sway = 1 if 23 <= y <= 29 else 0
        lx = 23 + sway
        rx = 27 + sway
        c.px(lx - 1, y, stw[0])
        c.px(rx + 1, y, stw[0])
        if y % 3 == 0:
            # Horizontal fabric crease shadow
            c.px(lx, y, cre[3])
            c.hline(lx + 1, rx - 1, y, stw[2])
            c.px(rx, y, stw[1])
        else:
            c.px(lx, y, cre[6] if y % 3 == 1 else cre[5])  # sunlit canvas fold
            c.hline(lx + 1, rx - 1, y, cre[4])
            c.px(rx, y, stw[3])

    # Brass nozzle cuff at bottom of canvas hose (x=24..27, y=33..34)
    c.rect(24, 33, 27, 34, yel[0])
    c.hline(24, 27, 33, yel[4])
    c.px(24, 33, yel[5])

    # Two gleaming water droplets dripping from canvas spout into drain grate!
    c.px(25, 36, whi[6])
    c.px(25, 37, gls[5])
    c.px(26, 39, gls[4])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-stn-track-dc (4x2 = 64x32, Class C, decal=True)
# Walkable horizontal standard-gauge iron railway tracks on weathered timber sleepers.
# Tiles seamlessly horizontally across x=0..63!
# ---------------------------------------------------------------------------
def make_stn_track_dc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    pav = R["pavement"]
    stn = R["stone"]
    flg = R["flagstone"]
    asp = R["asphalt"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]

    # --- Crushed Granite Track Ballast Bed (x=0..63, y=2..29, seamless mod-8 period) ---
    for x in range(64):
        # Organic feathered top & bottom gravel edge (period 8 so left/right edges tile seamlessly)
        xm = x % 8
        top_y = 2 if xm in (1, 2, 5) else (3 if xm in (0, 3, 4, 6) else 4)
        bot_y = 29 if xm in (2, 3, 6) else (28 if xm in (0, 1, 4, 5) else 27)
        for y in range(top_y, bot_y + 1):
            if y == top_y:
                col = pav[3] if (x + y) % 2 == 0 else flg[3]
            elif y == bot_y:
                col = pav[1] if (x + y) % 2 == 0 else stn[1]
            elif 14 <= y <= 17:
                # Subtle locomotive oil/cinder darkening down center of ballast
                h = (x * 7 + y * 13) % 5
                col = (asp[1], pav[1], pav[2], flg[1], stn[2])[h]
            else:
                h = (x * 11 + y * 5) % 6
                col = (pav[2], pav[3], flg[2], stn[3], pav[4], flg[3])[h]
            c.px(x, y, col)

    # Stray outer ballast pebbles along y=1..2 and y=29..30 for natural ground transition
    for px_b, py_b, pc_b in [
        (3, 2, pav[2]), (14, 2, flg[3]), (27, 1, pav[3]), (38, 2, stn[3]), (53, 2, pav[3]),
        (6, 29, pav[1]), (19, 30, pav[2]), (33, 29, flg[2]), (47, 30, pav[1]), (59, 29, stn[2]),
    ]:
        c.px(px_b, py_b, pc_b)

    # --- 8 Weathered Creosote Timber Sleepers (period 8px: sx = 1 + i*8, width 6px -> 2px gap everywhere!) ---
    for i in range(8):
        sx = 1 + i * 8
        # 1px right-side contact shadow on gravel
        c.vline(sx + 6, 5, 27, pav[0])
        c.hline(sx + 1, sx + 6, 28, pav[0])

        # Sleeper contour & weathered dark-oak body (x=sx..sx+5, y=4..27)
        c.rect(sx, 4, sx + 5, 27, dkw[1])
        c.hline(sx, sx + 4, 4, wod[4])      # top-left sunlit timber bevel
        c.vline(sx, 4, 26, wod[3])          # left sunlit edge
        for ty in range(5, 27):
            for tx in range(sx + 1, sx + 5):
                g = (tx * 3 + ty + i * 5) % 7
                if g == 0:
                    tcol = dkw[2]  # creosote wood grain crack
                elif g in (1, 2):
                    tcol = wod[3]
                elif g == 6 and tx <= sx + 2:
                    tcol = ced[3]  # weathered sun-bleached grain fiber
                else:
                    tcol = dkw[4]
                c.px(tx, ty, tcol)

        # Subtle center cinder stain on sleepers too (y=14..17)
        c.px(sx + 2, 15 + (i % 2), dkw[2])
        c.px(sx + 3, 16 - (i % 2), dkw[1])

        # Cast-Iron Rail Chairs & Spikes clamping rails at y=7..12 and y=19..24
        for ry in (8, 20):
            # Upper & lower chair lugs with iron spikes
            c.hline(sx + 1, sx + 4, ry - 1, kur[2])
            c.px(sx + 1, ry - 1, stl[4])  # left spike head glint
            c.px(sx + 4, ry - 1, kur[1])
            c.hline(sx + 1, sx + 4, ry + 4, kur[1])
            c.px(sx + 1, ry + 4, stl[3])
            c.px(sx + 4, ry + 4, kur[0])

    # --- Twin Horizontal Standard-Gauge Steel I-Beam Rails (x=0..63, y=8..11 and y=20..23) ---
    for ry in (8, 20):
        for x in range(64):
            # Cast shadow directly beneath rail foot (ry + 4) where not covered by iron chair
            if (x % 8) in (0, 7):
                c.px(x, ry + 4, pav[0])
            # Rail profile (4px tall): back contour, gleaming wheel-worn running head, shaded web, dark foot
            c.px(x, ry, stl[1])
            c.px(x, ry + 1, stl[6] if (x + ry) % 11 in (0, 1) else stl[5])
            c.px(x, ry + 2, stl[3])
            c.px(x, ry + 3, kur[1])

        # Bolted Steel Fishplate Rail-Joint Splice at x=30..33
        c.px(31, ry + 1, stl[3])  # 1px thermal expansion rail joint seam!
        c.hline(30, 33, ry + 2, stl[4])
        c.px(30, ry + 2, stl[6])  # fishplate bolt 1
        c.px(33, ry + 2, stl[6])  # fishplate bolt 2
        c.hline(30, 33, ry + 3, kur[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-stn-trolley", 2, 2, "Class A", make_stn_trolley),
    ("wz-w03-stn-clock", 2, 3, "Class A", make_stn_clock),
    ("wz-w03-stn-bench", 3, 2, "Class A", make_stn_bench),
    ("wz-w03-stn-sign", 3, 2, "Class A", make_stn_sign),
    ("wz-w03-stn-lamp", 2, 3, "Class A", make_stn_lamp),
    ("wz-w03-stn-ticket", 3, 3, "Class A", make_stn_ticket),
    ("wz-w03-stn-signal", 2, 3, "Class A", make_stn_signal),
    ("wz-w03-stn-coal-bin", 3, 2, "Class A", make_stn_coal_bin),
    ("wz-w03-stn-water-cr", 2, 3, "Class A", make_stn_water_cr),
    ("wz-w03-stn-track-dc", 4, 2, "Class C", make_stn_track_dc),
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
        "W03 Wizarding World Grounds - Batch w03_b09 Wizarding Station, Platform & Trolley (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 37, 49, 255),
            outline=(58, 66, 84, 255),
        )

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
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 94, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w03-", "")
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
