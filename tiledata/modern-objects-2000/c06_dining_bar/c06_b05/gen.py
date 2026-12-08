#!/usr/bin/env python3
"""1-Pass Blank-Slate Generator for Modern Objects 2,000 — Batch c06_b05.

Fast-Food, Burger, Pizza, Diner & Food-Court (10 items).
Strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip().lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


R = _load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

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

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# Reusable miniature pixel food / diner details
# ---------------------------------------------------------------------------
def draw_mini_burger(cv: Canvas, x: int, y: int) -> None:
    """5x5 crisp sesame cheeseburger at top-left (x, y)."""
    cv.hline(x + 1, x + 3, y, C("orange", 4))
    cv.set(x + 2, y, C("white", 6))  # sesame seed glint
    cv.hline(x, x + 4, y + 1, C("orange", 4))
    cv.set(x + 1, y + 1, C("orange", 5))
    cv.set(x + 3, y + 1, C("cream", 6))
    cv.hline(x, x + 4, y + 2, C("green", 4))  # crisp lettuce
    cv.set(x + 1, y + 2, C("yellow", 5))  # melted cheddar corner
    cv.set(x + 3, y + 2, C("yellow", 4))
    cv.hline(x, x + 4, y + 3, C("wood", 2))  # seared beef patty
    cv.set(x + 1, y + 3, C("wood", 3))
    cv.hline(x + 1, x + 3, y + 4, C("orange", 3))  # bottom bun


def draw_mini_cup(cv: Canvas, x: int, y: int, stripe: tuple[int, int, int, int]) -> None:
    """3x6 soda cup with dome lid and straw."""
    cv.set(x + 2, y, C("red", 4))  # straw tip
    cv.set(x + 1, y + 1, C("red", 4))
    cv.hline(x, x + 2, y + 2, C("white", 6))  # dome lid
    cv.hline(x, x + 2, y + 3, stripe)
    cv.set(x, y + 3, C("white", 5))
    cv.hline(x, x + 2, y + 4, C("white", 5))
    cv.set(x + 1, y + 4, stripe)
    cv.hline(x, x + 2, y + 5, stripe)


# ---------------------------------------------------------------------------
# 1. mo2k-c06-burger-order-cnt (4x2 = 64x32, Form Class B)
# ---------------------------------------------------------------------------
def gen_burger_order_cnt() -> Path:
    cv = Canvas(4, 2)
    sh = C("asphalt", 0)
    # Ground contact shadow (bottom-right)
    cv.rect(61, 14, 62, 30, sh)
    cv.hline(4, 62, 31, sh)

    # Lower counter box (x=2..60, y=9..30)
    # 3/4 Countertop flat surface: 8px deep (y=9..16)
    cv.box(2, 9, 60, 16, C("cream", 0), C("cream", 5))
    cv.hline(3, 59, 9, C("cream", 1))
    cv.rect(3, 10, 38, 12, C("cream", 6))  # top-left warm sheen
    cv.vline(21, 10, 15, C("cream", 4))  # countertop panel seams
    cv.vline(41, 10, 15, C("cream", 4))
    cv.hline(3, 59, 16, C("white", 6))  # crisp front counter bullnose

    # Overhang eave shadow
    cv.hline(2, 60, 17, C("maple", 0))

    # Front burger-brand counter fascia (y=18..28)
    cv.vline(2, 18, 29, C("wood", 0))
    cv.vline(60, 18, 29, C("wood", 0))
    # Vibrant burger-red & golden-yellow brand stripe (y=18..20)
    cv.hline(3, 59, 18, C("red", 4))
    cv.hline(3, 59, 19, C("red", 3))
    cv.hline(3, 59, 20, C("yellow", 4))
    # Cream pilasters & 3 warm slatted cedar panels (y=21..28)
    cv.rect(3, 21, 59, 28, C("cream", 4))
    cv.vline(3, 21, 28, C("cream", 5))
    for px0, px1 in ((5, 19), (23, 39), (43, 57)):
        cv.box(px0, 21, px1, 28, C("wood", 1), C("cedar", 3))
        cv.hline(px0 + 1, px1 - 1, 21, C("orange", 4))  # warm under-counter LED accent
        for sx in range(px0 + 1, px1):
            tone = C("cedar", 5) if (sx - px0) % 2 == 1 else C("cedar", 2)
            cv.vline(sx, 22, 27, tone)
    # Recessed dark kickplate plinth (y=29..30)
    cv.hline(3, 59, 29, C("kuro", 1))
    cv.hline(2, 60, 30, C("kuro", 0))

    # Dual Slim POS terminals (Class B! 1px slim top bezel, NO thick CRT top)
    for sx in (6, 24):
        # Countertop contact shadow + stand base & slim neck
        cv.hline(sx + 4, sx + 8, 14, C("cream", 3))
        cv.rect(sx + 4, 12, sx + 7, 13, C("steel", 2))
        cv.hline(sx + 4, sx + 7, 12, C("steel", 5))
        cv.rect(sx + 5, 10, sx + 6, 11, C("steel", 3))
        # Slim LCD screen (12x8, y=2..9)
        cv.box(sx, 2, sx + 11, 9, C("kuro", 0), C("kuro", 1))
        cv.hline(sx + 1, sx + 10, 2, C("kuro", 3))  # 1px slim top bezel highlight
        # Colorful POS menu button grid
        cv.rect(sx + 1, 3, sx + 2, 4, C("red", 3))
        cv.rect(sx + 4, 3, sx + 5, 4, C("orange", 4))
        cv.rect(sx + 1, 6, sx + 2, 7, C("yellow", 4))
        cv.rect(sx + 4, 6, sx + 5, 7, C("green", 3))
        # White receipt / order total column on right of screen
        cv.rect(sx + 7, 3, sx + 10, 8, C("white", 5))
        cv.hline(sx + 7, sx + 10, 3, C("blue", 3))
        cv.hline(sx + 8, sx + 9, 7, C("green", 4))
        # Customer NFC / card terminal pad in front of POS
        cv.rect(sx + 12, 12, sx + 14, 14, C("kuro", 0))
        cv.set(sx + 13, 12, C("blue", 4))
        cv.set(sx + 13, 13, C("green", 5))

    # Serving Tray with Burger, Fries & Soda on Countertop (x=40..51, y=7..15)
    cv.hline(41, 52, 15, C("cream", 3))
    cv.box(40, 10, 51, 14, C("red", 1), C("red", 3))
    cv.hline(41, 50, 10, C("red", 4))
    draw_mini_burger(cv, 41, 8)
    # Mini red fry carton
    cv.rect(46, 10, 48, 13, C("red", 2))
    cv.set(47, 11, C("yellow", 4))
    cv.hline(46, 48, 9, C("yellow", 5))
    cv.set(47, 8, C("yellow", 4))
    # Soda cup
    draw_mini_cup(cv, 49, 7, C("blue", 4))

    # Stainless Cup & Napkin Dispenser Tower on Right (x=53..59, y=2..14)
    cv.box(53, 5, 58, 14, C("steel", 0), C("steel", 4))
    cv.vline(54, 6, 13, C("steel", 5))
    cv.vline(57, 6, 13, C("steel", 2))
    # Stacked cups rising out in 3/4 ellipse caps
    cv.rect(54, 2, 57, 5, C("red", 3))
    cv.hline(54, 57, 2, C("white", 6))
    cv.hline(54, 57, 4, C("white", 5))
    # Napkin caddy beside tower
    cv.rect(52, 11, 54, 14, C("steel", 2))
    cv.rect(52, 10, 53, 11, C("white", 6))

    return cv.save("mo2k-c06-burger-order-cnt")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-soda-fountain-8 (2x2 = 32x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_soda_fountain_8() -> Path:
    cv = Canvas(2, 2)
    sh = C("asphalt", 0)
    cv.rect(30, 11, 30, 30, sh)
    cv.hline(3, 30, 31, sh)

    # Main stainless body (x=1..29, y=2..30)
    # Class A 6px deep 3/4 flat top (y=2..7)
    cv.box(1, 2, 29, 7, C("steel", 0), C("steel", 4))
    cv.rect(2, 3, 20, 5, C("steel", 5))
    cv.hline(2, 24, 3, C("steel", 6))
    # Top ice-hopper hatch seam
    cv.box(7, 3, 23, 6, C("steel", 2), C("steel", 4))
    cv.hline(8, 22, 4, C("steel", 5))
    cv.hline(13, 17, 5, C("kuro", 1))
    # Crisp 1px front top edge (y=8)
    cv.hline(1, 29, 8, C("coolwhite", 5))
    cv.set(1, 8, C("steel", 0))
    cv.set(29, 8, C("steel", 0))

    # Illuminated cold drink graphic marquee (y=9..14)
    cv.box(1, 9, 29, 14, C("steel", 0), C("blue", 3))
    cv.hline(2, 28, 10, C("blue", 4))
    cv.hline(2, 28, 11, C("glass", 5))
    cv.hline(2, 28, 12, C("glass", 6))
    cv.hline(2, 28, 13, C("blue", 2))
    # Cola red disc left, ice splash center, orange/lime disc right
    cv.rect(4, 10, 7, 12, C("red", 3))
    cv.set(5, 11, C("white", 6))
    cv.rect(13, 10, 17, 13, C("coolwhite", 5))
    cv.rect(14, 11, 16, 12, C("glass", 4))
    cv.rect(22, 10, 24, 12, C("orange", 4))
    cv.rect(25, 11, 27, 13, C("green", 4))

    # Recessed dispensing alcove (y=15..23)
    cv.box(1, 15, 29, 23, C("steel", 0), C("steel", 1))
    cv.vline(2, 15, 23, C("steel", 4))  # left cheek
    cv.vline(28, 15, 23, C("steel", 3))  # right cheek

    # 8 distinct flavor badges + nozzles + levers, flanking central ice chute!
    flavors = [
        (3, C("red", 3), C("red", 4)),        # 1. Classic Cola
        (6, C("blue", 3), C("blue", 5)),      # 2. Diet / Blue Cola
        (9, C("orange", 3), C("orange", 5)),  # 3. Orange Soda
        (12, C("green", 3), C("green", 5)),   # 4. Lemon-Lime
        (17, C("pink", 3), C("pink", 5)),     # 5. Cherry / Berry
        (20, C("yellow", 3), C("yellow", 5)), # 6. Lemonade
        (23, C("cha", 3), C("cha", 5)),       # 7. Root Beer / Iced Tea
        (26, C("teal", 3), C("teal", 5)),     # 8. Sparkling Melon/Soda
    ]
    for fx, c_dark, c_lit in flavors:
        cv.rect(fx, 16, fx + 1, 18, c_dark)
        cv.set(fx, 16, c_lit)
        cv.set(fx + 1, 17, C("white", 6))
        cv.hline(fx, fx + 1, 19, C("kuro", 0))
        cv.set(fx, 20, C("steel", 5))
        cv.set(fx, 21, C("steel", 4))

    # Central stainless Ice Chute (x=14..16)
    cv.rect(14, 15, 16, 19, C("steel", 5))
    cv.vline(15, 16, 18, C("coolwhite", 5))
    cv.set(15, 19, C("kuro", 0))
    cv.vline(15, 20, 22, C("steel", 6))  # ice push lever

    # Protruding 3/4 slotted drip tray (y=23..26)
    cv.box(1, 23, 29, 26, C("steel", 0), C("kuro", 1))
    for gx in range(3, 28, 2):
        cv.vline(gx, 24, 25, C("steel", 4))
    cv.hline(2, 28, 26, C("steel", 6))  # bright front lip

    # Filling cup sitting on drip grate under nozzle #2 (x=6..8, y=21..24)
    cv.rect(6, 21, 8, 24, C("white", 5))
    cv.vline(7, 21, 24, C("red", 3))
    cv.hline(6, 8, 21, C("glass", 6))

    # Lower stainless cabinet skirt (y=27..30)
    cv.box(1, 27, 29, 30, C("steel", 0), C("steel", 3))
    cv.hline(2, 28, 27, C("steel", 2))
    cv.hline(2, 18, 28, C("steel", 4))
    cv.hline(2, 28, 30, C("kuro", 0))

    return cv.save("mo2k-c06-soda-fountain-8")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-fries-warmer-bin (2x2 = 32x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_fries_warmer_bin() -> Path:
    cv = Canvas(2, 2)
    sh = C("asphalt", 0)
    cv.rect(29, 13, 30, 30, sh)
    cv.hline(4, 30, 31, sh)

    # Upper infrared heat-lamp canopy hood (x=3..27, y=2..9)
    # 5px deep flat 3/4 stainless top (y=2..6)
    cv.box(3, 2, 27, 6, C("steel", 0), C("steel", 4))
    cv.rect(4, 3, 20, 5, C("steel", 5))
    cv.hline(4, 22, 3, C("steel", 6))
    cv.hline(3, 27, 7, C("coolwhite", 5))  # 1px front lip
    cv.set(3, 7, C("steel", 0))
    cv.set(27, 7, C("steel", 0))
    # Glowing warm-orange infrared heating bar underneath hood (y=8..9)
    cv.box(4, 8, 26, 9, C("orange", 1), C("orange", 4))
    cv.hline(6, 24, 8, C("yellow", 5))
    cv.hline(7, 23, 9, C("orange", 5))

    # Left & right stainless support posts bathed in warm orange glow (y=9..13)
    cv.rect(4, 9, 5, 13, C("steel", 2))
    cv.vline(5, 9, 13, C("orange", 4))
    cv.rect(25, 9, 26, 13, C("steel", 2))
    cv.vline(25, 9, 13, C("orange", 4))
    # Warm heated back-splash mirror glow (x=6..24, y=10..12)
    cv.rect(6, 10, 24, 12, C("orange", 2))
    cv.hline(8, 20, 10, C("orange", 3))

    # Deep 3/4 stainless fry-warming dump pan (x=2..28, y=12..21)
    cv.box(2, 12, 28, 21, C("steel", 0), C("steel", 2))
    cv.hline(3, 27, 12, C("steel", 5))
    cv.vline(3, 13, 20, C("steel", 5))
    cv.vline(27, 13, 20, C("steel", 4))
    cv.vline(20, 13, 20, C("steel", 4))  # divider for carton bagging rack

    # Golden mountain of crispy French fries (x=4..19, y=11..20)
    cv.rect(4, 14, 19, 20, C("orange", 3))
    cv.rect(5, 12, 18, 19, C("yellow", 3))
    cv.rect(7, 11, 16, 17, C("yellow", 4))
    fry_sticks = [
        (5, 14, 7, 14, C("yellow", 5)),
        (8, 12, 11, 12, C("yellow", 5)),
        (11, 11, 14, 11, C("cream", 6)),  # salted hot highlight peak!
        (6, 16, 9, 16, C("yellow", 5)),
        (10, 14, 13, 14, C("yellow", 5)),
        (7, 18, 10, 18, C("yellow", 5)),
        (11, 17, 13, 17, C("orange", 5)),
        (15, 18, 18, 18, C("yellow", 5)),
        (5, 19, 8, 19, C("orange", 4)),
        (9, 13, 9, 15, C("orange", 4)),
        (13, 12, 13, 14, C("orange", 5)),
        (17, 13, 18, 13, C("yellow", 5)),
        (6, 13, 7, 13, C("orange", 5)),
        (11, 19, 14, 19, C("yellow", 5)),
    ]
    for x0, y0, x1, y1, col in fry_sticks:
        cv.rect(x0, y0, x1, y1, col)
    for cx, cy in ((6, 15), (10, 15), (12, 13), (8, 17), (14, 19), (18, 17), (5, 17)):
        cv.set(cx, cy, C("orange", 2))

    # Silver stainless fry bagger scoop resting in fries (x=14..18, y=14..17)
    cv.rect(14, 15, 17, 17, C("steel", 5))
    cv.hline(14, 16, 15, C("coolwhite", 5))
    cv.set(14, 17, C("steel", 3))
    cv.set(18, 14, C("kuro", 1))  # handle
    cv.set(17, 14, C("steel", 3))

    # Right bagging rack holding 2 stuffed red fry cartons (x=21..26, y=12..19)
    for bx in (21, 24):
        cv.rect(bx, 15, bx + 2, 19, C("red", 3))
        cv.vline(bx, 15, 19, C("red", 4))
        cv.set(bx + 1, 17, C("yellow", 4))
        cv.rect(bx, 13, bx + 2, 14, C("yellow", 5))
        cv.set(bx + 1, 12, C("orange", 5))

    # Front bullnose & lower stainless cabinet (x=2..28, y=21..30)
    cv.hline(3, 27, 21, C("coolwhite", 5))
    cv.hline(2, 28, 22, C("steel", 1))
    cv.box(2, 23, 28, 30, C("steel", 0), C("steel", 3))
    cv.rect(3, 23, 15, 28, C("steel", 4))
    # Glowing orange heat rocker switch & temp LED
    cv.rect(4, 24, 5, 25, C("orange", 5))
    cv.rect(7, 24, 10, 25, C("kuro", 1))
    cv.set(8, 24, C("red", 4))
    cv.set(9, 24, C("yellow", 4))
    # Twin cabinet doors
    cv.box(4, 26, 14, 29, C("steel", 2), C("steel", 4))
    cv.box(16, 26, 26, 29, C("steel", 2), C("steel", 3))
    cv.vline(13, 27, 28, C("steel", 1))
    cv.vline(17, 27, 28, C("steel", 5))
    cv.hline(2, 28, 30, C("kuro", 0))

    return cv.save("mo2k-c06-fries-warmer-bin")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-softserve-machine (2x2 = 32x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_softserve_machine() -> Path:
    cv = Canvas(2, 2)
    sh = C("asphalt", 0)
    cv.rect(30, 19, 30, 30, sh)
    cv.hline(3, 30, 31, sh)

    # Main twin-twist soft-serve machine body (x=1..20, y=2..30)
    # 6px deep 3/4 flat top (y=2..7) with twin hopper lids
    cv.box(1, 2, 20, 7, C("steel", 0), C("steel", 4))
    cv.hline(2, 19, 3, C("steel", 6))
    for hx in (3, 11):
        cv.box(hx, 3, hx + 7, 6, C("steel", 2), C("steel", 5))
        cv.hline(hx + 2, hx + 5, 4, C("kuro", 1))  # lid handle
    cv.hline(1, 20, 8, C("coolwhite", 5))
    cv.set(1, 8, C("steel", 0))
    cv.set(20, 8, C("steel", 0))

    # Upper fascia with digital readout & soft-serve swirl icon (y=9..14)
    cv.box(1, 9, 20, 14, C("steel", 0), C("coolwhite", 4))
    cv.hline(2, 19, 9, C("steel", 2))
    cv.rect(3, 10, 8, 13, C("kuro", 1))
    cv.hline(4, 5, 11, C("green", 4))
    cv.hline(6, 7, 11, C("blue", 4))
    # Cute swirl badge on right of fascia
    cv.rect(12, 10, 17, 13, C("pink", 1))
    cv.hline(13, 15, 11, C("white", 6))
    cv.hline(14, 16, 12, C("pink", 4))

    # Front freezer manifold & 3 pull levers (y=14..21)
    cv.box(1, 14, 20, 23, C("steel", 0), C("steel", 2))
    cv.box(3, 15, 18, 19, C("steel", 1), C("coolwhite", 5))
    # 3 vertical pull handles: left vanilla, center twist, right strawberry
    handles = [
        (5, C("white", 6), C("cream", 5)),
        (10, C("white", 6), C("pink", 4)),
        (15, C("pink", 4), C("pink", 3)),
    ]
    for lx, c1, c2 in handles:
        cv.set(lx, 13, c1)
        cv.set(lx + 1, 13, c2)
        cv.set(lx, 14, c1)
        cv.set(lx + 1, 14, c2)
        cv.vline(lx, 15, 17, C("kuro", 1))
        cv.vline(lx + 1, 15, 17, C("steel", 4))
        # Star extrusion nozzle below block
        cv.hline(lx, lx + 1, 20, C("coolwhite", 5))

    # Protruding slotted drip tray (x=2..19, y=22..24)
    cv.box(2, 22, 19, 24, C("steel", 0), C("kuro", 1))
    for gx in range(4, 18, 2):
        cv.set(gx, 23, C("steel", 4))
    cv.hline(3, 18, 24, C("steel", 6))

    # Lower stainless compressor cabinet with vent louvers (y=25..30)
    cv.box(1, 25, 20, 30, C("steel", 0), C("steel", 4))
    for ly in (26, 28):
        cv.hline(4, 10, ly, C("steel", 1))
        cv.hline(12, 17, ly, C("steel", 1))
    cv.hline(1, 20, 30, C("kuro", 0))

    # Side Waffle-Cone Stand & Acrylic Cone Dispenser (x=20..29, y=6..30)
    # Stainless side stand (4px 3/4 top y=18..21, front y=22..30)
    cv.box(20, 18, 29, 21, C("steel", 0), C("steel", 5))
    cv.hline(21, 28, 21, C("coolwhite", 5))
    cv.box(20, 22, 29, 30, C("steel", 0), C("steel", 3))
    cv.box(22, 24, 27, 28, C("steel", 2), C("steel", 4))
    cv.hline(20, 29, 30, C("kuro", 0))

    # Clear vertical waffle-cone dispenser tube on left of side stand (x=21..24, y=6..18)
    cv.box(21, 6, 24, 18, C("glass", 2), C("cedar", 4))
    cv.vline(21, 7, 17, C("glass", 6))
    for wy in range(8, 18, 2):
        cv.set(22, wy, C("orange", 4))
        cv.set(23, wy + 1, C("cedar", 2))
        cv.set(23, wy, C("orange", 5))
    cv.hline(21, 24, 6, C("steel", 5))

    # Separated 1px gap at x=25, then freshly swirled twin-twist cone at x=26..29!
    # Crisp golden waffle cone (y=16..19)
    cv.hline(26, 29, 16, C("orange", 4))
    cv.set(27, 16, C("orange", 5))
    cv.hline(27, 28, 17, C("cedar", 4))
    cv.hline(27, 28, 18, C("cedar", 3))
    cv.set(27, 19, C("cedar", 2))
    # Vanilla + Strawberry twin-twist swirl spire (y=11..15)
    cv.set(27, 11, C("white", 6))
    cv.set(27, 12, C("white", 6))
    cv.set(28, 12, C("pink", 4))
    cv.hline(26, 29, 13, C("white", 6))
    cv.set(28, 13, C("pink", 4))
    cv.set(29, 13, C("pink", 3))
    cv.hline(26, 29, 14, C("pink", 4))
    cv.set(26, 14, C("white", 6))
    cv.set(27, 14, C("white", 5))
    cv.hline(26, 29, 15, C("white", 5))
    cv.set(28, 15, C("pink", 3))

    return cv.save("mo2k-c06-softserve-machine")


# ---------------------------------------------------------------------------
# 5. mo2k-c06-pizza-warmer-case (2x2 = 32x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_pizza_warmer_case() -> Path:
    cv = Canvas(2, 2)
    sh = C("asphalt", 0)
    cv.rect(29, 12, 30, 30, sh)
    cv.hline(5, 30, 31, sh)

    # Top pizzeria red & stainless canopy (x=3..28, y=2..9)
    # 5px deep flat 3/4 top (y=2..6)
    cv.box(3, 2, 28, 6, C("red", 0), C("red", 3))
    cv.rect(4, 3, 20, 5, C("red", 4))
    # Central motor cap on roof
    cv.box(12, 3, 19, 5, C("steel", 1), C("steel", 5))
    cv.hline(13, 18, 3, C("steel", 6))
    # 1px front lip & red marquee header (y=7..9)
    cv.hline(3, 28, 7, C("red", 5))
    cv.set(3, 7, C("red", 0))
    cv.set(28, 7, C("red", 0))
    cv.box(3, 8, 28, 9, C("red", 0), C("red", 2))
    for px in (9, 11, 13, 15, 17, 19, 21):
        cv.set(px, 8, C("yellow", 5))

    # Warm-lit glass display chamber (x=4..27, y=10..24)
    cv.box(4, 10, 27, 24, C("steel", 0), C("orange", 1))
    # Warm interior glow + top heat bar
    cv.hline(5, 26, 10, C("yellow", 5))
    cv.rect(5, 11, 26, 23, C("wood", 2))
    cv.rect(6, 11, 25, 22, C("orange", 1))
    # Central rotating chrome spindle
    cv.vline(15, 11, 23, C("steel", 5))
    cv.vline(16, 11, 23, C("steel", 3))

    # Draw 2 distinct rotating round wire carousel tiers with individual triangular pepperoni slices
    # and a visible missing-slice wire gap so the round carousel + wedge slices pop!
    def draw_pizza_carousel(ty: int, gap_side: str) -> None:
        # Round chrome wire tray ellipse (x=6..25, y=ty..ty+4)
        cv.hline(9, 22, ty, C("steel", 3))
        cv.set(7, ty + 1, C("steel", 4))
        cv.set(8, ty + 1, C("steel", 3))
        cv.set(23, ty + 1, C("steel", 3))
        cv.set(24, ty + 1, C("steel", 4))
        cv.hline(8, 23, ty + 4, C("steel", 5))
        cv.set(6, ty + 2, C("steel", 5))
        cv.set(7, ty + 3, C("steel", 5))
        cv.set(25, ty + 2, C("steel", 4))
        cv.set(24, ty + 3, C("steel", 4))

        # Left pizza wedge (x=7..14, pointing right toward spindle x=15)
        if gap_side != "L":
            cv.vline(7, ty + 1, ty + 3, C("orange", 4))   # outer golden crust
            cv.vline(8, ty + 1, ty + 3, C("yellow", 5))   # melted mozzarella
            cv.vline(9, ty + 1, ty + 3, C("yellow", 4))
            cv.vline(10, ty + 1, ty + 2, C("yellow", 5))
            cv.vline(11, ty + 1, ty + 2, C("yellow", 4))
            cv.set(12, ty + 2, C("yellow", 5))
            cv.set(13, ty + 2, C("yellow", 4))            # slice tip!
            cv.set(9, ty + 2, C("red", 3))                # pepperoni!
            cv.set(11, ty + 1, C("red", 2))

        # Front-center pizza wedge (x=12..19, crust along front rim y=ty+3)
        cv.hline(12, 18, ty + 3, C("orange", 4))          # front golden crust arc
        cv.hline(13, 17, ty + 2, C("yellow", 5))          # cheese body
        cv.hline(14, 16, ty + 1, C("yellow", 4))          # tip toward center spindle
        cv.set(14, ty + 2, C("red", 2))                   # pepperoni
        cv.set(16, ty + 2, C("red", 3))
        cv.set(15, ty + 3, C("orange", 5))

        # Right pizza wedge (x=17..24, pointing left toward spindle x=16)
        if gap_side != "R":
            cv.vline(24, ty + 1, ty + 3, C("orange", 4))  # outer crust
            cv.vline(23, ty + 1, ty + 3, C("yellow", 4))
            cv.vline(22, ty + 1, ty + 3, C("yellow", 5))
            cv.vline(21, ty + 1, ty + 2, C("yellow", 4))
            cv.vline(20, ty + 1, ty + 2, C("yellow", 5))
            cv.set(19, ty + 2, C("yellow", 4))            # slice tip!
            cv.set(22, ty + 2, C("red", 2))               # pepperoni
            cv.set(20, ty + 1, C("red", 3))
            cv.set(21, ty + 2, C("green", 4))             # basil leaf!
        else:
            # Exposed silver wire spokes in the missing-slice gap!
            cv.hline(18, 23, ty + 2, C("steel", 3))

    draw_pizza_carousel(12, "R")  # upper rack has 1 slice taken on right -> super clear!
    draw_pizza_carousel(18, "none")  # lower rack full of slices!

    # Front glass corner frames & diagonal glass specular glints
    cv.vline(4, 10, 24, C("steel", 1))
    cv.vline(5, 11, 23, C("glass", 5))
    cv.vline(26, 11, 23, C("steel", 3))
    cv.vline(27, 10, 24, C("steel", 0))
    for gx, gy in ((6, 13), (7, 12), (6, 19), (7, 18)):
        cv.set(gx, gy, C("glass", 6))

    # Lower heated stainless & red counter base (x=3..28, y=24..30)
    cv.hline(3, 28, 24, C("coolwhite", 5))
    cv.set(3, 24, C("steel", 0))
    cv.set(28, 24, C("steel", 0))
    cv.box(3, 25, 28, 30, C("steel", 0), C("steel", 3))
    cv.hline(4, 27, 26, C("red", 3))
    cv.hline(4, 27, 27, C("red", 2))
    cv.set(6, 28, C("orange", 5))
    cv.rect(9, 28, 10, 29, C("kuro", 1))
    cv.hline(19, 25, 28, C("white", 5))  # small stack of paper slice plates
    cv.hline(3, 28, 30, C("kuro", 0))

    return cv.save("mo2k-c06-pizza-warmer-case")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-foodcourt-table (3x2 = 48x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_foodcourt_table() -> Path:
    cv = Canvas(3, 2)
    sh = C("asphalt", 0)
    # Crisp segmented ground contact shadows under each seat & central pedestal legs
    cv.rect(4, 14, 10, 15, sh)
    cv.rect(38, 14, 44, 15, sh)
    cv.rect(3, 26, 10, 28, sh)
    cv.rect(38, 26, 45, 28, sh)
    cv.rect(14, 28, 34, 30, sh)

    # Under-frame steel cantilever bars connecting seats to central base
    cv.rect(8, 12, 39, 13, C("steel", 1))
    cv.rect(7, 24, 40, 25, C("steel", 2))

    # Helper for attached molded colorful food-court seats (Class A 4-5px seat top)
    def draw_seat(x0: int, y0: int, side: str, is_front: bool) -> None:
        top_c = C("orange", 5) if is_front else C("orange", 4)
        mid_c = C("orange", 4) if is_front else C("orange", 3)
        shd_c = C("orange", 2)
        out_c = C("orange", 0)
        # Seat pan (8x6, 3/4 flat seat top)
        cv.box(x0, y0 + 2, x0 + 7, y0 + 7, out_c, mid_c)
        cv.rect(x0 + 1, y0 + 3, x0 + 6, y0 + 5, top_c)
        cv.hline(x0 + 1, x0 + 6, y0 + 6, C("orange", 5))  # front seat lip
        cv.hline(x0 + 1, x0 + 6, y0 + 7, shd_c)
        # Outer curved backrest shell (2px thick on outer side)
        if side == "L":
            cv.box(x0, y0, x0 + 2, y0 + 7, out_c, top_c)
            cv.vline(x0 + 1, y0 + 1, y0 + 6, C("yellow", 4))
        else:
            cv.box(x0 + 5, y0, x0 + 7, y0 + 7, out_c, top_c)
            cv.vline(x0 + 6, y0 + 1, y0 + 6, C("orange", 4))
        # Steel support post under seat
        lx = x0 + 3
        cv.rect(lx, y0 + 8, lx + 1, y0 + 10, C("steel", 2))

    # 2 Rear seats (slightly higher & shaded)
    draw_seat(3, 4, "L", False)
    draw_seat(37, 4, "R", False)

    # Central table steel pedestal legs (y=21..29)
    for lx in (16, 29):
        cv.rect(lx, 21, lx + 2, 29, C("steel", 1))
        cv.vline(lx + 1, 21, 28, C("steel", 4))
        cv.hline(lx - 1, lx + 3, 29, C("steel", 3))

    # Central bright laminate tabletop (x=11..36, y=5..20) — 14px deep 3/4 flat top!
    cv.box(11, 5, 36, 18, C("cream", 1), C("white", 5))
    cv.rect(12, 6, 31, 14, C("white", 6))  # bright top-left highlight
    # Warm birch/oak laminate edge band (y=19..20)
    cv.hline(11, 36, 19, C("cedar", 5))
    cv.set(11, 19, C("cedar", 1))
    cv.set(36, 19, C("cedar", 1))
    cv.hline(11, 36, 20, C("cedar", 2))

    # 2 Front seats (lower Y, brighter!)
    draw_seat(2, 16, "L", True)
    draw_seat(38, 16, "R", True)

    # Meal Tray 1 (top-left on table: x=13..22, y=6..11, teal tray)
    cv.box(13, 7, 22, 11, C("teal", 1), C("teal", 3))
    draw_mini_burger(cv, 14, 6)
    cv.rect(19, 8, 20, 10, C("yellow", 5))  # fries
    draw_mini_cup(cv, 20, 5, C("red", 3))

    # Napkin holder in center (x=24..25, y=8..10)
    cv.rect(24, 8, 25, 10, C("steel", 4))
    cv.set(24, 8, C("white", 6))

    # Meal Tray 2 (bottom-right on table: x=25..34, y=12..17, red tray)
    cv.box(25, 12, 34, 17, C("red", 1), C("red", 3))
    draw_mini_burger(cv, 26, 12)
    cv.rect(31, 13, 32, 16, C("red", 4))
    cv.hline(31, 32, 13, C("yellow", 5))  # fry box
    draw_mini_cup(cv, 32, 10, C("blue", 4))

    return cv.save("mo2k-c06-foodcourt-table")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-diner-booth-red (3x2 = 48x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_diner_booth_red() -> Path:
    cv = Canvas(3, 2)
    sh = C("asphalt", 0)
    cv.rect(3, 30, 46, 31, sh)
    cv.rect(45, 10, 46, 30, sh)

    # Left Booth (x=2..15, y=3..29) facing right
    # Seat cushion protruding right (x=8..15, y=11..19, 7px deep 3/4 seat top!)
    cv.box(8, 11, 15, 19, C("maple", 0), C("red", 3))
    cv.hline(9, 14, 12, C("red", 4))
    cv.hline(9, 14, 13, C("maple", 2))
    cv.hline(9, 14, 15, C("red", 4))
    cv.hline(9, 14, 16, C("maple", 2))
    cv.hline(9, 14, 17, C("red", 4))
    cv.hline(9, 14, 18, C("cream", 5))  # subtle retro white front piping
    # Lower seat base front face (x=8..15, y=20..29)
    cv.box(8, 20, 15, 28, C("maple", 0), C("red", 2))
    for rx in (10, 12, 14):
        cv.vline(rx, 21, 27, C("maple", 1))
    cv.hline(8, 15, 29, C("kuro", 1))

    # Left Backrest (x=2..9, y=3..29): plush crimson 5px 3/4 top bolster (y=3..7)
    cv.box(2, 3, 9, 7, C("maple", 0), C("red", 3))
    cv.hline(3, 8, 4, C("red", 4))
    cv.hline(3, 7, 5, C("red", 4))
    for px in (4, 6):
        cv.vline(px, 4, 6, C("maple", 2))
    cv.hline(3, 7, 7, C("cream", 5))  # inner seam piping
    # Left Backrest upholstered front side panel (x=2..9, y=8..28) + chrome trim!
    cv.box(2, 8, 9, 28, C("maple", 0), C("red", 2))
    cv.vline(3, 9, 27, C("red", 3))
    cv.vline(5, 9, 27, C("maple", 2))
    cv.vline(7, 9, 27, C("red", 3))
    cv.vline(8, 4, 28, C("steel", 6))  # gleaming vertical chrome trim
    cv.vline(9, 4, 28, C("steel", 2))
    cv.hline(2, 9, 29, C("kuro", 1))

    # Right Booth (x=32..45, y=3..29) facing left
    cv.box(32, 11, 39, 19, C("maple", 0), C("red", 3))
    cv.hline(33, 38, 12, C("red", 4))
    cv.hline(33, 38, 13, C("maple", 2))
    cv.hline(33, 38, 15, C("red", 4))
    cv.hline(33, 38, 16, C("maple", 2))
    cv.hline(33, 38, 17, C("red", 4))
    cv.hline(33, 38, 18, C("cream", 5))
    cv.box(32, 20, 39, 28, C("maple", 0), C("red", 2))
    for rx in (33, 35, 37):
        cv.vline(rx, 21, 27, C("maple", 1))
    cv.hline(32, 39, 29, C("kuro", 1))

    # Right Backrest (x=38..45, y=3..29): plush crimson 5px 3/4 top bolster
    cv.box(38, 3, 45, 7, C("maple", 0), C("red", 3))
    cv.hline(39, 44, 4, C("red", 4))
    cv.hline(40, 44, 5, C("red", 3))
    for px in (41, 43):
        cv.vline(px, 4, 6, C("maple", 2))
    cv.hline(40, 44, 7, C("cream", 5))
    cv.box(38, 8, 45, 28, C("maple", 0), C("red", 2))
    cv.vline(40, 9, 27, C("red", 3))
    cv.vline(42, 9, 27, C("maple", 2))
    cv.vline(44, 9, 27, C("maple", 1))
    cv.vline(38, 4, 28, C("steel", 6))  # chrome trim strip
    cv.vline(39, 4, 28, C("steel", 3))
    cv.hline(38, 45, 29, C("kuro", 1))

    # Central Chrome Pedestal Base (x=18..29, y=22..30)
    cv.rect(22, 22, 25, 28, C("steel", 2))
    cv.vline(23, 22, 28, C("steel", 6))
    cv.vline(24, 22, 28, C("steel", 4))
    cv.hline(19, 28, 28, C("steel", 5))
    cv.hline(18, 29, 29, C("steel", 3))
    cv.hline(20, 27, 29, C("steel", 6))

    # Central Checkered Diner Tabletop (x=14..33, y=8..22) — 12px deep 3/4 flat top!
    cv.box(14, 8, 33, 20, C("steel", 1), C("white", 5))
    for ty in range(9, 20):
        for tx in range(15, 33):
            chk = ((tx - 15) // 2 + (ty - 9) // 2) % 2
            cv.set(tx, ty, C("white", 6) if chk == 0 else C("kuro", 2))
    # 2px ribbed polished chrome diner rim (y=20..22)
    cv.hline(14, 33, 20, C("coolwhite", 5))
    cv.hline(14, 33, 21, C("steel", 4))
    for rx in range(15, 33, 2):
        cv.set(rx, 21, C("steel", 6))
    cv.hline(14, 33, 22, C("steel", 1))

    # Iconic Tall Strawberry Milkshake on Table (x=21..24, y=5..14)
    cv.set(24, 5, C("red", 4))   # striped straw sticking out
    cv.set(23, 6, C("white", 6))
    cv.set(22, 6, C("red", 3))   # maraschino cherry on top!
    cv.hline(21, 23, 7, C("white", 6))  # whipped cream dome
    cv.hline(21, 23, 8, C("cream", 6))
    cv.rect(21, 9, 23, 12, C("pink", 4))  # strawberry shake body
    cv.vline(21, 9, 12, C("pink", 5))
    cv.vline(23, 9, 12, C("pink", 3))
    cv.set(22, 13, C("glass", 5))
    cv.hline(21, 23, 14, C("glass", 6))

    # Red diner burger basket on left of table (x=16..19, y=13..17)
    cv.rect(16, 14, 19, 17, C("red", 3))
    cv.hline(16, 18, 13, C("orange", 4))
    cv.set(17, 15, C("yellow", 5))
    cv.set(19, 14, C("yellow", 5))

    # Ketchup & Mustard squeeze bottles on right (x=27..30, y=10..14)
    cv.vline(28, 11, 14, C("red", 3))
    cv.set(28, 10, C("white", 6))
    cv.vline(30, 11, 14, C("yellow", 4))
    cv.set(30, 10, C("yellow", 5))

    return cv.save("mo2k-c06-diner-booth-red")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-trash-tray-ff (2x2 = 32x32, Form Class A)
# ---------------------------------------------------------------------------
def gen_trash_tray_ff() -> Path:
    cv = Canvas(2, 2)
    sh = C("asphalt", 0)
    cv.rect(28, 12, 29, 30, sh)
    cv.hline(6, 29, 31, sh)

    # Main cabinet footprint (x=4..27, y=4..30)
    # 3/4 Top Tray-Return Recessed Gallery Shelf (y=4..11, 8px deep!)
    cv.box(4, 4, 27, 11, C("wood", 0), C("kuro", 2))
    cv.hline(5, 26, 4, C("cedar", 5))
    cv.hline(5, 26, 5, C("cedar", 3))
    cv.vline(5, 5, 11, C("cedar", 5))
    cv.vline(26, 5, 11, C("cedar", 4))

    # Left stack of dark plastic meal trays (4 stacked trays, x=7..15, y=3..10)
    cv.box(7, 3, 15, 7, C("kuro", 0), C("kuro", 2))
    cv.hline(8, 14, 3, C("kuro", 5))
    cv.rect(8, 4, 14, 6, C("kuro", 3))
    cv.hline(7, 15, 7, C("kuro", 5))
    cv.hline(7, 15, 8, C("kuro", 1))
    cv.hline(7, 15, 9, C("kuro", 4))
    cv.hline(7, 15, 10, C("kuro", 0))

    # Right stack of burger-red plastic meal trays (3 stacked trays, x=17..24, y=5..10)
    cv.box(17, 5, 24, 8, C("red", 0), C("red", 3))
    cv.hline(18, 23, 5, C("red", 4))
    cv.hline(17, 24, 8, C("red", 5))
    cv.hline(17, 24, 9, C("red", 1))
    cv.hline(17, 24, 10, C("red", 4))

    # Crisp 1px front counter lip & shadow (y=12..13)
    cv.hline(4, 27, 12, C("cedar", 6))
    cv.set(4, 12, C("wood", 0))
    cv.set(27, 12, C("wood", 0))
    cv.hline(4, 27, 13, C("wood", 1))

    # Front cabinet body in warm oak & dark slate trim (x=4..27, y=14..30)
    cv.box(4, 14, 27, 30, C("wood", 0), C("cedar", 4))
    cv.vline(5, 14, 29, C("cedar", 5))
    cv.vline(26, 14, 29, C("cedar", 3))

    # Recessed Swinging-Flap Trash Chute (x=6..25, y=14..20)
    cv.box(6, 14, 25, 20, C("kuro", 0), C("steel", 4))
    cv.hline(7, 24, 15, C("steel", 3))
    cv.hline(7, 24, 16, C("steel", 5))
    cv.hline(7, 24, 18, C("steel", 6))
    cv.hline(7, 24, 19, C("kuro", 1))
    # Green recycle / trash icon & PUSH plate on flap
    cv.rect(10, 16, 12, 18, C("green", 3))
    cv.set(11, 16, C("green", 5))
    cv.set(10, 17, C("white", 6))
    cv.hline(15, 20, 17, C("steel", 2))

    # Lower access cabinet door with woodgrain & stainless handle (x=6..25, y=22..29)
    cv.box(6, 22, 25, 29, C("wood", 1), C("cedar", 3))
    for wx in (8, 11, 14, 17, 20):
        cv.vline(wx, 23, 28, C("cedar", 4))
    cv.vline(23, 24, 27, C("coolwhite", 5))
    cv.vline(22, 24, 27, C("steel", 2))
    cv.hline(4, 27, 30, C("kuro", 0))

    return cv.save("mo2k-c06-trash-tray-ff")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-menu-screen-3x (4x2 = 64x32, Form Class B)
# ---------------------------------------------------------------------------
def gen_menu_screen_3x() -> Path:
    cv = Canvas(4, 2)

    # Ceiling suspension drop rods & slim horizontal mounting rail (y=0..5)
    for rx in (10, 31, 52):
        cv.hline(rx - 1, rx + 2, 0, C("kuro", 1))
        cv.vline(rx, 1, 5, C("kuro", 0))
        cv.vline(rx + 1, 1, 5, C("steel", 3))
    cv.hline(6, 57, 4, C("kuro", 0))
    cv.hline(6, 57, 5, C("kuro", 2))

    # Three side-by-side slim ceiling-mounted LCD screens (Class B: 1px slim top bezel!)
    screens = [(2, 20), (22, 41), (43, 61)]
    for x0, x1 in screens:
        cv.hline(x0 + 1, x1 + 1, 28, C("pavement", 0))
        cv.box(x0, 6, x1, 27, C("kuro", 0), C("kuro", 1))
        cv.hline(x0 + 1, x1 - 1, 6, C("kuro", 3))  # 1px slim top edge highlight (Class B!)
        cv.set(x1 - 2, 26, C("green", 4))

    # --- Screen 1 (x=4..18, y=8..25): BURGERS & COMBOS ---
    cv.rect(4, 8, 18, 25, C("kuro", 1))
    cv.rect(4, 8, 18, 10, C("red", 3))
    cv.hline(5, 12, 9, C("white", 6))
    cv.hline(14, 17, 9, C("yellow", 4))
    cv.hline(6, 10, 12, C("orange", 5))
    cv.hline(5, 11, 13, C("orange", 4))
    cv.set(7, 12, C("white", 6))
    cv.set(9, 13, C("white", 6))
    cv.hline(5, 11, 14, C("green", 4))
    cv.hline(5, 11, 15, C("yellow", 5))
    cv.hline(5, 11, 16, C("wood", 2))
    cv.hline(5, 11, 17, C("yellow", 4))
    cv.hline(5, 11, 18, C("wood", 1))
    cv.hline(6, 10, 19, C("orange", 3))
    for my in (12, 15, 18):
        cv.hline(13, 15, my, C("white", 5))
        cv.hline(16, 17, my, C("yellow", 4))
        cv.hline(13, 16, my + 1, C("kuro", 4))
    cv.rect(5, 22, 8, 24, C("orange", 4))
    cv.hline(5, 8, 23, C("green", 4))
    cv.hline(9, 10, 23, C("yellow", 5))
    cv.rect(12, 22, 15, 24, C("orange", 4))
    cv.hline(12, 15, 23, C("red", 3))
    cv.hline(16, 17, 23, C("yellow", 5))

    # --- Screen 2 (x=24..39, y=8..25): HERO COMBO PROMO ---
    cv.rect(24, 8, 39, 25, C("red", 1))
    cv.rect(24, 8, 39, 13, C("red", 2))
    cv.rect(25, 9, 32, 11, C("yellow", 4))
    cv.hline(26, 31, 10, C("red", 2))
    cv.rect(34, 9, 38, 12, C("white", 6))
    cv.hline(35, 37, 10, C("red", 3))
    cv.set(37, 12, C("white", 6))
    cv.set(36, 13, C("red", 4))
    cv.hline(34, 38, 14, C("white", 6))
    cv.rect(34, 15, 38, 24, C("red", 3))
    cv.vline(34, 15, 24, C("red", 4))
    cv.rect(35, 17, 37, 20, C("white", 6))
    cv.rect(30, 14, 33, 17, C("yellow", 5))
    cv.set(31, 13, C("yellow", 4))
    cv.set(32, 15, C("orange", 4))
    cv.rect(30, 18, 33, 23, C("red", 4))
    cv.set(31, 20, C("yellow", 5))
    cv.hline(26, 30, 18, C("orange", 5))
    cv.hline(25, 31, 19, C("orange", 4))
    cv.set(28, 18, C("white", 6))
    cv.hline(25, 31, 20, C("green", 4))
    cv.hline(25, 31, 21, C("yellow", 5))
    cv.hline(25, 31, 22, C("wood", 2))
    cv.hline(26, 30, 23, C("orange", 3))

    # --- Screen 3 (x=45..59, y=8..25): PIZZA, DRINKS & DESSERTS ---
    cv.rect(45, 8, 59, 25, C("navy", 1))
    cv.rect(45, 8, 59, 10, C("orange", 4))
    cv.hline(46, 54, 9, C("white", 6))
    cv.hline(46, 51, 12, C("orange", 4))
    cv.hline(46, 50, 13, C("yellow", 5))
    cv.hline(47, 50, 14, C("yellow", 4))
    cv.hline(47, 49, 15, C("yellow", 5))
    cv.hline(48, 49, 16, C("yellow", 4))
    cv.set(48, 17, C("yellow", 5))
    cv.set(48, 13, C("red", 3))
    cv.set(49, 15, C("red", 3))
    cv.set(47, 14, C("red", 2))
    for py in (12, 15):
        cv.hline(53, 55, py, C("white", 5))
        cv.hline(57, 58, py, C("yellow", 4))
    cv.hline(45, 59, 18, C("navy", 2))
    cv.set(47, 19, C("white", 6))
    cv.hline(46, 48, 20, C("white", 6))
    cv.set(48, 20, C("pink", 4))
    cv.hline(46, 48, 21, C("pink", 4))
    cv.hline(46, 48, 22, C("cedar", 4))
    cv.set(47, 23, C("cedar", 3))
    cv.set(47, 24, C("cedar", 2))
    cv.set(51, 19, C("red", 4))
    cv.rect(50, 20, 52, 24, C("teal", 4))
    cv.hline(50, 52, 20, C("white", 6))
    for dy in (20, 23):
        cv.hline(54, 56, dy, C("white", 5))
        cv.hline(57, 58, dy, C("green", 5))

    return cv.save("mo2k-c06-menu-screen-3x")


# ---------------------------------------------------------------------------
# 10. mo2k-c06-order-pickup-mon (2x1 = 32x16, Form Class B)
# ---------------------------------------------------------------------------
def gen_order_pickup_mon() -> Path:
    cv = Canvas(2, 1)
    # Wall mount top tabs (y=0)
    cv.hline(8, 10, 0, C("steel", 2))
    cv.hline(21, 23, 0, C("steel", 2))

    # Wall drop shadow (right & bottom)
    cv.vline(30, 3, 14, C("pavement", 0))
    cv.hline(4, 30, 15, C("pavement", 0))

    # Class B Slim Matte-Black Bezel (x=2..29, y=1..14; ONLY 1px slim top edge at y=1!)
    cv.box(2, 1, 29, 14, C("kuro", 0), C("kuro", 1))
    cv.hline(3, 22, 1, C("kuro", 3))
    cv.hline(23, 28, 1, C("kuro", 2))
    cv.box(3, 2, 28, 13, C("kuro", 2), C("kuro", 1))

    # Left Column: PREPARING (x=4..12, y=3..12)
    cv.rect(4, 3, 12, 12, C("kuro", 1))
    cv.rect(4, 3, 12, 4, C("orange", 3))
    for tx in (5, 7, 9, 11):
        cv.set(tx, 3, C("yellow", 5))
    # Row 1: "04"
    cv.rect(5, 6, 7, 8, C("orange", 4))
    cv.set(6, 7, C("kuro", 1))
    cv.vline(9, 6, 7, C("orange", 4))
    cv.vline(11, 6, 8, C("orange", 4))
    cv.set(10, 7, C("orange", 4))
    # Row 2: "07"
    cv.rect(5, 10, 7, 12, C("yellow", 4))
    cv.set(6, 11, C("kuro", 1))
    cv.hline(9, 11, 10, C("yellow", 4))
    cv.vline(11, 10, 12, C("yellow", 4))

    # Vertical split divider
    cv.vline(13, 3, 12, C("kuro", 3))

    # Right Column: Glowing Green 'READY' Pickup Board (x=14..27, y=3..12)
    cv.rect(14, 3, 27, 12, C("green", 0))
    cv.rect(14, 3, 27, 5, C("green", 3))
    cv.hline(14, 27, 3, C("green", 4))
    for rx in (15, 17, 19, 22, 25):
        cv.set(rx, 4, C("white", 6))

    # Big glowing green READY order numbers ("24" and "25")
    cv.rect(15, 7, 20, 11, C("green", 1))
    cv.rect(21, 7, 26, 11, C("green", 1))
    # "2" at x=15..16, "4" at x=18..19 -> actually crisp "12" and "15" with 1px spacing:
    # '1' at x=15, '2' at x=17..19
    cv.vline(15, 7, 11, C("green", 5))
    cv.set(15, 7, C("white", 6))
    cv.hline(17, 19, 7, C("white", 6))
    cv.set(19, 8, C("green", 5))
    cv.hline(17, 19, 9, C("green", 5))
    cv.set(17, 10, C("green", 5))
    cv.hline(17, 19, 11, C("green", 5))

    # '1' at x=22, '5' at x=24..26
    cv.vline(22, 7, 11, C("green", 5))
    cv.set(22, 7, C("white", 6))
    cv.hline(24, 26, 7, C("white", 6))
    cv.set(24, 8, C("green", 5))
    cv.hline(24, 26, 9, C("green", 5))
    cv.set(26, 10, C("green", 5))
    cv.hline(24, 26, 11, C("green", 5))

    # Tiny green status glow LED on lower right bezel
    cv.set(27, 13, C("green", 5))

    return cv.save("mo2k-c06-order-pickup-mon")


# ---------------------------------------------------------------------------
# 4x Preview Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x(paths: list[Path]) -> Path:
    scale = 4
    pad = 16
    cols = 4
    cards: list[tuple[str, Image.Image]] = []
    for p in paths:
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cards.append((p.stem.replace("mo2k-c06-", ""), up))

    cell_w = max(im.width for _, im in cards) + 24
    cell_h = max(im.height for _, im in cards) + 34
    rows = (len(cards) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (38, 36, 50, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (label, up) in enumerate(cards):
        r, c = divmod(idx, cols)
        cx = pad + c * cell_w
        cy = pad + r * cell_h
        draw.rectangle([cx, cy, cx + cell_w - 8, cy + cell_h - 8], fill=(54, 52, 68, 255), outline=(92, 90, 112, 255))
        ox = cx + (cell_w - 8 - up.width) // 2
        oy = cy + 20 + (cell_h - 32 - up.height) // 2
        for ty in range(0, up.height, 16 * scale):
            for tx in range(0, up.width, 16 * scale):
                gcol = (64, 62, 80, 255) if ((tx // 64 + ty // 64) % 2 == 0) else (58, 56, 74, 255)
                draw.rectangle([ox + tx, oy + ty, ox + tx + 63, oy + ty + 63], fill=gcol)
        sheet.alpha_composite(up, (ox, oy))
        draw.text((cx + 6, cy + 4), label, fill=(238, 242, 242, 255))

    sheet.save(PREVIEW_PATH, "PNG")
    return PREVIEW_PATH


def main() -> None:
    paths = [
        gen_burger_order_cnt(),
        gen_soda_fountain_8(),
        gen_fries_warmer_bin(),
        gen_softserve_machine(),
        gen_pizza_warmer_case(),
        gen_foodcourt_table(),
        gen_diner_booth_red(),
        gen_trash_tray_ff(),
        gen_menu_screen_3x(),
        gen_order_pickup_mon(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} pieces + {preview}")


if __name__ == "__main__":
    main()
