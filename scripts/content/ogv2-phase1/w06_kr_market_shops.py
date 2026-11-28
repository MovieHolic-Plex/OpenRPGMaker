#!/usr/bin/env python3
"""Worker P1-06: Korean traditional market shops & street kiosks (pure 1-pass Carbon Medium).

Generates 6 authentic 16px-grid 3/4 top-down Korean market buildings into
`tiledata/modern-city/ogv2-phase1-kr-blds/pieces/` using locked palette `fable-city.json`.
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

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Strict wrapper around fable-city.json color ramps (zero off-palette or #000000 pixels)."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            ramp: list[RGBA] = []
            for h in hex_list:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black forbidden in ramp {name}")
                ramp.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = ramp

    def c(self, ramp: str, idx: int) -> RGBA:
        r = self.ramps[ramp]
        return r[max(0, min(len(r) - 1, idx))]


class Canvas:
    """Deterministic binary-alpha pixel canvas locked to PaletteBank colors."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[list[RGBA]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def px(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = color

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Hand-crafted Hangul pixel glyphs (zero English letters anywhere)
# ---------------------------------------------------------------------------
GLYPHS_LARGE: dict[str, list[str]] = {
    "싱": [
        "..##...#.",
        "..##...#.",
        ".#..#..#.",
        ".#..#..#.",
        "#....#.#.",
        ".......#.",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "청": [
        "..#....#.",
        "#####..#.",
        "..#..###.",
        ".#.#...#.",
        "#...#..#.",
        ".......#.",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "과": [
        "......#..",
        "#####.#..",
        "....#.#..",
        "....#.#..",
        "...#..#..",
        "......###",
        "..#...#..",
        "..#...#..",
        "#####.#..",
        "......#..",
        "......#..",
    ],
    "한": [
        "..#...#..",
        "#####.#..",
        ".###..#..",
        "#...#.###",
        "#...#.#..",
        ".###..#..",
        "......#..",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "우": [
        "..#####..",
        ".#.....#.",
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
    "정": [
        "#####..#.",
        "..#....#.",
        "..#..###.",
        ".#.#...#.",
        "#...#..#.",
        ".......#.",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "육": [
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
    ],
    "점": [
        "#####..#.",
        "..#....#.",
        "..#..###.",
        ".#.#...#.",
        "#...#..#.",
        ".......#.",
        ".........",
        "..######.",
        "..#....#.",
        "..#....#.",
        "..######.",
    ],
    "복": [
        ".#.....#.",
        ".#######.",
        ".#.....#.",
        ".#######.",
        ".........",
        "....#....",
        "#########",
        ".........",
        ".#######.",
        ".......#.",
        ".......#.",
    ],
    "담": [
        "#####.#..",
        "#.....#..",
        "#.....###",
        "#.....#..",
        "#####.#..",
        "......#..",
        ".........",
        "..######.",
        "..#....#.",
        "..#....#.",
        "..######.",
    ],
    "은": [
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
        ".........",
        "#########",
        ".........",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "떡": [
        "#####..#.",
        "#.#....#.",
        "#.#..###.",
        "#.#....#.",
        "#####..#.",
        ".......#.",
        ".........",
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
    ],
    "집": [
        "#####..#.",
        "..#....#.",
        "..#....#.",
        ".#.#...#.",
        "#...#..#.",
        ".........",
        "..#....#.",
        "..######.",
        "..#....#.",
        "..#....#.",
        "..######.",
    ],
    "만": [
        "#####.#..",
        "#...#.#..",
        "#...#.###",
        "#...#.#..",
        "#####.#..",
        "......#..",
        ".........",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "물": [
        ".#######.",
        ".#.....#.",
        ".#######.",
        ".........",
        "#########",
        "....#....",
        ".........",
        ".#######.",
        ".......#.",
        ".#######.",
        ".#.......",
        ".#######.",
    ],
    "철": [
        "..#....#.",
        "#####..#.",
        "..#..###.",
        ".#.#...#.",
        "#...#..#.",
        ".......#.",
        ".........",
        ".#######.",
        ".......#.",
        ".#######.",
        ".#.......",
        ".#######.",
    ],
    "인": [
        ".###...#.",
        "#...#..#.",
        "#...#..#.",
        "#...#..#.",
        ".###...#.",
        ".......#.",
        ".........",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "전": [
        "#####..#.",
        "..#....#.",
        "..#..###.",
        ".#.#...#.",
        "#...#..#.",
        ".......#.",
        ".........",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "통": [
        ".#######.",
        ".#.......",
        ".######..",
        ".#.......",
        ".#######.",
        ".........",
        "....#....",
        "#########",
        ".........",
        "..#####..",
        ".#.....#.",
        "..#####..",
    ],
    "시": [
        ".......#.",
        "..##...#.",
        "..##...#.",
        "..##...#.",
        ".#..#..#.",
        ".#..#..#.",
        "#....#.#.",
        "#....#.#.",
        ".......#.",
        ".......#.",
        ".......#.",
    ],
    "장": [
        "#####.#..",
        "..#...#..",
        "..#...###",
        ".#.#..#..",
        "#...#.#..",
        "......#..",
        ".........",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
}

GLYPHS_KIOSK: dict[str, list[str]] = {
    "구": [
        ".######.",
        "......#.",
        "......#.",
        ".....#..",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
    ],
    "두": [
        ".######.",
        ".#......",
        ".#......",
        ".######.",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
    ],
    "수": [
        "...##...",
        "..#..#..",
        ".#....#.",
        "#......#",
        "........",
        "########",
        "...##...",
        "...##...",
        "...##...",
    ],
    "선": [
        "..#....#",
        ".#.#...#",
        ".#.#.###",
        "#...#..#",
        ".......#",
        "........",
        ".#......",
        ".#......",
        ".######.",
    ],
}


def draw_hangul(
    cv: Canvas,
    text: str,
    x0: int,
    y0: int,
    fg_top: RGBA,
    fg_bot: RGBA,
    shadow: RGBA,
    *,
    glyph_map: dict[str, list[str]] = GLYPHS_LARGE,
    gap: int = 2,
) -> None:
    """Render crisp pixel-art Hangul with 1px drop shadow and warm vertical gradient."""
    cx = x0
    for ch in text:
        rows = glyph_map[ch]
        gh = len(rows)
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == "#":
                    cv.px(cx + rx + 1, y0 + ry + 1, shadow)
                    cv.px(cx + rx, y0 + ry + 1, shadow)
        for ry, row in enumerate(rows):
            fg = fg_top if ry < gh // 2 else fg_bot
            for rx, cell in enumerate(row):
                if cell == "#":
                    cv.px(cx + rx, y0 + ry, fg)
        cx += gw + gap


# ---------------------------------------------------------------------------
# Shared architectural helpers (3/4 sangga roofs, walls, props, shadows)
# ---------------------------------------------------------------------------
def draw_flat_sangga_roof(
    cv: Canvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    deck_style: str = "urethane",
    wall_ramp: str = "concrete",
) -> None:
    """Draw 3/4 flat Korean sangga parapet roof with recessed textured deck."""
    c0 = pal.c(wall_ramp, 0)
    c1 = pal.c(wall_ramp, 1)
    c2 = pal.c(wall_ramp, 2)
    c3 = pal.c(wall_ramp, 3)
    c4 = pal.c(wall_ramp, 4)
    c5 = pal.c(wall_ramp, 5)
    c6 = pal.c(wall_ramp, 6)

    # Outer parapet boundary (material-colored dark outline, no pure black)
    cv.box(x0, y0, x1, y1, c0, c3)

    # Rear parapet wall (y0..y0+2)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c5)
    cv.hline(x0 + 2, x1 - 2, y0 + 2, c2)
    # Corner cap blocks (like bunsik/chicken coping stones)
    cv.rect(x0 + 1, y0, x0 + 4, y0 + 1, c6)
    cv.rect(x1 - 4, y0, x1 - 1, y0 + 1, c5)
    cv.hline(x0, x0 + 4, y0 - 1 if y0 > 0 else y0, c0)

    # Side parapet coping (3px wide each side)
    for y in range(y0 + 1, y1 - 3):
        cv.px(x0 + 1, y, c5)
        cv.px(x0 + 2, y, c3)
        cv.px(x1 - 2, y, c4)
        cv.px(x1 - 1, y, c2)

    # Recessed roof deck
    dx0, dy0, dx1, dy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 4
    for y in range(dy0, dy1 + 1):
        for x in range(dx0, dx1 + 1):
            hval = (x * 7 + y * 13 + (x ^ y) * 3) % 17
            if deck_style == "urethane":
                base = pal.c("midori", 3)
                if y <= dy0 + 1 or x <= dx0 + 1:
                    col = pal.c("midori", 1)
                elif (x - dx0) % 13 == 0 or (y - dy0) % 7 == 0:
                    col = pal.c("midori", 2)
                elif hval in (0, 1):
                    col = pal.c("foliage", 4)
                elif hval in (2, 3):
                    col = pal.c("midori", 4)
                elif hval == 4:
                    col = pal.c("midori", 2)
                else:
                    col = base
            elif deck_style == "concrete":
                if y <= dy0 + 1 or x <= dx0 + 1:
                    col = pal.c("pavement", 1)
                elif (x - dx0) % 14 == 0 or (y - dy0) % 7 == 0:
                    col = pal.c("pavement", 2)
                elif hval in (0, 1):
                    col = pal.c("pavement", 4)
                elif hval in (2, 3, 4):
                    col = pal.c("concrete", 2)
                else:
                    col = pal.c("pavement", 3)
            else:  # warm stone deck
                if y <= dy0 + 1 or x <= dx0 + 1:
                    col = pal.c("stone", 1)
                elif (x - dx0) % 12 == 0 or (y - dy0) % 6 == 0:
                    col = pal.c("stone", 2)
                elif hval in (0, 1):
                    col = pal.c("stone", 4)
                elif hval == 2:
                    col = pal.c("concrete", 3)
                else:
                    col = pal.c("stone", 3)
            cv.px(x, y, col)

    # Segmented rear coping joints
    for sx in range(x0 + 8, x1 - 6, 10):
        cv.px(sx, y0 + 1, c3)

    # Front parapet cornice (4px tall: top highlight, stone segments, shadow lip)
    cv.hline(x0 + 1, x1 - 1, y1 - 3, c1)
    cv.hline(x0 + 1, x1 - 1, y1 - 2, c5)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, c3)
    for sx in range(x0 + 6, x1 - 4, 9):
        cv.px(sx, y1 - 2, c3)
        cv.px(sx + 1, y1 - 2, c6)
    cv.hline(x0, x1, y1, c0)


def draw_signband_frame(
    cv: Canvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    outer: RGBA,
    trim_hi: RGBA,
    trim_lo: RGBA,
    bg_dark: RGBA,
    bg_mid: RGBA,
    bg_hi: RGBA,
) -> None:
    """Draw framed Korean shop signband with bevel trim and subtle diagonal sheen."""
    cv.box(x0, y0, x1, y1, outer)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, trim_hi)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, trim_lo)
    cv.vline(x0 + 1, y0 + 1, y1 - 1, trim_hi)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, trim_lo)

    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            diag = (x + y * 2) % 19
            if y == y0 + 2:
                col = bg_hi if diag < 12 else bg_mid
            elif y == y1 - 2:
                col = bg_dark
            elif diag in (3, 4):
                col = bg_hi
            elif diag in (14, 15, 16):
                col = bg_dark
            else:
                col = bg_mid
            cv.px(x, y, col)

    # Corner mounting bolts
    for bx, by in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):
        cv.px(bx, by, trim_hi)


def draw_ac_unit(cv: Canvas, pal: PaletteBank, x: int, y: int, w: int = 12, h: int = 9) -> None:
    """Draw Korean white/steel AC outdoor condenser unit with dark fan grille."""
    b0 = pal.c("steel", 0)
    w_top = pal.c("coolwhite", 5)
    w_mid = pal.c("coolwhite", 4)
    w_shd = pal.c("coolwhite", 2)
    fan_dk = pal.c("kuro", 0)
    fan_md = pal.c("kuro", 2)

    # Top lid in 3/4 view (2px)
    cv.box(x, y, x + w - 1, y + h - 1, b0, w_mid)
    cv.hline(x + 1, x + w - 2, y + 1, w_top)
    cv.hline(x + 1, x + w - 2, y + 2, w_shd)

    # Circular fan grille on left
    fx, fy = x + 2, y + 3
    for dy in range(4):
        for dx in range(4):
            if (dx in (0, 3)) and (dy in (0, 3)):
                continue
            cv.px(fx + dx, fy + dy, fan_dk)
    cv.px(fx + 1, fy + 1, fan_md)
    cv.px(fx + 2, fy + 2, pal.c("steel", 4))

    # Right louver vents + blue badge dot
    cv.px(x + w - 3, y + 3, pal.c("blue", 3))
    for vy in range(y + 5, y + h - 1, 2):
        cv.hline(x + w - 4, x + w - 2, vy, pal.c("steel", 2))


def draw_water_tank(cv: Canvas, pal: PaletteBank, x: int, y: int) -> None:
    """Draw iconic Korean blue cylindrical rooftop polyethylene water tank (13x18)."""
    b0 = pal.c("navy", 0)
    b1 = pal.c("blue", 1)
    b2 = pal.c("blue", 2)
    b3 = pal.c("blue", 3)
    b4 = pal.c("blue", 4)
    b5 = pal.c("blue", 5)

    # Top cap & dome
    cv.hline(x + 4, x + 8, y, b0)
    cv.hline(x + 2, x + 10, y + 1, b0)
    cv.hline(x + 3, x + 9, y + 1, b4)
    cv.hline(x + 1, x + 11, y + 2, b0)
    cv.hline(x + 2, x + 10, y + 2, b3)
    cv.hline(x + 3, x + 6, y + 2, b5)

    # Cylindrical body with horizontal reinforcement ribs
    for ry in range(y + 3, y + 17):
        cv.px(x, ry, b0)
        cv.px(x + 12, ry, b0)
        is_rib = (ry - y) in (6, 10, 14)
        for rx in range(1, 12):
            if rx in (1, 2):
                col = b2 if not is_rib else b1
            elif rx in (3, 4):
                col = b5 if not is_rib else b4
            elif rx in (5, 6, 7):
                col = b3 if not is_rib else b2
            elif rx in (8, 9):
                col = b2 if not is_rib else b1
            else:
                col = b1
            cv.px(x + rx, ry, col)
    cv.hline(x + 1, x + 11, y + 17, b0)


def draw_brick_wall(cv: Canvas, pal: PaletteBank, x0: int, y0: int, x1: int, y1: int) -> None:
    """Draw warm Korean sangga red-brown brick courses with staggered mortar."""
    mortar = pal.c("stone", 2)
    mortar_dk = pal.c("brick", 1)
    for y in range(y0, y1 + 1):
        row_idx = (y - y0) // 3
        is_joint = (y - y0) % 3 == 0
        offset = 3 if (row_idx % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, pal.c("brick", 0))
            elif is_joint:
                cv.px(x, y, mortar if (x + row_idx) % 4 != 0 else mortar_dk)
            elif (x - x0 + offset) % 6 == 0:
                cv.px(x, y, mortar_dk)
            else:
                v = (x * 5 + row_idx * 11) % 7
                if v in (0, 1):
                    cv.px(x, y, pal.c("brick", 4))
                elif v in (2, 3):
                    cv.px(x, y, pal.c("brick", 3))
                elif v == 4:
                    cv.px(x, y, pal.c("brick", 5))
                else:
                    cv.px(x, y, pal.c("brick", 2))


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-fruit.png (64x80, 4x5 tiles): 싱싱청과 (dx=2 open doorway)
# ---------------------------------------------------------------------------
def build_fruit_shop(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 80)

    # Ground contact shadow & sidewalk apron
    cv.rect(4, 77, 62, 79, pal.c("asphalt", 0))
    cv.rect(2, 75, 61, 77, pal.c("pavement", 2))
    cv.hline(2, 61, 75, pal.c("pavement", 4))
    for gx in range(6, 58, 8):
        cv.vline(gx, 75, 77, pal.c("pavement", 1))

    # 3/4 Flat Roof (y=4..25)
    draw_flat_sangga_roof(cv, pal, 2, 4, 61, 25, deck_style="urethane", wall_ramp="concrete")

    # Rooftop stacked wooden & plastic produce crates + blue tarp (protruding to y=1)
    cv.rect(11, 14, 29, 19, pal.c("midori", 0))  # cast shadow on roof
    # Crate 1 (bottom-left green plastic crate)
    cv.box(8, 9, 18, 17, pal.c("foliage", 0), pal.c("green", 3))
    cv.rect(9, 10, 17, 12, pal.c("green", 4))
    cv.hline(9, 17, 14, pal.c("green", 1))
    # Crate 2 (stacked top wooden crate protruding above parapet y=1..9)
    cv.box(10, 1, 20, 9, pal.c("wood", 0), pal.c("cedar", 4))
    cv.rect(11, 2, 19, 4, pal.c("cedar", 5))
    cv.hline(11, 19, 6, pal.c("wood", 2))
    # Crate 3 (right crate covered in folded blue tarp)
    cv.box(19, 7, 28, 16, pal.c("navy", 0), pal.c("blue", 3))
    cv.rect(20, 8, 27, 11, pal.c("blue", 4))
    cv.hline(20, 26, 9, pal.c("blue", 5))
    cv.hline(20, 27, 13, pal.c("blue", 1))

    # Right rooftop ventilation box (y=2..16)
    cv.rect(45, 13, 56, 18, pal.c("midori", 0))
    cv.box(43, 3, 53, 15, pal.c("steel", 0), pal.c("steel", 3))
    cv.rect(44, 4, 52, 7, pal.c("steel", 5))
    cv.box(45, 9, 51, 13, pal.c("steel", 1), pal.c("kuro", 1))
    cv.hline(36, 43, 12, pal.c("steel", 4))
    cv.hline(36, 43, 13, pal.c("steel", 1))

    # Upper tiled sangga fascia (y=26..30)
    cv.rect(2, 26, 61, 30, pal.c("cream", 3))
    cv.hline(2, 61, 26, pal.c("concrete", 1))
    for tx in range(4, 60, 6):
        cv.vline(tx, 27, 29, pal.c("cream", 2))
    cv.vline(2, 26, 75, pal.c("concrete", 0))
    cv.vline(61, 26, 75, pal.c("concrete", 0))

    # Green Hangul Signband: 싱싱청과 (y=30..45)
    draw_signband_frame(
        cv,
        pal,
        3,
        30,
        60,
        45,
        outer=pal.c("foliage", 0),
        trim_hi=pal.c("cream", 5),
        trim_lo=pal.c("yellow", 3),
        bg_dark=pal.c("foliage", 2),
        bg_mid=pal.c("foliage", 3),
        bg_hi=pal.c("green", 3),
    )
    # Fruit emblem on left (x=6..14, y=33..42): red apple + Jeju tangerine + green leaf
    for ay in range(35, 42):
        for ax in range(6, 12):
            if (ax in (6, 11)) and (ay in (35, 41)):
                continue
            cv.px(ax, ay, pal.c("red", 3 if ax < 10 else 2))
    cv.px(7, 36, pal.c("red", 5))
    cv.px(8, 36, pal.c("white", 6))
    cv.px(8, 34, pal.c("wood", 1))
    cv.px(9, 33, pal.c("foliage", 5))
    cv.px(10, 34, pal.c("foliage", 6))
    # Overlapping tangerine
    for ty in range(37, 43):
        for tx in range(10, 15):
            if (tx in (10, 14)) and (ty in (37, 42)):
                continue
            cv.px(tx, ty, pal.c("orange", 4 if tx < 13 else 3))
    cv.px(11, 38, pal.c("yellow", 5))

    draw_hangul(
        cv,
        "싱싱청과",
        16,
        33,
        pal.c("white", 6),
        pal.c("cream", 5),
        pal.c("foliage", 0),
        gap=2,
    )

    # Retractable green-and-cream striped market awning (x=1..62, y=46..54)
    for y in range(46, 53):
        dy = y - 46
        x_start = 2 if dy < 2 else 1
        x_end = 61 if dy < 2 else 62
        cv.px(x_start - 1 if x_start > 1 else 0, y, pal.c("foliage", 0))
        for x in range(x_start, x_end + 1):
            stripe = ((x - 1) // 4) % 2 == 0
            if stripe:
                col = pal.c("green", 2 if dy < 2 else (4 if dy < 5 else 3))
            else:
                col = pal.c("cream", 4 if dy < 2 else (6 if dy < 5 else 5))
            if x in (x_start, x_end):
                col = pal.c("foliage", 0)
            cv.px(x, y, col)
    # Scalloped awning valance (y=53..54) + cast shadow (y=55)
    for x in range(1, 63):
        stripe = ((x - 1) // 4) % 2 == 0
        in_scallop = (x % 4) in (1, 2)
        cv.px(x, 53, pal.c("green", 1) if stripe else pal.c("cream", 3))
        if in_scallop:
            cv.px(x, 54, pal.c("foliage", 0))
    cv.hline(3, 60, 55, pal.c("ink", 0))

    # Shopfront interior wall & pillars (y=55..75)
    cv.rect(3, 56, 60, 75, pal.c("wood", 1))
    cv.rect(31, 55, 32, 75, pal.c("steel", 3))
    cv.rect(47, 55, 48, 75, pal.c("steel", 2))

    # Open shop doorway at dx=2 (x=32..47 -> inner opening x=33..46, y=56..75)
    cv.box(32, 55, 47, 75, pal.c("steel", 1), pal.c("ink", 0))
    cv.vline(32, 56, 75, pal.c("steel", 4))
    cv.vline(47, 56, 75, pal.c("steel", 3))
    cv.hline(32, 47, 55, pal.c("steel", 5))
    # Warm interior ceiling bulb & receding produce shelves inside doorway
    cv.rect(38, 57, 41, 58, pal.c("yellow", 5))
    cv.rect(37, 59, 42, 59, pal.c("orange", 4))
    # Interior depth shelves on left/back
    cv.rect(34, 62, 38, 66, pal.c("wood", 2))
    cv.rect(34, 61, 38, 62, pal.c("orange", 3))
    cv.rect(41, 63, 45, 67, pal.c("wood", 2))
    cv.rect(41, 62, 45, 63, pal.c("red", 2))
    # Interior floor + green welcome mat at threshold
    cv.rect(33, 69, 46, 74, pal.c("pavement", 1))
    cv.rect(35, 73, 44, 75, pal.c("green", 2))
    cv.hline(33, 46, 75, pal.c("steel", 4))

    # Left tilted 2-tier produce display stand (dx=0..1, x=2..31, y=57..76)
    # Upper shelf backdrop (open interior behind fruit)
    cv.rect(4, 56, 30, 60, pal.c("ink", 1))
    cv.rect(14, 56, 18, 57, pal.c("yellow", 4))  # interior shop lamp
    # Tilted wooden frame & green liner (y=59..72)
    cv.box(2, 59, 31, 72, pal.c("wood", 0), pal.c("green", 1))
    cv.hline(3, 30, 65, pal.c("wood", 3))  # tier divider
    cv.vline(16, 60, 71, pal.c("wood", 3))  # bin divider

    # Bin 1 (top-left x=3..15, y=60..64): Bright Red Apples
    for ay in range(60, 65):
        for ax in range(3, 16):
            k = (ax * 3 + ay * 5) % 5
            if k == 0:
                cv.px(ax, ay, pal.c("red", 5))
            elif k in (1, 2):
                cv.px(ax, ay, pal.c("red", 3))
            elif k == 3:
                cv.px(ax, ay, pal.c("red", 2))
            else:
                cv.px(ax, ay, pal.c("red", 4))
    cv.px(6, 61, pal.c("white", 6))
    cv.px(11, 62, pal.c("white", 6))
    # Price card
    cv.rect(7, 59, 10, 60, pal.c("white", 6))
    cv.px(8, 59, pal.c("red", 3))

    # Bin 2 (top-right x=17..30, y=60..64): Jeju Tangerines
    for ty in range(60, 65):
        for tx in range(17, 31):
            k = (tx * 5 + ty * 3) % 5
            if k == 0:
                cv.px(tx, ty, pal.c("yellow", 5))
            elif k in (1, 2):
                cv.px(tx, ty, pal.c("orange", 4))
            elif k == 3:
                cv.px(tx, ty, pal.c("orange", 2))
            else:
                cv.px(tx, ty, pal.c("orange", 5))
    cv.rect(22, 59, 25, 60, pal.c("white", 6))
    cv.px(23, 59, pal.c("orange", 3))

    # Bin 3 (bottom-left x=3..15, y=66..71): Yellow Banana Bunches + Shine Muscat
    for by in range(66, 72):
        for bx in range(3, 11):
            if (bx + by) % 3 == 0:
                cv.px(bx, by, pal.c("yellow", 3))
            else:
                cv.px(bx, by, pal.c("yellow", 5 if by < 69 else 4))
    cv.px(4, 66, pal.c("wood", 2))
    cv.px(8, 66, pal.c("wood", 2))
    for gy in range(66, 72):
        for gx in range(11, 16):
            cv.px(gx, gy, pal.c("foliage", 6 if (gx + gy) % 2 == 0 else 4))

    # Bin 4 (bottom-right x=17..30, y=66..71): Striped Round Watermelons
    for mx in (18, 23, 27):
        for dy in range(5):
            for dx in range(4):
                if (dx in (0, 3)) and (dy in (0, 4)):
                    continue
                stripe = dx % 2 == 0
                cv.px(mx + dx, 66 + dy, pal.c("foliage", 2 if stripe else 5))
        cv.px(mx + 1, 67, pal.c("foliage", 6))

    # Cardboard fruit boxes tucked under left stall (y=72..76)
    cv.hline(2, 31, 72, pal.c("cedar", 5))
    cv.box(4, 73, 14, 76, pal.c("wood", 1), pal.c("cedar", 4))
    cv.hline(6, 12, 74, pal.c("red", 3))
    cv.box(16, 73, 28, 76, pal.c("wood", 1), pal.c("cedar", 3))
    cv.hline(18, 25, 74, pal.c("orange", 4))

    # Right tilted produce stall (dx=3, x=48..61, y=58..76): Watermelons & Peaches + Blue Crate
    cv.box(48, 59, 61, 71, pal.c("wood", 0), pal.c("green", 1))
    cv.hline(49, 60, 65, pal.c("wood", 3))
    # Top row: pink peaches / persimmons
    for py in range(60, 65):
        for px_i in range(49, 61):
            cv.px(px_i, py, pal.c("pink", 5 if (px_i + py) % 3 == 0 else (4 if px_i % 2 == 0 else 3)))
    # Bottom row: two plump striped watermelons
    for mx in (49, 55):
        for dy in range(5):
            for dx in range(5):
                if (dx in (0, 4)) and (dy in (0, 4)):
                    continue
                cv.px(mx + dx, 66 + dy, pal.c("foliage", 1 if dx % 2 == 0 else 5))
        cv.px(mx + 1, 67, pal.c("foliage", 6))
    # Stacked blue plastic crates under right stall
    cv.box(49, 72, 60, 76, pal.c("navy", 0), pal.c("blue", 3))
    cv.hline(50, 59, 73, pal.c("blue", 4))

    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-butcher.png (64x80, 4x5 tiles): 한우정육점 (dx=1 sliding door)
# ---------------------------------------------------------------------------
def build_butcher_shop(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 80)

    # Ground contact shadow & sanitary tiled front apron
    cv.rect(4, 77, 62, 79, pal.c("asphalt", 0))
    for y in range(74, 78):
        for x in range(2, 62):
            if y == 77:
                cv.px(x, y, pal.c("tile", 1))
            else:
                checker = ((x // 4) + (y - 74)) % 2 == 0
                cv.px(x, y, pal.c("coolwhite", 4) if checker else pal.c("tile", 4))

    # 3/4 Flat Roof (y=4..25)
    draw_flat_sangga_roof(cv, pal, 2, 4, 61, 25, deck_style="concrete", wall_ramp="concrete")

    # Twin-fan commercial refrigeration chiller unit on roof (x=33..55, y=1..16)
    cv.rect(36, 13, 57, 18, pal.c("pavement", 0))
    draw_ac_unit(cv, pal, 33, 2, w=12, h=13)
    draw_ac_unit(cv, pal, 44, 2, w=12, h=13)
    # Copper/foam insulated refrigerant pipes running to roof deck port
    cv.hline(24, 33, 12, pal.c("cedar", 5))
    cv.hline(24, 33, 13, pal.c("wood", 2))
    cv.box(19, 9, 25, 16, pal.c("steel", 0), pal.c("steel", 4))
    cv.hline(20, 24, 10, pal.c("steel", 5))

    # Upper tiled wall band (y=26..30)
    draw_brick_wall(cv, pal, 2, 26, 61, 30)

    # Crimson Hangul Signband: 한우정육점 (y=30..45)
    draw_signband_frame(
        cv,
        pal,
        3,
        30,
        60,
        45,
        outer=pal.c("maple", 0),
        trim_hi=pal.c("yellow", 5),
        trim_lo=pal.c("yellow", 3),
        bg_dark=pal.c("maple", 2),
        bg_mid=pal.c("maple", 3),
        bg_hi=pal.c("red", 2),
    )
    draw_hangul(
        cv,
        "한우정육점",
        6,
        33,
        pal.c("white", 6),
        pal.c("cream", 5),
        pal.c("maple", 0),
        gap=2,
    )

    # Brushed stainless-steel rain canopy (x=1..62, y=46..50)
    cv.hline(1, 62, 46, pal.c("steel", 0))
    cv.hline(2, 61, 47, pal.c("steel", 6))
    cv.hline(2, 61, 48, pal.c("steel", 4))
    cv.hline(1, 62, 49, pal.c("steel", 2))
    cv.hline(2, 61, 50, pal.c("steel", 0))

    # Sanitary white ceramic tile shopfront wall (x=2..61, y=51..74)
    for y in range(51, 75):
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, pal.c("tile", 0))
            elif (y - 51) % 4 == 0 or (x - 2) % 5 == 0:
                cv.px(x, y, pal.c("coolwhite", 2))
            else:
                cv.px(x, y, pal.c("coolwhite", 5 if y < 64 else 4))

    # Left sanitary pillar (dx=0, x=4..14): Hanwoo beef cuts diagram poster (no text)
    cv.box(5, 54, 14, 67, pal.c("maple", 0), pal.c("maple", 3))
    cv.hline(6, 13, 55, pal.c("yellow", 4))
    # Tiny stylized pink/cream cow silhouette inside poster
    cv.rect(7, 58, 12, 61, pal.c("pink", 5))
    cv.px(6, 58, pal.c("pink", 4))
    cv.px(9, 59, pal.c("red", 3))
    cv.px(7, 62, pal.c("pink", 4))
    cv.px(11, 62, pal.c("pink", 4))
    cv.hline(7, 12, 64, pal.c("cream", 5))

    # Sliding glass door at dx=1 (x=16..31, y=52..74)
    cv.box(16, 52, 31, 74, pal.c("steel", 0), pal.c("steel", 4))
    cv.box(17, 53, 30, 73, pal.c("steel", 2), pal.c("glass", 1))
    # Sliding door central rail
    cv.vline(24, 53, 73, pal.c("steel", 4))
    cv.vline(23, 53, 73, pal.c("steel", 1))
    # Interior warm butcher light visible through upper glass + diagonal reflection
    cv.rect(18, 54, 22, 60, pal.c("glass", 2))
    cv.rect(25, 54, 29, 60, pal.c("glass", 2))
    cv.rect(19, 55, 21, 56, pal.c("pink", 4))
    cv.rect(26, 55, 28, 56, pal.c("yellow", 4))
    for i in range(6):
        cv.px(18 + i, 61 - i, pal.c("glass", 5))
        cv.px(19 + i, 61 - i, pal.c("glass", 6))
    # Red/white push-pull bar & stainless kickplate
    cv.rect(21, 63, 22, 66, pal.c("steel", 6))
    cv.hline(18, 22, 65, pal.c("maple", 3))
    cv.rect(18, 71, 29, 73, pal.c("steel", 3))
    cv.hline(16, 31, 74, pal.c("steel", 5))

    # Bright refrigerated glass meat showcase at dx=2..3 (x=33..59, y=52..73)
    cv.box(33, 52, 59, 69, pal.c("steel", 0), pal.c("ink", 0))
    cv.hline(34, 58, 53, pal.c("steel", 5))
    # Hanging warm pinkish butcher lamps inside showcase
    for lx in (38, 46, 54):
        cv.vline(lx, 54, 55, pal.c("steel", 3))
        cv.rect(lx - 1, 56, lx + 1, 57, pal.c("pink", 4))
        cv.px(lx, 57, pal.c("yellow", 5))

    # Upper & lower refrigerated stainless tray rows with marbled Hanwoo beef cuts!
    cv.hline(34, 58, 62, pal.c("steel", 5))
    cv.hline(34, 58, 67, pal.c("steel", 6))
    cv.hline(34, 58, 68, pal.c("steel", 3))

    # Upper row trays (y=59..61): 4 trays of marbled sirloin / ribeye / pork belly
    trays_top = [
        (35, 39, "red", 3, "pink", 5),
        (41, 45, "maple", 4, "white", 6),
        (47, 51, "red", 4, "pink", 5),
        (53, 57, "pink", 4, "white", 6),
    ]
    for tx0, tx1, r_main, i_main, r_marb, i_marb in trays_top:
        cv.hline(tx0, tx1, 61, pal.c("steel", 5))
        for ty in (59, 60):
            for tx in range(tx0, tx1 + 1):
                is_marble = (tx + ty) % 3 == 0
                cv.px(tx, ty, pal.c(r_marb, i_marb) if is_marble else pal.c(r_main, i_main))

    # Lower row trays (y=64..66): rich Hanwoo cuts + rolled chadolbaegi
    trays_bot = [
        (35, 40, "red", 2, "pink", 5),
        (42, 47, "red", 3, "white", 6),
        (49, 53, "maple", 3, "pink", 5),
        (55, 58, "red", 4, "cream", 6),
    ]
    for tx0, tx1, r_main, i_main, r_marb, i_marb in trays_bot:
        for ty in range(64, 67):
            for tx in range(tx0, tx1 + 1):
                is_marble = (tx * 2 + ty) % 4 == 0
                cv.px(tx, ty, pal.c(r_marb, i_marb) if is_marble else pal.c(r_main, i_main))

    # Slanted glass glare streak across showcase
    for g in range(5):
        cv.px(35 + g, 59 - g, pal.c("glass", 6))
        cv.px(49 + g, 60 - g, pal.c("glass", 5))

    # Refrigerated unit stainless base skirt & digital temp gauge (y=69..73)
    cv.box(33, 69, 59, 73, pal.c("steel", 1), pal.c("steel", 4))
    cv.hline(34, 58, 70, pal.c("steel", 6))
    cv.rect(36, 71, 39, 72, pal.c("kuro", 0))
    cv.px(37, 71, pal.c("green", 4))
    cv.px(38, 71, pal.c("green", 5))
    for vx in range(44, 57, 3):
        cv.vline(vx, 71, 72, pal.c("steel", 2))

    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-ricecake.png (64x80, 4x5 tiles): 복담은떡집 (dx=2 sliding door)
# ---------------------------------------------------------------------------
def build_ricecake_shop(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 80)

    # Ground contact shadow & warm flagstone apron
    cv.rect(4, 77, 62, 79, pal.c("ink", 0))
    cv.rect(2, 75, 61, 77, pal.c("flagstone", 3))
    cv.hline(2, 61, 75, pal.c("flagstone", 4))
    for fx in range(8, 58, 9):
        cv.vline(fx, 75, 77, pal.c("flagstone", 1))

    # 3/4 Flat Roof (y=4..25)
    draw_flat_sangga_roof(cv, pal, 2, 4, 61, 25, deck_style="stone", wall_ramp="stone")

    # Tall stainless-steel steam exhaust chimney + hood cap (x=11..22, y=0..18, like bunsik/chicken!)
    cv.rect(15, 14, 34, 19, pal.c("stone", 0))  # shadow
    # Conical chimney rain cap (y=0..3)
    cv.hline(14, 19, 0, pal.c("steel", 0))
    cv.hline(12, 21, 1, pal.c("steel", 5))
    cv.hline(11, 22, 2, pal.c("steel", 3))
    cv.hline(11, 22, 3, pal.c("steel", 0))
    # Vertical cylindrical chimney shaft (x=13..20, y=4..16)
    for cy in range(4, 17):
        cv.px(13, cy, pal.c("steel", 0))
        cv.px(14, cy, pal.c("steel", 3))
        cv.px(15, cy, pal.c("steel", 6))
        cv.px(16, cy, pal.c("steel", 5))
        cv.px(17, cy, pal.c("steel", 4))
        cv.px(18, cy, pal.c("steel", 2))
        cv.px(19, cy, pal.c("steel", 1))
        cv.px(20, cy, pal.c("steel", 0))
    cv.box(12, 15, 21, 18, pal.c("steel", 0), pal.c("steel", 2))
    # Exhaust blower housing next to chimney
    cv.box(22, 10, 32, 17, pal.c("steel", 0), pal.c("steel", 3))
    cv.hline(23, 31, 11, pal.c("steel", 5))

    # Covered rice-soaking tubs on right side of roof (x=44..55, y=9..18)
    cv.rect(46, 14, 57, 19, pal.c("stone", 0))
    cv.box(43, 9, 50, 17, pal.c("navy", 0), pal.c("blue", 3))
    cv.hline(44, 49, 10, pal.c("blue", 5))
    cv.box(49, 11, 56, 18, pal.c("wood", 0), pal.c("cream", 4))
    cv.hline(50, 55, 12, pal.c("cream", 6))

    # Upper warm terracotta/cream cornice (y=26..30)
    cv.rect(2, 26, 61, 30, pal.c("kinari", 3))
    cv.hline(2, 61, 26, pal.c("stone", 1))
    for kx in range(5, 59, 6):
        cv.vline(kx, 27, 29, pal.c("kinari", 2))

    # Warm Terracotta & Gold Hangul Signband: 복담은떡집 (y=30..45)
    draw_signband_frame(
        cv,
        pal,
        3,
        30,
        60,
        45,
        outer=pal.c("cha", 0),
        trim_hi=pal.c("yellow", 5),
        trim_lo=pal.c("rooftile", 4),
        bg_dark=pal.c("rooftile", 2),
        bg_mid=pal.c("rooftile", 3),
        bg_hi=pal.c("aka", 4),
    )
    draw_hangul(
        cv,
        "복담은떡집",
        6,
        33,
        pal.c("cream", 6),
        pal.c("yellow", 5),
        pal.c("cha", 0),
        gap=2,
    )

    # Traditional warm cedar wood-slatted eave canopy with rafter teeth (x=1..62, y=46..51)
    cv.hline(1, 62, 46, pal.c("wood", 0))
    cv.hline(2, 61, 47, pal.c("cedar", 5))
    cv.hline(2, 61, 48, pal.c("cedar", 4))
    cv.hline(1, 62, 49, pal.c("wood", 2))
    for rx in range(4, 60, 5):
        cv.rect(rx, 49, rx + 1, 50, pal.c("cedar", 5))
        cv.px(rx + 2, 50, pal.c("wood", 0))
    cv.hline(2, 61, 51, pal.c("wood", 0))

    # Warm cream plaster wall & cedar wainscot shopfront (x=2..61, y=52..75)
    cv.rect(2, 52, 61, 68, pal.c("kinari", 4))
    cv.rect(2, 69, 61, 75, pal.c("cedar", 2))
    cv.hline(2, 61, 69, pal.c("cedar", 4))
    for wx in range(4, 60, 3):
        cv.vline(wx, 70, 74, pal.c("wood", 1))
    cv.vline(2, 26, 75, pal.c("wood", 0))
    cv.vline(61, 26, 75, pal.c("wood", 0))

    # Front showcase window at dx=0..1 (x=5..30, y=53..69): Steaming Siru Tiers + Tteok Trays!
    cv.box(5, 53, 30, 69, pal.c("wood", 0), pal.c("wood", 1))
    cv.hline(6, 29, 54, pal.c("cedar", 4))
    cv.hline(6, 29, 68, pal.c("steel", 5))

    # Warm interior ceiling glow
    cv.rect(18, 55, 25, 56, pal.c("yellow", 5))

    # Left half of window (x=7..15, y=55..67): 3-tier stacked stainless-steel steaming siru (시루)!
    # Rising white steam puffs above the siru (y=54..56)
    for sx, sy in ((9, 55), (11, 54), (13, 55), (10, 56), (12, 55)):
        cv.px(sx, sy, pal.c("white", 6))
    cv.hline(8, 14, 57, pal.c("steel", 6))  # top lid + handle
    cv.px(11, 56, pal.c("wood", 3))
    for tier_y in (58, 61, 64):
        for dy in range(2):
            y_cur = tier_y + dy
            cv.px(7, y_cur, pal.c("steel", 2))
            cv.px(8, y_cur, pal.c("steel", 4))
            cv.px(9, y_cur, pal.c("steel", 6))
            cv.px(10, y_cur, pal.c("steel", 5))
            cv.px(11, y_cur, pal.c("steel", 4))
            cv.px(12, y_cur, pal.c("steel", 3))
            cv.px(13, y_cur, pal.c("steel", 2))
            cv.px(14, y_cur, pal.c("steel", 1))
        # Red/orange silicone steamer gasket between tiers
        cv.hline(7, 14, tier_y + 2, pal.c("orange", 4) if tier_y < 64 else pal.c("steel", 2))
    cv.hline(7, 14, 67, pal.c("steel", 1))

    # Right half of window (x=16..29, y=59..67): Colorful Songpyeon, Mujigae-tteok & Injeolmi Trays!
    # Upper shelf (y=60..62): Pink/white/mugwort-green songpyeon & rainbow tteok
    cv.hline(16, 29, 62, pal.c("steel", 5))
    for tx in range(16, 23):
        layer = (tx - 16) % 3
        col = pal.c("pink", 5) if layer == 0 else (pal.c("white", 6) if layer == 1 else pal.c("midori", 5))
        cv.px(tx, 60, col)
        cv.px(tx, 61, col)
    for tx in range(24, 29):
        cv.px(tx, 60, pal.c("midori", 4 if tx % 2 == 0 else 5))
        cv.px(tx, 61, pal.c("pink", 4 if tx % 2 == 0 else 5))

    # Lower shelf (y=64..67): Golden soybean-dusted injeolmi + red-bean sirutteok
    for ty in (65, 66):
        for tx in range(16, 22):
            cv.px(tx, ty, pal.c("yellow", 5 if (tx + ty) % 2 == 0 else 4))
        for tx in range(23, 29):
            cv.px(tx, ty, pal.c("maple", 2) if (tx + ty) % 3 == 0 else pal.c("cream", 5))
    cv.hline(16, 29, 67, pal.c("cedar", 5))

    # Warm cedar sliding door at dx=2 (x=32..47, y=52..75)
    cv.box(32, 52, 47, 75, pal.c("wood", 0), pal.c("cedar", 3))
    cv.box(33, 53, 46, 74, pal.c("cedar", 4), pal.c("glass", 2))
    cv.vline(39, 53, 74, pal.c("wood", 1))
    cv.vline(40, 53, 74, pal.c("cedar", 4))
    # Warm golden interior visible in upper door panes
    cv.rect(34, 54, 38, 65, pal.c("orange", 4))
    cv.rect(35, 55, 37, 59, pal.c("yellow", 5))
    cv.rect(41, 54, 45, 65, pal.c("orange", 3))
    cv.px(35, 62, pal.c("cream", 6))
    cv.px(36, 61, pal.c("cream", 6))
    # Traditional Korean lower wooden lattice panels (살문, y=66..73)
    cv.rect(34, 66, 38, 73, pal.c("cedar", 2))
    cv.rect(41, 66, 45, 73, pal.c("cedar", 2))
    for ly in (68, 71):
        cv.hline(34, 38, ly, pal.c("cedar", 5))
        cv.hline(41, 45, ly, pal.c("cedar", 5))
    cv.vline(36, 66, 73, pal.c("cedar", 5))
    cv.vline(43, 66, 73, pal.c("cedar", 5))
    # Door handle & stone threshold
    cv.vline(38, 61, 64, pal.c("wood", 0))
    cv.hline(32, 47, 75, pal.c("stone", 5))

    # Right showcase window (dx=3, x=49..59, y=54..66): Bojagi wrapped gift tteok boxes + easel
    cv.box(49, 54, 59, 66, pal.c("wood", 0), pal.c("wood", 1))
    # Wrapped pink & teal bojagi gift sets
    cv.rect(50, 61, 53, 64, pal.c("pink", 4))
    cv.hline(51, 52, 60, pal.c("pink", 5))  # knot bow
    cv.rect(55, 61, 58, 64, pal.c("teal", 4))
    cv.hline(56, 57, 60, pal.c("teal", 5))
    cv.hline(50, 58, 65, pal.c("cedar", 5))
    # Small wooden easel board at bottom-right (x=50..58, y=67..76)
    cv.box(51, 67, 58, 74, pal.c("wood", 0), pal.c("cream", 5))
    cv.hline(52, 57, 69, pal.c("rooftile", 3))
    cv.hline(52, 56, 71, pal.c("midori", 4))
    cv.px(51, 75, pal.c("wood", 1))
    cv.px(58, 75, pal.c("wood", 1))

    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-hardware.png (64x96, 4x6 tiles): 만물철물 (2F + dx=1..2 open entrance)
# ---------------------------------------------------------------------------
def build_hardware_store(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # Ground contact shadow & concrete sidewalk apron
    cv.rect(4, 93, 62, 95, pal.c("asphalt", 0))
    cv.rect(2, 91, 61, 93, pal.c("pavement", 3))
    cv.hline(2, 61, 91, pal.c("concrete", 4))

    # 3/4 Flat Roof (y=4..25)
    draw_flat_sangga_roof(cv, pal, 2, 4, 61, 25, deck_style="urethane", wall_ramp="concrete")

    # Iconic Blue Korean Rooftop Water Tank (x=8..20, y=1..18)
    cv.rect(11, 14, 24, 19, pal.c("midori", 0))
    draw_water_tank(cv, pal, 8, 1)
    cv.hline(21, 27, 15, pal.c("steel", 4))

    # Horizontal rack of long grey & blue PVC plumbing pipes on roof (x=28..56, y=8..18)
    cv.rect(30, 14, 57, 19, pal.c("midori", 0))
    # Steel sawhorse brackets
    cv.vline(31, 9, 17, pal.c("steel", 1))
    cv.vline(51, 9, 17, pal.c("steel", 1))
    # Bundled pipes (alternating grey steel/PVC & cobalt blue water pipes)
    pipe_specs = [
        (9, "steel", 6, "steel", 4),
        (11, "steel", 5, "steel", 3),
        (13, "blue", 5, "blue", 3),
        (15, "steel", 4, "steel", 2),
    ]
    for py, r_hi, i_hi, r_lo, i_lo in pipe_specs:
        cv.hline(28, 55, py, pal.c(r_hi, i_hi))
        cv.hline(28, 55, py + 1, pal.c(r_lo, i_lo))
        # Dark hollow pipe end mouth on right
        cv.px(56, py, pal.c("steel", 1))
        cv.px(56, py + 1, pal.c("kuro", 0))

    # 2F Sangga Brick Facade (y=26..51) + Concrete Floor Band (y=51..52)
    draw_brick_wall(cv, pal, 2, 26, 61, 50)
    cv.hline(2, 61, 26, pal.c("concrete", 1))
    cv.hline(2, 61, 51, pal.c("concrete", 5))
    cv.hline(2, 61, 52, pal.c("concrete", 2))

    # Vertical grey PVC drainpipe on left wall (x=4..5, y=26..52)
    for py in range(26, 52):
        cv.px(4, py, pal.c("steel", 5))
        cv.px(5, py, pal.c("steel", 2))
        if py in (31, 40, 48):
            cv.hline(3, 6, py, pal.c("steel", 3))

    # 2F Left Storage Window (x=9..26, y=30..47): Stacked cardboard boxes & orange tool bins
    cv.hline(8, 27, 29, pal.c("concrete", 5))
    cv.hline(8, 27, 30, pal.c("concrete", 3))
    cv.box(9, 31, 26, 46, pal.c("steel", 0), pal.c("glass", 1))
    cv.box(10, 32, 25, 45, pal.c("steel", 4), pal.c("glass", 1))
    # Stacked supply boxes visible inside 2F left window
    cv.rect(11, 38, 16, 44, pal.c("cedar", 4))
    cv.hline(11, 16, 38, pal.c("cedar", 6))
    cv.hline(11, 16, 41, pal.c("wood", 2))
    cv.rect(18, 36, 24, 44, pal.c("orange", 4))
    cv.hline(18, 24, 36, pal.c("yellow", 5))
    cv.hline(18, 24, 40, pal.c("orange", 2))
    cv.vline(17, 32, 45, pal.c("steel", 4))  # window mullion
    cv.hline(10, 25, 37, pal.c("steel", 3))  # transom bar
    cv.hline(8, 27, 47, pal.c("concrete", 5))
    cv.hline(8, 27, 48, pal.c("brick", 0))

    # 2F Right Storage Window (x=30..46, y=30..47): Metal shelving + coiled wire + glass glare
    cv.hline(29, 47, 29, pal.c("concrete", 5))
    cv.hline(29, 47, 30, pal.c("concrete", 3))
    cv.box(30, 31, 46, 46, pal.c("steel", 0), pal.c("glass", 1))
    cv.box(31, 32, 45, 45, pal.c("steel", 4), pal.c("glass", 1))
    for sy in (36, 40, 44):
        cv.hline(32, 44, sy, pal.c("steel", 3))
    cv.rect(33, 37, 36, 39, pal.c("blue", 4))
    cv.rect(40, 37, 43, 39, pal.c("red", 3))
    cv.rect(33, 41, 37, 43, pal.c("cedar", 4))
    cv.vline(38, 32, 45, pal.c("steel", 4))
    for g in range(4):
        cv.px(41 + g, 35 - g + 1, pal.c("glass", 5))
    cv.hline(29, 47, 47, pal.c("concrete", 5))
    cv.hline(29, 47, 48, pal.c("brick", 0))

    # Wall-mounted AC outdoor unit on 2F right brick wall (x=49..59, y=36..47)
    draw_ac_unit(cv, pal, 49, 36, w=11, h=10)
    cv.vline(50, 46, 48, pal.c("steel", 1))
    cv.vline(58, 46, 48, pal.c("steel", 1))
    cv.vline(50, 32, 36, pal.c("cream", 4))

    # 1F Cobalt-Blue Hangul Signband: 만물철물 (y=53..69)
    draw_signband_frame(
        cv,
        pal,
        3,
        53,
        60,
        69,
        outer=pal.c("navy", 0),
        trim_hi=pal.c("coolwhite", 5),
        trim_lo=pal.c("blue", 4),
        bg_dark=pal.c("blue", 1),
        bg_mid=pal.c("blue", 2),
        bg_hi=pal.c("blue", 3),
    )
    # Left hardware wrench & golden hex-nut emblem (x=6..14, y=56..66)
    for i in range(7):
        cv.px(7 + i, 64 - i, pal.c("steel", 6))
        cv.px(8 + i, 64 - i, pal.c("steel", 4))
    cv.rect(12, 56, 14, 58, pal.c("steel", 6))
    cv.px(13, 57, pal.c("blue", 2))
    cv.rect(6, 63, 8, 65, pal.c("steel", 5))
    # Yellow hex nut beside wrench
    cv.box(6, 56, 10, 60, pal.c("yellow", 4))
    cv.px(7, 57, pal.c("yellow", 5))

    draw_hangul(
        cv,
        "만물철물",
        16,
        55,
        pal.c("white", 6),
        pal.c("yellow", 5),
        pal.c("navy", 0),
        gap=2,
    )

    # Rolled steel shutter box hood (x=2..61, y=70..73)
    cv.box(2, 70, 61, 73, pal.c("steel", 0), pal.c("steel", 4))
    cv.hline(3, 60, 71, pal.c("steel", 5))
    cv.hline(3, 60, 72, pal.c("steel", 2))

    # 1F Hardware Storefront Columns & Wide Open Entrance at dx=1..2 (x=16..47, y=74..91)
    cv.rect(2, 74, 16, 91, pal.c("concrete", 2))
    cv.rect(47, 74, 61, 91, pal.c("concrete", 2))
    cv.vline(2, 53, 91, pal.c("steel", 0))
    cv.vline(61, 53, 91, pal.c("steel", 0))

    # Open shop entrance (dx=1..2 -> x=16..47)
    cv.box(16, 74, 47, 91, pal.c("steel", 1), pal.c("kuro", 0))
    cv.vline(17, 74, 91, pal.c("steel", 4))
    cv.vline(46, 74, 91, pal.c("steel", 3))
    # Bright ceiling fluorescent strip inside store
    cv.hline(23, 40, 75, pal.c("coolwhite", 5))
    cv.hline(25, 38, 76, pal.c("white", 6))
    # Left interior tool pegboard (orange power drills, silver saws)
    cv.rect(19, 78, 25, 86, pal.c("kuro", 2))
    cv.rect(20, 79, 22, 80, pal.c("orange", 4))
    cv.rect(23, 79, 24, 82, pal.c("steel", 5))
    cv.rect(20, 82, 22, 84, pal.c("yellow", 4))
    # Right interior parts drawer rack (blue/red hardware drawers)
    cv.rect(37, 78, 44, 87, pal.c("kuro", 2))
    for ry in (79, 82, 85):
        cv.hline(38, 40, ry, pal.c("blue", 4))
        cv.hline(41, 43, ry, pal.c("red", 3))
    # Interior counter & concrete floor ramp
    cv.rect(27, 84, 35, 88, pal.c("steel", 2))
    cv.hline(27, 35, 84, pal.c("cedar", 4))
    cv.rect(18, 89, 45, 91, pal.c("pavement", 2))

    # Left sidewalk hardware props (dx=0, x=2..16): PVC pipe barrel, coiled hoses & paint cans!
    # Upright PVC pipes & wooden shovel handles in blue drum (x=3..9, y=74..85)
    cv.vline(4, 74, 80, pal.c("steel", 6))
    cv.vline(5, 75, 80, pal.c("steel", 4))
    cv.vline(7, 74, 80, pal.c("cedar", 5))
    cv.vline(8, 76, 80, pal.c("blue", 4))
    cv.box(3, 80, 9, 86, pal.c("navy", 0), pal.c("blue", 3))
    cv.hline(4, 8, 81, pal.c("blue", 4))

    # Coiled green & orange garden hoses (x=2..10, y=84..92)
    for dy in range(7):
        for dx in range(7):
            dist = abs(dx - 3) + abs(dy - 3)
            if 2 <= dist <= 4:
                ring = pal.c("green", 4 if dy < 3 else 2) if (dx + dy) % 2 == 0 else pal.c("green", 3)
                cv.px(2 + dx, 85 + dy, ring)
    for dy in range(5):
        for dx in range(5):
            if abs(dx - 2) + abs(dy - 2) in (2, 3):
                cv.px(5 + dx, 87 + dy, pal.c("orange", 4 if dy < 2 else 3))

    # Stacked paint cans (x=10..16, y=83..92): red, blue, yellow cans with silver lids
    cans = [
        (10, 87, "red"),
        (13, 87, "blue"),
        (11, 83, "yellow"),
    ]
    for cx_i, cy_i, cramp in cans:
        cv.box(cx_i, cy_i, cx_i + 3, cy_i + 4, pal.c("steel", 0), pal.c(cramp, 4))
        cv.hline(cx_i + 1, cx_i + 2, cy_i, pal.c("steel", 6))
        cv.px(cx_i + 1, cy_i + 2, pal.c("white", 6))

    # Right sidewalk hardware props (dx=3, x=47..61): Silver A-frame step ladder & red toolbox!
    # Red metal toolbox + stacked grey cement bags (x=47..53, y=84..92)
    cv.box(47, 87, 53, 91, pal.c("concrete", 1), pal.c("concrete", 4))
    cv.hline(48, 52, 89, pal.c("concrete", 2))
    cv.box(48, 83, 53, 86, pal.c("maple", 0), pal.c("red", 3))
    cv.hline(49, 52, 84, pal.c("red", 5))
    cv.hline(50, 51, 82, pal.c("steel", 5))

    # Silver aluminum A-frame step ladder (x=52..61, y=75..92)
    cv.rect(55, 75, 58, 76, pal.c("blue", 4))  # blue top cap
    for step_i, ly in enumerate(range(77, 92)):
        spread = (ly - 77) // 4
        lx = 55 - spread
        rx = 58 + spread
        cv.px(lx, ly, pal.c("steel", 6))
        cv.px(lx + 1, ly, pal.c("steel", 3))
        cv.px(rx, ly, pal.c("steel", 5))
        cv.px(min(62, rx + 1), ly, pal.c("steel", 1))
        if (ly - 77) % 3 == 1 and lx + 2 <= rx - 1:
            cv.hline(lx + 1, rx, ly, pal.c("steel", 5))
            cv.hline(lx + 1, rx, min(92, ly + 1), pal.c("steel", 1))

    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-market.png (96x112, 6x7 tiles): 인정전통시장 (dx=2..3 covered market hall)
# ---------------------------------------------------------------------------
def build_covered_market(pal: PaletteBank) -> Canvas:
    cv = Canvas(96, 112)

    # Ground contact shadow & wide market entrance threshold
    cv.rect(3, 109, 94, 111, pal.c("asphalt", 0))
    cv.rect(2, 106, 93, 109, pal.c("pavement", 2))
    cv.hline(2, 93, 106, pal.c("pavement", 4))

    # 1. Flanking 1-story side-wing flat sangga roofs (left x=2..18, right x=77..93, y=13..45)
    draw_flat_sangga_roof(cv, pal, 2, 13, 19, 45, deck_style="concrete", wall_ramp="concrete")
    draw_flat_sangga_roof(cv, pal, 76, 13, 93, 45, deck_style="concrete", wall_ramp="concrete")

    # Left wing roof vent + crate
    cv.rect(8, 25, 16, 29, pal.c("pavement", 0))
    cv.box(6, 16, 14, 26, pal.c("steel", 0), pal.c("steel", 4))
    cv.hline(7, 13, 17, pal.c("steel", 6))
    cv.box(7, 30, 14, 37, pal.c("wood", 0), pal.c("cedar", 4))
    cv.hline(8, 13, 31, pal.c("cedar", 5))

    # Right wing roof AC + stacked baskets
    cv.rect(81, 25, 90, 29, pal.c("pavement", 0))
    draw_ac_unit(cv, pal, 79, 16, w=11, h=10)
    cv.box(80, 30, 88, 38, pal.c("navy", 0), pal.c("blue", 3))
    cv.hline(81, 87, 31, pal.c("blue", 4))

    # 2. Central Vaulted Translucent Blue-Tinted Polycarbonate Barrel Roof Arch (x=17..78, y=2..46)
    # Arch elevation function across x=17..78 (width 62, center 47.5, rise 12px)
    def arch_rise(x_val: int) -> int:
        u = (x_val - 47.5) / 30.5
        u = max(-1.0, min(1.0, u))
        return int(round(12.0 * math.sqrt(max(0.0, 1.0 - u * u))))

    # Cast shadow from tall central barrel roof onto right wing roof deck!
    for sy in range(16, 42):
        for sx in range(77, 81):
            if cv.get(sx, sy) != TRANSPARENT:
                cv.px(sx, sy, pal.c("pavement", 0))

    # Barrel vault top surface (depth = 31px from rear arch to front arch!)
    vault_depth = 31
    for x in range(17, 79):
        rise = arch_rise(x)
        y_rear = 14 - rise
        y_front = y_rear + vault_depth
        u = (x - 47.5) / 30.5  # -1.0 (left sunlit slope) .. +1.0 (right shaded slope)

        for dy in range(vault_depth + 1):
            y = y_rear + dy
            is_rib = dy in (0, 8, 16, 24, vault_depth)
            is_purlin = x in (17, 26, 36, 47, 48, 59, 69, 78)

            if x in (17, 78) or dy == 0:
                col = pal.c("steel", 1 if x > 48 else 2)
            elif dy == vault_depth:
                col = pal.c("steel", 5 if x < 50 else 4)
            elif x in (47, 48):
                # Raised skylight ridge ventilator cap
                col = pal.c("steel", 6 if x == 47 else 3)
            elif is_rib:
                col = pal.c("steel", 5 if u < 0 else 3)
            elif is_purlin:
                col = pal.c("tile", 4 if u < 0 else 2)
            else:
                # Translucent blue-tinted polycarbonate panels with skylight sheen & subtle truss shadow beneath!
                truss_under = ((x + dy) % 9 == 0) or ((x - dy) % 9 == 0)
                if u < -0.55:
                    col = pal.c("glass", 4 if not truss_under else 3)
                elif u < -0.15:
                    # Sunlit upper-left barrel slope
                    col = pal.c("glass", 6 if (dy % 8 in (2, 3) and not truss_under) else (5 if not truss_under else 4))
                elif u < 0.15:
                    col = pal.c("glass", 5 if not truss_under else 4)
                elif u < 0.55:
                    col = pal.c("glass", 3 if not truss_under else 2)
                else:
                    col = pal.c("blue", 2 if not truss_under else 1)
            cv.px(x, y, col)

        # Front steel arch rim thickness (2px below y_front) + throat under-arch trusses down to y=48
        cv.px(x, y_front + 1, pal.c("steel", 2))
        cv.px(x, y_front + 2, pal.c("steel", 0))
        for ty in range(y_front + 3, 49):
            if (x + ty) % 6 == 0 or (x - ty) % 6 == 0 or x in (26, 37, 47, 48, 58, 69):
                cv.px(x, ty, pal.c("steel", 2 if ty < y_front + 6 else 1))
            else:
                cv.px(x, ty, pal.c("glass", 0))

    # Side gutters where barrel vault meets flanking roofs
    cv.vline(17, 14, 48, pal.c("steel", 4))
    cv.vline(78, 14, 48, pal.c("steel", 2))

    # Flanking upper facade walls above side shop awnings (y=46..61)
    draw_brick_wall(cv, pal, 2, 46, 15, 61)
    draw_brick_wall(cv, pal, 80, 46, 93, 61)

    # 3. Bold Traditional Hangul Archway Banner: 인정전통시장 (x=13..82, y=48..65)
    draw_signband_frame(
        cv,
        pal,
        13,
        48,
        82,
        65,
        outer=pal.c("navy", 0),
        trim_hi=pal.c("yellow", 5),
        trim_lo=pal.c("maple", 4),
        bg_dark=pal.c("navy", 1),
        bg_mid=pal.c("navy", 2),
        bg_hi=pal.c("blue", 2),
    )
    # Traditional Korean dancheong/lattice medallions at banner ends (x=15..17 & x=78..80)
    for mx in (15, 78):
        cv.box(mx, 51, mx + 2, 62, pal.c("maple", 3), pal.c("teal", 3))
        cv.px(mx + 1, 53, pal.c("yellow", 5))
        cv.px(mx + 1, 56, pal.c("red", 4))
        cv.px(mx + 1, 60, pal.c("yellow", 5))

    draw_hangul(
        cv,
        "인정전통시장",
        19,
        51,
        pal.c("white", 6),
        pal.c("yellow", 5),
        pal.c("navy", 0),
        gap=1,
    )

    # 4. Grand Portal Pillars & Wide Dark-Shaded Central Market Entrance (dx=2..3 -> x=32..63, y=66..108)
    # Left & right stone/brick portal columns (x=28..31 and x=64..67)
    for px0 in (28, 64):
        cv.box(px0, 65, px0 + 3, 107, pal.c("stone", 0), pal.c("stone", 3))
        cv.vline(px0 + 1, 66, 106, pal.c("stone", 5))
        # Red/gold traditional market pillar plaque (zero English)
        cv.box(px0 + 1, 71, px0 + 2, 84, pal.c("maple", 2))
        for py in range(73, 83, 2):
            cv.px(px0 + 1, py, pal.c("yellow", 5))

    # Central Covered Market Walkthrough Hall (x=32..63, y=66..108)
    cv.rect(32, 66, 63, 107, pal.c("kuro", 0))

    # Perspective receding roof rafters & warm market lantern garlands inside hall (y=66..79)
    cv.hline(32, 63, 66, pal.c("steel", 1))
    # Festooned colorful traditional streamer flags at entrance ceiling (y=67..70)
    flag_colors = [
        pal.c("red", 4),
        pal.c("yellow", 5),
        pal.c("teal", 4),
        pal.c("pink", 4),
        pal.c("blue", 4),
    ]
    for fx in range(34, 62, 4):
        fc = flag_colors[((fx - 34) // 4) % len(flag_colors)]
        cv.hline(fx, fx + 2, 67, fc)
        cv.px(fx + 1, 68, fc)

    # Receding perspective rows of warm glowing market bulbs leading deep into the hall!
    bulb_pairs = [
        (36, 59, 70, 5),
        (39, 56, 74, 5),
        (42, 53, 78, 4),
        (44, 51, 81, 3),
    ]
    for lx, rx, by, bright in bulb_pairs:
        cv.px(lx, by, pal.c("yellow", bright))
        cv.px(lx + 1, by, pal.c("orange", min(5, bright)))
        cv.px(rx, by, pal.c("yellow", bright))
        cv.px(rx - 1, by, pal.c("orange", min(5, bright)))

    # Receding interior stalls visible along left (x=32..41) & right (x=54..63) walls inside the dark hall
    # Left inner stall awnings & warm lit produce
    cv.rect(32, 74, 39, 77, pal.c("orange", 2))
    cv.rect(32, 78, 38, 92, pal.c("wood", 1))
    cv.rect(33, 83, 38, 86, pal.c("orange", 3))
    cv.rect(39, 79, 43, 81, pal.c("green", 2))
    cv.rect(39, 82, 42, 90, pal.c("kuro", 1))
    cv.rect(39, 85, 42, 87, pal.c("red", 2))

    # Right inner stall awnings & warm lit goods
    cv.rect(56, 74, 63, 77, pal.c("red", 2))
    cv.rect(57, 78, 63, 92, pal.c("wood", 1))
    cv.rect(57, 83, 62, 86, pal.c("yellow", 3))
    cv.rect(52, 79, 56, 81, pal.c("blue", 2))
    cv.rect(53, 82, 56, 90, pal.c("kuro", 1))
    cv.rect(53, 85, 56, 87, pal.c("pink", 3))

    # Deep vanishing point shadow at center back (x=44..51, y=82..91)
    cv.rect(44, 82, 51, 91, pal.c("ink", 0))
    cv.px(46, 85, pal.c("orange", 2))
    cv.px(49, 85, pal.c("yellow", 2))

    # Perspective market aisle floor with central steel drainage grate (x=32..63, y=91..108)
    for fy in range(91, 108):
        depth_step = 0 if fy < 95 else (1 if fy < 101 else 2)
        for fx in range(32, 64):
            if fx in (47, 48):
                # Central market drainage grate
                cv.px(fx, fy, pal.c("steel", 1 if fy % 2 == 0 else 2))
            else:
                cv.px(fx, fy, pal.c("asphalt", depth_step))
    # Stone bollards at outer sides of arcade mouth
    for bx in (32, 62):
        cv.rect(bx, 102, bx + 1, 107, pal.c("stone", 4))
        cv.hline(bx, bx + 1, 103, pal.c("yellow", 4))

    # 5. Left Wing Shopfront (dx=0..1, x=2..27, y=62..107): Dried-Seafood Stall (건어물)
    # Warm orange-and-cream striped awning (x=1..27, y=62..69)
    for ay in range(62, 69):
        dy = ay - 62
        for ax in range(1, 28):
            stripe = ((ax - 1) // 4) % 2 == 0
            if ax in (1, 27) or ay == 68:
                cv.px(ax, ay, pal.c("wood", 0))
            elif stripe:
                cv.px(ax, ay, pal.c("orange", 3 if dy < 2 else 4))
            else:
                cv.px(ax, ay, pal.c("cream", 5 if dy < 2 else 6))

    # Shop recess & hanging rows of dried squid (오징어) + corvina bundles (y=70..83)
    cv.box(2, 70, 27, 106, pal.c("wood", 0), pal.c("wood", 1))
    cv.hline(3, 26, 72, pal.c("cedar", 5))  # bamboo hanging bar
    for sqx in (5, 10, 15, 20, 24):
        # Triangular squid fin + pale-amber oval body + tentacles!
        cv.px(sqx, 73, pal.c("cream", 5))
        cv.hline(sqx - 1, sqx + 1, 74, pal.c("cream", 6))
        for sy in range(75, 79):
            cv.hline(sqx - 1, sqx + 1, sy, pal.c("cream", 4 if sy < 77 else 3))
            cv.px(sqx, sy, pal.c("cedar", 5))
        cv.px(sqx - 1, 79, pal.c("cedar", 4))
        cv.px(sqx + 1, 79, pal.c("cedar", 4))

    # Tilted wooden dried-seafood display bins (y=83..105): silver anchovies, dark kelp, amber pollack!
    cv.box(2, 83, 27, 99, pal.c("wood", 0), pal.c("cedar", 3))
    cv.hline(3, 26, 91, pal.c("wood", 2))
    cv.vline(11, 84, 98, pal.c("wood", 2))
    cv.vline(19, 84, 98, pal.c("wood", 2))

    # Upper bins (y=84..90): Silver anchovies (멸치), golden dried pollack (황태), dark laver (김)
    for by in range(84, 91):
        for bx in range(3, 11):
            cv.px(bx, by, pal.c("coolwhite", 5 if (bx + by) % 2 == 0 else 3))
        for bx in range(12, 19):
            cv.px(bx, by, pal.c("straw", 5 if (bx + by) % 2 == 0 else 3))
        for bx in range(20, 27):
            cv.px(bx, by, pal.c("foliage", 1 if (bx + by) % 3 == 0 else 0))

    # Lower bins (y=92..98): Dried shrimp (건새우 pink/orange), kelp (다시마), small anchovies
    for by in range(92, 99):
        for bx in range(3, 11):
            cv.px(bx, by, pal.c("orange", 5 if (bx + by) % 2 == 0 else 3))
        for bx in range(12, 19):
            cv.px(bx, by, pal.c("midori", 2 if (bx + by) % 2 == 0 else 1))
        for bx in range(20, 27):
            cv.px(bx, by, pal.c("steel", 6 if (bx + by) % 3 == 0 else 4))

    # Woven bamboo baskets & boxes under counter (y=100..106)
    cv.box(4, 100, 13, 106, pal.c("wood", 0), pal.c("straw", 3))
    cv.hline(5, 12, 101, pal.c("straw", 5))
    cv.box(15, 100, 25, 106, pal.c("wood", 0), pal.c("cedar", 4))
    cv.hline(16, 24, 101, pal.c("cedar", 5))

    # 6. Right Wing Shopfront (dx=4..5, x=68..93, y=62..107): Banchan Side-Dish Shop (반찬)
    # Red-and-cream striped awning (x=68..94, y=62..69)
    for ay in range(62, 69):
        dy = ay - 62
        for ax in range(68, 95):
            stripe = ((ax - 68) // 4) % 2 == 0
            if ax in (68, 94) or ay == 68:
                cv.px(ax, ay, pal.c("maple", 0))
            elif stripe:
                cv.px(ax, ay, pal.c("red", 3 if dy < 2 else 4))
            else:
                cv.px(ax, ay, pal.c("cream", 5 if dy < 2 else 6))

    # Bright warm-lit banchan shop recess + glass sneeze guard + stainless counter (y=70..106)
    cv.box(68, 70, 93, 106, pal.c("steel", 0), pal.c("wood", 1))
    # Warm interior light + shelf of pickled jars (장아찌/젓갈 병, y=72..80)
    cv.hline(71, 90, 72, pal.c("yellow", 5))
    cv.hline(70, 91, 80, pal.c("steel", 5))
    for jx, lid_ramp in ((71, "red"), (76, "green"), (81, "red"), (86, "yellow")):
        cv.box(jx, 75, jx + 3, 79, pal.c("glass", 4), pal.c(lid_ramp, 3))
        cv.hline(jx, jx + 3, 75, pal.c(lid_ramp, 5))
        cv.px(jx + 1, 77, pal.c("white", 6))

    # Tilted stainless banchan counter with 2x3 colorful side-dish trays (y=82..98)
    cv.box(68, 82, 93, 98, pal.c("steel", 1), pal.c("steel", 5))
    cv.hline(69, 92, 82, pal.c("glass", 6))  # sneeze-guard top edge

    banchan_grid = [
        # Row 1 (y=84..89): Red kimchi, emerald spinach namul, golden gyeran-mari
        (70, 76, 84, 89, "red", 3, "red", 5),
        (78, 84, 84, 89, "foliage", 4, "foliage", 6),
        (86, 91, 84, 89, "yellow", 4, "yellow", 5),
        # Row 2 (y=91..96): Spicy kkakdugi, glossy kongjaban, stir-fried anchovy/bellflower
        (70, 76, 91, 96, "red", 4, "orange", 4),
        (78, 84, 91, 96, "darkwood", 1, "cha", 5),
        (86, 91, 91, 96, "cream", 5, "orange", 5),
    ]
    for x0_b, x1_b, y0_b, y1_b, r1, i1, r2, i2 in banchan_grid:
        cv.box(x0_b - 1, y0_b - 1, x1_b + 1, y1_b + 1, pal.c("steel", 3))
        for ty in range(y0_b, y1_b + 1):
            for tx in range(x0_b, x1_b + 1):
                cv.px(tx, ty, pal.c(r1, i1) if (tx + ty) % 3 != 0 else pal.c(r2, i2))

    # Clean brushed steel & sanitary tile front skirt under banchan counter (y=99..106)
    cv.box(68, 99, 93, 106, pal.c("steel", 1), pal.c("coolwhite", 4))
    cv.hline(69, 92, 100, pal.c("steel", 6))
    for tx in range(72, 92, 4):
        cv.vline(tx, 101, 105, pal.c("coolwhite", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-cobbler.png (48x64, 3x4 tiles): 구두수선 sidewalk kiosk booth
# ---------------------------------------------------------------------------
def build_cobbler_kiosk(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 64)

    # Ground contact shadow & sidewalk rubber mat
    cv.rect(5, 59, 46, 62, pal.c("asphalt", 0))
    cv.rect(4, 57, 44, 60, pal.c("pavement", 2))

    # 1. Compact Ribbed Blue-Grey Painted Metal Roof in 3/4 view (x=2..45, y=4..21)
    cv.box(2, 4, 45, 21, pal.c("kawara", 0), pal.c("kawara", 4))
    # Rear ridge highlight & sloped standing-seam roof panels
    cv.hline(3, 44, 5, pal.c("kawara", 6))
    for y in range(6, 19):
        for x in range(3, 45):
            if (x - 3) % 5 == 0:
                col = pal.c("kawara", 2)
            elif (x - 3) % 5 == 1:
                col = pal.c("kawara", 6 if y < 12 else 5)
            elif x > 34:
                col = pal.c("kawara", 3)
            else:
                col = pal.c("kawara", 5 if y < 11 else 4)
            cv.px(x, y, col)
    # Front roof overhang fascia lip (y=19..21)
    cv.hline(3, 44, 19, pal.c("kawara", 6))
    cv.hline(3, 44, 20, pal.c("kawara", 2))
    cv.hline(2, 45, 21, pal.c("kawara", 0))

    # Small AC outdoor unit on right side of roof (x=28..40, y=2..12)
    cv.rect(30, 10, 42, 14, pal.c("kawara", 1))
    draw_ac_unit(cv, pal, 28, 2, w=12, h=10)
    cv.hline(23, 28, 10, pal.c("cedar", 5))

    # 2. Crisp Hangul Signband: 구두수선 (x=3..44, y=22..33)
    draw_signband_frame(
        cv,
        pal,
        3,
        22,
        44,
        33,
        outer=pal.c("navy", 0),
        trim_hi=pal.c("coolwhite", 5),
        trim_lo=pal.c("kawara", 4),
        bg_dark=pal.c("navy", 1),
        bg_mid=pal.c("navy", 2),
        bg_hi=pal.c("blue", 2),
    )
    draw_hangul(
        cv,
        "구두수선",
        5,
        24,
        pal.c("white", 6),
        pal.c("yellow", 5),
        pal.c("navy", 0),
        glyph_map=GLYPHS_KIOSK,
        gap=1,
    )

    # 3. Kiosk Painted Steel Body (x=4..43, y=34..58)
    cv.box(4, 34, 43, 58, pal.c("kawara", 0), pal.c("coolwhite", 4))
    # Fluted blue-grey steel lower wainscot (y=49..57)
    for y in range(49, 58):
        for x in range(5, 43):
            rib = (x - 5) % 3
            col = pal.c("kawara", 4 if rib == 0 else (3 if rib == 1 else 2))
            cv.px(x, y, col)
    cv.vline(5, 34, 57, pal.c("coolwhite", 5))
    cv.vline(42, 34, 57, pal.c("kawara", 2))

    # Small blue-and-white visor hood over sliding counter window (x=3..35, y=34..36)
    for x in range(3, 36):
        stripe = ((x - 3) // 3) % 2 == 0
        cv.px(x, 34, pal.c("blue", 3) if stripe else pal.c("white", 6))
        cv.px(x, 35, pal.c("blue", 4) if stripe else pal.c("coolwhite", 5))
        cv.px(x, 36, pal.c("navy", 0))

    # Sliding glass counter window (x=6..34, y=37..48): Hanging Brass Keys & Shoe Polish Jars!
    cv.box(6, 37, 34, 48, pal.c("steel", 0), pal.c("wood", 1))
    cv.hline(7, 33, 37, pal.c("steel", 5))
    cv.vline(20, 38, 47, pal.c("steel", 4))  # sliding sash center bar

    # Left pane (x=7..19, y=38..46): Rack of gleaming hanging brass & silver keys!
    cv.hline(8, 19, 39, pal.c("steel", 4))
    key_cols = [
        (8, "yellow", 5, 4),
        (10, "yellow", 4, 3),
        (12, "steel", 6, 4),
        (14, "yellow", 5, 4),
        (16, "orange", 4, 3),
        (18, "yellow", 5, 4),
    ]
    for kx, kramp, khi, klen in key_cols:
        cv.px(kx, 40, pal.c(kramp, khi))  # key bow head
        cv.px(kx + 1, 40, pal.c(kramp, max(1, khi - 1)))
        for ky in range(41, 41 + klen):
            cv.px(kx, ky, pal.c(kramp, max(2, khi - 1)))
        cv.px(kx + 1, 40 + klen, pal.c(kramp, khi))  # key teeth bit!

    # Right pane (x=21..33, y=38..46): Warm bulb + repaired leather shoes on wooden shelf
    cv.rect(25, 38, 28, 39, pal.c("yellow", 5))
    cv.hline(21, 33, 43, pal.c("cedar", 4))
    # Pair of dark leather dress shoes on shelf (y=41..42)
    cv.rect(22, 41, 25, 42, pal.c("darkwood", 1))
    cv.px(23, 41, pal.c("cha", 4))
    cv.rect(28, 41, 31, 42, pal.c("cha", 2))
    cv.px(29, 41, pal.c("cha", 5))

    # Protruding stainless counter ledge (x=5..35, y=47..49) with colorful shoe polish jars!
    cv.hline(5, 35, 48, pal.c("steel", 6))
    cv.hline(5, 35, 49, pal.c("steel", 2))
    # Tiny shoe polish tins/jars along counter (x=8..32, y=46..47)
    for jx, jramp, jidx in ((8, "kuro", 1), (12, "red", 4), (16, "cha", 3), (23, "blue", 4), (27, "yellow", 4), (31, "kuro", 2)):
        cv.rect(jx, 46, jx + 1, 47, pal.c(jramp, jidx))
        cv.hline(jx, jx + 1, 46, pal.c("white", 5) if jramp != "yellow" else pal.c("red", 3))

    # Narrow booth side door & vertical golden key emblem on right (x=36..42, y=36..57)
    cv.box(36, 36, 42, 57, pal.c("kawara", 0), pal.c("kawara", 3))
    cv.box(37, 38, 41, 45, pal.c("steel", 1), pal.c("glass", 3))
    cv.px(38, 39, pal.c("glass", 6))
    cv.px(37, 48, pal.c("steel", 6))  # door handle
    # Small yellow key icon badge on door panel (no letters)
    cv.box(38, 50, 40, 55, pal.c("blue", 2))
    cv.rect(39, 51, 39, 54, pal.c("yellow", 5))
    cv.px(38, 51, pal.c("yellow", 5))
    cv.px(40, 54, pal.c("yellow", 4))

    # Customer wooden waiting stool & dark rubber mat in front of counter (y=53..60)
    cv.rect(18, 57, 32, 60, pal.c("asphalt", 1))
    cv.box(8, 53, 15, 56, pal.c("wood", 0), pal.c("cedar", 4))
    cv.hline(9, 14, 54, pal.c("cedar", 5))
    cv.vline(9, 57, 60, pal.c("wood", 1))
    cv.vline(14, 57, 60, pal.c("wood", 1))

    return cv


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-bld-kr-fruit.png", (64, 80), build_fruit_shop),
        ("mc-bld-kr-butcher.png", (64, 80), build_butcher_shop),
        ("mc-bld-kr-ricecake.png", (64, 80), build_ricecake_shop),
        ("mc-bld-kr-hardware.png", (64, 96), build_hardware_store),
        ("mc-bld-kr-market.png", (96, 112), build_covered_market),
        ("mc-bld-kr-cobbler.png", (48, 64), build_cobbler_kiosk),
    ]

    passed = 0
    for filename, expected_size, builder in specs:
        out_path = OUT_DIR / filename
        cv = builder(pal)
        assert (cv.w, cv.h) == expected_size, f"Size mismatch for {filename}: {(cv.w, cv.h)} != {expected_size}"
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256[:12]} -> {status}"
        )
        if rep.ok:
            passed += 1

    print(f"Summary: {passed}/{len(specs)} PASS")
    return 0 if passed == len(specs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
