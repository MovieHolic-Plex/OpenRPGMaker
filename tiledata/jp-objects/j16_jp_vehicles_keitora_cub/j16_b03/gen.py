#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b03
(일본 택시·도심 세단·미니밴·버스 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (parked unmanned vehicles)
  - True 3/4 top-down orthographic perspective (clear roof/hood/trunk top planes)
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
    return {
        name: [hex_to_rgba(h) for h in hex_list]
        for name, hex_list in data["ramps"].items()
    }


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Binary-alpha integer pixel canvas strictly locked to fable-city.json."""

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
                assert c[:3] in ALLOWED_RGB, f"Color {c} not in fable-city.json"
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

    def save(self, stem: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{stem}.png")


# ---------------------------------------------------------------------------
# Reusable Vehicle Sub-Components (Wheels, Glass Glints, AC Pods)
# ---------------------------------------------------------------------------
def draw_wheel_8(c: Canvas, x0: int, y0: int, hub: str = "alloy") -> None:
    """8x8 round passenger-car tire with 1px dark wheel-well arch and hubcap."""
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]

    # Wheel-well cutout arch
    c.hline(x0 + 1, x0 + 6, y0 - 1, kuro[0])
    c.vline(x0 - 1, y0 + 1, y0 + 5, kuro[0])
    c.vline(x0 + 8, y0 + 1, y0 + 5, kuro[0])
    c.set(x0, y0, kuro[0])
    c.set(x0 + 7, y0, kuro[0])

    # Tire ring (rounded 8x8 octagon)
    c.fill_rect(x0 + 2, y0, x0 + 5, y0 + 7, kuro[1])
    c.fill_rect(x0 + 1, y0 + 1, x0 + 6, y0 + 6, kuro[1])
    c.fill_rect(x0, y0 + 2, x0 + 7, y0 + 5, kuro[1])
    # Top-left tire sheen & bottom contact shade
    c.hline(x0 + 2, x0 + 5, y0, kuro[2])
    c.set(x0 + 1, y0 + 1, kuro[2])
    c.hline(x0 + 2, x0 + 5, y0 + 7, kuro[0])
    c.set(x0 + 1, y0 + 6, kuro[0])
    c.set(x0 + 6, y0 + 6, kuro[0])

    # 4x4 hubcap / alloy rim
    if hub == "chrome":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[5])
        c.set(x0 + 2, y0 + 2, cw[5])
        c.set(x0 + 3, y0 + 2, steel[6])
        c.set(x0 + 4, y0 + 4, steel[3])
        c.set(x0 + 5, y0 + 5, steel[2])
    elif hub == "sport":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[2])
        c.set(x0 + 2, y0 + 2, steel[6])
        c.set(x0 + 5, y0 + 2, steel[5])
        c.set(x0 + 2, y0 + 5, steel[4])
        c.set(x0 + 5, y0 + 5, steel[4])
        c.set(x0 + 3, y0 + 3, cw[4])
    else:  # standard alloy
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[4])
        c.set(x0 + 2, y0 + 2, steel[6])
        c.set(x0 + 3, y0 + 2, steel[5])
        c.set(x0 + 2, y0 + 3, steel[5])
        c.set(x0 + 3, y0 + 4, steel[2])
        c.set(x0 + 4, y0 + 3, steel[2])
        c.set(x0 + 5, y0 + 5, steel[3])


def draw_wheel_bus(c: Canvas, x0: int, y0: int, size: int = 10) -> None:
    """Heavy transit bus tire (10x10 or 9x9) with recessed multi-lug steel drum."""
    kuro = P["kuro"]
    steel = P["steel"]

    if size == 10:
        c.hline(x0 + 2, x0 + 7, y0 - 1, kuro[0])
        c.vline(x0 - 1, y0 + 2, y0 + 6, kuro[0])
        c.vline(x0 + 10, y0 + 2, y0 + 6, kuro[0])
        c.set(x0, y0 + 1, kuro[0])
        c.set(x0 + 1, y0, kuro[0])
        c.set(x0 + 8, y0, kuro[0])
        c.set(x0 + 9, y0 + 1, kuro[0])

        c.fill_rect(x0 + 2, y0, x0 + 7, y0 + 9, kuro[1])
        c.fill_rect(x0 + 1, y0 + 1, x0 + 8, y0 + 8, kuro[1])
        c.fill_rect(x0, y0 + 2, x0 + 9, y0 + 7, kuro[1])
        c.hline(x0 + 3, x0 + 6, y0, kuro[2])
        c.hline(x0 + 2, x0 + 7, y0 + 9, kuro[0])

        # 6x6 steel wheel hub + lug ring
        c.fill_rect(x0 + 2, y0 + 2, x0 + 7, y0 + 7, steel[3])
        c.stroke_rect(x0 + 3, y0 + 3, x0 + 6, y0 + 6, steel[5])
        c.set(x0 + 3, y0 + 2, steel[5])
        c.set(x0 + 2, y0 + 3, steel[5])
        c.fill_rect(x0 + 4, y0 + 4, x0 + 5, y0 + 5, kuro[2])
        c.set(x0 + 4, y0 + 4, steel[4])
    else:  # 9x9 micro-bus wheel
        c.hline(x0 + 2, x0 + 6, y0 - 1, kuro[0])
        c.vline(x0 - 1, y0 + 2, y0 + 5, kuro[0])
        c.vline(x0 + 9, y0 + 2, y0 + 5, kuro[0])
        c.fill_rect(x0 + 2, y0, x0 + 6, y0 + 8, kuro[1])
        c.fill_rect(x0 + 1, y0 + 1, x0 + 7, y0 + 7, kuro[1])
        c.fill_rect(x0, y0 + 2, x0 + 8, y0 + 6, kuro[1])
        c.hline(x0 + 2, x0 + 6, y0, kuro[2])
        c.hline(x0 + 2, x0 + 6, y0 + 8, kuro[0])
        c.fill_rect(x0 + 2, y0 + 2, x0 + 6, y0 + 6, steel[4])
        c.fill_rect(x0 + 3, y0 + 3, x0 + 5, y0 + 5, steel[5])
        c.set(x0 + 4, y0 + 4, kuro[2])
        c.set(x0 + 2, y0 + 2, steel[6])


def add_window_glint(c: Canvas, x1: int, y1: int, x2: int, y2: int) -> None:
    """Fill dark automotive window and paint crisp diagonal sky reflection (zero people)."""
    glass = P["glass"]
    c.fill_rect(x1, y1, x2, y2, glass[1])
    c.hline(x1, x2, y1, glass[0])
    if y2 - y1 >= 3:
        c.hline(x1, x2, y2, glass[2])
    span = y2 - y1
    mid = x1 + max(1, (x2 - x1) // 3)
    for dy in range(span + 1):
        gx = mid - dy // 2
        if x1 <= gx <= x2:
            c.set(gx, y1 + dy, glass[5])
        if x1 <= gx + 1 <= x2:
            c.set(gx + 1, y1 + dy, glass[6] if dy < 2 else glass[4])
        if x1 <= gx + 3 <= x2 and dy > 0:
            c.set(gx + 3, y1 + dy, glass[3])


# ---------------------------------------------------------------------------
# 1. jp-j16-taxi-black-sd (4x2 = 64x32, Class B, car-side)
#    Classic glossy black Tokyo Crown Comfort Japanese taxi sedan with glowing
#    rooftop lantern sign, green license plate and fender mirrors. NO people.
# ---------------------------------------------------------------------------
def gen_taxi_black_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    tile = P["tile"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    green = P["green"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow (top-left light -> right-bottom shadow)
    c.fill_rect(5, 27, 60, 29, asphalt[0])
    c.hline(7, 61, 30, asphalt[0])

    # 3/4 Cabin Roof Top Plane (6px deep horizontal plane y=5..10)
    c.hline(19, 39, 4, kuro[0])
    c.fill_rect(18, 5, 39, 10, kuro[2])
    c.hline(19, 38, 5, kuro[4])  # top-left roof highlight
    c.hline(20, 37, 6, tile[2])  # glossy black lacquer sky reflection
    c.hline(20, 37, 7, kuro[3])
    c.hline(18, 39, 10, kuro[5])  # crisp front/side roof drip-rail highlight

    # Glowing Tokyo Rooftop Taxi Lantern (Andon)
    c.fill_rect(27, 2, 32, 4, yellow[4])
    c.fill_rect(28, 2, 31, 3, yellow[5])
    c.set(27, 2, orange[4])
    c.set(32, 2, orange[4])
    c.hline(27, 32, 5, kuro[0])  # roof mount base

    # Sloped 3/4 Rear Glass (x=13..17, y=6..14)
    for i, x in enumerate(range(13, 18)):
        yt = 10 - (i * 4) // 4
        c.vline(x, yt, 14, glass[2])
        c.set(x, yt, kuro[0])
    c.set(15, 9, glass[5])
    c.set(14, 11, glass[5])
    c.vline(17, 6, 15, kuro[1])  # C-pillar

    # Sloped 3/4 Front Windshield (x=40..46, y=6..15)
    for i, x in enumerate(range(40, 47)):
        yt = 5 + (i * 7) // 6
        c.vline(x, yt, 15, glass[1])
        c.set(x, yt, kuro[0])
        if yt + 1 <= 14:
            c.set(x, yt + 1, glass[5] if i in (2, 3) else glass[3])
        if yt + 2 <= 14 and i in (1, 2, 3):
            c.set(x, yt + 2, glass[6] if i == 2 else glass[4])
    # Red "空車" (Vacant) LED sign pixel in lower windshield corner (unmanned!)
    c.set(44, 14, red[4])
    c.set(45, 14, orange[4])

    # 3/4 Flat Trunk Deck Top Plane (x=4..13, y=12..15 -> 4px deep!)
    c.hline(5, 13, 11, kuro[0])
    c.fill_rect(4, 12, 13, 15, kuro[2])
    c.hline(5, 12, 12, kuro[4])
    c.hline(5, 12, 13, tile[1])
    c.hline(4, 13, 15, kuro[4])

    # 3/4 Long Flat Hood Top Plane (x=46..58, y=12..16 -> 5px deep!)
    c.hline(46, 57, 11, kuro[0])
    c.fill_rect(46, 12, 58, 16, kuro[2])
    c.hline(46, 57, 12, kuro[4])
    c.hline(47, 56, 13, tile[2])
    c.hline(47, 57, 14, kuro[3])
    c.hline(46, 58, 16, kuro[5])

    # Iconic Japanese Fender-Mounted Chrome Mirrors on Front Hood!
    c.set(54, 9, steel[6])
    c.set(55, 9, steel[4])
    c.set(54, 10, kuro[1])  # far fender mirror
    c.set(55, 14, steel[6])
    c.set(56, 14, steel[5])
    c.set(55, 15, steel[3])  # near fender mirror

    # Side Passenger & Driver Windows with Chrome Crown Comfort Frames
    c.stroke_rect(17, 11, 40, 16, steel[4])
    add_window_glint(c, 18, 12, 27, 15)
    add_window_glint(c, 30, 12, 39, 15)
    c.fill_rect(28, 11, 29, 16, kuro[1])  # B-pillar

    # Glossy Black Lower Bodywork (x=4..59, y=17..25)
    c.fill_rect(4, 17, 59, 25, kuro[1])
    c.hline(5, 58, 17, kuro[3])
    c.hline(5, 57, 18, kuro[2])
    c.hline(5, 57, 19, steel[5])  # classic Crown Comfort chrome beltline molding
    c.hline(5, 57, 20, kuro[2])
    c.hline(5, 58, 25, kuro[0])
    c.vline(3, 13, 25, kuro[0])
    c.vline(60, 14, 25, kuro[0])

    # Door seams, chrome handles & gold Tokyo taxi door emblem
    c.vline(17, 17, 24, kuro[0])
    c.vline(29, 17, 24, kuro[0])
    c.vline(41, 17, 24, kuro[0])
    c.hline(19, 20, 20, steel[6])  # rear door handle
    c.hline(31, 32, 20, steel[6])  # front door handle
    c.fill_rect(34, 21, 35, 22, yellow[4])  # taxi company crest

    # Rear Taillights & Chrome Rear Bumper (left)
    c.set(3, 16, orange[4])
    c.fill_rect(3, 17, 4, 19, red[3])
    c.set(3, 17, red[4])
    c.fill_rect(2, 23, 5, 24, steel[5])
    c.hline(2, 5, 25, kuro[0])

    # Front Headlight, Amber Corner Signal, Chrome Grille & Green Taxi Plate (right)
    c.fill_rect(57, 17, 58, 19, orange[4])  # corner amber turn signal
    c.fill_rect(59, 17, 60, 19, cw[5])  # headlamp
    c.vline(60, 15, 16, steel[5])  # chrome grille edge
    c.fill_rect(58, 23, 61, 24, steel[5])  # chrome front bumper
    c.fill_rect(59, 21, 61, 22, green[2])  # green commercial license plate
    c.set(60, 21, white[5])
    c.set(59, 22, green[4])

    # Classic Chrome-Hubcap Taxi Wheels
    draw_wheel_8(c, 11, 22, hub="chrome")
    draw_wheel_8(c, 44, 22, hub="chrome")

    c.save("jp-j16-taxi-black-sd")


# ---------------------------------------------------------------------------
# 2. jp-j16-taxi-green-sd (4x2 = 64x32, Class B, car-side)
#    Iconic bright yellow-and-green Tokyo retro Japanese taxi sedan with
#    checkered belt stripe and glowing roof andon sign. NO people.
# ---------------------------------------------------------------------------
def gen_taxi_green_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    red = P["red"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(5, 27, 60, 29, asphalt[0])
    c.hline(7, 61, 30, asphalt[0])

    # 3/4 Bright Yellow Cabin Roof Top Plane (6px deep y=5..10)
    c.hline(19, 39, 4, yellow[0])
    c.fill_rect(18, 5, 39, 10, yellow[4])
    c.hline(19, 38, 5, yellow[5])  # warm top-left highlight
    c.hline(19, 38, 6, yellow[5])
    c.hline(18, 39, 9, yellow[3])
    c.hline(18, 39, 10, yellow[2])  # roof gutter line

    # Retro Domed Football Roof Andon Sign
    c.fill_rect(26, 2, 33, 4, orange[4])
    c.fill_rect(27, 2, 32, 3, yellow[5])
    c.set(29, 2, white[6])
    c.hline(27, 32, 5, kuro[1])

    # Sloped Rear Window & Front Windshield
    for i, x in enumerate(range(13, 18)):
        yt = 10 - (i * 4) // 4
        c.vline(x, yt, 14, glass[2])
        c.set(x, yt, yellow[1])
    c.set(15, 9, glass[5])
    c.vline(17, 6, 15, yellow[3])  # yellow C-pillar

    for i, x in enumerate(range(40, 47)):
        yt = 5 + (i * 7) // 6
        c.vline(x, yt, 15, glass[1])
        c.set(x, yt, kuro[0])
        if yt + 1 <= 14:
            c.set(x, yt + 1, glass[5] if i in (2, 3) else glass[3])
        if yt + 2 <= 14 and i in (1, 2, 3):
            c.set(x, yt + 2, glass[6] if i == 2 else glass[4])
    c.set(44, 14, red[4])  # red vacant sign dot

    # 3/4 Yellow Trunk Top Plane (x=4..13, y=12..15)
    c.hline(5, 13, 11, yellow[0])
    c.fill_rect(4, 12, 13, 15, yellow[4])
    c.hline(5, 12, 12, yellow[5])
    c.hline(4, 13, 15, yellow[3])

    # 3/4 Yellow Hood Top Plane (x=46..58, y=12..16 -> 5px deep!)
    c.hline(46, 57, 11, yellow[0])
    c.fill_rect(46, 12, 58, 16, yellow[4])
    c.hline(46, 57, 12, yellow[5])
    c.hline(47, 56, 13, yellow[5])
    c.hline(46, 58, 16, yellow[3])

    # Classic Black/Chrome Fender Mirrors on Front Hood
    c.set(54, 9, kuro[2])
    c.set(55, 9, steel[5])
    c.set(54, 10, kuro[1])
    c.set(55, 14, kuro[2])
    c.set(56, 14, steel[6])
    c.set(55, 15, kuro[1])

    # Side Windows (unmanned with diagonal glass glints)
    c.stroke_rect(17, 11, 40, 16, kuro[1])
    add_window_glint(c, 18, 12, 27, 15)
    add_window_glint(c, 30, 12, 39, 15)
    c.fill_rect(28, 11, 29, 16, kuro[1])

    # Upper Yellow Shoulder + Iconic Checkered Belt Stripe + Vibrant Green Skirt!
    c.hline(4, 58, 17, yellow[4])
    for x in range(4, 58):
        blk = ((x - 4) // 2) % 2 == 0
        c.set(x, 18, white[6] if blk else kuro[0])
        c.set(x, 19, kuro[0] if blk else white[6])
    c.fill_rect(4, 20, 59, 24, green[3])
    c.hline(5, 58, 20, green[4])
    c.hline(5, 58, 24, green[2])
    c.hline(4, 59, 25, green[0])
    c.vline(3, 13, 25, green[0])
    c.vline(60, 14, 25, green[0])

    # Door seams & handles
    c.vline(17, 17, 24, green[1])
    c.vline(29, 17, 24, green[1])
    c.vline(41, 17, 24, green[1])
    c.hline(19, 20, 21, steel[5])
    c.hline(31, 32, 21, steel[5])

    # Taillights, Headlights, Chrome Bumpers & Green Taxi Plate
    c.set(3, 16, orange[4])
    c.fill_rect(3, 17, 4, 19, red[3])
    c.fill_rect(2, 23, 5, 24, steel[5])

    c.fill_rect(57, 17, 58, 19, orange[4])
    c.fill_rect(59, 17, 60, 19, cw[5])
    c.fill_rect(58, 23, 61, 24, steel[5])
    c.fill_rect(59, 21, 61, 22, green[2])
    c.set(60, 21, white[6])

    draw_wheel_8(c, 11, 22, hub="chrome")
    draw_wheel_8(c, 44, 22, hub="chrome")

    c.save("jp-j16-taxi-green-sd")


# ---------------------------------------------------------------------------
# 3. jp-j16-taxi-jpn-ns (3x3 = 48x48, Class A, car-nose)
#    Deep-indigo modern tall-roof Tokyo JPN Taxi front-3/4 view with round
#    retro headlights, glowing roof sign and green plate. NO people.
# ---------------------------------------------------------------------------
def gen_taxi_jpn_ns() -> None:
    c = Canvas(48, 48)
    navy = P["navy"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    red = P["red"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow (right-bottom)
    c.fill_rect(8, 43, 43, 45, asphalt[0])
    c.hline(10, 42, 46, asphalt[0])
    c.vline(41, 12, 45, asphalt[0])
    c.vline(42, 18, 45, asphalt[0])

    # Straight vertical orthographic body shell (x=7..40, NO trapezoid!)
    c.fill_rect(7, 6, 40, 43, navy[1])
    c.hline(9, 38, 5, navy[0])
    c.vline(7, 7, 42, navy[0])
    c.vline(40, 7, 42, navy[0])

    # Tall Boxy 3/4 Roof Top Plane (y=6..19 -> 14px deep!)
    c.fill_rect(8, 6, 39, 19, navy[3])
    c.fill_rect(9, 6, 34, 9, navy[4])  # warm top-left sheen
    c.hline(10, 31, 7, navy[5])
    c.fill_rect(36, 7, 39, 19, navy[2])  # right-side shade
    # Subtle longitudinal roof stamping ribs
    for rx in (14, 23, 32):
        c.vline(rx, 8, 17, navy[2])
        c.vline(rx + 1, 8, 17, navy[4])
    c.hline(8, 39, 19, navy[5])  # crisp front roof header highlight
    c.hline(8, 39, 20, navy[0])  # windshield upper seal

    # Glowing Rooftop Taxi Andon Sign mounted forward on 3/4 Roof Plane (above windshield)
    c.hline(20, 29, 18, navy[1])  # drop shadow on roof plane
    c.stroke_rect(19, 13, 28, 17, kuro[0])
    c.fill_rect(20, 14, 27, 16, yellow[4])
    c.fill_rect(21, 14, 26, 15, yellow[5])
    c.set(20, 14, orange[4])
    c.set(27, 14, orange[4])
    c.hline(20, 27, 17, kuro[1])

    # Tall Upright Panoramic Windshield (x=9..38, y=21..29 -> 9px tall)
    c.fill_rect(9, 21, 38, 29, glass[1])
    c.hline(9, 38, 21, glass[0])
    # Dual diagonal sky reflection bands (zero people inside!)
    for dy in range(8):
        for off, col in ((0, glass[5]), (1, glass[6]), (2, glass[4]), (9, glass[4]), (10, glass[5])):
            gx = 19 - dy + off
            if 9 <= gx <= 38:
                c.set(gx, 21 + dy, col)
    # Rearview mirror housing & twin dark wipers
    c.fill_rect(22, 21, 25, 22, kuro[1])
    c.hline(11, 21, 29, kuro[0])
    c.hline(25, 36, 29, kuro[0])
    # Glowing red/amber "空車" vacant taxi plate on passenger dash corner
    c.fill_rect(32, 27, 35, 28, red[3])
    c.set(33, 27, red[5])
    c.set(34, 27, orange[4])

    # Iconic JPN Taxi Fender/Door Side Mirrors protruding left & right
    c.fill_rect(4, 26, 6, 28, kuro[1])
    c.set(4, 26, kuro[3])
    c.fill_rect(41, 26, 43, 28, kuro[0])
    c.set(41, 26, kuro[2])

    # Sculpted 3/4 Hood Top Plane (x=8..39, y=30..35 -> 6px deep!)
    c.fill_rect(8, 30, 39, 35, navy[3])
    c.fill_rect(13, 30, 34, 34, navy[4])  # raised bonnet center
    c.vline(12, 30, 34, navy[2])
    c.vline(35, 30, 34, navy[1])
    c.hline(9, 38, 35, navy[5])  # front hood lip highlight

    # Upright JPN Taxi Front Fascia (y=36..42)
    c.fill_rect(8, 36, 39, 41, navy[2])
    # Lattice rectangular grille with silver surround
    c.stroke_rect(15, 36, 32, 41, steel[4])
    c.fill_rect(16, 37, 31, 40, kuro[1])
    for gx in range(17, 31, 3):
        c.set(gx, 38, steel[3])
        c.set(gx, 39, steel[2])
    c.fill_rect(23, 38, 24, 39, steel[6])  # central emblem

    # Iconic Round Retro Headlights + Outer Amber Turn Blinkers
    for hx in (10, 34):
        c.fill_rect(hx, 37, hx + 3, 40, steel[5])
        c.fill_rect(hx + 1, 37, hx + 2, 40, cw[5])
        c.fill_rect(hx, 38, hx + 3, 39, cw[5])
        c.set(hx + 1, 38, white[6])
        c.set(hx + 2, 39, glass[6])
    c.vline(8, 37, 38, orange[4])
    c.vline(39, 37, 38, orange[4])

    # Dark Bumper & Green Japanese Commercial Taxi License Plate
    c.fill_rect(7, 41, 40, 43, kuro[1])
    c.hline(8, 39, 41, kuro[2])
    c.fill_rect(20, 41, 27, 43, green[2])
    c.hline(21, 26, 41, green[3])
    c.set(22, 42, white[5])
    c.set(24, 42, white[5])
    c.set(25, 42, green[5])

    # Front Tires (y=43..46)
    c.fill_rect(8, 43, 13, 46, kuro[1])
    c.vline(8, 43, 46, kuro[0])
    c.vline(13, 43, 46, kuro[0])
    c.hline(9, 12, 46, kuro[0])

    c.fill_rect(34, 43, 39, 46, kuro[1])
    c.vline(34, 43, 46, kuro[0])
    c.vline(39, 43, 46, kuro[0])
    c.hline(35, 38, 46, kuro[0])

    c.save("jp-j16-taxi-jpn-ns")


# ---------------------------------------------------------------------------
# 4. jp-j16-city-bus-jp-sd (6x3 = 96x48, Class A, bus-side)
#    Classic cream-and-green Japanese municipal route city bus side-3/4 view
#    with orange front LED destination sign and wide folding doors. NO people.
# ---------------------------------------------------------------------------
def gen_city_bus_jp_sd() -> None:
    c = Canvas(96, 48)
    cream = P["cream"]
    green = P["green"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(6, 41, 92, 44, asphalt[0])
    c.hline(9, 93, 45, asphalt[0])

    # Class A Full-Length 3/4 Roof Top Plane (x=5..89, y=5..16 -> 12px deep!)
    c.hline(6, 88, 4, cream[1])
    c.fill_rect(5, 5, 89, 16, cream[5])
    c.fill_rect(6, 5, 87, 8, cream[6])  # bright warm top-left roof sheen
    c.hline(5, 89, 15, cream[4])
    c.hline(5, 89, 16, cream[6])  # crisp 3/4 roof cornice edge
    c.hline(4, 90, 17, green[2])  # green roof rain-gutter trim

    # Two 3/4 Rooftop HVAC Air-Conditioning Pods + Emergency Roof Hatch
    # Rear AC pod (x=18..33, y=7..13)
    c.hline(19, 34, 14, cream[3])  # roof shadow
    c.fill_rect(18, 7, 33, 11, cw[4])
    c.hline(19, 32, 7, cw[5])
    c.fill_rect(18, 12, 33, 13, cw[2])  # 2px front bevel
    c.fill_rect(21, 8, 24, 10, steel[2])  # fan grille 1
    c.fill_rect(27, 8, 30, 10, steel[2])  # fan grille 2

    # Emergency square roof hatch (x=42..47, y=8..12)
    c.fill_rect(42, 8, 47, 11, white[6])
    c.hline(42, 47, 12, cw[2])
    c.set(44, 10, steel[3])

    # Front large AC pod (x=58..76, y=7..13)
    c.hline(59, 77, 14, cream[3])
    c.fill_rect(58, 7, 76, 11, cw[4])
    c.hline(59, 75, 7, cw[5])
    c.fill_rect(58, 12, 76, 13, cw[2])
    for fx in (61, 66, 71):
        c.fill_rect(fx, 8, fx + 2, 10, steel[2])

    # Upper Cream Passenger Body (x=4..90, y=18..29)
    c.fill_rect(4, 18, 90, 29, cream[5])
    c.hline(5, 89, 18, cream[4])
    c.vline(3, 8, 40, cream[1])
    c.vline(4, 7, 17, cream[3])
    c.vline(90, 8, 18, cream[3])
    c.vline(91, 18, 40, kuro[0])

    # Lower Classic Municipal Emerald-Green Body Band (x=4..90, y=30..40)
    c.fill_rect(4, 30, 90, 40, green[2])
    c.hline(4, 90, 30, green[3])
    c.hline(4, 90, 32, cream[5])  # crisp municipal cream pinstripe
    c.hline(4, 90, 33, green[3])
    c.hline(4, 90, 39, green[1])
    c.hline(4, 90, 40, green[0])

    # Wide Dark-Tinted Commuter Windows (NO people, hopper vent transoms + glints)
    for wx1, wx2 in ((10, 20), (22, 32), (34, 43), (65, 74)):
        c.stroke_rect(wx1, 19, wx2, 28, kuro[1])
        add_window_glint(c, wx1 + 1, 20, wx2 - 1, 27)
        c.hline(wx1 + 1, wx2 - 1, 22, steel[4])  # upper sliding transom bar

    # Side Orange LED Route Board (x=57..63, y=20..23) next to middle door
    c.fill_rect(57, 20, 63, 23, kuro[0])
    c.set(58, 21, orange[5])
    c.set(59, 21, yellow[5])
    c.set(61, 21, orange[4])
    c.set(62, 22, orange[4])
    c.set(58, 22, orange[4])

    # Front Forehead & Wraparound Windshield + Glowing Orange Front LED Sign!
    c.fill_rect(84, 18, 90, 21, kuro[0])  # front corner destination LED box
    c.hline(85, 89, 19, orange[5])
    c.set(86, 20, yellow[5])
    c.set(88, 20, orange[4])
    # Wraparound front windshield (x=85..90, y=22..29)
    add_window_glint(c, 85, 22, 90, 29)
    # Protruding Japanese Transit Bus Front Mirror Arm (x=92..94, y=20..26)
    c.hline(91, 93, 20, kuro[1])
    c.vline(94, 21, 25, kuro[1])
    c.fill_rect(93, 23, 94, 26, kuro[2])
    c.set(93, 23, steel[5])

    # Wide Middle 4-Leaf Folding/Glide Door (x=45..55, y=19..39)
    c.stroke_rect(45, 19, 55, 39, kuro[0])
    c.fill_rect(46, 20, 54, 38, kuro[2])
    c.vline(50, 19, 39, kuro[0])  # center folding leaf seam
    add_window_glint(c, 47, 21, 49, 34)
    add_window_glint(c, 51, 21, 53, 34)
    c.hline(46, 54, 38, steel[5])  # low-step stainless boarding sill

    # Wide Front Bi-Fold Boarding Door (x=76..83, y=19..39)
    c.stroke_rect(76, 19, 83, 39, kuro[0])
    c.fill_rect(77, 20, 82, 38, kuro[2])
    c.vline(79, 19, 39, kuro[0])
    add_window_glint(c, 77, 21, 78, 34)
    add_window_glint(c, 80, 21, 82, 34)
    c.hline(77, 82, 38, steel[5])

    # Rear Engine Cooling Louvers, Taillights, Front Headlights & Green Bus Plate
    for ly in (34, 36, 38):
        c.hline(7, 13, ly, green[0])
    c.fill_rect(3, 31, 4, 37, red[3])
    c.set(3, 31, orange[4])
    c.set(3, 33, red[4])
    # Side amber marker reflectors
    for mx in (15, 41, 61, 86):
        c.set(mx, 36, orange[4])
    # Front dual headlamp & green commercial plate
    c.fill_rect(89, 34, 91, 36, cw[5])
    c.set(88, 34, orange[4])
    c.fill_rect(89, 38, 91, 39, green[3])
    c.set(90, 38, white[6])

    # Heavy 10x10 Transit Bus Wheels
    draw_wheel_bus(c, 18, 35, size=10)
    draw_wheel_bus(c, 64, 35, size=10)

    c.save("jp-j16-city-bus-jp-sd")


# ---------------------------------------------------------------------------
# 5. jp-j16-city-bus-jp-ns (3x4 = 48x64, Class A, bus-nose)
#    Cream-and-green Japanese city route bus facing forward with wide
#    panoramic windshield, orange LED route display and side mirrors. NO people.
# ---------------------------------------------------------------------------
def gen_city_bus_jp_ns() -> None:
    c = Canvas(48, 64)
    cream = P["cream"]
    green = P["green"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    orange = P["orange"]
    yellow = P["yellow"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow (right-bottom)
    c.fill_rect(8, 58, 44, 61, asphalt[0])
    c.hline(10, 43, 62, asphalt[0])
    c.vline(42, 10, 61, asphalt[0])
    c.vline(43, 16, 61, asphalt[0])

    # Straight vertical orthographic bus box (x=6..41, width 36px — zero trapezoid!)
    c.fill_rect(6, 4, 41, 59, green[1])
    c.hline(8, 39, 3, cream[1])
    c.vline(6, 5, 58, green[0])
    c.vline(41, 5, 58, green[0])

    # Expansive 3/4 Bus Roof Top Plane (x=7..40, y=4..35 -> 32px deep!)
    c.fill_rect(7, 4, 40, 35, cream[5])
    c.fill_rect(8, 4, 35, 9, cream[6])  # top-left sunlight
    c.fill_rect(37, 5, 40, 35, cream[4])  # right roof bevel shade
    c.vline(7, 5, 35, green[3])  # left green roof rail
    c.vline(40, 5, 35, green[2])  # right green roof rail
    for ry in (15, 21, 31):
        c.hline(9, 38, ry, cream[4])  # roof panel seam lines

    # Rear & Front 3/4 Rooftop HVAC Air-Conditioning Pods + Center Roof Hatch
    for ay in (7, 22):
        c.hline(13, 36, ay + 7, cream[3])  # drop shadow onto roof
        c.fill_rect(12, ay, 35, ay + 4, cw[4])
        c.hline(13, ay, 34, cw[5])
        c.fill_rect(12, ay + 5, 35, ay + 6, cw[2])  # 2px front 3/4 face
        c.fill_rect(15, ay + 1, 20, ay + 3, steel[2])  # left fan grille
        c.fill_rect(27, ay + 1, 32, ay + 3, steel[2])  # right fan grille
        c.hline(16, 19, ay + 2, steel[1])
        c.hline(28, 31, ay + 2, steel[1])

    # Square emergency escape roof hatch (x=19..28, y=16..20)
    c.fill_rect(19, 16, 28, 19, white[6])
    c.hline(19, 28, 20, cw[2])
    c.hline(22, 25, 18, steel[3])

    # Front Destination Forehead Brow & Wide Orange LED Route Display (y=36..41)
    c.fill_rect(7, 36, 40, 41, green[2])
    c.hline(8, 39, 36, cream[6])  # front roof cornice highlight
    c.set(8, 37, orange[4])  # left roof marker light
    c.set(39, 37, orange[4])  # right roof marker light
    # Recessed black LED sign housing (x=10..37, y=37..40)
    c.fill_rect(10, 37, 37, 40, kuro[0])
    # Orange route number badge on left + crisp glowing destination kanji pixels
    c.fill_rect(12, 38, 16, 39, orange[4])
    c.set(13, 38, yellow[5])
    c.set(15, 39, yellow[5])
    for kx in (19, 20, 22, 24, 25, 27, 29, 30, 32, 34, 35):
        c.set(kx, 38, orange[5] if kx % 2 == 0 else yellow[5])
    for kx in (19, 21, 23, 25, 28, 30, 33, 35):
        c.set(kx, 39, orange[4])

    # Wide Panoramic Transit Windshield (x=8..39, y=42..51 -> 10px tall, NO people!)
    c.fill_rect(8, 42, 39, 51, glass[1])
    c.hline(8, 39, 42, glass[0])
    for dy in range(9):
        for off, col in ((0, glass[5]), (1, glass[6]), (2, glass[4]), (12, glass[4]), (13, glass[5]), (14, glass[3])):
            gx = 18 - dy + off
            if 8 <= gx <= 39:
                c.set(gx, 42 + dy, col)
    # Non-step bus green decal badge + twin pantograph wipers
    c.fill_rect(9, 49, 13, 50, green[4])
    c.fill_rect(22, 42, 25, 43, kuro[1])
    c.hline(10, 22, 51, kuro[0])
    c.hline(25, 37, 51, kuro[0])
    c.set(16, 50, kuro[0])
    c.set(31, 50, kuro[0])

    # Protruding Long Transit Side-Mirror Arms (left x=2..5, right x=42..45)
    c.hline(3, 5, 43, kuro[1])
    c.fill_rect(2, 44, 4, 48, kuro[1])
    c.vline(2, 44, 47, steel[4])

    c.hline(42, 44, 43, kuro[0])
    c.fill_rect(43, 44, 45, 48, kuro[0])
    c.vline(44, 44, 47, kuro[2])

    # Cream & Municipal Emerald-Green Front Fascia + Headlights + Green Plate (y=52..59)
    c.fill_rect(7, 52, 40, 53, cream[5])
    c.hline(8, 39, 52, cream[6])
    c.fill_rect(7, 54, 40, 57, green[3])
    c.hline(7, 40, 57, green[2])
    # Municipal gold/silver badge in center
    c.fill_rect(22, 54, 25, 55, yellow[4])
    c.fill_rect(23, 54, 24, 55, yellow[5])

    # Twin headlamps + outer amber blinkers
    c.set(8, 55, orange[4])
    c.set(8, 56, orange[4])
    c.fill_rect(9, 55, 13, 56, cw[5])
    c.set(12, 56, glass[6])

    c.fill_rect(34, 55, 38, 56, cw[5])
    c.set(35, 56, glass[6])
    c.set(39, 55, orange[4])
    c.set(39, 56, orange[4])

    # Heavy Dark Bumper, Fog Lamps & Green Commercial Bus License Plate
    c.fill_rect(7, 58, 40, 59, kuro[1])
    c.set(11, 58, yellow[5])  # left yellow fog lamp
    c.set(36, 58, yellow[5])  # right yellow fog lamp
    c.fill_rect(20, 57, 27, 59, green[2])
    c.hline(21, 26, 57, green[3])
    c.set(22, 58, white[6])
    c.set(24, 58, white[6])
    c.set(25, 58, green[5])

    # Wide Front Transit Tires (y=60..62)
    c.fill_rect(8, 60, 13, 62, kuro[1])
    c.vline(8, 60, 62, kuro[0])
    c.vline(13, 60, 62, kuro[0])
    c.hline(9, 12, 62, kuro[0])

    c.fill_rect(34, 60, 39, 62, kuro[1])
    c.vline(34, 60, 62, kuro[0])
    c.vline(39, 60, 62, kuro[0])
    c.hline(35, 38, 62, kuro[0])

    c.save("jp-j16-city-bus-jp-ns")


# ---------------------------------------------------------------------------
# 6. jp-j16-comm-bus-mini (4x3 = 64x48, Class A, bus-side)
#    Cute pastel-blue and cream Japanese neighborhood community micro-bus
#    with rounded front and low boarding step. NO people.
# ---------------------------------------------------------------------------
def gen_comm_bus_mini() -> None:
    c = Canvas(64, 48)
    blue = P["blue"]
    teal = P["teal"]
    cream = P["cream"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    green = P["green"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(6, 41, 60, 44, asphalt[0])
    c.hline(9, 61, 45, asphalt[0])

    # Cute Rounded Class A 3/4 Roof Top Plane (x=6..56, y=6..16 -> 11px deep!)
    c.hline(8, 54, 5, blue[2])
    c.fill_rect(6, 6, 56, 16, cream[5])
    c.fill_rect(8, 6, 53, 9, cream[6])  # bright warm top-left roof highlight
    # Pastel-blue rounded roof crown border
    c.hline(7, 55, 6, blue[5])
    c.hline(6, 56, 16, blue[5])
    c.hline(5, 57, 17, blue[3])

    # Compact Rounded Rooftop AC Pod (x=18..36, y=8..13)
    c.hline(19, 37, 14, cream[3])
    c.fill_rect(18, 8, 36, 11, cw[4])
    c.hline(19, 35, 8, cw[5])
    c.fill_rect(18, 12, 36, 13, cw[2])
    c.fill_rect(21, 9, 25, 10, steel[2])
    c.fill_rect(29, 9, 33, 10, steel[2])

    # Upper Warm Cream Cabin Body (x=5..58, y=18..28)
    c.fill_rect(5, 18, 57, 28, cream[5])
    c.hline(6, 56, 18, cream[6])
    c.vline(4, 10, 39, blue[1])
    c.vline(5, 8, 18, blue[4])

    # Cute Chubby Rounded Snub-Nose Front & Pastel-Blue Lower Skirt (y=29..40)
    c.fill_rect(5, 29, 59, 40, blue[4])
    c.hline(5, 58, 29, white[6])  # crisp white waist ribbon
    c.hline(5, 58, 30, teal[4])  # cheerful mint-teal community accent stripe
    c.hline(5, 59, 31, blue[5])
    c.hline(5, 59, 39, blue[3])
    c.hline(5, 58, 40, blue[1])
    # Rounded snub-nose contour on right (x=57..60)
    c.fill_rect(57, 26, 59, 39, blue[4])
    c.vline(60, 29, 38, blue[2])
    c.set(59, 27, blue[5])

    # Windows (unmanned with crisp diagonal sky reflections)
    # Rear panoramic window (x=8..22, y=20..27)
    c.stroke_rect(8, 20, 22, 27, kuro[1])
    add_window_glint(c, 9, 21, 21, 26)

    # Front passenger window (x=39..49, y=20..27) + small orange LED route box above
    c.fill_rect(39, 18, 46, 19, kuro[0])
    c.set(40, 18, orange[5])
    c.set(42, 18, yellow[5])
    c.set(44, 18, orange[4])
    c.stroke_rect(39, 20, 49, 27, kuro[1])
    add_window_glint(c, 40, 21, 48, 26)

    # Rounded front windshield (x=51..57, y=19..27) + front forehead LED sign
    c.fill_rect(52, 18, 56, 19, kuro[0])
    c.hline(53, 55, 18, orange[5])
    add_window_glint(c, 51, 20, 57, 27)
    # Cute compact front mirror arm (x=58..60, y=20..24)
    c.hline(58, 59, 20, kuro[1])
    c.fill_rect(59, 21, 60, 24, kuro[2])
    c.set(59, 21, steel[5])

    # Iconic Hino-Poncho Center Low-Floor Sliding Door & Low Boarding Step (x=25..36, y=19..40)
    c.stroke_rect(25, 19, 36, 40, kuro[0])
    c.fill_rect(26, 20, 35, 38, cream[4])
    c.vline(30, 19, 39, kuro[1])
    add_window_glint(c, 26, 21, 29, 34)
    add_window_glint(c, 31, 21, 35, 34)
    # Visible low boarding step at bottom of center door!
    c.hline(26, 35, 38, yellow[4])  # yellow safety step nosing
    c.hline(26, 35, 39, steel[5])  # low stainless step plate

    # Cute Round Headlight, Green Plate & Rear Taillights
    c.fill_rect(58, 33, 59, 35, cw[5])
    c.set(57, 33, orange[4])
    c.fill_rect(58, 37, 60, 38, green[3])
    c.set(59, 37, white[6])

    c.fill_rect(4, 32, 5, 36, red[3])
    c.set(4, 32, orange[4])

    # Corner-Pushed 9x9 Micro-Bus Wheels (rear x=8..16, front x=45..53)
    draw_wheel_bus(c, 8, 35, size=9)
    draw_wheel_bus(c, 45, 35, size=9)

    c.save("jp-j16-comm-bus-mini")


# ---------------------------------------------------------------------------
# 7. jp-j16-sedan-silver-sd (4x2 = 64x32, Class B, car-side)
#    Clean everyday silver Japanese compact family sedan parked neatly in
#    3/4 side view. NO people.
# ---------------------------------------------------------------------------
def gen_sedan_silver_sd() -> None:
    c = Canvas(64, 32)
    steel = P["steel"]
    cw = P["coolwhite"]
    kuro = P["kuro"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    white = P["white"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(6, 27, 59, 29, asphalt[0])
    c.hline(8, 60, 30, asphalt[0])

    # Sleek 3/4 Cabin Roof Top Plane (x=17..37, y=5..10 -> 6px deep!)
    c.hline(18, 36, 4, steel[2])
    c.set(19, 4, steel[4])  # tiny shark-fin roof antenna
    c.fill_rect(17, 5, 37, 10, steel[5])
    c.hline(18, 36, 5, cw[5])  # metallic top-left specular highlight
    c.hline(18, 36, 6, steel[6])
    c.hline(17, 37, 9, steel[4])
    c.hline(17, 37, 10, steel[6])  # crisp roof side rail

    # Sloped Rear Window (x=12..16) & Raked Front Windshield (x=38..45)
    for i, x in enumerate(range(12, 17)):
        yt = 10 - i
        c.vline(x, yt, 14, glass[2])
        c.set(x, yt, steel[2])
    c.set(14, 9, glass[5])
    c.vline(15, 9, 15, steel[5])
    c.vline(16, 7, 15, steel[5])  # sleek tapered C-pillar
    c.vline(17, 6, 15, steel[5])

    for i, x in enumerate(range(38, 46)):
        yt = 5 + (i * 7) // 7
        c.vline(x, yt, 15, glass[1])
        c.set(x, yt, steel[1])
        if yt + 1 <= 14:
            c.set(x, yt + 1, glass[5] if i in (2, 3, 4) else glass[3])
        if yt + 2 <= 14 and i in (2, 3):
            c.set(x, yt + 2, glass[6])

    # Sculpted 3/4 Trunk Deck Top Plane (x=5..12, y=12..15 -> 4px deep)
    c.hline(6, 11, 11, steel[2])
    c.fill_rect(5, 12, 12, 15, steel[5])
    c.hline(6, 11, 12, cw[5])
    c.hline(5, 12, 15, steel[6])

    # Sculpted 3/4 Aerodynamic Hood Top Plane (x=45..57, y=12..16 -> 5px deep!)
    c.hline(45, 56, 11, steel[2])
    c.fill_rect(45, 12, 57, 16, steel[5])
    c.hline(46, 55, 12, cw[5])
    c.hline(46, 56, 13, steel[6])
    c.hline(45, 57, 16, cw[4])

    # Side Greenhouse Windows (unmanned + diagonal sky glints)
    c.stroke_rect(17, 11, 40, 16, kuro[1])
    add_window_glint(c, 18, 12, 26, 15)
    add_window_glint(c, 29, 12, 39, 15)
    c.fill_rect(27, 11, 28, 16, kuro[1])  # B-pillar
    # Modern body-colored door mirror at A-pillar corner
    c.fill_rect(39, 14, 41, 15, steel[6])
    c.set(40, 16, kuro[1])

    # Metallic Silver Side Doors & Bumpers (x=4..59, y=17..25)
    c.fill_rect(4, 17, 58, 25, steel[4])
    c.hline(5, 57, 17, steel[6])  # sharp upper shoulder highlight
    c.hline(5, 57, 18, steel[5])
    c.hline(5, 56, 22, steel[3])  # sculpted lower door crease
    c.hline(5, 57, 24, steel[2])
    c.hline(5, 58, 25, steel[1])
    c.vline(4, 13, 24, steel[1])
    c.vline(59, 15, 24, steel[1])

    # Door panel seams & silver pull handles
    c.vline(17, 17, 24, steel[2])
    c.vline(28, 17, 24, steel[2])
    c.vline(41, 17, 24, steel[2])
    c.hline(19, 20, 19, cw[5])
    c.hline(30, 31, 19, cw[5])

    # Wrap-Around LED Taillight (left) & Projector Headlight + White Plate (right)
    c.fill_rect(4, 15, 6, 18, red[3])
    c.set(5, 16, red[5])
    c.set(5, 17, white[6])

    c.fill_rect(55, 16, 58, 18, cw[5])
    c.set(55, 17, orange[4])
    c.set(57, 17, white[6])
    c.fill_rect(57, 20, 59, 23, kuro[1])  # lower front intake grille
    c.fill_rect(58, 22, 59, 23, white[6])  # white passenger license plate

    # Tidy 5-Spoke Alloy Wheels
    draw_wheel_8(c, 11, 22, hub="alloy")
    draw_wheel_8(c, 44, 22, hub="alloy")

    c.save("jp-j16-sedan-silver-sd")


# ---------------------------------------------------------------------------
# 8. jp-j16-minivan-white-sd (4x2 = 64x32, Class B, car-side)
#    Sleek pearl-white Japanese luxury family minivan with tall chrome grille,
#    tinted rear glass and sliding side door. NO people.
# ---------------------------------------------------------------------------
def gen_minivan_white_sd() -> None:
    c = Canvas(64, 32)
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    glass = P["glass"]
    red = P["red"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(5, 27, 60, 29, asphalt[0])
    c.hline(7, 61, 30, asphalt[0])

    # Long Flat 3/4 Pearl-White High-Roof Top Plane (x=5..46, y=4..10 -> 7px deep!)
    c.hline(6, 45, 3, cw[1])
    c.fill_rect(5, 4, 46, 10, white[5])
    c.hline(6, 45, 4, white[6])  # bright pearl top-left sheen
    c.hline(6, 45, 5, white[6])
    # Tinted panoramic moonroof glass inset on roof top plane!
    c.fill_rect(25, 6, 33, 8, glass[1])
    c.hline(26, 30, 6, glass[5])
    c.hline(10, 23, 7, cw[4])  # subtle roof rib
    c.hline(5, 46, 10, white[6])  # crisp 3/4 roof side cornice
    # Rear roof spoiler wing (x=3..5, y=4..6)
    c.fill_rect(3, 4, 5, 6, white[6])
    c.set(3, 6, cw[2])

    # Floating-Roof Wrap-Around Tinted Privacy Greenhouse (x=5..46, y=11..16, NO people!)
    c.fill_rect(5, 11, 46, 16, kuro[0])
    add_window_glint(c, 6, 12, 15, 15)   # rear quarter privacy glass
    add_window_glint(c, 18, 12, 28, 15)  # sliding-door tinted glass
    add_window_glint(c, 32, 12, 44, 15)  # front window
    # Signature Alphard-style chrome B-pillar & upper window garnish!
    c.hline(6, 45, 11, steel[6])
    c.vline(30, 11, 16, steel[5])
    c.set(29, 15, steel[6])

    # Steep Front Windshield (x=46..52, y=5..15) & Short High 3/4 Hood Top Plane (x=52..59)
    for i, x in enumerate(range(46, 53)):
        yt = 4 + (i * 8) // 6
        c.vline(x, yt, 15, glass[1])
        c.set(x, yt, cw[1])
        if yt + 1 <= 14:
            c.set(x, yt + 1, glass[6] if i in (2, 3) else glass[4])
        if yt + 2 <= 14 and i in (1, 2, 3):
            c.set(x, yt + 2, glass[5])

    # Pearl-White 3/4 Hood Top Plane (x=52..59, y=12..15 -> 4px deep)
    c.hline(52, 58, 11, cw[1])
    c.fill_rect(52, 12, 59, 15, white[5])
    c.hline(52, 58, 12, white[6])
    c.hline(52, 59, 15, white[6])
    # Pearl-white door mirror with LED turn repeater
    c.fill_rect(43, 14, 45, 15, white[6])
    c.set(45, 15, cw[5])

    # Sleek Pearl-White Slab Sides & Sliding Side Door (x=4..57, y=17..25)
    c.fill_rect(4, 17, 57, 25, white[5])
    c.hline(5, 56, 17, white[6])
    c.hline(5, 56, 22, white[4])
    c.hline(5, 56, 23, cw[3])
    c.hline(5, 57, 24, steel[5])  # luxury lower chrome side-skirt molding
    c.hline(4, 58, 25, cw[0])
    c.vline(3, 7, 25, cw[0])

    # Sliding door horizontal rail track + vertical door seams + dual chrome handles
    c.hline(6, 17, 18, cw[1])  # rear sliding door guide track!
    c.vline(17, 17, 24, cw[2])
    c.vline(30, 17, 24, cw[2])  # sliding door / front door split
    c.vline(45, 17, 24, cw[2])
    c.hline(27, 28, 19, steel[5])  # sliding door chrome handle
    c.hline(31, 32, 19, steel[5])  # front door chrome handle

    # High-Mounted Red LED Tail Bar (left)
    c.fill_rect(3, 12, 5, 15, red[3])
    c.set(4, 13, red[5])
    c.set(4, 15, white[6])

    # Imposing Tall Multi-Bar Chrome Luxury Grille & Split LED Headlights (right x=57..60)
    c.fill_rect(54, 15, 57, 17, cw[5])  # sharp upper LED headlight
    c.set(56, 16, glass[6])
    c.fill_rect(57, 15, 60, 24, steel[2])
    for gy in range(16, 24, 2):
        c.hline(57, 60, gy, steel[6])  # gleaming horizontal chrome grille bars
        c.set(58, gy, white[6])
    c.vline(61, 16, 24, cw[0])
    c.fill_rect(59, 22, 60, 23, white[6])  # white plate

    # Machined Luxury Alloy Wheels
    draw_wheel_8(c, 10, 22, hub="sport")
    draw_wheel_8(c, 45, 22, hub="sport")

    c.save("jp-j16-minivan-white-sd")


# ---------------------------------------------------------------------------
# 9. jp-j16-hatchback-red-sd (3x2 = 48x32, Class B, car-side)
#    Compact glossy crimson Japanese city hatchback parked in 3/4 side view
#    with tidy alloy wheels. NO people.
# ---------------------------------------------------------------------------
def gen_hatchback_red_sd() -> None:
    c = Canvas(48, 32)
    red = P["red"]
    maple = P["maple"]
    orange = P["orange"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(5, 27, 44, 29, asphalt[0])
    c.hline(7, 45, 30, asphalt[0])

    # 3/4 Glossy Crimson Cabin Roof Top Plane (x=8..28, y=5..10 -> 6px deep!)
    c.hline(9, 27, 4, maple[0])
    c.set(10, 3, kuro[2])  # short sporty roof antenna
    c.fill_rect(8, 5, 28, 10, red[2])
    c.hline(9, 27, 5, red[4])  # warm top-left specular gleam
    c.hline(10, 25, 5, red[5])
    c.hline(9, 26, 6, red[3])
    c.hline(8, 28, 9, maple[3])
    c.hline(8, 28, 10, red[4])  # crisp roof rail highlight
    # Sporty rear hatch roof spoiler (x=6..8, y=5..7)
    c.fill_rect(6, 5, 8, 6, red[3])
    c.hline(6, 8, 7, maple[1])

    # Steep Rear Hatch Glass (x=5..8, y=8..15) & Raked Windshield (x=29..35, y=6..15)
    for i, x in enumerate(range(5, 9)):
        yt = 11 - i
        c.vline(x, yt, 15, glass[2])
        c.set(x, yt, maple[0])
    c.set(6, 11, glass[5])
    c.vline(7, 10, 15, red[2])
    c.vline(8, 8, 15, red[3])  # smooth tapered sporty C-pillar
    c.vline(9, 7, 15, red[3])

    for i, x in enumerate(range(29, 36)):
        yt = 5 + (i * 7) // 6
        c.vline(x, yt, 15, glass[1])
        c.set(x, yt, maple[0])
        if yt + 1 <= 14:
            c.set(x, yt + 1, glass[5] if i in (2, 3) else glass[3])
        if yt + 2 <= 14 and i in (1, 2, 3):
            c.set(x, yt + 2, glass[6] if i == 2 else glass[4])

    # Compact Rounded 3/4 Hood Top Plane (x=35..43, y=12..16 -> 5px deep!)
    c.hline(35, 42, 11, maple[0])
    c.fill_rect(35, 12, 43, 16, red[2])
    c.hline(35, 42, 12, red[4])
    c.hline(36, 41, 12, red[5])
    c.hline(36, 42, 13, red[3])
    c.hline(35, 43, 16, red[4])

    # Rounded 2-Pane Hatchback Windows (unmanned + diagonal glints)
    c.stroke_rect(9, 11, 29, 16, kuro[1])
    add_window_glint(c, 10, 12, 17, 15)
    add_window_glint(c, 20, 12, 28, 15)
    c.fill_rect(18, 11, 19, 16, kuro[1])  # B-pillar
    # Crimson door mirror
    c.fill_rect(28, 14, 30, 15, red[4])
    c.set(29, 16, kuro[1])

    # Deep Glossy Crimson Bodywork (x=4..44, y=17..25)
    c.fill_rect(4, 17, 44, 25, red[2])
    c.hline(5, 43, 17, red[4])
    c.hline(5, 42, 18, red[3])  # glossy crimson sunlit shoulder!
    c.hline(5, 43, 22, maple[3])
    c.hline(5, 43, 24, maple[1])
    c.hline(4, 44, 25, maple[0])
    c.vline(3, 13, 24, maple[0])
    c.vline(45, 15, 24, maple[0])

    # Door seams & handles
    c.vline(10, 17, 23, maple[1])
    c.vline(19, 17, 24, maple[1])
    c.vline(30, 17, 24, maple[1])
    c.hline(12, 13, 19, red[5])
    c.hline(21, 22, 19, red[5])

    # Rear Hatch Taillight, Swept Headlight, Sporty Mesh Intake & White Plate
    c.fill_rect(3, 14, 5, 17, red[4])
    c.set(4, 15, orange[5])

    c.fill_rect(40, 16, 43, 18, cw[5])
    c.set(40, 17, orange[4])
    c.set(42, 17, white[6])
    c.fill_rect(42, 20, 44, 23, kuro[1])  # dark sporty honeycomb front intake
    c.fill_rect(43, 22, 44, 23, white[6])  # white plate corner

    # Tidy Sport Alloy Wheels
    draw_wheel_8(c, 7, 22, hub="sport")
    draw_wheel_8(c, 32, 22, hub="sport")

    c.save("jp-j16-hatchback-red-sd")


# ---------------------------------------------------------------------------
# 10. jp-j16-sedan-navy-ns (3x3 = 48x48, Class A, car-nose)
#     Tidy dark-navy Japanese mid-size sedan parked nose-forward with crisp
#     headlights and white registration plate. NO people.
# ---------------------------------------------------------------------------
def gen_sedan_navy_ns() -> None:
    c = Canvas(48, 48)
    navy = P["navy"]
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    green = P["green"]
    orange = P["orange"]
    white = P["white"]
    cw = P["coolwhite"]
    asphalt = P["asphalt"]

    # Ground drop shadow (right-bottom)
    c.fill_rect(8, 43, 43, 45, asphalt[0])
    c.hline(10, 42, 46, asphalt[0])
    c.vline(41, 14, 45, asphalt[0])
    c.vline(42, 20, 45, asphalt[0])

    # Subtle 3-Box Rear Trunk Edge Glimpse behind Cabin Roof (y=5..6)
    c.hline(11, 36, 4, navy[0])
    c.hline(10, 37, 5, navy[2])
    c.hline(9, 38, 6, glass[0])  # top sliver of rear glass seam

    # Straight vertical orthographic body sides (x=7..40, NO trapezoid!)
    c.fill_rect(7, 7, 40, 43, navy[1])
    c.vline(7, 8, 42, navy[0])
    c.vline(40, 8, 42, navy[0])

    # Sleek Mid-Size Sedan 3/4 Cabin Roof Top Plane (x=8..39, y=7..18 -> 12px deep!)
    c.fill_rect(8, 7, 39, 18, navy[2])
    c.fill_rect(9, 7, 33, 11, navy[3])  # warm top-left metallic sheen
    c.hline(10, 30, 8, navy[4])
    c.set(23, 7, navy[4])  # tiny shark-fin roof antenna dot
    c.set(24, 7, navy[1])
    c.fill_rect(36, 8, 39, 18, navy[1])  # right roof shade
    c.hline(8, 39, 18, navy[4])  # crisp front roof header highlight

    # Wide Raked Sedan Windshield (x=9..38, y=19..26 -> 8px tall, NO people!)
    c.fill_rect(9, 19, 38, 26, glass[1])
    c.hline(9, 38, 19, glass[0])
    for dy in range(7):
        for off, col in ((0, glass[5]), (1, glass[6]), (2, glass[4]), (10, glass[4]), (11, glass[5])):
            gx = 18 - dy + off
            if 9 <= gx <= 38:
                c.set(gx, 19 + dy, col)
    c.fill_rect(22, 19, 25, 20, kuro[1])  # interior mirror mount
    c.hline(11, 21, 26, kuro[0])  # left wiper
    c.hline(25, 36, 26, kuro[0])  # right wiper

    # Body-Colored Wing Mirrors at A-Pillar Base (x=4..6 and x=41..43, y=24..26)
    c.fill_rect(4, 24, 6, 25, navy[3])
    c.hline(4, 6, 26, navy[0])
    c.set(4, 24, navy[4])

    c.fill_rect(41, 24, 43, 25, navy[1])
    c.hline(41, 43, 26, navy[0])
    c.set(41, 24, navy[2])

    # Long Sculpted 3/4 Sedan Hood Top Plane (x=8..39, y=27..35 -> 9px deep!)
    c.fill_rect(8, 27, 39, 35, navy[2])
    c.fill_rect(12, 27, 35, 34, navy[3])  # raised center power-dome
    c.fill_rect(13, 28, 26, 32, navy[4])  # sunlit left-center hood gleam
    c.vline(11, 27, 34, navy[4])  # left hood crease highlight
    c.vline(36, 27, 34, navy[1])  # right hood crease shadow
    c.hline(9, 38, 35, navy[5])  # crisp front hood brow highlight

    # Sharp Modern Sedan Front Fascia (y=36..42)
    c.fill_rect(8, 36, 39, 42, navy[1])
    # Angular LED projector headlights (left x=8..14, right x=33..39)
    c.fill_rect(8, 36, 14, 38, cw[5])
    c.hline(8, 14, 36, steel[6])
    c.set(8, 37, orange[4])
    c.set(12, 38, glass[6])
    c.set(13, 38, white[6])

    c.fill_rect(33, 36, 39, 38, cw[5])
    c.hline(33, 39, 36, steel[6])
    c.set(39, 37, orange[4])
    c.set(34, 38, white[6])
    c.set(35, 38, glass[6])

    # Wide Horizontal Chrome-Trimmed Grille (x=15..32, y=36..40)
    c.fill_rect(15, 36, 32, 40, kuro[1])
    c.hline(15, 32, 36, steel[5])
    c.hline(16, 31, 38, steel[4])
    c.hline(16, 31, 40, steel[3])
    c.fill_rect(23, 37, 24, 38, steel[6])  # central silver badge

    # Lower Bumper Intake, Fog Lamps & Crisp White Private Registration Plate!
    c.fill_rect(8, 41, 39, 42, kuro[1])
    c.hline(9, 12, 41, cw[4])  # left LED fog strip
    c.hline(35, 38, 41, cw[4])  # right LED fog strip

    c.fill_rect(20, 40, 27, 42, white[6])
    c.hline(20, 27, 42, white[4])
    c.set(22, 41, green[1])  # authentic dark-green digits on white Japanese plate
    c.set(24, 41, green[1])
    c.set(25, 41, green[2])

    # Front Sedan Tires (y=43..46)
    c.fill_rect(8, 43, 13, 46, kuro[1])
    c.vline(8, 43, 46, kuro[0])
    c.vline(13, 43, 46, kuro[0])
    c.hline(9, 12, 46, kuro[0])

    c.fill_rect(34, 43, 39, 46, kuro[1])
    c.vline(34, 43, 46, kuro[0])
    c.vline(39, 43, 46, kuro[0])
    c.hline(35, 38, 46, kuro[0])

    c.save("jp-j16-sedan-navy-ns")


# ---------------------------------------------------------------------------
# QA Contact Sheet Builder (4x Nearest-Neighbor + 1x Corner Thumbnails)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j16-taxi-black-sd", 4, 2, "B"),
    ("jp-j16-taxi-green-sd", 4, 2, "B"),
    ("jp-j16-taxi-jpn-ns", 3, 3, "A"),
    ("jp-j16-city-bus-jp-sd", 6, 3, "A"),
    ("jp-j16-city-bus-jp-ns", 3, 4, "A"),
    ("jp-j16-comm-bus-mini", 4, 3, "A"),
    ("jp-j16-sedan-silver-sd", 4, 2, "B"),
    ("jp-j16-minivan-white-sd", 4, 2, "B"),
    ("jp-j16-hatchback-red-sd", 3, 2, "B"),
    ("jp-j16-sedan-navy-ns", 3, 3, "A"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 3
    rows = 4
    cell_w = 420
    cell_h = 330
    header_h = 46

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J16 Japanese Vehicles - Batch j16_b03 Taxis, Route Buses, Minivans & City Cars (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 10 + (262 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 8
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
    gen_taxi_black_sd()
    gen_taxi_green_sd()
    gen_taxi_jpn_ns()
    gen_city_bus_jp_sd()
    gen_city_bus_jp_ns()
    gen_comm_bus_mini()
    gen_sedan_silver_sd()
    gen_minivan_white_sd()
    gen_hatchback_red_sd()
    gen_sedan_navy_ns()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
