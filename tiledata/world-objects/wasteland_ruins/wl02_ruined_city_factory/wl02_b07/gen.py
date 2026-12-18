#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b07.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b07
Title: 황폐화된 군사 기지·미사일 사일로 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional daylight)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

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
# 1. wl-w02-mil-apc — 64x48px (4x3, Class A)
# 파괴된 장갑차 잔해 — Scorched olive-drab armored personnel carrier hulk with blown hatch.
# ---------------------------------------------------------------------------
def make_mil_apc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    aka = R["aka"]
    crm = R["cream"]
    gls = R["glass"]

    # Heavy ground contact shadow under 6x6 APC chassis
    c.ellipse(32.0, 42.5, 29.0, 3.6, ink[0])
    c.rect(6, 40, 57, 44, ink[0])

    # --- 1) Sloped Armored Hull Body (Pointed nose left x=3, troop rear right x=59) ---
    # 3/4 Top Hull Deck & Sloped Glacis Nose (y=11..22)
    c.poly([(13, 11), (56, 11), (59, 21), (10, 21)], mid[0])
    c.poly([(14, 12), (55, 12), (58, 20), (11, 20)], mid[4])
    c.hline(14, 54, 12, mid[5])  # sunlit back roof chine
    # Sloped left bow glacis armor (x=3..14, y=12..29)
    c.poly([(13, 11), (10, 21), (3, 28), (3, 23), (8, 15)], mid[0])
    c.poly([(12, 13), (10, 20), (4, 26), (4, 23), (9, 16)], mid[5])
    # Armored driver periscope & cracked vision block on bow glacis
    c.rect(9, 16, 12, 18, mid[0])
    c.hline(10, 11, 17, gls[3])
    c.px(5, 24, crm[4])  # shattered headlight housing

    # Upper & Lower Angled Front-Side Armor Plates (x=4..59, y=21..37)
    # Upper inward-angled cheek plate (y=21..27)
    c.poly([(10, 21), (59, 21), (60, 28), (4, 28)], mid[0])
    c.poly([(10, 22), (58, 22), (59, 27), (5, 27)], mid[3])
    c.hline(11, 57, 22, mid[5])  # crisp 3/4 chine ridge highlight
    # Lower hull tub & wheel-well skirt (y=28..37)
    c.poly([(4, 28), (60, 28), (58, 37), (7, 37)], mid[0])
    c.poly([(5, 29), (59, 29), (57, 36), (8, 36)], mid[2])
    c.hline(6, 58, 29, mid[1])  # shadow crease under side chine

    # Engine louver grille on forward top deck (x=15..22, y=14..18) & rear troop roof hatch (x=45..54)
    c.rect(15, 14, 22, 18, mid[1])
    for gx in range(16, 22, 2):
        c.vline(gx, 15, 17, kur[0])
    c.rect(45, 13, 54, 18, mid[2])
    c.frame(45, 13, 54, 18, mid[0])
    c.hline(46, 53, 14, mid[5])

    # Faded white military tactical star & serial stencil on side armor (x=40..47, y=23..27)
    c.px(43, 23, crm[4])
    c.hline(41, 45, 24, crm[3])
    c.hline(42, 44, 25, crm[4])
    c.px(42, 26, crm[2])
    c.px(44, 26, crm[2])
    # Firing ports along troop compartment side
    for fp_x in (22, 37, 50):
        c.rect(fp_x, 24, fp_x + 2, 25, kur[0])
        c.px(fp_x + 1, 23, mid[5])

    # --- 2) Blown-Open Charred Turret Ring & Flipped Hatch Lid (x=25..39, y=4..21) ---
    # Scorched blast soot fan across top deck & side plate around turret!
    c.ellipse(31.0, 17.5, 9.0, 4.5, asp[1])
    c.ellipse(31.0, 17.5, 6.8, 3.2, kur[1])
    c.poly([(26, 21), (36, 21), (38, 32), (24, 30)], asp[1])
    c.poly([(28, 21), (34, 21), (35, 29), (27, 28)], kur[0])
    # Rust & burnt orange heat oxidation around blast hole
    c.px(26, 23, cha[4])
    c.px(35, 24, aka[4])
    c.px(25, 18, cha[3])

    # Low turret ring collar & gaping dark blown interior cavity (cx=31, cy=16)
    c.ellipse(31.0, 16.0, 6.2, 3.2, kur[0])
    c.ellipse(31.0, 15.8, 5.2, 2.3, mid[2])
    c.ellipse(31.0, 16.0, 3.8, 1.6, ink[0])  # pitch-dark blown hatch opening
    # Twisted stub of broken autocannon barrel pointing left-up (x=19..26, y=12..15)
    c.line(26, 15, 19, 13, kur[0])
    c.line(26, 14, 19, 12, stl[3])
    # Blown heavy circular armor hatch lid flipped violently upright-back (x=31..39, y=4..14)
    c.poly([(31, 14), (33, 5), (39, 6), (37, 15)], kur[0])
    c.poly([(32, 13), (34, 6), (38, 7), (36, 14)], mid[3])
    c.line(33, 6, 32, 13, mid[5])
    c.rect(34, 9, 36, 11, cha[3])  # rusted inner hatch pad

    # --- 3) Three Heavy 6x6 Armored Combat Wheels (Front x=13 flat/blown, Mid x=31, Rear x=48) ---
    for idx, wx in enumerate((13, 31, 48)):
        # Dark wheel-arch recess cut into lower hull
        c.ellipse(wx, 36.0, 7.2, 5.8, kur[0])
        if idx == 0:
            # Blown/collapsed shredded front tire sitting flat on rim!
            c.ellipse(wx, 38.0, 6.5, 4.5, asp[0])
            c.ellipse(wx, 38.0, 5.4, 3.6, asp[2])
            c.rect(wx - 6, 40, wx + 6, 42, asp[1])  # flattened rubber pancake
            c.ellipse(wx, 37.5, 3.2, 2.6, cha[3])   # rusted armored hub
            c.px(wx - 1, 37, aka[5])
        else:
            # Intact heavy treaded military combat tire
            c.ellipse(wx, 37.2, 6.2, 5.5, kur[0])
            c.ellipse(wx, 37.2, 5.2, 4.5, asp[2])
            # Knobby tire lugs around top-left arc
            for lx_o, ly_o in ((-4, -3), (-2, -4), (0, -4), (2, -4), (-5, -1), (-5, 1)):
                c.px(wx + lx_o, 37 + ly_o, asp[4])
            # Olive-drab armored hubcap & planetary axle bolt boss
            c.ellipse(wx, 37.2, 3.0, 2.6, mid[0])
            c.ellipse(wx, 37.2, 2.2, 1.8, mid[3])
            c.px(wx - 1, 36, mid[5])
            c.px(wx, 37, cha[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-mil-rad — 64x48px (4x3, Class A)
# 군용 이동식 레이더 트레일러 — Wheeled military radar trailer with angled slotted dish.
# ---------------------------------------------------------------------------
def make_mil_rad() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mid = R["midori"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow under trailer frame, tow hitch & outrigger jacks
    c.ellipse(33.0, 42.5, 28.0, 3.4, ink[0])
    c.rect(4, 41, 57, 44, ink[0])

    # --- 1) Tow Hitch Tongue (left x=2..12) & Stabilizer Outrigger Jacks ---
    c.poly([(3, 35), (12, 33), (12, 36), (3, 37)], kur[0])
    c.line(4, 35, 11, 34, stl[4])
    c.ellipse(3.5, 36.0, 1.8, 1.4, stl[3])  # lunette tow ring
    # Front-left & rear-right fold-down screw jack legs planted on ground (x=10 & x=54)
    for jx in (10, 54):
        c.rect(jx - 1, 33, jx + 1, 42, kur[0])
        c.vline(jx, 34, 41, stl[4])
        c.hline(jx - 2, jx + 2, 42, cha[4])  # rusted foot pad

    # --- 2) Olive-Drab Trailer Equipment Shelter & Generator Box (x=11..53, y=20..37) ---
    c.rect(11, 20, 53, 37, mid[0])
    # 3/4 Top Deck of Trailer Shelter (x=12..52, y=21..26)
    c.rect(12, 21, 52, 26, mid[4])
    c.hline(12, 52, 21, mid[5])
    c.hline(12, 52, 27, mid[0])  # top-front edge crease
    # Front Vertical Equipment Panels & Generator Louvers (x=12..52, y=28..35)
    c.rect(12, 28, 52, 35, mid[2])
    c.hline(12, 52, 28, mid[4])
    # Left diesel generator louver grille (x=14..23, y=29..34)
    c.rect(14, 29, 23, 34, kur[1])
    for ly in (30, 32):
        c.hline(15, 22, ly, stl[3])
    # Center control access hatch with dead warning beacon & gauges (x=26..37, y=29..34)
    c.frame(26, 29, 37, 34, mid[0])
    c.rect(28, 30, 30, 32, ibu[5])  # analog meter
    c.px(34, 30, red[3])  # dead status indicator
    c.px(34, 32, yel[4])
    # Right cable reel compartment & rust streaks (x=40..50, y=29..34)
    c.frame(40, 29, 50, 34, mid[0])
    c.rect(43, 30, 48, 33, cha[3])
    c.px(44, 31, aka[5])
    # Yellow/black hazard stripe bumper bar along trailer frame sill (y=36)
    for hx in range(12, 52):
        c.px(hx, 36, yel[4] if (hx // 2) % 2 == 0 else kur[0])

    # Two Military Trailer Wheels (x=21 and x=43, y=34..43)
    for wx in (21, 43):
        c.ellipse(wx, 38.5, 5.5, 4.8, kur[0])
        c.ellipse(wx, 38.5, 4.4, 3.8, asp[2])
        c.px(wx - 3, 36, asp[4])
        c.px(wx - 1, 35, asp[4])
        c.ellipse(wx, 38.5, 2.2, 1.8, mid[3])
        c.px(wx, 38, stl[4])

    # --- 3) Rotating Azimuth Turret & Angled Slotted Radar Dish Array (x=14..52, y=2..24) ---
    # Turret pedestal gearbox mounted on center of trailer roof (x=27..37, y=16..24)
    c.ellipse(32.0, 23.5, 6.2, 2.2, mid[0])
    c.ellipse(32.0, 23.2, 5.2, 1.5, mid[3])
    c.rect(28, 16, 36, 23, mid[0])
    c.rect(29, 17, 35, 22, mid[3])
    c.vline(30, 17, 22, mid[5])
    c.rect(33, 18, 35, 21, cha[3])  # rusted elevation gear housing

    # Wide Angled Slotted Phased/Waveguide Radar Dish Tilted Up-Left (x=15..51, y=3..18)
    # Dish outer octagonal/curved steel frame tilted in 3/4 view
    dish_outer = [(18, 4), (47, 2), (51, 8), (48, 16), (19, 18), (15, 12)]
    dish_inner = [(19, 5), (46, 3), (49, 8), (47, 15), (20, 17), (17, 12)]
    c.poly(dish_outer, kur[0])
    c.poly(dish_inner, mid[3])
    # Sunlit top bevel rim of radar dish
    c.line(18, 5, 46, 3, ibu[6])
    c.line(16, 12, 19, 5, ibu[5])
    # Slotted horizontal waveguide grille rows across dish face!
    for ry in range(6, 16, 2):
        xl_s = 19 + abs(ry - 11) // 2
        xr_s = 47 - abs(ry - 10) // 2
        for sx in range(xl_s, xr_s):
            if sx % 3 != 0:
                c.px(sx, ry, kur[1])  # dark waveguide slot
            else:
                c.px(sx, ry, ibu[5])  # metallic rib bridge
        c.hline(xl_s, xr_s, ry + 1, mid[4] if ry < 11 else mid[2])

    # Weathering rust patch on right wing of radar dish
    c.poly([(41, 5), (47, 5), (48, 11), (42, 10)], cha[4])
    c.px(44, 6, aka[5])

    # Feed-horn boom arm projecting forward-left from dish center to receiver horn (x=12..32, y=8..14)
    c.line(33, 12, 14, 9, kur[0])
    c.line(33, 11, 14, 8, stl[5])
    c.line(27, 16, 14, 9, stl[3])  # lower tripod support strut
    # Feed-horn waveguide box at tip (x=11..15, y=7..10)
    c.rect(11, 7, 15, 10, kur[0])
    c.rect(12, 8, 14, 9, cha[5])
    c.px(12, 8, aka[6])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-mil-snd — 64x32px (4x2, Class B)
# 모래주머니 기관총 진지 — Curved wall of weathered sandbags reinforcing a firing trench.
# ---------------------------------------------------------------------------
def make_mil_snd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    soi = R["soil"]
    ear = R["earth"]
    yel = R["yellow"]
    cha = R["cha"]
    wod = R["wood"]
    flw = R["floorwood"]
    mid = R["midori"]

    # Ground contact shadow around crescent sandbag wall
    c.ellipse(32.0, 25.5, 29.5, 4.8, ink[0])

    # --- Recessed Interior Firing Trench Pit Behind Sandbag Wall (x=8..55, y=5..17) ---
    c.ellipse(32.0, 12.0, 23.5, 6.2, soi[0])
    c.ellipse(32.0, 12.5, 21.5, 5.0, soi[1])
    # Wooden trench duckboard planks & olive ammo box inside firing pit
    c.rect(17, 10, 45, 14, wod[0])
    for px0 in range(18, 44, 4):
        c.rect(px0, 11, px0 + 2, 13, flw[2])
    # Olive steel ammo can & scattered spent brass shell casings on trench floor
    c.rect(39, 8, 45, 12, mid[0])
    c.rect(40, 9, 44, 11, mid[3])
    c.hline(40, 44, 9, mid[5])
    for bx, by in ((22, 12), (24, 11), (25, 13), (28, 12)):
        c.px(bx, by, cha[7])

    # Helper to stamp a plump 3/4 weathered burlap sandbag at (cx, cy, w=8, h=4)
    def draw_sandbag(bx: int, by: int, tone: int = 0) -> None:
        c.rect(bx - 4, by - 2, bx + 4, by + 2, yel[0])
        top_c = yel[4] if tone == 0 else (ear[4] if tone == 1 else cha[6])
        mid_c = yel[3] if tone == 0 else (ear[2] if tone == 1 else yel[2])
        bot_c = yel[1] if tone == 0 else (ear[0] if tone == 1 else cha[3])
        c.hline(bx - 3, bx + 3, by - 1, top_c)  # 3/4 sunlit bag top
        c.hline(bx - 3, bx + 3, by, mid_c)      # rounded front belly
        c.hline(bx - 3, bx + 3, by + 1, bot_c)  # lower bag crease
        c.px(bx - 3, by - 1, yel[5])            # top-left burlap highlight
        c.px(bx + 3, by, yel[0])                # tied bag cinch neck knot

    # --- Curved 3-Course Crescent Sandbag Parapet Wall ---
    # Back-wing ends curving northward at left (x=6..14) and right (x=49..57)
    for side_x, side_y in ((8, 11), (55, 11), (7, 14), (56, 14)):
        draw_sandbag(side_x, side_y, tone=1)

    # Course 1 (Bottom foundation course curving across front: y=21..25)
    bot_row = [(9, 19), (17, 22), (25, 24), (33, 24), (41, 24), (49, 22), (55, 19)]
    for i, (sx, sy) in enumerate(bot_row):
        draw_sandbag(sx, sy, tone=(i + 1) % 3)

    # Course 2 (Middle staggered course: y=17..21)
    mid_row = [(8, 16), (14, 19), (22, 21), (30, 21), (38, 21), (46, 20), (53, 17)]
    for i, (sx, sy) in enumerate(mid_row):
        draw_sandbag(sx, sy, tone=i % 3)

    # Course 3 (Top parapet course WITH central firing embrasure gap at x=26..37!)
    top_row = [(12, 15), (20, 17), (43, 17), (51, 14)]
    for i, (sx, sy) in enumerate(top_row):
        draw_sandbag(sx, sy, tone=(i + 2) % 3)

    # --- Abandoned Heavy Machine Gun & Bipod Mounted in Central Embrasure (x=25..37, y=10..23) ---
    # Rusted gun receiver box sitting on center sandbags (x=28..34, y=13..17)
    c.rect(28, 13, 34, 17, kur[0])
    c.rect(29, 14, 33, 16, stl[2])
    c.hline(29, 32, 14, stl[4])
    # Perforated cooling jacket & heavy barrel jutting forward-down-left over sandbags (x=21..30, y=16..22)
    c.line(29, 16, 21, 21, kur[0])
    c.line(29, 15, 21, 20, stl[4])
    c.line(30, 16, 22, 21, kur[2])
    # Splayed bipod legs resting on Course 2 sandbags
    c.line(26, 18, 24, 21, kur[0])
    c.line(26, 18, 29, 21, kur[0])
    # Rusted ammo belt draping out right side of receiver
    for ax in range(34, 38):
        c.px(ax, 15 + (ax - 34) // 2, cha[5] if ax % 2 == 0 else kur[1])

    # Ripped front sandbag spilling pale sand pile onto ground at front-left (x=15..22, y=25..28)
    c.ellipse(18.5, 26.8, 3.8, 1.5, ear[2])
    c.hline(17, 20, 26, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-mil-hdg — 32x32px (2x2, Class C)
# 대전차 장애물(체코 고슴도치) — Crossed welded steel I-beam anti-tank hedgehog barrier.
# ---------------------------------------------------------------------------
def make_mil_hdg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]

    # Three-point ground contact shadow connecting the 3 planted girder feet
    c.ellipse(16.0, 26.2, 12.0, 3.2, ink[0])
    c.poly([(5, 26), (17, 23), (27, 26), (16, 29)], ink[0])

    def draw_girder(x0: int, y0: int, x1: int, y1: int, rust_bias: bool = False) -> None:
        # Thick 4px structural steel L/I-beam with dark outline, sunlit top flange, dark web & rust
        c.poly([(x0 - 2, y0), (x0 + 2, y0 - 1), (x1 + 2, y1 - 1), (x1 - 2, y1 + 1)], kur[0])
        c.line(x0 - 1, y0, x1 - 1, y1, ibu[6] if not rust_bias else cha[5])  # bright top-left flange edge
        c.line(x0, y0, x1, y1, stl[4] if not rust_bias else aka[4])          # flange face
        c.line(x0 + 1, y0, x1 + 1, y1, stl[1] if not rust_bias else cha[2])  # inner I-beam web shadow
        # Square notched anti-slip beam foot plates at both ends
        for ex, ey in ((x0, y0), (x1, y1)):
            c.rect(ex - 2, ey - 1, ex + 2, ey + 1, kur[0])
            c.hline(ex - 1, ex + 1, ey - 1, stl[5])
            c.hline(ex - 1, ex + 1, ey, cha[3] if rust_bias else stl[3])

    # Beam 1: Back-top-left (7, 6) to Front-bottom-right foot (25, 26)
    draw_girder(7, 6, 25, 26, rust_bias=False)
    # Beam 2: Back-center foot (17, 23) shooting up-forward-left/vertical to (14, 4)
    draw_girder(14, 4, 18, 24, rust_bias=True)
    # Beam 3: Upper-right (25, 7) down-left to Front-left planted foot (6, 26)
    draw_girder(25, 7, 6, 26, rust_bias=False)

    # Heavy Central Welded Gusset Plate & Rusted Rivets at 3-Beam Intersection (x=12..19, y=13..19)
    c.poly([(12, 15), (16, 12), (20, 15), (18, 19), (13, 19)], kur[0])
    c.poly([(13, 15), (16, 13), (19, 15), (17, 18), (14, 18)], cha[3])
    c.hline(14, 17, 14, cha[5])
    # 4 bright steel/rust rivet heads on gusset plate
    for rx, ry in ((14, 15), (17, 15), (14, 17), (17, 17)):
        c.px(rx, ry, stl[5] if (rx + ry) % 2 == 0 else aka[5])

    # Snagged loop of rusted barbed wire wrapped between beams
    c.line(9, 13, 21, 11, stl[3])
    c.px(12, 12, ibu[6])
    c.px(19, 11, ibu[6])
    c.line(10, 21, 22, 22, cha[4])
    c.px(15, 21, stl[5])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-mil-msl — 64x48px (4x3, Class A)
# 녹슨 미사일 발사 레일 — Abandoned angled missile launcher frame with empty tube cradle.
# ---------------------------------------------------------------------------
def make_mil_msl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mid = R["midori"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground contact shadow under splayed cruciform launcher pedestal
    c.ellipse(31.0, 42.0, 27.5, 4.0, ink[0])

    # --- 1) Cruciform Outrigger Stabilizer Base & Azimuth Turntable (x=6..56, y=31..44) ---
    # 4 splayed outrigger beams with yellow/black hazard leveling pads
    outriggers = [
        (28, 36, 9, 41),   # front-left leg
        (34, 36, 53, 41),  # front-right leg
        (27, 34, 13, 32),  # back-left leg
        (35, 34, 49, 32),  # back-right leg
    ]
    for x0, y0, x1, y1 in outriggers:
        c.line(x0, y0 + 1, x1, y1 + 1, kur[0])
        c.line(x0, y0, x1, y1, mid[2])
        c.line(x0, y0 - 1, x1, y1 - 1, mid[4])
        # Outrigger leveling foot pad
        c.rect(x1 - 3, y1 - 1, x1 + 3, y1 + 2, kur[0])
        for hx in range(x1 - 2, x1 + 3):
            c.px(hx, y1, yel[4] if hx % 2 == 0 else kur[1])

    # Central circular steel azimuth turntable ring (cx=31, cy=36)
    c.ellipse(31.0, 36.0, 10.5, 4.0, kur[0])
    c.ellipse(31.0, 35.6, 9.2, 3.1, stl[2])
    c.ellipse(31.0, 35.2, 7.2, 2.2, mid[3])
    c.hline(25, 36, 34, mid[5])

    # Twin A-frame trunnion cheeks & hydraulic elevation cylinder (x=23..39, y=21..35)
    c.poly([(24, 35), (27, 21), (32, 21), (33, 35)], mid[0])
    c.poly([(25, 34), (28, 22), (31, 22), (32, 34)], mid[3])
    c.line(25, 34, 28, 22, mid[5])
    # Chrome/rusted hydraulic elevation piston rod on right (from (36,34) up to (41,18))
    c.line(35, 34, 40, 18, kur[0])
    c.line(36, 34, 41, 18, ibu[6])
    c.line(37, 34, 39, 26, cha[3])  # lower cylinder sleeve

    # --- 2) Scorched Rear Blast Deflector Shield at Lower-Left (x=5..17, y=22..37) ---
    c.poly([(5, 27), (11, 22), (17, 33), (11, 37)], kur[0])
    c.poly([(6, 27), (11, 23), (16, 33), (11, 36)], cha[2])
    c.line(6, 27, 11, 23, stl[4])
    # Soot & exhaust burn center on deflector plate
    c.poly([(9, 26), (12, 25), (14, 31), (10, 33)], kur[1])

    # --- 3) Angled Empty Missile Launch Rail & Open Ribbed Cradle (~26 deg up-right, x=11..58, y=4..31) ---
    # Main lower box-girder launch rail beam running from (11, 26) up to (57, 7)
    c.poly([(10, 26), (56, 7), (58, 12), (12, 31)], kur[0])
    c.poly([(11, 26), (56, 8), (57, 11), (12, 30)], mid[2])
    c.line(11, 26, 56, 8, mid[5])   # sunlit top girder edge
    c.line(12, 28, 56, 10, cha[3])  # rusted truss core
    # Truss cutouts along launch beam
    for tx in range(16, 53, 6):
        ty = 26 - int((tx - 12) * 18 / 44)
        c.rect(tx, ty + 1, tx + 2, ty + 2, kur[0])

    # Empty Half-Cylinder / U-Cradle Guide Shoe & 5 Open Circular Booster Clamp Rings!
    # Back upper guide rail (empty interior dark trough visible between upper & lower rails!)
    c.poly([(13, 20), (54, 3), (56, 7), (15, 24)], kur[0])
    c.line(14, 20, 54, 4, mid[4])
    # Dark hollow empty missile trough shadow showing no missile is loaded
    c.poly([(14, 22), (55, 5), (56, 8), (13, 25)], kur[1])
    c.line(15, 23, 54, 7, stl[3])  # inner stainless launch guide shoe T-track!

    # 5 Curved C-Shaped Open Missile Retainer Cradle Rings Arched Over the Empty Rail
    for frac in (0.12, 0.34, 0.56, 0.78, 0.95):
        rx = int(round(14 + frac * 40))
        ry = int(round(23 - frac * 17))
        # Open U/C-clamp ring showing empty sky/trough through the clamp
        c.poly([(rx - 2, ry - 4), (rx + 1, ry - 5), (rx + 3, ry + 3), (rx, ry + 4)], kur[0])
        c.line(rx - 1, ry - 4, rx + 1, ry + 3, cha[5] if frac in (0.34, 0.78) else ibu[5])
        c.px(rx, ry - 4, aka[5] if frac in (0.34, 0.78) else stl[6])

    # Dangling severed umbilical control cable hanging under mid-rail (x=25..29, y=24..34)
    c.line(25, 24, 23, 31, kur[0])
    c.line(23, 31, 26, 34, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-mil-tnt — 64x48px (4x3, Class A)
# 찢어진 군용 지휘 텐트 — Sagging olive canvas command tent with bent aluminum poles.
# ---------------------------------------------------------------------------
def make_mil_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    yel = R["yellow"]
    wod = R["wood"]
    flw = R["floorwood"]

    # Ground contact shadow beneath tent footprint & side guy-wire stakes
    c.ellipse(32.0, 42.2, 29.0, 3.8, ink[0])
    c.rect(7, 40, 56, 44, ink[0])

    # --- 1) Sagging 3/4 A-Frame Olive Canvas Roof Plane (x=7..56, y=5..25) ---
    # Ridge pole sags in the middle (y=6 at ends x=14/49, sagging down to y=9 at x=32)
    def y_ridge(x: int) -> int:
        t = (x - 13) / 37.0
        t = max(0.0, min(1.0, t))
        return int(round(6 + 3.2 * math.sin(t * math.pi)))

    # Main 3/4 front-facing sagging roof slope (ridge y_ridge(x) down to front eave y_eave(x))
    for x in range(9, 55):
        # Tapered ends at left gable (x=9..14) and right gable (x=49..54)
        if x < 14:
            yt = 19 - (x - 9) * 2
        elif x > 49:
            yt = 7 + (x - 49) * 2
        else:
            yt = y_ridge(x)
        yb = 22 + int(round(2.2 * math.sin(((x - 9) / 45.0) * math.pi)))

        c.px(x, yt, mid[0])
        c.px(x, yb, mid[0])
        rib_seam = ((x - 14) % 9 == 0 and 14 <= x <= 50)
        for y in range(yt + 1, yb):
            rel = (y - yt) / max(1, yb - yt)
            if rib_seam:
                col = mid[2]
            elif rel < 0.30:
                col = mid[5] if x < 36 else mos[3]
            elif rel < 0.72:
                col = mid[4] if x < 40 else mid[3]
            else:
                col = mid[3] if x < 34 else mid[2]
            c.px(x, y, col)

    # Exposed bent aluminum ridge pole peeking along sagging crest (x=13..50)
    for x in range(13, 51):
        yr = y_ridge(x)
        c.px(x, yr, mid[0])
        if x in (13, 14, 26, 27, 28, 29, 30, 49, 50):
            c.px(x, yr + 1, ibu[6])  # shiny bent aluminum pole exposed through worn ridge!

    # Large jagged tear in upper-left roof canvas (x=17..26, y=10..18) exposing dark rafters & aluminum rib!
    tear_pts = [(18, 11), (25, 10), (27, 15), (22, 18), (17, 16)]
    c.poly(tear_pts, mid[0])
    c.poly([(19, 12), (24, 11), (25, 15), (22, 17), (18, 15)], ink[0])
    c.line(20, 11, 23, 17, ibu[5])  # bent internal aluminum frame rafter visible inside tear
    c.hline(19, 24, 17, mos[4])     # frayed faded canvas flap curl below tear

    # --- 2) Front Vertical Canvas Walls & Parted Command Entrance Flaps (x=8..55, y=22..42) ---
    for x in range(9, 55):
        ye = 22 + int(round(2.2 * math.sin(((x - 9) / 45.0) * math.pi)))
        c.px(x, ye, mos[4])  # front eave Trim catchlight
        c.px(x, ye + 1, mid[0])
        for y in range(ye + 2, 42):
            if 25 <= x <= 38:
                continue  # open center doorway
            fold = ((x + y // 4) % 6 == 0)
            if x < 25:
                col = mid[1] if fold else mid[2]
            else:
                col = mid[0] if fold else mid[1]
            c.px(x, y, col)
        c.px(x, 42, mid[0])

    # Dark Command Tent Interior & Corner of Wooden Tactical Map Table inside Doorway (x=25..38, y=24..42)
    c.rect(25, 24, 38, 42, ink[0])
    # Glimpse of wooden tactical field table & map inside dark tent
    c.rect(28, 32, 36, 36, wod[0])
    c.hline(29, 35, 33, flw[3])
    c.hline(30, 34, 32, yel[4])  # unfolded paper map edge on table
    # Tied-back triangular olive canvas entrance flaps flanking doorway (x=22..26 and x=37..41)
    c.poly([(25, 24), (21, 36), (25, 42), (26, 33)], mid[0])
    c.poly([(25, 25), (22, 36), (25, 41)], mos[3])
    c.poly([(38, 24), (42, 36), (38, 42), (37, 33)], mid[0])
    c.poly([(38, 25), (41, 36), (38, 41)], mid[3])

    # Faded khaki military cross/command insignia patch on left front canvas wall
    c.rect(14, 29, 19, 34, mos[2])
    c.hline(15, 18, 31, yel[4])
    c.vline(16, 30, 33, yel[4])

    # --- 3) Bent Aluminum Side Eave Poles, Stakes & Sagging Guy Ropes (Left x=2..9, Right x=54..61) ---
    # Left kinked aluminum support pole & guy rope to dirt peg
    c.line(9, 21, 7, 31, ibu[5])
    c.line(7, 31, 8, 41, ibu[4])  # visibly kinked aluminum pole!
    c.line(9, 22, 3, 39, yel[3])  # guy rope
    c.vline(3, 38, 41, cha[4])    # iron tent stake
    # Right bent aluminum pole & guy rope
    c.line(54, 21, 56, 32, ibu[5])
    c.line(56, 32, 55, 41, ibu[3])
    c.line(54, 22, 60, 39, yel[2])
    c.vline(60, 38, 41, cha[4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-mil-ful — 48x32px (3x2, Class C)
# 군용 제리캔 연료 집적소 — Stacked olive and red metal jerrycans on a wooden pallet.
# ---------------------------------------------------------------------------
def make_mil_ful() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    mid = R["midori"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]

    # Ground contact shadow under wooden pallet + tipped right jerrycan
    c.ellipse(24.0, 27.2, 21.0, 3.2, ink[0])
    c.rect(4, 25, 44, 28, ink[0])

    # --- 1) 3/4 Slatted Wooden Cargo Pallet (x=4..39, y=19..28) ---
    c.rect(4, 19, 39, 27, dwd[0])
    # Top pallet deck slats (y=20..23)
    for py, pcol in ((20, flw[4]), (21, ced[3]), (22, dwd[1]), (23, flw[3])):
        c.hline(5, 38, py, pcol)
    # Front pallet stringer lip & 3 forklift runner blocks with dark fork pockets (y=24..27)
    c.hline(5, 38, 24, wod[3])
    c.rect(5, 25, 38, 26, ink[0])  # dark forklift fork tunnels
    for bx in (5, 20, 34):
        c.rect(bx, 25, bx + 4, 27, dwd[0])
        c.rect(bx + 1, 25, bx + 3, 26, ced[3])

    # Helper to draw a crisp 3/4 stamped-steel 20L military jerrycan (w=8, h=13)
    def draw_jerrycan(x0: int, y0: int, is_red: bool) -> None:
        out = mpl[0] if is_red else mid[0]
        top_hi = red[4] if is_red else mid[5]
        top_md = red[3] if is_red else mid[4]
        body_lt = red[3] if is_red else mid[3]
        body_md = mpl[3] if is_red else mid[2]
        body_dk = mpl[1] if is_red else mid[1]

        # Can body & 3/4 top shoulder
        c.rect(x0, y0 + 2, x0 + 7, y0 + 12, out)
        c.rect(x0 + 1, y0 + 2, x0 + 6, y0 + 4, top_md)
        c.hline(x0 + 1, x0 + 6, y0 + 2, top_hi)
        # Triple-bar top carry handle + brass/steel spout cap on left shoulder
        c.rect(x0 + 2, y0, x0 + 6, y0 + 2, out)
        c.hline(x0 + 3, x0 + 5, y0 + 1, top_hi)
        c.px(x0 + 1, y0 + 1, cha[6] if is_red else stl[5])  # screw spout cap

        # Front vertical face with iconic stamped X-indent ribs (y0+5 .. y0+11)
        c.rect(x0 + 1, y0 + 5, x0 + 6, y0 + 11, body_md)
        c.vline(x0 + 1, y0 + 5, y0 + 11, body_lt)
        c.vline(x0 + 6, y0 + 5, y0 + 11, body_dk)
        # Stamped X reinforcement cross on side of jerrycan
        c.line(x0 + 2, y0 + 6, x0 + 5, y0 + 10, body_dk)
        c.line(x0 + 5, y0 + 6, x0 + 2, y0 + 10, body_lt)
        c.rect(x0 + 3, y0 + 8, x0 + 4, y0 + 8, top_hi)  # center X boss

    # --- 2) Back Row & Front Row Stacked Jerrycans on Pallet ---
    # Back row (4 cans, y=6..18): Olive, Red, Olive, Olive
    draw_jerrycan(6, 6, is_red=False)
    draw_jerrycan(14, 5, is_red=True)
    draw_jerrycan(22, 6, is_red=False)
    draw_jerrycan(30, 6, is_red=False)

    # Front row (3 cans staggered lower in 3/4 depth, y=10..22): Red, Olive, Olive
    draw_jerrycan(8, 10, is_red=True)
    draw_jerrycan(17, 10, is_red=False)
    draw_jerrycan(26, 10, is_red=False)

    # Canvas tie-down strap & rusted ratchet buckle cinching front cans (y=16)
    c.hline(8, 34, 16, yel[2])
    c.hline(9, 25, 16, yel[3])
    c.rect(20, 15, 21, 17, stl[4])  # steel strap buckle

    # --- 3) Tipped Red Fuel Jerrycan Resting Diagonally Against Right Side of Pallet (x=35..44, y=16..27) ---
    c.poly([(37, 15), (44, 18), (42, 27), (35, 25)], mpl[0])
    c.poly([(38, 16), (43, 18), (41, 26), (36, 24)], red[2])
    c.line(38, 16, 43, 18, red[4])
    c.line(37, 18, 41, 24, mpl[1])
    c.line(41, 18, 37, 24, red[3])
    c.px(39, 15, cha[6])  # brass fuel spout cap

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-mil-wir — 64x32px (4x2, Class B)
# 윤형 철조망 방어선 — Coiled concertina razor-wire obstacle pegged into dirt.
# ---------------------------------------------------------------------------
def make_mil_wir() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    soi = R["soil"]
    ear = R["earth"]
    yel = R["yellow"]
    red = R["red"]

    # Compacted dirt berm strip & contact shadow beneath wire coils (x=3..60, y=22..28)
    c.ellipse(32.0, 25.5, 28.5, 3.2, ink[0])
    for x in range(5, 59):
        c.hline(x, x, 24, soi[1] if x % 3 == 0 else ear[0])
        c.hline(x, x, 25, ink[0])
    # Wooden/iron ground anchor pegs pinning bottom wire loops
    for px_p in (8, 20, 32, 44, 55):
        c.rect(px_p, 24, px_p + 1, 27, kur[0])
        c.px(px_p, 24, cha[5])

    # --- 4 Angled Rusted Steel Angle-Iron Fence Pickets Supporting the Wire (x=10, 25, 39, 53) ---
    for idx, sx in enumerate((10, 25, 39, 53)):
        lean = -1 if idx % 2 == 0 else 1
        c.line(sx, 26, sx + lean * 2, 5, kur[0])
        c.line(sx + 1, 26, sx + 1 + lean * 2, 5, cha[4] if idx % 2 == 1 else stl[3])
        c.px(sx + 1 + lean * 2, 5, aka[5] if idx % 2 == 1 else stl[5])

    # Helper to draw one crisp hollow elliptical concertina razor-wire coil loop (no solid blob!)
    def draw_coil(cx: float, cy: float, rx: float, ry: float, rusty: bool) -> None:
        steps = 28
        for i in range(steps):
            ang = (2.0 * math.pi * i) / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            # Back-bottom arc is dark shadow/rust; top-left arc is bright galvanized razor steel
            if math.sin(ang) > 0.25:
                col = cha[2] if rusty else stl[1]
            elif math.cos(ang) + math.sin(ang) < -0.2:
                col = aka[5] if rusty else ibu[6]
            else:
                col = cha[4] if rusty else stl[4]
            c.px(x, y, col)
            # Crisp 1px razor-blade barb clusters every 5th step!
            if i % 5 == 0:
                bx = x + (1 if math.cos(ang) >= 0 else -1)
                by = y - (1 if math.sin(ang) <= 0 else 0)
                c.px(bx, by, stl[6] if not rusty else cha[6])
                c.px(x, y + 1, kur[0])

    # Back lower concertina coil row (11 overlapping loops across x=6..57, cy=18)
    for i in range(11):
        cx = 6.5 + i * 5.1
        draw_coil(cx, 18.0, 4.6, 6.2, rusty=(i % 2 == 1))

    # Front/upper interlocking concertina coil row (10 loops nested on top, cy=15)
    for i in range(10):
        cx = 9.0 + i * 5.1
        draw_coil(cx, 15.2, 4.8, 6.6, rusty=(i % 3 == 1))

    # Tattered faded red/khaki danger warning cloth rag snagged on upper-center barb (x=29..33, y=10..15)
    c.poly([(29, 10), (33, 11), (32, 15), (30, 14)], red[1])
    c.line(30, 11, 32, 11, red[4])
    c.px(31, 12, yel[4])
    c.px(31, 14, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-mil-box — 48x32px (3x2, Class B)
# 군용 통신 장비 케이스 — Reinforced green tactical field case with antenna whip.
# ---------------------------------------------------------------------------
def make_mil_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    mid = R["midori"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]

    # Ground contact shadow under rugged field case & coiled handset cord
    c.ellipse(24.0, 27.2, 18.5, 3.0, ink[0])
    c.rect(7, 25, 40, 28, ink[0])

    # --- 1) Flip-Up Rear Protective Lid / Hood behind Radio Face (x=8..37, y=5..12) ---
    c.rect(8, 5, 37, 12, mid[0])
    c.rect(9, 6, 36, 11, mid[2])
    c.hline(9, 36, 6, mid[5])  # top lid bevel highlight
    # Molded structural ribs on inner lid + clipped paper frequency card
    for rx in (12, 16, 20):
        c.vline(rx, 7, 10, mid[1])
    c.rect(25, 7, 33, 10, yel[4])  # frequency callsign card clipped inside lid
    c.hline(26, 32, 8, kur[2])
    c.hline(26, 30, 9, red[3])

    # --- 2) Main 3/4 Ruggedized Olive Tactical Transit Case Body (x=7..38, y=11..27) ---
    c.rect(7, 11, 38, 27, mid[0])

    # 3/4 Slanted Top Control Faceplate of Field Radio Transceiver (x=8..37, y=12..18)
    c.rect(8, 12, 37, 18, kur[2])
    c.hline(8, 37, 12, ibu[4])  # brushed metal faceplate rim
    # Backlit/dead glass frequency display window on left (x=10..20, y=13..16)
    c.rect(10, 13, 20, 16, gls[0])
    c.rect(11, 14, 19, 15, gls[2])
    c.hline(12, 17, 14, grn[4])  # faint phosphor scale line
    c.px(11, 13, gls[5])
    # Rotary tuning dial, toggle switches & status LEDs on right of control deck (x=22..35)
    c.rect(23, 13, 26, 16, kur[0])
    c.rect(24, 14, 25, 15, ibu[5])  # main tuning knob
    c.rect(28, 14, 30, 16, ibu[4])  # squelch knob
    c.px(33, 13, red[3])            # power toggle
    c.px(35, 13, yel[4])
    c.px(33, 16, ibu[6])            # silver toggle switches
    c.px(35, 16, ibu[6])

    # Front Vertical Ribbed Tactical Case Wall (x=8..37, y=19..26)
    c.hline(7, 38, 19, mid[5])  # crisp 3/4 case lip highlight
    c.rect(8, 20, 37, 26, mid[3])
    # Ribbed Pelican-style vertical shock ridges & steel draw-latches
    for rx in range(11, 36, 4):
        c.vline(rx, 20, 26, mid[2])
        c.vline(rx + 1, 20, 26, mid[4])
    for lx in (14, 31):
        c.rect(lx, 19, lx + 2, 22, kur[0])
        c.px(lx + 1, 20, stl[5])  # steel butterfly latch
    # Folding front carry handle in center (x=20..25, y=22..24)
    c.rect(20, 22, 25, 24, kur[0])
    c.hline(21, 24, 23, stl[4])

    # Heavy Black/Gunmetal Reinforced Rubberized Corner Bumpers
    for cx0, cy0 in ((7, 11), (36, 11), (7, 25), (36, 25)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, kur[0])
        c.px(cx0 + 1, cy0 + 1, kur[3])

    # --- 3) Coiled Radio Handset Resting in Front-Left & Tall Steel Whip Antenna on Right ---
    # Curly black handset cord draping out front-left onto ground (x=4..12, y=17..28)
    for cx_c, cy_c in ((9, 17), (7, 19), (6, 21), (5, 23), (6, 25)):
        c.px(cx_c, cy_c, kur[0])
        c.px(cx_c + 1, cy_c, kur[3])
    # Olive H-250 military handset lying at bottom-left (x=3..9, y=25..28)
    c.rect(3, 25, 9, 28, mid[0])
    c.hline(4, 8, 26, mid[4])
    c.px(4, 27, kur[2])
    c.px(8, 27, kur[2])

    # Side spring-mount antenna bracket (x=38..41, y=14..19) + Whip Antenna curving up to y=1!
    c.rect(38, 15, 41, 19, kur[0])
    c.vline(39, 15, 18, cha[4])  # heavy coil spring base
    c.hline(39, 40, 16, stl[5])
    # Flexible steel whip antenna arcing slightly right as it rises (y=1..14)
    c.line(39, 14, 41, 6, kur[0])
    c.line(40, 14, 42, 6, stl[5])
    c.line(42, 6, 43, 1, ibu[6])
    c.px(43, 1, red[4])  # red safety tip cap on whip antenna

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-mil-trd — 64x32px (4x2, Class D, decal=True)
# 무한궤도 탱크 자국 — Flat dusty armored tank tread impressions decal.
# ---------------------------------------------------------------------------
def make_mil_trd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    soi = R["soil"]
    ear = R["earth"]
    yel = R["yellow"]
    cha = R["cha"]

    # Flat walkable ground decal: Two parallel armored caterpillar track ruts with slight S-swerve
    # Calm earthy soil/dust contrast, broken ragged ends so it blends organically onto wasteland dirt
    def render_track_band(y_base: float, x_start: int, x_end: int) -> None:
        for x in range(x_start, x_end + 1):
            # Subtle 1.5px curve across 64px span + faded/broken ends
            swerve = int(round(1.2 * math.sin((x / 60.0) * math.pi * 1.3)))
            yc = int(y_base) + swerve

            # Ragged tapering at left & right ends + natural mid-track break gaps
            edge_fade = min(x - x_start, x_end - x)
            half_h = 4 if edge_fade >= 4 else max(1, edge_fade)
            if x in (23, 47) and y_base > 15:
                continue  # slight crumbled dirt skip

            # Outer displaced dust berm lips (top & bottom of rut)
            if edge_fade >= 3 and (x % 2 == 0):
                c.px(x, yc - half_h - 1, ear[3])
                c.px(x, yc + half_h + 1, yel[3])

            # Compacted soil rut bed
            for dy in range(-half_h, half_h + 1):
                y = yc + dy
                if abs(dy) == half_h:
                    c.px(x, y, ear[1] if dy < 0 else ear[4])
                else:
                    c.px(x, y, ear[0])

            # Repeating armored chevron / double-pin cleat impressions every 4px!
            phase = (x + abs(dy if 'dy' in locals() else 0)) % 4
            for dy in range(-half_h + 1, half_h):
                y = yc + dy
                # Chevron V-angle across track width
                chev = (x + abs(dy) // 2) % 4
                if chev == 0:
                    c.px(x, y, soi[1])  # deep compacted cleat indentation shadow
                elif chev == 1:
                    c.px(x, y, soi[2])  # mid groove
                elif chev == 2:
                    c.px(x, y, yel[3] if dy >= 0 else ear[3])  # sunlit crushed dust ridge!

    # Upper left-side tank caterpillar rut (x=3..59, y~9)
    render_track_band(9.0, 3, 59)
    # Lower right-side parallel tank caterpillar rut (x=4..60, y~22)
    render_track_band(22.0, 4, 60)

    # Scattered small crushed dirt clods & pebbles kicked between the twin ruts
    for px_c, py_c in ((11, 15), (19, 16), (28, 15), (36, 17), (45, 15), (52, 16)):
        c.px(px_c, py_c, soi[2])
        c.px(px_c + 1, py_c, ear[3])
        if px_c % 2 == 1:
            c.px(px_c, py_c + 1, cha[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-mil-apc", 4, 3, "Class A", make_mil_apc),
    ("wl-w02-mil-rad", 4, 3, "Class A", make_mil_rad),
    ("wl-w02-mil-snd", 4, 2, "Class B", make_mil_snd),
    ("wl-w02-mil-hdg", 2, 2, "Class C", make_mil_hdg),
    ("wl-w02-mil-msl", 4, 3, "Class A", make_mil_msl),
    ("wl-w02-mil-tnt", 4, 3, "Class A", make_mil_tnt),
    ("wl-w02-mil-ful", 3, 2, "Class C", make_mil_ful),
    ("wl-w02-mil-wir", 4, 2, "Class B", make_mil_wir),
    ("wl-w02-mil-box", 3, 2, "Class B", make_mil_box),
    ("wl-w02-mil-trd", 4, 2, "Class D (decal)", make_mil_trd),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b07 Abandoned Military Base & Missile Silo (4x QA + 1x | wasteland-ruins.json)",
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
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 53, 255))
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
            fill=(36, 43, 53, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 173, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify_sprite: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) sha={rep.pixel_sha256[:12]}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
