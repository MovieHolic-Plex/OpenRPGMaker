#!/usr/bin/env python3
"""OGv2 Phase 1 Worker P1-09 — Korean Large Facilities (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Korean large facilities strictly locked to
`harness/object-gen-v2/palettes/fable-city.json`:
  1. mc-bld-kr-hospital.png     (96x160, 6x10) — Korean General Hospital (버들종합병원)
  2. mc-bld-kr-univhospital.png (112x160, 7x10) — Korean University Medical Center (대한대학병원)
  3. mc-bld-kr-mart.png         (112x128, 7x8)  — Korean Hypermarket (한아름마트)
  4. mc-bld-kr-cinema.png       (96x144, 6x9)   — Korean Multiplex Cinema (별빛시네마)
  5. mc-bld-kr-elementary.png   (112x112, 7x7)  — Korean Public Elementary School (버들초등학교)
  6. mc-bld-kr-factory.png      (96x96, 6x6)    — Korean Urban Light-Industrial Factory (성실정밀)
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
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa = max(0, x0)
        xb = min(self.w - 1, x1)
        ya = max(0, y0)
        yb = min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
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

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        shadow: Color | None = None,
    ) -> int:
        if shadow is not None:
            for dy, line in enumerate(rows):
                for dx, ch in enumerate(line):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        max_w = 0
        for dy, line in enumerate(rows):
            max_w = max(max_w, len(line))
            for dx, ch in enumerate(line):
                if ch == "#":
                    self.p(x0 + dx, y0 + dy, fg)
        return max_w

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Crisp 9px-tall Hangul Signboard Glyphs & 5x6 Mini Sub-Sign Glyphs (Zero English)
# ==============================================================================
GLYPHS_9: dict[str, list[str]] = {
    "버": [
        "#..#...#",
        "#..#...#",
        "####...#",
        "#..#.###",
        "#..#...#",
        "####...#",
        ".......#",
        ".......#",
        "........",
    ],
    "들": [
        ".#####.",
        ".#.....",
        ".#####.",
        "#######",
        ".#####.",
        ".....#.",
        ".#####.",
        ".#.....",
        ".#####.",
    ],
    "종": [
        ".#####.",
        "...#...",
        ".#...#.",
        "...#...",
        "#######",
        ".......",
        ".#####.",
        ".#...#.",
        ".#####.",
    ],
    "합": [
        "..#...#.",
        "#####.#.",
        ".#.#..##",
        ".###..#.",
        "......#.",
        ".#..#...",
        ".####...",
        ".#..#...",
        ".####...",
    ],
    "병": [
        "#..#...#",
        "####.###",
        "#..#...#",
        "####.###",
        ".......#",
        "........",
        ".#####..",
        ".#...#..",
        ".#####..",
    ],
    "원": [
        ".###...#",
        "#...#..#",
        ".###...#",
        "######.#",
        "..#..###",
        "..#....#",
        ".#.....#",
        ".#......",
        ".######.",
    ],
    "대": [
        "####.#.#",
        "#....#.#",
        "#....#.#",
        "#....###",
        "#....#.#",
        "####.#.#",
        ".....#.#",
        ".....#.#",
        "........",
    ],
    "한": [
        "..#...#.",
        "#####.#.",
        ".#.#..##",
        ".###..#.",
        "......#.",
        "......#.",
        ".#......",
        ".#......",
        ".######.",
    ],
    "학": [
        "..#...#.",
        "#####.#.",
        ".#.#..##",
        ".###..#.",
        "......#.",
        "........",
        ".######.",
        "......#.",
        "......#.",
    ],
    "아": [
        ".###.#.",
        "#..#.#.",
        "#..#.#.",
        "#..#.##",
        "#..#.#.",
        ".###.#.",
        ".....#.",
        ".....#.",
        ".......",
    ],
    "름": [
        ".#####.",
        ".....#.",
        ".#####.",
        ".#.....",
        ".#####.",
        "#######",
        ".#####.",
        ".#...#.",
        ".#####.",
    ],
    "마": [
        "####.#.",
        "#..#.#.",
        "#..#.#.",
        "#..#.##",
        "#..#.#.",
        "####.#.",
        ".....#.",
        ".....#.",
        ".......",
    ],
    "트": [
        ".#####.",
        ".#.....",
        ".#####.",
        ".#.....",
        ".#####.",
        ".......",
        "#######",
        ".......",
        ".......",
    ],
    "별": [
        "#..#...#",
        "####.###",
        "#..#...#",
        "####.###",
        ".######.",
        "......#.",
        ".######.",
        ".#......",
        ".######.",
    ],
    "빛": [
        "#..#..#",
        "####..#",
        "#..#..#",
        "####..#",
        "...#...",
        ".#####.",
        "...#...",
        ".#...#.",
        "#.....#",
    ],
    "시": [
        "..#...#",
        "..#...#",
        ".#.#..#",
        ".#.#..#",
        "#...#.#",
        "#...#.#",
        "......#",
        "......#",
        ".......",
    ],
    "네": [
        "#....#.#",
        "#....#.#",
        "#....#.#",
        "#...####",
        "#....#.#",
        "####.#.#",
        ".....#.#",
        ".....#.#",
        "........",
    ],
    "초": [
        "..###..",
        ".#####.",
        "...#...",
        ".#...#.",
        "#.....#",
        "...#...",
        "#######",
        ".......",
        ".......",
    ],
    "등": [
        ".#####.",
        ".#.....",
        ".#####.",
        ".......",
        "#######",
        ".......",
        ".#####.",
        ".#...#.",
        ".#####.",
    ],
    "교": [
        ".#####.",
        ".....#.",
        ".....#.",
        ".....#.",
        "..#.#..",
        "..#.#..",
        "#######",
        ".......",
        ".......",
    ],
    "성": [
        "..#....#",
        ".#.#...#",
        ".#.#.###",
        "#...#..#",
        "#...#..#",
        "........",
        ".#####..",
        ".#...#..",
        ".#####..",
    ],
    "실": [
        "..#...#",
        ".#.#..#",
        "#...#.#",
        "#...#.#",
        ".#####.",
        ".....#.",
        ".#####.",
        ".#.....",
        ".#####.",
    ],
    "정": [
        "#####..#",
        "..#....#",
        ".#.#.###",
        "#...#..#",
        ".......#",
        "........",
        ".#####..",
        ".#...#..",
        ".#####..",
    ],
    "밀": [
        "####..#",
        "#..#..#",
        "#..#..#",
        "####..#",
        ".#####.",
        ".....#.",
        ".#####.",
        ".#.....",
        ".#####.",
    ],
}

MINI_5X6: dict[str, list[str]] = {
    "응": [
        ".###.",
        "#...#",
        "#####",
        ".###.",
        "#...#",
        ".###.",
    ],
    "급": [
        "####.",
        "...#.",
        "#####",
        "#..#.",
        "####.",
        "####.",
    ],
    "실": [
        ".#..#",
        "#.#.#",
        "....#",
        "####.",
        "...#.",
        "####.",
    ],
    "특": [
        "####.",
        "#....",
        "####.",
        "#####",
        ".####",
        "....#",
    ],
    "가": [
        "###.#",
        "..#.#",
        "..###",
        ".#..#",
        "#...#",
        "....#",
    ],
    "신": [
        ".#..#",
        "#.#.#",
        "#.#.#",
        "....#",
        ".#...",
        ".####",
    ],
    "선": [
        ".#..#",
        "#.#.#",
        "#.##.",
        "....#",
        ".#...",
        ".####",
    ],
    "세": [
        ".#.#.",
        "#..##",
        "#..#.",
        "#..#.",
        "...#.",
        "...#.",
    ],
    "일": [
        ".##.#",
        "#.#.#",
        ".##.#",
        ".#...",
        ".####",
        ".....",
    ],
    "과": [
        "###.#",
        "..#.#",
        "..#.#",
        ".#.##",
        "####.",
        "...#.",
    ],
    "매": [
        "##.##",
        "#.#.#",
        "##.##",
        "...##",
        "...##",
        ".....",
    ],
    "표": [
        "#####",
        ".#.#.",
        ".#.#.",
        "#####",
        "..#..",
        "#####",
    ],
    "배": [
        "#.#.#",
        "###.#",
        "#.#.#",
        "###.#",
        "....#",
        "....#",
    ],
    "움": [
        ".###.",
        "#...#",
        ".###.",
        "#####",
        "..#..",
        ".###.",
    ],
    "터": [
        "###.#",
        "#...#",
        "###.#",
        "#..##",
        "###.#",
        "....#",
    ],
}


def draw_text_9(
    cv: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: Color,
    shadow: Color | None = None,
    gap: int = 1,
) -> int:
    cx = x0
    for ch in text:
        if ch == " ":
            cx += 3
            continue
        rows = GLYPHS_9[ch]
        w = cv.bitmap(cx, y0, rows, fg, shadow=shadow)
        cx += w + gap
    return cx - gap


def draw_mini_h(
    cv: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: Color,
    shadow: Color | None = None,
    gap: int = 1,
) -> int:
    cx = x0
    for ch in text:
        rows = MINI_5X6[ch]
        w = cv.bitmap(cx, y0, rows, fg, shadow=shadow)
        cx += w + gap
    return cx - gap


def draw_hvac_unit(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Draw a 3/4 rooftop industrial chiller / condenser unit with circular fan."""
    cv.rect(x0 + 2, y0 + 2, x0 + w + 1, y0 + h, C("concrete", 1))
    cv.box(x0, y0, x0 + w - 1, y0 + h - 1, C("steel", 1), C("coolwhite", 4))
    cv.hline(x0 + 1, x0 + w - 2, y0 + 1, C("white", 6))
    cv.hline(x0 + 1, x0 + w - 2, y0 + h - 2, C("steel", 3))
    # Dark circular fan grille on top plane
    fx0 = x0 + 2
    fx1 = x0 + min(w - 4, h - 1)
    fy0 = y0 + 2
    fy1 = y0 + h - 3
    cv.rect(fx0, fy0, fx1, fy1, C("kuro", 1))
    cv.p(fx0, fy0, C("coolwhite", 4))
    cv.p(fx1, fy0, C("coolwhite", 4))
    cv.p(fx0, fy1, C("coolwhite", 4))
    cv.p(fx1, fy1, C("coolwhite", 4))
    mx = (fx0 + fx1) // 2
    my = (fy0 + fy1) // 2
    cv.hline(fx0 + 1, fx1 - 1, my, C("steel", 4))
    cv.vline(mx, fy0 + 1, fy1 - 1, C("steel", 4))
    cv.p(mx, my, C("steel", 6))
    # Side louver & status LED
    if x0 + w - 3 > fx1 + 1:
        for ly in range(y0 + 3, y0 + h - 2, 2):
            cv.hline(fx1 + 2, x0 + w - 3, ly, C("steel", 2))
        cv.p(x0 + w - 3, y0 + 2, C("teal", 4))


def draw_planter(cv: Canvas, x0: int, x1: int, y_base: int, flowers: Color | None = None) -> None:
    """Draw a manicured Korean street/plaza shrub planter anchored at y_base."""
    cv.rect(x0, y_base - 3, x1, y_base, C("stone", 4))
    cv.hline(x0 - 1, x1 + 1, y_base - 4, C("stone", 6))
    cv.vline(x0, y_base - 3, y_base, C("stone", 2))
    cv.vline(x1, y_base - 3, y_base, C("stone", 2))
    cv.hline(x0, x1, y_base, C("stone", 1))
    # Rounded lush shrub foliage
    cv.rect(x0 + 1, y_base - 7, x1 - 1, y_base - 5, C("foliage", 3))
    cv.hline(x0 + 2, x1 - 2, y_base - 8, C("foliage", 5))
    for fx in range(x0 + 2, x1 - 1, 3):
        cv.p(fx, y_base - 7, C("foliage", 5))
        cv.p(fx + 1, y_base - 6, C("foliage", 4))
        cv.p(fx, y_base - 5, C("foliage", 2))
    if flowers is not None:
        for fx in range(x0 + 3, x1 - 2, 4):
            cv.p(fx, y_base - 7, flowers)


# ==============================================================================
# 1. mc-bld-kr-hospital.png (96x160, 6x10 tiles) — 버들종합병원
# ==============================================================================
def build_hospital() -> Canvas:
    cv = Canvas(96, 160)

    # Right-side 3/4 building drop shadow & ground contact shadow
    cv.rect(91, 14, 94, 158, C("pavement", 0))
    cv.hline(3, 94, 159, C("pavement", 0))

    # --- 3/4 ROOF PLANE (y=6..45, ~28% height + elevator penthouse y=1..18) ---
    # Rear & side parapets (x=3..90, y=6..45)
    cv.box(3, 6, 90, 45, C("coolwhite", 1), C("concrete", 4))
    cv.hline(4, 89, 7, C("white", 6))
    cv.hline(5, 88, 8, C("coolwhite", 3))
    cv.hline(5, 88, 9, C("concrete", 2))
    # Side parapet thickness (3px each side)
    for sx, hi, sh in ((3, C("white", 6), C("coolwhite", 3)), (88, C("coolwhite", 5), C("coolwhite", 1))):
        cv.vline(sx, 6, 45, C("coolwhite", 0))
        cv.vline(sx + 1, 7, 44, hi)
        cv.vline(sx + 2, 8, 44, sh)

    # Roof deck texture & expansion joints (x=6..87, y=10..44)
    for ry in range(10, 45):
        for rx in range(6, 88):
            h = _hnoise(rx, ry, 11)
            c = C("concrete", 4) if h > 90 else (C("concrete", 5) if h < 28 else C("concrete", 3))
            cv.p(rx, ry, c)
    for gx in (26, 52, 72):
        cv.vline(gx, 10, 44, C("concrete", 2))
    cv.hline(6, 87, 26, C("concrete", 2))

    # Left Roof Medical Radio / Telemetry Mast (x=8..11, y=2..11)
    cv.vline(9, 2, 11, C("steel", 4))
    cv.hline(7, 11, 4, C("steel", 5))
    cv.p(9, 2, C("red", 4))

    # Circular Emergency Helipad Ring (center cx=30, cy=27, rx=19, ry=14, NO English letters!)
    cx_h, cy_h = 30, 27
    for ry in range(11, 44):
        for rx in range(9, 52):
            dx = (rx - cx_h) / 19.0
            dy = (ry - cy_h) / 14.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.04:
                if 0.80 <= d2 <= 1.04:
                    # Crisp safety yellow outer helipad circle
                    cv.p(rx, ry, C("yellow", 5) if ry < cy_h else C("yellow", 4))
                elif 0.50 <= d2 < 0.62:
                    # Inner white target ring
                    cv.p(rx, ry, C("white", 6))
                else:
                    # Dark tarmac landing pad
                    cv.p(rx, ry, C("tarmac", 2) if _hnoise(rx, ry, 17) > 80 else C("tarmac", 1))

    # Central Helipad Cross Symbol (white cross outline + red/green medical cross core, zero text!)
    cv.rect(cx_h - 2, cy_h - 6, cx_h + 2, cy_h + 6, C("white", 6))
    cv.rect(cx_h - 7, cy_h - 2, cx_h + 7, cy_h + 2, C("white", 6))
    cv.rect(cx_h - 1, cy_h - 5, cx_h + 1, cy_h + 5, C("red", 4))
    cv.rect(cx_h - 5, cy_h - 1, cx_h + 5, cy_h + 1, C("red", 4))
    cv.p(cx_h, cy_h, C("white", 6))
    # 8 Helipad perimeter inset lights (green & amber)
    for lx, ly, lc in (
        (cx_h, cy_h - 14, C("green", 5)),
        (cx_h, cy_h + 14, C("green", 5)),
        (cx_h - 19, cy_h, C("green", 5)),
        (cx_h + 19, cy_h, C("green", 5)),
        (cx_h - 13, cy_h - 10, C("yellow", 5)),
        (cx_h + 13, cy_h - 10, C("yellow", 5)),
        (cx_h - 13, cy_h + 10, C("yellow", 5)),
        (cx_h + 13, cy_h + 10, C("yellow", 5)),
    ):
        cv.p(lx, ly, lc)

    # Right Rooftop Elevator Penthouse (x=66..86, y=1..19) & HVAC Chiller Bank (x=54..85, y=21..41)
    cv.rect(68, 8, 87, 20, C("concrete", 1))
    cv.box(65, 1, 86, 5, C("teal", 1), C("teal", 4))
    cv.hline(66, 85, 2, C("teal", 5))
    cv.box(66, 5, 85, 19, C("coolwhite", 1), C("coolwhite", 5))
    cv.vline(67, 6, 18, C("white", 6))
    # Penthouse steel door + medical emblem + red obstacle beacon
    cv.box(72, 10, 77, 19, C("steel", 1), C("steel", 3))
    cv.p(76, 14, C("white", 6))
    cv.p(84, 1, C("red", 4))

    # Silver sheet-metal air ducts connecting penthouse to twin HVAC chillers
    cv.rect(58, 14, 66, 17, C("steel", 4))
    cv.hline(58, 66, 14, C("steel", 6))
    cv.vline(59, 17, 22, C("steel", 4))
    draw_hvac_unit(cv, 54, 22, 14, 10)
    draw_hvac_unit(cv, 70, 22, 15, 10)
    draw_hvac_unit(cv, 56, 34, 24, 9)

    # --- PARAPET CORNICE & HOSPITAL FASCIA SIGNBOARD ("버들종합병원", y=45..58) ---
    cv.hline(2, 91, 45, C("teal", 5))
    cv.hline(2, 91, 46, C("teal", 3))
    cv.box(5, 47, 88, 58, C("teal", 2), C("white", 6))
    cv.hline(6, 87, 48, C("white", 6))
    cv.hline(6, 87, 57, C("coolwhite", 4))
    # Crisp Green & Red Medical Cross Emblem on left (x=9..19, y=48..57)
    cv.box(9, 48, 19, 57, C("teal", 4), C("coolwhite", 5))
    cv.rect(13, 49, 15, 56, C("green", 3))
    cv.rect(10, 51, 18, 54, C("green", 3))
    cv.rect(13, 50, 15, 55, C("green", 4))
    cv.rect(13, 51, 15, 54, C("red", 4))
    cv.hline(12, 16, 52, C("red", 4))
    cv.p(14, 52, C("white", 6))
    draw_text_9(cv, 24, 48, "버들종합병원", C("navy", 1), shadow=C("coolwhite", 3), gap=1)

    # --- CLEAN WHITE & MINT-TEAL GLASS 6-STORY WARD FACADE (y=59..159) ---
    cv.rect(3, 59, 90, 158, C("white", 5))
    # Subtle exterior porcelain tile joints & vertical pilasters
    for wx in (3, 25, 46, 68, 88):
        cv.rect(wx, 59, wx + 2, 130, C("white", 6) if wx < 88 else C("coolwhite", 3))
    cv.vline(3, 59, 158, C("coolwhite", 1))
    cv.vline(4, 59, 158, C("white", 6))
    cv.vline(89, 59, 158, C("coolwhite", 2))
    cv.vline(90, 59, 158, C("coolwhite", 0))

    # Vertical Mint-Teal Architectural Accent Fins on outer columns
    cv.vline(6, 60, 128, C("teal", 4))
    cv.vline(87, 60, 128, C("teal", 3))

    # 6 Stories: 6F (60..71), 5F (72..83), 4F (84..95), 3F (96..107), 2F Outpatient (108..124), 1F Lobby (125..159)
    ward_floors = [60, 72, 84, 96, 108]
    window_bays = [(8, 24), (28, 45), (49, 67), (71, 86)]
    for f_idx, fy in enumerate(ward_floors):
        win_h = 8 if f_idx < 4 else 11
        # Mint-teal spandrel band under each floor
        sp_y = fy + win_h + 1
        cv.hline(6, 87, sp_y, C("teal", 4) if f_idx < 4 else C("teal", 3))
        cv.hline(5, 88, sp_y + 1, C("white", 6))
        cv.hline(4, 89, sp_y + 2, C("coolwhite", 2))
        if f_idx == 4:
            cv.hline(5, 88, sp_y + 3, C("teal", 2))

        for b_idx, (bx0, bx1) in enumerate(window_bays):
            cv.box(bx0, fy, bx1, fy + win_h, C("teal", 2), C("glass", 3))
            # Mint-teal reflective curtain glass + sunlit diagonal streaks
            for gy in range(fy + 1, fy + win_h):
                for gx in range(bx0 + 1, bx1):
                    diag = (gx + gy + f_idx * 3) % 11
                    if diag in (0, 1):
                        gc = C("glass", 5)
                    elif diag == 2:
                        gc = C("teal", 5)
                    elif gy <= fy + 2:
                        gc = C("glass", 2)
                    else:
                        gc = C("glass", 4)
                    cv.p(gx, gy, gc)
            # Hospital ward privacy curtains & warm indoor light hints
            if (f_idx + b_idx) % 2 == 0:
                cv.rect(bx0 + 1, fy + 1, bx0 + 3, fy + win_h - 1, C("white", 5))
                cv.vline(bx0 + 2, fy + 1, fy + win_h - 1, C("coolwhite", 3))
                cv.hline(bx0 + 5, bx1 - 4, fy + 1, C("cream", 6))
            else:
                cv.rect(bx1 - 3, fy + 1, bx1 - 1, fy + win_h - 1, C("white", 5))
                cv.hline(bx0 + 3, bx1 - 5, fy + win_h - 2, C("teal", 5))
            # Center aluminum mullion
            mx = (bx0 + bx1) // 2
            cv.vline(mx, fy + 1, fy + win_h - 1, C("coolwhite", 4))
            cv.hline(bx0, bx1, fy + win_h, C("coolwhite", 5))

    # --- 1F EMERGENCY & MAIN CANOPY ENTRANCE (dx=2..3 -> x=32..63, y=125..159) ---
    cv.rect(4, 125, 89, 158, C("coolwhite", 4))
    cv.rect(4, 153, 89, 158, C("stone", 3))

    # Left 1F Bay (x=6..27): Medical Cross Totem Sign + Reception Window + Shrub Planter
    cv.box(7, 130, 14, 152, C("teal", 2), C("white", 6))
    cv.rect(8, 131, 13, 137, C("teal", 3))
    # Small white/red cross on totem
    cv.vline(10, 132, 136, C("white", 6))
    cv.vline(11, 132, 136, C("white", 6))
    cv.hline(9, 12, 134, C("white", 6))
    for ty in (140, 143, 146, 149):
        cv.hline(9, 12, ty, C("teal", 3))
    # Left 1F reception window (x=16..27, y=132..149)
    cv.box(16, 132, 27, 149, C("teal", 1), C("glass", 3))
    cv.hline(17, 26, 133, C("cream", 6))
    cv.rect(18, 143, 25, 148, C("white", 5))
    draw_planter(cv, 7, 26, 158, flowers=C("white", 6))

    # Right 1F Bay (x=67..87): Hospital Pharmacy / Waiting Lounge Window + Shrub Planter
    cv.box(68, 132, 86, 149, C("teal", 1), C("cream", 5))
    cv.hline(69, 85, 133, C("white", 6))
    # Waiting room seats & indoor plant
    for sx in (70, 74, 78):
        cv.rect(sx, 143, sx + 2, 147, C("teal", 4))
    cv.rect(82, 141, 84, 147, C("foliage", 4))
    cv.vline(77, 133, 148, C("coolwhite", 4))
    draw_planter(cv, 69, 86, 158, flowers=C("pink", 4))

    # Central Projecting 3/4 Emergency & Main Canopy (x=28..67, y=126..137, core dx=2..3 = x=32..63)
    # Canopy 3/4 top deck (y=126..130)
    cv.rect(29, 126, 66, 130, C("teal", 4))
    cv.hline(29, 66, 126, C("teal", 5))
    cv.vline(38, 127, 130, C("teal", 3))
    cv.vline(57, 127, 130, C("teal", 3))
    # Canopy front fascia (y=131..138) with red cross + crisp mini Hangul "응급실"
    cv.box(28, 130, 67, 138, C("teal", 1), C("white", 6))
    cv.hline(29, 66, 137, C("coolwhite", 3))
    # Red emergency cross icon (x=33..39, y=131..137)
    cv.rect(35, 131, 37, 137, C("red", 3))
    cv.rect(33, 133, 39, 135, C("red", 3))
    cv.p(36, 134, C("white", 6))
    draw_mini_h(cv, 43, 131, "응급실", C("red", 3), shadow=C("coolwhite", 4), gap=1)
    # Under-canopy warm LED soffit strip & steel support pillars
    cv.hline(30, 65, 139, C("yellow", 5))
    cv.rect(29, 139, 31, 158, C("steel", 4))
    cv.vline(29, 139, 158, C("steel", 2))
    cv.rect(64, 139, 66, 158, C("steel", 3))
    cv.vline(66, 139, 158, C("steel", 1))

    # Automatic Sliding Double Glass Entrance Doors flush to y=159 (x=32..63 = dx=2..3!)
    cv.box(32, 140, 63, 158, C("steel", 2), C("glass", 2))
    # Side fixed glass panels (33..38, 57..62) & center sliding doors (39..47, 48..56)
    for px0, px1 in ((33, 38), (39, 47), (48, 56), (57, 62)):
        cv.box(px0, 141, px1, 157, C("steel", 4), C("glass", 3))
        for gy in range(142, 157):
            for gx in range(px0 + 1, px1):
                if (gx + gy) % 9 in (0, 1):
                    cv.p(gx, gy, C("glass", 6))
                elif gy < 145:
                    cv.p(gx, gy, C("cream", 5))
        # Safety mint/red waist decal line
        cv.hline(px0 + 1, px1 - 1, 149, C("teal", 4))
    cv.vline(47, 141, 157, C("steel", 1))
    cv.vline(48, 141, 157, C("steel", 5))
    # Medical cross decals on center sliding panes
    for dcx in (43, 52):
        cv.hline(dcx - 1, dcx + 1, 149, C("white", 6))
        cv.vline(dcx, 148, 150, C("white", 6))
    # Wheelchair-accessible dark stone threshold + yellow tactile strip flush at y=158..159 (x=32..63)
    cv.hline(32, 63, 158, C("yellow", 4))
    cv.hline(32, 63, 159, C("tarmac", 1))

    return cv


# ==============================================================================
# 2. mc-bld-kr-univhospital.png (112x160, 7x10 tiles) — 대한대학병원
# ==============================================================================
def build_univhospital() -> Canvas:
    cv = Canvas(112, 160)

    # Right drop shadow & ground contact shadow
    cv.rect(107, 16, 110, 158, C("pavement", 0))
    cv.hline(3, 110, 159, C("pavement", 0))

    # --- STEPPED 3/4 ROOF GARDEN & CENTRAL MECHANICAL PENTHOUSE (y=1..48, ~30% height) ---
    # Left & Right Wing Roof Terraces (x=4..106, y=10..46)
    cv.box(4, 10, 106, 46, C("stone", 1), C("concrete", 4))
    cv.hline(5, 105, 11, C("stone", 6))
    cv.hline(6, 104, 12, C("stone", 3))
    for sx, hi in ((4, C("stone", 6)), (104, C("stone", 4))):
        cv.vline(sx, 10, 46, C("stone", 1))
        cv.vline(sx + 1, 11, 45, hi)
        cv.vline(sx + 2, 12, 45, C("stone", 3))

    # Paved roof promenade across terrace (x=7..103, y=13..45)
    for ry in range(13, 46):
        for rx in range(7, 104):
            c = C("stone", 5) if (rx // 6 + ry // 5) % 2 == 0 else C("concrete", 5)
            if _hnoise(rx, ry, 23) < 25:
                c = C("concrete", 4)
            cv.p(rx, ry, c)

    # Left Roof Healing Garden (x=9..31, y=15..42): lush lawn, trees, flowerbeds, cedar pergola bench
    cv.box(9, 15, 31, 42, C("stone", 3), C("lawn", 3))
    for gy in range(16, 42):
        for gx in range(10, 31):
            h = _hnoise(gx, gy, 31)
            cv.p(gx, gy, C("lawn", 4) if h > 150 else (C("lawn", 2) if h < 50 else C("lawn", 3)))
    # Stepping stone path inside garden
    cv.rect(19, 16, 22, 41, C("stone", 6))
    for py in range(18, 41, 4):
        cv.hline(19, 22, py, C("stone", 4))
    # Rounded ornamental rooftop trees & pink/yellow blooms
    for tx, ty in ((14, 21), (14, 34), (27, 23)):
        cv.rect(tx - 3, ty - 2, tx + 3, ty + 2, C("foliage", 3))
        cv.rect(tx - 2, ty - 3, tx + 2, ty + 1, C("foliage", 5))
        cv.p(tx - 1, ty - 2, C("foliage", 6))
        cv.p(tx + 2, ty + 2, C("foliage", 1))
    for fx, fy, fc in ((25, 34, C("pink", 4)), (28, 36, C("yellow", 5)), (26, 38, C("pink", 5))):
        cv.rect(fx - 1, fy - 1, fx + 1, fy + 1, C("foliage", 4))
        cv.p(fx, fy - 1, fc)
    # Cedar garden bench (x=24..29, y=28..31)
    cv.hline(24, 29, 28, C("cedar", 5))
    cv.hline(24, 29, 30, C("cedar", 6))
    cv.hline(24, 29, 31, C("wood", 2))

    # Central Grand Mechanical Penthouse (x=34..76, y=1..27, stepped 3/4 massing)
    cv.rect(37, 10, 79, 29, C("stone", 2))
    # Penthouse upper roof slab (y=1..12)
    cv.box(34, 1, 76, 12, C("navy", 1), C("coolwhite", 4))
    cv.hline(35, 75, 2, C("white", 6))
    # Twin cooling tower fan rings on penthouse roof (x=40..51, 59..70, y=3..10)
    for fcx in (45, 65):
        cv.box(fcx - 5, 3, fcx + 5, 10, C("steel", 2), C("kuro", 1))
        cv.hline(fcx - 4, fcx + 4, 6, C("steel", 4))
        cv.vline(fcx, 4, 9, C("steel", 4))
        cv.p(fcx, 6, C("steel", 6))
    # Penthouse front facade (y=12..27) with acoustic louvers & service doors
    cv.box(35, 12, 75, 27, C("stone", 2), C("stone", 5))
    cv.hline(36, 74, 13, C("stone", 6))
    for lx0, lx1 in ((38, 50), (60, 72)):
        cv.box(lx0, 15, lx1, 24, C("steel", 1), C("steel", 3))
        for ly in range(17, 24, 2):
            cv.hline(lx0 + 1, lx1 - 1, ly, C("kuro", 2))
    cv.box(53, 16, 57, 27, C("navy", 1), C("steel", 4))
    cv.p(56, 21, C("white", 6))

    # Front central terrace garden planters in front of penthouse (y=31..42, x=36..74)
    cv.box(36, 33, 52, 42, C("stone", 3), C("foliage", 4))
    cv.hline(38, 50, 34, C("foliage", 5))
    cv.p(41, 36, C("yellow", 5))
    cv.p(47, 38, C("white", 6))
    cv.box(58, 33, 74, 42, C("stone", 3), C("foliage", 4))
    cv.hline(60, 72, 34, C("foliage", 5))
    cv.p(63, 37, C("pink", 4))
    cv.p(69, 36, C("yellow", 5))

    # Right Wing Roof Garden + Mechanical Chiller Bay (x=79..101, y=15..42)
    draw_hvac_unit(cv, 80, 15, 20, 11)
    cv.box(80, 29, 101, 42, C("stone", 3), C("lawn", 3))
    cv.rect(82, 31, 88, 37, C("foliage", 4))
    cv.hline(83, 87, 30, C("foliage", 5))
    cv.hline(91, 98, 33, C("cedar", 5))
    cv.hline(91, 98, 35, C("cedar", 6))
    cv.p(94, 39, C("pink", 4))

    # --- STEPPED CORNICE & PRESTIGIOUS CREST SIGNBOARD ("대한대학병원", y=46..59) ---
    # Wing cornices (x=3..31, 79..107 at y=47..49)
    cv.hline(3, 107, 47, C("stone", 6))
    cv.hline(3, 107, 48, C("stone", 4))
    cv.hline(4, 106, 49, C("stone", 1))

    # Central Raised Atrium Crown & Signboard (x=21..89, y=45..59)
    cv.box(21, 45, 89, 59, C("stone", 6), C("navy", 1))
    cv.box(22, 46, 88, 58, C("blue", 4), C("navy", 2))
    cv.hline(23, 87, 47, C("blue", 3))
    # University Medical Cross Crest Shield (x=25..35, y=47..57)
    cv.rect(26, 48, 34, 55, C("white", 6))
    cv.hline(27, 33, 56, C("white", 6))
    cv.hline(29, 31, 57, C("yellow", 4))
    # Laurel gold wreath border pixels + blue/red medical cross inside shield
    cv.vline(25, 49, 54, C("yellow", 4))
    cv.vline(35, 49, 54, C("yellow", 4))
    cv.rect(29, 49, 31, 55, C("blue", 3))
    cv.rect(27, 51, 33, 53, C("blue", 3))
    cv.vline(30, 50, 54, C("red", 4))
    cv.hline(28, 32, 52, C("red", 4))
    draw_text_9(cv, 38, 48, "대한대학병원", C("white", 6), shadow=C("navy", 0), gap=1)

    # --- PALE GRANITE WINGS + GRAND BLUE GLASS CURTAIN-WALL CENTER (y=50..158) ---
    # Left Granite Wing (x=4..31) & Right Granite Wing (x=79..106)
    for wx0, wx1, shade in ((4, 31, 0), (79, 106, 1)):
        base_c = C("stone", 5) if shade == 0 else C("stone", 4)
        cv.rect(wx0, 50, wx1, 158, base_c)
        # Ashlar granite horizontal courses
        for gy in range(54, 130, 6):
            cv.hline(wx0 + 1, wx1 - 1, gy, C("stone", 4 if shade == 0 else 3))
            cv.hline(wx0 + 1, wx1 - 1, gy + 1, C("stone", 6 if shade == 0 else 5))
        # Outer pilaster moldings
        cv.vline(wx0, 50, 158, C("stone", 1))
        cv.vline(wx1, 50, 158, C("stone", 1))
        if shade == 0:
            cv.vline(wx0 + 1, 50, 158, C("stone", 6))
        else:
            cv.vline(wx1 - 1, 50, 158, C("stone", 2))

        # 5 Upper Floors of Recessed Paired Granite Wing Windows (y=61..126)
        for fy in (61, 74, 87, 100, 113):
            for bx0, bx1 in ((wx0 + 4, wx0 + 12), (wx0 + 15, wx0 + 23)):
                cv.box(bx0, fy, bx1, fy + 9, C("stone", 2), C("glass", 3))
                for gy in range(fy + 1, fy + 9):
                    for gx in range(bx0 + 1, bx1):
                        cv.p(gx, gy, C("glass", 5) if (gx + gy) % 7 == 0 else C("blue", 3))
                cv.hline(bx0 + 1, bx1 - 1, fy + 1, C("glass", 1))
                cv.vline((bx0 + bx1) // 2, fy + 1, fy + 8, C("coolwhite", 4))
                cv.hline(bx0 - 1, bx1 + 1, fy + 9, C("stone", 6))

    # Grand Blue Glass Curtain-Wall Center Atrium (x=31..79, y=60..128)
    cv.box(31, 60, 79, 128, C("navy", 1), C("blue", 2))
    # Granite structural piers framing center curtain-wall (x=31..33, 77..79)
    cv.rect(31, 60, 33, 128, C("coolwhite", 5))
    cv.vline(31, 60, 128, C("stone", 2))
    cv.rect(77, 60, 79, 128, C("coolwhite", 3))
    cv.vline(79, 60, 128, C("stone", 1))

    # Reflective Blue Curtain-Wall Glass Grid (x=34..76, y=61..127)
    for gy in range(61, 128):
        is_spandrel = (gy - 61) % 13 in (11, 12)
        for gx in range(34, 77):
            if is_spandrel:
                cv.p(gx, gy, C("navy", 2) if (gy - 61) % 13 == 11 else C("blue", 1))
            else:
                diag = (gx + gy) % 14
                if diag in (0, 1):
                    cv.p(gx, gy, C("glass", 6))
                elif diag in (2, 3):
                    cv.p(gx, gy, C("blue", 5))
                elif 48 <= gx <= 62 and (gy - 61) % 13 in (7, 8, 9):
                    # Warm illuminated interior skybridge walkway inside atrium
                    cv.p(gx, gy, C("cream", 5) if (gy - 61) % 13 < 9 else C("cedar", 4))
                else:
                    cv.p(gx, gy, C("blue", 3) if gx < 56 else C("blue", 2))
    # Crisp vertical silver-white aluminum curtain-wall mullions
    for mx in (42, 50, 55, 60, 68):
        cv.vline(mx, 61, 127, C("coolwhite", 4))
    for sy in range(72, 127, 13):
        cv.hline(34, 76, sy, C("coolwhite", 5))

    # --- 1F MONUMENTAL COLONNADE & REVOLVING/AUTOMATIC LOBBY ENTRANCE (dx=3 -> x=48..63) ---
    cv.rect(5, 129, 105, 158, C("stone", 4))
    cv.rect(5, 152, 105, 158, C("stone", 2))

    # Left & Right 1F Wing Windows + Lush Pine/Boxwood Plaza Planters
    for wx0, wx1, flw in ((8, 27, C("yellow", 5)), (83, 102, C("pink", 4))):
        cv.box(wx0, 133, wx1, 149, C("stone", 1), C("cream", 5))
        cv.hline(wx0 + 1, wx1 - 1, 134, C("white", 6))
        cv.vline((wx0 + wx1) // 2, 134, 148, C("stone", 4))
        cv.rect(wx0 + 3, 142, wx1 - 3, 147, C("blue", 4))
        draw_planter(cv, wx0, wx1, 158, flowers=flw)

    # Grand Projecting Granite & Blue-Glass Canopy Portico (x=29..81, y=128..137)
    cv.rect(30, 128, 80, 131, C("blue", 4))
    cv.hline(30, 80, 128, C("glass", 6))
    cv.box(29, 131, 81, 137, C("stone", 1), C("stone", 6))
    cv.hline(30, 80, 134, C("blue", 3))
    cv.hline(30, 80, 136, C("stone", 4))
    # Warm lobby soffit cove lighting
    cv.hline(33, 77, 138, C("yellow", 5))
    cv.hline(34, 76, 139, C("cream", 6))

    # Monumental Granite Columns framing lobby (x=31..34 and x=76..79)
    for cx0 in (31, 76):
        cv.rect(cx0, 138, cx0 + 3, 158, C("stone", 5))
        cv.vline(cx0, 138, 158, C("stone", 2))
        cv.vline(cx0 + 1, 138, 158, C("stone", 6))

    # Wide Automatic Side Pass Doors + Central Curved Revolving Glass Drum at dx=3 (x=48..63)!
    cv.box(35, 140, 75, 158, C("steel", 2), C("glass", 2))
    # Warm golden atrium lobby glow behind glass
    cv.rect(36, 141, 74, 146, C("cream", 5))
    # Left automatic pass door (x=37..46) & Right automatic pass door (x=64..73)
    for ax0, ax1 in ((37, 46), (64, 73)):
        cv.box(ax0, 141, ax1, 157, C("steel", 4), C("glass", 3))
        for gy in range(142, 157):
            cv.p(ax0 + 2 + (gy % 5), gy, C("glass", 6))
        cv.hline(ax0 + 1, ax1 - 1, 150, C("blue", 4))

    # Central Cylindrical Revolving Door Portal right across dx=3 (x=47..63, y=140..158)
    cv.box(47, 140, 63, 158, C("yellow", 4), C("glass", 3))
    # Curved drum cornice top (y=140..142) in brushed brass/steel
    cv.hline(48, 62, 140, C("yellow", 5))
    cv.hline(47, 63, 141, C("yellow", 3))
    # 3D Revolving glass wings inside cylinder (x=48..62, y=142..157)
    for gy in range(142, 158):
        for gx in range(48, 63):
            if gx in (48, 62):
                cv.p(gx, gy, C("glass", 1))
            elif gx in (49, 50):
                cv.p(gx, gy, C("glass", 5))
            elif gx == 55:
                # Central revolving spindle
                cv.p(gx, gy, C("yellow", 4))
            elif gx in (52, 58):
                # Angled revolving glass door leaf edges
                cv.p(gx, gy, C("white", 6))
            elif gy < 146:
                cv.p(gx, gy, C("cream", 5))
            else:
                cv.p(gx, gy, C("glass", 4) if gx < 55 else C("glass", 2))
    # Brass push bars on revolving wings
    cv.hline(50, 52, 150, C("yellow", 5))
    cv.hline(58, 60, 150, C("yellow", 5))
    # Wide dark granite welcome mat flush at y=158..159 centered on dx=3 (x=44..66)
    cv.hline(42, 68, 158, C("stone", 5))
    cv.hline(44, 66, 159, C("tarmac", 0))

    return cv


# ==============================================================================
# 3. mc-bld-kr-mart.png (112x128, 7x8 tiles) — 한아름마트
# ==============================================================================
def build_mart() -> Canvas:
    cv = Canvas(112, 128)

    # Right drop shadow & ground contact shadow
    cv.rect(107, 12, 110, 126, C("pavement", 0))
    cv.hline(3, 110, 127, C("pavement", 0))

    # --- WIDE 3/4 ROOFTOP PARKING DECK WITH PARKED CARS & CHILLER BANK (y=1..45, ~35% height) ---
    cv.box(3, 6, 106, 45, C("concrete", 1), C("tarmac", 2))
    # Yellow/green hypermarket safety parapet trim at rear & sides
    cv.hline(4, 105, 7, C("yellow", 5))
    cv.hline(4, 105, 8, C("green", 3))
    cv.hline(6, 103, 9, C("tarmac", 0))
    for sx, hi in ((3, C("cream", 6)), (104, C("cream", 4))):
        cv.vline(sx, 6, 45, C("concrete", 1))
        cv.vline(sx + 1, 7, 44, hi)
        cv.vline(sx + 2, 8, 44, C("concrete", 3))

    # Asphalt rooftop parking surface (x=6..103, y=10..44)
    for ry in range(10, 45):
        for rx in range(6, 104):
            h = _hnoise(rx, ry, 41)
            cv.p(rx, ry, C("tarmac", 3) if h > 200 else (C("tarmac", 1) if h < 45 else C("tarmac", 2)))

    # White painted parking stall lines (5 stalls along y=18..34, drive aisle y=35..44)
    stall_xs = [27, 41, 55, 69, 83]
    cv.hline(27, 83, 18, C("yellow", 4))  # wheel-stop curb line
    for sx in stall_xs:
        cv.vline(sx, 18, 33, C("white", 5))
    # Painted yellow directional drive-lane arrow in aisle (x=48..60, y=39..41, pure arrow!)
    cv.hline(48, 59, 40, C("yellow", 4))
    cv.p(57, 38, C("yellow", 4))
    cv.p(58, 39, C("yellow", 4))
    cv.p(58, 41, C("yellow", 4))
    cv.p(57, 42, C("yellow", 4))

    # Top-Left Customer Parking Elevator/Cart Vestibule Penthouse (x=7..24, y=1..19)
    cv.rect(9, 8, 26, 20, C("tarmac", 0))
    cv.box(7, 1, 24, 5, C("green", 1), C("green", 4))
    cv.hline(8, 23, 2, C("green", 5))
    cv.box(8, 5, 23, 19, C("cream", 2), C("cream", 6))
    cv.box(12, 9, 19, 19, C("steel", 2), C("glass", 4))
    cv.vline(15, 10, 18, C("white", 6))

    # Top-Right Refrigeration Chiller Bank (x=85..102, y=3..29)
    draw_hvac_unit(cv, 85, 3, 17, 11)
    draw_hvac_unit(cv, 85, 16, 17, 11)
    # Red/silver refrigerant pipe bridge
    cv.hline(76, 85, 12, C("steel", 5))
    cv.hline(76, 85, 13, C("red", 3))

    # 3 Crisp 3/4 Parked Car Silhouettes in Rooftop Stalls!
    cars = [
        # (x0, y0, body_ramp)
        (30, 20, "white"),   # Stall 1: White Family SUV
        (44, 21, "blue"),    # Stall 2: Cobalt Compact Sedan
        (72, 20, "red"),     # Stall 4: Red Hatchback (Stall 3 open!)
    ]
    for cx0, cy0, cramp in cars:
        # Contact shadow on tarmac
        cv.rect(cx0, cy0 + 2, cx0 + 9, cy0 + 12, C("tarmac", 0))
        # Tires
        for wy in (cy0 + 2, cy0 + 9):
            cv.vline(cx0 - 1, wy, wy + 2, C("kuro", 0))
            cv.vline(cx0 + 8, wy, wy + 2, C("kuro", 0))
        # Car body (8x12)
        cv.box(cx0, cy0, cx0 + 7, cy0 + 11, C(cramp, 1), C(cramp, 4))
        # Rear window (cy0+1..2), 3/4 roof (cy0+3..6), front windshield (cy0+7..8), hood (cy0+9..10)
        cv.rect(cx0 + 1, cy0 + 1, cx0 + 6, cy0 + 2, C("glass", 2))
        cv.rect(cx0 + 1, cy0 + 3, cx0 + 6, cy0 + 6, C(cramp, 5))
        cv.hline(cx0 + 2, cx0 + 5, cy0 + 4, C("white", 6) if cramp == "white" else C(cramp, 5))
        cv.rect(cx0 + 1, cy0 + 7, cx0 + 6, cy0 + 8, C("glass", 3))
        cv.p(cx0 + 2, cy0 + 7, C("glass", 6))
        # Headlights at front bumper (cy0+11)
        cv.p(cx0 + 1, cy0 + 11, C("yellow", 5))
        cv.p(cx0 + 6, cy0 + 11, C("yellow", 5))

    # --- CREAM & WARM YELLOW/GREEN ACCENT FACADE (y=46..127) ---
    # Hypermarket Crown Fascia & Raised Signboard ("한아름마트", y=46..62)
    cv.rect(3, 46, 106, 61, C("yellow", 4))
    cv.hline(3, 106, 46, C("yellow", 5))
    cv.hline(3, 106, 47, C("yellow", 5))
    cv.rect(3, 58, 106, 61, C("green", 3))
    cv.hline(3, 106, 58, C("green", 4))
    cv.hline(3, 106, 61, C("green", 1))
    # Vertical corrugated rib texture on yellow crown wings
    for rx in range(6, 104, 4):
        cv.vline(rx, 48, 57, C("yellow", 3))

    # Central Raised Sign Plaque (x=24..87, y=47..60)
    cv.box(24, 47, 87, 60, C("green", 2), C("white", 6))
    cv.hline(25, 86, 59, C("cream", 4))
    # Harvest Apple / Leaf Emblem (x=28..37, y=49..58)
    cv.rect(29, 52, 35, 57, C("red", 4))
    cv.hline(30, 34, 51, C("red", 4))
    cv.hline(30, 34, 58, C("red", 3))
    cv.p(31, 53, C("white", 6))
    cv.hline(32, 34, 49, C("green", 4))
    cv.hline(33, 35, 50, C("green", 3))
    draw_text_9(cv, 41, 49, "한아름마트", C("green", 1), shadow=C("cream", 4), gap=1)

    # Main Cream Cladding Body (x=4..105, y=62..95)
    cv.rect(4, 62, 105, 95, C("cream", 5))
    for gy in range(66, 95, 5):
        cv.hline(5, 104, gy, C("cream", 4))
        cv.hline(5, 104, gy + 1, C("cream", 6))
    cv.vline(4, 62, 126, C("cream", 1))
    cv.vline(5, 62, 126, C("cream", 6))
    cv.vline(104, 62, 126, C("cream", 3))
    cv.vline(105, 62, 126, C("cream", 1))

    # 4 Colorful Vertical Hanging Sale Banners (현수막, x=8..16, 19..27, 83..91, 94..102, y=65..92)
    banners = [
        (8, C("red", 3), C("yellow", 5), "특", "가", C("white", 6)),
        (19, C("green", 3), C("white", 6), "신", "선", C("yellow", 5)),
        (83, C("orange", 3), C("yellow", 5), "세", "일", C("white", 6)),
        (94, C("blue", 3), C("white", 6), "과", "일", C("yellow", 5)),
    ]
    for bx, bg_c, brd_c, ch1, ch2, fg_c in banners:
        # Steel mounting brackets top & bottom
        cv.hline(bx, bx + 8, 64, C("steel", 2))
        cv.hline(bx, bx + 8, 93, C("steel", 2))
        cv.rect(bx + 1, 66, bx + 9, 93, C("cream", 3))  # shadow on wall
        cv.box(bx, 65, bx + 8, 92, brd_c, bg_c)
        cv.bitmap(bx + 2, 68, MINI_5X6[ch1], fg_c)
        cv.bitmap(bx + 2, 77, MINI_5X6[ch2], fg_c)
        # Decorative sale star / fruit dot at bottom of banner
        cv.hline(bx + 2, bx + 6, 87, brd_c)
        cv.hline(bx + 3, bx + 5, 89, fg_c)

    # Central 2F Food-Court / Mart Cafe Ribbon Window (x=32..78, y=67..90)
    cv.box(32, 67, 78, 90, C("green", 2), C("cream", 6))
    cv.rect(33, 68, 77, 88, C("cream", 4))
    cv.hline(33, 77, 69, C("white", 6))  # bright fluorescent ceiling strip
    # Warm pendant lights & grocery/food-court interior silhouettes
    for px in range(37, 75, 9):
        cv.p(px, 71, C("orange", 4))
        cv.hline(px - 1, px + 1, 72, C("yellow", 5))
        # Cafe tables & shoppers
        cv.hline(px - 2, px + 2, 83, C("cedar", 4))
        cv.p(px - 2, 81, C("green", 3))
        cv.p(px + 2, 81, C("red", 4))
    for mx in (47, 63):
        cv.vline(mx, 68, 89, C("green", 3))
    cv.hline(32, 78, 89, C("yellow", 4))

    # --- 1F SHOPPING-CART BAY, PROMO SHOWCASE & WIDE CENTRAL SLIDING ENTRANCE (dx=3 -> x=48..63) ---
    cv.rect(5, 96, 104, 126, C("stone", 5))
    cv.hline(4, 105, 95, C("green", 3))
    cv.hline(4, 105, 96, C("yellow", 4))
    cv.rect(5, 122, 104, 126, C("stone", 3))

    # Left 1F Bay (x=7..37, y=99..126): Covered Shopping-Cart Bay (카트보관소)
    # Green translucent polycarbonate curved roof (y=99..104)
    cv.hline(8, 36, 99, C("teal", 5))
    cv.rect(7, 100, 37, 103, C("teal", 4))
    cv.hline(7, 37, 104, C("steel", 2))
    # Steel corral rails & dark interior pavement
    cv.rect(8, 105, 36, 125, C("pavement", 2))
    cv.vline(7, 104, 126, C("steel", 4))
    cv.vline(22, 105, 125, C("steel", 4))
    cv.vline(37, 104, 126, C("steel", 3))
    # Two nested rows of silver wire shopping carts with green/yellow handles!
    for row_x in (10, 24):
        for cx in range(row_x, row_x + 10, 3):
            # Green/yellow cart push handle + silver wire basket + dark casters
            cv.vline(cx, 111, 118, C("green", 4) if row_x == 10 else C("yellow", 4))
            cv.rect(cx + 1, 113, cx + 2, 120, C("steel", 5))
            cv.hline(cx + 1, cx + 2, 116, C("steel", 3))
            cv.p(cx + 1, 122, C("kuro", 1))
            cv.p(cx + 2, 122, C("kuro", 1))
    cv.hline(8, 36, 121, C("yellow", 4))  # safety rail across cart corral

    # Central Wide Automatic Sliding Entrance centered on dx=3 (x=39..72, core doors x=46..65, y=97..127)
    # Cheerful green & yellow entrance canopy (x=38..73, y=96..103)
    cv.box(38, 96, 73, 103, C("green", 1), C("green", 3))
    cv.hline(39, 72, 97, C("green", 4))
    cv.hline(39, 72, 101, C("yellow", 4))
    cv.hline(40, 71, 104, C("yellow", 5))  # bright entrance LED strip

    # Wide Bi-Parting Glass Sliding Doors flush to y=127 (dx=3 = x=48..63!)
    cv.box(40, 105, 71, 126, C("steel", 2), C("glass", 2))
    # Fixed side glass (41..46, 65..70) + wide central sliding doors (47..55, 56..64)
    for px0, px1 in ((41, 46), (47, 55), (56, 64), (65, 70)):
        cv.box(px0, 106, px1, 125, C("steel", 4), C("glass", 3))
        # Bright sunlit supermarket interior visible inside central sliding panes
        for gy in range(107, 125):
            for gx in range(px0 + 1, px1):
                if gy < 111:
                    cv.p(gx, gy, C("cream", 6))
                elif (gx + gy) % 8 in (0, 1):
                    cv.p(gx, gy, C("glass", 6))
                elif 48 <= gx <= 63 and 115 <= gy <= 121:
                    # Colorful fruit/aisle display glimpsed inside lobby
                    cv.p(gx, gy, C("orange", 4) if gx < 55 else C("green", 4))
        # Green/yellow safety waist band across glass doors
        cv.hline(px0 + 1, px1 - 1, 116, C("green", 4))
        cv.hline(px0 + 1, px1 - 1, 117, C("yellow", 4))
    cv.vline(55, 106, 125, C("steel", 1))
    cv.vline(56, 106, 125, C("steel", 6))
    # Dark automatic-door mat flush at y=126..127 across dx=3 (x=42..69)
    cv.hline(42, 69, 126, C("green", 2))
    cv.hline(44, 67, 127, C("tarmac", 0))

    # Right 1F Bay (x=75..103, y=99..126): Fresh Fruit Showcase + Customer Storage Lockers
    # Striped green/white awning over fruit showcase (x=75..92, y=99..103)
    for ax in range(75, 93):
        cv.rect(ax, 99, ax, 102, C("green", 4) if (ax // 3) % 2 == 0 else C("white", 6))
        cv.p(ax, 103, C("green", 2))
    cv.box(75, 104, 92, 121, C("green", 2), C("cream", 5))
    # Tiered wooden produce crates (apples, citrus, melons)
    cv.rect(77, 110, 82, 113, C("red", 4))
    cv.rect(84, 110, 90, 113, C("yellow", 4))
    cv.hline(76, 91, 114, C("cedar", 4))
    cv.rect(77, 116, 83, 119, C("foliage", 4))
    cv.rect(85, 116, 90, 119, C("orange", 4))
    cv.hline(76, 91, 120, C("cedar", 3))
    # Customer coin/parcel lockers on far right (x=94..103, y=104..125)
    cv.box(94, 104, 103, 125, C("steel", 2), C("coolwhite", 5))
    cv.vline(98, 105, 124, C("steel", 3))
    for ly in range(108, 124, 4):
        cv.hline(95, 102, ly, C("steel", 3))
    cv.rect(95, 113, 97, 115, C("blue", 4))

    return cv


# ==============================================================================
# 4. mc-bld-kr-cinema.png (96x144, 6x9 tiles) — 별빛시네마
# ==============================================================================
def build_cinema() -> Canvas:
    cv = Canvas(96, 144)

    # Right drop shadow & ground contact shadow
    cv.rect(91, 14, 94, 142, C("pavement", 0))
    cv.hline(3, 94, 143, C("pavement", 0))

    # --- 3/4 DARK ARCHITECTURAL ROOF PLANE (y=2..41, ~28% height) ---
    cv.box(3, 7, 90, 41, C("kuro", 0), C("asphalt", 2))
    # Brushed aluminum & gold LED roof parapet coping
    cv.hline(4, 89, 8, C("steel", 5))
    cv.hline(5, 88, 9, C("kuro", 2))
    cv.hline(6, 87, 10, C("asphalt", 0))
    for sx, hi in ((3, C("steel", 5)), (88, C("steel", 3))):
        cv.vline(sx, 7, 41, C("kuro", 0))
        cv.vline(sx + 1, 8, 40, hi)
        cv.vline(sx + 2, 9, 40, C("kuro", 2))

    # Dark acoustic membrane roof surface (x=6..87, y=11..40)
    for ry in range(11, 41):
        for rx in range(6, 88):
            h = _hnoise(rx, ry, 53)
            cv.p(rx, ry, C("asphalt", 3) if h > 205 else (C("asphalt", 1) if h < 45 else C("asphalt", 2)))
    for gx in (28, 56):
        cv.vline(gx, 11, 40, C("asphalt", 1))
    cv.hline(6, 87, 25, C("asphalt", 1))

    # Left Projection / Sound-Lock Penthouse (x=8..27, y=2..21)
    cv.rect(10, 9, 29, 22, C("asphalt", 0))
    cv.box(8, 2, 27, 6, C("kuro", 0), C("steel", 4))
    cv.hline(9, 26, 3, C("steel", 6))
    cv.box(9, 6, 26, 20, C("kuro", 0), C("kuro", 3))
    for ly in (9, 11, 13):
        cv.hline(11, 18, ly, C("kuro", 1))
    cv.box(20, 10, 24, 20, C("steel", 1), C("steel", 3))
    cv.p(23, 15, C("yellow", 5))

    # Right Multiplex Auditorium HVAC Chillers & Exhaust Ducts (x=54..85, y=12..34)
    draw_hvac_unit(cv, 54, 13, 14, 10)
    draw_hvac_unit(cv, 70, 13, 15, 10)
    cv.rect(58, 25, 81, 29, C("steel", 3))
    cv.hline(58, 81, 25, C("steel", 5))
    # Rooftop architectural spotlight bar illuminating posters from above (y=37..40)
    for lx in (18, 24, 45, 51, 72, 78):
        cv.rect(lx - 1, 38, lx + 1, 40, C("steel", 4))
        cv.p(lx, 40, C("yellow", 5))

    # --- DARK CHARCOAL ARCHITECTURAL FACADE (y=42..143) ---
    cv.hline(2, 91, 42, C("steel", 5))
    cv.hline(2, 91, 43, C("yellow", 4))  # golden architectural crown trim
    cv.rect(3, 44, 90, 142, C("kuro", 1))
    # Subtle vertical ribbed dark metal cladding panels
    for rx in range(5, 89, 3):
        cv.vline(rx, 44, 108, C("kuro", 2))
    cv.vline(3, 44, 142, C("kuro", 0))
    cv.vline(4, 44, 142, C("kuro", 3))
    cv.vline(90, 44, 142, C("kuro", 0))
    # Neon-blue vertical architectural light strips on outer pilasters (x=5, x=88)
    cv.vline(5, 47, 88, C("blue", 4))
    cv.vline(88, 47, 88, C("blue", 4))

    # --- 3 LARGE ILLUMINATED COLORFUL MOVIE-POSTER LIGHTBOXES (y=47..88) ---
    # Poster 1 (Left: x=8..31, y=47..88) — Cosmic Sci-Fi Epic
    cv.box(8, 47, 31, 88, C("steel", 5), C("navy", 1))
    cv.hline(9, 30, 48, C("white", 6))  # top lightbox glow
    cv.rect(9, 49, 30, 86, C("navy", 1))
    cv.rect(9, 58, 30, 74, C("blue", 2))
    cv.rect(9, 70, 30, 81, C("blue", 3))
    # Giant glowing golden planet & starfield
    for py in range(52, 65):
        for px in range(13, 27):
            if (px - 20) ** 2 + (py - 58) ** 2 <= 34:
                cv.p(px, py, C("yellow", 5) if px + py < 77 else C("orange", 4))
    for sx, sy in ((11, 51), (28, 53), (12, 66), (27, 63)):
        cv.p(sx, sy, C("white", 6))
    # Hero silhouette standing on dark ridge + flowing red scarf
    cv.rect(9, 77, 30, 86, C("navy", 0))
    cv.hline(14, 25, 76, C("kuro", 2))
    cv.rect(18, 69, 20, 76, C("kuro", 0))
    cv.p(19, 67, C("kuro", 0))
    cv.hline(20, 24, 70, C("red", 4))
    cv.hline(22, 26, 71, C("red", 3))
    # Crisp movie title pixels at bottom of poster 1
    cv.hline(12, 27, 83, C("white", 6))
    cv.hline(15, 24, 85, C("yellow", 4))

    # Poster 2 (Center: x=35..58, y=47..88) — Sunset Romance / Blossom Drama
    cv.box(35, 47, 58, 88, C("steel", 5), C("pink", 4))
    cv.hline(36, 57, 48, C("white", 6))
    # Warm sunset gradient: pink -> orange -> gold -> twilight water
    cv.rect(36, 49, 57, 56, C("pink", 3))
    cv.rect(36, 57, 57, 64, C("pink", 4))
    cv.rect(36, 65, 57, 71, C("orange", 4))
    cv.rect(36, 72, 57, 77, C("yellow", 5))
    cv.rect(36, 78, 57, 86, C("cha", 1))
    # Glowing setting sun + floating cherry-blossom petals
    cv.rect(44, 67, 49, 71, C("white", 6))
    for px, py in ((38, 52), (54, 54), (41, 59), (52, 61), (39, 64)):
        cv.p(px, py, C("pink", 5))
    # Two silhouettes facing each other under blossom branch
    cv.hline(36, 45, 51, C("cha", 2))
    cv.rect(36, 50, 42, 53, C("pink", 5))
    cv.rect(42, 71, 44, 78, C("kuro", 0))
    cv.p(43, 69, C("kuro", 0))
    cv.rect(49, 72, 51, 78, C("kuro", 0))
    cv.p(50, 70, C("kuro", 0))
    cv.hline(39, 54, 83, C("white", 6))
    cv.hline(42, 51, 85, C("pink", 5))

    # Poster 3 (Right: x=62..85, y=47..88) — Emerald Action / Mystic Fantasy
    cv.box(62, 47, 85, 88, C("steel", 5), C("teal", 1))
    cv.hline(63, 84, 48, C("white", 6))
    cv.rect(63, 49, 84, 62, C("teal", 1))
    cv.rect(63, 63, 84, 74, C("teal", 3))
    cv.rect(63, 75, 84, 86, C("foliage", 1))
    # Diagonal fiery energy slash + emerald mystic beam
    for step in range(16):
        cv.p(65 + step, 69 - step, C("yellow", 5))
        cv.p(66 + step, 69 - step, C("orange", 4))
        cv.p(65 + step, 70 - step, C("red", 4))
    cv.rect(71, 56, 76, 65, C("teal", 5))
    cv.rect(72, 65, 75, 76, C("kuro", 0))
    cv.p(73, 63, C("kuro", 0))
    cv.hline(66, 81, 83, C("white", 6))
    cv.hline(69, 78, 85, C("teal", 5))

    # --- GLOWING MARQUEE SIGNBAND ("별빛시네마", x=4..89, y=91..108) ---
    cv.box(4, 91, 89, 108, C("yellow", 4), C("navy", 0))
    cv.rect(5, 93, 88, 106, C("cha", 0))
    # Chasing warm marquee light bulbs along top (y=92) & bottom (y=107)
    for bx in range(6, 88, 2):
        c_bulb = C("yellow", 5) if (bx // 2) % 2 == 0 else C("orange", 4)
        cv.p(bx, 92, c_bulb)
        cv.p(bx, 107, c_bulb)
    # Sparkling Golden Star Emblem on left (x=11..21, y=95..104)
    star_rows = [
        "....#....",
        "....#....",
        "..#####..",
        "#########",
        "..#####..",
        ".###.###.",
        ".##...##.",
        "#.......#",
    ]
    cv.bitmap(11, 95, star_rows, C("yellow", 5), shadow=C("orange", 2))
    cv.p(15, 98, C("white", 6))
    draw_text_9(cv, 25, 95, "별빛시네마", C("white", 6), shadow=C("orange", 2), gap=1)
    # Projecting marquee underside warm glow (y=109..110)
    cv.hline(5, 88, 109, C("yellow", 5))
    cv.hline(6, 87, 110, C("orange", 4))

    # --- 1F BRIGHT GLASS TICKET LOBBY ENTRANCE (dx=2..3 -> x=32..63, y=111..143) ---
    cv.rect(4, 111, 89, 142, C("kuro", 2))
    cv.rect(4, 138, 89, 142, C("kuro", 0))

    # Left 1F Bay (x=7..28, y=113..139): Ticket Kiosk Window ("매표")
    cv.box(7, 113, 28, 139, C("steel", 4), C("navy", 1))
    # Mini "매표" illuminated header inside window (y=114..120)
    cv.rect(8, 114, 27, 121, C("red", 2))
    draw_mini_h(cv, 12, 115, "매표", C("yellow", 5), gap=1)
    # Two glowing touchscreen ticket kiosks (x=10..16, 19..25, y=123..138)
    for kx in (10, 19):
        cv.box(kx, 123, kx + 6, 138, C("steel", 3), C("kuro", 1))
        cv.rect(kx + 1, 124, kx + 5, 130, C("blue", 4))
        cv.hline(kx + 2, kx + 4, 125, C("white", 6))
        cv.hline(kx + 2, kx + 4, 133, C("yellow", 4))

    # Central Bright Glass Ticket Lobby Doors at dx=2..3 (x=31..64, core x=32..63 flush to y=143!)
    cv.box(31, 112, 64, 142, C("yellow", 4), C("cream", 5))
    # Bright chandelier-lit golden lobby ceiling visible through upper transom (y=113..119)
    cv.rect(32, 113, 63, 119, C("cream", 6))
    for lx in (38, 47, 56):
        cv.rect(lx - 2, 114, lx + 2, 116, C("yellow", 5))
        cv.p(lx, 115, C("white", 6))
    cv.hline(32, 63, 120, C("yellow", 3))
    # 4 Tall Glass Lobby Door Leaves across x=32..63 (y=121..141)
    for px0, px1 in ((32, 39), (40, 47), (48, 55), (56, 63)):
        cv.box(px0, 121, px1, 141, C("yellow", 3), C("cream", 4))
        for gy in range(122, 141):
            for gx in range(px0 + 1, px1):
                if gy >= 136:
                    # Plush red cinema lobby carpet inside!
                    cv.p(gx, gy, C("red", 3) if (gx + gy) % 2 == 0 else C("red", 2))
                elif (gx + gy) % 8 in (0, 1):
                    cv.p(gx, gy, C("white", 6))
                else:
                    cv.p(gx, gy, C("cream", 5) if gy < 130 else C("orange", 5))
        # Vertical brass push handles
        hx = px1 - 2 if px0 < 48 else px0 + 2
        cv.vline(hx, 129, 134, C("yellow", 5))
    # Plush crimson carpet runner threshold flush at y=142..143 across dx=2..3 (x=32..63)
    cv.hline(32, 63, 142, C("red", 3))
    cv.hline(32, 63, 143, C("red", 1))

    # Right 1F Bay (x=67..88, y=113..139): Bright Popcorn & Concession Showcase
    cv.box(67, 113, 88, 139, C("steel", 4), C("cream", 5))
    cv.hline(68, 87, 114, C("yellow", 5))
    # Popcorn popper machine (x=69..78, y=117..129) with red canopy & heaped golden popcorn
    cv.rect(69, 117, 78, 119, C("red", 3))
    cv.box(69, 119, 78, 129, C("steel", 4), C("white", 6))
    cv.rect(70, 124, 77, 128, C("yellow", 5))
    cv.hline(71, 76, 123, C("yellow", 4))
    # Soda fountain cups / taps on right (x=80..86, y=121..129)
    cv.rect(80, 121, 86, 129, C("steel", 3))
    cv.p(81, 124, C("red", 4))
    cv.p(83, 124, C("blue", 4))
    cv.p(85, 124, C("teal", 4))
    # Red-and-cream striped concession counter front (y=130..138)
    for sx in range(68, 88):
        cv.vline(sx, 130, 138, C("red", 4) if (sx // 2) % 2 == 0 else C("cream", 6))
    cv.hline(68, 87, 130, C("cedar", 5))

    return cv


# ==============================================================================
# 5. mc-bld-kr-elementary.png (112x112, 7x7 tiles) — 버들초등학교
# ==============================================================================
def build_elementary() -> Canvas:
    cv = Canvas(112, 112)

    # Right drop shadow & ground contact shadow
    cv.rect(107, 14, 110, 110, C("pavement", 0))
    cv.hline(3, 110, 111, C("pavement", 0))

    # --- 3/4 FLAT ROOF WITH WATER TANK & CENTRAL CLOCK PEDIMENT (y=1..33, ~30% height) ---
    cv.box(4, 7, 106, 32, C("brick", 1), C("concrete", 4))
    cv.hline(5, 105, 8, C("cream", 6))
    cv.hline(6, 104, 9, C("brick", 3))
    for sx, hi in ((4, C("cream", 6)), (104, C("cream", 4))):
        cv.vline(sx, 7, 32, C("brick", 1))
        cv.vline(sx + 1, 8, 31, hi)
        cv.vline(sx + 2, 9, 31, C("brick", 3))

    # Green urethane waterproof school roof slab inside concrete walkway (x=7..103, y=10..31)
    cv.rect(7, 10, 103, 31, C("concrete", 4))
    cv.rect(10, 12, 100, 29, C("midori", 3))
    for ry in range(12, 30):
        for rx in range(10, 101):
            if _hnoise(rx, ry, 67) > 190:
                cv.p(rx, ry, C("midori", 4))
            elif (rx - 10) % 18 == 0 or ry == 21:
                cv.p(rx, ry, C("midori", 2))

    # Iconic Korean School Rooftop Cylindrical Water Tank on Left (x=11..23, y=2..21)
    cv.rect(13, 13, 25, 22, C("midori", 1))  # shadow on roof
    cv.hline(15, 19, 2, C("yellow", 3))
    cv.hline(13, 21, 3, C("yellow", 5))
    cv.hline(12, 22, 4, C("yellow", 5))
    for ty in range(5, 16):
        for tx in range(11, 24):
            if tx in (11, 23):
                c = C("yellow", 1)
            elif tx in (12, 13):
                c = C("yellow", 4)
            elif tx in (14, 15, 16):
                c = C("yellow", 5)
            elif tx in (17, 18, 19):
                c = C("yellow", 4)
            else:
                c = C("yellow", 2)
            cv.p(tx, ty, c)
    for rib_y in (8, 12):
        cv.hline(12, 22, rib_y, C("orange", 3))
    cv.vline(20, 6, 14, C("blue", 3))
    cv.hline(12, 22, 16, C("yellow", 2))
    for lx in (12, 16, 21):
        cv.vline(lx, 17, 20, C("steel", 1))
    cv.hline(12, 22, 18, C("steel", 2))

    # Right Rooftop Stairwell Penthouse & Vent (x=83..99, y=3..20)
    cv.rect(85, 10, 101, 21, C("midori", 1))
    cv.box(83, 3, 99, 6, C("brick", 1), C("rooftile", 3))
    cv.hline(84, 98, 4, C("rooftile", 5))
    cv.box(84, 6, 98, 20, C("brick", 2), C("cream", 5))
    cv.box(89, 10, 94, 20, C("steel", 1), C("tile", 3))
    cv.p(93, 15, C("white", 6))
    draw_hvac_unit(cv, 69, 14, 11, 8)

    # Wing Cornice Band (y=32..34)
    cv.hline(3, 107, 32, C("cream", 6))
    cv.hline(3, 107, 33, C("cream", 4))
    cv.hline(4, 106, 34, C("brick", 1))

    # --- CENTRAL STEPPED CLOCK-PEDIMENT BAY WITH ROUND ANALOG CLOCK (dx=3, x=39..72, y=1..34) ---
    # Stepped triangular pediment gable peak
    ped_steps = [
        (51, 60, 1),
        (48, 63, 2),
        (45, 66, 3),
        (42, 69, 4),
        (40, 71, 5),
    ]
    for px0, px1, py in ped_steps:
        cv.hline(px0, px1, py, C("rooftile", 3))
        cv.hline(px0 + 1, px1 - 1, py + 1, C("cream", 6))
    cv.box(39, 6, 72, 22, C("brick", 2), C("brick", 4))
    cv.box(41, 7, 70, 21, C("cream", 4), C("cream", 5))
    # Crisp Round Analog School Clock (center cx=55, cy=14, radius=6)
    ccx, ccy = 55, 14
    for ry in range(7, 22):
        for rx in range(48, 63):
            d2 = (rx - ccx) ** 2 + (ry - ccy) ** 2
            if d2 <= 42:
                if d2 >= 28:
                    cv.p(rx, ry, C("navy", 1))
                else:
                    cv.p(rx, ry, C("white", 6))
    # 12 / 3 / 6 / 9 hour ticks & clock hands (set to ~10:10 / 2:00)
    for tx, ty in ((ccx, ccy - 4), (ccx, ccy + 4), (ccx - 4, ccy), (ccx + 4, ccy)):
        cv.p(tx, ty, C("cream", 2))
    cv.vline(ccx, ccy - 3, ccy, C("kuro", 0))         # minute hand pointing 12
    cv.hline(ccx, ccx + 3, ccy, C("red", 3))          # hour hand pointing 3
    cv.p(ccx, ccy, C("kuro", 0))

    # Central School Nameplate Plaque ("버들초등학교", x=27..84, y=22..34)
    cv.box(27, 22, 84, 34, C("brick", 1), C("cream", 6))
    cv.hline(28, 83, 23, C("white", 6))
    cv.hline(28, 83, 33, C("cream", 3))
    draw_text_9(cv, 31, 24, "버들초등학교", C("navy", 1), shadow=C("cream", 3), gap=1)

    # --- 4-STORY WARM RED-BRICK & CREAM SCHOOL FACADE (y=35..111) ---
    cv.rect(4, 35, 106, 110, C("brick", 4))
    # Authentic warm running-bond red brick texture
    for by in range(35, 110):
        for bx in range(5, 106):
            if by % 3 == 0:
                cv.p(bx, by, C("cream", 3) if _hnoise(bx, by, 71) > 170 else C("brick", 3))
            else:
                offset = 2 if (by // 3) % 2 == 1 else 0
                if (bx + offset) % 5 == 0:
                    cv.p(bx, by, C("brick", 2))
                else:
                    h = _hnoise(bx, by, 73)
                    cv.p(bx, by, C("brick", 5) if h > 185 else (C("brick", 3) if h < 55 else C("brick", 4)))

    # Cream vertical pilasters framing outer walls & central clock/entrance bay
    for px0, px1 in ((4, 6), (39, 41), (70, 72), (104, 106)):
        cv.rect(px0, 35, px1, 110, C("cream", 5))
        cv.vline(px0, 35, 110, C("brick", 1))
        cv.vline(px1, 35, 110, C("cream", 3))

    # Horizontal cream spandrel floor bands dividing 4F / 3F / 2F / 1F
    # 4F: y=37..49 | 3F: y=53..65 | 2F: y=69..81 | 1F: y=85..111
    for band_y in (50, 66, 82):
        cv.hline(5, 105, band_y, C("cream", 6))
        cv.hline(5, 105, band_y + 1, C("cream", 4))
        cv.hline(5, 105, band_y + 2, C("brick", 2))

    # Classroom Windows on 4F, 3F, 2F, and 1F Wings
    wing_bays = [(9, 22), (24, 37), (74, 87), (89, 102)]
    for f_idx, fy in enumerate((37, 53, 69, 88)):
        win_h = 11 if f_idx < 3 else 12
        for b_idx, (wx0, wx1) in enumerate(wing_bays):
            cv.box(wx0, fy, wx1, fy + win_h, C("cream", 6), C("glass", 3))
            # Classroom green chalkboard + sunlit white curtains + desks
            cv.rect(wx0 + 1, fy + 1, wx1 - 1, fy + 2, C("white", 6))
            cv.rect(wx0 + 2, fy + 3, wx0 + 8, fy + 7, C("foliage", 2))
            cv.hline(wx0 + 3, wx0 + 6, fy + 4, C("white", 6))
            cv.rect(wx1 - 3, fy + 2, wx1 - 1, fy + win_h - 1, C("cream", 5))
            for dx_d in range(wx0 + 2, wx1 - 3, 4):
                cv.hline(dx_d, dx_d + 2, fy + win_h - 2, C("cedar", 4))
            cv.vline((wx0 + wx1) // 2, fy + 1, fy + win_h - 1, C("cream", 5))
            cv.hline(wx0 - 1, wx1 + 1, fy + win_h, C("cream", 4))

    # Central Bay 4F & 3F Stairwell/Hall Windows + Cheerful Hangul Banner ("배움터")
    for fy in (37, 53):
        cv.box(44, fy, 67, fy + 11, C("cream", 6), C("glass", 4))
        for gx in (51, 59):
            cv.vline(gx, fy + 1, fy + 10, C("cream", 5))
        cv.hline(45, 66, fy + 2, C("white", 6))

    # Hangul Educational Banner mounted across central 3F/2F spandrel (x=42..69, y=64..72)
    cv.box(42, 64, 69, 72, C("yellow", 4), C("blue", 3))
    cv.hline(43, 68, 65, C("blue", 4))
    draw_mini_h(cv, 47, 65, "배움터", C("white", 6), shadow=C("navy", 1), gap=2)

    # Central 2F Window + Proudly Flying Taegeukgi Flag (태극기) above Portico Roof!
    cv.box(44, 73, 67, 81, C("cream", 6), C("glass", 3))
    cv.vline(55, 74, 80, C("cream", 5))

    # --- CENTRAL ENTRANCE PORTICO AT dx=3 (x=40..71, core doors x=48..63, y=82..111) ---
    # Projecting 3/4 portico roof canopy (x=38..73, y=82..88)
    cv.box(38, 82, 73, 88, C("brick", 1), C("cream", 6))
    cv.rect(39, 83, 72, 85, C("rooftile", 4))
    cv.hline(39, 72, 83, C("rooftile", 5))
    cv.hline(39, 72, 87, C("cream", 4))

    # Silver Flagpole & Crisp Taegeukgi Flag (x=54..66, y=72..83) mounted on portico crown!
    cv.vline(54, 71, 84, C("steel", 5))
    cv.p(54, 71, C("yellow", 5))  # golden finial ball
    # White Taegeukgi flag cloth (x=55..65, y=72..79, 11x8)
    cv.box(55, 72, 65, 79, C("coolwhite", 3), C("white", 6))
    # Red upper & Blue lower Taegeuk circle in center (x=59..61, y=74..77)
    cv.hline(59, 61, 74, C("red", 4))
    cv.hline(59, 60, 75, C("red", 4))
    cv.p(61, 75, C("blue", 3))
    cv.p(59, 76, C("red", 3))
    cv.hline(60, 61, 76, C("blue", 3))
    cv.hline(59, 61, 77, C("blue", 4))
    # Four dark Geon-Gon-Gam-Ri trigram corner marks
    cv.p(57, 73, C("kuro", 1))
    cv.p(63, 73, C("kuro", 1))
    cv.p(57, 78, C("kuro", 1))
    cv.p(63, 78, C("kuro", 1))

    # Portico Columns (x=40..43 and x=68..71) & Bright School Lobby Entrance Doors (dx=3 = x=48..63!)
    for cx0 in (40, 68):
        cv.rect(cx0, 89, cx0 + 3, 108, C("cream", 5))
        cv.vline(cx0, 89, 108, C("brick", 2))
        cv.vline(cx0 + 1, 89, 108, C("white", 6))
        cv.rect(cx0, 105, cx0 + 3, 108, C("stone", 4))

    cv.box(44, 89, 67, 107, C("steel", 2), C("cream", 5))
    cv.hline(45, 66, 90, C("yellow", 5))
    # Double sliding glass school entrance doors centered on dx=3 (x=48..63)
    for px0, px1 in ((45, 48), (49, 55), (56, 62), (63, 66)):
        cv.box(px0, 91, px1, 107, C("steel", 4), C("glass", 3))
        for gy in range(92, 107):
            if (px0 + gy) % 6 == 0:
                cv.p(px0 + 1, gy, C("glass", 6))
            elif gy >= 101 and 49 <= px0 <= 56:
                # Wooden shoe-locker (신발장) warm glimpse inside school foyer
                cv.hline(px0 + 1, px1 - 1, gy, C("cedar", 5))
        cv.hline(px0 + 1, px1 - 1, 99, C("yellow", 4))
    cv.vline(55, 91, 107, C("steel", 1))
    cv.vline(56, 91, 107, C("steel", 6))
    # Wide granite entrance steps flush to y=111 across dx=3 (x=40..71)
    cv.hline(40, 71, 108, C("stone", 6))
    cv.hline(39, 72, 109, C("stone", 5))
    cv.hline(39, 72, 110, C("stone", 4))
    cv.hline(42, 69, 111, C("stone", 2))

    # Cheerful Marigold & Rose Flowerbeds along 1F Left & Right Wings
    draw_planter(cv, 8, 36, 110, flowers=C("yellow", 5))
    draw_planter(cv, 75, 103, 110, flowers=C("red", 4))

    return cv


# ==============================================================================
# 6. mc-bld-kr-factory.png (96x96, 6x6 tiles) — 성실정밀
# ==============================================================================
def build_factory() -> Canvas:
    cv = Canvas(96, 96)

    # Right drop shadow & ground contact shadow
    cv.rect(90, 12, 93, 94, C("pavement", 0))
    cv.hline(3, 93, 95, C("pavement", 0))

    # --- BLUE-SLATE CORRUGATED 3/4 ROOF WITH 3 SILVER ROTARY VENTILATORS (y=1..33, ~33% height) ---
    # Roof top ridge cap (y=4..6) & 3/4 pitched corrugated steel roof plane (y=6..32)
    cv.rect(4, 4, 89, 6, C("tile", 5))
    cv.hline(4, 89, 4, C("tile", 6))
    cv.hline(4, 89, 6, C("blue", 2))
    # Corrugated blue-slate roof ribs (x=3..90, y=7..31)
    for ry in range(7, 32):
        for rx in range(3, 91):
            if rx in (3, 90):
                cv.p(rx, ry, C("tile", 1))
            elif rx in (4, 89):
                cv.p(rx, ry, C("steel", 4))
            else:
                rib = (rx - 5) % 4
                if rib == 0:
                    c = C("blue", 4) if ry < 18 else C("tile", 4)
                elif rib == 1:
                    c = C("blue", 3)
                elif rib == 2:
                    c = C("tile", 2)
                else:
                    c = C("blue", 2)
                if ry in (18, 19) and rib != 2:
                    # Mid-roof horizontal panel lap seam
                    c = C("tile", 1) if ry == 18 else C("blue", 4)
                cv.p(rx, ry, c)

    # Front steel eave gutter & fascia (y=32..34)
    cv.hline(2, 91, 32, C("steel", 5))
    cv.hline(2, 91, 33, C("steel", 3))
    cv.hline(3, 90, 34, C("tile", 0))

    # 3 Gleaming Silver Rotary Roof Ventilators (무동력 벤틸레이터, centers x=21, 46, 71)
    for vcx in (21, 46, 71):
        # 3/4 dark shadow cast onto blue corrugated roof
        cv.rect(vcx - 4, 11, vcx + 8, 20, C("tile", 0))
        # Flashing square base & neck (y=15..19)
        cv.box(vcx - 5, 16, vcx + 5, 20, C("tile", 1), C("steel", 3))
        cv.rect(vcx - 3, 14, vcx + 3, 16, C("steel", 2))
        # Bulbous silver turbine dome (y=3..14, width 13px)
        for ty in range(3, 15):
            half_w = 4 if ty in (3, 14) else (5 if ty in (4, 13) else 6)
            for tx in range(vcx - half_w, vcx + half_w + 1):
                dx = tx - vcx
                if dx == -half_w or dx == half_w:
                    c = C("steel", 1)
                elif (dx + (ty // 2)) % 3 == 0 and 5 <= ty <= 12:
                    # Curved rotary turbine fin slits!
                    c = C("steel", 2)
                elif dx < -1:
                    c = C("steel", 6)
                elif dx <= 1:
                    c = C("white", 6) if ty < 8 else C("steel", 5)
                elif dx <= 3:
                    c = C("steel", 4)
                else:
                    c = C("steel", 2)
                cv.p(tx, ty, c)
        # Top cap pin
        cv.hline(vcx - 2, vcx + 2, 2, C("steel", 5))
        cv.p(vcx, 1, C("white", 6))

    # Right rooftop exhaust elbow pipe (x=81..86, y=15..31)
    cv.rect(82, 16, 85, 31, C("steel", 4))
    cv.vline(82, 16, 31, C("steel", 6))
    cv.hline(81, 86, 15, C("steel", 2))

    # --- CONCRETE & GREY BLOCK 2-STORY FACADE (y=35..95) ---
    cv.rect(3, 35, 89, 94, C("concrete", 4))
    # CMU concrete block courses & subtle weathering
    for by in range(35, 94):
        for bx in range(4, 89):
            if by % 4 == 0:
                cv.p(bx, by, C("concrete", 3))
            else:
                off = 3 if (by // 4) % 2 == 1 else 0
                if (bx + off) % 6 == 0:
                    cv.p(bx, by, C("concrete", 3))
                else:
                    h = _hnoise(bx, by, 89)
                    cv.p(bx, by, C("concrete", 5) if h > 200 else (C("pavement", 4) if h < 50 else C("concrete", 4)))

    # Structural concrete pilasters (left x=3..6, middle x=46..48, right x=86..89)
    for px0, px1 in ((3, 6), (46, 48), (86, 89)):
        cv.rect(px0, 35, px1, 94, C("concrete", 5))
        cv.vline(px0, 35, 94, C("concrete", 1))
        cv.vline(px1, 35, 94, C("concrete", 2))
    # Galvanized rainwater downpipe along right pilaster (x=87)
    cv.vline(87, 34, 93, C("steel", 5))
    for py in (44, 60, 76, 90):
        cv.hline(86, 88, py, C("steel", 2))

    # --- 2F UPPER RIBBON WINDOWS (y=38..50) ---
    for wx0, wx1 in ((8, 44), (50, 84)):
        cv.box(wx0, 38, wx1, 50, C("steel", 1), C("glass", 2))
        for gy in range(39, 50):
            for gx in range(wx0 + 1, wx1):
                if gy == 40 and (gx % 9) in (2, 3, 4, 5):
                    # Warm shop fluorescent ceiling fixtures inside 2F workshop
                    cv.p(gx, gy, C("yellow", 5))
                elif (gx + gy) % 9 in (0, 1):
                    cv.p(gx, gy, C("glass", 5))
                elif gy >= 46 and (gx % 7) in (1, 2, 3):
                    # Steel shelving / CNC cabinet silhouettes
                    cv.p(gx, gy, C("tile", 1))
                else:
                    cv.p(gx, gy, C("glass", 3))
        # Aluminum vertical mullions & horizontal transom bar
        for mx in range(wx0 + 9, wx1 - 4, 9):
            cv.vline(mx, 39, 49, C("steel", 5))
        cv.hline(wx0 + 1, wx1 - 1, 44, C("steel", 4))
        cv.hline(wx0, wx1, 50, C("concrete", 6))

    # --- INDUSTRIAL HANGUL SIGNBOARD ("성실정밀", x=8..84, y=53..65, ZERO English!) ---
    cv.box(8, 53, 84, 65, C("steel", 5), C("blue", 2))
    cv.hline(9, 83, 54, C("blue", 4))
    cv.hline(9, 83, 64, C("navy", 0))
    # Precision Silver Gear Icon on left (x=13..21, y=55..63)
    gear_rows = [
        "..#.#..",
        ".#####.",
        "###.###",
        "##...##",
        "###.###",
        ".#####.",
        "..#.#..",
    ]
    cv.bitmap(13, 56, gear_rows, C("steel", 6), shadow=C("navy", 0))
    cv.p(16, 59, C("yellow", 5))
    end_x = draw_text_9(cv, 25, 55, "성실정밀", C("white", 6), shadow=C("navy", 0), gap=2)
    # Clean orange/yellow industrial chevron stripes on right (pure geometric, zero text!)
    for sx in range(end_x + 5, 81, 4):
        cv.rect(sx, 57, sx + 1, 58, C("yellow", 5))
        cv.rect(sx, 60, sx + 1, 61, C("orange", 4))

    # --- 1F WIDE STEEL SHUTTER BAY (dx=0..2) + PERSONNEL DOOR AT dx=3 (x=48..63) ---
    # Wide Corrugated Steel Roller Shutter Bay (x=9..44, y=68..95)
    # Overhead steel shutter hood box (y=67..70)
    cv.box(8, 67, 45, 70, C("steel", 1), C("steel", 4))
    cv.hline(9, 44, 68, C("steel", 6))
    # Recessed shutter tracks & horizontal galvanized steel slats (x=9..44, y=71..94)
    cv.vline(9, 71, 94, C("steel", 1))
    cv.vline(44, 71, 94, C("steel", 1))
    for sy in range(71, 91):
        slat_c = C("steel", 5) if sy % 3 == 0 else (C("steel", 4) if sy % 3 == 1 else C("steel", 2))
        cv.hline(10, 43, sy, slat_c)
    # Center shutter lock handle & peep vision slots
    cv.rect(25, 83, 28, 85, C("steel", 1))
    cv.hline(26, 27, 84, C("yellow", 4))
    for vx in (15, 22, 31, 38):
        cv.rect(vx, 76, vx + 2, 77, C("glass", 2))
    # Yellow & dark-slate hazard warning stripe along bottom shutter skirt (y=91..93)
    for hx in range(10, 44):
        cv.vline(hx, 91, 93, C("yellow", 4) if ((hx - 10) // 3) % 2 == 0 else C("kuro", 1))
    # Asphalt truck apron at shutter threshold (y=94..95) + yellow steel safety bollards!
    cv.rect(9, 94, 44, 95, C("tarmac", 1))
    for bol_x in (7, 45):
        cv.rect(bol_x, 87, bol_x + 1, 94, C("yellow", 4))
        cv.hline(bol_x, bol_x + 1, 89, C("kuro", 1))
        cv.hline(bol_x, bol_x + 1, 92, C("kuro", 1))

    # Personnel Entrance Door centered right in dx=3 (x=48..63, flush to y=95!)
    # Projecting blue-slate rain canopy (x=48..63, y=67..70)
    cv.box(48, 67, 63, 70, C("blue", 1), C("blue", 4))
    cv.hline(49, 62, 68, C("blue", 5))
    cv.hline(50, 61, 71, C("yellow", 5))  # small entrance porch light
    # Sturdy steel & wire-glass personnel door (x=50..61, y=72..94)
    cv.box(50, 72, 61, 94, C("steel", 1), C("tile", 4))
    cv.vline(51, 73, 93, C("tile", 5))
    # Upper wire-safety glass window pane (x=53..58, y=75..82)
    cv.box(52, 74, 59, 83, C("steel", 2), C("glass", 4))
    cv.p(54, 76, C("glass", 6))
    cv.p(55, 77, C("glass", 6))
    # Horizontal push bar & lower kickplate
    cv.hline(52, 59, 85, C("steel", 6))
    cv.p(59, 85, C("yellow", 4))
    cv.rect(51, 91, 60, 93, C("steel", 3))
    # Concrete threshold step flush at y=94..95 across dx=3 (x=49..62)
    cv.hline(49, 62, 94, C("concrete", 6))
    cv.hline(49, 62, 95, C("tarmac", 1))

    # Right 1F Utility & Parts Bay (x=65..85, y=71..94)
    # Wall-mounted Electrical Control Box (x=66..72, y=73..83)
    cv.box(66, 73, 72, 83, C("steel", 1), C("steel", 4))
    cv.vline(67, 74, 82, C("steel", 5))
    cv.p(68, 76, C("green", 4))
    cv.p(70, 76, C("red", 4))
    cv.hline(68, 70, 79, C("yellow", 4))

    # Twin Industrial Argon/Oxygen Gas Cylinders strapped to wall (x=74..79, y=76..93)
    for gcx, gc_col in ((75, C("tile", 4)), (78, C("green", 3))):
        cv.vline(gcx, 78, 93, gc_col)
        cv.vline(gcx + 1, 78, 93, C("steel", 2))
        cv.p(gcx, 77, C("steel", 5))
        cv.p(gcx, 76, C("yellow", 4))
    cv.hline(74, 80, 85, C("steel", 2))

    # Wooden Shipping Pallet + Stacked Blue Parts Crates (x=66..85, y=86..94)
    cv.rect(66, 92, 84, 94, C("cedar", 3))
    cv.hline(66, 84, 92, C("cedar", 5))
    for gp in (69, 75, 81):
        cv.p(gp, 93, C("wood", 1))
    # Stacked blue precision-parts bins on pallet (x=67..73, y=86..91 and x=80..84, y=88..91)
    cv.box(67, 86, 73, 88, C("blue", 2), C("blue", 4))
    cv.box(67, 89, 73, 91, C("blue", 1), C("blue", 3))
    cv.box(80, 87, 85, 91, C("orange", 2), C("orange", 4))

    return cv


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("mc-bld-kr-hospital.png", build_hospital),
        ("mc-bld-kr-univhospital.png", build_univhospital),
        ("mc-bld-kr-mart.png", build_mart),
        ("mc-bld-kr-cinema.png", build_cinema),
        ("mc-bld-kr-elementary.png", build_elementary),
        ("mc-bld-kr-factory.png", build_factory),
    ]

    passed = 0
    failed = False
    print(
        f"{'Sprite':<30} {'Dim':<9} {'Opaque':>7} {'Colors':>6} "
        f"{'PV':>4} {'AV':>4} {'Black':>5} {'Status'}"
    )
    print("-" * 82)
    for filename, builder in targets:
        out_path = OUT_DIR / filename
        cv = builder()
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        if rep.ok:
            passed += 1
            status = "PASS"
        else:
            failed = True
            status = f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<30} {f'{rep.width}x{rep.height}':<9} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>5} {status}"
        )
        print(f"  sha256: {rep.pixel_sha256}")

    print("-" * 82)
    print(f"Summary: {passed}/{len(targets)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
