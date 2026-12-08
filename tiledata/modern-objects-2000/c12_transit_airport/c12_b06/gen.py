#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c12_b06.

공항 면세점·라운지·세관·관제탑 기물 10종 (fable-city.json 100% locked).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.im.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.02:
                    self.px(x, y, col)

    def save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px_access[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path, "PNG")


MINI_FONT: dict[str, list[str]] = {
    "D": ["110", "101", "101", "110"],
    "U": ["101", "101", "101", "111"],
    "T": ["111", "010", "010", "010"],
    "Y": ["101", "101", "010", "010"],
    "F": ["111", "110", "100", "100"],
    "R": ["110", "101", "110", "101"],
    "E": ["111", "110", "100", "111"],
    "X": ["101", "010", "010", "101"],
    "C": ["111", "100", "100", "111"],
    "H": ["101", "111", "101", "101"],
    "A": ["010", "101", "111", "101"],
    "N": ["110", "101", "101", "101"],
    "G": ["111", "100", "101", "111"],
}


def draw_mini_text(
    cv: Canvas,
    x: int,
    y: int,
    text: str,
    fg: tuple[int, int, int, int],
    shadow: tuple[int, int, int, int] | None = None,
) -> None:
    cx = x
    for ch in text:
        if ch == " ":
            cx += 2
            continue
        glyph = MINI_FONT.get(ch)
        if not glyph:
            cx += 2
            continue
        if shadow is not None:
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        cv.px(cx + gx + 1, y + gy + 1, shadow)
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    cv.px(cx + gx, y + gy, fg)
        cx += len(glyph[0]) + 1


# ==============================================================================
# 1. mo2k-c12-dutyfree-liquor (3x3 = 48x48, Class A)
# Glittering gold-and-navy airport duty-free display stocked with premium amber
# whiskey bottles, gift boxes, and perfumes
# ==============================================================================
def gen_dutyfree_liquor() -> Canvas:
    cv = Canvas(48, 48)
    sh = c("asphalt", 1)

    # Bottom-right ground contact shadow
    cv.rect(5, 45, 45, 46, sh)
    cv.rect(44, 6, 45, 45, sh)
    cv.px(4, 45, sh)

    # Strictly vertical Class A outer cabinet silhouette (x=3..43, y=2..44)
    cv.rect(3, 2, 43, 44, c("navy", 0))

    # --- Class A 3/4 Top Deck (y=2..8, 7px deep horizontal crown) ---
    cv.hline(4, 42, 2, c("yellow", 2))
    cv.rect(4, 3, 42, 7, c("navy", 2))
    cv.rect(5, 3, 26, 5, c("navy", 3))
    # Gold brass perimeter crown molding on top plane
    cv.hline(4, 42, 3, c("yellow", 4))
    cv.vline(4, 3, 7, c("yellow", 4))
    cv.vline(42, 3, 7, c("yellow", 2))
    # Flush top downlight/vent bars on top deck
    for lx in (10, 21, 32):
        cv.rect(lx, 5, lx + 4, 6, c("navy", 1))
        cv.hline(lx + 1, lx + 3, 5, c("yellow", 3))
    # 1px glittering gold front arris (y=8) + 1px eave shadow (y=9)
    cv.hline(3, 43, 8, c("yellow", 4))
    cv.hline(4, 30, 8, c("yellow", 5))
    cv.hline(4, 42, 9, c("navy", 0))

    # --- Header Fascia ("DUTY FREE", y=10..15) ---
    cv.rect(4, 10, 42, 15, c("navy", 1))
    cv.hline(4, 42, 10, c("yellow", 3))
    cv.hline(4, 42, 15, c("yellow", 3))
    # Tiny crown icon at left (x=5..7, y=11..13)
    cv.px(5, 11, c("yellow", 5))
    cv.px(7, 11, c("yellow", 5))
    cv.hline(5, 7, 12, c("yellow", 4))
    cv.hline(5, 7, 13, c("yellow", 5))
    # Razor-crisp gold "DUTY FREE" pixel text with dark navy drop shadow
    draw_mini_text(cv, 9, 11, "DUTY FREE", c("yellow", 5), c("navy", 0))

    # Left & Right Navy/Gold Fluted Pilasters (x=4..5, x=41..42, y=16..41)
    cv.rect(4, 16, 5, 41, c("navy", 2))
    cv.vline(5, 16, 41, c("yellow", 3))
    cv.rect(41, 16, 42, 41, c("navy", 1))
    cv.vline(41, 16, 41, c("yellow", 2))

    # Backlit warm golden-cream display niches (x=6..40)
    for shelf_y0, shelf_y1 in ((16, 23), (25, 32), (34, 40)):
        cv.rect(6, shelf_y0, 40, shelf_y1, c("cream", 5))
        cv.hline(6, 40, shelf_y0, c("cream", 3))          # under-shelf eave shadow
        cv.hline(6, 40, shelf_y0 + 1, c("yellow", 5))     # warm LED strip glow
        cv.hline(6, 40, shelf_y0 + 2, c("cream", 6))
        cv.vline(18, shelf_y0 + 1, shelf_y1, c("cream", 4))
        cv.vline(29, shelf_y0 + 1, shelf_y1, c("cream", 4))

    # --- Shelf 1 (bottles sitting directly on y=23, above shelf y=24) ---
    # 1a. Navy cylindrical gift tube (x=7..9, y=17..23)
    cv.rect(7, 17, 9, 23, c("navy", 2))
    cv.vline(7, 17, 23, c("navy", 3))
    cv.hline(7, 9, 17, c("yellow", 4))
    cv.rect(7, 19, 9, 21, c("cream", 5))
    cv.px(8, 20, c("yellow", 3))
    # 1b. Tall Scotch amber whiskey bottle (x=11..13, y=17..23)
    cv.px(12, 17, c("yellow", 4))
    cv.px(12, 18, c("orange", 2))
    cv.rect(11, 19, 13, 23, c("orange", 3))
    cv.vline(11, 19, 23, c("orange", 4))
    cv.vline(13, 19, 23, c("orange", 1))
    cv.hline(11, 13, 21, c("white", 6))
    # 1c. Wide Bourbon bottle (x=15..17, y=18..23)
    cv.px(16, 18, c("kuro", 1))
    cv.rect(15, 19, 17, 23, c("orange", 2))
    cv.px(15, 20, c("yellow", 5))
    cv.hline(15, 17, 21, c("cream", 6))
    # 1d. Crimson Reserve gift box with gold ribbon (x=19..23, y=17..23)
    cv.rect(19, 17, 23, 23, c("red", 2))
    cv.vline(19, 17, 23, c("red", 3))
    cv.vline(21, 17, 23, c("yellow", 4))
    cv.hline(19, 23, 20, c("yellow", 4))
    cv.px(21, 20, c("yellow", 5))
    # 1e. Emerald-glass aged malt bottle (x=25..27, y=17..23)
    cv.px(26, 17, c("yellow", 5))
    cv.px(26, 18, c("green", 2))
    cv.rect(25, 19, 27, 23, c("green", 2))
    cv.vline(25, 19, 23, c("green", 4))
    cv.vline(26, 20, 22, c("white", 6))
    # 1f. Golden XO Cognac bottle (x=30..33, y=18..23)
    cv.hline(31, 32, 18, c("yellow", 4))
    cv.rect(30, 19, 33, 23, c("orange", 3))
    cv.rect(30, 19, 31, 22, c("yellow", 4))
    cv.px(31, 21, c("red", 3))
    # 1g. Royal gold & dark-wood collector box (x=35..39, y=17..23)
    cv.rect(35, 17, 39, 23, c("cha", 2))
    cv.frame(35, 17, 39, 23, c("yellow", 3))
    cv.rect(36, 19, 38, 21, c("yellow", 5))

    # --- Shelf 2 (bottles sitting directly on y=32, above shelf y=33) ---
    # 2a. Pastel Pink Parfum Flacon (x=7..10, y=27..32)
    cv.hline(8, 9, 27, c("yellow", 5))
    cv.rect(7, 28, 10, 32, c("pink", 3))
    cv.vline(7, 28, 32, c("pink", 5))
    cv.rect(8, 29, 9, 31, c("white", 6))
    # 2b. Gold Eau-de-Parfum Bottle (x=12..15, y=27..32)
    cv.px(13, 27, c("kuro", 1))
    cv.px(14, 27, c("yellow", 5))
    cv.rect(12, 28, 15, 32, c("yellow", 4))
    cv.vline(12, 28, 32, c("yellow", 5))
    cv.vline(15, 28, 32, c("yellow", 2))
    cv.hline(13, 14, 30, c("white", 6))
    # 2c. Faceted Amber Crystal Decanter (x=19..23, y=26..32)
    cv.hline(20, 22, 26, c("yellow", 5))
    cv.px(21, 27, c("orange", 4))
    cv.rect(19, 28, 23, 32, c("orange", 3))
    cv.vline(19, 29, 32, c("yellow", 4))
    cv.vline(23, 29, 32, c("orange", 1))
    cv.px(21, 30, c("yellow", 5))
    # 2d. Crystal Aqua Cologne Spray (x=25..28, y=27..32)
    cv.hline(26, 27, 27, c("steel", 5))
    cv.rect(25, 28, 28, 32, c("glass", 4))
    cv.vline(25, 28, 32, c("glass", 6))
    cv.px(26, 30, c("white", 6))
    # 2e. Rose Coffret Gift Box (x=30..34, y=27..32)
    cv.rect(30, 27, 34, 32, c("pink", 4))
    cv.hline(30, 34, 27, c("pink", 5))
    cv.rect(31, 29, 33, 30, c("yellow", 4))
    # 2f. Sapphire Night Perfume (x=36..39, y=27..32)
    cv.px(37, 27, c("yellow", 5))
    cv.rect(36, 28, 39, 32, c("blue", 3))
    cv.vline(36, 28, 32, c("blue", 5))
    cv.px(38, 30, c("yellow", 5))

    # --- Shelf 3 (bottles sitting directly on y=40, above counter trim y=41) ---
    for bx in (7, 10):
        cv.px(bx + 1, 35, c("yellow", 5))
        cv.px(bx + 1, 36, c("yellow", 4))
        cv.rect(bx, 37, bx + 2, 40, c("foliage", 2))
        cv.vline(bx, 37, 40, c("foliage", 4))
        cv.px(bx + 1, 38, c("yellow", 4))
    cv.rect(14, 36, 21, 40, c("wood", 3))
    cv.hline(14, 21, 36, c("wood", 5))
    cv.px(16, 38, c("yellow", 4))
    cv.px(19, 38, c("yellow", 4))
    for bx in (23, 26):
        cv.px(bx + 1, 35, c("yellow", 4))
        cv.rect(bx, 36, bx + 2, 40, c("orange", 3))
        cv.px(bx, 37, c("yellow", 5))
        cv.px(bx + 1, 38, c("white", 6))
    cv.rect(30, 35, 34, 40, c("navy", 2))
    cv.frame(30, 35, 34, 40, c("yellow", 4))
    cv.px(32, 37, c("yellow", 5))
    cv.rect(35, 36, 39, 40, c("red", 2))
    cv.hline(35, 39, 36, c("yellow", 4))
    cv.px(37, 38, c("yellow", 5))

    # Crisp Gold-and-Glass Shelf Rails drawn AFTER bottles so items rest solidly behind the brass rail (y=24, y=33)
    for sy in (24, 33):
        cv.hline(5, 41, sy, c("yellow", 4))
        cv.hline(6, 26, sy, c("yellow", 5))
        for gx in range(8, 40, 6):
            cv.px(gx, sy, c("glass", 6))

    # --- Lower Counter Trim & Plinth (y=41..44) ---
    cv.hline(4, 42, 41, c("yellow", 4))
    cv.hline(4, 28, 41, c("yellow", 5))
    cv.rect(4, 42, 42, 43, c("navy", 1))
    cv.hline(7, 39, 43, c("yellow", 3))
    cv.hline(3, 43, 44, c("navy", 0))
    return cv


# ==============================================================================
# 2. mo2k-c12-currency-exch-ap (3x3 = 48x48, Class B)
# Brightly lit airport currency-exchange kiosk booth with glowing green/amber
# global FX rate board and service window
# ==============================================================================
def gen_currency_exch_ap() -> Canvas:
    cv = Canvas(48, 48)
    sh = c("asphalt", 1)

    # Bottom-right ground shadow
    cv.rect(4, 45, 46, 46, sh)
    cv.rect(45, 6, 46, 45, sh)

    # Strictly vertical booth outer bounds (x=2..44, y=2..44)
    cv.rect(2, 2, 44, 44, c("navy", 0))

    # --- Class B Architectural Roof Slab (y=2..8, 7px deep 3/4 top) ---
    cv.hline(3, 43, 2, c("coolwhite", 1))
    cv.rect(3, 3, 43, 6, c("coolwhite", 4))
    cv.rect(4, 3, 28, 5, c("coolwhite", 5))
    cv.rect(14, 4, 32, 5, c("steel", 3))
    for vx in range(16, 32, 3):
        cv.px(vx, 4, c("steel", 1))
    cv.hline(2, 44, 7, c("blue", 4))
    cv.hline(3, 28, 7, c("blue", 5))
    cv.hline(3, 43, 8, c("yellow", 4))
    cv.hline(3, 43, 9, c("navy", 0))

    # --- Illuminated Booth Header Sign (y=10..14) ---
    cv.rect(3, 10, 43, 14, c("navy", 1))
    cv.rect(5, 11, 8, 13, c("yellow", 4))
    cv.px(6, 11, c("yellow", 5))
    cv.px(7, 12, c("green", 4))
    draw_mini_text(cv, 11, 10, "EXCHANGE", c("white", 6), c("navy", 0))

    # Booth middle cladding frame (y=15..29)
    cv.rect(3, 15, 43, 29, c("coolwhite", 3))
    cv.vline(3, 15, 29, c("coolwhite", 4))
    cv.vline(23, 15, 29, c("steel", 3))
    cv.vline(43, 15, 29, c("coolwhite", 1))

    # --- Left: Slim-Bezel Digital FX Rate Matrix Board (x=4..22, y=15..29) ---
    cv.rect(4, 15, 22, 29, c("kuro", 2))
    cv.rect(5, 16, 21, 28, c("kuro", 0))
    cv.hline(6, 8, 16, c("glass", 5))
    cv.hline(11, 14, 16, c("green", 4))
    cv.hline(17, 20, 16, c("yellow", 4))

    # Row 1: USD (y=18..19)
    cv.rect(6, 18, 8, 19, c("red", 3))
    cv.px(6, 18, c("blue", 3))
    cv.px(8, 18, c("white", 6))
    for dx in (10, 11, 13, 14):
        cv.px(dx, 18, c("green", 5))
        cv.px(dx, 19, c("green", 4))
    for dx in (16, 17, 19, 20):
        cv.px(dx, 18, c("yellow", 5))
        cv.px(dx, 19, c("orange", 4))

    # Row 2: EUR (y=21..22)
    cv.rect(6, 21, 8, 22, c("blue", 3))
    cv.px(7, 21, c("yellow", 5))
    for dx in (10, 12, 13, 14):
        cv.px(dx, 21, c("green", 5))
        cv.px(dx, 22, c("green", 3))
    for dx in (16, 18, 19, 20):
        cv.px(dx, 21, c("yellow", 4))
        cv.px(dx, 22, c("yellow", 3))

    # Row 3: JPY (y=24..25)
    cv.rect(6, 24, 8, 25, c("white", 6))
    cv.px(7, 24, c("red", 3))
    for dx in (10, 11, 12, 14):
        cv.px(dx, 24, c("green", 5))
        cv.px(dx, 25, c("green", 4))
    for dx in (16, 17, 18, 20):
        cv.px(dx, 24, c("yellow", 5))
        cv.px(dx, 25, c("orange", 4))

    # Row 4: KRW/GBP (y=27..28)
    cv.rect(6, 27, 8, 28, c("blue", 4))
    cv.px(7, 27, c("red", 4))
    cv.px(8, 28, c("white", 6))
    for dx in (10, 11, 13, 14):
        cv.px(dx, 27, c("green", 4))
        cv.px(dx, 28, c("green", 3))
    for dx in (16, 17, 19, 20):
        cv.px(dx, 27, c("yellow", 4))
        cv.px(dx, 28, c("orange", 3))

    # --- Right: Bright Glass Teller Service Window (x=24..42, y=15..29) ---
    cv.rect(24, 15, 42, 29, c("steel", 2))
    cv.rect(25, 16, 41, 28, c("glass", 4))
    cv.hline(25, 41, 16, c("cream", 5))
    cv.hline(25, 41, 17, c("glass", 5))
    # Interior teller silhouette & cash counter monitor behind glass
    cv.rect(26, 23, 30, 27, c("kuro", 2))
    cv.hline(26, 30, 23, c("steel", 4))
    # Neatly sculpted clerk head & uniform behind glass (x=35..39, y=18..26)
    cv.hline(36, 38, 18, c("kuro", 1))      # clerk hair
    cv.rect(36, 19, 38, 20, c("kinari", 4)) # clerk face
    cv.rect(35, 21, 39, 26, c("navy", 2))   # vest
    cv.px(37, 21, c("white", 6))            # crisp shirt collar
    cv.px(37, 22, c("yellow", 4))           # tie accent
    # Diagonal specular glass glints
    for i in range(5):
        cv.px(26 + i, 20 - (i // 2), c("glass", 6))
        cv.px(39 + (i // 3), 18 + i, c("white", 6))
    # Circular stainless speech intercom disc on glass (x=32..34, y=20..22)
    cv.rect(32, 20, 34, 22, c("steel", 5))
    cv.px(33, 21, c("kuro", 1))
    # Recessed dark stainless cash deal-tray slot (x=29..37, y=27..29)
    cv.rect(29, 27, 37, 29, c("steel", 3))
    cv.rect(30, 28, 36, 29, c("kuro", 1))
    cv.hline(31, 34, 28, c("green", 4))

    # --- Projecting 5px 3/4 Granite Service Counter Ledge (y=30..34) ---
    cv.rect(2, 30, 44, 33, c("white", 5))
    cv.hline(3, 35, 30, c("white", 6))
    for gx in (12, 18, 25, 33):
        cv.px(gx, 32, c("coolwhite", 4))    # subtle granite mineral flecks
    cv.hline(2, 44, 34, c("coolwhite", 3))  # 1px front granite lip
    cv.hline(3, 43, 35, c("navy", 0))       # crisp under-counter eave shadow
    # Small acrylic rate-flyer stand & PIN pad
    cv.rect(5, 29, 8, 32, c("blue", 4))
    cv.rect(6, 29, 7, 31, c("white", 6))
    cv.rect(39, 31, 41, 33, c("kuro", 2))
    cv.px(40, 31, c("green", 4))

    # --- Lower Architectural Front Counter Base (y=36..44) ---
    cv.rect(3, 36, 43, 43, c("blue", 2))
    cv.rect(3, 36, 9, 43, c("coolwhite", 3))
    cv.rect(37, 36, 43, 43, c("coolwhite", 2))
    cv.rect(11, 37, 35, 42, c("blue", 3))
    cv.hline(11, 35, 37, c("blue", 4))
    # Gold currency exchange arrows emblem
    cv.hline(19, 26, 39, c("yellow", 5))
    cv.px(25, 38, c("yellow", 5))
    cv.hline(20, 27, 41, c("yellow", 4))
    cv.px(21, 42, c("yellow", 4))
    cv.hline(3, 43, 43, c("steel", 2))
    cv.hline(2, 44, 44, c("navy", 0))
    return cv


# ==============================================================================
# 3. mo2k-c12-customs-desk-ap (3x2 = 48x32, Class A)
# Stainless airport customs inspection table with red/green channel sign and
# opened checked suitcase under inspection
# ==============================================================================
def gen_customs_desk_ap() -> Canvas:
    cv = Canvas(48, 32)
    sh = c("asphalt", 1)

    # Bottom-right contact shadow
    cv.rect(5, 29, 46, 30, sh)
    cv.rect(45, 12, 46, 29, sh)

    # --- Class A Stainless Inspection Table (x=3..44, y=9..29) ---
    cv.rect(3, 9, 44, 29, c("steel", 0))
    # 8px deep 3/4 Brushed Stainless Top Deck (y=9..16)
    cv.hline(4, 43, 9, c("steel", 2))
    cv.rect(4, 10, 43, 16, c("steel", 5))
    cv.rect(4, 10, 24, 13, c("steel", 6))
    cv.hline(5, 42, 15, c("steel", 4))
    cv.vline(4, 10, 16, c("steel", 6))
    cv.vline(43, 10, 16, c("steel", 3))
    # 1px crisp front arris (y=17) + 1px under-top eave shadow (y=18)
    cv.hline(3, 44, 17, c("white", 6))
    cv.hline(32, 44, 17, c("steel", 5))
    cv.hline(4, 43, 18, c("steel", 1))
    # Blue "CUSTOMS" accent trim band (y=19..20)
    cv.rect(4, 19, 43, 20, c("navy", 2))
    cv.hline(14, 33, 19, c("blue", 4))

    # Front stainless steel sliding-cabinet doors (y=21..26)
    cv.rect(4, 21, 43, 26, c("steel", 3))
    for bx0, bx1 in ((6, 16), (18, 29), (31, 41)):
        cv.frame(bx0, 21, bx1, 26, c("steel", 2))
        cv.rect(bx0 + 1, 22, bx1 - 1, 25, c("steel", 4))
        mx = (bx0 + bx1) // 2
        cv.hline(mx - 1, mx + 1, 23, c("steel", 1))
        cv.hline(mx - 1, mx + 1, 24, c("steel", 5))

    # Yellow-and-dark customs boundary hazard stripe on kickplate (y=27..28)
    for x in range(4, 44):
        stripe_col = c("yellow", 4) if ((x // 2) % 2 == 0) else c("kuro", 1)
        cv.px(x, 27, stripe_col)
        cv.px(x, 28, c("steel", 1) if stripe_col == c("kuro", 1) else c("yellow", 3))
    cv.hline(3, 44, 29, c("steel", 0))

    # --- Rear-Left Red/Green Channel Sign Stand (x=5..15, y=1..11) ---
    cv.vline(7, 9, 11, c("steel", 3))
    cv.vline(13, 9, 11, c("steel", 2))
    cv.px(7, 11, c("steel", 1))
    cv.px(13, 11, c("steel", 1))
    cv.rect(5, 1, 15, 9, c("steel", 0))
    cv.hline(6, 14, 1, c("steel", 6))
    cv.hline(6, 14, 2, c("steel", 4))
    # Green Channel (Nothing to Declare, x=6..10, y=3..8)
    cv.rect(6, 3, 10, 8, c("green", 3))
    cv.vline(6, 3, 8, c("green", 4))
    cv.px(7, 6, c("white", 6))
    cv.px(8, 7, c("white", 6))
    cv.px(9, 5, c("white", 6))
    cv.px(10, 4, c("green", 5))
    # Red Channel (Goods to Declare, x=11..14, y=3..8)
    cv.rect(11, 3, 14, 8, c("red", 3))
    cv.vline(14, 3, 8, c("red", 2))
    cv.vline(12, 4, 5, c("white", 6))
    cv.px(12, 7, c("yellow", 5))
    cv.px(13, 4, c("red", 4))

    # --- Opened Checked Hardshell Suitcase Under Inspection (x=17..36, y=3..15) ---
    cv.hline(18, 37, 15, c("steel", 3))
    cv.vline(36, 10, 15, c("steel", 3))

    # Back flipped-open hardshell lid (x=18..35, y=3..8) with thick navy shell rim & steel hinges
    cv.rect(18, 3, 35, 8, c("navy", 0))
    cv.frame(18, 3, 35, 8, c("navy", 2))
    cv.hline(19, 34, 3, c("navy", 4))       # top rim highlight of open lid
    cv.rect(20, 4, 33, 7, c("kuro", 2))     # dark mesh organizer interior
    for mx in range(21, 33, 2):
        cv.px(mx, 5, c("kuro", 4))
        cv.px(mx + 1, 6, c("kuro", 4))
    cv.hline(20, 33, 6, c("orange", 3))     # mesh pocket zipper line
    cv.rect(22, 4, 25, 5, c("white", 6))    # tucked boarding/customs slip
    # Twin chrome hinges connecting lid to lower tray (y=8..9)
    cv.rect(21, 8, 22, 9, c("steel", 5))
    cv.rect(31, 8, 32, 9, c("steel", 5))

    # Lower suitcase tray lying open on 3/4 table (x=17..35, y=9..15)
    cv.rect(17, 9, 35, 15, c("navy", 0))
    cv.frame(18, 9, 34, 13, c("steel", 4))  # silver zipper perimeter
    # Packed garments & inspected amber bottle inside open tray (x=19..33, y=10..13)
    cv.rect(19, 10, 23, 13, c("pink", 4))
    cv.hline(19, 23, 10, c("pink", 5))
    cv.rect(24, 10, 28, 12, c("cream", 5))
    cv.hline(24, 28, 10, c("white", 6))
    cv.rect(24, 13, 29, 13, c("blue", 3))
    cv.rect(30, 10, 33, 13, c("navy", 1))
    cv.rect(30, 11, 32, 12, c("orange", 4))
    cv.px(31, 11, c("white", 6))
    cv.px(33, 11, c("yellow", 5))
    cv.vline(24, 10, 13, c("yellow", 4))    # yellow luggage retention strap
    cv.px(24, 11, c("kuro", 1))
    # Front 2px hardshell wall of open suitcase + twin silver TSA latches (y=14..15)
    cv.hline(18, 34, 14, c("navy", 3))
    cv.px(21, 14, c("white", 6))
    cv.px(31, 14, c("white", 6))
    cv.hline(17, 35, 15, c("navy", 1))
    # Red checked-baggage tag hanging off right carry handle
    cv.px(36, 12, c("kuro", 2))
    cv.rect(36, 13, 37, 14, c("red", 3))

    # --- Officer Clipboard & Contraband Wand on Right (x=38..42, y=10..15) ---
    cv.rect(38, 10, 41, 14, c("yellow", 3))
    cv.rect(39, 11, 41, 13, c("white", 6))
    cv.px(39, 10, c("steel", 2))
    cv.vline(42, 11, 15, c("kuro", 1))
    cv.px(42, 11, c("green", 4))
    return cv


# ==============================================================================
# 4. mo2k-c12-lounge-pod-chair (2x2 = 32x32, Class A)
# High-walled navy-and-cream airport VIP lounge wingback pod chair with fold-out
# tray table, wine glass, and laptop
# ==============================================================================
def gen_lounge_pod_chair() -> Canvas:
    cv = Canvas(32, 32)
    sh = c("asphalt", 1)

    # Bottom-right floor shadow
    cv.ellipse_fill(6, 27, 26, 30, sh)
    cv.rect(24, 20, 28, 28, sh)

    # Swivel VIP Lounge Pedestal & Circular Base (y=24..29)
    cv.ellipse_fill(7, 25, 21, 28, c("steel", 1))
    cv.ellipse_fill(8, 25, 20, 27, c("steel", 4))
    cv.hline(9, 15, 26, c("steel", 6))
    cv.rect(12, 23, 16, 26, c("steel", 2))
    cv.vline(13, 23, 26, c("steel", 5))
    cv.hline(12, 16, 25, c("yellow", 3))

    # --- Class A High-Walled Navy Acoustic Pod Shell (strictly vertical x=3..24) ---
    cv.rect(3, 2, 24, 23, c("navy", 0))
    # Gently sculpted top corners while preserving strictly vertical outer walls x=3 and x=24 (y=4..23)
    cv.clear_px(3, 2)
    cv.clear_px(24, 2)
    cv.px(4, 2, c("navy", 0))
    cv.px(23, 2, c("navy", 0))
    cv.px(3, 3, c("navy", 0))
    cv.px(24, 3, c("navy", 0))

    # 5px 3/4 Top Acoustic Hood Slab (y=2..6) + 1px Gold Front Rim (y=7)
    cv.hline(5, 22, 2, c("navy", 2))
    cv.rect(4, 3, 23, 6, c("navy", 3))
    cv.rect(4, 3, 16, 5, c("navy", 4))
    cv.hline(6, 21, 7, c("yellow", 4))
    cv.hline(7, 20, 8, c("navy", 0))        # deep under-hood eave shadow!

    # Thick Left Wingback Privacy Wall (x=3..7, y=4..23) stepping down into 3/4 armrest at y=15
    cv.rect(4, 4, 6, 14, c("navy", 3))
    cv.vline(4, 4, 22, c("navy", 4))
    cv.vline(7, 7, 15, c("yellow", 3))
    # Left padded armrest 3/4 top deck (x=4..7, y=15..18) + front face (y=19..22)
    cv.rect(4, 15, 7, 18, c("navy", 4))
    cv.hline(4, 7, 18, c("yellow", 3))
    cv.rect(4, 19, 7, 22, c("navy", 2))

    # Right Wingback Privacy Wall (x=20..24, y=4..13) supporting the fold-out tray
    cv.rect(21, 4, 23, 12, c("navy", 2))
    cv.vline(21, 4, 12, c("navy", 3))
    cv.vline(20, 7, 12, c("yellow", 3))

    # --- Tufted Warm-Cream Vertical Backrest (x=8..19, y=9..15) ---
    cv.rect(8, 9, 19, 15, c("cream", 3))
    cv.rect(8, 9, 15, 14, c("cream", 4))
    # Diamond/channel tufting stitches
    cv.hline(8, 19, 12, c("cream", 1))
    cv.vline(11, 10, 15, c("cream", 2))
    cv.vline(16, 10, 15, c("cream", 2))
    # Plush VIP white headrest pillow (x=10..17, y=9..11) + warm LED reading lamp
    cv.rect(10, 9, 17, 11, c("white", 5))
    cv.hline(10, 15, 9, c("white", 6))
    cv.px(8, 10, c("yellow", 5))

    # --- Class A 5px Bright Sunlit 3/4 Seat Cushion (x=8..19, y=16..20) + Front Skirt ---
    cv.hline(8, 19, 16, c("cream", 2))      # rear seat crease
    cv.rect(8, 17, 19, 20, c("cream", 5))
    cv.rect(8, 17, 15, 19, c("cream", 6))   # bright horizontal seat top plane!
    cv.hline(8, 19, 20, c("yellow", 4))     # 1px front champagne piping
    cv.rect(8, 21, 19, 22, c("navy", 2))    # front upholstered seat apron
    cv.hline(8, 19, 21, c("navy", 1))
    cv.hline(3, 24, 23, c("navy", 0))

    # --- 3/4 Fold-Out Walnut Tray Table on Right Arm (x=16..28, y=13..18) ---
    cv.rect(16, 13, 28, 18, c("cedar", 0))
    cv.rect(17, 13, 27, 17, c("cedar", 4))
    cv.hline(17, 25, 13, c("cedar", 5))
    cv.hline(16, 28, 18, c("cedar", 2))
    cv.rect(20, 19, 24, 22, c("navy", 1))

    # --- Open Silver Laptop on Tray (x=17..23, y=9..15) ---
    cv.rect(17, 9, 23, 13, c("steel", 1))
    cv.hline(17, 23, 9, c("steel", 5))
    cv.rect(18, 10, 22, 12, c("glass", 5))
    cv.rect(18, 10, 20, 11, c("white", 6))
    cv.px(21, 11, c("blue", 4))
    cv.rect(17, 13, 23, 15, c("steel", 5))
    cv.hline(18, 22, 14, c("kuro", 2))

    # --- Crystal Red-Wine Glass on Tray (x=25..27, y=10..15) ---
    cv.hline(25, 27, 10, c("white", 6))
    cv.hline(25, 27, 11, c("red", 3))
    cv.px(25, 11, c("red", 4))
    cv.px(26, 12, c("red", 2))
    cv.vline(26, 13, 14, c("glass", 6))
    cv.hline(25, 27, 15, c("white", 6))
    return cv


# ==============================================================================
# 5. mo2k-c12-atc-radar-desk (4x2 = 64x32, Class B)
# Air-traffic-control tower desk with twin circular green/cyan radar approach
# screens, flight strips, and radio headset
# ==============================================================================
def gen_atc_radar_desk() -> Canvas:
    cv = Canvas(64, 32)
    sh = c("asphalt", 1)

    # Bottom-right contact shadow
    cv.rect(4, 29, 61, 30, sh)
    cv.rect(60, 16, 61, 29, sh)

    # --- Class B Deep 3/4 ATC Console Desk Base (x=2..59, y=13..29) ---
    cv.rect(2, 13, 59, 29, c("kuro", 0))
    # 7px 3/4 Technical Worktop (y=13..19)
    cv.hline(3, 58, 13, c("steel", 2))
    cv.rect(3, 14, 58, 18, c("steel", 4))
    cv.rect(4, 14, 34, 16, c("steel", 5))
    cv.hline(3, 58, 19, c("kuro", 2))
    cv.hline(3, 58, 20, c("steel", 5))
    cv.hline(3, 58, 21, c("kuro", 0))

    # Front Avionics Pedestal Bays & Center Knee-Well
    cv.rect(3, 22, 18, 28, c("kuro", 2))
    cv.frame(4, 22, 17, 27, c("steel", 2))
    for ly in (24, 26):
        cv.hline(6, 14, ly, c("kuro", 0))
    cv.px(15, 23, c("green", 4))
    cv.px(16, 23, c("yellow", 4))

    cv.rect(19, 22, 42, 28, c("kuro", 0))
    cv.rect(20, 23, 41, 27, c("kuro", 1))
    cv.hline(19, 42, 27, c("steel", 2))

    cv.rect(43, 22, 58, 28, c("kuro", 2))
    cv.frame(44, 22, 57, 27, c("steel", 2))
    for ly in (24, 26):
        cv.hline(46, 54, ly, c("kuro", 0))
    cv.px(55, 23, c("green", 4))
    cv.px(56, 23, c("glass", 5))
    cv.hline(2, 59, 29, c("kuro", 0))

    # --- Class B Twin Circular Approach Radar Displays (Slim 1-2px Top Bezels!) ---
    # Monitor 1: Primary Green Phosphor Approach Radar (x=5..23, y=2..14)
    cv.rect(12, 13, 16, 14, c("steel", 2))
    cv.rect(5, 2, 23, 13, c("kuro", 0))
    cv.hline(6, 22, 2, c("steel", 4))
    cv.frame(6, 3, 22, 12, c("kuro", 2))
    cv.rect(7, 4, 21, 11, c("green", 0))
    cv.hline(10, 18, 7, c("green", 1))
    cv.vline(14, 4, 11, c("green", 1))
    for rx, ry in ((12, 4), (13, 4), (15, 4), (16, 4),
                   (10, 5), (18, 5), (9, 6), (19, 6),
                   (9, 8), (19, 8), (10, 9), (18, 9),
                   (11, 10), (17, 10), (12, 11), (13, 11), (15, 11), (16, 11)):
        cv.px(rx, ry, c("green", 2))
    for ax, ay in ((15, 7), (16, 6), (17, 6), (18, 6), (16, 7), (17, 7)):
        cv.px(ax, ay, c("green", 2))
    for sx, sy in ((14, 7), (15, 6), (16, 5), (17, 5), (18, 4)):
        cv.px(sx, sy, c("green", 4))
    cv.px(14, 7, c("green", 5))
    cv.hline(11, 13, 8, c("glass", 5))
    cv.px(17, 5, c("white", 6))
    cv.px(11, 6, c("yellow", 5))
    cv.px(16, 9, c("green", 5))

    # Monitor 2: Secondary Cyan/Green Terminal Airspace Radar (x=25..43, y=2..14)
    cv.rect(32, 13, 36, 14, c("steel", 2))
    cv.rect(25, 2, 43, 13, c("kuro", 0))
    cv.hline(26, 42, 2, c("steel", 4))
    cv.frame(26, 3, 42, 12, c("kuro", 2))
    cv.rect(27, 4, 41, 11, c("teal", 0))
    cv.hline(30, 38, 8, c("teal", 1))
    cv.vline(34, 4, 11, c("teal", 1))
    for rx, ry in ((32, 4), (33, 4), (35, 4), (36, 4),
                   (30, 5), (38, 5), (29, 6), (39, 6),
                   (29, 9), (39, 9), (30, 10), (38, 10),
                   (32, 11), (33, 11), (35, 11), (36, 11)):
        cv.px(rx, ry, c("teal", 2))
    for ix, iy in ((33, 6), (35, 6), (32, 7), (36, 7), (33, 9), (35, 9)):
        cv.px(ix, iy, c("glass", 4))
    for sx, sy in ((34, 8), (33, 9), (32, 9), (31, 10)):
        cv.px(sx, sy, c("green", 5))
    cv.px(37, 6, c("yellow", 5))
    cv.px(38, 6, c("glass", 6))
    cv.px(31, 6, c("green", 5))
    cv.px(36, 9, c("orange", 4))

    # --- Right Upper Bay: Flight-Progress Strip Rack & UTC Clock (x=45..57, y=3..13) ---
    cv.rect(45, 3, 57, 13, c("kuro", 0))
    cv.hline(46, 56, 3, c("steel", 4))
    cv.rect(46, 4, 56, 5, c("kuro", 1))
    for cx_led in (48, 49, 51, 53, 54):
        cv.px(cx_led, 4, c("orange", 4))
    strips = [
        (6, c("cream", 5), c("blue", 3)),
        (8, c("glass", 5), c("navy", 2)),
        (10, c("yellow", 4), c("red", 3)),
        (12, c("cream", 4), c("green", 3)),
    ]
    for sy, bg_col, tag_col in strips:
        cv.hline(46, 56, sy, bg_col)
        cv.hline(46, 48, sy, tag_col)
        cv.px(50, sy, c("kuro", 2))
        cv.px(53, sy, c("kuro", 2))
        cv.px(55, sy, c("kuro", 2))

    # --- Desktop Instruments, Keypads, Trackball & Radio Headset (y=14..18) ---
    cv.rect(7, 15, 15, 18, c("kuro", 2))
    cv.px(8, 16, c("green", 4))
    cv.px(10, 16, c("green", 4))
    cv.px(12, 16, c("yellow", 4))
    cv.px(14, 16, c("red", 3))
    cv.hline(8, 14, 17, c("steel", 4))
    cv.vline(18, 13, 17, c("kuro", 1))
    cv.px(19, 12, c("kuro", 2))

    cv.rect(25, 15, 34, 18, c("kuro", 2))
    for kx in range(26, 34, 2):
        cv.px(kx, 16, c("steel", 5))
        cv.px(kx, 17, c("steel", 4))
    cv.rect(36, 15, 40, 18, c("kuro", 2))
    cv.rect(37, 16, 38, 17, c("glass", 5))
    cv.px(37, 16, c("white", 6))

    # High-contrast Aviation Radio Headset resting on right desk pad (x=47..56, y=14..18)
    cv.hline(49, 54, 14, c("kuro", 0))
    cv.hline(50, 53, 14, c("blue", 4))       # padded blue aviation headband cushion
    cv.rect(47, 15, 49, 17, c("kuro", 0))    # left earcup
    cv.px(48, 16, c("yellow", 4))            # yellow aviation earcup shell
    cv.rect(54, 15, 56, 17, c("kuro", 0))    # right earcup
    cv.px(55, 16, c("yellow", 4))
    cv.hline(49, 53, 18, c("white", 6))      # chrome mic boom
    cv.px(51, 18, c("orange", 4))            # foam mic windscreen tip
    return cv


# ==============================================================================
# 6. mo2k-c12-windsock-runway (2x3 = 32x48, Class C)
# Classic airport airfield orange-and-white striped windsock billowing
# horizontally from a slim white mast
# ==============================================================================
def gen_windsock_runway() -> Canvas:
    cv = Canvas(32, 48)
    sh = c("asphalt", 1)

    # Ground shadow on tarmac: mast base shadow + floating drop-shadow of billowing sock
    cv.ellipse_fill(4, 42, 14, 46, sh)
    cv.ellipse_fill(13, 44, 29, 46, sh)

    # --- 3/4 Elliptical Concrete & Safety-Yellow Airfield Foundation Pad (x=2..12, y=40..45) ---
    cv.ellipse_fill(2, 41, 12, 45, c("concrete", 1))
    cv.ellipse_fill(2, 40, 12, 44, c("concrete", 4))
    cv.hline(4, 9, 40, c("concrete", 5))
    cv.px(3, 42, c("yellow", 4))
    cv.px(4, 43, c("yellow", 4))
    cv.px(10, 43, c("yellow", 3))
    cv.px(11, 42, c("yellow", 3))
    cv.rect(5, 39, 9, 41, c("steel", 2))
    cv.hline(5, 9, 39, c("steel", 5))
    cv.px(5, 40, c("kuro", 1))
    cv.px(9, 40, c("kuro", 1))

    # --- Class C Slim Cylindrical White Mast (x=6..8, y=5..38) ---
    for y in range(5, 39):
        if y in (26, 27, 33, 34):
            cv.px(6, y, c("orange", 5))
            cv.px(7, y, c("orange", 3))
            cv.px(8, y, c("red", 1))
        else:
            cv.px(6, y, c("white", 6))
            cv.px(7, y, c("coolwhite", 4))
            cv.px(8, y, c("coolwhite", 1))
    cv.vline(5, 5, 38, c("coolwhite", 0))

    # Small airfield cross-arm anemometer on mid-mast
    cv.hline(2, 5, 20, c("steel", 3))
    cv.px(2, 19, c("steel", 5))
    cv.px(2, 20, c("steel", 1))

    # Top Red Aviation Obstruction Beacon (x=6..8, y=2..4)
    cv.rect(6, 2, 8, 4, c("red", 2))
    cv.px(6, 2, c("red", 5))
    cv.px(7, 2, c("red", 4))
    cv.px(6, 3, c("white", 6))
    cv.hline(5, 8, 4, c("steel", 2))

    # --- Swivel Collar & Steel Bridle Wires ---
    cv.rect(6, 10, 8, 12, c("steel", 3))
    cv.px(6, 10, c("steel", 6))
    cv.px(9, 9, c("steel", 4))
    cv.px(10, 7, c("steel", 4))
    cv.px(9, 11, c("steel", 5))
    cv.px(9, 13, c("steel", 3))
    cv.px(10, 14, c("steel", 3))

    # --- Billowing 5-Band Orange-and-White Windsock (x=11..30, y=6..16) ---
    profile: dict[int, tuple[int, int]] = {
        11: (6, 15),
        12: (6, 15),
        13: (6, 15),
        14: (6, 15),
        15: (7, 15),
        16: (7, 15),
        17: (7, 15),
        18: (7, 15),
        19: (8, 15),
        20: (8, 16),
        21: (8, 16),
        22: (8, 16),
        23: (9, 16),
        24: (9, 16),
        25: (9, 15),
        26: (9, 15),
        27: (10, 15),
        28: (10, 15),
        29: (10, 15),
        30: (10, 14),
    }

    for x in range(11, 31):
        yt, yb = profile[x]
        is_orange = (x <= 15) or (20 <= x <= 23) or (x >= 27)
        h_col = max(1, yb - yt)
        for y in range(yt, yb + 1):
            t = (y - yt) / h_col
            if is_orange:
                if y == yt:
                    col = c("orange", 2)
                elif t < 0.28:
                    col = c("orange", 5)
                elif t < 0.55:
                    col = c("orange", 4)
                elif t < 0.82:
                    col = c("orange", 3)
                else:
                    col = c("orange", 1)
            else:
                if y == yt:
                    col = c("coolwhite", 2)
                elif t < 0.30:
                    col = c("white", 6)
                elif t < 0.60:
                    col = c("white", 5)
                elif t < 0.85:
                    col = c("coolwhite", 3)
                else:
                    col = c("coolwhite", 1)
            cv.px(x, y, col)

    # Open 3/4 elliptical intake hoop & dark shaded hollow throat
    cv.vline(10, 8, 13, c("steel", 2))
    cv.px(11, 6, c("steel", 4))
    cv.px(11, 15, c("steel", 1))
    cv.vline(11, 8, 13, c("orange", 0))
    cv.vline(12, 9, 12, c("red", 1))
    cv.vline(30, 11, 13, c("orange", 0))
    return cv


# ==============================================================================
# 7. mo2k-c12-baggage-wrap-st (2x2 = 32x32, Class A)
# Bright blue-and-yellow airport luggage-protection turntable wrapping a green
# suitcase in clear stretch film
# ==============================================================================
def gen_baggage_wrap_st() -> Canvas:
    cv = Canvas(32, 32)
    sh = c("asphalt", 1)

    # Bottom-right contact shadow
    cv.rect(4, 28, 30, 29, sh)
    cv.rect(29, 7, 30, 28, sh)

    # --- Class A Machine Base Platform (x=2..28, y=19..28) ---
    cv.rect(2, 19, 28, 28, c("blue", 0))
    cv.rect(3, 19, 27, 23, c("blue", 3))
    cv.hline(3, 20, 19, c("yellow", 4))
    cv.vline(3, 19, 23, c("yellow", 5))
    cv.hline(2, 28, 24, c("yellow", 4))
    cv.hline(3, 19, 24, c("yellow", 5))
    cv.rect(3, 25, 27, 27, c("blue", 2))
    cv.hline(3, 27, 25, c("blue", 1))
    for sx in (3, 4, 26, 27):
        cv.px(sx, 26, c("yellow", 4) if sx % 2 == 1 else c("kuro", 1))
        cv.px(sx, 27, c("kuro", 1) if sx % 2 == 1 else c("yellow", 3))
    cv.rect(11, 26, 13, 27, c("yellow", 4))
    cv.hline(2, 28, 28, c("blue", 0))

    # 3/4 Elliptical Dark-Steel Rotary Turntable Disc (x=4..19, y=19..23)
    cv.ellipse_fill(4, 19, 19, 23, c("kuro", 1))
    cv.ellipse_fill(5, 19, 18, 22, c("kuro", 3))
    cv.hline(7, 15, 20, c("steel", 4))

    # --- Class A Vertical Film Mast & Control Tower (x=21..28, y=3..23) ---
    cv.rect(21, 3, 28, 23, c("blue", 0))
    cv.hline(22, 27, 3, c("yellow", 2))
    cv.rect(22, 4, 27, 6, c("yellow", 4))
    cv.rect(22, 4, 25, 5, c("yellow", 5))
    cv.hline(21, 28, 7, c("yellow", 3))
    cv.hline(22, 27, 8, c("blue", 1))
    cv.rect(22, 9, 27, 23, c("blue", 3))
    cv.vline(23, 9, 22, c("kuro", 1))
    cv.rect(25, 11, 27, 18, c("yellow", 4))
    cv.px(26, 12, c("green", 4))
    cv.px(26, 14, c("red", 3))
    cv.px(26, 16, c("blue", 2))

    # Sliding Vertical White Stretch-Film Roll Cylinder on Mast (x=21..24, y=9..17)
    cv.rect(21, 9, 24, 17, c("coolwhite", 1))
    cv.vline(21, 9, 17, c("white", 6))
    cv.vline(22, 9, 17, c("white", 5))
    cv.vline(23, 9, 17, c("coolwhite", 3))
    cv.hline(21, 23, 9, c("steel", 3))
    cv.hline(21, 23, 17, c("steel", 2))

    # --- Upright Green Suitcase on Turntable Wrapped in Clear Stretch Film (x=6..17, y=4..21) ---
    cv.hline(10, 13, 4, c("kuro", 1))
    cv.vline(10, 4, 6, c("steel", 4))
    cv.vline(13, 4, 6, c("steel", 3))

    # Emerald green hardshell suitcase body (5px 3/4 top lid y=6..10 + front shell y=11..20)
    cv.rect(6, 6, 17, 20, c("green", 0))
    cv.rect(7, 7, 16, 10, c("green", 3))
    cv.rect(7, 7, 13, 9, c("green", 4))
    cv.hline(7, 16, 10, c("green", 5))      # crisp top-lid front arris
    cv.rect(7, 11, 16, 19, c("green", 3))
    cv.vline(7, 11, 19, c("green", 4))
    cv.vline(10, 11, 19, c("green", 2))     # vertical suitcase shell groove
    cv.vline(13, 11, 19, c("green", 2))
    cv.vline(16, 11, 19, c("green", 1))
    # Corner bumpers + caster wheels + red baggage tag
    cv.px(7, 7, c("kuro", 1))
    cv.px(16, 7, c("kuro", 1))
    cv.px(7, 21, c("kuro", 1))
    cv.px(16, 21, c("kuro", 1))
    cv.px(5, 9, c("red", 3))

    # Translucent-look Clear Stretch-Film Banding (y=11..16): preserves green body readability underneath!
    cv.hline(6, 17, 11, c("glass", 6))      # upper wrap edge glint
    cv.hline(7, 16, 12, c("teal", 4))       # green seen through clear film
    cv.hline(7, 16, 13, c("green", 4))
    cv.hline(7, 16, 14, c("teal", 5))
    cv.hline(7, 16, 15, c("teal", 4))
    cv.hline(6, 17, 16, c("glass", 6))      # lower wrap edge glint
    # Crisp diagonal white specular plastic wrap creases & cling-edges
    for gx, gy in ((6, 12), (8, 12), (9, 13), (11, 13), (12, 14), (14, 15), (17, 13), (17, 15)):
        cv.px(gx, gy, c("white", 6))
    cv.vline(6, 11, 16, c("white", 6))

    # Taut stretched transparent film web pulling horizontally from suitcase (x=17) to roll (x=20)
    cv.hline(17, 20, 10, c("glass", 6))
    cv.hline(18, 20, 12, c("glass", 4))
    cv.hline(17, 20, 13, c("white", 6))
    cv.hline(18, 20, 15, c("glass", 4))
    cv.hline(17, 20, 16, c("glass", 6))
    return cv


# ==============================================================================
# 8. mo2k-c12-baggage-sizer (2x2 = 32x32, Class C)
# Airline gate blue metal carry-on baggage sizer cage beside a red luggage
# scale and weight chart
# ==============================================================================
def gen_baggage_sizer() -> Canvas:
    cv = Canvas(32, 32)
    sh = c("asphalt", 1)

    # Ground shadows under open sizer frame & red scale pad
    cv.hline(4, 17, 29, sh)
    cv.hline(5, 16, 25, sh)
    cv.rect(19, 28, 30, 29, sh)

    # --- Left: Airline Gate Blue Metal Carry-On Sizer Cage (x=2..16, y=2..28) ---
    cv.rect(3, 2, 15, 10, c("navy", 0))
    cv.hline(4, 14, 2, c("blue", 4))
    cv.rect(4, 3, 14, 4, c("blue", 3))
    cv.hline(5, 9, 3, c("white", 6))
    cv.px(13, 3, c("yellow", 4))
    cv.rect(4, 5, 14, 9, c("white", 6))
    # Tiny carry-on bag icon (x=5..7, y=6..8) + green/red limit chart (x=9..13)
    cv.px(6, 5, c("navy", 2))
    cv.rect(5, 6, 7, 8, c("blue", 3))
    cv.hline(9, 13, 6, c("red", 3))
    cv.rect(9, 7, 13, 8, c("green", 3))
    cv.px(10, 7, c("white", 6))

    # Rear cage vertical posts & rear floor rail (darker for 3/4 depth, open transparent cage!)
    cv.vline(4, 11, 24, c("blue", 1))
    cv.vline(14, 11, 24, c("blue", 1))
    cv.hline(4, 14, 24, c("blue", 1))
    cv.hline(4, 14, 19, c("blue", 1))
    cv.px(3, 25, c("blue", 2))
    cv.px(3, 26, c("blue", 2))
    cv.px(15, 25, c("blue", 1))
    cv.px(15, 26, c("blue", 1))

    # Rear top bar (y=11..12) + 3/4 side top depth bars (y=12..14)
    cv.hline(3, 15, 11, c("blue", 3))
    cv.hline(4, 14, 12, c("navy", 1))
    cv.vline(2, 12, 14, c("blue", 4))
    cv.vline(3, 12, 14, c("blue", 2))
    cv.vline(15, 12, 14, c("blue", 3))
    cv.vline(16, 12, 14, c("navy", 1))

    # Front tubular cage face (y=14..28)
    cv.vline(2, 14, 28, c("blue", 4))
    cv.vline(3, 14, 28, c("blue", 2))
    cv.vline(9, 15, 27, c("blue", 3))
    cv.vline(15, 14, 28, c("blue", 3))
    cv.vline(16, 14, 28, c("navy", 0))
    cv.hline(2, 16, 14, c("blue", 5))
    cv.hline(2, 16, 15, c("navy", 1))
    cv.hline(6, 12, 14, c("yellow", 4))
    cv.hline(3, 15, 21, c("blue", 3))
    cv.hline(2, 16, 27, c("blue", 4))
    cv.hline(2, 16, 28, c("navy", 0))

    # --- Right: Red Digital Luggage Scale (x=18..29, y=6..28) ---
    cv.rect(20, 6, 28, 12, c("red", 0))
    cv.hline(21, 27, 6, c("red", 4))
    cv.rect(21, 7, 27, 11, c("kuro", 0))
    cv.rect(22, 8, 23, 9, c("green", 5))
    cv.px(23, 10, c("green", 4))
    cv.rect(25, 8, 26, 10, c("green", 5))
    cv.px(25, 9, c("kuro", 0))
    cv.px(24, 10, c("yellow", 5))
    for y in range(13, 21):
        cv.px(23, y, c("red", 4))
        cv.px(24, y, c("red", 2))
        cv.px(25, y, c("red", 0))

    cv.rect(18, 20, 29, 28, c("red", 0))
    cv.rect(19, 20, 28, 24, c("red", 3))
    cv.hline(19, 26, 20, c("red", 4))
    cv.rect(20, 21, 27, 23, c("steel", 2))
    for tx in range(20, 28):
        for ty in range(21, 24):
            if (tx + ty) % 2 == 0:
                cv.px(tx, ty, c("steel", 4))
    cv.hline(18, 29, 25, c("red", 4))
    cv.hline(19, 25, 25, c("red", 5))
    cv.rect(19, 26, 28, 27, c("red", 2))
    cv.px(19, 28, c("kuro", 1))
    cv.px(28, 28, c("kuro", 1))
    return cv


# ==============================================================================
# 9. mo2k-c12-airport-guide-bot (1x2 = 16x32, Class C)
# Cute futuristic white-and-cyan Incheon-style autonomous airport guide robot
# with smiling digital eyes and chest touchscreen
# ==============================================================================
def gen_airport_guide_bot() -> Canvas:
    cv = Canvas(16, 32)
    sh = c("asphalt", 1)

    # Elliptical ground contact shadow
    cv.ellipse_fill(3, 28, 13, 30, sh)

    # Recessed dark wheeled mobility base (x=4..11, y=27..28)
    cv.rect(4, 27, 11, 28, c("kuro", 1))
    cv.hline(5, 10, 28, c("kuro", 0))

    # --- Top 360 LiDAR Sensor Crown (x=5..10, y=2..3) ---
    cv.hline(6, 9, 2, c("white", 6))
    cv.px(5, 3, c("coolwhite", 2))
    cv.px(10, 3, c("coolwhite", 1))
    cv.hline(6, 9, 3, c("glass", 6))
    cv.px(6, 3, c("white", 6))

    # --- Rounded Glossy White Head Dome (x=3..12, y=4..11) ---
    for y, (x0, x1) in enumerate([(4, 11), (3, 12), (3, 12), (3, 12), (3, 12), (3, 12), (3, 12), (4, 11)], start=4):
        for x in range(x0, x1 + 1):
            if x == x0:
                col = c("coolwhite", 2) if x0 == 3 else c("coolwhite", 3)
            elif x == x1:
                col = c("coolwhite", 0)
            elif x <= 6 and y <= 6:
                col = c("white", 6)
            elif x <= 8:
                col = c("white", 5)
            elif x <= 10:
                col = c("coolwhite", 4)
            else:
                col = c("coolwhite", 2)
            cv.px(x, y, col)
    cv.hline(5, 8, 4, c("white", 6))

    # Clean Curved Midnight Face Visor (x=4..11, y=6..10)
    cv.rect(4, 6, 11, 10, c("navy", 0))
    cv.hline(5, 9, 6, c("glass", 1))

    # Adorable Smiling Digital Cyan Eyes + Rosy Blush + Tiny Smile
    # Left arched eye (x=5..6, y=7..8)
    cv.px(5, 8, c("glass", 5))
    cv.px(5, 7, c("white", 6))
    cv.px(6, 7, c("glass", 6))
    # Right arched eye (x=9..10, y=7..8)
    cv.px(9, 7, c("glass", 6))
    cv.px(10, 7, c("white", 6))
    cv.px(10, 8, c("glass", 5))
    # Rosy cheeks & smiling mouth
    cv.px(4, 9, c("pink", 4))
    cv.px(11, 9, c("pink", 4))
    cv.hline(7, 8, 9, c("glass", 6))

    # --- Glowing Cyan LED Neck Collar (x=4..11, y=12) ---
    cv.hline(4, 11, 12, c("glass", 5))
    cv.hline(5, 8, 12, c("glass", 6))
    cv.px(4, 12, c("teal", 3))
    cv.px(11, 12, c("teal", 2))

    # --- Sculpted Hourglass Pearlescent White Torso (y=13..27) ---
    torso_spans = {
        13: (3, 12),
        14: (3, 12),
        15: (3, 12),
        16: (3, 12),
        17: (3, 12),
        18: (3, 12),
        19: (3, 12),
        20: (2, 13),
        21: (2, 13),
        22: (2, 13),
        23: (2, 13),
        24: (2, 13),
        25: (2, 13),
        26: (2, 13),
        27: (3, 12),
    }
    for y, (x0, x1) in torso_spans.items():
        w_row = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / w_row
            if x == x0:
                col = c("coolwhite", 2)
            elif x == x1:
                col = c("coolwhite", 0)
            elif t < 0.30:
                col = c("white", 6)
            elif t < 0.58:
                col = c("white", 5)
            elif t < 0.80:
                col = c("coolwhite", 4)
            else:
                col = c("coolwhite", 2)
            cv.px(x, y, col)

    # --- Chest Route-Guide Touchscreen (x=4..11, y=14..20) ---
    cv.rect(4, 14, 11, 20, c("navy", 0))
    cv.rect(5, 15, 10, 19, c("blue", 2))
    cv.hline(5, 10, 15, c("glass", 5))
    cv.hline(6, 9, 17, c("white", 6))
    cv.px(8, 16, c("white", 6))
    cv.px(8, 18, c("white", 6))
    cv.rect(5, 18, 6, 19, c("yellow", 4))

    for sx in (4, 7, 11):
        cv.px(sx, 23, c("steel", 2))
    cv.hline(3, 12, 25, c("glass", 5))
    cv.hline(4, 8, 25, c("glass", 6))
    cv.hline(3, 12, 27, c("coolwhite", 1))
    return cv


# ==============================================================================
# 10. mo2k-c12-retract-belt-q (3x2 = 48x32, Class C)
# Trio of sleek brushed-chrome airport queue stanchions linked by taut navy
# retractable fabric barrier belts
# ==============================================================================
def gen_retract_belt_q() -> Canvas:
    cv = Canvas(48, 32)
    sh = c("asphalt", 1)
    belt_sh = c("pavement", 1)

    stanchion_xs = (7, 24, 41)

    # 1. Ground contact shadows: elliptical dome shadows + floor drop-shadow of taut belts
    for cx in stanchion_xs:
        cv.ellipse_fill(cx - 4, 25, cx + 6, 29, sh)
    cv.hline(12, 20, 27, belt_sh)
    cv.hline(29, 37, 27, belt_sh)

    # 2. Heavy Weighted 3/4 Elliptical Chrome Dome Bases (11x5 px each, y=23..27)
    for cx in stanchion_xs:
        cv.ellipse_fill(cx - 5, 23, cx + 5, 27, c("steel", 0))
        cv.ellipse_fill(cx - 4, 23, cx + 4, 26, c("steel", 3))
        cv.hline(cx - 3, cx + 1, 23, c("steel", 5))
        cv.hline(cx - 4, cx + 0, 24, c("white", 6))
        cv.hline(cx + 1, cx + 3, 24, c("steel", 4))
        cv.hline(cx - 3, cx + 3, 25, c("steel", 4))
        cv.px(cx - 3, 25, c("steel", 6))
        cv.px(cx + 3, 25, c("steel", 2))
        cv.hline(cx - 3, cx + 3, 26, c("steel", 2))
        cv.rect(cx - 2, 22, cx + 1, 24, c("steel", 2))
        cv.px(cx - 1, 23, c("white", 6))
        cv.px(cx, 23, c("steel", 5))

    # 3. Two Taut Royal-Navy Retractable Fabric Barrier Belts (y=7..10, 4px tall emerging cleanly from cassettes!)
    for bx0, bx1 in ((10, 20), (27, 37)):
        cv.hline(bx0, bx1, 7, c("navy", 1))
        cv.hline(bx0 + 1, bx1 - 1, 7, c("navy", 4))
        cv.hline(bx0, bx1, 8, c("navy", 3))
        for x in range(bx0, bx1 + 1):
            cv.px(x, 9, c("yellow", 4) if (x % 3 != 0) else c("cream", 5))
        cv.hline(bx0, bx1, 10, c("navy", 0))
        # Black polymer locking belt-end clips slotting into cassette receivers
        for ex in (bx0, bx1):
            cv.vline(ex, 7, 10, c("kuro", 1))
            cv.px(ex, 8, c("steel", 4))

    # 4. Cylindrical Brushed-Chrome Posts & Full-Height 4-Way Cassette Heads (y=4..11)
    for cx in stanchion_xs:
        # 4px cylindrical chrome post (x=cx-2..cx+1, y=12..23)
        for y in range(12, 24):
            cv.px(cx - 2, y, c("steel", 2))
            cv.px(cx - 1, y, c("white", 6))
            cv.px(cx, y, c("steel", 4))
            cv.px(cx + 1, y, c("steel", 1))

        # 4-Way Retractable Belt Cassette Cylinder (x=cx-3..cx+2, y=5..11 — taller than 4px belt!)
        cv.rect(cx - 3, 5, cx + 2, 11, c("kuro", 1))
        cv.vline(cx - 3, 6, 10, c("kuro", 2))
        cv.vline(cx - 1, 6, 10, c("steel", 5))  # front receiver chrome spline
        cv.vline(cx, 6, 10, c("kuro", 2))
        cv.vline(cx + 2, 6, 10, c("kuro", 0))
        cv.hline(cx - 2, cx + 1, 11, c("kuro", 0))

        # 3px Rounded 3/4 Elliptical Chrome Top Cap (y=4..6)
        cv.hline(cx - 2, cx + 1, 4, c("steel", 4))
        cv.hline(cx - 2, cx, 4, c("white", 6))
        cv.hline(cx - 3, cx + 2, 5, c("steel", 5))
        cv.px(cx - 2, 5, c("white", 6))
        cv.px(cx + 2, 5, c("steel", 2))
        cv.hline(cx - 2, cx + 1, 6, c("steel", 2))

    return cv


SPRITES: list[tuple[str, str, str, callable]] = [
    ("mo2k-c12-dutyfree-liquor", "3x3 (48x48)", "Class A", gen_dutyfree_liquor),
    ("mo2k-c12-currency-exch-ap", "3x3 (48x48)", "Class B", gen_currency_exch_ap),
    ("mo2k-c12-customs-desk-ap", "3x2 (48x32)", "Class A", gen_customs_desk_ap),
    ("mo2k-c12-lounge-pod-chair", "2x2 (32x32)", "Class A", gen_lounge_pod_chair),
    ("mo2k-c12-atc-radar-desk", "4x2 (64x32)", "Class B", gen_atc_radar_desk),
    ("mo2k-c12-windsock-runway", "2x3 (32x48)", "Class C", gen_windsock_runway),
    ("mo2k-c12-baggage-wrap-st", "2x2 (32x32)", "Class A", gen_baggage_wrap_st),
    ("mo2k-c12-baggage-sizer", "2x2 (32x32)", "Class C", gen_baggage_sizer),
    ("mo2k-c12-airport-guide-bot", "1x2 (16x32)", "Class C", gen_airport_guide_bot),
    ("mo2k-c12-retract-belt-q", "3x2 (48x32)", "Class C", gen_retract_belt_q),
]


def render_preview_4x(rendered: list[tuple[str, str, str, Image.Image]], out_path: Path) -> None:
    cols = 5
    rows = 2
    cell_w = 292
    cell_h = 260
    pad = 16
    header_h = 42
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c12_b06 (Airport Duty-Free / Lounge / Customs / ATC) - 4x Nearest QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, dim_label, fclass, im) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        x0 = pad + col_i * cell_w
        y0 = header_h + pad + row_i * cell_h

        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(42, 44, 58, 255), outline=(72, 74, 92, 255))

        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        stage_cx = x0 + cell_w // 2
        stage_cy = y0 + 112
        sx = stage_cx - up.width // 2
        sy = stage_cy - up.height // 2

        for cy in range(0, up.height, 16):
            for cx in range(0, up.width, 16):
                chk = (54, 56, 72, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (48, 50, 64, 255)
                draw.rectangle([sx + cx, sy + cy, sx + cx + 15, sy + cy + 15], fill=chk)

        sheet.alpha_composite(up, (sx, sy))
        sheet.alpha_composite(im, (x0 + cell_w - im.width - 14, y0 + 12))

        label1 = sid.replace("mo2k-c12-", "")
        label2 = f"{dim_label}  [{fclass}]"
        draw.text((x0 + 12, y0 + cell_h - 42), label1, fill=(252, 250, 244, 255), font=font)
        draw.text((x0 + 12, y0 + cell_h - 26), label2, fill=(164, 220, 192, 255), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, dim_label, fclass, fn in SPRITES:
        cv = fn()
        out_png = PIECES_DIR / f"{sid}.png"
        cv.save(out_png)
        rendered.append((sid, dim_label, fclass, cv.im))
        print(f"Saved {out_png.name} ({cv.w}x{cv.h})")

    render_preview_4x(rendered, PREVIEW_PATH)
    print(f"Saved 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
