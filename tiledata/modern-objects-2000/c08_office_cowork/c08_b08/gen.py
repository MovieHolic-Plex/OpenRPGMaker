#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c08_b08
(사내 탕비실·오피스 카페·스낵바 10종)

100% locked to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations = 0
- alpha_violations = 0 (binary alpha 0 or 255 only)
- pure_black (#000000) = 0
- Strict Form-Class A 3/4 orthographic perspective (vertical outer walls,
  5-8px horizontal top decks, crisp 1px front bevels, eave shadows, zero trapezoid/isometric)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)

RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols]
    for name, cols in PAL_DATA["ramps"].items()
}
ALLOWED_RGB = {
    c[:3]
    for cols in RAMPS.values()
    for c in cols
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in palette"

TRANSPARENT = (0, 0, 0, 0)


def R(name: str, idx: int) -> tuple[int, int, int, int]:
    ramp = RAMPS[name]
    idx = max(0, min(len(ramp) - 1, idx))
    return ramp[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = c

    def ground_shadow(self, x0: int, x1: int, y_bottom: int, right_ext: int = 1) -> None:
        sh = R("pavement", 0)
        sh_soft = R("asphalt", 1)
        self.hline(x0 + 1, min(self.w - 1, x1 + right_ext), y_bottom, sh)
        if right_ext > 0 and x1 + 1 < self.w:
            self.vline(x1 + 1, max(0, y_bottom - 3), y_bottom, sh_soft)

    def save(self, path: Path) -> None:
        # Final sanity check against palette
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c08-pantry-counter (4x2 = 64x32, Class A)
# Sleek corporate breakroom counter with sink, automatic bean-to-cup coffee
# machine, mug rack, and tea tins
# ---------------------------------------------------------------------------
def gen_pantry_counter() -> Canvas:
    c = Canvas(64, 32)
    x0, x1 = 2, 61

    # Ground shadow
    c.ground_shadow(x0, x1, 31, right_ext=1)

    # Low quartz backsplash lip at rear (y=7..8)
    c.hline(x0, x1, 7, R("coolwhite", 1))
    c.hline(x0 + 1, x1 - 1, 8, R("coolwhite", 3))
    c.set(x0, 8, R("coolwhite", 1))
    c.set(x1, 8, R("coolwhite", 0))

    # 7px deep 3/4 horizontal quartz countertop deck (y=9..15)
    c.rect(x0 + 1, 9, x1 - 1, 14, R("white", 5))
    c.hline(x0 + 1, x1 - 1, 14, R("coolwhite", 5))
    # Subtle warm top-left sheen & quartz speckles on countertop
    c.hline(x0 + 1, x1 - 8, 9, R("white", 6))
    c.rect(x0 + 1, 10, 24, 12, R("white", 6))
    for sx, sy in [(22, 11), (38, 10), (39, 13), (50, 11), (59, 12)]:
        c.set(sx, sy, R("white", 3))
    # 1px crisp front bevel highlight (y=15) & vertical deck side edges
    c.hline(x0 + 1, x1 - 1, 15, R("white", 6))
    c.vline(x0, 9, 15, R("coolwhite", 1))
    c.vline(x1, 9, 15, R("coolwhite", 0))

    # 1px eave shadow under counter lip (y=16)
    c.hline(x0 + 1, x1 - 1, 16, R("coolwhite", 1))
    c.set(x0, 16, R("cedar", 0))
    c.set(x1, 16, R("cedar", 0))

    # Front cabinetry elevation (y=17..30): warm Scandinavian birch/oak + slate kickplate
    c.rect(x0 + 1, 17, x1 - 1, 28, R("cedar", 4))
    c.vline(x0, 17, 29, R("cedar", 0))
    c.vline(x1, 17, 29, R("cedar", 0))
    # Left highlight column & right shade column
    c.vline(x0 + 1, 17, 28, R("cedar", 5))
    c.vline(x1 - 1, 17, 28, R("cedar", 3))

    # Upper drawer band (y=17..20)
    c.hline(x0 + 1, x1 - 1, 17, R("cedar", 5))
    c.hline(x0 + 1, x1 - 1, 20, R("cedar", 1))
    # 4 modular bays across width: [3..16], [18..31], [32..45], [47..60]
    for split_x in (17, 31, 46):
        c.vline(split_x, 17, 28, R("cedar", 1))
        if split_x + 1 < x1:
            c.vline(split_x + 1, 18, 19, R("cedar", 5))
            c.vline(split_x + 1, 21, 28, R("cedar", 5))

    # Sleek brushed steel drawer & door handles
    for hx0, hx1 in [(7, 12), (22, 27), (36, 41), (51, 56)]:
        c.hline(hx0, hx1, 18, R("steel", 5))
        c.set(hx0, 19, R("steel", 2))
        c.set(hx1, 19, R("steel", 2))
    # Lower cabinet doors grain + subtle vertical pulls
    for door_x0, door_x1 in [(4, 16), (18, 30), (32, 45), (47, 59)]:
        c.hline(door_x0, door_x1, 21, R("cedar", 5))
        c.hline(door_x0, door_x1, 28, R("cedar", 2))
        # Subtle warm wood grain streaks
        c.hline(door_x0 + 2, door_x0 + 6, 23, R("cedar", 5))
        c.hline(door_x0 + 4, door_x1 - 2, 25, R("cedar", 3))
        c.hline(door_x0 + 1, door_x0 + 5, 27, R("cedar", 3))
    for px_h in (15, 20, 44, 49):
        c.vline(px_h, 22, 25, R("steel", 5))
        c.set(px_h, 26, R("steel", 2))

    # Recessed charcoal kickplate (y=29..30)
    c.rect(x0, 29, x1, 30, R("kuro", 1))
    c.hline(x0 + 1, x1 - 1, 29, R("kuro", 0))

    # --- Prop A: Undermount stainless sink + gooseneck faucet (x=5..21) ---
    c.frame(5, 10, 18, 14, R("steel", 2))
    c.hline(6, 17, 10, R("steel", 1))
    c.rect(6, 11, 17, 13, R("steel", 4))
    c.hline(6, 12, 11, R("steel", 3))
    c.hline(12, 17, 13, R("steel", 5))
    # Drain & water glint
    c.rect(11, 12, 12, 12, R("steel", 1))
    c.hline(8, 10, 12, R("glass", 5))
    # Arched chrome gooseneck faucet rising from x=12, y=9
    c.rect(11, 8, 13, 9, R("steel", 3))
    c.vline(12, 4, 8, R("steel", 5))
    c.vline(11, 4, 7, R("steel", 2))
    c.hline(12, 15, 3, R("steel", 6))
    c.hline(12, 15, 4, R("steel", 4))
    c.set(15, 4, R("steel", 5))
    c.set(15, 5, R("steel", 2))
    c.set(15, 7, R("glass", 5))  # water droplet glint
    # Green liquid soap pump (x=19..21, y=6..11)
    c.rect(19, 8, 21, 11, R("teal", 3))
    c.vline(19, 8, 10, R("teal", 5))
    c.set(20, 7, R("steel", 5))
    c.hline(19, 20, 6, R("steel", 6))

    # --- Prop B: Automatic bean-to-cup espresso machine (x=24..37, y=1..13) ---
    # Drop shadow on deck
    c.hline(25, 38, 14, R("coolwhite", 2))
    c.vline(38, 9, 14, R("coolwhite", 2))
    # Machine 3/4 top & smoked bean hopper (y=1..5)
    c.rect(24, 2, 37, 5, R("kuro", 2))
    c.frame(24, 2, 37, 13, R("kuro", 0))
    # Twin bean hoppers on top
    c.rect(25, 1, 30, 3, R("wood", 2))
    c.rect(31, 1, 36, 3, R("wood", 2))
    c.hline(25, 30, 1, R("steel", 4))
    c.hline(31, 36, 1, R("steel", 4))
    for bx, by in [(26, 2), (28, 3), (32, 2), (34, 3)]:
        c.set(bx, by, R("wood", 5))
    c.hline(25, 36, 5, R("steel", 5))  # machine top front bevel
    # Brushed steel & charcoal front fascia (y=6..13)
    c.rect(25, 6, 36, 8, R("steel", 4))
    c.hline(25, 30, 6, R("steel", 6))
    # Glowing touch screen + indicators
    c.rect(29, 6, 33, 8, R("kuro", 1))
    c.rect(30, 7, 32, 7, R("glass", 5))
    c.set(26, 7, R("green", 4))
    c.set(27, 7, R("orange", 4))
    c.set(35, 7, R("steel", 6))
    # Recessed dark brew alcove (y=9..12) + white cup + drip grate (y=13)
    c.rect(25, 9, 36, 12, R("kuro", 1))
    c.rect(29, 9, 32, 10, R("steel", 4))  # dual nozzle
    c.rect(30, 10, 32, 12, R("white", 6))  # espresso mug
    c.set(32, 11, R("white", 3))
    c.set(30, 10, R("wood", 4))  # crema
    c.hline(25, 36, 13, R("steel", 4))
    for gx in range(26, 36, 2):
        c.set(gx, 13, R("steel", 1))

    # --- Prop C: 2-tier wooden mug rack (x=40..49, y=3..13) ---
    c.hline(41, 50, 14, R("coolwhite", 2))
    c.frame(40, 4, 49, 13, R("wood", 2))
    c.hline(40, 49, 3, R("cedar", 5))
    c.hline(40, 49, 4, R("cedar", 6))
    c.rect(41, 5, 48, 8, R("wood", 1))
    c.hline(40, 49, 8, R("cedar", 4))
    c.rect(41, 9, 48, 12, R("wood", 1))
    c.hline(40, 49, 13, R("cedar", 4))
    # Colorful ceramic mugs inside shelves
    # Upper row: coral red & sunny yellow mugs
    c.rect(41, 5, 43, 7, R("red", 4))
    c.set(41, 5, R("red", 5))
    c.rect(45, 5, 47, 7, R("yellow", 4))
    c.set(45, 5, R("yellow", 5))
    # Lower row: teal & white mugs
    c.rect(41, 10, 43, 12, R("teal", 4))
    c.set(41, 10, R("teal", 5))
    c.rect(45, 10, 47, 12, R("white", 5))
    c.set(45, 10, R("white", 6))

    # --- Prop D: Gourmet tea tins staggered in 3/4 depth (x=51..59) ---
    # Back-left matcha green tin (x=51..53, y=6..11)
    c.rect(51, 7, 53, 11, R("green", 3))
    c.vline(51, 7, 11, R("green", 4))
    c.hline(51, 53, 6, R("yellow", 4))  # brass lid
    c.set(52, 9, R("cream", 5))  # label
    # Back-right Earl Grey navy tin (x=56..58, y=6..11)
    c.rect(56, 7, 58, 11, R("navy", 3))
    c.vline(56, 7, 11, R("navy", 4))
    c.hline(56, 58, 6, R("yellow", 4))
    c.set(57, 9, R("cream", 5))
    # Front-center berry pink tin (x=53..56, y=8..13)
    c.rect(53, 9, 56, 13, R("pink", 3))
    c.vline(53, 9, 13, R("pink", 4))
    c.hline(53, 56, 8, R("yellow", 5))
    c.rect(54, 10, 55, 11, R("white", 6))
    c.hline(53, 57, 14, R("coolwhite", 2))

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c08-water-purifier-st (1x3 = 16x48, Class A)
# Slim white-and-silver office floor-standing hot/cold water dispenser
# with glowing blue/red taps and paper cup holder
# ---------------------------------------------------------------------------
def gen_water_purifier_st() -> Canvas:
    c = Canvas(16, 48)
    x0, x1 = 2, 13

    # Ground shadow
    c.ground_shadow(x0, x1, 47, right_ext=1)

    # Outer outline (coolwhite/steel material outline — never black)
    c.rect(x0, 3, x1, 46, R("coolwhite", 0))

    # 6px deep parallel rectangular 3/4 top deck (y=3..8)
    c.rect(x0 + 1, 4, x1 - 1, 7, R("coolwhite", 5))
    c.hline(x0 + 1, x1 - 3, 4, R("white", 5))
    # Subtle circular filter service cap on top deck
    c.hline(6, 9, 5, R("coolwhite", 3))
    c.hline(6, 9, 6, R("coolwhite", 4))
    # Crisp 1px front bevel highlight (y=8) + 1px eave shadow (y=9)
    c.hline(x0 + 1, x1 - 1, 8, R("white", 6))
    c.hline(x0 + 1, x1 - 1, 9, R("coolwhite", 1))

    # Upper silver/charcoal control fascia (y=10..15)
    c.rect(x0 + 1, 10, x1 - 1, 15, R("white", 5))
    c.vline(x0 + 1, 10, 44, R("white", 6))
    c.vline(x1 - 1, 10, 44, R("coolwhite", 3))
    # Dark glass LED indicator bar
    c.rect(4, 11, 11, 14, R("kuro", 1))
    c.set(5, 12, R("red", 4))     # Hot indicator
    c.set(6, 12, R("red", 5))
    c.set(8, 12, R("green", 4))   # Pure/Eco indicator
    c.set(10, 12, R("blue", 4))   # Cold/Ice indicator
    c.set(10, 13, R("glass", 6))

    # Tall recessed dispensing alcove (x=4..11, y=16..26)
    c.rect(4, 16, 11, 26, R("kuro", 1))
    c.hline(4, 11, 16, R("kuro", 0))
    c.vline(4, 16, 25, R("kuro", 0))
    c.rect(5, 17, 10, 23, R("kuro", 2))
    # Glowing Red Hot tap (left) & Blue Cold tap (right) + silver ice chute (center)
    c.rect(5, 17, 6, 19, R("red", 4))
    c.set(5, 17, R("red", 5))
    c.rect(7, 17, 8, 18, R("steel", 5))
    c.rect(9, 17, 10, 19, R("blue", 4))
    c.set(9, 17, R("glass", 6))
    # Clear water cup sitting on drip grille being filled
    c.rect(8, 21, 10, 23, R("glass", 5))
    c.set(8, 21, R("white", 6))
    c.set(9, 20, R("glass", 6))  # stream glint
    # Brushed stainless drip tray grille (y=24..26)
    c.hline(4, 11, 24, R("steel", 5))
    c.hline(4, 11, 25, R("steel", 3))
    for gx in (5, 7, 9):
        c.set(gx, 25, R("kuro", 1))
    c.hline(4, 11, 26, R("steel", 2))

    # Lower white cabinet body (y=27..44)
    c.rect(x0 + 1, 27, x1 - 1, 44, R("white", 5))
    c.vline(x0 + 1, 27, 44, R("white", 6))
    c.vline(x1 - 1, 27, 44, R("coolwhite", 3))
    c.hline(x0 + 1, x1 - 1, 27, R("coolwhite", 3))
    c.hline(x0 + 1, x1 - 1, 28, R("white", 6))
    # Silver brand emblem on left
    c.rect(4, 30, 6, 31, R("steel", 4))
    c.set(4, 30, R("steel", 6))
    # Integrated clear vertical paper-cup dispenser tube (x=8..11, y=29..41)
    c.frame(8, 29, 11, 40, R("steel", 3))
    c.rect(9, 30, 10, 39, R("glass", 4))
    # Stacked white paper cup rims visible through clear window
    for cy in (31, 33, 35, 37, 39):
        c.set(9, cy, R("white", 6))
        c.set(10, cy, R("coolwhite", 4))
    # Cup pull-down collar & peeking white cup cone at bottom
    c.hline(8, 11, 40, R("steel", 4))
    c.rect(9, 41, 10, 42, R("white", 6))

    # Dark steel base kickplate (y=45..46)
    c.rect(x0, 45, x1, 46, R("kuro", 2))
    c.hline(x0 + 1, x1 - 1, 45, R("steel", 2))
    c.hline(x0, x1, 46, R("kuro", 0))

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c08-office-snack-wall (3x3 = 48x48, Class A)
# Generous wooden startup pantry rack stocked with colorful cereal dispensers,
# snack bars, cup noodles, and fruit basket
# ---------------------------------------------------------------------------
def gen_office_snack_wall() -> Canvas:
    c = Canvas(48, 48)
    x0, x1 = 2, 45

    # Ground shadow
    c.ground_shadow(x0, x1, 47, right_ext=1)

    # Outer wooden rack silhouette (strictly vertical walls x=2..45)
    c.rect(x0, 2, x1, 46, R("wood", 0))

    # 7px deep 3/4 top wooden deck (y=2..8, matching view34-pairs RIGHT bookshelf!)
    c.rect(x0 + 1, 3, x1 - 1, 7, R("cedar", 5))
    c.hline(x0 + 1, x1 - 1, 3, R("cedar", 6))
    c.rect(x0 + 1, 4, 24, 5, R("cedar", 6))
    # Natural wood grain accents on top deck
    for gx, gy in [(9, 5), (10, 5), (21, 6), (22, 6), (34, 4), (35, 4), (39, 6)]:
        c.set(gx, gy, R("cedar", 4))
    # Crisp 1px front bevel highlight (y=8) + 1px eave shadow (y=9)
    c.hline(x0 + 1, x1 - 1, 8, R("cedar", 6))
    c.hline(x0 + 1, x1 - 1, 9, R("wood", 2))

    # Left & right vertical wooden side stiles (2px thick inside 1px outline)
    c.rect(x0 + 1, 9, x0 + 2, 44, R("cedar", 5))
    c.vline(x0 + 2, 9, 44, R("cedar", 3))
    c.rect(x1 - 2, 9, x1 - 1, 44, R("cedar", 4))
    c.vline(x1 - 2, 9, 44, R("cedar", 2))

    # Dark recessed wooden back panel across all 3 bays (x=5..42, y=10..43)
    c.rect(5, 10, 42, 43, R("wood", 1))
    # Subtle vertical tongue-and-groove plank lines on back wall
    for bx in range(11, 42, 6):
        c.vline(bx, 10, 43, R("darkwood", 1))

    # Horizontal shelves at y=20..21 and y=32..33 + bottom plinth y=44..46
    for sy in (20, 32):
        c.hline(5, 42, sy, R("cedar", 5))
        c.hline(5, 42, sy + 1, R("cedar", 3))
        c.hline(5, 42, sy + 2, R("darkwood", 1))  # under-shelf shadow

    # Center vertical divider in Bays 2 & 3 for robust startup pantry structure
    c.vline(24, 22, 31, R("cedar", 3))
    c.vline(25, 22, 31, R("cedar", 4))

    # Base plinth (y=44..46)
    c.hline(x0 + 1, x1 - 1, 44, R("cedar", 5))
    c.hline(x0 + 1, x1 - 1, 45, R("cedar", 3))
    c.hline(x0, x1, 46, R("wood", 0))

    # === BAY 1 (y=10..19): 3 Clear Cereal Dispensers + Woven Fruit Basket ===
    cereal_specs = [
        (7, "yellow", 4, 5),   # Golden cornflakes
        (13, "wood", 4, 6),    # Choco puffs
        (19, "pink", 3, 5),    # Berry granola
    ]
    for cx0, ramp, c_lo, c_hi in cereal_specs:
        # Dark top lid
        c.hline(cx0, cx0 + 3, 10, R("kuro", 2))
        c.set(cx0 + 1, 10, R("steel", 4))
        # Clear upper glass + cereal fill
        c.rect(cx0, 11, cx0 + 3, 12, R("glass", 4))
        c.set(cx0, 11, R("white", 6))
        c.rect(cx0, 13, cx0 + 3, 16, R(ramp, c_lo))
        c.vline(cx0, 13, 16, R(ramp, c_hi))
        c.set(cx0 + 2, 14, R(ramp, c_hi))
        # Silver funnel & turn-knob + stand
        c.hline(cx0, cx0 + 3, 17, R("steel", 4))
        c.rect(cx0 + 1, 18, cx0 + 2, 18, R("steel", 6))  # turn paddle
        c.hline(cx0, cx0 + 3, 19, R("kuro", 2))

    # Woven rattan fruit basket overflowing with apples, bananas & limes (x=27..40, y=12..19)
    # Fruit pile above basket rim (y=12..15)
    # Red apples
    c.rect(28, 13, 30, 15, R("red", 4))
    c.set(28, 13, R("red", 5))
    c.rect(31, 14, 33, 15, R("red", 3))
    c.set(32, 14, R("red", 5))
    # Golden bananas curving on right
    c.hline(34, 38, 13, R("yellow", 5))
    c.hline(35, 39, 14, R("yellow", 4))
    c.set(39, 13, R("wood", 3))
    # Green pears/apples
    c.rect(33, 12, 35, 13, R("green", 4))
    c.set(33, 12, R("green", 5))
    c.rect(37, 14, 39, 15, R("orange", 4))
    # Woven straw basket body (y=15..19)
    c.hline(27, 40, 15, R("straw", 5))
    c.rect(28, 16, 39, 19, R("straw", 3))
    c.hline(28, 39, 16, R("straw", 4))
    for wx in range(29, 39, 2):
        c.set(wx, 17, R("straw", 5))
        c.set(wx + 1, 18, R("straw", 2))
    c.hline(29, 38, 19, R("straw", 1))

    # === BAY 2 (y=22..31): Colorful Snack Bar Caddies (Left) + Cup Noodles Pyramid (Right) ===
    # Left (x=6..23): 3 open display boxes filled with upright protein/granola bars
    bar_boxes = [
        (6, 10, "orange"),
        (12, 16, "blue"),
        (18, 22, "teal"),
    ]
    for bx0, bx1, bramp in bar_boxes:
        # Upright snack bar wrappers sticking out (y=24..27)
        c.rect(bx0, 24, bx1, 27, R(bramp, 4))
        for sx in range(bx0, bx1 + 1, 2):
            c.vline(sx, 24, 27, R(bramp, 5))
            c.set(sx, 25, R("white", 6))
        # Cardboard display caddy front (y=28..31)
        c.rect(bx0, 28, bx1, 31, R("cream", 4))
        c.hline(bx0, bx1, 28, R("cream", 6))
        c.hline(bx0 + 1, bx1 - 1, 30, R(bramp, 3))

    # Right (x=27..41): Stacked instant cup noodles (2 tiers!)
    # Bottom row of 4 tapered noodle cups (y=27..31)
    cup_x = [(27, "red"), (31, "blue"), (35, "red"), (39, "yellow")]
    for nx, nramp in cup_x:
        c.hline(nx, nx + 2, 27, R("white", 6))       # paper lid
        c.rect(nx, 28, nx + 2, 31, R(nramp, 4))
        c.set(nx, 28, R(nramp, 5))
        c.hline(nx, nx + 2, 29, R("white", 5))       # label stripe
    # Upper stacked row of 3 noodle cups (y=23..26)
    top_cups = [(29, "red"), (33, "orange"), (37, "blue")]
    for nx, nramp in top_cups:
        c.hline(nx, nx + 2, 23, R("white", 6))
        c.rect(nx, 24, nx + 2, 26, R(nramp, 4))
        c.set(nx, 24, R(nramp, 5))
        c.set(nx + 1, 25, R("white", 6))

    # === BAY 3 (y=34..43): Puffy Chip Bags + Pretzel Jar + Birch Storage Crate ===
    # Puffy chip bags standing in left wire basket (x=6..18, y=35..43)
    chips = [(6, "yellow"), (9, "green"), (12, "red"), (15, "blue")]
    for cxp, cramp in chips:
        c.rect(cxp, 35, cxp + 2, 41, R(cramp, 4))
        c.vline(cxp, 35, 41, R(cramp, 5))
        c.set(cxp + 1, 37, R("white", 6))
    # Wire basket rim in front of chips (y=40..43)
    c.hline(6, 18, 40, R("steel", 5))
    c.hline(6, 18, 43, R("steel", 3))
    for wx in range(6, 19, 3):
        c.vline(wx, 40, 43, R("steel", 4))

    # Clear cookie/pretzel jar in middle (x=20..26, y=35..43)
    c.hline(21, 25, 35, R("cedar", 5))  # cork/wood lid
    c.rect(20, 36, 26, 43, R("glass", 4))
    c.vline(20, 36, 43, R("white", 6))
    c.rect(21, 38, 25, 42, R("floorwood", 4))  # golden cookies/pretzels
    c.set(22, 39, R("floorwood", 5))
    c.set(24, 41, R("floorwood", 5))

    # Birch snack refill crate on right (x=28..41, y=36..43)
    c.rect(28, 36, 41, 43, R("cedar", 4))
    c.hline(28, 41, 36, R("cedar", 6))
    c.vline(28, 36, 43, R("cedar", 5))
    c.vline(41, 36, 43, R("cedar", 2))
    c.hline(28, 41, 39, R("cedar", 2))  # slat line
    c.rect(33, 37, 36, 38, R("wood", 1))  # cutout carry handle
    # Bottled sparkling waters peeking above crate (y=34..35)
    for bx, br in [(30, "teal"), (33, "pink"), (36, "blue"), (39, "green")]:
        c.rect(bx, 34, bx + 1, 35, R(br, 4))

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c08-office-fridge-gl (2x3 = 32x48, Class A)
# Illuminated single-door glass breakroom beverage cooler stocked with
# cold brew cans, sparkling water, and milk
# ---------------------------------------------------------------------------
def gen_office_fridge_gl() -> Canvas:
    c = Canvas(32, 48)
    x0, x1 = 3, 28

    # Ground shadow
    c.ground_shadow(x0, x1, 47, right_ext=1)

    # Outer commercial steel silhouette (strictly vertical x=3..28)
    c.rect(x0, 2, x1, 46, R("kuro", 0))

    # 7px deep parallel rectangular 3/4 top roof deck (y=2..8)
    c.rect(x0 + 1, 3, x1 - 1, 7, R("steel", 4))
    c.hline(x0 + 1, x1 - 4, 3, R("steel", 5))
    c.rect(x0 + 1, 4, 16, 6, R("steel", 5))
    # Subtle rear top condenser seam
    c.hline(7, 24, 4, R("steel", 3))
    # Crisp 1px front bevel highlight (y=8) + 1px eave shadow (y=9)
    c.hline(x0 + 1, x1 - 1, 8, R("steel", 6))
    c.hline(x0 + 1, x1 - 1, 9, R("kuro", 1))

    # Illuminated top header lightbox marquee (y=10..13)
    c.rect(x0 + 1, 10, x1 - 1, 13, R("kuro", 2))
    c.rect(6, 11, 25, 12, R("glass", 5))
    c.hline(7, 20, 11, R("white", 6))
    # Minimal cool cafe emblem dots in header
    c.rect(14, 11, 17, 12, R("teal", 3))
    c.set(15, 11, R("teal", 5))

    # Glass door metallic frame (y=14..40)
    c.rect(x0 + 1, 14, x1 - 1, 40, R("steel", 3))
    c.vline(x0 + 1, 14, 40, R("steel", 5))
    c.vline(x1 - 1, 14, 40, R("steel", 2))

    # Illuminated cool-blue interior showcase (x=6..24, y=15..39)
    c.rect(6, 15, 24, 39, R("tile", 2))
    # Bright vertical LED light tubes along inner left & right jambs
    c.vline(6, 15, 39, R("glass", 6))
    c.vline(24, 15, 39, R("glass", 5))
    c.hline(6, 24, 15, R("white", 6))

    # 4 chrome wire shelves at y=20, 26, 32, 38
    for sy in (20, 26, 32, 38):
        c.hline(7, 23, sy, R("steel", 6))

    # Shelf 1 (y=16..19): Cold brew cans (matte charcoal + amber/cream labels)
    cans1 = [(8, "kuro", "orange"), (11, "kuro", "cream"), (14, "wood", "cream"), (17, "kuro", "orange"), (20, "teal", "white")]
    for cx, base_r, lbl_r in cans1:
        c.rect(cx, 16, cx + 1, 19, R(base_r, 2 if base_r == "kuro" else 3))
        c.set(cx, 16, R("steel", 6))
        c.set(cx, 18, R(lbl_r, 5))

    # Shelf 2 (y=21..25): Sparkling water cans (lime green, grapefruit pink, lemon, aqua)
    cans2 = [(8, "green"), (11, "pink"), (14, "teal"), (17, "yellow"), (20, "green")]
    for cx, cramp in cans2:
        c.rect(cx, 22, cx + 1, 25, R(cramp, 4))
        c.set(cx, 22, R("steel", 6))
        c.set(cx, 23, R(cramp, 5))
        c.set(cx + 1, 24, R("white", 6))

    # Shelf 3 (y=27..31): Bottled juices & mineral water
    bottles = [(8, "blue"), (11, "blue"), (14, "orange"), (17, "orange"), (20, "red")]
    for bx, bramp in bottles:
        c.set(bx, 27, R("white", 6))  # bottle cap
        c.rect(bx, 28, bx + 1, 31, R(bramp, 4))
        c.set(bx, 29, R(bramp, 5))
        c.set(bx + 1, 30, R(bramp, 3))

    # Shelf 4 (y=33..37): Fresh milk & oat milk gable-top cartons
    cartons = [(8, "blue"), (12, "teal"), (16, "orange"), (20, "pink")]
    for mx, mramp in cartons:
        c.hline(mx, mx + 2, 33, R(mramp, 4))        # gable roof
        c.rect(mx, 34, mx + 2, 37, R("white", 6))   # white milk carton
        c.vline(mx + 2, 34, 37, R("coolwhite", 4))
        c.hline(mx, mx + 1, 35, R(mramp, 4))        # stripe

    # Subtle diagonal glass reflection glints on door pane
    for gx, gy in [(9, 19), (10, 18), (11, 17), (15, 29), (16, 28), (17, 27)]:
        c.set(gx, gy, R("white", 6))

    # Slim brushed stainless door handle on right stile (x=26, y=22..32)
    c.vline(26, 22, 32, R("steel", 6))
    c.set(25, 22, R("steel", 4))
    c.set(25, 32, R("steel", 4))

    # Lower compressor intake grille (y=41..46)
    c.rect(x0 + 1, 41, x1 - 1, 45, R("kuro", 2))
    for ly in (42, 44):
        c.hline(6, 21, ly, R("kuro", 0))
        c.hline(6, 21, ly + 1, R("steel", 2))
    # Digital blue temp readout & green power LED at bottom-right
    c.rect(23, 42, 25, 43, R("glass", 5))
    c.set(26, 43, R("green", 4))
    c.hline(x0, x1, 46, R("kuro", 0))

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c08-capsule-coffee-st (2x2 = 32x32, Class A)
# Compact breakroom cabinet topped with a sleek capsule espresso maker,
# rainbow capsule carousel, and paper cups
# ---------------------------------------------------------------------------
def gen_capsule_coffee_st() -> Canvas:
    c = Canvas(32, 32)
    x0, x1 = 3, 28

    # Ground shadow
    c.ground_shadow(x0, x1, 31, right_ext=1)

    # Cabinet countertop: 7px deep parallel rectangular 3/4 oak deck (y=10..16)
    c.frame(x0, 10, x1, 30, R("kuro", 0))
    c.rect(x0 + 1, 10, x1 - 1, 15, R("cedar", 5))
    c.hline(x0 + 1, x1 - 1, 10, R("cedar", 6))
    c.hline(x0 + 1, 16, 11, R("cedar", 6))
    c.hline(x0 + 1, x1 - 1, 15, R("cedar", 4))
    # Crisp 1px front bevel highlight (y=16) + 1px eave shadow (y=17)
    c.hline(x0 + 1, x1 - 1, 16, R("cedar", 6))
    c.vline(x0, 10, 16, R("wood", 2))
    c.vline(x1, 10, 16, R("wood", 1))
    c.hline(x0 + 1, x1 - 1, 17, R("kuro", 1))

    # Front sleek slate-navy corporate breakroom cabinet (y=18..29)
    c.rect(x0 + 1, 18, x1 - 1, 28, R("kawara", 2))
    c.vline(x0 + 1, 18, 28, R("kawara", 3))
    c.vline(x1 - 1, 18, 28, R("kawara", 1))
    # Upper pod-organizer drawer (y=18..21)
    c.hline(x0 + 1, x1 - 1, 18, R("kawara", 4))
    c.hline(x0 + 1, x1 - 1, 21, R("kuro", 0))
    c.hline(13, 18, 19, R("steel", 5))  # drawer pull
    # Twin lower cabinet doors (y=22..28)
    c.hline(x0 + 1, x1 - 1, 22, R("kawara", 3))
    c.vline(15, 22, 28, R("kuro", 0))
    c.vline(16, 22, 28, R("kawara", 3))
    c.vline(13, 24, 26, R("steel", 5))
    c.vline(18, 24, 26, R("steel", 5))
    # Kickplate (y=29..30)
    c.rect(x0, 29, x1, 30, R("kuro", 1))
    c.hline(x0, x1, 30, R("kuro", 0))

    # --- Tabletop Prop 1: Sleek Crimson & Chrome Capsule Espresso Maker (x=5..14, y=2..13) ---
    c.hline(6, 15, 14, R("cedar", 3))  # shadow on oak deck
    # Clear water reservoir tank at rear-left (x=5..7, y=3..12)
    c.frame(5, 3, 7, 12, R("glass", 2))
    c.rect(6, 4, 6, 7, R("glass", 4))
    c.rect(6, 8, 6, 11, R("glass", 5))
    c.hline(5, 7, 3, R("kuro", 2))
    # Main espresso maker body (x=7..14, y=2..13)
    c.frame(7, 2, 14, 13, R("red", 0))
    # 3px 3/4 top cap with chrome capsule lever
    c.rect(8, 2, 13, 4, R("red", 4))
    c.hline(8, 13, 4, R("red", 5))
    c.hline(9, 12, 2, R("steel", 6))  # chrome capsule lever
    c.set(10, 3, R("kuro", 1))
    # Front crimson side cheeks + recessed charcoal brew face
    c.vline(8, 5, 12, R("red", 5))
    c.vline(13, 5, 12, R("red", 3))
    c.rect(9, 5, 12, 12, R("kuro", 1))
    c.rect(10, 5, 11, 7, R("steel", 5))  # chrome brew head
    c.set(9, 6, R("green", 4))           # ready button LED
    # White espresso cup sitting on drip tray
    c.rect(10, 9, 11, 11, R("white", 6))
    c.set(12, 10, R("white", 4))
    c.hline(9, 13, 12, R("steel", 4))
    c.hline(8, 13, 13, R("kuro", 2))

    # --- Tabletop Prop 2: Rainbow Capsule Carousel Tower (x=16..20, y=2..13) ---
    c.hline(17, 19, 2, R("steel", 6))   # top finger ring
    c.set(18, 1, R("steel", 5))
    c.rect(16, 3, 20, 12, R("steel", 2))
    c.vline(18, 3, 12, R("steel", 5))   # center chrome spine
    # Jewel-toned Nespresso capsule pods on left & right rails
    left_pods = [(4, "red"), (6, "orange"), (8, "yellow"), (10, "green")]
    right_pods = [(4, "blue"), (6, "pink"), (8, "teal"), (10, "aka")]
    for py, pr in left_pods:
        c.rect(16, py, 17, py + 1, R(pr, 4))
        c.set(16, py, R(pr, 5))
    for py, pr in right_pods:
        c.rect(19, py, 20, py + 1, R(pr, 4))
        c.set(19, py, R(pr, 5))
    c.hline(16, 20, 13, R("steel", 5))  # rotating chrome base
    c.hline(16, 21, 14, R("cedar", 3))

    # --- Tabletop Prop 3: Stacked Paper Cups & Lids (x=22..27, y=4..13) ---
    # Tall stack of white paper cups with kraft sleeves (x=22..24, y=4..13)
    c.hline(22, 24, 4, R("kuro", 2))    # black sip lid on top
    c.rect(22, 5, 24, 13, R("white", 6))
    c.vline(24, 5, 13, R("coolwhite", 3))
    for sy in (7, 9, 11):
        c.hline(22, 24, sy, R("coolwhite", 3))
    c.rect(22, 10, 24, 11, R("cedar", 4))  # kraft sleeve
    # Shorter stack of cups / sugar packets caddy (x=25..27, y=8..13)
    c.rect(25, 10, 27, 13, R("kuro", 2))   # condiment caddy
    c.set(25, 8, R("pink", 4))             # sweetener packet
    c.set(26, 8, R("yellow", 4))           # raw sugar packet
    c.set(27, 8, R("white", 6))            # stir stick
    c.hline(25, 27, 9, R("cream", 5))

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c08-kombucha-tap-off (2x2 = 32x32, Class A)
# Trendy tech-office kegerator counter featuring twin brass taps pouring
# iced cold brew and kombucha
# ---------------------------------------------------------------------------
def gen_kombucha_tap_off() -> Canvas:
    c = Canvas(32, 32)
    x0, x1 = 3, 28

    # Ground shadow
    c.ground_shadow(x0, x1, 31, right_ext=1)

    # Outer silhouette (strictly vertical x=3..28)
    c.rect(x0, 10, x1, 30, R("kuro", 0))

    # 6px deep parallel rectangular 3/4 stainless kegerator deck (y=10..15)
    c.rect(x0 + 1, 10, x1 - 1, 14, R("steel", 4))
    c.hline(x0 + 1, x1 - 1, 10, R("steel", 5))
    c.rect(x0 + 1, 11, 14, 12, R("steel", 5))
    # Crisp 1px front bevel highlight (y=15) + 1px eave shadow (y=16)
    c.hline(x0 + 1, x1 - 1, 15, R("steel", 6))
    c.hline(x0 + 1, x1 - 1, 16, R("kuro", 0))

    # Recessed perforated drip tray on deck (x=9..22, y=12..14)
    c.rect(9, 12, 22, 14, R("steel", 1))
    for gx in range(10, 22, 2):
        c.set(gx, 13, R("steel", 3))

    # Front trendy tech-office kegerator cabinet (y=17..29):
    # Warm vertical oak slat accents on left/right flanking matte charcoal chiller door
    for sx in (4, 6, 25, 27):
        c.vline(sx, 17, 28, R("cedar", 4))
    for sx in (5, 26):
        c.vline(sx, 17, 28, R("wood", 2))
    c.hline(4, 6, 17, R("cedar", 5))
    c.hline(25, 27, 17, R("cedar", 5))

    # Center matte-charcoal refrigerated keg door (x=8..23, y=17..28)
    c.rect(8, 17, 23, 28, R("kuro", 2))
    c.hline(8, 23, 17, R("kuro", 3))
    c.vline(8, 17, 28, R("kuro", 3))
    c.vline(23, 17, 28, R("kuro", 1))
    # Glowing cyan temperature badge ("4°C") + cold brew/kombucha badge icons
    c.rect(10, 19, 13, 20, R("kuro", 0))
    c.set(10, 19, R("teal", 5))
    c.set(11, 19, R("glass", 6))
    c.set(12, 19, R("teal", 4))
    # Brushed brass vertical door handle (x=21, y=19..25)
    c.vline(21, 19, 25, R("yellow", 4))
    c.set(21, 19, R("yellow", 5))
    # Lower chiller louver slots
    c.hline(10, 19, 26, R("kuro", 0))
    c.hline(10, 19, 27, R("steel", 2))
    # Base kickplate (y=29..30)
    c.rect(x0, 29, x1, 30, R("kuro", 1))
    c.hline(x0, x1, 30, R("kuro", 0))

    # --- Twin Brass Draft Tap Tower (x=10..21, y=1..12) ---
    # Central brass pedestal column rising from y=11
    c.hline(14, 17, 11, R("yellow", 2))
    c.rect(14, 4, 17, 10, R("yellow", 3))
    c.vline(15, 4, 10, R("yellow", 5))
    c.vline(14, 4, 10, R("yellow", 4))
    c.vline(17, 4, 10, R("orange", 2))
    # Brass top cap + horizontal T-bar (x=10..21, y=5..6)
    c.hline(14, 17, 3, R("yellow", 5))
    c.rect(10, 5, 21, 6, R("yellow", 4))
    c.hline(10, 21, 5, R("yellow", 5))
    c.hline(10, 21, 6, R("orange", 2))

    # Left Tap: Nitro Cold Brew (dark roast wood/charcoal handle + pouring dark coffee)
    c.rect(11, 1, 12, 4, R("wood", 2))
    c.set(11, 1, R("cream", 5))   # cold brew badge top
    c.set(11, 2, R("wood", 4))
    c.rect(11, 7, 12, 8, R("yellow", 4))  # brass spout
    # Clear glass of iced cold brew sitting on drip tray (x=10..12, y=10..13)
    c.rect(10, 10, 12, 13, R("wood", 2))
    c.hline(10, 12, 10, R("cream", 5))    # nitro foam head!
    c.set(10, 11, R("white", 6))          # glass ice glint
    c.set(11, 9, R("wood", 3))            # pour stream

    # Right Tap: Berry-Ginger Kombucha (vibrant coral-pink handle + fizzy amber-pink glass)
    c.rect(19, 1, 20, 4, R("pink", 4))
    c.set(19, 1, R("green", 4))           # botanical leaf top
    c.set(19, 2, R("pink", 5))
    c.rect(19, 7, 20, 8, R("yellow", 4))  # brass spout
    # Clear glass of fizzy kombucha on drip tray (x=19..21, y=10..13)
    c.rect(19, 10, 21, 13, R("orange", 4))
    c.set(20, 11, R("pink", 4))
    c.set(19, 10, R("white", 6))          # fizz highlight
    c.set(20, 9, R("orange", 5))          # pour stream

    # Mini tabletop chalkboard menu sign on left (x=4..7, y=6..11)
    c.frame(4, 6, 7, 11, R("cedar", 3))
    c.rect(5, 7, 6, 10, R("kuro", 1))
    c.set(5, 8, R("cream", 5))
    c.set(6, 9, R("pink", 4))

    # Fresh lemon/lime garnish bowl on right of deck (x=24..27, y=9..12)
    c.hline(24, 27, 11, R("white", 5))
    c.hline(25, 26, 12, R("coolwhite", 3))
    c.set(25, 10, R("yellow", 5))
    c.set(26, 10, R("green", 4))

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c08-break-table-4p (3x2 = 48x32, Class A)
# Clean white-and-birch office cafeteria table with 4 modern chairs,
# lunchboxes, iced coffees, and napkin dispenser
# ---------------------------------------------------------------------------
def gen_break_table_4p() -> Canvas:
    c = Canvas(48, 32)

    # Under-table & chairs grounded floor shadow (opaque dark pavement/asphalt)
    c.rect(7, 26, 41, 29, R("asphalt", 2))
    c.hline(8, 40, 30, R("pavement", 0))

    # --- 2 North Modern Molded Sage-Teal Chairs (tucked behind table, facing south) ---
    for cx0 in (11, 28):
        cx1 = cx0 + 8
        # Curved molded backrest peeking above tabletop (y=2..6)
        c.hline(cx0 + 1, cx1 - 1, 2, R("teal", 1))
        c.hline(cx0 + 1, cx1 - 1, 3, R("teal", 5))  # 3/4 top rim of backrest
        c.rect(cx0, 4, cx1, 6, R("teal", 3))
        c.vline(cx0, 3, 6, R("teal", 1))
        c.vline(cx1, 3, 6, R("teal", 1))
        c.hline(cx0 + 1, cx1 - 1, 4, R("teal", 4))

    # --- Main Cafeteria Table (strictly rectangular Class A 3/4 slab: x=5..42, y=7..29) ---
    tx0, tx1 = 5, 42
    # Back birch table legs (slightly higher & darker for 3/4 depth)
    c.rect(tx0 + 3, 20, tx0 + 4, 26, R("cedar", 2))
    c.rect(tx1 - 4, 20, tx1 - 3, 26, R("cedar", 2))
    # Front birch table legs (x=6..7 and x=40..41, y=20..29)
    for lx in (tx0 + 1, tx1 - 2):
        c.vline(lx, 20, 29, R("cedar", 5))
        c.vline(lx + 1, 20, 29, R("cedar", 3))
        c.vline(lx - 1 if lx == tx0 + 1 else lx + 2, 20, 29, R("wood", 1))

    # 11px deep parallel rectangular white laminate tabletop (y=7..17)
    c.frame(tx0, 7, tx1, 19, R("coolwhite", 0))
    c.rect(tx0 + 1, 8, tx1 - 1, 16, R("coolwhite", 5))
    c.hline(tx0 + 1, tx1 - 1, 8, R("white", 6))
    c.rect(tx0 + 1, 9, 24, 13, R("white", 5))
    # Crisp 1px bright white front bevel (y=17) + 2px warm birch plywood edge apron (y=18..19)
    c.hline(tx0 + 1, tx1 - 1, 17, R("white", 6))
    c.hline(tx0 + 1, tx1 - 1, 18, R("cedar", 5))
    c.hline(tx0 + 1, tx1 - 1, 19, R("cedar", 3))
    c.vline(tx0, 18, 19, R("wood", 1))
    c.vline(tx1, 18, 19, R("wood", 1))

    # --- Tabletop Props: Bento Lunchboxes, Iced Coffees & Napkin Dispenser ---
    # Left lunch: Japanese/Korean bento box (x=9..16, y=10..15)
    c.frame(9, 10, 16, 15, R("kuro", 1))
    c.rect(10, 11, 12, 14, R("white", 6))     # steamed rice compartment
    c.set(11, 12, R("kuro", 1))               # black sesame dot
    c.rect(13, 11, 15, 12, R("orange", 4))    # salmon/teriyaki main
    c.set(13, 11, R("orange", 5))
    c.rect(13, 13, 15, 14, R("green", 4))     # broccoli salad
    c.set(15, 14, R("red", 4))                # cherry tomato
    # Chopsticks beside bento
    c.hline(10, 15, 16, R("cedar", 4))

    # Center: Brushed steel napkin dispenser (x=22..25, y=8..12)
    c.rect(22, 8, 25, 12, R("steel", 4))
    c.hline(22, 25, 8, R("steel", 6))
    c.rect(23, 9, 24, 11, R("white", 6))      # white folded napkins
    c.hline(22, 25, 13, R("coolwhite", 3))

    # Two clear iced coffees with lids & colorful straws (x=18..20 and x=27..29)
    # Left iced Americano
    c.rect(18, 10, 20, 13, R("wood", 2))
    c.hline(18, 20, 9, R("white", 6))
    c.set(18, 11, R("cream", 5))
    c.set(19, 7, R("green", 4))               # green straw
    c.set(19, 8, R("green", 4))
    # Right iced cafe latte
    c.rect(27, 11, 29, 14, R("cedar", 4))
    c.hline(27, 29, 10, R("white", 6))
    c.set(27, 12, R("white", 6))
    c.set(28, 8, R("orange", 4))              # orange straw
    c.set(28, 9, R("orange", 4))

    # Right lunch: Fresh salad bowl & sandwich tray (x=31..38, y=10..15)
    c.rect(31, 10, 38, 15, R("cedar", 4))
    c.hline(31, 38, 10, R("cedar", 6))
    # Salad bowl
    c.rect(32, 11, 34, 13, R("white", 6))
    c.rect(32, 11, 34, 12, R("foliage", 5))
    c.set(33, 12, R("red", 4))
    # Club sandwich halves
    c.rect(35, 11, 37, 14, R("cream", 5))
    c.set(36, 12, R("orange", 4))
    c.set(36, 13, R("green", 4))

    # --- 2 South Modern Molded Sage-Teal Chairs (facing north, tucked at front) ---
    for cx0 in (11, 28):
        cx1 = cx0 + 8
        # Seat pad peeking left/right ahead of backrest (y=19..22)
        c.rect(cx0, 19, cx1, 22, R("teal", 3))
        # Thick 3/4 molded backrest top bar (y=17..19) + sculpted back shell (y=20..25)
        c.hline(cx0 + 1, cx1 - 1, 16, R("teal", 1))
        c.hline(cx0 + 1, cx1 - 1, 17, R("teal", 5))  # 3/4 top rim thickness
        c.hline(cx0 + 1, cx1 - 1, 18, R("teal", 4))
        c.rect(cx0 + 1, 19, cx1 - 1, 24, R("teal", 3))
        c.vline(cx0, 17, 24, R("teal", 1))
        c.vline(cx1, 17, 24, R("teal", 1))
        c.hline(cx0 + 2, cx1 - 2, 20, R("teal", 4))
        c.hline(cx0 + 1, cx1 - 1, 25, R("teal", 1))
        # 4 birch/steel chair legs (back pair slightly shorter, front pair reaching y=30)
        c.vline(cx0 + 1, 26, 30, R("cedar", 4))
        c.vline(cx1 - 1, 26, 30, R("cedar", 3))
        c.vline(cx0 + 3, 26, 28, R("cedar", 2))
        c.vline(cx1 - 3, 26, 28, R("cedar", 2))

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c08-micro-cabinet-of (2x2 = 32x32, Class A)
# Breakroom cabinet holding twin stainless microwaves, bowl stacks,
# and a pull-out waste bin below
# ---------------------------------------------------------------------------
def gen_micro_cabinet_of() -> Canvas:
    c = Canvas(32, 32)
    x0, x1 = 2, 29

    # Ground shadow
    c.ground_shadow(x0, x1, 31, right_ext=1)

    # Outer cabinet frame (strictly vertical x=2..29)
    c.rect(x0, 5, x1, 30, R("coolwhite", 0))

    # 6px deep parallel rectangular 3/4 warm oak top deck (y=5..10)
    c.rect(x0 + 1, 5, x1 - 1, 9, R("cedar", 5))
    c.hline(x0 + 1, x1 - 1, 5, R("cedar", 6))
    c.hline(x0 + 1, x1 - 1, 9, R("cedar", 4))
    c.vline(x0, 5, 10, R("wood", 2))
    c.vline(x1, 5, 10, R("wood", 1))
    # Crisp 1px front bevel (y=10) + 1px eave shadow (y=11)
    c.hline(x0 + 1, x1 - 1, 10, R("cedar", 6))
    c.hline(x0 + 1, x1 - 1, 11, R("wood", 2))

    # Middle open appliance bay (y=12..19) holding TWIN stainless microwaves
    c.rect(x0 + 1, 12, x1 - 1, 19, R("kuro", 1))

    # Left Microwave (x=4..15, y=12..19) — ACTIVE with glowing warm amber window!
    c.rect(4, 12, 15, 19, R("steel", 4))
    c.hline(4, 15, 12, R("steel", 6))
    c.vline(4, 12, 19, R("steel", 5))
    c.hline(4, 15, 19, R("steel", 2))
    # Glowing amber microwave window (heating lunch bowl inside!)
    c.rect(5, 13, 11, 18, R("kuro", 1))
    c.rect(6, 14, 10, 17, R("orange", 4))
    c.rect(7, 14, 9, 15, R("yellow", 5))
    c.hline(7, 9, 16, R("white", 6))   # bowl silhouette inside
    c.vline(12, 13, 18, R("steel", 6))  # door handle
    # Right keypad strip on left microwave
    c.rect(13, 13, 14, 18, R("kuro", 1))
    c.hline(13, 14, 14, R("green", 5))  # glowing digital timer
    c.set(13, 17, R("orange", 4))

    # Right Microwave (x=16..27, y=12..19) — STANDBY smoked glass window
    c.vline(15, 12, 19, R("kuro", 0))
    c.rect(16, 12, 27, 19, R("steel", 4))
    c.hline(16, 27, 12, R("steel", 6))
    c.hline(16, 27, 19, R("steel", 2))
    c.rect(17, 13, 23, 18, R("kuro", 1))
    c.set(18, 15, R("glass", 4))        # window glint
    c.set(19, 14, R("glass", 5))
    c.vline(24, 13, 18, R("steel", 6))  # door handle
    c.rect(25, 13, 26, 18, R("kuro", 1))
    c.set(25, 14, R("teal", 5))         # clock dot
    c.set(26, 17, R("green", 4))

    # Horizontal cabinet shelf divider (y=20)
    c.hline(x0 + 1, x1 - 1, 20, R("white", 6))

    # Lower cabinet (y=21..28): Left storage door + Right pull-out waste bin
    # Left clean matte-white cupboard door (x=3..14, y=21..28)
    c.rect(3, 21, 14, 28, R("white", 5))
    c.vline(3, 21, 28, R("white", 6))
    c.hline(3, 14, 28, R("coolwhite", 3))
    c.vline(13, 23, 26, R("steel", 4))  # door handle

    # Center seam
    c.vline(15, 21, 28, R("coolwhite", 1))

    # Right pull-out waste bin drawer (x=16..28, y=21..28)
    c.rect(16, 21, 28, 28, R("coolwhite", 4))
    c.hline(16, 28, 21, R("white", 6))
    c.vline(28, 21, 28, R("coolwhite", 2))
    # Recessed pull-out waste chute slot & handle + green recycle/waste badge
    c.rect(19, 22, 25, 23, R("kuro", 1))
    c.hline(19, 25, 22, R("steel", 4))
    c.rect(21, 25, 23, 26, R("teal", 4))
    c.set(22, 25, R("white", 6))

    # Dark kickplate (y=29..30)
    c.rect(x0, 29, x1, 30, R("kuro", 1))
    c.hline(x0, x1, 30, R("kuro", 0))

    # --- Top Deck Props: Bowl Stacks, Plate Stack, Paper Towel Roll & Condiments ---
    # Stack of ceramic soup bowls (x=5..9, y=2..7)
    c.hline(5, 9, 7, R("cedar", 3))
    c.rect(5, 4, 9, 6, R("teal", 4))
    c.hline(5, 9, 4, R("white", 6))
    c.hline(6, 8, 2, R("white", 6))
    c.hline(6, 8, 3, R("teal", 5))

    # Stack of dinner plates (x=11..16, y=4..7)
    c.hline(11, 16, 7, R("cedar", 3))
    c.hline(11, 16, 6, R("coolwhite", 4))
    c.hline(11, 16, 5, R("white", 6))
    c.hline(12, 15, 4, R("white", 5))

    # Upright kitchen paper towel roll with ellipse cap (x=19..22, y=1..7)
    c.rect(19, 2, 22, 7, R("white", 5))
    c.vline(19, 2, 7, R("white", 6))
    c.vline(22, 2, 7, R("coolwhite", 4))
    c.hline(19, 22, 1, R("white", 6))
    c.rect(20, 1, 21, 1, R("cedar", 3))  # cardboard tube core!

    # Hot sauce & soy sauce bottles (x=24..27, y=3..7)
    c.rect(24, 4, 25, 7, R("red", 4))
    c.set(24, 3, R("green", 4))          # Sriracha green cap!
    c.rect(26, 5, 27, 7, R("yellow", 4))
    c.set(26, 4, R("white", 6))

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c08-vending-snack-of (2x3 = 32x48, Class A)
# Matte-black illuminated office vending machine displaying spiral rows
# of chips, candy bars, and bottled drinks
# ---------------------------------------------------------------------------
def gen_vending_snack_of() -> Canvas:
    c = Canvas(32, 48)
    x0, x1 = 2, 29

    # Ground shadow
    c.ground_shadow(x0, x1, 47, right_ext=1)

    # Outer matte-black chassis (strictly vertical x=2..29)
    c.rect(x0, 2, x1, 46, R("kuro", 0))

    # 7px deep parallel rectangular 3/4 matte-black roof deck (y=2..8)
    c.rect(x0 + 1, 3, x1 - 1, 7, R("kuro", 2))
    c.hline(x0 + 1, x1 - 3, 3, R("kuro", 3))
    c.rect(x0 + 1, 4, 16, 6, R("kuro", 3))
    c.hline(7, 23, 5, R("kuro", 1))
    # Crisp 1px front bevel highlight (y=8) + 1px eave shadow (y=9)
    c.hline(x0 + 1, x1 - 1, 8, R("kuro", 4))
    c.hline(x0 + 1, x1 - 1, 9, R("kuro", 0))

    # Front matte-black cabinet body (y=10..45)
    c.rect(x0 + 1, 10, x1 - 1, 45, R("kuro", 1))
    c.vline(x0 + 1, 10, 45, R("kuro", 2))

    # Left Illuminated Snack & Drink Showcase Window (x=4..20, y=11..35)
    c.frame(4, 11, 20, 35, R("kuro", 3))
    c.rect(5, 12, 19, 34, R("asphalt", 0))
    # Top warm LED light bar inside window
    c.hline(5, 19, 12, R("cream", 6))

    # 4 spiral tray shelves at y=17, 23, 28, 34 with silver spiral coil loops
    for sy in (17, 23, 28, 34):
        c.hline(5, 19, sy, R("steel", 3))
        for cx in (6, 10, 14, 18):
            c.set(cx, sy, R("steel", 6))  # spiral coil ring tips!

    # Row 1 (y=13..16): Puffy potato chip bags
    row1 = [(6, "red"), (10, "green"), (14, "yellow"), (17, "orange")]
    for sx, sr in row1:
        w_bag = 2 if sx < 17 else 2
        c.rect(sx, 13, sx + w_bag - 1, 16, R(sr, 4))
        c.vline(sx, 13, 16, R(sr, 5))
        c.set(sx + 1, 14, R("white", 6))

    # Row 2 (y=18..22): Pretzel, popcorn & biscuit pouches
    row2 = [(6, "blue"), (10, "pink"), (14, "teal"), (17, "yellow")]
    for sx, sr in row2:
        c.rect(sx, 19, sx + 1, 22, R(sr, 4))
        c.set(sx, 19, R(sr, 5))
        c.set(sx + 1, 20, R("cream", 6))

    # Row 3 (y=24..27): Candy & chocolate energy bars
    row3 = [(6, "wood", "orange"), (10, "red", "white"), (14, "blue", "yellow"), (17, "pink", "white")]
    for sx, r_main, r_acc in row3:
        c.rect(sx, 25, sx + 2 if sx < 17 else sx + 1, 27, R(r_main, 4))
        c.set(sx, 26, R(r_acc, 5))

    # Row 4 (y=29..33): Chilled bottled drinks
    row4 = [(6, "aka", "red"), (9, "blue", "glass"), (12, "green", "white"), (15, "orange", "yellow"), (18, "teal", "white")]
    for bx, b_main, b_lbl in row4:
        c.set(bx, 29, R("white", 6))  # bottle cap
        c.rect(bx, 30, bx + 1, 33, R(b_main, 4))
        c.hline(bx, bx + 1, 31, R(b_lbl, 5))

    # Subtle diagonal glass reflection on vending window
    for gx, gy in [(7, 16), (8, 15), (9, 14), (16, 26), (17, 25)]:
        c.set(gx, gy, R("white", 6))

    # Right Control Column (x=22..27, y=11..35)
    c.rect(22, 11, 27, 35, R("kuro", 2))
    # Glowing cyan OLED payment screen
    c.rect(23, 13, 26, 15, R("glass", 5))
    c.hline(23, 25, 13, R("glass", 6))
    # 3x3 silver selection keypad dots (y=17..21)
    for ky in (17, 19, 21):
        for kx in (23, 25, 26):
            c.set(kx, ky, R("steel", 5))
    # Glowing yellow/green contactless RFID card reader pad (y=23..25)
    c.rect(23, 23, 26, 25, R("yellow", 4))
    c.set(24, 24, R("green", 4))
    # Bill acceptor & coin return (y=27..32)
    c.hline(23, 26, 27, R("kuro", 0))
    c.hline(23, 26, 28, R("green", 4))  # glowing bill guide LEDs
    c.rect(24, 30, 25, 32, R("steel", 3))

    # Bottom Push-Flap Delivery Bin (x=4..20, y=37..43)
    c.frame(4, 37, 20, 43, R("kuro", 3))
    c.rect(5, 38, 19, 42, R("kuro", 0))
    c.rect(6, 39, 18, 41, R("steel", 2))
    c.hline(6, 18, 39, R("steel", 4))   # "PUSH" flap top bevel

    # Base feet & lower trim (y=44..46)
    c.hline(x0 + 1, x1 - 1, 45, R("kuro", 2))
    c.rect(4, 46, 6, 46, R("steel", 2))
    c.rect(25, 46, 27, 46, R("steel", 2))

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c08-dish-return-off (2x2 = 32x32, Class A)
# Tidy corporate breakroom cabinet with cup-liquid pour slot,
# plastic/can recycling holes, and tray shelf
# ---------------------------------------------------------------------------
def gen_dish_return_off() -> Canvas:
    c = Canvas(32, 32)
    x0, x1 = 2, 29

    # Ground shadow
    c.ground_shadow(x0, x1, 31, right_ext=1)

    # Outer cabinet silhouette (strictly vertical x=2..29)
    c.rect(x0, 9, x1, 30, R("coolwhite", 0))

    # 7px deep parallel rectangular 3/4 stainless/stone sorting counter deck (y=9..15)
    c.rect(x0 + 1, 9, x1 - 1, 14, R("coolwhite", 5))
    c.hline(x0 + 1, x1 - 1, 9, R("white", 6))
    c.hline(x0 + 1, x1 - 1, 14, R("coolwhite", 4))
    # Crisp 1px front bevel highlight (y=15) + 1px eave shadow (y=16)
    c.hline(x0 + 1, x1 - 1, 15, R("white", 6))
    c.hline(x0 + 1, x1 - 1, 16, R("coolwhite", 1))

    # --- Deck Feature 1: Cup-liquid pour sink slot on left (x=4..10, y=10..13) ---
    c.frame(4, 10, 10, 13, R("steel", 2))
    c.rect(5, 11, 9, 12, R("steel", 3))
    c.set(6, 11, R("kuro", 1))          # drain hole
    c.set(8, 12, R("glass", 5))         # water rinse glint
    # Mini chrome cup-rinser nozzle at rear of liquid sink (x=7, y=7..9)
    c.vline(7, 7, 9, R("steel", 5))
    c.set(8, 7, R("steel", 6))

    # --- Deck Feature 2: Two Color-Coded Oval Recycling Chutes (Center & Right) ---
    # Plastic chute (blue oval collar, x=13..18, y=10..13)
    c.hline(14, 17, 10, R("blue", 5))
    c.hline(14, 17, 13, R("blue", 3))
    c.vline(13, 11, 12, R("blue", 5))
    c.vline(18, 11, 12, R("blue", 3))
    c.rect(14, 11, 17, 12, R("kuro", 0))  # oval chute hole

    # Can / cup chute (green oval collar, x=21..26, y=10..13)
    c.hline(22, 25, 10, R("green", 5))
    c.hline(22, 25, 13, R("green", 3))
    c.vline(21, 11, 12, R("green", 5))
    c.vline(26, 11, 12, R("green", 3))
    c.rect(22, 11, 25, 12, R("kuro", 0))  # oval chute hole

    # --- Upper Raised Tray-Return Shelf Rack at rear-right (x=13..28, y=2..8) ---
    # Chrome support brackets connecting rack to rear of deck
    c.vline(14, 6, 9, R("steel", 3))
    c.vline(27, 6, 9, R("steel", 3))
    # Birch & steel tray shelf platform (y=5..7)
    c.rect(13, 5, 28, 7, R("steel", 4))
    c.hline(13, 28, 5, R("steel", 6))
    c.hline(13, 28, 7, R("steel", 2))
    # Stack of neat returned birch & white cafeteria trays in 3/4 view (x=15..25, y=2..5)
    c.rect(15, 2, 25, 4, R("cedar", 5))
    c.hline(15, 25, 2, R("cedar", 6))
    c.hline(15, 25, 4, R("cedar", 3))
    c.hline(15, 25, 5, R("white", 6))   # white tray stacked underneath
    # Returned ceramic mug on left of tray stack
    c.rect(26, 3, 27, 5, R("teal", 4))
    c.set(26, 3, R("white", 6))

    # --- Front 3-Bay Corporate Recycling Cabinet Elevation (y=17..28) ---
    # 3 clean modular doors: [3..10] Liquid, [11..19] Plastic, [20..28] Cans
    c.rect(3, 17, 28, 28, R("white", 5))
    c.vline(3, 17, 28, R("white", 6))
    c.vline(28, 17, 28, R("coolwhite", 3))
    c.hline(3, 28, 28, R("coolwhite", 3))
    for split_x in (11, 20):
        c.vline(split_x, 17, 28, R("coolwhite", 1))
        c.vline(split_x + 1, 17, 28, R("white", 6))

    # Recessed silver handles & crisp color-coded sorting icon badges on each door
    # Bay 1 (Liquid): aqua water droplet badge
    c.hline(5, 8, 18, R("steel", 4))
    c.rect(6, 21, 8, 24, R("glass", 4))
    c.set(7, 20, R("glass", 5))
    c.set(6, 22, R("white", 6))

    # Bay 2 (Plastic): cobalt blue bottle badge
    c.hline(14, 17, 18, R("steel", 4))
    c.rect(15, 21, 17, 24, R("blue", 4))
    c.set(16, 20, R("blue", 5))
    c.set(15, 22, R("white", 6))

    # Bay 3 (Cans): emerald green can badge
    c.hline(23, 26, 18, R("steel", 4))
    c.rect(24, 21, 26, 24, R("green", 4))
    c.hline(24, 26, 21, R("steel", 6))
    c.set(24, 22, R("white", 6))

    # Dark kickplate (y=29..30)
    c.rect(x0, 29, x1, 30, R("kuro", 1))
    c.hline(x0, x1, 30, R("kuro", 0))

    return c


SPRITES = [
    ("mo2k-c08-pantry-counter", "4x2 Class A", gen_pantry_counter),
    ("mo2k-c08-water-purifier-st", "1x3 Class A", gen_water_purifier_st),
    ("mo2k-c08-office-snack-wall", "3x3 Class A", gen_office_snack_wall),
    ("mo2k-c08-office-fridge-gl", "2x3 Class A", gen_office_fridge_gl),
    ("mo2k-c08-capsule-coffee-st", "2x2 Class A", gen_capsule_coffee_st),
    ("mo2k-c08-kombucha-tap-off", "2x2 Class A", gen_kombucha_tap_off),
    ("mo2k-c08-break-table-4p", "3x2 Class A", gen_break_table_4p),
    ("mo2k-c08-micro-cabinet-of", "2x2 Class A", gen_micro_cabinet_of),
    ("mo2k-c08-vending-snack-of", "2x3 Class A", gen_vending_snack_of),
    ("mo2k-c08-dish-return-off", "2x2 Class A", gen_dish_return_off),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 250
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c08_b08 (Office Pantry, Cafe & Snack Bar 10) [4x QA | fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        # Card background with checkerboard stage
        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(46, 48, 62, 255),
            outline=(84, 88, 108, 255),
        )

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        stage_x = cx + (cell_w - up.width) // 2
        stage_y = cy + 20 + (180 - up.height) // 2

        # Subtle 16px*4 tile grid behind sprite
        for gy in range(0, up.height, 16 * scale):
            for gx in range(0, up.width, 16 * scale):
                chk = (58, 61, 78, 255) if ((gx // 64 + gy // 64) % 2 == 0) else (52, 55, 70, 255)
                draw.rectangle(
                    [stage_x + gx, stage_y + gy, stage_x + gx + 63, stage_y + gy + 63],
                    fill=chk,
                )

        sheet.alpha_composite(up, (stage_x, stage_y))

        label = sid.replace("mo2k-c08-", "")
        draw.text((cx + 12, cy + cell_h - 38), label, fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx + 12, cy + cell_h - 22),
            f"{meta} ({img.width}x{img.height}px)",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(out_path, format="PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        canvas = fn()
        out_file = PIECES_DIR / f"{sid}.png"
        canvas.save(out_file)
        rendered.append((sid, meta, canvas.img))
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({canvas.w}x{canvas.h})")

    preview_path = HERE / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
