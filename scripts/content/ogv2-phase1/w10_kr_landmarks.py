#!/usr/bin/env python3
"""OGv2 Phase 1 Worker P1-10 — Korean Major Transit & Landmark Buildings (Pure 1-Pass).

Generates 6 1x 3/4 top-down pixel-art PNGs strictly locked to `palettes/fable-city.json`:
  1. mc-bld-kr-subway.png   (96x112,  6x7)  — Commuter Rail / Subway Transfer Station (버들역, dx=2..3)
  2. mc-bld-kr-terminal.png (112x112, 7x7)  — Intercity Express Bus Terminal (버스터미널, dx=3)
  3. mc-bld-kr-dept.png     (112x160, 7x10) — Luxury Neoclassical Department Store (한빛백화점, dx=3)
  4. mc-bld-kr-ktx.png      (128x128, 8x8)  — High-Speed Rail Glass Arch Station (고속철도역, dx=3..4)
  5. mc-bld-kr-univ.png     (112x144, 7x9)  — University Gothic-Stone Main Hall (한울대학교, dx=3)
  6. mc-bld-kr-tower.png    (96x208,  6x13) — Skyscraper Office Landmark Tower (한강타워, dx=2..3)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces"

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
        if x0 > x1 or y0 > y1:
            return
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def box(self, x0: int, y0: int, x1: int, y1: int, border: Color, fill: Color | None = None) -> None:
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
        outline: Color,
        fill: Color,
        hi: Color,
        sh: Color,
    ) -> None:
        self.box(x0, y0, x1, y1, outline, fill)
        if x1 - x0 >= 3 and y1 - y0 >= 3:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi)
            self.hline(x0 + 1, x1 - 1, y1 - 1, sh)
            self.vline(x1 - 1, y0 + 1, y1 - 1, sh)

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

    def text_hangul(
        self,
        x0: int,
        y0: int,
        glyphs: list[list[str]],
        fg: Color,
        shadow: Color | None = None,
        gap: int = 2,
    ) -> int:
        cx = x0
        for g in glyphs:
            self.bitmap(cx, y0, g, fg, shadow)
            gw = max(len(r) for r in g)
            cx += gw + gap
        return cx - gap

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ============================================================================
# Crisp Pixel Hangul Syllable Library (Zero Latin / English Characters)
# ============================================================================

# 11-row syllables
G_BEO_11 = [
    "........#",
    "#...#...#",
    "#...#...#",
    "#####...#",
    "#...#.###",
    "#...#...#",
    "#...#...#",
    "#####...#",
    "........#",
    "........#",
    "........#",
]

G_DEUL_11 = [
    ".######.",
    ".#......",
    ".######.",
    "........",
    "########",
    "........",
    ".######.",
    "......#.",
    ".######.",
    ".#......",
    ".######.",
]

G_YEOK_11 = [
    ".###....#",
    "#...#.###",
    "#...#...#",
    "#...#.###",
    ".###....#",
    "........#",
    ".........",
    ".#######.",
    ".......#.",
    ".......#.",
    ".......#.",
]

G_SEU_11 = [
    "...##...",
    "...##...",
    "..#..#..",
    ".#....#.",
    "#......#",
    "........",
    "........",
    "########",
    "########",
    "........",
    "........",
]

G_TEO_11 = [
    "........#",
    "#####...#",
    "#.......#",
    "#.......#",
    "####..###",
    "#.......#",
    "#.......#",
    "#####...#",
    "........#",
    "........#",
    "........#",
]

G_MI_11 = [
    ".......#",
    "#####..#",
    "#...#..#",
    "#...#..#",
    "#...#..#",
    "#...#..#",
    "#...#..#",
    "#####..#",
    ".......#",
    ".......#",
    ".......#",
]

G_NEOL_11 = [
    "#.......#",
    "#.......#",
    "#.....###",
    "#.......#",
    "#####...#",
    ".........",
    ".#######.",
    ".......#.",
    ".#######.",
    ".#.......",
    ".#######.",
]

G_HAN_11 = [
    "..#...#..",
    "#####.#..",
    ".###..#..",
    "#...#.###",
    ".###..#..",
    "......#..",
    ".........",
    ".#.......",
    ".#.......",
    ".#.......",
    ".#######.",
]

G_BIT_11 = [
    "#...#..#",
    "#...#..#",
    "#####..#",
    "#...#..#",
    "#####..#",
    "........",
    "...##...",
    ".######.",
    "...##...",
    "..#..#..",
    ".#....#.",
]

G_BAEK_11 = [
    "#...#.#.#",
    "#...#.#.#",
    "#####.#.#",
    "#...#.###",
    "#...#.#.#",
    "#####.#.#",
    ".........",
    ".#######.",
    ".......#.",
    ".......#.",
    ".......#.",
]

G_HWA_11 = [
    "..#....#..",
    "#####..#..",
    ".###...#..",
    "#...#..#..",
    ".###...###",
    "..#....#..",
    "..#....#..",
    "######.#..",
    ".......#..",
    ".......#..",
    ".......#..",
]

G_JEOM_11 = [
    "#####...#",
    "..#.....#",
    "..#...###",
    ".#.#....#",
    "#...#...#",
    "........#",
    ".........",
    ".#######.",
    ".#.....#.",
    ".#.....#.",
    ".#######.",
]

G_GO_11 = [
    "........",
    ".######.",
    "......#.",
    "......#.",
    "......#.",
    "...##...",
    "...##...",
    "...##...",
    "########",
    "........",
    "........",
]

G_SOK_11 = [
    "...##...",
    "..#..#..",
    ".#....#.",
    "#......#",
    "...##...",
    "########",
    "........",
    ".######.",
    "......#.",
    "......#.",
    "......#.",
]

G_CHEOL_11 = [
    "..##....#",
    "#####...#",
    "..#...###",
    ".#.#....#",
    "#...#...#",
    ".........",
    ".#######.",
    ".......#.",
    ".#######.",
    ".#.......",
    ".#######.",
]

G_DO_11 = [
    "........",
    ".######.",
    ".#......",
    ".#......",
    ".######.",
    "...##...",
    "...##...",
    "...##...",
    "########",
    "........",
    "........",
]

G_GANG_11 = [
    "#####.#.",
    "....#.#.",
    "....#.##",
    "...#..#.",
    "..#...#.",
    "#.....#.",
    "........",
    "..####..",
    ".#....#.",
    ".#....#.",
    "..####..",
]

G_TA_11 = [
    "........",
    "#####.#.",
    "#.....#.",
    "#.....#.",
    "####..##",
    "#.....#.",
    "#.....#.",
    "#####.#.",
    "......#.",
    "......#.",
    "........",
]

G_WEO_11 = [
    "..###...#",
    ".#...#..#",
    "..###...#",
    "........#",
    "######..#",
    "..##....#",
    "..##..###",
    "..##....#",
    "........#",
    "........#",
    ".........",
]

# 12-row compact collegiate syllables for 한울대학교
G_HAN_12 = [
    "..#...#.",
    "#####.#.",
    ".###..#.",
    "#...#.##",
    ".###..#.",
    "......#.",
    "........",
    ".#......",
    ".#......",
    ".#......",
    ".######.",
    "........",
]

G_UL_12 = [
    "..####..",
    ".#....#.",
    "..####..",
    "........",
    "########",
    "...##...",
    "........",
    ".######.",
    "......#.",
    ".######.",
    ".#......",
    ".######.",
]

G_DAE_12 = [
    "........",
    "####.#.#",
    "#....#.#",
    "#....#.#",
    "#....###",
    "#....#.#",
    "#....#.#",
    "####.#.#",
    ".....#.#",
    ".....#.#",
    "........",
    "........",
]

G_HAK_12 = [
    "..#...#.",
    "#####.#.",
    ".###..#.",
    "#...#.##",
    ".###..#.",
    "......#.",
    "........",
    ".######.",
    "......#.",
    "......#.",
    "......#.",
    "........",
]

G_GYO_12 = [
    "........",
    ".######.",
    "......#.",
    "......#.",
    "......#.",
    "........",
    "..#..#..",
    "..#..#..",
    "########",
    "........",
    "........",
    "........",
]


# ============================================================================
# Shared Architectural Detail Helpers
# ============================================================================

def draw_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str,
    base_idx: int = 4,
    course_h: int = 5,
    block_w: int = 9,
    seed: int = 1,
) -> None:
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        is_mortar_h = ((y - y0) % course_h == 0) and y > y0
        stag = (block_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            is_mortar_v = ((x - x0 + stag) % block_w == 0) and x > x0
            if is_mortar_h or is_mortar_v:
                cv.p(x, y, C(ramp, max(1, base_idx - 2)))
            else:
                n = _hnoise(x // 2, cy, seed)
                delta = 1 if n > 205 else (-1 if n < 45 else 0)
                cv.p(x, y, C(ramp, base_idx + delta))


def draw_glass_pane(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int = 0,
    warm_lit: bool = False,
) -> None:
    for y in range(y0, y1 + 1):
        rel_y = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            diag = (x - x0) + (y - y0)
            if diag % 11 in (2, 3):
                c = C("glass", 5)
            elif diag % 11 == 4:
                c = C("glass", 4)
            elif rel_y < 0.35:
                c = C("glass", 1)
            elif rel_y < 0.72:
                c = C("glass", 2)
            else:
                c = C("glass", 3)
            cv.p(x, y, c)
    if warm_lit and y1 - y0 >= 5 and x1 - x0 >= 4:
        ly = y0 + 2
        for lx in range(x0 + 1, x1, 3):
            if (_hnoise(lx, y0, seed) % 3) != 0:
                cv.p(lx, ly, C("yellow", 5))
                if lx + 1 <= x1 - 1:
                    cv.p(lx + 1, ly, C("cream", 5))


def draw_tactile_strip(cv: Canvas, x0: int, x1: int, y: int) -> None:
    cv.hline(x0, x1, y, C("yellow", 3))
    cv.hline(x0, x1, y + 1, C("yellow", 4))
    for x in range(x0 + 1, x1, 2):
        cv.p(x, y, C("yellow", 5))


def draw_shrub_planter(cv: Canvas, x0: int, y0: int, w: int = 10, pot_ramp: str = "concrete") -> None:
    # Pot base (height 4) + lush rounded shrub top (height 5)
    py0 = y0 + 5
    cv.box(x0, py0, x0 + w - 1, py0 + 3, C(pot_ramp, 0), C(pot_ramp, 3))
    cv.hline(x0 + 1, x0 + w - 2, py0 + 1, C(pot_ramp, 5))
    # Foliage crown
    cx = x0 + (w - 1) / 2.0
    for dy in range(6):
        fy = y0 + dy
        for dx in range(w):
            fx = x0 + dx
            dist = abs(dx - (w - 1) / 2.0) / max(1.0, w / 2.0) + abs(dy - 2.8) / 3.6
            if dist <= 1.05:
                if dy <= 1 and dx <= w // 2:
                    c = C("foliage", 5)
                elif dy <= 2 and dx < w - 2:
                    c = C("foliage", 4)
                elif dy >= 4 or dx >= w - 2:
                    c = C("foliage", 1)
                else:
                    c = C("foliage", 3 if (fx + fy) % 2 == 0 else 2)
                cv.p(fx, fy, c)


def draw_clock_face(cv: Canvas, cx: int, cy: int, r: int = 5) -> None:
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            d2 = dx * dx + dy * dy
            if d2 <= (r + 1) * (r + 1):
                if d2 >= r * r - 1:
                    c = C("yellow", 4 if dx + dy < 0 else 2)
                else:
                    c = C("white", 6 if dx + dy <= 1 else 5)
                cv.p(cx + dx, cy + dy, c)
    # Cardinal hour ticks + clock hands (10:10)
    for tx, ty in ((0, -r + 1), (0, r - 1), (-r + 1, 0), (r - 1, 0)):
        cv.p(cx + tx, cy + ty, C("stone", 2))
    cv.p(cx, cy, C("ink", 0))
    cv.line(cx, cy, cx - 2, cy - 2, C("ink", 0))
    cv.line(cx, cy, cx + 2, cy - 2, C("ink", 0))


# ============================================================================
# 1. mc-bld-kr-subway.png (96x112, 6x7 tiles) — 버들역 (dx=2..3 -> x=32..63)
# ============================================================================

def make_subway_station() -> Canvas:
    W, H = 96, 112
    cv = Canvas(W, H)

    # Ground shadow & station forecourt apron (y=106..111)
    cv.rect(5, 108, 94, 111, C("pavement", 0))
    cv.rect(3, 106, 91, 109, C("pavement", 2))
    cv.hline(4, 90, 106, C("pavement", 4))

    # Right 3/4 return side wall (x=90..93, y=14..108)
    cv.rect(90, 14, 93, 108, C("steel", 1))
    cv.vline(93, 15, 108, C("steel", 0))
    for ry in range(20, 105, 8):
        cv.hline(90, 92, ry, C("steel", 0))

    # --- 3/4 Curved Steel-and-Sky-Glass Canopy Roof (y=3..43, ~37% height) ---
    def arch_top(x: int) -> int:
        norm = (x - 46.5) / 45.0
        return int(round(3 + 8.5 * (norm * norm)))

    def arch_front(x: int) -> int:
        norm = (x - 46.5) / 45.0
        return int(round(37 + 4.5 * (norm * norm)))

    rib_xs = {4, 5, 18, 19, 32, 33, 46, 47, 60, 61, 74, 75, 88, 89}
    for x in range(3, 91):
        yt = arch_top(x)
        yb = arch_front(x)
        # Rear steel curb
        cv.p(x, yt, C("steel", 0))
        cv.p(x, yt + 1, C("coolwhite", 5))
        cv.p(x, yt + 2, C("steel", 4))
        for y in range(yt + 3, yb - 2):
            rel = (y - (yt + 3)) / max(1.0, (yb - yt - 5))
            if x in (3, 90):
                cv.p(x, y, C("steel", 0))
            elif x in rib_xs:
                is_left_half_rib = (x % 2 == 0)
                cv.p(x, y, C("coolwhite", 4 if rel < 0.55 else 3) if is_left_half_rib else C("steel", 2))
            elif (y - yt) % 7 == 0:
                # Transverse purlin bar
                cv.p(x, y, C("steel", 3 if rel < 0.6 else 2))
            else:
                # Curved sky-glass roof panes with sun speculars
                diag = (x + y * 2) % 15
                if diag in (3, 4):
                    c = C("glass", 6)
                elif diag in (5, 6):
                    c = C("glass", 5)
                elif rel < 0.3:
                    c = C("tile", 3)
                elif rel < 0.68:
                    c = C("glass", 3)
                else:
                    c = C("glass", 4)
                cv.p(x, y, c)
        # Curved front canopy fascia lip + blue accent trim + deep soffit shadow
        cv.p(x, yb - 2, C("coolwhite", 5))
        cv.p(x, yb - 1, C("blue", 3))
        cv.p(x, yb, C("steel", 2))
        cv.p(x, yb + 1, C("steel", 0))
        cv.p(x, yb + 2, C("navy", 0))

    # Rooftop ventilation pod & transit radio mast on rear-right roof deck
    cv.bevel_box(66, 7, 82, 16, C("steel", 0), C("steel", 3), C("coolwhite", 4), C("steel", 1))
    for ly in range(9, 15, 2):
        cv.hline(68, 75, ly, C("steel", 1))
    cv.rect(77, 9, 80, 14, C("steel", 1))
    cv.p(78, 10, C("red", 4))
    # Antenna mast
    cv.vline(21, 1, 7, C("steel", 2))
    cv.vline(22, 2, 7, C("coolwhite", 4))
    cv.hline(19, 24, 3, C("steel", 3))

    # --- Upper Concourse Glazed Clerestory (y=40..57) ---
    cv.rect(4, 41, 89, 57, C("steel", 2))
    cv.vline(4, 40, 106, C("steel", 0))
    cv.vline(89, 40, 106, C("steel", 0))
    for bx0, bx1 in ((7, 25), (28, 45), (48, 65), (68, 86)):
        cv.box(bx0, 44, bx1, 56, C("steel", 0))
        draw_glass_pane(cv, bx0 + 1, 45, bx1 - 1, 55, seed=bx0, warm_lit=True)
        # Diagonal interior concourse steel truss visible behind glass
        cv.line(bx0 + 2, 55, bx0 + 9, 45, C("steel", 3))
        cv.line(bx1 - 9, 45, bx1 - 2, 55, C("steel", 3))
        cv.hline(bx0 + 1, bx1 - 1, 50, C("steel", 1))

    # --- Royal-Blue Korean Station Nameband (y=58..74) ---
    cv.box(3, 58, 90, 74, C("navy", 0), C("blue", 2))
    cv.hline(4, 89, 59, C("blue", 4))
    cv.hline(4, 89, 60, C("blue", 3))
    # Dual metropolitan transfer line color stripe along bottom of fascia
    cv.hline(4, 46, 72, C("blue", 4))
    cv.hline(47, 89, 72, C("green", 4))
    cv.hline(4, 89, 73, C("navy", 1))

    # Circular Korean Metro Emblem (left: x=10..22, y=60..71)
    ecx, ecy = 16, 65
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 <= 27:
                if d2 >= 16:
                    cv.p(ecx + dx, ecy + dy, C("white", 6))
                else:
                    cv.p(ecx + dx, ecy + dy, C("navy", 1))
    # Stylized metro train front inside emblem (no letters)
    cv.rect(ecx - 2, ecy - 2, ecx + 2, ecy + 2, C("blue", 5))
    cv.hline(ecx - 2, ecx + 2, ecy - 2, C("white", 6))
    cv.p(ecx - 1, ecy + 1, C("yellow", 5))
    cv.p(ecx + 1, ecy + 1, C("yellow", 5))

    # Hangul Station Name: 버들역 (x=28..59, y=60..70)
    cv.text_hangul(28, 60, [G_BEO_11, G_DEUL_11, G_YEOK_11], C("white", 6), C("navy", 0), gap=2)

    # Transfer line color roundels on right (x=66..84, pure geometric dots, zero letters)
    for cx, ramp_name in ((70, "blue"), (78, "green")):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10:
                    cv.p(cx + dx, 65 + dy, C("white", 6) if dx * dx + dy * dy >= 6 else C(ramp_name, 3))
        cv.hline(cx - 1, cx + 1, 65, C("white", 6))

    # --- Ground-Floor Concourse Facade & Wide Central Entrance (y=75..107) ---
    draw_ashlar_wall(cv, 5, 75, 88, 105, "coolwhite", base_idx=3, course_h=6, block_w=10, seed=11)
    cv.hline(5, 88, 75, C("navy", 0))
    cv.hline(5, 88, 104, C("concrete", 2))
    cv.hline(5, 88, 105, C("concrete", 1))

    # Left Wing (x=7..29): Illuminated Metro Route Map Board + Transit Card Kiosk
    cv.bevel_box(7, 79, 20, 95, C("steel", 0), C("white", 6), C("coolwhite", 5), C("coolwhite", 2))
    cv.hline(8, 19, 80, C("blue", 2))
    # Colored subway lines inside map board
    cv.line(9, 84, 18, 84, C("blue", 3))
    cv.line(10, 82, 17, 92, C("green", 3))
    cv.line(9, 91, 18, 86, C("orange", 3))
    cv.p(13, 87, C("red", 4))
    # Unmanned transit card recharge kiosk (x=22..29, y=82..104)
    cv.bevel_box(22, 82, 29, 104, C("navy", 0), C("steel", 4), C("coolwhite", 5), C("steel", 2))
    cv.rect(23, 84, 28, 86, C("blue", 3))
    cv.rect(23, 88, 28, 93, C("glass", 5))
    cv.hline(24, 27, 90, C("white", 6))
    cv.rect(24, 95, 27, 97, C("yellow", 4))
    cv.rect(23, 99, 28, 102, C("steel", 1))

    # Wide Central Station Entrance (dx=2..3 -> x=32..63, y=76..107)
    cv.box(31, 76, 64, 106, C("steel", 0), C("steel", 1))
    # Illuminated portal header with entry/exit directional dots
    cv.rect(32, 77, 63, 81, C("navy", 1))
    cv.hline(32, 63, 77, C("coolwhite", 5))
    for lx in (36, 44, 51, 59):
        cv.hline(lx - 1, lx + 1, 79, C("yellow", 5))
    cv.p(39, 80, C("green", 4))
    cv.p(56, 80, C("orange", 4))

    # 4-Leaf Sliding Glass Concourse Doors (x=32..63)
    door_bays = ((33, 39), (40, 47), (48, 55), (56, 62))
    for idx, (dx0, dx1) in enumerate(door_bays):
        cv.box(dx0, 82, dx1, 104, C("steel", 2))
        draw_glass_pane(cv, dx0 + 1, 83, dx1 - 1, 103, seed=20 + idx, warm_lit=True)
        # Interior metro turnstiles glimpsed in lower half
        cv.rect(dx0 + 2, 97, dx1 - 2, 103, C("steel", 2))
        cv.p(dx0 + 3, 98, C("green", 4) if idx < 2 else C("red", 4))
        # Safety blue/yellow glass waist band
        cv.hline(dx0 + 1, dx1 - 1, 93, C("blue", 3))
        cv.hline(dx0 + 1, dx1 - 1, 94, C("yellow", 4))
    # Central door split highlight
    cv.vline(47, 82, 104, C("coolwhite", 5))
    cv.vline(48, 82, 104, C("steel", 0))

    # Wide granite entrance step & yellow tactile braille blocks (x=31..64, y=105..109)
    cv.rect(31, 105, 64, 108, C("concrete", 5))
    cv.hline(31, 64, 105, C("white", 5))
    draw_tactile_strip(cv, 32, 63, 107)

    # Right Wing (x=66..87): Concourse Window + Bicycle Rack & Shrub Planter
    cv.box(67, 79, 86, 94, C("steel", 0))
    draw_glass_pane(cv, 68, 80, 85, 93, seed=55, warm_lit=True)
    cv.vline(76, 80, 93, C("steel", 2))
    # Stainless bicycle loops + planter
    for bx in (68, 72, 76):
        cv.box(bx, 98, bx + 2, 105, C("steel", 3))
        cv.hline(bx, bx + 2, 98, C("coolwhite", 5))
    draw_shrub_planter(cv, 80, 97, w=8, pot_ramp="concrete")

    return cv


# ============================================================================
# 2. mc-bld-kr-terminal.png (112x112, 7x7 tiles) — 버스터미널 (dx=3 -> x=48..63)
# ============================================================================

def make_bus_terminal() -> Canvas:
    W, H = 112, 112
    cv = Canvas(W, H)

    # Ground shadow & terminal apron (y=106..111)
    cv.rect(6, 108, 110, 111, C("pavement", 0))
    cv.rect(4, 105, 106, 109, C("pavement", 2))
    cv.hline(5, 105, 105, C("pavement", 4))

    # Right 3/4 side wall (x=105..108, y=10..108)
    cv.rect(105, 10, 108, 108, C("concrete", 1))
    cv.vline(108, 11, 108, C("concrete", 0))

    # --- 3/4 Wide Horizontal Aluminum Louver Roof & Overhang (y=2..45, ~38% height) ---
    cv.box(5, 6, 105, 35, C("steel", 0), C("steel", 2))
    cv.hline(6, 104, 7, C("coolwhite", 5))
    cv.hline(6, 104, 8, C("steel", 4))

    # Horizontal aluminum louver roof blades + glazed skylight troughs across 3/4 roof deck
    for y in range(10, 34):
        mod = (y - 10) % 4
        if mod == 0:
            cv.hline(8, 102, y, C("coolwhite", 5))
        elif mod == 1:
            cv.hline(8, 102, y, C("steel", 4))
        elif mod == 2:
            # Skylight trough in center bays, dark louver shadow on flanks
            cv.hline(8, 102, y, C("steel", 1))
            for sx0, sx1 in ((14, 34), (40, 70), (76, 96)):
                cv.hline(sx0, sx1, y, C("glass", 4))
        else:
            cv.hline(8, 102, y, C("steel", 0))
    # Longitudinal roof girder ribs
    for rx in (8, 36, 74, 102):
        cv.vline(rx, 8, 34, C("steel", 3))
        cv.vline(rx + 1, 8, 34, C("coolwhite", 4))

    # Raised central rooftop HVAC penthouse & dispatch mast (x=40..71, y=2..14)
    cv.bevel_box(40, 3, 71, 14, C("steel", 0), C("steel", 3), C("coolwhite", 5), C("steel", 1))
    for fx in (46, 58):
        cv.box(fx, 5, fx + 7, 12, C("steel", 0), C("steel", 1))
        cv.line(fx + 1, 6, fx + 6, 11, C("steel", 4))
        cv.line(fx + 6, 6, fx + 1, 11, C("steel", 4))
        cv.p(fx + 3, 8, C("coolwhite", 5))
    # Dispatch antenna on rooftop
    cv.vline(88, 1, 8, C("steel", 2))
    cv.p(88, 1, C("orange", 4))

    # Deep Cantilevered Front Aluminum Louver Canopy Overhang (x=2..107, y=35..45)
    cv.box(2, 35, 107, 43, C("steel", 0), C("steel", 3))
    cv.hline(3, 106, 36, C("coolwhite", 5))
    cv.hline(3, 106, 38, C("coolwhite", 4))
    cv.hline(3, 106, 39, C("steel", 1))
    cv.hline(3, 106, 41, C("orange", 4))
    cv.hline(3, 106, 42, C("steel", 2))
    # Angled steel suspension tie-rods on canopy top
    for tx in (16, 36, 55, 74, 93):
        cv.line(tx, 31, tx - 2, 36, C("coolwhite", 5))
        cv.p(tx - 2, 36, C("steel", 0))
    # Recessed warm canopy soffit & downlights (y=44..45)
    cv.rect(4, 44, 105, 45, C("navy", 0))
    for lx in range(12, 102, 12):
        cv.hline(lx, lx + 2, 44, C("yellow", 5))

    # --- Main Terminal Structural Shell (x=5..104, y=46..105) ---
    draw_ashlar_wall(cv, 5, 46, 104, 105, "concrete", base_idx=4, course_h=6, block_w=12, seed=22)
    cv.vline(5, 46, 105, C("concrete", 0))
    cv.vline(104, 46, 105, C("concrete", 0))

    # --- Large Navy/Amber Hangul Terminal Signboard (x=9..100, y=47..62) ---
    cv.box(9, 47, 100, 62, C("navy", 0), C("navy", 1))
    cv.hline(10, 99, 48, C("orange", 4))
    cv.hline(10, 99, 61, C("yellow", 4))
    cv.vline(10, 48, 61, C("orange", 3))
    cv.vline(99, 48, 61, C("orange", 3))

    # Stylized Express Coach Icon (x=14..27, y=50..59, zero letters)
    cv.box(14, 50, 26, 58, C("navy", 0), C("orange", 4))
    cv.hline(15, 25, 50, C("yellow", 5))
    cv.rect(15, 52, 25, 55, C("glass", 5))
    cv.hline(16, 24, 52, C("white", 6))
    cv.p(16, 57, C("yellow", 5))
    cv.p(24, 57, C("yellow", 5))
    cv.rect(15, 59, 17, 59, C("steel", 4))
    cv.rect(23, 59, 25, 59, C("steel", 4))

    # Hangul Sign: 버스터미널 (x=32..95, y=49..59)
    cv.text_hangul(
        33,
        49,
        [G_BEO_11, G_SEU_11, G_TEO_11, G_MI_11, G_NEOL_11],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # --- Digital LED Departure Timetable Strip (x=9..100, y=64..74) ---
    cv.box(9, 64, 100, 74, C("steel", 0), C("kuro", 0))
    cv.hline(10, 99, 65, C("navy", 2))
    for bay_idx, bx0 in enumerate((12, 34, 56, 78)):
        bx1 = bx0 + 19
        cv.vline(bx1 + 1, 65, 73, C("steel", 1))
        # Simulated amber/green/red LED departure rows (pure pixel dots/bars, zero letters)
        for ry, col in ((67, C("orange", 4)), (70, C("yellow", 4)), (72, C("green", 4))):
            cv.hline(bx0, bx0 + 5, ry, col)
            cv.hline(bx0 + 8, bx0 + 13, ry, C("white", 5))
            cv.hline(bx0 + 16, bx0 + 18, ry, C("red", 4) if (bay_idx + ry) % 3 == 0 else C("green", 4))

    # --- Ground-Floor Concourse & Central Glass Doors (y=76..106) ---
    # Structural pilasters flanking central dx=3 portal
    for px0 in (5, 42, 68, 101):
        cv.rect(px0, 75, px0 + 3, 105, C("concrete", 3))
        cv.vline(px0, 75, 105, C("concrete", 5))
        cv.vline(px0 + 3, 75, 105, C("concrete", 1))

    # Left Waiting Room Window & Express Ticket Kiosks (x=10..40)
    cv.box(10, 78, 28, 96, C("steel", 0))
    draw_glass_pane(cv, 11, 79, 27, 95, seed=31, warm_lit=True)
    # Blue waiting chairs glimpsed inside lounge
    for cx in (13, 17, 21, 25):
        cv.rect(cx, 91, cx + 1, 94, C("blue", 3))
    # Twin unmanned orange/navy bus ticket kiosks (x=30..40, y=81..104)
    for kx in (30, 36):
        cv.box(kx, 81, kx + 4, 104, C("navy", 0), C("steel", 4))
        cv.hline(kx + 1, kx + 3, 82, C("orange", 4))
        cv.rect(kx + 1, 84, kx + 3, 89, C("glass", 5))
        cv.p(kx + 2, 92, C("yellow", 4))
        cv.rect(kx + 1, 95, kx + 3, 98, C("steel", 1))

    # Central Glass Concourse Doors (dx=3 -> x=48..63 inside portal x=46..67)
    cv.box(46, 76, 67, 105, C("steel", 0), C("steel", 2))
    # Illuminated gate header
    cv.rect(47, 77, 66, 81, C("navy", 1))
    cv.hline(48, 65, 78, C("orange", 4))
    cv.hline(51, 62, 80, C("yellow", 5))
    # Double sliding concourse doors aligned cleanly on dx=3 (x=48..63)
    for dx0, dx1 in ((48, 55), (56, 63)):
        cv.box(dx0, 82, dx1, 104, C("steel", 1))
        draw_glass_pane(cv, dx0 + 1, 83, dx1 - 1, 103, seed=dx0, warm_lit=True)
        cv.hline(dx0 + 1, dx1 - 1, 93, C("orange", 4))
        cv.vline(dx1 - 2 if dx0 == 48 else dx0 + 2, 90, 96, C("coolwhite", 5))
    # Threshold step & yellow tactile blocks
    cv.rect(45, 105, 68, 108, C("concrete", 5))
    draw_tactile_strip(cv, 47, 66, 107)

    # Right Wing: Concourse Cafe/Baggage Counter Window + Planter (x=72..100)
    cv.box(72, 78, 91, 96, C("steel", 0))
    draw_glass_pane(cv, 73, 79, 90, 95, seed=77, warm_lit=True)
    # Warm service counter & parcel boxes inside
    cv.hline(74, 89, 91, C("cedar", 4))
    cv.rect(76, 88, 79, 90, C("cream", 4))
    cv.rect(82, 87, 85, 90, C("orange", 3))
    draw_shrub_planter(cv, 92, 97, w=9, pot_ramp="concrete")

    return cv


# ============================================================================
# 3. mc-bld-kr-dept.png (112x160, 7x10 tiles) — 한빛백화점 (dx=3 -> x=48..63)
# ============================================================================

def make_dept_store() -> Canvas:
    W, H = 112, 160
    cv = Canvas(W, H)

    # Ground shadow & luxury stone sidewalk apron (y=153..159)
    cv.rect(7, 155, 110, 159, C("pavement", 0))
    cv.rect(5, 152, 106, 156, C("stone", 4))
    cv.hline(6, 105, 152, C("cream", 5))

    # Right 3/4 warm-limestone return wall (x=105..108, y=12..155)
    cv.rect(105, 12, 108, 155, C("cream", 1))
    cv.vline(108, 13, 155, C("stone", 0))
    for cy in (52, 85, 116):
        cv.hline(105, 108, cy, C("stone", 0))

    # --- 3/4 Rooftop Garden & Ornate Neoclassical Clock Pediment (y=2..52, ~32% height) ---
    # Corner carved limestone finials/urns for organic classical silhouette
    for fx in (5, 29, 79, 101):
        cv.box(fx, 4, fx + 4, 11, C("stone", 0), C("cream", 5))
        cv.hline(fx + 1, fx + 3, 3, C("cream", 6))
        cv.p(fx + 2, 2, C("yellow", 4))

    # Recessed 3/4 Rooftop Terrace Floor (x=6..104, y=8..47)
    cv.box(5, 7, 105, 48, C("stone", 0), C("kinari", 3))
    cv.hline(6, 104, 8, C("cream", 6))
    cv.hline(6, 104, 9, C("cream", 3))
    cv.hline(6, 104, 10, C("stone", 1))

    # Patterned rooftop terrace tiles
    for y in range(11, 46):
        for x in range(8, 103):
            if (x - 8) % 6 == 0 or (y - 11) % 5 == 0:
                cv.p(x, y, C("kinari", 2))
            else:
                cv.p(x, y, C("kinari", 4 if ((x // 6 + y // 5) % 2 == 0) else 3))

    # Domed bronze/verdigris rooftop elevator pavilion at rear center (x=42..69, y=4..24)
    cv.bevel_box(43, 11, 68, 24, C("stone", 0), C("cream", 4), C("cream", 6), C("cream", 2))
    for dx in range(-12, 13):
        dh = int(round(7 * math.sqrt(max(0.0, 1.0 - (dx / 12.5) ** 2))))
        for dy in range(dh + 1):
            y = 11 - dy
            x = 55 + dx
            col = C("midori", 5 if dx < -2 and dy > 3 else (4 if dx < 4 else 2))
            cv.p(x, y, col)
    cv.vline(55, 2, 4, C("yellow", 4))
    cv.rect(52, 15, 59, 23, C("cha", 1))
    cv.hline(53, 58, 16, C("yellow", 4))

    # Lush Rooftop Garden Planting Beds, Ornamental Trees & Pergola (left & right terraces)
    for gx0, gx1 in ((11, 37), (74, 100)):
        cv.box(gx0, 14, gx1, 41, C("stone", 1), C("lawn", 2))
        for y in range(15, 41):
            for x in range(gx0 + 1, gx1):
                n = _hnoise(x, y, 44)
                if n > 225:
                    cv.p(x, y, C("pink", 4))
                elif n > 205:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("lawn", 4 if (x + y) % 3 == 0 else 2))
        # Twin round rooftop garden tree canopies
        for tcx, tcy in ((gx0 + 7, 22), (gx1 - 7, 33)):
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    if dx * dx + dy * dy <= 18:
                        cv.p(
                            tcx + dx,
                            tcy + dy,
                            C("foliage", 5 if dx + dy < -1 else (3 if dx + dy < 2 else 1)),
                        )
    # Wooden garden benches along central promenade
    cv.rect(39, 29, 44, 32, C("cedar", 4))
    cv.rect(67, 29, 72, 32, C("cedar", 4))

    # South rooftop balustrade & carved dentil cornice (y=45..53)
    cv.rect(4, 45, 106, 52, C("cream", 4))
    cv.hline(4, 106, 45, C("stone", 0))
    cv.hline(5, 105, 46, C("cream", 6))
    for bx in range(8, 103, 3):
        cv.vline(bx, 47, 49, C("stone", 2))
    cv.hline(4, 106, 50, C("cream", 5))
    for dx in range(6, 105, 2):
        cv.p(dx, 51, C("stone", 1))
    cv.hline(4, 106, 52, C("stone", 0))

    # Ornate Central Clock Pediment rising at south roof edge (x=35..76, y=28..52)
    for py in range(28, 46):
        half_w = int(round(4 + (py - 28) * 16 / 17.0))
        cv.hline(55 - half_w - 1, 56 + half_w + 1, py, C("stone", 0))
        cv.hline(55 - half_w, 56 + half_w, py, C("cream", 5 if py < 34 else 4))
        cv.p(55 - half_w, py, C("cream", 6))
    cv.bevel_box(36, 42, 75, 52, C("stone", 0), C("cream", 4), C("cream", 6), C("cream", 2))
    # Bronze laurel garland + illuminated neoclassical clock
    cv.hline(42, 69, 49, C("yellow", 3))
    draw_clock_face(cv, 55, 41, r=5)

    # --- Neoclassical Carved Warm-Limestone & Bronze Upper Facade (y=53..120) ---
    draw_ashlar_wall(cv, 5, 53, 104, 151, "cream", base_idx=4, course_h=5, block_w=10, seed=33)
    cv.vline(5, 53, 152, C("stone", 0))
    cv.vline(104, 53, 152, C("stone", 0))

    # Fluted limestone pilasters
    for px0 in (6, 36, 71, 100):
        cv.rect(px0, 53, px0 + 4, 151, C("cream", 5))
        cv.vline(px0 + 1, 54, 150, C("cream", 6))
        cv.vline(px0 + 2, 54, 150, C("cream", 3))
        cv.vline(px0 + 4, 54, 150, C("cream", 2))

    # Horizontal cornices between stories
    for cy in (84, 114):
        cv.hline(4, 105, cy, C("cream", 6))
        cv.hline(4, 105, cy + 1, C("cream", 3))
        cv.hline(4, 105, cy + 2, C("stone", 1))

    # 3F & 2F Arched Bronze-Mullioned Luxury Windows
    win_cols = ((13, 22), (25, 34), (43, 53), (58, 68), (77, 86), (89, 98))
    for wy0, wy1 in ((58, 81), (89, 109)):
        for idx, (wx0, wx1) in enumerate(win_cols):
            # Carved limestone arch keystone header
            cv.hline(wx0 + 1, wx1 - 1, wy0 - 1, C("cream", 6))
            cv.p((wx0 + wx1) // 2, wy0 - 2, C("cream", 6))
            cv.box(wx0, wy0, wx1, wy1, C("cha", 0), C("cha", 2))
            # Warm champagne luxury interior glow
            for y in range(wy0 + 1, wy1):
                for x in range(wx0 + 1, wx1):
                    c = C("yellow", 5) if y <= wy0 + 4 else (C("cream", 5) if y <= wy0 + 11 else C("orange", 4))
                    cv.p(x, y, c)
            # Chandelier crystal sparkle + bronze mullions
            mx = (wx0 + wx1) // 2
            cv.p(mx, wy0 + 3, C("white", 6))
            cv.vline(mx, wy0 + 1, wy1 - 1, C("cha", 1))
            cv.hline(wx0 + 1, wx1 - 1, (wy0 + wy1) // 2, C("cha", 1))
            cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("cream", 6))

    # Seasonal Flagship Burgundy & Gold Vertical Banners on outer pilasters (zero letters)
    for bx in (7, 101):
        cv.box(bx, 60, bx + 3, 104, C("maple", 0), C("maple", 3))
        cv.hline(bx, bx + 3, 61, C("yellow", 4))
        cv.hline(bx, bx + 3, 102, C("yellow", 4))
        for dy in (70, 82, 94):
            cv.rect(bx + 1, dy, bx + 2, dy + 2, C("yellow", 5))

    # --- Grand Bronze & Gold Plaque: 한빛백화점 (x=22..89, y=108..122) ---
    cv.box(22, 108, 89, 122, C("cha", 0), C("cha", 1))
    cv.box(23, 109, 88, 121, C("yellow", 3))
    cv.hline(24, 87, 109, C("yellow", 5))
    cv.text_hangul(
        30,
        110,
        [G_HAN_11, G_BIT_11, G_BAEK_11, G_HWA_11, G_JEOM_11],
        C("yellow", 5),
        C("cha", 0),
        gap=2,
    )

    # --- Ground-Floor Luxury Display Vitrines, Golden Awnings & Brass Entrance (y=123..153) ---
    for vx0, vx1 in ((12, 35), (76, 99)):
        # Warm golden-striped scalloped boutique awning (y=124..131)
        for ay in range(124, 131):
            inset = (130 - ay) // 3
            for ax in range(vx0 - 1 + inset, vx1 + 2 - inset):
                stripe = ((ax - vx0) // 3) % 2 == 0
                cv.p(ax, ay, C("yellow", 4 if ay < 129 else 3) if stripe else C("cream", 6 if ay < 129 else 4))
        # Scalloped fringe + shadow
        for ax in range(vx0 - 1, vx1 + 2):
            if ax % 3 != 0:
                cv.p(ax, 131, C("orange", 3))
            cv.p(ax, 132, C("cha", 0))
        # Illuminated luxury boutique display window (y=133..148)
        cv.box(vx0, 133, vx1, 148, C("cha", 0), C("cream", 5))
        cv.hline(vx0 + 1, vx1 - 1, 134, C("yellow", 5))
        # Couture mannequin & velvet jewelry pedestal inside vitrine
        cv.rect(vx0 + 4, 141, vx0 + 8, 147, C("maple", 3))
        cv.rect(vx0 + 5, 138, vx0 + 7, 140, C("yellow", 5))
        cv.vline(vx1 - 6, 137, 146, C("pink", 4))
        cv.rect(vx1 - 7, 139, vx1 - 5, 145, C("pink", 3))
        cv.rect(vx0, 149, vx1, 151, C("cha", 2))

    # Grand Central Brass-and-Glass Entrance (dx=3 -> x=48..63 inside marquee x=40..71)
    # Ornate bronze & gold marquee canopy with warm marquee bulbs (y=123..130)
    cv.bevel_box(40, 123, 71, 129, C("cha", 0), C("cha", 2), C("yellow", 4), C("cha", 1))
    for mx in range(42, 70, 3):
        cv.p(mx, 128, C("yellow", 5))
    cv.hline(41, 70, 130, C("cha", 0))

    # Brass portal & double palace glass doors (dx=3: x=48..63)
    cv.box(43, 131, 68, 151, C("cha", 0), C("yellow", 3))
    # Arched brass transom fanlight
    draw_glass_pane(cv, 46, 132, 65, 136, seed=90, warm_lit=True)
    cv.vline(55, 132, 136, C("yellow", 4))
    cv.hline(45, 66, 137, C("yellow", 5))
    for dx0, dx1 in ((47, 55), (56, 64)):
        cv.box(dx0, 138, dx1, 151, C("yellow", 3))
        draw_glass_pane(cv, dx0 + 1, 139, dx1 - 1, 150, seed=dx0, warm_lit=True)
        cv.vline(54 if dx0 == 47 else 57, 143, 147, C("yellow", 5))

    # Red velvet carpet runner on marble entrance steps (y=151..155)
    cv.rect(42, 151, 69, 154, C("cream", 6))
    cv.rect(50, 151, 61, 155, C("red", 2))
    cv.hline(51, 60, 152, C("red", 3))

    # Flanking bronze lantern sconces & manicured topiaries
    for lx in (41, 70):
        cv.rect(lx, 135, lx + 1, 138, C("yellow", 5))
        cv.p(lx, 139, C("cha", 1))
    draw_shrub_planter(cv, 36, 144, w=6, pot_ramp="cha")
    draw_shrub_planter(cv, 70, 144, w=6, pot_ramp="cha")

    return cv


# ============================================================================
# 4. mc-bld-kr-ktx.png (128x128, 8x8 tiles) — 고속철도역 (dx=3..4 -> x=48..79)
# ============================================================================

def make_ktx_station() -> Canvas:
    W, H = 128, 128
    cv = Canvas(W, H)

    # Plaza ground shadow & granite forecourt (y=121..127)
    cv.rect(6, 123, 125, 127, C("pavement", 0))
    cv.rect(4, 120, 121, 124, C("concrete", 4))
    cv.hline(5, 120, 120, C("coolwhite", 5))

    # Right 3/4 return steel-glass structure (x=119..123, y=18..123)
    cv.rect(119, 18, 123, 123, C("steel", 1))
    cv.vline(123, 19, 123, C("steel", 0))

    # --- Sweeping Silver Space-Frame Truss & Blue Glass Arch Roof (y=3..55, ~41% height) ---
    def roof_top(x: int) -> int:
        norm = (x - 62.0) / 59.0
        return int(round(4 + 13.0 * (norm * norm)))

    def roof_front(x: int) -> int:
        norm = (x - 62.0) / 59.0
        return int(round(47 + 6.0 * (norm * norm)))

    major_truss = {3, 4, 21, 22, 39, 40, 61, 62, 83, 84, 101, 102, 118, 119}
    for x in range(3, 121):
        yt = roof_top(x)
        yb = roof_front(x)
        cv.p(x, yt, C("steel", 0))
        cv.p(x, yt + 1, C("coolwhite", 5))
        cv.p(x, yt + 2, C("steel", 4))
        for y in range(yt + 3, yb - 2):
            rel = (y - (yt + 3)) / max(1.0, yb - yt - 5)
            # Space-frame diamond diagonal web + transverse arch ribs
            is_diag = ((x + y) % 10 == 0) or ((x - y) % 10 == 0)
            if x in (3, 120):
                cv.p(x, y, C("steel", 0))
            elif x in major_truss:
                cv.p(x, y, C("coolwhite", 5 if x % 2 == 1 and rel < 0.6 else 3))
            elif (y - yt) % 8 == 0:
                cv.p(x, y, C("coolwhite", 4 if rel < 0.5 else 2))
            elif is_diag:
                cv.p(x, y, C("steel", 5 if rel < 0.5 else 3))
            else:
                spec = (x + y * 2) % 19
                if spec in (2, 3, 4):
                    c = C("glass", 6)
                elif spec in (5, 6):
                    c = C("blue", 5)
                elif rel < 0.35:
                    c = C("blue", 2)
                elif rel < 0.72:
                    c = C("glass", 3)
                else:
                    c = C("blue", 4)
                cv.p(x, y, c)
        # Aerodynamic silver front arch eave
        cv.p(x, yb - 2, C("coolwhite", 5))
        cv.p(x, yb - 1, C("blue", 4))
        cv.p(x, yb, C("coolwhite", 3))
        cv.p(x, yb + 1, C("steel", 0))
        cv.p(x, yb + 2, C("navy", 0))

    # Central raised aerodynamic skylight ridge spine (x=43..80, y=2..14)
    for x in range(43, 81):
        ry = 2 if 50 <= x <= 73 else 3
        cv.p(x, ry, C("steel", 0))
        cv.p(x, ry + 1, C("white", 6))
        for y in range(ry + 2, 12):
            cv.p(x, y, C("coolwhite", 4) if (x - 43) % 5 == 0 else C("glass", 5))
        cv.p(x, 12, C("steel", 2))

    # --- Grand Glazed Concourse Facade with Space-Frame V-Struts (y=50..72) ---
    cv.rect(7, 50, 118, 72, C("glass", 1))
    cv.vline(7, 50, 120, C("steel", 0))
    cv.vline(118, 50, 120, C("steel", 0))
    draw_glass_pane(cv, 8, 52, 117, 71, seed=60, warm_lit=True)
    # Horizontal mezzanine deck line & dramatic steel V-truss struts across glazed concourse
    cv.hline(8, 117, 62, C("steel", 2))
    for vx in (14, 34, 54, 72, 92, 110):
        cv.line(vx - 6, 51, vx, 71, C("coolwhite", 4))
        cv.line(vx + 6, 51, vx, 71, C("steel", 3))

    # --- Aerodynamic High-Speed Rail Signband (x=14..111, y=72..87, ZERO English!) ---
    cv.box(14, 72, 111, 87, C("navy", 0), C("navy", 1))
    cv.hline(15, 110, 73, C("coolwhite", 5))
    cv.hline(15, 110, 74, C("blue", 4))
    cv.hline(15, 70, 85, C("blue", 4))
    cv.hline(71, 110, 85, C("red", 4))
    cv.hline(15, 110, 86, C("coolwhite", 3))

    # Sleek Aerodynamic Blue/Silver Bullet-Train Nose Emblem (x=19..41, y=76..84 — NO LETTERS!)
    # Speed motion chevrons on left
    for cx in (19, 23):
        cv.line(cx, 78, cx + 2, 80, C("red", 4))
        cv.line(cx + 2, 80, cx, 82, C("blue", 5))
    # Tapered high-speed bullet train nose facing right
    cv.rect(27, 77, 36, 83, C("white", 6))
    cv.hline(28, 38, 78, C("white", 6))
    cv.hline(27, 40, 79, C("coolwhite", 5))
    cv.hline(27, 41, 80, C("white", 6))
    cv.hline(27, 41, 81, C("blue", 4))
    cv.hline(27, 39, 82, C("navy", 2))
    # Aerodynamic dark cockpit visor
    cv.hline(34, 38, 78, C("navy", 0))
    cv.hline(35, 39, 79, C("glass", 2))

    # Crisp Hangul Sign: 고속철도역 (x=46..103, y=74..84)
    cv.text_hangul(
        46,
        74,
        [G_GO_11, G_SOK_11, G_CHEOL_11, G_DO_11, G_YEOK_11],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # --- Ground-Floor Plaza Level & Central Entrance (dx=3..4 -> x=48..79, y=88..122) ---
    draw_ashlar_wall(cv, 8, 88, 117, 119, "coolwhite", base_idx=3, course_h=6, block_w=12, seed=71)

    # Battered structural steel V-piers
    for px0 in (8, 42, 81, 113):
        cv.rect(px0, 88, px0 + 4, 119, C("steel", 3))
        cv.vline(px0 + 1, 88, 119, C("coolwhite", 5))
        cv.vline(px0 + 4, 88, 119, C("steel", 1))

    # Left Concourse Wing (x=14..40): Glazed Hall + Twin High-Speed Ticket Machines
    cv.box(14, 91, 29, 110, C("steel", 0))
    draw_glass_pane(cv, 15, 92, 28, 109, seed=81, warm_lit=True)
    for kx in (31, 36):
        cv.box(kx, 95, kx + 4, 118, C("navy", 0), C("blue", 3))
        cv.hline(kx + 1, kx + 3, 96, C("white", 6))
        cv.rect(kx + 1, 98, kx + 3, 103, C("glass", 6))
        cv.p(kx + 2, 106, C("red", 4))
        cv.rect(kx + 1, 109, kx + 3, 113, C("steel", 1))

    # Central Plaza Entrance (dx=3..4 -> x=48..79)
    # Projecting glass-and-steel plaza canopy (x=45..82, y=88..94)
    cv.bevel_box(45, 88, 82, 93, C("steel", 0), C("coolwhite", 4), C("white", 6), C("steel", 2))
    cv.hline(46, 81, 91, C("blue", 4))
    cv.hline(46, 81, 94, C("navy", 0))
    for lx in (50, 58, 69, 77):
        cv.hline(lx, lx + 2, 93, C("yellow", 5))

    # 4-Bay Automatic Concourse Doors spanning x=48..79 (exact dx=3..4!)
    cv.box(47, 95, 80, 119, C("steel", 0), C("steel", 2))
    for idx, (dx0, dx1) in enumerate(((48, 55), (56, 63), (64, 71), (72, 79))):
        cv.box(dx0, 96, dx1, 118, C("steel", 1))
        draw_glass_pane(cv, dx0 + 1, 97, dx1 - 1, 117, seed=100 + idx, warm_lit=True)
        # Interior LED departure header & concourse gate pillars glimpsed inside
        if idx in (1, 2):
            cv.hline(dx0 + 1, dx1 - 1, 99, C("orange", 4))
        cv.hline(dx0 + 1, dx1 - 1, 108, C("blue", 4))
        cv.hline(dx0 + 1, dx1 - 1, 109, C("coolwhite", 5))
    cv.vline(63, 96, 118, C("white", 6))
    cv.vline(64, 96, 118, C("steel", 0))

    # Wide granite plaza steps & yellow tactile guidance blocks (x=46..81, y=119..124)
    cv.rect(46, 119, 81, 123, C("coolwhite", 4))
    cv.hline(46, 81, 119, C("white", 6))
    cv.hline(46, 81, 121, C("concrete", 5))
    draw_tactile_strip(cv, 48, 79, 122)

    # Right Concourse Wing (x=87..111): Glazed Lounge + Luggage Lockers & Shrub Planter
    cv.box(87, 91, 103, 110, C("steel", 0))
    draw_glass_pane(cv, 88, 92, 102, 109, seed=109, warm_lit=True)
    cv.hline(89, 101, 104, C("cream", 4))
    draw_shrub_planter(cv, 103, 110, w=9, pot_ramp="concrete")

    return cv


# ============================================================================
# 5. mc-bld-kr-univ.png (112x144, 7x9 tiles) — 한울대학교 (dx=3 -> x=48..63)
# ============================================================================

def make_university_hall() -> Canvas:
    W, H = 112, 144
    cv = Canvas(W, H)

    # Campus ground shadow & flagstone forecourt (y=137..143)
    cv.rect(7, 139, 110, 143, C("pavement", 0))
    cv.rect(5, 136, 106, 140, C("flagstone", 4))
    cv.hline(6, 105, 136, C("flagstone", 5))

    # Right 3/4 grey granite return wall (x=105..108, y=18..139)
    cv.rect(105, 18, 108, 139, C("concrete", 1))
    cv.vline(108, 19, 139, C("concrete", 0))

    # --- 3/4 Pitched Dark-Slate Wing Roofs (x=6..38 & x=73..105, y=14..49) ---
    for wx0, wx1 in ((6, 38), (73, 105)):
        # Stepped outer Gothic gable parapet with turret finial
        gx = 6 if wx0 == 6 else 101
        cv.box(gx, 10, gx + 4, 49, C("concrete", 0), C("concrete", 4))
        cv.hline(gx + 1, gx + 3, 9, C("concrete", 6))
        cv.p(gx + 2, 8, C("concrete", 5))

        sx0 = 11 if wx0 == 6 else 73
        sx1 = 38 if wx0 == 6 else 100
        # Ridge coping (y=14..16)
        cv.hline(sx0, sx1, 14, C("kawara", 0))
        cv.hline(sx0, sx1, 15, C("kawara", 6))
        cv.hline(sx0, sx1, 16, C("kawara", 4))
        # Staggered 3/4 dark-slate roof courses (y=17..45)
        for y in range(17, 46):
            row_idx = (y - 17) // 3
            is_lip = (y - 17) % 3 == 2
            stag = 3 if row_idx % 2 == 1 else 0
            base = 2 if y < 26 else (3 if y < 37 else 4)
            for x in range(sx0, sx1 + 1):
                if is_lip:
                    cv.p(x, y, C("kawara", 1))
                elif (x + stag) % 6 == 0:
                    cv.p(x, y, C("kawara", max(1, base - 1)))
                else:
                    n = _hnoise(x // 3, row_idx, 51)
                    cv.p(x, y, C("kawara", base + (1 if n > 195 else 0)))

        # Gothic slate roof dormer window on each wing
        dx_mid = 23 if wx0 == 6 else 87
        for dy in range(6):
            cv.hline(dx_mid - dy, dx_mid + dy, 24 + dy, C("concrete", 5))
            cv.p(dx_mid - dy - 1, 24 + dy, C("concrete", 0))
            cv.p(dx_mid + dy + 1, 24 + dy, C("concrete", 0))
        cv.box(dx_mid - 4, 30, dx_mid + 4, 39, C("concrete", 0), C("concrete", 3))
        cv.rect(dx_mid - 2, 32, dx_mid + 2, 38, C("glass", 1))
        cv.vline(dx_mid, 32, 38, C("concrete", 5))

        # Crenelated stone eave parapet along wing front (y=45..50)
        cv.rect(wx0, 46, wx1, 50, C("concrete", 4))
        for mx in range(wx0 + 1, wx1 - 2, 5):
            cv.rect(mx, 44, mx + 2, 46, C("concrete", 5))
            cv.hline(mx, mx + 2, 43, C("concrete", 0))
        cv.hline(wx0, wx1, 50, C("concrete", 1))

    # --- Main Collegiate Granite Facade Body (x=6..104, y=51..136) ---
    draw_ashlar_wall(cv, 6, 51, 104, 135, "concrete", base_idx=4, course_h=5, block_w=9, seed=64)
    cv.vline(6, 51, 136, C("concrete", 0))
    cv.vline(104, 51, 136, C("concrete", 0))

    # --- Stately Central Crenelated Gothic Clock Tower (x=37..74, y=2..136) ---
    draw_ashlar_wall(cv, 38, 8, 73, 135, "concrete", base_idx=4, course_h=5, block_w=8, seed=79)
    cv.vline(37, 6, 136, C("concrete", 0))
    cv.vline(74, 6, 136, C("concrete", 0))

    # 3/4 Recessed slate roof visible inside tower crenelations (y=6..13)
    cv.rect(41, 7, 70, 13, C("kawara", 2))
    for y in range(8, 13, 2):
        cv.hline(42, 69, y, C("kawara", 4))

    # Corner octagonal stone turrets + crenelated battlements (y=2..15)
    for tx0 in (37, 70):
        cv.box(tx0, 3, tx0 + 4, 16, C("concrete", 0), C("concrete", 5))
        cv.hline(tx0 + 1, tx0 + 3, 2, C("concrete", 6))
        cv.p(tx0 + 2, 1, C("coolwhite", 5))
    for mx in range(43, 68, 6):
        cv.box(mx, 4, mx + 3, 9, C("concrete", 0), C("concrete", 5))
        cv.hline(mx + 1, mx + 2, 5, C("concrete", 6))
    cv.hline(38, 73, 13, C("concrete", 6))
    cv.hline(38, 73, 14, C("concrete", 2))

    # Tower Clock Stage & Gothic Belfry Lancets (y=17..49)
    cv.bevel_box(43, 17, 68, 36, C("concrete", 1), C("concrete", 3), C("concrete", 5), C("concrete", 2))
    draw_clock_face(cv, 55, 26, r=6)
    # Twin Gothic pointed-arch belfry louvers below clock (y=39..49)
    for lx0 in (44, 58):
        cv.hline(lx0 + 2, lx0 + 7, 39, C("concrete", 0))
        cv.hline(lx0 + 1, lx0 + 8, 40, C("concrete", 0))
        cv.box(lx0, 41, lx0 + 9, 49, C("concrete", 0), C("kuro", 1))
        for ly in range(42, 49, 2):
            cv.hline(lx0 + 1, lx0 + 8, ly, C("concrete", 3))
    cv.hline(37, 74, 51, C("concrete", 6))
    cv.hline(37, 74, 52, C("concrete", 1))

    # Stepped Gothic Stone Buttresses across facade
    for bx in (7, 36, 72, 100):
        cv.rect(bx, 52, bx + 3, 135, C("concrete", 5))
        cv.vline(bx + 1, 53, 134, C("concrete", 6))
        cv.vline(bx + 3, 53, 134, C("concrete", 2))
        for sy in (78, 108):
            cv.hline(bx, bx + 4, sy, C("concrete", 6))
            cv.hline(bx, bx + 4, sy + 1, C("concrete", 1))

    # Tall Gothic Pointed-Arch Mullioned Windows (Upper & Main Tiers + Ground Flanking)
    def gothic_window(x0: int, y0: int, x1: int, y1: int, warm: bool = True) -> None:
        mid = (x0 + x1) // 2
        cv.hline(mid - 1, mid + 1, y0, C("concrete", 6))
        cv.hline(x0 + 1, x1 - 1, y0 + 1, C("concrete", 0))
        cv.box(x0, y0 + 2, x1, y1, C("concrete", 0), C("glass", 1))
        draw_glass_pane(cv, x0 + 1, y0 + 3, x1 - 1, y1 - 1, seed=x0 + y0, warm_lit=warm)
        cv.vline(mid, y0 + 2, y1 - 1, C("concrete", 5))
        cv.hline(x0 + 1, x1 - 1, (y0 + y1) // 2, C("concrete", 4))
        cv.hline(x0 - 1, x1 + 1, y1 + 1, C("concrete", 6))

    for wx0, wx1 in ((13, 21), (25, 33), (78, 86), (90, 98)):
        gothic_window(wx0, 56, wx1, 76, warm=True)
        gothic_window(wx0, 83, wx1, 104, warm=True)
        gothic_window(wx0, 112, wx1, 129, warm=False)

    # Central Tower Upper Mullioned Windows + Collegiate Royal-Blue Crest (y=55..87)
    gothic_window(43, 56, 52, 76, warm=True)
    gothic_window(59, 56, 68, 76, warm=True)
    # Collegiate Shield Crest (x=51..60, y=79..89 — open book & laurel, zero letters)
    cv.box(51, 79, 60, 87, C("concrete", 6), C("blue", 2))
    cv.hline(52, 59, 88, C("blue", 2))
    cv.hline(54, 57, 89, C("blue", 1))
    cv.rect(53, 81, 58, 84, C("white", 6))
    cv.vline(55, 81, 84, C("blue", 3))
    cv.hline(53, 58, 86, C("yellow", 4))

    # --- Subtle Climbing Green Ivy Vines on Granite Buttresses & Lower Walls ---
    ivy_zones = [
        (9, 72, 16, 134, 101),
        (34, 82, 41, 126, 202),
        (71, 86, 77, 128, 303),
        (96, 76, 103, 134, 404),
    ]
    for ix0, iy0, ix1, iy1, iseed in ivy_zones:
        for y in range(iy0, iy1 + 1):
            prog = (y - iy0) / max(1.0, iy1 - iy0)
            cx = (ix0 + ix1) / 2.0 + math.sin(y * 0.35 + iseed) * 1.8
            spread = 1.1 + 2.4 * prog
            for x in range(ix0, ix1 + 1):
                if abs(x - cx) <= spread and _hnoise(x, y, iseed) > 85:
                    # Avoid covering window glass
                    cur = cv.get(x, y)
                    if cur not in (C("glass", 1), C("glass", 2), C("glass", 3), C("glass", 4), C("glass", 5)):
                        shade = 5 if (x + y) % 5 == 0 else (4 if x < cx else (2 if (x + y) % 2 == 0 else 1))
                        cv.p(x, y, C("foliage", shade))

    # --- Carved Collegiate Stone & Navy Tablet: 한울대학교 (x=29..82, y=92..107) ---
    cv.bevel_box(29, 92, 82, 107, C("concrete", 0), C("navy", 1), C("concrete", 6), C("concrete", 2))
    cv.hline(31, 80, 93, C("yellow", 4))
    cv.text_hangul(
        32,
        94,
        [G_HAN_12, G_UL_12, G_DAE_12, G_HAK_12, G_GYO_12],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # --- Gothic Pointed-Arch Main Entrance & Stone Steps (dx=3 -> x=48..63) ---
    # Multi-order Gothic stone arch surround (x=43..68, y=109..135)
    for ay in range(109, 117):
        hw = 5 + (ay - 109)
        cv.hline(55 - hw - 1, 56 + hw + 1, ay, C("concrete", 0))
        cv.hline(55 - hw, 56 + hw, ay, C("concrete", 5))
        if ay >= 111:
            cv.hline(55 - hw + 2, 56 + hw - 2, ay, C("glass", 3))
    cv.vline(55, 111, 116, C("concrete", 5))
    cv.hline(45, 66, 116, C("concrete", 5))

    # Heavy carved dark-oak collegiate double doors (x=47..64, centered on dx=3 x=48..63)
    cv.box(45, 117, 66, 134, C("concrete", 0), C("concrete", 5))
    cv.box(47, 118, 64, 134, C("darkwood", 0), C("wood", 3))
    cv.vline(55, 118, 134, C("darkwood", 0))
    cv.vline(56, 118, 134, C("wood", 5))
    for py0 in (120, 127):
        cv.box(49, py0, 53, py0 + 5, C("darkwood", 1), C("wood", 4))
        cv.box(58, py0, 62, py0 + 5, C("darkwood", 1), C("wood", 4))
    # Iron hinges & brass ring knockers
    cv.p(53, 126, C("yellow", 5))
    cv.p(58, 126, C("yellow", 5))

    # Broad tiered grey granite entrance steps + cheek walls (x=41..70, y=134..141)
    cv.rect(41, 134, 44, 141, C("concrete", 5))
    cv.rect(67, 134, 70, 141, C("concrete", 3))
    for step_i, sy in enumerate((135, 137, 139, 141)):
        cv.hline(44 - step_i // 2, 67 + step_i // 2, sy - 1, C("concrete", 6))
        cv.hline(44 - step_i // 2, 67 + step_i // 2, sy, C("concrete", 3))

    # Campus antique wrought-iron lamp posts flanking steps
    for lx in (39, 72):
        cv.vline(lx, 122, 136, C("kuro", 1))
        cv.rect(lx - 1, 119, lx + 1, 121, C("yellow", 5))
        cv.p(lx, 118, C("kuro", 1))

    return cv


# ============================================================================
# 6. mc-bld-kr-tower.png (96x208, 6x13 tiles) — 한강타워 (dx=2..3 -> x=32..63)
# ============================================================================

def make_landmark_tower() -> Canvas:
    W, H = 96, 208
    cv = Canvas(W, H)

    # Plaza ground shadow & dark granite forecourt (y=201..207)
    cv.rect(5, 203, 94, 207, C("pavement", 0))
    cv.rect(3, 200, 90, 204, C("pavement", 2))
    cv.hline(4, 89, 200, C("concrete", 5))

    # --- Rooftop Spire & Red Aviation Warning Beacons (y=1..20) ---
    cv.vline(46, 4, 20, C("white", 6))
    cv.vline(47, 4, 20, C("steel", 3))
    cv.rect(45, 14, 48, 20, C("coolwhite", 4))
    cv.vline(48, 14, 20, C("steel", 2))
    # Glowing Red Aviation Beacon at Spire Apex (y=1..4)
    cv.rect(45, 2, 48, 3, C("red", 3))
    cv.hline(46, 47, 1, C("red", 4))
    cv.p(46, 2, C("orange", 5))
    cv.p(47, 2, C("red", 5))

    # --- 3/4 Angled Glass Crown & Recessed Helipad Roof Deck (y=17..58, ~28% height w/ spire) ---
    # Angled chamfered crown fins tapering from x=16..79 (top) out to x=10..85 (shaft)
    for y in range(18, 43):
        t = (y - 18) / 24.0
        lx = int(round(16 - 5 * t))
        rx = int(round(79 + 6 * t))
        cv.p(lx, y, C("steel", 0))
        cv.p(lx + 1, y, C("white", 6))
        cv.p(lx + 2, y, C("coolwhite", 4))
        cv.p(rx - 2, y, C("steel", 3))
        cv.p(rx - 1, y, C("navy", 2))
        cv.p(rx, y, C("navy", 0))
        # Recessed 3/4 rooftop deck inside crown parapet
        for x in range(lx + 3, rx - 2):
            if y < 21:
                cv.p(x, y, C("coolwhite", 5 if y == 18 else 2))
            else:
                cv.p(x, y, C("asphalt", 2 if (x + y) % 4 != 0 else 3))

    # Twin corner Red Aviation Beacons on Crown Parapet
    for bx in (17, 78):
        cv.rect(bx - 1, 16, bx + 1, 18, C("red", 4))
        cv.p(bx, 16, C("orange", 5))

    # Circular Helipad Ring on 3/4 Roof Deck (NO "H" letter! Concentric circle + yellow cross/diamond)
    hcx, hcy = 46, 30
    for dy in range(-7, 8):
        for dx in range(-11, 12):
            ell = (dx / 10.5) ** 2 + (dy / 6.5) ** 2
            if 0.72 <= ell <= 1.05:
                cv.p(hcx + dx, hcy + dy, C("yellow", 4))
            elif ell < 0.72 and (abs(dx) <= 1 and abs(dy) <= 3 or abs(dy) <= 1 and abs(dx) <= 4):
                cv.p(hcx + dx, hcy + dy, C("white", 6))

    # Rooftop BMU crane & chiller pods flanking helipad
    cv.box(20, 25, 29, 34, C("steel", 0), C("steel", 3))
    cv.hline(21, 28, 26, C("coolwhite", 5))
    cv.box(65, 25, 74, 34, C("steel", 0), C("steel", 3))
    cv.hline(66, 73, 26, C("coolwhite", 5))

    # Illuminated Crystal Diagrid Crown Lantern Band (x=10..88, y=42..58)
    cv.rect(10, 42, 84, 58, C("glass", 4))
    cv.rect(85, 43, 89, 58, C("navy", 2))
    cv.hline(10, 84, 42, C("white", 6))
    cv.hline(10, 84, 58, C("coolwhite", 5))
    for y in range(43, 58):
        for x in range(11, 84):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                cv.p(x, y, C("white", 6 if x < 55 else 4))
            else:
                cv.p(x, y, C("glass", 6 if (x + y) % 13 < 4 else (5 if y < 50 else 4)))
    cv.vline(10, 42, 165, C("navy", 0))
    cv.vline(89, 43, 165, C("navy", 0))

    # --- Shimmering Silver-Cyan & Deep-Navy Curtain-Wall Tower Shaft (y=59..164) ---
    # 3/4 Right Return Curtain-Wall Face (x=84..89, y=59..164) for crisp 3D tower volume
    for y in range(59, 165):
        is_spandrel = (y - 59) % 11 in (0, 1)
        for x in range(84, 89):
            if x == 89:
                cv.p(x, y, C("navy", 0))
            elif x == 84:
                cv.p(x, y, C("coolwhite", 3))
            elif is_spandrel:
                cv.p(x, y, C("navy", 0))
            else:
                cv.p(x, y, C("navy", 1 if (x + y) % 7 != 0 else 2))

    # Helper to render curtain-wall office zone
    def draw_curtain_shaft(y0: int, y1: int, seed_base: int) -> None:
        mullions = {11, 20, 29, 38, 47, 56, 65, 74, 83}
        chamfer_cols = {11, 12, 82, 83}
        for y in range(y0, y1 + 1):
            local_y = (y - y0) % 10
            floor_idx = (y - y0) // 10
            for x in range(11, 84):
                if x in chamfer_cols:
                    cv.p(x, y, C("coolwhite", 5 if x < 40 else 3))
                elif x in mullions:
                    cv.p(x, y, C("coolwhite", 4 if local_y > 1 else 2))
                elif local_y == 0:
                    cv.p(x, y, C("navy", 0))
                elif local_y == 1:
                    cv.p(x, y, C("steel", 2))
                else:
                    # Shimmering diagonal sky specular bands + deep-navy & silver-cyan glass
                    diag = (x + y * 2) % 29
                    bay = (x - 11) // 9
                    lit_office = (_hnoise(bay, floor_idx, seed_base) > 185) and local_y in (3, 4)
                    if diag in (3, 4, 5):
                        c = C("glass", 6)
                    elif diag in (6, 7, 8):
                        c = C("glass", 5)
                    elif lit_office and (x % 3 != 0):
                        c = C("yellow", 5 if local_y == 3 else 4)
                    elif diag in (16, 17, 18):
                        c = C("blue", 4)
                    elif local_y <= 4:
                        c = C("navy", 2 if (bay + floor_idx) % 2 == 0 else 1)
                    elif local_y <= 7:
                        c = C("glass", 2 if bay % 2 == 0 else 3)
                    else:
                        c = C("blue", 3)
                    cv.p(x, y, c)

    # Upper curtain-wall floors (y=59..102)
    draw_curtain_shaft(59, 102, seed_base=11)

    # --- Architectural Double-Height Sky-Lobby & Sky-Garden Band (y=103..120) ---
    cv.rect(10, 103, 84, 120, C("navy", 0))
    cv.hline(10, 88, 103, C("white", 6))
    cv.hline(10, 88, 104, C("coolwhite", 3))
    cv.hline(10, 88, 119, C("coolwhite", 4))
    cv.hline(10, 88, 120, C("navy", 0))
    # Warm glowing sky-lobby atrium + indoor sky-garden greenery + steel X-bracing
    for y in range(105, 119):
        for x in range(12, 83):
            if y in (106, 107) and (x % 6 in (1, 2, 3)):
                cv.p(x, y, C("yellow", 5))
            elif y >= 115 and (x % 9 in (2, 3, 4, 5)):
                cv.p(x, y, C("foliage", 4 if y == 115 else 2))
            else:
                cv.p(x, y, C("glass", 4 if y < 112 else 3))
    for vx in range(16, 78, 14):
        cv.line(vx, 105, vx + 10, 118, C("coolwhite", 5))
        cv.line(vx + 10, 105, vx, 118, C("steel", 3))

    # Lower curtain-wall floors (y=121..163)
    draw_curtain_shaft(121, 163, seed_base=29)

    # --- Stepped Granite Podium, Hangul Signband & Revolving-Door Entrance (y=164..206) ---
    # 3/4 Podium Terrace Roof Ledge (x=4..91, y=164..170)
    cv.box(4, 164, 89, 202, C("concrete", 0), C("concrete", 4))
    cv.rect(89, 166, 92, 203, C("concrete", 1))
    cv.vline(92, 167, 203, C("concrete", 0))
    cv.hline(5, 88, 165, C("white", 6))
    cv.rect(6, 166, 87, 169, C("concrete", 5))
    # Podium terrace greenery strips flanking tower base
    for gx0, gx1 in ((7, 24), (69, 86)):
        cv.hline(gx0, gx1, 167, C("foliage", 4))
        cv.hline(gx0, gx1, 168, C("foliage", 2))
    cv.hline(4, 89, 170, C("concrete", 2))

    # Polished light-granite podium ashlar wall (y=171..201)
    draw_ashlar_wall(cv, 5, 171, 88, 201, "concrete", base_idx=5, course_h=6, block_w=11, seed=88)

    # Monumental Navy & Brushed-Steel Sign Fascia: 한강타워 (x=14..81, y=171..184)
    cv.box(14, 171, 81, 184, C("navy", 0), C("navy", 1))
    cv.hline(15, 80, 172, C("coolwhite", 5))
    cv.hline(15, 80, 183, C("blue", 4))

    # Geometric Twin-Prism Skyscraper Emblem (x=18..26, y=173..182 — zero letters)
    cv.rect(18, 175, 21, 182, C("blue", 4))
    cv.vline(18, 175, 182, C("white", 6))
    cv.rect(22, 173, 25, 182, C("glass", 5))
    cv.vline(22, 173, 182, C("white", 6))

    # Crisp Hangul Sign: 한강타워 (x=30..75, y=172..182)
    cv.text_hangul(
        30,
        172,
        [G_HAN_11, G_GANG_11, G_TA_11, G_WEO_11],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # Flanking Lobby Curtain Windows & Plaza Shrubs (left x=8..28, right x=67..86)
    for wx0, wx1 in ((8, 27), (67, 86)):
        cv.box(wx0, 186, wx1, 199, C("steel", 0))
        draw_glass_pane(cv, wx0 + 1, 187, wx1 - 1, 198, seed=wx0, warm_lit=True)
        cv.vline((wx0 + wx1) // 2, 187, 198, C("coolwhite", 4))
    draw_shrub_planter(cv, 6, 195, w=7, pot_ramp="concrete")
    draw_shrub_planter(cv, 81, 195, w=7, pot_ramp="concrete")

    # Grand Revolving-Door Entrance (dx=2..3 -> x=32..63, y=185..205)
    # Cantilevered stainless-steel & glass canopy (x=29..66, y=185..189)
    cv.bevel_box(29, 185, 66, 188, C("steel", 0), C("coolwhite", 4), C("white", 6), C("steel", 2))
    cv.hline(30, 65, 189, C("navy", 0))
    for lx in (34, 43, 52, 61):
        cv.hline(lx, lx + 1, 188, C("yellow", 5))

    # Portal frame spanning dx=2..3 (x=32..63): VIP side pass-doors + central circular revolving drum
    cv.box(32, 190, 63, 202, C("steel", 0), C("steel", 2))
    # VIP swing pass-doors on left (x=33..39) & right (x=56..62)
    for sx0, sx1 in ((33, 39), (56, 62)):
        cv.box(sx0, 191, sx1, 201, C("steel", 1))
        draw_glass_pane(cv, sx0 + 1, 192, sx1 - 1, 200, seed=sx0, warm_lit=True)
        cv.p(sx1 - 2 if sx0 == 33 else sx0 + 2, 196, C("yellow", 4))

    # Central Curved Glass Revolving-Door Drum (x=40..55, y=190..202)
    cv.box(40, 190, 55, 202, C("steel", 0), C("glass", 2))
    cv.hline(41, 54, 190, C("white", 6))
    cv.hline(41, 54, 191, C("coolwhite", 4))
    for y in range(192, 202):
        for x in range(41, 55):
            dist_c = abs(x - 47.5)
            if dist_c < 1.0:
                # Central rotating stainless shaft
                cv.p(x, y, C("white", 6))
            elif abs(dist_c - 3.5) < 0.9:
                # Angled revolving glass wings
                cv.p(x, y, C("glass", 6 if y < 197 else 5))
            elif dist_c > 5.8:
                # Curved outer drum bezel specular
                cv.p(x, y, C("coolwhite", 4 if x < 48 else 2))
            else:
                cv.p(x, y, C("glass", 3 if (x + y) % 3 == 0 else 2))
    # Brass push bars across revolving wings
    cv.hline(43, 52, 197, C("yellow", 4))

    # Broad dark-granite entrance steps (x=31..64, y=202..206)
    cv.rect(31, 202, 64, 205, C("concrete", 5))
    cv.hline(31, 64, 202, C("white", 6))
    cv.hline(31, 64, 204, C("concrete", 3))
    draw_tactile_strip(cv, 33, 62, 205)

    return cv


# ============================================================================
# Batch Generation & Strict Palette / Binary-Alpha / Pure-Black Verification
# ============================================================================

BUILDERS = [
    ("mc-bld-kr-subway.png", make_subway_station),
    ("mc-bld-kr-terminal.png", make_bus_terminal),
    ("mc-bld-kr-dept.png", make_dept_store),
    ("mc-bld-kr-ktx.png", make_ktx_station),
    ("mc-bld-kr-univ.png", make_university_hall),
    ("mc-bld-kr-tower.png", make_landmark_tower),
]


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    passed = 0
    for filename, fn in BUILDERS:
        out_path = OUT_DIR / filename
        cv = fn()
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        if rep.ok:
            passed += 1
        print(
            f"[{status}] {filename:24s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha={rep.pixel_sha256[:12]}"
        )
    print(f"Summary: {passed}/{len(BUILDERS)} PASS")
    return 0 if passed == len(BUILDERS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
