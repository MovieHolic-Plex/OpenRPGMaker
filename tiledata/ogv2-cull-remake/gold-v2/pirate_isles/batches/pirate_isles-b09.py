#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b09 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually crafted with bespoke 3/4 top-down orthographic geometry
and zero generic box templates.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b09_out"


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
# 1. pi-rowboat (32x16) — Small wooden rowboat with two benches & oars, floating
# ---------------------------------------------------------------------------
def draw_pi_rowboat() -> None:
    c = Canvas(32, 16)
    ink = P["ink"]
    dw = P["darkwood"]
    wd = P["wood"]
    fw = P["floorwood"]
    ch = P["cha"]
    st = P["straw"]
    sl = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]

    # Water contact ripple & shadow ring beneath the floating hull
    c.hline(5, 25, 13, ink[0])
    c.hline(7, 23, 14, gl[2])
    c.pts([(4, 12), (5, 13), (26, 12), (27, 11), (28, 10)], gl[3])
    c.pts([(6, 13), (8, 13), (14, 14), (19, 13), (22, 13), (25, 12)], gl[5])
    c.pts([(7, 13), (15, 13), (20, 13), (24, 12)], wh[5])
    c.pts([(11, 14), (17, 14), (23, 13)], tl[3])

    # Curved boat hull silhouette: stern transom on left (x=3..5), pointed bow on right (x=25..29)
    hull_bounds: dict[int, tuple[int, int, int]] = {
        3: (4, 8, 10),
        4: (3, 8, 11),
        5: (3, 9, 12),
        6: (3, 9, 12),
        7: (2, 9, 12),
        8: (2, 9, 13),
        9: (2, 9, 13),
        10: (2, 9, 13),
        11: (2, 9, 13),
        12: (2, 9, 13),
        13: (2, 9, 13),
        14: (2, 9, 13),
        15: (2, 9, 13),
        16: (2, 9, 13),
        17: (2, 9, 13),
        18: (2, 9, 13),
        19: (2, 9, 13),
        20: (2, 9, 13),
        21: (2, 9, 12),
        22: (3, 8, 12),
        23: (3, 8, 12),
        24: (3, 8, 11),
        25: (3, 7, 11),
        26: (4, 7, 10),
        27: (4, 6, 9),
        28: (4, 6, 8),
        29: (5, 5, 6),
    }

    for x, (y_far, y_near, y_bot) in hull_bounds.items():
        c.set(x, y_far, dw[2] if x < 24 else dw[1])
        if y_far + 1 < y_near:
            c.set(x, y_far + 1, ch[5] if x < 23 else ch[6])
        for y in range(y_far + 2, y_near):
            if y == y_far + 2:
                c.set(x, y, dw[2])
            elif y == y_far + 3:
                c.set(x, y, fw[1] if x % 4 != 0 else dw[1])
            else:
                c.set(x, y, fw[2] if x % 3 != 0 else fw[1])

        c.set(x, y_near, ch[6] if 6 <= x <= 23 else ch[5])

        for y in range(y_near + 1, y_bot + 1):
            if y == y_bot:
                c.set(x, y, dw[1])
            elif y == y_near + 1:
                c.set(x, y, ch[4] if x < 22 else ch[3])
            elif y == y_near + 2:
                c.set(x, y, ch[3] if x < 20 else wd[3])
            else:
                c.set(x, y, wd[2])

    # Stern flat wooden transom plank on left (x=2..3) + small stern seat
    c.vline(2, 5, 9, dw[1])
    c.vline(3, 4, 8, ch[4])
    c.set(3, 4, ch[6])
    c.fill(4, 5, 5, 7, fw[3])
    c.set(5, 5, fw[4])
    c.vline(6, 5, 7, dw[1])

    # Pointed bow stempost, bow deck triangle & coiled mooring rope (x=25..29)
    c.pts([(25, 5), (25, 6), (26, 5), (26, 6), (27, 5)], fw[4])
    c.pts([(28, 4), (29, 4)], dw[2])
    c.pts([(28, 5), (29, 5)], ch[7])
    c.set(30, 5, dw[1])
    c.pts([(26, 4), (27, 4)], st[4])
    c.pts([(27, 5), (28, 6)], st[3])
    c.set(29, 6, st[2])

    # Two distinct uninterrupted 3/4 wooden thwart benches spanning across the open hull!
    for bx in (10, 18):
        for y in range(3, 9):
            c.set(bx - 1, y, dw[1])
            c.set(bx, y, ch[6])
            c.set(bx + 1, y, ch[5])
            c.set(bx + 2, y, ch[4])
            if y < 8:
                c.set(bx + 3, y, dw[1])
        c.set(bx, 3, ch[7])
        c.set(bx + 1, 3, ch[6])

    # Forged iron oarlocks mounted on far & near gunwales
    c.pts([(14, 2), (15, 2)], sl[4])
    c.pts([(14, 9), (15, 9)], sl[5])

    # Far Oar: Resting in far oarlock (x=14, y=2), blade angling back-left behind far gunwale!
    c.pts([(16, 4), (15, 3)], fw[5])             # grip inside hull
    c.pts([(13, 2), (12, 1), (11, 1)], ch[6])    # shaft extending over far gunwale
    c.pts([(8, 1), (9, 1), (10, 1), (7, 2), (8, 2), (9, 2)], ch[5])  # far oar paddle blade
    c.pts([(8, 1), (9, 1)], ch[7])

    # Near Oar: Resting in near oarlock (x=14, y=9), angling forward-left into the water!
    c.pts([(16, 7), (15, 8)], fw[5])             # grip inside boat
    c.pts([(14, 9), (13, 10), (12, 11)], ch[6])  # shaft crossing near gunwale
    c.pts([(14, 10), (13, 11)], dw[1])
    c.pts([(11, 12), (10, 12), (9, 13), (10, 13)], ch[6])  # near paddle blade in water
    c.pts([(9, 12), (8, 13)], ch[7])
    c.pts([(8, 14), (10, 14), (11, 13)], gl[6])
    c.set(7, 14, wh[6])

    c.save("pi-rowboat")


# ---------------------------------------------------------------------------
# 2. pi-rug-tavern (32x32) — Red woven rug with gold diamond medallion & fringe
# ---------------------------------------------------------------------------
def draw_pi_rug_tavern() -> None:
    c = Canvas(32, 32)
    dw = P["darkwood"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    og = P["orange"]
    rt = P["rooftile"]
    tl = P["teal"]
    nv = P["navy"]
    st = P["straw"]
    cr = P["cream"]

    # Subtle grounded contact shadow under bottom & right fabric selvedge
    c.hline(4, 28, 28, dw[0])
    c.vline(28, 6, 27, dw[0])

    # Woven tassel fringes on left (x=1..3) and right (x=28..30) ends
    for y in range(6, 27):
        if y % 2 == 0:
            c.set(3, y, st[4])
            c.set(2, y, cr[4] if y < 18 else st[3])
            if y % 4 == 0:
                c.set(1, y, st[3])
            c.set(28, y, st[3])
            c.set(29, y, st[4] if y < 16 else st[2])
            if y % 4 == 2:
                c.set(30, y, st[2])
                c.set(30, y + 1, dw[0])
        else:
            c.set(3, y, st[2])
            c.set(28, y, st[1])

    # Main woven body: x=4..27, y=5..27 (24x23 with 1px front fabric thickness at y=27)
    for y in range(5, 27):
        for x in range(4, 28):
            weave = (x + y) % 2
            zone = (x - 4) + (y - 5)
            if zone < 18:
                base = rd[3] if weave == 0 else mp[4]
            elif zone < 32:
                base = rd[2] if weave == 0 else mp[3]
            else:
                base = mp[2] if weave == 0 else rd[2]
            c.set(x, y, base)

    # Outer dark burgundy selvedge binding & 1px front thickness (y=27)
    c.hline(4, 27, 5, rd[1])
    c.hline(4, 27, 26, rd[1])
    c.vline(4, 5, 26, rd[2])
    c.vline(27, 5, 26, mp[1])
    c.set(19, 5, mp[1])
    c.set(11, 26, mp[1])
    for x in range(4, 28):
        c.set(x, 27, rd[0] if x % 3 != 0 else mp[1])

    # Ornate gold & navy patterned border frame (x=6..25, y=7..24)
    c.hline(6, 25, 7, yl[4])
    c.hline(6, 25, 24, yl[3])
    c.vline(6, 7, 24, yl[4])
    c.vline(25, 7, 24, yl[3])

    for x in range(7, 25):
        c.set(x, 8, nv[1] if x % 2 == 0 else og[4])
        c.set(x, 23, nv[1] if x % 2 == 1 else yl[3])
    for y in range(8, 24):
        c.set(7, y, nv[1] if y % 2 == 0 else og[4])
        c.set(24, y, nv[1] if y % 2 == 1 else yl[3])

    c.hline(8, 23, 9, mp[1])
    c.hline(8, 23, 22, mp[1])
    c.vline(8, 9, 22, mp[1])
    c.vline(23, 9, 22, mp[1])

    # Four corner teal-and-gold flourishes inside the crimson field
    corners = [
        (9, 10, 1, 1),
        (22, 10, -1, 1),
        (9, 21, 1, -1),
        (22, 21, -1, -1),
    ]
    for cx, cy, dx, dy in corners:
        c.set(cx, cy, yl[4])
        c.set(cx + dx, cy, og[4])
        c.set(cx, cy + dy, og[4])
        c.set(cx + dx, cy + dy, tl[3])
        c.set(cx + 2 * dx, cy, yl[3])
        c.set(cx, cy + 2 * dy, yl[3])

    # Central Gold Diamond Medallion (foreshortened slightly in 3/4)
    for y in range(10, 22):
        for x in range(9, 23):
            dx = abs(x - 15.5)
            dy = abs(y - 15.5) * 1.18
            d = dx + dy
            if 5.2 <= d <= 6.3:
                c.set(x, y, mp[1])
            elif 4.1 <= d < 5.2:
                c.set(x, y, yl[5] if (x + y) < 31 else og[4])
            elif 2.9 <= d < 4.1:
                c.set(x, y, tl[3] if (x + y) < 31 else tl[2])
            elif 1.7 <= d < 2.9:
                c.set(x, y, rt[6] if (x + y) <= 31 else og[4])
            elif d < 1.7:
                c.set(x, y, rd[3] if d > 0.9 else yl[5])

    c.pts([(15, 10), (16, 10)], yl[5])
    c.pts([(15, 21), (16, 21)], og[4])
    c.pts([(9, 15), (9, 16)], yl[5])
    c.pts([(22, 15), (22, 16)], og[4])

    c.save("pi-rug-tavern")


# ---------------------------------------------------------------------------
# 3. pi-sacks (16x16) — Open burlap grain sack showing grain + closed sack behind
# ---------------------------------------------------------------------------
def draw_pi_sacks() -> None:
    c = Canvas(16, 16)
    dw = P["darkwood"]
    sl = P["soil"]
    ea = P["earth"]
    st = P["straw"]
    ch = P["cha"]
    yl = P["yellow"]
    og = P["orange"]
    rt = P["rooftile"]

    # Ground contact shadow
    c.hline(2, 13, 14, dw[0])
    c.pts([(1, 12), (2, 13), (14, 13)], dw[0])

    # --- Back/Left Closed Tied Burlap Sack (x=1..8, y=1..12) ---
    c.pts([(3, 1), (5, 1)], st[4])
    c.pts([(2, 1), (6, 1)], sl[1])
    c.pts([(3, 2), (4, 2), (5, 2)], st[3])
    c.pts([(2, 2), (6, 2)], ea[1])
    c.pts([(3, 3), (4, 3), (5, 3)], og[4])
    c.set(2, 3, sl[1])
    c.set(6, 3, og[2])

    back_rows = {
        4: (2, 7),
        5: (1, 8),
        6: (1, 8),
        7: (1, 8),
        8: (1, 8),
        9: (1, 7),
        10: (1, 7),
        11: (2, 6),
        12: (2, 6),
    }
    for y, (x0, x1) in back_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 12:
                c.set(x, y, sl[0] if y > 9 else sl[1])
            elif x == x1:
                c.set(x, y, sl[1])
            elif x <= 3 and y <= 8:
                c.set(x, y, st[4] if (x + y) % 2 == 0 else ea[4])
            elif x <= 5 and y <= 10:
                c.set(x, y, st[3] if (x + y) % 2 == 0 else ea[2])
            else:
                c.set(x, y, st[2])
    c.pts([(3, 4), (3, 5), (2, 6)], ea[1])
    c.pts([(5, 4), (6, 5)], sl[1])

    # --- Front/Right Slouchy Pear-Shaped Open Grain Sack (x=5..14, y=4..13) ---
    # Pear-shaped organic burlap belly (narrower neck at y=6..8, bulging bottom at y=10..12)
    belly_rows = {
        6: (6, 13),
        7: (6, 13),
        8: (6, 13),
        9: (5, 14),
        10: (5, 14),
        11: (5, 14),
        12: (5, 14),
        13: (6, 13),
    }
    for y, (x0, x1) in belly_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, sl[1] if y < 12 else sl[0])
            elif x == x1 or y == 13:
                c.set(x, y, sl[0])
            elif x <= 8 and y <= 11:
                c.set(x, y, ch[6] if (x + y) % 2 == 0 else ea[4])
            elif x <= 11 and y <= 12:
                c.set(x, y, ch[5] if (x + y) % 2 == 0 else ea[3])
            else:
                c.set(x, y, ea[2] if y < 11 else sl[2])

    # Curved 3/4 rolled burlap mouth & heaped golden grain mound (x=6..13, y=4..9)
    c.hline(7, 12, 4, sl[1])
    c.pts([(6, 5), (13, 5)], sl[1])
    # Heaped golden grain mound peaking in the middle (y=5..7)
    c.pts([(8, 5), (9, 5), (10, 5), (11, 5)], yl[5])
    c.pts([(7, 5), (12, 5)], og[4])
    c.pts([(7, 6), (8, 6), (9, 6), (10, 6), (11, 6), (12, 6)], og[4])
    c.pts([(8, 6), (10, 6)], rt[6])
    c.pts([(9, 6), (11, 6)], yl[5])
    c.pts([(8, 7), (9, 7), (10, 7), (11, 7)], og[5])
    c.set(11, 7, og[3])

    # Curved rolled-down burlap collar cuff dipping naturally in the front!
    c.pts([(6, 6), (6, 7), (7, 7)], ch[6])
    c.pts([(12, 7), (13, 6), (13, 7)], ea[3])
    c.pts([(7, 8), (8, 8), (9, 8)], ch[6])
    c.pts([(10, 8), (11, 8), (12, 8)], ch[5])
    # Curved crease shadow under rolled cuff + slouchy side fold
    c.pts([(6, 8), (7, 9), (8, 9), (9, 9), (10, 9), (11, 9), (12, 8)], sl[1])
    c.pts([(7, 10), (7, 11), (8, 11)], ch[6])   # plump belly highlight
    c.pts([(10, 11), (11, 12)], sl[1])          # diagonal fabric fold

    c.save("pi-sacks")


# ---------------------------------------------------------------------------
# 4. pi-sea-chest (16x16) — Sailor's sea chest with teal lid, iron corners & rope handles
# ---------------------------------------------------------------------------
def draw_pi_sea_chest() -> None:
    c = Canvas(16, 16)
    ink = P["ink"]
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    tl = P["teal"]
    sl = P["steel"]
    og = P["orange"]
    yl = P["yellow"]
    st = P["straw"]

    # Ground contact shadow
    c.hline(2, 14, 14, ink[0])
    c.pts([(1, 13), (14, 13)], ink[0])

    # --- 3/4 Top Plane: Teal-Painted Wooden Lid (x=2..13, y=2..6 -> 5px deep!) ---
    c.hline(2, 13, 1, tl[0])
    for y in range(2, 6):
        c.set(2, y, tl[1])
        c.set(13, y, tl[0])
        for x in range(3, 13):
            if y == 2:
                c.set(x, y, tl[4] if x < 10 else tl[3])
            elif y == 4:
                c.set(x, y, tl[2])
            else:
                c.set(x, y, tl[3] if x < 11 else tl[2])

    # Unbroken sunlit front bevel lip of the teal lid at y=6
    c.hline(3, 12, 6, tl[4])
    c.hline(4, 10, 6, tl[5])

    # Forged dark iron corner straps on all 4 corners of the lid
    c.pts([(2, 1), (3, 1), (12, 1), (13, 1)], sl[1])
    c.pts([(2, 2), (3, 2)], sl[4])
    c.pts([(12, 2), (13, 2)], sl[3])
    c.pts([(2, 5), (3, 5)], sl[3])
    c.pts([(2, 6), (3, 6)], sl[5])
    c.pts([(12, 5), (13, 5)], sl[2])
    c.pts([(12, 6), (13, 6)], sl[4])

    # --- Lid Overhang Eave Shadow (y=7) ---
    c.hline(2, 13, 7, dw[1])
    c.pts([(2, 7), (13, 7)], sl[1])

    # --- Front Vertical Chest Body (x=2..13, y=8..13) ---
    for y in range(8, 13):
        for x in range(3, 13):
            if y == 10:
                c.set(x, y, dw[2])
            elif x < 9:
                c.set(x, y, ch[5] if y in (8, 11) else ch[4])
            else:
                c.set(x, y, ch[4] if y in (8, 11) else wd[3])

    # Heavy iron corner brackets down the front edges
    for y in range(8, 13):
        c.set(2, y, sl[2] if y % 2 == 0 else sl[1])
        c.set(3, y, sl[4] if y in (8, 11) else sl[3])
        c.set(12, y, sl[3] if y in (8, 11) else sl[2])
        c.set(13, y, sl[1])

    # Bottom chest skid feet (x=2..4 and x=11..13 at y=13)
    c.pts([(2, 13), (3, 13), (4, 13)], dw[2])
    c.set(3, 13, sl[3])
    c.hline(5, 10, 13, ink[0])
    c.pts([(11, 13), (12, 13), (13, 13)], dw[1])
    c.set(12, 13, sl[2])

    # Gleaming brass hasp lock escutcheon centered at x=7..8, y=7..9
    c.pts([(7, 7), (8, 7)], yl[5])
    c.pts([(7, 8), (8, 8)], og[5])
    c.set(8, 8, dw[0])
    c.pts([(7, 9), (8, 9)], og[4])

    # Protruding braided hemp rope handles looping out at left (x=0..1) and right (x=14..15)
    c.set(1, 8, sl[3])
    c.set(1, 9, st[5])
    c.set(0, 10, st[4])
    c.set(1, 10, dw[1])
    c.set(1, 11, st[3])
    c.set(1, 12, dw[0])

    c.set(14, 8, sl[2])
    c.set(14, 9, st[4])
    c.set(15, 10, st[3])
    c.set(14, 10, dw[1])
    c.set(14, 11, st[2])
    c.set(14, 12, dw[0])

    c.save("pi-sea-chest")


# ---------------------------------------------------------------------------
# 5. pi-sea-stack (32x32) — Craggy rocky islet sea stack in water with surf foam ring
# ---------------------------------------------------------------------------
def draw_pi_sea_stack() -> None:
    c = Canvas(32, 32)
    sn = P["stone"]
    fg = P["flagstone"]
    kr = P["kuro"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    fl = P["foliage"]
    ms = P["moss"]
    cr = P["cream"]

    # --- 1. Swirling 3/4 Elliptical Surf Foam Ring at Base (y=18..29, x=2..29) ---
    for y in range(18, 30):
        for x in range(2, 30):
            dx = (x - 15.8) / 13.2
            dy = (y - 23.8) / 5.2
            ang = math.atan2(dy, dx)
            wobble = 0.09 * math.sin(ang * 5.0 + 0.7) + 0.07 * math.cos(ang * 3.0)
            r = math.hypot(dx, dy) + wobble
            if 0.87 <= r <= 1.03:
                if ((x * 7 + y * 11) % 5) in (0, 1):
                    c.set(x, y, gl[5] if y < 25 else gl[4])
                elif ((x + y) % 4) == 0:
                    c.set(x, y, tl[4])
            elif 0.69 <= r < 0.87:
                if ((x * 3 + y * 5) % 4) == 0:
                    c.set(x, y, gl[4])
                else:
                    c.set(x, y, wh[5] if y >= 23 else cw[4])
            elif 0.50 <= r < 0.69:
                c.set(x, y, wh[6] if (x + y) % 3 != 0 else gl[6])

    c.pts([(2, 23), (3, 26), (7, 29), (15, 30), (24, 29), (29, 25), (28, 21)], gl[5])
    c.pts([(4, 25), (11, 29), (21, 29), (27, 26)], wh[5])

    # --- 2. Organic Tapering Craggy Sea-Stack Silhouette (NO plumb straight walls!) ---
    # Main peak tapers upward naturally from wide rocky base (x=5..26) to craggy crown (x=9..16)
    main_span: dict[int, tuple[int, int]] = {
        2: (10, 15),
        3: (9, 16),
        4: (8, 17),
        5: (8, 18),
        6: (8, 18),
        7: (8, 18),
        8: (7, 19),
        9: (7, 19),
        10: (7, 19),
        11: (6, 20),
        12: (6, 23),   # right sister crag merges organically!
        13: (6, 24),
        14: (6, 25),
        15: (5, 25),
        16: (5, 26),
        17: (5, 26),
        18: (4, 26),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 25),
        24: (6, 24),
        25: (8, 21),
    }

    for y, (x0, x1) in main_span.items():
        for x in range(x0, x1 + 1):
            # Carve V-notch Saddle at y=11..13 between main spire (x<=18) & right sister crag (x>=20)
            if y == 11 and x > 18:
                continue
            if y == 12 and x in (19, 20):
                continue
            if y == 13 and x == 19:
                continue

            if x == x0:
                c.set(x, y, sn[2] if y < 14 else sn[1])
            elif x == x1:
                c.set(x, y, kr[1] if y < 19 else kr[0])
            elif y <= 7:
                c.set(x, y, sn[5] if x < 14 else sn[4])
            else:
                # Diagonal meandering rock ridge & clefts instead of straight vertical stripes!
                ridge_x = 10 + (y - 8) // 4
                cleft_x = 14 + (y - 9) // 3
                spur_cleft = 19 - (y - 14) // 4
                if x == cleft_x and 9 <= y <= 22:
                    c.set(x, y, sn[1] if y < 17 else kr[1])
                elif x == spur_cleft and 14 <= y <= 23:
                    c.set(x, y, kr[1])
                elif x < ridge_x:
                    c.set(x, y, sn[5] if (x + y) % 5 != 0 else sn[4])
                elif x == ridge_x:
                    c.set(x, y, cr[3] if y < 17 else sn[5])
                elif x < cleft_x:
                    c.set(x, y, sn[4] if y < 19 else sn[3])
                elif x < spur_cleft:
                    c.set(x, y, sn[2] if y < 19 else fg[1])
                elif x <= 22 and y <= 16:
                    # Sunlit 3/4 sloped cap of the right sister crag
                    c.set(x, y, sn[5] if x <= 21 else sn[4])
                elif x <= 23:
                    c.set(x, y, sn[3] if y < 20 else sn[2])
                else:
                    c.set(x, y, sn[1] if y < 21 else kr[2])

    # Stepped diagonal rock ledges & strata shadows
    c.pts([(8, 8), (9, 8), (10, 8), (11, 9), (12, 9), (13, 8), (14, 8), (15, 8)], sn[1])
    c.pts([(8, 9), (9, 9), (10, 9), (13, 9), (14, 9)], sn[6])
    c.pts([(6, 15), (7, 15), (8, 16), (9, 16)], sn[2])
    c.pts([(6, 16), (7, 16), (8, 17)], sn[5])
    c.pts([(21, 13), (22, 13), (21, 14)], ms[4])
    c.set(22, 14, ms[2])

    # Lush clustered coastal moss & shrub tuft crowning the 3/4 top plateau (y=2..8)
    c.pts([(9, 3), (10, 2), (11, 2), (10, 3), (11, 3), (9, 4), (10, 4)], fl[5])
    c.pts([
        (12, 3), (13, 3), (14, 3), (8, 4), (11, 4), (12, 4), (13, 4),
        (8, 5), (9, 5), (10, 5), (11, 5), (12, 5), (9, 6), (10, 6),
    ], fl[4])
    c.pts([
        (14, 4), (15, 4), (13, 5), (14, 5), (15, 5), (16, 5),
        (11, 6), (12, 6), (14, 6), (15, 6), (10, 7), (14, 7),
    ], fl[2])

    # Undulating wet tidal rock zone & lively diagonal surf splashes (NO flat horizontal bar!)
    for x in range(5, 27):
        tide_y = 22 + int(round(math.sin(x * 0.65) * 1.1))
        for y in (tide_y, tide_y + 1):
            if c.get(x, y) != TRANSPARENT:
                c.set(x, y, kr[2] if x < 14 else kr[1])

    c.pts([
        (5, 23), (6, 24), (7, 25), (8, 24), (9, 25), (11, 26), (12, 25),
        (13, 24), (15, 26), (16, 25), (19, 25), (20, 24), (22, 25), (24, 24), (25, 23),
    ], wh[6])
    c.pts([(10, 25), (14, 25), (17, 25), (18, 26), (21, 25), (23, 24)], gl[6])
    c.pts([(8, 26), (12, 27), (18, 27), (22, 26)], tl[4])

    c.save("pi-sea-stack")


# ---------------------------------------------------------------------------
# 6. pi-shelf-hut (16x32) — Tall bamboo shelf at 3/4 with water gourd on top, pots & basket
# ---------------------------------------------------------------------------
def draw_pi_shelf_hut() -> None:
    c = Canvas(16, 32)
    ink = P["ink"]
    dw = P["darkwood"]
    st = P["straw"]
    yl = P["yellow"]
    ch = P["cha"]
    og = P["orange"]
    rt = P["rooftile"]
    br = P["brick"]
    ak = P["aka"]
    md = P["midori"]
    tl = P["teal"]
    rd = P["red"]

    # Ground contact shadow
    c.hline(1, 14, 30, ink[0])
    c.hline(2, 14, 31, dw[0])

    # --- 1. 3/4 Bamboo Top Shelf Plane (x=1..14, y=3..8 -> 6px deep!) ---
    c.pts([(1, 2), (2, 2), (13, 2), (14, 2)], st[1])
    c.hline(3, 12, 2, st[1])
    c.pts([(1, 3), (2, 3)], yl[5])
    c.pts([(13, 3), (14, 3)], yl[4])

    for y in range(3, 8):
        c.set(1, y, st[2])
        c.set(2, y, yl[4] if y != 5 else ch[3])
        c.set(13, y, yl[3] if y != 5 else ch[3])
        c.set(14, y, st[1])
        for x in range(3, 13):
            if y == 5:
                c.set(x, y, st[2])
            elif y in (3, 6):
                c.set(x, y, yl[4] if x < 10 else st[4])
            else:
                c.set(x, y, st[5] if x < 9 else yl[3])

    c.hline(3, 12, 8, yl[5])
    c.pts([(1, 8), (2, 8)], ch[5])
    c.pts([(13, 8), (14, 8)], ch[4])
    c.hline(3, 12, 9, dw[1])

    # --- Water Gourd ("윗면에 물 박") resting on the 3/4 top bamboo plane (x=8..12, y=0..6) ---
    c.set(10, 0, ch[6])
    c.pts([(9, 1), (10, 1), (11, 1)], og[4])
    c.set(9, 1, rt[6])
    c.pts([(9, 2), (10, 2), (11, 2)], rd[3])
    c.set(8, 3, rd[2])
    for y in range(3, 7):
        for x in range(8, 13):
            if x in (8, 12) and y in (3, 6):
                continue
            if x == 12 or y == 6:
                c.set(x, y, og[1])
            elif x <= 9 and y <= 4:
                c.set(x, y, rt[6])
            elif x <= 10 and y <= 5:
                c.set(x, y, og[4])
            else:
                c.set(x, y, og[3])
    c.pts([(11, 6), (12, 6), (10, 7), (11, 7)], st[1])

    # --- 2. Vertical Front Bamboo Posts & Recessed Back Wall ---
    for y in range(9, 31):
        is_node = y in (13, 23)
        c.set(1, y, st[1] if is_node else st[3])
        c.set(2, y, st[2] if is_node else yl[4])
        c.set(13, y, st[1] if is_node else yl[3])
        c.set(14, y, dw[1] if is_node else st[1])

    for y in range(10, 28):
        for x in range(3, 13):
            c.set(x, y, dw[1] if x % 3 == 0 else dw[2])

    # --- 3. Upper Compartment (y=10..17): Round 3/4 Clay Pot + Bottle Gourd ---
    # Round-rimmed terracotta clay pot on left (x=3..7, y=11..17) — smooth 3/4 elliptical lip!
    c.pts([(4, 11), (5, 11), (6, 11)], ak[5])        # continuous back rim arc (no ears!)
    c.pts([(3, 12), (7, 12)], ak[4])                 # side lip edges
    c.pts([(4, 12), (5, 12), (6, 12)], dw[0])        # dark pot interior mouth
    c.pts([(4, 13), (5, 13), (6, 13)], ak[6])        # bright sunlit front collar lip!
    for y in range(14, 18):
        for x in range(3, 8):
            if y == 17 and x in (3, 7):
                continue
            if x == 3 or (x == 4 and y == 15):
                c.set(x, y, ak[6] if y == 15 else ak[5])
            elif x <= 5:
                c.set(x, y, br[5])
            elif x == 6:
                c.set(x, y, br[3])
            else:
                c.set(x, y, br[1])

    # Green-gold bottle gourd on right (x=9..12, y=11..17)
    c.set(10, 11, ch[5])
    c.pts([(10, 12), (11, 12)], md[5])
    c.pts([(10, 13), (11, 13)], ch[4])
    for y in range(14, 18):
        for x in range(9, 13):
            if y == 17 and x in (9, 12):
                continue
            if x == 9:
                c.set(x, y, md[6] if y == 15 else md[5])
            elif x <= 11:
                c.set(x, y, md[4])
            else:
                c.set(x, y, md[2])

    # Middle bamboo shelf bar (y=18..19) + rattan X-lashings
    c.hline(3, 12, 18, yl[4])
    c.hline(3, 12, 19, st[2])
    c.pts([(1, 18), (2, 18), (1, 19), (2, 19)], ch[4])
    c.set(2, 18, ch[6])
    c.pts([(13, 18), (14, 18), (13, 19), (14, 19)], ch[3])
    c.set(13, 18, ch[5])
    c.hline(3, 12, 20, dw[0])

    # --- 4. Lower Compartment (y=21..27): Woven Basket + Glazed Sea Jar ---
    c.hline(3, 8, 21, ch[6])
    c.pts([(4, 21), (7, 21)], st[5])
    for y in range(22, 28):
        for x in range(3, 9):
            if y == 27 and x in (3, 8):
                continue
            if x == 8 or y == 27:
                c.set(x, y, ch[2])
            else:
                c.set(x, y, ch[6] if (x + y) % 2 == 0 else ch[4])

    c.pts([(10, 22), (11, 22)], ch[5])
    for y in range(23, 28):
        c.set(10, y, tl[4] if y < 26 else tl[3])
        c.set(11, y, tl[3] if y < 26 else tl[2])
        c.set(12, y, tl[1])
    c.set(10, 24, tl[5])

    # Bottom bamboo shelf bar (y=28)
    c.hline(3, 12, 28, yl[4])
    c.pts([(1, 28), (2, 28)], ch[5])
    c.pts([(13, 28), (14, 28)], ch[4])
    c.hline(3, 12, 29, dw[0])

    c.save("pi-shelf-hut")


# ---------------------------------------------------------------------------
# 7. pi-shells (16x16) — Scattered seashells and a tilted coral starfish on sand
# ---------------------------------------------------------------------------
def draw_pi_shells() -> None:
    c = Canvas(16, 16)
    sl = P["soil"]
    ak = P["aka"]
    rd = P["red"]
    og = P["orange"]
    cr = P["cream"]
    kn = P["kinari"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    ch = P["cha"]

    # --- 1. Natural Tilted 5-Armed Coral Starfish (lower-left: x=1..8, y=7..14) ---
    # Contact shadows under the 5 radiating arms
    c.pts([
        (5, 8), (1, 10), (2, 10), (8, 10), (7, 11),
        (2, 14), (3, 14), (7, 14), (5, 13),
    ], sl[1])

    # Organic 5-pointed sea star with swept arms (not a stick figure!):
    # Top arm: (4,7)-(4,8), Upper-left arm swept UP: (1,8)-(2,9),
    # Upper-right arm swept UP-right: (7,8)-(6,9),
    # Lower-left arm: (1,13)-(2,12)-(3,11), Lower-right arm: (7,13)-(6,12)-(5,11)
    star_pts = [
        (4, 7), (4, 8),
        (1, 8), (2, 9), (7, 8), (8, 9), (6, 9),
        (3, 9), (4, 9), (5, 9),
        (3, 10), (4, 10), (5, 10),
        (3, 11), (4, 11), (5, 11),
        (2, 12), (3, 12), (5, 12), (6, 12),
        (1, 13), (2, 13), (6, 13), (7, 13),
    ]
    c.pts(star_pts, ak[4])
    # Sunlit upper-left ridges & pale central ossicle dots
    c.pts([(4, 7), (1, 8), (2, 9), (3, 9), (3, 10), (2, 12), (1, 13)], ak[5])
    c.pts([(4, 9), (4, 10)], cr[5])
    c.pts([(4, 8), (3, 11), (5, 10), (6, 9)], og[5])
    c.pts([(8, 9), (5, 11), (6, 12), (7, 13), (2, 13)], rd[2])

    # --- 2. Spiral Pink-Lip Queen Conch Shell (upper-right: x=8..14, y=2..7) ---
    c.pts([(9, 7), (10, 7), (11, 7), (12, 7), (13, 6), (14, 5)], sl[1])
    c.pts([(13, 2), (14, 3), (13, 3), (12, 3)], cr[4])
    c.pts([(10, 3), (11, 3), (10, 4), (11, 4), (12, 4)], cr[5])
    c.pts([(9, 4), (9, 5), (10, 5)], cr[6])
    c.pts([(12, 5), (13, 4), (13, 5)], cr[2])
    c.set(11, 3, kn[2])
    c.pts([(8, 5), (8, 6), (9, 6), (10, 6), (11, 6)], pk[4])
    c.pts([(8, 5), (9, 6)], pk[5])
    c.set(10, 6, rd[2])

    # --- 3. Ribbed Pearl-White Scallop Fan Shell (lower-right: x=10..14, y=10..14) ---
    c.pts([(11, 14), (12, 14), (13, 14), (14, 13)], sl[1])
    c.pts([
        (11, 10), (12, 10), (13, 10),
        (10, 11), (11, 11), (12, 11), (13, 11), (14, 11),
        (10, 12), (11, 12), (12, 12), (13, 12), (14, 12),
        (11, 13), (12, 13), (13, 13),
    ], wh[5])
    c.pts([(11, 10), (10, 11), (11, 11), (12, 13)], wh[6])
    c.pts([(12, 10), (12, 11), (14, 11), (13, 12)], cw[3])
    c.pts([(11, 13), (13, 13)], kn[3])

    # --- 4. Small Golden Cowrie Shell (upper-left: x=3..5, y=2..4) ---
    c.pts([(4, 4), (5, 4), (5, 3)], sl[1])
    c.pts([(3, 2), (4, 2), (3, 3)], yl[5])
    c.set(4, 3, ch[4])

    c.save("pi-shells")


# ---------------------------------------------------------------------------
# 8. pi-ship-window (32x16) — Galleon stern-cabin leaded window showing sea, brass & 3/4 sill
# ---------------------------------------------------------------------------
def draw_pi_ship_window() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    fw = P["floorwood"]
    og = P["orange"]
    yl = P["yellow"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    wh = P["white"]
    kr = P["kuro"]

    # --- 1. Canted & Arched Pirate Galleon Stern Frame (x=2..29, y=0..11) ---
    # Galleon stern windows slope outward slightly toward the top (wider at top y=2, narrower at sill y=10)
    c.hline(8, 23, 0, dw[1])
    c.hline(8, 23, 1, ch[5])
    c.pts([(4, 1), (5, 1), (6, 1), (7, 1), (24, 1), (25, 1), (26, 1), (27, 1)], dw[1])
    c.hline(3, 28, 2, ch[4])
    c.hline(5, 22, 2, ch[5])
    c.hline(3, 28, 3, dw[1])  # deep upper window soffit shadow

    # Canted carved mahogany side jambs: x=2..4 at y=2..6, stepping inward 1px to x=3..5 at y=7..10
    for y in range(2, 11):
        lx = 2 if y <= 6 else 3
        rx = 29 if y <= 6 else 28
        c.set(lx, y, dw[1])
        c.set(lx + 1, y, ch[4] if y < 8 else wd[3])
        c.set(lx + 2, y, dw[2])
        c.set(rx - 2, y, dw[3] if y < 8 else dw[2])
        c.set(rx - 1, y, wd[2])
        c.set(rx, y, dw[0])

    # --- 2. Three Leaded Glass Casement Bays Showing Distant Ocean & Horizon (y=4..10) ---
    bays = [(5, 10), (12, 19), (21, 26)]
    for idx, (bx0, bx1) in enumerate(bays):
        for y in range(4, 11):
            for x in range(bx0, bx1 + 1):
                # Trim outer bottom corners where canted side jambs step inward
                if idx == 0 and y >= 7 and x == 5:
                    continue
                if idx == 2 and y >= 7 and x == 26:
                    continue
                # Distant ocean horizon at y=7: sky above (y=4..6), deep Caribbean sea below (y=7..10)
                if y == 4:
                    col = gl[4]
                elif y <= 6:
                    col = gl[6] if y == 6 else gl[5]
                elif y == 7:
                    col = tl[4] if (x % 4 != 1) else wh[5]
                elif y <= 9:
                    col = tl[3] if (x + y) % 2 == 0 else bl[3]
                else:
                    col = bl[2]
                c.set(x, y, col)

        # Arched top corner spandrels inside each casement bay
        c.pts([(bx0, 4), (bx1, 4)], dw[2])

        # Subtle diagonal leaded diamond muntin lattice + crisp ocean sun glint
        for y in range(4, 11):
            for x in range(bx0, bx1 + 1):
                if idx == 0 and y >= 7 and x == 5:
                    continue
                if idx == 2 and y >= 7 and x == 26:
                    continue
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    c.set(x, y, kr[2] if y >= 7 else gl[3])
        c.pts([(bx0 + 2, 5), (bx0 + 1, 6)], wh[6])
        if idx == 1:
            c.pts([(16, 5), (15, 6), (14, 8)], wh[5])

    # Two heavy carved wooden mullions separating the 3 casements (x=11 and x=20)
    for mx in (11, 20):
        for y in range(3, 11):
            c.set(mx, y, ch[4] if y < 6 else dw[3])
        c.set(mx, 7, og[5])  # brass casement latch

    # Ornate brass nautical fittings on crown & corners
    c.pts([(15, 1), (16, 1)], yl[5])
    c.pts([(15, 2), (16, 2)], og[5])
    c.pts([(3, 2), (4, 2), (3, 3)], og[5])
    c.set(3, 2, yl[5])
    c.pts([(27, 2), (28, 2), (28, 3)], og[4])
    c.set(28, 2, yl[4])
    c.pts([(4, 9), (4, 10)], og[4])
    c.pts([(27, 9), (27, 10)], og[3])

    # --- 3. Deep 3/4 Projecting Wooden Windowsill (y=11..13, 2px top + 1px front) & Corbels ---
    c.hline(2, 29, 11, ch[5])          # back sill joint against window frame
    c.hline(1, 30, 12, fw[5])          # bright sunlit front edge of 3/4 horizontal sill!
    c.pts([(1, 11), (1, 12), (30, 11), (30, 12)], og[4])  # brass sill corner caps
    c.hline(1, 30, 13, ch[3])          # sill vertical front face
    c.pts([(1, 13), (30, 13)], og[3])
    c.hline(2, 29, 14, dw[0])          # deep under-sill wall shadow
    # Carved wooden corbel brackets beneath the sill
    c.pts([(5, 14), (6, 14), (15, 14), (16, 14), (25, 14), (26, 14)], wd[3])
    c.pts([(5, 15), (6, 15), (15, 15), (16, 15), (25, 15), (26, 15)], dw[1])

    c.save("pi-ship-window")


# ---------------------------------------------------------------------------
# 9. pi-signpost (16x32) — Square wooden signpost at 3/4 with flat light top & 3 blank arrow boards
# ---------------------------------------------------------------------------
def draw_pi_signpost() -> None:
    c = Canvas(16, 32)
    ink = P["ink"]
    dw = P["darkwood"]
    wd = P["wood"]
    fw = P["floorwood"]
    cd = P["cedar"]
    ch = P["cha"]
    st = P["straw"]
    sl = P["steel"]
    sn = P["stone"]
    fl = P["foliage"]

    # Ground contact shadow
    c.hline(4, 13, 29, ink[0])
    c.hline(5, 12, 30, ink[0])

    # --- 1. Thick Square Timber Post (x=6..9, y=3..29) with Crisp 3/4 Flat Light Top ---
    c.hline(6, 9, 2, dw[2])
    for y in range(3, 6):
        c.set(5, y, dw[2])
        c.set(10, y, dw[1])
        for x in range(6, 10):
            if y == 5:
                c.set(x, y, cd[6])  # bright front edge of flat square post top!
            elif y == 3:
                c.set(x, y, cd[5])
            else:
                c.set(x, y, fw[5] if x < 9 else cd[4])

    c.hline(6, 9, 6, dw[2])  # eave shadow directly beneath post top bevel
    for y in range(7, 29):
        c.set(5, y, dw[2])
        c.set(6, y, fw[4] if y % 6 != 0 else fw[3])
        c.set(7, y, fw[3])
        c.set(8, y, wd[3])
        c.set(9, y, wd[2] if y % 5 != 0 else dw[2])
        c.set(10, y, dw[1])

    # Hemp rope lashing wrapped around lower post (y=25..26)
    c.pts([(6, 25), (7, 25), (8, 25)], st[5])
    c.set(9, 25, st[3])
    c.pts([(6, 26), (7, 26)], st[4])
    c.pts([(8, 26), (9, 26)], st[2])

    # --- 2. Three Blank Wooden Directional Arrow Boards (NO text, vertical nail pins!) ---
    # Arrow 1 (Upper, y=7..11): Pointing RIGHT (x=3..14) — Warm golden teak plank
    c.hline(3, 12, 6, dw[2])
    c.hline(3, 12, 7, ch[7])          # 1px sunlit 3/4 top plank thickness
    c.set(13, 7, dw[2])
    c.fill(3, 8, 12, 10, ch[5])       # clean blank wood face
    c.hline(3, 11, 8, ch[6])
    c.vline(2, 7, 10, dw[2])
    c.pts([(12, 8), (12, 9), (12, 10), (13, 8), (13, 9), (13, 10)], ch[5])
    c.set(13, 8, ch[7])
    c.set(14, 9, ch[6])
    c.pts([(14, 8), (15, 9), (14, 10), (13, 11)], dw[1])
    c.hline(3, 12, 11, dw[1])
    # Single vertical pair of tiny iron nail pins on post centerline (never looks like text!)
    c.pts([(7, 8), (7, 10)], sl[2])
    c.hline(6, 9, 12, dw[1])

    # Arrow 2 (Middle, y=13..17): Pointing LEFT (x=1..12) — Sun-bleached cedar driftwood
    c.hline(3, 12, 12, dw[2])
    c.hline(3, 12, 13, cd[6])         # 1px sunlit 3/4 top plank thickness
    c.set(2, 13, dw[2])
    c.fill(3, 14, 12, 16, cd[4])      # clean blank cedar face
    c.hline(3, 12, 14, cd[5])
    c.vline(13, 13, 16, dw[1])
    c.pts([(2, 14), (2, 15), (2, 16)], cd[5])
    c.set(2, 14, cd[6])
    c.set(1, 15, cd[6])
    c.pts([(1, 14), (0, 15), (1, 16), (2, 17)], dw[2])
    c.hline(3, 12, 17, dw[1])
    c.pts([(8, 14), (8, 16)], sl[2])
    c.hline(6, 9, 18, dw[1])

    # Arrow 3 (Lower, y=19..23): Pointing RIGHT (x=4..14) — Seasoned dark oak plank
    c.hline(4, 12, 18, dw[2])
    c.hline(4, 12, 19, fw[5])         # 1px sunlit 3/4 top plank thickness
    c.set(13, 19, dw[2])
    c.fill(4, 20, 12, 22, fw[3])      # clean blank oak face
    c.hline(4, 11, 20, fw[4])
    c.vline(3, 19, 22, dw[2])
    c.pts([(13, 20), (13, 21), (13, 22)], fw[3])
    c.set(13, 20, fw[5])
    c.set(14, 21, fw[4])
    c.pts([(14, 20), (15, 21), (14, 22), (13, 23)], dw[1])
    c.hline(4, 12, 23, dw[1])
    c.pts([(7, 20), (7, 22)], sl[1])
    c.hline(6, 9, 24, dw[1])

    # Coastal pebbles & tropical grass tuft around post base
    c.pts([(4, 28), (5, 28)], sn[4])
    c.set(4, 29, sn[2])
    c.pts([(11, 27), (10, 28), (11, 28), (12, 28)], fl[4])
    c.set(11, 27, fl[5])
    c.set(12, 29, fl[2])

    c.save("pi-signpost")


# ---------------------------------------------------------------------------
# 10. pi-skull-rock (32x32) — Large grey sea rock shaped like a skull, hollow eyes, mossy top
# ---------------------------------------------------------------------------
def draw_pi_skull_rock() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kr = P["kuro"]
    sn = P["stone"]
    fg = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]

    # Grounded contact shadow beneath craggy boulder base
    c.hline(4, 27, 29, ink[0])
    c.hline(6, 25, 30, ink[0])

    # --- 1. Organic Asymmetric Skull-Rock Crag Silhouette ---
    rock_rows: dict[int, tuple[int, int]] = {
        2: (10, 20),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (6, 26),
        14: (6, 25),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (6, 25),
        20: (6, 25),
        21: (5, 26),
        22: (4, 27),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (3, 28),
        27: (4, 27),
        28: (5, 26),
    }

    for y, (x0, x1) in rock_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, sn[1] if y < 22 else kr[1])
            elif x == x1:
                c.set(x, y, kr[1] if y < 20 else kr[0])
            elif y <= 11:
                if x < 14:
                    c.set(x, y, sn[5])
                elif x < 21:
                    c.set(x, y, sn[4])
                else:
                    c.set(x, y, sn[3])
            elif y <= 14:
                # Sculpted arched brow ridges over left & right sockets (NOT a straight bar!)
                dip = 1 if (14 <= x <= 17) else 0
                if y == 12 + dip:
                    c.set(x, y, sn[6] if x < 15 else sn[4])
                elif y == 13 + dip:
                    c.set(x, y, sn[5] if x < 16 else sn[3])
                else:
                    c.set(x, y, sn[3] if x < 17 else sn[2])
            else:
                if x < 10:
                    c.set(x, y, sn[4] if y < 22 else sn[3])
                elif x < 18:
                    c.set(x, y, sn[3] if y < 23 else sn[2])
                elif x < 23:
                    c.set(x, y, sn[2] if y < 23 else fg[1])
                else:
                    c.set(x, y, sn[1] if y < 24 else kr[2])

    # --- 2. Clustered 2~5px Lush Moss Cushions on 3/4 Cranium Dome (ZERO checkerboard dither!) ---
    # Base moss blanket across y=2..10 with uneven hanging lobes and exposed rock crag (13..16, 7..9)
    for y in range(2, 12):
        x0, x1 = rock_rows[y]
        for x in range(x0 + 1, x1):
            lobe = 10 + (1 if x in (7, 8, 9, 17, 18, 19, 23) else 0) - (1 if x in (13, 14, 15, 21) else 0)
            if y <= lobe:
                if 13 <= x <= 16 and 7 <= y <= 9:
                    continue  # exposed sunlit grey skull-dome rock patch
                if y == lobe:
                    c.set(x, y, ms[1] if x > 15 else fl[2])
                elif x < 16:
                    c.set(x, y, fl[4])
                else:
                    c.set(x, y, fl[3] if y < 8 else fl[2])

    # Hand-sculpted 3~5px sunlit moss cushions (upper-left bright clusters, lower-right deep pockets)
    bright_clumps = [
        # Cluster A (upper-left crown)
        (9, 3), (10, 3), (11, 3), (8, 4), (9, 4), (10, 4), (11, 4), (8, 5), (9, 5),
        # Cluster B (left temple cushion)
        (6, 6), (7, 6), (8, 6), (6, 7), (7, 7), (8, 7), (7, 8),
        # Cluster C (top-center ridge cushion)
        (13, 3), (14, 3), (15, 3), (13, 4), (14, 4), (15, 4), (12, 5), (13, 5),
        # Cluster D (mid-right sunlit top)
        (17, 4), (18, 4), (19, 4), (17, 5), (18, 5),
    ]
    c.pts(bright_clumps, fl[5])
    c.pts([(9, 3), (10, 3), (9, 4), (7, 6), (14, 3)], md[5])  # crisp cushion peaks

    pocket_shadows = [
        (12, 4), (11, 5), (10, 6), (9, 7),
        (16, 4), (16, 5), (15, 6),
        (20, 5), (21, 5), (19, 6), (20, 6), (22, 6),
        (17, 7), (18, 7), (21, 7), (22, 7), (23, 7),
        (18, 8), (19, 8), (23, 8), (24, 8),
    ]
    c.pts(pocket_shadows, fl[2])
    c.pts([(21, 8), (22, 8), (24, 9), (23, 10)], ms[1])

    # Hanging moss tendrils & natural cranium rock fissures
    c.pts([(8, 11), (8, 12), (18, 11), (18, 12)], fl[3])
    c.pts([(8, 13), (18, 13)], ms[1])
    c.pts([(15, 8), (16, 9), (16, 10), (15, 11)], sn[2])
    c.pts([(14, 8), (14, 9)], sn[6])

    # --- 3. Two Craggy Natural Cavern Eye Sockets (y=14..19, subtle asymmetry) ---
    # Left socket (x=8..13, y=14..19)
    for y in range(14, 20):
        for x in range(8, 14):
            if (x == 8 and y in (14, 19)) or (x == 13 and y in (14, 18, 19)):
                continue
            c.set(x, y, kr[0] if y == 14 else (kr[1] if y == 19 else ink[0]))
    c.pts([(9, 20), (10, 20), (11, 20), (12, 19)], sn[5])  # thick sunlit lower orbital rim

    # Right socket (x=18..23, y=14..19 — slightly notched craggy brow at (22,14))
    for y in range(14, 20):
        for x in range(18, 24):
            if (x == 18 and y in (14, 19)) or (x == 23 and y in (14, 15, 19)) or (x == 22 and y == 14):
                continue
            c.set(x, y, kr[0] if y == 14 else (kr[1] if y == 19 else ink[0]))
    c.pts([(19, 20), (20, 20), (21, 20), (22, 20)], sn[4])

    # Sculpted cheekbones, glabella crack & nasal ridge
    c.pts([(6, 16), (7, 16), (6, 17), (7, 17), (7, 18)], sn[5])
    c.pts([(15, 14), (15, 15), (15, 16), (14, 16)], sn[5])
    c.pts([(16, 13), (16, 14), (17, 15)], sn[2])  # diagonal brow fracture
    c.pts([(24, 16), (25, 16), (24, 17)], sn[3])

    # --- 4. Eroded Dark Nasal Fissure (x=14..17, y=18..21) ---
    c.pts([(15, 18), (16, 18)], kr[1])
    c.pts([(15, 19), (16, 19), (14, 20), (15, 20), (16, 20), (17, 20)], ink[0])
    c.pts([(14, 21), (17, 21)], kr[1])
    c.pts([(15, 21), (16, 21)], sn[2])

    # --- 5. Weathered Stone "Teeth" Pillars & Flanking Base Boulders (y=22..28) ---
    c.pts([(8, 21), (9, 22), (9, 23), (8, 24)], sn[1])
    c.pts([(23, 21), (22, 22), (22, 23), (23, 24)], kr[1])

    # Flanking coastal boulders with 3/4 tops & moss touches
    c.pts([(5, 23), (6, 23), (7, 23), (4, 24), (5, 24), (6, 24)], sn[4])
    c.pts([(5, 22), (6, 22), (4, 23)], ms[3])
    c.pts([(24, 23), (25, 23), (26, 23), (25, 24)], sn[3])
    c.pts([(24, 22), (25, 22)], ms[2])

    # Carved rock maxilla & 4 craggy stone pillar teeth (x=10..21, y=23..27)
    c.hline(10, 15, 22, sn[4])
    c.hline(16, 21, 22, sn[3])
    c.fill(10, 27, 21, 28, ink[0])
    c.pts([(9, 27), (22, 27)], kr[0])

    teeth_cols = [
        (10, 11, sn[4], sn[3], 26),
        (13, 14, sn[5], sn[3], 27),
        (17, 18, sn[4], sn[2], 27),
        (20, 21, sn[3], sn[1], 26),
    ]
    for tx0, tx1, hi, sh, y_end in teeth_cols:
        for y in range(23, y_end + 1):
            c.set(tx0, y, hi if y < y_end else sh)
            c.set(tx1, y, sh)

    for fx in (12, 15, 16, 19):
        for y in range(23, 27):
            c.set(fx, y, ink[0] if y >= 24 else kr[1])

    c.pts([(7, 28), (8, 28), (9, 28), (10, 28)], sn[2])
    c.pts([(21, 28), (22, 28), (23, 28), (24, 28)], kr[2])

    c.save("pi-skull-rock")


def main() -> None:
    draw_pi_rowboat()
    draw_pi_rug_tavern()
    draw_pi_sacks()
    draw_pi_sea_chest()
    draw_pi_sea_stack()
    draw_pi_shelf_hut()
    draw_pi_shells()
    draw_pi_ship_window()
    draw_pi_signpost()
    draw_pi_skull_rock()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
