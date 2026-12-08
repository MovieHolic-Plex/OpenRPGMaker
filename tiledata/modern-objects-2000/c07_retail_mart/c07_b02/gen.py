#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c07_b02.

Category: c07_retail_mart (편의점·마트 진열대 곤돌라 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
Perspective: Strict Form-Class A/B/C physical-depth 3/4 orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


def c(ramp: str, idx: int) -> RGBA:
    return R[ramp][idx]


class Canvas:
    """Strict pixel-exact RGBA canvas restricted to locked palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        tl_col: RGBA,
        br_col: RGBA,
        fill: RGBA | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1 - 1, y0, tl_col)
        self.vline(x0, y0, y1 - 1, tl_col)
        self.hline(x0 + 1, x1, y1, br_col)
        self.vline(x1, y0 + 1, y1, br_col)

    def contact_shadow(
        self,
        x0: int,
        x1: int,
        y_base: int,
        right_x: int | None = None,
        right_y0: int | None = None,
    ) -> None:
        """Opaque 2-tone ground contact shadow shifted bottom-right (top-left light)."""
        self.hline(x0 + 1, x1, y_base, c("asphalt", 0))
        self.set(x0, y_base, c("asphalt", 1))
        if x1 + 1 < self.w:
            self.set(x1 + 1, y_base, c("asphalt", 1))
        if right_x is not None and right_y0 is not None:
            self.vline(right_x, right_y0, y_base, c("asphalt", 1))
            if y_base - 1 >= right_y0:
                self.vline(right_x, max(right_y0, y_base - 3), y_base - 1, c("asphalt", 0))


# ---------------------------------------------------------------------------
# Shared Retail Gondola / Packaging Micro-Helpers
# ---------------------------------------------------------------------------

def draw_price_rail(
    cv: Canvas,
    x0: int,
    x1: int,
    y_deck: int,
    rail_hi: RGBA,
    rail_mid: RGBA,
    rail_lo: RGBA,
    tags: list[tuple[int, str]],
) -> None:
    """2px shelf lip + 1px under-shadow with crisp miniature price & promo tags."""
    cv.hline(x0, x1, y_deck, rail_hi)
    cv.hline(x0, x1, y_deck + 1, rail_mid)
    cv.hline(x0, x1, y_deck + 2, rail_lo)
    for tx, kind in tags:
        if kind == "yellow":
            cv.hline(tx, tx + 2, y_deck, c("yellow", 5))
            cv.hline(tx, tx + 2, y_deck + 1, c("yellow", 3))
            cv.set(tx + 1, y_deck + 1, c("red", 3))
        elif kind == "red":
            cv.hline(tx, tx + 2, y_deck, c("red", 4))
            cv.hline(tx, tx + 2, y_deck + 1, c("red", 2))
            cv.set(tx + 1, y_deck, c("white", 6))
        else:
            cv.hline(tx, tx + 2, y_deck, c("white", 6))
            cv.hline(tx, tx + 2, y_deck + 1, c("coolwhite", 3))
            cv.set(tx, y_deck + 1, c("blue", 3))


def draw_chip_bag(cv: Canvas, x: int, y_top: int, w: int, h: int, ramp: str, accent: RGBA) -> None:
    """Puffy crimped foil snack bag with crinkle highlight and brand patch."""
    x1 = x + w - 1
    y1 = y_top + h - 1
    cv.hline(x, x1, y_top, c(ramp, 4))
    for cx in range(x, x1 + 1, 2):
        cv.set(cx, y_top, c(ramp, 5))
    cv.hline(x, x1, y1, c(ramp, 1))
    for py in range(y_top + 1, y1):
        for px in range(x, x1 + 1):
            if px == x:
                col = c(ramp, 4)
            elif px == x1:
                col = c(ramp, 1)
            elif py == y_top + 1:
                col = c(ramp, 5)
            else:
                col = c(ramp, 3)
            cv.set(px, py, col)
    if w >= 4 and h >= 6:
        cv.set(x + 1, y_top + 2, c("white", 6))
        cv.hline(x + 1, x1 - 1, y_top + h // 2, accent)
        if h >= 7:
            cv.set(x + 2, y_top + h // 2 + 1, c("cream", 5))


def draw_carton_box(
    cv: Canvas,
    x: int,
    y_top: int,
    w: int,
    h: int,
    ramp: str,
    band: RGBA,
    top_show: bool = True,
) -> None:
    """Miniature 3/4 boxed product showing 1px top lid bevel + front graphic."""
    x1 = x + w - 1
    y1 = y_top + h - 1
    start_y = y_top
    if top_show and h >= 5:
        cv.hline(x, x1, y_top, c(ramp, 5))
        start_y = y_top + 1
    for py in range(start_y, y1 + 1):
        for px in range(x, x1 + 1):
            if px == x:
                col = c(ramp, 4)
            elif px == x1 or py == y1:
                col = c(ramp, 1)
            else:
                col = c(ramp, 3)
            cv.set(px, py, col)
    mid_y = start_y + max(1, (y1 - start_y) // 2 - 1)
    if w >= 3:
        cv.hline(x + 1, max(x + 1, x1 - 1), mid_y, band)
    if w >= 4 and y1 - mid_y >= 2:
        cv.set(x + 1, mid_y + 1, c("white", 6))


# ---------------------------------------------------------------------------
# 1. mo2k-c07-gondola-snacks (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------

def gen_gondola_snacks() -> Image.Image:
    cv = Canvas(48, 48)
    cv.contact_shadow(3, 45, 46, right_x=46, right_y0=8)

    # Outer strictly-vertical Gondola cabinet frame (x=2..45, y=2..45)
    cv.vline(2, 3, 45, c("steel", 2))
    cv.vline(3, 8, 44, c("coolwhite", 5))
    cv.vline(44, 8, 44, c("coolwhite", 2))
    cv.vline(45, 3, 45, c("steel", 0))

    # Class A 6px flat 3/4 top canopy deck (y=2..7) + 1px front bevel (y=8) + 2px fascia/eave (y=9..10)
    cv.hline(3, 44, 2, c("steel", 2))
    cv.rect(3, 3, 44, 7, c("coolwhite", 4))
    cv.hline(3, 43, 3, c("white", 6))
    cv.vline(3, 3, 7, c("white", 6))
    cv.hline(5, 42, 5, c("coolwhite", 2))
    cv.hline(5, 42, 6, c("coolwhite", 5))
    for bolt_x in (8, 18, 29, 39):
        cv.set(bolt_x, 5, c("steel", 1))
    cv.hline(3, 44, 8, c("white", 6))
    cv.hline(3, 44, 9, c("green", 3))
    cv.hline(16, 31, 9, c("orange", 4))
    cv.hline(4, 43, 10, c("ink", 0))

    # Recessed dark back wall across all 3 bays + perforated pegboard dots & slim center upright
    cv.rect(4, 11, 43, 43, c("ink", 0))
    for py in range(12, 43, 3):
        for px in range(6, 43, 4):
            cv.set(px, py, c("kuro", 1))
    cv.vline(23, 11, 43, c("steel", 2))

    # --- Bay 1 (y=11..19): Puffy colorful potato chip bags packed edge-to-edge ---
    draw_chip_bag(cv, 5, 12, 5, 8, "red", c("yellow", 4))
    draw_chip_bag(cv, 11, 12, 5, 8, "yellow", c("red", 3))
    draw_chip_bag(cv, 17, 13, 5, 7, "green", c("white", 6))
    draw_chip_bag(cv, 24, 12, 6, 8, "orange", c("yellow", 5))
    draw_chip_bag(cv, 31, 12, 5, 8, "blue", c("white", 6))
    draw_chip_bag(cv, 37, 13, 6, 7, "pink", c("cream", 6))

    draw_price_rail(
        cv, 4, 43, 20,
        c("white", 6), c("coolwhite", 3), c("kuro", 0),
        [(6, "yellow"), (13, "white"), (19, "red"), (26, "white"), (33, "yellow"), (39, "white")],
    )

    # --- Bay 2 (y=23..31): Biscuit boxes, Pocky/Pepero packs & cookie cartons ---
    draw_carton_box(cv, 5, 24, 4, 8, "red", c("white", 6))
    draw_carton_box(cv, 9, 24, 4, 8, "pink", c("white", 6))
    draw_carton_box(cv, 14, 25, 4, 7, "yellow", c("cha", 3))
    draw_carton_box(cv, 18, 24, 4, 8, "cha", c("orange", 4))
    draw_carton_box(cv, 24, 24, 6, 8, "teal", c("white", 6))
    draw_carton_box(cv, 31, 25, 5, 7, "cream", c("red", 3))
    draw_carton_box(cv, 37, 24, 6, 8, "blue", c("yellow", 4))

    draw_price_rail(
        cv, 4, 43, 32,
        c("white", 6), c("coolwhite", 3), c("kuro", 0),
        [(6, "white"), (11, "red"), (16, "yellow"), (26, "yellow"), (33, "white"), (39, "red")],
    )

    # --- Bay 3 (y=35..42): Pringles-style chip canisters & large family multipacks ---
    for tx, tramp in ((5, "red"), (8, "green"), (11, "orange")):
        cv.hline(tx, tx + 1, 35, c("white", 6))
        cv.rect(tx, 36, tx + 1, 42, c(tramp, 3))
        cv.vline(tx, 36, 42, c(tramp, 4))
        cv.set(tx, 38, c("cream", 5))
    draw_chip_bag(cv, 14, 35, 8, 8, "yellow", c("blue", 3))
    draw_chip_bag(cv, 24, 35, 6, 8, "red", c("white", 6))
    draw_carton_box(cv, 31, 36, 5, 7, "foliage", c("yellow", 5))
    draw_chip_bag(cv, 37, 35, 6, 8, "orange", c("red", 3))

    cv.hline(4, 43, 43, c("coolwhite", 4))
    cv.hline(3, 44, 44, c("kuro", 2))
    cv.hline(3, 44, 45, c("kuro", 0))
    for vent_x in range(7, 41, 6):
        cv.hline(vent_x, vent_x + 2, 44, c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c07-gondola-ramen (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------

def draw_cup_noodle(
    cv: Canvas,
    x: int,
    y_top: int,
    w: int,
    h: int,
    body_ramp: str,
    stripe: RGBA,
    lid_col: RGBA,
) -> None:
    """Tapered/rimmed instant cup ramen container with distinct foil lid."""
    x1 = x + w - 1
    y1 = y_top + h - 1
    cv.hline(x, x1, y_top, lid_col)
    cv.set(x1, y_top, c("coolwhite", 3))
    for py in range(y_top + 1, y1 + 1):
        inset = 1 if (w >= 4 and py == y1) else 0
        for px in range(x + inset, x1 - inset + 1):
            if px == x + inset:
                col = c(body_ramp, 4)
            elif px == x1 - inset:
                col = c(body_ramp, 1)
            else:
                col = c(body_ramp, 3)
            cv.set(px, py, col)
    cv.hline(x + 1, max(x + 1, x1 - 1), y_top + 2, stripe)
    if h >= 5:
        cv.set(x + 1, y_top + 3, c("white", 6))


def gen_gondola_ramen() -> Image.Image:
    cv = Canvas(48, 48)
    cv.contact_shadow(3, 45, 46, right_x=46, right_y0=8)

    # Modern dark-charcoal convenience-store metal gondola (x=2..45, y=2..45)
    cv.vline(2, 3, 45, c("kuro", 0))
    cv.vline(3, 8, 44, c("ibushi", 4))
    cv.vline(44, 8, 44, c("ibushi", 1))
    cv.vline(45, 3, 45, c("kuro", 0))

    # Class A 6px flat 3/4 top deck (y=2..7) + 1px bevel (y=8) + spicy-red aisle trim (y=9) + eave (y=10)
    cv.hline(3, 44, 2, c("kuro", 1))
    cv.rect(3, 3, 44, 7, c("ibushi", 3))
    cv.hline(3, 43, 3, c("ibushi", 5))
    cv.vline(3, 3, 7, c("ibushi", 5))
    cv.hline(5, 42, 5, c("kuro", 1))
    cv.hline(5, 42, 6, c("ibushi", 4))
    cv.hline(3, 44, 8, c("ibushi", 6))
    cv.hline(3, 44, 9, c("red", 3))
    cv.hline(18, 29, 9, c("yellow", 4))
    cv.hline(4, 43, 10, c("kuro", 0))

    cv.rect(4, 11, 43, 43, c("ink", 0))
    cv.vline(23, 11, 43, c("kuro", 2))

    # --- Bay 1 (y=11..19): Distinct individual Cup Noodles with 1px spacing & gold/white lids ---
    cups = [
        (5, 4, "red", c("kuro", 0), c("white", 6), True),       # Shin Red cup (double-stacked)
        (10, 4, "yellow", c("blue", 3), c("yellow", 5), True),  # Jin Mild Yellow cup
        (15, 3, "green", c("white", 6), c("white", 6), False),  # Green Onion/Udon tall cup
        (19, 3, "red", c("yellow", 4), c("cream", 5), True),    # Kimchi Red cup
        (25, 4, "kuro", c("red", 4), c("coolwhite", 5), True),  # Spicy Buldak Black cup
        (30, 4, "pink", c("kuro", 1), c("white", 6), False),    # Carbo Buldak Pink cup
        (35, 4, "orange", c("yellow", 5), c("yellow", 5), True),# Sesame/Cheese Orange cup
        (40, 3, "blue", c("white", 6), c("white", 6), True),    # Seafood Blue cup
    ]
    for cx, cw, cramp, cacc, clid, stacked in cups:
        if stacked:
            draw_cup_noodle(cv, cx, 13, cw, 7, cramp, cacc, clid)
            cv.hline(cx, cx + cw - 1, 11, c("coolwhite", 4))
            cv.hline(cx, cx + cw - 1, 12, c(cramp, 2))
        else:
            draw_cup_noodle(cv, cx, 12, cw, 8, cramp, cacc, clid)

    draw_price_rail(
        cv, 4, 43, 20,
        c("ibushi", 6), c("ibushi", 3), c("kuro", 0),
        [(6, "yellow"), (15, "red"), (26, "red"), (35, "yellow"), (40, "white")],
    )

    # --- Bay 2 (y=23..31): Wide Big-Bowl Ramen (clearly separated 5px bowl stacks) ---
    bowls = [
        (5, 5, "red", c("yellow", 4), c("white", 6)),
        (11, 5, "yellow", c("red", 3), c("cream", 6)),
        (17, 5, "green", c("white", 6), c("white", 6)),
        (25, 5, "orange", c("red", 2), c("yellow", 5)),
        (31, 5, "teal", c("white", 6), c("white", 6)),
        (37, 6, "pink", c("kuro", 1), c("cream", 6)),
    ]
    for bx, bw, bramp, bacc, blid in bowls:
        # Lower bowl (y=28..31)
        cv.hline(bx, bx + bw - 1, 28, blid)
        cv.rect(bx, 29, bx + bw - 1, 31, c(bramp, 3))
        cv.set(bx, 29, c(bramp, 4))
        cv.set(bx + bw - 1, 30, c(bramp, 1))
        cv.hline(bx + 1, bx + bw - 2, 30, bacc)
        # Upper stacked bowl (y=24..27)
        cv.hline(bx, bx + bw - 1, 24, blid)
        cv.rect(bx, 25, bx + bw - 1, 27, c(bramp, 3))
        cv.set(bx, 25, c(bramp, 4))
        cv.set(bx + bw - 1, 26, c(bramp, 1))
        cv.hline(bx + 1, bx + bw - 2, 26, bacc)

    draw_price_rail(
        cv, 4, 43, 32,
        c("ibushi", 6), c("ibushi", 3), c("kuro", 0),
        [(7, "red"), (18, "yellow"), (27, "white"), (38, "yellow")],
    )

    # --- Bay 3 (y=35..42): Chunky 5-Pack Multipack Ramen Bricks ---
    packs = [
        (5, 5, "red", c("kuro", 1), c("yellow", 5)),
        (11, 5, "yellow", c("blue", 3), c("red", 3)),
        (17, 5, "foliage", c("cream", 5), c("orange", 4)),
        (25, 5, "orange", c("red", 2), c("white", 6)),
        (31, 5, "kuro", c("red", 3), c("orange", 4)),
        (37, 6, "navy", c("white", 6), c("yellow", 4)),
    ]
    for px0, pw, pramp, pband, pdot in packs:
        draw_carton_box(cv, px0, 35, pw, 8, pramp, pband, top_show=True)
        cv.set(px0 + 1, 36, c("white", 6))
        cv.set(px0 + pw - 2, 39, pdot)

    cv.hline(4, 43, 43, c("ibushi", 4))
    cv.hline(3, 44, 44, c("kuro", 1))
    cv.hline(3, 44, 45, c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c07-gondola-daily (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------

def draw_pump_bottle(cv: Canvas, x: int, y_base: int, w: int, h_body: int, ramp: str, label_col: RGBA) -> None:
    """Shampoo / body-wash bottle with T-shaped dispenser pump nozzle."""
    y_top = y_base - h_body + 1
    x1 = x + w - 1
    mid = x + w // 2
    cv.hline(mid - 1, min(x1 + 1, mid + 1), y_top - 2, c("white", 6))
    cv.set(mid, y_top - 1, c("coolwhite", 3))
    cv.hline(x + (1 if w >= 4 else 0), x1 - (1 if w >= 4 else 0), y_top, c(ramp, 5))
    for py in range(y_top + 1, y_base + 1):
        for px in range(x, x1 + 1):
            col = c(ramp, 4) if px == x else (c(ramp, 2) if px == x1 else c(ramp, 3))
            cv.set(px, py, col)
    if w >= 3 and h_body >= 5:
        cv.rect(x + 1, y_top + 2, max(x + 1, x1 - 1), y_base - 1, label_col)
        cv.set(x + 1, y_top + 2, c("white", 6))


def draw_detergent_jug(cv: Canvas, x: int, y_base: int, ramp: str, cap_col: RGBA) -> None:
    """5x8 heavy laundry detergent jug with pouring cap and hollow side handle."""
    y_top = y_base - 6
    cv.hline(x + 1, x + 2, y_top - 1, cap_col)
    for py in range(y_top, y_base + 1):
        for px in range(x, x + 5):
            if py == y_top and px in (x, x + 4):
                continue
            col = c(ramp, 4) if px <= x + 1 else (c(ramp, 1) if px == x + 4 else c(ramp, 3))
            cv.set(px, py, col)
    cv.vline(x + 3, y_top + 2, y_top + 3, c("ink", 0))
    cv.vline(x + 4, y_top + 1, y_top + 4, c(ramp, 2))
    cv.rect(x + 1, y_top + 3, x + 2, y_base - 1, c("white", 6))
    cv.set(x + 2, y_top + 4, cap_col)


def draw_tp_multipack(cv: Canvas, x: int, y_top: int, w: int, h: int, banner_ramp: str) -> None:
    """Clear-wrapped giant 12-roll toilet-paper multipack with visible tissue roll grid & cores."""
    x1 = x + w - 1
    y1 = y_top + h - 1
    cv.hline(x, x1, y_top, c("white", 6))
    cv.rect(x, y_top + 1, x1, y1, c("white", 5))
    # 3 columns of rolls (each ~3px wide)
    for rx in (x + 2, x + 5):
        if rx < x1:
            cv.vline(rx, y_top, y1, c("coolwhite", 3))
    mid_y = y_top + h // 2
    cv.hline(x, x1, mid_y, c("coolwhite", 2))
    # Cardboard core dots on top 3/4 face + shaded right wrapper edge
    for cx in (x + 1, x + 4, x + 7):
        if cx < x1:
            cv.set(cx, y_top, c("coolwhite", 2))
            cv.set(cx, y_top + 1, c("white", 6))
    cv.vline(x1, y_top + 1, y1, c("coolwhite", 2))
    # Printed pastel wrapper belly-band
    cv.hline(x, x1, mid_y, c(banner_ramp, 4))
    cv.hline(x + 1, x1 - 1, mid_y + 1, c(banner_ramp, 3))
    cv.set(x + 1, mid_y, c("white", 6))


def gen_gondola_daily() -> Image.Image:
    cv = Canvas(48, 48)
    cv.contact_shadow(3, 45, 46, right_x=46, right_y0=8)

    # Clean supermarket white & blue steel gondola (x=2..45, y=2..45)
    cv.vline(2, 3, 45, c("tile", 2))
    cv.vline(3, 8, 44, c("white", 5))
    cv.vline(44, 8, 44, c("coolwhite", 2))
    cv.vline(45, 3, 45, c("tile", 0))

    # Class A 6px flat 3/4 top deck (y=2..7) + front edge (y=8) + mart blue fascia (y=9) + eave (y=10)
    cv.hline(3, 44, 2, c("tile", 2))
    cv.rect(3, 3, 44, 7, c("coolwhite", 4))
    cv.hline(3, 43, 3, c("white", 6))
    cv.vline(3, 3, 7, c("white", 6))
    cv.hline(5, 42, 5, c("coolwhite", 2))
    cv.hline(5, 42, 6, c("white", 5))
    cv.hline(3, 44, 8, c("white", 6))
    cv.hline(3, 44, 9, c("blue", 3))
    cv.hline(3, 12, 9, c("teal", 3))
    cv.hline(4, 43, 10, c("ink", 0))

    cv.rect(4, 11, 43, 43, c("ink", 0))
    cv.vline(23, 11, 43, c("tile", 1))

    # --- Bay 1 (y=11..19): Shampoo pumps, conditioner bottles & soap cartons ---
    draw_pump_bottle(cv, 5, 19, 4, 6, "pink", c("white", 5))
    draw_pump_bottle(cv, 10, 19, 4, 6, "teal", c("white", 6))
    draw_pump_bottle(cv, 15, 19, 4, 5, "yellow", c("cream", 6))
    draw_carton_box(cv, 19, 14, 4, 6, "white", c("blue", 4))
    draw_pump_bottle(cv, 25, 19, 4, 6, "blue", c("coolwhite", 5))
    draw_pump_bottle(cv, 30, 19, 4, 6, "kinari", c("pink", 4))
    draw_pump_bottle(cv, 35, 19, 4, 5, "green", c("white", 6))
    draw_carton_box(cv, 39, 13, 4, 7, "teal", c("white", 6))

    draw_price_rail(
        cv, 4, 43, 20,
        c("white", 6), c("coolwhite", 3), c("tile", 0),
        [(6, "white"), (12, "yellow"), (26, "white"), (32, "red"), (38, "white")],
    )

    # --- Bay 2 (y=23..31): Blue & green laundry detergent jugs + softener bottles ---
    draw_detergent_jug(cv, 5, 31, "blue", c("orange", 4))
    draw_detergent_jug(cv, 11, 31, "blue", c("white", 6))
    draw_detergent_jug(cv, 17, 31, "teal", c("yellow", 4))
    draw_detergent_jug(cv, 25, 31, "coolwhite", c("pink", 4))
    draw_detergent_jug(cv, 31, 31, "green", c("white", 6))
    draw_carton_box(cv, 37, 24, 6, 8, "blue", c("yellow", 4))

    draw_price_rail(
        cv, 4, 43, 32,
        c("white", 6), c("coolwhite", 3), c("tile", 0),
        [(7, "yellow"), (15, "white"), (27, "yellow"), (38, "red")],
    )

    # --- Bay 3 (y=35..42): 4 distinct Giant Toilet Paper Multipacks (1px dark gap between packs!) ---
    draw_tp_multipack(cv, 5, 35, 8, 8, "blue")
    draw_tp_multipack(cv, 14, 35, 8, 8, "pink")
    draw_tp_multipack(cv, 25, 35, 8, 8, "teal")
    draw_tp_multipack(cv, 34, 35, 9, 8, "yellow")

    cv.hline(4, 43, 43, c("coolwhite", 4))
    cv.hline(3, 44, 44, c("tile", 1))
    cv.hline(3, 44, 45, c("tile", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c07-gondola-liquor (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------

def draw_wine_bottle(cv: Canvas, x: int, y_base: int, glass_ramp: str, foil_col: RGBA, label_col: RGBA) -> None:
    """3px-wide tall wine/spirit bottle with capsule neck, specular glint & paper label."""
    cv.set(x + 1, y_base - 8, foil_col)
    cv.set(x + 1, y_base - 7, foil_col)
    cv.set(x + 1, y_base - 6, c(glass_ramp, 2))
    for py in range(y_base - 5, y_base + 1):
        cv.set(x, py, c(glass_ramp, 3))
        cv.set(x + 1, py, c(glass_ramp, 2))
        cv.set(x + 2, py, c(glass_ramp, 0))
    cv.vline(x, y_base - 5, y_base - 1, c(glass_ramp, 4))
    cv.rect(x, y_base - 3, x + 1, y_base - 2, label_col)


def gen_gondola_liquor() -> Image.Image:
    cv = Canvas(48, 48)
    cv.contact_shadow(3, 45, 46, right_x=46, right_y0=8)

    # Upscale supermarket dark-walnut & iron liquor gondola (x=2..45, y=2..45)
    cv.vline(2, 3, 45, c("darkwood", 1))
    cv.vline(3, 8, 44, c("wood", 4))
    cv.vline(44, 8, 44, c("darkwood", 3))
    cv.vline(45, 3, 45, c("darkwood", 0))

    # Class A 6px flat 3/4 walnut wood top deck (y=2..7) + cedar bevel (y=8) + brass/iron fascia (y=9)
    cv.hline(3, 44, 2, c("darkwood", 1))
    cv.rect(3, 3, 44, 7, c("wood", 4))
    cv.hline(3, 43, 3, c("cedar", 4))
    cv.vline(3, 3, 7, c("cedar", 4))
    cv.hline(5, 42, 5, c("wood", 2))
    cv.hline(5, 42, 6, c("wood", 5))
    for gx in (10, 20, 32, 40):
        cv.hline(gx, gx + 2, 4, c("wood", 3))
    cv.hline(3, 44, 8, c("cedar", 5))
    cv.hline(3, 44, 9, c("darkwood", 2))
    cv.hline(15, 32, 9, c("straw", 3))
    cv.hline(4, 43, 10, c("darkwood", 0))

    cv.rect(4, 11, 43, 43, c("darkwood", 0))
    cv.vline(23, 11, 43, c("darkwood", 3))

    # --- Bay 1 (y=11..20): Wine bottles (Cabernet, Chardonnay, Rose, Champagne) ---
    wines = [
        (5, "foliage", c("red", 3), c("cream", 5)),
        (9, "foliage", c("yellow", 4), c("cream", 6)),
        (13, "maple", c("kuro", 1), c("white", 5)),
        (17, "glass", c("yellow", 5), c("cream", 5)),
        (20, "foliage", c("red", 4), c("yellow", 4)),
        (25, "maple", c("yellow", 4), c("cream", 5)),
        (29, "foliage", c("cream", 5), c("white", 6)),
        (33, "pink", c("yellow", 5), c("white", 6)),
        (37, "foliage", c("red", 3), c("cream", 5)),
        (40, "maple", c("straw", 4), c("yellow", 4)),
    ]
    for wx, wramp, wfoil, wlbl in wines:
        draw_wine_bottle(cv, wx, 20, wramp, wfoil, wlbl)

    draw_price_rail(
        cv, 4, 43, 21,
        c("cedar", 4), c("wood", 2), c("darkwood", 0),
        [(6, "white"), (14, "yellow"), (26, "white"), (34, "red"), (40, "white")],
    )

    # --- Bay 2 (y=24..32): Whiskey gift boxes & amber bourbon bottles ---
    draw_carton_box(cv, 5, 24, 5, 9, "navy", c("yellow", 4))
    draw_carton_box(cv, 11, 25, 4, 8, "kuro", c("straw", 4))
    draw_carton_box(cv, 16, 24, 6, 9, "cha", c("cream", 5))
    draw_wine_bottle(cv, 25, 32, "orange", c("kuro", 1), c("cream", 6))
    draw_wine_bottle(cv, 29, 32, "orange", c("red", 3), c("kuro", 1))
    draw_carton_box(cv, 33, 24, 5, 9, "maple", c("yellow", 4))
    draw_carton_box(cv, 39, 25, 4, 8, "cream", c("wood", 2))

    draw_price_rail(
        cv, 4, 43, 33,
        c("cedar", 4), c("wood", 2), c("darkwood", 0),
        [(7, "yellow"), (17, "white"), (27, "yellow"), (35, "white")],
    )

    # --- Bay 3 (y=36..43): Craft-beer 4-packs with clearly separated individual cans ---
    beer_packs = [
        (5, "teal", "cedar", c("yellow", 5)),
        (11, "yellow", "blue", c("red", 3)),
        (17, "orange", "kuro", c("white", 6)),
        (25, "green", "cedar", c("yellow", 4)),
        (31, "blue", "coolwhite", c("orange", 4)),
        (37, "kuro", "straw", c("yellow", 5)),
    ]
    for bx, can_ramp, carrier_ramp, logo_col in beer_packs:
        # Two distinct 2px tallboy cans (bx..bx+1 and bx+3..bx+4) with 1px dark gap at bx+2
        for cx in (bx, bx + 3):
            cv.hline(cx, cx + 1, 36, c("white", 6))
            cv.vline(cx, 37, 39, c(can_ramp, 4))
            cv.vline(cx + 1, 37, 39, c(can_ramp, 2))
            cv.set(cx, 38, logo_col)
        # Cardboard 4-pack lower carrier tray (y=40..43)
        cv.rect(bx, 40, bx + 4, 43, c(carrier_ramp, 3))
        cv.vline(bx, 40, 43, c(carrier_ramp, 4))
        cv.vline(bx + 4, 40, 43, c(carrier_ramp, 1))
        cv.hline(bx + 1, bx + 3, 41, c("white", 6))

    cv.hline(4, 43, 44, c("darkwood", 2))
    cv.hline(3, 44, 45, c("darkwood", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c07-endcap-promo-1p1 (2x3 = 32x48, Class A)
# ---------------------------------------------------------------------------

def gen_endcap_promo_1p1() -> Image.Image:
    cv = Canvas(32, 48)
    cv.contact_shadow(4, 28, 46, right_x=29, right_y0=8)

    # Strictly vertical Class A promotional endcap rack (x=3..28, y=2..45)
    # 5px flat 3/4 top surface (y=2..6) + 1px front bevel (y=7) + 7px bold '1+1' sign face (y=8..14)
    cv.hline(4, 27, 2, c("yellow", 1))
    cv.rect(4, 3, 27, 6, c("yellow", 4))
    cv.hline(4, 26, 3, c("yellow", 5))
    cv.vline(3, 3, 14, c("yellow", 2))
    cv.vline(28, 3, 14, c("orange", 1))
    cv.hline(4, 27, 7, c("yellow", 5))

    # Front header sign board (y=8..14) with red inner border & crisp '1+1' pixel typography
    cv.rect(4, 8, 27, 13, c("yellow", 4))
    cv.hline(4, 27, 8, c("red", 3))
    cv.hline(4, 27, 14, c("orange", 1))
    # Left '1'
    cv.set(8, 10, c("red", 2))
    cv.vline(9, 9, 13, c("red", 2))
    cv.hline(8, 10, 13, c("red", 2))
    cv.vline(10, 9, 12, c("white", 6))
    # Center '+'
    cv.vline(15, 9, 13, c("red", 3))
    cv.hline(14, 16, 11, c("red", 3))
    cv.set(16, 10, c("white", 6))
    # Right '1'
    cv.set(20, 10, c("red", 2))
    cv.vline(21, 9, 13, c("red", 2))
    cv.hline(20, 22, 13, c("red", 2))
    cv.vline(22, 9, 12, c("white", 6))

    # Gondola lower upright frame (x=3..28, y=15..45)
    cv.vline(3, 15, 45, c("steel", 2))
    cv.vline(4, 15, 44, c("coolwhite", 5))
    cv.vline(27, 15, 44, c("coolwhite", 2))
    cv.vline(28, 15, 45, c("steel", 0))
    cv.hline(5, 26, 15, c("ink", 0))
    cv.rect(5, 16, 26, 43, c("ink", 0))

    # Tier 1 (y=16..23): Stacked sale snack boxes
    draw_carton_box(cv, 6, 16, 6, 8, "red", c("yellow", 5))
    draw_carton_box(cv, 13, 17, 6, 7, "yellow", c("red", 3))
    draw_carton_box(cv, 20, 16, 6, 8, "blue", c("white", 6))
    draw_price_rail(cv, 5, 26, 24, c("red", 4), c("red", 2), c("kuro", 0), [(7, "yellow"), (19, "yellow")])

    # Tier 2 (y=27..33): Choco-pie & wafer family promo packs
    draw_carton_box(cv, 6, 27, 7, 7, "orange", c("white", 6))
    draw_carton_box(cv, 14, 27, 6, 7, "green", c("yellow", 4))
    draw_carton_box(cv, 21, 28, 5, 6, "pink", c("white", 6))
    draw_price_rail(cv, 5, 26, 34, c("red", 4), c("red", 2), c("kuro", 0), [(8, "white")])

    # Tier 3 (y=37..42): Bulk multipack cartons + red bottom shelf rail (y=43)
    draw_carton_box(cv, 6, 37, 7, 6, "red", c("white", 6))
    draw_carton_box(cv, 14, 37, 6, 6, "cha", c("yellow", 4))
    draw_carton_box(cv, 21, 37, 5, 6, "yellow", c("blue", 3))
    cv.hline(5, 26, 43, c("red", 3))

    # Prominent bright red hanging SALE price card protruding on middle-right (x=18..27, y=30..36)
    cv.box_outline(18, 30, 27, 36, c("yellow", 5), c("red", 1), fill=c("red", 3))
    cv.hline(19, 26, 31, c("yellow", 4))
    cv.set(20, 33, c("white", 6))
    cv.set(21, 34, c("white", 6))
    cv.hline(23, 25, 33, c("yellow", 5))
    cv.hline(23, 25, 34, c("white", 6))

    # Base kickplate (y=44..45)
    cv.hline(4, 27, 44, c("kuro", 2))
    cv.hline(3, 28, 45, c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c07-wire-bin-dump (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------

def draw_mini_plush(cv: Canvas, x: int, y: int, ramp: str) -> None:
    """Cute round 6x6 pastel plushie peeking out of the bargain dump bin."""
    cv.set(x + 1, y, c(ramp, 4))
    cv.set(x + 4, y, c(ramp, 3))
    cv.rect(x + 1, y + 1, x + 4, y + 4, c(ramp, 4))
    cv.vline(x, y + 2, y + 3, c(ramp, 5))
    cv.vline(x + 5, y + 2, y + 3, c(ramp, 2))
    cv.set(x + 1, y + 1, c(ramp, 5))
    cv.set(x + 1, y + 2, c("ink", 0))
    cv.set(x + 4, y + 2, c("ink", 0))
    cv.hline(x + 2, x + 3, y + 3, c("white", 6))


def gen_wire_bin_dump() -> Image.Image:
    cv = Canvas(32, 32)
    # Airy ground shadow under open legs & elevated wire basket
    cv.hline(5, 27, 30, c("asphalt", 0))
    cv.hline(7, 25, 29, c("asphalt", 1))
    cv.set(4, 30, c("asphalt", 1))
    cv.set(28, 30, c("asphalt", 1))

    # Back leg casters (depth-offset higher & darker: y=26..27)
    for bx in (6, 25):
        cv.vline(bx, 25, 26, c("steel", 2))
        cv.set(bx, 27, c("kuro", 0))

    # Back top wire rim (y=7, x=4..27)
    cv.hline(4, 27, 7, c("steel", 3))
    cv.hline(5, 26, 8, c("steel", 1))

    # Heaped discounted snacks & plushies mounded inside (y=4..23, x=5..26)
    draw_chip_bag(cv, 6, 6, 5, 7, "orange", c("yellow", 5))
    draw_mini_plush(cv, 11, 4, "pink")
    draw_chip_bag(cv, 17, 5, 5, 7, "blue", c("white", 6))
    draw_mini_plush(cv, 21, 6, "yellow")

    # Lower interior pile (visible through front open chrome wire lattice!)
    cv.rect(5, 12, 26, 23, c("ink", 0))
    draw_chip_bag(cv, 5, 11, 6, 7, "red", c("yellow", 4))
    draw_carton_box(cv, 11, 12, 5, 6, "teal", c("white", 6))
    draw_chip_bag(cv, 16, 11, 5, 7, "green", c("yellow", 5))
    draw_chip_bag(cv, 21, 12, 5, 6, "pink", c("white", 6))
    draw_carton_box(cv, 6, 18, 5, 6, "yellow", c("red", 3))
    draw_chip_bag(cv, 11, 18, 5, 6, "blue", c("yellow", 4))
    draw_carton_box(cv, 16, 18, 5, 6, "orange", c("white", 6))
    draw_chip_bag(cv, 21, 18, 5, 6, "red", c("white", 6))

    # Chrome tubular corner posts (Class C slender 2px metal poles, x=3..4 and x=27..28)
    cv.vline(3, 7, 28, c("steel", 2))
    cv.vline(4, 7, 28, c("steel", 6))
    cv.rect(3, 29, 4, 30, c("kuro", 1))
    cv.vline(27, 7, 28, c("steel", 5))
    cv.vline(28, 7, 28, c("steel", 1))
    cv.rect(27, 29, 28, 30, c("kuro", 0))

    # Front top chrome rail (y=11..12) + elevated bottom basket bar (y=24..25)
    cv.hline(4, 27, 11, c("white", 6))
    cv.hline(4, 27, 12, c("steel", 3))
    cv.hline(4, 27, 24, c("steel", 5))
    cv.hline(4, 27, 25, c("steel", 1))

    # Open chrome wire-mesh grid across front face (y=13..23)
    for wx in range(7, 26, 3):
        cv.vline(wx, 13, 23, c("steel", 5) if wx < 18 else c("steel", 4))
    for wy in (15, 18, 21):
        cv.hline(5, 26, wy, c("steel", 4))
        for wx in range(7, 26, 3):
            cv.set(wx, wy, c("white", 6))

    # Hanging yellow SALE placard clipped on front center mesh (x=10..21, y=13..19)
    cv.box_outline(10, 13, 21, 19, c("yellow", 5), c("orange", 1), fill=c("yellow", 4))
    cv.hline(11, 20, 14, c("red", 3))
    for sx in (12, 14, 16, 19):
        cv.vline(sx, 16, 17, c("red", 2))
    cv.set(17, 17, c("red", 2))
    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c07-magazine-rack-cvs (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------

def draw_mag_cover(cv: Canvas, x: int, y: int, w: int, h: int, ramp: str, masthead: RGBA, motif: RGBA) -> None:
    """Colorful miniature weekly manga / fashion magazine cover."""
    x1 = x + w - 1
    y1 = y + h - 1
    cv.rect(x, y, x1, y1, c(ramp, 4))
    cv.vline(x, y, y1, c(ramp, 5))
    cv.vline(x1, y, y1, c(ramp, 2))
    cv.hline(x + 1, x1 - 1, y + 1, masthead)
    if h >= 5 and w >= 4:
        cv.rect(x + 1, y + 3, x + 2, min(y1 - 1, y + 4), motif)
        cv.set(x1 - 1, y + 3, c("white", 6))


def gen_magazine_rack_cvs() -> Image.Image:
    cv = Canvas(48, 32)
    cv.contact_shadow(3, 45, 30, right_x=46, right_y0=7)

    # Strictly vertical side uprights (x=2..45, y=3..29)
    cv.vline(2, 3, 29, c("steel", 2))
    cv.vline(3, 3, 28, c("coolwhite", 5))
    cv.vline(44, 3, 28, c("coolwhite", 2))
    cv.vline(45, 3, 29, c("steel", 0))

    # Unambiguous Class A 5px flat 3/4 top deck (y=3..7) + 1px front bevel (y=8) + konbini green fascia (y=9)
    cv.hline(3, 44, 3, c("steel", 2))
    cv.rect(3, 4, 44, 7, c("coolwhite", 4))
    cv.hline(3, 43, 4, c("white", 6))
    cv.vline(3, 4, 7, c("white", 6))
    cv.hline(5, 42, 6, c("coolwhite", 3))
    cv.hline(3, 44, 8, c("white", 6))
    cv.hline(3, 44, 9, c("midori", 3))
    cv.hline(19, 28, 9, c("orange", 4))

    cv.rect(4, 10, 43, 27, c("kuro", 0))

    # --- Tier 1 (y=10..16): Upper face-out fashion & weekly manga row ---
    mags_row1 = [
        (5, 5, "pink", c("white", 6), c("red", 2)),
        (11, 5, "yellow", c("red", 3), c("blue", 3)),
        (17, 5, "white", c("blue", 3), c("orange", 4)),
        (23, 5, "teal", c("yellow", 5), c("white", 6)),
        (29, 5, "red", c("yellow", 5), c("kuro", 1)),
        (35, 4, "blue", c("white", 6), c("yellow", 4)),
        (40, 3, "orange", c("white", 6), c("red", 2)),
    ]
    for mx, mw, mramp, mmast, mmotif in mags_row1:
        draw_mag_cover(cv, mx, 10, mw, 6, mramp, mmast, mmotif)
    cv.hline(4, 43, 15, c("glass", 6))
    cv.hline(4, 43, 16, c("steel", 3))

    # --- Tier 2 (y=17..23): Stepped middle manga anthologies & folded newspapers ---
    mags_row2 = [
        (5, 5, "orange", c("kuro", 1), c("yellow", 5)),
        (11, 5, "green", c("white", 6), c("yellow", 4)),
        (17, 6, "cream", c("red", 3), c("cha", 2)),
        (24, 6, "blue", c("yellow", 5), c("white", 6)),
    ]
    for mx, mw, mramp, mmast, mmotif in mags_row2:
        draw_mag_cover(cv, mx, 17, mw, 6, mramp, mmast, mmotif)

    # Folded daily newspapers on right (x=31..42)
    for nx, nmast in ((31, c("blue", 3)), (37, c("red", 3))):
        cv.rect(nx, 17, nx + 5, 22, c("coolwhite", 5))
        cv.vline(nx + 5, 17, 22, c("coolwhite", 3))
        cv.hline(nx + 1, nx + 4, 18, nmast)
        cv.hline(nx + 1, nx + 3, 20, c("steel", 3))
        cv.hline(nx + 1, nx + 4, 21, c("steel", 3))

    cv.hline(4, 43, 22, c("glass", 6))
    cv.hline(4, 43, 23, c("steel", 3))

    # --- Tier 3 (y=24..27): Flat bottom trough with stacked comic bundles ---
    stacks = [
        (5, 8, "white", c("red", 3)),
        (15, 8, "cream", c("blue", 3)),
        (25, 8, "coolwhite", c("green", 3)),
        (35, 8, "white", c("orange", 4)),
    ]
    for sx, sw, sramp, sspine in stacks:
        cv.hline(sx, sx + sw - 1, 24, sspine)
        cv.hline(sx, sx + sw - 1, 25, c(sramp, 5))
        cv.hline(sx, sx + sw - 1, 26, c(sramp, 3))
        cv.hline(sx, sx + sw - 1, 27, c(sramp, 2))

    # Konbini dark-green & charcoal base kickplate (y=28..29)
    cv.hline(3, 44, 28, c("midori", 2))
    cv.hline(3, 44, 29, c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c07-umbrella-bin-cvs (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------

def draw_j_handle(cv: Canvas, x_shaft: int, y_hook: int, col_hi: RGBA, col_lo: RGBA, hook_left: bool = True) -> None:
    """Iconic curved J-hook umbrella handle."""
    dx = -1 if hook_left else 1
    cv.set(x_shaft, y_hook, col_hi)
    cv.set(x_shaft + dx, y_hook, col_hi)
    cv.set(x_shaft + dx, y_hook + 1, col_lo)
    cv.set(x_shaft + dx, y_hook + 2, col_lo)
    cv.vline(x_shaft, y_hook + 1, y_hook + 4, col_hi)


def gen_umbrella_bin_cvs() -> Image.Image:
    cv = Canvas(16, 32)
    cv.hline(3, 13, 30, c("asphalt", 0))
    cv.set(2, 30, c("asphalt", 1))
    cv.set(14, 30, c("asphalt", 1))
    cv.vline(14, 27, 29, c("asphalt", 1))

    # Back half of 3/4 oval chrome top ring (y=12..13, x=2..13)
    cv.hline(3, 12, 12, c("steel", 3))
    cv.set(2, 13, c("steel", 3))
    cv.set(13, 13, c("steel", 2))
    cv.rect(3, 13, 12, 15, c("kuro", 0))

    # 5 Bristling folded vinyl & accent umbrellas inside the 12px-wide bin (x=2..13)
    # 1. Left clear vinyl konbini umbrella (x=4)
    draw_j_handle(cv, 4, 5, c("white", 6), c("coolwhite", 3), hook_left=True)
    cv.vline(4, 8, 25, c("white", 6))
    cv.vline(3, 10, 25, c("glass", 5))

    # 2. Back-left warm wood handle navy umbrella (x=6)
    draw_j_handle(cv, 6, 3, c("cedar", 5), c("wood", 3), hook_left=True)
    cv.vline(6, 7, 25, c("navy", 4))
    cv.vline(5, 11, 25, c("navy", 2))

    # 3. Center clear sky-vinyl konbini umbrella (x=8)
    draw_j_handle(cv, 8, 6, c("white", 6), c("coolwhite", 4), hook_left=False)
    cv.vline(8, 9, 25, c("glass", 6))
    cv.vline(7, 11, 25, c("white", 6))

    # 4. Back-right sunny yellow umbrella (x=10)
    draw_j_handle(cv, 10, 4, c("yellow", 5), c("yellow", 3), hook_left=False)
    cv.vline(10, 7, 25, c("yellow", 4))

    # 5. Right clear vinyl umbrella (x=11..12)
    draw_j_handle(cv, 11, 6, c("coolwhite", 5), c("steel", 3), hook_left=False)
    cv.vline(11, 9, 25, c("white", 6))
    cv.vline(12, 11, 25, c("glass", 4))

    # Airy chrome wire stand frame (x=2..13, y=13..29)
    cv.vline(2, 13, 28, c("steel", 5))
    cv.vline(13, 13, 28, c("steel", 1))
    # Front half of 3/4 oval top rim (y=14..15) closing IN FRONT of umbrella shafts!
    cv.set(2, 14, c("white", 6))
    cv.set(13, 14, c("steel", 3))
    cv.hline(3, 12, 15, c("white", 6))
    cv.hline(3, 12, 16, c("steel", 2))

    # Open vertical chrome divider wires & mid horizontal ring
    cv.vline(5, 16, 25, c("steel", 4))
    cv.vline(10, 16, 25, c("steel", 3))
    cv.hline(3, 12, 23, c("steel", 5))

    # Stainless drip-tray base cup (y=26..28) + rubber feet (y=29)
    cv.hline(2, 13, 26, c("steel", 6))
    cv.rect(2, 27, 13, 28, c("steel", 3))
    cv.vline(2, 27, 28, c("steel", 5))
    cv.vline(13, 27, 28, c("steel", 1))
    cv.hline(3, 12, 28, c("steel", 1))
    cv.rect(3, 29, 4, 29, c("kuro", 1))
    cv.rect(11, 29, 12, 29, c("kuro", 0))

    # Yellow 'RAINY DAY' sign plate clipped onto front rim (x=4..11, y=17..21)
    cv.box_outline(4, 17, 11, 21, c("yellow", 5), c("orange", 2), fill=c("yellow", 4))
    cv.hline(5, 7, 18, c("blue", 3))
    cv.set(6, 19, c("blue", 4))
    cv.hline(8, 10, 19, c("red", 3))
    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c07-candy-checkout-rk (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------

def gen_candy_checkout_rk() -> Image.Image:
    cv = Canvas(32, 32)
    cv.contact_shadow(3, 29, 30, right_x=30, right_y0=8)

    # Strictly vertical compact impulse-buy checkout rack (x=2..29, y=3..29)
    cv.vline(2, 3, 29, c("steel", 2))
    cv.vline(3, 8, 28, c("coolwhite", 5))
    cv.vline(28, 8, 28, c("coolwhite", 2))
    cv.vline(29, 3, 29, c("steel", 0))

    # Class A 5px flat 3/4 top deck (y=3..7) + 1px front bevel (y=8) + crimson impulse header strip (y=9)
    cv.hline(3, 28, 3, c("steel", 2))
    cv.rect(3, 4, 28, 7, c("coolwhite", 4))
    cv.hline(3, 27, 4, c("white", 6))
    cv.vline(3, 4, 7, c("white", 6))
    cv.hline(6, 25, 6, c("coolwhite", 3))
    cv.hline(3, 28, 8, c("white", 6))
    cv.hline(3, 28, 9, c("red", 3))
    cv.hline(12, 19, 9, c("yellow", 4))

    cv.rect(4, 10, 27, 27, c("kuro", 0))

    # --- Step 1 (y=10..14): Blister Gum Packs & Metal Mint Tins ---
    gums = [
        (5, "green", c("white", 6)),
        (8, "blue", c("white", 6)),
        (11, "pink", c("yellow", 5)),
        (14, "white", c("blue", 4)),
    ]
    for gx, gramp, gdot in gums:
        cv.rect(gx, 11, gx + 1, 14, c(gramp, 4))
        cv.set(gx, 11, c(gramp, 5))
        cv.set(gx + 1, 12, gdot)
    cv.vline(17, 10, 14, c("coolwhite", 3))
    for mx, mramp, mhi in ((18, "teal", c("white", 6)), (21, "red", c("yellow", 5)), (24, "blue", c("white", 6))):
        cv.rect(mx, 11, mx + 2, 14, c(mramp, 4))
        cv.hline(mx, mx + 2, 11, c("steel", 6))
        cv.set(mx + 2, 13, c(mramp, 2))
        cv.set(mx + 1, 13, mhi)

    draw_price_rail(cv, 4, 27, 15, c("white", 6), c("coolwhite", 3), c("kuro", 0), [(6, "yellow"), (19, "white")])

    # --- Step 2 (y=18..21): Separated Wrapped Chocolate Bars ---
    chocos = [
        (5, 3, "cha", c("yellow", 4)),
        (9, 4, "red", c("white", 6)),
        (14, 3, "darkwood", c("straw", 4)),
        (18, 4, "orange", c("white", 6)),
        (23, 4, "yellow", c("cha", 2)),
    ]
    for cx, cw, cramp, cband in chocos:
        cv.rect(cx, 18, cx + cw - 1, 21, c(cramp, 3))
        cv.hline(cx, cx + cw - 1, 18, c(cramp, 4))
        cv.set(cx + cw - 1, 20, c(cramp, 1))
        cv.hline(cx + 1, max(cx + 1, cx + cw - 2), 19, cband)

    draw_price_rail(cv, 4, 27, 22, c("white", 6), c("coolwhite", 3), c("kuro", 0), [(8, "red"), (21, "yellow")])

    # --- Step 3 (y=25..27): Colorful Gummy & Candy Pouches in cubbies ---
    for px0, pramp in ((5, "pink"), (9, "yellow"), (13, "teal"), (17, "orange"), (21, "blue"), (24, "green")):
        cv.rect(px0, 25, px0 + 2, 27, c(pramp, 4))
        cv.set(px0, 25, c("white", 6))
        cv.set(px0 + 2, 27, c(pramp, 2))

    cv.hline(3, 28, 28, c("ibushi", 3))
    cv.hline(2, 29, 29, c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c07-parcel-kiosk-cvs (2x3 = 32x48, Class B)
# ---------------------------------------------------------------------------

def gen_parcel_kiosk_cvs() -> Image.Image:
    """Form-Class B: Deep 7px 3/4 lower weighing/printer console + ultra-slim 1-2px touchscreen upper unit."""
    cv = Canvas(32, 48)
    cv.contact_shadow(4, 28, 46, right_x=29, right_y0=22)

    # --- Upper Unit (Class B Slim Touchscreen + Scanner Module, y=4..20) ---
    # Physical slimness rule: 1px top metallic rim + 1px dark bezel (NO 5px chunky CRT block!)
    cv.hline(5, 19, 4, c("steel", 5))
    cv.box_outline(5, 5, 19, 19, c("kuro", 2), c("kuro", 0), fill=c("glass", 5))
    cv.hline(6, 18, 6, c("green", 3))
    cv.set(7, 6, c("white", 6))
    cv.rect(6, 7, 18, 18, c("glass", 6))
    # Touchscreen UI cards + parcel icon + CTA buttons
    cv.rect(7, 8, 12, 12, c("white", 6))
    cv.hline(8, 11, 9, c("blue", 3))
    cv.hline(8, 10, 11, c("steel", 4))
    cv.rect(14, 8, 17, 12, c("white", 5))
    cv.rect(15, 9, 16, 11, c("cedar", 4))
    cv.rect(7, 14, 12, 17, c("green", 4))
    cv.hline(8, 11, 15, c("white", 6))
    cv.rect(14, 14, 17, 17, c("orange", 4))
    cv.hline(15, 16, 15, c("white", 6))
    # Slim neck stand connecting screen cleanly to lower console
    cv.rect(10, 20, 14, 21, c("steel", 3))
    cv.vline(10, 20, 21, c("steel", 5))

    # Slim side barcode/QR scanner pod seated flush onto the y=21 console deck (x=20..26, y=10..20)
    cv.hline(20, 26, 10, c("white", 6))
    cv.hline(20, 26, 11, c("coolwhite", 4))
    cv.box_outline(20, 12, 26, 20, c("coolwhite", 5), c("steel", 1), fill=c("coolwhite", 3))
    cv.rect(21, 13, 25, 16, c("kuro", 0))
    cv.hline(22, 24, 14, c("red", 4))
    cv.set(23, 15, c("red", 5))
    cv.set(22, 18, c("green", 5))

    # --- Lower Console & Weighing Scale Base (Class B 7px Deep 3/4 Deck: y=21..27, x=3..28) ---
    cv.vline(3, 21, 45, c("steel", 2))
    cv.vline(28, 21, 45, c("steel", 0))
    cv.hline(4, 27, 21, c("steel", 3))
    cv.rect(4, 22, 27, 26, c("coolwhite", 4))
    cv.hline(4, 27, 27, c("white", 6))

    # Left half of 3/4 deck (x=4..17, y=21..26): Brushed stainless-steel digital weighing scale platter!
    cv.box_outline(4, 21, 17, 26, c("white", 6), c("steel", 2), fill=c("steel", 5))
    cv.hline(5, 16, 22, c("steel", 6))
    for sx, sy in ((5, 22), (16, 22), (5, 25), (16, 25)):
        cv.set(sx, sy, c("steel", 3))

    # Compact taped cardboard parcel box (x=8..13, y=19..24) being weighed right on the scale platter!
    cv.hline(8, 13, 19, c("cedar", 5))
    cv.hline(8, 13, 20, c("cedar", 4))
    cv.hline(10, 11, 19, c("cream", 6))  # Packing tape strip across top of box
    cv.hline(10, 11, 20, c("cream", 5))
    cv.rect(8, 21, 13, 24, c("cedar", 3))
    cv.vline(8, 21, 24, c("cedar", 4))
    cv.vline(13, 21, 24, c("wood", 2))
    cv.vline(10, 21, 22, c("cream", 5))  # Tape flap on front
    cv.hline(14, 15, 24, c("steel", 3))  # Box shadow on stainless scale platter

    # Right half of 3/4 deck (x=18..27, y=22..26): Digital weight LED readout + thermal shipping label printer
    cv.rect(19, 22, 26, 23, c("kuro", 0))
    cv.set(20, 22, c("green", 5))
    cv.set(22, 22, c("green", 5))
    cv.set(24, 22, c("green", 4))
    cv.hline(19, 26, 25, c("kuro", 1))

    # --- Front Vertical Cabinet Body (y=28..45, x=4..27) ---
    cv.hline(4, 27, 28, c("steel", 2))
    # Printed white adhesive barcode label dispensing out over the counter lip (x=20..25, y=25..29)
    cv.rect(20, 25, 25, 29, c("white", 6))
    cv.vline(25, 25, 29, c("coolwhite", 3))
    cv.hline(21, 24, 26, c("kuro", 2))
    cv.hline(21, 23, 28, c("red", 3))

    cv.rect(4, 29, 27, 43, c("coolwhite", 4))
    cv.vline(4, 29, 43, c("white", 5))
    cv.vline(27, 29, 43, c("coolwhite", 2))

    # CVS Parcel green & orange brand livery stripe across front (y=30..32)
    cv.rect(5, 30, 26, 32, c("green", 3))
    cv.hline(5, 18, 30, c("green", 4))
    cv.rect(7, 30, 10, 32, c("orange", 4))
    cv.hline(8, 9, 31, c("white", 6))

    # Lower cabinet storage door + envelope pocket & handle (y=34..43)
    cv.box_outline(6, 34, 25, 42, c("coolwhite", 2), c("white", 5), fill=c("coolwhite", 3))
    cv.vline(23, 36, 39, c("steel", 2))
    cv.vline(22, 36, 39, c("white", 5))
    cv.rect(8, 36, 15, 40, c("coolwhite", 5))
    cv.hline(8, 15, 36, c("green", 4))
    cv.hline(9, 14, 38, c("steel", 4))

    cv.hline(4, 27, 44, c("kuro", 2))
    cv.hline(3, 28, 45, c("kuro", 0))
    return cv.im


# ---------------------------------------------------------------------------
# Manifest & Labeled 4x QA Contact Sheet
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, str, int, int, str, Callable[[], Image.Image]]] = [
    ("mo2k-c07-gondola-snacks", "gondola-snacks", 3, 3, "A", gen_gondola_snacks),
    ("mo2k-c07-gondola-ramen", "gondola-ramen", 3, 3, "A", gen_gondola_ramen),
    ("mo2k-c07-gondola-daily", "gondola-daily", 3, 3, "A", gen_gondola_daily),
    ("mo2k-c07-gondola-liquor", "gondola-liquor", 3, 3, "A", gen_gondola_liquor),
    ("mo2k-c07-endcap-promo-1p1", "endcap-promo-1p1", 2, 3, "A", gen_endcap_promo_1p1),
    ("mo2k-c07-wire-bin-dump", "wire-bin-dump", 2, 2, "C", gen_wire_bin_dump),
    ("mo2k-c07-magazine-rack-cvs", "magazine-rack-cvs", 3, 2, "A", gen_magazine_rack_cvs),
    ("mo2k-c07-umbrella-bin-cvs", "umbrella-bin-cvs", 1, 2, "C", gen_umbrella_bin_cvs),
    ("mo2k-c07-candy-checkout-rk", "candy-checkout-rk", 2, 2, "A", gen_candy_checkout_rk),
    ("mo2k-c07-parcel-kiosk-cvs", "parcel-kiosk-cvs", 2, 3, "B", gen_parcel_kiosk_cvs),
]


def build_preview_4x(rendered: list[tuple[str, str, int, int, str, Image.Image]]) -> Image.Image:
    cols, rows = 5, 2
    card_w, card_h = 240, 256
    pad = 16
    header_h = 40
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    bg = (28, 30, 38, 255)
    card_bg = (40, 43, 54, 255)
    card_border = (72, 77, 94, 255)
    chk_a = (50, 54, 68, 255)
    chk_b = (44, 48, 60, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 13),
        "Modern Objects 2,000 - c07_b02 (CVS & Mart Gondola Shelving 10/10) @ 4x + 1x [fable-city]",
        fill=(230, 234, 242, 255),
        font=font,
    )

    for idx, (full_id, short, tw, th, fcls, im) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx = pad + col_i * (card_w + pad)
        cy = header_h + pad + row_i * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=card_bg, outline=card_border)
        draw.text((cx + 10, cy + 8), f"{idx + 1}. {short}", fill=(236, 240, 248, 255), font=font)

        # 1x thumbnail top-right
        tx = cx + card_w - 10 - im.width
        ty = cy + 8
        sheet.alpha_composite(im, (tx, ty))

        # 4x centered preview with 16px-tile checkerboard
        z = 4
        zw, zh = im.width * z, im.height * z
        zx = cx + (card_w - zw) // 2
        zy = cy + 38 + (card_h - 64 - zh) // 2
        tile_px = 16 * z
        for gy in range(th):
            for gx in range(tw):
                cfill = chk_a if (gx + gy) % 2 == 0 else chk_b
                x0 = zx + gx * tile_px
                y0 = zy + gy * tile_px
                draw.rectangle([x0, y0, x0 + tile_px - 1, y0 + tile_px - 1], fill=cfill)

        zoomed = im.resize((zw, zh), Image.Resampling.NEAREST)
        sheet.alpha_composite(zoomed, (zx, zy))

        meta = f"{tw}x{th} ({im.width}x{im.height}px) [Class {fcls}]"
        draw.text((cx + 10, cy + card_h - 20), meta, fill=(168, 176, 194, 255), font=font)

    return sheet


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_set = {col[:3] for ramp in R.values() for col in ramp}

    rendered: list[tuple[str, str, int, int, str, Image.Image]] = []
    for full_id, short, tw, th, fcls, fn in ITEMS:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{full_id}: size {im.size} != {(tw * 16, th * 16)}"
        pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
        for r_v, g_v, b_v, a_v in pixels:
            assert a_v in (0, 255), f"{full_id}: non-binary alpha {a_v}"
            if a_v == 255:
                assert (r_v, g_v, b_v) != (0, 0, 0), f"{full_id}: pure black pixel"
                assert (r_v, g_v, b_v) in allowed_set, f"{full_id}: off-palette {(r_v, g_v, b_v)}"
        out_path = PIECES_DIR / f"{full_id}.png"
        im.save(out_path, format="PNG")
        rendered.append((full_id, short, tw, th, fcls, im))

    preview = build_preview_4x(rendered)
    preview.save(PREVIEW_PATH, format="PNG")
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and QA sheet {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
