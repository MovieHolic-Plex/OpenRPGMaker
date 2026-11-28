#!/usr/bin/env python3
"""Worker P1-01: Phase 1 Korean Residential & Guardhouse Buildings (Carbon Medium 1-pass).

Generates 6 authentic 3/4 top-down Korean residential buildings into
`tiledata/modern-city/ogv2-phase1-kr-blds/pieces/` using strictly locked
`fable-city.json` ramps, binary alpha (0 or 255), and zero `#000000`.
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


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)
ALLOWED_RGB = load_palette(PALETTE_PATH)


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer pixel hash for subtle hand-dithered material variation."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (w * h)

    def set(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb not in ALLOWED_RGB or rgb == (0, 0, 0):
                raise ValueError(f"Illegal color {rgb}")
            self.px[y * self.w + x] = (rgb[0], rgb[1], rgb[2], 255)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, rgb)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.px)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Crisp Pixel Hangul Glyphs (10px tall for villa plaques, 8px tall for guardhouse)
# ---------------------------------------------------------------------------
GLYPHS_10: dict[str, list[str]] = {
    "해": [
        ".......",
        ".#..#.#",
        "###.#.#",
        "....#.#",
        ".#..###",
        "#.#.#.#",
        ".#..#.#",
        "....#.#",
        "....#.#",
        ".......",
    ],
    "솔": [
        "..#..",
        ".#.#.",
        "..#..",
        "#####",
        ".....",
        "#####",
        "....#",
        "#####",
        "#....",
        "#####",
    ],
    "빌": [
        "#..#.#",
        "####.#",
        "#..#.#",
        "####.#",
        "......",
        ".#####",
        ".....#",
        ".#####",
        ".#....",
        ".#####",
    ],
    "라": [
        "......",
        "###.#.",
        "..#.#.",
        "###.#.",
        "#...##",
        "###.#.",
        "....#.",
        "....#.",
        "....#.",
        "......",
    ],
    "늘": [
        "#....",
        "#####",
        ".....",
        "#####",
        ".....",
        "#####",
        "....#",
        "#####",
        "#....",
        "#####",
    ],
    "봄": [
        "#...#",
        "#####",
        "#...#",
        "#####",
        "..#..",
        "#####",
        ".....",
        ".###.",
        ".#.#.",
        ".###.",
    ],
    "별": [
        "#..#..#",
        "####.##",
        "#..#..#",
        "####.##",
        ".......",
        ".#####.",
        ".....#.",
        ".#####.",
        ".#.....",
        ".#####.",
    ],
    "빛": [
        "#..#.#",
        "####.#",
        "#..#.#",
        "####.#",
        "......",
        "..##..",
        ".####.",
        "..##..",
        ".#..#.",
        "#....#",
    ],
}

GLYPHS_8: dict[str, list[str]] = {
    "경": [
        "###.##",
        "..#..#",
        "..#.##",
        ".....#",
        ".####.",
        ".#..#.",
        ".####.",
        "......",
    ],
    "비": [
        "#.#.#",
        "###.#",
        "#.#.#",
        "###.#",
        "....#",
        "....#",
        "....#",
        ".....",
    ],
    "실": [
        ".#...#",
        "#.#..#",
        ".....#",
        ".#####",
        ".....#",
        ".#####",
        ".#....",
        ".#####",
    ],
}


def draw_hangul(
    c: Canvas,
    x: int,
    y: int,
    text: str,
    fg: tuple[int, int, int],
    shadow: tuple[int, int, int] | None,
    glyphs: dict[str, list[str]],
    spacing: int = 1,
) -> None:
    cx = x
    for ch in text:
        rows = glyphs[ch]
        gw = len(rows[0])
        if shadow is not None:
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "#":
                        c.set(cx + rx + 1, y + ry + 1, shadow)
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    c.set(cx + rx, y + ry, fg)
        cx += gw + spacing


# ---------------------------------------------------------------------------
# Reusable Architectural Material & Detail Shaders
# ---------------------------------------------------------------------------
def draw_flat_roof(
    c: Canvas,
    w: int,
    y_top: int,
    y_bot: int,
    deck_style: str,
    parapet_ramp: list[tuple[int, int, int]],
    seed: int,
) -> None:
    """Draw 3/4 recessed flat roof with side/back/front parapets & textured deck."""
    p = parapet_ramp
    # Back parapet wall (y_top .. y_top + 4)
    c.hline(0, w - 1, y_top, p[0])
    c.hline(0, w - 1, y_top + 1, p[5])
    for x in range(1, w - 1):
        if x % 14 == 0:
            c.set(x, y_top + 1, p[3])
        c.set(x, y_top + 2, p[3] if (h2(x, y_top + 2, seed) & 3) else p[4])
        c.set(x, y_top + 3, p[2] if (h2(x, y_top + 3, seed) & 3) else p[1])
        c.set(x, y_top + 4, p[1])

    # Recessed roof deck
    dy0, dy1 = y_top + 5, y_bot - 4
    for y in range(dy0, dy1 + 1):
        for x in range(3, w - 3):
            n = h2(x, y, seed)
            light_bias = 1 if (x + y < (w // 2 + dy0 + 6)) else 0
            if deck_style == "urethane_green":
                idx = 2 + ((n + light_bias) % 3)
                col = R["green"][min(5, idx)] if (n & 7) != 0 else R["foliage"][min(6, idx + 1)]
                if y == dy0:
                    col = R["green"][1]
                elif (x - 3) % 12 == 0 or (y - dy0) % 7 == 0:
                    col = R["midori"][2] if (n & 1) else R["green"][2]
            elif deck_style == "urethane_midori":
                idx = 2 + ((n + light_bias) % 4)
                col = R["midori"][min(6, idx)] if (n & 5) else R["green"][min(4, 1 + (n % 3))]
                if y == dy0:
                    col = R["midori"][1]
                elif (x - 3) % 11 == 0 or (y - dy0) % 6 == 0:
                    col = R["midori"][2]
            else:  # grey concrete / cement deck
                idx = 2 + ((n + light_bias) % 3)
                col = R["pavement"][min(5, idx)] if (n & 3) else R["concrete"][min(5, idx)]
                if y == dy0:
                    col = R["pavement"][1]
                elif (x - 4) % 13 == 0 or (y - dy0) % 7 == 0:
                    col = R["pavement"][1]
            c.set(x, y, col)

    # Roof drain grates at front corners of deck
    for dx in (5, w - 7):
        c.set(dx, dy1 - 1, R["kuro"][0])
        c.set(dx + 1, dy1 - 1, R["steel"][1])

    # Left and right parapet walls in 3/4 perspective
    for y in range(y_top + 1, y_bot - 3):
        c.set(0, y, p[0])
        c.set(1, y, p[5] if y % 6 != 0 else p[3])
        c.set(2, y, p[3])
        c.set(3, y, p[1])  # inner parapet shadow on left deck

        c.set(w - 3, y, p[2])
        c.set(w - 2, y, p[4] if y % 6 != 0 else p[2])
        c.set(w - 1, y, p[0])

    # Front parapet cornice (y_bot - 3 .. y_bot)
    cy = y_bot - 3
    c.hline(0, w - 1, cy, p[1])
    for x in range(0, w):
        joint = (x % 16 == 0) or (x == 0) or (x == w - 1)
        c.set(x, cy + 1, p[3] if joint else p[6])
        c.set(x, cy + 2, p[2] if joint else p[4])
        c.set(x, cy + 3, p[0])


def draw_water_tank(
    c: Canvas, x0: int, y0: int, color_mode: str = "blue"
) -> None:
    """Cylindrical Korean rooftop PE water tank (13px wide x 17px tall + stand)."""
    ramp = R["blue"] if color_mode == "blue" else R["yellow"]
    dark_outline = R["navy"][0] if color_mode == "blue" else R["wood"][0]
    # Cast shadow on roof deck to bottom-right
    for sy in range(y0 + 12, y0 + 19):
        for sx in range(x0 + 2, x0 + 16):
            c.set(sx, sy, R["kuro"][1])

    # Steel angle stand legs (y0 + 14 .. y0 + 17)
    for lx in (x0 + 2, x0 + 5, x0 + 8, x0 + 11):
        c.vline(lx, y0 + 14, y0 + 17, R["steel"][1])
    c.hline(x0 + 1, x0 + 12, y0 + 14, R["steel"][2])

    # Top dome cap & manhole lid
    c.hline(x0 + 4, x0 + 8, y0, dark_outline)
    c.hline(x0 + 2, x0 + 10, y0 + 1, dark_outline)
    for dx, shade in enumerate([3, 5, 5, 4, 3, 2, 1]):
        c.set(x0 + 3 + dx, y0 + 1, ramp[min(5, shade)])
    c.hline(x0 + 1, x0 + 11, y0 + 2, dark_outline)
    for dx, shade in enumerate([2, 4, 5, 5, 4, 4, 3, 2, 1]):
        c.set(x0 + 2 + dx, y0 + 2, ramp[min(5, shade)])

    # Cylindrical body with horizontal reinforcing ribs
    shade_cols = [1, 3, 4, 5, 5, 4, 3, 3, 2, 1, 0]
    for ry in range(y0 + 3, y0 + 14):
        c.set(x0, ry, dark_outline)
        c.set(x0 + 12, ry, dark_outline)
        is_rib = (ry - y0) in (5, 8, 11)
        for i, sh in enumerate(shade_cols):
            idx = min(5, sh + (1 if is_rib and sh < 5 else 0))
            if is_rib and sh <= 1:
                idx = max(0, sh - 1)
            c.set(x0 + 1 + i, ry, ramp[idx])
        # Level gauge pipe on right-center
        if y0 + 4 <= ry <= y0 + 12:
            c.set(x0 + 9, ry, R["glass"][5] if color_mode == "blue" else R["blue"][3])
    c.hline(x0 + 1, x0 + 11, y0 + 13, dark_outline)


def draw_ac_unit(c: Canvas, x0: int, y0: int, with_bracket: bool = False) -> None:
    """Compact Korean outdoor AC condenser unit (12x9) with dark fan grille."""
    w, h = 12, 9
    if with_bracket:
        c.vline(x0 + 1, y0 + h, y0 + h + 2, R["steel"][2])
        c.vline(x0 + w - 2, y0 + h, y0 + h + 2, R["steel"][2])
        c.hline(x0, x0 + w - 1, y0 + h, R["steel"][3])
    else:
        for sx in range(x0 + 2, x0 + w + 2):
            c.set(sx, y0 + h, R["kuro"][1])

    # Top 3/4 lid
    c.hline(x0, x0 + w - 1, y0, R["steel"][1])
    for x in range(x0 + 1, x0 + w - 1):
        c.set(x, y0 + 1, R["white"][6] if x < x0 + w - 3 else R["white"][4])

    # Front body
    for y in range(y0 + 2, y0 + h):
        c.set(x0, y, R["steel"][1])
        c.set(x0 + w - 1, y, R["steel"][0])
        for x in range(x0 + 1, x0 + w - 1):
            c.set(x, y, R["white"][5] if (x + y) % 3 else R["white"][4])
    c.hline(x0, x0 + w - 1, y0 + h - 1, R["steel"][1])

    # Circular fan grille (left) + service panel & blue logo badge (right)
    fx, fy = x0 + 4, y0 + 5
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            dist = abs(dx) + abs(dy)
            if dist <= 3:
                col = R["kuro"][0] if dist >= 2 else R["kuro"][2]
                if dx == 0 and dy == 0:
                    col = R["steel"][3]
                c.set(fx + dx, fy + dy, col)
    c.set(x0 + 9, y0 + 3, R["blue"][3])
    c.set(x0 + 10, y0 + 3, R["blue"][4])
    for vy in (y0 + 5, y0 + 7):
        c.set(x0 + 9, vy, R["steel"][3])
        c.set(x0 + 10, vy, R["steel"][2])


def draw_rotary_vent(c: Canvas, x0: int, y0: int) -> None:
    """Stainless steel rooftop rotary ventilator."""
    c.hline(x0 + 2, x0 + 4, y0, R["steel"][1])
    c.hline(x0 + 1, x0 + 5, y0 + 1, R["steel"][5])
    for y in range(y0 + 2, y0 + 6):
        c.set(x0, y, R["steel"][1])
        c.set(x0 + 1, y, R["steel"][5])
        c.set(x0 + 2, y, R["steel"][6])
        c.set(x0 + 3, y, R["steel"][3])
        c.set(x0 + 4, y, R["steel"][5])
        c.set(x0 + 5, y, R["steel"][2])
        c.set(x0 + 6, y, R["steel"][0])
    for y in range(y0 + 6, y0 + 12):
        c.set(x0 + 1, y, R["steel"][1])
        c.set(x0 + 2, y, R["steel"][5])
        c.set(x0 + 3, y, R["steel"][6])
        c.set(x0 + 4, y, R["steel"][3])
        c.set(x0 + 5, y, R["steel"][1])
        c.set(x0 + 6, y, R["kuro"][1])


def fill_granite_wall(c: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int) -> None:
    """Beige Korean granite stone cladding with ashlar joints and subtle corner quoins."""
    for y in range(y0, y1 + 1):
        course = (y - y0) // 5
        is_hjoint = ((y - y0) % 5 == 0)
        for x in range(x0, x1 + 1):
            if x == 0 or x == c.w - 1:
                c.set(x, y, R["stone"][0])
                continue
            if x == 1:
                c.set(x, y, R["stone"][5] if not is_hjoint else R["stone"][3])
                continue
            if x == c.w - 2:
                c.set(x, y, R["stone"][2])
                continue
            offset = (course * 6) % 12
            is_vjoint = ((x + offset) % 12 == 0)
            n = h2(x, y, seed)
            block_n = h2((x + offset) // 12, course, seed + 17)
            if is_hjoint or is_vjoint:
                col = R["stone"][3] if (n & 1) else R["cream"][2]
            else:
                # Subtle top-left sun lighting + stone grain
                sun = 1 if (x < c.w // 2 and y < (y0 + y1) // 2) else 0
                tone = 4 + ((block_n + sun) % 3)
                if (n & 7) == 0:
                    col = R["kinari"][min(5, tone - 1)]
                elif (n & 5) == 1:
                    col = R["cream"][min(6, tone)]
                else:
                    col = R["stone"][min(6, tone)]
            c.set(x, y, col)


def fill_red_brick_wall(
    c: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int, aged: bool = False
) -> None:
    """Authentic Korean running-bond red terracotta brick facade."""
    for y in range(y0, y1 + 1):
        row = y - y0
        course = row // 3
        is_mortar_h = (row % 3 == 2)
        for x in range(x0, x1 + 1):
            if x == 0 or x == c.w - 1:
                c.set(x, y, R["brick"][0])
                continue
            offset = 3 if (course & 1) else 0
            is_mortar_v = ((x + offset) % 6 == 0)
            n = h2(x, y, seed)
            bn = h2((x + offset) // 6, course, seed + 31)
            if is_mortar_h or is_mortar_v:
                if aged:
                    col = R["stone"][3] if (n & 1) else R["cha"][4]
                else:
                    col = R["stone"][4] if (n & 3) else R["cream"][3]
            else:
                shade = 2 + (bn % 4)
                if x < 4:
                    shade = min(6, shade + 1)
                elif x > c.w - 5:
                    shade = max(1, shade - 1)
                if aged and (bn % 5 == 0):
                    col = R["cha"][min(6, shade + 1)]
                elif (n & 7) == 0:
                    col = R["aka"][min(6, shade + 1)]
                else:
                    col = R["brick"][min(6, shade)]
            c.set(x, y, col)


def fill_cream_tile_wall(c: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int) -> None:
    """Korean late-90s cream/ochre ceramic exterior mosaic tile wall."""
    for y in range(y0, y1 + 1):
        row = y - y0
        is_grout_h = (row % 3 == 0)
        ochre_band = (row % 23 in (1, 2))
        for x in range(x0, x1 + 1):
            if x == 0 or x == c.w - 1:
                c.set(x, y, R["cream"][0])
                continue
            is_grout_v = (x % 5 == 0)
            n = h2(x, y, seed)
            tn = h2(x // 5, row // 3, seed + 53)
            if is_grout_h or is_grout_v:
                col = R["cream"][2] if (n & 1) else R["straw"][2]
            elif ochre_band:
                col = R["rooftile"][5] if (tn & 1) else R["orange"][4]
            else:
                idx = 3 + (tn % 4)
                if x > c.w - 5:
                    idx = max(2, idx - 1)
                col = R["cream"][min(6, idx)] if (n & 3) else R["straw"][min(5, idx - 1)]
            c.set(x, y, col)


def draw_villa_window(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    frame_style: str = "dark",
    railing: bool = False,
    security_grille: bool = False,
    warm_lit: bool = False,
    seed: int = 0,
) -> None:
    """Detailed Korean apartment/villa double sliding window with lintel, sill, curtains & bars."""
    # Precast lintel & sill
    c.hline(x0 - 1, x0 + w, y0 - 1, R["concrete"][6] if frame_style != "charcoal" else R["kuro"][5])
    c.hline(x0 - 1, x0 + w, y0 + h, R["concrete"][5] if frame_style != "charcoal" else R["kuro"][4])
    c.hline(x0 - 1, x0 + w, y0 + h + 1, R["stone"][0] if frame_style != "charcoal" else R["kuro"][0])

    f_out = R["kuro"][0] if frame_style in ("dark", "charcoal") else R["steel"][1]
    f_mid = R["kuro"][2] if frame_style in ("dark", "charcoal") else R["steel"][5]
    f_hi = R["steel"][4] if frame_style in ("dark", "charcoal") else R["coolwhite"][5]

    # Outer sash
    for x in range(x0, x0 + w):
        c.set(x, y0, f_out)
        c.set(x, y0 + h - 1, f_out)
    for y in range(y0, y0 + h):
        c.set(x0, y, f_out)
        c.set(x0 + w - 1, y, f_out)

    # Inner frame highlight
    for x in range(x0 + 1, x0 + w - 1):
        c.set(x, y0 + 1, f_hi)
        c.set(x, y0 + h - 2, f_mid)
    for y in range(y0 + 1, y0 + h - 1):
        c.set(x0 + 1, y, f_hi)
        c.set(x0 + w - 2, y, f_mid)

    # Glass panes + curtains / warm room interior
    mid_x = x0 + w // 2
    for y in range(y0 + 2, y0 + h - 2):
        for x in range(x0 + 2, x0 + w - 2):
            if x == mid_x or x == mid_x - 1:
                c.set(x, y, f_mid if x == mid_x - 1 else f_out)
                continue
            rel_x = x - (x0 + 2)
            rel_y = y - (y0 + 2)
            diag = rel_x + rel_y
            if warm_lit:
                # Warm evening curtain + room light
                if rel_x < 3 or x > x0 + w - 5:
                    col = R["orange"][4] if (rel_x & 1) else R["cream"][4]
                elif rel_y < 2:
                    col = R["yellow"][5]
                else:
                    col = R["cream"][5] if (h2(x, y, seed) & 3) else R["yellow"][4]
            else:
                # Blue/teal sky reflection + pale interior blind/curtain
                if rel_y < 2 and (h2(x, y, seed) & 1):
                    col = R["coolwhite"][4]
                elif diag in (3, 4, 9, 10):
                    col = R["glass"][5] if diag in (3, 9) else R["glass"][4]
                elif x > mid_x + 2 and rel_y > 1:
                    col = R["cream"][3] if (rel_y % 2 == 0) else R["glass"][2]
                else:
                    col = R["glass"][1] if (rel_y > (h - 6)) else R["glass"][2]
            c.set(x, y, col)

    # Balcony safety railing across lower half
    if railing:
        ry_top = y0 + h - 5
        c.hline(x0 + 1, x0 + w - 2, ry_top, R["steel"][5] if frame_style != "dark" else R["kuro"][4])
        c.hline(x0 + 1, x0 + w - 2, y0 + h - 2, R["kuro"][1])
        for rx in range(x0 + 2, x0 + w - 2, 3):
            for ry in range(ry_top + 1, y0 + h - 2):
                c.set(rx, ry, R["kuro"][1] if frame_style == "dark" else R["steel"][3])

    # Protruding Korean aluminum security grille (방범창)
    if security_grille:
        c.hline(x0, x0 + w - 1, y0 + 2, R["steel"][5])
        c.hline(x0, x0 + w - 1, y0 + h // 2, R["steel"][4])
        c.hline(x0, x0 + w - 1, y0 + h - 3, R["steel"][4])
        for rx in range(x0 + 2, x0 + w - 1, 3):
            for ry in range(y0 + 1, y0 + h - 1):
                c.set(rx, ry, R["steel"][5] if (ry & 1) else R["steel"][4])


def draw_communal_glass_entrance(
    c: Canvas, x0: int, y0: int, y1: int, frame_dark: bool = False
) -> None:
    """16px wide (x0..x0+15) Korean villa communal security glass entrance reaching y1."""
    fr0 = R["kuro"][0] if frame_dark else R["steel"][0]
    fr1 = R["kuro"][2] if frame_dark else R["steel"][2]
    fr2 = R["steel"][4] if frame_dark else R["steel"][5]
    fr3 = R["steel"][5] if frame_dark else R["coolwhite"][5]

    # Outer frame & top transom light
    for y in range(y0, y1 - 1):
        c.set(x0, y, fr0)
        c.set(x0 + 1, y, fr2)
        c.set(x0 + 14, y, fr1)
        c.set(x0 + 15, y, fr0)
    c.hline(x0, x0 + 15, y0, fr0)
    c.hline(x0 + 1, x0 + 14, y0 + 1, fr3)

    # Transom window (y0 + 2 .. y0 + 4)
    for y in range(y0 + 2, y0 + 5):
        for x in range(x0 + 2, x0 + 14):
            c.set(x, y, R["yellow"][4] if y == y0 + 2 and 5 <= x - x0 <= 10 else R["glass"][2])
    c.hline(x0 + 1, x0 + 14, y0 + 5, fr2)

    # Double glass security doors (left leaf x0+2..x0+7, center mullions x0+7..x0+8, right leaf x0+9..x0+13)
    for y in range(y0 + 6, y1 - 2):
        for x in range(x0 + 2, x0 + 14):
            if x in (x0 + 7, x0 + 8):
                c.set(x, y, fr2 if x == x0 + 7 else fr0)
            elif y >= y1 - 4:
                # Stainless kickplate
                c.set(x, y, fr2 if (x + y) & 1 else fr1)
            else:
                d = (x - x0) + (y - y0)
                if d in (11, 12, 17, 18):
                    c.set(x, y, R["glass"][5] if d in (11, 17) else R["glass"][4])
                else:
                    c.set(x, y, R["glass"][1] if y > y0 + 11 else R["glass"][0])

    # Vertical stainless push handles + digital keypad lock
    for hy in range(y0 + 10, y0 + 14):
        c.set(x0 + 6, hy, fr3)
        c.set(x0 + 9, hy, fr3)
    c.set(x0 + 10, y0 + 10, R["kuro"][0])
    c.set(x0 + 10, y0 + 11, R["teal"][4])  # glowing digital lock LED

    # Granite entrance threshold step reaching bottom row y1
    c.hline(x0, x0 + 15, y1 - 2, R["stone"][5])
    c.hline(x0, x0 + 15, y1 - 1, R["stone"][3])
    c.hline(x0, x0 + 15, y1, R["stone"][1])


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-villa-A.png (64x112, 4x7) — 4F Granite Piloti Villa (해솔빌라)
# ---------------------------------------------------------------------------
def build_villa_a() -> Path:
    w, h = 64, 112
    c = Canvas(w, h)

    # Roof y=0..24: parapet starts y=3, blue water tank & vent protrude into y=0..2
    draw_flat_roof(c, w, 3, 24, "urethane_green", R["stone"], seed=101)
    draw_water_tank(c, 7, 0, color_mode="blue")
    draw_rotary_vent(c, 48, 2)
    # Small water supply pipe from tank across roof deck
    c.hline(20, 34, 16, R["steel"][4])
    c.hline(20, 34, 17, R["kuro"][1])

    # 2F-4F Granite stone facade (y=25..81)
    fill_granite_wall(c, 0, 25, w - 1, 84, seed=102)
    # Under-roof cornice shadow
    c.hline(1, w - 2, 25, R["stone"][1])
    c.hline(1, w - 2, 26, R["stone"][2])

    # Carved granite floor bands
    for fy in (43, 62, 81):
        c.hline(0, w - 1, fy, R["stone"][6])
        c.hline(0, w - 1, fy + 1, R["stone"][2])

    # Windows on 4F (y=28..39), 3F (y=47..58), 2F (y=66..77) with dark frames & balcony railings
    for idx, wy in enumerate((28, 47, 66)):
        draw_villa_window(
            c, 6, wy, 22, 12, frame_style="dark", railing=True, warm_lit=(idx == 1), seed=10 + idx
        )
        draw_villa_window(
            c, 36, wy, 22, 12, frame_style="dark", railing=True, warm_lit=(idx == 2), seed=20 + idx
        )

    # Downspout drainpipe on right edge
    for y in range(25, 111):
        c.set(60, y, R["stone"][4])
        c.set(61, y, R["stone"][2])
        if y % 16 == 4:
            c.hline(59, 61, y, R["steel"][3])

    # 1F Piloti Story (y=82..111)
    fill_granite_wall(c, 0, 82, w - 1, 111, seed=103)
    # Granite piloti column bases at y=109..111
    for px0, px1 in ((0, 5), (27, 31), (58, 63)):
        for py in range(109, 112):
            for px in range(px0, px1 + 1):
                c.set(px, py, R["stone"][1] if py == 111 else R["stone"][2])

    # Villa Plaque '해솔빌라' above entrance (x=28..61, y=82..93)
    for y in range(82, 94):
        for x in range(28, 62):
            if y in (82, 93) or x in (28, 61):
                c.set(x, y, R["stone"][5] if y == 82 or x == 28 else R["kuro"][0])
            else:
                c.set(x, y, R["kuro"][1] if (x + y) % 5 else R["kuro"][2])
    draw_hangul(c, 31, 83, "해솔빌라", R["cream"][6], R["kuro"][0], GLYPHS_10, spacing=1)

    # Recessed left piloti bay (x=6..26, y=85..111) + parked silver/white sedan nose tucked left
    for y in range(85, 112):
        for x in range(6, 27):
            if y < 90:
                col = R["kuro"][0] if y == 85 else R["asphalt"][0]
            elif y < 104:
                col = R["asphalt"][1] if (x + y) % 4 else R["asphalt"][2]
            else:
                col = R["asphalt"][2] if ((x + y) & 3) else R["pavement"][1]
            c.set(x, y, col)
    # Piloti ceiling fluorescent light
    c.hline(12, 20, 87, R["coolwhite"][5])
    c.hline(13, 19, 88, R["glass"][5])

    # Parked silver/white car nose (x=8..24, y=93..110)
    for y in range(108, 111):
        c.hline(8, 24, y, R["kuro"][0])  # under-car shadow & tires
    # Tires
    for tx in (8, 9, 23, 24):
        for ty in range(104, 111):
            c.set(tx, ty, R["kuro"][0] if tx in (8, 24) else R["kuro"][1])
    # Windshield (y=93..97)
    c.hline(11, 21, 93, R["steel"][4])
    for y in range(94, 98):
        for x in range(10, 23):
            if x in (10, 22):
                c.set(x, y, R["coolwhite"][4])
            else:
                c.set(x, y, R["glass"][3] if (x + y) % 5 == 0 else R["glass"][0])
    # Hood (y=98..102)
    for y in range(98, 103):
        for x in range(9, 24):
            c.set(x, y, R["coolwhite"][5] if y < 100 and 11 <= x <= 21 else R["coolwhite"][3])
    # Front bumper, grille, headlights & Korean white license plate (y=103..108)
    for y in range(103, 108):
        for x in range(8, 25):
            c.set(x, y, R["coolwhite"][2] if y < 106 else R["steel"][2])
    # Headlights
    for hx in (9, 10, 11, 21, 22, 23):
        c.set(hx, 103, R["yellow"][5])
        c.set(hx, 104, R["coolwhite"][5])
    # Radiator grille + white plate
    for gx in range(13, 20):
        c.set(gx, 103, R["kuro"][0])
        c.set(gx, 104, R["kuro"][1])
    c.hline(13, 19, 106, R["white"][6])

    # Communal glass entrance at x=32..47 (dx=2) reaching y=111
    draw_communal_glass_entrance(c, 32, 94, 111, frame_dark=False)

    # Stainless wall mailboxes & intercom on right pier (x=49..57, y=95..104)
    for y in range(95, 104):
        for x in range(49, 57):
            if x in (49, 56) or y in (95, 99, 103):
                c.set(x, y, R["steel"][1])
            else:
                c.set(x, y, R["steel"][5] if (x % 3) else R["steel"][3])
    c.set(51, 97, R["red"][3])
    c.set(54, 97, R["red"][3])

    out = OUT_DIR / "mc-bld-kr-villa-A.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-villa-B.png (64x112, 4x7) — 4F Red-Brick Piloti Villa (늘봄빌라)
# ---------------------------------------------------------------------------
def build_villa_b() -> Path:
    w, h = 64, 112
    c = Canvas(w, h)

    # Grey parapet flat roof (y=3..24) + protruding AC units at y=0..2
    draw_flat_roof(c, w, 3, 24, "cement_grey", R["concrete"], seed=201)
    draw_ac_unit(c, 8, 1, with_bracket=False)
    draw_ac_unit(c, 24, 5, with_bracket=False)
    # Copper refrigerant pipe conduit across roof
    c.hline(20, 24, 11, R["cream"][4])
    c.hline(36, 52, 12, R["steel"][3])
    draw_rotary_vent(c, 50, 3)

    # 2F-4F Warm terracotta red-brick facade (y=25..81)
    fill_red_brick_wall(c, 0, 25, w - 1, 84, seed=202, aged=False)
    c.hline(1, w - 2, 25, R["brick"][0])
    c.hline(1, w - 2, 26, R["brick"][1])

    # Precast concrete stringcourses
    for fy in (43, 62, 81):
        c.hline(0, w - 1, fy, R["concrete"][5])
        c.hline(0, w - 1, fy + 1, R["brick"][0])

    # Aluminum-framed windows on 4F, 3F, 2F
    for idx, wy in enumerate((28, 47, 66)):
        draw_villa_window(
            c, 8, wy, 21, 12, frame_style="aluminum", railing=False, warm_lit=(idx == 2), seed=30 + idx
        )
        draw_villa_window(
            c, 35, wy, 22, 12, frame_style="aluminum", railing=False, warm_lit=(idx == 0), seed=40 + idx
        )

    # Vertical city-gas pipe (도시가스 배관) on left wall (x=3..4) + meter boxes per floor
    for y in range(25, 108):
        c.set(3, y, R["concrete"][5])
        c.set(4, y, R["steel"][3])
        if y % 14 == 6:
            c.hline(2, 5, y, R["steel"][1])
    for my in (33, 52, 71):
        c.hline(4, 6, my, R["concrete"][4])
        for by in range(my - 2, my + 2):
            c.set(5, by, R["concrete"][5])
            c.set(6, by, R["concrete"][3])
        c.set(5, my - 1, R["red"][3])  # gas shutoff valve

    # 1F Piloti Story (y=82..111)
    fill_red_brick_wall(c, 0, 82, w - 1, 111, seed=203, aged=False)
    for px0, px1 in ((0, 5), (27, 31), (58, 63)):
        for py in range(108, 112):
            for px in range(px0, px1 + 1):
                c.set(px, py, R["concrete"][1] if py == 111 else R["concrete"][3])

    # Signboard '늘봄빌라' (x=28..61, y=82..93)
    for y in range(82, 94):
        for x in range(28, 62):
            if y in (82, 93) or x in (28, 61):
                c.set(x, y, R["cream"][4] if y == 82 or x == 28 else R["wood"][0])
            else:
                c.set(x, y, R["wood"][1] if (x + y) % 4 else R["cha"][1])
    draw_hangul(c, 32, 83, "늘봄빌라", R["cream"][6], R["wood"][0], GLYPHS_10, spacing=1)

    # Open 1F piloti parking bay (x=6..26, y=85..111) with striped wheel stops & parked scooter
    for y in range(85, 112):
        for x in range(6, 27):
            if y < 91:
                col = R["ink"][0] if y == 85 else R["asphalt"][0]
            elif y < 103:
                col = R["asphalt"][1] if ((x + y) & 3) else R["pavement"][0]
            else:
                col = R["asphalt"][2] if ((x * 3 + y) & 3) else R["asphalt"][3]
            c.set(x, y, col)
    # Ceiling conduit + lamp
    c.hline(11, 21, 87, R["yellow"][5])
    # Painted parking bay line & yellow/black wheel stopper block
    for y in range(103, 112):
        c.set(7, y, R["yellow"][4])
        c.set(25, y, R["yellow"][4])
    for x in range(10, 23):
        c.set(x, 106, R["yellow"][4] if (x // 2) % 2 == 0 else R["kuro"][1])
        c.set(x, 107, R["yellow"][2] if (x // 2) % 2 == 0 else R["kuro"][0])
    # Delivery scooter parked on right side of bay (x=15..22, y=95..109)
    for y in range(98, 107):
        for x in range(16, 21):
            c.set(x, y, R["blue"][3] if x < 19 else R["blue"][1])
    c.hline(16, 20, 96, R["cedar"][4])  # rear delivery box
    c.hline(16, 20, 97, R["cedar"][2])
    c.set(18, 95, R["glass"][5])  # mirror/windscreen glint
    c.vline(18, 106, 109, R["kuro"][0])  # tire

    # Glass entrance door at x=32..47 (dx=2) reaching y=111
    draw_communal_glass_entrance(c, 32, 94, 111, frame_dark=False)

    # Blue Korean road-name address plate + silver mailboxes (x=49..56)
    for y in range(95, 99):
        for x in range(50, 56):
            c.set(x, y, R["navy"][3] if y < 98 else R["navy"][1])
    c.hline(51, 54, 96, R["white"][6])
    for y in range(101, 107):
        for x in range(49, 57):
            c.set(x, y, R["steel"][4] if (x + y) & 1 else R["steel"][2])

    out = OUT_DIR / "mc-bld-kr-villa-B.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-villa-C.png (80x112, 5x7) — 4F White & Charcoal Villa (별빛빌라)
# ---------------------------------------------------------------------------
def build_villa_c() -> Path:
    w, h = 80, 112
    c = Canvas(w, h)

    # Modern charcoal parapet roof (y=4..24) + rooftop penthouse (y=0..19) & solar panel
    draw_flat_roof(c, w, 4, 24, "cement_grey", R["kuro"], seed=301)

    # Angled rooftop solar PV panel array (x=7..40, y=3..18)
    for sy in range(15, 20):
        for sx in range(8, 43):
            c.set(sx, sy, R["kuro"][0])  # shadow on roof
    c.hline(7, 40, 2, R["steel"][4])
    for y in range(3, 16):
        c.set(7, y, R["steel"][5])
        c.set(40, y, R["steel"][2])
        for x in range(8, 40):
            if y == 9 or (x - 8) % 8 == 0:
                col = R["steel"][4]
            else:
                sh = 2 + (((x - 8) + (15 - y)) // 10)
                col = R["navy"][min(5, sh)] if ((x + y) & 3) else R["blue"][min(5, sh)]
            c.set(x, y, col)
    c.hline(7, 40, 16, R["steel"][2])

    # Rooftop stair penthouse (옥탑 계단실) with door (x=47..72, y=0..19)
    c.hline(46, 73, 0, R["kuro"][0])
    c.hline(46, 73, 1, R["white"][6])
    c.hline(46, 73, 2, R["kuro"][3])
    for y in range(3, 20):
        for x in range(47, 73):
            if x in (47, 72):
                c.set(x, y, R["kuro"][0])
            elif x < 66:
                c.set(x, y, R["white"][5] if (h2(x, y, 310) & 3) else R["coolwhite"][4])
            else:
                c.set(x, y, R["kuro"][2] if (y & 1) else R["kuro"][3])
    # Penthouse steel door (x=53..61, y=6..19)
    for y in range(6, 20):
        for x in range(53, 62):
            if x in (53, 61) or y == 6:
                c.set(x, y, R["kuro"][0])
            else:
                c.set(x, y, R["steel"][3] if x < 58 else R["steel"][2])
    c.set(59, 13, R["yellow"][4])

    # 2F-4F Two-Tone Modern Facade: White stucco volume (x=0..45) + Charcoal basalt (x=46..79)
    for y in range(25, 85):
        for x in range(0, w):
            n = h2(x, y, 302)
            if x in (0, w - 1):
                c.set(x, y, R["kuro"][0])
            elif x < 46:
                # Crisp white architectural stucco panels with joint grooves
                if (y - 25) % 19 == 0 or x == 45:
                    col = R["coolwhite"][2]
                elif x % 15 == 0:
                    col = R["white"][3]
                else:
                    col = R["white"][6] if (n & 3) else R["coolwhite"][5]
                    if y == 25:
                        col = R["coolwhite"][1]
                c.set(x, y, col)
            else:
                # Dark charcoal basalt / zinc cladding
                if (y - 25) % 6 == 0:
                    col = R["kuro"][1]
                elif (x - 46) % 11 == 0:
                    col = R["kuro"][1]
                else:
                    col = R["kuro"][3] if (n & 3) else R["asphalt"][3]
                    if y == 25:
                        col = R["kuro"][0]
                c.set(x, y, col)

    # Floor slab bands
    for fy in (43, 62, 81):
        c.hline(0, 45, fy, R["coolwhite"][3])
        c.hline(46, w - 1, fy, R["kuro"][4])
        c.hline(0, w - 1, fy + 1, R["kuro"][0])

    # Wide windows on left white bay (x=6..39) & right charcoal bay (x=50..74)
    for idx, wy in enumerate((28, 47, 66)):
        draw_villa_window(
            c, 6, wy, 34, 13, frame_style="charcoal", railing=True, warm_lit=(idx == 2), seed=50 + idx
        )
        draw_villa_window(
            c, 50, wy, 24, 12, frame_style="aluminum", railing=True, warm_lit=(idx == 1), seed=60 + idx
        )

    # Balcony laundry rack (빨래건조대) visible on 3F wide balcony (x=14..31, y=52..60)
    c.hline(14, 31, 53, R["steel"][6])
    c.vline(15, 53, 59, R["steel"][5])
    c.vline(30, 53, 59, R["steel"][5])
    garments = [
        (17, 19, R["white"][6], R["coolwhite"][4]),
        (21, 23, R["pink"][4], R["pink"][3]),
        (25, 28, R["teal"][4], R["teal"][3]),
    ]
    for gx0, gx1, g_hi, g_lo in garments:
        for gy in range(54, 59):
            for gx in range(gx0, gx1 + 1):
                c.set(gx, gy, g_hi if gy < 57 else g_lo)

    # 1F Piloti + Parcel Locker + Communal Glass Entrance (y=82..111)
    for y in range(82, 112):
        for x in range(0, w):
            n = h2(x, y, 305)
            c.set(x, y, R["kuro"][2] if (n & 3) else R["asphalt"][2])
            if x in (0, w - 1) or y == 111:
                c.set(x, y, R["kuro"][0])

    # Left piloti open bay (x=6..28, y=85..111)
    for y in range(85, 112):
        for x in range(6, 29):
            c.set(x, y, R["asphalt"][0] if y < 91 else (R["asphalt"][1] if (x + y) & 3 else R["asphalt"][2]))
    c.hline(13, 21, 87, R["coolwhite"][5])
    for x in range(10, 25):
        c.set(x, 107, R["yellow"][4] if (x // 2) % 2 == 0 else R["kuro"][0])

    # Modern charcoal signboard '별빛빌라' (x=30..69, y=82..93)
    for y in range(82, 94):
        for x in range(30, 70):
            if y in (82, 93) or x in (30, 69):
                c.set(x, y, R["steel"][4] if y == 82 else R["kuro"][0])
            else:
                c.set(x, y, R["navy"][0] if (x + y) % 5 else R["kuro"][1])
    # Tiny golden star emblem + Hangul
    c.set(33, 86, R["yellow"][5])
    c.hline(32, 34, 87, R["yellow"][4])
    c.set(33, 88, R["yellow"][5])
    draw_hangul(c, 37, 83, "별빛빌라", R["white"][6], R["navy"][0], GLYPHS_10, spacing=1)

    # Glass entrance at x=32..47 (dx=2) reaching y=111
    draw_communal_glass_entrance(c, 32, 94, 111, frame_dark=True)

    # Orange unmanned parcel locker (무인택배함) at x=50..67, y=94..110
    for y in range(94, 111):
        for x in range(50, 68):
            if x in (50, 67) or y in (94, 110):
                c.set(x, y, R["kuro"][0])
            elif x in (55, 61) or y in (99, 104):
                c.set(x, y, R["orange"][1])
            elif 56 <= x <= 60 and 96 <= y <= 102:
                # Central control console + LCD screen
                if 57 <= x <= 59 and 97 <= y <= 100:
                    c.set(x, y, R["glass"][5] if y == 97 else R["glass"][3])
                else:
                    c.set(x, y, R["kuro"][2])
            else:
                c.set(x, y, R["orange"][4] if (x + y) % 5 else R["orange"][3])
    # Tiny silver compartment lock dots
    for lx in (54, 66):
        for ly in (97, 102, 107):
            c.set(lx, ly, R["white"][5])
    c.hline(50, 67, 111, R["stone"][1])

    out = OUT_DIR / "mc-bld-kr-villa-C.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-dasedae-A.png (64x96, 4x6) — 3F Classic Red-Brick Dasedae
# ---------------------------------------------------------------------------
def build_dasedae_a() -> Path:
    w, h = 64, 96
    c = Canvas(w, h)

    # Green urethane roof (y=3..22) + yellow water tank & 2 dark onggi jars
    draw_flat_roof(c, w, 3, 22, "urethane_green", R["concrete"], seed=401)
    draw_water_tank(c, 6, 0, color_mode="yellow")

    # Concrete Jangdokdae stand + 2 dark glazed Korean onggi jars (x=38..56, y=8..17)
    for y in range(15, 18):
        for x in range(37, 57):
            c.set(x, y, R["concrete"][4] if y == 15 else R["concrete"][2])
    for jx, jw, jh in ((39, 7, 7), (48, 6, 6)):
        jy0 = 15 - jh
        c.hline(jx + 1, jx + jw - 2, jy0, R["darkwood"][4])  # ceramic lid rim
        c.hline(jx, jx + jw - 1, jy0 + 1, R["cha"][5])  # lid overhang
        for ry in range(jy0 + 2, 15):
            bulge = 1 if (ry - jy0) in (3, 4) else 0
            for rx in range(jx - bulge, jx + jw + bulge):
                rel = rx - (jx - bulge)
                if rel == 0 or rx == jx + jw + bulge - 1:
                    col = R["darkwood"][0]
                elif rel == 1:
                    col = R["cha"][4]
                elif rel == 2 and ry == jy0 + 3:
                    col = R["cream"][4]  # glossy glaze specular highlight!
                else:
                    col = R["darkwood"][2] if rel < jw // 2 + 1 else R["darkwood"][1]
                c.set(rx, ry, col)

    # 2F-3F Aged red-brick facade (y=23..68) + 1F split-level brick wall (y=69..95)
    fill_red_brick_wall(c, 0, 23, w - 1, 95, seed=402, aged=True)
    c.hline(1, w - 2, 23, R["brick"][0])

    # Concrete floor bands
    for fy in (45, 67):
        c.hline(0, w - 1, fy, R["concrete"][4])
        c.hline(0, w - 1, fy + 1, R["brick"][0])

    # 3F & 2F windows with aluminum security grilles (방범창)
    for idx, wy in enumerate((27, 49)):
        draw_villa_window(
            c, 6, wy, 21, 14, frame_style="aluminum", security_grille=True, warm_lit=(idx == 1), seed=70 + idx
        )
        draw_villa_window(
            c, 36, wy, 22, 14, frame_style="aluminum", security_grille=True, warm_lit=(idx == 0), seed=80 + idx
        )

    # Vertical city-gas pipes + twin grey gas meters (x=30..33)
    for y in range(24, 90):
        c.set(31, y, R["steel"][4])
        c.set(32, y, R["steel"][2])
        if y % 15 == 5:
            c.hline(30, 33, y, R["steel"][1])
    for my in (36, 58, 79):
        for by in range(my, my + 4):
            for bx in range(28, 32):
                c.set(bx, by, R["concrete"][4] if by == my else R["concrete"][3])
        c.set(29, my + 1, R["red"][3])

    # Granite foundation plinth across bottom (y=86..95) outside gate
    for y in range(86, 96):
        for x in range(0, w):
            if 16 <= x <= 31:
                continue
            n = h2(x, y, 409)
            if y == 86:
                c.set(x, y, R["stone"][5])
            elif y == 95 or x in (0, w - 1):
                c.set(x, y, R["stone"][0])
            else:
                c.set(x, y, R["stone"][2] if (n & 3) else R["stone"][3])

    # Raised 1F living window (x=36..57, y=70..79) + Low semi-basement (반지하) barred window (x=36..57, y=84..92)
    draw_villa_window(c, 36, 70, 22, 10, frame_style="aluminum", warm_lit=True, seed=91)
    # Low semi-basement window recessed into granite plinth!
    c.hline(35, 58, 83, R["stone"][4])
    for y in range(84, 93):
        for x in range(36, 58):
            if x in (36, 57) or y in (84, 92):
                c.set(x, y, R["steel"][1])
            elif (x - 36) % 3 == 0 or y == 88:
                c.set(x, y, R["steel"][5])  # security grille bars
            else:
                c.set(x, y, R["kuro"][0] if y > 88 else R["glass"][1])

    # Small side window on left 1F (x=5..13, y=73..81) + red mailbox (x=11..14, y=76..81)
    draw_villa_window(c, 4, 72, 10, 9, frame_style="aluminum", security_grille=True, seed=92)
    for y in range(82, 86):
        for x in range(11, 15):
            c.set(x, y, R["red"][3] if y < 85 else R["red"][1])
    c.hline(12, 13, 83, R["white"][6])

    # Teal-blue embossed Korean steel gate door (대문) at x=16..31 (dx=1) reaching y=95
    c.hline(15, 32, 70, R["concrete"][5])
    c.hline(15, 32, 71, R["concrete"][3])
    # Warm porch globe light above gate
    c.set(23, 69, R["yellow"][5])
    c.set(24, 69, R["yellow"][4])
    for y in range(72, 94):
        for x in range(16, 32):
            if x in (16, 31) or y == 72:
                c.set(x, y, R["teal"][0])
            elif x in (23, 24):
                c.set(x, y, R["teal"][4] if x == 23 else R["teal"][0])
            elif y in (73, 74):
                # Decorative top grille bars on steel gate
                c.set(x, y, R["teal"][4] if (x & 1) else R["kuro"][0])
            else:
                # Embossed rectangular panels on left & right gate leaves
                in_panel = (x in (18, 19, 20, 21, 26, 27, 28, 29)) and (y in (77, 78, 79, 80, 81, 85, 86, 87, 88, 89, 90))
                if in_panel:
                    if y in (77, 85) or x in (18, 26):
                        c.set(x, y, R["teal"][4])
                    elif y in (81, 90) or x in (21, 29):
                        c.set(x, y, R["teal"][1])
                    else:
                        c.set(x, y, R["teal"][3])
                else:
                    c.set(x, y, R["teal"][2] if (x + y) % 5 else R["blue"][2])
    # Brass door handle & mail slot
    c.set(22, 83, R["yellow"][4])
    c.set(25, 83, R["yellow"][5])
    c.hline(18, 21, 83, R["yellow"][3])
    # Concrete threshold step reaching y=95
    c.hline(16, 31, 94, R["stone"][4])
    c.hline(16, 31, 95, R["stone"][1])

    out = OUT_DIR / "mc-bld-kr-dasedae-A.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-dasedae-B.png (64x96, 4x6) — 3F Cream/Ochre Tile Dasedae
# ---------------------------------------------------------------------------
def build_dasedae_b() -> Path:
    w, h = 64, 96
    c = Canvas(w, h)

    # Urethane roof (y=3..22) + drying blanket on clothesline!
    draw_flat_roof(c, w, 3, 22, "urethane_midori", R["cream"], seed=501)

    # Clothesline T-poles (x=10 and x=49, y=1..17) + draped colorful blanket
    for px in (10, 49):
        c.hline(px - 2, px + 2, 2, R["steel"][4])
        c.vline(px, 2, 17, R["steel"][3])
        c.set(px + 1, 17, R["kuro"][1])
    c.hline(10, 49, 4, R["steel"][5])
    # Shadow of drying blanket on urethane deck
    for y in range(15, 18):
        for x in range(16, 45):
            c.set(x, y, R["midori"][1])
    # Draped Korean floral/striped blanket (x=15..43, y=4..14)
    for y in range(4, 15):
        for x in range(15, 44):
            wave = ((x - 15) // 4) % 2
            if y == 14 and wave == 0:
                continue  # gentle fabric wave hem
            if y == 4:
                col = R["white"][6]
            elif (x - 15) % 6 in (0, 1):
                col = R["pink"][5] if y < 10 else R["pink"][3]
            elif (x - 15) % 6 in (2, 3):
                col = R["white"][6] if y < 10 else R["white"][4]
            else:
                col = R["blue"][5] if y < 10 else R["blue"][3]
            if y == 13:
                col = R["pink"][2] if (x & 1) else R["white"][2]
            c.set(x, y, col)
    # Blue plastic laundry basin on deck (x=51..56, y=13..16)
    c.hline(51, 56, 13, R["blue"][5])
    for y in range(14, 17):
        for x in range(51, 57):
            c.set(x, y, R["blue"][3] if y < 16 else R["blue"][1])

    # 2F-3F Cream/ochre ceramic tile facade (y=23..68)
    fill_cream_tile_wall(c, 0, 23, w - 1, 68, seed=502)
    c.hline(1, w - 2, 23, R["cream"][1])
    c.hline(0, w - 1, 45, R["rooftile"][4])
    c.hline(0, w - 1, 46, R["cream"][0])

    # 3F & 2F windows
    draw_villa_window(c, 6, 27, 22, 14, frame_style="aluminum", warm_lit=False, seed=111)
    draw_villa_window(c, 36, 27, 22, 14, frame_style="aluminum", warm_lit=True, seed=112)
    draw_villa_window(c, 6, 50, 22, 14, frame_style="aluminum", warm_lit=True, seed=113)
    draw_villa_window(c, 33, 50, 14, 13, frame_style="aluminum", warm_lit=False, seed=114)

    # Wall-mounted AC outdoor unit on steel bracket on 2F right (x=49..60, y=52..63)
    draw_ac_unit(c, 49, 52, with_bracket=True)
    c.vline(48, 49, 55, R["cream"][5])  # insulated refrigerant pipe

    # 1F Warm brick wall + Brushed steel residential gate at x=32..47 (dx=2) (y=69..95)
    c.hline(0, w - 1, 69, R["concrete"][6])
    c.hline(0, w - 1, 70, R["brick"][0])
    fill_red_brick_wall(c, 0, 71, w - 1, 95, seed=503, aged=False)

    # 1F left window + curbside brick planter with greenery (x=5..27)
    draw_villa_window(c, 6, 74, 21, 11, frame_style="aluminum", security_grille=True, seed=115)
    for x in range(5, 28):
        n = h2(x, 89, 505)
        c.set(x, 88, R["foliage"][5 if (n & 1) else 4])
        c.set(x, 89, R["foliage"][4 if (n & 3) else 6])
        c.set(x, 90, R["foliage"][2])
        if x % 5 == 1:
            c.set(x, 88, R["orange"][4])  # marigold blossoms
    for y in range(91, 96):
        for x in range(0, w):
            if 32 <= x <= 47:
                continue
            c.set(x, y, R["stone"][4] if y == 91 else (R["stone"][0] if y == 95 else R["stone"][2]))

    # Brushed stainless steel residential gate door at x=32..47 (dx=2) reaching y=95
    c.hline(31, 48, 71, R["rooftile"][3])
    c.hline(31, 48, 72, R["rooftile"][5])
    for y in range(73, 94):
        for x in range(32, 48):
            if x in (32, 47) or y == 73:
                c.set(x, y, R["steel"][0])
            elif x in (39, 40):
                c.set(x, y, R["coolwhite"][5] if x == 39 else R["steel"][1])
            elif 74 <= y <= 77:
                # Upper stainless vertical bars
                c.set(x, y, R["coolwhite"][4] if (x % 2 == 0) else R["kuro"][1])
            else:
                # Brushed stainless steel diagonal metallic sheen + gold center medallion
                diag = (x - 32) + (y - 78)
                if x in (35, 36, 43, 44) and y in (82, 83, 84, 85):
                    c.set(x, y, R["yellow"][4] if y < 84 else R["yellow"][2])
                elif diag in (6, 7, 14, 15):
                    c.set(x, y, R["coolwhite"][5])
                else:
                    c.set(x, y, R["steel"][4] if ((x + y) & 3) else R["steel"][3])
    c.hline(32, 47, 94, R["stone"][5])
    c.hline(32, 47, 95, R["stone"][1])

    # Intercom & blue Korean road-name address plaque on right brick pier (x=50..59)
    for y in range(75, 79):
        for x in range(51, 58):
            c.set(x, y, R["navy"][3] if y < 78 else R["navy"][1])
    c.hline(52, 56, 76, R["white"][6])
    for y in range(81, 86):
        for x in range(52, 56):
            c.set(x, y, R["steel"][5] if y < 84 else R["steel"][2])
    c.set(53, 82, R["kuro"][0])

    out = OUT_DIR / "mc-bld-kr-dasedae-B.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-guardhouse.png (48x64, 3x4) — Apartment Security Guardhouse (경비실)
# ---------------------------------------------------------------------------
def build_guardhouse() -> Path:
    w, h = 48, 64
    c = Canvas(w, h)

    # Concrete slab 3/4 roof (x=1..46, y=5..17) + rooftop AC unit (x=27..38, y=0..8)
    c.hline(2, 45, 5, R["concrete"][1])
    for y in range(6, 15):
        for x in range(2, 46):
            n = h2(x, y, 601)
            if x in (2, 45):
                c.set(x, y, R["concrete"][1])
            elif x in (3, 44) or y == 6:
                c.set(x, y, R["concrete"][5])
            else:
                c.set(x, y, R["pavement"][3] if (n & 3) else R["concrete"][3])
                if (x - 4) % 12 == 0:
                    c.set(x, y, R["pavement"][2])
    # Slab overhang cornice (x=0..47, y=15..17)
    c.hline(0, 47, 15, R["concrete"][6])
    c.hline(0, 47, 16, R["concrete"][4])
    c.hline(0, 47, 17, R["concrete"][0])

    # Rooftop AC condenser unit sitting on roof slab (x=27..38, y=0..8)
    draw_ac_unit(c, 27, 0, with_bracket=False)

    # Booth upper fascia + corner pilasters (x=3..43, y=18..62)
    for y in range(18, 60):
        for x in range(3, 44):
            n = h2(x, y, 602)
            if x in (3, 43):
                c.set(x, y, R["stone"][0])
            elif y < 28 or x in (4, 5, 32, 33, 41, 42):
                c.set(x, y, R["cream"][4] if (n & 3) else R["stone"][5])
            else:
                # Lower red-brick booth apron (y=44..59)
                course = (y - 44) // 3
                mortar = ((y - 44) % 3 == 2) or ((x + (3 if course & 1 else 0)) % 6 == 0)
                c.set(x, y, R["stone"][4] if mortar else R["brick"][3 + (n % 3)])

    # Korean plaque '경비실' on upper fascia (x=12..34, y=18..27)
    for y in range(18, 28):
        for x in range(12, 35):
            if y in (18, 27) or x in (12, 34):
                c.set(x, y, R["steel"][5] if y == 18 else R["navy"][0])
            else:
                c.set(x, y, R["navy"][2] if (x + y) % 4 else R["navy"][1])
    draw_hangul(c, 14, 19, "경비실", R["white"][6], None, GLYPHS_8, spacing=1)

    # 3-sided sliding glass booth windows:
    # 1) Left side booth window (x=4..9, y=29..43)
    for y in range(29, 44):
        for x in range(4, 10):
            if x in (4, 9) or y in (29, 43):
                c.set(x, y, R["steel"][2])
            else:
                c.set(x, y, R["glass"][4] if (x + y) % 5 == 0 else R["glass"][2])

    # 2) Wide front sliding window (x=10..32, y=29..43) showing desk & glowing CCTV monitor inside!
    c.hline(10, 32, 28, R["steel"][1])
    c.hline(10, 32, 44, R["concrete"][5])
    for y in range(29, 44):
        for x in range(10, 33):
            if x in (10, 21, 32) or y in (29, 43):
                c.set(x, y, R["steel"][4] if x == 21 else R["steel"][1])
            elif y >= 39:
                # Wooden guard desk inside booth
                c.set(x, y, R["cedar"][5] if y == 39 else R["wood"][4])
            elif 13 <= x <= 19 and 32 <= y <= 37:
                # CCTV security monitor on desk
                if x in (13, 19) or y in (32, 37):
                    c.set(x, y, R["kuro"][0])
                elif x == 16 or y == 34:
                    c.set(x, y, R["kuro"][2])  # 4-way split CCTV grid
                else:
                    c.set(x, y, R["teal"][4] if (x + y) & 1 else R["glass"][5])
            elif 25 <= x <= 28 and 34 <= y <= 38:
                # Guard ledger / clipboard + warm desk lamp glow
                c.set(x, y, R["white"][5] if y > 35 else R["yellow"][4])
            else:
                # Warm booth interior + glass reflection streak
                c.set(x, y, R["glass"][5] if (x + y) in (44, 45) else R["kuro"][2])
    c.vline(16, 38, 38, R["kuro"][0])  # monitor stand

    # 3) Right-side sliding glass booth entrance door & side window (x=34..42, y=29..60)
    for y in range(29, 61):
        for x in range(34, 43):
            if x in (34, 42) or y in (29, 44, 60):
                c.set(x, y, R["steel"][2])
            elif y < 44:
                c.set(x, y, R["glass"][4] if (x + y) % 6 == 0 else R["glass"][1])
            else:
                c.set(x, y, R["steel"][4] if (x + y) & 3 else R["steel"][3])
    c.vline(35, 41, 44, R["coolwhite"][5])  # sliding door handle

    # Concrete & granite base pad across bottom (x=0..47, y=58..63) reaching y=63
    for y in range(58, 64):
        for x in range(0, w):
            n = h2(x, y, 608)
            if y == 58:
                c.set(x, y, R["concrete"][5])
            elif y == 63 or x in (0, w - 1):
                c.set(x, y, R["pavement"][0])
            else:
                c.set(x, y, R["pavement"][2] if (n & 3) else R["concrete"][2])

    # Stacked parcel boxes (택배 상자) on left (x=1..13, y=45..61)
    boxes = [
        (1, 52, 8, 9),   # bottom-left box
        (8, 53, 7, 8),   # bottom-right box
        (2, 45, 8, 7),   # top stacked box
    ]
    for bx, by, bw, bh in boxes:
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                if x in (bx, bx + bw - 1) or y in (by, by + bh - 1):
                    c.set(x, y, R["wood"][1])
                elif y == by + 1:
                    c.set(x, y, R["cedar"][6])
                elif x == bx + bw // 2 and y <= by + 3:
                    c.set(x, y, R["cream"][5])  # packing tape strip
                else:
                    c.set(x, y, R["cedar"][4] if x < bx + bw - 2 else R["cedar"][3])
        # White courier label
        c.set(bx + 2, by + 3, R["white"][6])
        c.set(bx + 3, by + 3, R["red"][3])

    # Orange safety traffic cone (라바콘) on front-right (x=39..46, y=50..62)
    # Octagonal dark rubber base
    c.hline(39, 46, 61, R["kuro"][1])
    c.hline(39, 46, 62, R["kuro"][0])
    cone_rows = [
        (42, 43, "orange"),
        (42, 43, "orange"),
        (41, 44, "white"),
        (41, 44, "white"),
        (41, 44, "orange"),
        (40, 45, "orange"),
        (40, 45, "white"),
        (40, 45, "orange"),
        (40, 45, "orange"),
        (39, 46, "orange"),
        (39, 46, "orange"),
    ]
    for idx, (cx0, cx1, band) in enumerate(cone_rows):
        cy = 50 + idx
        for cx in range(cx0, cx1 + 1):
            if cx == cx0:
                col = R["white"][6] if band == "white" else R["orange"][4]
            elif cx == cx1:
                col = R["white"][3] if band == "white" else R["orange"][1]
            else:
                col = R["white"][5] if band == "white" else R["orange"][3]
            c.set(cx, cy, col)

    out = OUT_DIR / "mc-bld-kr-guardhouse.png"
    c.save(out)
    return out


def main() -> int:
    builders = [
        build_villa_a,
        build_villa_b,
        build_villa_c,
        build_dasedae_a,
        build_dasedae_b,
        build_guardhouse,
    ]
    passed = 0
    for fn in builders:
        path = fn()
        rep = verify_sprite(path, ALLOWED_RGB, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        if rep.ok:
            passed += 1
        print(
            f"{path.name}: {rep.width}x{rep.height} | opaque={rep.opaque_pixels} "
            f"| colors={rep.unique_colors} | pv={rep.palette_violations} "
            f"| av={rep.alpha_violations} | black={rep.pure_black_pixels} | {status}"
        )
    print(f"\nSummary: {passed}/{len(builders)} PASS")
    return 0 if passed == len(builders) else 1


if __name__ == "__main__":
    raise SystemExit(main())
