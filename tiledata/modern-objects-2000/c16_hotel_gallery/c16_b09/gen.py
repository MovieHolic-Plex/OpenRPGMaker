#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c16_b09
루프탑 풀·리조트·고급 스파 라운지 10종 (Rooftop Pool, Resort & Luxury Spa Lounge)

Blank-slate 1-Pass object-gen-v2 pixel art generator.
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} (av=0)
- Zero pure black #000000 pixels (0px)
- Strict Form-Class A/B/C 3/4 orthographic physical depth
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.pix[x, y][3] == 0:
            self.pix[x, y] = col

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, col)

    def box_outline(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, col)
        self.hline(x1, x2, y2, col)
        self.vline(x1, y1, y2, col)
        self.vline(x2, y1, y2, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x_min = int(math.floor(cx - rx_out - 1))
        x_max = int(math.ceil(cx + rx_out + 1))
        y_min = int(math.floor(cy - ry_out - 1))
        y_max = int(math.ceil(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx_o = (x - cx) / max(rx_out, 0.001)
                ny_o = (y - cy) / max(ry_out, 0.001)
                nx_i = (x - cx) / max(rx_in, 0.001)
                ny_i = (y - cy) / max(ry_in, 0.001)
                if nx_o * nx_o + ny_o * ny_o <= 1.0 and nx_i * nx_i + ny_i * ny_i >= 1.0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c16-cabana-daybed (4x3 = 64x48, Class C)
#    Luxury poolside four-poster teak cabana draped with breezy white curtains
#    shading a plush cushioned resort daybed
# ---------------------------------------------------------------------------
def gen_cabana_daybed() -> Image.Image:
    c = Canvas(64, 48)
    wood = P["wood"]
    cedar = P["cedar"]
    white = P["white"]
    cool = P["coolwhite"]
    cream = P["cream"]
    teal = P["teal"]
    navy = P["navy"]
    yel = P["yellow"]
    ora = P["orange"]
    shd = P["pavement"][0]

    # Ground contact shadow (bottom-right offset, binary alpha)
    c.rect(7, 44, 60, 46, shd)
    c.rect(9, 34, 57, 45, shd)

    # --- Rear teak posts (recessed higher & darker for Class C 3/4 depth) ---
    for px in (9, 53):
        c.rect(px, 12, px + 2, 35, wood[1])
        c.vline(px + 1, 12, 34, wood[3])
        c.vline(px, 12, 35, wood[0])

    # Rear sheer curtains hanging behind daybed (continuous airy backdrop, no holes)
    for x in range(12, 52):
        fold = white[3] if (x % 3 == 0) else (cool[3] if x % 3 == 1 else white[4])
        c.vline(x, 13, 24, fold)
    # Teak slatted headboard behind pillows (x=13..50, y=16..24)
    c.rect(13, 16, 50, 24, wood[2])
    c.hline(13, 50, 16, cedar[5])
    for y in (18, 20, 22):
        c.hline(14, 49, y, cedar[3])

    # --- 3/4 Overhead Four-Poster Slatted Canopy & Sheer Roof Drape (y=2..13) ---
    # Outer strictly rectangular parallel roof frame (NO trapezoid)
    c.rect(4, 2, 59, 13, wood[1])
    c.box_outline(4, 2, 59, 13, wood[0])
    # Top 3/4 horizontal sunlit linen canopy plane (y=4..9, 8px total roof top depth y=3..10!)
    c.rect(7, 4, 56, 9, white[6])
    for y in (5, 8):
        c.hline(7, 56, y, cream[5])
    c.hline(7, 56, 9, cream[4])
    # Subtle teak purlin slats visible through/across sheer roof fabric
    for rx in (15, 23, 31, 39, 47):
        c.vline(rx, 4, 9, cedar[5])
        c.set(rx, 4, cedar[4])
    # Left & right top side beams (strictly vertical!)
    c.rect(5, 3, 6, 10, cedar[5])
    c.rect(57, 3, 58, 10, cedar[3])
    # Rear top teak perimeter beam
    c.hline(5, 58, 3, cedar[5])
    c.hline(7, 56, 4, cedar[4])
    # Front fascia lintel beam (1px bright edge + 2px front beam + 1px eave shadow)
    c.hline(4, 59, 10, cedar[6])
    c.set(4, 10, wood[0])
    c.set(59, 10, wood[0])
    c.hline(5, 58, 11, cedar[4])
    c.hline(5, 58, 12, wood[2])
    c.hline(4, 59, 13, wood[0])
    # Soft continuous white linen valance trim just under front beam
    c.hline(7, 56, 14, white[5])
    for x in range(7, 57):
        if x % 4 in (1, 2):
            c.set(x, 15, cool[3])

    # --- Plush Double Resort Daybed inside Cabana (x=10..53, y=19..42) ---
    # Backrest bolster & 4 resort pillows (y=19..25)
    c.rect(12, 19, 51, 25, white[2])
    # Two large crisp white pillows
    for px1, px2 in ((14, 29), (34, 49)):
        c.rect(px1, 19, px2, 24, white[5])
        c.hline(px1 + 1, px2 - 1, 19, white[6])
        c.hline(px1, px2, 24, cool[3])
        c.box_outline(px1, 18, px2, 24, cool[1])
    # Two turquoise/navy resort striped accent cushions in front of pillows
    for ax1, ax2 in ((18, 26), (37, 45)):
        c.rect(ax1, 21, ax2, 25, teal[3])
        c.hline(ax1 + 1, ax2 - 1, 21, teal[5])
        c.hline(ax1 + 1, ax2 - 1, 23, white[6])
        c.hline(ax1 + 1, ax2 - 1, 25, navy[2])

    # Deep 3/4 Horizontal Daybed Mattress Top Surface (y=25..34, 10px deep!)
    c.rect(10, 25, 53, 34, white[5])
    c.hline(11, 52, 25, cool[3])
    c.rect(11, 26, 52, 33, white[6])
    # Subtle tufted resort mattress quilting seams
    for qx in (21, 32, 43):
        c.vline(qx, 26, 33, white[4])
    c.hline(11, 52, 30, white[4])
    for qx in (21, 32, 43):
        c.set(qx, 30, cool[2])

    # Folded turquoise-teal spa throw runner draped across right side of daybed
    c.rect(38, 27, 50, 34, teal[3])
    c.vline(38, 27, 34, teal[1])
    c.vline(39, 27, 34, teal[5])
    c.hline(40, 49, 29, white[5])
    c.hline(40, 49, 32, teal[4])
    # Draped front overhang of throw blanket
    c.rect(38, 35, 50, 37, teal[2])
    c.hline(39, 49, 35, teal[4])

    # Small round teak cocktail tray on daybed left-center (x=22..31, y=28..32)
    c.rect(22, 29, 31, 32, cedar[3])
    c.hline(23, 30, 28, cedar[5])
    c.hline(22, 31, 32, wood[1])
    # Two tropical drinks on tray
    c.rect(24, 26, 25, 29, ora[4])
    c.set(24, 25, white[6])
    c.rect(28, 26, 29, 29, teal[4])
    c.set(29, 25, P["pink"][4])

    # Mattress front vertical border (y=35..37)
    c.hline(10, 37, 34, white[6])  # crisp 1px front mattress highlight edge
    c.rect(10, 35, 37, 37, white[3])
    c.hline(10, 37, 37, cool[1])
    c.rect(51, 35, 53, 37, white[3])
    c.vline(10, 25, 37, cool[1])
    c.vline(53, 25, 37, cool[1])

    # Low Slatted Teak Daybed Platform Frame & Feet (y=38..43)
    c.hline(9, 54, 38, cedar[5])
    c.rect(9, 39, 54, 40, cedar[3])
    for sx in range(11, 53, 4):
        c.set(sx, 39, wood[2])
    c.hline(9, 54, 41, wood[1])
    # Short recessed teak legs
    for lx in (11, 30, 50):
        c.rect(lx, 42, lx + 2, 44, wood[2])
        c.vline(lx, 42, 44, cedar[4])

    # --- Front Corner Teak Posts & Breezy Tied-Back White Linen Curtains ---
    # Left & Right front teak posts (x=5..7 and x=56..58, y=13..44)
    for px, is_left in ((5, True), (56, False)):
        c.rect(px, 13, px + 2, 44, cedar[4] if is_left else cedar[3])
        c.vline(px, 13, 44, wood[0])
        c.vline(px + 1, 13, 44, cedar[5] if is_left else cedar[4])
        c.vline(px + 2, 13, 44, wood[1])
        # Post base shoe
        c.rect(px - 1, 43, px + 3, 44, wood[1])
        c.hline(px, px + 2, 43, cedar[4])

    # Left breezy white curtain swagged & tied to left front post
    for y in range(14, 43):
        # Tapered hourglass curtain gather at y=28
        dist = abs(y - 28)
        w_in = 8 if y < 20 else max(4, min(8, 4 + dist // 3))
        x_start = 6
        x_end = 6 + w_in
        for x in range(x_start, x_end + 1):
            rel = x - x_start
            if rel == 0:
                col = cool[2]
            elif rel in (1, 4, 7):
                col = white[6]
            elif rel in (2, 5):
                col = white[5]
            else:
                col = cool[3]
            c.set(x, y, col)
        c.set(x_end + 1, y, cool[1])
    # Gold rope tieback knot on left curtain
    c.hline(5, 11, 28, yel[4])
    c.hline(5, 11, 29, yel[2])
    c.set(9, 30, yel[4])
    c.set(9, 31, yel[3])

    # Right breezy white curtain swagged & tied to right front post
    for y in range(14, 43):
        dist = abs(y - 28)
        w_in = 8 if y < 20 else max(4, min(8, 4 + dist // 3))
        x_end = 57
        x_start = 57 - w_in
        for x in range(x_start, x_end + 1):
            rel = x_end - x
            if rel == 0:
                col = cool[1]
            elif rel in (1, 4, 7):
                col = white[4]
            elif rel in (2, 5):
                col = white[6]
            else:
                col = cool[3]
            c.set(x, y, col)
        c.set(x_start - 1, y, cool[1])
    # Gold rope tieback knot on right curtain
    c.hline(52, 58, 28, yel[4])
    c.hline(52, 58, 29, yel[2])
    c.set(54, 30, yel[4])
    c.set(54, 31, yel[3])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c16-pool-sunbed-pair (3x3 = 48x48, Class C)
#    Two white-cushioned teak poolside loungers with rolled mint resort towels
#    flanking a crisp cream cantilever pool umbrella
# ---------------------------------------------------------------------------
def gen_pool_sunbed_pair() -> Image.Image:
    c = Canvas(48, 48)
    wood = P["wood"]
    cedar = P["cedar"]
    white = P["white"]
    cool = P["coolwhite"]
    cream = P["cream"]
    teal = P["teal"]
    yel = P["yellow"]
    ora = P["orange"]
    shd = P["pavement"][0]

    # Ground shadows under both sunbeds & central umbrella base
    c.rect(5, 43, 19, 45, shd)
    c.rect(20, 38, 29, 41, shd)
    c.rect(30, 43, 45, 45, shd)

    # --- Central Weighted Umbrella Base & Teak Drink Side-Table (x=20..27, y=28..40) ---
    # Weighted dark slate base (y=36..40)
    c.rect(20, 36, 27, 38, P["pavement"][2])
    c.hline(20, 27, 36, P["pavement"][4])
    c.rect(20, 39, 27, 40, P["pavement"][1])
    # Petite teak cocktail table around pole (y=28..35)
    c.rect(20, 28, 27, 30, cedar[5])
    c.hline(20, 27, 31, cedar[6])
    c.hline(20, 27, 32, wood[2])
    c.vline(21, 33, 36, wood[2])
    c.vline(26, 33, 36, wood[1])
    # Two tiny chilled cocktail glasses on side table
    c.rect(21, 26, 22, 28, ora[4])
    c.set(21, 25, white[6])
    c.rect(25, 26, 26, 28, teal[4])
    c.set(26, 25, white[6])

    # Bronze umbrella pole rising from center (x=23..24, y=18..36)
    c.vline(23, 18, 36, cedar[4])
    c.vline(24, 18, 36, wood[1])

    # --- Pair of Flanking White-Cushioned Teak Sunbeds (Left x=4..17, Right x=30..43) ---
    for sx in (4, 30):
        ex = sx + 13
        # Reclined cushioned backrest (y=19..26) - strictly vertical outer sides!
        c.rect(sx, 19, ex, 26, cool[1])
        c.rect(sx + 1, 20, ex - 1, 25, white[5])
        c.hline(sx + 1, ex - 1, 20, white[6])
        # Plush headrest bolster pillow (y=20..23)
        c.rect(sx + 2, 20, ex - 2, 23, cream[6])
        c.hline(sx + 2, ex - 2, 23, cream[3])
        # Backrest crease shadow at hinge (y=26)
        c.hline(sx + 1, ex - 1, 26, cool[2])

        # Deep 3/4 Horizontal Lounger Cushion Top Plane (y=27..37, 11px deep!)
        c.rect(sx, 27, ex, 37, cool[1])
        c.rect(sx + 1, 27, ex - 1, 36, white[6])
        # Mid-seat cushion seam
        c.hline(sx + 1, ex - 1, 31, white[4])
        # Shading gradient toward right edge
        c.vline(ex - 1, 27, 36, white[4])

        # Rolled Mint-Turquoise Resort Towel across lower cushion (y=33..36)
        c.rect(sx + 2, 33, ex - 2, 36, teal[3])
        c.hline(sx + 2, ex - 2, 33, teal[5])
        c.hline(sx + 2, ex - 2, 34, white[6])  # crisp white resort towel stripe
        c.hline(sx + 2, ex - 2, 36, teal[1])
        # Spiral towel roll end on right
        c.set(ex - 2, 34, teal[2])
        c.set(ex - 2, 35, white[5])

        # Cushion front 1px highlight edge + 2px front thickness (y=37..39)
        c.hline(sx + 1, ex - 1, 37, white[6])
        c.rect(sx + 1, 38, ex - 1, 39, cool[3])
        c.vline(sx, 27, 39, cool[1])
        c.vline(ex, 27, 39, cool[0])

        # Sleek Oiled Teak Slatted Frame & Recessed Legs (y=40..44)
        c.hline(sx, ex, 40, cedar[5])
        c.hline(sx, ex, 41, wood[2])
        # Front & rear leg depth offset
        c.rect(sx + 1, 42, sx + 2, 44, cedar[4])
        c.vline(sx + 2, 42, 44, wood[1])
        c.rect(ex - 2, 42, ex - 1, 44, cedar[3])
        c.vline(ex - 1, 42, 44, wood[1])

    # --- Large 3/4 Octagonal Cream Resort Umbrella Canopy Overhead (cx=23.5, cy=10.5, rx=19, ry=7.5) ---
    cx, cy, rx, ry = 23.5, 10.5, 19.0, 7.2
    for y in range(2, 20):
        for x in range(3, 45):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Octagonal-ellipse distance metric
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                ang = math.atan2(dy, dx)  # -pi..pi
                # 8 radial fabric panels lit from upper-left
                sector = int(((ang + math.pi) / (2 * math.pi)) * 8) % 8
                if d > 0.91:
                    col = cream[1]
                elif sector in (3, 4, 5):  # upper-left sunlit sectors
                    col = cream[6] if d < 0.72 else cream[5]
                elif sector in (2, 6):
                    col = cream[5] if d < 0.72 else cream[4]
                elif sector in (1, 7):
                    col = cream[4] if d < 0.72 else cream[3]
                else:  # lower-right shaded sector
                    col = cream[3]
                c.set(x, y, col)

    # Crisp radial rib seams from crown (24, 9) to canopy perimeter
    rib_pts = [(6, 10), (10, 5), (24, 3), (37, 5), (41, 10), (37, 15), (24, 17), (10, 15)]
    for rxp, ryp in rib_pts:
        c.line(24, 9, rxp, ryp, cream[2])

    # Front scalloped umbrella valance flap (y=16..19 across front arc)
    for x in range(8, 40):
        dx = (x - cx) / rx
        if abs(dx) <= 0.88:
            base_y = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.set(x, base_y, cream[5])
            c.set(x, base_y + 1, cream[3] if (x % 4 != 0) else cream[1])
            if x % 4 in (1, 2):
                c.set(x, base_y + 2, cream[1])

    # Brass top finial cap & wind-vent tier at umbrella crown
    c.ellipse_fill(23.5, 9.0, 4.5, 2.0, cream[6])
    c.ellipse_ring(23.5, 9.0, 4.8, 2.2, 3.8, 1.5, cream[2])
    c.rect(23, 7, 24, 8, yel[5])
    c.set(24, 8, yel[3])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c16-towel-hut-pool (2x2 = 32x32, Class A)
#    Teak-slat hotel poolside towel cabinet neatly stacked with crisp striped
#    white-and-navy pool towels and a bin for returns
# ---------------------------------------------------------------------------
def gen_towel_hut_pool() -> Image.Image:
    c = Canvas(32, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    white = P["white"]
    cool = P["coolwhite"]
    navy = P["navy"]
    yel = P["yellow"]
    teal = P["teal"]
    shd = P["pavement"][0]

    # Ground contact shadow
    c.rect(5, 29, 30, 30, shd)
    c.vline(29, 10, 29, shd)

    # --- Strict Class A Rectangular Cabinet Box (x=3..28, y=5..29) ---
    # 1. Deep 3/4 Slatted Teak Top Plane (y=5..11 -> 7px deep!)
    c.rect(3, 5, 28, 11, wood[0])
    c.rect(4, 6, 27, 10, cedar[4])
    for ty in (6, 8, 10):
        c.hline(4, 27, ty, cedar[5])
    c.hline(4, 27, 7, cedar[3])
    c.hline(4, 27, 9, cedar[3])
    # 1px Bright Front Edge (y=11) + 1px Under-Eave Shadow (y=12)
    c.hline(3, 28, 11, cedar[6])
    c.set(3, 11, wood[0])
    c.set(28, 11, wood[0])
    c.hline(3, 28, 12, wood[0])

    # Top props resting on the 3/4 top deck:
    # Left top: extra neatly folded stack of striped navy/white resort towels (x=6..13, y=4..8)
    c.hline(7, 14, 9, wood[2])  # 1px contact shadow on teak top deck
    c.rect(6, 4, 13, 8, cool[1])
    c.hline(7, 12, 4, white[6])
    c.hline(7, 12, 5, navy[3])
    c.hline(7, 12, 6, white[5])
    c.hline(7, 12, 7, navy[2])
    # Right top: spa sunscreen pump bottles & white plumeria flower tray (x=18..25, y=4..8)
    c.hline(19, 25, 9, wood[2])  # 1px contact shadow on teak top deck
    c.rect(18, 7, 25, 8, wood[1])
    c.hline(19, 24, 6, cedar[5])
    # Two amenity bottles
    c.rect(19, 3, 20, 6, white[6])
    c.set(19, 2, yel[4])
    c.rect(22, 4, 23, 6, teal[4])
    c.set(22, 3, white[6])

    # 2. Front Vertical Elevation (y=13..28), strictly vertical sides x=3 and x=28
    c.rect(3, 13, 28, 27, wood[1])
    c.vline(3, 5, 28, wood[0])
    c.vline(28, 5, 28, wood[0])
    # Outer vertical teak stiles & center divider post (x=16..17)
    c.vline(4, 13, 27, cedar[4])
    c.vline(16, 13, 27, cedar[4])
    c.vline(17, 13, 27, wood[2])
    c.vline(27, 13, 27, cedar[2])

    # Left Open Shelving Bay (x=5..15, y=13..26): 2 cubbies packed with striped navy/white towels
    c.rect(5, 13, 15, 19, wood[0])
    c.hline(5, 15, 20, cedar[4])  # middle shelf
    c.rect(5, 21, 15, 26, wood[0])

    # Upper shelf: two neat stacks of folded striped pool towels
    for sx1, sx2 in ((6, 10), (11, 14)):
        c.hline(sx1, sx2, 14, white[6])
        c.hline(sx1, sx2, 15, navy[3])
        c.hline(sx1, sx2, 16, white[5])
        c.hline(sx1, sx2, 17, navy[2])
        c.hline(sx1, sx2, 18, white[6])
        c.hline(sx1, sx2, 19, cool[3])

    # Lower shelf: 3 rolled spiral navy-and-white beach towels end-on
    for rx in (6, 9, 12):
        c.rect(rx, 22, rx + 2, 26, white[5])
        c.set(rx + 1, 22, white[6])
        c.set(rx + 1, 24, navy[3])
        c.set(rx, 23, navy[3])
        c.set(rx + 2, 25, navy[2])
        c.hline(rx, rx + 2, 26, cool[2])

    # Right Bay: Used Towel Return Bin with Drop Chute & Louvered Teak Door (x=18..26, y=13..26)
    c.rect(18, 13, 26, 26, cedar[3])
    # Recessed towel drop slot (x=19..25, y=14..17) with crumpled towel corner peeking
    c.rect(19, 14, 25, 17, wood[0])
    c.hline(19, 25, 18, cedar[5])  # bottom lip highlight of chute
    c.set(21, 16, white[5])
    c.set(22, 16, navy[3])
    c.set(22, 17, white[4])
    # Brass "RETURN" plaque (y=19..20)
    c.hline(20, 24, 19, yel[4])
    c.set(24, 19, yel[2])
    # Teak louver slats on lower return bin door (y=21..26)
    for ly in (21, 23, 25):
        c.hline(19, 25, ly, wood[1])
        c.hline(19, 25, ly + 1, cedar[4])

    # Bottom plinth & short teak feet (y=27..29)
    c.hline(4, 27, 27, cedar[4])
    c.hline(3, 28, 28, wood[0])
    c.rect(4, 28, 6, 29, wood[1])
    c.set(5, 28, cedar[3])
    c.rect(25, 28, 27, 29, wood[1])
    c.set(26, 28, cedar[2])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c16-pool-bar-tiki (4x2 = 64x32, Class A)
#    Resort outdoor marble-and-rattan poolside bar counter lined with tropical
#    cocktails, blender, fruit garnish bowls, and woven stools
# ---------------------------------------------------------------------------
def gen_pool_bar_tiki() -> Image.Image:
    c = Canvas(64, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    straw = P["straw"]
    white = P["white"]
    cream = P["cream"]
    stone = P["stone"]
    steel = P["steel"]
    glass = P["glass"]
    teal = P["teal"]
    ora = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    pink = P["pink"]
    grn = P["green"]
    shd = P["pavement"][0]

    # Ground contact shadow under counter & 3 stools
    c.rect(6, 26, 61, 28, shd)
    for scx in (16, 32, 48):
        c.rect(scx - 4, 29, scx + 5, 30, shd)

    # --- Strict Class A Marble-and-Rattan Resort Bar Counter (x=4..59, y=6..26) ---
    # 1. Deep 3/4 Veined Ivory Marble Countertop (y=6..13 -> 8px deep!)
    c.rect(4, 6, 59, 13, stone[2])
    c.rect(5, 7, 58, 12, white[6])
    c.hline(5, 58, 7, cream[5])
    # Subtle diagonal marble veining across countertop
    veins = [
        (9, 8, 13, 11),
        (21, 7, 26, 11),
        (35, 8, 40, 12),
        (49, 7, 53, 11),
    ]
    for x0, y0, x1, y1 in veins:
        c.line(x0, y0, x1, y1, cream[3])
        c.set(x0 + 1, y0, white[5])

    # 1px Crisp Bright Front Marble Edge (y=13) + 1px Overhang Shadow (y=14)
    c.hline(4, 59, 13, white[6])
    c.set(4, 13, stone[2])
    c.set(59, 13, stone[2])
    c.hline(4, 59, 14, wood[0])

    # 2. Front Vertical Counter Facade (y=15..26, strictly vertical x=4 and x=59)
    c.rect(5, 15, 58, 25, cedar[3])
    c.vline(5, 15, 25, wood[0])
    c.vline(58, 15, 25, wood[0])
    # Warm golden under-counter LED resort accent strip at y=15
    c.hline(6, 57, 15, yel[4])
    # Teak vertical pilasters dividing 3 woven rattan bays
    for px in (6, 22, 23, 40, 41, 57):
        c.vline(px, 16, 25, wood[2] if px % 2 == 1 else cedar[4])

    # Three Woven Golden Rattan Front Panels (x=8..21, 24..39, 42..56, y=16..23)
    for bx1, bx2 in ((8, 21), (24, 39), (42, 56)):
        c.box_outline(bx1 - 1, 16, bx2 + 1, 23, wood[1])
        for y in range(17, 23):
            for x in range(bx1, bx2 + 1):
                col = straw[4] if ((x + y) % 2 == 0) else cedar[3]
                if y == 17:
                    col = straw[2]
                c.set(x, y, col)

    # Polished brass footrest rail & dark teak kickplate (y=24..26)
    c.hline(6, 57, 24, yel[4])
    c.hline(6, 57, 25, wood[1])
    c.hline(5, 58, 26, wood[0])

    # --- Rich Tropical Cocktail Bar Props on Top of Counter (y=1..11) ---
    # (a) Commercial Smoothie/Daiquiri Blender on left (x=8..13, y=2..11)
    c.rect(8, 8, 13, 11, steel[2])
    c.rect(9, 8, 12, 10, steel[4])
    c.set(10, 9, red[4])  # power switch
    c.set(11, 9, steel[6])
    # Blender glass pitcher filled with coral-pink mango/strawberry daiquiri
    c.rect(9, 3, 12, 7, glass[5])
    c.rect(9, 4, 11, 7, pink[4])
    c.vline(10, 4, 7, ora[4])
    c.hline(8, 12, 2, P["kuro"][1])  # black blender lid
    c.vline(13, 4, 6, glass[4])  # pitcher handle

    # (b) Tropical Fruit Garnish Tray (x=16..25, y=6..10)
    c.rect(16, 8, 25, 10, wood[2])
    c.hline(17, 24, 8, cedar[4])
    # Lemons, limes & orange wedges
    c.rect(17, 6, 18, 8, yel[5])
    c.set(18, 7, yel[3])
    c.rect(20, 6, 21, 8, grn[4])
    c.set(21, 7, grn[2])
    c.rect(23, 6, 24, 8, ora[4])
    c.set(23, 6, ora[5])

    # (c) Row of Signature Resort Cocktails (x=28..45)
    # 1. Blue Lagoon hurricane glass with tiny pink parasol (x=28..30)
    c.rect(28, 6, 30, 9, teal[4])
    c.set(28, 6, glass[6])
    c.hline(28, 30, 10, glass[5])
    c.hline(27, 29, 4, pink[4])  # cocktail umbrella
    c.set(28, 3, pink[5])
    c.set(28, 5, yel[4])

    # 2. Hollowed Coconut Piña Colada with green lime straw (x=33..36)
    c.rect(33, 7, 36, 10, wood[2])
    c.hline(34, 35, 7, white[6])  # coconut cream rim
    c.hline(34, 35, 8, wood[4])
    c.line(35, 6, 37, 4, grn[4])  # green bamboo straw

    # 3. Sunset Mai Tai stemmed glass with cherry (x=39..41)
    c.hline(39, 41, 6, yel[5])
    c.hline(39, 41, 7, ora[4])
    c.hline(39, 41, 8, red[3])
    c.set(40, 9, glass[5])
    c.hline(39, 41, 10, glass[5])
    c.set(41, 5, red[4])

    # 4. Chilled Mint Mojito Carafe (x=43..46)
    c.rect(43, 5, 46, 10, glass[5])
    c.rect(44, 6, 45, 9, grn[4])
    c.set(44, 5, white[6])
    c.set(45, 7, grn[5])

    # (d) Brushed Brass Champagne Ice Bucket & Bottle on right (x=49..55, y=3..10)
    c.rect(50, 6, 54, 10, yel[3])
    c.vline(51, 6, 10, yel[5])
    c.vline(54, 6, 10, yel[1])
    c.hline(50, 54, 6, glass[6])  # crushed ice at rim
    # Angled dark-green champagne bottle neck with gold foil
    c.line(52, 5, 54, 2, grn[1])
    c.set(54, 2, yel[5])
    c.set(53, 3, yel[4])

    # --- Three Woven Rattan Resort Barstools in Front (cx=15, 32, 49) ---
    for scx in (15, 32, 49):
        # 3/4 Elliptical Woven Cushion Seat Top (4px tall: y=19..22)
        c.rect(scx - 3, 19, scx + 3, 22, cream[5])
        c.hline(scx - 2, scx + 2, 19, white[6])
        c.hline(scx - 3, scx + 3, 22, cream[3])
        c.set(scx - 3, 19, TRANSPARENT)
        c.set(scx + 3, 19, TRANSPARENT)
        # Woven rattan drum seat collar (y=23..24)
        c.hline(scx - 3, scx + 3, 23, straw[4])
        c.hline(scx - 3, scx + 3, 24, cedar[3])
        for wx in range(scx - 2, scx + 3, 2):
            c.set(wx, 23, cedar[4])
            c.set(wx, 24, straw[3])
        # Stool legs & brass footrest ring (y=25..29)
        c.vline(scx - 2, 25, 29, wood[1])
        c.vline(scx + 2, 25, 29, wood[0])
        c.vline(scx, 25, 28, wood[2])
        c.hline(scx - 2, scx + 2, 27, yel[3])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c16-floating-tray (2x2 = 32x32, Class C)
#    Woven circular resort rattan floating breakfast tray loaded with
#    croissants, fresh berries, orange juice, and tropical hibiscus flowers
# ---------------------------------------------------------------------------
def gen_floating_tray() -> Image.Image:
    c = Canvas(32, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    straw = P["straw"]
    white = P["white"]
    cool = P["coolwhite"]
    cream = P["cream"]
    ora = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    pink = P["pink"]
    navy = P["navy"]
    teal = P["teal"]
    glass = P["glass"]
    fol = P["foliage"]

    # Buoyant water-contact turquoise reflection & shadow ring (y=12..28)
    c.ellipse_fill(16.0, 19.5, 13.8, 9.2, teal[1])
    c.ellipse_ring(16.0, 20.0, 14.2, 9.5, 12.8, 8.2, teal[3])

    # Lower 3/4 Woven Rattan Basket Wall (gives 4px thick front floating rim!)
    for dy in range(4, 0, -1):
        for y in range(6, 29):
            for x in range(2, 30):
                nx = (x - 15.5) / 13.0
                ny = (y - (16.0 + dy)) / 8.5
                if nx * nx + ny * ny <= 1.0:
                    if dy == 4:
                        col = wood[0]
                    else:
                        col = straw[3] if ((x + y) % 2 == 0) else cedar[3]
                        if x > 20:
                            col = cedar[2] if ((x + y) % 2 == 0) else wood[2]
                    c.set(x, y, col)

    # Recessed Flat Woven Rattan Tray Bed (cx=15.5, cy=16.0, rx=11.5, ry=7.2)
    for y in range(8, 25):
        for x in range(3, 29):
            nx = (x - 15.5) / 11.5
            ny = (y - 16.2) / 7.0
            if nx * nx + ny * ny <= 1.0:
                col = straw[4] if ((x * 2 + y) % 3 != 0) else cedar[4]
                if ny < -0.55:
                    col = wood[2]  # inner north rim shadow
                c.set(x, y, col)

    # Braided Top Rim Gallery Ring + Curved Side Rattan Handles
    c.ellipse_ring(15.5, 15.8, 13.0, 8.4, 11.3, 6.9, straw[5])
    c.ellipse_ring(15.5, 15.5, 13.2, 8.6, 12.4, 7.9, wood[1])
    # Braided highlight ticks along front/left rim
    for x in range(5, 26, 2):
        for y in range(7, 25):
            nx = (x - 15.5) / 12.1
            ny = (y - 15.8) / 7.6
            if 0.85 <= nx * nx + ny * ny <= 1.12:
                c.set(x, y, straw[5] if y > 15 else straw[4])

    # Left & Right Raised Curved Rattan Loop Handles
    for hx, sign in ((2, -1), (29, 1)):
        c.vline(hx, 13, 17, wood[1])
        c.vline(hx - sign, 12, 18, straw[4])
        c.set(hx, 14, straw[5])
        c.set(hx, 16, cedar[3])

    # --- Gourmet Resort Breakfast Contents Inside Tray ---
    # 1. White Porcelain Plate with Two Flaky Golden Croissants (x=6..14, y=13..20)
    c.ellipse_fill(10.0, 17.0, 4.4, 3.0, cool[2])
    c.ellipse_fill(10.0, 16.6, 4.0, 2.6, white[6])
    # Croissant 1 (upper-left crescent)
    c.hline(8, 11, 15, ora[4])
    c.hline(7, 11, 16, yel[4])
    c.set(9, 15, yel[5])
    c.set(7, 17, ora[3])
    c.set(11, 17, ora[3])
    # Croissant 2 (lower-right crescent)
    c.hline(9, 12, 17, ora[4])
    c.hline(9, 13, 18, ora[3])
    c.set(10, 17, yel[5])
    c.set(11, 18, yel[4])

    # 2. Small Berry Bowl (Strawberries & Blueberries, x=13..18, y=10..14)
    c.ellipse_fill(15.5, 12.5, 3.0, 2.0, white[5])
    c.hline(14, 17, 14, cool[2])
    c.set(14, 11, red[3])
    c.set(15, 11, red[4])
    c.set(16, 12, red[3])
    c.set(17, 11, navy[2])
    c.set(15, 12, navy[3])
    c.set(16, 10, P["green"][4])  # berry leaf

    # 3. Tall Chilled Fresh Orange Juice Glass (x=20..23, y=7..15)
    c.rect(20, 8, 23, 14, glass[5])
    c.rect(20, 9, 22, 14, ora[4])
    c.vline(21, 9, 13, yel[4])
    c.vline(23, 8, 14, glass[4])
    c.hline(20, 23, 8, white[6])  # glass rim
    c.line(22, 7, 24, 5, white[6])  # straw
    c.set(20, 8, yel[5])  # orange wheel garnish on rim

    # 4. White Espresso/Cappuccino Cup & Saucer (x=15..19, y=17..21)
    c.ellipse_fill(17.0, 19.5, 2.5, 1.5, cool[3])
    c.rect(16, 17, 18, 19, white[6])
    c.hline(16, 18, 17, cream[5])
    c.set(17, 17, wood[2])  # latte art heart/crema
    c.set(19, 18, white[5])  # cup handle

    # 5. Vibrant Tropical Hibiscus Flower & Monstera Leaf (x=21..26, y=16..21)
    # Lush dark green tropical leaves underneath
    c.hline(21, 25, 19, fol[3])
    c.hline(20, 24, 20, fol[4])
    c.set(26, 18, fol[4])
    # 5-petal coral-pink hibiscus blossom
    c.ellipse_fill(23.5, 17.5, 2.2, 1.8, pink[4])
    c.set(23, 16, pink[5])
    c.set(22, 17, pink[5])
    c.set(25, 17, pink[3])
    c.set(24, 19, pink[3])
    c.set(23, 17, red[3])  # deep crimson center
    c.set(24, 17, yel[5])  # bright yellow hibiscus stamen

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c16-outdoor-firepit (3x2 = 48x32, Class A)
#    Contemporary low concrete-and-slate rooftop lounge fire-pit table with
#    dancing orange gas flames behind a clear wind-guard rim
# ---------------------------------------------------------------------------
def gen_outdoor_firepit() -> Image.Image:
    c = Canvas(48, 32)
    conc = P["concrete"]
    pave = P["pavement"]
    asph = P["asphalt"]
    glass = P["glass"]
    ora = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    cream = P["cream"]
    white = P["white"]

    # Ground contact shadow (elliptical drum shadow shifted down-right)
    c.ellipse_fill(25.0, 24.5, 20.0, 6.2, asph[0])

    # --- Recessed Dark Slate Toe-Kick Plinth (cx=23.5, y=22..28) ---
    for y in range(20, 29):
        for x in range(6, 42):
            nx = (x - 23.5) / 16.5
            ny = (y - 23.5) / 4.8
            if nx * nx + ny * ny <= 1.0:
                c.set(x, y, asph[1] if x < 28 else asph[0])

    # --- 3/4 Cylindrical Fluted Concrete Drum Body (x=5..42, y=15..27) ---
    cx, top_cy, rx, ry = 23.5, 15.5, 18.5, 6.2
    bot_cy = 21.8
    for x in range(5, 43):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            y_top_front = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            y_bot_front = int(round(bot_cy + (ry * 0.92) * math.sqrt(max(0.0, 1.0 - nx * nx))))
            # Cylindrical left-to-right lighting + vertical architectural flutes
            if x in (5, 42):
                base_col = conc[0]
            elif nx < -0.55:
                base_col = conc[3]
            elif nx < 0.05:
                base_col = conc[4]
            elif nx < 0.55:
                base_col = conc[2]
            else:
                base_col = conc[1]
            # Vertical architectural flute groove every 3px
            if x not in (5, 42) and (x % 3 == 0):
                idx = max(0, conc.index(base_col) - 1)
                col = conc[idx]
            else:
                col = base_col
            for y in range(y_top_front, y_bot_front + 1):
                c.set(x, y, col)
            c.set(x, y_bot_front, conc[0])

    # Brass gas ignition dial panel on front-right of concrete drum (x=31..34, y=22..24)
    c.rect(31, 22, 34, 24, asph[1])
    c.set(32, 23, yel[4])
    c.set(33, 23, red[3])

    # --- Deep 3/4 Elliptical Concrete Tabletop Surface (cx=23.5, cy=15.5, rx=18.5, ry=6.2 -> 12px tall ellipse!) ---
    for y in range(9, 23):
        for x in range(5, 43):
            nx = (x - cx) / rx
            ny = (y - top_cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.88:
                    col = conc[6] if ny > 0.2 else conc[1]
                else:
                    # Warm firelight glow radiating across inner concrete tabletop!
                    if d2 < 0.45:
                        col = cream[4]
                    elif nx + ny < 0.0:
                        col = conc[5]
                    else:
                        col = conc[4]
                c.set(x, y, col)

    # Crisp 1px front bevel highlight along bottom half of concrete tabletop rim
    for x in range(6, 42):
        nx = (x - cx) / rx
        if abs(nx) <= 0.96:
            yf = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.set(x, yf, conc[6] if x < 34 else conc[4])
            c.set(x, yf + 1, conc[0])

    # --- Recessed Central Burner Bowl & Glowing Lava Rocks (rx=11.0, ry=3.6) ---
    # Smoked glass interior backplate (y=7..14 inside wind-guard cylinder) so orange flames pop starkly!
    for x in range(13, 35):
        nx = (x - cx) / 11.2
        if abs(nx) <= 1.0:
            yr_top = int(round(8.6 - 2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for gy in range(yr_top + 1, 15):
                c.set(x, gy, glass[2] if gy < 12 else glass[1])

    for y in range(11, 20):
        for x in range(12, 36):
            nx = (x - cx) / 11.0
            ny = (y - 15.2) / 3.5
            if nx * nx + ny * ny <= 1.0:
                if ny < -0.5:
                    col = asph[0]  # recessed north pit wall
                else:
                    # Crushed lava rock & glowing amber fire-glass bed
                    hval = (x * 7 + y * 13) % 7
                    if hval == 0:
                        col = ora[4]
                    elif hval in (1, 2):
                        col = red[2]
                    elif hval in (3, 4):
                        col = asph[1]
                    else:
                        col = pave[1]
                c.set(x, y, col)

    # Rear half of clear tempered glass wind-guard rim (y=6..14)
    for x in range(12, 36):
        nx = (x - cx) / 11.5
        if abs(nx) <= 1.0:
            yr_top = int(round(8.5 - 2.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.set(x, yr_top, glass[5] if x % 2 == 0 else glass[4])
    # Glass cylinder vertical side edges (x=12 and x=35, y=8..16)
    c.vline(12, 8, 15, glass[5])
    c.vline(13, 9, 15, glass[6])
    c.vline(35, 8, 15, glass[4])

    # --- Dancing Multi-Tongued Golden-Orange Gas Flames (x=15..32, y=3..16) ---
    # Flame silhouette map (heights per x from 15..32)
    flame_tops = {
        15: 12,
        16: 10,
        17: 8,
        18: 10,
        19: 6,
        20: 5,
        21: 8,
        22: 4,
        23: 3,
        24: 5,
        25: 7,
        26: 4,
        27: 6,
        28: 9,
        29: 7,
        30: 10,
        31: 11,
        32: 13,
    }
    for fx, ftop in flame_tops.items():
        fbot = 15 if 17 <= fx <= 30 else 14
        span = max(1, fbot - ftop)
        for fy in range(ftop, fbot + 1):
            t = (fy - ftop) / span  # 0 at tip, 1 at burner base
            if fy == ftop:
                col = red[3] if fx % 2 == 0 else ora[3]
            elif t < 0.32:
                col = ora[4]
            elif t < 0.62:
                col = ora[5] if fx in (16, 31) else yel[4]
            elif t < 0.85:
                col = yel[5]
            else:
                col = cream[6] if 19 <= fx <= 28 else yel[5]
            c.set(fx, fy, col)
    # Floating tiny ember sparks above peaks
    c.set(19, 4, ora[4])
    c.set(24, 2, yel[4])
    c.set(28, 5, ora[3])

    # Front half of clear tempered glass wind-guard rim overlapping base of flames
    for x in range(12, 36):
        nx = (x - cx) / 11.5
        if abs(nx) <= 1.0:
            yf_top = int(round(8.8 + 2.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            yf_bot = int(round(15.2 + 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.set(x, yf_top, glass[6] if x < 28 else glass[4])
            c.set(x, yf_bot, glass[5])
            # Specular glass reflection streak & warm flame glint on front glass
            if x in (15, 16):
                c.vline(x, yf_top + 1, yf_bot - 1, glass[6])
            elif x in (31, 32):
                c.set(x, yf_top + 2, yel[5])
    # Tiny chrome glass-clamp brackets around wind-guard base
    for bx in (13, 20, 27, 34):
        ny_b = int(round(15.2 + 3.6 * math.sqrt(max(0.0, 1.0 - ((bx - cx) / 11.5) ** 2))))
        c.set(bx, ny_b, P["steel"][5])

    # Two chilled resort wine/whiskey tumblers resting on outer concrete tabletop ledge
    c.rect(8, 12, 9, 14, glass[6])
    c.set(8, 13, ora[4])
    c.rect(38, 13, 39, 15, glass[6])
    c.set(38, 14, yel[4])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c16-patio-heater-ht (1x3 = 16x48, Class C)
#    Tall brushed-bronze hotel terrace glass-tube pyramid patio flame heater
#    radiating a warm amber glow
# ---------------------------------------------------------------------------
def gen_patio_heater_ht() -> Image.Image:
    c = Canvas(16, 48)
    cha = P["cha"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    ora = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    cream = P["cream"]
    shd = P["pavement"][0]

    # Ground contact shadow
    c.rect(3, 45, 14, 46, shd)

    # --- 1. Top Brushed-Silver/Bronze Reflector Canopy Hood (x=2..13, y=2..7) ---
    # 4px 3/4 angled pyramid-cap top surface (y=2..5) + glowing warm underside rim (y=6..7)
    c.hline(6, 9, 2, steel[4])
    c.hline(4, 11, 3, steel[5])
    c.hline(3, 12, 4, steel[6])
    c.hline(2, 13, 5, steel[4])
    c.set(2, 5, kuro[1])
    c.set(13, 5, kuro[1])
    # Underside of heat reflector glowing with reflected amber flame light!
    c.hline(2, 13, 6, yel[4])
    c.hline(4, 11, 6, yel[5])
    c.hline(3, 12, 7, ora[3])

    # --- 2. Open-Lattice Brushed-Bronze Pyramid Cage & Central Quartz Flame Tube (y=8..28) ---
    # Central vertical quartz glass flame cylinder (x=6..9, y=8..28)
    # Note: Transparent air spaces remain visible between outer cage struts and central tube
    # so it clearly reads as an open Class C metal frame around a glowing vertical glass tube!
    for y in range(8, 29):
        c.set(6, y, glass[5])
        c.set(9, y, glass[4])
        # Spiral flickering golden flame column inside quartz tube (x=7..8, y=10..28)
        if y < 10:
            c.set(7, y, glass[3])
            c.set(8, y, ora[2])
        else:
            phase = (y + (y // 3)) % 4
            if y < 13:
                c1 = red[3] if phase < 2 else ora[3]
                c2 = ora[4] if phase >= 2 else red[2]
            elif y < 19:
                c1 = ora[5] if phase in (0, 1) else yel[4]
                c2 = yel[4] if phase in (1, 2) else ora[4]
            elif y < 25:
                c1 = yel[5] if phase != 3 else ora[5]
                c2 = cream[6] if phase in (0, 2) else yel[4]
            else:
                c1 = cream[6]
                c2 = yel[5]
            c.set(7, y, c1)
            c.set(8, y, c2)

    # Outer open brushed-bronze pyramid corner rods tapering cleanly from (4,8)/(11,8) to (3,28)/(12,28)
    for y in range(8, 29):
        lx = 4 if y < 18 else 3
        rx = 11 if y < 18 else 12
        c.set(lx, y, cha[5] if y % 2 == 0 else cha[4])
        c.set(rx, y, cha[2] if y % 2 == 0 else cha[1])

    # Thin horizontal bronze protective safety mesh rings every 5px
    for ry in (12, 17, 22, 27):
        lx = 4 if ry < 18 else 3
        rx = 11 if ry < 18 else 12
        c.hline(lx, rx, ry, cha[4])
        c.set(7, ry, yel[5])  # flame shining brightly behind thin wire ring
        c.set(rx, ry, cha[2])

    # --- 3. Lower Strictly Vertical Brushed-Bronze Tank Cabinet (x=3..12, y=29..45) ---
    # 4px 3/4 Horizontal Collar Deck around burner base (y=29..32), lit by amber flame glow
    c.rect(3, 29, 12, 32, cha[1])
    c.rect(4, 29, 11, 31, cha[5])
    c.hline(5, 10, 29, ora[4])
    c.hline(6, 9, 30, yel[4])
    c.hline(3, 12, 32, cha[6])  # 1px crisp front edge
    c.set(3, 32, cha[1])
    c.set(12, 32, cha[1])

    # Strictly vertical brushed-bronze lower housing (x=3..12, y=33..43 — NO trapezoid!)
    c.hline(3, 12, 33, cha[0])  # 1px under-lip shadow
    for y in range(34, 44):
        c.set(3, y, cha[0])
        c.set(4, y, cha[4])
        c.set(5, y, cha[5])
        c.hline(6, 9, y, cha[3])
        c.set(10, y, cha[2])
        c.set(11, y, cha[1])
        c.set(12, y, cha[0])

    # Recessed igniter & temperature control plate (x=6..9, y=35..37)
    c.rect(6, 35, 9, 37, kuro[1])
    c.set(7, 36, red[4])  # piezo igniter button
    c.set(8, 36, yel[4])  # brass gas dial

    # Louvered bronze ventilation slots (y=39, 41)
    c.hline(5, 10, 39, cha[1])
    c.hline(5, 10, 41, cha[1])

    # Weighted wheeled base plate (x=2..13, y=43..45)
    c.hline(2, 13, 43, kuro[3])
    c.hline(2, 13, 44, kuro[1])
    c.set(3, 45, kuro[0])
    c.set(12, 45, kuro[0])  # transport caster wheels

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c16-rooftop-pergola (4x3 = 64x48, Class C)
#    Open-frame matte-black steel rooftop lounge pergola draped with warm
#    glowing Edison café string bulbs overhead
# ---------------------------------------------------------------------------
def gen_rooftop_pergola() -> Image.Image:
    c = Canvas(64, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    yel = P["yellow"]
    ora = P["orange"]
    cream = P["cream"]
    shd = P["pavement"][0]

    # Ground contact shadows under all 4 steel column bases (strict 3/4 depth offset!)
    c.rect(7, 36, 13, 37, shd)   # rear-left foot shadow
    c.rect(52, 36, 58, 37, shd)  # rear-right foot shadow
    c.rect(3, 44, 10, 46, shd)   # front-left foot shadow
    c.rect(55, 44, 62, 46, shd)  # front-right foot shadow

    # --- Rear Matte-Black Steel Columns (recessed higher y=14..36 & darker) ---
    for rpx in (8, 53):
        c.rect(rpx, 14, rpx + 2, 35, kuro[1])
        c.vline(rpx, 14, 35, kuro[0])
        c.vline(rpx + 1, 14, 35, kuro[2])
        # Bolted steel base flange plate
        c.rect(rpx - 1, 35, rpx + 3, 36, kuro[0])
        c.hline(rpx, rpx + 2, 35, steel[2])

    # Rear draped Edison string light cord & bulbs (hanging below rear rafters y=6..12)
    rear_swags = [(10, 31, 6), (32, 53, 6)]
    for sx1, sx2, sy0 in rear_swags:
        mid = (sx1 + sx2) / 2.0
        half = (sx2 - sx1) / 2.0
        for x in range(sx1, sx2 + 1):
            t = (x - mid) / half
            cy = int(round(sy0 + 3.2 * (1.0 - t * t)))
            c.set(x, cy, kuro[1])
            if (x - sx1) in (4, 9, 14, 18):
                c.set(x, cy + 1, kuro[2])  # socket
                c.set(x, cy + 2, yel[4])   # warm rear bulb
                c.set(x, cy + 3, ora[4])

    # --- 3/4 Horizontal Open-Frame Steel Louver Roof Grid (x=3..60, y=2..15 -> 14px deep!) ---
    # Strictly parallel vertical outer perimeter side beams (NO trapezoid!)
    c.rect(4, 2, 6, 14, kuro[2])
    c.vline(4, 2, 14, kuro[0])
    c.vline(5, 2, 13, steel[3])
    c.rect(57, 2, 59, 14, kuro[1])
    c.vline(58, 2, 13, kuro[3])
    c.vline(59, 2, 14, kuro[0])

    # Rear perimeter steel cross-beam (y=2..4)
    c.hline(4, 59, 2, steel[3])
    c.hline(5, 58, 3, kuro[2])
    c.hline(5, 58, 4, kuro[0])

    # Open interior structural purlins / louvers running front-to-back (y=4..12)
    for rx in (12, 19, 26, 32, 38, 45, 51):
        c.vline(rx, 3, 12, steel[3])
        c.vline(rx + 1, 3, 12, kuro[1])
    # Mid horizontal steel tie-rod across y=8
    c.hline(6, 57, 8, kuro[2])
    c.hline(6, 57, 9, kuro[0])

    # Mid-canopy Edison string light catenary swags (draped across mid ceiling y=9..17)
    mid_swags = [(7, 24, 10), (24, 40, 10), (40, 56, 10)]
    for sx1, sx2, sy0 in mid_swags:
        mid = (sx1 + sx2) / 2.0
        half = (sx2 - sx1) / 2.0
        for x in range(sx1, sx2 + 1):
            t = (x - mid) / half
            cy = int(round(sy0 + 4.2 * (1.0 - t * t)))
            c.set(x, cy, kuro[1])
            if (x - sx1) in (4, 8, 12):
                c.set(x, cy + 1, kuro[2])
                c.set(x, cy + 2, yel[5])
                c.set(x, cy + 3, ora[4])

    # Front Steel I-Beam Fascia Header (y=12..15)
    c.hline(3, 60, 12, steel[4])  # crisp 1px top flange highlight
    c.hline(3, 60, 13, kuro[2])
    c.hline(3, 60, 14, kuro[1])
    c.hline(3, 60, 15, kuro[0])   # bottom flange shadow
    # Architectural rivet bolts along front header beam
    for bx in (5, 13, 26, 38, 51, 58):
        c.set(bx, 13, steel[4])

    # --- Front Matte-Black Steel Corner Columns & Diagonal Gusset Brackets (y=13..44) ---
    for fpx, is_left in ((4, True), (57, False)):
        c.rect(fpx, 13, fpx + 2, 43, kuro[2])
        c.vline(fpx, 13, 43, kuro[0])
        c.vline(fpx + 1, 13, 43, steel[3] if is_left else kuro[3])
        c.vline(fpx + 2, 13, 43, kuro[1] if is_left else kuro[0])
        # Diagonal knee-brace gusset bracket at top corner (y=16..20)
        if is_left:
            c.line(7, 19, 10, 16, kuro[2])
            c.line(7, 20, 11, 16, kuro[0])
        else:
            c.line(56, 19, 53, 16, kuro[2])
            c.line(56, 20, 52, 16, kuro[0])
        # Heavy bolted steel base plate (y=42..44)
        c.rect(fpx - 1, 42, fpx + 3, 44, kuro[0])
        c.hline(fpx - 1, fpx + 3, 42, steel[3])
        c.set(fpx - 1, 43, steel[4])
        c.set(fpx + 3, 43, steel[2])

    # --- Foreground Draped Warm Glowing Edison String Bulbs (y=15..23) ---
    fg_swags = [(7, 32, 15), (32, 56, 15)]
    for sx1, sx2, sy0 in fg_swags:
        mid = (sx1 + sx2) / 2.0
        half = (sx2 - sx1) / 2.0
        for x in range(sx1, sx2 + 1):
            t = (x - mid) / half
            cy = int(round(sy0 + 4.8 * (1.0 - t * t)))
            c.set(x, cy, kuro[0])
            if (x - sx1) in (4, 8, 12, 16, 20):
                # Brass socket + sleek glowing teardrop Edison filament bulb (clean silhouette!)
                c.set(x, cy + 1, yel[2])
                c.set(x, cy + 2, cream[6])
                c.set(x, cy + 3, yel[5])
                c.set_if_empty(x, cy + 4, ora[4])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c16-golf-bag-valet (3x2 = 48x32, Class C)
#    Polished-oak resort golf-club bag rack neatly holding three leather golf
#    stand bags with gleaming iron and driver club heads
# ---------------------------------------------------------------------------
def gen_golf_bag_valet() -> Image.Image:
    c = Canvas(48, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    fwood = P["floorwood"]
    kuro = P["kuro"]
    steel = P["steel"]
    yel = P["yellow"]
    cream = P["cream"]
    white = P["white"]
    grn = P["green"]
    navy = P["navy"]
    brick = P["brick"]
    shd = P["pavement"][0]

    # Ground contact shadow
    c.rect(5, 28, 45, 30, shd)

    # --- 1. Polished-Oak Resort Valet Rack Frame (x=4..43, y=9..29) ---
    # Rear oak retaining rail & brass bay dividers (y=12..14)
    c.rect(5, 12, 42, 14, fwood[1])
    c.hline(5, 42, 12, fwood[4])
    c.hline(5, 42, 13, fwood[3])
    for dx in (17, 29):
        c.rect(dx, 12, dx + 1, 23, fwood[2])
        c.set(dx, 12, yel[4])

    # Deep 3/4 Slatted Oak Base Platform (y=21..28 -> 5px 3/4 deck + 2px front fascia + feet)
    c.rect(4, 21, 43, 25, wood[0])
    c.rect(5, 21, 42, 24, fwood[4])
    c.hline(5, 42, 22, cedar[4])
    c.hline(5, 42, 24, cedar[5])
    # Dark non-slip rubber bag rest mats in the 3 bays
    for mx1, mx2 in ((8, 16), (20, 28), (31, 39)):
        c.rect(mx1, 22, mx2, 24, kuro[1])
    # 1px bright oak front bevel + 2px front fascia with brass resort crest plaque
    c.hline(4, 43, 25, cedar[6])
    c.set(4, 25, wood[0])
    c.set(43, 25, wood[0])
    c.rect(4, 26, 43, 27, fwood[2])
    c.hline(4, 43, 28, wood[0])
    # Brass resort crest plaque centered on front oak fascia (x=21..26, y=26..27)
    c.rect(22, 26, 25, 27, yel[4])
    c.set(25, 27, yel[2])
    # Short oak corner feet
    c.rect(5, 28, 7, 29, wood[1])
    c.set(6, 28, fwood[3])
    c.rect(40, 28, 42, 29, wood[1])
    c.set(41, 28, fwood[3])

    # Left & Right Polished-Oak Side Uprights with Brass Finial Knobs (x=4..6 and x=41..43, y=9..26)
    for ux, is_left in ((4, True), (41, False)):
        c.rect(ux, 11, ux + 2, 25, fwood[3] if is_left else fwood[2])
        c.vline(ux, 11, 25, wood[0])
        c.vline(ux + 1, 11, 25, fwood[5] if is_left else fwood[4])
        c.vline(ux + 2, 11, 25, wood[1])
        # Brass finial cap
        c.rect(ux, 9, ux + 2, 10, yel[4])
        c.set(ux + 1, 9, yel[5])

    # --- 2. Three Luxury Leather Golf Tour Bags + Gleaming Clubs ---
    bags = [
        # (x1, x2, body_ramp, accent_ramp, style)
        (8, 16, grn, cedar, "emerald"),     # Classic British racing green & tan saddle leather
        (19, 28, cream, navy, "ivory"),     # Crisp ivory-cream & navy tour bag
        (31, 39, brick, fwood, "cognac"),   # Rich cognac-burgundy & walnut leather
    ]

    for idx, (bx1, bx2, bramp, aramp, style) in enumerate(bags):
        # --- Golf Clubs rising out of bag mouth (y=2..10) ---
        # Shafts (steel[4] & kuro[3])
        c.line(bx1 + 2, 10, bx1 + 1, 4, steel[4])
        c.line(bx1 + 4, 10, bx1 + 4, 3, kuro[3])
        c.line(bx1 + 6, 10, bx1 + 7, 5, steel[5])

        # Oversized Titanium Driver Head (with headcover / metallic crown)
        dx = bx1 + 3
        c.rect(dx, 2, dx + 2, 4, kuro[2])
        c.set(dx + 1, 2, steel[6])  # gleaming driver crown highlight
        c.set(dx, 3, steel[4])

        # Gleaming Forged Chrome Iron Blades (left & right of driver)
        ix1 = bx1
        c.hline(ix1, ix1 + 1, 4, steel[6])
        c.set(ix1 + 1, 5, steel[4])
        ix2 = bx1 + 6
        c.hline(ix2 + 1, ix2 + 2, 5, steel[6])
        c.set(ix2 + 1, 6, steel[4])
        # Brass blade putter peeking in middle-right
        c.hline(bx1 + 5, bx1 + 6, 7, yel[5])

        # --- 3/4 Elliptical Padded Fur/Velour 4-Way Bag Cuff Rim (y=9..12) ---
        c.rect(bx1, 10, bx2, 12, aramp[2])
        c.hline(bx1 + 1, bx2 - 1, 9, aramp[4])
        c.hline(bx1 + 1, bx2 - 1, 10, kuro[1])  # dark recessed club well interior!
        c.set(bx1 + 4, 10, aramp[4])            # 4-way club divider crossbar
        c.hline(bx1, bx2, 11, aramp[5])          # bright front cuff rim

        # --- Cylindrical Quilted Leather Golf Bag Body (y=12..24) ---
        for y in range(12, 25):
            for x in range(bx1, bx2 + 1):
                if x == bx1 or x == bx2:
                    col = bramp[0] if style != "ivory" else cream[1]
                elif x <= bx1 + 2:
                    col = bramp[4] if style != "ivory" else white[6]
                elif x <= bx2 - 2:
                    col = bramp[3] if style != "ivory" else cream[5]
                else:
                    col = bramp[1] if style != "ivory" else cream[3]
                c.set(x, y, col)

        # Leather trim bands, side stripe & brass buckle hardware
        c.hline(bx1 + 1, bx2 - 1, 15, aramp[3])
        c.set(bx1 + 4, 15, yel[5])  # brass towel ring / buckle
        # Bulging zippered front ball pocket (y=17..23)
        c.box_outline(bx1 + 2, 17, bx2 - 2, 23, aramp[2])
        c.hline(bx1 + 3, bx2 - 3, 18, steel[5])  # gleaming zipper pull
        # Crisp white golf towel clipped to bag 2
        if idx == 1:
            c.vline(bx2, 14, 19, white[6])
            c.vline(bx2 + 1, 15, 19, navy[3])
        # Bottom moulded bag boot base (y=24)
        c.hline(bx1, bx2, 24, kuro[1])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c16-jacuzzi-deck (3x3 = 48x48, Class A)
#     Teak-clad octagonal luxury hotel terrace hot-tub jacuzzi filled with
#     bubbling turquoise water and recessed step deck
# ---------------------------------------------------------------------------
def gen_jacuzzi_deck() -> Image.Image:
    c = Canvas(48, 48)
    wood = P["wood"]
    cedar = P["cedar"]
    fwood = P["floorwood"]
    teal = P["teal"]
    glass = P["glass"]
    tile = P["tile"]
    white = P["white"]
    cool = P["coolwhite"]
    steel = P["steel"]
    yel = P["yellow"]
    shd = P["pavement"][0]

    def oct_mask(x: int, y: int, x1: int, y1: int, x2: int, y2: int, ch_x: int, ch_y: int) -> bool:
        """Foreshortened 3/4 octagon test (ch_x:ch_y ~ 2:1 for authentic 3/4 perspective)."""
        if x < x1 or x > x2 or y < y1 or y > y2:
            return False
        # Four chamfered corners: dx / ch_x + dy / ch_y >= 1
        if (x - x1) * ch_y + (y - y1) * ch_x < ch_x * ch_y:
            return False
        if (x2 - x) * ch_y + (y - y1) * ch_x < ch_x * ch_y:
            return False
        if (x - x1) * ch_y + (y2 - y) * ch_x < ch_x * ch_y:
            return False
        if (x2 - x) * ch_y + (y2 - y) * ch_x < ch_x * ch_y:
            return False
        return True

    # Ground contact shadow under tub & front step deck
    for y in range(26, 42):
        for x in range(5, 46):
            if oct_mask(x - 1, y - 14, 4, 4, 43, 25, 9, 5):
                c.set(x, y, shd)
    c.rect(11, 44, 39, 46, shd)

    # --- 1. 3/4 Octagonal Vertical Teak-Slatted Tub Skirt (x=4..43, y=15..38) ---
    # Compute bottom y of upper octagonal rim for each x in 4..43
    front_rim_y: dict[int, int] = {}
    for x in range(4, 44):
        ys = [y for y in range(4, 26) if oct_mask(x, y, 4, 4, 43, 25, 9, 5)]
        if ys:
            front_rim_y[x] = max(ys)

    skirt_h = 13
    for x, ry_bot in front_rim_y.items():
        sy1 = ry_bot + 1
        sy2 = ry_bot + skirt_h
        # 3 visible octagonal facets: left chamfer (x=4..12), center flat (x=13..34), right chamfer (x=35..43)
        if x in (4, 43):
            col = wood[0]
        elif x <= 12:
            col = cedar[4] if (x % 2 == 0) else cedar[3]
            if x == 12:
                col = wood[2]
        elif x <= 34:
            col = cedar[3] if (x % 3 != 0) else wood[2]
            if x == 13:
                col = cedar[5]  # facet corner highlight
        else:
            col = wood[2] if (x % 2 == 0) else wood[1]
            if x == 35:
                col = wood[0]

        for y in range(sy1, sy2 + 1):
            c.set(x, y, col)
        # Under-coping shadow line + warm LED spa cove light strip!
        c.set(x, sy1, wood[0])
        if 8 <= x <= 39:
            c.set(x, sy1 + 1, yel[4] if 13 <= x <= 34 else yel[3])
        # Horizontal stainless tension band & bottom plinth border
        c.set(x, sy1 + 7, steel[2] if x > 34 else steel[3])
        c.set(x, sy2, wood[0])

    # --- 2. Deep 3/4 Octagonal Teak Coping Top Deck (x=4..43, y=4..25 -> 22px deep 3/4 top!) ---
    for y in range(4, 26):
        for x in range(4, 44):
            if oct_mask(x, y, 4, 4, 43, 25, 9, 5):
                # Border outline vs horizontal teak coping planks
                is_edge = not (
                    oct_mask(x - 1, y, 4, 4, 43, 25, 9, 5)
                    and oct_mask(x + 1, y, 4, 4, 43, 25, 9, 5)
                    and oct_mask(x, y - 1, 4, 4, 43, 25, 9, 5)
                    and oct_mask(x, y + 1, 4, 4, 43, 25, 9, 5)
                )
                if is_edge:
                    if y == front_rim_y.get(x, -1):
                        col = cedar[6] if x not in (4, 43) else wood[0]  # 1px crisp bright front lip!
                    elif y == 4:
                        col = wood[1]
                    else:
                        col = wood[0]
                else:
                    col = cedar[4] if (y % 2 == 0) else cedar[5]
                    if (x + y * 3) % 11 == 0:
                        col = fwood[3]
                c.set(x, y, col)

    # --- 3. Recessed Inner Spa Shell & Bubbling Turquoise Jacuzzi Water (x=8..39, y=7..22) ---
    for y in range(7, 23):
        for x in range(8, 40):
            if oct_mask(x, y, 8, 7, 39, 22, 7, 4):
                # North inner acrylic/mosaic tile wall visible (3px tall 3/4 interior depth!)
                if not oct_mask(x, y - 3, 8, 7, 39, 22, 7, 4):
                    if not oct_mask(x, y - 1, 8, 7, 39, 22, 7, 4):
                        col = wood[1]  # inner lip rim
                    elif y <= 9:
                        col = cool[4] if ((x + y) % 2 == 0) else tile[4]  # mosaic waterline tile!
                    else:
                        col = tile[3]
                else:
                    # Luminous heated turquoise water + submerged ergonomic spa bench shelf
                    on_bench = not oct_mask(x, y, 12, 11, 35, 20, 5, 3)
                    if on_bench:
                        col = teal[3]
                    else:
                        col = teal[4] if ((x + y) % 4 != 0) else glass[5]
                c.set(x, y, col)

    # Hydrotherapy Chrome Massage Jets along north submerged wall (offset from headrests!)
    for jx in (12, 23, 35):
        c.set(jx, 9, steel[5])
        # Jet stream foam plumes shooting forward into water
        c.set(jx, 10, teal[5])
        c.set(jx, 11, white[6])
        c.set(jx - 1, 11, glass[6])
        c.set(jx + 1, 12, white[5])
        c.set(jx, 12, glass[6])

    # Bubbling jacuzzi foam clusters & shimmering turquoise ripples across water surface
    foam_pixels = [
        (12, 15, white[6]), (13, 15, glass[6]), (14, 16, white[5]),
        (18, 13, teal[5]), (19, 13, white[6]), (20, 14, white[6]), (21, 14, glass[6]),
        (26, 15, white[6]), (27, 15, glass[6]), (28, 14, teal[5]),
        (33, 15, white[6]), (34, 16, glass[6]),
        (16, 18, glass[6]), (17, 18, white[6]), (18, 19, teal[5]),
        (23, 17, white[6]), (24, 17, white[5]), (25, 18, glass[6]),
        (30, 18, white[6]), (31, 19, teal[5]),
    ]
    for fx, fy, fcol in foam_pixels:
        c.set(fx, fy, fcol)

    # Two plush white cushioned spa headrests mounted on north teak coping (x=14..19, 28..33, y=5..7)
    for hx1, hx2 in ((14, 19), (28, 33)):
        c.rect(hx1, 5, hx2, 6, white[6])
        c.hline(hx1 + 1, hx2 - 1, 6, white[5])
        c.hline(hx1, hx2, 7, wood[1])  # crisp teak rim separation under pillow
        c.set(hx1, 5, cool[2])
        c.set(hx2, 5, cool[2])

    # Digital Stainless Spa Control Touchpad on front-right coping ledge (x=36..39, y=18..20)
    c.rect(36, 18, 39, 20, steel[2])
    c.set(37, 19, teal[5])  # glowing cyan temperature readout
    c.set(38, 19, white[6])

    # Folded white spa towel on left teak coping ledge (x=5..8, y=13..16)
    c.rect(5, 13, 8, 16, white[5])
    c.hline(5, 8, 13, white[6])
    c.hline(5, 8, 15, teal[4])

    # --- 4. Two-Tier Recessed Teak Entry Step Deck in Front (x=11..36, y=34..45) ---
    # Upper step: 4px 3/4 plank tread (y=34..37) + 1px front edge + 2px riser (y=38..39)
    c.rect(13, 34, 34, 37, cedar[4])
    c.hline(14, 33, 35, cedar[5])
    for sx in range(16, 33, 4):
        c.vline(sx, 34, 37, cedar[3])
    c.hline(13, 34, 37, cedar[6])  # bright step nosing
    c.box_outline(13, 34, 34, 39, wood[0])
    c.rect(14, 38, 33, 38, wood[2])

    # Lower wider step: 4px 3/4 plank tread (y=39..42) + 1px front edge + 2px riser (y=43..44)
    c.rect(11, 39, 36, 42, cedar[4])
    c.hline(12, 35, 40, cedar[5])
    for sx in range(14, 35, 4):
        c.vline(sx, 39, 42, cedar[3])
    c.hline(11, 36, 42, cedar[6])  # bright step nosing
    c.rect(12, 43, 35, 43, wood[2])
    c.hline(11, 36, 44, wood[0])
    c.vline(11, 39, 44, wood[0])
    c.vline(36, 39, 44, wood[0])

    # Pair of crisp white resort spa slippers neatly placed on right of lower step (x=29..33, y=40..42)
    c.rect(29, 40, 30, 42, white[6])
    c.set(29, 41, cool[3])
    c.rect(32, 40, 33, 42, white[6])
    c.set(32, 41, cool[3])

    return c.img


# ---------------------------------------------------------------------------
# Batch Registry & 4x Labeled QA Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c16-cabana-daybed", "Class C", 4, 3, gen_cabana_daybed),
    ("mo2k-c16-pool-sunbed-pair", "Class C", 3, 3, gen_pool_sunbed_pair),
    ("mo2k-c16-towel-hut-pool", "Class A", 2, 2, gen_towel_hut_pool),
    ("mo2k-c16-pool-bar-tiki", "Class A", 4, 2, gen_pool_bar_tiki),
    ("mo2k-c16-floating-tray", "Class C", 2, 2, gen_floating_tray),
    ("mo2k-c16-outdoor-firepit", "Class A", 3, 2, gen_outdoor_firepit),
    ("mo2k-c16-patio-heater-ht", "Class C", 1, 3, gen_patio_heater_ht),
    ("mo2k-c16-rooftop-pergola", "Class C", 4, 3, gen_rooftop_pergola),
    ("mo2k-c16-golf-bag-valet", "Class C", 3, 2, gen_golf_bag_valet),
    ("mo2k-c16-jacuzzi-deck", "Class A", 3, 3, gen_jacuzzi_deck),
]


def self_audit(item_id: str, img: Image.Image, ew: int, eh: int) -> None:
    assert img.size == (ew, eh), f"{item_id}: expected {(ew, eh)}, got {img.size}"
    pix = img.load()
    opaque = 0
    for y in range(eh):
        for x in range(ew):
            r, g, b, a = pix[x, y]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a} at {(x, y)}"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at {(x, y)}"
                assert (r, g, b) in ALLOWED_RGB, f"{item_id}: palette violation {(r, g, b)} at {(x, y)}"
    assert opaque > 0, f"{item_id}: empty sprite"


def build_preview_4x(rendered: list[tuple[str, str, int, int, Image.Image]]) -> None:
    cols = 5
    rows = 2
    scale = 4
    card_w = 300
    card_h = 230
    pad_x = 18
    pad_y = 16
    header_h = 46

    sheet_w = pad_x * 2 + cols * card_w + (cols - 1) * 14
    sheet_h = header_h + pad_y + rows * (card_h + 38) + pad_y

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad_x, 15),
        "Modern Objects 2000 - c16_b09 (Rooftop Pool, Resort & Luxury Spa Lounge) | 4x QA Sheet",
        fill=(238, 242, 242, 255),
        font=font,
    )

    chk_a = (34, 38, 52, 255)
    chk_b = (42, 46, 62, 255)

    for idx, (item_id, fclass, tw, th, img) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        x0 = pad_x + col_i * (card_w + 14)
        y0 = header_h + row_i * (card_h + 38)

        short_id = item_id.replace("mo2k-c16-", "")
        draw.text((x0, y0), f"{idx + 1}. {short_id}", fill=(242, 238, 234, 255), font=font)
        draw.text(
            (x0, y0 + 14),
            f"{fclass} | {tw}x{th} ({tw * 16}x{th * 16}px)",
            fill=(164, 172, 190, 255),
            font=font,
        )

        box_y = y0 + 32
        # Checkerboard viewport
        step = 16
        for cy in range(box_y, box_y + card_h, step):
            for cx in range(x0, x0 + card_w, step):
                cfill = chk_a if (((cx - x0) // step + (cy - box_y) // step) % 2 == 0) else chk_b
                draw.rectangle(
                    [cx, cy, min(cx + step - 1, x0 + card_w - 1), min(cy + step - 1, box_y + card_h - 1)],
                    fill=cfill,
                )
        draw.rectangle([x0, box_y, x0 + card_w - 1, box_y + card_h - 1], outline=(72, 74, 88, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        px = x0 + (card_w - up.width) // 2
        py = box_y + (card_h - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, int, int, Image.Image]] = []
    for item_id, fclass, tw, th, fn in ITEMS:
        img = fn()
        self_audit(item_id, img, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, fclass, tw, th, img))
        print(f"[OK] {item_id}.png ({tw * 16}x{th * 16}, {fclass})")

    build_preview_4x(rendered)
    print(f"[OK] preview_4x.png -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
