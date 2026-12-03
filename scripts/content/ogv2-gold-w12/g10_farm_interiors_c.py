#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker G10 — farm-valley Cozy Farmhouse Interiors C
Generates ONLY the 4 assigned sprites (strict 1-pass Carbon Medium Gold Standard):
  1. fm-in-herb-drying-beam.png    (4x2 = 64x32px)
  2. fm-in-braided-hearth-rug.png  (4x2 = 64x32px)
  3. fm-in-barn-stall-partition.png (4x3 = 64x48px)
  4. fm-in-rocking-chair-yarn.png  (2x2 = 32x32px)

Locked palette: harness/object-gen-v2/palettes/farm-valley.json
Guarantees: palette_violations == 0, alpha_violations == 0, pure_black_pixels == 0.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Sequence

from PIL import Image

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json").exists():
            return parent
    raise RuntimeError("Could not locate repository root containing harness/object-gen-v2")


def load_ramps(palette_path: Path) -> dict[str, list[Color]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hex_list in raw["ramps"].items():
        cols: list[Color] = []
        for hx in hex_list:
            s = hx.strip()
            r = int(s[1:3], 16)
            g = int(s[3:5], 16)
            b = int(s[5:7], 16)
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class PixelCanvas:
    """Strict binary-alpha, palette-locked pixel buffer with micro-sculpting helpers."""

    def __init__(self, width: int, height: int, ramps: dict[str, list[Color]]) -> None:
        self.w = width
        self.h = height
        self.ramps = ramps
        self.buf: list[list[Color]] = [[CLEAR for _ in range(width)] for _ in range(height)]

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def inside(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> Color:
        if not self.inside(x, y):
            return CLEAR
        return self.buf[y][x]

    def is_empty(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 0

    def p(self, x: int, y: int, color: Color) -> None:
        if self.inside(x, y):
            self.buf[y][x] = color

    def p_if_empty(self, x: int, y: int, color: Color) -> None:
        if self.inside(x, y) and self.buf[y][x][3] == 0:
            self.buf[y][x] = color

    def clear_px(self, x: int, y: int) -> None:
        if self.inside(x, y):
            self.buf[y][x] = CLEAR

    def hline(self, x0: int, x1: int, y: int, color: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Integer Bresenham line with zero gaps."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, color)

    def stamp_points(self, pts: Sequence[tuple[int, int]], color: Color) -> None:
        for x, y in pts:
            self.p(x, y, color)

    def dither_hash(self, x: int, y: int, seed: int = 0) -> int:
        v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
        return (v >> 3) & 0xFFFF

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: list[Color] = []
        for row in self.buf:
            flat.extend(row)
        img.putdata(flat)
        return img


# =============================================================================
# SPRITE 1: fm-in-herb-drying-beam.png (4x2 = 64x32px)
# Wall-mounted rustic hand-hewn oak ceiling beam (darkwood/wood, wrought-iron
# wall brackets) hanging fragrant upside-down bundles of purple lavender,
# green rosemary, golden chamomile, braided white garlic strings & red chili
# ristras (pink/foliage/yellow/white/red).
# =============================================================================


def _draw_oak_drying_beam(cv: PixelCanvas) -> None:
    """Sculpt a true 3/4 projecting hand-hewn oak beam + wrought-iron wall straps."""
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    cedar = [cv.c("cedar", i) for i in range(7)]
    steel = [cv.c("steel", i) for i in range(7)]
    stone = [cv.c("stone", i) for i in range(7)]

    # Subtle smooth wall drop-shadow cast below & right of the projecting beam (zero comb teeth)
    for x in range(4, 61):
        cv.p(x, 10, stone[1] if x < 50 else stone[0])
    # Right end-cap wall shadow
    for y in range(4, 10):
        cv.p(62, y, stone[1] if y < 8 else stone[2])

    # Back wall seam of 3/4 top plane (y = 2)
    for x in range(4, 60):
        # Slight hand-hewn irregularity along back edge
        tone = dwood[2] if (x in (17, 18, 35, 36, 46)) else wood[1]
        cv.p(x, 2, tone)

    # 3/4 Visible Top Plane of the hand-hewn oak beam (y = 3..5, x = 3..60)
    for y in range(3, 6):
        for x in range(3, 61):
            h = cv.dither_hash(x, y, 11)
            if y == 3:
                # Rear-top plane catching warm upper-left light
                base = wood[5] if x < 42 else wood[4]
                if x in (15, 16, 28, 29, 45):
                    base = wood[4]
                elif x in (6, 7, 8, 21, 22, 37, 38):
                    base = cedar[5]
            elif y == 4:
                # Mid-top plane with subtle adze scoop texture
                wave = (x // 4 + (h & 1)) % 3
                if wave == 0:
                    base = cedar[5] if x < 34 else wood[5]
                elif wave == 1:
                    base = wood[5] if x < 48 else wood[4]
                else:
                    base = wood[4]
            else:
                # Front-top chamfer catching crisp specular edge highlight!
                if x < 26:
                    base = cedar[6] if (x % 5 != 0) else wood[6]
                elif x < 48:
                    base = wood[6] if (x % 4 != 0) else cedar[5]
                else:
                    base = wood[5]
            cv.p(x, y, base)

    # Hand-adze woodgrain grooves on top plane
    for x0, x1, yy in ((7, 11, 4), (22, 27, 3), (33, 38, 4), (43, 47, 4), (55, 58, 3)):
        cv.hline(x0, x1, yy, wood[3])

    # Front Vertical Hewn Face of the oak beam (y = 6..9, x = 3..60)
    for y in range(6, 10):
        for x in range(3, 61):
            if y == 6:
                # Upper front face just beneath chamfer
                col = wood[4] if (x < 40 and x % 6 != 0) else dwood[5]
                if x in (16, 17, 34, 35):
                    col = wood[3]
            elif y == 7:
                # Mid grain band with warm oak streaks
                col = dwood[4] if (x // 3) % 2 == 0 else wood[3]
                if x in (5, 6, 19, 20, 39, 40, 56):
                    col = wood[4]
            elif y == 8:
                # Lower shaded timber belly
                col = dwood[3] if (x // 4) % 2 == 0 else wood[2]
                if x in (24, 25, 26, 45, 46):
                    col = dwood[2]
            else:
                # Bottom contour of the oak beam (material-colored darkwood, never #000000)
                col = dwood[1] if x > 8 else dwood[2]
            cv.p(x, y, col)

    # Sculpted oak knots on front beam face
    # Knot 1 around (25, 7)
    cv.p(24, 6, wood[5])
    cv.p(25, 6, wood[5])
    cv.p(24, 7, dwood[2])
    cv.p(25, 7, dwood[1])
    cv.p(26, 7, dwood[3])
    cv.p(25, 8, dwood[2])
    # Knot 2 around (44, 7)
    cv.p(43, 6, wood[4])
    cv.p(44, 7, dwood[1])
    cv.p(45, 7, dwood[2])
    cv.p(44, 8, dwood[2])

    # 3/4 End-Grain Bevels on Left (x = 2..3) & Right (x = 60..61)
    # Left sunlit end-grain chamfer
    cv.p(3, 2, wood[2])
    for y, col in ((3, wood[4]), (4, cedar[5]), (5, wood[5]), (6, wood[3]), (7, dwood[4]), (8, dwood[2]), (9, dwood[1])):
        cv.p(2, y, wood[1] if y in (3, 9) else dwood[2])
        cv.p(3, y, col)
    cv.clear_px(2, 3)  # Beveled corner silhouette (zero rectangular box!)
    cv.clear_px(2, 9)

    # Right shaded end-grain bevel
    cv.p(60, 2, dwood[1])
    for y, col in ((3, wood[3]), (4, dwood[4]), (5, dwood[4]), (6, dwood[3]), (7, dwood[2]), (8, dwood[2]), (9, dwood[1])):
        cv.p(60, y, col)
        cv.p(61, y, dwood[1] if 4 <= y <= 8 else CLEAR)

    # Two Heavy Wrought-Iron Wall Brackets / Straps (x = 10..13 and x = 49..52)
    for bx in (10, 49):
        # Upper wall mounting flange rising above the beam (y = 0..2)
        cv.hline(bx + 1, bx + 2, 0, steel[0])
        for y in (1, 2):
            cv.p(bx, y, steel[0])
            cv.p(bx + 1, y, steel[3] if y == 1 else steel[2])
            cv.p(bx + 2, y, steel[2] if y == 1 else steel[1])
            cv.p(bx + 3, y, steel[0])
        # Wall anchor rivet at y = 1
        cv.p(bx + 1, 1, steel[5])

        # Iron strap wrapping across the 3/4 top plane (y = 3..5)
        for y in range(3, 6):
            cv.p(bx, y, steel[1])
            cv.p(bx + 1, y, steel[4] if y < 5 else steel[5])
            cv.p(bx + 2, y, steel[3] if y < 5 else steel[4])
            cv.p(bx + 3, y, steel[0])
        # Top strap bolt head
        cv.p(bx + 1, 4, steel[6])

        # Iron strap clamping down the front face (y = 6..9) + curled bottom tab (y = 10)
        for y in range(6, 10):
            cv.p(bx, y, steel[0])
            cv.p(bx + 1, y, steel[3] if y in (6, 7) else steel[2])
            cv.p(bx + 2, y, steel[2] if y == 6 else steel[1])
            cv.p(bx + 3, y, steel[0])
        # Front forged square bolt + highlight
        cv.p(bx + 1, 7, steel[5])
        cv.p(bx + 2, 7, steel[3])
        # Bottom forged curl under the beam
        cv.p(bx + 1, 10, steel[1])
        cv.p(bx + 2, 10, steel[0])

    # Forged Wrought-Iron S-Hooks & Pegs along the underside of the beam
    hook_xs = (8, 20, 31, 43, 55)
    for hx in hook_xs:
        cv.p(hx, 8, steel[0])
        cv.p(hx, 9, steel[4])
        cv.p(hx + 1, 9, steel[1])
        cv.p(hx, 10, steel[3])
        cv.p(hx - 1, 10, steel[1])
        cv.p(hx, 11, steel[2])

    # Small wooden herb pegs tucked between main hooks for mini-sprigs
    for px in (14, 48):
        cv.p(px, 8, dwood[1])
        cv.p(px, 9, cedar[4])
        cv.p(px, 10, wood[2])


def _draw_lavender_bundle(cv: PixelCanvas) -> None:
    """Bundle 1 (x = 3..13, y = 11..29): Fragrant upside-down French lavender bouquet."""
    straw = [cv.c("straw", i) for i in range(6)]
    moss = [cv.c("moss", i) for i in range(6)]
    fol = [cv.c("foliage", i) for i in range(7)]
    pink = [cv.c("pink", i) for i in range(6)]
    navy = [cv.c("navy", i) for i in range(6)]
    conc = [cv.c("concrete", i) for i in range(7)]

    # Raffia twine loop & bow around gathered stems (x = 6..10, y = 11..13)
    cv.p(8, 11, straw[4])
    cv.p(7, 12, straw[5])
    cv.p(8, 12, straw[3])
    cv.p(9, 12, straw[4])
    cv.p(6, 13, straw[3])
    cv.p(7, 13, straw[4])
    cv.p(8, 13, straw[2])
    cv.p(9, 13, straw[3])
    cv.p(10, 13, straw[1])
    # Tiny bow tail on left
    cv.p(5, 14, straw[3])

    # Gathered silvery-green lavender stems fanning downward (y = 14..18)
    stem_rows = {
        14: [(6, moss[3]), (7, fol[3]), (8, moss[4]), (9, fol[2]), (10, moss[1])],
        15: [(5, moss[2]), (6, moss[4]), (7, fol[3]), (8, moss[3]), (9, fol[2]), (10, moss[2]), (11, fol[1])],
        16: [(5, moss[3]), (6, fol[3]), (7, moss[4]), (8, fol[2]), (9, moss[3]), (10, fol[2]), (11, moss[1])],
        17: [(4, moss[2]), (5, fol[3]), (6, moss[3]), (7, fol[2]), (8, moss[4]), (9, fol[2]), (10, moss[2]), (11, fol[1]), (12, moss[1])],
    }
    for y, items in stem_rows.items():
        for x, col in items:
            cv.p(x, y, col)

    # 7 Upside-Down Lavender Flower Spikes with rich violet/purple/rose floret clusters
    # Each spike: (x, y_start, y_tip, sunlit_bias)
    spikes = [
        (3, 19, 24, 1),
        (4, 18, 26, 2),
        (6, 17, 28, 2),
        (8, 17, 29, 1),
        (9, 18, 28, 1),
        (11, 18, 27, 0),
        (12, 19, 25, 0),
    ]
    # Soft dark floral core backing so spikes merge into a lush bouquet without holes
    for y in range(18, 26):
        x_lo = 4 if y < 24 else 5
        x_hi = 11 if y < 24 else 10
        for x in range(x_lo, x_hi + 1):
            cv.p(x, y, navy[1] if (x + y) % 2 == 0 else pink[0])

    for sx, y0, y1, lit in spikes:
        for y in range(y0, y1 + 1):
            pos = y - y0
            if y == y1:
                # Delicate tapered blossom tip
                col = pink[4] if lit >= 1 else navy[4]
            elif pos % 2 == 0:
                # Plump sunlit lavender floret whorl
                if lit == 2:
                    col = pink[5] if pos % 4 == 0 else navy[5]
                elif lit == 1:
                    col = pink[4] if pos % 4 == 0 else navy[4]
                else:
                    col = pink[3] if pos % 4 == 0 else navy[3]
            else:
                # Calyx & deeper violet recess between whorls
                if lit >= 1:
                    col = navy[3] if pos % 3 == 0 else pink[2]
                else:
                    col = conc[1] if pos % 3 == 0 else pink[1]
            cv.p(sx, y, col)

    # Extra side floret buds for organic breadth (x = 5, 7, 10, 13)
    floret_accents = [
        (5, 19, pink[4]), (5, 21, navy[5]), (5, 23, pink[3]), (5, 25, navy[3]), (5, 27, pink[2]),
        (7, 18, pink[5]), (7, 20, navy[4]), (7, 22, pink[4]), (7, 24, navy[5]), (7, 26, pink[3]), (7, 28, pink[1]),
        (10, 19, navy[4]), (10, 21, pink[3]), (10, 23, navy[3]), (10, 25, pink[2]), (10, 27, navy[1]),
        (13, 20, pink[2]), (13, 22, navy[2]), (13, 23, pink[0]),
    ]
    for x, y, col in floret_accents:
        cv.p(x, y, col)


def _draw_mini_herb_sprigs(cv: PixelCanvas) -> None:
    """Two small tucked herb sprigs on pegs (x=14 and x=48) for cozy farmhouse rhythm."""
    straw = [cv.c("straw", i) for i in range(6)]
    moss = [cv.c("moss", i) for i in range(6)]
    cedar = [cv.c("cedar", i) for i in range(7)]
    yel = [cv.c("yellow", i) for i in range(6)]

    # Left mini sprig (bay leaf & thyme at x = 14..15, y = 11..18)
    cv.p(14, 11, straw[4])
    cv.p(14, 12, cedar[3])
    for y, lx, col in (
        (13, 14, moss[4]), (13, 15, moss[2]),
        (14, 13, moss[3]), (14, 14, moss[2]),
        (15, 14, moss[4]), (15, 15, moss[3]),
        (16, 14, moss[3]), (17, 14, moss[1]),
    ):
        cv.p(lx, y, col)

    # Right mini sprig (dried golden yarrow / cinnamon bundle at x = 48..49, y = 11..18)
    cv.p(48, 11, straw[4])
    cv.p(48, 12, cedar[4])
    cv.p(49, 12, cedar[2])
    cv.p(48, 13, cedar[3])
    cv.p(49, 13, moss[2])
    cv.p(48, 14, moss[3])
    cv.p(49, 14, moss[1])
    cv.p(47, 15, yel[4])
    cv.p(48, 15, yel[5])
    cv.p(49, 15, yel[3])
    cv.p(48, 16, yel[4])
    cv.p(49, 16, yel[2])
    cv.p(48, 17, yel[2])


def _draw_rosemary_bundle(cv: PixelCanvas) -> None:
    """Bundle 2 (x = 16..25, y = 11..28): Woody green rosemary & silvery garden sage."""
    red = [cv.c("red", i) for i in range(6)]
    cedar = [cv.c("cedar", i) for i in range(7)]
    fol = [cv.c("foliage", i) for i in range(7)]
    mid = [cv.c("midori", i) for i in range(8)]
    cwhite = [cv.c("coolwhite", i) for i in range(6)]

    # Red butcher's twine tie at top (x = 19..21, y = 11..13)
    cv.p(20, 11, red[4])
    cv.p(19, 12, red[4])
    cv.p(20, 12, red[3])
    cv.p(21, 12, red[2])
    cv.p(18, 13, red[3])
    cv.p(19, 13, cedar[4])
    cv.p(20, 13, cedar[3])
    cv.p(21, 13, cedar[2])

    # Woody rosemary stems (y = 14..16)
    for x, col in ((18, cedar[4]), (19, fol[3]), (20, cedar[3]), (21, fol[2]), (22, cedar[2])):
        cv.p(x, 14, col)
    for x, col in ((17, fol[4]), (18, cedar[3]), (19, fol[4]), (20, fol[2]), (21, cedar[2]), (22, fol[2]), (23, fol[1])):
        cv.p(x, 15, col)

    # Deep foliage core backing (y = 16..24, x = 17..23)
    for y in range(16, 25):
        lo = 17 if y < 23 else 18
        hi = 23 if y < 23 else 22
        for x in range(lo, hi + 1):
            cv.p(x, y, fol[1] if (x + y) % 2 == 0 else mid[1])

    # Needle-textured rosemary branches + broad silvery-green sage leaves
    rosemary_px = [
        # Sunlit left sprig (x = 16..18)
        (16, 17, fol[5]), (17, 16, fol[5]), (16, 19, fol[5]), (17, 18, mid[5]),
        (16, 21, fol[4]), (17, 20, fol[5]), (16, 23, mid[4]), (17, 22, fol[4]),
        (17, 24, fol[4]), (18, 25, fol[4]), (18, 26, fol[3]),
        # Center-left rosemary needle frond (x = 18..20)
        (18, 16, fol[5]), (19, 17, fol[6]), (18, 18, fol[4]), (19, 19, mid[6]),
        (20, 18, cwhite[4]),  # Tiny pale blue-white rosemary blossom!
        (18, 20, fol[5]), (19, 21, fol[4]), (20, 20, fol[3]),
        (19, 23, mid[5]), (20, 22, fol[4]), (19, 25, fol[5]),
        (20, 24, cwhite[3]),  # Tiny blossom fleck
        (19, 27, fol[3]), (20, 26, fol[4]), (20, 28, fol[2]),
        # Center-right silvery sage & rosemary sprig (x = 21..24)
        (21, 16, mid[5]), (22, 17, mid[4]), (21, 18, fol[3]), (22, 19, mid[5]),
        (23, 18, fol[3]), (24, 19, fol[2]),
        (21, 21, mid[4]), (22, 20, fol[2]), (23, 21, mid[4]), (24, 21, fol[1]),
        (21, 23, fol[3]), (22, 22, mid[3]), (23, 23, fol[2]), (24, 23, fol[0]),
        (21, 25, mid[3]), (22, 24, fol[2]), (23, 25, fol[1]),
        (21, 26, fol[2]), (22, 26, fol[1]), (21, 27, fol[0]),
    ]
    for x, y, col in rosemary_px:
        cv.p(x, y, col)


def _draw_garlic_bulb(cv: PixelCanvas, cx: int, cy: int, sunlit_left: bool = True) -> None:
    """Sculpt one plump 3D white heirloom garlic bulb (~5x4px) with clove crease & root whiskers."""
    white = [cv.c("white", i) for i in range(7)]
    cream = [cv.c("cream", i) for i in range(7)]
    kin = [cv.c("kinari", i) for i in range(6)]
    soil = [cv.c("soil", i) for i in range(6)]
    straw = [cv.c("straw", i) for i in range(6)]

    # Stem neck joining the braid (cy - 2)
    cv.p(cx, cy - 2, straw[4] if sunlit_left else straw[3])

    # Upper bulb shoulders (cy - 1)
    cv.p(cx - 1, cy - 1, white[6] if sunlit_left else cream[5])
    cv.p(cx, cy - 1, cream[5])
    cv.p(cx + 1, cy - 1, kin[3] if sunlit_left else white[3])

    # Plump widest clove belly (cy and cy + 1, width 5px: cx-2 .. cx+2)
    cv.p(cx - 2, cy, white[5] if sunlit_left else kin[2])
    cv.p(cx - 1, cy, white[6])
    cv.p(cx, cy, kin[3])  # Subtle clove division crease!
    cv.p(cx + 1, cy, cream[5] if sunlit_left else white[4])
    cv.p(cx + 2, cy, kin[1])

    cv.p(cx - 2, cy + 1, kin[2] if sunlit_left else kin[1])
    cv.p(cx - 1, cy + 1, cream[5])
    cv.p(cx, cy + 1, kin[2])  # Clove crease continues
    cv.p(cx + 1, cy + 1, kin[3])
    cv.p(cx + 2, cy + 1, kin[0])

    # Rounded bulb base + dried root tuft (cy + 2)
    cv.p(cx - 1, cy + 2, kin[1])
    cv.p(cx, cy + 2, soil[2])
    cv.p(cx + 1, cy + 2, kin[0])
    # Tiny crisp root whisker pixel below center
    cv.p(cx, cy + 3, straw[2])


def _draw_garlic_braid(cv: PixelCanvas) -> None:
    """Bundle 3 (x = 26..37, y = 11..30): Golden straw plait of 6 plump white garlic bulbs."""
    straw = [cv.c("straw", i) for i in range(6)]
    soil = [cv.c("soil", i) for i in range(6)]

    # Braided straw hanging loop & central plait spine (x = 30..32, y = 11..27)
    for y in range(11, 28):
        phase = y % 3
        cv.p(30, y, straw[5] if phase == 0 else straw[3])
        cv.p(31, y, straw[4] if phase == 1 else straw[2])
        cv.p(32, y, straw[2] if phase == 2 else soil[2])

    # 6 Staggered plump garlic bulbs layered top-to-bottom for authentic 3/4 overlap!
    bulbs = [
        (29, 15, True),
        (34, 16, False),
        (28, 19, True),
        (34, 21, False),
        (29, 24, True),
        (32, 27, True),
    ]
    for bx, by, lit in bulbs:
        _draw_garlic_bulb(cv, bx, by, sunlit_left=lit)


def _draw_chili_pepper(cv: PixelCanvas, cx: int, cy: int, curve_dir: int) -> None:
    """Draw a single glossy curved crimson chili pepper with green calyx & bright glint."""
    red = [cv.c("red", i) for i in range(6)]
    maple = [cv.c("maple", i) for i in range(6)]
    org = [cv.c("orange", i) for i in range(6)]
    fol = [cv.c("foliage", i) for i in range(7)]

    # Green stem cap / calyx
    cv.p(cx, cy, fol[4])
    cv.p(cx + curve_dir, cy, fol[2])
    # Glossy upper shoulder with crisp orange-gold specular highlight
    cv.p(cx - 1, cy + 1, org[5] if curve_dir >= 0 else red[4])
    cv.p(cx, cy + 1, red[4])
    cv.p(cx + 1, cy + 1, red[2] if curve_dir >= 0 else maple[2])
    # Mid chili body curving slightly in curve_dir
    cv.p(cx - 1 + (0 if curve_dir < 0 else 0), cy + 2, red[4])
    cv.p(cx, cy + 2, red[3])
    cv.p(cx + 1, cy + 2, maple[2])
    # Tapered crimson lower curve & tip
    cv.p(cx + curve_dir, cy + 3, red[3])
    cv.p(cx + curve_dir + (1 if curve_dir >= 0 else 0), cy + 3, maple[1])
    cv.p(cx + curve_dir, cy + 4, red[1])


def _draw_chili_ristra(cv: PixelCanvas) -> None:
    """Bundle 4 (x = 38..47, y = 11..30): Cascading fiery red chili ristra string."""
    straw = [cv.c("straw", i) for i in range(6)]
    red = [cv.c("red", i) for i in range(6)]
    maple = [cv.c("maple", i) for i in range(6)]

    # Central hemp braid cord (x = 42..43, y = 11..25)
    for y in range(11, 26):
        cv.p(42, y, straw[4] if y % 2 == 0 else straw[3])
        cv.p(43, y, straw[2])

    # Deep crimson core between peppers so the ristra reads lush & packed
    for y in range(15, 27):
        cv.p(42, y, maple[1])
        cv.p(43, y, red[1])

    # Staggered overlapping red chilies cascading down the ristra
    peppers = [
        (41, 13, -1),
        (44, 14, 1),
        (40, 16, -1),
        (45, 17, 1),
        (41, 19, -1),
        (44, 20, 1),
        (40, 22, 1),
        (44, 23, -1),
        (42, 25, 1),
    ]
    for px, py, cdir in peppers:
        _draw_chili_pepper(cv, px, py, cdir)

    # Pointed bottom tip of the ristra at y = 30
    cv.p(42, 29, red[3])
    cv.p(43, 29, maple[1])
    cv.p(43, 30, red[1])


def _draw_chamomile_daisy(cv: PixelCanvas, cx: int, cy: int, bright: bool = True) -> None:
    """Draw a tiny crisp chamomile flower head: plump golden dome + ivory petal ring."""
    yel = [cv.c("yellow", i) for i in range(6)]
    org = [cv.c("orange", i) for i in range(6)]
    white = [cv.c("white", i) for i in range(7)]
    cream = [cv.c("cream", i) for i in range(7)]

    # Ivory-white daisy petals (cross + diagonal accents)
    petal_hi = white[6] if bright else cream[5]
    petal_sh = cream[5] if bright else white[3]
    cv.p(cx - 1, cy, petal_hi)
    cv.p(cx + 1, cy, petal_sh)
    cv.p(cx, cy - 1, petal_hi)
    cv.p(cx, cy + 1, petal_sh)
    # Plump golden chamomile cone center
    cv.p(cx, cy, yel[4] if bright else org[3])


def _draw_chamomile_bundle(cv: PixelCanvas) -> None:
    """Bundle 5 (x = 50..61, y = 11..28): Golden chamomile & feverfew blossom bouquet."""
    cream = [cv.c("cream", i) for i in range(7)]
    fol = [cv.c("foliage", i) for i in range(7)]
    moss = [cv.c("moss", i) for i in range(6)]
    yel = [cv.c("yellow", i) for i in range(6)]

    # Natural linen string tie at top (x = 53..57, y = 11..13)
    cv.p(55, 11, cream[5])
    cv.p(54, 12, cream[6])
    cv.p(55, 12, cream[4])
    cv.p(56, 12, cream[3])
    cv.hline(53, 57, 13, cream[3])
    cv.p(54, 13, cream[5])

    # Slender gathered green chamomile stems fanning downward (y = 14..20)
    for y in range(14, 21):
        spread = (y - 13) // 2
        x0 = 53 - min(2, spread)
        x1 = 57 + min(3, spread)
        for x in range(x0, x1 + 1):
            if (x + y) % 3 == 0:
                col = fol[4] if x < 56 else moss[3]
            elif (x + y) % 3 == 1:
                col = moss[4] if x < 55 else fol[2]
            else:
                col = fol[2] if x < 56 else fol[1]
            cv.p(x, y, col)

    # Leafy green dome backing under the flower cluster (y = 19..26, x = 51..59)
    for y in range(19, 27):
        lo = 51 if y < 25 else 52
        hi = 59 if y < 25 else 58
        for x in range(lo, hi + 1):
            cv.p(x, y, fol[1] if (x + y) % 2 == 0 else moss[1])

    # Feathery chamomile foliage wisps sticking out at edges
    for fx, fy, fc in (
        (50, 20, fol[4]), (50, 22, moss[3]), (60, 20, fol[2]), (60, 22, moss[2]),
        (52, 27, fol[2]), (55, 28, moss[2]), (58, 27, fol[1]),
    ):
        cv.p(fx, fy, fc)

    # 7 Distinct Chamomile Daisy Heads arranged in a rounded upside-down dome!
    daisies = [
        (52, 21, True),
        (55, 20, True),
        (58, 21, False),
        (51, 24, True),
        (54, 23, True),
        (57, 24, False),
        (55, 26, True),
    ]
    for dx, dy, br in daisies:
        _draw_chamomile_daisy(cv, dx, dy, bright=br)

    # Extra golden pollen buds tucked between daisies
    for bx, by in ((53, 25), (59, 23), (56, 22)):
        cv.p(bx, by, yel[5])


def generate_herb_drying_beam(ramps: dict[str, list[Color]]) -> Image.Image:
    cv = PixelCanvas(64, 32, ramps)
    _draw_oak_drying_beam(cv)
    _draw_lavender_bundle(cv)
    _draw_mini_herb_sprigs(cv)
    _draw_rosemary_bundle(cv)
    _draw_garlic_braid(cv)
    _draw_chili_ristra(cv)
    _draw_chamomile_bundle(cv)
    return cv.to_image()


# =============================================================================
# SPRITE 2: fm-in-braided-hearth-rug.png (4x2 = 64x32px)
# Cozy oval concentric braided country rag rug (red/cream/navy/straw/foliage
# alternating textured rope-braid rings with subtle stitch pixels & soft
# soil[0] edge outline).
# =============================================================================


def generate_braided_hearth_rug(ramps: dict[str, list[Color]]) -> Image.Image:
    cv = PixelCanvas(64, 32, ramps)

    soil = [cv.c("soil", i) for i in range(6)]
    red = [cv.c("red", i) for i in range(6)]
    aka = [cv.c("aka", i) for i in range(8)]
    cream = [cv.c("cream", i) for i in range(7)]
    kin = [cv.c("kinari", i) for i in range(6)]
    navy = [cv.c("navy", i) for i in range(6)]
    tile = [cv.c("tile", i) for i in range(7)]
    straw = [cv.c("straw", i) for i in range(6)]
    yel = [cv.c("yellow", i) for i in range(6)]
    fol = [cv.c("foliage", i) for i in range(7)]
    moss = [cv.c("moss", i) for i in range(6)]

    # 3/4 Foreshortened oval geometry: 58x26 braided body + 1px soft soil[0] edge + 1px front plush lip
    cx = 31.5
    cy = 15.0
    rx = 28.6
    ry = 12.6

    # Concentric country rag-braid ring palette definitions (outer -> inner)
    # Each band uses warm neighbor tones so the rug feels soft, woven, and walkable!
    # r = sqrt(((x - cx)/rx)^2 + ((y - cy)/ry)^2)
    def pick_band_color(r: float, theta: float, x: int, y: int, light_shift: int) -> Color:
        # Circumferential plait stitch index around the oval tangent
        # Scale stitch count by radius so stitches stay ~2-3px wide on every ring!
        circum_steps = max(10, int(round(r * 58.0)))
        ang_norm = (theta + math.pi) / (2.0 * math.pi)
        stitch_pos = ang_norm * circum_steps
        stitch_idx = int(math.floor(stitch_pos))
        plait_phase = stitch_idx % 3  # 3-strand over/under country rag braid!

        # Subtle top-left daylight vs bottom-right hearth shadow (-1, 0, +1)
        shade = light_shift
        if plait_phase == 0:
            shade += 1
        elif plait_phase == 2:
            shade -= 1

        # Band thresholds (0.0 center -> 1.0 outer edge)
        if r >= 0.84:
            # Band 1 (Outer Border): Warm Barn Red & Terracotta Rag Braid
            tones = [red[1], red[2], aka[4], red[3], aka[5], red[4]]
            idx = max(0, min(len(tones) - 1, 2 + shade))
            # Occasional calico heather fleck
            if stitch_idx % 7 == 0 and plait_phase == 1:
                return aka[5] if light_shift >= 0 else red[2]
            return tones[idx]

        if r >= 0.70:
            # Band 2: Oatmeal & Natural Cream Linen Braid
            tones = [cream[1], cream[2], cream[3], cream[4], cream[5], cream[6]]
            idx = max(1, min(len(tones) - 1, 3 + shade))
            if stitch_idx % 6 == 0 and plait_phase == 1:
                return kin[3]
            return tones[idx]

        if r >= 0.56:
            # Band 3: Deep Country Indigo / Denim Navy Rag Braid
            tones = [navy[1], navy[2], navy[3], tile[4], navy[4], navy[5]]
            idx = max(0, min(len(tones) - 1, 2 + shade))
            if stitch_idx % 5 == 0 and plait_phase == 0:
                return tile[4] if light_shift >= 0 else navy[2]
            return tones[idx]

        if r >= 0.42:
            # Band 4: Golden Harvest Straw & Honey Tweed Braid
            tones = [straw[1], straw[2], straw[3], straw[4], yel[4], straw[5]]
            idx = max(1, min(len(tones) - 1, 3 + shade))
            if stitch_idx % 5 == 2:
                return yel[3] if light_shift < 0 else straw[4]
            return tones[idx]

        if r >= 0.27:
            # Band 5: Herbal Woodland Foliage & Sage Green Braid
            tones = [fol[1], moss[2], fol[2], moss[3], fol[3], moss[4]]
            idx = max(0, min(len(tones) - 1, 3 + shade))
            return tones[idx]

        if r >= 0.14:
            # Band 6: Soft Oatmeal & Calico Inner Braid Ring
            tones = [cream[2], cream[3], cream[4], cream[5], cream[6]]
            idx = max(1, min(len(tones) - 1, 2 + shade))
            if stitch_idx % 6 == 0 and plait_phase == 1:
                return aka[5]
            if stitch_idx % 6 == 3 and plait_phase == 1:
                return tile[4]
            return tones[idx]

        # Center Medallion (r < 0.14): Cozy Braided Red & Golden Straw Hearth Core
        if r >= 0.06:
            return red[3] if plait_phase != 2 else aka[4]
        return straw[4] if x <= cx else cream[5]

    # Seam radii where subtle linen whip-stitch pixels appear intermittently
    seam_radii = (0.84, 0.70, 0.56, 0.42, 0.27, 0.14)

    # Pass 1: Paint main braided top surface of the oval rug
    inside_mask: set[tuple[int, int]] = set()
    for y in range(1, 31):
        for x in range(1, 63):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Subtle braided rope scalloping along outer boundary so edge feels hand-plaited
            theta = math.atan2(dy, dx)
            scallop = 0.012 * math.cos(theta * 28.0)
            r = math.hypot(dx, dy) - scallop

            if r <= 1.0:
                inside_mask.add((x, y))
                # Gentle 3/4 top-left illumination bias
                lit_val = -0.55 * dx - 0.65 * dy
                if lit_val > 0.32:
                    light_shift = 1
                elif lit_val < -0.35:
                    light_shift = -1
                else:
                    light_shift = 0

                col = pick_band_color(r, theta, x, y, light_shift)

                # Intermittent hand-sewn linen whip-stitch flecks along braid coil seams!
                for sr in seam_radii:
                    if abs(r - sr) < 0.024:
                        h = cv.dither_hash(x, y, 37)
                        if h % 5 == 0:
                            col = cream[5] if light_shift >= 0 else straw[3]
                        elif h % 7 == 0:
                            col = soil[2]
                        break

                cv.p(x, y, col)

    # Pass 2: 3/4 Front Plush Thickness Rim + Soft `soil[0]` Outer Edge Outline
    # First mark outer contour around `inside_mask` (4-connected boundary)
    contour_pts: list[tuple[int, int]] = []
    for y in range(0, 32):
        for x in range(0, 64):
            if (x, y) in inside_mask:
                continue
            if (
                (x - 1, y) in inside_mask
                or (x + 1, y) in inside_mask
                or (x, y - 1) in inside_mask
                or (x, y + 1) in inside_mask
            ):
                contour_pts.append((x, y))

    # Shade the 1px inner lower rim of `inside_mask` slightly deeper to show 3/4 braided thickness
    for x, y in sorted(inside_mask):
        if y > cy + 2 and (x, y + 1) not in inside_mask:
            # Lower front edge of the braided rug shows rolled rope thickness
            dx = (x - cx) / rx
            cv.p(x, y, red[1] if dx < 0.35 else red[0])

    # Paint crisp, soft 1px `soil[0]` edge outline (with `soil[1]` on sunlit top-left arc)
    for x, y in contour_pts:
        if y < cy - 3 and x < cx - 2:
            # Softest warm soil[1] on sunlit upper-left rim, soil[0] everywhere else
            cv.p(x, y, soil[1] if (x + y) % 2 == 0 else soil[0])
        else:
            cv.p(x, y, soil[0])

    # Smooth continuous 1px grounded front shadow arc (zero sawtooth teeth)
    for x in range(21, 43):
        for y in range(26, 30):
            if (x, y) in contour_pts and (x, y + 1) not in contour_pts and y >= 27:
                if y + 1 < 32:
                    cv.p_if_empty(x, y + 1, soil[0])

    # Charming hand-tucked braided rag-end tabs & tiny linen fringe knots on left & right poles!
    # Left pole braided tail tuck (x = 1..3, y = 13..17)
    cv.p(1, 14, soil[1])
    cv.p(2, 14, cream[4])
    cv.p(1, 15, straw[4])
    cv.p(2, 15, cream[5])
    cv.p(1, 16, soil[0])
    cv.p(2, 16, straw[3])

    # Right pole braided tail tuck (x = 60..62, y = 14..17)
    cv.p(61, 14, cream[3])
    cv.p(62, 14, soil[1])
    cv.p(61, 15, straw[4])
    cv.p(62, 15, cream[3])
    cv.p(61, 16, straw[2])
    cv.p(62, 16, soil[0])

    return cv.to_image()


# =============================================================================
# SPRITE 3: fm-in-barn-stall-partition.png (4x3 = 64x48px)
# 3/4 timber livestock stall divider (cedar/wood lower plank wall + upper iron
# bar grille steel, hinged latched stall gate, mounted wooden hay manger
# overflowing with golden hay straw & red salt-lick block).
# =============================================================================


def _draw_timber_post_3d(cv: PixelCanvas, x0: int, y_top: int, y_bot: int) -> None:
    """Draw a sturdy 6px-wide (x0..x0+5) 3/4 square cedar/oak barn post + iron base shoe."""
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    steel = [cv.c("steel", i) for i in range(7)]

    # 3/4 Square Beveled Post Cap (y_top .. y_top + 4)
    # Top back edge (chamfered corners at x0 and x0+5 left transparent on y_top!)
    cv.hline(x0 + 1, x0 + 4, y_top, wood[1])
    # Visible 3/4 top plane of post cap (y_top + 1 .. y_top + 2)
    cv.p(x0, y_top + 1, wood[1])
    cv.p(x0 + 1, y_top + 1, cedar[6])
    cv.p(x0 + 2, y_top + 1, cedar[5])
    cv.p(x0 + 3, y_top + 1, cedar[5])
    cv.p(x0 + 4, y_top + 1, cedar[4])
    cv.p(x0 + 5, y_top + 1, wood[0])

    cv.p(x0, y_top + 2, wood[1])
    cv.p(x0 + 1, y_top + 2, cedar[6])
    cv.p(x0 + 2, y_top + 2, cedar[6])
    cv.p(x0 + 3, y_top + 2, cedar[5])
    cv.p(x0 + 4, y_top + 2, wood[4])
    cv.p(x0 + 5, y_top + 2, wood[0])

    # Cap front lip + necking groove (y_top + 3 .. y_top + 4)
    cv.p(x0, y_top + 3, wood[0])
    cv.hline(x0 + 1, x0 + 3, y_top + 3, wood[4])
    cv.p(x0 + 4, y_top + 3, wood[2])
    cv.p(x0 + 5, y_top + 3, wood[0])

    cv.p(x0, y_top + 4, dwood[1])
    cv.hline(x0 + 1, x0 + 4, y_top + 4, dwood[2])
    cv.p(x0 + 5, y_top + 4, dwood[0])

    # Main vertical timber shaft (y_top + 5 .. y_bot - 4)
    for y in range(y_top + 5, y_bot - 3):
        grain = (y + x0) % 7
        cv.p(x0, y, wood[0] if y < 34 else dwood[0])
        cv.p(x0 + 1, y, cedar[5] if grain != 0 else cedar[4])
        cv.p(x0 + 2, y, cedar[4] if grain not in (2, 3) else wood[4])
        cv.p(x0 + 3, y, wood[4] if grain != 5 else cedar[3])
        cv.p(x0 + 4, y, wood[2] if grain != 1 else dwood[3])
        cv.p(x0 + 5, y, dwood[1])

    # Subtle carved wood knot on post shaft
    ky = y_top + 18 + (x0 % 5)
    cv.p(x0 + 2, ky, wood[2])
    cv.p(x0 + 3, ky + 1, dwood[2])

    # Heavy Wrought-Iron Post Base Shoe anchored to floor (y_bot - 3 .. y_bot)
    for y in range(y_bot - 3, y_bot + 1):
        cv.p(x0, y, steel[0])
        if y == y_bot - 3:
            cv.p(x0 + 1, y, steel[4])
            cv.p(x0 + 2, y, steel[3])
            cv.p(x0 + 3, y, steel[2])
            cv.p(x0 + 4, y, steel[1])
        elif y == y_bot:
            cv.hline(x0 + 1, x0 + 4, y, steel[0])
        else:
            cv.p(x0 + 1, y, steel[3])
            cv.p(x0 + 2, y, steel[2])
            cv.p(x0 + 3, y, steel[1])
            cv.p(x0 + 4, y, steel[1])
        cv.p(x0 + 5, y, steel[0])
    # Anchor bolt rivets on iron base shoe
    cv.p(x0 + 1, y_bot - 2, steel[5])
    cv.p(x0 + 4, y_bot - 2, steel[3])


def _draw_horizontal_rail_3d(cv: PixelCanvas, x0: int, x1: int, y_top: int) -> None:
    """Draw a 4px-tall 3/4 horizontal timber rail showing visible top ledge + front fascia."""
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]

    # Back top seam
    cv.hline(x0, x1, y_top, wood[1])
    # Sunlit 3/4 top ledge
    for x in range(x0, x1 + 1):
        cv.p(x, y_top + 1, cedar[6] if (x % 5 != 0 and x < 44) else cedar[5])
        # Front vertical fascia
        cv.p(x, y_top + 2, cedar[4] if (x // 4) % 2 == 0 else wood[4])
        # Shaded bottom lip
        cv.p(x, y_top + 3, dwood[1])


def _draw_iron_grille_bars(cv: PixelCanvas, xs: Sequence[int], y0: int, y1: int) -> None:
    """Draw forged vertical `steel` iron stall bars with iron collar sockets & air gaps."""
    steel = [cv.c("steel", i) for i in range(7)]
    for bx in xs:
        # Upper & lower forged iron collar rings where bar enters timber rails
        cv.p(bx - 1, y0, steel[1])
        cv.p(bx, y0, steel[4])
        cv.p(bx + 1, y0, steel[0])

        for y in range(y0 + 1, y1):
            # 2px forged round iron bar: sunlit left, dark iron right
            hi = steel[5] if y < (y0 + y1) // 2 else steel[4]
            sh = steel[1] if y % 4 != 0 else steel[2]
            cv.p(bx, y, hi)
            cv.p(bx + 1, y, sh)

        cv.p(bx - 1, y1, steel[1])
        cv.p(bx, y1, steel[3])
        cv.p(bx + 1, y1, steel[0])


def _draw_left_partition_wall(cv: PixelCanvas) -> None:
    """Left bay (x = 7..29): Fixed 3/4 upper iron grille + lower cedar kick-plank wall."""
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    steel = [cv.c("steel", i) for i in range(7)]

    # Upper 3/4 top header rail (y = 6..9, x = 7..29)
    _draw_horizontal_rail_3d(cv, 7, 29, 6)

    # Forged vertical `steel` iron bar grille (y = 10..21) — real transparent gaps between bars!
    _draw_iron_grille_bars(cv, (9, 13, 17, 21, 25, 28), 10, 21)

    # Middle 3/4 waist rail (y = 22..25, x = 7..29)
    _draw_horizontal_rail_3d(cv, 7, 29, 22)

    # Lower horizontal tongue-and-groove cedar plank wall (y = 26..43, x = 7..29)
    plank_seams = {30, 35, 39}
    stagger_joints = {(15, 26, 29), (23, 31, 34), (12, 36, 38), (21, 40, 42)}

    for y in range(26, 44):
        for x in range(7, 30):
            if y == 43:
                cv.p(x, y, dwood[1])
                continue
            if y in plank_seams:
                # Plank groove shadow
                cv.p(x, y, dwood[2] if x < 24 else dwood[1])
                continue
            if (y - 1) in plank_seams or y == 26:
                # Top bevel highlight of each horizontal cedar plank
                col = cedar[5] if x < 22 else cedar[4]
            else:
                # Rich warm cedar/oak grain
                g = (x // 3 + y) % 4
                if g == 0:
                    col = cedar[4]
                elif g == 1:
                    col = wood[4]
                elif g == 2:
                    col = cedar[3]
                else:
                    col = wood[3]
            # Subtle vertical shadow next to the posts
            if x == 7:
                col = wood[3]
            elif x == 29:
                col = dwood[2]
            cv.p(x, y, col)

    # Vertical board end-joints + iron nail heads
    for jx, jy0, jy1 in stagger_joints:
        cv.vline(jx, jy0, jy1, dwood[2])
        cv.p(jx - 1, jy0 + 1, steel[2])
        cv.p(jx + 1, jy0 + 1, steel[2])


def _draw_hay_manger_and_salt_lick(cv: PixelCanvas) -> None:
    """Mounted 3/4 wooden slatted hay manger overflowing with golden straw + red salt-lick."""
    straw = [cv.c("straw", i) for i in range(6)]
    yel = [cv.c("yellow", i) for i in range(6)]
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    steel = [cv.c("steel", i) for i in range(7)]
    red = [cv.c("red", i) for i in range(6)]
    brick = [cv.c("brick", i) for i in range(7)]

    # 1. Overflowing Tousled Golden Hay Mound rising out of the manger (x = 8..22, y = 13..20)
    hay_rows = {
        13: [(13, yel[5]), (14, straw[5]), (16, yel[4]), (17, straw[5])],
        14: [(11, straw[5]), (12, yel[5]), (13, straw[4]), (14, yel[5]), (15, straw[4]), (16, yel[5]), (17, straw[3]), (18, yel[4]), (19, straw[4])],
        15: [(9, yel[5]), (10, straw[5]), (11, yel[4]), (12, straw[4]), (13, yel[5]), (14, straw[3]), (15, yel[4]), (16, straw[4]), (17, yel[3]), (18, straw[3]), (19, yel[4]), (20, straw[3]), (21, straw[2])],
        16: [(8, straw[4]), (9, straw[5]), (10, yel[5]), (11, straw[3]), (12, yel[4]), (13, straw[4]), (14, yel[3]), (15, straw[5]), (16, straw[3]), (17, yel[4]), (18, straw[2]), (19, straw[4]), (20, straw[2]), (21, straw[3]), (22, straw[1])],
        17: [(8, straw[5]), (9, yel[4]), (10, straw[3]), (11, yel[5]), (12, straw[4]), (13, straw[2]), (14, yel[4]), (15, straw[3]), (16, yel[3]), (17, straw[3]), (18, straw[2]), (19, yel[3]), (20, straw[2]), (21, straw[1])],
        18: [(9, straw[4]), (10, straw[3]), (11, yel[4]), (12, straw[2]), (13, yel[4]), (14, straw[3]), (15, straw[2]), (16, straw[4]), (17, straw[2]), (18, yel[3]), (19, straw[2]), (20, straw[1])],
    }
    for y, pts in hay_rows.items():
        for x, col in pts:
            cv.p(x, y, col)

    # 2. 3/4 Slatted Wooden Hay Manger Crib mounted on front of stall (x = 8..22, y = 18..31)
    # Cast shadow beneath & right of the projecting manger onto lower planks
    cv.hline(10, 23, 31, dwood[1])
    cv.hline(11, 22, 32, dwood[2])
    for y in range(20, 31):
        cv.p(23, y, dwood[1])

    # 3/4 Top Rim of Wooden Manger Crib (y = 18..20, x = 8..22)
    cv.p(8, 18, wood[1])
    cv.p(22, 18, wood[0])
    cv.hline(8, 22, 19, cedar[6])
    cv.p(8, 19, wood[1])
    cv.p(22, 19, wood[1])
    cv.hline(8, 22, 20, wood[4])
    cv.p(8, 20, wood[0])
    cv.p(22, 20, dwood[1])
    # Wrought-iron corner mounting brackets at x=8 and x=22
    cv.p(8, 19, steel[3])
    cv.p(9, 19, steel[5])
    cv.p(21, 19, steel[3])
    cv.p(22, 19, steel[1])

    # Interior golden hay pressed inside the crib (y = 21..28, x = 9..21)
    for y in range(21, 29):
        for x in range(9, 22):
            h = (x * 3 + y * 5) % 4
            if h == 0:
                col = yel[4] if y < 25 else straw[4]
            elif h == 1:
                col = straw[4] if x < 17 else straw[3]
            elif h == 2:
                col = straw[3]
            else:
                col = straw[2]
            cv.p(x, y, col)

    # Tapered wooden crib side rails & vertical slats (x = 9, 12, 15, 18, 21)
    for y in range(21, 29):
        # Outer angled side cheeks
        cv.p(8 if y < 25 else 9, y, wood[0])
        cv.p(22 if y < 25 else 21, y, dwood[0])
        for sx in (9, 12, 15, 18, 21):
            cv.p(sx, y, cedar[5] if sx < 18 else wood[4])
            if sx < 21:
                cv.p(sx + 1, y, dwood[2])

    # Loose golden hay wisps poking out through the front slats!
    for hx, hy, hc in ((7, 21, yel[4]), (8, 22, straw[5]), (13, 24, yel[5]), (16, 26, straw[5]), (23, 21, straw[4])):
        cv.p(hx, hy, hc)

    # Bottom wooden catch-tray of the manger (y = 29..30, x = 9..21)
    cv.p(9, 29, wood[0])
    cv.hline(10, 20, 29, cedar[5])
    cv.p(21, 29, dwood[1])
    cv.hline(9, 21, 30, dwood[1])

    # 3. Mounted 3/4 Red Mineral Salt-Lick Block in Forged Iron Holder (x = 24..29, y = 24..32)
    # 3/4 Sunlit top plane of red mineral salt block (y = 24..25, x = 24..28)
    cv.hline(24, 28, 24, red[1])
    cv.p(24, 25, red[2])
    cv.p(25, 25, red[5])
    cv.p(26, 25, red[0])  # Center post-hole of the mineral salt lick!
    cv.p(27, 25, red[4])
    cv.p(28, 25, red[2])
    cv.p(29, 25, red[0])

    # Front & side crystalline mineral faces (y = 26..29, x = 24..29)
    for y in range(26, 30):
        cv.p(24, y, red[1])
        cv.p(25, y, red[4] if y == 26 else red[3])
        cv.p(26, y, brick[5] if y == 26 else red[3])
        cv.p(27, y, red[2])
        cv.p(28, y, red[1])
        cv.p(29, y, red[0])

    # Wrought-iron tray & wall bracket holding the salt-lick block (y = 30..32)
    cv.p(24, 30, steel[0])
    cv.p(25, 30, steel[4])
    cv.p(26, 30, steel[3])
    cv.p(27, 30, steel[2])
    cv.p(28, 30, steel[1])
    cv.p(29, 30, steel[0])
    cv.hline(25, 28, 31, steel[0])
    cv.hline(25, 28, 32, dwood[1])  # Bracket shadow


def _draw_right_stall_gate(cv: PixelCanvas) -> None:
    """Right bay (x = 36..56): Hinged latched livestock stall gate with Z-brace & grille."""
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    steel = [cv.c("steel", i) for i in range(7)]

    # 1px vertical clearance gap at x = 36 (between Center Post x=35 and Gate Stile x=37)
    # so the gate immediately reads as an openable swinging door!
    # Gate Top Rail sits 2px lower than the left fixed wall (y = 8..11, x = 37..56)
    _draw_horizontal_rail_3d(cv, 37, 56, 8)
    cv.vline(36, 9, 42, dwood[0])  # Crisp latch-gap shadow line

    # Left & Right Vertical Gate Stiles (x = 37..38 and x = 55..56, y = 11..42)
    for y in range(11, 43):
        cv.p(37, y, cedar[5] if y % 6 != 0 else cedar[4])
        cv.p(38, y, wood[4])
        cv.p(55, y, wood[3])
        cv.p(56, y, dwood[2])

    # Upper Gate Forged Iron Bar Grille (y = 12..21, x = 40..53) — open space above y=8!
    _draw_iron_grille_bars(cv, (40, 44, 48, 52), 12, 21)

    # Gate Middle Rail (y = 22..25, x = 37..56)
    _draw_horizontal_rail_3d(cv, 37, 56, 22)

    # Lower Gate Vertical Tongue-and-Groove Cedar Slats (y = 26..41, x = 39..54)
    for y in range(26, 42):
        for x in range(39, 55):
            rel = (x - 39) % 4
            if rel == 3:
                # Vertical board groove
                col = dwood[2]
            elif rel == 0:
                # Sunlit left edge of vertical board
                col = cedar[5] if y < 36 else cedar[4]
            elif rel == 1:
                col = cedar[4] if (y + x) % 5 != 0 else wood[4]
            else:
                col = wood[3]
            if y == 26:
                col = dwood[2]  # Tuck shadow under middle rail
            cv.p(x, y, col)

    # Gate Bottom Rail (y = 41..43, x = 37..56)
    cv.hline(37, 56, 41, cedar[5])
    cv.hline(37, 56, 42, wood[3])
    cv.hline(37, 56, 43, dwood[1])

    # Classic Barn-Door Diagonal Z-Brace (bottom-right hinge (54, 40) -> top-left latch (39, 26))
    for step in range(16):
        bx = 39 + step
        by = 26 + int(round(step * 14.0 / 15.0))
        cv.p(bx, by - 1, cedar[6] if step < 11 else cedar[5])  # Sunlit upper bevel
        cv.p(bx, by, cedar[4])                                  # Brace face
        cv.p(bx, by + 1, wood[2])                               # Brace lower chamfer
        if by + 2 <= 41:
            cv.p(bx, by + 2, dwood[1])                          # Cast shadow onto gate boards

    # Heavy Wrought-Iron Strap Hinges bolted from Right Post (x=57) across Gate (x=50..56)
    for hy in (10, 39):
        # Hinge barrel pin on seam x = 56..57
        cv.vline(57, hy - 1, hy + 2, steel[4])
        cv.vline(56, hy - 1, hy + 2, steel[1])
        # Tapered forged strap extending left onto gate rail
        for sx in range(50, 56):
            cv.p(sx, hy, steel[4] if sx in (51, 54) else steel[3])
            cv.p(sx, hy + 1, steel[1])
            cv.p(sx, hy - 1, steel[0])
        cv.p(49, hy, steel[2])
        cv.p(51, hy, steel[6])  # Bright rivet head
        cv.p(54, hy, steel[5])

    # Heavy Wrought-Iron Sliding Bolt Latch (x = 33..41, y = 22..27) spanning gate -> center post!
    # Keeper staple on Center Post (x = 33..35)
    cv.fill_rect(33, 22, 35, 25, steel[1])
    cv.p(33, 23, steel[4])
    cv.p(34, 23, steel[5])
    # Sliding bolt bar & backplate on Gate (x = 35..41)
    cv.hline(36, 41, 22, steel[0])
    cv.hline(34, 41, 23, steel[5])
    cv.hline(34, 41, 24, steel[2])
    cv.hline(37, 41, 25, steel[0])
    # Drop-handle knob hanging from bolt at x = 39, y = 25..27
    cv.p(39, 24, steel[6])
    cv.p(39, 25, steel[4])
    cv.p(39, 26, steel[3])
    cv.p(40, 26, steel[0])
    cv.p(39, 27, steel[1])


def _draw_barn_floor_threshold_and_hay(cv: PixelCanvas) -> None:
    """Grounded floor sill shadow + scattered golden straw wisps at base (y = 43..46)."""
    stone = [cv.c("stone", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    straw = [cv.c("straw", i) for i in range(6)]
    yel = [cv.c("yellow", i) for i in range(6)]

    # Grounded barn cobblestone/curb threshold & smooth contact shadow (zero comb teeth)
    for x in range(2, 62):
        cv.p(x, 45, dwood[0] if (x <= 6 or 30 <= x <= 35 or x >= 57) else stone[0])
    for x in range(7, 30):
        cv.p(x, 44, stone[1] if x % 4 != 0 else stone[2])
    for x in range(37, 57):
        cv.p(x, 44, dwood[1] if x % 3 != 0 else stone[1])
    # Solid post-shoe contact shadow pads on y = 46
    for px0, px1 in ((2, 5), (31, 34), (58, 61)):
        cv.hline(px0, px1, 46, stone[0])

    # Loose golden hay wisps spilled on the floor beneath the manger & gate!
    spilled_hay = [
        (10, 44, straw[4]), (11, 44, yel[5]), (12, 45, straw[5]), (13, 45, straw[3]),
        (15, 44, yel[4]), (16, 45, straw[4]), (17, 46, straw[3]),
        (19, 44, straw[5]), (20, 44, yel[4]), (21, 45, straw[3]),
        (42, 44, straw[4]), (43, 45, straw[3]), (49, 44, yel[4]), (50, 45, straw[3]),
    ]
    for hx, hy, hc in spilled_hay:
        cv.p(hx, hy, hc)


def generate_barn_stall_partition(ramps: dict[str, list[Color]]) -> Image.Image:
    cv = PixelCanvas(64, 48, ramps)
    _draw_left_partition_wall(cv)
    _draw_right_stall_gate(cv)
    # Draw the 3 primary 3/4 square timber posts so rails/walls mortise cleanly into them
    _draw_timber_post_3d(cv, 1, 3, 44)
    _draw_timber_post_3d(cv, 30, 3, 44)
    _draw_timber_post_3d(cv, 57, 3, 44)
    # Re-stamp foreground hardware (manger, salt lick, gate latch & strap hinges) on top
    _draw_hay_manger_and_salt_lick(cv)
    # Re-apply latch & hinge pins over post edges so iron hardware wraps naturally
    steel = [cv.c("steel", i) for i in range(7)]
    cv.fill_rect(33, 22, 35, 25, steel[1])
    cv.p(33, 23, steel[4])
    cv.p(34, 23, steel[5])
    cv.p(35, 23, steel[5])
    cv.p(35, 24, steel[2])
    for hy in (10, 39):
        cv.vline(57, hy - 1, hy + 2, steel[4])
        cv.p(58, hy, steel[2])
        cv.p(58, hy + 1, steel[0])
    _draw_barn_floor_threshold_and_hay(cv)
    return cv.to_image()


# =============================================================================
# SPRITE 4: fm-in-rocking-chair-yarn.png (2x2 = 32x32px)
# Curved-runner spindle-back wooden rocking chair (wood/cedar) draped with
# knitted shawl (red/cream) beside a round wicker basket holding colorful yarn
# balls & knitting needles (yellow/teal/pink).
# =============================================================================


def _draw_rocking_chair_3d(cv: PixelCanvas) -> None:
    """Sculpt a cozy 3/4 heirloom spindle-back rocking chair + draped knitted shawl."""
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    soil = [cv.c("soil", i) for i in range(6)]
    red = [cv.c("red", i) for i in range(6)]
    aka = [cv.c("aka", i) for i in range(8)]
    cream = [cv.c("cream", i) for i in range(7)]
    kin = [cv.c("kinari", i) for i in range(6)]

    # 1. Grounded floor contact shadow under both curved runners (y = 29..30)
    for x in range(2, 20):
        if x in (2, 3, 4, 5, 6, 7, 13, 14, 15, 16, 17, 18, 19):
            cv.p(x, 30, soil[0])
    for x in range(8, 13):
        cv.p(x, 29, soil[0])

    # 2. Arched Steam-Bent Wooden Crest Rail + Turned Post Finials (x = 3..17, y = 1..6)
    # Left & Right Backrest Stile Finials
    cv.p(3, 2, wood[1])
    cv.p(4, 1, wood[2])
    cv.p(4, 2, cedar[6])
    cv.p(3, 3, cedar[5])
    cv.p(4, 3, wood[4])

    cv.p(16, 1, wood[1])
    cv.p(16, 2, cedar[5])
    cv.p(17, 2, wood[1])

    # Curved 3/4 Crest Rail (y = 2..5, x = 5..15)
    for x in range(5, 16):
        arch = 0 if 7 <= x <= 13 else 1
        cv.p(x, 1 + arch, wood[1])           # Soft upper back edge
        cv.p(x, 2 + arch, cedar[6])          # Sunlit 3/4 top bevel
        cv.p(x, 3 + arch, cedar[4] if x < 11 else wood[4])  # Front rail face
        cv.p(x, 4 + arch, dwood[2])          # Underside lip

    # Backrest Vertical Outer Posts (x = 3..4 and x = 16..17, y = 4..15)
    for y in range(4, 16):
        cv.p(3, y, wood[1] if y % 3 == 0 else wood[2])
        cv.p(4, y, cedar[5] if y < 12 else cedar[4])
        cv.p(16, y, wood[4] if y < 12 else wood[3])
        cv.p(17, y, dwood[1])

    # 3. Delicate Turned Wooden Back Spindles (x = 6, 8, 11, 13, y = 5..14)
    # Genuine transparent air gaps between spindles so the chair silhouette breathes!
    for sx in (6, 8, 11, 13):
        for y in range(5, 15):
            # Turned spindle bead profile
            if y in (7, 11):
                col = cedar[6] if sx <= 8 else cedar[5]
            elif y in (6, 13):
                col = wood[2]
            else:
                col = cedar[4] if sx <= 8 else wood[4]
            cv.p(sx, y, col)

    # Lower Backrest Cross-Rail (y = 14, x = 4..16)
    cv.hline(4, 16, 14, wood[3])

    # 4. Cozy Hand-Knitted Fair-Isle Shawl Draped Over Right Backrest (x = 10..17, y = 2..13)
    # Wraps across the 3/4 top crest rail and hangs softly down the front!
    shawl_rows = {
        2: [(11, red[2]), (12, red[4]), (13, red[5]), (14, red[4]), (15, red[2])],
        3: [(10, red[2]), (11, red[5]), (12, aka[6]), (13, red[5]), (14, red[4]), (15, red[3]), (16, red[1])],
        4: [(10, red[1]), (11, red[4]), (12, red[4]), (13, red[3]), (14, red[3]), (15, red[2]), (16, red[0])],
        5: [(10, red[2]), (11, red[4]), (12, aka[5]), (13, red[3]), (14, red[3]), (15, red[2]), (16, red[1])],
        6: [(10, red[1]), (11, red[3]), (12, red[4]), (13, red[3]), (14, red[2]), (15, red[2]), (16, red[0])],
        # Cream & red fair-isle knitted stripe across the shawl!
        7: [(10, kin[2]), (11, cream[6]), (12, red[3]), (13, cream[6]), (14, red[3]), (15, cream[5]), (16, red[0])],
        8: [(10, cream[3]), (11, cream[5]), (12, cream[6]), (13, cream[5]), (14, cream[4]), (15, kin[2]), (16, red[0])],
        9: [(10, red[1]), (11, red[4]), (12, red[3]), (13, red[3]), (14, red[2]), (15, red[1]), (16, dwood[1])],
        10: [(11, red[2]), (12, red[3]), (13, red[2]), (14, red[2]), (15, red[0])],
        # Hand-knotted cream wool fringe tassels hanging from shawl hem (y = 11..12)
        11: [(11, cream[5]), (12, dwood[2]), (13, cream[5]), (14, dwood[2]), (15, cream[4])],
        12: [(11, cream[3]), (13, cream[4]), (15, kin[2])],
    }
    for y, pts in shawl_rows.items():
        for x, col in pts:
            cv.p(x, y, col)

    # 5. Sculpted 3/4 Contoured Seat Plane + Tufted Linen Cushion (x = 3..18, y = 15..20)
    # Quilted cream cushion sitting on the 3/4 horizontal seat plane (y = 15..18, x = 5..16)
    for y in range(15, 19):
        for x in range(5, 17):
            if y == 15:
                col = cream[6] if x < 13 else cream[5]
            elif y == 16:
                col = cream[5] if (x not in (8, 13)) else kin[2]  # Cute button tufts!
            elif y == 17:
                col = cream[6] if x < 12 else cream[4]
            else:
                col = kin[2] if x % 2 == 0 else cream[3]
            cv.p(x, y, col)

    # 3/4 Wooden Saddle-Seat Apron & Front Lip (y = 18..20, x = 3..18)
    cv.hline(4, 17, 19, cedar[5])
    cv.p(3, 19, wood[2])
    cv.p(17, 19, wood[3])
    cv.p(18, 19, dwood[1])
    cv.hline(4, 17, 20, dwood[2])

    # 6. Scrolled Wooden Armrests & Turned Arm Supports (Left x = 1..5, Right x = 16..20)
    # Left scrolled armrest (3/4 top surface + curved front knuckle)
    arm_left = [
        (2, 12, wood[2]), (3, 12, cedar[5]), (4, 12, cedar[4]),
        (1, 13, wood[2]), (2, 13, cedar[6]), (3, 13, cedar[5]), (4, 13, wood[3]),
        (1, 14, wood[1]), (2, 14, wood[4]), (3, 14, dwood[2]),
        # Turned front-left arm post (x = 3..4, y = 15..18)
        (3, 15, cedar[5]), (4, 15, wood[3]),
        (3, 16, cedar[6]), (4, 16, wood[2]),
        (3, 17, cedar[4]), (4, 17, wood[2]),
        (3, 18, wood[3]), (4, 18, dwood[2]),
    ]
    # Right scrolled armrest projecting forward to x = 16..20
    arm_right = [
        (16, 12, cedar[5]), (17, 12, cedar[4]), (18, 12, wood[1]),
        (16, 13, wood[3]), (17, 13, cedar[6]), (18, 13, cedar[5]), (19, 13, wood[2]),
        (17, 14, wood[2]), (18, 14, cedar[5]), (19, 14, wood[3]), (20, 14, dwood[1]),
        (18, 15, dwood[2]), (19, 15, dwood[1]),
        # Turned front-right arm post (x = 17..18, y = 15..18)
        (17, 15, cedar[5]), (18, 15, wood[2]),
        (17, 16, cedar[5]), (18, 16, wood[2]),
        (17, 17, cedar[4]), (18, 17, dwood[2]),
        (17, 18, wood[3]), (18, 18, dwood[1]),
    ]
    for x, y, col in arm_left + arm_right:
        cv.p(x, y, col)

    # 7. Turned Chair Legs + H-Stretcher Spindles (y = 21..27)
    # Back-left leg (x=5), Front-left leg (x=3..4), Back-right leg (x=14), Front-right leg (x=16..17)
    for y in range(21, 28):
        # Front-left leg
        cv.p(3, y, wood[1])
        cv.p(4, y, cedar[5] if y != 24 else cedar[6])
        # Back-left leg (recessed in shadow)
        if y <= 26:
            cv.p(6, y, dwood[3] if y < 24 else dwood[2])
        # Back-right leg
        if y <= 26:
            cv.p(14, y, dwood[3] if y < 24 else dwood[2])
        # Front-right leg
        cv.p(16, y, cedar[4] if y != 24 else cedar[5])
        cv.p(17, y, dwood[1])

    # Turned front stretcher cross-bar (y = 24, x = 5..15)
    for x in range(5, 16):
        cv.p(x, 24, cedar[5] if x in (8, 12) else wood[4])
        cv.p(x, 25, dwood[1])

    # 8. Two Sweeping Curved Wooden Rocking Runners (Left x=1..8, Right x=13..20, y = 25..29)
    # Left curved runner: upturned front tip at (1,26)-(2,27), belly at (3..6, 28..29), rear tail at (7..8, 26..27)
    left_runner = [
        (1, 26, cedar[6]), (1, 27, wood[2]),
        (2, 27, cedar[6]), (2, 28, wood[3]), (2, 29, dwood[1]),
        (3, 28, cedar[5]), (3, 29, wood[3]),
        (4, 28, cedar[6]), (4, 29, wood[3]),
        (5, 28, cedar[5]), (5, 29, wood[2]),
        (6, 27, cedar[4]), (6, 28, wood[3]), (6, 29, dwood[1]),
        (7, 26, cedar[4]), (7, 27, wood[2]),
        (8, 25, wood[3]), (8, 26, dwood[2]),
    ]
    # Right curved runner: parallel 3/4 sweep at x = 13..20
    right_runner = [
        (13, 26, wood[3]), (13, 27, dwood[2]),
        (14, 27, cedar[4]), (14, 28, wood[2]),
        (15, 28, cedar[5]), (15, 29, wood[3]),
        (16, 28, cedar[5]), (16, 29, wood[3]),
        (17, 28, cedar[6]), (17, 29, wood[2]),
        (18, 27, cedar[5]), (18, 28, wood[3]), (18, 29, dwood[1]),
        (19, 26, cedar[5]), (19, 27, wood[2]), (19, 28, dwood[1]),
        (20, 25, cedar[4]), (20, 26, dwood[1]),
    ]
    for x, y, col in left_runner + right_runner:
        cv.p(x, y, col)


def _draw_wicker_yarn_basket(cv: PixelCanvas) -> None:
    """Round woven wicker basket (x = 18..30, y = 12..30) with colorful yarn balls & needles."""
    straw = [cv.c("straw", i) for i in range(6)]
    cedar = [cv.c("cedar", i) for i in range(7)]
    wood = [cv.c("wood", i) for i in range(7)]
    dwood = [cv.c("darkwood", i) for i in range(6)]
    soil = [cv.c("soil", i) for i in range(6)]
    yel = [cv.c("yellow", i) for i in range(6)]
    pink = [cv.c("pink", i) for i in range(6)]
    teal = [cv.c("teal", i) for i in range(6)]
    red = [cv.c("red", i) for i in range(6)]
    steel = [cv.c("steel", i) for i in range(7)]
    cream = [cv.c("cream", i) for i in range(7)]

    # 1. Grounded floor contact shadow under the round basket base (y = 29..30, x = 20..30)
    for x in range(20, 31):
        cv.p(x, 30, soil[0])
    cv.p(30, 29, soil[0])

    # 2. Continuous Unbroken Knitting Needles (drawn BEFORE front yarn highlights if behind,
    # and shaft tips completely crisp & connected from yarn ball up to bead finials!)
    # Needle 1: rises from center pink yarn ball (24,17) up-right to (29,12) with red bead!
    needle_1 = [
        (25, 16, steel[4]),
        (26, 15, steel[5]),
        (27, 14, steel[6]),
        (28, 13, cream[6]),
        (29, 12, red[4]),    # Cute red wooden finial bead
        (30, 12, red[2]),
    ]
    # Needle 2: rises from yellow/teal yarn (26,17) up-left to (21,12) with teal bead!
    needle_2 = [
        (25, 16, steel[5]),
        (24, 15, steel[6]),
        (23, 14, cream[6]),
        (22, 13, steel[5]),
        (21, 12, teal[4]),   # Cute seafoam-teal finial bead
        (21, 13, teal[2]),
    ]
    for x, y, col in needle_1 + needle_2:
        cv.p(x, y, col)

    # 3. Three Plump 3D Wound Yarn Balls Nestled in the Basket Opening (y = 15..21)
    # Back-Center Ball: Soft Rose-Berry Pink Yarn (x = 23..27, y = 15..19)
    pink_ball = [
        (24, 15, pink[3]), (25, 15, pink[4]), (26, 15, pink[2]),
        (23, 16, pink[4]), (24, 16, pink[5]), (25, 16, pink[3]), (26, 16, pink[4]), (27, 16, pink[1]),
        (23, 17, pink[3]), (24, 17, pink[4]), (25, 17, pink[2]), (26, 17, pink[3]), (27, 17, pink[1]),
        (24, 18, pink[2]), (25, 18, pink[3]), (26, 18, pink[1]),
    ]
    # Front-Left Ball: Sunny Golden Honey Yarn (x = 20..24, y = 17..20)
    yellow_ball = [
        (21, 17, yel[4]), (22, 17, yel[5]), (23, 17, yel[3]),
        (20, 18, yel[4]), (21, 18, yel[5]), (22, 18, yel[3]), (23, 18, yel[4]), (24, 18, yel[2]),
        (20, 19, yel[3]), (21, 19, yel[4]), (22, 19, yel[5]), (23, 19, yel[3]), (24, 19, yel[1]),
        (21, 20, yel[2]), (22, 20, yel[3]), (23, 20, yel[2]),
    ]
    # Front-Right Ball: Cottage Seafoam Teal Yarn (x = 25..29, y = 17..20)
    teal_ball = [
        (26, 17, teal[4]), (27, 17, teal[5]), (28, 17, teal[3]),
        (25, 18, teal[3]), (26, 18, teal[5]), (27, 18, teal[3]), (28, 18, teal[4]), (29, 18, teal[1]),
        (25, 19, teal[4]), (26, 19, teal[3]), (27, 19, teal[4]), (28, 19, teal[2]), (29, 19, teal[1]),
        (25, 20, teal[2]), (26, 20, teal[3]), (27, 20, teal[2]), (28, 20, teal[1]),
    ]
    for x, y, col in pink_ball + yellow_ball + teal_ball:
        cv.p(x, y, col)

    # Re-anchor the needle entry pixels cleanly into the yarn balls so zero gap exists!
    cv.p(26, 15, steel[5])
    cv.p(25, 16, steel[4])
    cv.p(24, 15, steel[6])

    # 4. Round 3/4 Woven Wicker Basket Rim & Curved Belly (x = 19..30, y = 20..29)
    # Braided top rim hoop (y = 20..21, curved oval front lip)
    rim_px = [
        (19, 20, wood[2]), (20, 20, straw[5]), (30, 20, dwood[1]),
        (19, 21, wood[1]), (20, 21, straw[5]), (21, 21, cedar[6]), (22, 21, straw[5]),
        (23, 21, cedar[5]), (24, 21, straw[5]), (25, 21, cedar[5]), (26, 21, straw[4]),
        (27, 21, cedar[4]), (28, 21, straw[3]), (29, 21, wood[3]), (30, 21, dwood[1]),
        (20, 22, dwood[2]), (29, 22, dwood[2]),
    ]
    for x, y, col in rim_px:
        cv.p(x, y, col)

    # Rounded woven wicker basket body (y = 22..29) — tapered curved silhouette!
    row_bounds = {
        22: (19, 30),
        23: (19, 30),
        24: (19, 30),
        25: (19, 30),
        26: (20, 29),
        27: (20, 29),
        28: (21, 28),
        29: (22, 27),
    }
    for y, (x0, x1) in row_bounds.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = wood[2] if y < 26 else dwood[1]
            elif x == x1:
                col = dwood[1] if y < 27 else soil[0]
            elif y == 29:
                col = dwood[1]
            else:
                # Curved 3/4 wicker weave: sunlit golden straw on left, warm cedar mid, shaded wood right
                weave = (x + y) % 2
                if y == 22:
                    col = wood[3] if weave == 0 else cedar[3]
                elif x <= 23:
                    col = straw[5] if weave == 0 else cedar[4]
                elif x <= 26:
                    col = straw[4] if weave == 0 else wood[4]
                else:
                    col = cedar[3] if weave == 0 else wood[2]
            cv.p(x, y, col)

    # Braided wicker foot ring at y = 28 (x = 22..27)
    for x in range(22, 28):
        cv.p(x, 28, straw[4] if x < 25 else wood[3])

    # 5. Charming Loose Rose-Pink Yarn Strand Looping Out Over Left Basket Rim!
    yarn_trail = [
        (21, 20, pink[4]),
        (20, 21, pink[5]),
        (19, 22, pink[4]),
        (18, 23, pink[3]),
        (18, 24, pink[4]),
        (19, 25, pink[2]),
        (18, 26, pink[3]),
    ]
    for x, y, col in yarn_trail:
        cv.p(x, y, col)


def generate_rocking_chair_yarn(ramps: dict[str, list[Color]]) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)
    _draw_rocking_chair_3d(cv)
    _draw_wicker_yarn_basket(cv)
    return cv.to_image()


# =============================================================================
# CLI ENTRY POINT & STRICT IN-SCRIPT SELF-CHECK
# =============================================================================


def validate_image_strict(img: Image.Image, allowed: set[tuple[int, int, int]], name: str) -> None:
    w, h = img.size
    if w % 16 != 0 or h % 16 != 0:
        raise AssertionError(f"{name}: dimensions {w}x{h} not multiples of 16")
    opaque = 0
    pixels = img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()
    for r, g, b, a in pixels:
        if a not in (0, 255):
            raise AssertionError(f"{name}: binary alpha violation a={a}")
        if a == 255:
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                raise AssertionError(f"{name}: pure black #000000 forbidden")
            if (r, g, b) not in allowed:
                raise AssertionError(f"{name}: palette violation {(r, g, b)}")
    if opaque == 0:
        raise AssertionError(f"{name}: empty image")


def main() -> int:
    root = find_repo_root()
    default_palette = root / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
    default_out = root / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g10"

    parser = argparse.ArgumentParser(description="Generate G10 farm-valley Cozy Farmhouse Interiors C (4 sprites)")
    parser.add_argument("--out", "--out-dir", dest="out_dir", type=Path, default=default_out)
    parser.add_argument("--palette", type=Path, default=default_palette)
    args = parser.parse_args()

    ramps = load_ramps(args.palette)
    allowed_rgb = {
        (c[0], c[1], c[2])
        for cols in ramps.values()
        for c in cols
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)

    builders = [
        ("fm-in-herb-drying-beam.png", generate_herb_drying_beam),
        ("fm-in-braided-hearth-rug.png", generate_braided_hearth_rug),
        ("fm-in-barn-stall-partition.png", generate_barn_stall_partition),
        ("fm-in-rocking-chair-yarn.png", generate_rocking_chair_yarn),
    ]

    for filename, fn in builders:
        img = fn(ramps)
        validate_image_strict(img, allowed_rgb, filename)
        out_path = args.out_dir / filename
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path} ({img.width}x{img.height})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
