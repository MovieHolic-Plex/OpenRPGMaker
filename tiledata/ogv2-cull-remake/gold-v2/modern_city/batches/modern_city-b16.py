#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch modern_city-b16.

10 supermarket / mart interior fixtures (32x32 RGBA each), locked strictly to
harness/object-gen-v2/palettes/hunter-gate.json with binary alpha and zero #000000.
Each item is individually hand-crafted without shared box templates, keeping
strictly vertical outer walls (zero trapezoid flare) and deep 3/4 top planes.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b16_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            v = h.lstrip("#")
            rgb = (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int = 32, h: int = 32) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def span(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. mc-in-r10-mart-drink-open (음료 오픈 쇼케이스, 32x32)
# ---------------------------------------------------------------------------
def build_mart_drink_open() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    glass = P["glass"]
    maple = P["maple"]
    red = P["red"]
    orange = P["orange"]
    green = P["green"]
    foliage = P["foliage"]
    blue = P["blue"]
    navy = P["navy"]
    pink = P["pink"]
    teal = P["teal"]
    cha = P["cha"]

    # Ground contact shadow (shifted bottom-right)
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])
    c.vline(30, 27, 30, ink[0])

    # Deep 3/4 chiller roof plane (y=1..5, full straight width x=2..29)
    c.hline(2, 29, 1, steel[2])
    c.span(2, 2, 29, 5, steel[5])
    c.hline(3, 28, 2, white[4])
    c.vline(2, 2, 28, steel[2])   # strictly vertical left outer edge
    c.vline(29, 2, 28, steel[0])  # strictly vertical right outer edge
    # Top condenser fan grille & refrigerant access panel on 3/4 roof
    c.span(5, 3, 14, 4, steel[2])
    for gx in range(6, 14, 2):
        c.vline(gx, 3, 4, kuro[1])
    c.span(18, 3, 25, 4, steel[4])
    c.hline(19, 24, 3, steel[3])
    c.set(26, 4, green[4])  # power LED on roof unit

    # Illuminated red fascia sign canopy (y=6..8) + cool LED light strip (y=9)
    c.hline(2, 29, 6, maple[1])
    c.span(3, 7, 28, 8, maple[4])
    c.hline(3, 28, 7, red[3])
    # Crisp white pixel sign lettering ("DRINK" / wave motif)
    for lx in (6, 7, 9, 10, 12, 14, 15, 17, 19, 20, 22, 24, 25):
        c.set(lx, 7, white[6])
    for lx in (6, 9, 12, 14, 17, 19, 22, 24):
        c.set(lx, 8, red[5])
    c.hline(3, 28, 9, glass[5])
    for lx in range(5, 27, 4):
        c.hline(lx, lx + 1, 9, white[6])

    # Deep cold dark-blue interior cavity (y=10..24) + insulated side cheek walls
    c.span(4, 10, 27, 24, glass[0])
    c.vline(3, 10, 24, steel[5])
    c.vline(4, 10, 24, glass[3])  # inner glass side reflection
    c.vline(28, 10, 24, steel[3])
    c.vline(27, 10, 24, glass[2])

    # Tier 1 (y=10..13): Distinct soda & juice cans separated cleanly
    can_row = [
        (5, maple[4], maple[2], white[6]),    # Cola red
        (8, maple[4], maple[2], white[6]),
        (11, green[4], green[2], orange[5]),  # Cider green
        (14, orange[4], orange[2], white[6]), # Orange soda
        (17, blue[4], blue[2], white[6]),     # Sports blue
        (20, blue[4], blue[2], white[6]),
        (23, pink[4], pink[2], white[6]),     # Peach soda
        (25, pink[4], pink[2], white[6]),
    ]
    for bx, hi, sh, lbl in can_row:
        c.set(bx, 10, white[5])
        c.set(bx + 1, 10, steel[4])
        c.vline(bx, 11, 13, hi)
        c.vline(bx + 1, 11, 13, sh)
        c.set(bx, 12, lbl)

    # Shelf 1 rail + price tags (y=14)
    c.hline(4, 27, 14, white[5])
    for tx in (6, 12, 18, 24):
        c.hline(tx, tx + 1, 14, orange[5])

    # Tier 2 (y=15..18): 500ml PET bottles with clear colored caps & waist labels
    pet_row = [
        (5, maple[4], kuro[2], maple[4]),     # Cola PET
        (8, orange[5], orange[4], white[6]),  # Orange juice
        (11, orange[5], orange[4], white[6]),
        (14, green[5], foliage[4], white[5]), # Green tea
        (17, white[6], glass[5], blue[4]),    # Mineral water
        (20, navy[5], navy[3], pink[4]),      # Grape drink
        (23, cha[6], cha[4], white[5]),       # Iced coffee
        (25, teal[5], teal[3], white[6]),     # Mint sparkling
    ]
    for bx, cap, body, band in pet_row:
        c.set(bx, 15, cap)
        c.span(bx, 16, bx + 1, 18, body)
        c.set(bx, 17, band)
        c.set(bx + 1, 17, band)

    # Shelf 2 rail + price tags (y=19)
    c.hline(4, 27, 19, white[5])
    for tx in (5, 11, 17, 23):
        c.set(tx, 19, maple[4])
        c.set(tx + 1, 19, orange[5])

    # Tier 3 (y=20..24): Large 1.5L PET bottles in lower chiller well
    big_row = [
        (5, maple[4], kuro[2], maple[3]),
        (8, red[4], red[3], white[6]),
        (11, orange[5], orange[4], orange[2]),
        (14, green[5], green[3], green[1]),
        (17, white[6], glass[5], glass[3]),
        (20, blue[5], blue[4], blue[2]),
        (23, pink[5], pink[3], pink[1]),
    ]
    for bx, cap, hi, sh in big_row:
        c.set(bx, 20, cap)
        c.vline(bx, 21, 24, hi)
        c.vline(bx + 1, 21, 24, sh)
        c.set(bx, 22, white[6])
    # Subtle glass front air-curtain rim at y=23
    c.hline(4, 27, 23, glass[5])

    # Red cart-bumper strip & dark compressor louver base (y=25..29)
    c.hline(3, 28, 25, white[5])
    c.hline(2, 29, 26, maple[4])
    c.set(29, 26, maple[2])
    c.span(2, 27, 29, 29, kuro[2])
    c.hline(2, 29, 29, kuro[0])
    for vx in range(5, 27, 3):
        c.hline(vx, vx + 1, 28, kuro[0])
        c.set(vx, 27, steel[4])
    # Rubber leveler feet
    c.span(3, 29, 5, 30, kuro[1])
    c.span(26, 29, 28, 30, kuro[0])

    c.save("mc-in-r10-mart-drink-open")


# ---------------------------------------------------------------------------
# 2. mc-in-r10-mart-fruit-apple (사과 매대, 32x32)
# ---------------------------------------------------------------------------
def build_mart_fruit_apple() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    cha = P["cha"]
    earth = P["earth"]
    darkwood = P["darkwood"]
    maple = P["maple"]
    red = P["red"]
    aka = P["aka"]
    green = P["green"]
    midori = P["midori"]
    foliage = P["foliage"]
    orange = P["orange"]
    white = P["white"]

    # Ground shadow under open-legged produce table
    c.hline(3, 29, 29, ink[0])
    c.hline(4, 30, 30, ink[0])

    # Strictly vertical wooden twin-bin frame (x=2..29, y=6..22)
    c.hline(2, 29, 6, darkwood[2])
    c.hline(2, 29, 7, cha[6])
    c.vline(2, 6, 22, darkwood[2])
    c.vline(3, 7, 17, cha[5])
    c.vline(28, 7, 17, cha[3])
    c.vline(29, 6, 22, darkwood[1])

    # Dark green padded bin interior & wooden center divider (x=15..16)
    c.span(4, 8, 27, 17, darkwood[1])
    c.vline(15, 7, 17, cha[5])
    c.vline(16, 7, 17, darkwood[3])

    # Helper to draw a plump 4x4 rounded apple with soft natural sheen
    def draw_apple(ax: int, ay: int, kind: str) -> None:
        if kind == "red":
            sh, mid, lit, spec = maple[1], maple[3], maple[4], red[5]
        elif kind == "crimson":
            sh, mid, lit, spec = red[1], maple[4], red[3], aka[7]
        elif kind == "green":
            sh, mid, lit, spec = foliage[2], green[3], green[4], green[5]
        else:  # honeycrisp blush
            sh, mid, lit, spec = maple[2], red[3], orange[4], aka[7]

        # Rounded 4x4 apple (dark outline/crevice corners, plump lit center)
        c.hline(ax + 1, ax + 2, ay, lit)
        c.span(ax, ay + 1, ax + 3, ay + 2, mid)
        c.set(ax, ay + 1, lit)
        c.set(ax + 1, ay + 1, spec)
        c.set(ax + 3, ay + 1, sh)
        c.set(ax + 3, ay + 2, sh)
        c.hline(ax + 1, ax + 2, ay + 3, sh)
        c.set(ax + 1, ay + 2, mid)
        # Tiny dark stem dimple
        c.set(ax + 2, ay, darkwood[1])

    # Staggered honeycomb mound of Red Apples in left bin (overflowing y=3..17)
    red_mound = [
        (5, 4, "red"), (10, 4, "crimson"),
        (4, 7, "crimson"), (8, 6, "red"), (11, 7, "blush"),
        (5, 10, "red"), (9, 10, "crimson"),
        (4, 13, "crimson"), (8, 13, "blush"), (11, 13, "red"),
    ]
    for ax, ay, k in red_mound:
        draw_apple(ax, ay, k)
    c.set(7, 4, green[4])  # fresh leaf accent

    # Staggered honeycomb mound of Green Apples in right bin (overflowing y=3..17)
    green_mound = [
        (18, 4, "green"), (23, 4, "green"),
        (17, 7, "green"), (21, 6, "green"), (24, 7, "green"),
        (18, 10, "green"), (22, 10, "green"),
        (17, 13, "green"), (20, 13, "green"), (24, 13, "green"),
    ]
    for ax, ay, k in green_mound:
        draw_apple(ax, ay, k)
    c.set(20, 4, foliage[5])

    # Wooden front apron & 1px front lip highlight (y=18..22)
    c.hline(2, 29, 18, cha[7])
    c.span(3, 19, 28, 21, cha[5])
    c.hline(3, 28, 21, cha[4])
    for gx in (7, 11, 20, 24):
        c.vline(gx, 19, 21, cha[3])
    c.hline(2, 29, 22, darkwood[2])

    # Hanging front chalkboard price placard (x=11..20, y=18..23)
    c.span(11, 18, 20, 23, white[6])
    c.span(12, 19, 19, 22, kuro[1])
    c.hline(12, 19, 19, maple[4])
    c.set(13, 21, orange[5])
    c.set(15, 21, white[6])
    c.set(17, 21, white[6])
    c.set(18, 21, orange[5])

    # Open wooden A-frame legs & lower slatted storage shelf (y=23..29)
    c.span(5, 23, 6, 27, darkwood[2])
    c.span(25, 23, 26, 27, darkwood[1])
    c.hline(5, 26, 26, cha[3])
    c.hline(5, 26, 27, darkwood[2])
    # Spare kraft cardboard apple carton on lower rack
    c.span(8, 23, 18, 26, earth[3])
    c.hline(8, 18, 23, earth[5])
    c.vline(18, 23, 26, earth[1])
    c.span(12, 24, 13, 25, maple[4])
    # Front legs aligned vertically with outer frame
    c.span(3, 23, 4, 29, cha[4])
    c.vline(2, 23, 29, darkwood[2])
    c.span(27, 23, 28, 29, cha[3])
    c.vline(29, 23, 29, darkwood[1])

    c.save("mc-in-r10-mart-fruit-apple")


# ---------------------------------------------------------------------------
# 3. mc-in-r10-mart-fruit-banana (바나나 매대, 32x32)
# ---------------------------------------------------------------------------
def build_mart_fruit_banana() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    earth = P["earth"]
    darkwood = P["darkwood"]
    orange = P["orange"]
    aka = P["aka"]
    foliage = P["foliage"]
    midori = P["midori"]
    maple = P["maple"]
    white = P["white"]

    # Ground contact shadow
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Strictly vertical 2-tier wooden crate stand (x=2..29 from y=4 to y=28)
    c.hline(2, 29, 4, darkwood[2])
    c.hline(2, 29, 5, cha[6])
    c.vline(2, 4, 27, darkwood[2])
    c.vline(3, 5, 18, cha[5])
    c.vline(28, 5, 18, cha[3])
    c.vline(29, 4, 27, darkwood[1])

    # Green banana-leaf display liner pads on Upper Tier (y=6..10) & Lower Tier (y=13..18)
    c.span(4, 6, 27, 10, foliage[2])
    c.hline(4, 27, 6, foliage[3])
    # Step divider wood rail between upper and lower tiers (y=11..12)
    c.hline(3, 28, 11, cha[6])
    c.hline(3, 28, 12, darkwood[3])
    c.span(4, 13, 27, 18, foliage[1])
    c.span(4, 13, 27, 17, foliage[2])

    # Helper to draw a lush crescent bunch of 3 parallel curved yellow bananas (7x5 px)
    def draw_banana_hand(bx: int, by: int) -> None:
        # Green woody crown stem on upper-left uniting the crescent hand
        c.set(bx + 1, by, foliage[4])
        c.set(bx + 2, by, midori[5])
        c.set(bx + 3, by, midori[4])
        # 3 parallel J/C-curved plump yellow bananas sweeping down and curving right!
        # Banana 1 (outer left/bottom crescent curve)
        c.set(bx, by + 1, orange[5])
        c.set(bx, by + 2, orange[5])
        c.set(bx + 1, by + 3, orange[4])
        c.set(bx + 2, by + 4, orange[4])
        c.set(bx + 3, by + 4, darkwood[2])  # dark blossom tip
        # Banana 2 (middle bright golden curve)
        c.set(bx + 2, by + 1, aka[7])
        c.set(bx + 2, by + 2, orange[5])
        c.set(bx + 3, by + 3, orange[5])
        c.set(bx + 4, by + 4, cha[6])
        c.set(bx + 5, by + 4, darkwood[2])
        # Banana 3 (inner/upper golden curve)
        c.set(bx + 4, by + 1, aka[7])
        c.set(bx + 4, by + 2, orange[5])
        c.set(bx + 5, by + 3, orange[4])
        c.set(bx + 6, by + 3, darkwood[2])
        # Subtle warm shading crease between parallel fingers
        c.set(bx + 1, by + 2, cha[6])
        c.set(bx + 3, by + 2, cha[6])

    # Upper row: 3 full golden banana hands arranged neatly across (y=5..9)
    draw_banana_hand(4, 5)
    draw_banana_hand(12, 5)
    draw_banana_hand(20, 5)

    # Lower row: 3 full golden banana hands arranged across front bed (y=13..17)
    draw_banana_hand(4, 13)
    draw_banana_hand(12, 13)
    draw_banana_hand(20, 13)

    # Front wooden crate fascia with steel corner brackets (y=18..22)
    c.hline(2, 29, 18, cha[7])
    c.span(3, 19, 28, 21, cha[5])
    c.hline(3, 28, 20, cha[4])
    c.hline(2, 29, 22, darkwood[2])
    c.span(2, 18, 4, 19, steel[4])
    c.span(27, 18, 29, 19, steel[3])

    # Yellow-header price tag card on front left-center (x=6..12, y=18..22)
    c.span(6, 18, 12, 22, white[6])
    c.hline(6, 12, 18, orange[5])
    c.hline(7, 11, 20, kuro[2])
    c.set(8, 21, maple[4])
    c.set(10, 21, kuro[2])

    # Lower cart frame with two reserve banana crates & swivel casters (y=23..30)
    c.span(3, 23, 4, 28, darkwood[3])
    c.span(27, 23, 28, 28, darkwood[2])
    c.hline(3, 28, 27, darkwood[2])
    for cx in (6, 17):
        c.span(cx, 23, cx + 8, 26, earth[3])
        c.hline(cx, cx + 8, 23, earth[5])
        c.hline(cx + 1, cx + 7, 25, darkwood[2])
    # Caster wheels
    c.span(3, 28, 5, 30, kuro[2])
    c.set(4, 29, steel[5])
    c.span(26, 28, 28, 30, kuro[1])
    c.set(27, 29, steel[4])

    c.save("mc-in-r10-mart-fruit-banana")


# ---------------------------------------------------------------------------
# 4. mc-in-r10-mart-fruit-orange (오렌지 매대, 32x32)
# ---------------------------------------------------------------------------
def build_mart_fruit_orange() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    cha = P["cha"]
    darkwood = P["darkwood"]
    orange = P["orange"]
    maple = P["maple"]
    green = P["green"]
    foliage = P["foliage"]
    cream = P["cream"]
    white = P["white"]

    # Ground contact shadow
    c.hline(3, 29, 29, ink[0])
    c.hline(4, 30, 30, ink[0])
    c.set(30, 28, ink[0])

    # Deep 3/4 wooden table crate perimeter (strictly vertical x=2..29, y=9..17)
    c.hline(2, 29, 9, darkwood[2])
    c.hline(2, 29, 10, cha[6])
    c.span(3, 11, 28, 17, darkwood[2])
    for y in range(10, 18):
        c.set(2, y, darkwood[2])
        c.set(3, y, cha[5])
        c.set(28, y, cha[3])
        c.set(29, y, darkwood[1])

    # Crisp white crinkle-paper liner visible around all four inner corners of the 3/4 crate
    for px, py in ((4, 11), (5, 11), (4, 12), (26, 11), (27, 11), (27, 12), (4, 16), (27, 16)):
        c.set(px, py, cream[6])

    # Helper to draw a plump 4x4 spherical orange
    def draw_orange(ox: int, oy: int) -> None:
        c.hline(ox + 1, ox + 2, oy, orange[4])
        c.span(ox, oy + 1, ox + 3, oy + 2, orange[3])
        c.set(ox, oy + 1, orange[4])
        c.set(ox + 1, oy + 1, orange[5])
        c.set(ox + 3, oy + 1, orange[2])
        c.set(ox + 3, oy + 2, orange[1])
        c.hline(ox + 1, ox + 2, oy + 3, orange[2])
        c.set(ox + 1, oy + 3, orange[3])

    # 3D Stepped Orange Pyramid rising high above the crate (peak at y=2)
    for ox in (5, 9, 13, 17, 21):
        draw_orange(ox, 10)
    for ox in (4, 8, 12, 16, 20, 24):
        draw_orange(ox, 13)
    for ox in (7, 11, 16, 20):
        draw_orange(ox, 8)
    for ox in (9, 14, 18):
        draw_orange(ox, 5)
    draw_orange(12, 2)
    draw_orange(16, 2)
    # Fresh green citrus leaves at crown & shoulder
    c.set(14, 1, green[4])
    c.set(15, 1, green[5])
    c.set(15, 2, foliage[3])
    c.set(7, 8, green[4])
    c.set(23, 10, green[4])

    # Front wooden molding rail (y=17..19)
    c.hline(2, 29, 17, cha[7])
    c.hline(2, 29, 18, cha[5])
    c.hline(2, 29, 19, darkwood[2])

    # Enclosed vertical-slat wooden market cabinet base (y=20..28, strictly x=2..29)
    c.span(3, 20, 28, 27, cha[4])
    c.vline(2, 19, 28, darkwood[2])
    c.vline(29, 19, 28, darkwood[1])
    for sx in range(5, 28, 3):
        c.vline(sx, 20, 27, cha[5])
        c.vline(sx + 1, 20, 27, cha[3])
        c.vline(sx + 2, 20, 27, darkwood[3])
    c.hline(3, 28, 20, darkwood[3])

    # Central hanging promo price banner (x=11..20, y=18..24)
    c.span(11, 18, 20, 24, white[6])
    c.span(11, 18, 20, 19, maple[4])
    c.vline(11, 18, 24, kuro[3])
    c.vline(20, 18, 24, kuro[3])
    c.hline(11, 20, 24, kuro[3])
    c.span(13, 21, 14, 22, orange[4])
    c.hline(16, 18, 21, kuro[1])
    c.hline(16, 18, 22, maple[4])

    # Recessed dark toe-kick plinth (y=28..29)
    c.hline(3, 28, 28, darkwood[1])
    c.span(3, 28, 6, 29, darkwood[2])
    c.span(25, 28, 28, 29, darkwood[1])

    c.save("mc-in-r10-mart-fruit-orange")


# ---------------------------------------------------------------------------
# 5. mc-in-r10-mart-fruit-watermelon (수박 매대, 32x32)
# ---------------------------------------------------------------------------
def build_mart_fruit_watermelon() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    cha = P["cha"]
    earth = P["earth"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    green = P["green"]
    foliage = P["foliage"]
    midori = P["midori"]
    maple = P["maple"]
    red = P["red"]
    white = P["white"]
    orange = P["orange"]

    # Ground contact shadow under pallet skids
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Sturdy timber pallet bin back & strictly vertical side walls (x=2..29, y=6..26)
    c.hline(2, 29, 6, darkwood[2])
    c.hline(2, 29, 7, earth[5])
    c.span(3, 8, 28, 17, darkwood[1])
    for y in range(6, 27):
        c.set(2, y, darkwood[2])
        c.set(3, y, earth[4])
        c.set(28, y, earth[2])
        c.set(29, y, darkwood[0])

    # Helper to draw a whole 8x7 striped watermelon globe
    def draw_whole_melon(mx: int, my: int) -> None:
        for dy in range(7):
            inset = 2 if dy in (0, 6) else (1 if dy in (1, 5) else 0)
            for dx in range(inset, 8 - inset):
                if dx + dy <= 4:
                    col = green[4]
                elif dx + dy <= 8:
                    col = green[3]
                else:
                    col = foliage[2]
                c.set(mx + dx, my + dy, col)
        for sy in range(1, 6):
            off = 0 if sy % 2 == 0 else 1
            for sx in (1 + off, 4, 6 - off):
                if 1 <= sx <= 6:
                    c.set(mx + sx, my + sy, foliage[0])
        c.set(mx + 2, my + 1, green[5])
        c.set(mx + 3, my + 1, midori[7])
        c.set(mx + 4, my, darkwood[2])

    # Whole striped watermelons piled in left & back of pallet bin
    draw_whole_melon(4, 3)
    draw_whole_melon(13, 3)
    draw_whole_melon(20, 4)
    draw_whole_melon(4, 9)
    draw_whole_melon(10, 10)

    # Front-right showcase: Rounded 3/4 oval half-cut watermelon hemisphere (x=18..27, y=10..16)
    # Green hemispherical bowl underside (y=14..16)
    c.hline(20, 25, 16, foliage[1])
    c.hline(19, 26, 15, green[3])
    c.set(20, 15, foliage[0])
    c.set(23, 15, foliage[0])
    c.set(25, 15, foliage[0])
    # Rounded oval white pith rim (corners clipped so it reads as a true ellipse!)
    c.hline(20, 25, 10, white[5])
    c.hline(19, 26, 14, white[6])
    c.vline(18, 11, 13, white[6])
    c.vline(27, 11, 13, white[4])
    c.set(19, 10, green[3])
    c.set(26, 10, foliage[2])
    c.set(19, 11, white[6])
    c.set(26, 11, white[5])
    # Bright juicy crimson cut flesh ellipse (x=19..26, y=11..13)
    c.span(19, 12, 26, 13, maple[4])
    c.hline(20, 25, 11, red[3])
    c.hline(20, 24, 12, red[3])
    c.set(20, 11, white[6])  # cling-wrap specular gleam
    c.set(21, 11, red[5])
    for sx, sy in ((21, 12), (23, 11), (25, 12), (20, 13), (24, 13)):
        c.set(sx, sy, darkwood[0])

    # Crisp red triangular watermelon wedge leaning next to it (x=14..17, y=12..16)
    c.hline(14, 17, 16, green[3])
    c.hline(14, 17, 15, white[6])
    c.hline(15, 17, 14, maple[4])
    c.hline(15, 16, 13, red[3])
    c.set(16, 12, red[4])
    c.set(16, 14, darkwood[0])

    # Horizontal timber pallet corral slats across front (y=17..25)
    c.hline(2, 29, 17, cha[7])
    c.hline(3, 28, 18, earth[4])
    c.hline(4, 27, 19, darkwood[1])
    for gx in (5, 6, 11, 12, 21, 22):
        c.set(gx, 19, foliage[2])
    c.hline(3, 28, 20, earth[5])
    c.hline(3, 28, 21, earth[3])
    c.hline(4, 27, 22, darkwood[1])
    c.hline(3, 28, 23, earth[4])
    c.hline(3, 28, 24, earth[2])
    c.hline(2, 29, 25, darkwood[2])

    # Summer watermelon price card on front left-center (x=8..15, y=18..23)
    c.span(8, 18, 15, 23, white[6])
    c.hline(8, 15, 18, green[4])
    c.span(9, 20, 11, 21, maple[4])
    c.hline(12, 14, 20, kuro[1])
    c.hline(12, 14, 22, orange[4])

    # Forklift pallet base blocks & bottom deck board (y=26..29, strictly x=2..29)
    c.hline(2, 29, 26, darkwood[2])
    c.span(2, 27, 6, 29, wood[3])
    c.span(14, 27, 17, 29, wood[3])
    c.span(25, 27, 29, 29, wood[2])
    c.span(7, 27, 13, 28, ink[0])
    c.span(18, 27, 24, 28, ink[0])
    c.hline(2, 29, 29, darkwood[1])

    c.save("mc-in-r10-mart-fruit-watermelon")


# ---------------------------------------------------------------------------
# 6. mc-in-r10-mart-gondola-cans (통조림 곤돌라, 32x32)
# ---------------------------------------------------------------------------
def build_mart_gondola_cans() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    maple = P["maple"]
    red = P["red"]
    orange = P["orange"]
    green = P["green"]
    blue = P["blue"]
    navy = P["navy"]
    pink = P["pink"]
    cha = P["cha"]

    # Ground contact shadow
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Strictly vertical gondola outer frame (x=2..29 from y=3 to y=28)
    # 5px-deep 3/4 Top canopy deck (y=3..7)
    c.hline(2, 29, 3, steel[2])
    c.span(3, 4, 28, 6, steel[5])
    c.hline(3, 28, 4, steel[6])
    c.hline(15, 16, 4, steel[4])  # center top seam detail
    c.hline(15, 16, 5, steel[4])
    c.hline(2, 29, 7, white[5])   # crisp 1px front roof edge
    c.hline(3, 28, 8, kuro[0])    # 1px under-canopy eave shadow
    c.vline(2, 3, 28, steel[1])
    c.vline(29, 3, 28, kuro[0])

    # Overstock stacked tin-can mini pyramid on top-left & tray on top-right (y=1..5)
    for cx, cy, col in ((6, 3, maple[4]), (9, 3, maple[4]), (7, 1, orange[4])):
        c.hline(cx, cx + 2, cy, white[6])
        c.span(cx, cy + 1, cx + 2, cy + 2, col)
        c.set(cx + 2, cy + 1, maple[2] if col == maple[4] else orange[2])
    c.span(19, 4, 25, 5, cha[4])
    for tx in (20, 23):
        c.hline(tx, tx + 1, 2, white[6])
        c.hline(tx, tx + 1, 3, blue[4])

    # Gondola interior backboard & side uprights (y=9..26)
    c.span(4, 9, 27, 26, kuro[1])
    c.vline(3, 8, 26, steel[4])
    c.vline(28, 8, 26, steel[3])

    # Helper to draw a cylindrical tin can with silver rim lid & wraparound label
    def draw_can(cx: int, cy: int, h: int, hi: tuple, mid: tuple, sh: tuple, stripe: tuple) -> None:
        c.set(cx, cy, white[6])
        c.set(cx + 1, cy, white[5])
        c.set(cx + 2, cy, steel[4])
        for dy in range(1, h):
            c.set(cx, cy + dy, hi)
            c.set(cx + 1, cy + dy, mid)
            c.set(cx + 2, cy + dy, sh)
        if h >= 4:
            c.set(cx, cy + 2, stripe)
            c.set(cx + 1, cy + 2, white[6])

    # Shelf 1 (y=9..13): Red tomato cans, golden corn cans, stacked blue tuna cans
    draw_can(4, 9, 5, red[4], maple[4], maple[2], white[6])
    draw_can(8, 9, 5, red[4], maple[4], maple[2], white[6])
    draw_can(12, 9, 5, orange[5], orange[4], orange[2], green[4])
    draw_can(16, 9, 5, orange[5], orange[4], orange[2], green[4])
    for tx in (20, 24):
        c.hline(tx, tx + 2, 9, white[6])
        c.hline(tx, tx + 2, 10, blue[4])
        c.set(tx + 2, 10, blue[2])
        c.hline(tx, tx + 2, 11, white[5])
        c.hline(tx, tx + 2, 12, blue[4])
        c.hline(tx, tx + 2, 13, blue[3])

    # Shelf 1 steel rail + price tag strip (y=14)
    c.hline(3, 28, 14, coolwhite[4])
    for px in (5, 13, 21):
        c.hline(px, px + 1, 14, orange[5])

    # Shelf 2 (y=15..19): Green pea cans, pink peach cans, navy luncheon meat tins
    draw_can(4, 15, 5, green[4], green[3], green[1], orange[5])
    draw_can(8, 15, 5, green[4], green[3], green[1], orange[5])
    draw_can(12, 15, 5, pink[4], pink[3], pink[1], white[6])
    draw_can(16, 15, 5, pink[4], pink[3], pink[1], white[6])
    for lx in (20, 24):
        c.hline(lx, lx + 2, 15, orange[5])
        c.span(lx, 16, lx + 2, 19, navy[3])
        c.vline(lx, 16, 19, navy[4])
        c.set(lx + 1, 17, orange[5])

    # Shelf 2 steel rail + price tags (y=20)
    c.hline(3, 28, 20, coolwhite[4])
    for px in (6, 14, 22):
        c.hline(px, px + 1, 20, orange[5])

    # Lower Base Deck (y=21..26): Cardboard multi-pack can trays
    c.span(4, 24, 14, 26, cha[5])
    c.hline(4, 14, 26, cha[3])
    for bx in (5, 8, 11):
        c.hline(bx, bx + 1, 21, white[6])
        c.span(bx, 22, bx + 1, 23, maple[4])
    c.span(17, 24, 27, 26, cha[5])
    c.hline(17, 27, 26, cha[3])
    for bx, col in ((18, orange[4]), (21, green[4]), (24, blue[4])):
        c.hline(bx, bx + 1, 21, white[6])
        c.span(bx, 22, bx + 1, 23, col)

    # Flush vertical-aligned base shoe & recessed kickplate (x=2..29, y=27..29)
    c.hline(2, 29, 27, coolwhite[5])
    c.hline(2, 29, 28, steel[3])
    c.hline(3, 28, 29, kuro[0])

    c.save("mc-in-r10-mart-gondola-cans")


# ---------------------------------------------------------------------------
# 7. mc-in-r10-mart-gondola-cereal (시리얼 곤돌라(보라), 32x32)
# ---------------------------------------------------------------------------
def build_mart_gondola_cereal() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    navy = P["navy"]
    pink = P["pink"]
    brick = P["brick"]
    orange = P["orange"]
    aka = P["aka"]
    cha = P["cha"]

    # Ground contact shadow
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Strictly vertical gondola outer frame (x=2..29 from y=4 to y=28)
    # 5px-deep 3/4 Top canopy plane (y=4..8) with purple cereal aisle header
    c.hline(2, 29, 4, steel[3])
    c.span(3, 5, 28, 7, coolwhite[4])
    c.hline(3, 28, 5, coolwhite[5])
    c.hline(2, 29, 8, navy[4])
    c.hline(3, 28, 9, navy[1])
    for lx in (8, 11, 15, 19, 23):
        c.set(lx, 8, orange[5])

    # Asymmetric overstock cereal boxes perched on top deck (y=1..6)
    c.hline(5, 8, 1, navy[5])
    c.span(5, 2, 8, 6, navy[4])
    c.vline(8, 2, 6, pink[2])
    c.span(6, 3, 7, 4, orange[5])
    c.span(19, 3, 25, 4, orange[5])
    c.hline(19, 25, 5, orange[3])
    c.vline(26, 3, 5, cha[4])

    # Side uprights & dark shelf interior (x=2..29, y=9..27)
    c.vline(2, 4, 28, steel[2])
    c.vline(3, 9, 27, coolwhite[4])
    c.vline(28, 9, 27, coolwhite[2])
    c.vline(29, 4, 28, kuro[1])
    c.span(4, 10, 27, 26, kuro[0])

    # Helper to draw a tall 3D cereal carton (4px wide x 7px tall, brighter purple contrast!)
    def draw_cereal_box(bx: int, by: int, theme: str) -> None:
        if theme == "purple":
            top_c, face_hi, face_mid, side_sh = navy[5], navy[4], navy[3], navy[2]
            bowl_c, accent_c = orange[5], white[6]
        elif theme == "violet":
            top_c, face_hi, face_mid, side_sh = pink[4], pink[3], pink[2], brick[1]
            bowl_c, accent_c = orange[5], aka[7]
        else:  # golden yellow honey cereal
            top_c, face_hi, face_mid, side_sh = aka[7], orange[5], orange[4], cha[4]
            bowl_c, accent_c = navy[3], white[6]

        c.hline(bx, bx + 2, by, top_c)
        c.set(bx + 3, by, side_sh)
        c.span(bx, by + 1, bx + 2, by + 6, face_hi)
        c.vline(bx + 2, by + 1, by + 6, face_mid)
        c.vline(bx + 3, by + 1, by + 6, side_sh)
        c.hline(bx, bx + 1, by + 2, accent_c)
        c.hline(bx, bx + 2, by + 4, white[6])
        c.hline(bx, bx + 2, by + 5, bowl_c)

    # Upper tall shelf (y=10..16): 5 tall purple & yellow cereal boxes
    draw_cereal_box(4, 10, "purple")
    draw_cereal_box(9, 10, "violet")
    draw_cereal_box(14, 10, "yellow")
    draw_cereal_box(19, 10, "purple")
    draw_cereal_box(23, 10, "yellow")

    # Mid shelf rail + promo tags (y=17..18)
    c.hline(3, 28, 17, coolwhite[5])
    c.hline(4, 27, 18, steel[2])
    for tx in (6, 15, 24):
        c.span(tx, 17, tx + 1, 18, orange[5])
        c.set(tx, 18, navy[4])

    # Lower tall shelf (y=19..26): Family cereal boxes & stand-up purple granola pouches
    draw_cereal_box(4, 19, "yellow")
    draw_cereal_box(9, 19, "purple")
    draw_cereal_box(14, 19, "violet")
    for gx, col_hi, col_lo in ((19, navy[4], navy[2]), (23, pink[3], pink[1])):
        c.hline(gx + 1, gx + 2, 19, orange[5])
        c.span(gx, 20, gx + 3, 25, col_hi)
        c.vline(gx + 3, 20, 25, col_lo)
        c.span(gx + 1, 22, gx + 2, 23, orange[4])

    # Flush vertical-aligned base deck & kickplate (x=2..29, y=27..29)
    c.hline(2, 29, 27, coolwhite[5])
    c.hline(2, 29, 28, navy[3])
    c.hline(3, 28, 29, kuro[0])

    c.save("mc-in-r10-mart-gondola-cereal")


# ---------------------------------------------------------------------------
# 8. mc-in-r10-mart-gondola-detergent (세제 곤돌라, 32x32)
# ---------------------------------------------------------------------------
def build_mart_gondola_detergent() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    tile = P["tile"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    teal = P["teal"]
    pink = P["pink"]
    blue = P["blue"]
    orange = P["orange"]

    # Ground contact shadow
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Strictly vertical gondola outer frame (x=2..29 from y=3 to y=28)
    # 5px-deep 3/4 Top canopy plane (y=3..7)
    c.hline(2, 29, 3, tile[2])
    c.span(3, 4, 28, 6, coolwhite[5])
    c.hline(3, 28, 4, white[6])
    c.hline(14, 17, 5, coolwhite[3])  # top mounting channel detail
    c.hline(2, 29, 7, teal[4])
    c.hline(3, 28, 8, tile[0])
    c.vline(2, 3, 28, tile[1])
    c.vline(29, 3, 28, kuro[1])

    # Stand-up refill pouches perched on right of top plane (y=1..5)
    c.set(22, 1, white[6])
    c.span(21, 2, 23, 5, teal[4])
    c.set(22, 3, white[6])
    c.set(26, 2, pink[5])
    c.span(25, 3, 27, 5, pink[3])

    # Side uprights & deep slate-blue back panel (y=9..26)
    c.vline(3, 8, 27, coolwhite[4])
    c.vline(28, 8, 27, coolwhite[3])
    c.span(4, 9, 27, 26, tile[0])

    # Helper to draw a sculpted detergent jug (5x8 px) with measuring cap & negative-space handle!
    def draw_jug(jx: int, jy: int, kind: str) -> None:
        if kind == "teal":
            cap, hi, mid, sh = white[6], teal[5], teal[3], teal[1]
            lbl = orange[5]
        elif kind == "pink":
            cap, hi, mid, sh = pink[5], pink[4], pink[3], pink[1]
            lbl = white[6]
        else:
            cap, hi, mid, sh = orange[5], blue[5], blue[4], blue[2]
            lbl = white[6]

        c.hline(jx + 1, jx + 2, jy, cap)
        c.hline(jx + 1, jx + 3, jy + 1, hi)
        c.span(jx, jy + 2, jx + 4, jy + 7, mid)
        c.vline(jx, jy + 2, jy + 7, hi)
        c.vline(jx + 4, jy + 3, jy + 7, sh)
        c.set(jx + 3, jy + 2, tile[0])  # negative-space handle hole
        c.set(jx + 3, jy + 3, tile[0])
        c.set(jx + 4, jy + 2, mid)
        c.span(jx + 1, jy + 4, jx + 2, jy + 5, white[6])
        c.set(jx + 2, jy + 5, lbl)

    # Upper Shelf (y=9..16): 4 sculpted handled jugs (teal & pink)
    draw_jug(4, 9, "teal")
    draw_jug(10, 9, "teal")
    draw_jug(16, 9, "pink")
    draw_jug(22, 9, "pink")

    # Mid reinforced shelf lip (y=17..18)
    c.hline(3, 28, 17, white[6])
    c.hline(4, 27, 18, tile[2])
    for px in (6, 12, 18, 24):
        c.set(px, 17, teal[4])
        c.set(px + 1, 17, orange[5])

    # Lower Base Shelf (y=19..26): Powder detergent boxes with handles + jumbo softener jugs
    for bx, col_hi, col_mid in ((4, teal[4], teal[3]), (10, blue[5], blue[4])):
        c.hline(bx + 1, bx + 3, 19, white[6])
        c.hline(bx, bx + 4, 20, white[5])
        c.span(bx, 21, bx + 4, 26, col_mid)
        c.vline(bx, 21, 26, col_hi)
        c.span(bx + 1, 23, bx + 3, 24, white[6])
        c.set(bx + 2, 23, orange[5])
    draw_jug(16, 19, "pink")
    draw_jug(22, 19, "blue")

    # Flush vertical-aligned base deck & kickplate (x=2..29, y=27..29)
    c.hline(2, 29, 27, white[6])
    c.hline(2, 29, 28, tile[3])
    c.hline(3, 28, 29, kuro[0])

    c.save("mc-in-r10-mart-gondola-detergent")


# ---------------------------------------------------------------------------
# 9. mc-in-r10-mart-gondola-household (생활용품 곤돌라, 32x32)
# ---------------------------------------------------------------------------
def build_mart_gondola_household() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    tile = P["tile"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    blue = P["blue"]
    teal = P["teal"]
    pink = P["pink"]
    orange = P["orange"]
    green = P["green"]

    # Ground contact shadow
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Strictly vertical hybrid gondola outer frame (x=2..29 from y=4 to y=28)
    # 5px-deep 3/4 Top canopy plane (y=4..8)
    c.hline(2, 29, 4, steel[3])
    c.span(3, 5, 28, 7, coolwhite[4])
    c.hline(3, 28, 5, coolwhite[5])
    c.hline(2, 29, 8, white[6])
    c.hline(3, 28, 9, kuro[1])

    # Bulky 6-roll toilet paper multipack perched on top-left (x=4..13, y=1..6)
    for rx in (4, 7, 10):
        c.hline(rx, rx + 2, 1, white[6])
        c.span(rx, 2, rx + 2, 6, white[5])
        c.set(rx + 1, 1, steel[3])  # roll core dot on top
        c.hline(rx, rx + 2, 4, blue[4])
    c.vline(13, 2, 6, coolwhite[2])

    # Frame uprights & center vertical divider (Left Shelves x=3..17 vs Right Pegboard x=18..28)
    c.vline(2, 4, 28, steel[2])
    c.vline(3, 9, 27, coolwhite[5])
    c.vline(17, 9, 26, steel[3])
    c.vline(28, 9, 27, coolwhite[3])
    c.vline(29, 4, 28, kuro[1])

    # LEFT BAY (x=4..16): Dark cavity contrasting sharply with white tissue/towel packs
    c.span(4, 10, 16, 26, kuro[1])
    # Mid shelf (y=10..16): Two 4-roll toilet paper packs with distinct 1px gap between packs
    for px, band_c in ((4, pink[3]), (11, teal[3])):
        for rx in (px, px + 3):
            c.hline(rx, rx + 1, 10, white[6])
            c.span(rx, 11, rx + 1, 16, white[5])
        c.vline(px + 2, 11, 16, coolwhite[3])
        c.hline(px, px + 4, 13, band_c)
        c.hline(px, px + 4, 14, band_c)
        c.set(px + 1, 13, white[6])
    # Mid shelf bar (y=17)
    c.hline(4, 16, 17, coolwhite[5])
    c.set(6, 17, orange[5])
    c.set(13, 17, orange[5])

    # Bottom left bay (y=18..26): Tall jumbo 2-roll kitchen towel packs
    for kx, band_c in ((4, orange[4]), (11, green[4])):
        for rx in (kx, kx + 3):
            c.hline(rx, rx + 1, 18, cream[6])
            c.span(rx, 19, rx + 1, 26, white[5])
        c.vline(kx + 2, 19, 26, coolwhite[3])
        c.hline(kx, kx + 4, 22, band_c)
        c.hline(kx, kx + 4, 23, white[6])

    # RIGHT BAY (x=18..27, y=10..26): Darker steel-blue pegboard so hanging toothbrush cards pop!
    c.span(18, 10, 27, 26, tile[2])
    for py in range(10, 26, 2):
        for px in range(19, 27, 2):
            c.set(px, py, tile[1])

    # Row 1 hanging toothbrush blister cards (y=10..16): 3 distinct cards with 1px spacing
    for bx, handle_c in ((19, teal[4]), (22, pink[4]), (25, orange[4])):
        c.set(bx, 10, steel[6])           # metal peg hook
        c.span(bx, 11, bx + 1, 16, white[5])
        c.set(bx, 12, white[6])           # white brush bristle head
        c.vline(bx, 13, 16, handle_c)     # colored toothbrush handle

    # Row 2 hanging toothbrush blister cards (y=18..25)
    for bx, handle_c in ((19, blue[4]), (22, green[4]), (25, pink[3])):
        c.set(bx, 18, steel[6])
        c.span(bx, 19, bx + 1, 25, white[5])
        c.set(bx, 20, white[6])
        c.vline(bx, 21, 25, handle_c)

    # Flush vertical-aligned base deck & kickplate (x=2..29, y=27..29)
    c.hline(2, 29, 27, white[6])
    c.hline(2, 29, 28, steel[3])
    c.hline(3, 28, 29, kuro[0])

    c.save("mc-in-r10-mart-gondola-household")


# ---------------------------------------------------------------------------
# 10. mc-in-r10-mart-gondola-ramen (라면 곤돌라(빨강), 32x32)
# ---------------------------------------------------------------------------
def build_mart_gondola_ramen() -> None:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    maple = P["maple"]
    red = P["red"]
    orange = P["orange"]
    cha = P["cha"]
    green = P["green"]

    # Ground contact shadow
    c.hline(3, 30, 30, ink[0])
    c.hline(4, 29, 31, ink[0])

    # Strictly vertical gondola outer frame (x=2..29 from y=3 to y=28)
    # 5px-deep 3/4 Top canopy plane (y=3..7) with fiery red ramen header
    c.hline(2, 29, 3, kuro[1])
    c.span(3, 4, 28, 6, steel[4])
    c.hline(3, 28, 4, steel[5])
    c.hline(2, 29, 7, maple[4])
    c.hline(3, 28, 8, maple[1])
    for lx in (6, 10, 14, 18, 22, 26):
        c.set(lx, 7, orange[5])

    # Top promo display: stacked cup-ramen pyramid on top-right (x=19..25, y=1..5)
    for cx, cy, cup_c in ((19, 3, maple[4]), (23, 3, orange[4]), (21, 1, maple[4])):
        c.hline(cx, cx + 2, cy, white[6])
        c.span(cx, cy + 1, cx + 2, cy + 2, cup_c)
        c.set(cx + 1, cy + 1, white[5])

    # Dark warm gondola interior & uprights (y=9..26)
    c.vline(2, 3, 28, kuro[1])
    c.vline(3, 8, 27, steel[3])
    c.vline(28, 8, 27, steel[2])
    c.vline(29, 3, 28, kuro[0])
    c.span(4, 9, 27, 26, kuro[0])

    # Tier 1 (y=9..12): Sturdy tapered Cup Ramen bowls (4px foil rim -> 3px cup sleeve!)
    cup_specs = [
        (4, maple[4], maple[2], white[6]),    # Shin red cup
        (9, maple[4], maple[2], orange[5]),   # Spicy gold-red cup
        (14, orange[4], orange[2], white[6]), # Sesame/Jin orange cup
        (19, kuro[2], kuro[1], maple[4]),     # Black fire-noodle cup
        (24, red[4], maple[2], white[6]),     # Kimchi bowl cup
    ]
    for cx, hi, sh, band_c in cup_specs:
        c.hline(cx, cx + 3, 9, white[6])      # 4px foil lid overhang
        c.set(cx + 2, 9, orange[4])
        c.span(cx, 10, cx + 2, 12, hi)        # 3px sturdy cup body
        c.vline(cx + 2, 10, 12, sh)
        c.hline(cx, cx + 1, 11, band_c)       # cup label band

    # Shelf 1 rail + yellow promo talkers (y=13..14)
    c.hline(3, 28, 13, coolwhite[4])
    for tx in (6, 15, 24):
        c.span(tx, 13, tx + 1, 14, orange[5])

    # Tier 2 (y=15..19): Crinkled 5-pack Ramen Pouches (red & orange!)
    pouch_specs = [
        (4, maple[4], maple[2], kuro[0], orange[5]),
        (9, maple[4], maple[2], kuro[0], orange[5]),
        (14, orange[4], orange[2], maple[4], white[6]),
        (19, orange[4], orange[2], green[3], white[6]),
        (24, red[4], maple[3], white[6], orange[5]),
    ]
    for px, hi, sh, emblem, dot in pouch_specs:
        c.span(px, 15, px + 3, 19, hi)
        c.vline(px + 3, 15, 19, sh)
        c.span(px + 1, 17, px + 2, 18, emblem)
        c.set(px + 1, 17, dot)
        c.set(px, 15, orange[5])

    # Shelf 2 rail + promo tags (y=20)
    c.hline(3, 28, 20, coolwhite[4])
    for tx in (5, 12, 20):
        c.hline(tx, tx + 1, 20, orange[5])

    # Tier 3 (y=21..26): Open kraft cartons holding ramen packs & stacked king-bowls
    c.span(4, 24, 11, 26, cha[5])
    c.hline(4, 11, 26, cha[3])
    for rx in (5, 8):
        c.span(rx, 21, rx + 2, 23, maple[4])
        c.set(rx + 1, 22, orange[5])
    c.span(12, 24, 19, 26, cha[5])
    c.hline(12, 19, 26, cha[3])
    for rx in (13, 16):
        c.span(rx, 21, rx + 2, 23, orange[4])
        c.set(rx + 1, 22, white[6])
    for bx, col in ((21, maple[4]), (24, orange[4])):
        c.hline(bx, bx + 2, 21, white[6])
        c.span(bx, 22, bx + 2, 23, col)
        c.hline(bx, bx + 2, 24, white[5])
        c.span(bx, 25, bx + 2, 26, col)

    # Flush vertical-aligned base deck with red accent bumper (x=2..29, y=27..29)
    c.hline(2, 29, 27, coolwhite[5])
    c.hline(2, 29, 28, maple[3])
    c.hline(3, 28, 29, kuro[0])

    c.save("mc-in-r10-mart-gondola-ramen")


def main() -> None:
    build_mart_drink_open()
    build_mart_fruit_apple()
    build_mart_fruit_banana()
    build_mart_fruit_orange()
    build_mart_fruit_watermelon()
    build_mart_gondola_cans()
    build_mart_gondola_cereal()
    build_mart_gondola_detergent()
    build_mart_gondola_household()
    build_mart_gondola_ramen()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
