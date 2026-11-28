#!/usr/bin/env python3
"""OGv2 Phase 3 Worker P3-02 — Korean University Landmark Buildings (Pure 1-Pass).

Generates 6 1x 3/4 top-down pixel-art PNGs strictly locked to `palettes/fable-city.json`:
  1. mc-ogv2-bld-kr-engineering.png    (144x144, 9x9)  — Engineering & Research Hall (공학관, dx=4)
  2. mc-ogv2-bld-kr-law-humanities.png (144x144, 9x9)  — Ivy-Clad Gothic Humanities Hall (인문관, dx=4)
  3. mc-ogv2-bld-kr-student-plaza.png  (128x128, 8x8)  — Terraced Student Union & Cafeteria (학생회관, dx=3..4)
  4. mc-ogv2-bld-kr-central-lib.png    (160x144, 10x9) — Grand University Central Library (중앙도서관, dx=4..5)
  5. mc-ogv2-bld-kr-indoor-arena.png   (144x112, 9x7)  — Indoor Gymnasium & Aquatics Center (체육관, dx=4)
  6. mc-ogv2-bld-kr-dorm-tower.png     (112x160, 7x10) — Modern Residence Hall / Dormitory (생활관, dx=3)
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
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"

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
            for dy, row_str in enumerate(rows):
                for dx, ch in enumerate(row_str):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, row_str in enumerate(rows):
            for dx, ch in enumerate(row_str):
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
# Crisp Pixel Hangul Syllable Library (Zero English / Latin Characters)
# ============================================================================

G_GONG = [
    ".######.",
    "......#.",
    "......#.",
    "...##...",
    "...##...",
    "########",
    "........",
    "..####..",
    ".#....#.",
    ".#....#.",
    "..####..",
]

G_HAK = [
    "..#....#.",
    "#####..#.",
    ".###...#.",
    "#...#..##",
    ".###...#.",
    ".......#.",
    ".........",
    ".#######.",
    ".......#.",
    ".......#.",
    ".......#.",
]

G_GWAN = [
    ".#####..#.",
    ".....#..#.",
    ".....#..#.",
    "...#....##",
    ".######.#.",
    "........#.",
    "........#.",
    ".#........",
    ".#........",
    ".#........",
    ".########.",
]

G_IN = [
    "..###...#",
    ".#...#..#",
    ".#...#..#",
    ".#...#..#",
    "..###...#",
    "........#",
    ".........",
    ".#.......",
    ".#.......",
    ".#.......",
    ".#######.",
]

G_MUN = [
    ".#######.",
    ".#.....#.",
    ".#.....#.",
    ".#######.",
    ".........",
    "#########",
    "....#....",
    "....#....",
    ".#.......",
    ".#.......",
    ".#######.",
]

G_SAENG = [
    "..#...#.#",
    "..#...#.#",
    ".#.#..###",
    ".#.#..#.#",
    "#...#.#.#",
    "......#.#",
    ".........",
    "..#####..",
    ".#.....#.",
    ".#.....#.",
    "..#####..",
]

G_HOE = [
    "...#....#",
    ".#####..#",
    "..###...#",
    ".#...#..#",
    "..###...#",
    "........#",
    "...#....#",
    "#######.#",
    "........#",
    "........#",
    "........#",
]

G_JUNG = [
    ".#######.",
    "...###...",
    ".##...##.",
    ".........",
    "#########",
    "....#....",
    ".........",
    "..#####..",
    ".#.....#.",
    ".#.....#.",
    "..#####..",
]

G_ANG = [
    "..###..#.",
    ".#...#.#.",
    ".#...#.##",
    ".#...#.#.",
    "..###..#.",
    ".......#.",
    ".........",
    "..#####..",
    ".#.....#.",
    ".#.....#.",
    "..#####..",
]

G_DO = [
    "........",
    ".######.",
    ".#......",
    ".#......",
    ".#......",
    ".######.",
    "........",
    "...##...",
    "...##...",
    "########",
    "........",
]

G_SEO = [
    "..#.....#",
    "..#.....#",
    "..#.....#",
    ".#.#..###",
    ".#.#....#",
    "#...#...#",
    "#...#...#",
    "........#",
    "........#",
    "........#",
    ".........",
]

G_CHE = [
    "..##...#.#",
    "#####..#.#",
    "..#....#.#",
    ".#.#.###.#",
    ".#.#...#.#",
    "#...#..#.#",
    "#...#..#.#",
    ".......#.#",
    ".......#.#",
    ".......#.#",
    "..........",
]

G_YUK = [
    "..#####..",
    ".#.....#.",
    "..#####..",
    ".........",
    "#########",
    "..#...#..",
    "..#...#..",
    ".........",
    ".#######.",
    ".......#.",
    ".......#.",
]

G_SAENG_12 = G_SAENG + ["........."]
G_GWAN_12 = G_GWAN + [".........."]
G_HWAL_12 = [
    "...#....#.",
    ".#####..#.",
    ".#...#..##",
    "..###...#.",
    "...#....#.",
    "#######.#.",
    "..........",
    ".#######..",
    ".......#..",
    ".#######..",
    ".#........",
    ".#######..",
]


# ============================================================================
# Shared Architectural Texture & Detail Helpers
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


def draw_brick_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "brick",
    base_idx: int = 4,
    seed: int = 7,
) -> None:
    for y in range(y0, y1 + 1):
        cy = (y - y0) // 3
        is_mortar_h = ((y - y0) % 3 == 2)
        stag = 3 if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if is_mortar_h:
                cv.p(x, y, C("concrete", 4) if ramp == "brick" else C(ramp, max(1, base_idx - 2)))
            elif (x - x0 + stag) % 6 == 0:
                cv.p(x, y, C(ramp, max(1, base_idx - 2)))
            else:
                n = _hnoise(x // 2, cy, seed)
                delta = 1 if n > 195 else (-1 if n < 55 else 0)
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
            if diag % 12 in (2, 3):
                c = C("glass", 5)
            elif diag % 12 == 4:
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


def draw_shrub_planter(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int = 10,
    pot_ramp: str = "concrete",
) -> None:
    py0 = y0 + 5
    cv.box(x0, py0, x0 + w - 1, py0 + 3, C(pot_ramp, 0), C(pot_ramp, 3))
    cv.hline(x0 + 1, x0 + w - 2, py0 + 1, C(pot_ramp, 5))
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


# ============================================================================
# 1. mc-ogv2-bld-kr-engineering.png (144x144, 9x9 tiles) — 공학관 (dx=4)
# ============================================================================

def make_engineering_hall() -> Canvas:
    W, H = 144, 144
    cv = Canvas(W, H)

    # Campus ground shadow & dark granite forecourt apron (y=137..143)
    cv.rect(7, 139, 141, 143, C("pavement", 0))
    cv.rect(4, 136, 138, 140, C("pavement", 3))
    cv.hline(5, 137, 136, C("concrete", 5))

    # Subtle 3/4 right return structural frame (x=136..139, y=12..139)
    cv.rect(136, 12, 139, 139, C("steel", 1))
    cv.vline(139, 13, 139, C("steel", 0))
    for fy in (44, 64, 83, 102, 118):
        cv.hline(136, 138, fy, C("steel", 0))

    # --- 3/4 High-Tech Roof Plane (y=8..44 -> 37px = 25.7% of height) ---
    cv.bevel_box(4, 9, 136, 43, C("steel", 0), C("asphalt", 2), C("coolwhite", 5), C("steel", 2))
    cv.rect(8, 13, 132, 39, C("asphalt", 3))
    # Roof membrane grid & perimeter safety walkway
    for gy in range(17, 39, 6):
        cv.hline(9, 131, gy, C("asphalt", 2))
    for gx in range(16, 130, 14):
        cv.vline(gx, 13, 39, C("asphalt", 2))
    cv.box(7, 12, 133, 40, C("steel", 4))

    # Central elevated cleanroom penthouse spine (x=50..92, y=7..24)
    cv.bevel_box(50, 7, 92, 24, C("steel", 0), C("coolwhite", 3), C("white", 6), C("steel", 2))
    for lx in range(54, 89, 5):
        cv.rect(lx, 11, lx + 2, 20, C("steel", 1))
        cv.hline(lx, lx + 2, 11, C("coolwhite", 5))

    # Research telemetry antenna mast & microwave dish (x=67..76, y=1..14)
    cv.vline(71, 2, 13, C("coolwhite", 5))
    cv.vline(72, 2, 13, C("steel", 2))
    cv.hline(68, 75, 5, C("steel", 4))
    cv.hline(69, 74, 8, C("steel", 3))
    cv.p(71, 1, C("red", 4))
    cv.p(72, 1, C("orange", 5))
    # Parabolic dish on mast
    cv.box(74, 4, 78, 8, C("steel", 1), C("white", 6))
    cv.p(76, 6, C("blue", 4))

    # Left Roof Deck: Twin Cleanroom Scrubber & Exhaust Fan Units (x=11..46, y=14..37)
    # Stainless exhaust duct manifold connecting fans to central spine
    cv.rect(20, 15, 50, 19, C("coolwhite", 4))
    cv.hline(20, 50, 15, C("white", 6))
    cv.hline(20, 50, 19, C("steel", 2))
    for fx0 in (12, 29):
        cv.bevel_box(fx0, 20, fx0 + 14, 36, C("steel", 0), C("steel", 4), C("coolwhite", 5), C("steel", 2))
        cx, cy = fx0 + 7, 28
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if d2 <= 26:
                    if d2 >= 18:
                        cv.p(cx + dx, cy + dy, C("coolwhite", 5))
                    elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                        cv.p(cx + dx, cy + dy, C("steel", 3))
                    else:
                        cv.p(cx + dx, cy + dy, C("kuro", 1))
        cv.p(cx, cy, C("teal", 4))
        cv.p(fx0 + 2, 22, C("green", 4))

    # Right Roof Deck: 2-Row Tilted Photovoltaic Solar Array (x=95..130, y=14..37)
    for py0 in (14, 26):
        for px0 in (96, 108, 120):
            cv.box(px0, py0, px0 + 10, py0 + 9, C("coolwhite", 5), C("navy", 2))
            for sy in range(py0 + 1, py0 + 9):
                c = C("blue", 3 if (sy - py0) < 4 else 2)
                cv.hline(px0 + 1, px0 + 9, sy, c)
            cv.vline(px0 + 5, py0 + 1, py0 + 8, C("coolwhite", 4))
            cv.hline(px0 + 1, px0 + 9, py0 + 4, C("glass", 5))
            cv.hline(px0, px0 + 10, py0 + 9, C("steel", 1))

    # Front 3/4 Roof Cornice Overhang & Soffit Shadow (y=41..45)
    cv.hline(4, 136, 41, C("white", 6))
    cv.hline(4, 136, 42, C("coolwhite", 4))
    cv.hline(4, 136, 43, C("blue", 3))
    cv.hline(4, 136, 44, C("steel", 0))
    cv.hline(5, 135, 45, C("navy", 0))

    # --- 4-Story Silver-Grey Aluminum Fin & Blue Curtain-Wall Facade (y=46..136) ---
    cv.rect(5, 46, 135, 135, C("coolwhite", 3))
    cv.vline(4, 44, 136, C("steel", 0))
    cv.vline(136, 44, 136, C("steel", 0))

    # Stories: 4F (47..63), 3F (65..81), 2F (83..99), 1F (102..135)
    floor_bands = ((47, 62, 0), (65, 80, 1), (83, 98, 2))
    # Left Wing (x=8..47) & Right Wing (x=93..132) + Central Lab Atrium (x=51..89)
    for fy0, fy1, f_idx in floor_bands:
        # Brushed aluminum spandrel beams between floors
        cv.rect(5, fy1 + 1, 135, fy1 + 2, C("coolwhite", 4))
        cv.hline(5, 135, fy1 + 1, C("white", 6))
        cv.hline(5, 135, fy1 + 2, C("steel", 2))

        for wx0, wx1 in ((8, 47), (51, 89), (93, 132)):
            if f_idx == 2 and wx0 == 51:
                # 2F center holds Emblem & Signband area
                continue
            cv.box(wx0, fy0, wx1, fy1, C("navy", 0))
            draw_glass_pane(cv, wx0 + 1, fy0 + 1, wx1 - 1, fy1 - 1, seed=wx0 + fy0, warm_lit=True)
            # Cleanroom cyan LED bench highlights in select lab bays
            if (f_idx + wx0) % 2 == 1:
                for lx in range(wx0 + 3, wx1 - 3, 8):
                    cv.hline(lx, lx + 3, fy1 - 3, C("teal", 4))
            # Rhythmic vertical silver-grey aluminum sun-shading fins
            for fin_x in range(wx0 + 6, wx1 - 2, 7):
                cv.vline(fin_x, fy0 - 1, fy1 + 1, C("white", 6))
                cv.vline(fin_x + 1, fy0 - 1, fy1 + 1, C("steel", 3))

    # Structural silver-grey vertical feature pilasters framing central atrium (x=48..50, x=90..92)
    for px0 in (5, 48, 90, 133):
        cv.rect(px0, 46, px0 + 2, 135, C("coolwhite", 4))
        cv.vline(px0, 46, 135, C("white", 6))
        cv.vline(px0 + 2, 46, 135, C("steel", 2))

    # --- Precision Gear & Microchip Circuit Emblem (x=51..89, y=82..95) ---
    cv.bevel_box(51, 82, 89, 95, C("navy", 0), C("navy", 1), C("coolwhite", 4), C("blue", 2))
    # Circuit trace lines extending horizontally from central gear
    for ty in (86, 89, 92):
        cv.hline(54, 63, ty, C("teal", 4) if ty == 89 else C("blue", 4))
        cv.hline(77, 86, ty, C("teal", 4) if ty == 89 else C("blue", 4))
    for nx, ny in ((54, 86), (57, 92), (83, 86), (86, 92)):
        cv.p(nx, ny, C("yellow", 5))
    # Central 8-tooth precision gear wheel (cx=70, cy=88)
    gcx, gcy = 70, 88
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            is_tooth = (abs(dx) <= 1 and abs(dy) == 5) or (abs(dy) <= 1 and abs(dx) == 5) or (abs(dx) == 4 and abs(dy) == 4)
            if is_tooth or (9 <= d2 <= 20):
                cv.p(gcx + dx, gcy + dy, C("white", 6) if dx + dy <= 0 else C("coolwhite", 3))
            elif d2 < 9:
                cv.p(gcx + dx, gcy + dy, C("teal", 3))
    cv.p(gcx, gcy, C("yellow", 5))

    # --- Hangul Signband: 공학관 (x=45..96, y=96..110) ---
    cv.bevel_box(45, 96, 96, 110, C("navy", 0), C("blue", 1), C("coolwhite", 5), C("navy", 0))
    cv.hline(47, 94, 109, C("teal", 4))
    # Width: 8 + 2 + 9 + 2 + 10 = 31px -> x=55..85
    cv.text_hangul(55, 98, [G_GONG, G_HAK, G_GWAN], C("white", 6), C("navy", 0), gap=2)

    # --- Ground-Floor Research Bays & Central Automatic Doors at dx=4 (x=64..79) ---
    draw_ashlar_wall(cv, 8, 102, 47, 135, "coolwhite", base_idx=3, course_h=6, block_w=10, seed=31)
    draw_ashlar_wall(cv, 93, 102, 132, 135, "coolwhite", base_idx=3, course_h=6, block_w=10, seed=37)
    for wx0, wx1 in ((11, 27), (30, 45), (95, 110), (113, 129)):
        cv.box(wx0, 107, wx1, 127, C("steel", 0))
        draw_glass_pane(cv, wx0 + 1, 108, wx1 - 1, 126, seed=wx0, warm_lit=True)
        cv.vline((wx0 + wx1) // 2, 108, 126, C("coolwhite", 4))
        cv.hline(wx0, wx1, 128, C("white", 6))

    # Cantilevered stainless-and-glass canopy over entrance (x=51..90, y=111..115)
    cv.bevel_box(51, 111, 90, 115, C("steel", 0), C("coolwhite", 4), C("white", 6), C("steel", 2))
    for lx in (56, 65, 76, 85):
        cv.hline(lx, lx + 1, 115, C("yellow", 5))

    # Entrance vestibule spanning x=54..87 with bi-parting automatic doors at dx=4 (x=64..79)
    cv.box(54, 116, 87, 136, C("steel", 0), C("steel", 2))
    # Side glass sidelights (x=55..62, x=81..86)
    draw_glass_pane(cv, 55, 118, 62, 135, seed=55, warm_lit=True)
    draw_glass_pane(cv, 81, 118, 86, 135, seed=81, warm_lit=True)
    # Central Automatic Doors strictly at dx=4 (x=64..79)
    cv.box(63, 116, 80, 136, C("coolwhite", 5), C("navy", 1))
    cv.rect(65, 117, 78, 119, C("navy", 0))
    cv.hline(69, 74, 118, C("teal", 4))  # Motion sensor bar
    draw_glass_pane(cv, 64, 120, 71, 135, seed=64, warm_lit=True)
    draw_glass_pane(cv, 72, 120, 79, 135, seed=72, warm_lit=True)
    cv.vline(71, 120, 135, C("white", 6))
    cv.vline(72, 120, 135, C("steel", 1))
    cv.hline(64, 79, 128, C("blue", 4))
    cv.hline(64, 79, 129, C("coolwhite", 5))

    # Granite entrance steps & tactile strip (x=56..85, y=136..141) + flanking planters
    cv.rect(56, 136, 85, 140, C("coolwhite", 4))
    cv.hline(56, 85, 136, C("white", 6))
    cv.hline(56, 85, 138, C("concrete", 4))
    draw_tactile_strip(cv, 60, 81, 139)
    draw_shrub_planter(cv, 42, 129, w=10, pot_ramp="concrete")
    draw_shrub_planter(cv, 90, 129, w=10, pot_ramp="concrete")

    return cv


# ============================================================================
# 2. mc-ogv2-bld-kr-law-humanities.png (144x144, 9x9 tiles) — 인문관 (dx=4)
# ============================================================================

def make_humanities_hall() -> Canvas:
    W, H = 144, 144
    cv = Canvas(W, H)

    # Campus flagstone forecourt & drop shadow (y=137..143)
    cv.rect(7, 139, 141, 143, C("pavement", 0))
    cv.rect(4, 136, 138, 140, C("flagstone", 4))
    cv.hline(5, 137, 136, C("flagstone", 5))

    # Subtle 3/4 granite right return edge (x=136..139, y=16..139)
    cv.rect(136, 16, 139, 139, C("concrete", 1))
    cv.vline(139, 17, 139, C("concrete", 0))

    # --- 3/4 Dark-Slate Pitched Roof with Gable Dormers (y=6..45 -> 40px = 27.8% of H) ---
    # Stepped Gothic stone end-gable parapets (left x=5..9, right x=132..136)
    for gx0 in (5, 132):
        cv.box(gx0, 9, gx0 + 4, 46, C("concrete", 0), C("concrete", 4))
        cv.hline(gx0 + 1, gx0 + 3, 8, C("concrete", 6))
        cv.p(gx0 + 2, 6, C("concrete", 6))
        cv.p(gx0 + 2, 7, C("concrete", 5))

    # Main 3/4 dark-slate pitched roof slope (x=10..131, y=11..43)
    cv.hline(10, 131, 11, C("kawara", 0))
    cv.hline(10, 131, 12, C("kawara", 6))
    cv.hline(10, 131, 13, C("kawara", 4))
    for y in range(14, 43):
        row_idx = (y - 14) // 3
        is_lip = (y - 14) % 3 == 2
        stag = 3 if row_idx % 2 == 1 else 0
        base = 2 if y < 23 else (3 if y < 33 else 4)
        for x in range(10, 132):
            if is_lip:
                cv.p(x, y, C("kawara", 1))
            elif (x + stag) % 6 == 0:
                cv.p(x, y, C("kawara", max(1, base - 1)))
            else:
                n = _hnoise(x // 3, row_idx, 73)
                cv.p(x, y, C("kawara", base + (1 if n > 190 else 0)))

    # 4 Gothic Stone Gable Dormers on the Wing Roofs (x=22, 39, 102, 119)
    for dcx in (22, 39, 102, 119):
        cv.p(dcx, 18, C("concrete", 6))
        for dy in range(6):
            cv.hline(dcx - dy, dcx + dy, 19 + dy, C("concrete", 5))
            cv.p(dcx - dy - 1, 19 + dy, C("concrete", 0))
            cv.p(dcx + dy + 1, 19 + dy, C("concrete", 0))
        cv.box(dcx - 4, 25, dcx + 4, 36, C("concrete", 0), C("concrete", 4))
        cv.rect(dcx - 2, 27, dcx + 2, 34, C("glass", 1))
        cv.vline(dcx, 27, 34, C("concrete", 5))
        cv.hline(dcx - 4, dcx + 4, 36, C("concrete", 6))

    # Crenelated stone eave battlement along wings (y=42..46)
    cv.rect(5, 43, 136, 46, C("concrete", 4))
    for mx in range(11, 131, 6):
        cv.box(mx, 40, mx + 3, 43, C("concrete", 0), C("concrete", 5))
        cv.hline(mx + 1, mx + 2, 41, C("concrete", 6))
    cv.hline(5, 136, 46, C("concrete", 1))

    # --- Grey Granite Ashlar Masonry Body (x=5..135, y=47..136) ---
    draw_ashlar_wall(cv, 5, 47, 135, 135, "concrete", base_idx=4, course_h=5, block_w=9, seed=81)
    cv.vline(5, 47, 136, C("concrete", 0))
    cv.vline(135, 47, 136, C("concrete", 0))

    # --- Central Collegiate Gothic Gable Pavilion & Pinnacles (x=51..90, y=5..136) ---
    draw_ashlar_wall(cv, 52, 22, 89, 135, "concrete", base_idx=4, course_h=5, block_w=8, seed=95)
    # Steep central Gothic stone gable pediment (y=6..22)
    for dy in range(16):
        hw = 3 + int(dy * 1.1)
        gy = 7 + dy
        cv.hline(70 - hw - 1, 71 + hw + 1, gy, C("concrete", 0))
        cv.hline(70 - hw, 71 + hw, gy, C("concrete", 5 if dy < 4 else 4))
        cv.p(70 - hw, gy, C("concrete", 6))
    # Twin octagonal Gothic corner turret pinnacles (x=50..54, x=87..91)
    for tx0 in (50, 87):
        cv.box(tx0, 8, tx0 + 4, 136, C("concrete", 0), C("concrete", 5))
        cv.vline(tx0 + 1, 9, 135, C("concrete", 6))
        cv.hline(tx0 + 1, tx0 + 3, 6, C("concrete", 6))
        cv.hline(tx0 + 1, tx0 + 3, 7, C("concrete", 5))
        cv.p(tx0 + 2, 5, C("white", 6))

    # Gothic rose/quatrefoil tracery window in central gable apex (cx=70, cy=18)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 18:
                if d2 >= 11:
                    cv.p(70 + dx, 18 + dy, C("concrete", 6))
                elif dx == 0 or dy == 0:
                    cv.p(70 + dx, 18 + dy, C("concrete", 5))
                else:
                    cv.p(70 + dx, 18 + dy, C("glass", 3))

    # Stepped Gothic stone buttresses on outer wings
    for bx in (6, 29, 109, 131):
        cv.rect(bx, 47, bx + 3, 135, C("concrete", 5))
        cv.vline(bx + 1, 48, 134, C("concrete", 6))
        cv.vline(bx + 3, 48, 134, C("concrete", 2))
        for sy in (75, 105):
            cv.hline(bx, bx + 4, sy, C("concrete", 6))
            cv.hline(bx, bx + 4, sy + 1, C("concrete", 1))

    # --- Pointed Gothic Mullioned Windows ---
    def gothic_window(x0: int, y0: int, x1: int, y1: int, warm: bool = True) -> None:
        mid = (x0 + x1) // 2
        cv.hline(mid - 1, mid + 1, y0, C("concrete", 6))
        cv.hline(x0 + 1, x1 - 1, y0 + 1, C("concrete", 0))
        cv.box(x0, y0 + 2, x1, y1, C("concrete", 0), C("glass", 1))
        draw_glass_pane(cv, x0 + 1, y0 + 3, x1 - 1, y1 - 1, seed=x0 * 3 + y0, warm_lit=warm)
        cv.vline(mid, y0 + 2, y1 - 1, C("concrete", 5))
        cv.hline(x0 + 1, x1 - 1, (y0 + y1) // 2, C("concrete", 4))
        cv.hline(x0 - 1, x1 + 1, y1 + 1, C("concrete", 6))

    for wx0, wx1 in ((13, 23), (36, 46), (95, 105), (118, 128)):
        gothic_window(wx0, 52, wx1, 72, warm=True)
        gothic_window(wx0, 80, wx1, 100, warm=True)
        gothic_window(wx0, 109, wx1, 128, warm=False)

    # Central pavilion upper & mid pointed Gothic windows + carved open-book crest
    gothic_window(57, 29, 67, 49, warm=True)
    gothic_window(74, 29, 84, 49, warm=True)
    gothic_window(57, 56, 67, 77, warm=True)
    gothic_window(74, 56, 84, 77, warm=True)

    # Carved Collegiate Stone Shield Crest (x=66..75, y=80..90 — open book, zero letters)
    cv.bevel_box(66, 80, 75, 89, C("concrete", 1), C("stone", 3), C("concrete", 6), C("stone", 1))
    cv.hline(68, 73, 90, C("concrete", 5))
    cv.rect(68, 82, 73, 86, C("cream", 6))
    cv.vline(70, 82, 86, C("stone", 2))
    cv.hline(68, 73, 87, C("yellow", 4))

    # --- Lush Green Climbing Ivy Vines Draped Across Granite Masonry ---
    glass_set = {C("glass", i) for i in range(7)} | {C("yellow", 5), C("cream", 5)}
    ivy_patches = [
        (8, 49, 20, 134, 11),
        (24, 56, 36, 134, 23),
        (46, 48, 56, 124, 37),
        (85, 48, 95, 126, 49),
        (104, 54, 117, 134, 61),
        (124, 50, 134, 134, 79),
    ]
    for ix0, iy0, ix1, iy1, iseed in ivy_patches:
        for y in range(iy0, iy1 + 1):
            prog = (y - iy0) / max(1.0, iy1 - iy0)
            cx = (ix0 + ix1) / 2.0 + math.sin(y * 0.28 + iseed) * 2.4
            spread = 1.6 + 3.8 * prog
            for x in range(ix0, ix1 + 1):
                if abs(x - cx) <= spread and _hnoise(x, y, iseed) > 62:
                    if cv.get(x, y) not in glass_set:
                        # Top-left sunlit ivy leaves vs deep foliage shadow
                        rel = (x - cx) + ((y % 4) - 1.5) * 0.6
                        if rel < -1.0 and (x + y) % 3 == 0:
                            c = C("foliage", 5)
                        elif rel < 0.4:
                            c = C("foliage", 4 if (x + y) % 2 == 0 else 3)
                        elif (x + y) % 5 == 0:
                            c = C("moss", 3)
                        else:
                            c = C("foliage", 2 if (x + y) % 2 == 0 else 1)
                        cv.p(x, y, c)

    # --- Carved Stone Lintel: 인문관 (x=49..92, y=93..107) ---
    cv.bevel_box(49, 93, 92, 107, C("concrete", 0), C("stone", 1), C("concrete", 6), C("concrete", 2))
    cv.hline(51, 90, 94, C("cream", 4))
    # Width: 9 + 2 + 9 + 2 + 10 = 32px -> x=55..86
    cv.text_hangul(55, 95, [G_IN, G_MUN, G_GWAN], C("cream", 6), C("ink", 0), gap=2)

    # --- Pointed Gothic Archway & Double Oak Doors at dx=4 (x=64..79) ---
    for ay in range(109, 118):
        hw = 5 + (ay - 109)
        cv.hline(71 - hw - 1, 72 + hw + 1, ay, C("concrete", 0))
        cv.hline(71 - hw, 72 + hw, ay, C("concrete", 5))
        if ay >= 111:
            cv.hline(71 - hw + 2, 72 + hw - 2, ay, C("glass", 2))
    cv.vline(71, 111, 117, C("concrete", 5))
    cv.hline(60, 83, 117, C("concrete", 6))

    # Heavy Arched Double Oak Doors strictly centered on dx=4 (x=64..79, y=118..135)
    cv.box(61, 118, 82, 135, C("concrete", 0), C("concrete", 5))
    cv.box(64, 118, 79, 135, C("darkwood", 0), C("wood", 3))
    cv.vline(71, 118, 135, C("darkwood", 0))
    cv.vline(72, 118, 135, C("wood", 5))
    for py0 in (120, 128):
        cv.box(66, py0, 69, py0 + 5, C("darkwood", 1), C("wood", 4))
        cv.box(74, py0, 77, py0 + 5, C("darkwood", 1), C("wood", 4))
    # Wrought-iron strap hinges & brass knockers
    for hy in (121, 131):
        cv.hline(65, 68, hy, C("kuro", 1))
        cv.hline(75, 78, hy, C("kuro", 1))
    cv.p(69, 127, C("yellow", 5))
    cv.p(74, 127, C("yellow", 5))

    # Tiered granite entrance steps & antique campus lamp posts (x=57..86, y=135..141)
    cv.rect(57, 135, 60, 141, C("concrete", 5))
    cv.rect(83, 135, 86, 141, C("concrete", 3))
    for i, sy in enumerate((136, 138, 140)):
        cv.hline(60 - i // 2, 83 + i // 2, sy - 1, C("concrete", 6))
        cv.hline(60 - i // 2, 83 + i // 2, sy, C("concrete", 3))
    for lx in (54, 89):
        cv.vline(lx, 122, 136, C("kuro", 1))
        cv.rect(lx - 1, 119, lx + 1, 121, C("yellow", 5))
        cv.p(lx, 118, C("kuro", 1))

    return cv


# ============================================================================
# 3. mc-ogv2-bld-kr-student-plaza.png (128x128, 8x8 tiles) — 학생회관 (dx=3..4)
# ============================================================================

def make_student_plaza() -> Canvas:
    W, H = 128, 128
    cv = Canvas(W, H)

    # Brick-and-pavement plaza apron & ground shadow (y=121..127)
    cv.rect(6, 123, 125, 127, C("pavement", 0))
    cv.rect(4, 120, 121, 124, C("pavement", 4))
    cv.hline(5, 120, 120, C("concrete", 6))

    # Subtle 3/4 warm-brick right return wall (x=119..122, y=14..123)
    cv.rect(119, 14, 122, 123, C("brick", 1))
    cv.vline(122, 15, 123, C("brick", 0))

    # --- 3/4 Rooftop Wood Deck with Parasols & Planters (y=7..38 -> 32px = 25.0% of H) ---
    # Terraced massing: Left wing steps down at y=60, main roof deck spans x=28..119 (y=8..38)
    # plus lower 3/4 wood terrace deck on left wing x=5..28 (y=40..58)!
    cv.box(28, 8, 119, 38, C("brick", 0), C("floorwood", 3))
    for y in range(10, 36):
        plank = C("floorwood", 4 if (y % 3) != 0 else 2)
        for x in range(30, 118):
            if (x + (y // 3) * 7) % 14 == 0:
                cv.p(x, y, C("floorwood", 1))
            else:
                cv.p(x, y, plank)
    # Rear stair/elevator bulkhead onto roof deck (x=31..48, y=5..17)
    cv.bevel_box(31, 5, 48, 17, C("steel", 0), C("brick", 4), C("concrete", 6), C("brick", 2))
    cv.rect(36, 9, 43, 16, C("glass", 3))

    # Rooftop Parasols & Student Cafe Tables (x=58, 81, 103)
    for pcx, pramp in ((58, "orange"), (81, "cream"), (103, "teal")):
        # Cast shadow & wood table base on deck
        cv.rect(pcx - 4, 24, pcx + 5, 28, C("floorwood", 1))
        cv.rect(pcx - 2, 23, pcx + 2, 26, C("cedar", 5))
        # Octagonal 3/4 parasol canopy
        for dy in range(-5, 5):
            for dx in range(-6, 7):
                if abs(dx) / 6.2 + abs(dy) / 5.0 <= 1.08:
                    hi = 5 if (dx + dy < -1) else (4 if dx < 2 else 3)
                    if pramp == "cream":
                        hi = min(6, hi + 1)
                    cv.p(pcx + dx, 18 + dy, C(pramp, hi))
        cv.p(pcx, 18, C("wood", 2))

    # Rooftop Perimeter Planters & Glass Balustrade along front of deck (y=32..38)
    for px0 in (32, 66, 90, 110):
        draw_shrub_planter(cv, px0, 29, w=8, pot_ramp="concrete")
    cv.hline(28, 119, 35, C("white", 6))
    cv.hline(28, 119, 36, C("glass", 5))
    for rx in range(30, 119, 8):
        cv.vline(rx, 35, 38, C("steel", 3))
    cv.hline(28, 119, 38, C("brick", 0))

    # Left Stepped 2F Outdoor Wood Terrace Deck (x=5..28, y=38..57 — terraced student union!)
    cv.box(5, 38, 28, 57, C("brick", 0), C("floorwood", 4))
    for y in range(40, 54, 3):
        cv.hline(7, 27, y, C("floorwood", 2))
    draw_shrub_planter(cv, 8, 46, w=8, pot_ramp="concrete")
    # Small parasol on stepped terrace
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            if abs(dx) + abs(dy) <= 5:
                cv.p(21 + dx, 45 + dy, C("yellow", 5 if dx + dy <= 0 else 3))
    cv.hline(5, 28, 55, C("white", 6))
    cv.hline(5, 28, 56, C("glass", 5))
    cv.hline(5, 28, 57, C("brick", 0))

    # --- Warm Brick Wings & Expansive 3-Story Glass Atrium (y=39..120) ---
    draw_brick_wall(cv, 5, 58, 35, 119, "brick", base_idx=4, seed=14)
    draw_brick_wall(cv, 28, 39, 36, 58, "brick", base_idx=4, seed=15)
    draw_brick_wall(cv, 91, 39, 118, 119, "brick", base_idx=4, seed=19)
    cv.vline(5, 58, 120, C("brick", 0))
    cv.vline(118, 39, 120, C("brick", 0))

    # Left & right brick wing windows (cafeteria & club rooms)
    for wy0, wy1 in ((63, 76), (82, 95), (102, 114)):
        cv.box(9, wy0, 22, wy1, C("steel", 0))
        draw_glass_pane(cv, 10, wy0 + 1, 21, wy1 - 1, seed=wy0, warm_lit=True)
        cv.hline(9, 22, wy1 + 1, C("concrete", 5))
    for wy0, wy1 in ((44, 57), (63, 76), (102, 114)):
        cv.box(96, wy0, 113, wy1, C("steel", 0))
        draw_glass_pane(cv, 97, wy0 + 1, 112, wy1 - 1, seed=wy0 + 50, warm_lit=True)
        cv.hline(96, 113, wy1 + 1, C("concrete", 5))

    # --- Central 3-Story Glass Atrium Showing Indoor Social Stairs (x=36..90, y=41..89) ---
    cv.box(36, 41, 90, 89, C("steel", 0))
    draw_glass_pane(cv, 37, 42, 89, 88, seed=77, warm_lit=False)
    # Visible Indoor Bleacher/Social Stairs zig-zagging across floors inside atrium!
    # 2F & 3F interior floor slabs
    cv.hline(38, 88, 57, C("cream", 5))
    cv.hline(38, 88, 58, C("cedar", 3))
    cv.hline(38, 88, 73, C("cream", 5))
    cv.hline(38, 88, 74, C("cedar", 3))
    # Diagonal warm-wood indoor flights (1F->2F: left-to-right, 2F->3F: right-to-left)
    for s in range(15):
        # 1F -> 2F wide wood social stair
        sx = 44 + s * 2
        sy = 88 - s
        cv.hline(sx, sx + 5, sy, C("cedar", 5))
        cv.hline(sx, sx + 5, sy - 1, C("cream", 5))
        # 2F -> 3F flight
        sx2 = 76 - s * 2
        sy2 = 72 - s
        cv.hline(sx2, sx2 + 4, sy2, C("cedar", 5))
        cv.hline(sx2, sx2 + 4, sy2 - 1, C("cream", 5))
    # Warm glowing atrium pendant lamps
    for lx in (45, 57, 69, 81):
        cv.vline(lx, 42, 45, C("steel", 3))
        cv.rect(lx - 1, 46, lx + 1, 47, C("yellow", 5))
    # Crisp curtain-wall mullions over atrium glass
    for mx in (49, 63, 77):
        cv.vline(mx, 42, 88, C("coolwhite", 4))
    for my in (57, 73):
        cv.hline(37, 89, my, C("steel", 2))

    # --- Colorful Club Vertical Banners (동아리 현수막 — zero English letters!) ---
    banners = (
        (25, 61, 31, 95, "blue", "yellow"),
        (95, 61, 101, 95, "orange", "white"),
        (104, 61, 110, 95, "pink", "cream"),
    )
    for bx0, by0, bx1, by1, bramp, aramp in banners:
        cv.box(bx0, by0, bx1, by1, C(bramp, 1), C(bramp, 3))
        cv.hline(bx0, bx1, by0, C("steel", 4))
        # Emblem icon at top + stylized vertical pixel bars (no Latin glyphs)
        cv.rect(bx0 + 2, by0 + 3, bx1 - 2, by0 + 6, C(aramp, 5))
        for ry in range(by0 + 10, by1 - 4, 4):
            cv.hline(bx0 + 2, bx1 - 2, ry, C("white", 6))
            cv.p(bx0 + 3, ry + 1, C(aramp, 5))
        # Swallowtail notch at bottom
        cv.hline(bx0 + 2, bx1 - 2, by1, C("brick", 3))

    # --- Hangul Fascia: 학생회관 (x=34..93, y=90..104) ---
    cv.bevel_box(34, 90, 93, 104, C("navy", 0), C("navy", 1), C("coolwhite", 5), C("blue", 2))
    cv.hline(36, 91, 103, C("orange", 4))
    # Width: 9 + 2 + 9 + 2 + 9 + 2 + 10 = 43px -> x=42..84
    cv.text_hangul(42, 92, [G_HAK, G_SAENG, G_HOE, G_GWAN], C("white", 6), C("navy", 0), gap=2)

    # --- Wide Lobby Doors at dx=3..4 (x=48..79, y=105..120) ---
    # Flanking lobby sidelights / cafeteria menu board (x=36..47 & x=80..91)
    cv.box(36, 105, 47, 120, C("steel", 0), C("cream", 5))
    cv.rect(38, 107, 45, 117, C("white", 6))
    cv.hline(39, 44, 108, C("orange", 4))
    cv.hline(39, 44, 111, C("stone", 2))
    cv.hline(39, 44, 114, C("stone", 2))
    cv.box(80, 105, 91, 120, C("steel", 0))
    draw_glass_pane(cv, 81, 106, 90, 119, seed=80, warm_lit=True)

    # 4-Leaf Wide Lobby Entrance strictly spanning dx=3..4 (x=48..79)
    cv.box(48, 105, 79, 120, C("steel", 0), C("steel", 2))
    for idx, (dx0, dx1) in enumerate(((49, 55), (56, 63), (64, 71), (72, 78))):
        cv.box(dx0, 106, dx1, 119, C("coolwhite", 4))
        draw_glass_pane(cv, dx0 + 1, 107, dx1 - 1, 118, seed=120 + idx, warm_lit=True)
        cv.hline(dx0 + 1, dx1 - 1, 113, C("orange", 4))
    cv.vline(63, 106, 119, C("white", 6))
    cv.vline(64, 106, 119, C("steel", 1))

    # Plaza steps & tactile strip (x=46..81, y=120..124) + planters
    cv.rect(46, 120, 81, 123, C("concrete", 5))
    cv.hline(46, 81, 120, C("white", 6))
    draw_tactile_strip(cv, 49, 78, 122)
    draw_shrub_planter(cv, 25, 113, w=9, pot_ramp="concrete")
    draw_shrub_planter(cv, 94, 113, w=9, pot_ramp="concrete")

    return cv


# ============================================================================
# 4. mc-ogv2-bld-kr-central-lib.png (160x144, 10x9 tiles) — 중앙도서관 (dx=4..5)
# ============================================================================

def make_central_library() -> Canvas:
    W, H = 160, 144
    cv = Canvas(W, H)

    # Campus plaza ground shadow & pale granite apron (y=137..143)
    cv.rect(7, 139, 157, 143, C("pavement", 0))
    cv.rect(4, 136, 154, 140, C("pavement", 5))
    cv.hline(5, 153, 136, C("white", 6))

    # Subtle 3/4 pale-limestone right return wall (x=152..155, y=14..139)
    cv.rect(152, 14, 155, 139, C("stone", 2))
    cv.vline(155, 15, 139, C("stone", 0))

    # --- 3/4 Roof Terrace with Blue-Glass Pyramid Skylight + Rooftop Greenery (y=3..42 -> 27.1% of H) ---
    cv.bevel_box(4, 11, 152, 41, C("stone", 0), C("cream", 4), C("cream", 6), C("stone", 3))
    cv.rect(8, 15, 148, 37, C("concrete", 5))

    # Symmetrical Rooftop Greenery Gardens flanking central skylight (left x=11..51, right x=106..146)
    for gx0, gx1 in ((11, 51), (106, 146)):
        cv.box(gx0, 16, gx1, 35, C("stone", 2), C("lawn", 3))
        for y in range(17, 35):
            for x in range(gx0 + 1, gx1):
                if x in (gx0 + 19, gx0 + 20) or y in (25, 26):
                    # Stepping-stone garden path
                    cv.p(x, y, C("cream", 5))
                else:
                    n = _hnoise(x, y, 211)
                    if n > 185:
                        cv.p(x, y, C("foliage", 5))
                    elif n > 110:
                        cv.p(x, y, C("foliage", 4))
                    elif n < 50:
                        cv.p(x, y, C("foliage", 2))
                    else:
                        cv.p(x, y, C("lawn", 2))
        # Sculpted rounded ornamental shrubs in garden corners
        for sx in (gx0 + 5, gx1 - 6):
            for sy in (20, 31):
                cv.rect(sx - 2, sy - 1, sx + 2, sy + 1, C("foliage", 4))
                cv.hline(sx - 1, sx + 1, sy - 2, C("foliage", 5))
                cv.hline(sx - 1, sx + 1, sy + 2, C("foliage", 1))

    # Central Blue-Glass Pyramid Skylight (x=55..102, y=3..35, apex at (78, 3))
    cv.bevel_box(54, 29, 103, 36, C("stone", 1), C("cream", 5), C("white", 6), C("stone", 3))
    apex_x, apex_y = 78, 3
    base_y = 33
    for y in range(apex_y, base_y + 1):
        t = (y - apex_y) / max(1.0, base_y - apex_y)
        hw = int(round(1 + 22 * t))
        lx, rx = apex_x - hw, apex_x + hw
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == base_y:
                cv.p(x, y, C("steel", 1))
            elif x == apex_x:
                # Central pyramid ridge beam
                cv.p(x, y, C("white", 6))
            elif (y - apex_y) % 6 == 0:
                # Horizontal skylight glazing purlin
                cv.p(x, y, C("coolwhite", 5 if x < apex_x else 3))
            elif x < apex_x:
                # Sunlit left-front glass facet
                diag = (x + y) % 9
                cv.p(x, y, C("white", 6) if diag in (1, 2) else C("glass", 5 if diag < 6 else 4))
            else:
                # Deeper sky-blue right-front glass facet
                diag = (x - y) % 9
                cv.p(x, y, C("glass", 5) if diag == 2 else C("blue", 3 if y < 20 else 4))
    cv.p(apex_x, apex_y, C("white", 6))

    # Monumental Pale-Limestone Classical Cornice & Entablature (y=38..44)
    cv.hline(4, 152, 38, C("white", 6))
    cv.rect(4, 39, 152, 42, C("cream", 5))
    for dx in range(7, 150, 4):
        cv.rect(dx, 41, dx + 1, 42, C("stone", 3))  # Dentil molding
    cv.hline(4, 152, 43, C("stone", 1))
    cv.hline(5, 151, 44, C("stone", 0))

    # --- Rhythmic Pale-Limestone Sun-Shading Fins & Tall Reading-Room Glazing (y=45..135) ---
    draw_ashlar_wall(cv, 5, 45, 151, 135, "cream", base_idx=4, course_h=6, block_w=11, seed=42)
    cv.vline(4, 43, 136, C("stone", 0))
    cv.vline(152, 43, 136, C("stone", 0))

    # Left Reading Wing (x=10..50) & Right Reading Wing (x=107..147): Tall Glazing + Vertical Limestone Fins
    for wx0, wx1 in ((10, 50), (107, 147)):
        cv.box(wx0, 48, wx1, 126, C("stone", 1), C("glass", 2))
        # Tall reading-room glass with warm desk lamps & wooden book-stack shelves glimpsed inside
        for fy0, fy1 in ((49, 72), (75, 98), (101, 125)):
            draw_glass_pane(cv, wx0 + 1, fy0, wx1 - 1, fy1, seed=wx0 + fy0, warm_lit=True)
            # Subtle interior wooden bookshelves & study lamps
            for sy in (fy1 - 6, fy1 - 3):
                cv.hline(wx0 + 2, wx1 - 2, sy, C("cedar", 3))
            cv.hline(wx0 + 1, wx1 - 1, fy1 + 1, C("cream", 5))
            cv.hline(wx0 + 1, wx1 - 1, fy1 + 2, C("stone", 3))
        # Rhythmic vertical pale-limestone brise-soleil fins every 6px!
        for fx in range(wx0 + 5, wx1 - 2, 6):
            cv.vline(fx, 47, 127, C("cream", 6))
            cv.vline(fx + 1, 47, 127, C("cream", 4))
            cv.vline(fx + 2, 47, 127, C("stone", 3))

    # Central Monumental Limestone Portico (x=52..105, y=45..135)
    cv.rect(52, 45, 105, 96, C("cream", 5))
    # Central upper reading-hall grand window (x=59..98, y=60..94) with limestone fins
    cv.box(59, 60, 98, 94, C("stone", 1))
    draw_glass_pane(cv, 60, 61, 97, 93, seed=60, warm_lit=True)
    for fx in (66, 74, 83, 91):
        cv.vline(fx, 60, 94, C("cream", 6))
        cv.vline(fx + 1, 60, 94, C("stone", 3))
    cv.hline(60, 97, 77, C("cream", 5))

    # Engraved Limestone Medallion Emblem: Open Book & Torch of Knowledge (x=71..86, y=46..58)
    cv.bevel_box(71, 46, 86, 58, C("stone", 1), C("navy", 1), C("cream", 6), C("stone", 3))
    cv.rect(74, 51, 83, 55, C("white", 6))
    cv.vline(78, 51, 55, C("blue", 3))
    cv.vline(79, 51, 55, C("blue", 3))
    cv.p(78, 48, C("orange", 5))
    cv.hline(77, 79, 49, C("yellow", 5))

    # Fluted limestone portico pilasters framing central bay
    for px0 in (52, 102):
        cv.rect(px0, 45, px0 + 3, 134, C("cream", 5))
        cv.vline(px0, 45, 134, C("white", 6))
        cv.vline(px0 + 3, 45, 134, C("stone", 2))

    # --- Hangul Stone Inscription: 중앙도서관 (x=46..113, y=96..110) ---
    cv.bevel_box(46, 96, 113, 110, C("stone", 0), C("stone", 1), C("cream", 6), C("stone", 3))
    cv.hline(48, 111, 97, C("yellow", 4))
    # Width: 9 + 2 + 9 + 2 + 8 + 2 + 9 + 2 + 10 = 53px -> x=53..105
    cv.text_hangul(
        53,
        98,
        [G_JUNG, G_ANG, G_DO, G_SEO, G_GWAN],
        C("cream", 6),
        C("ink", 0),
        gap=2,
    )

    # --- Grand Staircase Entrance at dx=4..5 (x=64..95, y=111..142) ---
    # Deep recessed bronze-and-glass library portal strictly at x=64..95
    cv.box(62, 111, 97, 129, C("stone", 0), C("darkwood", 2))
    for idx, (dx0, dx1) in enumerate(((64, 70), (71, 79), (80, 88), (89, 95))):
        cv.box(dx0, 113, dx1, 128, C("cedar", 4))
        draw_glass_pane(cv, dx0 + 1, 114, dx1 - 1, 127, seed=200 + idx, warm_lit=True)
        cv.hline(dx0 + 1, dx1 - 1, 122, C("yellow", 4))
    cv.vline(79, 113, 128, C("cream", 6))
    cv.vline(80, 113, 128, C("darkwood", 1))

    # Grand Sweeping Limestone Staircase & Cheek Pedestals (x=56..103, y=129..142)
    cv.bevel_box(56, 127, 62, 141, C("stone", 0), C("cream", 5), C("white", 6), C("stone", 3))
    cv.bevel_box(97, 127, 103, 141, C("stone", 0), C("cream", 5), C("white", 6), C("stone", 3))
    # Bronze globe lamps atop staircase cheek pedestals
    for lx in (59, 100):
        cv.rect(lx - 1, 123, lx + 1, 125, C("yellow", 5))
        cv.p(lx, 126, C("darkwood", 1))
    for s_idx, sy in enumerate(range(129, 142, 2)):
        cv.hline(63, 96, sy, C("white", 6) if s_idx % 2 == 0 else C("cream", 5))
        cv.hline(63, 96, sy + 1, C("stone", 3))
    # Central brass stair handrail
    cv.vline(79, 129, 141, C("yellow", 4))
    cv.vline(80, 129, 141, C("stone", 2))

    # Manicured campus yew hedges flanking the library plaza
    for hx0, hx1 in ((10, 48), (111, 149)):
        cv.box(hx0, 131, hx1, 136, C("stone", 1), C("concrete", 5))
        cv.rect(hx0 + 1, 128, hx1 - 1, 131, C("foliage", 3))
        cv.hline(hx0 + 2, hx1 - 2, 127, C("foliage", 5))

    return cv


# ============================================================================
# 5. mc-ogv2-bld-kr-indoor-arena.png (144x112, 9x7 tiles) — 체육관 (dx=4)
# ============================================================================

def make_indoor_arena() -> Canvas:
    W, H = 144, 112
    cv = Canvas(W, H)

    # Ground shadow & athletic plaza apron (y=105..111)
    cv.rect(7, 107, 141, 111, C("pavement", 0))
    cv.rect(4, 104, 138, 108, C("pavement", 3))
    cv.hline(5, 137, 104, C("concrete", 5))

    # Subtle 3/4 right concrete return pier (x=136..139, y=16..107)
    cv.rect(136, 16, 139, 107, C("concrete", 2))
    cv.vline(139, 17, 107, C("concrete", 0))

    # --- Sweeping 3/4 Ribbed Silver Barrel-Vault Roof (y=4..38 -> ~28% of H=112) ---
    def vault_top(x: int) -> int:
        norm = (x - 70.5) / 67.0
        return int(round(4 + 9.0 * (norm * norm)))

    def vault_front(x: int) -> int:
        norm = (x - 70.5) / 67.0
        return int(round(31 + 6.5 * (norm * norm)))

    rib_cols = {6, 7, 19, 20, 32, 33, 45, 46, 58, 59, 71, 72, 84, 85, 97, 98, 110, 111, 123, 124, 134, 135}
    for x in range(4, 137):
        yt = vault_top(x)
        yb = vault_front(x)
        cv.p(x, yt, C("steel", 0))
        cv.p(x, yt + 1, C("white", 6))
        cv.p(x, yt + 2, C("coolwhite", 5))
        for y in range(yt + 3, yb - 2):
            rel = (y - (yt + 3)) / max(1.0, yb - yt - 5)
            if x in (4, 136):
                cv.p(x, y, C("steel", 0))
            elif x in rib_cols:
                is_hi = (x % 13 in (6, 7)) and (x in {6, 19, 32, 45, 58, 71, 84, 97, 110, 123, 134})
                cv.p(x, y, C("white", 6 if rel < 0.45 else 5) if is_hi else C("steel", 3))
            elif (y - yt) % 6 == 0:
                cv.p(x, y, C("coolwhite", 3 if rel < 0.6 else 2))
            else:
                # Metallic standing-seam barrel-vault specular gradient (top-left lit)
                if rel < 0.22:
                    c = C("coolwhite", 5 if x < 85 else 4)
                elif rel < 0.48:
                    c = C("white", 6 if x < 72 and (x % 4 != 0) else 5)
                elif rel < 0.76:
                    c = C("coolwhite", 4 if (x % 3 != 0) else 3)
                else:
                    c = C("steel", 4 if x < 72 else 3)
                cv.p(x, y, c)
        # Sweeping silver eave fascia + sporty blue accent + deep soffit shadow
        cv.p(x, yb - 2, C("white", 6))
        cv.p(x, yb - 1, C("blue", 3))
        cv.p(x, yb, C("steel", 2))
        cv.p(x, yb + 1, C("steel", 0))

    # Low-profile rooftop pool-hall dehumidifier ventilator pods near crown
    for vx0 in (48, 86):
        vy = vault_top(vx0 + 4) + 3
        cv.bevel_box(vx0, vy, vx0 + 9, vy + 5, C("steel", 1), C("coolwhite", 4), C("white", 6), C("steel", 2))
        cv.hline(vx0 + 2, vx0 + 7, vy + 2, C("steel", 1))

    # --- Arched Clerestory Glass Strip Beneath Vault Eaves (y=32..48) ---
    for x in range(6, 135):
        yb = vault_front(x) + 2
        for y in range(yb, 48):
            if y == 47:
                cv.p(x, y, C("steel", 0))
            elif (x - 6) % 13 == 0:
                cv.p(x, y, C("coolwhite", 4))
            elif (x + y) % 9 == 0 or (x - y) % 9 == 0:
                # Interior white steel space-frame truss visible through clerestory
                cv.p(x, y, C("coolwhite", 5))
            else:
                cv.p(x, y, C("glass", 5 if y < yb + 4 else (4 if (x // 6) % 2 == 0 else 3)))

    # --- Warm Brick & Concrete Buttress Piers Facade (y=48..104) ---
    draw_brick_wall(cv, 6, 48, 134, 103, "brick", base_idx=4, seed=63)
    cv.vline(5, 38, 104, C("concrete", 0))
    cv.vline(135, 38, 104, C("concrete", 0))
    cv.rect(6, 99, 134, 103, C("concrete", 3))

    # Sloped Concrete Buttress Piers across arena facade
    buttress_xs = (6, 26, 46, 92, 112, 131)
    for bx in buttress_xs:
        cv.box(bx, 46, bx + 4, 104, C("concrete", 0), C("concrete", 4))
        cv.vline(bx + 1, 47, 103, C("concrete", 6))
        cv.vline(bx + 3, 47, 103, C("concrete", 3))
        # Stepped buttress shoulder blocks
        cv.rect(bx - 1 if bx > 6 else bx, 74, bx + 5 if bx < 131 else bx + 4, 104, C("concrete", 4))
        cv.hline(bx, bx + 4, 74, C("white", 6))

    # Aquatics Center & Gym Court Strip Windows in Brick Bays (left & right wings)
    for wx0, wx1 in ((12, 24), (32, 44), (98, 110), (118, 129)):
        # Upper gym louver band
        cv.box(wx0, 53, wx1, 61, C("steel", 0), C("steel", 3))
        for ly in (55, 57, 59):
            cv.hline(wx0 + 1, wx1 - 1, ly, C("coolwhite", 5))
        # Lower aquatics/court teal-tinted glazing
        cv.box(wx0, 68, wx1, 88, C("steel", 0))
        draw_glass_pane(cv, wx0 + 1, 69, wx1 - 1, 87, seed=wx0, warm_lit=True)
        # Aquatics turquoise pool-water reflection band along bottom of window
        cv.hline(wx0 + 1, wx1 - 1, 85, C("teal", 4))
        cv.hline(wx0 + 1, wx1 - 1, 86, C("teal", 5))
        cv.hline(wx0, wx1, 89, C("concrete", 5))

    # --- Central Athletic Feature Bay: Sports Ring Emblem + 체육관 Signband (x=51..91) ---
    cv.bevel_box(51, 48, 91, 61, C("navy", 0), C("white", 6), C("white", 6), C("coolwhite", 3))
    # 3 Interlocking Sports Rings + Aquatics Wave Arc (zero letters!)
    for rcx, rcy, rramp in ((64, 53, "blue"), (71, 55, "yellow"), (78, 53, "red")):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if 5 <= d2 <= 11:
                    cv.p(rcx + dx, rcy + dy, C(rramp, 3 if rramp != "yellow" else 4))
    cv.hline(59, 83, 59, C("teal", 4))

    # Hangul Signband: 체육관 (x=49..93, y=62..76)
    cv.bevel_box(49, 62, 93, 76, C("navy", 0), C("blue", 2), C("blue", 4), C("navy", 1))
    cv.hline(51, 91, 75, C("orange", 4))
    # Width: 10 + 2 + 9 + 2 + 10 = 33px -> x=55..87
    cv.text_hangul(55, 64, [G_CHE, G_YUK, G_GWAN], C("white", 6), C("navy", 0), gap=2)

    # --- Wide Double Doors at dx=4 (x=64..79, y=77..104) ---
    cv.bevel_box(53, 77, 89, 81, C("steel", 0), C("coolwhite", 4), C("white", 6), C("steel", 2))
    cv.hline(54, 88, 79, C("blue", 3))
    # Sidelights (x=55..62 & x=81..87) + Central Double Doors strictly at dx=4 (x=64..79)
    cv.box(55, 82, 87, 104, C("steel", 0), C("steel", 2))
    draw_glass_pane(cv, 56, 83, 62, 103, seed=56, warm_lit=True)
    draw_glass_pane(cv, 81, 83, 86, 103, seed=81, warm_lit=True)
    cv.box(63, 82, 80, 104, C("white", 6), C("navy", 1))
    draw_glass_pane(cv, 64, 83, 71, 103, seed=64, warm_lit=True)
    draw_glass_pane(cv, 72, 83, 79, 103, seed=72, warm_lit=True)
    # Glimpse of maple hardwood court / warm lobby floor inside doors
    cv.rect(65, 99, 78, 103, C("floorwood", 4))
    cv.vline(71, 83, 103, C("white", 6))
    cv.vline(72, 83, 103, C("steel", 1))
    cv.hline(64, 79, 93, C("orange", 4))

    # Entrance steps & tactile strip (x=56..86, y=104..108) + planters
    cv.rect(56, 104, 86, 107, C("concrete", 5))
    cv.hline(56, 86, 104, C("white", 6))
    draw_tactile_strip(cv, 60, 82, 106)
    draw_shrub_planter(cv, 44, 97, w=9, pot_ramp="concrete")
    draw_shrub_planter(cv, 89, 97, w=9, pot_ramp="concrete")

    return cv


# ============================================================================
# 6. mc-ogv2-bld-kr-dorm-tower.png (112x160, 7x10 tiles) — 생활관 (dx=3)
# ============================================================================

def make_dorm_tower() -> Canvas:
    W, H = 112, 160
    cv = Canvas(W, H)

    # Campus walkway apron & drop shadow (y=153..159)
    cv.rect(7, 155, 108, 159, C("pavement", 0))
    cv.rect(4, 152, 105, 156, C("pavement", 3))
    cv.hline(5, 104, 152, C("concrete", 5))

    # Subtle 3/4 right warm-stone return wall (x=102..105, y=12..155)
    cv.rect(102, 12, 105, 155, C("cream", 1))
    cv.vline(105, 13, 155, C("stone", 0))
    for fy in range(42, 130, 14):
        cv.hline(102, 104, fy, C("stone", 0))

    # --- 3/4 Green Urethane Roof with Covered Laundry Terrace & Solar Water Heaters (y=5..42 -> 23.8% of H) ---
    cv.bevel_box(5, 8, 102, 41, C("stone", 0), C("cream", 5), C("cream", 6), C("cream", 2))
    # Authentic Korean green urethane waterproofed deck (x=8..99, y=11..38)
    cv.box(8, 11, 99, 38, C("green", 1), C("green", 3))
    for gy in range(16, 38, 6):
        cv.hline(9, 98, gy, C("green", 2))
    for gx in range(18, 98, 12):
        cv.vline(gx, 12, 37, C("green", 2))
    # Sunlit urethane highlight patch in top-left quadrant
    for y in range(12, 22):
        for x in range(9, 44):
            if (x + y) % 3 != 0:
                cv.p(x, y, C("green", 4))

    # Rear-center elevator penthouse bulkhead (x=45..61, y=4..16)
    cv.bevel_box(45, 4, 61, 16, C("stone", 0), C("cream", 5), C("white", 6), C("stone", 2))
    cv.rect(50, 8, 55, 15, C("steel", 2))
    cv.hline(45, 61, 5, C("aka", 5))

    # Left Roof Deck: Covered Student Laundry Terrace (x=11..43, y=13..35)
    # Translucent sky-blue polycarbonate pergola roof + steel posts
    cv.box(11, 13, 43, 25, C("steel", 2), C("glass", 5))
    for rx in range(15, 42, 5):
        cv.vline(rx, 14, 24, C("white", 6))
    for px in (12, 27, 42):
        cv.vline(px, 25, 34, C("steel", 2))
    # Colorful student laundry & bedding drying on racks beneath pergola (y=26..33)
    cv.hline(14, 40, 27, C("coolwhite", 5))
    cv.hline(14, 40, 31, C("coolwhite", 5))
    laundry_items = (
        (16, 18, "white", 6),
        (20, 22, "pink", 4),
        (24, 26, "blue", 4),
        (29, 32, "yellow", 5),
        (34, 36, "teal", 4),
        (38, 39, "white", 6),
    )
    for lx0, lx1, lramp, lidx in laundry_items:
        cv.rect(lx0, 28, lx1, 30, C(lramp, lidx))
        cv.rect(lx0, 32, lx1, 34, C("white", 5) if lramp != "white" else C("blue", 5))

    # Right Roof Deck: Evacuated-Tube Solar Water Heaters (x=64..96, y=13..35)
    for sy0 in (13, 25):
        # Cylindrical insulated stainless hot-water header tank
        cv.rect(65, sy0, 95, sy0 + 2, C("coolwhite", 5))
        cv.hline(65, 95, sy0, C("white", 6))
        cv.hline(65, 95, sy0 + 2, C("steel", 3))
        # Angled dark-blue evacuated solar collector tubes
        cv.box(65, sy0 + 3, 95, sy0 + 9, C("steel", 2), C("navy", 2))
        for tx in range(67, 94, 2):
            cv.vline(tx, sy0 + 4, sy0 + 8, C("blue", 3 if tx % 4 == 1 else 2))
            cv.p(tx, sy0 + 4, C("glass", 5))

    # Roof front coping & terracotta accent frieze (y=39..43)
    cv.hline(5, 102, 39, C("white", 6))
    cv.hline(5, 102, 40, C("aka", 5))
    cv.hline(5, 102, 41, C("aka", 3))
    cv.hline(5, 102, 42, C("stone", 0))

    # --- 6-Story Warm Cream & Terracotta Modular Balcony/Window Grid (y=43..126) ---
    cv.rect(6, 43, 101, 126, C("cream", 5))
    cv.vline(5, 42, 152, C("stone", 0))
    cv.vline(102, 42, 152, C("stone", 0))

    # Terracotta vertical feature piers on bays 1 & 5 + alternating modular spandrels
    draw_brick_wall(cv, 6, 43, 23, 126, "aka", base_idx=5, seed=91)
    draw_brick_wall(cv, 84, 43, 101, 126, "aka", base_idx=5, seed=92)

    # 5 Modular Dormitory Room Columns across 6 Stories (14px/story: y=43..126)
    bay_xs = ((9, 21), (26, 38), (47, 60), (69, 81), (86, 98))
    # Vertical central stairwell narrow window strip framing center bay (x=41..44, x=63..66)
    for sx0 in (41, 63):
        cv.rect(sx0, 44, sx0 + 2, 125, C("glass", 3))
        for sy in range(48, 125, 14):
            cv.hline(sx0, sx0 + 2, sy, C("cream", 6))

    for f_idx in range(6):
        fy0 = 44 + f_idx * 14
        fy1 = fy0 + 12
        # Horizontal cream slab band
        cv.hline(6, 101, fy1 + 1, C("cream", 6))
        cv.hline(6, 101, fy1, C("stone", 3))

        for b_idx, (bx0, bx1) in enumerate(bay_xs):
            # Recessed modular dorm balcony box
            is_warm_room = (_hnoise(b_idx, f_idx, 313) > 95)
            cv.box(bx0, fy0, bx1, fy1 - 1, C("stone", 1), C("cream", 3))
            # Sliding dorm room window (left 8px) + compact AC louver panel (right 3px)
            wx1 = bx1 - 4
            draw_glass_pane(cv, bx0 + 1, fy0 + 1, wx1, fy1 - 3, seed=f_idx * 11 + b_idx, warm_lit=is_warm_room)
            cv.vline((bx0 + 1 + wx1) // 2, fy0 + 1, fy1 - 3, C("coolwhite", 5))
            # Compact white AC outdoor unit louver box on balcony right
            cv.rect(wx1 + 1, fy0 + 2, bx1 - 1, fy1 - 3, C("white", 5))
            for ly in range(fy0 + 3, fy1 - 3, 2):
                cv.hline(wx1 + 1, bx1 - 1, ly, C("steel", 3))
            # Juliet balcony railing & terracotta/cream spandrel lip
            rail_c = C("aka", 4) if (b_idx in (1, 3) and f_idx % 2 == 0) else C("steel", 4)
            cv.hline(bx0 + 1, bx1 - 1, fy1 - 3, C("white", 6))
            cv.hline(bx0 + 1, bx1 - 1, fy1 - 2, rail_c)

    # --- Ground-Floor Podium: 생활관 Canopy Sign, Parcel Lockers & Lobby at dx=3 (x=48..63) ---
    draw_ashlar_wall(cv, 6, 127, 101, 152, "stone", base_idx=2, course_h=5, block_w=10, seed=108)
    cv.hline(6, 101, 127, C("cream", 6))

    # Left Ground Bay: Unmanned Smart Parcel Locker Bank (무인택배함, x=9..33, y=132..151)
    cv.bevel_box(9, 132, 33, 151, C("steel", 0), C("coolwhite", 4), C("white", 6), C("steel", 2))
    cv.hline(10, 32, 133, C("orange", 4))
    for col_i, lx0 in enumerate((11, 15, 19, 24, 28)):
        for row_i, ly0 in enumerate((135, 139, 143, 147)):
            if col_i == 2 and row_i in (1, 2):
                # Central touchscreen kiosk terminal
                cv.rect(lx0, ly0, lx0 + 3, ly0 + 2, C("glass", 5) if row_i == 1 else C("navy", 1))
            else:
                cell_c = C("orange", 4) if (col_i + row_i) % 4 == 0 else C("white", 6)
                cv.rect(lx0, ly0, lx0 + 2, ly0 + 2, cell_c)
                cv.p(lx0 + 2, ly0 + 1, C("steel", 3))

    # Hangul Canopy Sign: 생활관 (x=35..76, y=126..140)
    cv.bevel_box(35, 126, 76, 140, C("navy", 0), C("aka", 3), C("aka", 6), C("aka", 1))
    cv.hline(37, 74, 139, C("cream", 5))
    # Width: 9 + 2 + 10 + 2 + 10 = 33px -> x=39..71
    cv.text_hangul(39, 127, [G_SAENG_12, G_HWAL_12, G_GWAN_12], C("white", 6), C("aka", 0), gap=2)

    # Glass Lobby Entrance strictly at dx=3 (x=48..63, y=141..152) + sidelights
    cv.box(40, 141, 71, 152, C("steel", 0), C("steel", 2))
    draw_glass_pane(cv, 41, 142, 46, 151, seed=41, warm_lit=True)
    draw_glass_pane(cv, 65, 142, 70, 151, seed=65, warm_lit=True)
    # Card-key security reader on right mullion
    cv.rect(64, 145, 65, 147, C("kuro", 1))
    cv.p(64, 145, C("teal", 4))
    # Double glass lobby doors at x=48..63
    cv.box(47, 141, 64, 152, C("white", 6), C("navy", 1))
    draw_glass_pane(cv, 48, 142, 55, 151, seed=48, warm_lit=True)
    draw_glass_pane(cv, 56, 142, 63, 151, seed=56, warm_lit=True)
    cv.vline(55, 142, 151, C("white", 6))
    cv.vline(56, 142, 151, C("steel", 1))
    cv.hline(48, 63, 147, C("aka", 5))

    # Right Ground Bay: Student Lounge Window & Planter (x=76..99)
    cv.box(76, 133, 98, 148, C("steel", 0))
    draw_glass_pane(cv, 77, 134, 97, 147, seed=77, warm_lit=True)
    cv.vline(87, 134, 147, C("coolwhite", 4))
    draw_shrub_planter(cv, 91, 145, w=9, pot_ramp="concrete")

    # Granite lobby step & tactile strip (x=44..67, y=152..156)
    cv.rect(44, 152, 67, 155, C("concrete", 5))
    cv.hline(44, 67, 152, C("white", 6))
    draw_tactile_strip(cv, 47, 64, 154)

    return cv


# ============================================================================
# Batch Generation & Strict Palette / Binary-Alpha / Pure-Black Verification
# ============================================================================

BUILDERS = [
    ("mc-ogv2-bld-kr-engineering.png", make_engineering_hall),
    ("mc-ogv2-bld-kr-law-humanities.png", make_humanities_hall),
    ("mc-ogv2-bld-kr-student-plaza.png", make_student_plaza),
    ("mc-ogv2-bld-kr-central-lib.png", make_central_library),
    ("mc-ogv2-bld-kr-indoor-arena.png", make_indoor_arena),
    ("mc-ogv2-bld-kr-dorm-tower.png", make_dorm_tower),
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
            f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:3d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
    print(f"Summary: {passed}/{len(BUILDERS)} PASS")
    return 0 if passed == len(BUILDERS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
