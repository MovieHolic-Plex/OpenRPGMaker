#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b04.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b04
Title: 한국 도로 시설물·신호등·버스정류장·공중전화 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front vertical face, moody night lighting)
"""
from __future__ import annotations

import json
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
# 1. oz-w03-rd-bus — 64x48px (4x3, Class A)
# 유리 깨진 한국 버스정류장 셸터·노선도 — Dark-framed Korean bus stop shelter
# with flickering arrival screen and cracked glass.
# ---------------------------------------------------------------------------
def make_rd_bus() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    til = R["tile"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    brk = R["brick"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    asp = R["asphalt"]
    pav = R["pavement"]
    mos = R["moss"]
    tea = R["teal"]

    # --- Grounded Footprint Contact Shadow & Concrete Pad Strip (y=40..46) ---
    c.rect(4, 41, 59, 45, kur[0])
    c.rect(5, 42, 58, 44, ink[0])
    c.hline(7, 56, 46, asp[0])
    # Concrete anchor curb pads under shelter posts
    for px0 in (4, 20, 40, 55):
        c.rect(px0, 40, px0 + 4, 43, ink[0])
        c.rect(px0 + 1, 41, px0 + 3, 42, pav[2])
        c.px(px0 + 1, 41, pav[4])

    # --- Side Glass Depth Wings (Left x=3..5, Right x=58..60, y=13..41) ---
    c.rect(3, 13, 5, 41, ink[0])
    c.vline(4, 14, 40, gls[2])
    c.px(4, 17, gls[4])
    c.px(4, 28, kur[2])
    c.rect(58, 13, 60, 41, ink[0])
    c.vline(59, 14, 40, gls[1])
    c.px(59, 20, gls[3])
    c.px(59, 28, kur[2])

    # --- Back Shelter Wall Frame (x=5..58, y=13..40) ---
    c.rect(5, 13, 58, 40, ink[0])
    # Lower dark steel kick-plate / rail across back wall (y=37..39)
    c.hline(6, 57, 37, kur[3])
    c.hline(6, 57, 38, kur[2])
    c.hline(6, 57, 39, kur[1])

    # --- Bay 1 (Left x=8..19, y=14..36): Korean Bus Route Map & Timetable Lightbox ---
    c.rect(8, 14, 19, 36, stl[2])
    c.rect(9, 15, 18, 35, cwh[3])
    # Top blue Korean bus route header bar ("노선안내")
    c.rect(9, 15, 18, 18, blu[2])
    c.hline(9, 18, 15, blu[3])
    c.hline(10, 13, 16, wht[6])
    c.px(15, 16, grn[4])
    c.px(17, 16, red[4])
    # Dim lower shadow across backlit map
    c.rect(9, 28, 18, 35, cwh[2])
    # Color-coded bus route lines & white stop nodes
    c.hline(10, 17, 21, blu[3])      # trunk blue bus line
    c.vline(13, 19, 29, blu[3])
    c.line(10, 25, 17, 23, grn[3])   # green feeder line
    c.hline(11, 17, 27, red[3])      # red express line
    for nx, ny in ((11, 21), (13, 21), (16, 21), (13, 25), (15, 27)):
        c.px(nx, ny, wht[6])
    # Timetable micro-grid at bottom-left
    for ty in (30, 32, 34):
        c.hline(10, 13, ty, til[2])
    # Crooked yellow emergency quarantine notice + dried blood smudge
    c.rect(14, 30, 18, 35, yel[4])
    c.hline(15, 17, 31, red[3])
    c.px(15, 33, kur[2])
    c.px(17, 33, kur[2])
    c.px(10, 34, brk[2])
    c.px(11, 35, brk[1])

    # --- Bay 2 (Center x=23..39, y=14..36): Shattered Tempered Glass Back Pane ---
    for y in range(14, 37):
        for x in range(23, 40):
            base = gls[2] if (x + y) % 9 < 5 else gls[1]
            c.px(x, y, base)
    # Diagonal moody night window reflections
    c.line(24, 21, 29, 15, gls[3])
    c.line(25, 22, 30, 16, gls[4])
    c.line(34, 35, 39, 29, gls[3])
    # Jagged smashed void hole punched through center glass (x=29..34, y=20..26)
    hole_pts = [
        (30, 20), (31, 20), (32, 20),
        (29, 21), (30, 21), (31, 21), (32, 21), (33, 21),
        (28, 22), (29, 22), (30, 22), (31, 22), (32, 22), (33, 22), (34, 22),
        (29, 23), (30, 23), (31, 23), (32, 23), (33, 23), (34, 23),
        (29, 24), (30, 24), (31, 24), (32, 24), (33, 24),
        (30, 25), (31, 25), (32, 25),
    ]
    for hx, hy in hole_pts:
        c.px(hx, hy, ink[0])
    # Radiating spiderweb fracture lines & bright broken glass teeth
    c.line(28, 21, 24, 15, gls[5])
    c.line(33, 20, 38, 15, gls[6])
    c.line(34, 23, 39, 25, gls[5])
    c.line(33, 25, 38, 33, cwh[4])
    c.line(29, 25, 24, 32, gls[5])
    c.line(28, 22, 23, 22, gls[4])
    for tx, ty in ((30, 19), (33, 20), (28, 21), (35, 22), (29, 25), (32, 26)):
        c.px(tx, ty, wht[6])

    # --- Bay 3 (Right x=43..55, y=14..36): Flickering BIT Arrival Screen & Ad Glass ---
    # Lower cracked glass / peeling transit poster (y=27..36)
    c.rect(43, 27, 55, 36, gls[1])
    c.rect(45, 28, 52, 35, crm[2])
    c.hline(46, 51, 29, blu[2])
    c.px(52, 34, gls[1])  # torn corner
    c.px(51, 35, gls[1])
    # Zombie dark blood streak on right glass
    c.vline(48, 31, 34, red[1])
    c.px(49, 32, red[2])
    c.px(47, 31, brk[1])
    c.line(52, 28, 55, 33, gls[5])

    # Mounted Korean BIT (Bus Information Terminal) LED Unit (x=43..55, y=14..26)
    c.rect(43, 14, 55, 26, ink[0])
    c.hline(44, 54, 14, stl[4])  # 3/4 top housing bezel
    c.hline(44, 54, 15, kur[3])
    c.rect(44, 16, 54, 25, ink[0])  # dark LED matrix screen
    # Row 1: Green city bus "702" + amber "3분"
    c.hline(45, 47, 17, grn[4])
    c.px(49, 17, cha[7])
    c.px(51, 17, cha[6])
    c.px(53, 17, cha[7])
    # Row 2: Red express bus + flickering corrupted amber/red glitch bar
    c.hline(45, 46, 19, red[4])
    c.hline(48, 53, 20, cha[5])
    c.px(50, 20, yel[5])
    c.px(52, 19, red[3])
    # Row 3: Dim flickering cyan-teal system error scanline
    c.hline(45, 50, 22, tea[4])
    c.px(52, 22, tea[2])
    # Status power LED
    c.px(53, 24, red[4])

    # --- Structural Vertical Dark Steel Posts (y=13..42) ---
    for px0 in (5, 20, 40, 56):
        c.vline(px0, 13, 42, ink[0])
        c.vline(px0 + 1, 13, 42, kur[3])  # cool overcast left highlight
        if px0 in (5, 56):
            c.vline(px0 + 2, 13, 42, kur[1])
        else:
            c.vline(px0 + 2, 13, 42, ink[0])

    # --- 3/4 Cantilevered Shelter Roof Canopy (x=2..61, y=2..13) ---
    # Outer silhouette
    c.rect(3, 2, 60, 13, ink[0])
    c.rect(2, 4, 61, 12, ink[0])
    # Visible 3/4 Roof Top Plane (y=3..9): charcoal steel ribs + 4 smoked skylight bays
    c.rect(4, 3, 59, 9, kur[3])
    c.hline(4, 59, 3, stl[4])  # top-back overcast sky rim
    c.hline(3, 60, 4, kur[4])
    skylights = [(6, 17), (19, 30), (33, 44), (46, 57)]
    for sx0, sx1 in skylights:
        c.rect(sx0, 5, sx1, 8, til[1])
        c.hline(sx0, sx1, 5, kur[1])
        c.hline(sx0 + 1, sx1 - 1, 6, til[2])
        c.line(sx0 + 2, 8, sx0 + 5, 6, gls[3])  # wet skylight sheen
        c.px(sx0 + 1, 8, mos[1])                # roof grime/moss in corner
    c.px(26, 7, cha[2])
    c.px(49, 8, mos[2])

    # Front Roof Fascia Sign Beam (y=10..12)
    c.hline(3, 60, 9, stl[5])   # crisp 3/4 front roof edge highlight
    c.rect(3, 10, 60, 12, kur[1])
    # Left Korean Blue/Green Transit Badge ("[BUS]")
    c.rect(5, 10, 13, 12, blu[3])
    c.hline(6, 8, 11, wht[6])
    c.hline(10, 12, 11, grn[4])
    # Center White Station Name Strip ("버들사거리 / 정류소")
    c.rect(16, 10, 43, 12, cwh[4])
    c.hline(16, 43, 12, cwh[2])
    for gx in (19, 21, 24, 26, 27, 30, 33, 35, 38, 40):
        c.px(gx, 11, blu[1])
    c.px(17, 11, blu[3])
    c.px(42, 11, red[3])
    # Right Station ID Number Plate ("23-104")
    c.rect(46, 10, 58, 12, kur[0])
    for dx in (48, 50, 53, 55, 57):
        c.px(dx, 11, cha[6])
    c.hline(2, 61, 13, ink[0])

    # --- Foreground 3-Seat Korean Bus Bench (x=10..38, y=33..43) ---
    # Bench legs & contact feet
    for lx in (13, 24, 35):
        c.rect(lx, 38, lx + 1, 43, ink[0])
        c.vline(lx, 39, 42, stl[2])
    # 3/4 Visible Bench Seat Top Plane (y=33..37)
    c.rect(10, 33, 38, 38, ink[0])
    c.rect(11, 34, 37, 36, kur[2])
    # Three molded transit seat pans
    for sx0 in (12, 21, 30):
        c.rect(sx0, 34, sx0 + 6, 36, til[4])
        c.hline(sx0, sx0 + 6, 34, til[5])
        c.hline(sx0 + 1, sx0 + 5, 36, stl[5])
    # Dried dark blood / rust stain across middle-right seat
    c.px(25, 35, brk[2])
    c.px(26, 35, red[1])
    c.px(26, 36, brk[1])
    # Front rolled stainless bench lip (y=37)
    c.hline(11, 37, 37, stl[3])
    c.px(12, 37, stl[5])

    # --- Shattered Glass Shards on Pavement in Front of Broken Bay 2 (y=42..46) ---
    shards = [
        (26, 43, gls[5]), (27, 43, wht[6]), (29, 45, gls[6]),
        (31, 43, gls[4]), (32, 44, cwh[5]), (34, 45, gls[5]),
        (36, 43, gls[6]), (38, 44, gls[4]),
    ]
    for gx, gy, gcol in shards:
        c.px(gx, gy, gcol)

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-rd-traf — 32x64px (2x4, Class A)
# 기울어진 도로 신호등·횡단보도 기둥 — Bent steel traffic signal pole glowing
# stuck amber over a pedestrian crossing button.
# ---------------------------------------------------------------------------
def make_rd_traf() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]
    fol = R["foliage"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    mos = R["moss"]
    asp = R["asphalt"]

    # --- Grounded Base Contact Shadow & Faint Stuck-Amber Pavement Glint ---
    c.ellipse(10.5, 59.5, 8.5, 3.0, kur[0])
    c.ellipse(10.0, 59.5, 6.5, 2.2, ink[0])
    # Subtle warm amber reflection speck on damp asphalt under cantilevered signal
    c.ellipse(21.5, 60.0, 4.2, 1.6, asp[1])
    c.hline(20, 23, 60, cha[2])
    c.px(21, 60, cha[4])

    # --- Bolted Octagonal Concrete & Steel Flange Footing (x=5..15, y=54..60) ---
    c.rect(5, 55, 15, 59, ink[0])
    c.hline(6, 14, 54, ink[0])
    c.hline(6, 14, 55, con[4])  # 3/4 top concrete pad bevel
    c.hline(7, 13, 56, stl[4])  # steel anchor flange plate
    for bx in (7, 13):
        c.px(bx, 55, stl[6])    # anchor bolts
    for y in range(57, 59):
        c.px(6, y, con[3])
        c.px(7, y, con[4])
        c.px(8, y, con[3])
        c.px(9, y, con[2])
        c.px(10, y, con[2])
        c.px(11, y, con[1])
        c.px(12, y, con[1])
        c.px(13, y, mos[2])
        c.px(14, y, mos[1])

    # --- Lower Vertical Galvanized Steel Pole (y=33..55, x=8..12) ---
    for y in range(33, 55):
        c.px(8, y, ink[0])
        c.px(9, y, stl[5])
        c.px(10, y, stl[4])
        c.px(11, y, stl[2])
        c.px(12, y, ink[0])

    # Korean Yellow/Black Hazard Skirt Wrap near base (y=47..53)
    for y in range(47, 54):
        for x in range(9, 12):
            if ((x + y) // 2) % 2 == 0:
                c.px(x, y, cha[7] if x == 9 else cha[5])
            else:
                c.px(x, y, kur[2] if x == 9 else kur[0])

    # Impact Dent & Rust Crease at Bend Point (y=31..34)
    c.px(9, 32, cha[4])
    c.px(10, 33, aka[3])
    c.px(11, 32, kur[1])

    # --- Bent Upper Steel Pole Leaning Right (y=5..32) ---
    for y in range(5, 33):
        shift = (33 - y) // 8  # shifts +1..+3 px rightward toward top
        px0 = 8 + shift
        c.px(px0, y, ink[0])
        c.px(px0 + 1, y, stl[5])
        c.px(px0 + 2, y, stl[3])
        c.px(px0 + 3, y, stl[1])
        c.px(px0 + 4, y, ink[0])
        if y in (15, 24):
            c.hline(px0 + 1, px0 + 3, y, stl[2])

    # 3/4 Elliptical Pole Top Cap (x=11..15, y=4..5)
    c.hline(12, 14, 4, ink[0])
    c.hline(12, 14, 5, stl[6])
    c.px(11, 5, ink[0])
    c.px(15, 5, ink[0])

    # --- Askew Korean Blue/White Street Sign Plate on Left (x=2..11, y=15..21) ---
    c.rect(2, 15, 10, 20, ink[0])
    c.rect(3, 16, 10, 21, ink[0])
    c.hline(3, 9, 15, stl[5])   # 3/4 top aluminum rim
    c.rect(3, 16, 9, 19, wht[5])
    c.rect(4, 17, 9, 20, blu[2])
    c.px(5, 18, wht[6])
    c.px(7, 18, wht[6])
    c.px(8, 19, wht[5])

    # --- Drooping Cantilever Mast Arm & Truss Brace (x=14..29, y=7..14) ---
    c.line(15, 8, 28, 11, ink[0])
    c.line(15, 9, 28, 12, stl[5])   # lit top pipe plane
    c.line(15, 10, 28, 13, stl[2])
    c.line(15, 11, 28, 14, ink[0])
    # Diagonal lower support strut
    c.line(14, 14, 21, 11, stl[3])
    c.px(18, 11, cha[3])

    # --- Horizontal 3-Aspect Korean Vehicle Traffic Signal (x=12..30, y=12..23) ---
    # Slightly tilted housing (left half y=12..21, right half y=13..22)
    for x in range(12, 31):
        dy = 0 if x < 21 else 1
        c.vline(x, 12 + dy, 21 + dy, ink[0])
        c.px(x, 13 + dy, kur[4])  # 3/4 visible top housing surface
        c.px(x, 14 + dy, kur[3])
        for hy in range(15 + dy, 21 + dy):
            c.px(x, hy, kur[1])
    # Warm amber bounce light on top housing bezel above center lens
    c.hline(19, 23, 14, cha[4])

    # Aspect 1 (Left x=14..17, y=16..19): Dead Cracked Red Lens
    c.hline(14, 17, 15, ink[0])  # hood visor
    c.rect(14, 16, 17, 19, red[0])
    c.px(15, 17, red[1])
    c.px(16, 18, gls[3])         # dead glass crack glint

    # Aspect 2 (Center x=19..23, y=16..20): GLOWING STUCK AMBER LENS
    c.hline(19, 23, 15, cha[3])  # illuminated hood visor rim
    c.rect(19, 16, 23, 20, cha[5])
    c.rect(20, 17, 22, 19, cha[7])
    c.px(21, 18, yel[5])         # hot glowing LED core
    c.px(20, 17, wht[6])
    # Amber spill onto bottom frame & pole
    c.hline(19, 23, 21, cha[4])
    c.px(13, 18, cha[4])
    c.px(13, 19, cha[3])

    # Aspect 3 (Right x=25..28, y=17..20): Dead Dark Green Lens
    c.hline(25, 28, 16, ink[0])  # hood visor
    c.rect(25, 17, 28, 20, fol[0])
    c.px(26, 18, fol[1])

    # Dangling Severed Signal Cable under Signal Box (x=21..23, y=22..30)
    c.vline(22, 22, 26, ink[0])
    c.vline(23, 26, 29, kur[1])
    c.px(22, 30, aka[5])         # frayed copper wire tip
    c.px(24, 29, red[3])

    # --- Mid-Pole Korean Pedestrian Signal Box (x=13..20, y=30..41) ---
    c.rect(13, 30, 20, 41, ink[0])
    c.hline(14, 19, 30, kur[4])  # 3/4 top hood plane
    c.rect(14, 31, 19, 40, kur[1])
    # Upper Red Standing-Pedestrian LED (lit red)
    c.rect(15, 32, 18, 35, red[2])
    c.px(16, 32, red[5])
    c.px(17, 33, red[4])
    c.px(16, 34, red[4])
    # Lower Unlit Green Walk Lens
    c.rect(15, 37, 18, 39, fol[0])
    c.px(16, 38, fol[1])

    # --- Korean Tactile Pedestrian Crossing Push-Button Unit (x=8..14, y=40..46) ---
    c.rect(8, 40, 14, 46, ink[0])
    c.hline(9, 13, 40, cwh[5])   # 3/4 top cap
    c.rect(9, 41, 13, 45, blu[3])
    c.hline(9, 13, 41, blu[4])
    c.rect(10, 43, 12, 44, stl[5])  # metallic tactile push-button
    c.px(11, 42, red[4])            # red "WAIT" indicator LED

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-rd-lamp — 16x64px (1x4, Class A)
# 깜빡이는 도심 LED 가로등 기둥 — Tall curved grey city streetlamp casting
# a dim pool of pale-blue night light.
# ---------------------------------------------------------------------------
def make_rd_lamp() -> Canvas:
    c = Canvas(1, 4)  # 16x64
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    til = R["tile"]
    blu = R["blue"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    pnk = R["pink"]

    # --- Dim Pool of Pale-Blue Night Light on Asphalt (y=54..62, x=1..14) ---
    c.ellipse(8.0, 58.5, 6.8, 3.8, til[0])
    c.ellipse(8.3, 58.5, 5.6, 3.0, til[1])
    c.ellipse(9.2, 58.5, 4.2, 2.2, gls[2])
    c.ellipse(10.0, 58.5, 2.6, 1.3, gls[3])
    c.px(10, 58, gls[4])
    c.px(11, 59, gls[4])

    # Grounded dark contact shadow under left-set pedestal base
    c.ellipse(5.5, 58.5, 3.8, 1.8, ink[0])

    # --- Cast-Steel Pedestal Base (x=2..9, y=47..58) ---
    # Bolted base flange (y=57..58)
    c.rect(2, 57, 9, 58, ink[0])
    c.hline(3, 8, 57, stl[3])
    c.px(3, 57, stl[5])
    c.px(8, 57, stl[4])
    # Pedestal trunk (x=3..8, y=48..56)
    c.rect(3, 48, 8, 56, ink[0])
    for y in range(49, 57):
        c.px(4, y, stl[4])
        c.px(5, y, stl[3])
        c.px(6, y, stl[2])
        c.px(7, y, stl[1])
    # 3/4 tapered pedestal top collar (y=47..48)
    c.rect(3, 47, 8, 48, ink[0])
    c.hline(4, 7, 47, stl[5])
    c.hline(4, 7, 48, stl[3])
    # Inspection hatch & tiny high-voltage yellow tag + rust drip
    c.frame(4, 51, 7, 55, kur[1])
    c.px(5, 52, cha[6])
    c.px(6, 54, cha[3])
    c.px(6, 55, cha[2])

    # --- Slender Grey Steel Pole Shaft (x=4..7, y=11..46) ---
    for y in range(11, 47):
        c.px(4, y, ink[0])
        c.px(5, y, stl[5] if y > 18 else cwh[4])  # upper shaft catches pale-blue LED glint
        c.px(6, y, stl[3] if y > 16 else gls[4])
        c.px(7, y, ink[0])
        if y in (22, 36):  # structural pole clamp rings
            c.px(5, y, stl[6])
            c.px(6, y, kur[2])

    # Blue Korean municipal streetlamp management tag (y=28..32)
    c.rect(4, 28, 7, 32, ink[0])
    c.rect(5, 29, 6, 31, blu[3])
    c.px(5, 29, wht[5])

    # Peeling torn flyer scrap taped low on pole (y=40..43)
    c.rect(5, 40, 7, 43, crm[3])
    c.px(5, 41, pnk[3])
    c.px(7, 43, ink[0])

    # --- Curved Swan-Neck Arm & Flickering LED Cobra Luminaire (y=2..11, x=4..14) ---
    # Arching neck from (4..7, y=11) curving up-right to (7..10, y=3..5)
    c.rect(4, 8, 7, 10, ink[0])
    c.vline(5, 8, 10, stl[5])
    c.vline(6, 8, 10, stl[3])

    c.rect(5, 5, 8, 7, ink[0])
    c.vline(6, 5, 7, stl[5])
    c.vline(7, 6, 7, stl[3])

    c.rect(6, 3, 10, 5, ink[0])
    c.hline(7, 9, 3, ink[0])
    c.hline(7, 9, 4, stl[5])
    c.px(6, 4, stl[4])

    # Sleek flat-oval 3/4 Korean LED Luminaire Head (x=7..14, y=4..10)
    c.rect(7, 4, 14, 9, ink[0])
    c.hline(8, 13, 3, ink[0])
    # 3/4 Top cast-aluminum heat-sink housing (y=4..6)
    c.hline(8, 13, 4, stl[6])
    c.hline(8, 13, 5, stl[4])
    c.px(10, 5, stl[2])  # cooling fin groove
    c.px(12, 5, stl[2])
    c.hline(8, 13, 6, stl[2])

    # Flickering Pale-Blue LED Emitter Array Underneath (x=8..13, y=7..8)
    c.px(8, 7, gls[5])
    c.px(9, 7, wht[6])
    c.px(10, 7, cwh[5])
    c.px(11, 7, gls[2])   # flickering dead/dim LED cell!
    c.px(12, 7, wht[6])
    c.px(13, 7, gls[6])

    c.px(8, 8, gls[4])
    c.px(9, 8, gls[6])
    c.px(10, 8, gls[5])
    c.px(11, 8, til[2])   # dim cell gap
    c.px(12, 8, cwh[5])
    c.px(13, 8, gls[4])

    # Crisp dark bezel rim around underside of lamp head
    c.hline(8, 13, 9, kur[1])
    c.px(7, 8, ink[0])
    c.px(14, 8, ink[0])
    # Subtle pale-blue rim reflection on inner curve of neck
    c.px(7, 10, gls[4])
    c.px(7, 11, gls[3])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-rd-hyd — 16x32px (1x2, Class A)
# 붉은 지상식 소화전·물 쏟아지는 파이프 — Bright red Korean roadside fire
# hydrant bolted beside a yellow protective bumper.
# ---------------------------------------------------------------------------
def make_rd_hyd() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    nav = R["navy"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # --- Gushing Roadside Water Puddle & Contact Shadow (y=23..30, x=1..14) ---
    c.ellipse(7.0, 27.2, 6.4, 3.2, nav[0])
    c.ellipse(6.5, 27.2, 5.4, 2.5, gls[2])
    c.ellipse(5.2, 27.3, 3.8, 1.8, gls[3])
    # Grounded dark contact shadow directly beneath hydrant & bumper bases
    c.ellipse(8.8, 26.5, 5.0, 1.9, ink[0])
    # Re-establish bright splashing foam & water ripples on left puddle (x=1..6, y=25..29)
    c.ellipse(3.8, 27.2, 2.8, 1.8, gls[4])
    c.hline(2, 5, 27, gls[5])
    c.px(3, 27, wht[6])
    c.px(4, 28, cwh[5])
    c.px(2, 26, gls[6])
    c.px(6, 28, gls[5])

    # --- Yellow Protective Steel U-Bumper Guard ("소화전 보호대", x=10..14, y=10..26) ---
    # Back vertical yellow post leg (x=10..12, y=11..24)
    c.rect(10, 11, 12, 24, ink[0])
    for y in range(12, 24):
        stripe = (y // 2) % 2 == 0
        c.px(11, y, cha[6] if stripe else kur[1])
    # Top 3/4 curved yellow bumper pipe arch (x=10..14, y=10..13)
    c.rect(10, 10, 14, 13, ink[0])
    c.hline(11, 13, 10, yel[5])  # visible 3/4 top yellow pipe highlight
    c.hline(11, 13, 11, cha[7])
    c.px(13, 12, cha[6])
    # Front vertical yellow post leg (x=12..14, y=12..26)
    c.rect(12, 12, 14, 26, ink[0])
    for y in range(13, 25):
        stripe = ((y + 1) // 2) % 2 == 0
        c.px(13, y, cha[7] if stripe else kur[1])
    c.hline(11, 14, 25, stl[3])  # bolted bumper footplate

    # --- Bright-Red Korean Roadside Fire Hydrant ("지상식 소화전", x=3..11, y=5..26) ---
    # Base flange bolted to curb (x=4..10, y=24..26)
    c.rect(4, 24, 10, 26, ink[0])
    c.hline(5, 9, 24, red[2])
    c.px(5, 25, stl[5])          # anchor bolt left
    c.px(9, 25, stl[4])          # anchor bolt right
    c.hline(6, 8, 25, red[1])

    # Cylindrical red hydrant barrel (x=4..10, y=12..24)
    for y in range(12, 24):
        c.px(4, y, ink[0])
        c.px(5, y, red[4])       # cool-lit crimson highlight
        c.px(6, y, red[3])
        c.px(7, y, mpl[4])
        c.px(8, y, red[2])
        c.px(9, y, red[1])       # core shadow
        c.px(10, y, ink[0])

    # White Korean stenciled glyph mark ("소화") on lower barrel (y=20..21)
    c.px(6, 20, wht[5])
    c.px(8, 20, wht[4])
    c.hline(6, 8, 21, cwh[4])

    # Upper wide bonnet flange collar (x=3..11, y=10..12)
    c.rect(3, 10, 11, 12, ink[0])
    c.hline(4, 10, 10, red[5])   # 3/4 top flange bevel
    c.hline(4, 10, 11, red[3])
    c.px(9, 11, red[2])

    # 3/4 Domed Red Top Bonnet & Pentagon Operating Nut (x=4..10, y=5..10)
    c.rect(4, 7, 10, 9, ink[0])
    c.hline(5, 9, 6, ink[0])
    c.hline(5, 9, 7, red[5])     # bright 3/4 dome top plane
    c.hline(5, 9, 8, red[4])
    c.hline(5, 9, 9, red[2])
    c.px(5, 8, red[5])
    # Top steel pentagon valve nut (x=6..8, y=5..6)
    c.rect(6, 5, 8, 6, ink[0])
    c.px(7, 5, stl[6])
    c.px(7, 6, stl[4])

    # Front Capped Hose Nozzle + Chain (x=6..8, y=15..18)
    c.rect(6, 15, 8, 17, ink[0])
    c.px(7, 15, red[5])
    c.px(7, 16, stl[5])          # front hex cap nut
    c.px(8, 18, stl[3])          # cap retention chain
    c.px(9, 19, stl[2])

    # Open Side Brass Discharge Pipe & Gushing Water Stream (x=1..5, y=14..27)
    c.rect(2, 14, 5, 17, ink[0])
    c.hline(3, 4, 15, cha[6])    # brass side outlet thread
    c.hline(3, 4, 16, cha[4])
    # Pressurized water jet arcing out and plunging into puddle
    c.px(2, 15, wht[6])
    c.px(1, 16, wht[6])
    c.px(2, 16, gls[6])
    for wy in range(17, 27):
        c.px(1, wy, gls[4] if wy % 2 == 0 else gls[5])
        c.px(2, wy, wht[6] if wy < 22 else gls[6])
        if wy >= 19:
            c.px(3, wy, gls[5] if wy % 2 == 0 else gls[3])
    # Spray droplets around impact
    c.px(0, 21, gls[5])
    c.px(4, 24, wht[6])
    c.px(1, 25, wht[6])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-rd-mail — 32x32px (2x2, Class A)
# 붉은 한국 우체통·버려진 신문 가판대 — Classic bright-red Korean mailbox
# standing next to a rusted street newspaper box.
# ---------------------------------------------------------------------------
def make_rd_mail() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    pav = R["pavement"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    aka = R["aka"]
    blu = R["blue"]
    til = R["tile"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    brk = R["brick"]

    # --- Shared Grounded Contact Shadow & Concrete Pad (y=25..30) ---
    c.rect(2, 26, 29, 30, kur[0])
    c.rect(3, 27, 28, 29, ink[0])
    # Concrete mounting plinth under red postbox (x=3..14, y=25..28)
    c.rect(3, 25, 14, 28, ink[0])
    c.hline(4, 13, 26, pav[4])
    c.hline(4, 13, 27, pav[2])

    # --- Left: Classic Bright-Red Korean Postbox ("우체통", x=2..15, y=3..26) ---
    # Recessed dark pedestal neck (x=4..13, y=23..25)
    c.rect(4, 23, 13, 25, ink[0])
    c.hline(5, 12, 24, red[1])
    c.px(6, 24, red[2])

    # Main rectangular red postbox body (x=3..14, y=8..23)
    c.rect(3, 8, 14, 23, ink[0])
    for y in range(9, 23):
        c.px(4, y, red[4])       # left lit bevel
        for x in range(5, 12):
            c.px(x, y, red[3] if y < 18 else mpl[4])
        c.px(12, y, red[2])      # 3/4 right side plane
        c.px(13, y, red[1])

    # 3/4 Arched Red Top Roof Cap & Front Overhang Visor (x=2..15, y=3..9)
    c.rect(2, 5, 15, 9, ink[0])
    c.hline(3, 14, 3, ink[0])
    c.hline(3, 14, 4, ink[0])
    # Visible 3/4 bright-red top surface (y=4..7)
    c.hline(4, 13, 4, pnk[4])    # crisp top-left sky specular
    c.hline(3, 13, 5, red[5])
    c.hline(3, 13, 6, red[4])
    c.hline(3, 13, 7, red[3])
    c.vline(14, 5, 7, red[2])    # right roof bevel
    c.hline(3, 14, 8, red[2])    # front visor lip
    c.hline(4, 12, 9, red[1])    # visor underside shadow

    # Dual Korean Mail Slots (Left General / Right Express, y=10..12)
    c.rect(4, 10, 7, 12, wht[5])
    c.hline(5, 6, 11, ink[0])
    c.rect(9, 10, 12, 12, cwh[5])
    c.hline(9, 12, 10, blu[4])
    c.hline(10, 11, 11, ink[0])

    # Korea Post White/Gold Swallow Emblem ("우편") & Schedule Plate (y=14..20)
    c.px(7, 14, cha[7])
    c.hline(8, 10, 14, wht[6])
    c.px(6, 15, wht[6])
    c.px(8, 15, cha[6])
    # Collection schedule card
    c.rect(5, 17, 11, 20, wht[5])
    c.hline(6, 10, 18, kur[2])
    c.hline(6, 9, 19, blu[2])
    # Apocalypse grime / dried blood splatter near lower door seam
    c.px(10, 21, brk[1])
    c.px(11, 22, red[0])
    c.px(5, 22, kur[2])

    # --- Right: Rusted Abandoned Street Newspaper Box ("신문 가판대", x=16..29, y=7..28) ---
    c.rect(16, 7, 29, 27, ink[0])
    # 3/4 Slanted Sheet-Metal Top Hood with Heavy Rust Patches (y=8..11)
    c.hline(17, 28, 8, stl[4])
    c.hline(17, 28, 9, til[3])
    c.hline(17, 28, 10, til[2])
    # Orange-brown rust corrosion across top hood
    for rx, ry, rcol in (
        (18, 8, cha[4]), (19, 8, cha[5]), (20, 9, aka[4]),
        (25, 9, cha[4]), (26, 9, cha[5]), (27, 10, cha[3]),
    ):
        c.px(rx, ry, rcol)

    # Faded Blue Newspaper Header Strip ("서울일보", y=11..13)
    c.rect(17, 11, 28, 13, blu[2])
    c.hline(17, 28, 11, blu[3])
    for gx in (19, 21, 23, 25, 26):
        c.px(gx, 12, wht[5])
    c.px(27, 12, cha[4])         # rust bleed on sign corner

    # Upper Open Newspaper Display Bin Stuffed with Soggy Papers (y=14..20)
    c.rect(17, 14, 28, 20, ink[0])
    # Crooked yellowed newspaper stack inside bin
    c.rect(18, 15, 23, 19, crm[4])
    c.hline(19, 22, 16, kur[2])  # headline print
    c.rect(22, 15, 27, 19, yel[4])
    c.hline(23, 26, 16, blu[2])
    c.hline(23, 25, 18, kur[3])
    # Cracked plexiglass & wire retainer bar across front of bin (y=18..19)
    c.hline(17, 28, 19, stl[4])
    c.px(20, 18, gls[5])
    c.px(21, 17, gls[4])
    # One soggy newspaper corner drooping out over the wire bar
    c.rect(19, 19, 21, 21, kin[3])
    c.px(20, 20, kur[3])

    # Lower Dented Metal Cabinet & Rusted Skirt (y=21..27)
    for y in range(21, 27):
        for x in range(17, 29):
            c.px(x, y, stl[2] if x < 26 else stl[1])
    c.frame(18, 22, 25, 25, kur[2])
    # Rust streaks & tattered pink ad scrap
    c.vline(24, 21, 25, cha[3])
    c.px(24, 22, cha[5])
    c.px(18, 25, cha[4])
    c.rect(26, 22, 28, 24, pnk[3])
    # Angled metal legs at bottom corners
    c.rect(17, 26, 18, 28, ink[0])
    c.px(17, 27, stl[3])
    c.rect(27, 26, 28, 28, ink[0])
    c.px(27, 27, cha[3])

    # Loose Windblown Newspaper Page on Ground in Front (x=19..25, y=27..30)
    c.rect(19, 27, 25, 30, ink[0])
    c.rect(20, 28, 24, 29, kin[4])
    c.px(21, 28, kur[2])
    c.px(23, 29, kur[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-rd-phone — 32x48px (2x3, Class A)
# 유리 부스 낡은 공중전화기·수화기 덜렁 — Dimly lit green-trimmed phone booth
# with dangling handset and tattered flyers.
# ---------------------------------------------------------------------------
def make_rd_phone() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    til = R["tile"]
    grn = R["green"]
    mid = R["midori"]
    tea = R["teal"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    asp = R["asphalt"]

    # --- Grounded Base Contact Shadow & Threshold Platform (y=40..46) ---
    c.rect(4, 42, 27, 46, kur[0])
    c.rect(5, 43, 26, 45, ink[0])
    # Brushed steel floor platform & dark rubber interior mat
    c.rect(5, 40, 26, 43, ink[0])
    c.hline(6, 25, 40, asp[2])
    c.hline(6, 25, 41, stl[4])
    c.hline(6, 25, 42, stl[2])

    # --- Glass Booth Body & Moody Dim Interior (x=5..26, y=12..40) ---
    c.rect(5, 12, 26, 40, ink[0])
    # Dim eerie green-tinted ceiling night light washing down back wall
    for y in range(13, 40):
        for x in range(7, 25):
            if y <= 15:
                col = mid[5] if 11 <= x <= 20 else mid[3]
            elif y <= 20:
                col = mid[2] if 10 <= x <= 21 else gls[2]
            elif y <= 30:
                col = til[1] if 10 <= x <= 21 else gls[1]
            else:
                col = kur[1] if 10 <= x <= 21 else gls[0]
            c.px(x, y, col)
    # Overhead flickering fluorescent fixture strip at y=13
    c.hline(11, 18, 13, mid[7])
    c.px(19, 13, mid[3])  # dim flickering tube end

    # Inner 3/4 Back Corner Frame Mullions (x=9 and x=22)
    c.vline(9, 13, 39, stl[1])
    c.vline(22, 13, 39, stl[1])

    # --- Korean Stainless Card/Coin Payphone Unit Inside Booth (x=11..20, y=16..28) ---
    c.rect(11, 16, 20, 28, ink[0])
    c.hline(12, 19, 16, stl[5])  # 3/4 top housing shelf
    c.rect(12, 17, 19, 27, stl[3])
    c.vline(12, 17, 27, stl[4])
    c.vline(19, 17, 27, stl[2])
    # Empty silver handset hook cradle on left (handset is missing/dangling!)
    c.rect(12, 19, 13, 22, kur[1])
    c.px(12, 19, stl[6])
    # Glowing tiny green LCD readout + green card slot
    c.rect(14, 18, 18, 19, grn[1])
    c.hline(15, 17, 18, grn[5])
    c.hline(15, 17, 20, tea[4])
    # 3x3 metallic keypad grid
    for ky in (22, 23, 24):
        for kx in (15, 16, 17):
            c.px(kx, ky, cwh[5] if (kx + ky) % 2 == 0 else stl[2])
    # Coin return recess at bottom
    c.rect(15, 26, 17, 27, ink[0])
    c.hline(11, 20, 28, stl[4])  # stainless directory shelf lip

    # --- Dangling Handset on Coiled Cord ("수화기 덜렁", x=9..14, y=28..38) ---
    # Zig-zag armoured steel cord dropping from under left of payphone
    cord_pts = [(12, 29), (13, 30), (12, 31), (11, 32), (12, 33), (11, 34)]
    for cx, cy in cord_pts:
        c.px(cx, cy, stl[4])
        c.px(cx + 1, cy, ink[0])
    # Upside-down dark/green telephone receiver swinging mid-air (x=9..12, y=34..38)
    c.rect(9, 34, 12, 38, ink[0])
    c.px(10, 35, grn[3])         # earpiece cap
    c.px(11, 35, kur[3])
    c.px(10, 36, kur[3])         # handle grip
    c.px(10, 37, grn[2])         # mouthpiece cap
    c.px(11, 37, kur[2])

    # --- Left & Right Glass Side Panels, Mid-Rails & Cracked Lower Glass ---
    # Left glass sheen & stainless mid-bar
    c.line(7, 18, 8, 15, gls[4])
    c.hline(7, 9, 27, stl[3])
    # Right glass sheen, mid-bar & spiderweb crack on lower pane
    c.line(23, 17, 24, 15, gls[4])
    c.hline(22, 24, 27, stl[3])
    c.line(19, 34, 24, 30, gls[5])
    c.line(21, 33, 24, 37, gls[6])
    c.line(20, 33, 17, 37, gls[4])
    c.px(21, 33, wht[6])

    # Brushed Aluminum Front Corner Pillars (Left x=5..6, Right x=25..26)
    for y in range(12, 41):
        c.px(5, y, ink[0])
        c.px(6, y, stl[5] if y < 32 else stl[4])
        c.px(25, y, stl[3] if y < 32 else stl[2])
        c.px(26, y, ink[0])

    # --- Tattered Flyers Plastered on Glass & Frame ---
    # Pink loan flyer on left pillar/glass (x=6..9, y=21..25)
    c.rect(6, 21, 9, 25, pnk[3])
    c.hline(7, 8, 22, wht[5])
    c.px(7, 24, red[2])
    c.px(9, 25, gls[1])          # torn corner
    # Crooked yellow/red warning flyer on right glass (x=21..25, y=18..23)
    c.rect(21, 18, 24, 22, yel[4])
    c.hline(22, 23, 19, red[3])
    c.px(22, 21, kur[2])
    # Peeling wet white flyer near bottom right (x=22..25, y=35..39)
    c.rect(22, 35, 24, 38, crm[3])
    c.px(23, 36, kur[2])
    c.px(22, 38, ink[0])

    # --- 3/4 Green-Trimmed Korean Phone Booth Roof Canopy (x=4..27, y=2..12) ---
    c.rect(4, 4, 27, 12, ink[0])
    c.hline(6, 25, 2, ink[0])
    c.hline(5, 26, 3, ink[0])
    # Visible 3/4 domed green roof top plane (y=3..7)
    c.hline(6, 25, 3, grn[4])
    c.hline(7, 16, 3, grn[5])    # top-left overcast highlight
    c.hline(5, 26, 4, grn[3])
    c.hline(5, 26, 5, grn[3])
    c.hline(5, 26, 6, grn[2])
    c.hline(5, 26, 7, grn[1])
    # Weathering rust/soot spots on roof
    c.px(19, 4, mid[3])
    c.px(22, 5, cha[2])
    c.px(9, 6, mid[2])

    # Front Backlit "공중전화" Header Sign Box (x=5..26, y=8..11)
    c.rect(5, 8, 26, 11, grn[2])
    # Left-center lit half + dim flickering right end
    c.rect(7, 9, 19, 10, cwh[5])
    c.rect(20, 9, 24, 10, mid[3])
    # Green pixel Hangul lettering ("공중전화")
    for gx in (9, 11, 14, 16, 18, 21, 23):
        c.px(gx, 9, grn[1])
        c.px(gx, 10, tea[2] if gx < 20 else mid[1])
    c.hline(4, 27, 12, ink[0])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-rd-guard — 48x16px (3x1, Class A)
# 찌그러진 도로 철제 가드레일·반사판 — Dented galvanized highway guardrail
# beam with red-and-white reflector plates.
# ---------------------------------------------------------------------------
def make_rd_guard() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    brk = R["brick"]
    cha = R["cha"]
    aka = R["aka"]
    asp = R["asphalt"]

    # --- Grounded Contact Shadow Strip & Post Footings (y=12..15, x=2..45) ---
    c.hline(3, 44, 13, kur[0])
    c.hline(4, 43, 14, asp[0])
    for px0 in (7, 23, 37):
        dy = -1 if px0 == 23 else 0
        # Grounded post shadow & asphalt sleeve
        c.rect(px0 - 1, 12 + dy, px0 + 4, 14, kur[0])
        c.rect(px0, 10 + dy, px0 + 3, 13 + dy, ink[0])
        c.vline(px0 + 1, 10 + dy, 12 + dy, stl[4])
        c.vline(px0 + 2, 10 + dy, 12 + dy, stl[2])
        c.hline(px0, px0 + 3, 14, ink[0])

    # --- Three Galvanized Steel Post 3/4 Top Caps Protruding Above Beam (y=1..4) ---
    for px0 in (7, 23, 37):
        top_y = 0 if px0 == 23 else 1  # middle post shoved 1px back by crash!
        c.rect(px0, top_y, px0 + 3, top_y + 2, ink[0])
        c.hline(px0 + 1, px0 + 2, top_y + 1, stl[6])

    # --- Corrugated Galvanized W-Beam with Collision Dent (x=1..46) ---
    # Dent deflection profile: pushed backward (upward in 3/4 space) across x=22..34
    def dent_dy(x: int) -> int:
        if 26 <= x <= 31:
            return -2
        if 23 <= x <= 34:
            return -1
        return 0

    # Left & Right Rounded Fishtail End-Buffer Wings (x=1..4 and x=43..46)
    for x in (1, 46):
        c.vline(x, 5, 9, ink[0])
    for x in (2, 45):
        c.vline(x, 4, 10, ink[0])
        c.px(x, 5, stl[5])
        c.px(x, 6, stl[4])
        c.px(x, 7, stl[2])
        c.px(x, 8, stl[4])
        c.px(x, 9, stl[2])
    for x in (3, 44):
        c.vline(x, 3, 11, ink[0])
        c.px(x, 4, stl[6])
        c.px(x, 5, stl[5])
        c.px(x, 6, stl[3])
        c.px(x, 7, stl[1])
        c.px(x, 8, stl[4])
        c.px(x, 9, stl[3])
        c.px(x, 10, stl[1])

    # Main Corrugated W-Beam Span (x=4..43)
    for x in range(4, 44):
        dy = dent_dy(x)
        y0 = 3 + dy
        c.px(x, y0, ink[0])          # top-back outline
        c.px(x, y0 + 1, cwh[4] if dy == 0 else stl[5])  # visible 3/4 top rolled horizontal lip
        c.px(x, y0 + 2, stl[5])      # upper convex W-wave crest
        c.px(x, y0 + 3, stl[3])      # upper wave slope
        c.px(x, y0 + 4, stl[1])      # central recessed W-channel shadow
        c.px(x, y0 + 5, stl[4])      # lower convex W-wave crest
        c.px(x, y0 + 6, stl[2])      # lower wave underside
        c.px(x, y0 + 7, ink[0])      # crisp bottom beam outline

    # Vertical buckle creases, scraped metal, rust & dark crash blood in dent zone (x=24..33)
    c.vline(26, 2, 7, kur[2])
    c.vline(29, 2, 7, ink[1])
    c.px(27, 3, stl[6])
    c.px(28, 5, cha[4])
    c.px(29, 5, aka[4])
    c.px(30, 4, cha[5])
    c.px(31, 6, cha[3])
    # Dried crimson impact smear on lower dented ridge
    c.px(27, 6, brk[2])
    c.px(28, 6, red[1])
    c.px(32, 7, brk[1])

    # Splice seam & bolt dots at x=16
    c.vline(16, 4, 9, stl[2])
    c.px(15, 7, stl[5])
    c.px(17, 7, stl[5])

    # --- Red-and-White Guardrail Reflector Plates ("반사판") ---
    reflectors = [
        (8, 6),    # left intact reflector
        (22, 5),   # center tilted reflector at dent edge
        (38, 6),   # right intact reflector
    ]
    for rx, ry in reflectors:
        c.rect(rx, ry, rx + 3, ry + 2, ink[0])
        c.px(rx + 1, ry + 1, red[4])
        c.px(rx + 2, ry + 1, wht[6])
        c.px(rx + 1, ry, red[3])
        c.px(rx + 2, ry, cwh[5])

    # Tiny broken red reflector shard on asphalt below dent
    c.px(29, 13, red[3])
    c.px(30, 13, wht[5])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-rd-sign — 32x48px (2x3, Class A)
# 도로명·방면 파란 표지판 기둥 — Blue Korean highway directional signpost
# leaning slightly with rust streaks.
# ---------------------------------------------------------------------------
def make_rd_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    cha = R["cha"]
    aka = R["aka"]
    wht = R["white"]
    cwh = R["coolwhite"]
    mos = R["moss"]

    # --- Grounded Base Contact Shadow & Concrete Footing (y=40..46) ---
    c.ellipse(15.0, 44.0, 7.8, 2.5, kur[0])
    c.ellipse(14.5, 44.0, 5.8, 1.8, ink[0])
    c.rect(10, 40, 19, 44, ink[0])
    c.hline(11, 18, 40, con[5])  # 3/4 top concrete collar bevel
    c.hline(11, 18, 41, con[3])
    c.hline(11, 18, 42, con[2])
    c.px(12, 41, stl[5])         # anchor bolt
    c.px(17, 41, stl[4])
    c.px(18, 42, mos[3])         # roadside weed/moss
    c.px(17, 43, mos[2])

    # --- Slightly Leaning Galvanized Steel Signpost (y=2..40) ---
    for y in range(2, 41):
        # Pole leans slightly clockwise: x=13..16 at base -> x=15..18 near top
        px0 = 13 if y >= 28 else (14 if y >= 15 else 15)
        c.px(px0, y, ink[0])
        c.px(px0 + 1, y, stl[5])
        c.px(px0 + 2, y, stl[3])
        c.px(px0 + 3, y, ink[0])
    # 3/4 Steel pole cap at top (x=15..18, y=2..3)
    c.hline(15, 18, 2, ink[0])
    c.hline(16, 17, 3, stl[6])
    # Rust drip down lower pole below chevron sign
    c.vline(15, 30, 35, cha[3])
    c.px(15, 31, cha[4])

    # --- Main Leaning Blue Korean Directional Road Signboard (x=3..28, y=4..21) ---
    # Left half sits at y=4..19, right half steps 1px lower (y=5..20) for visible lean!
    for x in range(3, 29):
        dy = 0 if x < 16 else 1
        y_top = 4 + dy
        y_bot = 19 + dy
        c.px(x, y_top, ink[0])
        c.px(x, y_top + 1, stl[5])   # visible 3/4 top aluminum sign frame edge
        c.px(x, y_bot, ink[0])
        if x in (3, 28):
            c.vline(x, y_top, y_bot, ink[0])
        elif x in (4, 27):
            c.vline(x, y_top + 2, y_bot - 1, wht[5])  # white outer sign border
        else:
            c.px(x, y_top + 2, wht[6])                # white top inner border
            c.px(x, y_bot - 1, cwh[4])                # white bottom inner border
            for y in range(y_top + 3, y_bot - 1):
                shade = blu[3] if (x + y) < 28 else (blu[2] if x < 23 else blu[1])
                c.px(x, y, shade)

    # White Directional Trunk & Right-Turn Fork Arrows (x=7..14, y=8..17)
    c.vline(8, 8, 17, wht[6])
    c.vline(9, 8, 17, wht[6])
    c.hline(7, 10, 9, wht[6])    # straight-ahead arrowhead
    c.hline(10, 13, 13, wht[6])  # right branch arrow
    c.px(13, 12, wht[6])
    c.px(14, 13, wht[6])
    c.px(13, 14, wht[5])

    # Green Korean National/City Route Shield Badge (x=12..15, y=8..10)
    c.rect(12, 8, 15, 10, grn[3])
    c.px(13, 9, wht[6])
    c.px(14, 9, grn[4])

    # White Hangul Destination Text Pixel Blocks (right side of blue board)
    for gx in (17, 19, 20, 22, 24):
        c.px(gx, 9, wht[6])
        c.px(gx, 10, cwh[5])
    for gx in (17, 18, 20, 22, 23, 25):
        c.px(gx, 14, wht[5])
        c.px(gx, 15, cwh[4])

    # Rust Streaks Bleeding from Top Mounting Bolts & Scratch Across Lower Right
    c.px(10, 6, cha[5])
    c.vline(10, 7, 11, cha[4])
    c.px(10, 12, cha[3])

    c.px(22, 7, aka[4])
    c.vline(22, 8, 13, cha[4])
    c.px(23, 11, cha[3])
    # Diagonal scrape/dent near lower-right corner
    c.line(23, 18, 26, 16, stl[4])
    c.px(24, 18, kur[2])

    # --- Secondary Korean Blue Street-Name Chevron Plate ("도로명판", x=7..26, y=23..29) ---
    # Steel pole collar bracket
    c.rect(13, 23, 17, 30, ink[0])
    c.vline(14, 24, 29, stl[4])
    # Pointed blue street-name blade pointing right
    c.rect(7, 24, 23, 29, ink[0])
    c.hline(8, 23, 24, stl[5])   # 3/4 top silver trim
    c.rect(8, 25, 23, 28, nav[3])
    c.hline(8, 23, 25, blu[3])
    # Chevron right point (x=24..26, y=25..28)
    c.vline(24, 25, 28, ink[0])
    c.vline(24, 26, 27, wht[6])
    c.vline(25, 26, 27, ink[0])
    # White street name pixel glyphs ("버들로 42")
    for sx in (9, 11, 13, 16, 18, 20, 22):
        c.px(sx, 26, wht[6])
        c.px(sx, 27, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-rd-cone — 32x32px (2x2, Class A)
# 도로 통제 라바콘·점멸 안전 삼각대 — Cluster of scuffed orange traffic cones
# beside a glowing reflective warning triangle.
# ---------------------------------------------------------------------------
def make_rd_cone() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    soi = R["soil"]
    brk = R["brick"]

    # --- 1. Back-Right Knocked-Over Traffic Cone Lying on Side (x=15..28, y=6..15) ---
    c.ellipse(21.5, 13.5, 6.8, 2.2, kur[0])
    # Tilted vertical black rubber base on left end (x=15..19, y=6..15)
    c.rect(15, 7, 19, 14, ink[0])
    c.hline(16, 18, 6, ink[0])
    c.hline(16, 18, 15, ink[0])
    c.rect(16, 7, 18, 14, kur[2])
    c.vline(16, 8, 13, kur[3])
    c.rect(16, 10, 17, 12, ink[0])  # dark hollow underside of tipped cone!
    # Horizontal tapered orange cone barrel pointing right (x=19..28, y=8..13)
    for x in range(19, 29):
        half_h = 2 if x <= 22 else (1 if x <= 26 else 0)
        cy = 11
        c.px(x, cy - half_h - 1, ink[0])
        c.px(x, cy + half_h + 1, ink[0])
        is_band = 21 <= x <= 23
        for y in range(cy - half_h, cy + half_h + 1):
            if is_band:
                col = wht[6] if y <= cy else cwh[3]
            else:
                col = aka[6] if y < cy else (aka[5] if y == cy else mpl[3])
            c.px(x, y, col)
    c.px(29, 11, ink[0])

    # --- 2. Back-Left Standing Tall Orange Cone ("라바콘 1", x=2..13, y=4..23) ---
    c.ellipse(7.5, 21.8, 6.0, 2.2, kur[0])
    # 3/4 weighted black rubber base pad (x=2..13, y=19..23)
    c.rect(2, 20, 13, 22, ink[0])
    c.hline(4, 11, 19, ink[0])
    c.hline(4, 11, 23, ink[0])
    c.rect(3, 20, 12, 21, kur[3])
    c.hline(4, 11, 22, kur[1])
    # Tapered orange cone body (y=4..20, center cx=7.5)
    for y in range(4, 21):
        hw = 1 + (y - 4) * 3 // 14  # half-width grows from 1 to 4
        x0 = 7 - hw
        x1 = 8 + hw
        c.px(x0, y, ink[0])
        c.px(x1, y, ink[0])
        is_band = (8 <= y <= 10) or (14 <= y <= 15)
        for x in range(x0 + 1, x1):
            if y == 4:
                col = ink[0]
            elif y == 5:
                col = aka[6]     # 3/4 top rim ring
            elif is_band:
                col = wht[6] if x <= 7 else (cwh[4] if x <= 9 else cwh[2])
            else:
                col = aka[6] if x <= 7 else (aka[5] if x <= 8 else mpl[4])
            c.px(x, y, col)
    # Black tire scuff mark on cone 1
    c.px(6, 15, kur[2])
    c.px(7, 16, kur[1])

    # --- 3. Front-Left Standing Scuffed Cone ("라바콘 2", x=6..17, y=10..29) ---
    c.ellipse(11.5, 28.0, 6.2, 2.2, ink[0])
    # 3/4 black rubber base pad (x=6..17, y=25..29)
    c.rect(6, 26, 17, 28, ink[0])
    c.hline(8, 15, 25, ink[0])
    c.hline(8, 15, 29, ink[0])
    c.rect(7, 26, 16, 27, kur[3])
    c.hline(8, 15, 28, kur[1])
    c.px(15, 27, soi[3])         # dried mud scuff on rubber foot
    # Tapered orange cone body (y=10..26, center cx=11.5)
    for y in range(10, 27):
        hw = 1 + (y - 10) * 3 // 14
        x0 = 11 - hw
        x1 = 12 + hw
        c.px(x0, y, ink[0])
        c.px(x1, y, ink[0])
        is_band = (14 <= y <= 16) or (20 <= y <= 21)
        for x in range(x0 + 1, x1):
            if y == 10:
                col = ink[0]
            elif y == 11:
                col = aka[6]
            elif is_band:
                col = wht[6] if x <= 11 else (cwh[4] if x <= 13 else cwh[2])
            else:
                col = aka[6] if x <= 11 else (mpl[5] if x <= 12 else red[2])
            c.px(x, y, col)
    # Torn reflective band chip + dark blood/grime spatter
    c.px(13, 20, mpl[4])
    c.px(11, 22, kur[2])
    c.px(12, 23, brk[2])

    # --- 4. Front-Right Glowing Reflective Warning Triangle ("안전 삼각대", x=16..30, y=13..29) ---
    c.ellipse(23.0, 28.2, 7.0, 2.0, ink[0])
    # Heavy dark folding cross-foot legs (x=16..30, y=26..29)
    c.rect(16, 27, 30, 28, ink[0])
    c.hline(17, 29, 27, kur[3])
    c.px(18, 28, stl[3])
    c.px(28, 28, stl[3])
    c.px(23, 27, stl[4])

    # Upright A-Frame Reflective Triangle (apex x=23, y=15 -> base x=17..29, y=27)
    for y in range(15, 27):
        span = (y - 15) // 2 + 1
        lx = 23 - span
        rx = 23 + span
        c.px(lx - 1, y, ink[0])
        c.px(rx + 1, y, ink[0])
        c.px(rx + 2, y, red[1])  # 3/4 right-side physical stand thickness
        for x in range(lx, rx + 1):
            # Outer reflective red-orange border vs glowing amber-yellow core
            if y <= 17 or y == 26 or x <= lx + 1 or x >= rx - 1:
                col = aka[6] if x < 23 else red[4]
                if (x + y) % 4 == 0:
                    col = red[5]
            else:
                col = yel[5] if x <= 23 else cha[7]
            c.px(x, y, col)
    c.hline(17, 29, 26, red[4])
    c.hline(18, 28, 25, aka[6])
    # Crisp dark "!" hazard exclamation mark inside glowing amber triangle
    c.vline(23, 19, 22, ink[0])
    c.px(23, 24, ink[0])

    # Blinking Bright Amber LED Beacon Clipped to Triangle Apex (x=22..24, y=13..15)
    c.rect(22, 13, 24, 15, red[3])
    c.px(23, 13, cha[7])
    c.px(23, 14, wht[6])         # hot strobe flash core
    c.px(22, 14, yel[5])
    c.px(24, 14, cha[6])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-rd-xwalk — 64x32px (4x2, Class C, decal)
# 벗겨진 횡단보도 흰색 줄무늬(바닥) — Walkable weathered dark asphalt painted
# with scuffed white crosswalk stripes.
# ---------------------------------------------------------------------------
def make_rd_xwalk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    lan = R["lane"]
    wht = R["white"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    gls = R["glass"]
    nav = R["navy"]
    brk = R["brick"]
    red = R["red"]
    cha = R["cha"]
    kur = R["kuro"]

    # --- Flat Walkable Weathered Asphalt Patch (Organic Cutout Edges, No Drop Shadow) ---
    for y in range(1, 31):
        # Organic ragged left/right margins so decal blends seamlessly onto dark roads
        margin_l = 1 + ((y * 7 + 3) % 3)
        margin_r = 62 - ((y * 5 + 1) % 3)
        for x in range(margin_l, margin_r + 1):
            if y == 1 and (x * 3 + 2) % 4 == 0:
                continue
            if y == 30 and (x * 5 + 1) % 4 == 0:
                continue
            # Subtle mottled asphalt & aggregate grain
            h = (x * 17 + y * 31 + (x ^ y) * 7) % 19
            if x in (margin_l, margin_r) or y in (1, 30):
                col = tar[0]
            elif h < 4:
                col = asp[1]
            elif h < 11:
                col = tar[1]
            elif h < 16:
                col = asp[2]
            elif h < 18:
                col = tar[2]
            else:
                col = tar[3]     # mineral aggregate speckle
            c.px(x, y, col)

    # Longitudinal dark vehicle tire-wear ruts across roadway (y=9..12 and y=19..22)
    for y in (10, 11, 20, 21):
        for x in range(3, 61):
            if c.get_alpha(x, y) == 255 and (x + y) % 3 != 0:
                c.px(x, y, asp[0] if (x + y) % 5 == 0 else asp[1])

    # --- Five Bold Korean White Zebra Crosswalk Bars (Vertical-Spanning Across 64x32) ---
    # Bars at x=5..12, 17..24, 29..36, 41..48, 52..59 (y=4..27)
    bars = [(5, 12), (17, 24), (29, 36), (41, 48), (52, 59)]
    for b_idx, (bx0, bx1) in enumerate(bars):
        for y in range(4, 28):
            for x in range(bx0, bx1 + 1):
                # Chipped & eroded thermoplastic paint cutouts at ends and random chips
                chip = (x * 13 + y * 23 + b_idx * 11) % 29
                if y in (4, 27) and chip < 12:
                    continue
                if y in (5, 26) and chip < 6:
                    continue
                if chip == 0:
                    continue  # interior chipped paint pit showing dark asphalt

                # Tire-skid scuff tracks across y=10..12 and y=20..22
                in_rut = (10 <= y <= 12) or (20 <= y <= 22)
                is_edge = x in (bx0, bx1) or y in (4, 27)

                if in_rut:
                    if (x * 3 + y) % 4 == 0:
                        col = tar[2]     # heavy rubber skid scuff
                    elif (x + y) % 2 == 0:
                        col = lan[2]
                    else:
                        col = cwh[1]
                elif is_edge:
                    col = lan[4] if (x + y) % 2 == 0 else cwh[2]
                else:
                    # Crisp bright weathered white thermoplastic center
                    v = (x * 7 + y * 11) % 7
                    if v <= 2:
                        col = cwh[4]
                    elif v <= 4:
                        col = wht[4]
                    elif v == 5:
                        col = kin[4]
                    else:
                        col = wht[5]
                c.px(x, y, col)

    # --- Branching Tar-Sealed Asphalt Cracks Splitting Through Paint & Road ---
    c.line(9, 6, 15, 14, asp[0])
    c.line(15, 14, 22, 18, ink[0])
    c.line(15, 14, 12, 23, asp[0])

    c.line(38, 7, 44, 15, ink[0])
    c.line(44, 15, 51, 19, asp[0])
    c.line(44, 15, 46, 25, asp[0])

    # --- Shallow Night Rainwater Puddle Glint over Lower-Right Bar 4 (x=42..51, y=21..27) ---
    c.ellipse(46.5, 24.0, 4.8, 2.6, nav[0])
    c.ellipse(46.5, 24.0, 3.7, 1.9, gls[1])
    c.hline(45, 48, 23, gls[3])
    c.px(46, 23, gls[5])         # pale night sky glint on wet puddle

    # --- K-Occult Apocalypse Traces: Faded Dried Blood Drag Smear & Caution Tape Scrap ---
    c.line(20, 15, 27, 17, brk[2])
    c.line(21, 16, 31, 17, brk[1])
    c.px(22, 16, red[1])
    c.px(25, 16, red[0])
    c.px(30, 18, brk[2])

    # Sodden yellow-and-black hazard tape scrap stuck flat between bars 1 and 2
    c.hline(13, 16, 25, cha[6])
    c.px(14, 25, kur[1])
    c.px(16, 26, cha[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-rd-bus", 4, 3, "Class A", make_rd_bus),
    ("oz-w03-rd-traf", 2, 4, "Class A", make_rd_traf),
    ("oz-w03-rd-lamp", 1, 4, "Class A", make_rd_lamp),
    ("oz-w03-rd-hyd", 1, 2, "Class A", make_rd_hyd),
    ("oz-w03-rd-mail", 2, 2, "Class A", make_rd_mail),
    ("oz-w03-rd-phone", 2, 3, "Class A", make_rd_phone),
    ("oz-w03-rd-guard", 3, 1, "Class A", make_rd_guard),
    ("oz-w03-rd-sign", 2, 3, "Class A", make_rd_sign),
    ("oz-w03-rd-cone", 2, 2, "Class A", make_rd_cone),
    ("oz-w03-rd-xwalk", 4, 2, "Class C (decal)", make_rd_xwalk),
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
    cell_w, cell_h = 320, 360
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b04 Korean Road Furniture (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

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
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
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
