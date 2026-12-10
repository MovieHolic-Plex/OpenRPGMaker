#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W03 batch w03_b01.

Slug: w03_herbology_forest_grounds / Batch: w03_b01
Title: 약초학 온실 화분·마법식물·선반 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_clay_pot_34(c: Canvas, cx: int, y_rim: int, half_w: int, h_body: int) -> None:
    """Draw a tapered 3/4 terracotta flower pot with rounded rim and dark potting soil."""
    brk = R["brick"]
    aka = R["aka"]
    sol = R["soil"]

    # Tapered lower body
    for dy in range(2, h_body + 1):
        taper = 1 if dy > (h_body * 2) // 3 else 0
        lx = cx - half_w + 1 + taper
        rx = cx + half_w - 1 - taper
        y = y_rim + dy
        c.hline(lx, rx, y, brk[3])
        c.px(lx, y, brk[1])
        c.px(rx, y, brk[0])
        if lx + 1 <= rx - 1:
            c.px(lx + 1, y, brk[5])
        if lx + 2 <= rx - 1:
            c.px(lx + 2, y, aka[5])
        if rx - 1 > lx + 1:
            c.px(rx - 1, y, brk[2])
    # Curved bottom shadow edge
    bot_taper = 1 if h_body > 3 else 0
    c.hline(cx - half_w + 2 + bot_taper, cx + half_w - 2 - bot_taper, y_rim + h_body, brk[1])

    # 3/4 Terracotta collar rim (3px tall elliptical rim enclosing dark potting soil)
    c.hline(cx - half_w + 1, cx + half_w - 1, y_rim, brk[2])
    c.hline(cx - half_w, cx + half_w, y_rim + 1, brk[1])
    c.hline(cx - half_w + 1, cx + half_w - 1, y_rim + 1, sol[1])
    if half_w >= 4:
        c.hline(cx - half_w + 2, cx + half_w - 2, y_rim + 1, sol[0])
        c.px(cx - 1, y_rim + 1, sol[2])
    # Sunlit front curved rim lip
    c.hline(cx - half_w, cx + half_w, y_rim + 2, brk[4])
    c.hline(cx - half_w + 1, cx + half_w - 1, y_rim + 2, brk[6])
    c.px(cx - half_w, y_rim + 2, brk[1])
    c.px(cx + half_w, y_rim + 2, brk[1])
    c.hline(cx - half_w + 1, cx + half_w - 1, y_rim + 3, brk[2])


# ---------------------------------------------------------------------------
# 1. wz-w03-hrb-mandrake (3x2 = 48x32, Class A)
# Wooden greenhouse table lined with terracotta pots sprouting leafy wiggling
# mandrake roots.
# ---------------------------------------------------------------------------
def make_mandrake_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    sol = R["soil"]
    stw = R["straw"]
    kin = R["kinari"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    pnk = R["pink"]
    stl = R["steel"]
    cre = R["cream"]
    asp = R["asphalt"]
    mpl = R["maple"]

    # Soft bottom-right contact shadows around legs & lower rack
    c.ellipse(25.0, 29.0, 20.5, 2.0, asp[0])
    c.px(4, 30, None)
    c.px(45, 30, None)

    # Rear table legs (behind lower shelf)
    for rx0 in (6, 39):
        c.rect(rx0, 20, rx0 + 2, 27, dkw[0])
        c.vline(rx0 + 1, 20, 26, wod[2])

    # Lower slatted wooden storage shelf (x=5..42, y=23..26)
    c.rect(5, 23, 42, 26, dkw[1])
    c.hline(6, 41, 24, wod[4])
    c.hline(6, 41, 25, ced[4])
    c.hline(6, 41, 26, wod[2])

    # Lower shelf props: Left = Fuzzy Pink Herbology Earmuffs! Right = Spare clay pots
    # Earmuffs (x=9..16, y=20..25)
    c.hline(11, 14, 20, stl[3])
    c.px(10, 21, stl[4])
    c.px(15, 21, stl[2])
    c.rect(9, 22, 11, 24, pnk[1])
    c.rect(9, 22, 10, 23, pnk[4])
    c.px(10, 22, pnk[5])
    c.rect(14, 22, 16, 24, pnk[1])
    c.rect(14, 22, 15, 23, pnk[3])
    c.px(14, 22, pnk[4])

    # Spare nested clay pots on lower-right shelf (x=31..37, y=19..25)
    draw_clay_pot_34(c, 34, 20, 3, 4)

    # Front sturdy oak legs (x=3..6 and x=41..44, y=19..29)
    for lx0 in (3, 41):
        c.rect(lx0, 19, lx0 + 3, 29, dkw[0])
        c.vline(lx0 + 1, 20, 28, ced[4])
        c.vline(lx0 + 2, 20, 28, wod[2])
        c.px(lx0 + 1, 28, mos[2])

    # Greenhouse Table 3/4 Plank Top (x=2..45, y=13..20 -> 7px deep top surface + apron!)
    c.rect(2, 13, 45, 21, dkw[0])
    c.rect(3, 14, 44, 18, ced[3])
    c.hline(3, 44, 14, wod[3])       # rear bevel
    c.hline(3, 44, 16, dkw[2])       # plank gap seam
    c.hline(3, 44, 17, ced[4])       # sunlit front plank
    c.hline(3, 44, 18, ced[5])       # bright front plank lip
    c.hline(3, 44, 19, wod[3])       # front apron upper
    c.hline(3, 44, 20, dkw[2])       # front apron lower
    # Wood knots & spilled soil crumbs on table
    for sx, sy, sc in [
        (16, 15, sol[1]), (17, 16, sol[2]), (29, 17, sol[1]),
        (30, 18, sol[2]), (20, 18, sol[0]), (8, 17, wod[4]), (40, 15, wod[4]),
    ]:
        c.px(sx, sy, sc)

    # --- Pot 1 (Left, cx=11, y_rim=11): Peeking Mandrake Root + Ruffled Leaf Tuft ---
    draw_clay_pot_34(c, 11, 11, 5, 6)
    # Peeking root head & tiny rootlet hands gripping pot rim
    c.rect(9, 9, 13, 12, sol[1])
    c.rect(10, 9, 12, 11, stw[3])
    c.px(10, 9, stw[4])
    c.px(10, 10, dkw[0])  # left eye
    c.px(12, 10, dkw[0])  # right eye
    c.px(8, 12, stw[3])   # tiny root hand gripping left rim
    c.px(14, 12, stw[2])  # tiny root hand gripping right rim
    # Splayed green mandrake leaf crown (y=3..9)
    c.ellipse(11.0, 6.5, 4.8, 2.6, fol[0])
    for lx, ly, lc in [
        (7, 6, fol[3]), (8, 5, fol[4]), (8, 6, fol[5]), (9, 4, fol[4]), (10, 3, fol[5]),
        (11, 4, fol[6]), (11, 5, fol[4]), (12, 3, fol[5]), (13, 4, fol[4]), (14, 5, fol[5]),
        (15, 6, fol[3]), (9, 7, fol[3]), (10, 7, grn[3]), (12, 7, fol[4]), (13, 7, fol[2]),
        (11, 6, grn[4]), (10, 5, fol[6]),
    ]:
        c.px(lx, ly, lc)

    # --- Pot 2 (Center Focal, cx=24, y_rim=11): Half-Emerged Wiggling Mandrake Baby! ---
    draw_clay_pot_34(c, 24, 11, 5, 6)
    # Disturbed soil mound around waist
    c.hline(21, 27, 11, sol[0])
    c.hline(22, 26, 12, sol[2])
    # Plump gnarled mandrake root body & flailing rootlet arms (y=6..12)
    c.rect(21, 7, 27, 11, sol[1])
    c.rect(22, 7, 26, 11, kin[3])
    c.vline(22, 7, 10, kin[4])
    c.vline(26, 8, 11, stw[2])
    # Expressive face: squinted eyes + crying open mouth
    c.px(22, 8, dkw[0])
    c.px(25, 8, dkw[0])
    c.rect(23, 9, 24, 10, mpl[1])
    # Wiggling rootlet arms reaching out left-up & right-up
    c.line(21, 9, 19, 7, sol[1])
    c.px(19, 7, kin[3])
    c.px(20, 8, stw[3])
    c.line(27, 9, 29, 7, sol[1])
    c.px(29, 7, stw[3])
    c.px(28, 8, stw[2])
    # Tall vibrant mandrake leaf rosette (y=1..6)
    c.ellipse(24.0, 4.2, 5.2, 2.5, fol[0])
    for lx, ly, lc in [
        (19, 4, fol[3]), (20, 3, fol[5]), (21, 4, fol[4]), (22, 2, fol[5]), (23, 1, fol[6]),
        (24, 2, fol[5]), (24, 3, grn[4]), (25, 1, fol[5]), (26, 2, fol[4]), (27, 3, fol[5]),
        (28, 4, fol[3]), (21, 5, fol[3]), (22, 5, grn[3]), (23, 5, fol[4]), (25, 5, fol[3]),
        (26, 5, fol[2]), (24, 4, fol[6]),
    ]:
        c.px(lx, ly, lc)

    # --- Pot 3 (Right, cx=37, y_rim=11): Lush Mandrake + Wooden Plant Label Stake ---
    draw_clay_pot_34(c, 37, 11, 5, 6)
    # Root crown nestled in soil
    c.rect(35, 10, 39, 11, stw[2])
    c.px(36, 10, stw[4])
    # Small wooden botanical tag sticking out on right of pot (x=40..42, y=7..11)
    c.rect(40, 7, 42, 10, dkw[1])
    c.rect(40, 7, 41, 9, cre[5])
    c.px(41, 10, ced[4])
    # Dense crinkled emerald leaf crown (y=3..9)
    c.ellipse(36.5, 6.5, 4.6, 2.8, fol[0])
    for lx, ly, lc in [
        (33, 6, fol[4]), (34, 5, fol[5]), (35, 4, fol[6]), (36, 3, fol[5]), (37, 4, grn[4]),
        (38, 4, fol[4]), (39, 5, fol[3]), (34, 7, fol[3]), (35, 6, grn[4]), (36, 6, fol[5]),
        (37, 6, fol[3]), (38, 7, fol[2]), (35, 8, fol[2]), (36, 8, grn[3]), (37, 8, mos[3]),
    ]:
        c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-hrb-venom-pl (2x2 = 32x32, Class A)
# Heavy mossy stone planter containing a curled purple-and-emerald snap-vine
# magical plant.
# ---------------------------------------------------------------------------
def make_venom_plant() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    pnk = R["pink"]
    mpl = R["maple"]
    ink = R["ink"]
    cre = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground shadow
    c.ellipse(17.5, 29.0, 11.5, 2.0, asp[0])

    # --- Heavy Chamfered Mossy Stone Planter (x=4..27, y=17..29) ---
    # Octagonal 3/4 Stone Rim (y=17..21 -> 5px visible stone rim & dark soil basin)
    c.hline(7, 24, 17, stn[1])
    c.hline(5, 26, 18, stn[0])
    c.rect(4, 19, 27, 21, stn[0])
    # Top sunlit stone rim thickness
    c.hline(7, 24, 18, stn[5])
    c.hline(5, 26, 19, stn[4])
    c.hline(5, 26, 20, stn[5])
    c.hline(6, 25, 21, stn[6])  # bright front stone bevel
    # Dark damp soil recessed inside octagonal rim (x=7..24, y=18..20)
    c.hline(8, 23, 18, sol[1])
    c.rect(7, 19, 24, 20, sol[0])
    c.hline(9, 16, 19, sol[2])

    # Carved stone body & flared plinth base (y=22..29)
    c.rect(5, 22, 26, 26, stn[0])
    c.rect(6, 22, 25, 26, stn[3])
    c.vline(6, 22, 26, stn[5])
    c.vline(25, 22, 26, stn[1])
    c.hline(6, 25, 22, stn[1])  # under-rim shadow groove
    # Recessed gothic stone panels on front
    for px0 in (8, 17):
        c.rect(px0, 23, px0 + 6, 25, flg[1])
        c.hline(px0 + 1, px0 + 5, 24, stn[4])
    # Flared chamfered stone plinth base (y=27..28)
    c.hline(4, 27, 27, stn[0])
    c.hline(5, 26, 27, stn[4])
    c.hline(5, 26, 28, stn[2])
    c.hline(6, 25, 29, stn[0])

    # Creeping damp emerald moss on stone planter
    for mx, my, mc in [
        (6, 21, mos[3]), (7, 22, mos[4]), (8, 22, mos[2]), (7, 27, mos[3]), (8, 28, mos[2]),
        (15, 26, mos[2]), (16, 27, mos[3]), (17, 28, mos[4]), (23, 23, mos[2]), (24, 24, mos[3]),
        (23, 27, mos[2]), (22, 28, mos[3]),
    ]:
        c.px(mx, my, mc)

    # --- Jagged Basal Leaves Draping Over Planter Rim ---
    # Left draping leaf (x=2..9, y=17..23)
    for lx, ly, lc in [
        (8, 19, fol[1]), (7, 19, fol[4]), (6, 20, fol[5]), (5, 20, fol[4]), (4, 21, fol[3]),
        (3, 22, fol[2]), (2, 22, fol[0]), (7, 20, grn[2]), (6, 21, grn[3]), (5, 21, fol[2]),
        (4, 22, fol[0]), (8, 20, fol[0]),
    ]:
        c.px(lx, ly, lc)
    # Right draping leaf (x=22..29, y=17..22)
    for lx, ly, lc in [
        (23, 19, fol[1]), (24, 19, fol[4]), (25, 20, fol[4]), (26, 20, fol[3]), (27, 21, fol[2]),
        (28, 21, fol[0]), (24, 20, grn[2]), (25, 21, fol[1]), (26, 21, fol[0]),
    ]:
        c.px(lx, ly, lc)

    # --- Whip-like Curled Emerald Tendril Vines ---
    # Left coiled tendril (x=2..8, y=10..16)
    left_vine = [
        (10, 18), (9, 17), (7, 16), (5, 15), (4, 14), (3, 13), (3, 11), (4, 10), (6, 10), (6, 12), (5, 12),
    ]
    for vx, vy in left_vine:
        c.rect(vx, vy, vx + 1, vy + 1, fol[0])
    for vx, vy in left_vine:
        c.px(vx, vy, grn[3] if vy < 14 else fol[3])
    c.px(4, 10, fol[5])

    # Right coiled tendril (x=23..29, y=12..18)
    right_vine = [
        (20, 18), (22, 17), (24, 16), (26, 16), (28, 15), (28, 13), (27, 12), (25, 12), (25, 14),
    ]
    for vx, vy in right_vine:
        c.rect(vx, vy, vx + 1, vy + 1, fol[0])
    for vx, vy in right_vine:
        c.px(vx, vy, tel[3] if vy < 15 else grn[2])
    c.px(27, 12, fol[5])

    # --- Thick Muscular S-Curved Main Stalk (x=8..18, y=8..19) ---
    stalk_pts = [
        (15, 19), (14, 18), (13, 17), (12, 16), (11, 15), (10, 13), (10, 11), (11, 9), (12, 8),
    ]
    for sx, sy in stalk_pts:
        c.rect(sx - 2, sy - 1, sx + 2, sy + 1, fol[0])
    for sx, sy in stalk_pts:
        c.rect(sx - 1, sy - 1, sx + 1, sy, grn[2])
        c.px(sx - 1, sy - 1, fol[5])
        c.px(sx, sy, grn[3])
        c.px(sx + 1, sy, tel[1])

    # --- Menacing Bulbous Purple-and-Crimson Snap-Vine Head (x=10..26, y=2..13) ---
    # Spiky green calyx collar behind head
    for cx_s, cy_s, cc_s in [
        (10, 6, fol[4]), (9, 5, fol[5]), (10, 8, grn[3]), (9, 9, fol[4]), (11, 11, grn[2]), (12, 12, fol[3]),
    ]:
        c.px(cx_s, cy_s, cc_s)

    # Outer purple hood silhouette (rounded organic jaws, gaping toward right-front)
    c.ellipse(17.5, 7.2, 6.8, 5.2, ink[0])
    c.ellipse(17.0, 6.6, 5.8, 4.2, pnk[1])
    c.ellipse(16.2, 5.5, 4.6, 3.0, pnk[2])
    # Bright mottled venomous spots along upper purple dome
    for sx, sy, sc in [
        (14, 3, pnk[4]), (15, 3, pnk[5]), (17, 3, pnk[4]), (18, 4, pnk[5]),
        (13, 5, pnk[4]), (16, 5, mos[4]), (20, 4, pnk[3]), (14, 7, pnk[3]),
    ]:
        c.px(sx, sy, sc)

    # Carve gaping dark crimson maw on right-front of head (x=16..25, y=6..11)
    c.rect(17, 6, 25, 10, None)
    # Upper & lower purple jaw lips
    c.hline(16, 24, 5, pnk[3])
    c.hline(17, 25, 4, ink[0])
    c.px(25, 5, ink[0])
    c.hline(16, 24, 11, mpl[2])
    c.hline(16, 24, 12, ink[0])
    c.px(25, 11, ink[0])
    # Deep throat & curled pink tongue inside open jaws
    c.rect(16, 6, 22, 10, mpl[0])
    c.hline(17, 21, 8, mpl[2])
    c.hline(19, 23, 9, pnk[3])
    c.px(24, 8, pnk[4])  # curled tongue tip!

    # Crisp interlocking ivory fangs on upper & lower jaws
    for fx in (18, 20, 22, 24):
        c.px(fx, 6, whi[6])
        if fx in (18, 22):
            c.px(fx, 7, cre[5])
    for fx in (19, 21, 23):
        c.px(fx, 10, whi[6])
        if fx == 23:
            c.px(fx, 9, cre[5])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-hrb-glow-lily (2x2 = 32x32, Class A)
# Brass-framed glass bell terrarium glowing with luminous pale-cyan moonlight
# blossoms.
# ---------------------------------------------------------------------------
def make_glow_lily() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    mos = R["moss"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(17.5, 29.0, 11.5, 2.0, asp[0])

    # --- Ornate Chamfered Walnut & Brass Terrarium Plinth Base (x=4..27, y=21..29) ---
    # 3/4 Upper Brass-Rimmed Tray (y=21..24)
    c.hline(7, 24, 21, dkw[1])
    c.hline(5, 26, 22, dkw[0])
    c.rect(4, 23, 27, 27, dkw[0])
    c.hline(6, 25, 22, yel[3])
    c.hline(6, 25, 23, mos[1])  # dark enchanted moss bed inside tray
    c.hline(8, 23, 23, tel[1])
    c.hline(5, 26, 24, yel[4])  # sunlit front brass collar ring
    c.hline(8, 16, 24, yel[5])
    # Molded walnut base plinth & short corner feet (y=25..29)
    c.hline(5, 26, 25, wod[4])
    c.hline(5, 26, 26, wod[2])
    c.hline(6, 25, 27, dkw[2])
    # Sculpted brass/wood bracket feet (non-rectangular cutout under center)
    c.rect(5, 27, 9, 29, dkw[0])
    c.hline(6, 8, 28, yel[3])
    c.rect(22, 27, 26, 29, dkw[0])
    c.hline(23, 25, 28, org[2])

    # --- Domed Brass-Framed Glass Bell Cloche (x=6..25, y=2..23) ---
    # Bell jar scanline widths from y=4 (top dome) to y=22 (cylinder base)
    dome_bounds: dict[int, tuple[int, int]] = {
        4: (12, 19),
        5: (10, 21),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (7, 24),
        10: (6, 25),
    }
    for y in range(11, 23):
        dome_bounds[y] = (6, 25)

    # Fill nocturnal enchanted glass interior + soft cyan ambient aura
    for y, (lx, rx) in dome_bounds.items():
        c.hline(lx, rx, y, gls[0])
        if lx + 1 <= rx - 1:
            c.hline(lx + 1, rx - 1, y, gls[1])
    c.ellipse(15.5, 14.0, 6.5, 5.5, gls[2])
    c.ellipse(15.0, 13.0, 4.5, 3.8, tel[1])

    # --- Luminous Pale-Cyan Moonlight Crystal Lilies Inside Bell ---
    # Mossy crystal bed at y=20..22
    for mx, my, mc in [
        (8, 21, mos[2]), (9, 20, tel[2]), (10, 21, grn[2]), (12, 21, tel[3]),
        (14, 21, grn[2]), (16, 21, tel[2]), (18, 20, tel[3]), (20, 21, mos[2]), (22, 21, tel[1]),
    ]:
        c.px(mx, my, mc)

    # Graceful curving teal/emerald stems & leaves
    for sx, sy, sc in [
        (15, 20, grn[2]), (14, 19, grn[3]), (14, 18, tel[3]), (14, 16, tel[4]), (14, 14, tel[4]),
        (17, 20, grn[2]), (18, 19, tel[2]), (19, 17, tel[3]),
        (12, 20, grn[2]), (11, 18, tel[3]),
        # Glowing leaves at base
        (12, 19, grn[3]), (13, 19, tel[3]), (16, 19, tel[3]), (17, 18, grn[3]), (20, 19, tel[2]),
    ]:
        c.px(sx, sy, sc)

    # Primary Tall Moonlight Lily Blossom (cx=14, cy=11)
    lily1 = [
        (14, 8, gls[6]), (13, 9, gls[6]), (14, 9, whi[6]), (15, 9, gls[5]),
        (11, 10, tel[5]), (12, 10, gls[6]), (13, 10, whi[6]), (14, 10, yel[5]), (15, 10, whi[6]), (16, 10, gls[6]), (17, 10, tel[4]),
        (11, 11, gls[5]), (12, 11, tel[5]), (13, 11, gls[6]), (14, 11, whi[6]), (15, 11, gls[5]), (16, 11, tel[4]),
        (12, 12, tel[4]), (14, 12, gls[6]), (16, 12, tel[4]),
        (14, 13, tel[5]),
    ]
    for lx, ly, lc in lily1:
        c.px(lx, ly, lc)

    # Secondary Moonlight Blossom (cx=19, cy=15)
    lily2 = [
        (19, 13, gls[6]), (18, 14, tel[5]), (19, 14, whi[6]), (20, 14, gls[6]),
        (17, 15, tel[4]), (18, 15, gls[6]), (19, 15, yel[5]), (20, 15, whi[6]), (21, 15, tel[4]),
        (18, 16, tel[4]), (19, 16, gls[5]), (20, 16, tel[3]),
    ]
    for lx, ly, lc in lily2:
        c.px(lx, ly, lc)

    # Left glowing crystal bud (cx=10, cy=16) + floating luminescence motes
    for bx, by, bc in [
        (10, 15, gls[6]), (10, 16, whi[6]), (11, 16, tel[5]), (10, 17, tel[4]),
        (10, 8, gls[6]), (19, 9, tel[5]), (22, 12, gls[5]), (9, 12, tel[4]),
    ]:
        c.px(bx, by, bc)

    # --- Brass Bell-Frame Ribs, Top Finial & Curved Glass Specular Sheen ---
    # Brass finial ring at dome apex (x=14..17, y=2..4)
    c.hline(15, 16, 2, yel[4])
    c.px(14, 3, yel[5])
    c.px(17, 3, org[3])
    c.hline(13, 18, 4, yel[4])
    c.px(14, 4, yel[5])

    # Outer brass dome contour & central-right curved brass meridian rib
    for y, (lx, rx) in dome_bounds.items():
        c.px(lx, y, yel[2] if y > 10 else yel[4])
        c.px(rx, y, org[1] if y > 10 else org[2])
    # Horizontal brass upper shoulder band (y=10) & base rim band (y=22)
    c.hline(7, 24, 10, yel[3])
    c.px(8, 10, yel[5])
    c.px(9, 10, yel[5])
    c.hline(6, 25, 22, yel[2])
    c.hline(7, 17, 22, yel[4])
    # Vertical front-left & front-right brass framing ribs
    c.vline(11, 11, 21, yel[3])
    c.vline(21, 11, 21, org[2])

    # Crisp curved glass specular reflection along top-left bell curvature
    for gx, gy, gc in [
        (10, 6, whi[6]), (9, 7, whi[6]), (8, 8, gls[6]), (8, 9, cwh[5]),
        (8, 12, gls[6]), (8, 13, whi[6]), (8, 14, gls[5]), (8, 15, gls[4]),
        (23, 14, gls[3]), (23, 15, gls[4]), (23, 16, gls[3]),
    ]:
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-hrb-soil-bin (3x2 = 48x32, Class A)
# Slatted timber compost and potting soil bin with iron shovel and burlap peat
# bags.
# ---------------------------------------------------------------------------
def make_soil_bin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    sol = R["soil"]
    ear = R["earth"]
    stw = R["straw"]
    cre = R["cream"]
    stl = R["steel"]
    kur = R["kuro"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow under bin & burlap bags
    c.rect(4, 29, 31, 30, asp[0])
    c.ellipse(40.0, 29.0, 6.5, 2.0, asp[0])

    # --- Left/Center: Slatted Timber Compost & Potting Soil Bin (x=2..29, y=5..29) ---
    # Outer darkwood contour (non-rectangular: heaped soil rises at top, post feet at bottom)
    c.rect(2, 6, 29, 27, dkw[0])
    # Short corner post feet (y=27..29) with open air gap under front bottom slat
    c.rect(2, 27, 5, 29, dkw[0])
    c.rect(3, 27, 4, 28, wod[2])
    c.rect(26, 27, 29, 29, dkw[0])
    c.rect(27, 27, 28, 28, dkw[2])

    # 3/4 Open Box Top Plane (x=2..29, y=5..14 -> 10px deep visible top & heaped soil!)
    # Rear & side top wooden rim rails
    c.rect(3, 7, 28, 8, wod[3])
    c.hline(3, 28, 6, ced[4])
    c.rect(3, 7, 4, 13, ced[4])
    c.rect(27, 7, 28, 13, wod[2])

    # Overflowing mounded dark potting soil & organic compost inside bin (x=5..26, y=5..13)
    c.rect(5, 8, 26, 13, sol[0])
    c.ellipse(15.5, 9.5, 10.5, 4.2, sol[1])
    c.ellipse(14.5, 8.8, 8.2, 3.3, sol[2])
    c.ellipse(13.5, 8.0, 5.5, 2.2, sol[3])
    # Top mound crest rising slightly over back rail (y=5..6)
    c.hline(10, 20, 5, dkw[1])
    c.hline(11, 19, 6, sol[2])
    c.hline(12, 17, 6, sol[3])
    # Rich compost texture: peat clumps, green herb mulch flecks & pale perlite specks
    for sx, sy, sc in [
        (7, 9, sol[2]), (8, 10, mos[2]), (9, 10, mos[3]), (11, 8, ear[3]), (13, 7, sol[4]),
        (15, 9, cre[4]), (17, 8, mos[3]), (18, 9, fol[2]), (20, 9, sol[2]), (22, 10, sol[1]),
        (10, 12, sol[2]), (14, 11, sol[3]), (19, 11, cre[3]), (23, 11, mos[2]), (24, 9, sol[2]),
    ]:
        c.px(sx, sy, sc)

    # 4 Square 3/4 Corner Post Caps + Front Top Timber Rail (y=13..14)
    for px0, py0 in ((2, 6), (27, 6), (2, 12), (27, 12)):
        c.rect(px0, py0, px0 + 2, py0 + 2, dkw[0])
        c.rect(px0 + 1, py0 + 1, px0 + 1, py0 + 1, ced[5])
    c.hline(4, 27, 13, ced[4])
    c.hline(4, 27, 14, ced[5])
    # Wrought-iron corner reinforcement brackets on top-front corners
    c.rect(2, 13, 5, 15, kur[1])
    c.px(3, 14, stl[4])
    c.rect(26, 13, 29, 15, kur[1])
    c.px(28, 14, stl[3])

    # Front Slatted Timber Elevation (y=15..26): 3 horizontal slats + dark compost gaps
    c.rect(3, 15, 4, 26, ced[3])   # left corner post front
    c.rect(27, 15, 28, 26, wod[2]) # right corner post front
    for sy0 in (15, 19, 23):
        c.hline(5, 26, sy0, ced[4])
        c.hline(5, 26, sy0 + 1, wod[4])
        c.hline(5, 26, sy0 + 2, wod[2])
        # Wood grain & damp moss near bottom slat
        c.px(9 + sy0 % 5, sy0 + 1, ced[5])
        c.px(20 - sy0 % 4, sy0 + 1, wod[3])
    # Dark aeration gaps between slats (y=18, y=22) showing dark compost behind
    for gy in (18, 22):
        c.hline(5, 26, gy, dkw[0])
        c.px(11, gy, sol[1])
        c.px(18, gy, sol[1])
    # Moss tufts on lower front timber
    for mx, my, mc in [(5, 25, mos[2]), (6, 26, mos[3]), (24, 26, mos[2]), (25, 25, mos[3])]:
        c.px(mx, my, mc)

    # --- Leaning Iron Garden Shovel (x=28..34, y=3..29) ---
    # Wooden D-handle grip at top (x=27..31, y=3..7)
    c.rect(27, 3, 31, 6, dkw[0])
    c.hline(28, 30, 3, ced[5])
    c.px(28, 4, ced[4])
    c.px(29, 4, None)  # D-grip opening!
    c.px(30, 4, wod[3])
    c.hline(28, 30, 5, wod[3])
    # Diagonal ash handle shaft (y=7..20)
    for dy in range(14):
        sx = 29 + (dy // 5)
        sy = 7 + dy
        c.px(sx, sy, dkw[1])
        c.px(sx + 1, sy, ced[4])
    # Concave iron spade blade resting at base (x=29..34, y=20..29)
    c.rect(29, 21, 34, 28, kur[0])
    c.hline(30, 33, 20, stl[3])
    c.rect(30, 21, 33, 27, stl[3])
    c.vline(30, 21, 27, stl[5])  # bright metallic left bevel
    c.vline(33, 22, 27, stl[2])
    c.hline(30, 33, 28, stl[4])
    c.px(31, 29, kur[1])
    c.px(32, 29, kur[1])
    # Potting soil smudge on shovel blade
    c.px(31, 26, sol[1])
    c.px(32, 27, sol[2])

    # --- Right: Stacked & Leaning Woven Burlap Peat Bags (x=34..46, y=10..29) ---
    # Rear upright burlap sack (x=34..42, y=10..26)
    c.ellipse(38.0, 20.0, 4.3, 6.2, stw[0])
    c.ellipse(38.0, 19.8, 3.4, 5.2, stw[3])
    c.ellipse(37.3, 19.0, 2.2, 4.0, stw[4])
    # Rear sack tied neck & burlap ears (y=10..14)
    c.hline(36, 40, 11, stw[0])
    c.px(36, 10, stw[3])
    c.px(39, 10, stw[4])
    c.hline(37, 39, 11, stw[4])
    c.hline(37, 39, 13, sol[2])  # hemp cord tie

    # Front plump burlap peat-moss sack (x=36..46, y=14..29)
    c.ellipse(41.2, 23.2, 5.0, 5.8, stw[0])
    c.ellipse(41.0, 23.0, 4.1, 4.9, stw[3])
    c.ellipse(40.0, 22.0, 2.8, 3.6, stw[4])
    c.px(39, 20, stw[5])
    c.px(40, 20, cre[5])
    # Front sack tied neck & flared burlap ruffle (x=39..44, y=14..18)
    c.rect(39, 15, 43, 17, stw[0])
    c.px(39, 14, stw[4])
    c.px(40, 15, stw[5])
    c.px(42, 14, stw[3])
    c.px(43, 15, stw[2])
    c.hline(39, 43, 17, ear[1])  # twine tie
    c.px(40, 17, cre[4])
    # Woven burlap cross-hatch + faded green botanical leaf emblem on front sack
    for wx, wy in [(38, 23), (43, 21), (44, 24), (42, 26)]:
        c.px(wx, wy, stw[2])
    c.px(41, 22, fol[3])
    c.px(40, 23, fol[4])
    c.px(41, 23, fol[2])
    c.px(42, 23, mos[3])
    c.px(41, 24, fol[2])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-hrb-tier-rack (3x2 = 48x32, Class A)
# White-painted wrought-iron stepped greenhouse stand overflowing with herbs
# and ivy pots.
# ---------------------------------------------------------------------------
def make_tier_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    brk = R["brick"]
    til = R["tile"]
    cre = R["cream"]
    stn = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    mid = R["midori"]
    nav = R["navy"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(24.5, 29.5, 21.0, 1.8, asp[0])

    # --- Victorian White Wrought-Iron Back Crest & Stepped Side Scroll Frames ---
    # Decorative top iron scrolls behind rear pots (y=5..9)
    for sx in (6, 15, 23, 31, 41):
        c.vline(sx, 6, 9, cwh[1])
        c.px(sx, 6, whi[5])
    c.hline(6, 41, 7, cwh[2])

    # Tier 1 (Top-Rear) 3/4 Slatted White-Iron Shelf (x=5..42, y=9..12)
    c.rect(5, 9, 42, 12, cwh[0])
    c.hline(6, 41, 10, cwh[4])
    c.hline(6, 41, 11, whi[6])  # sunlit front iron bar of tier 1

    # --- Tier 1 Pots (sitting on y=10, plants rising to y=1..9) ---
    # T1-1 (x=7..13): Terracotta pot + Purple Lavender / Wolfsbane spikes
    draw_clay_pot_34(c, 10, 7, 3, 3)
    for lx, ly, lc in [
        (8, 6, fol[2]), (9, 5, fol[4]), (10, 6, fol[3]), (11, 5, fol[4]), (12, 6, fol[2]),
        (8, 4, nav[3]), (8, 3, nav[5]), (10, 4, nav[4]), (10, 2, pnk[4]), (10, 1, nav[5]),
        (12, 4, nav[3]), (12, 3, pnk[4]),
    ]:
        c.px(lx, ly, lc)

    # T1-2 (x=15..22): Glazed blue pot + Golden Sun-Herb Bush
    c.rect(16, 7, 21, 10, til[1])
    c.rect(17, 8, 20, 10, til[4])
    c.hline(16, 21, 7, til[6])
    c.ellipse(18.5, 4.8, 3.6, 2.5, fol[0])
    c.ellipse(18.2, 4.5, 2.8, 1.8, fol[4])
    for fx, fy, fc in [(16, 3, yel[5]), (18, 2, yel[5]), (19, 3, org[4]), (20, 4, yel[4]), (17, 5, fol[5])]:
        c.px(fx, fy, fc)

    # T1-3 (x=25..31): Terracotta pot + Spiky Magical Aloe / Dittany Rosette
    draw_clay_pot_34(c, 28, 7, 3, 3)
    for ax, ay, ac in [
        (25, 5, tel[3]), (26, 4, tel[4]), (27, 5, grn[3]), (28, 2, tel[5]), (28, 3, tel[4]),
        (28, 4, grn[4]), (29, 3, tel[4]), (30, 4, tel[3]), (31, 5, grn[2]), (27, 6, tel[2]), (29, 6, tel[2]),
    ]:
        c.px(ax, ay, ac)

    # T1-4 (x=34..40): Cream ceramic pot + Bushy Red-Berried Herb
    c.rect(34, 7, 39, 10, stn[1])
    c.rect(35, 8, 38, 10, cre[5])
    c.hline(34, 39, 7, whi[6])
    c.ellipse(36.5, 4.8, 3.6, 2.5, fol[0])
    c.ellipse(36.3, 4.5, 2.8, 1.8, fol[3])
    for bx, by, bc in [(35, 3, red[5]), (37, 2, red[4]), (38, 4, red[5]), (36, 5, red[4]), (34, 4, fol[5])]:
        c.px(bx, by, bc)

    # --- Tier 2 (Middle) Stepped-Forward 3/4 White-Iron Shelf (x=4..43, y=15..18) ---
    c.rect(4, 15, 43, 18, cwh[0])
    c.hline(5, 42, 16, cwh[4])
    c.hline(5, 42, 17, whi[6])
    # Iron side scroll brackets connecting Tier 1 to Tier 2
    c.vline(4, 11, 17, cwh[1])
    c.vline(5, 11, 16, whi[5])
    c.vline(42, 11, 16, cwh[3])
    c.vline(43, 11, 17, cwh[0])

    # --- Tier 2 Pots (sitting on y=16, foliage y=10..17) ---
    # T2-1 (x=6..12): Clay pot + Trailing Emerald Ivy
    draw_clay_pot_34(c, 9, 13, 3, 3)
    c.ellipse(9.0, 11.2, 3.5, 2.0, fol[1])
    for ix, iy, ic in [
        (7, 10, fol[5]), (8, 11, fol[4]), (9, 10, fol[6]), (10, 11, grn[3]), (11, 11, fol[3]),
        (7, 13, fol[4]), (7, 14, fol[5]), (8, 15, grn[3]),
    ]:
        c.px(ix, iy, ic)

    # T2-2 (x=14..23): Rectangular terracotta box + Silver-Leaf Magical Sage
    c.rect(14, 13, 23, 16, brk[1])
    c.rect(15, 14, 22, 16, brk[4])
    c.hline(14, 23, 13, brk[6])
    for sx, sy, sc in [
        (15, 12, mid[4]), (16, 11, mid[6]), (17, 12, mid[5]), (18, 10, mid[7]),
        (19, 11, mid[5]), (20, 12, mid[6]), (21, 11, mid[5]), (22, 12, mid[3]),
    ]:
        c.px(sx, sy, sc)

    # T2-3 (x=25..31): Stone pot + Pink Puff-Blossom Herb
    c.rect(26, 13, 31, 16, stn[0])
    c.rect(27, 14, 30, 16, stn[4])
    c.hline(26, 31, 13, stn[6])
    c.ellipse(28.5, 11.3, 3.2, 1.9, fol[1])
    for px_f, py_f, pc_f in [(27, 10, pnk[5]), (28, 11, fol[4]), (29, 10, pnk[4]), (30, 11, pnk[5])]:
        c.px(px_f, py_f, pc_f)

    # T2-4 (x=34..40): Clay pot + Bright Chartreuse Fern
    draw_clay_pot_34(c, 37, 13, 3, 3)
    for fx, fy, fc in [
        (34, 11, fol[5]), (35, 10, fol[6]), (36, 11, fol[4]), (37, 10, fol[6]),
        (38, 11, fol[5]), (39, 10, fol[5]), (40, 11, fol[3]), (37, 12, grn[3]),
    ]:
        c.px(fx, fy, fc)

    # --- Tier 3 (Bottom-Front) Stepped-Forward 3/4 White-Iron Shelf & Scrolled Legs (x=2..45, y=21..29) ---
    c.rect(2, 21, 45, 24, cwh[0])
    c.hline(3, 44, 22, cwh[4])
    c.hline(3, 44, 23, whi[6])  # bright front edge of lowest shelf
    c.hline(3, 44, 24, cwh[2])  # iron apron bar
    # Side scroll arms from Tier 2 to Tier 3
    c.vline(2, 18, 24, cwh[0])
    c.vline(3, 18, 23, whi[5])
    c.vline(44, 18, 23, cwh[3])
    c.vline(45, 18, 24, cwh[0])

    # Ornate Victorian white wrought-iron cabriole legs & open scrollwork arches underneath (y=25..29)
    for lx0 in (3, 16, 30, 43):
        c.rect(lx0, 25, lx0 + 1, 29, cwh[0])
        c.vline(lx0, 25, 28, whi[5])
    # Delicate scroll arches between legs (leaving transparent air underneath!)
    for ax0, ax1 in ((5, 15), (18, 29), (32, 42)):
        c.hline(ax0 + 2, ax1 - 2, 25, cwh[4])
        c.px(ax0, 26, whi[5])
        c.px(ax0 + 1, 25, whi[6])
        c.px(ax1, 26, cwh[2])
        c.px(ax1 - 1, 25, cwh[3])

    # --- Tier 3 Pots (sitting on y=22, with lush ivy trailing down over the white front rail!) ---
    # T3-1 (x=5..15): Wide Terracotta Planter overflowing with trailing English ivy (down to y=27)
    c.rect(5, 19, 15, 22, brk[1])
    c.rect(6, 20, 14, 22, brk[4])
    c.hline(5, 15, 19, brk[6])
    c.ellipse(10.0, 17.8, 5.2, 1.8, fol[1])
    for ix, iy, ic in [
        (6, 17, fol[5]), (8, 16, fol[6]), (10, 17, grn[4]), (12, 16, fol[5]), (14, 17, fol[4]),
        # Trailing ivy vines hanging over front white-iron rail!
        (7, 22, fol[2]), (7, 23, fol[4]), (8, 24, fol[5]), (8, 25, fol[3]), (7, 26, fol[0]),
        (11, 22, grn[2]), (12, 23, fol[4]), (12, 24, grn[3]), (13, 25, fol[5]), (13, 26, fol[2]), (13, 27, fol[0]),
    ]:
        c.px(ix, iy, ic)

    # T3-2 (x=18..24): White Ceramic Pot + Glowing Turquoise Mint
    c.rect(18, 19, 23, 22, cwh[1])
    c.rect(19, 20, 22, 22, whi[5])
    c.hline(18, 23, 19, whi[6])
    for mx, my, mc in [
        (18, 17, tel[4]), (19, 16, tel[5]), (20, 17, grn[4]), (21, 16, tel[5]), (22, 17, tel[3]), (20, 18, tel[3]),
    ]:
        c.px(mx, my, mc)

    # T3-3 (x=26..32): Clay Pot + Golden Chamomile Daisies
    draw_clay_pot_34(c, 29, 19, 3, 3)
    for dx, dy, dc in [
        (27, 17, whi[6]), (28, 17, yel[5]), (29, 18, fol[4]), (30, 16, whi[6]), (31, 17, yel[4]), (28, 18, fol[3]),
    ]:
        c.px(dx, dy, dc)

    # T3-4 (x=35..42): Clay Pot + Trailing Ivy & Crimson Blooms over right corner
    draw_clay_pot_34(c, 38, 19, 3, 3)
    for rx, ry, rc in [
        (36, 17, fol[5]), (37, 16, red[5]), (38, 17, fol[4]), (39, 16, fol[5]), (40, 17, red[4]),
        (39, 22, fol[3]), (40, 23, fol[5]), (40, 24, fol[3]), (41, 25, red[4]), (41, 26, fol[1]),
    ]:
        c.px(rx, ry, rc)

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-hrb-water-can (2x2 = 32x32, Class A)
# Low wooden garden bench holding gleaming copper watering cans, pruning
# shears, and clay pots.
# ---------------------------------------------------------------------------
def make_water_can_bench() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    cre = R["cream"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    grn = R["green"]
    tel = R["teal"]
    gls = R["glass"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.0, 29.0, 13.0, 2.0, asp[0])

    # --- Under-Bench Storage: Lower Stretcher + Coiled Green Garden Hose + Small Clay Pot ---
    # Rear legs peeking behind
    for rx0 in (6, 23):
        c.rect(rx0, 21, rx0 + 1, 27, dkw[0])
    # Wooden lower rail (x=5..26, y=25..26)
    c.rect(5, 25, 26, 26, dkw[1])
    c.hline(6, 25, 25, wod[3])

    # Coiled green garden hose tucked under left-center of bench (x=7..17, y=22..28)
    c.ellipse(12.0, 25.2, 5.0, 2.8, grn[0])
    c.ellipse(12.0, 25.0, 4.0, 2.0, grn[2])
    c.ellipse(12.0, 24.8, 2.8, 1.3, grn[3])
    c.ellipse(12.0, 25.0, 1.5, 0.8, dkw[0])  # center hole of hose coil
    c.px(9, 24, grn[4])
    c.px(10, 23, grn[4])
    c.px(14, 24, tel[3])
    # Brass hose nozzle sticking out at front-right of coil
    c.px(16, 26, yel[4])
    c.px(17, 26, yel[5])

    # Small spare clay pot under right side of bench (x=19..24, y=22..27)
    draw_clay_pot_34(c, 21, 22, 2, 5)

    # --- Low Greenhouse Wooden Bench (x=2..29, y=15..29) ---
    # Front sturdy oak legs (x=3..5 and x=26..28, y=20..29)
    for lx0 in (3, 26):
        c.rect(lx0, 20, lx0 + 2, 29, dkw[0])
        c.vline(lx0 + 1, 21, 28, ced[4])
        c.px(lx0 + 1, 28, mos[2])

    # 3/4 Slatted Wooden Bench Top (x=2..29, y=15..21 -> 6px deep visible plank top!)
    c.rect(2, 15, 29, 21, dkw[0])
    c.rect(3, 16, 28, 19, ced[3])
    c.hline(3, 28, 16, wod[3])
    c.hline(3, 28, 17, dkw[2])  # center plank gap
    c.hline(3, 28, 18, ced[4])
    c.hline(3, 28, 19, ced[5])  # sunlit front plank edge
    c.hline(3, 28, 20, wod[2])  # front apron

    # --- Gleaming Hammered Copper Watering Can on Left (x=2..16, y=4..17) ---
    # Arched tubular copper top/back handle (x=9..16, y=4..13)
    handle_pts = [
        (9, 7), (9, 5), (10, 4), (11, 4), (12, 4), (13, 5),
        (14, 6), (15, 8), (15, 10), (15, 12), (14, 13),
    ]
    for hx, hy in handle_pts:
        c.rect(hx, hy, hx + 1, hy + 1, cha[0])
    for hx, hy in handle_pts:
        c.px(hx, hy, yel[4] if hy <= 6 else org[3])
    c.px(11, 4, cre[6])

    # Long angled copper spout rising to upper-left + flared brass sprinkler rose (x=2..8, y=6..15)
    for step in range(6):
        sx = 8 - step
        sy = 14 - step
        c.rect(sx, sy, sx + 1, sy + 1, cha[0])
        c.px(sx, sy, org[4])
        c.px(sx + 1, sy, cha[4])
    # Flared round perforated brass rose head at tip (x=1..4, y=6..9)
    c.rect(1, 6, 4, 9, cha[0])
    c.rect(2, 7, 3, 8, yel[4])
    c.px(1, 7, yel[5])
    c.px(2, 6, yel[5])
    c.px(1, 8, gls[5])  # tiny water droplet on brass rose!

    # Cylindrical Copper Can Body (x=7..14, y=8..17)
    c.rect(7, 8, 14, 17, cha[0])
    # 3/4 Top Rim: half-hooded copper splash shield on right + dark water opening on left
    c.hline(8, 13, 8, org[4])
    c.hline(8, 10, 9, gls[2])   # visible water inside opening
    c.px(9, 9, gls[5])          # water glint
    c.hline(11, 13, 9, org[5])  # copper hood
    c.hline(8, 13, 10, yel[5])  # bright front rim lip
    # Gleaming cylindrical copper shading (y=11..16)
    for cy in range(11, 17):
        c.px(8, cy, org[4])
        c.px(9, cy, org[5])     # bright vertical specular band
        c.px(10, cy, org[3])
        c.px(11, cy, cha[4])
        c.px(12, cy, cha[3])
        c.px(13, cy, cha[2])
    c.vline(9, 11, 14, cre[6])  # hot metallic highlight!
    c.hline(8, 13, 13, yel[4])  # embossed brass belly rib

    # --- Smaller Copper Misting Jug in Center (x=16..21, y=10..17) ---
    c.rect(16, 12, 21, 17, cha[0])
    c.rect(17, 13, 20, 16, org[3])
    c.vline(17, 13, 16, org[5])
    c.px(17, 13, cre[6])
    c.vline(20, 13, 16, cha[2])
    # Brass pump plunger & mist nozzle on top (y=10..12)
    c.rect(18, 10, 19, 12, yel[4])
    c.px(17, 11, yel[5])

    # --- Steel Pruning Shears Lying Angled on Front Plank (x=13..20, y=17..19) ---
    c.px(13, 18, stl[6])
    c.px(14, 18, stl[5])
    c.px(15, 17, stl[6])
    c.px(15, 18, kur[2])  # pivot screw
    c.hline(16, 19, 17, red[4])
    c.hline(17, 20, 19, red[3])

    # --- Stacked Nested Terracotta Pots at Right of Bench (x=22..28, y=9..17) ---
    draw_clay_pot_34(c, 25, 12, 3, 5)
    # Second nested pot rim sticking up out of the bottom pot!
    c.hline(23, 27, 9, R["brick"][2])
    c.hline(23, 27, 10, R["soil"][0])
    c.hline(22, 28, 11, R["brick"][6])
    c.px(22, 11, R["brick"][1])
    c.px(28, 11, R["brick"][1])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-hrb-devil-sn (2x3 = 32x48, Class A)
# Tall dark-iron trellis cage entangled with thick writhing dark-emerald
# creeping vines.
# ---------------------------------------------------------------------------
def make_devil_snare_cage() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    yel = R["yellow"]
    org = R["orange"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.0, 45.0, 11.5, 2.0, asp[0])

    # --- Heavy Riveted Stone & Iron Containment Base (x=5..26, y=34..45) ---
    # 3/4 Chamfered Stone Rim & Soil Basin (y=34..38)
    c.hline(7, 24, 34, stn[1])
    c.hline(6, 25, 35, kur[0])
    c.rect(5, 36, 26, 44, kur[0])
    c.hline(7, 24, 35, stn[5])
    c.rect(7, 36, 24, 37, sol[0])  # dark damp soil bed
    c.hline(9, 16, 36, sol[2])
    c.hline(6, 25, 38, stn[6])     # crisp front stone rim lip

    # Stone front wall with wrought-iron corner straps & brass hazard plaque (y=39..44)
    c.rect(6, 39, 25, 43, stn[3])
    c.vline(6, 39, 43, stn[4])
    c.vline(25, 39, 43, stn[1])
    # Riveted dark-iron corner straps
    for ix0 in (6, 23):
        c.rect(ix0, 38, ix0 + 2, 44, kur[1])
        c.vline(ix0 + 1, 39, 43, kur[3])
        c.px(ix0 + 1, 40, stl[4])
        c.px(ix0 + 1, 42, stl[4])
    # Brass warning plaque centered on base (x=13..18, y=40..42)
    c.rect(13, 40, 18, 42, org[1])
    c.hline(14, 17, 41, yel[4])
    c.px(14, 41, yel[5])
    # Mossy base touches
    c.px(9, 43, mos[2])
    c.px(10, 43, mos[3])
    c.px(21, 43, mos[2])

    # --- Rear Iron Cage Bars & Rear 3/4 Hoop Arcs (drawn BEFORE core vine mass) ---
    for rbx in (9, 16, 22):
        c.vline(rbx, 9, 36, kur[1])
    for hy in (8, 18, 27):
        c.hline(8, 23, hy, kur[2])

    # --- Dense Coiling Dark-Emerald Devil's Snare Core Inside Cage (x=8..23, y=9..36) ---
    # Build overlapping serpentine 3D vine coils winding upward
    coil_centers = [
        (15, 34, 6.0, 2.5),
        (13, 31, 5.2, 2.4),
        (17, 28, 5.4, 2.4),
        (13, 25, 5.2, 2.4),
        (17, 22, 5.0, 2.3),
        (14, 19, 4.8, 2.2),
        (17, 16, 4.5, 2.2),
        (14, 13, 4.2, 2.0),
        (16, 10, 3.4, 1.8),
    ]
    for vcx, vcy, vrx, vry in coil_centers:
        c.ellipse(vcx, vcy, vrx, vry, fol[0])
        c.ellipse(vcx - 0.4, vcy - 0.3, vrx - 0.9, vry - 0.7, grn[1])
        c.ellipse(vcx - 1.0, vcy - 0.6, vrx - 2.0, vry - 1.1, grn[2])
        c.px(int(vcx - vrx * 0.4), int(vcy - 1), fol[4])
        c.px(int(vcx + vrx * 0.4), int(vcy), tel[1])

    # --- Front Dark-Iron Trellis Dome, Finial & Vertical Containment Bars ---
    # Gothic wrought-iron finial spike & arched crown (y=1..9)
    c.vline(15, 2, 5, kur[0])
    c.vline(16, 3, 5, stl[3])
    c.px(15, 1, kur[2])
    c.px(15, 3, stl[5])
    c.rect(14, 4, 17, 5, kur[1])
    c.px(14, 4, stl[4])
    # Arched dome ribs descending to upper 3/4 hoop at y=9..11
    c.line(14, 5, 7, 9, kur[0])
    c.line(15, 5, 8, 9, stl[3])
    c.line(17, 5, 24, 9, kur[0])
    c.line(16, 5, 23, 9, kur[3])
    c.line(15, 5, 12, 10, stl[2])
    c.line(16, 5, 19, 10, kur[2])

    # Vertical front iron bars (x=7, 12, 19, 24 from y=9..36)
    for fbx, hi_col in ((7, stl[4]), (12, stl[3]), (19, kur[3]), (24, kur[2])):
        c.vline(fbx, 9, 36, kur[0])
        if fbx in (7, 12):
            c.vline(fbx + 1, 10, 35, hi_col)
        else:
            c.vline(fbx - 1, 10, 35, hi_col)

    # Front curved 3/4 iron hoop bands (dipping 1px in center for cylindrical 3/4 read!)
    for hy in (10, 19, 28):
        c.hline(7, 24, hy, kur[0])
        c.hline(10, 21, hy + 1, kur[1])
        c.hline(8, 15, hy, stl[4])
        c.hline(11, 17, hy + 1, stl[3])

    # --- Escaping Writhing Vines Weaving OVER Front Bars & Out Into Air! ---
    # 1) Upper-left serpent tendril poking through bars (x=2..11, y=13..18)
    ul_tendril = [(11, 16), (9, 16), (7, 15), (5, 15), (3, 14), (2, 13), (3, 12), (4, 12)]
    for tx, ty in ul_tendril:
        c.rect(tx, ty, tx + 1, ty + 1, fol[0])
    for tx, ty in ul_tendril:
        c.px(tx, ty, grn[3])
    c.px(3, 12, fol[5])
    c.px(6, 15, fol[4])

    # 2) Upper-right curled tendril escaping cage (x=20..29, y=11..16)
    ur_tendril = [(20, 15), (22, 15), (24, 14), (26, 14), (28, 13), (28, 11), (27, 11)]
    for tx, ty in ur_tendril:
        c.rect(tx, ty, tx + 1, ty + 1, fol[0])
    for tx, ty in ur_tendril:
        c.px(tx, ty, tel[3] if tx > 24 else grn[2])
    c.px(27, 11, fol[5])

    # 3) Center-front thick vine coil wrapping OVER bar x=12..19 (y=21..25)
    for tx, ty in [(11, 24), (13, 23), (15, 23), (17, 22), (19, 22), (20, 21)]:
        c.rect(tx, ty, tx + 1, ty + 2, fol[0])
        c.px(tx, ty, grn[3])
        c.px(tx + 1, ty, fol[4])

    # 4) Mid-left gripping vine loop (x=3..8, y=24..29)
    ml_tendril = [(8, 26), (6, 26), (4, 27), (3, 28), (4, 29), (5, 29)]
    for tx, ty in ml_tendril:
        c.rect(tx, ty, tx + 1, ty + 1, fol[0])
        c.px(tx, ty, grn[2])
    c.px(4, 27, fol[4])

    # 5) Lower-right creeping vine slithering over cage & down stone base (x=21..29, y=31..40)
    lr_tendril = [(21, 32), (23, 33), (25, 34), (27, 35), (28, 37), (27, 39), (26, 40)]
    for tx, ty in lr_tendril:
        c.rect(tx, ty, tx + 1, ty + 1, fol[0])
        c.px(tx, ty, grn[2])
    c.px(25, 34, fol[4])
    c.px(27, 36, tel[3])

    # 6) Front lower tendril draping over front stone rim (x=9..12, y=35..41)
    for tx, ty in [(11, 36), (10, 37), (9, 39), (10, 41)]:
        c.rect(tx, ty, tx + 1, ty + 1, fol[0])
        c.px(tx, ty, grn[3])

    # Bioluminescent magical spore nodes glinting inside the dark coils
    for gx, gy, gc in [
        (13, 12, fol[6]), (17, 17, tel[5]), (14, 23, fol[6]),
        (18, 27, tel[4]), (12, 31, fol[5]), (16, 34, tel[4]),
    ]:
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-hrb-seed-cab (2x2 = 32x32, Class A)
# Weathered oak botanical seed cabinet with tiny labeled drawers and dried
# seed pods.
# ---------------------------------------------------------------------------
def make_seed_cabinet() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cre = R["cream"]
    stw = R["straw"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    mos = R["moss"]
    fol = R["foliage"]
    tel = R["teal"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.0, 29.0, 12.5, 2.0, asp[0])

    # --- Weathered Oak Seed-Index Cabinet Body (x=3..28, y=6..29) ---
    # Bracketed corner feet at bottom (non-rectangular cutout arch at x=9..22, y=28..29)
    c.rect(4, 12, 27, 27, dkw[0])
    c.rect(4, 27, 8, 29, dkw[0])
    c.hline(5, 7, 28, wod[3])
    c.rect(23, 27, 27, 29, dkw[0])
    c.hline(24, 26, 28, dkw[2])
    c.px(8, 28, dkw[1])
    c.px(23, 28, dkw[1])

    # 3/4 Overhanging Oak Top Surface (x=3..28, y=6..11 -> 6px deep visible oak top!)
    c.rect(3, 6, 28, 11, dkw[0])
    c.rect(4, 7, 27, 10, ced[3])
    c.hline(4, 27, 7, wod[3])    # rear top edge
    c.hline(4, 27, 9, ced[4])    # wood plank grain
    c.hline(4, 27, 10, ced[5])   # bright sunlit front cornice lip
    c.hline(4, 27, 11, wod[2])   # molded cornice under-bevel
    c.hline(5, 26, 12, dkw[0])   # cornice overhang shadow

    # --- Botanical Props Resting on Top of Cabinet (y=2..9) ---
    # 1) Left: Corked Glass Specimen Jar of Golden Seeds (x=6..10, y=2..9)
    c.rect(6, 3, 10, 9, gls[1])
    c.hline(7, 9, 2, ced[4])     # cork stopper
    c.hline(7, 9, 3, wod[2])
    c.rect(7, 4, 9, 8, gls[3])
    c.rect(7, 6, 9, 8, yel[4])   # golden magical seeds inside jar
    c.px(7, 6, yel[5])
    c.px(8, 7, cha[5])
    c.vline(7, 4, 5, gls[6])     # crisp glass reflection

    # 2) Center: Dried Lotus/Poppy Seed Pods & Sage Bundle (x=12..19, y=4..9)
    c.line(12, 9, 17, 5, dkw[1])
    c.line(13, 9, 18, 6, mos[2])
    # Two bulbous dried seed pods on right ends of stems
    c.rect(16, 4, 18, 6, cha[2])
    c.px(17, 4, stw[4])
    c.px(16, 5, cha[5])
    c.rect(18, 6, 20, 8, cha[1])
    c.px(18, 6, stw[3])
    c.px(19, 7, cha[4])
    # Twine tie & green dried herb leaves
    c.px(14, 7, yel[4])
    c.px(13, 8, mos[4])
    c.px(15, 8, mos[3])

    # 3) Right: Cream Parchment Seed Packet (x=22..26, y=5..9)
    c.rect(22, 5, 26, 9, dkw[1])
    c.rect(23, 6, 25, 8, cre[5])
    c.px(23, 6, cre[6])
    c.px(24, 7, fol[3])  # tiny green botanical leaf stamp on packet

    # --- Front Elevation: 4x3 Grid of 12 Labeled Apothecary Seed Drawers (y=13..26) ---
    c.rect(5, 13, 26, 26, dkw[1])  # dark drawer frame grid
    col_xs = [(5, 9), (11, 15), (16, 20), (22, 26)]
    row_ys = [(13, 16), (18, 21), (23, 26)]

    for r_idx, (dy0, dy1) in enumerate(row_ys):
        for c_idx, (dx0, dx1) in enumerate(col_xs):
            # Drawer (row=1, col=2) is pulled half-open in 3/4 perspective!
            if r_idx == 1 and c_idx == 2:
                # Open dark cavity behind pulled drawer + colorful seed packets peeking inside
                c.rect(dx0, dy0, dx1, dy1, dkw[0])
                c.px(dx0 + 1, dy0, tel[4])
                c.px(dx0 + 2, dy0, red[4])
                c.px(dx0 + 3, dy0, stw[5])
                # Shifted-down/forward 3/4 pulled drawer box (y=19..22)
                c.rect(dx0, dy0 + 1, dx1, dy1 + 1, wod[3])
                c.hline(dx0, dx1, dy0 + 1, ced[5])     # sunlit drawer front top thickness
                c.rect(dx0 + 1, dy0 + 2, dx1 - 1, dy0 + 2, cre[6])  # bright label
                c.px(dx0 + 2, dy1 + 1, yel[5])         # brass pull knob
                c.hline(dx0, dx1, dy1 + 2, dkw[0])     # cast shadow onto lower drawer
            else:
                # Closed weathered oak drawer face
                base_w = wod[4] if c_idx < 2 else wod[3]
                c.rect(dx0, dy0, dx1, dy1, base_w)
                c.hline(dx0, dx1, dy0, ced[4] if c_idx < 3 else wod[4])
                c.vline(dx0, dy0, dy1, ced[4] if c_idx == 0 else base_w)
                c.hline(dx0, dx1, dy1, wod[2])
                # Tiny white/cream index label card + brass cup pull
                c.hline(dx0 + 1, dx1 - 1, dy0 + 1, cre[5] if c_idx < 3 else cre[4])
                c.px(dx0 + 2, dy0 + 2, yel[4])

    # Subtle damp greenhouse moss at lower-left foot
    c.px(5, 27, mos[2])
    c.px(6, 28, mos[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-hrb-rain-bar (2x2 = 32x32, Class A)
# Mossy iron-banded oak rain barrel brimming with clear water beside a wooden
# dipper.
# ---------------------------------------------------------------------------
def make_rain_barrel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    yel = R["yellow"]
    org = R["orange"]
    stn = R["stone"]
    brk = R["brick"]
    mos = R["moss"]
    fol = R["foliage"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow under barrel & side splash bucket
    c.ellipse(14.0, 29.0, 10.0, 2.0, asp[0])
    c.ellipse(25.5, 29.0, 4.5, 1.6, asp[0])

    # Mossy stone footing blocks under barrel base (y=27..29)
    c.rect(5, 27, 9, 29, stn[0])
    c.hline(6, 8, 28, stn[4])
    c.rect(16, 27, 20, 29, stn[0])
    c.hline(17, 19, 28, stn[3])

    # --- Coopered Oak Rain Barrel Body (x=3..22, y=4..28) ---
    # Curved barrel stave profile (bulging belly at y=10..22, tapered top & bottom)
    for y in range(8, 28):
        if y in (8, 9, 26, 27):
            lx, rx = 5, 20
        elif y in (10, 24, 25):
            lx, rx = 4, 21
        else:
            lx, rx = 3, 22

        c.px(lx, y, dkw[0])
        c.px(rx, y, dkw[0])
        for x in range(lx + 1, rx):
            # Cylindrical top-left lighting across vertical oak staves
            if x <= lx + 3:
                col = ced[4]
            elif x <= lx + 7:
                col = wod[4]
            elif x <= lx + 12:
                col = wod[3]
            elif x <= rx - 3:
                col = wod[2]
            else:
                col = dkw[2]
            # Vertical coopered stave grooves
            if x in (7, 11, 15, 19):
                col = dkw[1] if x >= 15 else wod[2]
            elif x in (8, 12):
                col = ced[5] if y < 18 else ced[4]
            c.px(x, y, col)
    c.hline(6, 19, 28, dkw[0])

    # Curved 3/4 Wrought-Iron Barrel Hoops (dipping 1px in center for cylinder depth!)
    for hy in (13, 21):
        lx = 3
        rx = 22
        for x in range(lx, rx + 1):
            dip = 1 if 7 <= x <= 18 else 0
            yy = hy + dip
            c.px(x, yy, kur[0])
            c.px(x, yy + 1, kur[1])
            if lx + 1 <= x <= lx + 5:
                c.px(x, yy, stl[4])
            elif lx + 6 <= x <= lx + 11:
                c.px(x, yy, kur[3])
        # Iron hoop rivets
        c.px(9, hy + 1, stl[5])
        c.px(16, hy + 1, stl[3])

    # 3/4 Elliptical Open Barrel Top Brimming with Clear Rainwater (x=4..21, y=4..10)
    c.ellipse(12.5, 7.2, 8.6, 3.4, dkw[0])
    c.ellipse(12.5, 7.2, 7.6, 2.6, ced[4])   # sunlit oak stave rim
    c.ellipse(12.5, 7.3, 6.6, 2.0, gls[2])   # deep clear rainwater surface
    c.ellipse(12.2, 7.1, 5.0, 1.4, tel[3])   # mid-cyan water glow
    # Concentric water ripple highlights & floating tiny green leaf
    c.hline(9, 14, 6, gls[5])
    c.hline(10, 12, 7, whi[6])
    c.px(15, 8, gls[5])
    c.px(16, 7, fol[4])  # tiny floating greenhouse leaf on water surface!
    # Front sunlit oak rim highlight arc
    c.hline(7, 17, 10, ced[5])
    c.hline(9, 14, 10, ced[6])

    # Damp emerald moss creeping up lower oak staves + brass tap spigot on front-left
    for mx, my, mc in [
        (5, 25, mos[2]), (6, 24, mos[3]), (6, 26, mos[4]), (7, 25, fol[2]), (7, 27, mos[3]),
        (13, 26, mos[2]), (14, 27, mos[3]), (15, 26, mos[2]), (18, 25, mos[2]), (19, 26, mos[1]),
    ]:
        c.px(mx, my, mc)
    # Brass spigot tap (x=9..11, y=23..25)
    c.rect(9, 23, 11, 24, org[2])
    c.px(10, 22, yel[5])  # T-valve handle
    c.px(9, 23, yel[4])
    c.px(9, 25, gls[5])   # glistening water drop

    # --- Small Clay Catch Pot / Bucket at Bottom-Right (x=22..29, y=21..29) ---
    draw_clay_pot_34(c, 25, 21, 4, 7)
    # Brimming water inside small side pot too!
    c.hline(23, 27, 22, gls[3])
    c.px(24, 22, gls[6])
    c.px(22, 27, mos[3])
    c.px(23, 28, mos[2])

    # --- Long-Handled Wooden Dipper Ladle Hooked on Right Rim of Barrel (x=20..28, y=6..20) ---
    # Curved wooden hook over right rim (x=19..22, y=6..8)
    c.px(19, 7, dkw[1])
    c.px(20, 6, ced[5])
    c.px(21, 6, ced[4])
    c.px(22, 7, dkw[0])
    # Diagonal wooden dipper handle descending right (y=8..16)
    for step in range(9):
        hx = 21 + (step // 2)
        hy = 8 + step
        c.px(hx, hy, dkw[0])
        c.px(hx + 1, hy, ced[5] if step < 5 else ced[4])
        c.px(hx + 2, hy, dkw[1])
    # Hollowed round wooden ladle scoop bowl (x=23..28, y=16..20) filled with clear water!
    c.ellipse(25.5, 18.0, 2.8, 2.1, dkw[0])
    c.ellipse(25.5, 17.8, 2.0, 1.4, ced[4])
    c.hline(25, 26, 17, gls[4])
    c.px(25, 17, whi[6])
    c.px(25, 20, gls[5])  # water drop falling into catch pot below!

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-hrb-dirt-dc (2x1 = 32x16, Class C, decal=True)
# Walkable greenhouse floor decal of spilled dark potting soil and broken
# terracotta shards.
# ---------------------------------------------------------------------------
def make_spilled_dirt_decal() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    sol = R["soil"]
    ear = R["earth"]
    brk = R["brick"]
    aka = R["aka"]
    cre = R["cream"]
    stw = R["straw"]
    fol = R["foliage"]
    mos = R["moss"]

    # Flat walkable ground scatter (transparent outer margin, soft organic spilled fan)
    c.ellipse(15.0, 8.5, 9.5, 4.2, sol[1])
    c.ellipse(11.0, 8.0, 6.2, 3.5, sol[0])
    c.ellipse(20.5, 9.0, 5.8, 3.0, ear[0])
    c.ellipse(16.0, 8.2, 6.5, 2.6, sol[2])

    # Feathered stray soil clods & peat crumbs around outer perimeter (organic irregular edge)
    clods = [
        (3, 8, sol[2]), (4, 9, sol[1]), (6, 12, ear[1]), (7, 12, sol[1]),
        (12, 3, sol[2]), (13, 3, ear[1]), (18, 4, sol[2]), (19, 4, ear[2]),
        (25, 6, ear[1]), (26, 7, sol[2]), (27, 9, sol[1]), (28, 10, ear[1]),
        (23, 12, sol[1]), (24, 12, ear[0]), (15, 13, sol[1]), (16, 13, ear[1]),
        (29, 8, sol[2]), (2, 6, ear[1]),
    ]
    for cx_d, cy_d, col_d in clods:
        c.px(cx_d, cy_d, col_d)

    # Rich potting soil texture & tiny pale perlite granules
    for px_s, py_s, pc_s in [
        (13, 7, sol[3]), (14, 8, ear[2]), (17, 9, sol[3]), (15, 10, sol[0]),
        (12, 10, cre[3]), (18, 7, cre[4]), (21, 8, sol[2]), (10, 11, sol[2]),
    ]:
        c.px(px_s, py_s, pc_s)

    # Small uprooted green herb sprig & pale rootlets lying flat on spilled soil (x=13..19, y=5..9)
    c.px(13, 8, stw[3])
    c.px(14, 7, stw[4])
    c.px(15, 7, mos[3])
    c.px(16, 6, fol[4])
    c.px(17, 6, fol[5])
    c.px(16, 8, fol[3])
    c.px(17, 8, mos[4])

    # --- Broken Terracotta Pot Shards Lying Flat on Floor ---
    # 1) Large cracked curved half-rim shard on left (x=4..11, y=4..11)
    shard1 = [
        (6, 4, brk[2]), (7, 4, brk[4]), (8, 4, aka[5]), (9, 4, brk[2]),
        (5, 5, brk[1]), (6, 5, aka[6]), (7, 5, brk[5]), (8, 5, sol[0]), (9, 5, sol[1]),
        (4, 6, brk[1]), (5, 6, aka[5]), (6, 6, brk[4]), (7, 6, sol[0]),
        (4, 7, brk[1]), (5, 7, brk[5]), (6, 7, brk[3]), (7, 7, aka[6]),  # jagged fracture edge
        (4, 8, brk[1]), (5, 8, brk[4]), (6, 8, brk[3]), (7, 8, sol[0]),
        (5, 9, brk[1]), (6, 9, brk[4]), (7, 9, aka[5]), (8, 9, brk[2]),
        (6, 10, brk[1]), (7, 10, brk[3]), (8, 10, aka[6]), (9, 10, brk[1]),
    ]
    for sx, sy, sc in shard1:
        c.px(sx, sy, sc)

    # 2) Medium jagged triangular clay shard at lower-right (x=19..24, y=8..12)
    shard2 = [
        (20, 8, aka[6]), (21, 8, aka[5]),
        (19, 9, brk[2]), (20, 9, brk[5]), (21, 9, brk[4]), (22, 9, aka[5]),
        (19, 10, brk[1]), (20, 10, brk[4]), (21, 10, brk[3]), (22, 10, brk[4]), (23, 10, brk[2]),
        (20, 11, brk[1]), (21, 11, brk[2]), (22, 11, brk[1]),
    ]
    for sx, sy, sc in shard2:
        c.px(sx, sy, sc)

    # 3) Small terracotta rim chip at upper-right (x=22..25, y=4..6)
    for sx, sy, sc in [
        (23, 4, aka[5]), (24, 4, brk[4]),
        (22, 5, brk[2]), (23, 5, brk[4]), (24, 5, brk[3]), (25, 5, brk[1]),
        (23, 6, brk[1]), (24, 6, brk[1]),
    ]:
        c.px(sx, sy, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-hrb-mandrake", 3, 2, "Class A", make_mandrake_table),
    ("wz-w03-hrb-venom-pl", 2, 2, "Class A", make_venom_plant),
    ("wz-w03-hrb-glow-lily", 2, 2, "Class A", make_glow_lily),
    ("wz-w03-hrb-soil-bin", 3, 2, "Class A", make_soil_bin),
    ("wz-w03-hrb-tier-rack", 3, 2, "Class A", make_tier_rack),
    ("wz-w03-hrb-water-can", 2, 2, "Class A", make_water_can_bench),
    ("wz-w03-hrb-devil-sn", 2, 3, "Class A", make_devil_snare_cage),
    ("wz-w03-hrb-seed-cab", 2, 2, "Class A", make_seed_cabinet),
    ("wz-w03-hrb-rain-bar", 2, 2, "Class A", make_rain_barrel),
    ("wz-w03-hrb-dirt-dc", 2, 1, "Class C (decal)", make_spilled_dirt_decal),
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
        "W03 Herbology Greenhouse, Forest & Grounds - Batch w03_b01 Herbology Pots, Magical Plants & Racks (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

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
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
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
