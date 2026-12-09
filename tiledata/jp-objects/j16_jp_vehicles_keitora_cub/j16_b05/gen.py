#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b05
(슈퍼커브·스쿠터·마마차리·자전거 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (parked unmanned mopeds, scooters & bicycles)
  - True 3/4 top-down orthographic perspective (staggered handlebars, 3/4 open baskets,
    box top lids, saddle top planes, canopy roof & sidewalk dock slab)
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
# Shared Two-Wheeler Pixel Primitives (Wheels, Spokes, Fenders)
# ---------------------------------------------------------------------------
def draw_cub_wheel(c: PixelCanvas, cx: int, cy: int, rugged: bool = False) -> None:
    """
    9x9 17-inch Super Cub spoked drum-brake moped wheel (cx-4..cx+4, cy-4..cy+4).
    Leaves tiny dark/spoke contrast around a bright silver drum hub so it reads
    unmistakably as a classic 17-inch Cub wheel rather than a solid car wheel.
    """
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]

    # Outer rubber tire ring (9x9 octagon-circle)
    ring_pts: list[tuple[int, int]] = []
    for dx in range(-2, 3):
        ring_pts.append((dx, -4))
        ring_pts.append((dx, 4))
    for dy in range(-2, 3):
        ring_pts.append((-4, dy))
        ring_pts.append((4, dy))
    for sx in (-3, 3):
        for sy in (-3, 3):
            ring_pts.append((sx, sy))

    for dx, dy in ring_pts:
        if rugged and ((dx + dy) % 2 == 0) and (abs(dx) == 4 or abs(dy) == 4):
            shade = kuro[0]
        else:
            shade = kuro[2] if (dx + dy <= -2) else (kuro[0] if (dx >= 2 or dy >= 2) else kuro[1])
        c.px(cx + dx, cy + dy, shade)

    # Inner chrome rim & spoke ring (radius ~2..3)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) == 3 and abs(dy) == 3:
                continue
            if abs(dx) == 3 or abs(dy) == 3 or (abs(dx) == 2 and abs(dy) == 2):
                c.px(cx + dx, cy + dy, steel[5] if (dx + dy <= 0) else steel[3])
            elif abs(dx) == 2 or abs(dy) == 2:
                # Delicate spoke glints alternating with dark hub shadow gaps
                is_spoke = (dx == 0) or (dy == 0) or (abs(dx) == abs(dy))
                c.px(cx + dx, cy + dy, steel[4] if is_spoke else kuro[1])

    # Central silver drum-brake hub (3x3)
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[4])
    c.px(cx - 1, cy - 1, white[6])
    c.px(cx, cy - 1, steel[6])
    c.px(cx, cy, steel[2])


def draw_scooter_wheel(c: PixelCanvas, cx: int, cy: int, diameter: int = 7, whitewall: bool = False) -> None:
    """Compact 7x7 or 6x6 chunky 10-inch scooter wheel for Giorno / Gyro Canopy."""
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]

    if diameter == 6:
        x0, y0 = cx - 3, cy - 3
        for ry in range(6):
            trim = 1 if ry in (0, 5) else 0
            for rx in range(trim, 6 - trim):
                shade = kuro[2] if (rx + ry <= 3) else kuro[0]
                c.px(x0 + rx, y0 + ry, shade)
        c.rect(x0 + 2, y0 + 2, x0 + 3, y0 + 3, steel[5])
        c.px(x0 + 2, y0 + 2, white[6])
        return

    # 7x7 scooter tire
    for dy in range(-3, 4):
        sp = 2 if abs(dy) == 3 else 3
        for dx in range(-sp, sp + 1):
            shade = kuro[2] if (dx + dy <= -2) else (kuro[0] if (dx >= 2 or dy >= 2) else kuro[1])
            c.px(cx + dx, cy + dy, shade)

    if whitewall:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, cream[6])
        c.px(cx, cy, steel[5])
        c.px(cx - 1, cy - 1, white[6])
    else:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[4])
        c.px(cx - 1, cy - 1, white[6])
        c.px(cx, cy, steel[2])


def draw_bicycle_wheel(
    c: PixelCanvas,
    cx: int,
    cy: int,
    diameter: int = 11,
    aero_carbon: bool = False,
) -> None:
    """
    Airy spoked bicycle wheel (diameter 11 for 26"/27"/700c, or 9 for 20" child-seat e-mamachari).
    Preserves transparent pixels inside the wheel between fine 1px spokes so the bicycle
    reads unmistakably light, delicate, and authentic at 1x and 4x.
    """
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    red = P["red"]

    if diameter == 9:
        # 20-inch compact sturdy bicycle wheel (cx-4..cx+4)
        outer: list[tuple[int, int]] = []
        for d in range(-2, 3):
            outer.extend([(d, -4), (d, 4), (-4, d), (4, d)])
        for sx in (-3, 3):
            for sy in (-3, 3):
                outer.append((sx, sy))
        for dx, dy in outer:
            c.px(cx + dx, cy + dy, kuro[2] if (dx + dy <= -2) else kuro[0])

        # Stainless inner rim ring
        inner_rim = [
            (-1, -3), (0, -3), (1, -3),
            (-1, 3), (0, 3), (1, 3),
            (-3, -1), (-3, 0), (-3, 1),
            (3, -1), (3, 0), (3, 1),
            (-2, -2), (2, -2), (-2, 2), (2, 2),
        ]
        for dx, dy in inner_rim:
            c.px(cx + dx, cy + dy, steel[5] if (dx + dy <= 0) else steel[3])

        # Delicate 4-way spoke glints (leaving corner cavities transparent!)
        for dx, dy in [(0, -2), (0, 2), (-2, 0), (2, 0)]:
            c.px(cx + dx, cy + dy, steel[3])
        c.px(cx, cy, steel[6])
        return

    # 11x11 full-size 26"/27"/700c bicycle wheel (cx-5..cx+5, cy-5..cy+5)
    tire_pts: list[tuple[int, int]] = []
    for d in range(-2, 3):
        tire_pts.extend([(d, -5), (d, 5), (-5, d), (5, d)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            tire_pts.extend([(3 * sx, 4 * sy), (4 * sx, 3 * sy)])

    for dx, dy in tire_pts:
        c.px(cx + dx, cy + dy, kuro[2] if (dx + dy <= -3) else (kuro[0] if (dx >= 2 or dy >= 2) else kuro[1]))

    # Inner rim ring (stainless silver or deep-section matte carbon aero rim)
    rim_pts: list[tuple[int, int]] = []
    for d in range(-2, 3):
        rim_pts.extend([(d, -4), (d, 4), (-4, d), (4, d)])
    for sx in (-3, 3):
        for sy in (-3, 3):
            rim_pts.append((sx, sy))

    for dx, dy in rim_pts:
        if aero_carbon:
            col = kuro[3] if (dx + dy <= -1) else kuro[1]
            c.px(cx + dx, cy + dy, col)
        else:
            col = steel[6] if (dx + dy <= -2) else (steel[4] if (dx + dy >= 2) else steel[5])
            c.px(cx + dx, cy + dy, col)

    if aero_carbon:
        # Extra inner carbon aero profile + red racing rim decals + silver disc rotor
        c.px(cx - 3, cy - 2, red[4])
        c.px(cx + 3, cy + 2, red[3])
        for dx, dy in [(0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
            c.px(cx + dx, cy + dy, steel[2])
        # Disc brake rotor + hub
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[4])
        c.px(cx - 1, cy - 1, white[6])
        c.px(cx, cy, kuro[1])
    else:
        # Fine stainless spokes with open transparent air pockets between them
        for dx, dy in [
            (0, -3), (0, -2), (0, 2), (0, 3),
            (-3, 0), (-2, 0), (2, 0), (3, 0),
            (-2, -2), (2, -2), (-2, 2), (2, 2),
        ]:
            c.px(cx + dx, cy + dy, steel[4] if (dx + dy <= 0) else steel[2])
        c.px(cx, cy, white[6])
        c.px(cx + 1, cy, steel[4])


# ---------------------------------------------------------------------------
# 1. jp-j16-supercub-green (3x2 = 48x32, Class B)
# Iconic dark-green and cream Japanese Super Cub 50cc moped with front wire
# basket, leg shield and chrome rear carrier. NO people.
# ---------------------------------------------------------------------------
def gen_supercub_green() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    fol = P["foliage"]
    mid = P["midori"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Contact ground shadow under both tires & deployed center stand
    c.hline(7, 41, 28, pave[0])
    c.hline(9, 39, 29, pave[1])
    c.rect(22, 27, 27, 29, pave[0])

    # Front & rear 17-inch spoked Super Cub wheels (facing left)
    draw_cub_wheel(c, 11, 23)
    draw_cub_wheel(c, 36, 23)

    # Front sculpted dark-green Super Cub mudguard & leading-link fork (x=7..15, y=16..23)
    c.hline(8, 13, 17, fol[0])
    c.rect(8, 18, 14, 19, fol[3])
    c.hline(9, 12, 18, fol[4])
    c.px(7, 19, fol[2])
    c.px(15, 19, fol[1])
    c.px(15, 20, fol[1])
    # Fork leg & suspension link down to front axle
    c.line(15, 14, 12, 22, fol[2])
    c.line(14, 15, 11, 22, fol[3])
    c.px(11, 23, white[6])

    # Rear dark-green fender arch, enclosed Cub chaincase & rear twin shock absorber
    c.hline(33, 40, 17, fol[0])
    c.rect(32, 18, 41, 20, fol[2])
    c.hline(34, 39, 18, fol[3])
    c.rect(40, 19, 42, 22, fol[1])
    # White rear mudflap + red tail light + amber blinker
    c.rect(42, 22, 43, 23, cream[5])
    c.rect(41, 17, 42, 18, red[4])
    c.px(42, 17, red[5])
    c.px(40, 18, orange[4])

    # Step-through dark-green underbone frame spine & side cover (x=18..34, y=15..23)
    c.rect(19, 19, 25, 22, fol[2])
    c.hline(19, 24, 19, fol[3])
    c.rect(25, 15, 33, 21, fol[2])
    c.rect(26, 16, 31, 19, cream[5])         # classic cream side battery cover badge!
    c.hline(26, 30, 16, cream[6])
    c.px(28, 18, fol[2])                     # tiny 'Super Cub' emblem dot
    # Twin chrome rear shock spring
    c.line(33, 16, 35, 22, steel[5])
    c.px(34, 18, white[6])

    # Horizontal 50cc silver air-cooled engine, enclosed chain cover & straight chrome muffler
    c.rect(19, 22, 25, 25, steel[3])
    c.hline(19, 24, 22, steel[5])
    c.px(21, 23, white[6])
    # Enclosed dark-green metal chaincase (x=25..36, y=22..24)
    c.rect(25, 22, 35, 24, mid[2])
    c.hline(26, 34, 22, mid[3])
    # Long gleaming horizontal chrome pea-shooter exhaust muffler (x=24..42, y=24..25)
    c.hline(23, 42, 24, steel[6])
    c.hline(25, 41, 25, steel[3])
    c.hline(28, 38, 24, white[6])
    # Deployed black heavy center stand lifting moped neatly upright
    c.line(24, 25, 23, 28, kuro[0])
    c.line(26, 25, 25, 28, kuro[1])
    c.hline(23, 26, 28, kuro[0])

    # ICONIC Cream 3/4 Wrap-Around Leg Shield (レッグシールド, x=15..20, y=11..23)
    # Far wing edge + shaded inner step-through apron + sunlit outer curved wing!
    c.vline(19, 12, 21, cream[2])            # inner shaded step-through well
    c.vline(20, 14, 21, cream[1])
    c.rect(16, 11, 18, 22, cream[5])         # main curved cream leg-shield wing
    c.vline(16, 12, 20, cream[6])            # warm top-left cream highlight crest
    c.vline(15, 13, 21, cream[3])            # curved front leading edge
    c.hline(16, 19, 22, cream[3])

    # 3/4 Handlebar Cowl, Round Headlight & Staggered Mirrors/Grips (x=13..20, y=4..11)
    # Far mirror & far grip (higher Y = 4..7)
    c.px(16, 4, steel[5])
    c.px(17, 4, white[6])
    c.px(17, 5, steel[4])
    c.hline(18, 19, 6, kuro[1])              # far right handlebar grip
    # Dark-green gullwing handlebar cowl (3/4 top surface at y=7..9)
    c.rect(14, 7, 19, 9, fol[3])
    c.hline(15, 18, 7, fol[4])
    c.px(16, 7, white[6])                    # round speedometer dial on top of cowl!
    # Round chrome headlight & amber front winker on front of cowl (x=13..14, y=8..9)
    c.rect(13, 8, 14, 9, white[6])
    c.px(13, 7, steel[5])
    c.px(15, 9, orange[4])
    # Near handlebar grip & near chrome round mirror (lower Y = 8..10)
    c.hline(18, 20, 9, kuro[2])
    c.px(19, 9, kuro[3])
    c.px(19, 6, white[6])
    c.px(19, 7, steel[4])

    # 3/4 Front Wire Shopping Basket over front fender (x=6..13, y=10..16)
    # Open 3px 3/4 wire rim top (y=10..12) showing dark basket interior cavity
    c.hline(7, 13, 10, steel[5])
    c.rect(7, 11, 12, 12, kuro[2])           # open basket interior depth
    c.hline(6, 12, 12, white[6])             # bright near wire rim edge!
    c.vline(6, 11, 15, steel[5])
    c.vline(13, 10, 15, steel[3])
    # Criss-cross wire mesh basket body (y=13..16)
    for by in range(13, 16):
        for bx in range(7, 13):
            is_wire = ((bx + by) % 2 == 0)
            c.px(bx, by, steel[5] if is_wire else steel[2])
    c.hline(7, 12, 16, steel[4])
    c.line(12, 16, 14, 17, steel[3])         # basket support stay

    # 3/4 Solo Ribbed Moped Saddle (x=23..30, y=11..15) — unmanned!
    c.hline(24, 29, 11, kuro[0])
    c.rect(23, 12, 30, 13, kuro[3])          # 3/4 sunlit vinyl saddle top plane
    c.hline(24, 28, 12, kuro[4])
    c.rect(23, 14, 30, 14, kuro[1])          # saddle side skirt
    c.hline(23, 30, 15, cream[5])            # classic vintage cream bottom seat piping!

    # 3/4 Gleaming Chrome Rear Luggage Carrier Rack (x=31..41, y=12..15)
    c.hline(32, 41, 12, steel[4])            # far chrome rack rail
    for rx in (33, 35, 37, 39):
        c.vline(rx, 12, 14, steel[5])        # 3/4 transverse carrier bars
    c.hline(31, 41, 14, white[6])            # bright near chrome rack rail!
    c.hline(31, 40, 15, steel[3])            # underside shadow & support stay
    c.line(32, 15, 34, 17, steel[4])

    c.save("jp-j16-supercub-green")


# ---------------------------------------------------------------------------
# 2. jp-j16-supercub-red-p (3x2 = 48x32, Class B)
# Classic bright-red Japan Post mail-carrier Super Cub motorcycle fitted with
# heavy red front and rear postal delivery pannier boxes. NO people.
# ---------------------------------------------------------------------------
def gen_supercub_red_p() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    red = P["red"]
    maple = P["maple"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow
    c.hline(6, 43, 28, pave[0])
    c.hline(8, 41, 29, pave[1])
    c.rect(22, 27, 28, 29, pave[0])

    # Sturdy knobby MD90 Japan Post wheels (facing left)
    draw_cub_wheel(c, 11, 23, rugged=True)
    draw_cub_wheel(c, 36, 23, rugged=True)

    # Postal crimson front mudguard & telescopic MD fork (x=7..15, y=17..23)
    c.hline(8, 13, 17, maple[0])
    c.rect(8, 18, 14, 19, red[3])
    c.hline(9, 12, 18, red[4])
    c.px(7, 19, red[2])
    c.line(15, 15, 11, 22, steel[4])
    c.line(14, 15, 11, 23, kuro[2])          # black rubber fork gaiter boots

    # Postal crimson rear fender, red side cover & heavy rear shock
    c.rect(32, 18, 42, 20, red[2])
    c.hline(33, 40, 18, red[3])
    c.rect(41, 20, 43, 22, maple[1])
    c.rect(42, 18, 43, 19, red[4])           # tail lamp
    c.px(41, 19, orange[4])

    # Underbone postal red frame, white side panel, silver engine & chrome exhaust
    c.rect(19, 19, 25, 22, red[2])
    c.rect(25, 15, 33, 21, red[3])
    c.rect(26, 16, 30, 19, white[5])         # white MD side cover
    c.hline(26, 29, 16, white[6])
    c.rect(19, 22, 25, 25, steel[4])
    c.px(21, 23, white[6])
    c.rect(25, 22, 35, 24, steel[2])         # heavy duty postal chaincase
    c.hline(24, 42, 24, steel[6])            # chrome exhaust pipe
    c.hline(26, 41, 25, steel[3])
    # Heavy-duty postal center stand
    c.line(24, 25, 23, 28, kuro[0])
    c.line(26, 25, 25, 28, kuro[1])
    c.hline(22, 26, 28, kuro[0])

    # White/Cream Japan Post 3/4 Leg Shield (x=15..20, y=11..23)
    c.vline(19, 12, 21, cream[2])
    c.rect(16, 11, 18, 22, white[5])
    c.vline(16, 12, 20, white[6])
    c.vline(15, 13, 21, white[3])
    c.hline(16, 19, 22, white[3])

    # Handlebar with Red Postal Knuckle-Guards / Hand-Warmers & Low Rack Headlight
    c.px(17, 4, white[6])                    # far chrome mirror
    c.px(17, 5, steel[4])
    c.rect(15, 6, 19, 9, red[3])
    c.hline(16, 18, 6, red[4])
    # White/red postal hand-warmer mitts on staggered 3/4 grips
    c.rect(17, 5, 19, 6, kuro[2])            # far grip guard
    c.rect(18, 8, 20, 10, red[4])            # near red knuckle-warmer cover
    c.px(19, 8, red[5])
    c.px(19, 6, white[6])                    # near mirror

    # 1) HEAVY RED FRONT POSTAL DELIVERY BOX / PANNIER BAG (x=4..13, y=9..16)
    # 3px deep 3/4 top flap lid (y=9..11) + front vertical mail box face (y=12..16)
    c.hline(5, 12, 9, maple[1])
    c.rect(4, 10, 13, 11, red[4])            # sunlit 3/4 top flap of front mail bag
    c.hline(5, 12, 10, red[5])
    c.hline(4, 13, 12, red[5])               # crisp 1px front lid overhang lip!
    c.rect(4, 13, 13, 16, red[3])            # front/side body of postal front box
    c.vline(4, 10, 16, maple[1])
    c.vline(13, 10, 16, maple[1])
    c.hline(5, 12, 16, maple[1])
    # Silver buckle strap & low-mounted round postal headlight below front box!
    c.vline(8, 12, 15, white[5])
    c.px(8, 14, steel[6])
    c.rect(4, 15, 5, 16, white[6])           # low front carrier headlight
    c.px(6, 16, orange[4])

    # Solo Black Postal Saddle (x=22..29, y=11..15) — unmanned!
    c.hline(23, 28, 11, kuro[0])
    c.rect(22, 12, 29, 13, kuro[3])
    c.hline(23, 27, 12, kuro[4])
    c.rect(22, 14, 29, 15, kuro[1])

    # 2) LARGE HEAVY RED REAR JAPAN POST TRUNK / PANNIER BOX (集配箱, x=30..44, y=6..18)
    # Class B thick cargo box: 5px deep 3/4 top lid (y=6..10) + 1px bright front edge (y=11) + side face (y=12..18)
    c.hline(31, 43, 6, maple[0])
    c.rect(30, 7, 44, 10, red[4])            # 3/4 sunlit crimson top lid plane!
    c.rect(31, 7, 41, 8, red[5])             # top-left lid highlight
    c.hline(30, 44, 11, white[5])            # crisp silver/white lid seal & front edge!
    # Vertical side/front wall of postal box (y=12..18)
    c.rect(30, 12, 44, 17, red[3])
    c.rect(30, 16, 44, 17, red[2])
    c.hline(30, 44, 18, maple[0])
    c.vline(30, 7, 18, maple[0])
    c.vline(44, 7, 18, maple[0])
    c.px(32, 12, steel[6])                   # chrome box latch

    # Iconic crisp white Japan Post '〒' emblem centered on rear red box (x=35..39, y=13..16)
    c.hline(35, 39, 13, white[6])            # top bar of 〒
    c.hline(35, 39, 15, white[6])            # second bar of 〒
    c.vline(37, 15, 17, white[6])            # vertical stem of 〒

    c.save("jp-j16-supercub-red-p")


# ---------------------------------------------------------------------------
# 3. jp-j16-supercub-blue (3x2 = 48x32, Class B)
# Nostalgic sky-blue and cream Japanese retro Super Cub moped parked on its
# center stand with round chrome headlight. NO people.
# ---------------------------------------------------------------------------
def gen_supercub_blue() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    blue = P["blue"]
    navy = P["navy"]
    glass = P["glass"]
    cha = P["cha"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Oriented facing RIGHT for authentic street variety!
    # Ground contact shadow + heavy center stand lifting rear wheel slightly
    c.hline(7, 41, 28, pave[0])
    c.hline(9, 39, 29, pave[1])
    c.rect(20, 27, 26, 29, pave[0])

    # Rear wheel (left, cx=12, cy=22 — lifted 1px on center stand!) & Front wheel (right, cx=36, cy=23)
    draw_cub_wheel(c, 12, 22)
    draw_cub_wheel(c, 36, 23)

    # Prominent deployed black CENTER STAND at x=21..25, y=24..29
    c.line(23, 24, 25, 28, kuro[0])
    c.line(21, 24, 23, 28, kuro[1])
    c.hline(21, 26, 28, kuro[0])
    c.px(22, 27, kuro[3])                    # center-stand foot tang

    # Front sculpted nostalgic sky-blue fender & retro leading-link fork (x=33..41, y=17..23)
    c.hline(34, 39, 17, navy[1])
    c.rect(33, 18, 40, 19, blue[4])
    c.hline(34, 38, 18, blue[5])
    c.px(40, 19, blue[3])
    c.line(32, 14, 35, 22, blue[3])
    c.line(33, 14, 36, 22, blue[4])
    c.px(36, 23, white[6])

    # Rear sky-blue fender, retro side cover & chrome rear shock (x=6..23)
    c.hline(8, 15, 16, navy[1])
    c.rect(7, 17, 16, 19, blue[3])
    c.hline(8, 14, 17, blue[4])
    c.rect(6, 18, 7, 21, blue[2])
    c.px(5, 21, cream[5])                    # retro mudflap
    c.rect(6, 16, 7, 17, red[4])             # vintage round red tail light
    c.px(8, 17, orange[4])

    # Sky-blue step-through underbone frame & cream side cover (x=15..29, y=15..22)
    c.rect(23, 19, 29, 22, blue[3])
    c.hline(23, 28, 19, blue[4])
    c.rect(15, 15, 23, 21, blue[3])
    c.rect(17, 16, 21, 19, cream[5])         # cream vintage side badge cover
    c.hline(17, 20, 16, cream[6])
    c.px(19, 18, red[4])                     # nostalgic red C100 wing badge dot!
    c.line(15, 15, 13, 21, steel[5])         # chrome rear shock

    # Horizontal 50cc silver engine, sky-blue enclosed chaincase & chrome muffler
    c.rect(23, 22, 29, 25, steel[4])
    c.hline(24, 28, 22, steel[5])
    c.px(26, 23, white[6])
    c.rect(13, 21, 23, 23, blue[2])          # enclosed sky-blue chaincase
    c.hline(14, 22, 21, blue[4])
    # Gleaming retro pea-shooter chrome exhaust pipe running left (x=6..24, y=23..24)
    c.hline(6, 24, 23, steel[6])
    c.hline(7, 23, 24, steel[3])
    c.hline(10, 20, 23, white[6])

    # Nostalgic Cream 3/4 Wrap-Around Leg Shield (x=28..33, y=11..23)
    c.vline(28, 13, 21, cream[2])            # shaded inner step-through cavity
    c.vline(29, 12, 21, cream[3])
    c.rect(30, 11, 32, 22, cream[5])         # sunlit curved cream leg shield
    c.vline(31, 12, 20, cream[6])
    c.vline(33, 13, 21, cream[4])            # front curved wing edge
    c.hline(29, 32, 22, cream[3])

    # Gull-Wing Sky-Blue Retro Handlebar & Prominent ROUND CHROME HEADLIGHT (x=29..37, y=4..11)
    # Far chrome round mirror & far grip (y=4..6)
    c.px(31, 4, white[6])
    c.px(32, 4, steel[5])
    c.px(31, 5, steel[4])
    c.hline(29, 30, 6, cream[4])             # vintage off-white/grey grip
    # Sky-blue gullwing handlebar cowl (y=7..9)
    c.rect(30, 7, 35, 9, blue[4])
    c.hline(30, 34, 7, blue[5])
    # Prominent ROUND CHROME HEADLIGHT with gleaming chrome bezel (x=34..37, y=7..10)
    c.rect(34, 7, 37, 10, steel[5])          # chrome headlamp ring
    c.px(34, 7, white[6])
    c.rect(35, 8, 37, 9, white[6])           # bright glass lens
    c.px(36, 9, glass[5])                    # sky reflection in round glass lens
    c.px(33, 9, orange[4])                   # cute round amber winker
    # Near handlebar grip & near round chrome mirror (y=6..10)
    c.hline(28, 30, 9, kuro[2])
    c.px(29, 6, white[6])
    c.px(29, 7, steel[4])

    # Nostalgic Two-Tone Tan-Brown & Cream Solo Saddle (x=18..25, y=11..15) — unmanned!
    c.hline(19, 24, 11, cha[1])
    c.rect(18, 12, 25, 13, cha[5])           # warm vintage saddle-tan 3/4 top plane
    c.hline(19, 23, 12, cha[6])
    c.rect(18, 14, 25, 14, cha[3])
    c.hline(18, 25, 15, cream[6])            # crisp cream two-tone piping!

    # Gleaming 3/4 Chrome Rear Luggage Carrier Rack (x=7..17, y=11..14)
    c.hline(7, 16, 11, steel[4])             # far chrome rail
    for rx in (9, 11, 13, 15):
        c.vline(rx, 11, 13, steel[5])
    c.hline(7, 17, 13, white[6])             # near gleaming chrome rail
    c.hline(8, 16, 14, steel[3])
    c.line(15, 14, 14, 16, steel[4])

    c.save("jp-j16-supercub-blue")


# ---------------------------------------------------------------------------
# 4. jp-j16-scooter-retro-c (2x2 = 32x32, Class B)
# Cute pastel-cream Japanese 50cc retro city scooter with brown leather
# saddle and round chrome mirror. NO people.
# ---------------------------------------------------------------------------
def gen_scooter_retro_c() -> None:
    c = PixelCanvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    kinari = P["kinari"]
    cha = P["cha"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Compact 32x32 Honda Giorno / Yamaha Vino style pastel-cream 50cc retro scooter (facing left)
    c.hline(4, 28, 28, pave[0])
    c.hline(6, 26, 29, pave[1])

    # Cute 10-inch retro whitewall scooter wheels (7x7 at cx=8,cy=24 & cx=23,cy=24)
    draw_scooter_wheel(c, 8, 24, diameter=7, whitewall=True)
    draw_scooter_wheel(c, 23, 24, diameter=7, whitewall=True)

    # Deployed black center stand under floorboard
    c.line(15, 24, 14, 28, kuro[0])
    c.line(17, 24, 16, 28, kuro[1])
    c.hline(14, 17, 28, kuro[0])

    # Bulbous rounded pastel-cream front mudguard (x=4..11, y=18..22)
    c.hline(5, 10, 18, cream[2])
    c.rect(4, 19, 11, 21, cream[5])
    c.hline(5, 9, 19, cream[6])
    c.px(6, 20, white[6])                    # chrome fender crest trim

    # Flat 3/4 Step-Through Floorboard with Brown Ribbed Rubber Footmat (x=11..18, y=20..24)
    c.rect(11, 20, 18, 22, cha[2])           # 3/4 brown rubber floorboard top plane!
    c.hline(12, 17, 20, cha[3])              # sunlit floorboard mat ribs
    c.hline(11, 18, 23, cream[5])            # cream lower body rocker sill
    c.hline(11, 18, 24, cream[2])

    # Curvy Pastel-Cream Front Apron Shield & Inner Leg-Well (x=6..13, y=11..20)
    c.vline(12, 12, 20, cha[3])              # warm brown inner leg-shield pocket!
    c.vline(13, 14, 20, cha[2])
    c.rect(8, 11, 11, 20, cream[5])
    c.vline(8, 12, 19, cream[6])             # glossy cream rounded front nose
    c.vline(7, 13, 18, kinari[4])
    c.vline(7, 14, 17, steel[5])             # retro chrome front vertical grille trim!
    c.px(9, 14, orange[4])                   # cute round amber turn blinker

    # Bulbous Retro Pastel-Cream Rear Engine Cowl & Chrome Moulding (x=17..28, y=16..23)
    c.rect(17, 16, 27, 22, cream[5])
    c.rect(18, 16, 25, 18, cream[6])         # rounded sunlit upper rear haunch
    c.hline(19, 26, 20, white[6])            # signature retro horizontal chrome side spear!
    c.rect(18, 21, 26, 22, cream[4])
    c.hline(18, 26, 23, cream[2])
    c.vline(28, 17, 21, cream[2])
    # Cute round chrome-bezel red tail lamp & chrome muffler tip
    c.rect(27, 17, 28, 18, red[4])
    c.px(28, 17, red[5])
    c.hline(23, 27, 24, steel[5])

    # Plump Brown Leather Saddle (3/4 top cushion plane, x=16..25, y=12..15) — unmanned!
    c.hline(17, 24, 12, cha[1])
    c.rect(16, 13, 25, 14, cha[5])           # rich brown leather 3/4 top cushion
    c.hline(17, 23, 13, cha[6])              # warm top-left leather highlight
    c.hline(16, 25, 15, cha[3])              # stitched brown leather side skirt
    c.px(20, 15, cream[6])                   # cream contrast piping stitch
    # Cute chrome rear grab rail loop behind saddle (x=25..28, y=12..14)
    c.hline(26, 28, 12, white[6])
    c.vline(28, 12, 15, steel[5])
    c.px(26, 14, steel[4])

    # Retro Handlebar Pod, Round Chrome Headlight & ROUND CHROME MIRRORS (x=7..14, y=4..11)
    # Far round chrome mirror (x=10..11, y=4..5)
    c.rect(10, 4, 11, 5, steel[5])
    c.px(10, 4, white[6])
    c.px(11, 6, steel[4])
    # Cream handlebar pod + protruding round chrome-bezel headlight (x=7..12, y=8..10)
    c.rect(9, 8, 12, 10, cream[5])
    c.hline(9, 11, 8, cream[6])
    c.rect(7, 8, 8, 10, steel[5])            # chrome headlight bezel
    c.px(7, 9, white[6])                     # round glass headlight lens
    c.px(8, 9, glass[5])
    # Brown leather/rubber handgrips (far at y=7, near at y=10) & prominent near ROUND CHROME MIRROR
    c.px(12, 7, cha[3])
    c.hline(12, 14, 10, cha[4])
    c.rect(13, 6, 14, 7, white[6])           # gleaming round chrome mirror head!
    c.px(14, 7, steel[5])
    c.vline(13, 8, 9, steel[4])              # chrome mirror stalk

    c.save("jp-j16-scooter-retro-c")


# ---------------------------------------------------------------------------
# 5. jp-j16-delivery-3wheel (3x2 = 48x32, Class B)
# Iconic white Japanese three-wheeled canopy delivery scooter with windshield
# roof and large rear food delivery box. NO people.
# ---------------------------------------------------------------------------
def gen_delivery_3wheel() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Honda Gyro Canopy 3-wheeled delivery scooter (facing left)
    # Wide rear 3-wheeler ground shadow + front tire shadow
    c.hline(6, 43, 28, pave[0])
    c.rect(30, 26, 43, 29, pave[0])
    c.hline(8, 42, 29, pave[1])

    # 1) THREE-WHEELED STAGGERED AXLE LAYOUT:
    # Far rear wheel peeking at higher Y (cx=32, cy=22) behind rear canopy axle!
    draw_scooter_wheel(c, 32, 22, diameter=6)
    # Front scooter wheel (cx=9, cy=24)
    draw_scooter_wheel(c, 9, 24, diameter=7)

    # White aerodynamic front mudguard & nose cowl (x=6..14, y=15..23)
    c.rect(6, 19, 11, 21, white[5])
    c.hline(7, 10, 19, white[6])
    c.rect(7, 15, 13, 19, white[5])
    c.vline(8, 15, 18, white[6])
    c.vline(13, 15, 22, cw[1])               # inner black/grey dashboard well
    c.rect(12, 16, 13, 20, kuro[2])          # unmanned dashboard instrument panel
    # Wide rectangular Gyro headlight & amber blinkers on front nose
    c.rect(6, 16, 7, 18, white[6])
    c.px(7, 17, glass[5])
    c.px(8, 17, orange[4])

    # Flat 3/4 Dark-Grey Step-Through Floorboard & Unmanned Black Seat (x=13..27)
    c.rect(13, 22, 23, 24, kuro[2])          # 3/4 floorboard mat top plane
    c.hline(14, 22, 22, kuro[3])
    c.hline(13, 27, 25, kuro[0])
    # Unmanned contoured black rider seat (x=20..26, y=16..20, ZERO person!)
    c.hline(21, 25, 16, kuro[0])
    c.rect(20, 17, 26, 18, kuro[3])          # 3/4 empty seat cushion top
    c.hline(21, 24, 17, kuro[4])
    c.rect(20, 19, 26, 21, kuro[1])
    # Unmanned handlebar grips inside open cockpit (x=13..16, y=14..16)
    c.hline(14, 16, 15, kuro[3])
    c.rect(10, 12, 11, 14, kuro[1])          # wide black Gyro side mirror!

    # 2) OVERHEAD WHITE CANOPY ROOF (3/4 Top Plane!) & CURVED TALL WINDSHIELD
    # 5px deep 3/4 white FRP canopy roof top plane (x=12..28, y=3..7)
    c.hline(14, 27, 3, cw[1])
    c.rect(12, 4, 28, 6, white[5])
    c.rect(13, 4, 24, 5, white[6])           # bright sunlit canopy roof top!
    c.hline(14, 27, 6, cw[4])
    c.hline(12, 28, 7, white[6])             # crisp 1px front/side canopy roof eaves!
    # Rear vertical black canopy support pillars behind empty seat (x=26..28, y=8..17)
    c.vline(27, 8, 17, kuro[1])
    c.vline(26, 8, 16, kuro[2])
    # Curved tall transparent 3/4 front windshield (x=8..13, y=6..15)
    for i, wx in enumerate(range(8, 14)):
        ty = 11 - i if i < 5 else 6
        by = 15 - (i // 3)
        c.vline(wx, ty, by, glass[3] if i % 2 == 0 else glass[4])
        c.px(wx, ty, cw[2])
        if i in (2, 3):
            c.vline(wx, ty + 1, by - 1, glass[6])  # bright sky sheen on curved screen
    # Black electric windshield wiper blade!
    c.line(11, 8, 9, 13, kuro[1])

    # 3) LARGE INSULATED WHITE REAR FOOD-DELIVERY TRUNK BOX (x=28..43, y=8..20, Class B)
    # 5px deep 3/4 top lid plane (y=8..12) + 1px front lid lip (y=13) + side panel (y=14..20)
    c.hline(29, 42, 8, cw[1])
    c.rect(28, 9, 43, 12, white[5])
    c.rect(29, 9, 39, 10, white[6])          # sunlit delivery box top lid
    c.hline(28, 43, 13, white[6])            # crisp 1px overhanging lid lip
    c.hline(29, 42, 14, cw[3])               # subtle lid eave shadow
    c.rect(28, 15, 43, 19, white[5])
    c.box(28, 8, 43, 20, cw[1])
    c.hline(29, 42, 13, white[6])            # preserve bright lid lip inside outline
    # Crisp red & orange bento/pizza delivery stripe & emblem on side of box
    c.hline(30, 41, 16, red[4])
    c.hline(30, 41, 17, orange[4])
    c.rect(34, 15, 37, 18, red[3])
    c.rect(35, 16, 36, 17, white[6])         # hot-food logo badge
    c.px(31, 14, steel[5])                   # silver latch

    # Wide white rear three-wheeler mudguard housing + NEAR REAR WHEEL (cx=36, cy=25)
    c.rect(28, 21, 43, 23, white[4])
    c.hline(29, 42, 21, white[6])
    c.rect(42, 21, 43, 22, red[4])           # wide Gyro tail/brake lamp bar
    c.px(42, 23, orange[4])
    draw_scooter_wheel(c, 36, 25, diameter=7)

    c.save("jp-j16-delivery-3wheel")


# ---------------------------------------------------------------------------
# 6. jp-j16-mamachari-cream (3x2 = 48x32, Class B)
# Classic cream Japanese step-through neighborhood mamachari bicycle with
# brown front shopping basket, bell and rear rack. NO people.
# ---------------------------------------------------------------------------
def gen_mamachari_cream() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    cha = P["cha"]
    cedar = P["cedar"]
    yellow = P["yellow"]
    red = P["red"]
    pave = P["pavement"]

    # Ground contact shadow under tires & rear box-kickstand
    c.hline(6, 42, 28, pave[0])
    c.hline(8, 40, 29, pave[1])

    # Airy 26-inch spoked bicycle wheels (11x11 at cx=11,cy=22 & cx=36,cy=22)
    draw_bicycle_wheel(c, 11, 22, diameter=11)
    draw_bicycle_wheel(c, 36, 22, diameter=11)

    # Full-coverage cream painted mudguards hugging front & rear wheels
    for dx, dy in [(-3, -5), (-2, -6), (-1, -6), (0, -6), (1, -6), (2, -5), (3, -4), (4, -3), (5, -1), (5, 0)]:
        c.px(11 + dx, 22 + dy, cream[5] if dx <= 1 else cream[4])
    for dx, dy in [(-5, 0), (-5, -1), (-4, -3), (-3, -4), (-2, -5), (-1, -6), (0, -6), (1, -6), (2, -6), (3, -5), (4, -4), (5, -2), (5, -1), (5, 0)]:
        c.px(36 + dx, 22 + dy, cream[5] if dx <= 1 else cream[4])
    c.px(41, 21, red[4])                     # rear fender red reflector!

    # Deployed sturdy rear Japanese mamachari L-box kickstand (両立スタンド, x=35..41, y=22..28)
    c.line(36, 22, 35, 28, steel[3])
    c.line(36, 22, 40, 27, steel[4])
    c.hline(35, 40, 28, steel[2])

    # Classic Cream Low Step-Through U-Loop Frame & Full Enclosed Cream Chaincase!
    # Head tube & front fork (x=14..16, y=11..22)
    c.line(15, 11, 11, 22, cream[5])
    c.vline(15, 11, 15, cream[6])
    # Sweeping low step-through curved down-tubes dipping down to bottom bracket (x=15..24, y=14..22)
    c.line(15, 14, 21, 21, cream[5])
    c.line(15, 15, 21, 22, cream[3])
    # Seat tube & rear stays (x=24..36)
    c.line(25, 14, 23, 22, cream[5])
    c.line(25, 16, 35, 21, cream[4])
    # Iconic full-enclosed cream mamachari pistol-shaped chaincase (x=22..36, y=21..23)
    c.rect(22, 21, 35, 23, cream[5])
    c.hline(23, 34, 21, cream[6])
    c.hline(22, 35, 23, cream[3])
    c.px(23, 22, steel[5])                   # crank arm & pedal
    c.hline(21, 22, 24, kuro[1])             # near rubber pedal

    # Swept-Back Chrome Promenade Handlebars, Brown Grips & Golden BELL (x=14..19, y=5..10)
    c.vline(15, 8, 11, steel[5])             # chrome quill stem
    c.line(15, 7, 17, 5, steel[5])           # far swept bar arm
    c.hline(17, 18, 5, cha[3])               # far brown handgrip (staggered higher Y!)
    c.line(15, 8, 18, 9, white[6])           # near gleaming chrome bar arm
    c.hline(18, 20, 9, cha[4])               # near brown handgrip (staggered lower Y!)
    # Shiny golden brass BICYCLE BELL + little white dynamo headlight!
    c.px(16, 7, yellow[5])                   # brass bell dome!
    c.px(16, 8, yellow[3])
    c.rect(13, 15, 14, 16, steel[5])         # fork-mounted chrome dynamo headlamp
    c.px(13, 15, white[6])

    # Woven Brown Front Shopping Basket (3/4 open mouth + woven lattice, x=5..13, y=9..15)
    c.hline(6, 13, 9, cha[4])                # far top basket rim
    c.rect(6, 10, 12, 11, cha[1])            # dark 3/4 open basket interior cavity!
    c.hline(5, 12, 11, cedar[5])             # bright sunlit near top rim!
    # Woven rattan/brown-coated lattice body (y=12..15)
    for by in range(12, 16):
        for bx in range(5, 13):
            col = cha[5] if ((bx + by) % 2 == 0) else cha[2]
            c.px(bx, by, col)
    c.vline(5, 10, 15, cha[3])
    c.vline(13, 9, 15, cha[2])
    c.hline(6, 12, 15, cha[2])
    c.line(11, 15, 13, 17, steel[4])         # basket fork stay

    # Sprung Brown Leather Comfort Saddle (x=23..28, y=11..13) — unmanned!
    c.vline(25, 13, 14, steel[5])            # chrome seatpost
    c.hline(24, 27, 11, cha[2])
    c.rect(23, 12, 28, 13, cha[5])           # 3/4 brown comfort saddle top
    c.hline(24, 27, 12, cha[6])
    c.px(27, 14, steel[4])                   # rear saddle coil spring glint

    # 3/4 Cream/Chrome Rear Luggage Rack (リアキャリア, x=30..41, y=13..15)
    c.hline(30, 40, 13, cream[4])            # far rack rail
    for rx in (32, 35, 38):
        c.vline(rx, 13, 15, cream[5])        # 3/4 cross rungs
    c.hline(30, 41, 15, cream[6])            # near bright rack rail
    c.px(41, 14, cream[5])                   # rear upturned rack loop
    c.line(31, 15, 35, 20, cream[4])         # rack seat-stay strut

    c.save("jp-j16-mamachari-cream")


# ---------------------------------------------------------------------------
# 7. jp-j16-mamachari-child (3x2 = 48x32, Class B)
# Modern navy-blue Japanese electric-assist mamachari bicycle fitted with
# both front and rear child safety seats. NO people.
# ---------------------------------------------------------------------------
def gen_mamachari_child() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    navy = P["navy"]
    blue = P["blue"]
    cha = P["cha"]
    green = P["green"]
    red = P["red"]
    pave = P["pavement"]

    # Modern low-center-of-gravity 20-inch Japanese electric child-carrier mamachari (facing left)
    c.hline(6, 42, 28, pave[0])
    c.hline(8, 40, 29, pave[1])

    # Sturdy 20-inch spoked e-bike wheels (9x9 at cx=11,cy=23 & cx=36,cy=23)
    draw_bicycle_wheel(c, 11, 23, diameter=9)
    draw_bicycle_wheel(c, 36, 23, diameter=9)

    # Deep navy-blue 20-inch fenders hugging front & rear tires
    for dx, dy in [(-2, -5), (-1, -5), (0, -5), (1, -5), (2, -4), (3, -3), (4, -2), (4, -1)]:
        c.px(11 + dx, 23 + dy, navy[4] if dx <= 1 else navy[3])
    for dx, dy in [(-4, -1), (-4, -2), (-3, -3), (-2, -4), (-1, -5), (0, -5), (1, -5), (2, -5), (3, -4), (4, -3), (4, -1)]:
        c.px(36 + dx, 23 + dy, navy[4] if dx <= 1 else navy[3])
    c.px(41, 22, red[4])                     # rear safety tail reflector

    # Wide heavy-duty black double-leg e-mamachari parking stand (x=34..40, y=23..28)
    c.line(36, 23, 34, 28, kuro[1])
    c.line(37, 23, 40, 28, kuro[2])
    c.hline(34, 40, 28, kuro[0])

    # Heavy Hydroformed Navy-Blue Low Step-Through Frame + Lithium Battery + Mid-Drive Motor!
    c.line(14, 14, 11, 23, navy[4])          # sturdy front fork
    c.vline(14, 13, 17, navy[5])
    # Thick low-step navy frame curve (x=14..23, y=17..23)
    c.line(14, 16, 20, 22, navy[4])
    c.line(14, 17, 20, 23, navy[2])
    c.hline(19, 24, 23, navy[3])
    # Seat tube & rear chaincase in deep navy
    c.vline(23, 15, 22, navy[4])
    c.rect(25, 22, 35, 24, navy[2])          # navy chaincase
    c.hline(26, 34, 22, navy[3])
    # Black mid-drive electric assist motor housing + Vertical Lithium-Ion Battery Pack!
    c.rect(21, 22, 24, 25, kuro[1])          # mid-drive motor pod
    c.px(22, 23, steel[5])                   # crank center
    c.rect(24, 17, 26, 21, kuro[1])          # iconic black vertical e-bike battery block!
    c.vline(24, 17, 20, kuro[3])
    c.px(25, 18, green[4])                   # glowing green battery-indicator LED!
    # Low LED headlamp under front child seat
    c.rect(11, 16, 12, 17, white[6])

    # 1) FRONT HANDLEBAR-MOUNTED CHILD SAFETY SEAT (チャイルドシート前, x=7..16, y=6..16) — UNMANNED!
    # Outer protective charcoal shell + 3/4 open interior with warm tan padded seat & grab bar
    c.hline(11, 15, 6, kuro[3])              # tall protective front headrest back (at handlebar side)
    c.rect(8, 7, 15, 13, kuro[2])
    c.rect(9, 8, 13, 11, cha[5])             # warm tan/beige padded inner bucket seat cavity!
    c.hline(10, 12, 8, cream[5])             # headrest cushion highlight (empty!)
    c.hline(7, 12, 10, kuro[4])              # wrap-around child front safety grab bar!
    c.vline(7, 9, 13, kuro[1])
    c.rect(8, 12, 14, 14, kuro[1])           # lower seat bucket shell
    c.rect(8, 14, 10, 16, kuro[0])           # molded front footrest steps
    # Adult handlebars & e-bike digital controller peeking beside front seat (x=15..18, y=7..10)
    c.hline(16, 18, 9, kuro[3])              # near adult handgrip
    c.px(16, 8, white[6])                    # white LCD assist-level display!

    # Unmanned Adult Comfort Saddle in center (x=21..27, y=12..14)
    c.vline(23, 14, 15, steel[4])
    c.hline(22, 26, 12, kuro[0])
    c.rect(21, 13, 27, 14, kuro[3])
    c.hline(22, 25, 13, kuro[4])

    # 2) REAR HIGH-BACK BUCKET CHILD SAFETY SEAT (チャイルドシート後, x=30..41, y=6..19) — UNMANNED!
    # Tall side-impact headrest wings (x=37..41, y=6..11) + 3/4 open bucket seat cavity + footguards
    c.hline(37, 40, 6, kuro[0])
    c.rect(36, 7, 41, 16, kuro[2])           # high protective backrest shell
    c.vline(41, 7, 16, kuro[0])
    c.hline(37, 40, 7, kuro[4])              # sunlit top edge of headrest
    # 3/4 Open Seat Interior showing empty tan/cream 5-point cushion & armrests (x=31..38, y=10..15)
    c.rect(32, 9, 37, 14, cha[5])            # empty tan inner cushion pad!
    c.hline(34, 37, 9, cream[5])             # upper backrest cushion highlight
    c.vline(35, 10, 13, kuro[2])             # buckled empty 5-point harness strap!
    c.hline(30, 37, 12, kuro[4])             # near 3/4 wrap-around side armrest bar!
    c.rect(31, 13, 40, 16, navy[2])          # lower navy/charcoal seat shell
    c.hline(31, 39, 13, kuro[3])
    # Molded child leg-guards & footpegs flanking rear wheel (x=31..34, y=17..20)
    c.rect(32, 17, 34, 19, kuro[1])
    c.hline(31, 34, 20, kuro[3])             # child footrest step

    c.save("jp-j16-mamachari-child")


# ---------------------------------------------------------------------------
# 8. jp-j16-school-bike-sv (3x2 = 48x32, Class B)
# Crisp silver Japanese high-school commuter bicycle with wire front
# book-basket, stainless fenders and rear kickstand. NO people.
# ---------------------------------------------------------------------------
def gen_school_bike_sv() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    red = P["red"]
    pave = P["pavement"]

    # Oriented facing RIGHT (front basket at right x=35..43, rear kickstand at left x=7..13)
    c.hline(6, 42, 28, pave[0])
    c.hline(8, 40, 29, pave[1])

    # 27-inch crisp stainless spoked commuter wheels (11x11 at cx=12,cy=22 & cx=36,cy=22)
    draw_bicycle_wheel(c, 12, 22, diameter=11)
    draw_bicycle_wheel(c, 36, 22, diameter=11)

    # Gleaming Stainless-Steel Mudguards/Fenders over both 27-inch wheels
    for dx, dy in [(-5, 0), (-5, -1), (-4, -3), (-3, -4), (-2, -5), (-1, -6), (0, -6), (1, -6), (2, -5), (3, -4)]:
        c.px(12 + dx, 22 + dy, white[6] if dx <= 0 else steel[5])
    c.px(6, 20, red[4])                      # solar LED tail blinker on rear fender!
    for dx, dy in [(-4, -3), (-3, -4), (-2, -5), (-1, -6), (0, -6), (1, -6), (2, -6), (3, -5)]:
        c.px(36 + dx, 22 + dy, white[6] if dx <= 0 else steel[5])

    # Crisp Silver Rear Frame Kickstand (x=7..13, y=22..28)
    c.line(12, 22, 8, 28, steel[4])
    c.line(12, 22, 13, 28, steel[5])
    c.hline(8, 13, 28, steel[2])

    # Crisp Metallic Silver High-School Staggered Commuter Frame (通学アルベルト風)
    # Front fork & head tube (x=32..36, y=11..22)
    c.line(33, 11, 36, 22, steel[5])
    c.vline(33, 11, 15, white[6])
    # Straight sporty dual/sloped silver top-tube & down-tube (x=21..33, y=13..22)
    c.line(22, 14, 33, 13, white[6])         # crisp silver upper top tube!
    c.line(22, 15, 33, 14, steel[4])
    c.line(24, 22, 33, 15, steel[5])         # silver down tube
    # Seat tube, seat stays & silver belt-drive half chain-guard (x=12..25)
    c.line(21, 13, 24, 22, steel[5])
    c.line(13, 21, 21, 15, steel[4])         # rear seat stay
    c.rect(13, 21, 25, 22, steel[5])         # sleek silver belt-drive guard
    c.hline(14, 24, 21, white[6])
    c.px(24, 22, steel[6])
    c.hline(24, 25, 24, kuro[1])             # pedal

    # All-Rounder Stainless Commuter Handlebars & Auto-LED Headlamp (x=30..35, y=6..10)
    c.vline(33, 8, 11, steel[5])
    c.line(33, 7, 31, 6, steel[4])           # far bar arm
    c.hline(29, 31, 6, kuro[1])              # far black grip
    c.line(33, 8, 31, 9, white[6])           # near stainless bar arm
    c.hline(29, 31, 9, kuro[2])              # near black grip
    c.px(32, 7, steel[6])                    # silver bell
    # Bright white LED hub-dynamo headlamp below front basket (x=34..35, y=15..16)
    c.rect(34, 15, 35, 16, white[6])

    # Wide Rectangular Stainless Wire Front Book-Basket (学生カバン用ワイドカゴ, x=35..43, y=9..15)
    # 3px deep 3/4 open stainless rim mouth + crisp silver wire grid!
    c.hline(35, 42, 9, steel[5])             # far rim
    c.rect(36, 10, 42, 11, kuro[2])          # open basket interior depth
    c.hline(36, 43, 11, white[6])            # gleaming near stainless rim!
    for by in range(12, 15):
        for bx in range(36, 43):
            c.px(bx, by, cw[5] if ((bx + by) % 2 == 0) else steel[3])
    c.vline(35, 9, 15, steel[4])
    c.vline(43, 11, 15, white[6])
    c.hline(36, 43, 15, steel[5])
    c.line(37, 15, 35, 17, steel[4])         # basket support strut

    # Black Sporty Commuter Saddle + Integrated Circle-Lock at Seat Stay (x=19..24, y=11..13) — unmanned!
    c.vline(21, 12, 14, steel[5])
    c.rect(19, 11, 24, 12, kuro[3])          # 3/4 black saddle top
    c.hline(20, 23, 11, kuro[4])
    c.hline(19, 24, 13, kuro[1])
    c.px(19, 16, kuro[2])                    # Japanese rear wheel ring-lock (サークル錠)!

    # Crisp 3/4 Stainless Class-27 Rear Rack (x=7..18, y=13..15)
    c.hline(8, 17, 13, steel[4])             # far stainless rail
    for rx in (10, 13, 16):
        c.vline(rx, 13, 15, steel[5])
    c.hline(7, 18, 15, white[6])             # near bright stainless rail
    c.px(7, 14, white[6])
    c.line(16, 15, 13, 20, steel[4])

    c.save("jp-j16-school-bike-sv")


# ---------------------------------------------------------------------------
# 9. jp-j16-road-bike-jp-r (3x2 = 48x32, Class B)
# Sleek crimson-and-black Japanese carbon racing road bicycle with drop
# handlebars leaning against a low curb stand. NO people.
# ---------------------------------------------------------------------------
def gen_road_bike_jp_r() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    red = P["red"]
    maple = P["maple"]
    conc = P["concrete"]
    pave = P["pavement"]

    # 1) LOW 3/4 CONCRETE CURB BLOCK & STEEL FRONT-WHEEL SLOT STAND (x=4..43, y=24..30)
    # Gives rock-solid Class B 3/4 orthographic street grounding!
    c.hline(5, 43, 29, pave[0])
    c.hline(7, 41, 30, pave[1])
    # Low 3/4 concrete sidewalk curb stand slab behind/under wheels (x=5..20, y=24..28)
    c.hline(6, 19, 24, conc[2])
    c.rect(5, 25, 20, 26, conc[5])           # 3/4 sunlit concrete curb top plane!
    c.hline(6, 18, 25, conc[6])
    c.hline(5, 20, 27, conc[3])              # 1px front curb bevel
    c.hline(5, 20, 28, conc[1])              # curb shadow base
    # Painted road/gutter shadow line extending under rear wheel
    c.hline(21, 42, 27, pave[1])
    c.hline(22, 41, 28, pave[0])
    # Dark steel wheel-cradle hoop bolted onto the low curb stand holding front tire (x=7..10, y=20..26)
    c.vline(7, 20, 25, steel[2])
    c.vline(9, 21, 26, steel[4])
    c.hline(7, 9, 20, steel[5])

    # 2) Deep-Section Carbon Aero 700c Racing Wheels with Disc Rotors (cx=12,cy=21 & cx=36,cy=21)
    draw_bicycle_wheel(c, 12, 21, diameter=11, aero_carbon=True)
    draw_bicycle_wheel(c, 36, 21, diameter=11, aero_carbon=True)

    # 3) Sleek Crimson-and-Black Aero Carbon Diamond Racing Frame (facing left)
    # Bladed matte-black & crimson carbon aero front fork (x=12..15, y=13..21)
    c.line(15, 13, 12, 21, kuro[1])
    c.line(14, 13, 12, 20, red[3])           # crimson leading fork blade accent
    # Aero head tube (x=14..15, y=11..14)
    c.rect(14, 11, 15, 14, red[4])
    c.px(14, 11, red[5])
    # Horizontal sculpted crimson carbon top tube (x=15..29, y=12..13)
    c.hline(15, 29, 12, red[5])              # razor-bright crimson top plane!
    c.hline(15, 28, 13, red[3])
    # Thick aero carbon down tube: crimson upper transitioning to matte black carbon lower (x=15..24, y=14..21)
    c.line(15, 14, 23, 21, kuro[1])
    c.line(16, 14, 24, 21, kuro[2])
    c.line(15, 14, 19, 17, red[3])
    c.px(19, 17, white[6])                   # crisp white 'BRIDGESTONE / ANCHOR' frame lettering glint!
    c.px(21, 19, white[5])
    # Aero carbon seat tube + dropped crimson rear seat stays + black carbon chainstays
    c.line(29, 10, 24, 21, kuro[2])          # aero carbon seat tube
    c.line(28, 12, 24, 20, red[3])
    c.line(28, 14, 36, 21, red[4])           # dropped aero crimson seat stay!
    c.hline(24, 36, 21, kuro[1])             # thick carbon chainstay
    c.hline(25, 35, 22, kuro[3])             # silver/grey racing chain tension line

    # Black Hollowtech Carbon Crankset, Chainring & Rear Derailleur (x=23..37, y=20..23)
    c.rect(23, 20, 25, 22, kuro[1])
    c.px(24, 21, steel[5])
    c.px(23, 20, kuro[4])                    # outer 52T chainring glint
    c.px(36, 22, kuro[2])                    # rear derailleur cage
    c.px(36, 23, red[4])                     # anodized red ceramic pulley wheel!

    # Sporty White/Red Bidon Water Bottle in Carbon Bottle Cage inside frame triangle (x=20..22, y=16..18)
    c.line(20, 17, 21, 18, white[6])
    c.px(20, 16, red[4])                     # red bottle cap!

    # 4) ICONIC CURVED DROP HANDLEBARS (ドロップハンドル, x=8..15, y=8..14) — 3/4 staggered!
    # Far drop bar hook & crimson brake hood (higher Y = 8..11)
    c.hline(10, 13, 8, kuro[2])
    c.px(9, 8, red[3])                       # far crimson STI shifter hood!
    c.px(9, 9, kuro[1])
    c.px(10, 10, kuro[1])                    # far curved drop hook
    # Aero black stem + near drop bar curve & bright crimson STI shifter hood (lower Y = 9..13)
    c.hline(11, 14, 10, kuro[3])             # 3/4 flat aero bar top
    c.rect(9, 9, 10, 10, red[4])             # near crimson STI brake/shifter hood
    c.px(9, 9, red[5])
    c.px(8, 11, kuro[2])                     # forward curve of drop bar
    c.px(8, 12, kuro[2])
    c.hline(9, 11, 13, kuro[1])              # lower drop grip return!
    c.px(11, 13, red[4])                     # anodized red bar-end plug

    # 5) High-Set Razor-Slim Carbon Racing Saddle (x=26..32, y=8..10) — unmanned!
    c.line(29, 10, 28, 12, kuro[1])          # aero carbon seatpost
    c.hline(26, 32, 9, kuro[3])              # slim flat 3/4 racing saddle top
    c.hline(27, 31, 8, kuro[4])
    c.px(31, 9, red[4])                      # crimson racing tail accent on saddle
    c.hline(27, 31, 10, kuro[0])

    c.save("jp-j16-road-bike-jp-r")


# ---------------------------------------------------------------------------
# 10. jp-j16-kickboard-luup (2x2 = 32x32, Class B)
# Pair of sleek teal-and-black modern Tokyo shared electric kick-scooters
# parked neatly on a painted sidewalk dock strip. NO people.
# ---------------------------------------------------------------------------
def gen_kickboard_luup() -> None:
    c = PixelCanvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    teal = P["teal"]
    asph = P["asphalt"]
    red = P["red"]
    pave = P["pavement"]

    # 1) 3/4 PAINTED TOKYO SIDEWALK DOCK STRIP (LUUP ポート枠, x=2..29, y=18..30)
    # 11px deep 3/4 dark tarmac port mat + 2px front thickness edge + crisp painted teal/white bay lines!
    c.hline(3, 29, 30, pave[0])              # subtle drop shadow under port mat
    c.rect(2, 18, 29, 28, asph[2])           # 3/4 dark asphalt port surface
    c.hline(3, 28, 18, asph[3])
    c.hline(2, 29, 29, asph[0])              # crisp front slab thickness edge!
    # Painted white & mint-teal Tokyo shared-port border & diagonal parking-slot divider lines
    c.hline(3, 28, 19, white[5])             # rear white painted port boundary line
    c.vline(3, 19, 27, teal[4])              # left mint-teal corner bracket
    c.hline(3, 7, 27, teal[4])
    c.vline(28, 19, 27, teal[4])             # right mint-teal corner bracket
    c.hline(24, 28, 27, teal[4])
    # Angled center bay divider line between Scooter 1 and Scooter 2
    c.line(14, 20, 17, 27, white[4])
    # Subtle contact shadows of the two kickboards on the dark dock surface
    c.hline(5, 18, 24, asph[0])
    c.hline(13, 26, 27, asph[0])

    def draw_one_luup(ox: int, oy: int) -> None:
        """
        Draw one sleek mint-teal & matte-black Tokyo shared e-kickboard in 3/4 view.
        ox, oy = front wheel center coordinates.
        """
        # Compact chunky 5x5 black front & rear electric hub wheels
        # Front wheel at (ox, oy), rear wheel at (ox + 10, oy)
        for wx in (ox, ox + 10):
            c.rect(wx - 1, oy - 2, wx + 1, oy + 2, kuro[1])
            c.rect(wx - 2, oy - 1, wx + 2, oy + 1, kuro[1])
            c.px(wx - 1, oy - 2, kuro[3])
            c.px(wx - 2, oy - 1, kuro[2])
            c.px(wx + 1, oy + 2, kuro[0])
            c.px(wx + 2, oy + 1, kuro[0])
            c.px(wx, oy, teal[4])            # signature mint-teal motor hub rim!

        # 3/4 Low Flat Footboard Deck (3px tall: grip-tape top plane + mint-teal chassis rail!)
        c.hline(ox + 2, ox + 9, oy - 2, kuro[2])   # 3/4 non-slip dark grip-tape deck top!
        c.hline(ox + 3, ox + 8, oy - 2, kuro[3])
        c.hline(ox + 1, ox + 9, oy - 1, teal[4])   # bright mint-teal aluminum deck side rail!
        c.hline(ox + 2, ox + 9, oy, teal[2])       # deck underside shadow
        # Deployed black mini kickstand under deck
        c.px(ox + 4, oy + 1, kuro[0])
        c.px(ox + 3, oy + 2, kuro[0])

        # Rear mint-teal fender arch & glowing red LED brake light
        c.hline(ox + 9, ox + 11, oy - 3, teal[4])
        c.px(ox + 12, oy - 2, red[4])

        # Thick mint-teal downtube neck + tall raked LUUP steering stem column!
        # Rises from (ox+1, oy-2) up to handlebar head at (ox, oy-15)
        c.line(ox + 2, oy - 1, ox + 1, oy - 4, teal[4])
        c.vline(ox, oy - 14, oy - 3, teal[4])      # sunlit mint-teal stem front
        c.vline(ox + 1, oy - 13, oy - 4, teal[2])  # stem shaded back face
        c.px(ox, oy - 10, white[6])                # vertical white 'LUUP' stem logo pixels!
        c.px(ox, oy - 8, white[6])
        c.px(ox, oy - 6, white[5])
        # Front fork leg down to front hub
        c.vline(ox, oy - 2, oy, kuro[2])

        # 3/4 Staggered Black T-Bar Handlebar, IoT QR Display Box & LED Headlight
        # Far black handgrip (higher Y = oy - 16, shifted +1 right)
        c.hline(ox + 1, ox + 2, oy - 16, kuro[1])
        c.px(ox + 1, oy - 15, kuro[2])
        # Center IoT smartphone/QR cradle & white LED headlight
        c.rect(ox - 1, oy - 15, ox + 1, oy - 14, kuro[2])
        c.px(ox, oy - 15, white[6])                # white QR code / status screen top!
        c.px(ox - 1, oy - 14, white[6])            # bright front LED headlamp!
        # Near black handgrip & brake lever (lower Y = oy - 13)
        c.hline(ox - 1, ox + 1, oy - 13, kuro[3])
        c.px(ox - 2, oy - 13, steel[5])            # silver hand-brake lever tip

    # Draw Back-Left Kick-Scooter #1 first, then Front-Right Kick-Scooter #2 (painter's order!)
    draw_one_luup(6, 21)
    draw_one_luup(15, 24)

    c.save("jp-j16-kickboard-luup")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j16-supercub-green", 3, 2, "B"),
    ("jp-j16-supercub-red-p", 3, 2, "B"),
    ("jp-j16-supercub-blue", 3, 2, "B"),
    ("jp-j16-scooter-retro-c", 2, 2, "B"),
    ("jp-j16-delivery-3wheel", 3, 2, "B"),
    ("jp-j16-mamachari-cream", 3, 2, "B"),
    ("jp-j16-mamachari-child", 3, 2, "B"),
    ("jp-j16-school-bike-sv", 3, 2, "B"),
    ("jp-j16-road-bike-jp-r", 3, 2, "B"),
    ("jp-j16-kickboard-luup", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 320
    cell_h = 264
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
        "J16 Japanese Vehicles - Batch j16_b05 Super Cubs, Scooters, Mamachari & Bicycles (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 16 + (168 - up.height) // 2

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
    gen_supercub_green()
    gen_supercub_red_p()
    gen_supercub_blue()
    gen_scooter_retro_c()
    gen_delivery_3wheel()
    gen_mamachari_cream()
    gen_mamachari_child()
    gen_school_bike_sv()
    gen_road_bike_jp_r()
    gen_kickboard_luup()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
