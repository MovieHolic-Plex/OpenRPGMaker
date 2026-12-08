#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c04_b05
(사우나·찜질방·목욕탕 기물 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c04-sauna-stove-rocks (2x2 = 32x32, Class A)
# Finnish electric sauna heater heaped with glowing hot volcanic stones & steam
# ---------------------------------------------------------------------------
def draw_sauna_stove_rocks() -> Path:
    c = Canvas(2, 2)

    # Bottom-right opaque ground shadow
    c.rect(7, 29, 28, 30, C("ink", 0))
    c.hline(8, 27, 31, C("ink", 0))

    # Sturdy steel mounting feet
    c.rect(7, 27, 10, 30, C("kuro", 0))
    c.rect(8, 27, 9, 29, C("kuro", 3))
    c.rect(21, 27, 24, 30, C("kuro", 0))
    c.rect(22, 27, 23, 29, C("kuro", 2))

    # Main matte-black electric heater body (x=5..26, y=8..27)
    c.box(5, 9, 26, 27, C("kuro", 0), C("kuro", 2))
    # Left lit bevel & right shadow on vertical matte-black housing
    c.rect(6, 16, 8, 26, C("kuro", 3))
    c.vline(6, 16, 26, C("kuro", 4))
    c.rect(22, 16, 25, 26, C("kuro", 1))

    # Protective warm cedar safety guard collar framing the 3/4 top pit (y=7..16)
    # Back cedar guard rail
    c.hline(4, 27, 7, C("cedar", 0))
    c.hline(5, 26, 8, C("cedar", 5))
    # Left & right 3/4 guard arms (strictly vertical outer edges!)
    c.rect(3, 8, 5, 16, C("cedar", 0))
    c.vline(4, 8, 15, C("cedar", 5))
    c.rect(26, 8, 28, 16, C("cedar", 0))
    c.vline(27, 8, 15, C("cedar", 3))
    # Front cedar safety bar across y=15..16 + overhang shadow at y=17
    c.hline(4, 27, 15, C("cedar", 6))
    c.hline(4, 27, 16, C("cedar", 3))
    c.hline(3, 28, 17, C("kuro", 0))
    # Steel corner brackets holding the cedar guard rail
    for bx in (5, 26):
        c.set(bx, 15, C("steel", 5))
        c.set(bx, 16, C("steel", 3))

    # Deep Class-A 3/4 rock basket top plane (x=6..25, y=8..14, heaped to y=6)
    c.rect(6, 8, 25, 14, C("maple", 1))
    # Glowing red-hot electric coil bed underneath volcanic rocks
    for gx, gy, col in [
        (8, 11, C("orange", 4)), (9, 12, C("yellow", 4)), (10, 12, C("red", 4)),
        (13, 10, C("orange", 4)), (14, 11, C("yellow", 5)), (15, 11, C("orange", 3)),
        (17, 13, C("orange", 4)), (18, 12, C("yellow", 4)), (19, 10, C("red", 4)),
        (21, 12, C("orange", 4)), (22, 11, C("red", 4)), (11, 13, C("orange", 3)),
        (15, 13, C("red", 4)), (20, 13, C("orange", 3)), (12, 9, C("red", 3)),
    ]:
        c.set(gx, gy, col)

    # Heaped dark volcanic basalt stones (distinct 2-4px lumpy stone clusters)
    rocks = [
        # back row heaped stones (peaking at y=6..7)
        (7, 7, 3, 2), (11, 6, 3, 3), (15, 6, 4, 3), (20, 7, 3, 2), (23, 8, 2, 2),
        # mid row stones
        (6, 9, 3, 3), (10, 9, 3, 2), (15, 9, 3, 2), (19, 8, 3, 2), (22, 9, 3, 3),
        # front row stones
        (7, 12, 2, 2), (11, 11, 3, 2), (15, 11, 2, 2), (19, 11, 2, 2), (23, 12, 2, 2),
        (9, 13, 2, 2), (13, 13, 2, 2), (17, 13, 2, 1), (21, 13, 2, 2),
    ]
    for rx, ry, rw, rh in rocks:
        for dy in range(rh):
            for dx in range(rw):
                if dx == 0 and dy == 0:
                    col = C("asphalt", 4)
                elif dx < rw - 1 and dy == 0:
                    col = C("asphalt", 3)
                elif dx == rw - 1 and dy == rh - 1:
                    col = C("kuro", 0)
                else:
                    col = C("asphalt", 1)
                c.set(rx + dx, ry + dy, col)

    # Re-punch brightest magma ember crevices so heat glows unmistakably between rocks
    embers = [
        (10, 11, C("yellow", 4)), (14, 10, C("yellow", 5)), (14, 11, C("orange", 4)),
        (18, 10, C("orange", 4)), (18, 12, C("yellow", 4)), (21, 11, C("orange", 4)),
        (9, 12, C("orange", 3)), (13, 12, C("red", 4)), (17, 12, C("orange", 4)),
        (10, 8, C("red", 4)), (14, 8, C("orange", 3)), (19, 10, C("red", 4)),
    ]
    for ex, ey, ecol in embers:
        c.set(ex, ey, ecol)

    # Front vertical grille vent slots glowing with inner heating elements
    for vy in (19, 21):
        for vx in range(8, 24):
            if vx % 4 == 3:
                c.set(vx, vy, C("kuro", 2))
            else:
                glow = C("orange", 3) if 11 <= vx <= 19 else C("red", 3)
                c.set(vx, vy, glow)
        c.hline(8, 23, vy + 1, C("kuro", 0))

    # Lower recessed control panel with dual knobs & glowing indicator LED
    c.rect(8, 23, 23, 26, C("kuro", 1))
    c.hline(8, 23, 23, C("kuro", 0))
    # Two brushed-steel rotary dials
    for kx in (10, 14):
        c.rect(kx, 24, kx + 1, 25, C("steel", 4))
        c.set(kx, 24, C("steel", 6))
    # Red heat indicator LED
    c.set(21, 24, C("orange", 5))
    c.set(21, 25, C("red", 4))

    # Crisp opaque white steam wisps curling upward above the hot stones (y=0..6)
    steam_pixels = [
        # left wisp
        (9, 5, C("coolwhite", 4)), (8, 4, C("white", 5)), (9, 3, C("white", 6)),
        (10, 2, C("coolwhite", 5)), (9, 1, C("coolwhite", 4)),
        # center wisp
        (15, 5, C("white", 5)), (16, 4, C("white", 6)), (15, 3, C("white", 6)),
        (14, 2, C("white", 5)), (15, 1, C("coolwhite", 5)), (16, 0, C("coolwhite", 4)),
        # right wisp
        (21, 6, C("coolwhite", 4)), (22, 5, C("white", 5)), (21, 4, C("white", 6)),
        (20, 3, C("coolwhite", 5)), (21, 2, C("coolwhite", 4)),
    ]
    for sx, sy, scol in steam_pixels:
        c.set(sx, sy, scol)

    return c.save("mo2k-c04-sauna-stove-rocks")


# ---------------------------------------------------------------------------
# 2. mo2k-c04-sauna-bench-2tier (3x2 = 48x32, Class A)
# Warm slatted cedar 2-tier dry sauna stepped wooden bench with under-step glow
# ---------------------------------------------------------------------------
def draw_sauna_bench_2tier() -> Path:
    c = Canvas(3, 2)

    # Bottom-right opaque ground shadow
    c.rect(2, 30, 47, 30, C("ink", 0))
    c.vline(47, 16, 30, C("ink", 0))

    # Outer frame bounds x=1..46 (strictly vertical sides, 0 trapezoid!)
    # --- UPPER TIER (back bench: top plane y=2..9 [8px deep], apron y=10..12) ---
    c.box(1, 2, 46, 12, C("cedar", 0), C("cedar", 5))

    # Slatted cedar top surface of upper tier (y=3..9)
    # 3 horizontal plank slats + 1px slat grooves + bright front bullnose lip
    c.rect(2, 3, 45, 4, C("cedar", 5))
    c.hline(2, 45, 5, C("cedar", 2))   # slat gap 1
    c.rect(2, 6, 45, 7, C("cedar", 5))
    c.hline(2, 45, 8, C("cedar", 2))   # slat gap 2
    c.hline(2, 45, 9, C("cedar", 6))   # bright front bullnose lip

    # Subtle wood grain & plank joints on upper slats
    for gx in (10, 23, 35):
        c.set(gx, 3, C("cedar", 3))
        c.set(gx, 4, C("cedar", 3))
    for gx in (16, 29, 41):
        c.set(gx, 6, C("cedar", 3))
        c.set(gx, 7, C("cedar", 3))
    for wx in (5, 13, 19, 27, 43):
        c.set(wx, 3, C("cedar", 6))
        c.set(wx + 1, 6, C("cedar", 4))

    # Upper tier front fascia apron (y=10..12)
    c.hline(2, 45, 10, C("cedar", 3))
    c.hline(2, 45, 11, C("cedar", 2))
    c.hline(2, 45, 12, C("cedar", 1))

    # Neatly folded white spa sauna towel with blue stripe on right side of upper bench
    c.box(32, 3, 42, 8, C("coolwhite", 1), C("white", 5))
    c.hline(33, 41, 4, C("white", 6))
    c.hline(33, 41, 5, C("blue", 4))
    c.hline(33, 41, 6, C("white", 6))
    c.hline(33, 41, 7, C("coolwhite", 3))

    # --- WARM UNDER-STEP LED GLOW (y=13..15) ---
    c.vline(1, 13, 15, C("cedar", 0))
    c.vline(46, 13, 15, C("cedar", 0))
    c.hline(2, 45, 13, C("orange", 3))
    c.hline(4, 43, 13, C("yellow", 5))
    c.hline(2, 45, 14, C("orange", 4))
    c.hline(6, 41, 14, C("yellow", 4))
    # Subtle recessed riser support brackets breaking up the LED cove naturally
    for bx in (2, 3, 23, 24, 44, 45):
        c.set(bx, 13, C("cedar", 2))
        c.set(bx, 14, C("orange", 3))

    # --- LOWER TIER (front step bench: top plane y=15..21 [7px deep], skirt/legs y=22..29) ---
    c.vline(1, 15, 29, C("cedar", 0))
    c.vline(46, 15, 29, C("cedar", 0))

    # Back of lower tier bathed in golden under-step light
    c.hline(2, 45, 15, C("cedar", 6))
    for lx in range(5, 43):
        if lx not in (23, 24) and lx % 3 != 0:
            c.set(lx, 15, C("yellow", 4))
    c.hline(2, 45, 16, C("cedar", 5))
    c.hline(6, 41, 16, C("cedar", 6))
    c.hline(2, 45, 17, C("cedar", 2))   # slat gap 1
    c.rect(2, 18, 45, 19, C("cedar", 5))
    c.hline(2, 45, 20, C("cedar", 2))   # slat gap 2
    c.hline(2, 45, 21, C("cedar", 6))   # crisp front bullnose edge

    # Plank seams & warm grain on lower bench
    for gx in (12, 25, 38):
        c.set(gx, 18, C("cedar", 3))
        c.set(gx, 19, C("cedar", 3))
    for wx in (6, 18, 30, 41):
        c.set(wx, 18, C("cedar", 6))
        c.set(wx + 1, 19, C("cedar", 4))

    # Lower front apron rail (y=22..23)
    c.hline(2, 45, 22, C("cedar", 3))
    c.hline(2, 45, 23, C("cedar", 1))

    # Recessed slatted skirt & 3 sturdy cedar support legs (y=24..29)
    c.rect(2, 24, 45, 29, C("darkwood", 1))
    # Warm vertical cedar skirt slats under bench with faint warm inner glow
    for sx in range(6, 42, 3):
        if 22 <= sx <= 25:
            continue
        c.vline(sx, 24, 28, C("cedar", 3))
        c.vline(sx + 1, 24, 28, C("cedar", 2))
        c.set(sx, 24, C("orange", 2))
    c.hline(6, 41, 29, C("ink", 0))

    # Left, center, and right solid cedar post legs reaching floor y=29
    for lx0, lx1 in [(1, 5), (22, 25), (42, 46)]:
        c.box(lx0, 23, lx1, 29, C("cedar", 0), C("cedar", 3))
        c.vline(lx0 + 1, 24, 28, C("cedar", 5))

    return c.save("mo2k-c04-sauna-bench-2tier")


# ---------------------------------------------------------------------------
# 3. mo2k-c04-sauna-bucket-ladle (1x1 = 16x16, Class A)
# Classic banded cedar sauna water bucket with long wooden ladle & hourglass
# ---------------------------------------------------------------------------
def draw_sauna_bucket_ladle() -> Path:
    c = Canvas(1, 1)

    # Ground shadow
    c.hline(2, 14, 14, C("ink", 0))
    c.hline(3, 14, 15, C("ink", 0))

    # --- Banded cedar water bucket (x=1..10, y=4..14) ---
    # Class-A 5px elliptical top opening (y=4..8)
    c.hline(3, 8, 4, C("cedar", 0))
    c.hline(2, 9, 5, C("cedar", 0))
    c.hline(1, 10, 6, C("cedar", 0))
    c.hline(2, 9, 7, C("cedar", 0))
    c.hline(3, 8, 8, C("cedar", 0))

    # Cedar wooden rim highlight inside top ellipse
    c.hline(3, 8, 5, C("cedar", 6))
    c.set(2, 6, C("cedar", 6))
    c.set(9, 6, C("cedar", 4))
    c.hline(3, 8, 7, C("cedar", 5))

    # Clear sparkling sauna water inside bucket ellipse
    c.hline(3, 8, 6, C("glass", 4))
    c.set(4, 6, C("glass", 6))
    c.set(5, 6, C("white", 6))
    c.set(6, 5, C("glass", 5))

    # Cylindrical stave body (x=1..10, y=7..13, rounded bottom at y=14)
    for y in range(7, 14):
        c.set(1, y, C("cedar", 0))
        c.set(2, y, C("cedar", 5))
        c.set(3, y, C("cedar", 6) if y > 8 else C("cedar", 5))
        c.set(4, y, C("cedar", 4))
        c.set(5, y, C("cedar", 2))  # stave seam
        c.set(6, y, C("cedar", 4))
        c.set(7, y, C("cedar", 3))
        c.set(8, y, C("cedar", 2))
        c.set(9, y, C("cedar", 1))
        c.set(10, y, C("cedar", 0))
    # Re-stamp front ellipse rim over y=7..8
    c.hline(2, 9, 7, C("cedar", 5))
    c.set(1, 6, C("cedar", 0))
    c.set(10, 6, C("cedar", 0))
    c.hline(3, 8, 8, C("cedar", 0))
    c.hline(3, 8, 6, C("glass", 4))
    c.set(4, 6, C("glass", 6))
    c.set(5, 6, C("white", 6))

    # Rounded bucket bottom contour
    c.hline(2, 9, 13, C("cedar", 0))
    c.hline(3, 8, 14, C("cedar", 0))
    c.hline(3, 8, 13, C("cedar", 3))
    c.set(3, 13, C("cedar", 5))
    c.set(8, 13, C("cedar", 1))

    # Two dark metal barrel tension bands at y=9 and y=12
    for by in (9, 12):
        c.set(2, by, C("kuro", 4))
        c.set(3, by, C("steel", 5))
        c.hline(4, 7, by, C("kuro", 3))
        c.hline(8, 9, by, C("kuro", 1))

    # --- Long diagonal wooden ladle sticking out top-right ---
    # Bowl resting in water on right side (x=6..8, y=5..6)
    c.set(7, 6, C("cedar", 5))
    c.set(8, 6, C("cedar", 6))
    # Handle climbing diagonally to (13, 1)
    ladle_pts = [(8, 5), (9, 4), (10, 3), (11, 2), (12, 1)]
    for lx, ly in ladle_pts:
        c.set(lx, ly, C("cedar", 6))
        c.set(lx, ly - 1 if ly > 1 else ly, C("cedar", 0))
        c.set(lx + 1, ly, C("cedar", 3))
        c.set(lx + 1, ly + 1, C("cedar", 0))
    c.set(12, 0, C("cedar", 0))
    c.set(13, 1, C("cedar", 5))
    c.set(14, 1, C("cedar", 0))
    c.set(13, 0, C("cedar", 0))

    # --- Compact cedar-framed sand hourglass timer beside bucket (x=11..14, y=8..14) ---
    c.hline(11, 14, 8, C("cedar", 0))
    c.hline(11, 14, 9, C("cedar", 5))
    c.set(14, 9, C("cedar", 0))
    # Upper glass bulb
    c.set(11, 10, C("cedar", 0))
    c.set(12, 10, C("glass", 6))
    c.set(13, 10, C("yellow", 4))
    c.set(14, 10, C("cedar", 0))
    # Pinched waist with falling sand
    c.set(11, 11, C("cedar", 2))
    c.set(12, 11, C("orange", 4))
    c.set(13, 11, C("glass", 4))
    c.set(14, 11, C("cedar", 0))
    # Lower glass bulb with golden sand mound
    c.set(11, 12, C("cedar", 0))
    c.set(12, 12, C("yellow", 5))
    c.set(13, 12, C("orange", 4))
    c.set(14, 12, C("cedar", 0))
    # Cedar base of hourglass
    c.hline(11, 14, 13, C("cedar", 4))
    c.set(14, 13, C("cedar", 0))
    c.hline(11, 14, 14, C("cedar", 0))

    return c.save("mo2k-c04-sauna-bucket-ladle")


# ---------------------------------------------------------------------------
# 4. mo2k-c04-sauna-door-glass (2x3 = 32x48, Class B slim!)
# Warm cedar-framed tinted glass dry-sauna entrance door with vertical bar handle
# ---------------------------------------------------------------------------
def draw_sauna_door_glass() -> Path:
    c = Canvas(2, 3)

    # Bottom-right opaque ground shadow
    c.rect(5, 46, 28, 46, C("ink", 0))
    c.vline(28, 5, 46, C("ink", 0))

    # --- Slim Class-B cedar outer doorframe (x=4..27, y=2..45) ---
    # 2px slim 3/4 top ledge (y=2..3) + 1px front bevel (y=4) — proper slim door proportion!
    c.hline(4, 27, 2, C("cedar", 0))
    c.hline(5, 26, 3, C("cedar", 5))
    c.set(4, 3, C("cedar", 0))
    c.set(27, 3, C("cedar", 0))
    c.hline(5, 26, 4, C("cedar", 6))
    c.set(4, 4, C("cedar", 0))
    c.set(27, 4, C("cedar", 0))

    # Lintel header fascia (y=5..7)
    c.box(4, 5, 27, 8, C("cedar", 0), C("cedar", 4))
    c.hline(5, 26, 5, C("cedar", 3))
    # Tiny warm sauna thermometer / plaque centered on lintel
    c.rect(13, 6, 18, 7, C("darkwood", 1))
    c.set(14, 6, C("orange", 4))
    c.set(15, 6, C("yellow", 4))
    c.set(17, 6, C("cedar", 6))

    # Left & right vertical cedar door jambs (strictly vertical!)
    for y in range(8, 44):
        # Left jamb x=4..7
        c.set(4, y, C("cedar", 0))
        c.set(5, y, C("cedar", 5))
        c.set(6, y, C("cedar", 4))
        c.set(7, y, C("cedar", 1))
        # Right jamb x=24..27
        c.set(24, y, C("cedar", 0))
        c.set(25, y, C("cedar", 4))
        c.set(26, y, C("cedar", 3))
        c.set(27, y, C("cedar", 0))

    # Cedar threshold sill at bottom (y=43..45)
    c.hline(5, 26, 43, C("cedar", 6))
    c.hline(5, 26, 44, C("cedar", 3))
    c.hline(4, 27, 45, C("cedar", 0))

    # --- Tinted bronze-smoky tempered glass door leaf (x=8..23, y=9..42) ---
    for y in range(9, 43):
        for x in range(8, 24):
            # Subtle warm dry-sauna interior seen dimly through smoky tinted glass
            if y < 18:
                col = C("kuro", 2) if (x + y) % 5 != 0 else C("cha", 1)
            elif y < 25:
                col = C("cha", 2)
            elif y in (25, 31):
                # Dim silhouette of warm 2-tier sauna cedar bench inside
                col = C("cha", 5) if x < 19 else C("cha", 4)
            elif 26 <= y <= 30:
                col = C("cha", 3)
            elif 32 <= y <= 37:
                col = C("cha", 4) if y == 32 else C("cha", 2)
            else:
                col = C("darkwood", 2)
            c.set(x, y, col)

    # Warm stove glow hint on lower-left inside the glass
    for gx, gy, gcol in [
        (9, 27, C("orange", 2)), (10, 27, C("orange", 3)), (9, 28, C("red", 2)),
        (10, 28, C("orange", 2)), (11, 27, C("cha", 4)),
    ]:
        c.set(gx, gy, gcol)

    # Inner glass bevel border
    c.hline(8, 23, 9, C("kuro", 1))
    c.vline(8, 9, 42, C("glass", 2))
    c.hline(8, 23, 42, C("kuro", 0))

    # Crisp diagonal tempered-glass specular sheen streaks
    for i in range(8):
        c.set(9 + i, 17 - i, C("glass", 4))
        if 2 <= i <= 5:
            c.set(10 + i, 17 - i, C("glass", 6))
    for i in range(11):
        c.set(9 + i, 31 - i, C("glass", 3) if i % 3 == 0 else C("glass", 4))
    for i in range(6):
        c.set(15 + i, 39 - i, C("glass", 3))

    # Two heavy brushed-steel glass hinges on left side
    for hy in (14, 34):
        c.rect(7, hy, 10, hy + 2, C("steel", 1))
        c.rect(8, hy, 9, hy + 1, C("steel", 5))
        c.set(8, hy, C("steel", 6))

    # Long vertical warm-cedar push/pull bar handle on right (x=20..21, y=18..33)
    # Cast shadow on glass
    c.vline(22, 19, 34, C("darkwood", 0))
    # Chrome mounting standoffs
    for sy in (20, 31):
        c.set(19, sy, C("steel", 5))
        c.set(22, sy, C("steel", 3))
    # Vertical cedar wooden bar handle
    for hy in range(18, 34):
        c.set(20, hy, C("cedar", 6))
        c.set(21, hy, C("cedar", 4))
    c.hline(20, 21, 18, C("cedar", 6))
    c.hline(20, 21, 33, C("cedar", 2))

    return c.save("mo2k-c04-sauna-door-glass")


# ---------------------------------------------------------------------------
# 5. mo2k-c04-jjimjil-salt-wall (2x2 = 32x32, Class B slim!)
# Backlit glowing amber-pink Himalayan salt-brick thermal therapy wall panel
# ---------------------------------------------------------------------------
def draw_jjimjil_salt_wall() -> Path:
    c = Canvas(2, 2)

    # Subtle bottom-right ground/wall shadow
    c.hline(3, 30, 30, C("ink", 0))
    c.vline(30, 4, 30, C("ink", 0))

    # --- Slim Class-B dark walnut/cedar architectural frame (x=2..29, y=2..29) ---
    # 2px slim 3/4 top cap (y=2..3) + 1px front lip (y=4)
    c.hline(2, 29, 2, C("darkwood", 0))
    c.hline(3, 28, 3, C("wood", 5))
    c.set(2, 3, C("darkwood", 0))
    c.set(29, 3, C("darkwood", 0))
    c.hline(3, 28, 4, C("wood", 6))
    c.set(2, 4, C("darkwood", 0))
    c.set(29, 4, C("darkwood", 0))

    # Outer darkwood box & slim vertical side stiles
    c.box(2, 5, 29, 29, C("darkwood", 0), C("darkwood", 2))
    c.vline(3, 5, 27, C("wood", 4))
    c.vline(28, 5, 27, C("wood", 2))

    # Slightly projecting lower wooden trim ledge (y=27..29)
    c.hline(3, 28, 27, C("wood", 5))
    c.hline(3, 28, 28, C("wood", 3))
    c.hline(2, 29, 29, C("darkwood", 0))

    # --- Backlit glowing Himalayan salt-brick grid (x=4..27, y=5..26) ---
    # 5 courses of 3px-tall bricks separated by 1px glowing backlit mortar seams + top/bottom trim
    cx, cy = 14.5, 15.0
    brick_rows = [
        (5, 8, 0),
        (10, 12, 3),
        (14, 16, 0),
        (18, 20, 3),
        (22, 25, 0),
    ]

    # Fill entire cavity with warm glowing backlit mortar first
    for y in range(5, 27):
        for x in range(4, 28):
            dist = math.hypot((x - cx) / 11.0, (y - cy) / 10.0)
            if dist < 0.55:
                mcol = C("yellow", 5)
            elif dist < 0.90:
                mcol = C("orange", 5)
            else:
                mcol = C("orange", 3)
            c.set(x, y, mcol)

    # Render individual crystalline Himalayan pink-amber salt bricks
    for r_idx, (y0, y1, offset) in enumerate(brick_rows):
        x = 4 - offset
        b_idx = 0
        while x <= 27:
            bx0 = max(4, x)
            bx1 = min(27, x + 4)  # 5px wide brick, 1px mortar seam at x+5
            if bx0 <= bx1:
                mid_x = (bx0 + bx1) * 0.5
                mid_y = (y0 + y1) * 0.5
                dist = math.hypot((mid_x - cx) / 11.5, (mid_y - cy) / 10.5)
                # Alternate natural Himalayan rose-pink vs warm amber-coral salt blocks
                is_pink = ((r_idx * 3 + b_idx) % 2 == 0)
                for by in range(y0, y1 + 1):
                    for bx in range(bx0, bx1 + 1):
                        local_d = dist + ((bx - bx0) * 0.04) + ((by - y0) * 0.05)
                        # Crystalline diagonal vein accent inside bricks
                        vein = ((bx + by + r_idx) % 5 == 0)
                        if is_pink:
                            if local_d < 0.48:
                                col = C("pink", 4) if vein else C("pink", 5)
                            elif local_d < 0.78:
                                col = C("red", 4) if vein else C("pink", 4)
                            elif local_d < 1.05:
                                col = C("pink", 2) if vein else C("pink", 3)
                            else:
                                col = C("red", 2) if vein else C("pink", 2)
                        else:
                            if local_d < 0.48:
                                col = C("orange", 4) if vein else C("yellow", 4)
                            elif local_d < 0.78:
                                col = C("red", 4) if vein else C("orange", 4)
                            elif local_d < 1.05:
                                col = C("red", 3) if vein else C("orange", 3)
                            else:
                                col = C("brick", 3) if vein else C("red", 3)
                        c.set(bx, by, col)
            x += 6
            b_idx += 1

    # Inner 1px recessed frame shadow along top & left of salt cavity
    c.hline(4, 27, 5, C("orange", 2))
    c.hline(8, 22, 5, C("orange", 3))

    return c.save("mo2k-c04-jjimjil-salt-wall")


# ---------------------------------------------------------------------------
# 6. mo2k-c04-jjimjil-lounger (2x2 = 32x32, Class A)
# Quilted jjimjilbang lounge mat with cedar block pillow (목침) & orange towel
# ---------------------------------------------------------------------------
def draw_jjimjil_lounger() -> Path:
    c = Canvas(2, 2)

    # Bottom-right ground shadow
    c.hline(6, 28, 30, C("ink", 0))
    c.vline(28, 5, 30, C("ink", 0))

    # --- Padded Korean jjimjilbang sleeping mat (x=4..27, y=3..29) ---
    # Outer dark leatherette/piping outline
    c.box(4, 3, 27, 29, C("cha", 0), C("cha", 5))

    # Maroon/burgundy stitched border piping around top surface (x=5..26, y=4..26)
    c.box(5, 4, 26, 26, C("maple", 2), C("cha", 5))
    c.hline(5, 26, 4, C("maple", 3))
    c.vline(5, 4, 26, C("maple", 3))

    # Quilted warm ochre-tan padded mat interior (x=6..25, y=5..25)
    for y in range(5, 26):
        for x in range(6, 26):
            qx = (x - 6) % 5
            qy = (y - 5) % 5
            if qx == 0 or qy == 0:
                col = C("cha", 4)  # gentle quilt stitch line
            elif qx == 1 and qy == 1:
                col = C("cha", 6)  # soft quilted puff highlight
            else:
                col = C("cha", 5)
            if x == 6 and y == 5:
                col = C("cha", 4)
            c.set(x, y, col)

    # Crisp 2px 3/4 padded front thickness edge of the mat (y=27..28)
    c.hline(5, 26, 27, C("maple", 3))
    c.hline(5, 26, 28, C("cha", 2))

    # --- Solid Class-A cedar wooden block neck pillow (편백 목침, x=9..22, y=5..10) ---
    # Cast shadow on mat
    c.rect(10, 10, 23, 11, C("cha", 2))
    c.hline(10, 22, 10, C("cha", 1))
    # Wooden block body: 3px 3/4 top face (y=5..7) + 2px front vertical face (y=8..9)
    c.box(9, 5, 22, 10, C("cedar", 0), C("cedar", 5))
    # Curved ergonomic top face of 목침 (bright outer shoulders, gentle neck hollow center)
    c.hline(10, 21, 6, C("cedar", 6))
    c.hline(13, 18, 6, C("cedar", 5))
    c.hline(10, 21, 7, C("cedar", 6))
    # Front vertical wood face (y=8..9) with end-grain warmth
    c.hline(10, 21, 8, C("cedar", 4))
    c.hline(10, 21, 9, C("cedar", 2))
    c.set(12, 8, C("cedar", 3))
    c.set(18, 8, C("cedar", 3))

    # --- Blue coiled locker wrist-key band resting casually beside pillow (x=7..9, y=13..15) ---
    c.set(7, 13, C("blue", 4))
    c.set(8, 13, C("blue", 5))
    c.set(9, 14, C("white", 6))  # number tag
    c.set(7, 14, C("blue", 3))
    c.set(8, 15, C("blue", 2))

    # --- Neatly folded bright orange jjimjilbang cotton towel (x=13..24, y=17..24) ---
    # Cast shadow on mat
    c.hline(14, 25, 25, C("cha", 2))
    c.vline(25, 19, 25, C("cha", 2))
    # Towel outline & 4px 3/4 plush top plane (y=17..21) + 3px layered fold front (y=22..24)
    c.box(13, 17, 24, 24, C("orange", 0), C("orange", 4))
    # Soft terry-cloth top plane
    c.rect(14, 18, 23, 20, C("orange", 4))
    for tx in range(14, 24, 2):
        c.set(tx, 18, C("orange", 5))
        c.set(tx + 1, 19, C("orange", 5))
    # Decorative jjimjilbang stripe woven near edge of towel
    c.vline(15, 18, 20, C("yellow", 5))
    c.hline(14, 23, 21, C("orange", 5))  # bright front fold lip
    # Layered U-fold front thickness showing 2 towel layers
    c.hline(14, 23, 22, C("orange", 2))  # inner fold crease
    c.hline(14, 23, 23, C("orange", 3))  # lower towel layer

    return c.save("mo2k-c04-jjimjil-lounger")


# ---------------------------------------------------------------------------
# 7. mo2k-c04-bathhouse-faucet (2x2 = 32x32, Class A)
# Korean public bathhouse low tiled wash station: mirror, dual taps, stool, green scrub towel
# ---------------------------------------------------------------------------
def draw_bathhouse_faucet() -> Path:
    c = Canvas(2, 2)

    # Floor shadow across base
    c.hline(3, 30, 30, C("ink", 0))

    # --- Back tiled bathhouse plumbing wall/ledge unit (x=2..29, y=1..23) ---
    # Class-A 4px 3/4 tiled top cap (y=1..4) + 1px front lip (y=5)
    c.box(2, 1, 29, 23, C("tile", 0), C("tile", 5))
    c.rect(3, 2, 28, 4, C("coolwhite", 4))
    for gx in range(7, 28, 5):
        c.vline(gx, 2, 4, C("tile", 4))
    c.hline(3, 28, 5, C("coolwhite", 5))  # crisp front bevel edge of top cap
    c.hline(3, 28, 6, C("tile", 2))       # under-cap overhang shadow

    # Tiled vertical wall face (y=7..14)
    c.rect(3, 7, 28, 14, C("tile", 5))
    for ty in (10, 14):
        c.hline(3, 28, ty, C("tile", 3))
    for tx in range(7, 28, 5):
        c.vline(tx, 7, 14, C("tile", 4))

    # Rectangular bathhouse wall mirror (x=8..20, y=6..13)
    c.box(8, 6, 20, 13, C("steel", 2), C("glass", 4))
    c.hline(9, 19, 6, C("steel", 5))
    c.vline(8, 6, 13, C("steel", 5))
    # Crisp diagonal glass reflection inside mirror
    c.rect(9, 7, 19, 12, C("glass", 5))
    for i in range(5):
        c.set(10 + i, 11 - i, C("white", 6))
        c.set(11 + i, 11 - i, C("glass", 6))
    c.rect(16, 9, 19, 12, C("glass", 4))

    # Handheld chrome showerhead on wall bracket + silver hose on right (x=23..26, y=7..17)
    c.rect(23, 7, 25, 9, C("steel", 5))
    c.set(23, 7, C("white", 6))
    c.set(24, 10, C("steel", 3))
    for hy in range(11, 17):
        hx = 25 if hy < 15 else 24
        c.set(hx, hy, C("steel", 4))
        c.set(hx + 1, hy, C("tile", 2))

    # Protruding mid-height tiled soap & faucet shelf (y=14..16, x=3..28)
    c.hline(3, 28, 14, C("coolwhite", 5))
    c.hline(3, 28, 15, C("white", 6))
    c.hline(3, 28, 16, C("tile", 2))

    # Pink bar soap in dish on left of shelf (x=4..7, y=13..14)
    c.hline(4, 7, 14, C("steel", 5))
    c.hline(5, 6, 13, C("pink", 4))
    c.set(5, 13, C("pink", 5))

    # Lower tiled apron under shelf (y=17..22)
    c.rect(3, 17, 28, 22, C("tile", 3))
    for tx in range(7, 28, 5):
        c.vline(tx, 17, 22, C("tile", 2))

    # Dual hot/cold chrome mixer faucet taps under mirror (x=11..18, y=16..20)
    c.rect(11, 17, 18, 18, C("steel", 5))
    c.set(12, 16, C("red", 4))    # hot tap
    c.set(17, 16, C("blue", 4))   # cold tap
    c.rect(14, 18, 15, 20, C("steel", 6))  # central water spout

    # --- Iconic bright green Korean Italy scrub towel (초록 때수건, x=21..26, y=14..19) ---
    c.box(21, 14, 26, 19, C("foliage", 1), C("foliage", 6))
    c.hline(22, 25, 15, C("green", 5))
    # Signature double black/red wrist stripe on Korean Italy scrub mitt!
    c.hline(22, 25, 17, C("kuro", 0))
    c.hline(22, 25, 18, C("red", 4))

    # --- Round ivory plastic washbasin (대야) on left floor (x=2..9, y=23..29) ---
    c.hline(4, 7, 23, C("cream", 0))
    c.hline(2, 9, 24, C("cream", 0))
    c.hline(2, 9, 25, C("cream", 0))
    c.hline(3, 8, 24, C("cream", 6))
    c.hline(3, 8, 25, C("glass", 5))  # clean water inside basin
    c.set(4, 25, C("white", 6))
    c.rect(2, 26, 9, 28, C("cream", 0))
    c.rect(3, 26, 8, 28, C("cream", 4))
    c.vline(3, 26, 28, C("cream", 5))
    c.vline(8, 26, 28, C("cream", 2))
    c.hline(3, 8, 29, C("cream", 0))

    # --- Low Korean bathhouse sky-blue plastic stool in front (x=11..22, y=21..29, Class A) ---
    # 4px deep 3/4 rounded seat top (y=21..24) + flared legs (y=25..29)
    c.hline(12, 21, 21, C("blue", 0))
    c.rect(11, 22, 22, 24, C("blue", 0))
    c.hline(12, 21, 22, C("blue", 5))
    c.hline(12, 21, 23, C("blue", 4))
    c.hline(12, 21, 24, C("blue", 5))  # bright front seat rim
    # Oval drainage slot in center of plastic stool seat
    c.hline(15, 18, 23, C("blue", 1))
    # Sturdy flared side legs with arched front opening
    c.rect(11, 25, 22, 29, C("blue", 0))
    c.rect(12, 25, 21, 26, C("blue", 3))
    c.rect(12, 27, 14, 28, C("blue", 4))
    c.rect(19, 27, 21, 28, C("blue", 2))
    # Open arch cutout underneath stool showing dark floor shadow
    c.rect(15, 27, 18, 29, C("ink", 0))
    c.hline(15, 18, 26, C("blue", 1))

    return c.save("mo2k-c04-bathhouse-faucet")


# ---------------------------------------------------------------------------
# 8. mo2k-c04-bathhouse-locker (2x3 = 32x48, Class A)
# Warm oak-and-white numbered 6-door bathhouse changing lockers with wrist-key bands
# ---------------------------------------------------------------------------
def draw_bathhouse_locker() -> Path:
    c = Canvas(2, 3)

    # Bottom-right opaque ground shadow
    c.hline(3, 30, 46, C("ink", 0))
    c.vline(30, 4, 46, C("ink", 0))

    # --- Class-A 6px deep 3/4 warm-oak cabinet top (y=2..7, x=2..29) ---
    # Strictly vertical left (x=2) and right (x=29) sides!
    c.box(2, 2, 29, 45, C("cedar", 0), C("cedar", 4))

    # Top plane (y=3..6 oak planks + y=7 bright front bullnose bevel + y=8 overhang shadow)
    c.rect(3, 3, 28, 6, C("cedar", 5))
    c.hline(3, 28, 4, C("cedar", 4))
    for wx in (7, 14, 21, 25):
        c.set(wx, 3, C("cedar", 6))
        c.set(wx + 1, 5, C("cedar", 4))
    c.hline(3, 28, 7, C("cedar", 6))   # bright front top edge
    c.hline(3, 28, 8, C("cedar", 1))   # crisp 1px eave shadow

    # Warm oak carcass rails & center divider (y=9..42)
    c.rect(3, 9, 28, 42, C("cedar", 4))
    c.vline(3, 9, 42, C("cedar", 5))
    c.vline(28, 9, 42, C("cedar", 2))
    c.vline(15, 9, 42, C("cedar", 3))
    c.vline(16, 9, 42, C("cedar", 4))

    # --- 6 matte-white numbered locker doors (2 cols x 3 rows) ---
    cols = [(4, 14), (17, 27)]
    rows = [(10, 19), (21, 30), (32, 41)]
    wrist_keys = {
        (0, 1): ("orange", 4, 5),  # Door #3: orange jjimjilbang wrist band
        (1, 0): ("teal", 4, 5),    # Door #2: mint/teal spa wrist band
        (1, 2): ("blue", 4, 5),    # Door #6: blue bathhouse wrist band
    }

    for r_i, (y0, y1) in enumerate(rows):
        # Oak horizontal divider shadow above each row
        c.hline(4, 14, y0 - 1, C("cedar", 2))
        c.hline(17, 27, y0 - 1, C("cedar", 2))
        for c_i, (x0, x1) in enumerate(cols):
            # Crisp matte-white door panel with top/left highlight & bottom/right seam
            c.rect(x0, y0, x1, y1, C("coolwhite", 4))
            c.hline(x0, x1, y0, C("white", 6))
            c.vline(x0, y0, y1, C("white", 6))
            c.hline(x0, x1, y1, C("coolwhite", 1))
            c.vline(x1, y0, y1, C("coolwhite", 2))

            # Top-left warm brass/oak number plate
            c.rect(x0 + 1, y0 + 1, x0 + 3, y0 + 2, C("yellow", 3))
            c.set(x0 + 1, y0 + 1, C("yellow", 5))
            c.set(x0 + 2, y0 + 2, C("cedar", 1))

            # Bottom horizontal vent louvers
            c.hline(x0 + 2, x1 - 3, y1 - 2, C("coolwhite", 2))
            c.hline(x0 + 2, x1 - 3, y1 - 1, C("coolwhite", 2))

            # Silver keyhole cylinder latch on right side
            lx, ly = x1 - 2, y0 + 4
            c.set(lx, ly, C("steel", 5))
            c.set(lx, ly + 1, C("steel", 2))

            # Coiled Korean bathhouse wrist-key band dangling from selected locks!
            if (c_i, r_i) in wrist_keys:
                ramp, i_lo, i_hi = wrist_keys[(c_i, r_i)]
                c.set(lx - 1, ly + 1, C(ramp, i_hi))
                c.set(lx, ly + 2, C(ramp, i_lo))
                c.set(lx - 1, ly + 2, C(ramp, i_hi))
                c.set(lx + 1, ly + 2, C("coolwhite", 2))  # tiny cast shadow on white door

    # Recessed dark kickplate plinth (y=43..45)
    c.rect(3, 43, 28, 44, C("darkwood", 2))
    c.hline(3, 28, 43, C("darkwood", 0))
    c.hline(2, 29, 45, C("cedar", 0))

    return c.save("mo2k-c04-bathhouse-locker")


# ---------------------------------------------------------------------------
# 9. mo2k-c04-ice-room-fountain (2x2 = 32x32, Class A)
# Illuminated tiled cool-down spa basin piled high with sparkling crushed ice
# ---------------------------------------------------------------------------
def draw_ice_room_fountain() -> Path:
    c = Canvas(2, 2)

    # Bottom-right opaque ground shadow
    c.hline(6, 28, 29, C("ink", 0))
    c.hline(7, 27, 30, C("ink", 0))

    # --- Brushed-steel overhead ice dispenser chute at back-top (x=13..18, y=1..5) ---
    c.box(13, 1, 18, 5, C("steel", 0), C("steel", 4))
    c.hline(14, 17, 2, C("steel", 6))
    c.vline(14, 2, 3, C("steel", 5))
    c.hline(14, 17, 4, C("kuro", 1))   # dark ice chute opening

    # --- Cylindrical mosaic-tiled spa pedestal & wide elliptical basin (x=3..28, y=8..29) ---
    # Pedestal cylinder body (x=5..26, y=16..28)
    for y in range(16, 29):
        for x in range(5, 27):
            if x in (5, 26):
                c.set(x, y, C("tile", 0))
                continue
            # Grout grid for small spa mosaic tiles (3x2 px tiles)
            is_grout = ((y - 16) % 3 == 0) or ((x + ((y - 16) // 3) * 2) % 4 == 0)
            if y <= 18:
                # Washed in glowing cyan under-rim LED light!
                col = C("glass", 4) if is_grout else (C("glass", 6) if x < 17 else C("glass", 5))
            else:
                if x < 10:
                    col = C("tile", 3) if is_grout else C("tile", 5)
                elif x < 18:
                    col = C("tile", 2) if is_grout else C("tile", 4)
                elif x < 23:
                    col = C("tile", 1) if is_grout else C("tile", 3)
                else:
                    col = C("tile", 0) if is_grout else C("tile", 2)
            c.set(x, y, col)

    # Brushed stainless floor plinth base ring (y=28..29)
    c.hline(5, 26, 28, C("steel", 4))
    c.hline(6, 15, 28, C("steel", 6))
    c.hline(5, 26, 29, C("steel", 0))

    # Class-A wide 3/4 elliptical tiled basin rim (cx=15.5, cy=12.5, rx=12.5, ry=4.6)
    for y in range(7, 19):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.5
            dy = (y - 12.5) / 4.6
            d = math.hypot(dx, dy)
            if d <= 1.04:
                if d >= 0.90:
                    c.set(x, y, C("tile", 0))
                elif d >= 0.74:
                    # Wide brushed-steel & pale-tile basin rim
                    c.set(x, y, C("steel", 6) if (x < 17 and y < 14) else C("tile", 6))
                else:
                    # Inner illuminated cyan basin bowl
                    c.set(x, y, C("glass", 5) if x < 16 else C("glass", 4))

    # Glowing cyan-blue LED halo tucked right under front elliptical overhang!
    for x in range(5, 27):
        dx = (x - 15.5) / 12.0
        if abs(dx) <= 1.0:
            ry_front = int(round(12.5 + 4.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.set(x, ry_front + 1, C("teal", 5) if 9 <= x <= 21 else C("glass", 5))
            if 10 <= x <= 20:
                c.set(x, ry_front, C("tile", 0))
                c.set(x, ry_front + 1, C("glass", 6))

    # --- Broad, lumpy sparkling mound of crushed ice inside basin (y=7..15) ---
    ice_spans = {
        7: (12, 18),
        8: (10, 21),
        9: (8, 22),
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (7, 24),
        14: (9, 22),
        15: (12, 19),
    }
    for y, (x0, x1) in ice_spans.items():
        half_w = max(1.0, (x1 - x0) * 0.5)
        mid = (x0 + x1) * 0.5
        for x in range(x0, x1 + 1):
            rel_x = (x - mid) / half_w
            facet = ((x * 7 + y * 13) % 5)
            if (y == 7 and x in (14, 15)) or (y == 8 and x in (11, 19)):
                col = C("white", 6)
            elif rel_x < -0.20:
                col = C("white", 6) if facet != 0 else C("glass", 6)
            elif rel_x < 0.30:
                col = C("coolwhite", 5) if facet < 3 else (C("white", 6) if facet == 3 else C("glass", 5))
            else:
                col = C("glass", 5) if facet < 2 else (C("blue", 5) if facet < 4 else C("glass", 4))
            c.set(x, y, col)

    # Irregular jagged crystal peaks & falling ice chips below spout (clear air gap at y=6!)
    c.set(15, 6, C("white", 6))
    c.set(13, 7, C("white", 6))
    c.set(17, 7, C("coolwhite", 5))
    for sx, sy in [(14, 8), (10, 9), (16, 9), (12, 11), (18, 10), (9, 12), (15, 12), (13, 14)]:
        c.set(sx, sy, C("white", 6))
    for cx_p, cy_p in [(16, 8), (13, 10), (20, 11), (17, 13), (22, 12)]:
        c.set(cx_p, cy_p, C("blue", 4))

    return c.save("mo2k-c04-ice-room-fountain")


# ---------------------------------------------------------------------------
# 10. mo2k-c04-cold-plunge-tub (2x2 = 32x32, Class A)
# Sleek dark-cedar & steel cylindrical cold-plunge recovery tub with icy-blue water
# ---------------------------------------------------------------------------
def draw_cold_plunge_tub() -> Path:
    c = Canvas(2, 2)

    # Opaque ground shadow under tub & front-right entry step
    c.rect(5, 29, 30, 30, C("ink", 0))
    c.hline(7, 29, 28, C("ink", 0))

    # --- Cylindrical dark-cedar barrel tub (x=2..26, y=3..29; cx=14.0) ---
    cx = 14.0
    rx_outer = 12.0
    ry_outer = 5.0
    cy_top = 8.0

    # Vertical wooden stave wall (y=8..28) with curved bottom contour
    for x in range(2, 27):
        dx = (x - cx) / rx_outer
        if abs(dx) > 1.0:
            continue
        bot_y = int(round(25.2 + 3.4 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        for y in range(8, bot_y + 1):
            if x in (2, 26) or y == bot_y:
                c.set(x, y, C("darkwood", 0))
                continue
            # Vertical cedar staves (3px wide planks with 1px stave seam)
            is_seam = ((x - 3) % 3 == 0)
            if x < 8:
                col = C("wood", 3) if is_seam else C("wood", 5)
            elif x < 14:
                col = C("wood", 3) if is_seam else C("wood", 6)
            elif x < 19:
                col = C("darkwood", 3) if is_seam else C("wood", 4)
            elif x < 23:
                col = C("darkwood", 2) if is_seam else C("darkwood", 4)
            else:
                col = C("darkwood", 1) if is_seam else C("darkwood", 2)
            c.set(x, y, col)

    # Two sleek brushed stainless-steel hoop bands following cylinder curvature!
    for base_y in (15.0, 22.0):
        for x in range(2, 27):
            dx = (x - cx) / rx_outer
            if abs(dx) > 1.0:
                continue
            curve_y = int(round(base_y + 2.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if x in (2, 26):
                col_hi = C("steel", 0)
                col_lo = C("steel", 0)
            elif x < 13:
                col_hi = C("steel", 6)
                col_lo = C("steel", 4)
            elif x < 20:
                col_hi = C("steel", 5)
                col_lo = C("steel", 3)
            else:
                col_hi = C("steel", 3)
                col_lo = C("steel", 1)
            c.set(x, curve_y, col_hi)
            c.set(x, curve_y + 1, col_lo)
        # Tension bolt lug on steel band at x=18
        lug_y = int(round(base_y + 2.1))
        c.set(18, lug_y, C("white", 6))
        c.set(18, lug_y + 1, C("steel", 2))

    # Class-A deep 3/4 elliptical top opening (11px tall ellipse y=3..13!)
    for y in range(3, 14):
        for x in range(2, 27):
            dx = (x - cx) / rx_outer
            dy = (y - cy_top) / ry_outer
            d = math.hypot(dx, dy)
            if d <= 1.04:
                if d >= 0.91:
                    c.set(x, y, C("darkwood", 0))
                elif d >= 0.75:
                    # Thick dark-cedar wooden rim
                    c.set(x, y, C("wood", 6) if (x < 16 and y >= 8) else C("wood", 5))
                elif d >= 0.65:
                    # Brushed stainless-steel inner tub liner lip
                    c.set(x, y, C("steel", 6) if x > 14 else C("steel", 4))
                else:
                    # Crisp icy-blue recovery water inside tub!
                    if y <= 6:
                        c.set(x, y, C("blue", 3))  # inner rim cast shadow on water
                    elif (x + y) % 6 == 0:
                        c.set(x, y, C("glass", 6))
                    else:
                        c.set(x, y, C("glass", 5) if x < 15 else C("blue", 5))

    # Crisp horizontal water ripples & floating ice cubes in cold plunge water
    c.hline(9, 13, 8, C("white", 6))
    c.hline(15, 19, 9, C("glass", 6))
    # Floating ice cubes
    c.rect(11, 9, 12, 10, C("glass", 6))
    c.set(11, 9, C("white", 6))
    c.rect(17, 7, 18, 8, C("glass", 6))
    c.set(17, 7, C("white", 6))

    # --- Compact dark-cedar entry step block tucked at front-right (x=20..29, y=22..29) ---
    # 4px deep 3/4 slatted cedar step top (y=22..25) + 4px front riser/legs (y=26..29)
    c.box(20, 22, 29, 29, C("darkwood", 0), C("wood", 4))
    c.hline(21, 28, 23, C("wood", 5))
    c.hline(21, 28, 24, C("darkwood", 3))  # slat groove
    c.hline(21, 28, 25, C("wood", 6))      # bright front step edge
    c.hline(21, 28, 26, C("wood", 4))
    c.hline(21, 28, 27, C("darkwood", 3))
    # Open under-step arch gap at y=28
    c.rect(23, 28, 26, 29, C("ink", 0))
    c.set(21, 28, C("wood", 3))
    c.set(22, 28, C("wood", 3))
    c.set(27, 28, C("darkwood", 2))
    c.set(28, 28, C("darkwood", 2))

    return c.save("mo2k-c04-cold-plunge-tub")


# ---------------------------------------------------------------------------
# 4x QA Preview Sheet Renderer
# ---------------------------------------------------------------------------
def render_preview_4x(paths: list[Path]) -> Path:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = {it["id"]: it for it in cat["batches"]["c04_b05"]["items"]}

    scale = 4
    cols = 5
    rows = 2
    cell_w = 56 * scale   # roomy for up to 3x3 items
    cell_h = 62 * scale
    pad = 16
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (38, 36, 52, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        it = items[p.stem]
        col_i = idx % cols
        row_i = idx // cols
        ox = pad + col_i * cell_w
        oy = pad + row_i * cell_h

        # Subtle checker card background
        card_x0, card_y0 = ox + 6, oy + 6
        card_x1, card_y1 = ox + cell_w - 6, oy + cell_h - 6
        draw.rectangle([card_x0, card_y0, card_x1, card_y1], fill=(54, 52, 70, 255), outline=(92, 88, 112, 255))

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        # Draw 16px tile grid behind sprite
        sx = ox + (cell_w - up.width) // 2
        sy = oy + 26 + (cell_h - 54 - up.height) // 2
        for ty in range(it["h"]):
            for tx in range(it["w"]):
                gx0 = sx + tx * 16 * scale
                gy0 = sy + ty * 16 * scale
                gcol = (68, 66, 86, 255) if (tx + ty) % 2 == 0 else (60, 58, 78, 255)
                draw.rectangle([gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1], fill=gcol)

        sheet.alpha_composite(up, (sx, sy))
        label = f"{p.stem.replace('mo2k-c04-', '')} ({it['w']}x{it['h']} {it['formClass']})"
        draw.text((card_x0 + 8, card_y0 + 6), label, fill=(238, 234, 224, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        draw_sauna_stove_rocks,
        draw_sauna_bench_2tier,
        draw_sauna_bucket_ladle,
        draw_sauna_door_glass,
        draw_jjimjil_salt_wall,
        draw_jjimjil_lounger,
        draw_bathhouse_faucet,
        draw_bathhouse_locker,
        draw_ice_room_fountain,
        draw_cold_plunge_tub,
    ]
    paths = [fn() for fn in builders]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
