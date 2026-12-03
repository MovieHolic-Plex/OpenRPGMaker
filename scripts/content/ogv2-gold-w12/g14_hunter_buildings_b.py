#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G14) — Hunter-Gate Commercial & Tactical Buildings B + Sign Overlays.

Generates 3 Gold Standard 3/4 pixel-art buildings with 100% language-universal pictogram
fascia emblems (`signSlot`-aligned, zero red medical cross) PLUS 3 modular Korean signboard
overlay plates (`hg-sign-ko-*.png`), strictly locked to `palettes/hunter-gate.json`:
  1. hg-bld-artifact-armory-shop.png (96x96,  6x6, signSlot 4x1 @ dx=1,dy=3) + hg-sign-ko-artifact-shop.png    (64x16, 아티팩트상점)
  2. hg-bld-awakening-clinic.png     (96x112, 6x7, signSlot 4x1 @ dx=1,dy=4) + hg-sign-ko-awakening-clinic.png (64x16, 각성치유센터)
  3. hg-bld-raid-outpost-bunker.png  (96x80,  6x5, signSlot 4x1 @ dx=1,dy=2) + hg-sign-ko-raid-outpost.png     (64x16, 전초기지)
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

    def glyph(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        top_gleam: Color | None = None,
        shadow: Color | None = None,
    ) -> int:
        assert len(rows) == 10, f"Expected 10 rows, got {len(rows)}"
        w_g = len(rows[0])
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
        return w_g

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
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Crisp Hangul Overlay Glyphs (아티팩트상점 · 각성치유센터 · 전초기지)
# ==============================================================================
# 1. "아 티 팩 트 상 점" (8w x 10h each -> 6*8 + 5*2 = 58px inside 64x16 plate)
GLYPH8_A = [
    ".....##.",
    ".##..##.",
    "#..#.##.",
    "#..#.###",
    "#..#.##.",
    "#..#.##.",
    ".##..##.",
    ".....##.",
    ".....##.",
    ".....##.",
]

GLYPH8_TI = [
    "......##",
    "#####.##",
    "#.....##",
    "#.....##",
    "####..##",
    "#.....##",
    "#.....##",
    "#####.##",
    "......##",
    "......##",
]

GLYPH8_PAEK = [
    "####.#.#",
    ".##..#.#",
    ".##..###",
    ".##..#.#",
    "####.#.#",
    ".....#.#",
    "........",
    ".######.",
    ".....##.",
    ".....##.",
]

GLYPH8_TEU = [
    "........",
    ".######.",
    ".##.....",
    ".#####..",
    ".##.....",
    ".######.",
    "........",
    "........",
    "........",
    "########",
]

GLYPH8_SANG = [
    ".#...##.",
    ".#...##.",
    "#.#..###",
    "#..#.##.",
    "#..#.##.",
    ".....##.",
    "..####..",
    ".#....#.",
    ".#....#.",
    "..####..",
]

GLYPH8_JEOM = [
    "####..##",
    ".##...##",
    ".##..###",
    "#..#..##",
    "#..#..##",
    "......##",
    ".######.",
    ".#....#.",
    ".#....#.",
    ".######.",
]

# 2. "각 성 치 유 센 터" (7w/8w x 10h + Emerald Cross inside 64x16 plate)
GLYPH7_GAK = [
    "####.#.",
    "...#.#.",
    "..#..##",
    ".#...#.",
    "#....#.",
    ".....#.",
    ".#####.",
    ".....#.",
    ".....#.",
    ".....#.",
]

GLYPH7_SEONG = [
    ".#....#",
    ".#....#",
    "#.#.###",
    "#.#...#",
    "#.#...#",
    "......#",
    "..###..",
    ".#...#.",
    ".#...#.",
    "..###..",
]

GLYPH7_CHI = [
    ".###..#",
    "..#...#",
    "#####.#",
    "..#...#",
    ".#.#..#",
    "#...#.#",
    "#...#.#",
    "#...#.#",
    "......#",
    "......#",
]

GLYPH7_YU = [
    "..###..",
    ".#...#.",
    ".#...#.",
    "..###..",
    ".......",
    "#######",
    "..#.#..",
    "..#.#..",
    "..#.#..",
    "..#.#..",
]

GLYPH8_SEN = [
    ".#...#.#",
    ".#...#.#",
    "#.#.##.#",
    "#.#..#.#",
    "#.#..#.#",
    ".....#.#",
    ".#......",
    ".#......",
    ".#......",
    ".######.",
]

GLYPH7_TEO = [
    "......#",
    "####..#",
    "#.....#",
    "#.....#",
    "###.###",
    "#.....#",
    "#.....#",
    "#.....#",
    "####..#",
    "......#",
]

# 3. "전 초 기 지" (9w x 10h each inside 64x16 plate)
GLYPH_JEON = [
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

GLYPH_CHO = [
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

GLYPH_GI = [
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

GLYPH_JI = [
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
# 1. hg-bld-artifact-armory-shop.png (96x96, 6x6, signSlot dx=1, dy=3, w=4, h=1)
#    Awakened Hunter Weapon & Potion Emporium (Universal Runed Greatsword & Kite-Shield Crest)
# ==============================================================================
def build_artifact_armory_shop() -> Canvas:
    cv = Canvas(96, 96)

    # --- A. 3/4 Recessed Roof Deck & Parapet (y=0..23) ---
    def slate_roof_floor(x: int, y: int, shade: int = 0) -> Color:
        joint = ((x - 5) % 14 == 0) or ((y - 8) % 5 == 0)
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
        top_y=3,
        south_y=19,
        pier_accent_ramp="orange",
    )
    # Dark soffit shadow line beneath south cornice
    cv.hline(2, 93, 23, C("brick", 0))

    # Rooftop Drain Grates along south interior corner
    for gx in (8, 84):
        cv.rect(gx, 17, gx + 3, 18, C("kuro", 0))
        cv.p(gx + 1, 17, C("steel", 3))
        cv.p(gx + 2, 18, C("steel", 3))

    # 1) Left Forged Mana-Furnace Exhaust Flue & Brass Collar (x=9..21, y=0..17)
    cv.rect(11, 16, 23, 17, C("asphalt", 0))
    cv.hline(13, 17, 0, C("steel", 0))
    cv.hline(11, 19, 1, C("steel", 5))
    cv.hline(12, 16, 1, C("steel", 6))
    cv.hline(10, 20, 2, C("steel", 3))
    cv.hline(11, 19, 3, C("steel", 0))
    flue_shades = [0, 3, 5, 6, 4, 3, 2, 1, 0]
    for y in range(4, 15):
        for dx, si in enumerate(flue_shades):
            x = 11 + dx
            if y in (7, 11) and 0 < dx < 8:
                yb = 5 if dx in (2, 3) else (4 if dx in (1, 4, 5) else 3)
                cv.p(x, y, C("orange", yb))
            else:
                cv.p(x, y, C("steel", si))
    cv.box(10, 15, 20, 17, C("steel", 0), C("steel", 3))
    cv.hline(11, 19, 15, C("steel", 5))

    # 2) Center 3/4 Armored Rune-Forge Skylight (x=26..59, y=7..17)
    cv.rect(28, 17, 61, 18, C("asphalt", 0))
    cv.box(26, 9, 59, 17, C("steel", 0), C("steel", 2))
    cv.hline(27, 58, 16, C("orange", 4))
    cv.box(27, 7, 58, 15, C("steel", 0), C("steel", 4))
    cv.hline(28, 57, 8, C("orange", 5))
    for bay_idx, (bx0, bx1) in enumerate([(29, 36), (39, 46), (49, 56)]):
        cv.box(bx0 - 1, 8, bx1 + 1, 14, C("steel", 1))
        for py in range(9, 14):
            for px in range(bx0, bx1 + 1):
                diag = (px - bx0) + (py - 9)
                if diag in (3, 4):
                    col = C("glass", 6)
                elif diag == 5:
                    col = C("teal", 5)
                elif py <= 10:
                    col = C("glass", 3)
                elif py <= 12:
                    col = C("teal", 3 if (px + bay_idx) % 2 == 0 else 4)
                else:
                    col = C("glass", 2)
                cv.p(px, py, col)
        cv.hline(bx0, bx1, 11, C("orange", 4))

    # 3) Right Galvanized Ductwork & Twin-Fan Mana Scrubber Condenser (x=60..87, y=6..17)
    cv.rect(60, 15, 69, 16, C("asphalt", 0))
    cv.hline(60, 68, 10, C("steel", 0))
    cv.hline(60, 68, 11, C("steel", 6))
    cv.hline(60, 68, 12, C("steel", 4))
    cv.hline(60, 68, 13, C("steel", 2))
    cv.hline(60, 68, 14, C("steel", 0))
    cv.vline(64, 10, 14, C("steel", 1))

    cv.rect(70, 16, 89, 17, C("asphalt", 0))
    cv.box(68, 6, 87, 8, C("steel", 0), C("steel", 5))
    cv.hline(69, 86, 7, C("coolwhite", 5))
    cv.box(68, 8, 87, 16, C("steel", 0), C("steel", 3))
    cv.hline(69, 86, 9, C("steel", 5))
    for fcx in (73, 80):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                dist = abs(dx) + abs(dy)
                if dist == 3:
                    cv.p(fcx + dx, 12 + dy, C("steel", 1))
                elif dist <= 2:
                    blade = ((dx * dy) >= 0) and ((dx + dy) % 2 == 0)
                    cv.p(fcx + dx, 12 + dy, C("kuro", 2 if blade else 0))
        cv.p(fcx, 12, C("orange", 5))
    cv.vline(84, 9, 15, C("steel", 1))
    cv.p(85, 10, C("teal", 5))
    cv.p(85, 12, C("orange", 5))
    cv.hline(85, 86, 14, C("steel", 1))

    # --- B. 2nd-Floor Dark Brick Wall & Gunmetal Pilasters (y=24..47) ---
    for y in range(24, 48):
        course = (y - 24) // 3
        mortar_h = ((y - 24) % 3 == 0)
        stag = 3 if (course % 2 == 1) else 0
        for x in range(2, 94):
            if x in (2, 93):
                cv.p(x, y, C("steel", 0))
                continue
            if 3 <= x <= 6:
                pil_c = C("steel", 4 if x == 3 else (3 if x in (4, 5) else 1))
                if x == 4 and (y - 26) % 6 == 0:
                    pil_c = C("orange", 4)
                cv.p(x, y, pil_c)
                continue
            if 89 <= x <= 92:
                pil_c = C("steel", 3 if x == 89 else (2 if x in (90, 91) else 1))
                if x == 90 and (y - 26) % 6 == 0:
                    pil_c = C("orange", 3)
                cv.p(x, y, pil_c)
                continue
            if y == 24:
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

    # Decorative intermediate steel & brass floor-band molding (y=46..47)
    cv.hline(2, 93, 46, C("steel", 4))
    cv.hline(2, 93, 47, C("steel", 1))
    cv.p(2, 46, C("steel", 0))
    cv.p(93, 46, C("steel", 0))

    # Three 2F Arched/Beveled Guild Showroom Windows (y=25..45):
    for bay, (wx0, wx1) in enumerate([(11, 32), (37, 58), (63, 84)]):
        cv.hline(wx0 - 1, wx1 + 1, 25, C("steel", 0))
        cv.hline(wx0, wx1, 26, C("stone", 5))
        mid_x = (wx0 + wx1) // 2
        cv.hline(mid_x - 1, mid_x + 1, 25, C("orange", 4))
        cv.hline(mid_x - 1, mid_x + 1, 26, C("orange", 5))

        cv.box(wx0, 27, wx1, 43, C("steel", 0), C("steel", 2))
        cv.box(wx0 + 1, 28, wx1 - 1, 42, C("yellow", 2))

        for py in range(29, 42):
            for px in range(wx0 + 2, wx1 - 2 + 1):
                if py <= 32:
                    bg = C("cream", 5 if (px + py) % 5 == 0 else 4)
                elif py <= 37:
                    bg = C("cedar", 4 if py < 35 else 3)
                else:
                    bg = C("wood", 3 if py < 40 else 2)
                if (px - wx0) + (py - 29) in (3, 4) and py <= 34:
                    bg = C("cream", 6)
                cv.p(px, py, bg)

        if bay == 0:
            cv.rect(wx0 + 4, 30, wx0 + 9, 39, C("navy", 2))
            cv.hline(wx0 + 4, wx0 + 9, 30, C("orange", 5))
            cv.p(wx0 + 6, 40, C("navy", 2))
            cv.p(wx0 + 7, 40, C("navy", 2))
            cv.rect(wx0 + 6, 33, wx0 + 7, 36, C("orange", 5))
            cv.vline(wx0 + 15, 30, 41, C("wood", 1))
            cv.rect(wx0 + 14, 30, wx0 + 17, 33, C("steel", 5))
            cv.p(wx0 + 16, 31, C("teal", 5))
            cv.vline(wx0 + 18, 32, 41, C("steel", 5))
            cv.hline(wx0 + 17, wx0 + 19, 36, C("orange", 5))
        elif bay == 1:
            cv.vline(mid_x, 29, 31, C("steel", 1))
            cv.hline(mid_x - 3, mid_x + 3, 32, C("orange", 5))
            for lx in (mid_x - 3, mid_x, mid_x + 3):
                cv.p(lx, 31, C("white", 6))
            cv.rect(mid_x - 4, 38, mid_x + 4, 41, C("steel", 1))
            cv.hline(mid_x - 5, mid_x + 5, 37, C("steel", 4))
            cv.rect(mid_x - 1, 34, mid_x + 1, 36, C("teal", 5))
            cv.p(mid_x, 35, C("white", 6))
        else:
            for sy in (34, 39):
                cv.hline(wx0 + 3, wx1 - 3, sy, C("darkwood", 1))
            for fx, col_r in [(wx0 + 4, "red"), (wx0 + 8, "teal"), (wx0 + 13, "orange"), (wx0 + 17, "green")]:
                cv.rect(fx, 31, fx + 1, 33, C(col_r, 4))
                cv.p(fx, 31, C("white", 6))
            for fx, col_r in [(wx0 + 5, "blue"), (wx0 + 9, "pink"), (wx0 + 14, "teal"), (wx0 + 17, "orange")]:
                cv.rect(fx, 36, fx + 1, 38, C(col_r, 4))
                cv.p(fx, 36, C("white", 6))

        cv.vline(mid_x, 28, 42, C("steel", 0))
        cv.vline(mid_x + 1, 28, 42, C("steel", 3))
        cv.hline(wx0 + 1, wx1 - 1, 33, C("steel", 0))

        cv.hline(wx0 - 1, wx1 + 1, 44, C("stone", 5))
        cv.hline(wx0 - 1, wx1 + 1, 45, C("brick", 0))

    # --- C. 15px Fascia Signboard (y=48..62 + shadow y=63 -> exact dy=3! signSlot dx=1,w=4 -> x=16..79) ---
    #     100% Language-Universal Pictogram: Glowing Runed Greatsword & Kite-Shield Emblem
    cv.rect(4, 49, 91, 61, C("kuro", 0))
    cv.vline(2, 48, 62, C("steel", 0))
    cv.vline(93, 48, 62, C("steel", 0))
    cv.hline(3, 92, 48, C("yellow", 5))
    cv.vline(3, 48, 62, C("yellow", 5))
    cv.hline(3, 92, 62, C("yellow", 2))
    cv.vline(92, 49, 62, C("yellow", 2))
    cv.box(4, 49, 91, 61, C("orange", 4))
    cv.hline(2, 93, 63, C("kuro", 0))

    for y in range(50, 61):
        for x in range(5, 91):
            if y <= 55:
                col = C("navy", 0) if (x + y) % 5 != 0 else C("kuro", 1)
            else:
                col = C("kuro", 0)
            cv.p(x, y, col)

    # Subtle stiles demarcating signSlot (x=16..79) + Flanking Mana-Crystal Rosettes on x=6..13 & x=82..89
    for sx_div in (15, 80):
        cv.vline(sx_div, 49, 61, C("orange", 3))
    crystal_stud = [
        "..#..",
        ".###.",
        "#####",
        ".###.",
        "..#..",
    ]
    for cx_s in (7, 84):
        for dy_s, r_s in enumerate(crystal_stud):
            for dx_s, ch_s in enumerate(r_s):
                if ch_s == "#":
                    if dx_s in (0, 4) or dy_s in (0, 4):
                        sc = C("orange", 4)
                    elif dx_s <= 2 and dy_s <= 2:
                        sc = C("white", 6)
                    else:
                        sc = C("teal", 5)
                    cv.p(cx_s + dx_s, 53 + dy_s, sc)

    # CENTERED PICTOGRAM EMBLEM INSIDE signSlot (x=16..79, y=50..60, cx=47..48):
    # Glowing Runed Greatsword & Kite-Shield Emblem!
    armory_crest = [
        "............WW............",
        "..WW.......GWWC.......WW..",
        "..SWW.....OOOOOO.....WWS..",
        "...SWW...OBBBBBBO...WWS...",
        "....SWW..OBBWWBBO..WWS....",
        ".....GGW.OBWTTWBO.WGG.....",
        "...OOOOOOOBWTTWBOOOOOOO...",
        ".....OO..OBBWWBBO..OO.....",
        "....OO....OBBBBO....OO....",
        "...cO......OOOO......Oc...",
        "............OO............",
    ]
    cv.sprite_map(
        35,
        50,
        armory_crest,
        {
            "W": C("white", 6),
            "G": C("glass", 6),
            "S": C("steel", 5),
            "T": C("teal", 5),
            "B": C("blue", 3),
            "O": C("orange", 5),
            "c": C("cha", 7),
        },
    )
    # Flanking golden weapon-rack filigree bars inside signSlot (x=21..32 and x=63..74)
    for fx0, fx1 in [(21, 32), (63, 74)]:
        cv.hline(fx0, fx1, 54, C("orange", 5))
        cv.hline(fx0 + 2, fx1 - 2, 56, C("teal", 4))
        cv.p((fx0 + fx1) // 2, 55, C("white", 6))

    # --- D. Crimson & Gunmetal Striped 3/4 Awning (x=1..94, y=64..70) ---
    for y in range(64, 71):
        for x in range(1, 95):
            if y == 64 and x in (1, 94):
                continue
            stripe = ((x - 1) // 5) % 2
            if y == 64:
                col = C("red", 1) if stripe == 0 else C("steel", 0)
            elif y in (65, 66, 67):
                if stripe == 0:
                    col = C("red", 4 if y <= 66 else 3)
                else:
                    col = C("steel", 4 if y <= 66 else 3)
            elif y == 68:
                col = C("red", 2) if stripe == 0 else C("steel", 2)
            elif y == 69:
                col = C("orange", 5 if (x % 2 == 0) else 3)
            else:
                if (x - 1) % 5 in (0, 4):
                    continue
                col = C("red", 1) if stripe == 0 else C("steel", 0)
            cv.p(x, y, col)

    # --- E. 1F Storefront Wall, Lit Display Showcases & Centered Entrance (y=70..95) ---
    for y in range(70, 93):
        for x in range(2, 94):
            if cv.get(x, y) == TRANSPARENT:
                if x in (2, 93):
                    cv.p(x, y, C("steel", 0))
                elif x in (3, 4, 91, 92):
                    cv.p(x, y, C("steel", 2 if x in (3, 91) else 1))
                else:
                    cv.p(x, y, C("kuro", 1 if y < 74 else 2))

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
        hi_tl=C("orange", 4),
        sh_br=C("yellow", 1),
        fill=C("navy", 0),
    )
    cv.hline(7, 28, 77, C("orange", 5))
    cv.hline(9, 26, 78, C("navy", 1))
    cv.hline(7, 28, 88, C("red", 3))
    cv.hline(7, 28, 89, C("darkwood", 2))

    # Showcase Item A (left): Vertical Glowing Cyan Rune-Greatsword (x=9..15, y=78..88)
    cv.p(12, 78, C("white", 6))
    for by in range(79, 85):
        cv.p(11, by, C("glass", 5))
        cv.p(12, by, C("white", 6) if by % 2 == 1 else C("teal", 5))
        cv.p(13, by, C("teal", 3))
    cv.hline(9, 15, 85, C("orange", 5))
    cv.p(9, 84, C("orange", 4))
    cv.p(15, 84, C("orange", 4))
    cv.vline(12, 86, 87, C("wood", 4))
    cv.p(12, 88, C("orange", 5))

    # Showcase Item B (right): Awakened Steel Cuirass & Gold-Cross Kite Shield (x=17..28, y=79..88)
    cv.hline(18, 22, 79, C("steel", 5))
    cv.rect(17, 80, 23, 84, C("steel", 3))
    cv.hline(18, 22, 80, C("steel", 6))
    cv.vline(20, 80, 85, C("orange", 4))
    cv.p(20, 82, C("teal", 5))
    cv.rect(18, 85, 22, 87, C("steel", 2))
    for sy in range(81, 88):
        w_sh = 3 if sy <= 85 else (2 if sy == 86 else 1)
        for sx in range(25 - w_sh + 1, 25 + w_sh):
            border = (sx in (25 - w_sh + 1, 25 + w_sh - 1)) or (sy in (81, 87))
            cv.p(sx, sy, C("orange", 4) if border else C("blue", 3))
    cv.vline(25, 82, 86, C("white", 6))
    cv.hline(24, 26, 84, C("white", 6))
    cv.line(7, 80, 9, 78, C("glass", 5))

    # 2) CENTERED ENTRANCE PORTAL (`dx = 2..3` -> x=32..63, y=74..95)
    for px0, px1 in [(32, 35), (60, 63)]:
        cv.box(px0, 74, px1, 93, C("steel", 0), C("steel", 2))
        cv.vline(px0 + 1, 75, 92, C("steel", 4))
        cv.hline(px0 + 1, px1 - 1, 77, C("orange", 4))
        cv.rect(px0 + 1, 78, px1 - 1, 81, C("teal", 5))
        cv.p(px0 + 1, 79, C("white", 6))
        cv.hline(px0 + 1, px1 - 1, 82, C("orange", 3))

    cv.box(36, 74, 59, 93, C("steel", 0), C("darkwood", 3))
    cv.box(37, 75, 58, 77, C("orange", 3), C("orange", 4))
    cv.hline(39, 56, 76, C("orange", 5))

    for lx0, lx1, h_x in [(37, 47, 45), (48, 58, 50)]:
        cv.box(lx0, 78, lx1, 92, C("darkwood", 0), C("wood", 3))
        cv.hline(lx0 + 1, lx1 - 1, 79, C("wood", 5))
        cv.box(lx0 + 2, 80, lx1 - 2, 86, C("orange", 3))
        for gy in range(81, 86):
            for gx in range(lx0 + 3, lx1 - 2):
                gcol = C("cha", 7 if gy <= 82 else 6) if (gx + gy) % 4 == 0 else C("orange", 4 if gy <= 83 else 3)
                if (gx - lx0) + (gy - 81) == 3:
                    gcol = C("white", 6)
                cv.p(gx, gy, gcol)
        cv.box(lx0 + 2, 88, lx1 - 2, 90, C("darkwood", 1), C("wood", 2))
        cv.hline(lx0 + 1, lx1 - 1, 91, C("orange", 4))
        cv.vline(h_x, 84, 88, C("orange", 5))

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
        hi_tl=C("orange", 4),
        sh_br=C("yellow", 1),
        fill=C("navy", 0),
    )
    cv.hline(67, 88, 77, C("orange", 5))
    cv.hline(67, 88, 83, C("cedar", 4))
    cv.hline(67, 88, 89, C("cedar", 3))

    potions_top = [
        (68, "red", "pink"),
        (73, "teal", "white"),
        (78, "orange", "white"),
        (83, "green", "teal"),
    ]
    for px0, body_r, hi_r in potions_top:
        cv.hline(px0 + 1, px0 + 2, 79, C("cedar", 5))
        cv.rect(px0, 80, px0 + 3, 82, C(body_r, 4))
        cv.p(px0 + 1, 80, C(hi_r, 5 if len(R[hi_r]) > 5 else 4))
        cv.vline(px0 + 3, 80, 82, C(body_r, 2))

    cv.hline(70, 71, 84, C("orange", 4))
    cv.rect(69, 85, 72, 88, C("glass", 5))
    cv.rect(70, 86, 71, 88, C("teal", 5))
    cv.p(69, 86, C("white", 6))
    cv.hline(77, 78, 84, C("orange", 4))
    cv.rect(76, 85, 79, 88, C("red", 4))
    cv.p(77, 86, C("pink", 5))
    cv.vline(79, 85, 88, C("red", 2))
    cv.hline(82, 87, 88, C("orange", 4))
    cv.rect(83, 85, 86, 87, C("pink", 3))
    cv.p(84, 85, C("pink", 5))
    cv.p(84, 86, C("white", 6))

    # Street-side Brass-Bound Guild Supply Crate at far right sidewalk (x=85..92, y=88..94)
    cv.box(85, 88, 92, 94, C("wood", 0), C("wood", 4))
    cv.hline(86, 91, 89, C("cedar", 5))
    cv.p(86, 89, C("orange", 4))
    cv.p(91, 89, C("orange", 4))
    cv.p(86, 93, C("orange", 3))
    cv.p(91, 93, C("orange", 3))
    cv.line(87, 90, 90, 93, C("wood", 2))

    return cv


def build_sign_ko_artifact_shop() -> Canvas:
    """Build 64x16 (4x1) Korean Signboard Overlay for Artifact Armory Shop (`아티팩트상점`)."""
    cv = Canvas(64, 16)
    # Seamless match to x=16..79, y=48..63 of hg-bld-artifact-armory-shop.png
    cv.rect(0, 0, 63, 14, C("kuro", 0))
    cv.hline(0, 63, 0, C("yellow", 5))
    cv.hline(0, 63, 14, C("yellow", 2))
    cv.box(0, 1, 63, 13, C("orange", 4))
    cv.hline(0, 63, 15, C("kuro", 0))

    for y in range(2, 13):
        for x in range(1, 63):
            if y <= 7:
                col = C("navy", 0) if (x + y) % 5 != 0 else C("kuro", 1)
            else:
                col = C("kuro", 0)
            cv.p(x, y, col)

    # Crisp 8x10 Hangul: "아 티 팩 트 상 점" (6 chars: x=3,13,23,33,43,53 -> ends at 60, shadow 61)
    shop_glyphs = [
        (3, GLYPH8_A),
        (13, GLYPH8_TI),
        (23, GLYPH8_PAEK),
        (33, GLYPH8_TEU),
        (43, GLYPH8_SANG),
        (53, GLYPH8_JEOM),
    ]
    for gx, g_rows in shop_glyphs:
        cv.glyph(gx, 2, g_rows, fg=C("white", 6), shadow=C("orange", 2))

    return cv


# ==============================================================================
# 2. hg-bld-awakening-clinic.png (96x112, 6x7, signSlot dx=1, dy=4, w=4, h=1)
#    Awakened Mana-Healing Medical Center (100% Emerald/Teal Medical Cross + ECG Wave, ZERO Red!)
# ==============================================================================
def build_awakening_clinic() -> Canvas:
    cv = Canvas(96, 112)

    # --- A. 3/4 Recessed Medical Rooftop (y=0..25) ---
    def clinic_roof_floor(x: int, y: int, shade: int = 0) -> Color:
        if (x - 5) % 14 == 0 or (y - 9) % 6 == 0:
            return C("coolwhite", max(0, 1 + shade))
        n = _hnoise(x, y, 109)
        idx = 3 if n < 155 else (4 if n < 220 else 2)
        idx = max(0, min(5, idx + shade))
        return C("coolwhite", idx)

    draw_wide_recessed_roof(
        cv,
        parapet_ramp="coolwhite",
        floor_fn=clinic_roof_floor,
        top_y=4,
        south_y=21,
        pier_accent_ramp="teal",
    )
    # Glowing mint-teal architectural band along south parapet cornice (y=23) & soffit (y=25)
    cv.hline(2, 93, 23, C("teal", 4))
    cv.hline(8, 87, 23, C("teal", 5))
    cv.hline(2, 93, 25, C("coolwhite", 0))

    # 1) Left Rooftop Elevator/Stair Penthouse (x=7..25, y=1..17)
    cv.rect(9, 16, 27, 18, C("coolwhite", 0))
    cv.box(6, 1, 26, 3, C("coolwhite", 0), C("white", 6))
    cv.hline(7, 25, 3, C("teal", 4))
    cv.box(7, 4, 25, 17, C("coolwhite", 0), C("coolwhite", 4))
    cv.hline(8, 24, 5, C("white", 6))
    for ly in (7, 9, 11, 13):
        cv.hline(9, 14, ly, C("coolwhite", 1))
        cv.hline(9, 14, ly + 1, C("white", 5))
    cv.box(17, 7, 23, 16, C("steel", 0), C("steel", 3))
    cv.rect(19, 9, 21, 11, C("glass", 4))
    cv.p(22, 13, C("teal", 5))

    # 2) Center Tilted Photovoltaic Solar Arrays (2 racks: x=29..45 & x=47..63, y=7..18)
    for sx0, sx1 in [(29, 45), (47, 63)]:
        cv.rect(sx0 + 1, 17, sx1 + 1, 18, C("coolwhite", 0))
        cv.vline(sx0 + 3, 15, 17, C("steel", 1))
        cv.vline(sx1 - 3, 15, 17, C("steel", 1))
        cv.box(sx0, 7, sx1, 16, C("steel", 0), C("coolwhite", 5))
        for py in range(8, 16):
            for px in range(sx0 + 1, sx1):
                cell_v = ((px - sx0) % 4 == 0)
                cell_h = (py == 12)
                if cell_v or cell_h:
                    col = C("glass", 4)
                else:
                    diag = (px - sx0) + (py - 8)
                    if diag in (4, 5):
                        col = C("glass", 6)
                    elif py <= 10:
                        col = C("blue", 3)
                    elif py <= 13:
                        col = C("blue", 2)
                    else:
                        col = C("blue", 1)
                cv.p(px, py, col)

    # 3) Right Pressurized Medical Oxygen & Mana-Gas Tanks + Chiller (x=66..89, y=3..18)
    cv.rect(67, 17, 90, 18, C("coolwhite", 0))
    for tx0 in (66, 74):
        cv.hline(tx0 + 2, tx0 + 4, 3, C("teal", 0))
        cv.hline(tx0 + 1, tx0 + 5, 4, C("teal", 4))
        cv.hline(tx0 + 2, tx0 + 3, 4, C("teal", 5))
        cv.hline(tx0, tx0 + 6, 5, C("teal", 3))
        cv.p(tx0, 5, C("teal", 0))
        cv.p(tx0 + 6, 5, C("teal", 0))
        tank_shades = [
            C("coolwhite", 0),
            C("coolwhite", 4),
            C("white", 6),
            C("white", 5),
            C("coolwhite", 3),
            C("coolwhite", 2),
            C("coolwhite", 0),
        ]
        for ty in range(6, 17):
            for dx, tc in enumerate(tank_shades):
                if ty == 10 and 0 < dx < 6:
                    cv.p(tx0 + dx, ty, C("green", 4 if dx <= 3 else 3))
                else:
                    cv.p(tx0 + dx, ty, tc)
        cv.hline(tx0, tx0 + 6, 17, C("steel", 1))
        # Tiny emerald medical cross on tank front (green/teal only!)
        cv.p(tx0 + 3, 13, C("green", 4))
        cv.hline(tx0 + 2, tx0 + 4, 14, C("green", 4))
        cv.p(tx0 + 3, 15, C("green", 4))

    cv.hline(72, 83, 8, C("steel", 5))
    cv.p(73, 7, C("teal", 5))     # cyan mana pressure gauge dial
    cv.p(81, 7, C("orange", 4))   # brass valve wheel

    cv.box(82, 10, 89, 18, C("steel", 0), C("coolwhite", 4))
    cv.hline(83, 88, 11, C("white", 6))
    cv.rect(84, 13, 86, 15, C("kuro", 1))
    cv.p(85, 14, C("steel", 4))
    cv.p(87, 13, C("green", 4))

    # --- B. 3F & 2F White Ceramic Curtain-Wall Facade (y=26..63) ---
    for y in range(26, 64):
        course_h = ((y - 26) % 5 == 0)
        for x in range(2, 94):
            if x in (2, 93):
                cv.p(x, y, C("coolwhite", 0))
                continue
            if 4 <= x <= 9:
                if x in (4, 9):
                    fc = C("teal", 1)
                elif x == 6:
                    fc = C("white", 6) if (y % 4 != 0) else C("teal", 5)
                elif x == 5:
                    fc = C("teal", 5)
                else:
                    fc = C("teal", 3)
                cv.p(x, y, fc)
                continue
            joint_v = (x in (11, 37, 63, 90))
            if course_h or joint_v:
                cv.p(x, y, C("coolwhite", 3))
            else:
                cv.p(x, y, C("white", 6 if x < 52 else 5))

    # Horizontal mint-teal architectural belt between 3F & 2F (y=45..46)
    cv.hline(10, 92, 45, C("teal", 4))
    cv.hline(10, 92, 46, C("coolwhite", 2))

    # 3F RECOVERY WARD RIBBON WINDOWS (y=28..43) — 3 wide bays: (13..36), (39..62), (65..89)
    for bay, (wx0, wx1) in enumerate([(13, 36), (39, 62), (65, 89)]):
        cv.box(wx0, 28, wx1, 43, C("coolwhite", 0), C("coolwhite", 4))
        cv.hline(wx0 + 1, wx1 - 1, 29, C("white", 6))
        for py in range(30, 42):
            for px in range(wx0 + 2, wx1 - 1):
                if py <= 33:
                    col = C("glass", 3 if (px + bay) % 4 else 4)
                elif py <= 37:
                    col = C("glass", 4)
                else:
                    col = C("teal", 2)
                if (px - wx0) + (py - 30) in (4, 5) and py <= 37:
                    col = C("glass", 6)
                cv.p(px, py, col)

        bx = wx0 + 5
        cv.box(bx + 9, 32, bx + 14, 35, C("steel", 1), C("kuro", 0))
        cv.p(bx + 10, 34, C("green", 4))
        cv.p(bx + 11, 33, C("green", 5))
        cv.p(bx + 12, 34, C("green", 4))
        cv.p(bx + 13, 33, C("teal", 5))
        cv.rect(bx, 38, bx + 11, 40, C("white", 6))
        cv.rect(bx + 4, 39, bx + 11, 41, C("teal", 4))
        cv.rect(bx + 1, 37, bx + 3, 38, C("white", 5))
        cv.vline(bx - 2, 33, 41, C("coolwhite", 5))
        cv.rect(bx - 3, 33, bx - 2, 35, C("glass", 6))

        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x, 29, 42, C("coolwhite", 1))
        cv.vline(mid_x + 1, 29, 42, C("white", 5))
        cv.hline(wx0, wx1, 43, C("coolwhite", 1))

    # 2F MANA-DIAGNOSTIC & BIO-POD WINDOWS (y=48..62) — 3 bays: (13..36), (39..62), (65..89)
    for bay, (wx0, wx1) in enumerate([(13, 36), (39, 62), (65, 89)]):
        cv.box(wx0, 48, wx1, 62, C("coolwhite", 0), C("coolwhite", 4))
        cv.hline(wx0 + 1, wx1 - 1, 49, C("white", 6))
        for py in range(50, 61):
            for px in range(wx0 + 2, wx1 - 1):
                col = C("glass", 2 if py <= 53 else 3)
                if (px - wx0) + (py - 50) in (3, 4) and py <= 56:
                    col = C("glass", 6)
                cv.p(px, py, col)

        if bay == 0:
            cx_m, cy_m = wx0 + 11, 55
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    d = abs(dx) + abs(dy)
                    if d in (4, 5):
                        cv.p(cx_m + dx, cy_m + dy, C("white", 6 if dy < 0 else 4))
                    elif d == 3:
                        cv.p(cx_m + dx, cy_m + dy, C("teal", 5))
            cv.hline(wx0 + 4, wx0 + 16, 59, C("coolwhite", 5))
        elif bay == 1:
            for pod_x in (wx0 + 5, wx0 + 13):
                cv.hline(pod_x, pod_x + 5, 51, C("white", 6))
                cv.rect(pod_x, 52, pod_x + 5, 59, C("teal", 4))
                cv.vline(pod_x + 1, 52, 59, C("white", 6))
                cv.vline(pod_x + 2, 52, 59, C("teal", 5))
                cv.hline(pod_x, pod_x + 5, 60, C("steel", 3))
        else:
            cv.box(wx0 + 4, 52, wx0 + 11, 60, C("coolwhite", 4), C("glass", 4))
            cv.hline(wx0 + 5, wx0 + 10, 56, C("white", 6))
            for rx in (wx0 + 6, wx0 + 8, wx0 + 10):
                cv.p(rx, 54, C("teal", 5))
                cv.p(rx, 58, C("green", 4))
            cv.box(wx0 + 14, 52, wx0 + 20, 58, C("steel", 1), C("teal", 1))
            cv.vline(wx0 + 17, 53, 57, C("green", 5))
            cv.hline(wx0 + 15, wx0 + 19, 55, C("green", 5))

        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x, 49, 61, C("coolwhite", 1))
        cv.hline(wx0, wx1, 62, C("coolwhite", 1))

    cv.hline(2, 93, 63, C("teal", 0))

    # --- C. 15px Medical Fascia Signboard (y=64..78 + shadow y=79 -> exact dy=4! signSlot dx=1,w=4 -> x=16..79) ---
    #     100% Emerald/Teal Medical Cross (`green[3..4]`/`teal[4..5]`, ZERO RED!) + ECG Heartbeat Pulse Wave!
    cv.rect(4, 65, 91, 77, C("teal", 0))
    cv.vline(2, 64, 78, C("teal", 0))
    cv.vline(93, 64, 78, C("teal", 0))
    cv.hline(3, 92, 64, C("teal", 5))
    cv.vline(3, 64, 78, C("teal", 5))
    cv.hline(3, 92, 78, C("teal", 3))
    cv.vline(92, 65, 78, C("teal", 3))
    cv.hline(2, 93, 79, C("teal", 0))

    for y in range(65, 78):
        for x in range(4, 92):
            if y in (65, 77):
                col = C("teal", 0)
            elif y <= 71:
                col = C("green", 0) if (x + y) % 5 == 0 else C("teal", 0)
            else:
                col = C("teal", 0)
            cv.p(x, y, col)

    # Subtle teal stiles demarcating signSlot (x=16..79)
    for sx_div in (15, 80):
        cv.vline(sx_div, 65, 77, C("teal", 2))

    # Left Fascia Wing Badge outside signSlot (x=5..13, y=67..75): 100% Emerald/Mint/Cyan Cross (ZERO Red!)
    cv.box(5, 67, 13, 75, C("teal", 4), C("green", 1))
    cv.rect(8, 68, 10, 74, C("green", 4))
    cv.rect(6, 70, 12, 72, C("green", 4))
    cv.vline(9, 69, 73, C("teal", 5))
    cv.hline(7, 11, 71, C("teal", 5))
    cv.p(9, 71, C("white", 6))

    # Right Fascia Wing Badge outside signSlot (x=82..90, y=67..75): Emerald Bio-Mana Telemetry Bars (ZERO Red!)
    cv.box(82, 67, 90, 75, C("teal", 4), C("ink", 0))
    cv.hline(84, 88, 69, C("green", 5))
    cv.hline(84, 87, 71, C("teal", 5))
    cv.hline(84, 88, 73, C("green", 4))

    # CENTERED PICTOGRAM EMBLEM INSIDE signSlot (x=16..79, y=65..77):
    # 1) Bold Emerald Medical Cross Shield (`green[3..4]` / `teal[4..5]` on dark-mint/slate bezel, x=21..35, y=65..77)
    cv.box(21, 66, 35, 76, C("teal", 4), C("ink", 0))
    cv.p(21, 66, C("teal", 1))
    cv.p(35, 66, C("teal", 1))
    cv.p(21, 76, C("teal", 1))
    cv.p(35, 76, C("teal", 1))
    # Outer emerald cross arms (center at x=28, y=71: green[3..4] + teal[4] bevel, ZERO red!)
    cv.rect(26, 67, 30, 75, C("green", 3))
    cv.rect(23, 69, 33, 73, C("green", 3))
    cv.rect(26, 67, 29, 74, C("green", 4))
    cv.rect(23, 69, 32, 72, C("green", 4))
    # Inner luminous mint-emerald cross highlight (green[5] / teal[5] + 1px cyan-mint core)
    cv.vline(28, 68, 74, C("green", 5))
    cv.hline(24, 32, 71, C("green", 5))
    cv.rect(27, 70, 29, 72, C("teal", 5))
    cv.p(28, 71, C("white", 6))

    # 2) Wide OLED ECG Heartbeat Pulse Waveform Monitor (x=38..74, y=66..76)
    cv.bevel_box(38, 66, 74, 76, C("teal", 4), C("teal", 5), C("teal", 2), fill=C("ink", 0))
    # Subtle medical oscilloscope grid dots
    for gx in range(42, 73, 6):
        cv.p(gx, 69, C("teal", 1))
        cv.p(gx, 73, C("teal", 1))
    # Crisp Emerald-Cyan ECG Heartbeat Waveform (baseline y=72, P-wave, sharp QRS spike y=67..75, T-wave!)
    ecg_pts = [
        (40, 72, "green", 4),
        (41, 72, "green", 4),
        (42, 71, "green", 5),  # P-wave rise
        (43, 71, "green", 5),
        (44, 72, "green", 4),
        (45, 72, "green", 4),
        (46, 73, "teal", 4),   # Q-dip
        (47, 70, "teal", 5),   # R-upstroke
        (48, 68, "white", 6),  # R-peak!
        (49, 69, "white", 6),
        (50, 72, "teal", 5),   # S-downstroke
        (51, 75, "green", 5),  # S-trough!
        (52, 73, "green", 4),
        (53, 72, "green", 4),
        (54, 70, "teal", 5),   # T-wave crest
        (55, 70, "green", 5),
        (56, 71, "green", 4),
        (57, 72, "green", 4),
        (58, 72, "green", 4),
        (59, 73, "teal", 4),   # 2nd beat Q-dip
        (60, 70, "teal", 5),
        (61, 68, "white", 6),  # 2nd R-peak!
        (62, 71, "teal", 5),
        (63, 74, "green", 5),
        (64, 72, "green", 4),
        (65, 71, "teal", 5),
        (66, 72, "green", 4),
        (67, 72, "green", 4),
    ]
    for ex, ey, er, ei in ecg_pts:
        cv.p(ex, ey, C(er, ei))
        # Soft 1px under-glow on high peaks so waveform reads boldly at 1x
        if ey <= 70:
            cv.p(ex, ey + 1, C("green", 3))
    # Live glowing emerald bio-pulse indicator pip on right end of monitor (x=70..72, y=68..70)
    cv.rect(70, 68, 72, 70, C("green", 4))
    cv.p(71, 69, C("white", 6))
    cv.hline(69, 72, 73, C("teal", 5))

    # --- D. 1F Clinic Lobby, Reception, Healing Pods & Centered Sliding Doors (y=80..111) ---
    for y in range(80, 108):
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

    # Projecting Mint-Glass Entrance Canopy over Centered Doors (x=28..67, y=81..86)
    cv.box(28, 81, 67, 86, C("teal", 0), C("teal", 4))
    cv.hline(29, 66, 82, C("teal", 5))
    cv.hline(30, 65, 85, C("white", 6))

    # 1) LEFT 1F WINDOW: Bright Clinic Reception Desk & Waiting Area (x=7..29, y=86..106)
    cv.box(7, 86, 29, 106, C("coolwhite", 0), C("coolwhite", 4))
    for py in range(88, 105):
        for px in range(9, 28):
            if py <= 91:
                col = C("cream", 6)
            elif py <= 98:
                col = C("white", 5 if (px + py) % 4 else 6)
            else:
                col = C("coolwhite", 3)
            cv.p(px, py, col)
    # Wall-mounted Emerald Cross behind reception desk (x=13..17, y=90..94 — green[4]!)
    cv.vline(15, 90, 94, C("green", 4))
    cv.hline(13, 17, 92, C("green", 4))
    # Receptionist & Monitor silhouette
    cv.rect(18, 95, 21, 97, C("steel", 2))
    cv.p(19, 96, C("teal", 5))
    cv.rect(14, 95, 15, 96, C("kinari", 4))
    cv.rect(13, 97, 16, 98, C("white", 6))
    cv.hline(9, 23, 99, C("teal", 4))
    cv.rect(9, 100, 23, 104, C("white", 6))
    cv.hline(10, 22, 102, C("teal", 5))
    cv.rect(25, 96, 26, 99, C("foliage", 4))
    cv.p(24, 98, C("foliage", 5))
    cv.p(27, 98, C("foliage", 3))
    cv.rect(25, 101, 26, 104, C("cedar", 4))

    # 2) CENTERED AUTOMATIC SLIDING GLASS DOORS (`dx = 2..3` -> x=32..63, y=87..111)
    cv.box(32, 87, 63, 109, C("steel", 0), C("coolwhite", 4))
    cv.rect(33, 87, 62, 90, C("steel", 2))
    cv.hline(34, 61, 88, C("coolwhite", 5))
    cv.hline(45, 50, 89, C("kuro", 0))
    cv.p(47, 89, C("green", 5))
    cv.p(48, 89, C("teal", 5))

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
                if gx0 in (36, 48) and (gx - gx0) + (gy - 92) in (4, 5) and gy <= 101:
                    gcol = C("white", 6)
                cv.p(gx, gy, gcol)

    # Automatic sliding safety band & crisp EMERALD medical cross decals on both door leaves
    cv.hline(37, 46, 100, C("white", 6))
    cv.hline(49, 58, 100, C("white", 6))
    for cx_d in (41, 54):
        cv.vline(cx_d, 96, 98, C("green", 4))
        cv.hline(cx_d - 1, cx_d + 1, 97, C("green", 4))
        cv.p(cx_d, 97, C("teal", 5))
    cv.vline(47, 91, 108, C("steel", 2))
    cv.vline(48, 91, 108, C("coolwhite", 5))

    # Barrier-Free Tactile Threshold Ramp flush to y=111 (x=32..63, y=109..111)
    cv.hline(32, 63, 109, C("orange", 4))
    for tx in range(34, 62, 2):
        cv.p(tx, 109, C("orange", 5))
    cv.hline(32, 63, 110, C("pavement", 4))
    cv.hline(32, 63, 111, C("pavement", 0))

    # 3) RIGHT 1F WINDOW: Visible Awakened Mana-Healing Capsule Pods! (x=66..89, y=86..106)
    cv.box(66, 86, 89, 106, C("coolwhite", 0), C("coolwhite", 4))
    cv.rect(68, 88, 87, 104, C("navy", 0))
    cv.hline(69, 86, 88, C("teal", 3))

    for px0 in (69, 79):
        cv.hline(px0 + 1, px0 + 6, 89, C("white", 6))
        cv.rect(px0, 90, px0 + 7, 91, C("coolwhite", 4))
        cv.hline(px0 + 2, px0 + 5, 91, C("teal", 5))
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
        cv.p(px0 + 4, 94, C("white", 6))
        cv.p(px0 + 3, 97, C("green", 5))
        cv.p(px0 + 5, 99, C("white", 6))
        cv.rect(px0, 102, px0 + 7, 104, C("coolwhite", 4))
        cv.hline(px0 + 1, px0 + 6, 102, C("white", 6))
        cv.p(px0 + 2, 103, C("green", 5))
        cv.p(px0 + 5, 103, C("teal", 5))

    return cv


def build_sign_ko_awakening_clinic() -> Canvas:
    """Build 64x16 (4x1) Korean Signboard Overlay for Awakening Clinic (`각성치유센터` + Emerald Cross, ZERO Red!)."""
    cv = Canvas(64, 16)
    # Seamless match to x=16..79, y=64..79 of hg-bld-awakening-clinic.png
    cv.rect(0, 0, 63, 14, C("teal", 0))
    cv.hline(0, 63, 0, C("teal", 5))
    cv.hline(0, 63, 14, C("teal", 3))
    cv.vline(0, 1, 13, C("teal", 4))
    cv.vline(63, 1, 13, C("teal", 3))
    cv.hline(0, 63, 15, C("teal", 0))

    for y in range(1, 14):
        for x in range(1, 63):
            if y in (1, 13):
                col = C("teal", 0)
            elif y <= 7:
                col = C("green", 0) if (x + y) % 5 == 0 else C("teal", 0)
            else:
                col = C("teal", 0)
            cv.p(x, y, col)

    # Left Emerald Medical Cross Icon (x=3..9, y=4..10 — 100% green/teal, ZERO red!)
    cv.box(2, 3, 10, 11, C("teal", 3), C("ink", 0))
    cv.rect(5, 4, 7, 10, C("green", 4))
    cv.rect(3, 6, 9, 8, C("green", 4))
    cv.vline(6, 5, 9, C("teal", 5))
    cv.hline(4, 8, 7, C("teal", 5))
    cv.p(6, 7, C("white", 6))

    # Crisp Hangul: "각 성 치 유 센 터" (x=13..60, y=2..11, shadow ink[0] at y=3..12)
    clinic_ko = [
        (13, GLYPH7_GAK),
        (21, GLYPH7_SEONG),
        (29, GLYPH7_CHI),
        (37, GLYPH7_YU),
        (45, GLYPH8_SEN),
        (54, GLYPH7_TEO),
    ]
    for gx, g_rows in clinic_ko:
        cv.glyph(gx, 2, g_rows, fg=C("white", 6), shadow=C("ink", 0))

    return cv


# ==============================================================================
# 3. hg-bld-raid-outpost-bunker.png (96x80, 6x5, signSlot dx=1, dy=2, w=4, h=1)
#    Forward Gate Raid Command Container Outpost (Tactical Radar Crosshair & Crossed Rifles Shield)
# ==============================================================================
def _draw_hazard_chevrons(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    period: int = 6,
) -> None:
    """Fill [x0..x1, y0..y1] with crisp 45-degree amber-yellow & kuro tactical chevrons."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            band = ((x + y) % period) < (period // 2)
            if band:
                col = C("orange", 5 if y == y0 else 4)
            else:
                col = C("kuro", 1 if y == y0 else 0)
            cv.p(x, y, col)


def _draw_sandbag_pile(cv: Canvas, x0: int, x1: int, y_top: int = 65) -> None:
    """Draw 3 staggered courses of sculpted 3/4 tactical sandbags (y=y_top..78)."""
    courses = [
        (y_top, y_top + 3, 8, 3),
        (y_top + 4, y_top + 8, 9, 0),
        (y_top + 9, y_top + 13, 9, 4),
    ]
    for c_idx, (cy0, cy1, bw, stag) in enumerate(courses):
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

    # --- A. 3/4 Rooftop Steel Grating Deck & Guardrails (y=0..31) ---
    for cx0 in (2, 88):
        cv.box(cx0, 7, cx0 + 5, 11, C("steel", 0), C("orange", 4))
        cv.hline(cx0 + 1, cx0 + 4, 8, C("orange", 5))
        cv.rect(cx0 + 2, 9, cx0 + 3, 10, C("kuro", 0))

    cv.hline(8, 87, 7, C("steel", 0))
    cv.hline(8, 87, 8, C("steel", 5))
    for post_x in range(14, 86, 12):
        cv.vline(post_x, 7, 11, C("steel", 1))
        cv.vline(post_x + 1, 8, 10, C("steel", 4))
    cv.hline(5, 90, 9, C("moss", 3))
    cv.hline(5, 90, 10, C("moss", 1))
    cv.hline(5, 90, 11, C("steel", 0))

    for y in range(12, 28):
        cv.p(2, y, C("steel", 0))
        cv.p(3, y, C("moss", 4 if y % 4 != 0 else 2))
        cv.p(4, y, C("steel", 1))
        cv.p(91, y, C("steel", 1))
        cv.p(92, y, C("moss", 3 if y % 4 != 0 else 2))
        cv.p(93, y, C("steel", 0))

    # Recessed 3/4 Diamond-Mesh Steel Grating Deck (x=5..90, y=11..27)
    for y in range(11, 28):
        for x in range(5, 91):
            in_shadow = (y in (11, 12)) or (x in (5, 6))
            if (x - 5) % 16 == 0:
                col = C("steel", 2 if in_shadow else 4)
            elif (x + y) % 2 == 0:
                col = C("steel", 1 if in_shadow else 3)
            else:
                col = C("kuro", 0 if in_shadow else 1)
            cv.p(x, y, col)

    # 1) Left Parabolic Tactical Satellite Dish (x=8..23, y=2..19)
    cv.rect(11, 18, 22, 19, C("kuro", 0))
    cv.line(15, 13, 12, 18, C("steel", 3))
    cv.line(16, 13, 19, 18, C("steel", 2))
    cv.vline(15, 13, 18, C("steel", 5))
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            dist_sq = dx * dx * 2 + dy * dy * 3
            if dist_sq <= 74:
                px, py = 15 + dx, 8 + dy
                if dist_sq >= 54:
                    dc = C("navy", 1) if dy > 0 else C("steel", 2)
                elif dx + dy < -2:
                    dc = C("white", 6)
                elif dx + dy < 2:
                    dc = C("coolwhite", 4)
                else:
                    dc = C("steel", 4 if dy < 2 else 3)
                cv.p(px, py, dc)
    cv.line(15, 8, 20, 5, C("steel", 5))
    cv.rect(20, 4, 21, 5, C("teal", 5))
    cv.p(21, 4, C("white", 6))

    # 2) Center-Left Gate-Mana Resonance Mast & Warning Beacon (x=29..39, y=0..20)
    cv.rect(32, 19, 37, 20, C("kuro", 0))
    cv.box(32, 17, 36, 19, C("steel", 0), C("steel", 3))
    cv.vline(34, 2, 17, C("steel", 5))
    cv.vline(35, 3, 17, C("steel", 2))
    cv.hline(29, 39, 6, C("steel", 4))
    cv.p(29, 5, C("teal", 5))
    cv.p(39, 5, C("orange", 5))
    cv.hline(31, 37, 11, C("steel", 4))
    cv.rect(33, 0, 35, 1, C("orange", 5))
    cv.p(34, 0, C("white", 6))
    cv.hline(33, 35, 2, C("red", 4))

    # 3) Center-Right Twin Armored Tactical Floodlight Rig (x=49..65, y=4..20)
    cv.rect(52, 19, 63, 20, C("kuro", 0))
    cv.box(55, 17, 59, 19, C("steel", 0), C("steel", 3))
    cv.vline(57, 10, 17, C("steel", 4))
    cv.hline(51, 63, 10, C("steel", 3))
    for lx0 in (49, 58):
        cv.box(lx0, 4, lx0 + 7, 9, C("steel", 0), C("steel", 2))
        cv.hline(lx0 + 1, lx0 + 6, 5, C("orange", 5))
        cv.hline(lx0 + 2, lx0 + 5, 6, C("white", 6))
        cv.hline(lx0 + 2, lx0 + 5, 7, C("white", 6))
        cv.hline(lx0 + 1, lx0 + 6, 8, C("orange", 4))

    # 4) Right Armored Olive Diesel Mana-Generator & Vertical Exhaust Stack (x=70..89, y=3..23)
    cv.rect(71, 22, 90, 23, C("kuro", 0))
    cv.box(70, 12, 83, 14, C("moss", 0), C("moss", 4))
    cv.hline(71, 82, 13, C("moss", 5))
    cv.box(70, 14, 83, 22, C("moss", 0), C("moss", 2))
    for ly in (16, 18, 20):
        cv.hline(72, 77, ly, C("moss", 0))
    cv.rect(79, 16, 81, 18, C("orange", 5))
    cv.p(80, 17, C("kuro", 0))
    cv.hline(85, 87, 3, C("steel", 5))
    cv.p(84, 4, C("steel", 4))
    for ey in range(5, 22):
        cv.p(84, ey, C("steel", 0))
        cv.p(85, ey, C("steel", 5 if ey % 2 else 3))
        cv.p(86, ey, C("steel", 3 if ey % 2 else 1))
        cv.p(87, ey, C("steel", 0))
    cv.hline(83, 85, 16, C("steel", 4))

    # Heavy Structural Roof I-Beam Overhang + Hazard Chevron Band (x=1..94, y=28..31)
    cv.hline(1, 94, 28, C("steel", 0))
    cv.hline(2, 93, 29, C("steel", 5))
    _draw_hazard_chevrons(cv, 8, 30, 87, 31, period=6)
    for cx0 in (2, 88):
        cv.box(cx0, 28, cx0 + 5, 31, C("steel", 0), C("orange", 4))
        cv.p(cx0 + 2, 30, C("kuro", 0))
        cv.p(cx0 + 3, 30, C("kuro", 0))
    for ry in (29, 30, 31):
        cv.p(1, ry, C("steel", 0))
        cv.p(94, ry, C("steel", 0))

    # --- B. Bolted 15px Tactical Fascia Signboard (y=32..46 + girder y=47 -> exact dy=2! signSlot dx=1,w=4 -> x=16..79) ---
    #     100% Language-Universal Pictogram: Tactical Radar Crosshair & Crossed Rifles / Chevron Shield!
    for y in range(32, 47):
        cv.p(2, y, C("moss", 0))
        cv.p(3, y, C("moss", 3))
        cv.p(4, y, C("moss", 2))
        cv.p(5, y, C("steel", 0))
        cv.p(90, y, C("steel", 0))
        cv.p(91, y, C("moss", 3))
        cv.p(92, y, C("moss", 1))
        cv.p(93, y, C("moss", 0))
    for sx in (3, 91):
        cv.rect(sx, 37, sx + 1, 39, C("orange", 5))
        cv.p(sx, 38, C("white", 6))
        cv.hline(sx, sx + 1, 40, C("steel", 2))

    # Armored Tactical Signboard Casing (x=5..90, y=32..46) + structural mid-girder (y=47)
    cv.rect(7, 33, 88, 45, C("navy", 0))
    cv.vline(5, 32, 46, C("steel", 0))
    cv.vline(90, 32, 46, C("steel", 0))
    cv.hline(6, 89, 32, C("orange", 4))
    cv.vline(6, 32, 46, C("orange", 4))
    cv.hline(6, 89, 46, C("orange", 2))
    cv.vline(89, 33, 46, C("orange", 2))
    cv.hline(2, 93, 47, C("steel", 0))

    for y in range(33, 46):
        for x in range(7, 89):
            if y in (33, 45):
                col = C("navy", 0)
            elif (x + y) % 7 == 0:
                col = C("kuro", 1)
            else:
                col = C("navy", 0)
            cv.p(x, y, col)

    # Subtle steel stiles demarcating signSlot (x=16..79) + Flanking Non-Text DEFCON Signal Bars
    for sx_div in (15, 80):
        cv.vline(sx_div, 33, 45, C("steel", 2))
    for bx0 in (8, 82):
        cv.box(bx0, 35, bx0 + 5, 43, C("steel", 2), C("kuro", 0))
        cv.hline(bx0 + 1, bx0 + 4, 37, C("green", 5))
        cv.hline(bx0 + 1, bx0 + 4, 39, C("teal", 5))
        cv.hline(bx0 + 1, bx0 + 4, 41, C("orange", 5))

    # CENTERED PICTOGRAM EMBLEM INSIDE signSlot (x=16..79, y=33..45, cx=47..48):
    # 1) Left-Center: Glowing Cyan Tactical Gate-Radar Crosshair Scope (cx=30, cy=39, x=24..36, y=33..45)
    rcx, rcy = 30, 39
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = abs(dx) + abs(dy)
            if d in (5, 6) and abs(dx) <= 4 and abs(dy) <= 4:
                cv.p(rcx + dx, rcy + dy, C("teal", 4 if dy > 0 else 5))
            elif d <= 4 and (dx == 0 or dy == 0):
                cv.p(rcx + dx, rcy + dy, C("teal", 5))
            elif abs(dx) <= 3 and abs(dy) <= 3 and dx == -dy:
                cv.p(rcx + dx, rcy + dy, C("glass", 4))  # radar sweep beam
    cv.rect(rcx - 1, rcy - 1, rcx + 1, rcy + 1, C("orange", 5))
    cv.p(rcx, rcy, C("red", 4))

    # 2) Right-Center: Crossed Tactical Mana-Rifles & Double-Chevron Command Shield (x=40..72, y=34..44)
    rifle_shield_rows = [
        "..TT......................TT..",
        "...SSW....OOOOOOOOOO....WSS...",
        "....SSW..OMMMMMMMMMMO..WSS....",
        ".....SSW.OMMOOOOOOMMO.WSS.....",
        "......SSWOMOOOMMOOOMOWSS......",
        ".......SSOMOOMWWWMOOMSS.......",
        "......ccSOMMMOOOOOMMMOsc......",
        ".....cc..OOMMOOOOOMMOO..cc....",
        "....cc....OOMMMMMMMOO....cc...",
        "...........OOOOOOOOO..........",
        ".............OOOOO............",
    ]
    cv.sprite_map(
        41,
        34,
        rifle_shield_rows,
        {
            "T": C("teal", 5),
            "S": C("steel", 5),
            "W": C("white", 6),
            "O": C("orange", 5),
            "M": C("moss", 3),
            "c": C("cha", 6),
            "s": C("steel", 3),
        },
    )

    # --- C. 1F Modular Ribbed Olive/Navy Container Wall, Windows, Doors & Sandbags (y=48..79) ---
    for y in range(48, 76):
        for x in range(2, 94):
            if x in (2, 93):
                cv.p(x, y, C("steel", 0))
                continue
            if x in (30, 31, 64, 65):
                is_bolt = ((y - 50) % 6 == 0)
                if x in (30, 65):
                    cv.p(x, y, C("steel", 0))
                else:
                    cv.p(x, y, C("orange", 4) if is_bolt else C("steel", 4))
                continue
            rib_phase = (x - 3) % 3
            if 32 <= x <= 63:
                ramp = "navy"
                idx = 3 if rib_phase == 0 else (2 if rib_phase == 1 else 0)
            else:
                ramp = "moss"
                idx = 3 if rib_phase == 0 else (2 if rib_phase == 1 else 0)
            if y == 48:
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

    # 1) LEFT 1F ARMORED COMMAND RADAR WINDOW (x=6..28, y=49..64)
    cv.hline(5, 29, 49, C("steel", 0))
    cv.hline(6, 28, 50, C("steel", 5))
    cv.bevel_box(
        6,
        51,
        28,
        64,
        outer=C("steel", 0),
        hi_tl=C("steel", 4),
        sh_br=C("steel", 1),
        fill=C("glass", 0),
    )
    for bx, by in [(7, 52), (27, 52), (7, 63), (27, 63)]:
        cv.p(bx, by, C("steel", 6))

    cv.rect(9, 53, 25, 62, C("glass", 1))
    for gx in range(11, 25, 4):
        cv.vline(gx, 53, 61, C("glass", 2))
    cv.hline(9, 25, 57, C("teal", 3))
    cv.box(11, 54, 19, 60, C("teal", 4), C("navy", 1))
    cv.rect(14, 56, 16, 58, C("red", 4))
    cv.p(15, 57, C("orange", 5))
    for ty, tc in [(54, "green"), (56, "teal"), (58, "yellow"), (60, "orange")]:
        cv.hline(21, 24, ty, C(tc, 4))
    cv.line(9, 56, 12, 53, C("glass", 5))

    # 2) CENTERED HEAVY BLAST DOUBLE DOORS (`dx = 2..3` -> x=32..63, y=48..79)
    cv.box(32, 48, 63, 75, C("steel", 0), C("steel", 2))
    _draw_hazard_chevrons(cv, 33, 49, 62, 50, period=6)
    cv.hline(33, 62, 51, C("steel", 0))

    for lx0, lx1 in [(35, 47), (48, 60)]:
        cv.bevel_box(
            lx0,
            52,
            lx1,
            74,
            outer=C("steel", 0),
            hi_tl=C("steel", 5),
            sh_br=C("steel", 1),
            fill=C("steel", 3),
        )
        cv.box(lx0 + 2, 59, lx1 - 2, 72, C("steel", 1), C("navy", 2))
        cv.box(lx0 + 3, 54, lx1 - 3, 57, C("steel", 0), C("glass", 3))
        cv.hline(lx0 + 4, lx1 - 4, 55, C("teal", 5))
        cv.p(lx0 + 5, 55, C("white", 6))

    # Circular Dogging Wheel-Lock on Left Blast Door (center x=41, y=65)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = abs(dx) + abs(dy)
            if d in (3, 4) and abs(dx) <= 3 and abs(dy) <= 3:
                cv.p(41 + dx, 65 + dy, C("orange", 5 if dy <= 0 else 3))
            elif dx == 0 or dy == 0:
                cv.p(41 + dx, 65 + dy, C("orange", 4))
    cv.p(41, 65, C("steel", 0))

    # Heavy Vertical Hydraulic Locking Bar & Latches on Right Blast Door
    cv.vline(51, 60, 71, C("steel", 5))
    cv.hline(49, 53, 62, C("orange", 4))
    cv.hline(49, 53, 68, C("orange", 4))

    cv.rect(61, 59, 62, 63, C("kuro", 0))
    cv.p(61, 60, C("green", 5))
    cv.p(62, 62, C("teal", 5))

    # Heavy Diamond-Plate Steel Threshold Ramp flush to y=79 (x=32..63, y=75..79)
    cv.hline(32, 63, 75, C("orange", 4))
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

    # 3) RIGHT 1F TACTICAL HOLO-BRIEFING & ARMORY WINDOW (x=67..89, y=49..64)
    cv.hline(66, 90, 49, C("steel", 0))
    cv.hline(67, 89, 50, C("steel", 5))
    cv.bevel_box(
        67,
        51,
        89,
        64,
        outer=C("steel", 0),
        hi_tl=C("steel", 4),
        sh_br=C("steel", 1),
        fill=C("navy", 0),
    )
    for bx, by in [(68, 52), (88, 52), (68, 63), (88, 63)]:
        cv.p(bx, by, C("steel", 6))

    cv.hline(70, 81, 61, C("steel", 4))
    cv.rect(71, 62, 80, 62, C("steel", 2))
    cv.hline(71, 80, 60, C("teal", 5))
    cv.vline(75, 55, 59, C("white", 6))
    cv.vline(76, 56, 59, C("teal", 5))
    cv.hline(73, 78, 58, C("teal", 4))
    cv.hline(72, 79, 59, C("glass", 5))
    cv.p(75, 54, C("red", 4))
    for rx in (83, 85):
        cv.vline(rx, 54, 61, C("steel", 4))
        cv.p(rx, 56, C("teal", 5))

    # 4) SCULPTED SANDBAG BARRICADES flanking the centered blast doors (y=65..78)
    _draw_sandbag_pile(cv, x0=2, x1=29, y_top=65)
    _draw_sandbag_pile(cv, x0=66, x1=93, y_top=65)

    return cv


def build_sign_ko_raid_outpost() -> Canvas:
    """Build 64x16 (4x1) Korean Signboard Overlay for Raid Outpost Bunker (`전초기지`)."""
    cv = Canvas(64, 16)
    # Seamless match to x=16..79, y=32..47 of hg-bld-raid-outpost-bunker.png
    cv.rect(0, 0, 63, 14, C("navy", 0))
    cv.hline(0, 63, 0, C("orange", 4))
    cv.hline(0, 63, 14, C("orange", 2))
    cv.vline(0, 1, 13, C("steel", 3))
    cv.vline(63, 1, 13, C("steel", 2))
    cv.hline(0, 63, 15, C("steel", 0))

    for y in range(1, 14):
        for x in range(1, 63):
            if y in (1, 13):
                col = C("navy", 0)
            elif (x + y) % 7 == 0:
                col = C("kuro", 1)
            else:
                col = C("navy", 0)
            cv.p(x, y, col)

    # Left Mini Cyan Tactical Radar Crosshair (cx=7, cy=7, x=3..11, y=3..11)
    rcx, rcy = 7, 7
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d = abs(dx) + abs(dy)
            if d in (4, 5) and abs(dx) <= 3 and abs(dy) <= 3:
                cv.p(rcx + dx, rcy + dy, C("teal", 4))
            elif d <= 3 and (dx == 0 or dy == 0):
                cv.p(rcx + dx, rcy + dy, C("teal", 5))
    cv.p(rcx, rcy, C("orange", 5))

    # Crisp 9x10 Hangul: "전 초 기 지" (x=15,27,39,51 -> ends at 59, shadow 60)
    outpost_ko = [
        (15, GLYPH_JEON),
        (27, GLYPH_CHO),
        (39, GLYPH_GI),
        (51, GLYPH_JI),
    ]
    for gx, g_rows in outpost_ko:
        cv.glyph(gx, 2, g_rows, fg=C("white", 6), shadow=C("orange", 2))

    return cv


# ==============================================================================
# Batch Entry Point & Strict Palette/Alpha Verification (TemporaryDirectory Staging)
# ==============================================================================
BUILDERS = [
    ("hg-bld-artifact-armory-shop.png", build_artifact_armory_shop),
    ("hg-bld-awakening-clinic.png", build_awakening_clinic),
    ("hg-bld-raid-outpost-bunker.png", build_raid_outpost_bunker),
    ("hg-sign-ko-artifact-shop.png", build_sign_ko_artifact_shop),
    ("hg-sign-ko-awakening-clinic.png", build_sign_ko_awakening_clinic),
    ("hg-sign-ko-raid-outpost.png", build_sign_ko_raid_outpost),
]


def main() -> int:
    import shutil
    import tempfile

    parser = argparse.ArgumentParser(
        description="Generate G14 Gold Standard Hunter-Gate Buildings B + Korean Sign Overlays (6 PNGs)"
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "tiledata" / "hunter-gate" / "ogv2-w12" / "pieces",
        help="Destination folder for 1x PNGs (default: tiledata/hunter-gate/ogv2-w12/pieces)",
    )
    args = parser.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    with tempfile.TemporaryDirectory(prefix="stage_g14_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for filename, fn in BUILDERS:
            cv = fn()
            stg_path = stage_dir / filename
            out_path = out_dir / filename
            cv.save(stg_path)
            rep = verify_sprite(stg_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok:
                failed += 1
            else:
                staged.append((stg_path, out_path))
            print(
                f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
                f"adj={rep.adj_oklab_dl:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
            )
            if rep.errors:
                for err in rep.errors:
                    print(f"   ERROR: {err}", file=sys.stderr)

        if failed == 0:
            for stg_path, out_path in staged:
                shutil.copy2(stg_path, out_path)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
