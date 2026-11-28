#!/usr/bin/env python3
"""Worker P1-08: Korean Landmarks & Anchor Buildings (Carbon Medium 1-pass).

Generates 6 authentic 3/4 top-down Korean anchor buildings into:
  tiledata/modern-city/ogv2-phase1-kr-blds/pieces/
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-phase1-kr-blds/pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


RAMPS = load_ramps(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[y][x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def brick_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str = "brick",
        base: int = 3,
    ) -> None:
        for y in range(y0, y1 + 1):
            row_in_course = (y - y0) % 3
            course = (y - y0) // 3
            offset = 2 if (course % 2 == 1) else 0
            for x in range(x0, x1 + 1):
                if row_in_course == 2:
                    # Horizontal mortar line with subtle stone/brick warmth
                    c = C(ramp, max(1, base - 1)) if (x + y) % 5 != 0 else C("stone", 3)
                else:
                    joint = ((x - x0 + offset) % 5 == 0)
                    if joint:
                        c = C(ramp, max(1, base - 1))
                    else:
                        v = ((x * 7 + course * 13) % 7)
                        if v == 0:
                            c = C(ramp, min(6, base + 2))
                        elif v in (1, 2):
                            c = C(ramp, min(6, base + 1))
                        elif v == 6:
                            c = C(ramp, max(1, base - 1))
                        else:
                            c = C(ramp, base)
                # Subtle left-top illumination gradient
                if x <= x0 + 1 and row_in_course != 2:
                    c = C(ramp, min(6, base + 1))
                elif x >= x1 - 1 and row_in_course != 2:
                    c = C(ramp, max(1, base - 1))
                self.set(x, y, c)

    def tile_wall_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str = "kinari",
        base: int = 4,
        grid_w: int = 4,
        grid_h: int = 3,
    ) -> None:
        for y in range(y0, y1 + 1):
            gy = (y - y0) % grid_h
            for x in range(x0, x1 + 1):
                gx = (x - x0) % grid_w
                if gy == grid_h - 1 or gx == grid_w - 1:
                    c = C(ramp, max(1, base - 1))
                elif gx == 0 and gy == 0 and ((x // grid_w + y // grid_h) % 3 == 0):
                    c = C(ramp, min(len(RAMPS[ramp]) - 1, base + 1))
                else:
                    c = C(ramp, base)
                self.set(x, y, c)

    def glass_pane(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        warm_interior: bool = False,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                rel_y = (y - y0) / max(1, (y1 - y0))
                if warm_interior and rel_y > 0.55:
                    c = C("cream", 4) if (x + y) % 3 else C("yellow", 3)
                else:
                    idx = 2 if rel_y < 0.4 else (3 if rel_y < 0.75 else 1)
                    c = C("glass", idx)
                # Diagonal specular streaks
                d = (x - x0) + (y - y0)
                if d in (2, 3):
                    c = C("glass", 6)
                elif d in (6, 7):
                    c = C("glass", 5)
                self.set(x, y, c)

    def bush(self, cx: int, cy: int, rx: int, ry: int) -> None:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                dist = (dx * dx) / max(1, rx * rx) + (dy * dy) / max(1, ry * ry)
                if dist <= 1.05:
                    if dist > 0.82:
                        c = C("foliage", 1)
                    elif dx + dy < -rx // 2:
                        c = C("foliage", 5)
                    elif dx + dy < 1:
                        c = C("foliage", 4)
                    elif dx + dy < rx // 2 + 2:
                        c = C("foliage", 3)
                    else:
                        c = C("foliage", 2)
                    if (dx + dy * 2) % 5 == 0 and dx <= 0 and dy <= 0 and dist < 0.7:
                        c = C("foliage", 6)
                    self.set(cx + dx, cy + dy, c)

    def glyph(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> None:
        if shadow is not None:
            for ry, row in enumerate(rows):
                for rx, ch in enumerate(row):
                    if ch == "#":
                        self.set(x0 + rx + 1, y0 + ry + 1, shadow)
                        self.set(x0 + rx, y0 + ry + 1, shadow)
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    self.set(x0 + rx, y0 + ry, fg)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        im.save(path)


# ---------------------------------------------------------------------------
# Hand-crafted Hangul pixel glyphs (zero English characters)
# ---------------------------------------------------------------------------
GLYPHS_10: dict[str, list[str]] = {
    # 늘푸른교회
    "늘": [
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
    ],
    "푸": [
        ".######.",
        "..#..#..",
        "..#..#..",
        ".######.",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
        "........",
    ],
    "른": [
        ".######.",
        "......#.",
        ".######.",
        ".#......",
        ".######.",
        "........",
        "########",
        "........",
        ".#......",
        ".######.",
    ],
    "교": [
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
    ],
    "회": [
        "..#...#.",
        "#####.#.",
        "......#.",
        ".###..#.",
        "#...#.#.",
        ".###..#.",
        "......#.",
        "..#...#.",
        "#####.#.",
        "......#.",
    ],
    # 대중목욕탕
    "대": [
        ".....#.#",
        "####.#.#",
        "#....#.#",
        "#....#.#",
        "#....###",
        "#....#.#",
        "#....#.#",
        "####.#.#",
        ".....#.#",
        "........",
    ],
    "중": [
        ".######.",
        "..#..#..",
        ".#....#.",
        "........",
        "########",
        "...##...",
        "........",
        "..####..",
        ".#....#.",
        "..####..",
    ],
    "목": [
        ".######.",
        ".#....#.",
        ".######.",
        "........",
        "...##...",
        "########",
        "........",
        ".######.",
        "......#.",
        "......#.",
    ],
    "욕": [
        "..####..",
        ".#....#.",
        "..####..",
        "........",
        "..#..#..",
        "########",
        "........",
        ".######.",
        "......#.",
        "......#.",
    ],
    "탕": [
        "#####.#.",
        "#.....#.",
        "####..##",
        "#.....#.",
        "#####.#.",
        "........",
        "..####..",
        ".#....#.",
        ".#....#.",
        "..####..",
    ],
    # 구립도서관
    "구": [
        ".######.",
        "......#.",
        "......#.",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
        "........",
        "........",
    ],
    "립": [
        "#####.#.",
        "....#.#.",
        "#####.#.",
        "#.....#.",
        "#####.#.",
        "........",
        ".#....#.",
        ".######.",
        ".#....#.",
        ".######.",
    ],
    "도": [
        ".######.",
        ".#......",
        ".#......",
        ".######.",
        "........",
        "...##...",
        "...##...",
        "########",
        "........",
        "........",
    ],
    "서": [
        "..#....#",
        "..#....#",
        ".#.#...#",
        ".#.#.###",
        "#...#..#",
        "#...#..#",
        ".......#",
        ".......#",
        ".......#",
        "........",
    ],
    "관": [
        "#####.#.",
        "....#.#.",
        "....#.##",
        "..#...#.",
        "#####.#.",
        "......#.",
        "........",
        ".#......",
        ".#......",
        ".######.",
    ],
}

GLYPHS_11: dict[str, list[str]] = {
    # 알뜰주유소
    "알": [
        ".###..#.",
        "#...#.##",
        ".###..#.",
        "........",
        ".######.",
        "......#.",
        ".######.",
        ".#......",
        ".######.",
        "........",
        "........",
    ],
    "뜰": [
        "###.###.",
        "#...#...",
        "###.###.",
        "........",
        "########",
        "........",
        ".######.",
        "......#.",
        ".######.",
        ".#......",
        ".######.",
    ],
    "주": [
        ".######.",
        "...##...",
        "..#..#..",
        ".#....#.",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
        "........",
        "........",
    ],
    "유": [
        "..####..",
        ".#....#.",
        ".#....#.",
        "..####..",
        "........",
        "########",
        "..#..#..",
        "..#..#..",
        "..#..#..",
        "........",
        "........",
    ],
    "소": [
        "...##...",
        "..#..#..",
        ".#....#.",
        "#......#",
        "........",
        "...##...",
        "...##...",
        "########",
        "........",
        "........",
        "........",
    ],
    # 버들구청
    "버": [
        "#..#...#",
        "#..#...#",
        "####...#",
        "#..#.###",
        "#..#...#",
        "####...#",
        ".......#",
        ".......#",
        ".......#",
        "........",
        "........",
    ],
    "들": [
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
    ],
    "구": [
        ".######.",
        "......#.",
        "......#.",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
        "........",
        "........",
        "........",
    ],
    "청": [
        "..#....#",
        "#####..#",
        "..#..###",
        ".#.#...#",
        "#...#..#",
        "........",
        "..####..",
        ".#....#.",
        ".#....#.",
        "..####..",
        "........",
    ],
}

GLYPHS_9: dict[str, list[str]] = {
    # 매표소
    "매": [
        ".....#.#",
        "####.#.#",
        "#..#.#.#",
        "#..#.#.#",
        "#..#.###",
        "#..#.#.#",
        "#..#.#.#",
        "####.#.#",
        ".....#.#",
    ],
    "표": [
        ".######.",
        "..#..#..",
        "..#..#..",
        ".######.",
        "........",
        "..#..#..",
        "..#..#..",
        "########",
        "........",
    ],
    "소": [
        "...##...",
        "..#..#..",
        ".#....#.",
        "#......#",
        "........",
        "...##...",
        "...##...",
        "########",
        "........",
    ],
}


def draw_text(
    cv: Canvas,
    text: str,
    x0: int,
    y0: int,
    font: dict[str, list[str]],
    fg: tuple[int, int, int, int],
    shadow: tuple[int, int, int, int] | None = None,
    spacing: int = 2,
) -> None:
    x = x0
    for ch in text:
        rows = font[ch]
        cv.glyph(x, y0, rows, fg, shadow)
        x += len(rows[0]) + spacing


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-church.png (80x144, 5x9 tiles)
# Iconic Korean neighborhood red-brick Protestant church (늘푸른교회)
# ---------------------------------------------------------------------------
def build_church() -> Canvas:
    cv = Canvas(80, 144)

    # Ground contact shadow (bottom-right)
    cv.rect(6, 141, 78, 143, C("pavement", 0))
    cv.rect(75, 62, 77, 142, C("pavement", 0))

    # --- 3/4 Stepped/Pitched Dark Slate Roof (y=28..60) ---
    for y in range(28, 59):
        t = (y - 28) / 30.0
        inset = int((1.0 - t) * 7)
        lx = 3 + inset
        rx = 76 - inset
        # Outline rakes
        cv.set(lx, y, C("kawara", 0))
        cv.set(rx, y, C("kawara", 0))
        # Stone rake coping
        cv.set(lx + 1, y, C("stone", 5))
        cv.set(lx + 2, y, C("stone", 4))
        cv.set(rx - 1, y, C("stone", 3))
        cv.set(rx - 2, y, C("stone", 4))
        for x in range(lx + 3, rx - 2):
            # Shingle courses visible on 3/4 pitched roof plane
            shingle_row = (y - 28) % 4
            offset = 2 if ((y - 28) // 4) % 2 else 0
            # Left-lit roof slope vs right-shaded roof slope
            if x < 40:
                base = 4 if y < 42 else 3
            else:
                base = 3 if y < 38 else 2
            if shingle_row == 3:
                c = C("kawara", max(1, base - 1))
            elif (x + offset) % 5 == 0:
                c = C("kawara", max(1, base - 1))
            elif shingle_row == 0 and x < 52:
                c = C("kawara", min(6, base + 1))
            else:
                c = C("kawara", base)
            cv.set(x, y, c)

    # North ridge cap of 3/4 slate roof
    cv.hline(10, 69, 27, C("kawara", 0))
    cv.hline(10, 69, 28, C("kawara", 5))
    cv.hline(11, 68, 29, C("kawara", 3))

    # Roof skylight / dormer vents on side slopes
    for dx in (16, 57):
        cv.box(dx, 38, dx + 6, 44, C("kawara", 0), C("glass", 3))
        cv.hline(dx + 1, dx + 5, 39, C("stone", 5))
        cv.set(dx + 2, 41, C("glass", 5))

    # Central stepped belfry tower rising through the 3/4 roof (x=28..51, y=31..59)
    # Shadow cast by belfry onto right roof plane
    for sy in range(34, 57):
        cv.rect(52, sy, min(68, 52 + (sy - 32) // 2), sy, C("kawara", 1))

    # Belfry 3/4 flat roof cap (y=30..36)
    cv.box(28, 30, 51, 36, C("brick", 0), C("kawara", 3))
    cv.hline(29, 50, 31, C("stone", 5))
    # Belfry brick shaft (y=36..58)
    cv.brick_fill(29, 37, 50, 58, "brick", 3)
    cv.vline(28, 36, 58, C("brick", 0))
    cv.vline(51, 36, 58, C("brick", 0))
    # Belfry gothic louvered sound windows
    for bx in (32, 42):
        cv.box(bx, 40, bx + 5, 51, C("stone", 5), C("kuro", 1))
        for ly in range(42, 50, 2):
            cv.hline(bx + 1, bx + 4, ly, C("steel", 3))

    # --- Steel Lattice Spire (y=15..32) & Glowing Crimson Cross (y=1..15) ---
    for y in range(15, 32):
        half_w = 2 + (y - 15) * 6 // 17  # tapers from 2 to 8
        lx = 39 - half_w
        rx = 40 + half_w
        # Outer steel struts
        cv.set(lx, y, C("steel", 1))
        cv.set(lx + 1, y, C("steel", 5))
        cv.set(rx - 1, y, C("steel", 3))
        cv.set(rx, y, C("steel", 1))
        # Horizontal ring girders every 4px
        if (y - 15) % 4 == 0:
            cv.hline(lx + 1, rx - 1, y, C("steel", 5))
        else:
            # Diagonal X-lattice cross bracing
            span = max(1, rx - lx - 2)
            pos = (y - 15) % 4
            diag1 = lx + 1 + (pos * span) // 4
            diag2 = rx - 1 - (pos * span) // 4
            cv.set(diag1, y, C("steel", 4))
            cv.set(diag2, y, C("steel", 3))
            # Center spine conduit for neon cross power
            cv.set(39, y, C("steel", 2))
            cv.set(40, y, C("steel", 4))

    # Spire base collar
    cv.rect(31, 31, 48, 33, C("steel", 4))
    cv.hline(31, 48, 31, C("steel", 6))
    cv.hline(31, 48, 33, C("steel", 1))

    # Glowing crimson-red cross at top (y=1..15, centered x=39..40)
    # Dark crimson crisp outer contour (binary alpha 255, zero black)
    cv.rect(37, 1, 42, 15, C("red", 1))
    cv.rect(33, 5, 46, 9, C("red", 1))
    # Bright crimson body
    cv.rect(38, 2, 41, 14, C("red", 3))
    cv.rect(34, 6, 45, 8, C("red", 3))
    # Glowing core highlight
    cv.vline(39, 2, 13, C("red", 5))
    cv.vline(40, 2, 13, C("red", 4))
    cv.hline(35, 44, 7, C("red", 5))
    cv.set(39, 7, C("orange", 5))
    cv.set(40, 7, C("red", 5))

    # --- Stone Eaves Cornice separating 3/4 Roof from Brick Facade (y=58..61) ---
    cv.hline(3, 76, 58, C("stone", 6))
    cv.hline(3, 76, 59, C("stone", 4))
    cv.hline(4, 75, 60, C("stone", 2))
    cv.hline(5, 74, 61, C("brick", 1))

    # --- Red-Brick Main Facade (x=4..75, y=62..141) ---
    cv.brick_fill(5, 62, 74, 140, "brick", 3)
    cv.vline(4, 60, 141, C("brick", 0))
    cv.vline(75, 60, 141, C("brick", 0))

    # Brick stepped side buttresses (pilasters)
    for px0 in (5, 25, 51, 71):
        cv.brick_fill(px0, 62, px0 + 3, 138, "aka", 4)
        cv.vline(px0 + 3, 62, 138, C("brick", 1))
        # Stone buttress weatherings
        for wy in (78, 113):
            cv.hline(px0, px0 + 3, wy, C("stone", 5))
            cv.hline(px0, px0 + 3, wy + 1, C("stone", 3))

    # --- Signband Plaque: 늘푸른교회 (y=63..76, x=10..69) ---
    cv.box(10, 63, 69, 76, C("stone", 2), C("darkwood", 1))
    cv.hline(10, 69, 63, C("stone", 6))
    cv.hline(11, 68, 64, C("yellow", 3))
    cv.hline(11, 68, 75, C("yellow", 2))
    # Small green sprout/leaf church emblem on left (x=13..17, y=67..72)
    cv.set(15, 72, C("yellow", 4))
    cv.set(15, 71, C("foliage", 5))
    cv.rect(13, 69, 14, 70, C("foliage", 5))
    cv.rect(16, 68, 17, 69, C("foliage", 6))
    # Crisp Hangul: 늘푸른교회 (5 chars * 8 + 4*2 = 48px -> x=19..66)
    draw_text(cv, "늘푸른교회", 19, 65, GLYPHS_10, C("white", 6), C("ink", 0), spacing=2)

    # --- Tall Arched Stained-Glass Windows (y=80..112) ---
    def stained_arch_window(wx0: int, wy0: int, wx1: int, wy1: int, center_cross: bool) -> None:
        w = wx1 - wx0 + 1
        cx = (wx0 + wx1) / 2.0
        r = w / 2.0
        for y in range(wy0, wy1 + 1):
            for x in range(wx0, wx1 + 1):
                if y < wy0 + int(r):
                    dy = (wy0 + r) - y
                    dx = abs(x - cx)
                    dist = (dx * dx + dy * dy) ** 0.5
                    if dist > r + 0.4:
                        continue
                    if dist > r - 1.1:
                        cv.set(x, y, C("stone", 5) if x < cx else C("stone", 3))
                        continue
                elif x in (wx0, wx1):
                    cv.set(x, y, C("stone", 5) if x == wx0 else C("stone", 3))
                    continue

                # Lead caming grid + stained glass mosaic
                if (y - wy0) % 6 == 0 or x == int(cx):
                    cv.set(x, y, C("kuro", 1))
                else:
                    cell = ((x - wx0) // 3 + (y - wy0) // 6) % 5
                    palette_cells = [
                        C("blue", 4),
                        C("teal", 4),
                        C("pink", 4),
                        C("yellow", 4),
                        C("blue", 5),
                    ]
                    cv.set(x, y, palette_cells[cell])
        # Radiant golden cross inside central stained glass
        if center_cross:
            icx = (wx0 + wx1) // 2
            cv.vline(icx, wy0 + 4, wy0 + 18, C("yellow", 5))
            cv.vline(icx + 1, wy0 + 4, wy0 + 18, C("yellow", 4))
            cv.hline(icx - 3, icx + 4, wy0 + 9, C("yellow", 5))
        # Stone window sill
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("stone", 6))
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 2, C("stone", 2))

    stained_arch_window(11, 82, 22, 110, False)
    stained_arch_window(31, 80, 48, 108, True)
    stained_arch_window(57, 82, 68, 110, False)

    # --- Ground Floor Fellowship Windows & Stone Plinth ---
    cv.rect(5, 134, 74, 141, C("stone", 3))
    cv.hline(5, 74, 134, C("stone", 5))
    cv.hline(5, 74, 141, C("stone", 1))

    for fwx in (11, 57):
        cv.box(fwx, 118, fwx + 11, 130, C("stone", 5), C("glass", 2))
        cv.glass_pane(fwx + 1, 119, fwx + 10, 129, warm_interior=True)
        cv.vline(fwx + 5, 119, 129, C("stone", 4))
        cv.hline(fwx + 1, fwx + 10, 124, C("stone", 4))
        # Brick planter & green shrubs under side windows
        cv.box(fwx - 1, 131, fwx + 12, 136, C("brick", 1), C("brick", 3))
        cv.bush(fwx + 3, 130, 3, 2)
        cv.bush(fwx + 8, 130, 3, 2)

    # --- Central Stone Arch Portal & Double Wooden Doors (dx=2 -> x=32..47) ---
    # Stepped stone gothic/arched surround (x=28..51, y=111..138)
    for y in range(111, 139):
        for x in range(28, 52):
            if y < 119:
                dy = 119 - y
                dx = abs(x - 39.5)
                dist = (dx * dx + dy * dy) ** 0.5
                if dist > 11.8:
                    continue
                if dist > 8.2:
                    cv.set(x, y, C("stone", 5) if x < 40 else C("stone", 3))
                else:
                    # Stained-glass fanlight transom above wooden doors
                    cv.set(x, y, C("yellow", 4) if (x + y) % 2 == 0 else C("blue", 4))
            else:
                if x < 32 or x > 47:
                    cv.set(x, y, C("stone", 5) if x < 32 else C("stone", 3))

    # Double carved oak doors (x=32..47, y=119..138)
    cv.box(32, 119, 47, 138, C("wood", 1), C("wood", 4))
    cv.vline(39, 119, 138, C("wood", 1))
    cv.vline(40, 119, 138, C("wood", 2))
    # Recessed door panels
    for dx0 in (34, 42):
        cv.box(dx0, 121, dx0 + 3, 127, C("wood", 2), C("cedar", 4))
        cv.box(dx0, 129, dx0 + 3, 136, C("wood", 2), C("cedar", 3))
    # Brass door handles
    cv.vline(38, 128, 131, C("yellow", 5))
    cv.vline(41, 128, 131, C("yellow", 5))

    # Warm brass wall lanterns flanking portal
    for lx in (26, 53):
        cv.rect(lx, 119, lx + 1, 123, C("yellow", 5))
        cv.hline(lx - 1, lx + 2, 118, C("steel", 1))
        cv.set(lx, 124, C("steel", 1))

    # Stone steps at base (x=26..53, y=138..143)
    for step, sy in enumerate((138, 140, 142)):
        sx0 = 28 - step
        sx1 = 51 + step
        cv.hline(sx0, sx1, sy, C("stone", 6))
        cv.hline(sx0, sx1, sy + 1, C("stone", 3))
        cv.set(sx0, sy, C("stone", 1))
        cv.set(sx1, sy, C("stone", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-bathhouse.png (80x128, 5x8 tiles)
# Classic Korean neighborhood bathhouse & sauna (대중목욕탕) with tall ♨ chimney
# ---------------------------------------------------------------------------
def build_bathhouse() -> Canvas:
    cv = Canvas(80, 128)

    # Ground contact shadow
    cv.rect(5, 125, 78, 127, C("pavement", 0))
    cv.rect(75, 46, 77, 126, C("pavement", 0))

    # --- 3/4 Waterproofed Rooftop Deck (x=3..75, y=20..46) ---
    cv.box(3, 20, 75, 45, C("concrete", 0), C("midori", 4))
    # Parapet walls (left, north, right, south coping)
    cv.rect(4, 21, 74, 23, C("concrete", 5))
    cv.hline(4, 74, 24, C("concrete", 2))
    cv.rect(4, 21, 6, 44, C("concrete", 4))
    cv.rect(72, 21, 74, 44, C("concrete", 3))
    # Green urethane rooftop grid & shading
    for y in range(25, 43):
        for x in range(7, 72):
            if (x - 7) % 12 == 0 or (y - 25) % 6 == 0:
                cv.set(x, y, C("midori", 3))
            else:
                cv.set(x, y, C("midori", 4 if y < 35 else 3))

    # Classic Korean rooftop blue cylindrical hot-water storage tank (x=10..24, y=13..34)
    cv.rect(12, 32, 26, 35, C("midori", 1))  # roof shadow
    for y in range(15, 33):
        for x in range(10, 25):
            rel = (x - 10) / 14.0
            idx = 5 if rel < 0.25 else (4 if rel < 0.6 else (3 if rel < 0.85 else 2))
            cv.set(x, y, C("blue", idx))
            if y in (20, 26):
                cv.set(x, y, C("blue", max(1, idx - 1)))
    cv.vline(10, 15, 32, C("navy", 0))
    cv.vline(24, 15, 32, C("navy", 0))
    # Tank 3/4 oval top cap
    cv.rect(11, 13, 23, 15, C("blue", 5))
    cv.hline(12, 22, 12, C("navy", 0))
    cv.rect(15, 11, 19, 12, C("steel", 5))
    # Boiler exhaust duct on mid-roof (x=28..45, y=27..36)
    cv.rect(30, 34, 47, 37, C("midori", 1))
    cv.box(28, 27, 45, 35, C("steel", 1), C("steel", 4))
    cv.hline(29, 44, 28, C("steel", 6))
    for vx in (31, 35, 39):
        cv.rect(vx, 30, vx + 2, 33, C("steel", 2))

    # --- Tall Round Red-Brick Bathhouse Chimney Stack (x=51..68, y=2..41) ---
    # Shadow cast by tall chimney across roof
    cv.rect(65, 25, 72, 42, C("midori", 1))
    # Gentle white steam puffs rising at very top (y=0..2)
    cv.rect(58, 0, 62, 1, C("white", 6))
    cv.rect(61, 1, 65, 2, C("white", 5))

    for y in range(4, 41):
        # Subtle taper: 14px wide at top (x=53..66), 16px wide at base (x=52..67)
        taper = 0 if y > 22 else 1
        lx = 52 + taper
        rx = 67 - taper
        w = rx - lx + 1
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.set(x, y, C("brick", 0))
                continue
            rel = (x - lx) / float(w - 1)
            # Cylindrical brick lighting + staggered brick courses
            if rel < 0.25:
                b = 5
            elif rel < 0.55:
                b = 4
            elif rel < 0.8:
                b = 3
            else:
                b = 2
            if y % 3 == 0:
                b = max(1, b - 1)
            elif ((x + (y // 3) * 2) % 4 == 0) and b > 2:
                b = b - 1
            cv.set(x, y, C("brick", b))
        # Steel reinforcement bands around chimney
        if y in (9, 27, 36):
            cv.hline(lx + 1, rx - 1, y, C("steel", 4))
            cv.set(lx + 2, y, C("steel", 6))

    # Chimney concrete crown & 3/4 dark flue opening (y=2..5)
    cv.box(52, 3, 67, 6, C("concrete", 0), C("concrete", 5))
    cv.hline(54, 65, 4, C("kuro", 0))
    cv.hline(53, 66, 3, C("concrete", 6))

    # Hot-spring steam symbol (♨) medallion on chimney (x=54..65, y=12..25)
    cv.box(54, 12, 65, 25, C("brick", 1), C("cream", 6))
    cv.hline(55, 64, 13, C("white", 6))
    # Three wavy vertical steam lines (y=14..19)
    for sx in (56, 59, 62):
        cv.set(sx + 1, 14, C("red", 3))
        cv.set(sx, 15, C("red", 3))
        cv.set(sx, 16, C("red", 3))
        cv.set(sx + 1, 17, C("red", 3))
        cv.set(sx + 1, 18, C("red", 3))
    # Hot-spring tub curve (y=20..23)
    cv.hline(56, 63, 20, C("red", 3))
    cv.set(55, 20, C("red", 3))
    cv.set(64, 20, C("red", 3))
    cv.set(55, 21, C("red", 3))
    cv.set(64, 21, C("red", 3))
    cv.hline(56, 63, 22, C("red", 3))
    cv.hline(57, 62, 23, C("red", 2))

    # South parapet cornice (y=44..47)
    cv.hline(2, 76, 44, C("concrete", 6))
    cv.hline(2, 76, 45, C("concrete", 4))
    cv.hline(3, 75, 46, C("tile", 3))
    cv.hline(4, 74, 47, C("concrete", 1))

    # --- Ceramic Tile Facade (x=4..75, y=48..125) ---
    cv.tile_wall_fill(5, 48, 74, 124, "kinari", 4, grid_w=4, grid_h=3)
    cv.vline(4, 47, 125, C("concrete", 0))
    cv.vline(75, 47, 125, C("concrete", 0))
    # Classic retro aqua-blue ceramic accent bands
    cv.rect(5, 49, 74, 51, C("tile", 4))
    cv.hline(5, 74, 49, C("tile", 6))
    cv.rect(5, 74, 74, 76, C("tile", 4))

    # --- High Frosted Glass-Block Privacy Windows (y=54..70) ---
    for gbx0, gbx1 in ((8, 36), (43, 71)):
        cv.box(gbx0, 54, gbx1, 70, C("steel", 1), C("glass", 5))
        for gy in range(55, 70):
            for gx in range(gbx0 + 1, gbx1):
                if (gx - gbx0) % 4 == 0 or (gy - 54) % 4 == 0:
                    cv.set(gx, gy, C("steel", 4))
                else:
                    # Frosted checkerboard shimmer
                    if ((gx // 4) + (gy // 4) + gx + gy) % 3 == 0:
                        cv.set(gx, gy, C("white", 6))
                    elif (gx + gy) % 2 == 0:
                        cv.set(gx, gy, C("glass", 6))
                    else:
                        cv.set(gx, gy, C("glass", 4))
        cv.hline(gbx0, gbx1, 71, C("stone", 2))

    # --- Korean Signband: ♨ 대중목욕탕 (y=78..93, x=3..76) ---
    cv.box(3, 78, 76, 93, C("steel", 1), C("navy", 1))
    cv.hline(4, 75, 79, C("steel", 6))
    cv.hline(4, 75, 92, C("steel", 3))
    cv.vline(4, 79, 92, C("steel", 5))
    cv.vline(75, 79, 92, C("steel", 3))

    # Small glowing ♨ emblem on left of signband (x=7..16, y=81..90)
    cv.box(7, 81, 16, 90, C("red", 3), C("white", 6))
    for sx in (9, 11, 13):
        cv.vline(sx, 82, 85, C("red", 3))
    cv.hline(8, 15, 87, C("red", 3))
    cv.hline(9, 14, 88, C("red", 3))

    # Hangul: 대중목욕탕 (5 chars * 8 + 4*2 = 48px -> x=21..68)
    draw_text(cv, "대중목욕탕", 21, 81, GLYPHS_10, C("white", 6), C("navy", 0), spacing=2)
    # Shadow under signband
    cv.hline(5, 74, 94, C("stone", 1))

    # --- Ground Floor Ceramic Dado & Dual Entrance Doors (dx=2 -> x=32..47) ---
    cv.tile_wall_fill(5, 115, 74, 124, "tile", 3, grid_w=4, grid_h=3)
    cv.hline(5, 74, 115, C("tile", 5))

    # Dual entrance recessed tiled vestibule (x=21..58, y=96..124; dx=2 is x=32..47 right in center)
    cv.box(21, 96, 58, 124, C("tile", 1), C("pavement", 2))
    cv.rect(22, 97, 57, 99, C("yellow", 4))  # warm recessed ceiling soffit light
    # Central tiled divider pillar (x=39..40)
    cv.rect(39, 99, 40, 123, C("kinari", 5))
    cv.vline(38, 99, 123, C("stone", 2))

    # Left entrance door (men's bath / blue-tinted glass + curtain noren, x=24..37, y=100..123)
    cv.box(24, 100, 37, 123, C("steel", 4), C("glass", 3))
    cv.glass_pane(25, 106, 36, 122, warm_interior=False)
    # Blue bathhouse curtain header
    cv.rect(25, 101, 36, 106, C("blue", 4))
    cv.hline(25, 36, 101, C("blue", 5))
    for cx in (28, 32):
        cv.vline(cx, 104, 106, C("blue", 1))
    cv.vline(35, 112, 116, C("steel", 6))  # handle

    # Right entrance door (women's bath / warm coral-pink curtain + glass, x=42..55, y=100..123)
    cv.box(42, 100, 55, 123, C("steel", 4), C("glass", 3))
    cv.glass_pane(43, 106, 54, 122, warm_interior=True)
    # Coral-pink bathhouse curtain header
    cv.rect(43, 101, 54, 106, C("pink", 4))
    cv.hline(43, 54, 101, C("pink", 5))
    for cx in (46, 50):
        cv.vline(cx, 104, 106, C("pink", 1))
    cv.vline(44, 112, 116, C("steel", 6))  # handle

    # Entrance tiled steps (x=20..59, y=123..127)
    cv.hline(20, 59, 124, C("stone", 6))
    cv.hline(20, 59, 125, C("stone", 3))
    cv.hline(19, 60, 126, C("stone", 5))
    cv.hline(19, 60, 127, C("stone", 2))

    # Left wall: wooden bathhouse tariff/hours board (x=8..17, y=100..113)
    cv.box(8, 100, 17, 113, C("wood", 1), C("cream", 5))
    cv.hline(9, 16, 102, C("red", 3))
    for ry in (105, 107, 109, 111):
        cv.hline(10, 15, ry, C("ink", 1))

    # Right wall: classic spinning bathhouse/barber pole + potted shrub (x=62..72)
    cv.box(62, 99, 66, 114, C("steel", 1), C("white", 6))
    for py in range(101, 113):
        stripe = (py - 101) % 6
        if stripe in (0, 1):
            cv.hline(63, 65, py, C("red", 3))
        elif stripe in (3, 4):
            cv.hline(63, 65, py, C("blue", 4))
    cv.hline(62, 66, 99, C("steel", 5))
    cv.box(66, 118, 73, 124, C("brick", 1), C("brick", 4))
    cv.bush(69, 116, 3, 3)

    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-gas.png (96x96, 6x6 tiles)
# Korean urban self-service gas station (알뜰주유소)
# ---------------------------------------------------------------------------
def build_gas_station() -> Canvas:
    cv = Canvas(96, 96)

    # Forecourt tarmac ground pad (x=3..92, y=44..94) + ground contact shadow
    cv.rect(5, 93, 94, 95, C("asphalt", 0))
    cv.rect(92, 49, 94, 94, C("asphalt", 0))
    cv.box(3, 44, 92, 93, C("asphalt", 0), C("tarmac", 2))
    for y in range(45, 93):
        for x in range(4, 92):
            if (x * 5 + y * 3) % 11 == 0:
                cv.set(x, y, C("tarmac", 3))
            elif y > 86 and (x + y) % 7 == 0:
                cv.set(x, y, C("tarmac", 1))

    # Painted yellow forecourt lane lines & entry arrow into dx=2..3 (x=32..63)
    for y in range(72, 92, 4):
        cv.vline(37, y, y + 1, C("yellow", 4))
        cv.vline(58, y, y + 1, C("yellow", 4))
    # Entry directional chevron arrow at center lane (x=45..50, y=85..90)
    cv.hline(47, 48, 84, C("yellow", 4))
    cv.hline(46, 49, 85, C("yellow", 4))
    cv.hline(45, 50, 86, C("yellow", 4))
    cv.rect(47, 87, 48, 90, C("yellow", 4))

    # --- Rear Office & Car-Wash Building (x=6..89, y=2..46) ---
    # 3/4 Flat Roof of rear building (y=2..17)
    cv.box(6, 2, 89, 17, C("concrete", 0), C("concrete", 3))
    cv.rect(7, 3, 88, 4, C("concrete", 5))
    cv.hline(7, 88, 5, C("concrete", 2))
    cv.vline(7, 3, 16, C("concrete", 5))
    cv.vline(88, 3, 16, C("concrete", 4))
    # Rooftop HVAC unit & car-wash blower vent
    cv.rect(20, 11, 31, 14, C("concrete", 1))
    cv.box(18, 6, 29, 13, C("steel", 1), C("coolwhite", 4))
    cv.box(20, 8, 24, 11, C("steel", 1), C("kuro", 1))
    cv.box(64, 6, 75, 13, C("steel", 1), C("steel", 4))
    cv.hline(65, 74, 7, C("steel", 6))

    # Rear building cornice & trim band (y=17..21)
    cv.hline(6, 89, 17, C("concrete", 6))
    cv.rect(6, 18, 89, 20, C("navy", 2))
    cv.hline(6, 89, 21, C("yellow", 4))

    # Rear building facade (y=22..45)
    cv.tile_wall_fill(7, 22, 88, 45, "coolwhite", 4, grid_w=5, grid_h=4)
    cv.vline(6, 17, 45, C("concrete", 0))
    cv.vline(89, 17, 45, C("concrete", 0))

    # Left half: Automatic Car-Wash Bay (x=10..34, y=24..45)
    cv.box(10, 24, 34, 45, C("navy", 0), C("asphalt", 0))
    # Yellow/navy safety stripes on car-wash portal jambs
    for sy in range(25, 45):
        stripe_c = C("yellow", 4) if (sy // 2) % 2 == 0 else C("navy", 1)
        cv.set(11, sy, stripe_c)
        cv.set(33, sy, stripe_c)
    cv.rect(11, 25, 33, 27, C("blue", 3))
    # Rotary car-wash brushes visible inside bay
    for bx, col_r in ((14, "blue"), (29, "blue")):
        for by in range(28, 44):
            cv.hline(bx, bx + 2, by, C(col_r, 5 if by % 2 == 0 else 3))
    # Top dryer bar inside car-wash
    cv.rect(17, 29, 27, 31, C("yellow", 4))
    # Wet floor shine lines
    cv.hline(16, 28, 43, C("glass", 4))

    # Center/Right: Office & Customer Lounge with Glass Door at dx=2..3 (x=40..57, y=25..45)
    cv.box(40, 25, 57, 45, C("steel", 1), C("glass", 2))
    cv.glass_pane(41, 26, 48, 44, warm_interior=True)
    cv.glass_pane(49, 26, 56, 44, warm_interior=True)
    cv.vline(48, 26, 44, C("steel", 5))
    cv.vline(49, 26, 44, C("steel", 2))
    cv.vline(47, 34, 37, C("yellow", 4))
    cv.vline(50, 34, 37, C("yellow", 4))
    # Office Lounge Window (x=61..85, y=26..40)
    cv.box(61, 26, 85, 40, C("steel", 1), C("glass", 2))
    cv.glass_pane(62, 27, 84, 39, warm_interior=True)
    cv.vline(73, 27, 39, C("steel", 4))
    cv.rect(61, 41, 85, 45, C("navy", 2))

    # --- Bold Flat 3/4 Canopy Roof (x=3..92, y=46..68) ---
    # Canopy shadow cast onto forecourt tarmac below
    cv.rect(8, 70, 91, 74, C("tarmac", 0))

    # Canopy 3/4 Top Deck (y=46..55, 10px deep 3/4 roof surface!)
    cv.box(3, 46, 92, 55, C("navy", 0), C("coolwhite", 4))
    cv.hline(4, 91, 47, C("white", 6))
    cv.hline(4, 91, 54, C("coolwhite", 2))
    # Structural roof ribs & translucent skylight strips on canopy top
    for rx in range(12, 86, 12):
        cv.vline(rx, 48, 53, C("steel", 3))
        cv.vline(rx + 1, 48, 53, C("white", 5))
    cv.rect(26, 49, 42, 52, C("glass", 4))
    cv.rect(53, 49, 69, 52, C("glass", 4))

    # Canopy Front Fascia: Navy & Warm Yellow Trim (y=55..68)
    cv.box(3, 55, 92, 68, C("navy", 0), C("navy", 1))
    cv.hline(4, 91, 55, C("navy", 4))
    # Warm yellow signature trim band at bottom of canopy (y=66..68)
    cv.hline(4, 91, 66, C("yellow", 5))
    cv.hline(4, 91, 67, C("yellow", 4))
    cv.hline(4, 91, 68, C("orange", 2))

    # Fuel droplet + sun emblem on left of canopy fascia (x=9..18, y=57..64)
    cv.rect(12, 57, 15, 58, C("yellow", 5))
    cv.rect(11, 59, 16, 61, C("yellow", 4))
    cv.rect(10, 61, 17, 63, C("orange", 4))
    cv.rect(12, 64, 15, 64, C("orange", 3))
    cv.set(12, 60, C("white", 6))

    # Crisp Hangul: 알뜰주유소 (5 chars * 8 + 4*2 = 48px -> x=24..71, y=55..65)
    draw_text(cv, "알뜰주유소", 25, 55, GLYPHS_11, C("white", 6), C("navy", 0), spacing=2)

    # Self-service yellow accent badge on right of fascia (no letters, fuel nozzle icon x=78..87)
    cv.box(78, 57, 87, 64, C("yellow", 4), C("yellow", 5))
    cv.rect(80, 59, 83, 63, C("navy", 1))
    cv.set(81, 60, C("glass", 5))
    cv.vline(84, 59, 62, C("red", 3))

    # --- 2 Fuel Dispenser Islands & Canopy Support Pillars (y=69..90) ---
    def draw_fuel_island(ix0: int, ix1: int) -> None:
        # Raised concrete island pad
        cv.box(ix0, 82, ix1, 89, C("concrete", 0), C("concrete", 5))
        cv.hline(ix0 + 1, ix1 - 1, 83, C("concrete", 6))
        cv.hline(ix0 + 1, ix1 - 1, 88, C("concrete", 3))
        # Yellow safety bollard bumpers on island ends
        for bx in (ix0 + 1, ix1 - 2):
            cv.rect(bx, 79, bx + 1, 85, C("yellow", 4))
            cv.set(bx, 79, C("yellow", 5))

        # Canopy stout steel pillar rising behind/beside dispenser (y=69..85)
        px = ix0 + 4
        cv.rect(px, 69, px + 4, 85, C("steel", 4))
        cv.vline(px, 69, 85, C("steel", 1))
        cv.vline(px + 1, 69, 85, C("steel", 6))
        cv.vline(px + 4, 69, 85, C("steel", 2))
        cv.rect(px, 80, px + 4, 85, C("navy", 2))
        cv.hline(px, px + 4, 80, C("yellow", 4))

        # Self-service dual-nozzle fuel dispenser (y=72..85)
        dx = ix0 + 11
        cv.box(dx, 72, dx + 9, 85, C("navy", 0), C("coolwhite", 5))
        cv.rect(dx + 1, 73, dx + 8, 75, C("navy", 2))
        cv.hline(dx + 1, dx + 8, 75, C("yellow", 4))
        # Illuminated self-service touch screen
        cv.rect(dx + 2, 77, dx + 6, 80, C("glass", 5))
        cv.set(dx + 2, 77, C("white", 6))
        # Color-coded fuel nozzles & hanging black-free dark hoses (gasoline yellow, diesel green/blue)
        cv.vline(dx + 7, 77, 80, C("yellow", 4))
        cv.vline(dx + 8, 78, 83, C("asphalt", 1))
        cv.vline(dx + 1, 77, 80, C("green", 4))
        cv.vline(dx - 1, 78, 83, C("asphalt", 1))
        cv.rect(dx + 1, 82, dx + 8, 84, C("navy", 2))

    # Left Island (x=9..33) & Right Island (x=62..86), keeping dx=2..3 (x=34..61) clear!
    draw_fuel_island(9, 33)
    draw_fuel_island(62, 86)

    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-library.png (96x128, 6x8 tiles)
# Municipal Korean public library (구립도서관)
# ---------------------------------------------------------------------------
def build_library() -> Canvas:
    cv = Canvas(96, 128)

    # Ground contact shadow
    cv.rect(5, 125, 94, 127, C("pavement", 0))
    cv.rect(91, 41, 93, 126, C("pavement", 0))

    # --- 3/4 Civic Roof with Glass Atrium Skylight & Rooftop Greenery (y=3..40) ---
    cv.box(4, 3, 91, 39, C("stone", 0), C("pavement", 4))
    # Stone parapet walls
    cv.rect(5, 4, 90, 6, C("stone", 6))
    cv.hline(5, 90, 7, C("stone", 3))
    cv.rect(5, 4, 7, 38, C("stone", 5))
    cv.rect(88, 4, 90, 38, C("stone", 4))
    # Subtle paver grid on roof terrace
    for y in range(8, 38):
        for x in range(8, 88):
            if (x - 8) % 6 == 0 or (y - 8) % 5 == 0:
                cv.set(x, y, C("pavement", 3))

    # Central Arched Glass Skylight over reading atrium (x=30..65, y=9..31)
    cv.rect(33, 28, 68, 33, C("pavement", 1))  # skylight shadow
    cv.box(30, 9, 65, 30, C("steel", 1), C("glass", 3))
    for y in range(10, 30):
        for x in range(31, 65):
            # Vaulted skylight lighting across Y
            vy = (y - 10) / 19.0
            base_g = 5 if vy < 0.3 else (4 if vy < 0.65 else 2)
            c = C("glass", base_g)
            if (x - 30) % 7 == 0:
                c = C("steel", 5 if vy < 0.5 else 3)
            elif y == 19:
                c = C("steel", 4)
            elif (x + y) % 11 in (0, 1) and vy < 0.6:
                c = C("glass", 6)
            cv.set(x, y, c)
    cv.hline(31, 64, 10, C("white", 6))

    # Left & Right Rooftop Garden Planters + Wooden Benches
    for gx0, gx1 in ((10, 26), (69, 85)):
        cv.rect(gx0 + 2, 28, gx1 + 1, 34, C("pavement", 1))
        cv.box(gx0, 9, gx1, 25, C("wood", 1), C("cedar", 3))
        cv.rect(gx0 + 1, 10, gx1 - 1, 23, C("soil", 2))
        cv.bush(gx0 + 5, 15, 4, 4)
        cv.bush(gx0 + 11, 14, 4, 4)
        cv.bush(gx0 + 8, 19, 5, 3)
        # Small rooftop reading bench below planter
        cv.box(gx0 + 3, 29, gx1 - 3, 33, C("wood", 1), C("cedar", 5))
        cv.hline(gx0 + 4, gx1 - 4, 30, C("cedar", 6))

    # South Roof Stone Cornice (y=39..42)
    cv.hline(3, 92, 39, C("stone", 6))
    cv.hline(3, 92, 40, C("stone", 5))
    cv.hline(4, 91, 41, C("stone", 2))
    cv.hline(5, 90, 42, C("aka", 1))

    # --- Warm Terracotta Brick Facade (x=4..91, y=43..124) ---
    cv.brick_fill(5, 43, 90, 124, "aka", 4)
    cv.vline(4, 41, 124, C("aka", 0))
    cv.vline(91, 41, 124, C("aka", 0))

    # --- Tall Vertical Reading-Room Glass Windows (4 bays, y=46..81) ---
    bays = [(10, 24), (29, 45), (50, 66), (71, 85)]
    for wx0, wx1 in bays:
        # Stone header & sill
        cv.hline(wx0 - 1, wx1 + 1, 45, C("stone", 6))
        cv.hline(wx0 - 1, wx1 + 1, 82, C("stone", 6))
        cv.hline(wx0 - 1, wx1 + 1, 83, C("stone", 2))
        cv.box(wx0, 46, wx1, 81, C("steel", 1), C("glass", 2))
        # Upper reading room (3F, y=47..62) & lower reading room (2F, y=66..80)
        cv.glass_pane(wx0 + 1, 47, wx1 - 1, 62, warm_interior=True)
        cv.rect(wx0 + 1, 63, wx1 - 1, 65, C("steel", 2))  # floor spandrel
        cv.hline(wx0 + 1, wx1 - 1, 63, C("stone", 4))
        cv.glass_pane(wx0 + 1, 66, wx1 - 1, 80, warm_interior=True)

        # Bookshelf & warm study lamp hints inside glass
        for sy in (58, 60, 76, 78):
            for bx in range(wx0 + 2, wx1 - 1, 2):
                col = C("cedar", 4) if (bx + sy) % 4 else C("yellow", 4)
                cv.set(bx, sy, col)
        # Vertical slim bronze mullions
        mid = (wx0 + wx1) // 2
        cv.vline(mid, 47, 80, C("steel", 2))

    # --- Carved Stone Fascia with Hangul: 구립도서관 (y=85..99, x=4..91) ---
    cv.box(4, 85, 91, 99, C("stone", 1), C("stone", 5))
    cv.hline(5, 90, 86, C("stone", 6))
    cv.hline(5, 90, 98, C("stone", 3))
    # Dark slate nameplate inset (x=13..82, y=87..97)
    cv.box(13, 87, 82, 97, C("stone", 3), C("kuro", 1))
    # Open book pixel emblem (x=16..25, y=89..95)
    cv.rect(16, 90, 19, 94, C("cream", 6))
    cv.rect(21, 90, 24, 94, C("cream", 5))
    cv.vline(20, 90, 95, C("yellow", 4))
    cv.hline(16, 19, 95, C("teal", 4))
    cv.hline(21, 24, 95, C("teal", 4))

    # Hangul: 구립도서관 (5 chars * 8 + 4*2 = 48px -> x=29..76, y=87..96)
    draw_text(cv, "구립도서관", 29, 87, GLYPHS_10, C("cream", 6), C("kuro", 0), spacing=2)
    cv.hline(5, 90, 100, C("aka", 1))

    # --- Ground Floor: Stone Plinth, Book-Return Dropbox & Central Entrance (dx=2..3) ---
    cv.rect(5, 118, 90, 124, C("stone", 4))
    cv.hline(5, 90, 118, C("stone", 6))

    # Central Entrance Portico at dx=2..3 (x=32..63, y=101..127)
    cv.box(32, 101, 63, 124, C("stone", 1), C("stone", 5))
    cv.rect(33, 102, 35, 123, C("stone", 6))  # left stone pier
    cv.rect(60, 102, 62, 123, C("stone", 4))  # right stone pier
    # Wide automatic glass sliding double doors (x=36..59, y=103..123)
    cv.box(36, 103, 59, 123, C("steel", 2), C("glass", 2))
    cv.glass_pane(37, 104, 47, 122, warm_interior=True)
    cv.glass_pane(48, 104, 58, 122, warm_interior=True)
    cv.hline(37, 58, 107, C("steel", 5))  # transom bar
    cv.vline(47, 108, 122, C("steel", 5))
    cv.vline(48, 108, 122, C("steel", 2))
    # Steps at dx=2..3 (x=30..65, y=124..127)
    cv.hline(31, 64, 124, C("stone", 6))
    cv.hline(31, 64, 125, C("stone", 3))
    cv.hline(30, 65, 126, C("stone", 5))
    cv.hline(30, 65, 127, C("stone", 2))

    # Municipal Book-Return Dropbox (무인도서반납함) at x=19..29, y=107..124
    cv.box(19, 107, 29, 124, C("navy", 0), C("blue", 3))
    cv.hline(20, 28, 108, C("blue", 5))
    cv.rect(20, 109, 28, 111, C("steel", 5))
    cv.hline(21, 27, 110, C("kuro", 0))  # book drop slot
    # Tiny white book icon on dropbox front
    cv.rect(22, 114, 26, 118, C("white", 6))
    cv.vline(24, 114, 118, C("blue", 3))

    # Left civic notice board (x=7..16, y=104..116) + planter
    cv.box(7, 104, 16, 116, C("wood", 1), C("cream", 5))
    cv.rect(8, 106, 11, 110, C("teal", 4))
    cv.rect(12, 106, 15, 110, C("orange", 4))
    cv.hline(8, 15, 112, C("ink", 1))
    cv.hline(8, 14, 114, C("ink", 1))
    cv.bush(11, 121, 4, 3)

    # Right 1F children's reading room window (x=68..86, y=104..117) + shrub
    cv.box(68, 104, 86, 117, C("stone", 5), C("glass", 2))
    cv.glass_pane(69, 105, 85, 116, warm_interior=True)
    cv.vline(77, 105, 116, C("steel", 3))
    cv.box(68, 119, 87, 124, C("stone", 1), C("stone", 4))
    cv.bush(73, 118, 4, 2)
    cv.bush(82, 118, 4, 2)

    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-gucheong.png (112x144, 7x9 tiles)
# Korean District Office (버들구청): solar array, flagpoles, 5-story granite & blue-slate glass
# ---------------------------------------------------------------------------
def build_gucheong() -> Canvas:
    cv = Canvas(112, 144)

    # Ground contact shadow
    cv.rect(5, 141, 110, 143, C("pavement", 0))
    cv.rect(107, 45, 109, 142, C("pavement", 0))

    # --- 3/4 Flat Civic Roof (x=3..107, y=5..43) ---
    cv.box(3, 5, 107, 42, C("concrete", 0), C("concrete", 3))
    # Stepped pale granite roof parapet
    cv.rect(4, 6, 106, 8, C("coolwhite", 5))
    cv.hline(4, 106, 9, C("concrete", 2))
    cv.rect(4, 6, 6, 41, C("coolwhite", 4))
    cv.rect(104, 6, 106, 41, C("coolwhite", 3))

    # Concrete expansion joints on 3/4 roof deck
    for y in range(10, 41):
        for x in range(7, 104):
            if (x - 7) % 10 == 0 or (y - 10) % 7 == 0:
                cv.set(x, y, C("concrete", 2))

    # Rooftop Solar Array (2 long angled rows: x=10..64, y=11..20 & y=23..32)
    for sy0 in (11, 23):
        cv.rect(11, sy0 + 7, 66, sy0 + 10, C("concrete", 1))  # rack shadow
        for px0 in range(10, 62, 13):
            px1 = px0 + 11
            cv.box(px0, sy0, px1, sy0 + 8, C("coolwhite", 5), C("navy", 2))
            for py in range(sy0 + 1, sy0 + 8):
                for px in range(px0 + 1, px1):
                    if (px - px0) % 4 == 0 or py == sy0 + 4:
                        cv.set(px, py, C("blue", 5))
                    else:
                        cv.set(px, py, C("navy", 3 if py < sy0 + 4 else 1))
            cv.hline(px0 + 1, px1 - 1, sy0 + 1, C("blue", 4))

    # Right Rooftop Elevator Penthouse & HVAC Chillers (x=72..99, y=8..28)
    cv.rect(75, 24, 102, 30, C("concrete", 1))
    cv.box(72, 8, 92, 26, C("concrete", 1), C("coolwhite", 4))
    cv.rect(73, 9, 91, 13, C("coolwhite", 5))  # penthouse 3/4 roof
    cv.hline(73, 91, 14, C("concrete", 2))
    cv.box(79, 16, 84, 25, C("steel", 1), C("steel", 3))  # service door
    # Dual HVAC fan units
    for hx in (94, 94):
        for hy in (11, 20):
            cv.box(hx, hy, hx + 7, hy + 7, C("steel", 1), C("coolwhite", 5))
            cv.rect(hx + 2, hy + 2, hx + 5, hy + 5, C("kuro", 1))

    # Row of 3 Official Civic Flagpoles along front roof parapet (y=21..41)
    flags = [
        (36, "teal"),     # Municipal green/teal willow flag
        (55, "taegeuk"),  # National flag motif
        (74, "blue"),     # District civic flag
    ]
    for fx, kind in flags:
        # Pole base & silver mast
        cv.rect(fx - 1, 39, fx + 1, 41, C("stone", 5))
        cv.vline(fx, 21, 40, C("steel", 6))
        cv.vline(fx + 1, 22, 40, C("steel", 3))
        cv.set(fx, 20, C("yellow", 5))  # golden finial
        # Fluttering flag (x=fx+1..fx+10, y=22..28)
        for fy in range(22, 29):
            for dx in range(1, 10):
                wave = 1 if dx in (4, 5, 6) else 0
                wy = fy + wave
                if kind == "taegeuk":
                    c = C("white", 6)
                    if 3 <= dx <= 6 and 24 <= fy <= 25:
                        c = C("red", 3)
                    elif 3 <= dx <= 6 and 26 <= fy <= 27:
                        c = C("blue", 3)
                    elif dx in (2, 8) and fy in (23, 27):
                        c = C("kuro", 1)
                elif kind == "teal":
                    c = C("teal", 4 if dx < 6 else 3)
                    if 4 <= dx <= 6 and 24 <= fy <= 26:
                        c = C("white", 6)
                else:
                    c = C("blue", 4 if dx < 6 else 3)
                    if 4 <= dx <= 6 and 24 <= fy <= 26:
                        c = C("yellow", 4)
                cv.set(fx + dx, wy, c)

    # Grand Granite Crown Entablature (y=42..46)
    cv.hline(2, 108, 42, C("coolwhite", 5))
    cv.hline(2, 108, 43, C("stone", 6))
    cv.hline(3, 107, 44, C("concrete", 4))
    cv.hline(4, 106, 45, C("concrete", 1))

    # --- Pale Granite & Blue-Slate Reflective Glass 5-Story Facade (y=46..141) ---
    cv.rect(4, 46, 106, 140, C("coolwhite", 4))
    cv.vline(4, 45, 141, C("concrete", 0))
    cv.vline(106, 45, 141, C("concrete", 0))

    # Subtle cut-granite ashlar courses on piers & spandrels
    for y in range(46, 140):
        for x in range(5, 106):
            if (y - 46) % 4 == 0:
                cv.set(x, y, C("coolwhite", 3))
            elif ((x + (y // 4) * 4) % 9 == 0):
                cv.set(x, y, C("coolwhite", 3))
            elif (x + y) % 13 == 0:
                cv.set(x, y, C("coolwhite", 5))

    # 5 Window Columns: 2 left, wide center bay, 2 right
    win_cols = [(9, 23), (27, 41), (46, 64), (69, 83), (87, 101)]

    def slate_curtain_window(wx0: int, wy0: int, wx1: int, wy1: int) -> None:
        cv.box(wx0, wy0, wx1, wy1, C("tile", 0), C("tile", 2))
        for y in range(wy0 + 1, wy1):
            for x in range(wx0 + 1, wx1):
                rel = (y - wy0) / max(1, wy1 - wy0)
                c = C("tile", 3 if rel < 0.45 else 1)
                d = (x - wx0) + (y - wy0)
                if d in (3, 4):
                    c = C("glass", 6)
                elif d in (7, 8):
                    c = C("glass", 4)
                elif (x - wx0) % 5 == 0:
                    c = C("tile", 0)
                cv.set(x, y, c)
        cv.hline(wx0, wx1, wy1 + 1, C("coolwhite", 5))

    # Stories 5F (y=48..59), 4F (y=63..74), 3F (y=78..89)
    for fy0, fy1 in ((48, 59), (63, 74), (78, 89)):
        for wx0, wx1 in win_cols:
            slate_curtain_window(wx0, fy0, wx1, fy1)

    # --- Wide Civic Banner (시정 현수막) hung across spandrel below 3F (x=14..96, y=91..97) ---
    cv.box(14, 91, 96, 97, C("teal", 2), C("cream", 6))
    cv.rect(15, 92, 25, 96, C("teal", 4))
    # Willow/leaf icon on left of banner
    cv.rect(18, 93, 22, 95, C("foliage", 6))
    # Stylized pixel text bars on civic banner (zero English!)
    for bx in (29, 36, 43, 52, 59, 66, 75, 82):
        cv.hline(bx, bx + 4, 93, C("navy", 2))
        cv.hline(bx, bx + 3, 95, C("teal", 3))
    cv.rect(90, 92, 95, 96, C("yellow", 4))
    cv.hline(15, 96, 98, C("concrete", 2))  # banner drop shadow

    # Story 2F flanking windows (y=100..112)
    for wx0, wx1 in (win_cols[0], win_cols[1], win_cols[3], win_cols[4]):
        slate_curtain_window(wx0, 100, wx1, 112)

    # --- Ground Floor Granite Colonnade (1F, y=115..140) ---
    cv.hline(5, 105, 114, C("stone", 6))
    cv.hline(5, 105, 115, C("concrete", 2))
    # Recessed 1F civil-service windows behind colonnade pillars
    for wx0, wx1 in ((10, 22), (27, 34), (76, 83), (88, 100)):
        cv.box(wx0, 118, wx1, 135, C("tile", 1), C("glass", 2))
        cv.glass_pane(wx0 + 1, 119, wx1 - 1, 134, warm_interior=True)
    # Fluted granite colonnade piers along ground floor
    for px0 in (5, 23, 84, 101):
        cv.rect(px0, 115, px0 + 3, 139, C("coolwhite", 5))
        cv.vline(px0 + 1, 116, 138, C("coolwhite", 3))
        cv.vline(px0 + 3, 115, 139, C("concrete", 2))

    # --- Central Projecting Granite Portico & Entrance (dx=3 -> x=48..63) ---
    # Portico shadow on right facade
    cv.rect(76, 101, 78, 139, C("concrete", 2))
    # Portico upper entablature & signband: 버들구청 (x=34..76, y=99..115)
    cv.box(34, 99, 76, 115, C("concrete", 1), C("stone", 6))
    cv.hline(34, 76, 99, C("white", 6))
    cv.box(36, 101, 74, 113, C("concrete", 2), C("navy", 1))
    # Crisp Hangul: 버들구청 (4 chars * 8 + 3*2 = 38px -> wait 36..74 is 39px! Use spacing=1 -> 4*8+3 = 35px at x=38..72!)
    draw_text(cv, "버들구청", 38, 102, GLYPHS_11, C("white", 6), C("navy", 0), spacing=1)

    # Heavy granite portico columns flanking central entrance (x=35..40 & x=70..75, y=116..139)
    for cx0 in (35, 70):
        cv.box(cx0, 116, cx0 + 5, 139, C("concrete", 1), C("coolwhite", 5))
        cv.vline(cx0 + 1, 117, 138, C("white", 6))
        cv.vline(cx0 + 3, 117, 138, C("coolwhite", 3))
        cv.hline(cx0, cx0 + 5, 116, C("stone", 6))
        cv.hline(cx0, cx0 + 5, 138, C("stone", 5))

    # Central Portico Foyer & Civic Sliding/Revolving Glass Doors (dx=3 = x=48..63)
    cv.rect(41, 116, 69, 138, C("pavement", 1))
    cv.hline(41, 69, 117, C("yellow", 4))  # portico ceiling light strip
    cv.box(43, 119, 67, 138, C("steel", 4), C("glass", 2))
    cv.glass_pane(44, 120, 54, 137, warm_interior=True)
    cv.glass_pane(56, 120, 66, 137, warm_interior=True)
    cv.rect(54, 120, 56, 137, C("steel", 5))
    cv.hline(44, 66, 124, C("steel", 5))

    # Ceremonial Granite Steps (x=32..78, y=138..143)
    for step, sy in enumerate((138, 140, 142)):
        cv.hline(34 - step, 76 + step, sy, C("coolwhite", 5))
        cv.hline(34 - step, 76 + step, sy + 1, C("concrete", 3))

    # Manicured municipal hedges flanking colonnade base
    cv.box(8, 136, 32, 140, C("stone", 1), C("stone", 5))
    cv.bush(14, 135, 5, 2)
    cv.bush(25, 135, 5, 2)
    cv.box(79, 136, 102, 140, C("stone", 1), C("stone", 5))
    cv.bush(85, 135, 5, 2)
    cv.bush(96, 135, 5, 2)

    return cv


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-ticket.png (48x64, 3x4 tiles)
# Station plaza intercity ticket & tourist-info booth (매표소)
# ---------------------------------------------------------------------------
def build_ticket_booth() -> Canvas:
    cv = Canvas(48, 64)

    # Ground contact shadow
    cv.rect(5, 61, 45, 63, C("pavement", 0))
    cv.rect(43, 25, 45, 62, C("pavement", 0))

    # --- Curved Metallic 3/4 Barrel-Vault Canopy Roof (x=2..45, y=3..22) ---
    for y in range(3, 22):
        # Arched crown profile on north & south edges
        arch_inset = 0
        if y == 3:
            arch_inset = 5
        elif y == 4:
            arch_inset = 2
        elif y == 5:
            arch_inset = 1
        lx = 2 + arch_inset
        rx = 45 - arch_inset
        cv.set(lx, y, C("steel", 1))
        cv.set(rx, y, C("steel", 1))

        # Metallic barrel vault shading from bright upper-left highlight to lower-right sheen
        rel_y = (y - 3) / 18.0
        for x in range(lx + 1, rx):
            rel_x = (x - 2) / 43.0
            if 0.18 <= rel_y <= 0.36 and rel_x < 0.82:
                b = 6  # specular highlight band across curved metal roof
            elif rel_y < 0.55:
                b = 5 if rel_x < 0.7 else 4
            elif rel_y < 0.8:
                b = 4 if rel_x < 0.65 else 3
            else:
                b = 3 if rel_x < 0.5 else 2
            # Standing-seam ribs along curved canopy
            if (x - 4) % 7 == 0:
                b = max(2, b - 1)
            elif (x - 4) % 7 == 1 and b < 6:
                b = b + 1
            cv.set(x, y, C("steel", b))

    # Small rooftop transit antenna/AC pod on right-rear of canopy (x=30..38, y=5..10)
    cv.box(30, 5, 38, 10, C("steel", 1), C("coolwhite", 5))
    cv.hline(31, 37, 6, C("white", 6))
    cv.vline(34, 2, 5, C("steel", 4))

    # Curved front metallic fascia lip (y=20..22)
    cv.hline(2, 45, 20, C("navy", 2))
    cv.hline(2, 45, 21, C("steel", 5))
    cv.hline(3, 44, 22, C("ink", 0))

    # --- Warm Illuminated Hangul Header: 매표소 (x=4..43, y=23..34) ---
    cv.box(4, 23, 43, 34, C("wood", 1), C("orange", 2))
    # Glowing warm golden/amber backlit sign face
    cv.box(5, 24, 42, 33, C("yellow", 4), C("yellow", 5))
    cv.hline(6, 41, 25, C("cream", 6))
    # Crisp dark-ink Hangul on warm illuminated golden-cream lightbox: 매표소 (3*8 + 2*2 = 28px -> x=10..37)
    draw_text(cv, "매표소", 10, 24, GLYPHS_9, C("ink", 0), C("orange", 3), spacing=2)

    # --- Booth Body (x=5..42, y=35..61) ---
    cv.box(5, 35, 42, 60, C("steel", 1), C("coolwhite", 4))
    cv.vline(6, 35, 59, C("coolwhite", 5))
    cv.vline(41, 35, 59, C("coolwhite", 2))

    # Warm under-header downlight glow
    cv.hline(6, 41, 35, C("yellow", 4))

    # Glass Ticket Window (x=8..27, y=37..51)
    cv.box(8, 37, 27, 51, C("steel", 1), C("glass", 2))
    cv.glass_pane(9, 38, 26, 50, warm_interior=True)
    # Circular metal voice speaker grille in center of glass (x=16..19, y=42..45)
    cv.box(16, 42, 19, 45, C("steel", 2), C("steel", 5))
    cv.set(17, 43, C("steel", 6))
    # Semicircular ticket/cash pass-through opening at bottom of glass
    cv.rect(15, 48, 20, 50, C("kuro", 1))
    cv.hline(16, 19, 48, C("steel", 5))

    # Protruding warm wooden ticket counter shelf (x=7..28, y=51..53)
    cv.hline(7, 28, 51, C("cedar", 6))
    cv.hline(7, 28, 52, C("cedar", 4))
    cv.hline(8, 28, 53, C("steel", 2))

    # Intercity Bus/Train Timetable Board on right (x=30..40, y=37..52)
    cv.box(30, 37, 40, 52, C("navy", 0), C("white", 6))
    cv.rect(31, 38, 39, 40, C("navy", 2))
    cv.hline(32, 38, 39, C("yellow", 4))
    # Color-coded route schedule lines (zero English letters!)
    route_colors = [C("red", 3), C("blue", 4), C("green", 3), C("orange", 4)]
    for idx, ry in enumerate((42, 44, 46, 48)):
        cv.set(32, ry, route_colors[idx])
        cv.hline(34, 38, ry, C("steel", 2))
    cv.hline(32, 38, 50, C("navy", 2))

    # Lower navy/steel booth apron + tourist leaflet rack (y=54..60)
    cv.rect(6, 54, 41, 59, C("navy", 2))
    cv.hline(6, 41, 54, C("steel", 5))
    # Tourist map/pamphlet rack on lower-left (x=9..16, y=55..59)
    cv.box(9, 55, 16, 59, C("steel", 4), C("navy", 1))
    cv.rect(10, 56, 11, 58, C("pink", 4))
    cv.rect(12, 56, 13, 58, C("teal", 4))
    cv.rect(14, 56, 15, 58, C("yellow", 4))

    # Ground base plinth (x=4..43, y=60..61)
    cv.hline(4, 43, 60, C("stone", 5))
    cv.hline(4, 43, 61, C("stone", 2))

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    specs = [
        ("mc-bld-kr-church.png", (80, 144), build_church),
        ("mc-bld-kr-bathhouse.png", (80, 128), build_bathhouse),
        ("mc-bld-kr-gas.png", (96, 96), build_gas_station),
        ("mc-bld-kr-library.png", (96, 128), build_library),
        ("mc-bld-kr-gucheong.png", (112, 144), build_gucheong),
        ("mc-bld-kr-ticket.png", (48, 64), build_ticket_booth),
    ]

    passed = 0
    for filename, expected_size, builder in specs:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"[{status}] {filename} ({rep.width}x{rep.height}) "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )
        if rep.ok:
            passed += 1

    print(f"\nSummary: {passed}/{len(specs)} PASS")
    if passed != len(specs):
        sys.exit(1)


if __name__ == "__main__":
    main()
