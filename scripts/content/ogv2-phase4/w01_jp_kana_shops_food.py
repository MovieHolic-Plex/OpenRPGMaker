#!/usr/bin/env python3
"""Worker OGv2 P4-01: Japanese Kana-Signboard Dining & Food Shopfronts (6 sprites, 1-pass).

Generates 6 authentic 3/4 top-down 2F Japanese neighborhood food/dining shopfronts (64x96, 4x6 tiles)
for `jp-city-ogv2` (`tiledata/jp-city/research/README.md` §5.1), strictly locked to `fable-city.json`
(pv=0, av=0, pure_black=0, authentic Hiragana/Katakana glyphs, zero Kanji-only/Hangul/Latin):
  1. jp-ogv2-bld-ramen.png          (64x96) - ラーメン (dark metal roof + hood, AC, crimson sign, 3-panel red noren, ticket box)
  2. jp-ogv2-bld-sushi.png          (64x96) - すし (kawara-trimmed roof, hinoki lattice, wood sign, indigo wave noren, menu case)
  3. jp-ogv2-bld-teishoku.png       (64x96) - めし (sheet-metal roof, beige mortar 2F, amber/cream sign, wax sample showcase)
  4. jp-ogv2-bld-izakaya-tanuki.png (64x96) - たぬき (dark slate roof, 2F sleeve sign, yakisugi timber, 2 akachochin, tanuki & crate)
  5. jp-ogv2-bld-kissaten-luna.png  (64x96) - ルナ (tiled parapet roof, brown brick, striped green awning, brass sconce, parfait stand)
  6. jp-ogv2-bld-wagashi.png        (64x96) - かしわや (kawara eaves, shikkui 2F window, purple/cream noren, dango counter & banner)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/jp-city/ogv2-phase4-jp/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed accessor for `fable-city.json` ramps (guarantees zero #000000 and pv=0)."""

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
    """Integer-grid RGBA pixel canvas with strictly binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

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
    ) -> int:
        if shadow is not None:
            for dy, r in enumerate(rows):
                for dx, ch in enumerate(r):
                    if ch == "1":
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow)
                        self.set(x0 + dx, y0 + dy + 1, shadow)
        max_w = 0
        for dy, r in enumerate(rows):
            max_w = max(max_w, len(r))
            for dx, ch in enumerate(r):
                if ch == "1":
                    self.set(x0 + dx, y0 + dy, fg)
        return max_w

    def kana_row(
        self,
        x0: int,
        y0: int,
        chars: Sequence[str],
        fg: RGBA,
        shadow: RGBA | None = None,
        gap: int = 2,
    ) -> None:
        cx = x0
        for k in chars:
            w = self.bitmap(cx, y0, KANA[k], fg, shadow=shadow)
            cx += w + gap

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([col for row in self.px for col in row])
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Hand-crafted Hiragana & Katakana pixel glyphs (crisp 1-pass readability)
# ---------------------------------------------------------------------------
KANA: dict[str, tuple[str, ...]] = {
    # Katakana: ラーメン (9h)
    "ラ": (
        "011111110",
        "011111110",
        "000000000",
        "111111111",
        "111111111",
        "000000110",
        "000001100",
        "000111000",
        "011100000",
    ),
    "ー": (
        "00000000",
        "00000000",
        "00000000",
        "11111110",
        "11111111",
        "00000000",
        "00000000",
        "00000000",
        "00000000",
    ),
    "メ": (
        "000000110",
        "000001110",
        "011001100",
        "001111000",
        "000111000",
        "001101100",
        "011000110",
        "111000000",
        "110000000",
    ),
    "ン": (
        "000000000",
        "011000000",
        "001100011",
        "000000111",
        "000001110",
        "000011100",
        "001111000",
        "111100000",
        "110000000",
    ),
    # Hiragana: すし (10h)
    "す10": (
        "0000011000",
        "0000011000",
        "1111111110",
        "0000011000",
        "0011111000",
        "0110011000",
        "0110011000",
        "0011111000",
        "0000011000",
        "0001110000",
    ),
    "し10": (
        "01100000",
        "01100000",
        "01100000",
        "01100000",
        "01100000",
        "01100000",
        "01100011",
        "01100111",
        "00111110",
        "00011100",
    ),
    # Hiragana: め (10h)
    "め10": (
        "00000011000",
        "00100011000",
        "00110111110",
        "00011101011",
        "01101101001",
        "11000110001",
        "11001100001",
        "01111000011",
        "00000001110",
        "00000011000",
    ),
    # Hiragana: たぬき (9h)
    "た": (
        "001100000",
        "001100000",
        "111110000",
        "011001111",
        "011000000",
        "011000000",
        "110001000",
        "110001111",
        "100000111",
    ),
    "ぬ": (
        "00100011000",
        "00100011000",
        "00110111110",
        "01011100011",
        "10001100001",
        "10011001111",
        "01110010011",
        "00000001110",
        "00000000011",
    ),
    "き": (
        "00011000",
        "01111110",
        "00001100",
        "01111111",
        "00000110",
        "00001100",
        "01000000",
        "01100000",
        "00111110",
    ),
    # Vertical sleeve Hiragana: おさけ (7w)
    "お7": (
        "0010000",
        "1111100",
        "0010011",
        "0111100",
        "1010010",
        "1110010",
        "0001100",
    ),
    "さ7": (
        "0001000",
        "1111110",
        "0000100",
        "0100000",
        "0100000",
        "0011110",
    ),
    "け7": (
        "1000100",
        "1011111",
        "1000100",
        "1000100",
        "1000100",
        "1100100",
        "0001000",
    ),
    # Katakana: ルナ (9h)
    "ル": (
        "0000011000",
        "0011011000",
        "0011011000",
        "0011011000",
        "0011011000",
        "0110011001",
        "0110011011",
        "1100011110",
        "1000001100",
    ),
    "ナ": (
        "000011000",
        "000011000",
        "111111111",
        "111111111",
        "000011000",
        "000011000",
        "000110000",
        "001110000",
        "011000000",
    ),
    # Hiragana: かしわや (9h)
    "か": (
        "001100000",
        "001100010",
        "111111011",
        "011011001",
        "011011001",
        "010011000",
        "110011000",
        "100111000",
        "000110000",
    ),
    "し": (
        "0110000",
        "0110000",
        "0110000",
        "0110000",
        "0110000",
        "0110001",
        "0110011",
        "0011110",
        "0001100",
    ),
    "わ": (
        "001100000",
        "001100000",
        "111111100",
        "011100110",
        "011100011",
        "111000011",
        "001000011",
        "001000110",
        "001001100",
    ),
    "や": (
        "000001100",
        "011000100",
        "001111110",
        "111100011",
        "001100011",
        "000101110",
        "000110000",
        "000011000",
        "000001000",
    ),
    # Small Hiragana for wagashi vertical banner: だんご
    "だ5": (
        "010011",
        "111100",
        "010110",
        "100000",
        "011110",
    ),
    "ん5": (
        "00100",
        "01000",
        "01110",
        "10010",
        "10001",
    ),
    "ご5": (
        "011011",
        "000000",
        "100000",
        "011110",
    ),
}


# ---------------------------------------------------------------------------
# Shared architectural helpers (3/4 roofs, kawara eaves, mortar, ground curb)
# ---------------------------------------------------------------------------
def draw_ground_plinth(cv: Canvas, pb: PaletteBank, x0: int = 2, x1: int = 61) -> None:
    """Grounded curb plinth & contact shadow (left-top light -> darker right/bottom)."""
    cv.hline(x0, x1, 94, pb.c("pavement", 2))
    cv.hline(x0 + 1, x1 - 8, 94, pb.c("pavement", 3))
    cv.hline(x0, x1 + 1, 95, pb.c("kuro", 0))
    # Right-side 1px drop shadow cast onto sidewalk
    cv.vline(x1 + 1, 88, 95, pb.c("pavement", 0))


def draw_kawara_roof(
    cv: Canvas,
    pb: PaletteBank,
    y_top: int,
    y_bot: int,
    ramp: str = "kawara",
) -> None:
    """3/4 Japanese kawara roof plane with ridge cap, corner onigawara, and scalloped eaves."""
    # Main sloped tile plane tapering subtly near ridge
    for y in range(y_top + 3, y_bot - 1):
        inset = 2 if y < y_top + 7 else 1
        row_band = (y - (y_top + 3)) % 4
        base_idx = 3 if y < (y_top + y_bot) // 2 else 2
        for x in range(inset, 64 - inset):
            col_mod = (x - inset) % 4
            if col_mod == 0:
                idx = base_idx + 2 if row_band < 2 else base_idx + 1
            elif col_mod == 1:
                idx = base_idx + 1 if row_band == 0 else base_idx
            elif col_mod == 2:
                idx = base_idx - 1 if row_band == 3 else base_idx
            else:
                idx = base_idx - 1
            # Subtle weathered tile variation + right-side shading
            if (x * 7 + y * 13) % 19 == 0:
                idx += 1
            if x > 48:
                idx -= 1
            cv.set(x, y, pb.c(ramp, max(0, min(6, idx))))
        cv.set(inset, y, pb.c(ramp, 0))
        cv.set(63 - inset, y, pb.c(ramp, 0))

    # Ridge cap (棟瓦) + corner onigawara (鬼瓦)
    cv.hline(3, 60, y_top, pb.c(ramp, 0))
    cv.hline(3, 60, y_top + 1, pb.c(ramp, 5))
    cv.hline(3, 60, y_top + 2, pb.c(ramp, 2))
    for rx in range(7, 58, 6):
        cv.set(rx, y_top + 1, pb.c(ramp, 6))
        cv.set(rx + 1, y_top + 2, pb.c(ramp, 0))
    # Corner onigawara ornaments
    for ox in (2, 59):
        cv.rect(ox, y_top - 1, ox + 2, y_top + 2, pb.c(ramp, 1))
        cv.hline(ox, ox + 2, y_top - 1, pb.c(ramp, 4))
        cv.set(ox + 1, y_top, pb.c("yellow", 4))

    # Scalloped round front eaves (軒丸瓦)
    cv.hline(1, 62, y_bot - 1, pb.c(ramp, 1))
    cv.hline(1, 62, y_bot, pb.c(ramp, 0))
    for x in range(3, 61, 4):
        cv.set(x, y_bot - 1, pb.c(ramp, 5))
        cv.set(x + 1, y_bot - 1, pb.c(ramp, 3))
        cv.set(x, y_bot, pb.c(ramp, 2))


def draw_kawara_eave_strip(
    cv: Canvas, pb: PaletteBank, x0: int, x1: int, y0: int, ramp: str = "kawara"
) -> None:
    """6px-tall lower kawara hisashi eave (庇)."""
    cv.hline(x0, x1, y0, pb.c(ramp, 0))
    cv.hline(x0, x1, y0 + 1, pb.c(ramp, 4))
    for y in range(y0 + 2, y0 + 5):
        for x in range(x0, x1 + 1):
            m = (x - x0) % 4
            idx = 5 if (m == 1 and y == y0 + 2) else (3 if m in (0, 1) else 1)
            if x > x1 - 10:
                idx = max(0, idx - 1)
            cv.set(x, y, pb.c(ramp, idx))
    cv.hline(x0, x1, y0 + 5, pb.c(ramp, 0))
    for x in range(x0 + 2, x1 - 1, 4):
        cv.set(x, y0 + 4, pb.c(ramp, 5))


def draw_downspout(cv: Canvas, pb: PaletteBank, x: int, y0: int, y1: int, ramp: str = "steel") -> None:
    """Vertical Japanese rain gutter downspout (雨樋) with mounting bands."""
    cv.vline(x, y0, y1, pb.c(ramp, 4))
    cv.vline(x + 1, y0, y1, pb.c(ramp, 2))
    for by in range(y0 + 5, y1 - 2, 10):
        cv.hline(x - 1, x + 1, by, pb.c(ramp, 1))


# ---------------------------------------------------------------------------
# 1. jp-ogv2-bld-ramen.png (64x96) — 2F Ramen Shop 「ラーメン」
# ---------------------------------------------------------------------------
def build_ramen(pb: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 Dark Galvalume Standing-Seam Metal Roof (y=3..26 -> 24px = 25% height)
    cv.hline(3, 60, 3, pb.c("kuro", 0))
    cv.hline(2, 61, 4, pb.c("steel", 4))
    cv.hline(2, 61, 5, pb.c("kuro", 2))
    for y in range(6, 25):
        inset = 2 if y < 12 else 1
        base = 3 if y < 14 else 2
        for x in range(inset, 64 - inset):
            seam = (x - 3) % 6
            if seam == 0:
                col = pb.c("steel", 3 if y < 16 else 2)
            elif seam == 1:
                col = pb.c("kuro", 0)
            else:
                idx = base - (1 if x > 46 else 0)
                if (x * 5 + y * 11) % 17 == 0:
                    idx += 1
                col = pb.c("kuro", max(1, min(4, idx)))
            cv.set(x, y, col)
        cv.set(inset, y, pb.c("kuro", 0))
        cv.set(63 - inset, y, pb.c("kuro", 0))
    cv.hline(1, 62, 25, pb.c("steel", 3))
    cv.hline(1, 62, 26, pb.c("kuro", 0))

    # Galvanized Kitchen Exhaust Hood & Rooftop Duct (y=1..17, x=43..56)
    cv.rect(44, 4, 53, 15, pb.c("steel", 3))
    cv.vline(44, 4, 15, pb.c("steel", 5))
    cv.vline(45, 4, 15, pb.c("steel", 4))
    cv.vline(52, 4, 15, pb.c("steel", 2))
    cv.frame(43, 3, 54, 16, pb.c("steel", 0))
    # Bent weather cowl hood at top
    cv.rect(42, 1, 53, 4, pb.c("steel", 4))
    cv.hline(42, 53, 1, pb.c("steel", 6))
    cv.hline(42, 50, 4, pb.c("kuro", 0))
    cv.rect(43, 5, 48, 7, pb.c("kuro", 1))  # dark exhaust mouth + grease stain
    cv.hline(53, 59, 13, pb.c("steel", 4))
    cv.hline(53, 59, 14, pb.c("steel", 2))
    cv.vline(58, 13, 26, pb.c("steel", 4))
    cv.vline(59, 13, 26, pb.c("steel", 1))

    # 2F Apartment Facade (aged cream mortar, y=27..52)
    for y in range(27, 53):
        for x in range(2, 62):
            idx = 5 if x < 48 else 4
            if y < 29:
                idx = 2  # eave shadow
            elif (x * 7 + y * 13) % 13 == 0:
                idx -= 1
            cv.set(x, y, pb.c("cream", max(1, idx)))
    cv.vline(2, 27, 93, pb.c("stone", 0))
    cv.vline(61, 27, 93, pb.c("stone", 0))

    # 2F Sliding Apartment Window (x=7..35, y=31..46) + Railing
    cv.frame(7, 31, 35, 46, pb.c("steel", 1))
    cv.frame(8, 32, 34, 45, pb.c("steel", 5))
    cv.rect(9, 33, 20, 44, pb.c("glass", 2))
    cv.rect(22, 33, 33, 44, pb.c("glass", 1))
    cv.vline(21, 32, 45, pb.c("steel", 4))
    # Venetian blinds & warm evening curtain inside
    for by in (34, 36, 38):
        cv.hline(10, 19, by, pb.c("cream", 5))
        cv.hline(23, 32, by, pb.c("cream", 4))
    cv.rect(10, 40, 14, 44, pb.c("orange", 4))
    cv.set(11, 35, pb.c("glass", 6))
    cv.set(12, 36, pb.c("glass", 5))
    # Safety rail & sill
    cv.hline(7, 35, 42, pb.c("steel", 4))
    for rx in range(9, 35, 4):
        cv.vline(rx, 42, 45, pb.c("steel", 3))
    cv.hline(6, 36, 47, pb.c("cream", 2))

    # 2F Outdoor AC Unit (室外機, x=40..54, y=35..47) + Refrigerant Pipe
    cv.rect(40, 35, 54, 46, pb.c("coolwhite", 4))
    cv.hline(40, 54, 35, pb.c("coolwhite", 5))
    cv.vline(40, 35, 46, pb.c("coolwhite", 5))
    cv.frame(40, 35, 54, 46, pb.c("steel", 1))
    # Circular fan grille
    cv.rect(42, 37, 48, 44, pb.c("kuro", 1))
    cv.set(42, 37, pb.c("coolwhite", 3))
    cv.set(48, 37, pb.c("coolwhite", 3))
    cv.set(42, 44, pb.c("coolwhite", 3))
    cv.set(48, 44, pb.c("coolwhite", 3))
    for gy in (38, 40, 42):
        cv.hline(43, 47, gy, pb.c("steel", 2))
    cv.set(45, 40, pb.c("steel", 4))
    # Side vent louvers + wall bracket + pipe into wall
    for vy in (37, 39, 41, 43):
        cv.hline(50, 52, vy, pb.c("steel", 3))
    cv.hline(39, 55, 47, pb.c("steel", 2))
    cv.vline(55, 38, 45, pb.c("cream", 5))
    cv.hline(54, 57, 38, pb.c("cream", 5))
    draw_downspout(cv, pb, 59, 27, 52)

    # Crimson Ramen Signband (y=53..66) with crisp Katakana 「ラーメン」
    cv.rect(2, 53, 61, 66, pb.c("red", 2))
    cv.hline(2, 61, 53, pb.c("red", 4))
    cv.hline(3, 60, 54, pb.c("yellow", 4))  # classic gold ramen border stripe
    cv.hline(3, 60, 65, pb.c("yellow", 3))
    cv.hline(2, 61, 66, pb.c("red", 0))
    cv.vline(2, 53, 66, pb.c("red", 0))
    cv.vline(61, 53, 66, pb.c("red", 0))
    for y in range(55, 65):
        cv.hline(4, 59, y, pb.c("red", 3 if y < 60 else 2))

    # Mini steaming ramen bowl emblem on left of sign (x=6..13, y=56..63)
    cv.hline(7, 12, 56, pb.c("yellow", 5))  # chopsticks
    cv.hline(8, 13, 57, pb.c("yellow", 4))
    cv.hline(6, 13, 59, pb.c("white", 6))
    cv.hline(6, 13, 60, pb.c("orange", 4))
    cv.set(9, 60, pb.c("pink", 4))  # naruto swirl
    cv.set(10, 60, pb.c("white", 6))
    cv.rect(7, 61, 12, 62, pb.c("white", 5))
    cv.hline(8, 11, 63, pb.c("white", 3))

    # Katakana 「ラーメン」 (x=16..56, y=55..63)
    cv.kana_row(16, 55, ("ラ", "ー", "メ", "ン"), pb.c("white", 6), shadow=pb.c("red", 0), gap=2)

    # 1F Ramen Shopfront (y=67..93)
    cv.rect(3, 67, 60, 93, pb.c("wood", 2))
    cv.hline(3, 60, 67, pb.c("kuro", 0))

    # Outdoor Meal-Ticket Vending Box (券売機, x=4..16, y=69..93)
    cv.rect(4, 69, 16, 93, pb.c("coolwhite", 4))
    cv.vline(4, 69, 93, pb.c("coolwhite", 5))
    cv.vline(16, 69, 93, pb.c("steel", 2))
    cv.frame(4, 69, 16, 93, pb.c("steel", 0))
    cv.rect(5, 70, 15, 72, pb.c("red", 3))  # lit red header
    cv.hline(6, 14, 71, pb.c("yellow", 5))
    cv.rect(5, 73, 15, 83, pb.c("kuro", 2))  # button matrix panel
    btn_cols = [pb.c("red", 4), pb.c("orange", 4), pb.c("yellow", 4), pb.c("white", 5), pb.c("blue", 4)]
    for r_idx, by in enumerate((74, 77, 80)):
        for c_idx, bx in enumerate((6, 9, 12)):
            cv.rect(bx, by, bx + 1, by + 1, btn_cols[(r_idx * 3 + c_idx) % len(btn_cols)])
    # Bill/coin slot & ticket mouth
    cv.rect(12, 85, 14, 87, pb.c("steel", 1))
    cv.set(13, 85, pb.c("green", 4))
    cv.rect(6, 88, 11, 90, pb.c("kuro", 0))
    cv.hline(6, 11, 88, pb.c("steel", 3))

    # Sliding Door (dx=1..2 -> x=18..43, y=68..93) + 3-Panel Red Noren
    cv.frame(18, 68, 43, 93, pb.c("darkwood", 1))
    cv.rect(19, 69, 42, 92, pb.c("cedar", 3))
    # Twin sliding wood-lattice & frosted-glass leaves
    for lx0, lx1 in ((20, 30), (31, 41)):
        cv.rect(lx0, 78, lx1, 86, pb.c("glass", 2))
        cv.rect(lx0 + 1, 79, lx1 - 1, 83, pb.c("orange", 3))  # warm ramen shop glow
        for gx in range(lx0 + 2, lx1, 3):
            cv.vline(gx, 78, 92, pb.c("cedar", 4))
        cv.hline(lx0, lx1, 87, pb.c("cedar", 5))
    cv.vline(30, 77, 93, pb.c("darkwood", 1))
    cv.vline(29, 83, 86, pb.c("steel", 5))  # door pull

    # 3-Panel Red Noren Curtain (x=19..42, y=68..78)
    cv.hline(18, 43, 68, pb.c("straw", 4))  # bamboo rod
    for px0, px1 in ((19, 25), (27, 34), (36, 42)):
        cv.rect(px0, 69, px1, 78, pb.c("red", 3))
        cv.vline(px0, 69, 78, pb.c("red", 4))
        cv.vline(px1, 69, 78, pb.c("red", 1))
        cv.hline(px0, px1, 76, pb.c("white", 6))  # crisp white ramen-noren band
        cv.hline(px0, px1, 78, pb.c("red", 1))
        # Subtle white crest mark in center of each panel
        mid = (px0 + px1) // 2
        cv.rect(mid, 71, mid + 1, 73, pb.c("white", 6))

    # Right Side Kitchen Window + Stacked Yellow Noodle Crates (x=45..59, y=69..93)
    cv.frame(45, 69, 59, 81, pb.c("darkwood", 1))
    cv.rect(46, 70, 58, 80, pb.c("glass", 2))
    cv.rect(47, 73, 53, 79, pb.c("steel", 4))  # steaming soup stockpot silhouette
    cv.hline(47, 53, 73, pb.c("steel", 6))
    cv.set(49, 71, pb.c("white", 5))
    cv.set(51, 70, pb.c("white", 4))
    cv.rect(45, 82, 59, 93, pb.c("wood", 3))
    for wx in range(46, 59, 3):
        cv.vline(wx, 82, 93, pb.c("wood", 1))
    # Stacked yellow noodle delivery crates (麺箱)
    for cy in (84, 88, 91):
        cv.rect(48, cy, 59, cy + 2, pb.c("yellow", 4))
        cv.hline(48, 59, cy, pb.c("yellow", 5))
        cv.hline(48, 59, cy + 2, pb.c("orange", 2))
        cv.vline(59, cy, cy + 2, pb.c("orange", 2))

    draw_ground_plinth(cv, pb)
    return cv


# ---------------------------------------------------------------------------
# 2. jp-ogv2-bld-sushi.png (64x96) — 2F Town Sushi Shop 「すし」
# ---------------------------------------------------------------------------
def build_sushi(pb: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 Flat Upper Roof + Kawara-Trimmed Sloped Eaves (y=3..26 -> 24px = 25% height)
    cv.frame(4, 3, 59, 15, pb.c("ibushi", 0))
    cv.hline(5, 58, 4, pb.c("ibushi", 5))
    for y in range(5, 15):
        for x in range(5, 59):
            idx = 3 if (x + y) % 7 != 0 else 4
            if x > 46:
                idx -= 1
            cv.set(x, y, pb.c("ibushi", idx))
    # Small low rooftop vent unit on flat deck
    cv.rect(45, 6, 53, 11, pb.c("ibushi", 4))
    cv.hline(45, 53, 6, pb.c("ibushi", 6))
    cv.frame(45, 6, 53, 11, pb.c("ibushi", 1))
    # Kawara-trimmed sloped eaves around front & corners (y=14..26)
    draw_kawara_roof(cv, pb, 13, 26, ramp="kawara")

    # 2F Hinoki Timber & Pale Kinari Plaster Facade (y=27..50)
    for y in range(27, 51):
        for x in range(2, 62):
            idx = 5 if y > 28 else 2
            if x > 50:
                idx -= 1
            cv.set(x, y, pb.c("kinari", max(1, idx)))
    # Vertical hinoki structural posts
    for px in (2, 3, 31, 32, 60, 61):
        cv.vline(px, 27, 50, pb.c("cedar", 5 if px % 2 == 0 else 3))
    cv.vline(2, 27, 93, pb.c("wood", 0))
    cv.vline(61, 27, 93, pb.c("wood", 0))
    cv.hline(3, 60, 29, pb.c("cedar", 4))
    cv.hline(3, 60, 48, pb.c("cedar", 3))

    # Twin 2F Shoji-Kumiko Lattice Windows (x=7..27 and x=36..56, y=31..45)
    for wx0, wx1 in ((7, 27), (36, 56)):
        cv.frame(wx0, 31, wx1, 45, pb.c("wood", 2))
        cv.rect(wx0 + 1, 32, wx1 - 1, 44, pb.c("cream", 6))
        cv.rect(wx0 + 1, 40, wx1 - 1, 44, pb.c("cream", 5))
        for gx in range(wx0 + 3, wx1 - 1, 3):
            cv.vline(gx, 32, 44, pb.c("cedar", 4))
        cv.hline(wx0 + 1, wx1 - 1, 36, pb.c("cedar", 4))
        cv.hline(wx0 + 1, wx1 - 1, 40, pb.c("cedar", 3))
        cv.hline(wx0 - 1, wx1 + 1, 46, pb.c("cedar", 5))

    # Lower Kawara Hisashi Eave (y=51..56)
    draw_kawara_eave_strip(cv, pb, 1, 62, 51, ramp="kawara")

    # Crisp Hiragana 「すし」 Wooden Signboard Plaque (x=5..30, y=49..62)
    cv.rect(5, 49, 30, 62, pb.c("darkwood", 1))
    cv.frame(6, 50, 29, 61, pb.c("cedar", 4))
    for y in range(51, 61):
        cv.hline(7, 28, y, pb.c("cream", 6 if y % 3 != 0 else 5))
    # Corner brass/copper studs
    for sx, sy in ((6, 50), (29, 50), (6, 61), (29, 61)):
        cv.set(sx, sy, pb.c("yellow", 4))
    # Sumi-ink Hiragana 「すし」
    cv.kana_row(8, 51, ("す10", "し10"), pb.c("kuro", 0), shadow=pb.c("cream", 3), gap=2)

    # 1F Warm Hinoki Vertical Lattice Facade (y=57..93)
    cv.rect(3, 57, 60, 93, pb.c("cedar", 4))
    cv.hline(3, 60, 57, pb.c("kuro", 0))

    # Left Bay: Fine Hinoki Senbon-Goshi Vertical Lattice (x=4..29, y=63..84) + Stone Dado
    cv.frame(4, 63, 29, 84, pb.c("wood", 2))
    for x in range(5, 29):
        if x % 2 == 0:
            cv.vline(x, 64, 83, pb.c("cedar", 6))
            cv.set(x, 64, pb.c("cream", 6))
        else:
            cv.vline(x, 64, 83, pb.c("wood", 2))
    cv.hline(5, 28, 73, pb.c("cedar", 4))
    # Clean stone dado base (y=85..93) + ornamental bamboo planter
    for y in range(85, 94):
        for x in range(3, 30):
            cv.set(x, y, pb.c("stone", 5 if (x + y) % 5 != 0 else 4))
    cv.hline(3, 29, 85, pb.c("stone", 6))
    # Low dark ceramic planter with green bamboo leaves (x=6..15, y=83..93)
    cv.rect(7, 89, 14, 93, pb.c("kawara", 1))
    cv.hline(6, 15, 89, pb.c("kawara", 3))
    cv.rect(7, 84, 14, 88, pb.c("foliage", 3))
    cv.set(8, 83, pb.c("foliage", 5))
    cv.set(11, 82, pb.c("foliage", 5))
    cv.set(13, 84, pb.c("foliage", 6))
    cv.set(9, 86, pb.c("foliage", 5))

    # Entrance at dx=2 (x=31..48, y=58..93): Hinoki Sliding Door + Indigo Wave Noren
    cv.frame(31, 58, 48, 93, pb.c("wood", 1))
    cv.rect(32, 71, 47, 92, pb.c("cedar", 5))
    # Shoji-glass upper door panels + vertical lattice lower panels
    cv.rect(33, 72, 39, 81, pb.c("cream", 5))
    cv.rect(40, 72, 46, 81, pb.c("cream", 6))
    for gx in range(34, 47, 2):
        cv.vline(gx, 72, 91, pb.c("cedar", 4))
    cv.vline(39, 71, 92, pb.c("wood", 2))
    # Stone step + twin white Morishio welcoming salt cones (盛り塩)
    cv.hline(31, 48, 93, pb.c("stone", 5))
    for mx in (32, 47):
        cv.set(mx, 91, pb.c("white", 6))
        cv.hline(mx - 1, mx + 1, 92, pb.c("white", 5))

    # Indigo Wave Noren (紺のれん, x=31..48, y=59..71)
    cv.hline(31, 48, 59, pb.c("cedar", 6))
    for px0, px1 in ((32, 36), (38, 41), (43, 47)):
        cv.rect(px0, 60, px1, 71, pb.c("navy", 2))
        cv.vline(px0, 60, 71, pb.c("navy", 3))
        cv.vline(px1, 60, 71, pb.c("navy", 0))
        # Crisp white Seigaiha wave crest along bottom
        for wx in range(px0, px1 + 1):
            wy = 68 if (wx - px0) % 3 == 1 else 69
            cv.set(wx, wy, pb.c("white", 6))
            cv.set(wx, wy + 1, pb.c("blue", 5))

    # Right Bay: Hinoki Siding + Lit Glass Sushi Menu Case (x=49..60, y=58..93)
    for x in range(49, 61):
        cv.vline(x, 58, 93, pb.c("cedar", 5 if x % 2 == 0 else 4))
    cv.frame(50, 64, 59, 80, pb.c("wood", 1))
    cv.frame(51, 65, 58, 79, pb.c("cedar", 6))
    cv.rect(52, 66, 57, 78, pb.c("cream", 6))
    # Vertical wooden menu strips + tiny maguro/tamago/salmon nigiri icons
    for sx, col in ((53, pb.c("red", 4)), (55, pb.c("yellow", 4)), (57, pb.c("orange", 4))):
        cv.vline(sx, 67, 73, pb.c("kuro", 1))
        cv.set(sx, 75, col)
        cv.set(sx, 76, pb.c("white", 6))
    cv.set(52, 66, pb.c("glass", 6))

    draw_ground_plinth(cv, pb)
    return cv


# ---------------------------------------------------------------------------
# 3. jp-ogv2-bld-teishoku.png (64x96) — 2F Teishoku Diner 「めし」
# ---------------------------------------------------------------------------
def build_teishoku(pb: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 Ribbed Blue-Slate Sheet-Metal Roof (トタン屋根, y=3..25 -> 23px = 24% height)
    cv.hline(3, 60, 3, pb.c("tile", 0))
    cv.hline(2, 61, 4, pb.c("tile", 5))
    cv.hline(2, 61, 5, pb.c("tile", 2))
    for y in range(6, 24):
        inset = 2 if y < 11 else 1
        base = 3 if y < 14 else 2
        for x in range(inset, 64 - inset):
            rib = (x - 2) % 4
            if rib == 0:
                col = pb.c("tile", base + 2)
            elif rib == 1:
                col = pb.c("tile", base - 1)
            else:
                idx = base - (1 if x > 47 else 0)
                col = pb.c("tile", max(1, idx))
            # Subtle weathered rust/moss spot on tin roof
            if (x * 11 + y * 7) % 43 == 0 and 10 < x < 52:
                col = pb.c("cha", 3)
            cv.set(x, y, col)
        cv.set(inset, y, pb.c("tile", 0))
        cv.set(63 - inset, y, pb.c("tile", 0))
    cv.hline(1, 62, 24, pb.c("steel", 4))
    cv.hline(1, 62, 25, pb.c("kuro", 0))

    # Small cylindrical metal roof vent (x=47..53, y=6..14)
    cv.rect(48, 8, 52, 14, pb.c("steel", 3))
    cv.vline(48, 8, 14, pb.c("steel", 5))
    cv.vline(52, 8, 14, pb.c("steel", 1))
    cv.hline(47, 53, 7, pb.c("steel", 5))
    cv.hline(48, 52, 6, pb.c("steel", 6))

    # 2F Beige Mortar Facade + Windows (y=26..52)
    for y in range(26, 53):
        for x in range(2, 62):
            idx = 4 if x < 50 else 3
            if y < 28:
                idx = 1
            elif (x * 9 + y * 5) % 15 == 0:
                idx -= 1
            cv.set(x, y, pb.c("cream", max(1, idx)))
    cv.vline(2, 26, 93, pb.c("wood", 0))
    cv.vline(61, 26, 93, pb.c("wood", 0))

    # Two Symmetrical Beige-Mortar 2F Sash Windows (x=7..26 and x=37..56, y=30..45)
    for wx0, wx1 in ((7, 26), (37, 56)):
        cv.frame(wx0, 30, wx1, 45, pb.c("wood", 1))
        cv.frame(wx0 + 1, 31, wx1 - 1, 44, pb.c("steel", 4))
        mid = (wx0 + wx1) // 2
        cv.rect(wx0 + 2, 32, mid - 1, 43, pb.c("glass", 2))
        cv.rect(mid + 1, 32, wx1 - 2, 43, pb.c("glass", 1))
        cv.vline(mid, 31, 44, pb.c("steel", 4))
        # Warm retro amber curtains on upper half + wood security lattice below
        cv.rect(wx0 + 2, 32, wx0 + 5, 42, pb.c("orange", 4))
        cv.rect(wx1 - 5, 32, wx1 - 2, 42, pb.c("orange", 3))
        for gx in range(wx0 + 3, wx1 - 2, 3):
            cv.vline(gx, 39, 43, pb.c("wood", 3))
        cv.hline(wx0 + 2, wx1 - 2, 39, pb.c("wood", 4))
        cv.hline(wx0 - 1, wx1 + 1, 46, pb.c("cream", 2))
    draw_downspout(cv, pb, 59, 26, 52)

    # Warm Amber/Cream Signband (y=53..66) with Hiragana 「めし」
    cv.rect(2, 53, 61, 66, pb.c("orange", 3))
    cv.hline(2, 61, 53, pb.c("orange", 5))
    cv.hline(2, 61, 66, pb.c("wood", 0))
    cv.vline(2, 53, 66, pb.c("wood", 0))
    cv.vline(61, 53, 66, pb.c("wood", 0))
    cv.rect(5, 55, 58, 64, pb.c("cream", 6))
    cv.frame(4, 54, 59, 65, pb.c("orange", 2))

    # Steaming rice bowl icon on left (x=8..15, y=56..63)
    cv.hline(9, 14, 57, pb.c("white", 6))
    cv.hline(8, 15, 58, pb.c("white", 5))
    cv.hline(8, 15, 59, pb.c("blue", 4))
    cv.rect(9, 60, 14, 61, pb.c("blue", 3))
    cv.hline(10, 13, 62, pb.c("blue", 2))
    cv.set(10, 55, pb.c("cream", 3))
    cv.set(13, 55, pb.c("cream", 3))

    # Crisp Hiragana 「めし」 (x=20..42, y=55..64)
    cv.kana_row(20, 55, ("め10", "し10"), pb.c("darkwood", 1), shadow=pb.c("orange", 4), gap=3)

    # Warm teishoku tray & chopsticks emblem on right (x=47..55, y=56..63)
    cv.rect(47, 57, 55, 62, pb.c("red", 3))
    cv.frame(47, 57, 55, 62, pb.c("red", 1))
    cv.rect(48, 58, 50, 60, pb.c("white", 6))  # rice bowl
    cv.rect(52, 58, 54, 60, pb.c("orange", 4))  # tonkatsu dish
    cv.hline(48, 54, 61, pb.c("yellow", 5))  # chopsticks

    # 1F Teishoku Diner Facade (y=67..93)
    cv.rect(3, 67, 60, 93, pb.c("cha", 3))
    cv.hline(3, 60, 67, pb.c("wood", 0))

    # Left Pier + Wooden Daily Set-Meal A-Frame Board (x=4..14, y=79..93)
    for y in range(68, 94, 3):
        cv.hline(3, 15, y, pb.c("cha", 2))
    cv.rect(5, 79, 13, 91, pb.c("cedar", 5))
    cv.rect(6, 80, 12, 89, pb.c("foliage", 0))
    for ly, col in ((81, pb.c("orange", 4)), (83, pb.c("white", 6)), (85, pb.c("white", 5)), (87, pb.c("yellow", 4))):
        cv.hline(7, 11, ly, col)
    cv.vline(5, 91, 93, pb.c("cedar", 4))
    cv.vline(13, 91, 93, pb.c("cedar", 3))

    # Sliding Wood-Frame Door (dx=1..2 -> x=16..35, y=68..93)
    cv.frame(16, 68, 35, 93, pb.c("wood", 1))
    cv.rect(17, 69, 34, 92, pb.c("cedar", 4))
    for lx0, lx1 in ((18, 25), (26, 33)):
        cv.rect(lx0, 75, lx1, 85, pb.c("glass", 3))
        cv.rect(lx0 + 1, 76, lx1 - 1, 82, pb.c("yellow", 4))  # warm diner light
        for gx in range(lx0 + 2, lx1, 2):
            cv.vline(gx, 75, 91, pb.c("cedar", 3))
        cv.hline(lx0, lx1, 86, pb.c("cedar", 5))
    cv.vline(25, 74, 92, pb.c("wood", 1))
    # Short warm indigo half-noren at top of door (y=68..75)
    cv.hline(17, 34, 68, pb.c("straw", 4))
    for px0, px1 in ((17, 21), (23, 28), (30, 34)):
        cv.rect(px0, 69, px1, 75, pb.c("navy", 2))
        cv.hline(px0, px1, 74, pb.c("white", 5))

    # Lit Glass Showcase Displaying Wax Food Samples (x=37..59, y=69..85)
    cv.frame(37, 69, 59, 85, pb.c("steel", 1))
    cv.frame(38, 70, 58, 84, pb.c("steel", 5))
    cv.rect(39, 71, 57, 83, pb.c("kuro", 1))
    cv.hline(39, 57, 71, pb.c("yellow", 5))  # bright top showcase tube light
    cv.hline(39, 57, 77, pb.c("glass", 5))   # middle glass shelf

    # Top Shelf Left: Curry Rice (カレーライス, x=40..47, y=73..76)
    cv.hline(40, 47, 76, pb.c("white", 5))
    cv.rect(41, 74, 43, 75, pb.c("white", 6))  # white rice half
    cv.rect(44, 74, 46, 75, pb.c("cha", 4))    # rich curry roux half
    cv.set(45, 73, pb.c("orange", 4))          # carrot/fukujinzuke accent

    # Top Shelf Right: Tonkatsu Set (とんかつ定食, x=49..56, y=73..76)
    cv.hline(49, 56, 76, pb.c("white", 5))
    cv.rect(50, 74, 53, 75, pb.c("orange", 4))  # golden tonkatsu cutlet
    cv.set(51, 74, pb.c("yellow", 4))
    cv.rect(54, 73, 55, 75, pb.c("foliage", 5))  # shredded cabbage mound
    cv.set(56, 75, pb.c("red", 3))               # miso bowl

    # Bottom Shelf Left: Omurice (オムライス, x=40..47, y=79..82)
    cv.hline(40, 46, 82, pb.c("white", 5))
    cv.rect(41, 80, 45, 81, pb.c("yellow", 5))
    cv.hline(42, 44, 80, pb.c("red", 4))         # ketchup drizzle
    cv.hline(41, 42, 83, pb.c("white", 6))       # price card

    # Bottom Shelf Right: Teishoku Tray & Ramen Bowl (x=49..56, y=79..82)
    cv.rect(49, 80, 56, 82, pb.c("red", 2))
    cv.rect(50, 79, 52, 81, pb.c("white", 6))
    cv.set(51, 79, pb.c("orange", 4))
    cv.rect(54, 80, 55, 81, pb.c("yellow", 4))
    cv.hline(51, 52, 83, pb.c("white", 6))
    cv.set(39, 72, pb.c("glass", 6))

    # Tiled wainscot under showcase (y=86..93)
    cv.rect(37, 86, 59, 93, pb.c("cha", 2))
    cv.hline(37, 59, 86, pb.c("cedar", 5))
    for tx in range(39, 59, 4):
        cv.vline(tx, 87, 93, pb.c("cha", 1))

    draw_ground_plinth(cv, pb)
    return cv


# ---------------------------------------------------------------------------
# 4. jp-ogv2-bld-izakaya-tanuki.png (64x96) — 2F Alley Izakaya 「たぬき」
# ---------------------------------------------------------------------------
def build_izakaya_tanuki(pb: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 Dark Slate / Patched Metal Roof (y=3..26 -> 24px = 25% height)
    cv.hline(3, 60, 3, pb.c("kuro", 0))
    cv.hline(2, 61, 4, pb.c("ibushi", 4))
    for y in range(5, 25):
        inset = 2 if y < 11 else 1
        course = (y - 5) % 4
        for x in range(inset, 64 - inset):
            seam = (x + (2 if y % 8 < 4 else 0)) % 5
            if course == 3:
                col = pb.c("kuro", 1)
            elif seam == 0:
                col = pb.c("kuro", 1)
            else:
                idx = 3 if y < 14 else 2
                if x > 46:
                    idx -= 1
                col = pb.c("kuro", max(1, idx))
            cv.set(x, y, col)
        cv.set(inset, y, pb.c("kuro", 0))
        cv.set(63 - inset, y, pb.c("kuro", 0))
    # Patched galvanized sheet-metal repair + exhaust chimney on left roof
    cv.rect(11, 8, 22, 16, pb.c("steel", 2))
    cv.hline(11, 22, 8, pb.c("steel", 4))
    cv.rect(14, 4, 18, 12, pb.c("steel", 3))
    cv.hline(13, 19, 4, pb.c("steel", 5))
    # Exposed dark timber eave rafters (垂木, y=25..26)
    cv.hline(1, 62, 25, pb.c("darkwood", 2))
    cv.hline(1, 62, 26, pb.c("darkwood", 0))
    for rx in range(3, 61, 4):
        cv.rect(rx, 25, rx + 1, 26, pb.c("cedar", 3))

    # 2F Charred-Cedar (焼杉 Yakisugi, NO #000000!) Timber Facade (y=27..52)
    for y in range(27, 53):
        for x in range(2, 47):
            plank = x % 4
            if plank == 0:
                col = pb.c("darkwood", 0)  # #140c14 charred seam (never #000000)
            elif plank == 1:
                col = pb.c("darkwood", 3 if (x + y) % 5 != 0 else 4)
            else:
                col = pb.c("darkwood", 2 if y > 29 else 1)
            cv.set(x, y, col)
    cv.vline(2, 27, 93, pb.c("darkwood", 0))
    cv.vline(46, 27, 53, pb.c("darkwood", 0))
    cv.hline(3, 45, 29, pb.c("wood", 3))
    cv.hline(3, 45, 49, pb.c("wood", 2))

    # 2F Tatami Room Lattice Window (x=7..41, y=32..46)
    cv.frame(7, 32, 41, 46, pb.c("darkwood", 0))
    cv.frame(8, 33, 40, 45, pb.c("cedar", 3))
    cv.rect(9, 34, 39, 44, pb.c("orange", 4))
    cv.rect(10, 35, 38, 40, pb.c("yellow", 4))
    for gx in range(11, 39, 3):
        cv.vline(gx, 34, 44, pb.c("darkwood", 2))
    cv.hline(9, 39, 39, pb.c("darkwood", 2))
    cv.hline(6, 42, 47, pb.c("wood", 3))

    # 2F Vertical Projecting Sleeve Sign (袖看板, x=49..60, y=27..51) with Hiragana 「おさけ」
    for by in (31, 46):
        cv.hline(46, 49, by, pb.c("steel", 1))
        cv.hline(46, 49, by + 1, pb.c("kuro", 0))
    cv.frame(49, 27, 60, 51, pb.c("darkwood", 0))
    cv.frame(50, 28, 59, 50, pb.c("orange", 4))
    cv.rect(51, 29, 58, 49, pb.c("cream", 6))
    cv.bitmap(51, 29, KANA["お7"], pb.c("darkwood", 0))
    cv.bitmap(51, 37, KANA["さ7"], pb.c("darkwood", 0))
    cv.bitmap(51, 43, KANA["け7"], pb.c("darkwood", 0))

    # Lower Dark Slate/Timber Canopy Eave (y=53..58) + Hiragana 「たぬき」 Signboard
    draw_kawara_eave_strip(cv, pb, 1, 61, 53, ramp="ibushi")
    cv.rect(11, 53, 52, 65, pb.c("darkwood", 0))
    cv.frame(12, 54, 51, 64, pb.c("wood", 4))
    for y in range(55, 64):
        cv.hline(13, 50, y, pb.c("cedar", 6 if y % 2 == 0 else 5))
    cv.kana_row(16, 55, ("た", "ぬ", "き"), pb.c("darkwood", 0), shadow=pb.c("cream", 6), gap=2)

    # 1F Charred-Cedar Izakaya Shopfront (y=65..93)
    for y in range(65, 94):
        for x in range(3, 60):
            cv.set(x, y, pb.c("darkwood", 2 if x % 3 != 0 else 1))
    cv.vline(60, 59, 93, pb.c("darkwood", 0))

    # Entrance at dx=2 (x=30..48, y=67..93) + Noren
    cv.frame(30, 67, 48, 93, pb.c("darkwood", 0))
    cv.rect(31, 77, 47, 92, pb.c("wood", 3))
    cv.rect(32, 78, 38, 86, pb.c("orange", 4))
    cv.rect(40, 78, 46, 86, pb.c("yellow", 4))
    for gx in range(33, 47, 2):
        cv.vline(gx, 78, 92, pb.c("darkwood", 2))
    cv.vline(39, 77, 92, pb.c("darkwood", 0))
    # Cream & Indigo Izakaya Noren (x=31..47, y=67..77)
    cv.hline(30, 48, 67, pb.c("straw", 4))
    for px0, px1 in ((31, 35), (37, 41), (43, 47)):
        cv.rect(px0, 68, px1, 77, pb.c("cream", 5))
        cv.hline(px0, px1, 68, pb.c("navy", 2))
        cv.hline(px0, px1, 69, pb.c("navy", 2))
        cv.hline(px0, px1, 76, pb.c("cream", 3))
        mid = (px0 + px1) // 2
        cv.rect(mid, 72, mid + 1, 73, pb.c("foliage", 3))  # leaf crest

    # STRICTLY 2 Warm Red Akachochin Lanterns Flanking the Noren!
    def draw_akachochin(lx: int, ly: int) -> None:
        cv.vline(lx + 3, 65, ly, pb.c("kuro", 1))
        cv.hline(lx + 1, lx + 5, ly, pb.c("kuro", 0))        # top rim
        cv.rect(lx + 1, ly + 1, lx + 5, ly + 9, pb.c("red", 3))
        cv.rect(lx, ly + 2, lx + 6, ly + 8, pb.c("red", 3))
        cv.vline(lx, ly + 2, ly + 8, pb.c("red", 2))
        cv.vline(lx + 6, ly + 2, ly + 8, pb.c("red", 1))
        # Warm glowing lantern core + horizontal ribs + vertical brush marks
        cv.rect(lx + 2, ly + 2, lx + 4, ly + 8, pb.c("orange", 4))
        cv.rect(lx + 2, ly + 4, lx + 4, ly + 6, pb.c("yellow", 5))
        for ry in (ly + 3, ly + 6):
            cv.hline(lx + 1, lx + 5, ry, pb.c("red", 2))
        cv.set(lx + 3, ly + 3, pb.c("darkwood", 0))
        cv.set(lx + 3, ly + 5, pb.c("darkwood", 0))
        cv.set(lx + 3, ly + 7, pb.c("darkwood", 0))
        cv.hline(lx + 1, lx + 5, ly + 10, pb.c("kuro", 0))   # bottom cap
        cv.set(lx + 3, ly + 11, pb.c("yellow", 4))

    draw_akachochin(21, 67)
    draw_akachochin(50, 67)

    # Ceramic Shigaraki Tanuki Figurine (信楽焼たぬき, x=21..28, y=82..93)
    cv.hline(22, 27, 82, pb.c("straw", 5))     # conical straw hat (編み笠)
    cv.hline(21, 28, 83, pb.c("straw", 4))
    cv.rect(22, 84, 27, 86, pb.c("cha", 3))    # tanuki head
    cv.set(23, 85, pb.c("darkwood", 0))        # left eye
    cv.set(26, 85, pb.c("darkwood", 0))        # right eye
    cv.set(24, 85, pb.c("cream", 5))
    cv.rect(21, 87, 28, 92, pb.c("cha", 3))    # plump body
    cv.rect(23, 87, 26, 91, pb.c("cream", 6))  # round white belly (太鼓腹)
    cv.rect(20, 88, 21, 90, pb.c("blue", 4))   # sake flask (徳利)
    cv.set(20, 87, pb.c("white", 6))
    cv.hline(22, 27, 93, pb.c("cha", 1))

    # Handwritten Wooden Menu Board + Stacked Sake Crates (酒ケース, x=4..18, y=68..93)
    cv.frame(5, 68, 17, 77, pb.c("wood", 4))
    cv.rect(6, 69, 16, 76, pb.c("cream", 5))
    for mx in (8, 10, 12, 14):
        cv.vline(mx, 70, 75, pb.c("darkwood", 1))
    # Two stacked blue plastic sake crates with bottle necks peeking out
    for cy, cr_ramp in ((82, "blue"), (88, "teal")):
        cv.rect(5, cy, 17, cy + 5, pb.c(cr_ramp, 3))
        cv.hline(5, 17, cy, pb.c(cr_ramp, 4))
        cv.hline(5, 17, cy + 5, pb.c(cr_ramp, 1))
        cv.vline(17, cy, cy + 5, pb.c(cr_ramp, 1))
        for bx in (7, 10, 13, 15):
            cv.vline(bx, cy - 2, cy - 1, pb.c("foliage", 2))
            cv.set(bx, cy - 3, pb.c("cream", 5))

    draw_ground_plinth(cv, pb)
    return cv


# ---------------------------------------------------------------------------
# 5. jp-ogv2-bld-kissaten-luna.png (64x96) — 2F Showa Kissaten 「ルナ」
# ---------------------------------------------------------------------------
def build_kissaten_luna(pb: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 Flat Roof Deck + Stepped Glazed-Tile Parapet (y=3..26 -> 24px = 25% height)
    cv.frame(4, 5, 59, 19, pb.c("pavement", 0))
    cv.hline(5, 58, 6, pb.c("concrete", 4))
    for y in range(7, 19):
        for x in range(5, 59):
            idx = 2 if (x + y) % 6 != 0 else 3
            if x > 46:
                idx -= 1
            cv.set(x, y, pb.c("pavement", max(1, idx)))
    # Brick rooftop coffee roaster chimney (x=47..53, y=2..12)
    cv.rect(47, 3, 53, 12, pb.c("brick", 3))
    cv.vline(47, 3, 12, pb.c("brick", 5))
    cv.vline(53, 3, 12, pb.c("brick", 1))
    cv.hline(46, 54, 2, pb.c("cream", 4))
    cv.hline(47, 53, 12, pb.c("pavement", 0))

    # Ornamental Showa Tiled Parapet Cornice (y=18..26)
    cv.hline(2, 61, 18, pb.c("cream", 6))
    cv.hline(2, 61, 19, pb.c("cream", 4))
    for y in range(20, 25):
        for x in range(2, 62):
            m = x % 4
            col = pb.c("rooftile", 4 if m in (1, 2) and y < 23 else (3 if m != 0 else 1))
            cv.set(x, y, col)
    cv.hline(2, 61, 25, pb.c("cream", 3))
    cv.hline(2, 61, 26, pb.c("brick", 0))

    # 2F Warm Brown Brick Facade (y=27..51)
    def fill_brick_wall(x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            mortar_row = (y - y0) % 3 == 2
            shift = 2 if ((y - y0) // 3) % 2 == 1 else 0
            for x in range(x0, x1 + 1):
                if mortar_row or (x + shift) % 5 == 0:
                    col = pb.c("cha", 2 if x > 50 else 3)
                else:
                    b_idx = 3 + ((x * 3 + y * 5) % 3)
                    if x > 50:
                        b_idx -= 1
                    col = pb.c("brick", max(1, min(5, b_idx)))
                cv.set(x, y, col)

    fill_brick_wall(3, 27, 60, 51)
    cv.vline(2, 18, 93, pb.c("brick", 0))
    cv.vline(61, 18, 93, pb.c("brick", 0))

    # Twin Arched 2F Salon Windows (x=8..26 and x=37..55, y=30..45) + Flowerboxes
    for wx0, wx1 in ((8, 26), (37, 55)):
        cv.rect(wx0 + 1, 30, wx1 - 1, 45, pb.c("wood", 1))
        cv.rect(wx0, 32, wx1, 45, pb.c("wood", 1))
        cv.rect(wx0 + 2, 31, wx1 - 2, 44, pb.c("glass", 1))
        # Cream lace curtains + warm brass chandelier glow
        cv.rect(wx0 + 2, 32, wx0 + 6, 43, pb.c("cream", 5))
        cv.rect(wx1 - 6, 32, wx1 - 2, 43, pb.c("cream", 4))
        cv.rect((wx0 + wx1) // 2 - 1, 34, (wx0 + wx1) // 2 + 1, 37, pb.c("yellow", 4))
        cv.vline((wx0 + wx1) // 2, 31, 44, pb.c("wood", 3))
        cv.hline(wx0 + 2, wx1 - 2, 38, pb.c("wood", 3))
        # Flowerbox sill
        cv.rect(wx0 - 1, 45, wx1 + 1, 47, pb.c("wood", 3))
        cv.hline(wx0, wx1, 44, pb.c("foliage", 4))
        for fx in range(wx0 + 2, wx1, 4):
            cv.set(fx, 43, pb.c("red", 4))
            cv.set(fx + 1, 44, pb.c("foliage", 5))

    # Retro Katakana 「ルナ」 Signboard (x=9..54, y=49..61)
    cv.rect(9, 49, 54, 61, pb.c("wood", 0))
    cv.frame(10, 50, 53, 60, pb.c("yellow", 3))  # burnished brass frame
    cv.rect(11, 51, 52, 59, pb.c("cream", 6))
    # Crescent moon emblem (三日月 = Luna, x=13..19, y=51..59)
    moon = (
        "0011110",
        "0111000",
        "1110000",
        "1110000",
        "1110000",
        "1110000",
        "0111000",
        "0011110",
    )
    cv.bitmap(13, 51, moon, pb.c("yellow", 4), shadow=pb.c("orange", 2))
    # Crisp Katakana 「ルナ」
    cv.kana_row(22, 51, ("ル", "ナ"), pb.c("green", 1), shadow=pb.c("yellow", 4), gap=2)
    # Steaming retro coffee cup icon (x=45..51, y=52..58)
    cv.set(47, 52, pb.c("cream", 3))
    cv.set(49, 52, pb.c("cream", 3))
    cv.rect(45, 54, 49, 57, pb.c("brick", 3))
    cv.set(50, 55, pb.c("brick", 3))
    cv.hline(44, 50, 58, pb.c("brick", 2))

    # Striped Forest-Green Canvas Awning (x=2..61, y=61..69)
    for y in range(61, 68):
        shade = -1 if y >= 66 else 0
        for x in range(2, 62):
            stripe = ((x - 2) // 4) % 2 == 0
            if stripe:
                col = pb.c("green", max(0, (2 if y < 64 else 1) + shade))
            else:
                col = pb.c("cream", max(2, (5 if y < 64 else 4) + shade))
            cv.set(x, y, col)
    cv.hline(2, 61, 61, pb.c("green", 0))
    # Scalloped valance fringe (y=68..69)
    for x in range(2, 62):
        stripe = ((x - 2) // 4) % 2 == 0
        cv.set(x, 68, pb.c("green", 1) if stripe else pb.c("cream", 4))
        if (x % 4) in (1, 2):
            cv.set(x, 69, pb.c("green", 0) if stripe else pb.c("cream", 2))

    # 1F Warm Brick Facade + Arched Wood Door (dx=1..2 -> x=18..35)
    fill_brick_wall(3, 70, 60, 93)

    # Outdoor Sample Parfait Stand (パフェ食品サンプル, x=5..15, y=76..93)
    cv.frame(5, 76, 15, 86, pb.c("yellow", 3))
    cv.rect(6, 77, 14, 85, pb.c("glass", 2))
    # Tall parfait + melon soda sample inside glass box
    cv.vline(10, 83, 84, pb.c("white", 6))      # glass stem
    cv.hline(9, 11, 85, pb.c("white", 5))
    cv.rect(9, 80, 11, 82, pb.c("green", 4))    # emerald melon layer
    cv.hline(8, 12, 79, pb.c("white", 6))       # whipped cream crown
    cv.set(10, 78, pb.c("red", 4))              # cherry on top!
    cv.rect(6, 87, 14, 93, pb.c("cream", 5))    # white retro stand pedestal
    cv.frame(6, 87, 14, 93, pb.c("wood", 2))

    # Arched Mahogany Wood Door (dx=1..2 -> x=18..35, y=70..93)
    cv.rect(19, 70, 34, 93, pb.c("wood", 1))
    cv.rect(18, 72, 35, 93, pb.c("wood", 1))
    cv.rect(20, 71, 33, 92, pb.c("floorwood", 2))
    cv.rect(19, 73, 34, 92, pb.c("floorwood", 2))
    # Stained-glass arched upper door window
    cv.rect(22, 73, 31, 81, pb.c("yellow", 4))
    cv.rect(21, 75, 32, 81, pb.c("orange", 4))
    cv.set(23, 75, pb.c("green", 3))
    cv.set(30, 75, pb.c("green", 3))
    cv.set(26, 74, pb.c("red", 4))
    cv.vline(26, 73, 81, pb.c("wood", 1))
    cv.hline(21, 32, 77, pb.c("wood", 1))
    # Lower recessed mahogany panels + brass handle
    cv.frame(21, 83, 25, 90, pb.c("wood", 1))
    cv.frame(28, 83, 32, 90, pb.c("wood", 1))
    cv.vline(32, 82, 86, pb.c("yellow", 5))
    cv.hline(18, 35, 93, pb.c("stone", 4))

    # Glowing Brass Wall Sconce (x=36..40, y=72..78)
    cv.vline(37, 74, 77, pb.c("yellow", 2))
    cv.hline(37, 39, 75, pb.c("yellow", 3))
    cv.rect(38, 72, 40, 74, pb.c("yellow", 5))
    cv.set(39, 73, pb.c("white", 6))

    # Retro Bay Window (x=42..58, y=72..86)
    cv.frame(42, 72, 58, 86, pb.c("wood", 1))
    cv.frame(43, 73, 57, 85, pb.c("floorwood", 3))
    cv.rect(44, 74, 56, 84, pb.c("glass", 1))
    cv.rect(44, 79, 56, 84, pb.c("cream", 5))  # cafe half-lace curtain
    for lx in range(45, 56, 2):
        cv.set(lx, 79, pb.c("cream", 3))
    cv.rect(48, 75, 50, 78, pb.c("orange", 4))  # copper coffee siphon glow
    cv.vline(50, 74, 84, pb.c("wood", 2))
    cv.hline(41, 59, 87, pb.c("cream", 4))

    draw_ground_plinth(cv, pb)
    return cv


# ---------------------------------------------------------------------------
# 6. jp-ogv2-bld-wagashi.png (64x96) — 2F Wagashi Shop 「かしわや」
# ---------------------------------------------------------------------------
def build_wagashi(pb: PaletteBank) -> Canvas:
    cv = Canvas(64, 96)

    # 3/4 Dark Ibushi-Kawara Tiled Roof (y=3..26 -> 24px = 25% height)
    draw_kawara_roof(cv, pb, 3, 26, ramp="ibushi")

    # 2F White Shikkui Plaster Wall + Mushiko-mado Window (y=27..50)
    for y in range(27, 51):
        for x in range(2, 62):
            idx = 6 if (x < 50 and y > 28) else 4
            if y < 29:
                idx = 3
            cv.set(x, y, pb.c("white", idx))
    # Dark timber machiya posts & beams + side udatsu plaster trim
    for px in (2, 3, 60, 61):
        cv.vline(px, 27, 93, pb.c("darkwood", 2 if px in (3, 60) else 0))
    cv.hline(4, 59, 28, pb.c("darkwood", 3))
    cv.hline(4, 59, 49, pb.c("darkwood", 2))

    # Traditional 2F Mushiko-mado Plaster-Slatted Window (虫籠窓, x=14..49, y=31..44)
    cv.frame(14, 31, 49, 44, pb.c("darkwood", 2))
    cv.rect(15, 32, 48, 43, pb.c("kuro", 1))
    for sx in range(16, 48, 3):
        cv.vline(sx, 32, 43, pb.c("kinari", 5))
        cv.vline(sx + 1, 32, 43, pb.c("kinari", 3))
    cv.hline(13, 50, 45, pb.c("kinari", 4))

    # Lower Dark Tiled Hisashi Eave (y=51..56) + Hiragana 「かしわや」 Sign Plaque
    draw_kawara_eave_strip(cv, pb, 1, 62, 51, ramp="ibushi")
    cv.rect(8, 50, 55, 62, pb.c("darkwood", 0))
    cv.frame(9, 51, 54, 61, pb.c("cedar", 4))
    for y in range(52, 61):
        cv.hline(10, 53, y, pb.c("cedar", 6 if y % 2 == 0 else 5))
    for sx, sy in ((9, 51), (54, 51), (9, 61), (54, 61)):
        cv.set(sx, sy, pb.c("yellow", 4))
    cv.kana_row(13, 52, ("か", "し", "わ", "や"), pb.c("darkwood", 0), shadow=pb.c("cream", 6), gap=2)

    # 1F Wagashi Shopfront (y=63..93)
    cv.rect(4, 63, 59, 93, pb.c("cedar", 3))

    # Glass Counter Showing Colorful Dango & Mochi Boxes (x=5..30, y=67..93)
    cv.frame(5, 67, 30, 82, pb.c("darkwood", 1))
    cv.frame(6, 68, 29, 81, pb.c("cedar", 5))
    cv.rect(7, 69, 28, 80, pb.c("cream", 5))
    cv.hline(7, 28, 69, pb.c("white", 6))  # bright showcase strip
    cv.hline(7, 28, 75, pb.c("glass", 5))  # shelf divider

    # Top Shelf: Sanshoku Dango Skewers (三色団子 pink-white-green!) + Gift Box
    for dx in (9, 13):
        cv.set(dx, 71, pb.c("pink", 4))
        cv.set(dx, 72, pb.c("white", 6))
        cv.set(dx, 73, pb.c("foliage", 5))
        cv.set(dx, 74, pb.c("straw", 4))
    # Wrapped wagashi gift boxes with purple/crimson mizuhiki cords
    cv.rect(17, 71, 21, 74, pb.c("white", 6))
    cv.hline(17, 21, 72, pb.c("pink", 2))
    cv.rect(23, 71, 27, 74, pb.c("cream", 6))
    cv.vline(25, 71, 74, pb.c("red", 3))

    # Bottom Shelf: Sakura Mochi, Matcha Daifuku, and Golden Dorayaki Trays
    cv.rect(8, 77, 13, 79, pb.c("darkwood", 2))
    cv.set(9, 77, pb.c("pink", 4))
    cv.set(10, 78, pb.c("foliage", 2))
    cv.set(12, 77, pb.c("pink", 5))
    cv.rect(15, 77, 20, 79, pb.c("darkwood", 2))
    cv.set(16, 77, pb.c("foliage", 5))
    cv.set(18, 77, pb.c("white", 6))
    cv.set(19, 77, pb.c("foliage", 4))
    cv.rect(22, 77, 27, 79, pb.c("orange", 3))  # dorayaki stack
    cv.hline(23, 26, 77, pb.c("orange", 4))
    cv.set(7, 70, pb.c("glass", 6))
    cv.set(8, 71, pb.c("glass", 5))

    # Slatted hinoki wooden counter base (y=83..93)
    cv.rect(5, 83, 30, 93, pb.c("cedar", 4))
    cv.hline(5, 30, 83, pb.c("cedar", 6))
    for kx in range(6, 30, 2):
        cv.vline(kx, 84, 93, pb.c("wood", 2))

    # Entrance at dx=2 (x=32..48, y=64..93) + Purple/Cream Noren
    cv.frame(32, 64, 48, 93, pb.c("darkwood", 1))
    cv.rect(33, 76, 47, 92, pb.c("cedar", 5))
    cv.rect(34, 77, 39, 85, pb.c("yellow", 4))
    cv.rect(41, 77, 46, 85, pb.c("cream", 6))
    for gx in range(35, 47, 2):
        cv.vline(gx, 77, 92, pb.c("cedar", 4))
    cv.vline(40, 76, 92, pb.c("darkwood", 2))
    cv.hline(32, 48, 93, pb.c("stone", 5))

    # Purple & Cream Noren (紫・生成りのれん, x=32..48, y=64..76)
    cv.hline(32, 48, 64, pb.c("straw", 4))
    for px0, px1 in ((33, 36), (38, 42), (44, 47)):
        cv.rect(px0, 65, px1, 73, pb.c("pink", 1))  # rich Edo-murasaki plum-purple
        cv.vline(px0, 65, 73, pb.c("pink", 2))
        cv.vline(px1, 65, 73, pb.c("ink", 1))
        cv.rect(px0, 74, px1, 76, pb.c("cream", 6))  # cream lower band
        cv.hline(px0, px1, 76, pb.c("cream", 4))
        mid = (px0 + px1) // 2
        cv.rect(mid, 68, mid + 1, 70, pb.c("cream", 6))  # kashiwa leaf crest

    # Seasonal Wagashi Vertical Banner (のぼり 「だんご」, x=50..59, y=64..93)
    cv.vline(58, 64, 92, pb.c("straw", 4))      # bamboo pole
    cv.hline(50, 58, 64, pb.c("straw", 5))      # top crossbar
    cv.rect(57, 91, 59, 93, pb.c("stone", 2))   # stone banner stand
    cv.rect(50, 65, 57, 89, pb.c("cream", 6))
    cv.vline(50, 65, 89, pb.c("cream", 4))
    cv.rect(50, 86, 57, 89, pb.c("foliage", 4))  # matcha green bottom band
    # 3-color Sanshoku Dango emblem at top of banner (y=66..71)
    cv.rect(53, 66, 54, 67, pb.c("pink", 4))
    cv.rect(53, 68, 54, 69, pb.c("white", 6))
    cv.rect(53, 70, 54, 71, pb.c("foliage", 5))
    # Crisp vertical Hiragana 「だんご」
    cv.bitmap(51, 73, KANA["だ5"], pb.c("pink", 1))
    cv.bitmap(51, 79, KANA["ん5"], pb.c("pink", 1))
    cv.bitmap(51, 84, KANA["ご5"], pb.c("white", 6))

    draw_ground_plinth(cv, pb)
    return cv


def main() -> int:
    pb = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("jp-ogv2-bld-ramen.png", build_ramen),
        ("jp-ogv2-bld-sushi.png", build_sushi),
        ("jp-ogv2-bld-teishoku.png", build_teishoku),
        ("jp-ogv2-bld-izakaya-tanuki.png", build_izakaya_tanuki),
        ("jp-ogv2-bld-kissaten-luna.png", build_kissaten_luna),
        ("jp-ogv2-bld-wagashi.png", build_wagashi),
    ]

    passed = 0
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        cv = fn(pb)
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if rep.ok:
            passed += 1
        print(
            f"[{status}] {filename:30s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )

    print(f"\nSummary: {passed}/{len(builders)} PASS -> {OUT_DIR.relative_to(ROOT)}")
    return 0 if passed == len(builders) else 1


if __name__ == "__main__":
    raise SystemExit(main())
