#!/usr/bin/env python3
"""OGv2 P4-03: Japanese Kana-Signboard Retail & Service Shopfronts (6 sprites, Carbon Medium 1-Pass).

Generates 6 authentic 3/4 top-down Japanese neighborhood & station-front shopfronts (64x96, 4x6 tiles)
strictly locked to `fable-city.json` (pv=0, av=0, pure_black=0, zero English text, vertical nobori only):
  1. jp-ogv2-bld-kusuri.png       (64x96, 4x6) - くすり (neighborhood drugstore, yellow/red sign, nobori, wire bins)
  2. jp-ogv2-bld-honya.png        (64x96, 4x6) - ほんや (town bookstore, forest-green/cream sign, rolling manga racks)
  3. jp-ogv2-bld-furawaa.png      (64x96, 4x6) - フラワー (flower shop, skylight roof, coral/mint awning, flower tiers)
  4. jp-ogv2-bld-heasaron.png     (64x96, 4x6) - ヘアサロン (contemporary hair salon, zinc roof, cedar accent, dx=2)
  5. jp-ogv2-bld-saikuru.png      (64x96, 4x6) - サイクル (bicycle shop, sky-blue/yellow sign, 2 mamachari, air pump)
  6. jp-ogv2-bld-hausu-realty.png (64x96, 4x6) - ハウス (station-front realty, emerald/white sign, sleeve sign, listings)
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
    """Typed accessor for `fable-city.json` color ramps (zero #000000)."""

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
    """Integer-grid RGBA pixel canvas with strict binary alpha (0 or 255)."""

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

    def text_kana(
        self,
        x0: int,
        y0: int,
        glyphs: Sequence[Sequence[str]],
        fg: RGBA,
        shadow: RGBA | None = None,
        gap: int = 2,
    ) -> None:
        cx = x0
        for g in glyphs:
            gw = self.bitmap(cx, y0, g, fg, shadow=shadow)
            cx += gw + gap

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([col for row in self.px for col in row])
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Hand-crafted Hiragana & Katakana Pixel Glyphs (ZERO Latin characters)
# ---------------------------------------------------------------------------
KANA_KUSURI: dict[str, tuple[str, ...]] = {
    # くすり (9-10w x 10h bold drugstore hiragana)
    "く": (
        "000001100",
        "000011000",
        "000110000",
        "001100000",
        "011000000",
        "011100000",
        "001110000",
        "000111000",
        "000011100",
        "000001110",
    ),
    "す": (
        "0000011000",
        "1111111111",
        "0000011000",
        "0011111000",
        "0110011000",
        "0110011000",
        "0011111000",
        "0000011000",
        "0000110000",
        "0011100000",
    ),
    "り": (
        "011000110",
        "011000110",
        "011000110",
        "011000110",
        "011100110",
        "001000110",
        "000000110",
        "000001100",
        "000011000",
        "001110000",
    ),
}

KANA_HONYA: dict[str, tuple[str, ...]] = {
    # ほんや (9-10w x 10h town bookstore hiragana)
    "ほ": (
        "0100000100",
        "0101111111",
        "0100000100",
        "0100000100",
        "0101111111",
        "0100000100",
        "0100111100",
        "0101000110",
        "0101000101",
        "0010111000",
    ),
    "ん": (
        "000110000",
        "000100000",
        "001100000",
        "001000000",
        "011011000",
        "010100100",
        "110000100",
        "100000101",
        "100000101",
        "000000011",
    ),
    "や": (
        "0000001000",
        "0010001100",
        "0010000000",
        "0111111100",
        "1101000010",
        "0001000010",
        "0001001100",
        "0000100000",
        "0000100000",
        "0000100000",
    ),
}

KANA_FURAWAA: dict[str, tuple[str, ...]] = {
    # フラワー (7-8w x 9h katakana)
    "フ": (
        "11111111",
        "00000011",
        "00000011",
        "00000110",
        "00000110",
        "00001100",
        "00011000",
        "00110000",
        "01100000",
    ),
    "ラ": (
        "01111110",
        "00000000",
        "11111111",
        "00000011",
        "00000110",
        "00000110",
        "00001100",
        "00011000",
        "01110000",
    ),
    "ワ": (
        "11111111",
        "11000011",
        "11000011",
        "11000011",
        "11000110",
        "00000110",
        "00001100",
        "00011000",
        "01110000",
    ),
    "ー": (
        "0000000",
        "0000000",
        "0000000",
        "0000000",
        "1111111",
        "1111111",
        "0000000",
        "0000000",
        "0000000",
    ),
}

KANA_HEASARON: dict[str, tuple[str, ...]] = {
    # ヘアサロン (7w x 8h sleek architectural katakana)
    "ヘ": (
        "0000000",
        "0010000",
        "0111000",
        "1101100",
        "1000110",
        "0000011",
        "0000001",
        "0000000",
    ),
    "ア": (
        "1111111",
        "0000001",
        "0010010",
        "0010100",
        "0011000",
        "0010000",
        "0100000",
        "1000000",
    ),
    "サ": (
        "0100010",
        "0100010",
        "1111111",
        "0100010",
        "0100010",
        "0000010",
        "0000100",
        "0011000",
    ),
    "ロ": (
        "0000000",
        "1111111",
        "1000001",
        "1000001",
        "1000001",
        "1000001",
        "1111111",
        "1000001",
    ),
    "ン": (
        "0000000",
        "1100000",
        "0110001",
        "0000011",
        "0000110",
        "0001100",
        "0111000",
        "1100000",
    ),
}

KANA_SAIKURU: dict[str, tuple[str, ...]] = {
    # サイクル (8w x 9h bold katakana)
    "サ": (
        "01100110",
        "01100110",
        "11111111",
        "11111111",
        "01100110",
        "01100110",
        "00000110",
        "00001100",
        "00111000",
    ),
    "イ": (
        "00000110",
        "00001100",
        "00011100",
        "00111100",
        "01101100",
        "11001100",
        "00001100",
        "00001100",
        "00001100",
    ),
    "ク": (
        "00110000",
        "00111111",
        "01100011",
        "11000110",
        "10000110",
        "00001100",
        "00011000",
        "00110000",
        "01100000",
    ),
    "ル": (
        "00001100",
        "01101100",
        "01101100",
        "01101100",
        "01101100",
        "01101101",
        "01101101",
        "11001111",
        "10001110",
    ),
}

KANA_HAUSU: dict[str, tuple[str, ...]] = {
    # ハウス (9w x 10h bold katakana)
    "ハ": (
        "000000000",
        "001101100",
        "001101100",
        "011000110",
        "011000110",
        "011000110",
        "110000011",
        "110000011",
        "100000001",
        "000000000",
    ),
    "ウ": (
        "000011000",
        "000011000",
        "011111111",
        "011000011",
        "011000011",
        "011000110",
        "000001100",
        "000011000",
        "000110000",
        "001100000",
    ),
    "ス": (
        "000000000",
        "011111110",
        "000000110",
        "000001100",
        "000011000",
        "000111000",
        "001101100",
        "011000110",
        "110000011",
        "100000001",
    ),
}

MINI_KUSURI_V = (
    ("0010", "0100", "0010", "0001"),  # く
    ("1111", "0110", "0110", "0010"),  # す
    ("1001", "1001", "0001", "0010"),  # り
)

MINI_HAUSU_V = (
    ("01010", "01010", "10001", "10001"),              # ハ
    ("00100", "11111", "10001", "00110", "01000"),     # ウ
    ("11110", "00010", "00100", "01010", "10001"),     # ス
)


# ---------------------------------------------------------------------------
# Shared Architectural Helpers (3/4 Roofs, Glass, Ground Shadow, Nobori)
# ---------------------------------------------------------------------------
def draw_glass_pane(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tint: str = "glass",
    bright: bool = False,
) -> None:
    """Render glass pane with subtle top-to-bottom sky gradient & diagonal sheen."""
    h = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        rel = (y - y0) / h
        if bright:
            idx = 4 if rel < 0.45 else (3 if rel < 0.8 else 2)
        else:
            idx = 3 if rel < 0.4 else (2 if rel < 0.8 else 1)
        for x in range(x0, x1 + 1):
            cv.set(x, y, pb.c(tint, idx))
    span = min(x1 - x0, y1 - y0)
    for d in range(1, max(2, min(6, span))):
        gx = x0 + d
        gy = y0 + max(0, 5 - d)
        if gx <= x1 and gy <= y1:
            cv.set(gx, gy, pb.c("white", 6))
        if gx + 2 <= x1 and gy + 1 <= y1:
            cv.set(gx + 2, gy + 1, pb.c(tint, 5))


def draw_ground_apron(
    cv: Canvas,
    pb: PaletteBank,
    w: int,
    *,
    door_x0: int,
    door_x1: int,
    mat_ramp: str = "asphalt",
) -> None:
    """Opaque ground plinth + right/bottom-right contact shadow (top-left light)."""
    # Sidewalk / threshold apron at y=93..95
    cv.rect(1, 93, w - 2, 95, pb.c("pavement", 3))
    cv.hline(2, w - 3, 93, pb.c("pavement", 4))
    cv.hline(1, w - 2, 95, pb.c("asphalt", 1))
    # Right-side cast ground shadow (x=w-2..w-1, y=89..95)
    cv.vline(w - 1, 90, 95, pb.c("asphalt", 0))
    cv.hline(3, w - 1, 95, pb.c("asphalt", 0))
    # Entrance welcome mat / threshold stone
    cv.rect(door_x0, 93, door_x1, 94, pb.c(mat_ramp, 2))
    cv.hline(door_x0, door_x1, 93, pb.c(mat_ramp, 3))


def draw_parapet_roof_34(
    cv: Canvas,
    pb: PaletteBank,
    w: int,
    *,
    parapet_ramp: str,
    deck_ramp: str,
    deck_indices: tuple[int, int, int],
    y_top: int = 3,
    y_back_end: int = 10,
    y_front_start: int = 29,
    y_front_end: int = 31,
) -> None:
    """Authentic 3/4 flat commercial parapet roof (~29px tall top plane)."""
    # North parapet coping
    cv.hline(3, w - 4, y_top, pb.c(parapet_ramp, 0))
    cv.hline(2, w - 3, y_top + 1, pb.c(parapet_ramp, 6))
    cv.hline(2, w - 3, y_top + 2, pb.c(parapet_ramp, 4))
    # Inner north parapet face
    for y in range(y_top + 3, y_back_end + 1):
        idx = 3 if y < (y_top + 3 + y_back_end) // 2 else 2
        for x in range(4, w - 4):
            cv.set(x, y, pb.c(parapet_ramp, idx + (1 if (x + y) % 9 == 0 else 0)))
    cv.hline(4, w - 5, y_back_end, pb.c(parapet_ramp, 1))

    # Left & right parapet walls
    cv.rect(1, y_top + 1, 3, y_front_start, pb.c(parapet_ramp, 5))
    cv.vline(1, y_top + 1, y_front_end, pb.c(parapet_ramp, 0))
    cv.vline(3, y_top + 3, y_front_start - 1, pb.c(parapet_ramp, 3))

    cv.rect(w - 4, y_top + 1, w - 2, y_front_start, pb.c(parapet_ramp, 4))
    cv.vline(w - 4, y_top + 3, y_front_start - 1, pb.c(parapet_ramp, 2))
    cv.vline(w - 2, y_top + 1, y_front_end, pb.c(parapet_ramp, 0))

    # 3/4 horizontal waterproof roof deck with expansion joint seams
    lo, mid, hi = deck_indices
    for y in range(y_back_end + 1, y_front_start):
        for x in range(4, w - 4):
            idx = mid + (1 if (x < w // 2 and y < (y_back_end + y_front_start) // 2) else 0)
            if (x - 4) % 13 == 0 or (y - y_back_end) % 6 == 0:
                idx = lo
            elif (x * 5 + y * 3) % 21 == 0:
                idx = hi
            if y == y_back_end + 1 or x == 4:
                idx = max(0, lo - 1) if lo > 0 else lo
            cv.set(x, y, pb.c(deck_ramp, idx))

    # Front parapet coping + cornice
    cv.hline(2, w - 3, y_front_start, pb.c(parapet_ramp, 6))
    cv.hline(2, w - 3, y_front_start + 1, pb.c(parapet_ramp, 4))
    cv.hline(1, w - 2, y_front_end, pb.c(parapet_ramp, 0))
    for x in range(10, w - 8, 14):
        cv.set(x, y_front_start + 1, pb.c(parapet_ramp, 2))


def draw_nobori_flag(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    *,
    cloth_ramp: str,
    accent_ramp: str,
    mini_glyphs: Sequence[Sequence[str]],
    text_col: RGBA,
    pole_on_right: bool = False,
) -> None:
    """Authentic Japanese vertical のぼり pole flag + concrete stand (7w x 25h)."""
    pole_x = x0 + 6 if pole_on_right else x0
    cloth_x0 = x0 if pole_on_right else x0 + 1
    cloth_x1 = x0 + 5 if pole_on_right else x0 + 6

    # Concrete block base (台座)
    cv.rect(pole_x - 1 if pole_x > 1 else pole_x, y0 + 21, pole_x + 2, y0 + 24, pb.c("concrete", 4))
    cv.hline(pole_x - 1 if pole_x > 1 else pole_x, pole_x + 2, y0 + 21, pb.c("concrete", 6))
    cv.hline(pole_x - 1 if pole_x > 1 else pole_x, pole_x + 2, y0 + 24, pb.c("concrete", 1))

    # Steel pole + top crossbar (横棒)
    cv.vline(pole_x, y0, y0 + 22, pb.c("steel", 5))
    cv.hline(x0, x0 + 6, y0, pb.c("steel", 6))

    # White chichi loops (チチ) along top & pole edge
    for lx in range(cloth_x0, cloth_x1 + 1, 2):
        cv.set(lx, y0 + 1, pb.c("white", 6))

    # Vertical cloth banner body (6w x 18h)
    cv.rect(cloth_x0, y0 + 2, cloth_x1, y0 + 19, pb.c(cloth_ramp, 4))
    cv.vline(cloth_x1, y0 + 2, y0 + 19, pb.c(cloth_ramp, 2))
    cv.hline(cloth_x0, cloth_x1, y0 + 2, pb.c(accent_ramp, 5))
    cv.hline(cloth_x0, cloth_x1, y0 + 18, pb.c(accent_ramp, 4))
    cv.hline(cloth_x0, cloth_x1, y0 + 19, pb.c(cloth_ramp, 1))

    # Stacked vertical mini-kana inside cloth
    gy = y0 + 4
    for g in mini_glyphs:
        cv.bitmap(cloth_x0 + 1, gy, g, text_col)
        gy += len(g) + 1


# ---------------------------------------------------------------------------
# 1. jp-ogv2-bld-kusuri.png (64x96, 4x6 tiles) — くすり (Neighborhood Drugstore)
# ---------------------------------------------------------------------------
def build_kusuri(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # A. 3/4 Flat Concrete Parapet Roof (y=3..31) with ibushi sheet deck + exhaust unit
    draw_parapet_roof_34(
        cv, pb, w,
        parapet_ramp="concrete",
        deck_ramp="ibushi",
        deck_indices=(3, 4, 5),
        y_top=3, y_back_end=10, y_front_start=29, y_front_end=31,
    )
    # Compact rooftop HVAC vent box on back-right of deck (x=43..54, y=7..14)
    cv.rect(43, 7, 54, 14, pb.c("steel", 4))
    cv.hline(43, 54, 7, pb.c("steel", 6))
    cv.frame(43, 7, 54, 14, pb.c("steel", 1))
    for gx in range(45, 53, 2):
        cv.vline(gx, 9, 12, pb.c("steel", 2))
    cv.hline(44, 55, 15, pb.c("ibushi", 2))  # subtle cast shadow on roof deck

    # B. 2F Pharmacy Office Facade (y=32..55) — crisp white ceramic tile courses
    for y in range(32, 56):
        for x in range(2, w - 2):
            if y == 32:
                col = pb.c("coolwhite", 1)
            elif (y - 33) % 4 == 0:
                col = pb.c("coolwhite", 3)
            elif (x + (y // 4) * 3) % 8 == 0:
                col = pb.c("coolwhite", 4)
            else:
                col = pb.c("white", 6 if x < 36 else 5)
            cv.set(x, y, col)
    cv.vline(1, 32, 93, pb.c("concrete", 0))
    cv.vline(w - 2, 32, 93, pb.c("concrete", 0))
    # Right rainwater downpipe (雨樋, x=59)
    cv.vline(59, 32, 92, pb.c("steel", 4))
    cv.vline(60, 32, 92, pb.c("steel", 2))

    # Two 2F office windows with venetian blinds & blue pharmacy binders (x=6..28, x=34..56)
    for wx0, wx1 in ((6, 28), (34, 56)):
        cv.frame(wx0, 36, wx1, 52, pb.c("steel", 1))
        cv.frame(wx0 + 1, 37, wx1 - 1, 51, pb.c("coolwhite", 5))
        mx = (wx0 + wx1) // 2
        draw_glass_pane(cv, pb, wx0 + 2, 38, mx - 1, 50, bright=True)
        draw_glass_pane(cv, pb, mx + 1, 38, wx1 - 2, 50, bright=False)
        # Venetian blinds in upper half
        for by in (38, 40, 42):
            cv.hline(wx0 + 2, mx - 1, by, pb.c("cream", 5))
            cv.hline(mx + 1, wx1 - 2, by, pb.c("cream", 4))
        # Office binder spines on sill
        for bx, bramp in ((wx0 + 3, "blue"), (wx0 + 5, "teal"), (mx + 3, "red"), (mx + 5, "blue")):
            cv.rect(bx, 47, bx + 1, 50, pb.c(bramp, 4))
        cv.vline(mx, 37, 51, pb.c("coolwhite", 5))
        cv.hline(wx0, wx1, 52, pb.c("concrete", 3))

    # C. Bright Yellow & Red Drugstore Signband (`くすり`, y=56..69)
    cv.rect(2, 56, w - 3, 69, pb.c("yellow", 5))
    cv.hline(2, w - 3, 56, pb.c("red", 2))
    cv.hline(2, w - 3, 57, pb.c("yellow", 5))
    # Bold red lower stripe & frame
    cv.rect(2, 67, w - 3, 68, pb.c("red", 3))
    cv.frame(2, 56, w - 3, 69, pb.c("red", 1))
    # Left medical cross badge (x=5..13, y=58..66)
    cv.rect(5, 58, 13, 66, pb.c("white", 6))
    cv.frame(5, 58, 13, 66, pb.c("red", 3))
    cv.rect(8, 59, 10, 65, pb.c("red", 3))
    cv.rect(6, 61, 12, 63, pb.c("red", 3))
    # Bold Hiragana `くすり` in deep crimson on bright yellow field
    cv.text_kana(
        18, 57,
        (KANA_KUSURI["く"], KANA_KUSURI["す"], KANA_KUSURI["り"]),
        fg=pb.c("red", 2),
        shadow=pb.c("white", 6),
        gap=3,
    )
    # Overhead fluorescent canopy bar (y=70)
    cv.hline(3, w - 4, 70, pb.c("white", 6))

    # D. 1F Storefront & Sliding Glass Door (dx=1..2, x=22..43, y=71..93)
    cv.rect(2, 71, w - 3, 92, pb.c("coolwhite", 4))
    draw_ground_apron(cv, pb, w, door_x0=22, door_x1=43, mat_ramp="blue")

    # Automatic sliding glass door at dx=1..2 (x=22..43, y=71..92)
    cv.frame(22, 71, 43, 92, pb.c("steel", 1))
    cv.frame(23, 72, 42, 92, pb.c("steel", 5))
    draw_glass_pane(cv, pb, 24, 73, 32, 91, bright=True)
    draw_glass_pane(cv, pb, 33, 73, 41, 91, bright=False)
    # Bright pharmacy shelves glimpsed inside
    for sy in (77, 82, 87):
        cv.hline(25, 31, sy, pb.c("white", 6))
        cv.hline(34, 40, sy, pb.c("white", 5))
    cv.rect(26, 75, 28, 76, pb.c("orange", 4))
    cv.rect(29, 75, 30, 76, pb.c("green", 4))
    cv.rect(35, 80, 37, 81, pb.c("yellow", 5))
    cv.rect(38, 80, 40, 81, pb.c("pink", 4))
    # Center door split + horizontal yellow/red safety stripe
    cv.vline(32, 72, 92, pb.c("steel", 4))
    cv.vline(33, 72, 92, pb.c("steel", 2))
    cv.hline(24, 41, 83, pb.c("yellow", 5))
    cv.hline(26, 30, 83, pb.c("red", 4))
    cv.hline(35, 39, 83, pb.c("red", 4))

    # Right pharmacy window behind wire bin (x=45..58, y=72..84)
    cv.frame(45, 72, 58, 84, pb.c("steel", 2))
    draw_glass_pane(cv, pb, 46, 73, 57, 83, bright=True)
    cv.rect(47, 74, 51, 79, pb.c("yellow", 5))
    cv.hline(48, 50, 76, pb.c("red", 3))
    cv.rect(53, 74, 56, 79, pb.c("teal", 5))

    # Left vertical red/yellow のぼり flag (x=2..8, y=69..93)
    draw_nobori_flag(
        cv, pb, 2, 69,
        cloth_ramp="red",
        accent_ramp="yellow",
        mini_glyphs=MINI_KUSURI_V,
        text_col=pb.c("white", 6),
        pole_on_right=False,
    )

    # Left & Right Outdoor Wire Bins (ワゴン) stacked with white tissue 5-packs & detergent boxes
    def draw_wire_bin(bx0: int, bx1: int, left_bin: bool) -> None:
        # Stacked white tissue 5-pack boxes & detergent jugs on top (y=79..86)
        if left_bin:
            # 2 tall stacks of 5-pack facial tissue boxes (white + pastel pink/blue/mint bands)
            for sx, accents in ((bx0 + 1, ("pink", "blue", "teal")), (bx0 + 6, ("yellow", "green", "orange"))):
                cv.rect(sx, 79, sx + 4, 86, pb.c("white", 6))
                cv.vline(sx + 4, 79, 86, pb.c("coolwhite", 3))
                cv.hline(sx, sx + 4, 80, pb.c(accents[0], 4))
                cv.hline(sx, sx + 4, 82, pb.c(accents[1], 4))
                cv.hline(sx, sx + 4, 84, pb.c(accents[2], 4))
                cv.frame(sx, 78, sx + 4, 86, pb.c("coolwhite", 2))
        else:
            # White detergent boxes + toilet paper pack
            cv.rect(bx0 + 1, 80, bx0 + 6, 86, pb.c("white", 6))
            cv.hline(bx0 + 1, bx0 + 6, 82, pb.c("blue", 4))
            cv.hline(bx0 + 2, bx0 + 5, 84, pb.c("teal", 4))
            cv.frame(bx0 + 1, 80, bx0 + 6, 86, pb.c("coolwhite", 2))
            cv.rect(bx0 + 7, 79, bx1 - 1, 86, pb.c("white", 6))
            cv.hline(bx0 + 7, bx1 - 1, 81, pb.c("pink", 4))
            cv.hline(bx0 + 7, bx1 - 1, 84, pb.c("yellow", 4))
            cv.frame(bx0 + 7, 79, bx1 - 1, 86, pb.c("coolwhite", 2))

        # Steel wire mesh basket & legs (y=86..94)
        cv.rect(bx0, 86, bx1, 91, pb.c("white", 5))
        cv.frame(bx0, 86, bx1, 91, pb.c("steel", 2))
        for wx in range(bx0 + 2, bx1, 2):
            cv.vline(wx, 87, 90, pb.c("steel", 4))
        cv.hline(bx0 + 1, bx1 - 1, 88, pb.c("steel", 3))
        # Bright yellow sale price card clipped to front of wire bin
        px = (bx0 + bx1) // 2 - 2
        cv.rect(px, 87, px + 4, 90, pb.c("yellow", 5))
        cv.hline(px + 1, px + 3, 88, pb.c("red", 3))
        # Steel legs + caster wheels
        cv.vline(bx0 + 1, 92, 94, pb.c("steel", 1))
        cv.vline(bx1 - 1, 92, 94, pb.c("steel", 1))

    draw_wire_bin(9, 20, left_bin=True)
    draw_wire_bin(45, 58, left_bin=False)

    return cv


# ---------------------------------------------------------------------------
# 2. jp-ogv2-bld-honya.png (64x96, 4x6 tiles) — ほんや (Town Bookstore)
# ---------------------------------------------------------------------------
def build_honya(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # A. 3/4 Traditional-Modern Kawara Pitched Shop-House Roof (y=3..31)
    # Horizontal ridge cap (棟瓦, y=3..6) +鬼瓦 end finials
    cv.hline(4, w - 5, 3, pb.c("kawara", 0))
    cv.hline(3, w - 4, 4, pb.c("kawara", 6))
    cv.hline(3, w - 4, 5, pb.c("kawara", 4))
    cv.hline(3, w - 4, 6, pb.c("kawara", 1))
    for ox in (2, w - 5):
        cv.rect(ox, 2, ox + 2, 6, pb.c("kawara", 5))
        cv.frame(ox, 2, ox + 2, 6, pb.c("kawara", 0))
        cv.set(ox + 1, 3, pb.c("kawara", 7))

    # 3/4 Kawara tile slope (y=7..28) with crisp vertical tile ribs & subtle moss/weathering
    for y in range(7, 29):
        row_band = (y - 7) % 4
        for x in range(2, w - 2):
            col_rib = (x - 2) % 4
            if x in (2, w - 3):
                col = pb.c("kawara", 0)
            elif col_rib == 0:
                col = pb.c("kawara", 1)
            elif row_band == 3:
                col = pb.c("kawara", 2)
            elif col_rib == 1:
                col = pb.c("kawara", 5 if y < 18 and x < 38 else 4)
            else:
                col = pb.c("kawara", 3 if y < 20 else 2)
            if (x * 11 + y * 7) % 53 == 0 and 14 < y < 26 and 6 < x < 56:
                col = pb.c("moss", 3)
            cv.set(x, y, col)

    # Front kawara eaves drip edge (軒先瓦, y=29..31)
    for x in range(1, w - 1):
        rib = x % 4
        cv.set(x, 29, pb.c("kawara", 6 if rib in (1, 2) else 2))
        cv.set(x, 30, pb.c("kawara", 4 if rib in (1, 2) else 1))
        cv.set(x, 31, pb.c("wood", 0))

    # B. 2F Study Windows & Warm Stucco/Timber Facade (y=32..55)
    cv.rect(2, 32, w - 3, 55, pb.c("cream", 5))
    cv.hline(2, w - 3, 32, pb.c("wood", 1))
    cv.hline(2, w - 3, 33, pb.c("wood", 3))
    cv.hline(2, w - 3, 55, pb.c("wood", 2))
    # Timber corner posts
    cv.rect(1, 32, 3, 93, pb.c("wood", 2))
    cv.vline(1, 32, 93, pb.c("wood", 0))
    cv.rect(w - 4, 32, w - 2, 93, pb.c("wood", 2))
    cv.vline(w - 2, 32, 93, pb.c("wood", 0))
    # Subtle warm plaster texture
    for y in range(35, 54, 5):
        for x in range(6, w - 6, 11):
            cv.set(x + (y % 3), y, pb.c("cream", 4))

    # Two 2F study windows showing warm reading lamp & colorful bookshelves (x=7..27, x=37..57)
    for idx_w, (wx0, wx1) in enumerate(((7, 27), (37, 57))):
        cv.frame(wx0, 36, wx1, 52, pb.c("wood", 0))
        cv.frame(wx0 + 1, 37, wx1 - 1, 51, pb.c("cedar", 4))
        mx = (wx0 + wx1) // 2
        # Warm lit interior background
        cv.rect(wx0 + 2, 38, wx1 - 2, 50, pb.c("wood", 1))
        # Bookshelves inside study window
        for sy in (42, 46):
            cv.hline(wx0 + 2, wx1 - 2, sy, pb.c("cedar", 3))
        book_cols = ("red", "yellow", "teal", "cream", "blue", "orange", "green")
        for bx in range(wx0 + 3, wx1 - 2, 2):
            if bx != mx:
                rc = book_cols[(bx + idx_w) % len(book_cols)]
                cv.vline(bx, 39, 41, pb.c(rc, 4))
                cv.vline(bx, 43, 45, pb.c(book_cols[(bx + 3) % len(book_cols)], 4))
        # Warm desk lamp glow at window bottom
        lx = wx0 + 5 if idx_w == 0 else wx1 - 6
        cv.rect(lx - 1, 47, lx + 1, 49, pb.c("yellow", 5))
        cv.vline(lx, 50, 50, pb.c("cedar", 4))
        # Mullion + sill
        cv.vline(mx, 37, 51, pb.c("cedar", 3))
        cv.hline(wx0 - 1, wx1 + 1, 52, pb.c("cedar", 3))
        cv.hline(wx0 - 1, wx1 + 1, 53, pb.c("wood", 1))

    # C. Forest-Green & Cream Signband (`ほんや`, y=56..68)
    cv.rect(3, 56, w - 4, 68, pb.c("foliage", 1))
    cv.frame(2, 56, w - 3, 68, pb.c("wood", 0))
    cv.frame(3, 57, w - 4, 67, pb.c("cream", 4))
    cv.rect(4, 58, w - 5, 66, pb.c("foliage", 2))
    # Open book emblem on left (x=6..13, y=59..65)
    cv.rect(6, 59, 9, 64, pb.c("cream", 6))
    cv.rect(10, 59, 13, 64, pb.c("cream", 5))
    cv.vline(9, 59, 65, pb.c("foliage", 1))
    cv.hline(6, 13, 65, pb.c("yellow", 4))
    # Crisp Hiragana `ほんや` in warm cream
    cv.text_kana(
        18, 57,
        (KANA_HONYA["ほ"], KANA_HONYA["ん"], KANA_HONYA["や"]),
        fg=pb.c("cream", 6),
        shadow=pb.c("foliage", 0),
        gap=3,
    )

    # Short 3/4 Striped Forest-Green & Cream Awning (y=69..73)
    for y in range(69, 73):
        for x in range(2, w - 2):
            stripe = ((x - 2) // 4) % 2 == 0
            if stripe:
                col = pb.c("green", 2 if y < 71 else 1)
            else:
                col = pb.c("cream", 6 if y < 71 else 4)
            cv.set(x, y, col)
    cv.hline(2, w - 3, 73, pb.c("foliage", 0))

    # D. 1F Bookstore Facade, Poster Window & Angled Rolling Magazine Racks (y=74..95)
    cv.rect(3, 74, w - 4, 92, pb.c("wood", 3))
    draw_ground_apron(cv, pb, w, door_x0=22, door_x1=41, mat_ramp="stone")

    # Sliding wood-framed glass door at dx=1..2 (x=22..41, y=74..92)
    cv.frame(22, 74, 41, 92, pb.c("wood", 0))
    cv.frame(23, 75, 40, 92, pb.c("cedar", 4))
    draw_glass_pane(cv, pb, 24, 76, 31, 88, bright=True)
    draw_glass_pane(cv, pb, 32, 76, 39, 88, bright=False)
    # Warm interior book display visible through glass
    cv.rect(25, 82, 30, 87, pb.c("cedar", 4))
    cv.rect(26, 80, 29, 81, pb.c("yellow", 5))
    cv.rect(34, 82, 38, 87, pb.c("cedar", 3))
    cv.rect(35, 80, 37, 81, pb.c("red", 4))
    # Wooden kickplate & center door mullion
    cv.rect(24, 89, 31, 91, pb.c("cedar", 3))
    cv.rect(32, 89, 39, 91, pb.c("cedar", 3))
    cv.vline(31, 75, 92, pb.c("wood", 1))
    cv.vline(32, 75, 92, pb.c("cedar", 4))

    # Right Poster Window (x=43..59, y=75..86) with 2 literary/manga posters
    cv.frame(43, 75, 59, 86, pb.c("wood", 0))
    draw_glass_pane(cv, pb, 44, 76, 58, 85, bright=False)
    # Left poster (cream + red/gold motif)
    cv.rect(45, 77, 50, 83, pb.c("cream", 6))
    cv.rect(46, 78, 49, 80, pb.c("red", 4))
    cv.hline(46, 49, 82, pb.c("wood", 2))
    # Right poster (sky blue + yellow motif)
    cv.rect(52, 77, 57, 83, pb.c("blue", 5))
    cv.rect(53, 78, 56, 80, pb.c("yellow", 5))
    cv.hline(53, 56, 82, pb.c("white", 6))

    # Left Window behind tall magazine rack (x=4..20, y=75..84)
    cv.frame(4, 75, 20, 84, pb.c("wood", 0))
    draw_glass_pane(cv, pb, 5, 76, 19, 83, bright=True)

    # Angled Outdoor Rolling Magazine/Manga Racks on Casters!
    def draw_rolling_rack(rx0: int, rx1: int, y_top: int) -> None:
        # Slanted wooden/steel rack frame
        cv.rect(rx0, y_top, rx1, 91, pb.c("cedar", 3))
        cv.frame(rx0, y_top, rx1, 91, pb.c("wood", 0))
        # Colorful rows of angled magazine & tankobon covers
        covers = ("red", "yellow", "blue", "white", "pink", "teal", "orange", "green")
        row_y = y_top + 1
        r_idx = 0
        while row_y + 2 <= 90:
            cv.hline(rx0 + 1, rx1 - 1, row_y + 2, pb.c("wood", 1))
            ci = r_idx * 3
            for mx in range(rx0 + 1, rx1 - 2, 3):
                cr = covers[ci % len(covers)]
                cv.rect(mx, row_y, min(rx1 - 1, mx + 1), row_y + 1, pb.c(cr, 5))
                cv.set(mx, row_y, pb.c("white", 6))
                ci += 1
            row_y += 4
            r_idx += 1
        # Caster legs & dark rubber wheels at bottom (y=92..94)
        for wx in (rx0 + 1, rx1 - 1):
            cv.set(wx, 92, pb.c("steel", 4))
            cv.set(wx, 93, pb.c("kuro", 1))
            cv.set(wx, 94, pb.c("kuro", 0))

    draw_rolling_rack(4, 20, 79)   # Wide 3-tier rolling magazine rack on left
    draw_rolling_rack(43, 59, 83)  # 2-tier rolling manga/bunko rack below poster window

    return cv


# ---------------------------------------------------------------------------
# 3. jp-ogv2-bld-furawaa.png (64x96, 4x6 tiles) — フラワー (Japanese Flower Shop)
# ---------------------------------------------------------------------------
def build_furawaa(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # A. 3/4 Roof with Prominent Glass Skylight (y=3..31)
    draw_parapet_roof_34(
        cv, pb, w,
        parapet_ramp="stone",
        deck_ramp="midori",
        deck_indices=(3, 4, 5),
        y_top=3, y_back_end=9, y_front_start=29, y_front_end=31,
    )
    # 3/4 Raised Glass Skylight (天窓, x=15..48, y=11..25)
    cv.rect(14, 11, 49, 25, pb.c("white", 6))
    cv.frame(14, 11, 49, 25, pb.c("steel", 1))
    draw_glass_pane(cv, pb, 16, 13, 47, 23, tint="glass", bright=True)
    # Lush greenhouse foliage & blooms softly visible under skylight glass
    for fx, fc in ((19, "foliage"), (25, "pink"), (31, "foliage"), (38, "yellow"), (43, "foliage")):
        cv.rect(fx, 20, fx + 2, 22, pb.c(fc, 5))
    # Crisp white skylight mullions
    for mx in (24, 32, 40):
        cv.vline(mx, 12, 24, pb.c("white", 6))
    cv.hline(15, 48, 18, pb.c("white", 5))
    cv.hline(15, 50, 26, pb.c("midori", 1))  # skylight curb shadow

    # B. 2F Pale Cream Horizontal Lap Siding (y=32..55)
    for y in range(32, 56):
        for x in range(2, w - 2):
            if y == 32:
                col = pb.c("cream", 2)
            elif (y - 33) % 4 == 0:
                col = pb.c("cream", 4)
            else:
                col = pb.c("cream", 6 if x < 42 else 5)
            cv.set(x, y, col)
    cv.vline(1, 32, 93, pb.c("stone", 1))
    cv.vline(w - 2, 32, 93, pb.c("stone", 1))

    # Charming white-mullioned 2F windows with terracotta flowerboxes (x=8..26, x=38..56)
    for wx0, wx1 in ((8, 26), (38, 56)):
        cv.frame(wx0, 35, wx1, 50, pb.c("stone", 2))
        cv.frame(wx0 + 1, 36, wx1 - 1, 49, pb.c("white", 6))
        draw_glass_pane(cv, pb, wx0 + 2, 37, wx1 - 2, 48, bright=True)
        mx = (wx0 + wx1) // 2
        cv.vline(mx, 36, 49, pb.c("white", 6))
        cv.hline(wx0 + 2, wx1 - 2, 42, pb.c("white", 6))
        # Terracotta sill flowerbox + blooms (y=49..53)
        cv.rect(wx0, 50, wx1, 52, pb.c("brick", 5))
        cv.hline(wx0, wx1, 53, pb.c("brick", 2))
        for bx in range(wx0 + 1, wx1, 3):
            cv.hline(bx, min(wx1 - 1, bx + 1), 49, pb.c("foliage", 4))
            cv.set(bx, 48, pb.c("pink" if bx % 2 == 0 else "yellow", 5))

    # C. Katakana `フラワー` Signband (y=56..67) + Coral/Mint Scalloped Awning (y=68..74)
    cv.rect(2, 56, w - 3, 67, pb.c("cream", 6))
    cv.frame(2, 56, w - 3, 67, pb.c("teal", 2))
    cv.hline(3, w - 4, 57, pb.c("teal", 5))
    cv.hline(3, w - 4, 66, pb.c("pink", 4))
    # 5-petal coral blossom icon on left (x=6..11, y=59..64)
    cv.rect(7, 59, 10, 64, pb.c("pink", 4))
    cv.rect(6, 60, 11, 63, pb.c("red", 4))
    cv.rect(8, 61, 9, 62, pb.c("yellow", 5))
    # Crisp Katakana `フラワー`
    cv.text_kana(
        16, 58,
        (KANA_FURAWAA["フ"], KANA_FURAWAA["ラ"], KANA_FURAWAA["ワ"], KANA_FURAWAA["ー"]),
        fg=pb.c("teal", 1),
        shadow=pb.c("pink", 5),
        gap=2,
    )

    # Coral & Mint 3/4 Scalloped Awning (y=68..74)
    for y in range(68, 74):
        for x in range(1, w - 1):
            stripe = ((x - 1) // 4) % 2 == 0
            if stripe:
                col = pb.c("red", 5 if y < 71 else 4)
            else:
                col = pb.c("teal", 5 if y < 71 else 4)
            cv.set(x, y, col)
    # Scalloped valance fringe at y=74
    for x in range(1, w - 1):
        if (x % 4) in (1, 2):
            stripe = ((x - 1) // 4) % 2 == 0
            cv.set(x, 74, pb.c("red" if stripe else "teal", 3))

    # D. 1F Boutique Door (dx=1..2) & Tiered Wooden Flower Bucket Stands (y=75..95)
    cv.rect(2, 75, w - 3, 92, pb.c("cream", 5))
    draw_ground_apron(cv, pb, w, door_x0=23, door_x1=40, mat_ramp="flagstone")

    # White-trimmed double glass boutique door at dx=1..2 (x=23..40, y=75..92)
    cv.frame(23, 75, 40, 92, pb.c("teal", 2))
    cv.frame(24, 76, 39, 92, pb.c("white", 6))
    draw_glass_pane(cv, pb, 25, 77, 31, 88, bright=True)
    draw_glass_pane(cv, pb, 32, 77, 38, 88, bright=False)
    # Pastel bouquets inside doorway
    cv.rect(26, 83, 29, 86, pb.c("pink", 5))
    cv.rect(34, 83, 37, 86, pb.c("yellow", 5))
    cv.rect(25, 89, 31, 91, pb.c("teal", 5))
    cv.rect(32, 89, 38, 91, pb.c("teal", 5))
    cv.vline(31, 76, 92, pb.c("white", 6))
    cv.vline(32, 76, 92, pb.c("teal", 3))

    # Side windows behind flower stands
    for sx0, sx1 in ((4, 21), (42, 59)):
        cv.frame(sx0, 76, sx1, 85, pb.c("white", 6))
        draw_glass_pane(cv, pb, sx0 + 1, 77, sx1 - 1, 84, bright=True)

    # Tiered Wooden Stands Filled with Colorful Flower Buckets & Potted Plants
    def draw_flower_stand(tx0: int, left_side: bool) -> None:
        # 2-step warm cedar wooden stand (y=86..94)
        cv.rect(tx0, 87, tx0 + 17, 94, pb.c("cedar", 3))
        cv.hline(tx0, tx0 + 17, 87, pb.c("cedar", 5))
        cv.hline(tx0, tx0 + 17, 90, pb.c("cedar", 5))
        cv.hline(tx0, tx0 + 17, 94, pb.c("wood", 1))

        upper_buckets = (
            (("red", 4, "pink", 5), ("yellow", 5, "orange", 4), ("pink", 4, "white", 6))
            if left_side
            else (("white", 6, "yellow", 5), ("pink", 5, "red", 4), ("orange", 4, "yellow", 5))
        )
        for bi, (r1, i1, r2, i2) in enumerate(upper_buckets):
            bx = tx0 + 1 + bi * 5
            cv.rect(bx + 1, 84, bx + 3, 87, pb.c("steel", 5))
            cv.vline(bx + 3, 84, 87, pb.c("steel", 3))
            cv.rect(bx, 81, bx + 4, 83, pb.c("foliage", 4))
            cv.set(bx + 1, 80, pb.c(r1, i1))
            cv.set(bx + 3, 80, pb.c(r2, i2))
            cv.set(bx, 81, pb.c(r2, i2))
            cv.set(bx + 2, 81, pb.c(r1, i1))
            cv.set(bx + 4, 82, pb.c(r1, i1))

        lower_pots = (
            (("pink", 5, "white", 6), ("foliage", 5, "foliage", 6), ("yellow", 5, "red", 4))
            if left_side
            else (("red", 4, "orange", 5), ("teal", 5, "white", 6), ("foliage", 5, "green", 5))
        )
        for bi, (r1, i1, r2, i2) in enumerate(lower_pots):
            bx = tx0 + 1 + bi * 5
            pot_ramp = "brick" if bi == 1 else "white"
            cv.rect(bx + 1, 91, bx + 3, 94, pb.c(pot_ramp, 5))
            cv.vline(bx + 3, 91, 94, pb.c(pot_ramp, 3))
            cv.rect(bx, 88, bx + 4, 90, pb.c("foliage", 3))
            cv.set(bx + 1, 87, pb.c(r1, i1))
            cv.set(bx + 3, 87, pb.c(r2, i2))
            cv.set(bx + 2, 88, pb.c(r1, i1))

    draw_flower_stand(3, left_side=True)
    draw_flower_stand(42, left_side=False)

    return cv


# ---------------------------------------------------------------------------
# 4. jp-ogv2-bld-heasaron.png (64x96, 4x6 tiles) — ヘアサロン (Contemporary Hair Salon, dx=2)
# ---------------------------------------------------------------------------
def build_heasaron(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # A. 3/4 Standing-Seam Zinc Metal Roof (y=3..31)
    # Dark zinc flashing & north ridge (y=3..7)
    cv.hline(3, w - 4, 3, pb.c("kuro", 0))
    cv.hline(2, w - 3, 4, pb.c("steel", 5))
    cv.hline(2, w - 3, 5, pb.c("steel", 3))
    cv.hline(2, w - 3, 6, pb.c("kuro", 2))
    # Standing-seam zinc metal deck (y=7..28) with crisp vertical batten seams every 5px
    for y in range(7, 29):
        for x in range(2, w - 2):
            seam = (x - 2) % 5
            if x in (2, w - 3):
                col = pb.c("kuro", 0)
            elif seam == 0:
                col = pb.c("kuro", 2)
            elif seam == 1:
                col = pb.c("steel", 5 if y < 18 and x < 38 else 4)
            else:
                base_idx = 4 if (x < 34 and y < 16) else (3 if y < 23 else 2)
                col = pb.c("steel", base_idx)
            cv.set(x, y, col)
    # Minimalist zinc fascia edge (y=29..31)
    cv.hline(1, w - 2, 29, pb.c("steel", 6))
    cv.hline(1, w - 2, 30, pb.c("kuro", 3))
    cv.hline(1, w - 2, 31, pb.c("kuro", 0))

    # B. 2F White Ceramic Siding (x=2..45) & Warm Cedar Wood Accent Wall (x=46..61)
    for y in range(32, 93):
        for x in range(2, 46):
            if (y - 32) % 5 == 0:
                col = pb.c("coolwhite", 4)
            else:
                col = pb.c("white", 6 if x < 32 else 5)
            cv.set(x, y, col)
        # Warm vertical-slat cedar accent wall on right bay (x=46..61)
        for x in range(46, w - 2):
            slat = (x - 46) % 3
            if slat == 0:
                col = pb.c("cedar", 2)
            elif slat == 1:
                col = pb.c("cedar", 5 if y < 60 else 4)
            else:
                col = pb.c("cedar", 4 if y < 60 else 3)
            cv.set(x, y, col)
    cv.vline(1, 32, 93, pb.c("kuro", 1))
    cv.vline(46, 32, 92, pb.c("wood", 1))
    cv.vline(w - 2, 32, 93, pb.c("wood", 0))

    # Sleek architectural 2F ribbon window (x=6..41, y=37..51) + warm brass wall sconce on cedar wall
    cv.frame(6, 37, 41, 51, pb.c("kuro", 1))
    draw_glass_pane(cv, pb, 7, 38, 23, 50, bright=True)
    draw_glass_pane(cv, pb, 25, 38, 40, 50, bright=False)
    cv.vline(24, 37, 51, pb.c("kuro", 2))
    # Subtle Sheer Linen Drapes & Indoor Plant on 2F
    cv.rect(8, 39, 10, 49, pb.c("cream", 6))
    cv.rect(36, 46, 39, 49, pb.c("foliage", 4))
    # Brass architectural sconce on 2F cedar wall (x=52..55, y=41..47)
    cv.rect(53, 41, 54, 44, pb.c("kuro", 1))
    cv.rect(52, 45, 55, 47, pb.c("yellow", 5))
    cv.hline(52, 55, 48, pb.c("cedar", 6))

    # C. Minimalist Architectural Signband (`ヘアサロン`, y=56..68)
    cv.rect(4, 56, 59, 68, pb.c("white", 6))
    cv.frame(4, 56, 59, 68, pb.c("kuro", 1))
    cv.hline(5, 58, 57, pb.c("cedar", 5))
    cv.hline(5, 58, 67, pb.c("coolwhite", 4))
    # Minimalist geometric scissors/comb motif on left (x=7..10, y=60..65)
    cv.set(7, 60, pb.c("cedar", 3))
    cv.set(10, 60, pb.c("cedar", 3))
    cv.rect(8, 61, 9, 63, pb.c("kuro", 2))
    cv.set(7, 64, pb.c("kuro", 1))
    cv.set(10, 64, pb.c("kuro", 1))
    # Crisp Minimalist Katakana `ヘアサロン`
    cv.text_kana(
        14, 59,
        (
            KANA_HEASARON["ヘ"],
            KANA_HEASARON["ア"],
            KANA_HEASARON["サ"],
            KANA_HEASARON["ロ"],
            KANA_HEASARON["ン"],
        ),
        fg=pb.c("kuro", 1),
        shadow=None,
        gap=2,
    )

    # D. 1F Wide Floor-to-Ceiling Styling Mirror Window (x=4..31), Door at dx=2 (x=33..46), Olive Tree Pot
    draw_ground_apron(cv, pb, w, door_x0=33, door_x1=46, mat_ramp="stone")

    # Wide floor-to-ceiling salon styling mirror window (x=4..31, y=71..92)
    cv.frame(4, 71, 31, 92, pb.c("kuro", 1))
    draw_glass_pane(cv, pb, 5, 72, 30, 91, bright=True)
    # Warm wood styling floor & counter inside
    cv.rect(5, 87, 30, 91, pb.c("cedar", 4))
    cv.hline(5, 30, 86, pb.c("cedar", 6))
    # Two illuminated salon styling mirrors + leather chairs visible inside!
    for mx in (8, 20):
        # Warm pendant bulb above mirror
        cv.vline(mx + 3, 72, 74, pb.c("kuro", 1))
        cv.hline(mx + 2, mx + 4, 75, pb.c("yellow", 5))
        # Lit styling mirror frame (6w x 9h)
        cv.frame(mx, 77, mx + 6, 85, pb.c("white", 6))
        cv.rect(mx + 1, 78, mx + 5, 84, pb.c("glass", 5))
        cv.vline(mx + 2, 79, 83, pb.c("white", 6))
        # Salon styling chair silhouette in front of mirror
        cv.rect(mx + 1, 84, mx + 5, 87, pb.c("cha", 3))
        cv.vline(mx + 3, 88, 90, pb.c("steel", 5))

    # Entrance Door strictly at dx=2 (x=33..46, y=71..92) — Warm Cedar & Glass Pivot Door
    cv.frame(33, 71, 46, 92, pb.c("kuro", 0))
    cv.rect(34, 72, 45, 92, pb.c("cedar", 4))
    cv.vline(34, 72, 92, pb.c("cedar", 5))
    draw_glass_pane(cv, pb, 36, 74, 42, 88, bright=True)
    # Long vertical brushed-brass/steel pull handle
    cv.vline(44, 78, 86, pb.c("yellow", 5))
    cv.vline(43, 78, 86, pb.c("cedar", 2))

    # Sculpted Olive Tree in Matte White Ceramic Pot on right cedar bay (x=49..59, y=77..94)
    # Ceramic cylinder planter (x=51..57, y=88..94)
    cv.rect(51, 88, 57, 94, pb.c("white", 6))
    cv.vline(56, 88, 94, pb.c("coolwhite", 4))
    cv.vline(57, 88, 94, pb.c("coolwhite", 2))
    cv.hline(50, 58, 88, pb.c("white", 6))
    cv.hline(51, 57, 89, pb.c("soil", 2))
    # Slender olive trunk + airy silvery-olive foliage canopy
    cv.vline(54, 83, 88, pb.c("wood", 3))
    cv.set(53, 84, pb.c("wood", 4))
    cv.rect(50, 78, 58, 83, pb.c("moss", 3))
    cv.rect(51, 77, 57, 82, pb.c("moss", 4))
    for ox, oy in ((51, 78), (54, 77), (56, 79), (52, 81), (57, 81)):
        cv.set(ox, oy, pb.c("moss", 5))
    for ox, oy in ((50, 82), (58, 82), (53, 83)):
        cv.set(ox, oy, pb.c("foliage", 2))

    return cv


# ---------------------------------------------------------------------------
# 5. jp-ogv2-bld-saikuru.png (64x96, 4x6 tiles) — サイクル (Neighborhood Bicycle Shop)
# ---------------------------------------------------------------------------
def build_saikuru(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # A. 3/4 Corrugated Blue-Steel Metal Roof (y=3..31)
    # Galvanized steel ridge cap (y=3..7)
    cv.hline(3, w - 4, 3, pb.c("tile", 0))
    cv.hline(2, w - 3, 4, pb.c("steel", 6))
    cv.hline(2, w - 3, 5, pb.c("steel", 4))
    cv.hline(2, w - 3, 6, pb.c("tile", 1))
    # Ribbed blue-steel 3/4 roof plane (y=7..28)
    for y in range(7, 29):
        for x in range(2, w - 2):
            rib = (x - 2) % 4
            if x in (2, w - 3):
                col = pb.c("tile", 0)
            elif rib == 0:
                col = pb.c("tile", 1)
            elif rib == 1:
                col = pb.c("tile", 5 if y < 17 and x < 36 else 4)
            elif y == 18:
                col = pb.c("tile", 2)  # horizontal sheet overlap seam
            else:
                col = pb.c("tile", 3 if y < 22 else 2)
            cv.set(x, y, col)
    # Galvanized front gutter & fascia (y=29..31)
    cv.hline(1, w - 2, 29, pb.c("steel", 6))
    cv.hline(1, w - 2, 30, pb.c("steel", 4))
    cv.hline(1, w - 2, 31, pb.c("tile", 0))

    # B. 2F Shop-House Apartment Window & AC Unit (y=32..55)
    for y in range(32, 56):
        for x in range(2, w - 2):
            if (y - 32) % 6 == 0:
                col = pb.c("concrete", 4)
            else:
                col = pb.c("concrete", 6 if x < 38 else 5)
            cv.set(x, y, col)
    cv.vline(1, 32, 93, pb.c("concrete", 0))
    cv.vline(w - 2, 32, 93, pb.c("concrete", 0))
    cv.vline(3, 32, 92, pb.c("steel", 4))  # left gutter downspout

    # 2F Apartment sliding window with aluminum sash + balcony rail (x=8..42, y=36..52)
    cv.frame(8, 36, 42, 52, pb.c("steel", 1))
    cv.frame(9, 37, 41, 51, pb.c("steel", 5))
    draw_glass_pane(cv, pb, 10, 38, 24, 50, bright=True)
    draw_glass_pane(cv, pb, 26, 38, 40, 50, bright=False)
    cv.vline(25, 37, 51, pb.c("steel", 5))
    # Lace curtain & steel safety railing
    cv.rect(11, 39, 14, 49, pb.c("white", 6))
    cv.hline(9, 41, 46, pb.c("steel", 5))
    for rx in range(11, 40, 4):
        cv.vline(rx, 47, 51, pb.c("steel", 4))
    # 2F AC Outdoor Unit on wall bracket (室外機, x=46..58, y=40..51)
    cv.rect(46, 40, 58, 50, pb.c("white", 5))
    cv.frame(46, 40, 58, 50, pb.c("steel", 2))
    # Circular dark fan grille on left of AC unit
    cv.rect(48, 42, 53, 48, pb.c("kuro", 2))
    cv.set(48, 42, pb.c("white", 5))
    cv.set(53, 42, pb.c("white", 5))
    cv.set(48, 48, pb.c("white", 5))
    cv.set(53, 48, pb.c("white", 5))
    cv.set(50, 45, pb.c("steel", 4))
    cv.vline(47, 51, 52, pb.c("steel", 2))
    cv.vline(57, 51, 52, pb.c("steel", 2))

    # C. Sky-Blue & Yellow Signband (`サイクル`, y=56..69)
    cv.rect(2, 56, w - 3, 69, pb.c("blue", 4))
    cv.hline(2, w - 3, 57, pb.c("blue", 5))
    cv.rect(2, 67, w - 3, 68, pb.c("yellow", 5))
    cv.frame(2, 56, w - 3, 69, pb.c("blue", 1))
    # Mini bicycle wheel emblem on left (x=5..12, y=58..65)
    cv.frame(6, 59, 11, 64, pb.c("yellow", 5))
    cv.set(6, 59, pb.c("blue", 4))
    cv.set(11, 59, pb.c("blue", 4))
    cv.set(6, 64, pb.c("blue", 4))
    cv.set(11, 64, pb.c("blue", 4))
    cv.rect(8, 61, 9, 62, pb.c("white", 6))
    # Crisp Bold Katakana `サイクル` in bright yellow with dark navy shadow
    cv.text_kana(
        16, 57,
        (KANA_SAIKURU["サ"], KANA_SAIKURU["イ"], KANA_SAIKURU["ク"], KANA_SAIKURU["ル"]),
        fg=pb.c("yellow", 5),
        shadow=pb.c("navy", 1),
        gap=2,
    )

    # D. 1F Workshop Entrance (dx=1..2), Hanging Spare Tire Rim, 2 Mamachari Bicycles & Red Air Pump
    cv.rect(2, 70, w - 3, 92, pb.c("concrete", 5))
    draw_ground_apron(cv, pb, w, door_x0=23, door_x1=41, mat_ramp="asphalt")

    # Open/Sliding Workshop Entrance at dx=1..2 (x=23..41, y=71..92)
    cv.frame(23, 71, 41, 92, pb.c("steel", 1))
    cv.rect(24, 72, 40, 91, pb.c("asphalt", 1))
    # Lit workshop interior: orange tool pegboard + hanging frame + work counter
    cv.hline(25, 39, 73, pb.c("white", 6))
    cv.rect(26, 76, 32, 81, pb.c("orange", 4))
    cv.hline(27, 31, 78, pb.c("steel", 6))
    cv.rect(25, 84, 39, 89, pb.c("steel", 3))
    # Open sliding glass leaf on right half of doorway
    draw_glass_pane(cv, pb, 33, 74, 40, 91, bright=True)
    cv.frame(33, 73, 40, 91, pb.c("steel", 5))

    # Left & Right Shop Windows (x=4..21, x=43..56, y=71..83)
    for wx0, wx1 in ((4, 21), (43, 56)):
        cv.frame(wx0, 71, wx1, 83, pb.c("steel", 2))
        draw_glass_pane(cv, pb, wx0 + 1, 72, wx1 - 1, 82, bright=False)

    # Hanging Spare Tire & Alloy Rim under left eaves (x=6..14, y=71..80)
    cv.vline(8, 70, 72, pb.c("steel", 5))
    cv.vline(12, 70, 72, pb.c("steel", 5))
    # Round rubber tire + silver alloy rim ring (7x7)
    for dy in range(7):
        for dx in range(7):
            dist = abs(dx - 3) + abs(dy - 3)
            if dist in (3, 4) and not (abs(dx - 3) == 3 and abs(dy - 3) == 3):
                cv.set(7 + dx, 73 + dy, pb.c("kuro", 1))
            elif dist == 2:
                cv.set(7 + dx, 73 + dy, pb.c("steel", 6))
    cv.set(10, 76, pb.c("steel", 5))  # hub

    # Helper: Parked Japanese Mamachari (ママチャリ) Basket Bicycle (16w x 12h)
    def draw_mamachari(bx: int, by: int, frame_ramp: str, facing_right: bool = True) -> None:
        # Left & right 6x6 wheels (bx..bx+5 and bx+10..bx+15, y=by+6..by+11)
        for wx in (bx, bx + 10):
            for wy in range(by + 6, by + 12):
                for wpx in range(wx, wx + 6):
                    on_edge = wy in (by + 6, by + 11) or wpx in (wx, wx + 5)
                    corner = wy in (by + 6, by + 11) and wpx in (wx, wx + 5)
                    if corner:
                        continue
                    if on_edge:
                        cv.set(wpx, wy, pb.c("kuro", 1))
                    elif wy in (by + 8, by + 9) and wpx in (wx + 2, wx + 3):
                        cv.set(wpx, wy, pb.c("steel", 6))
                    else:
                        cv.set(wpx, wy, pb.c("steel", 4))
            # Fender arch along top of wheel
            cv.hline(wx + 1, wx + 4, by + 5, pb.c(frame_ramp, 4))

        if facing_right:
            # Step-through mamachari frame (saddle on left-mid, handlebars + wire basket on right)
            cv.hline(bx + 4, bx + 6, by + 4, pb.c("cha", 3))  # brown saddle
            cv.vline(bx + 5, by + 5, by + 8, pb.c(frame_ramp, 4))
            cv.hline(bx + 5, bx + 10, by + 8, pb.c(frame_ramp, 4))
            cv.hline(bx + 7, bx + 11, by + 6, pb.c(frame_ramp, 5))
            # Handlebars + front wire basket (カゴ)
            cv.vline(bx + 11, by + 2, by + 6, pb.c("steel", 6))
            cv.hline(bx + 9, bx + 12, by + 2, pb.c("kuro", 1))
            cv.rect(bx + 12, by + 3, bx + 15, by + 5, pb.c("steel", 5))
            cv.frame(bx + 12, by + 3, bx + 15, by + 5, pb.c("steel", 3))
            # Rear rack
            cv.hline(bx + 1, bx + 4, by + 5, pb.c("steel", 5))
        else:
            # Facing left (basket on left, saddle on right)
            cv.hline(bx + 9, bx + 11, by + 4, pb.c("cha", 3))
            cv.vline(bx + 10, by + 5, by + 8, pb.c(frame_ramp, 4))
            cv.hline(bx + 5, bx + 10, by + 8, pb.c(frame_ramp, 4))
            cv.hline(bx + 4, bx + 8, by + 6, pb.c(frame_ramp, 5))
            cv.vline(bx + 4, by + 2, by + 6, pb.c("steel", 6))
            cv.hline(bx + 3, bx + 6, by + 2, pb.c("kuro", 1))
            cv.rect(bx, by + 3, bx + 3, by + 5, pb.c("steel", 5))
            cv.frame(bx, by + 3, bx + 3, by + 5, pb.c("steel", 3))
            cv.hline(bx + 11, bx + 14, by + 5, pb.c("steel", 5))

    draw_mamachari(5, 83, "teal", facing_right=True)
    draw_mamachari(41, 83, "red", facing_right=False)

    # Classic Red T-Handle Floor Air Pump (空気入れ, x=58..61, y=83..94)
    cv.hline(58, 61, 83, pb.c("kuro", 1))   # T-handle grip
    cv.vline(59, 84, 85, pb.c("steel", 5))  # plunger rod
    cv.rect(59, 86, 60, 93, pb.c("red", 4)) # red cylinder barrel
    cv.vline(60, 86, 93, pb.c("red", 2))
    cv.hline(58, 61, 94, pb.c("kuro", 1))   # footplate
    cv.vline(57, 89, 93, pb.c("kuro", 2))   # black rubber air hose

    return cv


# ---------------------------------------------------------------------------
# 6. jp-ogv2-bld-hausu-realty.png (64x96, 4x6 tiles) — ハウス (Station-Front Realty)
# ---------------------------------------------------------------------------
def build_hausu_realty(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # A. 3/4 Station-Front Commercial Flat Roof (y=3..31)
    draw_parapet_roof_34(
        cv, pb, w - 4,  # main building body x=1..58 so right 2F vertical sleeve sign projects cleanly!
        parapet_ramp="coolwhite",
        deck_ramp="tile",
        deck_indices=(1, 2, 3),
        y_top=3, y_back_end=10, y_front_start=29, y_front_end=31,
    )
    # Clean rooftop inspection hatch on deck (x=10..19, y=13..19)
    cv.rect(10, 13, 19, 19, pb.c("steel", 5))
    cv.frame(10, 13, 19, 19, pb.c("steel", 1))
    cv.hline(11, 20, 20, pb.c("tile", 0))

    # B. 2F Office Facade (x=2..57, y=32..55) + Projecting Vertical Sleeve Sign (袖看板, x=58..63)
    for y in range(32, 56):
        for x in range(2, 58):
            if (y - 32) % 4 == 0:
                col = pb.c("coolwhite", 3)
            elif (x % 8) == 0:
                col = pb.c("coolwhite", 4)
            else:
                col = pb.c("white", 6 if x < 34 else 5)
            cv.set(x, y, col)
    cv.vline(1, 32, 93, pb.c("coolwhite", 0))
    cv.vline(58, 32, 93, pb.c("coolwhite", 0))

    # Wide 2F Real-Estate Office Window (x=6..52, y=36..52)
    cv.frame(6, 36, 52, 52, pb.c("steel", 1))
    cv.frame(7, 37, 51, 51, pb.c("white", 6))
    draw_glass_pane(cv, pb, 8, 38, 22, 50, bright=True)
    draw_glass_pane(cv, pb, 24, 38, 37, 50, bright=False)
    draw_glass_pane(cv, pb, 39, 38, 50, 50, bright=True)
    cv.vline(23, 37, 51, pb.c("white", 6))
    cv.vline(38, 37, 51, pb.c("white", 6))
    # Emerald blinds + office monitors inside 2F
    for by in (39, 41):
        cv.hline(8, 22, by, pb.c("green", 5))
        cv.hline(24, 37, by, pb.c("green", 4))
        cv.hline(39, 50, by, pb.c("green", 5))
    cv.rect(12, 46, 16, 49, pb.c("coolwhite", 5))
    cv.rect(28, 46, 32, 49, pb.c("coolwhite", 5))

    # Projecting 2F Vertical Sleeve Sign (袖看板, x=57..63, y=33..54)
    cv.hline(56, 58, 36, pb.c("steel", 1))  # upper steel mounting bracket
    cv.hline(56, 58, 51, pb.c("steel", 1))  # lower steel mounting bracket
    cv.rect(57, 33, 63, 54, pb.c("green", 3))
    cv.frame(57, 33, 63, 54, pb.c("green", 0))
    cv.rect(58, 34, 62, 36, pb.c("yellow", 5))  # bright roof icon bar at top of sleeve sign
    # Vertical mini-Katakana ハ / ウ / ス centered inside sleeve sign (x=58..62)
    sy = 38
    for g in MINI_HAUSU_V:
        cv.bitmap(58, sy, g, pb.c("white", 6))
        sy += len(g) + 1

    # C. Emerald-Green & White Signband (`ハウス`, y=56..69)
    cv.rect(2, 56, 57, 69, pb.c("green", 2))
    cv.hline(2, 57, 57, pb.c("green", 4))
    cv.hline(2, 57, 68, pb.c("white", 6))
    cv.frame(2, 56, 57, 69, pb.c("green", 0))
    # Pitched-roof house icon on left (x=5..14, y=58..66)
    cv.hline(9, 10, 58, pb.c("yellow", 5))
    cv.hline(8, 11, 59, pb.c("yellow", 5))
    cv.hline(6, 13, 60, pb.c("yellow", 5))
    cv.hline(5, 14, 61, pb.c("yellow", 4))
    cv.rect(7, 62, 12, 66, pb.c("white", 6))
    cv.rect(9, 64, 10, 66, pb.c("green", 2))
    # Bold Crisp Katakana `ハウス` in pure white with deep forest shadow
    cv.text_kana(
        19, 58,
        (KANA_HAUSU["ハ"], KANA_HAUSU["ウ"], KANA_HAUSU["ス"]),
        fg=pb.c("white", 6),
        shadow=pb.c("green", 0),
        gap=3,
    )

    # D. 1F Glass Storefront Covered in Neat Apartment Floor-Plan Listing Cards (物件情報, y=70..95)
    cv.rect(2, 70, 57, 92, pb.c("white", 5))
    draw_ground_apron(cv, pb, 59, door_x0=23, door_x1=38, mat_ramp="green")

    # Sliding Emerald-Trimmed Glass Door at dx=1..2 (x=23..38, y=71..92)
    cv.frame(23, 71, 38, 92, pb.c("green", 1))
    cv.frame(24, 72, 37, 92, pb.c("white", 6))
    draw_glass_pane(cv, pb, 25, 73, 30, 91, bright=True)
    draw_glass_pane(cv, pb, 31, 73, 36, 91, bright=False)
    # Consultation desk & green banner inside
    cv.rect(26, 84, 35, 89, pb.c("cedar", 5))
    cv.hline(25, 36, 82, pb.c("green", 4))
    cv.vline(30, 72, 92, pb.c("white", 6))
    cv.vline(31, 72, 92, pb.c("green", 3))

    # Left & Right Storefront Glass Packed with Neat Floor-Plan Listing Cards (マイソク grid!)
    def draw_listing_window(wx0: int, wx1: int) -> None:
        cv.frame(wx0, 71, wx1, 91, pb.c("green", 1))
        draw_glass_pane(cv, pb, wx0 + 1, 72, wx1 - 1, 90, bright=False)
        # 3 rows x N columns of crisp 4x5 white/pastel apartment floor-plan sheets
        headers = ("green", "orange", "yellow", "pink", "teal", "blue")
        papers = (("white", 6), ("cream", 6), ("white", 6), ("yellow", 5))
        idx = 0
        for cy in (73, 79, 85):
            for cx in range(wx0 + 2, wx1 - 3, 5):
                pr, pi = papers[idx % len(papers)]
                hr = headers[idx % len(headers)]
                cv.rect(cx, cy, cx + 3, cy + 4, pb.c(pr, pi))
                # Colored listing header strip at top of card
                cv.hline(cx, cx + 3, cy, pb.c(hr, 4))
                # Tiny 2x2 floor-plan room box & rent line on card
                cv.rect(cx + 1, cy + 2, cx + 2, cy + 3, pb.c("coolwhite", 3))
                cv.set(cx, cy + 4, pb.c("red", 4))
                idx += 1

    draw_listing_window(3, 21)
    draw_listing_window(40, 56)

    # Compact A-frame realty listing board at right corner (x=53..58, y=85..94)
    cv.rect(53, 85, 58, 92, pb.c("white", 6))
    cv.frame(53, 85, 58, 92, pb.c("green", 2))
    cv.hline(54, 57, 86, pb.c("green", 4))
    cv.hline(54, 57, 88, pb.c("yellow", 5))
    cv.hline(54, 56, 90, pb.c("orange", 4))
    cv.set(53, 93, pb.c("steel", 2))
    cv.set(58, 93, pb.c("steel", 2))

    return cv


def main() -> int:
    pb = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("jp-ogv2-bld-kusuri.png", build_kusuri),
        ("jp-ogv2-bld-honya.png", build_honya),
        ("jp-ogv2-bld-furawaa.png", build_furawaa),
        ("jp-ogv2-bld-heasaron.png", build_heasaron),
        ("jp-ogv2-bld-saikuru.png", build_saikuru),
        ("jp-ogv2-bld-hausu-realty.png", build_hausu_realty),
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
