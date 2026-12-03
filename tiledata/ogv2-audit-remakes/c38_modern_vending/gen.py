#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for c38_modern_vending.

Authors 6 modern_city 3/4 top-down beverage/snack vending machines & Korean street
food stall (bunsik pojangmacha) sprites on a strict 16px grid using the locked
fable-city.json palette (pv=0), binary alpha 0/255 (av=0), material-tinted outlines
(zero #000000), and deep 3/4 roof/awning planes (fixing G2 FLAT_FRONT).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def shadow_vending_16(self) -> None:
        """Grounded 2-tone bottom-right cast shadow for 16x32 single vending machines."""
        c = self.c
        self.rect(2, 29, 14, 31, c("asphalt", 0))
        self.rect(3, 29, 13, 30, c("ink", 0))
        self.rect(13, 27, 15, 30, c("asphalt", 0))
        self.vline(14, 28, 29, c("ink", 0))
        self.px(2, 31, (0, 0, 0, 0))
        self.px(15, 27, (0, 0, 0, 0))

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out_path = OUT_DIR / filename
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(out_path, format="PNG")
        return out_path


# ---------------------------------------------------------------------------
# 1. mc-ogv2-prop-vending-a.png (16x32, 1x2)
# Classic Korean/Japanese street beverage vending machine (warm cream & red header)
# ---------------------------------------------------------------------------
def build_vending_classic_a(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_vending_16()

    # 2. Outer silhouette & 3/4 right-side return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("cream", 1))
    cv.px(12, 2, c("cream", 1))
    cv.vline(1, 2, 28, c("cream", 0))
    cv.vline(1, 8, 9, c("red", 0))
    cv.vline(13, 3, 28, c("stone", 0))
    cv.vline(13, 8, 9, c("red", 0))

    # 3. Crisp 3/4 Shaded Top Roof Plane (y=2..7, 6px deep slab + bevel)
    cv.rect(2, 2, 11, 6, c("cream", 5))
    cv.hline(2, 10, 2, c("cream", 6))       # sunlit NW roof crest
    cv.vline(2, 2, 6, c("white", 6))        # sunlit left roof bevel
    cv.vline(11, 2, 6, c("cream", 4))       # right roof trim
    cv.vline(12, 3, 6, c("cream", 2))       # 3/4 right roof slope
    # Recessed top cooling louver grille (x=4..9, y=3..5)
    cv.rect(4, 3, 9, 5, c("cream", 3))
    cv.hline(4, 9, 3, c("steel", 2))
    cv.hline(4, 9, 4, c("cream", 5))
    cv.hline(4, 9, 5, c("steel", 2))
    # Front roof overhang bevel (y=7)
    cv.hline(2, 11, 7, c("white", 6))
    cv.px(11, 7, c("cream", 5))
    cv.px(12, 7, c("cream", 3))

    # 4. Classic Crimson-Red Marquee Header (y=8..9)
    cv.hline(2, 11, 8, c("red", 4))
    cv.hline(2, 11, 9, c("red", 3))
    cv.px(2, 8, c("red", 5))
    cv.px(3, 8, c("red", 5))
    # Crisp white street-drink signage pips
    for lx in (4, 5, 7, 9):
        cv.px(lx, 8, c("white", 6))
    cv.px(6, 9, c("pink", 5))
    # 3/4 right side return of red header
    cv.px(12, 8, c("red", 2))
    cv.px(12, 9, c("red", 1))

    # 5. Upper Cream Chassis & 3-Row Illuminated Can Showcase (y=10..20)
    cv.vline(2, 10, 20, c("cream", 6))
    cv.vline(12, 10, 20, c("cream", 2))
    cv.px(12, 15, c("cream", 1))  # side seam detail

    # Recessed illuminated display window (x=3..9, y=10..20)
    cv.rect(3, 10, 9, 20, c("glass", 4))
    cv.hline(3, 9, 10, c("white", 6))       # top fluorescent tube
    cv.hline(3, 9, 20, c("steel", 2))       # recessed window sill
    # Glass corner catchlight
    cv.px(3, 11, c("white", 6))
    cv.px(3, 12, c("glass", 6))

    # 3 shelves (y=13, 16, 19) + 3 rows of colorful mini cans
    for sy in (13, 16, 19):
        cv.hline(3, 9, sy, c("steel", 3))
        cv.hline(4, 8, sy, c("coolwhite", 4))

    row1 = [
        (4, c("white", 6), c("red", 4)),
        (5, c("white", 6), c("blue", 4)),
        (6, c("green", 5), c("green", 3)),
        (7, c("orange", 5), c("orange", 4)),
        (8, c("cream", 6), c("cha", 4)),
    ]
    row2 = [
        (4, c("white", 6), c("coolwhite", 3)),
        (5, c("red", 5), c("red", 3)),
        (6, c("pink", 5), c("pink", 3)),
        (7, c("foliage", 5), c("green", 3)),
        (8, c("yellow", 5), c("yellow", 4)),
    ]
    row3 = [
        (4, c("glass", 6), c("blue", 3)),
        (5, c("pink", 4), c("maple", 3)),
        (6, c("teal", 5), c("teal", 3)),
        (7, c("orange", 4), c("cha", 3)),
        (8, c("red", 5), c("red", 3)),
    ]
    for ry, cans in ((11, row1), (14, row2), (17, row3)):
        for cx, top_col, bot_col in cans:
            cv.px(cx, ry, top_col)
            cv.px(cx, ry + 1, bot_col)

    # Right Control Strip: LED Readout, Glowing Buttons & Coin Slot (x=10..11, y=10..20)
    cv.rect(10, 10, 11, 20, c("kuro", 1))
    cv.px(10, 11, c("red", 4))              # LED price digits
    cv.px(11, 11, c("orange", 5))
    cv.px(10, 13, c("teal", 5))             # glowing selection buttons
    cv.px(11, 13, c("green", 4))
    cv.px(10, 15, c("yellow", 5))
    cv.px(11, 15, c("orange", 4))
    cv.px(10, 17, c("coolwhite", 5))        # coin slot & return lever
    cv.px(11, 17, c("steel", 4))
    cv.hline(10, 11, 19, c("steel", 3))     # bill acceptor bezel
    cv.px(10, 19, c("green", 4))

    # 6. Lower Cream & Red Apron + Recessed Pickup Chute (y=21..29)
    cv.hline(2, 11, 21, c("red", 4))        # classic red waist stripe
    cv.hline(2, 4, 21, c("red", 5))
    cv.px(12, 21, c("red", 2))

    cv.rect(2, 22, 11, 27, c("cream", 4))
    cv.rect(2, 22, 6, 27, c("cream", 5))
    cv.vline(2, 22, 27, c("cream", 6))
    cv.vline(12, 22, 27, c("cream", 2))

    # Recessed dispensing flap (x=3..9, y=23..26)
    cv.rect(3, 23, 9, 26, c("kuro", 0))
    cv.hline(3, 9, 23, c("steel", 3))       # top chute bezel
    cv.hline(4, 8, 24, c("kuro", 2))        # push-flap upper catchlight
    cv.hline(5, 7, 24, c("cream", 4))       # subtle internal chute light
    cv.hline(4, 8, 25, c("kuro", 1))        # flap body
    cv.hline(3, 9, 26, c("steel", 5))       # stainless bottom tray lip
    cv.px(9, 26, c("steel", 3))

    # Coin return pocket & red badge on lower right (x=10..11)
    cv.px(10, 22, c("red", 4))
    cv.rect(10, 24, 11, 25, c("kuro", 1))
    cv.px(10, 25, c("steel", 4))

    # Dark base plinth & leveling feet (y=28..29)
    cv.hline(2, 12, 28, c("kuro", 1))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.px(5, 29, c("asphalt", 0))
    cv.px(6, 29, c("asphalt", 0))
    cv.px(7, 29, c("asphalt", 0))
    cv.px(8, 29, c("asphalt", 0))

    return cv.save("mc-ogv2-prop-vending-a.png")


# ---------------------------------------------------------------------------
# 2. mc-ogv2-prop-vending2-a.png (16x32, 1x2)
# Tall crimson-red soda vending machine with crisp 3/4 top slab & dark pickup slot
# ---------------------------------------------------------------------------
def build_vending_crimson_2a(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_vending_16()

    # 2. Outer crimson material silhouette & 3/4 right depth (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("maple", 1))
    cv.px(12, 2, c("maple", 1))
    cv.vline(1, 2, 28, c("maple", 0))
    cv.vline(13, 3, 28, c("maple", 0))

    # 3. Crisp 3/4 Crimson & Brushed-Steel Top Slab (y=2..7, 6px deep)
    cv.rect(2, 2, 11, 6, c("red", 3))
    cv.hline(2, 10, 2, c("red", 5))         # sunlit NW crimson roof crest
    cv.vline(2, 2, 6, c("red", 5))
    cv.vline(11, 2, 6, c("red", 2))
    cv.vline(12, 3, 6, c("maple", 2))       # 3/4 right roof return
    # Recessed brushed-steel cooling deck on roof (x=4..9, y=3..5)
    cv.rect(4, 3, 9, 5, c("steel", 3))
    cv.hline(4, 9, 3, c("steel", 1))
    cv.hline(4, 9, 4, c("steel", 5))
    cv.hline(4, 9, 5, c("steel", 1))
    # Sunlit front roof brow (y=7)
    cv.hline(2, 11, 7, c("red", 4))
    cv.hline(2, 6, 7, c("red", 5))
    cv.px(12, 7, c("maple", 2))

    # 4. Soda Ribbon Header Band (y=8..9)
    cv.hline(2, 11, 8, c("red", 3))
    cv.hline(2, 11, 9, c("red", 2))
    # Iconic flowing white/pink soda wave
    for wx, wy in ((3, 9), (4, 9), (5, 8), (6, 8), (7, 8), (8, 9), (9, 9)):
        cv.px(wx, wy, c("white", 6))
    cv.px(4, 8, c("pink", 5))
    cv.px(8, 8, c("pink", 5))
    cv.px(12, 8, c("maple", 2))
    cv.px(12, 9, c("maple", 1))

    # 5. Crimson Chassis & Bright Backlit Display Window (y=10..20)
    cv.vline(2, 10, 20, c("red", 4))
    cv.vline(2, 10, 14, c("red", 5))
    cv.vline(12, 10, 20, c("maple", 2))
    cv.px(12, 15, c("maple", 1))

    # Bright backlit display showcase (x=3..9, y=10..20)
    cv.rect(3, 10, 9, 20, c("glass", 1))
    cv.hline(3, 9, 10, c("coolwhite", 5))   # bright top LED strip
    cv.px(4, 10, c("white", 6))
    cv.px(7, 10, c("white", 6))
    cv.hline(3, 9, 20, c("kuro", 1))
    # Diagonal glass specular highlight
    cv.px(3, 11, c("glass", 6))
    cv.px(3, 12, c("glass", 5))

    for sy in (13, 16, 19):
        cv.hline(3, 9, sy, c("steel", 4))

    # Red, amber & teal cans
    row1 = [
        (4, c("red", 5), c("red", 3)),
        (5, c("white", 6), c("red", 4)),
        (6, c("orange", 5), c("orange", 3)),
        (7, c("teal", 5), c("teal", 3)),
        (8, c("red", 5), c("maple", 3)),
    ]
    row2 = [
        (4, c("orange", 5), c("orange", 4)),
        (5, c("teal", 5), c("teal", 4)),
        (6, c("red", 5), c("red", 3)),
        (7, c("yellow", 5), c("orange", 3)),
        (8, c("teal", 5), c("green", 3)),
    ]
    row3 = [
        (4, c("red", 5), c("red", 4)),
        (5, c("pink", 5), c("red", 3)),
        (6, c("orange", 5), c("red", 4)),
        (7, c("teal", 5), c("teal", 3)),
        (8, c("white", 6), c("red", 3)),
    ]
    for ry, cans in ((11, row1), (14, row2), (17, row3)):
        for cx, top_col, bot_col in cans:
            cv.px(cx, ry, top_col)
            cv.px(cx, ry + 1, bot_col)

    # Right Control Column: Glowing Card Reader, LEDs & Coin Slot (x=10..11, y=10..20)
    cv.rect(10, 10, 11, 20, c("kuro", 0))
    # Glowing cyan contactless card reader pad (y=11..12)
    cv.px(10, 11, c("glass", 6))
    cv.px(11, 11, c("teal", 4))
    cv.px(10, 12, c("teal", 5))
    cv.px(11, 12, c("teal", 3))
    # Backlit selection buttons
    cv.px(10, 14, c("yellow", 5))
    cv.px(11, 14, c("red", 5))
    cv.px(10, 16, c("green", 4))
    cv.px(11, 16, c("orange", 4))
    # Coin slot & return lever
    cv.px(10, 18, c("coolwhite", 5))
    cv.px(11, 18, c("steel", 4))
    cv.px(10, 19, c("orange", 4))

    # 6. Lower Crimson Door & Dark Pickup Slot (y=21..29)
    cv.hline(2, 11, 21, c("red", 4))
    cv.hline(2, 5, 21, c("red", 5))
    cv.px(12, 21, c("maple", 2))

    cv.rect(2, 22, 11, 27, c("red", 2))
    cv.rect(2, 22, 5, 27, c("red", 3))
    cv.vline(2, 22, 27, c("red", 4))
    cv.vline(12, 22, 27, c("maple", 1))
    # Crisp vertical white/pink soda accent stripe on right lower front
    cv.vline(10, 23, 25, c("white", 6))
    cv.px(10, 26, c("pink", 4))

    # Dark recessed pickup slot (x=3..9, y=23..26)
    cv.rect(3, 23, 9, 26, c("kuro", 0))
    cv.hline(3, 9, 23, c("steel", 3))
    cv.hline(4, 8, 24, c("kuro", 2))        # dark hinged push-flap bevel
    cv.px(5, 24, c("red", 3))               # subtle crimson bounce
    cv.hline(3, 9, 26, c("steel", 5))       # stainless tray sill
    cv.px(9, 26, c("steel", 3))

    # Base plinth & feet (y=28..29)
    cv.hline(2, 12, 28, c("kuro", 1))
    cv.hline(1, 13, 29, c("maple", 0))
    cv.hline(2, 4, 29, c("kuro", 0))
    cv.hline(9, 12, 29, c("kuro", 0))

    return cv.save("mc-ogv2-prop-vending2-a.png")


# ---------------------------------------------------------------------------
# 3. mc-ogv2-prop-vending2-b.png (16x32, 1x2)
# Tall sky-blue/cobalt water & sports-drink vending machine with cool-cyan showcase
# ---------------------------------------------------------------------------
def build_vending_cobalt_2b(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_vending_16()

    # 2. Outer cobalt silhouette & 3/4 right depth (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("navy", 1))
    cv.px(12, 2, c("navy", 1))
    cv.vline(1, 2, 28, c("navy", 0))
    cv.vline(13, 3, 28, c("navy", 0))

    # 3. Crisp 3/4 Sky-Blue & Cool-White Top Slab (y=2..7, 6px deep)
    cv.rect(2, 2, 11, 6, c("blue", 4))
    cv.hline(2, 10, 2, c("blue", 5))        # sunlit NW sky-blue crest
    cv.vline(2, 2, 6, c("coolwhite", 5))    # bright left roof bevel
    cv.vline(11, 2, 6, c("blue", 3))
    cv.vline(12, 3, 6, c("blue", 1))        # 3/4 right roof return
    # Recessed slate/coolwhite top vent grille (x=4..9, y=3..5)
    cv.rect(4, 3, 9, 5, c("tile", 3))
    cv.hline(4, 9, 3, c("tile", 1))
    cv.hline(4, 9, 4, c("coolwhite", 4))
    cv.hline(4, 9, 5, c("tile", 1))
    # Frosty white roof-front eave bevel (y=7)
    cv.hline(2, 11, 7, c("coolwhite", 5))
    cv.hline(2, 6, 7, c("white", 6))
    cv.px(12, 7, c("blue", 2))

    # 4. Chilled Water-Drop / Aqua Header (y=8..9)
    cv.hline(2, 11, 8, c("blue", 3))
    cv.hline(2, 11, 9, c("blue", 2))
    # Glowing aqua wave & water droplet motif
    for wx, wy, col in (
        (3, 9, c("teal", 5)),
        (4, 8, c("white", 6)),
        (5, 9, c("glass", 6)),
        (6, 8, c("white", 6)),
        (7, 8, c("glass", 6)),
        (8, 9, c("white", 6)),
        (9, 8, c("glass", 6)),
    ):
        cv.px(wx, wy, col)
    cv.px(12, 8, c("navy", 2))
    cv.px(12, 9, c("navy", 1))

    # 5. Sky-Blue Frame & Chilled Cool-Cyan Bottle Window (y=10..20)
    cv.vline(2, 10, 20, c("blue", 5))
    cv.vline(2, 10, 13, c("coolwhite", 5))
    cv.vline(12, 10, 20, c("navy", 2))
    cv.px(12, 15, c("navy", 1))

    # Chilled cool-cyan display window (x=3..9, y=10..20)
    cv.rect(3, 10, 9, 20, c("glass", 3))
    cv.rect(3, 11, 9, 15, c("glass", 4))
    cv.hline(3, 9, 10, c("glass", 6))       # icy cyan top light bar
    cv.px(4, 10, c("white", 6))
    cv.px(7, 10, c("white", 6))
    cv.hline(3, 9, 20, c("tile", 1))

    for sy in (13, 16, 19):
        cv.hline(3, 9, sy, c("coolwhite", 5))

    # Blue & white mineral water bottles + sports cans
    row1 = [
        (4, c("white", 6), c("glass", 6)),
        (5, c("blue", 5), c("blue", 3)),
        (6, c("white", 6), c("coolwhite", 4)),
        (7, c("teal", 5), c("glass", 5)),
        (8, c("white", 6), c("blue", 4)),
    ]
    row2 = [
        (4, c("blue", 5), c("white", 6)),
        (5, c("white", 6), c("blue", 4)),
        (6, c("yellow", 5), c("blue", 3)),
        (7, c("glass", 6), c("teal", 3)),
        (8, c("white", 6), c("coolwhite", 3)),
    ]
    row3 = [
        (4, c("teal", 5), c("blue", 3)),
        (5, c("white", 6), c("glass", 5)),
        (6, c("blue", 5), c("navy", 3)),
        (7, c("green", 5), c("teal", 3)),
        (8, c("white", 6), c("blue", 4)),
    ]
    for ry, bottles in ((11, row1), (14, row2), (17, row3)):
        for cx, top_col, bot_col in bottles:
            cv.px(cx, ry, top_col)
            cv.px(cx, ry + 1, bot_col)

    # Right Control Strip: Red/Amber LED Price Display, Cyan Buttons & Coin Slot (x=10..11)
    cv.rect(10, 10, 11, 20, c("navy", 0))
    # Bright 7-segment LED price readout (y=11..12)
    cv.px(10, 11, c("orange", 5))
    cv.px(11, 11, c("red", 4))
    cv.hline(10, 11, 12, c("kuro", 1))
    # Chilled cyan selection buttons
    cv.px(10, 14, c("glass", 6))
    cv.px(11, 14, c("white", 6))
    cv.px(10, 16, c("teal", 5))
    cv.px(11, 16, c("glass", 5))
    # Coin slot & blue card tap
    cv.px(10, 18, c("coolwhite", 5))
    cv.px(11, 18, c("steel", 4))
    cv.px(10, 19, c("blue", 4))
    cv.px(11, 19, c("glass", 6))

    # 6. Lower Sky-Blue/Cobalt Apron & Illuminated Pickup Slot (y=21..29)
    cv.hline(2, 6, 21, c("white", 6))       # crisp white/aqua wave belt
    cv.hline(7, 11, 21, c("glass", 6))
    cv.px(12, 21, c("blue", 3))

    cv.rect(2, 22, 11, 27, c("blue", 3))
    cv.rect(2, 22, 5, 27, c("blue", 4))
    cv.vline(2, 22, 27, c("blue", 5))
    cv.vline(12, 22, 27, c("navy", 2))

    # Recessed chilled pickup slot (x=3..9, y=23..26)
    cv.rect(3, 23, 9, 26, c("glass", 0))
    cv.hline(3, 9, 23, c("coolwhite", 4))
    cv.hline(4, 8, 24, c("glass", 6))       # internal ice-blue slot glow
    cv.hline(4, 8, 25, c("glass", 2))
    cv.hline(3, 9, 26, c("steel", 5))
    cv.px(9, 26, c("steel", 3))

    # Aqua droplet badge on lower right
    cv.px(10, 24, c("white", 6))
    cv.px(10, 25, c("glass", 5))

    # Base plinth & feet (y=28..29)
    cv.hline(2, 12, 28, c("navy", 1))
    cv.hline(1, 13, 29, c("navy", 0))
    cv.hline(2, 4, 29, c("kuro", 0))
    cv.hline(9, 12, 29, c("kuro", 0))

    return cv.save("mc-ogv2-prop-vending2-b.png")


# ---------------------------------------------------------------------------
# 4. mc-ogv2-prop-vending2-c.png (16x32, 1x2)
# Tall warm-amber/espresso coffee & snack machine with cup dispenser bay
# ---------------------------------------------------------------------------
def build_vending_espresso_2c(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_vending_16()

    # 2. Outer espresso silhouette & 3/4 right depth (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("darkwood", 2))
    cv.px(12, 2, c("darkwood", 2))
    cv.vline(1, 2, 28, c("darkwood", 0))
    cv.vline(13, 3, 28, c("darkwood", 0))

    # 3. Crisp 3/4 Warm-Amber & Espresso Top Slab (y=2..7, 6px deep)
    cv.rect(2, 2, 11, 6, c("cha", 5))
    cv.hline(2, 10, 2, c("cha", 7))         # sunlit NW warm caramel crest
    cv.vline(2, 2, 6, c("cream", 5))        # sunlit left bevel
    cv.vline(11, 2, 6, c("cha", 4))
    cv.vline(12, 3, 6, c("cha", 2))         # 3/4 right roof return
    # Recessed bronze exhaust vent grille (x=4..9, y=3..5)
    cv.rect(4, 3, 9, 5, c("cha", 3))
    cv.hline(4, 9, 3, c("darkwood", 1))
    cv.hline(4, 9, 4, c("cha", 5))
    cv.hline(4, 9, 5, c("darkwood", 1))
    # Warm golden roof-front lip (y=7)
    cv.hline(2, 11, 7, c("cha", 6))
    cv.hline(2, 6, 7, c("cha", 7))
    cv.px(12, 7, c("cha", 3))

    # 4. Espresso Café Header Marquee (y=8..9)
    cv.hline(2, 11, 8, c("darkwood", 1))
    cv.hline(2, 11, 9, c("cha", 1))
    # Glowing gold coffee cup & steam lettering motif
    cv.px(5, 8, c("yellow", 5))             # rising steam pip
    cv.px(5, 9, c("cream", 6))              # mini coffee cup
    cv.px(6, 9, c("cream", 5))
    cv.px(4, 9, c("orange", 4))
    cv.px(8, 8, c("yellow", 5))             # CAFE text pips
    cv.px(9, 8, c("cream", 6))
    cv.px(7, 9, c("orange", 4))
    cv.px(12, 8, c("darkwood", 1))
    cv.px(12, 9, c("darkwood", 1))

    # 5. Warm Backlit Coffee-Can & Snack Showcase (y=10..19)
    cv.vline(2, 10, 19, c("cha", 6))
    cv.vline(2, 10, 13, c("cha", 7))
    cv.vline(12, 10, 19, c("darkwood", 2))
    cv.px(12, 15, c("darkwood", 1))

    # Warm incandescent showcase (x=3..9, y=10..19)
    cv.rect(3, 10, 9, 19, c("cha", 2))
    cv.hline(3, 9, 10, c("yellow", 5))      # warm golden LED tube
    cv.px(4, 10, c("cream", 6))
    cv.px(7, 10, c("cream", 6))

    for sy in (13, 16, 19):
        cv.hline(3, 9, sy, c("cedar", 5))

    # Row 1 (y=11..12): Canned coffees (gold blend, latte, dark roast, caramel, americano)
    for cx, top_col, bot_col in (
        (4, c("yellow", 5), c("cha", 4)),
        (5, c("cream", 6), c("cha", 5)),
        (6, c("red", 4), c("darkwood", 2)),
        (7, c("orange", 5), c("cha", 3)),
        (8, c("white", 6), c("darkwood", 1)),
    ):
        cv.px(cx, 11, top_col)
        cv.px(cx, 12, bot_col)

    # Row 2 (y=14..15): Packaged waffles, berry choco & biscuit boxes
    cv.rect(4, 14, 5, 15, c("orange", 4))
    cv.px(4, 14, c("yellow", 5))
    cv.px(6, 14, c("pink", 5))
    cv.px(6, 15, c("cha", 3))
    cv.rect(7, 14, 8, 15, c("cedar", 5))
    cv.px(7, 14, c("cream", 6))

    # Row 3 (y=17..18): Choco nut bars, brownies & matcha latte
    cv.px(4, 17, c("red", 4))
    cv.px(4, 18, c("yellow", 4))
    cv.rect(5, 17, 6, 18, c("cha", 1))
    cv.px(5, 17, c("orange", 5))
    cv.px(7, 17, c("green", 4))
    cv.px(7, 18, c("cream", 5))
    cv.px(8, 17, c("yellow", 5))
    cv.px(8, 18, c("cha", 4))

    # Right Control Strip (x=10..11, y=10..19)
    cv.rect(10, 10, 11, 19, c("darkwood", 0))
    cv.px(10, 11, c("orange", 5))           # warm amber LED readout
    cv.px(11, 11, c("yellow", 5))
    cv.px(10, 13, c("red", 4))              # HOT button
    cv.px(11, 13, c("orange", 5))           # HOT button
    cv.px(10, 15, c("teal", 5))             # ICE button
    cv.px(11, 15, c("yellow", 4))
    cv.px(10, 17, c("cream", 6))            # brass/silver coin slot
    cv.px(11, 17, c("steel", 4))

    # 6. Lower Espresso Body, Illuminated Cup Dispenser Bay & Snack Flap (y=20..29)
    cv.hline(2, 11, 20, c("cream", 5))      # cream-gold trim belt
    cv.hline(2, 5, 20, c("cream", 6))
    cv.px(12, 20, c("cha", 4))

    cv.rect(2, 21, 11, 27, c("darkwood", 3))
    cv.rect(2, 21, 6, 27, c("cha", 3))
    cv.vline(2, 21, 27, c("cha", 5))
    cv.vline(12, 21, 27, c("darkwood", 1))

    # Left Recessed Cup Dispenser Bay (x=3..6, y=22..26)
    cv.rect(3, 22, 6, 26, c("darkwood", 0))
    cv.hline(4, 5, 22, c("orange", 5))      # warm amber brew light
    cv.px(4, 23, c("yellow", 4))
    # Visible paper coffee cup sitting in bay (x=4..5, y=24..25)
    cv.hline(4, 5, 24, c("white", 6))       # white cup rim
    cv.px(4, 25, c("cream", 5))             # kraft sleeve
    cv.px(5, 25, c("cha", 5))
    cv.hline(3, 6, 26, c("steel", 5))       # stainless drip grate

    # Right Snack/Can Pickup Flap (x=8..11, y=23..26)
    cv.rect(8, 23, 11, 26, c("darkwood", 0))
    cv.hline(8, 11, 23, c("steel", 3))
    cv.hline(8, 10, 24, c("darkwood", 2))
    cv.hline(8, 11, 26, c("steel", 4))

    # Grounded base plinth & feet (y=28..29)
    cv.hline(2, 12, 28, c("darkwood", 1))
    cv.hline(1, 13, 29, c("darkwood", 0))
    cv.hline(2, 4, 29, c("kuro", 0))
    cv.hline(9, 12, 29, c("kuro", 0))

    return cv.save("mc-ogv2-prop-vending2-c.png")


# ---------------------------------------------------------------------------
# 5. mc-ogv2-in-opus-subway-vending-machine.png (32x32, 2x2)
# Wide Korean metro/subway platform double-wide smart drink & snack vending kiosk
# ---------------------------------------------------------------------------
def build_subway_vending_kiosk(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Grounded bottom-right cast shadow across 2-tile footprint
    cv.rect(2, 29, 30, 31, c("asphalt", 0))
    cv.rect(3, 29, 29, 30, c("ink", 0))
    cv.rect(29, 26, 31, 30, c("asphalt", 0))
    cv.vline(30, 27, 29, c("ink", 0))
    cv.px(2, 31, (0, 0, 0, 0))
    cv.px(31, 26, (0, 0, 0, 0))

    # 2. Outer Kiosk Silhouette & 3/4 Right Side Return (x=1..30, y=1..29)
    cv.hline(2, 28, 1, c("steel", 1))
    cv.px(29, 2, c("steel", 1))
    cv.vline(1, 2, 28, c("kuro", 0))
    cv.vline(30, 3, 28, c("kuro", 0))

    # 3. Wide 3/4 Dark-Silver & Metro-Teal Roof Slab (y=2..7, 6px deep)
    cv.rect(2, 2, 28, 6, c("steel", 3))
    cv.hline(2, 27, 2, c("coolwhite", 5))   # sunlit NW aluminum crest
    cv.hline(3, 27, 3, c("steel", 4))
    cv.vline(2, 2, 6, c("coolwhite", 4))    # sunlit left roof bevel
    cv.vline(15, 2, 6, c("steel", 1))       # paired housing modular seam
    cv.vline(16, 2, 6, c("steel", 4))
    cv.vline(28, 2, 6, c("steel", 2))
    cv.vline(29, 3, 6, c("ibushi", 2))      # 3/4 right roof slope

    # Dual recessed cooling louver grilles on roof (left x=5..11, right x=19..25)
    for gx0, gx1 in ((5, 11), (19, 25)):
        cv.rect(gx0, 3, gx1, 5, c("steel", 2))
        cv.hline(gx0, gx1, 3, c("kuro", 1))
        cv.hline(gx0, gx1, 4, c("steel", 4))
        cv.hline(gx0, gx1, 5, c("kuro", 1))

    # Metro wireless telemetry pod on center roof (x=13..15, y=2..3)
    cv.rect(13, 2, 15, 3, c("kuro", 1))
    cv.px(14, 2, c("teal", 5))

    # Crisp Metro-Teal & Brushed-Silver Front Roof Brow (y=7)
    cv.hline(2, 14, 7, c("teal", 5))
    cv.px(15, 7, c("coolwhite", 5))
    cv.hline(16, 28, 7, c("teal", 4))
    cv.px(29, 7, c("teal", 2))

    # 4. Korean Metro Smart Kiosk Header Fascia (y=8..9)
    cv.rect(2, 8, 28, 9, c("kuro", 1))
    # Left metro line circle badge + drink kiosk title pips
    cv.rect(4, 8, 5, 9, c("teal", 4))
    cv.px(4, 8, c("glass", 6))
    for tx in (7, 8, 10, 11):
        cv.px(tx, 8, c("white", 6))
    cv.hline(7, 11, 9, c("teal", 3))
    # Right smart snack kiosk title pips
    cv.px(18, 8, c("teal", 5))
    for tx in (20, 21, 23, 25, 26):
        cv.px(tx, 8, c("white", 6))
    cv.hline(20, 26, 9, c("steel", 3))
    cv.vline(29, 8, 9, c("teal", 1))

    # 5. Main Upper Body (y=10..20): Left Drink Showcase + Center Touch Console + Right Snack Spirals
    cv.vline(2, 10, 20, c("steel", 5))      # sunlit left silver pillar
    cv.vline(28, 10, 20, c("steel", 2))     # right front silver pillar
    cv.vline(29, 10, 27, c("ibushi", 1))    # 3/4 right side return wall
    for vy in (13, 15, 24):
        cv.px(29, vy, c("kuro", 0))         # side cooling louver ticks

    # --- LEFT BAY: Chilled Beverage Showcase (x=3..12, y=10..20) ---
    cv.rect(3, 10, 12, 20, c("glass", 2))
    cv.hline(3, 12, 10, c("white", 6))      # cool-white top LED bar
    cv.hline(3, 12, 20, c("steel", 1))
    # Glass corner reflection
    cv.px(3, 11, c("glass", 6))
    cv.px(4, 11, c("white", 6))
    cv.px(3, 12, c("glass", 5))

    for sy in (13, 16, 19):
        cv.hline(3, 12, sy, c("steel", 4))

    drink_rows = [
        # Row 1 (y=11..12): PET mineral water, ion & sports bottles
        [
            (4, c("white", 6), c("glass", 5)),
            (5, c("blue", 5), c("blue", 3)),
            (6, c("teal", 5), c("teal", 3)),
            (7, c("green", 5), c("green", 3)),
            (8, c("white", 6), c("coolwhite", 4)),
            (9, c("yellow", 5), c("yellow", 3)),
            (10, c("pink", 5), c("pink", 3)),
            (11, c("blue", 4), c("navy", 3)),
        ],
        # Row 2 (y=14..15): Soda & fruit cans
        [
            (4, c("red", 5), c("red", 3)),
            (5, c("white", 6), c("red", 4)),
            (6, c("orange", 5), c("orange", 3)),
            (7, c("yellow", 5), c("orange", 4)),
            (8, c("green", 5), c("teal", 3)),
            (9, c("teal", 5), c("blue", 4)),
            (10, c("white", 6), c("pink", 4)),
            (11, c("red", 5), c("maple", 3)),
        ],
        # Row 3 (y=17..18): Canned coffees & bottled teas
        [
            (4, c("cream", 6), c("cha", 4)),
            (5, c("yellow", 5), c("cha", 3)),
            (6, c("foliage", 5), c("green", 3)),
            (7, c("orange", 4), c("cha", 2)),
            (8, c("glass", 6), c("blue", 4)),
            (9, c("white", 6), c("teal", 4)),
            (10, c("cream", 5), c("wood", 3)),
            (11, c("teal", 5), c("teal", 3)),
        ],
    ]
    for r_i, cans in enumerate(drink_rows):
        ry = 11 + r_i * 3
        for cx, top_c, bot_c in cans:
            cv.px(cx, ry, top_c)
            cv.px(cx, ry + 1, bot_c)

    # --- CENTER CONSOLE: Smart LCD Touch Screen & T-Money Card Tap Pad (x=13..17, y=10..20) ---
    cv.rect(13, 10, 17, 20, c("kuro", 1))
    cv.vline(13, 10, 20, c("steel", 2))
    # Bright LCD Touch Screen (x=14..16, y=11..15)
    cv.rect(14, 11, 16, 15, c("glass", 5))
    cv.hline(14, 16, 11, c("white", 6))     # screen UI header
    cv.px(14, 12, c("orange", 4))           # touch menu product cards
    cv.px(16, 12, c("teal", 5))
    cv.px(14, 13, c("yellow", 5))
    cv.px(15, 13, c("white", 6))
    cv.px(16, 13, c("pink", 4))
    cv.hline(14, 16, 15, c("teal", 3))      # bottom UI nav bar
    # Yellow/Cyan T-Money Contactless Card Tap Pad (x=14..16, y=17..18)
    cv.rect(14, 17, 16, 18, c("yellow", 4))
    cv.px(14, 17, c("yellow", 5))
    cv.px(15, 17, c("teal", 5))
    # Bill slot & coin return (y=19..20)
    cv.hline(14, 16, 19, c("steel", 5))
    cv.px(14, 20, c("green", 4))
    cv.px(16, 20, c("coolwhite", 4))

    # --- RIGHT BAY: Snack Spiral Showcase (x=18..27, y=10..20) ---
    cv.rect(18, 10, 27, 20, c("kuro", 0))
    cv.hline(18, 27, 10, c("cream", 6))     # warm-white showcase LED strip
    # Subtle metallic spiral coil glints in vertical gaps (x=21, 24)
    for gx in (21, 24):
        for gy in (12, 15, 18):
            cv.px(gx, gy, c("steel", 3))

    for sy in (13, 16, 19):
        cv.hline(18, 27, sy, c("steel", 3))

    # 3x3 grid of 2px-wide snack bags & boxes (x=19..20, 22..23, 25..26)
    # Tier 1 (y=11..12): Potato chips (red), Honey-butter chips (yellow), Onion crisps (green)
    cv.rect(19, 11, 20, 12, c("red", 4))
    cv.px(19, 11, c("yellow", 5))
    cv.rect(22, 11, 23, 12, c("yellow", 4))
    cv.px(22, 11, c("yellow", 5))
    cv.px(23, 12, c("orange", 4))
    cv.rect(25, 11, 26, 12, c("green", 4))
    cv.px(25, 11, c("green", 5))

    # Tier 2 (y=14..15): Choco-pie box, Sky cracker pack, Berry wafer
    cv.rect(19, 14, 20, 15, c("cha", 3))
    cv.px(19, 14, c("red", 4))
    cv.px(20, 14, c("white", 6))
    cv.rect(22, 14, 23, 15, c("blue", 4))
    cv.px(22, 14, c("white", 6))
    cv.rect(25, 14, 26, 15, c("pink", 4))
    cv.px(25, 14, c("pink", 5))

    # Tier 3 (y=17..18): Cream pastry, Caramel nut bar, Seaweed/mint snack
    cv.rect(19, 17, 20, 18, c("cream", 5))
    cv.px(19, 17, c("orange", 4))
    cv.rect(22, 17, 23, 18, c("orange", 4))
    cv.px(22, 17, c("yellow", 5))
    cv.px(23, 18, c("cha", 3))
    cv.rect(25, 17, 26, 18, c("teal", 4))
    cv.px(25, 17, c("teal", 5))

    # 6. Lower Dark-Silver & Metro-Teal Housing + Dual Recessed Chutes (y=21..29)
    cv.hline(2, 13, 21, c("teal", 4))
    cv.hline(2, 6, 21, c("teal", 5))
    cv.hline(14, 16, 21, c("steel", 5))
    cv.hline(17, 28, 21, c("teal", 3))
    cv.px(29, 21, c("teal", 2))

    cv.rect(2, 22, 28, 27, c("ibushi", 2))
    cv.rect(2, 22, 13, 27, c("steel", 3))
    cv.vline(2, 22, 27, c("steel", 4))
    cv.vline(15, 22, 27, c("kuro", 1))

    # Left Beverage Recessed Chute (x=3..12, y=23..26)
    cv.rect(3, 23, 12, 26, c("kuro", 0))
    cv.hline(3, 12, 23, c("steel", 4))
    cv.hline(4, 11, 24, c("glass", 5))      # cyan internal chute light
    cv.hline(4, 11, 25, c("glass", 1))
    cv.hline(3, 12, 26, c("steel", 5))

    # Center metro status/recycle emblem (x=14..16, y=24..25)
    cv.rect(14, 24, 16, 25, c("teal", 3))
    cv.px(15, 24, c("coolwhite", 5))

    # Right Wide Snack Push-Flap Chute (x=18..27, y=23..26)
    cv.rect(18, 23, 27, 26, c("kuro", 0))
    cv.hline(18, 27, 23, c("steel", 4))
    cv.rect(19, 24, 26, 25, c("kuro", 2))
    cv.hline(20, 25, 24, c("steel", 5))     # chrome push bar on snack flap
    cv.hline(18, 27, 26, c("steel", 5))

    # Heavy subway platform plinth & leveling feet (y=28..29)
    cv.hline(2, 29, 28, c("kuro", 1))
    cv.hline(1, 30, 29, c("kuro", 0))
    for gap_x in (7, 8, 9, 21, 22, 23):
        cv.px(gap_x, 29, c("asphalt", 0))

    return cv.save("mc-ogv2-in-opus-subway-vending-machine.png")


# ---------------------------------------------------------------------------
# 6. mc-ogv2-prop-stall-b.png (32x32, 2x2)
# Cozy Korean street snack stall (pojangmacha/bunsik cart): sloped red/cream
# striped canopy, warm hanging bulb, stainless tteokbokki & odeng counter, wheels
# ---------------------------------------------------------------------------
def build_korean_bunsik_stall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Grounded 2-tone bottom-right shadow under cart & wheels
    cv.rect(3, 27, 30, 30, c("asphalt", 0))
    cv.rect(4, 28, 29, 29, c("ink", 0))
    cv.hline(5, 10, 31, c("asphalt", 0))    # left wheel contact shadow
    cv.hline(6, 9, 30, c("ink", 0))
    cv.hline(21, 26, 31, c("asphalt", 0))   # right wheel contact shadow
    cv.hline(22, 25, 30, c("ink", 0))
    cv.px(30, 26, c("asphalt", 0))

    # 2. Sloped Red-and-Cream Striped Canvas Canopy Roof (y=1..12, ~37% height!)
    # Top ridge beam at y=1 (x=4..27) receding northward in 3/4 view
    cv.hline(4, 27, 1, c("red", 1))
    cv.px(4, 1, c("steel", 4))
    cv.px(27, 1, c("steel", 3))

    # Trapezoidal sloped roof plane (y=2..9): widens from x=4..27 at rear to x=1..30 at eaves
    spans = {
        2: (4, 27),
        3: (3, 28),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (1, 30),
        9: (1, 30),
    }
    for y, (x0, x1) in spans.items():
        width = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.px(x, y, c("red", 1))
                continue
            if x == x1:
                cv.px(x, y, c("red", 0))
                continue
            stripe = min(8, int(((x - x0) * 9) / (width + 1)))
            is_red = (stripe % 2 == 0)
            right_shade = 1 if x > 21 else 0
            if is_red:
                if y in (2, 9):
                    col = c("red", 5 - right_shade)
                elif y <= 4:
                    col = c("red", 4 - right_shade)
                elif y <= 6:
                    col = c("red", 3)
                else:
                    col = c("red", 3 - right_shade)
            else:
                if y in (2, 9):
                    col = c("cream", 6)
                elif y <= 5:
                    col = c("cream", 5 - right_shade)
                else:
                    col = c("cream", 4 - right_shade)
            cv.px(x, y, col)

    # Scalloped Front Canvas Valance Flap (y=10..12, x=1..30)
    for x in range(1, 31):
        if x in (1, 30):
            cv.px(x, 10, c("red", 0))
            cv.px(x, 11, c("red", 0))
            continue
        stripe = min(8, int(((x - 1) * 9) / 30))
        is_red = (stripe % 2 == 0)
        # Center of each stripe drops 1px lower for scalloped wave edge
        in_scallop = (((x - 1) * 9) % 30) in range(6, 24)
        if is_red:
            cv.px(x, 10, c("red", 3))
            cv.px(x, 11, c("red", 2) if in_scallop else c("red", 0))
            if in_scallop:
                cv.px(x, 12, c("red", 0))
        else:
            cv.px(x, 10, c("cream", 4))
            cv.px(x, 11, c("cream", 3) if in_scallop else c("cream", 1))
            if in_scallop:
                cv.px(x, 12, c("cream", 0))

    # 3. Cozy Interior Under Eaves, Steel Frame Poles & Glowing Warm Bulb (y=12..18)
    for y in range(12, 19):
        for x in range(3, 29):
            if y == 12 and cv.buf[y][x][3] == 255:
                continue
            cv.px(x, y, c("darkwood", 0) if y <= 13 else c("darkwood", 1))

    # Tubular stainless support poles (left x=2..3, right x=28..29)
    cv.vline(2, 12, 18, c("steel", 1))
    cv.vline(3, 12, 18, c("steel", 5))
    cv.vline(28, 12, 18, c("steel", 3))
    cv.vline(29, 12, 18, c("kuro", 0))

    # Hanging Wooden Bunsik Menu Board on left interior (x=5..11, y=13..16)
    cv.rect(5, 13, 11, 16, c("wood", 1))
    cv.rect(6, 14, 10, 15, c("cedar", 4))
    for mx in (6, 8, 10):
        cv.px(mx, 14, c("cream", 6))
        cv.px(mx, 15, c("red", 4))

    # Glowing Warm Incandescent Hanging Bulb under center eaves (x=14..17, y=12..15)
    cv.px(15, 12, c("steel", 2))            # hanging wire
    cv.px(15, 13, c("yellow", 3))           # brass socket
    cv.px(15, 14, c("white", 6))            # incandescent core
    cv.px(16, 14, c("yellow", 5))
    cv.px(15, 15, c("yellow", 5))
    # Warm golden ambient glow halo
    cv.px(14, 14, c("orange", 4))
    cv.px(17, 14, c("orange", 3))
    cv.px(14, 15, c("orange", 3))
    cv.px(16, 15, c("orange", 4))

    # Right interior shelf with chili & mustard squeeze bottles (x=21..26, y=14..17)
    cv.hline(21, 26, 17, c("steel", 2))
    cv.vline(22, 15, 16, c("red", 4))       # red sauce bottle
    cv.px(22, 14, c("white", 6))
    cv.vline(24, 15, 16, c("yellow", 4))    # yellow mustard bottle
    cv.px(24, 14, c("yellow", 5))

    # 4. Crisp 3/4 Stainless Steel Countertop (x=2..29, y=18..22)
    cv.hline(2, 28, 18, c("steel", 2))
    cv.rect(2, 19, 28, 21, c("steel", 4))
    cv.hline(2, 28, 22, c("coolwhite", 5))  # bright sunlit stainless front edge
    cv.px(2, 22, c("steel", 3))
    cv.vline(29, 19, 22, c("steel", 1))     # 3/4 right counter bevel

    # --- Station A: Simmering Red Tteokbokki Flat Pan (x=4..13, y=18..21) ---
    cv.rect(4, 18, 13, 21, c("steel", 5))
    cv.hline(4, 13, 18, c("steel", 2))
    cv.rect(5, 19, 12, 20, c("red", 3))     # spicy gochujang sauce
    cv.px(5, 19, c("red", 4))
    cv.px(8, 19, c("red", 4))
    cv.px(11, 20, c("red", 4))
    # Glossy tteok rice cakes, boiled egg & green scallion flecks
    cv.px(6, 19, c("cream", 6))
    cv.px(7, 19, c("orange", 5))
    cv.px(8, 20, c("orange", 4))
    cv.px(10, 20, c("cream", 6))
    cv.px(11, 19, c("yellow", 5))           # boiled egg half
    cv.px(9, 20, c("green", 4))             # scallion garnish
    # Savory white steam wisps rising above tteokbokki pan
    cv.px(7, 17, c("white", 6))
    cv.px(8, 16, c("coolwhite", 4))
    cv.px(10, 17, c("white", 5))

    # --- Station B: Odeng (Fishcake Skewers) Broth Pot (x=14..21, y=18..21) ---
    cv.rect(14, 18, 21, 21, c("steel", 3))
    cv.rect(15, 19, 20, 20, c("straw", 4))  # savory golden broth
    # 4 bamboo skewers & folded fishcakes
    for sx in (15, 17, 19, 20):
        cv.px(sx, 18, c("cream", 6))        # bamboo skewer handle tip
        cv.px(sx, 19, c("cedar", 6))        # folded golden fishcake
    cv.px(16, 20, c("orange", 4))
    cv.px(18, 20, c("cedar", 5))

    # --- Station C: Twigim Tempura Tray & Stacked Paper Broth Cups (x=22..27, y=17..21) ---
    cv.rect(22, 19, 24, 20, c("orange", 4))
    cv.px(22, 19, c("yellow", 5))
    cv.px(24, 19, c("yellow", 4))
    # Tall nested stack of white paper cups (x=26..27, y=17..20)
    cv.vline(26, 17, 20, c("white", 6))
    cv.vline(27, 17, 20, c("coolwhite", 3))
    cv.px(27, 18, c("coolwhite", 5))
    cv.px(27, 20, c("coolwhite", 5))

    # 5. Wooden & Metal Cart Body, Push Handlebar & Spoked Wheels (y=23..30)
    cv.hline(3, 28, 23, c("kuro", 0))       # under-counter shadow crease
    cv.rect(3, 24, 27, 27, c("cedar", 3))
    # Vertical cedar planks + steel corner angle irons
    cv.vline(3, 23, 28, c("steel", 3))
    cv.vline(27, 23, 28, c("steel", 2))
    for sx in range(4, 27):
        if sx % 3 == 0:
            cv.vline(sx, 24, 27, c("wood", 2))
        elif sx % 3 == 1:
            cv.vline(sx, 24, 27, c("cedar", 4))
    cv.hline(3, 28, 28, c("wood", 0))

    # Cozy Korean Bunsik Sign Plaque on Cart Front (x=11..20, y=24..26)
    cv.rect(11, 24, 20, 26, c("red", 3))
    cv.rect(12, 24, 19, 26, c("cream", 6))
    cv.hline(12, 19, 24, c("red", 4))       # red top banner trim
    for gx, col in ((13, c("red", 4)), (15, c("cha", 2)), (16, c("red", 4)), (18, c("orange", 4))):
        cv.px(gx, 25, col)

    # 3/4 Right Cart Side Return & Push Handlebar (x=28..30, y=20..28)
    cv.vline(28, 23, 27, c("wood", 1))
    cv.vline(29, 23, 28, c("darkwood", 0))
    # Steel push-bar handle sticking out on right (x=29..30, y=20..22)
    cv.hline(29, 30, 20, c("steel", 5))
    cv.px(30, 21, c("steel", 3))
    cv.px(29, 22, c("steel", 2))

    # Two Classic Rounded Street-Cart Wheels (Left x=5..9, Right x=21..25, y=26..30)
    for wx in (5, 21):
        # 5x5 rounded tire (4 corners left untouched for round profile)
        cv.hline(wx + 1, wx + 3, 26, c("kuro", 1))
        cv.px(wx + 1, 26, c("asphalt", 2))  # tire top-left catchlight
        cv.hline(wx + 1, wx + 3, 30, c("kuro", 0))
        cv.vline(wx, 27, 29, c("kuro", 1))
        cv.vline(wx + 4, 27, 29, c("kuro", 0))
        # Inner 3x3 steel wheel rim & center hub
        cv.rect(wx + 1, 27, wx + 3, 29, c("steel", 3))
        cv.px(wx + 1, 27, c("steel", 5))
        cv.px(wx + 3, 29, c("steel", 1))
        cv.px(wx + 2, 28, c("coolwhite", 5))  # gleaming axle hub

    return cv.save("mc-ogv2-prop-stall-b.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    ramps = load_ramps(PALETTE_PATH)
    outputs = [
        build_vending_classic_a(ramps),
        build_vending_crimson_2a(ramps),
        build_vending_cobalt_2b(ramps),
        build_vending_espresso_2c(ramps),
        build_subway_vending_kiosk(ramps),
        build_korean_bunsik_stall(ramps),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
