#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 8 — Korean 2-Story Street Sangga Buildings & Props (Pure 1-Pass).

Generates 6 1x pixel-art PNGs strictly locked to `palettes/fable-city.json`:
  1. mc-bld-kr-bunsik.png        (64x96) — 1F Bunsik & 2F Oneroom Villa Sangga
  2. mc-bld-kr-chicken.png       (64x96) — 1F Fried Chicken Hof & 2F Billiard Hall
  3. mc-bld-kr-pharmacy.png      (64x96) — 1F Pharmacy & 2F Internal Medicine Clinic
  4. mc-bld-kr-salon.png         (64x96) — 1F Hair Salon & 2F Pastel Nail Studio
  5. mc-prop-kr-bungeoppang-cart.png (48x32) — Winter Bungeoppang & Odeng Street Cart
  6. mc-prop-kr-parcel-lockers.png   (32x32) — Unmanned Parcel Locker & Clothing Bin
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-kr-street" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: Color, fill: Color | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        shadow: Color | None = None,
    ) -> None:
        if shadow is not None:
            for dy, line in enumerate(rows):
                for dx, ch in enumerate(line):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, line in enumerate(rows):
            for dx, ch in enumerate(line):
                if ch == "#":
                    self.p(x0 + dx, y0 + dy, fg)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path, format="PNG")


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# Pixel Hangul & Icon Glyphs
GLYPH_BUN = [
    ".#...#.",
    ".#####.",
    ".#...#.",
    ".#####.",
    ".......",
    "#######",
    "...#...",
    ".#.....",
    ".#####.",
]
GLYPH_SIK = [
    "..#...#",
    ".#.#..#",
    "#...#.#",
    "#...#.#",
    "......#",
    ".######",
    "......#",
    "......#",
    "......#",
]
GLYPH_DANG = [
    "####..#.",
    "#.....#.",
    "#.....##",
    "####..#.",
    "........",
    ".#####..",
    "#.....#.",
    ".#####..",
]
GLYPH_GU = [
    ".#####.",
    ".....#.",
    ".....#.",
    ".......",
    "#######",
    "...#...",
    "...#...",
    "...#...",
]
GLYPH_CHI = [
    "..##..#",
    "#####.#",
    "..#...#",
    ".#.#..#",
    "#...#.#",
    "#...#.#",
    "......#",
    "......#",
]
GLYPH_KIN = [
    "####..#",
    "...#..#",
    "####..#",
    "...#..#",
    "......#",
    ".#.....",
    ".#.....",
    ".######",
]
GLYPH_HO = [
    "..###..",
    "#######",
    "..###..",
    ".#...#.",
    "..###..",
    "...#...",
    "#######",
    ".......",
]
GLYPH_PEU = [
    "#######",
    ".#...#.",
    ".#...#.",
    ".#...#.",
    "#######",
    ".......",
    "#######",
    ".......",
]
GLYPH_NAE = [
    "#....#.#",
    "#....#.#",
    "#....#.#",
    "#....###",
    "#....#.#",
    "####.#.#",
    ".....#.#",
]
GLYPH_GWA = [
    "####..#.",
    "...#..#.",
    "...#..#.",
    "..#...##",
    "..#...#.",
    "######..",
    "......#.",
]
GLYPH_YAK = [
    ".##..#..",
    "#..#.###",
    "#..#.#..",
    ".##..###",
    ".....#..",
    ".######.",
    "......#.",
    "......#.",
]
GLYPH_GUK = [
    ".######.",
    "......#.",
    "......#.",
    "########",
    "....#...",
    ".######.",
    "......#.",
    "......#.",
]
GLYPH_MI = [
    "#####.#",
    "#...#.#",
    "#...#.#",
    "#...#.#",
    "#...#.#",
    "#####.#",
    "......#",
    "......#",
    "......#",
]
GLYPH_YONG = [
    "..###..",
    ".#...#.",
    "..###..",
    ".#...#.",
    "#######",
    ".......",
    "..###..",
    ".#...#.",
    "..###..",
]
GLYPH_SIL = [
    "..#...#",
    ".#.#..#",
    "#...#.#",
    "......#",
    ".######",
    "......#",
    ".######",
    ".#.....",
    ".######",
]


def draw_recessed_roof_shell(
    cv: Canvas,
    parapet_ramp: str,
    floor_fn,
    top_y: int = 5,
    south_y: int = 21,
) -> None:
    """Draw 3/4 flat roof parapet shell (x=2..61, y=top_y..24) with stepped corner piers."""
    dark = C(parapet_ramp, 0)
    mid_d = C(parapet_ramp, 1)
    mid = C(parapet_ramp, 3)
    light = C(parapet_ramp, 5)
    hi = C(parapet_ramp, 6) if len(R[parapet_ramp]) > 6 else C(parapet_ramp, 5)

    # Stepped corner piers (x=2..6 and x=57..61 rise 1px higher for organic silhouette)
    cv.box(2, top_y - 1, 6, top_y + 2, dark, light)
    cv.hline(3, 5, top_y, hi)
    cv.box(57, top_y - 1, 61, top_y + 2, dark, light)
    cv.hline(58, 60, top_y, hi)

    # North parapet top coping (x=6..57, y=top_y..top_y+1) & inner north wall (y=top_y+2..top_y+4)
    cv.hline(6, 57, top_y, dark)
    cv.hline(6, 57, top_y + 1, hi)
    for x in range(12, 56, 9):
        cv.p(x, top_y + 1, mid)
    cv.hline(5, 58, top_y + 2, mid)
    cv.hline(5, 58, top_y + 3, mid_d)
    cv.hline(5, 58, top_y + 4, dark)

    # Side parapets (x=2..4 and x=59..61)
    for y in range(top_y + 2, south_y):
        cv.p(2, y, dark)
        cv.p(3, y, hi if y % 7 != 0 else mid)
        cv.p(4, y, mid_d)
        cv.p(59, y, mid)
        cv.p(60, y, light if y % 7 != 0 else mid)
        cv.p(61, y, dark)

    # Roof deck interior (x=5..58, y=top_y+5..south_y-1)
    for y in range(top_y + 5, south_y):
        for x in range(5, 59):
            cv.p(x, y, floor_fn(x, y))
    # Subtle north & west parapet shadow on roof deck
    for x in range(5, 59):
        cv.p(x, top_y + 5, floor_fn(x, top_y + 5, shade=-1))
    for y in range(top_y + 5, south_y):
        cv.p(5, y, floor_fn(5, y, shade=-1))

    # South front parapet coping & overhang lip (y=south_y..24)
    cv.hline(2, 61, south_y, dark)
    cv.hline(3, 60, south_y + 1, hi)
    for x in range(10, 58, 12):
        cv.p(x, south_y + 1, mid)
    cv.hline(2, 61, south_y + 2, mid)
    cv.hline(2, 61, south_y + 3, mid_d)
    cv.p(2, south_y + 1, dark)
    cv.p(61, south_y + 1, dark)
    cv.p(2, south_y + 2, dark)
    cv.p(61, south_y + 2, dark)
    cv.p(2, south_y + 3, dark)
    cv.p(61, south_y + 3, dark)


def draw_ac_unit(cv: Canvas, x0: int, y0: int, w: int = 12, h: int = 9) -> None:
    """3/4 outdoor AC condenser unit."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    # Cast shadow
    cv.rect(x0 + 1, y1 + 1, x1 + 1, y1 + 1, C("kuro", 0))
    # Top 3/4 lid (2px)
    cv.hline(x0 + 1, x1 - 1, y0, C("steel", 1))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("coolwhite", 5))
    # Body
    cv.box(x0, y0 + 2, x1, y1, C("steel", 1), C("coolwhite", 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 3, C("white", 6))
    # Circular fan grille on left
    fx, fy = x0 + 4, y0 + 5
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.p(fx + dx, fy + dy, C("kuro", 1 if (dx + dy) % 2 == 0 else 2))
    cv.p(fx, fy, C("steel", 4))
    # Louvers on right
    for ly in range(y0 + 4, y1 - 1, 2):
        cv.hline(x0 + 8, x1 - 2, ly, C("steel", 2))
    cv.p(x1 - 2, y0 + 3, C("blue", 3))


# ==============================================================================
# 1. mc-bld-kr-bunsik.png (64x96)
# ==============================================================================
def build_bunsik() -> Canvas:
    cv = Canvas(64, 96)

    def urethane_floor(x: int, y: int, shade: int = 0) -> Color:
        if (x - 5) % 11 == 0 or (y - 9) % 6 == 0:
            return C("midori", max(1, 2 + shade))
        n = _hnoise(x, y, 11)
        idx = 4 if n < 150 else (5 if n < 215 else 3)
        idx = max(1, min(6, idx + shade))
        return C("midori", idx) if n % 3 != 0 else C("green", max(1, min(4, idx - 1)))

    draw_recessed_roof_shell(cv, "concrete", urethane_floor, top_y=5, south_y=21)

    # Drain grate on roof
    cv.rect(6, 18, 9, 19, C("kuro", 1))
    cv.p(7, 18, C("steel", 3))
    cv.p(8, 19, C("steel", 3))

    # Round Blue PE Water Tank (물탱크) at x=9..21, y=1..18 (protrudes above parapet!)
    cv.rect(10, 18, 22, 19, C("midori", 1))  # shadow on urethane
    for y in range(3, 18):
        for x in range(9, 22):
            dx = x - 9
            if y == 3 and (dx < 2 or dx > 10):
                continue
            if dx in (0, 12):
                col = C("blue", 0)
            elif dx in (1, 2):
                col = C("blue", 3)
            elif dx in (3, 4, 5):
                col = C("blue", 5 if dx == 4 else 4)
            elif dx in (6, 7, 8):
                col = C("blue", 3)
            elif dx in (9, 10):
                col = C("blue", 2)
            else:
                col = C("blue", 1)
            # Horizontal reinforcement ribs
            if y in (7, 11, 15) and 0 < dx < 12:
                col = C("blue", min(5, (4 if dx < 7 else 2)))
            cv.p(x, y, col)
    # Top manhole lid & dome (y=1..3)
    cv.hline(12, 18, 1, C("blue", 0))
    cv.hline(11, 19, 2, C("blue", 4))
    cv.hline(13, 16, 2, C("blue", 5))
    cv.p(10, 2, C("blue", 0))
    cv.p(20, 2, C("blue", 0))
    cv.hline(9, 21, 18, C("blue", 0))
    # Outlet PVC pipe along roof floor
    cv.hline(22, 27, 16, C("steel", 5))
    cv.hline(22, 27, 17, C("steel", 2))

    # Small rooftop utility box (x=29..37, y=12..18)
    cv.rect(30, 18, 38, 19, C("midori", 1))
    cv.box(29, 12, 37, 18, C("steel", 0), C("steel", 4))
    cv.hline(30, 36, 13, C("steel", 6))
    cv.rect(31, 15, 33, 16, C("orange", 4))
    cv.p(35, 15, C("green", 4))

    # Galvanized kitchen exhaust vent pipe (x=46..53, y=1..19) protruding at top!
    cv.rect(47, 18, 55, 19, C("midori", 1))
    # Conical rain cap y=1..4
    cv.hline(48, 51, 1, C("steel", 1))
    cv.hline(46, 53, 2, C("steel", 6))
    cv.hline(45, 54, 3, C("steel", 4))
    cv.hline(46, 53, 4, C("steel", 1))
    for y in range(5, 19):
        for x, si in [(47, 1), (48, 4), (49, 6), (50, 5), (51, 3), (52, 1)]:
            if y in (9, 14) and x not in (47, 52):
                si = max(1, si - 1)
            cv.p(x, y, C("steel", si))
    cv.box(46, 16, 53, 19, C("steel", 0), C("steel", 3))

    # 2nd Floor (y=25..57): Red-Brick Oneroom Villa
    cv.hline(2, 61, 25, C("brick", 0))
    for y in range(26, 58):
        row_idx = (y - 26) // 3
        is_mortar_h = (y - 26) % 3 == 0
        offset = 3 if row_idx % 2 else 0
        for x in range(2, 62):
            if x in (2, 61):
                cv.p(x, y, C("brick", 0))
                continue
            if y == 26:
                cv.p(x, y, C("brick", 1))
                continue
            is_mortar_v = ((x + offset) % 6 == 0)
            if is_mortar_h or is_mortar_v:
                cv.p(x, y, C("brick", 2) if (x + y) % 3 else C("stone", 3))
            else:
                n = _hnoise(x // 2, row_idx, 31)
                b_idx = 3 if n < 95 else (4 if n < 190 else (5 if n < 235 else 2))
                cv.p(x, y, C("brick", b_idx))

    # Vertical PVC drainpipe on left (x=4..5, y=25..57)
    for y in range(25, 58):
        cv.p(4, y, C("steel", 5 if y % 6 != 0 else 2))
        cv.p(5, y, C("steel", 2 if y % 6 != 0 else 1))

    # Two 2F Barred Oneroom Villa Windows (x=8..25, y=29..46) & (x=30..46, y=29..46)
    for wx0, wx1, warm in [(8, 25, True), (30, 46, False)]:
        # Concrete lintel
        cv.hline(wx0 - 1, wx1 + 1, 28, C("concrete", 5))
        cv.hline(wx0 - 1, wx1 + 1, 29, C("concrete", 3))
        # Outer frame
        cv.box(wx0, 30, wx1, 45, C("steel", 0), C("steel", 5))
        mid_x = (wx0 + wx1) // 2
        # Left & right glass panes
        for px0, px1, side in [(wx0 + 2, mid_x - 1, 0), (mid_x + 1, wx1 - 2, 1)]:
            for py in range(32, 44):
                for px in range(px0, px1 + 1):
                    if warm and side == 0:
                        c = C("orange", 4 if (px - px0) % 2 == 0 else 5)
                        if py > 39:
                            c = C("orange", 3)
                    elif warm and side == 1:
                        c = C("yellow", 4 if py < 37 else 3)
                    else:
                        c = C("glass", 2 if (px + py) % 5 != 0 else 4)
                        if side == 1 and px > px1 - 3:
                            c = C("cream", 5)
                    cv.p(px, py, c)
        # Center mullion
        cv.vline(mid_x, 31, 44, C("steel", 5))
        # Villa security bars (방범창) across lower half y=35..44
        cv.hline(wx0 + 1, wx1 - 1, 35, C("steel", 4))
        cv.hline(wx0 + 1, wx1 - 1, 43, C("steel", 3))
        for bx in range(wx0 + 3, wx1 - 1, 3):
            if bx != mid_x:
                for by in range(35, 44):
                    if by % 2 == 0:
                        cv.p(bx, by, C("coolwhite", 5))
        # Concrete sill + shadow
        cv.hline(wx0 - 1, wx1 + 1, 46, C("concrete", 5))
        cv.hline(wx0 - 1, wx1 + 1, 47, C("brick", 0))

    # Wall-mounted AC Condenser on right brick wall (x=48..59, y=35..46)
    cv.vline(49, 31, 36, C("cream", 5))  # insulated refrigerant pipe
    cv.vline(50, 31, 36, C("steel", 2))
    draw_ac_unit(cv, 48, 36, w=11, h=9)
    # Bracket legs
    cv.vline(49, 45, 48, C("steel", 1))
    cv.vline(57, 45, 48, C("steel", 1))

    # Concrete floor band between 2F and 1F (y=56..57)
    cv.hline(2, 61, 56, C("concrete", 4))
    cv.hline(2, 61, 57, C("concrete", 1))

    # 1st-Floor Korean Bunsik Signboard (x=2..61, y=58..68)
    cv.box(2, 58, 61, 68, C("red", 0))
    for y in range(59, 68):
        for x in range(3, 61):
            if y == 59:
                col = C("orange", 5)
            elif y < 63:
                col = C("orange", 3) if (x + y) % 5 == 0 else C("red", 4)
            elif y < 66:
                col = C("red", 3)
            else:
                col = C("red", 2)
            cv.p(x, y, col)
    # Inner yellow accent border corners
    cv.p(4, 60, C("yellow", 5))
    cv.p(59, 60, C("yellow", 5))
    cv.p(4, 66, C("yellow", 4))
    cv.p(59, 66, C("yellow", 4))

    # Steaming ramyeon/tteokbokki bowl icon (x=6..16, y=59..67)
    cv.p(9, 59, C("white", 6))
    cv.p(12, 59, C("white", 6))
    cv.p(8, 60, C("white", 6))
    cv.p(11, 60, C("white", 6))
    cv.hline(13, 16, 60, C("yellow", 5))  # chopsticks
    cv.hline(12, 15, 61, C("yellow", 4))
    cv.hline(7, 14, 62, C("white", 6))    # noodles / rice cakes
    cv.hline(8, 13, 62, C("orange", 4))
    cv.hline(6, 15, 63, C("kuro", 0))
    cv.hline(7, 14, 63, C("yellow", 5))   # bowl rim
    cv.hline(7, 14, 64, C("yellow", 4))
    cv.hline(8, 13, 65, C("yellow", 3))
    cv.hline(9, 12, 66, C("kuro", 0))

    # Hangul "분 식" (x=21..39, y=59..67)
    cv.bitmap(21, 59, GLYPH_BUN, C("white", 6), shadow=C("red", 0))
    cv.bitmap(32, 59, GLYPH_SIK, C("white", 6), shadow=C("red", 0))

    # Right yellow menu pill badge (x=45..58, y=60..66)
    cv.box(45, 60, 58, 66, C("red", 1), C("yellow", 5))
    cv.hline(47, 56, 62, C("red", 3))
    cv.hline(47, 54, 64, C("red", 3))

    # Scalloped Red-and-Cream Striped Awning (x=1..62, y=69..75)
    for y in range(69, 75):
        for x in range(1, 63):
            stripe = ((x - 1) // 4) % 2
            if y == 69:
                col = C("red", 1) if stripe == 0 else C("cream", 3)
            elif y in (70, 71):
                col = C("orange", 4 if y == 70 else 3) if stripe == 0 else C("white", 6 if y == 70 else 5)
            elif y == 72:
                col = C("red", 3) if stripe == 0 else C("cream", 5)
            elif y == 73:
                col = C("red", 2) if stripe == 0 else C("cream", 4)
            else:
                # Scallop bottom edge at y=74
                in_pos = (x - 1) % 4
                if in_pos in (0, 3):
                    continue
                col = C("red", 1) if stripe == 0 else C("cream", 3)
            cv.p(x, y, col)
    cv.p(1, 69, TRANSPARENT)
    cv.p(62, 69, TRANSPARENT)

    # 1st-Floor Storefront Wall Shell (x=2..61, y=74..95)
    for y in range(74, 96):
        for x in range(2, 62):
            if cv.get(x, y) == TRANSPARENT:
                cv.p(x, y, C("brick", 1 if y < 77 else 2))
    cv.vline(2, 74, 95, C("brick", 0))
    cv.vline(61, 74, 95, C("brick", 0))
    cv.vline(23, 75, 95, C("steel", 1))
    cv.vline(40, 75, 95, C("steel", 1))

    # CENTERED ENTRANCE DOOR: x=24..39, y=76..95 (flush to y=95 sidewalk edge!)
    cv.box(24, 76, 39, 95, C("steel", 0), C("steel", 5))
    cv.box(25, 77, 38, 94, C("steel", 4))
    # Double sliding glass interior (x=26..31 and x=32..37)
    for y in range(78, 92):
        for x in range(26, 38):
            if x in (31, 32):
                cv.p(x, y, C("steel", 4 if x == 31 else 2))
                continue
            if y < 81:
                col = C("orange", 4)
            elif y < 86:
                col = C("yellow", 5 if (x + y) % 4 == 0 else 4)
            else:
                col = C("orange", 3 if y < 90 else 2)
            # Diagonal glass sheen
            if x + y in (106, 107):
                col = C("white", 5)
            cv.p(x, y, col)
    # "영업중" open plaque on door glass
    cv.box(28, 81, 35, 84, C("kuro", 0), C("red", 4))
    cv.hline(29, 34, 82, C("white", 6))
    # Horizontal push bar & vertical handle
    cv.hline(25, 38, 87, C("steel", 6))
    cv.vline(26, 85, 89, C("steel", 6))
    # Stainless kickplate & threshold flush to y=95
    cv.rect(25, 92, 38, 93, C("steel", 3))
    cv.hline(25, 38, 94, C("steel", 5))
    cv.hline(24, 39, 95, C("concrete", 3))

    # LEFT STREET-FACING TTEOKBOKKI COUNTER WINDOW (x=4..22, y=76..95)
    cv.rect(4, 76, 22, 86, C("darkwood", 1))
    # Hanging vertical wooden/paper menu tags (y=76..79)
    for mx in (5, 7, 9):
        cv.vline(mx, 76, 79, C("yellow", 5 if mx != 7 else 4))
    # Warm fluorescent tube on ceiling
    cv.hline(11, 20, 77, C("white", 6))
    cv.hline(11, 20, 78, C("yellow", 4))
    # Sneeze guard glass bar
    cv.hline(4, 22, 81, C("glass", 5))
    # Left pan: spicy red tteokbokki (x=5..13, y=82..85)
    cv.box(5, 82, 13, 85, C("steel", 3), C("red", 4))
    for tx, ty, tc in [(6, 83, ("orange", 5)), (8, 84, ("white", 6)), (10, 83, ("orange", 4)), (11, 84, ("foliage", 5)), (7, 84, ("red", 3))]:
        cv.p(tx, ty, C(*tc))
    # Right pan: golden odeng & twigim skewers (x=14..21, y=82..85)
    cv.box(14, 82, 21, 85, C("steel", 3), C("yellow", 4))
    for ox in (15, 17, 19, 20):
        cv.p(ox, 81, C("cream", 6))  # skewer sticks
        cv.p(ox, 83, C("orange", 4 if ox % 2 else 5))
        cv.p(ox, 84, C("yellow", 5))
    # Rising steam wisps!
    for sx, sy in [(8, 80), (9, 79), (16, 80), (17, 79), (19, 80)]:
        cv.p(sx, sy, C("white", 6))
    # Stainless serving counter ledge (y=86..87)
    cv.hline(3, 22, 86, C("white", 6))
    cv.hline(3, 22, 87, C("steel", 3))
    # Tiled counter apron (y=88..95)
    for y in range(88, 95):
        for x in range(4, 23):
            col = C("orange", 3) if y == 88 else C("brick", 3 if (x // 3 + y // 2) % 2 == 0 else 4)
            if x % 3 == 0:
                col = C("brick", 1)
            cv.p(x, y, col)
    cv.hline(2, 23, 95, C("concrete", 2))
    # Red plastic round street stool in front of counter (x=10..15, y=89..95)
    cv.hline(11, 14, 89, C("red", 1))
    cv.hline(10, 15, 90, C("red", 5))
    cv.hline(10, 15, 91, C("red", 3))
    cv.vline(11, 92, 95, C("steel", 4))
    cv.vline(14, 92, 95, C("steel", 3))
    cv.hline(11, 14, 93, C("steel", 2))

    # RIGHT DINE-IN WINDOW & STANDING MENU BOARD (x=41..60, y=76..95)
    cv.box(41, 76, 59, 87, C("steel", 1), C("darkwood", 2))
    for y in range(77, 87):
        for x in range(42, 59):
            c = C("orange", 3 if y > 82 else 4)
            if 47 <= x <= 51 and 78 <= y <= 80:
                c = C("yellow", 5)  # warm pendant shade
            if x + y in (122, 123):
                c = C("glass", 5)
            cv.p(x, y, c)
    # Gimbap poster on window
    cv.box(43, 79, 47, 84, C("white", 5), C("yellow", 5))
    cv.p(45, 81, C("foliage", 4))
    cv.p(45, 82, C("red", 4))
    # Lower tiled wainscot (y=88..95)
    for y in range(88, 95):
        for x in range(41, 61):
            cv.p(x, y, C("brick", 3 if (x // 3 + y // 2) % 2 == 0 else 2))
    cv.hline(40, 61, 95, C("concrete", 2))
    # Yellow standing A-frame menu board (입간판) at x=52..59, y=86..95
    cv.box(52, 86, 58, 93, C("kuro", 0), C("yellow", 5))
    cv.hline(53, 57, 88, C("red", 4))
    cv.hline(53, 57, 90, C("kuro", 2))
    cv.hline(53, 56, 91, C("kuro", 2))
    cv.p(52, 94, C("kuro", 0))
    cv.p(58, 94, C("kuro", 0))
    cv.p(52, 95, C("kuro", 1))
    cv.p(58, 95, C("kuro", 1))

    return cv


# ==============================================================================
# 2. mc-bld-kr-chicken.png (64x96)
# ==============================================================================
def build_chicken() -> Canvas:
    cv = Canvas(64, 96)

    def dark_concrete_roof(x: int, y: int, shade: int = 0) -> Color:
        if (x - 5) % 13 == 0 or (y - 9) % 6 == 0:
            return C("asphalt", max(0, 1 + shade))
        n = _hnoise(x, y, 53)
        idx = 3 if n < 135 else (4 if n < 210 else 2)
        idx = max(1, min(5, idx + shade))
        return C("asphalt", idx) if n % 2 == 0 else C("pavement", idx)

    draw_recessed_roof_shell(cv, "pavement", dark_concrete_roof, top_y=5, south_y=21)

    # Rooftop Billiard Hall HVAC box on left (x=9..21, y=2..17, steps above parapet!)
    cv.rect(10, 17, 22, 18, C("asphalt", 0))
    draw_ac_unit(cv, 9, 3, w=12, h=9)
    cv.box(11, 12, 19, 17, C("steel", 0), C("steel", 3))
    cv.hline(12, 18, 14, C("steel", 5))

    # Galvanized Spiral Exhaust Chimney (스파이럴 닥트 연통) at x=43..52, y=1..20!
    cv.rect(44, 18, 54, 20, C("asphalt", 0))
    # T-shaped weather cap at y=1..4
    cv.hline(43, 52, 1, C("steel", 1))
    cv.hline(42, 53, 2, C("steel", 6))
    cv.hline(42, 53, 3, C("steel", 4))
    cv.hline(44, 51, 4, C("steel", 1))
    # Spiral chimney shaft y=5..19
    for y in range(5, 19):
        for x, si in [(45, 1), (46, 4), (47, 6), (48, 5), (49, 3), (50, 1)]:
            # Diagonal spiral lock-seam every 4px!
            if (x + y) % 5 == 0 and x not in (45, 50):
                si = max(1, si - 2)
            cv.p(x, y, C("steel", si))
    # Blower motor housing at roof base (x=37..45, y=13..19)
    cv.box(37, 13, 45, 19, C("steel", 0), C("steel", 3))
    cv.hline(38, 44, 14, C("steel", 5))
    cv.rect(39, 15, 42, 17, C("steel", 2))

    # 2nd Floor (y=25..57): Billiard Hall (당구장) Sangga
    cv.hline(2, 61, 25, C("pavement", 0))
    for y in range(26, 58):
        for x in range(2, 62):
            if x in (2, 61):
                cv.p(x, y, C("pavement", 0))
            elif (x - 2) % 6 == 0 or (y - 26) % 4 == 0:
                cv.p(x, y, C("pavement", 2))
            else:
                n = _hnoise(x // 3, y // 2, 77)
                cv.p(x, y, C("pavement", 4 if n < 160 else 3))

    # 2F Billiard Sign Band ("당 구", x=5..51, y=27..36)
    cv.box(5, 27, 51, 36, C("navy", 0), C("blue", 2))
    cv.hline(6, 50, 28, C("blue", 3))
    # 4-ball billiard icon (red & yellow spheres + crossed cues) at x=8..18, y=29..34
    cv.rect(9, 30, 12, 33, C("red", 4))
    cv.p(10, 31, C("white", 6))
    cv.rect(13, 31, 16, 34, C("yellow", 5))
    cv.p(14, 32, C("white", 6))
    # Hangul "당 구" (x=22..41, y=28..35)
    cv.bitmap(22, 28, GLYPH_DANG, C("yellow", 5), shadow=C("navy", 0))
    cv.bitmap(33, 28, GLYPH_GU, C("white", 6), shadow=C("navy", 0))
    # 300/400 score dots on right
    cv.rect(44, 30, 48, 33, C("navy", 1))
    cv.p(45, 31, C("red", 4))
    cv.p(47, 31, C("yellow", 5))

    # 2F Dark-Tinted Billiard Hall Windows (x=5..51, y=38..53)
    cv.box(5, 38, 51, 53, C("steel", 0), C("steel", 4))
    for wx0, wx1 in [(7, 20), (22, 35), (37, 49)]:
        for y in range(39, 52):
            for x in range(wx0, wx1 + 1):
                col = C("glass", 0 if y < 47 else 1)
                if x + y in (wx0 + 42, wx0 + 43):
                    col = C("glass", 2)
                cv.p(x, y, col)
        # Hanging green billiard table lamp & glowing green baize inside!
        mid = (wx0 + wx1) // 2
        cv.vline(mid, 39, 41, C("kuro", 3))
        cv.hline(mid - 3, mid + 3, 42, C("green", 3))
        cv.hline(mid - 2, mid + 2, 43, C("yellow", 5))
        # Glowing green billiard table surface at bottom of window
        cv.hline(wx0 + 2, wx1 - 2, 49, C("green", 4))
        cv.hline(wx0 + 1, wx1 - 1, 50, C("green", 3))
        cv.p(mid - 1, 49, C("white", 6))
        cv.p(mid + 2, 49, C("red", 4))
    cv.hline(4, 52, 54, C("concrete", 4))
    cv.hline(4, 52, 55, C("pavement", 0))

    # Projecting Vertical Side Banner (돌출간판, x=54..62, y=27..53)
    cv.hline(52, 54, 30, C("steel", 1))
    cv.hline(52, 54, 49, C("steel", 1))
    cv.box(54, 27, 62, 53, C("navy", 0), C("blue", 3))
    cv.rect(55, 28, 61, 35, C("yellow", 5))
    cv.rect(57, 30, 59, 33, C("red", 4))
    # Mini billiard balls down vertical banner
    for by, bc in [(38, ("white", 6)), (43, ("yellow", 5)), (48, ("red", 4))]:
        cv.rect(57, by, 59, by + 2, C(*bc))
        cv.p(57, by, C("white", 6))

    # 1st-Floor Signboard (x=2..61, y=58..69): Crimson & Gold "치킨 호프"
    cv.box(2, 58, 61, 69, C("darkwood", 0))
    cv.box(3, 59, 60, 68, C("yellow", 3), C("maple", 2))
    for y in range(60, 68):
        for x in range(4, 60):
            c = C("maple", 3 if y < 63 else (2 if y < 66 else 1))
            if (x + y) % 7 == 0 and y < 64:
                c = C("red", 3)
            cv.p(x, y, c)

    # Frothy Golden Beer Mug Emblem (생맥주잔, x=6..15, y=60..67)
    cv.hline(7, 12, 60, C("white", 6))
    cv.hline(6, 13, 61, C("white", 6))
    cv.p(13, 62, C("white", 5))
    cv.rect(7, 62, 12, 66, C("yellow", 5))
    cv.vline(8, 63, 65, C("white", 6))   # glass highlight
    cv.vline(11, 62, 66, C("orange", 4))  # amber shading
    cv.hline(7, 12, 67, C("yellow", 3))
    # Mug handle on right
    cv.hline(13, 14, 63, C("cream", 5))
    cv.vline(14, 63, 65, C("cream", 5))
    cv.hline(13, 14, 65, C("cream", 4))

    # Hangul "치킨 호프" (x=18..54, y=60..67)
    cv.bitmap(18, 60, GLYPH_CHI, C("yellow", 5), shadow=C("darkwood", 0))
    cv.bitmap(27, 60, GLYPH_KIN, C("yellow", 5), shadow=C("darkwood", 0))
    cv.bitmap(37, 60, GLYPH_HO, C("white", 6), shadow=C("darkwood", 0))
    cv.bitmap(46, 60, GLYPH_PEU, C("white", 6), shadow=C("darkwood", 0))

    # Warm bulb dots on right edge
    for by in (61, 63, 65):
        cv.p(57, by, C("yellow", 5))

    # 1st-Floor Warm Dark-Timber Pub Facade (y=70..95)
    cv.rect(2, 70, 61, 95, C("darkwood", 2))
    cv.vline(2, 70, 95, C("darkwood", 0))
    cv.vline(61, 70, 95, C("darkwood", 0))
    # Timber cornice overhang (y=70..74)
    cv.hline(1, 62, 70, C("darkwood", 0))
    cv.hline(2, 61, 71, C("wood", 5))
    cv.hline(2, 61, 72, C("wood", 3))
    cv.hline(2, 61, 73, C("darkwood", 1))
    for bx in range(5, 60, 6):
        cv.vline(bx, 72, 74, C("wood", 4))
    # Warm amber pub lanterns flanking center door (x=21..22 and x=41..42, y=76..80)
    for lx in (21, 41):
        cv.p(lx, 75, C("kuro", 0))
        cv.rect(lx, 76, lx + 1, 79, C("yellow", 5))
        cv.p(lx, 77, C("white", 6))
        cv.p(lx, 80, C("darkwood", 0))

    # CENTERED ENTRANCE DOOR: x=24..39, y=76..95 (flush to y=95 sidewalk edge!)
    cv.box(24, 75, 39, 95, C("darkwood", 0), C("wood", 3))
    cv.box(25, 76, 38, 94, C("wood", 4))
    # Double timber-framed pub doors (split at x=31/32)
    cv.vline(31, 76, 94, C("darkwood", 1))
    cv.vline(32, 76, 94, C("wood", 2))
    for dx0, dx1 in [(26, 30), (33, 37)]:
        # Warm glowing upper glass pane (y=78..86)
        cv.box(dx0, 77, dx1, 87, C("darkwood", 1), C("orange", 4))
        for gy in range(78, 87):
            for gx in range(dx0 + 1, dx1):
                cv.p(gx, gy, C("yellow", 5 if gy < 82 else 4))
        # Wood paneled lower door kick (y=89..93)
        cv.box(dx0, 89, dx1, 93, C("darkwood", 1), C("wood", 2))
    # "OPEN" red/gold sign across left door pane
    cv.hline(27, 29, 82, C("red", 4))
    cv.hline(27, 29, 83, C("white", 6))
    # Brass handles (y=86..89)
    cv.vline(30, 86, 89, C("yellow", 5))
    cv.vline(33, 86, 89, C("yellow", 5))
    # Stone threshold flush to y=95
    cv.hline(24, 39, 95, C("stone", 4))

    # LEFT HOF DISPLAY WINDOW (x=5..19, y=76..88) + Draft Chalkboard
    cv.box(5, 76, 19, 88, C("darkwood", 0), C("wood", 4))
    for y in range(77, 88):
        for x in range(6, 19):
            cv.p(x, y, C("orange", 3 if y > 83 else 4))
    # Golden fried chicken platter + beer mugs inside window
    cv.hline(7, 13, 85, C("white", 6))   # plate
    cv.rect(8, 83, 12, 84, C("orange", 5))
    cv.p(9, 82, C("yellow", 5))
    cv.p(11, 82, C("cedar", 5))
    cv.rect(15, 83, 17, 86, C("yellow", 5))  # mug
    cv.hline(15, 17, 82, C("white", 6))
    # Timber wainscot (y=89..95)
    for x in range(4, 23):
        for y in range(89, 95):
            cv.p(x, y, C("wood", 2 if x % 3 != 0 else 1))
    cv.hline(2, 23, 95, C("pavement", 2))
    # Red/black "500cc" easel chalkboard at x=6..12, y=87..95
    cv.box(6, 87, 12, 94, C("wood", 4), C("kuro", 1))
    cv.hline(7, 11, 89, C("yellow", 5))
    cv.hline(7, 10, 91, C("orange", 4))
    cv.p(6, 95, C("wood", 3))
    cv.p(12, 95, C("wood", 3))

    # RIGHT HOF WINDOW (x=44..58, y=76..88) + Stacked Beer Crates
    cv.box(44, 76, 58, 88, C("darkwood", 0), C("wood", 4))
    for y in range(77, 88):
        for x in range(45, 58):
            cv.p(x, y, C("darkwood", 3 if y > 84 else 2))
    # Neon beer mug sign in right window
    cv.box(48, 79, 53, 84, C("orange", 4), C("yellow", 5))
    cv.hline(48, 53, 79, C("white", 6))
    cv.p(54, 81, C("yellow", 5))
    cv.p(54, 82, C("yellow", 5))
    # Timber wainscot (y=89..95)
    for x in range(40, 61):
        for y in range(89, 95):
            cv.p(x, y, C("wood", 2 if x % 3 != 0 else 1))
    cv.hline(40, 61, 95, C("pavement", 2))
    # Stacked Korean plastic beer crates (맥주박스, x=50..59, y=86..95)
    cv.box(50, 86, 58, 90, C("blue", 0), C("blue", 3))
    cv.hline(51, 57, 87, C("blue", 5))
    cv.p(53, 88, C("blue", 1))
    cv.p(55, 88, C("blue", 1))
    cv.box(50, 91, 58, 95, C("yellow", 1), C("yellow", 4))
    cv.hline(51, 57, 92, C("yellow", 5))
    cv.p(53, 93, C("yellow", 2))
    cv.p(55, 93, C("yellow", 2))

    return cv


# ==============================================================================
# 3. mc-bld-kr-pharmacy.png (64x96)
# ==============================================================================
def build_pharmacy() -> Canvas:
    cv = Canvas(64, 96)

    def granite_roof_deck(x: int, y: int, shade: int = 0) -> Color:
        if (x - 5) % 8 == 0 or (y - 9) % 5 == 0:
            return C("coolwhite", max(0, 1 + shade))
        n = _hnoise(x, y, 99)
        idx = max(1, min(5, (3 if n < 170 else 4) + shade))
        return C("coolwhite", idx) if n % 2 == 0 else C("concrete", idx + 1)

    draw_recessed_roof_shell(cv, "coolwhite", granite_roof_deck, top_y=5, south_y=21)

    # Rooftop Angled Solar Collector Panel (태양열 집열판) at x=9..28, y=2..17 (steps above parapet!)
    cv.rect(10, 17, 29, 18, C("coolwhite", 0))
    # Rear steel support legs above parapet
    cv.vline(11, 2, 5, C("steel", 3))
    cv.vline(26, 2, 5, C("steel", 3))
    # Angled solar panel frame (x=9..28, y=2..16)
    cv.box(9, 2, 28, 16, C("steel", 1), C("steel", 5))
    for y in range(4, 15):
        for x in range(11, 27):
            if (x - 11) % 5 == 4 or y == 9:
                col = C("coolwhite", 4)
            else:
                col = C("blue", 3 if (x + y) < 28 else 2)
                if x + y in (20, 21):
                    col = C("glass", 5)
            cv.p(x, y, col)
    # Header manifold tube along top y=2..3
    cv.hline(10, 27, 2, C("steel", 6))
    cv.hline(10, 27, 3, C("steel", 3))

    # Twin Clinic HVAC / AC Units on right (x=35..46 and x=47..57, y=3..16)
    draw_ac_unit(cv, 34, 4, w=11, h=9)
    draw_ac_unit(cv, 46, 6, w=11, h=9)

    # 2nd Floor (y=25..57): Pale-Stone Internal Medicine Clinic (내과의원)
    cv.hline(2, 61, 25, C("stone", 1))
    for y in range(26, 58):
        for x in range(2, 62):
            if x in (2, 61):
                cv.p(x, y, C("coolwhite", 0))
            elif (y - 26) % 6 == 0 or ((x + ((y // 6) % 2) * 5) % 10 == 0):
                cv.p(x, y, C("stone", 4))
            else:
                n = _hnoise(x // 2, y // 2, 123)
                cv.p(x, y, C("stone", 6) if n < 150 else C("coolwhite", 5))

    # 2F Clinic Header Sign ("+ 내 과", x=6..57, y=27..35)
    cv.box(6, 27, 57, 35, C("blue", 2), C("white", 6))
    cv.hline(7, 56, 34, C("coolwhite", 4))
    # Blue medical cross on left (x=10..16, y=28..34)
    cv.rect(12, 28, 14, 34, C("blue", 3))
    cv.rect(10, 30, 16, 32, C("blue", 3))
    # Hangul "내 과" (x=23..42, y=28..34)
    cv.bitmap(23, 28, GLYPH_NAE, C("blue", 2))
    cv.bitmap(34, 28, GLYPH_GWA, C("blue", 2))
    # Blue/teal accent bars on right
    cv.hline(46, 54, 30, C("teal", 3))
    cv.hline(46, 52, 32, C("blue", 4))

    # 2F Clinic Windows with Blue-Cross Medical Decal (x=6..29 and x=34..57, y=37..53)
    for wx0, wx1 in [(6, 29), (34, 57)]:
        cv.box(wx0, 37, wx1, 53, C("coolwhite", 1), C("coolwhite", 5))
        for y in range(38, 52):
            for x in range(wx0 + 1, wx1):
                if y >= 48:
                    col = C("coolwhite", 4 if (x + y) % 3 else 5)  # frosted lower privacy band
                else:
                    col = C("glass", 4 if (x + y) % 6 != 0 else 5)
                    if x + y in (wx0 + 44, wx0 + 45):
                        col = C("white", 6)
                cv.p(x, y, col)
        # Center vertical mullion? Place mullion at side so center cross decal shines cleanly!
        cv.vline(wx0 + 6, 38, 52, C("coolwhite", 5))
        cv.vline(wx1 - 6, 38, 52, C("coolwhite", 5))
        # Blue-cross medical window decal in center pane!
        cx, cy = (wx0 + wx1) // 2, 43
        cv.rect(cx - 3, cy - 3, cx + 3, cy + 3, C("white", 6))
        cv.p(cx - 3, cy - 3, C("glass", 4))
        cv.p(cx + 3, cy - 3, C("glass", 4))
        cv.p(cx - 3, cy + 3, C("glass", 4))
        cv.p(cx + 3, cy + 3, C("glass", 4))
        cv.vline(cx, cy - 2, cy + 2, C("blue", 3))
        cv.hline(cx - 2, cx + 2, cy, C("blue", 3))
        # Sill
        cv.hline(wx0 - 1, wx1 + 1, 54, C("coolwhite", 5))
        cv.hline(wx0 - 1, wx1 + 1, 55, C("coolwhite", 1))

    # 1st-Floor Signboard (x=2..61, y=58..69): Crisp White & Emerald-Green "약 국"
    cv.box(2, 58, 61, 69, C("foliage", 1), C("white", 6))
    cv.hline(3, 60, 59, C("green", 3))
    cv.hline(3, 60, 68, C("teal", 3))
    cv.vline(3, 59, 68, C("green", 3))
    cv.vline(60, 59, 68, C("green", 3))

    # Emerald-green cross badge on left (x=6..15, y=60..67)
    cv.box(6, 60, 15, 67, C("foliage", 2), C("green", 3))
    cv.rect(10, 61, 11, 66, C("white", 6))
    cv.rect(8, 63, 13, 64, C("white", 6))

    # Iconic Korean "약" Square Box + "국" (x=19..43, y=60..67)
    cv.rect(19, 60, 29, 67, C("teal", 3))
    cv.hline(19, 29, 60, C("green", 4))
    cv.bitmap(20, 60, GLYPH_YAK, C("white", 6))
    cv.bitmap(33, 60, GLYPH_GUK, C("green", 2), shadow=C("coolwhite", 3))

    # Right prescription badge "처방조제" bars (x=45..57, y=61..66)
    cv.box(45, 61, 57, 66, C("teal", 3), C("green", 5))
    cv.hline(47, 55, 63, C("foliage", 1))
    cv.hline(47, 53, 64, C("teal", 2))

    # 1st-Floor Storefront Transom & Pillars (y=70..95)
    cv.rect(2, 70, 61, 95, C("coolwhite", 4))
    cv.vline(2, 70, 95, C("coolwhite", 0))
    cv.vline(61, 70, 95, C("coolwhite", 0))
    # Emerald & teal pharmacy transom canopy strip (y=70..74)
    cv.hline(2, 61, 70, C("foliage", 1))
    cv.hline(3, 60, 71, C("green", 4))
    cv.hline(3, 60, 72, C("teal", 3))
    cv.hline(3, 60, 73, C("green", 2))
    cv.hline(2, 61, 74, C("coolwhite", 2))

    # Automatic door motion sensor above center door (x=28..35, y=74..75)
    cv.rect(28, 74, 35, 75, C("kuro", 1))
    cv.p(31, 74, C("green", 4))

    # CENTERED AUTOMATIC GLASS ENTRANCE DOOR: x=24..39, y=76..95 (flush to y=95!)
    cv.box(24, 76, 39, 95, C("steel", 1), C("coolwhite", 5))
    for y in range(77, 94):
        for x in range(25, 39):
            if x in (31, 32):
                cv.p(x, y, C("steel", 4 if x == 31 else 3))
                continue
            if 84 <= y <= 86:
                # Emerald safety decal band across automatic glass door
                col = C("green", 3) if y != 85 else C("teal", 4)
                if x in (27, 29, 34, 36) and y == 85:
                    col = C("white", 6)
            else:
                col = C("glass", 5 if y < 84 else 4)
                if x + y in (106, 107, 113):
                    col = C("white", 6)
            cv.p(x, y, col)
    # Stainless kickplate & dark welcome mat flush at y=95
    cv.hline(25, 38, 93, C("steel", 4))
    cv.hline(25, 38, 94, C("kuro", 2))
    cv.hline(24, 39, 95, C("kuro", 1))

    # LEFT BRIGHTLY LIT MEDICINE VITRINE (x=4..22, y=76..89)
    cv.box(4, 76, 22, 89, C("steel", 2), C("white", 6))
    # Bright ceiling LED strip
    cv.hline(5, 21, 77, C("white", 6))
    cv.hline(5, 21, 78, C("glass", 6))
    # Three glass shelves stocked with colorful medicine & Korean tonic boxes!
    for sy, boxes in [
        (81, [(6, 8, "green", 4), (9, 11, "blue", 4), (13, 15, "red", 4), (17, 20, "teal", 3)]),
        (84, [(6, 9, "orange", 4), (10, 13, "yellow", 5), (15, 17, "blue", 3), (18, 20, "green", 3)]),
        (87, [(6, 10, "orange", 5), (11, 15, "orange", 4), (16, 20, "teal", 4)]),
    ]:
        cv.hline(5, 21, sy, C("glass", 4))
        for bx0, bx1, bramp, bidx in boxes:
            cv.rect(bx0, sy - 2, bx1, sy - 1, C(bramp, bidx))
            cv.p(bx0, sy - 2, C("white", 6))
    # Clean granite lower apron (y=90..95)
    for y in range(90, 95):
        for x in range(3, 24):
            cv.p(x, y, C("coolwhite", 3 if (x + y) % 4 else 2))
    cv.hline(2, 23, 95, C("concrete", 2))

    # RIGHT PHARMACY VITRINE & CONSULTATION VIEW (x=41..59, y=76..89)
    cv.box(41, 76, 59, 89, C("steel", 2), C("white", 5))
    for y in range(77, 89):
        for x in range(42, 59):
            cv.p(x, y, C("coolwhite", 5 if y < 83 else 4))
    # Interior medicine cabinet & green cross poster
    cv.box(43, 78, 48, 84, C("green", 3), C("white", 6))
    cv.vline(45, 79, 83, C("green", 3))
    cv.hline(44, 47, 81, C("green", 3))
    # Interior shelf rows on right
    for sy in (80, 83, 86):
        cv.hline(50, 57, sy, C("teal", 3))
        cv.hline(51, 56, sy - 1, C("orange", 4 if sy == 83 else 5))
    # Granite lower apron (y=90..95)
    for y in range(90, 95):
        for x in range(40, 61):
            cv.p(x, y, C("coolwhite", 3 if (x + y) % 4 else 2))
    cv.hline(40, 61, 95, C("concrete", 2))
    # Neat white/green pharmacy planter at x=53..59, y=88..95
    cv.rect(54, 88, 58, 90, C("foliage", 4))
    cv.p(55, 87, C("foliage", 5))
    cv.p(57, 88, C("foliage", 3))
    cv.box(53, 91, 59, 95, C("coolwhite", 1), C("white", 6))
    cv.hline(54, 58, 93, C("green", 3))

    return cv


# ==============================================================================
# 4. mc-bld-kr-salon.png (64x96)
# ==============================================================================
def build_salon() -> Canvas:
    cv = Canvas(64, 96)

    def terrace_tile_floor(x: int, y: int, shade: int = 0) -> Color:
        tile_chk = ((x - 5) // 4 + (y - 9) // 3) % 2
        if (x - 5) % 4 == 0 or (y - 9) % 3 == 0:
            return C("cream", max(1, 2 + shade))
        base = 5 if tile_chk == 0 else 4
        return C("cream", max(1, min(6, base + shade)))

    draw_recessed_roof_shell(cv, "cream", terrace_tile_floor, top_y=5, south_y=21)

    # Wooden Pergola Trellis & Rail on 3/4 Terrace Roof (x=7..36, y=2..17, organic top edge!)
    # Overhead pergola longitudinal beams & cross-slats (y=2..8)
    cv.hline(7, 36, 3, C("wood", 2))
    cv.hline(7, 36, 4, C("cedar", 5))
    cv.hline(7, 36, 8, C("wood", 2))
    cv.hline(7, 36, 9, C("cedar", 4))
    for px in range(9, 36, 4):
        cv.vline(px, 2, 10, C("cedar", 5))
        cv.vline(px + 1, 2, 10, C("wood", 3))
    # Pergola vertical posts down to terrace floor
    for post_x in (8, 22, 35):
        cv.vline(post_x, 4, 18, C("wood", 2))
        cv.vline(post_x + 1, 4, 18, C("cedar", 4))
    # Climbing greenery & pink blossoms over pergola
    for gx, gy, gi in [
        (11, 3, 5), (12, 4, 4), (13, 5, 3), (15, 4, 5), (19, 3, 4),
        (20, 4, 5), (25, 4, 4), (26, 5, 3), (27, 3, 5),
    ]:
        cv.p(gx, gy, C("foliage", gi))
    cv.p(12, 3, C("pink", 5))
    cv.p(20, 3, C("pink", 4))
    cv.p(26, 4, C("pink", 5))

    # Terracotta Potted Shrubs along Terrace (x=39..46 and x=49..56, y=4..19)
    for sx in (40, 50):
        # Leafy rounded shrub top (steps above parapet at y=3..4!)
        for dy in range(0, 8):
            for dx in range(0, 7):
                if (dx - 3) ** 2 + (dy - 4) ** 2 <= 13:
                    fi = 5 if dx + dy < 6 else (4 if dx + dy < 9 else 2)
                    cv.p(sx + dx, 3 + dy, C("foliage", fi))
        cv.p(sx + 2, 5, C("pink", 5))
        cv.p(sx + 4, 6, C("pink", 4))
        # Terracotta pot (y=11..16)
        cv.hline(sx + 1, sx + 5, 11, C("rooftile", 4))
        cv.rect(sx + 1, 12, sx + 5, 15, C("rooftile", 3))
        cv.vline(sx + 2, 12, 15, C("rooftile", 5))
        cv.hline(sx + 2, sx + 4, 16, C("brick", 0))

    # Wooden terrace railing along south parapet (x=6..57, y=18..20)
    cv.hline(6, 57, 18, C("cedar", 4))
    for rx in range(7, 57, 4):
        cv.vline(rx, 18, 20, C("wood", 3))

    # 2nd Floor (y=25..57): Warm Cream & Blush Stucco Nail Studio (네일샵)
    cv.hline(2, 61, 25, C("cream", 1))
    for y in range(26, 58):
        for x in range(2, 62):
            if x in (2, 61):
                cv.p(x, y, C("cream", 0))
            elif y in (26, 27):
                cv.p(x, y, C("kinari", 3 if y == 26 else 5))
            else:
                n = _hnoise(x, y, 211)
                cv.p(x, y, C("cream", 6 if n < 130 else 5) if n % 3 != 0 else C("kinari", 5))

    # Three Arched Pastel Nail-Studio Windows (x=6..19, x=24..39, x=44..57, y=30..50)
    for idx_w, (wx0, wx1) in enumerate([(6, 19), (24, 39), (44, 57)]):
        w_mid = (wx0 + wx1) // 2
        for y in range(30, 50):
            for x in range(wx0, wx1 + 1):
                # Rounded arch geometry at y=30..34
                dy = 34 - y
                if dy > 0:
                    half = (wx1 - wx0) / 2.0
                    rx = abs(x - (wx0 + wx1) / 2.0) / half
                    ry = dy / 4.5
                    dist = rx * rx + ry * ry
                    if dist > 1.08:
                        continue
                    if dist > 0.72:
                        cv.p(x, y, C("cream", 1) if dist > 0.92 else C("white", 6))
                        continue
                if x in (wx0, wx1) or y == 49:
                    cv.p(x, y, C("cream", 1))
                elif x in (wx0 + 1, wx1 - 1):
                    cv.p(x, y, C("white", 6))
                else:
                    # Pastel pink/cream drapes & warm studio glow
                    on_drape = (x <= wx0 + 3) or (x >= wx1 - 3)
                    if on_drape and y < 46:
                        cv.p(x, y, C("pink", 4 if (x + y) % 2 == 0 else 5))
                    else:
                        cv.p(x, y, C("cream", 5 if y < 40 else 4) if idx_w == 1 else C("glass", 5 if y < 40 else 4))
        # Center window has cute glowing pink heart / nail neon sign
        if idx_w == 1:
            cv.p(30, 38, C("pink", 4))
            cv.p(33, 38, C("pink", 4))
            cv.hline(29, 34, 39, C("pink", 5))
            cv.hline(30, 33, 40, C("pink", 4))
            cv.hline(31, 32, 41, C("pink", 3))
        else:
            cv.vline(w_mid, 32, 48, C("white", 6))
            cv.hline(wx0 + 2, wx1 - 2, 40, C("white", 6))
        # Flower-box window sill (y=50..53)
        cv.hline(wx0, wx1, 50, C("foliage", 4))
        for fx in range(wx0 + 2, wx1, 3):
            cv.p(fx, 49, C("pink", 5 if fx % 2 == 0 else 4))
            cv.p(fx + 1, 49, C("foliage", 5))
        cv.box(wx0 - 1, 51, wx1 + 1, 53, C("wood", 1), C("cedar", 4))

    # 1st-Floor Boutique Walnut-and-Brass Hair Salon Signboard (x=2..61, y=58..69)
    cv.box(2, 58, 61, 69, C("darkwood", 0))
    cv.box(3, 59, 60, 68, C("yellow", 4), C("darkwood", 2))
    for y in range(60, 68):
        for x in range(4, 60):
            cv.p(x, y, C("darkwood", 2 if (x + y) % 5 else 3))

    # Golden Scissors & Comb Emblem on left (x=7..16, y=60..67)
    cv.box(7, 61, 9, 63, C("yellow", 4))     # top finger ring
    cv.box(7, 65, 9, 67, C("yellow", 4))     # bottom finger ring
    cv.hline(10, 12, 63, C("yellow", 5))
    cv.hline(10, 12, 65, C("yellow", 5))
    cv.p(11, 64, C("white", 6))              # pivot screw
    cv.hline(12, 16, 62, C("steel", 6))      # upper blade
    cv.hline(12, 16, 66, C("steel", 5))      # lower blade

    # Hangul "미 용 실" (x=21..47, y=59..67)
    cv.bitmap(21, 59, GLYPH_MI, C("cream", 6), shadow=C("darkwood", 0))
    cv.bitmap(30, 59, GLYPH_YONG, C("cream", 6), shadow=C("darkwood", 0))
    cv.bitmap(39, 59, GLYPH_SIL, C("yellow", 5), shadow=C("darkwood", 0))

    # Brass hair-salon badge on right (x=50..58, y=61..66)
    cv.box(50, 61, 58, 66, C("yellow", 3), C("darkwood", 1))
    cv.hline(52, 56, 63, C("pink", 5))
    cv.hline(52, 56, 64, C("cream", 5))

    # 1st-Floor Boutique Walnut-and-Brass Storefront (y=70..95)
    cv.rect(2, 70, 61, 95, C("wood", 2))
    cv.vline(2, 70, 95, C("darkwood", 0))
    cv.vline(61, 70, 95, C("darkwood", 0))
    # Molded walnut & brass cornice (y=70..73)
    cv.hline(2, 61, 70, C("darkwood", 0))
    cv.hline(2, 61, 71, C("yellow", 4))
    cv.hline(2, 61, 72, C("wood", 4))
    cv.hline(2, 61, 73, C("darkwood", 1))

    # ICONIC RED-WHITE-BLUE BARBER POLE ON LEFT: x=18..21, y=74..92 (exact spec!)
    cv.hline(19, 20, 74, C("yellow", 5))    # brass finial top
    cv.hline(18, 21, 75, C("steel", 6))     # chrome upper cap
    for y in range(76, 91):
        for x in range(18, 22):
            phase = (x + y) % 6
            if phase in (0, 1):
                col = C("red", 4 if x in (19, 20) else 3)
            elif phase in (2, 3):
                col = C("white", 6 if x == 19 else 5)
            else:
                col = C("blue", 4 if x in (19, 20) else 3)
            cv.p(x, y, col)
    cv.hline(18, 21, 91, C("steel", 5))     # chrome lower cap
    cv.hline(19, 20, 92, C("yellow", 4))    # brass base mount

    # CENTERED ARCHED GLASS ENTRANCE DOOR: x=24..39, y=76..95 (flush to y=95!)
    # Arch header crown at y=75..80 + full door span x=24..39, y=76..95
    for y in range(75, 96):
        for x in range(24, 40):
            dy = 80 - y
            if dy > 0:
                rx = abs(x - 31.5) / 7.8
                ry = dy / 5.2
                dist = rx * rx + ry * ry
                if dist > 1.08:
                    continue
                if dist > 0.74:
                    cv.p(x, y, C("darkwood", 0) if dist > 0.92 else C("yellow", 4))
                    continue
            if x in (24, 39):
                cv.p(x, y, C("darkwood", 0))
            elif x in (25, 38):
                cv.p(x, y, C("yellow", 4 if y < 92 else 3))
            elif y >= 92:
                cv.p(x, y, C("wood", 3 if y < 94 else 1))
            else:
                # Sunlit warm boutique salon glass
                col = C("cream", 5 if y < 83 else 4)
                if (x + y) in (108, 109, 114):
                    col = C("white", 6)
                cv.p(x, y, col)
    # Decorative brass fanlight mullions in arch top & vertical door handle
    cv.hline(26, 37, 81, C("yellow", 4))
    cv.vline(31, 76, 81, C("yellow", 4))
    cv.vline(32, 76, 81, C("yellow", 3))
    cv.vline(35, 85, 89, C("yellow", 5))
    # Brass threshold flush to y=95
    cv.hline(24, 39, 95, C("yellow", 3))

    # LEFT BOUTIQUE SALON WINDOW (x=4..16, y=76..88)
    cv.box(4, 76, 16, 88, C("darkwood", 0), C("yellow", 4))
    for y in range(77, 88):
        for x in range(5, 16):
            cv.p(x, y, C("cream", 4 if y > 82 else 5))
    # Oval styling mirror & camel salon chair inside left window
    cv.box(7, 78, 11, 83, C("yellow", 4), C("glass", 6))
    cv.rect(7, 84, 12, 86, C("cedar", 4))
    cv.rect(13, 82, 14, 86, C("pink", 4))
    # Walnut paneling & small topiary pot (y=89..95)
    for y in range(89, 95):
        for x in range(3, 24):
            if cv.get(x, y) == C("wood", 2):
                cv.p(x, y, C("wood", 3 if x % 4 != 0 else 1))
    cv.hline(2, 23, 95, C("stone", 3))
    # Potted olive shrub at x=5..9, y=87..95
    cv.rect(6, 87, 8, 90, C("foliage", 4))
    cv.p(6, 87, C("foliage", 5))
    cv.box(5, 91, 9, 95, C("wood", 0), C("cream", 5))

    # RIGHT BOUTIQUE SALON WINDOW (x=42..58, y=76..88) + Brass Price Easel
    cv.box(42, 76, 58, 88, C("darkwood", 0), C("yellow", 4))
    for y in range(77, 88):
        for x in range(43, 58):
            cv.p(x, y, C("cream", 5 if y < 82 else 4))
    # Warm pendant lights & product display shelf inside right window
    cv.vline(46, 77, 79, C("yellow", 4))
    cv.hline(45, 47, 80, C("white", 6))
    cv.vline(53, 77, 79, C("yellow", 4))
    cv.hline(52, 54, 80, C("white", 6))
    cv.hline(44, 56, 84, C("wood", 3))
    for bx, bc in [(45, ("pink", 4)), (48, ("teal", 4)), (51, ("yellow", 5)), (54, ("pink", 5))]:
        cv.rect(bx, 82, bx + 1, 83, C(*bc))
    # Walnut lower wainscot (y=89..95)
    for y in range(89, 95):
        for x in range(40, 61):
            cv.p(x, y, C("wood", 3 if x % 4 != 0 else 1))
    cv.hline(40, 61, 95, C("stone", 3))
    # Chic cream & brass menu easel at x=50..56, y=86..95
    cv.box(50, 86, 56, 93, C("yellow", 4), C("cream", 6))
    cv.hline(51, 55, 88, C("pink", 4))
    cv.hline(51, 55, 90, C("wood", 3))
    cv.hline(51, 54, 91, C("wood", 3))
    cv.p(50, 94, C("yellow", 3))
    cv.p(56, 94, C("yellow", 3))
    cv.p(50, 95, C("darkwood", 1))
    cv.p(56, 95, C("darkwood", 1))

    return cv


# ==============================================================================
# 5. mc-prop-kr-bungeoppang-cart.png (48x32)
# ==============================================================================
def build_bungeoppang_cart() -> Canvas:
    cv = Canvas(48, 32)

    # Contact shadow on ground (y=29..30)
    cv.hline(5, 45, 29, C("asphalt", 1))
    cv.hline(6, 44, 30, C("asphalt", 0))

    # Scalloped Red-and-Yellow Striped 3/4 Canopy (x=3..41, y=2..10)
    # Top ridge bar y=2
    cv.hline(5, 39, 2, C("steel", 1))
    cv.hline(6, 38, 3, C("steel", 5))
    for y in range(3, 11):
        # Slight slope taper at top y=3..5
        pad = max(0, 5 - y)
        x_start, x_end = 3 + pad, 41 - pad
        for x in range(x_start, x_end + 1):
            stripe = ((x - 3) // 4) % 2
            if y == 3:
                col = C("red", 2) if stripe == 0 else C("yellow", 3)
            elif y in (4, 5, 6):
                # 3/4 top sloped canopy fabric
                if stripe == 0:
                    col = C("red", 5 if y == 4 else (4 if y == 5 else 3))
                else:
                    col = C("yellow", 5 if y == 4 else 4)
            elif y == 7:
                # Front eaves crease
                col = C("red", 2) if stripe == 0 else C("yellow", 2)
            elif y in (8, 9):
                # Front valance drop
                col = C("red", 4 if y == 8 else 3) if stripe == 0 else C("cream", 6 if y == 8 else 5)
            else:
                # Scalloped bottom fringe at y=10
                pos = (x - 3) % 4
                if pos in (0, 3):
                    continue
                col = C("red", 1) if stripe == 0 else C("yellow", 2)
            if x in (x_start, x_end) and y < 10:
                col = C("red", 0) if stripe == 0 else C("yellow", 1)
            cv.p(x, y, col)

    # Canopy stainless support poles & warm street bulb (y=10..15)
    cv.vline(5, 10, 15, C("steel", 4))
    cv.vline(6, 10, 15, C("steel", 2))
    cv.vline(38, 10, 15, C("steel", 5))
    cv.vline(39, 10, 15, C("steel", 2))
    # Hanging warm lightbulb under canopy (x=21..22, y=10..12)
    cv.p(21, 10, C("kuro", 2))
    cv.rect(21, 11, 22, 12, C("yellow", 5))
    cv.p(21, 11, C("white", 6))

    # Stainless 3/4 Cart Counter Top Plane (x=4..40, y=13..19)
    cv.box(4, 13, 40, 19, C("steel", 1), C("steel", 5))
    cv.hline(5, 39, 14, C("coolwhite", 5))

    # LEFT: Black Cast-Iron Bungeoppang Fish Molds + Golden Bungeoppang Pile (x=6..22, y=13..18)
    # Cast-iron mold grid (x=6..13, y=14..18)
    cv.box(6, 14, 13, 18, C("kuro", 0), C("kuro", 2))
    for mx in (8, 11):
        cv.p(mx, 15, C("orange", 4))  # fish batter cooking in mold!
        cv.p(mx, 17, C("kuro", 0))
    # Golden crispy bungeoppang pile on wire showcase rack (x=14..22, y=12..18)
    cv.box(14, 14, 22, 18, C("steel", 3), C("steel", 6))
    for fx, fy, fc in [
        (15, 13, ("orange", 4)), (16, 13, ("yellow", 5)), (17, 13, ("orange", 5)),
        (18, 12, ("yellow", 5)), (19, 13, ("orange", 4)), (20, 13, ("yellow", 4)),
        (15, 14, ("cedar", 5)),  (16, 14, ("orange", 5)), (17, 14, ("yellow", 5)),
        (18, 14, ("orange", 4)), (19, 14, ("yellow", 5)), (20, 14, ("orange", 5)),
        (16, 15, ("orange", 4)), (17, 15, ("cedar", 4)),  (18, 15, ("yellow", 4)),
        (19, 15, ("orange", 4)), (21, 15, ("yellow", 5)),
        (15, 16, ("yellow", 5)), (17, 16, ("orange", 5)), (19, 16, ("yellow", 5)),
    ]:
        cv.p(fx, fy, C(*fc))

    # RIGHT: Steaming Odeng Skewer Broth Pot (x=24..38, y=13..18)
    cv.box(24, 14, 38, 18, C("steel", 2), C("straw", 4))
    cv.vline(31, 14, 18, C("steel", 4))  # pot compartment divider
    # Golden broth & folded odeng skewers with wooden picks sticking up
    for ox in (26, 28, 30, 33, 35, 37):
        cv.p(ox, 13, C("cream", 6))       # wooden skewer tip
        cv.p(ox, 15, C("yellow", 5))      # odeng fold
        cv.p(ox, 16, C("orange", 4 if ox % 2 == 0 else 5))
    # Soy-sauce cup & ladle on counter corner
    cv.rect(22, 16, 23, 17, C("kuro", 1))
    # Rising white steam wisps above odeng pot!
    for sx, sy in [(27, 11), (28, 10), (34, 11), (35, 10), (32, 12)]:
        cv.p(sx, sy, C("white", 6))

    # Front Cart Apron Body (x=4..40, y=19..26)
    cv.hline(4, 40, 19, C("white", 6))   # bright stainless front lip
    cv.box(4, 20, 40, 26, C("steel", 0), C("steel", 4))
    # Warm red & yellow Korean street sign banner across cart front (x=7..37, y=21..25)
    cv.box(7, 21, 37, 25, C("red", 1), C("red", 4))
    # Mini golden fish icon on left of banner (x=9..13, y=22..24)
    cv.hline(10, 12, 22, C("yellow", 5))
    cv.hline(9, 13, 23, C("orange", 5))
    cv.p(13, 22, C("yellow", 4))
    cv.p(13, 24, C("yellow", 4))
    # Crisp white pixel lettering strokes on banner (x=16..34, y=22..24)
    for tx0, tx1 in [(16, 19), (21, 24), (26, 29), (31, 35)]:
        cv.hline(tx0, tx1, 22, C("white", 6))
        cv.hline(tx0, tx1 - 1, 24, C("yellow", 5))
        cv.p(tx0 + 1, 23, C("white", 6))

    # Push handle bar on left (x=1..4, y=15..18)
    cv.hline(1, 4, 15, C("steel", 5))
    cv.vline(1, 15, 17, C("steel", 3))
    cv.hline(1, 4, 17, C("steel", 2))

    # Gray LPG Gas Tank on Right (x=41..46, y=17..29) + Orange Gas Hose!
    cv.hline(39, 42, 19, C("orange", 4))  # orange LPG hose into cart!
    # Protective top collar & brass valve (y=17..19)
    cv.hline(42, 45, 17, C("steel", 1))
    cv.p(43, 18, C("yellow", 4))          # brass valve
    cv.p(42, 18, C("steel", 3))
    cv.p(45, 18, C("steel", 2))
    # Cylindrical gray LPG body (x=41..46, y=19..28)
    for y in range(19, 29):
        for x, si in [(41, 1), (42, 4), (43, 5), (44, 4), (45, 2), (46, 0)]:
            if y == 23 and x not in (41, 46):
                si = max(1, si - 1)       # center weld seam
            cv.p(x, y, C("steel", si))
    cv.hline(42, 45, 29, C("steel", 1))

    # Cart Wheels (x=8..14 and x=29..35, y=24..30)
    for wx in (8, 29):
        for dy in range(0, 7):
            for dx in range(0, 7):
                dist2 = (dx - 3) ** 2 + (dy - 3) ** 2
                if dist2 <= 11:
                    if dist2 >= 6:
                        col = C("kuro", 0 if dy > 3 else 1)
                    elif dist2 >= 2:
                        col = C("steel", 4 if dx + dy < 6 else 3)
                    else:
                        col = C("steel", 6)
                    cv.p(wx + dx, 24 + dy, col)

    return cv


# ==============================================================================
# 6. mc-prop-kr-parcel-lockers.png (32x32)
# ==============================================================================
def build_parcel_lockers() -> Canvas:
    cv = Canvas(32, 32)

    # Ground contact shadow (y=29..30)
    cv.hline(2, 30, 30, C("asphalt", 0))

    # LEFT (x=2..18, y=3..30): Orange-and-Charcoal Unmanned Parcel Locker (무인택배함)
    # 3/4 Top Sloped Weather Hood (x=2..18, y=3..8)
    cv.hline(3, 17, 3, C("kuro", 0))
    cv.hline(2, 18, 4, C("kuro", 5))
    cv.hline(2, 18, 5, C("kuro", 4))
    cv.hline(2, 18, 6, C("kuro", 2))
    cv.p(2, 4, C("kuro", 0))
    cv.p(18, 4, C("kuro", 0))
    cv.p(2, 5, C("kuro", 0))
    cv.p(18, 5, C("kuro", 0))
    # Bright Orange Header Fascia (y=7..9)
    cv.box(2, 6, 18, 9, C("kuro", 0), C("orange", 4))
    cv.hline(3, 17, 7, C("orange", 5))
    # Tiny white parcel icon / text mark on orange fascia
    cv.hline(5, 7, 8, C("white", 6))
    cv.hline(9, 14, 8, C("white", 6))

    # Main Charcoal Locker Cabinet (x=2..18, y=9..29)
    cv.box(2, 9, 18, 29, C("kuro", 0), C("kuro", 2))

    # Left Column (x=3..7) & Right Column (x=13..17): Multi-size Compartment Doors
    # Left col: small orange (10..13), small gray (14..17), med gray (18..22), large orange (23..27)
    left_doors = [
        (10, 13, "orange", 4, 5),
        (14, 17, "coolwhite", 3, 4),
        (18, 22, "coolwhite", 3, 4),
        (23, 27, "orange", 3, 4),
    ]
    for y0, y1, rmp, c_main, c_hi in left_doors:
        cv.rect(3, y0, 7, y1, C(rmp, c_main))
        cv.hline(3, 7, y0, C(rmp, c_hi))
        cv.hline(3, 7, y1, C("kuro", 1))
        cv.p(6, (y0 + y1) // 2, C("kuro", 1))

    # Right col: small gray (10..13), med orange (14..18), med gray (19..22), large gray (23..27)
    right_doors = [
        (10, 13, "coolwhite", 3, 4),
        (14, 18, "orange", 4, 5),
        (19, 22, "coolwhite", 3, 4),
        (23, 27, "coolwhite", 2, 3),
    ]
    for y0, y1, rmp, c_main, c_hi in right_doors:
        cv.rect(13, y0, 17, y1, C(rmp, c_main))
        cv.hline(13, 17, y0, C(rmp, c_hi))
        cv.hline(13, 17, y1, C("kuro", 1))
        cv.p(14, (y0 + y1) // 2, C("kuro", 1))

    # Center Control Column (x=8..12, y=10..27)
    cv.vline(8, 10, 27, C("kuro", 1))
    cv.vline(12, 10, 27, C("kuro", 1))
    # Top mini compartment (y=10..11)
    cv.rect(9, 10, 11, 11, C("kuro", 4))
    # Bright glowing touchscreen console (x=9..11, y=12..16)
    cv.rect(9, 12, 11, 16, C("glass", 5))
    cv.p(9, 12, C("white", 6))
    cv.p(10, 13, C("white", 6))
    cv.hline(9, 11, 15, C("orange", 4))
    # Barcode scanner / keypad slot (y=17..19)
    cv.rect(9, 17, 11, 19, C("kuro", 0))
    cv.p(9, 18, C("green", 4))
    cv.p(11, 18, C("yellow", 5))
    # Bottom center parcel door (y=20..27)
    cv.rect(9, 20, 11, 27, C("orange", 4))
    cv.hline(9, 11, 20, C("orange", 5))
    cv.p(11, 23, C("kuro", 1))

    # Recessed dark plinth base (y=28..30)
    cv.rect(3, 28, 17, 29, C("kuro", 1))
    cv.hline(2, 18, 30, C("kuro", 0))

    # RIGHT (x=19..30, y=7..30): Dark-Green Steel Clothing Collection Bin (의류수거함)
    # 3/4 Sloped Green Steel Top Lid (x=19..30, y=7..12)
    cv.hline(20, 29, 7, C("foliage", 0))
    cv.hline(19, 30, 8, C("foliage", 4))
    cv.hline(19, 30, 9, C("foliage", 3))
    cv.hline(19, 30, 10, C("foliage", 3))
    cv.hline(19, 30, 11, C("foliage", 1))
    for sy in (8, 9, 10):
        cv.p(19, sy, C("foliage", 0))
        cv.p(30, sy, C("foliage", 0))
    cv.p(20, 8, C("foliage", 5))
    cv.p(21, 8, C("foliage", 5))

    # Main Green Steel Body (x=19..30, y=12..29)
    for y in range(12, 30):
        for x in range(19, 31):
            if x in (19, 30) or y == 29:
                col = C("foliage", 0)
            elif x == 20:
                col = C("foliage", 3)
            elif x >= 28:
                col = C("foliage", 1)
            else:
                col = C("foliage", 2 if (x + y) % 7 != 0 else 3)
            cv.p(x, y, col)

    # Upper Drop Chute Hood & Angled Pull-Flap (x=21..28, y=13..17)
    cv.box(21, 13, 28, 17, C("foliage", 0), C("foliage", 3))
    cv.hline(22, 27, 13, C("kuro", 0))     # dark drop slot gap
    cv.hline(22, 27, 14, C("foliage", 4))  # angled chute flap top
    cv.hline(23, 26, 15, C("steel", 5))    # stainless pull handle!
    cv.hline(22, 27, 16, C("foliage", 2))

    # Crisp White Korean Stencil Emblem ("의류" + recycling triangle) at x=21..28, y=19..25
    # Mini recycling / shirt icon on left & text marks
    cv.hline(22, 24, 20, C("white", 6))
    cv.p(21, 21, C("white", 5))
    cv.rect(22, 21, 24, 23, C("white", 6))
    cv.p(25, 21, C("white", 5))
    cv.p(23, 20, C("foliage", 2))          # t-shirt collar cutout!
    # Stencil text lines on right / bottom
    cv.hline(26, 28, 20, C("white", 6))
    cv.hline(26, 28, 22, C("white", 5))
    cv.hline(22, 27, 25, C("green", 5))
    # Padlock latch on right door seam
    cv.p(28, 22, C("steel", 5))
    cv.p(28, 23, C("yellow", 4))

    # Short corner steel legs at y=29..30
    cv.rect(20, 29, 21, 30, C("foliage", 0))
    cv.rect(28, 29, 29, 30, C("foliage", 0))

    return cv


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("mc-bld-kr-bunsik.png", build_bunsik),
        ("mc-bld-kr-chicken.png", build_chicken),
        ("mc-bld-kr-pharmacy.png", build_pharmacy),
        ("mc-bld-kr-salon.png", build_salon),
        ("mc-prop-kr-bungeoppang-cart.png", build_bungeoppang_cart),
        ("mc-prop-kr-parcel-lockers.png", build_parcel_lockers),
    ]

    failed = False
    print(f"{'Sprite':<34} {'Dim':<8} {'Opaque':>6} {'Colors':>6} {'PV':>4} {'AV':>4} {'Black':>5} {'Status'}")
    print("-" * 82)
    for filename, builder in targets:
        out_path = OUT_DIR / filename
        cv = builder()
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            failed = True
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>6} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>5} {status}"
        )
        print(f"  sha256: {rep.pixel_sha256}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
