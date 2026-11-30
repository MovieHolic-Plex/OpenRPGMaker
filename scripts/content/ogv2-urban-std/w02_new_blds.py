#!/usr/bin/env python3
"""
Pure 1-Pass Pixel-Art Generator — Wave 02 Korean Urban Buildings (ogv2-urban-std-v2)
Generates 4 Korean city building facades locked strictly to fable-city.json:
  1. mc-bld-kr-olive.png       (64x96,  4x6, door_dx=1, door_w=2)
  2. mc-bld-kr-vet.png         (64x96,  4x6, door_dx=1, door_w=2)
  3. mc-bld-kr-bookcafe.png    (80x112, 5x7, door_dx=2, door_w=1)
  4. mc-bld-kr-firestation.png (96x112, 6x7, door_dx=4, door_w=1)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-urban-std-v2/pieces"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_palette(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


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
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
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
        sub: tuple[int, int, int, int] | None = None,
        shadow: tuple[int, int, int, int] | None = None,
    ) -> int:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch in ("#", "s"):
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow)
        w = 0
        for dy, row in enumerate(rows):
            w = max(w, len(row))
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set(x0 + dx, y0 + dy, fg)
                elif ch == "s" and sub is not None:
                    self.set(x0 + dx, y0 + dy, sub)
        return w

    def save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r, g, b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, format="PNG")


# Hand-crafted 7px/8px miniature Hangul & numeric glyphs (zero touching horizontal blobs)
GLYPHS_7: dict[str, list[str]] = {
    "뷰": [
        ".#..#.",
        ".####.",
        ".#..#.",
        ".####.",
        "......",
        "######",
        ".#..#.",
    ],
    "티": [
        "###.#",
        "#...#",
        "###.#",
        "#...#",
        "###.#",
        "....#",
        "....#",
    ],
    "·": [
        "..",
        "..",
        "..",
        "##",
        "..",
        "..",
        "..",
    ],
    "생": [
        ".#..#.#",
        ".#..###",
        "#.#.#.#",
        ".......",
        "..###..",
        ".#...#.",
        "..###..",
    ],
    "활": [
        ".##..#.",
        "#..#.##",
        "####.#.",
        "...###.",
        ".####..",
        ".#.....",
        ".#####.",
    ],
    "동": [
        ".####.",
        ".#....",
        ".####.",
        "..s...",
        "######",
        ".#..#.",
        "..##..",
    ],
    "물": [
        ".####.",
        ".#..#.",
        ".ssss.",
        "######",
        "..###.",
        ".###..",
        ".####.",
    ],
    "병": [
        "#.#...#",
        "###.###",
        "#.#...#",
        "###.###",
        "...###.",
        "..#...#",
        "...###.",
    ],
    "원": [
        ".##...#",
        "#..#..#",
        ".##..##",
        "#####.#",
        "..#...#",
        ".#.....",
        ".#####.",
    ],
    "1": [
        ".##",
        "###",
        ".##",
        ".##",
        ".##",
        ".##",
        "###",
    ],
    "9": [
        ".###.",
        "#...#",
        "#...#",
        ".####",
        "....#",
        "#...#",
        ".###.",
    ],
    "안": [
        ".##.#.",
        "#..###",
        ".##.#.",
        "....#.",
        ".#....",
        ".#....",
        ".####.",
    ],
    "전": [
        "####.#",
        ".##..#",
        ".##.##",
        "#..#.#",
        "....#.",
        ".#....",
        ".####.",
    ],
    "센": [
        ".#..#.#",
        ".#.##.#",
        "#.#.#.#",
        "#.#.#.#",
        "......#",
        ".#.....",
        ".#####.",
    ],
    "터": [
        "###..#",
        "#....#",
        "###.##",
        "#....#",
        "###..#",
        ".....#",
        ".....#",
    ],
}

GLYPHS_6_BOOK: dict[str, list[str]] = {
    "독": [
        ".####.",
        ".#....",
        ".ssss.",
        "######",
        "..###.",
        "....#.",
    ],
    "립": [
        "###..#",
        "..#..#",
        "###..#",
        "#....#",
        ".ssss#",
        ".####.",
    ],
    "서": [
        ".#...#",
        ".#...#",
        ".#.###",
        "#.#..#",
        "#.#..#",
        ".....#",
    ],
    "점": [
        "####.#",
        ".##.##",
        "#..#.#",
        ".####.",
        ".#..#.",
        ".####.",
    ],
}


def draw_ac_unit(cv: Canvas, x0: int, y0: int, w: int = 9, h: int = 7) -> None:
    """Compact rooftop AC condenser with circular fan grille & status LED."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    # Drop shadow
    cv.rect(x0 + 1, y0 + 1, x1 + 1, y1 + 1, C("asphalt", 1))
    # Outer housing
    cv.frame(x0, y0, x1, y1, C("steel", 1))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C("coolwhite", 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("coolwhite", 5))
    # Circular fan grille on left
    gx0, gy0 = x0 + 2, y0 + 2
    cv.rect(gx0, gy0, gx0 + 3, gy0 + 3, C("kuro", 0))
    cv.set(gx0, gy0, C("coolwhite", 3))
    cv.set(gx0 + 3, gy0, C("coolwhite", 3))
    cv.set(gx0, gy0 + 3, C("coolwhite", 3))
    cv.set(gx0 + 3, gy0 + 3, C("coolwhite", 3))
    cv.set(gx0 + 1, gy0 + 1, C("steel", 4))
    cv.set(gx0 + 2, gy0 + 2, C("steel", 3))
    # Louver slots & LED on right
    if w >= 9:
        cv.set(x1 - 2, y0 + 2, C("green", 4))
        cv.set(x1 - 2, y0 + 4, C("steel", 2))
        cv.set(x1 - 2, y0 + 5, C("steel", 2))


def draw_foliage_cluster(cv: Canvas, cx: int, cy: int, rx: int, ry: int, mint: bool = False) -> None:
    """Clustered pixel foliage tuft (no smooth circles)."""
    ramp = "green" if mint else "foliage"
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = abs(dx) * 2 + abs(dy) * 3
            n = ((dx * 7 + dy * 13) % 5) - 2
            if d + n <= rx * 2 + 1:
                if dy < 0 and dx <= 0:
                    sh = 5 if not mint else 4
                elif dy < 0:
                    sh = 4 if not mint else 3
                elif dy == 0:
                    sh = 3 if (dx + dy) % 2 == 0 else 4
                else:
                    sh = 2
                cv.set(cx + dx, cy + dy, C(ramp, sh))


# ==============================================================================
# 1. mc-bld-kr-olive.png — 64x96 (4x6 tiles), door_dx=1, door_w=2 (x=16..47)
# ==============================================================================
def build_kr_olive() -> None:
    cv = Canvas(64, 96)

    # Right 3/4 building side shadow strip
    cv.rect(60, 5, 61, 93, C("kuro", 0))
    cv.vline(60, 6, 92, C("kuro", 1))

    # --- ROOFTOP (y=1..25, ~26% top depth) ---
    # Perimeter parapet wall & recessed membrane roof slab
    cv.frame(2, 3, 59, 23, C("kuro", 0))
    cv.hline(3, 58, 3, C("kuro", 6))
    cv.hline(3, 58, 4, C("kuro", 4))
    cv.hline(4, 57, 5, C("kuro", 1))
    cv.rect(3, 4, 4, 22, C("kuro", 5))
    cv.rect(57, 4, 58, 22, C("kuro", 4))

    # Recessed roof slab with subtle expansion joints
    for y in range(6, 23):
        for x in range(5, 57):
            if (x - 5) % 13 == 0 or (y - 6) % 8 == 0:
                cv.set(x, y, C("kuro", 1))
            else:
                sh = 2 if (x * 3 + y * 5) % 7 != 0 else 3
                cv.set(x, y, C("kuro", sh))

    # Rooftop stair bulkhead on top-left (x=5..17, y=1..14)
    cv.rect(6, 3, 19, 15, C("asphalt", 1))  # cast shadow
    cv.rect(4, 1, 18, 2, C("kuro", 6))
    cv.frame(4, 1, 18, 2, C("kuro", 0))
    cv.hline(5, 17, 1, C("kuro", 7))
    cv.rect(5, 3, 17, 14, C("kuro", 3))
    cv.frame(5, 3, 17, 14, C("kuro", 0))
    cv.vline(6, 4, 13, C("kuro", 4))
    # Metal access door + mint indicator
    cv.rect(11, 6, 15, 13, C("steel", 2))
    cv.frame(11, 6, 15, 13, C("kuro", 0))
    cv.set(14, 9, C("coolwhite", 5))
    cv.set(8, 6, C("green", 4))
    cv.hline(7, 9, 8, C("kuro", 1))
    cv.hline(7, 9, 10, C("kuro", 1))

    # Clean architectural skylight (x=21..35, y=11..19)
    cv.rect(22, 12, 36, 20, C("kuro", 1))
    cv.frame(21, 11, 35, 19, C("steel", 1))
    cv.frame(22, 12, 34, 18, C("steel", 5))
    for y in range(13, 18):
        for x in range(23, 34):
            d = (x - 23) + (y - 13)
            if x == 28:
                cv.set(x, y, C("steel", 3))
            elif d in (2, 3, 7):
                cv.set(x, y, C("glass", 6))
            elif d < 5:
                cv.set(x, y, C("glass", 4))
            else:
                cv.set(x, y, C("glass", 2))

    # Twin compact AC units along back parapet (x=38..46, x=48..56)
    draw_ac_unit(cv, 38, 6, 9, 7)
    draw_ac_unit(cv, 48, 6, 9, 7)
    # Conduit pipe connecting AC units
    cv.hline(38, 55, 15, C("steel", 3))
    cv.hline(38, 55, 16, C("kuro", 1))

    # Front parapet cornice with signature mint-olive trim (y=23..26)
    cv.rect(1, 23, 60, 26, C("kuro", 0))
    cv.hline(2, 59, 23, C("kuro", 7))
    cv.hline(2, 59, 24, C("foliage", 5))
    cv.hline(2, 59, 25, C("green", 3))
    cv.hline(2, 59, 26, C("kuro", 1))

    # --- 2F SLEEK CHARCOAL & MINT STUDIO FACADE (y=27..57) ---
    cv.rect(2, 27, 59, 57, C("kuro", 3))
    cv.vline(2, 27, 57, C("kuro", 0))
    cv.vline(59, 27, 57, C("kuro", 0))
    # Fluted charcoal pilasters between windows
    for px in (3, 4, 5, 21, 22, 39, 40, 56, 57, 58):
        shade = 4 if px in (3, 21, 39, 56) else (2 if px in (5, 22, 40, 58) else 3)
        cv.vline(px, 27, 57, C("kuro", shade))
    # Mint architectural vertical accent pins on outer pilasters
    cv.vline(4, 29, 55, C("green", 3))
    cv.vline(57, 29, 55, C("green", 3))

    # 3 Studio arched/chamfered windows (x=7..19, 24..37, 42..54, y=29..52)
    win_spans = [(7, 19), (24, 37), (42, 54)]
    for wx0, wx1 in win_spans:
        # Frame with sleek chamfered upper corners
        cv.rect(wx0, 29, wx1, 52, C("kuro", 0))
        cv.set(wx0, 29, C("kuro", 3))
        cv.set(wx1, 29, C("kuro", 3))
        cv.hline(wx0 + 1, wx1 - 1, 29, C("steel", 5))
        cv.vline(wx0, 30, 51, C("steel", 4))
        cv.vline(wx1, 30, 51, C("steel", 3))

        # Warm lit studio interior
        ix0, ix1 = wx0 + 1, wx1 - 1
        cv.rect(ix0, 30, ix1, 38, C("cream", 5))
        cv.rect(ix0, 39, ix1, 51, C("cream", 4))
        # Subtle glass reflection in top-left corner (never X lines)
        cv.set(ix0 + 1, 31, C("white", 6))
        cv.set(ix0 + 2, 31, C("cream", 6))
        cv.set(ix0 + 1, 32, C("cream", 6))

        # Warm pendant lamp
        mid_x = (ix0 + ix1) // 2
        cv.vline(mid_x, 30, 33, C("kuro", 2))
        cv.hline(mid_x - 1, mid_x + 1, 34, C("green", 3))
        cv.hline(mid_x - 1, mid_x + 1, 35, C("yellow", 5))
        cv.set(mid_x, 36, C("cream", 6))

        # Studio cosmetics display shelf & round mirror silhouette inside 2F
        cv.hline(ix0 + 1, ix1 - 1, 46, C("wood", 4))
        cv.rect(ix0 + 2, 47, ix1 - 2, 51, C("cream", 3))
        cv.set(ix0 + 2, 44, C("pink", 4))
        cv.set(ix0 + 2, 45, C("pink", 3))
        cv.set(ix0 + 4, 44, C("teal", 4))
        cv.set(ix0 + 4, 45, C("teal", 3))
        cv.set(ix1 - 2, 44, C("foliage", 5))
        cv.set(ix1 - 2, 45, C("foliage", 4))
        # Slender horizontal transom mullion
        cv.hline(ix0, ix1, 40, C("kuro", 1))

        # Window planter box strip (y=53..56)
        cv.rect(wx0 - 1, 54, wx1 + 1, 56, C("kuro", 1))
        cv.hline(wx0 - 1, wx1 + 1, 54, C("kuro", 4))
        for fx in range(wx0, wx1 + 1, 3):
            draw_foliage_cluster(cv, fx + 1, 53, 2, 1, mint=(fx % 2 == 0))
        cv.set(wx0 + 3, 52, C("white", 6))
        cv.set(wx1 - 3, 52, C("pink", 5))

    # --- 9px FASCIA SIGNBOARD BAND (y=58..66, exact 9px) ---
    cv.rect(2, 58, 59, 66, C("kuro", 1))
    cv.vline(2, 58, 66, C("kuro", 0))
    cv.vline(59, 58, 66, C("kuro", 0))
    cv.vline(3, 58, 66, C("foliage", 5))
    cv.vline(58, 58, 66, C("green", 4))

    # Olive-leaf + sparkle emblem on left (x=7..14, y=59..65)
    leaf_rows = [
        "....#..",
        "..###.#",
        ".####..",
        ".###...",
        "##.#...",
        "#......",
    ]
    cv.bitmap(7, 59, leaf_rows, C("foliage", 6))
    cv.set(9, 61, C("green", 4))
    cv.set(10, 62, C("green", 3))
    # Tiny golden-mint sparkle
    cv.set(13, 59, C("yellow", 5))
    cv.set(12, 60, C("white", 6))
    cv.set(13, 60, C("yellow", 5))
    cv.set(14, 60, C("white", 6))
    cv.set(13, 61, C("yellow", 5))

    # Crisp miniature "뷰티·생활" glyphs (y=59..65, 1px dark margin above & below)
    tx = 18
    for ch in ("뷰", "티", "·", "생", "활"):
        w = cv.bitmap(tx, 59, GLYPHS_7[ch], C("white", 6), sub=C("coolwhite", 4), shadow=C("kuro", 0))
        tx += w + 1

    # --- MINT-OLIVE ARCHITECTURAL CANOPY (y=67..72) ---
    cv.hline(2, 59, 67, C("foliage", 5))
    for y in range(68, 72):
        for x in range(1, 61):
            stripe = ((x - 1) // 4) % 2 == 0
            if y == 71:
                cv.set(x, y, C("white", 5) if not stripe else C("foliage", 5))
            else:
                cv.set(x, y, C("green", 4 if y < 70 else 3) if stripe else C("foliage", 5 if y < 70 else 4))
    cv.vline(1, 68, 71, C("green", 1))
    cv.vline(60, 68, 71, C("green", 1))
    cv.hline(2, 59, 72, C("kuro", 0))  # canopy cast shadow

    # --- 1F BRIGHT H&B STOREFRONT & DOUBLE GLASS DOOR (y=73..95) ---
    cv.rect(2, 73, 59, 93, C("kuro", 2))
    cv.vline(2, 73, 94, C("kuro", 0))
    cv.vline(59, 73, 94, C("kuro", 0))
    cv.vline(3, 73, 92, C("kuro", 4))
    cv.vline(58, 73, 92, C("kuro", 3))

    # Left warm-lit cosmetics showcase window (x=5..18, y=74..90)
    cv.frame(5, 74, 18, 90, C("kuro", 0))
    cv.rect(6, 75, 17, 89, C("cream", 6))
    cv.hline(6, 17, 75, C("yellow", 5))  # bright downlight bar
    cv.set(7, 77, C("white", 6))
    cv.set(8, 77, C("white", 6))
    # Cosmetics island shelves with colorful bottles
    cv.hline(7, 16, 82, C("white", 4))
    cv.rect(7, 86, 16, 89, C("wood", 5))
    cv.hline(7, 16, 86, C("cedar", 6))
    # Bottles on upper & lower shelves
    cv.rect(8, 79, 9, 81, C("pink", 4))
    cv.rect(11, 79, 12, 81, C("teal", 4))
    cv.rect(14, 78, 15, 81, C("yellow", 4))
    cv.set(8, 84, C("green", 4))
    cv.set(9, 85, C("green", 3))
    cv.set(11, 84, C("pink", 3))
    cv.set(12, 85, C("pink", 4))
    cv.set(14, 84, C("teal", 3))
    cv.set(15, 85, C("teal", 4))

    # Right warm-lit cosmetics showcase window (x=45..57, y=74..90)
    cv.frame(45, 74, 57, 90, C("kuro", 0))
    cv.rect(46, 75, 56, 89, C("cream", 6))
    cv.hline(46, 56, 75, C("yellow", 5))
    cv.hline(47, 55, 81, C("white", 4))
    cv.hline(47, 55, 86, C("white", 4))
    cv.rect(47, 87, 55, 89, C("foliage", 4))
    for bx, col in ((48, C("pink", 4)), (50, C("yellow", 4)), (52, C("teal", 4)), (54, C("green", 4))):
        cv.vline(bx, 78, 80, col)
        cv.vline(bx, 83, 85, col)

    # Sleek sidewalk promo standee at far right (x=51..56, y=85..94 — outside x=16..47 door!)
    cv.rect(51, 85, 56, 93, C("kuro", 1))
    cv.rect(52, 86, 55, 91, C("white", 6))
    cv.hline(52, 55, 86, C("foliage", 5))
    cv.rect(53, 88, 54, 89, C("pink", 4))
    cv.set(51, 94, C("kuro", 1))
    cv.set(56, 94, C("kuro", 1))

    # Center recessed double glass entrance (x=20..43, y=78..95 inside door_dx=1..2 [x=16..47])
    cv.rect(19, 74, 44, 94, C("green", 3))
    cv.frame(19, 74, 44, 94, C("kuro", 0))
    cv.hline(20, 43, 74, C("foliage", 5))
    # Illuminated transom header (y=75..77)
    cv.rect(21, 75, 42, 77, C("cream", 6))
    cv.hline(22, 41, 76, C("yellow", 5))
    cv.rect(29, 75, 34, 77, C("green", 4))
    cv.hline(30, 33, 76, C("white", 6))

    # Double glass door leaves (x=20..43, y=78..93)
    cv.rect(20, 78, 43, 93, C("kuro", 1))
    cv.frame(21, 78, 31, 92, C("steel", 5))
    cv.frame(32, 78, 42, 92, C("steel", 5))
    for lx0, lx1 in ((22, 30), (33, 41)):
        for y in range(79, 91):
            for x in range(lx0, lx1 + 1):
                d = (x - lx0) + (y - 79)
                if d in (3, 4, 9):
                    cv.set(x, y, C("glass", 6))
                elif y < 85:
                    cv.set(x, y, C("glass", 4))
                else:
                    # Warm interior floor glow visible through lower glass
                    cv.set(x, y, C("cream", 5) if (x + y) % 3 == 0 else C("glass", 3))
        cv.hline(lx0, lx1, 91, C("steel", 4))
    # Brushed steel vertical push handles
    cv.vline(29, 83, 88, C("white", 6))
    cv.vline(34, 83, 88, C("white", 6))

    # Sidewalk plinth & wide recessed entrance threshold step (y=92..95)
    cv.rect(2, 92, 18, 94, C("pavement", 4))
    cv.hline(2, 18, 92, C("pavement", 5))
    cv.rect(45, 92, 50, 94, C("pavement", 4))
    cv.rect(57, 92, 59, 94, C("pavement", 3))
    # Entrance welcome mat & granite step across x=18..45, y=93..95
    cv.rect(21, 92, 42, 93, C("green", 2))
    cv.hline(23, 40, 92, C("foliage", 4))
    cv.rect(17, 94, 46, 95, C("pavement", 5))
    cv.hline(18, 45, 94, C("pavement", 6))
    cv.hline(2, 16, 95, C("pavement", 1))
    cv.hline(47, 60, 95, C("pavement", 1))

    cv.save(OUT_DIR / "mc-bld-kr-olive.png")


# ==============================================================================
# 2. mc-bld-kr-vet.png — 64x96 (4x6 tiles), door_dx=1, door_w=2 (x=16..47)
# ==============================================================================
def build_kr_vet() -> None:
    cv = Canvas(64, 96)

    # Soft right-side 3/4 drop shadow
    cv.rect(60, 5, 61, 93, C("stone", 0))
    cv.vline(60, 6, 92, C("stone", 1))

    # --- ROOFTOP (y=2..25, ~25% top depth) ---
    cv.frame(2, 3, 59, 23, C("stone", 0))
    cv.hline(3, 58, 3, C("cream", 6))
    cv.hline(3, 58, 4, C("cream", 4))
    cv.hline(4, 57, 5, C("stone", 2))
    cv.rect(3, 4, 4, 22, C("cream", 5))
    cv.rect(57, 4, 58, 22, C("cream", 4))

    # Recessed concrete/limestone roof slab
    for y in range(6, 23):
        for x in range(5, 57):
            if (x - 5) % 12 == 0 or (y - 6) % 7 == 0:
                cv.set(x, y, C("stone", 3))
            else:
                cv.set(x, y, C("stone", 4 if (x + y * 3) % 5 != 0 else 5))

    # Solar panel array along top-left/center roof (x=8..33, y=6..18)
    cv.rect(9, 8, 34, 19, C("stone", 2))  # support rack shadow
    cv.frame(8, 6, 33, 17, C("steel", 2))
    cv.frame(9, 7, 32, 16, C("coolwhite", 4))
    for y in range(8, 16):
        for x in range(10, 32):
            if y == 12 or x in (15, 21, 26):
                cv.set(x, y, C("coolwhite", 3))
            else:
                d = (x - 10) + (y - 8)
                if d in (3, 10, 17):
                    cv.set(x, y, C("blue", 4))
                elif y < 12:
                    cv.set(x, y, C("blue", 2))
                else:
                    cv.set(x, y, C("navy", 2))
    # Steel rack legs
    cv.vline(11, 17, 19, C("steel", 3))
    cv.vline(30, 17, 19, C("steel", 3))

    # Rotary turbine vent & compact clinic HVAC along top-right edge (x=38..55)
    # Turbine vent dome (x=38..44, y=6..14)
    cv.rect(39, 12, 45, 15, C("stone", 2))
    cv.rect(39, 10, 43, 14, C("steel", 3))
    cv.rect(38, 7, 44, 10, C("steel", 4))
    cv.hline(39, 43, 6, C("steel", 6))
    cv.vline(39, 7, 10, C("steel", 6))
    cv.vline(41, 7, 10, C("steel", 2))
    cv.vline(43, 7, 10, C("steel", 5))
    # Clinic air purifier condenser (x=47..55, y=7..14)
    draw_ac_unit(cv, 47, 7, 9, 7)

    # Front parapet cornice in cream limestone & soft sage-teal (y=23..26)
    cv.rect(1, 23, 60, 26, C("stone", 0))
    cv.hline(2, 59, 23, C("cream", 6))
    cv.hline(2, 59, 24, C("cream", 5))
    cv.hline(2, 59, 25, C("midori", 4))
    cv.hline(2, 59, 26, C("stone", 2))

    # --- 2F CREAM LIMESTONE & SAGE-TEAL FACADE (y=27..57) ---
    for y in range(27, 58):
        for x in range(2, 60):
            if (y - 27) % 6 == 0:
                cv.set(x, y, C("cream", 3))
            elif ((x + ((y // 6) * 5)) % 11 == 0):
                cv.set(x, y, C("cream", 4))
            else:
                cv.set(x, y, C("cream", 5 if x < 48 else 4))
    cv.vline(2, 27, 57, C("stone", 0))
    cv.vline(59, 27, 57, C("stone", 0))
    # Limestone corner quoins
    for qy in range(28, 56, 6):
        cv.rect(3, qy, 5, qy + 3, C("cream", 6))
        cv.rect(56, qy, 58, qy + 3, C("stone", 5))

    # Two welcoming 2F inpatient / grooming windows (x=8..28, x=34..54, y=30..50)
    for idx, (wx0, wx1) in enumerate([(8, 28), (34, 54)]):
        # Sage-teal architrave lintel
        cv.rect(wx0 - 1, 29, wx1 + 1, 30, C("midori", 4))
        cv.hline(wx0 - 1, wx1 + 1, 29, C("midori", 6))
        cv.frame(wx0, 30, wx1, 50, C("midori", 1))
        cv.frame(wx0 + 1, 31, wx1 - 1, 49, C("teal", 4))

        ix0, ix1 = wx0 + 2, wx1 - 2
        cv.rect(ix0, 32, ix1, 48, C("cream", 6))
        # Warm ceiling glow
        mid_x = (ix0 + ix1) // 2
        cv.hline(mid_x - 2, mid_x + 2, 32, C("yellow", 5))
        cv.hline(mid_x - 1, mid_x + 1, 33, C("yellow", 4))

        # Soft kinari/sage curtains draped along left & right window edges
        for cy in range(32, 48):
            w_curt = 3 if cy < 40 else 2
            cv.hline(ix0, ix0 + w_curt - 1, cy, C("kinari", 4 if cy % 2 == 0 else 5))
            cv.hline(ix1 - w_curt + 1, ix1, cy, C("kinari", 3 if cy % 2 == 0 else 4))
        cv.hline(ix0, ix0 + 2, 41, C("teal", 4))
        cv.hline(ix1 - 2, ix1, 41, C("teal", 4))

        if idx == 0:
            # Grooming / exam room: white table + cute golden puppy silhouette
            cv.rect(mid_x - 4, 45, mid_x + 4, 48, C("coolwhite", 4))
            cv.hline(mid_x - 4, mid_x + 4, 45, C("white", 6))
            # Cute puppy sitting on table
            cv.rect(mid_x - 1, 42, mid_x + 1, 44, C("cedar", 4))
            cv.rect(mid_x, 40, mid_x + 2, 42, C("cedar", 5))
            cv.set(mid_x - 1, 40, C("wood", 3))  # floppy ear
            cv.set(mid_x + 2, 41, C("kuro", 1))  # nose
        else:
            # Cozy inpatient ward: warm wooden shelf & mint pet bed
            cv.hline(ix0 + 3, ix1 - 3, 40, C("cedar", 4))
            cv.rect(mid_x - 3, 38, mid_x - 2, 39, C("teal", 4))
            cv.rect(mid_x + 1, 38, mid_x + 2, 39, C("pink", 4))
            cv.rect(mid_x - 3, 45, mid_x + 3, 48, C("teal", 4))
            cv.rect(mid_x - 1, 43, mid_x + 1, 45, C("white", 6))  # white cat

        # Center mullion bar
        cv.vline(mid_x, 31, 49, C("midori", 2))

        # Limestone sill + potted greenery (y=51..55)
        cv.rect(wx0 - 1, 51, wx1 + 1, 52, C("stone", 6))
        cv.hline(wx0 - 1, wx1 + 1, 53, C("cream", 3))
        for px in (wx0 + 4, mid_x, wx1 - 4):
            cv.rect(px - 1, 50, px + 1, 51, C("brick", 4))
            draw_foliage_cluster(cv, px, 48, 2, 1, mint=True)

    # --- 9px SAGE-GREEN FASCIA BAND (y=58..66, exact 9px) ---
    cv.hline(2, 59, 57, C("stone", 6))
    cv.rect(2, 58, 59, 66, C("midori", 2))
    cv.vline(2, 58, 66, C("midori", 0))
    cv.vline(59, 58, 66, C("midori", 0))
    cv.vline(3, 58, 66, C("teal", 4))
    cv.vline(58, 58, 66, C("teal", 4))

    # Emblem: crisp cute cream paw-print + green veterinary cross (x=6..20, y=59..65)
    # 1) Green cross inside crisp cream rounded badge (x=6..12, y=59..65)
    badge_rows = [
        ".#####.",
        "#######",
        "#######",
        "#######",
        "#######",
        "#######",
        ".#####.",
    ]
    cv.bitmap(6, 59, badge_rows, C("cream", 6))
    cv.vline(9, 60, 64, C("green", 3))
    cv.hline(7, 11, 62, C("green", 3))
    cv.set(9, 62, C("green", 4))

    # 2) Cute cream paw-print (x=14..20, y=59..65)
    paw_rows = [
        ".#...#.",
        "#.#.#.#",
        ".......",
        "..###..",
        ".#####.",
        ".#####.",
        "..#.#..",
    ]
    cv.bitmap(14, 59, paw_rows, C("cream", 6), shadow=C("midori", 0))

    # Miniature "동물병원" glyphs (x=23..52, y=59..65)
    tx = 24
    for ch in ("동", "물", "병", "원"):
        w = cv.bitmap(tx, 59, GLYPHS_7[ch], C("cream", 6), sub=C("midori", 6), shadow=C("midori", 0))
        tx += w + 1

    # --- SOFT SAGE-TEAL & CREAM TRIM AWNING (y=67..72) ---
    cv.hline(2, 59, 67, C("cream", 6))
    for y in range(68, 72):
        for x in range(2, 60):
            stripe = ((x - 2) // 4) % 2 == 0
            if y == 71:
                if (x % 2) == 0:
                    cv.set(x, y, C("teal", 4) if stripe else C("cream", 5))
                else:
                    cv.set(x, y, C("midori", 1))
            else:
                cv.set(x, y, C("teal", 3 if y == 70 else 4) if stripe else C("cream", 6 if y == 68 else 5))
    cv.hline(2, 59, 72, C("stone", 2))

    # --- 1F SUNLIT RECEPTION & DOUBLE GLASS DOOR (y=73..95) ---
    cv.rect(2, 73, 59, 93, C("cream", 5))
    cv.vline(2, 73, 94, C("stone", 0))
    cv.vline(59, 73, 94, C("stone", 0))
    cv.vline(3, 73, 92, C("cream", 6))
    cv.vline(58, 73, 92, C("cream", 4))

    # Left sunlit reception window (x=5..18, y=75..90)
    cv.frame(5, 75, 18, 90, C("midori", 1))
    cv.frame(6, 76, 17, 89, C("midori", 4))
    cv.rect(7, 77, 16, 88, C("cream", 6))
    cv.hline(8, 15, 77, C("yellow", 5))  # sunlit glow
    # Warm wood reception counter & cute pet carrier silhouette inside
    cv.rect(7, 85, 16, 88, C("wood", 5))
    cv.hline(7, 16, 85, C("cedar", 6))
    # Pet carrier box on counter (x=9..14, y=81..84)
    cv.rect(9, 81, 14, 84, C("teal", 4))
    cv.hline(10, 13, 80, C("teal", 2))  # handle
    cv.rect(12, 82, 13, 83, C("kuro", 1))  # carrier grille door
    cv.hline(9, 14, 83, C("cream", 5))

    # Right waiting-room window (x=45..57, y=75..90)
    cv.frame(45, 75, 57, 90, C("midori", 1))
    cv.frame(46, 76, 56, 89, C("midori", 4))
    cv.rect(47, 77, 55, 88, C("cream", 6))
    cv.hline(48, 54, 77, C("yellow", 5))
    # Cat tree & waiting bench inside
    cv.vline(53, 80, 87, C("cedar", 4))
    cv.hline(51, 54, 80, C("cedar", 5))
    cv.hline(52, 55, 83, C("cedar", 5))
    cv.rect(47, 86, 51, 88, C("teal", 3))

    # Potted sage shrub on right sidewalk (x=51..57, y=87..94 — outside x=16..47 door!)
    draw_foliage_cluster(cv, 54, 88, 3, 2, mint=False)
    cv.rect(52, 91, 56, 94, C("brick", 4))
    cv.hline(51, 57, 90, C("brick", 5))

    # Center double glass entrance at x=20..43, y=78..95 (inside door_dx=1..2 [x=16..47])
    cv.rect(19, 74, 44, 94, C("midori", 3))
    cv.frame(19, 74, 44, 94, C("midori", 0))
    cv.hline(20, 43, 74, C("teal", 5))
    # Sunlit transom window (y=75..77)
    cv.rect(21, 75, 42, 77, C("cream", 6))
    cv.hline(23, 40, 76, C("yellow", 5))

    # Double glass door leaves (x=20..43, y=78..93)
    cv.rect(20, 78, 43, 93, C("midori", 1))
    cv.frame(21, 78, 31, 92, C("cream", 5))
    cv.frame(32, 78, 42, 92, C("cream", 5))
    for lx0, lx1 in ((22, 30), (33, 41)):
        for y in range(79, 90):
            for x in range(lx0, lx1 + 1):
                d = (x - lx0) + (y - 79)
                if d in (2, 3, 8):
                    cv.set(x, y, C("glass", 6))
                elif y < 85:
                    cv.set(x, y, C("glass", 4))
                else:
                    cv.set(x, y, C("cream", 5) if (x + y) % 2 == 0 else C("glass", 5))
        # Lower kickplate
        cv.rect(lx0, 90, lx1, 91, C("teal", 4))
    # Warm wood/brass push handles
    cv.vline(29, 83, 87, C("yellow", 4))
    cv.vline(34, 83, 87, C("yellow", 4))

    # Limestone base plinth & recessed entrance step (y=92..95)
    cv.rect(2, 92, 18, 94, C("stone", 5))
    cv.rect(45, 92, 50, 94, C("stone", 5))
    cv.rect(21, 92, 42, 93, C("teal", 2))
    cv.hline(24, 39, 92, C("midori", 5))
    cv.rect(17, 94, 46, 95, C("cream", 5))
    cv.hline(18, 45, 94, C("cream", 6))
    cv.hline(2, 16, 95, C("stone", 2))
    cv.hline(47, 60, 95, C("stone", 2))

    cv.save(OUT_DIR / "mc-bld-kr-vet.png")


# ==============================================================================
# 3. mc-bld-kr-bookcafe.png — 80x112 (5x7 tiles), door_dx=2, door_w=1 (x=32..47)
# ==============================================================================
def build_kr_bookcafe() -> None:
    cv = Canvas(80, 112)

    # Right 3/4 building shadow strip
    cv.rect(76, 5, 77, 109, C("brick", 0))
    cv.vline(76, 6, 108, C("brick", 1))

    # --- ROOFTOP WOODEN DECK TERRACE (y=0..24) ---
    cv.frame(3, 3, 75, 24, C("brick", 0))
    cv.hline(4, 74, 3, C("stone", 5))
    cv.hline(4, 74, 4, C("brick", 3))
    cv.rect(4, 4, 5, 23, C("stone", 5))
    cv.rect(73, 4, 74, 23, C("stone", 4))

    # Warm walnut/cedar rooftop deck planks (y=5..23)
    for y in range(5, 24):
        plank_row = (y - 5) // 3
        for x in range(6, 73):
            if (y - 5) % 3 == 0:
                cv.set(x, y, C("wood", 2))
            elif (x + plank_row * 7) % 14 == 0:
                cv.set(x, y, C("wood", 3))
            else:
                sh = 4 if (x + plank_row) % 5 != 0 else 5
                cv.set(x, y, C("cedar", sh - 1))

    # Brick rooftop stair bulkhead on top-left (x=5..20, y=0..15)
    cv.rect(7, 3, 22, 16, C("wood", 1))  # cast shadow on deck
    cv.rect(4, 0, 21, 2, C("stone", 5))
    cv.frame(4, 0, 21, 2, C("brick", 0))
    cv.hline(5, 20, 0, C("stone", 6))
    for y in range(3, 15):
        for x in range(5, 20):
            if y % 3 == 0:
                cv.set(x, y, C("brick", 2))
            else:
                cv.set(x, y, C("brick", 4 if (x + y) % 4 != 0 else 3))
    cv.frame(5, 2, 20, 15, C("brick", 0))
    # Walnut door + warm brass bulkhead sconce
    cv.rect(11, 5, 16, 14, C("darkwood", 3))
    cv.frame(11, 5, 16, 14, C("darkwood", 0))
    cv.set(15, 10, C("yellow", 4))
    cv.set(8, 6, C("yellow", 5))
    cv.set(8, 7, C("orange", 4))

    # Wrought-iron posts & warm catenary string lights across terrace (x=21..72, y=1..14)
    for px in (21, 46, 71):
        cv.vline(px, 1, 13, C("kuro", 0))
        cv.set(px, 1, C("yellow", 4))
    for x in range(22, 71):
        seg = (x - 22) % 25
        sag = 0 if seg in (0, 1, 23, 24) else (1 if seg in (2, 3, 4, 20, 21, 22) else 2)
        wy = 3 + sag
        cv.set(x, wy, C("kuro", 1))
        if (x - 22) % 5 == 2:
            cv.set(x, wy + 1, C("yellow", 5))
            cv.set(x, wy + 2, C("orange", 4))

    # Cozy rooftop cafe bistro table & chairs (x=49..62, y=11..20)
    cv.rect(49, 13, 51, 18, C("darkwood", 2))
    cv.rect(60, 13, 62, 18, C("darkwood", 2))
    cv.rect(52, 12, 59, 15, C("cream", 5))
    cv.hline(53, 58, 12, C("cream", 6))
    cv.vline(55, 16, 19, C("kuro", 1))
    cv.set(54, 13, C("brick", 4))  # coffee cup
    cv.set(57, 13, C("white", 6))  # open book on table

    # Wrought-iron front terrace railing & potted shrubs (y=18..23)
    cv.hline(6, 72, 19, C("kuro", 0))
    for rx in range(7, 72, 3):
        cv.vline(rx, 20, 23, C("kuro", 1))
    # Planter boxes with shrubs
    for bx0, bx1 in ((8, 19), (25, 38), (64, 72)):
        cv.rect(bx0, 20, bx1, 23, C("wood", 3))
        cv.hline(bx0, bx1, 20, C("cedar", 4))
        for fx in range(bx0 + 1, bx1, 3):
            draw_foliage_cluster(cv, fx + 1, 18, 2, 1, mint=False)

    # Molded stone & walnut cornice (y=24..27)
    cv.rect(2, 24, 76, 27, C("brick", 0))
    cv.hline(3, 75, 24, C("stone", 6))
    cv.hline(3, 75, 25, C("stone", 5))
    for x in range(3, 76):
        cv.set(x, 26, C("wood", 3) if x % 2 == 0 else C("brick", 1))
    cv.hline(3, 75, 27, C("brick", 1))

    # --- 3F & 2F STAGGERED RED-BRICK FACADE (y=28..88) ---
    for y in range(28, 89):
        course = (y - 28) // 3
        is_mortar_h = ((y - 28) % 3 == 0)
        for x in range(3, 76):
            if is_mortar_h:
                cv.set(x, y, C("brick", 2 if (x + course) % 3 != 0 else 1))
            elif (x + (course % 2) * 3) % 6 == 0:
                cv.set(x, y, C("brick", 2))
            else:
                v = (x * 5 + course * 7) % 9
                sh = 5 if (v == 0 and x < 55) else (3 if v in (1, 2) else 4)
                cv.set(x, y, C("brick", sh))
    cv.vline(3, 28, 109, C("brick", 0))
    cv.vline(75, 28, 109, C("brick", 0))

    # Warm limestone corner quoins
    for qy in range(29, 86, 6):
        cv.rect(4, qy, 6, qy + 3, C("stone", 5))
        cv.rect(72, qy, 74, qy + 3, C("stone", 4))

    # Stone belt-course between 3F and 2F (y=52..53)
    cv.hline(3, 75, 52, C("stone", 5))
    cv.hline(3, 75, 53, C("brick", 1))

    # Helper to draw tall mullioned bookstore window with golden-lit bookshelves
    def draw_book_window(wx0: int, wy0: int, wx1: int, wy1: int, floor_idx: int) -> None:
        # Stone lintel & sill
        cv.hline(wx0 - 1, wx1 + 1, wy0 - 1, C("stone", 5))
        cv.rect(wx0 - 1, wy1 + 1, wx1 + 1, wy1 + 2, C("stone", 5))
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, C("stone", 6))
        # Walnut outer frame
        cv.frame(wx0, wy0, wx1, wy1, C("darkwood", 0))
        cv.frame(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, C("wood", 3))

        ix0, iy0, ix1, iy1 = wx0 + 2, wy0 + 2, wx1 - 2, wy1 - 2
        cv.rect(ix0, iy0, ix1, iy1, C("orange", 4))
        cv.rect(ix0, iy0, ix1, iy0 + 3, C("yellow", 5))

        # Floor-to-ceiling golden-lit bookshelves with colorful miniature spines
        spine_cols = [
            C("yellow", 5), C("red", 3), C("cream", 6), C("teal", 3),
            C("orange", 5), C("cedar", 5), C("blue", 3), C("yellow", 4),
        ]
        for sy in range(iy0 + 3, iy1, 4):
            cv.hline(ix0, ix1, sy, C("wood", 2))
            for sx in range(ix0, ix1 + 1):
                if sy + 2 <= iy1:
                    col = spine_cols[(sx * 3 + sy + floor_idx) % len(spine_cols)]
                    cv.vline(sx, sy + 1, min(iy1, sy + 2), col)

        # Warm reading lamp glow near bottom center
        mx = (ix0 + ix1) // 2
        cv.hline(mx - 1, mx + 1, iy1 - 2, C("yellow", 5))
        cv.set(mx, iy1 - 3, C("cream", 6))
        cv.set(ix0, iy0, C("white", 6))

        # Slender dark-walnut cross mullions
        cv.vline(mx, wy0 + 1, wy1 - 1, C("darkwood", 1))
        cv.hline(wx0 + 1, wx1 - 1, wy0 + 6, C("darkwood", 1))

    # 3F & 2F tall mullioned windows
    for wx0, wx1 in ((10, 25), (32, 47), (54, 69)):
        draw_book_window(wx0, 30, wx1, 49, floor_idx=3)
        draw_book_window(wx0, 56, wx1, 75, floor_idx=2)

    # --- 8px DARK-WOOD & BRASS SIGNBOARD + BRASS WALL SCONCES (y=79..86, exact 8px) ---
    # Recessed mortar shadow directly above signboard
    cv.hline(16, 63, 78, C("brick", 1))
    # 8px walnut & brass signboard (x=17..62, y=79..86)
    cv.rect(17, 79, 62, 86, C("darkwood", 1))
    cv.vline(17, 79, 86, C("yellow", 3))
    cv.vline(18, 79, 86, C("yellow", 4))
    cv.vline(61, 79, 86, C("yellow", 4))
    cv.vline(62, 79, 86, C("yellow", 3))
    # Subtle brass corner rivets
    for rx in (20, 59):
        cv.set(rx, 80, C("yellow", 4))
        cv.set(rx, 85, C("yellow", 4))

    # Open-book icon in brass & cream (x=23..29, y=80..85)
    book_icon = [
        ".##.##.",
        "###.###",
        "###.###",
        "###.###",
        ".##.##.",
    ]
    cv.bitmap(23, 80, book_icon, C("cream", 6))
    cv.vline(26, 81, 84, C("yellow", 4))

    # Crisp 6px "독립서점" glyphs (y=80..85 -> 1px darkwood margin at y=79 & y=86!)
    tx = 32
    for ch in ("독", "립", "서", "점"):
        w = cv.bitmap(tx, 80, GLYPHS_6_BOOK[ch], C("cream", 6), sub=C("cedar", 5), shadow=C("darkwood", 0))
        tx += w + 1

    # Flanking brass wall sconces on brick pilasters (x=10..13 & x=66..69, y=80..85)
    for sx in (11, 67):
        # Warm light halo on brick
        for dy in range(-2, 4):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    cv.set(sx + dx, 82 + dy, C("brick", 5))
        cv.vline(sx, 80, 81, C("yellow", 5))
        cv.rect(sx - 1, 81, sx + 1, 83, C("cream", 6))
        cv.hline(sx - 1, sx + 1, 80, C("darkwood", 1))
        cv.vline(sx, 84, 85, C("yellow", 3))

    # --- 1F WALNUT BAY WINDOWS, A-FRAME CHALKBOARD & DOOR (y=88..111) ---
    # Molded walnut storefront cornice (y=88..90)
    cv.rect(3, 88, 75, 90, C("darkwood", 1))
    cv.hline(4, 74, 88, C("wood", 5))
    cv.hline(4, 74, 89, C("wood", 3))

    # Walnut storefront facade & dado wainscoting (y=91..109)
    cv.rect(3, 91, 75, 109, C("wood", 2))
    cv.vline(3, 91, 110, C("darkwood", 0))
    cv.vline(75, 91, 110, C("darkwood", 0))
    cv.vline(4, 91, 108, C("wood", 4))
    cv.vline(74, 91, 108, C("wood", 3))

    # Left featured book display bay window (x=6..30, y=92..105)
    cv.frame(6, 92, 30, 105, C("darkwood", 0))
    cv.frame(7, 93, 29, 104, C("cedar", 4))
    cv.rect(8, 94, 28, 103, C("cream", 5))
    cv.hline(9, 27, 94, C("yellow", 5))
    # Featured book covers on wooden easels
    cv.hline(8, 28, 101, C("wood", 4))
    cv.rect(10, 97, 13, 100, C("red", 3))
    cv.set(11, 98, C("cream", 6))
    cv.rect(16, 96, 19, 100, C("teal", 3))
    cv.hline(17, 18, 97, C("yellow", 5))
    cv.rect(22, 97, 25, 100, C("blue", 3))
    cv.set(23, 98, C("white", 6))
    cv.vline(18, 93, 104, C("darkwood", 2))
    # Lower carved walnut dado panels (y=106..109)
    cv.rect(6, 106, 30, 109, C("darkwood", 3))
    cv.frame(8, 107, 17, 108, C("wood", 4))
    cv.frame(19, 107, 28, 108, C("wood", 4))

    # Right roastery cafe bay window (x=49..73, y=92..105)
    cv.frame(49, 92, 73, 105, C("darkwood", 0))
    cv.frame(50, 93, 72, 104, C("cedar", 4))
    cv.rect(51, 94, 71, 103, C("cream", 5))
    cv.hline(52, 70, 94, C("yellow", 5))
    # Warm pendant lamp & copper espresso/pour-over bar inside
    cv.vline(61, 94, 96, C("darkwood", 2))
    cv.hline(60, 62, 97, C("orange", 4))
    cv.set(61, 98, C("yellow", 5))
    cv.rect(52, 100, 70, 103, C("wood", 4))
    cv.rect(55, 98, 58, 100, C("steel", 4))  # espresso machine
    cv.rect(65, 98, 67, 100, C("orange", 4))  # copper kettle
    cv.vline(61, 93, 104, C("darkwood", 2))
    cv.rect(49, 106, 73, 109, C("darkwood", 3))
    cv.frame(57, 107, 67, 108, C("wood", 4))

    # Wooden A-frame chalkboard at x=49..55, y=101..110 (strictly right of x=47 door!)
    cv.rect(49, 101, 55, 109, C("cedar", 4))
    cv.hline(49, 55, 101, C("cedar", 6))
    cv.rect(50, 102, 54, 107, C("kuro", 1))
    cv.hline(51, 53, 103, C("yellow", 5))
    cv.hline(51, 53, 105, C("cream", 6))
    cv.set(52, 106, C("orange", 4))
    cv.set(49, 110, C("wood", 3))
    cv.set(55, 110, C("wood", 3))

    # Potted shrub on far right (x=69..74, y=102..110)
    draw_foliage_cluster(cv, 71, 104, 2, 2, mint=False)
    cv.rect(69, 107, 73, 110, C("brick", 4))
    cv.hline(69, 73, 107, C("brick", 5))

    # Center walnut glass door at x=33..46, y=94..111 (door_dx=2, door_w=1 -> x=32..47)
    cv.rect(32, 91, 47, 110, C("darkwood", 2))
    cv.frame(32, 91, 47, 110, C("darkwood", 0))
    # Transom window (y=92..93)
    cv.rect(34, 92, 45, 93, C("yellow", 5))
    cv.hline(35, 44, 92, C("cream", 6))
    # Walnut door leaf at x=33..46, y=94..109
    cv.frame(34, 94, 45, 109, C("wood", 4))
    cv.rect(35, 95, 44, 108, C("wood", 3))
    # Glazed upper door window (x=36..43, y=96..104)
    cv.frame(36, 96, 43, 104, C("darkwood", 1))
    for y in range(97, 104):
        for x in range(37, 43):
            if (x - 37) + (y - 97) in (2, 3):
                cv.set(x, y, C("glass", 6))
            elif y < 101:
                cv.set(x, y, C("glass", 3))
            else:
                cv.set(x, y, C("orange", 4) if (x + y) % 2 == 0 else C("yellow", 5))
    # Lower carved walnut kick panel & brass knob
    cv.frame(36, 106, 43, 108, C("wood", 5))
    cv.set(43, 103, C("yellow", 5))
    cv.set(43, 104, C("yellow", 4))

    # Flagstone plinth & doorstep (y=109..111)
    cv.hline(3, 31, 110, C("stone", 4))
    cv.hline(48, 75, 110, C("stone", 4))
    cv.rect(32, 109, 47, 111, C("stone", 5))
    cv.hline(33, 46, 109, C("stone", 6))
    cv.hline(3, 31, 111, C("pavement", 1))
    cv.hline(48, 76, 111, C("pavement", 1))

    cv.save(OUT_DIR / "mc-bld-kr-bookcafe.png")


# ==============================================================================
# 4. mc-bld-kr-firestation.png — 96x112 (6x7 tiles), door_dx=4, door_w=1 (x=64..79)
# ==============================================================================
def build_kr_firestation() -> None:
    cv = Canvas(96, 112)

    # Right 3/4 building shadow strip
    cv.rect(92, 6, 93, 109, C("pavement", 0))
    cv.vline(92, 7, 108, C("concrete", 1))

    # --- RECESSED CONCRETE ROOFTOP (y=0..26, ~24% top depth) ---
    cv.frame(3, 4, 91, 24, C("concrete", 0))
    cv.hline(4, 90, 4, C("concrete", 6))
    cv.hline(4, 90, 5, C("concrete", 4))
    cv.hline(5, 89, 6, C("concrete", 2))
    cv.rect(4, 5, 5, 23, C("concrete", 5))
    cv.rect(89, 5, 90, 23, C("concrete", 4))
    # Crimson parapet top cap above signature pilaster
    cv.rect(60, 4, 64, 5, C("red", 4))

    # Recessed concrete roof slab
    for y in range(7, 24):
        for x in range(6, 89):
            if (x - 6) % 14 == 0 or (y - 7) % 8 == 0:
                cv.set(x, y, C("concrete", 2))
            else:
                cv.set(x, y, C("concrete", 3 if (x * 3 + y * 5) % 6 != 0 else 4))

    # 1) Hose-drying rack on left roof (x=10..33, y=8..20)
    cv.rect(11, 18, 34, 21, C("concrete", 2))  # cast shadow
    cv.hline(10, 33, 9, C("steel", 5))
    cv.hline(10, 33, 10, C("steel", 2))
    cv.vline(10, 9, 20, C("steel", 2))
    cv.vline(11, 9, 20, C("steel", 4))
    cv.vline(32, 9, 20, C("steel", 4))
    cv.vline(33, 9, 20, C("steel", 2))
    # Hanging white/cream canvas & red-striped fire hoses
    for hx in (14, 18, 22, 26, 29):
        cv.vline(hx, 10, 19, C("cream", 6))
        cv.vline(hx + 1, 10, 19, C("cream", 4))
        cv.hline(hx, hx + 1, 13, C("red", 3))
        cv.hline(hx, hx + 1, 19, C("steel", 5))  # brass/steel nozzle coupling

    # 2) Twin commercial HVAC units in center roof (x=39..58, y=8..16)
    draw_ac_unit(cv, 39, 8, 9, 7)
    draw_ac_unit(cv, 50, 8, 9, 7)
    cv.rect(39, 17, 58, 19, C("steel", 4))
    cv.hline(39, 58, 17, C("steel", 5))
    cv.hline(39, 58, 19, C("steel", 2))

    # 3) Red-and-white communications / siren mast on right roof (x=69..79, y=0..20)
    cv.rect(73, 18, 82, 21, C("concrete", 2))  # mast base shadow
    cv.rect(71, 17, 77, 20, C("concrete", 5))
    cv.frame(71, 17, 77, 20, C("concrete", 1))
    # Lattice tower alternating red & white courses
    for y in range(2, 17):
        band_red = ((y - 2) // 3) % 2 == 0
        col_l = C("red", 4) if band_red else C("white", 6)
        col_r = C("red", 2) if band_red else C("white", 4)
        w_half = 1 if y < 8 else 2
        cv.set(74 - w_half, y, col_l)
        cv.set(74 + w_half, y, col_r)
        if y % 2 == 0:
            cv.hline(74 - w_half, 74 + w_half, y, col_l)
    # Twin acoustic siren horns + red aviation beacon at mast peak
    cv.set(74, 0, C("red", 4))
    cv.set(74, 1, C("orange", 5))
    cv.rect(70, 3, 72, 5, C("steel", 5))
    cv.vline(70, 2, 6, C("steel", 3))
    cv.rect(76, 3, 78, 5, C("steel", 5))
    cv.vline(78, 2, 6, C("steel", 2))

    # Front parapet cornice (y=24..27)
    cv.rect(2, 24, 92, 27, C("concrete", 0))
    cv.hline(3, 91, 24, C("concrete", 6))
    cv.hline(3, 91, 25, C("concrete", 5))
    cv.hline(3, 91, 26, C("red", 3))
    cv.hline(3, 91, 27, C("concrete", 1))

    # --- 3F & 2F LIGHT GRANITE + CRIMSON PILASTER + RIBBON WINDOWS (y=28..68) ---
    for y in range(28, 69):
        for x in range(3, 92):
            if (y - 28) % 8 == 0:
                cv.set(x, y, C("concrete", 4))
            elif (x - 3) % 16 == 0:
                cv.set(x, y, C("concrete", 4))
            else:
                cv.set(x, y, C("concrete", 5 if x < 78 else 4))
    cv.vline(3, 28, 109, C("concrete", 0))
    cv.vline(91, 28, 109, C("concrete", 0))

    # Signature Korean 119 terracotta/crimson vertical accent pilaster (x=60..64, y=28..109)
    cv.rect(60, 28, 64, 109, C("red", 2))
    cv.vline(60, 28, 109, C("red", 4))
    cv.vline(61, 28, 109, C("red", 3))
    cv.vline(64, 28, 109, C("red", 0))
    for py in range(34, 66, 8):
        cv.hline(60, 63, py, C("brick", 3))

    # Helper for wide readiness-room horizontal ribbon windows
    def draw_ribbon_window(wx0: int, wy0: int, wx1: int, wy1: int, mullions: list[int]) -> None:
        cv.hline(wx0, wx1, wy0 - 1, C("concrete", 6))
        cv.frame(wx0, wy0, wx1, wy1, C("steel", 1))
        cv.hline(wx0, wx1, wy1 + 1, C("concrete", 3))
        for y in range(wy0 + 1, wy1):
            for x in range(wx0 + 1, wx1):
                d = (x - wx0 + y - wy0) % 15
                if y <= wy0 + 2:
                    # Clean horizontal Venetian blind header
                    cv.set(x, y, C("coolwhite", 4 if y == wy0 + 1 else 3))
                elif d in (3, 4):
                    cv.set(x, y, C("glass", 6))
                elif y >= wy1 - 3 and (x // 4) % 3 == 1:
                    # Warm readiness-room glow inside
                    cv.set(x, y, C("cream", 5))
                elif y < (wy0 + wy1) // 2:
                    cv.set(x, y, C("glass", 3))
                else:
                    cv.set(x, y, C("glass", 2))
        # Upper transom bar & vertical mullions
        cv.hline(wx0 + 1, wx1 - 1, wy0 + 4, C("steel", 2))
        for mx in mullions:
            cv.vline(mx, wy0 + 1, wy1 - 1, C("steel", 2))
            cv.vline(mx + 1, wy0 + 1, wy1 - 1, C("steel", 4))

    # 3F & 2F wide horizontal ribbon windows
    draw_ribbon_window(7, 31, 56, 44, [19, 31, 43])
    draw_ribbon_window(67, 31, 87, 44, [77])
    draw_ribbon_window(7, 51, 56, 65, [19, 31, 43])
    draw_ribbon_window(67, 51, 87, 65, [77])

    # --- CRISP 9px RED-AND-WHITE "119 안전센터" FASCIA BAND (y=69..77, exact 9px) ---
    cv.hline(3, 91, 68, C("concrete", 6))
    cv.rect(3, 69, 91, 77, C("red", 2))
    cv.vline(3, 69, 77, C("red", 0))
    cv.vline(91, 69, 77, C("red", 0))
    cv.vline(4, 69, 77, C("white", 6))
    cv.vline(90, 69, 77, C("white", 5))

    # Korean Fire Service flame hexagon emblem (x=9..15, y=70..76)
    flame_hex = [
        "..###..",
        ".#####.",
        "#######",
        "#######",
        "#######",
        ".#####.",
        "..###..",
    ]
    cv.bitmap(9, 70, flame_hex, C("white", 6))
    cv.vline(12, 71, 75, C("orange", 4))
    cv.hline(11, 13, 73, C("red", 3))
    cv.set(12, 72, C("yellow", 5))

    # "119" + "안전센터" in crisp white 7px glyphs (y=70..76, 1px red margin at y=69 & y=77)
    tx = 19
    for ch in ("1", "1", "9"):
        w = cv.bitmap(tx, 70, GLYPHS_7[ch], C("white", 6), shadow=C("red", 0))
        tx += w + 1
    tx += 4
    for ch in ("안", "전", "센", "터"):
        w = cv.bitmap(tx, 70, GLYPHS_7[ch], C("white", 6), shadow=C("red", 0))
        tx += w + 1

    # --- 1F FIRE-ENGINE APPARATUS BAYS (x=8..58) & PUBLIC ENTRANCE (x=64..84) ---
    cv.hline(3, 91, 78, C("concrete", 2))
    cv.rect(4, 79, 59, 108, C("concrete", 5))
    cv.rect(65, 79, 90, 108, C("concrete", 5))

    # Two wide glazed red-framed fire-engine bay roller doors (x=8..31 & x=35..58, y=81..108)
    for bx0, bx1 in ((8, 31), (35, 58)):
        # Crimson portal frame
        cv.rect(bx0, 81, bx1, 108, C("red", 3))
        cv.frame(bx0, 81, bx1, 108, C("red", 0))
        cv.hline(bx0 + 1, bx1 - 1, 81, C("red", 4))

        # Roller shutter interior (x=bx0+2 .. bx1-2, y=83..108)
        rx0, rx1 = bx0 + 2, bx1 - 2
        cv.rect(rx0, 83, rx1, 107, C("steel", 5))

        # Upper glazed vision panels (y=84..89) showing subtle red fire-truck cab silhouette inside
        cv.rect(rx0, 84, rx1, 89, C("red", 2))
        for px0, px1 in ((rx0 + 1, rx0 + 5), (rx0 + 7, rx0 + 12), (rx0 + 14, rx1 - 1)):
            cv.frame(px0, 84, px1, 89, C("steel", 2))
            for vy in range(85, 89):
                for vx in range(px0 + 1, px1):
                    if vx == px0 + 1 and vy == 85:
                        cv.set(vx, vy, C("glass", 6))
                    elif vy >= 87:
                        # Subtle red fire-engine cab & yellow lightbar hint inside bay
                        cv.set(vx, vy, C("red", 3) if vy == 88 else C("yellow", 4))
                    else:
                        cv.set(vx, vy, C("glass", 2))

        # Horizontal steel roller slats (y=90..107)
        for sy in range(90, 108):
            mod = (sy - 90) % 3
            if mod == 0:
                cv.hline(rx0, rx1, sy, C("steel", 6))
            elif mod == 1:
                cv.hline(rx0, rx1, sy, C("steel", 4))
            else:
                cv.hline(rx0, rx1, sy, C("steel", 2))
        # Center manual latch handle & bottom dark rubber weather-seal
        mid_b = (rx0 + rx1) // 2
        cv.hline(mid_b - 1, mid_b + 1, 102, C("kuro", 1))
        cv.hline(rx0, rx1, 108, C("asphalt", 1))

    # Dispatch warning strobe on center pier (x=33, y=83..85)
    cv.set(33, 83, C("orange", 5))
    cv.set(33, 84, C("red", 4))
    cv.set(33, 85, C("steel", 2))

    # Yellow/dark safety bollards protecting bay corners (x=6..7, 32..33, 58..59, y=103..109)
    for bol_x in (6, 32, 58):
        for by in range(103, 110):
            col = C("yellow", 4) if ((by - 103) // 2) % 2 == 0 else C("kuro", 1)
            cv.hline(bol_x, bol_x + 1, by, col)
        cv.hline(bol_x, bol_x + 1, 103, C("yellow", 5))

    # Right wing (x=64..84): Public glass entrance door (x=66..78, y=94..111) + emergency beacon
    # Portal header & illuminated transom (x=66..78, y=82..93)
    cv.frame(66, 82, 78, 109, C("steel", 1))
    cv.frame(67, 83, 77, 92, C("steel", 5))
    cv.rect(68, 84, 76, 91, C("glass", 4))
    cv.hline(69, 75, 85, C("cream", 6))  # lobby ceiling light
    cv.hline(67, 77, 93, C("red", 3))    # crisp crimson door header bar

    # Public glass entrance door at x=66..78, y=94..110 (inside door_dx=4, door_w=1 -> x=64..79)
    cv.frame(66, 94, 78, 109, C("steel", 1))
    cv.frame(67, 94, 77, 108, C("steel", 5))
    for y in range(95, 107):
        for x in range(68, 77):
            if x == 72:
                cv.set(x, y, C("steel", 3))  # center double-leaf seam
            elif (x - 68) + (y - 95) in (2, 3, 8):
                cv.set(x, y, C("glass", 6))
            elif y < 101:
                cv.set(x, y, C("glass", 4))
            else:
                cv.set(x, y, C("cream", 5) if (x + y) % 2 == 0 else C("glass", 3))
    cv.hline(68, 76, 107, C("steel", 4))
    cv.vline(71, 99, 103, C("white", 6))
    cv.vline(73, 99, 103, C("white", 6))

    # Glowing red emergency wall beacon & official plaque (x=80..85, y=84..99)
    # Warm red glow on granite around beacon
    for dy in range(-1, 3):
        for dx in range(-1, 3):
            if 80 <= 82 + dx <= 85:
                cv.set(82 + dx, 85 + dy, C("brick", 6))
    cv.rect(81, 84, 83, 86, C("red", 4))
    cv.set(82, 84, C("orange", 5))
    cv.set(82, 85, C("yellow", 5))
    cv.hline(81, 83, 87, C("steel", 2))
    # Official silver/red 119 station plaque (x=80..85, y=92..98)
    cv.frame(80, 92, 85, 98, C("steel", 2))
    cv.rect(81, 93, 84, 97, C("white", 6))
    cv.hline(81, 84, 93, C("red", 3))
    cv.hline(81, 83, 95, C("kuro", 2))
    cv.hline(81, 84, 96, C("kuro", 3))

    # Driveway apron & pedestrian entrance step (y=109..111)
    cv.rect(4, 109, 63, 110, C("pavement", 5))
    for x in range(8, 59, 4):
        cv.hline(x, min(58, x + 1), 110, C("yellow", 4))  # safety apron dash
    cv.rect(80, 109, 91, 110, C("concrete", 4))
    # Pedestrian threshold step across door_dx=4 (x=64..79, y=109..111)
    cv.rect(64, 109, 79, 111, C("concrete", 5))
    cv.hline(65, 78, 109, C("concrete", 6))
    cv.hline(4, 63, 111, C("pavement", 2))
    cv.hline(80, 92, 111, C("pavement", 1))

    cv.save(OUT_DIR / "mc-bld-kr-firestation.png")


def main() -> None:
    build_kr_olive()
    build_kr_vet()
    build_kr_bookcafe()
    build_kr_firestation()
    print("Generated 4 Korean urban building pieces in", OUT_DIR)


if __name__ == "__main__":
    main()
