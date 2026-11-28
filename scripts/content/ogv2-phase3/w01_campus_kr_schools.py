#!/usr/bin/env python3
"""OGv2 Phase 3 Worker P3-01 — Korean High-School & Campus Specialized Buildings (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Korean school & university buildings strictly locked to
`harness/object-gen-v2/palettes/fable-city.json`:
  1. mc-ogv2-bld-kr-highschool.png         (160x144, 10x9) — 한국 인문계 고등학교 본관 (버들고등학교)
  2. mc-ogv2-bld-kr-science-wing.png       (112x128, 7x8)  — 한국 천문돔 과학실험관 (과학실험관)
  3. mc-ogv2-bld-kr-art-music-hall.png     (112x128, 7x8)  — 한국 예체능 실기관 (예체능관)
  4. mc-ogv2-bld-kr-maejeom-pavilion.png   (80x80,   5x5)  — 한국 학교 매점 파빌리온 (매점)
  5. mc-ogv2-bld-kr-amphitheater-stage.png (128x80,  8x5)  — 한국 대학 노천극장 무대 (청춘대동제)
  6. mc-ogv2-bld-kr-univ-gate.png          (128x96,  8x6)  — 한국 대학교 상징 정문 (버들대학교, dx=3..4 transparent!)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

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
# Crisp 9px-tall Hangul Signboard Glyphs (Zero English)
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
        "#####..",
        "#......",
        "#####..",
        "#######",
        ".#####.",
        ".....#.",
        ".#####.",
        ".#.....",
        ".#####.",
    ],
    "고": [
        ".......",
        ".#####.",
        ".....#.",
        ".....#.",
        "...#...",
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
        "..###..",
        ".#...#.",
        "..###..",
    ],
    "학": [
        "..#...#.",
        "#####.#.",
        ".###..##",
        ".#.#..#.",
        ".###..#.",
        "........",
        ".#####..",
        ".....#..",
        ".....#..",
    ],
    "교": [
        ".......",
        ".#####.",
        ".....#.",
        ".....#.",
        "..#.#..",
        "..#.#..",
        "#######",
        ".......",
        ".......",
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
    "성": [
        "..#....#",
        ".#.#...#",
        ".#.#.###",
        "#...#..#",
        "#...#..#",
        "........",
        "..###...",
        ".#...#..",
        "..###...",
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
    "·": [
        "...",
        "...",
        "...",
        ".#.",
        "###",
        ".#.",
        "...",
        "...",
        "...",
    ],
    "창": [
        "..#...#.",
        "#####.#.",
        "..#...##",
        ".#.#..#.",
        "#...#.#.",
        "........",
        "..###...",
        ".#...#..",
        "..###...",
    ],
    "의": [
        ".###..#",
        "#...#.#",
        "#...#.#",
        ".###..#",
        "......#",
        "#####.#",
        "......#",
        "......#",
        ".......",
    ],
    "과": [
        "####..#.",
        "...#..#.",
        "...#..#.",
        ".#....##",
        "#####.#.",
        "......#.",
        "......#.",
        "......#.",
        "........",
    ],
    "험": [
        "..#....#",
        "#####..#",
        ".###.###",
        "#...#..#",
        ".###...#",
        "........",
        ".#####..",
        ".#...#..",
        ".#####..",
    ],
    "관": [
        "####..#.",
        "...#..#.",
        "..#...##",
        "#####.#.",
        "......#.",
        ".#....#.",
        ".#......",
        ".######.",
        "........",
    ],
    "예": [
        ".##..#.#",
        "#..#.###",
        "#..#.#.#",
        "#..#.###",
        ".##..#.#",
        ".....#.#",
        ".....#.#",
        ".....#.#",
        "........",
    ],
    "체": [
        "..#..#.#",
        "####.#.#",
        "..#..###",
        ".#.#.#.#",
        "#..#.#.#",
        ".....#.#",
        ".....#.#",
        ".....#.#",
        "........",
    ],
    "능": [
        ".#.....",
        ".#.....",
        ".#####.",
        ".......",
        "#######",
        ".......",
        "..###..",
        ".#...#.",
        "..###..",
    ],
    "매": [
        "####.#.#",
        "#..#.#.#",
        "#..#.#.#",
        "#..#.###",
        "#..#.#.#",
        "####.#.#",
        ".....#.#",
        ".....#.#",
        "........",
    ],
    "점": [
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
    "청": [
        "..#....#",
        "#####..#",
        "..#..###",
        ".#.#...#",
        "#...#..#",
        "........",
        "..###...",
        ".#...#..",
        "..###...",
    ],
    "춘": [
        "...#...",
        ".#####.",
        "..#.#..",
        ".#...#.",
        "#######",
        "...#...",
        ".#.....",
        ".#.....",
        ".#####.",
    ],
    "동": [
        ".#####.",
        ".#.....",
        ".#####.",
        "...#...",
        "#######",
        ".......",
        "..###..",
        ".#...#.",
        "..###..",
    ],
    "제": [
        "####.#.#",
        "..#..#.#",
        ".#.#.###",
        ".#.#.#.#",
        "#..#.#.#",
        ".....#.#",
        ".....#.#",
        ".....#.#",
        "........",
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


def draw_hvac_unit(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Draw a 3/4 rooftop condenser unit with dark circular fan grille."""
    cv.rect(x0 + 2, y0 + 2, x0 + w + 1, y0 + h, C("concrete", 1))
    cv.box(x0, y0, x0 + w - 1, y0 + h - 1, C("steel", 1), C("coolwhite", 4))
    cv.hline(x0 + 1, x0 + w - 2, y0 + 1, C("white", 6))
    cv.hline(x0 + 1, x0 + w - 2, y0 + h - 2, C("steel", 3))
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
    if x0 + w - 3 > fx1 + 1:
        for ly in range(y0 + 3, y0 + h - 2, 2):
            cv.hline(fx1 + 2, x0 + w - 3, ly, C("steel", 2))
        cv.p(x0 + w - 3, y0 + 2, C("teal", 4))


def draw_planter(
    cv: Canvas,
    x0: int,
    x1: int,
    y_base: int,
    flowers: Color | None = None,
) -> None:
    """Draw a manicured Korean campus stone planter anchored at y_base."""
    cv.rect(x0, y_base - 3, x1, y_base, C("stone", 4))
    cv.hline(x0 - 1, x1 + 1, y_base - 4, C("stone", 6))
    cv.vline(x0, y_base - 3, y_base, C("stone", 2))
    cv.vline(x1, y_base - 3, y_base, C("stone", 2))
    cv.hline(x0, x1, y_base, C("stone", 1))
    cv.rect(x0 + 1, y_base - 7, x1 - 1, y_base - 5, C("foliage", 3))
    cv.hline(x0 + 2, x1 - 2, y_base - 8, C("foliage", 5))
    for fx in range(x0 + 2, x1 - 1, 3):
        cv.p(fx, y_base - 7, C("foliage", 5))
        cv.p(fx + 1, y_base - 6, C("foliage", 4))
        cv.p(fx, y_base - 5, C("foliage", 2))
    if flowers is not None:
        for fx in range(x0 + 3, x1 - 2, 4):
            cv.p(fx, y_base - 7, flowers)


def fill_brick_wall(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 71) -> None:
    """Fill a warm Korean running-bond red-brick facade region."""
    for by in range(y0, y1 + 1):
        for bx in range(x0, x1 + 1):
            if by % 3 == 0:
                cv.p(bx, by, C("cream", 3) if _hnoise(bx, by, seed) > 175 else C("brick", 3))
            else:
                offset = 2 if (by // 3) % 2 == 1 else 0
                if (bx + offset) % 5 == 0:
                    cv.p(bx, by, C("brick", 2))
                else:
                    h = _hnoise(bx, by, seed + 2)
                    c = C("brick", 5) if h > 185 else (C("brick", 3) if h < 55 else C("brick", 4))
                    cv.p(bx, by, c)


# ==============================================================================
# 1. mc-ogv2-bld-kr-highschool.png (160x144, 10x9 tiles) — 한국 인문계 고등학교 본관
# ==============================================================================
def build_highschool() -> Canvas:
    cv = Canvas(160, 144)

    # Right drop shadow & ground contact shadow
    cv.rect(154, 14, 158, 142, C("pavement", 0))
    cv.hline(3, 158, 143, C("pavement", 0))

    # --- 3/4 GREEN URETHANE WATERPROOF FLAT ROOF (y=8..38, ~26% height) ---
    cv.box(3, 8, 153, 37, C("brick", 1), C("concrete", 4))
    cv.hline(4, 152, 9, C("cream", 6))
    cv.hline(5, 151, 10, C("brick", 3))
    for sx, hi in ((3, C("cream", 6)), (151, C("cream", 4))):
        cv.vline(sx, 8, 37, C("brick", 1))
        cv.vline(sx + 1, 9, 36, hi)
        cv.vline(sx + 2, 10, 36, C("brick", 3))

    # Perimeter concrete walkway + authentic green urethane waterproof deck (x=6..150, y=11..36)
    cv.rect(6, 11, 150, 36, C("concrete", 4))
    cv.rect(9, 13, 147, 34, C("midori", 3))
    for ry in range(13, 35):
        for rx in range(9, 148):
            h = _hnoise(rx, ry, 31)
            if (rx - 9) % 20 == 0 or ry == 24:
                cv.p(rx, ry, C("midori", 2))
            elif h > 195:
                cv.p(rx, ry, C("green", 3))
            elif h < 45:
                cv.p(rx, ry, C("midori", 4))

    # Iconic Korean School Cylindrical Yellow Rooftop Water Tank on Left (x=13..28, y=2..26)
    cv.rect(15, 15, 30, 27, C("midori", 1))
    cv.hline(18, 23, 2, C("yellow", 3))
    cv.hline(15, 26, 3, C("yellow", 5))
    cv.hline(14, 27, 4, C("yellow", 5))
    for ty in range(5, 19):
        for tx in range(13, 29):
            if tx in (13, 28):
                c = C("yellow", 1)
            elif tx in (14, 15):
                c = C("yellow", 4)
            elif tx in (16, 17, 18, 19):
                c = C("yellow", 5)
            elif tx in (20, 21, 22, 23):
                c = C("yellow", 4)
            else:
                c = C("yellow", 2)
            cv.p(tx, ty, c)
    for rib_y in (8, 12, 16):
        cv.hline(14, 27, rib_y, C("orange", 3))
    cv.vline(25, 6, 17, C("blue", 3))  # water-level gauge tube
    cv.hline(14, 27, 19, C("yellow", 2))
    for lx in (14, 18, 23, 27):
        cv.vline(lx, 20, 25, C("steel", 1))
    cv.hline(14, 27, 22, C("steel", 3))

    # Left-mid HVAC unit on roof
    draw_hvac_unit(cv, 33, 18, 13, 9)

    # Right Rooftop Stairwell Penthouse (옥탑 계단실, x=123..144, y=2..25) & HVAC
    cv.rect(125, 12, 146, 26, C("midori", 1))
    cv.box(122, 2, 144, 6, C("brick", 1), C("rooftile", 3))
    cv.hline(123, 143, 3, C("rooftile", 5))
    cv.box(123, 6, 143, 24, C("brick", 2), C("cream", 5))
    cv.vline(124, 7, 23, C("white", 6))
    cv.box(129, 11, 136, 24, C("steel", 1), C("tile", 3))
    cv.p(134, 17, C("white", 6))
    draw_hvac_unit(cv, 108, 17, 13, 9)

    # Wing Cornice Band (y=37..39)
    cv.hline(2, 154, 37, C("cream", 6))
    cv.hline(2, 154, 38, C("cream", 4))
    cv.hline(3, 153, 39, C("brick", 1))

    # --- CENTRAL STEPPED CLOCK-PEDIMENT BAY WITH ANALOG CLOCK (x=50..109, y=1..39) ---
    ped_steps = [
        (72, 87, 1),
        (67, 92, 2),
        (62, 97, 3),
        (57, 102, 4),
        (53, 106, 5),
        (51, 108, 6),
    ]
    for px0, px1, py in ped_steps:
        cv.hline(px0, px1, py, C("rooftile", 3))
        cv.hline(px0 + 1, px1 - 1, py + 1, C("cream", 6))

    cv.box(50, 7, 109, 25, C("brick", 1), C("brick", 4))
    cv.box(53, 8, 106, 24, C("cream", 4), C("cream", 5))
    # Decorative vertical brick-and-stone fluted reliefs flanking the clock
    for fx in (57, 60, 99, 102):
        cv.vline(fx, 10, 22, C("brick", 3))
        cv.vline(fx + 1, 10, 22, C("cream", 6))

    # Crisp Round Analog School Clock (cx=79, cy=16, r=7)
    ccx, ccy = 79, 16
    for ry in range(9, 24):
        for rx in range(72, 87):
            d2 = (rx - ccx) ** 2 + (ry - ccy) ** 2
            if d2 <= 50:
                if d2 >= 34:
                    cv.p(rx, ry, C("navy", 1))
                else:
                    cv.p(rx, ry, C("white", 6))
    for tx, ty in ((ccx, ccy - 5), (ccx, ccy + 5), (ccx - 5, ccy), (ccx + 5, ccy)):
        cv.p(tx, ty, C("cream", 2))
    cv.vline(ccx, ccy - 4, ccy, C("kuro", 0))
    cv.hline(ccx, ccx + 3, ccy, C("red", 3))
    cv.p(ccx, ccy, C("kuro", 0))

    # School Nameplate Plaque ("버들고등학교", x=48..111, y=25..38)
    cv.box(48, 25, 111, 38, C("brick", 1), C("cream", 6))
    cv.hline(49, 110, 26, C("white", 6))
    cv.hline(49, 110, 37, C("cream", 3))
    draw_text_9(cv, 55, 27, "버들고등학교", C("navy", 1), shadow=C("cream", 3), gap=1)

    # --- 4-STORY RED-BRICK & CREAM FACADE (y=40..142) ---
    fill_brick_wall(cv, 4, 40, 152, 142, seed=71)
    cv.vline(3, 40, 142, C("brick", 1))
    cv.vline(153, 40, 142, C("brick", 0))

    # Cream vertical pilasters framing outer walls, wing bays, and central bay
    pilasters = [(4, 6), (29, 31), (51, 54), (105, 108), (128, 130), (150, 152)]
    for px0, px1 in pilasters:
        cv.rect(px0, 40, px1, 142, C("cream", 5))
        cv.vline(px0, 40, 142, C("brick", 1) if px0 in (4, 51, 105) else C("cream", 6))
        cv.vline(px1, 40, 142, C("cream", 3))

    # Horizontal cream spandrel ledges separating 4F / 3F / 2F / 1F
    # 4F: y=42..55 | 3F: y=60..73 | 2F: y=78..91 | 1F: y=97..142
    for band_y in (56, 74, 92):
        cv.hline(5, 151, band_y, C("cream", 6))
        cv.hline(5, 151, band_y + 1, C("cream", 4))
        cv.hline(5, 151, band_y + 2, C("brick", 2))

    # 4 Floors of Sliding Classroom Windows on Left & Right Wings
    wing_bays = [(9, 27), (33, 49), (110, 126), (132, 148)]
    for f_idx, fy in enumerate((42, 60, 78, 102)):
        win_h = 12 if f_idx < 3 else 15
        for b_idx, (wx0, wx1) in enumerate(wing_bays):
            cv.box(wx0, fy, wx1, fy + win_h, C("cream", 6), C("glass", 3))
            # Fluorescent classroom light strip + green chalkboard + curtains + desks
            cv.hline(wx0 + 2, wx1 - 2, fy + 1, C("white", 6))
            cv.rect(wx0 + 2, fy + 3, wx0 + 8, fy + 7, C("foliage", 2))
            cv.hline(wx0 + 3, wx0 + 6, fy + 4, C("white", 6))
            if (f_idx + b_idx) % 2 == 0:
                cv.rect(wx1 - 3, fy + 2, wx1 - 1, fy + win_h - 1, C("cream", 5))
            else:
                cv.rect(wx0 + 1, fy + 2, wx0 + 2, fy + win_h - 1, C("cream", 5))
            for dx_d in range(wx0 + 2, wx1 - 3, 4):
                cv.hline(dx_d, dx_d + 2, fy + win_h - 2, C("cedar", 4))
            # Sliding aluminum window mullions & horizontal transom
            m1 = wx0 + (wx1 - wx0) // 3
            m2 = wx0 + 2 * (wx1 - wx0) // 3
            cv.vline(m1, fy + 1, fy + win_h - 1, C("steel", 5))
            cv.vline(m2, fy + 1, fy + win_h - 1, C("steel", 5))
            cv.hline(wx0 + 1, wx1 - 1, fy + 5, C("steel", 4))
            cv.hline(wx0 - 1, wx1 + 1, fy + win_h, C("cream", 4))

    # Central Bay 4F Ribbon Window (y=42..54)
    cv.box(57, 42, 102, 54, C("cream", 6), C("glass", 4))
    cv.hline(58, 101, 43, C("white", 6))
    for mx in (68, 79, 90):
        cv.vline(mx, 43, 53, C("cream", 5))

    # --- HANGUL MOTTO BANNER ("성실·창의", x=54..105, y=56..69) ---
    cv.box(54, 56, 105, 69, C("yellow", 4), C("navy", 2))
    cv.hline(55, 104, 57, C("blue", 3))
    cv.hline(55, 104, 68, C("navy", 0))
    draw_text_9(cv, 61, 58, "성실·창의", C("white", 6), shadow=C("navy", 0), gap=1)

    # Central Bay 3F & 2F Hall Windows (y=71..81 and y=83..93)
    for fy, fh in ((71, 9), (83, 9)):
        cv.box(57, fy, 102, fy + fh, C("cream", 6), C("glass", 3))
        cv.hline(58, 101, fy + 1, C("glass", 5))
        for mx in (68, 79, 90):
            cv.vline(mx, fy + 1, fy + fh - 1, C("cream", 5))

    # --- CENTRAL STONE PORTICO ENTRANCE AT dx=4..5 (x=64..95, portico x=52..107, y=95..143) ---
    # Projecting 3/4 stone portico roof slab & cornice (y=95..103)
    cv.box(51, 95, 108, 103, C("stone", 1), C("stone", 5))
    cv.rect(52, 96, 107, 99, C("stone", 6))
    cv.hline(52, 107, 100, C("cream", 6))
    cv.hline(52, 107, 102, C("stone", 3))

    # Silver Flagpole & Crisp Taegeukgi Flag (태극기) + School Flag mounted above Portico!
    # Main Taegeukgi pole (x=76, y=75..97) + cloth (x=77..89, y=76..84)
    cv.vline(76, 75, 97, C("steel", 5))
    cv.p(76, 74, C("yellow", 5))
    cv.box(77, 76, 89, 84, C("coolwhite", 3), C("white", 6))
    # Red/blue Taegeuk circle
    cv.hline(82, 84, 78, C("red", 4))
    cv.hline(81, 83, 79, C("red", 4))
    cv.p(84, 79, C("blue", 3))
    cv.p(81, 80, C("red", 3))
    cv.hline(82, 84, 80, C("blue", 3))
    cv.hline(82, 84, 81, C("blue", 4))
    # 4 Geon-Gon-Gam-Ri trigram marks
    for gx, gy in ((79, 77), (87, 77), (79, 82), (87, 82)):
        cv.p(gx, gy, C("kuro", 1))
        cv.p(gx, gy + 1, C("kuro", 2))

    # Companion Green School Flag on left pole (x=62, y=78..97)
    cv.vline(62, 78, 97, C("steel", 5))
    cv.p(62, 77, C("yellow", 5))
    cv.box(63, 79, 72, 85, C("green", 1), C("green", 3))
    cv.rect(66, 81, 69, 83, C("yellow", 5))

    # Grand Fluted Stone Portico Columns (x=53..58 and x=101..106, y=104..137)
    for cx0 in (53, 101):
        cv.rect(cx0, 104, cx0 + 5, 137, C("stone", 5))
        cv.vline(cx0, 104, 137, C("stone", 2))
        cv.vline(cx0 + 1, 104, 137, C("white", 6))
        cv.vline(cx0 + 3, 106, 133, C("stone", 4))
        cv.rect(cx0 - 1, 133, cx0 + 6, 137, C("stone", 3))
        cv.hline(cx0 - 1, cx0 + 6, 133, C("stone", 6))

    # Recessed Foyer & Double Sliding Entrance Doors centered at dx=4..5 (x=64..95, y=104..137)
    cv.box(59, 104, 100, 137, C("stone", 2), C("cream", 5))
    cv.hline(60, 99, 105, C("yellow", 5))
    door_panes = [(61, 66), (67, 78), (81, 92), (93, 98)]
    for px0, px1 in door_panes:
        cv.box(px0, 108, px1, 137, C("steel", 4), C("glass", 3))
        for gy in range(109, 137):
            if (px0 + gy) % 7 == 0:
                cv.p(px0 + 1, gy, C("glass", 6))
            elif gy >= 127 and 67 <= px0 <= 81:
                # Warm wooden shoe-lockers (신발장) visible inside foyer
                cv.hline(px0 + 1, px1 - 1, gy, C("cedar", 5) if gy % 2 == 0 else C("cedar", 4))
        cv.hline(px0 + 1, px1 - 1, 121, C("yellow", 4))
    cv.rect(79, 108, 80, 137, C("steel", 2))
    cv.vline(79, 108, 137, C("steel", 6))

    # Broad Granite Portico Steps flush to y=143 across dx=4..5 (x=52..107)
    for sy, sc in ((138, C("stone", 6)), (139, C("stone", 5)), (140, C("stone", 6)), (141, C("stone", 4)), (142, C("stone", 3)), (143, C("stone", 1))):
        cv.hline(52, 107, sy, sc)

    # Campus Notice Board & Manicured Forsythia/Azalea Planters along 1F Wings
    cv.box(34, 120, 47, 131, C("wood", 2), C("cream", 5))
    cv.hline(35, 46, 121, C("green", 3))
    for bx in (36, 40, 43):
        cv.rect(bx, 123, bx + 2, 128, C("white", 6))
    draw_planter(cv, 8, 48, 142, flowers=C("yellow", 5))
    draw_planter(cv, 111, 149, 142, flowers=C("pink", 4))

    return cv


# ==============================================================================
# 2. mc-ogv2-bld-kr-science-wing.png (112x128, 7x8 tiles) — 한국 천문돔 과학실험관
# ==============================================================================
def build_science_wing() -> Canvas:
    cv = Canvas(112, 128)

    # Right drop shadow & ground contact shadow
    cv.rect(106, 18, 109, 126, C("pavement", 0))
    cv.hline(3, 109, 127, C("pavement", 0))

    # --- 3/4 FLAT ROOF + GLEAMING SILVER OBSERVATORY DOME + SOLAR PV RACK (y=2..41) ---
    cv.box(4, 14, 105, 40, C("coolwhite", 0), C("concrete", 3))
    cv.hline(5, 104, 15, C("white", 6))
    cv.hline(6, 103, 16, C("coolwhite", 3))
    for sx, hi in ((4, C("white", 6)), (103, C("coolwhite", 4))):
        cv.vline(sx, 14, 40, C("coolwhite", 0))
        cv.vline(sx + 1, 15, 39, hi)
        cv.vline(sx + 2, 16, 39, C("coolwhite", 2))

    # Waterproof dark-slate roof deck texture (x=7..102, y=17..39)
    for ry in range(17, 40):
        for rx in range(7, 103):
            h = _hnoise(rx, ry, 43)
            c = C("pavement", 3) if h > 150 else (C("concrete", 3) if h < 45 else C("pavement", 2))
            cv.p(rx, ry, c)
    for gx in (28, 48, 92):
        cv.vline(gx, 17, 39, C("pavement", 1))

    # Angled Rooftop Solar PV Rack on Left (태양광 발전 패널, x=9..42, y=18..36)
    for row_y in (18, 28):
        cv.rect(10, row_y + 2, 43, row_y + 8, C("pavement", 0))
        cv.box(9, row_y, 41, row_y + 7, C("steel", 5), C("navy", 1))
        for py in range(row_y + 1, row_y + 7):
            for px in range(10, 41):
                if (px - 10) % 6 == 0:
                    cv.p(px, py, C("glass", 5))
                elif py == row_y + 3:
                    cv.p(px, py, C("blue", 4))
                else:
                    cv.p(px, py, C("blue", 2) if (px + py) % 3 == 0 else C("navy", 2))
        cv.hline(9, 41, row_y, C("white", 6))

    # Gleaming Silver Hemispherical Astronomical Observatory Dome (천문대 돔, cx=70, y=2..35)
    dcx = 70
    # Cast shadow on roof deck
    cv.rect(50, 24, 96, 36, C("pavement", 0))
    # Cylindrical Observatory Drum Base (x=48..92, y=23..34)
    for dy in range(23, 35):
        for dx in range(48, 93):
            rel = dx - dcx
            if abs(rel) == 22:
                c = C("steel", 1)
            elif dy in (23, 24):
                # Azimuth rotation steel rail collar
                c = C("teal", 3) if abs(rel) < 16 else C("steel", 2)
            elif rel < -10:
                c = C("coolwhite", 5)
            elif rel < 4:
                c = C("white", 6)
            elif rel < 14:
                c = C("coolwhite", 4)
            else:
                c = C("coolwhite", 2)
            cv.p(dx, dy, c)
    cv.hline(49, 91, 34, C("steel", 1))

    # Silver Hemisphere Dome (x=48..92, y=2..23, rx=22, ry=20) with Open Shutter Slit!
    for dy in range(2, 24):
        ny = (dy - 23.0) / 20.5  # -1.0 at apex, 0.0 at drum rim
        max_x2 = max(0.0, 1.0 - ny * ny)
        half_w = int(round(22.0 * math.sqrt(max_x2)))
        for dx in range(dcx - half_w, dcx + half_w + 1):
            nx = (dx - dcx) / 22.0
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))

            # Curved astronomical observation shutter slit sweeping from crown toward upper-right
            slit_center = 3.5 - 2.0 * ny
            dist_slit = abs((dx - dcx) - slit_center)
            if dy <= 21 and dist_slit <= 2.6:
                if dist_slit >= 1.8:
                    # Raised silver shutter guide rails
                    c = C("white", 6) if dx < dcx + slit_center else C("steel", 4)
                else:
                    # Deep open observatory aperture + brass/glass telescope objective glint inside!
                    if 10 <= dy <= 14 and abs((dx - dcx) - slit_center) < 1.1:
                        c = C("glass", 5) if dy in (11, 12) else C("yellow", 5)
                    else:
                        c = C("navy", 0) if dy < 15 else C("kuro", 0)
                cv.p(dx, dy, c)
                continue

            # Outer silhouette rim in dark steel (non-black!)
            if abs(dx - dcx) == half_w or (dy == 2 and abs(dx - dcx) <= half_w):
                cv.p(dx, dy, C("steel", 1))
                continue

            # Top-left directional lighting across silver dome + meridian panel ribs
            illum = (-0.55 * nx) + (-0.45 * ny) + (0.70 * nz)
            if abs(dx - dcx + int(ny * 4)) == 11:
                c = C("steel", 3)
            elif illum > 0.86:
                c = C("white", 6)
            elif illum > 0.68:
                c = C("coolwhite", 5)
            elif illum > 0.48:
                c = C("steel", 6)
            elif illum > 0.28:
                c = C("steel", 5)
            elif illum > 0.10:
                c = C("steel", 4)
            else:
                c = C("steel", 2)
            cv.p(dx, dy, c)

    # Weather vane / optical sensor mast on left roof corner
    cv.vline(45, 7, 18, C("steel", 5))
    cv.hline(43, 47, 9, C("teal", 4))
    cv.p(45, 7, C("yellow", 5))

    # --- PARAPET CORNICE & SCIENCE FASCIA SIGNBOARD ("과학실험관", y=40..53) ---
    cv.hline(3, 106, 40, C("teal", 4))
    cv.hline(3, 106, 41, C("teal", 2))
    cv.box(7, 42, 102, 53, C("teal", 2), C("white", 6))
    cv.hline(8, 101, 52, C("coolwhite", 4))

    # Crisp Atom Orbital Icon on left of signboard (x=12..24, y=43..51)
    cv.box(12, 43, 24, 51, C("teal", 4), C("navy", 1))
    for ax, ay in ((15, 45), (16, 44), (20, 44), (21, 45), (15, 49), (16, 50), (20, 50), (21, 49), (14, 47), (22, 47)):
        cv.p(ax, ay, C("teal", 5))
    cv.rect(17, 46, 19, 48, C("yellow", 5))
    cv.p(18, 47, C("white", 6))
    draw_text_9(cv, 32, 43, "과학실험관", C("navy", 1), shadow=C("coolwhite", 3), gap=1)

    # --- 3-STORY PALE GRANITE & TEAL LAB-WINDOW FACADE (y=54..126) ---
    for wy in range(54, 127):
        for wx in range(4, 106):
            if wy % 5 == 0:
                cv.p(wx, wy, C("coolwhite", 3))
            elif (wx + (4 if (wy // 5) % 2 else 0)) % 9 == 0:
                cv.p(wx, wy, C("coolwhite", 4))
            else:
                h = _hnoise(wx, wy, 53)
                cv.p(wx, wy, C("white", 6) if h > 190 else (C("coolwhite", 4) if h < 45 else C("white", 5)))

    cv.vline(4, 54, 126, C("coolwhite", 1))
    cv.vline(5, 54, 126, C("white", 6))
    cv.vline(104, 54, 126, C("coolwhite", 2))
    cv.vline(105, 54, 126, C("coolwhite", 0))

    # Teal vertical architectural fins framing central bay (dx=3 = x=48..63) & outer edges
    for fx in (7, 43, 66, 102):
        cv.vline(fx, 54, 124, C("teal", 3))
        cv.vline(fx + 1, 54, 124, C("teal", 5) if fx < 66 else C("teal", 2))

    # Spandrel bands under 3F & 2F
    for sp_y in (71, 90):
        cv.hline(6, 103, sp_y, C("teal", 3))
        cv.hline(6, 103, sp_y + 1, C("white", 6))
        cv.hline(6, 103, sp_y + 2, C("coolwhite", 3))

    # 3F & 2F Teal-Framed Science Lab Windows
    lab_windows = [
        # 3F: left, center, right
        (10, 40, 56, 70),
        (46, 63, 56, 70),
        (69, 99, 56, 70),
        # 2F: left & right (center 2F holds the sculptural Atom & Telescope emblem!)
        (10, 40, 75, 89),
        (69, 99, 75, 89),
    ]
    for wx0, wx1, wy0, wy1 in lab_windows:
        cv.box(wx0, wy0, wx1, wy1, C("teal", 1), C("glass", 3))
        for gy in range(wy0 + 1, wy1):
            for gx in range(wx0 + 1, wx1):
                if gy == wy0 + 1 and (gx % 8) in (2, 3, 4, 5):
                    cv.p(gx, gy, C("white", 6))  # clean-room LED ceiling bars
                elif (gx + gy) % 10 in (0, 1):
                    cv.p(gx, gy, C("glass", 5))
                elif gy >= wy1 - 4 and (gx % 7) in (1, 2, 3):
                    # White lab fume hood / reagent glassware glint
                    cv.p(gx, gy, C("coolwhite", 5) if gy > wy1 - 3 else C("teal", 5))
                else:
                    cv.p(gx, gy, C("glass", 3) if gy > wy0 + 3 else C("glass", 2))
        mx = (wx0 + wx1) // 2
        cv.vline(mx, wy0 + 1, wy1 - 1, C("teal", 4))
        cv.hline(wx0 + 1, wx1 - 1, wy0 + 5, C("teal", 3))
        cv.hline(wx0, wx1, wy1, C("coolwhite", 5))

    # --- CENTRAL SCULPTURAL ATOM & TELESCOPE EMBLEM MEDALLION (x=46..63, y=75..89) ---
    cv.box(46, 75, 63, 89, C("teal", 4), C("navy", 1))
    cv.box(47, 76, 62, 88, C("navy", 3), C("navy", 1))
    # Intersecting teal electron orbit + golden refracting telescope tube!
    cv.line(49, 86, 60, 78, C("yellow", 5))
    cv.line(50, 86, 60, 79, C("orange", 4))
    cv.p(61, 78, C("glass", 6))  # telescope objective lens
    cv.line(54, 83, 52, 87, C("steel", 5))  # tripod leg 1
    cv.line(55, 83, 57, 87, C("steel", 5))  # tripod leg 2
    for ox, oy in ((50, 79), (52, 78), (57, 85), (59, 84), (50, 82), (59, 81)):
        cv.p(ox, oy, C("teal", 5))

    # --- 1F LAB LOBBY & CENTRAL GLASS ENTRANCE AT dx=3 (x=48..63, y=93..127) ---
    # 1F Left & Right Science Showcase Windows
    for wx0, wx1 in ((10, 39), (70, 99)):
        cv.box(wx0, 96, wx1, 114, C("teal", 1), C("glass", 3))
        cv.hline(wx0 + 2, wx1 - 2, 97, C("white", 6))
        cv.vline((wx0 + wx1) // 2, 97, 113, C("teal", 4))
        cv.rect(wx0 + 3, 108, wx1 - 3, 113, C("coolwhite", 5))

    # Cantilevered Teal-Steel & Glass Skylight Canopy over dx=3 (x=41..68, y=93..98)
    cv.box(41, 93, 68, 98, C("teal", 1), C("teal", 4))
    for gx in (43, 50, 57, 63):
        cv.rect(gx, 94, gx + 4, 96, C("glass", 5))
    cv.hline(42, 67, 97, C("white", 6))

    # Central Automatic Double Glass Entrance Doors centered on dx=3 (x=48..63)
    cv.box(43, 99, 66, 123, C("steel", 2), C("glass", 2))
    for px0, px1 in ((44, 47), (48, 55), (56, 63), (64, 65)):
        cv.box(px0, 100, px1, 123, C("teal", 4), C("glass", 3))
        for gy in range(101, 123):
            if (px0 + gy) % 6 == 0:
                cv.p(px0 + 1, gy, C("glass", 6))
        cv.hline(px0 + 1, px1 - 1, 111, C("teal", 5))
    cv.vline(55, 100, 123, C("steel", 1))
    cv.vline(56, 100, 123, C("white", 6))

    # Granite Entrance Steps flush to y=127 across dx=3 (x=42..67)
    cv.hline(42, 67, 124, C("white", 6))
    cv.hline(41, 68, 125, C("coolwhite", 4))
    cv.hline(41, 68, 126, C("stone", 4))
    cv.hline(43, 66, 127, C("stone", 2))

    # Pale-granite base plinth & cool blue hydrangea planters
    cv.rect(5, 120, 40, 126, C("stone", 4))
    cv.rect(69, 120, 104, 126, C("stone", 4))
    draw_planter(cv, 9, 38, 126, flowers=C("blue", 5))
    draw_planter(cv, 71, 100, 126, flowers=C("white", 6))

    return cv


# ==============================================================================
# 3. mc-ogv2-bld-kr-art-music-hall.png (112x128, 7x8 tiles) — 한국 예체능 실기관
# ==============================================================================
def build_art_music_hall() -> Canvas:
    cv = Canvas(112, 128)

    # Right drop shadow & ground contact shadow
    cv.rect(106, 16, 109, 126, C("pavement", 0))
    cv.hline(3, 109, 127, C("pavement", 0))

    # --- 3/4 ROOF WITH 3 ANGLED NORTH-LIGHT SAWTOOTH STUDIO SKYLIGHTS (북창 천창, y=4..40) ---
    cv.box(4, 10, 105, 39, C("brick", 1), C("stone", 4))
    cv.hline(5, 104, 11, C("cream", 6))
    for sx, hi in ((4, C("cream", 6)), (103, C("cream", 4))):
        cv.vline(sx, 10, 39, C("brick", 1))
        cv.vline(sx + 1, 11, 38, hi)
        cv.vline(sx + 2, 12, 38, C("rooftile", 3))

    # Terracotta gravel roof deck around skylights (x=7..102, y=12..38)
    for ry in range(12, 39):
        for rx in range(7, 103):
            cv.p(rx, ry, C("stone", 4) if _hnoise(rx, ry, 61) > 120 else C("stone", 3))

    # 3 Sculpted 3/4 Sawtooth North-Light Studio Skylight Monitors (x=10..36, 42..68, 74..100)
    for sx0 in (10, 42, 74):
        sx1 = sx0 + 25
        # Shadow cast on roof deck
        cv.rect(sx0 + 2, 15, sx1 + 2, 36, C("stone", 1))
        # Upper sloped terracotta/copper sawtooth roof backplane (y=5..19)
        for ry in range(5, 20):
            inset = max(0, (12 - ry) // 2)
            for rx in range(sx0 + inset, sx1 + 1):
                if rx == sx0 + inset or rx == sx1 or ry == 5:
                    c = C("rooftile", 1)
                elif (rx - sx0) % 4 == 0:
                    c = C("rooftile", 3)
                else:
                    c = C("rooftile", 5) if ry < 11 else C("rooftile", 4)
                cv.p(rx, ry, c)
        cv.hline(sx0 + 1, sx1 - 1, 6, C("rooftile", 6))
        # Angled North-Light Glazed Studio Skylight Clerestory Face (y=20..33)
        cv.box(sx0, 20, sx1, 34, C("steel", 2), C("glass", 4))
        cv.hline(sx0, sx1, 20, C("cream", 6))
        for gy in range(21, 34):
            for gx in range(sx0 + 1, sx1):
                if (gx - sx0) % 5 == 0:
                    cv.p(gx, gy, C("steel", 5))
                elif (gx + gy) % 7 in (0, 1):
                    cv.p(gx, gy, C("white", 6))
                elif gy < 26:
                    cv.p(gx, gy, C("glass", 5))
                else:
                    cv.p(gx, gy, C("glass", 3))
        cv.hline(sx0, sx1, 34, C("cream", 5))

    # --- WARM TERRACOTTA & CREAM CORNICE + SIGNBOARD ("예체능관", y=39..52) ---
    cv.hline(3, 106, 39, C("cream", 6))
    cv.hline(3, 106, 40, C("rooftile", 4))
    cv.box(14, 41, 95, 52, C("brick", 1), C("cream", 6))
    cv.hline(15, 94, 42, C("white", 6))
    cv.hline(15, 94, 51, C("cream", 3))

    # Crisp Eighth-Note / Clef Emblem on left of signboard (x=19..29, y=42..50)
    note_rows = [
        "...#####",
        "...#...#",
        "...#####",
        "...#...#",
        "...#...#",
        ".###.###",
        "####.###",
        ".##.....",
    ]
    cv.bitmap(19, 43, note_rows, C("rooftile", 3), shadow=C("cream", 3))
    draw_text_9(cv, 34, 42, "예체능관", C("wood", 1), shadow=C("cream", 3), gap=1)
    # 3 colorful ceramic accent diamonds on right of signboard (x=75..89)
    for dx_m, mc in ((76, C("teal", 4)), (81, C("yellow", 4)), (86, C("red", 4))):
        cv.rect(dx_m, 45, dx_m + 2, 48, mc)

    # --- WARM TERRACOTTA & CREAM FACADE (y=53..126) ---
    for wy in range(53, 127):
        for wx in range(4, 106):
            if wy % 4 == 0:
                cv.p(wx, wy, C("rooftile", 3))
            else:
                off = 3 if (wy // 4) % 2 else 0
                if (wx + off) % 6 == 0:
                    cv.p(wx, wy, C("brick", 3))
                else:
                    h = _hnoise(wx, wy, 83)
                    cv.p(wx, wy, C("rooftile", 5) if h > 190 else (C("brick", 4) if h < 70 else C("rooftile", 4)))

    # Cream sculpted pilasters framing left mural wing, center entrance bay (dx=3), and right studio wing
    for px0, px1 in ((4, 6), (39, 41), (68, 70), (103, 105)):
        cv.rect(px0, 53, px1, 126, C("cream", 5))
        cv.vline(px0, 53, 126, C("brick", 1))
        cv.vline(px1, 53, 126, C("cream", 3))

    # --- LEFT WING: COLORFUL GEOMETRIC CERAMIC MURAL PANEL (도자 기하학 벽화, x=9..36, y=56..93) ---
    cv.box(8, 55, 37, 94, C("brick", 1), C("cream", 6))
    cv.box(9, 56, 36, 93, C("cream", 4), C("cream", 5))
    # Geometric modernist ceramic composition inside (x=10..35, y=57..92)
    for my in range(57, 93):
        for mx in range(10, 36):
            # Golden sun circle centered at (19, 67), r=6
            d_sun = (mx - 19) ** 2 + (my - 67) ** 2
            # Teal quarter-circle wave from bottom-right (35, 92), r=18
            d_wave = (mx - 35) ** 2 + (my - 92) ** 2
            if d_sun <= 36:
                mc = C("yellow", 5) if d_sun <= 16 else C("orange", 4)
            elif 210 <= d_wave <= 340:
                mc = C("teal", 4)
            elif d_wave < 210:
                mc = C("blue", 3) if d_wave > 95 else C("pink", 4)
            elif mx + my < 82:
                mc = C("teal", 5)
            elif mx > 27 and my < 74:
                mc = C("red", 4)
            else:
                mc = C("cream", 6)
            # Subtle kiln-glazed ceramic tile grid lines every 4px
            if (mx - 10) % 4 == 0 or (my - 57) % 4 == 0:
                if mc == C("cream", 6):
                    mc = C("cream", 4)
            cv.p(mx, my, mc)

    # --- HELPER FOR TALL ARCHED STUDIO WINDOWS ---
    def draw_arched_window(wx0: int, wy0: int, wx1: int, wy1: int, show_easel: bool = False) -> None:
        arch_cx = (wx0 + wx1) // 2
        arch_r = (wx1 - wx0) // 2
        arch_cy = wy0 + arch_r
        # Arched top & cream keystone trim
        for ay in range(wy0 - 1, arch_cy + 1):
            for ax in range(wx0 - 1, wx1 + 2):
                d2 = (ax - arch_cx) ** 2 + (ay - arch_cy) ** 2
                if d2 <= (arch_r + 1) ** 2:
                    if d2 >= (arch_r - 0.5) ** 2:
                        cv.p(ax, ay, C("white", 6) if ay == wy0 - 1 and abs(ax - arch_cx) <= 1 else C("cream", 6))
                    else:
                        cv.p(ax, ay, C("glass", 4) if (ax + ay) % 5 == 0 else C("glass", 3))
        # Rectangular lower body
        cv.box(wx0, arch_cy, wx1, wy1, C("cream", 6), C("glass", 3))
        for gy in range(arch_cy, wy1):
            for gx in range(wx0 + 1, wx1):
                if (gx + gy) % 8 in (0, 1):
                    cv.p(gx, gy, C("glass", 5))
        if show_easel:
            # Wooden artist easel & white canvas visible inside studio!
            ex = arch_cx
            cv.rect(ex - 2, wy1 - 9, ex + 2, wy1 - 4, C("white", 6))
            cv.p(ex - 1, wy1 - 7, C("red", 4))
            cv.p(ex + 1, wy1 - 6, C("teal", 4))
            cv.vline(ex, wy1 - 10, wy1 - 2, C("cedar", 4))
            cv.p(ex - 2, wy1 - 2, C("cedar", 3))
            cv.p(ex + 2, wy1 - 2, C("cedar", 3))
        # Mullions & stone sill
        cv.vline(arch_cx, wy0 + 1, wy1 - 1, C("cream", 5))
        cv.hline(wx0 + 1, wx1 - 1, arch_cy, C("cream", 5))
        cv.hline(wx0 - 1, wx1 + 1, wy1, C("cream", 4))
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("brick", 1))

    # Central Recital Arch Window (x=45..64, y=56..83) + Right Wing Twin Tall Arched Studio Windows
    draw_arched_window(45, 56, 64, 82, show_easel=False)
    # Grand piano dark-wood silhouette inside central recital window
    cv.rect(49, 75, 58, 79, C("kuro", 1))
    cv.hline(50, 57, 77, C("white", 6))

    draw_arched_window(73, 56, 86, 88, show_easel=True)
    draw_arched_window(88, 56, 101, 88, show_easel=True)

    # --- MUSICAL CLEF MEDALLION + DOUBLE WOOD/GLASS ENTRANCE AT dx=3 (x=48..63) ---
    # Sculpted Bronze Treble-Clef Medallion above entrance (x=49..60, y=85..95)
    cv.box(49, 85, 60, 95, C("cream", 6), C("wood", 2))
    clef_rows = [
        "...##..",
        "..#..#.",
        "..#....",
        "..###..",
        ".#.#.#.",
        ".#.#.#.",
        "..###..",
        "...#...",
        "..##...",
    ]
    cv.bitmap(51, 86, clef_rows, C("yellow", 5))

    # Projecting Terracotta & Timber Entrance Canopy (x=42..67, y=96..101)
    cv.box(42, 96, 67, 101, C("wood", 1), C("rooftile", 4))
    cv.hline(43, 66, 97, C("rooftile", 5))
    cv.hline(43, 66, 100, C("cedar", 5))

    # Double Cedar-Wood & Arched-Glass Doors centered on dx=3 (x=48..63, frame x=45..64, y=102..123)
    cv.box(45, 102, 64, 123, C("wood", 1), C("cedar", 4))
    for dx0, dx1 in ((47, 54), (55, 62)):
        cv.box(dx0, 103, dx1, 123, C("wood", 2), C("cedar", 4))
        cv.box(dx0 + 1, 105, dx1 - 1, 115, C("wood", 2), C("glass", 4))
        cv.p(dx0 + 2, 106, C("glass", 6))
        cv.p(dx0 + 3, 107, C("glass", 6))
    cv.p(53, 117, C("yellow", 5))
    cv.p(56, 117, C("yellow", 5))

    # Terracotta & Stone Steps flush to y=127 across dx=3 (x=43..66)
    cv.hline(43, 66, 124, C("cream", 6))
    cv.hline(42, 67, 125, C("stone", 5))
    cv.hline(42, 67, 126, C("rooftile", 3))
    cv.hline(44, 65, 127, C("brick", 1))

    # 1F Music Practice Windows & Flower Planters on Left & Right
    for wx0, wx1 in ((10, 36), (73, 100)):
        cv.box(wx0, 98, wx1, 115, C("cream", 6), C("glass", 3))
        cv.hline(wx0 + 2, wx1 - 2, 99, C("cream", 6))
        cv.vline((wx0 + wx1) // 2, 99, 114, C("cream", 5))
        cv.hline(wx0 - 1, wx1 + 1, 116, C("cream", 4))
    draw_planter(cv, 9, 37, 126, flowers=C("orange", 4))
    draw_planter(cv, 72, 101, 126, flowers=C("pink", 4))

    return cv


# ==============================================================================
# 4. mc-ogv2-bld-kr-maejeom-pavilion.png (80x80, 5x5 tiles) — 한국 학교 매점 파빌리온
# ==============================================================================
def build_maejeom_pavilion() -> Canvas:
    cv = Canvas(80, 80)

    # Right drop shadow & ground contact shadow
    cv.rect(75, 10, 78, 78, C("pavement", 0))
    cv.hline(3, 78, 79, C("pavement", 0))

    # --- 3/4 SLOPED GREEN METAL ROOF WITH SKYLIGHT (y=4..25, ~28% height) ---
    cv.rect(4, 4, 74, 6, C("green", 4))
    cv.hline(4, 74, 4, C("green", 5))
    cv.hline(4, 74, 6, C("midori", 2))

    # Standing-seam green metal roof plane (x=3..75, y=7..24)
    for ry in range(7, 25):
        for rx in range(3, 76):
            if rx in (3, 75):
                cv.p(rx, ry, C("green", 0))
            elif rx in (4, 74):
                cv.p(rx, ry, C("midori", 5))
            else:
                seam = (rx - 5) % 5
                if seam == 0:
                    c = C("green", 4) if ry < 15 else C("midori", 4)
                elif seam == 1:
                    c = C("green", 1)
                else:
                    c = C("green", 3) if ry < 16 else C("midori", 3)
                cv.p(rx, ry, c)

    # Rooftop Glazed Daylight Skylight (천창, x=26..52, y=9..20)
    cv.rect(28, 11, 54, 21, C("green", 0))
    cv.box(26, 9, 52, 20, C("steel", 4), C("glass", 4))
    cv.hline(26, 52, 9, C("white", 6))
    for sy in range(10, 20):
        for sx in range(27, 52):
            if sx == 39:
                cv.p(sx, sy, C("steel", 5))
            elif (sx + sy) % 6 in (0, 1):
                cv.p(sx, sy, C("white", 6))
            elif sy < 14:
                cv.p(sx, sy, C("glass", 5))
            else:
                cv.p(sx, sy, C("glass", 3))

    # Small stainless roof vent cap on right (x=61..66, y=7..13)
    cv.box(61, 8, 66, 13, C("steel", 1), C("steel", 4))
    cv.hline(60, 67, 7, C("steel", 6))

    # Timber Eave & Crisp Hangul "매점" Signboard (y=25..38)
    cv.hline(2, 76, 25, C("cedar", 6))
    cv.hline(2, 76, 26, C("wood", 2))
    cv.rect(4, 27, 74, 38, C("cedar", 4))
    for wx in range(5, 74, 4):
        cv.vline(wx, 27, 38, C("cedar", 3))

    # Central Signboard Plaque ("매점", x=18..61, y=26..38)
    cv.box(18, 26, 61, 38, C("wood", 1), C("cream", 6))
    cv.hline(19, 60, 27, C("white", 6))
    cv.hline(19, 60, 37, C("cream", 3))
    # Cute melon-bread / snack bun icon on left (x=22..29, y=29..35)
    cv.rect(23, 30, 28, 34, C("orange", 4))
    cv.hline(24, 27, 29, C("yellow", 5))
    cv.p(25, 31, C("yellow", 5))
    cv.p(27, 32, C("yellow", 5))
    cv.hline(23, 28, 35, C("wood", 3))
    draw_text_9(cv, 33, 28, "매점", C("red", 3), shadow=C("cream", 3), gap=2)

    # --- GREEN-AND-CREAM STRIPED AWNING (x=3..75, y=39..46) ---
    for ay in range(39, 46):
        inset = (45 - ay) // 3
        for ax in range(3 + inset, 76 - inset):
            stripe = ((ax - 3) // 4) % 2
            if ay == 39:
                c = C("steel", 3)
            elif stripe == 0:
                c = C("green", 3) if ay < 44 else C("green", 2)
            else:
                c = C("cream", 6) if ay < 44 else C("cream", 4)
            cv.p(ax, ay, c)
    # Scalloped valance fringe at y=46 + shadow on wall at y=47
    for ax in range(3, 76):
        stripe = ((ax - 3) // 4) % 2
        if ax % 2 == 0:
            cv.p(ax, 46, C("green", 1) if stripe == 0 else C("cream", 3))
        cv.p(ax, 47, C("wood", 1))

    # --- WARM BRICK & WOOD PAVILION WALLS (y=48..78) ---
    # Upper warm cedar wood framing (y=48..64) + lower warm red-brick dado (y=65..78)
    cv.rect(4, 48, 74, 64, C("cedar", 4))
    fill_brick_wall(cv, 4, 65, 74, 78, seed=91)
    cv.hline(4, 74, 64, C("cream", 5))
    for px in (4, 31, 48, 74):
        cv.vline(px, 48, 78, C("wood", 1))
        if px < 74:
            cv.vline(px + 1, 48, 78, C("cedar", 5))

    # Left Bay (x=6..30): Open Snack Counter Window (매점 판매 창구) + Student Rest Bench
    cv.box(7, 49, 29, 62, C("wood", 1), C("cream", 5))
    cv.hline(8, 28, 50, C("yellow", 5))  # warm snack-bar lamp
    # Colorful snack bags & pastries on display shelf inside
    for sx, scol in ((9, C("red", 4)), (13, C("yellow", 4)), (17, C("green", 4)), (21, C("orange", 4)), (25, C("blue", 4))):
        cv.rect(sx, 54, sx + 2, 58, scol)
        cv.hline(sx, sx + 2, 53, C("white", 6))
    # Protruding wooden service counter ledge (y=62..64)
    cv.rect(6, 62, 30, 64, C("cedar", 6))
    cv.hline(6, 30, 64, C("wood", 2))
    # Cozy wooden student rest bench in front of left brick wall (x=7..29, y=70..78)
    cv.rect(7, 71, 29, 73, C("cedar", 5))
    cv.hline(7, 29, 71, C("cedar", 6))
    cv.hline(7, 29, 74, C("wood", 1))
    for lx in (9, 18, 27):
        cv.vline(lx, 74, 78, C("steel", 1))

    # Center Bay at dx=2 (x=32..47): Central Glass Door (x=33..46, y=48..76)
    cv.box(33, 48, 46, 76, C("steel", 2), C("glass", 3))
    cv.box(34, 49, 45, 75, C("cream", 6), C("glass", 3))
    for gy in range(50, 75):
        for gx in range(35, 45):
            if (gx + gy) % 6 == 0:
                cv.p(gx, gy, C("glass", 6))
            elif gy >= 67:
                cv.p(gx, gy, C("cedar", 4))
    cv.hline(35, 44, 62, C("yellow", 4))
    cv.p(43, 61, C("steel", 6))
    # Stone entrance step across dx=2 (x=31..48, y=77..79)
    cv.hline(31, 48, 77, C("stone", 6))
    cv.hline(31, 48, 78, C("stone", 4))
    cv.hline(32, 47, 79, C("stone", 2))

    # Right Bay (x=50..73): Drink Window + Iconic Ice-Cream Chest Freezer (아이스크림 냉동고)
    cv.box(51, 49, 72, 60, C("wood", 1), C("glass", 3))
    for bx, bcol in ((53, C("teal", 4)), (57, C("orange", 4)), (61, C("pink", 4)), (65, C("green", 4)), (69, C("yellow", 5))):
        cv.rect(bx, 54, bx + 1, 58, bcol)

    # 3/4 Blue-and-White Sliding-Glass Ice-Cream Chest Freezer (x=50..73, y=62..78)
    cv.box(50, 62, 73, 78, C("blue", 2), C("white", 6))
    # Angled 3/4 top sliding glass lids (y=63..69) showing colorful ice-cream bars inside!
    cv.box(51, 63, 72, 69, C("steel", 4), C("glass", 5))
    cv.vline(61, 63, 69, C("steel", 5))
    for ix, icol in ((53, C("pink", 4)), (56, C("yellow", 5)), (59, C("green", 4)), (63, C("orange", 4)), (66, C("red", 4)), (69, C("teal", 4))):
        cv.rect(ix, 65, ix + 1, 67, icol)
    # Blue brand stripe & cute popsicle icon on front panel (y=70..77)
    cv.hline(51, 72, 70, C("blue", 4))
    cv.hline(51, 72, 71, C("blue", 3))
    cv.rect(60, 72, 63, 75, C("pink", 4))
    cv.hline(61, 62, 76, C("cedar", 5))

    return cv


# ==============================================================================
# 5. mc-ogv2-bld-kr-amphitheater-stage.png (128x80, 8x5 tiles) — 한국 대학 노천극장 무대
# ==============================================================================
def build_amphitheater_stage() -> Canvas:
    cv = Canvas(128, 80)

    # Ground contact shadow & right-side structural shadow
    cv.rect(118, 22, 122, 77, C("pavement", 0))
    cv.hline(6, 122, 78, C("pavement", 0))

    # --- SWEEPING 3/4 WHITE TENSIONED MEMBRANE SHELL CANOPY (막구조 쉘 캐노피, y=3..31) ---
    for ry in range(4, 31):
        # Parabolic arch silhouette wider toward the front
        t = (ry - 4) / 26.0
        half_w = int(round(42 + 15 * math.sin(t * math.pi * 0.72)))
        lx = 63 - half_w
        rx = 64 + half_w
        for x in range(lx, rx + 1):
            nx = (x - 63.5) / max(1, half_w)
            # Catenary scalloped front edge dip & twin peak cones
            front_arch = 27 + int(round(3.0 * math.cos(nx * math.pi * 1.5)))
            if ry > front_arch:
                continue
            if ry == 4 or x in (lx, rx):
                c = C("coolwhite", 1)
            elif ry == front_arch:
                c = C("steel", 3)
            elif ry == front_arch - 1:
                c = C("white", 6)
            else:
                # Curved membrane seam ribs radiating across the shell
                seam = abs((x - 64) - int((ry - 14) * (nx * 0.9)))
                if seam in (0, 18, 36):
                    c = C("coolwhite", 3)
                elif nx < -0.25 and ry < 19:
                    c = C("white", 6)
                elif nx < 0.25 and ry < 22:
                    c = C("white", 5)
                elif nx < 0.60:
                    c = C("coolwhite", 5)
                else:
                    c = C("coolwhite", 4)
            cv.p(x, ry, c)

    # Angled Structural Steel Masts & Tensioned Guy Cables (left x=5..16, right x=111..122, rear tips x=38, 89)
    for tip_x in (38, 89):
        cv.vline(tip_x, 1, 7, C("steel", 5))
        cv.p(tip_x, 1, C("red", 4))
        cv.line(tip_x, 2, tip_x - 10, 9, C("steel", 4))
        cv.line(tip_x, 2, tip_x + 10, 9, C("steel", 3))

    # Left & Right Angled Steel A-Frame Masts + Guy Cables
    cv.line(4, 68, 16, 10, C("steel", 2))
    cv.line(5, 68, 17, 10, C("steel", 6))
    cv.line(6, 68, 18, 10, C("steel", 4))
    cv.line(16, 10, 29, 18, C("steel", 5))
    cv.line(4, 68, 13, 28, C("steel", 3))

    cv.line(123, 68, 111, 10, C("steel", 1))
    cv.line(122, 68, 110, 10, C("steel", 5))
    cv.line(121, 68, 109, 10, C("steel", 3))
    cv.line(111, 10, 98, 18, C("steel", 4))
    cv.line(123, 68, 114, 28, C("steel", 2))

    # --- STAGE LIGHTING RIG TRUSS (x=20..107, y=28..33) ---
    cv.rect(20, 28, 107, 31, C("kuro", 1))
    cv.hline(20, 107, 28, C("steel", 5))
    cv.hline(20, 107, 31, C("steel", 3))
    for tx in range(22, 106, 4):
        cv.p(tx, 29, C("steel", 4))
        cv.p(tx + 2, 30, C("steel", 4))
    # Colorful concert spotlights hung along rig
    spot_cols = [C("yellow", 5), C("pink", 4), C("teal", 5), C("orange", 4), C("blue", 4), C("yellow", 5), C("pink", 4), C("teal", 5)]
    for idx, sx in enumerate(range(25, 104, 11)):
        cv.rect(sx, 31, sx + 2, 33, C("kuro", 1))
        cv.hline(sx, sx + 2, 33, spot_cols[idx % len(spot_cols)])

    # --- ACOUSTIC SHELL, LINE-ARRAY SPEAKERS & FESTIVE BANNER ("청춘대동제", y=34..56) ---
    cv.box(22, 34, 105, 56, C("wood", 1), C("cedar", 4))
    for wy in range(35, 56, 3):
        cv.hline(23, 104, wy, C("cedar", 3))

    # Left & Right Stacked Concert Line-Array Speaker Towers (x=17..25 and x=102..110, y=34..57)
    for spx in (17, 102):
        cv.box(spx, 34, spx + 8, 57, C("kuro", 0), C("kuro", 2))
        for sy in range(37, 56, 4):
            cv.hline(spx + 1, spx + 7, sy, C("kuro", 0))
            cv.rect(spx + 2, sy - 2, spx + 4, sy - 1, C("steel", 3))
            cv.p(spx + 6, sy - 2, C("teal", 4))

    # Festive Korean University Festival Banner ("청춘대동제", x=31..96, y=36..52)
    cv.box(31, 36, 96, 52, C("yellow", 4), C("blue", 3))
    cv.hline(32, 95, 37, C("blue", 4))
    cv.hline(32, 95, 51, C("navy", 1))
    # Colorful festival bunting triangles along top of banner
    bunting = [C("yellow", 5), C("pink", 4), C("teal", 5), C("orange", 4)]
    for bi, bx in enumerate(range(34, 94, 6)):
        bc = bunting[bi % 4]
        cv.hline(bx, bx + 2, 37, bc)
        cv.p(bx + 1, 38, bc)
    draw_text_9(cv, 43, 40, "청춘대동제", C("white", 6), shadow=C("navy", 0), gap=1)

    # --- RAISED TIMBER & GRANITE STAGE DECK (y=56..77) + CENTRAL STEPS AT dx=3..4 (x=48..79) ---
    # Broad 3/4 Timber Stage Performance Deck (x=10..117, y=56..66)
    for dy in range(56, 67):
        inset = (66 - dy) // 2
        x0 = 10 + inset
        x1 = 117 - inset
        for dx in range(x0, x1 + 1):
            if dx in (x0, x1):
                c = C("wood", 1)
            elif dy == 56:
                c = C("floorwood", 5)
            elif (dy - 56) % 3 == 0:
                c = C("floorwood", 3)
            else:
                c = C("floorwood", 5) if (dx + dy * 7) % 13 < 5 else C("floorwood", 4)
            cv.p(dx, dy, c)

    # Front stage wedge monitors & central mic stand on deck!
    cv.vline(64, 49, 61, C("steel", 5))
    cv.hline(63, 65, 61, C("kuro", 1))
    cv.p(64, 48, C("steel", 6))
    for mx in (34, 52, 73, 91):
        cv.box(mx, 62, mx + 5, 65, C("kuro", 0), C("kuro", 2))
        cv.hline(mx + 1, mx + 4, 63, C("steel", 4))

    # Raised Pale-Granite Stage Podium Wall (x=10..117, y=67..77)
    cv.box(10, 67, 117, 77, C("stone", 1), C("stone", 5))
    cv.hline(11, 116, 67, C("white", 6))
    cv.hline(11, 116, 68, C("stone", 6))
    for gy in (71, 74):
        cv.hline(11, 116, gy, C("stone", 3))
    for gx in range(18, 115, 10):
        cv.vline(gx, 69, 76, C("stone", 4))

    # Central Stone Steps at dx=3..4 (x=46..81, core x=48..79, y=67..79)
    for step_i, sy in enumerate(range(67, 80)):
        tread = step_i // 3
        c = C("white", 6) if step_i % 3 == 0 else (C("stone", 5) if step_i % 3 == 1 else C("stone", 3))
        if sy == 79:
            c = C("stone", 1)
        sx0 = 47 - min(2, tread)
        sx1 = 80 + min(2, tread)
        cv.hline(sx0, sx1, sy, c)
    # Side cheek blocks flanking the central stairs
    for cx0 in (44, 81):
        cv.box(cx0, 67, cx0 + 2, 78, C("stone", 2), C("stone", 6))

    # Festive Flower Planters flanking stage podium
    draw_planter(cv, 13, 41, 77, flowers=C("yellow", 5))
    draw_planter(cv, 86, 114, 77, flowers=C("pink", 4))

    return cv


# ==============================================================================
# 6. mc-ogv2-bld-kr-univ-gate.png (128x96, 8x6 tiles) — 한국 대학교 상징 정문
#    CRITICAL: dx=3..4 roadway/walkway (x=48..79, y=64..95) MUST BE TRANSPARENT!
# ==============================================================================
def build_univ_gate() -> Canvas:
    cv = Canvas(128, 96)

    # --- SCULPTURAL MODERNIST PALE-GRANITE PORTAL TOP BEAM (3/4 roof plane y=4..27) ---
    # Right-side shadow of top beam
    cv.rect(104, 12, 106, 48, C("stone", 1))

    # Broad 3/4 Top Granite Slab Plane (x=24..103, y=9..26, ~25% of sprite height)
    cv.box(24, 9, 103, 26, C("stone", 1), C("coolwhite", 5))
    cv.hline(25, 102, 10, C("white", 6))
    cv.hline(25, 102, 11, C("white", 5))
    for ry in range(12, 26):
        for rx in range(26, 102):
            if (rx - 26) % 12 == 0:
                cv.p(rx, ry, C("coolwhite", 3))
            elif ry == 18:
                cv.p(rx, ry, C("coolwhite", 4))
            else:
                cv.p(rx, ry, C("white", 5) if _hnoise(rx, ry, 97) > 130 else C("coolwhite", 5))

    # Stepped Sculptural Central Crown on 3/4 Top Beam (x=45..82, y=4..15)
    cv.box(48, 4, 79, 9, C("stone", 1), C("white", 6))
    cv.box(45, 7, 82, 15, C("stone", 2), C("white", 5))
    cv.hline(46, 81, 8, C("white", 6))
    cv.hline(46, 81, 14, C("coolwhite", 3))

    # --- PORTAL FRONT LINTEL FASCIA, UNIVERSITY CREST & NAMEPLATE (y=26..48) ---
    cv.box(24, 26, 103, 45, C("stone", 1), C("white", 5))
    cv.hline(25, 102, 27, C("white", 6))
    for gx in (35, 92):
        cv.vline(gx, 27, 44, C("coolwhite", 3))
    # Deep 3/4 soffit underside shadow beneath portal beam (y=46..48, stops cleanly at y=48!)
    cv.hline(26, 101, 46, C("stone", 3))
    cv.hline(26, 101, 47, C("stone", 2))
    cv.hline(46, 81, 48, C("stone", 1))

    # Carved University Shield Crest Medallion (대학 문장, x=57..70, y=17..30)
    cv.box(57, 17, 70, 29, C("yellow", 4), C("navy", 1))
    cv.hline(59, 68, 30, C("yellow", 4))
    cv.hline(61, 66, 31, C("yellow", 3))
    # Open book + golden torch/star inside university crest (zero English!)
    cv.rect(60, 23, 63, 26, C("white", 6))
    cv.rect(64, 23, 67, 26, C("coolwhite", 5))
    cv.vline(63, 23, 26, C("navy", 2))
    cv.rect(63, 19, 64, 21, C("yellow", 5))
    cv.p(61, 20, C("teal", 4))
    cv.p(66, 20, C("teal", 4))

    # Carved Granite Nameplate ("버들대학교", x=39..88, y=32..44)
    cv.box(39, 32, 88, 44, C("stone", 3), C("white", 6))
    cv.hline(40, 87, 43, C("coolwhite", 4))
    draw_text_9(cv, 43, 34, "버들대학교", C("navy", 1), shadow=C("coolwhite", 3), gap=1)

    # --- TWIN MONUMENTAL GRANITE PYLONS (Left: x=27..47 | Right: x=80..100, y=46..95) ---
    # Strictly outside x=48..79 so the 2-tile central roadway stays 100% clear!
    for px0, px1, is_left in ((27, 47, True), (80, 100, False)):
        for py in range(46, 95):
            for px in range(px0, px1 + 1):
                if px == px0:
                    c = C("stone", 1)
                elif px == px1:
                    c = C("stone", 1)
                elif py % 7 == 0:
                    c = C("coolwhite", 3)
                elif px <= px0 + 3:
                    c = C("white", 6)
                elif px >= px1 - 3:
                    c = C("stone", 4) if is_left else C("stone", 3)
                else:
                    c = C("white", 5) if _hnoise(px, py, 107) > 120 else C("coolwhite", 5)
                cv.p(px, py, c)

        # Sculptural vertical recessed flutes & bronze campus emblem plaque on each pylon
        mid_x = (px0 + px1) // 2
        cv.vline(mid_x - 3, 50, 64, C("coolwhite", 3))
        cv.vline(mid_x + 3, 50, 64, C("coolwhite", 3))
        cv.box(mid_x - 4, 67, mid_x + 4, 77, C("wood", 1), C("cedar", 4))
        cv.rect(mid_x - 2, 69, mid_x + 2, 71, C("yellow", 5))
        cv.hline(mid_x - 2, mid_x + 2, 74, C("cream", 5))

        # Heavy dark-granite plinth base (y=88..95)
        cv.box(px0, 88, px1, 95, C("stone", 1), C("stone", 3))
        cv.hline(px0 + 1, px1 - 1, 89, C("stone", 5))

    # Yellow/dark safety curb bollards hugging inner pylon edges (x=45..47 and x=80..82 — outside x=48..79!)
    for bx in (45, 80):
        cv.rect(bx, 85, bx + 1, 94, C("yellow", 4))
        cv.hline(bx, bx + 1, 88, C("kuro", 1))
        cv.hline(bx, bx + 1, 91, C("kuro", 1))

    # --- LEFT FLANKING LOW BRICK/GRANITE CAMPUS WALL & WROUGHT-IRON FENCE (x=2..26, y=54..95) ---
    # Granite post on outer left (x=2..7, y=52..95)
    cv.box(2, 52, 7, 95, C("stone", 1), C("stone", 5))
    cv.rect(2, 52, 7, 55, C("white", 6))
    cv.p(4, 50, C("yellow", 5))  # campus gate lantern globe
    cv.rect(3, 51, 6, 52, C("steel", 2))

    # Wrought-iron ornamental railings above low wall (x=8..26, y=56..71)
    cv.hline(8, 26, 57, C("kuro", 1))
    cv.hline(8, 26, 70, C("kuro", 1))
    for rx in range(9, 26, 3):
        cv.vline(rx, 56, 71, C("kuro", 1))
        cv.p(rx, 55, C("yellow", 4))

    # Granite coping & warm red-brick dado wall (x=8..26, y=71..94) + manicured hedge
    cv.rect(8, 71, 26, 73, C("stone", 6))
    fill_brick_wall(cv, 8, 74, 26, 93, seed=113)
    cv.hline(2, 26, 95, C("pavement", 0))
    draw_planter(cv, 8, 25, 94, flowers=C("yellow", 5))

    # --- RIGHT FLANKING GUARD KIOSK (경비실) & LOW CAMPUS WALL (x=101..126, y=44..95) ---
    cv.rect(123, 50, 126, 94, C("pavement", 0))
    cv.hline(101, 126, 95, C("pavement", 0))

    # 3/4 Sloped Slate-Blue Guardhouse Roof (x=100..124, y=44..55)
    cv.box(100, 44, 124, 54, C("tile", 1), C("tile", 4))
    cv.hline(101, 123, 45, C("tile", 6))
    for ry in range(46, 54):
        for rx in range(101, 123):
            if (rx - 101) % 4 == 0:
                cv.p(rx, ry, C("tile", 3))
            else:
                cv.p(rx, ry, C("blue", 3) if ry < 50 else C("tile", 4))
    cv.hline(100, 124, 54, C("white", 6))
    cv.hline(101, 123, 55, C("stone", 2))

    # Guard Kiosk Pale-Granite & Brick Cabin + Sliding Security Window (x=101..122, y=56..94)
    cv.box(101, 56, 122, 94, C("stone", 1), C("coolwhite", 5))
    cv.vline(102, 57, 93, C("white", 6))
    # Wide Guard Kiosk Sliding Window (x=103..120, y=59..73)
    cv.box(103, 59, 120, 73, C("steel", 1), C("glass", 3))
    for gy in range(60, 73):
        for gx in range(104, 120):
            if (gx + gy) % 6 == 0:
                cv.p(gx, gy, C("glass", 6))
    # Guard desk lamp & security monitor inside booth
    cv.rect(106, 67, 109, 71, C("teal", 4))
    cv.rect(114, 66, 116, 68, C("yellow", 5))
    cv.vline(115, 69, 71, C("steel", 4))
    cv.vline(111, 60, 72, C("steel", 5))
    cv.hline(102, 121, 74, C("stone", 6))

    # Brick wainscot on lower guardhouse & red/white gate-control box
    fill_brick_wall(cv, 102, 75, 121, 93, seed=127)
    cv.box(103, 78, 107, 89, C("steel", 1), C("orange", 4))
    cv.hline(104, 106, 80, C("white", 6))
    cv.p(105, 83, C("green", 4))
    draw_planter(cv, 109, 121, 94, flowers=C("red", 4))

    # Explicit guarantee: central 2-tile roadway/walkway dx=3..4 (x=48..79, y=64..95) is 100% transparent!
    for y in range(49, 96):
        for x in range(48, 80):
            cv.p(x, y, TRANSPARENT)

    return cv


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("mc-ogv2-bld-kr-highschool.png", build_highschool),
        ("mc-ogv2-bld-kr-science-wing.png", build_science_wing),
        ("mc-ogv2-bld-kr-art-music-hall.png", build_art_music_hall),
        ("mc-ogv2-bld-kr-maejeom-pavilion.png", build_maejeom_pavilion),
        ("mc-ogv2-bld-kr-amphitheater-stage.png", build_amphitheater_stage),
        ("mc-ogv2-bld-kr-univ-gate.png", build_univ_gate),
    ]

    passed = 0
    failed = False
    print(
        f"{'Sprite':<38} {'Dim':<9} {'Opaque':>7} {'Colors':>6} "
        f"{'PV':>4} {'AV':>4} {'Black':>5} {'Status'}"
    )
    print("-" * 90)
    for filename, builder in targets:
        out_path = OUT_DIR / filename
        cv = builder()

        # Extra strict gate-walkway check for univ-gate before saving
        if filename == "mc-ogv2-bld-kr-univ-gate.png":
            non_transparent = sum(
                1
                for y in range(64, 96)
                for x in range(48, 80)
                if cv.get(x, y)[3] != 0
            )
            if non_transparent != 0:
                raise AssertionError(
                    f"univ-gate roadway x=48..79, y=64..95 has {non_transparent} opaque pixels!"
                )

        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        if rep.ok:
            passed += 1
            status = "PASS"
        else:
            failed = True
            status = f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<38} {f'{rep.width}x{rep.height}':<9} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>5} {status}"
        )
        print(f"  sha256: {rep.pixel_sha256}")

    print("-" * 90)
    print(f"Summary: {passed}/{len(targets)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
