#!/usr/bin/env python3
"""OGv2 Modern Campus & Modern City — Round 13->14 Batch B:
3 School Rooftop Side/Filler Chain-Link Fences + 1 Korean Nighttime Pojangmacha Stall.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/fable-city.json with:
- Unmistakable 3/4 top-down perspective (25~40% visible top planes, top-left lighting, grounded cast shadows)
- Material-tinted outlines with ZERO #000000 pure black (black == 0)
- 100% palette-locked opaque pixels (pv == 0)
- Strict binary alpha 0 or 255 (av == 0)
- Exact pixel-for-pixel material & wire-mesh alignment with mc-roof-fence-n.png
- ZERO ASCII/Latin/Hangul letters or numerals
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
SHEET_PATH = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2" / "sheet_b3_4x.png"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [bg for _ in range(w)] for _ in range(h)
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

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


def hhash(x: int, y: int, period: int = 16, salt: int = 0) -> int:
    """Deterministic horizontally-periodic integer hash in 0..255."""
    xm = x % period
    v = (xm * 37 + y * 59 + salt * 97 + (xm * y) * 13) ^ (xm * 17 + y * 23)
    return (v ^ (v >> 4)) & 255


def vhash(x: int, y: int, period: int = 32, salt: int = 0) -> int:
    """Deterministic vertically-periodic integer hash in 0..255."""
    ym = y % period
    v = (x * 53 + ym * 37 + salt * 97 + (x * ym) * 13) ^ (x * 23 + ym * 17)
    return (v ^ (v >> 4)) & 255


# ==============================================================================
# 1. mc-roof-fence-w.png (16x32 = 1x2 tiles, VERTICALLY SEAMLESS y=0..31)
#    West-edge school rooftop galvanized chain-link fence & concrete parapet curb:
#    - x=0..3: outer dark concrete drop-off edge & sunlit concrete parapet coping
#    - x=4..11: galvanized steel base/top pipes, 16px-spaced tubular posts (y=3..4, 19..20),
#      and crisp period-4 diamond wire-mesh strip over shaded inner parapet curb recess
#    - x=12..13: clean grounded inner curb contact shadow (x=14..15 CLEAR)
# ==============================================================================
def build_roof_fence_w() -> Canvas:
    cv = Canvas(16, 32, CLEAR)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    md = R["midori"]

    for y in range(32):
        # 1) Outer dark concrete building drop-off edge & cornice bevel (x=0..1)
        cv.p(0, y, pv[0])
        cv.p(1, y, pv[0] if y in (11, 27) else c[1])

        # 2) Sunlit 3/4 concrete parapet coping cap strip (x=2..3)
        h_cap = vhash(2, y, period=32, salt=31)
        cv.p(2, y, c[4] if h_cap < 72 else c[5])
        cv.p(3, y, c[6])

        # 3) Shaded inner concrete parapet face + green urethane cove flashing (x=5..9)
        #    Provides authentic dark curb backing so galvanized st[4..5]/cw[3] diamond mesh pops!
        cv.p(5, y, c[1])
        h_wall = vhash(6, y, period=32, salt=43)
        cv.p(6, y, c[2] if h_wall < 64 else pv[1])
        cv.p(7, y, pv[1] if h_wall < 160 else pv[2])
        cv.p(8, y, md[2] if (vhash(8, y, period=32, salt=9) < 165) else pv[1])
        cv.p(9, y, pv[0] if (y % 4 in (1, 2)) else pv[1])

        # 4) Lower galvanized steel tension/base rail anchored along coping lip (x=4)
        cv.p(4, y, st[4] if (y % 2 == 0) else st[3])

        # 5) Crisp Period-4 Diamond Chain-Link Wire Mesh across x=5..9 (32 % 4 == 0 -> seamless y=31->y=0!)
        for x in range(5, 10):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                # Twisted galvanized wire knuckle intersection
                cv.p(x, y, cw[3] if ((x // 2 + y // 2) % 2 == 0) else st[5])
            elif d1:
                cv.p(x, y, st[5] if x >= 7 else st[4])
            elif d2:
                cv.p(x, y, st[4] if x >= 7 else st[3])

        # 6) Upper main galvanized steel frame pipe + inward anti-climb rail (x=10..11)
        cv.p(10, y, cw[4] if (y % 8 == 2) else st[6])
        cv.p(11, y, st[1])

        # 7) Clean grounded inner rooftop curb shadow on right (x=12..13; x=14..15 CLEAR)
        cv.p(12, y, pv[1])
        cv.p(13, y, c[2] if (y % 4 == 2) else pv[2])

    # Concrete parapet expansion joint mortar grooves every 16px (y=11, 27 — matching fence-n!)
    for jy in (11, 27):
        cv.p(1, jy, pv[0])
        cv.hline(2, 3, jy, c[2])
        cv.hline(2, 3, (jy + 1) % 32, c[6])
        cv.p(5, jy, pv[0])

    # Foreshortened 3/4 Tubular Galvanized Steel Posts every 16px (y=3..4 and y=19..20)
    for py in (3, 19):
        # Bolted steel post base flange on sunlit concrete coping (x=2..4)
        cv.vline(2, py - 1, py + 1, st[4])
        cv.vline(3, py - 1, py + 1, st[5])
        cv.p(2, py + 1, st[1])
        cv.p(3, py + 1, st[1])
        # Tiny top-left-lit cast shadow from post base onto coping cap
        cv.hline(2, 3, py + 2, c[3])

        # Main foreshortened tubular steel post shaft spanning x=4..10
        cv.hline(4, 10, py, st[6])      # sunlit upper half of tubular post
        cv.hline(4, 10, py + 1, st[1])  # shaded lower half of tubular post
        cv.p(4, py, cw[5])
        cv.p(7, py, cw[4])              # mid stiffening rail clamp glint

        # Top pipe clamp collar knuckle at x=10..11
        cv.p(10, py - 1, st[4])
        cv.p(10, py, cw[5])
        cv.p(11, py, st[2])
        cv.p(10, py + 1, st[2])
        cv.p(11, py + 1, st[0])
        cv.p(11, py + 2, pv[0])

        # Slightly deeper inner curb shadow directly beneath post (x=12..13)
        cv.p(12, py + 1, pv[0])
        cv.p(12, py + 2, pv[0])
        cv.p(13, py + 1, pv[1])

    return cv


# ==============================================================================
# 2. mc-roof-fence-e.png (16x32 = 1x2 tiles, VERTICALLY SEAMLESS y=0..31)
#    East-edge mirror counterpart of mc-roof-fence-w.png with top-left lighting preserved:
#    - x=0..1: CLEAR, x=2..3: clean inner curb shadow on left
#    - x=4..11: galvanized steel top/base pipes, 16px-spaced tubular posts (y=3..4, 19..20),
#      and symmetric period-4 diamond wire-mesh strip (x=6..10) over shaded parapet curb
#    - x=12..15: sunlit concrete parapet coping & outer dark concrete edge on right
# ==============================================================================
def build_roof_fence_e() -> Canvas:
    cv = Canvas(16, 32, CLEAR)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    md = R["midori"]

    for y in range(32):
        # 1) Clean grounded inner rooftop curb shadow on left (x=2..3; x=0..1 CLEAR)
        cv.p(2, y, c[2] if (y % 4 == 2) else pv[2])
        cv.p(3, y, pv[1])

        # 2) Upper main galvanized steel frame pipe + inward anti-climb rail (x=4..5)
        #    Left face (x=4) catches top-left sunlight against dark pv[1] shadow at x=3!
        cv.p(4, y, cw[4] if (y % 8 == 2) else st[6])
        cv.p(5, y, st[1])

        # 3) Shaded inner concrete parapet face + green urethane cove flashing (x=6..10)
        cv.p(6, y, pv[0] if (y % 4 in (1, 2)) else pv[1])
        cv.p(7, y, md[2] if (vhash(7, y, period=32, salt=9) < 165) else pv[1])
        h_wall = vhash(9, y, period=32, salt=43)
        cv.p(8, y, pv[1] if h_wall < 160 else pv[2])
        cv.p(9, y, c[2] if h_wall < 64 else pv[1])
        cv.p(10, y, c[1])

        # 4) Crisp Period-4 Diamond Chain-Link Wire Mesh across x=6..10 (32 % 4 == 0 -> seamless y=31->y=0!)
        for x in range(6, 11):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                cv.p(x, y, cw[3] if ((x // 2 + y // 2) % 2 == 0) else st[5])
            elif d1:
                cv.p(x, y, st[5] if x <= 8 else st[4])
            elif d2:
                cv.p(x, y, st[4] if x <= 8 else st[3])

        # 5) Lower galvanized steel tension/base rail anchored along coping lip (x=11)
        cv.p(11, y, st[4] if (y % 2 == 0) else st[2])

        # 6) Sunlit 3/4 concrete parapet coping cap strip (x=12..13)
        h_cap = vhash(13, y, period=32, salt=31)
        cv.p(12, y, c[6])
        cv.p(13, y, c[4] if h_cap < 72 else c[5])

        # 7) Outer concrete parapet cornice bevel & dark outer drop-off edge (x=14..15)
        cv.p(14, y, pv[0] if y in (11, 27) else c[1])
        cv.p(15, y, pv[0])

    # Concrete parapet expansion joint mortar grooves every 16px (y=11, 27)
    for jy in (11, 27):
        cv.p(10, jy, pv[0])
        cv.hline(12, 13, jy, c[2])
        cv.hline(12, 13, (jy + 1) % 32, c[6])
        cv.p(14, jy, pv[0])

    # Foreshortened 3/4 Tubular Galvanized Steel Posts every 16px (y=3..4 and y=19..20)
    for py in (3, 19):
        # Bolted steel post base flange on concrete coping (x=12..13)
        cv.vline(12, py - 1, py + 1, st[5])
        cv.vline(13, py - 1, py + 1, st[3])
        cv.p(12, py + 1, st[1])
        cv.p(13, py + 1, st[1])
        cv.hline(12, 13, py + 2, c[3])

        # Main foreshortened tubular steel post shaft spanning x=5..11
        cv.hline(5, 11, py, st[6])      # sunlit upper half of tubular post
        cv.hline(5, 11, py + 1, st[1])  # shaded lower half of tubular post
        cv.p(11, py, cw[5])
        cv.p(8, py, cw[4])

        # Top pipe clamp collar knuckle at x=4..5
        cv.p(5, py - 1, st[4])
        cv.p(4, py, cw[5])
        cv.p(5, py, st[5])
        cv.p(4, py + 1, st[2])
        cv.p(5, py + 1, st[0])
        cv.p(4, py + 2, pv[0])

        # Inner curb contact shadow accent beneath post (x=2..3)
        cv.p(3, py + 1, pv[0])
        cv.p(3, py + 2, pv[0])
        cv.p(2, py + 1, pv[1])

    return cv


# ==============================================================================
# 3. mc-roof-fence-n-1w.png (16x48 = 1x3 tiles, HORIZONTALLY SEAMLESS x=0..15)
#    Exact 1-tile-wide north chain-link safety fence matching mc-roof-fence-n.png
#    pixel-for-pixel in row heights, wire mesh, angled top security rail, post at x=3..4,
#    expansion joint at x=11, urethane flashing, and y=46..47 AO shadow!
# ==============================================================================
def build_roof_fence_n_1w() -> Canvas:
    cv = Canvas(16, 48, CLEAR)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    md = R["midori"]

    # 1) Open Diagonal Diamond Chain-Link Wire Mesh (y=10..18 and y=21..29)
    #    Period-4 diamond lattice: 16 % 4 == 0 -> 100% seamless with itself AND mc-roof-fence-n.png!
    for y in range(10, 30):
        if y in (19, 20):
            continue
        for x in range(16):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                cv.p(x, y, cw[3] if ((x // 2 + y // 2) % 2 == 0) else st[5])
            elif d1:
                cv.p(x, y, st[5] if y < 22 else st[4])
            elif d2:
                cv.p(x, y, st[4] if y < 25 else st[3])

    # 2) Inward-Angled Top Security Extension & Tension Wires (y=4..7)
    cv.hline(0, 15, 4, cw[4])
    cv.hline(0, 15, 5, st[2])
    for x in range(16):
        if x % 2 == 0:
            cv.p(x, 6, st[4] if (x % 4 == 0) else st[3])

    # 3) Crisp Horizontal Galvanized Steel Frame Rails (y=8..9, 19..20, 30..31)
    cv.hline(0, 15, 8, st[6])
    cv.hline(0, 15, 9, st[1])
    cv.hline(0, 15, 19, st[5])
    cv.hline(0, 15, 20, st[2])
    cv.hline(0, 15, 30, st[4])
    cv.hline(0, 15, 31, st[1])

    # 4) Vertical Tubular Galvanized Steel Post at x=3..4 (exact 16px period!)
    px = 3
    cv.p(px - 1, 4, st[6])
    cv.p(px, 4, cw[5])
    cv.p(px + 1, 4, st[2])
    cv.p(px - 1, 5, st[4])
    cv.p(px, 6, st[5])
    cv.p(px + 1, 6, st[1])
    cv.p(px, 7, st[6])
    cv.p(px + 1, 7, st[1])

    cv.vline(px, 8, 33, st[6])
    cv.vline(px + 1, 8, 33, st[1])
    for ky in (8, 19, 30):
        cv.p(px - 1, ky, st[4])
        cv.p(px, ky, cw[5])
        cv.p(px + 1, ky, st[2])
        cv.p(px + 2, ky, st[0])

    # 5) Bottom Row (y=32..47): 3/4 Weathered Concrete Parapet Wall Cap & Inner Face
    cv.hline(0, 15, 32, c[1])
    cv.hline(0, 15, 33, c[5])
    cv.hline(0, 15, 34, c[4])
    cv.hline(0, 15, 35, c[6])

    # Expansion joint score line at x=11 (matching jx in (11, 27) of mc-roof-fence-n!)
    jx = 11
    cv.p(jx, 32, pv[1])
    cv.vline(jx, 33, 35, c[2])
    cv.vline(jx + 1, 33, 35, c[6])

    # Bolted steel post base flange anchored onto concrete coping top (x=2..5)
    cv.hline(px - 1, px + 2, 33, st[5])
    cv.hline(px - 1, px + 2, 34, st[1])
    cv.p(px, 32, st[6])
    cv.p(px + 1, 32, st[1])
    cv.p(px + 3, 34, c[3])
    cv.p(px + 4, 34, c[3])

    # Parapet coping overhang drip lip (y=36) & under-lip shadow (y=37)
    cv.hline(0, 15, 36, c[1])
    cv.hline(0, 15, 37, c[2])

    # Inner vertical concrete parapet wall (y=38..44) with period-16 hhash (identical to fence-n x=0..15!)
    for y in range(38, 45):
        for x in range(16):
            h = hhash(x, y, period=16, salt=43)
            base = c[3] if y < 43 else c[2]
            if x == 11:
                base = c[2]
            elif x == 4 and y < 42:
                base = c[2]
            elif h < 38:
                base = pv[3]
            elif h < 66 and y < 42:
                base = c[4]
            cv.p(x, y, base)

    # Waterproof urethane cove flashing at wall-to-slab base (y=45)
    for x in range(16):
        cv.p(x, 45, md[3] if (hhash(x, 45, period=16, salt=9) < 150) else pv[2])

    # Solid grounded rooftop contact AO shadow (y=46..47)
    cv.hline(0, 15, 46, pv[1])
    for x in range(16):
        cv.p(x, 47, c[2] if (x % 4 == 2) else pv[2])

    return cv


# ==============================================================================
# 4. mc-kr-pojangmacha-stall.png (64x48 = 4x3 tiles)
#    Iconic Korean nighttime vivid-orange vinyl tarp street food stall (포장마차) in 3/4 view:
#    - y=2..20: sloped glowing translucent orange/red/yellow vinyl tarp canopy with
#      internal timber/steel frame ribs showing through & scalloped front valance flaps
#    - y=21..33: cozy warm-lit open interior with dangling incandescent filament bulb,
#      rolled orange vinyl side curtains + clear plastic wind-window, steaming stainless
#      odeng skewer broth vat & spicy red tteokbokki tray, upright green soju bottles
#    - y=33..41: fold-out wooden customer drinking ledge, pleated orange tarp cart skirt,
#      caster wheels, and side gray Korean LPG propane cylinder with orange gas hose
#    - y=38..46: 3 tiny molded red-and-blue stackable Korean plastic stools lined in front!
# ==============================================================================
def build_pojangmacha_stall() -> Canvas:
    cv = Canvas(64, 48, CLEAR)

    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ib = R["ibushi"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    gn = R["green"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    pv = R["pavement"]
    asp = R["asphalt"]
    kr = R["kuro"]

    # --------------------------------------------------------------------------
    # 1) Grounded 3/4 Cast Shadow on Night Asphalt (strictly binary alpha=255!)
    # --------------------------------------------------------------------------
    # Main stall & LPG tank ground shadow footprint (x=5..61, y=39..43)
    cv.rect(6, 40, 58, 42, asp[0])
    cv.hline(8, 56, 43, asp[1])
    cv.rect(53, 36, 61, 42, asp[1])
    cv.rect(53, 38, 59, 41, asp[0])
    cv.p(5, 41, asp[1])
    cv.p(61, 36, CLEAR)

    # --------------------------------------------------------------------------
    # 2) Side Korean Gray LPG Gas Cylinder (x=54..59, y=28..40) + Orange Hose
    # --------------------------------------------------------------------------
    # Protective top valve shroud collar (x=55..58, y=28..30)
    cv.hline(55, 58, 28, ib[2])
    cv.p(55, 29, st[5])
    cv.p(56, 29, ib[1])  # collar cutout showing brass/red valve
    cv.p(57, 29, rd[3])  # tiny brass/red regulator valve
    cv.p(58, 29, ib[2])
    cv.hline(55, 58, 30, st[4])
    # Stubby rounded LPG tank body (x=54..59, y=31..39)
    for gy in range(31, 40):
        cv.p(54, gy, ib[2])
        cv.p(55, gy, st[5] if gy < 37 else ib[4])  # sunlit left cylinder highlight
        cv.p(56, gy, ib[5] if gy < 36 else ib[4])
        cv.p(57, gy, ib[3])
        cv.p(58, gy, ib[2])
        cv.p(59, gy, ib[0])
    # Center weld ring seam at y=35 & bottom steel foot ring at y=40
    cv.hline(54, 58, 35, ib[2])
    cv.p(55, 35, ib[4])
    cv.hline(55, 58, 40, ib[1])
    # Orange rubber LPG gas hose feeding into right side of cart burner (x=52..55, y=30..34)
    cv.p(54, 30, og[3])
    cv.p(53, 31, og[3])
    cv.p(53, 32, og[2])
    cv.p(52, 33, og[2])

    # --------------------------------------------------------------------------
    # 3) Side Tarp Walls, Clear Vinyl Wind-Windows & Rolled Corner Curtains (y=20..40)
    # --------------------------------------------------------------------------
    # Left tarp wall (x=4..10, y=20..40)
    for y in range(20, 40):
        cv.p(4, y, rd[0])  # material-tinted dark burgundy-orange outer edge
        for x in range(5, 11):
            cv.p(x, y, og[2] if x < 8 else og[3])
    # Small clear vinyl wind-window on left tarp wall (x=5..7, y=23..29) showing warm glow inside
    cv.rect(5, 23, 7, 29, gl[3])
    cv.vline(5, 23, 29, og[1])
    cv.p(6, 24, gl[5])
    cv.p(7, 24, cr[4])  # warm interior reflection across plastic window
    cv.p(6, 25, cr[3])
    cv.p(7, 26, yl[3])
    cv.p(6, 28, gl[4])
    cv.hline(5, 7, 29, og[1])

    # Right tarp wall (x=51..54, y=20..40 — partially open/tied beside LPG cylinder)
    for y in range(20, 40):
        cv.p(51, y, og[2])
        cv.p(52, y, og[1])
        cv.p(53, y, rd[1])
        if y < 30:
            cv.p(54, y, rd[0])

    # Rolled-up vertical orange tarp curtains tied at left (x=8..10) & right (x=50..52) pillars!
    for lx in (8, 50):
        for y in range(20, 33):
            cv.p(lx, y, og[4] if lx == 8 else og[3])
            cv.p(lx + 1, y, og[3] if lx == 8 else og[2])
            cv.p(lx + 2, y, rd[1])
        # Cream canvas tie-back strap cinching the rolled vinyl flap at y=26..27
        cv.hline(lx, lx + 2, 26, cr[4])
        cv.hline(lx, lx + 2, 27, wd[2])

    # Inner galvanized steel corner tent poles (x=11 and x=49, y=20..32)
    cv.vline(11, 20, 32, st[4])
    cv.vline(49, 20, 32, st[3])

    # --------------------------------------------------------------------------
    # 4) Warm-Lit Cozy Open Interior Backdrop + Dangling Incandescent Bulb (x=12..48, y=20..27)
    # --------------------------------------------------------------------------
    # Radial warm night lantern falloff inside the tent back wall (ZERO #000000!)
    bulb_x, bulb_y = 29.5, 23.0
    for y in range(20, 28):
        for x in range(12, 49):
            dist = math.hypot((x - bulb_x) * 0.72, (y - bulb_y) * 1.15)
            if dist < 3.2:
                c_bg = ch[5]
            elif dist < 6.0:
                c_bg = ch[4]
            elif dist < 9.5:
                c_bg = ch[3]
            elif dist < 13.5:
                c_bg = ch[2]
            else:
                c_bg = ch[1] if y < 26 else wd[0]
            cv.p(x, y, c_bg)

    # Interior back prep shelf & stacked white melamine bowls on left (x=13..20, y=23..26)
    cv.hline(13, 21, 26, wd[3])
    # Two neat stacks of small white udon/odeng bowls
    cv.hline(14, 16, 24, cw[4])
    cv.hline(14, 16, 25, wh[5])
    cv.hline(18, 20, 23, cw[4])
    cv.hline(18, 20, 24, wh[5])
    cv.hline(18, 20, 25, cw[3])
    # Hanging stainless ladle on back bar (x=23, y=21..25)
    cv.vline(23, 21, 24, st[4])
    cv.hline(22, 23, 25, st[5])

    # Hanging Warm Incandescent Bulb (x=28..31, y=20..24)
    cv.p(30, 20, wd[1])           # electrical cord
    cv.hline(29, 30, 21, st[3])   # brass/ceramic lamp socket
    # Glowing filament glass bulb (2x2 core + warm golden aura pixels)
    cv.p(28, 22, yl[4])
    cv.p(29, 22, wh[6])
    cv.p(30, 22, yl[5])
    cv.p(31, 22, yl[4])
    cv.p(28, 23, og[4])
    cv.p(29, 23, yl[5])
    cv.p(30, 23, wh[6])
    cv.p(31, 23, og[5])
    cv.hline(29, 30, 24, yl[4])

    # Back-right wooden bottle rack holding extra green soju bottles (x=41..47, y=22..26)
    cv.hline(40, 48, 26, wd[3])
    for bx in (41, 44, 46):
        cv.p(bx, 22, gn[5])
        cv.vline(bx, 23, 25, gn[3])
        cv.p(bx + 1, 24, gn[2])
        cv.p(bx + 1, 25, gn[1])
        cv.p(bx, 24, cr[5])  # tiny crisp 1px bottle band (ZERO letters!)

    # --------------------------------------------------------------------------
    # 5) 3/4 Sloped Glowing Translucent Vivid-Orange Vinyl Tarp Canopy (y=2..20)
    #    ~36% visible roof plane! Tapers from ridge (x=9..52, y=3) to front eaves (x=3..58, y=16)
    # --------------------------------------------------------------------------
    # Subtle ridge cap outline (y=2, x=10..51)
    cv.hline(10, 51, 2, rd[0])
    # Ridge pole seam (y=3, x=9..52) catching top-left moon/streetlight + warm inner glow
    for x in range(9, 53):
        d_ridge = abs(x - 29.5)
        if d_ridge < 10:
            cv.p(x, 3, og[5])
        elif d_ridge < 18:
            cv.p(x, 3, og[4])
        else:
            cv.p(x, 3, og[3])
    cv.p(8, 3, rd[0])
    cv.p(53, 3, rd[0])

    # Rafter center X positions at ridge -> fanning slightly outward to eaves
    rafter_anchors = [
        (14.0, 11.0),
        (21.5, 20.0),
        (29.5, 29.5),
        (37.5, 39.0),
        (45.0, 48.0),
    ]

    # Sloped 3/4 Orange Vinyl Canopy Surface (y=4..16)
    for y in range(4, 17):
        t = (y - 3.0) / 13.0  # 0.0 at ridge -> 1.0 at eaves
        x_left = int(round(8.5 - 5.5 * t))
        x_right = int(round(52.5 + 5.5 * t))

        # Material-tinted dark red-orange vinyl side hems
        cv.p(x_left, y, rd[0])
        cv.p(x_right, y, rd[0])

        for x in range(x_left + 1, x_right):
            # Translucent warm bulb backlight hotspot centered around (29.5, 11.5)
            dx = (x - 29.5) / 17.5
            dy = (y - 11.5) / 6.8
            glow = math.sqrt(dx * dx + dy * dy)
            # Combine warm interior bulb glow with subtle top-left exterior highlight
            bias = glow + 0.08 * ((x - 29.5) / 24.0)

            if bias < 0.24:
                tone = yl[4]
            elif bias < 0.44:
                tone = og[5]
            elif bias < 0.68:
                tone = og[4]
            elif bias < 0.92:
                tone = og[3]
            elif bias < 1.12:
                tone = rd[4] if (x + y) % 3 == 0 else og[2]
            else:
                tone = rd[2] if x > 44 else og[1]

            # Subtle horizontal vinyl tarp heat-weld seam across y=10
            if y == 10:
                tone = og[2] if bias >= 0.65 else og[3]
            elif y == 11 and bias < 0.85:
                tone = og[5] if bias < 0.45 else og[4]

            cv.p(x, y, tone)

        # Internal timber/steel frame rafters showing dimly through translucent vinyl tarp!
        for rx_top, rx_bot in rafter_anchors:
            rx = int(round(rx_top + (rx_bot - rx_top) * t))
            if x_left + 2 <= rx <= x_right - 2:
                d_center = abs(rx - 29.5)
                rib_c = og[3] if (d_center < 6 and 8 <= y <= 14) else (og[2] if d_center < 14 else rd[2])
                cv.p(rx, y, rib_c)
                # 1px taut vinyl highlight immediately left of rib
                if rx - 1 > x_left + 1 and y < 16:
                    hl_c = yl[4] if (d_center < 6 and 9 <= y <= 13) else (og[5] if d_center < 12 else og[4])
                    cv.p(rx - 1, y, hl_c)

        # Sloped hip-corner rafters near left & right canopy edges
        cv.p(x_left + 1, y, og[4] if y < 12 else og[3])
        cv.p(x_right - 1, y, rd[1])

    # Eaves horizontal steel support bar & tarp grommet line at y=16 (x=3..58)
    for x in range(4, 58):
        if x % 6 == 1:
            cv.p(x, 16, st[5])  # tiny metal grommet tie ring along eaves pipe
        else:
            cv.p(x, 16, rd[2] if (x < 12 or x > 48) else og[2])

    # Scalloped / Banded Front Vinyl Valance Flap (y=17..20, x=3..58 — ZERO letters/text!)
    for x in range(3, 59):
        if x in (3, 58):
            cv.vline(x, 17, 19, rd[0])
            continue
        seg = ((x - 4) // 6) % 2
        is_seam = ((x - 4) % 6 == 0)
        d_mid = abs(x - 29.5)
        if is_seam:
            cv.vline(x, 17, 19, rd[1])
            cv.p(x, 20, CLEAR)
        else:
            c_top = og[4] if d_mid < 14 else (og[3] if d_mid < 22 else rd[3])
            c_mid = og[3] if d_mid < 15 else (rd[4] if seg == 0 else og[2])
            cv.p(x, 17, c_top)
            cv.p(x, 18, c_mid)
            cv.p(x, 19, rd[2] if seg == 1 else og[2])
            # Gentle scalloped notched bottom hem (alternating flaps drop to y=20)
            if seg == 0 and ((x - 4) % 6 in (2, 3, 4)):
                cv.p(x, 20, rd[1])
            else:
                cv.p(x, 19, rd[1])

    # --------------------------------------------------------------------------
    # 6) 3/4 Stainless-Steel Food Counter + Steaming Odeng & Tteokbokki Trays (y=27..33)
    # --------------------------------------------------------------------------
    # Brushed stainless-steel top counter deck (x=10..51, y=27..31) catching warm bulb light
    for y in range(27, 32):
        for x in range(10, 52):
            d_b = abs(x - 29.5)
            if y == 27:
                cv.p(x, y, st[3] if d_b > 12 else cr[3])
            elif y == 31:
                cv.p(x, y, cw[5] if d_b > 10 else cr[5])  # gleaming front stainless counter rim
            else:
                cv.p(x, y, st[5] if d_b > 11 else cr[4])
    cv.vline(10, 27, 31, st[2])
    cv.vline(51, 27, 31, st[1])

    # A) Left Recessed Stainless Vat: Steaming Odeng (Fishcake Skewer) Broth Tray (x=12..25, y=28..30)
    cv.rect(12, 28, 25, 30, yl[2])     # savory golden dashi broth
    cv.hline(12, 25, 28, st[2])        # recessed back stainless rim
    cv.vline(12, 28, 30, st[2])
    cv.vline(25, 28, 30, st[2])
    cv.vline(19, 28, 30, st[4])        # central broth divider bar
    # Folded golden-cream fishcake skewers + tiny wooden skewer sticks poking out!
    for ox in (14, 16, 18, 21, 23):
        cv.p(ox, 29, cr[5])
        cv.p(ox, 30, cd[5] if ox % 2 == 0 else cr[4])
        cv.p(ox, 28, cd[6])            # bamboo skewer tip sticking out over vat rim!
    cv.p(15, 30, yl[3])
    cv.p(22, 29, yl[3])

    # B) Center-Right Recessed Vat: Simmering Spicy Red Tteokbokki Tray (x=27..40, y=28..30)
    cv.rect(27, 28, 40, 30, rd[2])     # deep gochujang sauce base
    cv.hline(27, 40, 28, st[2])        # recessed back stainless rim
    cv.vline(27, 28, 30, st[2])
    cv.vline(40, 28, 30, st[2])
    # Simmering bright red-orange sauce & plump glazed white-orange cylindrical tteok rice cakes!
    cv.rect(28, 29, 39, 30, rd[3])
    for tx, ty, tc in [
        (29, 29, og[5]), (30, 29, cr[5]),
        (32, 30, og[5]), (33, 30, rd[4]),
        (35, 29, cr[5]), (36, 29, og[4]),
        (38, 30, og[5]), (31, 29, rd[4]),
        (34, 29, gn[4]),  # tiny sliced green scallion garnish speck!
        (37, 30, rd[4]),
    ]:
        cv.p(tx, ty, tc)

    # C) Right Counter Corner: Upright Green Soju Bottles & Tiny Shot Glasses (x=42..50, y=25..30)
    for sx in (45, 48):
        cv.p(sx, 25, gn[5])            # bottle cap glint
        cv.p(sx, 26, gn[4])            # slender bottle neck
        cv.p(sx, 27, gn[4])            # sunlit left shoulder
        cv.p(sx + 1, 27, gn[2])        # shaded right shoulder
        cv.p(sx, 28, cr[5])            # crisp 1px label band (zero text!)
        cv.p(sx + 1, 28, gn[3])
        cv.p(sx, 29, gn[3])
        cv.p(sx + 1, 29, gn[1])
    # Two tiny clear glass soju cups on the counter at x=42, 43, y=29..30
    cv.p(42, 29, wh[6])
    cv.p(43, 30, gl[5])

    # D) Delicate Wispy White Steam Curls rising above Odeng & Tteokbokki (alpha=255 over warm dark interior!)
    steam_pixels = [
        # Above Odeng vat
        (16, 26, cr[4]), (15, 25, cr[5]), (16, 24, cr[3]),
        (21, 26, wh[5]), (22, 25, cr[4]), (21, 23, cr[3]),
        # Above Tteokbokki vat
        (32, 26, cr[5]), (31, 25, cr[4]), (32, 24, ch[6]),
        (37, 26, cr[4]), (38, 25, wh[5]), (37, 23, cr[3]),
    ]
    for sx, sy, sc in steam_pixels:
        cv.p(sx, sy, sc)

    # --------------------------------------------------------------------------
    # 7) Fold-Out Wooden Customer Eating Ledge & Lower Pleated Vinyl Cart Skirt (y=32..40)
    # --------------------------------------------------------------------------
    # Warm varnished cedar customer drinking shelf jutting out along x=8..52, y=32..33
    cv.hline(8, 52, 32, cd[6])
    cv.hline(8, 52, 33, cd[4])
    cv.p(8, 32, cd[3])
    cv.p(52, 32, wd[2])
    cv.p(8, 33, wd[2])
    cv.p(52, 33, wd[1])
    # Under-ledge cast shadow across front cart apron (y=34)
    cv.hline(9, 51, 34, rd[0])

    # Lower front orange/red vinyl cart skirt (x=9..51, y=35..39) + steel cart frame & wheels
    for y in range(35, 40):
        for x in range(9, 52):
            if x in (9, 51):
                cv.p(x, y, rd[0])
            elif (x - 10) % 7 == 0:
                # Vertical tarp pleat seam
                cv.p(x, y, rd[1])
            elif (x - 10) % 7 == 1:
                cv.p(x, y, og[3] if y < 38 else og[2])
            else:
                cv.p(x, y, og[2] if (y < 38 and 16 <= x <= 44) else rd[2])
    # Bottom galvanized steel cart chassis bar (y=40, x=10..50) + small rubber caster wheels
    cv.hline(10, 50, 40, st[2])
    cv.hline(11, 49, 39, rd[1])
    for wx in (12, 47):
        cv.rect(wx, 40, wx + 1, 41, kr[2])
        cv.p(wx, 40, st[4])  # caster fork bracket

    # --------------------------------------------------------------------------
    # 8) 3 Tiny Molded Red-and-Blue Korean Street Plastic Stools in Front (y=37..45)
    #    Stool 1 (Red): x=14..20 | Stool 2 (Blue): x=27..33 | Stool 3 (Red): x=40..46
    # --------------------------------------------------------------------------
    stools = [
        (14, "red"),
        (27, "blue"),
        (40, "red"),
    ]
    for sx0, color_kind in stools:
        sx1 = sx0 + 6  # 7px wide molded square stool top
        if color_kind == "red":
            c_out = rd[0]
            c_leg_d = rd[1]
            c_leg_l = rd[3]
            c_top_m = rd[3]
            c_top_l = rd[4]
            c_top_hi = rd[5]
        else:
            c_out = nv[0]
            c_leg_d = nv[1]
            c_leg_l = bl[3]
            c_top_m = bl[3]
            c_top_l = bl[4]
            c_top_hi = bl[5]

        # Grounded opaque shadow pad directly under each stool's 4 splayed legs (y=44..46)
        cv.hline(sx0, sx1 + 1, 45, asp[0])
        cv.hline(sx0 + 1, sx1, 46, asp[1])

        # 4 Splayed Molded Plastic Legs + Cross-Rib Apron (y=41..45)
        # Outer front-left leg (sunlit) & front-right leg (shaded)
        cv.vline(sx0, 41, 45, c_leg_l)
        cv.vline(sx0 + 1, 41, 44, c_leg_d)
        cv.vline(sx1 - 1, 41, 44, c_top_m)
        cv.vline(sx1, 41, 45, c_out)
        # Inner recessed rear legs peeking between front legs (y=42..44)
        cv.vline(sx0 + 2, 42, 44, c_out)
        cv.vline(sx1 - 2, 42, 44, c_out)
        # Molded side skirt arch under seat (y=41)
        cv.hline(sx0 + 1, sx1 - 1, 41, c_leg_d)

        # 3/4 Top Molded Plastic Seat Plane (y=37..40 — crisp 4px deep top plane!)
        cv.hline(sx0 + 1, sx1 - 1, 37, c_out)
        cv.rect(sx0 + 1, 38, sx1 - 1, 39, c_top_l)
        cv.p(sx0, 38, c_leg_d)
        cv.p(sx1, 38, c_out)
        cv.p(sx0, 39, c_leg_l)
        cv.p(sx1, 39, c_out)
        # Sunlit top-left plastic bevel highlight & front rim
        cv.hline(sx0 + 1, sx0 + 3, 38, c_top_hi)
        cv.hline(sx0 + 1, sx1 - 1, 40, c_top_hi)
        cv.p(sx0, 40, c_top_m)
        cv.p(sx1, 40, c_leg_d)
        # Iconic central finger-carry slot hole in center of Korean plastic stool top!
        cv.p(sx0 + 3, 39, c_leg_d)

    return cv


# ==============================================================================
# 4x Composite Preview Sheet (tiledata/modern-campus/rooftop-ogv2/sheet_b3_4x.png)
# Shows:
# 1) All 4 individual framed pieces at 4x
# 2) Seamless rooftop corner/penthouse-gap test (mc-roof-fence-w, mc-roof-fence-e,
#    and mc-roof-fence-n-1w bridging odd gaps beside mc-roof-fence-n!)
# 3) Nighttime Korean asphalt street showcase for mc-kr-pojangmacha-stall.png!
# ==============================================================================
def build_preview_sheet(pieces: dict[str, Image.Image]) -> None:
    def paste_alpha(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
        dst.alpha_composite(src, (x, y))

    tl = R["tile"]
    kw = R["kawara"]
    pv = R["pavement"]
    asp = R["asphalt"]
    tm = R["tarmac"]
    ln = R["lane"]
    og = R["orange"]
    rd = R["red"]
    c = R["concrete"]

    w1, h1 = 248, 224
    bg = Canvas(w1, h1, tl[1])

    # Top region (y=0..127): dusk/night slate sky for individual slots + rooftop fence seam test
    for y in range(128):
        tone = tl[0] if y < 28 else (tl[1] if y < 68 else kw[2])
        bg.hline(0, w1 - 1, y, tone)

    # Bottom region (y=128..223): Dark Korean nighttime asphalt street + sidewalk curb!
    # Concrete sidewalk along top of street scene (y=130..149)
    for y in range(128, 148):
        for x in range(w1):
            h = hhash(x, y, period=32, salt=51)
            tone = pv[2] if h < 170 else pv[1]
            if x % 16 == 0 or y == 138:
                tone = pv[1]
            bg.p(x, y, tone)
    # Granite sidewalk curb blocks at y=148..150
    for x in range(w1):
        joint = (x % 24 == 0)
        bg.p(x, 148, c[2] if joint else ln[2])
        bg.p(x, 149, pv[1] if joint else pv[2])
        bg.p(x, 150, asp[0])

    # Dark nighttime asphalt roadway (y=151..223) with low-contrast aggregate & dashed lane line
    for y in range(151, h1):
        for x in range(w1):
            h = hhash(x, y, period=64, salt=83)
            tone = asp[1] if h < 140 else (tm[0] if h < 210 else tm[1])
            bg.p(x, y, tone)
    # Faint weathered white/slate dashed road lane marking at y=206..207
    for x in range(16, w1 - 16):
        if (x % 36) < 18:
            bg.p(x, 206, ln[1])
            bg.p(x, 207, tm[3])

    # Subtle warm ambient pavement reflection glow in front of the pojangmacha stall (centered x=156)
    for y in range(178, 202):
        for x in range(124, 192):
            dx = (x - 156.0) / 30.0
            dy = (y - 186.0) / 11.0
            d2 = dx * dx + dy * dy
            if d2 < 0.38 and (x + y) % 2 == 0:
                bg.p(x, y, og[0])
            elif d2 < 0.78 and (x + y) % 3 == 0:
                bg.p(x, y, rd[0])

    canvas_1x = bg.to_image()
    cpx = canvas_1x.load()
    frame_c = tl[4]

    # 1) Individual Framed 1x Showcase Slots (Top-Left)
    showcase_slots = [
        ("mc-roof-fence-w.png", 10, 10),           # 16x32
        ("mc-roof-fence-e.png", 36, 10),           # 16x32
        ("mc-roof-fence-n-1w.png", 62, 10),        # 16x48
        ("mc-kr-pojangmacha-stall.png", 10, 68),   # 64x48
    ]
    for name, sx, sy in showcase_slots:
        im = pieces[name]
        sw, sh = im.size
        for bx in range(sx - 1, sx + sw + 1):
            if 0 <= bx < w1:
                cpx[bx, sy - 1] = frame_c
                cpx[bx, sy + sh] = frame_c
        for by in range(sy - 1, sy + sh + 1):
            if 0 <= by < h1:
                cpx[sx - 1, by] = frame_c
                cpx[sx + sw, by] = frame_c
        paste_alpha(canvas_1x, im, sx, sy)

    # 2) Top-Right Seamless Rooftop Fence Assembly Test (x=96..239, y=10..121 -> 9x5 rooftop tiles!)
    #    Tests:
    #    - 9 tiles wide (144px = ODD tile width!): 2x mc-roof-fence-n (64px) + 1x mc-roof-fence-n-1w (16px)
    #      + 2x mc-roof-fence-n (64px) = 9 tiles seamlessly closed!
    #    - 2x vertically stacked mc-roof-fence-w on West edge (y=42..105, tests y=31->y=0 vertical wrap!)
    #    - 2x vertically stacked mc-roof-fence-e on East edge (y=42..105, tests y=31->y=0 vertical wrap!)
    rx0, ry_floor = 96, 42
    floor_path = OUT_DIR / "mc-roof-floor-terrain.png"
    fence_n_path = OUT_DIR / "mc-roof-fence-n.png"
    if floor_path.exists():
        floor_im = Image.open(floor_path).convert("RGBA")
        # Tile 144x64 rooftop deck
        paste_alpha(canvas_1x, floor_im, rx0, ry_floor)
        paste_alpha(canvas_1x, floor_im, rx0 + 64, ry_floor)
        paste_alpha(canvas_1x, floor_im.crop((0, 0, 16, 64)), rx0 + 128, ry_floor)
    else:
        for yy in range(ry_floor, ry_floor + 64):
            for xx in range(rx0, rx0 + 144):
                cpx[xx, yy] = R["steel"][4]

    if fence_n_path.exists():
        fn2 = Image.open(fence_n_path).convert("RGBA")
        paste_alpha(canvas_1x, fn2, rx0, ry_floor - 32)
        paste_alpha(canvas_1x, fn2, rx0 + 32, ry_floor - 32)
        # Odd 1-tile gap seamlessly bridged by mc-roof-fence-n-1w.png!
        paste_alpha(canvas_1x, pieces["mc-roof-fence-n-1w.png"], rx0 + 64, ry_floor - 32)
        paste_alpha(canvas_1x, fn2, rx0 + 80, ry_floor - 32)
        paste_alpha(canvas_1x, fn2, rx0 + 112, ry_floor - 32)
    else:
        for tx in range(9):
            paste_alpha(
                canvas_1x,
                pieces["mc-roof-fence-n-1w.png"],
                rx0 + tx * 16,
                ry_floor - 32,
            )

    # Stack mc-roof-fence-w.png 2x vertically on West edge & mc-roof-fence-e.png 2x on East edge
    for ty in range(2):
        paste_alpha(canvas_1x, pieces["mc-roof-fence-w.png"], rx0, ry_floor + ty * 32)
        paste_alpha(canvas_1x, pieces["mc-roof-fence-e.png"], rx0 + 144 - 16, ry_floor + ty * 32)

    # 3) Bottom Nighttime Korean Street Showcase: Pojangmacha Stall on Dark Night Asphalt!
    #    Left: stall seated cleanly along curb edge on dark night asphalt
    #    Right: second stall or clean street breathing room so full silhouette & stools shine
    paste_alpha(canvas_1x, pieces["mc-kr-pojangmacha-stall.png"], 124, 144)
    # Also place a standalone pure dark-asphalt swatch placement on bottom-left (x=24, y=156)
    paste_alpha(canvas_1x, pieces["mc-kr-pojangmacha-stall.png"], 24, 154)

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PATH)


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    fence_w_cv = build_roof_fence_w()
    fence_e_cv = build_roof_fence_e()
    fence_n_1w_cv = build_roof_fence_n_1w()
    pojang_cv = build_pojangmacha_stall()

    # Check vertical wrap continuity on fence-w and fence-e (y=0 vs y=31)
    for label, fcv in [("mc-roof-fence-w.png", fence_w_cv), ("mc-roof-fence-e.png", fence_e_cv)]:
        for x in range(16):
            a0 = fcv.get(x, 0)[3]
            a31 = fcv.get(x, 31)[3]
            assert a0 == a31, f"{label} vertical alpha seam mismatch at x={x}: {a0} vs {a31}"

    outputs = [
        ("mc-roof-fence-w.png", fence_w_cv, (16, 32)),
        ("mc-roof-fence-e.png", fence_e_cv, (16, 32)),
        ("mc-roof-fence-n-1w.png", fence_n_1w_cv, (16, 48)),
        ("mc-kr-pojangmacha-stall.png", pojang_cv, (64, 48)),
    ]

    rendered_imgs: dict[str, Image.Image] = {}
    for filename, cv, expected_size in outputs:
        out_path = OUT_DIR / filename
        cv.save(out_path)
        assert (cv.w, cv.h) == expected_size, (
            f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        )
        res = verify_sprite(
            out_path,
            pal,
            forbid_pure_black=True,
        )
        print(
            f"[OK] {filename:30s} size={cv.w:2d}x{cv.h:2d} "
            f"opaque={res.opaque_pixels:4d} colors={res.unique_colors:2d} "
            f"pv={res.palette_violations} av={res.alpha_violations} black={res.pure_black_pixels}"
        )
        assert res.ok, f"Verification failed for {filename}: {res.errors}"
        rendered_imgs[filename] = cv.to_image()

    build_preview_sheet(rendered_imgs)
    print(f"[SHEET] {SHEET_PATH}")


if __name__ == "__main__":
    main()
