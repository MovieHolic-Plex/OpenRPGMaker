#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V03) — Farm-Valley Hero Buildings B.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/farm-valley.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
rich 3/4 roof top planes (38-45% of canvas height), warm lit interior showcase windows,
centered south entrances, 2-tone ground contact shadows, and strict Mode-1 (`방식 1`)
framed fascia signboards featuring pure Pixel-Art Pictogram Emblems (ZERO text/letters;
emerald/teal cross ONLY on the vet clinic, NEVER red-on-white).

Generates 4 Hero Buildings:
  1. fm-f18-bld-country-smithy.png      (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  2. fm-f18-bld-animal-vet-clinic.png   (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  3. fm-f18-bld-town-grange-hall.png    (8x7 tiles = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  4. fm-f18-bld-horse-riding-stable.png (8x6 tiles = 128x96px,  signSlot: dx=2, dy=3, w=4, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "meta_v03.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone opaque contact shadow anchored under plinths and porch steps."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) and y in (y0, y1):
                continue
            edge_dist = min(x - x0, x1 - x, y1 - y)
            tone = 1 if (y <= y0 + 1 and edge_dist >= 2) else 2
            cv.p_under(x, y, C("pavement", tone))


def draw_river_stone_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    alt_ramp: str = "flagstone",
    course_h: int = 5,
    block_w: int = 9,
    seed: int = 17,
) -> None:
    """Hand-laid country river-stone masonry with top-left daylight shading."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        ry = (y - y0) % course_h
        stagger = (block_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C(ramp, 0))
                continue
            bx = (x - x0 + stagger) // block_w
            rx = (x - x0 + stagger) % block_w
            n = _hnoise(bx + x // 6, cy, seed)
            sun = 1 if (x < mid_x + 6 and y < (y0 + y1) // 2 + 4) else 0
            shade = -1 if x > x1 - 9 else 0
            if ry == 0:
                cv.p(x, y, C(ramp, max(1, 2 + shade)))
            elif rx == 0:
                cv.p(x, y, C(ramp, max(1, 2 + sun + shade)))
            elif ry == 1 and rx > 1:
                cv.p(x, y, C(ramp, min(len(R[ramp]) - 1, 5 + sun + shade)))
            else:
                base = 4 + sun + shade + (1 if n % 6 == 0 else (-1 if n % 9 == 0 else 0))
                use_r = alt_ramp if (n % 3 == 0) else ramp
                cv.p(x, y, C(use_r, max(2, min(len(R[use_r]) - 1, base))))


def draw_clapboard_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "cream",
    alt_ramp: str = "white",
    board_h: int = 4,
    seed: int = 31,
) -> None:
    """Clean horizontal country clapboard lap siding with crisp sunlit lip."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        ry = (y - y0) % board_h
        cy = (y - y0) // board_h
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C(ramp, 0))
                continue
            n = _hnoise(x // 8, cy, seed)
            sun = 1 if x < mid_x + 6 else (0 if x < x1 - 10 else -1)
            if ry == 0:
                # Subtle clapboard lap shadow line
                cv.p(x, y, C(ramp, max(2, 3 + min(0, sun))))
            elif ry == 1:
                # Sunlit upper board highlight
                use_r = alt_ramp if sun >= 0 else ramp
                cv.p(x, y, C(use_r, min(len(R[use_r]) - 1, 6 if sun > 0 else 5)))
            else:
                tone = 5 + sun + (1 if n % 7 == 0 else 0)
                cv.p(x, y, C(ramp, max(3, min(len(R[ramp]) - 1, tone))))


# ==============================================================================
# 1. Country Tool Smithy — `fm-f18-bld-country-smithy.png` (7x6 = 112x96px)
# ==============================================================================
def build_country_smithy() -> Canvas:
    """7x6 tiles (112x96px): Dark slate 3/4 roof (y=7..45, 40.6% height), heavy stone
    forge chimney with glowing ember flue, open right-side anvil shelter with live
    charcoal hearth, warm tool showcase window, south double doors, and Mode-1 Anvil +
    Horseshoe Pictogram fascia (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Cobblestone/River-Stone Plinth (y=87..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 90, 108, 95)
    draw_ground_shadow(cv, 32, 91, 66, 95)

    # Heavy river-stone foundation across main workshop + open anvil shelter
    cv.rect(6, 86, 105, 91, C("pavement", 0))
    for x in range(7, 105):
        joint = (x % 9 == 0)
        cv.p(x, 87, C("stone", 2 if joint else (5 if x < 74 else 4)))
        cv.p(x, 88, C("stone", 2 if ((x + 4) % 9 == 0) else 4))
        cv.p(x, 89, C("flagstone", 3 if x < 74 else 2))
        cv.p(x, 90, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Main Stone-and-Timber Smithy Body (x=6..76) & Open Side Anvil Shelter (x=76..105)
    # ------------------------------------------------------------------
    draw_river_stone_wall(
        cv, 6, 45, 76, 87, ramp="stone", alt_ramp="flagstone", course_h=5, block_w=9, seed=19
    )

    # Heavy charred-oak corner & framing timbers on main hall
    for tx in (6, 30, 74):
        cv.rect(tx, 45, tx + 2, 87, C("wood", 0))
        cv.vline(tx + 1, 46, 86, C("wood", 3 if tx < 50 else 2))

    # Open Side Anvil Shelter interior backdrop (x=76..105, y=46..87)
    # Recessed shaded cobblestone & soot-darkened stone hearth wall
    cv.rect(76, 46, 105, 87, C("pavement", 0))
    for y in range(47, 81):
        for x in range(77, 104):
            n = _hnoise(x // 4, y // 4, 41)
            cv.p(x, y, C("pavement", 1 if y < 56 else (2 if n % 3 != 0 else 1)))
    # Shelter cobblestone work floor (y=80..87)
    for y in range(80, 87):
        for x in range(77, 104):
            st = 4 if ((x + y * 3) % 5 != 0) else 3
            cv.p(x, y, C("flagstone", st if y < 84 else st - 1))

    # Brick & Iron Side Forge Hearth inside Open Shelter (x=80..95, y=58..79)
    cv.rect(80, 58, 95, 79, C("brick", 0))
    for y in range(59, 79):
        for x in range(81, 95):
            if y in (59, 60):
                cv.p(x, y, C("stone", 4))
            elif (y % 3) == 0:
                cv.p(x, y, C("brick", 2))
            else:
                cv.p(x, y, C("brick", 4 if x < 89 else 3))
    # Glowing arched coal firebed inside side forge (x=83..92, y=66..76)
    cv.rect(83, 66, 92, 76, C("kuro", 0))
    for y in range(67, 76):
        for x in range(84, 92):
            d = math.hypot(x - 87.5, (y - 72.5) * 1.15)
            if d <= 1.8:
                cv.p(x, y, C("yellow", 5))
            elif d <= 3.3:
                cv.p(x, y, C("orange", 5 if y >= 71 else 4))
            elif d <= 4.6:
                cv.p(x, y, C("red", 4 if (x + y) % 2 == 0 else 3))
            else:
                cv.p(x, y, C("kuro", 1))
    # Iron hood lintel over firebed
    cv.rect(82, 64, 93, 66, C("steel", 1))
    cv.hline(83, 92, 65, C("steel", 4))

    # Gleaming Steel Anvil on Heavy Oak Stump in Foreground of Open Shelter (x=85..99, y=75..88)
    # Oak stump base (x=89..95, y=81..88)
    cv.rect(89, 81, 95, 88, C("wood", 0))
    for y in range(82, 88):
        for x in range(90, 95):
            cv.p(x, y, C("cedar", 4 if x <= 92 else 2))
    cv.hline(89, 95, 84, C("steel", 2))
    # Steel anvil horn (left x=85..88), hardened face (x=88..97), heel (x=97..99) & waist
    cv.hline(88, 98, 76, C("steel", 0))
    cv.hline(86, 99, 77, C("white", 6))
    cv.hline(85, 98, 78, C("steel", 5))
    cv.p(84, 78, C("steel", 4))
    cv.rect(89, 79, 95, 80, C("steel", 3))
    cv.hline(88, 96, 81, C("steel", 4))
    # Blacksmith hammer resting atop anvil + leaning iron tongs
    cv.vline(94, 73, 76, C("cha", 5))
    cv.rect(92, 73, 96, 74, C("steel", 6))

    # Open Shelter Heavy Cedar Posts & Diagonal Knee Braces (x=76..79 & x=102..105)
    for px0 in (76, 102):
        cv.rect(px0, 46, px0 + 3, 87, C("wood", 0))
        cv.vline(px0 + 1, 47, 86, C("cedar", 4))
        cv.vline(px0 + 2, 47, 86, C("cedar", 2))
    # Timber header beam across shelter (y=46..50) + diagonal braces
    cv.rect(76, 46, 105, 50, C("wood", 0))
    cv.hline(77, 104, 47, C("cedar", 4))
    cv.hline(77, 104, 48, C("cedar", 3))
    cv.line(79, 54, 83, 50, C("cedar", 3))
    cv.line(102, 54, 98, 50, C("cedar", 2))

    # Full-width Eaves Fascia Beam under Roof (y=45..47)
    cv.rect(6, 45, 81, 47, C("wood", 0))
    cv.hline(7, 80, 46, C("cedar", 3))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Forged Steel Anvil + Golden-Bronze Horseshoe Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    cv.rect(32, 48, 79, 63, C("wood", 0))
    cv.rect(33, 49, 78, 62, C("cha", 4))
    cv.hline(33, 78, 49, C("cha", 6))
    cv.hline(33, 78, 62, C("wood", 2))
    # Dark riveted iron-slate signboard plate (x=35..76, y=50..61)
    cv.rect(35, 50, 76, 61, C("kuro", 0))
    for y in range(51, 61):
        for x in range(36, 76):
            cv.p(x, y, C("kuro", 2 if (x + y) % 4 == 0 else 1))
    # Corner brass rivets
    for rx, ry in ((36, 51), (75, 51), (36, 60), (75, 60)):
        cv.p(rx, ry, C("yellow", 5))

    # Left Pictogram (x=38..56, y=51..60): Classic Blacksmith Anvil + Forge Spark
    # Spark star above anvil face
    cv.p(49, 51, C("yellow", 5))
    cv.hline(48, 50, 52, C("orange", 5))
    cv.p(49, 52, C("white", 6))
    # Anvil horn (x=38..43) + wide flat face (x=43..55)
    cv.hline(43, 55, 54, C("white", 6))
    cv.hline(40, 55, 55, C("steel", 6))
    cv.hline(38, 42, 56, C("steel", 5))
    cv.hline(43, 54, 56, C("steel", 4))
    # Curved waist (x=44..52, y=57..58)
    cv.rect(45, 57, 51, 58, C("steel", 3))
    cv.p(46, 57, C("steel", 5))
    # Wide stepped foot base (x=42..54, y=59..60)
    cv.hline(43, 53, 59, C("steel", 5))
    cv.hline(42, 54, 60, C("steel", 3))

    # Right Pictogram (x=59..73, y=51..60): Golden-Bronze Lucky Horseshoe (U-upward)
    # Left & right vertical shanks with calkins at top (y=51..57)
    cv.rect(60, 51, 62, 52, C("yellow", 5))
    cv.rect(70, 51, 72, 52, C("yellow", 5))
    for hy in range(52, 58):
        cv.p(60, hy, C("yellow", 5))
        cv.p(61, hy, C("cha", 6 if hy % 2 == 0 else 3))  # nail-hole rhythm
        cv.p(62, hy, C("cha", 5))
        cv.p(70, hy, C("yellow", 5))
        cv.p(71, hy, C("cha", 6 if hy % 2 == 0 else 3))
        cv.p(72, hy, C("cha", 4))
    # Rounded bottom toe arch (y=58..60)
    cv.hline(61, 71, 58, C("yellow", 5))
    cv.hline(62, 70, 59, C("yellow", 5))
    cv.hline(64, 68, 60, C("cha", 5))
    cv.hline(64, 68, 58, C("kuro", 1))  # hollow U center cleanup
    cv.p(63, 57, C("kuro", 1))
    cv.p(69, 57, C("kuro", 1))
    cv.p(65, 59, C("white", 6))

    # ------------------------------------------------------------------
    # D. Left Showcase Window, Quench Barrel & Centered South Smithy Doors (y=50..93)
    # ------------------------------------------------------------------
    # Warm Lit Farm-Tool Display Window on Left Bay (x=10..28, y=52..70)
    cv.rect(10, 52, 28, 70, C("wood", 0))
    cv.rect(11, 53, 27, 69, C("cedar", 4))
    for y in range(54, 69):
        for x in range(12, 27):
            if x == 19 or y == 61:
                cv.p(x, y, C("wood", 1))
            elif y <= 57:
                cv.p(x, y, C("yellow", 5 if abs(x - 19) <= 4 else 4))
            else:
                cv.p(x, y, C("orange", 5 if y <= 64 else 4))
    # Hanging steel sickle & hoe blade silhouettes inside showcase window
    cv.line(14, 56, 17, 59, C("steel", 2))
    cv.p(17, 60, C("steel", 2))
    cv.vline(23, 56, 66, C("wood", 2))
    cv.hline(21, 25, 56, C("steel", 2))
    cv.p(13, 55, C("white", 6))
    # Projecting stone sill
    cv.rect(9, 70, 29, 72, C("stone", 0))
    cv.hline(10, 28, 71, C("stone", 5))

    # Water Quench Barrel & Leaning Farm Pitchfork Outside Left Wall (x=9..28, y=75..90)
    cv.rect(10, 77, 19, 89, C("wood", 0))
    for by in range(78, 89):
        for bx in range(11, 19):
            if by in (80, 86):
                cv.p(bx, by, C("steel", 4 if bx < 15 else 2))
            else:
                cv.p(bx, by, C("cedar", 4 if bx < 15 else 2))
    # Cool blue quench water rim at top of barrel
    cv.hline(11, 18, 77, C("cedar", 5))
    cv.hline(12, 17, 78, C("glass", 5))
    cv.hline(13, 16, 78, C("glass", 6))
    # Leaning 3-tine steel hay/manure fork beside barrel (x=22..26, y=73..89)
    cv.vline(24, 77, 89, C("cha", 5))
    for tx in (22, 24, 26):
        cv.vline(tx, 73, 76, C("steel", 6 if tx == 22 else 5))
    cv.hline(22, 26, 76, C("steel", 4))

    # Centered South Smithy Double Entrance (`x=36..68`, y=64..93)
    cv.rect(36, 64, 68, 88, C("wood", 0))
    cv.rect(37, 65, 67, 87, C("cedar", 4))
    cv.rect(39, 66, 65, 87, C("wood", 1))
    for y in range(67, 88):
        for x in range(40, 65):
            if x == 52:
                cv.p(x, y, C("wood", 0))
            elif 69 <= y <= 74 and (42 <= x <= 49 or 55 <= x <= 62):
                # Warm forge-lit iron-barred door windows
                if x in (45, 58) or y == 71:
                    cv.p(x, y, C("steel", 1))
                else:
                    cv.p(x, y, C("yellow", 5 if y <= 71 else 4))
            elif y in (68, 77, 85):
                # Wrought-iron strap hinges with rivets
                cv.p(x, y, C("steel", 4 if (x % 4 == 0) else 2))
            else:
                cv.p(x, y, C("cedar", 3 if (x % 3 != 0) else 2))
    # Iron ring handles
    cv.rect(49, 79, 50, 81, C("steel", 5))
    cv.rect(54, 79, 55, 81, C("steel", 5))
    # Warm iron lantern beside door (x=70, y=67..73)
    cv.rect(69, 68, 72, 72, C("steel", 0))
    cv.rect(70, 69, 71, 71, C("yellow", 5))

    # 2-Step Heavy Flagstone Threshold (x=33..71, y=88..93)
    cv.rect(34, 88, 70, 90, C("flagstone", 0))
    cv.hline(35, 69, 89, C("flagstone", 5))
    cv.rect(32, 90, 72, 93, C("flagstone", 0))
    cv.hline(33, 71, 91, C("flagstone", 4))
    cv.hline(33, 71, 92, C("pavement", 3))

    # ------------------------------------------------------------------
    # E. Dark Slate 3/4 Gable Roof + Stone Forge Chimney with Ember Flue (y=2..45)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 45, 105, 47, steps=1)

    # Integrated Right-Side Lean-To Slate Shelter Roof (x=78..109, y=16..45)
    for y in range(16, 46):
        t = (y - 16) / 29.0
        rx1 = int(round(103 + t * 6))
        course = (y - 16) // 4
        ry = (y - 16) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(78, rx1 + 1):
            if x == rx1 or y in (16, 45):
                cv.p(x, y, C("ibushi", 0))
            elif x == rx1 - 1 or y == 44:
                cv.p(x, y, C("cedar", 3))
            else:
                sx = (x + stagger) % 6
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("ibushi", 1))
                else:
                    cv.p(x, y, C("ibushi", 3 if ry == 1 else 2))

    # Main 3/4 Dark Slate Workshop Roof Plane (y=7..45, 39px = 40.6% of 96px height)
    for y in range(7, 46):
        t = (y - 7) / 38.0
        rx0 = int(round(10 - t * 7))
        rx1 = int(round(77 + t * 6))
        course = (y - 7) // 4
        ry = (y - 7) % 4
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 45:
                cv.p(x, y, C("ibushi", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 44:
                cv.p(x, y, C("cedar", 4 if x < 48 else 3))
            elif y in (7, 8):
                # Heavy iron-capped slate ridge cresting
                cv.p(x, y, C("ibushi", 6 if (y == 7 and x % 4 != 0) else 4))
            else:
                sx = (x + stagger) % 7
                n = _hnoise(x // 7 + course, course, 53)
                sun = 1 if (x < 46 and y < 28) else (0 if x < 66 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("ibushi", max(1, 2 + min(0, sun))))
                else:
                    tone = max(2, min(6, 4 + sun + (1 if ry == 1 else 0) + (1 if n % 7 == 0 else 0)))
                    use_r = "kawara" if (n % 4 == 0) else "ibushi"
                    cv.p(x, y, C(use_r, tone))

    # Subtle country moss tufts near cool lower eaves corners
    for mx, my, mt in ((6, 42, 4), (7, 43, 3), (8, 42, 5), (78, 42, 4), (79, 43, 3)):
        cv.p(mx, my, C("moss", mt))

    # Heavy River-Stone Forge Chimney with Glowing Ember Flue (x=13..27, y=2..34)
    cv.rect(13, 6, 27, 34, C("stone", 0))
    for y in range(7, 34):
        cy = (y - 7) // 4
        ry = (y - 7) % 4
        stagger = 3 if (cy % 2 == 1) else 0
        for x in range(14, 27):
            if ry == 0 or ((x + stagger) % 6 == 0):
                cv.p(x, y, C("stone", 2))
            else:
                cv.p(x, y, C("stone" if (x + cy) % 2 == 0 else "flagstone", 5 if x < 21 else 3))
    # Stepped stone chimney cap (x=11..29, y=5..8)
    cv.rect(11, 5, 29, 8, C("stone", 0))
    cv.hline(12, 28, 6, C("stone", 6))
    cv.hline(12, 28, 7, C("stone", 4))
    # Glowing Ember Flue Mouth & Rising Sparks at Top (x=15..25, y=1..5)
    cv.rect(15, 3, 25, 5, C("kuro", 0))
    cv.hline(16, 24, 4, C("red", 4))
    cv.hline(17, 23, 4, C("orange", 5))
    cv.hline(19, 21, 4, C("yellow", 5))
    cv.hline(17, 23, 3, C("red", 3))
    cv.hline(19, 21, 3, C("orange", 5))
    # Ember sparks + warm hearth smoke wisps
    for sx, sy, sr, si in (
        (18, 2, "orange", 5),
        (21, 1, "yellow", 5),
        (23, 2, "red", 4),
        (24, 1, "concrete", 5),
        (26, 1, "concrete", 6),
    ):
        cv.p(sx, sy, C(sr, si))

    return cv


# ==============================================================================
# 2. Country Animal Vet Clinic — `fm-f18-bld-animal-vet-clinic.png` (6x6 = 96x96px)
# ==============================================================================
def build_animal_vet_clinic() -> Canvas:
    """6x6 tiles (96x96px): Fresh mint-teal scalloped shingle 3/4 roof (y=6..45, 41.7%
    height) with sunlit dormer skylight, clean cream clapboard walls, gentle cleated
    cedar pet/livestock ramp porch, centered south Dutch clinic door, and Mode-1
    Emerald-Green Cross (`green[4]`) + Paw-Heart Pictogram fascia (`signSlot`: dx=1,
    dy=3, w=4, h=1 -> x=16..79, y=48..63). ZERO red-on-white anywhere!
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Clean River-Stone Plinth (y=87..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 5, 90, 91, 95)
    draw_ground_shadow(cv, 16, 91, 66, 95)

    cv.rect(6, 86, 89, 91, C("stone", 0))
    for x in range(7, 89):
        cv.p(x, 87, C("stone", 6 if x % 8 != 0 else 3))
        cv.p(x, 88, C("stone", 4 if (x + 4) % 8 != 0 else 2))
        cv.p(x, 89, C("flagstone", 3))
        cv.p(x, 90, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Clean Cream Clapboard Clinic Facade & White Corner Pilasters (y=45..87)
    # ------------------------------------------------------------------
    draw_clapboard_wall(
        cv, 6, 45, 89, 87, ramp="cream", alt_ramp="white", board_h=4, seed=29
    )

    # Crisp white-painted corner trim boards & eaves molding
    for px0 in (6, 86):
        cv.rect(px0, 45, px0 + 3, 87, C("coolwhite", 0))
        cv.vline(px0 + 1, 46, 86, C("white", 6))
        cv.vline(px0 + 2, 46, 86, C("coolwhite", 4))
    cv.rect(6, 45, 89, 47, C("coolwhite", 0))
    cv.hline(7, 88, 46, C("white", 6))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    EMERALD GREEN CROSS (`green[3..5]`) + PAW-HEART Pictogram — ZERO TEXT, ZERO RED!
    # ------------------------------------------------------------------
    cv.rect(16, 48, 79, 63, C("cedar", 0))
    cv.rect(17, 49, 78, 62, C("cedar", 5))
    cv.hline(17, 78, 49, C("cedar", 6))
    cv.hline(17, 78, 62, C("cedar", 3))
    # Deep botanical pine-slate backing plate so emerald & gold-cream emblems pop cleanly
    cv.rect(19, 50, 76, 61, C("foliage", 0))
    for y in range(51, 61):
        for x in range(20, 76):
            cv.p(x, y, C("midori", 1 if (x + y) % 3 != 0 else 2))
    # Inner mint-teal pinstripe & corner studs
    for sx, sy in ((20, 51), (75, 51), (20, 60), (75, 60)):
        cv.p(sx, sy, C("teal", 5))

    # Left Emblem (x=24..36, y=50..61): Bold Symmetric Emerald-Green Cross (`green[3..5]` & `teal[4..5]`)
    # Vertical bar x=28..32, y=51..60 (5x10); Horizontal bar x=25..35, y=53..57 (11x5)
    for y in range(51, 61):
        for x in range(25, 36):
            in_v = 28 <= x <= 32 and 51 <= y <= 60
            in_h = 25 <= x <= 35 and 53 <= y <= 57
            if not (in_v or in_h):
                continue
            on_top = (in_v and y == 51) or (in_h and y == 53 and not (28 <= x <= 32))
            on_left = (in_h and x == 25) or (in_v and x == 28 and not (53 <= y <= 57))
            on_bot = (in_v and y == 60) or (in_h and y == 57 and not (28 <= x <= 32))
            on_right = (in_h and x == 35) or (in_v and x == 32 and not (53 <= y <= 57))
            if on_top or on_left:
                cv.p(x, y, C("green", 5))
            elif on_bot or on_right:
                cv.p(x, y, C("teal", 3))
            elif 29 <= x <= 31 and 54 <= y <= 56:
                cv.p(x, y, C("green", 5) if (x == 29 and y == 54) else C("green", 4))
            else:
                cv.p(x, y, C("green", 4))

    # Subtle mint leaf divider dot at x=41..42, y=55..56
    cv.rect(41, 55, 42, 56, C("teal", 5))

    # Right Emblem (x=47..71, y=50..60): Warm Golden-Cream Paw-Heart cradled by Mint Leaves
    # Gentle emerald leaf sprigs flanking bottom of paw-heart
    for lx, ly in ((47, 58), (48, 59), (49, 59), (71, 58), (70, 59), (69, 59)):
        cv.p(lx, ly, C("green", 4))
    cv.p(48, 58, C("teal", 5))
    cv.p(70, 58, C("teal", 5))

    # 4 Rounded Toe-Beans Arcing Above with Clean 1px Separation from Heart Pad
    toe_beans = [
        (50, 53, 51, 54),  # outer-left toe
        (54, 50, 56, 52),  # inner-left toe
        (62, 50, 64, 52),  # inner-right toe
        (67, 53, 68, 54),  # outer-right toe
    ]
    for bx0, by0, bx1, by1 in toe_beans:
        cv.rect(bx0, by0, bx1, by1, C("yellow", 5))
        cv.p(bx0, by0, C("white", 6))

    # Central Heart-Shaped Paw Pad (center x=59, y=54..60)
    heart_rows = [
        (54, [(55, 57), (61, 63)]),
        (55, [(54, 58), (60, 64)]),
        (56, [(54, 64)]),
        (57, [(55, 63)]),
        (58, [(56, 62)]),
        (59, [(57, 61)]),
        (60, [(58, 60)]),
    ]
    for hy, spans in heart_rows:
        for hx0, hx1 in spans:
            for hx in range(hx0, hx1 + 1):
                if hy <= 55 and hx <= 58:
                    cv.p(hx, hy, C("white", 6) if hx in (56, 57) and hy == 55 else C("yellow", 5))
                elif hy >= 59 or hx == hx1:
                    cv.p(hx, hy, C("orange", 4))
                else:
                    cv.p(hx, hy, C("yellow", 5 if hy <= 57 else 4))

    # ------------------------------------------------------------------
    # D. Warm Clinic Windows, Centered South Door & Cleated Pet Ramp Porch (y=64..94)
    # ------------------------------------------------------------------
    def draw_clinic_window(wx0: int, wx1: int, is_left: bool) -> None:
        cv.rect(wx0, 65, wx1, 80, C("coolwhite", 0))
        cv.rect(wx0 + 1, 66, wx1 - 1, 79, C("white", 6))
        mid = (wx0 + wx1) // 2
        for y in range(67, 79):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid or y == 72:
                    cv.p(x, y, C("white", 5))
                elif y <= 70:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("orange", 5 if y <= 75 else 4))
        # Cute interior details (apothecaries/herbs in teal & lamb/puppy silhouette)
        if is_left:
            cv.rect(wx0 + 4, 74, wx0 + 7, 77, C("cream", 6))
            cv.p(wx0 + 8, 75, C("wood", 3))
        else:
            cv.rect(wx0 + 4, 74, wx0 + 6, 77, C("teal", 4))
            cv.rect(wx0 + 11, 73, wx0 + 13, 77, C("blue", 4))
        cv.p(wx0 + 3, 68, C("white", 6))
        # Mint-teal wooden flowerbox under window (y=79..84)
        cv.rect(wx0 - 1, 79, wx1 + 1, 84, C("teal", 0))
        cv.rect(wx0, 80, wx1, 83, C("teal", 4))
        cv.hline(wx0, wx1, 80, C("teal", 5))
        for fx in range(wx0 + 1, wx1, 2):
            cv.p(fx, 78, C("foliage", 5))
            cv.p(fx + 1, 79, C("foliage", 4))
            if fx % 4 == 0:
                cv.p(fx, 77, C("yellow", 5))
            elif fx % 6 == 0:
                cv.p(fx, 77, C("blue", 5))

    draw_clinic_window(11, 29, True)
    draw_clinic_window(66, 84, False)

    # Centered South Vet Clinic Entrance (`x=36..59`, y=64..88)
    cv.rect(36, 64, 59, 87, C("coolwhite", 0))
    cv.rect(37, 65, 58, 86, C("white", 6))
    cv.rect(39, 66, 56, 86, C("teal", 0))
    # Mint-glass transom window (y=67..70)
    for y in range(67, 71):
        for x in range(40, 56):
            if x in (45, 50) or y == 70:
                cv.p(x, y, C("white", 5))
            else:
                cv.p(x, y, C("glass", 6 if y <= 68 else 5))
    # Friendly Dutch clinic door in mint-teal & warm cedar with sunlit upper pane
    for y in range(71, 87):
        for x in range(40, 56):
            if y == 78:
                cv.p(x, y, C("teal", 0))  # Dutch half-door split
            elif 72 <= y <= 76 and 43 <= x <= 52:
                cv.p(x, y, C("yellow", 5 if y <= 74 else 4))
            elif 80 <= y <= 84 and (42 <= x <= 46 or 49 <= x <= 53):
                cv.p(x, y, C("teal", 5))
            else:
                cv.p(x, y, C("teal", 4 if x < 48 else 3))
    cv.rect(52, 79, 53, 80, C("yellow", 5))  # brass latch

    # Gentle Cedar Pet & Livestock Ramp Porch (`x=15..64`, y=86..94)
    # Central porch landing deck in front of door (x=35..61, y=86..91)
    cv.rect(35, 86, 61, 91, C("cedar", 0))
    cv.hline(36, 60, 87, C("cedar", 6))
    cv.hline(36, 60, 88, C("cedar", 5))
    # Right-side 2 neat stone steps down (x=48..63, y=89..93)
    cv.rect(47, 89, 63, 91, C("stone", 0))
    cv.hline(48, 62, 90, C("stone", 5))
    cv.rect(47, 91, 64, 93, C("stone", 0))
    cv.hline(48, 63, 92, C("stone", 4))
    # Sloping Non-Slip Cedar Pet Ramp to Left (`x=16..36`, sloping from y=91..93 up to y=87..89)
    for x in range(16, 37):
        t = (x - 16) / 20.0  # 0 at bottom-left, 1 at top landing
        ry_top = int(round(91 - t * 4))
        ry_bot = ry_top + 3
        cv.vline(x, ry_top - 1, ry_bot, C("cedar", 0))
        # Non-slip wooden traction cleats every 4px
        is_cleat = (x - 18) % 4 == 0
        cv.p(x, ry_top, C("white", 6) if is_cleat else C("cedar", 6))
        cv.p(x, ry_top + 1, C("cedar", 4 if is_cleat else 5))
        cv.p(x, ry_top + 2, C("cedar", 3))
        # Low white safety handrail along back of pet ramp
        rail_y = ry_top - 4
        if x in (17, 26, 35):
            cv.vline(x, rail_y, ry_top - 1, C("white", 5))
        cv.p(x, rail_y, C("white", 6))
        cv.p(x, rail_y - 1, C("coolwhite", 1))

    # Clean ceramic pet water bowl & woven hay basket on right porch side (x=68..83, y=85..91)
    cv.rect(68, 88, 74, 91, C("teal", 0))
    cv.hline(69, 73, 89, C("glass", 6))
    cv.hline(69, 73, 90, C("teal", 5))
    cv.rect(76, 85, 84, 91, C("straw", 0))
    cv.rect(77, 86, 83, 90, C("straw", 4))
    cv.hline(77, 83, 86, C("yellow", 5))

    # ------------------------------------------------------------------
    # E. Mint-Teal Scalloped Shingle 3/4 Roof + Sunlit Dormer Skylight (y=3..45)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 45, 89, 46, steps=1)

    # Main 3/4 Mint-Teal Shingle Roof Plane (y=7..45, 39px = 40.6% of 96px height)
    for y in range(7, 46):
        t = (y - 7) / 38.0
        rx0 = int(round(10 - t * 7))
        rx1 = int(round(85 + t * 7))
        course = (y - 7) // 4
        ry = (y - 7) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 45:
                cv.p(x, y, C("teal", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 44:
                # Crisp white farmhouse bargeboard & eaves trim
                cv.p(x, y, C("white", 6 if x < 54 else 5))
            elif y in (7, 8):
                # Mint-copper & white ridge cap
                cv.p(x, y, C("teal", 5 if y == 7 else 4))
            else:
                sx = (x + stagger) % 6
                n = _hnoise(x // 6 + course, course, 67)
                sun = 1 if (x < 48 and y < 27) else (0 if x < 70 else -1)
                if ry == 3 or (ry == 2 and sx in (0, 5)):
                    # Scalloped fish-scale shingle shadow curve
                    cv.p(x, y, C("teal", max(1, 2 + min(0, sun))))
                else:
                    tone = max(2, min(5, 3 + sun + (1 if ry == 0 else 0) + (1 if n % 6 == 0 else 0)))
                    use_r = "foliage" if (n % 5 == 0 and tone >= 4) else "teal"
                    cv.p(x, y, C(use_r, tone))

    # Charming Centered Rooftop Clinic Dormer / Ventilator Cupola (x=35..60, y=3..27)
    d_mid = 47.5
    for y in range(6, 28):
        half = min(12, 2 + int((y - 6) * 0.85))
        gx0, gx1 = int(48 - half), int(47 + half)
        for x in range(gx0, gx1 + 1):
            dist_e = min(x - gx0, gx1 - x)
            if dist_e == 0 or y == 27:
                cv.p(x, y, C("teal", 0))
            elif dist_e <= 2 and y < 23:
                cv.p(x, y, C("white", 6 if x < d_mid else 5))
            else:
                cv.p(x, y, C("cream", 6 if x < d_mid else 5))
    # Arched warm sunlit dormer window (x=42..53, y=14..25)
    for y in range(14, 26):
        for x in range(42, 54):
            if y < 17 and abs(x - d_mid) > 5.5 - (17 - y):
                continue
            if x in (42, 53) or y in (14, 25):
                cv.p(x, y, C("teal", 1))
            elif x in (47, 48) or y == 19:
                cv.p(x, y, C("white", 6))
            else:
                cv.p(x, y, C("yellow", 5 if y <= 19 else 4))
    # Little brass finial & emerald leaf vane on dormer peak (x=47..48, y=3..6)
    cv.rect(47, 3, 48, 6, C("yellow", 5))
    cv.hline(46, 50, 4, C("teal", 5))

    return cv


# ==============================================================================
# 3. Town Grange Hall — `fm-f18-bld-town-grange-hall.png` (8x7 = 128x112px)
# ==============================================================================
def build_town_grange_hall() -> Canvas:
    """8x7 tiles (128x112px): Grand cedar-and-stone civic gable hall with main 3/4
    cedar-and-slate roof (y=13..56, 39.3% of height) crowned by a rooftop belfry clock
    cupola (y=2..34), 4 harvest-garlanded stone-and-cedar columns, warm arched banquet
    windows, south civic double doors, and Mode-1 Golden Bell + Harvest Star Pictogram
    fascia (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79).
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Wide Civic Stone Stylobate (y=101..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 5, 105, 123, 111)
    draw_ground_shadow(cv, 36, 107, 92, 111)

    for step_i, (sx0, sx1, sy0, sy1) in enumerate(
        [(7, 120, 101, 104), (6, 121, 104, 107)]
    ):
        cv.rect(sx0, sy0, sx1, sy1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, C("stone", 6 - step_i))
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 2, C("flagstone", 4 - step_i))

    # ------------------------------------------------------------------
    # B. Carved River-Stone & Cedar Hall Body + Harvest Frieze (y=56..102)
    # ------------------------------------------------------------------
    draw_river_stone_wall(
        cv, 8, 56, 119, 102, ramp="stone", alt_ramp="coolwhite", course_h=6, block_w=11, seed=73
    )

    # Warm cedar entablature & festive harvest garland frieze under eaves (y=56..63)
    cv.rect(7, 56, 120, 63, C("wood", 0))
    cv.hline(8, 119, 57, C("cedar", 6))
    cv.hline(8, 119, 58, C("cedar", 4))
    cv.hline(8, 119, 59, C("cha", 5))
    cv.hline(8, 119, 60, C("cedar", 3))
    cv.hline(8, 119, 61, C("stone", 5))
    cv.hline(8, 119, 62, C("coolwhite", 5))
    # Scalloped evergreen & golden harvest swags draped along frieze (strictly within x=11..116)
    for gx in range(11, 104, 18):
        for dx in range(15):
            gy = 59 + int(round(math.sin(dx / 14.0 * math.pi) * 2.2))
            cv.p(gx + dx, gy, C("foliage", 5 if dx % 2 == 0 else 4))
            cv.p(gx + dx, gy + 1, C("foliage", 3))
        cv.rect(gx, 58, gx + 1, 59, C("yellow", 5))
        cv.rect(gx + 14, 58, gx + 15, 59, C("orange", 5))

    # Tall Arched Warm-Lit Grange Assembly Windows in Left & Right Bays (x=15..26 & x=101..112, y=67..96)
    def draw_grange_window(wx0: int, wx1: int) -> None:
        mid = (wx0 + wx1) * 0.5
        for y in range(66, 97):
            for x in range(wx0 - 1, wx1 + 2):
                if y < 72 and abs(x - mid) > (wx1 - wx0) * 0.5 + 1.2 - (72 - y) * 0.65:
                    continue
                if x in (wx0 - 1, wx1 + 1) or y in (66, 96):
                    cv.p(x, y, C("wood", 0))
                elif x in (wx0, wx1) or y == 67:
                    cv.p(x, y, C("cedar", 5))
                else:
                    if int(abs(x - mid)) == 0 or y in (75, 85):
                        cv.p(x, y, C("wood", 1))
                    elif y <= 73:
                        # Golden chandelier glow in upper arch
                        cv.p(x, y, C("white", 6) if (abs(x - mid) < 1.5 and y == 70) else C("yellow", 5))
                    elif y >= 90:
                        # Harvest banquet table & autumn centerpiece silhouette
                        cv.p(x, y, C("cedar", 3) if y >= 92 else C("orange", 5 if x % 3 == 0 else 4))
                    else:
                        cv.p(x, y, C("yellow", 5 if y <= 81 else 4))
        cv.rect(wx0 - 2, 96, wx1 + 2, 98, C("stone", 0))
        cv.hline(wx0 - 1, wx1 + 1, 97, C("coolwhite", 5))

    draw_grange_window(16, 25)
    draw_grange_window(102, 111)

    # 6 Garlanded Cedar-and-Stone Civic Columns:
    # 4 full-height outer columns (x=8, 27, 96, 115; y=63..101) + 2 portal columns below fascia (x=41, 82; y=80..101)
    def draw_garlanded_column(cx0: int, cy0: int, cy1: int) -> None:
        cx1 = cx0 + 4  # 5px wide column
        # Carved stone capital
        cv.rect(cx0 - 1, cy0, cx1 + 1, cy0 + 2, C("stone", 0))
        cv.hline(cx0, cx1, cy0 + 1, C("coolwhite", 6))
        # Cedar-and-ashlar shaft wrapped with spiraling emerald harvest garland
        for y in range(cy0 + 3, cy1 - 2):
            spiral_x = cx0 + 1 + ((y - cy0) // 2) % 3
            for dx in range(5):
                x = cx0 + dx
                if dx in (0, 4):
                    cv.p(x, y, C("wood", 0))
                elif x == spiral_x or (dx == 2 and (y - cy0) % 6 in (2, 3)):
                    # Spiraling evergreen vine + harvest berry/blossom accent
                    if (y - cy0) % 6 == 2 and dx == 2:
                        cv.p(x, y, C("yellow", 5) if (y % 12 < 6) else C("orange", 5))
                    else:
                        cv.p(x, y, C("foliage", 5 if dx == 1 else 4))
                else:
                    cv.p(x, y, C("cedar", 6 if dx == 1 else (5 if dx == 2 else 3)))
        # Stone plinth base
        cv.rect(cx0 - 1, cy1 - 2, cx1 + 1, cy1, C("stone", 0))
        cv.hline(cx0, cx1, cy1 - 1, C("stone", 5))

    for col_x in (8, 27, 96, 115):
        draw_garlanded_column(col_x, 63, 101)
    for col_x in (40, 83):
        draw_garlanded_column(col_x, 80, 101)

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Golden Town Bell + Radiant Harvest Star Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    cv.rect(32, 64, 95, 79, C("wood", 0))
    cv.rect(33, 65, 94, 78, C("cha", 5))
    cv.hline(33, 94, 65, C("yellow", 5))
    cv.hline(33, 94, 78, C("cha", 3))
    # Deep royal-indigo civic plaque (x=35..92, y=66..77)
    cv.rect(35, 66, 92, 77, C("navy", 0))
    for y in range(67, 77):
        for x in range(36, 92):
            cv.p(x, y, C("navy", 2 if abs(x - 63.5) < 15 else (1 if (x + y) % 3 == 0 else 0)))
    for rx, ry in ((36, 67), (91, 67), (36, 76), (91, 76)):
        cv.p(rx, ry, C("yellow", 5))

    # Left Emblem (x=40..57, y=66..77): Gleaming Golden Town Bell + Chime Arcs
    bcx = 49
    # Wooden/brass bell yoke at top (y=67)
    cv.hline(bcx - 2, bcx + 2, 67, C("cha", 5))
    cv.p(bcx, 66, C("yellow", 5))
    # Flared golden bell body (y=68..74)
    bell_spans = [
        (68, 2),
        (69, 3),
        (70, 3),
        (71, 4),
        (72, 4),
        (73, 5),
        (74, 6),
    ]
    for by, half_w in bell_spans:
        for bx in range(bcx - half_w, bcx + half_w + 1):
            if bx <= bcx - half_w + 1:
                cv.p(bx, by, C("white", 6) if by in (69, 70) else C("yellow", 5))
            elif bx >= bcx + half_w - 1 or by == 74:
                cv.p(bx, by, C("cha", 6 if by < 74 else 5))
            else:
                cv.p(bx, by, C("yellow", 5 if by < 73 else 4))
    # Golden clapper ball at y=75..76 + left/right chime arcs
    cv.rect(bcx - 1, 75, bcx + 1, 76, C("yellow", 5))
    for ay in (69, 70, 71, 72):
        cv.p(40 if ay in (70, 71) else 41, ay, C("yellow", 4))
        cv.p(58 if ay in (70, 71) else 57, ay, C("yellow", 4))

    # Center emerald diamond divider (x=62..64, y=70..73)
    cv.p(63, 70, C("foliage", 6))
    cv.hline(62, 64, 71, C("foliage", 5))
    cv.hline(62, 64, 72, C("foliage", 4))
    cv.p(63, 73, C("foliage", 3))

    # Right Emblem (x=68..88, y=66..77): 8-Point Harvest Barn Star + Golden Wheat Plumes
    scx, scy = 78, 71
    # Curved golden wheat ears cradling star sides (x=68..71 and x=85..88)
    for wy, lwx in ((74, 71), (73, 70), (72, 69), (71, 69), (70, 70), (69, 71)):
        cv.p(lwx, wy, C("straw", 5))
        cv.p(lwx + 1, wy, C("yellow", 4))
        rwx = 2 * scx - lwx
        cv.p(rwx, wy, C("straw", 5))
        cv.p(rwx - 1, wy, C("yellow", 4))
    # Crisp 8-point faceted harvest star centered at (78, 71)
    cv.vline(scx, 66, 76, C("yellow", 5))
    cv.hline(scx - 5, scx + 5, scy, C("yellow", 5))
    for d in range(-3, 4):
        cv.p(scx + d, scy + d, C("cha", 6))
        cv.p(scx + d, scy - d, C("cha", 6))
    cv.rect(scx - 2, scy - 2, scx + 2, scy + 2, C("yellow", 5))
    cv.rect(scx - 1, scy - 1, scx + 1, scy + 1, C("white", 6))

    # ------------------------------------------------------------------
    # D. Centered South Civic Portal, Plaza Stairs & Harvest Urns (y=80..110)
    # ------------------------------------------------------------------
    cv.rect(47, 80, 80, 101, C("stone", 0))
    cv.rect(48, 81, 79, 100, C("coolwhite", 5))
    cv.rect(50, 82, 77, 100, C("wood", 0))
    # Arched warm fanlight transom (y=83..86)
    for y in range(83, 87):
        for x in range(51, 77):
            if x in (57, 63, 64, 70) or y == 86:
                cv.p(x, y, C("cedar", 5))
            else:
                cv.p(x, y, C("yellow", 5))
    # Carved cedar double civic doors (x=51..76, y=87..100)
    for y in range(87, 101):
        for x in range(51, 77):
            if x in (63, 64):
                cv.p(x, y, C("wood", 0))
            elif (89 <= y <= 93 or 95 <= y <= 98) and (53 <= x <= 60 or 67 <= x <= 74):
                cv.p(x, y, C("cedar", 5 if x < 64 else 4))
            else:
                cv.p(x, y, C("wood", 3 if x < 64 else 2))
    cv.rect(60, 94, 61, 95, C("yellow", 5))
    cv.rect(66, 94, 67, 95, C("yellow", 5))

    # Wide 3-Step Civic Plaza Entrance Stairs (`x=38..89`, y=101..109)
    for sy, sx0, sx1, st in ((102, 42, 85, 6), (105, 39, 88, 5), (108, 37, 90, 4)):
        cv.rect(sx0, sy, sx1, sy + 2, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("stone", st))

    # Harvest pumpkins & noticeboard flanking stairs
    for px_c in (34, 93):
        cv.rect(px_c - 2, 99, px_c + 2, 104, C("aka", 1))
        cv.rect(px_c - 1, 100, px_c + 1, 103, C("orange", 5))
        cv.p(px_c - 2, 101, C("aka", 5))
        cv.p(px_c + 2, 101, C("aka", 4))
        cv.p(px_c, 99, C("foliage", 4))

    # ------------------------------------------------------------------
    # E. Grand Cedar & Slate 3/4 Roof (y=13..56) + Rooftop Belfry Clock Cupola (y=2..36)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 56, 120, 57, steps=1)

    # Main 3/4 Cedar-Shake & Slate-Crested Gable Roof Plane (y=13..56, 44px = 39.3% of 112px)
    for y in range(13, 57):
        t = (y - 13) / 43.0
        rx0 = int(round(13 - t * 9))
        rx1 = int(round(114 + t * 9))
        course = (y - 13) // 4
        ry = (y - 13) % 4
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 56:
                cv.p(x, y, C("wood", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 55:
                cv.p(x, y, C("coolwhite", 6 if x < 72 else 5))
            elif y in (13, 14):
                # Copper-verdigris & cedar ridge crest
                cv.p(x, y, C("teal", 5 if y == 13 else 3))
            else:
                sx = (x + stagger) % 7
                n = _hnoise(x // 7 + course, course, 91)
                sun = 1 if (x < 64 and y < 36) else (0 if x < 92 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("cedar", max(1, 2 + min(0, sun))))
                else:
                    tone = max(2, min(6, 4 + sun + (1 if ry == 1 else 0) + (1 if n % 6 == 0 else 0)))
                    use_r = "cha" if (n % 4 == 0 and tone <= 6) else "cedar"
                    cv.p(x, y, C(use_r, tone))

    # Central Projecting Clock Pediment & Rooftop Belfry Cupola (`x=46..81`, y=2..47)
    # 1) Golden spire finial + stepped copper-teal belfry cap (y=2..11)
    cv.vline(63, 2, 4, C("yellow", 5))
    cv.vline(64, 2, 4, C("cha", 6))
    cv.hline(61, 66, 3, C("yellow", 5))
    for y in range(5, 12):
        half = 3 + int((y - 5) * 1.55)
        for x in range(64 - half, 64 + half):
            if x in (64 - half, 63 + half) or y == 11:
                cv.p(x, y, C("teal", 0))
            else:
                cv.p(x, y, C("teal", 5 if x < 64 else 4))

    # 2) Open Cedar Belfry Arch Housing Full Hanging Golden Bell (`x=53..74`, y=12..23)
    cv.rect(53, 12, 74, 23, C("wood", 0))
    for y in range(13, 22):
        for x in range(54, 74):
            if x in (54, 55, 72, 73):
                cv.p(x, y, C("white", 6 if x < 64 else 5))
            elif 58 <= x <= 69:
                # Open belfry arch + flared golden town bell & clapper inside
                if 14 <= y <= 19 and abs(x - 63.5) <= 1.2 + (y - 14) * 0.55:
                    cv.p(x, y, C("white", 6) if (x <= 62 and y <= 16) else C("yellow", 5 if x <= 64 else 4))
                elif y == 20 and x in (63, 64):
                    cv.p(x, y, C("cha", 6))
                else:
                    cv.p(x, y, C("kuro", 1))
            else:
                cv.p(x, y, C("cedar", 4))
    cv.hline(53, 74, 22, C("white", 6))

    # 3) Front Gable Clock Pediment cleanly below belfry sill (`x=46..81`, y=24..47)
    for y in range(24, 48):
        half = min(17, 5 + int((y - 24) * 0.72))
        gx0, gx1 = 64 - half, 63 + half
        for x in range(gx0, gx1 + 1):
            dist_e = min(x - gx0, gx1 - x)
            if dist_e == 0 or y in (24, 47):
                cv.p(x, y, C("wood", 0))
            elif dist_e <= 2 and y < 43:
                cv.p(x, y, C("white", 6 if x < 64 else 5))
            else:
                cv.p(x, y, C("stone", 5 if x < 64 else 4))

    # Crisp Circular Town Clock Dial on Pediment (`cx=63.5, cy=36.5, r=6.2`)
    for y in range(29, 45):
        for x in range(56, 72):
            d = math.hypot(x - 63.5, y - 36.5)
            if 5.2 <= d <= 6.4:
                cv.p(x, y, C("yellow", 5 if (x < 64 and y < 37) else 4))
            elif d < 5.2:
                cv.p(x, y, C("white", 6 if y <= 37 else 5))
    # Clock hands at 10:10 + cardinal brass ticks
    cv.line(63, 36, 60, 34, C("ink", 1))
    cv.line(64, 36, 67, 33, C("ink", 1))
    cv.p(63, 32, C("cha", 5))
    cv.p(63, 41, C("cha", 5))
    cv.p(59, 36, C("cha", 5))
    cv.p(68, 36, C("cha", 5))

    return cv


# ==============================================================================
# 4. Horse Riding Stable — `fm-f18-bld-horse-riding-stable.png` (8x6 = 128x96px)
# ==============================================================================
def build_horse_riding_stable() -> Canvas:
    """8x6 tiles (128x96px): Warm cedar-shake 3/4 roof (y=7..45, 40.6% height) with
    central hayloft dormer + protruding wooden hoist beam & golden hay bales, twin
    symmetrical Dutch half-doors forming the south stable entrance, warm stall windows,
    water trough & hitching rail, and Mode-1 Horseshoe + Leather Saddle Pictogram
    fascia (`signSlot`: dx=2, dy=3, w=4, h=1 -> x=32..95, y=48..63).
    """
    cv = Canvas(128, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Country River-Stone Foundation (y=87..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 90, 124, 95)
    draw_ground_shadow(cv, 35, 91, 93, 95)

    cv.rect(6, 86, 121, 91, C("stone", 0))
    for x in range(7, 121):
        cv.p(x, 87, C("stone", 5 if x % 9 != 0 else 2))
        cv.p(x, 88, C("flagstone", 4 if (x + 4) % 9 != 0 else 2))
        cv.p(x, 89, C("flagstone", 3))
        cv.p(x, 90, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Warm Vertical Cedar Board-and-Batten Stable Walls & White Trim (y=45..87)
    # ------------------------------------------------------------------
    cv.rect(6, 45, 121, 87, C("wood", 0))
    for y in range(46, 87):
        for x in range(7, 121):
            batten = (x % 4 == 0)
            sun = 1 if x < 68 else (0 if x < 104 else -1)
            if batten:
                cv.p(x, y, C("floorwood", max(1, 2 + min(0, sun))))
            else:
                n = _hnoise(x // 4, y // 8, 107)
                tone = max(2, min(5, 4 + sun + (1 if n % 6 == 0 else 0)))
                cv.p(x, y, C("cedar" if x % 8 < 4 else "floorwood", tone))

    # Crisp cream-white vertical farmhouse timber posts & eaves beam
    for px0 in (6, 30, 95, 118):
        cv.rect(px0, 45, px0 + 3, 87, C("coolwhite", 0))
        cv.vline(px0 + 1, 46, 86, C("white", 6))
        cv.vline(px0 + 2, 46, 86, C("cream", 5))
    cv.rect(6, 45, 121, 47, C("coolwhite", 0))
    cv.hline(7, 120, 46, C("white", 6))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=3, w=4, h=1 -> x=32..95, y=48..63)
    #    Lucky Golden Horseshoe + Leather Riding Saddle Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    cv.rect(32, 48, 95, 63, C("wood", 0))
    cv.rect(33, 49, 94, 62, C("cha", 5))
    cv.hline(33, 94, 49, C("yellow", 5))
    cv.hline(33, 94, 62, C("cha", 3))
    # Deep hunter-green equestrian backing plate (x=35..92, y=50..61)
    cv.rect(35, 50, 92, 61, C("foliage", 0))
    for y in range(51, 61):
        for x in range(36, 92):
            cv.p(x, y, C("midori", 2 if (x + y) % 4 == 0 else 1))
    for rx, ry in ((36, 51), (91, 51), (36, 60), (91, 60)):
        cv.p(rx, ry, C("yellow", 5))

    # Left Emblem (x=40..55, y=50..60): Gleaming Golden-Iron Horseshoe
    cv.rect(41, 51, 43, 52, C("yellow", 5))
    cv.rect(51, 51, 53, 52, C("yellow", 5))
    for hy in range(52, 58):
        cv.p(41, hy, C("white", 6) if hy in (53, 54) else C("yellow", 5))
        cv.p(42, hy, C("cha", 3 if hy % 2 == 1 else 6))
        cv.p(43, hy, C("cha", 5))
        cv.p(51, hy, C("yellow", 5))
        cv.p(52, hy, C("cha", 3 if hy % 2 == 1 else 6))
        cv.p(53, hy, C("cha", 4))
    cv.hline(42, 52, 58, C("yellow", 5))
    cv.hline(43, 51, 59, C("yellow", 5))
    cv.hline(45, 49, 60, C("cha", 5))
    cv.hline(45, 49, 58, C("midori", 1))
    cv.p(44, 57, C("midori", 1))
    cv.p(50, 57, C("midori", 1))
    cv.p(46, 59, C("white", 6))

    # Subtle brass tack rivet divider at x=59..60, y=55..56
    cv.rect(59, 55, 60, 56, C("yellow", 5))

    # Right Emblem (x=64..88, y=50..60): Classic Leather Riding Saddle + Brass Stirrup
    # Cream fleece saddle blanket underneath (x=65..87, y=54..57)
    cv.rect(65, 55, 87, 57, C("straw", 5))
    cv.hline(66, 86, 57, C("cream", 6))
    # Pommel & horn on left-front (x=67..71, y=51..54) + curved seat + high cantle on right (x=81..86, y=52..55)
    cv.rect(68, 51, 70, 53, C("cha", 6))
    cv.p(67, 51, C("yellow", 5))  # saddle horn cap
    cv.rect(81, 52, 85, 54, C("cha", 6))
    cv.hline(68, 85, 54, C("cha", 5))
    cv.hline(71, 81, 53, C("cha", 6))  # scooped leather seat
    # Contoured leather fender / skirt flap hanging in center (x=71..81, y=55..58)
    cv.rect(71, 55, 81, 58, C("cha", 5))
    cv.hline(72, 80, 55, C("cha", 6))
    cv.hline(72, 80, 58, C("cha", 3))
    # Hanging leather strap & gleaming brass stirrup iron at bottom (x=74..78, y=58..60)
    cv.vline(76, 57, 59, C("cha", 3))
    cv.hline(74, 78, 60, C("yellow", 5))
    cv.p(74, 59, C("yellow", 5))
    cv.p(78, 59, C("yellow", 5))

    # ------------------------------------------------------------------
    # D. Twin Symmetrical Dutch Half-Doors (South Portal) + Stall Windows & Props (y=64..93)
    # ------------------------------------------------------------------
    # Outer Left & Right Warm-Lit Stall Windows (`x=12..27` & `x=100..115`, y=65..78)
    def draw_stall_window(wx0: int, wx1: int) -> None:
        cv.rect(wx0, 65, wx1, 78, C("coolwhite", 0))
        cv.rect(wx0 + 1, 66, wx1 - 1, 77, C("white", 6))
        mid = (wx0 + wx1) // 2
        for y in range(67, 77):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid or y == 71:
                    cv.p(x, y, C("white", 5))
                elif y <= 70:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("orange", 5 if y <= 74 else 4))
        cv.p(wx0 + 3, 68, C("white", 6))
        cv.rect(wx0 - 1, 78, wx1 + 1, 79, C("coolwhite", 0))
        cv.hline(wx0, wx1, 78, C("white", 6))

    draw_stall_window(12, 27)
    draw_stall_window(100, 115)

    # Left Yard Props: Brimming Cedar Water Trough + Tied Hay Bale (x=9..29, y=80..91)
    cv.rect(9, 83, 22, 90, C("wood", 0))
    cv.rect(10, 85, 21, 89, C("cedar", 4))
    cv.hline(10, 21, 84, C("glass", 6))
    cv.hline(11, 20, 85, C("glass", 5))
    cv.rect(23, 81, 30, 90, C("straw", 0))
    cv.rect(24, 82, 29, 89, C("straw", 4))
    cv.hline(24, 29, 82, C("yellow", 5))
    cv.vline(26, 82, 89, C("cha", 4))

    # Right Yard Props: Cedar Hitching Rail + Hanging Saddle Blanket (x=98..119, y=80..91)
    for hx in (99, 117):
        cv.rect(hx, 79, hx + 2, 90, C("wood", 0))
        cv.vline(hx + 1, 80, 89, C("cedar", 5))
    cv.rect(98, 81, 119, 83, C("wood", 0))
    cv.hline(99, 118, 82, C("cedar", 6))
    # Colorful woven riding blanket draped over hitching rail (x=104..111, y=81..87)
    cv.rect(104, 81, 111, 87, C("teal", 4))
    cv.hline(104, 111, 83, C("yellow", 5))
    cv.hline(104, 111, 86, C("teal", 3))

    # Centered South Entrance Bay: Twin Dutch Half-Doors (`x=36..91`, y=64..93)
    # Framing white surround & central lantern-post divider (`x=62..65`)
    cv.rect(36, 64, 91, 89, C("coolwhite", 0))
    cv.rect(37, 65, 90, 88, C("white", 6))

    def draw_dutch_half_door(dx0: int, dx1: int, upper_ajar: bool) -> None:
        cv.rect(dx0, 66, dx1, 88, C("wood", 0))
        # Upper Dutch Half (y=67..76)
        if upper_ajar:
            # Open upper half revealing warm lantern-lit stable stall & fresh golden straw!
            for y in range(67, 77):
                for x in range(dx0 + 1, dx1):
                    if y <= 70:
                        cv.p(x, y, C("yellow", 5 if abs(x - (dx0 + dx1) // 2) <= 4 else 4))
                    elif y <= 74:
                        cv.p(x, y, C("orange", 5 if y <= 72 else 4))
                    else:
                        cv.p(x, y, C("straw", 5))
            # Folded-back upper shutter edge on outer side
            cv.rect(dx0 + 1, 67, dx0 + 4, 76, C("cha", 5))
            cv.vline(dx0 + 4, 67, 76, C("white", 6))
        else:
            # Latched upper Dutch leaf with warm iron-grille stall window
            for y in range(67, 77):
                for x in range(dx0 + 1, dx1):
                    if 69 <= y <= 74 and (dx0 + 3) <= x <= (dx1 - 3):
                        if (x - dx0) % 3 == 0:
                            cv.p(x, y, C("steel", 2))
                        else:
                            cv.p(x, y, C("yellow", 5 if y <= 71 else 4))
                    else:
                        cv.p(x, y, C("aka", 5 if x < (dx0 + dx1) // 2 else 4))
        # Crisp horizontal Dutch split shelf at y=77..78
        cv.hline(dx0, dx1, 77, C("wood", 0))
        cv.hline(dx0 + 1, dx1 - 1, 78, C("white", 6))
        # Lower Dutch Half (y=79..88): Warm barn-russet cedar with crisp white X-cross braces
        w_inner = (dx1 - 1) - (dx0 + 1)
        h_inner = 87 - 79
        for y in range(79, 88):
            ry = (y - 79) / max(1, h_inner)
            x_d1 = (dx0 + 1) + ry * w_inner
            x_d2 = (dx1 - 1) - ry * w_inner
            for x in range(dx0 + 1, dx1):
                if x in (dx0 + 1, dx1 - 1) or y in (79, 87):
                    cv.p(x, y, C("white", 6))
                elif abs(x - x_d1) <= 0.85 or abs(x - x_d2) <= 0.85:
                    cv.p(x, y, C("white", 6))
                else:
                    cv.p(x, y, C("aka", 5 if (x % 2 == 0) else 4))
        # Heavy black-iron Dutch latch
        latch_x = dx1 - 3 if upper_ajar else dx0 + 2
        cv.rect(latch_x, 80, latch_x + 1, 82, C("steel", 1))

    # Left Dutch Half-Door (x=39..60, upper ajar) & Right Dutch Half-Door (x=67..88, latched)
    draw_dutch_half_door(39, 60, upper_ajar=True)
    draw_dutch_half_door(67, 88, upper_ajar=False)

    # Central Cedar Pillar with Warm Brass Stable Lantern (`x=61..66`, y=66..88)
    cv.rect(61, 65, 66, 88, C("wood", 0))
    cv.rect(62, 66, 65, 87, C("cedar", 5))
    cv.rect(62, 70, 65, 74, C("steel", 0))
    cv.rect(63, 71, 64, 73, C("yellow", 5))

    # Wide Cobblestone Stable Threshold Ramp (`x=34..93`, y=89..93)
    cv.rect(35, 89, 92, 91, C("flagstone", 0))
    cv.hline(36, 91, 90, C("flagstone", 5))
    cv.rect(33, 91, 94, 93, C("flagstone", 0))
    cv.hline(34, 93, 92, C("flagstone", 4))

    # ------------------------------------------------------------------
    # E. Warm Cedar-Shake 3/4 Roof + Hayloft Dormer Hoist (y=3..45)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 45, 121, 46, steps=1)

    # Main 3/4 Cedar Shingle Roof Plane (y=7..45, 39px = 40.6% of 96px height)
    for y in range(7, 46):
        t = (y - 7) / 38.0
        rx0 = int(round(11 - t * 8))
        rx1 = int(round(116 + t * 8))
        course = (y - 7) // 4
        ry = (y - 7) % 4
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 45:
                cv.p(x, y, C("wood", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 44:
                cv.p(x, y, C("white", 6 if x < 70 else 5))
            elif y in (7, 8):
                cv.p(x, y, C("cha", 6 if y == 7 else 4))
            else:
                sx = (x + stagger) % 7
                n = _hnoise(x // 7 + course, course, 113)
                sun = 1 if (x < 64 and y < 27) else (0 if x < 94 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("wood", max(1, 2 + min(0, sun))))
                else:
                    tone = max(2, min(6, 4 + sun + (1 if ry == 1 else 0) + (1 if n % 5 == 0 else 0)))
                    use_r = "cha" if (n % 3 == 0 and tone <= 6) else "cedar"
                    cv.p(x, y, C(use_r, tone))

    # Central Rooftop Hayloft Dormer with Protruding Hoist Beam (`x=45..82`, y=3..43)
    d_mid = 63.5
    for y in range(7, 44):
        half = min(18, 2 + int((y - 7) * 0.92))
        gx0, gx1 = int(64 - half), int(63 + half)
        for x in range(gx0, gx1 + 1):
            dist_e = min(x - gx0, gx1 - x)
            if dist_e == 0 or y == 43:
                cv.p(x, y, C("wood", 0))
            elif dist_e <= 2 and y < 38:
                cv.p(x, y, C("white", 6 if x < d_mid else 5))
            else:
                cv.p(x, y, C("cedar", 5 if x < d_mid else 4))

    # Open Hayloft Hatch Stacked with Golden Straw Bales + Flanking Shutters (`x=49..78`, y=20..41)
    # White-trimmed louver shutters on left (x=49..53) & right (x=74..78)
    for sx0 in (49, 74):
        cv.rect(sx0, 21, sx0 + 4, 40, C("coolwhite", 0))
        cv.rect(sx0 + 1, 22, sx0 + 3, 39, C("white", 6))
        for sy in range(23, 39):
            cv.hline(sx0 + 1, sx0 + 3, sy, C("aka", 5 if sy % 2 == 1 else 3))
        cv.hline(sx0 + 1, sx0 + 3, 30, C("white", 6))

    # Central Hayloft Opening (`x=54..73`, y=20..41)
    cv.rect(54, 20, 73, 41, C("coolwhite", 0))
    cv.rect(55, 21, 72, 40, C("white", 6))
    cv.rect(56, 22, 71, 39, C("darkwood", 1))
    # Stacked golden hay bales inside hayloft (2 bottom bales + 1 top bale)
    for bx0, by0, bx1, by1 in ((57, 32, 63, 38), (64, 32, 70, 38), (60, 26, 67, 31)):
        cv.rect(bx0, by0, bx1, by1, C("straw", 4))
        cv.hline(bx0, bx1, by0, C("yellow", 5))
        cv.vline(bx0 + 2, by0, by1, C("cha", 4))
        cv.vline(bx1 - 2, by0, by1, C("cha", 4))

    # Protruding Heavy Oak Hoist Beam, Iron Pulley Wheel & Rope Hook at Dormer Peak (`x=61..66`, y=3..20)
    cv.rect(62, 3, 65, 11, C("wood", 0))
    cv.rect(63, 4, 64, 10, C("cha", 6))
    # Iron pulley wheel & hoist rope descending to top bale
    cv.rect(62, 11, 65, 14, C("steel", 1))
    cv.rect(63, 12, 64, 13, C("steel", 5))
    cv.vline(63, 15, 25, C("straw", 5))
    cv.p(64, 18, C("steel", 5))  # iron cargo hook

    return cv


METADATA_V03 = [
    {
        "id": "fm-f18-bld-country-smithy",
        "name": "시골 농기구 대장간",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "smithy",
            "forge",
            "anvil",
            "horseshoe",
            "tools",
        ],
        "description": "짙은 슬레이트 박공 지붕과 붉은 불씨가 피어오르는 돌 화덕 굴뚝, 개방형 측면 모루 작업장과 모루·편자 픽토그램 현판을 갖춘 시골 농기구 대장간",
    },
    {
        "id": "fm-f18-bld-animal-vet-clinic",
        "name": "가축 동물 진료소",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "clinic",
            "vet",
            "animal",
            "emerald-cross",
            "porch-ramp",
        ],
        "description": "상쾌한 민트 청록 싱글 지붕과 크림색 클랩보드 외벽, 완만한 목재 반려·가축 경사로 포치와 에메랄드 십자·발바닥 하트 픽토그램 간판이 달린 가축 동물 진료소",
    },
    {
        "id": "fm-f18-bld-town-grange-hall",
        "name": "농촌 마을 회관",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "grange-hall",
            "town-hall",
            "belfry",
            "clock",
            "harvest",
        ],
        "description": "삼나무·자연석 박공 본관 위로 솟은 지붕 종탑 시계 큐폴라와 수확 화환 기둥, 황금 종·수확 별 픽토그램 현판을 갖춘 농촌 마을 회관",
    },
    {
        "id": "fm-f18-bld-horse-riding-stable",
        "name": "승마 마구간 외양간",
        "type": "building",
        "w": 8,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "stable",
            "horse",
            "hayloft",
            "dutch-door",
            "saddle",
        ],
        "description": "도르래 호이스트가 달린 건초 다락 도머와 삼나무 지붕, 좌우 대칭 더치 반문 출입구와 편자·가죽 안장 픽토그램 현판을 갖춘 승마 마구간 외양간",
    },
]

BUILDERS = [
    ("fm-f18-bld-country-smithy.png", build_country_smithy, (112, 96)),
    ("fm-f18-bld-animal-vet-clinic.png", build_animal_vet_clinic, (96, 96)),
    ("fm-f18-bld-town-grange-hall.png", build_town_grange_hall, (128, 112)),
    ("fm-f18-bld-horse-riding-stable.png", build_horse_riding_stable, (128, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v03.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v03_farm_bld_b_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V03, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V03)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
