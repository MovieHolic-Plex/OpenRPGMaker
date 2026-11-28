#!/usr/bin/env python3
"""Worker P1-07: Korean Civic & Public Buildings (Carbon Medium 1-pass).

Generates 6 authentic 3/4 top-down Korean civic & public buildings into
tiledata/modern-city/ogv2-phase1-kr-blds/pieces/ locked strictly to fable-city.json.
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
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_left: tuple[int, int, int, int],
        bot_right: tuple[int, int, int, int],
    ) -> None:
        self.hline(x0, x1, y0, top_left)
        self.vline(x0, y0, y1, top_left)
        self.hline(x0, x1, y1, bot_right)
        self.vline(x1, y0, y1, bot_right)

    def glyph(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.set(ox + dx + 1, oy + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set(ox + dx, oy + dy, fg)


# Crisp hand-authored Hangul pixel glyphs (zero English characters)
GLYPHS_9X10: dict[str, list[str]] = {
    "한": [
        "..###..#.",
        "#####..#.",
        ".###...#.",
        "#...#..##",
        "#...#..#.",
        ".###...#.",
        ".#.....#.",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "솔": [
        "...###...",
        "..##.##..",
        ".##...##.",
        "##..#..##",
        "#########",
        ".#######.",
        ".......#.",
        ".#######.",
        ".#.......",
        ".#######.",
    ],
    "은": [
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
        ".........",
        "#########",
        ".#.......",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "행": [
        ".###.#..#",
        "#####.#.#",
        ".###..###",
        "#...#.#.#",
        ".###..#.#",
        "......#.#",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "버": [
        "#...#..#.",
        "#...#..#.",
        "#...#..#.",
        "#####..#.",
        "#...####.",
        "#...#..#.",
        "#...#..#.",
        "#####..#.",
        ".......#.",
        ".......#.",
    ],
    "들": [
        ".#######.",
        ".#.......",
        ".#######.",
        ".........",
        "#########",
        ".#######.",
        ".......#.",
        ".#######.",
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
    ],
    "체": [
        ".###..#.#",
        "#####.#.#",
        "..#...#.#",
        "..#...#.#",
        ".#.#.###.",
        ".#.#..#.#",
        "#...#.#.#",
        "#...#.#.#",
        "......#.#",
        "......#.#",
    ],
    "국": [
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
        "#########",
        "....#....",
        "....#....",
        ".#######.",
        ".......#.",
        ".......#.",
    ],
    "지": [
        "......#..",
        "#####.#..",
        "..#...#..",
        "..#...#..",
        ".#.#..#..",
        ".#.#..#..",
        "#...#.#..",
        "#...#.#..",
        "......#..",
        "......#..",
    ],
    "구": [
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
        ".......#.",
        "#########",
        "....#....",
        "....#....",
        "....#....",
        "....#....",
    ],
    "대": [
        ".....#..#",
        "####.#..#",
        "#....#..#",
        "#....#..#",
        "#....####",
        "#....#..#",
        "#....#..#",
        "#....#..#",
        "####.#..#",
        ".....#..#",
    ],
}

GLYPHS_9X9: dict[str, list[str]] = {
    "소": [
        "....#....",
        "...###...",
        "..##.##..",
        ".##...##.",
        "##.....##",
        "....#....",
        "....#....",
        "#########",
        ".........",
    ],
    "아": [
        "......#..",
        ".###..#..",
        "#...#.#..",
        "#...#.#..",
        "#...#.###",
        "#...#.#..",
        "#...#.#..",
        ".###..#..",
        "......#..",
    ],
    "과": [
        "#####..#.",
        "....#..#.",
        "....#..#.",
        "..#.#..#.",
        "..#....##",
        "######.#.",
        ".......#.",
        ".......#.",
        ".......#.",
    ],
    "내": [
        ".....#..#",
        "#....#..#",
        "#....#..#",
        "#....#..#",
        "#....####",
        "#....#..#",
        "####.#..#",
        ".....#..#",
        ".....#..#",
    ],
    "의": [
        "..###..#.",
        ".#...#.#.",
        ".#...#.#.",
        ".#...#.#.",
        "..###..#.",
        ".......#.",
        "######.#.",
        ".......#.",
        ".......#.",
    ],
    "원": [
        "..###..#.",
        ".#...#.#.",
        "..###..#.",
        ".......#.",
        "######.#.",
        "...#.###.",
        ".#.#...#.",
        ".#.......",
        ".#######.",
    ],
    "행": [
        ".###.#..#",
        "#####.#.#",
        ".###..###",
        "#...#.#.#",
        ".###..#.#",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "정": [
        "#####..#.",
        "..#....#.",
        ".#.#.###.",
        "#...#..#.",
        "#...#..#.",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ],
    "복": [
        ".#.....#.",
        ".#######.",
        ".#.....#.",
        ".#######.",
        "....#....",
        "#########",
        ".#######.",
        ".......#.",
        ".......#.",
    ],
    "지": [
        "......#..",
        "#####.#..",
        "..#...#..",
        ".#.#..#..",
        ".#.#..#..",
        "#...#.#..",
        "#...#.#..",
        "......#..",
        "......#..",
    ],
    "센": [
        "..#...#.#",
        "..#...#.#",
        ".#.#..#.#",
        ".#.####.#",
        "#...#.#.#",
        "#...#.#.#",
        ".#.......",
        ".#.......",
        ".#######.",
    ],
    "터": [
        ".......#.",
        "#####..#.",
        "#......#.",
        "#......#.",
        "####.###.",
        "#......#.",
        "#......#.",
        "#####..#.",
        ".......#.",
    ],
}

GLYPHS_SMALL: dict[str, list[str]] = {
    "공": [
        ".#####.",
        ".....#.",
        "...#...",
        "#######",
        "..###..",
        ".#...#.",
        "..###..",
    ],
    "중": [
        ".#####.",
        "..#.#..",
        "#.....#",
        "#######",
        "..###..",
        ".#...#.",
        "..###..",
    ],
    "화": [
        ".#..#.",
        "###.#.",
        ".#..##",
        ".#..#.",
        "###.#.",
        "....#.",
    ],
    "장": [
        "###.#.",
        ".#..##",
        "#.#.#.",
        ".####.",
        "#...#.",
        ".###..",
    ],
    "실": [
        ".#..#.",
        "#.#.#.",
        "#####.",
        "....#.",
        "#####.",
        "#...#.",
    ],
}


def draw_ashlar_wall(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[tuple[int, int, int, int]],
    *,
    course_h: int = 5,
    block_w: int = 8,
    base_idx: int = 5,
) -> None:
    """Textured stone/granite ashlar wall with subtle mortar joints & top-left lighting."""
    mid = ramp[base_idx]
    hi = ramp[min(len(ramp) - 1, base_idx + 1)]
    lo = ramp[max(0, base_idx - 1)]
    mortar = ramp[max(0, base_idx - 2)]
    edge_dark = ramp[1]
    outline = ramp[0]

    c.rect(x0, y0, x1, y1, mid)
    row_i = 0
    for y in range(y0, y1 + 1):
        rel = (y - y0) % course_h
        if rel == 0 and y > y0:
            c.hline(x0 + 1, x1 - 1, y, lo)
            row_i += 1
        elif rel == 1:
            c.hline(x0 + 1, x1 - 1, y, hi)
        offset = (row_i * (block_w // 2)) % block_w
        for x in range(x0 + 2 + offset, x1 - 1, block_w):
            if rel != 0:
                c.set(x, y, lo if (x + y) % 3 else mortar)
                if x + 1 < x1 - 1 and rel == 1:
                    c.set(x + 1, y, hi)
    # Left sunlit vertical highlight & right shaded vertical return
    c.vline(x0, y0, y1, edge_dark)
    c.vline(x0 + 1, y0, y1, hi)
    c.vline(x1 - 1, y0, y1, lo)
    c.vline(x1, y0, y1, outline)


def draw_brick_wall(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    """Warm Korean red-brick running-bond wall with subtle brick variation & mortar."""
    br = R["brick"]
    st = R["stone"]
    c.rect(x0, y0, x1, y1, br[4])
    for y in range(y0, y1 + 1):
        rel = (y - y0) % 3
        course = (y - y0) // 3
        if rel == 2:
            for x in range(x0 + 1, x1):
                c.set(x, y, st[4] if (x + course) % 4 == 0 else br[2])
        else:
            off = (course % 2) * 3
            for x in range(x0 + 1, x1):
                if (x - x0 - off) % 6 == 0:
                    c.set(x, y, st[4] if rel == 0 else br[2])
                else:
                    tone = br[5] if (rel == 0 and (x + course) % 5 != 0) else br[4]
                    if (x * 7 + course * 3) % 11 == 0:
                        tone = br[3]
                    c.set(x, y, tone)
    c.vline(x0, y0, y1, br[1])
    c.vline(x0 + 1, y0, y1, br[5])
    c.vline(x1 - 1, y0, y1, br[2])
    c.vline(x1, y0, y1, br[0])


def draw_34_roof(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    parapet_ramp: list[tuple[int, int, int, int]],
    deck_style: str = "concrete",
) -> tuple[int, int, int, int]:
    """Authentic 3/4 top-down flat roof with 4-sided parapet, deck grid, scuppers & cornice."""
    pr = parapet_ramp
    p_hi = pr[-1]
    p_sub = pr[-2]
    # Outer parapet walls
    c.rect(x0, y0, x1, y1, pr[min(4, len(pr) - 2)])
    # Top parapet rim (back wall)
    c.hline(x0, x1, y0, pr[1])
    c.hline(x0 + 1, x1 - 1, y0 + 1, p_hi)
    c.hline(x0 + 2, x1 - 2, y0 + 2, pr[min(4, len(pr) - 2)])
    c.hline(x0 + 3, x1 - 3, y0 + 3, pr[2])
    # Left & right side parapet tops
    c.vline(x0, y0 + 1, y1 - 4, pr[1])
    c.vline(x0 + 1, y0 + 1, y1 - 4, p_hi)
    c.vline(x0 + 2, y0 + 2, y1 - 4, pr[min(4, len(pr) - 2)])
    c.vline(x0 + 3, y0 + 3, y1 - 4, pr[2])

    c.vline(x1 - 3, y0 + 3, y1 - 4, p_sub)
    c.vline(x1 - 2, y0 + 2, y1 - 4, pr[min(4, len(pr) - 2)])
    c.vline(x1 - 1, y0 + 1, y1 - 4, pr[2])
    c.vline(x1, y0 + 1, y1 - 4, pr[0])

    dx0, dy0, dx1, dy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 5
    if deck_style == "urethane":
        md = R["midori"]
        gr = R["green"]
        c.rect(dx0, dy0, dx1, dy1, md[4])
        # Top/left inner parapet shadow onto green urethane deck
        c.hline(dx0, dx1, dy0, md[2])
        c.hline(dx0, dx1, dy0 + 1, md[3])
        c.vline(dx0, dy0, dy1, md[2])
        c.vline(dx0 + 1, dy0, dy1, md[3])
        for gy in range(dy0 + 5, dy1, 6):
            c.hline(dx0 + 2, dx1 - 1, gy, md[3])
        for gx in range(dx0 + 8, dx1, 10):
            c.vline(gx, dy0 + 2, dy1 - 1, md[3])
        for gy in range(dy0 + 3, dy1, 6):
            for gx in range(dx0 + 4, dx1 - 2, 10):
                c.set(gx, gy, gr[4])
    else:
        pv = R["pavement"]
        c.rect(dx0, dy0, dx1, dy1, pv[4])
        c.hline(dx0, dx1, dy0, pv[1])
        c.hline(dx0, dx1, dy0 + 1, pv[2])
        c.vline(dx0, dy0, dy1, pv[1])
        c.vline(dx0 + 1, dy0, dy1, pv[2])
        for gy in range(dy0 + 5, dy1, 6):
            c.hline(dx0 + 2, dx1 - 1, gy, pv[3])
            if gy + 1 <= dy1:
                c.hline(dx0 + 2, dx1 - 1, gy + 1, pv[5])
        for gx in range(dx0 + 8, dx1, 9):
            c.vline(gx, dy0 + 2, dy1 - 1, pv[3])

    # Scupper drains at front deck corners
    c.rect(dx0 + 2, dy1 - 1, dx0 + 3, dy1, R["kuro"][0])
    c.rect(dx1 - 3, dy1 - 1, dx1 - 2, dy1, R["kuro"][0])

    # Front parapet & overhanging cornice
    cy = y1 - 4
    c.hline(x0, x1, cy, pr[2])
    c.hline(x0 - 1, x1 + 1, cy + 1, p_hi)
    c.hline(x0 - 1, x1 + 1, cy + 2, p_sub)
    c.hline(x0, x1, cy + 3, pr[2])
    c.hline(x0, x1, cy + 4, pr[0])
    c.set(x0 - 1, cy + 1, pr[2])
    c.set(x0 - 1, cy + 2, pr[1])
    c.set(x1 + 1, cy + 1, pr[3])
    c.set(x1 + 1, cy + 2, pr[0])
    return dx0, dy0, dx1, dy1


def draw_hvac_unit(c: Canvas, x: int, y: int, w: int = 13, h: int = 9) -> None:
    """Crisp Korean rooftop AC outdoor fan unit with shadow."""
    cw = R["coolwhite"]
    kr = R["kuro"]
    # Cast shadow to bottom-right
    c.rect(x + 2, y + 2, x + w + 1, y + h + 1, R["pavement"][1])
    # Body
    c.rect(x, y, x + w - 1, y + h - 1, cw[4])
    c.hline(x, x + w - 1, y, kr[1])
    c.hline(x + 1, x + w - 2, y + 1, cw[5])
    c.vline(x, y, y + h - 1, kr[1])
    c.vline(x + w - 1, y, y + h - 1, kr[0])
    c.hline(x, x + w - 1, y + h - 1, kr[0])
    # Circular fan grille on left
    fx, fy = x + 2, y + 2
    c.rect(fx, fy, fx + 4, fy + 4, kr[1])
    c.set(fx, fy, cw[3])
    c.set(fx + 4, fy, cw[3])
    c.set(fx, fy + 4, cw[3])
    c.set(fx + 4, fy + 4, cw[3])
    c.set(fx + 2, fy + 2, cw[3])
    # Right louver slots & blue status indicator
    if w >= 12:
        c.set(x + w - 3, y + 2, R["blue"][3])
        for ly in range(y + 4, y + h - 2, 2):
            c.hline(x + 8, x + w - 3, ly, cw[1])


def draw_solar_panel(c: Canvas, x: int, y: int, w: int = 18, h: int = 12) -> None:
    """3/4 tilted rooftop photovoltaic panel rack with steel frame & shadow."""
    bl = R["blue"]
    cw = R["coolwhite"]
    st = R["steel"]
    c.rect(x + 2, y + 3, x + w + 1, y + h + 2, R["pavement"][1])
    # Legs at front
    c.vline(x + 2, y + h - 1, y + h + 1, st[1])
    c.vline(x + w - 3, y + h - 1, y + h + 1, st[1])
    # Frame
    c.rect(x, y, x + w - 1, y + h - 1, st[5])
    c.box_outline(x, y, x + w - 1, y + h - 1, st[2], st[0])
    # Cells
    c.rect(x + 1, y + 1, x + w - 2, y + h - 2, bl[2])
    for gx in range(x + 1, x + w - 2):
        for gy in range(y + 1, y + h - 2):
            if gx + gy - x - y < 5:
                c.set(gx, gy, bl[4])
            elif gx + gy - x - y < 10:
                c.set(gx, gy, bl[3])
            elif gx + gy - x - y > 18:
                c.set(gx, gy, bl[1])
    # Cell grid lines
    c.hline(x + 1, x + w - 2, y + h // 2, cw[4])
    for gx in range(x + 5, x + w - 2, 5):
        c.vline(gx, y + 1, y + h - 2, cw[4])


def draw_window_bay(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    frame_ramp: list[tuple[int, int, int, int]] | None = None,
    glass_mode: str = "blue",
    mullions: int = 2,
    sill: bool = True,
    blinds: bool = False,
    cross_decal: bool = False,
    frosted_bottom: int = 0,
) -> None:
    """Detailed recessed window with frame, sky reflection, mullions & optional interior detail."""
    fr = frame_ramp or R["steel"]
    gl = R["glass"] if glass_mode == "cyan" else R["blue"]
    # Outer reveal & frame
    c.rect(x0, y0, x1, y1, fr[5])
    c.hline(x0, x1, y0, fr[1])
    c.vline(x0, y0, y1, fr[1])
    c.vline(x1, y0, y1, fr[0])
    c.hline(x0, x1, y1, fr[2])

    gx0, gy0, gx1, gy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    for y in range(gy0, gy1 + 1):
        t = (y - gy0) / max(1, gy1 - gy0)
        tone = gl[2] if t < 0.35 else (gl[3] if t < 0.75 else gl[4])
        c.hline(gx0, gx1, y, tone)

    # Diagonal white/cyan sky reflection streaks
    for d in range(min(9, gx1 - gx0)):
        rx, ry = gx0 + 1 + d, gy0 + 4 - (d // 2)
        if gx0 <= rx <= gx1 and gy0 <= ry <= gy1:
            c.set(rx, ry, R["white"][6])
        if gx0 <= rx <= gx1 and gy0 <= ry + 1 <= gy1:
            c.set(rx, ry + 1, R["glass"][5])
        rx2, ry2 = gx0 + 5 + d, gy0 + 6 - (d // 2)
        if gx0 <= rx2 <= gx1 and gy0 <= ry2 <= gy1:
            c.set(rx2, ry2, R["glass"][6])

    if blinds:
        for by in range(gy0 + 1, gy0 + min(5, gy1 - gy0), 2):
            c.hline(gx0 + 1, gx1 - 1, by, R["coolwhite"][4])

    if frosted_bottom > 0:
        fy0 = max(gy0, gy1 - frosted_bottom + 1)
        c.rect(gx0, fy0, gx1, gy1, R["coolwhite"][5])
        c.hline(gx0, gx1, fy0, R["coolwhite"][3])
        for fx in range(gx0 + 1, gx1, 3):
            if fy0 + 1 <= gy1:
                c.set(fx, fy0 + 1, R["coolwhite"][4])

    if cross_decal:
        cx, cy = (gx0 + gx1) // 2, (gy0 + gy1) // 2 - 1
        c.rect(cx - 3, cy - 3, cx + 3, cy + 3, R["white"][6])
        c.set(cx - 3, cy - 3, gl[3])
        c.set(cx + 3, cy - 3, gl[3])
        c.set(cx - 3, cy + 3, gl[3])
        c.set(cx + 3, cy + 3, gl[3])
        c.hline(cx - 2, cx + 2, cy, R["green"][2])
        c.vline(cx, cy - 2, cy + 2, R["green"][2])

    # Vertical mullions
    if mullions >= 2:
        w_inner = gx1 - gx0 + 1
        for m in range(1, mullions):
            mx = gx0 + (w_inner * m) // mullions
            c.vline(mx, gy0, gy1, fr[4])
            if mx + 1 <= gx1:
                c.vline(mx + 1, gy0, gy1, fr[1])

    if sill and y1 + 1 < c.h:
        c.hline(x0 - 1, x1 + 1, y1 + 1, R["white"][5])
        if y1 + 2 < c.h:
            c.hline(x0 - 1, x1 + 1, y1 + 2, R["stone"][2])


def draw_planter(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Granite sidewalk planter box with lush green foliage."""
    fl = R["foliage"]
    st = R["stone"]
    bush_y1 = y0 + (y1 - y0) // 2
    for y in range(y0, bush_y1 + 1):
        for x in range(x0 + 1, x1):
            if (y == y0 and (x == x0 + 1 or x == x1 - 1)):
                continue
            tone = fl[5] if (x + y) % 3 == 0 else (fl[4] if y < bush_y1 else fl[2])
            if x == x1 - 1 or y == bush_y1:
                tone = fl[2]
            c.set(x, y, tone)
    c.rect(x0, bush_y1 + 1, x1, y1, st[5])
    c.hline(x0, x1, bush_y1 + 1, st[6])
    c.hline(x0, x1, y1, st[1])
    c.vline(x0, bush_y1 + 1, y1, st[2])
    c.vline(x1, bush_y1 + 1, y1, st[0])


def draw_double_glass_doors(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    stripe_color: tuple[int, int, int, int],
    frame_ramp: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """Automatic double sliding glass entrance doors aligned to exact tile columns."""
    fr = frame_ramp or R["steel"]
    gl = R["glass"]
    c.rect(x0, y0, x1, y1, fr[2])
    c.box_outline(x0, y0, x1, y1, fr[4], fr[0])
    # Top auto-door sensor bar
    mid_x = (x0 + x1) // 2
    c.rect(mid_x - 4, y0, mid_x + 4, y0 + 1, R["kuro"][1])
    c.set(mid_x, y0 + 1, R["green"][4])

    # Left & right door leaves
    lx0, lx1 = x0 + 2, mid_x - 1
    rx0, rx1 = mid_x + 1, x1 - 2
    gy0, gy1 = y0 + 2, y1 - 2
    for dx0, dx1 in ((lx0, lx1), (rx0, rx1)):
        for y in range(gy0, gy1 + 1):
            tone = gl[1] if y > gy0 + (gy1 - gy0) * 2 // 3 else gl[2]
            c.hline(dx0, dx1, y, tone)
        # Specular sheen
        for d in range(min(5, dx1 - dx0)):
            c.set(dx0 + 1 + d, gy0 + 4 - d // 2, gl[5])
            c.set(dx0 + 1 + d, gy0 + 5 - d // 2, gl[4])
        # Safety band across middle
        sy = (gy0 + gy1) // 2 + 1
        c.hline(dx0, dx1, sy, stripe_color)
        c.hline(dx0, dx1, sy + 1, R["white"][5])
        # Vertical door push/sensor bar
    c.vline(mid_x - 1, gy0, gy1, fr[4])
    c.vline(mid_x, gy0, gy1, fr[0])
    c.vline(lx1 - 1, sy - 2, sy + 3, R["white"][6])
    c.vline(rx0 + 1, sy - 2, sy + 3, R["white"][6])
    # Dark entrance mat at threshold
    c.rect(x0 + 1, y1 - 1, x1 - 1, y1, R["asphalt"][0])


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-bank.png (96x128, 6x8 tiles) — 한솔은행
# ---------------------------------------------------------------------------
def build_bank() -> Image.Image:
    c = Canvas(96, 128)
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    pv = R["pavement"]

    # Right & bottom ground contact shadow
    c.rect(92, 12, 94, 127, pv[1])
    c.rect(4, 126, 94, 127, pv[0])

    # 3/4 Granite Parapet Roof (y=6..37, 32px)
    dx0, dy0, dx1, dy1 = draw_34_roof(c, 3, 6, 91, 37, cw, deck_style="concrete")
    # Rooftop skylight / elevator bulkhead on left + twin industrial HVAC chillers on right
    c.rect(12, 11, 34, 24, pv[1])  # shadow
    c.rect(10, 8, 32, 22, cw[4])
    c.box_outline(10, 8, 32, 22, cw[5], st[1])
    draw_window_bay(c, 12, 10, 30, 20, frame_ramp=st, glass_mode="blue", mullions=3, sill=False)
    draw_hvac_unit(c, 44, 9, 16, 10)
    draw_hvac_unit(c, 64, 13, 16, 10)
    # Ductwork connecting chillers to roof curb
    c.rect(48, 20, 62, 23, st[4])
    c.hline(48, 62, 20, st[5])
    c.hline(48, 62, 23, st[1])

    # Facade body (y=38..125): Crisp pale granite stone cladding
    draw_ashlar_wall(c, 3, 38, 91, 125, cw, course_h=5, block_w=9, base_idx=4)
    # Vertical granite pilasters at corners and between bays
    for px0, px1 in ((3, 7), (32, 35), (59, 62), (87, 91)):
        c.rect(px0 + 1, 38, px1 - 1, 83, wh[5])
        c.vline(px0, 38, 83, cw[2])
        c.vline(px1, 38, 83, cw[1])

    # 3F reflective blue curtain-wall windows (y=41..58)
    for wx0, wx1 in ((9, 30), (37, 57), (64, 85)):
        draw_window_bay(c, wx0, 41, wx1, 57, frame_ramp=st, glass_mode="blue", mullions=3, blinds=True)

    # Spandrel molding between 3F and 2F
    c.hline(3, 91, 60, cw[2])
    c.hline(3, 91, 61, wh[6])
    c.hline(3, 91, 62, cw[3])

    # 2F reflective blue curtain-wall windows (y=64..80)
    for wx0, wx1 in ((9, 30), (37, 57), (64, 85)):
        draw_window_bay(c, wx0, 64, wx1, 80, frame_ramp=st, glass_mode="cyan", mullions=3, frosted_bottom=3)

    # Signature Royal-Blue Hangul Signband: 한솔은행 (y=84..97)
    c.rect(3, 84, 91, 97, nv[1])
    c.rect(5, 85, 89, 96, bl[2])
    c.box_outline(4, 84, 90, 97, cw[5], nv[0])
    c.hline(5, 89, 85, bl[4])
    c.hline(5, 89, 96, nv[1])

    # Left bank coin/leaf emblem (x=9..19, y=86..95)
    c.rect(10, 87, 18, 94, R["yellow"][4])
    c.set(10, 87, bl[2])
    c.set(18, 87, bl[2])
    c.set(10, 94, bl[2])
    c.set(18, 94, bl[2])
    c.rect(12, 89, 16, 92, bl[2])
    c.hline(13, 15, 90, wh[6])
    c.hline(13, 15, 91, R["glass"][5])

    # Crisp Hangul "한솔은행" (4 chars, x=24..67, y=86..95)
    hx = 24
    for ch in "한솔은행":
        c.glyph(hx, 86, GLYPHS_9X10[ch], wh[6], shadow=nv[0])
        hx += 11

    # Right decorative royal-gold & cyan bar motif (x=72..86)
    c.rect(73, 88, 85, 89, R["yellow"][4])
    c.rect(73, 91, 85, 92, R["glass"][6])
    c.rect(77, 94, 85, 94, bl[4])

    # 1F Ground Floor (y=98..125)
    # Central entrance strictly at dx=2..3 -> x=32..63!
    # Brushed steel entrance canopy above dx=2..3
    c.rect(30, 98, 65, 101, st[5])
    c.hline(30, 65, 98, wh[6])
    c.hline(30, 65, 101, st[1])
    for lx in (36, 47, 58):
        c.hline(lx, lx + 2, 101, R["yellow"][5])

    draw_double_glass_doors(c, 32, 102, 63, 124, bl[3], frame_ramp=st)
    # Granite threshold step at dx=2..3
    c.rect(31, 124, 64, 126, cw[5])
    c.hline(31, 64, 124, wh[6])
    c.hline(31, 64, 126, pv[1])

    # Left 1F (dx=0..1, x=6..29): Illuminated Cash-Dispenser Booth (zero English!)
    c.rect(6, 100, 29, 123, st[2])
    c.box_outline(6, 100, 29, 123, cw[4], st[0])
    # Royal-blue illuminated booth header with Korean coin/card symbol
    c.rect(7, 101, 28, 105, bl[2])
    c.hline(7, 28, 101, bl[4])
    c.rect(9, 102, 12, 104, R["yellow"][4])  # card icon
    c.hline(15, 25, 102, wh[6])
    c.hline(15, 22, 104, R["glass"][6])
    # Lit interior with 2 cash-dispenser terminals
    c.rect(7, 106, 28, 122, R["glass"][5])
    for tx in (9, 19):
        c.rect(tx, 108, tx + 7, 122, st[4])
        c.box_outline(tx, 108, tx + 7, 122, st[5], st[1])
        c.rect(tx + 1, 110, tx + 6, 114, bl[4])  # glowing screen
        c.hline(tx + 2, tx + 5, 111, wh[6])
        c.hline(tx + 1, tx + 6, 116, st[1])  # cash slot
        c.set(tx + 5, 118, R["green"][4])  # card slot LED

    # Right 1F (dx=4..5, x=66..88): Bank showcase window + financial posters + planter
    draw_window_bay(c, 66, 101, 88, 118, frame_ramp=st, glass_mode="cyan", mullions=1, sill=True)
    # Hanging financial rate notice posters inside right window
    c.rect(69, 104, 75, 113, wh[6])
    c.hline(70, 74, 105, bl[3])
    c.hline(70, 74, 108, R["yellow"][3])
    c.hline(70, 73, 110, st[3])
    c.rect(78, 104, 84, 113, R["cream"][6])
    c.hline(79, 83, 105, R["green"][3])
    c.hline(79, 83, 108, bl[3])
    c.hline(79, 82, 110, st[3])
    draw_planter(c, 68, 118, 87, 125)

    # Dark granite base plinth left
    c.rect(3, 123, 30, 125, st[2])
    c.hline(3, 30, 123, st[3])
    return c.im


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-clinic.png (80x112, 5x7 tiles) — 소아과 / 내과의원
# ---------------------------------------------------------------------------
def build_clinic() -> Image.Image:
    c = Canvas(80, 112)
    cr = R["cream"]
    wh = R["white"]
    gr = R["green"]
    bl = R["blue"]
    tl = R["teal"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground & right contact shadow
    c.rect(76, 10, 78, 111, pv[1])
    c.rect(4, 110, 78, 111, pv[0])

    # 3/4 Korean Green Urethane Roof (y=5..33, 29px)
    draw_34_roof(c, 3, 5, 75, 33, R["concrete"], deck_style="urethane")
    # Small rooftop stairwell penthouse on left-back + 2 HVAC units on right
    c.rect(12, 7, 29, 21, R["midori"][1])  # shadow on green deck
    c.rect(10, 2, 26, 19, cr[4])
    c.box_outline(10, 2, 26, 19, cr[6], R["stone"][1])
    c.rect(9, 1, 27, 4, st[4])  # stairwell cap
    c.hline(9, 27, 1, st[2])
    c.hline(10, 26, 2, st[6])
    c.rect(15, 7, 21, 18, st[3])  # steel roof door
    c.box_outline(15, 7, 21, 18, st[1], st[0])
    c.set(20, 13, wh[6])
    draw_hvac_unit(c, 40, 8, 13, 9)
    draw_hvac_unit(c, 56, 12, 13, 9)

    # Warm cream/ivory tile facade (y=34..109)
    draw_ashlar_wall(c, 3, 34, 75, 109, cr, course_h=5, block_w=8, base_idx=5)

    # 3F Pediatric Clinic Signband: 소아과 (y=36..47)
    c.rect(5, 36, 73, 47, wh[6])
    c.box_outline(5, 36, 73, 47, tl[3], tl[1])
    c.hline(6, 72, 46, R["yellow"][4])
    # Green medical cross on left (x=8..16, y=38..44)
    c.rect(8, 38, 16, 45, gr[3])
    c.hline(10, 14, 41, wh[6])
    c.hline(10, 14, 42, wh[6])
    c.vline(12, 39, 44, wh[6])
    # Hangul "소아과" (x=21..53, y=37..45)
    hx = 21
    for ch in "소아과":
        c.glyph(hx, 37, GLYPHS_9X9[ch], bl[2], shadow=wh[3])
        hx += 11
    # Friendly yellow star/heart pediatric icon on right (x=59..68)
    c.rect(61, 39, 67, 44, R["yellow"][4])
    c.set(61, 39, wh[6])
    c.set(67, 39, wh[6])
    c.set(64, 38, R["orange"][3])
    c.hline(62, 66, 41, R["orange"][4])

    # 3F Pediatric Clinic Windows (y=49..58)
    for wx0, wx1 in ((7, 25), (30, 48), (53, 71)):
        draw_window_bay(c, wx0, 49, wx1, 58, frame_ramp=R["coolwhite"], glass_mode="cyan", mullions=2)
        # Warm yellow curtain valance inside pediatric windows
        c.hline(wx0 + 2, wx1 - 2, 50, R["yellow"][4])

    # 2F Internal Medicine Signband: 내과의원 (y=61..72)
    c.rect(5, 61, 73, 72, gr[2])
    c.box_outline(5, 61, 73, 72, gr[4], gr[0])
    # Left white cross badge
    c.rect(8, 63, 16, 70, wh[6])
    c.hline(10, 14, 66, gr[2])
    c.hline(10, 14, 67, gr[2])
    c.vline(12, 64, 69, gr[2])
    # Hangul "내과의원" (4 chars, x=21..63)
    hx = 21
    for ch in "내과의원":
        c.glyph(hx, 62, GLYPHS_9X9[ch], wh[6], shadow=gr[0])
        hx += 11
    # Right pulse bar accent
    c.hline(65, 70, 66, gr[5])
    c.hline(65, 68, 68, wh[6])

    # 2F Clinic Windows with medical cross decals (y=74..84)
    draw_window_bay(c, 7, 74, 37, 84, frame_ramp=R["coolwhite"], glass_mode="cyan", mullions=3, cross_decal=True, frosted_bottom=2)
    draw_window_bay(c, 41, 74, 71, 84, frame_ramp=R["coolwhite"], glass_mode="cyan", mullions=3, cross_decal=True, frosted_bottom=2)

    # 1F Awning & Clean Clinic Entrance at dx=2 (x=32..47)
    c.rect(4, 87, 74, 90, tl[2])
    c.hline(4, 74, 87, tl[4])
    c.hline(4, 74, 90, tl[0])

    # Central glass entrance strictly at dx=2 -> x=32..47!
    draw_double_glass_doors(c, 32, 91, 47, 108, gr[3], frame_ramp=R["coolwhite"])
    c.rect(31, 108, 48, 110, R["coolwhite"][5])
    c.hline(31, 48, 108, wh[6])

    # Left 1F (dx=0..1, x=6..29): Floor directory plaque + bright waiting room window
    c.rect(6, 93, 13, 105, wh[6])
    c.box_outline(6, 93, 13, 105, st[3], st[1])
    c.hline(8, 11, 95, bl[3])
    c.hline(8, 11, 98, gr[3])
    c.hline(8, 11, 101, tl[3])
    draw_window_bay(c, 15, 93, 29, 105, frame_ramp=R["coolwhite"], glass_mode="cyan", mullions=1, frosted_bottom=3)

    # Right 1F (dx=3..4, x=50..72): Consultation frosted window + green shrub planter
    draw_window_bay(c, 50, 93, 71, 103, frame_ramp=R["coolwhite"], glass_mode="cyan", mullions=2, cross_decal=True)
    draw_planter(c, 52, 103, 72, 109)

    c.rect(3, 107, 30, 109, R["stone"][3])
    return c.im


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-jumin.png (96x128, 6x8 tiles) — 행정복지센터
# ---------------------------------------------------------------------------
def build_jumin() -> Image.Image:
    c = Canvas(96, 128)
    kn = R["kinari"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    pv = R["pavement"]

    # Right & bottom ground contact shadow
    c.rect(92, 12, 94, 127, pv[1])
    c.rect(4, 126, 94, 127, pv[0])

    # 3/4 Civic Roof (y=6..37, 32px) with Solar Panels & Taegeukgi Flagpole!
    draw_34_roof(c, 3, 6, 91, 37, kn, deck_style="concrete")
    draw_solar_panel(c, 9, 9, 20, 12)
    draw_solar_panel(c, 32, 9, 20, 12)
    draw_hvac_unit(c, 71, 10, 14, 9)

    # Flagpole flying crisp Korean Taegeukgi flag (x=57..71, y=2..30)
    c.rect(58, 28, 64, 30, pv[1])  # base shadow
    c.rect(56, 26, 60, 29, st[4])  # pedestal
    c.vline(58, 2, 27, st[6])
    c.vline(59, 3, 27, st[2])
    c.set(58, 1, R["yellow"][4])  # gold finial
    # Taegeukgi cloth waving right (x=60..71, y=3..11)
    c.rect(60, 3, 71, 10, wh[6])
    c.hline(60, 71, 3, cw[3])
    c.hline(60, 71, 10, cw[2])
    c.vline(71, 3, 10, cw[3])
    # Red/Blue Taegeuk circle in center (x=64..67, y=5..8)
    c.rect(64, 5, 67, 6, R["red"][3])
    c.rect(64, 7, 67, 8, bl[2])
    c.set(64, 7, R["red"][3])
    c.set(67, 6, bl[2])
    # Four dark corner trigrams (건곤감리)
    for tx, ty in ((61, 4), (69, 4), (61, 9), (69, 9)):
        c.set(tx, ty, R["ink"][0])
        c.set(tx + 1, ty, R["ink"][0])

    # Warm Granite & Blue Glass Civic Facade (y=38..125)
    draw_ashlar_wall(c, 3, 38, 91, 125, kn, course_h=5, block_w=9, base_idx=4)
    # Central architectural blue curtain-wall bay surround (x=28..66, y=39..82)
    c.rect(28, 39, 66, 82, st[2])
    c.box_outline(28, 39, 66, 82, cw[5], st[0])

    # 3F Civic Windows: left granite bay, wide central blue glass curtain wall, right granite bay
    draw_window_bay(c, 8, 42, 24, 57, frame_ramp=cw, glass_mode="blue", mullions=2)
    draw_window_bay(c, 30, 41, 64, 58, frame_ramp=st, glass_mode="blue", mullions=4, sill=False, blinds=True)
    draw_window_bay(c, 70, 42, 86, 57, frame_ramp=cw, glass_mode="blue", mullions=2)

    # Architectural sun-shading aluminum louvers above 2F
    for ly in (60, 62):
        c.hline(29, 65, ly, cw[5])
        c.hline(29, 65, ly + 1, st[2])

    # 2F Civic Windows
    draw_window_bay(c, 8, 65, 24, 80, frame_ramp=cw, glass_mode="cyan", mullions=2, frosted_bottom=2)
    draw_window_bay(c, 30, 64, 64, 81, frame_ramp=st, glass_mode="cyan", mullions=4, sill=False, frosted_bottom=3)
    draw_window_bay(c, 70, 65, 86, 80, frame_ramp=cw, glass_mode="cyan", mullions=2, frosted_bottom=2)

    # Blue Civic Hangul Signboard: 행정복지센터 (y=84..97)
    c.rect(4, 84, 90, 97, bl[2])
    c.box_outline(4, 84, 90, 97, cw[5], nv[0])
    c.hline(5, 89, 85, bl[4])
    c.hline(5, 89, 96, nv[1])
    # Korean Government Dynamic Taeguk Swirl Emblem on white badge (x=7..16, y=86..95)
    c.rect(7, 86, 16, 95, wh[6])
    c.set(7, 86, bl[2])
    c.set(16, 86, bl[2])
    c.set(7, 95, bl[2])
    c.set(16, 95, bl[2])
    c.rect(9, 88, 14, 90, R["red"][3])
    c.rect(9, 91, 14, 93, bl[2])
    c.set(9, 91, R["red"][3])
    c.set(14, 90, bl[2])

    # Crisp 6-syllable Hangul "행정복지센터" (x=19..83, y=86..94)
    hx = 19
    for ch in "행정복지센터":
        c.glyph(hx, 86, GLYPHS_9X9[ch], wh[6], shadow=nv[0])
        hx += 11

    # 1F Ground Civic Entrance (dx=2..3 -> x=32..63) + Unmanned Kiosk on left
    # Civic portico canopy
    c.rect(29, 98, 66, 101, bl[3])
    c.hline(29, 66, 98, cw[5])
    c.hline(29, 66, 101, nv[0])
    draw_double_glass_doors(c, 32, 102, 63, 124, R["teal"][3], frame_ramp=cw)

    # Barrier-free ramp & yellow tactile paving blocks (점자블록) at dx=2..3
    c.rect(31, 124, 64, 126, cw[4])
    for tx in range(35, 60, 3):
        c.rect(tx, 125, tx + 1, 126, R["yellow"][4])

    # Left 1F (dx=0..1, x=6..28): Unmanned Civil-Document Kiosk (무인민원발급기) + Notice Board
    # Signature Korean orange/yellow topped unmanned kiosk booth (x=17..28, y=101..124)
    c.rect(17, 101, 28, 124, st[3])
    c.box_outline(17, 101, 28, 124, st[5], st[0])
    c.rect(17, 101, 28, 105, R["orange"][3])
    c.hline(17, 28, 101, R["yellow"][4])
    c.hline(19, 26, 103, wh[6])
    # Touchscreen & document tray inside kiosk
    c.rect(19, 107, 26, 113, bl[4])
    c.hline(20, 25, 108, wh[6])
    c.set(25, 115, R["red"][4])  # thumbprint scanner glow
    c.rect(19, 117, 26, 119, st[0])  # A4 certificate output slot
    c.hline(20, 25, 118, wh[6])  # paper peeking out!
    # Municipal glass notice board on far left (x=6..15)
    c.rect(6, 103, 15, 118, st[2])
    c.box_outline(6, 103, 15, 118, cw[4], st[0])
    c.rect(7, 104, 14, 117, R["glass"][3])
    c.rect(8, 106, 10, 110, wh[6])
    c.rect(11, 106, 13, 110, R["yellow"][5])
    c.rect(8, 112, 13, 115, wh[5])

    # Right 1F (dx=4..5, x=67..88): Welfare window + planter
    draw_window_bay(c, 67, 101, 88, 117, frame_ramp=cw, glass_mode="cyan", mullions=2, frosted_bottom=3)
    draw_planter(c, 68, 118, 88, 125)
    c.rect(3, 123, 30, 125, R["stone"][2])
    return c.im


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-post.png (80x112, 5x7 tiles) — 버들우체국
# ---------------------------------------------------------------------------
def build_post() -> Image.Image:
    c = Canvas(80, 112)
    cr = R["cream"]
    st_r = R["stone"]
    rd = R["red"]
    og = R["orange"]
    wh = R["white"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground & right contact shadow
    c.rect(76, 10, 78, 111, pv[1])
    c.rect(4, 110, 78, 111, pv[0])

    # 3/4 Flat Roof with Telecom Antenna Mast (y=6..33, 28px)
    draw_34_roof(c, 3, 6, 75, 33, st_r, deck_style="concrete")
    # Telecom lattice antenna tower + white dish on roof left (x=13..25, y=1..24)
    c.rect(16, 22, 26, 25, pv[1])  # shadow
    c.rect(15, 20, 21, 24, st[3])  # base pad
    c.vline(17, 2, 21, st[5])
    c.vline(19, 2, 21, st[2])
    for ay in range(5, 20, 3):
        c.hline(16, 20, ay, st[4])
    c.set(18, 1, rd[4])  # red beacon tip
    # Small white microwave dish mounted on mast
    c.rect(20, 7, 24, 11, wh[6])
    c.box_outline(20, 7, 24, 11, st[4], st[1])
    # Roof hatch + right HVAC unit
    c.rect(32, 13, 44, 22, st[3])
    c.box_outline(32, 13, 44, 22, st[5], st[0])
    draw_hvac_unit(c, 52, 10, 15, 10)

    # Cream stone facade (y=34..109)
    draw_ashlar_wall(c, 3, 34, 75, 109, cr, course_h=5, block_w=8, base_idx=4)

    # 3F Postal Windows (y=37..52)
    for wx0, wx1 in ((7, 24), (30, 48), (54, 71)):
        draw_window_bay(c, wx0, 37, wx1, 52, frame_ramp=st, glass_mode="blue", mullions=2, blinds=True)

    # 2F Postal Customer Hall Windows (y=56..71)
    for wx0, wx1 in ((7, 24), (30, 48), (54, 71)):
        draw_window_bay(c, wx0, 56, wx1, 71, frame_ramp=st, glass_mode="cyan", mullions=2, frosted_bottom=2)
        c.hline(wx0 + 1, wx1 - 1, 68, rd[3])

    # Signature Vermilion-Red & Orange Horizontal Signband: 버들우체국 (y=74..88)
    c.rect(3, 74, 75, 88, rd[3])
    c.hline(3, 75, 74, rd[4])
    c.hline(3, 75, 75, rd[3])
    # Signature Korea Post orange-gold lower stripe
    c.hline(4, 74, 85, og[4])
    c.hline(4, 74, 86, R["yellow"][4])
    c.hline(3, 75, 87, rd[1])
    c.vline(3, 74, 88, rd[1])
    c.vline(75, 74, 88, rd[0])

    # Stylized white Korea Post flying-swallow emblem on left (x=6..15, y=76..83)
    swallow = [
        ".....####",
        "..######.",
        "#######..",
        "...#####.",
        ".####....",
        "###......",
    ]
    c.glyph(6, 77, swallow, wh[6], shadow=rd[1])

    # Bold crisp Hangul "버들우체국" (5 chars, x=18..71, y=75..84 — zero English!)
    hx = 18
    for ch in "버들우체국":
        c.glyph(hx, 75, GLYPHS_9X10[ch], wh[6], shadow=rd[0])
        hx += 11

    # 1F Ground Entrance at dx=2 (x=32..47) + Iconic Red Korean Postbox
    c.rect(30, 89, 49, 91, rd[3])
    c.hline(30, 49, 89, og[4])
    c.hline(30, 49, 91, rd[0])
    draw_double_glass_doors(c, 32, 92, 47, 108, rd[3], frame_ramp=st)
    c.rect(31, 108, 48, 110, st_r[6])

    # Iconic Red Rectangular Korean Postbox (우체통) beside entrance (x=21..29, y=94..109)
    c.rect(23, 96, 30, 110, pv[1])  # postbox shadow
    # Overhanging curved red cap
    c.rect(20, 95, 29, 96, rd[4])
    c.hline(21, 28, 94, rd[5])
    # Rectangular red body
    c.rect(21, 97, 28, 107, rd[3])
    c.vline(21, 97, 107, rd[4])
    c.vline(28, 97, 107, rd[1])
    # Twin mail slots (left & right) + white swallow plaque
    c.hline(22, 24, 98, R["ink"][0])
    c.hline(26, 27, 98, R["ink"][0])
    c.hline(22, 24, 99, wh[6])
    c.hline(26, 27, 99, og[4])
    c.rect(23, 102, 26, 104, wh[6])
    c.hline(24, 25, 103, rd[3])
    # Dark pedestal base
    c.rect(22, 108, 27, 109, st[1])

    # Far left 1F window (x=6..18): Stacked parcel boxes (우체국택배 상자) visible inside!
    draw_window_bay(c, 6, 92, 18, 105, frame_ramp=st, glass_mode="cyan", mullions=1)
    c.rect(8, 99, 12, 103, R["cedar"][5])
    c.hline(8, 12, 100, rd[3])
    c.rect(13, 100, 16, 103, R["cedar"][4])
    c.hline(13, 16, 101, og[4])

    # Right 1F (dx=3..4, x=51..72): Postal window + planter
    draw_window_bay(c, 51, 92, 71, 103, frame_ramp=st, glass_mode="cyan", mullions=2, frosted_bottom=2)
    draw_planter(c, 52, 103, 72, 109)
    c.rect(3, 107, 20, 109, st_r[2])
    return c.im


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-policebox.png (80x96, 5x6 tiles) — 버들지구대
# ---------------------------------------------------------------------------
def build_policebox() -> Image.Image:
    c = Canvas(80, 96)
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground & right contact shadow
    c.rect(76, 9, 78, 95, pv[1])
    c.rect(4, 94, 78, 95, pv[0])

    # 3/4 Roof with Red/Blue Patrol Beacon & Antenna (y=6..29, 24px)
    draw_34_roof(c, 3, 6, 75, 29, cw, deck_style="concrete")
    # Radio whip/VHF antenna mast on left (x=14..21, y=1..20)
    c.rect(16, 18, 22, 20, pv[1])
    c.rect(15, 16, 19, 19, st[3])
    c.vline(17, 1, 16, st[5])
    c.hline(14, 20, 5, st[4])
    c.hline(15, 19, 9, st[4])
    # HVAC unit on right
    draw_hvac_unit(c, 52, 9, 14, 9)

    # Red & Blue Korean Police Patrol Beacon Lightbar atop front-center parapet (x=32..47, y=3..8)
    c.rect(33, 7, 46, 8, st[2])  # mounting bar
    # Left red dome
    c.rect(33, 4, 38, 6, rd[3])
    c.hline(34, 37, 3, rd[4])
    c.set(35, 4, rd[5])
    # Center white speaker block
    c.rect(39, 4, 40, 6, wh[6])
    # Right blue dome
    c.rect(41, 4, 46, 6, bl[3])
    c.hline(42, 45, 3, bl[4])
    c.set(43, 4, wh[6])

    # Crisp pale granite 2-story facade (y=30..93)
    draw_ashlar_wall(c, 3, 30, 75, 93, cw, course_h=5, block_w=8, base_idx=4)
    # Navy vertical corner trim strips
    c.vline(5, 31, 52, nv[2])
    c.vline(73, 31, 52, nv[2])

    # 2F Duty Room Windows (y=33..49)
    for wx0, wx1 in ((8, 24), (30, 48), (54, 70)):
        draw_window_bay(c, wx0, 33, wx1, 49, frame_ramp=st, glass_mode="blue", mullions=2, blinds=True)

    # Signature Navy-Blue & Yellow Korean Police Stripe Signband: 버들지구대 (y=53..68)
    c.rect(3, 53, 75, 68, nv[1])
    c.hline(3, 75, 53, cw[5])
    c.hline(4, 74, 54, nv[2])
    # Iconic Yellow & Sky-Blue Police Double Stripe along bottom of signband
    c.hline(4, 74, 65, yl[4])
    c.hline(4, 74, 66, bl[4])
    c.hline(3, 75, 67, nv[0])
    c.vline(3, 53, 68, nv[0])
    c.vline(75, 53, 68, nv[0])

    # Golden Cham-suri Police Eagle Emblem on left (x=6..16, y=55..63)
    eagle_wings = [
        "#.......#",
        "###.#.###",
        ".#######.",
        "..#####..",
        "...###...",
        "..##.##..",
    ]
    c.glyph(6, 56, eagle_wings, yl[4], shadow=nv[0])
    c.hline(9, 11, 58, yl[5])
    c.set(10, 59, rd[3])  # tiny Taeguk shield heart
    c.set(10, 60, bl[3])

    # Bold crisp Hangul "버들지구대" (5 chars, x=19..72, y=54..63 — zero English!)
    hx = 19
    for ch in "버들지구대":
        c.glyph(hx, 54, GLYPHS_9X10[ch], wh[6], shadow=nv[0])
        hx += 11

    # 1F Ground Substation Entrance at dx=2 (x=32..47) + Stone Steps
    c.rect(29, 69, 50, 71, nv[2])
    c.hline(29, 50, 69, cw[5])
    c.hline(37, 42, 71, yl[5])  # warm entry light
    draw_double_glass_doors(c, 32, 72, 47, 89, yl[4], frame_ramp=st)

    # Crisp granite steps leading up to dx=2 doors (y=90..94)
    c.rect(29, 90, 50, 91, cw[5])
    c.hline(29, 50, 90, wh[6])
    c.rect(28, 92, 51, 93, cw[4])
    c.hline(28, 51, 92, cw[5])
    c.hline(28, 51, 94, pv[0])

    # Left 1F (dx=0..1, x=6..27): Duty window + glowing patrol lamp & public notice board
    draw_window_bay(c, 7, 73, 22, 86, frame_ramp=st, glass_mode="cyan", mullions=2, frosted_bottom=3)
    c.hline(8, 21, 82, yl[4])
    c.hline(8, 21, 83, bl[3])
    # Wall-mounted round police patrol lamp / call box beside entrance (x=25..28, y=74..81)
    c.rect(25, 74, 27, 76, bl[4])
    c.set(26, 75, wh[6])
    c.rect(25, 78, 27, 81, yl[4])
    c.set(26, 79, rd[3])

    # Right 1F (dx=3..4, x=52..72): Patrol office window + neat shrub planter
    draw_window_bay(c, 52, 73, 71, 85, frame_ramp=st, glass_mode="cyan", mullions=2, frosted_bottom=3)
    c.hline(53, 70, 81, yl[4])
    c.hline(53, 70, 82, bl[3])
    draw_planter(c, 53, 86, 72, 93)
    c.rect(3, 90, 27, 93, st[2])
    return c.im


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-toilet.png (64x64, 4x4 tiles) — 공중화장실
# ---------------------------------------------------------------------------
def build_toilet() -> Image.Image:
    c = Canvas(64, 64)
    kr = R["kuro"]
    kw = R["kawara"]
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    st = R["steel"]
    pv = R["pavement"]
    fl = R["flagstone"]

    # Ground contact shadow
    c.rect(59, 10, 61, 62, pv[1])
    c.rect(4, 61, 61, 63, pv[0])

    # 3/4 Dark Zinc Standing-Seam Roof (x=2..60, y=3..20, 18px + clerestory = 23px)
    c.rect(2, 4, 60, 19, kr[2])
    c.hline(3, 59, 3, kr[1])
    c.hline(3, 59, 4, kw[5])  # sunlit back ridge highlight
    # Sloped/flat 3/4 zinc roof surface with standing-seam ribs every 6px
    for y in range(5, 17):
        tone = kr[3] if y < 10 else kr[2]
        c.hline(3, 59, y, tone)
    for sx in range(6, 58, 6):
        c.vline(sx, 4, 16, kw[4])
        c.vline(sx + 1, 4, 16, kr[1])
    # Rooftop subtle solar exhaust vent cap in center-back
    c.rect(28, 6, 35, 10, st[3])
    c.hline(28, 35, 6, st[5])
    c.hline(29, 36, 11, kr[0])
    # Zinc roof front fascia overhang
    c.hline(1, 61, 17, kw[5])
    c.hline(1, 61, 18, kr[2])
    c.hline(1, 61, 19, kr[0])

    # Clerestory High-Window / Louver Vent Strip across top of wall (y=20..24)
    c.rect(4, 20, 58, 24, st[1])
    for vx in range(6, 56, 6):
        c.rect(vx, 21, vx + 4, 23, R["glass"][5])
        c.hline(vx, vx + 4, 21, wh[6])
        c.hline(vx, vx + 4, 23, R["glass"][3])

    # Warm Red-Brick Left & Right Wings (y=25..58)
    draw_brick_wall(c, 4, 25, 17, 58)
    draw_brick_wall(c, 45, 25, 58, 58)

    # Shaded Recessed Left (Men) & Right (Women) Entry Passages (x=18..21 & x=41..44, y=26..58)
    for px0, px1 in ((18, 21), (41, 44)):
        c.rect(px0, 26, px1, 55, R["ink"][0])
        c.vline(px0 + 1, 28, 54, R["brick"][1])
        c.hline(px0, px1, 26, R["yellow"][5])  # warm ceiling downlight at entry
        c.rect(px0, 55, px1, 58, fl[3])

    # Blue Male & Red Female Restroom Pictogram Plaques on Brick Wings!
    # Left Blue Male Plaque (x=8..14, y=31..44)
    c.rect(8, 31, 14, 44, wh[6])
    c.box_outline(8, 31, 14, 44, st[4], R["brick"][1])
    c.rect(10, 33, 12, 34, R["blue"][3])  # head
    c.rect(9, 36, 13, 39, R["blue"][3])   # broad shoulders
    c.vline(10, 40, 42, R["blue"][2])     # left leg
    c.vline(12, 40, 42, R["blue"][2])     # right leg

    # Right Red Female Plaque (x=48..54, y=31..44)
    c.rect(48, 31, 54, 44, wh[6])
    c.box_outline(48, 31, 54, 44, st[4], R["brick"][1])
    c.rect(50, 33, 52, 34, R["red"][3])   # head
    c.hline(50, 52, 36, R["red"][3])      # shoulders
    c.hline(49, 53, 37, R["red"][3])      # A-line dress
    c.rect(49, 38, 53, 39, R["red"][4])
    c.vline(50, 40, 42, R["red"][2])      # legs
    c.vline(52, 40, 42, R["red"][2])

    # Central Cedar Wood Louver Privacy Screen Wall (x=21..41, y=25..59)
    c.rect(21, 25, 41, 59, st[1])
    c.hline(21, 41, 25, st[4])
    for lx in range(22, 41):
        if (lx - 22) % 2 == 0:
            c.vline(lx, 26, 58, cd[4])
            c.set(lx, 26, cd[5])
            for gy in range(30, 58, 7):
                c.set(lx, gy, cd[3])
        else:
            c.vline(lx, 26, 58, wd[1])

    # Architectural Nameplate on Cedar Screen: 공중 / 화장실 (x=22..40, y=30..47)
    c.rect(22, 30, 40, 47, kr[1])
    c.box_outline(22, 30, 40, 47, st[4], kr[0])
    # Row 1: "공중" (2 chars x 7px + 1 = 15px -> x=24..38, y=32..38)
    c.glyph(24, 32, GLYPHS_SMALL["공"], wh[6])
    c.glyph(32, 32, GLYPHS_SMALL["중"], wh[6])
    # Row 2: "화장실" (3 chars x 6px = 17px -> x=23..39, y=40..45)
    c.glyph(23, 40, GLYPHS_SMALL["화"], R["cream"][6])
    c.glyph(29, 40, GLYPHS_SMALL["장"], R["cream"][6])
    c.glyph(35, 40, GLYPHS_SMALL["실"], R["cream"][6])

    # Stone step apron, tactile yellow dots at entry passages & park corner shrubs
    c.rect(4, 58, 58, 61, fl[4])
    c.hline(4, 58, 58, fl[5])
    c.hline(4, 58, 61, fl[1])
    c.rect(18, 59, 20, 60, R["yellow"][4])
    c.rect(42, 59, 44, 60, R["yellow"][4])

    draw_planter(c, 3, 51, 13, 60)
    draw_planter(c, 49, 51, 59, 60)
    return c.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    specs = [
        ("mc-bld-kr-bank.png", (96, 128), build_bank),
        ("mc-bld-kr-clinic.png", (80, 112), build_clinic),
        ("mc-bld-kr-jumin.png", (96, 128), build_jumin),
        ("mc-bld-kr-post.png", (80, 112), build_post),
        ("mc-bld-kr-policebox.png", (80, 96), build_policebox),
        ("mc-bld-kr-toilet.png", (64, 64), build_toilet),
    ]

    passed = 0
    for filename, expected_size, builder in specs:
        im = builder()
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename:24s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]} {status}"
        )
        if not rep.ok:
            raise SystemExit(1)
        passed += 1

    print(f"\nVerified {passed}/{len(specs)} PASS")


if __name__ == "__main__":
    main()
