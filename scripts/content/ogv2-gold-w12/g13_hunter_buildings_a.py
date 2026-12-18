#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G13) — Hunter-Gate Major Guild Buildings A + Korean Sign Overlays.

Generates 3 bespoke, high-detail 3/4 pixel-art hunter buildings with 100% language-universal
pictogram emblems on their fascia signboards (`signSlot`-aligned) PLUS 3 modular Korean
signboard overlay plates (`hg-sign-ko-*.png`), strictly locked to `palettes/hunter-gate.json`:
  1. hg-bld-hunter-assoc-hq.png       (144x144, 9x9, signSlot 5x1 @ dx=2,dy=6) + hg-sign-ko-assoc-hq.png       (80x16, 헌터협회)
  2. hg-bld-top-guild-tower.png       (128x144, 8x9, signSlot 4x1 @ dx=2,dy=6) + hg-sign-ko-guild-tower.png    (64x16, 발할라길드)
  3. hg-bld-mana-crystal-exchange.png (112x112, 7x7, signSlot 5x1 @ dx=1,dy=4) + hg-sign-ko-mana-exchange.png  (80x16, 마정석거래소)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-w12" / "pieces"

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
    """Exact integer RGBA pixel canvas locked to discrete palette tuples."""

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
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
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
        top_left: Color,
        bottom_right: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1 - 1, y0, top_left)
        self.vline(x0, y0, y1 - 1, top_left)
        self.hline(x0 + 1, x1, y1, bottom_right)
        self.vline(x1, y0 + 1, y1, bottom_right)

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

    def sprite_map(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        cmap: dict[str, Color],
    ) -> None:
        for dy, line in enumerate(rows):
            for dx, ch in enumerate(line):
                if ch != "." and ch in cmap:
                    self.p(x0 + dx, y0 + dy, cmap[ch])

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ==============================================================================
# CRISP 9x10 PIXEL HANGUL GLYPHS (Strict 9w x 10h, Open Counters, Zero Blobs)
# ==============================================================================

# 1. "헌 터 협 회" (Korean Hunter Association HQ)
GLYPH_HEON = [
    "..#....##",
    "#####..##",
    ".......##",
    ".###.####",
    "#...#..##",
    ".###...##",
    ".......##",
    ".##......",
    ".##......",
    ".#######.",
]

GLYPH_TEO = [
    ".......##",
    "#####..##",
    "##.....##",
    "##.....##",
    "####.####",
    "##.....##",
    "##.....##",
    "##.....##",
    "#####..##",
    ".......##",
]

GLYPH_HYEOP = [
    "..#....##",
    "#####.###",
    ".......##",
    ".###.####",
    "#...#..##",
    "..#....##",
    ".#....#..",
    ".######..",
    ".#....#..",
    ".######..",
]

GLYPH_HOE = [
    "..#....##",
    "#####..##",
    ".......##",
    ".###...##",
    "#...#..##",
    ".###...##",
    ".......##",
    "..#....##",
    "######.##",
    ".......##",
]

# 2. "발 할 라 길 드" (Valhalla S-Rank Guild Tower — Korean Overlay)
GLYPH_BAL = [
    "#..#..#..",
    "#..#..#..",
    "####..###",
    "#..#..#..",
    "####..#..",
    ".######..",
    ".....##..",
    ".######..",
    ".##......",
    ".######..",
]

GLYPH_HAL = [
    "..##..#..",
    "#####.#..",
    ".###..###",
    "#...#.#..",
    ".###..#..",
    ".######..",
    ".....##..",
    ".######..",
    ".##......",
    ".######..",
]

GLYPH_RA = [
    ".....##..",
    "####.##..",
    "...#.##..",
    "...#.####",
    "####.##..",
    "#....##..",
    "#....##..",
    "####.##..",
    ".....##..",
    ".....##..",
]

GLYPH_GIL = [
    "#####..##",
    "...##..##",
    "..##...##",
    ".##....##",
    ".........",
    ".#######.",
    "......##.",
    ".#######.",
    ".##......",
    ".#######.",
]

GLYPH_DEU = [
    ".........",
    ".#######.",
    ".##......",
    ".##......",
    ".##......",
    ".##......",
    ".#######.",
    ".........",
    ".........",
    "#########",
]

# 3. "마 정 석 거 래 소" (Official Mana-Crystal Exchange Bank — Korean Overlay)
GLYPH_MA = [
    ".....##..",
    "####.##..",
    "#..#.##..",
    "#..#.##..",
    "#..#.####",
    "#..#.##..",
    "#..#.##..",
    "####.##..",
    ".....##..",
    ".....##..",
]

GLYPH_JEONG = [
    "#####..##",
    "..#....##",
    ".#.#.####",
    "#...#..##",
    "#...#..##",
    ".......##",
    "..#####..",
    ".##...##.",
    ".##...##.",
    "..#####..",
]

GLYPH_SEOK = [
    "..#....##",
    "..#....##",
    ".#.#...##",
    ".#.#.####",
    "#...#..##",
    ".......##",
    ".........",
    ".#######.",
    "......##.",
    "......##.",
]

GLYPH_GEO = [
    ".......##",
    "#####..##",
    "...##..##",
    "...##..##",
    "..##.####",
    ".##....##",
    "##.....##",
    ".......##",
    ".......##",
    ".......##",
]

GLYPH_RAE = [
    ".....#..#",
    "####.#..#",
    "...#.#..#",
    "...#.#..#",
    "####.####",
    "#....#..#",
    "#....#..#",
    "####.#..#",
    ".....#..#",
    ".....#..#",
]

GLYPH_SO = [
    ".........",
    "....#....",
    "...###...",
    "..##.##..",
    ".##...##.",
    "##.....##",
    ".........",
    "...##....",
    "...##....",
    "#########",
]


# ==============================================================================
# SHARED ARCHITECTURAL & MECHANICAL SUB-COMPONENTS
# ==============================================================================

def draw_hvac_chiller(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int = 14,
    h: int = 10,
    dark_body: bool = False,
    shadow_col: Color | None = None,
) -> None:
    """Draw a 3/4 industrial rooftop VRF chiller / AC condenser with fan & louvers."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    sh = shadow_col if shadow_col is not None else C("kuro", 0)
    # Cast shadow right + bottom
    cv.hline(x0 + 1, x1 + 1, y1 + 1, sh)
    cv.vline(x1 + 1, y0 + 2, y1 + 1, sh)

    if dark_body:
        b_out = C("kuro", 0)
        b_top = C("steel", 4)
        b_hi = C("steel", 5)
        b_face = C("steel", 2)
        b_shade = C("steel", 1)
        louver = C("kuro", 1)
    else:
        b_out = C("steel", 1)
        b_top = C("coolwhite", 4)
        b_hi = C("white", 6)
        b_face = C("coolwhite", 3)
        b_shade = C("coolwhite", 2)
        louver = C("steel", 2)

    # 3/4 top lid (2px deep)
    cv.hline(x0 + 1, x1 - 1, y0, b_out)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, b_top)
    cv.p(x0, y0 + 1, b_out)
    cv.p(x1, y0 + 1, b_out)
    # Front casing
    cv.box(x0, y0 + 2, x1, y1, b_out, b_face)
    cv.hline(x0 + 1, x1 - 1, y0 + 2, b_hi)
    cv.vline(x1 - 1, y0 + 3, y1 - 1, b_shade)

    # Circular fan shroud on left side
    fx = x0 + 4
    fy = y0 + 5
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                blade = (dx * dy >= 0) and ((dx + dy) % 2 == 0)
                cv.p(fx + dx, fy + dy, C("kuro", 2 if blade else 0))
    cv.p(fx, fy, C("steel", 5))
    cv.p(fx - 1, fy - 1, C("steel", 3))

    # Service louver panel & LED status on right side
    if w >= 12:
        cv.vline(x0 + 8, y0 + 3, y1 - 1, b_shade)
        for ly in range(y0 + 4, y1 - 1, 2):
            cv.hline(x0 + 9, x1 - 2, ly, louver)
        cv.p(x1 - 2, y0 + 3, C("teal", 4))
        cv.p(x0 + 9, y0 + 3, C("yellow", 4))


def draw_granite_pilaster(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    ramp: str = "stone",
    course_h: int = 5,
    fluted: bool = True,
    seed: int = 17,
) -> None:
    """Sculpt a monumental ashlar granite/limestone pilaster with courses & fluting."""
    w = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        ry = y - y0
        is_joint = (ry > 0) and (ry % course_h == 0)
        is_bevel = (ry % course_h == 1)
        c_row = ry // course_h
        for x in range(x0, x1 + 1):
            rx = x - x0
            if rx == 0:
                idx = 1
            elif rx == w - 1:
                idx = 1
            elif rx == 1:
                idx = 6 if is_bevel else 5
            elif rx == w - 2:
                idx = 3
            else:
                n = _hnoise(x, c_row, seed)
                idx = 5 if n < 120 else (4 if n < 220 else 6)
                if fluted and w >= 7 and rx in (3, w - 4) and not is_joint:
                    idx = max(2, idx - 1)
            if is_joint and 0 < rx < w - 1:
                idx = max(2, idx - 2)
            elif is_bevel and 1 < rx < w - 2:
                idx = min(len(R[ramp]) - 1, idx + 1)
            cv.p(x, y, C(ramp, idx))


def draw_bollard(
    cv: Canvas,
    cx: int,
    y_base: int,
    h: int = 7,
    body_ramp: str = "steel",
    cap_gold: bool = True,
) -> None:
    """Draw a 3/4 street security bollard with reflective brass/cyan collar."""
    y0 = y_base - h + 1
    # Ground shadow to bottom-right
    cv.hline(cx - 1, cx + 3, y_base, C("kuro", 0))
    # Bollard cylinder (width 4px: cx-1 .. cx+2)
    for y in range(y0 + 1, y_base):
        cv.p(cx - 1, y, C(body_ramp, 0))
        cv.p(cx, y, C(body_ramp, 4))
        cv.p(cx + 1, y, C(body_ramp, 2))
        cv.p(cx + 2, y, C(body_ramp, 0))
    # Top 3/4 cap & glowing/brass ring
    cv.hline(cx - 1, cx + 2, y0, C("yellow", 4) if cap_gold else C("coolwhite", 5))
    cv.p(cx, y0, C("yellow", 5) if cap_gold else C("white", 6))
    cv.hline(cx - 1, cx + 2, y0 + 2, C("yellow", 4) if cap_gold else C("teal", 4))
    cv.p(cx, y0 + 2, C("yellow", 5) if cap_gold else C("teal", 5))


# ==============================================================================
# BUILDING 1: hg-bld-hunter-assoc-hq.png (9x9 = 144x144px)
# Grand Korean Hunter Association Headquarters (대한헌터협회 본부 청사 - "헌터협회")
# ==============================================================================

WINGED_SWORD_CREST = [
    "...........WW...........",
    "..........WWWW..........",
    "..YYYY....WSSW....YYYY..",
    "...YYYYY..WSSW..YYYYY...",
    "....YYYYYYWSSWYYYYYY....",
    "...OOOOOYYWSSWYYOOOOO...",
    ".....YYYYGGGGGGYYYY.....",
    ".......OOYYTTYYOO.......",
    ".........YYYYYY.........",
    "..........YOOY..........",
    "...........YY...........",
]


def _draw_hq_roof_helipad(cv: Canvas, cx: int, cy: int) -> None:
    """Draw 3/4 foreshortened octagonal/elliptical rooftop Helipad ('H') at (cx, cy)."""
    rx_outer = 24.0
    ry_outer = 11.5
    rx_ring = 20.5
    ry_ring = 9.6
    rx_inner = 18.0
    ry_inner = 8.2

    for y in range(cy - 13, cy + 14):
        for x in range(cx - 26, cx + 27):
            dx = x - cx
            dy = y - cy
            d_out = (dx / rx_outer) ** 2 + (dy / ry_outer) ** 2
            if d_out > 1.08:
                continue
            # Raised 1px bevel lip & cast shadow
            if d_out > 0.94:
                if dy > 0 or dx > 10:
                    cv.p(x, y, C("kuro", 0))
                else:
                    cv.p(x, y, C("steel", 3))
                continue

            d_ring = (dx / rx_ring) ** 2 + (dy / ry_ring) ** 2
            d_in = (dx / rx_inner) ** 2 + (dy / ry_inner) ** 2

            if d_in <= 1.0:
                # Dark anti-skid tarmac pad
                n = _hnoise(x, y, 71)
                t_idx = 1 if n < 120 else (2 if n < 215 else 0)
                cv.p(x, y, C("tarmac", t_idx))
            elif d_ring <= 1.0:
                # Crisp aviation yellow circle marking
                is_light = (dx + dy) < 0
                cv.p(x, y, C("yellow", 5 if is_light else 4))
            else:
                cv.p(x, y, C("asphalt", 1))

    # Universal VTOL compass-diamond landing reticle inside helipad (zero Latin letters!)
    for d in range(-7, 8):
        cv.p(cx + d, cy, C("white", 6 if abs(d) <= 4 else 4))
    for d in range(-5, 6):
        cv.p(cx, cy + d, C("white", 6 if abs(d) <= 3 else 4))
    # Inner painted octagonal landing target ring + cyan center beacon
    for dy in range(-3, 4):
        span = 5 - abs(dy)
        cv.p(cx - span, cy + dy, C("orange", 5 if dy <= 0 else 4))
        cv.p(cx + span, cy + dy, C("orange", 5 if dy <= 0 else 4))
    cv.hline(cx - 2, cx + 2, cy - 3, C("orange", 5))
    cv.hline(cx - 2, cx + 2, cy + 3, C("orange", 4))
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, C("teal", 5))
    cv.p(cx, cy, C("white", 6))

    # Approach chevrons (west & east)
    for sgn in (-1, 1):
        ax = cx + sgn * 13
        cv.p(ax, cy, C("yellow", 4))
        cv.p(ax - sgn, cy - 1, C("yellow", 4))
        cv.p(ax - sgn, cy + 1, C("yellow", 4))

    # 8 Perimeter green/cyan helipad inset lights around outer rim
    perimeter_pts = [
        (cx, cy - 11),
        (cx, cy + 11),
        (cx - 23, cy),
        (cx + 23, cy),
        (cx - 17, cy - 8),
        (cx + 17, cy - 8),
        (cx - 17, cy + 8),
        (cx + 17, cy + 8),
    ]
    for lx, ly in perimeter_pts:
        cv.p(lx, ly, C("teal", 5))
        cv.p(lx + 1, ly, C("teal", 2))


def _draw_hq_mana_radar_dome(cv: Canvas, cx: int, base_y: int) -> None:
    """Draw geodesic Mana-Detection Radome & telemetry pedestal on Association roof."""
    # Cast shadow on deck
    cv.rect(cx - 8, base_y - 1, cx + 11, base_y + 1, C("kuro", 0))

    # Octagonal steel & navy telemetry base (y = base_y - 5 .. base_y)
    for y in range(base_y - 5, base_y + 1):
        for x in range(cx - 8, cx + 9):
            dx = x - cx
            if abs(dx) == 8 and y in (base_y - 5, base_y):
                continue
            if abs(dx) >= 7:
                col = C("navy", 0)
            elif dx < -2:
                col = C("steel", 4)
            elif dx <= 2:
                col = C("steel", 3)
            else:
                col = C("steel", 1)
            if y == base_y - 5:
                col = C("coolwhite", 4)
            cv.p(x, y, col)

    # Glowing cyan mana-sensor ring around collar (y = base_y - 3)
    cv.hline(cx - 6, cx + 6, base_y - 3, C("teal", 4))
    cv.hline(cx - 3, cx + 1, base_y - 3, C("teal", 5))
    cv.p(cx - 5, base_y - 2, C("yellow", 4))
    cv.p(cx + 5, base_y - 2, C("blue", 4))

    # Spherical geodesic radome (center at cx, base_y - 11, radius 8.2)
    dc_y = base_y - 11
    rad = 8.2
    for y in range(dc_y - 8, base_y - 4):
        for x in range(cx - 8, cx + 9):
            dx = x - cx
            dy = y - dc_y
            dist = math.hypot(dx, dy)
            if dist > rad:
                continue
            if dist > rad - 1.05:
                cv.p(x, y, C("steel", 1 if dx + dy > 0 else 2))
                continue
            # 3D sphere lighting from top-left (-3, -3)
            ld = math.hypot(dx + 2.8, dy + 3.0)
            if ld < 2.6:
                col = C("white", 6)
            elif ld < 5.2:
                col = C("coolwhite", 5)
            elif ld < 8.0:
                col = C("coolwhite", 4)
            elif ld < 10.6:
                col = C("coolwhite", 2)
            else:
                col = C("coolwhite", 0)
            # Geodesic panel seam lattice
            if (dx + dy) % 5 == 0 or (dx - dy) % 5 == 0:
                if ld >= 2.8:
                    col = C("tile", 4 if ld < 8.0 else 2)
            # Horizontal glowing mana scanner slit across equator
            if dy == 0 and abs(dx) <= 6:
                col = C("teal", 5 if abs(dx) <= 2 else 3)
            cv.p(x, y, col)

    # Lightning / mana-wave spire tip on top of dome
    cv.vline(cx, dc_y - 11, dc_y - 8, C("steel", 4))
    cv.p(cx, dc_y - 12, C("teal", 5))
    cv.p(cx - 1, dc_y - 10, C("yellow", 5))
    cv.p(cx + 1, dc_y - 10, C("yellow", 4))


def _draw_hq_curtain_bay(
    cv: Canvas,
    x0: int,
    x1: int,
    y3f_top: int,
    y3f_bot: int,
    y2f_top: int,
    y2f_bot: int,
    cols: int,
    bay_kind: str,
) -> None:
    """Render recessed navy/teal curtain-wall bay with mullions & rich interior rooms."""
    # Deep recessed frame surround
    cv.box(x0, y3f_top, x1, y2f_bot, C("navy", 0), C("navy", 1))
    cv.hline(x0, x1, y3f_top, C("steel", 1))
    cv.hline(x0 + 1, x1 - 1, y3f_top + 1, C("kuro", 0))

    inner_x0 = x0 + 2
    inner_x1 = x1 - 2
    span_w = inner_x1 - inner_x0 + 1
    pane_w = max(5, (span_w - (cols - 1) * 2) // cols)

    # Compute pane x-ranges
    panes: list[tuple[int, int]] = []
    cur_x = inner_x0
    for ci in range(cols):
        px1 = inner_x1 if ci == cols - 1 else min(inner_x1, cur_x + pane_w - 1)
        panes.append((cur_x, px1))
        cur_x = px1 + 3

    # --- 3F WINDOWS (Command Center / Executive Offices) ---
    for ci, (px0, px1) in enumerate(panes):
        for y in range(y3f_top + 2, y3f_bot):
            ry = y - (y3f_top + 2)
            for x in range(px0, px1 + 1):
                # Base deep blue-navy architectural glass gradient
                if ry < 4:
                    col = C("navy", 1)
                elif ry < 10:
                    col = C("blue", 1)
                elif ry < 15:
                    col = C("blue", 2)
                else:
                    col = C("glass", 2)

                # Subtle diagonal sky sheen (soft 1-step tint, never white X!)
                diag = (x - px0) + ry
                if diag in (5, 6, 7) and ry < 12:
                    col = C("glass", 4 if diag == 6 else 3)

                cv.p(x, y, col)

        # Interior ceiling LED troffer bar visible near top of 3F
        if px1 - px0 >= 5:
            cv.hline(px0 + 2, px1 - 2, y3f_top + 4, C("coolwhite", 5))
            cv.hline(px0 + 2, px1 - 2, y3f_top + 5, C("glass", 4))

        # Interior storytelling per bay
        if bay_kind == "center":
            # Panoramic Gate Crisis Situation Screen across center panes!
            sy0 = y3f_top + 7
            sy1 = y3f_bot - 5
            if ci in (1, 2):
                cv.box(px0 + 1, sy0, px1 - 1, sy1, C("navy", 0), C("teal", 2))
                # Glowing tactical grid & S-Rank Red Gate alert blip
                cv.hline(px0 + 2, px1 - 2, sy0 + 2, C("teal", 4))
                cv.vline((px0 + px1) // 2, sy0 + 1, sy1 - 1, C("teal", 3))
                if ci == 1:
                    cv.rect(px0 + 3, sy0 + 3, px0 + 4, sy0 + 4, C("red", 4))
                    cv.p(px0 + 3, sy0 + 3, C("orange", 5))
                else:
                    cv.rect(px1 - 5, sy0 + 3, px1 - 4, sy0 + 4, C("yellow", 5))
                    cv.p(px0 + 3, sy1 - 2, C("teal", 5))
            else:
                # Side telemetry monitors
                cv.rect(px0 + 2, sy0 + 2, px1 - 2, sy1, C("blue", 3))
                cv.hline(px0 + 2, px1 - 2, sy0 + 3, C("teal", 5))
            # Dark operator console desks along 3F sill
            cv.hline(px0 + 1, px1 - 1, y3f_bot - 3, C("kuro", 1))
            cv.hline(px0 + 2, px1 - 2, y3f_bot - 4, C("steel", 3))
        else:
            # Wing offices: Venetian blinds on upper half + warm desk lamp / bookshelf
            for by in range(y3f_top + 3, y3f_top + 9, 2):
                cv.hline(px0 + 1, px1 - 1, by, C("coolwhite", 3))
            cv.hline(px0 + 1, px1 - 1, y3f_bot - 3, C("darkwood", 3))
            if (ci == 0 and bay_kind == "left") or (ci == 1 and bay_kind == "right"):
                # Warm banker's lamp & monitor on desk
                cv.rect(px0 + 2, y3f_bot - 6, px0 + 4, y3f_bot - 4, C("yellow", 5))
                cv.p(px0 + 3, y3f_bot - 7, C("orange", 4))
                cv.rect(px1 - 4, y3f_bot - 6, px1 - 2, y3f_bot - 4, C("teal", 4))
            else:
                # Potted plant & filing cabinet silhouette
                cv.rect(px0 + 2, y3f_bot - 8, px0 + 4, y3f_bot - 4, C("steel", 2))
                cv.rect(px1 - 4, y3f_bot - 7, px1 - 2, y3f_bot - 5, C("foliage", 4))
                cv.p(px1 - 3, y3f_bot - 4, C("brick", 3))

    # --- SPANDREL BAND BETWEEN 3F & 2F (y3f_bot .. y2f_top) ---
    cv.rect(x0 + 1, y3f_bot, x1 - 1, y2f_top, C("navy", 1))
    cv.hline(x0 + 1, x1 - 1, y3f_bot, C("steel", 4))
    cv.hline(x0 + 1, x1 - 1, y3f_bot + 1, C("navy", 0))
    # Brushed brass architectural belt strip
    mid_sp = (y3f_bot + y2f_top) // 2
    cv.hline(x0 + 1, x1 - 1, mid_sp, C("yellow", 4))
    cv.hline(x0 + 1, x1 - 1, mid_sp + 1, C("yellow", 2))
    cv.hline(x0 + 1, x1 - 1, y2f_top, C("steel", 2))

    # --- 2F WINDOWS (Hunter Rank Appraisal & Registry) ---
    for ci, (px0, px1) in enumerate(panes):
        for y in range(y2f_top + 1, y2f_bot - 1):
            ry = y - (y2f_top + 1)
            for x in range(px0, px1 + 1):
                if ry < 4:
                    col = C("glass", 1)
                elif ry < 10:
                    col = C("glass", 2)
                elif ry < 15:
                    col = C("teal", 1)
                else:
                    col = C("teal", 2)
                diag = (x - px0) + ry
                if diag in (4, 5) and ry < 10:
                    col = C("glass", 4)
                cv.p(x, y, col)

        # Warm interior office ceiling strip
        if px1 - px0 >= 5:
            cv.hline(px0 + 2, px1 - 2, y2f_top + 3, C("cream", 6))

        if bay_kind == "center" and ci in (1, 2):
            # Cylindrical Mana-Rank Awakening Scanner Pods glowing cyan!
            mx = (px0 + px1) // 2
            cv.rect(mx - 2, y2f_top + 6, mx + 2, y2f_bot - 3, C("teal", 3))
            cv.vline(mx, y2f_top + 6, y2f_bot - 3, C("teal", 5))
            cv.vline(mx - 1, y2f_top + 7, y2f_bot - 4, C("white", 6))
            cv.hline(mx - 3, mx + 3, y2f_top + 6, C("steel", 4))
            cv.hline(mx - 3, mx + 3, y2f_bot - 3, C("yellow", 4))
        else:
            # Registry counter desks with glowing dual monitors
            cv.hline(px0 + 1, px1 - 1, y2f_bot - 4, C("wood", 4))
            cv.hline(px0 + 1, px1 - 1, y2f_bot - 3, C("darkwood", 2))
            cv.rect(px0 + 2, y2f_bot - 7, px0 + 5, y2f_bot - 5, C("glass", 5))
            if px1 - px0 >= 8:
                cv.rect(px1 - 4, y2f_bot - 7, px1 - 2, y2f_bot - 5, C("yellow", 4))

    # --- VERTICAL ALUMINUM MULLIONS (2px 3D shaded) ---
    for ci in range(cols - 1):
        mx = panes[ci][1] + 1
        for y in range(y3f_top + 1, y2f_bot):
            if y3f_bot < y < y2f_top:
                cv.p(mx, y, C("navy", 2))
                cv.p(mx + 1, y, C("navy", 0))
            else:
                cv.p(mx, y, C("coolwhite", 4))
                cv.p(mx + 1, y, C("steel", 2))
        cv.vline(mx - 1, y3f_top + 2, y3f_bot - 1, C("navy", 0))
        cv.vline(mx - 1, y2f_top + 1, y2f_bot - 2, C("navy", 0))

    # Bottom stone window sill
    cv.hline(x0, x1, y2f_bot - 1, C("coolwhite", 4))
    cv.hline(x0, x1, y2f_bot, C("stone", 2))


def build_hunter_assoc_hq() -> Canvas:
    """Build 144x144 (9x9) Korean Hunter Association HQ (`hg-bld-hunter-assoc-hq.png`)."""
    cv = Canvas(144, 144)

    # ------------------------------------------------------------------
    # 0. Soft Architectural Drop Shadow (Right Side & Sidewalk Plinth)
    # ------------------------------------------------------------------
    cv.rect(139, 9, 142, 142, C("kuro", 0))
    cv.vline(143, 12, 141, C("pavement", 0))
    cv.rect(6, 142, 141, 143, C("kuro", 0))

    # ------------------------------------------------------------------
    # 1. Deep 3/4 Recessed Rooftop Slab & Stepped Civic Crown (y=1..38)
    # ------------------------------------------------------------------
    # Outer granite parapet shell (x=4..138, y=5..37)
    cv.box(4, 5, 138, 37, C("stone", 0), C("stone", 3))
    # Stepped corner granite piers (x=3..11 and x=131..139, y=3..9)
    for px0, px1 in [(3, 11), (131, 139)]:
        cv.box(px0, 3, px1, 9, C("stone", 0), C("stone", 5))
        cv.hline(px0 + 1, px1 - 1, 4, C("coolwhite", 5))
        cv.hline(px0 + 1, px1 - 1, 8, C("stone", 2))

    # Central stepped civic crest on north parapet (x=44..98, y=1..7)
    cv.box(44, 2, 98, 7, C("stone", 0), C("stone", 5))
    cv.hline(45, 97, 3, C("coolwhite", 5))
    cv.box(54, 1, 88, 5, C("stone", 0), C("coolwhite", 4))
    cv.hline(55, 87, 2, C("white", 6))
    # Golden brass inlay bar on north civic crest
    cv.hline(58, 84, 4, C("yellow", 4))
    cv.hline(64, 78, 4, C("yellow", 5))

    # North parapet top coping & shaded inner north wall (y=5..10)
    for x in range(12, 131):
        if not (44 <= x <= 98):
            cv.p(x, 5, C("stone", 0))
            cv.p(x, 6, C("coolwhite", 5) if x % 14 != 0 else C("stone", 3))
    cv.hline(7, 135, 7, C("stone", 3))
    cv.hline(7, 135, 8, C("stone", 2))
    cv.hline(7, 135, 9, C("stone", 1))
    cv.hline(7, 135, 10, C("kuro", 0))

    # Left & right side parapet coping (x=4..7 and x=135..138)
    for y in range(7, 35):
        cv.p(4, y, C("stone", 0))
        cv.p(5, y, C("coolwhite", 5) if y % 8 != 0 else C("stone", 3))
        cv.p(6, y, C("stone", 4))
        cv.p(7, y, C("stone", 1))
        cv.p(135, y, C("stone", 2))
        cv.p(136, y, C("stone", 4))
        cv.p(137, y, C("stone", 3) if y % 8 != 0 else C("stone", 1))
        cv.p(138, y, C("stone", 0))

    # Recessed waterproof slate-grey roof deck (x=8..134, y=11..34)
    for y in range(11, 35):
        for x in range(8, 135):
            gx = (x - 8) % 16 == 0
            gy = (y - 11) % 8 == 0
            if gx or gy:
                col = C("pavement", 1)
            else:
                n = _hnoise(x, y, 23)
                col = C("pavement", 2 if n < 145 else (3 if n < 225 else 1))
            if y == 11 or x == 8:
                col = C("kuro", 1)
            cv.p(x, y, col)

    # Left Rooftop Armored Elevator Penthouse (x=10..33, y=2..23)
    cv.rect(12, 22, 36, 25, C("kuro", 0))  # cast shadow on deck
    # Penthouse roof slab (y=2..5)
    cv.box(9, 2, 34, 5, C("steel", 0), C("coolwhite", 4))
    cv.hline(10, 33, 3, C("white", 6))
    cv.hline(10, 33, 5, C("navy", 2))
    # Penthouse front wall (y=6..22)
    cv.box(10, 6, 33, 22, C("steel", 0), C("steel", 3))
    cv.hline(11, 32, 7, C("navy", 3))
    cv.vline(11, 7, 21, C("steel", 4))
    cv.vline(32, 7, 21, C("steel", 1))
    # Mechanical intake louvers (x=13..21, y=9..16)
    cv.box(13, 9, 21, 16, C("steel", 1), C("kuro", 1))
    for ly in range(10, 16, 2):
        cv.hline(14, 20, ly, C("steel", 4))
    # Armored access door & card reader (x=24..30, y=9..21)
    cv.box(24, 9, 30, 21, C("kuro", 0), C("navy", 2))
    cv.box(25, 11, 29, 14, C("steel", 1), C("glass", 4))
    cv.p(29, 16, C("yellow", 5))
    cv.p(23, 15, C("teal", 5))
    # Red aviation warning beacon on penthouse corner
    cv.p(32, 0, C("orange", 5))
    cv.rect(31, 1, 33, 2, C("red", 4))

    # Cable tray & drainage grates along south deck
    cv.hline(12, 42, 29, C("steel", 4))
    cv.hline(12, 42, 30, C("steel", 2))
    for gx in (15, 38, 98, 128):
        cv.rect(gx, 32, gx + 3, 33, C("kuro", 0))
        cv.p(gx + 1, 32, C("steel", 3))
        cv.p(gx + 2, 33, C("steel", 3))

    # Center Rooftop: 3/4 Helipad ("H") at (cx=69, cy=22)
    _draw_hq_roof_helipad(cv, cx=69, cy=22)

    # Right Rooftop: Mana-Detection Geodesic Radar Dome (cx=109, base_y=24)
    _draw_hq_mana_radar_dome(cv, cx=109, base_y=24)

    # Right Rooftop: Dual Industrial VRF HVAC Chillers (x=121..133, y=12..32)
    draw_hvac_chiller(cv, 121, 11, w=13, h=9, dark_body=False)
    draw_hvac_chiller(cv, 121, 22, w=13, h=9, dark_body=False)
    # Refrigerant pipe linking chillers
    cv.vline(119, 15, 28, C("coolwhite", 5))
    cv.vline(120, 15, 28, C("steel", 2))

    # Perimeter rooftop safety handrail along south inner edge (y=32..34)
    for rx in range(10, 133, 8):
        cv.vline(rx, 31, 34, C("steel", 4))
    cv.hline(10, 132, 31, C("coolwhite", 4))

    # Projecting South Cornice & Entablature (x=2..140, y=35..40)
    cv.hline(2, 140, 35, C("stone", 0))
    cv.hline(3, 139, 36, C("white", 6))
    cv.hline(3, 139, 37, C("coolwhite", 4))
    # Classical dentil block rhythm under cornice (y=38)
    for x in range(3, 140):
        cv.p(x, 38, C("stone", 5 if (x // 2) % 2 == 0 else 2))
    cv.hline(3, 139, 39, C("stone", 1))
    cv.hline(3, 139, 40, C("kuro", 0))
    for y in range(36, 40):
        cv.p(2, y, C("stone", 0))
        cv.p(140, y, C("stone", 0))

    # ------------------------------------------------------------------
    # 2. Monumental Granite & Navy Curtain-Wall Upper Facade (y=41..95)
    # ------------------------------------------------------------------
    # Full stone backing
    cv.rect(3, 41, 139, 95, C("stone", 4))
    cv.vline(3, 41, 141, C("stone", 0))
    cv.vline(139, 41, 141, C("stone", 0))

    # 4 Monumental Fluted Granite Pilasters framing 3 Curtain-Wall Bays
    draw_granite_pilaster(cv, 4, 13, 41, 95, ramp="stone", course_h=5, fluted=True, seed=11)
    draw_granite_pilaster(cv, 42, 47, 41, 95, ramp="stone", course_h=5, fluted=False, seed=12)
    draw_granite_pilaster(cv, 95, 100, 41, 95, ramp="stone", course_h=5, fluted=False, seed=13)
    draw_granite_pilaster(cv, 129, 138, 41, 95, ramp="stone", course_h=5, fluted=True, seed=14)

    # Architectural brass sconces on pilasters (y=43..45)
    for sx in (8, 44, 97, 133):
        cv.rect(sx, 43, sx + 1, 44, C("orange", 5))
        cv.hline(sx - 1, sx + 2, 45, C("orange", 3))

    # Left Wing Curtain Bay (x=14..41), Center Grand Bay (x=48..94), Right Wing (x=101..128)
    _draw_hq_curtain_bay(cv, 14, 41, 42, 65, 70, 94, cols=2, bay_kind="left")
    _draw_hq_curtain_bay(cv, 48, 94, 42, 65, 70, 94, cols=4, bay_kind="center")
    _draw_hq_curtain_bay(cv, 101, 128, 42, 65, 70, 94, cols=2, bay_kind="right")

    # ------------------------------------------------------------------
    # 3. Grand Fascia Signboard (y=96..110 + shadow y=111 -> exact dy=6! signSlot dx=2,w=5 -> x=32..111)
    #    100% Language-Universal Pictogram: Winged Hunter Star-Shield & Crossed Blades Crest
    # ------------------------------------------------------------------
    cv.box(3, 96, 139, 110, C("navy", 0), C("navy", 0))
    # Beveled platinum & warm-gold double frame
    cv.bevel_box(4, 96, 138, 110, C("yellow", 5), C("yellow", 2), C("navy", 0))
    cv.box(5, 97, 137, 109, C("orange", 4))

    # Rich royal-navy interior signboard gradient with subtle pin-dots (y=98..108)
    for y in range(98, 109):
        for x in range(6, 137):
            if y == 98 and x % 4 == 0:
                col = C("navy", 2)
            elif y == 108 and x % 4 == 2:
                col = C("navy", 2)
            else:
                col = C("navy", 1 if 100 <= y <= 105 else 0)
            cv.p(x, y, col)

    # Subtle architectural brass stiles demarcating the 5-tile signSlot (x=32..111)
    for sx_div in (31, 112):
        cv.vline(sx_div, 97, 109, C("orange", 3))

    # Flanking Fascia Wings outside signSlot (Left x=8..28, Right x=115..135):
    # Symmetric Non-Text Rank-Star & Laurel Chevron Plaques (ZERO English/Hangul!)
    for wx0, wx1 in [(8, 28), (115, 135)]:
        wcx = (wx0 + wx1) // 2
        cv.bevel_box(wx0, 99, wx1, 107, C("yellow", 4), C("navy", 0), C("navy", 1))
        # Horizontal platinum-gold wing molding bars
        cv.hline(wx0 + 2, wcx - 4, 102, C("orange", 5))
        cv.hline(wx0 + 3, wcx - 4, 104, C("yellow", 4))
        cv.hline(wcx + 4, wx1 - 2, 102, C("orange", 5))
        cv.hline(wcx + 4, wx1 - 3, 104, C("yellow", 4))
        # Central 4-point cyan/gold compass star pip
        cv.vline(wcx, 100, 106, C("orange", 5))
        cv.hline(wcx - 2, wcx + 2, 103, C("orange", 5))
        cv.p(wcx, 103, C("teal", 5))

    # Overhead warm fascia downlights along top rim
    for lx in (18, 46, 71, 97, 125):
        cv.hline(lx - 1, lx + 1, 96, C("white", 6))
        cv.hline(lx - 2, lx + 2, 97, C("orange", 5))

    # CENTERED PICTOGRAM EMBLEM INSIDE signSlot (x=32..111, y=97..109, cx=71..72):
    # Winged Hunter Star-Shield & Crossed Blades Crest!
    # 1) Diagonal Crossed Platinum-Cyan Greatswords behind the shield (x=53..90, y=98..108)
    for d in range(11):
        # Left-to-right blade (top-left tip at 56,98 -> bottom-right hilt at 87,108)
        bx_l = 58 + d * 2
        by_l = 98 + d
        cv.p(bx_l, by_l, C("white" if d < 4 else "steel", 6 if d < 4 else 5))
        cv.p(bx_l + 1, by_l, C("glass", 5))
        # Right-to-left blade (top-right tip at 85,98 -> bottom-left hilt at 56,108)
        bx_r = 85 - d * 2
        cv.p(bx_r, by_l, C("white" if d < 4 else "steel", 6 if d < 4 else 5))
        cv.p(bx_r - 1, by_l, C("glass", 5))
    # Sword tips & golden crossguards/pommels at outer corners
    cv.p(57, 98, C("white", 6))
    cv.p(86, 98, C("white", 6))
    for hx, hy in [(58, 107), (59, 106), (60, 108), (85, 107), (84, 106), (83, 108)]:
        cv.p(hx, hy, C("orange", 5))
    cv.p(57, 108, C("teal", 5))
    cv.p(86, 108, C("teal", 5))

    # 2) Sweeping 3-Pinion Golden & Platinum Hunter Wings (Left x=42..63, Right x=80..101)
    wing_tiers = [
        (99, 42, 63, 80, 101, "orange", 5, "cha", 7),
        (100, 44, 63, 80, 99, "cha", 7, "white", 6),
        (101, 46, 63, 80, 97, "orange", 4, "orange", 5),
        (102, 45, 63, 80, 98, "orange", 5, "cha", 7),
        (103, 48, 63, 80, 95, "orange", 4, "orange", 5),
        (104, 51, 64, 79, 92, "orange", 5, "yellow", 5),
        (105, 55, 64, 79, 88, "orange", 3, "orange", 4),
    ]
    for wy, lx0, lx1, rx0, rx1, r_base, i_base, r_tip, i_tip in wing_tiers:
        cv.hline(lx0, lx1, wy, C(r_base, i_base))
        cv.hline(lx0, lx0 + 3, wy, C(r_tip, i_tip))
        cv.hline(rx0, rx1, wy, C(r_base, i_base))
        cv.hline(rx1 - 3, rx1, wy, C(r_tip, i_tip))

    # 3) Central Royal Sapphire & Gold Hunter Heater-Shield (x=64..79, y=98..108, cx=71..72)
    for sy in range(98, 109):
        dy = sy - 98
        half = 7 if dy <= 5 else max(2, 7 - (dy - 5))
        sx0 = 71 - half
        sx1 = 72 + half
        for sx in range(sx0, sx1 + 1):
            is_border = sx in (sx0, sx1) or sy == 98 or sy == 108 or (dy > 5 and sx in (sx0 + 1, sx1 - 1))
            if is_border:
                cv.p(sx, sy, C("orange", 5 if (sx + sy) < 172 else 4))
            else:
                cv.p(sx, sy, C("blue", 3 if sx <= 71 else 2))
    # Blazing 4-Point Hunter Star Emblem at shield heart (cx=71..72, cy=102..103)
    cv.rect(71, 100, 72, 106, C("teal", 5))
    cv.rect(68, 102, 75, 103, C("teal", 5))
    cv.rect(70, 101, 73, 104, C("glass", 6))
    cv.rect(71, 102, 72, 103, C("white", 6))
    # Crown gem above shield
    cv.hline(70, 73, 98, C("cha", 7))
    cv.rect(71, 97, 72, 98, C("white", 6))

    # Cast shadow under projecting fascia (y=111 = bottom row of dy=6!)
    cv.hline(3, 139, 111, C("kuro", 0))

    # ------------------------------------------------------------------
    # 4. 1F Grand Colonnade Lobby & Centered Double Glass Doors (y=112..143)
    # ------------------------------------------------------------------
    cv.rect(4, 112, 138, 138, C("stone", 3))
    cv.hline(4, 138, 112, C("stone", 1))

    # 4 Grand Fluted Colonnade Pillars with Brass Capitals & Carved Bases
    pillars = [(4, 13), (42, 49), (93, 100), (129, 138)]
    for px0, px1 in pillars:
        draw_granite_pilaster(cv, px0, px1, 112, 137, ramp="stone", course_h=6, fluted=True, seed=31)
        # Brass capital collar (y=112..113)
        cv.hline(px0, px1, 112, C("orange", 4))
        cv.hline(px0 + 1, px1 - 1, 113, C("yellow", 3))
        # Stepped granite plinth base (y=135..137)
        cv.box(px0, 135, px1, 137, C("stone", 1), C("coolwhite", 4))

    # --- LEFT 1F WINDOW: Gate Crisis Dispatch Board & Waiting Lounge (x=15..40, y=113..135) ---
    cv.bevel_box(15, 113, 40, 135, C("steel", 2), C("coolwhite", 4), C("navy", 0))
    cv.box(16, 114, 39, 134, C("steel", 4), C("navy", 1))
    # Warm lobby ceiling glow inside left window
    cv.hline(18, 37, 115, C("cream", 6))
    cv.hline(18, 37, 116, C("orange", 4))
    # Digital Gate Raid Status Board inside left lobby (x=18..31, y=118..127)
    cv.box(18, 118, 31, 127, C("steel", 3), C("kuro", 0))
    cv.hline(19, 30, 120, C("red", 4))      # S-Rank Red Gate row
    cv.p(20, 120, C("orange", 5))
    cv.hline(19, 28, 122, C("blue", 4))     # A-Rank Blue Gate row
    cv.hline(19, 29, 124, C("teal", 4))     # B-Rank Gate row
    cv.hline(19, 26, 125, C("orange", 4))   # C-Rank Gate row
    # Leather waiting sofa & potted plant visible at bottom of left window
    cv.rect(18, 129, 28, 133, C("cha", 3))
    cv.hline(18, 28, 129, C("cha", 5))
    cv.rect(33, 126, 37, 130, C("foliage", 4))
    cv.p(34, 127, C("foliage", 5))
    cv.rect(34, 131, 36, 133, C("brick", 4))
    for d in range(4):
        cv.p(17 + d, 115 + (3 - d), C("glass", 5))

    # --- RIGHT 1F WINDOW: Mana-Rank Kiosk & Reception Lounge (x=102..127, y=113..135) ---
    cv.bevel_box(102, 113, 127, 135, C("steel", 2), C("coolwhite", 4), C("navy", 0))
    cv.box(103, 114, 126, 134, C("steel", 4), C("navy", 1))
    cv.hline(105, 124, 115, C("cream", 6))
    cv.hline(105, 124, 116, C("orange", 4))
    # Two Self-Service Hunter License & Awakening Kiosks (x=106..112, x=115..121)
    for kx in (106, 115):
        cv.box(kx, 119, kx + 6, 133, C("steel", 1), C("coolwhite", 3))
        cv.rect(kx + 1, 121, kx + 5, 125, C("teal", 4))
        cv.hline(kx + 2, kx + 4, 122, C("white", 6))
        cv.hline(kx + 1, kx + 5, 127, C("blue", 4))
        cv.p(kx + 3, 120, C("orange", 5))
    for d in range(4):
        cv.p(104 + d, 115 + (3 - d), C("glass", 5))

    # --- CENTERED GRAND ENTRANCE BAY (x=50..92, centered at x=71 -> dx=3..5!) ---
    # Projecting 3/4 Brass & Navy Canopy Marquee (x=48..94, y=112..116)
    cv.box(48, 112, 94, 115, C("navy", 0), C("navy", 2))
    cv.hline(49, 93, 113, C("orange", 5))
    cv.hline(49, 93, 114, C("yellow", 4))
    # Warm LED soffit spotlights under marquee (y=115..116)
    cv.hline(49, 93, 116, C("kuro", 0))
    for sx in (55, 65, 77, 87):
        cv.hline(sx - 1, sx + 1, 115, C("white", 6))
        cv.hline(sx - 2, sx + 2, 116, C("orange", 5))

    # Grand Lobby Recess & Glowing Warm Marble Reception Visible Inside (x=50..92, y=117..138)
    cv.rect(50, 117, 92, 138, C("cream", 4))
    # Side glazed sidelights (x=51..56 and x=86..91) showing warm lit columns & flags
    for sl_x0, sl_x1 in [(51, 56), (86, 91)]:
        cv.box(sl_x0, 117, sl_x1, 137, C("steel", 1), C("glass", 2))
        cv.vline(sl_x0 + 2, 118, 134, C("cream", 5))
        cv.rect(sl_x0 + 1, 128, sl_x1 - 1, 136, C("red", 3))  # ceremonial banner/velvet

    # Centered Brass-Framed Double Glass Entrance Doors (x=57..85, y=117..138)
    # Transom window above doors (y=117..120) showing glowing reception chandelier!
    cv.box(57, 117, 85, 120, C("orange", 4), C("cream", 5))
    cv.hline(63, 79, 118, C("white", 6))
    cv.hline(65, 77, 119, C("orange", 5))

    # Double brass door leaves: Left leaf (x=58..70), Right leaf (x=72..84), center seam x=71
    cv.box(57, 120, 85, 138, C("yellow", 2), C("yellow", 4))
    cv.vline(71, 120, 138, C("kuro", 0))
    cv.vline(70, 121, 137, C("yellow", 5))
    cv.vline(72, 121, 137, C("yellow", 3))

    for lx0, lx1 in [(59, 69), (73, 83)]:
        for y in range(121, 136):
            for x in range(lx0, lx1 + 1):
                # Warm glowing lobby + reception desk + hologram visible through door glass!
                if y < 125:
                    col = C("cream", 5)
                elif y < 129:
                    # Glowing cyan Association hologram behind reception!
                    if 64 <= x <= 78:
                        col = C("teal", 5 if y == 126 else 4)
                    else:
                        col = C("yellow", 4)
                elif y < 133:
                    # Reception desk wood counter
                    col = C("wood", 4 if y == 129 else 3)
                else:
                    # Red ceremonial lobby carpet
                    col = C("red", 3 if (x + y) % 2 == 0 else 4)
                # Subtle glass diagonal highlight
                if (x - lx0) + (y - 121) in (4, 5):
                    col = C("white", 6)
                cv.p(x, y, col)
        # Brass kickplate at bottom of door leaf (y=136..137)
        cv.hline(lx0, lx1, 136, C("orange", 4))
        cv.hline(lx0, lx1, 137, C("yellow", 2))

    # Vertical ornate brass push bars near center seam
    cv.vline(68, 126, 132, C("white", 6))
    cv.vline(69, 126, 132, C("orange", 5))
    cv.vline(73, 126, 132, C("white", 6))
    cv.vline(74, 126, 132, C("orange", 5))

    # ------------------------------------------------------------------
    # 5. Stepped Civic Granite Plaza Stairs & Brass Security Bollards (y=138..142)
    # ------------------------------------------------------------------
    # Continuous granite sidewalk plinth (x=3..139, y=138..141)
    cv.hline(3, 139, 138, C("coolwhite", 5))
    cv.hline(3, 139, 139, C("stone", 5))
    cv.hline(3, 139, 140, C("stone", 3))
    cv.hline(3, 139, 141, C("stone", 1))

    # Wide 3-stepped entrance stairs in front of central colonnade (x=47..95, y=138..142)
    for step_i, sy in enumerate((138, 140, 142)):
        sx0 = 49 - step_i * 2
        sx1 = 93 + step_i * 2
        cv.hline(sx0, sx1, sy, C("white", 6) if step_i == 0 else C("coolwhite", 5))
        if sy + 1 < 144:
            cv.hline(sx0, sx1, sy + 1, C("stone", 2 if step_i < 2 else 0))

    # Brass-topped street security bollards flanking the plaza stairs
    for bx in (18, 33, 109, 124):
        draw_bollard(cv, bx, 141, h=7, body_ramp="navy", cap_gold=True)

    return cv


def build_sign_ko_assoc_hq() -> Canvas:
    """Build 80x16 (5x1) Korean Signboard Overlay for Hunter Association HQ (`헌터협회`)."""
    cv = Canvas(80, 16)
    # Seamless match to x=32..111, y=96..111 of hg-bld-hunter-assoc-hq.png
    cv.rect(0, 0, 79, 14, C("navy", 0))
    cv.hline(0, 79, 0, C("yellow", 5))
    cv.hline(0, 79, 14, C("yellow", 2))
    cv.box(0, 1, 79, 13, C("orange", 4))
    cv.hline(0, 79, 15, C("kuro", 0))

    for y in range(2, 13):
        for x in range(1, 79):
            if y == 2 and x % 4 == 0:
                col = C("navy", 2)
            elif y == 12 and x % 4 == 2:
                col = C("navy", 2)
            else:
                col = C("navy", 1 if 4 <= y <= 9 else 0)
            cv.p(x, y, col)

    # Downlights matching x=46, 71, 97 -> relative x=14, 39, 65
    for lx in (14, 39, 65):
        cv.hline(lx - 1, lx + 1, 0, C("white", 6))
        cv.hline(lx - 2, lx + 2, 1, C("orange", 5))

    # Left Mini Winged Hunter Star Emblem (x=4..16, y=3..11)
    cv.hline(4, 8, 5, C("orange", 5))
    cv.hline(5, 8, 7, C("orange", 4))
    cv.hline(12, 16, 5, C("orange", 5))
    cv.hline(12, 15, 7, C("orange", 4))
    cv.box(8, 3, 12, 11, C("orange", 5), C("blue", 3))
    cv.vline(10, 4, 10, C("teal", 5))
    cv.hline(9, 11, 7, C("white", 6))

    # Crisp 9x10 Hangul: "헌 터 협 회" (x=20..65, y=2..11, shadow y=3..12)
    for gx, glyph in [(20, GLYPH_HEON), (32, GLYPH_TEO), (44, GLYPH_HYEOP), (56, GLYPH_HOE)]:
        cv.bitmap(gx, 2, glyph, C("white", 6), shadow=C("ink", 0))

    # Right 3-Star Rank Accent (x=70..75, y=4..10)
    for sy in (4, 7, 10):
        cv.p(71, sy, C("teal", 5) if sy == 7 else C("orange", 5))
        cv.p(72, sy, C("white", 6) if sy == 7 else C("cha", 7))
        cv.p(74, sy, C("orange", 4))

    return cv


# ==============================================================================
# BUILDING 2: hg-bld-top-guild-tower.png (8x9 = 128x144px)
# Elite S-Rank Guild HQ Tower — White Tiger Guild ("백호길드")
# ==============================================================================

TIGER_SHIELD_EMBLEM = [
    ".YYYYYYYYYYYYY.",
    "YYBBBBBBBBBBBYY",
    "YBWWWW...WWWWBY",
    "YBBWWYYYYYWWBBY",
    "YBBWYYYYYYYWBBY",
    "YBBWWWTWTWWWBBY",
    ".YBBWWWWWWWBBY.",
    "..YBBWWYWWBBY..",
    "...YBBYYYBBY...",
    "....YYYYYYY....",
    "......YYY......",
]


def _draw_guild_mana_spire(cv: Canvas, cx: int, base_y: int) -> None:
    """Draw S-Rank Guild Mana-Crystal Barrier Spire & Conductor Prongs (y=0..base_y)."""
    # Cast shadow on terrace deck
    cv.rect(cx - 9, base_y - 1, cx + 12, base_y + 1, C("kuro", 0))

    # Stepped charcoal-steel & brass octagonal plinth (y = base_y - 6 .. base_y)
    cv.box(cx - 9, base_y - 3, cx + 9, base_y, C("kuro", 0), C("asphalt", 2))
    cv.hline(cx - 8, cx + 8, base_y - 3, C("yellow", 4))
    cv.box(cx - 7, base_y - 7, cx + 7, base_y - 3, C("kuro", 0), C("steel", 2))
    cv.hline(cx - 6, cx + 6, base_y - 6, C("steel", 5))
    # Glowing sapphire power conduits on base
    cv.hline(cx - 5, cx + 5, base_y - 2, C("blue", 4))
    cv.hline(cx - 2, cx + 2, base_y - 2, C("glass", 6))

    # Twin curved golden-brass conductor prongs (y = base_y - 19 .. base_y - 7)
    for y in range(base_y - 19, base_y - 6):
        ry = (base_y - 7) - y
        spread = 5 if 3 <= ry <= 9 else (4 if ry < 3 else 3)
        cv.p(cx - spread, y, C("yellow", 5))
        cv.p(cx - spread - 1, y, C("yellow", 2))
        cv.p(cx + spread, y, C("yellow", 4))
        cv.p(cx + spread + 1, y, C("yellow", 1))

    # Floating Faceted Sapphire Mana-Crystal Core (center at cx, base_y - 14)
    cy = base_y - 14
    crystal_rows = [
        "...W...",
        "..GCG..",
        ".GCWCG.",
        "BCWWWCb",
        "BCWCWbb",
        ".BCWCb.",
        "..BCb..",
        "...B...",
    ]
    cmap = {
        "W": C("white", 6),
        "G": C("glass", 6),
        "C": C("glass", 5),
        "B": C("blue", 4),
        "b": C("blue", 2),
    }
    cv.sprite_map(cx - 3, cy - 4, crystal_rows, cmap)

    # Energy arc sparks between prongs & crystal
    cv.p(cx - 4, cy, C("glass", 6))
    cv.p(cx + 4, cy, C("glass", 6))
    cv.p(cx, base_y - 22, C("white", 6))
    cv.vline(cx, base_y - 21, base_y - 19, C("yellow", 5))


def _draw_guild_curtain_col(
    cv: Canvas,
    x0: int,
    x1: int,
    y3f_top: int,
    y3f_bot: int,
    y2f_top: int,
    y2f_bot: int,
    role: str,
) -> None:
    """Draw sleek charcoal-steel, brass-mullion & sapphire glass curtain column."""
    cv.box(x0, y3f_top, x1, y2f_bot, C("kuro", 0), C("asphalt", 1))
    # Inner brass trim frame around entire column
    cv.bevel_box(x0 + 1, y3f_top + 1, x1 - 1, y2f_bot - 1, C("yellow", 4), C("yellow", 1))

    px0 = x0 + 2
    px1 = x1 - 2
    mid_x = (px0 + px1) // 2

    # --- 3F: Guild Master Chamber (center) & Executive Wings (left/right) ---
    for y in range(y3f_top + 2, y3f_bot):
        ry = y - (y3f_top + 2)
        for x in range(px0, px1 + 1):
            if ry < 5:
                col = C("navy", 0)
            elif ry < 11:
                col = C("blue", 1)
            elif ry < 16:
                col = C("blue", 2)
            else:
                col = C("blue", 3)
            diag = (x - px0) + ry
            if diag in (5, 6, 7) and ry < 13:
                col = C("glass", 5 if diag == 6 else 3)
            cv.p(x, y, col)

    if role == "center":
        # Grand Golden Crystal Chandelier in Guild Master's Penthouse!
        cv.vline(mid_x, y3f_top + 2, y3f_top + 5, C("yellow", 4))
        cv.hline(mid_x - 6, mid_x + 6, y3f_top + 6, C("yellow", 5))
        cv.hline(mid_x - 8, mid_x + 8, y3f_top + 7, C("white", 6))
        cv.hline(mid_x - 5, mid_x + 5, y3f_top + 8, C("yellow", 4))
        for cx_d in (-7, -4, 0, 4, 7):
            cv.p(mid_x + cx_d, y3f_top + 5, C("white", 6))
            cv.p(mid_x + cx_d, y3f_top + 9, C("glass", 6))
        # Guild Master's wide mahogany desk & glowing blue raid holotable
        cv.hline(px0 + 3, px1 - 3, y3f_bot - 4, C("darkwood", 3))
        cv.hline(px0 + 4, px1 - 4, y3f_bot - 5, C("yellow", 4))
        cv.hline(mid_x - 5, mid_x + 5, y3f_bot - 6, C("teal", 5))
        # Subtle twin vertical brass mullions dividing wide center window into 3 panes
        m1 = px0 + (px1 - px0) // 3
        m2 = px0 + 2 * (px1 - px0) // 3
        for mx in (m1, m2):
            cv.vline(mx, y3f_top + 2, y3f_bot - 1, C("yellow", 3))
            cv.vline(mx + 1, y3f_top + 2, y3f_bot - 1, C("asphalt", 1))
    else:
        # Side executive suites: central vertical steel/brass mullion + warm sconce + blinds
        for by in range(y3f_top + 3, y3f_top + 9, 2):
            cv.hline(px0 + 1, mid_x - 2, by, C("steel", 4))
        # Warm wall sconce glow on inner wall
        sx = px1 - 4 if role == "left" else px0 + 4
        cv.rect(sx - 1, y3f_top + 8, sx + 1, y3f_top + 10, C("yellow", 5))
        cv.p(sx, y3f_top + 7, C("white", 6))
        cv.p(sx, y3f_top + 11, C("orange", 4))
        # Desk & monitor silhouette
        cv.hline(px0 + 2, px1 - 2, y3f_bot - 3, C("asphalt", 2))
        cv.rect(mid_x + 2, y3f_bot - 6, mid_x + 6, y3f_bot - 4, C("glass", 5))
        cv.vline(mid_x, y3f_top + 2, y3f_bot - 1, C("yellow", 3))
        cv.vline(mid_x + 1, y3f_top + 2, y3f_bot - 1, C("asphalt", 0))

    # --- SPANDREL FLOOR BEAM (y3f_bot .. y2f_top) ---
    cv.rect(x0 + 1, y3f_bot, x1 - 1, y2f_top, C("asphalt", 1))
    cv.hline(x0 + 1, x1 - 1, y3f_bot, C("yellow", 4))
    cv.hline(x0 + 1, x1 - 1, y3f_bot + 1, C("kuro", 0))
    # Glowing sapphire mana-conduit line across spandrel!
    cv.hline(x0 + 2, x1 - 2, (y3f_bot + y2f_top) // 2, C("blue", 5))
    cv.hline(x0 + 1, x1 - 1, y2f_top, C("steel", 2))

    # --- 2F: Raid Strategy Briefing & Armory Gallery ---
    for y in range(y2f_top + 1, y2f_bot - 1):
        ry = y - (y2f_top + 1)
        for x in range(px0, px1 + 1):
            if ry < 4:
                col = C("glass", 0)
            elif ry < 10:
                col = C("blue", 1)
            elif ry < 15:
                col = C("glass", 2)
            else:
                col = C("glass", 3)
            diag = (x - px0) + ry
            if diag in (4, 5) and ry < 10:
                col = C("glass", 5)
            cv.p(x, y, col)

    # Interior ceiling light strip
    cv.hline(px0 + 2, px1 - 2, y2f_top + 3, C("coolwhite", 5))

    if role == "center":
        # Glowing Cyan Holographic Boss-Gate Projection in 2F Raid Room!
        cv.hline(mid_x - 8, mid_x + 8, y2f_bot - 4, C("steel", 3))
        cv.hline(mid_x - 6, mid_x + 6, y2f_bot - 5, C("teal", 5))
        # Floating hologram diamond/portal ring
        for dy in range(-3, 4):
            w_span = 4 - abs(dy)
            cv.hline(mid_x - w_span, mid_x + w_span, y2f_top + 10 + dy, C("teal", 4 if dy != 0 else 5))
        cv.p(mid_x, y2f_top + 10, C("white", 6))
        m1 = px0 + (px1 - px0) // 3
        m2 = px0 + 2 * (px1 - px0) // 3
        for mx in (m1, m2):
            cv.vline(mx, y2f_top + 1, y2f_bot - 2, C("yellow", 3))
            cv.vline(mx + 1, y2f_top + 1, y2f_bot - 2, C("asphalt", 1))
    else:
        # Lit weapon racks / tactical screens on 2F wings
        cv.box(px0 + 2, y2f_top + 6, mid_x - 2, y2f_bot - 5, C("navy", 0), C("blue", 3))
        cv.hline(px0 + 3, mid_x - 3, y2f_top + 8, C("teal", 5))
        # Vertical glowing spears/swords on armory rack in other pane
        for wx in range(mid_x + 3, px1 - 1, 3):
            cv.vline(wx, y2f_top + 6, y2f_bot - 4, C("coolwhite", 5))
            cv.p(wx, y2f_top + 6, C("yellow", 5))
        cv.hline(mid_x + 2, px1 - 2, y2f_bot - 4, C("yellow", 3))
        cv.vline(mid_x, y2f_top + 1, y2f_bot - 2, C("yellow", 3))
        cv.vline(mid_x + 1, y2f_top + 1, y2f_bot - 2, C("asphalt", 0))


def build_top_guild_tower() -> Canvas:
    """Build 128x144 (8x9) Elite S-Rank Guild HQ Tower (`hg-bld-top-guild-tower.png`)."""
    cv = Canvas(128, 144)

    # ------------------------------------------------------------------
    # 0. Architectural Drop Shadow (Right Edge & Base)
    # ------------------------------------------------------------------
    cv.rect(123, 11, 126, 142, C("kuro", 0))
    cv.vline(127, 14, 141, C("pavement", 0))
    cv.rect(6, 142, 125, 143, C("kuro", 0))

    # ------------------------------------------------------------------
    # 1. 3/4 Rooftop Executive Terrace & Sapphire Mana-Crystal Spire (y=0..37)
    # ------------------------------------------------------------------
    # Outer dark-anodized steel parapet shell (x=4..122, y=7..36)
    cv.box(4, 7, 122, 36, C("kuro", 0), C("asphalt", 2))
    # Stepped chamfered brass-and-steel corner pylons (x=3..11 and x=115..123, y=5..11)
    for px0, px1 in [(3, 11), (115, 123)]:
        cv.box(px0, 5, px1, 11, C("kuro", 0), C("asphalt", 3))
        cv.hline(px0 + 1, px1 - 1, 6, C("yellow", 5))
        cv.hline(px0 + 1, px1 - 1, 7, C("steel", 4))

    # North parapet coping & inner shaded wall (y=7..12)
    cv.hline(12, 114, 7, C("kuro", 0))
    cv.hline(12, 114, 8, C("steel", 5))
    cv.hline(8, 118, 9, C("asphalt", 3))
    cv.hline(8, 118, 10, C("asphalt", 1))
    cv.hline(8, 118, 11, C("kuro", 0))

    # Side parapet walls (x=4..7 and x=119..122)
    for y in range(9, 34):
        cv.p(4, y, C("kuro", 0))
        cv.p(5, y, C("steel", 5) if y % 7 != 0 else C("yellow", 4))
        cv.p(6, y, C("asphalt", 3))
        cv.p(7, y, C("asphalt", 1))
        cv.p(119, y, C("asphalt", 2))
        cv.p(120, y, C("asphalt", 3))
        cv.p(121, y, C("steel", 3) if y % 7 != 0 else C("yellow", 3))
        cv.p(122, y, C("kuro", 0))

    # Split Rooftop Deck (x=8..118, y=12..33):
    #   Left (x=8..50): Warm cedar VIP executive terrace deck!
    #   Center & Right (x=51..118): Dark basalt/slate technical deck!
    for y in range(12, 34):
        for x in range(8, 119):
            if x <= 48:
                plank_row = (y - 12) % 3 == 0
                plank_joint = ((x + (y // 3) * 5) % 11 == 0)
                if plank_row or plank_joint:
                    col = C("wood", 2)
                else:
                    col = C("cedar", 3 if _hnoise(x, y, 41) < 150 else 4)
                if y == 12 or x == 8:
                    col = C("darkwood", 1)
            else:
                gx = (x - 50) % 12 == 0
                gy = (y - 12) % 6 == 0
                if gx or gy:
                    col = C("asphalt", 1)
                else:
                    n = _hnoise(x, y, 43)
                    col = C("asphalt", 2 if n < 155 else (3 if n < 225 else 1))
                if y == 12:
                    col = C("kuro", 0)
            cv.p(x, y, col)

    # Brass divider curb between VIP terrace & tech deck (x=49..50)
    cv.vline(49, 12, 33, C("yellow", 4))
    cv.vline(50, 12, 33, C("kuro", 0))

    # Left VIP Executive Terrace Props:
    # 1) Sculpted greenery planter along north-west wall (x=10..27, y=13..19)
    for fx in range(11, 27):
        top_f = 13 if (fx % 4 in (1, 2)) else 14
        for fy in range(top_f, 17):
            cv.p(fx, fy, C("foliage", 5 if fy == top_f else (4 if (fx + fy) % 2 == 0 else 2)))
    cv.box(10, 17, 27, 19, C("kuro", 0), C("asphalt", 3))
    cv.hline(11, 26, 17, C("yellow", 4))

    # 2) Executive lounge table & cream parasol umbrella (x=24..43, y=17..30)
    cv.rect(26, 28, 42, 30, C("darkwood", 1))  # shadow
    # Lounge chairs flanking table
    cv.box(24, 24, 29, 29, C("kuro", 0), C("steel", 4))
    cv.box(39, 24, 44, 29, C("kuro", 0), C("steel", 3))
    # Table & cream canopy umbrella
    cv.rect(30, 25, 38, 28, C("coolwhite", 5))
    cv.vline(34, 21, 29, C("yellow", 3))
    for uy, uw in [(17, 4), (18, 7), (19, 9), (20, 9)]:
        for ux in range(34 - uw, 34 + uw + 1):
            stripe = ((ux - 25) // 3) % 2
            if uy == 17:
                ucol = C("yellow", 5)
            elif uy < 20:
                ucol = C("cream", 6 if stripe == 0 else 4)
            else:
                ucol = C("yellow", 4 if stripe == 0 else 2)
            cv.p(ux, uy, ucol)

    # Center Rooftop: Sapphire Mana-Crystal Barrier Spire (cx=63, base_y=26)
    _draw_guild_mana_spire(cv, cx=63, base_y=26)

    # Right Rooftop: Roof Access Hatch (x=78..93, y=14..24) + Dual Dark-Steel Chillers
    cv.rect(80, 23, 95, 25, C("kuro", 0))
    cv.box(78, 15, 93, 23, C("kuro", 0), C("steel", 2))
    cv.hline(79, 92, 16, C("steel", 5))
    cv.hline(80, 91, 18, C("asphalt", 1))
    cv.p(90, 20, C("yellow", 5))
    # Safety rail around hatch
    cv.hline(78, 93, 13, C("yellow", 4))
    cv.vline(78, 13, 15, C("yellow", 4))
    cv.vline(93, 13, 15, C("yellow", 4))

    # Two Dark-Steel Industrial VRF Chillers (x=98..116)
    draw_hvac_chiller(cv, 99, 12, w=16, h=9, dark_body=True)
    draw_hvac_chiller(cv, 99, 23, w=16, h=9, dark_body=True)

    # Glass-and-brass safety railing along south terrace edge (x=9..96, y=31..33)
    cv.hline(9, 96, 31, C("yellow", 5))
    for rx in range(9, 97):
        if rx % 8 == 0:
            cv.vline(rx, 31, 33, C("yellow", 3))
        else:
            cv.p(rx, 32, C("glass", 5))
            cv.p(rx, 33, C("glass", 3))

    # Sleek Charcoal-Steel, Brass & Sapphire Mana-Neon Roof Cornice (x=2..124, y=34..38)
    cv.hline(2, 124, 34, C("kuro", 0))
    cv.hline(3, 123, 35, C("yellow", 5))       # brushed gold top lip
    cv.hline(3, 123, 36, C("glass", 6))        # glowing cyan-sapphire neon core!
    cv.hline(3, 123, 37, C("blue", 4))         # sapphire neon underglow
    cv.hline(2, 124, 38, C("kuro", 0))
    for y in range(35, 38):
        cv.p(2, y, C("kuro", 0))
        cv.p(124, y, C("kuro", 0))

    # ------------------------------------------------------------------
    # 2. Charcoal-Steel, Brass Fin & Sapphire Curtain-Wall Upper Facade (y=39..95)
    # ------------------------------------------------------------------
    cv.rect(3, 39, 123, 95, C("asphalt", 1))
    cv.vline(3, 39, 141, C("kuro", 0))
    cv.vline(123, 39, 141, C("kuro", 0))

    # 4 Vertical Charcoal-Steel & Brushed-Brass Architectural Fins
    fins = [(4, 9), (40, 44), (82, 86), (117, 122)]
    for fx0, fx1 in fins:
        for y in range(39, 96):
            for x in range(fx0, fx1 + 1):
                rx = x - fx0
                if rx == 0:
                    col = C("asphalt", 3 if y % 8 != 0 else 1)
                elif rx == 1:
                    col = C("yellow", 5 if y % 12 < 8 else 4)
                elif rx == 2:
                    col = C("orange", 4 if y % 12 < 4 else 3)
                elif rx == fx1 - fx0:
                    col = C("kuro", 0)
                else:
                    col = C("asphalt", 2 if y % 8 != 0 else 0)
                cv.p(x, y, col)

    # Vertical sapphire mana-neon accent strips embedded in outer fins (x=6 and x=120)
    for ny in range(41, 94):
        cv.p(6, ny, C("blue", 5 if ny % 4 != 0 else 3))
        cv.p(120, ny, C("blue", 5 if ny % 4 != 0 else 3))

    # 3 Sapphire Glass Curtain-Wall Columns (Left x=10..39, Center x=45..81, Right x=87..116)
    _draw_guild_curtain_col(cv, 10, 39, 40, 64, 69, 94, role="left")
    _draw_guild_curtain_col(cv, 45, 81, 40, 64, 69, 94, role="center")
    _draw_guild_curtain_col(cv, 87, 116, 40, 64, 69, 94, role="right")

    # ------------------------------------------------------------------
    # 3. Elite S-Rank Fascia Signboard (y=96..110 + shadow y=111 -> exact dy=6! signSlot dx=2,w=4 -> x=32..95)
    #    100% Language-Universal Pictogram: Crowned Golden Wyvern / Sword-Crest Medallion
    # ------------------------------------------------------------------
    cv.box(3, 96, 123, 110, C("kuro", 0), C("kuro", 0))
    # Heavy beveled platinum & gold outer molding
    cv.bevel_box(4, 96, 122, 110, C("yellow", 5), C("yellow", 2), C("kuro", 0))
    # Sapphire mana-neon pin-lines inside frame (y=97 and y=109)
    cv.hline(5, 121, 97, C("blue", 4))
    cv.hline(5, 121, 109, C("blue", 3))

    # Obsidian brushed-steel background texture (y=98..108)
    for y in range(98, 109):
        for x in range(5, 122):
            col = C("kuro", 1 if (y in (100, 105) and (x + y) % 3 == 0) else 0)
            cv.p(x, y, col)

    # Subtle gold stiles demarcating the 4-tile signSlot (x=32..95)
    for sx_div in (31, 96):
        cv.vline(sx_div, 97, 109, C("orange", 4))

    # Corner brass rivets & Symmetric Non-Text Winged Diamond-Star Plaques on Left (x=8..27) & Right (x=99..118)
    for rx, ry in [(6, 98), (120, 98), (6, 108), (120, 108)]:
        cv.p(rx, ry, C("orange", 5))
    for wx0, wx1 in [(8, 27), (99, 118)]:
        wcx = (wx0 + wx1) // 2
        cv.bevel_box(wx0, 99, wx1, 107, C("orange", 4), C("yellow", 2), C("navy", 0))
        # Sapphire-cyan & gold diamond chevron molding (ZERO "S" text!)
        cv.hline(wx0 + 2, wx1 - 2, 103, C("orange", 5))
        for d in (-2, -1, 0, 1, 2):
            span = 2 - abs(d)
            cv.hline(wcx - span, wcx + span, 103 + d, C("teal" if abs(d) <= 1 else "orange", 5))
        cv.p(wcx, 103, C("white", 6))

    # CENTERED PICTOGRAM EMBLEM INSIDE signSlot (x=32..95, y=97..109, cx=63..64):
    # Crowned Golden Wyvern / Sword-Crest Medallion!
    wyvern_medallion = [
        "..............O..WW..O..............",
        ".............OOOWGGWOOO.............",
        "...OOOO......OOOOOOOOOO......OOOO...",
        "..OOOOOOO...YYBBBBBBBBYY...OOOOOOO..",
        "...ccOOOOOOYYBBOWWWOBBYYOOOOOOcc....",
        "....OOOOOOOYYBBOOWWOOBBYYOOOOOOO....",
        ".....ccOOOO.YBBOOSSOOBBY.OOOOcc.....",
        ".......OOOO..YBBOSSOOBBY..OOOO......",
        ".........OO...YBBSSBBY...OO.........",
        "...............YYYYYY...............",
        "................OOOO................",
    ]
    medallion_map = {
        "O": C("orange", 5),
        "c": C("cha", 7),
        "Y": C("yellow", 5),
        "B": C("blue", 3),
        "W": C("white", 6),
        "G": C("teal", 5),
        "S": C("glass", 6),
    }
    # Width = 36px -> x0 = 64 - 18 = 46 .. 81, y0 = 98..108
    cv.sprite_map(46, 98, wyvern_medallion, medallion_map)
    # Flanking sapphire-gold filigree bars inside signSlot (x=35..43 and x=84..92)
    for fx0, fx1 in [(35, 43), (84, 92)]:
        cv.hline(fx0, fx1, 102, C("orange", 4))
        cv.hline(fx0 + 1, fx1 - 1, 104, C("blue", 4))
        cv.p((fx0 + fx1) // 2, 103, C("teal", 5))

    # Shadow cast under fascia onto 1F podium (y=111 = bottom row of dy=6!)
    cv.hline(3, 123, 111, C("kuro", 0))

    # ------------------------------------------------------------------
    # 4. 1F Lit Trophy Showroom & Centered Brass-Framed Entrance (y=112..143)
    # ------------------------------------------------------------------
    for y in range(112, 139):
        for x in range(4, 123):
            joint = (y - 112) % 6 == 0
            cv.p(x, y, C("asphalt", 0 if joint else (2 if x in (5, 43, 83, 121) else 1)))

    # Vertical brushed-brass pilasters framing 1F entrance & showcases
    for bx in (5, 43, 83, 121):
        cv.vline(bx, 112, 138, C("yellow", 4))
        cv.vline(bx + 1, 112, 138, C("orange", 3))

    # --- LEFT 1F SHOWROOM WINDOW: S-Rank Silver & Sapphire Hunter Armor (x=9..40, y=113..136) ---
    cv.bevel_box(9, 113, 40, 136, C("yellow", 4), C("yellow", 2), C("kuro", 0))
    cv.box(10, 114, 39, 135, C("steel", 2), C("kuro", 0))
    cv.hline(16, 33, 115, C("white", 6))
    cv.hline(14, 35, 116, C("orange", 4))
    for y in range(117, 133):
        cv.hline(17, 32, y, C("navy", 0))

    # Royal-blue velvet cape behind armor (x=19..30, y=120..130)
    cv.rect(19, 120, 30, 130, C("blue", 2))
    cv.vline(19, 120, 130, C("blue", 3))
    cv.vline(30, 120, 130, C("blue", 1))
    # S-Rank Plate Armor Helmet (x=22..27, y=116..119)
    cv.box(22, 116, 27, 119, C("steel", 2), C("steel", 5))
    cv.hline(23, 26, 117, C("teal", 5))
    cv.p(24, 115, C("orange", 5))
    cv.p(25, 115, C("orange", 4))
    # Pauldrons & Cuirass Breastplate (x=18..31, y=120..127)
    cv.rect(18, 120, 21, 123, C("steel", 5))
    cv.rect(28, 120, 31, 123, C("steel", 4))
    cv.hline(18, 21, 120, C("orange", 5))
    cv.hline(28, 31, 120, C("orange", 4))
    cv.box(21, 120, 28, 127, C("steel", 2), C("coolwhite", 4))
    cv.vline(24, 121, 126, C("white", 6))
    cv.rect(24, 122, 25, 123, C("teal", 5))
    cv.hline(21, 28, 126, C("orange", 4))
    # Greaves & Brass Display Plinth (y=128..134)
    cv.rect(22, 128, 23, 130, C("steel", 4))
    cv.rect(26, 128, 27, 130, C("steel", 3))
    cv.bevel_box(16, 131, 33, 134, C("orange", 5), C("yellow", 2), C("asphalt", 2))
    cv.hline(19, 30, 132, C("white", 6))
    for d in range(4):
        cv.p(11 + d, 115 + (3 - d), C("glass", 5))

    # --- RIGHT 1F SHOWROOM WINDOW: Crimson Dragon-Slayer Greatsword & Trophy (x=87..118, y=113..136) ---
    cv.bevel_box(87, 113, 118, 136, C("yellow", 4), C("yellow", 2), C("kuro", 0))
    cv.box(88, 114, 117, 135, C("steel", 2), C("kuro", 0))
    cv.hline(93, 112, 115, C("white", 6))
    cv.hline(91, 114, 116, C("orange", 4))

    # Left pedestal inside right window: Crimson Mana Greatsword levitating vertically!
    cv.p(98, 116, C("orange", 5))
    cv.vline(98, 117, 118, C("wood", 5))
    cv.hline(94, 102, 119, C("orange", 5))
    cv.hline(95, 101, 120, C("yellow", 3))
    cv.p(98, 119, C("teal", 5))
    for by in range(121, 129):
        cv.p(97, by, C("orange", 5))
        cv.p(98, by, C("red", 4 if by % 2 == 0 else 5))
        cv.p(99, by, C("red", 2))
    cv.p(98, 130, C("white", 6))
    cv.p(95, 124, C("orange", 5))
    cv.p(101, 126, C("orange", 5))
    cv.bevel_box(92, 131, 104, 134, C("orange", 5), C("yellow", 2), C("red", 2))

    # Right pedestal inside right window: Golden Boss-Monster Crown/Cup Trophy (x=107..114)
    cv.hline(108, 113, 122, C("orange", 5))
    cv.rect(109, 123, 112, 126, C("orange", 4))
    cv.vline(110, 123, 126, C("white", 6))
    cv.p(107, 123, C("orange", 5))
    cv.p(114, 123, C("orange", 3))
    cv.vline(110, 127, 129, C("orange", 4))
    cv.vline(111, 127, 129, C("orange", 2))
    cv.hline(108, 113, 130, C("orange", 5))
    cv.bevel_box(106, 131, 115, 134, C("orange", 4), C("yellow", 1), C("asphalt", 2))
    for d in range(4):
        cv.p(89 + d, 115 + (3 - d), C("glass", 5))

    # --- CENTERED BRASS-FRAMED ENTRANCE (dx=3..4 -> x=48..79, portal x=46..81, y=112..140) ---
    # Projecting Black-Steel & Brass Marquee Canopy (x=45..82, y=112..116)
    cv.box(45, 112, 82, 116, C("kuro", 0), C("asphalt", 2))
    cv.hline(46, 81, 113, C("orange", 5))
    cv.hline(46, 81, 114, C("blue", 5))
    cv.hline(46, 81, 115, C("yellow", 4))
    for sx in (52, 63, 75):
        cv.hline(sx - 1, sx + 1, 116, C("white", 6))

    # Brass outer portal surround (x=46..81, y=117..140)
    cv.bevel_box(46, 117, 81, 140, C("yellow", 5), C("yellow", 2), C("kuro", 0))
    # Sapphire glass transom window above doors (x=48..79, y=118..120)
    cv.box(48, 118, 79, 120, C("orange", 4), C("navy", 1))
    cv.hline(54, 73, 119, C("white", 6))

    # Centered Double Brass & Armored Sapphire Glass Doors (x=48..79, y=121..139)
    cv.rect(63, 121, 64, 139, C("kuro", 0))
    cv.vline(62, 121, 139, C("yellow", 5))
    cv.vline(65, 121, 139, C("yellow", 3))

    for lx0, lx1 in [(49, 61), (66, 78)]:
        cv.box(lx0, 121, lx1, 139, C("yellow", 3))
        for y in range(122, 137):
            for x in range(lx0 + 1, lx1):
                if y < 125:
                    col = C("cream", 5)
                elif y < 129:
                    col = C("orange", 4 if (x + y) % 3 == 0 else 3)
                elif y < 133:
                    col = C("blue", 2)
                else:
                    col = C("navy", 2)
                if (x - lx0) + (y - 122) in (4, 5):
                    col = C("glass", 6)
                cv.p(x, y, col)
        # Brushed brass kickplate (y=137..138)
        cv.hline(lx0 + 1, lx1 - 1, 137, C("orange", 5))
        cv.hline(lx0 + 1, lx1 - 1, 138, C("yellow", 3))

    # Tall ornate brass pull handles
    cv.vline(59, 126, 133, C("white", 6))
    cv.vline(60, 126, 133, C("orange", 5))
    cv.vline(67, 126, 133, C("white", 6))
    cv.vline(68, 126, 133, C("orange", 5))

    # ------------------------------------------------------------------
    # 5. Polished Black Granite Plinth, Steps & Manicured Planters (y=139..142)
    # ------------------------------------------------------------------
    cv.hline(3, 123, 139, C("steel", 4))
    cv.hline(3, 123, 140, C("asphalt", 2))
    cv.hline(3, 123, 141, C("kuro", 1))

    # Entrance threshold steps with brass nosing (x=45..82, y=139..142)
    cv.hline(46, 81, 139, C("orange", 5))
    cv.hline(45, 82, 140, C("coolwhite", 4))
    cv.hline(44, 83, 141, C("steel", 3))
    cv.hline(44, 83, 142, C("kuro", 1))

    # Sleek black-granite & brass planters with boxwood topiaries flanking entrance
    for px0, px1 in [(36, 43), (84, 91)]:
        for fy in range(133, 137):
            for fx in range(px0 + 1, px1):
                if fy == 133 and fx in (px0 + 1, px1 - 1):
                    continue
                cv.p(fx, fy, C("foliage", 5 if fy == 133 else (4 if (fx + fy) % 2 == 0 else 2)))
        cv.bevel_box(px0, 137, px1, 141, C("yellow", 4), C("kuro", 0), C("asphalt", 2))

    return cv


def build_sign_ko_guild_tower() -> Canvas:
    """Build 64x16 (4x1) Korean Signboard Overlay for Top Guild Tower (`발할라길드`)."""
    cv = Canvas(64, 16)
    # Seamless match to x=32..95, y=96..111 of hg-bld-top-guild-tower.png
    cv.rect(0, 0, 63, 14, C("kuro", 0))
    cv.hline(0, 63, 0, C("yellow", 5))
    cv.hline(0, 63, 14, C("yellow", 2))
    cv.hline(0, 63, 1, C("blue", 4))
    cv.hline(0, 63, 13, C("blue", 3))
    cv.vline(0, 1, 13, C("orange", 4))
    cv.vline(63, 1, 13, C("orange", 3))
    cv.hline(0, 63, 15, C("kuro", 0))

    for y in range(2, 13):
        for x in range(1, 63):
            col = C("kuro", 1 if (y in (4, 9) and (x + y) % 3 == 0) else 0)
            cv.p(x, y, col)

    # Corner gold rivets
    for rx, ry in [(2, 2), (61, 2), (2, 12), (61, 12)]:
        cv.p(rx, ry, C("orange", 5))

    # Crisp 9x10 Hangul: "발 할 라 길 드" (5 chars: x=5,16,27,38,49 -> ends at 57, shadow 58)
    guild_glyphs = [
        (5, GLYPH_BAL),
        (16, GLYPH_HAL),
        (27, GLYPH_RA),
        (38, GLYPH_GIL),
        (49, GLYPH_DEU),
    ]
    for gx, glyph in guild_glyphs:
        cv.bitmap(gx, 2, glyph, C("white", 6), shadow=C("orange", 2))

    return cv


# ==============================================================================
# BUILDING 3: hg-bld-mana-crystal-exchange.png (7x7 = 112x112px)
# Official Mana-Stone Appraisal & Exchange Bank ("마석거래소")
# ==============================================================================

MANA_CRYSTAL_EMBLEM = [
    "......WW......",
    ".....GWWC.....",
    "..b..GWWC..R..",
    ".BbB.GWWC.ROR.",
    ".BBb.GWTC.RRO.",
    ".BBb.GTTC.RRO.",
    ".BBb.GTTC.RRO.",
    "YYYYYYYYYYYYYY",
    ".YYYYOOOOYYYY.",
]


def _draw_exchange_vault_skylight(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Draw 3/4 Brass-Ribbed Emerald Armored Glass Vault Skylight Dome on roof."""
    # Cast shadow right + bottom
    cv.rect(x0 + 2, y1, x1 + 2, y1 + 2, C("kuro", 0))
    cv.vline(x1 + 1, y0 + 2, y1 + 1, C("kuro", 0))

    # Limestone curb & brass base collar
    cv.bevel_box(x0, y0 + 2, x1, y1, C("cream", 6), C("cream", 2), C("teal", 2))
    cv.box(x0 + 1, y0 + 2, x1 - 1, y1 - 1, C("yellow", 3))

    # Arched 3/4 vaulted emerald glass roof (y0 .. y1 - 2)
    mid_y = (y0 + y1) // 2
    for y in range(y0, y1 - 1):
        inset = 2 if y == y0 else (1 if y == y0 + 1 else 0)
        for x in range(x0 + 1 + inset, x1 - inset):
            rx = x - x0
            ry = y - y0
            # Brass transverse ribs every 8px + longitudinal ridge at mid_y - 1
            is_rib_v = (rx in (1 + inset, x1 - x0 - 1 - inset)) or (rx % 8 == 0)
            is_ridge_h = (y == y0 or y == mid_y - 1 or y == y1 - 2)
            if is_rib_v or is_ridge_h:
                col = C("yellow", 5 if (rx + ry) < 18 else (4 if y < mid_y else 2))
            else:
                # Beveled emerald-teal armored glass catching top-left sun
                if y < mid_y - 1:
                    col = C("teal", 5 if (rx + ry) % 6 in (1, 2) else 4)
                    if (rx % 8) in (1, 2) and y == y0 + 2:
                        col = C("white", 6)
                else:
                    col = C("teal", 3 if (rx + ry) % 5 == 0 else 2)
            cv.p(x, y, col)


def _draw_exchange_vault_vent(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Draw heavy armored bank-vault ventilation turret on left rooftop."""
    cv.rect(x0 + 2, y1, x1 + 2, y1 + 2, C("kuro", 0))
    # Thick bolted steel cap (3/4 top plane y0..y0+3)
    cv.box(x0 - 1, y0, x1 + 1, y0 + 3, C("steel", 0), C("steel", 4))
    cv.hline(x0, x1, y0 + 1, C("coolwhite", 5))
    for bx in range(x0 + 1, x1, 4):
        cv.p(bx, y0 + 2, C("steel", 1))
    # Reinforced turret body (y0+4 .. y1)
    cv.box(x0, y0 + 4, x1, y1, C("steel", 0), C("steel", 3))
    cv.vline(x0 + 1, y0 + 5, y1 - 1, C("steel", 5))
    cv.vline(x1 - 1, y0 + 5, y1 - 1, C("steel", 1))
    # Armored blast louvers & mana-filtration status LED
    cv.box(x0 + 3, y0 + 6, x1 - 5, y1 - 2, C("steel", 1), C("kuro", 1))
    for ly in range(y0 + 7, y1 - 2, 2):
        cv.hline(x0 + 4, x1 - 6, ly, C("steel", 4))
    cv.rect(x1 - 3, y0 + 6, x1 - 2, y0 + 7, C("teal", 5))
    cv.p(x1 - 3, y0 + 9, C("yellow", 5))


def _draw_exchange_2f_window(cv: Canvas, x0: int, x1: int, y0: int, y1: int, variant: int) -> None:
    """Draw brass-framed emerald-teal armored 2F window with appraisal lab interior."""
    # Carved limestone architrave surround
    cv.hline(x0 - 1, x1 + 1, y0 - 1, C("cream", 6))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, C("cream", 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 2, C("cream", 1))

    # Burnished brass security frame
    cv.bevel_box(x0, y0, x1, y1, C("yellow", 5), C("yellow", 2), C("teal", 1))
    mid_x = (x0 + x1) // 2
    transom_y = y0 + 6

    # Interior glass fill
    for y in range(y0 + 1, y1):
        ry = y - (y0 + 1)
        for x in range(x0 + 1, x1):
            if y < transom_y:
                col = C("glass", 1 if (x + y) % 5 != 0 else 3)
            elif ry < 11:
                col = C("teal", 1)
            elif ry < 16:
                col = C("teal", 2)
            else:
                col = C("teal", 3)
            if (x - x0) + ry in (4, 5, 6) and y != transom_y:
                col = C("glass", 5 if (x - x0) + ry == 5 else 4)
            cv.p(x, y, col)

    # Visible 2F Appraisal Lab interiors!
    cv.hline(x0 + 2, x1 - 2, y1 - 3, C("wood", 4))
    cv.hline(x0 + 2, x1 - 2, y1 - 2, C("darkwood", 2))
    if variant == 1:
        # Center window: Golden Assay Balance Scale & glowing blue crystal sample!
        cv.vline(mid_x - 5, y1 - 8, y1 - 4, C("yellow", 5))
        cv.hline(mid_x - 8, mid_x - 2, y1 - 8, C("yellow", 5))
        cv.p(mid_x - 8, y1 - 6, C("yellow", 4))
        cv.p(mid_x - 2, y1 - 6, C("teal", 5))
        # Spectrometer monitor on right half
        cv.box(mid_x + 3, y1 - 8, x1 - 3, y1 - 4, C("kuro", 0), C("glass", 5))
        cv.hline(mid_x + 4, x1 - 4, y1 - 6, C("white", 6))
    else:
        # Wing windows: Warm green/gold banker's lamp + mana ledger screen
        lx = x0 + 4 if variant == 0 else x1 - 5
        cv.hline(lx - 1, lx + 1, y1 - 7, C("green", 4))
        cv.hline(lx - 1, lx + 1, y1 - 6, C("yellow", 5))
        cv.p(lx, y1 - 5, C("yellow", 3))
        mx = mid_x + 3 if variant == 0 else x0 + 3
        cv.rect(mx, y1 - 7, mx + 4, y1 - 4, C("blue", 4))
        cv.p(mx + 1, y1 - 6, C("white", 6))

    # Brass transom & vertical mullion bars
    cv.hline(x0 + 1, x1 - 1, transom_y, C("yellow", 4))
    cv.hline(x0 + 1, x1 - 1, transom_y + 1, C("teal", 0))
    cv.vline(mid_x, y0 + 1, y1 - 1, C("yellow", 4))
    cv.vline(mid_x + 1, y0 + 1, y1 - 1, C("yellow", 2))


def build_mana_crystal_exchange() -> Canvas:
    """Build 112x112 (7x7) Mana-Stone Exchange Bank (`hg-bld-mana-crystal-exchange.png`)."""
    cv = Canvas(112, 112)

    # ------------------------------------------------------------------
    # 0. Soft Architectural Drop Shadow (Right Edge & Sidewalk Base)
    # ------------------------------------------------------------------
    cv.rect(108, 8, 110, 110, C("kuro", 0))
    cv.vline(111, 11, 109, C("pavement", 0))
    cv.rect(5, 110, 109, 111, C("kuro", 0))

    # ------------------------------------------------------------------
    # 1. 3/4 Recessed Limestone Roof, Vault Skylight, Vent & Security Cameras (y=2..29)
    # ------------------------------------------------------------------
    # Outer cream limestone parapet shell (x=4..107, y=4..27)
    cv.box(4, 4, 107, 27, C("cream", 0), C("cream", 4))
    # Classical corner stone finials (x=3..9 and x=102..108, y=2..7)
    for px0, px1 in [(3, 9), (102, 108)]:
        cv.box(px0, 2, px1, 7, C("cream", 0), C("cream", 5))
        cv.hline(px0 + 1, px1 - 1, 3, C("cream", 6))

    # North parapet coping & inner wall (y=4..8)
    cv.hline(10, 101, 4, C("cream", 0))
    cv.hline(10, 101, 5, C("cream", 6))
    cv.hline(7, 104, 6, C("cream", 3))
    cv.hline(7, 104, 7, C("cream", 1))
    cv.hline(7, 104, 8, C("stone", 0))

    # Side parapet coping (x=4..6 and x=105..107)
    for y in range(6, 26):
        cv.p(4, y, C("cream", 0))
        cv.p(5, y, C("cream", 6) if y % 6 != 0 else C("cream", 3))
        cv.p(6, y, C("cream", 2))
        cv.p(105, y, C("cream", 3))
        cv.p(106, y, C("cream", 4) if y % 6 != 0 else C("cream", 2))
        cv.p(107, y, C("cream", 0))

    # Recessed stone-tile roof deck (x=7..104, y=9..25)
    for y in range(9, 26):
        for x in range(7, 105):
            gx = (x - 7) % 10 == 0
            gy = (y - 9) % 5 == 0
            if gx or gy:
                col = C("pavement", 2)
            else:
                col = C("pavement", 3 if _hnoise(x, y, 61) < 160 else 4)
            if y == 9 or x == 7:
                col = C("pavement", 1)
            cv.p(x, y, col)

    # Left Rooftop: Armored Vault Ventilation Turret (x=10..29, y=4..22) + Brass Exhaust Pipe
    _draw_exchange_vault_vent(cv, 10, 4, 29, 22)
    cv.vline(31, 9, 22, C("yellow", 4))
    cv.vline(32, 9, 22, C("yellow", 2))
    cv.hline(30, 33, 8, C("yellow", 5))
    cv.hline(12, 34, 24, C("steel", 3))  # armored conduit along deck

    # Center Rooftop: Brass-Ribbed Emerald Armored Glass Vault Skylight (x=35..75, y=6..23)
    _draw_exchange_vault_skylight(cv, 35, 6, 75, 23)

    # Right Rooftop: Compact HVAC Chiller (x=80..93, y=12..21) + Dual PTZ Security Camera Masts
    draw_hvac_chiller(cv, 80, 12, w=14, h=9, dark_body=False)

    # North-West & North-East PTZ Security Camera Masts
    cv.vline(8, 4, 14, C("steel", 3))
    cv.rect(8, 4, 11, 5, C("white", 6))
    cv.p(11, 6, C("kuro", 0))
    cv.p(8, 3, C("red", 4))

    cv.vline(100, 5, 18, C("steel", 3))
    cv.vline(101, 5, 18, C("steel", 1))
    cv.hline(96, 100, 5, C("coolwhite", 5))
    # PTZ camera dome & red live recording LED
    cv.rect(95, 6, 98, 7, C("white", 6))
    cv.rect(96, 8, 97, 9, C("kuro", 0))
    cv.p(95, 5, C("red", 4))

    # Classical Limestone Balustrade & Projecting Cornice (x=2..109, y=26..30)
    for x in range(6, 106, 4):
        cv.rect(x, 25, x + 1, 26, C("cream", 5))
    cv.hline(2, 109, 27, C("cream", 0))
    cv.hline(3, 108, 28, C("cream", 6))
    for x in range(3, 109):
        cv.p(x, 29, C("cream", 4 if (x // 2) % 2 == 0 else 2))
    cv.hline(3, 108, 30, C("cream", 0))
    cv.p(2, 28, C("cream", 0))
    cv.p(109, 28, C("cream", 0))
    cv.p(2, 29, C("cream", 0))
    cv.p(109, 29, C("cream", 0))

    # ------------------------------------------------------------------
    # 2. 2F Classical Cream Limestone & Emerald-Teal Security Windows (y=31..64)
    # ------------------------------------------------------------------
    # Ashlar cream limestone wall courses
    for y in range(31, 65):
        ry = y - 31
        joint = ry % 5 == 0
        for x in range(3, 109):
            if x in (3, 108):
                cv.p(x, y, C("cream", 0))
            elif joint:
                cv.p(x, y, C("cream", 2))
            else:
                n = _hnoise(x, ry // 5, 83)
                cv.p(x, y, C("cream", 4 if n < 140 else (5 if n < 225 else 3)))

    # 4 Classical Fluted Limestone Pilasters with Carved Ionic Scroll Capitals
    pilasters_2f = [(4, 11), (36, 41), (70, 75), (100, 107)]
    for px0, px1 in pilasters_2f:
        draw_granite_pilaster(cv, px0, px1, 31, 59, ramp="cream", course_h=6, fluted=True, seed=91)
        # Classical Ionic scroll capital (y=31..33) & brass necking fillet
        cv.hline(px0, px1, 31, C("cream", 6))
        cv.p(px0, 32, C("cream", 6))
        cv.p(px1, 32, C("cream", 5))
        cv.hline(px0 + 1, px1 - 1, 32, C("yellow", 4))
        cv.p(px0, 33, C("cream", 2))
        cv.p(px1, 33, C("cream", 2))
        cv.hline(px0, px1, 59, C("cream", 6))

    # Under-cornice armored bullet CCTV cameras watching street approaches
    cv.rect(12, 31, 14, 32, C("coolwhite", 5))
    cv.p(15, 32, C("kuro", 0))
    cv.rect(97, 31, 99, 32, C("coolwhite", 5))
    cv.p(96, 32, C("kuro", 0))

    # 3 Brass-Framed Emerald-Teal Security Windows (y=34..55)
    _draw_exchange_2f_window(cv, 14, 33, 34, 55, variant=0)
    _draw_exchange_2f_window(cv, 44, 67, 34, 55, variant=1)
    _draw_exchange_2f_window(cv, 78, 97, 34, 55, variant=2)

    # Live Digital Mana-Stone Exchange Rate Ticker Band (x=10..101, y=59..62)
    cv.box(10, 59, 101, 62, C("yellow", 2), C("kuro", 0))
    ticker_segments = [
        (13, 17, ("orange", 5)),
        (19, 19, ("green", 5)),
        (23, 28, ("teal", 5)),
        (30, 31, ("green", 4)),
        (35, 39, ("red", 4)),
        (41, 41, ("orange", 5)),
        (45, 51, ("white", 6)),
        (55, 59, ("teal", 5)),
        (61, 62, ("green", 5)),
        (66, 71, ("orange", 5)),
        (73, 73, ("green", 4)),
        (77, 82, ("blue", 5)),
        (86, 91, ("red", 4)),
        (93, 94, ("orange", 5)),
        (97, 99, ("teal", 5)),
    ]
    for tx0, tx1, tc in ticker_segments:
        cv.hline(tx0, tx1, 60, C(*tc))
        if (tx1 - tx0) >= 3:
            cv.hline(tx0, tx1 - 1, 61, C(tc[0], max(1, tc[1] - 2)))

    # ------------------------------------------------------------------
    # 3. Official Bank Fascia Signboard (y=64..78 + shadow y=79 -> exact dy=4! signSlot dx=1,w=5 -> x=16..95)
    #    100% Language-Universal Pictogram: Faceted Cyan Mana-Crystal Cluster & Balance Scale Icon
    # ------------------------------------------------------------------
    cv.box(3, 64, 108, 78, C("teal", 0), C("navy", 0))
    # Double burnished gold & platinum frame
    cv.bevel_box(4, 64, 107, 78, C("yellow", 5), C("yellow", 2), C("navy", 0))
    cv.box(5, 65, 106, 77, C("orange", 4))
    cv.hline(6, 105, 66, C("teal", 2))
    cv.hline(6, 105, 76, C("teal", 1))

    # Deep emerald-navy bank signboard interior (y=67..75)
    for y in range(67, 76):
        for x in range(6, 106):
            col = C("teal", 0) if (x + y) % 5 == 0 else C("navy", 0)
            cv.p(x, y, col)

    # Subtle gold stiles demarcating the 5-tile signSlot (x=16..95) + Corner Diamond Vault Rosettes
    for sx_div in (15, 96):
        cv.vline(sx_div, 65, 77, C("orange", 3))
    for rcx in (10, 101):
        for dy_r in (-2, -1, 0, 1, 2):
            sp = 2 - abs(dy_r)
            cv.hline(rcx - sp, rcx + sp, 71 + dy_r, C("orange", 5 if dy_r <= 0 else 4))
        cv.p(rcx, 71, C("teal", 5))

    # CENTERED PICTOGRAM EMBLEM INSIDE signSlot (x=16..95, y=66..76, cx=55..56):
    # Left-Center: Radiant 3-Spire Faceted Cyan Mana-Crystal Cluster (x=32..51, y=66..76)
    crystal_cluster_rows = [
        "........WW........",
        ".......GWWC.......",
        "..b...GGWWCC...g..",
        ".BbB..GWWWTC..gGg.",
        "BBbBB.GWTTTC.gGGGg",
        "BBbBB.GWTTTC.gGGgg",
        ".BbBB.GTTTTC.gGgg.",
        "..bBB.GTTTTC.ggg..",
        "OOOOOOOOOOOOOOOOOO",
        ".OOOOccccOOOOOOcc.",
    ]
    cv.sprite_map(
        33,
        66,
        crystal_cluster_rows,
        {
            "W": C("white", 6),
            "G": C("glass", 6),
            "C": C("teal", 5),
            "T": C("teal", 4),
            "B": C("blue", 4),
            "b": C("blue", 5),
            "g": C("green", 4),
            "O": C("orange", 5),
            "c": C("cha", 7),
        },
    )
    #Mana sparkles around crystal cluster
    cv.p(32, 67, C("white", 6))
    cv.p(51, 67, C("teal", 5))

    # Center diamond divider pip at x=54..55
    cv.rect(54, 70, 55, 72, C("orange", 5))
    cv.p(54, 71, C("white", 6))

    # Right-Center: Precision Golden Assay Balance Scale (x=58..79, y=66..76)
    # Central pillar & crown finial (x=68..69, y=66..75)
    cv.rect(68, 66, 69, 75, C("orange", 5))
    cv.vline(68, 67, 74, C("cha", 7))
    cv.p(68, 66, C("white", 6))
    # Stepped golden base (x=64..73, y=75..76)
    cv.hline(65, 72, 75, C("cha", 7))
    cv.hline(64, 73, 76, C("orange", 4))
    # Horizontal balance beam (x=60..77, y=68)
    cv.hline(60, 77, 68, C("orange", 5))
    cv.hline(62, 75, 67, C("cha", 7))
    # Left scale pan (cx=61..62): chains + glowing cyan mana gem in pan!
    cv.p(60, 69, C("yellow", 4))
    cv.p(63, 69, C("yellow", 4))
    cv.p(59, 70, C("yellow", 4))
    cv.p(64, 70, C("yellow", 4))
    cv.rect(60, 70, 63, 72, C("teal", 5))
    cv.rect(61, 70, 62, 71, C("white", 6))
    cv.hline(59, 64, 73, C("orange", 5))
    cv.hline(60, 63, 74, C("orange", 3))
    # Right scale pan (cx=75..76): chains + stacked gold bullion ingots in pan!
    cv.p(74, 69, C("yellow", 4))
    cv.p(77, 69, C("yellow", 4))
    cv.p(73, 70, C("yellow", 4))
    cv.p(78, 70, C("yellow", 4))
    cv.rect(74, 71, 77, 72, C("orange", 5))
    cv.hline(75, 76, 70, C("cha", 7))
    cv.hline(73, 78, 73, C("orange", 5))
    cv.hline(74, 77, 74, C("orange", 3))

    # Flanking filigree molding inside signSlot (x=20..29 and x=82..91)
    for fx0, fx1 in [(20, 29), (82, 91)]:
        cv.hline(fx0, fx1, 70, C("orange", 4))
        cv.hline(fx0 + 1, fx1 - 1, 72, C("teal", 4))
        cv.p((fx0 + fx1) // 2, 71, C("white", 6))

    # Shadow under projecting signboard (y=79 = bottom row of dy=4!)
    cv.hline(3, 108, 79, C("cream", 0))

    # ------------------------------------------------------------------
    # 4. 1F Armored Limestone Storefront, Crystal Display Cases & Security Door (y=80..111)
    # ------------------------------------------------------------------
    # Rusticated cream/stone 1F wall
    for y in range(80, 107):
        joint = (y - 80) % 5 == 0
        for x in range(3, 109):
            if x in (3, 108):
                cv.p(x, y, C("cream", 0))
            elif joint:
                cv.p(x, y, C("cream", 2))
            else:
                cv.p(x, y, C("cream", 4 if (x + y) % 7 != 0 else 5))

    # --- LEFT 1F SHOWCASE: Radiant Blue/Cyan & Emerald Mana-Crystal Cases (x=8..38, y=82..105) ---
    cv.bevel_box(8, 82, 38, 105, C("yellow", 5), C("yellow", 2), C("kuro", 0))
    cv.box(9, 83, 37, 104, C("teal", 2), C("kuro", 0))
    # Overhead security spotlight bar
    cv.hline(12, 34, 84, C("white", 6))
    cv.hline(11, 35, 85, C("teal", 4))

    # Left velvet pedestal (x=12..22): Radiant A-Rank Blue/Cyan Mana Crystal Cluster!
    blue_cluster = [
        "...W....",
        "..GWC...",
        ".BWWCB..",
        "BBWWCBB.",
        "BBWCbBBW",
        "BBWCbBGC",
        ".BbCbBG.",
    ]
    cv.sprite_map(
        13,
        91,
        blue_cluster,
        {
            "W": C("white", 6),
            "G": C("glass", 6),
            "C": C("teal", 5),
            "B": C("blue", 4),
            "b": C("blue", 5),
        },
    )
    cv.p(12, 89, C("glass", 6))  # mana sparkle
    cv.p(21, 90, C("teal", 5))
    cv.hline(12, 22, 98, C("yellow", 5))
    cv.rect(11, 99, 23, 103, C("red", 2))
    cv.hline(11, 23, 99, C("red", 4))

    # Right velvet pedestal (x=25..34): Emerald Core inside Glass Bell Jar!
    cv.box(26, 91, 33, 98, C("glass", 4), C("navy", 0))
    cv.hline(27, 32, 90, C("glass", 5))
    cv.rect(28, 93, 31, 96, C("teal", 5))
    cv.p(29, 93, C("white", 6))
    cv.p(30, 95, C("green", 4))
    cv.hline(25, 34, 98, C("yellow", 5))
    cv.rect(25, 99, 34, 103, C("red", 2))
    cv.hline(25, 34, 99, C("red", 4))
    # Corner armored glass reflection
    for d in range(4):
        cv.p(10 + d, 84 + (3 - d), C("glass", 5))

    # --- RIGHT 1F SHOWCASE: S-Rank Red Mana Crystal & Gold Bullion / Vault Display (x=73..103, y=82..105) ---
    cv.bevel_box(73, 82, 103, 105, C("yellow", 5), C("yellow", 2), C("kuro", 0))
    cv.box(74, 83, 102, 104, C("teal", 2), C("kuro", 0))
    cv.hline(77, 99, 84, C("white", 6))
    cv.hline(76, 100, 85, C("yellow", 4))

    # Left pedestal (x=76..86): Fiery Crimson S-Rank Red-Gate Mana Crystal!
    red_cluster = [
        "...Y....",
        "..OYO...",
        ".ROWWOR.",
        "RROWORRR",
        "RROOORmR",
        ".RROORm.",
        "..RRRm..",
    ]
    cv.sprite_map(
        77,
        91,
        red_cluster,
        {
            "W": C("white", 6),
            "Y": C("yellow", 5),
            "O": C("orange", 5),
            "R": C("red", 4),
            "m": C("red", 2),
        },
    )
    cv.p(76, 89, C("yellow", 5))
    cv.p(85, 90, C("orange", 5))
    cv.hline(76, 86, 98, C("yellow", 5))
    cv.rect(76, 99, 86, 103, C("maple", 2))
    cv.hline(76, 86, 99, C("red", 4))

    # Right pedestal (x=89..100): Pyramid of Gold Bullion Bars & Mini Vault Wheel!
    # Mini circular vault door emblem on rear wall (cx=94, cy=90)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                cv.p(94 + dx, 90 + dy, C("steel", 4 if dx + dy < 0 else 2))
    cv.p(94, 90, C("yellow", 5))
    cv.hline(93, 95, 90, C("yellow", 4))
    cv.vline(94, 89, 91, C("yellow", 4))
    # Stacked gold bullion ingots (y=95..98)
    cv.rect(91, 95, 97, 96, C("yellow", 5))
    cv.hline(92, 96, 95, C("white", 6))
    cv.rect(89, 97, 93, 98, C("yellow", 4))
    cv.rect(95, 97, 99, 98, C("yellow", 5))
    cv.rect(89, 99, 100, 103, C("asphalt", 2))
    cv.hline(89, 100, 99, C("yellow", 4))
    for d in range(4):
        cv.p(75 + d, 84 + (3 - d), C("glass", 5))

    # --- CENTERED SECURITY ENTRANCE (x=41..70, centered at x=55.5 -> dx=2..3/4!) ---
    # Carved limestone Classical Portal Frame (x=41..70, y=80..107)
    cv.bevel_box(41, 80, 70, 107, C("cream", 6), C("cream", 1), C("cream", 3))
    cv.box(43, 82, 68, 107, C("cream", 0), C("kuro", 0))
    # Official Mint Brass Plaque & Biometric Card Reader on Portal Jambs
    cv.rect(41, 90, 42, 94, C("yellow", 5))
    cv.p(42, 92, C("yellow", 2))
    cv.rect(69, 91, 70, 94, C("steel", 2))
    cv.p(69, 92, C("teal", 5))
    # Overhead biometric security scanner bar & dome camera above door (y=81..84)
    cv.hline(48, 63, 81, C("steel", 2))
    cv.hline(51, 60, 81, C("teal", 5))
    cv.p(46, 81, C("red", 4))

    # Brass-Framed Emerald Armored Double Doors (x=44..67, y=83..107)
    # Transom light (y=83..86)
    cv.box(44, 83, 67, 86, C("yellow", 4), C("teal", 2))
    cv.hline(48, 63, 84, C("cream", 6))

    # Left door leaf: x=44..55, Right door leaf: x=56..67
    cv.box(44, 87, 67, 107, C("yellow", 4))
    cv.vline(55, 87, 107, C("yellow", 5))
    cv.vline(56, 87, 107, C("kuro", 0))

    for lx0, lx1 in [(45, 54), (57, 66)]:
        for y in range(88, 105):
            for x in range(lx0, lx1 + 1):
                # Warm bank teller hall & emerald armored glass tint
                if y < 92:
                    col = C("cream", 5)
                elif y < 96:
                    col = C("teal", 3)
                elif y == 96:
                    # Horizontal brass security bar across doors
                    col = C("yellow", 5)
                elif y < 101:
                    col = C("teal", 2)
                else:
                    col = C("teal", 1)
                if y != 96 and (x - lx0) + (y - 88) in (3, 4):
                    col = C("glass", 6)
                cv.p(x, y, col)
        # Brass kickplate (y=105..106)
        cv.hline(lx0, lx1, 105, C("yellow", 5))
        cv.hline(lx0, lx1, 106, C("yellow", 3))

    # Vertical brass security push handles
    cv.vline(53, 93, 100, C("white", 6))
    cv.vline(58, 93, 100, C("white", 6))

    # ------------------------------------------------------------------
    # 5. Classical Rusticated Stone Plinth, Steps & Brass Bollards (y=107..110)
    # ------------------------------------------------------------------
    cv.hline(2, 109, 107, C("cream", 6))
    cv.hline(2, 109, 108, C("cream", 4))
    cv.hline(2, 109, 109, C("stone", 2))
    cv.p(2, 108, C("cream", 0))
    cv.p(109, 108, C("cream", 0))

    # Stepped granite entrance threshold (x=40..71, y=107..110)
    cv.hline(41, 70, 107, C("white", 6))
    cv.hline(40, 71, 108, C("coolwhite", 5))
    cv.hline(39, 72, 109, C("stone", 4))
    cv.hline(39, 72, 110, C("stone", 1))

    # Brass-topped bank security bollards along sidewalk
    for bx in (14, 34, 77, 97):
        draw_bollard(cv, bx, 109, h=6, body_ramp="teal", cap_gold=True)

    return cv


def build_sign_ko_mana_exchange() -> Canvas:
    """Build 80x16 (5x1) Korean Signboard Overlay for Mana-Crystal Exchange (`마정석거래소`)."""
    cv = Canvas(80, 16)
    # Seamless match to x=16..95, y=64..79 of hg-bld-mana-crystal-exchange.png
    cv.rect(0, 0, 79, 14, C("navy", 0))
    cv.hline(0, 79, 0, C("yellow", 5))
    cv.hline(0, 79, 14, C("yellow", 2))
    cv.box(0, 1, 79, 13, C("orange", 4))
    cv.hline(1, 78, 2, C("teal", 2))
    cv.hline(1, 78, 12, C("teal", 1))
    cv.hline(0, 79, 15, C("cream", 0))

    for y in range(2, 13):
        for x in range(1, 79):
            if y not in (2, 12):
                col = C("teal", 0) if (x + y) % 5 == 0 else C("navy", 0)
                cv.p(x, y, col)

    # Crisp 9x10 Hangul: "마 정 석 거 래 소" (6 chars: x=5,17,29,41,53,65 -> ends at 73, shadow 74)
    exchange_glyphs = [
        (5, GLYPH_MA),
        (17, GLYPH_JEONG),
        (29, GLYPH_SEOK),
        (41, GLYPH_GEO),
        (53, GLYPH_RAE),
        (65, GLYPH_SO),
    ]
    for gx, glyph in exchange_glyphs:
        cv.bitmap(gx, 2, glyph, C("white", 6), shadow=C("ink", 0))

    return cv


# ==============================================================================
# CLI ENTRY POINT & MECHANICAL VERIFICATION
# ==============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G13 Hunter-Gate Major Guild Buildings A + Korean Sign Overlays (6 PNGs)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for generated 1x PNGs.",
    )
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("hg-bld-hunter-assoc-hq.png", build_hunter_assoc_hq),
        ("hg-bld-top-guild-tower.png", build_top_guild_tower),
        ("hg-bld-mana-crystal-exchange.png", build_mana_crystal_exchange),
        ("hg-sign-ko-assoc-hq.png", build_sign_ko_assoc_hq),
        ("hg-sign-ko-guild-tower.png", build_sign_ko_guild_tower),
        ("hg-sign-ko-mana-exchange.png", build_sign_ko_mana_exchange),
    ]

    failed = False
    print(
        f"{'Sprite':<36} {'Dim':<9} {'Opaque':>6} {'Colors':>6} "
        f"{'PV':>4} {'AV':>4} {'Black':>5} {'Status'}"
    )
    print("-" * 86)
    import shutil
    import tempfile

    with tempfile.TemporaryDirectory(prefix="stage_g13_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for filename, builder in targets:
            stg_path = stage_dir / filename
            out_path = out_dir / filename
            cv = builder()
            cv.save(stg_path)
            rep = verify_sprite(stg_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
            if not rep.ok:
                failed = True
            else:
                staged.append((stg_path, out_path))
            print(
                f"{filename:<36} {f'{rep.width}x{rep.height}':<9} "
                f"{rep.opaque_pixels:>6} {rep.unique_colors:>6} "
                f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
                f"{rep.pure_black_pixels:>5} {status}"
            )
            print(f"  sha256: {rep.pixel_sha256}")

        if not failed:
            for stg_path, out_path in staged:
                shutil.copy2(stg_path, out_path)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
