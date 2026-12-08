#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Modern Objects 2000 — Batch c15_b03 (볼링장·당구장·탁구장·다트 10종)

Strict guarantees:
- 100% opaque pixels locked to fable-city.json (pv = 0)
- Binary alpha {0, 255} only (av = 0)
- Zero #000000 pixels (0px)
- Form-Class A/B/C 3/4 orthographic physical depth enforced
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {h}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        c: tuple[int, int, int, int],
        corners: bool = True,
    ) -> None:
        self.hline(x0 + (0 if corners else 1), x1 - (0 if corners else 1), y0, c)
        self.hline(x0 + (0 if corners else 1), x1 - (0 if corners else 1), y1, c)
        self.vline(x0, y0 + (0 if corners else 1), y1 - (0 if corners else 1), c)
        self.vline(x1, y0 + (0 if corners else 1), y1 - (0 if corners else 1), c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or P["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1) and y in (y0, y1)):
                    continue
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


DIGITS_3X5: dict[str, list[str]] = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "011", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "X": ["101", "101", "010", "101", "101"],
    ":": ["0", "1", "0", "1", "0"],
}


def draw_glyph(cv: Canvas, ch: str, x0: int, y0: int, c: tuple[int, int, int, int]) -> int:
    rows = DIGITS_3X5[ch]
    for dy, row in enumerate(rows):
        for dx, bit in enumerate(row):
            if bit == "1":
                cv.set(x0 + dx, y0 + dy, c)
    return len(rows[0])


def draw_bowling_ball_5(
    cv: Canvas,
    x0: int,
    y0: int,
    ramp: list[tuple[int, int, int, int]],
    holes: bool = True,
) -> None:
    """Crisp 5x5 glossy bowling ball with 3 finger holes & top-left specular."""
    mask = [
        "01110",
        "12321",
        "13421",
        "12211",
        "01110",
    ]
    c_out = ramp[0]
    c_dk = ramp[1]
    c_mid = ramp[3]
    c_lt = ramp[4]
    c_spec = P["white"][6]
    for dy in range(5):
        for dx in range(5):
            ch = mask[dy][dx]
            if ch == "0":
                continue
            elif ch == "1":
                col = c_out if (dx == 4 or dy == 4) else c_dk
            elif ch == "2":
                col = c_mid
            elif ch == "3":
                col = c_lt
            else:
                col = c_mid
            cv.set(x0 + dx, y0 + dy, col)
    cv.set(x0 + 1, y0 + 1, c_spec)
    cv.set(x0 + 2, y0 + 1, ramp[-1])
    if holes:
        cv.set(x0 + 3, y0 + 1, c_out)
        cv.set(x0 + 3, y0 + 2, c_out)
        cv.set(x0 + 2, y0 + 3, c_out)


# ==============================================================================
# 1. mo2k-c15-bowling-return (2x2 = 32x32, Form-Class A)
# ==============================================================================
def gen_bowling_return() -> Image.Image:
    cv = Canvas(2, 2)
    cv.ground_shadow(3, 27, 30, 30, P["pavement"][0])

    # Main Class-A rectangular console footprint: x=2..28, y=5..28 (vertical sides!)
    cv.rect(2, 6, 28, 28, P["kuro"][0])
    cv.set(2, 6, TRANSPARENT)
    cv.set(28, 6, TRANSPARENT)

    # --- 3/4 TOP PLANE (y=5..16 => 11px deep 3/4 top!) ---
    # Left aerodynamic ball-exit hood top (x=3..11, y=5..15)
    cv.rect(3, 5, 11, 15, P["coolwhite"][4])
    cv.hline(4, 10, 4, P["kuro"][1])
    cv.hline(4, 10, 5, P["white"][6])
    cv.vline(3, 6, 15, P["kuro"][1])
    cv.rect(4, 6, 10, 14, P["coolwhite"][5])
    # Hand-dryer air vent grille on hood top
    cv.rect(5, 7, 8, 10, P["steel"][2])
    cv.hline(5, 8, 8, P["kuro"][0])
    cv.hline(5, 8, 10, P["kuro"][0])
    # Neon cyan accent rib across hood top
    cv.vline(10, 5, 14, P["glass"][5])
    cv.vline(11, 5, 15, P["kuro"][1])
    # Dark arched ball-exit mouth facing right onto the dual-track rack
    cv.rect(10, 9, 12, 14, P["kuro"][0])
    cv.vline(10, 9, 14, P["glass"][5])

    # Right open dual-rail ball-cradle deck top (x=12..27, y=6..16 => 11px deep 3/4 top tray)
    cv.rect(12, 6, 27, 16, P["kuro"][2])
    cv.hline(12, 27, 6, P["kuro"][0])
    cv.hline(12, 26, 7, P["steel"][4])  # rear chrome rail

    # Rear row of bowling balls peeking behind front row on dual track (y=6..10)
    draw_bowling_ball_5(cv, 15, 6, P["orange"], holes=False)
    draw_bowling_ball_5(cv, 21, 6, P["teal"], holes=False)

    # Middle divider rail (y=11) + front chrome cradle rail (y=15)
    cv.hline(12, 26, 11, P["steel"][4])
    cv.hline(12, 26, 15, P["steel"][5])

    # Front row: 3 vibrant glossy 5x5 bowling balls resting prominently (y=10..14)
    draw_bowling_ball_5(cv, 13, 10, P["red"])    # Vibrant Crimson
    draw_bowling_ball_5(cv, 18, 10, P["blue"])   # Royal Blue
    draw_bowling_ball_5(cv, 23, 10, P["pink"])   # Neon Pink

    # --- 1px FRONT EDGE HIGHLIGHT (y=16) + 1px EAVE SHADOW (y=17) ---
    cv.hline(3, 11, 15, P["white"][6])
    cv.hline(3, 27, 16, P["coolwhite"][5])
    cv.hline(3, 27, 17, P["steel"][2])

    # --- VERTICAL FRONT FACE (y=18..27) ---
    cv.rect(3, 18, 27, 26, P["coolwhite"][3])
    # Left hood front panel with hand-dryer/reset keypad & glowing cyan LED bar
    cv.rect(4, 19, 10, 25, P["kuro"][1])
    cv.hline(5, 9, 20, P["glass"][5])
    cv.set(5, 22, P["yellow"][4])
    cv.set(7, 22, P["green"][4])
    cv.set(9, 22, P["red"][4])
    cv.hline(5, 9, 24, P["steel"][3])

    # Right front body skirt with futuristic racing stripe & microfiber towel
    cv.vline(11, 18, 26, P["steel"][1])
    cv.hline(12, 26, 19, P["coolwhite"][4])
    cv.hline(12, 26, 21, P["glass"][5])
    cv.hline(12, 26, 22, P["blue"][3])
    # Microfiber ball-wiping towel hanging on front right ring
    cv.rect(23, 20, 25, 25, P["teal"][4])
    cv.vline(25, 21, 25, P["teal"][2])
    cv.set(24, 20, P["steel"][5])

    # Recessed dark kick-plinth base (y=26..28)
    cv.rect(3, 26, 27, 27, P["kuro"][1])
    cv.hline(3, 27, 28, P["kuro"][0])

    return cv.img


# ==============================================================================
# 2. mo2k-c15-bowling-pins-10 (3x2 = 48x32, Form-Class C)
# ==============================================================================
def draw_bowling_pin(cv: Canvas, cx: int, base_y: int) -> None:
    """Crisp 4px-wide x 9px-tall red-necked white bowling pin with dark separation rim."""
    # Floor drop shadow on maple deck
    cv.hline(cx - 1, cx + 2, base_y, P["wood"][2])
    cv.set(cx + 2, base_y - 1, P["wood"][1])

    top = base_y - 9
    # Subtle dark top separation cap if overlapping another pin behind it
    if cv.get(cx, top - 1) in (P["white"][5], P["white"][4], P["coolwhite"][3]):
        cv.hline(cx, cx + 1, top - 1, P["coolwhite"][1])

    # Rounded crown head (2px wide at top, 2px at top+1 with side rim)
    cv.set(cx, top, P["white"][6])
    cv.set(cx + 1, top, P["coolwhite"][4])

    cv.set(cx - 1, top + 1, P["coolwhite"][1])
    cv.set(cx, top + 1, P["white"][6])
    cv.set(cx + 1, top + 1, P["white"][5])
    cv.set(cx + 2, top + 1, P["coolwhite"][0])

    # Twin crimson neck stripes (top+2 and top+4, crisp white neck top+3)
    cv.set(cx, top + 2, P["red"][4])
    cv.set(cx + 1, top + 2, P["red"][2])

    cv.set(cx, top + 3, P["white"][6])
    cv.set(cx + 1, top + 3, P["coolwhite"][3])

    cv.set(cx, top + 4, P["red"][3])
    cv.set(cx + 1, top + 4, P["red"][1])

    # Curvy 4px wide white belly (cx-1..cx+2 at top+5..top+7) with distinct coolwhite[0] outline
    for dy, row_cols in [
        (5, (P["coolwhite"][1], P["white"][6], P["white"][5], P["coolwhite"][0])),
        (6, (P["coolwhite"][2], P["white"][6], P["coolwhite"][4], P["coolwhite"][0])),
        (7, (P["coolwhite"][1], P["white"][5], P["coolwhite"][3], P["coolwhite"][0])),
    ]:
        for i, col in enumerate(row_cols):
            cv.set(cx - 1 + i, top + dy, col)

    # Tapered base foot (top+8)
    cv.set(cx, top + 8, P["white"][5])
    cv.set(cx + 1, top + 8, P["coolwhite"][2])


def gen_bowling_pins_10() -> Image.Image:
    cv = Canvas(3, 2)
    cv.ground_shadow(2, 29, 46, 31, P["pavement"][0])

    # Left & right dark concave gutters + glowing royal-blue bumper guard rails
    for gx0, gx1, bx in [(2, 6, 6), (41, 45, 41)]:
        cv.rect(gx0, 12, gx1, 29, P["asphalt"][1])
        cv.vline(gx0, 12, 29, P["kuro"][0])
        cv.vline(gx1, 12, 29, P["kuro"][0])
        cv.vline((gx0 + gx1) // 2, 12, 29, P["asphalt"][0])
        cv.vline(bx, 12, 29, P["blue"][4])

    # Warm honey-maple lane pin-deck (x=7..40, y=12..29)
    for x in range(7, 41):
        tone = P["cedar"][5] if (x % 3 == 0) else (P["cedar"][6] if (x % 3 == 1) else P["cream"][4])
        cv.vline(x, 12, 28, tone)
    for x in (11, 17, 23, 29, 35):
        cv.set(x, 15, P["cedar"][4])
        cv.set(x + 2, 24, P["cedar"][4])
    cv.hline(7, 40, 28, P["cream"][5])
    cv.hline(7, 40, 29, P["wood"][3])
    cv.hline(2, 45, 30, P["wood"][1])

    # --- Glowing Overhead Pinsetter Masking Hood (x=2..45, y=1..12) ---
    cv.rect(2, 1, 45, 4, P["navy"][2])
    cv.hline(3, 44, 1, P["navy"][0])
    cv.vline(2, 2, 12, P["navy"][0])
    cv.vline(45, 2, 12, P["navy"][0])
    cv.hline(3, 44, 2, P["navy"][4])
    cv.hline(3, 44, 4, P["blue"][5])
    # Front illuminated masking fascia (y=5..10)
    cv.rect(3, 5, 44, 10, P["kuro"][1])
    # Glowing neon lane badge "07" on left + retro neon bowling stripes across fascia
    cv.rect(5, 5, 13, 9, P["navy"][1])
    draw_glyph(cv, "0", 6, 5, P["glass"][6])
    draw_glyph(cv, "7", 10, 5, P["yellow"][5])
    cv.hline(16, 36, 6, P["pink"][4])
    cv.hline(16, 38, 7, P["glass"][5])
    cv.hline(16, 34, 8, P["yellow"][4])
    for lx in (39, 41, 43):
        cv.set(lx, 7, P["green"][4])
    # Warm pin-deck downlight bar under hood (y=11..12)
    cv.hline(4, 43, 11, P["cream"][6])
    cv.hline(7, 40, 12, P["cedar"][4])

    # --- 10 Crisp Red-Necked White Bowling Pins in Wide Triangle Formation ---
    # Widened horizontal spacing (step=8..9px) so all 10 pins stand out individually!
    # Row 4 (Back 4 pins: 7, 8, 9, 10)
    for px in (10, 19, 28, 37):
        draw_bowling_pin(cv, px, 20)
    # Row 3 (3 pins: 4, 5, 6)
    for px in (14, 23, 32):
        draw_bowling_pin(cv, px, 23)
    # Row 2 (2 pins: 2, 3)
    for px in (19, 28):
        draw_bowling_pin(cv, px, 26)
    # Row 1 (Head Pin #1 center front!)
    draw_bowling_pin(cv, 23, 29)

    return cv.img


# ==============================================================================
# 3. mo2k-c15-bowling-score-d (3x2 = 48x32, Form-Class B)
# ==============================================================================
def gen_bowling_score_d() -> Image.Image:
    cv = Canvas(3, 2)
    cv.ground_shadow(3, 27, 46, 30, P["pavement"][0])

    # --- LEFT: Retro-Modern Curved Bowling Settee Booth (x=2..29, y=7..28) ---
    cv.rect(2, 7, 29, 28, P["red"][0])
    cv.set(2, 7, TRANSPARENT)
    cv.set(29, 7, TRANSPARENT)

    # Backrest 5px deep 3/4 top cushion rail (y=7..11)
    cv.rect(3, 8, 28, 11, P["red"][4])
    cv.hline(4, 27, 7, P["red"][1])
    cv.hline(4, 28, 8, P["red"][5])

    # Left curved wrap-around booth wing (x=3..7, y=8..23) with distinct inner crease!
    cv.rect(3, 9, 6, 22, P["red"][4])
    cv.vline(3, 9, 22, P["red"][5])
    cv.vline(7, 12, 22, P["red"][1])  # crisp inner corner shadow separating side wing & back

    # 1px backrest front ridge (y=12) + vertical tufted cream/coral backrest (y=13..18)
    cv.hline(8, 28, 12, P["cream"][5])
    cv.rect(8, 13, 28, 18, P["cream"][4])
    cv.hline(8, 28, 13, P["cream"][2])
    cv.hline(8, 28, 16, P["red"][3])
    for tx in (12, 17, 22, 26):
        cv.vline(tx, 13, 18, P["cream"][2])

    # 5px deep 3/4 seat cushion plane (y=19..23)
    cv.rect(8, 19, 28, 23, P["red"][3])
    cv.hline(8, 28, 19, P["red"][2])
    cv.hline(3, 28, 23, P["red"][5])
    # Front seat apron & dark chrome plinth base (y=24..28)
    cv.rect(3, 24, 28, 26, P["red"][2])
    cv.rect(3, 27, 28, 28, P["kuro"][1])
    cv.hline(3, 28, 28, P["kuro"][0])

    # Compact oval bowling-snack cocktail table in front of booth (x=13..25, y=19..29)
    cv.rect(13, 19, 25, 23, P["cream"][5])
    cv.box_outline(13, 19, 25, 24, P["steel"][1], corners=False)
    cv.hline(14, 24, 23, P["white"][6])
    # Soda cup with red straw + nacho basket on table
    cv.rect(15, 17, 17, 21, P["glass"][5])
    cv.hline(15, 17, 18, P["white"][6])
    cv.set(16, 16, P["red"][4])
    cv.rect(20, 19, 23, 21, P["yellow"][4])
    cv.hline(20, 23, 21, P["red"][3])
    # Chrome pedestal table leg
    cv.rect(18, 25, 20, 28, P["steel"][4])
    cv.hline(16, 22, 29, P["steel"][2])

    # --- RIGHT: Form-Class B Pedestal Strike-Scoring Console (x=31..46, y=2..29) ---
    # Upper Flat Widescreen LCD Monitor (x=31..46, y=2..13):
    # Class B slim 1~2px top bezel (NO thick CRT roof!)
    cv.rect(31, 2, 46, 13, P["kuro"][0])
    cv.hline(32, 45, 2, P["steel"][4])
    # Glowing dark-blue bowling scorecard screen (x=32..45, y=3..12)
    cv.rect(32, 3, 45, 12, P["navy"][1])
    # Glowing golden "X" STRIKE badge + "24" score readout
    cv.rect(33, 4, 37, 8, P["red"][3])
    draw_glyph(cv, "X", 34, 4, P["yellow"][5])
    draw_glyph(cv, "2", 39, 4, P["glass"][6])
    draw_glyph(cv, "4", 42, 4, P["glass"][6])
    # Bottom 10-frame scorecard grid
    cv.hline(33, 44, 10, P["glass"][4])
    for fx in range(33, 45, 2):
        cv.set(fx, 11, P["yellow"][4] if fx < 41 else P["white"][5])

    # Slim steel monitor neck (x=37..40, y=14..15)
    cv.rect(37, 14, 40, 15, P["steel"][3])
    cv.vline(37, 14, 15, P["kuro"][0])

    # Lower Thick Pedestal Keypad Console (5px deep 3/4 top y=16..20!)
    cv.rect(33, 16, 44, 29, P["kuro"][0])
    cv.rect(34, 16, 43, 20, P["steel"][4])
    cv.hline(34, 43, 16, P["steel"][2])
    cv.rect(35, 17, 39, 19, P["kuro"][1])
    cv.set(35, 18, P["glass"][5])
    cv.set(37, 18, P["yellow"][4])
    cv.set(39, 18, P["red"][4])
    cv.rect(41, 17, 42, 19, P["glass"][5])
    # 1px front bevel (y=20) + 1px eave shadow (y=21) + front pedestal column (y=22..28)
    cv.hline(34, 43, 20, P["steel"][6])
    cv.hline(34, 43, 21, P["kuro"][1])
    cv.rect(34, 22, 43, 28, P["kuro"][2])
    cv.vline(35, 22, 27, P["steel"][3])
    cv.hline(36, 41, 24, P["glass"][5])
    cv.hline(33, 44, 29, P["kuro"][0])

    return cv.img


# ==============================================================================
# 4. mo2k-c15-billiard-table-g (4x2 = 64x32, Form-Class A)
# ==============================================================================
def gen_billiard_table_g() -> Image.Image:
    cv = Canvas(4, 2)
    cv.ground_shadow(4, 27, 61, 30, P["pavement"][0])

    # 3 hefty carved walnut legs with brass feet
    for lx in (5, 29, 53):
        cv.rect(lx, 25, lx + 5, 30, P["darkwood"][0])
        cv.rect(lx + 1, 25, lx + 4, 29, P["wood"][2])
        cv.vline(lx + 1, 26, 29, P["wood"][4])
        cv.vline(lx + 4, 26, 29, P["darkwood"][1])
        cv.hline(lx + 1, lx + 4, 30, P["yellow"][3])
        cv.set(lx + 1, 30, P["yellow"][4])

    # --- STRICT RECTANGULAR 3/4 TABLETOP (x=2..61, y=2..20 => 19px deep 3/4 top!) ---
    cv.rect(2, 2, 61, 25, P["darkwood"][0])

    # Outer polished walnut cushion rails
    cv.rect(3, 3, 60, 20, P["wood"][4])
    cv.hline(3, 60, 3, P["wood"][5])
    cv.vline(3, 3, 20, P["wood"][5])
    cv.vline(60, 3, 20, P["wood"][2])

    # Inner dark cushion bevel & lush tournament emerald baize felt
    cv.rect(6, 5, 57, 17, P["green"][1])
    cv.rect(7, 6, 56, 17, P["green"][3])
    cv.hline(7, 56, 6, P["green"][2])
    cv.vline(7, 6, 17, P["green"][2])
    # Baize head-string line
    cv.vline(20, 7, 16, P["green"][2])

    # 6 Classic Brass & Leather Pockets (4 corners + 2 side pockets)
    for px, py in [(3, 3), (58, 3), (3, 18), (58, 18)]:
        cv.rect(px, py, px + 2, py + 2, P["yellow"][3])
        cv.set(px, py, P["yellow"][5])
    for hx, hy in [(5, 5), (56, 5), (5, 16), (56, 16)]:
        cv.rect(hx, hy, hx + 2, hy + 2, P["kuro"][0])
    cv.rect(30, 3, 33, 5, P["kuro"][0])
    cv.hline(30, 33, 3, P["yellow"][3])
    cv.rect(30, 17, 33, 19, P["kuro"][0])
    cv.hline(30, 33, 19, P["yellow"][3])

    # Mother-of-pearl diamond sights along walnut rails
    for sx in (12, 18, 24, 39, 45, 51):
        cv.set(sx, 4, P["cream"][5])
        cv.set(sx, 19, P["cream"][5])
    for sy in (9, 14):
        cv.set(4, sy, P["cream"][5])
        cv.set(59, sy, P["cream"][5])

    # Racked Triangle of Colorful Numbered Pool Balls on right side (apex at x=41, y=11)
    rack_balls = [
        (41, 11, P["yellow"][4]),  # 1-ball apex
        (43, 10, P["blue"][4]),
        (43, 12, P["red"][4]),
        (45, 9, P["pink"][3]),
        (45, 11, P["kuro"][1]),    # 8-ball center
        (45, 13, P["orange"][4]),
        (47, 8, P["red"][2]),
        (47, 10, P["yellow"][5]),
        (47, 12, P["teal"][4]),
        (47, 14, P["blue"][5]),
    ]
    for bx, by, bc in rack_balls:
        cv.set(bx, by + 1, P["green"][1])
        cv.set(bx, by, bc)
        cv.set(bx + 1, by, P["white"][6] if bc != P["kuro"][1] else P["steel"][4])
        cv.set(bx + 1, by + 1, bc)

    # White cue ball at (20, 11) + loose red 3-ball at (29, 8)
    cv.rect(20, 11, 21, 12, P["white"][6])
    cv.set(21, 12, P["coolwhite"][3])
    cv.set(22, 12, P["green"][1])

    cv.rect(29, 8, 30, 9, P["red"][4])
    cv.set(29, 8, P["white"][6])
    cv.set(31, 9, P["green"][1])

    # Maple Cue Stick cleanly lined up aiming straight toward the white cue ball!
    cv.line(5, 17, 10, 15, P["darkwood"][1])  # dark rosewood butt on left rail
    cv.line(11, 15, 17, 12, P["cream"][5])    # maple shaft
    cv.set(18, 12, P["blue"][4])              # chalked tip 2px away from cue ball!

    # --- 1px FRONT EDGE HIGHLIGHT (y=20) + 1px EAVE SHADOW (y=21) ---
    cv.hline(3, 29, 20, P["cedar"][5])
    cv.hline(34, 60, 20, P["cedar"][5])
    cv.hline(3, 60, 21, P["darkwood"][0])

    # --- VERTICAL CARVED WALNUT FRONT APRON (y=22..25) ---
    cv.rect(3, 22, 60, 24, P["wood"][2])
    cv.hline(4, 59, 22, P["wood"][3])
    cv.rect(8, 23, 24, 24, P["darkwood"][2])
    cv.rect(28, 23, 35, 23, P["yellow"][4])
    cv.rect(39, 23, 55, 24, P["kuro"][0])
    for rbx, rbc in [(41, P["red"][4]), (44, P["yellow"][4]), (47, P["blue"][4]), (50, P["orange"][4])]:
        cv.set(rbx, 23, rbc)

    return cv.img


# ==============================================================================
# 5. mo2k-c15-carom-table-blue (4x2 = 64x32, Form-Class A)
# ==============================================================================
def gen_carom_table_blue() -> Image.Image:
    """Authentic Korean pocketless 3-cushion / 4-ball royal-blue 대대 billiard table."""
    cv = Canvas(4, 2)
    cv.ground_shadow(5, 27, 60, 31, P["pavement"][0])

    # Two massive modern Korean carom box-pedestal legs
    for lx in (10, 44):
        cv.rect(lx, 26, lx + 9, 30, P["kuro"][0])
        cv.rect(lx + 1, 26, lx + 8, 29, P["kuro"][2])
        cv.vline(lx + 1, 26, 29, P["steel"][3])
        cv.hline(lx + 1, lx + 8, 30, P["steel"][4])

    # --- STRICT RECTANGULAR 3/4 TABLETOP (x=2..61, y=2..20 => 19px deep 3/4 top!) ---
    cv.rect(2, 2, 61, 26, P["kuro"][0])

    # Heavy wide Korean heated-table dark-walnut rails (STRICTLY POCKETLESS!)
    cv.rect(3, 3, 60, 20, P["darkwood"][3])
    cv.hline(3, 60, 3, P["wood"][4])
    cv.vline(3, 3, 20, P["wood"][4])
    # Brushed-aluminum flush corner castings (Hollywood/Gabriels Korean 대대 signature)
    for cx0, cy0 in [(3, 3), (58, 3), (3, 18), (58, 18)]:
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, P["steel"][5])
        cv.set(cx0, cy0, P["white"][6])

    # Unbroken pocketless inner cushion rubber edge & Simonis Royal-Blue Cloth
    cv.rect(6, 5, 57, 17, P["blue"][2])
    cv.rect(7, 6, 56, 17, P["blue"][4])
    cv.hline(7, 56, 6, P["blue"][2])
    cv.vline(7, 6, 17, P["blue"][3])
    # Subtle break spots
    cv.set(17, 11, P["blue"][5])
    cv.set(47, 11, P["blue"][5])

    # Crisp white diamond sights along unbroken top/bottom/side rails
    for sx in (10, 17, 24, 31, 38, 45, 52):
        cv.set(sx, 4, P["white"][6])
        cv.set(sx, 19, P["white"][6])
    for sy in (8, 11, 15):
        cv.set(4, sy, P["white"][6])
        cv.set(59, sy, P["white"][6])

    # Two blue Master chalk cubes perched neatly on the top & bottom rails
    cv.rect(20, 3, 21, 4, P["blue"][5])
    cv.set(20, 3, P["glass"][6])
    cv.rect(48, 19, 49, 20, P["blue"][5])
    cv.set(48, 19, P["glass"][6])

    # Iconic Korean 4-Ball / 3-Cushion Carom Balls (crisp 3x3 spheres with drop shadows)
    carom_balls = [
        (21, 10, P["white"][6], P["coolwhite"][3]),  # White cue ball
        (31, 13, P["yellow"][5], P["yellow"][3]),    # Yellow cue ball
        (43, 8, P["red"][4], P["red"][2]),           # Red object ball 1
        (49, 12, P["red"][4], P["red"][2]),          # Red object ball 2
    ]
    for bx, by, c_hi, c_sh in carom_balls:
        cv.hline(bx + 1, bx + 3, by + 2, P["blue"][1])
        cv.set(bx + 3, by + 1, P["blue"][1])
        cv.rect(bx, by, bx + 2, by + 2, c_hi)
        cv.set(bx + 2, by + 2, c_sh)
        cv.set(bx + 2, by + 1, c_sh)
        cv.set(bx + 1, by + 2, c_sh)
        cv.set(bx, by, P["white"][6])

    # Wooden 3-cushion cue stick resting cleanly across bottom-left rail pointing toward white ball
    cv.line(7, 18, 12, 15, P["wood"][2])
    cv.line(13, 15, 18, 12, P["cream"][5])
    cv.set(19, 12, P["blue"][5])

    # --- 1px FRONT EDGE HIGHLIGHT (y=20) + 1px EAVE SHADOW (y=21) ---
    cv.hline(6, 57, 20, P["wood"][5])
    cv.hline(3, 60, 21, P["kuro"][0])

    # --- THICK MODERN KOREAN CAROM HEATED APRON SKIRT (y=22..26) ---
    cv.rect(4, 22, 59, 25, P["kuro"][2])
    cv.hline(4, 59, 22, P["steel"][4])
    cv.rect(28, 23, 35, 24, P["blue"][4])
    cv.hline(29, 34, 24, P["white"][6])
    # Heated-slate digital thermostat indicator on right
    cv.rect(51, 23, 55, 24, P["kuro"][0])
    cv.set(52, 23, P["green"][4])
    cv.set(54, 23, P["red"][4])
    cv.hline(4, 59, 26, P["kuro"][0])

    return cv.img


# ==============================================================================
# 6. mo2k-c15-cue-rack-score (2x3 = 32x48, Form-Class A)
# ==============================================================================
def gen_cue_rack_score() -> Image.Image:
    cv = Canvas(2, 3)
    cv.ground_shadow(3, 43, 30, 46, P["pavement"][0])

    # --- LEFT UNIT: Tall Walnut Billiard Cue Rack Cabinet (x=2..16, y=3..45) ---
    cv.rect(2, 3, 16, 45, P["darkwood"][0])

    # Class A 5px deep 3/4 walnut top cornice (y=3..7) + 1px edge (y=8) + 1px eave (y=9)
    cv.rect(3, 4, 15, 7, P["wood"][4])
    cv.hline(3, 15, 4, P["wood"][5])
    cv.hline(3, 15, 8, P["cedar"][5])
    cv.hline(3, 15, 9, P["darkwood"][0])

    # Recessed walnut backplane & side stiles (y=10..36)
    cv.rect(3, 10, 15, 36, P["darkwood"][2])
    cv.vline(3, 10, 36, P["wood"][3])
    cv.vline(15, 10, 36, P["wood"][2])
    cv.hline(3, 15, 15, P["wood"][4])
    cv.hline(3, 15, 16, P["darkwood"][1])

    # 6 Neatly Racked Maple Billiard Cues standing vertically (x = 4, 6, 8, 10, 12, 14)
    butt_colors = [
        P["darkwood"][1],
        P["red"][2],
        P["navy"][2],
        P["wood"][2],
        P["kuro"][1],
        P["brick"][2],
    ]
    for idx, qx in enumerate((4, 6, 8, 10, 12, 14)):
        top_y = 11 if (idx % 2 == 0) else 12
        cv.set(qx, top_y, P["blue"][4])
        cv.set(qx, top_y + 1, P["white"][6])
        cv.vline(qx, top_y + 2, 26, P["cream"][5])
        cv.set(qx, 27, P["yellow"][4])
        cv.vline(qx, 28, 36, butt_colors[idx])
        cv.set(qx, 31, P["cream"][4])

    # Lower 3/4 walnut base ledge & drawer box (y=36..45)
    cv.rect(3, 36, 15, 38, P["wood"][4])
    cv.hline(3, 15, 39, P["cedar"][5])
    cv.set(5, 37, P["blue"][4])
    cv.set(8, 37, P["blue"][4])
    cv.set(12, 37, P["red"][4])
    cv.rect(3, 40, 15, 44, P["wood"][2])
    cv.rect(5, 41, 13, 43, P["darkwood"][3])
    cv.hline(8, 10, 42, P["yellow"][4])

    # --- RIGHT UNIT: Korean Billiard Digital Score Stand & Accessory Cabinet (x=17..30, y=8..45) ---
    # Widened screen housing (x=17..30, y=8..23 => 14px wide) so "25 | 20" digits fit!
    cv.rect(17, 8, 30, 23, P["kuro"][0])
    # 4px deep 3/4 top cap on scoreboard housing (y=8..11)
    cv.rect(18, 9, 29, 11, P["kuro"][3])
    cv.hline(18, 29, 9, P["kuro"][4])
    cv.hline(18, 29, 11, P["steel"][4])

    # Glowing dark digital score screen (x=18..29, y=12..22)
    cv.rect(18, 12, 29, 22, P["navy"][0])
    # Top player color bars (Yellow vs White/Cyan)
    cv.hline(19, 23, 13, P["yellow"][4])
    cv.hline(25, 29, 13, P["glass"][5])
    # Crisp 2-column score digits: Yellow "2" & White "3" with inning counter below
    draw_glyph(cv, "2", 19, 15, P["yellow"][5])
    cv.vline(23, 14, 20, P["steel"][2])
    draw_glyph(cv, "5", 25, 15, P["white"][6])
    cv.hline(19, 22, 21, P["green"][4])
    cv.hline(25, 28, 21, P["red"][4])

    # Mounting neck (x=22..25, y=24..25)
    cv.rect(22, 24, 25, 25, P["steel"][3])

    # Lower Thick Accessory & Ball-Box Pedestal Cabinet (x=18..29, y=26..45)
    cv.rect(18, 26, 29, 45, P["kuro"][0])
    cv.rect(19, 27, 28, 30, P["wood"][4])
    cv.hline(19, 28, 31, P["cedar"][5])
    cv.hline(19, 28, 32, P["darkwood"][0])
    # Spare yellow & red carom balls + blue chalk cubes on 5px top tray
    cv.rect(20, 28, 21, 29, P["yellow"][5])
    cv.rect(23, 28, 24, 29, P["red"][4])
    cv.rect(26, 28, 27, 29, P["blue"][5])
    # Front cabinet with cyan hand towel + wooden triangle rack hanging at side
    cv.rect(19, 33, 28, 44, P["kuro"][2])
    cv.rect(20, 34, 27, 42, P["kuro"][1])
    cv.hline(20, 27, 35, P["steel"][5])
    cv.rect(21, 35, 25, 40, P["teal"][4])
    cv.vline(25, 36, 40, P["teal"][2])

    return cv.img


# ==============================================================================
# 7. mo2k-c15-pingpong-table (4x2 = 64x32, Form-Class A)
# ==============================================================================
def gen_pingpong_table() -> Image.Image:
    cv = Canvas(4, 2)
    cv.ground_shadow(5, 28, 59, 30, P["pavement"][0])

    # Foldable tournament steel undercarriage legs & casters
    for lx in (7, 23, 38, 54):
        cv.rect(lx, 22, lx + 2, 29, P["kuro"][1])
        cv.vline(lx + 1, 22, 29, P["steel"][3])
        cv.hline(lx, lx + 2, 30, P["red"][3])
    cv.line(9, 26, 16, 22, P["steel"][4])
    cv.line(53, 26, 46, 22, P["steel"][4])
    for wx in (28, 34):
        cv.rect(wx, 23, wx + 1, 27, P["steel"][3])
        cv.rect(wx, 28, wx + 1, 29, P["kuro"][0])

    # --- STRICT RECTANGULAR 3/4 TABLETOP (x=2..61, y=4..20 => 17px deep 3/4 court!) ---
    cv.rect(2, 4, 61, 22, P["navy"][0])
    cv.rect(3, 5, 60, 19, P["navy"][3])
    cv.rect(4, 6, 29, 11, P["blue"][3])
    cv.rect(33, 6, 58, 11, P["navy"][3])

    # Crisp 1px White Regulation Boundary Lines + Center Doubles Line
    cv.box_outline(3, 5, 60, 19, P["white"][6], corners=True)
    cv.hline(4, 59, 12, P["coolwhite"][4])

    # Diagonal net shadow on right court
    for sy in range(6, 19):
        cv.set(33, sy, P["navy"][1])
        if sy % 2 == 0:
            cv.set(34, sy, P["navy"][2])

    # Front red/navy tournament apron
    cv.hline(3, 60, 20, P["red"][3])
    cv.hline(3, 60, 21, P["navy"][1])
    for bx in (11, 12, 13, 49, 50, 51):
        cv.set(bx, 20, P["white"][5])

    # Taut Center Net & Clamp Posts (x=31..32, y=2..21)
    cv.rect(31, 2, 32, 5, P["kuro"][1])
    cv.set(31, 2, P["steel"][5])
    for ny in range(3, 19):
        if ny == 3:
            cv.set(31, ny, P["white"][6])
            cv.set(32, ny, P["coolwhite"][4])
        else:
            c1 = P["kuro"][1] if (ny % 2 == 0) else P["steel"][3]
            c2 = P["steel"][3] if (ny % 2 == 0) else P["navy"][1]
            cv.set(31, ny, c1)
            cv.set(32, ny, c2)
    cv.rect(31, 18, 32, 21, P["kuro"][0])
    cv.set(31, 18, P["white"][6])
    cv.set(31, 19, P["steel"][5])

    # Rounded Oval Ping-Pong Paddles + 3-Star Balls
    # Left court: Rounded crimson rubber paddle (x=11..14, y=14..17 with clipped corners)
    for dy in range(4):
        for dx in range(4):
            if (dx in (0, 3)) and (dy in (0, 3)):
                continue
            cv.set(11 + dx, 14 + dy, P["red"][4] if (dx + dy < 3) else P["red"][3])
    cv.hline(9, 10, 16, P["cedar"][5])  # flared wooden handle
    cv.set(9, 17, P["cedar"][4])
    cv.set(15, 17, P["navy"][1])
    # Crisp white ball next to left paddle
    cv.set(17, 15, P["white"][6])
    cv.set(18, 15, P["navy"][1])

    # Right court: Rounded black-rubber paddle (x=47..50, y=7..10) + orange 3-star ball
    for dy in range(4):
        for dx in range(4):
            if (dx in (0, 3)) and (dy in (0, 3)):
                continue
            cv.set(47 + dx, 7 + dy, P["kuro"][2] if (dx + dy < 3) else P["kuro"][0])
    cv.set(48, 10, P["red"][3])  # red sponge edge tape
    cv.set(49, 10, P["red"][3])
    cv.hline(51, 52, 8, P["cedar"][5])
    cv.set(52, 7, P["cedar"][4])
    # Orange 3-star ping-pong ball mid-rally
    cv.set(39, 9, P["orange"][4])
    cv.set(39, 8, P["yellow"][5])
    cv.set(40, 9, P["navy"][1])

    return cv.img


# ==============================================================================
# 8. mo2k-c15-dart-machine-el (2x3 = 32x48, Form-Class A)
# ==============================================================================
def gen_dart_machine_el() -> Image.Image:
    """Glowing Dartslive-style black-and-neon electronic soft-tip dartboard cabinet."""
    cv = Canvas(2, 3)
    cv.ground_shadow(5, 43, 29, 46, P["pavement"][0])

    # Strict vertical Class-A cabinet body (x=4..27, y=2..45)
    cv.rect(4, 2, 27, 45, P["kuro"][0])

    # --- 5px DEEP 3/4 TOP HOOD (y=2..6) + 1px FRONT MARQUEE BEVEL (y=7) + 1px EAVE (y=8) ---
    cv.rect(5, 3, 26, 6, P["kuro"][3])
    cv.hline(5, 26, 3, P["kuro"][4])
    cv.hline(5, 15, 7, P["glass"][6])
    cv.hline(16, 26, 7, P["pink"][4])
    cv.hline(5, 26, 8, P["kuro"][0])

    # Flanking glowing vertical LED wing pillars
    for y in range(9, 35):
        cv.set(5, y, P["glass"][6] if (y % 4 != 0) else P["glass"][4])
        cv.set(26, y, P["pink"][4] if (y % 4 != 0) else P["red"][3])

    # --- Upper LCD Scoring Display (x=7..24, y=9..15) ---
    cv.rect(7, 9, 24, 15, P["navy"][0])
    cv.hline(7, 24, 9, P["steel"][2])
    draw_glyph(cv, "5", 8, 10, P["yellow"][5])
    draw_glyph(cv, "0", 12, 10, P["yellow"][5])
    draw_glyph(cv, "1", 16, 10, P["yellow"][5])
    cv.hline(20, 23, 10, P["glass"][5])
    cv.hline(20, 22, 12, P["pink"][4])
    cv.hline(20, 23, 14, P["green"][4])

    # --- Center Hand-Crafted Symmetric 15x15 Electronic Dartboard (x=8..22, y=17..31) ---
    cv.rect(6, 16, 25, 33, P["kuro"][1])
    # Explicit symmetric 15x15 pixel map for crisp bullseye, triple/double rings & LED bezel:
    # Legend: . = background, C = cyan LED bezel, K = dark surround,
    #         R = red ring, B = blue ring, W = white segment, D = dark segment,
    #         G = green outer bull, X = bright red inner bull
    board_15 = [
        "....CCKKKCC....",
        "..CKRRBBBRRKC..",
        ".CKRWWDWDWWRKC.",
        ".KRWDDRBRDDWRK.",
        "CKWDRBBGBBRDWKC",
        "CRWDBWDGDWBDWRC",
        "KBDDWGXXXGWDDbK",
        "KBDDRGXXXGRDDBK",
        "KBDDWGXXXGWDDBK",
        "CRWDBWDGDWBDWRC",
        "CKWDRBBGBBRDWKC",
        ".KRWDDRBRDDWRK.",
        ".CKRWWDWDWWRKC.",
        "..CKRRBBBRRKC..",
        "....CCKKKCC....",
    ]
    cmap = {
        "C": P["glass"][5],
        "K": P["kuro"][0],
        "R": P["red"][4],
        "B": P["blue"][4],
        "b": P["blue"][4],
        "W": P["coolwhite"][5],
        "D": P["kuro"][1],
        "G": P["green"][4],
        "X": P["red"][4],
    }
    for dy, row in enumerate(board_15):
        for dx, ch in enumerate(row):
            if ch in cmap:
                cv.set(8 + dx, 17 + dy, cmap[ch])
    # Center specular bullseye pinpoint + 2 stuck neon darts!
    cv.set(15, 24, P["yellow"][5])  # center bull glow
    cv.set(17, 22, P["yellow"][5])
    cv.set(18, 21, P["orange"][4])
    cv.set(13, 26, P["pink"][5])
    cv.set(12, 27, P["pink"][4])

    # --- Lower Jutting 3/4 Control Podium & Card Reader Deck (y=34..45) ---
    cv.rect(5, 34, 26, 36, P["kuro"][3])
    cv.hline(5, 26, 34, P["steel"][4])
    cv.rect(7, 35, 10, 36, P["glass"][5])
    cv.set(13, 35, P["yellow"][5])
    cv.set(15, 35, P["red"][4])
    for dx in (19, 21, 23):
        cv.set(dx, 35, P["pink"][4])
    cv.hline(5, 26, 37, P["steel"][5])
    cv.rect(5, 38, 26, 44, P["kuro"][1])
    cv.rect(7, 39, 12, 43, P["kuro"][0])
    cv.box_outline(7, 39, 12, 43, P["glass"][4])
    cv.rect(15, 39, 18, 43, P["steel"][2])
    cv.set(16, 40, P["red"][4])
    cv.rect(20, 39, 24, 43, P["kuro"][0])
    cv.box_outline(20, 39, 24, 43, P["pink"][3])

    return cv.img


# ==============================================================================
# 9. mo2k-c15-air-hockey-tbl (4x2 = 64x32, Form-Class A)
# ==============================================================================
def gen_air_hockey_tbl() -> Image.Image:
    cv = Canvas(4, 2)
    cv.ground_shadow(5, 28, 60, 31, P["pavement"][0])

    # Heavy Arcade Pedestal Legs
    for lx in (6, 51):
        cv.rect(lx, 26, lx + 6, 30, P["kuro"][0])
        cv.rect(lx + 1, 26, lx + 5, 29, P["kuro"][2])
        cv.vline(lx + 1, 26, 29, P["steel"][4])
        cv.hline(lx + 1, lx + 5, 30, P["steel"][5])

    # --- STRICT RECTANGULAR 3/4 ARCADE TABLE BODY (x=2..61, y=6..26) ---
    cv.rect(2, 6, 61, 26, P["kuro"][0])

    # Brushed-steel & dark-navy rounded corner bumpers + glowing cyan LED rails (y=7..20)
    cv.rect(3, 7, 60, 20, P["kuro"][2])
    cv.hline(3, 60, 7, P["steel"][5])
    for cx0, cy0 in [(3, 7), (58, 7), (3, 18), (58, 18)]:
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, P["steel"][6])
    cv.box_outline(5, 8, 58, 19, P["glass"][5], corners=True)

    # Recessed left & right goal slots
    cv.rect(3, 11, 5, 16, P["kuro"][0])
    cv.vline(3, 12, 15, P["pink"][4])
    cv.rect(58, 11, 60, 16, P["kuro"][0])
    cv.vline(60, 12, 15, P["yellow"][4])

    # --- Bright Ice-White Air-Cushion Playing Field (x=6..57, y=9..18) ---
    cv.rect(6, 9, 57, 18, P["coolwhite"][5])
    cv.hline(6, 57, 9, P["coolwhite"][3])
    for py in range(11, 18, 2):
        for px in range(8, 56, 3):
            cv.set(px, py, P["coolwhite"][4])

    # Classic red & blue arcade rink markings
    cv.vline(31, 9, 18, P["red"][3])
    cv.vline(32, 9, 18, P["red"][3])
    cv.box_outline(6, 11, 9, 16, P["blue"][4], corners=False)
    cv.box_outline(54, 11, 57, 16, P["blue"][4], corners=False)
    for ox in (17, 45):
        cv.box_outline(ox - 2, 11, ox + 2, 15, P["red"][4], corners=False)

    # Shadow of overhead score bridge across center rink
    cv.rect(29, 10, 34, 18, P["coolwhite"][3])
    cv.vline(31, 10, 18, P["red"][2])
    cv.vline(32, 10, 18, P["red"][2])

    # Two Rounded Circular Crimson Air-Hockey Mallets (Pushers) + Neon Puck!
    for mx, my in [(13, 12), (47, 11)]:
        # 4x3 rounded disc base + 2x2 raised central grip knob
        cv.hline(mx + 1, mx + 2, my, P["red"][3])
        cv.hline(mx, mx + 3, my + 1, P["red"][3])
        cv.hline(mx + 1, mx + 2, my + 2, P["red"][1])
        cv.set(mx + 3, my + 2, P["coolwhite"][2])  # drop shadow
        cv.rect(mx + 1, my, mx + 2, my + 1, P["red"][5])  # central knob highlight
        cv.set(mx + 1, my, P["white"][6])

    # Bright neon-yellow/orange puck streaking across left-center (23, 14)
    cv.rect(23, 14, 24, 15, P["yellow"][5])
    cv.set(25, 15, P["orange"][4])

    # --- Front Bevel (y=20) + Glowing Arcade Cabinet Apron (y=21..25) ---
    cv.hline(3, 60, 20, P["steel"][6])
    cv.hline(3, 60, 21, P["kuro"][0])
    cv.rect(3, 22, 60, 25, P["kuro"][2])
    cv.hline(5, 25, 23, P["glass"][6])
    cv.hline(5, 25, 24, P["teal"][4])
    cv.rect(28, 22, 35, 25, P["steel"][2])
    cv.rect(30, 23, 33, 24, P["kuro"][0])
    cv.set(29, 23, P["red"][4])
    cv.hline(38, 58, 23, P["glass"][6])
    cv.hline(38, 58, 24, P["pink"][4])

    # --- Overhead Digital Score Bridge Arch (x=25..38, y=1..20) ---
    # 3px 3/4 top cap (y=1..3) + 5px tall LED scoreboard face (y=4..8) so 3x5 digits read 100% cleanly!
    cv.rect(25, 1, 38, 9, P["kuro"][0])
    cv.rect(26, 2, 37, 3, P["steel"][5])
    cv.hline(26, 37, 2, P["white"][6])
    cv.rect(26, 4, 37, 8, P["navy"][0])
    draw_glyph(cv, "7", 27, 4, P["red"][4])
    draw_glyph(cv, ":", 31, 4, P["yellow"][5])
    draw_glyph(cv, "5", 33, 4, P["glass"][6])
    # Front bridge support pillar anchored cleanly onto front rail (x=30..33, y=17..20)
    cv.rect(30, 17, 33, 20, P["steel"][3])
    cv.vline(30, 17, 20, P["kuro"][0])
    cv.vline(33, 17, 20, P["kuro"][0])
    cv.vline(31, 17, 19, P["steel"][5])

    return cv.img


# ==============================================================================
# 10. mo2k-c15-bowling-shoe-rk (3x3 = 48x48, Form-Class A)
# ==============================================================================
def draw_rental_shoe_pair(cv: Canvas, x0: int, y0: int, variant: int = 0) -> None:
    """Iconic red-and-blue two-tone bowling rental shoes inside a cubby slot."""
    for sx in (x0, x0 + 3):
        cv.set(sx, y0, P["blue"][4])
        cv.set(sx + 1, y0, P["blue"][3])
        cv.set(sx, y0 + 1, P["white"][6])
        cv.set(sx + 1, y0 + 1, P["red"][3] if variant % 2 == 0 else P["blue"][4])
        cv.set(sx, y0 + 2, P["red"][4])
        cv.set(sx + 1, y0 + 2, P["red"][3])
        cv.set(sx, y0 + 3, P["cream"][5])
        cv.set(sx + 1, y0 + 3, P["cream"][4])


def gen_bowling_shoe_rk() -> Image.Image:
    cv = Canvas(3, 3)
    cv.ground_shadow(4, 43, 46, 46, P["pavement"][0])

    # Strict vertical Class-A full cabinet body (x=2..45, y=2..45)
    cv.rect(2, 2, 45, 45, P["darkwood"][0])

    # --- 7px DEEP 3/4 MAPLE TOP COUNTER/ROOF (y=2..8) + 1px EDGE (y=9) + 1px EAVE (y=10) ---
    cv.rect(3, 3, 44, 8, P["cedar"][4])
    cv.hline(3, 44, 3, P["cedar"][5])
    cv.hline(4, 43, 5, P["cedar"][5])
    cv.hline(4, 43, 7, P["cedar"][3])
    # Shoe-deodorizer aerosol spray can + size chart plaque + returned shoe pair on top counter
    cv.rect(7, 3, 8, 6, P["glass"][5])
    cv.hline(7, 8, 2, P["white"][6])
    cv.set(7, 4, P["white"][6])
    cv.rect(15, 3, 22, 6, P["kuro"][1])
    cv.hline(16, 21, 4, P["red"][4])
    cv.hline(16, 20, 5, P["white"][5])
    draw_rental_shoe_pair(cv, 27, 3, 0)

    cv.hline(3, 44, 9, P["cedar"][6])
    cv.hline(3, 44, 10, P["darkwood"][0])

    # --- LEFT 2/3: 4x4 Wooden Bowling Rental Shoe Cubbies (x=3..30, y=11..42) ---
    cv.rect(3, 11, 30, 42, P["wood"][3])
    col_spans = [(4, 9), (11, 16), (18, 23), (25, 29)]
    row_spans = [(12, 17), (20, 25), (28, 33), (36, 41)]

    for r_idx, (ry0, ry1) in enumerate(row_spans):
        shelf_y = ry1 + 1
        cv.hline(3, 30, shelf_y, P["cedar"][5])
        for c_idx, (cx0, cx1) in enumerate(col_spans):
            cv.rect(cx0, ry0, cx1, ry1, P["darkwood"][0])
            cv.hline(cx0, cx1, ry1, P["wood"][1])
            cv.set(cx0 + 1, shelf_y, P["white"][6])
            cv.set(cx0 + 2, shelf_y, P["glass"][5] if r_idx < 2 else P["yellow"][4])
            if (r_idx, c_idx) == (1, 2):
                continue
            elif (r_idx, c_idx) == (2, 0):
                cv.rect(cx0 + 1, ry1 - 2, cx0 + 4, ry1, P["white"][5])
                cv.hline(cx0 + 1, cx0 + 4, ry1 - 1, P["coolwhite"][3])
            else:
                draw_rental_shoe_pair(cv, cx0, ry1 - 3, r_idx + c_idx)

    # --- RIGHT 1/3: 3-Tier Heavy-Duty Steel House Bowling Ball Rack (x=31..44, y=11..42) ---
    cv.rect(31, 11, 44, 42, P["kuro"][1])
    cv.vline(31, 11, 42, P["steel"][2])
    cv.vline(44, 11, 42, P["steel"][2])

    ball_tiers = [
        (13, P["pink"], P["teal"]),
        (23, P["orange"], P["green"]),
        (33, P["blue"], P["red"]),
    ]
    for ty, ramp_l, ramp_r in ball_tiers:
        cv.rect(32, ty - 1, 43, ty + 5, P["kuro"][0])
        draw_bowling_ball_5(cv, 32, ty, ramp_l, holes=True)
        draw_bowling_ball_5(cv, 38, ty, ramp_r, holes=True)
        cv.hline(32, 43, ty + 5, P["steel"][5])
        cv.hline(32, 43, ty + 6, P["steel"][2])
        cv.set(34, ty + 5, P["yellow"][4])
        cv.set(40, ty + 5, P["white"][6])

    # Sturdy Baseboard Kick-Plinth (y=43..45)
    cv.rect(3, 43, 44, 44, P["darkwood"][2])
    cv.hline(3, 44, 43, P["wood"][2])
    cv.hline(2, 45, 45, P["darkwood"][0])

    return cv.img


# ==============================================================================
# Batch Manifest & 4x Labeled QA Preview Sheet
# ==============================================================================
ITEMS = [
    ("mo2k-c15-bowling-return", "Class A | 2x2", gen_bowling_return),
    ("mo2k-c15-bowling-pins-10", "Class C | 3x2", gen_bowling_pins_10),
    ("mo2k-c15-bowling-score-d", "Class B | 3x2", gen_bowling_score_d),
    ("mo2k-c15-billiard-table-g", "Class A | 4x2", gen_billiard_table_g),
    ("mo2k-c15-carom-table-blue", "Class A | 4x2", gen_carom_table_blue),
    ("mo2k-c15-cue-rack-score", "Class A | 2x3", gen_cue_rack_score),
    ("mo2k-c15-pingpong-table", "Class A | 4x2", gen_pingpong_table),
    ("mo2k-c15-dart-machine-el", "Class A | 2x3", gen_dart_machine_el),
    ("mo2k-c15-air-hockey-tbl", "Class A | 4x2", gen_air_hockey_tbl),
    ("mo2k-c15-bowling-shoe-rk", "Class A | 3x3", gen_bowling_shoe_rk),
]


def verify_piece_strict(item_id: str, img: Image.Image) -> None:
    allowed = {c[:3] for ramp in P.values() for c in ramp}
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                assert (r, g, b) in allowed, f"{item_id}: palette violation {(r,g,b)} at ({x},{y})"


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    cols = 4
    rows = math.ceil(len(rendered) / cols)
    cell_w = 300
    cell_h = 260
    pad = 20
    header_h = 48
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - Batch c15_b03 (Bowling / Billiards / Table Tennis / Darts 10pc) - 4x QA Sheet",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        draw.rectangle(
            [cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(46, 49, 64, 255),
            outline=(82, 88, 110, 255),
            width=1,
        )

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 24 + (192 - up.height) // 2

        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (58, 62, 78, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 54, 70, 255)
                draw.rectangle(
                    [sx + tx, sy + ty, min(sx + tx + 15, sx + up.width - 1), min(sy + ty + 15, sy + up.height - 1)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(110, 140, 175, 255), width=1)

        label = item_id.replace("mo2k-c15-", "")
        draw.text((cx0 + 14, cy0 + cell_h - 36), f"{label}", fill=(245, 245, 240, 255), font=font)
        draw.text(
            (cx0 + 14, cy0 + cell_h - 22),
            f"{meta} ({img.width}x{img.height}px)",
            fill=(164, 196, 224, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, meta, fn in ITEMS:
        img = fn()
        verify_piece_strict(item_id, img)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, meta, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height})")

    build_preview_4x(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
