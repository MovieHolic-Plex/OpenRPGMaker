#!/usr/bin/env python3
"""
Pure 1-Pass Procedural Pixel-Art Generator for 6 Korean Urban Buildings
Target pack: tiledata/modern-city/ogv2-urban-std-v2/pieces/
Locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, no #000000)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-urban-std-v2" / "pieces"


def load_palette(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw.items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black found in {name}"
            cols.append(rgb)
        pal[name] = cols
    return pal


PAL = load_palette(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = PAL[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> int:
        if shadow is not None:
            for dy, r in enumerate(rows):
                for dx, ch in enumerate(r):
                    if ch == "#":
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow)
                    elif ch == "+":
                        self.set(x0 + dx, y0 + dy + 1, shadow)
        w_max = 0
        for dy, r in enumerate(rows):
            w_max = max(w_max, len(r))
            for dx, ch in enumerate(r):
                if ch in ("#", "+"):
                    self.set(x0 + dx, y0 + dy, fg)
        return w_max

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, format="PNG")


# Miniature 5px-high (and 6px-high for 9px lotto fascia) Hangul glyphs
GLYPHS_5PX: dict[str, list[str]] = {
    "태": [
        "##.#.#",
        "#..#.#",
        "##.###",
        "#..#.#",
        "##.#.#",
    ],
    "권": [
        "###..#",
        "..#.##",
        "#####.",
        ".#..#.",
        ".#####",
    ],
    "도": [
        "####.",
        "#....",
        "####.",
        "..#..",
        "#####",
    ],
    "한": [
        ".#..#.",
        "###.##",
        ".#..#.",
        ".#....",
        ".####.",
    ],
    "의": [
        ".#..#",
        "#.#.#",
        ".#..#",
        "....#",
        "#####",
    ],
    "원": [
        ".#...#",
        "#.#.##",
        "####.#",
        ".#...#",
        ".###.#",
    ],
    "백": [
        "#.#.#.#",
        "###.###",
        "###.#.#",
        "..####.",
        ".....#.",
    ],
    "반": [
        "#.#.#.",
        "###.##",
        "###.#.",
        ".#....",
        ".####.",
    ],
    "세": [
        ".#..#.#",
        ".#.##.#",
        "#.#.#.#",
        "#.#.#.#",
        "....#.#",
    ],
    "탁": [
        "###.#.",
        "##..##",
        "###.#.",
        "...##.",
        "....#.",
    ],
    "·": [
        "..",
        "..",
        "##",
        "..",
        "..",
    ],
    "수": [
        "..#..",
        ".#.#.",
        ".....",
        "#####",
        "..#..",
    ],
    "선": [
        ".#...#",
        "#.####",
        "#.#..#",
        ".#....",
        ".#####",
    ],
    "경": [
        "###.##",
        "..#..#",
        "..####",
        ".###.#",
        ".#.#.#",
        ".###.#",
    ],
    "비": [
        "#.#..#",
        "#.#..#",
        "###..#",
        "#.#..#",
        "###..#",
        ".....#",
    ],
    "실": [
        ".#...#",
        "#.#..#",
        "..####",
        ".####.",
        "....#.",
        ".####.",
    ],
    "복": [
        "#..#..",
        "####..",
        "#..#..",
        "######",
        "..###.",
        "....#.",
    ],
    "권6": [
        "####.#",
        "...###",
        "######",
        "..#..#",
        ".#...#",
        ".#####",
    ],
}


def draw_hangul_5px(
    cv: Canvas,
    x: int,
    y: int,
    text: str,
    fg: tuple[int, int, int, int],
    shadow: tuple[int, int, int, int] | None = None,
    gap: int = 2,
) -> int:
    cx = x
    for i, ch in enumerate(text):
        rows = GLYPHS_5PX[ch]
        w = cv.bitmap(cx, y, rows, fg=fg, shadow=shadow)
        cx += w + (gap if i < len(text) - 1 else 0)
    return cx - x


def draw_ac_unit(cv: Canvas, x: int, y: int, w: int = 11, h: int = 8) -> None:
    """Compact rooftop AC condenser (no white X crosses on fan!)."""
    # Drop shadow on roof
    cv.rect(x + 1, y + 1, x + w, y + h, C("kuro", 1))
    # Main white/steel housing
    cv.rect(x, y, x + w - 1, y + h - 1, C("white", 5))
    cv.hline(x, x + w - 1, y, C("white", 6))
    cv.hline(x, x + w - 1, y + h - 1, C("steel", 2))
    cv.vline(x, y, y + h - 1, C("steel", 3))
    cv.vline(x + w - 1, y, y + h - 1, C("steel", 1))
    # Circular dark fan opening on left (5x5 rounded)
    fx, fy = x + 2, y + 2
    for dy in range(5):
        for dx in range(5):
            if (dx in (0, 4) and dy in (0, 4)):
                continue
            cv.set(fx + dx, fy + dy, C("kuro", 1))
    # Subtle fan blades (curved tonal grays, zero harsh white X)
    cv.set(fx + 2, fy + 2, C("steel", 4))
    cv.set(fx + 1, fy + 1, C("steel", 2))
    cv.set(fx + 3, fy + 3, C("steel", 2))
    cv.set(fx + 3, fy + 1, C("kuro", 3))
    cv.set(fx + 1, fy + 3, C("kuro", 3))
    # Right side louver slots + indicator LED
    if w >= 10:
        cv.set(x + w - 3, y + 2, C("teal", 3))
        cv.hline(x + w - 3, x + w - 2, y + 4, C("steel", 3))
        cv.hline(x + w - 3, x + w - 2, y + 6, C("steel", 3))


def draw_potted_shrub(cv: Canvas, cx: int, bottom_y: int, wide: bool = False) -> None:
    """Clustered mini foliage pot (non-lollipop multi-tone clusters)."""
    pw = 6 if wide else 5
    px0 = cx - pw // 2
    # Terracotta pot
    cv.rect(px0, bottom_y - 3, px0 + pw - 1, bottom_y, C("brick", 3))
    cv.hline(px0 - 1, px0 + pw, bottom_y - 3, C("brick", 5))
    cv.vline(px0 + pw - 1, bottom_y - 2, bottom_y, C("brick", 1))
    cv.hline(px0, px0 + pw - 1, bottom_y, C("brick", 1))
    # Clustered leaf tufts
    bush_rows = [
        "..##..",
        ".####.",
        "######",
        ".####.",
    ]
    bx0 = cx - 3
    by0 = bottom_y - 7
    for dy, r in enumerate(bush_rows):
        for dx, ch in enumerate(r):
            if ch == "#":
                if dy == 0 or (dy == 1 and dx <= 2):
                    col = C("foliage", 5)
                elif dx >= 4 or dy == 3:
                    col = C("foliage", 2)
                else:
                    col = C("foliage", 4 if (dx + dy) % 2 == 0 else 3)
                cv.set(bx0 + dx, by0 + dy, col)


def fill_brick_region(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, dark_edge: bool = False
) -> None:
    """Warm Korean running-bond red brick with soft mortar joints."""
    for y in range(y0, y1 + 1):
        ry = (y - y0) % 4
        course = (y - y0) // 4
        offset = 3 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if ry == 3:
                col = C("stone", 3) if (x + course) % 3 != 0 else C("brick", 2)
            elif (x - x0 + offset) % 6 == 0:
                col = C("stone", 3)
            else:
                h = ((x * 7 + course * 13) % 7)
                if h == 0:
                    col = C("brick", 5)
                elif h in (1, 2):
                    col = C("brick", 4)
                elif h in (3, 4, 5):
                    col = C("brick", 3)
                else:
                    col = C("brick", 2)
            if dark_edge and x == x1:
                col = C("brick", 1)
            cv.set(x, y, col)


def fill_granite_region(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, base_tone: int = 5
) -> None:
    """Warm honed ivory granite / stone ashlar cladding."""
    for y in range(y0, y1 + 1):
        ry = (y - y0) % 6
        course = (y - y0) // 6
        off = 5 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if ry == 5:
                col = C("stone", max(2, base_tone - 1))
            elif (x - x0 + off) % 10 == 0:
                col = C("stone", max(2, base_tone - 1))
            else:
                v = (x * 5 + y * 3) % 9
                if ry == 0 and v < 5:
                    col = C("stone", min(6, base_tone + 1))
                elif v == 0:
                    col = C("concrete", min(6, base_tone))
                else:
                    col = C("stone", base_tone)
            cv.set(x, y, col)


# ==============================================================================
# 1. mc-bld-kr-sangga3-A.png — 80x128 (5x8 tiles), door_dx=2, door_w=1 (x=32..47)
# ==============================================================================
def gen_sangga3_a() -> None:
    cv = Canvas(80, 128)

    # Subtle right-side building cast shadow edge
    cv.rect(77, 6, 78, 126, C("stone", 1))
    cv.vline(78, 7, 126, C("kuro", 1))

    # --- 3/4 Recessed Rooftop (y=1..30) ---
    # Outer parapet walls (x=2..76, y=3..27)
    cv.rect(2, 3, 76, 27, C("stone", 4))
    cv.frame(2, 3, 76, 27, C("stone", 1))
    # Top & side parapet coping (2-3px)
    cv.rect(3, 4, 75, 5, C("stone", 5))
    cv.hline(3, 75, 4, C("stone", 6))
    cv.rect(3, 4, 4, 26, C("stone", 5))
    cv.rect(74, 4, 75, 26, C("stone", 4))

    # Green urethane waterproof deck (x=5..73, y=6..26) — dy=1 (y=16..26) kept clean!
    for y in range(6, 27):
        for x in range(5, 74):
            if y in (6, 7):
                col = C("midori", 2)
            elif (y - 6) % 7 == 0 or (x - 5) % 14 == 0:
                col = C("midori", 2)
            else:
                col = C("midori", 3 if (x + y) % 5 != 0 else 4)
            cv.set(x, y, col)
    # Tiny corner roof drain scuppers
    cv.rect(6, 25, 7, 26, C("kuro", 1))
    cv.rect(71, 25, 72, 26, C("kuro", 1))

    # Rooftop stairhead penthouse strictly in dy=0 (x=7..23, y=1..15)
    cv.rect(22, 4, 25, 15, C("midori", 1))  # cast shadow on deck
    cv.rect(7, 2, 22, 14, C("stone", 4))
    cv.frame(7, 2, 22, 14, C("stone", 1))
    cv.rect(8, 3, 21, 13, C("stone", 5))
    # Penthouse overhanging slab cap
    cv.rect(6, 1, 23, 2, C("stone", 6))
    cv.hline(6, 23, 2, C("stone", 3))
    # Service door on penthouse
    cv.rect(12, 6, 17, 13, C("steel", 1))
    cv.rect(13, 7, 16, 13, C("steel", 2))
    cv.set(16, 10, C("yellow", 4))
    cv.hline(14, 15, 4, C("yellow", 4))  # small bulkhead light

    # Twin AC condensers neatly along back parapet in dy=0 (y=5..13)
    draw_ac_unit(cv, 46, 5, w=11, h=8)
    draw_ac_unit(cv, 60, 5, w=11, h=8)
    # Copper refrigerant pipe linking units to stair shaft
    cv.hline(23, 45, 9, C("cedar", 4))
    cv.hline(57, 59, 9, C("cedar", 4))

    # Front parapet cornice (y=27..30) overhanging 1px at x=1..77
    cv.hline(1, 77, 27, C("stone", 6))
    cv.hline(1, 77, 28, C("stone", 5))
    cv.hline(2, 76, 29, C("stone", 3))
    cv.hline(2, 76, 30, C("stone", 1))

    # --- Main 3-Story Facade Body (x=2..76, y=31..126) ---
    fill_granite_region(cv, 2, 31, 76, 125, base_tone=5)
    cv.vline(2, 31, 126, C("stone", 1))
    cv.vline(76, 31, 126, C("stone", 1))

    # Red-brick outer pilasters (x=3..6 and x=72..75, y=31..124) + stone quoins
    fill_brick_region(cv, 3, 31, 6, 124)
    fill_brick_region(cv, 72, 31, 75, 124, dark_edge=True)
    for qy in range(34, 120, 12):
        cv.rect(3, qy, 5, qy + 2, C("stone", 5))
        cv.rect(73, qy, 75, qy + 2, C("stone", 4))

    # Two interior granite pilasters dividing 3 upper bays (x=26..28, x=50..52, y=31..91)
    for px in (26, 50):
        cv.rect(px, 31, px + 2, 91, C("stone", 4))
        cv.vline(px, 31, 91, C("stone", 6))
        cv.vline(px + 2, 31, 91, C("stone", 3))

    # --- 3F: 태권도 Dojang (y=32..60) ---
    bays = [(8, 24), (30, 48), (54, 70)]
    for bi, (bx0, bx1) in enumerate(bays):
        # Dark aluminum window frame + sunlit stone sill
        cv.rect(bx0, 33, bx1, 48, C("steel", 1))
        cv.rect(bx0 + 1, 34, bx1 - 1, 47, C("cream", 5))
        # Upper ceiling glow & soft sky reflection corner
        cv.hline(bx0 + 2, bx1 - 2, 35, C("yellow", 5))
        cv.set(bx0 + 2, 36, C("coolwhite", 5))
        cv.set(bx0 + 3, 35, C("coolwhite", 5))
        # Blue & red Taekwondo puzzle floor mats along bottom of window
        mid_x = (bx0 + bx1) // 2
        cv.rect(bx0 + 1, 45, mid_x, 47, C("blue", 3))
        cv.rect(mid_x + 1, 45, bx1 - 1, 47, C("red", 3))
        cv.hline(bx0 + 1, bx1 - 1, 44, C("floorwood", 4))
        if bi == 1:
            # Center bay: mini Taegeukgi flag on back wall + kicking target pad
            cv.rect(bx0 + 3, 37, bx0 + 7, 40, C("white", 6))
            cv.set(bx0 + 5, 38, C("red", 3))
            cv.set(bx0 + 5, 39, C("blue", 3))
            cv.rect(bx1 - 6, 38, bx1 - 4, 44, C("red", 2))
            cv.vline(bx1 - 5, 44, 46, C("steel", 2))
        else:
            # Side bays: white dobok / training silhouette
            cv.rect(mid_x - 1, 39, mid_x + 1, 43, C("white", 6))
            cv.hline(mid_x - 1, mid_x + 1, 41, C("kuro", 1))  # black belt!
            cv.set(mid_x, 37, C("kinari", 3))
        # Center sliding sash mullion
        cv.vline(mid_x, 34, 47, C("steel", 3))
        cv.hline(bx0 - 1, bx1 + 1, 49, C("stone", 6))

    # 3F Restrained 8px Fascia Band (y=51..58): 태권도
    cv.rect(7, 51, 71, 58, C("navy", 2))
    cv.hline(7, 71, 51, C("blue", 4))
    cv.hline(7, 71, 52, C("navy", 3))
    cv.hline(7, 71, 58, C("navy", 0))
    cv.vline(7, 51, 58, C("navy", 0))
    cv.vline(71, 51, 58, C("navy", 0))
    # Mini 5x5 Taegeuk emblem at x=13..17, y=52..56
    cv.rect(14, 52, 16, 53, C("red", 3))
    cv.set(13, 53, C("red", 3))
    cv.set(17, 54, C("blue", 3))
    cv.rect(14, 55, 16, 56, C("blue", 3))
    cv.set(14, 54, C("red", 3))
    cv.set(15, 54, C("red", 3))
    cv.set(16, 54, C("blue", 3))
    draw_hangul_5px(cv, 24, 52, "태권도", fg=C("white", 6), shadow=C("navy", 0), gap=2)
    # Belt rank accent bars on right
    cv.hline(54, 62, 53, C("yellow", 4))
    cv.hline(54, 62, 55, C("white", 6))

    # Floor slab molding between 3F & 2F (y=60..61)
    cv.hline(6, 72, 60, C("stone", 6))
    cv.hline(6, 72, 61, C("stone", 3))

    # --- 2F: 한의원 Korean Herbal Clinic (y=62..91) ---
    for bx0, bx1 in bays:
        cv.rect(bx0, 64, bx1, 79, C("wood", 1))
        cv.rect(bx0 + 1, 65, bx1 - 1, 78, C("cream", 5))
        mid_x = (bx0 + bx1) // 2
        # Left half: traditional Korean hanji wood lattice screen
        cv.rect(bx0 + 1, 65, mid_x, 78, C("cream", 6))
        for lx in range(bx0 + 3, mid_x, 3):
            cv.vline(lx, 65, 78, C("cedar", 3))
        for ly in range(67, 78, 3):
            cv.hline(bx0 + 1, mid_x, ly, C("cedar", 3))
        # Right half: herbal medicine chest & warm clinic interior + green plant
        cv.rect(mid_x + 2, 67, bx1 - 2, 74, C("wood", 3))
        for hy in (68, 70, 72):
            for hx in range(mid_x + 3, bx1 - 2, 2):
                cv.set(hx, hy, C("cedar", 5))
        cv.rect(mid_x + 2, 75, mid_x + 4, 78, C("foliage", 3))
        cv.set(mid_x + 3, 74, C("foliage", 5))
        cv.vline(mid_x, 65, 78, C("cedar", 2))
        cv.hline(bx0 - 1, bx1 + 1, 80, C("stone", 6))

    # 2F Restrained 8px Fascia Band (y=82..89): 한의원
    cv.rect(7, 82, 71, 89, C("midori", 1))
    cv.hline(7, 71, 82, C("midori", 4))
    cv.hline(7, 71, 83, C("midori", 2))
    cv.hline(7, 71, 89, C("midori", 0))
    cv.vline(7, 82, 89, C("midori", 0))
    cv.vline(71, 82, 89, C("midori", 0))
    # Mini 5x5 green/white clinic cross badge at x=14..18, y=83..87
    cv.rect(14, 83, 18, 87, C("green", 3))
    cv.hline(15, 17, 85, C("white", 6))
    cv.vline(16, 84, 86, C("white", 6))
    draw_hangul_5px(cv, 25, 83, "한의원", fg=C("cream", 6), shadow=C("midori", 0), gap=2)
    cv.hline(54, 62, 85, C("cedar", 5))
    cv.hline(54, 60, 87, C("green", 4))

    # Stone cornice over 1F storefront (y=91..93)
    cv.hline(2, 76, 91, C("stone", 6))
    cv.hline(2, 76, 92, C("stone", 4))
    cv.hline(2, 76, 93, C("wood", 1))

    # --- 1F: 백반 Cedar Restaurant Storefront (y=94..127) ---
    # Warm cedar timber surround across x=6..72, y=94..125
    for y in range(94, 126):
        for x in range(6, 73):
            col = C("cedar", 3 if (x + y // 3) % 4 != 0 else 4)
            cv.set(x, y, col)

    # 1F Restrained 8px Cedar Signband (x=8..70, y=95..102): 백반
    cv.rect(8, 95, 70, 102, C("darkwood", 1))
    cv.frame(8, 95, 70, 102, C("cedar", 5))
    cv.hline(9, 69, 102, C("darkwood", 0))
    # Steaming white rice bowl icon (x=16..21, y=96..100)
    cv.hline(17, 20, 96, C("cream", 4))
    cv.set(18, 96, C("darkwood", 1))
    cv.hline(16, 21, 98, C("white", 6))
    cv.hline(17, 20, 99, C("white", 5))
    cv.hline(18, 19, 100, C("cedar", 5))
    draw_hangul_5px(cv, 27, 96, "백반", fg=C("cream", 6), shadow=C("darkwood", 0), gap=2)
    # Warm wooden lantern accent on right of sign
    cv.rect(53, 97, 56, 100, C("orange", 4))
    cv.rect(54, 98, 55, 99, C("yellow", 5))

    # Subtle cedar eave slat awning (y=103..105)
    cv.hline(6, 72, 103, C("cedar", 5))
    for x in range(6, 73, 2):
        cv.set(x, 104, C("cedar", 2))
        cv.set(x + 1 if x + 1 <= 72 else x, 104, C("cedar", 4))
    cv.hline(6, 72, 105, C("darkwood", 1))

    # Left restaurant display window (x=8..30, y=107..121) — glowing dining tables!
    cv.rect(8, 107, 30, 121, C("darkwood", 0))
    cv.rect(9, 108, 29, 120, C("cream", 5))
    cv.hline(9, 29, 108, C("yellow", 4))
    # Two warm pendant lamps
    for lx in (14, 24):
        cv.vline(lx, 108, 110, C("darkwood", 2))
        cv.hline(lx - 1, lx + 1, 111, C("orange", 4))
        cv.set(lx, 112, C("yellow", 5))
    # Two wooden dining tables with banchan dishes
    for tx in (11, 21):
        cv.rect(tx, 117, tx + 6, 120, C("wood", 3))
        cv.hline(tx, tx + 6, 117, C("cedar", 5))
        cv.set(tx + 1, 116, C("white", 6))
        cv.set(tx + 3, 116, C("red", 4))
        cv.set(tx + 5, 116, C("green", 4))
    cv.hline(8, 30, 121, C("cedar", 5))
    # Cedar slatted dado under window
    for x in range(8, 31, 2):
        cv.vline(x, 122, 125, C("cedar", 2))

    # Center Recessed Sliding Door at door_dx=2, door_w=1 (x=32..47, door x=34..45, y=110..127)
    cv.rect(32, 107, 47, 126, C("darkwood", 1))
    cv.hline(32, 47, 107, C("darkwood", 0))
    cv.hline(33, 46, 108, C("yellow", 5))  # warm recessed entryway downlight
    cv.rect(34, 110, 45, 126, C("cedar", 4))
    cv.frame(34, 110, 45, 126, C("darkwood", 0))
    # Double sliding glass leaves (x=35..39 and x=40..44)
    for lx0, lx1 in ((35, 39), (40, 44)):
        cv.rect(lx0, 111, lx1, 125, C("glass", 2))
        cv.rect(lx0, 111, lx1, 114, C("yellow", 4))  # warm interior glow at top
        cv.set(lx0 + 1, 116, C("glass", 4))
        cv.set(lx0 + 2, 115, C("glass", 5))
        cv.hline(lx0, lx1, 120, C("cedar", 3))  # mid door rail
    cv.vline(39, 111, 125, C("darkwood", 1))
    cv.vline(38, 117, 120, C("steel", 5))
    cv.vline(41, 117, 120, C("steel", 5))

    # Right counter window + menu board + potted plant (x=50..71)
    cv.rect(50, 107, 62, 120, C("darkwood", 0))
    cv.rect(51, 108, 61, 119, C("cream", 5))
    cv.hline(54, 58, 110, C("orange", 4))
    cv.set(56, 111, C("yellow", 5))
    cv.rect(51, 116, 61, 119, C("cedar", 4))
    cv.hline(50, 62, 120, C("cedar", 5))
    # Menu board at x=64..69, y=109..116
    cv.rect(64, 109, 69, 116, C("darkwood", 1))
    cv.rect(65, 110, 68, 115, C("cream", 6))
    cv.hline(65, 68, 111, C("red", 3))
    cv.hline(65, 67, 113, C("darkwood", 3))
    cv.hline(65, 68, 114, C("darkwood", 3))

    # Ground plinth & threshold step (y=125..127)
    cv.rect(2, 125, 76, 127, C("stone", 3))
    cv.hline(2, 76, 125, C("stone", 4))
    cv.hline(2, 76, 127, C("stone", 0))
    # Bright granite step at doorway x=32..47
    cv.rect(32, 126, 47, 127, C("stone", 6))
    cv.hline(32, 47, 127, C("stone", 4))
    # Potted shrub beside doorway/right wall
    draw_potted_shrub(cv, 67, 126, wide=True)

    cv.save(OUT_DIR / "mc-bld-kr-sangga3-A.png")


# ==============================================================================
# 2. mc-bld-kr-officetel-A.png — 80x144 (5x9 tiles), door_dx=2, door_w=1
# ==============================================================================
def gen_officetel_a() -> None:
    cv = Canvas(80, 144)

    # Subtle right cast shadow edge
    cv.vline(77, 6, 142, C("kuro", 1))

    # --- Mechanical Recessed Rooftop (y=2..31) ---
    cv.rect(3, 3, 76, 28, C("steel", 2))
    cv.frame(3, 3, 76, 28, C("steel", 0))
    cv.rect(4, 4, 75, 5, C("steel", 5))
    cv.hline(4, 75, 4, C("steel", 6))
    cv.rect(4, 4, 5, 27, C("steel", 4))
    cv.rect(74, 4, 75, 27, C("steel", 3))

    # Recessed dark slate roof deck (x=6..73, y=6..27) — dy=1 (y=16..27) kept clear!
    for y in range(6, 28):
        for x in range(6, 74):
            if (y - 6) % 7 == 0 or (x - 6) % 14 == 0:
                col = C("pavement", 1)
            else:
                col = C("pavement", 2 if (x + y) % 4 == 0 else 3)
            cv.set(x, y, col)

    # dy=0 (y=2..14) Mechanical chiller screen, elevator core & twin AC units
    # Left louvered chiller enclosure (x=8..26, y=2..14)
    cv.rect(25, 4, 28, 14, C("pavement", 0))
    cv.rect(8, 2, 26, 13, C("steel", 5))
    cv.frame(8, 2, 26, 13, C("steel", 1))
    cv.hline(9, 25, 3, C("steel", 6))
    for ly in range(5, 12, 2):
        cv.hline(10, 16, ly, C("steel", 1))
        cv.hline(18, 24, ly, C("steel", 1))
        cv.hline(10, 16, ly + 1, C("steel", 3))
        cv.hline(18, 24, ly + 1, C("steel", 3))

    # Center elevator penthouse (x=31..46, y=2..14)
    cv.rect(45, 4, 48, 14, C("pavement", 0))
    cv.rect(31, 2, 46, 13, C("concrete", 4))
    cv.frame(31, 2, 46, 13, C("steel", 1))
    cv.hline(31, 46, 2, C("steel", 5))
    cv.rect(36, 6, 40, 12, C("steel", 1))
    cv.rect(37, 7, 39, 12, C("steel", 2))
    cv.set(39, 9, C("steel", 5))

    # Right twin AC condensers in dy=0 (y=5..13)
    draw_ac_unit(cv, 51, 5, w=10, h=8)
    draw_ac_unit(cv, 63, 5, w=10, h=8)

    # Architectural aluminum tower crown (y=28..31)
    cv.hline(2, 77, 28, C("steel", 6))
    cv.hline(2, 77, 29, C("steel", 4))
    cv.hline(3, 76, 30, C("steel", 2))
    cv.hline(3, 76, 31, C("kuro", 0))

    # --- Sleek Curtain-Wall Tower Body (y=32..117, 5 floors x 17px + 2px top trim) ---
    cv.rect(3, 32, 76, 117, C("kuro", 1))
    # Brushed-aluminum outer structural piers (x=3..6 and x=73..76)
    for y in range(32, 118):
        cv.set(3, y, C("steel", 1))
        cv.set(4, y, C("steel", 5))
        cv.set(5, y, C("steel", 4))
        cv.set(6, y, C("steel", 2))
        cv.set(73, y, C("steel", 2))
        cv.set(74, y, C("steel", 4))
        cv.set(75, y, C("steel", 3))
        cv.set(76, y, C("steel", 0))

    # 6 vertical curtain-wall bays inside x=7..72 (mullions at x=17, 28, 39, 50, 61)
    bay_ranges = [(7, 16), (18, 27), (29, 38), (40, 49), (51, 60), (62, 72)]
    # Warm lit apartment studios (~30% = 9 of 30 panes, naturally distributed)
    lit_panes = {
        (0, 3), (0, 4),
        (1, 1), (1, 5),
        (2, 0), (2, 2),
        (3, 4),
        (4, 1), (4, 3),
    }
    blind_panes = {(0, 1), (1, 3), (2, 4), (3, 1), (3, 5), (4, 0), (4, 5)}
    vent_panes = {(0, 0), (0, 4), (1, 2), (2, 1), (2, 5), (3, 3), (4, 2)}

    for fl in range(5):
        fy0 = 33 + fl * 17
        glass_y0 = fy0
        glass_y1 = fy0 + 12  # 13px tall vision glass
        spand_y0 = fy0 + 13
        spand_y1 = fy0 + 16  # 4px dark spandrel strip

        # Dark architectural spandrel band between floors
        cv.hline(7, 72, spand_y0, C("steel", 3))
        cv.rect(7, spand_y0 + 1, 72, spand_y1 - 1, C("kuro", 1))
        for bx0, bx1 in bay_ranges:
            cv.hline(bx0 + 1, bx1 - 1, spand_y0 + 1, C("tile", 1))
        cv.hline(7, 72, spand_y1, C("kuro", 0))

        # Vision glass panes (ZERO white X crosses — smooth broad sky gradient!)
        for bi, (bx0, bx1) in enumerate(bay_ranges):
            is_lit = (fl, bi) in lit_panes
            has_blinds = (fl, bi) in blind_panes
            has_vent = (fl, bi) in vent_panes

            for y in range(glass_y0, glass_y1 + 1):
                ry = y - glass_y0
                for x in range(bx0, bx1 + 1):
                    rx = x - bx0
                    if is_lit:
                        # Warm inhabited studio glow + subtle curtain & furniture depth
                        if rx in (0, bx1 - bx0) and ry < 10:
                            col = C("kinari", 3)  # side curtain drape
                        elif ry <= 2:
                            col = C("yellow", 4)
                        elif ry <= 7:
                            col = C("cream", 5 if (rx + ry) % 4 != 0 else 4)
                        elif ry <= 9:
                            col = C("cream", 3)
                        else:
                            col = C("cedar", 3 if rx < 5 else 4)
                    else:
                        # Smooth architectural sky reflection band across whole facade
                        wave = (x + int((y - 33) * 0.55)) % 28
                        if wave in (0, 1, 2):
                            col = C("glass", 4)
                        elif wave in (3, 4, 5, 26, 27):
                            col = C("glass", 3)
                        elif ry < 4:
                            col = C("tile", 3)
                        elif ry < 9:
                            col = C("glass", 2)
                        else:
                            col = C("glass", 1)
                    cv.set(x, y, col)

            if is_lit:
                # Tiny warm ceiling fixture highlight
                cv.hline(bx0 + 4, bx0 + 5, glass_y0 + 2, C("yellow", 5))

            if has_blinds and not is_lit:
                # Subtle horizontal venetian blinds in top 4px
                for by in (glass_y0 + 1, glass_y0 + 3):
                    cv.hline(bx0 + 1, bx1 - 1, by, C("tile", 5))

            if has_vent:
                # Subtle upper operable project-out vent sash frame (steel[3], not white!)
                cv.frame(bx0 + 1, glass_y0 + 1, bx1 - 1, glass_y0 + 4, C("steel", 3))

    # Crisp vertical aluminum mullions across all 5 floors
    for mx in (17, 28, 39, 50, 61):
        cv.vline(mx, 33, 117, C("steel", 4))
        for fl in range(5):
            cv.set(mx, 33 + fl * 17 + 13, C("steel", 5))

    # --- Double-Height Warm Stone 1F Lobby (y=118..143) ---
    # Projecting stone lobby cornice (y=118..120)
    cv.hline(2, 77, 118, C("stone", 6))
    cv.hline(2, 77, 119, C("stone", 5))
    cv.hline(3, 76, 120, C("stone", 2))

    fill_granite_region(cv, 3, 121, 76, 142, base_tone=5)
    cv.vline(3, 121, 142, C("stone", 1))
    cv.vline(76, 121, 142, C("stone", 1))

    # Cantilevered dark-metal lobby marquee (x=27..52, y=122..125)
    cv.rect(27, 122, 52, 124, C("kuro", 2))
    cv.hline(27, 52, 122, C("steel", 5))
    cv.hline(27, 52, 124, C("kuro", 0))
    cv.hline(28, 51, 125, C("stone", 2))
    for lx in (31, 39, 48):
        cv.hline(lx, lx + 1, 125, C("yellow", 5))

    # Left & Right tall lobby lounge windows (x=8..25 and x=54..71, y=125..138)
    for wx0, wx1 in ((8, 25), (54, 71)):
        cv.rect(wx0, 125, wx1, 138, C("kuro", 1))
        cv.rect(wx0 + 1, 126, wx1 - 1, 137, C("cream", 4))
        cv.rect(wx0 + 1, 126, wx1 - 1, 129, C("yellow", 4))
        cv.hline(wx0 + 4, wx1 - 4, 127, C("yellow", 5))
        # Warm lounge sofa & side table silhouette
        cv.rect(wx0 + 3, 134, wx1 - 3, 137, C("cedar", 3))
        cv.hline(wx0 + 3, wx1 - 3, 134, C("cedar", 5))
        cv.vline((wx0 + wx1) // 2, 126, 137, C("kuro", 2))
        # Low granite planter with manicured boxwood hedge (y=138..142)
        for hx in range(wx0, wx1 + 1):
            cv.set(hx, 138, C("foliage", 4 if hx % 2 == 0 else 5))
            cv.set(hx, 139, C("foliage", 3 if hx % 3 != 0 else 2))
        cv.rect(wx0 - 1, 140, wx1 + 1, 142, C("stone", 4))
        cv.hline(wx0 - 1, wx1 + 1, 140, C("stone", 6))

    # Center Lobby Revolving/Sliding Glass Door at x=33..46, y=126..143 (door_dx=2)
    cv.rect(33, 126, 46, 142, C("steel", 5))
    cv.frame(33, 126, 46, 142, C("kuro", 1))
    # Over-door warm lobby transom (y=127..130)
    cv.rect(34, 127, 45, 130, C("yellow", 5))
    cv.hline(34, 45, 130, C("cream", 4))
    cv.hline(34, 45, 131, C("steel", 4))
    # Glass sliding/revolving leaves (x=34..39 and x=40..45, y=132..141)
    for dx0, dx1 in ((34, 39), (40, 45)):
        cv.rect(dx0, 132, dx1, 141, C("glass", 3))
        cv.rect(dx0 + 1, 133, dx1 - 1, 136, C("cream", 5))
        cv.rect(dx0 + 1, 137, dx1 - 1, 140, C("cedar", 4))
        cv.set(dx0 + 1, 134, C("coolwhite", 5))
    cv.vline(39, 132, 141, C("steel", 4))
    cv.vline(40, 132, 141, C("kuro", 1))
    cv.vline(38, 135, 139, C("white", 6))
    cv.vline(41, 135, 139, C("white", 6))

    # Plinth & wide granite lobby threshold step (y=142..143)
    cv.hline(3, 76, 142, C("stone", 3))
    cv.hline(3, 76, 143, C("stone", 0))
    cv.rect(31, 142, 48, 143, C("stone", 6))
    cv.hline(31, 48, 143, C("stone", 4))

    cv.save(OUT_DIR / "mc-bld-kr-officetel-A.png")


# ==============================================================================
# 3. mc-bld-kr-laundry.png — 64x96 (4x6 tiles), door_dx=1, door_w=2 (x=16..47)
# ==============================================================================
def gen_laundry() -> None:
    cv = Canvas(64, 96)

    # Subtle right cast shadow
    cv.vline(62, 5, 94, C("kuro", 1))

    # --- Clean Grey Waterproofed Parapet Roof (y=2..25) ---
    cv.rect(2, 2, 61, 22, C("concrete", 4))
    cv.frame(2, 2, 61, 22, C("concrete", 0))
    cv.rect(3, 3, 60, 4, C("concrete", 5))
    cv.hline(3, 60, 3, C("concrete", 6))
    cv.rect(3, 3, 4, 21, C("concrete", 5))
    cv.rect(59, 3, 60, 21, C("concrete", 3))

    # Grey waterproofed deck (x=5..58, y=5..21) — dy=1 (y=16..21) kept clear!
    for y in range(5, 22):
        for x in range(5, 59):
            if (y - 5) % 6 == 0 or (x - 5) % 13 == 0:
                col = C("pavement", 2)
            else:
                col = C("pavement", 3 if (x + y) % 5 != 0 else 4)
            cv.set(x, y, col)

    # Stainless laundry drying rack in dy=0 (x=10..27, y=4..13)
    cv.rect(10, 12, 27, 13, C("pavement", 1))  # rack shadow
    cv.vline(10, 5, 12, C("steel", 5))
    cv.vline(26, 5, 12, C("steel", 5))
    cv.hline(10, 26, 5, C("steel", 6))
    cv.hline(10, 26, 8, C("steel", 4))
    # Hung white/pastel sheets & shirts drying on rack
    cv.rect(12, 6, 15, 10, C("white", 6))
    cv.hline(12, 15, 10, C("white", 4))
    cv.rect(17, 6, 20, 10, C("coolwhite", 4))
    cv.hline(17, 20, 10, C("coolwhite", 3))
    cv.rect(22, 6, 24, 9, C("pink", 5))

    # Compact rooftop exhaust vent along back edge in dy=0 (x=42..51, y=5..12)
    cv.rect(43, 6, 52, 13, C("pavement", 1))
    cv.rect(42, 5, 51, 11, C("steel", 4))
    cv.frame(42, 5, 51, 11, C("steel", 1))
    cv.hline(43, 50, 6, C("steel", 6))
    cv.hline(44, 49, 8, C("steel", 1))
    cv.hline(44, 49, 10, C("steel", 1))

    # Front parapet stone cornice (y=22..25)
    cv.hline(1, 62, 22, C("stone", 6))
    cv.hline(1, 62, 23, C("stone", 5))
    cv.hline(2, 61, 24, C("stone", 3))
    cv.hline(2, 61, 25, C("brick", 1))

    # --- 2F Warm Red-Brick Residential Facade (y=26..58) ---
    fill_brick_region(cv, 2, 26, 61, 58, dark_edge=True)
    cv.vline(2, 26, 58, C("brick", 0))
    cv.vline(61, 26, 58, C("brick", 0))
    # Stone corner quoin accents
    for qy in (28, 36, 44, 52):
        cv.rect(3, qy, 5, qy + 2, C("stone", 5))
        cv.rect(58, qy, 60, qy + 2, C("stone", 4))

    # Left 2F window with flowerbox & wrought-iron rail (x=8..26, y=31..48)
    # Right 2F window with balcony safety rail (x=37..55, y=31..48)
    for wi, (wx0, wx1) in enumerate(((8, 26), (37, 55))):
        # Stone lintel above window
        cv.hline(wx0 - 1, wx1 + 1, 30, C("stone", 5))
        # White vinyl sliding window frame
        cv.rect(wx0, 31, wx1, 48, C("steel", 1))
        cv.frame(wx0 + 1, 32, wx1 - 1, 47, C("white", 6))
        mid = (wx0 + wx1) // 2
        # Left & right sliding panes with cozy home curtains & sky reflection
        for px0, px1 in ((wx0 + 2, mid - 1), (mid + 1, wx1 - 2)):
            cv.rect(px0, 33, px1, 46, C("glass", 3))
            cv.rect(px0, 33, px1, 36, C("glass", 4))
            cv.set(px0 + 1, 35, C("coolwhite", 5))
            cv.set(px0 + 2, 34, C("coolwhite", 5))
            # Cozy warm interior curtain glow on inner side
            cv.vline(px0, 33, 45, C("cream", 5))
            cv.rect(px0 + 1, 41, px1, 46, C("cream", 4 if wi == 0 else 3))
        cv.vline(mid, 32, 47, C("white", 5))
        # Wrought-iron mini balcony rail across lower window (y=43..48)
        cv.hline(wx0, wx1, 43, C("kuro", 1))
        for rx in range(wx0 + 2, wx1, 3):
            cv.vline(rx, 44, 47, C("kuro", 1))
        cv.hline(wx0 - 1, wx1 + 1, 49, C("stone", 6))
        cv.hline(wx0, wx1, 50, C("stone", 3))

    # Cheerful flowerbox under left 2F window (x=9..25, y=49..53)
    for fx in range(9, 26):
        cv.set(fx, 49, C("foliage", 4 if fx % 2 == 0 else 5))
        cv.set(fx, 50, C("foliage", 3))
    for bx, bcol in ((11, C("pink", 4)), (15, C("yellow", 5)), (20, C("pink", 5)), (23, C("yellow", 4))):
        cv.set(bx, 48, bcol)
    cv.rect(9, 51, 25, 53, C("cedar", 3))
    cv.hline(9, 25, 51, C("cedar", 5))

    # --- 1F Laundry & Alteration Shopfront (y=59..95) ---
    # 9px Cobalt-Blue Signband (x=3..60, y=59..67): 세탁·수선
    cv.hline(2, 61, 58, C("stone", 2))
    cv.rect(3, 59, 60, 67, C("blue", 2))
    cv.frame(3, 59, 60, 67, C("white", 6))
    cv.hline(4, 59, 60, C("blue", 3))
    cv.hline(4, 59, 61, C("blue", 3))
    cv.hline(3, 60, 67, C("white", 4))
    # Cute wire coat-hanger icon (x=7..13, y=61..65)
    hanger = [
        "...#...",
        "..#.#..",
        ".#...#.",
        "#######",
    ]
    cv.bitmap(7, 61, hanger, fg=C("white", 6), shadow=C("blue", 0))
    draw_hangul_5px(cv, 17, 61, "세탁·수선", fg=C("white", 6), shadow=C("blue", 0), gap=1)

    # Crisp Cobalt-Blue & White Striped Canopy (x=2..61, y=68..73)
    for y in range(68, 74):
        for x in range(2, 62):
            stripe = ((x - 2) // 4) % 2 == 0
            if y < 71:
                col = C("blue", 4 if y == 68 else 3) if stripe else C("white", 6 if y == 68 else 5)
            elif y == 71:
                col = C("blue", 2) if stripe else C("white", 4)
            elif y == 72:
                col = C("blue", 2) if stripe else C("white", 5)
            else:
                # Scalloped awning valance
                if (x - 2) % 4 in (0, 3):
                    continue
                col = C("blue", 1) if stripe else C("white", 3)
            cv.set(x, y, col)
    cv.hline(2, 61, 74, C("tile", 1))

    # 1F Clean White-Tile Shopfront Frame + Classic Blue Mosaic Dado (y=75..95)
    cv.rect(2, 75, 61, 94, C("coolwhite", 4))
    cv.vline(2, 75, 94, C("tile", 0))
    cv.vline(61, 75, 94, C("tile", 0))
    for y in range(90, 95):
        for x in range(3, 61):
            col = C("tile", 3 if (x + y) % 2 == 0 else 4)
            if y == 90:
                col = C("coolwhite", 5)
            cv.set(x, y, col)

    # Left Showcase (x=5..19, y=77..89): Hung white/pastel dress shirts & trench coat
    cv.rect(5, 77, 19, 89, C("tile", 0))
    cv.rect(6, 78, 18, 88, C("tile", 1))
    cv.hline(7, 17, 79, C("yellow", 5))  # warm showcase tube light
    cv.hline(6, 18, 81, C("steel", 5))   # garment rack rod
    garments = [
        (7, 9, 82, 86, C("white", 6), C("coolwhite", 4)),
        (10, 12, 82, 86, C("coolwhite", 4), C("blue", 4)),
        (13, 15, 82, 88, C("cedar", 5), C("cedar", 3)),
        (16, 18, 82, 86, C("pink", 5), C("pink", 3)),
    ]
    for gx0, gx1, gy0, gy1, gmain, gshade in garments:
        cv.set((gx0 + gx1) // 2, 81, C("white", 6))
        cv.rect(gx0, gy0, gx1, gy1, gmain)
        cv.vline(gx1, gy0, gy1, gshade)

    # Wide Sliding Glass Entrance at x=20..43, y=78..95 (centered in door_dx=1, door_w=2 x=16..47)
    cv.rect(20, 77, 43, 94, C("steel", 5))
    cv.frame(20, 77, 43, 94, C("tile", 0))
    # Left & right sliding glass doors (x=22..31 and x=32..41)
    for dx0, dx1 in ((22, 31), (32, 41)):
        cv.rect(dx0, 78, dx1, 93, C("glass", 2))
        cv.rect(dx0, 78, dx1, 82, C("glass", 3))
        cv.rect(dx0 + 1, 79, dx1 - 1, 80, C("cream", 5))  # warm interior ceiling light
        cv.set(dx0 + 2, 83, C("coolwhite", 5))
        cv.set(dx0 + 3, 82, C("coolwhite", 5))
        # Blue safety push band across y=86
        cv.hline(dx0, dx1, 86, C("blue", 3))
        cv.rect(dx0, 90, dx1, 93, C("glass", 1))
    cv.vline(31, 78, 93, C("steel", 4))
    cv.vline(32, 78, 93, C("tile", 0))
    cv.vline(30, 84, 88, C("white", 6))
    cv.vline(33, 84, 88, C("white", 6))

    # Right Showcase (x=44..58, y=77..89): Drum washer + neatly folded pastel towels
    cv.rect(44, 77, 58, 89, C("tile", 0))
    cv.rect(45, 78, 57, 88, C("tile", 1))
    cv.hline(46, 56, 79, C("yellow", 5))
    # White front-load drum washer (x=46..51, y=81..88)
    cv.rect(46, 81, 51, 88, C("white", 6))
    cv.hline(46, 51, 82, C("blue", 4))
    cv.rect(47, 84, 50, 87, C("steel", 2))
    cv.rect(48, 85, 49, 86, C("glass", 4))
    # Stacked pastel folded laundry on counter (x=53..57, y=82..88)
    cv.hline(53, 56, 83, C("pink", 5))
    cv.hline(53, 56, 84, C("white", 6))
    cv.hline(53, 56, 85, C("coolwhite", 4))
    cv.rect(52, 86, 57, 88, C("cedar", 4))

    # Sky-blue laundry basket on right sidewalk (x=52..58, y=90..94)
    cv.hline(53, 57, 90, C("white", 6))
    cv.rect(52, 91, 58, 94, C("blue", 4))
    cv.hline(51, 59, 91, C("blue", 5))
    cv.vline(58, 92, 94, C("blue", 2))

    # Threshold step & ground contact (y=94..95)
    cv.hline(2, 61, 95, C("pavement", 0))
    cv.rect(18, 94, 45, 95, C("concrete", 5))
    cv.hline(18, 45, 94, C("concrete", 6))

    cv.save(OUT_DIR / "mc-bld-kr-laundry.png")


# ==============================================================================
# 4. mc-bld-kr-guardhouse.png — 48x64 (3x4 tiles), scenery pavilion
# ==============================================================================
def gen_guardhouse() -> None:
    cv = Canvas(48, 64)

    # --- 3/4 Dark Slate Hipped/Overhanging Roof (y=4..20, eaves x=1..46) ---
    for y in range(5, 19):
        t = y - 5  # 0..13
        lx = max(1, 10 - (t * 9) // 13)
        rx = min(46, 37 + (t * 9) // 13)
        for x in range(lx, rx + 1):
            if y == 5:
                col = C("kawara", 6)
            elif y == 6:
                col = C("kawara", 4)
            else:
                # Left hip slope brighter, front slope mid, right hip slope darker
                left_hip = 11 - (t * 8) // 13
                right_hip = 36 + (t * 8) // 13
                if x < left_hip:
                    col = C("kawara", 4 if y % 3 != 0 else 5)
                elif x > right_hip:
                    col = C("kawara", 2 if y % 3 != 0 else 1)
                elif x in (left_hip, right_hip):
                    col = C("kawara", 5 if x == left_hip else 2)
                else:
                    col = C("kawara", 3 if y % 3 != 0 else 2)
            if x in (lx, rx):
                col = C("kawara", 0)
            cv.set(x, y, col)

    # Overhanging roof fascia & eave shadow (x=1..46, y=18..20)
    cv.hline(1, 46, 18, C("kawara", 5))
    cv.hline(1, 46, 19, C("kawara", 2))
    cv.hline(2, 45, 20, C("kawara", 0))

    # Compact white AC condenser on upper-right roof slope (x=28..38, y=2..9)
    draw_ac_unit(cv, 28, 2, w=10, h=7)

    # --- Compact Booth Body (x=4..43, y=21..61, 40px body + 2px side shadow/eave) ---
    cv.vline(44, 21, 61, C("kuro", 1))
    fill_granite_region(cv, 4, 21, 43, 60, base_tone=5)
    cv.vline(4, 21, 60, C("stone", 1))
    cv.vline(43, 21, 60, C("stone", 1))

    # Neat small 8px navy plaque (x=11..36, y=21..28): 경비실
    cv.rect(11, 21, 36, 28, C("navy", 2))
    cv.frame(11, 21, 36, 28, C("navy", 0))
    cv.hline(12, 35, 21, C("blue", 4))
    draw_hangul_5px(cv, 14, 22, "경비실", fg=C("white", 6), shadow=None, gap=1)

    # Wrap-Around Corner Glass Booth Windows (y=30..46):
    # Left corner pane (x=5..9) + corner steel mullion (x=10) + front window (x=11..29)
    cv.rect(5, 30, 29, 46, C("steel", 1))
    # Left wrap-around glass
    for y in range(31, 46):
        for x in range(6, 10):
            col = C("glass", 3 if (x + y) % 5 == 0 else 2)
            cv.set(x, y, col)
    cv.vline(10, 30, 46, C("steel", 5))

    # Front booth interior (x=11..28, y=31..45): CCTV monitor + warm desk lamp + wooden desk!
    cv.rect(11, 31, 28, 45, C("kuro", 2))
    # CCTV 4-split monitor (x=12..18, y=34..39)
    cv.rect(12, 34, 18, 39, C("kuro", 0))
    cv.rect(13, 35, 14, 36, C("teal", 4))
    cv.rect(16, 35, 17, 36, C("green", 4))
    cv.rect(13, 38, 14, 38, C("glass", 5))
    cv.rect(16, 38, 17, 38, C("teal", 3))
    cv.vline(15, 39, 40, C("steel", 2))
    # Warm desk lamp & glowing ledger on right (x=22..27, y=35..40)
    cv.hline(23, 26, 35, C("yellow", 4))
    cv.hline(22, 27, 36, C("yellow", 5))
    cv.rect(23, 37, 26, 40, C("cream", 6))
    cv.vline(26, 37, 40, C("steel", 3))
    # Warm wooden guard counter (y=41..45)
    cv.rect(11, 41, 28, 45, C("cedar", 3))
    cv.hline(11, 28, 41, C("cedar", 5))
    # Center sliding window mullion + subtle top-left glass glint
    cv.vline(20, 31, 45, C("steel", 4))
    cv.set(12, 32, C("glass", 5))
    cv.set(13, 31, C("glass", 5))

    # Granite sill & lower warm red-brick wainscoting (x=5..29, y=47..59)
    cv.hline(4, 30, 47, C("stone", 6))
    cv.hline(5, 30, 48, C("stone", 4))
    fill_brick_region(cv, 5, 49, 29, 59)

    # Sliding Guard Door on right (x=31..41, y=30..59)
    cv.rect(31, 30, 41, 59, C("steel", 1))
    cv.rect(32, 31, 40, 58, C("steel", 3))
    cv.rect(33, 32, 39, 45, C("glass", 2))
    cv.set(34, 34, C("glass", 5))
    cv.set(35, 33, C("glass", 5))
    cv.rect(34, 40, 38, 44, C("cream", 3))  # warm interior glow through door glass
    cv.vline(33, 44, 47, C("white", 6))     # door handle
    for ky in range(48, 58, 2):
        cv.hline(33, 39, ky, C("steel", 4))

    # Stone base curb & sidewalk shadow (y=60..63)
    cv.rect(4, 60, 43, 61, C("stone", 3))
    cv.hline(31, 42, 60, C("stone", 6))
    cv.hline(3, 44, 62, C("pavement", 1))

    # Stacked parcel boxes on front-left (x=2..14, y=49..62)
    # Bottom-left larger parcel (x=2..9, y=55..62)
    cv.rect(2, 55, 9, 62, C("darkwood", 1))
    cv.rect(3, 56, 8, 57, C("cedar", 6))
    cv.rect(3, 58, 8, 61, C("cedar", 4))
    cv.vline(8, 58, 61, C("cedar", 3))
    cv.hline(4, 6, 59, C("white", 6))
    cv.set(6, 59, C("red", 3))
    # Bottom-right small parcel (x=9..14, y=57..62)
    cv.rect(9, 57, 14, 62, C("darkwood", 1))
    cv.hline(10, 13, 58, C("cedar", 6))
    cv.rect(10, 59, 13, 61, C("cedar", 4))
    cv.set(11, 60, C("white", 6))
    # Upper stacked parcel (x=3..9, y=49..55)
    cv.rect(3, 49, 9, 55, C("darkwood", 1))
    cv.hline(4, 8, 50, C("cedar", 6))
    cv.rect(4, 51, 8, 54, C("cedar", 5))
    cv.hline(5, 6, 52, C("white", 6))
    cv.set(7, 52, C("red", 3))

    # Orange safety cone on front-right (x=39..45, y=53..62)
    cone_rows = [
        "...#...",
        "..###..",
        "..www..",
        ".#####.",
        ".wwwww.",
        ".#####.",
        "#######",
    ]
    for dy, r in enumerate(cone_rows):
        for dx, ch in enumerate(r):
            if ch == ".":
                continue
            x = 39 + dx
            y = 54 + dy
            if ch == "w":
                col = C("white", 6 if dx <= 3 else 4)
            else:
                col = C("orange", 5 if dx <= 2 else (4 if dx <= 4 else 3))
            cv.set(x, y, col)
    cv.hline(39, 45, 61, C("orange", 2))
    cv.hline(39, 45, 62, C("kuro", 0))

    cv.save(OUT_DIR / "mc-bld-kr-guardhouse.png")


# ==============================================================================
# 5. mc-bld-kr-toilet.png — 64x64 (4x4 tiles), modern park cedar-louver pavilion
# ==============================================================================
def gen_toilet() -> None:
    cv = Canvas(64, 64)

    # Subtle right cast shadow
    cv.vline(61, 6, 61, C("kuro", 1))

    # --- Overhanging Zinc/Slate Butterfly Roof + Frosted Skylight (y=3..20) ---
    # Butterfly V-slope: outer wings y=3..17, gentle valley dipping to y=5 at center x=22..41
    for x in range(1, 62):
        dist_center = abs(x - 31)
        top_y = 3 if dist_center >= 18 else (4 if dist_center >= 10 else 5)
        for y in range(top_y, 18):
            if y == top_y:
                col = C("ibushi", 6)
            elif x in (1, 61):
                col = C("ibushi", 1)
            elif (x - 2) % 6 == 0:
                col = C("ibushi", 2)  # standing zinc seam
            elif (x - 2) % 6 == 1:
                col = C("ibushi", 5)  # seam highlight
            else:
                col = C("ibushi", 4 if y < 11 else 3)
            cv.set(x, y, col)

    # Central Frosted Skylight Strip (x=21..42, y=5..15)
    cv.rect(21, 5, 42, 15, C("steel", 2))
    cv.frame(21, 5, 42, 15, C("steel", 5))
    for si in range(4):
        sx0 = 23 + si * 5
        sx1 = sx0 + 3
        for y in range(6, 15):
            for x in range(sx0, sx1 + 1):
                if (x + y) % 4 == 0:
                    col = C("glass", 6)
                elif y < 10:
                    col = C("glass", 5)
                else:
                    col = C("glass", 4)
                cv.set(x, y, col)

    # Zinc fascia + warm cedar timber under-eave soffit (y=17..20)
    cv.hline(1, 62, 17, C("ibushi", 6))
    cv.hline(1, 62, 18, C("ibushi", 2))
    cv.hline(3, 60, 19, C("cedar", 4))
    cv.hline(4, 59, 20, C("wood", 0))

    # --- Pavilion Body: Clerestory + Vertical Cedar Louvers + Central Wash Alcove (y=21..58) ---
    cv.rect(4, 21, 59, 57, C("stone", 4))
    cv.vline(4, 21, 57, C("wood", 0))
    cv.vline(59, 21, 57, C("wood", 0))

    # Continuous frosted clerestory transom strip (x=5..58, y=21..24)
    cv.rect(5, 21, 58, 24, C("steel", 1))
    for cx in range(6, 58, 6):
        cv.rect(cx, 22, min(57, cx + 4), 23, C("glass", 5))
        cv.hline(cx, min(57, cx + 4), 23, C("glass", 3))

    # Left (x=5..17) & Right (x=46..58) Vertical Cedar Timber Slat Louver Screens (y=25..53)
    for lx0, lx1 in ((5, 17), (46, 58)):
        cv.hline(lx0, lx1, 25, C("cedar", 3))
        cv.hline(lx0, lx1, 53, C("cedar", 2))
        for y in range(26, 53):
            for x in range(lx0, lx1 + 1):
                if (x - lx0) % 2 == 0:
                    col = C("cedar", 5 if y < 38 else 4)
                else:
                    col = C("wood", 2 if y < 44 else 1)
                cv.set(x, y, col)

    # Warm architectural sconce lights on outer louver wings
    for sx in (11, 52):
        # Soft warm sconce light cone on cedar slats
        for dy in range(1, 5):
            for dx in range(-1, 2):
                if (sx + dx - 5) % 2 == 0:
                    cv.set(sx + dx, 29 + dy, C("cedar", 6))
        cv.rect(sx - 1, 27, sx + 1, 29, C("kuro", 1))
        cv.set(sx, 29, C("yellow", 5))

    # Minimalist 5x7 backing plates with 3x5 Male (blue) & Female (red) icons!
    # Left Male icon plaque at x=9..13, y=36..42
    cv.rect(9, 36, 13, 42, C("white", 6))
    cv.hline(9, 13, 42, C("stone", 3))
    male_3x5 = [
        ".#.",
        "###",
        "###",
        "#.#",
        "#.#",
    ]
    cv.bitmap(10, 37, male_3x5, fg=C("blue", 3))
    cv.set(11, 37, C("blue", 4))

    # Right Female icon plaque at x=50..54, y=36..42
    cv.rect(50, 36, 54, 42, C("white", 6))
    cv.hline(50, 54, 42, C("stone", 3))
    female_3x5 = [
        ".#.",
        ".#.",
        "###",
        "###",
        "#.#",
    ]
    cv.bitmap(51, 37, female_3x5, fg=C("red", 3))
    cv.set(52, 37, C("red", 4))

    # Discrete Left (x=18..25) & Right (x=38..45) Recessed Entrances (y=25..54)
    for ex0, ex1, is_left in ((18, 25, True), (38, 45, False)):
        cv.rect(ex0, 25, ex1, 54, C("kuro", 1))
        # Warm overhead vestibule ceiling glow
        cv.hline(ex0 + 2, ex1 - 2, 26, C("yellow", 5))
        cv.hline(ex0 + 1, ex1 - 1, 27, C("cream", 4))
        # Inner cedar privacy baffle wall visible inside recess
        bx0, bx1 = (ex0 + 2, ex1 - 1) if is_left else (ex0 + 1, ex1 - 2)
        for y in range(28, 54):
            for x in range(bx0, bx1 + 1):
                cv.set(x, y, C("cedar", 2 if (x + y) % 2 == 0 else 1))
        cv.vline(ex0, 25, 54, C("wood", 0))
        cv.vline(ex1, 25, 54, C("wood", 0))

    # Central Open Hand-Washing Alcove (x=26..37, y=25..54)
    cv.rect(26, 25, 37, 54, C("stone", 4))
    cv.vline(26, 25, 54, C("stone", 2))
    cv.vline(37, 25, 54, C("stone", 2))
    # Backlit vanity mirror (x=28..35, y=28..37)
    cv.hline(28, 35, 27, C("yellow", 5))
    cv.rect(28, 28, 35, 37, C("steel", 2))
    for y in range(29, 37):
        for x in range(29, 35):
            col = C("glass", 5 if (x + y) % 4 == 0 else 4)
            cv.set(x, y, col)
    cv.hline(28, 35, 38, C("yellow", 4))
    # Granite double washbasin counter + silver faucets (y=40..43)
    cv.set(30, 39, C("steel", 6))
    cv.set(33, 39, C("steel", 6))
    cv.rect(27, 40, 36, 42, C("stone", 6))
    cv.hline(27, 36, 42, C("stone", 4))
    # Warm cedar vanity slat apron + tiny center planter (y=43..54)
    for y in range(43, 54):
        for x in range(27, 37):
            cv.set(x, y, C("cedar", 3 if x % 2 == 0 else 2))

    # Outer Granite Planters + Honed Light-Granite Plinth & Accessible Step (y=51..62)
    for px0, px1 in ((4, 16), (47, 59)):
        for fx in range(px0 + 1, px1):
            cv.set(fx, 51, C("foliage", 5 if fx % 2 == 0 else 4))
            cv.set(fx, 52, C("foliage", 4 if fx % 3 != 0 else 3))
            cv.set(fx, 53, C("foliage", 2))
        cv.set(px0 + 4, 51, C("white", 6))
        cv.set(px1 - 4, 52, C("yellow", 5))
        cv.rect(px0, 54, px1, 60, C("stone", 5))
        cv.hline(px0, px1, 54, C("stone", 6))
        cv.frame(px0, 54, px1, 60, C("stone", 1))

    # Paved granite threshold step across center (x=17..46, y=55..61)
    cv.rect(17, 55, 46, 57, C("stone", 5))
    cv.hline(17, 46, 55, C("stone", 6))
    # Yellow tactile braille paving blocks at left/right entrances
    cv.hline(20, 23, 56, C("yellow", 4))
    cv.hline(40, 43, 56, C("yellow", 4))
    cv.rect(16, 58, 47, 60, C("stone", 4))
    cv.hline(16, 47, 58, C("stone", 6))
    cv.hline(4, 59, 61, C("pavement", 1))
    cv.hline(15, 48, 62, C("pavement", 0))

    cv.save(OUT_DIR / "mc-bld-kr-toilet.png")


# ==============================================================================
# 6. mc-bld-kr-lotto.png — 64x80 (4x5 tiles), door_dx=2, door_w=1 (x=32..47)
# ==============================================================================
def gen_lotto() -> None:
    cv = Canvas(64, 80)

    # Subtle right cast shadow
    cv.vline(62, 5, 78, C("kuro", 1))

    # --- Tall Parapet Roof with Recessed Gravel/Tar Deck (y=2..23) ---
    cv.rect(2, 2, 61, 20, C("concrete", 4))
    cv.frame(2, 2, 61, 20, C("concrete", 0))
    cv.rect(3, 3, 60, 4, C("concrete", 5))
    cv.hline(3, 60, 3, C("concrete", 6))
    cv.rect(3, 3, 4, 19, C("concrete", 5))
    cv.rect(59, 3, 60, 19, C("concrete", 3))

    # Recessed tar/gravel deck (x=5..58, y=5..19)
    for y in range(5, 20):
        for x in range(5, 59):
            if (y - 5) % 5 == 0 or (x - 5) % 14 == 0:
                col = C("asphalt", 2)
            else:
                h = (x * 11 + y * 7) % 8
                col = C("asphalt", 4 if h == 0 else (3 if h < 5 else 2))
            cv.set(x, y, col)

    # Small round satellite dish on left roof (x=11..20, y=4..14)
    cv.rect(13, 12, 20, 14, C("asphalt", 1))
    cv.vline(15, 10, 13, C("steel", 2))
    cv.hline(13, 17, 13, C("steel", 3))
    dish_rows = [
        "..#####..",
        ".#######.",
        "#########",
        "#########",
        ".#######.",
        "..#####..",
    ]
    for dy, r in enumerate(dish_rows):
        for dx, ch in enumerate(r):
            if ch == "#":
                col = C("coolwhite", 5 if (dx + dy) < 5 else (4 if (dx + dy) < 9 else 3))
                cv.set(11 + dx, 4 + dy, col)
    cv.set(17, 7, C("steel", 2))  # LNB feed horn
    cv.set(16, 8, C("steel", 3))

    # Compact rooftop AC condenser on right roof (x=39..50, y=5..13)
    draw_ac_unit(cv, 39, 5, w=11, h=8)
    cv.hline(50, 52, 10, C("cedar", 4))

    # Front parapet cornice (y=20..23)
    cv.hline(1, 62, 20, C("concrete", 6))
    cv.hline(1, 62, 21, C("concrete", 4))
    cv.hline(2, 61, 22, C("concrete", 2))
    cv.hline(2, 61, 23, C("concrete", 0))

    # --- Clean Warm Tile Upper Fascia (y=24..34) ---
    fill_granite_region(cv, 2, 24, 61, 34, base_tone=5)
    cv.vline(2, 24, 34, C("stone", 1))
    cv.vline(61, 24, 34, C("stone", 1))
    cv.hline(3, 60, 33, C("stone", 6))
    cv.hline(2, 61, 34, C("stone", 2))

    # --- Restrained 9px Royal-Blue & Gold Signboard (x=3..60, y=35..43) ---
    cv.rect(3, 35, 60, 43, C("blue", 2))
    cv.hline(3, 60, 35, C("yellow", 5))
    cv.hline(3, 60, 43, C("yellow", 3))
    cv.vline(3, 35, 43, C("yellow", 4))
    cv.vline(60, 35, 43, C("yellow", 2))
    cv.hline(4, 59, 36, C("blue", 3))
    cv.hline(4, 59, 41, C("blue", 1))
    cv.hline(4, 59, 42, C("blue", 1))

    # Tiny four-leaf clover emblem (x=9..15, y=36..42)
    clover = [
        ".##.##.",
        "#######",
        ".#####.",
        "#######",
        ".##.##.",
        "...#...",
    ]
    for dy, r in enumerate(clover):
        for dx, ch in enumerate(r):
            if ch == "#":
                if dy == 5:
                    col = C("foliage", 3)
                elif (dx < 3 and dy < 2) or (dx == 3 and dy == 2):
                    col = C("foliage", 6)
                else:
                    col = C("foliage", 5 if (dx + dy) % 2 == 0 else 4)
                cv.set(9 + dx, 36 + dy, col)

    # Crisp 6px-high 복권 lettering (x=21..34, y=36..41) + subtle gold lucky badge
    cv.bitmap(21, 36, GLYPHS_5PX["복"], fg=C("yellow", 5), shadow=C("blue", 0))
    cv.bitmap(29, 36, GLYPHS_5PX["권6"], fg=C("yellow", 5), shadow=C("blue", 0))
    # Minimalist lotto ball accent trio on right of sign (yellow, blue-white, red)
    for bx, bcol in ((41, C("yellow", 4)), (46, C("white", 6)), (51, C("orange", 4))):
        cv.rect(bx, 38, bx + 2, 40, bcol)
        cv.set(bx, 38, C("white", 6))

    # Slim gold/blue transom eave trim (y=44..47)
    cv.hline(2, 61, 44, C("blue", 0))
    cv.hline(2, 61, 45, C("yellow", 4))
    cv.hline(2, 61, 46, C("blue", 3))
    cv.hline(2, 61, 47, C("steel", 1))

    # --- 1F Storefront (y=48..79) ---
    cv.rect(2, 48, 61, 78, C("coolwhite", 5))
    cv.vline(2, 48, 78, C("steel", 1))
    cv.vline(61, 48, 78, C("steel", 1))
    # Royal-blue ceramic base dado (y=72..78)
    for y in range(72, 79):
        for x in range(3, 61):
            col = C("blue", 2 if (x + y) % 2 == 0 else 1)
            if y == 72:
                col = C("blue", 3)
            cv.set(x, y, col)

    # Left Showcase Window (x=6..30, y=51..71): Lottery draw board + warm interior counter
    cv.rect(6, 51, 30, 71, C("steel", 1))
    cv.rect(7, 52, 29, 70, C("cream", 5))
    cv.hline(7, 29, 52, C("yellow", 5))
    # Weekly lottery draw board (x=8..17, y=55..68)
    cv.rect(8, 55, 17, 68, C("white", 6))
    cv.frame(8, 55, 17, 68, C("steel", 3))
    cv.rect(9, 56, 16, 57, C("red", 3))
    ball_cols = [C("yellow", 4), C("blue", 3), C("red", 3), C("green", 3)]
    for ry, by in enumerate((59, 62, 65)):
        for bi in range(4):
            cv.set(9 + bi * 2, by, ball_cols[(bi + ry) % 4])
            cv.set(10 + bi * 2, by + 1, C("white", 4))
    # Right half of showcase: warm wood counter + terminal + golden lucky charm (x=19..28)
    cv.rect(19, 53, 28, 64, C("cream", 4))
    cv.rect(20, 59, 24, 63, C("kuro", 1))
    cv.rect(21, 60, 23, 62, C("teal", 4))  # lotto terminal screen
    cv.rect(26, 61, 27, 63, C("yellow", 4))  # lucky golden charm
    cv.rect(19, 64, 28, 70, C("cedar", 4))
    cv.hline(19, 28, 64, C("cedar", 6))
    cv.vline(18, 52, 70, C("steel", 3))

    # Right Glass Door at door_dx=2, door_w=1 (x=34..46, y=62..79, with glazed transom y=51..61)
    cv.rect(34, 51, 46, 78, C("steel", 4))
    cv.frame(34, 51, 46, 78, C("steel", 0))
    # Over-door warm transom window (y=52..60)
    cv.rect(35, 52, 45, 60, C("glass", 3))
    cv.rect(36, 53, 44, 56, C("yellow", 4))
    cv.hline(34, 46, 61, C("steel", 5))
    # Main glass entrance door leaf (x=34..46, y=62..78)
    cv.rect(35, 62, 45, 77, C("glass", 2))
    cv.rect(36, 63, 44, 67, C("cream", 4))  # warm interior glow through door
    cv.set(36, 65, C("coolwhite", 5))
    cv.set(37, 64, C("coolwhite", 5))
    cv.hline(35, 45, 70, C("blue", 3))       # push bar band
    cv.vline(36, 68, 72, C("white", 6))     # door pull handle
    cv.rect(35, 75, 45, 77, C("steel", 3))

    # Far-right kiosk ticket window (x=49..58, y=51..68)
    cv.rect(49, 51, 58, 68, C("steel", 1))
    cv.rect(50, 52, 57, 67, C("tile", 1))
    cv.hline(51, 56, 53, C("yellow", 5))
    for ty, tcol in ((56, C("yellow", 4)), (59, C("orange", 4)), (62, C("green", 4)), (65, C("pink", 4))):
        cv.hline(51, 53, ty, tcol)
        cv.hline(54, 56, ty, C("coolwhite", 5))

    # Small Sidewalk A-Frame Stand on front-right (x=50..58, y=67..78)
    cv.vline(58, 68, 78, C("wood", 1))
    cv.rect(50, 67, 57, 76, C("yellow", 4))
    cv.frame(50, 67, 57, 76, C("wood", 2))
    cv.hline(51, 56, 68, C("red", 3))
    cv.hline(51, 56, 69, C("red", 3))
    cv.hline(52, 55, 71, C("white", 6))
    cv.hline(51, 56, 73, C("blue", 2))
    cv.hline(52, 55, 74, C("red", 3))
    cv.set(50, 77, C("wood", 1))
    cv.set(57, 77, C("wood", 1))
    cv.set(58, 77, C("wood", 0))

    # Ground threshold step at door_dx=2 (x=32..47, y=78..79) & curb line
    cv.hline(2, 61, 79, C("pavement", 0))
    cv.rect(32, 78, 47, 79, C("stone", 6))
    cv.hline(32, 47, 79, C("stone", 4))
    cv.hline(50, 59, 78, C("pavement", 1))

    cv.save(OUT_DIR / "mc-bld-kr-lotto.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_sangga3_a()
    gen_officetel_a()
    gen_laundry()
    gen_guardhouse()
    gen_toilet()
    gen_lotto()
    print(f"Generated 6 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
