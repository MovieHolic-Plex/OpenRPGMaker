#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b01
(경트럭(케이토라)·배달밴·박스카 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (parked unmanned vehicles)
  - Authentic 3/4 top-down orthographic RPG perspective (clear roof/hood/cargo top planes)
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
# Shared Pixel Vehicle Building Blocks
# ---------------------------------------------------------------------------
def draw_wheel_8(c: Canvas, x0: int, y0: int, style: str = "steel") -> None:
    """Crisp 8x8 pixel tire + wheel hub with 1px dark wheel-arch cutout above."""
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]

    # Wheel well arch shadow (1px frame around upper half)
    c.hline(x0 + 1, x0 + 6, y0 - 1, kuro[0])
    c.vline(x0 - 1, y0 + 1, y0 + 4, kuro[0])
    c.vline(x0 + 8, y0 + 1, y0 + 4, kuro[0])
    c.set(x0, y0, kuro[0])
    c.set(x0 + 7, y0, kuro[0])

    # 8x8 octagonal-round rubber tire (row widths: 4, 6, 8, 8, 8, 8, 6, 4)
    spans = [
        (2, 5),
        (1, 6),
        (0, 7),
        (0, 7),
        (0, 7),
        (0, 7),
        (1, 6),
        (2, 5),
    ]
    for dy, (sx, ex) in enumerate(spans):
        for dx in range(sx, ex + 1):
            tone = kuro[2] if (dx + dy <= 4) else (kuro[0] if (dx + dy >= 10 or dy >= 6) else kuro[1])
            c.set(x0 + dx, y0 + dy, tone)

    # 4x4 inner rim (dx=2..5, dy=2..5)
    if style == "steel":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[4])
        c.set(x0 + 2, y0 + 2, steel[6])
        c.set(x0 + 3, y0 + 2, steel[5])
        c.set(x0 + 2, y0 + 3, steel[5])
        c.set(x0 + 5, y0 + 5, steel[2])
        c.set(x0 + 3, y0 + 3, kuro[2])
        c.set(x0 + 4, y0 + 4, steel[2])
    elif style == "white":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, white[5])
        c.set(x0 + 2, y0 + 2, white[6])
        c.set(x0 + 5, y0 + 5, white[2])
        c.set(x0 + 3, y0 + 3, steel[4])
        c.set(x0 + 4, y0 + 4, steel[3])
    elif style == "cream":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, cream[5])
        c.set(x0 + 2, y0 + 2, cream[6])
        c.set(x0 + 5, y0 + 5, cream[2])
        c.set(x0 + 3, y0 + 3, steel[5])
        c.set(x0 + 4, y0 + 4, steel[3])
    elif style == "alloy":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[5])
        c.set(x0 + 2, y0 + 2, white[6])
        c.set(x0 + 4, y0 + 2, kuro[1])
        c.set(x0 + 2, y0 + 4, kuro[1])
        c.set(x0 + 5, y0 + 5, steel[2])
        c.set(x0 + 3, y0 + 3, steel[3])


def draw_keitora_cab_right(c: Canvas, weathered: bool = False, roof_beacon: bool = False) -> None:
    """
    Shared 3/4 right-facing Japanese cab-over kei-truck cab (x=39..61, y=3..29).
    Features a 6px deep 3/4 cab roof plane (y=4..9), angled 3/4 front windshield slice,
    empty cab interior (NO people), round front headlight slice, yellow kei plate, and front wheel.
    """
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    white = P["kinari"] if weathered else P["white"]
    cwhite = P["stone"] if weathered else P["coolwhite"]
    orange = P["orange"]
    yellow = P["yellow"]
    earth = P["earth"]

    body_hi = white[5] if weathered else white[6]
    body_top = white[4] if weathered else white[5]
    body_mid = white[3] if weathered else white[4]
    body_lo = cwhite[3] if weathered else cwhite[2]
    body_out = cwhite[1] if weathered else cwhite[0]

    # Steel headache rack (torii guard bar) behind cab at x=39..40
    c.vline(39, 3, 17, steel[2])
    c.vline(40, 4, 17, steel[4])
    c.hline(39, 41, 3, steel[5])

    # Cab 3/4 roof plane (x=41..55, y=3..9 -> 6px deep top surface!)
    c.hline(41, 54, 3, body_out)
    c.fill_rect(41, 4, 55, 9, body_top)
    c.hline(42, 53, 4, body_hi)
    # Stamped keitora roof ribs
    c.hline(43, 52, 6, body_mid)
    c.hline(43, 53, 8, body_mid)
    # Crisp front-facing roof brow highlight
    c.hline(41, 56, 9, body_hi)
    c.vline(41, 4, 24, body_out)

    # Optional mini amber beacon on dump keitora
    if roof_beacon:
        c.fill_rect(47, 1, 50, 3, orange[4])
        c.set(48, 1, yellow[5])
        c.hline(47, 50, 3, kuro[2])

    # Angled 3/4 front windshield slice on nose (x=54..59, y=5..16)
    for dy, y in enumerate(range(5, 17)):
        rx = min(60, 55 + (dy + 1) // 2)
        c.set(rx, y, kuro[1])
        if rx - 1 >= 54:
            for gx in range(54, rx):
                c.set(gx, y, glass[3] if (gx + y) % 4 == 0 else glass[2])
    # Diagonal sky highlight on front windshield
    c.set(55, 8, glass[5])
    c.set(56, 9, glass[6])
    c.set(56, 11, glass[5])
    c.set(57, 12, glass[5])

    # White A-pillar separating side window and front 3/4 windshield
    c.vline(53, 6, 16, body_hi)
    c.vline(54, 10, 16, body_mid)

    # Side door window (x=43..52, y=11..16) — empty cab, zero people!
    c.hline(42, 53, 10, body_mid)
    c.stroke_rect(43, 11, 52, 16, kuro[1])
    c.fill_rect(44, 12, 51, 15, glass[1])
    # Steering wheel rim hint at right-front of window, empty dark seat back at left
    c.vline(44, 13, 15, kuro[2])
    c.set(50, 14, kuro[2])
    c.set(51, 15, kuro[1])
    # Crisp diagonal glass reflection bands
    c.set(46, 15, glass[4])
    c.set(47, 14, glass[5])
    c.set(48, 13, glass[6])
    c.set(49, 12, glass[5])
    c.set(49, 15, glass[3])
    c.set(50, 14, glass[4])

    # Black side mirror at front corner of door window
    c.fill_rect(52, 13, 53, 15, kuro[1])
    c.set(52, 13, kuro[3])

    # Lower cab door & front nose panel (x=42..60, y=17..24)
    c.fill_rect(42, 17, 60, 24, body_mid)
    c.hline(42, 59, 17, body_hi)  # Beltline highlight crease
    c.hline(42, 59, 23, body_lo)
    c.hline(42, 59, 24, body_out)
    c.vline(42, 11, 23, body_lo)  # Rear cab seam
    c.vline(53, 17, 23, body_lo)  # Front door seam

    # Door handle & amber side turn signal
    c.hline(44, 45, 19, kuro[1])
    c.set(55, 19, orange[4])

    # 3/4 Front nose fascia on right edge (x=57..61, y=16..25)
    c.vline(61, 17, 24, kuro[1])
    # Round kei headlight + amber corner blinker
    c.set(58, 18, orange[4])
    c.fill_rect(59, 18, 60, 20, P["coolwhite"][5])
    c.set(59, 19, yellow[5])
    # Dark front grille & lower bumper + yellow kei front plate
    c.hline(58, 60, 21, steel[1])
    c.fill_rect(57, 22, 60, 24, steel[2])
    c.fill_rect(59, 22, 60, 23, yellow[4])  # Yellow kei front license plate!
    c.set(60, 22, yellow[5])

    if weathered:
        # Subtle farm mud splatters along lower rocker & fender
        c.set(43, 23, earth[2])
        c.set(44, 24, earth[1])
        c.set(56, 23, earth[2])

    # Front wheel (x=46..53, y=22..29)
    draw_wheel_8(c, 46, 22, style="steel")


# ---------------------------------------------------------------------------
# 1. jp-j16-keitora-white-sd (4x2 = 64x32, Class B, truck-side)
# Iconic white Japanese kei-truck (keitora) mini pickup side-3/4 view with
# flat cab, drop-side bed and spare wheel underneath. NO people.
# ---------------------------------------------------------------------------
def gen_keitora_white_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cwhite = P["coolwhite"]
    asphalt = P["asphalt"]
    red = P["red"]
    orange = P["orange"]

    # Ground shadow (opaque dark asphalt under chassis)
    c.fill_rect(6, 28, 60, 30, asphalt[0])
    c.hline(5, 61, 29, asphalt[0])
    c.hline(7, 59, 27, asphalt[1])

    # Undercarriage chassis beam + spare wheel tucked horizontally/angled under bed!
    c.fill_rect(5, 23, 41, 24, kuro[1])
    c.hline(6, 40, 23, steel[1])
    # Spare wheel & steel cradle slung under bed (x=23..33, y=24..27)
    c.fill_rect(23, 24, 33, 26, kuro[1])
    c.hline(24, 32, 24, kuro[2])
    c.hline(24, 32, 27, kuro[0])
    c.hline(26, 30, 25, steel[4])  # Visible silver steel rim edge inside spare tire
    c.set(28, 25, kuro[1])
    c.vline(25, 23, 27, steel[2])  # Spare carrier strap
    c.vline(31, 23, 27, steel[2])
    # Tiny battery / muffler box behind cab (x=35..39, y=24..25)
    c.fill_rect(35, 24, 39, 25, steel[2])
    c.hline(35, 39, 24, steel[3])

    # Open 3/4 Drop-Side Pickup Bed (x=3..39, y=10..23)
    # Far-side upper bed rail (y=10..12)
    c.hline(5, 39, 10, cwhite[0])
    c.hline(5, 39, 11, white[5])
    c.hline(5, 38, 12, cwhite[2])
    # Visible 3/4 open steel cargo bed floor & inner longitudinal ribs (y=13..16)
    c.fill_rect(5, 13, 38, 16, steel[2])
    c.hline(6, 37, 14, steel[3])
    c.hline(6, 37, 16, steel[1])
    for rx in range(7, 37, 4):
        c.set(rx, 13, steel[3])
        c.set(rx + 1, 15, steel[3])
    # Inner rear wheel-housing hump inside bed floor
    c.fill_rect(12, 14, 18, 16, steel[3])
    c.hline(13, 17, 14, steel[4])

    # Near-side drop-gate exterior panel (x=3..39, y=17..22)
    c.hline(3, 39, 17, white[6])  # Crisp 3/4 top lip of near side gate
    c.fill_rect(3, 18, 39, 22, white[4])
    c.hline(4, 38, 19, cwhite[2])  # Corrugated horizontal press rib 1
    c.hline(4, 38, 20, white[5])
    c.hline(4, 38, 21, cwhite[2])  # Corrugated horizontal press rib 2
    c.hline(3, 39, 22, cwhite[1])
    # Tailgate left vertical edge & hinge latches + rope hooks
    c.vline(3, 11, 23, cwhite[0])
    c.vline(4, 12, 17, white[5])
    for lx in (4, 16, 27, 38):
        c.vline(lx, 17, 22, cwhite[3])
        c.set(lx, 18, steel[5])  # Gate latch handle
    for hx in (8, 14, 21, 31, 35):
        c.set(hx, 22, steel[4])  # Tiny tie-down rope hooks

    # Rear tail-light cluster & mudflap
    c.set(3, 23, red[4])
    c.set(4, 23, orange[4])
    c.set(3, 24, steel[4])
    c.fill_rect(6, 24, 7, 26, kuro[1])

    # Rear wheel (x=11..18, y=22..29) + right cab
    draw_wheel_8(c, 11, 22, style="steel")
    draw_keitora_cab_right(c, weathered=False)

    c.save("jp-j16-keitora-white-sd")


# ---------------------------------------------------------------------------
# 2. jp-j16-keitora-white-ns (3x3 = 48x48, Class A, truck-nose)
# Iconic white Japanese kei-truck (keitora) front-3/4 nose view with round
# headlights, yellow kei license plate and flat windshield. NO people.
# ---------------------------------------------------------------------------
def gen_keitora_white_ns() -> None:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    white = P["white"]
    cwhite = P["coolwhite"]
    yellow = P["yellow"]
    orange = P["orange"]
    asphalt = P["asphalt"]

    # Ground shadow (shifted slightly bottom-right for top-left sun)
    c.fill_rect(9, 44, 41, 46, asphalt[0])
    c.fill_rect(38, 17, 40, 45, asphalt[0])
    c.hline(10, 40, 43, asphalt[1])

    # 1. Rear open pickup cargo bed visible behind cab in 3/4 top-down (x=9..37, y=3..12)
    c.stroke_rect(9, 3, 37, 12, cwhite[0])
    c.hline(10, 36, 4, white[5])  # Rear tailgate top rim
    c.vline(10, 4, 12, white[5])  # Left drop-side rail top
    c.vline(36, 4, 12, white[4])  # Right drop-side rail top
    # Ribbed dark steel cargo bed floor
    c.fill_rect(11, 5, 35, 11, steel[2])
    for rx in range(13, 35, 3):
        c.vline(rx, 5, 10, steel[3])
    c.hline(11, 35, 11, steel[1])
    # Silver steel headache rack (torii bar) framing back of cab
    c.hline(10, 36, 11, steel[5])
    c.vline(11, 9, 12, steel[4])
    c.vline(35, 9, 12, steel[4])

    # 2. Strict vertical-walled Cab Body (x=8..38, y=12..42 — ZERO trapezoid!)
    c.stroke_rect(8, 12, 38, 42, cwhite[0])

    # Deep 9px 3/4 Cab Roof Plane (x=9..37, y=13..21)
    c.fill_rect(9, 13, 37, 21, white[5])
    c.fill_rect(9, 13, 28, 16, white[6])  # Top-left warm sun highlight
    # Stamped longitudinal roof ribs
    for rx in (14, 19, 27, 32):
        c.vline(rx, 14, 19, cwhite[3])
    c.hline(9, 37, 20, white[6])  # Crisp front roof brow highlight
    c.hline(9, 37, 21, cwhite[2])  # Rain gutter seam above windshield

    # Side mirrors projecting left (x=4..7) & right (x=39..42)
    c.fill_rect(4, 24, 6, 28, kuro[1])
    c.set(4, 24, kuro[3])
    c.hline(6, 8, 26, kuro[1])
    c.fill_rect(40, 24, 42, 28, kuro[0])
    c.set(40, 24, kuro[2])
    c.hline(38, 40, 26, kuro[1])

    # 3. Wide Flat Windshield (x=10..36, y=22..30) — ZERO people!
    c.vline(9, 22, 31, white[5])   # Left A-pillar
    c.vline(37, 22, 31, white[4])  # Right A-pillar
    c.stroke_rect(10, 22, 36, 30, kuro[1])
    c.fill_rect(11, 23, 35, 29, glass[1])
    c.fill_rect(11, 23, 35, 25, glass[2])
    # Empty dark cab seat headrests & right-hand-drive steering wheel rim
    c.fill_rect(13, 25, 18, 28, kuro[2])
    c.fill_rect(28, 25, 33, 28, kuro[2])
    c.hline(29, 32, 27, kuro[0])  # Steering wheel top arc
    # Rear-view mirror at top center
    c.fill_rect(22, 23, 24, 24, kuro[1])
    # Crisp twin diagonal sky reflection bands across glass
    for i in range(7):
        c.set(13 + i, 29 - i, glass[5])
        c.set(14 + i, 29 - i, glass[6])
    for i in range(6):
        c.set(22 + i, 29 - i, glass[4])
        c.set(23 + i, 29 - i, glass[5])
    # Twin black windshield wipers resting along bottom seal
    c.hline(12, 21, 29, kuro[0])
    c.set(16, 28, kuro[1])
    c.hline(24, 33, 29, kuro[0])
    c.set(28, 28, kuro[1])

    # 4. Front Flat-Nose Fascia, Round Headlights & Yellow Kei Plate (y=31..42)
    c.fill_rect(9, 31, 37, 38, white[4])
    c.hline(9, 37, 31, white[6])  # Cowl top highlight lip under windshield
    c.hline(10, 34, 32, white[5])
    c.vline(37, 32, 38, cwhite[2])

    # Silver central kei badge
    c.fill_rect(22, 33, 24, 34, steel[5])
    c.set(23, 33, white[6])

    # Iconic Round Headlights (left x=11..15, right x=31..35, y=34..38) + amber blinkers
    for hx in (11, 31):
        c.fill_rect(hx, 34, hx + 4, 38, steel[2])
        c.hline(hx + 1, hx + 3, 34, steel[5])
        c.hline(hx + 1, hx + 3, 38, steel[4])
        c.vline(hx, 35, 37, steel[5])
        c.vline(hx + 4, 35, 37, steel[4])
        c.fill_rect(hx + 1, 35, hx + 3, 37, cwhite[5])
        c.set(hx + 2, 35, white[6])
        c.set(hx + 2, 36, yellow[5])
    # Corner amber turn indicators
    c.fill_rect(9, 35, 10, 36, orange[4])
    c.set(9, 35, orange[5])
    c.fill_rect(36, 35, 37, 36, orange[4])

    # Center radiator grille slots (x=18..28, y=35..37)
    c.fill_rect(18, 35, 28, 37, cwhite[2])
    c.hline(19, 27, 35, kuro[1])
    c.hline(19, 27, 37, kuro[1])

    # Lower bumper & off-center bright yellow Japanese kei license plate (y=39..42)
    c.fill_rect(9, 39, 37, 42, white[3])
    c.hline(9, 37, 39, white[5])
    c.fill_rect(21, 40, 34, 41, kuro[1])  # Bumper air dam slot
    # Yellow kei plate (x=12..18, y=39..42)
    c.stroke_rect(12, 39, 18, 42, kuro[1])
    c.fill_rect(13, 40, 17, 41, yellow[4])
    c.set(13, 40, yellow[5])
    c.set(14, 41, kuro[2])
    c.set(16, 41, kuro[2])

    # 5. Front Tires & Undercarriage (y=41..46)
    c.fill_rect(15, 42, 31, 43, kuro[0])
    for tx in (9, 32):
        c.fill_rect(tx, 41, tx + 5, 45, kuro[1])
        c.vline(tx, 41, 45, kuro[2])
        c.vline(tx + 5, 41, 45, kuro[0])
        c.hline(tx + 1, tx + 4, 45, kuro[0])
        c.vline(tx + 2, 42, 44, kuro[0])  # Tire tread groove
        c.vline(tx + 4, 42, 44, kuro[0])

    c.save("jp-j16-keitora-white-ns")


# ---------------------------------------------------------------------------
# 3. jp-j16-keitora-veg-sd (4x2 = 64x32, Class B, truck-side)
# Rural white Japanese kei-truck loaded high with orange plastic mikan crates,
# green cabbages and a blue cargo tarp. NO people.
# ---------------------------------------------------------------------------
def gen_keitora_veg_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cwhite = P["coolwhite"]
    asphalt = P["asphalt"]
    orange = P["orange"]
    yellow = P["yellow"]
    foliage = P["foliage"]
    green = P["green"]
    blue = P["blue"]
    red = P["red"]
    straw = P["straw"]

    # Ground shadow & chassis
    c.fill_rect(5, 28, 60, 30, asphalt[0])
    c.hline(7, 59, 27, asphalt[1])
    c.fill_rect(5, 23, 41, 24, kuro[1])
    c.fill_rect(23, 24, 31, 25, steel[2])

    # High Farm Harvest Cargo Load in Bed (x=4..38, y=4..17)
    # A. Stacked orange plastic mikan crates against cab (x=24..38, y=4..16)
    for cx, cy in ((24, 9), (31, 9), (25, 4), (32, 4)):
        # Crate 3/4 top rim & bright orange mikan mandarins inside
        c.stroke_rect(cx, cy, cx + 6, cy + 6, orange[1])
        c.fill_rect(cx + 1, cy + 1, cx + 5, cy + 2, orange[4])
        c.set(cx + 2, cy + 1, yellow[4])  # Mikan fruit highlight
        c.set(cx + 4, cy + 2, orange[5])
        c.set(cx + 1, cy + 2, foliage[3])  # Tiny green mikan leaf
        # Crate front face with ventilation slots
        c.fill_rect(cx + 1, cy + 3, cx + 5, cy + 5, orange[3])
        c.hline(cx + 1, cx + 5, cy + 3, orange[5])
        c.set(cx + 2, cy + 4, orange[1])
        c.set(cx + 4, cy + 4, orange[1])

    # B. Mound of leafy green cabbages in harvest crate (x=14..24, y=5..16)
    c.fill_rect(14, 12, 23, 16, P["cedar"][3])
    c.hline(14, 23, 12, P["cedar"][5])
    cabbage_heads = [(15, 8), (19, 8), (17, 5), (21, 6), (14, 10), (20, 10)]
    for hx, hy in cabbage_heads:
        c.fill_rect(hx, hy, hx + 3, hy + 3, foliage[3])
        c.set(hx, hy, foliage[5])
        c.set(hx + 1, hy, green[5])
        c.set(hx + 1, hy + 1, foliage[6])
        c.set(hx + 3, hy + 2, foliage[1])
        c.set(hx + 2, hy + 3, foliage[2])

    # C. Blue waterproof vinyl cargo tarp draped over rear stack (x=4..15, y=7..19)
    # 3/4 top surface of tarp (y=7..11)
    c.fill_rect(5, 7, 15, 11, blue[4])
    c.hline(6, 14, 7, blue[2])
    c.hline(6, 13, 8, blue[5])
    c.set(8, 9, blue[5])
    c.set(11, 10, blue[3])
    # Front/side drape of tarp overhanging drop-gate (y=12..19)
    c.fill_rect(4, 12, 15, 18, blue[3])
    c.vline(4, 9, 18, blue[1])
    c.vline(15, 8, 17, blue[1])
    c.vline(7, 12, 18, blue[4])   # Tarp fold highlight
    c.vline(10, 13, 18, blue[2])  # Tarp fold crease
    c.vline(13, 12, 18, blue[4])
    c.hline(5, 14, 19, blue[1])

    # Drop-side bed exterior panel (partially overlapped by blue tarp on left)
    c.hline(16, 39, 17, white[6])
    c.fill_rect(3, 18, 39, 22, white[4])
    # Re-draw tarp lower overlap lip at x=4..14, y=18..19
    c.fill_rect(5, 17, 14, 18, blue[3])
    c.hline(5, 14, 19, blue[1])
    c.hline(15, 38, 19, cwhite[2])
    c.hline(15, 38, 20, white[5])
    c.hline(4, 38, 21, cwhite[2])
    c.hline(3, 39, 22, cwhite[1])
    c.vline(3, 12, 23, cwhite[0])
    for lx in (16, 27, 38):
        c.vline(lx, 17, 22, cwhite[3])

    # Yellow tie-down ropes criss-crossing tarp & crates down to bed hooks
    for rx in (7, 12, 20, 30):
        c.set(rx, 21, straw[4])
        c.set(rx, 20, straw[3])
    c.vline(8, 12, 21, yellow[4])
    c.vline(13, 11, 21, yellow[4])
    c.hline(16, 37, 11, yellow[3])  # Horizontal lashing rope securing crates

    # Tail light, mudflap, rear wheel & cab
    c.set(3, 23, red[4])
    c.set(4, 23, orange[4])
    c.fill_rect(6, 24, 7, 26, kuro[1])
    draw_wheel_8(c, 11, 22, style="steel")
    draw_keitora_cab_right(c, weathered=False)

    c.save("jp-j16-keitora-veg-sd")


# ---------------------------------------------------------------------------
# 4. jp-j16-keitora-farm-sd (4x2 = 64x32, Class B, truck-side)
# Weathered farm kei-truck carrying stacked golden rice-straw bales, bamboo
# poles and a small red cultivator in its open bed. NO people.
# ---------------------------------------------------------------------------
def gen_keitora_farm_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    kinari = P["kinari"]
    stone = P["stone"]
    straw = P["straw"]
    yellow = P["yellow"]
    wood = P["wood"]
    moss = P["moss"]
    red = P["red"]
    orange = P["orange"]
    earth = P["earth"]
    asphalt = P["asphalt"]

    # Ground shadow & chassis
    c.fill_rect(5, 28, 60, 30, asphalt[0])
    c.hline(7, 59, 27, asphalt[1])
    c.fill_rect(5, 23, 41, 24, kuro[1])
    c.fill_rect(24, 24, 33, 25, earth[1])

    # Far-side bed wall & dark bed floor visible around cultivator
    c.hline(4, 39, 11, stone[1])
    c.hline(4, 38, 12, kinari[4])
    c.fill_rect(4, 13, 22, 16, steel[2])

    # A. Bundle of long green/tan bamboo poles resting on cab rack & extending past tailgate (x=1..40, y=3..7)
    for dx in range(1, 41):
        py = 3 + (40 - dx) // 13  # Gentle slope from cab rack (y=3) down to tailgate (y=6)
        c.set(dx, py, moss[4] if dx % 5 != 0 else moss[1])      # Top bamboo pole + dark node rings
        c.set(dx, py + 1, moss[3] if dx % 5 != 2 else moss[1])  # Second bamboo pole
        c.set(dx, py + 2, straw[3] if dx % 5 != 4 else wood[2]) # Seasoned tan bamboo pole
    # Red safety cloth tied at projecting rear tip of bamboo poles (x=1..2, y=7..9)
    c.fill_rect(1, 7, 2, 9, red[4])
    c.set(1, 7, red[5])

    # B. Stacked Golden Rice-Straw Bales against cab (x=22..38, y=6..16)
    bales = [(22, 11, 8, 6), (30, 11, 8, 6), (25, 6, 9, 5)]
    for bx, by, bw, bh in bales:
        c.stroke_rect(bx, by, bx + bw - 1, by + bh - 1, straw[0])
        # 3/4 golden top surface of straw bale
        c.fill_rect(bx + 1, by + 1, bx + bw - 2, by + 2, straw[4])
        c.hline(bx + 1, bx + bw - 3, by + 1, straw[5])
        # Textured front side of bale
        c.fill_rect(bx + 1, by + 3, bx + bw - 2, by + bh - 2, straw[3])
        for sx in range(bx + 2, bx + bw - 2, 2):
            c.set(sx, by + 3, yellow[3])
            c.set(sx, by + bh - 2, straw[2])
        # Dark hemp binding ropes around bale
        c.vline(bx + 2, by + 1, by + bh - 2, wood[2])
        c.vline(bx + bw - 3, by + 1, by + bh - 2, wood[2])

    # C. Small Red Petrol Rotary Cultivator (Mini Tiller) in rear half of bed (x=5..20, y=7..16)
    # Silver handlebars curving up-left (x=5..11, y=7..12)
    c.hline(5, 7, 7, kuro[1])  # Black rubber handle grips
    c.set(8, 8, steel[5])
    c.set(9, 9, steel[5])
    c.set(10, 10, steel[4])
    c.set(11, 11, steel[4])
    c.set(7, 9, steel[3])
    c.set(8, 10, steel[3])
    c.set(9, 11, steel[3])
    # Red 3/4 engine cowling + white top fuel tank (x=11..19, y=9..15)
    c.fill_rect(12, 9, 16, 10, P["white"][5])  # Fuel tank cap top
    c.set(14, 9, kuro[1])
    c.fill_rect(11, 11, 19, 15, red[3])
    c.hline(11, 18, 11, red[5])  # 3/4 red engine hood top plane!
    c.hline(12, 18, 12, red[4])
    c.stroke_rect(11, 11, 19, 15, red[1])
    c.fill_rect(14, 13, 16, 14, kuro[1])  # Recoil starter housing
    # Dark rotary tiller blades & mini wheel resting in bed (x=8..19, y=15..16)
    c.hline(8, 19, 16, steel[1])
    c.set(9, 15, steel[4])
    c.set(11, 15, steel[4])

    # Weathered drop-side bed panel (x=3..39, y=17..22)
    c.hline(3, 39, 17, kinari[5])
    c.fill_rect(3, 18, 39, 22, kinari[3])
    c.hline(4, 38, 19, stone[3])
    c.hline(4, 38, 20, kinari[4])
    c.hline(4, 38, 21, stone[3])
    c.hline(3, 39, 22, stone[2])
    c.vline(3, 12, 23, stone[1])
    for lx in (4, 16, 27, 38):
        c.vline(lx, 17, 22, stone[3])
    # Mud specks along lower bed
    for mx in (7, 9, 20, 22, 34, 36):
        c.set(mx, 22, earth[1])
        c.set(mx + 1, 21, earth[2])

    # Tail light, mudflap, rear wheel & weathered cab
    c.set(3, 23, red[4])
    c.set(4, 23, orange[4])
    c.fill_rect(6, 24, 7, 26, kuro[1])
    draw_wheel_8(c, 11, 22, style="steel")
    draw_keitora_cab_right(c, weathered=True)

    c.save("jp-j16-keitora-farm-sd")


# ---------------------------------------------------------------------------
# 5. jp-j16-keitora-dump-sd (4x2 = 64x32, Class B, truck-side)
# Compact rural construction white-and-grey kei dump truck carrying grey
# crushed gravel and an orange shovel in its steel bed. NO people.
# ---------------------------------------------------------------------------
def gen_keitora_dump_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    concrete = P["concrete"]
    orange = P["orange"]
    cedar = P["cedar"]
    red = P["red"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.fill_rect(5, 28, 60, 30, asphalt[0])
    c.hline(7, 59, 27, asphalt[1])

    # Heavy dark hydraulic dump sub-frame & hydraulic cylinder under bed (x=5..41, y=22..25)
    c.fill_rect(5, 23, 41, 24, kuro[1])
    c.hline(6, 40, 22, kuro[2])
    c.fill_rect(25, 24, 34, 26, steel[1])  # Hydraulic hoist housing
    c.hline(27, 32, 25, steel[4])          # Shiny hydraulic ram rod

    # A. Mound of Grey Crushed Gravel heaped in 3/4 view above dump box (x=5..36, y=7..15)
    for gy in range(7, 16):
        pad = max(0, (12 - gy) * 2)
        gx1 = 5 + pad
        gx2 = 36 - pad // 2
        for gx in range(gx1, gx2 + 1):
            # Multi-faceted crushed rock clusters (top-left lit, bottom-right shaded)
            hval = (gx * 7 + gy * 13) % 11
            if gy <= 9 and hval < 5:
                tone = ibushi[6]
            elif gy <= 11 and hval < 7:
                tone = concrete[4]
            elif hval in (0, 4):
                tone = ibushi[5]
            elif hval in (1, 8):
                tone = ibushi[2]
            else:
                tone = concrete[3]
            c.set(gx, gy, tone)
    # Crisp dark stone outline along upper silhouette of gravel heap
    for gx in range(11, 34):
        for gy in range(6, 14):
            if c.img.getpixel((gx, gy))[3] == 255 and c.img.getpixel((gx, gy - 1))[3] == 0:
                c.set(gx, gy, ibushi[2])
                break

    # B. Bright Orange Construction Shovel stuck diagonally in gravel (x=13..24, y=2..12)
    # Orange D-grip handle at top-left (x=13..15, y=2..4)
    c.fill_rect(13, 2, 15, 4, orange[4])
    c.set(13, 2, orange[5])
    c.set(14, 3, kuro[1])
    # Wooden shaft sloping down-right (x=16..19, y=5..8)
    for i in range(4):
        c.set(16 + i, 5 + i, cedar[5])
        c.set(15 + i, 5 + i, cedar[1])
    # Tapered vivid-orange steel scoop blade embedded into gravel (x=19..24, y=8..12)
    c.vline(19, 9, 11, orange[1])
    c.fill_rect(20, 8, 23, 11, orange[4])
    c.hline(20, 22, 8, orange[5])
    c.vline(24, 9, 11, orange[2])
    c.hline(20, 23, 12, steel[2])

    # C. Heavy Ribbed Grey Steel Kei Dump Box (x=3..38, y=5..22, 1px gap from cab at x=39!)
    # Tall steel cab-protector shield at right end of dump bed (x=37..38, y=5..15)
    c.vline(37, 5, 15, steel[5])
    c.vline(38, 5, 22, steel[2])
    c.hline(35, 38, 5, steel[5])
    # Thick steel top rail of dump bed (y=14..15)
    c.hline(3, 37, 14, steel[2])
    c.hline(3, 37, 15, steel[5])
    # Side wall with external vertical reinforcement ribs (y=16..22)
    c.fill_rect(3, 16, 37, 21, ibushi[4])
    c.hline(4, 36, 16, ibushi[3])
    c.hline(3, 38, 22, steel[1])
    # Top-hinged dump tailgate on left (x=3..4)
    c.vline(3, 13, 22, steel[1])
    c.vline(4, 14, 21, steel[5])
    # Vertical steel buttress ribs along dump body
    for rx in (10, 17, 24, 31):
        c.vline(rx, 16, 21, steel[5])
        c.vline(rx + 1, 16, 21, steel[2])

    # Tail light, mudflap, rear wheel & white construction cab
    c.set(3, 23, red[4])
    c.set(4, 23, orange[4])
    c.fill_rect(6, 24, 7, 26, kuro[1])
    draw_wheel_8(c, 11, 22, style="steel")
    draw_keitora_cab_right(c, weathered=False, roof_beacon=True)

    c.save("jp-j16-keitora-dump-sd")


# ---------------------------------------------------------------------------
# 6. jp-j16-keiban-courier-sd (4x2 = 64x32, Class B, car-side)
# Classic boxy silver-and-green Japanese parcel-delivery kei-van (keiban)
# with sliding side door and roof cargo rack. NO people.
# ---------------------------------------------------------------------------
def gen_keiban_courier_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cwhite = P["coolwhite"]
    white = P["white"]
    green = P["green"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    cedar = P["cedar"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.fill_rect(6, 28, 60, 30, asphalt[0])
    c.hline(7, 59, 27, asphalt[1])

    # 1. Deep 7px 3/4 High-Roof Van Top Plane (x=6..54, y=4..10)
    c.hline(7, 52, 4, steel[2])
    c.fill_rect(6, 5, 54, 10, cwhite[4])
    c.hline(7, 52, 5, cwhite[5])
    # Longitudinal roof stamping ribs
    c.hline(8, 51, 7, cwhite[3])
    c.hline(8, 52, 9, cwhite[3])
    c.hline(5, 55, 10, white[6])  # Crisp front-facing roof brow

    # Steel Roof Cargo Rack (x=9..48, y=2..6) + 1 neat strapped parcel box at rear (x=11..20, y=1..5)
    c.hline(9, 48, 3, steel[2])
    c.hline(9, 48, 4, steel[5])
    for post_x in (10, 23, 35, 47):
        c.vline(post_x, 3, 6, kuro[1])
    # Cardboard parcel box in 3/4 view strapped onto rear of roof rack
    c.stroke_rect(12, 1, 20, 5, cedar[1])
    c.fill_rect(13, 2, 19, 3, cedar[5])  # 3/4 top of parcel box
    c.fill_rect(13, 4, 19, 4, cedar[3])  # Front face of parcel box
    c.hline(15, 17, 2, green[4])         # Green courier packing tape

    # 2. Angled 3/4 Front Windshield & Short Boxy Nose (x=52..60, y=6..25)
    for dy, y in enumerate(range(6, 17)):
        rx = min(60, 54 + (dy + 1) // 2)
        c.set(rx, y, kuro[1])
        for gx in range(53, rx):
            c.set(gx, y, glass[3] if (gx + y) % 4 == 0 else glass[2])
    c.set(55, 9, glass[6])
    c.set(56, 10, glass[5])
    c.vline(52, 6, 16, cwhite[5])  # Front A-pillar

    # 3. Van Side Windows (y=11..16) — rear cargo protection bars, ZERO people!
    c.fill_rect(5, 11, 53, 16, cwhite[4])
    c.vline(4, 10, 24, steel[1])
    # Rear cargo window (x=7..22, y=11..16) with silver protective bars inside
    c.stroke_rect(7, 11, 22, 16, kuro[1])
    c.fill_rect(8, 12, 21, 15, glass[1])
    c.hline(8, 21, 13, steel[4])  # Interior window guard bar
    c.hline(8, 21, 15, steel[3])
    c.set(11, 14, glass[4])
    c.set(12, 13, glass[5])
    c.set(13, 12, glass[6])
    # Middle sliding-door window (x=25..38, y=11..16)
    c.stroke_rect(25, 11, 38, 16, kuro[1])
    c.fill_rect(26, 12, 37, 15, glass[1])
    for i in range(4):
        c.set(29 + i, 15 - i, glass[5])
        c.set(30 + i, 15 - i, glass[4])
    # Front cab door window (x=41..51, y=11..16)
    c.stroke_rect(41, 11, 51, 16, kuro[1])
    c.fill_rect(42, 12, 50, 15, glass[1])
    c.vline(42, 13, 15, kuro[2])  # Empty dark seat back
    for i in range(4):
        c.set(45 + i, 15 - i, glass[5])
    c.fill_rect(50, 13, 51, 15, kuro[1])  # Side mirror

    # 4. Silver-and-Green Two-Tone Courier Body & Sliding Door Track (y=17..25)
    # Upper silver belt (y=17..19)
    c.fill_rect(5, 17, 60, 19, cwhite[4])
    c.hline(5, 59, 17, white[6])
    # Bold emerald-green courier livery lower body (y=20..24) + yellow oval parcel badge
    c.fill_rect(5, 20, 60, 24, green[2])
    c.hline(5, 59, 20, green[4])  # Bright green pinstripe highlight
    c.hline(5, 59, 24, green[0])
    # Yellow oval courier logo badge on sliding door (x=30..34, y=20..21) & front door
    c.fill_rect(30, 20, 34, 21, yellow[4])
    c.set(31, 20, yellow[5])
    c.set(32, 21, kuro[1])
    # Sliding door rail groove (x=7..24, y=18) & vertical door seams (x=24, x=39, x=52)
    c.hline(7, 24, 18, steel[1])
    c.vline(24, 11, 24, steel[1])
    c.vline(39, 11, 24, steel[1])
    c.vline(52, 17, 24, steel[1])
    # Door handles
    c.vline(37, 18, 19, kuro[1])
    c.hline(42, 43, 18, kuro[1])

    # Rear vertical tail-lamp cluster & front 3/4 headlight + kei plate
    c.vline(4, 16, 19, red[4])
    c.set(4, 20, orange[4])
    c.vline(60, 17, 24, kuro[1])
    c.fill_rect(58, 18, 59, 20, cwhite[5])
    c.set(57, 18, orange[4])
    c.fill_rect(57, 22, 60, 24, kuro[1])
    c.fill_rect(59, 22, 60, 23, yellow[4])  # Commercial kei yellow plate accent

    # Wheels (x=11..18, x=45..52, y=22..29)
    draw_wheel_8(c, 11, 22, style="alloy")
    draw_wheel_8(c, 45, 22, style="alloy")

    c.save("jp-j16-keiban-courier-sd")


# ---------------------------------------------------------------------------
# 7. jp-j16-keiban-bakery-sd (4x2 = 64x32, Class B, car-side)
# Retro pastel-cream and mint Japanese mobile bakery and coffee kei-van with
# open flip-up serving hatch and striped awning. NO people.
# ---------------------------------------------------------------------------
def gen_keiban_bakery_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cream = P["cream"]
    teal = P["teal"]
    wood = P["wood"]
    cedar = P["cedar"]
    glass = P["glass"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    white = P["white"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.fill_rect(4, 28, 59, 30, asphalt[0])
    c.hline(6, 58, 27, asphalt[1])

    # Facing LEFT: Cute retro VW/Sambar-inspired kei-van nose on left (x=3..21), bakery counter on right (x=22..59)
    # 1. Deep 7px 3/4 Pastel-Cream Roof Plane (x=9..57, y=4..10)
    c.hline(10, 56, 4, cream[1])
    c.fill_rect(9, 5, 57, 10, cream[5])
    c.hline(10, 55, 5, cream[6])
    c.hline(11, 55, 7, cream[4])
    c.hline(8, 58, 10, cream[6])  # Crisp 3/4 roof front brow

    # Cute Wooden Rooftop Bakery/Coffee Menu Signboard (x=31..45, y=1..5)
    c.stroke_rect(31, 1, 45, 5, wood[2])
    c.fill_rect(32, 2, 44, 4, cream[6])
    # Tiny pixel coffee cup + golden croissant icon on roof sign
    c.fill_rect(34, 2, 36, 4, wood[4])
    c.set(35, 2, white[6])
    c.fill_rect(39, 2, 42, 3, orange[4])
    c.set(40, 2, yellow[5])

    # 2. Retro Left-Facing Cab & 3/4 Windshield (x=3..22, y=6..25)
    for dy, y in enumerate(range(6, 17)):
        lx = max(3, 9 - (dy + 1) // 2)
        c.set(lx, y, cream[0])
        for gx in range(lx + 1, 11):
            c.set(gx, y, glass[3] if (gx + y) % 4 == 0 else glass[2])
    c.set(7, 9, glass[6])
    c.set(8, 10, glass[5])
    c.vline(11, 6, 16, cream[6])  # A-pillar

    # Front cab door window (x=12..21, y=11..16) — ZERO people!
    c.fill_rect(11, 11, 22, 17, cream[5])
    c.stroke_rect(12, 11, 20, 16, kuro[1])
    c.fill_rect(13, 12, 19, 15, glass[1])
    c.vline(19, 13, 15, kuro[2])  # Empty seat headrest
    c.set(15, 14, glass[5])
    c.set(16, 13, glass[6])
    c.fill_rect(12, 14, 13, 15, cream[6])  # Cute cream side mirror

    # 3. Open Flip-Up Serving Hatch & Mint-Cream Striped Awning (x=23..53, y=7..12)
    # Upward-angled striped awning projecting out over counter
    for ax in range(23, 54):
        stripe_mint = ((ax - 23) // 3) % 2 == 0
        c_top = teal[5] if stripe_mint else cream[6]
        c_mid = teal[4] if stripe_mint else cream[5]
        c_bot = teal[3] if stripe_mint else cream[3]
        c.set(ax, 8, teal[1] if stripe_mint else cream[1])
        c.set(ax, 9, c_top)
        c.set(ax, 10, c_mid)
        c.set(ax, 11, c_mid)
        # Scalloped valance fringe at y=12
        if ax % 2 == 0:
            c.set(ax, 12, c_bot)
    # Silver gas-strut props on left & right of open hatch
    c.vline(24, 12, 16, steel[4])
    c.vline(52, 12, 16, steel[4])

    # Cozy Illuminated Unmanned Bakery & Coffee Interior Counter (x=25..51, y=12..17)
    c.fill_rect(25, 12, 51, 17, wood[2])
    # Warm pendant ceiling glow dots
    c.set(31, 13, yellow[5])
    c.set(44, 13, yellow[5])
    # Silver espresso machine & stacked white coffee cups on left (x=26..32, y=14..17)
    c.fill_rect(26, 14, 30, 17, steel[4])
    c.hline(26, 30, 14, steel[6])
    c.set(28, 16, kuro[1])
    c.fill_rect(31, 15, 32, 17, white[6])
    # Golden baked bread, melonpan & croissants on wooden trays (x=35..50, y=15..17)
    c.hline(34, 50, 17, cedar[3])
    for bx, col_hi, col_lo in ((35, yellow[4], orange[3]), (39, orange[4], cedar[4]), (43, yellow[5], orange[4]), (47, orange[4], wood[4])):
        c.fill_rect(bx, 15, bx + 2, 16, col_lo)
        c.set(bx + 1, 15, col_hi)

    # Projecting 3/4 Wooden Serving Shelf under window (x=23..53, y=18..19)
    c.hline(23, 53, 18, cedar[6])  # Bright 3/4 shelf top surface
    c.hline(23, 53, 19, wood[3])   # Shelf front edge
    c.hline(24, 52, 20, teal[2])   # Cast shadow under shelf

    # Rear cream corner pillar (x=54..58, y=11..17)
    c.fill_rect(54, 11, 58, 17, cream[4])
    c.vline(58, 10, 24, teal[1])

    # 4. Pastel-Mint Lower Van Body & Retro Front Apron (x=3..58, y=17..25)
    c.fill_rect(3, 18, 22, 24, teal[4])
    c.fill_rect(23, 21, 58, 24, teal[4])
    c.fill_rect(54, 18, 57, 20, teal[4])
    # Crisp cream horizontal molding trim stripe
    c.hline(4, 22, 18, cream[6])
    c.hline(54, 57, 18, cream[5])
    c.hline(4, 57, 24, teal[1])
    c.vline(22, 11, 24, teal[2])  # Cab door seam
    c.hline(19, 20, 19, steel[5]) # Chrome door handle

    # Cute round retro front headlight & yellow kei front plate on left nose (x=3..6)
    c.vline(3, 17, 24, teal[1])
    c.fill_rect(4, 19, 5, 21, white[6])
    c.set(6, 20, orange[4])
    c.fill_rect(3, 22, 4, 23, yellow[4])  # Yellow kei front plate!
    # Rear red tail lamp at x=58
    c.vline(58, 19, 21, red[4])

    # Retro cream-hubcap wheels (x=9..16, x=45..52, y=22..29)
    draw_wheel_8(c, 9, 22, style="cream")
    draw_wheel_8(c, 45, 22, style="cream")

    c.save("jp-j16-keiban-bakery-sd")


# ---------------------------------------------------------------------------
# 8. jp-j16-keicar-boxy-yl (3x2 = 48x32, Class B, car-side)
# Cute boxy yellow Japanese tall-wagon kei-car with large square windows,
# sliding door line and yellow kei license plates. NO people.
# ---------------------------------------------------------------------------
def gen_keicar_boxy_yl() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    yellow = P["yellow"]
    glass = P["glass"]
    cwhite = P["coolwhite"]
    white = P["white"]
    red = P["red"]
    orange = P["orange"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.fill_rect(4, 28, 44, 30, asphalt[0])
    c.hline(6, 43, 27, asphalt[1])

    # Short black roof antenna at rear-left of roof
    c.set(8, 2, kuro[1])
    c.set(7, 3, kuro[1])

    # 1. Deep 7px 3/4 Yellow Tall-Wagon Roof Plane (x=5..37, y=4..10)
    c.hline(6, 36, 4, yellow[1])
    c.fill_rect(5, 5, 37, 10, yellow[4])
    c.hline(6, 35, 5, yellow[5])
    c.hline(7, 35, 7, yellow[3])  # Stamped roof rib
    c.hline(4, 38, 10, yellow[5]) # Crisp front-facing roof brow

    # 2. Tall Square Blacked-Out Greenhouse + 3/4 Front Windshield (y=7..17)
    for dy, y in enumerate(range(7, 17)):
        rx = min(41, 38 + (dy + 1) // 3)
        c.set(rx, y, kuro[1])
        for gx in range(38, rx):
            c.set(gx, y, glass[3] if (gx + y) % 3 == 0 else glass[2])
    c.set(39, 10, glass[6])
    c.vline(37, 6, 16, yellow[5])  # Front A-pillar

    # Blacked-out pillar band (x=5..36, y=11..17) with 3 crisp square windows — ZERO people!
    c.fill_rect(5, 11, 36, 17, kuro[1])
    c.vline(4, 11, 17, yellow[3])  # Rear D-pillar trim
    # Rear LED vertical tail-lamp bar (N-BOX signature, x=3, y=12..18)
    c.vline(3, 12, 16, red[4])
    c.vline(3, 17, 18, cwhite[5])

    windows = [(6, 14), (17, 25), (28, 35)]
    for wx1, wx2 in windows:
        c.fill_rect(wx1, 12, wx2, 16, glass[1])
        c.hline(wx1, wx2, 12, glass[2])
        # Diagonal sky reflection streak
        c.set(wx1 + 2, 15, glass[4])
        c.set(wx1 + 3, 14, glass[5])
        c.set(wx1 + 4, 13, glass[6])
    # Side mirror at front corner
    c.fill_rect(35, 14, 36, 16, yellow[4])
    c.set(36, 15, kuro[1])

    # 3. Short Flat 3/4 Hood Top Plane & Boxy Vertical Nose (x=38..45, y=16..25)
    c.fill_rect(38, 16, 44, 18, yellow[5])  # 3px 3/4 hood top plane!
    c.hline(39, 43, 16, white[6])
    c.vline(45, 18, 24, kuro[1])
    # Square LED headlight + chrome grille bar
    c.fill_rect(43, 18, 44, 20, white[6])
    c.set(42, 19, orange[4])
    c.hline(41, 44, 21, steel[4])

    # 4. Yellow Boxy Body, Sliding Door Seam & Front/Rear Yellow Kei Plates (x=3..44, y=18..24)
    c.fill_rect(4, 18, 44, 24, yellow[4])
    c.hline(4, 43, 18, yellow[5])  # Shoulder highlight crease
    c.hline(4, 43, 23, yellow[3])
    c.hline(4, 44, 24, yellow[1])
    c.vline(3, 19, 24, yellow[1])

    # Sliding door horizontal rail track (x=6..16, y=19) & vertical door seams (x=16, x=26, x=36)
    c.hline(6, 16, 19, kuro[1])
    c.vline(16, 18, 23, yellow[2])
    c.vline(26, 18, 23, yellow[2])
    c.vline(36, 18, 23, yellow[2])
    # Twin black horizontal pull handles flanking B-pillar
    c.hline(23, 24, 19, kuro[1])
    c.hline(28, 29, 19, kuro[1])

    # Rear & Front yellow kei license plates!
    c.fill_rect(3, 21, 4, 22, yellow[5])
    c.set(3, 22, kuro[1])
    c.fill_rect(44, 22, 45, 23, yellow[5])
    c.set(45, 23, kuro[1])

    # Compact city alloy wheels (x=6..13, x=32..39, y=22..29)
    draw_wheel_8(c, 6, 22, style="alloy")
    draw_wheel_8(c, 32, 22, style="alloy")

    c.save("jp-j16-keicar-boxy-yl")


# ---------------------------------------------------------------------------
# 9. jp-j16-keicar-boxy-mn (3x2 = 48x32, Class B, car-side)
# Cute boxy pastel-mint Japanese compact kei-car side-3/4 view with crisp
# white contrast roof and tidy city wheels. NO people.
# ---------------------------------------------------------------------------
def gen_keicar_boxy_mn() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    teal = P["teal"]
    white = P["white"]
    cwhite = P["coolwhite"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.fill_rect(4, 28, 44, 30, asphalt[0])
    c.hline(5, 43, 27, asphalt[1])

    # Facing LEFT: Cute Suzuki Lapin / Move Canbus two-tone pastel-mint & white-roof kei-car
    # 1. Crisp White Contrast 3/4 Roof Plane (x=11..42, y=5..11 — 7px deep!)
    c.hline(12, 41, 5, cwhite[1])
    c.fill_rect(11, 6, 42, 11, white[5])
    c.fill_rect(12, 6, 36, 8, white[6])  # Bright top-left sunlit white roof
    c.hline(13, 40, 9, cwhite[3])        # Subtle roof contour seam
    c.hline(10, 43, 11, white[6])        # Crisp white contrast roof brow!

    # 2. Angled 3/4 Front Windshield on Left + Side Windows (y=8..17) — ZERO people!
    for dy, y in enumerate(range(8, 17)):
        lx = max(7, 10 - (dy + 1) // 3)
        c.set(lx, y, kuro[1])
        for gx in range(lx + 1, 11):
            c.set(gx, y, glass[3] if (gx + y) % 3 == 0 else glass[2])
    c.set(9, 10, glass[6])
    c.vline(11, 7, 16, white[6])  # Crisp white A-pillar

    # Side window band (x=12..43, y=12..17)
    c.fill_rect(12, 12, 43, 17, teal[4])
    c.vline(43, 12, 17, teal[2])
    # Front door window (x=13..24) & rear window (x=27..40)
    for wx1, wx2 in ((13, 24), (27, 40)):
        c.stroke_rect(wx1, 12, wx2, 16, kuro[1])
        c.fill_rect(wx1 + 1, 13, wx2 - 1, 15, glass[1])
        c.set(wx1 + 3, 15, glass[4])
        c.set(wx1 + 4, 14, glass[5])
        c.set(wx1 + 5, 13, glass[6])
    # Cute white round side mirror at x=12..13, y=15..16
    c.fill_rect(12, 15, 13, 16, white[6])
    c.set(12, 16, cwhite[2])

    # 3. Sculpted 3/4 Pastel-Mint Hood Top Plane & Cute Nose (x=3..10, y=16..24)
    c.fill_rect(4, 16, 10, 18, teal[5])  # 3px 3/4 mint hood top surface!
    c.hline(5, 9, 16, white[6])          # Specular highlight along hood ridge
    c.vline(3, 18, 24, teal[1])
    # Round chrome headlight on left nose
    c.fill_rect(4, 18, 5, 20, white[6])
    c.set(6, 19, steel[5])
    c.set(6, 20, orange[4])

    # 4. Pastel-Mint Lower Body with Crisp White Beltline Stripe (x=3..44, y=18..24)
    c.fill_rect(4, 18, 43, 24, teal[4])
    c.hline(6, 43, 18, teal[5])   # Upper mint highlight
    c.hline(7, 42, 20, white[5])  # Signature retro white two-tone side molding stripe!
    c.hline(4, 43, 23, teal[3])
    c.hline(4, 43, 24, teal[1])
    c.vline(44, 17, 24, teal[1])

    # Door seams & chrome pull handles
    c.vline(25, 12, 23, teal[2])
    c.vline(12, 17, 23, teal[2])
    c.hline(21, 22, 19, steel[6])
    c.hline(36, 37, 19, steel[6])

    # Front yellow kei plate (x=3..4, y=22..23) & rear retro red tail lamp (x=43..44, y=19..21)
    c.fill_rect(3, 22, 4, 23, yellow[4])
    c.set(3, 22, yellow[5])
    c.fill_rect(43, 19, 44, 21, red[4])
    c.set(43, 19, white[6])

    # Tidy white-dish city wheels (x=7..14, x=32..39, y=22..29)
    draw_wheel_8(c, 7, 22, style="white")
    draw_wheel_8(c, 32, 22, style="white")

    c.save("jp-j16-keicar-boxy-mn")


# ---------------------------------------------------------------------------
# 10. jp-j16-keicar-nose-pk (2x3 = 32x48, Class A, car-nose)
# Compact pastel-pink Japanese city kei-car parked facing forward with round
# chrome headlights and yellow front plate. NO people.
# ---------------------------------------------------------------------------
def gen_keicar_nose_pk() -> None:
    c = Canvas(32, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    pink = P["pink"]
    white = P["white"]
    cwhite = P["coolwhite"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    asphalt = P["asphalt"]

    # Ground shadow (bottom-right offset for top-left warm light)
    c.fill_rect(5, 44, 29, 46, asphalt[0])
    c.fill_rect(28, 16, 29, 45, asphalt[0])
    c.hline(6, 28, 43, asphalt[1])

    # Strict vertical left/right body walls (x=3..27 -> 25px compact car-nose width, ZERO trapezoid!)
    c.stroke_rect(3, 5, 27, 42, pink[1])
    c.hline(4, 26, 4, pink[1])

    # 1. Deep 12px 3/4 Roof Plane (x=4..26, y=5..16)
    c.fill_rect(4, 5, 26, 16, pink[4])
    c.fill_rect(4, 5, 20, 10, pink[5])  # Warm top-left sunlit pastel-pink roof
    # Subtle stamped roof grooves
    c.vline(9, 6, 14, pink[3])
    c.vline(21, 6, 14, pink[3])
    c.hline(4, 26, 15, pink[5])         # Crisp bright front roof brow
    c.hline(4, 26, 16, white[6])        # Specular front roof edge highlight

    # Cute pastel-pink side mirrors sticking out at x=1..2 and x=28..29 (y=21..24)
    c.fill_rect(1, 21, 2, 23, pink[5])
    c.set(1, 24, pink[1])
    c.fill_rect(28, 21, 29, 23, pink[3])
    c.set(29, 24, pink[0])

    # 2. Wide Front Windshield (x=5..25, y=17..26) — ZERO people!
    c.vline(4, 17, 26, pink[5])   # Left A-pillar
    c.vline(26, 17, 26, pink[3])  # Right A-pillar
    c.stroke_rect(5, 17, 25, 26, kuro[1])
    c.fill_rect(6, 18, 24, 25, glass[1])
    c.fill_rect(6, 18, 24, 20, glass[2])
    # Empty dark interior seat headrests & right-hand steering wheel rim
    c.fill_rect(7, 21, 11, 24, kuro[2])
    c.fill_rect(19, 21, 23, 24, kuro[2])
    c.hline(19, 22, 23, kuro[0])  # Steering wheel arc
    c.fill_rect(14, 18, 16, 19, kuro[1])  # Rearview mirror
    # Crisp twin diagonal sky reflection bands
    for i in range(6):
        c.set(8 + i, 24 - i, glass[5])
        c.set(9 + i, 24 - i, glass[6])
    for i in range(5):
        c.set(16 + i, 24 - i, glass[4])
        c.set(17 + i, 24 - i, glass[5])
    # Wipers resting along y=25
    c.hline(7, 14, 25, kuro[0])
    c.hline(16, 23, 25, kuro[0])

    # 3. Sculpted 6px 3/4 Hood Top Plane (x=4..26, y=27..32)
    c.fill_rect(4, 27, 26, 32, pink[4])
    c.fill_rect(5, 27, 21, 30, pink[5])
    c.vline(8, 28, 31, pink[3])   # Left hood character crease
    c.vline(22, 28, 31, pink[3])  # Right hood character crease
    c.hline(4, 26, 32, white[6])  # Crisp front nose ridge highlight

    # 4. Cute Front Fascia, Round Chrome Headlights & Yellow Front Kei Plate (y=33..42)
    c.fill_rect(4, 33, 26, 42, pink[4])
    c.vline(26, 33, 41, pink[2])
    c.hline(4, 26, 42, pink[1])

    # Round Chrome Headlights (left x=5..9, right x=21..25, y=34..38)
    for hx in (5, 21):
        c.fill_rect(hx, 34, hx + 4, 38, steel[3])
        c.hline(hx + 1, hx + 3, 34, steel[6])
        c.hline(hx + 1, hx + 3, 38, steel[4])
        c.vline(hx, 35, 37, steel[6])
        c.vline(hx + 4, 35, 37, steel[4])
        c.fill_rect(hx + 1, 35, hx + 3, 37, cwhite[5])
        c.set(hx + 2, 35, white[6])
        c.set(hx + 2, 36, yellow[5])
    # Tiny amber blinker dots at outer cheeks
    c.set(4, 36, orange[4])
    c.set(26, 36, orange[4])

    # Silver central emblem + smiling chrome-trimmed front grille
    c.fill_rect(14, 35, 16, 35, steel[6])
    c.hline(11, 19, 37, white[5])
    c.hline(12, 18, 38, kuro[1])

    # Bright Yellow Front Kei License Plate (x=7..13, y=39..42) + lower air intake
    c.stroke_rect(7, 39, 13, 42, kuro[1])
    c.fill_rect(8, 40, 12, 41, yellow[4])
    c.set(8, 40, yellow[5])
    c.set(9, 41, kuro[2])
    c.set(11, 41, kuro[2])
    c.fill_rect(15, 40, 23, 41, kuro[1])  # Lower bumper grille slot

    # 5. Front City Tires & Undercarriage (y=41..45)
    c.fill_rect(9, 43, 21, 44, kuro[0])
    for tx in (4, 22):
        c.fill_rect(tx, 41, tx + 4, 45, kuro[1])
        c.vline(tx, 41, 45, kuro[2])
        c.vline(tx + 4, 41, 45, kuro[0])
        c.hline(tx + 1, tx + 3, 45, kuro[0])
        c.vline(tx + 2, 42, 44, kuro[0])

    c.save("jp-j16-keicar-nose-pk")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x upscale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j16-keitora-white-sd", 4, 2, "B"),
    ("jp-j16-keitora-white-ns", 3, 3, "A"),
    ("jp-j16-keitora-veg-sd", 4, 2, "B"),
    ("jp-j16-keitora-farm-sd", 4, 2, "B"),
    ("jp-j16-keitora-dump-sd", 4, 2, "B"),
    ("jp-j16-keiban-courier-sd", 4, 2, "B"),
    ("jp-j16-keiban-bakery-sd", 4, 2, "B"),
    ("jp-j16-keicar-boxy-yl", 3, 2, "B"),
    ("jp-j16-keicar-boxy-mn", 3, 2, "B"),
    ("jp-j16-keicar-nose-pk", 2, 3, "A"),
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
        "J16 Japanese Vehicles - Batch j16_b01 Keitora, Delivery Keiban & Boxy Keicar (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j16-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_keitora_white_sd()
    gen_keitora_white_ns()
    gen_keitora_veg_sd()
    gen_keitora_farm_sd()
    gen_keitora_dump_sd()
    gen_keiban_courier_sd()
    gen_keiban_bakery_sd()
    gen_keicar_boxy_yl()
    gen_keicar_boxy_mn()
    gen_keicar_nose_pk()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
