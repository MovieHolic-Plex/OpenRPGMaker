#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2,000 — Batch c03_b05.

Produces 10 3/4 top-down sprites (서재 책장·도서·학업·취미 10종) locked 100% to fable-city.json:
  1. mo2k-c03-bookcase-wall-lg    (4x3 = 64x48, Class A)
  2. mo2k-c03-bookcase-low-oak    (3x2 = 48x32, Class A)
  3. mo2k-c03-bookcase-rotating   (1x3 = 16x48, Class A)
  4. mo2k-c03-book-cart-rolling   (2x2 = 32x32, Class C)
  5. mo2k-c03-pegboard-desk-wall  (2x2 = 32x32, Class B)
  6. mo2k-c03-corkboard-pins      (2x1 = 32x16, Class B)
  7. mo2k-c03-whiteboard-study    (2x2 = 32x32, Class B)
  8. mo2k-c03-books-stack-floor   (1x1 = 16x16, Class A)
  9. mo2k-c03-printer-desk-stand  (2x2 = 32x32, Class A)
 10. mo2k-c03-shredder-home       (1x1 = 16x16, Class A)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
TRANSPARENT = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_book_spine(
    cv: Canvas,
    x: int,
    w: int,
    y_bot: int,
    h: int,
    ramp: str,
    hi: int,
    lo: int,
    band_col: tuple[int, int, int, int] | None = None,
    label_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a crisp upright book spine sitting on y_bot (bottom pixel inclusive)."""
    y_top = y_bot - h + 1
    # Subtle top page/cover edge highlight on taller books
    for dx in range(w):
        col = C(ramp, hi) if dx == 0 else (C(ramp, max(0, hi - 1)) if dx < w - 1 or w == 1 else C(ramp, lo))
        if w == 1:
            col = C(ramp, hi)
        cv.vline(x + dx, y_top, y_bot, col)
    # Top edge slightly brighter or page hint
    cv.set(x, y_top, C(ramp, min(len(RAMPS[ramp]) - 1, hi + 1)))
    if band_col is not None and h >= 5:
        for dx in range(max(1, w - (1 if w >= 3 else 0))):
            cv.set(x + dx, y_top + 1, band_col)
            if h >= 7:
                cv.set(x + dx, y_bot - 1, band_col)
    if label_col is not None and h >= 6:
        cv.set(x + (1 if w >= 3 else 0), y_top + 3, label_col)


# ---------------------------------------------------------------------------
# 1. mo2k-c03-bookcase-wall-lg (4x3 = 64x48, Class A)
# ---------------------------------------------------------------------------
def make_bookcase_wall_lg() -> Path:
    cv = Canvas(4, 3)  # 64x48

    # Contact shadow on floor (bottom + right base)
    cv.hline(2, 63, 47, C("ink", 0))
    cv.vline(63, 44, 47, C("ink", 0))

    # Main walnut carcass (x=1..62, y=1..46) — strictly vertical outer edges
    cv.rect(1, 1, 62, 46, C("darkwood", 2))
    cv.vline(1, 1, 46, C("darkwood", 0))
    cv.vline(62, 1, 46, C("darkwood", 0))
    cv.hline(1, 62, 1, C("darkwood", 0))
    cv.hline(1, 62, 46, C("darkwood", 0))

    # 6px horizontal Class A top plane (y=1..6)
    cv.hline(2, 61, 2, C("darkwood", 5))
    cv.rect(2, 3, 61, 5, C("darkwood", 4))
    # Walnut grain streaks across the 6px horizontal top
    for gx, gy, gc in [
        (4, 3, C("wood", 4)), (11, 3, C("darkwood", 5)), (24, 4, C("wood", 4)),
        (37, 3, C("darkwood", 5)), (48, 4, C("darkwood", 3)), (16, 5, C("darkwood", 5)),
        (30, 5, C("wood", 4)), (53, 3, C("darkwood", 3)),
    ]:
        cv.hline(gx, min(60, gx + 6), gy, gc)
    # Crisp 1px front lip highlight (y=6) + 1px deep eave shadow (y=7)
    cv.hline(2, 48, 6, C("wood", 5))
    cv.hline(49, 61, 6, C("wood", 4))
    cv.hline(2, 61, 7, C("darkwood", 1))

    # Crown fascia (y=8)
    cv.hline(2, 61, 8, C("darkwood", 3))
    for bx0, bx1 in [(4, 14), (19, 29), (34, 44), (49, 59)]:
        cv.hline(bx0, bx1, 8, C("darkwood", 4))

    # Vertical frame stiles (4 library bays: 3..15, 18..30, 33..45, 48..60)
    cv.vline(2, 7, 45, C("darkwood", 4))
    cv.vline(61, 7, 45, C("darkwood", 2))
    for sx in (16, 31, 46):
        cv.vline(sx, 8, 42, C("darkwood", 4))
        cv.vline(sx + 1, 8, 42, C("darkwood", 2))

    # Shelf cavities (dark interior walnut recess)
    bays = [(3, 15), (18, 30), (33, 45), (48, 60)]
    tiers = [(10, 19), (22, 31), (34, 42)]
    for bx0, bx1 in bays:
        for ty0, ty1 in tiers:
            cv.rect(bx0, ty0, bx1, ty1, C("darkwood", 0))
            cv.hline(bx0, bx1, ty0 + 1, C("darkwood", 1))
            cv.vline(bx1, ty0, ty1, C("darkwood", 1))

    # Horizontal shelf planks (y=20..21, y=32..33)
    for sy in (20, 32):
        cv.hline(2, 61, sy, C("wood", 4))
        cv.hline(2, 30, sy, C("wood", 5))
        cv.hline(2, 61, sy + 1, C("darkwood", 1))

    # Base plinth & recessed panels (y=43..45)
    cv.hline(2, 61, 43, C("wood", 4))
    cv.hline(2, 61, 44, C("darkwood", 3))
    cv.hline(2, 61, 45, C("darkwood", 2))
    for bx0, bx1 in [(4, 14), (19, 29), (34, 44), (49, 59)]:
        cv.hline(bx0, bx1, 44, C("darkwood", 1))
        cv.hline(bx0, bx1, 45, C("darkwood", 3))

    # --- Populate all 12 compartments with rich encyclopedia sets & color-sorted books ---
    gold = C("yellow", 4)
    cream_lbl = C("cream", 5)

    # Bay 1 Tier 1 (x=3..15, y_bot=19): 5-vol Crimson Encyclopedia Set + tall cream/navy books
    for i in range(5):
        draw_book_spine(cv, 3 + i * 2, 2, 19, 8, "maple", 4, 2, band_col=gold, label_col=cream_lbl)
    draw_book_spine(cv, 13, 1, 19, 9, "cream", 5, 3)
    draw_book_spine(cv, 14, 2, 19, 7, "navy", 3, 1, band_col=gold)

    # Bay 2 Tier 1 (x=18..30, y_bot=19): Teal/Blue hardcovers + tiny brass globe ornament
    b2t1 = [
        (18, 2, 8, "navy", 3, 1, gold),
        (20, 2, 9, "blue", 4, 2, cream_lbl),
        (22, 1, 7, "glass", 5, 3, None),
        (23, 2, 8, "teal", 4, 2, gold),
    ]
    for x, w, h, r, hi, lo, bc in b2t1:
        draw_book_spine(cv, x, w, 19, h, r, hi, lo, band_col=bc)
    # Mini brass globe on right of Bay 2 Tier 1 (x=26..29, y=14..19)
    cv.hline(26, 29, 19, C("yellow", 3))
    cv.set(27, 18, C("yellow", 4))
    cv.rect(26, 15, 28, 17, C("teal", 4))
    cv.set(26, 15, C("teal", 5))
    cv.set(27, 16, C("foliage", 5))
    cv.set(29, 16, C("yellow", 3))
    cv.set(28, 14, C("yellow", 4))

    # Bay 3 Tier 1 (x=33..45, y_bot=19): Forest-green leather classics + ochre/amber volumes
    for i in range(4):
        draw_book_spine(cv, 33 + i * 2, 2, 19, 8, "foliage", 4, 2, band_col=gold)
    draw_book_spine(cv, 41, 2, 19, 7, "straw", 4, 2, band_col=C("wood", 1))
    draw_book_spine(cv, 43, 1, 19, 9, "cream", 6, 4)
    draw_book_spine(cv, 44, 2, 19, 8, "orange", 4, 2, band_col=cream_lbl)

    # Bay 4 Tier 1 (x=48..60, y_bot=19): Warm terracotta, brick, kinari & red volumes
    b4t1 = [
        (48, 2, 8, "brick", 5, 3, cream_lbl),
        (50, 2, 9, "red", 3, 1, gold),
        (52, 2, 7, "kinari", 4, 2, None),
        (54, 2, 8, "orange", 4, 2, gold),
        (56, 2, 8, "maple", 4, 2, cream_lbl),
        (58, 1, 7, "yellow", 4, 2, None),
        (59, 2, 9, "wood", 5, 3, gold),
    ]
    for x, w, h, r, hi, lo, bc in b4t1:
        draw_book_spine(cv, x, w, 19, h, r, hi, lo, band_col=bc)

    # Bay 1 Tier 2 (x=3..15, y_bot=31): Warm ochre/red/terracotta sorted books + leaning book
    b1t2 = [
        (3, 2, 9, "orange", 4, 2, cream_lbl),
        (5, 2, 8, "yellow", 4, 2, C("red", 2)),
        (7, 1, 8, "cream", 5, 3, None),
        (8, 2, 9, "red", 4, 2, gold),
        (10, 2, 7, "brick", 4, 2, None),
    ]
    for x, w, h, r, hi, lo, bc in b1t2:
        draw_book_spine(cv, x, w, 31, h, r, hi, lo, band_col=bc)
    # Leaning book at x=12..15
    for dy in range(7):
        lx = 12 + (dy // 3)
        cv.set(lx, 25 + dy, C("teal", 4))
        cv.set(min(15, lx + 1), 25 + dy, C("teal", 2))

    # Bay 2 Tier 2 (x=18..30, y_bot=31): 6-vol Royal Navy Encyclopedia Set + cream tome
    for i in range(6):
        draw_book_spine(cv, 18 + i * 2, 2, 31, 8, "navy", 4, 2, band_col=gold, label_col=C("white", 5))
    draw_book_spine(cv, 30, 1, 31, 9, "cream", 5, 3)

    # Bay 3 Tier 2 (x=33..45, y_bot=31): Upright tomes + horizontal stacked art books
    draw_book_spine(cv, 33, 2, 31, 9, "maple", 4, 2, band_col=gold)
    draw_book_spine(cv, 35, 2, 31, 8, "midori", 5, 3, band_col=cream_lbl)
    # Horizontal 3-book stack at x=38..45, y=26..31
    cv.hline(38, 45, 31, C("navy", 2))
    cv.hline(38, 44, 30, C("cream", 5))
    cv.hline(38, 45, 29, C("red", 3))
    cv.hline(39, 44, 28, C("cream", 6))
    cv.hline(39, 44, 27, C("teal", 4))

    # Bay 4 Tier 2 (x=48..60, y_bot=31): Cool slate/blue/green volumes
    b4t2 = [
        (48, 2, 8, "blue", 4, 2, cream_lbl),
        (50, 2, 9, "navy", 3, 1, gold),
        (52, 1, 7, "white", 5, 3, None),
        (53, 2, 8, "teal", 4, 2, gold),
        (55, 2, 9, "midori", 5, 3, cream_lbl),
        (57, 2, 7, "foliage", 4, 2, None),
        (59, 2, 8, "kawara", 4, 2, gold),
    ]
    for x, w, h, r, hi, lo, bc in b4t2:
        draw_book_spine(cv, x, w, 31, h, r, hi, lo, band_col=bc)

    # Tier 3 heavy lower folios (y_bot=42)
    t3_specs = [
        # Bay 1
        (3, 2, 8, "wood", 5, 3, gold), (5, 3, 8, "maple", 3, 1, gold),
        (8, 2, 7, "cream", 5, 3, C("navy", 2)), (10, 2, 8, "navy", 3, 1, gold),
        (12, 2, 8, "foliage", 3, 1, gold), (14, 2, 7, "brick", 4, 2, None),
        # Bay 2
        (18, 2, 8, "midori", 4, 2, cream_lbl), (20, 2, 7, "straw", 4, 2, None),
        (22, 3, 8, "red", 3, 1, gold), (25, 2, 8, "cream", 5, 3, C("red", 3)),
        (27, 2, 7, "blue", 3, 1, gold), (29, 2, 8, "kawara", 4, 2, None),
        # Bay 3
        (33, 3, 8, "navy", 3, 1, gold), (36, 2, 8, "navy", 3, 1, gold),
        (38, 2, 8, "navy", 3, 1, gold), (40, 2, 7, "yellow", 4, 2, C("wood", 1)),
        (42, 2, 8, "brick", 4, 2, cream_lbl), (44, 2, 7, "teal", 3, 1, None),
        # Bay 4
        (48, 2, 8, "cha", 5, 3, gold), (50, 2, 7, "cream", 5, 3, None),
        (52, 3, 8, "foliage", 3, 1, gold), (55, 2, 8, "maple", 4, 2, gold),
        (57, 2, 7, "blue", 4, 2, cream_lbl), (59, 2, 8, "darkwood", 5, 3, gold),
    ]
    for x, w, h, r, hi, lo, bc in t3_specs:
        draw_book_spine(cv, x, w, 42, h, r, hi, lo, band_col=bc)

    # --- Brass Rolling Rail (y=9) & Hooked Walnut Rolling Ladder (x=48..55) ---
    cv.hline(2, 61, 9, C("yellow", 3))
    cv.hline(3, 45, 9, C("yellow", 4))
    for bx in (2, 16, 31, 46, 61):
        cv.set(bx, 9, C("yellow", 1))
        cv.set(bx, 10, C("darkwood", 0))

    # Slim rolling library ladder hooked at x=49 and x=55
    for lx in (49, 55):
        # Brass roller bracket at rail (y=8..10)
        cv.set(lx, 8, C("yellow", 4))
        cv.set(lx, 9, C("yellow", 5))
        cv.set(lx, 10, C("yellow", 2))
        # Ladder rail (y=11..46) + 1px cast shadow to right
        cv.vline(lx, 11, 46, C("cedar", 5))
        cv.vline(lx + 1, 11, 45, C("darkwood", 0))
    for ry in (14, 19, 24, 29, 34, 39, 44):
        cv.hline(50, 54, ry, C("cedar", 5))
        cv.hline(50, 54, ry + 1, C("darkwood", 0))

    return cv.save("mo2k-c03-bookcase-wall-lg")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-bookcase-low-oak (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def make_bookcase_low_oak() -> Path:
    cv = Canvas(3, 2)  # 48x32

    # Floor contact shadow
    cv.hline(2, 46, 31, C("ink", 0))
    cv.vline(46, 28, 31, C("ink", 0))

    # Main low oak body (x=1..45, y=4..29) — strictly vertical outer edges
    cv.rect(1, 4, 45, 29, C("cedar", 4))
    cv.vline(1, 4, 30, C("wood", 0))
    cv.vline(45, 4, 30, C("wood", 0))
    cv.hline(1, 45, 4, C("wood", 1))
    cv.hline(1, 45, 29, C("wood", 0))

    # Short oak feet (y=30)
    cv.rect(2, 30, 5, 30, C("cedar", 3))
    cv.rect(41, 30, 44, 30, C("cedar", 2))
    cv.hline(6, 40, 30, C("ink", 0))

    # Deep 6px horizontal oak top plane (y=4..9)
    cv.rect(2, 5, 44, 8, C("cedar", 5))
    for gx, gy in [(3, 6), (14, 5), (15, 7), (30, 6), (38, 7)]:
        cv.hline(gx, min(43, gx + 4), gy, C("cedar", 4))
    cv.hline(2, 44, 9, C("cedar", 6))   # Crisp 1px bright front lip
    cv.hline(2, 44, 10, C("wood", 2))   # 1px eave shadow

    # Frame stiles & center divider (x=2, x=23, x=44)
    cv.vline(2, 10, 28, C("cedar", 5))
    cv.vline(23, 11, 27, C("cedar", 4))
    cv.vline(44, 10, 28, C("cedar", 3))

    # 3 horizontal shelf tiers: y=11..15 (plank 16), y=17..21 (plank 22), y=23..27 (base 28)
    for ty0, ty1 in [(11, 15), (17, 21), (23, 27)]:
        cv.rect(3, ty0, 22, ty1, C("darkwood", 0))
        cv.rect(24, ty0, 43, ty1, C("darkwood", 0))
        cv.hline(3, 22, ty0, C("darkwood", 1))
        cv.hline(24, 43, ty0, C("darkwood", 1))
    for py in (16, 22, 28):
        cv.hline(2, 44, py, C("cedar", 5))
        cv.set(44, py, C("cedar", 3))

    # Books in Tier 1 (y_bot=15)
    t1_books = [
        (3, 2, 5, "red", 4, 2), (5, 2, 4, "cream", 5, 3), (7, 2, 5, "navy", 4, 2),
        (9, 1, 5, "yellow", 4, 2), (10, 2, 4, "teal", 4, 2), (12, 2, 5, "blue", 4, 2),
        (14, 2, 5, "pink", 4, 2), (16, 2, 4, "foliage", 4, 2), (18, 2, 5, "orange", 4, 2),
        (20, 2, 4, "kinari", 5, 3),
        (24, 2, 5, "navy", 3, 1), (26, 2, 5, "blue", 4, 2), (28, 1, 4, "white", 6, 4),
        (29, 2, 5, "teal", 4, 2), (31, 2, 4, "midori", 5, 3),
    ]
    for x, w, h, r, hi, lo in t1_books:
        draw_book_spine(cv, x, w, 15, h, r, hi, lo)
    # Flat horizontal mini book stack on right of Tier 1 (x=35..42, y=13..15)
    cv.hline(35, 42, 15, C("brick", 4))
    cv.hline(36, 41, 14, C("cream", 6))
    cv.hline(36, 41, 13, C("yellow", 4))

    # Books in Tier 2 (y_bot=21)
    t2_books = [
        (3, 2, 5, "foliage", 4, 2), (5, 2, 5, "midori", 5, 3), (7, 2, 4, "straw", 4, 2),
        (9, 2, 5, "orange", 4, 2), (11, 1, 4, "cream", 6, 4), (12, 2, 5, "brick", 5, 3),
        (14, 2, 5, "maple", 4, 2), (16, 2, 4, "yellow", 4, 2),
        (24, 2, 5, "red", 4, 2), (26, 2, 4, "pink", 4, 2), (28, 2, 5, "cream", 5, 3),
        (30, 2, 5, "navy", 4, 2), (32, 2, 4, "blue", 4, 2), (34, 1, 5, "white", 5, 3),
        (35, 2, 5, "teal", 4, 2), (37, 2, 4, "orange", 4, 2), (39, 2, 5, "wood", 5, 3),
    ]
    for x, w, h, r, hi, lo in t2_books:
        draw_book_spine(cv, x, w, 21, h, r, hi, lo)
    # Leaning book in Tier 2 left bay (x=18..22, solid 2px thick spine)
    for dy in range(5):
        lx = 18 + (dy // 2)
        cv.set(lx, 17 + dy, C("blue", 4))
        cv.set(lx + 1, 17 + dy, C("blue", 3))
        if dy == 0:
            cv.set(lx + 1, 17, C("cream", 6))

    # Books & Woven Basket in Tier 3 (y_bot=27)
    t3_books = [
        (3, 2, 5, "navy", 3, 1), (5, 3, 5, "maple", 4, 2), (8, 2, 5, "cream", 5, 3),
        (10, 2, 5, "teal", 4, 2), (12, 2, 5, "wood", 5, 3), (14, 2, 4, "yellow", 4, 2),
        (16, 2, 5, "blue", 3, 1), (18, 2, 5, "foliage", 4, 2), (20, 2, 4, "brick", 4, 2),
        (24, 2, 5, "cha", 5, 3), (26, 2, 5, "navy", 4, 2), (28, 2, 5, "cream", 5, 3),
        (30, 2, 4, "red", 3, 1), (32, 1, 5, "yellow", 4, 2),
    ]
    for x, w, h, r, hi, lo in t3_books:
        draw_book_spine(cv, x, w, 27, h, r, hi, lo)
    # Woven rattan basket (x=34..42, y=23..27)
    for by in range(23, 28):
        for bx in range(34, 43):
            col = C("straw", 4) if (bx + by) % 2 == 0 else C("straw", 3)
            if bx == 42 or by == 27:
                col = C("straw", 2)
            cv.set(bx, by, col)
    cv.hline(37, 39, 24, C("wood", 1))  # Basket cutout grip

    # --- Top Surface Props (sitting cleanly on y=4..9 oak top, leaving wide bare oak spans!) ---
    # 1) Potted leafy plant (x=5..11, y=0..7)
    cv.hline(7, 11, 7, C("cedar", 3))  # Contact shadow on oak top
    cv.rect(7, 4, 10, 7, C("brick", 4))
    cv.vline(7, 4, 7, C("brick", 5))
    cv.vline(10, 4, 7, C("brick", 2))
    cv.hline(6, 11, 4, C("brick", 5))
    cv.set(11, 4, C("brick", 3))
    # Lush leaves cluster (y=0..3)
    for lx, ly, lc in [
        (7, 3, 3), (8, 3, 5), (9, 3, 4), (10, 3, 2), (5, 3, 4), (11, 3, 4),
        (6, 2, 5), (7, 2, 6), (8, 2, 4), (9, 2, 5), (10, 2, 3),
        (6, 1, 4), (7, 1, 5), (9, 1, 6), (10, 1, 4), (8, 0, 5),
    ]:
        cv.set(lx, ly, C("foliage", lc))

    # 2) Standing Light Vinyl Record Sleeve + Round Black LP Disc peeking right (x=18..30, y=0..7)
    cv.hline(19, 30, 8, C("cedar", 3))  # Contact shadow on oak top
    # Round 7x7 black vinyl LP disc half-pulled out to the right (x=24..30, y=1..7)
    for vy in range(1, 8):
        for vx in range(24, 31):
            if vx == 30 and vy in (1, 2, 6, 7):
                continue
            if vx == 29 and vy in (1, 7):
                continue
            cv.set(vx, vy, C("kuro", 1))
    # Vinyl groove diagonal sheen + bright center label
    cv.set(28, 2, C("kuro", 4)); cv.set(27, 3, C("kuro", 3))
    cv.set(28, 6, C("kuro", 3))
    cv.rect(26, 3, 27, 5, C("red", 4))
    cv.set(26, 4, C("yellow", 5))  # Spindle dot
    # Bright cream & teal square album jacket (x=18..25, y=0..7) — crisp contrast against black LP!
    cv.rect(18, 0, 25, 7, C("cream", 6))
    cv.box(18, 0, 25, 7, C("teal", 2))
    cv.vline(18, 0, 7, C("teal", 4))
    # Album cover graphic (teal wave + sunset circle)
    cv.rect(20, 2, 23, 3, C("orange", 4))
    cv.hline(21, 22, 2, C("yellow", 5))
    cv.hline(19, 24, 4, C("teal", 4))
    cv.hline(19, 24, 5, C("blue", 4))

    # 3) Retro Twin-Bell Alarm Clock (x=35..41, y=2..7)
    cv.hline(36, 42, 8, C("cedar", 3))  # Contact shadow on oak top
    # Twin brass bells
    cv.set(36, 2, C("yellow", 4)); cv.set(35, 3, C("yellow", 3))
    cv.set(40, 2, C("yellow", 4)); cv.set(41, 3, C("yellow", 2))
    cv.set(38, 2, C("steel", 5))  # Top hammer
    # Red clock body (x=35..41, y=3..7)
    cv.rect(35, 3, 41, 7, C("red", 3))
    cv.hline(36, 40, 3, C("red", 4))
    cv.set(35, 3, C("yellow", 4)); cv.set(41, 3, C("yellow", 3))
    cv.vline(41, 4, 6, C("red", 1))
    # White clock face (x=36..40, y=4..6)
    cv.rect(36, 4, 40, 6, C("white", 6))
    cv.set(38, 4, C("kuro", 1))
    cv.set(38, 5, C("kuro", 1))
    cv.set(39, 5, C("red", 3))
    # Tiny brass feet
    cv.set(36, 7, C("yellow", 3)); cv.set(40, 7, C("yellow", 2))

    return cv.save("mo2k-c03-bookcase-low-oak")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-bookcase-rotating (1x3 = 16x48, Class A)
# ---------------------------------------------------------------------------
def make_bookcase_rotating() -> Path:
    cv = Canvas(1, 3)  # 16x48

    # Floor contact shadow
    cv.hline(3, 14, 47, C("ink", 0))
    cv.set(14, 46, C("ink", 0))

    # Turntable swivel base (y=44..46)
    cv.hline(4, 11, 44, C("wood", 1))
    cv.hline(6, 9, 44, C("steel", 3))
    cv.hline(3, 12, 45, C("cedar", 5))
    cv.set(3, 45, C("wood", 1)); cv.set(12, 45, C("wood", 1))
    cv.hline(3, 12, 46, C("cedar", 3))
    cv.set(3, 46, C("wood", 0)); cv.set(12, 46, C("wood", 0))

    # Square rotating tower body (x=2..13, y=2..43) — strictly vertical sides!
    cv.rect(2, 2, 13, 43, C("cedar", 4))
    cv.vline(2, 2, 43, C("wood", 0))
    cv.vline(13, 2, 43, C("wood", 0))
    cv.hline(2, 13, 2, C("wood", 1))
    cv.hline(2, 13, 43, C("wood", 0))

    # 5px horizontal square top plane (y=2..6)
    cv.rect(3, 3, 12, 5, C("cedar", 5))
    cv.hline(4, 9, 4, C("cedar", 4))
    cv.set(7, 4, C("wood", 3))  # Center swivel dowel cap
    cv.hline(3, 12, 6, C("cedar", 6))  # Bright 1px front lip
    cv.hline(3, 12, 7, C("wood", 2))   # 1px eave shadow

    # 4 rotating shelf tiers: (8..15, shelf 16), (17..24, shelf 25), (26..33, shelf 34), (35..42, base 43)
    tier_palettes = [
        [("white", 6), ("pink", 4), ("blue", 4), ("yellow", 4), ("red", 4), ("teal", 4), ("orange", 4)],
        [("navy", 4), ("cream", 6), ("red", 3), ("green", 4), ("yellow", 5), ("blue", 3), ("pink", 3)],
        [("orange", 4), ("white", 6), ("teal", 4), ("maple", 4), ("cream", 5), ("foliage", 4), ("blue", 4)],
        [("blue", 4), ("yellow", 4), ("white", 5), ("red", 4), ("midori", 5), ("navy", 3), ("brick", 4)],
    ]
    side_covers = ["red", "navy", "teal", "orange"]

    tier_ranges = [(8, 15, 16), (17, 24, 25), (26, 33, 34), (35, 42, 43)]
    for idx, (y0, y1, sy) in enumerate(tier_ranges):
        # Shelf plate
        if sy < 43:
            cv.hline(3, 12, sy, C("cedar", 6))
            cv.set(11, sy, C("cedar", 4)); cv.set(12, sy, C("cedar", 3))
        else:
            cv.hline(3, 12, sy, C("cedar", 4))

        # Interior dark top recess (y0)
        cv.hline(3, 12, y0, C("darkwood", 0))

        # Front manga compartment (x=3..9): 7 slim manga/paperback spines
        pals = tier_palettes[idx]
        for bi, (r, lv) in enumerate(pals):
            bx = 3 + bi
            top_y = y0 + (1 if bi % 3 != 1 else 2)
            cv.vline(bx, top_y, y1, C(r, lv))
            # Tiny manga volume number / band dot near bottom & top
            cv.set(bx, y1 - 1, C("kuro", 2) if r in ("white", "cream", "yellow") else C("cream", 6))
            if (bi + idx) % 2 == 0:
                cv.set(bx, top_y + 1, C("red", 3) if r == "white" else C("yellow", 4))

        # Inner pinwheel wooden baffle divider at x=10
        cv.vline(10, y0, y1, C("cedar", 5))
        cv.set(10, y0, C("cedar", 3))

        # Right 90-degree perpendicular slot (x=11..12): sideways books showing cream page blocks!
        sc = side_covers[idx]
        cv.vline(11, y0 + 1, y1, C("cream", 5))
        cv.vline(12, y0 + 1, y1, C("cream", 3))
        # Colored book covers bounding the sideways books
        cv.hline(11, 12, y0 + 1, C(sc, 3))
        cv.hline(11, 12, y0 + 4, C("navy" if sc != "navy" else "maple", 3))
        cv.hline(11, 12, y1, C(sc, 2))

    return cv.save("mo2k-c03-bookcase-rotating")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-book-cart-rolling (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def make_book_cart_rolling() -> Path:
    cv = Canvas(2, 2)  # 32x32

    # --- 4 Swivel Casters with 3/4 front/back depth offset ---
    # Rear casters (higher & darker: y=26..28 at x=6..7 and x=24..25)
    for rx in (6, 24):
        cv.hline(rx, rx + 2, 29, C("ink", 0))
        cv.set(rx, 26, C("steel", 2)); cv.set(rx + 1, 26, C("steel", 1))
        cv.rect(rx, 27, rx + 1, 28, C("kuro", 1))
        cv.set(rx, 27, C("kuro", 2))

    # Front casters (lower & brighter: y=28..30 at x=3..5 and x=26..28)
    for fx in (3, 26):
        cv.hline(fx, fx + 3, 31, C("ink", 0))
        cv.set(fx + 1, 28, C("steel", 5))
        cv.rect(fx, 29, fx + 2, 30, C("kuro", 2))
        cv.set(fx, 29, C("kuro", 4))
        cv.set(fx + 1, 29, C("steel", 5))

    # --- Pastel-Sage Tubular Side Frames (midori ramp) ---
    # Back vertical uprights (x=5 and x=25, y=3..25)
    for bx in (5, 25):
        cv.vline(bx, 3, 25, C("midori", 3))
        cv.vline(bx + 1, 4, 25, C("midori", 1))

    # Upper & lower back horizontal tie bars
    cv.hline(6, 24, 6, C("midori", 3))
    cv.hline(6, 24, 17, C("midori", 3))

    # --- Upper Book Trough Contents (x=6..25, y=4..13) ---
    # Dark trough interior floor/back
    cv.rect(6, 7, 25, 13, C("midori", 1))
    # Upright thick binders & textbooks (x=6..19) showing 3/4 top page blocks (y=5..6) + spines (y=7..13)
    upper_books = [
        (6, 3, "navy", 4, 2),
        (9, 2, "red", 4, 2),
        (11, 3, "yellow", 4, 2),
        (14, 2, "teal", 4, 2),
        (16, 3, "brick", 5, 3),
    ]
    for bx, bw, r, hi, lo in upper_books:
        # 3/4 top edge of binder/book (2px deep page block framed by cover)
        cv.hline(bx, bx + bw - 1, 5, C(r, lo))
        cv.hline(bx, bx + bw - 1, 6, C("cream", 6))
        cv.set(bx, 6, C(r, hi))
        # Front spine (y=7..12)
        draw_book_spine(cv, bx, bw, 12, 6, r, hi, lo, label_col=C("white", 6))
        # Binder finger-hole dot on 3px binders
        if bw == 3:
            cv.set(bx + 1, 11, C("kuro", 1))

    # Tilted leaning textbooks on right of upper shelf (x=19..24, y=6..12)
    for dy in range(7):
        sh = dy // 2
        cv.set(19 + sh, 6 + dy, C("blue", 4))
        cv.set(20 + sh, 6 + dy, C("blue", 2))
        cv.set(21 + sh, 6 + dy, C("pink", 4))
        if 22 + sh <= 25:
            cv.set(22 + sh, 6 + dy, C("cream", 5) if dy < 2 else C("pink", 3))

    # Upper pastel-sage metal tray front lip (y=13..15)
    cv.hline(4, 27, 13, C("midori", 7))
    cv.hline(4, 27, 14, C("midori", 5))
    cv.hline(4, 27, 15, C("midori", 2))

    # Note: y=16 is left open in the middle (transparent air gap!) to highlight open Class C trolley!

    # --- Lower Book Trough Contents (x=6..25, y=17..23) ---
    cv.rect(6, 18, 25, 22, C("midori", 1))
    lower_books = [
        (6, 2, "foliage", 4, 2),
        (8, 3, "navy", 3, 1),
        (11, 2, "cream", 5, 3),
        (13, 3, "maple", 4, 2),
        (16, 2, "teal", 4, 2),
    ]
    for bx, bw, r, hi, lo in lower_books:
        cv.hline(bx, bx + bw - 1, 17, C("cream", 5))
        cv.set(bx, 17, C(r, hi))
        draw_book_spine(cv, bx, bw, 22, 5, r, hi, lo, band_col=C("yellow", 4))

    # Horizontal stack of spiral notebooks on right of lower shelf (x=19..24, y=18..22)
    cv.rect(19, 18, 24, 19, C("blue", 4))
    for sx in (19, 21, 23):
        cv.set(sx, 18, C("steel", 6))  # Spiral rings
    cv.hline(19, 24, 20, C("white", 6))
    cv.hline(19, 24, 21, C("orange", 4))
    cv.hline(19, 24, 22, C("cream", 5))

    # Lower pastel-sage metal tray front lip (y=23..25)
    cv.hline(4, 27, 23, C("midori", 7))
    cv.hline(4, 27, 24, C("midori", 5))
    cv.hline(4, 27, 25, C("midori", 1))

    # --- Front Tubular Uprights & Curved Top Push-Handles (3/4 depth) ---
    # Left handle loop & front upright (x=2..5)
    cv.vline(2, 4, 27, C("midori", 1))
    cv.vline(3, 4, 27, C("midori", 6))
    cv.vline(4, 5, 27, C("midori", 4))
    cv.hline(3, 5, 2, C("midori", 1))
    cv.hline(3, 5, 3, C("midori", 7))
    cv.set(2, 3, C("midori", 1)); cv.set(6, 3, C("midori", 1))
    cv.hline(3, 6, 26, C("midori", 4))
    cv.hline(3, 6, 27, C("midori", 1))

    # Right handle loop & front upright (x=26..29)
    cv.vline(27, 5, 27, C("midori", 5))
    cv.vline(28, 4, 27, C("midori", 4))
    cv.vline(29, 4, 27, C("midori", 1))
    cv.hline(25, 28, 2, C("midori", 1))
    cv.hline(25, 28, 3, C("midori", 6))
    cv.set(29, 3, C("midori", 1))
    cv.hline(25, 28, 26, C("midori", 4))
    cv.hline(25, 28, 27, C("midori", 1))

    return cv.save("mo2k-c03-book-cart-rolling")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-pegboard-desk-wall (2x2 = 32x32, Class B)
# ---------------------------------------------------------------------------
def make_pegboard_desk_wall() -> Path:
    cv = Canvas(2, 2)  # 32x32

    # Crisp 1-2px bottom-right wall drop shadow (SLIM Class B wall-mounted board!)
    cv.vline(29, 4, 28, C("pavement", 1))
    cv.hline(4, 28, 29, C("pavement", 1))
    cv.set(28, 28, C("pavement", 1))

    # Rounded-corner matte-white pegboard body (x=2..28, y=2..28)
    cv.rect(3, 3, 27, 27, C("white", 5))
    # Gentle lower-right shading across white face
    for y in range(16, 28):
        for x in range(16, 28):
            cv.set(x, y, C("white", 4))

    # Slim 1px border + 1px inner top/left bevel highlight (NEVER a 5px roof!)
    cv.hline(3, 27, 2, C("coolwhite", 1))
    cv.vline(2, 3, 27, C("coolwhite", 1))
    cv.hline(3, 27, 28, C("coolwhite", 0))
    cv.vline(28, 3, 27, C("coolwhite", 0))
    cv.hline(3, 27, 3, C("white", 6))
    cv.vline(3, 3, 27, C("white", 6))

    # IKEA SKÅDIS staggered vertical 2px slot grid
    for row_i, hy in enumerate(range(5, 26, 4)):
        xs = range(5, 26, 4) if row_i % 2 == 0 else range(7, 25, 4)
        for hx in xs:
            cv.set(hx, hy, C("coolwhite", 2))
            if hy + 1 <= 26:
                cv.set(hx, hy + 1, C("coolwhite", 3))

    sh = C("coolwhite", 1)  # Cast shadow onto white board

    # 1) Over-ear Studio Headphones (top-left: x=4..12, y=5..14)
    cv.set(8, 6, C("steel", 3))  # Center mounting peg
    # Cast shadow
    cv.vline(7, 11, 14, sh); cv.vline(13, 11, 14, sh)
    # Headband arch
    cv.hline(6, 10, 5, C("kuro", 2))
    cv.set(5, 6, C("kuro", 2)); cv.set(11, 6, C("kuro", 2))
    cv.vline(4, 7, 9, C("kuro", 3)); cv.vline(12, 7, 9, C("kuro", 1))
    cv.hline(6, 10, 6, C("kuro", 4))
    # Earcups (x=4..6 and x=10..12, y=10..13)
    cv.rect(4, 10, 6, 13, C("navy", 3))
    cv.vline(4, 10, 13, C("navy", 4))
    cv.vline(6, 10, 13, C("kuro", 1))
    cv.rect(10, 10, 12, 13, C("navy", 3))
    cv.vline(10, 10, 13, C("kuro", 1))
    cv.vline(12, 10, 13, C("navy", 2))

    # 2) Clipped Sticky Notes (top-center: x=14..20, y=4..12)
    cv.rect(14, 5, 18, 9, C("yellow", 5))
    cv.hline(14, 18, 5, C("yellow", 4))
    cv.set(16, 4, C("steel", 3))  # Peg clip
    cv.hline(15, 17, 7, C("orange", 3))
    cv.vline(19, 6, 9, sh)
    # Overlapping pink note
    cv.rect(16, 8, 20, 12, C("pink", 5))
    cv.hline(16, 20, 8, C("pink", 4))
    cv.hline(17, 19, 10, C("pink", 2))
    cv.hline(17, 21, 13, sh); cv.vline(21, 9, 13, sh)

    # 3) Craft Scissors on Peg (top-right: x=22..26, y=5..13)
    cv.set(24, 6, C("steel", 2))
    # Orange handle loops
    cv.box(22, 5, 23, 7, C("orange", 3))
    cv.set(22, 5, C("orange", 4))
    cv.box(25, 5, 26, 7, C("orange", 3))
    cv.set(27, 6, sh); cv.set(27, 7, sh)
    # Pivot & steel blades
    cv.hline(23, 25, 8, C("steel", 3))
    cv.set(24, 8, C("kuro", 2))
    cv.vline(23, 9, 11, C("steel", 6))
    cv.vline(24, 9, 13, C("steel", 4))
    cv.vline(25, 9, 12, sh)

    # 4) Mini Hanging Container + Plant (bottom-left: x=5..11, y=16..26)
    # Trailing plant foliage (y=16..20)
    for lx, ly, lc in [
        (6, 20, 3), (7, 20, 5), (8, 20, 4), (9, 20, 5), (10, 20, 3),
        (5, 19, 5), (6, 19, 6), (8, 19, 4), (9, 19, 6), (11, 19, 4),
        (6, 18, 4), (7, 18, 5), (8, 18, 6), (10, 18, 4),
        (7, 17, 5), (9, 17, 5),
    ]:
        cv.set(lx, ly, C("foliage", lc))
    # Hanging matte cup (x=6..10, y=21..26)
    cv.rect(6, 21, 10, 26, C("cream", 5))
    cv.hline(6, 10, 21, C("cream", 6))
    cv.vline(6, 21, 26, C("cream", 6))
    cv.vline(10, 21, 26, C("cream", 3))
    cv.hline(6, 10, 26, C("cream", 2))
    cv.vline(11, 22, 26, sh); cv.hline(7, 11, 27, sh)

    # 5) Wireless Gamepad Controller on Twin Peg Hooks (bottom-right: x=14..26, y=17..25)
    # Shadow
    cv.hline(15, 17, 25, sh); cv.hline(24, 26, 25, sh); cv.vline(27, 19, 24, sh)
    # Main controller body (x=15..25, y=17..21) + grips (x=14..16 & x=24..26, y=21..24)
    cv.rect(16, 17, 24, 21, C("kuro", 3))
    cv.hline(16, 24, 17, C("kuro", 1))
    cv.hline(17, 23, 18, C("kuro", 4))
    # Shoulder triggers
    cv.hline(16, 17, 16, C("steel", 3))
    cv.hline(23, 24, 16, C("steel", 3))
    # Left & right ergonomic grips
    cv.rect(14, 19, 16, 24, C("kuro", 3))
    cv.vline(14, 19, 24, C("kuro", 1))
    cv.set(15, 24, C("kuro", 1)); cv.set(16, 24, C("kuro", 1))
    cv.rect(24, 19, 26, 24, C("kuro", 2))
    cv.vline(26, 19, 24, C("kuro", 1))
    cv.set(24, 24, C("kuro", 1)); cv.set(25, 24, C("kuro", 1))
    # Center arch cutout
    cv.hline(18, 22, 22, C("kuro", 1))
    # D-pad, sticks, touchpad & ABXY micro-dots
    cv.rect(19, 18, 21, 19, C("kuro", 2))  # Touchpad
    cv.set(16, 19, C("steel", 5)); cv.set(17, 19, C("steel", 5)); cv.set(16, 20, C("steel", 4))  # D-pad
    cv.set(18, 21, C("kuro", 1)); cv.set(22, 21, C("kuro", 1))  # Twin sticks
    cv.set(23, 18, C("yellow", 4))
    cv.set(22, 19, C("blue", 4))
    cv.set(24, 19, C("red", 4))
    cv.set(23, 20, C("green", 4))
    # J-hooks holding controller
    cv.set(18, 23, C("steel", 5)); cv.set(22, 23, C("steel", 5))

    return cv.save("mo2k-c03-pegboard-desk-wall")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-corkboard-pins (2x1 = 32x16, Class B)
# ---------------------------------------------------------------------------
def make_corkboard_pins() -> Path:
    cv = Canvas(2, 1)  # 32x16

    # 1px bottom-right wall drop shadow (SLIM Class B wall-mounted board!)
    cv.vline(30, 2, 14, C("pavement", 0))
    cv.hline(2, 30, 14, C("pavement", 0))

    # Slim 2px warm oak frame (x=1..29, y=1..13) — NO thick 5px roof!
    cv.box(1, 1, 29, 13, C("wood", 1))
    cv.hline(2, 28, 2, C("cedar", 5))
    cv.vline(2, 2, 12, C("cedar", 5))
    cv.set(2, 2, C("cedar", 6))
    cv.hline(2, 28, 12, C("cedar", 3))
    cv.vline(28, 2, 12, C("cedar", 3))

    # Textured warm cork surface (x=3..27, y=3..11)
    for y in range(3, 12):
        for x in range(3, 28):
            col = C("cedar", 3) if (x * 3 + y * 5) % 4 != 0 else C("floorwood", 3)
            if (x + y * 2) % 7 == 0:
                col = C("cedar", 2)
            elif (x * 2 + y) % 9 == 0:
                col = C("cedar", 4)
            cv.set(x, y, col)
    # 1px inner frame shadow on top & left of cork
    cv.hline(3, 27, 3, C("wood", 3))
    cv.vline(3, 3, 11, C("wood", 3))

    cork_sh = C("wood", 2)

    # 1) Polaroid Snapshot 1 (x=4..9, y=4..10)
    cv.rect(4, 4, 9, 10, C("white", 6))
    cv.vline(10, 5, 10, cork_sh); cv.hline(5, 10, 11, cork_sh)
    # Landscape photo inside (x=5..8, y=5..8)
    cv.rect(5, 5, 8, 6, C("blue", 4))
    cv.set(7, 5, C("yellow", 5))
    cv.rect(5, 7, 8, 8, C("foliage", 4))
    cv.set(6, 7, C("foliage", 5))
    cv.set(6, 4, C("red", 3))  # Red pushpin

    # 2) Polaroid Snapshot 2 (x=11..16, y=5..11)
    cv.rect(11, 5, 16, 11, C("white", 6))
    cv.vline(17, 6, 11, cork_sh)
    # Sunset portrait inside (x=12..15, y=6..9)
    cv.hline(12, 15, 6, C("orange", 4))
    cv.hline(12, 15, 7, C("pink", 4))
    cv.hline(12, 15, 8, C("navy", 3))
    cv.hline(13, 14, 8, C("kuro", 2))
    cv.hline(12, 15, 9, C("teal", 3))
    cv.set(13, 5, C("teal", 4))  # Teal pushpin

    # 3) Overlapping Pastel Sticky Notes (x=17..20, y=3..10)
    cv.rect(18, 3, 21, 6, C("yellow", 5))
    cv.hline(18, 21, 3, C("yellow", 4))
    cv.hline(19, 20, 5, C("orange", 3))
    cv.rect(17, 7, 20, 10, C("pink", 5))
    cv.hline(17, 20, 7, C("pink", 4))
    cv.hline(18, 19, 9, C("pink", 2))
    cv.vline(21, 8, 10, cork_sh)

    # 4) Mini Monthly Calendar Card (x=22..27, y=4..11)
    cv.rect(22, 4, 27, 11, C("white", 6))
    cv.hline(22, 27, 4, C("red", 3))
    cv.hline(22, 27, 5, C("red", 4))
    cv.set(24, 4, C("yellow", 4))  # Brass pin
    for cy in (7, 9, 10):
        for cx in (23, 25, 26):
            cv.set(cx, cy, C("coolwhite", 1))
    cv.set(25, 8, C("red", 3))  # Highlighted deadline date

    return cv.save("mo2k-c03-corkboard-pins")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-whiteboard-study (2x2 = 32x32, Class B)
# ---------------------------------------------------------------------------
def make_whiteboard_study() -> Path:
    cv = Canvas(2, 2)  # 32x32

    # 1px bottom-right wall drop shadow (SLIM Class B wall-mounted board!)
    cv.vline(30, 3, 27, C("pavement", 1))
    cv.hline(2, 30, 27, C("pavement", 1))
    cv.hline(6, 27, 29, C("pavement", 1))

    # Slim 2px aluminum frame (x=1..29, y=2..26) — NO thick 5px roof!
    cv.box(1, 2, 29, 26, C("steel", 1))
    cv.hline(2, 28, 3, C("steel", 6))
    cv.vline(2, 3, 25, C("steel", 6))
    cv.hline(2, 28, 25, C("steel", 4))
    cv.vline(28, 3, 25, C("steel", 4))

    # Protective dark corner caps
    for cx, cy in [(1, 2), (28, 2), (1, 25), (28, 25)]:
        cv.rect(cx, cy, cx + 1, cy + 1, C("kuro", 2))
    cv.set(1, 2, C("kuro", 4))

    # Glossy magnetic dry-erase surface (x=3..27, y=4..24)
    cv.rect(3, 4, 27, 24, C("white", 6))
    # Subtle diagonal reflection bands
    for d in range(8, 16):
        for x in range(4, 27):
            y = d + (x // 3)
            if 5 <= y <= 24 and d in (9, 10, 13):
                cv.set(x, y, C("coolwhite", 5))
    # 1px inner frame shadow
    cv.hline(3, 27, 4, C("coolwhite", 3))
    cv.vline(3, 4, 24, C("coolwhite", 3))

    # --- Colorful Mind-Map Diagram ---
    # Branching connector lines from center hub (x=11..18, y=12..16)
    # UL branch (red)
    cv.set(10, 12, C("red", 3)); cv.set(9, 11, C("red", 3)); cv.set(8, 10, C("red", 3))
    # UR branch (green)
    cv.set(19, 12, C("green", 3)); cv.set(20, 11, C("green", 3))
    # DL branch (orange)
    cv.set(10, 16, C("orange", 3)); cv.set(9, 17, C("orange", 3)); cv.set(8, 18, C("orange", 3))
    # DR branch (teal)
    cv.set(19, 16, C("teal", 3)); cv.set(20, 17, C("teal", 3))

    # Center Hub Node (x=11..18, y=12..16)
    cv.rect(11, 12, 18, 16, C("yellow", 5))
    cv.box(11, 12, 18, 16, C("blue", 3))
    cv.hline(13, 16, 14, C("navy", 2))

    # 1) Top-Left Crimson Idea Box (x=5..9, y=6..9)
    cv.rect(5, 6, 9, 9, C("pink", 5))
    cv.box(5, 6, 9, 9, C("red", 3))
    cv.hline(6, 8, 7, C("red", 2))

    # 2) Top-Right Green Chart & Bars (x=20..26, y=6..10)
    cv.hline(20, 26, 6, C("green", 3))
    cv.vline(20, 7, 10, C("coolwhite", 2))
    cv.hline(20, 26, 10, C("coolwhite", 2))
    cv.vline(22, 9, 9, C("blue", 4))
    cv.vline(24, 8, 9, C("teal", 3))
    cv.vline(26, 7, 9, C("orange", 4))

    # 3) Bottom-Left Orange Checklist Node (x=5..9, y=19..22)
    cv.box(5, 19, 9, 22, C("orange", 3))
    cv.rect(6, 20, 8, 21, C("cream", 6))
    cv.hline(6, 8, 20, C("orange", 2))

    # 4) Bottom-Right Teal Target Box (x=20..25, y=18..22)
    cv.box(20, 18, 25, 22, C("teal", 3))
    cv.set(21, 20, C("green", 3)); cv.set(22, 21, C("green", 3))
    cv.set(23, 20, C("green", 4)); cv.set(24, 19, C("green", 4))

    # Pinned yellow sticky note on middle-left + round colored magnets
    cv.rect(4, 12, 7, 15, C("yellow", 4))
    cv.set(5, 12, C("red", 3))  # Red magnet holding note
    cv.set(25, 13, C("blue", 4))
    cv.set(25, 15, C("yellow", 3))

    # --- Slim Protruding Marker Tray at Bottom (x=5..26, y=26..28) ---
    cv.hline(5, 26, 27, C("steel", 6))
    cv.hline(5, 26, 28, C("steel", 2))
    cv.set(5, 27, C("steel", 3)); cv.set(26, 27, C("steel", 3))
    # Whiteboard eraser (x=7..10, y=25..26)
    cv.hline(7, 10, 25, C("yellow", 4))
    cv.hline(7, 10, 26, C("kuro", 2))
    # Red & blue markers lying in tray
    cv.set(13, 26, C("red", 3)); cv.hline(14, 16, 26, C("white", 5))
    cv.set(19, 26, C("blue", 3)); cv.hline(20, 22, 26, C("white", 5))

    return cv.save("mo2k-c03-whiteboard-study")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-books-stack-floor (1x1 = 16x16, Class A)
# ---------------------------------------------------------------------------
def make_books_stack_floor() -> Path:
    cv = Canvas(1, 1)  # 16x16

    # Floor contact shadow
    cv.hline(2, 14, 15, C("ink", 0))
    cv.set(14, 14, C("ink", 0))

    # Book 1 (Bottom large navy art book: x=1..14, y=12..14)
    cv.vline(1, 12, 14, C("navy", 0))
    cv.vline(14, 12, 14, C("navy", 0))
    cv.hline(1, 14, 14, C("navy", 0))
    # Spine on left/front (x=2..9), cream pages on right (x=10..13)
    cv.hline(2, 9, 12, C("navy", 3))
    cv.hline(2, 9, 13, C("navy", 2))
    cv.set(4, 12, C("yellow", 4)); cv.set(7, 12, C("yellow", 4))
    cv.hline(10, 13, 12, C("navy", 3))   # Top cover overhang
    cv.hline(10, 13, 13, C("cream", 5))  # Cream page block
    cv.set(10, 13, C("cream", 6))

    # Book 2 (Shifted 1px right — crimson cloth novel: x=2..14, y=9..11)
    cv.vline(2, 9, 11, C("maple", 0))
    cv.vline(14, 9, 11, C("maple", 0))
    cv.hline(2, 14, 11, C("maple", 1))
    # Pages on left (x=3..7), crimson spine on right (x=8..13)
    cv.hline(3, 7, 9, C("red", 3))
    cv.hline(3, 7, 10, C("cream", 6))
    cv.hline(8, 13, 9, C("red", 4))
    cv.hline(8, 13, 10, C("red", 2))
    cv.set(11, 9, C("yellow", 4)); cv.set(11, 10, C("yellow", 3))

    # Book 3 (Shifted 1px left — forest-sage hardcover: x=1..13, y=6..8)
    cv.vline(1, 6, 8, C("midori", 0))
    cv.vline(13, 6, 8, C("midori", 0))
    cv.hline(1, 13, 8, C("midori", 1))
    cv.hline(2, 9, 6, C("midori", 5))
    cv.hline(2, 9, 7, C("midori", 4))
    cv.hline(5, 6, 7, C("cream", 6))
    cv.hline(10, 12, 6, C("midori", 4))
    cv.hline(10, 12, 7, C("cream", 5))

    # Book 4 (Top warm cream/terracotta hardcover art book with 5px 3/4 horizontal top cover: x=2..13, y=1..6)
    cv.hline(2, 13, 1, C("maple", 1))
    cv.vline(2, 1, 6, C("maple", 1))
    cv.vline(13, 1, 6, C("maple", 1))
    # Flat horizontal art-book cover surface (y=2..5) + front page/cover edge (y=6)
    cv.rect(3, 2, 12, 5, C("cream", 5))
    cv.hline(3, 12, 2, C("cream", 6))
    cv.vline(3, 2, 5, C("brick", 4))   # Cloth quarter-binding spine along left edge!
    cv.vline(4, 2, 5, C("brick", 5))
    cv.hline(3, 6, 6, C("brick", 3))
    cv.hline(7, 12, 6, C("cream", 4))  # Front page block thickness
    cv.set(6, 7, C("red", 3))          # Tiny ribbon bookmark tail!

    # Folded reading glasses resting casually on top cover (x=5..12, y=2..5)
    # Angled temple arms folded toward back-right
    cv.set(6, 2, C("darkwood", 2)); cv.set(7, 2, C("darkwood", 1))
    cv.set(10, 2, C("darkwood", 2)); cv.set(11, 2, C("darkwood", 1))
    # Slim left & right lens rims (y=3..4) + nose bridge
    cv.rect(5, 3, 7, 4, C("glass", 5))
    cv.set(5, 3, C("glass", 6))
    cv.hline(5, 7, 3, C("darkwood", 0)); cv.hline(5, 7, 5, C("darkwood", 1))
    cv.set(5, 4, C("darkwood", 0)); cv.set(7, 4, C("darkwood", 1))
    cv.set(8, 4, C("darkwood", 0))  # Bridge
    cv.rect(9, 3, 11, 4, C("glass", 5))
    cv.set(9, 3, C("glass", 6))
    cv.hline(9, 11, 3, C("darkwood", 0)); cv.hline(9, 11, 5, C("darkwood", 1))
    cv.set(9, 4, C("darkwood", 1)); cv.set(11, 4, C("darkwood", 0))

    return cv.save("mo2k-c03-books-stack-floor")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-printer-desk-stand (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def make_printer_desk_stand() -> Path:
    cv = Canvas(2, 2)  # 32x32

    # Floor contact shadow
    cv.hline(3, 30, 31, C("ink", 0))
    cv.vline(30, 28, 31, C("ink", 0))

    # --- Compact Warm-Oak Printer Stand (x=2..29, y=11..30, Class A) ---
    cv.rect(2, 11, 29, 29, C("cedar", 4))
    cv.vline(2, 11, 30, C("wood", 0))
    cv.vline(29, 11, 30, C("wood", 0))
    cv.hline(2, 29, 11, C("wood", 1))
    cv.hline(2, 29, 29, C("wood", 0))

    # Short oak feet (y=30)
    cv.hline(3, 5, 30, C("cedar", 3))
    cv.hline(26, 28, 30, C("cedar", 2))
    cv.hline(6, 25, 30, C("ink", 0))

    # 5px horizontal oak tabletop (y=11..15) flanking the printer
    cv.rect(3, 12, 28, 14, C("cedar", 5))
    cv.hline(3, 28, 15, C("cedar", 6))  # Crisp 1px bright oak front lip
    cv.hline(3, 28, 16, C("wood", 2))   # 1px eave shadow

    # Stand vertical stiles & center divider
    cv.vline(3, 16, 28, C("cedar", 5))
    cv.vline(16, 17, 27, C("cedar", 4))
    cv.vline(28, 16, 28, C("cedar", 3))
    cv.hline(3, 28, 28, C("cedar", 5))

    # Left open storage cubby (x=4..15, y=17..27): A4 paper ream + CMY ink boxes
    cv.rect(4, 17, 15, 27, C("darkwood", 0))
    cv.hline(4, 15, 17, C("darkwood", 1))
    # 500-sheet white A4 ream (x=5..14, y=23..27)
    cv.rect(5, 23, 14, 27, C("white", 5))
    cv.hline(5, 14, 23, C("white", 6))
    cv.vline(14, 23, 27, C("coolwhite", 3))
    cv.rect(8, 24, 11, 26, C("blue", 4))  # Ream wrapper band
    # 3 CMY ink cartridge boxes sitting on ream (y=20..22)
    cv.rect(6, 20, 7, 22, C("glass", 4))
    cv.rect(8, 20, 9, 22, C("pink", 3))
    cv.rect(10, 20, 11, 22, C("yellow", 4))

    # Right 2-drawer stack (x=17..27, y=17..27)
    cv.rect(17, 17, 27, 21, C("cedar", 5))
    cv.hline(17, 27, 17, C("cedar", 4))
    cv.hline(21, 23, 19, C("steel", 5))  # Upper drawer pull
    cv.hline(17, 27, 22, C("wood", 1))   # Drawer seam
    cv.rect(17, 23, 27, 27, C("cedar", 4))
    cv.hline(17, 27, 23, C("cedar", 5))
    cv.hline(21, 23, 25, C("steel", 5))  # Lower drawer pull

    # --- Rear Input Paper Tray & Blank Sheet (x=10..21, y=0..4) ---
    cv.rect(10, 2, 21, 4, C("kuro", 2))
    cv.rect(12, 0, 19, 4, C("white", 6))
    cv.hline(12, 19, 0, C("coolwhite", 1))
    cv.vline(11, 0, 4, C("coolwhite", 1))
    cv.vline(20, 0, 4, C("coolwhite", 1))

    # --- Sleek White Wireless Inkjet Printer (x=5..26, y=4..14, Class A) ---
    # Printer shadow on oak tabletop
    cv.vline(27, 12, 14, C("cedar", 3))

    cv.rect(5, 4, 26, 14, C("white", 4))
    cv.vline(5, 4, 14, C("coolwhite", 0))
    cv.vline(26, 4, 14, C("coolwhite", 0))
    cv.hline(5, 26, 4, C("coolwhite", 0))
    cv.hline(5, 26, 14, C("coolwhite", 0))

    # 5px horizontal top scanner lid (y=4..8)
    cv.rect(6, 5, 25, 7, C("white", 5))
    cv.hline(8, 23, 6, C("coolwhite", 4))  # Scanner lid seam
    cv.hline(6, 25, 8, C("white", 6))      # Crisp bright front bevel

    # Front printer face (y=9..13)
    cv.vline(6, 9, 13, C("white", 5))
    cv.vline(25, 9, 13, C("coolwhite", 3))
    # Dark control strip (x=7..24, y=9..10)
    cv.rect(7, 9, 24, 10, C("kuro", 2))
    cv.set(8, 9, C("green", 4))    # Power LED
    cv.set(10, 9, C("glass", 5))   # Cyan Wi-Fi LED
    cv.hline(14, 17, 9, C("glass", 4))  # Mini status LCD
    # Recessed dark paper output mouth (x=9..22, y=11..13)
    cv.rect(9, 11, 22, 13, C("kuro", 0))
    cv.hline(9, 22, 11, C("kuro", 1))

    # --- Freshly Printed Color Page Emerging Forward Over Stand Front (x=10..21, y=12..19) ---
    cv.vline(22, 14, 19, C("wood", 2))
    cv.hline(11, 22, 20, C("wood", 1))
    cv.rect(10, 12, 21, 19, C("white", 6))
    cv.vline(10, 12, 19, C("coolwhite", 1))
    cv.vline(21, 12, 19, C("coolwhite", 1))
    cv.hline(10, 21, 19, C("coolwhite", 1))
    # Printed colorful chart & text lines on emerging page
    cv.rect(12, 13, 15, 15, C("blue", 4))
    cv.set(13, 14, C("teal", 5))
    cv.vline(17, 14, 15, C("red", 3))
    cv.vline(18, 13, 15, C("orange", 4))
    cv.vline(19, 14, 15, C("yellow", 4))
    cv.hline(12, 19, 17, C("coolwhite", 2))
    cv.hline(12, 17, 18, C("coolwhite", 2))

    return cv.save("mo2k-c03-printer-desk-stand")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-shredder-home (1x1 = 16x16, Class A)
# ---------------------------------------------------------------------------
def make_shredder_home() -> Path:
    cv = Canvas(1, 1)  # 16x16

    # Floor contact shadow
    cv.hline(3, 14, 15, C("ink", 0))
    cv.set(14, 14, C("ink", 0))

    # Matte-slate shredder body (x=2..13, y=3..14) — strictly vertical sides!
    cv.rect(2, 3, 13, 14, C("kuro", 3))
    cv.vline(2, 3, 14, C("kuro", 0))
    cv.vline(13, 3, 14, C("kuro", 0))
    cv.hline(2, 13, 3, C("kuro", 1))
    cv.hline(2, 13, 14, C("kuro", 0))

    # 5px horizontal shredder top head (y=3..7)
    cv.rect(3, 4, 12, 6, C("steel", 3))
    cv.hline(3, 12, 4, C("steel", 4))
    cv.hline(4, 11, 5, C("kuro", 0))   # Dark horizontal feed throat slot
    cv.set(3, 6, C("green", 4))        # Glowing green ready LED
    cv.set(12, 6, C("steel", 2))       # Reverse/power switch button
    cv.hline(3, 12, 7, C("steel", 5))  # Crisp 1px bright front bevel

    # White paper sheet feeding vertically into top slot (x=5..10, y=0..4)
    cv.rect(6, 1, 9, 4, C("white", 6))
    cv.hline(5, 10, 0, C("coolwhite", 1))
    cv.vline(5, 0, 4, C("coolwhite", 1))
    cv.vline(10, 0, 4, C("coolwhite", 1))
    cv.hline(6, 9, 2, C("coolwhite", 3))  # Text line 1
    cv.hline(6, 8, 3, C("coolwhite", 3))  # Text line 2

    # Head-to-bin overhang shadow seam (y=8)
    cv.hline(3, 12, 8, C("kuro", 1))

    # Matte-slate wastebasket body shading (y=9..13)
    cv.vline(3, 9, 13, C("kuro", 4))
    cv.vline(4, 9, 13, C("kuro", 4))
    cv.vline(5, 9, 13, C("kuro", 3))
    cv.vline(10, 9, 13, C("kuro", 2))
    cv.vline(11, 9, 13, C("kuro", 2))
    cv.vline(12, 9, 13, C("kuro", 1))

    # Clear front viewing window (x=6..9, y=9..13) showing shredded white paper strips!
    cv.rect(6, 9, 9, 13, C("kuro", 1))
    cv.set(6, 9, C("glass", 2)); cv.set(6, 10, C("glass", 1))
    for sx, sy, sc in [
        (6, 11, C("coolwhite", 4)), (8, 11, C("white", 5)),
        (6, 12, C("white", 6)), (7, 12, C("coolwhite", 3)), (9, 12, C("white", 5)),
        (6, 13, C("coolwhite", 3)), (7, 13, C("white", 5)), (8, 13, C("coolwhite", 4)), (9, 13, C("coolwhite", 2)),
    ]:
        cv.set(sx, sy, sc)

    return cv.save("mo2k-c03-shredder-home")


# ---------------------------------------------------------------------------
# 4x Visual QA Preview Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x(paths: list[Path]) -> Path:
    scale = 4
    cols = 5
    cell_w = 68 * scale
    cell_h = 56 * scale
    pad = 16
    header_h = 36
    rows = (len(paths) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (46, 48, 60, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 10), "Modern Objects 2,000 — c03_b05 (4x Pixel QA Sheet)", fill=(238, 242, 242, 255))

    for idx, p in enumerate(paths):
        r = idx // cols
        c = idx % cols
        ox = pad + c * cell_w
        oy = header_h + pad + r * cell_h

        # Checkerboard inner card
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(62, 65, 80, 255), outline=(92, 96, 116, 255))
        spr = Image.open(p).convert("RGBA")
        up = spr.resize((spr.width * scale, spr.height * scale), Image.NEAREST)
        sx = ox + (cell_w - up.width) // 2
        sy = oy + (cell_h - 24 - up.height) // 2 + 4

        # Subtle tile grid behind sprite
        for gx in range(0, up.width + 1, 16 * scale):
            draw.line([(sx + gx, sy), (sx + gx, sy + up.height)], fill=(78, 82, 100, 255))
        for gy in range(0, up.height + 1, 16 * scale):
            draw.line([(sx, sy + gy), (sx + up.width, sy + gy)], fill=(78, 82, 100, 255))

        sheet.alpha_composite(up, (sx, sy))
        label = f"{p.stem.replace('mo2k-c03-', '')} ({spr.width}x{spr.height})"
        draw.text((ox + 10, oy + cell_h - 20), label, fill=(220, 224, 232, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        make_bookcase_wall_lg(),
        make_bookcase_low_oak(),
        make_bookcase_rotating(),
        make_book_cart_rolling(),
        make_pegboard_desk_wall(),
        make_corkboard_pins(),
        make_whiteboard_study(),
        make_books_stack_floor(),
        make_printer_desk_stand(),
        make_shredder_home(),
    ]
    prev = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Generated 4x preview sheet: {prev}")


if __name__ == "__main__":
    main()
