#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 Batch c12_b04.

Batch c12_b04: 버스정류장·터미널·택시승강장 10종
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()

# Tiny pixel-font helper (strictly 1px binary pixels)
GLYPHS_3X5: dict[str, list[str]] = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "I": ["1", "1", "1", "1", "1"],
    "L": ["100", "100", "100", "100", "111"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "X": ["101", "101", "010", "101", "101"],
}

GLYPHS_3X4: dict[str, list[str]] = {
    "V": ["101", "101", "101", "010"],
    "A": ["010", "101", "111", "101"],
    "L": ["100", "100", "100", "111"],
    "E": ["111", "110", "100", "111"],
    "T": ["111", "010", "010", "010"],
    "B": ["110", "111", "101", "110"],
    "U": ["101", "101", "101", "111"],
    "S": ["011", "110", "001", "110"],
}


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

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

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = c

    def text(
        self,
        x: int,
        y: int,
        s: str,
        c: tuple[int, int, int, int],
        font_map: dict[str, list[str]] = GLYPHS_3X5,
        gap: int = 1,
    ) -> int:
        cx = x
        for ch in s:
            rows = font_map[ch]
            gw = len(rows[0])
            for dy, row in enumerate(rows):
                for dx, bit in enumerate(row):
                    if bit == "1":
                        self.set(cx + dx, y + dy, c)
            cx += gw + gap
        return cx - gap


# ---------------------------------------------------------------------------
# 1. mo2k-c12-bus-shelter-mod (5x3 = 80x48, Class C)
# Sleek dark-grey glass-and-steel urban bus stop shelter with glowing route ad
# panel, bench, and illuminated roof canopy
# ---------------------------------------------------------------------------
def gen_bus_shelter_mod() -> Image.Image:
    c = Canvas(5, 3)  # 80x48
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    blue = R["blue"]
    green = R["green"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    cedar = R["cedar"]
    wood = R["wood"]
    asph = R["asphalt"]

    # Ground contact shadow (Class C depth grounding, shifted down-right)
    c.rect(5, 42, 76, 45, asph[1])
    c.rect(7, 44, 77, 46, asph[0])
    c.set(5, 45, (0, 0, 0, 0))
    c.set(77, 42, (0, 0, 0, 0))

    # Rear curb / base sill beam connecting rear glass wall (y=39..41)
    c.rect(7, 39, 73, 40, steel[2])
    c.hline(7, 73, 39, steel[4])
    c.hline(7, 73, 41, kuro[0])

    # Rear glass bays (x=26..72, y=16..38) behind bench
    for bx0, bx1 in ((27, 48), (51, 71)):
        c.rect(bx0, 16, bx1, 38, glass[1])
        c.rect(bx0, 16, bx1, 18, glass[0])  # under-canopy cast shadow on glass
        c.rect(bx0 + 1, 19, bx1 - 1, 28, glass[2])
        # Diagonal glass specular reflection streaks
        for i in range(8):
            c.set(bx0 + 4 + i, 26 - i, glass[4])
            c.set(bx0 + 5 + i, 26 - i, glass[5])
            c.set(bx0 + 12 + i, 35 - i, glass[3])
        # Brushed steel mid safety rail & etched glass decal strip
        c.hline(bx0, bx1, 29, steel[4])
        c.hline(bx0, bx1, 30, steel[2])
        c.hline(bx0 + 1, bx1 - 1, 27, glass[4])

    # Vertical structural mullions at back wall
    for mx in (25, 49):
        c.vline(mx, 16, 40, kuro[1])
        c.vline(mx + 1, 16, 40, steel[2])

    # Left Illuminated Route Map & City Poster Lightbox (x=8..24, y=16..40)
    c.box(8, 16, 24, 40, kuro[0], kuro[2])
    c.box(9, 17, 23, 39, steel[3], wh[6])
    # Poster top header (Seoul Smart Bus blue/orange info bar)
    c.rect(10, 18, 22, 20, blue[3])
    c.hline(10, 14, 19, wh[6])
    c.rect(19, 18, 22, 20, orange[3])
    c.set(20, 19, yellow[5])
    # Glowing colorful transit route lines diagram on white lightbox
    c.rect(10, 21, 22, 31, wh[5])
    for i in range(6):
        c.set(11 + i, 23 + i, blue[4])
        c.set(11 + i, 28 - (i // 2), green[3])
    c.hline(14, 21, 25, orange[4])
    c.vline(17, 22, 30, red[3])
    # Interchange station dots
    for sx, sy in ((14, 25), (17, 25), (17, 28), (12, 24)):
        c.set(sx, sy, wh[6])
    # Lower schedule rows inside lightbox
    c.rect(10, 32, 22, 38, cw[5])
    for ry in (33, 35, 37):
        c.hline(11, 14, ry, blue[3])
        c.hline(16, 21, ry, steel[3])

    # Rear legs for back frame (Class C back depth at y=40..42)
    for lx in (25, 49):
        c.rect(lx, 40, lx + 1, 42, kuro[1])

    # Waiting Bench inside shelter (x=30..67, y=29..43)
    # Slatted warm cedar backrest (y=29..32)
    c.box(30, 28, 66, 32, wood[0], cedar[3])
    c.hline(31, 65, 29, cedar[5])
    c.hline(31, 65, 30, cedar[3])
    c.hline(31, 65, 31, wood[2])
    # Seat vertical supports
    for sx in (33, 48, 63):
        c.vline(sx, 32, 34, steel[2])
    # 3/4 Seat plane (3px top + 1px front lip, Class C bench proportion)
    c.hline(29, 67, 34, wood[0])
    c.hline(30, 66, 35, cedar[5])
    c.hline(30, 66, 36, cedar[4])
    c.hline(30, 66, 37, cedar[2])
    c.hline(29, 67, 38, wood[0])
    # Anti-lie individual steel armrests / dividers on seat
    for ax in (30, 42, 54, 66):
        c.vline(ax, 33, 37, steel[4])
        c.set(ax, 32, steel[5])
    # Bench legs (front/back depth offset)
    for lx in (32, 48, 64):
        c.rect(lx, 39, lx + 1, 43, steel[2])
        c.vline(lx, 39, 42, steel[4])
        c.hline(lx, lx + 1, 43, kuro[0])

    # Small smart card tag / trash module attached near right pillar (x=68..71, y=27..39)
    c.box(68, 27, 71, 39, kuro[0], steel[2])
    c.rect(69, 28, 70, 31, blue[3])
    c.set(69, 29, cw[5])  # T-money sensor

    # Foreground left & right main canopy pillars (Class C front legs extending to y=44!)
    for px0 in (4, 72):
        c.vline(px0, 15, 44, kuro[0])
        c.vline(px0 + 1, 15, 44, steel[3])
        c.vline(px0 + 2, 15, 44, kuro[2])
        c.vline(px0 + 3, 15, 44, kuro[0])
        # Stainless anchor boot
        c.rect(px0, 43, px0 + 3, 44, steel[4])
        c.hline(px0 - 1, px0 + 4, 44, kuro[0])

    # ------------------------------------------------------------------
    # Sleek 3/4 Roof Canopy (x=2..77, y=3..15) — strictly orthogonal!
    # ------------------------------------------------------------------
    # Outer roof frame (8px top surface y=3..10)
    c.box(2, 3, 77, 11, kuro[0], kuro[2])
    c.hline(3, 76, 4, steel[4])  # top-left lit rear bevel
    c.vline(3, 4, 10, steel[4])
    # 4 Skylight glass roof bays on the 3/4 top deck
    bay_ranges = [(6, 21), (24, 38), (41, 55), (58, 73)]
    for gx0, gx1 in bay_ranges:
        c.box(gx0, 5, gx1, 10, kuro[1], glass[2])
        c.hline(gx0 + 1, gx1 - 1, 6, glass[3])
        c.hline(gx0 + 1, gx1 - 1, 7, glass[4])
        # Specular skylight highlight
        c.hline(gx0 + 2, gx0 + 6, 6, glass[6])
        c.hline(gx0 + 4, gx0 + 9, 7, glass[5])

    # Crisp 1px front roof overhang lip (y=11)
    c.hline(2, 77, 11, steel[5])
    c.set(2, 11, kuro[0])
    c.set(77, 11, kuro[0])

    # Front Fascia Band (y=12..14) with Seoul Bus badge, station strip & status LED
    c.rect(2, 12, 77, 14, kuro[1])
    c.vline(2, 12, 14, kuro[0])
    c.vline(77, 12, 14, kuro[0])
    # Left Blue/Green Bus Stop Route Badge
    c.rect(5, 12, 13, 14, blue[3])
    c.rect(6, 13, 8, 13, wh[6])
    c.rect(10, 12, 13, 14, green[3])
    c.set(11, 13, wh[6])
    # Station Korean-style pixel name blocks on fascia
    for tx in (17, 21, 25, 29, 34, 38):
        c.rect(tx, 13, tx + 2, 13, cw[5])
    # Right digital stop ID badge (e.g. amber/cyan indicator)
    c.rect(65, 12, 74, 14, kuro[0])
    c.hline(66, 70, 13, orange[4])
    c.hline(72, 73, 13, green[4])

    # Illuminated LED under-canopy ceiling strip (y=15)
    c.hline(4, 75, 15, kuro[0])
    c.hline(8, 71, 15, cw[5])
    for dx in (25, 49):
        c.set(dx, 15, steel[3])

    return c.im


# ---------------------------------------------------------------------------
# 2. mo2k-c12-bus-stop-bit (1x3 = 16x48, Class B)
# Modern blue-and-silver smart bus-stop sign pole with glowing real-time LED
# bus arrival display and route number
# ---------------------------------------------------------------------------
def gen_bus_stop_bit() -> Image.Image:
    c = Canvas(1, 3)  # 16x48
    kuro = R["kuro"]
    steel = R["steel"]
    blue = R["blue"]
    navy = R["navy"]
    glass = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    green = R["green"]
    orange = R["orange"]
    yellow = R["yellow"]
    teal = R["teal"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 44, 13, 46, asph[1])
    c.rect(5, 45, 14, 46, asph[0])

    # Bolted 3/4 pedestal base (Class B base depth: y=41..45)
    c.box(4, 41, 11, 45, kuro[0], steel[2])
    c.hline(5, 10, 41, steel[5])  # top plate highlight
    c.hline(5, 10, 42, steel[4])  # 2px top plate
    c.hline(5, 10, 43, steel[3])
    c.set(5, 44, kuro[1])  # anchor bolts
    c.set(10, 44, kuro[1])

    # Lower cylindrical silver pole (x=6..9, y=35..41)
    for y in range(35, 41):
        c.set(6, y, kuro[1])
        c.set(7, y, steel[5])
        c.set(8, y, steel[3])
        c.set(9, y, kuro[0])

    # Route Timetable Info Plate (x=3..12, y=29..35)
    c.box(3, 29, 12, 35, navy[0], wh[5])
    c.hline(4, 11, 30, blue[3])
    c.hline(5, 8, 30, wh[6])
    c.hline(4, 6, 32, green[3])
    c.hline(8, 11, 32, steel[3])
    c.hline(4, 6, 34, blue[4])
    c.hline(8, 10, 34, steel[3])

    # BIT Real-Time LED Display Cabinet (x=2..13, y=13..28) — Class B slim bezel!
    # Slim 2px top weather visor (y=13..14)
    c.hline(3, 12, 13, steel[5])
    c.set(2, 13, steel[3])
    c.set(13, 13, steel[2])
    c.hline(2, 13, 14, steel[3])
    # Main dark display housing
    c.box(2, 15, 13, 28, kuro[0], kuro[1])
    c.vline(2, 14, 28, steel[2])  # left lit edge
    # Recessed glowing LED matrix (x=3..12, y=16..27)
    c.rect(3, 16, 12, 27, navy[0])
    # Row 1: Trunk Bus (blue badge + amber "2m")
    c.rect(4, 17, 6, 18, blue[4])
    c.set(4, 17, blue[5])
    c.hline(8, 9, 17, orange[4])
    c.set(9, 18, orange[4])
    c.set(11, 18, yellow[4])
    # Row 2: Branch Bus (green badge + green "5m")
    c.rect(4, 20, 6, 21, green[3])
    c.set(4, 20, green[4])
    c.hline(8, 9, 20, green[4])
    c.set(8, 21, green[5])
    c.set(11, 21, yellow[4])
    # Row 3: Express Bus (red/orange badge + "9m")
    c.rect(4, 23, 6, 24, orange[3])
    c.hline(8, 10, 23, yellow[4])
    c.set(11, 24, teal[4])
    # Bottom status ticker bar
    c.hline(4, 8, 26, teal[5])
    c.hline(10, 11, 26, cw[5])

    # Neck collar between top sign & BIT display (x=6..9, y=11..12)
    c.rect(6, 11, 9, 12, steel[3])
    c.set(7, 11, steel[5])

    # Top Circular/Rounded Seoul Blue BUS Sign Medallion (x=3..12, y=2..10)
    c.hline(5, 10, 2, navy[1])
    c.hline(4, 11, 3, blue[4])
    c.rect(3, 4, 12, 9, blue[3])
    c.hline(4, 11, 10, navy[0])
    c.vline(3, 4, 9, navy[1])
    c.vline(12, 4, 9, navy[0])
    # Slim top highlight arc
    c.hline(5, 9, 3, blue[5])
    # Crisp white front Bus Icon inside medallion (x=5..10, y=4..8)
    c.rect(5, 4, 10, 8, wh[6])
    c.rect(6, 5, 9, 6, navy[1])  # bus windshield
    c.set(6, 5, glass[5])
    c.set(5, 7, yellow[4])  # left headlight
    c.set(10, 7, yellow[4])  # right headlight
    c.set(6, 9, kuro[1])  # bus wheels
    c.set(9, 9, kuro[1])

    return c.im


# ---------------------------------------------------------------------------
# 3. mo2k-c12-taxi-stand-sign (2x3 = 32x48, Class C)
# Bright orange-and-black illuminated 'TAXI' curb shelter sign post paired with
# sleek steel queue divider rail
# ---------------------------------------------------------------------------
def gen_taxi_stand_sign() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    kuro = R["kuro"]
    steel = R["steel"]
    orange = R["orange"]
    yellow = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    asph = R["asphalt"]

    # Ground contact shadows for totem & front/back stanchion legs
    c.rect(4, 43, 16, 46, asph[1])
    c.rect(6, 44, 17, 46, asph[0])
    c.rect(15, 40, 21, 42, asph[1])  # back rail leg shadow
    c.rect(17, 41, 30, 45, asph[1])  # rail shadow
    c.rect(25, 43, 30, 46, asph[0])  # front rail leg shadow

    # ------------------------------------------------------------------
    # Right & Foreground: Sleek Brushed-Steel Queue Divider Rail (Class C)
    # Rear leg at x=16..18, y=26..41; Front leg at x=26..28, y=29..44!
    # ------------------------------------------------------------------
    # Rear stanchion leg (higher & slightly shaded for 3/4 depth)
    c.rect(16, 26, 18, 41, steel[2])
    c.vline(16, 26, 40, steel[4])
    c.vline(18, 26, 41, kuro[0])
    c.hline(15, 19, 41, kuro[1])

    # Connecting upper & mid queue rails stepping slightly down-right in 3/4 depth
    # Upper brushed-steel rail (x=17..27, y=27..30)
    c.rect(17, 27, 22, 28, steel[5])
    c.hline(17, 22, 29, kuro[1])
    c.rect(22, 28, 27, 29, steel[5])
    c.hline(22, 27, 30, kuro[1])

    # Mid guard bar with orange-and-black taxi queue stripe (x=17..27, y=33..36)
    c.rect(17, 33, 22, 34, orange[3])
    c.set(19, 33, kuro[1])
    c.set(20, 33, kuro[1])
    c.hline(17, 22, 35, kuro[0])
    c.rect(22, 34, 27, 35, orange[4])
    c.set(24, 34, kuro[1])
    c.set(25, 34, kuro[1])
    c.hline(22, 27, 36, kuro[0])

    # Vertical picket rod in middle of rail
    c.vline(22, 29, 34, steel[3])

    # Front stanchion leg (lower & brighter for 3/4 foreground!)
    c.rect(26, 28, 28, 44, steel[3])
    c.vline(26, 28, 43, steel[6])
    c.vline(27, 28, 43, steel[4])
    c.vline(28, 28, 44, kuro[0])
    c.hline(26, 28, 28, steel[6])
    # Base flange plate
    c.rect(25, 43, 29, 44, steel[4])
    c.hline(25, 29, 45, kuro[0])

    # ------------------------------------------------------------------
    # Left: Tall Orange-and-Charcoal Illuminated 'TAXI' Totem Post
    # ------------------------------------------------------------------
    # Heavy charcoal steel base plate (x=5..15, y=42..45)
    c.box(5, 42, 15, 45, kuro[0], kuro[2])
    c.hline(6, 14, 42, steel[4])
    c.hline(6, 14, 43, kuro[3])

    # Lower charcoal twin-channel post (x=8..12, y=27..42)
    for y in range(27, 42):
        c.set(8, y, kuro[0])
        c.set(9, y, kuro[3])
        c.set(10, y, kuro[2])
        c.set(11, y, kuro[1])
        c.set(12, y, kuro[0])

    # Mid Totem Info Panel (x=4..16, y=13..27)
    c.box(4, 13, 16, 27, kuro[0], kuro[1])
    c.vline(5, 14, 26, kuro[2])
    # Crisp front taxi cab icon on dark charcoal (x=7..13, y=15..20)
    c.hline(9, 11, 15, orange[4])  # taxi roof light!
    c.rect(8, 16, 12, 17, cw[5])  # windshield
    c.rect(7, 18, 13, 19, orange[4])  # orange Seoul taxi hood
    c.set(7, 19, yellow[5])  # headlights
    c.set(13, 19, yellow[5])
    c.set(7, 20, steel[4])
    c.set(13, 20, steel[4])
    # Classic Taxi Checkerboard Band (y=22..23)
    for cx in range(5, 16):
        even = ((cx - 5) // 2) % 2 == 0
        c.set(cx, 22, yellow[4] if even else kuro[0])
        c.set(cx, 23, kuro[0] if even else yellow[4])
    # Queue directional arrow -> right (y=25)
    c.hline(7, 12, 25, orange[4])
    c.set(11, 24, orange[4])
    c.set(13, 25, yellow[5])

    # Top Illuminated 'TAXI' Lightbox Header (x=2..18, y=2..12)
    # 2px 3/4 top cap (y=2..3)
    c.hline(3, 17, 2, kuro[0])
    c.hline(3, 17, 3, kuro[3])
    c.set(2, 3, kuro[0])
    c.set(18, 3, kuro[0])
    # Main glowing orange beacon face (x=2..18, y=4..12)
    c.box(2, 4, 18, 12, kuro[0], orange[4])
    c.hline(3, 17, 5, yellow[4])  # top inner glow
    c.hline(3, 17, 11, orange[3])  # bottom inner shade
    # Crisp 1x-readable dark charcoal 'TAXI' text (x=4..16, y=6..10)
    c.text(4, 6, "TAXI", kuro[0], GLYPHS_3X5, gap=1)

    return c.im


# ---------------------------------------------------------------------------
# 4. mo2k-c12-terminal-gate-b (3x3 = 48x48, Class B)
# Express bus terminal boarding gate doorway banner displaying bold gate number
# '07' and destination LED scroll
# ---------------------------------------------------------------------------
def gen_terminal_gate_b() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    navy = R["navy"]
    blue = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    red = R["red"]
    asph = R["asphalt"]

    # Threshold & contact shadow (y=44..46)
    c.rect(3, 44, 45, 46, asph[1])
    c.rect(5, 45, 46, 46, asph[0])

    # Strictly vertical outer architectural portal frame (x=2..45, y=2..44)
    # Class B 6px 3/4 Top Lintel Surface (y=2..7)
    c.box(2, 2, 45, 8, kuro[0], steel[4])
    c.rect(3, 3, 44, 7, steel[4])
    c.hline(3, 44, 3, cw[4])  # rear top bevel highlight
    c.vline(3, 3, 7, cw[4])
    # Architectural panel seams on top lintel
    for sx in (15, 32):
        c.vline(sx, 3, 7, steel[3])
    # 1px crisp front lintel edge (y=8) + 1px eave shadow (y=9)
    c.hline(2, 45, 8, cw[5])
    c.set(2, 8, kuro[0])
    c.set(45, 8, kuro[0])
    c.hline(2, 45, 9, kuro[0])

    # Boarding Gate Banner & LED Fascia (x=2..45, y=10..20)
    c.box(2, 10, 45, 20, kuro[0], navy[1])
    c.hline(3, 44, 11, navy[2])

    # Left Bold Gate Number Badge '07' (x=4..17, y=11..19)
    c.box(4, 11, 17, 19, navy[0], blue[3])
    c.hline(5, 16, 12, blue[4])
    # Bold 4x5 '0' (x=6..9, y=13..17) and '7' (x=11..14, y=13..17)
    # '0'
    c.rect(6, 13, 9, 17, wh[6])
    c.rect(7, 14, 8, 16, blue[3])
    # '7'
    c.hline(11, 14, 13, wh[6])
    c.set(14, 14, wh[6])
    c.set(13, 15, wh[6])
    c.set(12, 16, wh[6])
    c.set(12, 17, wh[6])
    # Tiny orange underline accent
    c.hline(5, 16, 18, orange[4])

    # Right Destination LED Matrix Scroll (x=19..43, y=11..19)
    c.box(19, 11, 43, 19, kuro[0], kuro[0])
    # Top row: Green destination blocks + boarding arrow (e.g. "고속 부산 ->")
    for gx in (21, 25, 29, 33):
        c.rect(gx, 13, gx + 2, 14, green[4])
        c.set(gx, 13, green[5])
    # Glowing green arrow ->
    c.hline(38, 41, 14, green[5])
    c.set(40, 13, green[5])
    c.set(40, 15, green[4])
    # Bottom row: Amber departure time "14:30" + platform status
    c.hline(21, 22, 17, orange[4])
    c.hline(24, 26, 17, orange[4])
    c.set(28, 16, yellow[5])
    c.set(28, 17, yellow[5])
    c.hline(30, 34, 17, yellow[4])
    c.hline(37, 41, 17, orange[4])

    # Lower Portal Jambs & Automatic Sliding Glass Doors (x=2..45, y=21..44)
    # Left & Right Stainless Jamb Pillars (x=2..6 and x=41..45)
    for px0 in (2, 41):
        c.box(px0, 21, px0 + 4, 44, kuro[0], steel[3])
        c.vline(px0 + 1, 22, 43, steel[5])
        c.vline(px0 + 2, 22, 43, steel[4])
        c.vline(px0 + 3, 22, 43, steel[2])

    # QR / Ticket scanner pod on right jamb pillar (x=42..44, y=28..33)
    c.rect(42, 28, 44, 33, kuro[0])
    c.rect(42, 29, 43, 30, green[4])
    c.set(43, 32, blue[4])

    # Automatic Door Transom Header & Motion Sensor (x=7..40, y=21..23)
    c.rect(7, 21, 40, 23, steel[2])
    c.hline(7, 40, 23, kuro[0])
    # Motion sensor pod in center
    c.rect(21, 21, 26, 22, kuro[0])
    c.set(22, 21, green[5])
    c.set(25, 21, red[4])

    # 4 Glass Panels: fixed left (7..13), sliding left (14..23), sliding right (24..33), fixed right (34..40)
    panels = [(7, 13), (14, 23), (24, 33), (34, 40)]
    for idx, (gx0, gx1) in enumerate(panels):
        c.box(gx0, 24, gx1, 43, steel[2], glass[1])
        c.rect(gx0 + 1, 25, gx1 - 1, 32, glass[2])
        # Diagonal glass reflection
        for r in range(4):
            rx = gx0 + 2 + r
            ry = 29 - r
            if rx < gx1:
                c.set(rx, ry, glass[5])
        # Horizontal express-terminal safety decal stripe across glass (y=33..34)
        c.hline(gx0 + 1, gx1 - 1, 33, blue[4])
        c.hline(gx0 + 1, gx1 - 1, 34, yellow[4] if idx in (1, 2) else cw[5])
        # Bottom stainless kickplate (y=41..42)
        c.rect(gx0 + 1, 41, gx1 - 1, 42, steel[3])

    # Center automatic door meeting seam (x=23..24) + green open arrows on glass
    c.vline(23, 24, 43, kuro[0])
    c.vline(24, 24, 43, steel[4])
    c.hline(18, 20, 30, cw[5])
    c.set(18, 29, cw[5])
    c.hline(27, 29, 30, cw[5])
    c.set(29, 29, cw[5])

    # Stainless floor threshold rail (x=7..40, y=44)
    c.hline(7, 40, 44, steel[4])

    return c.im


# ---------------------------------------------------------------------------
# 5. mo2k-c12-highway-toll-bth (3x3 = 48x48, Class A)
# Blue-and-white highway tollgate attendant booth with sliding ticket window,
# glowing green arrow, and traffic signal
# ---------------------------------------------------------------------------
def gen_highway_toll_bth() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    glass = R["glass"]
    cream = R["cream"]
    green = R["green"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    conc = R["concrete"]
    asph = R["asphalt"]

    # Ground contact shadow (shifted down-right)
    c.rect(4, 43, 44, 46, asph[1])
    c.rect(6, 45, 45, 46, asph[0])

    # Concrete & Yellow/Black Safety Island Curb Base (x=3..41, y=40..44)
    # 2px 3/4 concrete island top surface (y=40..41)
    c.hline(4, 40, 40, conc[2])
    c.hline(4, 40, 41, conc[5])
    # 3px hazard-striped front curb face (y=42..44)
    c.box(3, 42, 41, 44, kuro[0], yellow[4])
    for hx in range(4, 41):
        if ((hx - 4) // 3) % 2 == 1:
            c.set(hx, 43, kuro[1])

    # ------------------------------------------------------------------
    # Strictly Vertical Class A Booth Body (x=6..38, y=14..41)
    # ------------------------------------------------------------------
    c.box(6, 14, 38, 41, navy[0], cw[4])
    # Left lit corner bevel & right shaded wall edge (strictly vertical!)
    c.vline(7, 15, 40, wh[6])
    c.vline(37, 15, 40, cw[2])

    # Under-canopy cast eave shadow across top of booth wall (y=14..15)
    c.hline(7, 37, 15, cw[2])

    # Lower Royal-Blue Hi-Pass Wainscoting Panel (x=7..37, y=31..40)
    c.rect(7, 31, 37, 40, blue[3])
    c.hline(7, 37, 31, blue[5])  # cyan/blue belt trim
    c.hline(7, 37, 32, teal[4])
    c.vline(7, 32, 40, blue[4])
    c.vline(37, 32, 40, blue[1])
    # Subtle ribbed steel panel lines on blue lower wall
    for ry in (35, 38):
        c.hline(8, 27, ry, blue[2])

    # Sliding Ticket / Attendant Window (x=9..26, y=17..29)
    c.box(9, 17, 26, 29, kuro[1], glass[1])
    # Left sliding pane (open/attendant side with warm interior light & terminal)
    c.rect(10, 18, 17, 28, glass[2])
    c.rect(11, 21, 16, 28, cream[3])  # warm lit interior counter/wall
    c.rect(12, 23, 15, 26, kuro[2])  # attendant POS monitor back
    c.set(13, 24, teal[5])
    # Center sliding window mullion
    c.vline(18, 18, 28, steel[4])
    # Right tinted glass pane with crisp diagonal reflection
    c.rect(19, 18, 25, 28, glass[1])
    for i in range(5):
        c.set(20 + i, 25 - i, glass[5])
        c.set(20 + i, 26 - i, glass[4])

    # Stainless Ticket Pass-Through Shelf below window (x=8..27, y=29..30)
    c.rect(8, 29, 27, 30, steel[5])
    c.hline(8, 27, 30, steel[2])
    c.set(8, 29, steel[3])
    c.set(27, 29, kuro[0])

    # Right Booth Access Door (x=29..36, y=17..40)
    c.box(29, 17, 36, 40, navy[1], cw[3])
    c.rect(30, 31, 35, 39, blue[2])
    # Small door porthole window
    c.box(31, 19, 34, 25, steel[2], glass[2])
    c.set(32, 21, glass[5])
    # Door handle
    c.rect(30, 28, 30, 29, steel[5])

    # Side-mounted Vertical Traffic Signal Light on right bracket (x=39..44, y=19..30)
    c.hline(38, 40, 21, steel[2])
    c.hline(38, 40, 28, steel[2])
    c.box(40, 19, 44, 30, kuro[0], kuro[1])
    # Top Red Light (dim standby)
    c.rect(41, 21, 43, 23, red[1])
    c.set(42, 22, red[2])
    # Bottom Green Light (bright active GO!)
    c.rect(41, 26, 43, 28, green[4])
    c.set(42, 27, green[5])

    # ------------------------------------------------------------------
    # Class A 3/4 Roof Canopy (x=5..39, y=3..14) — 7px flat top deck!
    # ------------------------------------------------------------------
    # 7px flat top deck (y=3..9)
    c.box(5, 3, 39, 10, navy[0], cw[4])
    c.rect(6, 4, 38, 9, cw[4])
    c.hline(6, 38, 4, wh[6])
    c.vline(6, 4, 9, wh[6])
    c.vline(38, 4, 9, cw[2])
    # Rooftop mini HVAC unit on 3/4 roof deck (x=13..23, y=4..8)
    c.box(13, 4, 23, 8, steel[1], steel[4])
    c.hline(14, 22, 5, cw[5])  # HVAC top plane
    c.hline(14, 22, 7, steel[2])  # HVAC front grille
    c.set(16, 7, kuro[1])
    c.set(19, 7, kuro[1])

    # Crisp 1px front roof overhang edge (y=10)
    c.hline(5, 39, 10, wh[6])
    c.set(5, 10, navy[0])
    c.set(39, 10, navy[0])

    # 3px Hi-Pass Blue Canopy Fascia (y=11..13) + 1px bottom outline (y=14)
    c.rect(5, 11, 39, 13, blue[3])
    c.hline(6, 38, 11, blue[4])
    c.vline(5, 11, 14, navy[0])
    c.vline(39, 11, 14, navy[0])
    c.hline(5, 39, 14, navy[0])
    # Left white/cyan "Hi-pass" emblem stripe on fascia
    c.hline(8, 18, 12, wh[6])
    c.hline(8, 14, 13, teal[5])

    # Glowing Green Lane Arrow Matrix Box mounted on front fascia (x=27..35, y=9..15)
    c.box(27, 9, 35, 15, kuro[0], kuro[0])
    # Bright green downward arrow ↓
    c.vline(31, 10, 14, green[5])
    c.set(29, 12, green[4])
    c.set(30, 13, green[5])
    c.set(32, 13, green[5])
    c.set(33, 12, green[4])

    return c.im


# ---------------------------------------------------------------------------
# 6. mo2k-c12-bike-share-dock (4x2 = 64x32, Class C)
# Urban shared-bike docking station holding 3 crisp mint-green public rental
# bicycles beside a solar QR terminal
# ---------------------------------------------------------------------------
def gen_bike_share_dock() -> Image.Image:
    c = Canvas(4, 2)  # 64x32
    kuro = R["kuro"]
    steel = R["steel"]
    teal = R["teal"]
    green = R["green"]
    navy = R["navy"]
    blue = R["blue"]
    glass = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    orange = R["orange"]
    yellow = R["yellow"]
    asph = R["asphalt"]

    # Ground contact shadows under kiosk, dock rail & 3 bicycle rear wheels
    c.rect(4, 27, 16, 29, asph[1])
    c.rect(6, 28, 16, 29, asph[0])
    c.rect(16, 21, 60, 23, asph[1])
    for bx in (20, 34, 48):
        c.rect(bx + 1, 26, bx + 11, 29, asph[1])
        c.rect(bx + 4, 27, bx + 11, 29, asph[0])

    # ------------------------------------------------------------------
    # Left: Solar QR Rental Terminal Kiosk (x=4..14, y=3..28)
    # ------------------------------------------------------------------
    # Angled dark-blue solar panel cap (y=3..7)
    c.box(3, 3, 15, 7, navy[0], navy[2])
    c.hline(4, 14, 4, glass[4])
    c.hline(4, 14, 5, blue[2])
    c.hline(4, 14, 6, navy[1])
    # Solar cell grid dividers
    for sx in (7, 11):
        c.vline(sx, 4, 6, glass[3])
    # Kiosk body (x=4..14, y=8..27) — white & Seoul Ddareungi mint-green
    c.box(4, 8, 14, 27, kuro[0], cw[4])
    c.vline(5, 9, 26, wh[6])
    c.vline(13, 9, 26, cw[2])
    # Mint-green header band (y=8..10)
    c.rect(5, 8, 13, 10, teal[3])
    c.hline(5, 13, 9, teal[4])
    c.set(7, 9, wh[6])
    c.set(11, 9, green[4])
    # Touchscreen & QR Scanner (x=6..12, y=12..18)
    c.box(6, 12, 12, 18, kuro[1], glass[2])
    c.rect(7, 13, 11, 15, glass[5])
    c.set(8, 14, wh[6])
    # QR pad & green NFC card reader below screen
    c.rect(6, 20, 8, 21, kuro[1])
    c.rect(10, 20, 12, 21, green[4])
    # Kiosk base skirt
    c.rect(5, 25, 13, 26, steel[3])

    # ------------------------------------------------------------------
    # Rear Steel Docking Rail & 3 Smart Wheel Lock Posts (x=16..59)
    # ------------------------------------------------------------------
    # Low steel dock beam at rear (y=20..22)
    c.box(15, 20, 60, 22, kuro[0], steel[3])
    c.hline(16, 59, 20, steel[5])

    # 3 Mint-Green Public Rental Bicycles (따릉이) in crisp 3/4 depth!
    # Airy rounded tires (transparent center + bright spoke hub) so wheels never look boxy!
    bike_origins = [18, 32, 46]
    for bx in bike_origins:
        # Smart dock lock post holding front wheel (bx+1..bx+4, y=14..21)
        c.box(bx + 1, 14, bx + 4, 21, kuro[0], steel[3])
        c.hline(bx + 2, bx + 3, 14, steel[5])
        c.set(bx + 2, 15, green[5])  # glowing green available LED!
        c.set(bx + 3, 15, green[4])

        # Rounded front wheel slotted into dock (bx+2..bx+6, y=16..23)
        c.hline(bx + 3, bx + 5, 16, kuro[1])
        c.hline(bx + 3, bx + 5, 23, kuro[0])
        c.vline(bx + 2, 17, 22, kuro[1])
        c.vline(bx + 6, 17, 22, kuro[0])
        c.set(bx + 4, 19, steel[5])  # front axle hub
        c.set(bx + 4, 18, steel[3])  # spoke hint
        c.set(bx + 4, 21, steel[3])

        # Front wire/mint basket ahead of handlebars (bx..bx+4, y=10..13)
        c.box(bx, 10, bx + 4, 13, steel[1], steel[4])
        c.hline(bx + 1, bx + 3, 11, teal[4])
        c.set(bx + 1, 12, cw[5])

        # Chrome handlebars & dark grips (bx..bx+6, y=7..9)
        c.hline(bx, bx + 1, 7, kuro[0])  # left grip
        c.hline(bx + 5, bx + 6, 8, kuro[0])  # right grip (3/4 offset!)
        c.hline(bx + 2, bx + 4, 8, steel[5])  # handlebar stem
        c.vline(bx + 3, 9, 14, steel[5])  # head tube

        # Crisp Mint-Green & White Step-Through Frame (Ddareungi signature!)
        c.vline(bx + 3, 14, 18, teal[5])  # front fork
        c.set(bx + 4, 14, wh[6])  # white head-tube badge
        c.set(bx + 4, 15, teal[5])
        c.set(bx + 5, 16, teal[4])
        c.set(bx + 5, 17, teal[4])
        c.set(bx + 6, 18, teal[5])
        c.set(bx + 6, 19, wh[6])  # white down-tube stripe
        c.set(bx + 7, 20, teal[4])
        c.rect(bx + 7, 21, bx + 8, 22, steel[2])  # crankset / chainring

        # Ergonomic dark saddle & silver seatpost (bx+7..bx+10, y=11..20)
        c.hline(bx + 7, bx + 10, 11, kuro[2])
        c.hline(bx + 7, bx + 10, 12, kuro[0])
        c.set(bx + 8, 11, kuro[3])
        c.vline(bx + 8, 13, 16, steel[5])  # silver seatpost
        c.vline(bx + 7, 16, 20, teal[4])  # mint seat tube

        # Airy Rounded Rear Wheel in 3/4 foreground (bx+7..bx+13, y=18..27)
        # Mint-and-white curved rear mudguard fender over top-left of rear wheel
        c.hline(bx + 8, bx + 11, 17, teal[5])
        c.set(bx + 7, 18, wh[6])
        c.set(bx + 12, 18, teal[4])
        c.set(bx + 13, 19, orange[4])  # rear safety reflector
        # Rounded oval dark tire outline (transparent spokes inside!)
        c.hline(bx + 9, bx + 11, 18, kuro[1])
        c.hline(bx + 9, bx + 11, 27, kuro[0])
        c.vline(bx + 7, 20, 25, kuro[1])
        c.vline(bx + 13, 20, 25, kuro[0])
        for cx_c, cy_c in ((bx + 8, 19), (bx + 12, 19), (bx + 8, 26), (bx + 12, 26)):
            c.set(cx_c, cy_c, kuro[0])
        # Delicate silver wheel hub & airy spokes (leaving interior pixels transparent!)
        c.set(bx + 10, 22, steel[6])
        c.set(bx + 10, 23, steel[4])
        c.set(bx + 10, 20, steel[3])
        c.set(bx + 10, 25, steel[3])
        c.set(bx + 12, 22, steel[3])
        # Mint chainstay connecting crankset to rear wheel hub
        c.hline(bx + 8, bx + 10, 22, teal[4])

    return c.im


# ---------------------------------------------------------------------------
# 7. mo2k-c12-scooter-dock-ev (3x2 = 48x32, Class C)
# Neat sidewalk electric-scooter charging bay holding 3 colorful upright shared
# e-scooters with glowing green LEDs
# ---------------------------------------------------------------------------
def gen_scooter_dock_ev() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    kuro = R["kuro"]
    steel = R["steel"]
    teal = R["teal"]
    yellow = R["yellow"]
    orange = R["orange"]
    green = R["green"]
    red = R["red"]
    cw = R["coolwhite"]
    asph = R["asphalt"]

    # Ground contact shadow under rear charging curb & 3 e-scooter decks
    c.rect(4, 19, 44, 22, asph[1])
    for sx in (7, 19, 31):
        c.rect(sx + 1, 22, sx + 11, 29, asph[1])
        c.rect(sx + 4, 25, sx + 12, 29, asph[0])

    # Painted Yellow EV Parking Bay Floor Corner Brackets
    for cx0, cx1 in ((3, 6), (41, 44)):
        c.hline(cx0, cx1, 29, yellow[4])
    c.vline(3, 26, 29, yellow[4])
    c.vline(44, 26, 29, yellow[4])

    # Rear Inductive EV Charging Dock Curb Bar (x=4..43, y=16..20, behind scooter stems!)
    c.box(4, 16, 43, 20, kuro[0], steel[3])
    c.hline(5, 42, 17, steel[5])
    c.hline(5, 42, 18, steel[4])
    c.hline(5, 42, 19, kuro[2])

    # 3 Colorful Upright Shared E-Scooters (1: Mint/Teal, 2: Sunny Yellow, 3: Coral Orange)
    configs = [
        (7, teal[5], teal[4], teal[2]),
        (19, yellow[5], yellow[4], yellow[2]),
        (31, orange[5], orange[4], orange[2]),
    ]

    for sx, c_hi, c_mid, c_sh in configs:
        # Individual Dock Charging Port Bollard behind front wheel (sx..sx+5, y=12..19)
        c.box(sx, 12, sx + 5, 19, kuro[0], kuro[2])
        c.hline(sx + 1, sx + 4, 13, steel[4])
        # Bright glowing green charge indicator LED strip!
        c.hline(sx + 1, sx + 2, 14, green[5])
        c.set(sx + 3, 14, green[4])

        # Rounded front wheel locked into dock chock (sx+1..sx+4, y=18..23)
        c.rect(sx + 2, 18, sx + 3, 23, kuro[0])
        c.vline(sx + 1, 19, 22, kuro[1])
        c.vline(sx + 4, 19, 22, kuro[0])
        c.set(sx + 2, 20, steel[5])  # front wheel rim
        c.set(sx + 3, 21, steel[3])

        # T-Bar Handlebars at top (sx-1..sx+6, y=4..6)
        c.hline(sx - 1, sx, 5, kuro[0])  # left grip
        c.hline(sx + 5, sx + 6, 5, kuro[0])  # right grip
        c.hline(sx + 1, sx + 4, 5, steel[5])  # handlebar bar
        # Center digital display + glowing green ready dot + white LED headlight
        c.rect(sx + 2, 4, sx + 3, 5, kuro[1])
        c.set(sx + 2, 4, green[5])
        c.set(sx + 3, 6, cw[5])

        # Continuous Colored Steering Column & Battery Stem all the way to front fork! (y=7..20)
        for y in range(7, 20):
            c.set(sx + 2, y, c_hi if y < 14 else c_mid)
            c.set(sx + 3, y, c_sh)
        # Black clamp & stem battery pack housing on column (y=10..15)
        c.vline(sx + 4, 10, 15, kuro[0])
        c.set(sx + 2, 17, steel[5])  # folding latch collar

        # Diagonal Neck Gusset connecting stem cleanly into footboard deck (y=19..22)
        c.set(sx + 3, 20, c_hi)
        c.set(sx + 4, 21, c_hi)
        c.set(sx + 4, 22, c_mid)

        # Solid 3/4 Footboard Deck stepping cleanly down-right to rear wheel (sx+3..sx+9, y=21..26)
        c.hline(sx + 4, sx + 7, 22, kuro[2])  # grip-tape deck top
        c.hline(sx + 5, sx + 8, 23, kuro[1])  # grip-tape deck top
        c.hline(sx + 4, sx + 7, 23, c_hi)     # lit colored deck side rail
        c.hline(sx + 5, sx + 8, 24, c_mid)    # colored deck side rail
        c.hline(sx + 4, sx + 8, 25, kuro[0])  # under-deck shadow outline
        # Glowing green battery LED dot on deck side + silver kickstand
        c.set(sx + 6, 24, green[5])
        c.set(sx + 5, 26, steel[4])
        c.set(sx + 4, 27, steel[2])

        # Rear Fender, Red Brake Tail-Light & Rounded Rear Wheel in foreground (sx+8..sx+11, y=22..28)
        c.hline(sx + 8, sx + 10, 22, c_hi)  # colored rear mudguard
        c.set(sx + 11, 23, red[4])  # glowing red brake tail-light
        c.rect(sx + 9, 23, sx + 10, 28, kuro[0])
        c.vline(sx + 8, 24, 27, kuro[1])
        c.vline(sx + 11, 24, 27, kuro[0])
        c.set(sx + 9, 25, steel[5])  # rear wheel hub
        c.set(sx + 10, 26, steel[3])

    return c.im


# ---------------------------------------------------------------------------
# 8. mo2k-c12-bus-heated-bench (3x2 = 48x32, Class A)
# Modern Korean winter heated smart bus-stop stone-and-wood bench with glowing
# warm-orange seat-heater indicator
# ---------------------------------------------------------------------------
def gen_bus_heated_bench() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    kuro = R["kuro"]
    steel = R["steel"]
    conc = R["concrete"]
    stone = R["stone"]
    cedar = R["cedar"]
    wood = R["wood"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    cw = R["coolwhite"]
    asph = R["asphalt"]

    # Ground contact shadow (shifted down-right, leaving airy clearance under bench apron)
    c.rect(5, 27, 45, 29, asph[1])
    c.rect(7, 28, 45, 29, asph[0])

    # Strictly vertical Class A Bench Footprint (x=4..43, y=9..27) — NO trapezoid!
    # Left & Right Sculpted Light-Granite Stone End Blocks (x=4..8 and x=39..43, y=9..27)
    for gx0 in (4, 39):
        # 7px 3/4 stone top plane (y=9..15)
        c.box(gx0, 9, gx0 + 4, 16, stone[0], conc[4])
        c.rect(gx0 + 1, 10, gx0 + 3, 15, conc[5])
        c.hline(gx0 + 1, gx0 + 3, 10, conc[6])
        c.set(gx0 + 2, 13, conc[4])  # subtle granite speckle
        # 1px crisp front bevel (y=16) + 1px shadow seam (y=17)
        c.hline(gx0 + 1, gx0 + 3, 16, conc[6])
        c.hline(gx0 + 1, gx0 + 3, 17, conc[2])
        # Front vertical stone pedestal face (y=18..27)
        c.box(gx0, 17, gx0 + 4, 27, stone[0], conc[3])
        c.vline(gx0 + 1, 18, 26, conc[5])
        c.vline(gx0 + 2, 18, 26, conc[4])
        c.vline(gx0 + 3, 18, 26, conc[2])
        c.hline(gx0 + 1, gx0 + 3, 26, conc[1])

    # Center recessed granite support leg (x=22..25, y=24..27)
    c.box(22, 24, 25, 27, stone[0], conc[2])
    c.vline(23, 25, 26, conc[4])

    # ------------------------------------------------------------------
    # Class A 7px Deep 3/4 Heated Wood-and-Carbon Seat Top Deck (x=9..38, y=10..16)
    # ------------------------------------------------------------------
    c.hline(9, 38, 9, wood[0])  # back edge
    c.rect(9, 10, 38, 16, cedar[4])
    c.hline(9, 38, 10, cedar[6])  # top-left lit wood slat
    c.hline(9, 38, 16, cedar[5])  # wood slat before front edge

    # Two Dark Tempered Carbon-Glass Heated Seat Zones (x=11..22 and x=25..36, y=11..15)
    for hx0, hx1 in ((11, 22), (25, 36)):
        c.box(hx0, 11, hx1, 15, kuro[0], kuro[2])
        c.hline(hx0 + 1, hx1 - 1, 12, kuro[3])
        # Glowing warm-orange heated seat wave icons + active power ring
        for wx in (hx0 + 2, hx0 + 5, hx0 + 8):
            c.set(wx, 13, orange[4])
            c.set(wx + 1, 12, yellow[4])
        c.set(hx1 - 2, 14, orange[5])
        c.set(hx1 - 3, 14, red[4])

    # Crisp 1px Front Seat Edge (y=17) + 1px Eave Shadow (y=18)
    c.hline(9, 38, 17, cedar[6])
    c.hline(9, 38, 18, wood[0])

    # Front Wood & Charcoal Smart Heater Apron Fascia (x=9..38, y=19..24)
    c.rect(9, 19, 38, 23, cedar[3])
    c.hline(9, 38, 19, wood[1])  # under-eave shadow on apron
    c.hline(9, 38, 23, cedar[1])
    c.hline(9, 38, 24, wood[0])

    # Center Glowing Smart Heater Control Panel ("온열의자 38°C", x=18..29, y=19..23)
    c.box(18, 19, 29, 23, kuro[0], kuro[1])
    # Glowing warm-orange temperature display & power LED
    c.rect(19, 20, 24, 22, orange[4])
    c.hline(20, 23, 21, yellow[5])  # glowing "38°" readout
    c.set(26, 21, red[4])  # red/orange active heating LED
    c.set(27, 21, yellow[5])

    return c.im


# ---------------------------------------------------------------------------
# 9. mo2k-c12-tour-shuttle-sgn (2x3 = 32x48, Class C)
# Distinctive crimson-and-cream airport limousine & city-tour bus stop sign
# with timetable display box
# ---------------------------------------------------------------------------
def gen_tour_shuttle_sgn() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    aka = R["aka"]
    red = R["red"]
    cream = R["cream"]
    yellow = R["yellow"]
    blue = R["blue"]
    kuro = R["kuro"]
    steel = R["steel"]
    asph = R["asphalt"]

    # Ground contact shadow under twin posts
    c.rect(6, 43, 27, 46, asph[1])
    c.rect(8, 44, 28, 46, asph[0])

    # Twin Crimson & Brass Support Legs (x=8..10 and x=21..23, y=31..44)
    for lx in (8, 21):
        for y in range(31, 43):
            c.set(lx, y, aka[0])
            c.set(lx + 1, y, red[3])
            c.set(lx + 2, y, aka[2])
            c.set(lx + 3, y, aka[0])
        # Decorative brass collar rings
        c.hline(lx + 1, lx + 2, 32, yellow[4])
        c.hline(lx + 1, lx + 2, 41, yellow[4])
        # Bolted cast-iron base foot (y=43..44)
        c.box(lx - 1, 42, lx + 4, 44, kuro[0], kuro[2])
        c.hline(lx, lx + 3, 42, steel[4])

    # Lower crimson luggage-guard crossbar between legs (x=11..20, y=38..39)
    c.hline(12, 20, 38, red[3])
    c.hline(12, 20, 39, aka[0])

    # ------------------------------------------------------------------
    # Middle Timetable Display Case (x=5..26, y=14..31)
    # ------------------------------------------------------------------
    # Slim 2px crimson weather hood with brass trim (y=14..15)
    c.hline(6, 25, 14, red[4])
    c.hline(5, 26, 15, yellow[4])
    c.set(5, 15, aka[0])
    c.set(26, 15, aka[0])

    # Crimson cabinet frame + warm cream timetable face
    c.box(5, 16, 26, 31, aka[0], red[2])
    c.vline(6, 17, 30, red[3])
    c.vline(25, 17, 30, aka[1])
    c.box(7, 17, 24, 29, aka[2], cream[6])

    # Inside Timetable: Top City-Tour & Airport Route Map Strip (y=18..21)
    c.rect(8, 18, 23, 21, cream[5])
    c.hline(9, 22, 19, blue[3])  # Airport Limousine blue line
    c.hline(9, 20, 20, red[3])  # City Tour crimson loop
    for stop_x in (10, 14, 18, 21):
        c.set(stop_x, 19, yellow[5])
    # Neat Timetable Columns (y=22..28)
    c.hline(8, 23, 22, red[3])  # table header
    for ry in (24, 26, 28):
        c.hline(9, 12, ry, aka[2])
        c.hline(14, 17, ry, steel[2])
        c.hline(19, 22, ry, steel[3])
    c.hline(9, 12, 24, red[3])  # highlighted express departure

    # ------------------------------------------------------------------
    # Top Ornate Crimson-and-Cream Arched Medallion Header (x=6..25, y=2..13)
    # ------------------------------------------------------------------
    # Arched top crown silhouette
    c.hline(10, 21, 2, aka[0])
    c.hline(8, 23, 3, aka[0])
    c.hline(10, 21, 3, red[4])  # 3/4 top edge highlight
    c.hline(8, 23, 4, yellow[4])  # brass arch trim
    c.box(6, 5, 25, 13, aka[0], red[2])
    c.hline(7, 24, 5, red[3])
    c.vline(7, 5, 12, red[3])

    # Swept-Wing Jet Airplane Emblem flying upper-right (unmistakable jet, never a '+' cross!)
    c.hline(12, 20, 7, cream[6])  # sleek jet fuselage
    c.set(21, 7, cream[5])        # nose cone
    # Swept-back main wings (angled backward from x=17 to x=15)
    c.set(17, 6, cream[6])
    c.set(16, 5, cream[6])
    c.set(15, 5, cream[5])
    c.set(17, 8, cream[6])
    c.set(16, 9, cream[6])
    c.set(15, 9, cream[5])
    # Tail fin at rear-left (x=11..12, y=5..6)
    c.set(12, 6, cream[6])
    c.set(11, 5, cream[5])
    c.set(11, 8, cream[5])

    # Cream Ribbon Band with route number blocks (x=7..24, y=10..12)
    c.rect(7, 10, 24, 12, cream[5])
    c.hline(7, 24, 10, cream[6])
    # Crimson route pixels ("6002" / TOUR)
    for rx in (9, 12, 16, 19, 22):
        c.set(rx, 11, red[3])
        c.set(rx + 1 if rx < 22 else rx, 11, aka[1])

    return c.im


# ---------------------------------------------------------------------------
# 10. mo2k-c12-valet-podium-curb (2x3 = 32x48, Class A)
# Outdoor weatherproof charcoal valet-parking key podium under a small umbrella
# with 'VALET' plaque and key rack
# ---------------------------------------------------------------------------
def gen_valet_podium_curb() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    yellow = R["yellow"]
    cream = R["cream"]
    cw = R["coolwhite"]
    wh = R["white"]
    blue = R["blue"]
    red = R["red"]
    orange = R["orange"]
    asph = R["asphalt"]

    # Ground contact shadow (shifted down-right)
    c.rect(4, 43, 29, 46, asph[1])
    c.rect(6, 45, 29, 46, asph[0])

    # ------------------------------------------------------------------
    # Top Compact Luxury Charcoal & Gold Curb Umbrella (x=2..29, y=2..14)
    # Full 3/4 octagonal top canopy visible from above!
    # ------------------------------------------------------------------
    # Top brass finial tip
    c.rect(15, 2, 16, 3, yellow[5])
    # 3/4 Umbrella Canopy Slope (y=3..11)
    canopy_rows = [
        (3, 11, 20),
        (4, 8, 23),
        (5, 6, 25),
        (6, 4, 27),
        (7, 3, 28),
        (8, 2, 29),
        (9, 2, 29),
        (10, 2, 29),
        (11, 2, 29),
    ]
    for y, x0, x1 in canopy_rows:
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 3:
                c.set(x, y, kuro[0])
            else:
                # Left-lit 3/4 umbrella panels (3 rib gore segments!)
                if x < 11:
                    col = kuro[4] if y < 8 else kuro[3]
                elif x < 21:
                    col = kuro[3] if y < 8 else kuro[2]
                else:
                    col = kuro[2] if y < 8 else kuro[1]
                c.set(x, y, col)
    # Umbrella rib seams radiating from center finial
    for i in range(6):
        c.set(14 - i, 4 + i, kuro[4])
        c.set(17 + i, 4 + i, kuro[1])
    c.vline(15, 4, 11, kuro[3])

    # Gold-trimmed front valance skirt (y=12..13) + dark under-canopy shade (y=14)
    c.hline(2, 29, 12, yellow[4])
    c.set(2, 12, kuro[0])
    c.set(29, 12, kuro[0])
    for x in range(2, 30):
        # Subtle scalloped valance edge
        c.set(x, 13, kuro[2] if (x // 4) % 2 == 0 else kuro[1])
        c.set(x, 14, kuro[0])

    # Chrome Umbrella Pole descending into podium center-back (x=15..16, y=14..21)
    for y in range(14, 22):
        c.set(15, y, steel[5])
        c.set(16, y, steel[2])

    # ------------------------------------------------------------------
    # Strictly Vertical Class A Weatherproof Charcoal Valet Podium (x=4..27, y=20..44)
    # ------------------------------------------------------------------
    # Class A 6px Deep 3/4 Countertop Surface (x=4..27, y=20..25)
    c.box(4, 20, 27, 26, kuro[0], kuro[3])
    c.rect(5, 21, 26, 25, kuro[3])
    # Raised stainless guard lip along back & sides of 3/4 podium top
    c.hline(5, 26, 20, steel[4])
    c.vline(5, 21, 25, steel[4])
    c.vline(26, 21, 25, steel[2])
    # Umbrella pole grommet collar on desktop
    c.rect(14, 21, 17, 22, steel[3])
    c.set(15, 21, steel[5])
    # White valet ticket pad/clipboard on left of top deck (x=7..11, y=22..24)
    c.rect(7, 22, 11, 24, wh[5])
    c.hline(8, 10, 22, orange[4])  # ticket stub top
    # Brass service bell / POS terminal on right of top deck (x=20..23, y=22..24)
    c.rect(20, 22, 22, 24, yellow[4])
    c.set(21, 22, yellow[5])

    # Crisp 1px Front Counter Edge (y=26) + 1px Under-Lip Eave Shadow (y=27)
    c.hline(4, 27, 26, steel[5])
    c.set(4, 26, kuro[0])
    c.set(27, 26, kuro[0])
    c.hline(4, 27, 27, kuro[0])

    # Front Vertical Podium Cabinet Body (x=4..27, y=28..44) — strictly vertical!
    c.box(4, 28, 27, 44, kuro[0], kuro[2])
    c.vline(5, 28, 43, kuro[3])  # left lit edge
    c.vline(26, 28, 43, kuro[1])  # right shaded edge

    # Recessed Illuminated Key Hook Rack Window (x=6..25, y=29..34)
    c.box(6, 29, 25, 34, kuro[0], navy[0])
    c.hline(7, 24, 30, yellow[3])  # brass hook rail
    # 5 Hanging Keys with colorful hotel/car key fobs!
    key_specs = [
        (8, red[4]),
        (11, blue[4]),
        (15, orange[4]),
        (19, cw[5]),
        (22, yellow[4]),
    ]
    for kx, fob_c in key_specs:
        c.set(kx, 30, yellow[5])  # brass hook
        c.set(kx, 31, fob_c)  # colored key tag
        c.set(kx, 32, steel[5])  # silver key blade
        c.set(kx, 33, steel[3])

    # Gold-Framed 'VALET' Plaque (x=5..26, y=35..41, with 1px dark padding around glyphs!)
    c.hline(5, 26, 35, yellow[3])
    c.rect(5, 36, 26, 40, kuro[0])
    c.hline(5, 26, 41, yellow[3])
    # Crisp 3x4 pixel letters 'VALET' (x=6..24, y=36..39 -> 19px wide, centered in x=5..25!)
    c.text(6, 36, "VALET", yellow[5], GLYPHS_3X4, gap=1)

    # Heavy Weatherproof Base Trim & Hidden Casters (x=4..27, y=42..44)
    c.hline(5, 26, 42, steel[3])
    c.hline(5, 26, 43, kuro[1])
    c.rect(6, 44, 8, 44, steel[2])
    c.rect(23, 44, 25, 44, steel[2])

    return c.im


ITEMS = [
    ("mo2k-c12-bus-shelter-mod", "5x3", "Class C", gen_bus_shelter_mod),
    ("mo2k-c12-bus-stop-bit", "1x3", "Class B", gen_bus_stop_bit),
    ("mo2k-c12-taxi-stand-sign", "2x3", "Class C", gen_taxi_stand_sign),
    ("mo2k-c12-terminal-gate-b", "3x3", "Class B", gen_terminal_gate_b),
    ("mo2k-c12-highway-toll-bth", "3x3", "Class A", gen_highway_toll_bth),
    ("mo2k-c12-bike-share-dock", "4x2", "Class C", gen_bike_share_dock),
    ("mo2k-c12-scooter-dock-ev", "3x2", "Class C", gen_scooter_dock_ev),
    ("mo2k-c12-bus-heated-bench", "3x2", "Class A", gen_bus_heated_bench),
    ("mo2k-c12-tour-shuttle-sgn", "2x3", "Class C", gen_tour_shuttle_sgn),
    ("mo2k-c12-valet-podium-curb", "2x3", "Class A", gen_valet_podium_curb),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 368
    cell_h = 284
    pad = 20
    header_h = 48
    board_w = pad * 2 + cols * cell_w
    board_h = header_h + pad + rows * cell_h + pad

    board = Image.new("RGBA", (board_w, board_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c12_b04 (Bus/Terminal/Taxi 10 Sprites) | 4x Nearest QA Sheet | Palette: fable-city.json",
        fill=(235, 238, 245, 255),
        font=font,
    )

    for idx, (item_id, dims, fclass, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + row * cell_h

        # Card background
        draw.rectangle(
            [cx + 6, cy + 6, cx + cell_w - 6, cy + cell_h - 6],
            fill=(36, 38, 52, 255),
            outline=(68, 72, 96, 255),
            width=1,
        )

        # Checkerboard + 16px tile grid stage for the 4x sprite (positioned below header strip)
        sw, sh = im.width * scale, im.height * scale
        sx = cx + (cell_w - sw) // 2
        sy = cy + 60 + (cell_h - 98 - sh) // 2

        for ty in range(0, sh, 8):
            for tx in range(0, sw, 8):
                chk = (48, 52, 68, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (42, 45, 60, 255)
                draw.rectangle([sx + tx, sy + ty, sx + min(tx + 7, sw - 1), sy + min(ty + 7, sh - 1)], fill=chk)

        # Tile boundary grid (every 16px * 4 = 64px)
        for gx in range(0, sw + 1, 16 * scale):
            draw.line([sx + gx, sy, sx + gx, sy + sh], fill=(78, 84, 110, 255), width=1)
        for gy in range(0, sh + 1, 16 * scale):
            draw.line([sx, sy + gy, sx + sw, sy + gy], fill=(78, 84, 110, 255), width=1)

        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        board.alpha_composite(up, (sx, sy))

        # 1x thumbnail in top-right header strip (never overlaps 4x stage!)
        thumb_y = cy + 10 + max(0, (48 - im.height) // 2)
        board.alpha_composite(im, (cx + cell_w - im.width - 14, thumb_y))

        short_id = item_id.replace("mo2k-c12-", "")
        draw.text((cx + 14, cy + 12), f"{idx + 1}. {short_id}", fill=(240, 242, 248, 255), font=font)
        badge_color = (
            (120, 220, 150, 255)
            if fclass == "Class A"
            else (120, 190, 245, 255)
            if fclass == "Class B"
            else (245, 195, 115, 255)
        )
        draw.text(
            (cx + 14, cy + cell_h - 28),
            f"{dims} ({im.width}x{im.height}px)  |  {fclass}",
            fill=badge_color,
            font=font,
        )

    board.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for item_id, dims, fclass, fn in ITEMS:
        im = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        rendered.append((item_id, dims, fclass, im))
        print(f"Wrote {out_path.name} ({im.width}x{im.height})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
