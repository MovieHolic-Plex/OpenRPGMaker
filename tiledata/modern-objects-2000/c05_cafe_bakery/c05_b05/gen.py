#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Batch c05_b05 (Cafe Seating 10 items).

Strict 3/4 orthographic view, locked to fable-city.json (pv=0), binary alpha (av=0),
zero pure black (#000000 = 0px), material-colored dark outlines, top-left warm light.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black in palette {name}: {h}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: list[list[tuple[int, int, int, int] | None]] = [
            [None] * w for _ in range(h)
        ]

    def px(
        self,
        x: int,
        y: int,
        color: tuple[int, int, int, int] | None,
        *,
        under: bool = False,
    ) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if under and self.grid[y][x] is not None:
                return
            self.grid[y][x] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int] | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return None

    def hline(
        self,
        x0: int,
        x1: int,
        y: int,
        color: tuple[int, int, int, int],
        *,
        under: bool = False,
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, under=under)

    def vline(
        self,
        x: int,
        y0: int,
        y1: int,
        color: tuple[int, int, int, int],
        *,
        under: bool = False,
    ) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, under=under)

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        color: tuple[int, int, int, int],
        *,
        under: bool = False,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, under=under)

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color_fn,
        *,
        under: bool = False,
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            dy = (y + 0.5 - cy) / ry
            for x in range(x_min, x_max + 1):
                dx = (x + 0.5 - cx) / rx
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    col = (
                        color_fn(x, y, dx, dy, d2)
                        if callable(color_fn)
                        else color_fn
                    )
                    if col is not None:
                        self.px(x, y, col, under=under)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat: list[tuple[int, int, int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.grid[y][x]
                flat.append((0, 0, 0, 0) if c is None else c)
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ---------------------------------------------------------------------------
# 1. mo2k-c05-cafe-tbl-round-2p (32x32, Class A)
# Parisian round white-marble bistro table on black cast-iron pedestal
# holding two lattes and croissant
# ---------------------------------------------------------------------------
def draw_tbl_round_2p() -> Canvas:
    cv = Canvas(32, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow under tripod base (shifted down-right)
    cv.ellipse(16.8, 28.2, 8.8, 2.5, sh)

    # Black cast-iron 3-claw Parisian bistro tripod base (y=24..30)
    # Rear subtle toe
    cv.hline(15, 16, 24, C("kuro", 0))
    # Left claw leg
    for x, y, c in [
        (13, 25, C("kuro", 2)), (14, 25, C("steel", 2)),
        (11, 26, C("kuro", 2)), (12, 26, C("steel", 2)), (13, 26, C("kuro", 1)),
        (9, 27, C("steel", 2)), (10, 27, C("kuro", 2)), (11, 27, C("kuro", 0)),
        (8, 28, C("kuro", 2)), (9, 28, C("kuro", 1)), (10, 28, C("kuro", 0)),
        (8, 29, C("kuro", 0)), (9, 29, C("kuro", 0)),
    ]:
        cv.px(x, y, c)
    # Right claw leg
    for x, y, c in [
        (17, 25, C("kuro", 1)), (18, 25, C("kuro", 2)),
        (18, 26, C("kuro", 0)), (19, 26, C("kuro", 2)), (20, 26, C("kuro", 1)),
        (20, 27, C("kuro", 0)), (21, 27, C("kuro", 2)), (22, 27, C("steel", 1)),
        (21, 28, C("kuro", 0)), (22, 28, C("kuro", 1)), (23, 28, C("kuro", 2)),
        (22, 29, C("kuro", 0)), (23, 29, C("kuro", 0)),
    ]:
        cv.px(x, y, c)
    # Central turned cast-iron column (x=14..17, y=16..26)
    for y in range(16, 27):
        if y <= 17:
            # Eave shadow directly under marble top
            cv.hline(14, 17, y, C("kuro", 0))
        else:
            cv.px(14, y, C("kuro", 1))
            cv.px(15, y, C("steel", 2))
            cv.px(16, y, C("kuro", 2))
            cv.px(17, y, C("kuro", 0))
    # Turned decorative iron rings on pedestal
    for ry in (20, 24):
        cv.px(13, ry, C("kuro", 1))
        cv.px(14, ry, C("steel", 3))
        cv.px(15, ry, C("steel", 4))
        cv.px(16, ry, C("kuro", 2))
        cv.px(17, ry, C("kuro", 1))
        cv.px(18, ry, C("kuro", 0))
    # Front claw foot projecting forward (y=26..30)
    cv.rect(14, 27, 17, 29, C("kuro", 1))
    cv.px(15, 27, C("steel", 3))
    cv.px(15, 28, C("steel", 2))
    cv.px(16, 28, C("kuro", 2))
    cv.hline(14, 17, 30, C("kuro", 0))

    # Brass rim front apron thickness (shifted +2px down for 2px solid edge + shadow)
    def apron_sh(x: int, y: int, dx: float, dy: float, d2: float):
        if dy < 0.0:
            return None
        if d2 > 0.86:
            return C("yellow", 0)
        if dx < -0.3:
            return C("yellow", 3)
        if dx < 0.35:
            return C("yellow", 2)
        return C("yellow", 1)

    cv.ellipse(16.0, 11.2, 13.0, 6.5, apron_sh)

    # Round Parisian Carrara white-marble tabletop (cx=16.0, cy=9.4, rx=13.0, ry=6.5 -> 26x13 px!)
    def marble_top(x: int, y: int, dx: float, dy: float, d2: float):
        # Brass perimeter bezel
        if d2 >= 0.83:
            if dx + dy < -0.25:
                return C("yellow", 4)
            if dx + dy < 0.45:
                return C("yellow", 3)
            return C("yellow", 2)
        # Subtle diagonal Carrara marble veining
        vein_a = (x + 2 * y) % 13 == 0 and (x - y) % 5 != 0
        vein_b = (2 * x + y) % 17 == 3
        if vein_a:
            return C("coolwhite", 2) if dx + dy > 0 else C("coolwhite", 3)
        if vein_b:
            return C("coolwhite", 3)
        # Smooth top-left warm white marble illumination
        lit = dx * 0.55 + dy * 0.75
        if lit < -0.32:
            return C("white", 6)
        if lit < 0.22:
            return C("white", 5)
        if lit < 0.58:
            return C("white", 4)
        return C("coolwhite", 4)

    cv.ellipse(16.0, 9.4, 13.0, 6.5, marble_top)

    # Props on marble tabletop:
    # 1) Left ceramic latte on saucer (x=6..12, y=6..10) — crisp ceramic contrast on marble
    cv.hline(7, 11, 10, C("coolwhite", 2))
    cv.rect(6, 7, 11, 9, C("coolwhite", 3))
    cv.rect(7, 6, 10, 9, C("white", 6))
    cv.px(5, 8, C("coolwhite", 2))  # cup handle
    # Rich espresso & crisp white heart latte art
    cv.rect(7, 7, 10, 8, C("wood", 2))
    cv.px(8, 7, C("white", 6))
    cv.px(9, 7, C("cream", 6))
    cv.px(8, 8, C("cream", 5))

    # 2) Right ceramic latte on saucer (x=19..25, y=5..9)
    cv.hline(20, 24, 9, C("coolwhite", 2))
    cv.rect(19, 6, 24, 8, C("coolwhite", 3))
    cv.rect(20, 5, 23, 8, C("white", 6))
    cv.px(25, 7, C("coolwhite", 2))  # handle
    cv.rect(20, 6, 23, 7, C("wood", 2))
    cv.px(21, 6, C("white", 6))
    cv.px(22, 6, C("cream", 6))
    cv.px(21, 7, C("cream", 5))
    # Tiny brass spoon beside saucer
    cv.px(18, 8, C("yellow", 4))
    cv.px(18, 9, C("yellow", 3))

    # 3) Front-center pastry plate with golden butter croissant (x=12..19, y=10..14)
    cv.hline(13, 18, 14, C("coolwhite", 2))
    cv.rect(12, 11, 19, 13, C("coolwhite", 3))
    cv.rect(13, 10, 18, 13, C("cream", 6))
    # Crescent golden croissant
    cv.hline(13, 18, 12, C("orange", 3))
    cv.px(13, 13, C("orange", 2))
    cv.px(18, 13, C("orange", 2))
    cv.px(14, 11, C("orange", 4))
    cv.px(15, 11, C("yellow", 4))
    cv.px(16, 11, C("orange", 4))
    cv.px(17, 12, C("orange", 2))

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c05-cafe-tbl-wood-2p (32x32, Class A)
# Warm oak 2-seat square cafe table with iced americano, slice of cake, and tiny bud vase
# ---------------------------------------------------------------------------
def draw_tbl_wood_2p() -> Canvas:
    cv = Canvas(32, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow connecting rear & front legs
    cv.rect(5, 27, 28, 30, sh)
    cv.rect(8, 25, 25, 27, sh)

    # Rear legs (inset cleanly at x=8..9 & x=22..23, stopping at y=26 for clear 3/4 depth!)
    for lx in (8, 22):
        cv.vline(lx, 18, 26, C("wood", 1))
        cv.vline(lx + 1, 18, 26, C("wood", 2))
        cv.px(lx + 1, 26, C("darkwood", 1))

    # Under-top apron & eave shadow
    cv.hline(5, 26, 17, C("wood", 0))
    cv.hline(5, 26, 18, C("wood", 2))

    # Front legs (reaching y=30, lit warm oak)
    for lx in (4, 25):
        cv.vline(lx, 17, 30, C("wood", 1))
        cv.vline(lx + 1, 17, 29, C("cedar", 4))
        cv.vline(lx + 2, 17, 29, C("cedar", 2))
        cv.hline(lx, lx + 2, 30, C("wood", 0))
        cv.px(lx + 1, 17, C("wood", 1))
        cv.px(lx + 2, 17, C("wood", 0))

    # Strict 3/4 rectangular tabletop (x=3..28, y=4..16: 11px top + 2px front slab!)
    # Outer vertical wood contour (strictly vertical x=3 & x=28!)
    cv.hline(4, 27, 4, C("wood", 2))
    cv.vline(3, 5, 16, C("wood", 1))
    cv.vline(28, 5, 16, C("wood", 0))
    cv.hline(3, 28, 16, C("wood", 2))
    cv.px(3, 16, C("wood", 1))
    cv.px(28, 16, C("wood", 0))

    # 11px deep warm white-oak top plane (y=5..14)
    for y in range(5, 15):
        for x in range(4, 28):
            base = C("cedar", 5) if (x + y < 22) else C("cedar", 4)
            cv.px(x, y, base)
    # Subtle horizontal joined-plank lines & natural oak grain
    for py in (8, 11):
        cv.hline(4, 27, py, C("cedar", 3))
        cv.hline(5, 14, py, C("cedar", 4))
    for gx, gy, gc in [
        (6, 6, C("cedar", 6)), (7, 6, C("cedar", 6)), (12, 7, C("cedar", 3)),
        (19, 6, C("cedar", 6)), (22, 9, C("cedar", 3)), (14, 10, C("cedar", 5)),
        (8, 13, C("cedar", 5)), (24, 13, C("cedar", 3)),
    ]:
        cv.px(gx, gy, gc)

    # Crisp 1px bright front bevel (y=15) & 1px warm slab front face (y=16)
    cv.hline(4, 20, 15, C("cedar", 6))
    cv.hline(21, 27, 15, C("cedar", 5))
    cv.hline(4, 18, 16, C("cedar", 3))
    cv.hline(19, 27, 16, C("wood", 4))

    # Props on tabletop:
    # 1) Tiny glass bud vase at back-left (x=6..9, y=1..8)
    cv.hline(7, 10, 8, C("cedar", 2))  # vase shadow on table
    cv.rect(6, 5, 8, 7, C("glass", 4))
    cv.px(6, 5, C("glass", 6))
    cv.px(6, 6, C("white", 6))
    cv.px(7, 4, C("glass", 5))
    # Stem & blossom rising above back edge
    cv.px(7, 3, C("foliage", 3))
    cv.px(6, 3, C("foliage", 5))
    cv.px(7, 2, C("pink", 4))
    cv.px(8, 2, C("pink", 5))
    cv.px(7, 1, C("pink", 5))
    cv.px(8, 1, C("yellow", 5))

    # 2) Tall Iced Americano on coaster (x=8..13, y=7..13)
    cv.hline(8, 13, 13, C("wood", 3))  # wooden coaster
    cv.hline(9, 13, 14, C("cedar", 2))
    # Clear glass & espresso + ice cubes
    cv.rect(9, 8, 12, 12, C("darkwood", 2))
    cv.vline(8, 8, 12, C("glass", 5))
    cv.vline(13, 8, 12, C("glass", 3))
    cv.hline(9, 12, 7, C("glass", 6))
    # Ice cube glints & amber espresso gradient
    cv.px(9, 9, C("coolwhite", 5))
    cv.px(11, 10, C("coolwhite", 4))
    cv.px(10, 11, C("floorwood", 3))
    cv.px(11, 12, C("wood", 3))
    # Black straw
    cv.px(12, 6, C("kuro", 1))
    cv.px(12, 5, C("kuro", 2))

    # 3) Round white plate with strawberry shortcake slice (x=16..25, y=7..13)
    cv.hline(17, 24, 13, C("cedar", 2))  # plate shadow
    cv.rect(17, 9, 24, 12, C("white", 5))
    cv.hline(18, 23, 8, C("white", 6))
    cv.vline(16, 10, 11, C("white", 6))
    cv.vline(25, 10, 11, C("coolwhite", 3))
    # Triangular strawberry shortcake slice
    cv.hline(18, 22, 11, C("cream", 6))   # bottom sponge
    cv.hline(18, 22, 10, C("red", 3))     # strawberry jam layer
    cv.hline(19, 22, 9, C("white", 6))    # top whipped cream
    cv.px(23, 10, C("cream", 4))          # cake back crust
    cv.px(23, 11, C("cream", 4))
    cv.px(20, 8, C("red", 3))             # whole strawberry on top
    cv.px(21, 8, C("red", 4))
    cv.px(20, 7, C("foliage", 4))         # tiny mint leaf
    # Silver dessert fork beside plate
    cv.vline(15, 10, 12, C("steel", 4))
    cv.px(15, 9, C("steel", 6))

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c05-cafe-tbl-comm-6p (64x32, Class A)
# Long communal live-edge walnut cafe work table with power outlet strip,
# laptops, and ceramic mugs
# ---------------------------------------------------------------------------
def draw_tbl_comm_6p() -> Canvas:
    cv = Canvas(64, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow across trestle footprint
    cv.rect(6, 27, 59, 30, sh)
    cv.rect(9, 25, 56, 27, sh)

    # Rear horizontal steel stretcher bar linking left & right A-trestles
    cv.hline(10, 53, 24, C("steel", 2))
    cv.hline(10, 53, 25, C("kuro", 1))
    # Center support post
    cv.rect(31, 18, 32, 25, C("kuro", 1))

    # Left & right industrial matte-black steel box-trestle legs (strictly vertical!)
    for (fx0, rx0) in [(6, 9), (55, 52)]:
        # Rear post (stopping at y=26 for 3/4 depth)
        cv.rect(rx0, 18, rx0 + 1, 26, C("kuro", 1))
        cv.vline(rx0 + 1, 18, 26, C("kuro", 0))
        # Connecting lower shoe bar between front & rear post
        x_lo = min(fx0, rx0)
        x_hi = max(fx0 + 2, rx0 + 1)
        cv.hline(x_lo, x_hi, 26, C("steel", 1))
        cv.hline(x_lo, x_hi, 27, C("kuro", 1))
        # Front post (reaching y=30)
        cv.vline(fx0, 18, 30, C("kuro", 0))
        cv.vline(fx0 + 1, 18, 29, C("steel", 2))
        cv.vline(fx0 + 2, 18, 29, C("kuro", 2))
        cv.vline(fx0 + 2, 18, 30, C("kuro", 0))
        cv.hline(fx0, fx0 + 2, 30, C("kuro", 0))

    # Under-slab eave shadow
    cv.hline(4, 59, 18, C("darkwood", 0))

    # Live-edge walnut slab top (x=2..61, y=4..17: 12px deep 3/4 top + 2px live-edge front!)
    # Gentle ±1px natural live-edge contour along horizontal front/back while keeping
    # vertical end cuts (x=2 and x=61) strictly vertical!
    def back_y(x: int) -> int:
        return 5 if (14 <= x <= 21 or 43 <= x <= 49) else 4

    def front_y(x: int) -> int:
        return 14 if (18 <= x <= 26 or 46 <= x <= 53) else 15

    for x in range(2, 62):
        by = back_y(x)
        fy = front_y(x)
        # Back bark outline
        cv.px(x, by, C("darkwood", 1))
        # Golden live-edge sapwood band along back & front edges
        cv.px(x, by + 1, C("cedar", 4))
        for y in range(by + 2, fy):
            # Rich dark-to-warm walnut heartwood planks
            plank = (y - 5) // 3
            grain = (x * 3 + plank * 7) % 11
            if grain == 0:
                col = C("darkwood", 5)
            elif grain in (1, 2) and x + y < 44:
                col = C("wood", 5)
            elif plank % 2 == 0:
                col = C("wood", 4) if x < 38 else C("wood", 3)
            else:
                col = C("cha", 4) if x < 34 else C("wood", 3)
            cv.px(x, y, col)
        # Sapwood golden live-edge bevel at front (fy)
        cv.px(x, fy, C("cedar", 5) if x < 42 else C("cedar", 4))
        # Solid live-edge slab front face down to y=17 (no transparent notch above y=18!)
        cv.px(x, fy + 1, C("wood", 3) if x < 40 else C("wood", 2))
        for sy in range(fy + 2, 18):
            cv.px(x, sy, C("darkwood", 2))

    # Strictly vertical walnut slab end-grain edges at x=2 and x=61
    cv.vline(2, 5, 17, C("darkwood", 1))
    cv.vline(3, 6, 15, C("wood", 4))
    cv.vline(61, 5, 17, C("darkwood", 0))

    # Center recessed brass & matte-black power outlet strip (x=17..46, y=9..10)
    cv.rect(17, 9, 46, 10, C("kuro", 1))
    cv.hline(17, 46, 8, C("yellow", 2))
    for sx in (20, 26, 33, 39, 43):
        cv.px(sx, 9, C("white", 5))
        cv.px(sx + 1, 9, C("steel", 4))
    cv.px(18, 9, C("orange", 4))  # glowing breaker LED

    # Charging cords from power strip to laptops
    cv.hline(14, 19, 8, C("kuro", 2))
    cv.hline(40, 42, 8, C("kuro", 2))

    # Props on 6-seat communal table:
    # 1) Back-left silver laptop (3/4 rear view, slim 1px Class-B lid!) (x=6..14, y=2..8)
    cv.rect(6, 2, 14, 7, C("steel", 5))
    cv.hline(6, 14, 2, C("steel", 6))
    cv.vline(6, 2, 7, C("steel", 3))
    cv.vline(14, 2, 7, C("steel", 2))
    cv.px(10, 4, C("white", 6))  # glowing lid emblem
    cv.hline(7, 14, 8, C("kuro", 1))  # laptop base hinge
    # Ceramic mug beside left laptop (x=16..18, y=5..7)
    cv.rect(16, 5, 17, 7, C("white", 6))
    cv.px(18, 6, C("white", 4))
    cv.px(16, 5, C("darkwood", 2))

    # 2) Front-left open sketchbook & teal mug (x=8..16, y=11..14)
    cv.rect(8, 11, 13, 13, C("cream", 6))
    cv.vline(10, 11, 13, C("cream", 3))  # spine
    cv.hline(8, 13, 14, C("cream", 2))
    cv.px(14, 12, C("steel", 5))         # pen
    cv.px(14, 13, C("kuro", 2))
    # Teal stoneware mug
    cv.rect(19, 11, 21, 13, C("teal", 3))
    cv.px(20, 11, C("cream", 6))
    cv.px(22, 12, C("teal", 2))

    # 3) Center glass water carafe & cups (x=28..31, y=3..8)
    cv.rect(28, 4, 30, 7, C("glass", 5))
    cv.vline(28, 3, 7, C("white", 6))
    cv.hline(28, 30, 3, C("cedar", 4))  # cork stopper
    cv.hline(29, 31, 8, C("darkwood", 2))
    # Front-center small pastry plate & cookie (x=28..33, y=11..13)
    cv.rect(28, 11, 32, 13, C("white", 5))
    cv.px(30, 11, C("floorwood", 3))
    cv.px(31, 12, C("orange", 3))

    # 4) Back-right space-grey laptop angled open toward front-left/viewer (x=41..50, y=2..8)
    # Slim dark lid + glowing code/doc screen
    cv.rect(42, 2, 50, 6, C("kuro", 1))
    cv.rect(43, 3, 49, 5, C("glass", 6))
    cv.hline(43, 49, 3, C("blue", 3))
    cv.px(45, 4, C("blue", 4))
    cv.px(47, 4, C("white", 6))
    # Keyboard deck in 3/4 view (y=7..8)
    cv.rect(40, 7, 49, 8, C("steel", 3))
    cv.hline(41, 48, 7, C("kuro", 2))

    # 5) Front-right open notebook + iced matcha latte (x=47..57, y=8..14)
    cv.rect(47, 11, 52, 13, C("white", 6))
    cv.px(48, 12, C("coolwhite", 2))
    cv.px(51, 12, C("coolwhite", 2))
    # Iced matcha glass (x=54..57, y=8..13)
    cv.rect(55, 9, 57, 12, C("green", 4))
    cv.hline(55, 57, 11, C("white", 5))  # milk layer
    cv.vline(54, 9, 12, C("glass", 6))
    cv.px(56, 7, C("kuro", 1))           # straw
    cv.px(56, 8, C("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c05-cafe-booth-sofa (48x32, Class A)
# Tufted caramel-leather cafe banquette booth sofa with warm oak trim and crisp seat depth
# ---------------------------------------------------------------------------
def draw_booth_sofa() -> Canvas:
    cv = Canvas(48, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow
    cv.rect(4, 29, 46, 30, sh)
    cv.vline(46, 25, 30, sh)

    # Strict 3/4 outer oak banquette box (x=2..45, vertical end panels x=2..4 & x=43..45)
    # 1) 4px deep flat 3/4 oak top cap rail (y=2..5)
    cv.hline(2, 45, 2, C("wood", 1))
    cv.hline(3, 44, 3, C("cedar", 5))
    cv.hline(3, 44, 4, C("cedar", 4))
    cv.hline(3, 32, 5, C("cedar", 6))
    cv.hline(33, 44, 5, C("cedar", 5))

    # 2) Vertical oak side end-cheeks (x=2..4 and x=43..45, y=3..29)
    for sx0, is_left in [(2, True), (43, False)]:
        cv.vline(sx0, 3, 29, C("wood", 1) if is_left else C("wood", 2))
        cv.vline(sx0 + 1, 3, 28, C("cedar", 5) if is_left else C("cedar", 4))
        cv.vline(sx0 + 2, 5, 28, C("wood", 2) if is_left else C("wood", 0))
        cv.hline(sx0, sx0 + 2, 29, C("darkwood", 1))

    # 3) Vertical channel-tufted caramel/cognac leather backrest (x=5..42, y=6..15)
    cv.hline(5, 42, 6, C("wood", 1))  # shadow under oak cap
    seam_xs = {11, 17, 23, 29, 35, 41}
    for y in range(7, 16):
        for x in range(5, 43):
            if x in seam_xs:
                # Deep vertical tufted channel groove
                col = C("floorwood", 0) if y >= 10 else C("floorwood", 1)
            else:
                # Position inside channel rib (0..4)
                rib_pos = (x - 5) % 6
                if y == 7:
                    col = C("orange", 5) if rib_pos in (1, 2) else C("orange", 4)
                elif y <= 9:
                    col = C("floorwood", 4) if rib_pos <= 2 else C("orange", 3)
                elif y <= 13:
                    col = C("floorwood", 3) if rib_pos <= 3 else C("floorwood", 2)
                else:
                    # Lumbar shadow meeting seat
                    col = C("floorwood", 1) if y == 15 else C("floorwood", 2)
            cv.px(x, y, col)
    # Tufted button dimple accents along y=10
    for bx in seam_xs:
        cv.px(bx, 10, C("darkwood", 0))
        if bx - 1 >= 5:
            cv.px(bx - 1, 9, C("orange", 4))

    # 4) Generous 7px deep 3/4 horizontal caramel leather seat cushion (x=5..42, y=16..22)
    #    + 2px front leather boxing (y=23..24)
    for y in range(16, 23):
        for x in range(5, 43):
            is_cushion_seam = x in (17, 30)
            if is_cushion_seam:
                col = C("floorwood", 2) if y < 22 else C("floorwood", 3)
            elif y == 16:
                col = C("floorwood", 2)
            elif y <= 18:
                col = C("floorwood", 4) if x < 34 else C("orange", 3)
            elif y <= 21:
                col = C("orange", 4) if x < 30 else C("floorwood", 4)
            else:
                # y == 22: bright rolled leather front bullnose highlight!
                col = C("orange", 5) if x < 34 else C("floorwood", 5)
            cv.px(x, y, col)

    # 2px front seat cushion thickness & stitched welt piping (y=23..24)
    cv.hline(5, 42, 23, C("floorwood", 3))
    for cx_seam in (17, 30):
        cv.px(cx_seam, 23, C("floorwood", 1))
    cv.hline(5, 42, 24, C("floorwood", 1))

    # Cozy cream-linen throw pillow tucked in left booth corner (x=6..12, y=10..18)
    cv.hline(7, 13, 18, C("floorwood", 2))  # pillow contact shadow on seat
    cv.rect(6, 11, 12, 17, C("cream", 5))
    cv.px(12, 11, C("floorwood", 3))        # soft rounded top-right pillow corner
    cv.hline(7, 11, 10, C("cream", 6))
    cv.vline(6, 11, 16, C("cream", 6))
    cv.vline(12, 12, 17, C("cream", 3))
    cv.hline(6, 12, 17, C("cream", 3))
    # Woven olive cafe stripe across pillow
    cv.hline(7, 11, 14, C("moss", 3))
    cv.px(7, 14, C("moss", 4))

    # 5) Recessed slatted warm-oak plinth base (x=5..42, y=25..29)
    cv.hline(5, 42, 25, C("darkwood", 0))  # 1px seat overhang eave shadow
    for x in range(5, 43):
        is_groove = (x % 3 == 0)
        for y in range(26, 29):
            if is_groove:
                cv.px(x, y, C("wood", 2))
            else:
                cv.px(x, y, C("cedar", 4) if (y == 26 and x < 32) else C("cedar", 3))
    cv.hline(5, 42, 29, C("kuro", 1))      # recessed dark toe-kick

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c05-cafe-chair-bentwd (16x32, Class C)
# Classic curved dark-walnut bentwood bistro cafe chair with woven cane seat
# (Strict 3/4 front view: 6px deep woven cane seat top + 4 legs with depth offset!)
# ---------------------------------------------------------------------------
def draw_chair_bentwd() -> Canvas:
    cv = Canvas(16, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow
    cv.ellipse(8.3, 28.6, 5.6, 2.0, sh)

    # Thonet No. 14 Double-Arch Steam-Bent Dark-Walnut Backrest (y=3..15)
    # Outer bentwood hoop
    cv.hline(5, 10, 3, C("wood", 4))
    cv.px(6, 3, C("wood", 5))
    cv.px(7, 3, C("wood", 5))
    cv.px(4, 4, C("wood", 4))
    cv.hline(5, 10, 4, C("darkwood", 2))
    cv.px(11, 4, C("wood", 3))
    cv.px(3, 5, C("wood", 4))
    cv.px(4, 5, C("darkwood", 2))
    cv.px(11, 5, C("darkwood", 2))
    cv.px(12, 5, C("wood", 2))
    for y in range(6, 16):
        # Left outer bent post
        cv.px(3, y, C("wood", 3) if y < 12 else C("wood", 2))
        cv.px(4, y, C("darkwood", 1))
        # Right outer bent post
        cv.px(11, y, C("wood", 2))
        cv.px(12, y, C("darkwood", 0))

    # Inner curved hairpin bentwood loop (leaving airy transparent gaps!)
    cv.hline(6, 9, 7, C("wood", 3))
    cv.px(6, 7, C("wood", 4))
    for y in range(8, 15):
        cv.px(6, y, C("wood", 2))
        cv.px(9, y, C("darkwood", 2))

    # Rear legs (x=4..5 and x=10..11, stopping higher at y=27 for 3/4 depth!)
    cv.vline(4, 22, 27, C("darkwood", 1))
    cv.vline(5, 22, 26, C("darkwood", 2))
    cv.vline(10, 22, 26, C("darkwood", 1))
    cv.vline(11, 22, 27, C("darkwood", 0))

    # Bentwood circular stretcher hoop under seat (y=24..26)
    cv.hline(4, 11, 24, C("darkwood", 2))
    cv.px(3, 25, C("wood", 2))
    cv.px(12, 25, C("darkwood", 1))
    cv.hline(4, 11, 26, C("wood", 3))
    cv.px(9, 26, C("wood", 2))
    cv.px(10, 26, C("wood", 2))

    # Front splayed slender bentwood legs (reaching y=30!)
    for y in range(21, 31):
        lx = 3 if y < 27 else 2
        rx = 12 if y < 27 else 13
        cv.px(lx, y, C("wood", 4) if y < 28 else C("wood", 3))
        cv.px(lx + 1, y, C("darkwood", 1))
        cv.px(rx - 1, y, C("wood", 2))
        cv.px(rx, y, C("darkwood", 0))

    # Round Woven Cane Seat in 3/4 Ellipse (y=14..22: 6px deep top + 2px front rim!)
    # 2px front bentwood seat apron (y=20..21)
    cv.hline(3, 12, 20, C("wood", 3))
    cv.px(3, 20, C("wood", 4))
    cv.px(12, 20, C("darkwood", 2))
    cv.hline(3, 12, 21, C("darkwood", 1))
    cv.hline(5, 10, 21, C("wood", 2))
    cv.hline(5, 10, 22, C("darkwood", 0))

    # Unbroken dark-walnut outer seat rim (rx=6.0, ry=3.3) + inner woven cane pad (rx=4.7, ry=2.2)
    cv.ellipse(
        8.0,
        17.3,
        6.0,
        3.3,
        lambda x, y, dx, dy, d2: C("wood", 4) if (dx + dy < -0.1) else C("wood", 2),
    )
    cv.ellipse(
        8.0,
        17.3,
        4.7,
        2.2,
        lambda x, y, dx, dy, d2: (
            (C("straw", 5) if dx + dy < 0.1 else C("straw", 4))
            if (x + y) % 2 == 0
            else (C("straw", 3) if dx + dy < 0.2 else C("straw", 2))
        ),
    )

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c05-cafe-chair-rattan (16x32, Class C)
# Trendy Korean-cafe oak-and-cane Cesca cantilever chair with chrome tubular frame
# (Strict 3/4 front view: 5-6px deep seat top + chrome tubular cantilever sled!)
# ---------------------------------------------------------------------------
def draw_chair_rattan() -> Canvas:
    cv = Canvas(16, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow inside cantilever footprint
    cv.rect(3, 27, 13, 30, sh)

    # Cesca Cantilever Chrome Sled Base (receding side runners + subtle shaded rear bar)
    cv.hline(5, 10, 26, C("steel", 1))
    cv.hline(5, 8, 26, C("steel", 2))
    # Left & right receding floor sled runners (from front y=29 back-inward to y=26)
    cv.px(3, 29, C("steel", 5))
    cv.px(4, 28, C("steel", 4))
    cv.px(4, 27, C("steel", 3))
    cv.px(5, 26, C("steel", 2))
    cv.px(12, 29, C("steel", 4))
    cv.px(11, 28, C("steel", 3))
    cv.px(11, 27, C("steel", 2))
    cv.px(10, 26, C("steel", 1))
    # Black floor glides on runners
    cv.px(4, 29, C("kuro", 1))
    cv.px(11, 29, C("kuro", 1))

    # Continuous front vertical chrome tubular legs dropping at x=2..3 & x=12..13 (y=20..29)
    for y in range(20, 30):
        # Left chrome tube
        cv.px(2, y, C("steel", 1))
        cv.px(3, y, C("white", 6) if y < 27 else C("steel", 5))
        # Right chrome tube
        cv.px(12, y, C("steel", 5) if y < 27 else C("steel", 4))
        cv.px(13, y, C("steel", 0))
    cv.px(3, 30, C("kuro", 1))
    cv.px(12, 30, C("kuro", 1))

    # Chrome tubular side uprights linking seat back to backrest (y=9..16)
    for y in range(9, 17):
        cv.px(2, y, C("steel", 5))
        cv.px(13, y, C("steel", 3))

    # Rounded-corner Oak & Woven Cane Backrest (x=3..12, y=4..12)
    cv.hline(4, 11, 4, C("wood", 2))
    cv.hline(4, 11, 5, C("cedar", 6))  # 3/4 top edge of oak backrest frame
    cv.vline(3, 5, 12, C("cedar", 5))
    cv.vline(12, 5, 12, C("cedar", 3))
    cv.hline(4, 11, 12, C("cedar", 3))
    cv.hline(4, 11, 13, C("wood", 1))
    # Woven rattan cane mesh inside backrest (x=4..11, y=6..11)
    for y in range(6, 12):
        for x in range(4, 12):
            if (x + y) % 2 == 0:
                cv.px(x, y, C("cream", 5) if x < 9 else C("straw", 4))
            else:
                cv.px(x, y, C("straw", 3))

    # 3/4 Oak & Woven Cane Seat (x=2..13, y=15..21: 5px deep top + 2px front oak rail!)
    cv.hline(3, 12, 15, C("cedar", 5))  # rear oak seat rail
    for y in range(16, 19):
        cv.px(2, y, C("wood", 2))
        cv.px(3, y, C("cedar", 5))
        for x in range(4, 12):
            col = C("cream", 5) if (x + y) % 2 == 0 else C("straw", 3)
            cv.px(x, y, col)
        cv.px(12, y, C("cedar", 4))
        cv.px(13, y, C("wood", 1))
    # Front oak seat border & 2px vertical rail (y=19..21)
    cv.hline(3, 12, 19, C("cedar", 6))
    cv.hline(3, 12, 20, C("cedar", 4))
    cv.hline(3, 12, 21, C("wood", 1))
    # Chrome side wrap bends at front corners of seat
    cv.px(2, 19, C("steel", 6))
    cv.px(13, 19, C("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c05-cafe-barstool-wd (16x32, Class C)
# Tall round walnut bar stool with matte-black footrest ring for cafe window counter
# ---------------------------------------------------------------------------
def draw_barstool_wd() -> Canvas:
    cv = Canvas(16, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow
    cv.ellipse(8.3, 28.5, 5.8, 2.1, sh)

    # Rear walnut legs (stopping at y=26 for crisp 3/4 depth offset!)
    for y in range(11, 27):
        cv.px(5, y, C("darkwood", 3))
        cv.px(6, y, C("darkwood", 1))
        cv.px(9, y, C("darkwood", 2))
        cv.px(10, y, C("darkwood", 0))

    # Matte-black circular steel footrest ring — curved rear arc (y=20..21)
    cv.hline(5, 10, 20, C("kuro", 2))
    cv.px(3, 21, C("kuro", 2))
    cv.px(4, 21, C("kuro", 1))
    cv.px(11, 21, C("kuro", 1))
    cv.px(12, 21, C("kuro", 0))

    # Front tall slightly splayed walnut legs (y=11..30)
    for y in range(11, 31):
        lx = 3 if y < 20 else 2
        rx = 12 if y < 20 else 13
        if y >= 29:
            # Matte-black rubber foot caps
            cv.px(lx, y, C("kuro", 2))
            cv.px(lx + 1, y, C("kuro", 0))
            cv.px(rx - 1, y, C("kuro", 1))
            cv.px(rx, y, C("kuro", 0))
        else:
            cv.px(lx, y, C("wood", 4))
            cv.px(lx + 1, y, C("wood", 2))
            cv.px(rx - 1, y, C("wood", 3))
            cv.px(rx, y, C("darkwood", 1))

    # Matte-black circular footrest ring — curved front arc in front of legs (y=22..23)
    cv.px(3, 22, C("steel", 2))
    cv.px(4, 22, C("steel", 2))
    cv.px(11, 22, C("kuro", 2))
    cv.px(12, 22, C("kuro", 1))
    cv.hline(5, 10, 23, C("steel", 2))
    cv.px(9, 23, C("kuro", 2))
    cv.px(10, 23, C("kuro", 2))
    cv.hline(5, 10, 24, C("kuro", 0))

    # Tall Round Turned Walnut Seat (y=4..11: 6px deep 3/4 ellipse top + 2px turned side!)
    def seat_side(x: int, y: int, dx: float, dy: float, d2: float):
        if dy < 0.05:
            return None
        if d2 > 0.82:
            return C("darkwood", 0)
        if dx < -0.25:
            return C("wood", 3)
        if dx < 0.35:
            return C("wood", 2)
        return C("darkwood", 2)

    cv.ellipse(8.0, 8.6, 5.6, 3.0, seat_side)

    # 6px deep 3/4 elliptical walnut seat top (y=4..9)
    def seat_top(x: int, y: int, dx: float, dy: float, d2: float):
        if d2 >= 0.78:
            return C("wood", 2) if dx + dy > 0.15 else C("wood", 4)
        lit = dx * 0.55 + dy * 0.75
        if lit < -0.25:
            return C("cedar", 5)
        if lit < 0.15:
            return C("wood", 5)
        if lit < 0.45:
            return C("wood", 4)
        return C("wood", 3)

    cv.ellipse(8.0, 6.9, 5.6, 2.9, seat_top)

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c05-cafe-window-bar (48x32, Class A)
# Slim oak window-facing cafe counter bar with 2 tucked stools, tablet stand, and iced latte
# ---------------------------------------------------------------------------
def draw_window_bar() -> Canvas:
    cv = Canvas(48, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow across bar & 2 tucked stools
    cv.rect(3, 28, 46, 30, sh)
    cv.rect(6, 26, 43, 28, sh)

    # Horizontal matte-black steel footrest bar under counter (y=25)
    cv.hline(6, 41, 24, C("steel", 2))
    cv.hline(6, 41, 25, C("kuro", 1))

    # Left & right full-depth waterfall oak panel legs (strictly vertical x=2..5 & x=42..45!)
    # Left leg (x=2..5)
    cv.vline(2, 6, 30, C("wood", 1))
    cv.vline(3, 15, 29, C("cedar", 5))
    cv.vline(4, 15, 29, C("cedar", 4))
    cv.vline(5, 16, 30, C("wood", 1))
    cv.hline(2, 5, 30, C("darkwood", 1))
    # Right leg (x=42..45 — outer border is x=45, inner leg face starts at y=16 below tabletop!)
    cv.vline(42, 16, 30, C("wood", 1))
    cv.vline(43, 15, 29, C("cedar", 4))
    cv.vline(44, 15, 29, C("cedar", 3))
    cv.vline(45, 6, 30, C("wood", 0))
    cv.hline(42, 45, 30, C("darkwood", 1))

    # 2 Tucked Round Walnut Bar Stools underneath (centers at cx=14.0 and cx=33.0)
    for scx in (14, 33):
        # Rear legs (ending at y=27)
        cv.vline(scx - 3, 21, 27, C("kuro", 1))
        cv.vline(scx + 3, 21, 27, C("kuro", 0))
        # Mini circular footrest ring (y=25..26)
        cv.hline(scx - 4, scx + 4, 26, C("kuro", 2))
        cv.hline(scx - 3, scx + 1, 26, C("steel", 2))
        # Front legs (reaching y=30)
        cv.vline(scx - 4, 21, 30, C("steel", 2))
        cv.vline(scx - 3, 28, 30, C("kuro", 0))
        cv.vline(scx + 4, 21, 30, C("kuro", 1))
        # Tucked 3/4 elliptical walnut stool seat (y=17..21, 5px deep + 1px rim at y=22!)
        cv.hline(scx - 4, scx + 4, 22, C("darkwood", 1))
        cv.hline(scx - 4, scx + 4, 21, C("wood", 2))
        for sy in range(17, 21):
            w_half = 4 if sy in (17, 20) else 5
            for sx in range(scx - w_half, scx + w_half + 1):
                if sy == 17:
                    # Shaded by counter overhang
                    col = C("darkwood", 2)
                elif sy == 18:
                    col = C("wood", 3)
                else:
                    col = C("wood", 5) if sx <= scx else C("wood", 4)
                cv.px(sx, sy, col)

    # Under-counter 1px eave shadow (y=16)
    cv.hline(6, 41, 16, C("darkwood", 0))

    # Slim Window-Facing Oak Countertop (x=2..45, y=4..15: 2px window mullion + 8px oak top + 2px nose!)
    # Matte-black window mullion / raised back rail (y=4..5)
    cv.hline(2, 45, 4, C("steel", 2))
    cv.hline(2, 45, 5, C("kuro", 1))
    # Brass power/USB outlet module centered on window rail
    cv.hline(22, 25, 5, C("yellow", 3))
    cv.px(23, 5, C("white", 5))

    # 8px deep warm white-oak tabletop surface (y=6..13, x=3..44)
    for y in range(6, 14):
        for x in range(3, 45):
            col = C("cedar", 5) if (x + y * 2 < 46) else C("cedar", 4)
            cv.px(x, y, col)
    cv.hline(3, 44, 9, C("cedar", 3))
    cv.hline(6, 22, 9, C("cedar", 4))
    cv.hline(28, 40, 11, C("cedar", 5))

    # Crisp 2px solid oak front slab nose (y=14..15)
    cv.hline(2, 34, 14, C("cedar", 6))
    cv.hline(35, 45, 14, C("cedar", 5))
    cv.hline(2, 30, 15, C("cedar", 3))
    cv.hline(31, 45, 15, C("wood", 3))
    cv.px(2, 14, C("wood", 1))
    cv.px(45, 14, C("wood", 1))
    cv.px(45, 15, C("wood", 0))

    # Countertop Props:
    # 1) Left spot: Sleek tablet on desk stand (x=10..16, y=3..11) + hot ceramic mug (x=18..20)
    cv.hline(11, 15, 11, C("steel", 3))  # aluminum stand foot
    cv.rect(10, 4, 16, 9, C("kuro", 1))  # slim 1px dark tablet bezel
    cv.rect(11, 5, 15, 8, C("glass", 6)) # glowing screen
    cv.vline(11, 5, 8, C("blue", 4))     # UI nav bar
    cv.px(13, 6, C("orange", 4))
    cv.px(14, 7, C("coolwhite", 3))
    # Ceramic mug on coaster
    cv.hline(18, 20, 11, C("wood", 3))
    cv.rect(18, 8, 20, 10, C("white", 6))
    cv.px(21, 9, C("white", 4))
    cv.px(19, 8, C("wood", 3))

    # 2) Right spot: Tall layered iced cafe latte (x=29..32, y=2..11) + open book (x=34..38)
    cv.hline(29, 32, 11, C("cedar", 2))
    cv.rect(30, 6, 31, 8, C("wood", 3))   # espresso top layer
    cv.rect(30, 9, 31, 10, C("white", 6)) # cold milk bottom layer
    cv.vline(29, 6, 10, C("glass", 6))
    cv.vline(32, 6, 10, C("glass", 4))
    cv.hline(29, 32, 5, C("white", 6))
    cv.vline(31, 2, 4, C("kuro", 1))      # black straw
    # Small open pocket hardcover book
    cv.rect(34, 8, 38, 11, C("cream", 6))
    cv.vline(36, 8, 11, C("cream", 3))
    cv.hline(34, 38, 12, C("teal", 2))

    # 3) Far-right corner: Tiny terracotta succulent pot (x=41..43, y=4..9)
    cv.rect(41, 7, 43, 9, C("brick", 4))
    cv.vline(43, 7, 9, C("brick", 2))
    cv.hline(41, 43, 6, C("foliage", 4))
    cv.px(42, 5, C("foliage", 5))
    cv.px(41, 5, C("foliage", 3))

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c05-cafe-lounge-low (32x32, Class C)
# Low minimalist walnut slat coffee table paired with low canvas sling lounge chair
# ---------------------------------------------------------------------------
def draw_lounge_low() -> Canvas:
    cv = Canvas(32, 32)
    sh = C("asphalt", 1)

    # --- Part A (Upper-Left x=2..16, y=2..23): Low Canvas Sling Lounge Chair ---
    # Ground contact shadow under lounge chair
    cv.rect(3, 20, 16, 23, sh)

    # Low folding beech/walnut rear feet (stopping higher at y=20 for 3/4 depth!)
    cv.vline(5, 17, 20, C("darkwood", 2))
    cv.vline(13, 17, 20, C("darkwood", 1))

    # Exposed wooden backrest side uprights (x=3 & x=15, y=3..11) + top wood bar (y=2..3)
    cv.hline(4, 14, 2, C("cedar", 5))
    cv.hline(4, 14, 3, C("wood", 3))
    cv.vline(3, 3, 10, C("wood", 4))
    cv.vline(15, 3, 10, C("wood", 2))

    # Reclined catenary ecru/cream duck-canvas backrest (x=4..14, y=4..11)
    # with gentle 1px hammock sag at top row (y=3..4) & terracotta lumbar pillow!
    cv.hline(6, 12, 3, C("wood", 1))  # subtle gap under wood bar showing catenary sling hang
    for y in range(4, 11):
        for x in range(4, 15):
            if x in (4, 14):
                col = C("cream", 3)
            elif x + y < 15:
                col = C("cream", 6)
            else:
                col = C("cream", 5)
            cv.px(x, y, col)

    # Cozy warm terracotta/mustard lumbar pillow resting in sling pocket (x=6..12, y=8..11)
    cv.rect(6, 8, 12, 10, C("orange", 4))
    cv.hline(6, 11, 8, C("orange", 5))
    cv.hline(6, 12, 11, C("brick", 3))

    # 5px deep 3/4 horizontal canvas seat sling projecting forward (x=4..14, y=12..16)
    for y in range(12, 17):
        for x in range(4, 15):
            if y == 12:
                col = C("cream", 3)
            elif y <= 15:
                col = C("cream", 5) if x < 12 else C("cream", 4)
            else:
                # Rolled front canvas lip over front spreader bar
                col = C("cream", 6) if x < 12 else C("cream", 5)
            cv.px(x, y, col)

    # Flat wooden armrests in 3/4 view (x=2..3 & x=15..16, y=10..15)
    for ax, is_l in [(2, True), (15, False)]:
        cv.rect(ax, 10, ax + 1, 14, C("cedar", 5) if is_l else C("cedar", 4))
        cv.vline(ax if is_l else ax + 1, 10, 14, C("wood", 2))
        cv.px(ax + (1 if is_l else 0), 10, C("cedar", 6))
        cv.px(ax, 15, C("wood", 1))
        cv.px(ax + 1, 15, C("wood", 2))

    # Front wooden seat spreader bar (y=17) & low A-frame front legs (reaching y=23)
    cv.hline(3, 15, 17, C("wood", 3))
    cv.px(3, 17, C("steel", 5))   # stainless folding hinge rivet
    cv.px(15, 17, C("steel", 4))
    for lx, is_l in [(3, True), (14, False)]:
        cv.vline(lx, 18, 23, C("wood", 4) if is_l else C("wood", 3))
        cv.vline(lx + 1, 18, 23, C("darkwood", 1))

    # --- Part B (Lower-Right x=13..29, y=15..30): Low Minimalist Walnut Slat Coffee Table ---
    # Ground contact shadow under low slat table
    cv.rect(14, 27, 30, 30, sh)

    # Low walnut rear legs (stopping at y=27)
    cv.vline(16, 24, 27, C("darkwood", 2))
    cv.vline(26, 24, 27, C("darkwood", 1))

    # Low walnut front legs (reaching y=30)
    for lx in (14, 27):
        cv.vline(lx, 24, 30, C("wood", 4))
        cv.vline(lx + 1, 24, 30, C("darkwood", 1))
    # Under-table shadow rail (y=24)
    cv.hline(15, 28, 24, C("darkwood", 0))

    # Strict 3/4 rectangular slatted walnut tabletop (x=13..29, y=15..23: 8px top + 1px front bevel!)
    # End batten rails (strictly vertical x=13 & x=29)
    cv.vline(13, 15, 23, C("darkwood", 1))
    cv.vline(14, 15, 22, C("wood", 5))
    cv.vline(28, 15, 22, C("wood", 3))
    cv.vline(29, 15, 23, C("darkwood", 0))

    # 4 horizontal walnut slats across y=15..22 with 1px dark slat gaps
    for sy, slat_col, hi_col in [
        (15, C("wood", 4), C("wood", 5)),
        (17, C("wood", 4), C("cedar", 4)),
        (19, C("wood", 4), C("wood", 5)),
        (21, C("wood", 3), C("wood", 4)),
    ]:
        cv.hline(15, 27, sy, hi_col)
        cv.hline(22, 27, sy, slat_col)
        cv.hline(15, 27, sy + 1, C("darkwood", 2) if sy < 21 else C("wood", 4))
    # Crisp 1px front bevel edge at y=23
    cv.hline(14, 28, 23, C("wood", 2))
    cv.hline(14, 22, 22, C("cedar", 4))

    # Minimalist indie-cafe props on the low walnut slat table:
    # 1) Matte-black pour-over drip server / camp mug (x=16..19, y=13..18)
    cv.rect(16, 14, 19, 17, C("kuro", 2))
    cv.vline(16, 14, 17, C("steel", 3))
    cv.hline(16, 19, 13, C("white", 5))
    cv.px(17, 15, C("floorwood", 3))  # warm amber coffee window
    cv.px(18, 15, C("floorwood", 4))
    cv.px(20, 15, C("kuro", 1))       # handle
    cv.hline(16, 19, 18, C("darkwood", 1))

    # 2) Ceramic saucer with caramelized canele/financier pastry (x=22..26, y=17..20)
    cv.rect(22, 18, 26, 20, C("cream", 5))
    cv.hline(23, 25, 17, C("white", 6))
    cv.rect(23, 17, 25, 19, C("floorwood", 3))
    cv.px(24, 17, C("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c05-cafe-high-table (32x32, Class C)
# Tall slim espresso-bar standing round table holding a tiny espresso cup and pastry napkin
# ---------------------------------------------------------------------------
def draw_high_table() -> Canvas:
    cv = Canvas(32, 32)
    sh = C("asphalt", 1)

    # Ground contact shadow shifted down-right under disc base
    cv.ellipse(16.6, 28.4, 7.2, 2.3, sh)

    # Heavy circular matte-black & brushed-steel disc base (5px deep 3/4 ellipse y=25..30!)
    def disc_base(x: int, y: int, dx: float, dy: float, d2: float):
        if y == 30 or (d2 >= 0.78 and dy > 0.1):
            return C("kuro", 0)
        if dx + dy < -0.25:
            return C("steel", 3)
        if dx + dy < 0.25:
            return C("kuro", 3)
        return C("kuro", 1)

    cv.ellipse(15.5, 27.6, 6.6, 2.4, disc_base)

    # Tall slim standing column (x=14..17, y=13..27 — 15px exposed drop!)
    # Circular chrome footrest ring — rear half (y=21)
    cv.hline(12, 19, 21, C("steel", 2))
    cv.px(11, 22, C("steel", 3))
    cv.px(20, 22, C("steel", 1))

    for y in range(13, 28):
        if y <= 14:
            # Under-top dark collar
            cv.hline(14, 17, y, C("kuro", 0) if y == 13 else C("kuro", 1))
        else:
            cv.px(14, y, C("steel", 1))
            cv.px(15, y, C("steel", 5))
            cv.px(16, y, C("steel", 3))
            cv.px(17, y, C("kuro", 0))

    # Brass purse/jacket hook under collar on left (x=12..13, y=14..15)
    cv.px(13, 14, C("yellow", 3))
    cv.px(12, 15, C("yellow", 4))
    cv.px(13, 15, C("yellow", 2))

    # Circular chrome footrest ring — front half (y=23)
    cv.hline(12, 19, 23, C("steel", 4))
    cv.hline(13, 16, 23, C("white", 6))
    cv.hline(13, 18, 24, C("kuro", 1))

    # Slim Standing Round Dark-Walnut & Brass Tabletop (smooth curve, zero 1px top spur!)
    def high_rim(x: int, y: int, dx: float, dy: float, d2: float):
        if dy < 0:
            return None
        if d2 > 0.82:
            return C("darkwood", 0)
        if dx < -0.2:
            return C("yellow", 3)
        if dx < 0.35:
            return C("yellow", 2)
        return C("wood", 2)

    cv.ellipse(15.5, 8.8, 9.4, 4.4, high_rim)

    def high_top(x: int, y: int, dx: float, dy: float, d2: float):
        # Satin-brass outer rim around dark-walnut espresso tabletop
        if d2 >= 0.80:
            return C("yellow", 4) if (dx + dy < 0.0) else C("yellow", 2)
        grain = (x + y * 3) % 7
        lit = dx * 0.55 + dy * 0.75
        if grain == 0 and lit < 0.3:
            return C("cedar", 4)
        if lit < -0.22:
            return C("wood", 5)
        if lit < 0.30:
            return C("wood", 4)
        return C("wood", 3)

    cv.ellipse(15.5, 7.2, 9.4, 4.4, high_top)

    # Espresso-Bar Props on Standing High Table:
    # 1) Folded white pastry napkin + biscotti on left (x=9..14, y=5..9)
    cv.rect(9, 6, 13, 8, C("white", 6))
    cv.hline(9, 13, 9, C("coolwhite", 3))
    cv.px(9, 8, C("red", 3))       # classic Italian espresso-bar red stripe
    cv.px(10, 8, C("red", 3))
    cv.hline(10, 12, 7, C("orange", 4))  # golden almond biscotti
    cv.px(12, 7, C("cream", 6))

    # 2) Tiny demitasse white porcelain espresso cup & saucer on right (x=16..20, y=5..8)
    cv.hline(16, 20, 8, C("coolwhite", 3))
    cv.rect(16, 5, 19, 7, C("white", 6))
    cv.px(20, 6, C("white", 4))    # tiny handle
    cv.px(17, 5, C("darkwood", 2)) # rich dark espresso
    cv.px(18, 5, C("orange", 3))   # tiger crema
    cv.px(15, 8, C("steel", 6))    # miniature demitasse spoon

    return cv


ITEMS = [
    ("mo2k-c05-cafe-tbl-round-2p", "Class A (2x2)", draw_tbl_round_2p),
    ("mo2k-c05-cafe-tbl-wood-2p", "Class A (2x2)", draw_tbl_wood_2p),
    ("mo2k-c05-cafe-tbl-comm-6p", "Class A (4x2)", draw_tbl_comm_6p),
    ("mo2k-c05-cafe-booth-sofa", "Class A (3x2)", draw_booth_sofa),
    ("mo2k-c05-cafe-chair-bentwd", "Class C (1x2)", draw_chair_bentwd),
    ("mo2k-c05-cafe-chair-rattan", "Class C (1x2)", draw_chair_rattan),
    ("mo2k-c05-cafe-barstool-wd", "Class C (1x2)", draw_barstool_wd),
    ("mo2k-c05-cafe-window-bar", "Class A (3x2)", draw_window_bar),
    ("mo2k-c05-cafe-lounge-low", "Class C (2x2)", draw_lounge_low),
    ("mo2k-c05-cafe-high-table", "Class C (2x2)", draw_high_table),
]


def render_preview_4x(written: list[tuple[str, str, Path]]) -> None:
    """Render true 4x nearest-neighbor inspection sheet (no downscaling)."""
    cols = 5
    rows = 2
    cell_w = 284
    cell_h = 200
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 29, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, cls_tag, sp_path) in enumerate(written):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        # Card background (split dark slate + warm cafe floor swatch)
        draw.rectangle(
            [x0 + 6, y0 + 26, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(44, 49, 62, 255),
            outline=(78, 86, 106, 255),
        )
        short = item_id.replace("mo2k-c05-", "")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {short} [{cls_tag}]", fill=(235, 240, 248, 255))

        im = Image.open(sp_path).convert("RGBA")
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 26 + ((cell_h - 32) - im4.height) // 2

        # Draw subtle 16px*4 (=64px) tile grid behind the 4x sprite for scale & alignment check
        draw.rectangle(
            [px - 1, py - 1, px + im4.width, py + im4.height],
            outline=(66, 74, 92, 255),
        )
        for gx in range(64, im4.width, 64):
            draw.line([(px + gx, py), (px + gx, py + im4.height - 1)], fill=(58, 65, 82, 255))
        for gy in range(64, im4.height, 64):
            draw.line([(px, py + gy), (px + im4.width - 1, py + gy)], fill=(58, 65, 82, 255))

        sheet.alpha_composite(im4, (px, py))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, str, Path]] = []
    for item_id, cls_tag, fn in ITEMS:
        cv = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        written.append((item_id, cls_tag, out_path))
    render_preview_4x(written)
    print(f"Generated {len(written)} sprites -> {PIECES_DIR}")
    print(f"Rendered 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
