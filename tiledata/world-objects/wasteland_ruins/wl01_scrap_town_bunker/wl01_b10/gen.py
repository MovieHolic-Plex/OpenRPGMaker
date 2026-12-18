#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b10.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b10
Title: 붕괴된 고속도로·주유소 잔해 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional sunlight)
"""
from __future__ import annotations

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

from objectgen_v2.palette import load_palette  # noqa: E402

import json  # noqa: E402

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[k])), int(round(xs[k + 1])), y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w01-hwy-pmp — 32x48px (2x3, Class A)
# 녹슨 구형 주유기 — Weathered retro gas pump with cracked dial and dangling nozzle hose.
# ---------------------------------------------------------------------------
def make_hwy_pmp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]

    # Ground contact shadow shifted bottom-right
    c.ellipse(16.5, 44.5, 12.5, 2.5, ink[0])
    c.rect(5, 44, 27, 45, ink[0])

    # Concrete island curb base (3/4 top ledge y=39..41 + front curb face y=42..44)
    c.rect(5, 39, 25, 44, con[0])
    c.rect(6, 39, 24, 41, con[3])
    c.hline(6, 23, 39, con[4])
    c.hline(6, 24, 41, con[5])  # curb front lip
    c.rect(6, 42, 24, 43, con[2])
    c.hline(17, 24, 43, con[1])  # crack & grime on right curb
    c.px(19, 42, con[0])
    c.px(20, 43, con[0])

    # Vintage round gas globe mount on top of pump (x=11..19, y=2..8)
    c.ellipse(15.0, 5.2, 4.4, 3.8, stl[0])
    c.ellipse(15.0, 5.2, 3.5, 2.9, crm[3])
    c.ellipse(14.5, 4.8, 2.5, 2.0, crm[5])
    # Cracked red emblem star/chevron inside faded globe + missing shard on right
    c.hline(13, 16, 5, red[3])
    c.px(15, 4, red[2])
    c.px(17, 4, kur[1])  # cracked hole in globe
    c.px(16, 5, kur[1])
    c.rect(13, 8, 17, 9, stl[2])  # steel collar neck

    # Main Pump Cabinet (x=7..23, y=9..40) — Class A distinct 6px 3/4 top plane!
    c.rect(7, 9, 23, 40, mpl[0])
    # 3/4 Top Plane (y=9..14)
    c.rect(8, 10, 22, 14, red[3])
    c.hline(8, 22, 9, stl[0])
    c.hline(8, 21, 10, red[4])  # top-left sun highlight
    c.vline(8, 10, 14, red[4])
    # Rust patches on top plane
    c.rect(17, 11, 21, 13, cha[4])
    c.px(19, 12, cha[3])
    # Crisp 1px front lip + 1px under-lip crease
    c.hline(8, 22, 14, red[5])
    c.hline(8, 22, 15, mpl[0])

    # Front Vertical Face of Pump (y=16..39, x=8..22)
    c.rect(8, 16, 22, 39, red[2])
    c.vline(8, 16, 39, red[3])  # lit left bevel
    c.vline(22, 16, 39, mpl[1])  # shaded right bevel

    # Chrome bezel & recessed cracked analog meter/dial window (x=9..21, y=17..25)
    c.rect(9, 17, 21, 25, stl[1])
    c.frame(9, 17, 21, 25, stl[4])
    c.hline(9, 20, 17, stl[5])
    c.rect(10, 18, 20, 24, crm[4])
    # Price/gallon roller drums + cracked glass diagonal fracture
    c.rect(11, 19, 19, 20, kur[1])
    for rx in (12, 14, 16, 18):
        c.px(rx, 19, wht[5])
    c.hline(11, 19, 22, crm[2])
    c.px(15, 22, red[3])  # red pointer needle
    c.px(14, 21, red[3])
    # Shattered glass crack line across dial face
    c.line(18, 18, 13, 24, gls[1])
    c.px(19, 19, gls[5])

    # Faded cream/white vintage brand stripe & heavy rust corrosion on lower cabinet (y=26..39)
    c.rect(8, 27, 22, 29, crm[3])
    c.hline(8, 19, 27, crm[5])
    c.rect(16, 28, 21, 29, cha[3])  # rust eating through white stripe
    # Lower access door panel (x=10..20, y=31..38)
    c.frame(10, 31, 20, 38, mpl[1])
    c.vline(10, 31, 38, red[3])
    # Rust streaks & peeling paint patches
    c.rect(15, 33, 20, 38, cha[3])
    c.rect(17, 35, 21, 39, cha[2])
    c.px(12, 34, cha[4])
    c.px(13, 35, cha[3])
    # Ventilation louvers near bottom
    for ly in (34, 36):
        c.hline(11, 15, ly, mpl[0])

    # Side nozzle holster bracket on right wall (x=23..25, y=20..25)
    c.rect(23, 20, 25, 25, stl[1])
    c.px(24, 21, stl[4])
    c.px(24, 23, cha[4])

    # Dangling cracked rubber fuel hose looping down to ground + fallen steel nozzle!
    hose_pts = [
        (24, 24), (26, 26), (27, 30), (27, 35), (26, 40), (25, 43), (22, 44), (19, 43)
    ]
    for i in range(len(hose_pts) - 1):
        x0, y0 = hose_pts[i]
        x1, y1 = hose_pts[i + 1]
        c.line(x0, y0, x1, y1, kur[0])
        c.line(x0 - 1, y0, x1 - 1, y1, kur[2])
    # Fallen metal gas nozzle lying on the island/ground (x=15..19, y=41..44)
    c.rect(16, 42, 19, 44, stl[1])
    c.hline(16, 18, 42, stl[5])
    c.hline(13, 15, 43, stl[4])  # aluminum spout tip
    c.px(13, 44, ink[0])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-hwy-sgn — 64x48px (4x3, Class A)
# 쓰러진 고속도로 표지판 — Bent green steel highway exit sign half-buried in sand.
# ---------------------------------------------------------------------------
def make_hwy_sgn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    fol = R["foliage"]
    cha = R["cha"]
    ear = R["earth"]
    sol = R["soil"]
    yel = R["yellow"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    blu = R["blue"]

    # Ground contact shadow across desert sand & truss wreckage
    c.ellipse(32.0, 42.5, 29.0, 4.2, ink[0])
    c.rect(4, 39, 59, 44, sol[0])

    # Snapped overhead steel gantry truss frame behind/supporting the fallen signboard (x=3..60, y=5..24)
    # Left snapped I-beam & lattice truss jutting out (x=3..12, y=13..34)
    c.rect(3, 16, 11, 21, stl[0])
    c.rect(4, 17, 10, 19, stl[4])  # 3/4 top flange of fallen steel girder
    c.hline(4, 10, 17, stl[5])
    c.hline(4, 10, 20, stl[2])  # front web of girder
    # Jagged snapped steel end on left
    c.px(3, 18, cha[4])
    c.px(2, 19, stl[3])
    # Right snapped truss lattice arm (x=52..61, y=18..36)
    c.rect(52, 20, 60, 25, stl[0])
    c.rect(53, 21, 59, 23, stl[3])
    c.hline(53, 58, 21, stl[5])
    c.line(53, 25, 60, 32, stl[2])
    c.line(59, 25, 53, 32, stl[1])
    c.vline(60, 22, 33, stl[0])
    c.vline(59, 23, 33, cha[3])

    # Main Green Highway Exit Signboard (x=10..54, y=6..38)
    # 3/4 Top Steel Gantry Backing / Frame Box Depth (6px deep top plane: y=6..11, x=10..53)
    c.rect(10, 6, 53, 37, stl[0])
    c.rect(11, 7, 52, 11, stl[3])
    c.hline(11, 52, 7, stl[5])  # bright top-back edge catchlight
    # Bolted steel ribs & rust spots across the 3/4 top backing channel
    for bx in range(14, 51, 6):
        c.vline(bx, 7, 11, stl[4])
        c.vline(bx + 1, 7, 11, stl[1])
    c.rect(27, 8, 33, 10, cha[4])  # rust patch on top girder
    # Dead broken overhead floodlight fixture mounted on top-left of signboard (x=17..23, y=3..7)
    c.rect(17, 3, 23, 6, stl[1])
    c.hline(18, 22, 3, stl[5])
    c.rect(18, 5, 22, 6, kur[2])
    # Crisp 1px front sign bezel lip (y=11) + 1px crease shadow (y=12)
    c.hline(11, 52, 11, wht[4])
    c.hline(11, 52, 12, fol[0])

    # Front Reflective Green Highway Sign Face (x=11..52, y=13..36)
    # With a bent/buckled top-right corner where the sign crumpled on impact!
    c.rect(11, 13, 52, 36, mid[2])
    c.rect(12, 14, 51, 35, fol[2])
    # Sun-faded top-left green sheen vs weathered darker right/bottom
    c.rect(13, 14, 34, 24, mid[3])
    # Buckled / bent top-right corner cutout + folded metal ear (x=46..52, y=6..17)
    c.rect(48, 6, 53, 14, None)
    c.poly([(46, 12), (52, 16), (52, 20), (45, 16)], stl[3])
    c.line(46, 12, 52, 16, stl[5])
    c.line(45, 16, 52, 20, stl[0])

    # Crisp White Reflective Highway Border Inset (x=13..50, y=14..34, interrupted by rust/sand)
    c.hline(13, 45, 14, wht[5])
    c.vline(13, 14, 33, wht[5])
    c.vline(50, 19, 32, crm[3])

    # Interstate Route Shield Icon on Upper-Left (x=16..22, y=16..22): red top + blue bottom + white numerals
    c.rect(16, 16, 22, 22, wht[5])
    c.rect(17, 17, 21, 18, red[3])
    c.rect(17, 19, 21, 21, blu[2])
    c.px(18, 20, wht[6])
    c.px(20, 20, wht[6])

    # Pixel Highway Destination Block Letters ("EXIT 9" / route bars, crisp & readable)
    # Row 1 blocks (x=25..43, y=17..20)
    for lx0, lx1 in ((25, 28), (30, 33), (35, 36), (38, 42)):
        c.rect(lx0, 17, lx1, 20, wht[5])
    c.px(27, 18, mid[3])
    c.px(27, 19, mid[3])
    c.px(31, 17, mid[3])
    c.px(31, 20, mid[3])
    c.px(39, 19, mid[3])
    c.px(41, 19, mid[3])
    # Row 2 smaller destination bar + bold diagonal Exit Arrow on right (y=23..29)
    c.hline(17, 29, 25, crm[4])
    c.hline(17, 26, 26, crm[3])
    c.hline(17, 32, 29, crm[4])
    # Down-right Highway Exit Arrow (x=37..46, y=22..30)
    c.line(37, 23, 44, 28, wht[5])
    c.line(38, 23, 45, 28, wht[5])
    c.hline(41, 46, 29, wht[5])
    c.vline(46, 24, 29, wht[5])
    c.px(45, 27, wht[6])

    # Bullet holes, diagonal crease & orange rust streaks across green signboard
    c.line(31, 13, 35, 33, mid[0])
    c.line(32, 13, 36, 33, cha[3])
    for bhx, bhy in ((23, 23), (24, 27), (43, 21)):
        c.px(bhx, bhy, kur[0])
        c.px(bhx + 1, bhy, stl[4])
        c.vline(bhx, bhy + 1, bhy + 3, cha[3])

    # Drifted Wasteland Sand Mound & Rubble burying lower third of the fallen sign (y=31..45)
    for x in range(5, 59):
        wave = int(2.8 * math.sin(x * 0.16) + 1.8 * math.cos(x * 0.31))
        y_top = 34 + wave
        if x < 11 or x > 52:
            y_top += 3
        y_bot = 43 - (1 if (x < 9 or x > 54) else 0)
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = yel[4] if x < 38 else yel[3]
            elif y <= y_top + 2:
                col = ear[4] if (x + y) % 3 != 0 else yel[3]
            elif y <= y_bot - 2:
                col = ear[2] if (x * 3 + y) % 4 != 0 else ear[1]
            else:
                col = sol[1]
            c.px(x, y, col)
        c.px(x, y_bot + 1, sol[0])

    # Small concrete chunks & dry wasteland grass tufts sprouting from the sand drift
    c.rect(16, 39, 19, 41, R["concrete"][2])
    c.hline(16, 18, 39, R["concrete"][4])
    for wx, wy in ((9, 38), (28, 35), (47, 36)):
        c.px(wx, wy, mid[2])
        c.px(wx - 1, wy - 1, mid[4])
        c.px(wx + 1, wy - 1, mid[3])
        c.px(wx, wy - 2, mid[5])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-hwy-car — 64x48px (4x3, Class A)
# 불탄 승용차 폐차 잔해 — Rusted gutted sedan wreck with flat tires and open hood.
# ---------------------------------------------------------------------------
def make_hwy_car() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    ear = R["earth"]
    yel = R["yellow"]

    # Heavy scorched ground shadow & soot halo beneath gutted sedan
    c.ellipse(32.0, 39.5, 29.0, 5.5, ink[0])
    c.ellipse(32.0, 39.0, 26.0, 4.0, kur[0])

    # Back-side tires barely peeking at top-left/top-right wheel lines (3/4 depth anchor)
    c.rect(11, 21, 18, 24, kur[0])
    c.rect(44, 21, 51, 24, kur[0])

    # --- Gutted Sedan Main Body Shell (facing left, x=4..59, y=13..40) ---
    # 1) Rear Trunk Deck 3/4 Top Plane (x=47..58, y=21..27)
    c.rect(47, 21, 58, 28, ibu[0])
    c.rect(48, 22, 57, 27, ibu[4])
    c.hline(48, 56, 22, ibu[5])
    # Rust patches on trunk deck
    c.rect(51, 23, 56, 26, cha[3])
    c.px(53, 24, cha[4])
    c.hline(48, 57, 27, ibu[6])  # trunk front lip

    # 2) Cabin Roof 3/4 Top Plane (x=23..46, y=13..22 — 9px deep crisp roof plane!)
    c.rect(23, 13, 46, 22, ibu[0])
    c.rect(24, 14, 45, 21, ibu[4])
    c.hline(24, 44, 14, ibu[6])  # sun-bleached top roof edge
    c.vline(24, 14, 21, ibu[5])
    # Scorched burn scar & rusted roof patches
    c.ellipse(35.0, 17.5, 6.5, 2.8, cha[3])
    c.ellipse(36.0, 17.5, 4.0, 1.8, kur[2])
    c.hline(24, 45, 21, ibu[6])  # crisp front roof drip-rail highlight
    c.hline(23, 46, 22, kur[0])

    # 3) Shattered Windshield (left slope x=18..24, y=15..27) & Gutted Side Windows (y=22..28)
    # Dark burned cabin interior visible through blown-out glass
    c.poly([(18, 24), (23, 14), (25, 22), (22, 28)], kur[0])
    c.line(18, 24, 23, 14, ibu[5])  # far A-pillar
    c.line(22, 28, 25, 21, ibu[6])  # near A-pillar
    # Jagged glass shards clinging to windshield frame
    c.px(20, 21, R["glass"][4])
    c.px(21, 18, R["glass"][5])
    c.px(22, 25, R["glass"][4])

    # Front & rear side window openings (x=24..46, y=23..28)
    c.rect(25, 23, 34, 28, kur[0])  # front door window cavity
    c.rect(36, 23, 45, 28, kur[0])  # rear door window cavity
    # B-pillar & C-pillar
    c.rect(34, 22, 36, 28, ibu[3])
    c.vline(35, 22, 28, ibu[5])
    c.line(45, 22, 48, 28, ibu[4])
    # Charred seat headrests peeking inside cabin + broken glass teeth
    c.rect(29, 25, 31, 28, cha[1])
    c.rect(40, 25, 42, 28, cha[1])
    c.px(26, 23, R["glass"][5])
    c.px(38, 23, R["glass"][4])

    # 4) Open Gutted Engine Bay (x=5..21, y=22..30) + Propped-Open Crumpled Hood Above It!
    # Engine bay cavity
    c.rect(5, 23, 20, 30, kur[0])
    c.hline(6, 19, 23, ibu[2])  # far fender inner lip
    # Rusted V6 engine block, intake manifold, corroded radiator & battery inside bay
    c.rect(7, 24, 9, 29, stl[2])  # radiator core
    c.vline(8, 24, 28, cha[3])
    c.rect(11, 24, 17, 28, cha[2])  # rusted engine block
    c.hline(12, 16, 25, stl[4])  # valve cover highlight
    c.px(13, 27, cha[4])
    c.px(16, 27, kur[3])
    c.rect(17, 24, 19, 26, kur[2])  # dead battery

    # Propped-Open Crumpled Front Hood angled up from cowl (x=7..22, y=10..23)
    c.poly([(7, 13), (20, 18), (21, 23), (9, 19)], ibu[0])
    c.poly([(8, 14), (19, 18), (20, 22), (9, 18)], ibu[3])
    c.line(8, 13, 19, 18, ibu[6])  # lit upper edge of open hood
    c.line(10, 15, 17, 20, cha[3])  # rusted hood crease
    # Thin steel prop rod holding open hood up (x=10, y=18..26)
    c.line(10, 18, 10, 26, stl[4])

    # 5) Front-Facing Side Body Panels (Fenders, Doors, Quarter Panel: x=5..59, y=28..38)
    c.rect(5, 28, 58, 37, ibu[0])
    c.rect(6, 29, 57, 36, ibu[3])
    c.hline(6, 57, 28, ibu[5])  # crisp beltline highlight along doors & fenders!
    # Soot & heavy orange-brown rust corrosion across lower doors & rocker panel
    c.rect(20, 32, 45, 36, cha[2])
    c.rect(24, 33, 39, 36, cha[3])
    c.rect(28, 34, 34, 36, kur[1])  # scorched black burn mark under front door
    c.rect(48, 31, 55, 35, cha[3])
    # Door seam lines & rusted door handles
    for dx in (23, 35, 46):
        c.vline(dx, 29, 36, kur[0])
    c.hline(31, 33, 30, stl[4])
    c.hline(42, 44, 30, stl[4])

    # Gutted Front Grille / Hollow Headlight Sockets & Hanging Bumper (left nose x=3..8, y=28..38)
    c.rect(4, 29, 7, 35, kur[1])
    c.px(5, 30, kur[0])  # hollow smashed headlight socket
    c.px(5, 33, kur[0])
    c.rect(3, 35, 8, 38, stl[1])  # bent sagging chrome front bumper
    c.hline(3, 7, 35, stl[5])
    # Rear taillight housing (cracked red lens) & rear bumper (right tail x=56..60, y=29..37)
    c.rect(57, 29, 58, 32, aka[3])
    c.px(58, 30, aka[5])
    c.rect(56, 35, 60, 37, stl[2])
    c.hline(57, 59, 35, stl[5])

    # 6) Wheel Wells & Flat Deflated Rubber Tires on Rusty Steel Rims!
    for wx in (14, 48):
        # Dark wheel arch cutout
        c.ellipse(wx, 36.0, 5.8, 4.8, kur[0])
        # Flat tire: bulged wide & squashed flat at bottom (y=39..41), rim sunk low!
        c.ellipse(wx, 37.0, 4.8, 3.8, kur[1])
        c.rect(wx - 5, 39, wx + 5, 41, kur[1])  # deflated rubber sidewall bulge on ground
        c.hline(wx - 5, wx + 5, 41, kur[0])
        c.hline(wx - 4, wx + 3, 34, kur[3])  # upper tire tread highlight
        # Rusty steel wheel rim & lug hub
        c.ellipse(wx, 37.2, 2.6, 2.2, cha[2])
        c.ellipse(wx, 37.2, 1.6, 1.4, stl[3])
        c.px(wx, 37, kur[0])

    # Drifted sand/ash around flattened tires
    c.hline(9, 19, 41, ear[2])
    c.hline(43, 53, 41, ear[2])
    c.px(12, 41, yel[3])
    c.px(50, 41, yel[3])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-hwy-bar — 64x32px (4x2, Class B)
# 부서진 콘크리트 중앙분리대 — Cracked jersey barrier with exposed rebar and hazard stripes.
# ---------------------------------------------------------------------------
def make_hwy_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cha = R["cha"]

    # Ground contact shadow beneath concrete barrier & rubble chunks
    c.ellipse(32.0, 27.5, 29.5, 2.8, ink[0])
    c.rect(4, 26, 59, 28, ink[0])

    # --- Jersey Barrier Main Concrete Body (x=4..59, y=6..26) ---
    # Outline silhouette
    c.rect(5, 6, 58, 12, con[0])
    c.poly([(5, 12), (58, 12), (60, 21), (3, 21)], con[0])
    c.rect(3, 21, 60, 26, con[0])

    # 1) 3/4 Flat Top Ridge Plane of Jersey Barrier (5px deep: y=6..10, x=6..57)
    c.rect(6, 7, 57, 10, con[4])
    c.hline(6, 57, 6, con[1])
    c.hline(6, 56, 7, con[5])  # top-back sun highlight
    c.vline(6, 7, 10, con[5])
    # Pitted concrete weathering along top plane
    for px_t in (12, 19, 27, 48, 53):
        c.px(px_t, 8, con[3])
        c.px(px_t + 1, 9, con[2])
    # Crisp 1px front lip highlight + 1px crease
    c.hline(6, 57, 11, con[6])

    # 2) Upper Vertical/Sloped Front Wall (y=12..20)
    c.rect(6, 12, 57, 16, con[3])
    c.poly([(6, 16), (57, 16), (59, 20), (4, 20)], con[2])
    c.vline(5, 12, 20, con[4])  # lit left bevel
    c.vline(58, 12, 20, con[1])  # shaded right bevel

    # 3) Painted Diagonal Yellow-and-Black Hazard Stripes across Left & Right Sections (y=13..19)
    for x in range(8, 56):
        # Skip the shattered blowout notch at x=33..45
        if 32 <= x <= 45:
            continue
        for y in range(13, 19):
            band = ((x + y) // 4) % 2
            if band == 0:
                col = cha[6] if y < 16 else cha[5]
                if (x * 7 + y) % 11 == 0:
                    col = con[3]  # chipped paint flake revealing raw concrete
            else:
                col = kur[2] if y < 16 else kur[1]
                if (x * 5 + y) % 13 == 0:
                    col = con[2]
            c.px(x, y, col)

    # 4) Stepped Wide Jersey Base Skirt (y=21..25, x=4..59) + Forklift Drainage Scuppers
    c.hline(4, 59, 20, con[4])  # skirt step ledge highlight
    c.rect(4, 21, 59, 25, con[2])
    c.hline(4, 59, 25, pav[1])
    # Two dark drainage/forklift slots at bottom
    c.rect(15, 23, 22, 26, ink[0])
    c.hline(15, 22, 22, con[1])
    c.rect(46, 23, 53, 26, ink[0])
    c.hline(46, 53, 22, con[1])

    # 5) Blown-Out Impact Crater Notch (x=33..45, y=6..18) with Twisted Rusted Rebar!
    for y in range(6, 18):
        half = max(1, 7 - (y - 6) // 2)
        cx = 39 + (1 if y % 3 == 0 else 0)
        c.hline(cx - half, cx + half, y, None)
    # Jagged broken concrete fracture inner rim around crater
    fracture_pts = [
        (32, 7), (32, 10), (33, 13), (35, 16), (37, 18),
        (41, 18), (43, 16), (45, 13), (46, 9), (46, 7)
    ]
    for fx, fy in fracture_pts:
        c.px(fx, fy, pav[1])
        c.px(fx, fy + 1, con[0])
    c.px(33, 8, con[5])
    c.px(34, 11, con[4])
    # Exposed horizontal & bent rusted steel rebar rods spanning the blown-out gap!
    c.line(32, 9, 46, 10, cha[3])
    c.hline(34, 42, 9, cha[4])  # rusty upper rebar
    c.line(33, 13, 45, 12, stl[2])
    c.hline(35, 43, 13, cha[3])  # lower rebar
    c.line(38, 7, 37, 17, cha[2])  # vertical stirrup bar bent outward
    c.px(38, 7, stl[4])
    # Branching hairline cracks radiating from crater across concrete face
    c.line(32, 15, 27, 21, con[0])
    c.line(44, 16, 49, 21, con[0])

    # Fallen shattered concrete chunks resting on road in front of crater (y=25..29)
    c.rect(33, 26, 37, 28, con[1])
    c.hline(33, 36, 26, con[4])
    c.px(35, 27, cha[5])  # yellow paint chip on fallen chunk
    c.rect(40, 27, 43, 29, con[1])
    c.hline(40, 42, 27, con[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-hwy-phn — 32x48px (2x3, Class A)
# 파손된 공중전화 부스 — Shattered aluminum payphone booth with dangling handset cord.
# ---------------------------------------------------------------------------
def make_hwy_phn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    blu = R["blue"]
    gls = R["glass"]
    cha = R["cha"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 44.5, 12.0, 2.5, ink[0])
    c.rect(5, 43, 26, 45, ink[0])

    # Aluminum & Concrete Booth Floor Pad (x=5..26, y=40..44)
    c.rect(5, 40, 26, 44, stl[0])
    c.rect(6, 40, 25, 42, con[2])
    c.hline(6, 25, 43, stl[2])

    # --- Class A Booth Roof Canopy (6px deep 3/4 Top Plane: x=5..26, y=3..9) ---
    c.rect(5, 3, 26, 13, stl[0])
    c.rect(6, 4, 25, 8, stl[4])
    c.hline(6, 24, 4, stl[6])  # bright top-left aluminum highlight
    c.vline(6, 4, 8, stl[5])
    # Rust & grime stain on booth roof
    c.rect(18, 5, 23, 7, cha[4])
    c.px(20, 6, cha[3])
    # Crisp 1px front roof overhang lip + 1px shadow
    c.hline(5, 26, 9, stl[6])
    c.hline(6, 25, 10, stl[1])

    # Faded Blue "PHONE" Header Fascia Sign Band (x=6..25, y=10..13)
    c.rect(6, 10, 25, 13, blu[2])
    c.hline(6, 14, 10, blu[3])
    # Cracked/missing fascia piece on right + tiny white pixel lettering
    for lx in (9, 11, 13, 15, 17):
        c.vline(lx, 11, 12, cwh[5])
    c.rect(20, 11, 23, 12, kur[1])  # broken sign socket exposing dark wiring

    # Interior Back Wall of Booth (visible through smashed front/side glass: x=7..24, y=14..40)
    c.rect(7, 14, 24, 40, stl[1])
    # Back aluminum wainscot & upper perforated acoustic panel
    c.rect(8, 15, 23, 28, stl[2])
    c.rect(8, 29, 23, 39, kur[2])
    for py in range(16, 27, 3):
        for px_h in range(9, 23, 3):
            c.px(px_h, py, stl[1])

    # Wall-Mounted Stainless Payphone Box Inside Booth (x=12..19, y=17..29)
    c.rect(12, 17, 19, 29, kur[0])
    c.rect(13, 18, 18, 28, stl[3])
    c.hline(13, 17, 18, stl[5])  # top bezel of payphone unit
    c.px(17, 19, R["red"][3])  # coin slot accent
    # Chrome keypad matrix (3x3 dots) & coin return chute
    for ky in (21, 23):
        for kx in (15, 17):
            c.px(kx, ky, wht[5])
    c.rect(15, 26, 17, 27, kur[1])  # pried-open coin return box
    # Steel shelf ledge beneath payphone with torn yellow phonebook remnant (y=29..31)
    c.hline(9, 22, 29, stl[4])
    c.rect(17, 28, 21, 29, R["yellow"][3])

    # Dangling Armored Steel Cord & Swinging Handset Receiver! (y=25..38)
    c.vline(12, 25, 31, stl[2])
    c.vline(13, 31, 36, stl[4])
    c.px(12, 33, stl[1])
    # Hanging handset dangling crookedly near bottom (x=11..14, y=36..39)
    c.rect(11, 36, 13, 39, blu[1])
    c.px(11, 36, blu[3])
    c.px(13, 39, blu[3])

    # Four Vertical Brushed-Aluminum Booth Frame Posts & Mullions (x=5..7 and x=24..26)
    for fx in (5, 24):
        c.rect(fx, 13, fx + 2, 41, stl[0])
        c.vline(fx + 1, 14, 40, stl[5] if fx == 5 else stl[3])
    # Horizontal mid-rail bar across front door frame (y=29..30) — bent slightly!
    c.hline(7, 11, 30, stl[4])
    c.hline(20, 24, 31, stl[3])

    # Jagged Shattered Glass Shards clinging to top, left, and lower window frames!
    # Upper-left shard triangle
    c.poly([(7, 14), (13, 14), (9, 20), (7, 22)], gls[3])
    c.line(8, 15, 11, 15, gls[6])
    c.line(7, 22, 13, 14, gls[5])
    # Upper-right jagged shard
    c.poly([(20, 14), (24, 14), (24, 21), (22, 18)], gls[2])
    c.line(20, 14, 24, 21, gls[5])
    # Lower kick-panel broken glass & dented metal plate
    c.poly([(7, 35), (10, 38), (11, 40), (7, 40)], gls[3])
    c.px(8, 39, gls[6])
    # Scattered glinting glass fragments on booth floor & pavement outside
    for gx, gy in ((10, 41), (15, 41), (19, 42), (22, 45), (9, 45)):
        c.px(gx, gy, gls[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-hwy-bus — 64x48px (4x3, Class A)
# 녹슨 버스 정류장 쉼터 — Battered metal bus shelter with missing glass panes and bent bench.
# ---------------------------------------------------------------------------
def make_hwy_bus() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    pav = R["pavement"]
    cha = R["cha"]
    gls = R["glass"]
    red = R["red"]
    crm = R["cream"]
    mid = R["midori"]

    # Ground contact shadow & cracked concrete sidewalk pad (x=4..59, y=36..45)
    c.ellipse(32.0, 43.5, 29.5, 3.2, ink[0])
    c.rect(5, 36, 56, 44, pav[0])
    c.rect(6, 36, 55, 41, con[2])  # 3/4 concrete platform floor
    c.hline(6, 54, 36, con[3])
    c.hline(6, 55, 42, con[4])  # front sidewalk curb lip
    c.rect(6, 43, 55, 43, pav[1])
    # Crack & weeds in concrete platform
    c.line(22, 37, 26, 42, pav[0])
    c.px(48, 42, mid[3])
    c.px(49, 41, mid[4])

    # --- Back Wall Glass/Frame Bays of Bus Shelter (x=8..52, y=14..37) ---
    # 3 back bays: Bay 1 (x=9..22, cracked glass), Bay 2 (x=24..37, completely smashed open!), Bay 3 (x=39..51, faded transit map board)
    for post_x in (8, 23, 38, 51):
        c.rect(post_x, 13, post_x + 1, 37, ibu[1])
        c.vline(post_x, 14, 36, stl[3])
    c.hline(8, 52, 35, ibu[1])  # lower back sill rail

    # Bay 1 (left): Dirty cracked tempered glass pane still partially intact
    c.rect(10, 15, 22, 34, gls[2])
    c.line(11, 16, 18, 23, gls[5])  # diagonal reflection glint
    c.line(19, 15, 14, 28, gls[0])  # fracture line
    c.rect(17, 24, 22, 34, None)  # lower-right chunk of Bay 1 smashed out!
    c.line(17, 24, 22, 23, gls[5])
    c.line(17, 24, 16, 34, gls[5])

    # Bay 2 (center): Missing glass pane with only jagged corner teeth clinging to frame
    c.poly([(25, 15), (29, 15), (25, 20)], gls[4])
    c.poly([(35, 34), (37, 30), (37, 34)], gls[3])

    # Bay 3 (right): Rusted metal transit route/ad box with torn peeling map poster
    c.rect(40, 15, 50, 34, ibu[2])
    c.frame(40, 15, 50, 34, cha[2])
    c.rect(42, 17, 48, 28, crm[3])  # faded paper route poster
    c.hline(43, 47, 19, red[3])
    c.line(43, 22, 47, 26, R["blue"][3])
    c.poly([(45, 24), (48, 28), (42, 28)], ibu[2])  # torn bottom corner of poster

    # --- Bent & Rusted Metal Waiting Bench Inside Shelter (x=14..45, y=28..39) ---
    # Bench legs (left upright, right bent/collapsed lower so right end sags!)
    c.rect(16, 33, 17, 39, kur[1])
    c.rect(29, 33, 30, 39, kur[1])
    c.line(42, 35, 44, 39, kur[1])
    # Slatted rusted metal backrest (y=27..30) & 3/4 seat plane (y=31..34, sagging on right to y=33..36)
    for bx in range(14, 45):
        sag = 0 if bx < 31 else (bx - 30) // 4
        c.px(bx, 27 + sag, ibu[0])
        c.px(bx, 28 + sag, cha[4] if bx % 5 < 2 else stl[3])
        c.px(bx, 29 + sag, ibu[2])
        # Seat 3/4 top plane (3px deep) + 1px front lip
        c.px(bx, 31 + sag, stl[4] if bx % 6 != 0 else cha[3])
        c.px(bx, 32 + sag, stl[3])
        c.px(bx, 33 + sag, stl[5] if bx < 34 else cha[4])
        c.px(bx, 34 + sag, kur[0])

    # --- Front Corner Support Pillars (foreground 3/4 depth: x=6..8 & x=52..54, y=13..42) ---
    for fpx in (6, 52):
        c.rect(fpx, 13, fpx + 2, 42, ibu[0])
        c.vline(fpx + 1, 13, 41, stl[4] if fpx == 6 else cha[3])
        c.rect(fpx - 1, 41, fpx + 3, 42, ibu[2])  # bolted base flange

    # --- Class A Corrugated Rusted Canopy Roof (9px deep 3/4 Top Plane: x=4..56, y=3..13) ---
    c.rect(4, 3, 56, 13, ibu[0])
    c.rect(5, 4, 55, 11, stl[3])
    c.hline(5, 54, 4, stl[5])  # top-back highlight
    # Corrugated ribs running front-to-back + weathered orange-brown rust patches
    for rx in range(7, 54, 4):
        c.vline(rx, 4, 11, stl[4])
        c.vline(rx + 1, 4, 11, ibu[2])
    c.rect(16, 6, 25, 10, cha[3])
    c.rect(18, 7, 22, 9, cha[4])
    c.rect(39, 5, 49, 10, cha[2])
    c.rect(42, 6, 47, 9, cha[4])
    # Dented front fascia lip (y=12..13) with missing/rusted drip section
    c.hline(5, 55, 12, stl[5])
    c.hline(38, 49, 12, cha[5])
    c.hline(5, 55, 13, cha[1])

    # Crooked Rusted Bus-Stop Pole & Round Sign Disc on Right Side (x=56..61, y=7..43)
    c.line(58, 15, 57, 43, ibu[0])
    c.line(59, 15, 58, 43, stl[3])
    # Circular red-and-white bus stop sign disc tilted at top (cx=58.5, cy=11.0)
    c.ellipse(58.5, 11.0, 3.2, 3.5, ibu[0])
    c.ellipse(58.5, 11.0, 2.3, 2.6, red[3])
    c.hline(57, 60, 11, crm[5])  # white center bus bar

    # Scattered broken glass shards on shelter platform
    for gx, gy in ((19, 39), (25, 40), (31, 38), (35, 41)):
        c.px(gx, gy, gls[5])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-hwy-vnd — 32x48px (2x3, Class A)
# 부서진 도로변 자판기 — Rusted tilted soda vending machine with smashed front panel.
# ---------------------------------------------------------------------------
def make_hwy_vnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    blu = R["blue"]
    cha = R["cha"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(16.5, 44.2, 12.0, 2.6, ink[0])
    c.rect(5, 43, 27, 45, ink[0])

    # --- Main Boxy Soda Vending Machine Body (x=5..26, y=4..43) ---
    # Rubber leveling feet at bottom ( slightly uneven/tilted feel: left foot exposed )
    c.rect(6, 42, 9, 44, kur[1])
    c.rect(22, 43, 25, 44, kur[1])

    c.rect(5, 4, 26, 42, mpl[0])

    # 1) Class A 3/4 Top Roof Plane (6px deep: y=4..10, x=6..25)
    c.rect(6, 5, 25, 10, red[2])
    c.hline(6, 24, 5, red[4])  # top-left catchlight
    c.vline(6, 5, 10, red[4])
    # Sun-bleached dust & rust patches on top roof
    c.rect(14, 6, 23, 9, cha[3])
    c.rect(17, 7, 21, 8, cha[4])
    c.hline(6, 25, 10, red[5])  # crisp 1px front top lip
    c.hline(6, 25, 11, mpl[0])  # 1px eaves crease

    # 2) Front Vertical Face: Left Marquee/Display Panel (x=6..19, y=12..34) + Right Control Column (x=20..25, y=12..34)
    c.rect(6, 12, 25, 41, red[2])
    c.vline(6, 12, 41, red[3])
    c.vline(25, 12, 41, mpl[1])

    # Branded Red/Blue/White Soda Graphic Panel Frame (x=7..19, y=13..33)
    c.rect(7, 13, 19, 33, blu[2])
    c.hline(8, 18, 14, blu[4])
    c.hline(8, 18, 15, red[3])
    # Classic diagonal white soda ribbon wave across surviving upper/lower plastic
    c.line(8, 18, 18, 15, wht[5])
    c.line(8, 19, 18, 16, crm[4])
    c.line(8, 31, 18, 28, crm[3])

    # Smashed-Open Jagged Front Plexiglass Hole in center of marquee (x=9..18, y=18..30)!
    c.rect(9, 19, 18, 29, kur[0])
    # Jagged cracked plastic/glass shards around hole perimeter
    c.poly([(9, 19), (13, 19), (10, 22)], gls[4])
    c.poly([(16, 19), (18, 19), (18, 23)], gls[3])
    c.poly([(9, 27), (11, 29), (9, 29)], gls[4])
    c.line(9, 19, 11, 21, wht[5])
    c.line(18, 22, 16, 20, gls[5])
    # Exposed dark internal dispensing spiral racks & two dented soda cans inside cavity
    for sy in (21, 25):
        c.hline(10, 17, sy, stl[2])
    c.rect(11, 22, 12, 24, red[3])  # stray red can stuck inside
    c.px(11, 22, stl[5])
    c.rect(15, 26, 16, 28, blu[3])  # stray blue can tilted inside

    # Right Control Column (x=20..24, y=13..33): coin mech, pried lock & selection buttons
    c.rect(20, 13, 24, 33, stl[1])
    c.vline(20, 13, 33, kur[0])
    c.rect(21, 15, 23, 18, stl[3])  # bill/coin validator plate
    c.px(22, 16, kur[0])
    # Row of 5 glowing-dead faded drink selection buttons
    for by in range(20, 29, 2):
        c.px(21, by, red[3] if by % 4 == 0 else blu[4])
        c.px(22, by, crm[4])
    # Pried-open coin box door hanging crooked + dangling wire
    c.rect(21, 30, 23, 32, kur[0])
    c.px(23, 31, cha[5])

    # Bottom Delivery Flap Hopper (x=8..19, y=35..40) + Rusted Lower Kickplate
    c.rect(8, 35, 19, 40, kur[0])
    c.rect(9, 35, 18, 37, stl[2])  # pushed-in metal delivery flap
    c.hline(9, 18, 35, stl[4])
    c.rect(19, 35, 25, 41, cha[2])  # heavy rust eating bottom-right corner
    c.rect(21, 37, 24, 40, cha[3])

    # Spilled crushed red soda can & broken plexiglass bits on ground in front (y=42..45)
    c.rect(11, 43, 14, 44, red[3])
    c.px(11, 43, stl[5])
    c.px(13, 44, mpl[1])
    c.px(17, 44, gls[5])
    c.px(9, 44, gls[4])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-hwy-flr — 32x32px (2x2, Class C)
# 도로 비상 발연통 상자 — Orange emergency roadside toolbox with flares and warning triangle.
# ---------------------------------------------------------------------------
def make_hwy_flr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    crm = R["cream"]
    yel = R["yellow"]

    # Ground contact shadow under toolbox, spilled flare, and warning triangle
    c.ellipse(16.0, 25.0, 13.5, 4.2, ink[0])

    # --- 1) Reflective Folding Roadside Warning Triangle (back-right: x=17..29, y=5..22) ---
    # Folding black steel spider feet base (y=20..23)
    c.hline(17, 29, 21, kur[0])
    c.hline(18, 28, 20, stl[2])
    c.px(17, 22, kur[1])
    c.px(29, 22, kur[1])
    # Equilateral red-orange reflective hazard triangle (apex x=23, y=5; base x=17..29, y=19)
    c.poly([(23, 5), (29, 19), (17, 19)], mpl[0])
    c.poly([(23, 6), (28, 18), (18, 18)], red[3])
    # Bright orange-red outer reflective strips + hollow dark inner triangle
    c.line(23, 6, 18, 18, red[4])
    c.line(23, 6, 28, 18, aka[5])
    c.hline(19, 27, 18, aka[5])
    c.poly([(23, 10), (26, 16), (20, 16)], kur[1])
    c.px(23, 13, aka[6])  # inner exclamation reflector dot

    # --- 2) Open Orange Steel Emergency Roadside Toolbox (left-front: x=3..21, y=9..26) ---
    # Flipped-open hinged steel lid resting behind box (3/4 open angle: x=4..20, y=9..14)
    c.rect(4, 9, 20, 14, cha[1])
    c.rect(5, 10, 19, 13, aka[4])
    c.hline(5, 19, 9, aka[6])  # top edge of open lid
    c.rect(6, 11, 18, 13, aka[3])  # recessed inner lid tray
    c.hline(9, 15, 11, crm[4])  # faded hazard instruction label inside lid

    # Toolbox main compartment open 3/4 top rim & interior cavity (x=3..21, y=14..19)
    c.rect(3, 14, 21, 25, cha[0])
    c.rect(4, 15, 20, 18, kur[0])  # dark interior tray
    c.hline(4, 20, 14, aka[5])  # back rim
    c.vline(4, 15, 19, aka[6])  # left rim
    c.vline(20, 15, 19, aka[4])  # right rim

    # Packed Red Incendiary Road Flares sitting inside the open toolbox!
    for fy, fx0 in ((15, 6), (16, 7), (17, 5)):
        c.hline(fx0, fx0 + 9, fy, red[3] if fy != 16 else red[4])
        c.hline(fx0 + 10, fx0 + 11, fy, stl[4])  # gray striker cap
    # White first-aid / fuse packet in right partition of box
    c.rect(17, 15, 19, 17, crm[4])
    c.px(18, 16, red[3])

    # Toolbox Front Vertical Wall (x=4..20, y=19..24)
    c.hline(4, 20, 19, aka[6])  # crisp 1px front lip highlight
    c.rect(4, 20, 20, 24, aka[4])
    c.hline(4, 20, 24, cha[3])  # rusty bottom seam
    # Rust scuffs, white stencil stripe & twin steel latches on front
    c.hline(6, 18, 22, aka[3])
    c.rect(15, 22, 19, 24, cha[2])  # rust patch
    c.rect(7, 20, 8, 21, stl[5])  # left steel latch
    c.rect(16, 20, 17, 21, stl[4])  # right steel latch
    c.hline(10, 14, 22, crm[5])  # emergency stencil bar

    # --- 3) TwoLoose Road Flares Spilled on Ground in Front (y=25..29) ---
    # Flare 1 (diagonal/horizontal, x=7..18, y=26..27)
    c.rect(7, 26, 16, 27, mpl[1])
    c.hline(8, 15, 26, red[3])
    c.rect(16, 26, 18, 27, stl[4])  # striker cap
    # Flare 2 (active/spent flare stick on right x=19..27, y=24..27 with glowing ember tip!)
    c.line(19, 25, 25, 27, red[3])
    c.line(19, 26, 25, 28, mpl[2])
    c.px(26, 27, aka[6])
    c.px(27, 27, aka[7])  # bright ember tip
    c.px(27, 26, yel[5])  # tiny wisp speck

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-hwy-con — 32x32px (2x2, Class C)
# 찌그러진 라바콘·드럼 — Cluster of faded traffic cones and a dented striped highway barrel.
# ---------------------------------------------------------------------------
def make_hwy_con() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    crm = R["cream"]
    wht = R["white"]
    ear = R["earth"]

    # Ground contact shadow under barrel & twin cones
    c.ellipse(16.0, 25.0, 13.5, 4.5, ink[0])

    # --- 1) Dented Striped Highway Crash Barrel (left-back: x=3..17, y=4..25) ---
    # Black rubber tire ballast ring around bottom of barrel (x=3..17, y=21..25)
    c.ellipse(10.0, 23.2, 7.2, 2.3, kur[0])
    c.ellipse(10.0, 22.8, 6.4, 1.8, kur[2])

    # Cylindrical ribbed orange & white reflective barrel body (x=4..16, y=6..23)
    # With a visible dent buckle pinched inward on the right side around y=12..16!
    for y in range(7, 23):
        dent_l = 1 if y in (14, 15) else 0
        dent_r = 2 if 12 <= y <= 16 else (1 if y in (11, 17) else 0)
        xl = 4 + dent_l
        xr = 16 - dent_r
        c.px(xl, y, cha[0])
        c.px(xr, y, cha[0])
        # Alternating orange (`aka`) and white (`crm`) reflective bands
        is_white = (10 <= y <= 12) or (16 <= y <= 18)
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if is_white:
                if rel < 0.25:
                    col = crm[5]
                elif rel < 0.65:
                    col = crm[4]
                else:
                    col = crm[2]
            else:
                if rel < 0.25:
                    col = aka[6]
                elif rel < 0.65:
                    col = aka[4]
                else:
                    col = cha[3]
            # Grime / dent crease shadow
            if y == 14 and x >= 11:
                col = cha[2] if not is_white else crm[1]
            c.px(x, y, col)

    # 3/4 Elliptical Top Rim of Highway Barrel (5px tall ellipse: cx=10.0, cy=6.2, rx=6.0, ry=2.4)
    c.ellipse(10.0, 6.2, 6.1, 2.4, cha[0])
    c.ellipse(10.0, 6.2, 5.2, 1.7, aka[5])
    c.ellipse(10.0, 6.3, 3.8, 1.1, kur[1])  # recessed top depression with rainwater/grime
    c.hline(7, 12, 8, aka[6])  # crisp front rim catchlight

    # --- 2) Upright Faded Traffic Cone (right-mid: x=17..29, y=10..26) ---
    # Square black rubber base mat in 3/4 perspective (x=17..29, y=22..26)
    c.poly([(19, 22), (28, 22), (29, 25), (17, 25)], kur[0])
    c.poly([(19, 22), (27, 22), (28, 24), (18, 24)], kur[2])
    c.hline(18, 28, 25, kur[1])
    # Tapered orange cone body (apex cx=23, y=10 -> base x=19..27, y=23)
    for y in range(10, 24):
        hw = 1 + ((y - 10) * 3) // 13
        xl = 23 - hw
        xr = 23 + hw
        c.px(xl, y, cha[1])
        c.px(xr, y, cha[0])
        is_collar = 14 <= y <= 16
        for x in range(xl + 1, xr):
            left_lit = x <= 23
            if is_collar:
                col = wht[5] if left_lit else crm[3]
            else:
                col = aka[5] if left_lit else aka[3]
            c.px(x, y, col)
    # 2px open cone tip ellipse
    c.hline(22, 24, 10, aka[6])
    c.px(23, 10, cha[1])

    # --- 3) Tipped & Squashed Traffic Cone Lying in Front (x=8..21, y=22..29) ---
    # Vertical tilted square rubber base on left (x=8..11, y=22..29)
    c.poly([(9, 22), (11, 23), (10, 29), (8, 28)], kur[0])
    c.vline(9, 23, 28, kur[3])
    # Sideways cone frustum pointing right (x=10..21, y=24..28)
    c.poly([(11, 23), (21, 26), (21, 27), (10, 28)], cha[1])
    c.poly([(11, 24), (20, 26), (11, 27)], red[3])
    c.hline(12, 16, 24, aka[5])  # top-lit edge of fallen cone
    # Faded white reflective sleeve band on fallen cone
    c.vline(15, 25, 27, crm[4])
    c.vline(16, 25, 27, crm[3])
    c.px(13, 28, ear[2])  # dust scuff

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-hwy-asp — 64x32px (4x2, Class D, decal=true)
# 갈라진 아스팔트 균열 — Cracked weathered asphalt pavement decal with dry weeds.
# ---------------------------------------------------------------------------
def make_hwy_asp() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    lan = R["lane"]
    yel = R["yellow"]
    mid = R["midori"]
    mos = R["moss"]
    ear = R["earth"]

    # Organic broken highway asphalt patch silhouette (calm walkable contrast)
    for y in range(3, 29):
        t = (y - 15.5) / 13.0
        max_hw = 28.5 * math.sqrt(max(0.0, 1.0 - t * t * 0.88))
        jag_l = int(2.2 * math.sin(y * 0.65) + 1.3 * math.cos(y * 1.3))
        jag_r = int(2.2 * math.cos(y * 0.55) + 1.3 * math.sin(y * 1.1))
        xl = max(2, int(31.5 - max_hw) + jag_l)
        xr = min(61, int(32.5 + max_hw) + jag_r)
        if xr - xl < 6:
            continue
        for x in range(xl, xr + 1):
            # Subtle 1px broken asphalt bevel at outer rim
            if x == xl or y == 3:
                col = tar[4]
            elif x == xr or y == 28:
                col = asp[1]
            else:
                # Calm aggregate asphalt grain (2..4px clusters, no 1px salt noise)
                gx = x // 3
                gy = y // 2
                hval = (gx * 17 + gy * 31 + (x // 5) * 7) % 7
                if hval in (0, 1):
                    col = tar[2]
                elif hval in (2, 3, 4):
                    col = tar[3]
                elif hval == 5:
                    col = tar[4]
                else:
                    col = tar[1]
            c.px(x, y, col)

    # Faded weathered highway dashed yellow/lane line running horizontally (y=14..16), split by fissure!
    for seg_x0, seg_x1 in ((9, 25), (37, 53)):
        for x in range(seg_x0, seg_x1 + 1):
            for y in (14, 15, 16):
                if c.buf[y, x, 3] == 255 and (x * 3 + y * 5) % 6 != 0:
                    c.px(x, y, yel[2] if (x + y) % 2 == 0 else lan[2])

    # Branching seismic asphalt crack system with subtle sunken lip highlight
    main_crack = [
        (10, 21), (16, 18), (23, 17), (29, 14), (34, 15), (41, 12), (48, 10), (54, 12)
    ]
    for i in range(len(main_crack) - 1):
        x0, y0 = main_crack[i]
        x1, y1 = main_crack[i + 1]
        c.line(x0, y0, x1, y1, asp[0])
        c.line(x0, y0 + 1, x1, y1 + 1, tar[5])  # subtle bottom crack edge catchlight

    # Secondary branching fractures
    c.line(23, 17, 19, 9, asp[0])
    c.line(29, 14, 33, 23, asp[0])
    c.line(33, 23, 39, 25, asp[1])
    c.line(41, 12, 45, 20, asp[0])

    # Small dirt pockets & dry wasteland weeds sprouting out of the asphalt fissures
    for wx, wy in ((23, 17), (32, 21), (42, 13)):
        c.px(wx, wy + 1, ear[1])
        c.px(wx, wy, mid[2])
        c.px(wx - 1, wy - 1, mid[4])
        c.px(wx + 1, wy - 1, mos[3])
        c.px(wx, wy - 2, mid[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-hwy-pmp", 2, 3, "Class A", make_hwy_pmp),
    ("wl-w01-hwy-sgn", 4, 3, "Class A", make_hwy_sgn),
    ("wl-w01-hwy-car", 4, 3, "Class A", make_hwy_car),
    ("wl-w01-hwy-bar", 4, 2, "Class B", make_hwy_bar),
    ("wl-w01-hwy-phn", 2, 3, "Class A", make_hwy_phn),
    ("wl-w01-hwy-bus", 4, 3, "Class A", make_hwy_bus),
    ("wl-w01-hwy-vnd", 2, 3, "Class A", make_hwy_vnd),
    ("wl-w01-hwy-flr", 2, 2, "Class C", make_hwy_flr),
    ("wl-w01-hwy-con", 2, 2, "Class C", make_hwy_con),
    ("wl-w01-hwy-asp", 4, 2, "Class D (decal)", make_hwy_asp),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b10 Collapsed Highway & Gas Station (4x QA + 1x | wasteland-ruins.json)",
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
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 52, 255),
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
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
