#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b07 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually crafted with bespoke 3/4 top-down orthographic geometry
and zero shared generic box templates.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b07_out"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_palette() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramp: list[RGBA] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-lobster-traps (16x16) — Two offset stacked slatted wooden lobster traps + buoy
# ---------------------------------------------------------------------------
def make_pi_lobster_traps() -> None:
    c = Canvas(16, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    cd = P["cedar"]
    st = P["straw"]
    tl = P["teal"]
    rd = P["red"]
    cr = P["cream"]
    or_ = P["orange"]
    kr = P["kuro"]

    # Ground contact shadow under lower trap skids and buoy
    c.hline(1, 14, 14, kr[0])
    c.hline(2, 15, 15, kr[0])

    # --- Lower lobster trap (x=0..11, y=8..14), shifted left for clear stepped stack! ---
    # Protruding oak bottom runner skid (x=0..12 at y=13)
    c.hline(0, 12, 13, dw[1])
    c.set(0, 13, ch[4])
    c.hline(1, 10, 13, ch[3])
    c.set(11, 13, wd[2])

    # Exposed left 3/4 slatted lid ledge of lower trap sticking out from under top trap (x=1..3, y=7..8)
    c.hline(1, 3, 7, dw[1])
    c.set(1, 8, cd[5])
    c.set(2, 8, ch[5])

    # Dark hollow cage interior of lower trap
    c.fill(1, 9, 11, 12, dw[0])
    c.vline(1, 8, 12, dw[1])
    c.vline(11, 9, 12, dw[1])

    # Vertical wooden cage laths on lower front face (x=2, 4, 6, 8, 10)
    for lx, col in [(2, ch[5]), (4, cd[4]), (6, ch[4]), (8, cd[3]), (10, ch[3])]:
        c.vline(lx, 9, 12, col)
    # Horizontal reinforcing batten across lower front (y=11)
    c.hline(2, 10, 11, ch[4])
    c.set(9, 11, ch[3])
    c.set(10, 11, wd[2])
    # Circular knitted net funnel mouth on lower trap (x=4..6, y=10..12)
    c.set(5, 10, tl[3])
    c.set(4, 11, tl[3])
    c.set(5, 11, kr[0])
    c.set(6, 11, tl[2])
    c.set(5, 12, tl[1])

    # Cast shadow under upper trap onto lower trap
    c.hline(3, 11, 9, dw[0])

    # --- Upper lobster trap (x=3..14, y=1..8), shifted 2px right ---
    # Half-cylinder / arched bow top frame outline
    c.hline(4, 13, 1, dw[1])
    c.vline(3, 2, 8, dw[1])
    c.vline(14, 2, 8, dw[0])

    # Dark hollow interior seen through slatted top & front
    c.fill(4, 2, 13, 7, dw[0])

    # 3/4 Slatted top face (y=2..5, 4px deep): three full-width horizontal slats with
    # 4 narrow 1px lattice gaps aligned with the vertical ribs (zero "two-eye" pareidolia!)
    c.hline(4, 13, 2, cd[5])   # back slat
    c.set(4, 2, cd[6])
    c.set(12, 2, cd[4])
    c.set(13, 2, cd[3])
    # Slat lattice row y=3: alternating wood ribs (x=4,6,8,10,12,13) and 4 narrow 1px dark slots (x=5,7,9,11)
    for rx, col in [(4, ch[6]), (6, ch[5]), (8, cd[4]), (10, ch[4]), (12, ch[3]), (13, wd[3])]:
        c.set(rx, 3, col)
    for gx in (5, 7, 9, 11):
        c.set(gx, 3, dw[1])
    # Middle slat row y=4 with wooden access hatch seam
    c.hline(4, 13, 4, ch[6])
    c.set(4, 4, ch[7])
    c.set(7, 4, ch[4])
    c.set(10, 4, ch[4])
    c.set(13, 4, ch[4])
    # Front sunlit slat edge y=5
    c.hline(4, 13, 5, ch[7])
    c.set(4, 5, cd[6])
    c.set(12, 5, ch[5])
    c.set(13, 5, ch[4])

    # Upper trap front slatted cage face (y=6..7) + bottom skid rail (y=8)
    for sx, col in [(4, ch[5]), (6, cd[4]), (8, ch[4]), (10, cd[3]), (12, ch[3]), (13, wd[2])]:
        c.vline(sx, 6, 7, col)
    # Net funnel ring on upper trap front (x=8..10, y=6..7)
    c.set(9, 6, tl[4])
    c.set(8, 7, tl[3])
    c.set(9, 7, kr[0])
    c.set(10, 7, tl[2])
    # Upper trap base skid resting across lower trap (x=2..14, y=8)
    c.hline(2, 14, 8, dw[1])
    c.hline(3, 12, 8, ch[5])
    c.set(12, 8, ch[3])

    # --- Hemp hauling line & painted red/white harbor buoy hanging on lower-right (x=11..15, y=7..14) ---
    c.set(11, 5, st[5])  # rope tied to upper front lath
    c.set(12, 6, st[4])
    c.set(13, 7, st[5])
    c.set(14, 8, st[4])
    c.set(13, 9, st[3])
    # Plump painted spindle lobster buoy (x=12..14, y=10..14)
    c.set(13, 10, st[4])
    c.set(12, 11, rd[4])
    c.set(13, 11, rd[3])
    c.set(14, 11, dw[1])
    c.set(12, 12, cr[6])
    c.set(13, 12, cr[4])
    c.set(14, 12, rd[1])
    c.set(12, 13, or_[4])
    c.set(13, 13, rd[2])
    c.set(14, 13, dw[1])
    c.set(13, 14, dw[1])

    c.save("pi-lobster-traps")


# ---------------------------------------------------------------------------
# 2. pi-log-bench (32x16) — Split rustic tree-trunk bench on two round log chocks
# ---------------------------------------------------------------------------
def make_pi_log_bench() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    yl = P["yellow"]
    md = P["midori"]
    kr = P["kuro"]

    # Ground contact shadows ONLY under the two round support chocks (clean open span!)
    c.hline(4, 10, 14, kr[0])
    c.hline(5, 11, 15, kr[0])
    c.hline(21, 27, 14, kr[0])
    c.hline(22, 28, 15, kr[0])

    # --- Two cross-log support chocks (front faces are round sawn log cross-sections!) ---
    for cx in (7, 24):
        c.hline(cx - 1, cx + 1, 10, dw[1])
        c.hline(cx - 1, cx + 1, 14, dw[0])
        c.vline(cx - 2, 11, 13, dw[1])
        c.vline(cx + 2, 11, 13, dw[0])
        c.fill(cx - 1, 11, cx + 1, 13, ch[5])
        c.set(cx - 1, 11, ch[6])
        c.set(cx, 11, ch[6])
        c.set(cx, 12, ch[3])      # dark pith center
        c.set(cx + 1, 12, ch[4])
        c.set(cx + 1, 13, ch[3])
        c.vline(cx + 3, 11, 13, wd[1])
        c.set(cx + 3, 14, kr[0])

    # --- Half-log seat top & rounded bark belly (x=2..29, y=2..10) ---
    c.hline(4, 27, 2, dw[1])
    c.set(3, 3, dw[1])
    c.set(28, 3, dw[1])
    # Branch knot protrusion on back rim
    c.hline(11, 13, 1, dw[1])
    c.set(12, 2, wd[3])
    c.set(11, 2, wd[2])
    c.set(21, 2, dw[2])

    # Flat split heartwood top surface (y=3..7, 5px tall clear 3/4 seat plane!)
    c.hline(4, 27, 3, ch[6])
    c.hline(3, 28, 4, ch[6])
    c.hline(2, 29, 5, yl[4])
    c.hline(2, 29, 6, ch[7])
    c.hline(3, 28, 7, yl[5])

    # Left & right curved end-grain outlines
    c.vline(1, 5, 8, dw[1])
    c.set(2, 4, dw[1])
    c.set(2, 9, dw[1])
    c.vline(30, 5, 8, dw[0])
    c.set(29, 4, dw[1])
    c.set(29, 9, dw[0])

    # Natural heartwood grain lines & knot rings on split top
    c.hline(6, 15, 4, ch[5])
    c.hline(18, 25, 4, ch[7])
    c.hline(5, 10, 5, ch[6])
    c.hline(14, 23, 5, ch[5])
    c.set(12, 4, ch[4])
    c.set(13, 4, ch[5])
    c.set(22, 5, ch[4])
    c.hline(25, 28, 6, ch[5])
    c.hline(23, 28, 7, ch[6])
    c.set(3, 5, ch[5])
    c.set(3, 6, ch[5])
    c.set(2, 6, ch[4])
    c.set(28, 5, ch[5])
    c.set(28, 6, ch[4])
    c.set(29, 6, ch[3])

    # Rounded dark bark underside belly of the split log (y=8..10)
    c.hline(2, 29, 8, wd[3])
    c.hline(3, 28, 9, wd[2])
    c.hline(4, 27, 10, dw[1])
    for bx in (5, 9, 14, 18, 23, 26):
        c.set(bx, 8, wd[2])
        c.set(bx + 1, 9, dw[2])
    c.set(4, 8, ch[4])
    c.set(5, 9, md[3])
    c.set(6, 9, md[4])
    c.set(15, 8, ch[3])
    c.set(20, 8, ch[3])

    c.save("pi-log-bench")


# ---------------------------------------------------------------------------
# 3. pi-low-table-hut (32x16) — Low bamboo table with rice bowl, coconut cup & bananas
# ---------------------------------------------------------------------------
def make_pi_low_table_hut() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    st = P["straw"]
    yl = P["yellow"]
    md = P["midori"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    tl = P["teal"]
    gl = P["glass"]
    or_ = P["orange"]
    fl = P["foliage"]
    kr = P["kuro"]

    # Ground contact shadow pads under the bamboo legs
    c.hline(3, 7, 14, kr[0])
    c.hline(4, 7, 15, kr[0])
    c.hline(25, 29, 14, kr[0])
    c.hline(25, 28, 15, kr[0])

    # --- Bamboo legs & recessed cross-stretcher (y=11..14) ---
    c.hline(6, 25, 12, st[1])
    c.hline(6, 25, 11, dw[1])
    c.vline(6, 11, 13, st[1])
    c.vline(25, 11, 13, dw[1])
    # Foreground left bamboo leg (x=3..5, y=10..14)
    c.vline(3, 10, 14, dw[1])
    c.vline(4, 11, 14, st[4])
    c.vline(5, 11, 14, st[2])
    c.set(4, 12, yl[2])
    # Foreground right bamboo leg (x=26..28, y=10..14)
    c.vline(26, 11, 14, st[3])
    c.vline(27, 11, 14, st[2])
    c.vline(28, 10, 14, dw[1])
    c.set(26, 12, yl[2])

    # --- Bamboo slatted tabletop (x=1..30, y=4..10) ---
    # Projecting hollow bamboo pole tips on left (x=1) and right (x=30)
    for py in (4, 6, 8, 9):
        c.set(1, py, dw[1])
        c.set(2, py, st[4])
        c.set(30, py, dw[0])
        c.set(29, py, st[2])
    c.set(1, 5, st[2])
    c.set(1, 7, st[2])
    c.set(30, 5, dw[1])
    c.set(30, 7, dw[1])

    c.hline(2, 29, 3, dw[1])

    # Calm cured-bamboo culms (low-mid contrast so props on top pop with crisp clarity!)
    c.hline(2, 29, 4, md[5])
    c.hline(2, 29, 5, st[3])
    c.hline(2, 29, 6, st[2])   # subtle culm seam
    c.hline(2, 29, 7, yl[3])
    c.hline(2, 29, 8, st[3])
    c.hline(2, 29, 9, yl[4])   # sunlit front bamboo pole edge
    c.hline(2, 29, 10, st[1])  # front apron underside

    # Subtle bamboo node joints where uncovered
    for nx in (12, 19):
        for ny in (4, 5, 7, 8, 9):
            c.set(nx, ny, st[2])

    # Rattan corner lashings at x=3..4 and x=27..28
    for lx in (3, 27):
        c.vline(lx, 4, 9, ch[4])
        c.vline(lx + 1, 4, 9, ch[5])
        c.set(lx, 6, ch[2])
        c.set(lx + 1, 7, ch[3])

    # --- Prop 1: Bowl of steamed white rice + chopsticks (x=5..12, y=1..8) ---
    c.hline(6, 11, 8, dw[2])
    # Fluffy white rice dome outlined subtly against background
    c.hline(7, 9, 1, cr[3])
    c.hline(7, 9, 2, wh[6])
    c.set(6, 2, cr[3])
    c.set(10, 2, cr[2])
    c.hline(6, 10, 3, wh[6])
    c.set(10, 3, cr[4])
    c.hline(6, 10, 4, cr[6])
    c.set(9, 4, cr[5])
    c.set(10, 4, cr[3])
    # Glazed sea-teal ceramic bowl (x=5..11, y=5..7)
    c.hline(5, 11, 5, tl[3])
    c.set(5, 5, tl[4])
    c.set(11, 5, tl[1])
    c.hline(6, 10, 6, tl[2])
    c.set(7, 6, cr[5])
    c.set(9, 6, tl[4])
    c.hline(7, 9, 7, tl[0])
    # Wooden chopsticks resting beside bowl (x=11..13, y=5..8)
    c.line(11, 5, 12, 8, ch[7])
    c.set(12, 5, ch[5])
    c.set(13, 8, ch[4])

    # --- Prop 2: Half-coconut shell cup with bamboo straw (x=14..18, y=2..8) ---
    c.hline(15, 18, 8, dw[2])
    c.set(18, 2, yl[5])
    c.set(17, 3, yl[4])
    # Elliptical white coconut meat rim + cool turquoise coconut water
    c.hline(15, 17, 3, cr[5])
    c.set(14, 4, cr[6])
    c.set(15, 4, gl[6])
    c.set(16, 4, gl[5])
    c.set(17, 4, gl[4])
    c.set(18, 4, cr[4])
    c.hline(15, 17, 5, cr[6])
    # Dark brown hairy coconut husk belly (y=5..7)
    c.set(14, 5, ch[3])
    c.set(18, 5, dw[1])
    c.hline(14, 18, 6, ch[2])
    c.set(14, 6, ch[4])
    c.set(15, 6, ch[3])
    c.set(18, 6, dw[1])
    c.hline(15, 17, 7, dw[1])

    # --- Prop 3: Curved bunch of bright golden bananas on lush dark banana leaf (x=19..26, y=2..8) ---
    # Deep emerald banana leaf mat underneath gives high-contrast pop for yellow bananas!
    c.fill(19, 5, 26, 7, fl[2])
    c.hline(20, 25, 4, fl[3])
    c.hline(20, 26, 8, fl[1])
    c.set(19, 6, fl[4])
    # Woody stem crown at top-right (x=25..26, y=2..3)
    c.set(25, 2, fl[3])
    c.set(26, 2, dw[2])
    c.set(26, 3, ch[3])
    # Three curved golden crescent banana fingers sweeping down-left
    # Upper finger
    c.set(24, 3, yl[5])
    c.set(23, 3, yl[5])
    c.set(22, 3, or_[5])
    c.set(21, 4, yl[5])
    c.set(20, 4, dw[1])  # dark blossom tip
    # Middle plump finger
    c.set(25, 4, yl[5])
    c.set(24, 4, or_[5])
    c.set(23, 5, yl[5])
    c.set(22, 5, or_[5])
    c.set(21, 5, or_[4])
    c.set(20, 6, dw[1])
    # Lower front finger
    c.set(25, 5, or_[4])
    c.set(24, 6, yl[5])
    c.set(23, 6, or_[4])
    c.set(22, 6, or_[3])
    c.set(21, 7, dw[1])

    c.save("pi-low-table-hut")


# ---------------------------------------------------------------------------
# 4. pi-map-table (32x32) — Captain's chart table with islands, route, compass, dividers
# ---------------------------------------------------------------------------
def make_pi_map_table() -> None:
    c = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    ak = P["aka"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    md = P["midori"]
    gl = P["glass"]
    wh = P["white"]
    kr = P["kuro"]

    # Ground contact shadows under the 4 turned legs & lower scroll stretcher
    c.hline(2, 7, 29, kr[0])
    c.hline(3, 7, 30, kr[0])
    c.hline(25, 30, 29, kr[0])
    c.hline(25, 29, 30, kr[0])
    c.hline(7, 25, 28, kr[0])

    # --- Undercarriage: Turned baluster legs, drawers & scroll shelf (y=19..29) ---
    c.hline(5, 26, 25, dw[1])
    c.hline(5, 26, 26, wd[3])
    c.hline(5, 26, 27, dw[1])
    # Roll 1 (x=9..14, y=24..26)
    c.hline(9, 14, 24, cr[4])
    c.hline(9, 14, 25, cr[3])
    c.set(9, 25, yl[2])
    c.set(12, 24, rd[3])
    c.set(12, 25, rd[2])
    # Roll 2 (x=17..22, y=24..26)
    c.hline(17, 22, 24, yl[4])
    c.hline(17, 22, 25, cr[3])
    c.set(17, 25, yl[2])
    c.set(20, 24, rd[3])
    c.set(20, 25, rd[2])

    # Turned stout mahogany legs with sculpted spool indents
    for lx, is_left in [(2, True), (26, False)]:
        for y in range(20, 29):
            indent = 1 if y in (24, 27) else 0
            x0 = lx + indent
            x1 = lx + 3 - indent
            c.hline(x0, x1, y, dw[1])
            if x1 - x0 >= 2:
                c.set(x0 + 1, y, ak[4] if is_left else ak[3])
                c.set(x1 - 1, y, ak[2])
            elif x1 > x0:
                c.set(x0 + 1 if is_left else x0, y, ak[3])
        c.hline(lx, lx + 3, 28, or_[4])
        c.set(lx, 28, dw[1])
        c.set(lx + 3, 28, dw[0])
        c.hline(lx + 1, lx + 2, 29, or_[2])

    # Captain's front apron with two recessed chart drawers (x=5..26, y=20..23)
    c.fill(5, 20, 26, 23, ak[2])
    c.hline(5, 26, 23, dw[1])
    c.vline(15, 20, 23, dw[1])
    c.vline(16, 20, 22, ak[3])
    for dx0, dx1, px in [(6, 14, 10), (17, 25, 21)]:
        c.hline(dx0, dx1, 20, dw[2])
        c.fill(dx0 + 1, 21, dx1 - 1, 22, wd[2])
        c.hline(dx0 + 1, dx1 - 1, 22, ak[3])
        c.set(px, 21, yl[5])
        c.set(px + 1, 21, or_[4])
        c.set(px, 22, or_[3])

    c.hline(2, 29, 19, dw[0])

    # --- Overhanging Teak/Mahogany Tabletop (x=1..30, y=3..18) ---
    c.hline(2, 29, 3, dw[1])
    c.hline(2, 29, 18, dw[1])
    c.vline(1, 4, 17, dw[1])
    c.vline(30, 4, 17, dw[0])

    c.fill(2, 4, 29, 16, ak[3])
    c.hline(2, 29, 4, ak[4])
    c.vline(2, 4, 16, ak[4])
    c.vline(29, 4, 16, ak[2])
    c.hline(2, 29, 17, ch[6])
    c.hline(2, 25, 17, ch[7])
    c.hline(2, 29, 18, ak[2])

    # Four L-shaped brass corner brackets
    for bx, by, sx, sy in [(2, 4, 1, 1), (29, 4, -1, 1), (2, 17, 1, -1), (29, 17, -1, -1)]:
        c.set(bx, by, yl[5])
        c.set(bx + sx, by, or_[4])
        c.set(bx, by + sy, or_[4])

    # --- Large Parchment Sea Chart spread across tabletop (x=4..25, y=4..16) ---
    c.fill(4, 5, 25, 16, cr[5])
    c.hline(5, 24, 4, cr[4])
    c.hline(4, 25, 5, yl[5])
    c.vline(4, 5, 15, yl[5])
    c.vline(25, 6, 15, yl[3])
    c.hline(5, 25, 16, yl[3])
    c.set(14, 4, ak[3])
    # Overhanging front-left parchment flap
    c.hline(6, 11, 17, cr[5])
    c.hline(6, 10, 18, yl[4])
    c.hline(7, 9, 19, yl[2])

    for gx, gy in [(7, 7), (12, 7), (8, 9), (14, 10), (19, 7), (22, 10), (18, 10)]:
        c.set(gx, gy, gl[6])

    # Three distinct archipelago islands + red treasure X
    c.hline(8, 10, 6, md[5])
    c.hline(8, 11, 7, md[4])
    c.set(9, 7, ch[4])
    c.hline(9, 11, 8, md[3])

    c.set(14, 10, md[5])
    c.set(15, 10, yl[4])
    c.set(15, 11, md[4])
    c.set(16, 11, md[3])

    c.hline(20, 22, 6, md[5])
    c.hline(19, 23, 7, md[4])
    c.hline(20, 23, 8, md[3])
    c.set(21, 9, md[4])
    c.set(21, 7, rd[2])
    c.set(20, 6, rd[3])
    c.set(22, 6, rd[3])
    c.set(20, 8, rd[3])
    c.set(22, 8, rd[3])

    # Dotted crimson route line
    for rx, ry in [(10, 12), (12, 11), (13, 9), (15, 8), (17, 8), (19, 8)]:
        c.set(rx, ry, rd[2])

    # Compass Rose
    c.set(7, 13, or_[4])
    c.set(7, 11, rd[2])
    c.set(7, 12, rd[3])
    c.set(7, 14, ch[2])
    c.set(5, 13, ch[2])
    c.set(6, 13, ch[3])
    c.set(8, 13, ch[3])
    c.set(9, 13, ch[2])

    # Brass Navigator's Dividers
    c.set(17, 11, yl[5])
    c.set(16, 12, or_[5])
    c.set(18, 12, or_[4])
    c.set(16, 13, or_[4])
    c.set(18, 13, or_[3])
    c.set(15, 14, P["steel"][4])
    c.set(19, 14, P["steel"][3])
    c.set(16, 14, yl[2])

    # Red wax seal
    c.fill(22, 14, 23, 15, rd[2])
    c.set(22, 14, rd[4])

    # Brass inkwell + white feather quill
    c.fill(26, 6, 28, 8, dw[1])
    c.set(26, 6, or_[5])
    c.set(27, 6, kr[0])
    c.set(27, 7, or_[4])
    c.set(27, 5, yl[4])
    c.set(28, 4, wh[5])
    c.set(27, 4, wh[6])
    c.set(28, 3, wh[6])
    c.set(29, 3, cr[4])
    c.set(28, 2, wh[6])
    c.set(29, 2, wh[5])
    c.set(29, 1, wh[6])

    # Small brass spyglass at top-left
    c.hline(3, 7, 3, or_[4])
    c.set(3, 3, gl[5])
    c.set(4, 3, yl[5])
    c.set(6, 3, or_[3])
    c.hline(3, 7, 4, dw[1])

    c.save("pi-map-table")


# ---------------------------------------------------------------------------
# 5. pi-mast-base (16x16) — Ship mast stump with round top, iron hoops, wedges & rope
# ---------------------------------------------------------------------------
def make_pi_mast_base() -> None:
    c = Canvas(16, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    yl = P["yellow"]
    st = P["straw"]
    sl = P["steel"]
    kr = P["kuro"]

    # Curved ground contact shadow beneath circular mast partner collar
    c.hline(2, 14, 14, kr[0])
    c.hline(4, 13, 15, kr[0])

    # --- Wide circular deck mast-coat / partner collar + driven wedges (x=1..14, y=10..14) ---
    c.hline(2, 13, 11, dw[1])
    c.hline(1, 14, 12, dw[1])
    c.hline(1, 14, 13, dw[1])
    c.hline(3, 12, 14, dw[0])
    # Wood collar body curved shading
    c.hline(2, 13, 12, wd[3])
    c.set(2, 12, ch[5])
    c.set(3, 12, ch[5])
    c.set(12, 12, wd[2])
    c.set(13, 12, dw[2])
    c.hline(2, 13, 13, wd[2])
    c.set(3, 13, ch[4])
    c.set(4, 13, ch[4])
    c.set(5, 13, ch[3])
    # Iron deck bolts on flange
    c.set(2, 12, sl[4])
    c.set(13, 12, sl[2])
    c.set(6, 13, sl[4])
    c.set(10, 13, sl[2])

    # Driven pale oak mast wedges arranged radially around mast base (y=10..12)
    for wx, wc in [(3, yl[4]), (5, ch[6]), (7, yl[5]), (9, ch[6]), (11, ch[4])]:
        c.set(wx, 11, wc)
        c.set(wx, 12, ch[4] if wx < 10 else ch[3])

    # --- Cylindrical Mast Trunk (x=3..12, y=4..11) ---
    c.vline(3, 3, 11, dw[1])
    c.vline(12, 3, 11, dw[0])
    for y in range(5, 11):
        c.set(4, y, ch[5])
        c.set(5, y, ch[6])
        c.set(6, y, ch[5])
        c.set(7, y, ch[4])
        c.set(8, y, ch[4])
        c.set(9, y, ch[3])
        c.set(10, y, wd[2])
        c.set(11, y, dw[2])

    # --- Sawn Circular/Elliptical Top Cross-Section (x=3..12, y=0..5, 5px tall ellipse!) ---
    c.hline(5, 10, 0, dw[1])
    c.set(4, 1, dw[1])
    c.set(11, 1, dw[1])
    c.set(3, 2, dw[1])
    c.set(12, 2, dw[1])
    c.hline(5, 10, 1, yl[4])
    c.hline(4, 11, 2, yl[5])
    c.hline(4, 11, 3, yl[4])
    c.hline(5, 10, 4, ch[7])
    c.hline(6, 9, 2, ch[5])
    c.set(5, 2, ch[6])
    c.set(10, 2, ch[5])
    c.set(7, 2, dw[2])
    c.set(8, 2, ch[4])
    c.set(8, 3, ch[4])
    c.hline(6, 9, 3, ch[6])
    c.set(4, 4, dw[1])
    c.set(11, 4, dw[1])
    c.hline(5, 10, 5, dw[1])

    # --- Upper Forged Iron Mast Band / Hoop (curving along y=5..6) ---
    c.set(3, 5, sl[2])
    c.set(4, 5, sl[5])
    c.set(5, 6, sl[5])
    c.set(6, 6, sl[4])
    c.set(7, 6, sl[3])
    c.set(8, 6, sl[4])
    c.set(9, 6, sl[2])
    c.set(10, 6, kr[2])
    c.set(11, 5, kr[1])
    c.set(12, 5, kr[0])

    # --- Thick Coiled Hemp Rope wrapped around mid-trunk (x=2..13, y=7..10) + trailing tail ---
    c.vline(2, 7, 9, dw[1])
    c.vline(13, 8, 10, dw[0])
    c.set(3, 7, st[5])
    c.set(4, 7, yl[5])
    c.set(5, 8, st[5])
    c.set(6, 8, st[4])
    c.set(7, 8, st[4])
    c.set(8, 8, st[3])
    c.set(9, 8, st[2])
    c.set(10, 8, st[2])
    c.set(11, 8, st[1])
    c.set(12, 8, st[1])

    c.set(3, 8, st[4])
    c.set(4, 9, st[5])
    c.set(5, 9, yl[4])
    c.set(6, 9, st[4])
    c.set(7, 10, st[4])
    c.set(8, 10, st[3])
    c.set(9, 10, st[2])
    c.set(10, 10, st[2])
    c.set(11, 9, st[1])
    c.set(12, 9, st[0])

    c.set(11, 11, st[3])
    c.set(12, 12, st[4])
    c.set(13, 13, st[4])
    c.set(14, 13, st[2])
    c.set(14, 14, dw[1])

    c.save("pi-mast-base")


# ---------------------------------------------------------------------------
# 6. pi-mat-hut (32x16) — Woven reed floor mat with cloth pillow & folded patterned blanket
# ---------------------------------------------------------------------------
def make_pi_mat_hut() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    st = P["straw"]
    yl = P["yellow"]
    cr = P["cream"]
    kn = P["kinari"]
    tl = P["teal"]
    rd = P["red"]
    or_ = P["orange"]

    # Thin 1px floor contact shadow along bottom of reed mat
    c.hline(2, 29, 14, wd[1])

    # Frayed pandanus/reed fringe tassels on left (x=0..1) and right (x=30..31)
    for fy, col in [(4, st[4]), (6, yl[3]), (7, st[3]), (9, st[4]), (11, yl[3]), (12, st[2])]:
        c.set(1, fy, col)
        c.set(30, fy, st[2] if fy % 2 else st[3])
    c.set(0, 6, st[3])
    c.set(0, 11, st[2])
    c.set(31, 5, st[3])
    c.set(31, 9, st[2])

    # --- Woven Reed Mat Body (x=2..29, y=3..13) ---
    c.hline(2, 29, 3, ch[3])
    c.hline(2, 29, 13, ch[2])
    for x in range(3, 29, 2):
        c.set(x, 3, ch[5])
        c.set(x, 13, ch[4])
    c.vline(2, 4, 12, st[2])
    c.vline(29, 4, 12, ch[2])

    for y in range(4, 13):
        for x in range(3, 29):
            phase = (x + y * 2) % 4
            if phase == 0:
                col = yl[4]
            elif phase == 1:
                col = st[4]
            elif phase == 2:
                col = yl[3]
            else:
                col = st[3]
            c.set(x, y, col)

    # --- Soft Plump Cloth Pillow on left head of mat (x=4..10, y=4..11) ---
    c.vline(11, 5, 11, st[1])
    c.hline(5, 10, 12, st[1])
    # Rounded pillow contour (soft linen tones instead of hard dark box outline)
    c.hline(5, 9, 4, cr[4])
    c.hline(5, 9, 11, kn[2])
    c.vline(4, 5, 10, cr[4])
    c.vline(10, 5, 10, kn[2])
    # Tufted corner ears
    c.set(4, 4, cr[5])
    c.set(10, 4, cr[3])
    c.set(4, 11, cr[3])
    c.set(10, 11, kn[1])
    # Puffed linen interior
    c.fill(5, 5, 9, 10, cr[5])
    c.fill(5, 5, 8, 8, cr[6])
    c.hline(5, 9, 10, cr[3])
    c.vline(9, 6, 10, cr[4])
    # Woven sea-teal stripe sewn near right hem of pillowcase
    c.vline(8, 5, 10, tl[3])
    c.set(8, 5, tl[4])
    c.set(8, 10, tl[2])

    # --- Folded Patterned Island Blanket draped over right half (x=16..28, y=2..14) ---
    c.vline(15, 4, 12, st[1])
    c.hline(17, 27, 2, tl[1])
    c.hline(16, 28, 14, dw[1])
    c.vline(16, 3, 13, tl[1])
    c.vline(28, 3, 13, tl[0])

    c.fill(17, 3, 27, 11, tl[3])
    c.hline(17, 27, 3, tl[4])
    c.vline(17, 3, 11, tl[4])

    c.vline(19, 3, 11, cr[5])
    c.vline(25, 3, 11, cr[5])
    c.set(19, 11, cr[3])
    c.set(25, 11, cr[3])
    c.fill(20, 3, 24, 11, rd[2])
    c.vline(20, 3, 11, rd[3])
    c.vline(24, 3, 11, rd[3])
    for y in range(3, 12):
        if y % 2 == 1:
            c.set(22, y, yl[5])
            c.set(21, y, or_[4])
            c.set(23, y, or_[4])
        else:
            c.set(21, y, cr[5])
            c.set(22, y, rd[4])
            c.set(23, y, cr[5])

    # Front folded cloth thickness layers (y=12..13)
    c.hline(17, 27, 12, tl[2])
    c.hline(19, 25, 12, rd[1])
    c.set(22, 12, or_[3])
    c.hline(17, 27, 13, cr[3])
    c.hline(18, 26, 13, tl[1])
    c.set(17, 12, tl[3])

    c.save("pi-mat-hut")


# ---------------------------------------------------------------------------
# 7. pi-net-rack (32x32) — Slatted harbor wooden drying rack with draped net & floats
# ---------------------------------------------------------------------------
def make_pi_net_rack() -> None:
    c = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    st = P["straw"]
    yl = P["yellow"]
    tl = P["teal"]
    ms = P["moss"]
    or_ = P["orange"]
    rd = P["red"]
    sl = P["steel"]
    kr = P["kuro"]
    ink = P["ink"]

    # --- Open Undercarriage: 3/4 Depth Offset Legs (grounded shadows strictly under legs!) ---
    # Back legs (x=6..8 and x=23..25, y=19..24) + grounded shadow pads
    c.hline(5, 9, 25, kr[0])
    c.hline(23, 27, 25, kr[0])
    for bx in (6, 23):
        c.vline(bx, 19, 24, dw[1])
        c.vline(bx + 1, 19, 24, wd[2])
        c.vline(bx + 2, 19, 24, dw[0])

    # Front legs (x=3..6 and x=25..28, y=18..29) + grounded shadow pads
    c.hline(2, 7, 29, kr[0])
    c.hline(3, 8, 30, kr[0])
    c.hline(24, 29, 29, kr[0])
    c.hline(25, 30, 30, kr[0])

    for fx, lit in [(3, True), (25, False)]:
        c.vline(fx, 18, 29, dw[1])
        c.vline(fx + 1, 19, 29, ch[5] if lit else ch[4])
        c.vline(fx + 2, 19, 29, wd[3] if lit else wd[2])
        c.vline(fx + 3, 18, 29, dw[0])
        if lit:
            c.set(7, 21, wd[3])
            c.set(8, 20, wd[2])
        else:
            c.set(24, 21, wd[2])
            c.set(23, 20, dw[2])

    # --- Slatted Wooden Drying Rack Top Frame (x=1..30, y=4..19) ---
    # Projecting cross-pole ends sticking out 2px left/right at back (y=4..5) & front (y=17..18)
    for ry, hi, lo in [(4, cd[5], cd[3]), (17, ch[6], ch[4])]:
        c.hline(1, 30, ry, dw[1])
        c.hline(1, 30, ry + 1, lo)
        c.hline(2, 29, ry, hi)
        c.set(1, ry, dw[1])
        c.set(30, ry, dw[0])
        c.set(1, ry + 1, dw[1])
        c.set(30, ry + 1, dw[0])
    c.hline(2, 29, 19, dw[0])

    # Left & right side frame timbers (x=3..5 and x=26..28, y=4..18)
    for sx in (3, 26):
        c.vline(sx, 4, 18, dw[1])
        c.vline(sx + 1, 5, 17, cd[5] if sx == 3 else cd[4])
        c.vline(sx + 2, 5, 17, cd[3] if sx == 3 else wd[3])
        c.vline(sx + 3, 4, 18, dw[1])

    # Five open wooden drying slats across y=7, 9, 11, 13, 15 (leaving y=6,8,10,12,14,16 OPEN!)
    for sy in (7, 9, 11, 13, 15):
        c.hline(6, 25, sy, cd[5] if sy < 12 else ch[5])
        c.set(6, sy, cd[6])
        c.set(25, sy, wd[3])
        for x in (6, 7, 8, 23, 24, 25):
            c.set(x, sy + 1, dw[1])

    # Hemp rope corner lashings
    for lx in (4, 27):
        for ly in (4, 17):
            c.set(lx, ly, st[5])
            c.set(lx + 1, ly, st[4])
            c.set(lx, ly + 1, st[3])
            c.set(lx + 1, ly + 1, st[2])

    # --- Diagonal / Asymmetric Billowing Fishing Net draped across slats & hanging down front ---
    # Expose top-right & bottom-left slats more so the diagonal sweep over the open slats reads clearly!
    for y in range(3, 27):
        for x in range(6, 25):
            in_net = False
            if 3 <= y <= 18:
                # Sweeping diagonal/organic net drape: wider in upper-left->lower-center, exposing slats on sides
                left_edge = 7 + max(0, (11 - y) // 3) + (1 if y in (12, 13) else 0)
                right_edge = 23 - max(0, (y - 9) // 3) - (1 if y in (5, 6) else 0)
                if y == 3:
                    in_net = 9 <= x <= 18
                elif left_edge <= x <= right_edge:
                    in_net = True
            else:
                # Two asymmetric catenary swags hanging below front rail (y=19..26)
                swag_l = 26.2 - 0.30 * ((x - 12.0) ** 2)
                swag_r = 23.6 - 0.40 * ((x - 20.0) ** 2)
                max_y = max(swag_l, swag_r)
                if 7 <= x <= 23 and y <= int(max_y):
                    in_net = True

            if not in_net:
                continue

            # Clean 3x3 diamond lattice mesh (connected diagonal cords around wider open holes!)
            # Avoids noisy 1x1 checkerboard dither AND lets wooden slats show through open diamond cells!
            is_cord = ((x + y) % 3 == 0) or ((x - y) % 3 == 0)
            is_fold_ridge = (x + y * 2) % 9 in (0, 1)

            if 17 <= y <= 18:
                # Thick bunched net fold crest wrapping over front rail
                c.set(x, y, tl[4] if is_cord else tl[2])
            elif y == 19:
                c.set(x, y, tl[2] if is_cord else ms[1])
            elif is_fold_ridge and y < 22:
                # Soft bunched net fold highlight/midtone
                c.set(x, y, tl[4] if y < 14 else tl[3])
            elif is_cord:
                if y < 11 and x < 18:
                    col = tl[4] if ((x + y) % 2 == 0) else ms[4]
                elif y <= 16:
                    col = tl[3] if (x % 2 == 0) else ms[3]
                else:
                    col = tl[2] if (x < 16) else ms[2]
                c.set(x, y, col)
            else:
                # Inside open diamond mesh cell: let underlying wooden slats peek through slightly shaded,
                # or leave airy openings in the hanging net fringe!
                existing = c.get(x, y)
                if existing != TRANSPARENT:
                    c.set(x, y, cd[3] if y < 12 else ch[3])
                elif y >= 20:
                    # True open transparent diamond holes in the hanging net!
                    pass
                else:
                    c.set(x, y, ink[0])

    # Outline hanging swag bottom tips cleanly so fringe reads crisp
    for x in range(8, 23):
        for y in range(20, 27):
            if c.get(x, y) != TRANSPARENT and c.get(x, y + 1) == TRANSPARENT and y >= 23:
                c.set(x, y, tl[1])

    # --- Continuous Braided Hemp Headline Rope & Cork / Painted Harbor Floats ---
    rope_path = [
        (8, 4), (9, 5), (11, 5), (13, 6), (15, 7), (17, 7), (19, 6), (21, 5),
        (8, 18), (9, 21), (10, 24), (12, 25), (14, 24), (16, 22), (18, 22), (20, 23), (22, 20),
    ]
    for rx, ry in rope_path:
        c.set(rx, ry, st[5] if ry < 18 else st[4])

    # Plump 3x2 / 2x2 cork & painted floats threaded along the hemp rope
    floats = [
        (10, 4, or_[5], or_[3]),
        (15, 6, rd[4], rd[2]),
        (20, 5, yl[5], or_[4]),
        (8, 19, or_[5], or_[3]),
        (11, 24, rd[4], rd[2]),
        (19, 22, yl[5], or_[4]),
    ]
    for fx, fy, hi, lo in floats:
        c.set(fx, fy, hi)
        c.set(fx + 1, fy, lo)
        c.set(fx, fy + 1, lo)
        c.set(fx + 1, fy + 1, dw[1])

    # Lead sinker weights on bottom fringe
    for wx, wy in [(14, 24), (17, 22)]:
        c.set(wx, wy, sl[4])
        c.set(wx, wy + 1, sl[1])

    c.save("pi-net-rack")


# ---------------------------------------------------------------------------
# 8. pi-nets (16x16) — Broad coiled ground heap of fishing nets, hemp rope & cork floats
# ---------------------------------------------------------------------------
def make_pi_nets() -> None:
    c = Canvas(16, 16)
    dw = P["darkwood"]
    st = P["straw"]
    yl = P["yellow"]
    tl = P["teal"]
    ms = P["moss"]
    or_ = P["orange"]
    rd = P["red"]
    kr = P["kuro"]
    ink = P["ink"]

    # Broad, low, asymmetric ground-pile shadow (x=1..15, y=13..14)
    c.hline(1, 14, 13, kr[0])
    c.hline(2, 15, 14, kr[0])

    # Asymmetric coiled net mound on left-center (x=1..12, y=4..12) + spilled skirt on right (x=11..15, y=8..13)
    row_spans = {
        4: (4, 9),
        5: (3, 11),
        6: (2, 12),
        7: (1, 13),
        8: (1, 14),
        9: (1, 15),
        10: (1, 15),
        11: (2, 15),
        12: (2, 14),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = x in (x0, x1) or y == 4 or y == 12 or (y == 8 and x >= 14)
            if is_edge:
                c.set(x, y, tl[1] if (x + y < 16) else tl[0])
                continue
            # Connected 3-step diamond net cords around clear dark mesh openings (no random 1x1 noise!)
            is_cord = ((x + y) % 3 != 1) and ((x - y) % 3 != 1)
            if is_cord:
                if y <= 7 and x <= 9:
                    col = tl[4] if ((x + y) % 2 == 0) else ms[4]
                elif y <= 10 and x <= 11:
                    col = tl[3]
                else:
                    col = tl[2] if (x % 2 == 0) else ms[2]
                c.set(x, y, col)
            else:
                c.set(x, y, ink[0])

    # Sculpted overlapping net fold crest curving across center of pile
    for fx, fy in [(3, 8), (4, 9), (5, 9), (6, 9), (7, 8), (8, 8)]:
        c.set(fx, fy, tl[0])
        c.set(fx, fy - 1, tl[4])

    # Prominent continuous pale hemp headline rope snaking across top of heap & coiling at bottom-left
    rope_pts = [
        (3, 6), (4, 5), (6, 5), (8, 6), (10, 7), (12, 8), (13, 10), (12, 11),
        (2, 10), (2, 11), (3, 12), (4, 12), (5, 11),
    ]
    for rx, ry in rope_pts:
        c.set(rx, ry, st[5] if ry <= 8 else st[4])

    # Three crisp, larger 3x2 / 2x2 oval floats clearly strung along the headline rope!
    # 1) Upper-left bright orange cork float (x=5..7, y=4..5)
    c.set(5, 4, yl[5])
    c.set(6, 4, or_[5])
    c.set(7, 4, or_[3])
    c.set(5, 5, or_[4])
    c.set(6, 5, or_[3])
    c.set(7, 5, dw[1])

    # 2) Mid-right crimson harbor float (x=9..11, y=6..7)
    c.set(9, 6, rd[5])
    c.set(10, 6, rd[4])
    c.set(11, 6, rd[2])
    c.set(9, 7, rd[3])
    c.set(10, 7, rd[2])
    c.set(11, 7, dw[1])

    # 3) Lower-right golden-orange float resting on spilled net skirt (x=11..13, y=10..11)
    c.set(11, 10, yl[5])
    c.set(12, 10, or_[5])
    c.set(13, 10, or_[3])
    c.set(11, 11, or_[4])
    c.set(12, 11, or_[2])
    c.set(13, 11, dw[1])

    c.save("pi-nets")


# ---------------------------------------------------------------------------
# 9. pi-oar-rack (16x32) — Divided wooden stand box with 3 fanned boat oars (wide blades + slim shafts!)
# ---------------------------------------------------------------------------
def make_pi_oar_rack() -> None:
    c = Canvas(16, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    ak = P["aka"]
    st = P["straw"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cr = P["cream"]
    tl = P["teal"]
    sl = P["steel"]
    kr = P["kuro"]

    # Ground contact shadow beneath corner skids
    c.hline(2, 14, 30, kr[0])
    c.hline(3, 6, 31, kr[0])
    c.hline(11, 14, 31, kr[0])

    # --- Back wooden rim of divided oar stand (drawn behind the oar shafts, y=18..21) ---
    c.hline(2, 13, 18, dw[1])
    c.hline(3, 12, 19, ch[5])
    c.fill(3, 20, 12, 21, dw[0])  # dark open compartment interior!
    c.vline(2, 19, 22, dw[1])
    c.vline(13, 19, 22, dw[0])
    c.vline(3, 19, 21, ch[6])
    c.vline(12, 19, 21, ch[4])

    # --- Three Fanned Upright Boat Oars: Broad Paddle Blades flaring above Slim Shafts! ---
    # Clear transparent gaps between shafts (y=11..18) make the paddle silhouette 100% unmistakable!

    # 1) Center tallest oar (blade x=6..9 at y=1..8 -> slim shaft x=7..8 at y=10..20)
    c.hline(7, 8, 1, dw[1])
    c.hline(6, 9, 2, or_[5])      # copper tip sheathing
    c.set(6, 2, dw[1])
    c.set(9, 2, dw[1])
    for y in range(3, 8):
        c.set(6, y, cd[5])
        c.set(7, y, cd[6])
        c.set(8, y, cd[4])
        c.set(9, y, wd[2])
    # Tapered paddle throat (y=8..9) -> slim shaft (x=7..8, y=10..20)
    c.set(7, 8, cd[6])
    c.set(8, 8, cd[4])
    c.set(7, 9, cd[5])
    c.set(8, 9, wd[3])
    for y in range(10, 21):
        c.set(7, y, cd[5])
        c.set(8, y, wd[2])

    # 2) Left oar fanning slightly outward left (blade x=1..4 at y=3..10 -> slim shaft x=3..4 -> x=4..5 into box)
    c.hline(2, 3, 3, dw[1])
    for y in range(4, 10):
        c.set(1, y, ch[6])
        c.set(4, y, wd[2])
        if y == 5:
            c.set(1, y, rd[4])    # crimson harbor blade stripe
            c.set(2, y, rd[4])
            c.set(3, y, rd[2])
        elif y == 6:
            c.set(1, y, cr[6])    # cream harbor stripe
            c.set(2, y, cr[6])
            c.set(3, y, cr[4])
        else:
            c.set(2, y, ch[7])
            c.set(3, y, ch[5])
    # Tapered paddle neck (y=10..11) -> slim angled shaft descending into left stand slot!
    c.set(2, 10, ch[6])
    c.set(3, 10, ch[4])
    for y in range(11, 22):
        sx = 3 if y < 15 else 4
        c.set(sx, y, ch[6] if y != 15 else st[5])     # rope collar at y=15
        c.set(sx + 1, y, dw[2] if y != 15 else st[2])

    # 3) Right oar fanning slightly outward right (blade x=11..14 at y=4..11 -> slim shaft x=11..12 -> x=10..11)
    c.hline(12, 13, 4, dw[1])
    for y in range(5, 11):
        c.set(11, y, ch[6])
        c.set(14, y, dw[1])
        if y in (7, 8):
            c.set(11, y, tl[4])   # sea-teal harbor blade stripe
            c.set(12, y, tl[3])
            c.set(13, y, tl[1])
        else:
            c.set(12, y, ch[5])
            c.set(13, y, ak[2])
    # Tapered paddle neck (y=11..12) -> slim angled shaft descending into right stand slot!
    c.set(12, 11, ch[5])
    c.set(13, 11, ak[2])
    for y in range(12, 22):
        sx = 11 if y < 16 else 10
        c.set(sx, y, ch[5] if y != 16 else ak[3])     # leather oarlock wrap at y=16
        c.set(sx + 1, y, dw[1])

    # --- Wooden Stand Box Front Rim, Divider & Iron-Bound Crate Body (y=20..30) ---
    c.vline(6, 20, 21, ch[4])
    c.vline(9, 20, 21, ch[3])
    # Crisp 3/4 front wooden lip of stand opening (y=22) + eave shadow (y=23)
    c.hline(2, 13, 22, ch[6])
    c.set(2, 22, dw[1])
    c.set(3, 22, yl[4])
    c.set(13, 22, dw[0])
    c.hline(2, 13, 23, dw[0])

    # Vertical planked box front (x=2..13, y=24..28)
    for y in range(24, 29):
        c.set(2, y, dw[1])
        c.set(3, y, ch[5])
        c.set(4, y, ch[5])
        c.set(5, y, wd[2])
        c.set(6, y, ch[4])
        c.set(7, y, ch[4])
        c.set(8, y, dw[2])
        c.set(9, y, ch[4])
        c.set(10, y, ch[3])
        c.set(11, y, wd[2])
        c.set(12, y, wd[2])
        c.set(13, y, dw[0])

    # Two forged iron binding straps with rivets (y=25 and y=28)
    for sy in (25, 28):
        c.hline(3, 12, sy, sl[2])
        c.set(3, sy, sl[4])
        c.set(4, sy, sl[5])
        c.set(11, sy, sl[3])
        c.set(12, sy, kr[1])

    # Two stout corner feet with recessed kick-space at y=29
    c.hline(2, 5, 29, dw[1])
    c.hline(10, 13, 29, dw[0])
    c.set(3, 29, ch[4])
    c.set(4, 29, ch[3])
    c.set(10, 29, wd[2])
    c.set(11, 29, wd[1])

    # Coiled mooring rope hanging from a wooden peg on left side of box (x=1..2, y=21..25)
    c.set(1, 21, ch[5])
    c.set(1, 22, st[5])
    c.set(1, 23, st[4])
    c.set(1, 24, st[4])
    c.set(2, 25, st[3])
    c.set(1, 25, dw[1])

    c.save("pi-oar-rack")


# ---------------------------------------------------------------------------
# 10. pi-palm (32x48) — Curved ringed coconut palm tree with lush full tropical fronds
# ---------------------------------------------------------------------------
def draw_lush_frond(
    c: Canvas,
    pts: list[tuple[int, int]],
    spine_cols: list[RGBA],
    upper_col: RGBA,
    leaf_hi: RGBA,
    leaf_mid: RGBA,
    leaf_lo: RGBA,
    leaf_dark: RGBA,
    droop: int = 5,
    slant: int = 0,
) -> None:
    """Sculpt a full, lush tropical pinnate palm frond with overlapping angled feather blades."""
    # Interpolate dense spine pixels first so there are zero thin wireframe gaps
    dense: list[tuple[int, int]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps):
            px = int(round(x0 + (x1 - x0) * (s / steps)))
            py = int(round(y0 + (y1 - y0) * (s / steps)))
            if not dense or dense[-1] != (px, py):
                dense.append((px, py))
    if not dense or dense[-1] != pts[-1]:
        dense.append(pts[-1])

    n = len(dense)
    # 1) Upper-side leaflet crest (gives 2-3px lush tropical blade volume above the rib!)
    for i, (sx, sy) in enumerate(dense):
        t = i / max(1, n - 1)
        if 0.12 <= t <= 0.85:
            c.set(sx, sy - 1, upper_col if i % 3 != 2 else leaf_hi)
            if 0.25 <= t <= 0.65 and i % 2 == 0:
                c.set(sx, sy - 2, leaf_mid)

    # 2) Drooping overlapping feather leaflets with serrated tips below the spine
    for i, (sx, sy) in enumerate(dense):
        if i == 0:
            continue
        t = i / max(1, n - 1)
        base_len = int(round(droop * math.sin(t * math.pi * 0.90) + 1.2))
        # Alternate longer serrated feather tip vs shorter inner fill so frond is FULL yet serrated!
        is_serrated_tip = (i % 2 == 1) or (i == n - 1)
        llen = max(1, base_len if is_serrated_tip else max(1, base_len - 2))
        for d in range(1, llen + 1):
            lx = sx + (slant if d >= 3 else 0)
            ly = sy + d
            if d == 1:
                col = leaf_hi if t < 0.72 else leaf_mid
            elif d < llen:
                col = leaf_mid if (t < 0.65 or d <= 2) else leaf_lo
            else:
                col = leaf_lo if not is_serrated_tip else leaf_dark
            c.set(lx, ly, col)

    # 3) Central sunlit curved rachis (frond spine) drawn cleanly across the blade
    for i, (sx, sy) in enumerate(dense):
        ci = min(len(spine_cols) - 1, (i * len(spine_cols)) // max(1, n))
        c.set(sx, sy, spine_cols[ci])


def make_pi_palm() -> None:
    c = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    ak = P["aka"]
    st = P["straw"]
    or_ = P["orange"]
    fl = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    kr = P["kuro"]
    ink = P["ink"]

    # --- Ground Contact Shadow & Fibrous Root Flare (centered in bottom 2x1 blocked row y=32..47) ---
    c.hline(11, 23, 45, kr[0])
    c.hline(12, 22, 46, ink[0])
    c.hline(10, 21, 44, kr[0])

    # --- Sweeping Curved Ringed Coconut Palm Trunk (y=15..44) ---
    # Natural weathered coastal palm bark (cedar + warm cha + straw highlights, curved 3/4 ring scars)
    for y in range(15, 45):
        t = (y - 15) / 29.0
        cx = 15.6 - 3.3 * math.sin(t * math.pi * 0.92) + 0.4 * (t ** 2)
        half_w = 1.9 + 1.4 * (t ** 1.7) + (1.2 if y >= 42 else 0.0)
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))

        is_ring_ridge = (y % 3 == 1)
        if is_ring_ridge and 18 <= y <= 41:
            x0 -= 1

        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, dw[2] if is_ring_ridge else dw[1])
            elif x == x1:
                c.set(x, y, dw[0])
            else:
                rel = (x - x0) / max(1, (x1 - x0))
                # Curved 3/4 ring contour: center dips 1px lower than edges!
                ring_phase = (y - (1 if 0.28 <= rel <= 0.72 else 0)) % 3
                if ring_phase == 0:
                    # Subtle weathered ring scar groove (not zebra-black!)
                    col = cd[3] if rel < 0.42 else (wd[3] if rel < 0.75 else dw[2])
                elif ring_phase == 1:
                    col = st[4] if rel < 0.35 else (cd[5] if rel < 0.65 else wd[3])
                else:
                    col = cd[5] if rel < 0.38 else (ch[5] if rel < 0.68 else wd[2])
                c.set(x, y, col)

    # Root buttress toes & fallen ripe coconut at trunk base (x=11..22, y=42..44)
    c.set(11, 44, cd[4])
    c.set(12, 44, ch[5])
    c.set(15, 44, wd[2])
    c.set(18, 44, wd[2])
    c.fill(20, 42, 22, 44, dw[1])
    c.set(20, 42, ch[6])
    c.set(21, 42, ch[4])
    c.set(20, 43, ch[4])
    c.set(21, 43, ak[2])

    # --- Back Canopy Layer (deep emerald silhouette volume behind crown) ---
    draw_lush_frond(
        c,
        [(15, 13), (12, 9), (8, 6), (4, 6), (2, 8)],
        [fl[3], fl[2], fl[2]],
        fl[3], fl[3], fl[2], fl[1], fl[0],
        droop=4, slant=-1,
    )
    draw_lush_frond(
        c,
        [(16, 13), (20, 9), (24, 6), (27, 7), (30, 9)],
        [fl[3], fl[2], fl[1]],
        fl[2], fl[3], fl[2], fl[1], fl[0],
        droop=4, slant=1,
    )
    # Deep tropical crown shadow pocket behind coconuts
    c.fill(11, 11, 20, 16, fl[0])
    c.fill(12, 10, 19, 14, fl[1])

    # --- Wide Lateral Arching Fronds (sweeping gracefully out to x=1 and x=30) ---
    draw_lush_frond(
        c,
        [(15, 13), (11, 11), (7, 11), (3, 13), (1, 16)],
        [gr[4], fl[5], fl[4]],
        gr[4], fl[5], fl[4], fl[2], fl[0],
        droop=5, slant=-1,
    )
    draw_lush_frond(
        c,
        [(16, 13), (20, 11), (24, 11), (28, 13), (30, 16)],
        [fl[5], lw[4], fl[3]],
        fl[4], lw[5], fl[3], fl[2], fl[0],
        droop=5, slant=1,
    )

    # --- Sunlit High Arching Crown Fronds (upper-left & upper-right) ---
    draw_lush_frond(
        c,
        [(15, 12), (12, 7), (9, 3), (6, 3), (3, 5)],
        [gr[5], gr[4], fl[5]],
        gr[5], fl[6], gr[4], fl[3], fl[1],
        droop=4, slant=-1,
    )
    draw_lush_frond(
        c,
        [(16, 12), (19, 7), (22, 4), (25, 4), (28, 6)],
        [gr[4], fl[5], lw[4]],
        fl[5], fl[5], lw[4], fl[2], fl[0],
        droop=4, slant=1,
    )
    # Central top spear frond arching skyward (y=1..11)
    draw_lush_frond(
        c,
        [(15, 11), (15, 7), (16, 3), (18, 2)],
        [gr[5], fl[6], gr[4]],
        gr[5], fl[6], gr[4], fl[3], fl[1],
        droop=3, slant=1,
    )

    # --- Ripe Golden-Brown Coconut Cluster nestled clearly under the front crown (x=12..19, y=13..18) ---
    coconuts = [
        (12, 14, or_[5], ch[5], ak[2]),  # sunlit left coconut
        (16, 14, or_[4], ch[4], dw[2]),  # right coconut
        (14, 15, or_[5], ak[4], dw[1]),  # front center coconut
    ]
    for nx, ny, hi, mid, lo in coconuts:
        c.fill(nx, ny, nx + 2, ny + 2, dw[1])
        c.set(nx, ny, hi)
        c.set(nx + 1, ny, mid)
        c.set(nx, ny + 1, mid)
        c.set(nx + 1, ny + 1, lo)

    # --- Foreground Drooping Fronds (sweeping forward-left & forward-right around coconuts!) ---
    draw_lush_frond(
        c,
        [(13, 13), (10, 14), (7, 16), (5, 19), (4, 22)],
        [gr[5], gr[4], fl[4]],
        gr[5], fl[6], fl[4], fl[2], fl[0],
        droop=4, slant=-1,
    )
    draw_lush_frond(
        c,
        [(18, 13), (21, 14), (24, 17), (26, 20), (27, 23)],
        [fl[5], lw[4], fl[3]],
        fl[5], lw[5], lw[3], fl[2], fl[0],
        droop=4, slant=1,
    )

    # Crisp sunlit crown heart knot where fronds radiate above the coconuts
    c.set(14, 12, gr[5])
    c.set(15, 12, gr[5])
    c.set(16, 12, fl[5])
    c.set(15, 13, gr[4])

    c.save("pi-palm")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    make_pi_lobster_traps()
    make_pi_log_bench()
    make_pi_low_table_hut()
    make_pi_map_table()
    make_pi_mast_base()
    make_pi_mat_hut()
    make_pi_net_rack()
    make_pi_nets()
    make_pi_oar_rack()
    make_pi_palm()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
