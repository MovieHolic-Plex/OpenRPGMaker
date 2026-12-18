#!/usr/bin/env python3
"""OGv2 Modern Campus & Modern City (Round 12->13 Batch B):
6 Rooftop Rain Props + Korean 24h Convenience Store & Seoul Neon Street Props.

Pure 1-Pass Carbon Medium procedural pixel-art generator locked strictly to
`harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, black=0, ZERO text/numerals):
  1. mc-roof-puddle-drain.png     (32x32, 2x2t) - Walkable flat rooftop rainwater puddle & cast-iron storm drain
  2. mc-roof-bench-weathered.png  (32x16, 2x1t) - Weathered wooden-slat & galvanized-steel rooftop bench (3/4)
  3. mc-roof-bulkhead-light.png   (16x32, 1x2t) - Galvanized conduit pole w/ wire-caged glowing bulkhead floodlight
  4. mc-cvs-microwave-station.png (32x32, 2x2t) - Korean 24h CVS microwave, hot-water urn & cup-ramen bar counter
  5. mc-cvs-promo-stand.png       (16x32, 1x2t) - Korean CVS A-frame sidewalk promo stand w/ drink/snack graphic icons
  6. mc-kr-neon-sign-vertical.png (16x48, 1x3t) - Seoul alley vertical glowing neon signboard w/ geometric bar-glyphs

Also renders `tiledata/modern-campus/rooftop-ogv2/sheet_b2_4x.png` for visual QA.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2" / "sheet_b2_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1
    ) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


# ---------------------------------------------------------------------------
# 1. mc-roof-puddle-drain.png (32x32 = 2x2t)
# Walkable flat rooftop rainwater puddle reflecting overcast twilight sky
# beside a recessed cast-iron rooftop storm drain grate.
# ---------------------------------------------------------------------------
def build_roof_puddle_drain() -> Canvas:
    cv = Canvas(32, 32)
    conc = R["concrete"]
    pave = R["pavement"]
    steel = R["steel"]
    kuro = R["kuro"]
    tile = R["tile"]
    glass = R["glass"]
    blue = R["blue"]
    cw = R["coolwhite"]

    # --- Organic rainwater puddle silhouette (scanline spans: y -> list of (x0, x1)) ---
    # Multi-lobed natural puddle pooling across lower-left/center and draining
    # northeast into the recessed storm drain grate at (19..29, 4..13).
    puddle_spans: dict[int, list[tuple[int, int]]] = {
        8: [(8, 12)],
        9: [(6, 14), (17, 20)],
        10: [(5, 21)],
        11: [(4, 21)],
        12: [(4, 21)],
        13: [(5, 22)],
        14: [(4, 24)],
        15: [(3, 25)],
        16: [(2, 24)],
        17: [(2, 23)],
        18: [(2, 22)],
        19: [(3, 23)],
        20: [(3, 24)],
        21: [(3, 25)],
        22: [(4, 25)],
        23: [(4, 24)],
        24: [(5, 23)],
        25: [(6, 21)],
        26: [(7, 19)],
        27: [(9, 17)],
        28: [(11, 15)],
    }

    in_puddle: set[tuple[int, int]] = set()
    for y, spans in puddle_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                in_puddle.add((x, y))

    # Fill base glassy water & wet concrete meniscus edge (calm broad sky planes, zero noisy stripes)
    for (x, y) in in_puddle:
        is_edge = any(
            (x + dx, y + dy) not in in_puddle
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_inner_rim = not is_edge and any(
            (x + dx, y + dy) not in in_puddle
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2))
        )
        if is_edge:
            # Top/left wet concrete meniscus shadow vs bottom/right shallow rim
            if (x, y - 1) not in in_puddle or (x - 1, y) not in in_puddle:
                cv.p(x, y, tile[1])
            else:
                cv.p(x, y, tile[2])
        elif is_inner_rim:
            cv.p(x, y, glass[2] if y < 14 else tile[3])
        else:
            # Smooth calm twilight sky reflection base
            if y <= 13:
                cv.p(x, y, glass[3])
            elif y <= 21:
                cv.p(x, y, blue[3])
            else:
                cv.p(x, y, tile[3])

    # Sculpted overcast twilight sky & cloud reflection patches (serene contiguous 3-10px bands)
    # Upper lobe reflection
    cv.hline(7, 13, 10, blue[4])
    cv.hline(7, 14, 11, glass[5])
    cv.hline(9, 12, 11, glass[6])
    cv.hline(8, 15, 12, blue[4])

    # Broad central twilight cloud band + building parapet reflection
    cv.hline(6, 18, 15, glass[4])
    cv.hline(5, 20, 16, blue[4])
    cv.hline(6, 21, 17, glass[5])
    cv.hline(9, 18, 17, blue[5])
    cv.hline(7, 20, 18, glass[5])
    cv.hline(10, 17, 18, glass[6])
    cv.hline(12, 15, 18, cw[5])
    cv.hline(8, 19, 19, blue[4])
    cv.hline(11, 16, 19, glass[5])
    cv.hline(7, 21, 20, glass[4])

    # Subtle raindrop concentric ripple ring centered at (11, 23)
    cv.hline(9, 13, 22, glass[5])
    cv.hline(9, 13, 24, blue[4])
    cv.p(8, 23, glass[5])
    cv.p(14, 23, glass[5])
    cv.hline(10, 12, 23, glass[2])
    cv.p(11, 23, glass[6])

    # Gentle secondary sky glint on right lobe
    cv.hline(17, 22, 21, blue[4])
    cv.hline(18, 21, 22, glass[5])

    # Tiny satellite wet droplets on concrete outside main puddle
    # Droplet 1 (top-left)
    cv.p(3, 12, tile[2])
    cv.p(4, 12, tile[1])
    cv.p(3, 13, glass[5])
    # Droplet 2 (bottom-right)
    cv.rect(26, 23, 27, 24, tile[2])
    cv.p(26, 23, tile[1])
    cv.p(27, 24, glass[5])
    # Droplet 3 (lower-left)
    cv.p(4, 26, tile[2])
    cv.p(5, 26, glass[4])

    # --- Recessed Cast-Iron Rooftop Storm Drain Grate (x=19..29, y=4..13) ---
    # Recessed concrete catch-basin curb bevel (shadow on north/west drop wall, lit south/east lip)
    cv.rect(19, 4, 29, 13, conc[2])
    cv.hline(19, 28, 4, conc[0])    # recessed north concrete drop-edge
    cv.vline(19, 4, 12, conc[0])    # recessed west concrete drop-edge
    cv.hline(20, 29, 13, conc[4])   # sunlit south catch lip
    cv.vline(29, 5, 13, conc[3])    # east catch lip
    cv.p(29, 4, conc[1])
    cv.p(19, 13, pave[2])

    # Outer cast-iron grate frame (x=20..28, y=5..12)
    cv.rect(20, 5, 28, 12, steel[1])
    cv.hline(20, 28, 5, steel[2])
    cv.vline(20, 5, 12, steel[2])
    cv.hline(20, 28, 12, steel[0])
    cv.vline(28, 5, 12, steel[0])
    # Corner mounting bolts on cast-iron frame
    for bx, by in ((20, 5), (28, 5), (20, 12), (28, 12)):
        cv.p(bx, by, steel[3])

    # Deep storm-drain pit interior (x=21..27, y=6..11)
    cv.rect(21, 6, 27, 11, kuro[0])

    # Cast-iron grate bars (3 vertical ribs x=22, 24, 26 + 1 central horizontal cross-rib y=8..9)
    cv.hline(21, 27, 8, steel[1])
    for gx in (22, 24, 26):
        cv.vline(gx, 6, 11, steel[2])
        cv.p(gx, 6, steel[4])   # sunlit north bar tip
        cv.p(gx, 8, steel[3])   # cross-rib intersection

    # Wet rainwater trickling from puddle neck (x=18..20, y=9..12) directly into storm grate!
    cv.p(19, 9, tile[2])
    cv.p(19, 10, glass[4])
    cv.p(19, 11, glass[5])
    cv.p(20, 10, glass[4])
    cv.p(20, 11, glass[5])
    cv.p(21, 10, glass[2])      # water falling into first slot
    cv.p(22, 10, glass[5])      # wet sheen on first iron bar
    cv.p(24, 9, glass[4])       # wet sheen dot on middle bar

    return cv


# ---------------------------------------------------------------------------
# 2. mc-roof-bench-weathered.png (32x16 = 2x1t)
# Classic weathered wooden-slat & tubular galvanized-steel school rooftop bench
# seen from 3/4 top-down (sunlit top plank slats, front backrest edge, cast shadow).
# ---------------------------------------------------------------------------
def build_roof_bench_weathered() -> Canvas:
    cv = Canvas(32, 16)
    steel = R["steel"]
    cw = R["coolwhite"]
    cedar = R["cedar"]
    wood = R["wood"]
    stone = R["stone"]
    straw = R["straw"]
    pave = R["pavement"]
    asph = R["asphalt"]
    kuro = R["kuro"]

    # --- Grounded contact shadow pads around the 3 tubular legs (opaque binary alpha) ---
    # Left leg foot shadow, center support shadow, right leg foot shadow + rear bar shadow
    cv.rect(2, 14, 6, 15, pave[0])
    cv.p(6, 13, asph[1])
    cv.rect(14, 14, 18, 15, pave[0])
    cv.rect(26, 14, 30, 15, pave[0])
    cv.p(30, 13, asph[1])

    # --- Rear vertical steel backrest straps (x=6, x=15..16, x=25) ---
    for sx in (6, 25):
        cv.vline(sx, 1, 12, steel[1])
    cv.rect(15, 7, 16, 14, steel[1])
    cv.vline(15, 8, 13, steel[3])
    cv.p(15, 14, kuro[1])
    cv.p(16, 14, kuro[0])

    # --- Backrest Weathered Timber Slats (2 slats: y=1..3 and y=4..6, x=4..27) ---
    # Slat 1 (upper backrest: y=1..3) with long contiguous weathered plank fibers
    cv.hline(4, 27, 1, cedar[5])       # sunlit top plank thickness
    cv.hline(4, 27, 2, cedar[4])       # upper front face
    cv.hline(4, 27, 3, wood[2])        # lower bevel shadow of slat 1
    cv.hline(7, 11, 1, straw[4])       # sun-bleached fiber streak
    cv.hline(17, 22, 1, stone[5])      # silvered driftwood patch
    cv.hline(8, 12, 2, stone[4])
    cv.hline(18, 23, 2, cedar[3])
    cv.p(13, 2, wood[2])               # subtle wood grain knot

    # Slat 2 (lower backrest: y=4..6)
    cv.hline(4, 27, 4, cedar[4])
    cv.hline(4, 27, 5, cedar[3])
    cv.hline(4, 27, 6, wood[1])
    cv.hline(5, 9, 4, stone[4])
    cv.hline(16, 20, 4, straw[3])
    cv.hline(10, 14, 5, stone[3])
    cv.hline(20, 24, 5, stone[3])
    cv.p(21, 5, wood[2])

    # Galvanized carriage bolt heads on backrest slats (x=6, x=25)
    for bx in (6, 25):
        cv.p(bx, 2, steel[5])
        cv.p(bx, 5, steel[5])

    # Deep 3/4 seat-to-backrest crease (y=7)
    cv.hline(4, 27, 7, wood[0])
    cv.p(6, 7, steel[2])
    cv.p(15, 7, steel[2])
    cv.p(25, 7, steel[2])

    # --- 3/4 Seat Weathered Plank Slats (2 wide planks: y=8..9 and y=10..12, x=3..28) ---
    # Rear seat plank (y=8..9)
    cv.hline(3, 28, 8, cedar[5])
    cv.hline(3, 28, 9, wood[2])        # clean plank separation groove
    cv.hline(7, 12, 8, straw[4])
    cv.hline(17, 23, 8, stone[5])
    cv.hline(4, 6, 9, cedar[3])
    cv.hline(14, 16, 9, cedar[3])
    cv.hline(24, 27, 9, cedar[3])

    # Front seat plank (y=10..12: sunlit top y=10..11 + 1px front plank edge y=12)
    cv.hline(3, 28, 10, cedar[5])
    cv.hline(3, 28, 11, cedar[4])
    cv.hline(3, 28, 12, wood[1])       # crisp front apron thickness shadow
    cv.hline(4, 9, 10, straw[4])
    cv.hline(13, 18, 10, stone[5])
    cv.hline(22, 26, 10, straw[4])
    cv.hline(7, 11, 11, stone[4])
    cv.hline(18, 23, 11, cedar[3])
    cv.hline(11, 12, 11, wood[2])      # weathered horizontal grain check

    # Seat carriage bolts (x=6, 15, 25)
    for bx in (6, 15, 25):
        cv.p(bx, 8, steel[5])
        cv.p(bx, 10, steel[5])

    # Plank end-grain outlines before tubular steel armrests
    cv.vline(3, 1, 12, wood[1])
    cv.vline(28, 1, 12, wood[0])

    # --- Tubular Galvanized-Steel Armrest Loops & Legs (Left x=1..3, Right x=28..30) ---
    # Left tubular steel loop (x=1..3, y=2..14)
    cv.vline(2, 1, 14, steel[4])
    cv.vline(1, 3, 13, steel[2])
    cv.vline(3, 2, 14, steel[1])
    cv.p(2, 1, cw[4])       # top bend specular
    cv.p(3, 1, steel[3])
    cv.p(1, 3, steel[4])    # front armrest elbow highlight
    cv.p(2, 6, cw[4])       # front armrest top tube highlight
    cv.p(3, 6, steel[4])
    cv.p(2, 7, steel[3])
    cv.rect(1, 14, 3, 14, kuro[1])  # rubber foot pad
    cv.p(1, 13, steel[1])

    # Right tubular steel loop (x=28..30, y=2..14)
    cv.vline(29, 1, 14, steel[4])
    cv.vline(28, 2, 14, steel[2])
    cv.vline(30, 3, 13, steel[0])
    cv.p(29, 1, cw[4])      # top bend specular
    cv.p(28, 1, steel[3])
    cv.p(28, 6, cw[4])      # front armrest top tube highlight
    cv.p(29, 6, steel[4])
    cv.p(29, 7, steel[3])
    cv.rect(28, 14, 30, 14, kuro[0])  # rubber foot pad

    return cv


# ---------------------------------------------------------------------------
# 3. mc-roof-bulkhead-light.png (16x32 = 1x2t)
# Industrial galvanized steel conduit pole with wire-caged waterproof rooftop
# bulkhead floodlight glowing cool-warm white/amber.
# ---------------------------------------------------------------------------
def build_roof_bulkhead_light() -> Canvas:
    cv = Canvas(16, 32)
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    yellow = R["yellow"]
    orange = R["orange"]
    green = R["green"]
    kuro = R["kuro"]
    pave = R["pavement"]
    asph = R["asphalt"]

    # --- Grounded bottom-right contact shadow (x=5..14, y=27..30) ---
    cv.rect(6, 28, 13, 30, pave[0])
    cv.hline(7, 14, 29, pave[0])
    cv.p(14, 28, asph[1])
    cv.p(5, 29, asph[1])

    # --- 3/4 Heavy Galvanized Bolted Flange Base Plate (x=4..11, y=25..29) ---
    # Top 3/4 bevel surface (y=25..27)
    cv.rect(4, 25, 11, 27, steel[3])
    cv.hline(5, 10, 25, steel[5])
    cv.hline(4, 11, 26, steel[4])
    # Front slab thickness (y=28..29)
    cv.hline(4, 11, 28, steel[1])
    cv.hline(4, 11, 29, steel[0])
    cv.vline(4, 26, 28, steel[2])
    cv.vline(11, 26, 28, steel[0])
    # 4 corner anchor bolts
    for bx, by in ((5, 26), (10, 26), (5, 27), (10, 27)):
        cv.p(bx, by, cw[4] if bx == 5 else steel[5])

    # --- Waterproof Die-Cast Conduit Junction Box (x=5..10, y=19..25) ---
    cv.rect(5, 19, 10, 25, steel[2])
    cv.hline(5, 10, 19, steel[5])   # 3/4 top edge of junction box
    cv.vline(5, 19, 25, steel[4])   # sunlit left bevel
    cv.vline(10, 19, 25, steel[0])  # shaded right bevel
    cv.hline(5, 10, 25, steel[1])
    # Recessed gasket cover plate + tiny green power LED & brass gland nut
    cv.rect(6, 20, 9, 24, steel[3])
    cv.p(7, 21, green[4])           # power status indicator dot
    cv.p(8, 23, yellow[3])          # brass drain screw

    # --- Side Flexible Armored Conduit Loop (x=3..4, y=13..23) ---
    cv.vline(3, 14, 22, steel[3])
    cv.vline(4, 13, 23, steel[1])
    for ry in (15, 17, 19, 21):
        cv.p(3, ry, steel[5])       # ribbed armored conduit highlight
    cv.p(4, 13, steel[4])
    cv.p(4, 23, steel[2])

    # --- Galvanized Rigid Conduit Mast (x=6..9, y=11..18) ---
    for y in range(11, 19):
        cv.p(6, y, steel[4])
        cv.p(7, y, cw[4])           # cylindrical specular stripe
        cv.p(8, y, steel[3])
        cv.p(9, y, steel[0])
    # Conduit mounting collar clamps at y=13 and y=17
    for cy in (13, 17):
        cv.hline(5, 10, cy, steel[2])
        cv.p(6, cy, steel[5])
        cv.p(7, cy, cw[5])
        cv.p(10, cy, steel[0])

    # --- Industrial Wire-Caged Waterproof Bulkhead Floodlight Head (x=2..13, y=2..12) ---
    # 3/4 Top Cast-Aluminum Rain Visor / Hood (y=2..4)
    cv.hline(4, 11, 2, steel[4])
    cv.hline(5, 9, 2, cw[4])        # sunlit top visor crown
    cv.hline(3, 12, 3, steel[5])
    cv.p(3, 3, steel[3])
    cv.p(12, 3, steel[2])
    cv.hline(2, 13, 4, steel[2])    # hood overhang lip
    cv.p(2, 4, steel[3])
    cv.p(13, 4, steel[0])

    # Heavy Die-Cast Oval Bulkhead Bezel & Rubber Gasket (x=2..13, y=5..12)
    cv.rect(3, 5, 12, 11, kuro[1])
    cv.hline(4, 11, 12, steel[0])
    # Side mounting yoke ears (x=2, x=13 at y=6..9)
    cv.vline(2, 5, 10, steel[3])
    cv.p(2, 7, cw[4])               # left gimbal bolt
    cv.vline(13, 5, 10, steel[0])
    cv.p(13, 7, steel[3])           # right gimbal bolt
    cv.p(3, 11, steel[1])
    cv.p(12, 11, steel[0])

    # --- Glowing Frosted Ribbed Glass Floodlight Diffuser (x=4..11, y=5..11) ---
    # Outer warm amber glow
    cv.rect(4, 5, 11, 11, orange[4])
    cv.p(4, 5, yellow[3])
    cv.p(11, 5, orange[3])
    cv.p(4, 11, orange[3])
    cv.p(11, 11, orange[2])
    # Mid golden-warm illumination ring
    cv.rect(5, 6, 10, 10, yellow[4])
    cv.hline(5, 10, 6, yellow[5])
    # Blazing cool-warm white filament core
    cv.rect(6, 7, 9, 9, cream[6])
    cv.rect(6, 7, 8, 8, white[6])
    cv.p(5, 6, cw[5])               # crisp cool-white glass specular glint

    # --- Protective Cross-Wire Guard Cage over the Glowing Lens ---
    # 2 horizontal guard wires (y=7, y=9) + 2 vertical guard wires (x=6, x=9)
    # Using steel at bezel rim and warm-lit metal across the bright core so it reads super crisply!
    for gx in range(4, 12):
        c7 = cream[2] if 5 <= gx <= 10 else steel[2]
        c9 = cream[2] if 5 <= gx <= 10 else steel[2]
        cv.p(gx, 7, c7)
        cv.p(gx, 9, c9)
    for gy in range(5, 12):
        c6 = cream[2] if 6 <= gy <= 10 else steel[2]
        c9v = cream[2] if 6 <= gy <= 10 else steel[1]
        cv.p(6, gy, c6)
        cv.p(9, gy, c9v)
    # Restore tiny hot-white bloom points inside the central cage window (x=7..8, y=8)
    cv.p(7, 8, white[6])
    cv.p(8, 8, cream[6])
    # Bright metallic wire specular glints at wire intersections
    cv.p(6, 7, cw[4])
    cv.p(9, 7, cream[4])
    cv.p(6, 9, cream[4])

    return cv


# ---------------------------------------------------------------------------
# 4. mc-cvs-microwave-station.png (32x32 = 2x2t)
# Authentic Korean 24h convenience store self-serve microwave & hot-water
# cup-ramen bar counter (3/4 view, ZERO text/numerals).
# ---------------------------------------------------------------------------
def build_cvs_microwave_station() -> Canvas:
    cv = Canvas(32, 32)
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    pave = R["pavement"]
    asph = R["asphalt"]
    green = R["green"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    blue = R["blue"]
    glass = R["glass"]
    cream = R["cream"]
    cedar = R["cedar"]
    straw = R["straw"]
    wood = R["wood"]

    # --- Grounded bottom-right contact shadow (x=2..31, y=29..31) ---
    cv.rect(2, 29, 30, 31, pave[0])
    cv.vline(30, 16, 30, pave[0])
    cv.vline(31, 18, 29, asph[1])

    # --- Rear Counter Backsplash Upstand (x=1..29, y=10..12) ---
    cv.hline(1, 29, 10, cw[1])          # crisp material-tinted top contour against white walls
    cv.hline(1, 29, 11, white[6])
    cv.hline(1, 29, 12, green[3])       # signature Korean 24h CVS fresh green trim strip
    cv.p(1, 11, cw[2])
    cv.p(29, 11, cw[2])
    cv.p(29, 12, teal[2])

    # --- 3/4 Laminate Countertop Surface (x=1..29, y=13..17) ---
    cv.rect(1, 13, 29, 16, white[5])
    cv.hline(2, 28, 13, white[6])
    cv.hline(1, 29, 16, cw[4])
    cv.hline(1, 29, 17, cw[2])          # front bullnose overhang lip
    cv.vline(1, 12, 17, cw[2])
    cv.vline(29, 12, 17, steel[2])

    # --- Lower Laminate Cabinet Body (x=2..28, y=18..29) ---
    cv.rect(2, 18, 28, 27, white[4])
    cv.hline(2, 28, 18, cw[1])          # under-counter overhang shadow
    cv.vline(2, 18, 28, steel[2])
    cv.vline(28, 18, 28, steel[1])
    cv.vline(15, 19, 27, cw[2])         # center cabinet divider seam
    # Dark recessed toe-kick base (y=28..29)
    cv.rect(2, 28, 28, 29, kuro[1])
    cv.hline(3, 27, 28, steel[1])

    # Left Cabinet Compartment (x=3..14, y=19..27): Built-in Trash & Ramen-Cup Disposal Slot
    cv.rect(4, 19, 13, 24, steel[4])    # stainless chute bezel
    cv.hline(4, 13, 19, steel[6])
    cv.vline(4, 19, 24, steel[5])
    cv.hline(4, 13, 24, steel[2])
    cv.vline(13, 19, 24, steel[2])
    # Dark recessed swing-flap trash opening (x=5..12, y=20..23)
    cv.rect(5, 20, 12, 23, kuro[0])
    cv.hline(5, 12, 20, asph[2])        # angled flap top sheen
    cv.hline(6, 11, 21, kuro[1])
    # Clean green recycling color-code bar below chute (pure geometric badge, NO text)
    cv.hline(6, 11, 26, green[3])
    cv.hline(7, 10, 25, green[4])

    # Right Cabinet Compartment (x=16..27, y=19..27): Recessed Cubby w/ Napkin & Chopstick Dispensers
    cv.rect(16, 19, 27, 26, pave[1])    # recessed dark cubby interior
    cv.hline(16, 27, 19, kuro[1])       # cubby top inner shadow
    cv.hline(16, 27, 26, cw[3])         # cubby shelf lip

    # 1) Stainless/White Napkin Dispenser inside cubby (x=17..21, y=20..25)
    cv.rect(17, 22, 21, 25, steel[5])
    cv.vline(21, 22, 25, steel[2])
    cv.hline(17, 21, 22, white[5])
    # Crisp white folded paper napkins fanning out top
    cv.rect(18, 20, 20, 21, white[6])
    cv.p(17, 21, cw[4])

    # 2) Wooden Chopstick & Spoon Holder Box inside cubby (x=22..26, y=20..25)
    cv.rect(22, 22, 26, 25, cedar[4])
    cv.hline(22, 26, 22, cedar[5])
    cv.vline(26, 22, 25, wood[2])
    # Upright paper-sleeved wooden chopsticks sticking up (y=20..21)
    for cx_s in (23, 24, 25):
        cv.p(cx_s, 20, cream[6] if cx_s != 24 else straw[4])
        cv.p(cx_s, 21, straw[5])

    # =======================================================================
    # UPPER COUNTERTOP APPLIANCES & CUP RAMEN
    # =======================================================================

    # --- A) Commercial White/Stainless Microwave Oven (x=2..15, y=3..15) ---
    # Countertop shadow under microwave
    cv.hline(3, 15, 15, cw[1])
    # Crisp material-tinted top contour so white housing pops on bright CVS walls
    cv.hline(3, 14, 3, cw[1])
    # 3/4 Top housing plate (x=2..15, y=4..6)
    cv.rect(2, 4, 15, 6, cw[4])
    cv.hline(3, 14, 4, white[6])
    cv.hline(2, 15, 6, white[6])        # crisp front-top edge highlight
    cv.vline(2, 4, 14, steel[2])
    cv.vline(15, 4, 14, steel[1])
    # Top cooling vent louvers
    for vx in (5, 7, 9):
        cv.p(vx, 5, steel[3])

    # Front microwave body (x=2..15, y=7..14)
    cv.rect(3, 7, 14, 14, white[4])
    cv.hline(2, 15, 14, steel[2])       # bottom chassis trim
    cv.p(3, 15, kuro[1])                # left rubber foot
    cv.p(14, 15, kuro[1])               # right rubber foot

    # Dark glass door & glowing warm interior cavity (x=3..11, y=8..13)
    cv.rect(3, 8, 10, 13, kuro[0])
    # Glowing amber-warm oven cavity (x=4..9, y=9..12)
    cv.rect(4, 9, 9, 12, orange[3])
    cv.rect(5, 9, 8, 11, yellow[4])
    cv.hline(5, 8, 9, yellow[5])        # ceiling lamp glow inside microwave
    # Tiny silhouette of a bowl warming on turntable inside
    cv.hline(5, 8, 11, red[3])
    cv.hline(5, 8, 12, white[4])
    # Vertical brushed-steel pull handle (x=11, y=8..13)
    cv.vline(11, 8, 13, steel[5])
    cv.p(11, 8, white[6])
    cv.p(11, 13, steel[3])

    # Right tactile keypad panel (x=12..14, y=8..13) - ZERO digits/letters!
    cv.rect(12, 8, 14, 13, kuro[2])
    cv.hline(12, 13, 9, green[4])       # tiny glowing green LED status bar (2x1px)
    cv.p(12, 11, steel[5])              # button dot
    cv.p(13, 11, steel[5])              # button dot
    cv.p(12, 12, steel[4])              # button dot
    cv.p(13, 12, orange[4])             # warm orange start button dot

    # --- B) Sleek Korean CVS Hot-Water Urn Dispenser (x=16..22, y=2..15) ---
    cv.hline(17, 22, 15, cw[1])         # contact shadow on counter
    # 3/4 Top dark lid (x=16..22, y=2..4)
    cv.rect(17, 2, 21, 2, kuro[3])
    cv.rect(16, 3, 22, 4, kuro[2])
    cv.hline(17, 21, 3, kuro[4])
    cv.p(19, 2, steel[5])               # steam vent cap

    # Brushed stainless cylinder/column body (x=16..22, y=5..14)
    for y in range(5, 15):
        cv.p(16, y, steel[2])
        cv.p(17, y, steel[5])
        cv.p(18, y, cw[5])              # bright vertical brushed-steel highlight
        cv.p(19, y, steel[4])
        cv.p(20, y, steel[4])
        cv.p(21, y, steel[3])
        cv.p(22, y, steel[1])
    cv.hline(16, 22, 14, kuro[1])       # base ring

    # Vertical water-level sight gauge on left (x=17, y=7..12)
    cv.vline(17, 7, 12, glass[2])
    cv.vline(17, 9, 12, glass[5])       # blue water column level

    # Recessed dark hot-water dispensing bay (x=18..21, y=9..13)
    cv.rect(18, 9, 21, 13, kuro[0])
    cv.p(19, 9, red[4])                 # red hot-water tap paddle
    cv.p(20, 9, blue[4])                # blue warm/ambient tap paddle
    cv.p(19, 10, steel[5])              # stainless nozzle tip
    cv.hline(18, 21, 13, steel[4])      # stainless cup drip-tray grate

    # --- C) Two Colorful Cup-Ramen Bowls & Wooden Chopsticks (x=23..29, y=8..16) ---
    # Rear Cup Ramen #1 (Spicy Red Bowl: x=23..26, y=8..13)
    cv.hline(23, 26, 8, cw[1])          # crisp rim contour against light walls
    cv.hline(23, 26, 9, white[6])       # round white paper lid rim
    cv.hline(24, 25, 9, cream[5])       # peeled foil lid center
    cv.hline(23, 26, 10, red[4])        # vivid spicy-red graphic band
    cv.p(23, 10, red[3])
    cv.p(26, 10, red[2])
    cv.hline(23, 26, 11, red[3])
    cv.hline(24, 25, 12, white[5])      # tapered lower cup
    cv.hline(24, 25, 13, cw[2])         # cup foot shadow

    # Front Cup Ramen #2 (Savory Gold/Seafood Bowl: x=25..28, y=11..15)
    cv.hline(25, 28, 12, white[6])      # top rim
    cv.p(28, 12, cw[2])
    cv.hline(25, 28, 13, yellow[4])     # bright yellow noodle band
    cv.p(28, 13, yellow[2])
    cv.hline(25, 28, 14, blue[3])       # seafood blue accent stripe
    cv.hline(26, 27, 15, white[4])      # tapered cup base
    cv.hline(26, 28, 16, cw[2])         # subtle shadow on white countertop

    # Crisp Pair of Wooden Chopsticks resting across front cup-ramen rim (x=24..29, y=11)
    cv.hline(24, 29, 11, straw[5])
    cv.p(24, 11, cedar[4])              # chopstick handle end
    cv.p(25, 11, cedar[5])
    cv.p(29, 11, cedar[3])
    cv.p(29, 12, wood[2])               # second chopstick tip shadow contrast

    return cv


# ---------------------------------------------------------------------------
# 5. mc-cvs-promo-stand.png (16x32 = 1x2t)
# Bright Korean convenience store A-frame sidewalk promo flyer stand:
# hinged white/steel A-frame easel holding vivid red-and-yellow graphic poster
# with stylized beverage/snack icons & geometric color blocks (ZERO text!).
# ---------------------------------------------------------------------------
def build_cvs_promo_stand() -> Canvas:
    cv = Canvas(16, 32)
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    pave = R["pavement"]
    asph = R["asphalt"]
    red = R["red"]
    yellow = R["yellow"]
    orange = R["orange"]
    cream = R["cream"]
    teal = R["teal"]
    green = R["green"]
    glass = R["glass"]
    pink = R["pink"]
    blue = R["blue"]

    # --- Grounded A-frame pavement shadow (split front/rear feet + crossbar shadow) ---
    cv.rect(2, 28, 5, 30, pave[0])      # front-left leg shadow
    cv.rect(9, 28, 12, 30, pave[0])     # front-right leg shadow
    cv.rect(12, 26, 15, 28, pave[0])    # rear easel leg shadow
    cv.hline(5, 9, 29, asph[1])         # faint cast bar shadow across sidewalk gap

    # --- 3/4 Rear Angled A-Frame Support Leg & Scissor Hinge (x=12..14, y=4..27) ---
    # Angled back leg leaning right as it descends (leaves dark hollow triangle gap at y=19..26)
    for ry in range(4, 27):
        rx = 12 + (ry - 4) // 9         # steps cleanly x=12 -> 13 -> 14
        cv.p(rx, ry, steel[3])
        if rx < 14:
            cv.p(rx + 1, ry, steel[1])
    # Metal folding scissor spreader brace at y=18 spanning gap x=12..13
    cv.hline(12, 13, 18, steel[5])
    # Rear rubber foot cap
    cv.rect(13, 26, 14, 27, kuro[1])

    # --- Front Molded White/Steel A-Frame Sandwich Board (x=1..11, y=1..29) ---
    # Top carry-handle & hinge bar (x=2..11, y=1..4)
    cv.hline(3, 10, 1, cw[1])           # crisp top silhouette edge on light pavements
    cv.hline(3, 10, 2, white[6])
    cv.hline(2, 11, 3, white[5])
    cv.hline(5, 8, 3, steel[3])         # recessed molded hand-grip slot
    cv.p(3, 3, steel[4])                # left hinge rivet
    cv.p(10, 3, steel[4])               # right hinge rivet
    cv.hline(2, 11, 4, cw[4])

    # Left & right vertical easel stiles (x=2 and x=11, y=4..28)
    cv.vline(2, 4, 27, white[6])
    cv.vline(1, 4, 27, cw[1])           # crisp material-tinted left outer contour
    cv.vline(11, 4, 27, cw[3])
    cv.vline(12, 19, 26, kuro[1])       # dark inner A-frame recess behind front-right stile
    cv.hline(2, 11, 25, white[5])       # lower poster frame rail
    cv.hline(2, 11, 26, cw[2])          # bottom frame shadow edge

    # Front left & right legs below bottom rail (leaving open gap x=4..9, y=27..28)
    cv.rect(2, 26, 3, 27, white[4])
    cv.rect(2, 28, 3, 29, kuro[1])      # front-left rubber foot
    cv.rect(10, 26, 11, 27, cw[3])
    cv.rect(10, 28, 11, 29, kuro[1])    # front-right rubber foot

    # =======================================================================
    # VIVID RED & YELLOW KOREAN CVS PROMO POSTER (x=3..10, y=5..24, 8x20 px)
    # Strictly ZERO letters, numerals, or '+' glyphs — pure icons & color blocks!
    # =======================================================================
    # 1) Crimson-Red Top Promo Header Ribbon (y=5..8)
    cv.rect(3, 5, 10, 8, red[3])
    cv.hline(3, 10, 5, red[4])
    cv.hline(3, 10, 8, red[2])
    # Twin symmetrical golden-yellow & white circle/pill promo badges (pure twin dots)
    cv.rect(4, 6, 5, 7, yellow[5])
    cv.p(4, 6, white[6])
    cv.rect(8, 6, 9, 7, yellow[5])
    cv.p(8, 6, white[6])

    # 2) Bright Yellow & Cream Product Showcase Field (y=9..21)
    cv.rect(3, 9, 10, 21, yellow[4])
    cv.hline(3, 10, 9, yellow[5])
    # Clean cream inner display card (x=4..9, y=10..20)
    cv.rect(4, 10, 9, 20, cream[6])

    # Icon A (Left: x=4..6, y=11..19) - Stylized Chilled Green/Teal Beverage Bottle
    cv.p(5, 11, red[4])                 # bright red bottle cap
    cv.p(5, 12, glass[5])               # clear glass bottle neck
    cv.rect(4, 13, 6, 19, teal[3])      # chilled teal-green bottle body
    cv.vline(4, 13, 19, green[4])       # sunlit left bottle edge
    cv.vline(6, 13, 19, teal[2])        # shaded right bottle edge
    cv.hline(4, 6, 15, white[6])        # crisp white bottle wrapper band
    cv.hline(4, 6, 16, yellow[5])       # golden accent stripe on label
    cv.p(4, 13, cw[5])                  # specular bottle shoulder glint

    # Icon B (Right: x=7..9, y=13..19) - Stylized Pink/Orange Milk Carton / Snack Pack
    cv.hline(7, 9, 13, pink[4])         # carton top seal ridge
    cv.hline(7, 9, 14, red[4])          # pitched carton gable
    cv.rect(7, 15, 9, 19, pink[5])      # pastel strawberry-milk body
    cv.vline(9, 15, 19, pink[3])        # carton side shadow
    cv.rect(7, 16, 8, 17, orange[4])    # warm berry/snack emblem block
    cv.p(7, 15, white[6])               # carton highlight

    # 3) Deep Cobalt-Blue & Orange Geometric Footer Strip (y=22..24)
    cv.rect(3, 22, 10, 24, blue[2])
    cv.hline(3, 10, 22, blue[3])
    cv.rect(4, 23, 5, 23, yellow[5])    # geometric color chip
    cv.rect(7, 23, 9, 23, orange[4])    # geometric color bar

    return cv


# ---------------------------------------------------------------------------
# 6. mc-kr-neon-sign-vertical.png (16x48 = 1x3t)
# Vivid Seoul alley vertical glowing neon signboard mounted on dark steel wall
# brackets — sleek dark metal frame lit with vibrant glowing cyan/pink/orange
# abstract neon bar-glyphs and glowing halo trim (ZERO ASCII/text letters!).
# ---------------------------------------------------------------------------
def build_kr_neon_sign_vertical() -> Canvas:
    cv = Canvas(16, 48)
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    glass = R["glass"]
    teal = R["teal"]
    blue = R["blue"]
    pink = R["pink"]
    maple = R["maple"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    cw = R["coolwhite"]
    white = R["white"]

    # --- Left Heavy Dark-Steel Wall Mounting Brackets & Conduit (x=1..4) ---
    # Top power feed conduit elbow into transformer hood (x=2..5, y=3..7)
    cv.hline(3, 5, 3, steel[4])
    cv.vline(2, 4, 7, steel[3])
    cv.vline(3, 4, 7, kuro[2])

    # 3 horizontal wall anchor brackets (top y=9, mid y=24, bottom y=39)
    for by in (9, 24, 39):
        # Vertical wall mounting plate at x=1
        cv.vline(1, by - 2, by + 2, kuro[2])
        cv.p(1, by - 2, steel[4])       # upper wall bolt glint
        cv.p(1, by + 2, steel[3])       # lower wall bolt glint
        # Horizontal steel support arm (x=2..4)
        cv.hline(2, 4, by - 1, steel[4])
        cv.hline(2, 4, by, steel[2])
        cv.hline(2, 4, by + 1, kuro[1])

    # --- 3/4 Signboard Metal Cabinet Housing (x=4..14, y=2..46) ---
    # 3/4 Top Weather Hood & Transformer Cap (x=4..14, y=2..5)
    cv.rect(7, 2, 11, 2, steel[3])      # top transformer junction box
    cv.hline(7, 10, 2, steel[5])
    cv.rect(4, 3, 14, 4, kuro[3])       # 3/4 cabinet top surface
    cv.hline(5, 13, 3, steel[4])        # sunlit top-left metal bevel
    cv.hline(4, 14, 5, kuro[1])         # front hood drip rim

    # 3/4 Left Side Depth Cheek of Sign Cabinet (x=4..5, y=5..44)
    cv.vline(4, 5, 44, kuro[2])
    cv.vline(5, 5, 44, kuro[1])
    for ry in (12, 20, 28, 36):
        cv.p(4, ry, steel[3])           # cabinet side seam rivets

    # Bottom Steel End-Cap & Drainage Tip (x=4..14, y=45..46)
    cv.hline(4, 14, 45, kuro[1])
    cv.hline(5, 13, 46, kuro[0])
    cv.p(9, 46, steel[2])

    # --- Main Lit Neon Sign Face (x=6..14, y=6..44) ---
    # Outer dark anodized bezel + deep night acrylic interior (navy[0] / glass[0])
    cv.rect(6, 6, 14, 44, kuro[0])
    cv.rect(7, 7, 12, 42, navy[0])

    # --- Glowing Dual-Tone Neon Tube Perimeter Border (x=6 & x=13, y=6..43) ---
    # Soft inner ambient halo on dark backing along the border
    cv.vline(7, 7, 42, glass[1])
    cv.vline(12, 7, 42, maple[1])
    cv.hline(7, 12, 7, glass[1])
    cv.hline(7, 12, 42, maple[1])

    # Left & Top Electric-Cyan Neon Border Tube
    cv.hline(7, 12, 6, glass[6])
    cv.p(6, 6, teal[4])
    cv.vline(6, 7, 29, glass[6])
    cv.vline(6, 19, 24, teal[5])
    # Warm Amber Accent Tube Break on lower-left (y=31..42)
    cv.p(6, 30, glass[3])               # tube electrode mount
    cv.vline(6, 31, 42, yellow[5])
    cv.p(6, 31, orange[4])
    cv.p(6, 42, orange[4])

    # Right & Bottom Hot-Pink / Magenta Neon Border Tube
    cv.p(13, 6, pink[3])
    cv.vline(13, 7, 17, orange[5])      # upper-right warm coral-amber tube segment
    cv.p(13, 18, kuro[2])               # tube electrode mount
    cv.vline(13, 19, 42, pink[5])       # hot-pink neon vertical rail
    cv.hline(7, 12, 43, pink[5])        # hot-pink bottom tube
    cv.p(13, 43, pink[4])
    cv.p(6, 43, orange[3])

    # =======================================================================
    # 4 STACKED NON-TEXTUAL GEOMETRIC NEON EMBLEMS / BAR-GLYPHS (x=7..12)
    # Pure pictorial & rhythmic neon light-tube geometry — ZERO letters/digits!
    # =======================================================================

    # Motif 1 (y=8..14): Concentric Cyan & Golden-Amber Diamond Starburst Emblem
    # Halo glow
    cv.rect(8, 9, 11, 13, glass[2])
    # Cyan neon diamond ring
    cv.hline(9, 10, 9, glass[6])
    cv.hline(9, 10, 13, glass[6])
    cv.vline(8, 10, 12, glass[6])
    cv.vline(11, 10, 12, teal[5])
    # Blazing golden-white jewel core
    cv.rect(9, 10, 10, 12, orange[4])
    cv.p(9, 11, white[6])
    cv.p(10, 11, yellow[5])

    # Tube divider bracket shadow at y=15
    cv.hline(8, 11, 15, navy[1])

    # Motif 2 (y=16..23): Staggered Multi-Color Neon Equalizer / Wave Bars + Beads
    # Row A (y=17): Pink bead + bright cyan horizontal tube bar
    cv.p(7, 17, pink[5])
    cv.hline(9, 12, 17, glass[6])
    cv.hline(9, 12, 16, glass[2])       # upper cyan halo
    # Row B (y=19..20): Warm golden-orange bar + cyan bead on right
    cv.hline(7, 10, 19, yellow[5])
    cv.hline(7, 10, 20, orange[4])
    cv.p(12, 19, glass[6])
    cv.p(12, 20, teal[4])
    # Row C (y=22): Cyan bead + hot-pink horizontal tube bar
    cv.p(7, 22, glass[6])
    cv.hline(9, 12, 22, pink[5])
    cv.hline(9, 12, 23, pink[2])        # lower pink halo

    # Motif 3 (y=25..33): Glowing Neon Lounge Cup / Chalice Tube & Rising Aroma Dots
    # Rising cyan/white neon bubble dots
    cv.p(9, 25, glass[6])
    cv.p(11, 26, cw[5])
    cv.p(8, 26, glass[3])
    # Magenta/pink halo behind bowl
    cv.rect(8, 28, 11, 31, maple[1])
    # Golden liquid rim + hollow hot-pink bent neon tube chalice curve
    cv.hline(8, 11, 28, yellow[5])
    cv.p(8, 29, pink[5])
    cv.p(11, 29, pink[5])
    cv.p(7, 29, pink[2])
    cv.p(12, 29, pink[2])
    cv.hline(8, 11, 30, pink[5])
    cv.hline(9, 10, 31, pink[4])
    # Glowing cyan saucer base bar
    cv.hline(8, 11, 32, glass[6])
    cv.hline(8, 11, 33, teal[2])

    # Motif 4 (y=35..41): Three-Jewel Marquee Triad & Stepped Twin Neon Baseline
    # Triad jewel dots
    cv.p(8, 36, glass[6])
    cv.p(8, 35, glass[3])
    cv.p(10, 35, white[6])
    cv.p(10, 36, yellow[5])
    cv.p(12, 36, pink[5])
    cv.p(12, 35, pink[2])
    # Stepped bright cyan & warm amber horizontal tube bars
    cv.hline(8, 12, 38, glass[6])
    cv.hline(8, 12, 39, teal[3])
    cv.hline(7, 11, 40, yellow[5])
    cv.hline(7, 11, 41, orange[4])

    return cv


# ---------------------------------------------------------------------------
# 4x Visual QA Preview Sheet (sheet_b2_4x.png)
# Shows isolated 16px-grid cards + contextual rooftop & CVS/night-alley mockups!
# ---------------------------------------------------------------------------
def render_preview_sheet(props: list[tuple[str, Image.Image]]) -> None:
    prop_map = dict(props)
    w1, h1 = 272, 136
    bg = R["kuro"][0]
    card_light = R["lane"][3]
    card_dark = R["tarmac"][1]
    grid_light = R["lane"][1]
    grid_dark = R["tarmac"][3]
    border_c = R["steel"][3]

    sheet1 = Image.new("RGBA", (w1, h1), bg)

    # --- Top Row: 6 Isolated Cutout Cards on 16px Tile Grid (y=8) ---
    # Use mid-concrete background for rooftop/CVS pieces and dark-night for neon/floodlight
    cards = [
        ("mc-roof-puddle-drain.png", 8, 8, False),       # 32x32
        ("mc-roof-bench-weathered.png", 48, 8, False),   # 32x16
        ("mc-roof-bulkhead-light.png", 88, 8, True),     # 16x32
        ("mc-cvs-microwave-station.png", 112, 8, False), # 32x32
        ("mc-cvs-promo-stand.png", 152, 8, False),       # 16x32
        ("mc-kr-neon-sign-vertical.png", 176, 8, True),  # 16x48
    ]
    for name, cx, cy, is_dark in cards:
        im = prop_map[name]
        cw, ch = im.size
        box = Image.new("RGBA", (cw + 2, ch + 2), border_c)
        sheet1.paste(box, (cx - 1, cy - 1))
        cbg = card_dark if is_dark else card_light
        gcol = grid_dark if is_dark else grid_light
        inner = Image.new("RGBA", (cw, ch), cbg)
        for gx in range(0, cw, 16):
            for gy in range(ch):
                inner.putpixel((gx, gy), gcol)
        for gy in range(0, ch, 16):
            for gx in range(cw):
                inner.putpixel((gx, gy), gcol)
        inner.alpha_composite(im, (0, 0))
        sheet1.paste(inner, (cx, cy))

    # Also show dark-card variant of puddle & bench right below bench (x=48, y=32)
    # and light-card variant of bulkhead & neon at right (x=200, y=8)
    alt_cards = [
        ("mc-roof-bench-weathered.png", 48, 32, True),
        ("mc-roof-bulkhead-light.png", 200, 8, False),
        ("mc-kr-neon-sign-vertical.png", 224, 8, False),
    ]
    for name, cx, cy, is_dark in alt_cards:
        im = prop_map[name]
        cw, ch = im.size
        box = Image.new("RGBA", (cw + 2, ch + 2), border_c)
        sheet1.paste(box, (cx - 1, cy - 1))
        cbg = card_dark if is_dark else card_light
        gcol = grid_dark if is_dark else grid_light
        inner = Image.new("RGBA", (cw, ch), cbg)
        for gx in range(0, cw, 16):
            for gy in range(ch):
                inner.putpixel((gx, gy), gcol)
        for gy in range(0, ch, 16):
            for gx in range(cw):
                inner.putpixel((gx, gy), gcol)
        inner.alpha_composite(im, (0, 0))
        sheet1.paste(inner, (cx, cy))

    # --- Bottom Left: Contextual Rooftop Concrete Rain Vignette (120x64 at x=8, y=64) ---
    roof_box = Image.new("RGBA", (122, 66), border_c)
    sheet1.paste(roof_box, (7, 63))
    roof = Image.new("RGBA", (120, 64), R["lane"][2])
    # Low-contrast rooftop concrete slab lines & parapet wall along top
    for y in range(0, 12):
        col = R["concrete"][3] if y < 4 else R["concrete"][2]
        for x in range(120):
            roof.putpixel((x, y), col)
    for y in range(12, 64, 16):
        for x in range(120):
            roof.putpixel((x, y), R["lane"][1])
    for x in range(0, 120, 16):
        for y in range(12, 64):
            roof.putpixel((x, y), R["lane"][1])
    roof.alpha_composite(prop_map["mc-roof-bulkhead-light.png"], (10, 4))
    roof.alpha_composite(prop_map["mc-roof-bench-weathered.png"], (32, 14))
    roof.alpha_composite(prop_map["mc-roof-puddle-drain.png"], (74, 24))
    sheet1.paste(roof, (8, 64))

    # --- Bottom Right: Contextual 24h CVS & Seoul Night Alley Vignette (128x64 at x=136, y=64) ---
    city_box = Image.new("RGBA", (130, 66), border_c)
    sheet1.paste(city_box, (135, 63))
    city = Image.new("RGBA", (128, 64), R["tarmac"][2])
    # Left half: bright CVS tile floor (x=0..63); Right half: dark Seoul alley wall + sidewalk (x=64..127)
    for y in range(64):
        for x in range(64):
            c = R["coolwhite"][4] if ((x // 8 + y // 8) % 2 == 0) else R["coolwhite"][3]
            if y < 14:
                c = R["white"][4]
            city.putpixel((x, y), c)
        for x in range(64, 128):
            c = R["tarmac"][1] if y >= 40 else R["asphalt"][2]
            if y == 40:
                c = R["pavement"][3]
            city.putpixel((x, y), c)
    city.alpha_composite(prop_map["mc-cvs-microwave-station.png"], (16, 16))
    city.alpha_composite(prop_map["mc-cvs-promo-stand.png"], (74, 24))
    city.alpha_composite(prop_map["mc-kr-neon-sign-vertical.png"], (102, 4))
    sheet1.paste(city, (136, 64))

    sheet4x = sheet1.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_PATH)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    prop_builders = [
        ("mc-roof-puddle-drain.png", (32, 32), build_roof_puddle_drain),
        ("mc-roof-bench-weathered.png", (32, 16), build_roof_bench_weathered),
        ("mc-roof-bulkhead-light.png", (16, 32), build_roof_bulkhead_light),
        ("mc-cvs-microwave-station.png", (32, 32), build_cvs_microwave_station),
        ("mc-cvs-promo-stand.png", (16, 32), build_cvs_promo_stand),
        ("mc-kr-neon-sign-vertical.png", (16, 48), build_kr_neon_sign_vertical),
    ]

    prop_images: list[tuple[str, Image.Image]] = []
    for fname, expected_dim, fn in prop_builders:
        cv = fn()
        assert (cv.w, cv.h) == expected_dim, f"{fname}: expected {expected_dim}, got {(cv.w, cv.h)}"
        out_p = OUT_DIR / fname
        cv.save(out_p)
        prop_images.append((fname, cv.to_image()))

    render_preview_sheet(prop_images)

    for fname, _, _ in prop_builders:
        rep = verify_sprite(OUT_DIR / fname, allowed, forbid_pure_black=True)
        print(
            f"[PROP] {fname:30s}: {rep.width:2d}x{rep.height:<2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} dL={rep.oklab_dl_span:5.2f} "
            f"adj={rep.adj_oklab_dl:4.2f} ok={rep.ok}"
        )
        if not rep.ok:
            raise SystemExit(f"Prop verification failed for {fname}: {rep.errors}")

    print(f"[SHEET] {SHEET_PATH}")


if __name__ == "__main__":
    main()
