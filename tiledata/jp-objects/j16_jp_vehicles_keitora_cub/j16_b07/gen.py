#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b07
(자동차 정비소·바이크샵·타이어·차고 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective (deep rectangular 3/4 top planes,
    true elliptical drum & tire-stack lids, splayed 3/4 lift swing arms, recessed
    half-open garage shutter depth, and calm low-contrast walkable floor decal)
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.px(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ---------------------------------------------------------------------------
# 1. jp-j16-garage-car-lift (4x3 = 64x48, Class A)
# Japanese neighborhood auto-repair shop twin-post bright-blue hydraulic car
# lift stand with tool tray and overhead safety bar. NO people.
# ---------------------------------------------------------------------------
def gen_garage_car_lift() -> None:
    c = PixelCanvas(64, 48)
    blue = P["blue"]
    navy = P["navy"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    green = P["green"]
    pave = P["pavement"]

    # Ground contact shadows under baseplates, floor ramp plate & splayed 3/4 lift arms
    c.rect(6, 40, 20, 44, pave[0])
    c.rect(44, 40, 58, 44, pave[0])
    c.hline(18, 46, 42, pave[0])
    c.hline(7, 57, 45, pave[1])
    # Arm shadows
    c.line(15, 36, 26, 33, pave[0])
    c.line(48, 36, 37, 33, pave[0])
    c.line(15, 41, 27, 45, pave[0])
    c.line(48, 41, 36, 45, pave[0])

    # Center low-profile diamond-plate floor cable bridge between posts (x=18..45, y=38..41)
    c.hline(18, 45, 38, steel[1])
    c.rect(18, 39, 45, 40, steel[3])
    for dx in range(19, 45, 3):
        c.px(dx, 39, steel[5])
        c.px(dx + 1, 40, steel[2])
    c.hline(18, 45, 41, steel[1])

    # Heavy bolted 3/4 floor anchor baseplates (Left x=6..18, Right x=45..57, y=37..43)
    for bx in (6, 45):
        c.box(bx, 37, bx + 12, 43, navy[0])
        c.rect(bx + 1, 38, bx + 11, 40, blue[3])     # 3/4 top deck of steel baseplate
        c.hline(bx + 1, bx + 11, 38, blue[4])
        c.hline(bx + 1, bx + 11, 41, blue[5])        # crisp 1px front bevel
        c.hline(bx + 1, bx + 11, 42, blue[1])        # baseplate front thickness
        # 4 heavy silver anchor bolts at corners
        for ax, ay in [(bx + 2, 39), (bx + 10, 39), (bx + 2, 41), (bx + 10, 41)]:
            c.px(ax, ay, steel[6])

    # Rear-angled 3/4 Swing Lift Arms (extending up-inward into the service bay)
    # Back-left arm: pivot (15, 34) -> pad (25, 30)
    c.line(15, 34, 22, 31, yellow[3])
    c.line(15, 35, 22, 32, orange[2])
    c.line(22, 31, 25, 30, steel[4])                 # telescoping inner arm slide
    # Back-left 3/4 round rubber jack pad (x=24..28, y=28..31)
    c.rect(24, 29, 28, 30, kuro[2])
    c.hline(25, 27, 28, kuro[3])
    c.hline(24, 28, 31, yellow[4])

    # Back-right arm: pivot (48, 34) -> pad (38, 30)
    c.line(48, 34, 41, 31, yellow[3])
    c.line(48, 35, 41, 32, orange[2])
    c.line(41, 31, 38, 30, steel[4])
    # Back-right 3/4 round rubber jack pad (x=35..39, y=28..31)
    c.rect(35, 29, 39, 30, kuro[2])
    c.hline(36, 38, 28, kuro[3])
    c.hline(35, 39, 31, yellow[4])

    # Twin Vertical Bright-Blue Hydraulic H-Columns (Left x=9..15, Right x=48..54, y=6..40)
    for px0, is_left in [(9, True), (48, False)]:
        c.vline(px0, 7, 40, navy[0])
        c.vline(px0 + 6, 7, 40, navy[0])
        # Sunlit left flange, recessed dark hydraulic track, shaded right flange
        c.vline(px0 + 1, 8, 39, blue[5])
        c.vline(px0 + 2, 8, 39, blue[4])
        # Inner carriage slot & gleaming chrome hydraulic cylinder rod
        if is_left:
            c.vline(px0 + 4, 9, 38, kuro[1])
            c.vline(px0 + 5, 10, 34, steel[5])       # chrome piston rod
            c.vline(px0 + 3, 8, 39, blue[3])
        else:
            c.vline(px0 + 2, 9, 38, kuro[1])
            c.vline(px0 + 1, 10, 34, steel[5])       # chrome piston rod
            c.vline(px0 + 3, 8, 39, blue[4])
            c.vline(px0 + 4, 8, 39, blue[3])
            c.vline(px0 + 5, 8, 39, blue[2])

        # Safety lock ladder slots along column face
        for ly in range(13, 32, 3):
            c.px(px0 + 3, ly, navy[1])

        # Heavy sliding blue lift carriage block near bottom (y=32..38)
        c.box(px0 - 1, 32, px0 + 7, 38, navy[0])
        c.hline(px0, px0 + 6, 33, blue[5])           # carriage 3/4 top lip
        c.rect(px0, 34, px0 + 6, 37, blue[3])
        c.px(px0 + 1, 35, yellow[4])                 # safety warning sticker on carriage

    # Overhead Gantry Crossbeam & Padded Safety Shutoff Bar (x=8..55, y=2..12)
    # Class A 5px deep 3/4 rectangular top plane (y=2..6) + 1px front lip (y=7) + front face (y=8..9)
    c.hline(9, 54, 2, navy[0])
    c.rect(8, 3, 55, 6, blue[4])                     # 3/4 sunlit blue gantry top plane!
    c.hline(9, 54, 3, blue[5])
    c.hline(12, 51, 4, cw[4])                        # glossy top-left steel sheen
    # Raised pulley end-caps on top of left & right columns
    c.rect(9, 2, 15, 5, blue[4])
    c.hline(10, 14, 2, navy[0])
    c.rect(10, 3, 14, 4, blue[5])
    c.px(12, 4, steel[6])
    c.rect(48, 2, 54, 5, blue[4])
    c.hline(49, 53, 2, navy[0])
    c.rect(49, 3, 53, 4, blue[5])
    c.px(51, 4, steel[6])

    c.hline(8, 55, 7, cw[5])                         # crisp 1px front beam edge highlight
    c.rect(8, 8, 55, 9, blue[3])                     # vertical front fascia of crossbeam
    c.hline(8, 55, 10, navy[0])                      # underside eave shadow
    c.vline(8, 3, 9, navy[0])
    c.vline(55, 3, 9, navy[0])
    # Center Japanese capacity plate ('2.5t') on crossbeam fascia (x=28..35, y=8..9)
    c.rect(28, 8, 35, 9, white[6])
    c.px(30, 8, red[4])
    c.px(33, 9, blue[2])

    # Suspended Overhead Foam Safety Shutoff Bar (x=17..46, y=12..13)
    c.vline(19, 10, 12, steel[4])                    # left limit-switch hanger rod
    c.vline(44, 10, 12, steel[4])                    # right hanger rod
    c.rect(16, 11, 18, 12, kuro[2])                  # limit switch micro-box
    for sx in range(17, 47):
        stripe = yellow[4] if ((sx // 2) % 2 == 0) else kuro[1]
        c.px(sx, 12, stripe)
        c.px(sx, 13, yellow[3] if stripe == yellow[4] else kuro[0])

    # Side-Mounted Electric-Hydraulic Power Unit & Control Box on Right Column (x=55..61, y=13..33)
    # Top electric motor cylinder (x=56..60, y=13..19)
    c.box(56, 13, 60, 19, kuro[0])
    c.hline(57, 59, 14, kuro[4])                     # motor top cap
    c.rect(57, 15, 59, 18, kuro[2])
    c.vline(57, 15, 18, steel[4])                    # cooling fin highlight
    # Control switch box with UP/DOWN buttons (x=55..61, y=20..24)
    c.box(55, 20, 61, 24, steel[1])
    c.rect(56, 21, 60, 23, cw[3])
    c.px(57, 21, green[4])                           # UP green button
    c.px(59, 21, red[4])                             # STOP red button
    c.px(57, 23, yellow[4])                          # lock release lever
    # Vertical cylindrical hydraulic fluid reservoir below (x=56..60, y=25..32)
    c.box(56, 25, 60, 32, steel[1])
    c.rect(57, 26, 59, 31, steel[4])
    c.vline(57, 26, 31, cw[4])                       # translucent/steel tank sheen
    # Black high-pressure hydraulic hose loop feeding right column
    c.line(58, 19, 61, 16, kuro[1])
    c.line(61, 16, 55, 11, kuro[1])

    # Swing-Out Mechanic's Tool Tray Mounted on Left Column (x=2..9, y=21..28)
    # Articulated steel bracket arm
    c.hline(6, 9, 27, steel[3])
    c.hline(6, 9, 26, steel[5])
    # 5px deep 3/4 red steel magnetic parts & wrench tray (x=2..8, y=21..26)
    c.box(2, 21, 8, 26, red[1])
    c.hline(3, 7, 21, red[5])                        # back tray rim
    c.rect(3, 22, 7, 24, kuro[1])                    # recessed dark tray compartment
    # Tiny gleaming chrome wrenches & sockets resting inside tool tray!
    c.line(3, 22, 5, 24, white[6])
    c.px(6, 22, steel[6])
    c.px(7, 23, yellow[4])                           # screwdriver handle tip
    c.hline(2, 8, 25, red[5])                        # crisp 1px front lip of tool tray
    c.hline(3, 7, 26, red[3])                        # tray front wall

    # Front-angled 3/4 Swing Lift Arms (extending forward-inward toward viewer, y=35..44)
    # Front-left arm: pivot (15, 36) -> pad (26, 42)
    c.line(15, 36, 23, 40, yellow[4])
    c.line(15, 37, 23, 41, yellow[5])
    c.line(15, 38, 23, 42, orange[3])
    # Black/yellow hazard stripes near arm elbow
    c.px(17, 37, kuro[1])
    c.px(19, 38, kuro[1])
    c.line(23, 40, 26, 42, steel[5])                 # telescoping chrome inner arm
    c.line(23, 41, 26, 43, steel[3])
    # Front-left 3/4 elliptical rubber jacking pad (x=24..29, y=41..44)
    c.rect(24, 41, 29, 43, kuro[2])
    c.hline(25, 28, 41, kuro[4])                     # grooved rubber pad 3/4 top
    c.hline(25, 28, 42, kuro[1])
    c.hline(24, 29, 44, yellow[4])                   # yellow steel pad cup

    # Front-right arm: pivot (48, 36) -> pad (37, 42)
    c.line(48, 36, 40, 40, yellow[4])
    c.line(48, 37, 40, 41, yellow[5])
    c.line(48, 38, 40, 42, orange[3])
    c.px(46, 37, kuro[1])
    c.px(44, 38, kuro[1])
    c.line(40, 40, 37, 42, steel[5])
    c.line(40, 41, 37, 43, steel[3])
    # Front-right 3/4 elliptical rubber jacking pad (x=34..39, y=41..44)
    c.rect(34, 41, 39, 43, kuro[2])
    c.hline(35, 38, 41, kuro[4])
    c.hline(35, 38, 42, kuro[1])
    c.hline(34, 39, 44, yellow[4])

    c.save("jp-j16-garage-car-lift")


# ---------------------------------------------------------------------------
# 2. jp-j16-tire-rack-stack (3x3 = 48x48, Class A)
# Tall metal auto-shop tire display rack loaded with black rubber passenger-car
# and kei-truck tires plus alloy rims.
# ---------------------------------------------------------------------------
def gen_tire_rack_stack() -> None:
    c = PixelCanvas(48, 48)
    blue = P["blue"]
    navy = P["navy"]
    tile = P["tile"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    cha = P["cha"]
    pave = P["pavement"]

    # Ground contact shadow under steel rack & foreground 3/4 tire stack
    c.rect(3, 41, 36, 44, pave[0])
    c.rect(29, 42, 45, 46, pave[0])
    c.hline(5, 44, 46, pave[1])

    # Back rack uprights & dark recessed rack interior backing
    c.rect(5, 11, 33, 40, kuro[0])
    c.vline(6, 11, 41, tile[2])                      # rear left upright post
    c.vline(32, 11, 41, tile[2])                     # rear right upright post

    # Class A 6px Deep 3/4 Top Steel Display Canopy & Header Signboard (x=3..35, y=2..11)
    c.hline(4, 34, 2, navy[0])
    c.rect(3, 3, 35, 7, blue[4])                     # 5px deep sunlit 3/4 blue steel top plane!
    c.hline(4, 34, 3, blue[5])
    c.hline(6, 30, 4, cw[4])                         # crisp top-left metallic sheen
    # Subtle transverse structural ribs on top deck
    for rx in (11, 19, 27):
        c.vline(rx, 3, 7, blue[3])
    c.hline(3, 35, 8, white[6])                      # crisp 1px front canopy edge!
    # Shop header fascia ('TIRE / 軽タイヤ' yellow-red-white signboard, y=9..11)
    c.rect(3, 9, 35, 11, yellow[4])
    c.rect(4, 9, 10, 11, red[3])                     # red brand block on left
    c.hline(5, 9, 10, white[6])
    # Dark pixel lettering glyphs across yellow fascia
    for lx in (13, 14, 17, 19, 22, 23, 26, 28, 31):
        c.px(lx, 10, kuro[0])
    c.hline(3, 35, 12, navy[0])                      # eave shadow beneath header
    c.vline(3, 3, 11, navy[0])
    c.vline(35, 3, 11, navy[0])

    # UPPER TIER (y=13..24): 5 Upright Treaded Passenger & Kei-Truck Tires in 3/4 Row (x=6..32)
    tire_specs = [
        (6, 5, red[4]),      # passenger tire w/ red performance label
        (11, 5, None),       # black treaded passenger tire
        (16, 5, blue[4]),    # passenger eco-tire w/ blue label
        (22, 4, yellow[4]),  # narrower 12" kei-truck tire w/ yellow label
        (27, 4, None),       # narrower 12" kei-truck lug tire
    ]
    for tx, tw, sticker_col in tire_specs:
        # Rounded top shoulder & dark rubber sidewalls
        c.hline(tx + 1, tx + tw - 1, 13, kuro[3])
        c.rect(tx, 14, tx + tw, 23, kuro[1])
        c.vline(tx, 14, 23, kuro[0])
        c.vline(tx + 1, 14, 22, kuro[3])             # sunlit left tread shoulder!
        c.vline(tx + tw, 14, 23, kuro[0])
        # Sculpted diagonal rubber tread block pattern
        for ty in range(15, 23, 2):
            c.px(tx + 2, ty, kuro[2])
            if tw >= 5:
                c.px(tx + 3, ty + 1, kuro[2])
        # Colorful Japanese retail paper tread-wrap sticker on selected new tires!
        if sticker_col is not None:
            c.rect(tx + 1, 17, tx + tw - 1, 20, white[5])
            c.hline(tx + 1, tx + tw - 1, 18, sticker_col)
            c.px(tx + 2, 17, white[6])

    # Middle Orange-Red Steel Rack Load Beam (x=4..34, y=24..26) + Hanging Price Tags
    c.hline(4, 34, 24, orange[5])                    # 1px top highlight lip
    c.hline(4, 34, 25, orange[3])
    c.hline(4, 34, 26, red[1])
    for tag_x in (9, 20, 29):
        c.rect(tag_x, 25, tag_x + 2, 27, yellow[5])  # yellow sale price tag
        c.px(tag_x + 1, 26, red[4])

    # LOWER TIER (y=28..39): Display JDM Alloy Rims (Left) + Kei-Truck Tires (Right)
    # 1) Gleaming Silver 5-Spoke Passenger Alloy Rim (cx=10, cy=33, radius ~4 -> 9x9)
    ax, ay = 10, 33
    for dy in range(-4, 5):
        sp = 2 if abs(dy) == 4 else (3 if abs(dy) == 3 else 4)
        for dx in range(-sp, sp + 1):
            is_edge = (abs(dx) == sp) or (abs(dy) == 4)
            if is_edge:
                c.px(ax + dx, ay + dy, white[6] if (dx + dy <= -2) else steel[4])
            else:
                c.px(ax + dx, ay + dy, kuro[1])
    # 5 bright silver alloy spokes + center cap
    for sdx, sdy in [(0, -3), (0, -2), (-3, -1), (-2, 0), (3, -1), (2, 0), (-2, 2), (2, 2), (0, 0)]:
        c.px(ax + sdx, ay + sdy, steel[6] if (sdx + sdy <= 0) else steel[4])
    c.px(ax, ay, red[4])                             # sporty red center cap!

    # 2) Sporty Bronze/Gold 6-Spoke JDM Alloy Rim (cx=20, cy=33, 9x9)
    bx, by = 20, 33
    for dy in range(-4, 5):
        sp = 2 if abs(dy) == 4 else (3 if abs(dy) == 3 else 4)
        for dx in range(-sp, sp + 1):
            is_edge = (abs(dx) == sp) or (abs(dy) == 4)
            if is_edge:
                c.px(bx + dx, by + dy, yellow[5] if (dx + dy <= -2) else cha[5])
            else:
                c.px(bx + dx, by + dy, kuro[1])
    for sdx, sdy in [(-2, -2), (2, -2), (-3, 0), (3, 0), (-2, 2), (2, 2), (0, -2), (0, 2)]:
        c.px(bx + sdx, by + sdy, yellow[4] if (sdx + sdy <= 0) else cha[4])
    c.px(bx, by, steel[6])

    # 3) Pair of rugged 12" Kei-Truck cargo tires on right side of lower shelf (x=25..32)
    for kx in (25, 29):
        c.hline(kx + 1, kx + 2, 29, kuro[3])
        c.rect(kx, 30, kx + 3, 39, kuro[1])
        c.vline(kx + 1, 30, 38, kuro[3])
        for ky in range(31, 39, 2):
            c.px(kx + 2, ky, kuro[2])

    # Lower Steel Rack Beam & Front Vertical Steel Uprights with Bolted Footplates
    c.hline(4, 34, 39, orange[4])
    c.hline(4, 34, 40, orange[3])
    c.hline(4, 34, 41, navy[0])
    # Front left & front right steel angle-iron columns (x=3..5 and x=33..35)
    for ux in (3, 33):
        c.vline(ux, 11, 43, navy[0])
        c.vline(ux + 1, 11, 42, blue[4])
        c.vline(ux + 2, 11, 42, blue[2])
        for hole_y in range(14, 41, 4):
            c.px(ux + 1, hole_y, navy[1])
        c.rect(ux - 1, 42, ux + 3, 43, steel[4])     # steel foot pad

    # FOREGROUND RIGHT: 3/4 Horizontal Stack of 3 Mounted Kei/Car Tires (x=30..45, y=25..45)
    # True 8px tall 3/4 Elliptical Tire Top (x=30..45, y=25..32) with Silver 4-Spoke Rim Inside!
    row_spans = [
        (25, 34, 41),
        (26, 32, 43),
        (27, 31, 44),
        (28, 30, 45),
        (29, 30, 45),
        (30, 31, 44),
        (31, 32, 43),
        (32, 34, 41),
    ]
    for ry, rx1, rx2 in row_spans:
        for rx in range(rx1, rx2 + 1):
            is_border = (rx == rx1 or rx == rx2 or ry in (25, 32))
            if is_border:
                c.px(rx, ry, kuro[3] if (rx + ry <= 63) else kuro[0])
            else:
                c.px(rx, ry, kuro[2] if (rx <= 37 and ry <= 29) else kuro[1])

    # Gleaming Silver 4-Spoke Alloy Wheel Face nested in the 3/4 top ellipse (x=34..41, y=27..30)
    c.rect(34, 27, 41, 30, steel[3])
    c.hline(35, 40, 27, white[6])
    c.hline(34, 41, 28, steel[5])
    c.px(35, 28, kuro[1])                            # dark spoke windows
    c.px(40, 28, kuro[1])
    c.px(35, 30, kuro[1])
    c.px(40, 30, kuro[1])
    c.rect(37, 28, 38, 29, white[6])                 # bright center hub & 4 lug glints

    # 3 Stacked Horizontal Tire Cylindrical Sidewalls & Tread Grooves (y=33..44)
    for tier_idx, y_top in enumerate((33, 37, 41)):
        for dy in range(4):
            ry = y_top + dy
            inset = 1 if dy == 3 else 0
            rx1, rx2 = 30 + inset, 45 - inset
            for rx in range(rx1, rx2 + 1):
                if dy == 3:
                    col = kuro[0]                    # deep horizontal seam between stacked tires
                elif rx in (rx1, rx2):
                    col = kuro[0]
                elif rx <= 34:
                    col = kuro[3] if (rx % 2 == 0) else kuro[2]   # sunlit tread blocks
                elif rx <= 40:
                    col = kuro[2] if ((rx + tier_idx) % 2 == 0) else kuro[1]
                else:
                    col = kuro[1] if (dy == 1) else kuro[0]       # right cylindrical shadow
                c.px(rx, ry, col)

    c.save("jp-j16-tire-rack-stack")


# ---------------------------------------------------------------------------
# 3. jp-j16-tool-chest-red (3x2 = 48x32, Class B)
# Heavy glossy crimson Japanese mechanic rolling multi-drawer tool cabinet
# topped with wrenches, socket set and shop rag.
# ---------------------------------------------------------------------------
def gen_tool_chest_red() -> None:
    c = PixelCanvas(48, 32)
    red = P["red"]
    maple = P["maple"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    blue = P["blue"]
    yellow = P["yellow"]
    stone = P["stone"]
    pave = P["pavement"]

    # Ground contact shadow under rolling caster cabinet
    c.rect(6, 27, 42, 29, pave[0])
    c.hline(8, 41, 30, pave[1])

    # 4 Heavy-Duty Rolling Swivel Caster Wheels (back pair peeking + front pair at y=25..29)
    for wx in (11, 34):
        c.rect(wx, 25, wx + 2, 27, kuro[1])          # far rear wheels
    for wx in (8, 36):
        c.rect(wx, 25, wx + 2, 26, steel[5])         # bright steel caster fork yoke
        c.px(wx, 25, white[6])
        c.rect(wx, 27, wx + 2, 29, kuro[1])          # black polyurethane caster wheel
        c.px(wx, 27, kuro[3])
        c.px(wx + 1, 28, steel[4])                   # axle rivet

    # Tubular Chrome Side Push-Handle on Left (x=3..6, y=10..17)
    c.hline(3, 6, 10, white[6])                      # upper chrome mounting bracket
    c.hline(3, 6, 11, steel[4])
    c.vline(3, 10, 17, white[6])                     # 3/4 chrome push bar
    c.vline(4, 11, 17, steel[4])
    c.hline(3, 6, 17, steel[5])                      # lower chrome bracket

    # Magnetic Side Spray-Can Rack on Right (x=40..44, y=13..22) holding Lube Spray Can!
    # Aerosol spray can (x=41..43, y=12..18: red cap + blue/yellow can)
    c.rect(41, 12, 43, 13, red[4])                   # red aerosol nozzle cap
    c.px(41, 12, red[5])
    c.rect(41, 14, 43, 17, blue[4])                  # Japanese penetrating oil spray can
    c.px(42, 15, yellow[4])
    # Red magnetic tray pocket mounted to right cabinet wall (x=40..44, y=17..22)
    c.box(40, 17, 44, 22, maple[0])
    c.hline(40, 44, 17, red[4])
    c.rect(41, 18, 43, 21, red[2])

    # MAIN GLOSSY CRIMSON ROLLING TOOL CABINET (x=6..40, y=4..25)
    # 1) Class B 7px Deep 3/4 Recessed Top Worktray Surface (y=4..10)
    c.hline(7, 39, 4, maple[0])
    c.vline(6, 5, 25, maple[0])
    c.vline(40, 5, 25, maple[0])
    # Raised crimson rolled steel perimeter rim around top worktray
    c.hline(7, 39, 5, red[4])
    c.vline(7, 5, 10, red[5])
    c.vline(39, 5, 10, red[3])
    # Dark non-slip ribbed rubber workmat inside 3/4 top tray (x=8..38, y=6..10)
    c.rect(8, 6, 38, 10, kuro[1])
    for mx in range(9, 38, 2):
        c.vline(mx, 6, 9, kuro[2])                   # subtle rubber mat ribs

    # TOOLS ON TOP OF THE 3/4 WORKMAT:
    # (a) Open blue metal socket-set case packed with gleaming chrome sockets (x=9..18, y=6..9)
    c.box(9, 6, 18, 9, blue[1])
    c.rect(10, 7, 17, 8, blue[3])
    for sx in (10, 12, 14, 16):
        c.px(sx, 7, white[6])                        # row of chrome 3/8" sockets!
        c.px(sx, 8, steel[5])
    # (b) Pair of gleaming chrome combination wrenches & red screwdriver (x=20..30, y=6..10)
    c.line(20, 9, 26, 6, white[6])                   # upper chrome spanner wrench
    c.px(19, 9, steel[5])                            # open wrench jaw C-tip
    c.px(27, 6, steel[5])
    c.line(22, 10, 29, 8, steel[6])                  # second angled chrome wrench
    c.px(21, 10, white[6])
    c.hline(25, 27, 6, red[4])                       # red screwdriver handle grip
    c.hline(28, 30, 6, steel[6])                     # screwdriver shaft

    # Crisp 1px Glossy Front Cabinet Lip (y=11) + Eave Trim Shadow (y=12)
    c.hline(7, 39, 11, red[5])
    c.hline(8, 22, 11, white[5])                     # specular gloss highlight on front edge
    c.hline(7, 39, 12, maple[1])

    # 2) Glossy Crimson Multi-Drawer Front Face (x=7..39, y=13..25)
    c.rect(7, 13, 39, 24, red[3])
    # Diagonal glossy automotive paint reflection band on left third
    c.rect(8, 13, 14, 24, red[4])
    c.rect(34, 13, 39, 24, red[2])                   # subtle right-side shade
    c.hline(6, 40, 25, maple[0])

    # 4 Horizontal Mechanic Drawers with Full-Width Extruded Chrome Pull Handles:
    # Drawer 1 (slim top socket drawer, y=13..15)
    c.hline(9, 37, 13, white[6])                     # gleaming chrome pull trim
    c.hline(9, 37, 15, maple[0])                     # drawer gap shadow
    c.px(36, 14, white[6])                           # silver keyhole cylinder + KTC red/white badge
    c.px(10, 14, white[6])
    # Drawer 2 (wrench drawer, y=16..18)
    c.hline(9, 37, 16, steel[6])
    c.hline(10, 24, 16, white[6])
    c.hline(9, 37, 18, maple[0])
    # Drawer 3 (pliers/driver drawer, y=19..21)
    c.hline(9, 37, 19, steel[6])
    c.hline(10, 20, 19, white[6])
    c.hline(9, 37, 21, maple[0])
    # Drawer 4 (deep bottom power-tool drawer, y=22..24)
    c.hline(9, 37, 22, steel[6])
    c.hline(10, 18, 22, white[6])
    c.hline(8, 38, 24, maple[1])

    # (c) Draped Mechanic's Light-Blue / Cream Cotton Shop Rag hanging over front-right lip (x=31..38, y=7..15)
    c.rect(31, 7, 37, 10, cw[4])                     # rag bunch lying on top mat
    c.hline(32, 36, 7, cw[5])
    c.px(34, 9, stone[2])                            # tiny authentic oil smudge on rag!
    # Draped cloth tail hanging naturally down over the top two drawers (y=11..15)
    c.rect(32, 11, 37, 13, cw[4])
    c.vline(32, 11, 14, cw[5])
    c.rect(33, 14, 36, 15, cw[3])
    c.px(35, 13, stone[2])
    c.px(31, 11, maple[1])                           # soft fold shadow against red lip

    c.save("jp-j16-tool-chest-red")


# ---------------------------------------------------------------------------
# 4. jp-j16-air-compressor (3x2 = 48x32, Class B)
# Blue horizontal-tank workshop air compressor beside a coiled orange
# pneumatic air hose and impact wrench.
# ---------------------------------------------------------------------------
def gen_air_compressor() -> None:
    c = PixelCanvas(48, 32)
    blue = P["blue"]
    navy = P["navy"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    orange = P["orange"]
    red = P["red"]
    yellow = P["yellow"]
    pave = P["pavement"]

    # Ground contact shadows under compressor wheels, front rubber foot & coiled air hose
    c.rect(4, 26, 31, 29, pave[0])
    c.rect(32, 23, 45, 29, pave[0])
    c.hline(6, 44, 30, pave[1])

    # Far rear wheel peeking behind left side of tank (x=4..8, y=19..23)
    c.rect(4, 19, 8, 23, kuro[1])
    c.px(5, 20, kuro[3])

    # U-Shaped Blue Tubular Pull Handle on Left (x=2..7, y=12..16)
    c.hline(2, 7, 12, blue[5])
    c.hline(3, 7, 13, blue[3])
    c.vline(2, 12, 15, kuro[2])                      # black rubber hand grip
    c.hline(2, 7, 15, blue[3])

    # Front Vibration-Damping Rubber Foot Leg under Right End of Tank (x=26..29, y=24..28)
    c.vline(27, 24, 27, blue[2])
    c.vline(28, 24, 27, navy[1])
    c.rect(26, 27, 29, 28, kuro[1])                  # wide rubber anti-vibration pad
    c.hline(26, 28, 27, kuro[3])

    # HORIZONTAL CYLINDRICAL BLUE STEEL AIR TANK (x=6..32, y=14..25, 12px tall 3/4 cylinder)
    for ry in range(14, 26):
        # Rounded end-dome curvature on left (x=6..8) and right (x=30..32)
        if ry in (14, 25):
            x1, x2 = 9, 29
        elif ry in (15, 24):
            x1, x2 = 7, 31
        else:
            x1, x2 = 6, 32

        for rx in range(x1, x2 + 1):
            is_outline = (ry in (14, 25)) or (rx == x1) or (rx == x2)
            if is_outline:
                col = navy[0]
            elif ry == 15:
                col = blue[4]
            elif ry in (16, 17):
                col = cw[4] if (10 <= rx <= 27 and ry == 16) else blue[5]  # bright 3/4 top highlight!
            elif ry in (18, 19):
                col = blue[4]
            elif ry in (20, 21):
                col = blue[3]
            elif ry in (22, 23):
                col = blue[2]
            else:
                col = navy[1]
            c.px(rx, ry, col)

    # Welded vertical tank seam lines + crisp white/yellow spec decal + brass drain valve
    c.vline(10, 15, 24, blue[3])
    c.vline(28, 15, 24, blue[2])
    c.rect(17, 18, 23, 20, white[5])                 # manufacturer spec plate
    c.hline(17, 23, 18, yellow[4])
    c.px(19, 19, red[4])
    c.px(20, 25, yellow[4])                          # brass moisture drain cock at bottom

    # Near Transport Wheel on Left End of Tank (cx=9, cy=25, 7x7 chunky black rubber tire)
    for dy in range(-3, 4):
        sp = 2 if abs(dy) == 3 else 3
        for dx in range(-sp, sp + 1):
            c.px(9 + dx, 25 + dy, kuro[3] if (dx + dy <= -2) else (kuro[0] if (dx >= 2 or dy >= 2) else kuro[1]))
    c.rect(8, 24, 10, 26, steel[5])                  # silver hubcap
    c.px(8, 24, white[6])
    c.px(9, 25, red[4])                              # red axle cap

    # UPPER PUMP, MOTOR, BELT GUARD & DUAL PRESSURE GAUGES (x=9..29, y=4..14)
    # Dark wire-mesh belt guard cage in back (x=10..23, y=6..13)
    c.box(10, 6, 23, 13, kuro[1])
    for gx in range(11, 23, 2):
        for gy in range(7, 13, 2):
            c.px(gx, gy, kuro[3])
    # Welded blue mounting saddle platform atop tank (x=10..28, y=13..14)
    c.hline(10, 28, 13, blue[5])
    c.hline(10, 28, 14, navy[1])

    # Left: Finned Cast-Iron Compressor Cylinder Head & Black Intake Filter (x=9..16, y=4..13)
    c.rect(11, 5, 16, 12, steel[2])
    for fy in (5, 7, 9, 11):
        c.hline(11, 16, fy, steel[5])                # gleaming horizontal cooling fins!
    c.hline(12, 15, 5, white[6])
    # Black round air-intake filter canister sticking out top-left (x=8..10, y=5..7)
    c.rect(8, 5, 10, 7, kuro[1])
    c.hline(8, 10, 5, kuro[3])
    # Copper/brass high-pressure feed tube curving down into tank with check valve
    c.line(15, 10, 17, 15, orange[4])
    c.px(16, 12, yellow[5])

    # Center-Right: Ribbed Industrial Electric Motor (x=18..25, y=7..13)
    c.box(18, 7, 25, 13, kuro[0])
    c.hline(19, 24, 8, steel[5])                     # 3/4 sunlit motor top
    c.rect(19, 9, 24, 12, steel[3])
    c.hline(19, 24, 10, steel[4])
    c.rect(20, 6, 23, 7, kuro[2])                    # motor capacitor housing on top

    # Right: Red Pressure Switch Box, Brass Regulator & Dual White Dial Gauges (x=24..31, y=4..12)
    c.box(25, 8, 28, 12, red[1])
    c.rect(26, 9, 27, 11, red[4])                    # red auto-cutoff switch box
    c.px(26, 8, red[5])
    # Brass manifold stems connecting both pressure gauges solidly to switch & regulator
    c.vline(26, 7, 8, yellow[4])
    c.hline(28, 30, 8, yellow[4])
    c.px(29, 9, yellow[5])                           # brass quick-coupler outlet
    # Two crisp round white dial pressure gauges (tank psi & regulated psi)
    for gx, gy in [(25, 4), (29, 5)]:
        c.rect(gx, gy, gx + 2, gy + 2, steel[4])
        c.rect(gx, gy, gx + 1, gy + 1, white[6])
        c.px(gx + 1, gy + 1, red[4])                 # tiny red gauge needle!

    # RIGHT SIDE: COILED ORANGE PNEUMATIC AIR HOSE & IMPACT WRENCH (x=30..46, y=9..29)
    # Orange lead hose dropping from brass quick-coupler down to floor coil
    c.line(30, 9, 32, 15, orange[4])
    c.line(32, 15, 33, 21, orange[3])

    # 3/4 Elliptical Stack of Coiled Bright-Orange Air Hose on Floor (x=32..45, y=20..27)
    # Outer loop (14x8 ellipse) + inner loop rings with dark coil gaps so it reads as coiled hose!
    c.hline(35, 42, 20, orange[5])
    c.hline(33, 44, 21, orange[4])
    c.hline(35, 42, 21, red[2])                      # dark groove between outer & inner coil
    c.hline(32, 45, 22, orange[5])
    c.hline(35, 42, 22, orange[4])
    c.rect(32, 23, 45, 24, orange[3])
    # Open center hole of hose coil showing dark shadow / floor
    c.rect(36, 23, 41, 24, pave[0])
    c.hline(35, 42, 25, orange[5])                   # sunlit front top of lower hose loops
    c.hline(33, 44, 26, orange[4])
    c.hline(35, 42, 27, red[2])

    # Pneumatic Pistol-Grip Impact Wrench resting in front of hose coil (x=36..45, y=23..29)
    # Brass hose swivel fitting into bottom of pistol grip
    c.px(38, 28, yellow[4])
    c.line(35, 27, 37, 28, orange[4])
    # Black composite pistol grip & motor housing (x=38..42, y=24..28)
    c.rect(38, 24, 41, 26, kuro[2])
    c.hline(38, 41, 24, kuro[4])                     # 3/4 top of impact gun body
    c.rect(38, 26, 40, 28, kuro[1])                  # angled pistol handle
    c.px(40, 26, red[4])                             # red trigger button!
    # Brushed aluminum front hammer clutch cone & 1/2" square drive anvil (x=42..45, y=24..26)
    c.rect(42, 24, 44, 26, steel[5])
    c.hline(42, 43, 24, white[6])
    c.px(45, 25, kuro[3])                            # dark hardened impact socket tip

    c.save("jp-j16-air-compressor")


# ---------------------------------------------------------------------------
# 5. jp-j16-oil-drum-stand (3x2 = 48x32, Class B)
# Pair of colorful blue and red 200L Japanese garage motor-oil steel drums
# with hand pump and drip catch pan.
# ---------------------------------------------------------------------------
def gen_oil_drum_stand() -> None:
    c = PixelCanvas(48, 32)
    blue = P["blue"]
    navy = P["navy"]
    red = P["red"]
    maple = P["maple"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    yellow = P["yellow"]
    orange = P["orange"]
    cha = P["cha"]
    pave = P["pavement"]

    # Ground contact shadow under drum stand & galvanized drip catch pan
    c.rect(3, 27, 45, 30, pave[0])
    c.hline(5, 44, 31, pave[1])

    # Low Steel Drum Spill Pallet / Floor Stand under the two 200L drums (x=4..36, y=25..29)
    c.box(4, 25, 36, 29, steel[0])
    c.hline(5, 35, 26, steel[4])
    c.rect(5, 27, 35, 28, steel[2])
    for slot_x in (9, 17, 24, 31):
        c.px(slot_x, 28, kuro[0])                    # forklift tine pocket slots

    def draw_200l_drum(
        x0: int,
        y_top: int,
        ramp: list[RGBA],
        dark_ramp: list[RGBA],
        stripe_accent: RGBA,
    ) -> None:
        """
        Draws a 14px-wide 200L steel oil drum (x0..x0+13) with a true 6px-tall
        3/4 elliptical recessed chime top lid (y_top..y_top+5) and ribbed cylindrical
        body (y_top+6..y_top+20), matching view34-guide 'barrel: ellipse top'.
        """
        # 1) 6px tall 3/4 Elliptical Top Lid (y_top..y_top+5)
        lid_spans = [
            (0, 2, 11),
            (1, 1, 12),
            (2, 0, 13),
            (3, 0, 13),
            (4, 1, 12),
            (5, 2, 11),
        ]
        for dy, dx1, dx2 in lid_spans:
            ry = y_top + dy
            for dx in range(dx1, dx2 + 1):
                rx = x0 + dx
                is_outer = (dy == 0) or (dx == dx1) or (dx == dx2)
                is_front_lip = (dy == 5) or (dy == 4 and dx in (dx1 + 1, dx2 - 1))
                if is_outer and dy == 0:
                    c.px(rx, ry, dark_ramp[0])
                elif is_front_lip:
                    c.px(rx, ry, ramp[5] if dx <= 9 else ramp[4])  # smooth raised front chime rim!
                elif is_outer:
                    c.px(rx, ry, dark_ramp[0])
                elif dy == 1:
                    c.px(rx, ry, dark_ramp[2])       # recessed shadow inside back rim
                else:
                    c.px(rx, ry, ramp[4] if dx <= 8 else ramp[3])

        # Silver 2-inch & 3/4-inch drum bung plugs on recessed lid
        c.px(x0 + 3, y_top + 2, white[6])
        c.px(x0 + 4, y_top + 2, steel[4])
        c.px(x0 + 10, y_top + 3, steel[5])

        # 2) Ribbed Cylindrical Steel Body (y_top+6 .. y_top+20)
        for by in range(y_top + 6, y_top + 21):
            rel = by - (y_top + 6)
            is_bottom_curve = (rel == 14)
            dx1, dx2 = (2, 11) if is_bottom_curve else (0, 13)
            for dx in range(dx1, dx2 + 1):
                rx = x0 + dx
                if dx in (dx1, dx2) or is_bottom_curve:
                    col = dark_ramp[0]
                else:
                    # Smooth left-lit cylindrical column shading
                    if dx == 1:
                        base_idx = 2
                    elif dx in (2, 3, 4):
                        base_idx = 4
                    elif dx in (5, 6, 7, 8):
                        base_idx = 3
                    elif dx in (9, 10):
                        base_idx = 2
                    else:
                        base_idx = 1

                    # Pressed rolling hoop ribs at rel=3..4 and rel=9..10
                    if rel in (3, 9):
                        col = ramp[min(5, base_idx + 1)]
                    elif rel in (4, 10):
                        col = dark_ramp[1] if base_idx <= 2 else ramp[max(1, base_idx - 1)]
                    # Crisp white & accent brand band between the rolling ribs (rel=5..7)
                    elif rel in (5, 6, 7):
                        if rel == 6 and 3 <= dx <= 9:
                            col = stripe_accent
                        else:
                            col = white[6] if dx in (2, 3, 4) else (white[5] if dx <= 9 else cw[2])
                    else:
                        col = ramp[base_idx]
                        if dx == 3 and rel in (1, 2, 11, 12):
                            col = ramp[5]            # glossy vertical enamel highlight
                c.px(rx, by, col)

    # Drum 1 (Left): Bright Blue 200L Motor-Oil Steel Drum (x=5..18, y=6..26)
    draw_200l_drum(5, 6, blue, navy, yellow[4])

    # Drum 2 (Center-Right, staggered 1px lower): Glossy Red 200L Motor-Oil Drum (x=20..33, y=7..27)
    draw_200l_drum(20, 7, red, maple, orange[4])

    # Tall Rotary Hand-Crank Drum Oil Pump mounted into Red Drum's Bung (x=23..40, y=1..15)
    # Threaded bung collar & vertical steel suction pipe at x=29, y=4..10
    c.rect(28, 9, 30, 10, steel[4])
    c.vline(29, 4, 9, steel[5])
    c.vline(28, 5, 9, white[6])
    # Cast-iron round rotary vane pump housing (x=26..30, y=3..7)
    c.box(26, 3, 30, 7, steel[1])
    c.rect(27, 4, 29, 6, steel[4])
    c.px(27, 4, white[6])
    # Crank arm + red wooden handle grip (x=23..27, y=1..4)
    c.line(27, 4, 25, 2, steel[5])
    c.px(26, 3, white[6])
    c.rect(23, 1, 25, 2, red[4])                     # red hand-crank knob
    c.px(23, 1, red[5])
    # Curved chrome gooseneck discharge spout arching right over drip catch pan (x=30..39, y=2..13)
    c.hline(30, 36, 3, white[6])
    c.hline(31, 37, 4, steel[4])
    c.vline(38, 4, 11, white[6])
    c.vline(39, 5, 11, steel[4])
    c.px(38, 12, steel[5])                           # nozzle tip
    c.px(38, 14, yellow[3])                          # golden motor-oil droplet falling!

    # Galvanized Steel 3/4 Rectangular Drip Catch Pan under Pump Spout (x=33..45, y=20..29)
    # 5px open 3/4 top tray (y=20..24) + 1px bright front rim (y=25) + 3px front pan wall (y=26..28)
    c.hline(34, 44, 20, steel[5])
    c.vline(33, 21, 28, steel[2])
    c.vline(45, 21, 28, steel[1])
    # Left half inside pan: dark glossy amber/black waste oil pool directly below spout!
    c.rect(34, 21, 39, 24, kuro[0])
    c.px(37, 22, cha[3])                             # warm amber motor-oil tint
    c.px(38, 22, white[5])                           # tiny liquid ripple highlight under oil drop!
    # Right half inside pan: perforated galvanized drain grate holding a 1L oil measuring pitcher
    for gy in range(21, 25):
        for gx in range(40, 45):
            c.px(gx, gy, steel[4] if ((gx + gy) % 2 == 0) else kuro[1])
    # Translucent plastic oil measuring jug sitting on drain grate (x=41..43, y=18..22)
    c.rect(41, 18, 43, 21, cw[5])
    c.hline(41, 43, 20, yellow[3])                   # golden fresh oil inside jug
    c.px(44, 19, cw[4])                              # tiny jug handle
    # Front rim & galvanized pan wall
    c.hline(33, 45, 25, white[6])                    # crisp 1px front catch-pan lip
    c.rect(34, 26, 44, 28, steel[4])
    c.hline(34, 44, 28, steel[2])
    c.hline(33, 45, 29, steel[1])

    c.save("jp-j16-oil-drum-stand")


# ---------------------------------------------------------------------------
# 6. jp-j16-bike-repair-std (3x3 = 48x48, Class A)
# Cozy Japanese neighborhood bicycle-shop wooden pegboard workbench hung with
# spare bike tires, gears, pump and wrenches.
# ---------------------------------------------------------------------------
def gen_bike_repair_std() -> None:
    c = PixelCanvas(48, 48)
    wood = P["wood"]
    cedar = P["cedar"]
    fw = P["floorwood"]
    straw = P["straw"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cream = P["cream"]
    blue = P["blue"]
    red = P["red"]
    yellow = P["yellow"]
    green = P["green"]
    cha = P["cha"]
    pave = P["pavement"]

    # Ground contact shadow under wooden workbench & side floor pump
    c.rect(3, 42, 46, 45, pave[0])
    c.hline(5, 45, 46, pave[1])

    # 1) UPPER WOODEN PEGBOARD TOOL CABINET BACKWALL (x=4..38, y=2..24)
    # Class A 5px Deep 3/4 Top Wooden Shelf Cap (y=2..6) + 1px front edge (y=7)
    c.hline(5, 37, 2, wood[0])
    c.rect(4, 3, 38, 6, cedar[4])                    # 3/4 sunlit cedar top shelf plane!
    c.hline(5, 37, 3, cedar[5])
    # Small shop items resting on top of the pegboard header shelf (green grease tub & red oiler can)
    c.rect(8, 1, 11, 4, green[3])
    c.hline(8, 11, 1, green[5])
    c.rect(31, 1, 33, 4, red[4])
    c.px(32, 0, steel[6])                            # needle spout of red cycle-oil can
    c.hline(4, 38, 7, cedar[6])                      # crisp 1px front lip of upper cap
    c.hline(4, 38, 8, wood[1])                       # under-cap eave shadow

    # Timber outer stiles & warm perforated wooden pegboard panel (x=4..38, y=9..24)
    c.vline(4, 3, 24, wood[0])
    c.vline(38, 3, 24, wood[0])
    c.vline(5, 9, 24, wood[4])
    c.vline(37, 9, 24, wood[3])
    c.rect(6, 9, 36, 23, cedar[4])
    for py in range(10, 23, 2):
        for px0 in range(7, 36, 2):
            c.px(px0, py, cedar[2])                  # neat wooden pegboard hole grid!

    # SPARE PARTS & TOOLS HUNG ON THE WOODEN PEGBOARD:
    # (a) Left: Two overlapping hung spare bicycle tires (black rubber + cream gumwall, x=7..18, y=9..20)
    # Cream/tan gumwall tire behind (center 14, 15, radius 4)
    gum_pts = [
        (-1, -4), (0, -4), (1, -4), (-1, 4), (0, 4), (1, 4),
        (-4, -1), (-4, 0), (-4, 1), (4, -1), (4, 0), (4, 1),
        (-3, -2), (-2, -3), (3, -2), (2, -3), (-3, 2), (-2, 3), (3, 2), (2, 3),
    ]
    for dx, dy in gum_pts:
        c.px(14 + dx, 15 + dy, cream[5] if (dx + dy <= 0) else cha[4])
    # Classic black 26" commuter tire hung on front hook (center 11, 14, radius 4)
    for dx, dy in gum_pts:
        c.px(11 + dx, 14 + dy, kuro[3] if (dx + dy <= -2) else kuro[0])
    c.px(11, 9, steel[6])                            # steel peg hook

    # (b) Center: Pair of gleaming silver bicycle chainring sprockets / gears & roller chain (x=20..27)
    # Large 7x7 silver toothed chainring (center 23, 13)
    gear_ring = [
        (-1, -3), (0, -3), (1, -3), (-1, 3), (0, 3), (1, 3),
        (-3, -1), (-3, 0), (-3, 1), (3, -1), (3, 0), (3, 1),
        (-2, -2), (2, -2), (-2, 2), (2, 2),
    ]
    for dx, dy in gear_ring:
        c.px(23 + dx, 13 + dy, white[6] if ((dx + dy) % 2 == 0 and dx + dy <= 0) else steel[4])
    c.px(23, 13, steel[5])                           # crank spider hub
    # Smaller 5x5 rear cassette gear below-left (center 21, 20)
    for dx, dy in [(-1, -2), (0, -2), (1, -2), (-1, 2), (0, 2), (1, 2), (-2, -1), (-2, 0), (-2, 1), (2, -1), (2, 0), (2, 1)]:
        c.px(21 + dx, 20 + dy, steel[5] if (dx + dy <= 0) else steel[3])
    # Hanging brass/dark bicycle roller chain loop at x=26..27, y=14..22
    c.vline(26, 14, 21, kuro[1])
    c.vline(27, 14, 21, straw[4])
    c.px(26, 22, kuro[2])

    # (c) Right: Graduated rack of 4 chrome pedal/cone wrenches & red-grip spoke tool (x=29..35, y=10..21)
    wrench_lengths = [(29, 10), (31, 9), (33, 8), (35, 7)]
    for wx, wlen in wrench_lengths:
        c.px(wx, 10, white[6])                       # open wrench jaw head
        c.px(wx, 11, steel[4])
        c.vline(wx, 12, 10 + wlen, steel[5])
        if wx == 29:
            c.vline(wx, 16, 20, red[4])              # red vinyl-dipped pedal wrench handle!
        elif wx == 33:
            c.vline(wx, 15, 18, blue[4])             # blue park-tool style handle grip!

    # 2) THICK 3/4 SOLID WOODEN WORKBENCH COUNTER & LOWER STORAGE (x=3..39, y=24..44)
    # 7px Deep 3/4 Butcher-Block Timber Tabletop (y=24..30) + 1px bright bevel (y=31) + shadow (y=32)
    c.hline(4, 38, 24, wood[1])
    c.rect(3, 25, 39, 30, fw[4])                     # rich warm golden workbench top plane!
    c.hline(4, 38, 25, fw[5])
    # Subtle horizontal wood-plank laminations across tabletop
    c.hline(4, 38, 27, cedar[4])
    c.hline(4, 38, 29, fw[3])
    c.hline(3, 39, 31, cedar[6])                     # crisp 1px sunlit front tabletop edge!
    c.hline(4, 38, 32, wood[0])                      # deep eave shadow under overhang
    c.vline(3, 25, 31, wood[0])
    c.vline(39, 25, 31, wood[0])

    # Items on the 3/4 Workbench Top:
    # (a) Heavy blue cast-iron bench vise clamped at front-left corner (x=5..10, y=26..33)
    c.rect(6, 26, 10, 29, blue[3])
    c.hline(6, 10, 26, steel[6])                     # hardened steel vise jaws
    c.hline(6, 10, 28, white[6])
    c.rect(7, 30, 9, 32, blue[2])                    # front clamping screw nose
    c.hline(5, 11, 33, steel[5])                     # silver T-bar vise handle hanging in front!
    # (b) Dark rubber workmat with truing hub, green tire-patch tin & screwdriver (x=14..26, y=25..29)
    c.rect(14, 26, 25, 29, kuro[1])
    c.rect(16, 26, 18, 28, steel[5])                 # silver bicycle hub assembly
    c.px(17, 27, white[6])
    c.rect(21, 26, 23, 28, yellow[4])                # classic yellow/red rubber patch-kit tin!
    c.px(22, 27, red[4])
    # (c) Wooden small-parts & valve tray on right of benchtop (x=29..36, y=25..29)
    c.box(29, 25, 36, 29, wood[2])
    c.rect(30, 26, 32, 28, wood[1])
    c.rect(33, 26, 35, 28, wood[1])
    c.px(31, 27, steel[6])                           # shiny brass/silver Schrader/Dunlop valves
    c.px(34, 27, yellow[4])

    # Sturdy Wooden Legs, Twin Tool Drawers & Open Lower Crate Shelf (x=4..38, y=33..44)
    # Four corner legs (front pair x=4..6 & x=36..38)
    for lx in (4, 36):
        c.vline(lx, 32, 44, wood[0])
        c.vline(lx + 1, 33, 44, wood[4])
        c.vline(lx + 2, 33, 44, wood[2])
    # Twin wooden tool drawers (x=7..20 and x=21..35, y=33..36)
    c.rect(7, 33, 35, 36, wood[3])
    c.vline(21, 33, 36, wood[0])                     # center drawer divider
    c.hline(7, 35, 36, wood[0])
    c.hline(12, 15, 34, yellow[4])                   # brass cup drawer pulls
    c.hline(27, 30, 34, yellow[4])
    # Open dark recess & lower slatted wooden shelf (y=37..42)
    c.rect(7, 37, 35, 40, kuro[0])
    c.hline(7, 35, 41, cedar[4])                     # lower wooden shelf plank
    c.hline(7, 35, 42, wood[1])
    # Blue plastic parts bin & kraft cardboard tube box on lower shelf!
    c.rect(9, 37, 18, 40, blue[3])
    c.hline(9, 18, 37, blue[4])
    c.rect(22, 37, 32, 40, straw[3])
    c.hline(22, 32, 37, straw[4])
    c.px(26, 39, red[3])

    # 3) BESIDE WORKBENCH ON RIGHT: Classic Japanese T-Handle Bicycle Floor Pump (x=40..46, y=24..44)
    # Wooden T-bar pump handle (x=40..45, y=24..25)
    c.hline(40, 45, 24, fw[5])
    c.hline(40, 45, 25, wood[2])
    c.vline(42, 26, 28, steel[5])                    # silver plunger shaft
    # Tall crimson-red steel air pump cylinder barrel (x=42..43, y=29..42)
    c.vline(42, 29, 42, red[4])
    c.vline(43, 29, 42, red[2])
    c.hline(42, 43, 29, steel[5])                    # chrome barrel cap
    # Cast-iron double-foot stirrup base (x=40..45, y=42..44)
    c.hline(40, 45, 43, kuro[2])
    c.hline(40, 45, 44, kuro[0])
    # Black rubber pump hose looping down and clipping near top with brass chuck
    c.line(41, 41, 40, 35, kuro[1])
    c.line(40, 35, 41, 30, kuro[2])
    c.px(41, 29, yellow[4])                          # brass Dunlop valve clip!

    c.save("jp-j16-bike-repair-std")


# ---------------------------------------------------------------------------
# 7. jp-j16-car-battery-chg (2x2 = 32x32, Class B)
# Compact rolling red-and-black garage car-battery charger cart with heavy red
# and black jumper clamps and spare battery.
# ---------------------------------------------------------------------------
def gen_car_battery_chg() -> None:
    c = PixelCanvas(32, 32)
    red = P["red"]
    maple = P["maple"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    blue = P["blue"]
    yellow = P["yellow"]
    green = P["green"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow under rolling charger cart, cables & spare 12V battery
    c.rect(2, 26, 30, 29, pave[0])
    c.hline(4, 29, 30, pave[1])

    # 1) ROLLING RED-AND-BLACK GARAGE BATTERY CHARGER CART (x=2..17, y=2..28)
    # Upright black tubular steel pull handle at rear-top (x=5..14, y=2..7)
    c.hline(6, 13, 2, kuro[3])
    c.hline(7, 12, 2, red[4])                        # red rubber center cushioned grip!
    c.hline(7, 12, 3, red[2])
    c.vline(5, 3, 7, kuro[2])
    c.vline(14, 3, 7, kuro[1])

    # Side & rear black rubber transport wheels (x=2..4 & x=15..17, y=22..27) + front foot
    c.rect(2, 22, 4, 27, kuro[1])
    c.vline(2, 23, 26, kuro[3])
    c.px(3, 24, steel[5])                            # silver wheel axle cap
    c.rect(15, 22, 17, 27, kuro[0])
    c.px(16, 24, steel[4])
    c.rect(6, 27, 8, 28, kuro[2])                    # front rubber stabilizer foot
    c.rect(11, 27, 13, 28, kuro[2])

    # Main Charger Steel Cabinet Body (x=4..15, y=6..26)
    c.vline(4, 7, 26, maple[0])
    c.vline(15, 7, 26, maple[0])
    c.hline(5, 14, 6, maple[0])
    # Class B 5px Deep 3/4 Glossy Red Steel Top Lid (y=7..11) + 1px front lip (y=11)
    c.rect(5, 7, 14, 10, red[4])
    c.hline(5, 13, 7, red[5])
    # Cooling vent slots stamped on top plane
    for vx in (7, 9, 11):
        c.px(vx, 9, maple[1])
    c.hline(5, 14, 11, white[5])                     # crisp 1px front edge highlight!

    # Upper Black Instrument & Ammeter Control Panel (x=5..14, y=12..17)
    c.rect(5, 12, 14, 17, kuro[1])
    c.hline(5, 14, 12, kuro[3])
    # Crisp white analog ammeter dial on left (x=6..9, y=13..15)
    c.rect(6, 13, 9, 15, white[6])
    c.px(7, 14, red[4])                              # red ammeter charging needle!
    c.px(8, 15, kuro[2])
    # Green/red LED charge indicators & rotary 12V/24V boost knobs on right (x=11..13)
    c.px(11, 13, green[4])
    c.px(13, 13, red[4])
    c.px(11, 15, steel[6])                           # rotary current selector knob
    c.px(13, 15, yellow[4])                          # boost toggle

    # Lower Glossy Crimson Transformer Housing with Louvers (x=5..14, y=18..26)
    c.rect(5, 18, 14, 25, red[3])
    c.vline(5, 18, 25, red[4])
    c.hline(5, 14, 18, red[4])
    for ly in (20, 22, 24):
        c.hline(6, 11, ly, maple[0])                 # horizontal cooling louvers
    # Yellow high-amp lightning warning badge at lower-right
    c.rect(12, 19, 13, 21, yellow[4])
    c.px(12, 19, yellow[5])
    c.hline(4, 15, 26, maple[0])

    # 2) SPARE 12V JAPANESE AUTOMOTIVE BATTERY BESIDE CART (x=19..29, y=16..27)
    # 5px Deep 3/4 Blue-and-Black Polypropylene Top Cover (y=16..20)
    c.box(19, 16, 29, 27, kuro[0])
    c.rect(20, 17, 28, 19, blue[3])                  # classic blue-topped Japanese JIS battery!
    c.hline(20, 28, 17, blue[4])
    # Row of 6 yellow electrolyte vent caps across battery top
    for cx0 in (21, 23, 25, 27):
        c.px(cx0, 18, yellow[4])
    c.hline(20, 28, 20, blue[5])                     # crisp 1px front top edge of battery!
    # Translucent white polypropylene lower battery case (y=21..26)
    c.rect(20, 21, 28, 26, cw[4])
    c.vline(20, 21, 26, white[6])                    # left sunlit plastic highlight
    c.hline(21, 27, 23, blue[4])                     # blue brand & electrolyte level band
    c.px(22, 24, red[4])                             # '12V' red badge dot

    # Lead terminal posts on battery 3/4 top (+ on left x=21, - on right x=27)
    c.px(21, 16, steel[5])
    c.px(27, 16, steel[5])

    # 3) HEAVY RED (+) & BLACK (-) JUMPER CABLES AND ALLIGATOR CLAMPS
    # Black negative (-) jumper cable looping across front floor up to right (-) post
    c.hline(14, 26, 28, kuro[1])
    c.hline(15, 25, 27, kuro[3])
    c.line(27, 27, 30, 22, kuro[1])
    c.line(30, 22, 29, 17, kuro[2])
    # Heavy black/silver negative alligator clamp biting (-) terminal at (27..29, 14..16)
    c.rect(27, 14, 29, 15, kuro[3])
    c.px(27, 16, white[6])                           # gleaming steel jaw biting post!
    c.px(28, 15, steel[5])

    # Heavy red positive (+) jumper cable looping gracefully from charger panel to (+) post
    c.line(13, 24, 17, 26, red[3])
    c.line(13, 23, 17, 25, red[4])
    c.line(17, 25, 18, 19, red[4])
    c.line(18, 25, 19, 19, red[2])
    # Heavy crimson insulated alligator jumper clamp with copper jaw biting (+) post (x=18..22, y=14..17)
    c.rect(18, 14, 21, 15, red[4])
    c.hline(19, 21, 14, red[5])
    c.px(21, 15, orange[4])                          # copper clamp jaw!
    c.px(21, 16, yellow[5])

    c.save("jp-j16-car-battery-chg")


# ---------------------------------------------------------------------------
# 8. jp-j16-garage-shutter (4x3 = 64x48, Class A)
# Weathered corrugated-steel Japanese street-level auto-repair garage rolling
# shutter raised halfway revealing dark tool shelves inside.
# ---------------------------------------------------------------------------
def gen_garage_shutter() -> None:
    c = PixelCanvas(64, 48)
    ibushi = P["ibushi"]
    steel = P["steel"]
    concrete = P["concrete"]
    pave = P["pavement"]
    asphalt = P["asphalt"]
    kuro = P["kuro"]
    ink = P["ink"]
    white = P["white"]
    cw = P["coolwhite"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    blue = P["blue"]
    mid = P["midori"]
    cha = P["cha"]
    straw = P["straw"]

    # Street-level concrete driveway threshold apron & shutter track (x=2..61, y=42..46)
    c.rect(2, 42, 61, 45, concrete[3])
    c.hline(3, 60, 42, concrete[4])
    c.hline(10, 53, 43, pave[1])                     # recessed steel shutter floor groove
    c.hline(2, 61, 45, pave[1])
    c.hline(4, 59, 46, pave[0])                      # subtle street curb shadow

    # 1) OVERHEAD 3/4 ROLLED-SHUTTER HOOD HOUSING & CONCRETE LINTEL (x=3..60, y=2..12)
    # Class A 7px Deep 3/4 Rectangular Top Plane (y=2..8) + 1px Front Lip (y=9) + Fascia (y=10..12)
    c.hline(4, 59, 2, ibushi[1])
    c.rect(3, 3, 60, 8, ibushi[5])                   # 3/4 sunlit galvanized shutter box top!
    c.hline(4, 59, 3, ibushi[6])
    c.hline(6, 52, 4, cw[4])                         # top-left metallic sky reflection
    # Panel seam ribs & weathered rust flecks on top of shutter hood box
    for sx in (15, 27, 39, 51):
        c.vline(sx, 3, 8, ibushi[3])
        c.vline(sx + 1, 3, 8, ibushi[6])
    c.px(19, 6, cha[4])                              # subtle Showa roof rust patina
    c.px(44, 5, cha[3])
    c.px(45, 6, cha[4])

    # Crisp 1px Front Hood Drip Edge (y=9) + Front Fascia with Green Shop Nameplate (y=10..12)
    c.hline(3, 60, 9, ibushi[7])
    c.rect(3, 10, 60, 11, ibushi[4])
    c.hline(3, 60, 12, ibushi[1])                    # deep eave shadow above shutter slats
    c.vline(3, 3, 12, ibushi[1])
    c.vline(60, 3, 12, ibushi[1])
    # Bolted inspection end-plates on hood box ends
    c.rect(4, 10, 8, 11, ibushi[3])
    c.px(5, 10, white[5])
    c.rect(55, 10, 59, 11, ibushi[3])
    c.px(58, 10, white[5])
    # Classic vintage green-and-white Japanese '自動車整備' shop plate on center fascia (x=22..41, y=9..11)
    c.box(22, 9, 41, 12, mid[1])
    c.rect(23, 10, 40, 11, mid[3])
    for gx in (25, 26, 29, 31, 33, 34, 37, 38):
        c.px(gx, 10, white[6])

    # 2) LEFT & RIGHT STEEL SHUTTER GUIDE PILLARS WITH HAZARD BUMPERS (x=4..9 & x=54..59, y=13..43)
    for px0, is_left in [(4, True), (54, False)]:
        c.vline(px0, 13, 43, ibushi[1])
        c.vline(px0 + 5, 13, 43, ibushi[1])
        c.rect(px0 + 1, 13, px0 + 4, 33, concrete[4] if is_left else concrete[3])
        c.vline(px0 + 1, 13, 33, concrete[5] if is_left else concrete[4])
        # Inner steel U-channel shutter guide track
        track_x = px0 + 4 if is_left else px0 + 1
        c.vline(track_x, 13, 43, steel[2])
        # Weather stain near pillar base + yellow/black rubber bumper guard (y=34..43)
        c.px(px0 + 2, 32, cha[3])
        for by in range(34, 44):
            for bx in range(px0 + 1, px0 + 5):
                is_yel = ((bx + by) // 2) % 2 == 0
                c.px(bx, by, yellow[4] if is_yel else kuro[1])

    # 3) WEATHERED CORRUGATED-STEEL ROLLING SHUTTER — RAISED HALFWAY (x=10..53, y=13..27)
    for sy in range(13, 26):
        is_ridge = ((sy - 13) % 2 == 0)
        for sx in range(10, 54):
            if sx in (10, 53):
                col = steel[1]                       # deep groove inside side guide rails
            elif is_ridge:
                # Sunlit upper half vs slightly shaded right side
                col = ibushi[6] if (14 <= sx <= 34 and sy >= 15) else ibushi[5]
            else:
                col = ibushi[2] if (sy == 13) else ibushi[3]
            c.px(sx, sy, col)

    # Authentic weathered street patina on corrugated slats: faded blue shop band & light rust streaks
    for sx in range(13, 51):
        if sx not in (24, 25, 38):
            c.px(sx, 19, blue[3] if (sx <= 34) else blue[2])
    for rx, ry in [(15, 16), (16, 17), (15, 23), (36, 15), (46, 21), (47, 22), (46, 23), (28, 24)]:
        c.px(rx, ry, cha[4] if (ry % 2 == 1) else cha[3])
    # Heavy Galvanized Bottom T-Bar Locking Rail (y=26..27) with Keyhole Plate & Hand Pulls
    c.hline(10, 53, 26, cw[4])
    c.hline(10, 53, 27, steel[2])
    c.rect(20, 26, 23, 27, kuro[1])                  # left recessed hand-lift slot
    c.rect(40, 26, 43, 27, kuro[1])                  # right recessed hand-lift slot
    c.rect(30, 26, 33, 27, white[6])                 # center chrome cylinder lock plate
    c.px(31, 27, kuro[1])

    # 4) DARK RECESSED GARAGE INTERIOR REVEALED UNDER HALF-OPEN SHUTTER (x=10..53, y=28..42)
    # Deep cast shadow directly below shutter bottom bar (y=28..29) + dim garage backwall & floor
    c.rect(10, 28, 53, 29, ink[0])
    c.rect(10, 30, 53, 38, kuro[0])                  # dark recessed garage wall
    c.rect(10, 39, 53, 42, asphalt[1])               # dim interior concrete floor
    c.hline(10, 53, 39, asphalt[0])
    # Diagonal daylight triangle entering bottom-left of garage floor
    c.rect(11, 40, 25, 42, asphalt[2])

    # Dangling braided shutter pull-cord hanging down on right (x=49, y=28..32)
    c.vline(49, 28, 31, straw[3])
    c.px(49, 32, red[3])                             # red plastic pull ring!

    # DARK TOOL SHELVES & WORKSHOP GEAR INSIDE THE RECESSED GARAGE:
    # (a) Left Dark Steel Tool Shelving Unit (x=12..26, y=30..40)
    c.vline(12, 30, 40, steel[2])
    c.vline(26, 30, 40, steel[1])
    c.hline(12, 26, 33, steel[3])                    # upper interior tool shelf
    c.hline(12, 26, 37, steel[3])                    # middle interior tool shelf
    # Dimly lit red mechanic toolbox on upper shelf (x=14..19, y=30..32)
    c.rect(14, 30, 19, 32, red[2])
    c.hline(14, 18, 30, red[3])
    c.px(16, 31, steel[4])
    # Blue & yellow motor-oil cans on upper-right & middle shelves
    c.rect(21, 30, 23, 32, blue[2])
    c.px(21, 30, blue[3])
    c.rect(14, 34, 16, 36, yellow[2])
    c.px(14, 34, yellow[3])
    c.rect(18, 34, 21, 36, mid[2])                   # green parts bin
    c.rect(23, 35, 25, 36, steel[3])                 # silver socket box
    # Spare black tire resting under bottom shelf (x=14..22, y=38..40)
    c.rect(14, 38, 22, 40, kuro[1])
    c.hline(15, 21, 38, kuro[2])

    # (b) Center Recessed Bay: Dim red hydraulic floor-jack handle & creeper silhouette (x=29..36, y=33..41)
    c.line(31, 33, 32, 39, steel[3])                 # upright jack pumping handle
    c.rect(30, 39, 35, 41, red[2])                   # low red hydraulic floor jack body
    c.px(31, 39, red[3])
    c.px(35, 40, steel[4])                           # silver saddle cup

    # (c) Right Dark Steel Tool Shelf & Hanging Wrench Pegs (x=39..51, y=30..40)
    c.vline(39, 30, 40, steel[2])
    c.vline(51, 30, 40, steel[1])
    c.hline(39, 51, 34, steel[3])
    c.hline(39, 51, 38, steel[2])
    # Hanging silver wrenches glinting faintly in back-right (x=41, 43, 45)
    for wx in (41, 43, 45):
        c.vline(wx, 30, 32, steel[4])
    # Coiled dim orange pneumatic hose & blue battery box on right shelf
    c.rect(47, 31, 50, 33, orange[2])
    c.px(48, 31, orange[3])
    c.rect(41, 35, 45, 37, blue[2])
    c.hline(41, 44, 35, blue[3])
    c.rect(47, 35, 49, 37, red[2])

    c.save("jp-j16-garage-shutter")


# ---------------------------------------------------------------------------
# 9. jp-j16-used-car-flags (4x2 = 64x32, Class A)
# Festive overhead triangle pennant string and bright yellow price-card stand
# from a Japanese roadside used-car lot.
# ---------------------------------------------------------------------------
def gen_used_car_flags() -> None:
    c = PixelCanvas(64, 32)
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    maple = P["maple"]
    blue = P["blue"]
    navy = P["navy"]
    green = P["green"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    pave = P["pavement"]

    # Ground contact shadows under left pole block, right pole block & center yellow price stand
    c.rect(3, 27, 13, 30, pave[0])
    c.rect(51, 27, 61, 30, pave[0])
    c.rect(19, 27, 45, 30, pave[0])
    c.hline(21, 44, 31, pave[1])

    # 1) LEFT & RIGHT WEIGHTED 3/4 ANCHOR BASES & GALVANIZED STEEL PENNANT POLES
    for bx, px0 in [(3, 7), (51, 55)]:
        # Class A 4px Deep 3/4 Blue-Painted Weighted Steel/Concrete Anchor Block (x=bx..bx+8, y=23..29)
        c.box(bx, 23, bx + 8, 29, navy[0])
        c.rect(bx + 1, 24, bx + 7, 26, blue[4])      # 3/4 top surface of weighted block!
        c.hline(bx + 1, bx + 7, 24, blue[5])
        c.hline(bx + 1, bx + 7, 27, cw[5])           # crisp 1px front top lip
        c.hline(bx + 1, bx + 7, 28, blue[2])         # vertical front block face
        # Tall galvanized steel pole rising from center of 3/4 block (x=px0..px0+1, y=2..25)
        c.vline(px0, 3, 25, white[6])
        c.vline(px0 + 1, 3, 25, steel[3])
        c.rect(px0, 24, px0 + 1, 25, steel[4])       # pole socket collar
        # Gold/brass spherical finial cap at top of pole (y=1..2)
        c.rect(px0, 1, px0 + 1, 2, yellow[5])
        c.px(px0 + 1, 2, orange[3])

    # 2) FESTIVE OVERHEAD CATENARY PENNANT STRING & COLORFUL TRIANGLE FLAGS (x=8..55, y=3..14)
    def cord_y(x: int) -> int:
        # Smooth catenary sag from y=3 at poles (x=8, 55) down to y=7 at center (x=31..32)
        dist = abs(x - 31.5)
        if dist >= 19:
            return 3
        if dist >= 13:
            return 4
        if dist >= 8:
            return 5
        if dist >= 4:
            return 6
        return 7

    for sx in range(8, 56):
        cy = cord_y(sx)
        c.px(sx, cy, white[6] if (sx % 2 == 0) else cw[3])

    # 9 Vibrant Fluttering Triangle Pennants (Red, Yellow, Blue, White, Green, Orange...)
    pennants = [
        (10, red[5], red[3], maple[1]),
        (15, yellow[5], yellow[3], orange[2]),
        (20, blue[5], blue[3], navy[1]),
        (25, white[6], cw[3], steel[3]),
        (30, green[5], green[3], green[1]),
        (35, red[5], red[3], maple[1]),
        (40, yellow[5], yellow[3], orange[2]),
        (45, blue[5], blue[3], navy[1]),
        (50, orange[5], orange[3], red[1]),
    ]
    for fx, c_hi, c_mid, c_edge in pennants:
        y0 = cord_y(fx + 2) + 1
        # 5px wide at top -> tapering 6px tall festive triangle flag with slight breeze tilt!
        c.hline(fx, fx + 4, y0, c_hi)
        c.px(fx + 4, y0, c_edge)
        c.hline(fx, fx + 3, y0 + 1, c_hi)
        c.px(fx + 3, y0 + 1, c_mid)
        c.px(fx + 4, y0 + 1, c_edge)
        c.hline(fx + 1, fx + 2, y0 + 2, c_hi)
        c.px(fx + 3, y0 + 2, c_mid)
        c.px(fx + 1, y0 + 3, c_hi)
        c.px(fx + 2, y0 + 3, c_mid)
        c.px(fx + 3, y0 + 3, c_edge)
        c.px(fx + 2, y0 + 4, c_mid)
        c.px(fx + 2, y0 + 5, c_edge)                 # crisp pointed pennant tip!

    # 3) ICONIC BRIGHT-YELLOW JAPANESE ROADSIDE USED-CAR PRICE-CARD STAND (x=19..44, y=13..30)
    # Sturdy 3/4 Steel Sled Base & Wind-Weight Sandbag (x=19..44, y=25..30)
    c.rect(19, 26, 23, 29, steel[2])                 # left 3/4 steel base foot sled
    c.hline(19, 22, 26, steel[5])
    c.rect(40, 26, 44, 29, steel[2])                 # right 3/4 steel base foot sled
    c.hline(40, 43, 26, steel[5])
    c.hline(21, 42, 27, kuro[2])                     # horizontal stabilizer crossbar
    c.hline(21, 42, 28, kuro[0])
    # Orange/yellow weighted vinyl sandbag resting across crossbar (x=28..35, y=26..28)
    c.rect(28, 26, 35, 28, orange[3])
    c.hline(29, 34, 26, orange[4])

    # Framed Price Display Stand with Class A 4px Deep 3/4 Red Rain-Hood Top Cap (x=20..43, y=13..26)
    c.hline(21, 42, 13, maple[0])
    c.rect(20, 14, 43, 16, red[4])                   # 3/4 sunlit crimson top hood cap!
    c.hline(21, 42, 14, red[5])
    c.hline(20, 43, 17, white[6])                    # crisp 1px chrome/white front hood edge!

    # Bright Yellow Japanese Used-Car Price Card ('特選車' + bold red '39.8' 万円, x=21..42, y=18..26)
    c.box(20, 18, 43, 26, steel[1])
    c.rect(21, 18, 42, 25, yellow[5])                # vibrant yellow showroom card face
    c.hline(21, 42, 25, yellow[4])
    # Top-left crimson '特選!' promo badge (x=22..26, y=18..19)
    c.rect(22, 18, 26, 19, red[3])
    c.px(23, 18, white[6])
    c.px(25, 19, white[6])
    # Top-right green '車検付' inspection badge (x=38..41, y=18..19)
    c.rect(38, 18, 41, 19, green[3])
    c.px(39, 18, white[6])

    # Crisp Bold Crimson Pixel Digits '3' '9' '.' '8' across center of yellow board (y=20..24)
    # Digit '3' (x=23..25, y=20..24)
    c.hline(23, 25, 20, red[3])
    c.px(25, 21, red[3])
    c.hline(24, 25, 22, red[3])
    c.px(25, 23, red[3])
    c.hline(23, 25, 24, red[3])
    # Digit '9' (x=28..30, y=20..24)
    c.box(28, 20, 30, 22, red[3])
    c.px(30, 23, red[3])
    c.hline(28, 30, 24, red[3])
    # Decimal dot '.' (x=32, y=24)
    c.px(32, 24, red[3])
    # Crisp 5px-tall tenths digit '8' (x=34..36, y=20..24)
    c.box(34, 20, 36, 24, red[3])
    c.px(35, 22, red[3])
    # Dark '万円' unit glyph at bottom-right (x=38..41, y=22..24)
    c.hline(38, 40, 22, kuro[1])
    c.px(39, 23, kuro[1])
    c.px(38, 24, kuro[1])
    c.px(41, 23, kuro[1])
    c.px(41, 24, kuro[1])

    c.save("jp-j16-used-car-flags")


# ---------------------------------------------------------------------------
# 10. jp-j16-oil-stain-floor (3x2 = 48x32, Class C)
# Walkable ground decal of a concrete auto-garage floor with dark weathered
# motor-oil drip stains and chalk tire marks.
# ---------------------------------------------------------------------------
def gen_oil_stain_floor() -> None:
    c = PixelCanvas(48, 32)
    lane = P["lane"]
    concrete = P["concrete"]
    pave = P["pavement"]
    tarmac = P["tarmac"]
    asphalt = P["asphalt"]
    kuro = P["kuro"]
    tile = P["tile"]
    cream = P["cream"]
    white = P["white"]

    # Calm low-contrast troweled concrete auto-garage work-bay slab decal (x=1..46, y=1..30)
    # Softly chamfered corners so it sits cleanly on asphalt/concrete floors with zero harsh border
    for y in range(1, 31):
        inset = 2 if y in (1, 30) else (1 if y in (2, 29) else 0)
        x1, x2 = 1 + inset, 46 - inset
        for x in range(x1, x2 + 1):
            if y == 1 or x == x1:
                col = lane[4]                        # subtle top-left concrete bevel highlight
            elif y == 30 or x == x2:
                col = pave[2]                        # subtle bottom-right slab edge
            else:
                # Calm 2-4px troweled concrete texture clusters (lane[1..3] & concrete[3])
                patch = ((x // 3) * 5 + (y // 3) * 7) % 7
                if patch in (0, 1):
                    col = lane[3]
                elif patch in (2, 3, 4):
                    col = lane[2]
                elif patch == 5:
                    col = concrete[3]
                else:
                    col = lane[1]
            c.px(x, y, col)

    # Concrete control-joint grooves (horizontal y=16, vertical x=24) with subtle 1px sunlit lip
    c.hline(2, 45, 16, pave[2])
    c.hline(2, 45, 17, lane[4])
    c.vline(24, 2, 29, pave[2])
    c.vline(25, 2, 29, lane[3])

    # Fine weathered concrete hairline crack in lower-left slab quadrant (x=9..15, y=22..27)
    for cx0, cy0 in [(9, 27), (10, 26), (11, 25), (11, 24), (12, 23), (14, 22), (13, 23)]:
        c.px(cx0, cy0, pave[1])

    # Twin Parallel Rubber Tire Tread Tracks rolling across bay (y=7..9 and y=22..24)
    for ty_base in (7, 22):
        for tx in range(3, 45):
            # Subtle chevron tire lug imprints faded near edges, darker near oil area
            if (tx % 2) == 0:
                shade = tarmac[3] if (16 <= tx <= 33) else pave[2]
                c.px(tx, ty_base, shade)
                c.px(tx, ty_base + 2, shade)
            else:
                shade = tarmac[4] if (16 <= tx <= 33) else lane[0]
                c.px(tx, ty_base + 1, shade)

    # Crisp White/Cream Mechanic's Chalk Tire-Stop & Lift Alignment Marks!
    # Left pair of chalk L-bracket tire-position boxes (top track y=5..11, bottom track y=20..26)
    for cy_top, cy_bot in [(5, 11), (20, 26)]:
        c.hline(7, 12, cy_top, cream[5])
        c.hline(7, 12, cy_bot, cream[5])
        c.vline(7, cy_top, cy_bot, white[5])
        # Right-side matching chalk stop brackets at x=36..41
        c.hline(36, 41, cy_top, cream[5])
        c.hline(36, 41, cy_bot, cream[5])
        c.vline(41, cy_top, cy_bot, cream[6])

    # Center chalk '+' bay alignment cross & dashed chalk centerline ticks
    c.hline(38, 42, 16, white[5])
    c.vline(40, 14, 18, white[5])
    for dx in (8, 12, 16):
        c.px(dx, 16, cream[5])

    # DARK WEATHERED MOTOR-OIL DRIP STAINS & GREASE PUDDLES (Center-Left & Center-Right)
    # 1) Main aged multi-ring motor-oil leak stain (x=17..32, y=10..21)
    # Outer soaked oil halo in concrete pores
    outer_halo = [
        (11, 21, 28),
        (12, 19, 30),
        (13, 18, 31),
        (14, 17, 32),
        (15, 17, 32),
        (16, 18, 31),
        (17, 18, 30),
        (18, 19, 29),
        (19, 21, 27),
    ]
    for ry, rx1, rx2 in outer_halo:
        c.hline(rx1, rx2, ry, tarmac[2])

    # Middle dark weathered oil ring
    mid_stain = [
        (12, 22, 27),
        (13, 20, 29),
        (14, 19, 30),
        (15, 19, 30),
        (16, 20, 29),
        (17, 20, 28),
        (18, 22, 26),
    ]
    for ry, rx1, rx2 in mid_stain:
        c.hline(rx1, rx2, ry, asphalt[1])

    # Wet dark motor-oil core puddle (zero pure black — asphalt[0] & kuro[0] + oily rainbow glint!)
    core_puddle = [
        (13, 22, 27),
        (14, 21, 28),
        (15, 21, 28),
        (16, 22, 27),
    ]
    for ry, rx1, rx2 in core_puddle:
        c.hline(rx1, rx2, ry, kuro[0] if ry in (14, 15) else asphalt[0])
    # Subtle iridescent blue-slate wet oil sheen glints inside fresh puddle!
    c.px(23, 14, tile[2])
    c.px(24, 14, pave[3])
    c.px(26, 15, tile[1])

    # 2) Secondary smaller oil drip cluster & scattered splatter drops (x=32..38, y=15..20 & x=13..16)
    c.rect(33, 17, 36, 19, tarmac[2])
    c.rect(34, 17, 35, 18, asphalt[1])
    c.px(34, 18, asphalt[0])
    for sx, sy, scol in [
        (15, 13, tarmac[1]),
        (16, 18, asphalt[2]),
        (31, 11, tarmac[2]),
        (33, 14, asphalt[1]),
        (38, 18, tarmac[2]),
        (28, 21, tarmac[1]),
    ]:
        c.px(sx, sy, scol)

    c.save("jp-j16-oil-stain-floor")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j16-garage-car-lift", 4, 3, "A"),
    ("jp-j16-tire-rack-stack", 3, 3, "A"),
    ("jp-j16-tool-chest-red", 3, 2, "B"),
    ("jp-j16-air-compressor", 3, 2, "B"),
    ("jp-j16-oil-drum-stand", 3, 2, "B"),
    ("jp-j16-bike-repair-std", 3, 3, "A"),
    ("jp-j16-car-battery-chg", 2, 2, "B"),
    ("jp-j16-garage-shutter", 4, 3, "A"),
    ("jp-j16-used-car-flags", 4, 2, "A"),
    ("jp-j16-oil-stain-floor", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 320
    cell_h = 280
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
        "J16 Japanese Vehicles - Batch j16_b07 Auto-Garage, Tire Rack, Bike Shop & Car Lot Props (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 14 + (196 - up.height) // 2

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
    gen_garage_car_lift()
    gen_tire_rack_stack()
    gen_tool_chest_red()
    gen_air_compressor()
    gen_oil_drum_stand()
    gen_bike_repair_std()
    gen_car_battery_chg()
    gen_garage_shutter()
    gen_used_car_flags()
    gen_oil_stain_floor()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
