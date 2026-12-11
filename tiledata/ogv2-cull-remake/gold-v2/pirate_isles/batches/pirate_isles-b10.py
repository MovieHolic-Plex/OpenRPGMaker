#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b10 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every sprite is individually hand-authored with bespoke 3/4 top-down orthographic
geometry, distinct silhouettes, directional upper-left lighting, and grounded shadows.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b10_out"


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

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-stalagmite (16x16)
#    Cave stalagmite seen from above at 3/4: broad flat rock ledge (visible top
#    terrace) + organically tapered fluted dripstone column with a water-pooled
#    flat calcite summit.
# ---------------------------------------------------------------------------
def draw_pi_stalagmite() -> None:
    c = Canvas(16, 16)
    st = P["stone"]
    fl = P["flagstone"]
    kr = P["kuro"]
    tl = P["teal"]
    gl = P["glass"]
    cr = P["cream"]
    ms = P["moss"]

    # Grounded lower-right contact shadow on cave floor
    c.hline(3, 14, 14, kr[0])
    c.hline(5, 13, 15, kr[0])
    c.set(14, 13, kr[0])

    # Broad flat rock ledge at base (visible 3/4 top shelf y=9..11, front rock face y=12..13)
    ledge_rows = {
        9: (3, 12),
        10: (1, 13),
        11: (1, 14),
        12: (1, 14),
        13: (2, 13),
    }
    for y, (x0, x1) in ledge_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = st[2] if y <= 11 else st[1]
            elif x == x1 or y == 13:
                col = st[0]
            elif y <= 10:
                col = st[4] if x < 8 else st[3]
            elif y == 11:
                col = st[5] if x < 6 else (st[3] if x < 11 else st[2])
            else:
                col = st[2] if x < 7 else st[1]
            c.set(x, y, col)

    # Crisp rock shelf highlights & crevices
    c.hline(2, 4, 10, st[5])
    c.set(2, 11, cr[3])
    c.set(3, 11, st[5])
    c.set(5, 12, st[3])
    c.set(7, 12, st[1])
    c.set(10, 12, st[0])
    c.set(2, 10, ms[3])  # damp cave moss spot on rock shelf

    # Secondary smaller stalagmite spur on right side of ledge (x=10..13, y=7..11)
    c.fill(10, 8, 12, 11, st[2])
    c.vline(12, 8, 11, st[1])
    c.vline(13, 9, 11, st[0])
    c.hline(10, 12, 7, st[4])  # flat mini 3/4 cap
    c.set(11, 7, st[5])
    c.set(10, 8, st[3])

    # Organically tapered fluted stalagmite column rising from ledge (wider base -> narrower summit)
    col_spans = {
        3: (5, 9),
        4: (4, 10),
        5: (4, 10),
        6: (4, 10),
        7: (3, 10),
        8: (3, 11),
        9: (3, 11),
        10: (3, 10),
        11: (4, 9),
    }
    for y, (x0, x1) in col_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = st[2] if y < 8 else st[1]
            elif x == x1:
                col = st[0]
            elif x <= 5:
                col = st[5]
            elif x == 6:
                col = cr[4] if y in (5, 6, 7) else st[4]
            elif x == 7:
                col = fl[2] if y in (6, 8, 9) else st[3]  # vertical dripstone flute groove
            elif x == 8:
                col = st[3] if y < 8 else st[2]
            else:
                col = st[1]
            c.set(x, y, col)

    # Terraced dripstone folds & base junction shadow onto rock shelf
    c.set(4, 7, st[5])
    c.set(4, 8, cr[4])
    c.set(5, 9, st[5])
    c.set(5, 10, st[4])
    c.hline(5, 8, 11, st[1])
    c.set(4, 11, st[2])

    # Truncated flat 3/4 elliptical calcite top with pooled mineral water (y=1..5, x=4..10)
    c.hline(5, 9, 1, st[2])
    c.set(4, 2, st[3])
    c.set(10, 2, st[1])
    c.set(4, 3, cr[4])
    c.set(10, 3, st[2])
    c.set(4, 4, st[5])
    c.set(10, 4, st[1])
    c.hline(5, 9, 5, st[4])
    c.set(5, 5, cr[5])
    c.set(6, 5, cr[4])
    c.set(9, 5, st[2])

    # Inner calcite basin rim & natural oval water puddle (y=2..4)
    c.hline(5, 9, 2, st[5])
    c.set(5, 2, cr[4])
    c.set(9, 2, st[3])
    c.set(6, 2, tl[2])
    c.set(7, 2, tl[2])
    c.set(8, 2, st[3])

    c.set(5, 3, tl[3])
    c.set(6, 3, gl[6])  # crisp water specular glint
    c.set(7, 3, tl[4])
    c.set(8, 3, tl[3])
    c.set(9, 3, st[3])

    c.set(5, 4, st[5])
    c.set(6, 4, tl[4])
    c.set(7, 4, tl[5])
    c.set(8, 4, tl[3])
    c.set(9, 4, st[3])

    c.save("pi-stalagmite")


# ---------------------------------------------------------------------------
# 2. pi-stool-int (16x16)
#    Round wooden bar stool seen from above at 3/4: hefty cylindrical plank
#    seat top (zero waist pinch) and three splayed wooden legs with iron hoop.
# ---------------------------------------------------------------------------
def draw_pi_stool_int() -> None:
    c = Canvas(16, 16)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]

    # Grounded contact shadow connecting the 3 feet
    c.hline(4, 12, 13, kr[0])
    c.hline(3, 13, 14, kr[0])
    c.hline(5, 12, 15, kr[0])

    # Rear-center third leg (depth-offset higher & darker: x=7..8, y=8..12)
    c.vline(7, 8, 12, wd[2])
    c.vline(8, 8, 12, dw[1])

    # Forged iron stretcher hoop connecting legs (y=11)
    c.hline(4, 11, 11, st[2])
    c.set(5, 11, st[4])
    c.set(6, 11, st[3])
    c.set(10, 11, st[1])

    # Front-left splayed wooden leg (x=3..5, y=8..14)
    c.set(4, 8, wd[2])
    c.set(4, 9, ch[5])
    c.set(5, 9, wd[2])
    c.set(4, 10, ch[5])
    c.set(5, 10, ch[3])
    c.set(3, 11, wd[2])
    c.set(4, 11, ch[5])
    c.set(3, 12, ch[5])
    c.set(4, 12, ch[3])
    c.set(3, 13, ch[4])
    c.set(4, 13, wd[1])
    c.set(3, 14, dw[1])

    # Front-right splayed wooden leg (x=10..12, y=8..14)
    c.set(11, 8, dw[1])
    c.set(10, 9, ch[3])
    c.set(11, 9, dw[2])
    c.set(10, 10, ch[4])
    c.set(11, 10, wd[1])
    c.set(11, 11, ch[3])
    c.set(12, 11, dw[1])
    c.set(11, 12, ch[4])
    c.set(12, 12, wd[1])
    c.set(11, 13, ch[3])
    c.set(12, 13, dw[1])
    c.set(12, 14, dw[0])

    # Thick cylindrical seat rim dropping straight down from widest top span (y=5..8, ZERO pinch!)
    rim_spans = {
        5: (3, 12),
        6: (3, 12),
        7: (4, 11),
        8: (5, 10),
    }
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, wd[2])
            elif x == x1 or y == 8:
                c.set(x, y, dw[1])
            else:
                c.set(x, y, ch[4] if x <= 7 else ch[3])
    c.hline(6, 8, 8, wd[2])

    # Big round 3/4 elliptical wooden seat top (x=3..12, y=2..6 -> 10x5 ellipse)
    seat_rows = {
        2: (5, 10),
        3: (4, 11),
        4: (3, 12),
        5: (4, 11),
        6: (5, 10),
    }
    for y, (x0, x1) in seat_rows.items():
        for x in range(x0, x1 + 1):
            if y == 2:
                col = wd[2] if x < 9 else dw[2]
            elif x == x0 and y <= 4:
                col = wd[3]
            elif x == x1 and y <= 4:
                col = dw[2]
            elif y == 4:
                col = ch[4] if x < 10 else wd[3]  # plank join seam across seat
            elif y == 3:
                col = ch[7] if x <= 7 else ch[6]
            elif y == 5:
                col = ch[7] if x <= 8 else ch[5]
            else:
                col = ch[6] if x <= 8 else ch[5]
            c.set(x, y, col)

    # Dowel pins on top plank
    c.set(5, 5, fw[4])
    c.set(9, 5, fw[3])

    c.save("pi-stool-int")


# ---------------------------------------------------------------------------
# 3. pi-table-stools (32x32)
#    Round weathered harbor wooden table in center with two round 3-legged stools
#    flanking left and right (tavern front / village square).
# ---------------------------------------------------------------------------
def draw_pi_table_stools() -> None:
    c = Canvas(32, 32)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    cr = P["cream"]
    rt = P["rooftile"]

    # Grounded shadows under center table & flanking stools
    c.ellipse_fill(16.0, 25.5, 6.5, 2.2, kr[0])
    c.ellipse_fill(5.5, 26.5, 4.2, 1.8, kr[0])
    c.ellipse_fill(26.5, 27.0, 4.2, 1.8, kr[0])

    def draw_side_stool(cx: int, top_y: int) -> None:
        # Rear center leg
        c.vline(cx, top_y + 5, top_y + 9, dw[2])
        # Iron stretcher bar
        c.hline(cx - 2, cx + 2, top_y + 8, st[2])
        c.set(cx - 1, top_y + 8, st[4])
        # Front-left & front-right splayed legs
        for dy in range(5, 11):
            lx = cx - 2 - (1 if dy >= 8 else 0)
            rx = cx + 2 + (1 if dy >= 8 else 0)
            c.set(lx, top_y + dy, ch[4] if dy < 10 else dw[1])
            c.set(lx + 1, top_y + dy, wd[2])
            c.set(rx - 1, top_y + dy, ch[3])
            c.set(rx, top_y + dy, dw[1])
        # Cylindrical seat thickness dropping smoothly from widest span (cx-4..cx+4)
        rim = {
            3: (cx - 4, cx + 4),
            4: (cx - 3, cx + 3),
            5: (cx - 2, cx + 2),
        }
        for dy, (x0, x1) in rim.items():
            y = top_y + dy
            for x in range(x0, x1 + 1):
                if x == x0:
                    c.set(x, y, wd[2])
                elif x == x1 or dy == 5:
                    c.set(x, y, dw[1])
                else:
                    c.set(x, y, ch[4] if x <= cx else ch[3])
        # Elliptical 3/4 seat top (9px wide x 5px tall: dy=0..4)
        spans = {
            0: (cx - 2, cx + 2),
            1: (cx - 3, cx + 3),
            2: (cx - 4, cx + 4),
            3: (cx - 3, cx + 3),
            4: (cx - 2, cx + 2),
        }
        for dy, (x0, x1) in spans.items():
            y = top_y + dy
            for x in range(x0, x1 + 1):
                if dy == 0:
                    col = wd[2]
                elif x == x0 and dy <= 2:
                    col = wd[3]
                elif x == x1 and dy <= 2:
                    col = dw[2]
                elif dy == 2:
                    col = ch[4]  # plank seam
                elif x <= cx:
                    col = ch[7] if dy in (1, 3) else ch[6]
                else:
                    col = ch[5]
                c.set(x, y, col)

    # Central table pedestal & crossed trestle feet
    c.fill(12, 22, 13, 24, wd[2])
    c.fill(18, 22, 19, 24, dw[2])
    c.fill(14, 17, 17, 25, ch[3])
    c.vline(14, 17, 25, wd[2])
    c.vline(15, 18, 24, ch[5])
    c.vline(17, 17, 25, dw[1])
    c.hline(14, 17, 21, st[2])
    c.set(15, 21, st[4])
    c.fill(11, 24, 14, 25, ch[4])
    c.hline(11, 13, 26, dw[1])
    c.set(12, 24, ch[6])
    c.fill(17, 24, 20, 25, ch[3])
    c.hline(18, 20, 26, dw[1])

    # Flanking stools
    draw_side_stool(5, 15)
    draw_side_stool(26, 16)

    # Central round harbor table top (x=7..24, y=5..15 -> 18x11 ellipse)
    top_spans = {
        5: (12, 19),
        6: (10, 21),
        7: (8, 23),
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (7, 24),
        12: (8, 23),
        13: (9, 22),
        14: (10, 21),
        15: (12, 19),
    }
    # Seamless cylindrical barrel-hooped skirt shifted +1..+3 px below top_spans!
    for shift in (3, 2, 1):
        for ty, (x0, x1) in top_spans.items():
            if ty < 10:
                continue
            y = ty + shift
            for x in range(x0, x1 + 1):
                if x == x0:
                    c.set(x, y, wd[2])
                elif x == x1 or shift == 3:
                    c.set(x, y, dw[1])
                elif shift == 2:
                    c.set(x, y, st[3] if x < 16 else st[2])  # iron hoop band
                else:
                    c.set(x, y, ch[4] if x < 16 else ch[3])
    # Rivets along curved iron hoop
    c.set(10, 16, st[5])
    c.set(14, 17, st[5])
    c.set(18, 17, st[4])
    c.set(21, 16, st[4])

    # Paint elliptical plank tabletop surface (y=5..15)
    plank_seams = {8, 11}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            prev_s = top_spans.get(y - 1, (99, -1))
            next_s = top_spans.get(y + 1, (99, -1))
            is_border = (
                y in (5, 15)
                or x in (x0, x1)
                or x < prev_s[0]
                or x > prev_s[1]
                or x < next_s[0]
                or x > next_s[1]
            )
            if is_border:
                if y == 15 or (y >= 13 and x < 17):
                    c.set(x, y, ch[5])
                elif y <= 10 and x <= 16:
                    c.set(x, y, wd[3])
                else:
                    c.set(x, y, dw[2])
            elif y in plank_seams:
                c.set(x, y, fw[2] if x > 17 else ch[4])
            else:
                dist_ul = (x - 11) * 0.5 + (y - 7) * 0.7
                if dist_ul < 2.5:
                    col = ch[7]
                elif dist_ul < 5.5:
                    col = ch[6]
                elif dist_ul < 8.5:
                    col = fw[4]
                else:
                    col = ch[5]
                c.set(x, y, col)

    c.hline(12, 17, 14, ch[7])
    c.set(18, 14, ch[6])

    # Small harbor prop on outdoor table: sea-green glass rum bottle & clay cup
    c.hline(16, 19, 11, ch[4])
    c.set(16, 5, rt[5])
    c.set(16, 6, tl[3])
    c.fill(15, 7, 17, 10, tl[2])
    c.vline(15, 7, 10, tl[4])
    c.set(15, 8, tl[5])
    c.vline(17, 7, 10, tl[0])
    c.set(16, 9, cr[5])
    c.set(19, 9, cr[5])
    c.set(20, 9, cr[3])
    c.set(19, 10, rt[4])
    c.set(20, 10, rt[2])
    c.hline(19, 20, 11, ch[3])

    c.save("pi-table-stools")


# ---------------------------------------------------------------------------
# 4. pi-tavern-chair (16x16)
#    Simple wooden tavern chair with open spindle back toward the north (facing
#    south): sculpted non-boxy silhouette with backrest posts (x=3..12) rising
#    from a generous 5px deep horizontal wooden saddle seat (x=2..13).
# ---------------------------------------------------------------------------
def draw_pi_tavern_chair() -> None:
    c = Canvas(16, 16)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kr = P["kuro"]

    # Grounded floor contact shadow
    c.hline(3, 14, 14, kr[0])
    c.hline(4, 13, 15, kr[0])

    # Rear legs glimpsed higher & darker under seat (3/4 depth offset)
    c.set(4, 12, dw[1])
    c.set(4, 13, dw[0])
    c.set(11, 12, dw[1])
    c.set(11, 13, dw[0])

    # Stretcher rung between front legs
    c.hline(4, 11, 13, wd[2])
    c.hline(5, 8, 13, ch[4])

    # Sturdy front legs (left x=2..3, right x=12..13, y=11..14)
    c.fill(2, 11, 3, 14, ch[4])
    c.vline(2, 11, 14, wd[2])
    c.vline(3, 12, 13, ch[5])
    c.set(2, 14, dw[1])
    c.set(3, 14, wd[2])

    c.fill(12, 11, 13, 14, ch[3])
    c.vline(13, 11, 14, dw[1])
    c.set(12, 14, wd[1])

    # Recessed dark apron shadow under front seat overhang (y=12)
    c.hline(4, 11, 12, dw[1])

    # Wide 5px-deep 3/4 wooden seat top (x=2..13, y=7..11, strict vertical sides!)
    c.fill(2, 7, 13, 10, ch[6])
    c.vline(2, 7, 10, wd[3])
    c.vline(13, 7, 10, dw[2])
    # Cast shadow from spindle backrest along north edge of seat (y=7)
    c.hline(3, 12, 7, ch[4])
    # Contoured saddle seat shading & bright 1px front edge highlight (y=10)
    c.hline(3, 9, 8, ch[6])
    c.hline(10, 12, 8, ch[5])
    c.hline(3, 11, 9, fw[4])
    c.hline(4, 7, 9, ch[7])
    c.hline(3, 10, 10, ch[7])
    c.hline(11, 12, 10, ch[5])
    # Front seat slab thickness (y=11)
    c.hline(2, 13, 11, ch[3])
    c.set(2, 11, wd[2])
    c.hline(3, 8, 11, ch[4])
    c.set(13, 11, dw[1])

    # North spindle backrest (x=3..12, y=1..7)
    # Left & right backrest posts
    c.fill(3, 2, 4, 7, ch[5])
    c.vline(3, 2, 7, wd[2])
    c.set(4, 2, ch[7])

    c.fill(11, 2, 12, 7, ch[4])
    c.vline(12, 2, 7, dw[2])

    # Arched crest rail at north top (y=1..3: 3/4 top edge + front rail)
    c.hline(4, 11, 1, wd[3])
    c.hline(5, 9, 1, ch[7])
    c.set(10, 1, ch[5])
    c.hline(4, 11, 2, ch[6])
    c.set(10, 2, ch[4])
    c.set(11, 2, ch[3])
    c.hline(5, 10, 3, wd[2])

    # Three open turned spindles (x=5, x=7..8, x=10) with crisp air gaps at x=6 and x=9!
    for y in range(4, 7):
        c.set(5, y, ch[5])
        c.set(7, y, ch[6])
        c.set(8, y, wd[2])
        c.set(10, y, ch[4])

    c.save("pi-tavern-chair")


# ---------------------------------------------------------------------------
# 5. pi-tavern-table-round (32x32)
#    Round wooden tavern table with two frothy ale mugs, a lit tallow candle,
#    and a pewter food plate on top (seamless 3D barrel-hooped rim, zero ears).
# ---------------------------------------------------------------------------
def draw_pi_tavern_table_round() -> None:
    c = Canvas(32, 32)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    og = P["orange"]
    rt = P["rooftile"]
    rd = P["red"]
    fl = P["foliage"]
    yl = P["yellow"]

    # Grounded contact shadow under four splayed pedestal feet
    c.ellipse_fill(16.2, 27.5, 9.0, 2.6, kr[0])

    # Rear splayed legs
    c.fill(9, 23, 11, 25, wd[2])
    c.fill(20, 23, 22, 25, dw[1])

    # Heavy turned central oak pedestal (x=13..18, y=19..27)
    c.fill(13, 19, 18, 27, ch[3])
    c.vline(13, 19, 27, wd[2])
    c.vline(14, 20, 26, ch[5])
    c.vline(17, 19, 27, wd[1])
    c.vline(18, 19, 27, dw[1])
    c.hline(13, 18, 23, st[2])
    c.hline(14, 16, 23, st[4])

    # Front splayed claw/trestle feet (left x=8..13, right x=18..23, y=25..28)
    c.fill(8, 25, 13, 27, ch[4])
    c.hline(9, 12, 25, ch[6])
    c.hline(8, 12, 28, dw[1])
    c.set(8, 26, wd[2])

    c.fill(18, 25, 23, 27, ch[3])
    c.hline(19, 21, 25, ch[4])
    c.hline(19, 23, 28, dw[0])
    c.set(23, 26, dw[1])

    # Wide 3/4 round planked oak tabletop (x=3..28, y=4..17 -> 26x14 ellipse)
    top_spans = {
        4: (11, 20),
        5: (8, 23),
        6: (6, 25),
        7: (5, 26),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (5, 26),
        14: (6, 25),
        15: (8, 23),
        16: (11, 20),
    }
    # Seamless 3px thick cylindrical wood & riveted-iron rim dropping from lower curve!
    for shift in (3, 2, 1):
        for ty, (x0, x1) in top_spans.items():
            if ty < 10:
                continue
            y = ty + shift
            for x in range(x0, x1 + 1):
                if x == x0:
                    c.set(x, y, wd[2])
                elif x == x1 or shift == 3:
                    c.set(x, y, dw[1])
                elif shift == 2:
                    c.set(x, y, st[3] if x < 16 else st[2])
                else:
                    c.set(x, y, ch[4] if x < 16 else ch[3])
    # Rivets along the curved iron hoop
    for rx, ry in ((5, 15), (8, 17), (13, 18), (18, 18), (23, 17), (26, 15)):
        c.set(rx, ry, st[5] if rx < 18 else st[4])

    # Paint elliptical oak plank tabletop (y=4..16)
    seams = {7, 11, 14}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            prev_span = top_spans.get(y - 1, (99, -1))
            next_span = top_spans.get(y + 1, (99, -1))
            is_outer = (
                y in (4, 16)
                or x == x0
                or x == x1
                or x < prev_span[0]
                or x > prev_span[1]
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_outer:
                if y == 16 or (y >= 14 and x < 18):
                    c.set(x, y, ch[5])
                elif y <= 10 and x <= 16:
                    c.set(x, y, wd[3])
                else:
                    c.set(x, y, dw[2])
            elif y in seams:
                c.set(x, y, ch[3] if x > 18 else ch[4])
            else:
                dc = math.hypot(x - 14.5, (y - 8.5) * 1.3)
                if dc < 4.2:
                    col = ch[6]
                elif x + y < 24:
                    col = ch[6]
                elif x + y < 32:
                    col = fw[4]
                else:
                    col = ch[5]
                c.set(x, y, col)

    # Crisp sunlit front tabletop lip highlight
    c.hline(11, 18, 15, ch[7])
    c.hline(9, 10, 14, ch[7])

    # --- Prop 1: Lit tallow candle on dark-rimmed brass saucer (x=12..17, y=1..10) ---
    c.hline(12, 17, 10, dw[2])  # crisp saucer shadow separating candle from table
    c.hline(12, 17, 9, yl[2])
    c.hline(13, 15, 9, yl[4])
    c.hline(13, 16, 8, yl[1])
    # Shaded cream wax stub (y=5..8)
    c.vline(14, 5, 8, cr[6])
    c.vline(15, 5, 8, cr[3])
    c.set(13, 8, cr[4])  # wax drip
    # Glowing flame (y=1..4)
    c.set(14, 1, og[3])
    c.set(14, 2, og[5])
    c.set(15, 2, rd[3])
    c.set(14, 3, rt[6])
    c.set(15, 3, og[4])
    c.set(14, 4, wh[6])
    c.set(15, 4, rt[6])

    # --- Prop 2: Ale Mug #1 (left-front, x=5..10, y=8..14) ---
    c.hline(7, 10, 14, dw[2])
    c.set(5, 10, st[3])
    c.set(5, 11, st[4])
    c.set(5, 12, st[2])
    c.set(6, 10, st[4])
    c.set(6, 12, st[2])
    c.fill(7, 9, 10, 13, ch[4])
    c.vline(7, 9, 13, ch[5])
    c.vline(10, 9, 13, wd[2])
    c.hline(7, 10, 11, st[3])
    c.set(8, 11, st[5])
    c.hline(7, 10, 13, st[2])
    c.hline(7, 10, 8, wh[6])
    c.set(10, 8, cr[5])
    c.hline(7, 9, 9, cr[6])
    c.set(7, 10, cr[5])

    # --- Prop 3: Ale Mug #2 (upper-right, x=20..25, y=6..12) ---
    c.hline(20, 24, 12, dw[2])
    c.set(24, 8, st[4])
    c.set(25, 8, st[3])
    c.set(25, 9, st[2])
    c.set(25, 10, st[1])
    c.set(24, 10, st[2])
    c.fill(20, 7, 23, 11, ch[4])
    c.vline(20, 7, 11, ch[6])
    c.vline(23, 7, 11, dw[2])
    c.hline(20, 23, 9, st[3])
    c.set(21, 9, st[5])
    c.hline(20, 23, 11, st[2])
    c.hline(20, 23, 6, wh[6])
    c.set(23, 6, cr[5])
    c.hline(20, 22, 7, cr[6])

    # --- Prop 4: Pewter food plate with golden roast drumstick (x=14..21, y=11..15) ---
    c.hline(15, 20, 15, dw[2])
    c.hline(15, 20, 11, cw[4])
    c.hline(14, 21, 12, cw[5])
    c.hline(14, 21, 13, cw[3])
    c.hline(15, 20, 14, st[3])
    c.fill(15, 12, 17, 13, og[4])
    c.set(16, 12, og[5])
    c.set(15, 13, rd[2])
    c.set(18, 12, cr[6])
    c.set(19, 12, fl[5])
    c.set(19, 13, fl[4])

    c.save("pi-tavern-table-round")


# ---------------------------------------------------------------------------
# 6. pi-tavern-table (48x32)
#    Long rectangular wooden tavern table seen from above at 3/4: deep horizontal
#    plank top (zero trapezoid, strict vertical sides), heavy trestle legs &
#    stretcher beam, topped with rum bottle, lit candle, roast platter & ale mugs.
# ---------------------------------------------------------------------------
def draw_pi_tavern_table() -> None:
    c = Canvas(48, 32)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    og = P["orange"]
    rt = P["rooftile"]
    rd = P["red"]
    fl = P["foliage"]
    tl = P["teal"]
    yl = P["yellow"]

    # Grounded contact shadows beneath trestle legs & stretcher
    c.hline(4, 44, 29, kr[0])
    c.hline(5, 12, 30, kr[0])
    c.hline(37, 44, 30, kr[0])

    # Rear trestle legs (depth-offset higher & darker: x=9..12 and x=35..38, y=20..26)
    c.fill(9, 20, 12, 26, wd[2])
    c.vline(12, 20, 26, dw[1])
    c.fill(35, 20, 38, 26, wd[1])
    c.vline(38, 20, 26, dw[0])

    # Low horizontal footrest stretcher beam connecting left & right trestles (y=25..27)
    c.hline(8, 39, 25, ch[5])
    c.hline(8, 39, 26, ch[3])
    c.hline(8, 39, 27, dw[1])

    # Diagonal wooden knee braces under table apron
    for i in range(4):
        c.set(10 + i, 24 - i, wd[3])
        c.set(11 + i, 24 - i, dw[2])
        c.set(37 - i, 24 - i, wd[2])
        c.set(36 - i, 24 - i, dw[1])

    # Heavy front trestle legs (left x=5..8, right x=39..42, y=20..29)
    for lx in (5, 39):
        c.fill(lx, 20, lx + 3, 29, ch[4])
        c.vline(lx, 20, 29, wd[2])
        c.vline(lx + 1, 21, 28, ch[5] if lx == 5 else ch[4])
        c.vline(lx + 3, 20, 29, dw[1])
        c.hline(lx, lx + 3, 29, dw[1])
        c.fill(lx + 1, 25, lx + 2, 26, st[2])
        c.set(lx + 1, 25, st[4])

    # Under-table recessed apron & 1-2px eave shadow (y=19..21, x=4..43)
    c.hline(4, 43, 19, dw[1])
    c.hline(4, 43, 20, ch[3])
    c.hline(4, 43, 21, dw[2])
    c.vline(4, 19, 21, dw[1])
    c.vline(43, 19, 21, dw[0])

    # Rectangular 3/4 tabletop (x=2..45, y=5..18 -> 44px wide x 14px deep top + front edge!)
    c.fill(2, 5, 45, 18, ch[5])
    c.hline(2, 45, 5, wd[2])
    c.vline(2, 5, 18, wd[2])
    c.vline(45, 5, 18, dw[1])

    for y in range(6, 17):
        for x in range(3, 45):
            if y in (8, 11, 14):
                c.set(x, y, ch[3] if x > 30 else ch[4])
            else:
                dc = math.hypot(x - 24.0, (y - 9.5) * 1.4)
                if dc < 5.5:
                    col = ch[6]
                elif x < 18 and y < 13:
                    col = ch[6]
                elif x < 34:
                    col = fw[4] if (y % 2 == 0) else ch[6]
                else:
                    col = ch[5]
                c.set(x, y, col)

    # Vertical plank butt-joints & weathered knots
    c.vline(19, 6, 7, ch[4])
    c.vline(33, 9, 10, ch[4])
    c.vline(14, 12, 13, ch[4])
    c.vline(29, 15, 16, ch[4])
    c.set(11, 7, fw[3])
    c.set(38, 13, fw[3])

    # Bright 1px front tabletop edge highlight (y=17) & thick front slab face (y=18)
    c.hline(3, 38, 17, ch[7])
    c.hline(39, 44, 17, ch[6])
    c.hline(3, 44, 18, ch[3])
    c.hline(5, 28, 18, ch[4])

    # Forged iron corner straps & rivets at left and right ends of tabletop
    for sx in (3, 4, 43, 44):
        c.set(sx, 6, st[4] if sx < 10 else st[3])
        c.set(sx, 16, st[4] if sx < 10 else st[3])
        c.set(sx, 17, st[3] if sx < 10 else st[2])
        c.set(sx, 18, st[2] if sx < 10 else st[1])
    c.set(4, 7, st[5])
    c.set(4, 15, st[5])
    c.set(43, 7, st[4])
    c.set(43, 15, st[4])

    # --- Tabletop Props ---
    # 1. Sea-green glass rum bottle (left, x=7..10, y=2..11)
    c.hline(8, 11, 11, dw[2])
    c.hline(8, 9, 2, rt[5])
    c.hline(8, 9, 3, tl[3])
    c.hline(8, 9, 4, tl[2])
    c.fill(7, 5, 10, 10, tl[1])
    c.vline(7, 5, 10, tl[3])
    c.vline(8, 5, 10, tl[4])
    c.set(8, 6, tl[5])
    c.vline(10, 5, 10, fl[0])
    c.fill(8, 7, 9, 9, cr[5])
    c.set(8, 8, rd[3])
    c.set(9, 8, cr[4])

    # Small tin rum cup next to bottle (x=11..12, y=10..11)
    c.fill(11, 10, 12, 11, st[4])
    c.set(11, 10, st[6])
    c.set(12, 11, st[2])

    # 2. Oval pewter platter with glazed roast meat & garnish (x=14..21, y=10..15)
    c.hline(15, 21, 15, dw[2])
    c.hline(15, 20, 10, cw[4])
    c.hline(14, 21, 11, cw[5])
    c.hline(14, 21, 12, cw[3])
    c.hline(14, 21, 13, cw[3])
    c.hline(15, 20, 14, st[3])
    c.fill(15, 11, 19, 13, og[3])
    c.hline(16, 18, 11, og[5])
    c.hline(16, 18, 12, og[4])
    c.set(15, 13, rd[2])
    c.set(19, 12, cr[6])
    c.set(20, 12, fl[5])
    c.set(20, 13, rt[6])

    # 3. Lit brass candlestick in center-back (x=22..26, y=1..11) with shaded wax column
    c.hline(22, 26, 11, dw[2])
    c.hline(22, 26, 10, yl[2])
    c.hline(23, 25, 10, yl[4])
    c.hline(23, 25, 9, yl[1])
    c.vline(24, 5, 9, cr[6])
    c.vline(25, 5, 9, cr[3])
    c.set(23, 8, cr[4])
    c.set(24, 1, og[3])
    c.set(24, 2, og[5])
    c.set(25, 2, rd[3])
    c.set(24, 3, rt[6])
    c.set(25, 3, og[4])
    c.set(24, 4, wh[6])
    c.set(25, 4, rt[6])

    # Small scatter of gold doubloons near candlestick (x=26..28, y=13..14)
    c.set(26, 13, rt[6])
    c.set(27, 13, og[4])
    c.set(27, 14, rt[6])
    c.set(28, 14, yl[2])

    # 4. Two frothy pirate ale tankards on right half
    c.hline(30, 34, 12, dw[2])
    c.set(29, 8, st[4])
    c.set(29, 9, st[3])
    c.set(29, 10, st[2])
    c.fill(30, 7, 33, 11, ch[4])
    c.vline(30, 7, 11, ch[6])
    c.vline(33, 7, 11, wd[2])
    c.hline(30, 33, 9, st[3])
    c.set(31, 9, st[5])
    c.hline(30, 33, 6, wh[6])
    c.hline(30, 32, 7, cr[6])

    c.hline(36, 40, 15, dw[2])
    c.set(40, 11, st[4])
    c.set(41, 11, st[3])
    c.set(41, 12, st[2])
    c.set(40, 13, st[2])
    c.fill(36, 10, 39, 14, ch[4])
    c.vline(36, 10, 14, ch[5])
    c.vline(39, 10, 14, dw[2])
    c.hline(36, 39, 12, st[3])
    c.set(37, 12, st[5])
    c.hline(36, 39, 9, wh[6])
    c.hline(36, 38, 10, cr[6])
    c.set(37, 11, cr[5])

    c.save("pi-tavern-table")


# ---------------------------------------------------------------------------
# 7. pi-tide-pool (16x16)
#    Asymmetric natural cluster of beach coral-limestone boulders enclosing a
#    crystal-clear turquoise lagoon tide pool with a 5-point orange starfish.
# ---------------------------------------------------------------------------
def draw_pi_tide_pool() -> None:
    c = Canvas(16, 16)
    st = P["stone"]
    cr = P["cream"]
    kr = P["kuro"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    og = P["orange"]
    rd = P["red"]
    rt = P["rooftile"]
    ms = P["moss"]

    # Asymmetric organic cluster of coastal boulders (avoids uniform oval ring)
    rock_rows = {
        1: (4, 8),
        2: (3, 11),
        3: (2, 13),
        4: (1, 14),
        5: (1, 14),
        6: (1, 15),
        7: (2, 15),
        8: (1, 15),
        9: (1, 14),
        10: (1, 13),
        11: (2, 13),
        12: (3, 12),
        13: (5, 11),
    }
    # Lower-right wet rock contact shadow
    c.hline(6, 12, 14, kr[1])
    c.set(13, 12, kr[1])
    c.set(13, 13, kr[1])
    c.set(14, 10, kr[1])
    c.set(15, 9, kr[1])

    for y, (x0, x1) in rock_rows.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x in (x0, x1)
                or y in (1, 13)
                or x < rock_rows.get(y - 1, (99, -1))[0]
                or x > rock_rows.get(y - 1, (99, -1))[1]
                or x < rock_rows.get(y + 1, (99, -1))[0]
                or x > rock_rows.get(y + 1, (99, -1))[1]
            )
            if is_edge:
                col = st[2] if (x + y < 15) else st[1]
            elif x + y < 12:
                col = st[5]
            elif x + y < 18:
                col = st[4]
            else:
                col = st[3]
            c.set(x, y, col)

    # Distinct boulder joints, sun-bleached limestone highlights & seaweed tufts
    c.hline(4, 7, 2, cr[4])
    c.set(3, 3, cr[4])
    c.set(2, 4, st[5])
    c.set(9, 2, st[2])   # boulder cleft at north
    c.set(9, 3, st[2])
    c.set(12, 4, ms[2])  # coastal moss/seaweed
    c.set(13, 5, ms[3])
    c.set(2, 7, st[2])   # boulder cleft on west
    c.set(2, 9, st[5])
    c.set(2, 10, ms[3])
    c.hline(5, 9, 12, st[4])
    c.set(7, 13, st[2])

    # Inner tide-pool basin: 3/4 submerged north stone lip (y=4..5) + turquoise water (y=5..11)
    c.hline(4, 10, 4, st[1])
    c.set(3, 5, st[1])
    c.hline(4, 11, 5, tl[1])
    c.set(12, 5, st[1])

    water_rows = {
        6: (3, 12),
        7: (4, 12),
        8: (3, 12),
        9: (3, 11),
        10: (4, 11),
        11: (5, 10),
    }
    for y, (x0, x1) in water_rows.items():
        for x in range(x0, x1 + 1):
            if y == 6:
                col = tl[2] if x > 7 else tl[3]
            elif y <= 8:
                col = tl[3] if x < 10 else tl[2]
            elif y == 9:
                col = tl[4] if x < 9 else tl[3]
            else:
                col = tl[5] if x < 9 else tl[4]
            c.set(x, y, col)

    # Water surface specular sparkles
    c.set(5, 6, gl[6])
    c.set(4, 6, wh[6])
    c.set(11, 7, gl[5])

    # Crisp 5-armed coral-orange starfish resting in the clear shallow water
    c.set(8, 7, og[5])   # north arm
    c.set(6, 8, og[5])   # west arm
    c.set(10, 8, og[4])  # east arm
    c.set(7, 8, og[4])
    c.set(8, 8, rt[6])   # bright center
    c.set(9, 8, og[4])
    c.set(7, 9, og[4])
    c.set(8, 9, og[3])
    c.set(9, 9, rd[3])
    c.set(6, 10, og[4])  # south-west arm
    c.set(7, 10, rd[3])
    c.set(9, 10, rd[3])  # south-east arm
    c.set(10, 10, rd[2])

    c.save("pi-tide-pool")


# ---------------------------------------------------------------------------
# 8. pi-tiki-torch (16x32)
#    Bamboo tiki torch on a round stone base, flame burning in an open woven
#    bamboo bowl seen from 3/4 above.
# ---------------------------------------------------------------------------
def draw_pi_tiki_torch() -> None:
    c = Canvas(16, 32)
    sw = P["straw"]
    yl = P["yellow"]
    md = P["midori"]
    ch = P["cha"]
    wd = P["wood"]
    st = P["stone"]
    kr = P["kuro"]
    og = P["orange"]
    rt = P["rooftile"]
    rd = P["red"]
    cr = P["cream"]
    wh = P["white"]

    # Grounded lower-right contact shadow at base (y=28..30)
    c.hline(5, 13, 29, kr[0])
    c.hline(6, 12, 30, kr[0])
    c.set(13, 28, kr[0])

    # Round carved coral/volcanic stone base (3/4 top ellipse y=24..26, front wall y=27..29)
    c.fill(4, 26, 11, 28, st[2])
    c.vline(3, 26, 27, st[2])
    c.vline(12, 26, 27, st[0])
    c.hline(5, 10, 29, st[1])
    c.set(9, 29, st[0])
    c.set(10, 29, st[0])
    c.set(5, 27, st[3])
    c.set(6, 27, st[3])
    c.set(8, 28, st[1])
    c.hline(5, 10, 24, st[3])
    c.hline(4, 11, 25, st[5])
    c.set(4, 25, st[4])
    c.set(11, 25, st[3])
    c.hline(4, 11, 26, st[4])
    c.set(5, 26, cr[4])
    c.set(6, 26, st[5])

    # Segmented bamboo pole rising from stone socket (x=6..9, y=14..25)
    c.hline(6, 9, 25, st[1])
    for y in range(14, 26):
        c.set(6, y, sw[1])
        c.set(7, y, sw[4])
        c.set(8, y, md[4])
        c.set(9, y, sw[0])
    for ny in (18, 22):
        c.set(6, ny, sw[2])
        c.set(7, ny, sw[5])
        c.set(8, ny, sw[3])
        c.set(9, ny, sw[1])
        c.set(7, ny + 1, sw[2])

    # Hemp rope lashing collar below torch basket (y=14..15, x=6..9)
    c.hline(6, 9, 14, ch[6])
    c.set(9, 14, ch[3])
    c.hline(6, 9, 15, ch[4])
    c.set(7, 15, ch[5])

    # Splayed woven bamboo/cane open torch bowl (y=8..13, x=4..11)
    c.hline(5, 10, 13, sw[1])
    c.set(6, 13, sw[4])
    c.set(7, 13, yl[3])
    c.set(8, 13, sw[3])
    c.hline(5, 10, 12, ch[4])
    c.set(6, 12, ch[6])
    c.set(8, 12, ch[5])
    c.set(9, 12, wd[2])
    c.hline(4, 11, 11, sw[3])
    c.set(4, 11, sw[1])
    c.set(5, 11, sw[5])
    c.set(7, 11, sw[4])
    c.set(9, 11, sw[2])
    c.set(11, 11, sw[0])

    # Open 3/4 elliptical bowl mouth & glowing oil/wick interior (y=8..10, x=4..11)
    c.hline(5, 10, 8, sw[2])
    c.set(4, 9, sw[2])
    c.set(11, 9, sw[1])
    c.set(4, 10, sw[3])
    c.set(11, 10, sw[1])
    c.hline(5, 10, 9, rd[2])
    c.hline(6, 9, 9, og[3])
    c.hline(5, 10, 10, sw[5])
    c.set(5, 10, sw[4])
    c.set(7, 10, rt[6])
    c.set(9, 10, sw[3])
    c.set(10, 10, sw[2])

    # Lively tropical flame rising from the bowl (y=1..8, x=5..10)
    c.set(8, 1, og[3])
    c.set(7, 2, rd[3])
    c.set(7, 3, og[4])
    c.set(8, 3, rd[2])
    c.set(6, 4, rd[3])
    c.set(7, 4, og[5])
    c.set(8, 4, og[3])
    c.set(9, 4, rd[2])
    c.set(6, 5, og[4])
    c.set(7, 5, rt[6])
    c.set(8, 5, og[5])
    c.set(9, 5, og[3])
    c.set(5, 6, rd[2])
    c.set(6, 6, og[5])
    c.set(7, 6, wh[6])
    c.set(8, 6, rt[6])
    c.set(9, 6, og[4])
    c.set(10, 6, rd[2])
    c.set(5, 7, og[3])
    c.set(6, 7, rt[6])
    c.set(7, 7, wh[6])
    c.set(8, 7, cr[6])
    c.set(9, 7, og[4])
    c.set(10, 7, rd[2])
    c.set(6, 8, og[4])
    c.set(7, 8, rt[6])
    c.set(8, 8, og[5])
    c.set(9, 8, og[3])

    c.save("pi-tiki-torch")


# ---------------------------------------------------------------------------
# 9. pi-torch-stand (16x32)
#    Standing forged-iron brazier seen from above at 3/4: wide round fire bowl
#    with crisp elliptical iron lip cradling glowing red-orange coals & roaring
#    flame, central collared iron column, and three splayed tripod legs.
# ---------------------------------------------------------------------------
def draw_pi_torch_stand() -> None:
    c = Canvas(16, 32)
    st = P["steel"]
    kr = P["kuro"]
    og = P["orange"]
    rt = P["rooftile"]
    rd = P["red"]
    bk = P["brick"]
    cr = P["cream"]
    wh = P["white"]
    dw = P["darkwood"]

    # Grounded lower-right contact shadow beneath tripod feet
    c.hline(3, 13, 29, kr[0])
    c.hline(4, 14, 30, kr[0])

    # Rear-center tripod leg (depth-offset higher & darker: x=7..8, y=22..27)
    c.vline(7, 22, 27, st[2])
    c.vline(8, 22, 27, kr[1])

    # Iron stretcher ring joining the three legs at y=25
    c.hline(4, 11, 25, st[2])
    c.set(5, 25, st[4])
    c.set(6, 25, st[3])
    c.set(10, 25, kr[2])

    # Splayed curved wrought-iron front-left leg (x=2..6, y=21..29)
    fl_pts = [
        (5, 21, st[3]), (6, 21, st[2]),
        (5, 22, st[4]), (6, 22, st[2]),
        (4, 23, st[4]), (5, 23, st[2]),
        (4, 24, st[4]), (5, 24, st[2]),
        (3, 25, st[4]), (4, 25, st[2]),
        (3, 26, st[5]), (4, 26, st[2]),
        (2, 27, st[4]), (3, 27, st[2]),
        (2, 28, st[3]), (3, 28, kr[1]),
        (3, 29, kr[2]),
    ]
    for x, y, col in fl_pts:
        c.set(x, y, col)

    # Splayed curved wrought-iron front-right leg (x=9..13, y=21..29)
    fr_pts = [
        (9, 21, st[2]), (10, 21, kr[1]),
        (9, 22, st[2]), (10, 22, st[3]),
        (10, 23, st[2]), (11, 23, st[3]),
        (10, 24, st[2]), (11, 24, st[3]),
        (11, 25, st[2]), (12, 25, st[3]),
        (11, 26, kr[1]), (12, 26, st[3]),
        (12, 27, kr[1]), (13, 27, st[2]),
        (12, 28, kr[0]), (13, 28, st[2]),
        (12, 29, kr[1]),
    ]
    for x, y, col in fr_pts:
        c.set(x, y, col)

    # Central forged-iron shaft & ornamental ring collar (x=6..9, y=15..21)
    for y in range(15, 22):
        c.set(6, y, st[1])
        c.set(7, y, st[4])
        c.set(8, y, st[2])
        c.set(9, y, kr[1])
    c.hline(5, 10, 18, st[4])
    c.set(5, 18, st[2])
    c.set(6, 18, st[5])
    c.set(10, 18, kr[1])
    c.hline(5, 10, 19, st[2])
    c.set(10, 19, kr[0])

    # Wide round wrought-iron brazier fire bowl (x=2..13, y=8..15 -> 12px wide!)
    # Side forged iron drop-rings (x=1, x=14 at y=11..13)
    c.set(1, 11, st[3])
    c.set(1, 12, st[4])
    c.set(1, 13, st[1])
    c.set(14, 11, st[2])
    c.set(14, 12, st[3])
    c.set(14, 13, kr[1])

    # Bowl underside & vertical iron cage ribs (y=11..15)
    bowl_belly = {
        11: (2, 13),
        12: (2, 13),
        13: (3, 12),
        14: (4, 11),
        15: (6, 9),
    }
    for y, (x0, x1) in bowl_belly.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = st[2]
            elif x == x1 or y == 15:
                col = kr[1]
            elif x <= 6:
                col = st[4] if y <= 12 else st[3]
            elif x <= 9:
                col = st[3] if y <= 12 else st[2]
            else:
                col = st[1]
            c.set(x, y, col)

    # Glowing ember slots between iron cage bars on bowl belly (y=12..13)
    c.set(5, 12, og[4])
    c.set(7, 12, og[3])
    c.set(9, 12, rd[2])
    c.set(6, 13, bk[3])
    c.set(8, 13, bk[2])

    # Crisp continuous front iron rim band (y=11) with rivets
    c.hline(2, 13, 11, st[3])
    c.set(2, 11, st[4])
    c.set(4, 11, st[5])
    c.set(6, 11, st[4])
    c.set(7, 11, st[5])
    c.set(10, 11, st[4])
    c.set(12, 11, st[2])
    c.set(13, 11, kr[1])

    # Wide 3/4 elliptical open bowl rim & bed of glowing coals (y=8..10, x=2..13)
    c.hline(4, 11, 8, st[2])
    c.set(3, 9, st[3])
    c.set(2, 10, st[4])
    c.set(12, 9, st[1])
    c.set(13, 10, kr[2])

    coals = [
        (4, 9, bk[3]), (5, 9, og[4]), (6, 9, rt[6]), (7, 9, og[5]),
        (8, 9, rd[3]), (9, 9, og[4]), (10, 9, bk[3]), (11, 9, dw[2]),
        (3, 10, dw[2]), (4, 10, og[4]), (5, 10, rt[6]), (6, 10, og[3]),
        (7, 10, dw[2]), (8, 10, og[5]), (9, 10, rt[5]), (10, 10, rd[3]),
        (11, 10, bk[2]), (12, 10, dw[1]),
    ]
    for x, y, col in coals:
        c.set(x, y, col)

    # Roaring multi-tongued brazier flames rising above the coal bed (y=1..8)
    c.set(6, 1, og[4])
    c.set(10, 2, rd[3])
    flame_rows = {
        2: [(7, rd[3]), (8, og[3])],
        3: [(5, rd[3]), (7, og[5]), (8, og[4]), (9, rd[2])],
        4: [(5, og[4]), (6, og[3]), (7, rt[6]), (8, og[5]), (9, og[3]), (10, rd[2])],
        5: [(4, rd[2]), (5, og[5]), (6, rt[6]), (7, wh[6]), (8, rt[6]), (9, og[4]), (10, rd[3])],
        6: [(4, og[3]), (5, rt[6]), (6, wh[6]), (7, wh[6]), (8, cr[6]), (9, og[5]), (10, og[3]), (11, rd[2])],
        7: [(4, rd[3]), (5, og[5]), (6, rt[6]), (7, cr[6]), (8, rt[6]), (9, og[5]), (10, og[4]), (11, rd[2])],
        8: [(5, og[4]), (6, rt[6]), (7, wh[6]), (8, rt[6]), (9, og[4]), (10, rd[3])],
    }
    for y, pts in flame_rows.items():
        for x, col in pts:
            c.set(x, y, col)

    c.save("pi-torch-stand")


# ---------------------------------------------------------------------------
# 10. pi-totem (16x32)
#     Carved wooden tiki totem pole with two bold painted spirit faces on a
#     square stone plinth, clear 3/4 flat carved wood end-grain top, and
#     sculpted side ears/wings.
# ---------------------------------------------------------------------------
def draw_pi_totem() -> None:
    c = Canvas(16, 32)
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    st = P["stone"]
    kr = P["kuro"]
    tl = P["teal"]
    rd = P["red"]
    rt = P["rooftile"]
    cr = P["cream"]
    ms = P["moss"]

    # Grounded lower-right contact shadow around square stone plinth
    c.hline(3, 14, 29, kr[0])
    c.hline(4, 14, 30, kr[0])
    c.set(14, 28, kr[0])

    # Square stepped stone base (x=2..13, y=24..29)
    # 3/4 horizontal top surface of stone plinth (y=24..26)
    c.hline(3, 12, 24, st[2])
    c.fill(2, 25, 13, 26, st[4])
    c.vline(2, 25, 29, st[1])
    c.vline(13, 25, 29, kr[1])
    c.hline(3, 8, 25, st[5])
    c.set(3, 25, cr[4])
    c.hline(3, 10, 26, st[5])
    c.hline(11, 12, 26, st[3])
    # Stone front face (y=27..29)
    c.fill(3, 27, 12, 28, st[3])
    c.fill(9, 27, 12, 28, st[2])
    c.vline(7, 27, 28, st[1])
    c.set(4, 27, st[4])
    c.set(3, 28, ms[2])
    c.set(4, 28, ms[3])
    c.hline(2, 13, 29, kr[1])

    # Carved wooden totem trunk (x=4..11, y=3..25)
    c.hline(4, 11, 25, dw[1])
    for y in range(4, 25):
        for x in range(4, 12):
            if x == 4:
                col = wd[2]
            elif x == 11:
                col = dw[1]
            elif x <= 6:
                col = ch[5]
            elif x <= 8:
                col = ch[4]
            else:
                col = ch[3]
            c.set(x, y, col)

    # Clear 3/4 flat carved wood end-grain top plane (y=2..5, x=4..11 -> 4px deep!)
    c.hline(5, 10, 2, wd[2])
    c.hline(4, 11, 3, ch[6])
    c.set(4, 3, wd[3])
    c.set(11, 3, dw[2])
    c.hline(4, 11, 4, ch[6])
    c.set(4, 4, wd[3])
    c.set(11, 4, dw[2])
    # End-grain ring & bright front bevel lip (y=5) followed by 1px carved groove (y=6)
    c.hline(6, 9, 3, fw[4])
    c.set(7, 3, ch[7])
    c.hline(5, 9, 5, ch[7])
    c.set(10, 5, ch[5])
    c.hline(5, 10, 6, wd[2])  # crisp shadow groove under top rim

    # Sculpted Side Projections (flared tiki ears/wings breaking rectangle silhouette)
    # Upper flared wings (x=2..3 and x=12..13, y=6..9)
    c.set(3, 6, rd[3])
    c.set(2, 7, rd[4])
    c.set(3, 7, rt[6])
    c.set(2, 8, tl[4])
    c.set(3, 8, tl[3])
    c.set(3, 9, wd[2])

    c.set(12, 6, rd[2])
    c.set(12, 7, rt[5])
    c.set(13, 7, rd[2])
    c.set(12, 8, tl[2])
    c.set(13, 8, tl[1])
    c.set(12, 9, dw[1])

    # Carved waist notch at y=15 separating upper & lower masks
    c.set(4, 15, TRANSPARENT)
    c.set(11, 15, TRANSPARENT)
    c.hline(5, 10, 15, dw[1])
    c.set(5, 15, wd[2])

    # Lower carved side fins (x=2..3 and x=12..13, y=16..19)
    c.set(3, 16, tl[4])
    c.set(2, 17, tl[5])
    c.set(3, 17, rt[6])
    c.set(2, 18, ch[5])
    c.set(3, 18, ch[4])
    c.set(3, 19, wd[2])

    c.set(12, 16, tl[2])
    c.set(12, 17, rt[5])
    c.set(13, 17, tl[2])
    c.set(12, 18, ch[2])
    c.set(13, 18, dw[2])
    c.set(12, 19, dw[1])

    # --- Upper Tiki Mask (y=7..14): Bold Crimson & Gold Sun-Chief ---
    # Painted headband & heavy brow (y=7..8)
    c.set(5, 7, rd[3])
    c.set(6, 7, rt[6])
    c.set(7, 7, tl[4])
    c.set(8, 7, tl[3])
    c.set(9, 7, rt[5])
    c.set(10, 7, rd[2])
    c.hline(5, 10, 8, ch[6])
    c.set(5, 8, ch[7])
    c.set(10, 8, ch[4])
    # Bold glowing shell eyes (y=9..10) & central carved nose bridge (x=7..8, y=9..11)
    c.set(5, 9, cr[6])
    c.set(6, 9, cr[5])
    c.set(5, 10, wd[2])
    c.set(6, 10, dw[1])

    c.set(9, 9, cr[5])
    c.set(10, 9, cr[4])
    c.set(9, 10, dw[1])
    c.set(10, 10, wd[1])

    c.vline(7, 9, 11, ch[6])
    c.vline(8, 9, 11, ch[4])
    c.set(7, 11, ch[7])

    # Clean grinning carved tiki mouth (y=12..14)
    c.hline(5, 10, 12, rd[3])
    c.set(5, 13, dw[1])
    c.set(6, 13, cr[5])
    c.set(7, 13, cr[6])
    c.set(8, 13, cr[5])
    c.set(9, 13, cr[4])
    c.set(10, 13, dw[1])
    c.hline(5, 10, 14, ch[5])
    c.hline(6, 9, 14, rd[2])

    # --- Lower Tiki Mask (y=16..24): Jade Lagoon Guardian ---
    c.hline(5, 10, 16, tl[3])
    c.set(6, 16, tl[4])
    c.set(7, 16, rt[6])
    c.set(8, 16, rt[5])
    # Bold slanted eyes (y=17..18) + broad carved nose (x=7..8, y=17..20)
    c.set(5, 17, cr[6])
    c.set(6, 17, tl[5])
    c.set(5, 18, dw[1])
    c.set(6, 18, wd[2])

    c.set(9, 17, tl[4])
    c.set(10, 17, cr[5])
    c.set(9, 18, wd[2])
    c.set(10, 18, dw[1])

    c.vline(7, 17, 20, ch[6])
    c.vline(8, 17, 20, ch[4])
    c.set(7, 19, ch[7])
    c.set(5, 19, rd[3])
    c.set(10, 19, rd[2])

    # Carved lower mouth & base trim (y=21..24)
    c.hline(5, 10, 21, wd[2])
    c.set(5, 22, dw[1])
    c.set(6, 22, cr[5])
    c.set(7, 22, cr[6])
    c.set(8, 22, cr[5])
    c.set(9, 22, cr[4])
    c.set(10, 22, dw[1])
    c.hline(5, 10, 23, tl[3])
    c.set(6, 23, tl[4])
    c.hline(5, 10, 24, ch[4])
    c.set(6, 24, ch[5])

    c.save("pi-totem")


def main() -> None:
    draw_pi_stalagmite()
    draw_pi_stool_int()
    draw_pi_table_stools()
    draw_pi_tavern_chair()
    draw_pi_tavern_table_round()
    draw_pi_tavern_table()
    draw_pi_tide_pool()
    draw_pi_tiki_torch()
    draw_pi_torch_stand()
    draw_pi_totem()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
