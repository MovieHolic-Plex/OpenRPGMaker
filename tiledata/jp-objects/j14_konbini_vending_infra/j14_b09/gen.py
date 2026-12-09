#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J14 Konbini, Vending & Life Infrastructure — Batch j14_b09
(주유소·세차장·자전거·배달 인프라 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j14-gas-pump-jp-red (3x3 = 48x48, Class A)
#    Bright red-and-white Japanese self-serve gas station fuel island pump
#    with red regular, yellow high-octane and green diesel nozzles.
# ==============================================================================
def gen_gas_pump_jp_red() -> None:
    c = Canvas(48, 48)
    rd, mp, og, yw = P["red"], P["maple"], P["orange"], P["yellow"]
    gr, wh, cw, st = P["green"], P["white"], P["coolwhite"], P["steel"]
    ku, gl, cc, asph = P["kuro"], P["glass"], P["concrete"], P["asphalt"]

    # Ground shadow (bottom-right)
    c.ground_shadow(6, 42, 45, 46, asph[1])
    c.ground_shadow(43, 39, 45, 43, asph[1])

    # Concrete fuel island curb base (x=3..43, y=38..45)
    c.stroke_rect(3, 38, 43, 45, cc[0])
    c.fill_rect(4, 39, 42, 41, cc[4])
    c.hline(4, 38, 39, cc[5])
    c.hline(4, 42, 42, cc[6])  # bright front curb rim
    c.fill_rect(4, 43, 42, 44, cc[2])
    c.hline(4, 24, 43, cc[3])
    # Corner cut rounding on island
    c.set(3, 38, TRANSPARENT)
    c.set(43, 38, TRANSPARENT)
    c.set(4, 38, cc[0])
    c.set(42, 38, cc[0])

    # Main dispenser cabinet (x=10..36, y=4..41) - Class A 7px top plane
    c.stroke_rect(10, 4, 36, 41, mp[0])
    # 3/4 Top canopy plane (y=5..9) + 1px front lip (y=10) + eave shadow (y=11)
    c.fill_rect(11, 5, 35, 9, rd[4])
    c.hline(11, 31, 5, rd[5])
    c.hline(11, 14, 6, rd[5])
    # Stainless service hatch strip on top plane
    c.fill_rect(16, 6, 30, 8, st[4])
    c.hline(16, 30, 6, st[5])
    c.hline(16, 30, 8, st[2])
    # Front lip & eave shadow
    c.hline(11, 35, 10, rd[5])
    c.hline(11, 35, 11, mp[1])

    # Illuminated crimson-orange brand marquee (y=12..16)
    c.fill_rect(11, 12, 35, 16, rd[3])
    c.hline(11, 35, 16, og[4])
    # Brand badge & crisp "SELF" / katakana pixel motif
    c.fill_rect(12, 13, 16, 15, wh[6])
    c.fill_rect(13, 13, 15, 14, og[4])
    c.set(14, 13, yw[5])
    # 'S' (18..20), 'E' (22..24), 'L' (26..27), 'F' (29..31)
    for px in (19, 20, 22, 23, 24, 26, 29, 30, 31):
        c.set(px, 13, wh[6])
    for px in (18, 19, 22, 23, 26, 29, 30):
        c.set(px, 14, wh[6])
    for px in (18, 19, 22, 23, 24, 26, 27, 29):
        c.set(px, 15, wh[5])

    # Upper white body panel (y=17..29)
    c.vline(10, 17, 30, cw[0])
    c.vline(36, 17, 30, cw[0])
    c.fill_rect(11, 17, 35, 29, wh[5])
    c.hline(11, 35, 17, wh[6])
    c.vline(11, 17, 29, wh[6])
    c.vline(35, 17, 29, cw[3])

    # Left interactive touchscreen & payment module (x=12..20, y=18..28)
    c.fill_rect(12, 18, 20, 28, ku[1])
    c.stroke_rect(12, 18, 20, 28, st[1])
    # Glowing blue customer touchscreen
    c.fill_rect(13, 19, 19, 23, gl[4])
    c.hline(13, 18, 19, gl[6])
    c.set(14, 21, wh[6])
    c.set(15, 21, wh[6])
    c.set(17, 21, yw[5])
    # Card reader, IC pad & receipt slot
    c.fill_rect(13, 25, 15, 26, gr[4])  # glowing card slot
    c.fill_rect(17, 25, 19, 27, st[4])  # keypad
    c.hline(13, 15, 27, wh[5])  # receipt slip

    # Right digital Yen/Liter meter window (x=22..34, y=18..22)
    c.fill_rect(22, 18, 34, 22, ku[0])
    c.hline(23, 33, 19, gl[5])
    for px in (25, 27, 29, 31, 32):
        c.set(px, 19, wh[6])
        c.set(px, 21, yw[5])
    c.hline(22, 34, 22, st[3])

    # Lower crimson front skirt & kickplate (y=30..40)
    c.fill_rect(11, 30, 35, 38, rd[3])
    c.hline(11, 20, 30, rd[4])
    c.vline(11, 30, 38, rd[4])
    c.vline(35, 30, 38, mp[2])
    # Static-electricity touch pad on left lower door
    c.fill_rect(13, 32, 18, 36, ku[1])
    c.stroke_rect(13, 32, 18, 36, wh[5])
    c.fill_rect(15, 33, 16, 35, og[4])
    # Stainless kickplate
    c.fill_rect(11, 39, 35, 40, st[3])
    c.hline(11, 28, 39, st[5])

    # Recessed 3-nozzle holster bay (x=21..34, y=23..33)
    c.fill_rect(21, 23, 34, 33, ku[0])
    c.hline(21, 34, 23, st[1])
    c.vline(21, 23, 33, st[1])
    c.hline(21, 34, 33, st[4])

    # 3 Color-coded Japanese fuel nozzles: Red (Regular), Yellow (High-Octane), Green (Diesel)
    # Red Regular nozzle (x=22..24)
    c.fill_rect(22, 25, 24, 29, rd[3])
    c.hline(22, 24, 25, rd[5])
    c.set(23, 24, st[5])
    c.hline(22, 24, 30, st[4])
    # Yellow High-Octane nozzle (x=26..28)
    c.fill_rect(26, 25, 28, 29, yw[3])
    c.hline(26, 28, 25, yw[5])
    c.set(27, 24, st[5])
    c.hline(26, 28, 30, st[4])
    # Green Diesel nozzle (x=30..32)
    c.fill_rect(30, 25, 32, 29, gr[3])
    c.hline(30, 32, 25, gr[5])
    c.set(31, 24, st[5])
    c.hline(30, 32, 30, st[4])

    # Three hanging black rubber fuel hoses looping below nozzles
    for hx in (23, 27, 31):
        c.vline(hx, 31, 37, ku[1])
        c.vline(hx + 1, 33, 38, ku[0])
        c.set(hx, 38, ku[1])

    # Safety yellow-and-black steel island bollards on left (x=5..8) & right (x=38..41)
    for bx in (5, 38):
        c.stroke_rect(bx, 29, bx + 3, 41, ku[0])
        c.fill_rect(bx + 1, 30, bx + 2, 40, yw[4])
        c.hline(bx + 1, bx + 2, 30, yw[5])  # bollard cap highlight
        c.vline(bx + 1, 31, 40, yw[5])
        # Black hazard stripes
        for sy in (33, 34, 37, 38):
            c.hline(bx + 1, bx + 2, sy, ku[1])

    c.save("jp-j14-gas-pump-jp-red")


# ==============================================================================
# 2. jp-j14-gas-price-board (2x4 = 32x64, Class A)
#    Tall blue-and-red Japanese gas station digital fuel price totem displaying
#    glowing orange LED numbers for Regular, High-Octane and Diesel.
# ==============================================================================
def _draw_tiny_led_digit(c: Canvas, x: int, y: int, digit: str, hi: RGBA, lo: RGBA) -> None:
    """3x5 crisp pixel LED digit."""
    glyphs = {
        "1": ["010", "110", "010", "010", "111"],
        "4": ["101", "101", "111", "001", "001"],
        "5": ["111", "100", "111", "001", "111"],
        "6": ["111", "100", "111", "101", "111"],
        "7": ["111", "001", "001", "010", "010"],
        "8": ["111", "101", "111", "101", "111"],
        "9": ["111", "101", "111", "001", "111"],
    }
    pat = glyphs[digit]
    for dy, row in enumerate(pat):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.set(x + dx, y + dy, hi if (dy < 2 or dx == 1) else lo)


def gen_gas_price_board() -> None:
    c = Canvas(32, 64)
    bl, nv, rd, og = P["blue"], P["navy"], P["red"], P["orange"]
    yw, gr, wh, cw = P["yellow"], P["green"], P["white"], P["coolwhite"]
    st, ku, cc, asph = P["steel"], P["kuro"], P["concrete"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(7, 58, 29, 62, asph[1])

    # Concrete anchor plinth (x=4..26, y=54..61) - 3/4 slab
    c.stroke_rect(4, 54, 26, 61, cc[0])
    c.fill_rect(5, 55, 25, 57, cc[4])
    c.hline(5, 22, 55, cc[5])
    c.hline(5, 25, 58, cc[6])
    c.fill_rect(5, 59, 25, 60, cc[2])
    c.hline(5, 16, 59, cc[3])
    # Anchor flange bolts
    for bx in (7, 15, 23):
        c.set(bx, 57, st[2])

    # Main tall totem cabinet (x=5..25, y=2..56) - Class A 6px top plane
    c.stroke_rect(5, 2, 25, 56, nv[0])
    # 3/4 Top plane (y=3..7) + 1px front rim (y=8) + shadow (y=9)
    c.fill_rect(6, 3, 24, 7, st[5])
    c.hline(6, 21, 3, cw[5])
    c.fill_rect(9, 4, 21, 6, bl[4])  # blue top cap inset
    c.hline(9, 19, 4, bl[5])
    c.hline(6, 24, 8, wh[6])
    c.hline(6, 24, 9, nv[1])

    # Illuminated brand crown sign (y=10..19)
    c.fill_rect(6, 10, 24, 19, wh[5])
    c.hline(6, 24, 10, wh[6])
    c.vline(6, 10, 19, wh[6])
    c.vline(24, 10, 19, cw[3])
    # Iconic Japanese crimson-orange sun/flame gas emblem
    c.fill_rect(10, 11, 20, 17, rd[3])
    c.fill_rect(11, 11, 19, 15, rd[4])
    c.fill_rect(12, 12, 18, 14, og[4])
    c.fill_rect(14, 12, 16, 13, yw[5])
    c.hline(10, 20, 18, bl[3])

    # "24H SELF" bright blue-and-red sub-banner (y=20..23)
    c.fill_rect(6, 20, 24, 23, rd[3])
    c.hline(6, 24, 20, rd[4])
    for px in (8, 9, 11, 12, 14, 15, 17, 19, 21, 22):
        c.set(px, 21, wh[6])
    for px in (8, 11, 12, 14, 17, 18, 21):
        c.set(px, 22, wh[5])

    # Main deep-blue LED price display body (y=24..51)
    c.fill_rect(6, 24, 24, 51, bl[2])
    c.vline(6, 24, 51, bl[3])
    c.vline(24, 24, 51, nv[1])
    c.hline(6, 24, 24, bl[4])

    # Three stacked fuel grade rows:
    # 1) Regular (Red badge + LED "168") y=26..32
    # 2) High-Octane (Yellow badge + LED "179") y=35..41
    # 3) Diesel (Green badge + LED "145") y=44..50
    rows_spec = [
        (26, rd[3], rd[5], wh[6], "168"),
        (35, yw[3], yw[5], ku[0], "179"),
        (44, gr[3], gr[5], wh[6], "145"),
    ]
    for ry, badge_c, badge_hi, glyph_c, price in rows_spec:
        # Left grade color badge (x=7..9, y=ry..ry+6)
        c.fill_rect(7, ry, 9, ry + 6, badge_c)
        c.hline(7, 9, ry, badge_hi)
        c.set(8, ry + 2, glyph_c)
        c.set(8, ry + 4, glyph_c)

        # Dark recessed LED window (x=10..23, y=ry..ry+6)
        c.fill_rect(10, ry, 23, ry + 6, ku[0])
        c.hline(10, 23, ry, nv[0])
        c.hline(10, 23, ry + 6, bl[3])

        # 3 glowing orange/amber LED digits inside window
        _draw_tiny_led_digit(c, 11, ry + 1, price[0], yw[5], og[4])
        _draw_tiny_led_digit(c, 15, ry + 1, price[1], yw[5], og[4])
        _draw_tiny_led_digit(c, 19, ry + 1, price[2], yw[5], og[4])

    # Lower white/steel entrance arrow skirt (y=52..55)
    c.fill_rect(6, 52, 24, 55, cw[4])
    c.hline(6, 24, 52, wh[6])
    # Red "IN" arrow pointing right
    c.hline(9, 18, 53, rd[3])
    c.hline(9, 18, 54, rd[3])
    c.vline(17, 52, 55, rd[3])
    c.set(19, 53, rd[4])
    c.set(19, 54, rd[3])

    c.save("jp-j14-gas-price-board")


# ==============================================================================
# 3. jp-j14-gas-towel-rack (3x2 = 48x32, Class B)
#    Service-island metal stand holding a coiled air-pressure hose,
#    blue windshield wash bucket, squeegee and folded red/blue wiping towels.
# ==============================================================================
def gen_gas_towel_rack() -> None:
    c = Canvas(48, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    rd, yw, og, asph = P["red"], P["yellow"], P["orange"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(5, 27, 45, 30, asph[1])

    # --- Left unit: Tire Air-Pressure Stand & Coiled Hose (x=4..16, y=4..28) ---
    # Base plate (x=4..15, y=25..28)
    c.stroke_rect(4, 25, 15, 28, st[0])
    c.fill_rect(5, 26, 14, 27, st[3])
    c.hline(5, 13, 26, st[5])

    # Blue/steel air stand housing (x=7..13, y=4..25)
    c.stroke_rect(7, 4, 13, 25, nv[0])
    # 3/4 cap (y=5..7) + front rim (y=8)
    c.fill_rect(8, 5, 12, 7, bl[4])
    c.hline(8, 12, 5, bl[5])
    c.hline(8, 12, 8, wh[6])
    c.fill_rect(8, 9, 12, 24, bl[3])
    c.vline(8, 9, 24, bl[4])
    # Round white tire-pressure dial gauge (x=7..13, y=9..15)
    c.fill_rect(8, 10, 12, 14, wh[6])
    c.stroke_rect(7, 9, 13, 15, st[1])
    c.hline(8, 12, 9, st[5])
    c.set(10, 12, rd[3])  # gauge needle center
    c.set(11, 11, rd[4])  # needle tip
    c.set(9, 13, ku[2])

    # Coiled air-pressure hose hanging on left side bracket (x=3..15, y=16..24)
    c.hline(5, 15, 16, st[4])  # hook bar
    # Rounded double hose coil on left hook (x=3..8, y=17..24)
    c.hline(4, 7, 17, og[4])
    c.hline(4, 7, 24, ku[1])
    c.vline(3, 18, 23, ku[1])
    c.vline(4, 18, 23, og[4])
    c.vline(7, 18, 23, og[3])
    c.vline(8, 18, 23, ku[1])
    # Brass chuck & hose lead on right side of post
    c.vline(14, 17, 22, ku[1])
    c.set(15, 22, yw[4])  # brass air chuck nozzle
    c.set(15, 23, st[5])

    # --- Right unit: Stainless Towel & Windshield-Wash Service Rack (x=18..43, y=3..29) ---
    # Back rear legs (darker for 3/4 depth)
    c.vline(20, 6, 26, st[2])
    c.vline(41, 6, 26, st[2])

    # Top towel shelf frame (x=18..43, y=5..11) - Class B 5px 3/4 shelf top
    c.stroke_rect(18, 5, 43, 11, st[0])
    c.fill_rect(19, 6, 42, 9, st[4])
    c.hline(19, 42, 6, st[5])
    c.hline(19, 42, 10, st[6])  # bright chrome front rail

    # Three neat stacks of folded wiping towels sitting on top shelf (y=3..9):
    # 1) Blue body towels (x=20..26)
    c.stroke_rect(20, 3, 26, 9, nv[0])
    c.fill_rect(21, 4, 25, 6, bl[4])
    c.hline(21, 25, 4, bl[5])
    c.hline(21, 25, 7, gl[5])  # folded towel front crease
    c.hline(21, 25, 8, bl[3])

    # 2) Yellow/white glass towels (x=28..34)
    c.stroke_rect(28, 3, 34, 9, yw[1])
    c.fill_rect(29, 4, 33, 6, yw[4])
    c.hline(29, 33, 4, yw[5])
    c.hline(29, 33, 7, wh[6])
    c.hline(29, 33, 8, yw[3])

    # 3) Red wheel/interior towels (x=36..41)
    c.stroke_rect(36, 3, 41, 9, rd[0])
    c.fill_rect(37, 4, 40, 6, rd[4])
    c.hline(37, 40, 4, rd[5])
    c.hline(37, 40, 7, og[5])
    c.hline(37, 40, 8, rd[3])

    # Lower shelf deck (x=18..43, y=23..27)
    c.stroke_rect(18, 23, 43, 27, st[0])
    c.fill_rect(19, 24, 42, 25, st[3])
    c.hline(19, 42, 26, st[5])

    # Blue windshield-wash bucket on lower left of rack (x=20..29, y=15..25)
    c.stroke_rect(20, 15, 29, 25, nv[0])
    # 3/4 elliptical water rim (y=16..18)
    c.fill_rect(21, 16, 28, 18, gl[4])
    c.hline(22, 27, 16, gl[6])  # soapy water glint
    c.hline(21, 28, 19, bl[5])  # bucket front rim
    c.fill_rect(21, 20, 28, 24, bl[3])
    c.vline(21, 20, 24, bl[4])
    c.hline(20, 29, 21, wh[5])  # bail wire handle

    # Long T-head window squeegee leaning out of bucket (x=25..31, y=11..20)
    c.vline(27, 13, 18, st[5])  # handle
    c.vline(28, 13, 18, st[2])
    c.fill_rect(25, 11, 31, 13, ku[1])  # squeegee sponge head
    c.hline(25, 31, 11, tl[4])  # rubber blade edge
    c.hline(25, 31, 12, st[5])

    # Wire return basket for used towels on lower right (x=32..41, y=16..25)
    c.stroke_rect(32, 16, 41, 25, st[1])
    c.fill_rect(33, 17, 40, 24, ku[2])
    # Tossed red & blue cloths visible inside mesh
    c.fill_rect(33, 18, 36, 22, bl[3])
    c.set(34, 18, bl[5])
    c.fill_rect(37, 19, 40, 23, rd[3])
    c.set(38, 19, rd[4])
    # Front wire mesh bars
    for mx in (34, 36, 38, 40):
        c.vline(mx, 17, 24, st[4])
    c.hline(32, 41, 16, st[5])
    c.hline(32, 41, 20, st[4])

    # Front chrome vertical legs & rubber feet (x=18..19, x=42..43)
    for lx in (18, 42):
        c.vline(lx, 6, 29, st[1])
        c.vline(lx + 1, 6, 28, st[5])
        c.hline(lx, lx + 1, 29, ku[1])

    c.save("jp-j14-gas-towel-rack")


# ==============================================================================
# 4. jp-j14-gas-oil-display (3x2 = 48x32, Class B)
#    Outdoor gas-station wire rack stacked with bright metallic 4L motor-oil
#    cans and blue windshield washer jugs.
# ==============================================================================
def gen_gas_oil_display() -> None:
    c = Canvas(48, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    rd, og, yw, gr = P["red"], P["orange"], P["yellow"], P["green"]
    bl, nv, gl, asph = P["blue"], P["navy"], P["glass"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(7, 27, 44, 30, asph[1])

    # Back rack posts
    c.vline(7, 5, 27, st[2])
    c.vline(40, 5, 27, st[2])

    # Top promotional POP sign header (x=8..39, y=2..6) - thin Class B placard
    c.stroke_rect(8, 2, 39, 6, rd[0])
    c.fill_rect(9, 3, 38, 5, rd[3])
    c.hline(9, 38, 3, rd[4])
    # Yellow "OIL" badge + white lettering pixels
    c.fill_rect(10, 3, 16, 5, yw[4])
    c.set(11, 4, rd[2])
    c.set(13, 4, rd[2])
    c.set(15, 4, rd[2])
    for px in range(19, 36, 2):
        c.set(px, 4, wh[6])

    # Upper shelf tray (x=5..42, y=13..16)
    c.stroke_rect(5, 13, 42, 16, st[0])
    c.fill_rect(6, 14, 41, 14, st[3])
    c.hline(6, 41, 15, st[5])

    # Four rectangular 4L Japanese metallic motor-oil cans on upper shelf (y=7..14)
    # Each can has a 3px 3/4 rectangular top plane + tiny pouring cap + metallic front label
    cans = [
        (8, st[4], st[6], rd[3], wh[6]),     # Silver synthetic 0W-20 w/ red stripe
        (16, yw[3], yw[5], ku[1], rd[4]),    # Gold premium 5W-30 w/ black/red label
        (24, rd[3], rd[5], wh[6], yw[4]),    # Red racing 10W-40 w/ white/gold stripe
        (32, gr[3], gr[5], wh[6], yw[4]),    # Green eco hybrid oil w/ white stripe
    ]
    for cx, body_c, hi_c, stripe1, stripe2 in cans:
        c.stroke_rect(cx, 7, cx + 6, 14, ku[0])
        # 3/4 metallic tin top lid (y=8..9) + bright front edge (y=10)
        c.fill_rect(cx + 1, 8, cx + 5, 9, st[5])
        c.set(cx + 4, 8, rd[4])  # red screw spout cap
        c.set(cx + 2, 8, st[2])  # handle indentation
        c.hline(cx + 1, cx + 5, 10, hi_c)
        # Can front face (y=11..14)
        c.fill_rect(cx + 1, 11, cx + 5, 14, body_c)
        c.vline(cx + 1, 11, 14, hi_c)
        c.hline(cx + 1, cx + 5, 12, stripe1)
        c.set(cx + 3, 13, stripe2)
        c.set(cx + 4, 13, stripe2)

    # Lower shelf tray (x=5..42, y=24..27)
    c.stroke_rect(5, 24, 42, 27, st[0])
    c.fill_rect(6, 25, 41, 25, st[3])
    c.hline(6, 41, 26, st[5])

    # Three plump 2L sky-blue translucent windshield washer jugs on lower left (x=8, 15, 22)
    for jx in (8, 15, 22):
        c.stroke_rect(jx, 17, jx + 5, 25, nv[1])
        # Bottle cap & molded 3/4 shoulder
        c.hline(jx + 2, jx + 3, 17, bl[4])
        c.set(jx + 2, 17, yw[4] if jx == 22 else bl[5])
        c.fill_rect(jx + 1, 18, jx + 4, 19, gl[5])
        # Blue washer fluid body + white front label
        c.fill_rect(jx + 1, 20, jx + 4, 24, bl[4])
        c.vline(jx + 1, 20, 24, gl[5])
        c.fill_rect(jx + 2, 21, jx + 4, 22, wh[6])
        c.set(jx + 3, 21, bl[3])

    # Two radiator coolant / fuel additive bottles on lower right (x=29..33, x=35..39)
    # Green LLC coolant jug
    c.stroke_rect(29, 17, 33, 25, ku[0])
    c.hline(30, 32, 17, gr[4])
    c.fill_rect(30, 18, 32, 19, gr[5])
    c.fill_rect(30, 20, 32, 24, gr[3])
    c.hline(30, 32, 21, wh[6])
    # Orange winter de-icer / additive bottle
    c.stroke_rect(35, 18, 39, 25, ku[0])
    c.hline(36, 38, 18, og[5])
    c.fill_rect(36, 19, 38, 24, og[4])
    c.hline(36, 38, 21, yw[5])
    c.hline(36, 38, 22, wh[5])

    # Front tubular steel side frames & 4 caster wheels
    for lx in (5, 41):
        c.vline(lx, 6, 27, st[1])
        c.vline(lx + 1, 6, 27, st[5])
        # Caster wheel
        c.fill_rect(lx, 28, lx + 1, 29, ku[1])
        c.set(lx, 28, st[4])

    c.save("jp-j14-gas-oil-display")


# ==============================================================================
# 5. jp-j14-carwash-arch-jp (4x3 = 64x48, Class A)
#    Japanese self-service gas station blue-and-white automated drive-through
#    car-wash gantry arch with spinning blue nylon brush rollers.
#    Open walkthrough, NO people.
# ==============================================================================
def gen_carwash_arch_jp() -> None:
    c = Canvas(64, 48)
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    yw, og, rd, gr = P["yellow"], P["orange"], P["red"], P["green"]
    asph = P["asphalt"]

    # Ground shadows under left and right gantry legs ONLY (center lane stays open walkthrough!)
    c.ground_shadow(5, 42, 22, 46, asph[1])
    c.ground_shadow(43, 42, 60, 46, asph[1])

    # Steel & yellow wheel-guide tracks flanking the open drive-through lane
    # Left guide rail (x=15..20, y=40..45)
    c.fill_rect(15, 41, 19, 44, st[3])
    c.hline(15, 19, 41, st[5])
    c.fill_rect(15, 43, 19, 45, yw[4])
    c.hline(15, 19, 43, yw[5])
    c.stroke_rect(15, 40, 19, 45, ku[1])
    # Right guide rail (x=44..48, y=40..45)
    c.fill_rect(44, 41, 48, 44, st[3])
    c.hline(44, 48, 41, st[5])
    c.fill_rect(44, 43, 48, 45, yw[4])
    c.hline(44, 48, 43, yw[5])
    c.stroke_rect(44, 40, 48, 45, ku[1])

    # --- Top Horizontal Gantry Bridge & Class A 7px Roof (x=5..58, y=3..18) ---
    c.stroke_rect(5, 3, 58, 18, nv[0])
    # 3/4 Top plane (y=4..9) + 1px front rim (y=10) + eave shadow (y=11)
    c.fill_rect(6, 4, 57, 9, cw[4])
    c.hline(6, 52, 4, wh[6])
    c.vline(6, 4, 9, wh[6])
    # Top dryer blower housing & ribbed roof ducts (x=19..44, y=5..8)
    c.stroke_rect(19, 5, 44, 8, st[2])
    c.fill_rect(20, 6, 43, 7, st[4])
    for rx in range(22, 43, 3):
        c.vline(rx, 5, 8, st[5])
    # Blue end-caps on top plane
    c.fill_rect(7, 5, 14, 8, bl[4])
    c.hline(7, 14, 5, bl[5])
    c.fill_rect(49, 5, 56, 8, bl[4])
    c.hline(49, 55, 5, bl[5])

    # Crisp 1px front roof lip & under-lip shadow
    c.hline(6, 57, 10, wh[6])
    c.hline(6, 57, 11, cw[1])

    # Upper bridge fascia (y=12..17)
    c.fill_rect(6, 12, 57, 17, wh[5])
    c.hline(6, 57, 12, wh[6])
    c.hline(6, 22, 14, bl[3])
    c.hline(6, 22, 15, bl[4])
    c.hline(6, 22, 16, tl[3])
    c.hline(41, 57, 14, bl[3])
    c.hline(41, 57, 15, bl[4])
    c.hline(41, 57, 16, tl[3])

    # Center digital entry status sign ("OK / CAR WASH" LED matrix, x=23..40, y=12..17)
    c.fill_rect(23, 12, 40, 17, ku[0])
    c.stroke_rect(23, 12, 40, 17, st[2])
    # Green circle "OK" + amber directional chevrons
    c.fill_rect(25, 14, 27, 16, gr[4])
    c.set(26, 15, ku[0])
    for px in (30, 31, 33, 35, 37, 38):
        c.set(px, 14, gr[5] if px < 34 else og[4])
        c.set(px, 15, gr[4] if px < 34 else yw[5])

    # Corner amber/red strobe beacons on fascia
    c.fill_rect(8, 13, 10, 15, og[4])
    c.set(8, 13, yw[5])
    c.fill_rect(53, 13, 55, 15, og[4])
    c.set(53, 13, yw[5])

    # --- Suspended Top Horizontal Roof-Brush Roller (x=16..47, y=19..24) ---
    c.hline(16, 47, 19, st[2])  # gantry roller axle shield
    for bx in range(17, 47):
        stripe_hi = (bx % 4 == 0)
        stripe_sh = (bx % 4 == 2)
        c.set(bx, 20, gl[5] if stripe_hi else bl[4])
        c.set(bx, 21, bl[5] if stripe_hi else (bl[2] if stripe_sh else bl[3]))
        c.set(bx, 22, bl[4] if stripe_hi else (bl[1] if stripe_sh else bl[3]))
        c.set(bx, 23, bl[2] if (bx % 2 == 0) else nv[1])
        # Feathered bristle fringe along bottom edge keeping walkthrough airy
        if bx % 2 == 0:
            c.set(bx, 24, bl[3])

    # --- Left & Right Gantry Columns (x=5..15 and x=48..58, y=18..44) ---
    for side, x0 in (("L", 5), ("R", 48)):
        x1 = x0 + 10
        c.stroke_rect(x0, 18, x1, 44, nv[0])
        c.fill_rect(x0 + 1, 19, x1 - 1, 40, wh[5])
        if side == "L":
            c.vline(x0 + 1, 19, 40, wh[6])
            c.vline(x1 - 1, 19, 40, cw[2])
        else:
            c.vline(x0 + 1, 19, 40, cw[4])
            c.vline(x1 - 1, 19, 40, cw[1])

        # Clean blue & aqua racing stripes on tower
        c.fill_rect(x0 + 1, 20, x1 - 1, 22, bl[3])
        c.hline(x0 + 1, x1 - 1, 20, bl[4])
        c.hline(x0 + 1, x1 - 1, 23, tl[4])
        c.fill_rect(x0 + 1, 36, x1 - 1, 38, bl[3])

        # Dark rubber bumper skirt & base foot (y=41..44)
        c.fill_rect(x0 + 1, 41, x1 - 1, 43, ku[1])
        c.hline(x0 + 1, x1 - 1, 41, st[3])

    # Self-serve course selector terminal mounted on left pillar (x=7..13, y=25..34)
    c.stroke_rect(7, 25, 13, 34, ku[0])
    c.fill_rect(8, 26, 12, 33, yw[4])
    c.hline(8, 12, 26, yw[5])
    c.fill_rect(9, 27, 11, 29, gl[5])  # touchscreen
    c.set(9, 31, rd[4])  # course button 1
    c.set(11, 31, gr[4])  # course button 2
    c.hline(9, 11, 32, ku[1])  # coin/receipt slot

    # --- Twin Vertical Spinning Nylon Brush Rollers inside arch (x=16..22 and x=41..47, y=22..41) ---
    # Center walkthrough gap x=23..40 (18px wide!) remains completely open and clear!
    for rx0 in (16, 41):
        # Upper & lower steel spindle arms
        c.hline(rx0 + 2, rx0 + 4, 21, st[4])
        c.hline(rx0 + 2, rx0 + 4, 41, st[3])
        for ry in range(22, 41):
            tuft = (ry % 3 == 0)
            # Cylindrical shading across 7px width + feathered bristle edges
            if tuft:
                c.set(rx0, ry, bl[2])
                c.set(rx0 + 6, ry, nv[1])
            c.set(rx0 + 1, ry, gl[5] if tuft else bl[4])
            c.set(rx0 + 2, ry, bl[5] if tuft else gl[4])
            c.set(rx0 + 3, ry, bl[4] if tuft else bl[3])
            c.set(rx0 + 4, ry, bl[3] if tuft else tl[3])
            c.set(rx0 + 5, ry, bl[2] if tuft else bl[1])

    c.save("jp-j14-carwash-arch-jp")


# ==============================================================================
# 6. jp-j14-bikeshare-dock (4x2 = 64x32, Class B)
#    Modern Tokyo-style street bike-share charging dock lined with three
#    compact red electric-assist city bicycles and solar kiosk.
# ==============================================================================
def _draw_red_ebike(c: Canvas, x0: int) -> None:
    """Compact Tokyo red electric-assist bikeshare bicycle docked in 3/4 view (width ~13px, y=5..28)."""
    rd, mp, st, cw = P["red"], P["maple"], P["steel"], P["coolwhite"]
    ku, wh, yw, gr = P["kuro"], P["white"], P["yellow"], P["green"]

    # Silver wheel-docking charging post at rear/front wheel (x0+2..x0+5, y=17..26)
    c.stroke_rect(x0 + 1, 17, x0 + 4, 26, st[1])
    c.fill_rect(x0 + 2, 18, x0 + 3, 25, st[4])
    c.set(x0 + 2, 18, gr[4])  # glowing green "available" LED on dock lock

    # Rear compact 20" wheel (up-right for 3/4 diagonal park: x0+7..x0+11, y=15..23)
    c.fill_rect(x0 + 8, 16, x0 + 11, 22, ku[1])
    c.stroke_rect(x0 + 8, 16, x0 + 11, 22, ku[0])
    c.fill_rect(x0 + 9, 18, x0 + 10, 20, st[4])  # alloy rim
    # Red rear fender & yellow tail reflector
    c.hline(x0 + 8, x0 + 11, 15, rd[4])
    c.set(x0 + 11, 16, yw[4])

    # Dark cushioned saddle (x0+7..x0+10, y=10..12) + seatpost
    c.fill_rect(x0 + 7, 10, x0 + 10, 11, ku[1])
    c.hline(x0 + 7, x0 + 9, 10, ku[3])
    c.vline(x0 + 8, 12, 15, st[4])

    # Black Li-ion battery pack behind seat tube (x0+7..x0+8, y=13..17)
    c.fill_rect(x0 + 7, 13, x0 + 8, 17, ku[0])
    c.set(x0 + 7, 14, gr[4])

    # Bright crimson low step-through e-bike frame linking front headtube to rear hub
    c.vline(x0 + 4, 10, 17, rd[4])
    c.set(x0 + 5, 16, rd[4])
    c.set(x0 + 5, 17, rd[3])
    c.set(x0 + 6, 17, rd[4])
    c.set(x0 + 6, 18, rd[3])
    c.set(x0 + 7, 18, rd[3])
    c.set(x0 + 8, 18, rd[2])
    # White frame carrier panel / bike ID badge
    c.set(x0 + 6, 16, wh[6])

    # Handlebars & stem (x0+2..x0+7, y=6..9)
    c.hline(x0 + 1, x0 + 2, 6, ku[1])  # left grip
    c.hline(x0 + 3, x0 + 5, 7, st[5])  # chrome bar
    c.hline(x0 + 6, x0 + 7, 6, ku[1])  # right grip
    c.vline(x0 + 4, 8, 10, st[4])      # stem

    # Front wire utility basket & red number panel (x0+1..x0+6, y=10..15)
    c.stroke_rect(x0 + 1, 10, x0 + 6, 15, ku[1])
    c.hline(x0 + 1, x0 + 6, 10, st[4])  # basket top rim
    c.fill_rect(x0 + 2, 11, x0 + 5, 14, st[2])
    # Red bikeshare sponsorship plate on basket front
    c.fill_rect(x0 + 2, 12, x0 + 5, 14, rd[4])
    c.hline(x0 + 3, x0 + 4, 13, wh[6])

    # Front 20" wheel (foreground lower-left: x0+2..x0+6, y=18..27)
    c.hline(x0 + 3, x0 + 5, 17, rd[4])  # front red fender
    c.stroke_rect(x0 + 2, 18, x0 + 6, 26, ku[0])
    c.fill_rect(x0 + 3, 19, x0 + 5, 25, st[4])
    c.vline(x0 + 4, 20, 24, st[2])
    c.hline(x0 + 3, x0 + 5, 27, ku[0])


def gen_bikeshare_dock() -> None:
    c = Canvas(64, 32)
    rd, mp, bl, nv = P["red"], P["maple"], P["blue"], P["navy"]
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, yw, gr, asph = P["glass"], P["yellow"], P["green"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(5, 27, 61, 30, asph[1])

    # Modular steel docking floor plate (x=3..60, y=23..28)
    c.stroke_rect(3, 23, 60, 28, ku[0])
    c.fill_rect(4, 24, 59, 26, st[2])
    c.hline(4, 57, 24, st[3])
    c.hline(4, 59, 27, st[4])  # front bevel
    # Yellow safety corner reflectors on dock plate
    c.hline(4, 7, 27, yw[4])
    c.hline(56, 59, 27, yw[4])

    # --- Left Solar Kiosk Terminal (x=4..14, y=3..27) ---
    # Angled photovoltaic solar panel cap (x=4..14, y=3..8) - 6px 3/4 depth
    c.stroke_rect(4, 3, 14, 8, nv[0])
    c.fill_rect(5, 4, 13, 7, nv[2])
    # Solar cell grid lines
    for sx in (7, 9, 11):
        c.vline(sx, 4, 7, bl[4])
    c.hline(5, 13, 5, bl[3])
    c.hline(5, 13, 8, st[5])  # aluminum solar frame lip

    # Crimson & white kiosk pillar (x=5..13, y=9..27)
    c.stroke_rect(5, 9, 13, 27, ku[0])
    c.fill_rect(6, 10, 12, 14, rd[3])
    c.hline(6, 12, 10, rd[4])
    # White "BIKE" icon pixel mark
    c.set(8, 12, wh[6])
    c.set(10, 12, wh[6])
    c.set(9, 11, wh[6])
    # Lower white body + glowing touchscreen + IC tap pad
    c.fill_rect(6, 15, 12, 26, cw[4])
    c.vline(6, 15, 26, wh[6])
    c.fill_rect(7, 16, 11, 19, gl[5])  # screen
    c.hline(7, 10, 16, gl[6])
    c.fill_rect(8, 21, 10, 22, ku[1])  # Felica/IC card reader
    c.set(9, 21, gr[4])

    # Three docked red electric-assist bicycles
    _draw_red_ebike(c, 17)
    _draw_red_ebike(c, 32)
    _draw_red_ebike(c, 47)

    c.save("jp-j14-bikeshare-dock")


# ==============================================================================
# 7. jp-j14-bike-shop-pump (2x3 = 32x48, Class A)
#    Retro green Japanese neighborhood bicycle-shop outdoor electric air-pump
#    stand with coiled hose and tire-pressure sign.
# ==============================================================================
def gen_bike_shop_pump() -> None:
    c = Canvas(32, 48)
    gr, md, wh, cw = P["green"], P["midori"], P["white"], P["coolwhite"]
    cr, rd, og, yw = P["cream"], P["red"], P["orange"], P["yellow"]
    bl, st, ku, asph = P["blue"], P["steel"], P["kuro"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(7, 42, 28, 46, asph[1])

    # Pole mounting pipe connecting compressor cabinet to overhead sign
    c.vline(13, 15, 19, st[2])
    c.vline(14, 15, 19, st[5])
    c.vline(15, 15, 19, st[1])

    # --- Overhead Tire-Pressure & "FREE AIR" Signboard (x=6..22, y=2..15) ---
    c.stroke_rect(6, 2, 22, 15, bl[1])
    c.hline(7, 21, 3, wh[6])  # slim 1px top highlight on thin metal signboard
    # Red top header banner ("無料 空気入れ")
    c.fill_rect(7, 4, 21, 7, rd[3])
    c.hline(7, 21, 4, rd[4])
    for px in (9, 11, 13, 15, 17, 19):
        c.set(px, 5, wh[6])
        if px in (9, 13, 17, 19):
            c.set(px, 6, wh[5])
    # Cream/white lower sign face with bicycle wheel & pressure icon
    c.fill_rect(7, 8, 21, 14, wh[5])
    # Tiny blue tire circle icon on left (x=8..12, y=9..13)
    c.stroke_rect(8, 9, 12, 13, bl[3])
    c.set(8, 9, wh[5])
    c.set(12, 9, wh[5])
    c.set(8, 13, wh[5])
    c.set(12, 13, wh[5])
    c.set(10, 11, st[4])
    # Pressure bars on right
    c.hline(14, 19, 10, bl[3])
    c.hline(14, 18, 12, rd[3])

    # --- Retro Green Electric Compressor Cabinet (x=5..22, y=18..43) - Class A 6px top ---
    c.stroke_rect(5, 18, 22, 43, md[0])
    # 3/4 Top plane (y=19..23) + 1px front rim (y=24) + under-shadow (y=25)
    c.fill_rect(6, 19, 21, 23, md[4])
    c.hline(6, 19, 19, md[5])
    c.vline(6, 19, 23, gr[4])
    # Top handle & pressure regulator knob
    c.fill_rect(11, 20, 16, 21, st[4])
    c.hline(11, 16, 20, st[6])
    c.fill_rect(18, 20, 19, 22, ku[1])
    c.set(18, 20, rd[4])  # red pressure regulator cap
    # Crisp 1px front edge & eave shadow
    c.hline(6, 21, 24, md[6])
    c.hline(6, 21, 25, md[1])

    # Front cabinet body (y=26..42)
    c.fill_rect(6, 26, 21, 42, md[3])
    c.vline(6, 26, 42, md[4])
    c.vline(21, 26, 42, md[1])

    # Cream instruction plate & pressure gauge (x=8..19, y=27..33)
    c.fill_rect(8, 27, 19, 33, cr[5])
    c.stroke_rect(8, 27, 19, 33, md[1])
    # Round analog pressure dial (x=9..13, y=28..32)
    c.fill_rect(9, 28, 13, 32, wh[6])
    c.stroke_rect(9, 28, 13, 32, st[2])
    c.set(11, 30, rd[3])
    c.set(12, 29, rd[4])
    # Power switch & green pilot lamp on right of panel
    c.set(16, 29, gr[4])
    c.fill_rect(15, 31, 17, 32, rd[3])

    # Retro louvered motor ventilation slots (x=8..19, y=35..40)
    for vy in (35, 37, 39):
        c.hline(8, 19, vy, md[0])
        c.hline(8, 19, vy + 1, md[4])

    # Rubber caster wheels / feet under cabinet (y=44..45)
    c.fill_rect(6, 44, 8, 45, ku[1])
    c.fill_rect(19, 44, 21, 45, ku[1])

    # --- Side Hook & Bright Coiled Orange Air Hose (x=22..28, y=23..40) ---
    c.hline(22, 25, 24, st[4])  # steel hose hanger bracket
    c.vline(25, 23, 25, st[5])
    # Rounded bright coiled polyurethane air-hose loops
    c.hline(24, 27, 25, yw[5])
    for lx in (23, 25, 27):
        c.vline(lx, 26, 34, og[4])
    c.vline(24, 26, 34, og[2])
    c.vline(26, 26, 34, og[2])
    c.vline(28, 27, 33, og[3])
    c.hline(24, 27, 35, og[3])
    # Hanging hose tail & dual-valve Japanese bicycle chuck nozzle
    c.vline(25, 36, 38, og[4])
    c.fill_rect(24, 38, 26, 40, st[5])  # chrome Schrader/Dunlop clip chuck
    c.set(23, 39, ku[1])

    c.save("jp-j14-bike-shop-pump")


# ==============================================================================
# 8. jp-j14-delivery-locker (3x3 = 48x48, Class A)
#    Sleek brushed-steel Japanese apartment entrance multi-compartment delivery
#    locker bank with keypad and parcel slots.
# ==============================================================================
def _draw_steel_door(
    c: Canvas, x1: int, y1: int, x2: int, y2: int, occupied: bool = False
) -> None:
    """Brushed-stainless locker compartment door with number tag, recessed handle & status LED."""
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    rd, gr = P["red"], P["green"]

    c.stroke_rect(x1, y1, x2, y2, st[1])
    c.fill_rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, st[4])
    # Brushed steel top & left sheen + diagonal highlight
    c.hline(x1 + 1, x2 - 2, y1 + 1, st[5])
    c.vline(x1 + 1, y1 + 1, y2 - 2, st[5])
    if x2 - x1 >= 8 and y2 - y1 >= 6:
        c.vline(x1 + 3, y1 + 2, y2 - 2, cw[4])
    # Tiny white compartment number plate top-left
    c.hline(x1 + 2, x1 + 3, y1 + 2, wh[5])
    # Recessed dark vertical handle & LED status dot on right
    hx = x2 - 2
    hy = (y1 + y2) // 2
    c.vline(hx, max(y1 + 2, hy - 1), min(y2 - 2, hy + 1), ku[1])
    c.set(hx - 1, hy, rd[4] if occupied else gr[4])


def gen_delivery_locker() -> None:
    c = Canvas(48, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, og, gr, asph = P["glass"], P["orange"], P["green"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(6, 42, 46, 46, asph[1])

    # Recessed dark steel plinth base (x=5..42, y=42..45)
    c.stroke_rect(5, 42, 42, 45, ku[0])
    c.fill_rect(6, 43, 41, 44, ku[2])
    c.hline(6, 30, 43, st[2])

    # Main brushed-steel locker bank cabinet (x=4..43, y=4..42) - Class A 7px top plane
    c.stroke_rect(4, 4, 43, 42, ku[0])
    # 3/4 Top plane (y=5..9) + 1px front bevel (y=10) + recessed header shadow (y=11)
    c.fill_rect(5, 5, 42, 9, st[4])
    c.hline(5, 38, 5, cw[4])
    c.hline(5, 32, 6, st[5])
    # Top seam lines matching the 3 locker columns
    c.vline(17, 5, 9, st[3])
    c.vline(30, 5, 9, st[3])
    c.hline(5, 42, 10, st[6])  # crisp 1px front edge
    c.hline(5, 42, 11, st[1])  # 1px eave shadow

    # Cabinet face background frame (y=12..41)
    c.fill_rect(5, 12, 42, 41, st[2])
    # Top brushed fascia strip with subtle "DELIVERY BOX" badge
    c.fill_rect(5, 12, 42, 14, st[3])
    c.fill_rect(19, 12, 28, 13, ku[1])
    for px in (20, 22, 24, 26, 27):
        c.set(px, 12, cw[5])

    # --- Column 1 (x=6..16): 4 stacked medium parcel compartments ---
    _draw_steel_door(c, 6, 15, 16, 20, occupied=True)
    _draw_steel_door(c, 6, 21, 16, 27, occupied=False)
    _draw_steel_door(c, 6, 28, 16, 34, occupied=True)
    _draw_steel_door(c, 6, 35, 16, 40, occupied=False)

    # --- Column 2 (x=18..29): Small upper box + Digital Control Console + Lower medium box ---
    _draw_steel_door(c, 18, 15, 29, 19, occupied=False)

    # Central dark-glass keypad & touchscreen control unit (x=18..29, y=20..31)
    c.stroke_rect(18, 20, 29, 31, ku[0])
    c.fill_rect(19, 21, 28, 30, ku[1])
    # Glowing cyan LCD touchscreen (x=20..27, y=21..25)
    c.fill_rect(20, 21, 27, 25, gl[4])
    c.hline(20, 26, 21, gl[6])
    c.hline(21, 25, 23, wh[6])
    # Metallic 3x3 numeric keypad (x=20..23, y=27..29)
    c.fill_rect(20, 27, 23, 29, st[5])
    c.set(21, 28, st[2])
    c.set(23, 28, st[2])
    # IC apartment key reader & receipt slot (x=25..27, y=27..29)
    c.fill_rect(25, 27, 27, 28, ku[0])
    c.set(26, 27, og[4])  # glowing IC tap LED
    c.hline(25, 27, 29, wh[5])  # receipt slot

    _draw_steel_door(c, 18, 32, 29, 40, occupied=True)

    # --- Column 3 (x=31..41): Upper medium box + Tall large-parcel/suitcase locker ---
    _draw_steel_door(c, 31, 15, 41, 23, occupied=False)
    _draw_steel_door(c, 31, 24, 41, 40, occupied=True)

    c.save("jp-j14-delivery-locker")


# ==============================================================================
# 9. jp-j14-water-disp-sup (3x3 = 48x48, Class A)
#    Clean sky-blue and white Japanese supermarket entrance filtered
#    drinking-water refill station with reusable jug shelf.
# ==============================================================================
def _draw_reusable_jug(c: Canvas, x: int, y: int) -> None:
    """Clean 4L sky-blue reusable PET water bottle (5x7px)."""
    bl, nv, gl, wh = P["blue"], P["navy"], P["glass"], P["white"]
    c.hline(x + 1, x + 3, y, bl[4])      # screw cap & carry handle
    c.set(x + 2, y, bl[5])
    c.stroke_rect(x, y + 1, x + 4, y + 6, bl[2])
    c.fill_rect(x + 1, y + 2, x + 3, y + 5, gl[5])
    c.vline(x + 1, y + 2, y + 5, gl[6])
    c.hline(x + 1, x + 3, y + 4, wh[6])  # clean white pure-water label


def gen_water_disp_sup() -> None:
    c = Canvas(48, 48)
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    og, gr, yw, asph = P["orange"], P["green"], P["yellow"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(6, 42, 45, 46, asph[1])

    # --- Left/Main Filtered Water Refill Dispenser (x=5..30, y=4..44) - Class A 7px top ---
    c.stroke_rect(5, 4, 30, 44, nv[1])
    # 3/4 Top plane (y=5..9) + 1px front edge (y=10) + shadow (y=11)
    c.fill_rect(6, 5, 29, 9, bl[4])
    c.hline(6, 26, 5, bl[5])
    c.fill_rect(9, 6, 26, 8, cw[5])  # clean white top inset panel
    c.hline(6, 29, 10, wh[6])
    c.hline(6, 29, 11, bl[2])

    # Backlit aqua-blue marquee header ("PURE WATER / おいしい水", y=12..17)
    c.fill_rect(6, 12, 29, 17, gl[4])
    c.hline(6, 29, 12, gl[6])
    c.hline(6, 29, 17, bl[3])
    # Water droplet emblem on left (x=8..11, y=13..16)
    c.set(9, 13, wh[6])
    c.hline(8, 10, 14, wh[6])
    c.hline(8, 10, 15, gl[6])
    c.set(9, 16, bl[4])
    # Crisp white lettering bars on marquee
    for px in (13, 14, 16, 18, 19, 21, 23, 24, 26):
        c.set(px, 14, wh[6])
        if px % 2 == 1:
            c.set(px, 15, wh[5])

    # Main sterile white body (y=18..37)
    c.fill_rect(6, 18, 29, 37, wh[5])
    c.vline(6, 18, 37, wh[6])
    c.vline(29, 18, 37, cw[3])

    # Clear acrylic sanitized filling chamber (x=8..20, y=20..35)
    c.stroke_rect(8, 20, 20, 35, bl[3])
    c.fill_rect(9, 21, 19, 32, gl[6])  # bright UV/LED lit chamber interior
    c.vline(9, 21, 32, wh[6])
    # Stainless overhead water-fill nozzle + sparkling water stream
    c.fill_rect(13, 21, 15, 23, st[4])
    c.set(14, 24, gl[4])
    c.set(14, 25, wh[6])
    # Reusable 4L bottle sitting on stainless drain grate inside chamber
    _draw_reusable_jug(c, 12, 26)
    c.fill_rect(9, 33, 19, 34, st[3])  # stainless drip grate
    c.hline(9, 19, 33, st[5])

    # Right control panel strip (x=22..28, y=20..35)
    c.fill_rect(22, 20, 28, 35, cw[4])
    c.stroke_rect(22, 20, 28, 35, cw[2])
    # Member magnetic/IC card reader
    c.fill_rect(23, 21, 27, 23, bl[3])
    c.set(24, 22, gr[4])
    # Digital liter LED & coin slot
    c.fill_rect(23, 25, 27, 26, ku[1])
    c.set(25, 25, yw[5])
    # Big start (aqua) & stop (orange) buttons
    c.fill_rect(23, 28, 25, 30, tl[4])
    c.set(23, 28, tl[5])
    c.fill_rect(26, 28, 27, 30, og[4])
    # Coin return cup
    c.fill_rect(24, 32, 26, 33, st[2])

    # Sky-blue wave graphic lower skirt (y=38..43)
    c.fill_rect(6, 38, 29, 42, bl[4])
    c.hline(6, 14, 38, gl[5])
    c.hline(15, 22, 39, gl[5])
    c.hline(23, 29, 38, gl[5])
    c.hline(6, 29, 43, st[2])
    # Leveling feet
    c.hline(7, 9, 45, ku[1])
    c.hline(26, 28, 45, ku[1])

    # --- Right Side Companion Reusable Bottle Rack (x=31..43, y=14..44) ---
    c.stroke_rect(31, 14, 43, 44, cw[0])
    # 3/4 Rack top shelf (y=15..18) + POP strip (y=19)
    c.fill_rect(32, 15, 42, 17, cw[5])
    c.hline(32, 42, 18, wh[6])
    c.hline(32, 42, 19, bl[4])
    # Rack interior back & two bottle shelves
    c.fill_rect(32, 20, 42, 43, cw[3])
    c.vline(32, 20, 43, wh[5])

    # Upper shelf empty bottles for sale (y=21..27) + shelf bar (y=28..29)
    _draw_reusable_jug(c, 32, 21)
    _draw_reusable_jug(c, 38, 21)
    c.hline(32, 42, 28, wh[6])
    c.hline(32, 42, 29, bl[3])  # price strip
    c.set(35, 29, yw[5])
    c.set(40, 29, yw[5])

    # Lower shelf empty bottles (y=32..38) + bottom shelf (y=39..43)
    _draw_reusable_jug(c, 32, 32)
    _draw_reusable_jug(c, 38, 32)
    c.hline(32, 42, 39, wh[6])
    c.fill_rect(32, 40, 42, 43, bl[3])

    c.save("jp-j14-water-disp-sup")


# ==============================================================================
# 10. jp-j14-photo-booth-id (3x3 = 48x48, Class A)
#     Iconic Japanese street-side automated ID-photo booth with pastel-blue
#     privacy curtain, glowing lightbox header and stool inside. NO people.
# ==============================================================================
def gen_photo_booth_id() -> None:
    c = Canvas(48, 48)
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    yw, og, gr, asph = P["yellow"], P["orange"], P["green"], P["asphalt"]

    # Ground shadow
    c.ground_shadow(8, 43, 45, 46, asph[1])

    # Main street ID-photo booth body (x=6..41, y=3..45) - Class A 7px deep roof
    c.stroke_rect(6, 3, 41, 45, nv[0])

    # 3/4 Flat Roof Box (y=4..9) + 1px bright front rim (y=10) + eave shadow (y=11)
    c.fill_rect(7, 4, 40, 9, cw[4])
    c.hline(7, 36, 4, wh[6])
    c.vline(7, 4, 9, wh[6])
    # Rooftop ventilation & flash power unit (x=14..28, y=5..8)
    c.stroke_rect(14, 5, 28, 8, st[2])
    c.fill_rect(15, 6, 27, 7, st[4])
    for vx in (17, 20, 23, 25):
        c.set(vx, 6, st[1])
    c.hline(7, 40, 10, wh[6])
    c.hline(7, 40, 11, bl[2])

    # Glowing Lightbox Header ("ID PHOTO / 証明写真", y=12..17)
    c.fill_rect(7, 12, 40, 17, bl[3])
    c.fill_rect(8, 13, 39, 16, wh[6])
    c.hline(8, 39, 13, gl[6])
    # Camera aperture icon on left of lightbox (x=9..13, y=13..16)
    c.fill_rect(9, 14, 13, 16, bl[3])
    c.set(11, 13, bl[3])
    c.set(11, 15, yw[5])  # lens flash glint
    # Clean blue & orange Japanese header typography bars (zero faces!)
    for px in (16, 17, 19, 20, 22, 24, 25, 27, 29, 30):
        c.set(px, 14, bl[3])
        c.set(px, 15, bl[2] if px < 26 else og[4])
    # "3 MIN" orange badge on right of header
    c.fill_rect(33, 14, 38, 15, og[4])
    c.set(34, 14, wh[6])
    c.set(36, 14, wh[6])

    # --- Left Open Doorway Bay with Pastel-Blue Curtain & Stool Inside (x=8..23, y=19..42) ---
    c.stroke_rect(8, 19, 23, 42, st[2])
    # Brightly illuminated studio interior backdrop & camera wall (right inside wall)
    c.fill_rect(9, 20, 22, 37, cw[5])
    c.fill_rect(18, 21, 22, 31, gl[6])  # glowing softbox flash panel inside right
    c.fill_rect(20, 24, 21, 26, ku[1])  # interior camera lens aperture
    c.set(20, 24, gl[5])
    # Dark non-slip booth floor inside (y=38..42)
    c.fill_rect(9, 38, 22, 42, asph[2])
    c.hline(9, 22, 38, asph[3])

    # Unmanned round swivel stool inside booth (x=15..20, y=33..41)
    # 3/4 round padded navy seat cushion
    c.fill_rect(15, 33, 20, 35, nv[2])
    c.hline(16, 19, 33, bl[3])
    c.hline(15, 20, 35, nv[0])
    # Chrome central pedestal & base ring
    c.vline(17, 36, 40, st[5])
    c.vline(18, 36, 40, st[3])
    c.hline(15, 20, 41, st[4])

    # Overhead chrome curtain rod (y=20)
    c.hline(9, 22, 20, st[5])

    # Pastel-blue pleated privacy curtain drawn partway on left (x=9..15, y=21..39)
    for cx in range(9, 16):
        pleat = (cx - 9) % 2
        col = gl[5] if pleat == 0 else bl[4]
        top_hi = gl[6] if pleat == 0 else gl[5]
        bot_sh = bl[3] if pleat == 0 else bl[2]
        c.set(cx, 21, top_hi)
        c.vline(cx, 22, 37, col)
        c.set(cx, 38, bot_sh)
        if pleat == 0:
            c.set(cx, 39, bl[3])
    # Curtain tie-back band at y=30
    c.hline(9, 15, 30, bl[5])
    c.hline(9, 15, 31, bl[2])

    # --- Right Exterior Machine Wall (x=24..40, y=18..42) ---
    c.fill_rect(24, 18, 40, 42, wh[5])
    c.vline(24, 18, 42, wh[6])
    c.vline(40, 18, 42, cw[3])
    # Sky-blue vertical accent stripe on right edge
    c.fill_rect(38, 18, 39, 42, bl[4])

    # ID Card Document Size-Guide Placard (x=26..36, y=20..29) - pure geometric layout cards, NO faces!
    c.stroke_rect(26, 20, 36, 29, bl[3])
    c.fill_rect(27, 21, 35, 28, wh[6])
    c.hline(27, 35, 21, bl[4])
    # Geometric 2x2 ID document measurement boxes (teal & blue)
    c.fill_rect(28, 23, 30, 25, gl[4])
    c.fill_rect(32, 23, 34, 25, tl[4])
    c.hline(28, 30, 27, bl[3])
    c.hline(32, 34, 27, og[4])

    # Exterior Photo Print Dispenser & Status Slot (x=26..36, y=32..39)
    c.stroke_rect(26, 32, 36, 39, st[2])
    c.fill_rect(27, 33, 35, 38, cw[4])
    # Green "VACANT / 空室" lamp + voice speaker grille
    c.fill_rect(28, 34, 30, 35, gr[4])
    c.set(32, 34, st[2])
    c.set(34, 34, st[2])
    # Dark photo print output chute
    c.fill_rect(28, 36, 34, 38, ku[1])
    c.hline(29, 32, 37, wh[6])  # freshly cut white photo paper edge border

    # Base threshold & yellow-black step safety strip (y=43..44)
    c.fill_rect(7, 43, 40, 44, st[2])
    for sx in range(8, 24):
        c.set(sx, 43, yw[4] if (sx % 2 == 0) else ku[1])

    c.save("jp-j14-photo-booth-id")


# ==============================================================================
# QA 4x Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-gas-pump-jp-red", 3, 3, "A"),
    ("jp-j14-gas-price-board", 2, 4, "A"),
    ("jp-j14-gas-towel-rack", 3, 2, "B"),
    ("jp-j14-gas-oil-display", 3, 2, "B"),
    ("jp-j14-carwash-arch-jp", 4, 3, "A"),
    ("jp-j14-bikeshare-dock", 4, 2, "B"),
    ("jp-j14-bike-shop-pump", 2, 3, "A"),
    ("jp-j14-delivery-locker", 3, 3, "A"),
    ("jp-j14-water-disp-sup", 3, 3, "A"),
    ("jp-j14-photo-booth-id", 3, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Infra - Batch j14_b09 Gas Station, Carwash, Bikeshare & Kiosks (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (280 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_gas_pump_jp_red()
    gen_gas_price_board()
    gen_gas_towel_rack()
    gen_gas_oil_display()
    gen_carwash_arch_jp()
    gen_bikeshare_dock()
    gen_bike_shop_pump()
    gen_delivery_locker()
    gen_water_disp_sup()
    gen_photo_booth_id()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
