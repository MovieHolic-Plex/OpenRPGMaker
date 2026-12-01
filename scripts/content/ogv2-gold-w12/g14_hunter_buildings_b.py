#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G14) — Hunter-Gate Korean Commercial & Tactical Buildings B.

Generates ONLY 3 Gold Standard 3/4 pixel-art buildings locked to `palettes/hunter-gate.json`:
  1. hg-bld-artifact-armory-shop.png (96x96,  6x6) — Awakened Hunter Weapon & Potion Emporium (`각성무구점`)
  2. hg-bld-awakening-clinic.png     (96x112, 6x7) — Awakened Mana-Healing Medical Center (`치유센터`)
  3. hg-bld-raid-outpost-bunker.png  (96x80,  6x5) — Forward Gate Raid Command Container Outpost (`전초기지`)

Strict Gold Standard Rules:
  - Crisp 9x10 pixel Hangul glyph bitmaps inside 15px framed fascia signboards + 1px drop shadow
  - Deep 3/4 recessed roofs (25-32% height) with realistic multi-component rooftop equipment
  - Rich 1F showcase/interior windows (zero harsh white X diagonals across panes)
  - Material-specific [0] ramp contours (zero #000000 pure black, pv=0, av=0)
  - Centered 2-tile bottom entrances (dx = (w - 2) // 2 = 2..3 -> x = 32..63)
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-w12" / "_stage_g14"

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

    def glyph9x10(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        top_gleam: Color | None = None,
        shadow: Color | None = None,
    ) -> None:
        assert len(rows) == 10, f"Expected 10 rows, got {len(rows)}"
        for r in rows:
            assert len(r) == 9, f"Expected 9 cols, got {len(r)} in {r!r}"
        if shadow is not None:
            for dy, line in enumerate(rows):
                for dx, ch in enumerate(line):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, line in enumerate(rows):
            for dx, ch in enumerate(line):
                if ch == "#":
                    use_gleam = (
                        top_gleam is not None
                        and (dy == 0 or (dy > 0 and rows[dy - 1][dx] != "#"))
                    )
                    self.p(x0 + dx, y0 + dy, top_gleam if use_gleam else fg)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Crisp 9x10 Hangul Signboard Glyphs (각성무구점 · 치유센터 · 전초기지)
# ==============================================================================
GLYPH_GAK = [  # 각 (9x10)
    "#####.#..",
    "....#.#..",
    "...#..###",
    "..#...#..",
    ".#....#..",
    "......#..",
    ".######..",
    "......#..",
    "......#..",
    "......#..",
]

GLYPH_SEONG = [  # 성 (9x10)
    "..#....#.",
    ".#.#...#.",
    ".#.#.###.",
    "#...#..#.",
    "#...#..#.",
    ".......#.",
    "..#####..",
    ".#.....#.",
    ".#.....#.",
    "..#####..",
]

GLYPH_MU = [  # 무 (9x10)
    ".#######.",
    ".#.....#.",
    ".#.....#.",
    ".#.....#.",
    ".#######.",
    ".........",
    "#########",
    "....#....",
    "....#....",
    "....#....",
]

GLYPH_GU = [  # 구 (9x10)
    ".#######.",
    ".......#.",
    ".......#.",
    ".......#.",
    "......#..",
    ".........",
    "#########",
    "....#....",
    "....#....",
    "....#....",
]

GLYPH_JEOM = [  # 점 (9x10)
    "#####..#.",
    "..#....#.",
    ".#.#.###.",
    "#...#..#.",
    "#...#..#.",
    ".......#.",
    ".#######.",
    ".#.....#.",
    ".#.....#.",
    ".#######.",
]

GLYPH_CHI = [  # 치 (9x10)
    "..###..#.",
    ".......#.",
    "######.#.",
    "..##...#.",
    ".#..#..#.",
    ".#..#..#.",
    "#....#.#.",
    "#....#.#.",
    "#....#.#.",
    ".......#.",
]

GLYPH_YU = [  # 유 (9x10)
    "..#####..",
    ".#.....#.",
    ".#.....#.",
    ".#.....#.",
    "..#####..",
    ".........",
    "#########",
    "..#...#..",
    "..#...#..",
    "..#...#..",
]

GLYPH_SEN = [  # 센 (9x10)
    "..#...#.#",
    ".#.#..#.#",
    ".#.#.##.#",
    "#..#..#.#",
    "#..#..#.#",
    "......#.#",
    ".#.......",
    ".#.......",
    ".#.......",
    ".#######.",
]

GLYPH_TEO = [  # 터 (9x10)
    ".......#.",
    "#####..#.",
    "#......#.",
    "#......#.",
    "####.###.",
    "#......#.",
    "#......#.",
    "#......#.",
    "#####..#.",
    ".......#.",
]

GLYPH_JEON = [  # 전 (9x10)
    "#####..#.",
    "..#....#.",
    ".#.#.###.",
    "#...#..#.",
    "#...#..#.",
    ".......#.",
    ".#.......",
    ".#.......",
    ".#.......",
    ".#######.",
]

GLYPH_CHO = [  # 초 (9x10)
    "...###...",
    ".#######.",
    "...#.#...",
    "..#...#..",
    ".#.....#.",
    ".........",
    "....#....",
    "....#....",
    "....#....",
    "#########",
]

GLYPH_GI = [  # 기 (9x10)
    "#####..#.",
    "....#..#.",
    "....#..#.",
    "....#..#.",
    "...#...#.",
    "...#...#.",
    "..#....#.",
    ".#.....#.",
    "#......#.",
    ".......#.",
]

GLYPH_JI = [  # 지 (9x10)
    "######.#.",
    "..##...#.",
    "..##...#.",
    ".#..#..#.",
    ".#..#..#.",
    "#....#.#.",
    "#....#.#.",
    "#....#.#.",
    "#....#.#.",
    ".......#.",
]


# ==============================================================================
# Shared 3/4 Architectural Helpers
# ==============================================================================
def draw_wide_recessed_roof(
    cv: Canvas,
    parapet_ramp: str,
    floor_fn,
    top_y: int = 4,
    south_y: int = 21,
    pier_accent_ramp: str | None = None,
) -> None:
    """Draw 96px-wide 3/4 recessed parapet roof shell (x=2..93) with corner piers."""
    dark = C(parapet_ramp, 0)
    mid_d = C(parapet_ramp, 1)
    mid = C(parapet_ramp, 3)
    light = C(parapet_ramp, 4)
    hi = C(parapet_ramp, 6 if len(R[parapet_ramp]) > 6 else 5)
    acc = C(pier_accent_ramp, 4) if pier_accent_ramp else hi

    # Stepped corner piers (x=2..7 and x=88..93 rise 1px higher for organic silhouette)
    cv.box(2, top_y - 1, 7, top_y + 3, dark, light)
    cv.hline(3, 6, top_y, hi)
    cv.hline(3, 6, top_y + 2, acc)
    cv.box(88, top_y - 1, 93, top_y + 3, dark, light)
    cv.hline(89, 92, top_y, hi)
    cv.hline(89, 92, top_y + 2, acc)

    # North parapet coping & inner shadowed parapet wall
    cv.hline(8, 87, top_y, dark)
    cv.hline(8, 87, top_y + 1, hi)
    for x in range(16, 84, 12):
        cv.p(x, top_y + 1, mid)
    cv.hline(5, 90, top_y + 2, mid)
    cv.hline(5, 90, top_y + 3, mid_d)
    cv.hline(5, 90, top_y + 4, dark)

    # Left & right parapet side walls (x=2..4 and x=91..93)
    for y in range(top_y + 2, south_y):
        cv.p(2, y, dark)
        cv.p(3, y, hi if (y - top_y) % 6 != 0 else mid)
        cv.p(4, y, mid_d)
        cv.p(91, y, mid_d)
        cv.p(92, y, light if (y - top_y) % 6 != 0 else mid)
        cv.p(93, y, dark)

    # Roof deck interior (x=5..90, y=top_y+5..south_y-1)
    for y in range(top_y + 5, south_y):
        for x in range(5, 91):
            shade = -1 if (y == top_y + 5 or x in (5, 6)) else 0
            cv.p(x, y, floor_fn(x, y, shade))

    # South overhang cornice (x=1..94, y=south_y..south_y+3)
    cv.hline(1, 94, south_y, dark)
    cv.hline(2, 93, south_y + 1, hi)
    for x in range(14, 86, 16):
        cv.p(x, south_y + 1, light)
    cv.hline(2, 93, south_y + 2, acc if pier_accent_ramp else mid)
    cv.hline(2, 93, south_y + 3, mid_d)
    for sy in range(south_y, south_y + 4):
        cv.p(1, sy, dark)
        cv.p(94, sy, dark)


# ==============================================================================
# 1. hg-bld-artifact-armory-shop.png (96x96, 6x6)
#    Awakened Hunter Weapon & Potion Emporium (`각성무구점`)
# ==============================================================================
def build_artifact_armory_shop() -> Canvas:
    cv = Canvas(96, 96)

    # --- A. 3/4 Recessed Roof Deck & Parapet (y=0..25) ---
    def slate_roof_floor(x: int, y: int, shade: int = 0) -> Color:
        joint = ((x - 5) % 14 == 0) or ((y - 9) % 5 == 0)
        if joint:
            return C("asphalt", max(1, 2 + shade))
        n = _hnoise(x, y, 41)
        idx = 3 if n < 120 else (4 if n < 205 else 2)
        idx = max(1, min(5, idx + shade))
        return C("tarmac", idx) if (x + y) % 3 else C("asphalt", idx)

    draw_wide_recessed_roof(
        cv,
        parapet_ramp="steel",
        floor_fn=slate_roof_floor,
        top_y=4,
        south_y=21,
        pier_accent_ramp="yellow",
    )
    # Dark soffit shadow line beneath south cornice
    cv.hline(2, 93, 25, C("brick", 0))

    # Rooftop Drain Grates along south interior corner
    for gx in (8, 84):
        cv.rect(gx, 19, gx + 3, 20, C("kuro", 0))
        cv.p(gx + 1, 19, C("steel", 3))
        cv.p(gx + 2, 20, C("steel", 3))

    # 1) Left Forged Mana-Furnace Exhaust Flue & Brass Collar (x=9..21, y=0..18)
    cv.rect(11, 17, 23, 19, C("asphalt", 0))  # cast shadow on roof slab
    # Conical rain hood (y=0..3)
    cv.hline(13, 17, 0, C("steel", 0))
    cv.hline(11, 19, 1, C("steel", 5))
    cv.hline(12, 16, 1, C("steel", 6))
    cv.hline(10, 20, 2, C("steel", 3))
    cv.hline(11, 19, 3, C("steel", 0))
    # Vertical cylindrical gunmetal stack (x=11..19, y=4..16)
    flue_shades = [0, 3, 5, 6, 4, 3, 2, 1, 0]
    for y in range(4, 17):
        for dx, si in enumerate(flue_shades):
            x = 11 + dx
            if y in (7, 12) and 0 < dx < 8:
                # Brass reinforcement collar bands
                yb = 5 if dx in (2, 3) else (4 if dx in (1, 4, 5) else 2)
                cv.p(x, y, C("yellow", yb))
            else:
                cv.p(x, y, C("steel", si))
    # Flanged roof curb base (x=10..20, y=16..18)
    cv.box(10, 16, 20, 18, C("steel", 0), C("steel", 3))
    cv.hline(11, 19, 16, C("steel", 5))

    # 2) Center 3/4 Armored Rune-Forge Skylight (x=26..59, y=8..19)
    cv.rect(28, 19, 61, 20, C("asphalt", 0))  # skylight drop shadow
    # Raised gunmetal curb & brass rim
    cv.box(26, 10, 59, 19, C("steel", 0), C("steel", 2))
    cv.hline(27, 58, 18, C("yellow", 3))
    # Pitched 3/4 skylight frame (y=8..17) divided into 3 armored glass bays
    cv.box(27, 8, 58, 17, C("steel", 0), C("steel", 4))
    cv.hline(28, 57, 9, C("yellow", 4))
    for bay_idx, (bx0, bx1) in enumerate([(29, 36), (39, 46), (49, 56)]):
        cv.box(bx0 - 1, 9, bx1 + 1, 16, C("steel", 1))
        for py in range(10, 16):
            for px in range(bx0, bx1 + 1):
                diag = (px - bx0) + (py - 10)
                if diag in (3, 4):
                    col = C("glass", 6)
                elif diag == 5:
                    col = C("teal", 5)
                elif py <= 11:
                    col = C("glass", 3)
                elif py <= 13:
                    col = C("teal", 3 if (px + bay_idx) % 2 == 0 else 4)
                else:
                    col = C("glass", 2)
                cv.p(px, py, col)
        # Protective brass security bar across skylight pane
        cv.hline(bx0, bx1, 13, C("yellow", 3))

    # 3) Right Galvanized Ductwork & Twin-Fan Mana Scrubber Condenser (x=60..87, y=7..19)
    # Horizontal feeder duct from skylight curb to scrubber unit (x=60..68, y=12..16)
    cv.rect(60, 17, 69, 18, C("asphalt", 0))
    cv.hline(60, 68, 12, C("steel", 0))
    cv.hline(60, 68, 13, C("steel", 6))
    cv.hline(60, 68, 14, C("steel", 4))
    cv.hline(60, 68, 15, C("steel", 2))
    cv.hline(60, 68, 16, C("steel", 0))
    cv.vline(64, 12, 16, C("steel", 1))

    # Heavy Twin-Fan Mana Scrubber HVAC Unit (x=68..87, y=7..18)
    cv.rect(70, 18, 89, 19, C("asphalt", 0))
    # 3/4 top lid (y=7..9)
    cv.box(68, 7, 87, 9, C("steel", 0), C("steel", 5))
    cv.hline(69, 86, 8, C("coolwhite", 5))
    # Front body (y=9..18)
    cv.box(68, 9, 87, 18, C("steel", 0), C("steel", 3))
    cv.hline(69, 86, 10, C("steel", 5))
    # Circular fan shroud #1 (center 73, 14) and #2 (center 80, 14)
    for fcx in (73, 80):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                dist = abs(dx) + abs(dy)
                if dist == 4 or (abs(dx) == 3 and abs(dy) == 0) or (abs(dy) == 3 and abs(dx) == 0):
                    cv.p(fcx + dx, 14 + dy, C("steel", 1))
                elif dist <= 3:
                    blade = ((dx * dy) >= 0) and ((dx + dy) % 2 == 0)
                    cv.p(fcx + dx, 14 + dy, C("kuro", 2 if blade else 0))
        cv.p(fcx, 14, C("yellow", 4))
    # Right status panel LEDs on scrubber
    cv.vline(84, 10, 17, C("steel", 1))
    cv.p(85, 11, C("teal", 5))
    cv.p(85, 13, C("yellow", 5))
    for ly in (15, 16):
        cv.hline(85, 86, ly, C("steel", 1))

    # --- B. 2nd-Floor Dark Brick Wall & Gunmetal Pilasters (y=26..52) ---
    for y in range(26, 53):
        course = (y - 26) // 3
        mortar_h = ((y - 26) % 3 == 0)
        stag = 3 if (course % 2 == 1) else 0
        for x in range(2, 94):
            # Left & right riveted gunmetal structural pilasters (x=2..6, x=89..93)
            if x in (2, 93):
                cv.p(x, y, C("steel", 0))
                continue
            if 3 <= x <= 6:
                pil_c = C("steel", 4 if x == 3 else (3 if x in (4, 5) else 1))
                if x == 4 and (y - 28) % 6 == 0:
                    pil_c = C("yellow", 4)  # brass rivet
                cv.p(x, y, pil_c)
                continue
            if 89 <= x <= 92:
                pil_c = C("steel", 3 if x == 89 else (2 if x in (90, 91) else 1))
                if x == 90 and (y - 28) % 6 == 0:
                    pil_c = C("yellow", 3)  # brass rivet
                cv.p(x, y, pil_c)
                continue
            # Dark crimson-brown Hunter Guild brickwork (x=7..88)
            if y == 26:
                cv.p(x, y, C("brick", 0))
                continue
            mortar_v = ((x + stag) % 6 == 0)
            if mortar_h or mortar_v:
                cv.p(x, y, C("brick", 1) if (x + y) % 4 else C("stone", 1))
            else:
                n = _hnoise(x // 2, course, 73)
                if n < 85:
                    cv.p(x, y, C("brick", 2))
                elif n < 175:
                    cv.p(x, y, C("brick", 3))
                elif n < 230:
                    cv.p(x, y, C("aka", 3))
                else:
                    cv.p(x, y, C("brick", 4))

    # Decorative intermediate steel & brass floor-band molding (y=51..52)
    cv.hline(2, 93, 51, C("steel", 4))
    cv.hline(2, 93, 52, C("steel", 1))
    cv.p(2, 51, C("steel", 0))
    cv.p(93, 51, C("steel", 0))

    # Three 2F Arched/Beveled Guild Showroom Windows:
    #   Bay 0: x=11..32 (Guild Banners & Polearms)
    #   Bay 1: x=37..58 (Enchanting Rune Anvil & Chandelier)
    #   Bay 2: x=63..84 (Master Alchemist Reagent Shelves)
    for bay, (wx0, wx1) in enumerate([(11, 32), (37, 58), (63, 84)]):
        # Carved stone/gunmetal lintel with brass keystone (y=27..28)
        cv.hline(wx0 - 1, wx1 + 1, 27, C("steel", 0))
        cv.hline(wx0, wx1, 28, C("stone", 5))
        mid_x = (wx0 + wx1) // 2
        cv.hline(mid_x - 1, mid_x + 1, 27, C("yellow", 4))
        cv.hline(mid_x - 1, mid_x + 1, 28, C("yellow", 5))

        # Gunmetal outer window frame (y=29..48)
        cv.box(wx0, 29, wx1, 48, C("steel", 0), C("steel", 2))
        cv.box(wx0 + 1, 30, wx1 - 1, 47, C("yellow", 2))

        # Warm interior showcase background (x=wx0+2..wx1-2, y=31..46)
        for py in range(31, 47):
            for px in range(wx0 + 2, wx1 - 2 + 1):
                if py <= 34:
                    bg = C("cream", 5 if (px + py) % 5 == 0 else 4)
                elif py <= 40:
                    bg = C("cedar", 4 if py < 38 else 3)
                else:
                    bg = C("wood", 3 if py < 44 else 2)
                # Subtle top-left glass reflection band (never an X!)
                if (px - wx0) + (py - 31) in (3, 4) and py <= 37:
                    bg = C("cream", 6)
                cv.p(px, py, bg)

        # Unique 2F interior storytelling per window bay!
        if bay == 0:
            # Left bay: Royal Navy/Gold Guild Banner + Halberd Rack
            cv.rect(wx0 + 4, 32, wx0 + 9, 42, C("navy", 2))
            cv.hline(wx0 + 4, wx0 + 9, 32, C("yellow", 4))
            cv.p(wx0 + 6, 43, C("navy", 2))
            cv.p(wx0 + 7, 43, C("navy", 2))
            cv.rect(wx0 + 6, 35, wx0 + 7, 38, C("yellow", 5))  # crest on banner
            # Mounted halberd & greatsword on right side of bay 0
            cv.vline(wx0 + 15, 33, 45, C("wood", 1))
            cv.rect(wx0 + 14, 33, wx0 + 17, 36, C("steel", 5))
            cv.p(wx0 + 16, 34, C("teal", 5))
            cv.vline(wx0 + 18, 35, 45, C("steel", 5))
            cv.hline(wx0 + 17, wx0 + 19, 39, C("yellow", 4))
        elif bay == 1:
            # Center bay: Warm Rune Chandelier + Glowing Enchantment Pedestal
            cv.vline(mid_x, 31, 33, C("steel", 1))
            cv.hline(mid_x - 3, mid_x + 3, 34, C("yellow", 4))
            for lx in (mid_x - 3, mid_x, mid_x + 3):
                cv.p(lx, 33, C("white", 6))
            # Glowing cyan rune-orb & anvil on dark pedestal (y=39..46)
            cv.rect(mid_x - 4, 42, mid_x + 4, 46, C("steel", 1))
            cv.hline(mid_x - 5, mid_x + 5, 41, C("steel", 4))
            cv.rect(mid_x - 1, 37, mid_x + 1, 39, C("teal", 5))
            cv.p(mid_x, 38, C("white", 6))
        else:
            # Right bay: 2-tier Alchemy Potion Wall Rack
            for sy in (36, 42):
                cv.hline(wx0 + 3, wx1 - 3, sy, C("darkwood", 1))
            for fx, col_r in [(wx0 + 4, "red"), (wx0 + 8, "teal"), (wx0 + 13, "yellow"), (wx0 + 17, "green")]:
                cv.rect(fx, 33, fx + 1, 35, C(col_r, 4))
                cv.p(fx, 33, C("white", 6))
            for fx, col_r in [(wx0 + 5, "blue"), (wx0 + 9, "pink"), (wx0 + 14, "teal"), (wx0 + 17, "orange")]:
                cv.rect(fx, 39, fx + 1, 41, C(col_r, 4))
                cv.p(fx, 39, C("white", 6))

        # Gunmetal center mullion & upper transom bar (clean architectural muntins)
        cv.vline(mid_x, 30, 47, C("steel", 0))
        cv.vline(mid_x + 1, 30, 47, C("steel", 3))
        cv.hline(wx0 + 1, wx1 - 1, 36, C("steel", 0))

        # Projecting stone window sill + shadow (y=49..50)
        cv.hline(wx0 - 1, wx1 + 1, 49, C("stone", 5))
        cv.hline(wx0 - 1, wx1 + 1, 50, C("brick", 0))

    # --- C. Bold 15px Korean Fascia Signboard `각성무구점` (y=53..67) ---
    # 1px crisp brass frame inside steel[0] side piers -> full 13px dark face (y=54..66)
    cv.rect(4, 54, 91, 66, C("kuro", 0))
    cv.vline(2, 53, 67, C("steel", 0))
    cv.vline(93, 53, 67, C("steel", 0))
    cv.hline(3, 92, 53, C("yellow", 4))
    cv.vline(3, 53, 67, C("yellow", 4))
    cv.hline(3, 92, 67, C("yellow", 2))
    cv.vline(92, 54, 67, C("yellow", 2))
    # Subtle royal midnight gradient with clean 1px dark margins at y=54 and y=66
    for y in range(54, 67):
        for x in range(4, 92):
            if y in (54, 66):
                col = C("kuro", 0)
            elif y <= 59:
                col = C("navy", 0) if (x + y) % 5 != 0 else C("kuro", 1)
            else:
                col = C("kuro", 0)
            cv.p(x, y, col)
    for rx in (5, 90):
        for ry in (55, 65):
            cv.p(rx, ry, C("yellow", 4))

    # Left Heraldic Emblem: Crossed Rune-Swords over Crimson/Gold Guild Shield (x=8..20, y=55..65)
    # Shield body (x=10..18, y=56..64)
    for sy in range(56, 65):
        half = 4 if sy <= 60 else max(1, 64 - sy + 1)
        for sx in range(14 - half, 14 + half + 1):
            edge = (sx in (14 - half, 14 + half)) or (sy == 56) or (sy == 64)
            cv.p(sx, sy, C("yellow", 4) if edge else C("red", 3 if sx <= 14 else 2))
    # Crossed silver-cyan rune blades diagonal across x=8..20, y=55..65
    cv.line(9, 55, 19, 65, C("steel", 6))
    cv.line(19, 55, 9, 65, C("glass", 6))
    # Golden crossguards & pommels at bottom corners
    for gx, gy in [(10, 63), (11, 64), (18, 63), (17, 64)]:
        cv.p(gx, gy, C("yellow", 5))
    cv.p(9, 65, C("orange", 4))
    cv.p(19, 65, C("orange", 4))
    cv.p(14, 60, C("white", 6))  # bright crossing spark

    # Crisp 9x10 Hangul: 각 성 무 구 점 (x=25..77, y=55..64, 1px drop shadow at y=56..65, 1px pad y=54 & y=66)
    armory_glyphs = [
        (25, GLYPH_GAK),
        (36, GLYPH_SEONG),
        (47, GLYPH_MU),
        (58, GLYPH_GU),
        (69, GLYPH_JEOM),
    ]
    for gx, g_rows in armory_glyphs:
        cv.glyph9x10(
            gx,
            55,
            g_rows,
            fg=C("white", 6),
            top_gleam=None,
            shadow=C("orange", 2),
        )

    # Right S-Rank Faceted Cyan Mana-Crystal Emblem (x=82..88, y=56..64)
    crystal_rows = [
        "...#...",
        "..###..",
        ".#####.",
        "#######",
        "#######",
        ".#####.",
        "..###..",
        "...#...",
    ]
    for dy, row_s in enumerate(crystal_rows):
        for dx, ch in enumerate(row_s):
            if ch == "#":
                px, py = 82 + dx, 56 + dy
                if dx == 0 or dx == 6 or dy in (0, 7):
                    cc = C("yellow", 4)  # brass bezel
                elif dx <= 2 and dy <= 3:
                    cc = C("white", 6)
                elif dx <= 3:
                    cc = C("glass", 6)
                else:
                    cc = C("teal", 4 if dy < 5 else 3)
                cv.p(px, py, cc)

    # --- D. Crimson & Gunmetal Striped 3/4 Awning (x=1..94, y=68..73) ---
    for y in range(68, 74):
        for x in range(1, 95):
            if y == 68 and x in (1, 94):
                continue
            stripe = ((x - 1) // 5) % 2
            if y == 68:
                col = C("red", 1) if stripe == 0 else C("steel", 0)
            elif y in (69, 70):
                if stripe == 0:
                    col = C("red", 4 if y == 69 else 3)
                else:
                    col = C("steel", 4 if y == 69 else 3)
            elif y == 71:
                col = C("red", 2) if stripe == 0 else C("steel", 2)
            elif y == 72:
                col = C("yellow", 4 if (x % 2 == 0) else 3)  # brass valance braid
            else:
                # Scalloped valance fringe at y=73
                if (x - 1) % 5 in (0, 4):
                    continue
                col = C("red", 1) if stripe == 0 else C("steel", 0)
            cv.p(x, y, col)

    # --- E. 1F Storefront Wall, Lit Display Showcases & Centered Entrance (y=73..95) ---
    for y in range(73, 93):
        for x in range(2, 94):
            if cv.get(x, y) == TRANSPARENT:
                if x in (2, 93):
                    cv.p(x, y, C("steel", 0))
                elif x in (3, 4, 91, 92):
                    cv.p(x, y, C("steel", 2 if x in (3, 91) else 1))
                else:
                    cv.p(x, y, C("kuro", 1 if y < 76 else 2))

    # Grounded Granite Base Plinth across full width (x=1..94, y=92..95)
    cv.hline(1, 94, 92, C("steel", 0))
    cv.hline(2, 93, 93, C("pavement", 4))
    cv.hline(2, 93, 94, C("pavement", 2))
    cv.hline(1, 94, 95, C("pavement", 0))
    for sy in (93, 94):
        cv.p(1, sy, C("pavement", 0))
        cv.p(94, sy, C("pavement", 0))

    # 1) LEFT 1F LIT SHOWCASE WINDOW: Glowing Rune-Swords & Knight Armor (x=5..30, y=75..91)
    cv.bevel_box(
        5,
        75,
        30,
        91,
        outer=C("steel", 0),
        hi_tl=C("yellow", 4),
        sh_br=C("yellow", 1),
        fill=C("navy", 0),
    )
    # Warm overhead showcase spotlight strip (y=77)
    cv.hline(7, 28, 77, C("yellow", 5))
    cv.hline(9, 26, 78, C("navy", 1))
    # Velvet display platform at bottom (y=88..89)
    cv.hline(7, 28, 88, C("red", 3))
    cv.hline(7, 28, 89, C("darkwood", 2))

    # Showcase Item A (left): Vertical Glowing Cyan Rune-Greatsword (x=9..15, y=78..88)
    cv.p(12, 78, C("white", 6))
    for by in range(79, 85):
        cv.p(11, by, C("glass", 5))
        cv.p(12, by, C("white", 6) if by % 2 == 1 else C("teal", 5))
        cv.p(13, by, C("teal", 3))
    # Winged golden crossguard & grip
    cv.hline(9, 15, 85, C("yellow", 5))
    cv.p(9, 84, C("yellow", 4))
    cv.p(15, 84, C("yellow", 4))
    cv.vline(12, 86, 87, C("wood", 4))
    cv.p(12, 88, C("yellow", 5))

    # Showcase Item B (right): Awakened Steel Cuirass & Gold-Cross Kite Shield (x=17..28, y=79..88)
    # Mannequin armor shoulders & chestplate (x=17..23, y=79..87)
    cv.hline(18, 22, 79, C("steel", 5))
    cv.rect(17, 80, 23, 84, C("steel", 3))
    cv.hline(18, 22, 80, C("steel", 6))
    cv.vline(20, 80, 85, C("yellow", 4))
    cv.p(20, 82, C("teal", 5))  # mana core in chestplate
    cv.rect(18, 85, 22, 87, C("steel", 2))
    # Overlapping Kite Shield with glowing crest (x=22..28, y=81..88)
    for sy in range(81, 88):
        w_sh = 3 if sy <= 85 else (2 if sy == 86 else 1)
        for sx in range(25 - w_sh + 1, 25 + w_sh):
            border = (sx in (25 - w_sh + 1, 25 + w_sh - 1)) or (sy in (81, 87))
            cv.p(sx, sy, C("yellow", 4) if border else C("blue", 3))
    cv.vline(25, 82, 86, C("white", 6))
    cv.hline(24, 26, 84, C("white", 6))
    # Subtle glass corner highlight
    cv.line(7, 80, 9, 78, C("glass", 5))

    # 2) CENTERED ENTRANCE PORTAL (`dx = 2..3` -> x=32..63, y=74..95)
    # Left & right brass-trimmed gunmetal entrance piers (x=32..35 and x=60..63)
    for px0, px1 in [(32, 35), (60, 63)]:
        cv.box(px0, 74, px1, 93, C("steel", 0), C("steel", 2))
        cv.vline(px0 + 1, 75, 92, C("steel", 4))
        # Wall-mounted Glowing Guild Mana-Lantern (y=77..83)
        cv.hline(px0 + 1, px1 - 1, 77, C("yellow", 4))
        cv.rect(px0 + 1, 78, px1 - 1, 81, C("teal", 5))
        cv.p(px0 + 1, 79, C("white", 6))
        cv.hline(px0 + 1, px1 - 1, 82, C("yellow", 3))

    # Double Heavy Mahogany & Brass Entrance Doors (x=36..59, y=74..93)
    cv.box(36, 74, 59, 93, C("steel", 0), C("darkwood", 3))
    # Overhead transom light window (x=37..58, y=75..77)
    cv.box(37, 75, 58, 77, C("yellow", 3), C("orange", 4))
    cv.hline(39, 56, 76, C("yellow", 5))

    # Left leaf (x=37..47) & Right leaf (x=48..58), y=78..92
    for lx0, lx1, h_x in [(37, 47, 45), (48, 58, 50)]:
        cv.box(lx0, 78, lx1, 92, C("darkwood", 0), C("wood", 3))
        cv.hline(lx0 + 1, lx1 - 1, 79, C("wood", 5))
        # Upper beveled glass pane showing warm golden interior (y=80..86)
        cv.box(lx0 + 2, 80, lx1 - 2, 86, C("yellow", 3))
        for gy in range(81, 86):
            for gx in range(lx0 + 3, lx1 - 2):
                gcol = C("yellow", 5 if gy <= 82 else 4) if (gx + gy) % 4 == 0 else C("orange", 4 if gy <= 83 else 3)
                if (gx - lx0) + (gy - 81) == 3:
                    gcol = C("white", 6)
                cv.p(gx, gy, gcol)
        # Lower brass kickplate & recessed wood panel (y=88..91)
        cv.box(lx0 + 2, 88, lx1 - 2, 90, C("darkwood", 1), C("wood", 2))
        cv.hline(lx0 + 1, lx1 - 1, 91, C("yellow", 4))
        # Vertical brass pull handle
        cv.vline(h_x, 84, 88, C("yellow", 5))

    # Centered "OPEN" brass/crimson plaque on left door glass
    cv.rect(39, 83, 43, 84, C("red", 4))
    cv.hline(40, 42, 83, C("white", 6))

    # Stepped Granite Entrance Threshold flush to y=95 (x=32..63, y=93..95)
    cv.hline(32, 63, 93, C("stone", 6))
    cv.hline(32, 63, 94, C("stone", 4))
    cv.hline(32, 63, 95, C("pavement", 0))
    cv.p(32, 93, C("pavement", 0))
    cv.p(63, 93, C("pavement", 0))

    # 3) RIGHT 1F LIT SHOWCASE WINDOW: Cyan/Red Mana Potions & Artifact Core (x=65..90, y=75..91)
    cv.bevel_box(
        65,
        75,
        90,
        91,
        outer=C("steel", 0),
        hi_tl=C("yellow", 4),
        sh_br=C("yellow", 1),
        fill=C("navy", 0),
    )
    cv.hline(67, 88, 77, C("yellow", 5))
    # Upper wooden potion shelf at y=83 & lower display counter at y=89
    cv.hline(67, 88, 83, C("cedar", 4))
    cv.hline(67, 88, 89, C("cedar", 3))

    # Upper shelf potions (y=79..82): Ruby HP, Cyan Mana, Gold Elixir, Emerald Antidote
    potions_top = [
        (68, "red", "pink"),
        (73, "teal", "white"),
        (78, "yellow", "white"),
        (83, "green", "teal"),
    ]
    for px0, body_r, hi_r in potions_top:
        cv.hline(px0 + 1, px0 + 2, 79, C("cedar", 5))  # cork stopper
        cv.rect(px0, 80, px0 + 3, 82, C(body_r, 4))
        cv.p(px0 + 1, 80, C(hi_r, 5 if len(R[hi_r]) > 5 else 4))
        cv.vline(px0 + 3, 80, 82, C(body_r, 2))

    # Lower shelf: Large Cyan Mana Carafe (x=68..73), Large Crimson HP Carafe (x=75..80), Awakening Core (x=82..87)
    # Cyan Mana Carafe
    cv.hline(70, 71, 84, C("yellow", 4))
    cv.rect(69, 85, 72, 88, C("glass", 5))
    cv.rect(70, 86, 71, 88, C("teal", 5))
    cv.p(69, 86, C("white", 6))
    # Crimson HP Carafe
    cv.hline(77, 78, 84, C("yellow", 4))
    cv.rect(76, 85, 79, 88, C("red", 4))
    cv.p(77, 86, C("pink", 5))
    cv.vline(79, 85, 88, C("red", 2))
    # Purple-Pink Awakening Monster Core on golden cushion
    cv.hline(82, 87, 88, C("yellow", 4))
    cv.rect(83, 85, 86, 87, C("pink", 3))
    cv.p(84, 85, C("pink", 5))
    cv.p(84, 86, C("white", 6))

    # Street-side Brass-Bound Guild Supply Crate at far right sidewalk (x=85..92, y=88..94)
    cv.box(85, 88, 92, 94, C("wood", 0), C("wood", 4))
    cv.hline(86, 91, 89, C("cedar", 5))
    cv.p(86, 89, C("yellow", 4))
    cv.p(91, 89, C("yellow", 4))
    cv.p(86, 93, C("yellow", 3))
    cv.p(91, 93, C("yellow", 3))
    cv.line(87, 90, 90, 93, C("wood", 2))

    return cv


# ==============================================================================
# 2. hg-bld-awakening-clinic.png (96x112, 6x7)
#    Awakened Mana-Healing Medical Center (`치유센터`)
# ==============================================================================
def build_awakening_clinic() -> Canvas:
    cv = Canvas(96, 112)

    # --- A. 3/4 Recessed Medical Rooftop (y=0..27) ---
    def clinic_roof_floor(x: int, y: int, shade: int = 0) -> Color:
        # Clean light-grey urethane/membrane grid
        if (x - 5) % 14 == 0 or (y - 10) % 6 == 0:
            return C("coolwhite", max(0, 1 + shade))
        n = _hnoise(x, y, 109)
        idx = 3 if n < 155 else (4 if n < 220 else 2)
        idx = max(0, min(5, idx + shade))
        return C("coolwhite", idx)

    draw_wide_recessed_roof(
        cv,
        parapet_ramp="coolwhite",
        floor_fn=clinic_roof_floor,
        top_y=5,
        south_y=23,
        pier_accent_ramp="teal",
    )
    # Glowing mint-teal architectural band along south parapet cornice (y=25) & soffit (y=27)
    cv.hline(2, 93, 25, C("teal", 4))
    cv.hline(8, 87, 25, C("teal", 5))
    cv.hline(2, 93, 27, C("coolwhite", 0))

    # 1) Left Rooftop Elevator/Stair Penthouse (x=7..25, y=1..19)
    cv.rect(9, 18, 27, 20, C("coolwhite", 0))  # shadow on roof membrane
    # Penthouse overhang cap (x=6..26, y=1..3)
    cv.box(6, 1, 26, 3, C("coolwhite", 0), C("white", 6))
    cv.hline(7, 25, 3, C("teal", 4))
    # Penthouse body (x=7..25, y=4..18)
    cv.box(7, 4, 25, 18, C("coolwhite", 0), C("coolwhite", 4))
    cv.hline(8, 24, 5, C("white", 6))
    # Louvered intake vents on left half (x=9..14, y=7..13)
    for ly in (7, 9, 11, 13):
        cv.hline(9, 14, ly, C("coolwhite", 1))
        cv.hline(9, 14, ly + 1, C("white", 5))
    # Steel service access door on right half (x=17..23, y=7..17)
    cv.box(17, 7, 23, 17, C("steel", 0), C("steel", 3))
    cv.rect(19, 9, 21, 11, C("glass", 4))
    cv.p(22, 13, C("yellow", 4))

    # 2) Center Tilted Photovoltaic Solar Arrays (2 racks: x=29..45 & x=47..63, y=8..20)
    for sx0, sx1 in [(29, 45), (47, 63)]:
        # Support struts & shadow on roof
        cv.rect(sx0 + 1, 19, sx1 + 1, 20, C("coolwhite", 0))
        cv.vline(sx0 + 3, 17, 19, C("steel", 1))
        cv.vline(sx1 - 3, 17, 19, C("steel", 1))
        # Aluminum solar frame (y=8..17)
        cv.box(sx0, 8, sx1, 17, C("steel", 0), C("coolwhite", 5))
        # Deep blue monocrystalline cells (x=sx0+1..sx1-1, y=9..16)
        for py in range(9, 17):
            for px in range(sx0 + 1, sx1):
                cell_v = ((px - sx0) % 4 == 0)
                cell_h = (py == 13)
                if cell_v or cell_h:
                    col = C("glass", 4)
                else:
                    diag = (px - sx0) + (py - 9)
                    if diag in (4, 5):
                        col = C("glass", 6)
                    elif py <= 11:
                        col = C("blue", 3)
                    elif py <= 14:
                        col = C("blue", 2)
                    else:
                        col = C("blue", 1)
                cv.p(px, py, col)

    # 3) Right Pressurized Medical Oxygen & Mana-Gas Tanks + Chiller (x=66..89, y=4..20)
    cv.rect(67, 19, 90, 20, C("coolwhite", 0))
    # Twin vertical white/teal cryogenic O2 & Mana tanks (x=66..72 and x=74..80, y=4..19)
    for tx0 in (66, 74):
        # Domed teal top cap (y=4..6)
        cv.hline(tx0 + 2, tx0 + 4, 4, C("teal", 0))
        cv.hline(tx0 + 1, tx0 + 5, 5, C("teal", 4))
        cv.hline(tx0 + 2, tx0 + 3, 5, C("teal", 5))
        cv.hline(tx0, tx0 + 6, 6, C("teal", 3))
        cv.p(tx0, 6, C("teal", 0))
        cv.p(tx0 + 6, 6, C("teal", 0))
        # Cylindrical white pressurized body (y=7..17)
        tank_shades = [
            C("coolwhite", 0),
            C("coolwhite", 4),
            C("white", 6),
            C("white", 5),
            C("coolwhite", 3),
            C("coolwhite", 2),
            C("coolwhite", 0),
        ]
        for ty in range(7, 18):
            for dx, tc in enumerate(tank_shades):
                if ty == 11 and 0 < dx < 6:
                    # Mint-emerald identification band
                    cv.p(tx0 + dx, ty, C("green", 4 if dx <= 3 else 3))
                else:
                    cv.p(tx0 + dx, ty, tc)
        cv.hline(tx0, tx0 + 6, 18, C("steel", 1))
        # Tiny green medical cross on tank front
        cv.p(tx0 + 3, 14, C("teal", 4))
        cv.hline(tx0 + 2, tx0 + 4, 15, C("teal", 4))
        cv.p(tx0 + 3, 16, C("teal", 4))

    # Overhead manifold pipe & pressure gauge linking both tanks to chiller (y=8..10)
    cv.hline(72, 83, 9, C("steel", 5))
    cv.p(73, 8, C("red", 4))     # pressure gauge dial
    cv.p(81, 8, C("yellow", 4))  # valve wheel

    # Compact rooftop chiller unit at far right (x=82..89, y=11..19)
    cv.box(82, 11, 89, 19, C("steel", 0), C("coolwhite", 4))
    cv.hline(83, 88, 12, C("white", 6))
    cv.rect(84, 14, 86, 16, C("kuro", 1))
    cv.p(85, 15, C("steel", 4))
    cv.p(87, 14, C("green", 4))

    # --- B. 3F & 2F White Ceramic Curtain-Wall Facade (y=28..67) ---
    for y in range(28, 68):
        course_h = ((y - 28) % 5 == 0)
        for x in range(2, 94):
            if x in (2, 93):
                cv.p(x, y, C("coolwhite", 0))
                continue
            # Left architectural mint-teal vertical illuminated fin (x=4..9)
            if 4 <= x <= 9:
                if x in (4, 9):
                    fc = C("teal", 1)
                elif x == 6:
                    fc = C("white", 6) if (y % 4 != 0) else C("teal", 5)  # LED light channel
                elif x == 5:
                    fc = C("teal", 5)
                else:
                    fc = C("teal", 3)
                cv.p(x, y, fc)
                continue
            # Clean white ceramic facade panels with subtle low-contrast joints
            joint_v = (x in (11, 37, 63, 90))
            if course_h or joint_v:
                cv.p(x, y, C("coolwhite", 3))
            else:
                cv.p(x, y, C("white", 6 if x < 52 else 5))

    # Horizontal mint-teal architectural belt between 3F & 2F (y=47..48)
    cv.hline(10, 92, 47, C("teal", 4))
    cv.hline(10, 92, 48, C("coolwhite", 2))

    # 3F RECOVERY WARD RIBBON WINDOWS (y=30..45) — 3 wide bays: (13..36), (39..62), (65..89)
    for bay, (wx0, wx1) in enumerate([(13, 36), (39, 62), (65, 89)]):
        cv.box(wx0, 30, wx1, 45, C("coolwhite", 0), C("coolwhite", 4))
        cv.hline(wx0 + 1, wx1 - 1, 31, C("white", 6))
        # Interior ward sky-teal glass & hospital bed scene (x=wx0+2..wx1-2, y=32..43)
        for py in range(32, 44):
            for px in range(wx0 + 2, wx1 - 1):
                if py <= 35:
                    col = C("glass", 3 if (px + bay) % 4 else 4)
                elif py <= 39:
                    col = C("glass", 4)
                else:
                    col = C("teal", 2)
                # Gentle diagonal glass sky reflection near left side
                if (px - wx0) + (py - 32) in (4, 5) and py <= 39:
                    col = C("glass", 6)
                cv.p(px, py, col)

        # Clean Hospital Recovery Bed + IV Stand + Vital Monitor inside each 3F bay
        bx = wx0 + 5
        # Vital waveform monitor on wall (y=34..37)
        cv.box(bx + 9, 34, bx + 14, 37, C("steel", 1), C("kuro", 0))
        cv.p(bx + 10, 36, C("green", 4))
        cv.p(bx + 11, 35, C("green", 5))
        cv.p(bx + 12, 36, C("green", 4))
        cv.p(bx + 13, 35, C("teal", 5))
        # Recovery bed mattress & mint blanket (y=40..43)
        cv.rect(bx, 40, bx + 11, 42, C("white", 6))
        cv.rect(bx + 4, 41, bx + 11, 43, C("teal", 4))
        cv.rect(bx + 1, 39, bx + 3, 40, C("white", 5))  # pillow
        # IV drip pole
        cv.vline(bx - 2, 35, 43, C("coolwhite", 5))
        cv.rect(bx - 3, 35, bx - 2, 37, C("glass", 6))

        # Center brushed aluminum mullion
        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x, 31, 44, C("coolwhite", 1))
        cv.vline(mid_x + 1, 31, 44, C("white", 5))
        cv.hline(wx0, wx1, 45, C("coolwhite", 1))

    # 2F MANA-DIAGNOSTIC & BIO-POD WINDOWS (y=50..65) — 3 bays: (13..36), (39..62), (65..89)
    for bay, (wx0, wx1) in enumerate([(13, 36), (39, 62), (65, 89)]):
        cv.box(wx0, 50, wx1, 65, C("coolwhite", 0), C("coolwhite", 4))
        cv.hline(wx0 + 1, wx1 - 1, 51, C("white", 6))
        for py in range(52, 64):
            for px in range(wx0 + 2, wx1 - 1):
                col = C("glass", 2 if py <= 55 else 3)
                if (px - wx0) + (py - 52) in (3, 4) and py <= 58:
                    col = C("glass", 6)
                cv.p(px, py, col)

        if bay == 0:
            # Left 2F bay: Circular Glowing Mana-Resonance Scanner Ring (MRI)
            cx_m, cy_m = wx0 + 11, 58
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    d = abs(dx) + abs(dy)
                    if d in (4, 5):
                        cv.p(cx_m + dx, cy_m + dy, C("white", 6 if dy < 0 else 4))
                    elif d == 3:
                        cv.p(cx_m + dx, cy_m + dy, C("teal", 5))
            cv.hline(wx0 + 4, wx0 + 16, 62, C("coolwhite", 5))
        elif bay == 1:
            # Center 2F bay: Twin Glowing Aquamarine Mana-Infusion Chambers
            for pod_x in (wx0 + 5, wx0 + 13):
                cv.hline(pod_x, pod_x + 5, 53, C("white", 6))
                cv.rect(pod_x, 54, pod_x + 5, 62, C("teal", 4))
                cv.vline(pod_x + 1, 54, 62, C("white", 6))
                cv.vline(pod_x + 2, 54, 62, C("teal", 5))
                cv.hline(pod_x, pod_x + 5, 63, C("steel", 3))
        else:
            # Right 2F bay: Cleanroom Reagent Cabinets & Illuminated Cross Display
            cv.box(wx0 + 4, 54, wx0 + 11, 63, C("coolwhite", 4), C("glass", 4))
            cv.hline(wx0 + 5, wx0 + 10, 58, C("white", 6))
            for rx in (wx0 + 6, wx0 + 8, wx0 + 10):
                cv.p(rx, 56, C("teal", 5))
                cv.p(rx, 61, C("green", 4))
            # Illuminated green cross monitor on right wall
            cv.box(wx0 + 14, 54, wx0 + 20, 60, C("steel", 1), C("teal", 1))
            cv.vline(wx0 + 17, 55, 59, C("green", 5))
            cv.hline(wx0 + 15, wx0 + 19, 57, C("green", 5))

        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x, 51, 64, C("coolwhite", 1))
        cv.hline(wx0, wx1, 65, C("coolwhite", 1))

    # --- C. Crisp 15px Korean Medical Fascia Signboard `치유센터` (y=68..82) ---
    cv.hline(2, 93, 67, C("teal", 0))
    cv.rect(4, 69, 91, 81, C("teal", 0))
    cv.vline(2, 68, 82, C("teal", 0))
    cv.vline(93, 68, 82, C("teal", 0))
    cv.hline(3, 92, 68, C("teal", 5))
    cv.vline(3, 68, 82, C("teal", 5))
    cv.hline(3, 92, 82, C("teal", 3))
    cv.vline(92, 69, 82, C("teal", 3))
    # Deep emerald-slate interior face (y=69..81, 1px dark padding at y=69 & y=81)
    for y in range(69, 82):
        for x in range(4, 92):
            if y in (69, 81):
                col = C("teal", 0)
            elif y <= 75:
                col = C("green", 0) if (x + y) % 5 == 0 else C("teal", 0)
            else:
                col = C("teal", 0)
            cv.p(x, y, col)

    # Left Glowing Emerald + Ruby Cross Emblem Badge (x=7..21, y=70..80)
    cv.box(7, 70, 21, 80, C("teal", 4), C("white", 6))
    cv.p(7, 70, C("teal", 1))
    cv.p(21, 70, C("teal", 1))
    cv.p(7, 80, C("teal", 1))
    cv.p(21, 80, C("teal", 1))
    # Outer emerald-teal cross arms (center at x=14, y=75)
    cv.rect(12, 71, 16, 79, C("green", 4))
    cv.rect(9, 73, 19, 77, C("green", 4))
    # Bright mint inner highlight + Glowing Ruby-Red Emergency Core Cross at center!
    cv.rect(13, 72, 15, 78, C("teal", 5))
    cv.rect(10, 74, 18, 76, C("teal", 5))
    cv.vline(14, 73, 77, C("red", 4))
    cv.hline(12, 16, 75, C("red", 4))
    cv.p(14, 75, C("pink", 5))

    # Crisp 9x10 Hangul: 치 유 센 터 (x=26..70, y=70..79, 1px drop shadow at y=71..80, 1px pad y=69 & y=81)
    clinic_glyphs = [
        (26, GLYPH_CHI),
        (38, GLYPH_YU),
        (50, GLYPH_SEN),
        (62, GLYPH_TEO),
    ]
    for gx, g_rows in clinic_glyphs:
        cv.glyph9x10(
            gx,
            70,
            g_rows,
            fg=C("white", 6),
            top_gleam=None,
            shadow=C("ink", 0),
        )

    # Right `24H 응급` Glowing Emergency Pill Badge (x=75..89, y=71..79)
    cv.box(75, 71, 89, 79, C("red", 1), C("red", 3))
    cv.hline(76, 88, 72, C("red", 4))
    # Crisp white heartbeat ECG pulse line inside badge!
    cv.hline(77, 79, 75, C("white", 6))
    cv.p(80, 73, C("white", 6))
    cv.p(81, 72, C("white", 6))
    cv.p(82, 77, C("white", 6))
    cv.p(83, 74, C("white", 6))
    cv.hline(84, 87, 75, C("teal", 5))

    # --- D. 1F Clinic Lobby, Reception, Healing Pods & Centered Sliding Doors (y=83..111) ---
    for y in range(83, 108):
        for x in range(2, 94):
            if x in (2, 93):
                cv.p(x, y, C("coolwhite", 0))
            elif 4 <= x <= 6:
                cv.p(x, y, C("teal", 4 if x == 5 else 3))
            else:
                cv.p(x, y, C("white", 5 if y % 6 != 0 else 4))

    # Grounded Ceramic & Granite Plinth (x=1..94, y=108..111)
    cv.hline(1, 94, 108, C("coolwhite", 1))
    cv.hline(2, 93, 109, C("white", 5))
    cv.hline(2, 93, 110, C("coolwhite", 3))
    cv.hline(1, 94, 111, C("pavement", 0))
    for sy in (109, 110):
        cv.p(1, sy, C("pavement", 0))
        cv.p(94, sy, C("pavement", 0))

    # Projecting Mint-Glass Entrance Canopy over Centered Doors (x=28..67, y=83..87)
    cv.box(28, 83, 67, 87, C("teal", 0), C("teal", 4))
    cv.hline(29, 66, 84, C("teal", 5))
    cv.hline(30, 65, 86, C("white", 6))  # illuminated canopy downlight strip

    # 1) LEFT 1F WINDOW: Bright Clinic Reception Desk & Waiting Area (x=7..29, y=86..106)
    cv.box(7, 86, 29, 106, C("coolwhite", 0), C("coolwhite", 4))
    for py in range(88, 105):
        for px in range(9, 28):
            if py <= 91:
                col = C("cream", 6)  # warm-clean lobby ceiling cove light
            elif py <= 98:
                col = C("white", 5 if (px + py) % 4 else 6)
            else:
                col = C("coolwhite", 3)
            cv.p(px, py, col)
    # Wall-mounted Emerald Cross behind reception desk (x=13..17, y=90..94)
    cv.vline(15, 90, 94, C("teal", 4))
    cv.hline(13, 17, 92, C("teal", 4))
    # Receptionist & Monitor silhouette (x=13..20, y=95..98)
    cv.rect(18, 95, 21, 97, C("steel", 2))
    cv.p(19, 96, C("teal", 5))
    cv.rect(14, 95, 15, 96, C("kinari", 4))
    cv.rect(13, 97, 16, 98, C("white", 6))
    # Curved White & Mint Reception Counter (x=9..23, y=99..104)
    cv.hline(9, 23, 99, C("teal", 4))
    cv.rect(9, 100, 23, 104, C("white", 6))
    cv.hline(10, 22, 102, C("teal", 5))
    # Indoor Potted Healing Plant at right of reception window (x=24..27, y=96..104)
    cv.rect(25, 96, 26, 99, C("foliage", 4))
    cv.p(24, 98, C("foliage", 5))
    cv.p(27, 98, C("foliage", 3))
    cv.rect(25, 101, 26, 104, C("cedar", 4))

    # 2) CENTERED AUTOMATIC SLIDING GLASS DOORS (`dx = 2..3` -> x=32..63, y=88..111)
    cv.box(32, 88, 63, 109, C("steel", 0), C("coolwhite", 4))
    # Automatic overhead door operator header & motion sensor (x=33..62, y=88..90)
    cv.rect(33, 88, 62, 90, C("steel", 2))
    cv.hline(34, 61, 89, C("coolwhite", 5))
    cv.hline(45, 50, 89, C("kuro", 0))
    cv.p(47, 89, C("green", 5))  # active motion sensor LED
    cv.p(48, 89, C("teal", 5))

    # Fixed glass sidelights (x=33..35 and x=60..62) + Twin Sliding Leaves (x=36..47 and x=48..59)
    for gx0, gx1 in [(33, 35), (36, 47), (48, 59), (60, 62)]:
        cv.box(gx0, 91, gx1, 108, C("coolwhite", 1))
        for gy in range(92, 108):
            for gx in range(gx0 + 1, gx1):
                if gy <= 95:
                    gcol = C("glass", 3)
                elif gy <= 102:
                    gcol = C("glass", 4 if (gx + gy) % 5 else 5)
                else:
                    gcol = C("teal", 4 if gy < 106 else 3)
                # Subtle diagonal reflection on main door panes
                if gx0 in (36, 48) and (gx - gx0) + (gy - 92) in (4, 5) and gy <= 101:
                    gcol = C("white", 6)
                cv.p(gx, gy, gcol)

    # Automatic sliding safety band & crisp medical cross decals on both door leaves (y=99..101)
    cv.hline(37, 46, 100, C("white", 6))
    cv.hline(49, 58, 100, C("white", 6))
    for cx_d in (41, 54):
        cv.vline(cx_d, 96, 98, C("teal", 5))
        cv.hline(cx_d - 1, cx_d + 1, 97, C("teal", 5))
        cv.p(cx_d, 97, C("white", 6))
    # Center parting seam between sliding doors
    cv.vline(47, 91, 108, C("steel", 2))
    cv.vline(48, 91, 108, C("coolwhite", 5))

    # Barrier-Free Tactile Threshold Ramp flush to y=111 (x=32..63, y=109..111)
    cv.hline(32, 63, 109, C("yellow", 4))  # tactile warning strip
    for tx in range(34, 62, 2):
        cv.p(tx, 109, C("yellow", 5))
    cv.hline(32, 63, 110, C("pavement", 4))
    cv.hline(32, 63, 111, C("pavement", 0))

    # 3) RIGHT 1F WINDOW: Visible Awakened Mana-Healing Capsule Pods! (x=66..89, y=86..106)
    cv.box(66, 86, 89, 106, C("coolwhite", 0), C("coolwhite", 4))
    # Bio-regeneration chamber dark navy interior (x=68..87, y=88..104)
    cv.rect(68, 88, 87, 104, C("navy", 0))
    cv.hline(69, 86, 88, C("teal", 3))

    # Twin Upright Luminous Mana-Regeneration Capsule Pods (Pod 1: x=69..76, Pod 2: x=79..86)
    for px0 in (69, 79):
        # Upper pod dome & emitters (y=89..91)
        cv.hline(px0 + 1, px0 + 6, 89, C("white", 6))
        cv.rect(px0, 90, px0 + 7, 91, C("coolwhite", 4))
        cv.hline(px0 + 2, px0 + 5, 91, C("teal", 5))
        # Luminous emerald-cyan bio-gel cylinder (y=92..101)
        for py in range(92, 102):
            for dx in range(8):
                if dx in (0, 7):
                    pc = C("steel", 2)
                elif dx == 1:
                    pc = C("glass", 5)
                elif dx == 2:
                    pc = C("white", 6) if py % 3 != 0 else C("teal", 5)
                elif dx in (3, 4):
                    pc = C("teal", 5 if py < 98 else 4)
                elif dx == 5:
                    pc = C("green", 4)
                else:
                    pc = C("teal", 3)
                cv.p(px0 + dx, py, pc)
        # Floating mana restoration sparkles inside gel
        cv.p(px0 + 4, 94, C("white", 6))
        cv.p(px0 + 3, 97, C("green", 5))
        cv.p(px0 + 5, 99, C("white", 6))
        # Lower pod base & status LEDs (y=102..104)
        cv.rect(px0, 102, px0 + 7, 104, C("coolwhite", 4))
        cv.hline(px0 + 1, px0 + 6, 102, C("white", 6))
        cv.p(px0 + 2, 103, C("green", 5))
        cv.p(px0 + 5, 103, C("red", 4))

    return cv


# ==============================================================================
# 3. hg-bld-raid-outpost-bunker.png (96x80, 6x5)
#    Forward Gate Raid Command Container Outpost (`전초기지`)
# ==============================================================================
def _draw_hazard_chevrons(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    period: int = 6,
) -> None:
    """Fill [x0..x1, y0..y1] with crisp 45-degree yellow & kuro tactical chevrons."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            band = ((x + y) % period) < (period // 2)
            if band:
                col = C("yellow", 5 if y == y0 else 4)
            else:
                col = C("kuro", 1 if y == y0 else 0)
            cv.p(x, y, col)


def _draw_sandbag_pile(cv: Canvas, x0: int, x1: int, y_top: int = 65) -> None:
    """Draw 3 staggered courses of sculpted 3/4 tactical sandbags (y=y_top..78)."""
    # Course specs: (y0, y1, bag_w, stagger)
    courses = [
        (y_top, y_top + 3, 8, 3),
        (y_top + 4, y_top + 8, 9, 0),
        (y_top + 9, y_top + 13, 9, 4),
    ]
    for c_idx, (cy0, cy1, bw, stag) in enumerate(courses):
        # Taper top course slightly inward at outer ends for organic mound silhouette
        cx_start = x0 + (2 if c_idx == 0 else 0)
        cx_end = x1 - (2 if c_idx == 0 else 0)
        for y in range(cy0, cy1 + 1):
            dy = y - cy0
            h_bag = cy1 - cy0
            for x in range(cx_start, cx_end + 1):
                rel = (x - cx_start + stag) % bw
                on_seam_v = rel in (0, bw - 1)
                on_outer = x in (cx_start, cx_end)
                if dy == 0:
                    if on_seam_v or on_outer:
                        col = C("soil", 1)
                    else:
                        col = C("straw", 5 if rel in (2, 3, 4) else 4)
                elif dy == h_bag:
                    col = C("soil", 0)
                elif on_outer or rel == 0:
                    col = C("soil", 0 if dy > 1 else 1)
                elif rel == bw - 1:
                    # Tied sandbag neck cinch!
                    col = C("earth", 1 if dy == h_bag // 2 else 0)
                else:
                    n = _hnoise(x, y, 211 + c_idx)
                    if dy == 1 and rel < bw - 2:
                        col = C("straw", 4 if n < 170 else 3)
                    elif dy == h_bag - 1:
                        col = C("earth", 1)
                    else:
                        col = C("straw", 3) if n < 140 else C("earth", 3)
                cv.p(x, y, col)


def build_raid_outpost_bunker() -> Canvas:
    cv = Canvas(96, 80)

    # --- A. 3/4 Rooftop Steel Grating Deck & Guardrails (y=7..25) ---
    # ISO Container Corner Twist-Lock Castings at roof corners (x=2..7 & x=88..93, y=7..11)
    for cx0 in (2, 88):
        cv.box(cx0, 7, cx0 + 5, 11, C("steel", 0), C("yellow", 4))
        cv.hline(cx0 + 1, cx0 + 4, 8, C("yellow", 5))
        cv.rect(cx0 + 2, 9, cx0 + 3, 10, C("kuro", 0))  # ISO twist-lock slot

    # North & side tactical tubular steel guardrails + olive armor kickboard (y=7..11)
    cv.hline(8, 87, 7, C("steel", 0))
    cv.hline(8, 87, 8, C("steel", 5))
    for post_x in range(14, 86, 12):
        cv.vline(post_x, 7, 11, C("steel", 1))
        cv.vline(post_x + 1, 8, 10, C("steel", 4))
    cv.hline(5, 90, 9, C("moss", 3))
    cv.hline(5, 90, 10, C("moss", 1))
    cv.hline(5, 90, 11, C("steel", 0))

    # Side container roof rails (x=2..4 and x=91..93, y=12..21)
    for y in range(12, 22):
        cv.p(2, y, C("steel", 0))
        cv.p(3, y, C("moss", 4 if y % 4 != 0 else 2))
        cv.p(4, y, C("steel", 1))
        cv.p(91, y, C("steel", 1))
        cv.p(92, y, C("moss", 3 if y % 4 != 0 else 2))
        cv.p(93, y, C("steel", 0))

    # Recessed 3/4 Diamond-Mesh Steel Grating Deck (x=5..90, y=11..21)
    for y in range(11, 22):
        for x in range(5, 91):
            in_shadow = (y in (11, 12)) or (x in (5, 6))
            if (x - 5) % 16 == 0:
                # Transverse structural steel deck beam
                col = C("steel", 2 if in_shadow else 4)
            elif (x + y) % 2 == 0:
                col = C("steel", 1 if in_shadow else 3)
            else:
                col = C("kuro", 0 if in_shadow else 1)
            cv.p(x, y, col)

    # 1) Left Parabolic Tactical Satellite Dish (x=8..23, y=1..16)
    cv.rect(11, 15, 22, 16, C("kuro", 0))  # tripod shadow on grating
    # Bolted steel tripod legs (y=12..15)
    cv.line(15, 11, 12, 15, C("steel", 3))
    cv.line(16, 11, 19, 15, C("steel", 2))
    cv.vline(15, 11, 15, C("steel", 5))
    # Concave 3/4 oval dish reflector (center x=15, y=6, rx=6, ry=5)
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            dist_sq = dx * dx * 2 + dy * dy * 3
            if dist_sq <= 74:
                px, py = 15 + dx, 6 + dy
                if dist_sq >= 54:
                    dc = C("navy", 1) if dy > 0 else C("steel", 2)
                elif dx + dy < -2:
                    dc = C("white", 6)
                elif dx + dy < 2:
                    dc = C("coolwhite", 4)
                else:
                    dc = C("steel", 4 if dy < 2 else 3)
                cv.p(px, py, dc)
    # Diagonal LNB feedhorn arm & glowing cyan Gate-link transceiver tip!
    cv.line(15, 6, 20, 3, C("steel", 5))
    cv.rect(20, 2, 21, 3, C("teal", 5))
    cv.p(21, 2, C("white", 6))

    # 2) Center-Left Gate-Mana Resonance Mast & Warning Beacon (x=29..39, y=0..16)
    cv.rect(32, 15, 37, 16, C("kuro", 0))
    cv.box(32, 13, 36, 15, C("steel", 0), C("steel", 3))
    cv.vline(34, 2, 13, C("steel", 5))
    cv.vline(35, 3, 13, C("steel", 2))
    # Crossbar dipole sensor arms (y=5 and y=9)
    cv.hline(29, 39, 5, C("steel", 4))
    cv.p(29, 4, C("teal", 5))
    cv.p(39, 4, C("yellow", 5))
    cv.hline(31, 37, 9, C("steel", 4))
    # Top glowing orange-red Gate-wave strobe beacon (y=0..2)
    cv.rect(33, 0, 35, 1, C("orange", 5))
    cv.p(34, 0, C("white", 6))
    cv.hline(33, 35, 2, C("red", 4))

    # 3) Center-Right Twin Armored Tactical Floodlight Rig (x=49..65, y=3..16)
    cv.rect(52, 15, 63, 16, C("kuro", 0))
    cv.box(55, 13, 59, 15, C("steel", 0), C("steel", 3))
    cv.vline(57, 8, 13, C("steel", 4))
    cv.hline(51, 63, 8, C("steel", 3))
    # Left floodlight housing (x=49..56, y=3..7) & Right floodlight housing (x=58..65, y=3..7)
    for lx0 in (49, 58):
        cv.box(lx0, 3, lx0 + 7, 7, C("steel", 0), C("steel", 2))
        cv.hline(lx0 + 1, lx0 + 6, 4, C("yellow", 5))
        cv.hline(lx0 + 2, lx0 + 5, 5, C("white", 6))
        cv.hline(lx0 + 1, lx0 + 6, 6, C("yellow", 4))

    # 4) Right Armored Olive Diesel Mana-Generator & Vertical Exhaust Stack (x=70..89, y=2..19)
    cv.rect(71, 18, 90, 19, C("kuro", 0))
    # 3/4 Generator olive-drab armored canopy (x=70..83, y=9..18)
    cv.box(70, 9, 83, 11, C("moss", 0), C("moss", 4))
    cv.hline(71, 82, 10, C("moss", 5))
    cv.box(70, 11, 83, 18, C("moss", 0), C("moss", 2))
    # Louver grilles & hazard lightning sticker on generator front
    for ly in (13, 15, 16):
        cv.hline(72, 77, ly, C("moss", 0))
    cv.rect(79, 13, 81, 15, C("yellow", 4))
    cv.p(80, 14, C("red", 4))
    # Vertical perforated muffler & exhaust stack (x=84..88, y=2..18)
    cv.hline(85, 87, 2, C("steel", 5))  # angled rain cap
    cv.p(84, 3, C("steel", 4))
    for ey in range(4, 18):
        cv.p(84, ey, C("steel", 0))
        cv.p(85, ey, C("steel", 5 if ey % 2 else 3))
        cv.p(86, ey, C("steel", 3 if ey % 2 else 1))
        cv.p(87, ey, C("steel", 0))
    cv.hline(83, 85, 13, C("steel", 4))  # exhaust manifold bracket

    # Heavy Structural Roof I-Beam Overhang + Hazard Chevron Band (x=1..94, y=22..25)
    cv.hline(1, 94, 22, C("steel", 0))
    cv.hline(2, 93, 23, C("steel", 5))
    _draw_hazard_chevrons(cv, 8, 24, 87, 25, period=6)
    # Yellow ISO twist-lock corner blocks on roof beam ends (x=2..7 & x=88..93, y=23..25)
    for cx0 in (2, 88):
        cv.box(cx0, 22, cx0 + 5, 25, C("steel", 0), C("yellow", 4))
        cv.p(cx0 + 2, 24, C("kuro", 0))
        cv.p(cx0 + 3, 24, C("kuro", 0))
    cv.p(1, 23, C("steel", 0))
    cv.p(94, 23, C("steel", 0))
    cv.p(1, 24, C("steel", 0))
    cv.p(94, 24, C("steel", 0))
    cv.p(1, 25, C("steel", 0))
    cv.p(94, 25, C("steel", 0))

    # --- B. Bolted 15px Tactical Fascia Signboard `전초기지` (y=26..40) ---
    # Olive corrugated container shoulders on far left (x=2..5) & far right (x=90..93)
    for y in range(26, 41):
        cv.p(2, y, C("moss", 0))
        cv.p(3, y, C("moss", 3))
        cv.p(4, y, C("moss", 2))
        cv.p(5, y, C("steel", 0))
        cv.p(90, y, C("steel", 0))
        cv.p(91, y, C("moss", 3))
        cv.p(92, y, C("moss", 1))
        cv.p(93, y, C("moss", 0))
    # Wall-mounted amber rotating raid-alert sirens on left & right shoulders (y=31..35)
    for sx in (3, 91):
        cv.rect(sx, 31, sx + 1, 33, C("orange", 5))
        cv.p(sx, 32, C("white", 6))
        cv.hline(sx, sx + 1, 34, C("steel", 2))

    # Armored Tactical Signboard Casing (x=5..90, y=26..40, 15px tall!)
    cv.rect(7, 27, 88, 39, C("navy", 0))
    cv.vline(5, 26, 40, C("steel", 0))
    cv.vline(90, 26, 40, C("steel", 0))
    cv.hline(6, 89, 26, C("yellow", 4))
    cv.vline(6, 26, 40, C("yellow", 4))
    cv.hline(6, 89, 40, C("yellow", 2))
    cv.vline(89, 27, 40, C("yellow", 2))
    # Tactical dark command slate background (x=7..88, y=27..39, 1px dark padding at y=27 & y=39)
    for y in range(27, 40):
        for x in range(7, 89):
            if y in (27, 39):
                col = C("navy", 0)
            elif (x + y) % 7 == 0:
                col = C("kuro", 1)
            else:
                col = C("navy", 0)
            cv.p(x, y, col)

    # Left Tactical Gate-Radar Crosshair Emblem (x=9..21, y=28..38)
    rcx, rcy = 15, 33
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = abs(dx) + abs(dy)
            if d in (5, 6) and abs(dx) <= 4 and abs(dy) <= 4:
                cv.p(rcx + dx, rcy + dy, C("teal", 4))
            elif d <= 4 and (dx == 0 or dy == 0):
                cv.p(rcx + dx, rcy + dy, C("teal", 5))
    # Glowing red/gold Gate target lock pip at radar center
    cv.rect(rcx - 1, rcy - 1, rcx + 1, rcy + 1, C("yellow", 5))
    cv.p(rcx, rcy, C("red", 4))

    # Crisp 9x10 Hangul: 전 초 기 지 (x=26..70, y=28..37, 1px drop shadow at y=29..38, 1px pad y=27 & y=39)
    outpost_glyphs = [
        (26, GLYPH_JEON),
        (38, GLYPH_CHO),
        (50, GLYPH_GI),
        (62, GLYPH_JI),
    ]
    for gx, g_rows in outpost_glyphs:
        cv.glyph9x10(
            gx,
            28,
            g_rows,
            fg=C("white", 6),
            top_gleam=None,
            shadow=C("orange", 2),
        )

    # Right Sector Readout Box (`01` stencil + DEFCON status bars, x=74..87, y=29..37)
    cv.box(74, 29, 87, 37, C("steel", 2), C("kuro", 0))
    # Crisp micro "01" stencil on x=76..81, y=31..35
    cv.box(76, 31, 78, 35, C("yellow", 5))
    cv.vline(80, 31, 35, C("yellow", 5))
    cv.p(79, 32, C("yellow", 4))
    # Status bars on x=83..85
    cv.hline(83, 85, 31, C("green", 5))
    cv.hline(83, 85, 33, C("teal", 5))
    cv.hline(83, 85, 35, C("orange", 4))

    # --- C. 1F Modular Ribbed Olive/Navy Container Wall, Windows, Doors & Sandbags (y=41..79) ---
    # Structural horizontal steel mid-girders (y=41)
    cv.hline(2, 93, 41, C("steel", 0))

    # Corrugated container wall background (y=42..75):
    #   Left pod (x=2..30) & Right pod (x=65..93): Olive-drab armored container (`moss` / `midori`)
    #   Center bay (x=31..64): Heavy Navy-gunmetal command core (`navy` / `steel`)
    for y in range(42, 76):
        for x in range(2, 94):
            if x in (2, 93):
                cv.p(x, y, C("steel", 0))
                continue
            # Vertical structural H-columns framing the centered bunker bay (x=30..31, x=64..65)
            if x in (30, 31, 64, 65):
                is_bolt = ((y - 44) % 6 == 0)
                if x in (30, 65):
                    cv.p(x, y, C("steel", 0))
                else:
                    cv.p(x, y, C("yellow", 4) if is_bolt else C("steel", 4))
                continue
            # Corrugated vertical steel container ribs (3px pitch: hi, mid, flute shadow)
            rib_phase = (x - 3) % 3
            if 32 <= x <= 63:
                ramp = "navy"
                idx = 3 if rib_phase == 0 else (2 if rib_phase == 1 else 0)
            else:
                ramp = "moss"
                idx = 3 if rib_phase == 0 else (2 if rib_phase == 1 else 0)
            if y == 42:
                idx = max(0, idx - 1)
            cv.p(x, y, C(ramp, idx))

    # Grounded Reinforced Concrete Bunker Pad along base (x=1..94, y=76..79)
    cv.hline(1, 94, 76, C("steel", 0))
    cv.hline(2, 93, 77, C("pavement", 3))
    cv.hline(2, 93, 78, C("pavement", 2))
    cv.hline(1, 94, 79, C("pavement", 0))
    for sy in (77, 78):
        cv.p(1, sy, C("pavement", 0))
        cv.p(94, sy, C("pavement", 0))

    # 1) LEFT 1F ARMORED COMMAND RADAR WINDOW (x=6..28, y=45..62)
    # Angled steel blast visor hood (y=44..46)
    cv.hline(5, 29, 44, C("steel", 0))
    cv.hline(6, 28, 45, C("steel", 5))
    cv.bevel_box(
        6,
        46,
        28,
        62,
        outer=C("steel", 0),
        hi_tl=C("steel", 4),
        sh_br=C("steel", 1),
        fill=C("glass", 0),
    )
    # Corner armor bolts
    for bx, by in [(7, 47), (27, 47), (7, 61), (27, 61)]:
        cv.p(bx, by, C("steel", 6))

    # Glowing Cyan Tactical Gate-Radar Screen & Operator Console inside window (x=9..25, y=49..59)
    cv.rect(9, 49, 25, 59, C("glass", 1))
    # Tactical grid lines & glowing Gate rift waveform
    for gx in range(11, 25, 4):
        cv.vline(gx, 49, 58, C("glass", 2))
    cv.hline(9, 25, 54, C("teal", 3))
    # Glowing red/orange Gate dimensional rift icon + cyan sweep on monitor (x=12..18, y=51..56)
    cv.box(11, 50, 19, 57, C("teal", 4), C("navy", 1))
    cv.rect(14, 52, 16, 55, C("red", 4))
    cv.p(15, 53, C("yellow", 5))
    # Right side vertical telemetry bars
    for ty, tc in [(51, "green"), (53, "teal"), (55, "yellow"), (57, "orange")]:
        cv.hline(21, 24, ty, C(tc, 4))
    cv.line(9, 52, 12, 49, C("glass", 5))

    # 2) CENTERED HEAVY BLAST DOUBLE DOORS (`dx = 2..3` -> x=32..63, y=42..79)
    # Heavy bunker portal frame (x=32..63, y=42..75)
    cv.box(32, 42, 63, 75, C("steel", 0), C("steel", 2))
    # Top Hazard Chevron Blast Lintel (x=33..62, y=43..45)
    _draw_hazard_chevrons(cv, 33, 43, 62, 45, period=6)
    cv.hline(33, 62, 46, C("steel", 0))

    # Left Armored Blast Leaf (x=35..47) & Right Armored Blast Leaf (x=48..60), y=47..74
    for lx0, lx1 in [(35, 47), (48, 60)]:
        cv.bevel_box(
            lx0,
            47,
            lx1,
            74,
            outer=C("steel", 0),
            hi_tl=C("steel", 5),
            sh_br=C("steel", 1),
            fill=C("steel", 3),
        )
        # Inner navy-gunmetal recessed armor plate (y=56..72)
        cv.box(lx0 + 2, 56, lx1 - 2, 72, C("steel", 1), C("navy", 2))
        # Upper narrow armored viewport slit (x=lx0+3..lx1-3, y=50..54)
        cv.box(lx0 + 3, 50, lx1 - 3, 54, C("steel", 0), C("glass", 3))
        cv.hline(lx0 + 4, lx1 - 4, 51, C("teal", 5))
        cv.p(lx0 + 5, 51, C("white", 6))

    # Iconic Yellow Circular Dogging Wheel-Lock on Left Blast Door (center x=41, y=63)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = abs(dx) + abs(dy)
            if d in (3, 4) and abs(dx) <= 3 and abs(dy) <= 3:
                cv.p(41 + dx, 63 + dy, C("yellow", 5 if dy <= 0 else 3))
            elif dx == 0 or dy == 0:
                cv.p(41 + dx, 63 + dy, C("yellow", 4))
    cv.p(41, 63, C("steel", 0))

    # Heavy Vertical Hydraulic Locking Bar & Latches on Right Blast Door (x=50..52, y=57..71)
    cv.vline(51, 57, 71, C("steel", 5))
    cv.hline(49, 53, 60, C("yellow", 4))
    cv.hline(49, 53, 67, C("yellow", 4))

    # Biometric Security Keycard Pad on Right Door Pier (x=61..62, y=56..61)
    cv.rect(61, 56, 62, 61, C("kuro", 0))
    cv.p(61, 57, C("green", 5))
    cv.p(62, 59, C("teal", 5))

    # Heavy Diamond-Plate Steel Threshold Ramp flush to y=79 (x=32..63, y=75..79)
    cv.hline(32, 63, 75, C("yellow", 4))
    for x in range(33, 63, 2):
        cv.p(x, 75, C("kuro", 0))
    for y in range(76, 79):
        for x in range(32, 64):
            if x in (32, 63):
                cv.p(x, y, C("steel", 0))
            else:
                tread = ((x + y) % 3 == 0)
                cv.p(x, y, C("steel", 5 if tread else 3))
    cv.hline(32, 63, 79, C("pavement", 0))

    # 3) RIGHT 1F TACTICAL HOLO-BRIEFING & ARMORY WINDOW (x=67..89, y=45..62)
    cv.hline(66, 90, 44, C("steel", 0))
    cv.hline(67, 89, 45, C("steel", 5))
    cv.bevel_box(
        67,
        46,
        89,
        62,
        outer=C("steel", 0),
        hi_tl=C("steel", 4),
        sh_br=C("steel", 1),
        fill=C("navy", 0),
    )
    for bx, by in [(68, 47), (88, 47), (68, 61), (88, 61)]:
        cv.p(bx, by, C("steel", 6))

    # Inside right window: Glowing 3D Cyan Gate-Spire Hologram Table (x=70..81, y=50..59)
    cv.hline(70, 81, 58, C("steel", 4))
    cv.rect(71, 59, 80, 59, C("steel", 2))
    cv.hline(71, 80, 57, C("teal", 5))  # holo-projector surface
    # 3D wireframe hologram spire rising from table (y=51..56)
    cv.vline(75, 51, 56, C("white", 6))
    cv.vline(76, 52, 56, C("teal", 5))
    cv.hline(73, 78, 55, C("teal", 4))
    cv.hline(72, 79, 56, C("glass", 5))
    cv.p(75, 50, C("red", 4))  # boss marker at spire apex
    # Vertical Mana-Carbine Rack on right back wall (x=83..86, y=50..59)
    for rx in (83, 85):
        cv.vline(rx, 50, 58, C("steel", 4))
        cv.p(rx, 53, C("teal", 5))

    # 4) SCULPTED SANDBAG BARRICADES flanking the centered blast doors (y=65..78)
    _draw_sandbag_pile(cv, x0=2, x1=29, y_top=65)
    _draw_sandbag_pile(cv, x0=66, x1=93, y_top=65)

    return cv


# ==============================================================================
# Batch Entry Point & Strict Palette/Alpha Verification
# ==============================================================================
BUILDERS = [
    ("hg-bld-artifact-armory-shop.png", build_artifact_armory_shop),
    ("hg-bld-awakening-clinic.png", build_awakening_clinic),
    ("hg-bld-raid-outpost-bunker.png", build_raid_outpost_bunker),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G14 Gold Standard Hunter-Gate Buildings B (3 PNGs)")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination folder for 1x PNGs (default: _stage_g14)",
    )
    args = parser.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for filename, fn in BUILDERS:
        cv = fn()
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
        if rep.errors:
            for err in rep.errors:
                print(f"   ERROR: {err}", file=sys.stderr)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
