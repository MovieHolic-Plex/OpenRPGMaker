#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b02.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b02
Title: 황무지 개조 차량·장갑 트럭·바이크 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
for _p in (HARNESS_ROOT / "src", HARNESS_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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


def draw_knobby_wheel(c: Canvas, cx: int, cy: int, r: float, hub_col: RGBA | None = None) -> None:
    """Draw a chunky 3/4 wasteland off-road tire with perimeter tread lugs and bolted hub."""
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    hcol = hub_col or cha[4]

    c.ellipse(cx, cy, r + 0.6, r + 0.6, ink[0])
    c.ellipse(cx, cy, r - 0.3, r - 0.3, kur[2])
    c.ellipse(cx - 0.5, cy - 0.5, r - 1.2, r - 1.2, kur[3])
    # Knobby tread lugs around outer perimeter
    for deg in range(0, 360, 40):
        rad = math.radians(deg)
        lx = int(round(cx + (r + 0.3) * math.cos(rad)))
        ly = int(round(cy + (r + 0.3) * math.sin(rad)))
        c.px(lx, ly, ink[0])
        ix = int(round(cx + (r - 0.8) * math.cos(rad)))
        iy = int(round(cy + (r - 0.8) * math.sin(rad)))
        c.px(ix, iy, kur[4] if deg < 180 else kur[1])
    # Steel wheel rim & rusted center hub
    c.ellipse(cx, cy, max(1.6, r * 0.52), max(1.6, r * 0.52), ink[0])
    c.ellipse(cx, cy, max(1.1, r * 0.38), max(1.1, r * 0.38), hcol)
    c.px(cx - 1, cy - 1, stl[5])
    c.px(cx, cy, ink[1])


# ---------------------------------------------------------------------------
# 1. wl-w03-veh-rig — 64x48px (4x3, Class A)
# 장갑 개조 워 리그 트럭 — Armored scrap-plated heavy truck cab with cowcatcher ram and stacks.
# ---------------------------------------------------------------------------
def make_veh_rig() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(33, 43, 28.0, 3.2, ink[1])

    # Far-side wheel hints (3/4 depth peek at bottom-left)
    c.ellipse(15, 37, 4.5, 4.0, ink[0])
    c.ellipse(15, 37, 3.3, 2.8, kur[1])

    # Rear fifth-wheel hitch chassis deck (x=47..61, y=26..39)
    c.rect(47, 26, 61, 38, ink[0])
    c.rect(48, 27, 60, 32, ibu[3])
    c.hline(48, 60, 27, stl[5])
    c.rect(48, 33, 60, 37, kur[2])
    # Fifth-wheel turntable coupling plate on top plane
    c.ellipse(55, 29, 4.2, 2.0, ink[0])
    c.ellipse(55, 29, 3.2, 1.3, stl[4])
    c.px(55, 29, ink[0])
    # Rear red tail lamp
    c.rect(59, 33, 60, 35, red[4])

    # Twin tall vertical exhaust stacks behind cab (x=47..54, y=2..35)
    # Back-right stack (slightly higher for 3/4 depth)
    c.rect(50, 2, 53, 28, ink[0])
    c.vline(51, 3, 27, stl[5])
    c.vline(52, 3, 27, stl[3])
    c.px(51, 2, ink[0])
    # Foreground stack with perforated rust heat-shield
    c.rect(46, 4, 50, 35, ink[0])
    c.vline(47, 5, 34, stl[6])
    c.vline(48, 5, 34, stl[4])
    c.vline(49, 5, 34, ibu[2])
    c.rect(46, 13, 50, 28, ink[0])
    for sy in range(14, 28):
        c.px(47, sy, cha[5] if sy % 2 else stl[5])
        c.px(48, sy, ink[0] if sy % 3 == 1 else cha[4])
        c.px(49, sy, cha[2])

    # Armored heavy cab (x=28..47, y=7..38)
    # Distinct 3/4 cab roof top plane (y=7..15)
    c.rect(28, 7, 46, 16, ink[0])
    c.rect(29, 8, 45, 15, ibu[5])
    c.hline(29, 45, 8, stl[6])
    c.vline(29, 8, 15, stl[5])
    # Roof gunner hatch ring & rusted roof patch
    c.ellipse(38, 11, 4.2, 2.2, ink[0])
    c.ellipse(38, 11, 3.2, 1.4, stl[4])
    c.rect(30, 10, 33, 13, cha[4])
    # Roof clearance amber lights
    for lx in (29, 32, 35):
        c.px(lx, 8, aka[6])

    # Cab front & side armored body (y=16..38)
    c.rect(27, 16, 46, 38, ink[0])
    c.rect(28, 17, 45, 37, ibu[3])
    # Armored slit windshield facing left-front (x=27..31, y=15..22)
    c.rect(27, 15, 32, 23, ink[0])
    c.rect(28, 16, 31, 22, stl[3])
    c.hline(28, 31, 18, R["glass"][5])
    c.hline(28, 31, 20, R["glass"][3])
    # Side armored window shutter with firing slit (x=34..43, y=17..23)
    c.frame(34, 17, 43, 23, ink[0])
    c.rect(35, 18, 42, 22, stl[4])
    c.hline(36, 41, 20, ink[0])
    # Welded scrap door plate & diagonal rust armor brace
    c.frame(33, 24, 44, 36, ink[0])
    c.rect(34, 25, 43, 35, ibu[2])
    c.hline(34, 43, 25, ibu[4])
    c.line(34, 25, 43, 35, cha[4])
    c.line(34, 35, 43, 25, stl[4])
    # Rivet studs & red war-clan stripe
    for rx in (35, 42):
        for ry in (18, 22, 26, 34):
            c.px(rx, ry, stl[6])
    c.rect(37, 28, 40, 31, red[4])
    c.hline(37, 40, 28, red[5])

    # Long armored engine hood (x=11..28, y=18..38)
    # 3/4 hood top plane (y=18..25)
    c.rect(11, 18, 28, 26, ink[0])
    c.rect(12, 19, 27, 25, ibu[4])
    c.hline(12, 27, 19, stl[6])
    # Supercharger blower scoop protruding through hood!
    c.rect(16, 13, 23, 20, ink[0])
    c.rect(17, 14, 22, 19, stl[5])
    c.hline(17, 22, 14, stl[6])
    c.rect(16, 15, 18, 18, red[4])  # red butterfly intake valves!
    # Hood side armored louver skirt & rust panels (y=26..37)
    c.rect(11, 26, 28, 37, ink[0])
    c.rect(12, 27, 27, 36, cha[3])
    c.hline(12, 27, 27, cha[5])
    for lx in range(15, 26, 3):
        c.vline(lx, 29, 33, ink[0])
        c.vline(lx + 1, 29, 33, ibu[4])
    # Protected yellow headlamp caged at front of hood
    c.rect(11, 27, 13, 30, yel[5])
    c.px(11, 28, ink[0])

    # Massive V-angled front cowcatcher ram plow (x=2..13, y=21..42)
    for y in range(22, 42):
        dx = (41 - y) // 3
        x_left = max(2, 3 + dx)
        c.hline(x_left, 13, y, ink[0])
        if 23 <= y <= 40:
            # Top edge highlight + diagonal hazard bars
            for x in range(x_left + 1, 13):
                if y <= 25:
                    col = stl[5]
                elif (x + y) % 5 in (0, 1):
                    col = aka[6] if y < 33 else cha[5]
                else:
                    col = ibu[2] if y > 34 else stl[3]
                c.px(x, y, col)
    # Welded ram spikes protruding left
    for sy in (26, 31, 36, 40):
        sx = 2 + (41 - sy) // 3
        c.hline(max(0, sx - 2), sx, sy, stl[5])
        c.hline(max(0, sx - 1), sx, sy + 1, ink[0])

    # Heavy running board step & fuel saddle tank under cab
    c.rect(26, 36, 36, 40, ink[0])
    c.rect(27, 37, 35, 39, stl[4])
    c.hline(27, 35, 37, stl[5])

    # Three oversized knobby war-rig wheels (front, drive-1, drive-2)
    draw_knobby_wheel(c, 19, 39, 5.6, cha[4])
    draw_knobby_wheel(c, 42, 39, 5.6, stl[4])
    draw_knobby_wheel(c, 55, 39, 5.6, cha[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-veh-bug — 64x32px (4x2, Class B)
# 사막 정찰 개조 버기 — Open roll-cage dune buggy with chunky tires and rear spare wheel.
# ---------------------------------------------------------------------------
def make_veh_bug() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    wod = R["wood"]

    # Ground shadow
    c.ellipse(32, 28, 27.0, 2.5, ink[1])

    # Far-side tire tops peeking in 3/4 depth
    c.ellipse(13, 21, 4.2, 3.8, ink[0])
    c.ellipse(13, 21, 3.0, 2.6, kur[1])
    c.ellipse(44, 20, 4.8, 4.2, ink[0])
    c.ellipse(44, 20, 3.6, 3.0, kur[1])

    # Rear-mounted angled spare knobby tire (x=51..61, y=7..21)
    c.ellipse(56, 14, 4.8, 6.2, ink[0])
    c.ellipse(56, 14, 3.8, 5.2, kur[2])
    c.ellipse(55.5, 14, 2.2, 3.2, cha[5])
    c.px(55, 14, ink[0])
    # Steel spare-tire bracket bars
    c.line(48, 12, 55, 13, ink[0])
    c.line(48, 18, 55, 16, stl[4])

    # Exposed rear V6 engine & chrome exhaust header (x=42..53, y=11..23)
    c.rect(42, 12, 52, 22, ink[0])
    c.rect(43, 13, 51, 21, ibu[3])
    c.hline(43, 50, 13, stl[5])
    # Red valve covers & twin chrome air filters on top
    c.rect(44, 10, 49, 13, ink[0])
    c.rect(45, 11, 48, 12, red[4])
    c.px(46, 10, stl[6])
    c.px(48, 10, stl[6])
    # Upswept stinger exhaust pipe
    c.line(50, 18, 56, 9, ink[0])
    c.line(50, 17, 55, 9, stl[5])

    # Cockpit interior visible inside open roll-cage (x=22..42, y=10..22)
    c.rect(22, 16, 42, 23, ink[0])
    # Tanned leather bucket seats (back & foreground in 3/4)
    c.rect(31, 10, 35, 18, wod[2])
    c.rect(34, 11, 39, 20, ink[0])
    c.rect(35, 12, 38, 19, cha[4])
    c.vline(35, 12, 18, cha[6])
    # Steering column & wheel
    c.line(23, 16, 28, 12, stl[4])
    c.line(27, 10, 29, 14, ink[0])
    c.px(28, 11, kur[4])

    # Low desert-ochre wedge nose & side body pod (x=8..43, y=14..24)
    # 3/4 sloped front hood top plane (x=9..24, y=13..18)
    for y in range(13, 19):
        x_start = 9 + max(0, 16 - y) * 2
        c.hline(x_start, 24, y, aka[5] if y < 16 else aka[4])
        c.px(x_start, y, ink[0])
    c.hline(14, 24, 13, ink[0])
    c.hline(15, 23, 14, aka[6])  # crisp top-left hood highlight
    # Side body rocker panel with black & white racing number patch
    c.rect(10, 18, 43, 24, ink[0])
    c.rect(11, 19, 42, 23, cha[4])
    c.hline(11, 42, 19, aka[5])
    c.rect(26, 19, 32, 22, yel[5])
    c.px(28, 20, ink[0])
    c.px(30, 20, ink[0])

    # Open tubular steel 3/4 roll-cage (x=21..44, y=4..19)
    # Far roof rail (y=4..5) + Near roof rail (y=7..8) showing clear 3/4 top rectangle!
    c.hline(25, 41, 4, ink[0])
    c.hline(26, 40, 5, stl[4])
    c.hline(24, 42, 7, ink[0])
    c.hline(24, 42, 8, stl[6])
    # Roof cross-bars connecting far & near rails
    for rbx in (25, 33, 41):
        c.line(rbx, 4, rbx - 1, 8, stl[5])
    # Roof light-bar with 3 bright scout spotlights!
    for lx in (25, 28, 31):
        c.rect(lx, 3, lx + 1, 5, ink[0])
        c.px(lx, 4, yel[5])
    # Front A-pillar, center B-pillar, rear C-pillar struts
    c.line(24, 8, 19, 16, ink[0])
    c.line(25, 8, 20, 16, stl[5])
    c.vline(33, 8, 18, ink[0])
    c.vline(34, 8, 18, stl[5])
    c.line(42, 8, 47, 15, ink[0])
    c.line(41, 8, 46, 15, stl[4])

    # Front tubular bull-bar bumper, skid plate & red coil-over shocks (x=4..13, y=15..24)
    c.rect(4, 16, 10, 22, ink[0])
    c.hline(5, 9, 17, stl[5])
    c.rect(5, 18, 7, 20, yel[5])  # twin fog lamps
    c.vline(15, 15, 21, red[4])   # red coil spring visible in wheel well

    # Oversized chunky sand tires (front r=5.0, larger rear paddle tire r=5.8)
    draw_knobby_wheel(c, 16, 24, 5.0, aka[5])
    draw_knobby_wheel(c, 46, 23, 5.8, aka[5])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-veh-bik — 48x32px (3x2, Class B)
# 고철 삼륜 바이크 — Welded wasteland trike motorcycle with rusty exhaust and saddlebags.
# ---------------------------------------------------------------------------
def make_veh_bik() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    wod = R["wood"]
    mid = R["midori"]

    # Ground shadow
    c.ellipse(24, 28, 19.5, 2.4, ink[1])

    # Far-side rear trike wheel (offset up-left in 3/4 perspective!)
    draw_knobby_wheel(c, 34, 19, 4.5, cha[3])

    # Rear welded cargo platform & bedroll strapped behind seat (x=31..44, y=9..21)
    c.rect(31, 13, 44, 20, ink[0])
    c.rect(32, 14, 43, 18, ibu[3])
    c.hline(32, 43, 14, stl[5])
    # Olive canvas bedroll lashed on top rack (3/4 cylinder)
    c.rect(34, 8, 43, 13, ink[0])
    c.rect(35, 9, 42, 12, mid[4])
    c.hline(35, 42, 9, mid[6])
    c.vline(37, 9, 12, aka[5])
    c.vline(40, 9, 12, aka[5])

    # Teardrop rusted red fuel tank (x=17..26, y=10..16)
    c.ellipse(21.5, 13, 4.8, 3.2, ink[0])
    c.ellipse(21.5, 13, 3.8, 2.3, red[3])
    c.hline(19, 23, 11, red[5])
    c.hline(19, 24, 13, yel[4])  # faded cream pinstripe
    c.px(21, 10, stl[6])         # chrome gas cap

    # Exposed finned V-twin engine block under tank (x=18..27, y=16..24)
    c.rect(18, 16, 27, 24, ink[0])
    for fy in range(17, 23):
        c.hline(19, 25, fy, stl[5] if fy % 2 == 1 else ibu[2])
    c.px(20, 18, cha[5])
    c.px(24, 18, cha[5])

    # Stepped stitched leather rider saddle (x=25..34, y=11..17)
    c.rect(25, 12, 33, 17, ink[0])
    c.rect(26, 13, 32, 16, wod[3])
    c.hline(26, 31, 13, wod[5])
    c.rect(31, 9, 34, 14, ink[0])  # sissy-bar backrest
    c.vline(32, 10, 13, wod[4])

    # Bulging leather saddlebag draped over rear fender (x=27..37, y=16..23)
    c.rect(27, 16, 36, 23, ink[0])
    c.rect(28, 17, 35, 22, cha[4])
    c.hline(28, 35, 17, cha[6])
    # Brass strap buckles
    c.vline(30, 17, 21, cha[2])
    c.px(30, 20, cha[7])
    c.vline(33, 17, 21, cha[2])
    c.px(33, 20, cha[7])

    # Long twin rusted exhaust pipes running along bottom to rear (x=20..45, y=22..26)
    c.rect(20, 22, 45, 25, ink[0])
    c.hline(21, 44, 23, cha[5])
    c.hline(21, 44, 24, cha[3])
    c.hline(36, 44, 23, stl[5])

    # Raked front girder fork, wide 3/4 handlebars & round headlamp
    # Front wheel first so fork overlaps hub cleanly
    draw_knobby_wheel(c, 10, 23, 5.2, stl[4])

    # Twin girder fork tubes (from x=17,y=7 down to hub x=10,y=23)
    c.line(17, 8, 9, 23, ink[0])
    c.line(18, 8, 10, 23, stl[5])
    c.line(19, 9, 11, 23, stl[3])
    # Front sheet-metal fender arch
    c.hline(8, 13, 17, cha[4])
    c.hline(7, 13, 18, ink[0])
    # Caged amber headlamp at top of fork
    c.rect(13, 9, 16, 13, ink[0])
    c.rect(14, 10, 15, 12, yel[5])
    # Wide 3/4 bullhorn handlebars (far grip + near grip!)
    c.line(16, 5, 18, 8, ink[0])
    c.hline(14, 17, 5, aka[4])
    c.line(18, 8, 21, 6, stl[6])
    c.hline(20, 23, 6, aka[5])

    # Foreground right chunky trike wheel
    draw_knobby_wheel(c, 38, 23, 5.5, cha[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-veh-flb — 64x48px (4x3, Class A)
# 고철 운반 평판 트럭 — Weathered pickup truck bed piled with scrap steel and fuel drums.
# ---------------------------------------------------------------------------
def make_veh_flb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mid = R["midori"]
    flw = R["floorwood"]
    ced = R["cedar"]
    wod = R["wood"]
    gls = R["glass"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(33, 43, 28.0, 3.0, ink[1])

    # Cargo piled onto the flatbed first/middle so side stakes layer naturally!
    # Flatbed timber deck platform (x=25..60, y=21..38)
    c.rect(25, 21, 60, 37, ink[0])
    # 3/4 top wooden plank deck (y=22..29)
    c.rect(26, 22, 59, 29, flw[3])
    c.hline(26, 59, 22, ced[5])
    c.hline(26, 59, 25, wod[2])
    c.hline(26, 59, 28, wod[2])

    # Cargo 1: Standing red steel fuel drum (x=27..35, y=10..26)
    c.rect(27, 11, 35, 26, ink[0])
    for y in range(12, 26):
        c.px(28, y, red[3])
        c.px(29, y, red[5])
        c.px(30, y, red[4])
        c.px(31, y, red[3])
        c.px(32, y, red[2])
        c.px(33, y, red[2])
        c.px(34, y, red[1])
    c.hline(28, 34, 17, yel[4])  # hazard band on red drum
    c.hline(28, 34, 21, red[1])
    c.ellipse(31, 11, 4.0, 1.8, ink[0])
    c.ellipse(31, 11, 3.0, 1.1, red[4])

    # Cargo 2: Standing olive-green chemical/fuel drum slightly behind (x=35..43, y=9..25)
    c.rect(35, 10, 43, 25, ink[0])
    for y in range(11, 25):
        c.px(36, y, mid[4])
        c.px(37, y, mid[6])
        c.px(38, y, mid[5])
        c.px(39, y, mid[4])
        c.px(40, y, mid[3])
        c.px(41, y, mid[2])
        c.px(42, y, mid[1])
    c.hline(36, 42, 16, mid[2])
    c.ellipse(39, 10, 4.0, 1.8, ink[0])
    c.ellipse(39, 10, 3.0, 1.1, mid[5])

    # Cargo 3: Heap of rusted steel I-beams, corrugated sheets & gear wheel (x=43..59, y=13..27)
    # Angled rusted I-beam girders jutting past tailgate
    c.rect(43, 17, 61, 22, ink[0])
    c.hline(44, 60, 18, cha[6])
    c.hline(44, 60, 19, cha[4])
    c.hline(44, 60, 20, cha[2])
    # Slanted corrugated scrap sheet
    c.rect(44, 13, 55, 18, ink[0])
    for sy in range(14, 18):
        c.hline(45, 54, sy, stl[5] if sy % 2 == 0 else ibu[3])
    # Salvaged spoked iron gear wheel leaning on pile
    c.ellipse(51, 22, 4.5, 4.5, ink[0])
    c.ellipse(51, 22, 3.5, 3.5, stl[4])
    c.ellipse(51, 22, 1.5, 1.5, ink[0])
    # Orange tie-down rope lashing cargo to bed rails
    c.line(30, 12, 33, 29, aka[6])
    c.line(41, 11, 46, 29, aka[5])

    # Flatbed front & side wooden stake-rack rails & steel rub-rail (y=26..36)
    c.rect(26, 30, 59, 35, ibu[2])
    c.hline(26, 59, 30, stl[4])
    c.hline(26, 59, 35, ink[0])
    for sx in (28, 36, 44, 52, 58):
        c.rect(sx, 24, sx + 1, 31, ink[0])
        c.vline(sx, 25, 30, ced[4])
    # Rear mudflap & taillight
    c.rect(57, 36, 59, 41, ink[0])
    c.px(59, 32, red[4])

    # Weathered faded-blue pickup cab on left (x=4..26, y=10..38)
    # 3/4 Cab roof top plane (x=13..25, y=10..16)
    c.rect(13, 10, 25, 16, ink[0])
    c.rect(14, 11, 24, 15, til[5])
    c.hline(14, 24, 11, til[6])
    c.rect(18, 12, 21, 14, cha[4])  # sun-peeled rust spot on roof
    # Cab body & side door (x=12..25, y=16..37)
    c.rect(12, 16, 25, 37, ink[0])
    c.rect(13, 17, 24, 36, til[3])
    # Angled windshield (x=11..15, y=15..22) + side door window (x=16..23, y=17..22)
    c.rect(12, 16, 15, 22, gls[3])
    c.vline(13, 17, 21, gls[5])
    c.frame(16, 16, 23, 23, ink[0])
    c.rect(17, 17, 22, 22, gls[2])
    c.line(17, 21, 21, 17, gls[5])
    # Cab door seam, rust rocker & chrome handle
    c.frame(15, 24, 23, 35, ink[1])
    c.hline(20, 21, 26, stl[6])
    c.rect(14, 33, 23, 36, cha[3])

    # Pickup nose & 3/4 front hood plane (x=4..14, y=21..37)
    c.rect(4, 21, 14, 37, ink[0])
    c.rect(5, 22, 13, 27, til[4])
    c.hline(5, 13, 22, til[6])
    c.rect(7, 23, 10, 25, cha[4])  # rusted hood patch
    # Front fender & chrome slatted grille
    c.rect(5, 28, 13, 36, til[2])
    c.rect(4, 27, 6, 34, stl[4])
    c.px(5, 28, yel[5])  # headlight
    c.rect(3, 34, 7, 37, ink[0])
    c.hline(4, 6, 35, stl[5])  # front bumper

    # Front & dual-rear knobby truck tires
    draw_knobby_wheel(c, 13, 39, 5.5, stl[4])
    draw_knobby_wheel(c, 48, 39, 5.6, cha[4])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-veh-tnk — 64x48px (4x3, Class A)
# 녹슨 유조차 탱크 트레일러 — Cylindrical rusted tanker trailer chassis with hazard markings.
# ---------------------------------------------------------------------------
def make_veh_tnk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    crm = R["cream"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(34, 43, 27.0, 3.0, ink[1])

    # Heavy I-beam trailer undercarriage, front kingpin hitch & jack legs (y=31..44)
    c.rect(4, 31, 59, 36, ink[0])
    c.hline(5, 58, 32, stl[4])
    c.hline(5, 58, 33, ibu[2])
    c.hline(5, 58, 34, cha[3])
    # Front landing-gear support legs & sand footpad (x=11..16, y=34..44)
    c.rect(12, 34, 15, 44, ink[0])
    c.vline(13, 35, 43, stl[4])
    c.vline(14, 35, 43, ibu[2])
    c.rect(10, 42, 17, 44, ink[0])
    c.hline(11, 16, 43, stl[5])
    # Hand crank on landing leg
    c.hline(15, 17, 37, cha[5])

    # Massive horizontal cylindrical tank body (x=8..58, y=9..32)
    for x in range(10, 58):
        is_strap = x in (19, 31, 43, 53)
        for y in range(9, 33):
            ny = (y - 20.5) / 11.5  # -1 top .. +1 bottom
            if y in (9, 32):
                col = ink[0]
            elif is_strap:
                col = ink[0] if abs(ny) > 0.8 else (stl[4] if ny < -0.1 else kur[2])
            else:
                if ny < -0.62:
                    col = crm[4]
                elif ny < -0.22:
                    col = crm[5]
                elif ny < 0.22:
                    col = ibu[5]
                elif ny < 0.60:
                    col = ibu[3]
                else:
                    col = ibu[2]
            c.px(x, y, col)

    # Right rear curved bulkhead cap
    c.ellipse(57, 20.5, 3.0, 11.5, ink[0])
    c.ellipse(56.5, 20.5, 2.0, 10.5, ibu[3])

    # Left front 3/4 elliptical domed bulkhead face (cx=10, cy=20.5, rx=4.5, ry=11.5)
    c.ellipse(10, 20.5, 4.6, 11.5, ink[0])
    c.ellipse(10, 20.5, 3.6, 10.4, ibu[4])
    c.ellipse(9.4, 18.5, 2.2, 6.8, crm[5])

    # Faded orange-red longitudinal stripe & heavy rust drips on tank wall
    c.hline(14, 56, 20, aka[4])
    c.hline(14, 56, 21, red[3])
    # Rust patches & vertical drip streaks from top manholes
    for rx, ry, rh in ((22, 12, 11), (23, 13, 8), (38, 13, 13), (39, 14, 9), (48, 16, 10)):
        c.vline(rx, ry, ry + rh, cha[4] if rx % 2 == 0 else cha[3])
    c.rect(21, 22, 26, 27, cha[3])
    c.rect(22, 23, 25, 25, cha[4])

    # Prominent flammable hazard diamond placard (cx=48, cy=20)
    for dy in range(-3, 4):
        w = 3 - abs(dy)
        c.hline(48 - w, 48 + w, 20 + dy, ink[0])
    for dy in range(-2, 3):
        w = 2 - abs(dy)
        col = red[4] if dy <= 0 else yel[5]
        c.hline(48 - w, 48 + w, 20 + dy, col)

    # Distinct 3/4 Top Catwalk Grating & Twin Bolted Manhole Domes (y=5..11)
    c.rect(15, 7, 53, 11, ink[0])
    c.hline(16, 52, 8, stl[6])
    c.hline(16, 52, 9, stl[4])
    c.hline(16, 52, 10, ibu[3])
    for mx in (23, 41):
        c.ellipse(mx, 7.5, 3.6, 2.0, ink[0])
        c.ellipse(mx, 7.2, 2.6, 1.2, stl[5])
        c.px(mx - 1, 7, stl[6])

    # Side maintenance ladder bolted down center-left of tank (x=33..37, y=9..35)
    c.vline(33, 9, 35, ink[0])
    c.vline(34, 9, 35, stl[5])
    c.vline(37, 9, 35, ink[0])
    c.vline(36, 9, 35, stl[4])
    for ry in range(12, 35, 4):
        c.hline(34, 36, ry, stl[5])
        c.hline(34, 36, ry + 1, ink[0])

    # Lower discharge hose tube & red brass valve manifold (x=18..31, y=33..37)
    c.rect(18, 34, 31, 37, ink[0])
    c.hline(19, 30, 35, kur[4])
    c.rect(24, 32, 27, 35, red[4])

    # Tandem rear dual-axle wheels
    draw_knobby_wheel(c, 43, 39, 5.2, stl[4])
    draw_knobby_wheel(c, 54, 39, 5.2, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-veh-bus — 64x48px (4x3, Class A)
# 요새화된 폐버스 셸터 — Armored rusted bus hull with welded steel window shutters.
# ---------------------------------------------------------------------------
def make_veh_bus() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(32, 43, 29.0, 3.0, ink[1])

    # Long rounded 3/4 bus hull (x=5..60, y=6..40)
    # 1) Distinct 3/4 curved roof top plane (x=9..59, y=6..16)
    c.rect(9, 6, 59, 16, ink[0])
    c.rect(10, 7, 58, 15, aka[6])
    c.hline(11, 57, 7, yel[5])
    c.hline(10, 58, 14, cha[6])
    # Roof longitudinal ribs & rust patches
    c.hline(12, 56, 10, cha[6])
    c.rect(22, 8, 29, 13, cha[4])
    c.rect(45, 9, 52, 13, cha[5])
    # Two popped armored roof escape hatches on 3/4 roof plane
    for hx in (17, 38):
        c.rect(hx, 8, hx + 6, 13, ink[0])
        c.rect(hx + 1, 9, hx + 5, 12, ibu[5])
        c.hline(hx + 1, hx + 5, 9, stl[6])
    # Welded rooftop defensive spike/barricade rail along front-top edge
    for sx in range(12, 57, 5):
        c.vline(sx, 4, 7, ink[0])
        c.px(sx, 5, stl[5])
    c.hline(12, 55, 5, stl[4])

    # 2) Left 3/4 bus front nose & armored cowling (x=4..13, y=13..39)
    c.rect(6, 14, 13, 24, ink[0])
    # Bolted steel armor plate over front windshield with dark vision slit
    c.rect(7, 15, 12, 22, ibu[4])
    c.vline(7, 15, 22, stl[5])
    c.hline(8, 11, 18, ink[0])
    # Short protruding school-bus engine hood nose (x=3..12, y=23..38)
    c.rect(3, 24, 12, 38, ink[0])
    c.rect(4, 25, 11, 29, aka[6])  # hood top plane
    c.hline(4, 11, 25, yel[5])
    c.rect(4, 30, 11, 37, cha[5])  # front grille & fenders
    for gy in (31, 33, 35):
        c.hline(5, 8, gy, ink[0])
    c.px(4, 31, yel[5])  # cracked left headlamp
    c.px(10, 31, aka[5])
    # Heavy welded steel front bumper
    c.rect(2, 36, 12, 39, ink[0])
    c.hline(3, 11, 37, stl[4])

    # 3) Long side bus wall (x=12..59, y=15..39)
    c.rect(12, 15, 59, 39, ink[0])
    c.rect(13, 16, 58, 38, cha[6])
    c.hline(13, 58, 16, aka[6])
    # Classic black/dark-steel bus rub-rails along lower flank
    c.hline(13, 58, 28, ink[0])
    c.hline(13, 58, 29, kur[3])
    c.hline(13, 58, 33, ink[0])
    # Lower rusted skirt panels
    c.rect(13, 34, 58, 38, cha[4])
    for rx in (25, 26, 40, 41, 42, 53):
        c.vline(rx, 30, 37, cha[3])

    # Reinforced bifold bus entry door (x=14..20, y=18..37)
    c.frame(14, 18, 20, 37, ink[0])
    c.rect(15, 19, 19, 36, ibu[3])
    c.vline(17, 19, 36, ink[0])
    c.rect(15, 20, 16, 24, stl[5])
    c.rect(18, 20, 19, 24, stl[4])

    # Four bus passenger windows plated with mismatched welded steel shutters & peep-slots!
    shutter_specs = [
        (22, 29, stl[4], stl[6]),
        (31, 38, cha[4], cha[6]),
        (40, 47, ibu[4], stl[5]),
        (49, 56, stl[3], stl[5]),
    ]
    for wx0, wx1, fill_c, hi_c in shutter_specs:
        c.frame(wx0, 18, wx1, 26, ink[0])
        c.rect(wx0 + 1, 19, wx1 - 1, 25, fill_c)
        c.hline(wx0 + 1, wx1 - 1, 19, hi_c)
        # Firing / lookout slit
        c.hline(wx0 + 2, wx1 - 2, 22, ink[0])
        # Corner weld rivets
        c.px(wx0 + 1, 20, stl[6])
        c.px(wx1 - 1, 20, stl[6])
        c.px(wx0 + 1, 24, ink[1])
        c.px(wx1 - 1, 24, ink[1])

    # Red painted shelter cross / warning stripe near rear
    c.rect(55, 29, 57, 32, red[4])

    # Deflated half-buried tires + cinderblock cribbing supports under axle (y=36..43)
    for cx_w in (11, 47):
        c.ellipse(cx_w, 39, 5.2, 4.2, ink[0])
        c.ellipse(cx_w, 39, 4.0, 3.0, kur[2])
        c.ellipse(cx_w, 39, 1.8, 1.4, cha[4])
    # Stacked concrete cinderblocks propping center & rear frame
    for bx in (26, 53):
        c.rect(bx, 38, bx + 6, 43, ink[0])
        c.rect(bx + 1, 39, bx + 5, 42, con[3])
        c.hline(bx + 1, bx + 5, 39, con[5])
        c.px(bx + 2, 41, ink[0])
        c.px(bx + 4, 41, ink[0])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-veh-whl — 48x32px (3x2, Class C)
# 예비 타이어 거치대 — Steel rack holding oversized knobby off-road spare tires.
# ---------------------------------------------------------------------------
def make_veh_whl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground shadow
    c.ellipse(24, 28, 20.0, 2.5, ink[1])

    # Welded angle-iron back frame rail & left/right A-frame uprights (x=4..41, y=7..28)
    c.hline(6, 39, 12, ink[0])
    c.hline(6, 39, 13, stl[3])
    for lx in (5, 38):
        c.rect(lx, 8, lx + 2, 28, ink[0])
        c.vline(lx + 1, 9, 27, stl[4])
        c.px(lx + 1, 9, stl[6])
    # Foot base plates
    c.rect(3, 26, 9, 28, ink[0])
    c.hline(4, 8, 27, cha[4])
    c.rect(36, 26, 42, 28, ink[0])
    c.hline(37, 41, 27, cha[4])

    # 4 upright oversized knobby tires racked side-by-side in 3/4 view (x=8..36, y=5..26)
    tire_xs = [8, 15, 22, 29]
    for idx, tx in enumerate(tire_xs):
        # Each upright tire is 6px wide x 21px tall with curved crown & chunky tread blocks
        c.rect(tx, 6, tx + 6, 25, ink[0])
        c.hline(tx + 1, tx + 5, 5, ink[0])
        c.hline(tx + 1, tx + 5, 26, ink[0])
        for y in range(6, 26):
            is_lug = (y + idx) % 3 == 0
            if y < 9:
                base = kur[4] if is_lug else kur[3]
            elif y < 17:
                base = kur[3] if is_lug else kur[2]
            else:
                base = kur[2] if is_lug else kur[1]
            for dx in range(1, 6):
                col = base
                if dx == 1 and is_lug and y < 18:
                    col = kur[5]
                elif dx == 3 and not is_lug:
                    col = ink[0]  # central tread groove!
                c.px(tx + dx, y, col)
        # White/yellow chalk size mark on 2nd tire
        if idx == 1:
            c.px(tx + 2, 10, aka[6])
            c.px(tx + 4, 11, aka[6])

    # Front horizontal steel retention bar & padlock chain across tires (y=17..19)
    c.rect(5, 17, 39, 19, ink[0])
    c.hline(6, 38, 18, stl[5])
    c.hline(18, 24, 18, cha[4])  # rust patch on bar
    # Lower front rail
    c.rect(5, 24, 38, 26, ink[0])
    c.hline(6, 37, 25, ibu[3])

    # 5th spare tire leaning diagonally in front-right showcasing full 5-lug steel wheel rim!
    draw_knobby_wheel(c, 37, 21, 6.4, cha[5])
    # Extra lug bolts detail on leaning wheel hub
    c.px(36, 19, stl[6])
    c.px(38, 20, stl[6])
    c.px(37, 22, ink[0])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-veh-can — 32x32px (2x2, Class C)
# 차량용 연료통 랙 — Welded frame holding red steel fuel jerrycans and funnel.
# ---------------------------------------------------------------------------
def make_veh_can() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground contact shadow
    c.rect(3, 27, 28, 29, ink[1])

    # Back rim of welded steel carrier tray
    c.rect(3, 12, 28, 28, ink[0])
    c.hline(4, 27, 13, stl[4])

    # Three stamped 20L steel jerrycans standing side-by-side inside rack (x=5..11, 12..18, 19..25)
    can_specs = [
        (5, red),
        (12, red),
        (19, aka),  # third can weathered rust-orange for variety!
    ]
    for cx0, ramp in can_specs:
        # 3/4 triple-bar carry handle top (y=7..11)
        c.rect(cx0, 7, cx0 + 6, 25, ink[0])
        c.hline(cx0 + 1, cx0 + 5, 8, ramp[5])
        c.px(cx0 + 2, 9, ink[0])
        c.px(cx0 + 4, 9, ink[0])
        # Brass/yellow flip spout cap on front-left of top plane
        c.rect(cx0 + 1, 9, cx0 + 2, 10, yel[5])
        # Main jerrycan body with X-stamped structural indentation (y=11..24)
        c.rect(cx0 + 1, 11, cx0 + 5, 24, ramp[3])
        c.hline(cx0 + 1, cx0 + 5, 11, ramp[5])
        c.vline(cx0 + 1, 11, 24, ramp[4])
        # Stamped X rib highlight/shadow
        c.px(cx0 + 2, 14, ramp[2])
        c.px(cx0 + 4, 14, ramp[2])
        c.px(cx0 + 3, 16, ramp[5])
        c.px(cx0 + 2, 18, ramp[2])
        c.px(cx0 + 4, 18, ramp[2])

    # Welded front steel cage basket & padlocked clamping strap (y=18..28)
    c.rect(3, 23, 28, 28, ink[0])
    c.rect(4, 24, 27, 27, ibu[3])
    c.hline(4, 27, 24, stl[5])
    # Corner vertical cage posts
    for px_c in (3, 27):
        c.rect(px_c, 13, px_c + 1, 28, ink[0])
        c.vline(px_c + (1 if px_c == 3 else 0), 14, 27, stl[5])
    # Horizontal locking strap bar across middle of jerrycans + brass padlock
    c.rect(3, 17, 28, 19, ink[0])
    c.hline(4, 27, 18, stl[5])
    c.rect(14, 18, 17, 22, ink[0])
    c.rect(15, 19, 16, 21, cha[6])  # brass padlock!

    # Long-spouted galvanized metal funnel resting angled across top-right (x=18..29, y=3..12)
    c.ellipse(25, 6, 3.8, 2.2, ink[0])
    c.ellipse(25, 6, 2.8, 1.3, stl[3])
    c.line(22, 7, 24, 10, stl[6])
    c.line(28, 7, 25, 10, stl[4])
    c.line(24, 10, 20, 14, ink[0])
    c.line(24, 9, 20, 13, cha[6])  # flexible brass/copper flex-spout

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-veh-tur — 32x32px (2x2, Class C)
# 차량 지붕 포탑 거치대 — Armored circular roof turret ring with salvaged twin barrels.
# ---------------------------------------------------------------------------
def make_veh_tur() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    mid = R["midori"]

    # Bolted circular roof-mount turret ring base in 3/4 view (cx=17, cy=22, rx=11.5, ry=6.2)
    c.ellipse(17, 23, 12.0, 6.2, ink[1])
    c.ellipse(17, 22, 11.5, 5.8, ink[0])
    c.ellipse(17, 21.5, 10.5, 4.8, ibu[3])
    c.ellipse(17, 21.0, 9.5, 4.0, stl[5])
    # Dark interior turret well
    c.ellipse(17, 21.3, 7.2, 2.8, kur[1])
    # Perimeter mounting bolts around turret ring
    for deg in range(15, 360, 45):
        rad = math.radians(deg)
        bx = int(round(17 + 10.0 * math.cos(rad)))
        by = int(round(21.5 + 4.4 * math.sin(rad)))
        c.px(bx, by, stl[6] if deg > 180 else ink[0])

    # Central pintle pedestal & rear gunner spade grips (x=15..26, y=11..22)
    c.rect(15, 14, 20, 22, ink[0])
    c.vline(16, 15, 21, stl[5])
    c.vline(17, 15, 21, ibu[3])
    # Rear spade handles & crossbar
    c.rect(22, 11, 27, 17, ink[0])
    c.vline(23, 12, 16, stl[4])
    c.vline(26, 12, 16, cha[5])
    c.hline(20, 23, 14, stl[5])

    # Olive-drab side ammunition box drum + brass cartridge belt feed (x=15..23, y=12..19)
    c.rect(15, 13, 23, 19, ink[0])
    c.rect(16, 14, 22, 18, mid[3])
    c.hline(16, 22, 14, mid[5])
    # Brass bullet links feeding into breech
    for bx in range(14, 18):
        c.px(bx, 12, cha[7] if bx % 2 == 0 else cha[5])

    # Twin heavy receiver breeches (x=11..19, y=9..16)
    c.rect(11, 9, 19, 16, ink[0])
    c.rect(12, 10, 18, 15, kur[3])
    c.hline(12, 18, 10, stl[5])

    # Sloped armored gun-shield wings flanking the barrels in 3/4 view (x=9..17, y=5..19)
    # Far-right shield wing
    c.rect(12, 5, 17, 11, ink[0])
    c.rect(13, 6, 16, 10, ibu[4])
    c.hline(13, 16, 6, stl[6])
    # Foreground sloped armor shield plate with rust & yellow hazard stripe
    c.rect(9, 8, 15, 19, ink[0])
    c.rect(10, 9, 14, 18, ibu[4])
    c.hline(10, 14, 9, stl[6])
    c.vline(10, 9, 18, stl[5])
    c.line(11, 15, 13, 17, aka[6])
    c.px(13, 12, cha[4])
    c.px(13, 13, cha[3])

    # Twin salvaged perforated-jacket autocannon barrels projecting forward-left (x=1..12, y=8..16)
    # Upper/far barrel
    c.rect(2, 8, 12, 11, ink[0])
    c.hline(3, 11, 9, stl[5])
    c.hline(3, 11, 10, kur[2])
    # Lower/near barrel with cooling perforations & muzzle brake
    c.rect(1, 12, 11, 15, ink[0])
    for x in range(2, 11):
        c.px(x, 13, ink[0] if x in (5, 7, 9) else stl[6])
        c.px(x, 14, kur[3])
    c.rect(1, 11, 3, 16, ink[0])
    c.vline(2, 12, 15, stl[5])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-veh-rut — 64x32px (4x2, Class D, decal=True)
# 황무지 타이어 바퀴 자국 — Flat dusty parallel tire tracks on cracked wasteland earth.
# ---------------------------------------------------------------------------
def make_veh_rut() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ert = R["earth"]
    soil = R["soil"]
    cha = R["cha"]
    yel = R["yellow"]

    # Ground-flush organic dusty earth patch with feathered irregular edges (NO box border!)
    for x in range(2, 62):
        # Gentle S-curve drift across the wasteland sand
        curve = 1.8 * math.sin(x * 0.11)
        cy1 = 9.5 + curve
        cy2 = 21.5 + curve
        # Taper ends naturally at left (x<9) and right (x>54)
        end_fade = min((x - 1) / 7.0, (62 - x) / 7.0, 1.0)
        if end_fade <= 0.15:
            continue

        for y in range(2, 30):
            d1 = abs(y - cy1)
            d2 = abs(y - cy2)
            d_min = min(d1, d2)
            jitter = 0.7 * math.sin(x * 0.9 + y * 1.3) + 0.5 * math.cos(x * 0.5 - y * 0.8)

            # Outer displaced sand berm & dusty earth apron around the two ruts
            if d_min <= (5.4 + jitter) * end_fade:
                if d_min <= 2.3 * end_fade:
                    # Deep compacted rut trough with repeating chevron knobby tread imprints!
                    in_rut1 = d1 < d2
                    ry_rel = (y - (cy1 if in_rut1 else cy2))
                    chevron = int(round(x + abs(ry_rel) * 1.3)) % 4
                    if chevron == 0:
                        col = soil[1]  # deep pressed lug pocket
                    elif chevron == 1:
                        col = cha[6] if ry_rel < 0 else ert[4]  # sunlit raised tread ridge
                    else:
                        col = soil[2] if ry_rel < 0 else ert[2]
                elif d_min <= 3.6 * end_fade:
                    # Raised pushed-up sand ridge flanking each tire track (top-left lit)
                    is_upper_lip = (d1 < d2 and y < cy1) or (d2 <= d1 and y < cy2)
                    col = yel[3] if is_upper_lip else ert[3]
                    if (x + y) % 3 == 0:
                        col = cha[6] if is_upper_lip else soil[2]
                else:
                    # Feathered dry earth fringe
                    if (x * 3 + y * 5) % 3 == 0:
                        continue
                    col = ert[4] if (x + y) % 2 == 0 else ert[2]
                c.px(x, y, col)
            elif cy1 + 3.5 < y < cy2 - 3.5 and 10 <= x <= 53:
                # Sparse sun-cracked dry earth & pebbles between parallel wheel ruts
                if (x * 7 + y * 11) % 13 == 0:
                    c.px(x, y, ert[3])
                elif (x * 5 + y * 3) % 19 == 0:
                    c.px(x, y, soil[2])

    # Dry polygonal mud-cracks crossing the median strip & scattered small grit pebbles
    crack_pts = [
        (16, 15, 21, 17),
        (28, 16, 34, 14),
        (41, 15, 47, 17),
    ]
    for x0, y0, x1, y1 in crack_pts:
        c.line(x0, y0, x1, y1, soil[1])
        c.px((x0 + x1) // 2, (y0 + y1) // 2 + 1, yel[3])

    for px_s, py_s in ((13, 5), (24, 27), (37, 5), (49, 26), (31, 16), (20, 14)):
        c.px(px_s, py_s, yel[4])
        c.px(px_s + 1, py_s, soil[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-veh-rig", 4, 3, "Class A", make_veh_rig),
    ("wl-w03-veh-bug", 4, 2, "Class B", make_veh_bug),
    ("wl-w03-veh-bik", 3, 2, "Class B", make_veh_bik),
    ("wl-w03-veh-flb", 4, 3, "Class A", make_veh_flb),
    ("wl-w03-veh-tnk", 4, 3, "Class A", make_veh_tnk),
    ("wl-w03-veh-bus", 4, 3, "Class A", make_veh_bus),
    ("wl-w03-veh-whl", 3, 2, "Class C", make_veh_whl),
    ("wl-w03-veh-can", 2, 2, "Class C", make_veh_can),
    ("wl-w03-veh-tur", 2, 2, "Class C", make_veh_tur),
    ("wl-w03-veh-rut", 4, 2, "Class D (decal)", make_veh_rut),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b02 Vehicles & War-Rigs (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(62, 72, 87, 255),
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

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
