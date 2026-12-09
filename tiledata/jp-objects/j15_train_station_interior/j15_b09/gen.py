#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J15 Train Station Interior — Batch j15_b09
(차량기지·보선장비·레트로 전철 소품 10종)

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

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j15-train-front-loc (4x3 = 64x48, Class A)
# Charming classic Japanese rural single-car cream-and-blue diesel railcar
# front nose with round headlight, destination rollsign and front coupler.
# ---------------------------------------------------------------------------
def gen_train_front_loc() -> None:
    c = Canvas(64, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    cream = P["cream"]
    blue = P["blue"]
    navy = P["navy"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    white = P["white"]
    wood = P["wood"]
    pave = P["pavement"]
    stone = P["stone"]

    # Depot track bed & ballast base under the front bogie (x=8..56, y=42..46)
    c.fill_rect(10, 44, 55, 46, pave[0])
    c.fill_rect(8, 43, 55, 45, stone[1])
    for gx in range(9, 55, 3):
        c.set(gx, 44, stone[3])
        c.set(gx + 1, 45, ibushi[2])
    # Wooden cross-sleeper under front wheels
    c.fill_rect(11, 43, 52, 44, wood[1])
    c.hline(12, 51, 43, wood[2])
    # Twin steel rail heads peeking under wheel flanges
    for rx in (16, 45):
        c.fill_rect(rx, 43, rx + 2, 46, steel[3])
        c.vline(rx + 1, 43, 46, steel[6])

    # Drop shadow to bottom-right of railcar body
    c.ground_shadow(11, 45, 57, 46, pave[0])
    c.ground_shadow(55, 16, 56, 45, pave[0])

    # Main vertical orthographic railcar body (x=9..54, y=2..40) - NO trapezoid!
    # 1) Class A 3/4 Rounded Roof Top Plane (y=2..12, 11px deep)
    c.hline(13, 50, 2, steel[2])
    c.hline(11, 52, 3, steel[4])
    c.hline(10, 53, 4, steel[5])
    c.fill_rect(10, 5, 53, 11, steel[4])
    c.fill_rect(11, 4, 38, 7, steel[5])
    c.hline(12, 34, 4, steel[6])
    # Subtle roof tar/rib lines
    c.hline(11, 52, 8, ibushi[4])
    c.hline(10, 53, 11, steel[3])
    # Roof left/right curb outlines
    c.vline(9, 5, 12, steel[1])
    c.vline(54, 5, 12, steel[1])
    c.set(10, 3, steel[1])
    c.set(53, 3, steel[1])
    c.set(9, 4, steel[2])
    c.set(54, 4, steel[2])

    # Classic JNR rooftop garland ventilator pods (left & right on 3/4 roof)
    for vx in (15, 42):
        c.fill_rect(vx, 4, vx + 6, 7, steel[2])
        c.fill_rect(vx + 1, 4, vx + 5, 5, steel[6])
        c.hline(vx + 1, vx + 5, 6, steel[4])
        c.set(vx + 2, 7, kuro[1])
        c.set(vx + 4, 7, kuro[1])

    # Exhaust pipe stub on roof rear-right
    c.fill_rect(35, 3, 37, 5, kuro[2])
    c.set(35, 3, steel[4])

    # 2) Upper Cream Body & Brow Fascia (y=12..29)
    c.fill_rect(10, 12, 53, 29, cream[5])
    c.fill_rect(48, 12, 53, 29, cream[3])  # right side cylindrical corner shading
    c.fill_rect(10, 12, 13, 29, cream[6])  # top-left warm highlight
    c.hline(10, 48, 12, cream[6])          # crisp 1px front roof-brow highlight
    c.vline(9, 12, 39, cream[0])           # crisp non-black body outline left
    c.vline(54, 12, 39, navy[0])           # crisp non-black body outline right

    # Iconic Central Round Roof-Brow Headlight Pod (x=28..35, y=8..15)
    c.fill_rect(28, 8, 35, 11, steel[3])
    c.hline(29, 34, 8, steel[5])
    # Round silver bezel + glowing warm bulb
    c.fill_rect(28, 10, 35, 15, kuro[1])
    c.fill_rect(29, 10, 34, 15, steel[5])
    c.fill_rect(29, 11, 34, 14, yellow[4])
    c.fill_rect(30, 11, 33, 14, yellow[5])
    c.fill_rect(30, 11, 31, 12, white[6])
    c.set(33, 14, orange[4])

    # Destination Rollsign Box (left of headlight: x=13..25, y=13..16)
    c.stroke_rect(13, 13, 25, 16, kuro[1])
    c.fill_rect(14, 14, 24, 15, white[6])
    # Tiny crisp pixel kanji-like route text ("ワンマン / 谷")
    c.set(15, 14, blue[2])
    c.set(16, 15, blue[2])
    c.set(18, 14, kuro[1])
    c.set(19, 14, kuro[1])
    c.set(18, 15, kuro[1])
    c.set(21, 14, kuro[1])
    c.set(22, 15, kuro[1])
    c.set(23, 14, red[3])

    # Service Type Rollsign & Horn (right of headlight: x=38..49, y=13..16)
    c.stroke_rect(38, 13, 46, 16, kuro[1])
    c.fill_rect(39, 14, 45, 15, orange[4])
    c.hline(40, 44, 14, white[6])
    c.set(41, 15, red[2])
    c.set(43, 15, red[2])
    # Small pneumatic tyfon horn grille at x=48..50
    c.fill_rect(48, 14, 50, 15, kuro[2])
    c.set(48, 14, steel[4])

    # 3) Classic KiHa Twin Panoramic Front Cab Windows with H-Rubber Gasket (y=18..26)
    for wx1, wx2 in ((12, 29), (34, 51)):
        c.stroke_rect(wx1, 18, wx2, 26, kuro[1])
        c.fill_rect(wx1 + 1, 19, wx2 - 1, 25, glass[1])
        # Cab back bulkhead depth (NO driver/people!)
        c.fill_rect(wx1 + 2, 20, wx2 - 2, 22, glass[2])
        c.hline(wx1 + 2, wx2 - 2, 24, kuro[2])  # unmanned dashboard top
        # Crisp diagonal sky reflection streaks
        for d in range(5):
            c.set(wx1 + 2 + d, 23 - d, glass[5])
            c.set(wx1 + 3 + d, 23 - d, glass[6])
            if wx1 + 7 + d < wx2 - 1:
                c.set(wx1 + 7 + d, 24 - d, glass[4])
        # Windshield wiper blade resting along bottom edge
        c.hline(wx1 + 3, wx1 + 9, 25, kuro[0])
        c.set(wx1 + 6, 26, steel[4])

    # Central cream mullion pillar with silver tablet-catcher/handrail detail
    c.vline(31, 18, 26, cream[4])
    c.vline(32, 18, 26, cream[3])

    # Exterior side rear-view mirrors jutting out cleanly at x=6..8 and x=55..57
    c.hline(7, 9, 20, kuro[1])
    c.fill_rect(6, 20, 7, 24, kuro[1])
    c.vline(6, 21, 23, steel[5])
    c.hline(54, 56, 20, kuro[1])
    c.fill_rect(56, 20, 57, 24, kuro[0])
    c.vline(56, 21, 23, steel[3])

    # 4) Classic Rural Blue Lower Apron & Cream Pinstripe (y=29..38)
    c.hline(10, 53, 29, blue[5])
    c.hline(10, 53, 30, cream[6])  # classic JNR pinstripe
    c.fill_rect(10, 31, 53, 38, blue[3])
    c.fill_rect(10, 31, 15, 38, blue[4])  # left lit curve
    c.fill_rect(48, 31, 53, 38, blue[1])  # right shaded curve
    c.hline(10, 53, 38, navy[1])

    # Front Stainless Grab Handrails under windows
    c.hline(14, 26, 28, steel[5])
    c.hline(37, 49, 28, steel[4])

    # Center Railcar Number Plaque ("キハ40" pixel badge at x=27..36, y=31..33)
    c.fill_rect(27, 31, 36, 33, blue[1])
    for px in (28, 30, 32, 34, 35):
        c.set(px, 32, cream[6])

    # Twin Round Tail Lights & Tie-horn grilles (left x=13..18, right x=45..50)
    for lx in (13, 47):
        c.fill_rect(lx, 32, lx + 3, 35, steel[5])
        c.fill_rect(lx + 1, 33, lx + 2, 34, red[4])
        c.set(lx + 1, 33, red[5])
    # Amber passing indicator dots beside tail lamps
    c.fill_rect(18, 33, 19, 34, orange[4])
    c.fill_rect(44, 33, 45, 34, orange[4])

    # Jumper cable sockets on lower apron
    c.fill_rect(21, 36, 23, 38, kuro[1])
    c.set(22, 36, steel[4])
    c.fill_rect(40, 36, 42, 38, kuro[1])
    c.set(41, 36, steel[4])

    # 5) Underframe Cowcatcher Skirt, Heavy Front Coupler & Bogie Wheels (y=39..45)
    c.fill_rect(12, 39, 51, 41, kuro[2])
    c.hline(12, 51, 39, kuro[1])
    # Slotted tubular snowplow / skirt bars left & right
    for sx in range(13, 25, 3):
        c.vline(sx, 40, 42, kuro[3])
        c.vline(sx + 1, 40, 42, kuro[1])
    for sx in range(39, 50, 3):
        c.vline(sx, 40, 42, kuro[2])
        c.vline(sx + 1, 40, 42, kuro[0])

    # Bogie dark steel wheels aligned with rails at x=15..19 and x=44..48
    for wx in (15, 44):
        c.fill_rect(wx, 40, wx + 4, 44, kuro[1])
        c.vline(wx + 1, 41, 44, steel[4])
        c.vline(wx + 2, 41, 44, steel[2])

    # Prominent Center Automatic Knuckle Coupler & Air Brake Hoses (x=26..37, y=38..44)
    c.fill_rect(27, 38, 36, 42, kuro[1])
    c.fill_rect(28, 39, 35, 43, kuro[3])
    c.fill_rect(29, 39, 33, 41, steel[4])
    c.set(30, 39, steel[6])
    c.fill_rect(30, 42, 33, 44, kuro[2])
    # Hanging brake air hoses with red/yellow angle cocks
    c.vline(25, 39, 43, kuro[0])
    c.set(25, 40, red[4])
    c.vline(38, 39, 43, kuro[0])
    c.set(38, 40, yellow[4])

    c.save("jp-j15-train-front-loc")


# ---------------------------------------------------------------------------
# 2. jp-j15-train-front-mod (4x3 = 64x48, Class A)
# Modern Japanese silver-stainless commuter train front face with vibrant
# green stripe, LED destination board and wide panoramic windshield.
# ---------------------------------------------------------------------------
def gen_train_front_mod() -> None:
    c = Canvas(64, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    green = P["green"]
    glass = P["glass"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    pave = P["pavement"]
    stone = P["stone"]
    wood = P["wood"]

    # Short modern concrete slab-track base beneath nose (x=9..55, y=43..46)
    c.fill_rect(10, 44, 56, 46, pave[0])
    c.fill_rect(9, 43, 54, 45, stone[2])
    c.hline(10, 53, 43, stone[3])
    c.fill_rect(12, 43, 51, 44, wood[1])
    for rx in (16, 45):
        c.fill_rect(rx, 43, rx + 2, 46, steel[3])
        c.vline(rx + 1, 43, 46, steel[6])

    c.ground_shadow(55, 16, 56, 45, pave[0])

    # 1) Class A 3/4 Ribbed Brushed-Stainless Roof Top Plane (y=2..11, 10px deep)
    c.hline(13, 50, 2, steel[2])
    c.hline(11, 52, 3, steel[5])
    c.fill_rect(10, 4, 53, 11, steel[4])
    # Longitudinal stainless roof beading ribs
    for ry in (5, 7, 9):
        c.hline(11, 52, ry, steel[6] if ry == 5 else steel[5])
        c.hline(11, 52, ry + 1, steel[3])
    c.vline(9, 4, 11, steel[1])
    c.vline(54, 4, 11, steel[1])

    # Modern rooftop FRP HVAC / train-radio antenna pod (x=23..40, y=3..8)
    c.fill_rect(23, 3, 40, 8, cw[3])
    c.stroke_rect(23, 3, 40, 8, steel[2])
    c.fill_rect(24, 4, 39, 6, cw[5])
    # Fan grilles on HVAC pod top
    for gx in (26, 34):
        c.fill_rect(gx, 4, gx + 3, 6, steel[2])
        c.set(gx + 1, 5, steel[4])
    # Dual L-type train radio antennas at roof front corners
    c.vline(15, 2, 5, cw[5])
    c.set(16, 5, steel[2])
    c.vline(48, 2, 5, cw[4])

    # 2) Modern FRP White/Silver Front Mask & Upper LED Header (y=11..17)
    # Crisp vertical sides x=9..54 (strictly orthographic, zero trapezoid!)
    c.vline(9, 11, 39, steel[1])
    c.vline(54, 11, 39, kuro[1])
    c.hline(10, 53, 11, cw[5])  # crisp 1px front brow edge

    # Side FRP cheeks in crisp coolwhite/silver
    c.fill_rect(10, 12, 13, 28, cw[5])
    c.fill_rect(50, 12, 53, 28, cw[3])

    # Recessed Black-Glass LED Destination Display & Upper HID Headlights (x=13..50, y=12..17)
    c.fill_rect(13, 12, 50, 17, kuro[0])
    c.hline(13, 50, 12, kuro[2])
    # Left LED train code ("1428G" amber)
    c.hline(15, 19, 14, orange[4])
    c.set(16, 15, orange[5])
    c.set(18, 15, orange[4])
    # Green line square badge ("JY")
    c.fill_rect(22, 13, 25, 16, green[3])
    c.fill_rect(23, 14, 24, 15, white[6])
    # Full-color LED destination board ("東京 / 山手線" crisp glowing pixels)
    c.fill_rect(27, 13, 42, 16, kuro[1])
    for px in (28, 29, 31, 32, 34, 36, 37, 39, 41):
        c.set(px, 14, white[6])
    for px in (28, 30, 32, 35, 37, 40, 41):
        c.set(px, 15, green[5] if px > 36 else orange[5])
    # Upper twin bright white LED headlights at x=44..48
    c.fill_rect(44, 13, 48, 16, cw[4])
    c.fill_rect(45, 14, 47, 15, white[6])

    # 3) Wide Seamless Panoramic Tinted Windshield (x=12..51, y=18..28, 11px tall)
    c.stroke_rect(12, 18, 51, 28, kuro[0])
    c.fill_rect(13, 19, 50, 27, glass[0])
    c.fill_rect(14, 19, 49, 23, glass[1])
    # Subtle emergency front egress door seam on left side of cab glass
    c.vline(21, 19, 27, glass[2])
    # Unmanned modern cab dashboard hood & glowing ATC monitor dot inside
    c.fill_rect(15, 25, 48, 27, kuro[1])
    c.hline(34, 46, 24, kuro[2])
    c.set(38, 25, green[4])
    c.set(41, 25, glass[5])
    # Sweeping wide panoramic sky reflections
    for d in range(7):
        c.set(15 + d, 25 - d, glass[5])
        c.set(16 + d, 25 - d, glass[6])
        c.set(27 + d, 25 - d, glass[4])
        c.set(28 + d, 25 - d, glass[5])
        if 40 + d <= 48:
            c.set(40 + d, 25 - d, glass[3])
    # Twin black pantograph-style windshield wipers
    c.hline(16, 25, 27, kuro[0])
    c.hline(33, 43, 27, kuro[0])
    c.set(20, 28, steel[4])
    c.set(38, 28, steel[4])

    # 4) Vibrant Yamanote Green Commuter Band & Brushed Silver Lower Face (y=29..38)
    c.fill_rect(10, 29, 53, 33, green[3])
    c.hline(10, 50, 29, green[5])         # crisp top highlight
    c.fill_rect(10, 30, 38, 31, green[4])  # vivid vibrant green tone
    c.fill_rect(49, 29, 53, 33, green[2])  # right side shade
    # Crisp white JR mark on left & car/series code on right
    c.hline(13, 16, 31, white[6])
    c.set(14, 30, white[6])
    c.fill_rect(45, 30, 48, 32, green[1])
    c.set(46, 31, white[6])
    c.set(47, 31, yellow[5])

    # Brushed stainless silver lower body apron (y=34..38)
    c.fill_rect(10, 34, 53, 38, steel[5])
    c.hline(10, 50, 34, cw[5])
    c.hline(10, 53, 36, steel[4])
    c.fill_rect(49, 34, 53, 38, steel[3])
    c.hline(10, 53, 38, steel[2])

    # Sleek modern recessed LED Headlight + Ruby Tail-light clusters
    # Left cluster (x=12..19, y=35..37)
    c.fill_rect(12, 35, 19, 37, kuro[1])
    c.fill_rect(13, 35, 15, 36, white[6])
    c.fill_rect(17, 35, 18, 36, red[4])
    # Right cluster (x=44..51, y=35..37)
    c.fill_rect(44, 35, 51, 37, kuro[1])
    c.fill_rect(48, 35, 50, 36, white[6])
    c.fill_rect(45, 35, 46, 36, red[4])

    # 5) Aerodynamic V-Skirt Guard (Haizara) & Electric Shibata Tightlock Coupler (y=39..45)
    # Left & right angled silver protective skirt wings
    c.fill_rect(11, 39, 24, 43, steel[4])
    c.hline(11, 24, 39, steel[5])
    c.hline(13, 24, 43, steel[2])
    c.vline(11, 39, 42, steel[2])

    c.fill_rect(39, 39, 52, 43, steel[3])
    c.hline(39, 51, 39, steel[4])
    c.hline(39, 50, 43, steel[1])
    c.vline(52, 39, 42, kuro[1])

    # Dark skirt recess + bogie wheels
    c.fill_rect(25, 39, 38, 43, kuro[1])
    for wx in (15, 44):
        c.fill_rect(wx, 43, wx + 4, 44, kuro[1])
        c.set(wx + 1, 44, steel[4])

    # Modern Shibata tightlock coupler + under-mounted grey electrical contact box
    c.fill_rect(27, 39, 36, 42, steel[3])
    c.fill_rect(29, 39, 34, 41, steel[5])
    c.set(31, 40, kuro[1])
    c.fill_rect(28, 42, 35, 44, steel[2])
    c.hline(29, 34, 43, steel[4])

    c.save("jp-j15-train-front-mod")


# ---------------------------------------------------------------------------
# 3. jp-j15-rail-handcar-mt (4x2 = 64x32, Class B)
# Compact bright yellow Japanese railway track-maintenance flat trolley car
# loaded with spare wooden sleepers and orange toolboxes.
# ---------------------------------------------------------------------------
def gen_rail_handcar_mt() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    stone = P["stone"]
    pave = P["pavement"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    cedar = P["cedar"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    white = P["white"]

    # 1) Trackbed Base (x=2..61, y=24..30) so the rail trolley clearly sits on steel rails
    c.fill_rect(4, 28, 61, 30, pave[0])
    c.fill_rect(3, 25, 60, 29, stone[1])
    # Crushed ballast speckles + wooden cross-sleepers
    for tx in range(5, 59, 6):
        c.fill_rect(tx, 24, tx + 2, 29, wood[1])
        c.vline(tx + 1, 24, 29, wood[2])
        if tx + 4 < 59:
            c.set(tx + 3, 27, ibushi[3])
            c.set(tx + 4, 26, stone[3])
    # Back steel rail (y=24..25) & Front steel rail (y=28..29)
    c.hline(2, 61, 24, steel[4])
    c.hline(2, 61, 25, steel[2])
    c.hline(2, 61, 28, steel[6])
    c.hline(2, 61, 29, steel[3])

    # 2) Underframe Chassis & Flanged Steel Trolley Wheels (y=20..28)
    c.fill_rect(10, 21, 53, 24, kuro[1])
    c.fill_rect(23, 22, 40, 25, kuro[2])  # center motor/gearbox housing
    c.hline(25, 38, 23, steel[3])

    # Left & Right flanged rail wheel assemblies (x=13..20 and x=43..50)
    for wx in (13, 43):
        # Back wheel hint at y=22..24
        c.fill_rect(wx + 1, 21, wx + 6, 24, kuro[2])
        # Front flanged steel wheel sitting squarely on front rail y=28
        c.fill_rect(wx, 22, wx + 7, 28, kuro[1])
        c.fill_rect(wx + 1, 22, wx + 6, 27, steel[3])
        c.hline(wx + 2, wx + 5, 22, steel[5])
        c.hline(wx + 1, wx + 6, 27, steel[5])  # shiny wheel flange
        # Yellow roller-bearing axle journal box
        c.fill_rect(wx + 2, 24, wx + 5, 26, yellow[3])
        c.set(wx + 3, 24, yellow[5])

    # Side coupler pin brackets at left & right ends
    c.fill_rect(4, 19, 6, 21, kuro[2])
    c.set(4, 19, steel[4])
    c.fill_rect(57, 19, 59, 21, kuro[1])
    c.set(58, 19, red[3])  # red tail reflector

    # 3) Bright Yellow Flatbed Trolley Deck (Class B 6px deep 3/4 top + 4px front sill)
    # 3/4 Top Deck Plane (x=6..57, y=12..17)
    c.stroke_rect(6, 12, 57, 17, yellow[0])
    c.fill_rect(7, 13, 56, 17, yellow[4])
    c.hline(7, 56, 12, yellow[5])
    # Timber planking inset on top of flatbed deck
    c.fill_rect(9, 13, 52, 16, cedar[3])
    c.hline(9, 52, 14, cedar[2])
    c.hline(9, 52, 16, wood[2])

    # Front Yellow Side Sill Frame (x=6..57, y=18..21)
    c.fill_rect(6, 18, 57, 21, yellow[3])
    c.hline(6, 57, 18, yellow[5])  # crisp 1px front deck edge highlight
    c.hline(6, 57, 21, yellow[1])
    c.vline(6, 13, 21, yellow[1])
    c.vline(57, 13, 21, yellow[0])
    # Black-and-yellow diagonal hazard stripes on left & right corners of front sill
    for hx in (8, 10, 12, 50, 52, 54):
        c.set(hx, 19, kuro[1])
        c.set(hx - 1, 20, kuro[1])
    # Stake pockets & stencil mark in middle of yellow sill
    for px in (18, 31, 44):
        c.fill_rect(px, 19, px + 1, 20, yellow[1])
    c.hline(23, 28, 19, kuro[1])
    c.hline(35, 39, 19, white[6])

    # 4) Left Tubular Yellow End-Guard & Right Operator Push-Bar / Beacon Console
    # Left end rail (x=7..9, y=6..17)
    c.vline(7, 6, 16, yellow[4])
    c.vline(8, 6, 16, yellow[2])
    c.hline(7, 10, 6, yellow[5])
    c.vline(10, 6, 13, yellow[3])

    # Right control stand, push-handle bar & amber rotary beacon (x=52..56, y=4..17)
    c.fill_rect(52, 9, 56, 16, yellow[3])
    c.stroke_rect(52, 9, 56, 16, yellow[1])
    c.fill_rect(53, 9, 55, 11, yellow[5])  # 3/4 control box top
    c.vline(54, 5, 9, steel[4])            # hand brake lever
    c.set(54, 5, red[4])                   # red lever knob
    # Glowing amber safety beacon on right post
    c.vline(56, 5, 9, steel[3])
    c.fill_rect(55, 3, 57, 5, orange[4])
    c.set(56, 3, yellow[5])

    # 5) Cargo Left: Stacked Weathered Creosote Wooden Sleepers (x=11..35, y=6..16)
    # Bottom layer of 2 sleepers on deck
    c.fill_rect(11, 11, 35, 16, darkwood[2])
    c.fill_rect(12, 11, 31, 13, wood[3])
    c.hline(12, 31, 14, darkwood[1])
    # Upper stacked sleeper x=12..34, y=6..12 (crisp 3/4 top woodgrain + right/front end-grain)
    c.stroke_rect(12, 6, 34, 12, darkwood[1])
    c.fill_rect(13, 7, 30, 9, wood[4])     # 3/4 top timber surface
    c.hline(13, 30, 7, cedar[4])           # sunlit timber edge
    c.set(17, 8, wood[2])
    c.set(24, 8, wood[2])
    c.fill_rect(13, 10, 30, 11, wood[2])   # front vertical face of sleeper
    # End-grain cross sections on right ends (x=31..34)
    c.fill_rect(31, 7, 33, 11, cedar[3])
    c.set(32, 9, wood[2])
    c.fill_rect(32, 12, 34, 15, cedar[2])
    c.set(33, 14, darkwood[2])
    # Tie-plate iron brackets & bright orange ratchet tie-down strap across stack
    c.fill_rect(15, 7, 16, 9, kuro[3])
    c.fill_rect(27, 7, 28, 9, kuro[3])
    c.vline(21, 6, 16, orange[4])
    c.vline(22, 6, 16, orange[2])
    c.set(21, 11, steel[5])  # ratchet buckle

    # 6) Cargo Right: Twin Vivid Orange Railway Toolboxes (x=37..50, y=7..16)
    # Rear taller orange steel toolbox (x=37..48, y=7..14)
    c.stroke_rect(37, 7, 48, 14, orange[0])
    c.fill_rect(38, 8, 47, 10, orange[4])  # 3/4 top lid
    c.hline(38, 47, 8, orange[5])
    c.fill_rect(38, 11, 47, 13, orange[3])
    c.hline(41, 44, 7, kuro[2])            # top carry handle
    c.set(40, 11, steel[6])                # silver latches
    c.set(45, 11, steel[6])

    # Foreground compact orange/red tool case in front-right (x=40..50, y=11..16)
    c.stroke_rect(40, 11, 50, 16, red[0])
    c.fill_rect(41, 12, 49, 13, orange[5])
    c.fill_rect(41, 14, 49, 15, orange[3])
    c.set(43, 14, white[6])
    c.set(47, 14, white[6])

    c.save("jp-j15-rail-handcar-mt")


# ---------------------------------------------------------------------------
# 4. jp-j15-rail-wheel-set (3x2 = 48x32, Class B)
# Heavy dark-steel spare Japanese train bogie wheelset resting on wooden
# chocks beside a depot inspection rack.
# ---------------------------------------------------------------------------
def gen_rail_wheel_set() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    pave = P["pavement"]
    wood = P["wood"]
    cedar = P["cedar"]
    tile = P["tile"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    red = P["red"]
    white = P["white"]

    # Ground shadow tying cradle chocks & depot inspection rack together
    c.fill_rect(3, 27, 46, 30, pave[0])
    c.fill_rect(3, 25, 30, 28, ibushi[1])

    # Short depot concrete pad & twin storage rails under wheelset (x=2..30, y=24..28)
    c.hline(2, 30, 24, steel[4])
    c.hline(2, 30, 27, steel[5])
    c.hline(2, 30, 28, steel[2])

    def draw_bogie_wheel(cx: int, cy: int, r: int, is_front: bool) -> None:
        """Draw a heavy forged dark-steel railway wheel with bright silver flanged tread."""
        rim_hi = steel[6] if is_front else steel[5]
        rim_mid = steel[4] if is_front else steel[3]
        web_c = kuro[2] if is_front else kuro[1]
        web_hi = kuro[3] if is_front else kuro[2]
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if d2 <= r * r + 2:
                    # 2px thick 3/4 wheel tyre depth to the right
                    c.set(cx + dx + 1, cy + dy, kuro[0])
                    if d2 >= (r - 1) * (r - 1) - 1:
                        col = rim_hi if (dx + dy < 0) else rim_mid
                        c.set(cx + dx, cy + dy, col)
                    elif d2 <= 4:
                        c.set(cx + dx, cy + dy, steel[4] if dx <= 0 else steel[2])
                    else:
                        c.set(cx + dx, cy + dy, web_hi if (dx < 0 and dy < 0) else web_c)
        # 4 forged lightening / brake-disc holes on the wheel web
        if is_front:
            for hx, hy in ((-3, -2), (3, -2), (-3, 3), (3, 3)):
                c.set(cx + hx, cy + hy, kuro[0])
            # White chalk depot inspection tick marks on outer rim
            c.set(cx - 4, cy - 5, white[6])
            c.set(cx - 3, cy - 5, white[6])
            c.set(cx + 5, cy - 2, yellow[5])

    # 1) Rear Paired Wheel of the Bogie Wheelset (offset up-right for unmistakable 3/4 depth)
    draw_bogie_wheel(21, 13, 7, is_front=False)

    # 2) Heavy Cylindrical Machined Steel Axle + Center Ventilated Brake Disc connecting pair
    # Axle runs from front hub (11,17) to rear hub (21,13)
    for step in range(11):
        ax = 11 + step
        ay = 17 - (step * 4) // 10
        c.fill_rect(ax, ay - 2, ax + 1, ay + 2, kuro[1])
        c.set(ax, ay - 1, steel[5])
        c.set(ax, ay, steel[4])
        c.set(ax, ay + 1, kuro[2])
    # Center ventilated brake disc / traction gear collar on axle (x=15..19, y=10..20)
    c.fill_rect(15, 10, 18, 20, steel[2])
    c.vline(16, 10, 20, steel[5])
    c.vline(17, 10, 20, kuro[2])
    c.hline(15, 18, 10, steel[6])

    # Rear wooden chock blocks on back rail
    c.fill_rect(14, 20, 17, 23, wood[2])
    c.hline(14, 17, 20, cedar[4])
    c.fill_rect(25, 20, 28, 23, wood[2])
    c.hline(25, 28, 20, cedar[3])

    # 3) Foreground Flanged Dark-Steel Wheel + Protruding Roller-Bearing Axle Journal
    draw_bogie_wheel(11, 17, 7, is_front=True)
    # Protruding front axle journal cap (x=8..12, y=16..19)
    c.fill_rect(8, 16, 12, 19, kuro[1])
    c.fill_rect(9, 16, 11, 18, steel[5])
    c.set(9, 17, yellow[4])  # yellow depot bearing seal cap

    # Foreground heavy wedge-shaped wooden chocks & yellow wheel-stops locking front wheel
    # Left chock (x=3..7, y=22..27)
    c.fill_rect(3, 23, 7, 27, wood[2])
    c.fill_rect(3, 22, 6, 24, cedar[5])
    c.hline(3, 6, 25, wood[4])
    c.set(7, 24, yellow[4])
    # Right chock (x=15..20, y=22..27)
    c.fill_rect(15, 23, 20, 27, wood[2])
    c.fill_rect(16, 22, 20, 24, cedar[4])
    c.hline(16, 20, 25, wood[3])
    c.set(15, 24, yellow[4])

    # 4) Depot Inspection Rack & Tool Stand on Right (x=32..45, y=3..28)
    # Industrial blue-steel inspection cabinet/rack with 5px deep 3/4 top shelf
    c.stroke_rect(32, 3, 45, 28, tile[0])
    # 3/4 Top Shelf (y=3..7, 5px deep)
    c.fill_rect(33, 4, 44, 7, tile[4])
    c.hline(33, 44, 4, tile[5])
    c.hline(33, 44, 7, tile[6])  # front edge highlight
    c.hline(33, 44, 8, tile[1])  # eave shadow

    # Small yellow ultrasonic flaw detector & red oil bottle sitting on top shelf
    c.fill_rect(34, 2, 38, 6, yellow[3])
    c.hline(34, 38, 2, yellow[5])
    c.set(36, 4, kuro[1])
    c.fill_rect(41, 2, 43, 6, red[3])
    c.set(42, 1, steel[5])

    # Rack body interior (x=33..44, y=9..27)
    c.fill_rect(33, 9, 44, 27, steel[1])
    c.vline(33, 9, 27, tile[3])
    c.vline(44, 9, 27, tile[2])
    c.hline(33, 44, 18, tile[4])  # middle divider shelf

    # Upper compartment: White inspection clipboard + steel wheel-flange caliper gauge
    c.fill_rect(35, 10, 39, 16, white[6])
    c.hline(36, 38, 10, steel[4])  # clipboard clip
    c.hline(36, 38, 12, kuro[2])
    c.hline(36, 38, 14, green[3])
    # Steel caliper hanging on right
    c.vline(42, 10, 16, steel[5])
    c.hline(41, 43, 11, steel[6])
    c.set(41, 15, steel[5])
    c.set(43, 15, steel[5])

    # Lower compartment: Color-coded Pass/Inspect tags & spare chock hammer
    c.fill_rect(35, 20, 37, 25, green[4])
    c.set(36, 21, white[6])
    c.fill_rect(39, 20, 41, 25, orange[4])
    c.set(40, 21, white[6])
    c.vline(43, 20, 26, cedar[4])
    c.hline(42, 43, 20, steel[5])
    c.hline(32, 45, 27, tile[2])

    c.save("jp-j15-rail-wheel-set")


# ---------------------------------------------------------------------------
# 5. jp-j15-rail-sleeper-pk (3x2 = 48x32, Class B)
# Weathered creosote wooden railway sleepers and concrete ties stacked neatly
# beside a heap of grey track ballast.
# ---------------------------------------------------------------------------
def gen_rail_sleeper_pk() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    stone = P["stone"]
    concrete = P["concrete"]
    pave = P["pavement"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    cedar = P["cedar"]
    brick = P["brick"]
    orange = P["orange"]

    # Ground shadow across full base
    c.fill_rect(3, 27, 46, 30, pave[0])

    # 1) Upper-Left Stack: Weathered Dark Creosote Wooden Railway Sleepers (x=2..27, y=3..21)
    # 3 stacked tiers of heavy timber ties, top plane clearly 6px deep (y=3..8)
    # Tier 3 (bottom wood tier y=15..20)
    c.stroke_rect(2, 14, 27, 20, darkwood[0])
    c.fill_rect(3, 15, 23, 19, darkwood[3])
    c.hline(3, 23, 17, darkwood[1])

    # Tier 2 (middle wood tier y=9..15)
    c.stroke_rect(2, 9, 27, 15, darkwood[0])
    c.fill_rect(3, 10, 23, 14, wood[2])
    c.hline(3, 23, 12, darkwood[2])
    c.set(9, 11, wood[4])
    c.set(17, 13, wood[3])

    # Tier 1 (top tier with 3 distinct parallel sleepers visible on 3/4 top face y=3..10!)
    c.stroke_rect(2, 3, 27, 10, darkwood[0])
    # Sleeper A (back)
    c.fill_rect(3, 4, 23, 5, wood[3])
    c.hline(3, 22, 4, cedar[3])
    # Sleeper B (middle)
    c.hline(3, 24, 6, darkwood[1])
    c.fill_rect(3, 7, 23, 8, wood[4])
    c.set(11, 7, cedar[4])
    c.set(18, 7, wood[2])
    # Front vertical side of top sleeper
    c.hline(3, 23, 9, wood[2])

    # Right end-grain cross-sections of stacked wooden sleepers (x=24..26)
    for ey in (4, 7, 11, 16):
        c.fill_rect(24, ey, 26, ey + 2, cedar[3])
        c.set(25, ey + 1, darkwood[2])

    # Weathered iron tie-plates & rust flecks on top wooden sleepers
    for px in (6, 19):
        c.fill_rect(px, 4, px + 2, 5, kuro[2])
        c.fill_rect(px, 7, px + 2, 8, kuro[3])
        c.set(px + 1, 7, brick[3])
    # Orange steel banding strap around wooden sleeper stack
    c.vline(13, 3, 19, orange[3])
    c.set(13, 9, steel[5])

    # 2) Foreground Lower-Left Stack: Modern Prestressed Grey Concrete (PC) Ties (x=4..28, y=18..29)
    # 2 neat concrete ties sitting in foreground with crisp 3/4 top & iron Pandrol clips
    c.stroke_rect(4, 18, 28, 28, concrete[0])
    # 3/4 Top surface of two parallel concrete ties (y=19..24, 6px deep!)
    c.fill_rect(5, 19, 25, 21, concrete[5])
    c.hline(5, 25, 19, concrete[6])
    c.hline(5, 27, 22, concrete[2])  # seam between back & front PC tie
    c.fill_rect(5, 23, 25, 24, concrete[5])
    # Front bevelled concrete face (y=25..27)
    c.fill_rect(5, 25, 25, 27, concrete[3])
    c.hline(5, 25, 25, concrete[4])
    # Right end-face of PC ties with steel prestressing tendon dots
    c.fill_rect(26, 19, 27, 27, concrete[2])
    c.set(26, 20, kuro[2])
    c.set(26, 25, kuro[2])
    # Cast-iron Pandrol rail-fastening clips mounted on top of PC ties
    for cx_clip in (8, 21):
        c.fill_rect(cx_clip, 19, cx_clip + 2, 20, kuro[2])
        c.set(cx_clip + 1, 19, brick[4])
        c.fill_rect(cx_clip, 23, cx_clip + 2, 24, kuro[2])
        c.set(cx_clip + 1, 23, steel[5])

    # 3) Right Side: Faceted Heap of Crushed Grey Track Ballast Gravel + Ballast Shovel (x=27..46, y=9..29)
    # Sculpted angular rock mound (wider at base y=28, peak around x=36, y=13)
    mound_spans = [
        (13, 34, 38),
        (14, 33, 40),
        (15, 32, 41),
        (16, 31, 42),
        (17, 30, 43),
        (18, 30, 44),
        (19, 29, 44),
        (20, 29, 45),
        (21, 28, 45),
        (22, 28, 45),
        (23, 28, 46),
        (24, 27, 46),
        (25, 27, 46),
        (26, 27, 45),
        (27, 28, 45),
        (28, 29, 44),
    ]
    for ry, x1, x2 in mound_spans:
        for rx in range(x1, x2 + 1):
            # Left/upper slope lit, right/lower slope shaded, faceted 2x2 rock clusters
            if rx == x1 or ry == 13:
                col = ibushi[2]
            elif rx >= x2 - 1 or ry >= 27:
                col = ibushi[1]
            else:
                cluster = ((rx // 2) * 5 + (ry // 2) * 3) % 5
                if rx < 37 and ry < 22:
                    col = (ibushi[6], ibushi[5], stone[4], ibushi[4], stone[5])[cluster]
                else:
                    col = (ibushi[4], ibushi[3], stone[2], ibushi[2], stone[3])[cluster]
            c.set(rx, ry, col)

    # Extra crisp individual crushed-granite facet highlights & dark crevices (no noisy blur)
    facets = [
        (35, 15, ibushi[6]), (36, 15, ibushi[6]), (34, 17, stone[5]), (35, 17, ibushi[5]),
        (32, 19, ibushi[6]), (33, 19, ibushi[5]), (37, 18, ibushi[2]), (38, 18, ibushi[1]),
        (31, 22, stone[5]), (32, 22, ibushi[5]), (35, 21, ibushi[5]), (36, 22, ibushi[2]),
        (30, 25, ibushi[4]), (34, 24, stone[4]), (39, 23, ibushi[2]), (41, 25, ibushi[1]),
    ]
    for fx, fy, fc in facets:
        c.set(fx, fy, fc)
    # Loose ballast stones scattered near base
    c.fill_rect(44, 28, 45, 28, ibushi[3])
    c.set(27, 29, ibushi[4])

    # Sturdy Trackman's Square-Scoop Ballast Shovel leaning into the heap (x=38..44, y=6..26)
    # Wooden T-grip handle at top (x=41..44, y=6..8)
    c.hline(41, 44, 6, cedar[5])
    c.hline(41, 44, 7, wood[3])
    # Angled ash-wood shaft running down-left into scoop
    for step in range(12):
        sx = 42 - (step // 4)
        sy = 8 + step
        c.set(sx, sy, cedar[4])
        c.set(sx + 1, sy, wood[2])
    # Square steel shovel scoop buried partially in ballast at x=37..42, y=19..25
    c.fill_rect(37, 19, 42, 24, steel[3])
    c.fill_rect(38, 19, 41, 22, steel[5])
    c.vline(37, 19, 24, steel[1])
    c.hline(38, 41, 24, ibushi[4])  # gravel resting in scoop

    c.save("jp-j15-rail-sleeper-pk")


# ---------------------------------------------------------------------------
# 6. jp-j15-depot-tool-cab (3x3 = 48x48, Class A)
# Railway depot steel cabinet holding yellow safety helmets, signal flags,
# heavy wrenches and oil cans.
# ---------------------------------------------------------------------------
def gen_depot_tool_cab() -> None:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    pave = P["pavement"]
    red = P["red"]
    aka = P["aka"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    blue = P["blue"]
    cedar = P["cedar"]
    wood = P["wood"]
    white = P["white"]

    # Bottom-right cast ground shadow
    c.fill_rect(6, 44, 45, 46, pave[0])
    c.fill_rect(43, 10, 45, 45, pave[0])

    # Main Industrial Red-and-Steel Depot Cabinet (x=5..42, y=3..45) - strictly vertical sides!
    c.stroke_rect(5, 3, 42, 45, red[0])

    # 1) Class A 3/4 Top Roof Plane (y=3..10, 8px deep!)
    c.fill_rect(6, 4, 41, 9, red[3])
    c.fill_rect(6, 4, 34, 6, red[4])
    c.hline(6, 38, 4, aka[4])
    c.hline(6, 41, 10, red[5])  # crisp 1px front brow highlight
    c.hline(6, 41, 11, red[1])  # 1px top overhang shadow

    # Green Japanese Railway Safety Cross Box & Spare Parts Bin resting on top of 3/4 roof
    c.stroke_rect(9, 2, 18, 7, green[1])
    c.fill_rect(10, 3, 17, 6, white[5])
    c.hline(12, 15, 4, green[3])
    c.vline(13, 3, 6, green[3])
    c.vline(14, 3, 6, green[3])
    # Coiled wire / spare parts tray on top-right of cabinet roof
    c.stroke_rect(28, 3, 38, 7, steel[1])
    c.fill_rect(29, 4, 37, 6, steel[3])
    c.hline(30, 36, 4, steel[5])

    # Left & Right Vertical Steel Cabinet Pillars
    c.fill_rect(6, 11, 7, 41, red[3])
    c.vline(6, 11, 41, red[4])
    c.fill_rect(40, 11, 41, 41, red[2])

    # Interior dark-steel pegboard & shelf cavity (x=8..39, y=12..40)
    c.fill_rect(8, 12, 39, 40, steel[1])
    c.hline(8, 39, 12, kuro[0])  # deep eave shadow inside top

    # Horizontal steel shelves dividing 3 crisp tiers
    for sy in (21, 31):
        c.hline(8, 39, sy, steel[5])
        c.hline(8, 39, sy + 1, steel[2])

    # 2) Tier 1 (y=13..20): Three Bright Yellow Railway Safety Helmets with Green Safety Stripes
    for hx in (10, 20, 30):
        # Helmet dome
        c.fill_rect(hx + 1, 15, hx + 6, 19, yellow[4])
        c.hline(hx + 2, hx + 5, 14, yellow[4])
        c.fill_rect(hx + 2, 15, hx + 3, 16, yellow[5])  # top-left shine
        c.vline(hx + 6, 16, 19, yellow[2])
        # Front visor brim
        c.hline(hx, 19, hx + 7, yellow[3]) if False else c.hline(hx, hx + 7, 19, yellow[5])
        c.hline(hx + 1, hx + 6, 20, kuro[1])
        # Iconic green railway safety cross/band on front
        c.hline(hx + 3, hx + 4, 17, green[3])
        c.set(hx + 3, 16, white[6])

    # 3) Tier 2 (y=23..30): Heavy Drop-Forged Wrenches on Left + Rolled Red & Green Signal Flags on Right
    # Pegboard grid dots in background
    for py in (24, 26, 28):
        for px in range(10, 26, 3):
            c.set(px, py, kuro[1])

    # Three heavy railway spanners/wrenches hanging vertically (x=10, 15, 20)
    for wx, wlen in ((10, 7), (15, 6), (20, 7)):
        c.vline(wx, 23, 23 + wlen - 1, steel[5])
        c.vline(wx + 1, 24, 23 + wlen - 2, steel[3])
        # Open-jaw wrench head at top
        c.set(wx - 1, 23, steel[6])
        c.set(wx + 1, 23, steel[5])
        c.set(wx - 1, 24, steel[4])
        # Box end at bottom
        c.set(wx + 1, 23 + wlen - 1, steel[4])

    # Heavy orange torque hammer next to wrenches (x=24..26)
    c.hline(23, 26, 24, orange[4])
    c.vline(25, 25, 30, cedar[4])

    # Rolled Red & Green Shunting Signal Flags standing in holder rack (x=29..38, y=23..30)
    # Wooden staffs + rolled red cloth flag & green cloth flag
    c.vline(31, 23, 30, cedar[5])
    c.fill_rect(30, 24, 32, 28, red[4])
    c.vline(30, 24, 28, red[5])

    c.vline(36, 23, 30, cedar[5])
    c.fill_rect(35, 24, 37, 28, green[4])
    c.vline(35, 24, 28, green[5])
    # Steel flag-holder cup at bottom right of shelf
    c.fill_rect(29, 29, 38, 30, steel[4])

    # 4) Tier 3 (y=33..40): Long-Spout Railway Oil Cans, Grease Tin & Signal Lantern
    # Classic copper/orange long-spout locomotive oiler cans (x=10..18)
    c.fill_rect(10, 36, 13, 40, orange[3])
    c.hline(10, 13, 36, orange[5])
    c.vline(12, 33, 35, steel[6])  # tall precision spout
    c.set(13, 33, steel[5])

    c.fill_rect(16, 37, 19, 40, red[3])
    c.hline(16, 19, 37, red[4])
    c.vline(18, 34, 36, steel[5])

    # Blue industrial axle-grease drum tin with yellow label (x=22..29, y=34..40)
    c.stroke_rect(22, 34, 29, 40, blue[1])
    c.fill_rect(23, 35, 28, 39, blue[3])
    c.hline(23, 28, 34, steel[5])
    c.fill_rect(24, 36, 27, 38, yellow[4])

    # Handheld steel railway signal lantern on bottom right (x=32..37, y=34..40)
    c.hline(33, 36, 33, steel[4])  # wire bail handle
    c.fill_rect(32, 34, 37, 40, kuro[2])
    c.hline(32, 37, 34, steel[4])
    c.fill_rect(33, 36, 36, 38, yellow[5])  # glowing round lens
    c.set(34, 36, white[6])

    # 5) Lower Red Base Drawer & Yellow-Black Hazard Kickplate (y=41..44)
    c.fill_rect(6, 41, 41, 44, red[2])
    c.hline(6, 41, 41, red[4])
    # Twin drawer handles
    c.hline(14, 19, 42, cw[5])
    c.hline(28, 33, 42, cw[5])
    # Yellow & kuro safety hazard stripe along bottom skirt y=44
    for sx in range(6, 42):
        c.set(sx, 44, yellow[4] if (sx // 2) % 2 == 0 else kuro[1])

    c.save("jp-j15-depot-tool-cab")


# ---------------------------------------------------------------------------
# 7. jp-j15-retro-headmark (3x2 = 48x32, Class A)
# Nostalgic railway-buff wooden wall mount displaying three colorful circular
# vintage Japanese express-train headmark emblems.
# ---------------------------------------------------------------------------
def gen_retro_headmark() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    pave = P["pavement"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    cedar = P["cedar"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    pink = P["pink"]
    blue = P["blue"]
    navy = P["navy"]
    teal = P["teal"]
    green = P["green"]
    white = P["white"]

    # Drop shadow behind/beneath heavy wooden display cabinet mount
    c.fill_rect(5, 28, 46, 30, pave[0])
    c.fill_rect(44, 6, 46, 29, pave[0])

    # Outer Polished Keyaki/Cedar Wood Display Mount (x=3..44, y=2..28) - strict vertical sides!
    c.stroke_rect(3, 2, 44, 28, darkwood[0])

    # 1) Class A 3/4 Wooden Mantel Top Plane (y=2..7, 6px deep!)
    c.fill_rect(4, 3, 43, 6, cedar[4])
    c.fill_rect(4, 3, 34, 4, cedar[5])
    c.hline(4, 38, 3, cedar[6])
    # Subtle woodgrain streaks on 3/4 top ledge
    c.hline(9, 17, 5, wood[4])
    c.hline(25, 35, 5, wood[4])
    c.hline(4, 43, 7, cedar[6])      # crisp 1px front mantel edge
    c.hline(4, 43, 8, darkwood[1])   # 1px under-mantel eave shadow

    # Recessed Dark Walnut Display Backboard (x=4..43, y=9..27)
    c.fill_rect(4, 9, 43, 27, wood[2])
    # Polished side frame stiles & bottom molding ledge
    c.fill_rect(4, 9, 5, 26, wood[4])
    c.fill_rect(42, 9, 43, 26, wood[1])
    c.hline(4, 43, 26, cedar[4])
    c.hline(4, 43, 27, wood[1])
    # Subtle horizontal woodgrain lines across recessed board
    for wy in (12, 16, 20, 23):
        c.hline(6, 41, wy, wood[1] if wy % 8 == 0 else wood[3])

    # Brass corner brackets & central museum title plaque
    for bx, by in ((4, 9), (43, 9), (4, 27), (43, 27)):
        c.set(bx, by, yellow[4])
    c.fill_rect(20, 26, 27, 27, yellow[4])
    c.hline(21, 26, 26, yellow[5])

    def draw_headmark_disc(cx: int, cy: int, rim_hi: RGBA, rim_lo: RGBA, bg: RGBA) -> None:
        """Draw an 11x11 crisp circular vintage train headmark frame centered at (cx, cy)."""
        r = 5
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if d2 <= 27:
                    # Drop shadow 1px bottom-right on wood board
                    c.set(cx + dx + 1, cy + dy + 1, darkwood[0])
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d2 = dx * dx + dy * dy
                if d2 <= 27:
                    if d2 >= 18:
                        c.set(cx + dx, cy + dy, rim_hi if (dx + dy <= 0) else rim_lo)
                    else:
                        c.set(cx + dx, cy + dy, bg)

    # 2) Headmark 1 (Left: cx=11, cy=16) — "Hokutosei" Blue Train Shooting-Star Emblem
    draw_headmark_disc(11, 16, steel[6], steel[3], navy[2])
    # Deep night sky upper half + blue lower band + golden shooting star
    c.hline(8, 14, 17, blue[3])
    c.hline(9, 13, 18, blue[4])
    # Golden star & diagonal comet tail
    c.fill_rect(9, 14, 10, 15, yellow[5])
    c.set(8, 15, yellow[4])
    c.set(11, 15, orange[4])
    c.set(12, 16, orange[4])
    c.set(13, 16, yellow[5])
    c.set(14, 17, white[6])
    # Red express accent dot
    c.hline(10, 12, 19, red[4])

    # 3) Headmark 2 (Center: cx=24, cy=16) — "Fuji / Sakura" Snow-Capped Mt. Fuji & Blossom Emblem
    draw_headmark_disc(24, 16, yellow[5], yellow[2], blue[4])
    # White snow-capped Mt. Fuji cone in center
    c.hline(23, 25, 14, white[6])
    c.hline(22, 26, 15, white[6])
    c.hline(21, 27, 16, blue[2])
    c.hline(23, 25, 16, white[5])
    # Crimson & Sakura pink blossom band across bottom of disc
    c.hline(21, 27, 17, pink[4])
    c.hline(21, 27, 18, red[3])
    c.set(22, 17, pink[5])
    c.set(25, 17, white[6])
    c.hline(22, 26, 19, red[4])

    # 4) Headmark 3 (Right: cx=36, cy=16) — "Tsubame / Hatsukari" Emerald & Gold Winged Bird Emblem
    draw_headmark_disc(36, 16, steel[6], steel[3], teal[2])
    c.hline(33, 39, 14, teal[3])
    # Soaring white-and-gold swallow wings
    c.hline(33, 35, 15, white[6])
    c.hline(37, 39, 15, white[6])
    c.hline(34, 38, 16, yellow[5])
    c.set(36, 15, yellow[4])
    c.hline(35, 37, 17, orange[4])
    # Emerald & crimson tail stripe
    c.hline(33, 39, 18, green[3])
    c.hline(34, 38, 19, red[4])

    # Small white/silver brass museum spec plates beneath each of the 3 headmarks (y=23..24)
    for lx in (9, 22, 34):
        c.fill_rect(lx, 23, lx + 4, 24, white[5])
        c.set(lx + 1, 23, kuro[2])
        c.set(lx + 3, 23, red[3])

    c.save("jp-j15-retro-headmark")


# ---------------------------------------------------------------------------
# 8. jp-j15-station-bell-st (2x3 = 32x48, Class A)
# Platform pillar fitted with a classic Japanese train-departure melody
# push-button box, microphone handset and overhead speaker.
# ---------------------------------------------------------------------------
def gen_station_bell_st() -> None:
    c = Canvas(32, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    pave = P["pavement"]
    green = P["green"]
    midori = P["midori"]
    navy = P["navy"]
    blue = P["blue"]
    red = P["red"]
    yellow = P["yellow"]
    white = P["white"]

    # Ground shadow bottom-right
    c.fill_rect(8, 44, 27, 46, pave[0])

    # 1) Main Square Tiled Platform Structural Pillar (x=9..22, y=2..44)
    c.stroke_rect(9, 2, 22, 44, steel[1])

    # Class A 3/4 Square Pillar Top Capital (y=2..7, 6px deep!)
    c.fill_rect(10, 3, 21, 6, cw[4])
    c.fill_rect(10, 3, 18, 4, cw[5])
    c.hline(10, 21, 7, white[6])   # crisp 1px front edge highlight
    c.hline(10, 21, 8, steel[2])   # collar shadow under capital

    # Tiled Pillar Shaft (y=9..41) with vertical tile seams & right-side shade
    c.fill_rect(10, 9, 18, 41, cw[4])
    c.vline(10, 9, 41, cw[5])
    c.fill_rect(19, 9, 21, 41, cw[2])
    for ty in range(13, 40, 5):
        c.hline(10, 18, ty, cw[3])
        c.hline(19, 21, ty, cw[1])

    # 2) Overhead Station PA Speaker Box & Dual Reflex Horn Assembly (x=4..27, y=9..16)
    # Left/Center louvered PA acoustic speaker box mounted across upper pillar (x=5..20, y=9..16)
    c.stroke_rect(5, 9, 20, 16, steel[1])
    c.fill_rect(6, 10, 19, 11, cw[5])    # 3/4 top plane of speaker box
    c.fill_rect(6, 12, 19, 15, cw[3])
    # Acoustic dark speaker louver slots
    for gy in (12, 14):
        c.hline(7, 14, gy, kuro[1])
    c.fill_rect(16, 12, 18, 14, steel[2])
    c.set(17, 13, red[4])  # power indicator LED

    # Right angled PA megaphone reflex horn jutting right (x=21..27, y=9..15)
    c.fill_rect(21, 11, 23, 14, steel[3])
    c.fill_rect(24, 10, 27, 15, cw[4])
    c.stroke_rect(24, 10, 27, 15, steel[2])
    c.vline(26, 11, 14, kuro[2])  # inner horn mouth
    c.set(25, 12, steel[5])

    # 3) JR Commuter Green Line Accent Band & Track Number Sign on Pillar (y=18..21)
    c.fill_rect(10, 18, 21, 21, green[3])
    c.hline(10, 18, 18, green[5])
    c.fill_rect(14, 18, 17, 21, navy[2])
    c.set(15, 19, white[6])
    c.set(16, 20, white[6])

    # 4) Classic Japanese Train-Departure Melody Switch Box ("発車ベル" at x=6..17, y=23..35)
    c.stroke_rect(6, 23, 17, 35, steel[1])
    # 3px 3/4 protective rain hood on top of switch box
    c.fill_rect(7, 24, 16, 25, midori[6])
    c.hline(7, 16, 24, white[6])
    # Mint-grey vintage railway switch box face
    c.fill_rect(7, 26, 16, 34, midori[5])
    c.vline(16, 26, 34, midori[3])
    # Crisp white nameplate header ("発車")
    c.fill_rect(8, 26, 15, 27, white[6])
    c.set(9, 26, blue[2])
    c.set(11, 26, blue[2])
    c.set(13, 26, kuro[1])
    # Iconic ON (green melody start) & OFF (red melody stop) push buttons!
    # Green ON button (top/left)
    c.fill_rect(8, 29, 11, 31, kuro[1])
    c.fill_rect(9, 29, 10, 30, green[4])
    c.set(9, 29, green[5])
    # Red OFF button (right)
    c.fill_rect(12, 29, 15, 31, kuro[1])
    c.fill_rect(13, 29, 14, 30, red[4])
    c.set(13, 29, red[5])
    # Conductor key switch below buttons
    c.fill_rect(10, 32, 13, 33, steel[4])
    c.set(11, 33, kuro[1])

    # 5) Platform PA Microphone Handset Cradle & Coiled Cord on Right (x=18..25, y=24..38)
    c.stroke_rect(18, 24, 25, 34, steel[1])
    c.fill_rect(19, 25, 24, 26, steel[5])  # 3/4 top of mic box
    c.fill_rect(19, 27, 24, 33, steel[3])
    # Dark handset resting in cradle
    c.fill_rect(20, 27, 23, 28, kuro[2])   # earpiece
    c.fill_rect(21, 28, 22, 31, kuro[1])   # grip
    c.fill_rect(20, 31, 23, 32, kuro[2])   # mouthpiece
    c.set(21, 27, steel[4])
    # Looping black coiled telephone cord beneath mic box (y=35..38)
    for cx_cord, cy_cord in ((20, 35), (21, 36), (22, 37), (23, 36), (23, 35)):
        c.set(cx_cord, cy_cord, kuro[1])

    # Steel electrical conduit pipes running up & down pillar
    c.vline(12, 17, 22, steel[4])
    c.vline(12, 36, 41, steel[4])
    c.vline(13, 36, 41, steel[2])

    # 6) Yellow-Black Platform Safety Band & Bolted Stone Plinth Base (y=40..45)
    for sx in range(10, 22):
        c.set(sx, 40, yellow[4] if (sx // 2) % 2 == 0 else kuro[1])
    c.stroke_rect(7, 41, 24, 45, pave[1])
    c.fill_rect(8, 42, 23, 44, pave[3])
    c.hline(8, 22, 42, pave[4])
    c.set(9, 43, steel[5])
    c.set(22, 43, steel[4])

    c.save("jp-j15-station-bell-st")


# ---------------------------------------------------------------------------
# 9. jp-j15-lost-found-shf (3x3 = 48x48, Class A)
# Station lost-and-found storage rack crowded with tagged clear vinyl
# umbrellas, forgotten backpacks and numbered cardboard boxes.
# ---------------------------------------------------------------------------
def gen_lost_found_shf() -> None:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    glass = P["glass"]
    pave = P["pavement"]
    blue = P["blue"]
    navy = P["navy"]
    red = P["red"]
    pink = P["pink"]
    teal = P["teal"]
    yellow = P["yellow"]
    orange = P["orange"]
    cedar = P["cedar"]
    straw = P["straw"]
    wood = P["wood"]
    white = P["white"]

    # Ground shadow beneath main rack & side umbrella stand
    c.fill_rect(5, 44, 46, 46, pave[0])

    # 1) Main Station Lost-and-Found Heavy Steel Storage Rack (x=3..35, y=3..44)
    c.stroke_rect(3, 3, 35, 44, steel[1])

    # Class A 3/4 Top Shelf Deck (y=3..9, 7px deep!)
    c.fill_rect(4, 4, 34, 8, cw[4])
    c.fill_rect(4, 4, 28, 6, cw[5])
    c.hline(4, 33, 4, white[6])
    c.hline(4, 34, 9, white[6])    # crisp 1px front edge highlight
    c.hline(4, 34, 10, steel[2])   # under-top eave shadow

    # Small blue sorting bin & rolled poster tube sitting on 3/4 top shelf
    c.stroke_rect(6, 2, 14, 6, blue[1])
    c.fill_rect(7, 3, 13, 5, blue[4])
    c.hline(7, 13, 3, blue[5])
    c.fill_rect(23, 3, 31, 6, straw[4])
    c.hline(23, 31, 3, straw[5])
    c.set(27, 4, white[6])  # claim tag on top parcel

    # Blue "忘れ物 (LOST & FOUND)" Header Sign Plate mounted across top brow (x=9..29, y=9..12)
    c.stroke_rect(9, 9, 29, 12, blue[1])
    c.fill_rect(10, 10, 28, 11, blue[3])
    for px in (12, 13, 15, 17, 18, 20, 22, 24, 26):
        c.set(px, 10, white[6])

    # Rack Vertical Uprights & Dark Interior Cavity (x=5..33, y=12..42)
    c.vline(4, 10, 43, cw[4])
    c.vline(34, 10, 43, cw[2])
    c.fill_rect(5, 12, 33, 42, steel[1])

    # Horizontal steel shelves at y=22, y=32, y=42
    for sy in (22, 32, 42):
        c.hline(4, 34, sy, cw[5])
        c.hline(4, 34, sy + 1, steel[3])

    # 2) Upper Shelf (y=13..21): Forgotten Backpacks & Commuter Bags with Dangling White Tags!
    # Left: Red nylon daypack (x=6..13, y=14..21)
    c.fill_rect(7, 14, 12, 21, red[3])
    c.hline(8, 11, 13, red[4])
    c.fill_rect(8, 15, 10, 17, red[4])
    c.fill_rect(8, 18, 11, 20, red[2])  # front zip pocket
    c.hline(8, 11, 18, steel[5])        # zipper
    c.fill_rect(12, 16, 13, 18, white[6])  # dangling claim tag!
    c.set(12, 17, red[4])

    # Center: Dark-navy commuter briefcase / shoulder bag (x=15..23, y=15..21)
    c.stroke_rect(15, 16, 23, 21, navy[0])
    c.fill_rect(16, 17, 22, 20, navy[3])
    c.hline(16, 22, 16, navy[4])
    c.hline(18, 20, 15, wood[4])        # leather handle
    c.set(19, 18, yellow[4])            # brass clasp
    c.fill_rect(22, 18, 23, 20, yellow[5])  # yellow claim tag!

    # Right: Teal travel tote & forgotten cap (x=25..32, y=14..21)
    c.fill_rect(25, 16, 32, 21, teal[3])
    c.hline(25, 32, 16, teal[5])
    c.vline(27, 14, 16, cream_h := P["cream"][5])
    c.vline(30, 14, 16, cream_h)
    c.fill_rect(28, 18, 29, 20, white[6])  # white claim tag

    # 3) Middle Shelf (y=24..31): Numbered Cardboard Lost-Property Boxes
    # Box 1 (x=6..14, y=25..31)
    c.stroke_rect(6, 25, 14, 31, wood[1])
    c.fill_rect(7, 26, 13, 27, cedar[5])   # 3/4 box top
    c.fill_rect(7, 28, 13, 30, cedar[3])
    c.fill_rect(8, 28, 11, 30, white[6])   # numbered label
    c.set(9, 29, red[3])
    c.set(10, 29, kuro[2])

    # Box 2 (x=15..23, y=24..31)
    c.stroke_rect(15, 24, 23, 31, wood[1])
    c.fill_rect(16, 25, 22, 26, straw[5])
    c.fill_rect(16, 27, 22, 30, straw[3])
    c.hline(18, 20, 25, cedar[4])          # packing tape
    c.fill_rect(17, 28, 20, 30, white[6])
    c.set(18, 29, blue[3])
    c.set(19, 29, blue[3])

    # Forgotten orange camera case / hat box on right (x=25..32, y=26..31)
    c.stroke_rect(25, 26, 32, 31, orange[1])
    c.fill_rect(26, 27, 31, 30, orange[4])
    c.hline(26, 31, 27, orange[5])
    c.fill_rect(28, 28, 30, 30, white[6])
    c.set(29, 29, kuro[1])

    # 4) Bottom Shelf (y=34..41): Large Archive Box & Blue Plastic Sorting Crate
    # Large numbered kraft archive carton (x=6..18, y=34..41)
    c.stroke_rect(6, 34, 18, 41, wood[1])
    c.fill_rect(7, 35, 17, 36, cedar[5])
    c.fill_rect(7, 37, 17, 40, cedar[4])
    c.hline(10, 14, 38, kuro[1])           # carry handle slot
    c.fill_rect(13, 38, 16, 40, white[6])
    c.set(14, 39, red[4])

    # Blue plastic sorting crate holding lost scarves/pouches (x=20..32, y=35..41)
    c.stroke_rect(20, 35, 32, 41, blue[1])
    c.fill_rect(21, 36, 31, 40, blue[3])
    c.hline(21, 31, 35, blue[5])
    # Rolled pink scarf & yellow pouch peeking out of blue crate
    c.fill_rect(22, 34, 25, 36, pink[4])
    c.fill_rect(27, 34, 30, 36, yellow[4])
    c.fill_rect(25, 38, 28, 39, white[6])

    # 5) Side Umbrella Rack Crowded with Tagged Clear Vinyl & Colored Umbrellas (x=35..45, y=14..44)
    # Metal frame & drip-tray base (x=35..45, y=24..44)
    c.stroke_rect(35, 25, 45, 44, steel[1])
    c.fill_rect(36, 41, 44, 43, steel[3])  # bottom steel drip tray
    c.hline(35, 45, 25, steel[5])          # upper divider ring bar
    c.hline(35, 45, 33, steel[4])          # mid divider bar
    c.fill_rect(36, 26, 44, 40, kuro[1])

    # 4 upright Japanese umbrellas standing in the rack with J-hook handles & paper tags!
    umbrellas = [
        # (x, handle_c, canopy_hi, canopy_lo, tag_c, top_y)
        (37, white[6], glass[6], cw[4], yellow[5], 15),   # clear vinyl umbrella 1
        (39, wood[4], navy[4], navy[2], white[6], 17),    # classic navy umbrella
        (41, white[6], white[6], glass[5], white[6], 14), # clear vinyl umbrella 2
        (43, red[3], pink[5], pink[3], yellow[5], 16),    # pink commuter umbrella
    ]
    for ux, hc, chi, clo, tc, ty in umbrellas:
        # Curved J-hook umbrella handle sticking out at top
        c.hline(ux, ux + 1, ty, hc)
        c.set(ux + 1, ty + 1, hc)
        c.vline(ux, ty + 1, ty + 4, hc if hc != white[6] else steel[5])
        # Furled umbrella canopy shaft inside rack
        for uy in range(ty + 5, 41):
            if uy in (25, 33):
                continue  # behind front rack bar
            c.set(ux, uy, chi)
            if ux + 1 <= 44:
                c.set(ux + 1, uy, clo)
        # Tiny dangling luggage claim tag near upper handle!
        c.set(ux + 1, ty + 4, tc)

    c.save("jp-j15-lost-found-shf")


# ---------------------------------------------------------------------------
# 10. jp-j15-station-mop-crt (2x2 = 32x32, Class B)
# Station custodian cleaning bucket cart with wringer mop beside a folding
# yellow 'WET FLOOR' A-frame caution sign.
# ---------------------------------------------------------------------------
def gen_station_mop_crt() -> None:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    glass = P["glass"]
    pave = P["pavement"]
    blue = P["blue"]
    teal = P["teal"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    cream = P["cream"]
    white = P["white"]

    # Ground shadows under mop cart & A-frame sign
    c.fill_rect(3, 28, 19, 30, pave[0])
    c.fill_rect(19, 27, 30, 29, pave[0])

    # 1) Left Side: Rolling Blue Custodian Bucket Cart with Side-Press Wringer & Mop (x=2..18, y=2..29)
    # 4 Swivel caster wheels at bottom (y=26..29)
    for wx, wy in ((4, 27), (15, 27), (6, 25), (16, 25)):
        c.fill_rect(wx, wy, wx + 1, wy + 2, kuro[1])
        c.set(wx, wy, steel[4])

    # Lower wheeled chassis platform (x=3..17, y=24..26)
    c.fill_rect(3, 24, 17, 26, blue[1])
    c.hline(3, 16, 24, blue[4])
    # Tiny teal spray bottle tucked on front chassis caddy ledge (x=3..5, y=19..24)
    c.fill_rect(3, 21, 5, 24, teal[4])
    c.set(4, 20, white[6])
    c.set(3, 19, white[6])

    # Molded Heavy Blue Janitor Bucket Body (x=5..17, y=14..25)
    c.stroke_rect(5, 14, 17, 25, blue[0])
    c.fill_rect(6, 15, 16, 24, blue[3])
    c.fill_rect(6, 17, 9, 24, blue[4])    # left lit wall
    c.fill_rect(15, 17, 16, 24, blue[2])  # right shaded wall
    # 3/4 Top Bucket Rim & Soapy Water Interior (y=14..17, 4px elliptical opening!)
    c.fill_rect(6, 14, 16, 17, blue[5])
    c.fill_rect(7, 15, 14, 16, glass[5])  # soapy water surface
    c.set(8, 15, white[6])                # water specular foam
    # Wire bail handle resting along front of bucket
    c.hline(7, 14, 19, steel[5])
    c.set(6, 18, steel[4])
    c.set(15, 18, steel[4])

    # Elevated Mechanical Mop Wringer Hopper mounted on back-right of bucket (x=10..17, y=10..16)
    c.stroke_rect(10, 10, 17, 16, orange[0])
    c.fill_rect(11, 11, 16, 12, orange[5])  # 3/4 top rim of wringer
    c.fill_rect(11, 13, 16, 15, orange[3])
    c.set(12, 14, orange[1])                # drain slots on wringer
    c.set(14, 14, orange[1])
    # Dark steel wringer squeeze lever sticking up-right (x=17..18, y=7..12)
    c.vline(17, 8, 12, steel[4])
    c.fill_rect(17, 6, 18, 8, kuro[1])      # black rubber grip on wringer lever

    # Upright Aluminum Mop Handle & Fluffy Cotton Mop Head inside Wringer (x=8..13, y=2..15)
    # Fluffy white/cream cotton string mop head nestled in wringer/bucket at y=11..15
    c.fill_rect(8, 12, 13, 15, cream[5])
    c.fill_rect(9, 11, 12, 14, white[6])
    c.set(10, 14, cw[3])
    c.set(12, 13, cream[4])
    # Blue mop clamp collar at y=10..11
    c.fill_rect(9, 10, 11, 11, blue[4])
    # Tall crisp mop handle rising straight to y=2 (x=10)
    c.vline(10, 3, 9, steel[6])
    c.vline(11, 3, 9, steel[3])
    c.fill_rect(10, 2, 11, 3, blue[4])      # blue hanging cap at top of mop stick

    # 2) Right Side: Folding Bright Yellow 'WET FLOOR' A-Frame Caution Sign (x=19..30, y=10..28)
    # Rear A-frame support leg offset right-back for crisp 3/4 triangular depth (x=27..30, y=12..26)
    c.vline(28, 12, 25, yellow[2])
    c.vline(29, 14, 26, yellow[1])
    c.vline(30, 18, 26, yellow[0])
    c.hline(27, 29, 21, yellow[1])          # folding spreader bar

    # Front Yellow A-Frame Sign Board (x=19..28, y=10..28)
    # Top narrow handle header (x=21..26, y=10..12)
    c.fill_rect(21, 10, 26, 12, yellow[5])
    c.hline(21, 26, 10, yellow[2])
    c.hline(23, 24, 11, pave[1])            # hollow carry-handle slot

    # Main sign face (x=19..27, y=12..26) + left/right A-frame feet at y=27..28
    c.stroke_rect(19, 12, 27, 26, yellow[1])
    c.fill_rect(20, 13, 26, 25, yellow[4])
    c.vline(20, 13, 25, yellow[5])          # bright sunlit left bevel
    # Bottom A-frame feet notches (y=27..28)
    c.fill_rect(19, 26, 21, 28, yellow[3])
    c.fill_rect(25, 26, 27, 28, yellow[2])

    # Crisp Red Warning Triangle & Slipping Icon on Sign Face (x=21..25, y=15..22)
    c.set(23, 15, red[4])
    c.hline(22, 24, 16, red[4])
    c.hline(22, 24, 17, red[3])
    c.hline(21, 25, 18, red[4])
    c.hline(21, 25, 19, red[3])
    # Tiny dark exclamation/figure inside triangle
    c.set(23, 17, yellow[5])
    c.set(23, 18, kuro[1])
    # Bold dark 'CAUTION / 足元注意' text bars below triangle (y=21..23)
    c.hline(21, 25, 21, kuro[1])
    c.hline(22, 24, 23, kuro[1])

    c.save("jp-j15-station-mop-crt")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x upscale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j15-train-front-loc", 4, 3, "A"),
    ("jp-j15-train-front-mod", 4, 3, "A"),
    ("jp-j15-rail-handcar-mt", 4, 2, "B"),
    ("jp-j15-rail-wheel-set", 3, 2, "B"),
    ("jp-j15-rail-sleeper-pk", 3, 2, "B"),
    ("jp-j15-depot-tool-cab", 3, 3, "A"),
    ("jp-j15-retro-headmark", 3, 2, "A"),
    ("jp-j15-station-bell-st", 2, 3, "A"),
    ("jp-j15-lost-found-shf", 3, 3, "A"),
    ("jp-j15-station-mop-crt", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 312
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
        "J15 Train Station Interior - Batch j15_b09 Rail Depot, Track Maintenance & Station Props (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (216 - up.height) // 2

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

        short_label = name.replace("jp-j15-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_train_front_loc()
    gen_train_front_mod()
    gen_rail_handcar_mt()
    gen_rail_wheel_set()
    gen_rail_sleeper_pk()
    gen_depot_tool_cab()
    gen_retro_headmark()
    gen_station_bell_st()
    gen_lost_found_shf()
    gen_station_mop_crt()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
