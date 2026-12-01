#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G21) — Occult-Zombie Korean Buildings A + KO Sign Overlays.

Generates 4 Gold Standard 3/4 pixel-art occult/apocalypse base buildings (100% language-universal
pictograms + Geneva-compliant emerald medical crosses) plus 3 modular Korean `sign_overlay` plates,
strictly locked to `palettes/occult-zombie.json` (pv=0, av=0, zero #000000):

  1. oz-bld-abandoned-hospital.png (144x144, 9x9) — Abandoned General Hospital (Emerald Cross + ECG + Ward Bed; signSlot dx=2,dy=6,5x1)
  2. oz-bld-shaman-shrine.png      (96x96,   6x6) — Mudang Exorcism Shrine (Golden Lotus / Samjoko / Bell Plaque; signSlot dx=2,dy=3,3x1)
  3. oz-bld-looted-mart.png        (112x96,  7x6) — Ransacked Supermarket (Shopping Cart + Apple/Bottle Basket; signSlot dx=1,dy=3,5x1)
  4. oz-bld-old-redbrick-villa.png (96x112,  6x7) — Talisman-Sealed 1990s Red-Brick Villa
  5. oz-sign-ko-hospital.png       (80x16,   5x1) — Modular Korean Sign Overlay (`세광병원` + Emerald Cross)
  6. oz-sign-ko-shaman-shrine.png  (48x16,   3x1) — Modular Korean Sign Overlay (`당산신당`)
  7. oz-sign-ko-looted-mart.png    (80x16,   5x1) — Modular Korean Sign Overlay (`우리마트`)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "_stage_g21"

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


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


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

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outer: Color,
        hi_tl: Color,
        sh_br: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill)
        self.box(x0, y0, x1, y1, outer)
        if x1 - x0 >= 2 and y1 - y0 >= 2:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi_tl)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi_tl)
            self.hline(x0 + 1, x1 - 1, y1 - 1, sh_br)
            self.vline(x1 - 1, y0 + 2, y1 - 1, sh_br)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        shadow: Color | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.p(x0 + dx, y0 + dy, fg)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Strict 9x10 Pixel Hangul Signboard Glyphs (Every glyph is 9 cols x 10 rows)
# ==============================================================================
GLYPHS_9X10: dict[str, list[str]] = {
    # 세광병원 (Segwang General Hospital)
    "세": [
        "......#.#",
        "..#...#.#",
        "..#...#.#",
        ".#.#..#.#",
        ".#.#.##.#",
        ".#.#..#.#",
        "#...#.#.#",
        "#...#.#.#",
        "#...#.#.#",
        "......#.#",
    ],
    "광": [
        "#####..#.",
        "....#..#.",
        "....#..#.",
        "..#....##",
        "######.#.",
        ".......#.",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "병": [
        "#...#...#",
        "#...#.###",
        "#####...#",
        "#...#.###",
        "#####...#",
        "........#",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "원": [
        "..###...#",
        ".#...#..#",
        "..###...#",
        "........#",
        "######..#",
        "...#..###",
        "...#....#",
        ".#......#",
        ".#.......",
        ".#######.",
    ],
    # 천지신당 (Cheonji Shaman Shrine)
    "천": [
        "..##....#",
        "######..#",
        "..##....#",
        ".#..#.###",
        "#....#..#",
        "........#",
        ".#......#",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "지": [
        "........#",
        "#######.#",
        "...#....#",
        "..#.#...#",
        "..#.#...#",
        ".#...#..#",
        ".#...#..#",
        "#.....#.#",
        "#.....#.#",
        "........#",
    ],
    "신": [
        "...#....#",
        "..#.#...#",
        "..#.#...#",
        ".#...#..#",
        "#.....#.#",
        "........#",
        ".#......#",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "당": [
        "#####.#..",
        "#.....#..",
        "#.....###",
        "#.....#..",
        "#####.#..",
        "......#..",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "산": [
        "...#..#..",
        "..#.#.#..",
        "..#.#.###",
        ".#..#.#..",
        "#...#.#..",
        "......#..",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    # 우리마트 (Woori Neighborhood Supermarket)
    "우": [
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
        ".........",
        "#########",
        "....#....",
        "....#....",
        "....#....",
        "....#....",
    ],
    "리": [
        "######..#",
        ".....#..#",
        ".....#..#",
        ".....#..#",
        "######..#",
        "#.......#",
        "#.......#",
        "#.......#",
        "######..#",
        "........#",
    ],
    "마": [
        "......#..",
        "#####.#..",
        "#...#.#..",
        "#...#.#..",
        "#...#.###",
        "#...#.#..",
        "#...#.#..",
        "#####.#..",
        "......#..",
        "......#..",
    ],
    "트": [
        ".#######.",
        ".#.......",
        ".#.......",
        ".######..",
        ".#.......",
        ".#.......",
        ".#######.",
        ".........",
        "#########",
        ".........",
    ],
}

for _ch, _rows in GLYPHS_9X10.items():
    assert len(_rows) == 10 and all(len(r) == 9 for r in _rows), f"Bad glyph {_ch}"


def draw_hangul_sign(
    cv: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: Color,
    shadow: Color,
    spacing: int = 2,
    dim_last_corner: Color | None = None,
) -> None:
    """Render crisp 9x10 Hangul syllables with 1px drop shadow."""
    cx = x0
    for idx, ch in enumerate(text):
        rows = GLYPHS_9X10[ch]
        cv.bitmap(cx, y0, rows, fg=fg, shadow=shadow)
        if dim_last_corner is not None and idx == len(text) - 1:
            # Subtle weathered flicker on final syllable top-right stroke
            for dy in range(0, 4):
                for dx in range(6, 9):
                    if rows[dy][dx] == "#":
                        cv.p(cx + dx, y0 + dy, dim_last_corner)
        cx += 9 + spacing


# ==============================================================================
# Shared Architectural & Occult Apocalypse Micro-Detail Helpers
# ==============================================================================
def draw_talisman(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int = 4,
    h: int = 7,
    tilted: int = 0,
    aged: bool = False,
) -> None:
    """Draw a Korean yellow paper talisman (부적) with cinnabar-red vertical runes."""
    paper_hi = C("yellow", 4 if aged else 5)
    paper_mid = C("yellow", 3 if aged else 4)
    paper_edge = C("yellow", 1)
    ink_red = C("red", 2 if aged else 3)
    ink_dark = C("red", 1)

    for dy in range(h):
        shift = (dy * tilted) // max(1, h - 1)
        for dx in range(w):
            px, py = x0 + dx + shift, y0 + dy
            if dy == 0 or dy == h - 1:
                c = paper_mid if (dx > 0 and dx < w - 1) else paper_edge
            elif dx == 0:
                c = paper_hi
            elif dx == w - 1:
                c = paper_mid
            else:
                c = paper_hi if (dy % 3 != 1) else paper_mid
            cv.p(px, py, c)
        # Cinnabar vertical sigil stroke down center
        if 1 <= dy <= h - 2:
            cx = x0 + (w // 2) + shift
            if dy % 2 == 1:
                cv.p(cx, y0 + dy, ink_red)
            else:
                cv.p(cx, y0 + dy, ink_dark)
                if w >= 4 and dy in (2, h - 3):
                    cv.p(cx - 1, y0 + dy, ink_red)
    # Tiny dark corner shadow
    cv.p(x0 + w + tilted, y0 + h - 1, C("wood", 0))


def draw_quarantine_tape(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    sag: int = 1,
) -> None:
    """Draw razor-sharp yellow-and-dark diagonal hazard quarantine tape (출입통제 격리선)."""
    steps = max(1, abs(x1 - x0))
    for i in range(steps + 1):
        t = i / steps
        x = round(x0 + (x1 - x0) * t)
        arc = round(4 * sag * t * (1.0 - t))
        y = round(y0 + (y1 - y0) * t) + arc
        stripe = ((i // 2) % 2) == 0
        cv.p(x, y, C("yellow", 5 if (i % 2 == 0) else 4) if stripe else C("kuro", 1))
        cv.p(x, y + 1, C("yellow", 2) if stripe else C("kuro", 0))


def draw_blue_water_tank(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int = 24,
    h: int = 24,
) -> None:
    """Draw iconic Korean cylindrical blue PE rooftop water tank (옥상 파란 물탱크)."""
    leg_h = max(4, h // 5)
    tank_y1 = y0 + h - 1 - leg_h
    dome_h = 4
    cyl_y0 = y0 + dome_h
    cx = x0 + w // 2

    # Cast shadow under steel frame onto roof deck
    cv.rect(x0 + 2, y0 + h - 2, x0 + w + 1, y0 + h, C("kuro", 0))

    # Elevated rusty H-beam steel frame stand
    for lx in (x0 + 2, cx - 1, x0 + w - 3):
        cv.vline(lx, tank_y1 + 1, y0 + h - 1, C("steel", 1))
        cv.vline(lx + 1, tank_y1 + 1, y0 + h - 1, C("steel", 3))
    cv.hline(x0 + 1, x0 + w - 2, tank_y1 + 1, C("steel", 0))
    cv.hline(x0 + 2, x0 + w - 3, tank_y1 + 2, C("brick", 2))  # rusted cross-beam

    # 3/4 Cylindrical tank body with sunlit left specular & deep right shadow
    for y in range(cyl_y0, tank_y1 + 1):
        is_rib = (y - cyl_y0) in (3, (tank_y1 - cyl_y0) // 2, tank_y1 - cyl_y0 - 3)
        for dx in range(w):
            x = x0 + dx
            rel = dx / max(1, w - 1)
            if dx == 0 or dx == w - 1:
                idx = 0
            elif rel < 0.16:
                idx = 3
            elif rel < 0.34:
                idx = 5
            elif rel < 0.56:
                idx = 4
            elif rel < 0.78:
                idx = 3
            elif rel < 0.90:
                idx = 2
            else:
                idx = 1
            if is_rib and 0 < dx < w - 1:
                idx = max(1, idx - 1)
            if y == tank_y1 and 0 < dx < w - 1:
                idx = min(idx, 1)
            cv.p(x, y, C("blue", idx))
        # Specular highlight gleam on rib tops
        if is_rib and w >= 18:
            cv.p(x0 + w // 4, y - 1, C("blue", 5))

    # 3/4 Elliptical domed tank top + top manhole cap
    for dy in range(dome_h):
        inset = (dome_h - 1 - dy) * 2
        lx = x0 + inset
        rx = x0 + w - 1 - inset
        for x in range(lx, rx + 1):
            if x == lx or x == rx or dy == 0:
                cv.p(x, y0 + dy, C("blue", 1 if dy > 0 else 0))
            else:
                rel = (x - lx) / max(1, rx - lx)
                cv.p(x, y0 + dy, C("blue", 5 if rel < 0.45 else (4 if rel < 0.75 else 3)))
    # Top inspection hatch collar
    cap_w = max(5, w // 4)
    cap_x0 = cx - cap_w // 2
    cv.box(cap_x0, y0 - 2, cap_x0 + cap_w - 1, y0 + 1, C("blue", 0), C("blue", 4))
    cv.hline(cap_x0 + 1, cap_x0 + cap_w - 2, y0 - 1, C("blue", 5))

    # Vertical galvanized steel inspection ladder up front-right
    lad_x = x0 + (w * 3) // 5
    cv.vline(lad_x, y0 + 1, y0 + h - 1, C("steel", 5))
    cv.vline(lad_x + 3, y0 + 1, y0 + h - 1, C("steel", 3))
    for ry in range(y0 + 3, y0 + h - 1, 3):
        cv.hline(lad_x + 1, lad_x + 2, ry, C("steel", 4))
        cv.p(lad_x + 4, ry, C("blue", 0))


def draw_rooftop_ac_unit(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int = 15,
    h: int = 12,
    weathered: bool = True,
) -> None:
    """Draw detailed 3/4 outdoor AC condenser / chiller unit."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    cv.rect(x0 + 2, y1 + 1, x1 + 2, y1 + 2, C("kuro", 0))
    cv.vline(x1 + 1, y0 + 3, y1 + 1, C("kuro", 0))

    # 3/4 Top metal lid (3px deep)
    cv.hline(x0 + 1, x1 - 1, y0, C("steel", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("coolwhite", 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, C("coolwhite", 3))
    cv.p(x0, y0 + 1, C("steel", 0))
    cv.p(x1, y0 + 1, C("steel", 0))
    cv.p(x0, y0 + 2, C("steel", 0))
    cv.p(x1, y0 + 2, C("steel", 0))

    # Front housing
    cv.bevel_box(
        x0,
        y0 + 3,
        x1,
        y1,
        outer=C("steel", 0),
        hi_tl=C("coolwhite", 4),
        sh_br=C("steel", 2),
        fill=C("coolwhite", 3),
    )

    # Dark circular fan grille on left side
    fx = x0 + max(4, (w * 2) // 5 - 1)
    fy = y0 + 3 + (h - 4) // 2
    rad = min(3, (h - 6) // 2 + 1)
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            dist = dx * dx + dy * dy
            if dist <= rad * rad + 1:
                if dx == 0 or dy == 0:
                    cv.p(fx + dx, fy + dy, C("steel", 2))
                else:
                    cv.p(fx + dx, fy + dy, C("kuro", 0 if (dx + dy) % 2 == 0 else 1))
    cv.p(fx, fy, C("steel", 5))

    # Right service panel louvers & rust streak
    lx0 = fx + rad + 2
    if lx0 <= x1 - 2:
        cv.vline(lx0 - 1, y0 + 4, y1 - 1, C("steel", 2))
        for ly in range(y0 + 5, y1 - 1, 2):
            cv.hline(lx0, x1 - 2, ly, C("steel", 2))
        cv.p(x1 - 2, y0 + 4, C("red", 3) if weathered else C("green", 4))
    if weathered:
        cv.vline(x0 + 2, y1 - 2, y1 - 1, C("brick", 3))


def draw_wood_plank(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "wood",
) -> None:
    """Draw a 3px-thick nailed wooden barricade plank across a window."""
    steps = max(1, abs(x1 - x0))
    for i in range(steps + 1):
        t = i / steps
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t)
        grain = 5 if (_hnoise(x, y, 17) % 5 != 0) else 4
        cv.p(x, y - 1, C(ramp, 1))
        cv.p(x, y, C(ramp, grain))
        cv.p(x, y + 1, C(ramp, 3))
        cv.p(x, y + 2, C(ramp, 0))
    # Iron nail heads at both ends
    for nx, ny in ((x0 + 2, y0), (x1 - 2, y1)):
        cv.p(nx, ny, C("steel", 1))
        cv.p(nx, ny + 1, C("steel", 5))


# ==============================================================================
# 1. oz-bld-abandoned-hospital.png (9x9 = 144x144px)
#    Abandoned Korean General Hospital (`세광병원`)
# ==============================================================================
def _draw_hospital_ward_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    variant: int,
) -> None:
    """Draw individualized 26x20 hospital ward window with unique occult/emergency state."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    mid_x = x0 + w // 2

    # Recessed concrete lintel & stained drip sill
    cv.hline(x0 - 1, x1 + 1, y0 - 1, C("concrete", 2))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, C("concrete", 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 2, C("concrete", 1))
    # Damp rainwater streaks below window sill corners
    for sx in (x0 + 2, x1 - 3):
        streak_len = 2 + (_hnoise(sx, y1, variant) % 3)
        for dy in range(1, streak_len + 1):
            cv.p(sx, y1 + 2 + dy, C("pavement", 2 if dy == 1 else 3))

    # Aluminum outer sash & center mullion
    cv.box(x0, y0, x1, y1, C("steel", 0), C("navy", 0))
    cv.box(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C("steel", 3))

    # Interior depth per variant BEFORE mullions & planks
    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2

    if variant == 0:
        # 3F Bay 0: Dark blue-slate ward, torn pale hospital curtain on left, diagonal reflection
        cv.rect(ix0, iy0, ix1, iy1, C("glass", 0))
        for y in range(iy0, iy1 - 2):
            curtain_w = 5 - (y - iy0) // 4 + ((y // 2) % 2)
            for dx in range(max(1, curtain_w)):
                cv.p(ix0 + dx, y, C("coolwhite", 4 if dx % 2 == 0 else 2))
        cv.line(ix0 + 14, iy0 + 2, ix0 + 18, iy0 + 6, C("glass", 3))
    elif variant == 1:
        # 3F Bay 1: Eerie green bio-quarantine glow + IV drip stand silhouette!
        for y in range(iy0, iy1 + 1):
            rel = (y - iy0) / max(1, iy1 - iy0)
            g_idx = 4 if rel < 0.35 else (3 if rel < 0.7 else 2)
            cv.hline(ix0, mid_x - 1, y, C("green", g_idx))
            cv.hline(mid_x + 1, ix1, y, C("teal", max(1, g_idx - 1)))
        # Bright ceiling emergency tube & dark IV drip pole silhouette
        cv.hline(ix0 + 2, mid_x - 3, iy0 + 1, C("green", 5))
        iv_x = ix0 + 6
        cv.vline(iv_x, iy0 + 4, iy1, C("green", 0))
        cv.hline(iv_x - 2, iv_x + 2, iy0 + 4, C("green", 0))
        cv.rect(iv_x + 1, iy0 + 5, iv_x + 2, iy0 + 7, C("green", 1))
    elif variant == 2:
        # 3F Bay 2: Shattered dark void + eerie crimson handprint smudge on right pane
        cv.rect(ix0, iy0, ix1, iy1, C("kuro", 0))
        cv.rect(mid_x + 1, iy0, ix1, iy1, C("glass", 1))
        # Jagged remaining glass shards in left pane corners
        cv.line(ix0, iy0, ix0 + 4, iy0 + 2, C("glass", 4))
        cv.line(ix0, iy1, ix0 + 3, iy1 - 3, C("glass", 3))
        # Crimson smudge on right glass pane
        hx, hy = mid_x + 5, iy0 + 6
        cv.rect(hx, hy, hx + 2, hy + 3, C("red", 2))
        cv.p(hx, hy - 1, C("red", 3))
        cv.p(hx + 2, hy - 1, C("red", 2))
        cv.vline(hx + 1, hy + 4, hy + 7, C("red", 1))
    elif variant == 3:
        # 3F Bay 3: Bent Venetian blinds sagging on one side over dark ward
        cv.rect(ix0, iy0, ix1, iy1, C("navy", 0))
        for by in range(iy0 + 1, iy0 + 11, 2):
            tilt = 1 if by >= iy0 + 7 else 0
            cv.line(ix0, by, mid_x - 2, by + tilt, C("concrete", 4))
            cv.line(mid_x + 2, by, ix1, by + tilt * 2, C("concrete", 3))
    elif variant == 4:
        # 2F Bay 0: Heavily sealed quarantine room — dark interior with faint red warning LED
        cv.rect(ix0, iy0, ix1, iy1, C("kuro", 0))
        cv.rect(ix0 + 3, iy0 + 3, ix0 + 5, iy0 + 4, C("red", 3))
        cv.p(ix0 + 4, iy0 + 3, C("red", 5))
    elif variant == 5:
        # 2F Bay 1: Torn surgical-green curtain & overturned steel bed rail silhouette
        cv.rect(ix0, iy0, ix1, iy1, C("glass", 0))
        for y in range(iy0, iy1 - 1):
            w_cur = 6 if y < iy0 + 8 else 4
            cv.hline(ix1 - w_cur, ix1, y, C("teal", 3 if y % 2 == 0 else 2))
        # Tilted bed frame rail in left pane
        cv.line(ix0 + 1, iy1 - 2, mid_x - 2, iy1 - 5, C("steel", 4))
        cv.vline(ix0 + 3, iy1 - 4, iy1, C("steel", 3))
    elif variant == 6:
        # 2F Bay 2: Intense eerie green emergency monitor glow + medical cabinet silhouette!
        for y in range(iy0, iy1 + 1):
            cv.hline(ix0, ix1, y, C("teal", 2 if y > iy0 + 8 else 3))
        cv.rect(mid_x + 2, iy0 + 2, ix1 - 1, iy1 - 2, C("green", 3))
        cv.rect(mid_x + 4, iy0 + 4, ix1 - 3, iy0 + 7, C("green", 5))
        # Dark medicine cabinet silhouette on left
        cv.rect(ix0 + 1, iy0 + 4, mid_x - 3, iy1, C("teal", 0))
        cv.hline(ix0 + 2, mid_x - 4, iy0 + 8, C("teal", 2))
        # Green rim-light cast onto sill below
        cv.hline(mid_x + 1, x1 - 1, y1 + 1, C("green", 4))
    else:
        # 2F Bay 3: Flickering dim amber emergency bulb & cracked glass
        cv.rect(ix0, iy0, ix1, iy1, C("navy", 0))
        bx, by = ix0 + 6, iy0 + 4
        cv.vline(bx, iy0, by - 1, C("steel", 2))
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, C("yellow", 3))
        cv.p(bx, by, C("yellow", 5))
        cv.line(mid_x + 3, iy0 + 2, ix1 - 1, iy0 + 9, C("glass", 4))

    # Center vertical aluminum mullion & horizontal transom bar
    cv.vline(mid_x, y0 + 1, y1 - 1, C("steel", 3))
    cv.vline(mid_x - 1, y0 + 1, y1 - 1, C("steel", 1))
    cv.hline(x0 + 1, x1 - 1, y0 + 6, C("steel", 2))

    # Variant-specific wooden barricade planks & pasted yellow-red talismans (부적)
    if variant == 0:
        draw_wood_plank(cv, x0 + 1, y0 + 11, x1 - 1, y0 + 13, "wood")
        draw_talisman(cv, mid_x + 3, y0 + 8, w=4, h=7, tilted=0)
    elif variant == 1:
        draw_wood_plank(cv, x0 + 1, y0 + 13, x1 - 1, y0 + 10, "cedar")
        draw_talisman(cv, x0 + 4, y0 + 8, w=4, h=7, tilted=1)
        draw_talisman(cv, x1 - 7, y0 + 5, w=4, h=6, tilted=0, aged=True)
    elif variant == 2:
        draw_wood_plank(cv, x0 + 1, y0 + 9, x1 - 1, y0 + 14, "wood")
        draw_wood_plank(cv, x0 + 2, y0 + 15, x1 - 2, y0 + 11, "cedar")
        draw_talisman(cv, mid_x - 2, y0 + 8, w=4, h=7, tilted=0)
    elif variant == 3:
        draw_wood_plank(cv, x0 + 1, y0 + 13, x1 - 1, y0 + 12, "wood")
        draw_talisman(cv, x1 - 8, y0 + 9, w=4, h=7, tilted=-1)
    elif variant == 4:
        draw_wood_plank(cv, x0 + 1, y0 + 6, x1 - 1, y0 + 7, "wood")
        draw_wood_plank(cv, x0 + 1, y0 + 11, x1 - 1, y0 + 10, "cedar")
        draw_wood_plank(cv, x0 + 1, y0 + 15, x1 - 1, y0 + 15, "wood")
        draw_talisman(cv, x0 + 5, y0 + 5, w=4, h=7, tilted=0)
        draw_talisman(cv, mid_x - 1, y0 + 8, w=4, h=7, tilted=1)
        draw_talisman(cv, x1 - 8, y0 + 7, w=4, h=7, tilted=-1, aged=True)
    elif variant == 5:
        draw_wood_plank(cv, x0 + 1, y0 + 12, x1 - 1, y0 + 14, "cedar")
        draw_quarantine_tape(cv, x0 + 2, y0 + 8, x1 - 2, y0 + 10, sag=1)
    elif variant == 6:
        draw_wood_plank(cv, x0 + 1, y0 + 14, x1 - 1, y0 + 11, "wood")
        draw_talisman(cv, x0 + 4, y0 + 9, w=4, h=7, tilted=0)
    else:
        draw_wood_plank(cv, x0 + 1, y0 + 12, x1 - 1, y0 + 12, "wood")
        draw_talisman(cv, mid_x + 2, y0 + 9, w=4, h=7, tilted=1)


def build_abandoned_hospital() -> Canvas:
    cv = Canvas(144, 144)

    # Soft right & bottom ground contact shadows (zero pure black)
    cv.rect(140, 14, 141, 141, C("pavement", 0))
    cv.rect(4, 141, 141, 142, C("pavement", 0))
    cv.hline(6, 140, 143, C("asphalt", 0))

    # ------------------------------------------------------------------
    # 1) 3/4 RECESSED ROOFTOP SHELL (x=3..139, y=3..41 -> 27% of 144px)
    # ------------------------------------------------------------------
    # Outer concrete parapet walls
    cv.box(3, 8, 139, 38, C("concrete", 0), C("pavement", 2))
    # Stepped corner concrete piers
    cv.bevel_box(3, 6, 9, 12, C("concrete", 0), C("concrete", 6), C("concrete", 2), C("concrete", 4))
    cv.bevel_box(133, 6, 139, 12, C("concrete", 0), C("concrete", 6), C("concrete", 2), C("concrete", 4))

    # North parapet coping & inner shadow wall (y=8..13)
    cv.hline(9, 133, 8, C("concrete", 0))
    cv.hline(9, 133, 9, C("concrete", 6))
    for jx in range(18, 130, 14):
        cv.p(jx, 9, C("concrete", 3))
    cv.hline(7, 135, 10, C("concrete", 3))
    cv.hline(7, 135, 11, C("concrete", 1))
    cv.hline(7, 135, 12, C("concrete", 0))

    # West & East side parapet walls (x=3..6 and x=136..139)
    for y in range(12, 38):
        cv.p(3, y, C("concrete", 0))
        cv.p(4, y, C("concrete", 5 if y % 8 != 0 else 3))
        cv.p(5, y, C("concrete", 3))
        cv.p(6, y, C("concrete", 1))
        cv.p(136, y, C("concrete", 2))
        cv.p(137, y, C("concrete", 4 if y % 8 != 0 else 2))
        cv.p(138, y, C("concrete", 3))
        cv.p(139, y, C("concrete", 0))

    # Recessed weathered roof deck membrane (x=7..135, y=13..37)
    for y in range(13, 38):
        for x in range(7, 136):
            n = _hnoise(x, y, 31)
            if (x - 7) % 22 == 0 or (y - 13) % 9 == 0:
                c = C("asphalt", 1)  # tar expansion joints
            elif n < 35:
                c = C("pavement", 1)
            elif n < 185:
                c = C("pavement", 2)
            else:
                c = C("asphalt", 3)
            cv.p(x, y, c)
    # Parapet north/west shadow + stagnant rainwater puddle + moss tufts
    cv.hline(7, 135, 13, C("asphalt", 0))
    cv.vline(7, 13, 37, C("asphalt", 0))
    for py in range(30, 34):
        for px in range(25, 38):
            if (px - 31) ** 2 + ((py - 31) * 2) ** 2 <= 32:
                cv.p(px, py, C("tile", 1 if py <= 31 else 2))
    for mx, my in ((39, 15), (40, 15), (90, 34), (91, 35), (132, 35)):
        cv.p(mx, my, C("moss", 3))
        cv.p(mx + 1, my, C("moss", 2))

    # Left Rooftop Elevator/Stairwell Penthouse (x=10..38, y=2..28)
    cv.rect(12, 26, 41, 29, C("kuro", 0))  # cast shadow
    cv.rect(39, 7, 41, 27, C("kuro", 0))
    # Overhanging concrete roof slab of penthouse
    cv.bevel_box(9, 2, 39, 6, C("concrete", 0), C("concrete", 6), C("concrete", 2), C("concrete", 5))
    # Penthouse walls with weathered stains
    cv.bevel_box(10, 6, 38, 27, C("concrete", 0), C("concrete", 4), C("concrete", 1), C("concrete", 3))
    for y in range(8, 26):
        for x in range(12, 37):
            if _hnoise(x, y, 53) < 32:
                cv.p(x, y, C("pavement", 2))
    # Air intake louvers on left + rusted steel fire door with talisman on right
    for ly in range(10, 19, 2):
        cv.hline(13, 21, ly, C("concrete", 1))
        cv.hline(13, 21, ly + 1, C("concrete", 4))
    cv.box(24, 10, 34, 26, C("steel", 0), C("steel", 2))
    cv.vline(25, 11, 25, C("steel", 4))
    cv.p(32, 18, C("yellow", 4))  # doorknob
    cv.vline(26, 22, 25, C("brick", 3))  # rust streak
    draw_talisman(cv, 28, 12, w=3, h=6, tilted=0)

    # Center Industrial Twin HVAC Chiller Units & Galvanized Air Duct (x=45..92, y=12..34)
    draw_rooftop_ac_unit(cv, 46, 13, w=18, h=13, weathered=True)
    draw_rooftop_ac_unit(cv, 68, 13, w=18, h=13, weathered=True)
    # Horizontal galvanized sheet-metal air duct along roof deck (x=48..93, y=29..34)
    cv.rect(49, 34, 94, 35, C("kuro", 0))
    cv.box(48, 29, 93, 33, C("steel", 0), C("steel", 3))
    cv.hline(49, 92, 30, C("steel", 5))
    for dx in range(54, 90, 7):
        cv.vline(dx, 30, 32, C("steel", 2))
    # Vertical duct elbow connecting AC units
    cv.box(88, 20, 93, 30, C("steel", 0), C("steel", 4))
    cv.vline(89, 21, 29, C("steel", 5))

    # Right Iconic Korean Cylindrical Blue Rooftop Water Tank (x=99..129, y=4..34)
    draw_blue_water_tank(cv, 99, 4, w=30, h=30)

    # Rusted Iron Safety Railing along inner front parapet (x=10..133, y=34..37)
    for rx in range(10, 134):
        rust = (_hnoise(rx, 35, 91) % 5) == 0
        if rx % 8 == 0:
            cv.vline(rx, 34, 37, C("brick", 3) if rust else C("steel", 2))
        cv.p(rx, 34, C("orange", 3) if rust else C("steel", 5))
        cv.p(rx, 36, C("brick", 2) if rust else C("steel", 3))

    # Projecting South Roof Cornice & Drip Shadow (y=38..42)
    cv.hline(2, 140, 38, C("concrete", 0))
    cv.hline(3, 139, 39, C("concrete", 6))
    for jx in range(16, 136, 16):
        cv.p(jx, 39, C("concrete", 4))
    cv.hline(2, 140, 40, C("concrete", 4))
    cv.hline(2, 140, 41, C("concrete", 1))
    cv.p(2, 39, C("concrete", 0))
    cv.p(140, 39, C("concrete", 0))
    cv.hline(3, 139, 42, C("pavement", 0))  # cornice soffit shadow

    # ------------------------------------------------------------------
    # 2) 3F & 2F HOSPITAL FACADE (Pale Concrete + Ceramic Hospital Tile)
    # ------------------------------------------------------------------
    for y in range(43, 96):
        for x in range(3, 140):
            if x in (3, 139):
                cv.p(x, y, C("concrete", 0))
                continue
            # Clean pale hospital ceramic tile spandrels with soft mortar courses
            if y % 5 == 0:
                c = C("tile", 4)
            elif (x + (y // 5) * 4) % 8 == 0:
                c = C("coolwhite", 2)
            else:
                n = _hnoise(x, y, 77)
                c = C("coolwhite", 4 if n > 155 else 3) if n > 45 else C("tile", 5)
            # Subtle soot/rain staining directly under cornice & floor belt
            if y == 43 or y == 71:
                c = C("concrete", 3 if _hnoise(x, y, 19) > 95 else 2)
            cv.p(x, y, c)

    # 5 Structural Concrete Pilasters dividing 4 Ward Bays
    pilasters = [(4, 8), (39, 43), (70, 73), (101, 105), (134, 138)]
    for px0, px1 in pilasters:
        for y in range(43, 96):
            for x in range(px0, px1 + 1):
                if x == px0:
                    c = C("concrete", 5)
                elif x == px1:
                    c = C("concrete", 2)
                else:
                    c = C("concrete", 4 if (y % 6 != 0) else 3)
                cv.p(x, y, c)

    # Horizontal Floor Spandrel Belt between 3F & 2F (y=68..70)
    cv.hline(3, 139, 68, C("concrete", 1))
    cv.hline(4, 138, 69, C("concrete", 5))
    cv.hline(3, 139, 70, C("concrete", 2))

    # External rusted rainwater downspout along Pilaster 1 (x=40..41, y=41..95)
    for y in range(41, 96):
        cv.p(40, y, C("steel", 4 if y % 9 != 0 else 2))
        cv.p(41, y, C("steel", 1))
        if y % 12 == 5:
            cv.hline(39, 42, y, C("brick", 3))  # rusted pipe clamp

    # 8 Distinct 3F & 2F Ward Windows (zero identical clones!)
    bays = [(10, 37), (45, 68), (75, 99), (107, 132)]
    for b_idx, (bx0, bx1) in enumerate(bays):
        _draw_hospital_ward_window(cv, bx0, 46, bx1 - bx0 + 1, 19, variant=b_idx)
        _draw_hospital_ward_window(cv, bx0, 72, bx1 - bx0 + 1, 19, variant=4 + b_idx)

    # Vertical Occult Cinnabar Banner Seals on Central Concrete Pier (x=70..73)
    draw_talisman(cv, 70, 51, w=4, h=9, tilted=0)
    draw_talisman(cv, 70, 77, w=4, h=9, tilted=0, aged=True)

    # ------------------------------------------------------------------
    # 3) FRAMED MAIN HOSPITAL FASCIA SIGNBOARD (Pictograms, y=96..111, signSlot dx=2,dy=6,5x1 -> x=32..111)
    # ------------------------------------------------------------------
    cv.bevel_box(
        3,
        96,
        139,
        111,
        outer=C("steel", 0),
        hi_tl=C("steel", 5),
        sh_br=C("steel", 2),
        fill=C("navy", 0),
    )
    # Subtle medical teal bottom accent bar along fascia interior
    cv.hline(5, 137, 109, C("teal", 2))
    for gx in range(34, 110):
        cv.p(gx, 109, C("teal", 4 if gx % 3 != 0 else 3))

    # Left Flank (`x=8..28, y=98..108`): Clinical Ward Bed + IV Drip Pole Pictogram (zero text, zero red!)
    cv.box(8, 98, 28, 108, C("steel", 2), C("navy", 1))
    # IV drip stand on left (x=11..13, y=100..106)
    cv.vline(12, 100, 106, C("steel", 4))
    cv.hline(11, 13, 100, C("steel", 5))
    cv.rect(13, 101, 14, 102, C("teal", 5))  # glowing mint IV bag
    # Hospital bed frame, pillow & patient blanket (x=15..26, y=101..106)
    cv.vline(15, 101, 106, C("coolwhite", 5))  # headboard
    cv.vline(26, 103, 106, C("coolwhite", 4))  # footboard
    cv.rect(16, 102, 18, 103, C("white", 6))   # white pillow
    cv.rect(19, 103, 25, 104, C("teal", 4))    # surgical-mint blanket
    cv.hline(15, 26, 105, C("steel", 4))       # bed rail

    # Central `signSlot` Module (`x=32..111, y=96..111`, 5x1 tiles):
    # Subtle vertical modular seam dividers at x=32 & x=111 so `oz-sign-ko-hospital.png` swaps seamlessly
    cv.vline(32, 97, 110, C("steel", 2))
    cv.vline(111, 97, 110, C("steel", 2))

    # (A) Geneva-Compliant Backlit Emerald Hospital Cross Emblem (`x=35..49, y=98..109`)
    cv.bevel_box(35, 98, 49, 109, C("steel", 1), C("white", 6), C("coolwhite", 3), C("white", 5))
    # Crisp 1px shadow + symmetrical emerald medical cross (`green[3..4]`)
    cv.rect(41, 100, 44, 108, C("green", 1))
    cv.rect(38, 103, 47, 105, C("green", 1))
    cv.rect(41, 100, 43, 107, C("green", 3))
    cv.rect(38, 102, 46, 105, C("green", 3))
    cv.hline(41, 43, 100, C("green", 4))
    cv.hline(38, 46, 102, C("green", 4))
    cv.p(41, 100, C("green", 5))
    cv.p(38, 102, C("green", 5))

    # (B) Cyan/Mint ECG Lifeline Pulse Monitor Cartouche (`x=52..91, y=98..108`)
    cv.box(52, 98, 91, 108, C("teal", 1), C("kuro", 0))
    for gx in range(55, 89, 4):
        for gy in (100, 103, 106):
            cv.p(gx, gy, C("teal", 0))
    # Baseline & crisp P-Q-R-S-T heartbeat spikes across x=54..89
    ecg_pts = [
        (54, 104), (57, 104), (59, 103), (61, 104),
        (63, 106), (65, 99), (67, 107), (69, 102), (71, 104),
        (75, 104), (77, 103), (79, 104),
        (81, 106), (83, 100), (85, 107), (87, 103), (89, 104),
    ]
    for i in range(len(ecg_pts) - 1):
        x0_p, y0_p = ecg_pts[i]
        x1_p, y1_p = ecg_pts[i + 1]
        cv.line(x0_p, y0_p + 1, x1_p, y1_p + 1, C("teal", 1))
        cv.line(x0_p, y0_p, x1_p, y1_p, C("green", 4) if i < 8 else C("teal", 4))
    for pkx, pky in ((65, 99), (83, 100)):
        cv.p(pkx, pky, C("white", 6))
        cv.p(pkx, pky + 1, C("green", 5))
    cv.p(89, 104, C("green", 5))  # live scan cursor dot

    # (C) Winged Caduceus / Medical Staff Emblem (`x=94..108, y=98..108`)
    cv.box(94, 98, 108, 108, C("steel", 2), C("navy", 1))
    # Central golden/white staff + emerald/mint twin wings & serpent curves
    cv.vline(101, 99, 107, C("white", 6))
    cv.p(101, 99, C("yellow", 5))
    # Outspread wings at y=100..101
    cv.hline(96, 100, 100, C("teal", 5))
    cv.hline(102, 106, 100, C("teal", 5))
    cv.hline(97, 99, 101, C("green", 4))
    cv.hline(103, 105, 101, C("green", 4))
    # Intertwined serpent figure-8 around staff (y=102..106)
    for sy_c, lx_c, rx_c in ((102, 99, 103), (103, 100, 102), (104, 99, 103), (105, 100, 102), (106, 100, 102)):
        cv.p(lx_c, sy_c, C("green", 4))
        cv.p(rx_c, sy_c, C("teal", 4))

    # Right Flank (`x=113..136, y=99..108`): Shattered dark acrylic sub-panel exposing dead tube & wires
    cv.box(113, 99, 136, 108, C("steel", 2), C("kuro", 0))
    cv.line(114, 100, 119, 107, C("coolwhite", 3))
    cv.hline(118, 133, 103, C("steel", 2))  # exposed dead fluorescent tube
    cv.line(127, 100, 130, 105, C("orange", 4))  # dangling copper wire

    # ------------------------------------------------------------------
    # 4) 1F GROUND FLOOR & SHATTERED ER ENTRANCE (dx=3..4 -> x=48..79)
    # ------------------------------------------------------------------
    for y in range(112, 141):
        for x in range(3, 140):
            if x in (3, 139):
                cv.p(x, y, C("stone", 0))
            elif y >= 135:
                # Dark granite dado plinth
                cv.p(x, y, C("pavement", 1 if (x + y) % 5 == 0 else 2))
            else:
                n = _hnoise(x, y, 105)
                cv.p(x, y, C("concrete", 3 if n > 80 else 2))

    # Left 1F Boarded Reception Window + Sandbag Barricade (x=8..38, y=116..134)
    cv.box(8, 116, 38, 133, C("steel", 0), C("kuro", 0))
    cv.box(9, 117, 37, 132, C("steel", 2))
    cv.vline(23, 117, 132, C("steel", 2))
    cv.line(10, 118, 15, 122, C("glass", 4))
    draw_wood_plank(cv, 9, 121, 37, 123, "wood")
    draw_wood_plank(cv, 9, 128, 37, 126, "cedar")
    draw_talisman(cv, 16, 119, w=4, h=7, tilted=0)
    draw_talisman(cv, 27, 120, w=4, h=7, tilted=1, aged=True)
    # Stacked quarantine sandbags along left wall foot (x=6..36, y=134..140)
    for row_i, sy in enumerate((137, 134)):
        sx_start = 7 + row_i * 4
        sx_end = 35 - row_i * 3
        for bx in range(sx_start, sx_end, 9):
            cv.box(bx, sy, bx + 8, sy + 3, C("straw", 0), C("straw", 3))
            cv.hline(bx + 1, bx + 7, sy + 1, C("straw", 4))

    # Right 1F Cracked Triage Window with Eerie Green Bio-Glow + Biohazard Drum (x=104..134)
    cv.box(104, 116, 134, 133, C("steel", 0), C("teal", 1))
    cv.box(105, 117, 133, 132, C("steel", 3))
    cv.rect(106, 118, 118, 131, C("green", 2))
    cv.hline(108, 116, 119, C("green", 5))  # eerie green exam lamp
    cv.vline(119, 117, 132, C("steel", 3))
    # Jagged glass break in right pane
    cv.rect(121, 121, 131, 131, C("kuro", 0))
    cv.line(120, 118, 124, 122, C("glass", 5))
    cv.line(132, 119, 128, 124, C("glass", 4))
    draw_wood_plank(cv, 105, 126, 133, 124, "wood")
    draw_talisman(cv, 113, 120, w=4, h=7, tilted=-1)
    # Yellow cylindrical medical biohazard barrel on right sidewalk (x=125..135, y=129..140)
    cv.box(125, 129, 134, 140, C("yellow", 0), C("yellow", 4))
    cv.vline(126, 130, 139, C("yellow", 5))
    cv.vline(133, 130, 139, C("yellow", 2))
    cv.hline(125, 134, 133, C("red", 3))
    cv.p(129, 135, C("red", 3))
    cv.p(130, 136, C("kuro", 0))

    # CENTERED ER ENTRANCE (centered across dx=3..4 -> x=48..79, spanning x=43..97)
    # Projecting Clinical Teal/Emerald Emergency Canopy (Geneva-compliant, zero red cross, x=42..98, y=113..119)
    cv.bevel_box(42, 113, 98, 118, C("teal", 0), C("teal", 4), C("teal", 1), C("teal", 2))
    # Left & right mini emerald-on-white crosses + mint ECG soffit strip
    for cx in (46, 91):
        cv.rect(cx, 114, cx + 4, 117, C("white", 6))
        cv.vline(cx + 2, 114, 117, C("green", 3))
        cv.hline(cx + 1, cx + 3, 115, C("green", 4))
    cv.hline(54, 86, 115, C("white", 6))
    cv.hline(57, 83, 117, C("green", 4))
    cv.hline(43, 97, 119, C("kuro", 0))

    # Stainless-steel ER Door Frame & Breached Automatic Doors (x=45..95, y=120..138)
    # Note: dx=3..4 = x=48..79 sits squarely inside the open shattered ER portal!
    cv.box(45, 120, 95, 138, C("steel", 0), C("kuro", 0))
    cv.vline(46, 120, 138, C("steel", 4))
    cv.vline(94, 120, 138, C("steel", 4))
    cv.hline(46, 94, 120, C("steel", 4))

    # Left automatic glass door jammed & shattered (x=47..59, y=121..137)
    cv.box(47, 121, 59, 137, C("steel", 3), C("glass", 1))
    cv.rect(49, 126, 57, 136, C("kuro", 0))  # smashed lower glass hole
    cv.line(48, 122, 53, 126, C("glass", 5))
    cv.line(58, 123, 55, 127, C("glass", 4))
    draw_talisman(cv, 51, 122, w=4, h=7, tilted=0)

    # Right automatic glass door half-derailed at an angle (x=83..93, y=121..137)
    cv.box(83, 121, 93, 137, C("steel", 2), C("glass", 2))
    cv.line(85, 123, 91, 129, C("glass", 5))
    cv.rect(85, 131, 91, 136, C("kuro", 0))

    # Deep ER Lobby Interior (x=60..82, y=121..137): Glowing green `비상구` sign + ER stretcher!
    cv.rect(67, 122, 74, 124, C("green", 4))
    cv.hline(68, 73, 123, C("white", 6))  # glowing Korean green exit sign
    # Abandoned blood-stained white ER stretcher gurney inside doorway (x=62..78, y=131..137)
    cv.hline(62, 78, 131, C("white", 5))
    cv.hline(62, 78, 132, C("coolwhite", 3))
    cv.hline(66, 72, 131, C("red", 2))  # crimson stain on sheet
    cv.vline(64, 133, 137, C("steel", 4))
    cv.vline(76, 133, 137, C("steel", 4))
    cv.line(64, 133, 76, 136, C("steel", 2))

    # Crossed Yellow-and-Dark Quarantine Caution Tapes across ER Portal (x=46..94)
    draw_quarantine_tape(cv, 46, 125, 94, 129, sag=2)
    draw_quarantine_tape(cv, 46, 133, 83, 130, sag=1)

    # Orange/white quarantine traffic cone on left of ramp (x=43..47, y=134..140)
    cv.hline(43, 47, 140, C("orange", 2))
    cv.hline(44, 46, 139, C("orange", 4))
    cv.hline(44, 46, 137, C("white", 6))
    cv.p(45, 135, C("orange", 5))
    cv.p(45, 136, C("orange", 4))

    # Concrete ER Threshold & Wheelchair Ramp spanning dx=3..4..5 (x=42..98, y=139..142)
    cv.hline(42, 98, 139, C("concrete", 5))
    cv.hline(42, 98, 140, C("concrete", 3))
    cv.hline(42, 98, 141, C("concrete", 1))
    # Yellow tactile safety bumps at ER threshold
    for tx in range(49, 79, 3):
        cv.p(tx, 139, C("yellow", 4))

    return cv


# ==============================================================================
# 2. oz-bld-shaman-shrine.png (6x6 = 96x96px)
#    Eerie Korean Mudang Fortune/Exorcism Shrine House (`천지신당`)
# ==============================================================================
def _draw_cheongsachorong(cv: Canvas, cx: int, y0: int) -> None:
    """Draw authentic Korean red-and-blue silk lantern (청사초롱: crimson top, blue bottom)."""
    # Hanging iron hook
    cv.vline(cx, y0 - 2, y0 - 1, C("wood", 0))
    # Top lacquered wood cap
    cv.hline(cx - 3, cx + 3, y0, C("darkwood", 0))
    cv.hline(cx - 2, cx + 2, y0 + 1, C("darkwood", 2))

    # Upper half: Glowing crimson-red silk (y0+2 .. y0+6)
    widths = [4, 5, 5, 5, 5, 5, 5, 4]
    for dy, hw in enumerate(widths):
        y = y0 + 2 + dy
        is_red = dy < 4
        for dx in range(-hw, hw + 1):
            ax = abs(dx)
            if is_red:
                if ax == hw:
                    c = C("red", 1)
                elif ax == hw - 1:
                    c = C("red", 3)
                elif ax <= 1 and dy in (1, 2, 3):
                    c = C("orange", 5 if ax == 0 else 4)  # inner candle glow
                else:
                    c = C("red", 4)
            else:
                if ax == hw:
                    c = C("blue", 0)
                elif ax == hw - 1:
                    c = C("blue", 2)
                elif ax <= 1 and dy == 4:
                    c = C("blue", 5)  # candle glow bleeding into blue silk
                else:
                    c = C("blue", 3 if dx % 2 == 0 else 4)
            cv.p(cx + dx, y, c)

    # Bottom lacquered wood cap + crimson/gold tassel
    cv.hline(cx - 3, cx + 3, y0 + 10, C("darkwood", 0))
    cv.vline(cx, y0 + 11, y0 + 13, C("red", 3))
    cv.p(cx, y0 + 11, C("yellow", 4))


def _draw_taeguk_lotus_crest(cv: Canvas, cx: int, cy: int) -> None:
    """Draw swastika-free traditional Korean red/blue/white Taeguk & lotus shrine emblem."""
    # Gold outer ring (radius ~4.5px inside 9x9 box)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if 13 <= d2 <= 20:
                cv.p(cx + dx, cy + dy, C("yellow", 4 if dy <= 0 else 2))
            elif d2 < 13:
                # Swirling red upper / blue lower Korean Taeguk with white lotus rim
                swirl = dy + (1 if dx > 0 else (-1 if dx < 0 else 0))
                if swirl < 0:
                    cv.p(cx + dx, cy + dy, C("red", 4 if dx <= 0 else 3))
                elif swirl > 0:
                    cv.p(cx + dx, cy + dy, C("blue", 4 if dx <= 0 else 2))
                else:
                    cv.p(cx + dx, cy + dy, C("white", 6))
    # Crisp white lotus petal accents at cardinal points
    for px, py in ((cx, cy - 4), (cx, cy + 4), (cx - 4, cy), (cx + 4, cy)):
        cv.p(px, py, C("white", 6))


def _draw_onggi_jar(cv: Canvas, cx: int, y_bot: int, r: int, h: int, talisman_band: bool = False) -> None:
    """Draw glazed dark-brown Korean earthenware Onggi crock (장독 항아리)."""
    y_top = y_bot - h + 1
    # Overhanging Onggi lid (`뚜껑`)
    cv.hline(cx - r, cx + r, y_top, C("darkwood", 0))
    cv.hline(cx - r + 1, cx + r - 1, y_top + 1, C("cha", 4))
    cv.p(cx, y_top - 1, C("cha", 5))
    # Rounded earthenware belly
    for dy in range(2, h):
        y = y_top + dy
        rel = (dy - 2) / max(1, h - 3)
        w = r if 0.2 <= rel <= 0.75 else max(2, r - 1)
        for dx in range(-w, w + 1):
            if dx == -w or dx == w or dy == h - 1:
                c = C("darkwood", 0)
            elif dx == -w + 1 and 0.25 <= rel <= 0.65:
                c = C("cha", 5)  # ceramic glaze specular
            elif dx < 0:
                c = C("cha", 3)
            elif dx == 0:
                c = C("cha", 2)
            else:
                c = C("darkwood", 2)
            cv.p(cx + dx, y, c)
        if talisman_band and dy == h // 2:
            # White hanji ritual band tied around jar belly
            cv.hline(cx - w + 1, cx + w - 1, y, C("white", 5))
            cv.p(cx, y, C("red", 3))


def build_shaman_shrine() -> Canvas:
    cv = Canvas(96, 96)

    # Soft ground contact shadow
    cv.rect(8, 93, 92, 94, C("stone", 0))
    cv.hline(10, 91, 95, C("pavement", 0))

    # ------------------------------------------------------------------
    # 1) CURVED KOREAN `kawara` GREY-TILE 3/4 ROOF (x=9..93, y=5..42)
    # ------------------------------------------------------------------
    # Upturned Korean Hanok ridge beam (`용마루`, y=6..10) with sculpted end finials (`망와`)
    for ex0 in (12, 83):
        cv.box(ex0, 5, ex0 + 4, 10, C("kawara", 0), C("kawara", 4))
        cv.hline(ex0 + 1, ex0 + 3, 6, C("kawara", 6))
        cv.p(ex0 + 2, 4, C("kawara", 0))

    # Main layered ridge course (x=16..83, y=7..10)
    cv.hline(16, 83, 7, C("kawara", 0))
    for x in range(16, 84):
        joint = (x % 6) == 0
        cv.p(x, 8, C("kawara", 3 if joint else 6))
        cv.p(x, 9, C("kawara", 2 if joint else 4))
        cv.p(x, 10, C("kawara", 0))

    # Sloping 3/4 curved kawara tile roof plane (y=11..38)
    # Concave Korean gable flare + scalloped horizontal tile lips every 4px!
    for y in range(11, 39):
        dy = y - 11
        flare = (dy * dy) // 95 + dy // 7
        lx = max(9, 15 - flare)
        rx = min(92, 84 + flare)
        course_mod = dy % 4

        cv.p(lx - 1, y, C("kawara", 0))
        cv.p(rx + 1, y, C("kawara", 0))

        for x in range(lx, rx + 1):
            col_mod = (x - 10) % 5
            weathered_tile = _hnoise(x // 5, y // 4, 61) < 48
            base_ramp = "ibushi" if weathered_tile else "kawara"
            if col_mod == 0:
                # Convex round ridge tile (`수키와`) sunlit left edge
                idx = 6 if course_mod == 0 else (5 if course_mod < 3 else 3)
            elif col_mod == 1:
                # Convex ridge tile right slope
                idx = 4 if course_mod < 3 else 1
            elif col_mod == 2:
                # Deep shadow groove beside ridge
                idx = 1 if course_mod < 3 else 0
            elif col_mod == 3:
                # Concave pan tile (`암키와`) scalloped lip & trough
                idx = 4 if course_mod == 2 else (2 if course_mod < 2 else 0)
            else:
                idx = 4 if course_mod == 2 else (3 if course_mod < 2 else 0)
            if x > 72 and idx > 1:
                idx -= 1
            cv.p(x, y, C(base_ramp, idx))

    # Organic green moss tufts (`이끼`) growing along weathered roof tile seams
    moss_patches = [
        (24, 19, 5),
        (26, 20, 4),
        (57, 16, 5),
        (71, 25, 6),
        (73, 26, 4),
        (38, 31, 5),
        (63, 33, 4),
    ]
    for mx, my, mw in moss_patches:
        for dx in range(mw):
            cv.p(mx + dx, my, C("moss", 4 if dx % 2 == 0 else 3))
            if dx % 2 == 1:
                cv.p(mx + dx, my + 1, C("moss", 2))
        cv.p(mx + 1, my - 1, C("foliage", 3))

    # Upturned Eaves Row with Round Lotus End-Cap Tiles (`수막새`, y=39..41)
    cv.hline(8, 93, 39, C("kawara", 0))
    for x in range(9, 93):
        col_mod = (x - 10) % 5
        if col_mod in (0, 1):
            cv.p(x, 40, C("kawara", 7 if col_mod == 0 else 5))
            cv.p(x, 41, C("kawara", 4))
        else:
            cv.p(x, 40, C("kawara", 2))
            cv.p(x, 41, C("kawara", 0))
    cv.p(8, 40, C("kawara", 0))
    cv.p(93, 40, C("kawara", 0))
    # Upturned corner eaves tips (`처마 끝 번쩍임`)
    cv.p(7, 38, C("kawara", 0))
    cv.p(8, 38, C("kawara", 6))
    cv.p(94, 38, C("kawara", 0))
    cv.p(93, 38, C("kawara", 5))

    # Exposed Traditional Wooden Rafters (`서까래`) & Dancheong Trim (y=42..45)
    cv.hline(12, 89, 42, C("darkwood", 0))
    for x in range(13, 89):
        if (x - 13) % 4 in (0, 1):
            cv.p(x, 43, C("cedar", 4 if (x - 13) % 4 == 0 else 2))
            cv.p(x, 44, C("wood", 2))
        else:
            cv.p(x, 43, C("darkwood", 1))
            cv.p(x, 44, C("darkwood", 0))
    # Subtle Korean Dancheong celadon-green & cinnabar-red lintel stripe (y=45)
    for x in range(13, 89):
        cv.p(x, 45, C("midori", 3) if (x // 6) % 2 == 0 else C("aka", 3))

    # ------------------------------------------------------------------
    # 3) MAIN SHRINE WOODEN PLAQUE (Pictogram Medallion, signSlot dx=2,dy=3,3x1 -> x=32..79, y=48..63)
    # ------------------------------------------------------------------
    # Background upper plaster wall & outer Hanok timber pillars (y=46..61)
    cv.rect(13, 46, 88, 61, C("cream", 3))
    cv.hline(18, 83, 46, C("wood", 1))
    cv.hline(18, 83, 47, C("cream", 2))
    cv.rect(13, 46, 17, 61, C("wood", 2))
    cv.rect(84, 46, 88, 61, C("wood", 2))
    cv.vline(13, 46, 88, C("wood", 0))
    cv.vline(88, 46, 88, C("wood", 0))

    # Left Upper Wall Ritual Brass Sun-Moon Mirror (`명두`) & Taeguk Crest (center 24, 54)
    _draw_taeguk_lotus_crest(cv, 24, 54)

    # Carved Dark Lacquered Wooden Plaque (`현판`, x=32..79, y=48..61 -> exact 48x14 inside signSlot dx=2,dy=3!)
    cv.bevel_box(
        32,
        48,
        79,
        61,
        outer=C("wood", 0),
        hi_tl=C("cedar", 5),
        sh_br=C("wood", 2),
        fill=C("kuro", 0),
    )
    # Brass corner bosses on wooden plaque
    for bx, by in ((34, 50), (77, 50), (34, 59), (77, 59)):
        cv.p(bx, by, C("yellow", 4))

    # Central Carved Golden Lotus & Three-Legged Samjoko Sun Medallion (`삼족오·금련 문양`, center x=55..56, y=54..55)
    # Outer golden sun-lotus halo
    for dy in range(-4, 5):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            px_m, py_m = 55 + dx, 54 + dy
            if 15 <= d2 <= 22:
                cv.p(px_m, py_m, C("yellow", 5 if (dx + dy) <= 0 else 3))
            elif d2 < 15:
                cv.p(px_m, py_m, C("red", 2 if dy > 0 else 3))
    # Golden lotus cardinal petals + sacred Three-Legged Samjoko silhouette inside sun disc
    for lx_p, ly_p in ((55, 50), (55, 59), (50, 54), (60, 54)):
        cv.p(lx_p, ly_p, C("yellow", 5))
    # Crisp golden Samjoko wings, head & 3 sacred legs
    cv.p(55, 52, C("yellow", 5))                  # crown/head
    cv.hline(52, 58, 53, C("yellow", 5))          # outspread sun-bird wings
    cv.hline(53, 57, 54, C("orange", 5))          # body core
    cv.p(55, 55, C("yellow", 4))                  # tail/torso
    for leg_x in (53, 55, 57):                    # three sacred legs (`삼족`)
        cv.p(leg_x, 56, C("yellow", 4))
        cv.p(leg_x, 57, C("orange", 4))

    # Flanking Left (`x=37..46`) & Right (`x=65..74`) Carved Ritual Shaman Bells (`무구 방울`) w/ Red Silk Tassels
    for bcx in (41, 70):
        cv.hline(bcx - 1, bcx + 1, 51, C("red", 3))       # crimson silk ribbon knot
        cv.p(bcx, 50, C("red", 4))
        cv.hline(bcx - 2, bcx + 2, 52, C("yellow", 5))    # brass bell crown
        cv.rect(bcx - 3, 53, bcx + 3, 56, C("yellow", 4)) # golden ritual bell body
        cv.vline(bcx - 2, 53, 55, C("yellow", 5))         # bell highlight
        cv.vline(bcx + 2, 53, 56, C("orange", 3))         # bell shadow
        cv.hline(bcx - 3, bcx + 3, 57, C("yellow", 3))    # flared bell lip
        cv.p(bcx, 56, C("kuro", 0))                       # bell slit
        cv.p(bcx, 58, C("yellow", 5))                     # clapper bead

    # ------------------------------------------------------------------
    # 4) 1F SHRINE FACADE, SACRED `금줄` ROPE, `청사초롱` & LATTICE DOORS (dx=2..3)
    # ------------------------------------------------------------------
    # Traditional Korean lime-plaster walls (`회벽`, x=14..87, y=62..87)
    for y in range(62, 88):
        for x in range(14, 88):
            n = _hnoise(x, y, 89)
            if y >= 84:
                c = C("stone", 3 if n > 90 else 2)  # damp lower plaster
            else:
                c = C("cream", 4 if n > 70 else 3)
            cv.p(x, y, c)

    # Heavy dark Hanok timber columns (`기둥`)
    for px0, px1 in ((13, 17), (30, 33), (62, 65), (84, 88)):
        for y in range(62, 88):
            cv.p(px0, y, C("wood", 0))
            for x in range(px0 + 1, px1):
                cv.p(x, y, C("wood", 3 if x == px0 + 1 else 2))
            cv.p(px1, y, C("wood", 0))
    # Horizontal wooden lintel beam (`인방`, y=62..64; sits cleanly at bottom 2px of dy=3 + top of dy=4)
    cv.hline(14, 87, 62, C("wood", 0))
    cv.hline(14, 87, 63, C("wood", 3))
    cv.hline(14, 87, 64, C("wood", 1))

    # CENTERED KOREAN LATTICE DOORS (`창호 격자문`, dx=2..3 -> x=32..63, inside x=34..61, y=65..87)
    cv.box(34, 65, 61, 87, C("wood", 0), C("yellow", 4))
    # Warm eerie backlit hanji paper gradient + indoor shaman altar candle silhouette!
    for y in range(66, 87):
        for x in range(35, 61):
            dist = abs(x - 48) + abs(y - 77) // 2
            if dist <= 5:
                c = C("yellow", 5)
            elif dist <= 10:
                c = C("orange", 4)
            elif dist <= 15:
                c = C("yellow", 3)
            else:
                c = C("cream", 3)
            cv.p(x, y, c)
    # Dark silhouette of indoor shrine altar table & two burning candles behind paper (x=42..54, y=76..86)
    cv.rect(42, 81, 53, 86, C("red", 1))
    cv.hline(41, 54, 80, C("wood", 1))
    for candle_x in (44, 51):
        cv.vline(candle_x, 76, 79, C("red", 2))
        cv.p(candle_x, 75, C("white", 6))
        cv.p(candle_x, 74, C("orange", 5))
    # Brass incense burner silhouette at altar center
    cv.rect(47, 78, 48, 79, C("wood", 2))

    # 4-leaf lattice muntins (`띠살` vertical & horizontal wooden bars)
    cv.vline(47, 65, 87, C("wood", 0))
    cv.vline(48, 65, 87, C("wood", 1))
    for vx in (38, 42, 53, 57):
        cv.vline(vx, 66, 86, C("wood", 2))
    for hy in range(69, 86, 4):
        cv.hline(35, 60, hy, C("wood", 2))
    # Brass ring pulls on central doors
    cv.p(46, 76, C("yellow", 5))
    cv.p(49, 76, C("yellow", 5))

    # SACRED TWISTED STRAW ROPE (`금줄`) STRETCHED ACROSS LINTEL (x=15..85, y=62..67)
    for x in range(15, 86):
        t = (x - 15) / 70.0
        ry = 62 + round(4.0 * t * (1.0 - t) * 3.0)  # natural catenary sag to y=65
        braid = (x % 2) == 0
        cv.p(x, ry, C("straw", 5 if braid else 3))
        cv.p(x, ry + 1, C("straw", 2 if braid else 4))

    # Ritual attachments hanging from `금줄`: white `한지` paper tabs, red chili peppers (`고추`), black charcoal (`숯`)
    for hx, kind in ((22, "paper"), (29, "pepper"), (37, "paper"), (45, "charcoal"), (51, "pepper"), (59, "paper"), (67, "pepper"), (75, "paper")):
        t = (hx - 15) / 70.0
        ry = 63 + round(4.0 * t * (1.0 - t) * 3.0)
        if kind == "paper":
            # Crisp white folded Korean hanji streamer
            cv.vline(hx, ry + 1, ry + 5, C("white", 6))
            cv.vline(hx + 1, ry + 1, ry + 4, C("coolwhite", 3))
            cv.p(hx, ry + 6, C("white", 5))
        elif kind == "pepper":
            # Bright crimson chili pepper with green calyx stem
            cv.p(hx, ry + 1, C("green", 3))
            cv.p(hx, ry + 2, C("red", 4))
            cv.p(hx, ry + 3, C("red", 3))
            cv.p(hx + 1, ry + 4, C("red", 2))
        else:
            # Pine charcoal ward chunk
            cv.rect(hx, ry + 1, hx + 1, ry + 4, C("kuro", 0))
            cv.p(hx, ry + 2, C("kuro", 2))

    # Yellow cinnabar talismans (`부적`) pasted on inner door pillars & door pane
    draw_talisman(cv, 30, 71, w=4, h=8, tilted=0)
    draw_talisman(cv, 62, 71, w=4, h=8, tilted=0)
    draw_talisman(cv, 39, 69, w=3, h=6, tilted=1)

    # Flanking Red-and-Blue Silk Lanterns (`청사초롱`) on Left (x=23) & Right (x=74)
    _draw_cheongsachorong(cv, 23, 65)
    _draw_cheongsachorong(cv, 74, 65)

    # ------------------------------------------------------------------
    # 5) STONE FOUNDATION (`기단`), CENTERED STEPS (`dx=2..3`), & `장독대` ONGGI JARS
    # ------------------------------------------------------------------
    # Cut granite foundation terrace (x=11..89, y=88..93)
    cv.box(11, 88, 89, 93, C("stone", 0), C("stone", 3))
    cv.hline(12, 88, 89, C("stone", 5))
    for sx in range(20, 86, 11):
        cv.vline(sx, 89, 92, C("stone", 2))

    # Centered 3-Step Granite Entrance Stairs (`섬돌`) at dx=2..3 (x=32..63, y=88..94)
    cv.box(32, 88, 63, 94, C("stone", 0), C("stone", 4))
    for step_y, hi_c, sh_c in ((89, 6, 3), (91, 5, 2), (93, 4, 1)):
        cv.hline(33, 62, step_y, C("stone", hi_c))
        if step_y + 1 <= 93:
            cv.hline(33, 62, step_y + 1, C("stone", sh_c))
    # Brass offering bowl (`정화수 유기그릇`) beside left step post (x=27..30, y=85..87)
    cv.hline(27, 30, 85, C("white", 6))
    cv.hline(26, 31, 86, C("yellow", 4))
    cv.hline(27, 30, 87, C("yellow", 2))

    # Right Forecourt Raised Stone `장독대` Platform + 3 Glazed Onggi Crocks (x=66..92, y=76..93)
    cv.bevel_box(66, 86, 92, 93, C("stone", 0), C("stone", 5), C("stone", 2), C("stone", 4))
    _draw_onggi_jar(cv, 80, 85, r=5, h=11, talisman_band=True)
    _draw_onggi_jar(cv, 71, 85, r=4, h=9, talisman_band=False)
    _draw_onggi_jar(cv, 88, 85, r=3, h=8, talisman_band=False)

    # FOREGROUND SHAMAN FIVE-ELEMENT BAMBOO FLAGPOLE (`오방기 신장대`, x=2..15, y=1..93)
    cv.vline(4, 1, 5, C("yellow", 5))
    cv.p(2, 2, C("yellow", 4))
    cv.p(6, 2, C("yellow", 4))
    cv.hline(2, 6, 3, C("yellow", 4))
    cv.p(4, 4, C("red", 3))
    for y in range(5, 94):
        if y % 9 == 0:
            cv.hline(3, 5, y, C("moss", 1))
        else:
            cv.p(4, y, C("straw", 5 if y % 3 == 0 else 4))
            cv.p(5, y, C("straw", 2))
    flag_specs = [
        (6, "white", 6, 3, "red"),
        (15, "blue", 4, 2, "white"),
        (24, "yellow", 5, 3, "red"),
        (33, "red", 4, 2, "yellow"),
        (42, "green", 4, 2, "white"),
    ]
    for fy, ramp, hi_i, sh_i, ink_r in flag_specs:
        for dy in range(7):
            wave = 1 if dy in (2, 3, 4) else 0
            fx_end = 15 - (1 if dy in (1, 5) else 0)
            wy = fy + dy + wave
            cv.p(fx_end + 1, wy + 1, C("kawara", 0))  # foreground flag cast shadow
            for fx in range(6, fx_end + 1):
                py = fy + dy + (wave if fx > 10 else 0)
                if dy == 0 or dy == 6:
                    c = C(ramp, max(0, sh_i - 1))
                elif fx < 11:
                    c = C(ramp, hi_i)
                else:
                    c = C(ramp, sh_i)
                cv.p(fx, py, c)
        for py in range(fy + 1, fy + 6, 2):
            cv.p(8, py, C(ink_r, 3 if ink_r != "white" else 6))
            cv.p(11, py, C(ink_r, 3 if ink_r != "white" else 6))

    return cv


# ==============================================================================
# 3. oz-bld-looted-mart.png (7x6 = 112x96px)
#    Ransacked Korean Neighborhood Supermarket (`우리마트`)
# ==============================================================================
def _draw_produce_crate(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    ramp: str,
    fruit_ramp: str | None = None,
) -> None:
    """Draw a slotted Korean plastic produce crate (`농산물 플라스틱 상자`)."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    cv.box(x0, y0, x1, y1, C(ramp, 0), C(ramp, 3))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(ramp, 5))
    # Slotted ventilation holes on front face
    for vx in range(x0 + 2, x1 - 1, 2):
        for vy in range(y0 + 3, y1, 2):
            cv.p(vx, vy, C(ramp, 1))
    if fruit_ramp is not None:
        # Heaped produce peeking over top rim
        for fx in range(x0 + 1, x1):
            cv.p(fx, y0, C(fruit_ramp, 4 if fx % 2 == 0 else 3))
            if fx % 3 == 1:
                cv.p(fx, y0 - 1, C(fruit_ramp, 5))


def _draw_toppled_shopping_cart(cv: Canvas, x0: int, y0: int) -> None:
    """Draw an overturned wire-mesh supermarket shopping cart on the sidewalk."""
    # Ground shadow
    cv.rect(x0 + 1, y0 + 9, x0 + 19, y0 + 10, C("pavement", 0))
    # Wire basket lying on its side (x0+3 .. x0+17, y0 .. y0+8)
    cv.box(x0 + 3, y0 + 1, x0 + 17, y0 + 8, C("steel", 1), C("kuro", 0))
    cv.hline(x0 + 3, x0 + 17, y0 + 1, C("steel", 5))
    cv.vline(x0 + 3, y0 + 1, y0 + 8, C("steel", 5))
    # Crisscross steel wire lattice
    for wx in range(x0 + 5, x0 + 17, 3):
        cv.vline(wx, y0 + 2, y0 + 7, C("steel", 4))
    for wy in (y0 + 3, y0 + 5, y0 + 7):
        cv.hline(x0 + 4, x0 + 16, wy, C("steel", 3))
    # Red plastic push-handle bar on left (`x0..x0+2`)
    cv.vline(x0, y0 + 2, y0 + 7, C("red", 4))
    cv.vline(x0 + 1, y0 + 2, y0 + 7, C("red", 2))
    cv.hline(x0 + 1, x0 + 3, y0 + 2, C("steel", 4))
    cv.hline(x0 + 1, x0 + 3, y0 + 7, C("steel", 3))
    # Sideways caster wheels on right (`x0+18..x0+19`)
    for wy in (y0 + 2, y0 + 7):
        cv.rect(x0 + 18, wy, x0 + 19, wy + 1, C("kuro", 1))
        cv.p(x0 + 18, wy, C("steel", 4))


def build_looted_mart() -> Canvas:
    cv = Canvas(112, 96)

    # Soft right & bottom ground contact shadows
    cv.rect(108, 9, 109, 93, C("pavement", 0))
    cv.rect(4, 93, 109, 94, C("pavement", 0))
    cv.hline(6, 108, 95, C("asphalt", 0))

    # ------------------------------------------------------------------
    # 1) 3/4 RECESSED ROOFTOP WITH COMMERCIAL CHILLER BANK (y=2..27, 27%)
    # ------------------------------------------------------------------
    cv.box(3, 5, 107, 25, C("concrete", 0), C("pavement", 2))
    cv.bevel_box(3, 4, 8, 9, C("concrete", 0), C("concrete", 6), C("concrete", 2), C("concrete", 4))
    cv.bevel_box(102, 4, 107, 9, C("concrete", 0), C("concrete", 6), C("concrete", 2), C("concrete", 4))

    # North parapet coping & inner shadow
    cv.hline(8, 102, 5, C("concrete", 0))
    cv.hline(8, 102, 6, C("concrete", 6))
    cv.hline(6, 104, 7, C("concrete", 3))
    cv.hline(6, 104, 8, C("concrete", 1))
    cv.hline(6, 104, 9, C("concrete", 0))

    # Side parapets
    for y in range(9, 25):
        cv.p(3, y, C("concrete", 0))
        cv.p(4, y, C("concrete", 5))
        cv.p(5, y, C("concrete", 2))
        cv.p(105, y, C("concrete", 2))
        cv.p(106, y, C("concrete", 4))
        cv.p(107, y, C("concrete", 0))

    # Roof membrane texture + expansion joints + moss
    for y in range(10, 25):
        for x in range(6, 105):
            n = _hnoise(x, y, 43)
            if (x - 6) % 20 == 0 or (y - 10) % 7 == 0:
                c = C("asphalt", 1)
            else:
                c = C("pavement", 2 if n > 60 else 1)
            cv.p(x, y, c)
    cv.hline(6, 104, 10, C("asphalt", 0))
    cv.p(41, 21, C("moss", 3))
    cv.p(42, 22, C("moss", 2))
    cv.p(50, 14, C("moss", 3))

    # Left Sheet-Metal Stairwell Bulkhead (x=9..29, y=2..20)
    cv.rect(11, 19, 32, 21, C("kuro", 0))
    cv.rect(30, 5, 31, 20, C("kuro", 0))
    cv.bevel_box(8, 2, 30, 5, C("steel", 0), C("steel", 6), C("steel", 2), C("steel", 4))
    cv.bevel_box(9, 5, 29, 19, C("steel", 0), C("steel", 4), C("steel", 1), C("steel", 3))
    # Ribbed sheet-metal seams & access door
    for sx in range(12, 19, 3):
        cv.vline(sx, 6, 18, C("steel", 2))
    cv.box(20, 8, 26, 18, C("steel", 0), C("steel", 2))
    cv.p(25, 13, C("yellow", 4))

    # Commercial Walk-In Cooler Outdoor AC Condenser Bank (x=54..101, y=7..21)
    draw_rooftop_ac_unit(cv, 55, 8, w=15, h=12, weathered=True)
    draw_rooftop_ac_unit(cv, 73, 8, w=15, h=12, weathered=True)
    # Smaller auxiliary compressor + copper refrigerant pipe bundle
    cv.box(91, 11, 101, 20, C("steel", 0), C("steel", 3))
    cv.hline(92, 100, 12, C("steel", 5))
    cv.rect(93, 14, 96, 18, C("kuro", 1))
    # Copper & black insulated refrigerant lines along roof tray (x=44..91, y=21..22)
    cv.hline(44, 91, 21, C("orange", 3))
    cv.hline(44, 91, 22, C("kuro", 1))
    cv.vline(44, 21, 24, C("orange", 3))

    # South Roof Cornice Overhang (y=25..28)
    cv.hline(2, 108, 25, C("concrete", 0))
    cv.hline(3, 107, 26, C("concrete", 6))
    cv.hline(2, 108, 27, C("concrete", 3))
    cv.hline(3, 107, 28, C("pavement", 0))

    # ------------------------------------------------------------------
    # 2) 2F STORAGE / OFFICE CLERESTORY BAND (y=29..47)
    # ------------------------------------------------------------------
    for y in range(29, 48):
        for x in range(3, 108):
            if x in (3, 107):
                cv.p(x, y, C("stone", 0))
            else:
                rib = (x % 4) == 0
                cv.p(x, y, C("cream", 3 if rib else 4))

    # 3 Wide 2F Storage Windows showing stacked cardboard boxes & sale posters (zero text!)
    for wx0, wx1, w_idx in ((8, 35, 0), (42, 69, 1), (76, 103, 2)):
        cv.box(wx0, 32, wx1, 44, C("steel", 0), C("navy", 0))
        cv.box(wx0 + 1, 33, wx1 - 1, 43, C("steel", 3))
        wmid = (wx0 + wx1) // 2
        # Stacked cardboard ramyeon/beverage boxes inside 2F storage
        cv.rect(wx0 + 3, 38, wmid - 2, 42, C("cha", 4))
        cv.hline(wx0 + 3, wmid - 2, 39, C("orange", 4))
        cv.rect(wx0 + 5, 35, wmid - 4, 37, C("cha", 5))
        if w_idx != 1:
            # Pictorial fruit/star promo poster (zero text!)
            cv.rect(wmid + 3, 35, wmid + 9, 41, C("yellow", 4))
            cv.rect(wmid + 5, 37, wmid + 7, 39, C("red", 3))
            cv.p(wmid + 6, 36, C("green", 4))
        else:
            # Middle window: crooked half-peeled poster + glass crack
            cv.rect(wmid + 3, 36, wmid + 8, 41, C("orange", 4))
            cv.p(wmid + 8, 36, C("navy", 0))
            cv.line(wx0 + 3, 34, wx0 + 8, 40, C("glass", 4))
        cv.vline(wmid, 33, 43, C("steel", 3))

    # ------------------------------------------------------------------
    # 3) MAIN SUPERMARKET FASCIA SIGNBOARD (Pictograms, y=48..62, signSlot dx=1,dy=3,5x1 -> x=16..95, y=48..63)
    # ------------------------------------------------------------------
    cv.box(2, 48, 109, 62, C("green", 0), C("green", 1))
    # Bright yellow neighborhood mart top & bottom trim bars
    cv.hline(3, 108, 49, C("yellow", 5))
    cv.hline(3, 108, 50, C("green", 3))
    cv.hline(3, 108, 61, C("yellow", 4))

    # Subtle modular signSlot seams at x=16 & x=95 + green[2] accent flanks (x=4..14 and x=97..107)
    cv.rect(5, 52, 13, 59, C("green", 2))
    cv.hline(6, 12, 53, C("yellow", 4))
    cv.hline(6, 12, 57, C("green", 4))
    cv.vline(16, 49, 61, C("green", 0))
    cv.vline(95, 49, 61, C("green", 0))

    # Inside `signSlot` (`x=16..95, y=48..62`): 100% Universal Mart Pictograms!
    # (A) Left Yellow Wire Shopping-Cart Emblem Badge (`x=20..37, y=51..60`)
    cv.bevel_box(20, 51, 37, 60, C("yellow", 1), C("yellow", 5), C("yellow", 3), C("yellow", 4))
    cv.hline(23, 25, 53, C("red", 3))           # red push handle
    cv.vline(25, 53, 57, C("steel", 1))         # cart spine
    cv.box(25, 54, 34, 57, C("steel", 1), C("white", 6))  # wire basket
    for wx_c in (27, 30, 32):
        cv.vline(wx_c, 55, 56, C("steel", 4))
    cv.p(27, 58, C("kuro", 0))                  # left wheel
    cv.p(33, 58, C("kuro", 0))                  # right wheel

    # (B) Center Fresh Produce & Beverage Basket Emblem Cartouche (`x=41..70, y=51..60`)
    cv.bevel_box(41, 51, 70, 60, C("green", 0), C("white", 6), C("cream", 3), C("cream", 5))
    # Crisp Red Apple w/ Green Leaf (`x=44..50, y=52..58`)
    cv.rect(45, 54, 49, 58, C("red", 3))
    cv.hline(46, 48, 53, C("red", 4))
    cv.p(46, 54, C("red", 5))
    cv.p(47, 52, C("green", 3))
    cv.p(48, 52, C("green", 4))
    # Crisp Blue Milk/Water Bottle (`x=53..57, y=52..58`)
    cv.hline(54, 56, 52, C("blue", 4))          # bottle cap
    cv.rect(54, 53, 56, 54, C("glass", 5))      # bottle neck
    cv.rect(53, 55, 57, 58, C("blue", 3))       # bottle body + label
    cv.hline(54, 56, 56, C("white", 6))
    # Woven Golden Bread/Grocery Basket (`x=60..67, y=53..58`)
    cv.hline(61, 66, 53, C("orange", 5))        # baguette/fruit peeking out
    cv.p(62, 52, C("yellow", 5))
    cv.p(65, 52, C("foliage", 4))
    cv.rect(60, 54, 67, 58, C("orange", 3))     # basket body
    cv.hline(60, 67, 54, C("yellow", 4))
    for bkx in (61, 63, 65):
        cv.p(bkx, 56, C("orange", 1))           # woven lattice texture

    # (C) Right Fresh-Fruit / Citrus Sunburst Badge (`x=74..91, y=51..60`)
    cv.bevel_box(74, 51, 91, 60, C("orange", 1), C("yellow", 5), C("orange", 3), C("orange", 4))
    # Golden citrus/sunburst + green leaf pair (zero text!)
    cv.rect(79, 53, 84, 58, C("yellow", 5))
    cv.rect(80, 54, 83, 57, C("orange", 5))
    cv.hline(85, 87, 53, C("green", 4))
    cv.hline(86, 88, 54, C("green", 3))

    # Right Flank (`x=96..108, y=50..61`): Diagonal fracture crack splitting right corner of fascia
    cv.line(97, 50, 106, 60, C("kuro", 0))
    cv.line(98, 50, 107, 59, C("green", 0))
    cv.p(102, 55, C("steel", 5))

    # ------------------------------------------------------------------
    # 4) TORN GREEN-AND-CREAM STRIPED AWNING (`차양막`, y=63..68)
    # ------------------------------------------------------------------
    cv.hline(2, 109, 63, C("green", 0))
    for x in range(2, 110):
        # Torn ragged gaps exposing dark steel awning frame at x=51..56 and x=90..94
        if 51 <= x <= 56 or 90 <= x <= 94:
            cv.p(x, 64, C("steel", 2))
            cv.p(x, 65, C("kuro", 0))
            if x in (51, 56, 90, 94):
                cv.vline(x, 64, 67, C("green", 2))  # tattered cloth edge
            continue
        is_green = ((x - 2) // 5) % 2 == 0
        ramp = "green" if is_green else "white"
        cv.p(x, 64, C(ramp, 4 if is_green else 6))
        cv.p(x, 65, C(ramp, 3 if is_green else 5))
        cv.p(x, 66, C(ramp, 2 if is_green else 4))
        # Scalloped valance bottom edge
        if (x % 5) != 0:
            cv.p(x, 67, C(ramp, 1 if is_green else 3))
            cv.p(x, 68, C("green", 0))

    # ------------------------------------------------------------------
    # 5) 1F STOREFRONT: CENTERED SHUTTERED ENTRANCE (dx=2..3 -> x=32..63),
    #    SPILLED PRODUCE CRATES (LEFT), CRACKED SHOWCASE & CART (RIGHT)
    # ------------------------------------------------------------------
    # Structural piers & base plinth (y=69..92)
    cv.rect(3, 69, 107, 92, C("concrete", 3))
    for px0, px1 in ((3, 5), (30, 32), (63, 65), (105, 107)):
        cv.rect(px0, 69, px1, 90, C("cream", 3))
        cv.vline(px0, 69, 92, C("stone", 0))
    cv.rect(3, 89, 107, 92, C("pavement", 2))
    cv.hline(3, 107, 89, C("pavement", 4))

    # A) CENTERED BREACHED ENTRANCE WITH HALF-LOWERED DENTED STEEL SHUTTER (dx=2..3 -> x=32..63)
    # Dark breached mart interior behind shutter (x=33..62, y=69..90)
    cv.rect(33, 69, 62, 90, C("kuro", 0))
    # Interior details glimpsed under jammed shutter: toppled checkout counter & spilled boxes
    cv.rect(36, 83, 47, 89, C("steel", 2))
    cv.hline(36, 47, 83, C("teal", 3))  # checkout belt counter
    cv.rect(51, 85, 57, 89, C("cha", 4))
    cv.hline(51, 57, 86, C("orange", 4))
    cv.hline(43, 53, 80, C("teal", 2))  # dim interior emergency light reflection

    # Half-lowered dented corrugated steel roller shutter (`뒤틀린 셔터`, x=33..62, y=69..82)
    for x in range(33, 63):
        rel = (x - 33) / 29.0
        dent = -2 if 44 <= x <= 50 else 0
        bot_y = 77 + round(rel * 5) + dent
        for y in range(69, bot_y + 1):
            if y >= bot_y - 1:
                c = C("steel", 4 if y == bot_y - 1 else 0)
            elif (y - 69) % 3 == 0:
                c = C("steel", 5 if x < 52 else 4)
            elif (y - 69) % 3 == 1:
                c = C("steel", 3)
            else:
                c = C("steel", 1)
            cv.p(x, y, c)
    # Dented crease lines + talisman on shutter
    cv.line(43, 72, 48, 76, C("steel", 1))
    cv.line(48, 76, 52, 73, C("steel", 5))
    draw_talisman(cv, 38, 70, w=4, h=7, tilted=0)
    # Yellow hazard triangle placard taped to shutter (zero text!)
    cv.rect(53, 71, 58, 76, C("yellow", 4))
    cv.p(55, 72, C("kuro", 0))
    cv.vline(55, 73, 74, C("kuro", 0))
    cv.p(55, 75, C("red", 3))

    # Centered Entrance Threshold Step flush to dx=2..3 (x=32..63, y=90..93)
    cv.box(32, 90, 63, 93, C("pavement", 0), C("pavement", 3))
    cv.hline(33, 62, 91, C("pavement", 5))
    draw_quarantine_tape(cv, 33, 83, 62, 85, sag=1)

    # B) LEFT BAY (x=6..29, y=69..92): Shutter/Window + Spilled Produce Crates Outside!
    cv.box(6, 69, 29, 88, C("steel", 0), C("steel", 2))
    for sy in range(70, 80, 2):
        cv.hline(7, 28, sy, C("steel", 4))
        cv.hline(7, 28, sy + 1, C("steel", 1))

    # Slanted outdoor metal produce display rack + stacked/overturned crates (x=4..30, y=78..93)
    cv.rect(5, 79, 29, 89, C("green", 1))
    cv.hline(5, 29, 79, C("green", 3))
    _draw_produce_crate(cv, 5, 84, 10, 8, "green", fruit_ramp="foliage")  # cabbages
    _draw_produce_crate(cv, 15, 85, 10, 8, "orange", fruit_ramp="orange")  # tangerines
    _draw_produce_crate(cv, 8, 78, 10, 6, "yellow", fruit_ramp="red")  # apples
    cv.box(21, 80, 29, 86, C("cha", 1), C("cha", 4))  # cardboard box
    for fx, fy, fr in ((14, 93, "orange"), (17, 93, "red"), (25, 92, "orange"), (27, 93, "red"), (29, 93, "foliage")):
        cv.p(fx, fy, C(fr, 4))
        cv.p(fx + 1, fy, C(fr, 2))

    # C) RIGHT BAY (x=66..104, y=69..90): Cracked 1F Glass + Toppled Snack Shelves + Cart!
    cv.box(66, 69, 104, 88, C("steel", 0), C("navy", 0))
    cv.box(67, 70, 103, 87, C("steel", 3))

    # Upright flickering beverage cooler on far right inside store (x=94..102, y=71..86)
    cv.box(94, 71, 102, 86, C("steel", 2), C("teal", 2))
    cv.rect(95, 72, 101, 74, C("teal", 4))
    cv.hline(95, 101, 75, C("steel", 4))
    for cy in (78, 81, 84):
        cv.hline(95, 101, cy, C("coolwhite", 4))
        cv.p(96, cy - 1, C("blue", 4))
        cv.p(98, cy - 1, C("red", 3))
        cv.p(100, cy - 1, C("green", 4))

    # Toppled & tilted snack gondola shelves inside dark mart (x=69..92, y=72..86)
    cv.line(70, 72, 73, 86, C("steel", 3))
    cv.line(90, 73, 92, 86, C("steel", 3))
    for sy0, sy1 in ((74, 76), (78, 80), (82, 84)):
        cv.line(71, sy0, 91, sy1, C("steel", 4))
    for sx, sy, sr in (
        (73, 73, "yellow"),
        (76, 73, "red"),
        (83, 74, "green"),
        (74, 77, "orange"),
        (79, 78, "blue"),
        (85, 78, "yellow"),
        (76, 81, "red"),
        (82, 82, "pink"),
    ):
        cv.rect(sx, sy, sx + 2, sy + 1, C(sr, 4))

    # Jagged shattered plate-glass teeth around window perimeter & sill (NO X-lines!)
    for gx, gy0, gy1 in ((68, 71, 74), (70, 71, 73), (73, 71, 72), (85, 71, 74), (88, 71, 73), (101, 71, 75)):
        cv.vline(gx, gy0, gy1, C("glass", 5 if gx % 2 == 0 else 4))
    for gx in range(69, 102, 3):
        shard_h = 1 + (_hnoise(gx, 86, 13) % 3)
        cv.vline(gx, 87 - shard_h, 86, C("glass", 5 if shard_h > 2 else 4))
    cv.vline(85, 70, 87, C("steel", 2))

    # Overturned Supermarket Wire Shopping Cart in front of right window (x=74..94, y=83..93)
    _draw_toppled_shopping_cart(cv, 74, 83)

    return cv


# ==============================================================================
# 4. oz-bld-old-redbrick-villa.png (6x7 = 96x112px)
#    Haunted 1990s Korean Red-Brick Multi-Family Villa (`적벽돌 다세대 빌라`)
# ==============================================================================
def _fill_weathered_redbrick(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Render authentic 1990s Korean running-bond red-brick courses with _hnoise variation."""
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        is_mortar_h = ((y - y0) % 3) == 2
        offset = 3 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.p(x, y, C("brick", 0))
                continue
            is_mortar_v = ((x - x0 + offset) % 6) == 0
            if is_mortar_h or is_mortar_v:
                # Weathered dark mortar with occasional pale efflorescence
                m_n = _hnoise(x, y, 203)
                cv.p(x, y, C("stone", 2) if m_n > 220 else C("brick", 1 if m_n > 65 else 0))
            else:
                brick_id = _hnoise((x - x0 + offset) // 6, course, 151)
                if brick_id < 35:
                    c = C("brick", 2)
                elif brick_id < 115:
                    c = C("brick", 3)
                elif brick_id < 185:
                    c = C("brick", 4)
                elif brick_id < 225:
                    c = C("aka", 3)
                else:
                    c = C("brick", 5)
                # Top-edge brick catchlight on upper pixel of each brick
                if ((y - y0) % 3) == 0 and brick_id > 195:
                    c = C("brick", 5)
                # Damp soot darkening near right edge & lower courses
                if x > x1 - 4 and c in (C("brick", 4), C("brick", 5)):
                    c = C("brick", 3)
                cv.p(x, y, c)


def _draw_villa_security_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    mode: str,
) -> None:
    """Draw 1990s Korean villa window + protruding silver/rusted 방범창 security bars."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    mid_x = x0 + w // 2

    # Precast concrete window lintel & projecting sill
    cv.hline(x0 - 1, x1 + 1, y0 - 1, C("stone", 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, C("stone", 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 2, C("brick", 0))

    # Recessed dark window frame & white/grey PVC inner sash
    cv.box(x0, y0, x1, y1, C("brick", 0), C("navy", 0))
    cv.box(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C("coolwhite", 3 if mode != "sealed" else 1))

    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2

    if mode == "curtain_3f":
        # Dark room + pale floral/cream curtain on left + dim glass reflection on right
        cv.rect(ix0, iy0, ix1, iy1, C("glass", 0))
        for y in range(iy0, iy1 + 1):
            cw = 7 if y < iy0 + 7 else 5
            for dx in range(cw):
                cv.p(ix0 + dx, y, C("kinari", 4 if (dx + y) % 2 == 0 else 2))
        cv.line(mid_x + 3, iy0 + 2, mid_x + 8, iy0 + 7, C("glass", 3))
    elif mode == "ajar_3f":
        # Ajar sliding sash exposing pitch-black interior & hanging bulb cord
        cv.rect(ix0, iy0, mid_x, iy1, C("glass", 1))
        cv.rect(mid_x + 1, iy0, ix1, iy1, C("kuro", 0))
        cv.vline(mid_x + 6, iy0, iy0 + 5, C("steel", 3))
        cv.p(mid_x + 6, iy0 + 6, C("coolwhite", 4))
        cv.line(ix0 + 2, iy0 + 2, ix0 + 6, iy0 + 6, C("glass", 4))
    elif mode == "candle_2f":
        # Frosted lower glass + warm eerie amber lamp glow inside!
        for y in range(iy0, iy1 + 1):
            is_lower = y >= iy0 + 7
            for x in range(ix0, ix1 + 1):
                dist = abs(x - (ix0 + 7)) + abs(y - (iy0 + 8))
                if dist <= 4:
                    c = C("yellow", 4 if is_lower else 3)
                elif dist <= 8:
                    c = C("orange", 3 if is_lower else 2)
                else:
                    c = C("glass", 2 if is_lower else 1)
                cv.p(x, y, c)
        cv.p(ix0 + 7, iy0 + 8, C("yellow", 5))
    elif mode == "sealed":
        # HAUNTED UNIT: Boarded from inside with dark stained plywood + eerie red candle crack!
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                c = C("darkwood", 2 if (y % 4 != 0) else 1)
                cv.p(x, y, c)
        # Narrow sinister crimson glow leaking between boards
        cv.hline(ix0 + 5, ix1 - 5, iy0 + 6, C("red", 3))
        cv.p(mid_x, iy0 + 6, C("orange", 5))

    # Center PVC sliding sash divider
    cv.vline(mid_x, y0 + 1, y1 - 1, C("coolwhite", 3 if mode != "sealed" else 0))

    # Protruding 3D Korean Aluminum/Iron Security Grille (`방범창`)
    rusted = mode in ("ajar_3f", "sealed")
    cage_hi = C("steel", 4 if rusted else 6)
    cage_mid = C("steel", 3 if rusted else 4)
    # Outer security cage frame protruding 1px outside sash
    cv.hline(x0, x1, y0, cage_hi)
    cv.hline(x0, x1, y1, cage_mid)
    cv.vline(x0, y0, y1, cage_hi)
    cv.vline(x1, y0, y1, C("steel", 2))
    # Horizontal cross-rails of 방범창
    for ry in (y0 + 5, y1 - 4):
        cv.hline(x0 + 1, x1 - 1, ry, cage_mid)
    # Vertical security bars every 4px + subtle rust spots
    for bx in range(x0 + 4, x1, 4):
        for by in range(y0 + 1, y1):
            if rusted and _hnoise(bx, by, 71) < 48:
                cv.p(bx, by, C("brick", 3))
            else:
                cv.p(bx, by, cage_hi if by < y0 + 6 else cage_mid)

    # Heavy Occult Seal on 2F Right Haunted Unit (`부적 봉인`)!
    if mode == "sealed":
        # Crossed crimson sealing cord (`홍사`) across the security bars
        cv.line(x0 + 1, y0 + 2, x1 - 1, y1 - 2, C("red", 3))
        cv.line(x0 + 1, y1 - 2, x1 - 1, y0 + 2, C("red", 3))
        # Dense cluster of 8 yellow cinnabar talismans sealing the entire window!
        talisman_coords = [
            (x0 + 1, y0 + 1, 4, 7, 0, False),
            (x0 + 7, y0 + 2, 4, 7, 1, True),
            (mid_x - 1, y0 + 1, 4, 7, 0, False),
            (x1 - 10, y0 + 2, 4, 7, -1, False),
            (x1 - 5, y0 + 1, 4, 7, 0, True),
            (x0 + 3, y0 + 9, 4, 7, 0, True),
            (mid_x - 2, y0 + 8, 4, 8, 0, False),
            (x1 - 8, y0 + 9, 4, 7, 1, False),
        ]
        for tx, ty, tw, th, tilt, aged in talisman_coords:
            draw_talisman(cv, tx, ty, w=tw, h=th, tilted=tilt, aged=aged)


def build_old_redbrick_villa() -> Canvas:
    cv = Canvas(96, 112)

    # Soft right & bottom ground contact shadows
    cv.rect(91, 11, 92, 109, C("pavement", 0))
    cv.rect(5, 109, 92, 110, C("pavement", 0))
    cv.hline(7, 91, 111, C("asphalt", 0))

    # ------------------------------------------------------------------
    # 1) 3/4 FLAT ROOFTOP WITH GREEN URETHANE FLOOR & BLUE WATER TANK (y=2..33, 29%)
    # ------------------------------------------------------------------
    # Red-brick parapet walls with pale concrete coping (x=4..90, y=6..31)
    cv.box(4, 6, 90, 31, C("brick", 0), C("brick", 3))
    cv.hline(4, 90, 6, C("stone", 0))
    cv.hline(5, 89, 7, C("stone", 6))
    # Inner north brick parapet wall (y=8..10)
    cv.hline(6, 88, 8, C("brick", 3))
    cv.hline(6, 88, 9, C("brick", 1))
    cv.hline(6, 88, 10, C("brick", 0))

    # Side brick parapets (x=4..6 and x=88..90)
    for y in range(8, 31):
        cv.p(4, y, C("brick", 0))
        cv.p(5, y, C("stone", 5 if y % 6 == 0 else 4) if y < 8 else C("brick", 4))
        cv.p(6, y, C("brick", 1))
        cv.p(88, y, C("brick", 2))
        cv.p(89, y, C("brick", 3))
        cv.p(90, y, C("brick", 0))

    # Classic Korean Green Waterproof Urethane Roof Deck (`녹색 우레탄 방수층`, x=7..87, y=11..30)
    for y in range(11, 31):
        for x in range(7, 88):
            n = _hnoise(x, y, 173)
            if (x - 7) % 18 == 0 or (y - 11) % 8 == 0:
                c = C("midori", 2)  # urethane expansion seam
            elif n < 45:
                c = C("midori", 3)
            elif n < 195:
                c = C("midori", 4)
            else:
                c = C("foliage", 3)  # slightly brighter scuffed patch
            cv.p(x, y, c)
    # North & west parapet shadow on green urethane deck + corner drain grate
    cv.hline(7, 87, 11, C("midori", 1))
    cv.vline(7, 11, 30, C("midori", 1))
    cv.rect(83, 28, 86, 29, C("steel", 1))

    # Left Red-Brick Stairwell Penthouse (`옥탑 계단실`, x=9..33, y=2..23)
    cv.rect(11, 22, 36, 24, C("midori", 1))
    cv.rect(34, 6, 35, 23, C("midori", 1))
    cv.bevel_box(8, 2, 34, 5, C("stone", 0), C("stone", 6), C("stone", 3), C("stone", 5))
    _fill_weathered_redbrick(cv, 9, 5, 33, 22)
    # Steel rooftop door + yellow talisman
    cv.box(21, 9, 29, 22, C("steel", 0), C("steel", 2))
    cv.vline(22, 10, 21, C("steel", 4))
    cv.p(27, 16, C("yellow", 4))
    draw_talisman(cv, 24, 11, w=3, h=6, tilted=0)

    # Center Rooftop Steel Clothesline Rack & Earthenware Onggi Jars (x=37..61, y=9..27)
    cv.vline(39, 9, 25, C("steel", 4))
    cv.vline(59, 9, 25, C("steel", 4))
    cv.hline(38, 60, 11, C("steel", 5))
    # Wind-blown tattered pale laundry cloth hanging on line
    for lx in range(42, 49):
        length = 7 if lx < 47 else 5
        for dy in range(length):
            cv.p(lx, 12 + dy, C("coolwhite", 5 if lx < 46 else 3))
    cv.rect(51, 12, 55, 17, C("pink", 2))  # faded dark towel
    # Two small kimchi Onggi jars by front parapet
    _draw_onggi_jar(cv, 44, 29, r=3, h=7, talisman_band=False)
    _draw_onggi_jar(cv, 52, 29, r=3, h=6, talisman_band=False)

    # Right Iconic Korean Cylindrical Blue Water Tank (`옥상 파란 물탱크`, x=64..86, y=4..28)
    draw_blue_water_tank(cv, 64, 4, w=22, h=24)

    # Precast Concrete Roof Cornice & Brick Dentil Frieze (y=31..38)
    cv.hline(3, 91, 31, C("stone", 0))
    cv.hline(4, 90, 32, C("stone", 6))
    cv.hline(3, 91, 33, C("stone", 3))
    cv.hline(4, 90, 34, C("brick", 0))

    # ------------------------------------------------------------------
    # 2) STAGGERED WEATHERED RED-BRICK FACADE (y=35..108)
    # ------------------------------------------------------------------
    _fill_weathered_redbrick(cv, 4, 35, 90, 96)

    # Classic 1990s Korean villa corbeled brick dentil band under cornice (y=35..37)
    for dx in range(6, 89, 4):
        cv.rect(dx, 35, dx + 1, 36, C("brick", 5))
        cv.hline(dx, dx + 1, 37, C("brick", 0))

    # Precast Concrete Floor-Slab Belt Courses (`층간 콘크리트 띠`, y=59..61 and y=84..86)
    for by in (59, 84):
        cv.hline(4, 90, by, C("stone", 5))
        cv.hline(4, 90, by + 1, C("stone", 3))
        cv.hline(4, 90, by + 2, C("brick", 0))

    # 3F & 2F Villa Windows with Protruding `방범창` Security Bars + Sealed 2F Unit!
    _draw_villa_security_window(cv, 9, 41, 27, 16, mode="curtain_3f")
    _draw_villa_security_window(cv, 57, 41, 28, 16, mode="ajar_3f")
    _draw_villa_security_window(cv, 9, 65, 27, 16, mode="candle_2f")
    _draw_villa_security_window(cv, 57, 65, 28, 16, mode="sealed")

    # Small white PVC AC drain hose dangling from 2F left window (x=35..36, y=79..84)
    cv.vline(35, 79, 83, C("coolwhite", 4))
    cv.p(36, 84, C("coolwhite", 3))

    # ------------------------------------------------------------------
    # 3) EXTERNAL CITY-GAS PIPES & METERS (`도시가스 배관·계량기`)
    # ------------------------------------------------------------------
    # Main vertical galvanized city-gas riser pipe up center-left brick pier (x=40..42, y=36..96)
    for y in range(36, 97):
        cv.p(40, y, C("steel", 5))
        cv.p(41, y, C("steel", 3))
        cv.p(42, y, C("brick", 0))
        if y in (47, 71, 91):
            # Yellow Korean city-gas safety valve band (`가스 밸브`)
            cv.hline(39, 42, y, C("yellow", 4))
            cv.hline(39, 42, y + 1, C("yellow", 2))
        elif y % 12 == 0:
            cv.hline(39, 42, y, C("steel", 2))  # pipe wall clamp

    # Horizontal branch gas pipe feeding 3 wall-mounted gas meters on 1F left (x=8..40, y=88..95)
    cv.hline(10, 40, 88, C("steel", 4))
    cv.hline(10, 40, 89, C("brick", 0))
    for mx in (9, 17, 25):
        cv.vline(mx + 2, 89, 90, C("steel", 3))
        cv.box(mx, 90, mx + 5, 95, C("steel", 0), C("steel", 3))
        cv.hline(mx + 1, mx + 4, 91, C("blue", 4))  # meter dial window
        cv.p(mx + 2, 93, C("red", 3))  # meter indicator

    # ------------------------------------------------------------------
    # 4) 1F CENTERED ENTRANCE (`dx=2..3` -> x=32..63) & SEMI-BASEMENT (`반지하`)
    # ------------------------------------------------------------------
    # Damp mossy concrete semi-basement plinth (x=4..90, y=97..108)
    for y in range(97, 109):
        for x in range(4, 91):
            if x in (4, 90):
                cv.p(x, y, C("concrete", 0))
                continue
            n = _hnoise(x, y, 241)
            if y >= 106 and n < 70:
                c = C("moss", 2)
            elif n < 60:
                c = C("pavement", 1)
            else:
                c = C("concrete", 2 if n < 175 else 3)
            cv.p(x, y, c)
    cv.hline(4, 90, 97, C("concrete", 4))

    # Left & Right Semi-Basement (`반지하`) Low Barred Windows (y=99..106)
    # Left 반지하 window (x=8..28): eerie cold cyan TV static flickering inside
    cv.box(8, 99, 28, 106, C("concrete", 0), C("navy", 0))
    for x in range(10, 21):
        for y in range(100, 106):
            cv.p(x, y, C("teal", 3 if (x + y) % 2 == 0 else 2))
    cv.p(14, 102, C("coolwhite", 5))
    for bx in range(11, 28, 3):
        cv.vline(bx, 99, 106, C("steel", 3))

    # Right 반지하 window (x=66..86): dark void half-blocked by cardboard + talisman
    cv.box(66, 99, 86, 106, C("concrete", 0), C("kuro", 0))
    cv.rect(68, 101, 76, 105, C("cha", 3))  # cardboard taped inside
    for bx in range(69, 86, 3):
        cv.vline(bx, 99, 106, C("steel", 2))
    draw_talisman(cv, 78, 99, w=3, h=6, tilted=0, aged=True)

    # CENTERED 1F VILLA ENTRANCE PORCH (`빌라 현관`, dx=2..3 -> x=32..63, y=85..109)
    cv.bevel_box(32, 85, 63, 107, C("stone", 0), C("stone", 5), C("stone", 2), C("stone", 3))
    # Recessed porch ceiling & warm flickering porch light
    cv.rect(35, 87, 60, 90, C("stone", 1))
    cv.rect(46, 87, 49, 88, C("yellow", 5))
    cv.hline(44, 51, 89, C("yellow", 3))

    # Tarnished brass villa nameplate on upper-left pier + Korean blue street-address sign (`도로명주소`) on right pier!
    cv.rect(33, 88, 38, 90, C("yellow", 3))
    cv.hline(34, 37, 89, C("wood", 1))
    # Iconic pentagon-topped blue Korean street-address plate (`도로명주소 건물번호판`, x=58..62, y=88..93)
    cv.rect(58, 89, 62, 93, C("blue", 3))
    cv.hline(59, 61, 88, C("blue", 4))
    cv.hline(59, 61, 90, C("white", 6))
    cv.p(60, 92, C("white", 5))
    # Red Villa Mailboxes (`우편함`) on left porch pier (x=33..35, y=93..98)
    cv.box(33, 93, 35, 98, C("red", 1), C("red", 3))
    cv.p(34, 94, C("white", 5))
    cv.p(34, 96, C("white", 5))

    # 1990s Korean Stainless-Steel Double Villa Entrance Door (x=37..57, y=90..106)
    cv.box(37, 90, 57, 106, C("steel", 0), C("steel", 4))
    cv.vline(38, 91, 105, C("steel", 6))
    cv.vline(47, 91, 105, C("steel", 1))
    cv.vline(48, 91, 105, C("steel", 5))
    # Dark glass panels with classic Korean stainless circular/bar decorative grille
    for dx0, dx1 in ((40, 45), (50, 55)):
        cv.rect(dx0, 92, dx1, 103, C("glass", 0))
        cv.vline((dx0 + dx1) // 2, 92, 103, C("steel", 5))
        cv.hline(dx0, dx1, 97, C("steel", 5))
        # Ornamental stainless diamond/circle motif in center of each door leaf
        mcx = (dx0 + dx1) // 2
        cv.box(mcx - 1, 96, mcx + 1, 98, C("steel", 5))
    # Digital keypad lock + yellow talisman pasted on left glass door leaf
    cv.rect(56, 97, 57, 99, C("kuro", 0))
    cv.p(56, 97, C("green", 4))
    draw_talisman(cv, 41, 93, w=3, h=6, tilted=0)

    # Granite Villa Entrance Steps flush across dx=2..3 (x=32..63, y=106..109)
    cv.box(32, 106, 63, 109, C("stone", 0), C("stone", 4))
    cv.hline(33, 62, 107, C("stone", 6))
    cv.hline(33, 62, 108, C("stone", 3))

    return cv


# ==============================================================================
# 5–7. Modular Korean `sign_overlay` Plates (`oz-sign-ko-*.png`)
# ==============================================================================
def build_sign_ko_hospital() -> Canvas:
    """80x16 (`5x1` tiles) Korean hospital signboard overlay (`세광병원` + Emerald Cross)."""
    cv = Canvas(80, 16)
    cv.bevel_box(
        0,
        0,
        79,
        15,
        outer=C("steel", 0),
        hi_tl=C("steel", 5),
        sh_br=C("steel", 2),
        fill=C("navy", 0),
    )
    cv.vline(0, 1, 14, C("steel", 2))
    cv.vline(79, 1, 14, C("steel", 2))
    for gx in range(2, 78):
        cv.p(gx, 13, C("teal", 4 if gx % 3 != 0 else 3))

    # Left Geneva-Compliant Backlit Emerald Cross Emblem (`x=3..17, y=2..13`)
    cv.bevel_box(3, 2, 17, 13, C("steel", 1), C("white", 6), C("coolwhite", 3), C("white", 5))
    cv.rect(9, 4, 12, 12, C("green", 1))
    cv.rect(6, 7, 15, 9, C("green", 1))
    cv.rect(9, 4, 11, 11, C("green", 3))
    cv.rect(6, 6, 14, 9, C("green", 3))
    cv.hline(9, 11, 4, C("green", 4))
    cv.hline(6, 14, 6, C("green", 4))
    cv.p(9, 4, C("green", 5))
    cv.p(6, 6, C("green", 5))

    # Center Crisp 9x10 Pixel Hangul `세광병원` (`x=21..62, y=3..12`)
    draw_hangul_sign(
        cv,
        x0=21,
        y0=3,
        text="세광병원",
        fg=C("white", 6),
        shadow=C("teal", 0),
        spacing=2,
        dim_last_corner=C("coolwhite", 3),
    )

    # Right Mini Mint ECG Lifeline Pulse Monitor (`x=65..76, y=3..12`)
    cv.box(65, 3, 76, 12, C("teal", 1), C("kuro", 0))
    ecg_mini = [(66, 8), (68, 8), (69, 10), (71, 4), (72, 11), (73, 7), (75, 8)]
    for i in range(len(ecg_mini) - 1):
        cv.line(ecg_mini[i][0], ecg_mini[i][1], ecg_mini[i + 1][0], ecg_mini[i + 1][1], C("green", 4))
    cv.p(71, 4, C("white", 6))
    cv.p(75, 8, C("teal", 5))
    return cv


def build_sign_ko_shaman_shrine() -> Canvas:
    """48x16 (`3x1` tiles) Korean shaman shrine plaque overlay (`당산신당`, y=0..13 opaque)."""
    cv = Canvas(48, 16)
    cv.bevel_box(
        0,
        0,
        47,
        13,
        outer=C("wood", 0),
        hi_tl=C("cedar", 5),
        sh_br=C("wood", 2),
        fill=C("kuro", 0),
    )
    for bx, by in ((2, 2), (45, 2), (2, 11), (45, 11)):
        cv.p(bx, by, C("yellow", 4))

    # Crisp 9x10 Hangul `당산신당` (`4*9 + 3*1 = 39px` -> `x=4..42, y=2..11`)
    draw_hangul_sign(
        cv,
        x0=4,
        y0=2,
        text="당산신당",
        fg=C("cream", 6),
        shadow=C("red", 1),
        spacing=1,
    )
    return cv


def build_sign_ko_looted_mart() -> Canvas:
    """80x16 (`5x1` tiles) Korean neighborhood mart signboard overlay (`우리마트`, y=0..14 opaque)."""
    cv = Canvas(80, 16)
    cv.box(0, 0, 79, 14, C("green", 0), C("green", 1))
    cv.hline(1, 78, 1, C("yellow", 5))
    cv.hline(1, 78, 2, C("green", 3))
    cv.hline(1, 78, 13, C("yellow", 4))

    # Left Yellow Shopping-Cart Badge (`x=3..17, y=3..12`)
    cv.bevel_box(3, 3, 17, 12, C("yellow", 1), C("yellow", 5), C("yellow", 3), C("yellow", 4))
    cv.hline(6, 8, 5, C("red", 3))
    cv.rect(8, 6, 14, 9, C("steel", 1))
    cv.hline(9, 13, 7, C("white", 6))
    cv.p(9, 10, C("kuro", 0))
    cv.p(13, 10, C("kuro", 0))

    # Center Crisp 9x10 Hangul `우리마트` (`x=21..62, y=3..12`)
    draw_hangul_sign(
        cv,
        x0=21,
        y0=3,
        text="우리마트",
        fg=C("white", 6),
        shadow=C("kuro", 0),
        spacing=2,
    )

    # Right Fresh Apple Emblem Badge (`x=65..76, y=3..12`)
    cv.bevel_box(65, 3, 76, 12, C("orange", 1), C("yellow", 5), C("orange", 3), C("orange", 4))
    cv.rect(69, 6, 73, 10, C("red", 3))
    cv.p(70, 6, C("red", 4))
    cv.p(71, 5, C("green", 4))
    return cv


# ==============================================================================
# Batch Entry Point & Programmatic Palette / Binary-Alpha Verification
# ==============================================================================
BUILDERS = [
    ("oz-bld-abandoned-hospital.png", build_abandoned_hospital),
    ("oz-bld-shaman-shrine.png", build_shaman_shrine),
    ("oz-bld-looted-mart.png", build_looted_mart),
    ("oz-bld-old-redbrick-villa.png", build_old_redbrick_villa),
    ("oz-sign-ko-hospital.png", build_sign_ko_hospital),
    ("oz-sign-ko-shaman-shrine.png", build_sign_ko_shaman_shrine),
    ("oz-sign-ko-looted-mart.png", build_sign_ko_looted_mart),
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G21 Gold Standard Occult-Zombie Korean Buildings A (4 PNGs)"
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination directory for generated 1x PNGs (default: _stage_g21)",
    )
    args = parser.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for filename, builder_fn in BUILDERS:
        cv = builder_fn()
        out_path = out_dir / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        print(
            f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
        )
        for err in rep.errors:
            print(f"   ERROR: {err}", file=sys.stderr)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
