#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b11 (7 items — finale).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every sprite is individually hand-crafted with bespoke 3/4 top-down orthographic geometry
and zero shared generic box templates.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b11_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def pts(self, coords: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        for x, y in coords:
            self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-treasure-heap (32x32)
# Huge asymmetric mound of gold coins with a silver-gilt & ruby goblet,
# jewelled crown, cascading pearl strand, cut gems, and a pirate cutlass
# plunged into the peak.
# ---------------------------------------------------------------------------
def draw_treasure_heap() -> None:
    c = Canvas(32, 32)
    orng = P["orange"]
    roof = P["rooftile"]
    yel = P["yellow"]
    cha = P["cha"]
    red = P["red"]
    blu = P["blue"]
    fol = P["foliage"]
    stl = P["steel"]
    wht = P["white"]
    crm = P["cream"]
    kuro = P["kuro"]
    dwd = P["darkwood"]

    # Grounded asymmetric contact shadow (shifted down-right)
    shadow_spans = [
        (25, 4, 28),
        (26, 2, 29),
        (27, 2, 30),
        (28, 3, 30),
        (29, 5, 29),
        (30, 9, 26),
    ]
    for y, x0, x1 in shadow_spans:
        c.hline(x0, x1, y, kuro[0])
    c.pts([(2, 28), (3, 29), (30, 26), (30, 29), (27, 30), (8, 30)], kuro[1])

    # Organic twin-peaked gold mound spans (y: x0..x1)
    mound_spans = [
        (10, 11, 15),
        (11, 9, 17),
        (12, 8, 22),
        (13, 7, 24),
        (14, 6, 25),
        (15, 5, 26),
        (16, 5, 27),
        (17, 4, 27),
        (18, 4, 28),
        (19, 3, 28),
        (20, 3, 29),
        (21, 2, 29),
        (22, 2, 29),
        (23, 2, 29),
        (24, 2, 29),
        (25, 3, 28),
        (26, 4, 27),
        (27, 6, 25),
        (28, 9, 22),
    ]

    # Smooth 3/4 directional gold mound base lighting + warm dark outline
    for y, x0, x1 in mound_spans:
        for x in range(x0, x1 + 1):
            dx = (x - 11.5) / 14.0
            dy = (y - 13.0) / 14.0
            d = dx * 0.62 + dy * 0.55
            if x == x0 or x == x1 or y == 28 or (y == 27 and (x <= 8 or x >= 23)):
                col = cha[1] if dx > 0 else orng[1]
            elif d < -0.18:
                col = roof[6]
            elif d < 0.10:
                col = orng[4]
            elif d < 0.38:
                col = orng[3]
            elif d < 0.62:
                col = orng[2]
            else:
                col = orng[1]
            c.set(x, y, col)

    for y, x0, x1 in mound_spans[:7]:
        for x in range(x0, x1 + 1):
            if c.get(x, y - 1) == TRANSPARENT:
                c.set(x, y, cha[2] if x > 16 else orng[2])

    # Cohesive 3x2 horizontal overlapping coin discs (clean, non-noisy clusters)
    coin_discs = [
        (12, 11), (15, 12), (10, 13), (14, 13),
        (8, 15), (12, 15), (16, 15),
        (12, 17), (16, 17), (25, 17),
        (14, 19), (19, 19), (24, 19),
        (12, 21), (17, 21), (22, 21), (26, 21),
        (4, 23), (15, 23), (20, 23), (25, 23),
        (7, 25), (11, 25), (17, 25), (22, 25), (26, 25),
        (10, 27), (15, 27), (20, 27),
    ]
    for cx, cy in coin_discs:
        east = cx > 18 or cy > 23
        hi = yel[5] if (cx < 15 and cy < 18) else (roof[6] if not east else orng[4])
        mid = orng[4] if not east else orng[3]
        rim = orng[2] if not east else cha[2]
        c.hline(cx - 1, cx + 1, cy, mid)
        c.set(cx - 1, cy, hi)
        if not east:
            c.set(cx, cy, hi)
        c.hline(cx - 1, cx + 1, cy + 1, rim)

    # Spilled loose coins around base skirt
    for lx, ly in [(1, 25), (2, 27), (4, 28), (7, 29), (24, 28), (28, 27), (29, 25)]:
        c.set(lx, ly, roof[6] if lx < 16 else orng[4])
        c.set(lx + 1, ly, orng[3])
        c.set(lx, ly + 1, cha[2])
        c.set(lx + 1, ly + 1, kuro[0])

    # --- Jewelled Golden Crown perched on right shoulder (x=18..26, y=10..16) ---
    c.hline(18, 26, 16, cha[1])  # crisp separation shadow on coins below crown
    c.fill(19, 12, 25, 14, red[1])
    c.pts([(20, 12), (21, 12), (22, 12), (20, 13), (21, 13)], red[3])
    c.pts([(23, 13), (24, 13)], red[2])
    for sx, sy in [(18, 11), (20, 10), (23, 10), (26, 12)]:
        c.set(sx, sy, yel[5] if sx < 24 else orng[4])
        c.set(sx, sy + 1, orng[4] if sx < 24 else orng[3])
        c.set(sx, sy + 2, orng[3] if sx < 24 else cha[3])
    c.set(19, 12, cha[2])
    c.set(22, 11, orng[4])
    c.set(25, 12, cha[2])
    c.hline(18, 25, 14, orng[4])
    c.hline(18, 26, 15, orng[3])
    c.pts([(18, 13), (19, 14), (20, 14)], roof[6])
    c.pts([(25, 14), (26, 14), (26, 15)], cha[2])
    c.set(17, 14, cha[1])
    c.set(26, 13, cha[1])
    # Crown gems
    c.set(19, 15, red[4])
    c.set(22, 14, fol[6])
    c.set(22, 15, fol[4])
    c.set(24, 15, blu[5])

    # --- Ornate Upright/Tilted Chalice Goblet on lower-left slope (x=5..10, y=16..23) ---
    # Dark separation pocket on coins so goblet silhouette pops unmistakably
    c.fill(5, 17, 10, 23, cha[1])
    # 3/4 elliptical goblet mouth at top (x=5..9, y=16..18)
    c.hline(6, 8, 16, yel[5])
    c.pts([(5, 17), (9, 17)], roof[6])
    c.hline(6, 8, 17, red[2])     # dark ruby wine/interior inside goblet mouth
    c.set(7, 17, red[1])
    c.hline(6, 8, 18, yel[5])     # bright front rim of goblet
    # Rounded golden cup bowl (x=5..9, y=18..20) with ruby jewel
    c.pts([(5, 18), (6, 19), (6, 20)], roof[6])
    c.pts([(7, 19), (8, 19), (7, 20)], orng[4])
    c.pts([(9, 18), (8, 20)], cha[3])
    c.set(7, 19, red[4])
    # Narrow stem (y=21) & flared foot base (y=22..23)
    c.set(7, 21, roof[6])
    c.set(8, 21, cha[3])
    c.hline(6, 8, 22, roof[6])
    c.set(9, 22, orng[3])
    c.hline(6, 9, 23, cha[1])

    # --- Luminous Pearl Necklace cascading across front (x=12..19, y=17..26) ---
    pearls = [
        (19, 17, crm[5]),
        (18, 18, wht[6]),
        (17, 19, crm[5]),
        (15, 20, wht[6]),
        (14, 21, crm[5]),
        (13, 22, wht[6]),
        (12, 24, crm[5]),
        (13, 25, wht[6]),
        (15, 26, crm[4]),
    ]
    for px, py, pcol in pearls:
        c.set(px, py, pcol)
        if c.get(px + 1, py + 1) != TRANSPARENT:
            c.set(px + 1, py + 1, cha[1])

    # --- Loose Cut Gems nestled in the coins ---
    c.pts([(15, 17), (16, 17)], fol[5])
    c.set(15, 16, fol[6])
    c.set(16, 18, fol[2])
    c.pts([(21, 22), (22, 22)], red[4])
    c.set(21, 21, red[5])
    c.set(22, 23, red[1])
    c.pts([(9, 25), (10, 25)], blu[4])
    c.set(9, 24, blu[5])
    c.set(10, 26, blu[1])

    # --- Pirate Cutlass plunged diagonally into upper-left peak (x=5..14, y=1..15) ---
    blade_rows = [
        (7, 9, 11),
        (8, 9, 11),
        (9, 10, 12),
        (10, 10, 12),
        (11, 10, 13),
        (12, 11, 13),
        (13, 11, 13),
        (14, 12, 13),
    ]
    for by, bx0, bx1 in blade_rows:
        c.set(bx0, by, wht[6] if by < 12 else stl[6])
        if bx1 - bx0 >= 2:
            c.set(bx0 + 1, by, stl[4])
        c.set(bx1, by, stl[1])
    c.pts([(11, 14), (12, 15)], roof[6])
    c.pts([(13, 15), (14, 14), (14, 15)], cha[1])

    # Swept golden cutlass basket guard & grip
    c.pts([(6, 5), (7, 6), (8, 6), (9, 6), (10, 6), (11, 5), (12, 5)], orng[4])
    c.pts([(7, 5), (8, 5), (11, 4)], roof[6])
    c.pts([(8, 7), (9, 7), (10, 7), (12, 6)], cha[2])
    c.pts([(5, 3), (5, 4), (6, 5)], roof[6])
    c.set(6, 4, cha[2])
    c.pts([(7, 2), (8, 3), (8, 4)], dwd[3])
    c.pts([(8, 2), (9, 3), (9, 4)], dwd[1])
    c.set(8, 3, orng[4])
    c.set(6, 1, roof[6])
    c.set(7, 1, red[4])
    c.set(6, 2, orng[4])

    c.set(10, 8, wht[6])
    c.set(20, 10, wht[6])

    c.save("pi-treasure-heap")


# ---------------------------------------------------------------------------
# 2. pi-treasure-urn (16x16)
# Ornate clay amphora urn with gold bands seen from 3/4 above, crisp 3/4
# elliptical golden mouth rim brimming with gold coins, gems, and pearls.
# ---------------------------------------------------------------------------
def draw_treasure_urn() -> None:
    c = Canvas(16, 16)
    brk = P["brick"]
    aka = P["aka"]
    orng = P["orange"]
    roof = P["rooftile"]
    yel = P["yellow"]
    cha = P["cha"]
    red = P["red"]
    blu = P["blue"]
    fol = P["foliage"]
    wht = P["white"]
    crm = P["cream"]
    kuro = P["kuro"]

    # Grounded contact shadow
    c.hline(4, 13, 14, kuro[0])
    c.hline(5, 12, 15, kuro[0])
    c.pts([(14, 14), (13, 15)], kuro[1])

    # Amphora body rows: (y, x0, x1)
    body_rows = [
        (6, 4, 11),   # recessed neck directly under front mouth rim
        (7, 3, 12),   # upper shoulder
        (8, 2, 13),   # upper belly
        (9, 2, 13),   # mid belly
        (10, 2, 13),  # lower belly
        (11, 3, 12),  # lower taper
        (12, 4, 11),  # ankle above foot
        (13, 4, 11),  # flared gold-trimmed foot
    ]
    for y, x0, x1 in body_rows:
        w = x1 - x0
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, w)
            if x == x0:
                col = brk[1] if y < 12 else cha[1]
            elif x == x1:
                col = brk[0]
            elif y in (6, 7) and (y == 6 or (5 <= x <= 10 and y == 7)):
                # Crisp dark neck shadow directly beneath overhanging front rim
                col = brk[1] if t < 0.5 else brk[0]
            elif y == 13:
                col = roof[6] if t < 0.35 else (orng[4] if t < 0.65 else cha[2])
            else:
                if t < 0.28 and y == 8:
                    col = aka[6]
                elif t < 0.38:
                    col = brk[5]
                elif t < 0.65:
                    col = brk[4] if y < 10 else brk[3]
                elif t < 0.85:
                    col = brk[2]
                else:
                    col = brk[1]
            c.set(x, y, col)

    c.hline(5, 10, 14, cha[0])
    c.pts([(5, 13), (6, 13)], roof[6])

    # Curved 3/4 gold decorative band wrapping around the belly
    band_y = {2: 9, 3: 9, 4: 9, 5: 10, 6: 10, 7: 10, 8: 10, 9: 10, 10: 10, 11: 9, 12: 9, 13: 9}
    for bx, by in band_y.items():
        if bx in (2, 13):
            c.set(bx, by, cha[1])
        elif bx <= 5:
            c.set(bx, by, roof[6])
            c.set(bx, by + 1, orng[3])
        elif bx <= 9:
            c.set(bx, by, orng[4])
            c.set(bx, by + 1, cha[2])
        else:
            c.set(bx, by, orng[2])
            c.set(bx, by + 1, cha[1])
    c.set(6, 10, fol[5])
    c.set(9, 10, red[4])

    # Ornate curved golden side handles (x=1..2 and x=13..14, y=6..9)
    c.pts([(1, 6), (1, 7), (1, 8), (2, 6)], orng[4])
    c.set(1, 6, roof[6])
    c.set(2, 9, cha[2])
    c.pts([(14, 6), (14, 7), (14, 8), (13, 6)], orng[2])
    c.pts([(14, 8), (13, 9)], cha[1])

    # --- Wide 3/4 Elliptical Open Mouth (x=2..13, y=1..6) ---
    # Back outer golden rim (y=1..2) + dark inner rim crease (y=2)
    c.hline(5, 10, 1, orng[3])
    c.pts([(5, 1), (6, 1)], roof[6])
    c.pts([(3, 2), (4, 2)], roof[6])
    c.pts([(11, 2), (12, 2)], cha[2])
    c.hline(5, 10, 2, cha[1])  # inner back shadow of mouth opening

    # Treasure mound overflowing inside the mouth cavity (x=4..11, y=2..4)
    c.fill(4, 3, 11, 4, orng[3])
    c.pts([(7, 2), (8, 2), (5, 3), (8, 3)], yel[5])
    c.pts([(4, 3), (4, 4), (7, 4)], roof[6])
    c.pts([(10, 3), (11, 4)], cha[3])
    # Gems crowning the coin pile inside the urn mouth
    c.set(6, 3, red[5])
    c.set(6, 4, red[3])
    c.set(9, 3, fol[6])
    c.set(9, 4, fol[4])
    c.set(10, 3, blu[5])
    # Dark inner trough right behind front rim so front golden lip pops cleanly
    c.hline(5, 10, 5, cha[2])
    c.pts([(6, 5), (8, 5)], orng[3])

    # Continuous bright 3/4 front elliptical golden lip (x=2..13, y=3..6)
    c.pts([(2, 3), (2, 4)], roof[6])
    c.pts([(13, 3), (13, 4)], cha[1])
    c.pts([(3, 5), (4, 5)], yel[5])
    c.pts([(5, 6), (6, 6), (7, 6)], yel[5])
    c.pts([(8, 6), (9, 6), (10, 6)], roof[6])
    c.pts([(11, 5), (12, 5)], orng[3])

    # Luminous pearl strand draping over the left-front lip (x=4..5, y=5..8)
    c.set(4, 5, wht[6])
    c.set(4, 6, crm[5])
    c.set(5, 7, wht[6])
    c.set(5, 8, crm[4])

    c.save("pi-treasure-urn")


# ---------------------------------------------------------------------------
# 3. pi-treasure-x (16x16)
# Buried treasure spot on sand: irregular asymmetric dug-sand mound with a
# super crisp, bold hand-painted crimson pirate 'X' arching over the hump,
# scattered sand clumps, and a glinting buried brass chest corner.
# ---------------------------------------------------------------------------
def draw_treasure_x() -> None:
    c = Canvas(16, 16)
    yel = P["yellow"]
    strw = P["straw"]
    erth = P["earth"]
    soil = P["soil"]
    red = P["red"]
    mpl = P["maple"]
    aka = P["aka"]
    orng = P["orange"]
    roof = P["rooftile"]
    crm = P["cream"]

    # Irregular asymmetric dug-sand silhouette (scooped mound + side spoil heap, NOT a smooth button)
    mound_rows = [
        (2, 4, 9),
        (3, 2, 12),
        (4, 2, 14),
        (5, 1, 14),
        (6, 1, 13),
        (7, 2, 14),
        (8, 1, 14),
        (9, 1, 15),
        (10, 2, 14),
        (11, 3, 13),
        (12, 2, 12),
        (13, 4, 9),
        (13, 11, 13),
    ]
    for y, x0, x1 in mound_rows:
        for x in range(x0, x1 + 1):
            dx = (x - 6.5) / 6.5
            dy = (y - 6.0) / 6.5
            shade = dx * 0.50 + dy * 0.65
            if y >= 12 or (y == 11 and x >= 8) or x == x1 and dx > 0.55:
                # Soft 3/4 lower-right mound slope shadow
                col = soil[3] if y == 13 else erth[2]
            elif shade < -0.22:
                col = yel[5]
            elif shade < 0.08:
                col = yel[4]
            elif shade < 0.35:
                col = strw[4] if (x + y) % 2 == 0 else yel[3]
            else:
                col = erth[4]
            c.set(x, y, col)

    # Scattered sand crumbs outside perimeter so it blends naturally into beach ground
    c.pts([(1, 3), (11, 2), (14, 6), (1, 11), (10, 14)], erth[4])
    c.pts([(13, 3), (14, 11), (6, 14)], erth[3])

    # Small dug cleft just below center revealing a buried brass chest corner (x=7..9, y=10..11)
    c.pts([(7, 10), (8, 10), (9, 10)], soil[1])
    c.set(8, 10, roof[6])
    c.set(9, 10, orng[4])

    # Tiny white seashell on upper-right sand spoil
    c.set(12, 5, crm[6])
    c.set(13, 5, crm[4])

    # Bold, clean, unbroken 2px crimson Pirate 'X' painted across the 3/4 sand mound (x=3..12, y=3..11)
    arm_nw_se = [
        (3, 4), (4, 4),
        (4, 5), (5, 5),
        (5, 6), (6, 6),
        (6, 7), (7, 7), (8, 7),
        (8, 8), (9, 8),
        (9, 9), (10, 9),
        (10, 10), (11, 10),
        (11, 11), (12, 11),
    ]
    arm_ne_sw = [
        (11, 4), (12, 4),
        (10, 5), (11, 5),
        (9, 6), (10, 6),
        (7, 7), (8, 7), (9, 7),
        (6, 8), (7, 8),
        (5, 9), (6, 9),
        (4, 10), (5, 10),
        (3, 11), (4, 11),
    ]
    x_pixels = set(arm_nw_se + arm_ne_sw)
    for px, py in x_pixels:
        shade = (px - 6.5) * 0.45 + (py - 6.5) * 0.6
        if shade < -1.2:
            col = aka[5]
        elif shade < 1.0:
            col = red[4] if py <= 8 else red[3]
        elif shade < 2.8:
            col = red[3]
        else:
            col = red[2]
        c.set(px, py, col)
        # Crisp 1px dark crimson paint-thickness shadow on lower edge of X arms
        if (px, py + 1) not in x_pixels and c.get(px, py + 1) != TRANSPARENT:
            if (px, py + 1) not in ((8, 10), (9, 10)):
                c.set(px, py + 1, mpl[1])

    # Tiny red paint splatter dot
    c.set(2, 7, red[3])
    c.set(13, 8, red[2])

    c.save("pi-treasure-x")


# ---------------------------------------------------------------------------
# 4. pi-tree-broad (32x48)
# Lush tropical broadleaf jungle tree with undulating 9-bough layered canopy,
# hanging vine wisps, and flared buttress roots.
# ---------------------------------------------------------------------------
def draw_tree_broad() -> None:
    c = Canvas(32, 48)
    fol = P["foliage"]
    lwn = P["lawn"]
    mos = P["moss"]
    wd = P["wood"]
    dwd = P["darkwood"]
    fwd = P["floorwood"]
    kuro = P["kuro"]

    # 2-tier opaque grounded contact shadow (y=42..46)
    for y, x0, x1 in [(42, 9, 24), (43, 7, 26), (44, 6, 27), (45, 8, 26), (46, 11, 23)]:
        c.hline(x0, x1, y, kuro[1])
    for y, x0, x1 in [(43, 9, 23), (44, 8, 24), (45, 10, 22)]:
        c.hline(x0, x1, y, kuro[0])

    # --- Gnarled Hardwood Trunk & Flared Tropical Buttress Roots (y=28..45) ---
    trunk_rows = [
        (28, 10, 21),
        (29, 11, 20),
        (30, 12, 19),
        (31, 12, 19),
        (32, 12, 19),
        (33, 12, 19),
        (34, 12, 19),
        (35, 12, 19),
        (36, 11, 19),
        (37, 11, 20),
        (38, 10, 20),
        (39, 10, 21),
        (40, 9, 22),
        (41, 8, 23),
        (42, 7, 24),
    ]
    for y, x0, x1 in trunk_rows:
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            if x == x0 or x == x1:
                col = dwd[0]
            elif y <= 32:
                col = dwd[1] if t > 0.35 else wd[1]
            elif t < 0.25:
                col = fwd[4] if y % 3 != 0 else wd[4]
            elif t < 0.52:
                col = wd[3] if (x + y) % 4 != 0 else wd[2]
            elif t < 0.78:
                col = wd[2]
            else:
                col = dwd[1]
            c.set(x, y, col)

    # Three buttress root toes
    c.pts([(7, 43), (8, 43), (8, 44), (9, 43)], wd[4])
    c.pts([(6, 43), (7, 44), (9, 44)], dwd[0])
    c.pts([(14, 40), (14, 41), (14, 42), (14, 43), (15, 43), (15, 44)], wd[4])
    c.pts([(16, 42), (16, 43), (16, 44)], wd[2])
    c.pts([(13, 43), (13, 44), (14, 45), (15, 45), (16, 45)], dwd[0])
    c.pts([(21, 42), (22, 43), (23, 43), (23, 44)], wd[2])
    c.pts([(24, 43), (24, 44), (22, 44)], dwd[0])
    c.vline(17, 34, 40, dwd[1])
    c.pts([(10, 42), (11, 42), (11, 43)], mos[3])
    c.pts([(10, 43), (12, 43)], fol[2])
    c.pts([(19, 43), (20, 43)], fol[1])

    # --- Multi-Layered Broadleaf Canopy (staggered undulating lower boughs!) ---
    boughs = [
        (16.0, 23.0, 13.0, 6.8, -1.2),  # 0: deep dark under-canopy core
        (6.8, 22.8, 6.2, 6.4, -0.25),   # 1: lower-left low-hanging broadleaf bough
        (24.5, 22.0, 6.4, 6.2, -0.9),   # 2: lower-right shaded bough
        (12.2, 25.8, 5.8, 5.6, -0.35),  # 3: front-left drooping leaf lobe (y down to 31)
        (19.5, 24.8, 5.6, 5.4, -0.6),   # 4: front-right leaf lobe (staggered higher!)
        (6.8, 14.5, 6.2, 5.8, 0.3),     # 5: mid-left sunlit bough
        (23.5, 14.8, 6.5, 5.8, -0.4),   # 6: mid-right bough
        (19.5, 9.2, 6.8, 5.5, 0.0),     # 7: upper-right crown bough
        (12.0, 8.8, 7.2, 5.8, 0.6),     # 8: upper-left sunlit apex crown
        (15.5, 16.5, 7.8, 6.0, 0.25),   # 9: central upper-mid crown dome
    ]

    def lobe_dist(x: int, y: int, cx: float, cy: float, rx: float, ry: float, idx: int) -> float:
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        ang = math.atan2(dy, dx)
        scallop = 0.11 * math.sin(ang * 5.0 + idx * 1.7) + 0.07 * math.cos(ang * 8.0 - idx * 2.3)
        return dx * dx + dy * dy + scallop

    for idx, (cx, cy, rx, ry, bias) in enumerate(boughs):
        y_min = max(1, int(cy - ry - 2))
        y_max = min(34, int(cy + ry + 2))
        x_min = max(1, int(cx - rx - 2))
        x_max = min(30, int(cx + rx + 2))
        mask: set[tuple[int, int]] = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if lobe_dist(x, y, cx, cy, rx, ry, idx) <= 1.0:
                    mask.add((x, y))

        for x, y in mask:
            top_edge = (x, y - 1) not in mask
            bot_edge = (x, y + 1) not in mask
            left_edge = (x - 1, y) not in mask
            right_edge = (x + 1, y) not in mask
            was_empty = c.get(x, y) == TRANSPARENT

            lx = (x - cx) / rx
            ly = (y - cy) / ry
            light = -lx * 0.55 - ly * 0.72 + bias * 0.42
            leaf_mod = (((x // 2) * 7 + (y // 2) * 13 + idx * 5) % 5 - 2) * 0.07
            val = light + leaf_mod

            if bot_edge or right_edge:
                col = fol[0] if (was_empty or y >= 27 or x >= 27) else fol[1]
            elif (left_edge or top_edge) and was_empty:
                col = fol[2] if val > 0.1 else fol[1]
            else:
                if val > 0.62:
                    col = fol[6]
                elif val > 0.34:
                    col = fol[5]
                elif val > 0.06:
                    col = fol[4] if (x + y) % 3 != 0 else lwn[3]
                elif val > -0.24:
                    col = fol[3]
                elif val > -0.55:
                    col = fol[2]
                else:
                    col = fol[1]
            c.set(x, y, col)

    broad_highlights = [
        [(9, 4), (10, 4), (11, 4), (8, 5), (9, 5), (10, 5), (7, 6)],
        [(13, 5), (14, 5), (13, 6), (12, 7)],
        [(4, 11), (5, 11), (3, 12), (4, 12), (5, 12)],
        [(11, 13), (12, 13), (13, 13), (11, 14), (12, 14)],
        [(17, 6), (18, 6), (19, 6), (18, 7)],
        [(14, 15), (15, 15), (16, 15), (15, 16)],
        [(5, 19), (6, 19), (4, 20), (5, 20)],
        [(10, 22), (11, 22), (12, 22), (11, 23)],
    ]
    for grp in broad_highlights:
        for i, (hx, hy) in enumerate(grp):
            c.set(hx, hy, fol[6] if i < 2 else fol[5])

    # Hanging jungle vine wisps beneath left & right boughs
    c.pts([(5, 29), (5, 30), (5, 31), (5, 32)], fol[2])
    c.set(5, 33, fol[3])
    c.pts([(25, 28), (25, 29), (25, 30), (25, 31)], fol[1])
    c.set(25, 32, fol[0])

    c.save("pi-tree-broad")


# ---------------------------------------------------------------------------
# 5. pi-tree-fruit (32x48)
# Village orchard Mango Tree: warm sunny green multi-lobed dome canopy,
# forked reddish-brown trunk, 8 plump curved teardrop mangoes + 1 fallen.
# ---------------------------------------------------------------------------
def draw_tree_fruit() -> None:
    c = Canvas(32, 48)
    grn = P["green"]
    mid = P["midori"]
    orng = P["orange"]
    roof = P["rooftile"]
    brk = P["brick"]
    red = P["red"]
    cha = P["cha"]
    fwd = P["floorwood"]
    dwd = P["darkwood"]
    kuro = P["kuro"]

    # Grounded contact shadow (y=43..46)
    for y, x0, x1 in [(43, 9, 25), (44, 8, 26), (45, 9, 25), (46, 12, 22)]:
        c.hline(x0, x1, y, kuro[1])
    for y, x0, x1 in [(44, 10, 23), (45, 11, 22)]:
        c.hline(x0, x1, y, kuro[0])

    # --- Forked Warm Reddish-Brown Mango Trunk (y=29..45) ---
    for y, lx0, lx1, rx0, rx1 in [
        (29, 9, 13, 18, 22),
        (30, 10, 14, 18, 22),
        (31, 11, 14, 17, 21),
        (32, 11, 15, 17, 20),
        (33, 12, 19, 12, 19),
    ]:
        for x in range(lx0, lx1 + 1):
            c.set(x, y, dwd[0] if x in (lx0, lx1) else (cha[2] if y < 32 else cha[3]))
        for x in range(rx0, rx1 + 1):
            c.set(x, y, dwd[0] if x in (rx0, rx1) else cha[1])

    bole_rows = [
        (34, 12, 19),
        (35, 13, 19),
        (36, 13, 19),
        (37, 13, 18),
        (38, 13, 18),
        (39, 12, 18),
        (40, 12, 19),
        (41, 11, 19),
        (42, 10, 20),
        (43, 9, 21),
        (44, 9, 21),
    ]
    for y, x0, x1 in bole_rows:
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            if x == x0 or x == x1:
                col = dwd[0]
            elif t < 0.28:
                col = cha[5] if y % 4 != 0 else fwd[4]
            elif t < 0.56:
                col = cha[4] if (x + y) % 3 != 0 else cha[3]
            elif t < 0.80:
                col = cha[2]
            else:
                col = cha[1]
            c.set(x, y, col)
    c.pts([(10, 44), (11, 45), (14, 45), (15, 45), (19, 45)], dwd[0])
    c.pts([(13, 44), (14, 44)], cha[4])
    c.pts([(9, 43), (10, 42), (18, 44), (19, 43)], grn[3])
    c.set(10, 43, grn[4])

    # Fallen Ripe Mango on the Ground (x=21..23, y=43..44)
    c.set(21, 43, roof[6])
    c.set(22, 43, orng[4])
    c.set(23, 43, brk[3])
    c.set(21, 44, orng[3])
    c.set(22, 44, red[2])
    c.set(23, 44, kuro[0])

    # --- Lush Orchard Dome Canopy (y=3..31, x=2..29) ---
    boughs = [
        (16.0, 22.5, 12.8, 6.8, -1.0),
        (7.8, 20.8, 6.3, 5.8, -0.15),
        (23.8, 21.0, 6.2, 5.8, -0.75),
        (13.5, 24.2, 6.2, 5.5, -0.25),
        (19.8, 23.5, 5.6, 5.2, -0.5),
        (8.5, 12.5, 6.5, 5.8, 0.45),
        (22.5, 13.0, 6.6, 5.8, -0.3),
        (15.5, 9.2, 7.6, 6.0, 0.55),
        (15.8, 16.2, 7.5, 5.6, 0.25),
    ]

    def mango_lobe(x: int, y: int, cx: float, cy: float, rx: float, ry: float, idx: int) -> float:
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        ang = math.atan2(dy, dx)
        scallop = 0.09 * math.cos(ang * 6.0 + idx * 1.9) + 0.06 * math.sin(ang * 9.0 - idx * 1.4)
        return dx * dx + dy * dy + scallop

    for idx, (cx, cy, rx, ry, bias) in enumerate(boughs):
        y_min = max(2, int(cy - ry - 2))
        y_max = min(32, int(cy + ry + 2))
        x_min = max(2, int(cx - rx - 2))
        x_max = min(29, int(cx + rx + 2))
        mask: set[tuple[int, int]] = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if mango_lobe(x, y, cx, cy, rx, ry, idx) <= 1.0:
                    mask.add((x, y))

        for x, y in mask:
            top_edge = (x, y - 1) not in mask
            bot_edge = (x, y + 1) not in mask
            left_edge = (x - 1, y) not in mask
            right_edge = (x + 1, y) not in mask
            was_empty = c.get(x, y) == TRANSPARENT

            lx = (x - cx) / rx
            ly = (y - cy) / ry
            light = -lx * 0.52 - ly * 0.72 + bias * 0.42
            leaf_mod = (((x // 2) * 11 + (y // 2) * 7 + idx * 3) % 5 - 2) * 0.07
            val = light + leaf_mod

            if bot_edge or right_edge:
                col = grn[0] if (was_empty or y >= 26 or x >= 26) else grn[1]
            elif (left_edge or top_edge) and was_empty:
                col = grn[2] if val > 0.05 else grn[1]
            else:
                if val > 0.65:
                    col = grn[5]
                elif val > 0.35:
                    col = grn[4]
                elif val > 0.05:
                    col = grn[3]
                elif val > -0.25:
                    col = grn[2] if (x + y) % 3 != 0 else mid[3]
                else:
                    col = grn[1]
            c.set(x, y, col)

    crown_dabs = [
        [(11, 5), (12, 5), (13, 5), (10, 6), (11, 6)],
        [(16, 5), (17, 5), (16, 6)],
        [(5, 10), (6, 10), (7, 10), (5, 11), (6, 11)],
        [(12, 13), (13, 13), (14, 13), (13, 14)],
        [(5, 18), (6, 18), (5, 19)],
        [(16, 20), (17, 20), (18, 20)],
    ]
    for grp in crown_dabs:
        for i, (hx, hy) in enumerate(grp):
            c.set(hx, hy, grn[5] if i < 2 else grn[4])

    # --- 8 Plump Curved Teardrop Mangoes (organic 3x3 curved fruit, NOT 2x3 boxes!) ---
    # curve_dir: +1 curves right at tip, -1 curves left at tip
    mangoes = [
        (6, 13, 1), (11, 9, -1), (20, 10, 1),
        (9, 20, 1), (15, 16, -1), (23, 16, -1),
        (5, 24, 1), (13, 25, 1), (21, 23, -1),
    ]
    for mx, my, cdir in mangoes:
        # Subtle dark leaf shadow behind fruit
        c.pts([(mx, my - 1), (mx + 1, my + 3), (mx + 2, my + 2)], grn[0])
        if cdir == 1:
            # Curves down-right: plump 3px middle belly, tapered golden shoulder & coral-red beak tip
            c.pts([(mx, my), (mx + 1, my)], orng[5])
            c.set(mx, my, roof[6])
            c.set(mx - 1, my + 1, orng[5])
            c.set(mx, my + 1, orng[4])
            c.set(mx + 1, my + 1, orng[3])
            c.set(mx, my + 2, orng[3])
            c.set(mx + 1, my + 2, red[2])
            c.set(mx - 1, my + 2, grn[1])
        else:
            # Curves down-left: plump 3px middle belly, overhanging leaf on top-right
            c.pts([(mx, my), (mx + 1, my)], orng[4])
            c.set(mx, my, roof[6])
            c.set(mx, my + 1, orng[5])
            c.set(mx + 1, my + 1, orng[4])
            c.set(mx + 2, my + 1, brk[3])
            c.set(mx, my + 2, orng[3])
            c.set(mx + 1, my + 2, red[2])
            c.set(mx + 2, my, grn[3])  # small leaf overlapping mango shoulder

    c.save("pi-tree-fruit")


# ---------------------------------------------------------------------------
# 6. pi-wardrobe-ship (16x32)
# Tall dark oiled-teak ship cabin wardrobe seen from 3/4 above:
# - Strictly parallel vertical sides (x=1..14, zero trapezoid/isometric tilt)
# - Deep 7px sunlit 3/4 top plane (y=2..8) with brass-studded fiddle rail &
#   folded nautical striped wool blanket stacked on top (y=1..7)
# - Overhanging cornice front edge + 1px dark eave shadow (y=8..9)
# - Double louvered ship-cabin doors with brass corner straps & ring handles
# ---------------------------------------------------------------------------
def draw_wardrobe_ship() -> None:
    c = Canvas(16, 32)
    wd = P["wood"]
    dwd = P["darkwood"]
    fwd = P["floorwood"]
    orng = P["orange"]
    roof = P["rooftile"]
    teal = P["teal"]
    crm = P["cream"]
    red = P["red"]
    kuro = P["kuro"]

    # Grounded contact shadow (under plinth & 1px right drop shadow)
    c.hline(2, 14, 30, kuro[0])
    c.hline(3, 15, 31, kuro[1])
    c.pts([(15, 28), (15, 29), (15, 30)], kuro[0])

    # Outer darkwood silhouette frame (strictly vertical x=1..14, y=2..28)
    c.fill(1, 2, 14, 28, dwd[0])

    # --- Deep 3/4 Top Plane (y=2..8, 7px tall, visibly brighter than front face!) ---
    c.hline(2, 13, 2, fwd[4])
    c.pts([(2, 2), (13, 2)], orng[4])  # brass rail corner pins
    for y in range(3, 8):
        for x in range(2, 14):
            col = wd[5] if (x < 7 and y < 6) else wd[4]
            if y == 5 and x in (2, 3):
                col = wd[3]  # subtle wood grain
            c.set(x, y, col)
    # Bright 1px front cornice edge (y=8) + 1px dark eave shadow below (y=9)
    c.hline(2, 9, 8, fwd[5])
    c.hline(10, 13, 8, fwd[4])
    c.pts([(1, 8), (2, 8)], roof[6])    # left brass corner cap
    c.pts([(13, 8), (14, 8)], orng[3])  # right brass corner cap
    c.hline(1, 14, 9, dwd[0])           # 1px cornice eave cast shadow

    # --- Folded Sailor's Wool Blanket on the 3/4 Top Surface (x=5..12, y=1..7) ---
    c.hline(5, 12, 7, dwd[2])
    c.hline(6, 11, 1, teal[2])
    c.hline(6, 12, 2, teal[5])
    c.set(12, 2, teal[3])
    c.hline(5, 12, 3, red[3])
    c.pts([(6, 3), (7, 3)], red[4])
    c.hline(5, 12, 4, teal[4])
    c.set(5, 4, teal[5])
    c.set(12, 4, teal[2])
    c.hline(5, 12, 5, crm[5])
    c.set(12, 5, crm[3])
    c.hline(5, 12, 6, teal[2])
    c.pts([(5, 6), (6, 6)], teal[3])
    c.set(4, 6, wd[3])

    # --- Front Vertical Face: Double Ship-Cabin Doors (y=10..27, x=1..14) ---
    c.vline(2, 10, 27, wd[3])
    c.vline(13, 10, 27, dwd[2])
    c.vline(7, 10, 27, dwd[0])
    c.vline(8, 10, 27, wd[2])

    c.fill(3, 10, 6, 27, wd[2])
    c.fill(9, 10, 12, 27, dwd[3])
    c.hline(3, 6, 10, dwd[1])
    c.hline(9, 12, 10, dwd[1])

    # Upper ventilated sea-louver panels (y=11..16)
    for dx0, dx1, hi, sh in [(3, 6, wd[3], dwd[1]), (9, 12, wd[2], dwd[1])]:
        c.hline(dx0, dx1, 11, sh)
        c.hline(dx0, dx1, 12, hi)
        c.hline(dx0, dx1, 13, sh)
        c.hline(dx0, dx1, 14, hi)
        c.hline(dx0, dx1, 15, sh)
        c.hline(dx0, dx1, 16, hi)

    # Mid lock-rail (y=17..19) with two gleaming brass ring handles
    c.fill(3, 17, 6, 19, wd[3])
    c.fill(9, 17, 12, 19, wd[2])
    c.set(6, 18, roof[6])
    c.set(6, 19, orng[3])
    c.set(5, 19, dwd[1])
    c.set(9, 18, roof[6])
    c.set(9, 19, orng[3])
    c.set(10, 19, dwd[1])

    # Lower recessed mahogany panels (y=20..26)
    c.hline(3, 6, 20, dwd[1])
    c.vline(3, 20, 26, dwd[1])
    c.fill(4, 21, 6, 25, wd[2])
    c.vline(4, 21, 25, wd[3])
    c.hline(4, 6, 26, wd[4])

    c.hline(9, 12, 20, dwd[1])
    c.vline(9, 20, 26, dwd[1])
    c.fill(10, 21, 12, 25, dwd[2])
    c.vline(10, 21, 25, dwd[3])
    c.hline(10, 12, 26, wd[3])

    # Brass corner reinforcement brackets on front cabinet frame
    c.pts([(2, 10), (2, 27)], orng[4])
    c.pts([(13, 10), (13, 27)], orng[3])

    # Base Plinth Molding & Short Bracket Feet (y=28..30)
    c.hline(2, 8, 28, wd[4])
    c.hline(9, 13, 28, wd[2])
    c.pts([(1, 29), (4, 29), (1, 30), (4, 30)], dwd[0])
    c.pts([(2, 29), (3, 29)], wd[3])
    c.pts([(2, 30), (3, 30)], wd[2])
    c.pts([(11, 29), (14, 29), (11, 30), (14, 30)], dwd[0])
    c.pts([(12, 29), (13, 29)], dwd[3])
    c.pts([(12, 30), (13, 30)], dwd[2])

    c.save("pi-wardrobe-ship")


# ---------------------------------------------------------------------------
# 7. pi-well (32x32)
# Round coral-limestone well in 3/4 view:
# - Cylindrical stone masonry base with wide 3/4 elliptical rim & deep water
# - Sturdy side timber posts + diagonal knee braces, windlass roller with coiled
#   hemp rope & iron crank
# - Suspended oak bucket brimming with sparkling water framed against dark shaft
# - 3/4 pitched weathered driftwood-shingle canopy roof on top
# ---------------------------------------------------------------------------
def draw_well() -> None:
    c = Canvas(32, 32)
    stn = P["stone"]
    crm = P["cream"]
    gls = P["glass"]
    teal = P["teal"]
    ink = P["ink"]
    wd = P["wood"]
    dwd = P["darkwood"]
    fwd = P["floorwood"]
    cdr = P["cedar"]
    strw = P["straw"]
    yel = P["yellow"]
    stl = P["steel"]
    mos = P["moss"]
    fol = P["foliage"]
    kuro = P["kuro"]

    # Grounded Elliptical Contact Shadow (y=27..31, shifted right)
    for y, x0, x1 in [
        (27, 6, 28),
        (28, 5, 29),
        (29, 6, 29),
        (30, 8, 28),
        (31, 12, 24),
    ]:
        c.hline(x0, x1, y, kuro[1] if y == 31 else kuro[0])
    c.pts([(29, 28), (29, 29), (28, 30)], kuro[1])

    # --- Round Coral-Stone Well Curb (y=15..29, x=4..27) ---
    rim_outer = [
        (15, 9, 22),
        (16, 6, 25),
        (17, 5, 26),
        (18, 4, 27),
        (19, 4, 27),
        (20, 4, 27),
        (21, 5, 26),
        (22, 7, 24),
        (23, 10, 21),
    ]
    for y, x0, x1 in rim_outer:
        for x in range(x0, x1 + 1):
            t = (x - 4) / 23.0
            if x == x0 or x == x1 or y == 15:
                col = stn[1] if t < 0.5 else stn[0]
            elif t < 0.35:
                col = crm[4] if y >= 20 else stn[5]
            elif t < 0.70:
                col = stn[4]
            else:
                col = stn[3]
            c.set(x, y, col)

    for mx, my in [(12, 15), (19, 15), (7, 17), (24, 17), (6, 20), (11, 22), (16, 22), (21, 22), (25, 20)]:
        c.set(mx, my, stn[1])

    # Wide inner dark shaft & deep lagoon water ellipse (x=7..24, y=16..21)
    water_rows = [
        (16, 10, 21),
        (17, 8, 23),
        (18, 7, 24),
        (19, 7, 24),
        (20, 8, 23),
        (21, 11, 20),
    ]
    for y, x0, x1 in water_rows:
        for x in range(x0, x1 + 1):
            if y == 16:
                c.set(x, y, stn[1] if x < 16 else stn[0])
            elif y == 17 or x in (x0, x1):
                c.set(x, y, ink[0])
            else:
                c.set(x, y, gls[1] if y <= 19 else gls[2])
    c.pts([(9, 19), (10, 19), (21, 19), (22, 19)], gls[4])
    c.pts([(11, 20), (20, 18)], teal[2])

    # Cylindrical front masonry wall below rim (y=21..29)
    wall_bottom = {}
    for x in range(4, 28):
        nx = (x - 15.5) / 12.0
        bot = int(round(26.2 + 3.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        wall_bottom[x] = bot

    for x in range(5, 27):
        nx = (x - 15.5) / 11.5
        rim_y = int(round(20.4 + 2.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(rim_y + 1, wall_bottom[x] + 1):
            t = (x - 4) / 23.0
            is_border = (x in (4, 27)) or (y == wall_bottom[x])
            rel_y = y - rim_y
            is_h_mortar = rel_y in (1, 4)
            brick_shift = 2 if (rel_y // 3) % 2 == 1 else 0
            is_v_mortar = ((x + brick_shift) % 5 == 0) and not is_border

            if is_border:
                col = stn[0]
            elif rel_y == 1:
                col = stn[1] if t < 0.6 else stn[0]
            elif is_h_mortar or is_v_mortar:
                col = stn[1] if t < 0.65 else stn[0]
            else:
                if t < 0.30:
                    col = stn[5] if rel_y == 2 else stn[4]
                elif t < 0.65:
                    col = stn[3] if rel_y != 2 else stn[4]
                elif t < 0.85:
                    col = stn[2]
                else:
                    col = stn[1]
            c.set(x, y, col)

    # Crisp bright front stone coping lip arc
    for x in range(5, 27):
        nx = (x - 15.5) / 11.5
        rim_y = int(round(20.4 + 2.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        t = (x - 4) / 23.0
        if x in (11, 16, 21):
            c.set(x, rim_y, stn[2])
        else:
            c.set(x, rim_y, crm[4] if t < 0.38 else (stn[5] if t < 0.68 else stn[3]))

    # Coastal moss patches creeping between lower well stones
    c.pts([(8, 27), (9, 27), (9, 28), (10, 28)], mos[3])
    c.set(8, 26, fol[4])
    c.pts([(20, 28), (21, 28), (22, 27)], mos[2])

    # --- Timber Side Posts, Knee Braces, Windlass Axle, Rope Coil & Crank ---
    # Left support post (x=6..8, y=9..18) + knee brace under roof
    for y in range(9, 19):
        c.set(6, y, dwd[0])
        c.set(7, y, fwd[4] if y > 10 else wd[2])
        c.set(8, y, wd[2] if y > 10 else dwd[1])
    c.hline(6, 8, 19, dwd[1])
    c.pts([(9, 10), (10, 9)], wd[2])  # left timber knee brace

    # Right support post (x=23..25, y=9..18) + knee brace
    for y in range(9, 19):
        c.set(23, y, wd[3] if y > 10 else dwd[1])
        c.set(24, y, wd[1])
        c.set(25, y, dwd[0])
    c.hline(23, 25, 19, dwd[0])
    c.pts([(22, 10), (21, 9)], dwd[2])  # right timber knee brace

    # Horizontal windlass roller beam (x=9..22, y=12..13)
    c.hline(9, 22, 12, wd[4])
    c.hline(9, 22, 13, wd[1])
    # Coiled hemp rope drum in center (x=13..18, y=11..13)
    for rx in range(13, 19):
        top_c = yel[4] if rx % 2 == 1 else strw[4]
        mid_c = strw[3] if rx % 2 == 1 else strw[2]
        c.set(rx, 11, top_c)
        c.set(rx, 12, yel[5] if rx < 16 else top_c)
        c.set(rx, 13, mid_c)

    # Iron hand-crank on right outside post (x=26..29, y=12..15)
    c.pts([(26, 12), (27, 12)], stl[4])
    c.pts([(27, 13), (27, 14)], stl[2])
    c.set(27, 15, stl[1])
    c.pts([(28, 15), (29, 15)], fwd[4])

    # --- Hanging Wooden Bucket Brimming with Water (x=13..19, y=14..20) ---
    c.set(16, 14, yel[4])
    c.set(16, 15, strw[3])
    c.pts([(14, 16), (18, 16)], stl[4])
    c.set(15, 15, stl[5])
    c.set(17, 15, stl[3])
    # Bucket rim & sparkling freshwater surface (y=16..17)
    c.hline(14, 18, 16, fwd[4])
    c.pts([(15, 17), (16, 17)], gls[6])
    c.set(17, 17, gls[4])
    c.set(14, 17, fwd[3])
    c.set(18, 17, wd[2])
    c.set(13, 17, dwd[0])
    c.set(19, 17, dwd[0])
    # Bucket oak stave body + iron hoop (y=18..20)
    for y in (18, 19, 20):
        c.set(13, y, dwd[0])
        c.set(19, y, dwd[0])
        if y == 19:
            c.pts([(14, 19), (15, 19)], stl[5])
            c.pts([(16, 19), (17, 19)], stl[3])
            c.set(18, 19, stl[1])
        else:
            c.set(14, y, fwd[4])
            c.set(15, y, fwd[3])
            c.set(16, y, wd[3])
            c.set(17, y, wd[2])
            c.set(18, y, wd[1])
    c.hline(14, 18, 21, ink[0])

    # --- 3/4 Pitched Weathered Driftwood Shingle Roof (y=1..9, x=2..29) ---
    # Heavy timber ridge beam with brass/iron end caps (y=1..2, x=4..27)
    c.hline(5, 26, 1, dwd[0])
    c.hline(5, 18, 2, cdr[6])
    c.hline(19, 26, 2, cdr[4])
    c.pts([(4, 2), (27, 2)], stl[2])
    c.pts([(4, 1), (27, 1)], dwd[0])

    # Visible 3/4 Front Sloped Shingle Plane (y=3..7, flaring 4..27 -> 2..29)
    roof_spans = [
        (3, 4, 27),
        (4, 3, 28),
        (5, 3, 28),
        (6, 2, 29),
        (7, 2, 29),
    ]
    for y, x0, x1 in roof_spans:
        for x in range(x0, x1 + 1):
            t = (x - 2) / 27.0
            shingle_seam = ((x + (2 if y >= 5 else 0)) % 4 == 0)
            if x in (x0, x1):
                col = dwd[0]
            elif y == 5 and x not in (x0 + 1, x1 - 1):
                col = wd[2] if t < 0.55 else wd[1]
            elif shingle_seam:
                col = wd[3] if t < 0.5 else wd[1]
            else:
                if t < 0.35:
                    col = cdr[5] if y in (3, 6) else fwd[4]
                elif t < 0.70:
                    col = cdr[4] if y in (3, 6) else fwd[3]
                else:
                    col = cdr[3] if y == 3 else cdr[2]
            c.set(x, y, col)

    # Tropical sea-moss patch on upper-right roof shingle
    c.pts([(22, 4), (23, 4), (23, 5)], mos[3])
    c.set(22, 3, mos[4])

    # Front eave board thickness (y=8) + dark under-eave shadow (y=9)
    c.hline(2, 29, 8, dwd[0])
    c.hline(3, 16, 8, fwd[4])
    c.hline(17, 28, 8, wd[3])
    c.hline(3, 28, 9, dwd[0])

    c.save("pi-well")


def main() -> None:
    draw_treasure_heap()
    draw_treasure_urn()
    draw_treasure_x()
    draw_tree_broad()
    draw_tree_fruit()
    draw_wardrobe_ship()
    draw_well()
    print(f"Generated 7 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
