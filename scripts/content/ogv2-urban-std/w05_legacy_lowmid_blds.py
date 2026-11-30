#!/usr/bin/env python3
"""Worker W05: Legacy Low/Mid-Rise Commercial Replacements (6 sprites, Carbon Medium 1-pass).

Generates 6 authentic 3/4 top-down Korean urban buildings into
`tiledata/modern-city/ogv2-urban-std-v2/pieces/`, strictly locked to `fable-city.json`
(palette_violations == 0, alpha_violations == 0, pure_black == 0, zero Latin letters):
  1. mc-bld-conv-A.png   (80x80,  5x5, entrance dx=2 x=32..47, doors x=28..51) - 편의점 24
  2. mc-bld-conv-B.png   (80x80,  5x5, entrance dx=2 x=32..47, doors x=28..51) - 우리마트
  3. mc-bld-cafe-A.png   (80x96,  5x6, entrance dx=2 x=32..47, doors x=28..51) - 커피공방
  4. mc-bld-shop-A.png   (80x112, 5x7, entrance dx=2    x=32..47, door  x=32..47) - 의류잡화
  5. mc-bld-office-A.png (96x112, 6x7, entrance dx=2..3 x=32..63, doors x=34..61) - 세무회계
  6. mc-bld-low3-A.png   (96x128, 6x8, entrance dx=2..3 x=32..63, doors x=34..61) - 동네빵집
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-urban-std-v2/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed accessor for `fable-city.json` color ramps."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-grid RGBA pixel canvas with strictly binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: Sequence[str],
        fg: RGBA,
        shadow: RGBA | None = None,
        clip_y1: int | None = None,
    ) -> int:
        if shadow is not None:
            for dy, r in enumerate(rows):
                sy = y0 + dy + 1
                if clip_y1 is not None and sy > clip_y1:
                    continue
                for dx, ch in enumerate(r):
                    if ch == "1":
                        self.set(x0 + dx + 1, sy, shadow)
                        self.set(x0 + dx, sy, shadow)
        max_w = 0
        for dy, r in enumerate(rows):
            py = y0 + dy
            max_w = max(max_w, len(r))
            if clip_y1 is not None and py > clip_y1:
                continue
            for dx, ch in enumerate(r):
                if ch == "1":
                    self.set(x0 + dx, py, fg)
        return max_w

    def text_hangul(
        self,
        x0: int,
        y0: int,
        word: str,
        fg: RGBA,
        shadow: RGBA | None = None,
        gap: int = 2,
        clip_y1: int | None = None,
    ) -> int:
        cx = x0
        max_y = (y0 + 10) if clip_y1 is None else clip_y1
        for ch in word:
            g = GLYPHS_10[ch]
            w = self.bitmap(cx, y0, g, fg, shadow=shadow, clip_y1=max_y)
            cx += w + gap
        return cx - gap

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [col for row in self.px for col in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# Hand-tuned crisp 9w x 10h Korean Hangul pixel glyphs (zero Latin characters)
# ---------------------------------------------------------------------------
GLYPHS_10: dict[str, tuple[str, ...]] = {
    # 편의점
    "편": (
        "111110001",
        "010100111",
        "010100001",
        "010100111",
        "010100001",
        "111110001",
        "000000001",
        "010000000",
        "010000000",
        "011111110",
    ),
    "의": (
        "011100001",
        "100010001",
        "100010001",
        "100010001",
        "011100001",
        "000000001",
        "000000001",
        "111111101",
        "000000001",
        "000000001",
    ),
    "점": (
        "111110001",
        "001000001",
        "001001111",
        "010100001",
        "100010001",
        "000000000",
        "011111110",
        "010000010",
        "010000010",
        "011111110",
    ),
    # 우리마트
    "우": (
        "001111100",
        "010000010",
        "010000010",
        "001111100",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "000010000",
        "000010000",
    ),
    "리": (
        "111111001",
        "000001001",
        "000001001",
        "111111001",
        "100000001",
        "100000001",
        "100000001",
        "111111001",
        "000000001",
        "000000001",
    ),
    "마": (
        "000000100",
        "111110100",
        "100010100",
        "100010100",
        "100010111",
        "100010100",
        "100010100",
        "111110100",
        "000000100",
        "000000100",
    ),
    "트": (
        "011111110",
        "010000000",
        "011111100",
        "010000000",
        "010000000",
        "011111110",
        "000000000",
        "000000000",
        "111111111",
        "000000000",
    ),
    # 커피공방
    "커": (
        "000000001",
        "111110001",
        "000010001",
        "000010001",
        "111110111",
        "000010001",
        "000010001",
        "000100001",
        "011000001",
        "000000001",
    ),
    "피": (
        "000000001",
        "111111001",
        "010010001",
        "010010001",
        "010010001",
        "010010001",
        "010010001",
        "111111001",
        "000000001",
        "000000001",
    ),
    "공": (
        "011111110",
        "000000010",
        "000010010",
        "000010000",
        "111111111",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "방": (
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "111110100",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    # 의류잡화
    "류": (
        "011111110",
        "000000010",
        "011111110",
        "010000000",
        "011111110",
        "000000000",
        "111111111",
        "001000100",
        "001000100",
        "001000100",
    ),
    "잡": (
        "111110100",
        "001000100",
        "001000111",
        "010100100",
        "100010100",
        "000000000",
        "010000010",
        "011111110",
        "010000010",
        "011111110",
    ),
    "화": (
        "001000100",
        "111110100",
        "011100100",
        "100010100",
        "011100111",
        "000000100",
        "001000100",
        "001000100",
        "111111100",
        "000000100",
    ),
    # 세무회계
    "세": (
        "000000101",
        "001000101",
        "001000101",
        "001000101",
        "010101101",
        "010100101",
        "100010101",
        "100010101",
        "100010101",
        "000000101",
    ),
    "무": (
        "011111110",
        "010000010",
        "010000010",
        "011111110",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "000010000",
        "000010000",
    ),
    "회": (
        "000100001",
        "011111001",
        "001110001",
        "010001001",
        "001110001",
        "000000001",
        "000100001",
        "000100001",
        "111111101",
        "000000001",
    ),
    "계": (
        "000000101",
        "111000101",
        "001000101",
        "001011101",
        "001000101",
        "001011101",
        "001000101",
        "010000101",
        "100000101",
        "000000101",
    ),
    # 동네빵집
    "동": (
        "011111110",
        "010000000",
        "011111110",
        "000010000",
        "111111111",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "네": (
        "000000101",
        "100000101",
        "100000101",
        "100000101",
        "100011101",
        "100000101",
        "100000101",
        "111100101",
        "000000101",
        "000000101",
    ),
    "빵": (
        "101010100",
        "101010100",
        "111110111",
        "101010100",
        "111110100",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "집": (
        "111110010",
        "001000010",
        "001000010",
        "010100010",
        "100010010",
        "000000000",
        "010000010",
        "011111110",
        "010000010",
        "011111110",
    ),
}

for _ch, _rows in GLYPHS_10.items():
    assert len(_rows) == 10 and all(len(r) == 9 and set(r) <= {"0", "1"} for r in _rows), _ch


# ---------------------------------------------------------------------------
# Shared Architectural Helpers (Rooftop Equipment, Masonry, Windows)
# ---------------------------------------------------------------------------
def draw_ac_fan_circle(cv: Canvas, pb: PaletteBank, cx: int, cy: int) -> None:
    """Draw a 7x7 dark circular condenser fan grille centered at (cx, cy)."""
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 9:
                cv.set(cx + dx, cy + dy, pb.c("kuro", 1))
    # Fan blades & hub
    for dx, dy in ((-2, -1), (2, 1), (-1, 2), (1, -2)):
        cv.set(cx + dx, cy + dy, pb.c("steel", 2))
    cv.set(cx, cy, pb.c("steel", 5))
    cv.set(cx - 1, cy, pb.c("steel", 3))
    cv.set(cx + 1, cy, pb.c("steel", 3))


def draw_twin_ac_unit(
    cv: Canvas, pb: PaletteBank, x0: int, y0: int, shadow_col: RGBA
) -> None:
    """Draw a 23x11 3/4 twin-fan commercial AC condenser with roof shadow."""
    # Drop shadow on roof slab
    cv.rect(x0 + 2, y0 + 2, x0 + 24, y0 + 12, shadow_col)
    # Mounting steel rails
    cv.hline(x0 + 1, x0 + 21, y0 + 11, pb.c("kuro", 1))
    # Outer contour & 3D body
    cv.frame(x0, y0, x0 + 22, y0 + 10, pb.c("steel", 1))
    cv.hline(x0 + 1, x0 + 21, y0 + 1, pb.c("white", 6))
    cv.hline(x0 + 1, x0 + 21, y0 + 2, pb.c("coolwhite", 4))
    cv.rect(x0 + 1, y0 + 3, x0 + 20, y0 + 9, pb.c("coolwhite", 5))
    cv.vline(x0 + 21, y0 + 2, y0 + 9, pb.c("coolwhite", 2))
    # Twin fans
    draw_ac_fan_circle(cv, pb, x0 + 5, y0 + 6)
    draw_ac_fan_circle(cv, pb, x0 + 13, y0 + 6)
    # Service panel & status LEDs
    cv.vline(x0 + 17, y0 + 3, y0 + 9, pb.c("steel", 3))
    cv.set(x0 + 19, y0 + 4, pb.c("blue", 4))
    cv.hline(x0 + 18, x0 + 20, y0 + 6, pb.c("steel", 3))
    cv.hline(x0 + 18, x0 + 20, y0 + 8, pb.c("steel", 3))


def draw_single_ac_unit(
    cv: Canvas, pb: PaletteBank, x0: int, y0: int, shadow_col: RGBA
) -> None:
    """Draw a 13x10 3/4 single-fan AC condenser unit."""
    cv.rect(x0 + 2, y0 + 2, x0 + 14, y0 + 11, shadow_col)
    cv.frame(x0, y0, x0 + 12, y0 + 9, pb.c("steel", 1))
    cv.hline(x0 + 1, x0 + 11, y0 + 1, pb.c("white", 6))
    cv.rect(x0 + 1, y0 + 2, x0 + 10, y0 + 8, pb.c("coolwhite", 5))
    cv.vline(x0 + 11, y0 + 2, y0 + 8, pb.c("coolwhite", 2))
    draw_ac_fan_circle(cv, pb, x0 + 5, y0 + 5)
    cv.set(x0 + 10, y0 + 3, pb.c("green", 4))
    cv.hline(x0 + 9, x0 + 10, y0 + 5, pb.c("steel", 3))
    cv.hline(x0 + 9, x0 + 10, y0 + 7, pb.c("steel", 3))


def fill_brick_wall(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    warm_variant: bool = False,
) -> None:
    """Fill running-bond brick wall using coprime tonal variation (zero vertical stripes)."""
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        is_mortar_h = ((y - y0) % 3) == 2
        offset = (course * 3) % 6
        for x in range(x0, x1 + 1):
            if is_mortar_h:
                # Subtle broken mortar line so it never forms harsh stripes
                col = pb.c("brick", 2) if ((x * 5 + course * 7) % 4 != 0) else pb.c("brick", 3)
                cv.set(x, y, col)
                continue
            bx = (x - x0 + offset) // 6
            is_mortar_v = ((x - x0 + offset) % 6) == 5
            if is_mortar_v:
                cv.set(x, y, pb.c("brick", 2))
            else:
                h = (bx * 7 + course * 13 + 5) % 11
                if warm_variant:
                    if h in (0, 1):
                        col = pb.c("brick", 3)
                    elif h in (2, 3, 4):
                        col = pb.c("brick", 4)
                    elif h in (5, 6, 7):
                        col = pb.c("brick", 5)
                    elif h in (8, 9):
                        col = pb.c("cha", 4)
                    else:
                        col = pb.c("aka", 5)
                else:
                    if h in (0, 1, 2):
                        col = pb.c("brick", 3)
                    elif h in (3, 4, 5, 6):
                        col = pb.c("brick", 4)
                    elif h in (7, 8):
                        col = pb.c("brick", 5)
                    elif h == 9:
                        col = pb.c("aka", 4)
                    else:
                        col = pb.c("rooftile", 3)
                # Top-left highlight on occasional bricks
                if (y - y0) % 3 == 0 and h in (5, 8):
                    col = pb.c("brick", 5 if not warm_variant else 6)
                cv.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mc-bld-conv-A.png (80x80, 5x5, entrance dx=1..3 x=24..55, doors x=28..51)
#    1-story modern Korean 24h convenience store (편의점 + 24)
# ---------------------------------------------------------------------------
def build_conv_a(pb: PaletteBank) -> Canvas:
    cv = Canvas(80, 80)

    # Side building drop shadow (bottom-right daylight)
    cv.rect(76, 5, 77, 78, pb.c("asphalt", 1))

    # --- Sculpted 3/4 Recessed Parapet Roof (y=2..24, 23px top slab) ---
    cv.frame(3, 2, 75, 24, pb.c("concrete", 0))
    # Outer granite coping (2px)
    cv.hline(4, 74, 3, pb.c("concrete", 6))
    cv.hline(4, 74, 4, pb.c("concrete", 4))
    cv.vline(4, 3, 23, pb.c("concrete", 5))
    cv.vline(5, 4, 23, pb.c("concrete", 4))
    cv.vline(73, 4, 23, pb.c("concrete", 3))
    cv.vline(74, 3, 23, pb.c("concrete", 2))
    cv.hline(4, 74, 23, pb.c("concrete", 5))
    for x in range(12, 72, 11):
        cv.set(x, 3, pb.c("concrete", 4))
        cv.set(x, 23, pb.c("concrete", 3))

    # Recessed waterproof concrete slab (x=6..72, y=5..22)
    cv.hline(6, 72, 5, pb.c("pavement", 0))
    cv.hline(6, 72, 6, pb.c("pavement", 1))
    cv.hline(6, 72, 7, pb.c("pavement", 2))
    for y in range(8, 23):
        for x in range(6, 73):
            base = pb.c("pavement", 3 if (x * 3 + y * 5) % 7 != 0 else 2)
            cv.set(x, y, base)
    # Expansion joints & subtle diagonal drainage creases
    for gx in (22, 40, 58):
        cv.vline(gx, 7, 22, pb.c("pavement", 2))
    cv.hline(6, 72, 15, pb.c("pavement", 2))
    for step in range(8):
        cv.set(8 + step * 2, 8 + step, pb.c("pavement", 4))
        cv.set(25 + step * 2, 14 + (step // 2), pb.c("pavement", 4))
    # Corner roof drains
    cv.rect(7, 20, 9, 21, pb.c("kuro", 1))
    cv.rect(69, 20, 71, 21, pb.c("kuro", 1))

    # Rooftop galvanized exhaust hood & duct (x=11..23, y=6..19)
    cv.rect(13, 8, 25, 20, pb.c("pavement", 1))  # shadow
    cv.frame(11, 6, 22, 18, pb.c("steel", 1))
    cv.hline(12, 21, 7, pb.c("steel", 6))
    cv.rect(12, 8, 20, 13, pb.c("steel", 5))
    cv.vline(21, 8, 17, pb.c("steel", 3))
    # Hood louver mouth
    cv.rect(12, 14, 20, 17, pb.c("steel", 2))
    cv.hline(13, 19, 15, pb.c("kuro", 1))
    cv.hline(13, 19, 17, pb.c("kuro", 1))

    # Small framed skylight hatch (x=28..38, y=10..18)
    cv.rect(30, 12, 40, 19, pb.c("pavement", 1))
    cv.frame(28, 10, 38, 18, pb.c("steel", 1))
    cv.frame(29, 11, 37, 17, pb.c("steel", 4))
    cv.rect(30, 12, 36, 16, pb.c("glass", 3))
    cv.hline(30, 36, 12, pb.c("glass", 5))
    cv.set(31, 13, pb.c("glass", 6))
    cv.set(32, 14, pb.c("glass", 5))

    # Twin-fan commercial AC condenser (x=45..67, y=7..18)
    draw_twin_ac_unit(cv, pb, 45, 7, pb.c("pavement", 1))

    # --- Granite Cornice & Upper Spandrel Band (y=25..31) ---
    cv.frame(2, 25, 76, 27, pb.c("concrete", 0))
    cv.hline(3, 75, 25, pb.c("concrete", 6))
    cv.hline(3, 75, 26, pb.c("concrete", 4))
    cv.hline(3, 75, 27, pb.c("concrete", 1))
    for x in range(11, 74, 13):
        cv.vline(x, 25, 26, pb.c("concrete", 3))

    # Articulated granite blocks (y=28..31)
    cv.vline(3, 28, 31, pb.c("concrete", 0))
    cv.vline(75, 28, 31, pb.c("concrete", 0))
    for y in range(28, 32):
        for x in range(4, 75):
            if y == 28:
                col = pb.c("concrete", 2)
            elif (x + ((y - 28) // 2) * 5) % 9 == 0:
                col = pb.c("concrete", 3)
            else:
                col = pb.c("concrete", 5 if (x * 3 + y * 7) % 5 != 0 else 4)
            cv.set(x, y, col)
    cv.hline(4, 74, 30, pb.c("concrete", 3))

    # --- Bold 15px Royal-Blue & Amber Framed Fascia Signboard (y=31..45: 11px interior y=33..43) ---
    cv.frame(2, 31, 76, 45, pb.c("navy", 0))
    # Amber/gold frame rails
    cv.hline(3, 75, 32, pb.c("yellow", 5))
    cv.hline(3, 75, 44, pb.c("yellow", 4))
    cv.vline(3, 32, 44, pb.c("yellow", 5))
    cv.vline(75, 32, 44, pb.c("yellow", 3))
    # Royal-blue fascia interior (y=33..43, x=4..74)
    for y in range(33, 44):
        if y <= 34:
            col = pb.c("blue", 3)
        elif y <= 39:
            col = pb.c("blue", 2)
        elif y <= 41:
            col = pb.c("blue", 1)
        else:
            col = pb.c("navy", 1)
        cv.hline(4, 74, y, col)

    # Left convenience store colorful ribbon icon (x=6..14, y=35..42)
    cv.rect(6, 35, 14, 42, pb.c("navy", 0))
    cv.hline(7, 13, 36, pb.c("orange", 4))
    cv.hline(7, 13, 37, pb.c("yellow", 5))
    cv.hline(7, 13, 38, pb.c("white", 6))
    cv.hline(7, 13, 39, pb.c("green", 4))
    cv.hline(7, 13, 40, pb.c("blue", 4))
    cv.hline(7, 13, 41, pb.c("yellow", 4))

    # Crisp 9w x 10h Hangul "편의점" + 1px drop shadow (x=18..48, y=33..43)
    cv.text_hangul(18, 33, "편의점", fg=pb.c("white", 6), shadow=pb.c("navy", 0), gap=2, clip_y1=43)

    # Right golden-amber "24" emblem badge (x=54..72, y=35..42)
    cv.rect(54, 35, 72, 42, pb.c("yellow", 4))
    cv.hline(54, 71, 35, pb.c("yellow", 5))
    cv.vline(54, 35, 41, pb.c("yellow", 5))
    cv.hline(55, 72, 42, pb.c("orange", 3))
    # Crisp pixel numerals '2' (x=57..61) and '4' (x=64..68), height 6px (y=36..41)
    num_2 = ("11111", "00001", "11111", "10000", "10000", "11111")
    num_4 = ("10010", "10010", "10010", "11111", "00010", "00010")
    cv.bitmap(57, 36, num_2, fg=pb.c("navy", 0))
    cv.bitmap(64, 36, num_4, fg=pb.c("navy", 0))
    cv.vline(70, 36, 41, pb.c("orange", 4))

    # --- 1F Modern Storefront (y=46..77, entrance dx=1..3 x=24..55, doors x=28..51) ---
    cv.hline(2, 76, 46, pb.c("white", 6))
    cv.hline(3, 75, 47, pb.c("steel", 2))

    # Outer walls & granite piers
    cv.rect(3, 48, 75, 77, pb.c("kuro", 1))
    for px0, px1 in ((3, 5), (24, 27), (52, 55), (73, 75)):
        for y in range(48, 77):
            shade = 4 if (y - 48) % 6 != 5 else 3
            cv.hline(px0, px1, y, pb.c("concrete", shade))
        cv.vline(px0, 48, 76, pb.c("concrete", 5))
        cv.vline(px1, 48, 76, pb.c("concrete", 2))
    cv.vline(3, 48, 77, pb.c("concrete", 0))
    cv.vline(75, 48, 77, pb.c("concrete", 0))

    # Left 1F Window (x=6..23, y=48..72): Glowing Beverage Refrigerators
    cv.frame(6, 48, 23, 72, pb.c("kuro", 1))
    cv.frame(7, 49, 22, 71, pb.c("steel", 4))
    cv.rect(8, 50, 21, 70, pb.c("cream", 5))
    # Two upright drink chillers inside (x=8..14 and x=15..21)
    for cx0, hdr_col in ((8, pb.c("blue", 3)), (15, pb.c("teal", 3))):
        cv.rect(cx0, 51, cx0 + 5, 69, pb.c("coolwhite", 5))
        cv.hline(cx0, cx0 + 5, 51, hdr_col)
        cv.hline(cx0, cx0 + 5, 52, pb.c("white", 6))
        for sy, cols in (
            (55, ("red", "green", "blue")),
            (59, ("orange", "yellow", "teal")),
            (63, ("blue", "red", "green")),
            (67, ("yellow", "blue", "orange")),
        ):
            cv.hline(cx0, cx0 + 5, sy + 1, pb.c("steel", 4))
            for i, cname in enumerate(cols):
                cv.set(cx0 + 1 + i * 2, sy - 1, pb.c(cname, 4))
                cv.set(cx0 + 1 + i * 2, sy, pb.c(cname, 3))
    # Subtle window corner sky glint
    cv.set(8, 50, pb.c("glass", 6))
    cv.set(9, 50, pb.c("glass", 5))
    cv.set(8, 51, pb.c("glass", 5))
    # Lower tiled apron (y=73..76)
    cv.rect(6, 73, 23, 76, pb.c("navy", 2))
    cv.hline(6, 23, 73, pb.c("steel", 5))
    cv.hline(6, 23, 76, pb.c("navy", 0))

    # Centered Automatic Sliding Glass Doors (x=28..51, y=48..76, entrance cell dx=2 x=32..47)
    cv.frame(28, 48, 51, 76, pb.c("kuro", 1))
    # Overhead automatic door sensor header (y=48..51)
    cv.rect(29, 49, 50, 51, pb.c("steel", 3))
    cv.hline(29, 50, 49, pb.c("steel", 5))
    cv.rect(37, 50, 42, 50, pb.c("kuro", 0))
    cv.set(39, 50, pb.c("green", 4))
    cv.set(40, 50, pb.c("green", 5))
    # Illuminated transom strip (y=52..54)
    cv.rect(29, 52, 50, 54, pb.c("cream", 6))
    cv.hline(29, 50, 54, pb.c("steel", 3))
    # Twin sliding glass leaves (left x=29..39, right x=40..50, y=55..76)
    for lx0, lx1 in ((29, 39), (40, 50)):
        cv.frame(lx0, 55, lx1, 76, pb.c("steel", 4))
        for y in range(56, 75):
            for x in range(lx0 + 1, lx1):
                if y < 61:
                    col = pb.c("cream", 5) if (x + y) % 5 != 0 else pb.c("yellow", 5)
                elif y < 69:
                    col = pb.c("glass", 3)
                else:
                    col = pb.c("cedar", 4 if y < 72 else 3)
                cv.set(x, y, col)
        # Soft diagonal sky reflection (never X!)
        for d in range(5):
            cv.set(lx0 + 2 + d, 60 - d // 2, pb.c("glass", 5))
            cv.set(lx0 + 2 + d, 61 - d // 2, pb.c("glass", 6))
        # Safety horizontal decal stripe (y=65)
        cv.hline(lx0 + 1, lx1 - 1, 65, pb.c("blue", 4))
        cv.hline(lx0 + 1, lx1 - 1, 66, pb.c("yellow", 4))
        # Stainless kickplate
        cv.hline(lx0 + 1, lx1 - 1, 75, pb.c("steel", 5))
    # Center sliding seam
    cv.vline(39, 55, 76, pb.c("kuro", 1))
    cv.vline(40, 55, 76, pb.c("steel", 2))

    # Right 1F Window (x=56..72, y=48..72): Hot-Bar Counter & Window Bar Stools
    cv.frame(56, 48, 72, 72, pb.c("kuro", 1))
    cv.frame(57, 49, 71, 71, pb.c("steel", 4))
    cv.rect(58, 50, 70, 70, pb.c("cream", 5))
    # Pendant lights
    for lx in (60, 64, 68):
        cv.vline(lx, 50, 51, pb.c("kuro", 2))
        cv.hline(lx - 1, lx + 1, 52, pb.c("yellow", 5))
    # Hot-bar steamer & snack shelves behind counter
    cv.rect(59, 55, 64, 60, pb.c("steel", 5))
    cv.rect(60, 56, 63, 59, pb.c("orange", 4))
    cv.set(61, 57, pb.c("yellow", 5))
    cv.hline(65, 69, 56, pb.c("wood", 4))
    cv.hline(65, 69, 59, pb.c("wood", 4))
    for sx, scol in ((66, "red"), (68, "green")):
        cv.set(sx, 55, pb.c(scol, 4))
        cv.set(sx, 58, pb.c("yellow", 4))
    # Wooden window bar counter (y=64..65) + 3 red bar stools (y=67..70)
    cv.hline(58, 70, 64, pb.c("cedar", 5))
    cv.hline(58, 70, 65, pb.c("wood", 3))
    for bx in (60, 64, 68):
        cv.hline(bx - 1, bx + 1, 67, pb.c("red", 4))
        cv.hline(bx - 1, bx + 1, 68, pb.c("red", 3))
        cv.vline(bx, 69, 70, pb.c("steel", 2))
    # Lower tiled apron (y=73..76)
    cv.rect(56, 73, 72, 76, pb.c("navy", 2))
    cv.hline(56, 72, 73, pb.c("steel", 5))
    cv.hline(56, 72, 76, pb.c("navy", 0))

    # --- Grounding Plinth & Entrance Threshold (dx=2 x=32..47, step x=28..51, y=77..79) ---
    cv.rect(3, 77, 27, 78, pb.c("pavement", 2))
    cv.rect(52, 77, 75, 78, pb.c("pavement", 2))
    # Entrance step aligned under visible doors (x=28..51, entrance tile dx=2 x=32..47)
    cv.rect(28, 77, 51, 78, pb.c("concrete", 5))
    cv.hline(29, 50, 77, pb.c("concrete", 6))
    cv.rect(32, 77, 47, 77, pb.c("asphalt", 2))  # entrance mat on dx=2
    cv.hline(2, 77, 79, pb.c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-conv-B.png (80x80, 5x5, entrance dx=1..3 x=24..55, doors x=28..51)
#    1-story neighborhood 24h supermarket/mart (우리마트)
# ---------------------------------------------------------------------------
def build_conv_b(pb: PaletteBank) -> Canvas:
    cv = Canvas(80, 80)

    # Right drop shadow
    cv.rect(76, 5, 77, 78, pb.c("asphalt", 1))

    # --- 3/4 Green Urethane Recessed Parapet Roof (y=2..24, 23px top slab) ---
    cv.frame(3, 2, 75, 24, pb.c("stone", 0))
    cv.hline(4, 74, 3, pb.c("cream", 6))
    cv.hline(4, 74, 4, pb.c("cream", 4))
    cv.vline(4, 3, 23, pb.c("cream", 5))
    cv.vline(5, 4, 23, pb.c("cream", 3))
    cv.vline(73, 4, 23, pb.c("cream", 2))
    cv.vline(74, 3, 23, pb.c("cream", 1))
    cv.hline(4, 74, 23, pb.c("cream", 5))

    # Recessed green urethane waterproof slab (x=6..72, y=5..22)
    cv.hline(6, 72, 5, pb.c("midori", 1))
    cv.hline(6, 72, 6, pb.c("midori", 2))
    for y in range(7, 23):
        for x in range(6, 73):
            if (x - 6) % 13 == 0 or (y - 7) == 8:
                col = pb.c("midori", 3)
            elif (x * 5 + y * 3) % 11 == 0:
                col = pb.c("midori", 5)
            else:
                col = pb.c("midori", 4)
            cv.set(x, y, col)
    cv.rect(7, 20, 9, 21, pb.c("midori", 1))
    cv.rect(69, 20, 71, 21, pb.c("midori", 1))

    # Galvanized L-bent vent pipe (x=13..22, y=6..19)
    cv.rect(15, 14, 24, 20, pb.c("midori", 2))  # shadow
    cv.frame(14, 6, 19, 18, pb.c("steel", 1))
    cv.vline(15, 7, 17, pb.c("steel", 6))
    cv.vline(16, 7, 17, pb.c("steel", 5))
    cv.vline(17, 7, 17, pb.c("steel", 4))
    cv.vline(18, 7, 17, pb.c("steel", 3))
    cv.rect(13, 6, 20, 8, pb.c("steel", 4))
    cv.hline(13, 20, 6, pb.c("steel", 6))
    cv.rect(18, 15, 22, 18, pb.c("kuro", 1))

    # Refrigerant pipe run (x=34..45, y=13..16)
    cv.hline(34, 45, 14, pb.c("orange", 3))
    cv.hline(34, 45, 15, pb.c("steel", 2))
    cv.rect(32, 12, 35, 16, pb.c("steel", 4))

    # Commercial chiller unit (x=45..67, y=7..18)
    draw_twin_ac_unit(cv, pb, 45, 7, pb.c("midori", 2))

    # --- Cream Ceramic-Tile Upper Wall (y=25..31) ---
    cv.frame(2, 25, 76, 26, pb.c("stone", 0))
    cv.hline(3, 75, 25, pb.c("cream", 6))
    cv.hline(3, 75, 26, pb.c("cream", 3))

    cv.vline(3, 27, 31, pb.c("stone", 0))
    cv.vline(75, 27, 31, pb.c("stone", 0))
    for y in range(27, 32):
        row_idx = (y - 27) // 2
        for x in range(4, 75):
            if y == 27:
                col = pb.c("cream", 2)
            elif (y - 27) == 2:
                col = pb.c("cream", 3)
            elif (x + row_idx * 4) % 7 == 0:
                col = pb.c("cream", 3)
            else:
                col = pb.c("cream", 5 if (x * 3 + y * 5) % 4 != 0 else 6)
            cv.set(x, y, col)

    # --- Bold 15px Forest-Green & Gold Framed Fascia Signboard (y=31..45: 11px interior y=33..43) ---
    cv.frame(2, 31, 76, 45, pb.c("foliage", 0))
    # Gold frame
    cv.frame(3, 32, 75, 44, pb.c("yellow", 4))
    cv.hline(3, 74, 32, pb.c("yellow", 5))
    cv.vline(3, 32, 43, pb.c("yellow", 5))
    # Forest-green fascia field (y=33..43, x=4..74)
    for y in range(33, 44):
        if y <= 34:
            col = pb.c("green", 3)
        elif y <= 40:
            col = pb.c("green", 2)
        else:
            col = pb.c("green", 1)
        cv.hline(4, 74, y, col)

    # Left fresh apple & leaf emblem (x=9..17, y=35..42)
    cv.hline(12, 15, 35, pb.c("foliage", 6))
    cv.set(13, 36, pb.c("wood", 3))
    cv.rect(10, 37, 16, 41, pb.c("red", 4))
    cv.hline(11, 15, 36, pb.c("red", 4))
    cv.hline(11, 15, 42, pb.c("red", 3))
    cv.set(11, 37, pb.c("orange", 5))
    cv.set(11, 38, pb.c("yellow", 5))

    # Crisp 9w x 10h Hangul "우리마트" + 1px drop shadow (x=22..63, y=33..43)
    cv.text_hangul(22, 33, "우리마트", fg=pb.c("cream", 6), shadow=pb.c("foliage", 0), gap=2, clip_y1=43)

    # --- 1F Neighborhood Mart Storefront (y=46..77, entrance dx=2 x=32..47, doors x=28..51) ---
    # Green & gold valance trim (y=46..47)
    cv.hline(2, 76, 46, pb.c("yellow", 4))
    cv.hline(2, 76, 47, pb.c("foliage", 2))

    # Cream ceramic piers & outer walls
    cv.rect(3, 48, 75, 77, pb.c("kuro", 1))
    for px0, px1 in ((3, 5), (24, 27), (52, 55), (73, 75)):
        for y in range(48, 77):
            shade = 5 if (y - 48) % 5 != 4 else 3
            cv.hline(px0, px1, y, pb.c("cream", shade))
        cv.vline(px0, 48, 76, pb.c("cream", 6))
        cv.vline(px1, 48, 76, pb.c("cream", 2))
    cv.vline(3, 48, 77, pb.c("stone", 0))
    cv.vline(75, 48, 77, pb.c("stone", 0))

    # Left 1F Window (x=6..23, y=48..72): Bright Fruit & Snack Shelves
    cv.frame(6, 48, 23, 72, pb.c("foliage", 0))
    cv.frame(7, 49, 22, 71, pb.c("steel", 4))
    cv.rect(8, 50, 21, 70, pb.c("cream", 6))
    # Ceiling lights
    cv.hline(9, 13, 50, pb.c("yellow", 5))
    cv.hline(16, 20, 50, pb.c("yellow", 5))
    # 3 stocked snack/fruit shelves inside window
    for sy, palette_row in (
        (55, ("yellow", "red", "orange", "green", "blue", "red")),
        (60, ("orange", "yellow", "foliage", "red", "yellow", "teal")),
        (66, ("foliage", "orange", "red", "yellow", "foliage", "orange")),
    ):
        cv.hline(8, 21, sy + 1, pb.c("wood", 4))
        for idx, cname in enumerate(palette_row):
            px = 9 + idx * 2
            cv.set(px, sy - 1, pb.c(cname, 5 if cname != "red" else 4))
            cv.set(px, sy, pb.c(cname, 4 if cname != "red" else 3))
            cv.set(px + 1, sy, pb.c(cname, 3))
    # Tiled green apron (y=73..76)
    cv.rect(6, 73, 23, 76, pb.c("green", 2))
    cv.hline(6, 23, 73, pb.c("cream", 5))
    cv.hline(6, 23, 76, pb.c("foliage", 0))

    # Centered Automatic Double Glass Doors (x=28..51, y=48..76 inside x=24..55 bay)
    cv.frame(28, 48, 51, 76, pb.c("kuro", 1))
    # Green & silver sensor header (y=49..51)
    cv.rect(29, 49, 50, 51, pb.c("green", 2))
    cv.hline(29, 50, 49, pb.c("yellow", 4))
    cv.rect(37, 50, 42, 50, pb.c("kuro", 0))
    cv.set(39, 50, pb.c("yellow", 5))
    # Illuminated transom (y=52..54)
    cv.rect(29, 52, 50, 54, pb.c("cream", 6))
    cv.hline(29, 50, 54, pb.c("steel", 3))
    # Double sliding glass doors (x=29..39 and x=40..50, y=55..76)
    for lx0, lx1 in ((29, 39), (40, 50)):
        cv.frame(lx0, 55, lx1, 76, pb.c("steel", 5))
        for y in range(56, 75):
            for x in range(lx0 + 1, lx1):
                if y < 61:
                    col = pb.c("cream", 5)
                elif y < 69:
                    col = pb.c("glass", 3)
                else:
                    col = pb.c("cream", 3)
                cv.set(x, y, col)
        for d in range(5):
            cv.set(lx0 + 2 + d, 60 - d // 2, pb.c("glass", 5))
            cv.set(lx0 + 2 + d, 61 - d // 2, pb.c("glass", 6))
        cv.hline(lx0 + 1, lx1 - 1, 65, pb.c("green", 4))
        cv.hline(lx0 + 1, lx1 - 1, 75, pb.c("steel", 4))
    cv.vline(39, 55, 76, pb.c("kuro", 1))
    cv.vline(40, 55, 76, pb.c("steel", 2))

    # Right 1F Window (x=56..72, y=48..72) + Ice-Cream Freezer Showcase
    cv.frame(56, 48, 72, 72, pb.c("foliage", 0))
    cv.frame(57, 49, 71, 71, pb.c("steel", 4))
    cv.rect(58, 50, 70, 62, pb.c("cream", 6))
    # Upper snack racks (y=53..60)
    cv.hline(58, 70, 55, pb.c("wood", 4))
    cv.hline(58, 70, 59, pb.c("wood", 4))
    for idx, cname in enumerate(("red", "yellow", "blue", "orange", "green")):
        px = 59 + idx * 2
        cv.set(px, 53, pb.c(cname, 4))
        cv.set(px, 54, pb.c(cname, 3))
        cv.set(px, 57, pb.c("yellow" if idx % 2 == 0 else "pink", 4))
        cv.set(px, 58, pb.c("orange" if idx % 2 == 0 else "teal", 4))
    # Iconic blue/white glass-top ice-cream chest freezer (x=57..71, y=62..75)
    cv.frame(56, 62, 72, 76, pb.c("blue", 0))
    cv.hline(57, 71, 63, pb.c("white", 6))
    # Colorful ice-cream tubs visible through sloped freezer lid (y=64..67)
    cv.rect(57, 64, 71, 67, pb.c("glass", 5))
    for ix, ic in ((58, "pink"), (61, "yellow"), (64, "teal"), (67, "orange"), (70, "green")):
        cv.rect(ix, 65, min(70, ix + 1), 66, pb.c(ic, 4))
    cv.hline(57, 71, 68, pb.c("white", 6))
    cv.rect(57, 69, 71, 75, pb.c("blue", 3))
    cv.hline(58, 70, 71, pb.c("white", 6))
    cv.hline(58, 70, 72, pb.c("yellow", 4))

    # --- Grounding Step & Contact Shadow (y=77..79) ---
    cv.rect(3, 77, 27, 78, pb.c("pavement", 2))
    cv.rect(52, 77, 75, 78, pb.c("pavement", 2))
    cv.rect(28, 77, 51, 78, pb.c("concrete", 5))
    cv.hline(29, 50, 77, pb.c("concrete", 6))
    cv.rect(32, 77, 47, 77, pb.c("foliage", 2))
    cv.hline(2, 77, 79, pb.c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-cafe-A.png (80x96, 5x6, entrance dx=1..3 x=24..55, doors x=28..51)
#    2-story red-brick & walnut roastery cafe (커피공방 + steaming cup icon)
# ---------------------------------------------------------------------------
def build_cafe_a(pb: PaletteBank) -> Canvas:
    cv = Canvas(80, 96)

    # Right building drop shadow
    cv.rect(76, 6, 77, 94, pb.c("asphalt", 1))

    # --- 3/4 Recessed Parapet Roof (y=2..25, 24px top slab) ---
    cv.frame(3, 3, 75, 25, pb.c("brick", 0))
    cv.hline(4, 74, 4, pb.c("stone", 6))
    cv.hline(4, 74, 5, pb.c("stone", 4))
    cv.vline(4, 4, 24, pb.c("stone", 5))
    cv.vline(5, 5, 24, pb.c("stone", 3))
    cv.vline(73, 5, 24, pb.c("stone", 3))
    cv.vline(74, 4, 24, pb.c("stone", 2))
    cv.hline(4, 74, 24, pb.c("stone", 5))

    # Recessed roof slab: slate gravel left + warm wood roastery terrace right (x=6..72, y=6..23)
    cv.hline(6, 72, 6, pb.c("brick", 1))
    cv.hline(6, 72, 7, pb.c("brick", 2))
    for y in range(8, 24):
        for x in range(6, 73):
            if x < 46:
                col = pb.c("pavement", 3 if (x * 5 + y * 3) % 7 != 0 else 2)
            else:
                # Slatted cedar deck on right terrace
                col = pb.c("wood", 3 if (y - 8) % 3 == 2 else (5 if (x + y) % 5 == 0 else 4))
            cv.set(x, y, col)

    # Copper Roaster Chimney (x=10..19, y=1..19)
    cv.rect(14, 12, 23, 20, pb.c("pavement", 1))  # chimney shadow
    # Conical copper rain cap (y=1..4)
    cv.hline(12, 17, 1, pb.c("orange", 5))
    cv.hline(10, 19, 2, pb.c("orange", 4))
    cv.hline(9, 20, 3, pb.c("rooftile", 3))
    cv.hline(11, 18, 4, pb.c("darkwood", 1))
    # Cylindrical burnished copper stack (x=12..17, y=5..18)
    for y in range(5, 19):
        cv.set(12, y, pb.c("rooftile", 2))
        cv.set(13, y, pb.c("orange", 5))
        cv.set(14, y, pb.c("orange", 4))
        cv.set(15, y, pb.c("rooftile", 4))
        cv.set(16, y, pb.c("rooftile", 3))
        cv.set(17, y, pb.c("brick", 1))
    cv.hline(12, 17, 10, pb.c("darkwood", 2))
    cv.hline(12, 17, 15, pb.c("darkwood", 2))
    cv.rect(11, 17, 18, 19, pb.c("steel", 3))

    # Pitched Roastery Glass Skylight (x=25..43, y=9..19)
    cv.rect(27, 11, 45, 20, pb.c("pavement", 1))
    cv.frame(25, 9, 43, 19, pb.c("kuro", 1))
    cv.frame(26, 10, 42, 18, pb.c("steel", 4))
    for y in range(11, 18):
        for x in range(27, 42):
            if x in (31, 36):
                col = pb.c("steel", 2)
            elif (x + y) % 7 in (0, 1):
                col = pb.c("glass", 5)
            elif y >= 15:
                col = pb.c("cream", 4)
            else:
                col = pb.c("glass", 3)
            cv.set(x, y, col)
    cv.hline(27, 41, 11, pb.c("glass", 6))

    # Rooftop Potted Shrubs along south terrace (x=48..70, y=15..23)
    for px0 in (48, 60):
        # Terracotta planter box
        cv.frame(px0, 19, px0 + 9, 23, pb.c("brick", 1))
        cv.rect(px0 + 1, 20, px0 + 8, 22, pb.c("brick", 4))
        cv.hline(px0 + 1, px0 + 8, 20, pb.c("brick", 5))
        # Clustered foliage tufts (zero smooth circles)
        for dx, dy, fi in (
            (1, 17, 3), (2, 16, 5), (3, 15, 6), (4, 16, 4),
            (5, 15, 5), (6, 16, 6), (7, 17, 4), (8, 17, 2),
            (2, 18, 3), (3, 17, 4), (4, 18, 2), (5, 17, 4), (6, 18, 3), (7, 18, 2),
        ):
            cv.set(px0 + dx, dy, pb.c("foliage", fi))
        cv.set(px0 + 3, 16, pb.c("yellow", 5))
        cv.set(px0 + 6, 17, pb.c("orange", 4))

    # --- 2F Red-Brick Facade & Warm Arched Lounge Windows (y=26..51) ---
    cv.frame(2, 26, 76, 28, pb.c("brick", 0))
    cv.hline(3, 75, 26, pb.c("stone", 6))
    cv.hline(3, 75, 27, pb.c("stone", 4))
    cv.hline(3, 75, 28, pb.c("brick", 1))

    # Red-brick wall (x=3..75, y=29..51) + sandstone corner quoins
    fill_brick_wall(cv, pb, 4, 29, 74, 51, warm_variant=False)
    cv.vline(3, 29, 51, pb.c("brick", 0))
    cv.vline(75, 29, 51, pb.c("brick", 0))
    for qy in range(30, 51, 5):
        cv.rect(4, qy, 6, min(50, qy + 2), pb.c("stone", 5))
        cv.hline(4, 6, qy, pb.c("stone", 6))
        cv.rect(72, qy, 74, min(50, qy + 2), pb.c("stone", 4))
        cv.hline(72, 74, qy, pb.c("stone", 5))

    # 3 Warm Arched Lounge Windows (x=9..23, x=32..46, x=55..69, y=31..49)
    for wx0 in (9, 32, 55):
        wx1 = wx0 + 14
        # Brick/stone arch lintel
        cv.hline(wx0 + 2, wx1 - 2, 30, pb.c("brick", 5))
        cv.set(wx0 + 7, 30, pb.c("stone", 6))  # keystone
        # Arch cutout & dark walnut frame
        for y in range(31, 50):
            inset = 2 if y == 31 else (1 if y == 32 else 0)
            ax0, ax1 = wx0 + inset, wx1 - inset
            cv.set(ax0, y, pb.c("darkwood", 1))
            cv.set(ax1, y, pb.c("darkwood", 1))
            for x in range(ax0 + 1, ax1):
                if y == 31 or (y == 32 and x in (ax0 + 1, ax1 - 1)):
                    col = pb.c("darkwood", 2)
                elif y < 39:
                    col = pb.c("cream", 6 if y < 36 else 5)
                else:
                    col = pb.c("cream", 4 if (x + y) % 4 != 0 else 3)
                cv.set(x, y, col)
        # Walnut center mullion & transom bar (classic cafe arch, zero white X)
        cv.vline(wx0 + 7, 32, 49, pb.c("darkwood", 2))
        cv.hline(wx0 + 1, wx1 - 1, 39, pb.c("darkwood", 2))
        # Glowing brass pendant lamp inside upper arch
        cv.vline(wx0 + 4, 32, 34, pb.c("darkwood", 3))
        cv.hline(wx0 + 3, wx0 + 5, 35, pb.c("orange", 4))
        cv.set(wx0 + 4, 36, pb.c("yellow", 5))
        # Cozy lounge table, coffee cup & green plant inside lower pane
        cv.rect(wx0 + 3, 46, wx0 + 11, 48, pb.c("wood", 2))
        cv.set(wx0 + 5, 45, pb.c("white", 6))
        cv.rect(wx0 + 9, 44, wx0 + 11, 46, pb.c("foliage", 4))
        cv.set(wx0 + 10, 43, pb.c("foliage", 5))
        # Projecting limestone sill (y=50)
        cv.hline(wx0 - 1, wx1 + 1, 50, pb.c("stone", 6))
        cv.hline(wx0 - 1, wx1 + 1, 51, pb.c("brick", 1))

    # --- Bold 15px Espresso-Wood & Brass Framed Fascia Signboard (y=51..65: 11px interior y=53..63) ---
    cv.frame(2, 51, 76, 65, pb.c("darkwood", 0))
    # Burnished brass inner border
    cv.frame(3, 52, 75, 64, pb.c("yellow", 3))
    cv.hline(3, 74, 52, pb.c("yellow", 5))
    cv.vline(3, 52, 63, pb.c("yellow", 4))
    # Espresso-wood fascia background (x=4..74, y=53..63)
    for y in range(53, 64):
        base = pb.c("darkwood", 2 if y in (53, 54, 59) else 1)
        cv.hline(4, 74, y, base)
        for gx in range(7, 72, 11):
            cv.set(gx + (y % 3), y, pb.c("wood", 1))

    # Left steaming porcelain cup + saucer icon (x=9..18, y=55..62)
    cv.set(12, 55, pb.c("yellow", 5))
    cv.set(15, 55, pb.c("cream", 4))
    cv.set(11, 56, pb.c("cream", 5))
    cv.set(14, 56, pb.c("yellow", 5))
    cv.rect(10, 58, 16, 61, pb.c("cream", 6))
    cv.vline(16, 58, 61, pb.c("cream", 4))
    cv.set(17, 59, pb.c("cream", 5))  # cup handle
    cv.set(17, 60, pb.c("cream", 4))
    cv.hline(9, 17, 62, pb.c("yellow", 4))  # brass saucer

    # Crisp 9w x 10h Hangul "커피공방" + 1px drop shadow (x=23..64, y=53..63)
    cv.text_hangul(23, 53, "커피공방", fg=pb.c("cream", 6), shadow=pb.c("darkwood", 0), gap=2, clip_y1=63)

    # --- Striped Canvas Awning (y=66..72, x=1..77) ---
    cv.hline(2, 76, 66, pb.c("darkwood", 0))
    for x in range(1, 78):
        stripe = ((x - 1) // 5) % 2 == 0
        for y in range(67, 72):
            if stripe:
                col = pb.c("foliage", 3 if y <= 68 else (2 if y <= 70 else 1))
            else:
                col = pb.c("cream", 6 if y <= 68 else (5 if y <= 70 else 3))
            cv.set(x, y, col)
        # Scalloped valance edge at y=72
        if ((x - 1) % 5) in (1, 2, 3):
            cv.set(x, 72, pb.c("foliage", 1) if stripe else pb.c("cream", 4))
    cv.hline(3, 75, 73, pb.c("darkwood", 0))  # under-awning shadow

    # --- 1F Walnut Storefront (y=74..93, entrance dx=2 x=32..47, doors x=28..51) ---
    cv.rect(3, 74, 75, 93, pb.c("darkwood", 1))
    for px0, px1 in ((3, 5), (24, 27), (52, 55), (73, 75)):
        for y in range(74, 93):
            cv.hline(px0, px1, y, pb.c("wood", 3 if (y - 74) % 6 != 5 else 2))
        cv.vline(px0, 74, 92, pb.c("wood", 4))
        cv.vline(px1, 74, 92, pb.c("darkwood", 1))
    cv.vline(3, 74, 93, pb.c("darkwood", 0))
    cv.vline(75, 74, 93, pb.c("darkwood", 0))

    # Left 1F Window (x=6..23, y=74..89): Warm Pastry Showcase & Espresso Bar
    cv.frame(6, 74, 23, 89, pb.c("darkwood", 0))
    cv.frame(7, 75, 22, 88, pb.c("wood", 4))
    cv.rect(8, 76, 21, 87, pb.c("cream", 6))
    cv.hline(9, 20, 76, pb.c("yellow", 5))
    # Copper espresso machine (x=9..13, y=79..83)
    cv.rect(9, 79, 13, 83, pb.c("orange", 3))
    cv.hline(9, 13, 79, pb.c("yellow", 5))
    cv.hline(9, 13, 83, pb.c("steel", 4))
    # Illuminated glass pastry display (x=14..21, y=81..87)
    cv.frame(14, 81, 21, 87, pb.c("wood", 3))
    cv.rect(15, 82, 20, 86, pb.c("cream", 5))
    for px, pcol in ((15, "orange"), (17, "yellow"), (19, "red")):
        cv.set(px, 83, pb.c(pcol, 4))
        cv.set(px + 1, 83, pb.c("cream", 6))
        cv.set(px, 85, pb.c("orange", 4))
    cv.rect(8, 84, 13, 87, pb.c("wood", 3))
    # Walnut wainscoting (y=90..92)
    cv.rect(6, 90, 23, 92, pb.c("wood", 2))
    cv.hline(6, 23, 90, pb.c("wood", 4))

    # Wood-Framed Double Glass Doors (x=28..51, y=74..92 inside x=24..55 bay)
    cv.frame(28, 74, 51, 92, pb.c("darkwood", 0))
    # Warm lit walnut transom (y=75..77)
    cv.rect(29, 75, 50, 77, pb.c("cream", 5))
    cv.vline(39, 75, 77, pb.c("wood", 3))
    cv.hline(29, 50, 78, pb.c("wood", 4))
    # Twin walnut door leaves (x=29..39 and x=40..50, y=79..92)
    for lx0, lx1, h_x in ((29, 39, 37), (40, 50, 42)):
        cv.frame(lx0, 79, lx1, 92, pb.c("wood", 4))
        cv.frame(lx0 + 1, 80, lx1 - 1, 89, pb.c("wood", 3))
        for y in range(81, 89):
            for x in range(lx0 + 2, lx1 - 1):
                col = pb.c("glass", 3 if y < 86 else 2)
                if (x - lx0 + y - 81) in (3, 4):
                    col = pb.c("glass", 5)
                cv.set(x, y, col)
        # Kickplate & brass pull handle
        cv.rect(lx0 + 1, 90, lx1 - 1, 91, pb.c("wood", 5))
        cv.vline(h_x, 84, 87, pb.c("yellow", 5))
    cv.vline(39, 79, 92, pb.c("darkwood", 0))

    # Right 1F Window (x=56..72, y=74..89): Copper Roaster Drum & Menu Board
    cv.frame(56, 74, 72, 89, pb.c("darkwood", 0))
    cv.frame(57, 75, 71, 88, pb.c("wood", 4))
    cv.rect(58, 76, 70, 87, pb.c("cream", 5))
    # Visible copper coffee roaster drum & hopper inside window
    cv.hline(60, 64, 77, pb.c("yellow", 4))
    cv.rect(61, 78, 63, 79, pb.c("orange", 4))
    cv.rect(59, 80, 66, 85, pb.c("rooftile", 4))
    cv.hline(60, 65, 81, pb.c("orange", 5))
    cv.rect(61, 82, 63, 83, pb.c("kuro", 1))
    cv.rect(67, 83, 69, 86, pb.c("straw", 3))  # burlap bean sack
    # Walnut wainscoting + wooden menu easel & potted shrub in front
    cv.rect(56, 90, 72, 92, pb.c("wood", 2))
    cv.hline(56, 72, 90, pb.c("wood", 4))
    # Tiny chalkboard easel (x=57..61, y=87..92)
    cv.frame(57, 87, 61, 92, pb.c("cedar", 5))
    cv.rect(58, 88, 60, 91, pb.c("kuro", 1))
    cv.hline(58, 60, 89, pb.c("cream", 6))
    # Potted shrub on right pier (x=69..74, y=85..92)
    cv.rect(70, 89, 73, 92, pb.c("brick", 4))
    cv.rect(69, 86, 74, 88, pb.c("foliage", 4))
    cv.hline(70, 73, 85, pb.c("foliage", 5))

    # --- Stone Threshold & Contact Shadow (y=93..95) ---
    cv.rect(3, 93, 27, 94, pb.c("stone", 2))
    cv.rect(52, 93, 75, 94, pb.c("stone", 2))
    cv.rect(28, 93, 51, 94, pb.c("stone", 5))
    cv.hline(29, 50, 93, pb.c("stone", 6))
    cv.hline(2, 77, 95, pb.c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-shop-A.png (80x112, 5x7, entrance dx=2 x=32..47)
#    2-story limestone & terracotta fashion/lifestyle select shop (의류잡화)
# ---------------------------------------------------------------------------
def build_shop_a(pb: PaletteBank) -> Canvas:
    cv = Canvas(80, 112)

    # Right drop shadow
    cv.rect(76, 5, 77, 110, pb.c("asphalt", 1))

    # --- 3/4 Recessed Stone Roof (y=2..27, 26px top slab) ---
    cv.frame(3, 2, 75, 27, pb.c("stone", 0))
    # Limestone & terracotta parapet coping
    cv.hline(4, 74, 3, pb.c("cream", 6))
    cv.hline(4, 74, 4, pb.c("rooftile", 4))
    cv.vline(4, 3, 26, pb.c("cream", 5))
    cv.vline(5, 4, 26, pb.c("rooftile", 3))
    cv.vline(73, 4, 26, pb.c("rooftile", 2))
    cv.vline(74, 3, 26, pb.c("stone", 2))
    cv.hline(4, 74, 26, pb.c("cream", 5))

    # Recessed stone roof slab (x=6..72, y=5..25)
    cv.hline(6, 72, 5, pb.c("stone", 1))
    cv.hline(6, 72, 6, pb.c("stone", 2))
    for y in range(7, 26):
        for x in range(6, 73):
            if (y - 7) % 6 == 5 or ((x + ((y - 7) // 6) * 5) % 11 == 0):
                col = pb.c("stone", 2)
            else:
                col = pb.c("stone", 3 if (x * 7 + y * 3) % 5 == 0 else 4)
            cv.set(x, y, col)

    # Boutique Glass Skylight (x=10..33, y=9..21)
    cv.rect(12, 11, 35, 22, pb.c("stone", 2))
    cv.frame(10, 9, 33, 21, pb.c("kuro", 1))
    cv.frame(11, 10, 32, 20, pb.c("rooftile", 4))
    for y in range(11, 20):
        for x in range(12, 32):
            if x in (18, 25):
                col = pb.c("kuro", 2)
            elif (x + y) % 8 in (0, 1):
                col = pb.c("glass", 6)
            elif y >= 17:
                col = pb.c("cream", 5)
            else:
                col = pb.c("glass", 4)
            cv.set(x, y, col)

    # Twin AC Condenser Units (x=41..53 and x=57..69, y=9..18)
    draw_single_ac_unit(cv, pb, 41, 9, pb.c("stone", 2))
    draw_single_ac_unit(cv, pb, 57, 9, pb.c("stone", 2))

    # --- 2F Limestone & Terracotta Boutique Facade (y=28..63) ---
    # Terracotta & cream dentil cornice (y=28..31)
    cv.frame(2, 28, 76, 31, pb.c("stone", 0))
    cv.hline(3, 75, 28, pb.c("cream", 6))
    for x in range(3, 76):
        cv.set(x, 29, pb.c("rooftile", 4 if (x % 3) != 0 else 2))
    cv.hline(3, 75, 30, pb.c("cream", 4))
    cv.hline(3, 75, 31, pb.c("stone", 1))

    # Dressed warm limestone ashlar wall (x=3..75, y=32..63)
    cv.vline(3, 32, 63, pb.c("stone", 0))
    cv.vline(75, 32, 63, pb.c("stone", 0))
    for y in range(32, 64):
        course = (y - 32) // 5
        for x in range(4, 75):
            if (y - 32) % 5 == 4:
                col = pb.c("cream", 3)
            elif (x + course * 5) % 9 == 0:
                col = pb.c("cream", 3)
            else:
                col = pb.c("cream", 5 if (x * 3 + y * 7) % 6 != 0 else 4)
            cv.set(x, y, col)

    # Terracotta fluted pilaster accents (x=4..6, 28..30, 49..51, 72..74)
    for px0 in (4, 28, 49, 72):
        for y in range(32, 63):
            cv.set(px0, y, pb.c("rooftile", 4))
            cv.set(px0 + 1, y, pb.c("brick", 5 if (y - 32) % 4 != 3 else 3))
            cv.set(px0 + 2, y, pb.c("rooftile", 2))

    # 3 Tall 2F Boutique Windows (x=9..25, x=32..47, x=54..70, y=35..59)
    rack_palettes = (
        ("red", "cream", "navy", "yellow"),
        ("teal", "orange", "cream", "pink"),
        ("navy", "yellow", "red", "teal"),
    )
    for idx, (wx0, wx1) in enumerate(((9, 25), (32, 47), (54, 70))):
        # Terracotta lintel + cream keystone
        cv.hline(wx0, wx1, 34, pb.c("rooftile", 3))
        mid = (wx0 + wx1) // 2
        cv.rect(mid - 1, 33, mid + 1, 34, pb.c("cream", 6))
        # Dark bronze frame & warm lit boutique interior
        cv.frame(wx0, 35, wx1, 59, pb.c("darkwood", 1))
        cv.frame(wx0 + 1, 36, wx1 - 1, 58, pb.c("yellow", 3))
        cv.rect(wx0 + 2, 37, wx1 - 2, 57, pb.c("cream", 5))
        # Track spotlights at ceiling
        cv.hline(wx0 + 2, wx1 - 2, 37, pb.c("darkwood", 2))
        for lx in range(wx0 + 4, wx1 - 2, 5):
            cv.set(lx, 38, pb.c("yellow", 5))
            cv.hline(lx - 1, lx + 1, 39, pb.c("cream", 6))
        # Transom bar (y=42)
        cv.hline(wx0 + 1, wx1 - 1, 42, pb.c("darkwood", 2))
        # Brass garment rack + hanging fashion pieces (y=46..55)
        cv.hline(wx0 + 3, wx1 - 3, 46, pb.c("yellow", 4))
        cols = rack_palettes[idx]
        for gi, gcol in enumerate(cols):
            gx = wx0 + 3 + gi * 3
            if gx + 1 <= wx1 - 3:
                cv.set(gx, 47, pb.c("yellow", 3))
                cv.rect(gx, 48, gx + 1, 54, pb.c(gcol, 4 if gcol != "cream" else 6))
                cv.vline(gx + 1, 48, 54, pb.c(gcol, 3 if gcol != "cream" else 4))
        # Wooden display plinth
        cv.hline(wx0 + 2, wx1 - 2, 56, pb.c("wood", 4))
        cv.hline(wx0 + 2, wx1 - 2, 57, pb.c("wood", 2))
        # Limestone sill (y=60..61)
        cv.hline(wx0 - 1, wx1 + 1, 60, pb.c("cream", 6))
        cv.hline(wx0 - 1, wx1 + 1, 61, pb.c("stone", 3))

    # --- Bold 15px Burgundy & Ivory Framed Fascia Signboard (y=63..77: 11px interior y=65..75) ---
    cv.frame(2, 63, 76, 77, pb.c("maple", 0))
    # Ivory & brass frame
    cv.frame(3, 64, 75, 76, pb.c("cream", 6))
    # Rich burgundy fascia field (x=4..74, y=65..75)
    for y in range(65, 76):
        col = pb.c("maple", 3 if y <= 66 else (2 if y <= 72 else 1))
        cv.hline(4, 74, y, col)
    cv.hline(4, 74, 65, pb.c("yellow", 4))

    # Left brass coat-hanger emblem (x=9..18, y=67..74)
    cv.hline(13, 14, 67, pb.c("yellow", 5))
    cv.set(14, 68, pb.c("yellow", 5))
    cv.set(13, 69, pb.c("yellow", 5))
    cv.hline(11, 16, 70, pb.c("yellow", 5))
    cv.hline(9, 18, 71, pb.c("yellow", 5))
    cv.hline(9, 18, 72, pb.c("yellow", 4))
    # Tiny draped ivory scarf on hanger
    cv.rect(12, 72, 15, 74, pb.c("cream", 6))

    # Crisp 9w x 10h Hangul "의류잡화" + 1px drop shadow (x=23..64, y=65..75)
    cv.text_hangul(23, 65, "의류잡화", fg=pb.c("cream", 6), shadow=pb.c("maple", 0), gap=2, clip_y1=75)

    # --- 1F Brass-Trimmed Boutique Storefront (y=78..109, entrance dx=2 x=32..47) ---
    cv.hline(2, 76, 78, pb.c("yellow", 4))
    cv.hline(2, 76, 79, pb.c("maple", 1))

    # Limestone & terracotta piers (x=3..6, 29..31, 48..50, 73..75)
    cv.rect(3, 80, 75, 109, pb.c("darkwood", 1))
    for px0, px1 in ((3, 6), (29, 31), (48, 50), (73, 75)):
        for y in range(80, 109):
            cv.hline(px0, px1, y, pb.c("cream", 5 if (y - 80) % 6 != 5 else 3))
        cv.vline(px0, 80, 108, pb.c("cream", 6))
        cv.vline(px1, 80, 108, pb.c("rooftile", 3))
    cv.vline(3, 80, 109, pb.c("stone", 0))
    cv.vline(75, 80, 109, pb.c("stone", 0))

    # Helper to draw a boutique mannequin at (mx, my_head)
    def draw_mannequin(mx: int, top_col: str, skirt_col: str) -> None:
        cv.rect(mx + 1, 87, mx + 2, 88, pb.c("cream", 4))  # head/neck
        cv.rect(mx, 89, mx + 3, 94, pb.c(top_col, 4))      # jacket/top
        cv.vline(mx + 3, 89, 94, pb.c(top_col, 3))
        cv.hline(mx + 1, mx + 2, 89, pb.c("white", 6))     # collar/scarf
        cv.rect(mx, 95, mx + 3, 99, pb.c(skirt_col, 4 if skirt_col != "cream" else 6))
        cv.vline(mx + 1, 100, 102, pb.c("wood", 2))        # stand pole
        cv.hline(mx, mx + 3, 102, pb.c("yellow", 4))       # brass stand base

    # Left Brass-Trimmed Mannequin Display Window (x=7..28, y=80..104)
    cv.frame(7, 80, 28, 104, pb.c("maple", 0))
    cv.frame(8, 81, 27, 103, pb.c("yellow", 4))
    cv.hline(8, 26, 81, pb.c("yellow", 5))
    cv.rect(9, 82, 26, 102, pb.c("cream", 5))
    cv.hline(10, 25, 82, pb.c("yellow", 5))
    draw_mannequin(11, "red", "cream")
    draw_mannequin(17, "navy", "blue")
    # Leather handbag on display pedestal (x=22..25, y=95..102)
    cv.rect(22, 98, 25, 102, pb.c("cream", 3))
    cv.rect(22, 95, 25, 97, pb.c("wood", 5))
    cv.hline(23, 24, 94, pb.c("yellow", 4))
    # Terracotta & brass dado base (y=105..108)
    cv.rect(7, 105, 28, 108, pb.c("rooftile", 3))
    cv.hline(7, 28, 105, pb.c("yellow", 4))
    cv.hline(7, 28, 108, pb.c("maple", 0))

    # Centered Boutique Glass Door strictly at dx=2 (x=32..47, y=80..108)
    cv.frame(32, 80, 47, 108, pb.c("darkwood", 0))
    # Brass-framed illuminated fanlight transom (y=81..85)
    cv.frame(33, 81, 46, 85, pb.c("yellow", 4))
    cv.rect(34, 82, 45, 84, pb.c("cream", 6))
    cv.vline(39, 82, 84, pb.c("yellow", 4))
    cv.vline(40, 82, 84, pb.c("yellow", 3))
    # Brass-framed single/boutique glass door (x=33..46, y=86..108)
    cv.frame(33, 86, 46, 108, pb.c("yellow", 4))
    cv.vline(33, 86, 107, pb.c("yellow", 5))
    cv.frame(34, 87, 45, 104, pb.c("darkwood", 2))
    for y in range(88, 104):
        for x in range(35, 45):
            if y < 93:
                col = pb.c("cream", 5) if (x + y) % 6 != 0 else pb.c("yellow", 5)
            elif y < 100:
                col = pb.c("glass", 3)
            else:
                col = pb.c("wood", 4)
            if (x - 35 + y - 88) in (4, 5) and 90 <= y <= 98:
                col = pb.c("glass", 5)
            cv.set(x, y, col)
    # Tall brass boutique pull bar + kickplate
    cv.vline(43, 93, 99, pb.c("yellow", 5))
    cv.rect(34, 105, 45, 107, pb.c("yellow", 3))
    cv.hline(34, 45, 105, pb.c("yellow", 5))

    # Right Brass-Trimmed Mannequin & Lifestyle Display Window (x=51..72, y=80..104)
    cv.frame(51, 80, 72, 104, pb.c("maple", 0))
    cv.frame(52, 81, 71, 103, pb.c("yellow", 4))
    cv.hline(52, 70, 81, pb.c("yellow", 5))
    cv.rect(53, 82, 70, 102, pb.c("cream", 5))
    cv.hline(54, 69, 82, pb.c("yellow", 5))
    draw_mannequin(55, "teal", "cream")
    # Lifestyle wooden shelving unit (x=61..69, y=86..102)
    cv.vline(61, 86, 102, pb.c("wood", 3))
    cv.vline(69, 86, 102, pb.c("wood", 3))
    for sy, items in (
        (90, (("orange", 4), ("white", 6))),
        (95, (("pink", 4), ("yellow", 5))),
        (100, (("blue", 4), ("red", 4))),
    ):
        cv.hline(61, 69, sy, pb.c("wood", 4))
        cv.rect(62, sy - 2, 64, sy - 1, pb.c(items[0][0], items[0][1]))
        cv.rect(66, sy - 2, 68, sy - 1, pb.c(items[1][0], items[1][1]))
    # Terracotta & brass dado base (y=105..108)
    cv.rect(51, 105, 72, 108, pb.c("rooftile", 3))
    cv.hline(51, 72, 105, pb.c("yellow", 4))
    cv.hline(51, 72, 108, pb.c("maple", 0))

    # --- Limestone Threshold strictly at dx=2 (x=32..47, y=109..111) ---
    cv.rect(3, 109, 31, 110, pb.c("stone", 2))
    cv.rect(48, 109, 75, 110, pb.c("stone", 2))
    cv.rect(32, 109, 47, 110, pb.c("cream", 5))
    cv.hline(33, 46, 109, pb.c("cream", 6))
    cv.hline(2, 77, 111, pb.c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-office-A.png (96x112, 6x7, entrance dx=2..3 x=32..63, doors x=34..61)
#    3-story modern granite & sky-tinted curtain-wall office (세무회계)
# ---------------------------------------------------------------------------
def build_office_a(pb: PaletteBank) -> Canvas:
    cv = Canvas(96, 112)

    # Right building drop shadow
    cv.rect(92, 6, 93, 110, pb.c("asphalt", 1))

    # --- 3/4 Recessed Gravel/Urethane Roof (y=2..27, 26px top slab) ---
    cv.frame(3, 3, 91, 27, pb.c("steel", 0))
    cv.hline(4, 90, 4, pb.c("coolwhite", 5))
    cv.hline(4, 90, 5, pb.c("steel", 4))
    cv.vline(4, 4, 26, pb.c("coolwhite", 4))
    cv.vline(5, 5, 26, pb.c("steel", 3))
    cv.vline(89, 5, 26, pb.c("steel", 3))
    cv.vline(90, 4, 26, pb.c("steel", 2))
    cv.hline(4, 90, 26, pb.c("coolwhite", 4))

    # Recessed gravel/urethane slab (x=6..88, y=6..25)
    cv.hline(6, 88, 6, pb.c("steel", 1))
    cv.hline(6, 88, 7, pb.c("pavement", 1))
    for y in range(8, 26):
        for x in range(6, 89):
            if (x - 6) % 16 == 0 or (y - 8) == 9:
                col = pb.c("pavement", 2)
            else:
                # 2px clustered aggregate texture (zero 1px noise)
                h = ((x // 2) * 7 + (y // 2) * 11) % 7
                col = pb.c("pavement", 3 if h in (0, 1, 2, 3) else 2)
                if h == 6:
                    col = pb.c("steel", 3)
            cv.set(x, y, col)

    # Stairhead Penthouse (x=9..30, y=1..18)
    cv.rect(12, 7, 34, 19, pb.c("pavement", 1))  # penthouse shadow
    cv.frame(8, 1, 31, 3, pb.c("steel", 1))
    cv.hline(9, 30, 2, pb.c("coolwhite", 5))
    cv.frame(9, 4, 30, 17, pb.c("steel", 1))
    for y in range(5, 17):
        cv.hline(10, 28, y, pb.c("coolwhite", 3 if (y - 5) % 4 != 3 else 2))
    cv.vline(10, 5, 16, pb.c("coolwhite", 4))
    cv.vline(29, 5, 16, pb.c("steel", 2))
    # Louvers + steel access door on penthouse
    for ly in (7, 9, 11):
        cv.hline(12, 18, ly, pb.c("steel", 2))
    cv.frame(21, 7, 27, 16, pb.c("kuro", 1))
    cv.rect(22, 8, 26, 15, pb.c("steel", 3))
    cv.set(25, 12, pb.c("yellow", 4))

    # HVAC Galvanized Ductwork (x=37..52, y=13..18) + Twin Industrial Chillers (x=52..85)
    cv.rect(38, 15, 53, 19, pb.c("pavement", 1))
    cv.frame(37, 12, 52, 17, pb.c("steel", 1))
    cv.hline(38, 51, 13, pb.c("steel", 6))
    cv.rect(38, 14, 51, 16, pb.c("steel", 4))
    cv.vline(43, 13, 16, pb.c("steel", 2))
    cv.vline(48, 13, 16, pb.c("steel", 2))
    draw_twin_ac_unit(cv, pb, 52, 8, pb.c("pavement", 1))
    draw_single_ac_unit(cv, pb, 76, 9, pb.c("pavement", 1))

    # --- 2F & 3F Articulated Granite Pilasters & Curtain-Wall Windows (y=28..72) ---
    cv.frame(2, 28, 92, 30, pb.c("steel", 0))
    cv.hline(3, 91, 28, pb.c("coolwhite", 5))
    cv.hline(3, 91, 29, pb.c("steel", 4))
    cv.hline(3, 91, 30, pb.c("steel", 1))

    # Background granite facade & spandrel bands (x=3..91, y=31..72)
    cv.vline(3, 31, 72, pb.c("steel", 0))
    cv.vline(91, 31, 72, pb.c("steel", 0))
    for y in range(31, 73):
        for x in range(4, 91):
            if (y - 31) % 6 == 5:
                col = pb.c("steel", 3)
            elif (x + ((y - 31) // 6) * 7) % 13 == 0:
                col = pb.c("steel", 3)
            else:
                col = pb.c("coolwhite", 3 if (x * 5 + y * 3) % 5 != 0 else 4)
            cv.set(x, y, col)

    # Projecting articulated pilasters (x=4..8, 30..34, 60..64, 86..90)
    for px0 in (4, 30, 60, 86):
        for y in range(31, 73):
            shade = 4 if (y - 31) % 6 != 5 else 3
            cv.hline(px0, px0 + 4, y, pb.c("coolwhite", shade))
        cv.vline(px0, 31, 72, pb.c("coolwhite", 5))
        cv.vline(px0 + 4, 31, 72, pb.c("steel", 2))

    # Helper to draw a sky-tinted mullioned curtain-wall window bay (zero white X!)
    def draw_curtain_bay(bx0: int, bx1: int, by0: int, by1: int, seed: int) -> None:
        cv.frame(bx0, by0, bx1, by1, pb.c("kuro", 1))
        cv.frame(bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, pb.c("steel", 4))
        w_in = (bx1 - 1) - (bx0 + 1)
        m1 = bx0 + 1 + w_in // 3
        m2 = bx0 + 1 + (2 * w_in) // 3
        transom_y = by0 + 5
        for y in range(by0 + 2, by1 - 1):
            for x in range(bx0 + 2, bx1 - 1):
                if x in (m1, m2) or y == transom_y:
                    col = pb.c("kuro", 2)
                else:
                    # Subtle sky-tinted glass gradient + soft diagonal sky reflection
                    diag = (x - bx0) + (y - by0)
                    if y < transom_y:
                        # Upper transom with subtle Venetian blind slats on select bays
                        col = pb.c("coolwhite", 4) if (seed + x // 7) % 3 == 0 and y % 2 == 0 else pb.c("glass", 4)
                    elif diag in (8, 9, 10, 17, 18):
                        col = pb.c("glass", 5 if diag != 9 else 6)
                    elif y >= by1 - 4:
                        col = pb.c("tile", 2 if (x + seed) % 5 == 0 else 3)
                    else:
                        col = pb.c("glass", 3 if y < by0 + 11 else 2)
                cv.set(x, y, col)
        # Granite sill below bay
        cv.hline(bx0 - 1, bx1 + 1, by1 + 1, pb.c("coolwhite", 5))
        cv.hline(bx0 - 1, bx1 + 1, by1 + 2, pb.c("steel", 2))

    # 3F Windows (y=32..48) & 2F Windows (y=53..69) across 3 bays
    for idx, (bx0, bx1) in enumerate(((9, 29), (35, 59), (65, 85))):
        draw_curtain_bay(bx0, bx1, 32, 48, seed=idx + 1)
        draw_curtain_bay(bx0, bx1, 53, 69, seed=idx + 4)

    # --- Bold 15px Deep-Navy & Silver Framed Fascia Signboard (y=72..86: 11px interior y=74..84) ---
    cv.frame(3, 72, 91, 86, pb.c("navy", 0))
    # Brushed silver/steel frame
    cv.frame(4, 73, 90, 85, pb.c("coolwhite", 5))
    # Deep-navy fascia field (x=5..89, y=74..84)
    for y in range(74, 85):
        col = pb.c("blue", 1) if y <= 76 else (pb.c("navy", 2) if y <= 80 else pb.c("navy", 1))
        cv.hline(5, 89, y, col)

    # Left silver & gold balance-scale / tax emblem (x=15..24, y=76..83)
    cv.frame(15, 76, 24, 83, pb.c("coolwhite", 4))
    cv.rect(16, 77, 23, 82, pb.c("navy", 0))
    cv.vline(19, 77, 82, pb.c("yellow", 5))
    cv.vline(20, 77, 82, pb.c("yellow", 4))
    cv.hline(17, 22, 78, pb.c("yellow", 5))
    cv.set(17, 79, pb.c("coolwhite", 5))
    cv.set(22, 79, pb.c("coolwhite", 5))
    cv.hline(16, 18, 80, pb.c("yellow", 4))
    cv.hline(21, 23, 80, pb.c("yellow", 4))
    cv.hline(18, 21, 82, pb.c("yellow", 5))

    # Crisp 9w x 10h Hangul "세무회계" + 1px drop shadow (x=30..74, y=74..84)
    cv.text_hangul(30, 74, "세무회계", fg=pb.c("white", 6), shadow=pb.c("navy", 0), gap=3, clip_y1=84)

    # --- 1F Granite Commercial Lobby (y=87..109, entrance dx=2..3 x=32..63, doors x=34..61) ---
    cv.hline(3, 91, 87, pb.c("coolwhite", 5))
    cv.rect(3, 88, 91, 109, pb.c("kuro", 1))

    # Polished granite piers (x=3..8, 29..33, 62..66, 87..91)
    for px0, px1 in ((3, 8), (29, 33), (62, 66), (87, 91)):
        for y in range(88, 109):
            shade = 3 if (y - 88) % 6 != 5 else 2
            cv.hline(px0, px1, y, pb.c("concrete", shade))
        cv.vline(px0, 88, 108, pb.c("concrete", 4))
        cv.vline(px1, 88, 108, pb.c("pavement", 1))
    cv.vline(3, 88, 109, pb.c("steel", 0))
    cv.vline(91, 88, 109, pb.c("steel", 0))

    # Brushed steel tenant directory plaque on right lobby pier (x=63..65, y=93..100)
    cv.frame(63, 93, 65, 100, pb.c("kuro", 1))
    cv.rect(64, 94, 64, 99, pb.c("coolwhite", 5))
    cv.set(64, 94, pb.c("blue", 3))
    cv.set(64, 97, pb.c("yellow", 4))

    # Left & Right 1F Office Windows (x=9..28 and x=67..86, y=89..104)
    for wx0, wx1 in ((9, 28), (67, 86)):
        cv.frame(wx0, 89, wx1, 104, pb.c("kuro", 1))
        cv.frame(wx0 + 1, 90, wx1 - 1, 103, pb.c("steel", 4))
        mid = (wx0 + wx1) // 2
        for y in range(91, 103):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid:
                    col = pb.c("kuro", 2)
                elif y <= 95:
                    col = pb.c("coolwhite", 4 if y % 2 == 0 else 2)  # office blinds
                elif (x + y) % 8 == 0:
                    col = pb.c("glass", 5)
                else:
                    col = pb.c("glass", 2 if y >= 100 else 3)
                cv.set(x, y, col)
        # Indoor potted plant silhouette + dark granite plinth (y=105..108)
        cv.rect(wx0 + 3, 99, wx0 + 6, 101, pb.c("foliage", 3))
        cv.rect(wx0 + 4, 102, wx0 + 5, 102, pb.c("wood", 3))
        cv.rect(wx0, 105, wx1, 108, pb.c("pavement", 1))
        cv.hline(wx0, wx1, 105, pb.c("steel", 4))

    # Granite-Framed Double Glass Lobby Doors (x=34..61, y=88..108 inside x=32..63 bay)
    # Brushed stainless lobby canopy (x=32..63, y=88..91)
    cv.frame(32, 88, 63, 90, pb.c("steel", 1))
    cv.hline(33, 62, 88, pb.c("coolwhite", 5))
    cv.hline(33, 62, 89, pb.c("steel", 4))
    # Warm lobby recessed downlights under canopy (y=91..92)
    cv.rect(34, 91, 61, 93, pb.c("cream", 5))
    for lx in (38, 45, 50, 57):
        cv.hline(lx - 1, lx + 1, 91, pb.c("yellow", 5))
    cv.hline(34, 61, 93, pb.c("steel", 4))

    # Double glass lobby doors (x=34..47 and x=48..61, y=94..108)
    cv.frame(34, 94, 61, 108, pb.c("kuro", 1))
    for lx0, lx1, hx in ((35, 47, 45), (48, 60, 50)):
        cv.frame(lx0, 94, lx1, 108, pb.c("steel", 5))
        for y in range(95, 107):
            for x in range(lx0 + 1, lx1):
                if y < 99:
                    col = pb.c("cream", 4)
                elif y < 104:
                    col = pb.c("glass", 3)
                else:
                    col = pb.c("cream", 5)  # warm marble lobby floor
                if (x - lx0 + y - 95) in (3, 4):
                    col = pb.c("glass", 5)
                cv.set(x, y, col)
        # Chrome pull bar + stainless kickplate
        cv.vline(hx, 99, 103, pb.c("white", 6))
        cv.hline(lx0 + 1, lx1 - 1, 107, pb.c("steel", 4))
    cv.vline(47, 94, 108, pb.c("kuro", 1))
    cv.vline(48, 94, 108, pb.c("steel", 2))

    # --- Polished Granite Lobby Step across dx=2..3 (x=32..63, y=109..111) ---
    cv.rect(3, 109, 31, 110, pb.c("pavement", 1))
    cv.rect(64, 109, 91, 110, pb.c("pavement", 1))
    cv.rect(32, 109, 63, 110, pb.c("coolwhite", 4))
    cv.hline(33, 62, 109, pb.c("coolwhite", 5))
    cv.hline(2, 93, 111, pb.c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# 6. mc-bld-low3-A.png (96x128, 6x8, entrance dx=2..3 x=32..63, doors x=34..61)
#    3-story warm brick & cream-granite Korean 상가주택 (동네빵집)
# ---------------------------------------------------------------------------
def build_low3_a(pb: PaletteBank) -> Canvas:
    cv = Canvas(96, 128)

    # Right building drop shadow
    cv.rect(92, 6, 93, 126, pb.c("asphalt", 1))

    # --- 3/4 Green Urethane Roof (y=2..28, 27px top slab) ---
    cv.frame(3, 3, 91, 28, pb.c("brick", 0))
    cv.hline(4, 90, 4, pb.c("cream", 6))
    cv.hline(4, 90, 5, pb.c("cream", 4))
    cv.vline(4, 4, 27, pb.c("cream", 5))
    cv.vline(5, 5, 27, pb.c("brick", 3))
    cv.vline(89, 5, 27, pb.c("brick", 2))
    cv.vline(90, 4, 27, pb.c("cream", 2))
    cv.hline(4, 90, 27, pb.c("cream", 5))

    # Green urethane waterproof slab (x=6..88, y=6..26)
    cv.hline(6, 88, 6, pb.c("brick", 1))
    cv.hline(6, 88, 7, pb.c("midori", 2))
    for y in range(8, 27):
        for x in range(6, 89):
            if (x - 6) % 14 == 0 or (y - 8) == 9:
                col = pb.c("midori", 3)
            elif (x * 5 + y * 7) % 13 == 0:
                col = pb.c("midori", 5)
            else:
                col = pb.c("midori", 4)
            cv.set(x, y, col)

    # Stairhead Penthouse (옥탑 계단실, x=9..29, y=1..18)
    cv.rect(12, 8, 33, 20, pb.c("midori", 2))
    cv.frame(8, 1, 30, 4, pb.c("rooftile", 0))
    cv.hline(9, 29, 2, pb.c("rooftile", 5))
    cv.hline(9, 29, 3, pb.c("rooftile", 3))
    cv.frame(9, 5, 29, 18, pb.c("brick", 1))
    fill_brick_wall(cv, pb, 10, 6, 28, 17, warm_variant=True)
    # Penthouse steel door
    cv.frame(19, 8, 25, 17, pb.c("steel", 1))
    cv.rect(20, 9, 24, 16, pb.c("steel", 4))
    cv.set(23, 13, pb.c("yellow", 5))

    # Iconic Korean Blue Rooftop Water Tank (물탱크, x=65..82, y=3..19)
    cv.rect(68, 13, 85, 21, pb.c("midori", 2))  # tank shadow
    # Steel support stand (y=16..19)
    cv.rect(66, 16, 81, 19, pb.c("steel", 2))
    cv.hline(66, 81, 16, pb.c("steel", 4))
    cv.vline(68, 17, 19, pb.c("kuro", 1))
    cv.vline(73, 17, 19, pb.c("kuro", 1))
    cv.vline(79, 17, 19, pb.c("kuro", 1))
    # Ribbed blue cylindrical tank (x=66..81, y=4..15) + manway cap
    cv.rect(71, 2, 76, 3, pb.c("blue", 4))
    cv.hline(72, 75, 2, pb.c("blue", 5))
    cv.hline(68, 79, 4, pb.c("blue", 5))
    for y in range(5, 16):
        is_rib = y in (7, 10, 13)
        for x in range(66, 82):
            if x in (66, 81):
                col = pb.c("navy", 0)
            elif is_rib:
                col = pb.c("blue", 2 if x > 74 else 4)
            elif x <= 69:
                col = pb.c("blue", 4)
            elif x <= 72:
                col = pb.c("blue", 5)
            elif x <= 77:
                col = pb.c("blue", 3)
            else:
                col = pb.c("blue", 2)
            cv.set(x, y, col)
    # White PVC supply pipe down into roof
    cv.vline(64, 11, 18, pb.c("coolwhite", 5))
    cv.hline(64, 66, 11, pb.c("coolwhite", 5))

    # Rooftop Vegetable/Herb Planter Boxes (x=36..60, y=18..25)
    for px0 in (36, 49):
        cv.frame(px0, 21, px0 + 10, 25, pb.c("wood", 1))
        cv.rect(px0 + 1, 22, px0 + 9, 24, pb.c("wood", 4))
        cv.hline(px0 + 1, px0 + 9, 22, pb.c("cedar", 5))
        for dx, dy, fi in (
            (1, 19, 3), (2, 18, 5), (3, 19, 6), (4, 18, 4), (5, 19, 5),
            (6, 18, 6), (7, 19, 4), (8, 18, 5), (9, 19, 3),
            (2, 20, 3), (4, 20, 4), (6, 20, 3), (8, 20, 2),
        ):
            cv.set(px0 + dx, dy, pb.c("foliage", fi))
        cv.set(px0 + 3, 18, pb.c("red", 4))
        cv.set(px0 + 7, 19, pb.c("yellow", 5))

    # --- 2F & 3F Warm Brick Residential Facade (y=29..83) ---
    cv.frame(2, 29, 92, 31, pb.c("brick", 0))
    cv.hline(3, 91, 29, pb.c("cream", 6))
    cv.hline(3, 91, 30, pb.c("cream", 4))
    cv.hline(3, 91, 31, pb.c("brick", 1))

    fill_brick_wall(cv, pb, 4, 32, 90, 83, warm_variant=True)
    cv.vline(3, 32, 83, pb.c("brick", 0))
    cv.vline(91, 32, 83, pb.c("brick", 0))

    # Cream-granite corner quoins & floor belt course (y=56..58)
    for qy in range(33, 82, 6):
        cv.rect(4, qy, 7, min(82, qy + 3), pb.c("cream", 5))
        cv.hline(4, 7, qy, pb.c("cream", 6))
        cv.rect(87, qy, 90, min(82, qy + 3), pb.c("cream", 4))
        cv.hline(87, 90, qy, pb.c("cream", 5))
    cv.hline(3, 91, 56, pb.c("cream", 6))
    cv.hline(3, 91, 57, pb.c("cream", 4))
    cv.hline(3, 91, 58, pb.c("brick", 1))

    # Helper to draw residential casement window + stone sill + iron flower-box railing
    def draw_res_window(wx0: int, wx1: int, wy0: int, wy1: int, warm_lit: bool, flower_col: str) -> None:
        # Cream stone lintel
        cv.hline(wx0, wx1, wy0 - 1, pb.c("cream", 5))
        # Outer dark contour & white PVC casement frame
        cv.frame(wx0, wy0, wx1, wy1, pb.c("brick", 0))
        cv.frame(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, pb.c("white", 6))
        mid = (wx0 + wx1) // 2
        cv.vline(mid, wy0 + 1, wy1 - 1, pb.c("white", 6))
        cv.vline(mid + 1, wy0 + 1, wy1 - 1, pb.c("coolwhite", 3))
        for y in range(wy0 + 2, wy1 - 1):
            for x in range(wx0 + 2, wx1 - 1):
                if x in (mid, mid + 1):
                    continue
                if warm_lit:
                    # Cozy curtain drapes on outer edges + warm home lamp glow
                    if x in (wx0 + 2, wx0 + 3, wx1 - 3, wx1 - 2):
                        col = pb.c("cream", 4 if y % 2 == 0 else 3)
                    else:
                        col = pb.c("cream", 6 if y < wy0 + 6 else 5)
                else:
                    if (x - wx0 + y - wy0) in (5, 6):
                        col = pb.c("glass", 5)
                    else:
                        col = pb.c("glass", 3 if y < wy0 + 8 else 2)
                cv.set(x, y, col)
        # Wrought-iron flower-box railing across bottom of window (wy1 - 3 .. wy1)
        cv.hline(wx0, wx1, wy1 - 3, pb.c("kuro", 1))
        for rx in range(wx0 + 1, wx1, 2):
            cv.vline(rx, wy1 - 3, wy1, pb.c("kuro", 1))
        # Terracotta flower box + blooms inside railing
        cv.rect(wx0 + 3, wy1 - 2, wx1 - 3, wy1 - 1, pb.c("brick", 4))
        for fx in range(wx0 + 3, wx1 - 2):
            cv.set(fx, wy1 - 3, pb.c("foliage", 4 if fx % 2 == 0 else 5))
            if fx % 3 == 1:
                cv.set(fx, wy1 - 4, pb.c(flower_col, 4 if flower_col != "yellow" else 5))
        # Projecting stone sill
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, pb.c("cream", 6))
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 2, pb.c("stone", 3))

    # 3F Windows (y=35..51) & 2F Windows (y=61..77)
    for idx, (wx0, wx1) in enumerate(((11, 29), (38, 57), (66, 84))):
        draw_res_window(wx0, wx1, 35, 51, warm_lit=(idx == 1), flower_col=("red", "yellow", "pink")[idx])
        draw_res_window(wx0, wx1, 61, 77, warm_lit=(idx != 1), flower_col=("pink", "red", "yellow")[idx])

    # Cream-granite podium cornice transition (y=84..85)
    cv.hline(2, 92, 84, pb.c("cream", 6))
    cv.hline(2, 92, 85, pb.c("cream", 3))

    # --- Bold 15px Warm-Ochre & Cream Framed Fascia Signboard (y=85..99: 11px interior y=87..97) ---
    cv.frame(3, 85, 91, 99, pb.c("darkwood", 0))
    # Cream & golden-ochre frame
    cv.frame(4, 86, 90, 98, pb.c("cream", 6))
    # Warm-ochre baked-crust fascia field (x=5..89, y=87..97)
    for y in range(87, 98):
        col = pb.c("orange", 2 if y <= 89 else 1) if y != 92 else pb.c("wood", 3)
        cv.hline(5, 89, y, col)
    cv.hline(5, 89, 87, pb.c("yellow", 4))

    # Left golden croissant / braided loaf emblem (x=14..25, y=89..96)
    cv.hline(17, 22, 89, pb.c("yellow", 5))
    cv.hline(15, 24, 90, pb.c("yellow", 4))
    cv.rect(14, 91, 25, 94, pb.c("orange", 4))
    cv.hline(15, 24, 95, pb.c("orange", 3))
    cv.hline(14, 16, 95, pb.c("yellow", 4))
    cv.hline(23, 25, 95, pb.c("yellow", 4))
    # Croissant segments & highlight glints
    for sx in (17, 20, 22):
        cv.vline(sx, 90, 94, pb.c("orange", 2))
    cv.hline(18, 19, 91, pb.c("cream", 6))
    cv.set(21, 91, pb.c("yellow", 5))

    # Crisp 9w x 10h Hangul "동네빵집" + 1px drop shadow (x=30..74, y=87..97)
    cv.text_hangul(30, 87, "동네빵집", fg=pb.c("cream", 6), shadow=pb.c("darkwood", 0), gap=3, clip_y1=97)

    # --- 1F Cream-Granite Bakery Storefront (y=100..125, entrance dx=2..3 x=32..63, doors x=34..61) ---
    # Short warm bakery valance trim (y=100..102)
    for x in range(3, 92):
        stripe = ((x - 3) // 4) % 2 == 0
        cv.set(x, 100, pb.c("orange", 4) if stripe else pb.c("cream", 6))
        cv.set(x, 101, pb.c("orange", 3) if stripe else pb.c("cream", 5))
    cv.hline(3, 91, 102, pb.c("darkwood", 1))

    # Cream-granite commercial piers (x=3..8, 29..33, 62..66, 87..91)
    cv.rect(3, 103, 91, 125, pb.c("darkwood", 1))
    for px0, px1 in ((3, 8), (29, 33), (62, 66), (87, 91)):
        for y in range(103, 125):
            shade = 5 if (y - 103) % 6 != 5 else 3
            cv.hline(px0, px1, y, pb.c("cream", shade))
        cv.vline(px0, 103, 124, pb.c("cream", 6))
        cv.vline(px1, 103, 124, pb.c("stone", 3))
    cv.vline(3, 103, 125, pb.c("stone", 0))
    cv.vline(91, 103, 125, pb.c("stone", 0))

    # Left & Right Glowing Bread-Tray Showcase Windows (x=9..28 and x=67..86, y=103..120)
    for wx0, wx1 in ((9, 28), (67, 86)):
        cv.frame(wx0, 103, wx1, 120, pb.c("darkwood", 0))
        cv.frame(wx0 + 1, 104, wx1 - 1, 119, pb.c("cedar", 5))
        cv.rect(wx0 + 2, 105, wx1 - 2, 118, pb.c("cream", 6))
        # Warm golden bakery downlights
        for lx in (wx0 + 5, wx0 + 10, wx0 + 15):
            cv.hline(lx - 1, lx + 1, 105, pb.c("yellow", 5))
        # 3 angled wooden bread-tray tiers packed with loaves & pastries
        for ty, loaves in (
            (109, (("orange", 4), ("yellow", 5), ("orange", 3), ("cream", 5))),
            (113, (("yellow", 4), ("red", 4), ("orange", 4), ("yellow", 5))),
            (117, (("orange", 3), ("cream", 5), ("orange", 4), ("cedar", 4))),
        ):
            cv.hline(wx0 + 2, wx1 - 2, ty + 1, pb.c("wood", 3))
            for li, (lcol, lidx) in enumerate(loaves):
                bx = wx0 + 3 + li * 4
                cv.rect(bx, ty - 1, min(wx1 - 3, bx + 2), ty, pb.c(lcol, lidx))
                cv.set(bx + 1, ty - 1, pb.c("yellow", 5))
        # Cream-granite & cedar wainscoting below showcase (y=121..124)
        cv.rect(wx0, 121, wx1, 124, pb.c("cream", 4))
        cv.hline(wx0, wx1, 121, pb.c("cedar", 5))
        cv.hline(wx0, wx1, 124, pb.c("stone", 2))

    # Double Glass Bakery Entrance at x=34..61 inside dx=2..3 (x=32..63)
    cv.frame(34, 103, 61, 124, pb.c("darkwood", 0))
    # Warm lit transom above double doors (y=104..107)
    cv.rect(35, 104, 60, 107, pb.c("cream", 6))
    cv.hline(38, 44, 105, pb.c("yellow", 5))
    cv.hline(51, 57, 105, pb.c("yellow", 5))
    cv.vline(47, 104, 107, pb.c("cedar", 4))
    cv.hline(35, 60, 108, pb.c("cedar", 5))

    # Cedar-framed double glass doors (x=35..47 and x=48..60, y=109..124)
    for lx0, lx1, hx in ((35, 47, 45), (48, 60, 50)):
        cv.frame(lx0, 109, lx1, 124, pb.c("cedar", 4))
        cv.frame(lx0 + 1, 110, lx1 - 1, 121, pb.c("wood", 3))
        for y in range(111, 121):
            for x in range(lx0 + 2, lx1 - 1):
                if y < 115:
                    col = pb.c("cream", 5)
                else:
                    col = pb.c("glass", 3 if y < 119 else 2)
                if (x - lx0 + y - 111) in (3, 4):
                    col = pb.c("glass", 5)
                cv.set(x, y, col)
        # Warm cedar kickplate & brass door handle
        cv.rect(lx0 + 1, 122, lx1 - 1, 123, pb.c("cedar", 5))
        cv.vline(hx, 115, 118, pb.c("yellow", 5))
    cv.vline(47, 109, 124, pb.c("darkwood", 0))

    # --- Cream-Granite Entrance Step across dx=2..3 (x=32..63, y=125..127) ---
    cv.rect(3, 125, 31, 126, pb.c("stone", 3))
    cv.rect(64, 125, 91, 126, pb.c("stone", 3))
    cv.rect(32, 125, 63, 126, pb.c("cream", 5))
    cv.hline(33, 62, 125, pb.c("cream", 6))
    cv.hline(2, 93, 127, pb.c("asphalt", 0))

    return cv


# ---------------------------------------------------------------------------
# Pre-Save Validation & Atomic Output
# ---------------------------------------------------------------------------
def validate_and_save(
    cv: Canvas, out_path: Path, allowed_rgb: set[tuple[int, int, int]]
) -> SpriteReport:
    """Validate sprite in memory + via verify_sprite BEFORE writing out_path."""
    im = cv.to_image()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_path.parent) as tmpdir:
        stage = Path(tmpdir) / out_path.name
        im.save(stage, format="PNG")
        rep = verify_sprite(stage, allowed_rgb, forbid_pure_black=True)
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise RuntimeError(
                f"Validation failed for {out_path.name}: {rep.errors} "
                f"(pv={rep.palette_violations}, av={rep.alpha_violations}, "
                f"pure_black={rep.pure_black_pixels})"
            )
        stage.replace(out_path)
    return verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)


def main() -> int:
    pb = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("mc-bld-conv-A.png", build_conv_a),
        ("mc-bld-conv-B.png", build_conv_b),
        ("mc-bld-cafe-A.png", build_cafe_a),
        ("mc-bld-shop-A.png", build_shop_a),
        ("mc-bld-office-A.png", build_office_a),
        ("mc-bld-low3-A.png", build_low3_a),
    ]

    passed = 0
    for filename, fn in builders:
        cv = fn(pb)
        rep = validate_and_save(cv, OUT_DIR / filename, allowed_rgb)
        if rep.ok:
            passed += 1
        print(
            f"[PASS] {filename:22s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )

    print(f"\nSummary: {passed}/{len(builders)} PASS -> {OUT_DIR.relative_to(ROOT)}")
    return 0 if passed == len(builders) else 1


if __name__ == "__main__":
    raise SystemExit(main())
