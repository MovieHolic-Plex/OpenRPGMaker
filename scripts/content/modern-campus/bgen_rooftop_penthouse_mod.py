#!/usr/bin/env python3
"""True Modular ('조립식') School Rooftop Stairwell & Utility Penthouse Kit.

Carbon Medium (`gemini-4-carbon`, thought_level="medium") procedural pixel-art
generator targeting `harness/building-gen/palettes/fable-city.json` (pv=0, av=0,
black=0, interior_dark0_ratio <= 0.28).

Outputs:
  1. 11 modular 16px-grid parts in `tiledata/modern-campus/rooftop-penthouse-mod/parts/`:
     - Roof Parapet Slab (1x2 = 16x32):
       1) mc-rfp-roof-l.png
       2) mc-rfp-roof-mA.png
       3) mc-rfp-roof-mB.png
       4) mc-rfp-roof-r.png
     - Concrete Wall & Opening Bays (1x2 = 16x32):
       5) mc-rfp-wall-l.png
       6) mc-rfp-wall-mA.png
       7) mc-rfp-wall-mB.png
       8) mc-rfp-wall-r.png
       9) mc-rfp-bay-door.png
       10) mc-rfp-bay-window.png
     - Roof-Access Ladder Overlay (1x3 = 16x48, transparent background):
       11) mc-rfp-ladder-overlay.png
  2. 3 multi-width demonstration compounds in `tiledata/modern-campus/rooftop-penthouse-mod/assembled/`
     composed 100% by snapping the saved modular part PNGs (zero extra pixels painted):
     - compact-4x4.png  (64x64)
     - standard-5x4.png (80x64)
     - utility-7x4.png  (112x64)
  3. Two 4x QA inspection sheets (zero text/numerals):
     - tiledata/modern-campus/rooftop-penthouse-mod/sheet_parts_4x.png
     - tiledata/modern-campus/rooftop-penthouse-mod/sheet_assembled_4x.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    LoadedPalette,
    load_palette,
    luminance_map,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
TERRAIN_REF_PATH = (
    ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2" / "pieces" / "mc-roof-floor-terrain.png"
)

OUT_ROOT = ROOT / "tiledata" / "modern-campus" / "rooftop-penthouse-mod"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
SHEET_PARTS_PATH = OUT_ROOT / "sheet_parts_4x.png"
SHEET_ASSEMBLED_PATH = OUT_ROOT / "sheet_assembled_4x.png"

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


def hhash16(x: int, y: int, salt: int = 0) -> int:
    """Deterministic period-16 horizontally wrap-safe integer hash in 0..255."""
    xm = x % 16
    v = (xm * 43 + y * 61 + salt * 97 + (xm * y) * 17) ^ (xm * 19 + y * 29)
    return (v ^ (v >> 4)) & 255


# ==============================================================================
# SHARED SEAMLESS MATERIAL GENERATORS (16px E-W Periodic)
# ==============================================================================
def roof_slab_base_pixel(x: int, y: int) -> tuple[int, int, int, int]:
    """Canonical 16px-periodic roof cross-section (y=0..31) for seamless E-W joins.

    y=0..3:   CLEAR sky margin (exhaust turbine on roof-mB rises into y=1..3 at center)
    y=4:      North outer parapet outline (concrete[1])
    y=5..6:   Sunlit north raised parapet coping top (concrete[6] -> concrete[5])
    y=7..8:   North inner parapet vertical drop wall (concrete[1] -> concrete[2])
    y=9..10:  Cast interior north parapet shadow onto sunken roof slab (pavement[2] -> concrete[2])
    y=11..25: Flat sunken waterproof urethane/concrete roof slab (ibushi/steel/concrete/midori)
    y=26:     South parapet inner toe crease (pavement[2])
    y=27..28: Sunlit south/front raised parapet coping top (concrete[6] -> concrete[5])
    y=29..30: Overhanging front parapet cornice fascia (concrete[3] -> concrete[2])
    y=31:     Crisp overhanging cornice drip lip (concrete[0])
    """
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    ib = R["ibushi"]
    md = R["midori"]
    fg = R["flagstone"]

    xm = x % 16
    on_seam = xm in (0, 15)
    if y < 4:
        return CLEAR
    if y == 4:
        return c[1]
    if y == 5:
        return c[6]
    if y == 6:
        return c[4] if (not on_seam and hhash16(xm, y, 11) < 48) else c[5]
    if y == 7:
        return c[1]
    if y == 8:
        return c[2]
    if y == 9:
        return pv[2]
    if y == 10:
        return pv[2] if (xm in (3, 4, 11, 12)) else c[2]

    if 11 <= y <= 25:
        # Staggered 2x1 horizontal trowel clusters (16px periodic) with tight seam continuity
        bx = ((xm + (y % 2)) % 16) // 2
        h = hhash16(bx * 2, y, salt=23)
        if h < 48:
            tone = st[4]
        elif h < 88:
            tone = c[3] if not on_seam else st[4]
        elif h < 118:
            tone = fg[3]
        elif h < 142:
            tone = md[4] if not on_seam else fg[3]
        else:
            tone = ib[4]
        # Subtle damp perimeter band near front parapet toe (y=25)
        if y == 25 and (on_seam or h < 140):
            tone = c[2]
        return tone

    if y == 26:
        return pv[2]
    if y == 27:
        return c[6]
    if y == 28:
        return c[4] if (not on_seam and hhash16(xm, y, 31) < 52) else c[5]
    if y == 29:
        return c[3]
    if y == 30:
        return pv[2] if (xm in (4, 12)) else c[2]
    return c[0]


def fill_seamless_roof_mid(cv: Canvas) -> None:
    for y in range(32):
        for x in range(16):
            cv.p(x, y, roof_slab_base_pixel(x, y))


def wall_facade_base_pixel(x: int, y: int) -> tuple[int, int, int, int]:
    """Canonical 16px-periodic poured-concrete wall cross-section (y=0..31).

    y=0..3:   Parapet eave cast shadow (concrete[0] -> concrete[1] -> concrete[2])
    y=4..26:  Weathered gray-beige poured school concrete + formwork lift lines (y=11, 20)
    y=27:     Protruding concrete plinth/flashing top catchlight lip (concrete[5]/concrete[3])
    y=28..30: Dark waterproof concrete base flashing curb (pavement[2] -> pavement[1] -> concrete[0])
    y=31:     1px grounded rooftop contact shadow (pavement[0]; botLum = 48.1 <= 95)
    """
    c = R["concrete"]
    pv = R["pavement"]
    stn = R["stone"]
    kn = R["kinari"]

    xm = x % 16
    on_seam = xm in (0, 15)
    if y == 0:
        return c[0]
    if y == 1:
        return c[1]
    if y == 2:
        return c[2]
    if y == 3:
        return c[2] if (xm in (2, 3, 9, 10)) else c[3]

    if 4 <= y <= 26:
        # Architectural horizontal formwork pour lift lines at y=11 and y=20
        if y in (11, 20):
            return c[2] if (xm in (5, 13)) else c[3]
        if y in (12, 21):
            return c[5] if (not on_seam and hhash16(xm, y, 41) < 92) else c[4]

        # Calm architectural poured-concrete aggregate weave (16px periodic, zero muddy speckle)
        bx = ((xm + (y % 2) * 2) % 16) // 4
        h = hhash16(bx * 4 + (xm // 2), y, salt=53)
        if h < 52:
            tone = stn[5]
        elif h < 86:
            tone = kn[2]
        elif h < 106 and not on_seam:
            tone = c[3]
        elif h < 120 and y < 18 and not on_seam:
            tone = c[5]
        else:
            tone = c[4]

        # Slight upward damp rise right above base curb at y=26
        if y == 26 and (on_seam or h < 140):
            tone = c[3]
        return tone

    if y == 27:
        return c[3] if (xm in (6, 14)) else c[5]
    if y == 28:
        return pv[3] if (not on_seam and hhash16(xm, y, 67) < 48) else pv[2]
    if y == 29:
        return c[1] if (not on_seam and hhash16(xm, y, 71) < 64) else pv[1]
    if y == 30:
        return c[0]
    return pv[0]


def fill_seamless_wall_mid(cv: Canvas) -> None:
    for y in range(32):
        for x in range(16):
            cv.p(x, y, wall_facade_base_pixel(x, y))


# ==============================================================================
# 1..4: CONCRETE PARAPET ROOF SLAB PARTS (16x32, 1x2)
# ==============================================================================
def build_roof_l() -> Canvas:
    """1. mc-rfp-roof-l.png — West roof parapet corner + slab edge (overhangs wall-l by 2px)."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    md = R["midori"]

    # Fill x=1..15 from canonical seamless base first so x=15 is 100% locked to roof-mA/mB[x=0]
    for y in range(4, 32):
        for x in range(1, 16):
            cv.p(x, y, roof_slab_base_pixel(x, y))

    # Crisp West outer parapet outline at x=1 (with 1px top-left corner chamfer at (1,4))
    cv.p(1, 4, CLEAR)
    cv.p(2, 4, c[1])
    cv.vline(1, 5, 30, c[1])
    cv.p(1, 31, c[0])

    # Raised West concrete parapet coping top plane (x=2..3, y=5..28) catching top-left sun
    cv.vline(2, 5, 28, c[6])
    cv.vline(3, 5, 27, c[5])
    cv.p(3, 28, c[5])
    # Coping miter joint line at south-west corner
    cv.p(2, 27, c[6])
    cv.p(3, 26, c[4])

    # West parapet inner drop wall (x=4, y=7..26 — shaded east-facing inner drop!)
    cv.vline(4, 7, 26, c[1])
    cv.p(4, 26, pv[2])

    # Cast interior West parapet shadow falling onto sunken slab (x=5..6, y=9..25)
    cv.vline(5, 9, 25, pv[2])
    for y in range(10, 26):
        cv.p(6, y, pv[2] if (y in (10, 24, 25)) else c[2])

    # Authentic corner rainwater scupper drain grate + damp moss halo (x=6..10, y=21..25)
    cv.rect(6, 22, 10, 25, c[2])
    cv.p(10, 22, md[3])
    cv.p(9, 21, md[4])
    cv.rect(6, 23, 8, 24, pv[0])  # recessed dark scupper drain box
    cv.p(7, 23, st[3])            # galvanized drain bar glint
    cv.p(7, 24, st[2])

    # West front cornice return (x=1..3, y=29..31)
    cv.p(2, 29, c[4])
    cv.p(3, 29, c[3])
    cv.p(2, 30, c[2])
    cv.p(3, 30, c[2])
    cv.hline(1, 4, 31, c[0])

    return cv


def build_roof_mA() -> Canvas:
    """2. mc-rfp-roof-mA.png — Mid roof slab A (clean waterproof concrete + expansion seam + rain patina)."""
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_roof_mid(cv)

    c = R["concrete"]
    pv = R["pavement"]
    ib = R["ibushi"]
    md = R["midori"]
    kw = R["kawara"]
    tl = R["tile"]

    # Control expansion joint across north coping, sunken deck, and south front coping at x=10..11
    cv.vline(10, 5, 6, c[2])
    cv.vline(11, 5, 6, c[6])
    cv.vline(10, 11, 25, c[2])
    for y in range(11, 25):
        if y % 3 != 2:
            cv.p(11, y, ib[5])
    cv.vline(10, 27, 30, c[2])
    cv.vline(11, 27, 28, c[6])

    # Subtle weathered urethane patina drift + shallow rain-damp sky sheen (x=2..8, y=15..20)
    cv.hline(3, 7, 15, md[4])
    cv.hline(2, 8, 16, md[4])
    cv.hline(3, 7, 17, tl[4])
    cv.hline(4, 6, 18, kw[5])  # faint overcast sky reflection in shallow rain film
    cv.hline(3, 6, 19, ib[3])
    # North parapet scupper weep stain
    cv.p(5, 8, pv[2])
    cv.p(5, 11, c[2])

    return cv


def build_roof_mB() -> Canvas:
    """3. mc-rfp-roof-mB.png — Mid roof slab B with 3/4 galvanized rotary exhaust turbine & gooseneck pipe."""
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_roof_mid(cv)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]

    # Keep x=0..1 and x=14..15 100% untouched canonical roof_slab_base_pixel!
    # 1) Top-left-lit cast shadow from turbine curb onto sunken slab (x=6..11, y=15..21)
    cv.rect(6, 15, 10, 21, pv[2])
    cv.rect(7, 16, 11, 20, pv[1])
    cv.hline(4, 9, 21, c[2])

    # 2) Raised flashed concrete equipment curb on slab (x=3..8, y=14..20)
    cv.rect(3, 14, 8, 19, c[3])
    cv.hline(3, 8, 14, c[5])      # sunlit curb top lip
    cv.vline(3, 14, 19, c[5])     # sunlit west curb face
    cv.vline(8, 15, 19, c[1])     # shaded east curb face
    cv.hline(3, 8, 20, pv[1])     # tar flashing base collar

    # 3) Cylindrical galvanized steel vent riser neck (x=4..7, y=10..15)
    cv.rect(4, 10, 7, 15, st[3])
    cv.vline(4, 10, 15, st[5])
    cv.vline(5, 10, 15, st[4])
    cv.vline(7, 10, 15, st[1])
    cv.hline(4, 7, 15, st[1])

    # 4) 3/4 Ribbed Galvanized Rotary Turbine Dome rising above north parapet (x=2..9, y=1..9)
    # Top elliptical cap disk & pivot nut (y=1..3)
    cv.hline(5, 6, 1, st[2])
    cv.hline(4, 7, 2, cw[5])
    cv.p(4, 2, st[4])
    cv.p(7, 2, st[2])
    cv.hline(3, 8, 3, st[6])
    cv.p(3, 3, st[3])
    cv.p(4, 3, cw[5])
    cv.p(8, 3, st[1])

    # Curved vertical louver vanes across rounded turbine drum (y=4..7, x=2..9)
    for ty in range(4, 8):
        cv.p(2, ty, st[2] if ty < 7 else st[1])
        cv.p(3, ty, cw[5] if ty == 4 else st[6])
        cv.p(4, ty, kr[2])        # recessed vane slot
        cv.p(5, ty, st[5])
        cv.p(6, ty, st[2])        # center vane shadow
        cv.p(7, ty, st[4])
        cv.p(8, ty, kr[2])        # shaded side vane slot
        cv.p(9, ty, st[0])

    # Lower turbine base collar ring (y=8..9)
    cv.hline(3, 8, 8, st[4])
    cv.p(3, 8, st[2])
    cv.p(8, 8, st[0])
    cv.hline(4, 7, 9, st[0])

    # 5) Distinct 180-deg Curved Galvanized Gooseneck Breather Pipe on right slab (x=11..13, y=12..22)
    cv.rect(12, 20, 14, 22, pv[2])  # small pipe cast shadow on slab
    cv.hline(11, 12, 22, pv[1])     # tar deck collar flange
    cv.vline(11, 13, 21, st[5])     # sunlit vertical riser pipe
    cv.vline(12, 13, 21, st[1])     # shaded right side of riser
    cv.hline(11, 13, 12, st[6])     # curved top gooseneck bend
    cv.p(11, 12, cw[5])
    cv.hline(12, 13, 13, st[4])
    cv.p(13, 14, st[3])             # downward return hood
    cv.p(13, 15, st[0])             # dark downward breather opening

    return cv


def build_roof_r() -> Canvas:
    """4. mc-rfp-roof-r.png — East roof parapet corner + right-side 3/4 shading."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]

    # Fill x=0..13 from canonical seamless base so x=0 matches roof-mA/mB[x=15] pixel-for-pixel!
    for y in range(4, 32):
        for x in range(0, 14):
            cv.p(x, y, roof_slab_base_pixel(x, y))

    # Small low galvanized roof access / conduit flashing box on upper-left deck (x=3..7, y=12..16)
    # Placed at y=12..16 so ladder-overlay grab handles (global y=21..31) remain completely clear!
    cv.rect(5, 14, 8, 17, pv[2])  # cast shadow on slab
    cv.rect(3, 12, 7, 14, st[5])  # sunlit 3/4 lid
    cv.hline(3, 7, 12, st[2])
    cv.p(3, 13, st[6])
    cv.hline(3, 7, 15, st[3])     # front box lip
    cv.vline(7, 13, 15, st[1])
    cv.hline(3, 7, 16, pv[1])

    # East parapet inner west-facing wall (x=10, y=7..26 — catches top-left sunlight!)
    cv.vline(10, 7, 26, c[4])
    cv.p(10, 7, c[2])
    cv.p(10, 8, c[3])
    cv.p(10, 26, c[2])

    # Raised East concrete parapet coping top plane (x=11..12, y=5..28)
    cv.vline(11, 5, 28, c[5])
    cv.vline(12, 5, 28, c[4])
    cv.p(12, 5, c[5])

    # Shaded East outer parapet vertical edge (x=13, y=5..31; chamfered corner at (13,4))
    cv.p(13, 4, CLEAR)
    cv.p(12, 4, c[1])
    cv.vline(13, 5, 29, c[1])
    cv.vline(13, 28, 31, c[0])

    # East front cornice shaded corner (x=11..12, y=29..31)
    cv.hline(11, 12, 29, c[2])
    cv.hline(11, 12, 30, c[1])
    cv.hline(10, 13, 31, c[0])

    # 3/4 Top-left-lit cast eave drop shadow on East side (x=14..15, y=8..31)
    cv.vline(14, 8, 31, pv[0])
    cv.vline(15, 13, 31, pv[1])

    return cv


# ==============================================================================
# 5..10: CONCRETE WALL FACADE & OPENING BAYS (16x32, 1x2, botLum <= 95)
# ==============================================================================
def build_wall_l() -> Canvas:
    """5. mc-rfp-wall-l.png — West corner weathered concrete wall + corner bevel + dark base curb."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    stn = R["stone"]

    # Fill x=3..15 from canonical seamless wall base so x=15 joins any mid/door/window bay seamlessly!
    for y in range(32):
        for x in range(3, 16):
            cv.p(x, y, wall_facade_base_pixel(x, y))

    # Outer West concrete corner edge at x=3 (inset 2px from roof-l x=1!)
    cv.vline(3, 0, 29, c[1])
    cv.p(3, 30, c[0])
    cv.p(3, 31, pv[0])

    # Subtle 1px sunlit West vertical corner chamfer at x=4 blending smoothly at x=5
    cv.p(4, 1, c[1])
    cv.p(4, 2, c[2])
    cv.p(4, 3, c[3])
    for y in range(4, 27):
        cv.p(4, y, c[5] if (y not in (11, 20)) else c[3])
        if y in (5, 6, 13, 14, 22):
            cv.p(4, y, c[6])
            cv.p(5, y, c[5])

    # Tie-rod pinholes at x=10
    for ty in (7, 15, 23):
        cv.p(10, ty, c[2])
        cv.p(10, ty + 1, stn[6])

    # Faint rainwater streak from parapet eave shadow
    for dy in range(6):
        cv.p(12, 3 + dy, c[2] if dy < 2 else c[3])

    # Stepped-out dark waterproof base flashing curb on West corner (x=2, y=27..30)
    cv.p(2, 27, c[3])
    cv.p(2, 28, pv[2])
    cv.p(2, 29, pv[1])
    cv.p(2, 30, c[0])
    cv.p(3, 27, c[5])
    cv.p(4, 27, c[6])

    return cv


def build_wall_mA() -> Canvas:
    """6. mc-rfp-wall-mA.png — Weathered poured-concrete wall bay A (tie-rod pinholes, rain streak, curb)."""
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_wall_mid(cv)

    c = R["concrete"]
    stn = R["stone"]

    # Authentic architectural formwork tie-rod cone dimples (2 columns x 3 lifts)
    for tx in (4, 12):
        for ty in (7, 15, 23):
            cv.p(tx, ty, c[2])
            cv.p(tx, ty + 1, stn[6])

    # Subtle vertical rain-wash streak descending from eave shadow (x=8..9)
    for dy, tone in enumerate((c[2], c[2], c[2], c[3], stn[4], c[3], stn[4])):
        cv.p(8, 3 + dy, tone)
    cv.p(9, 4, c[2])
    cv.p(9, 5, c[3])

    # Faint hairline vertical panel joint score in concrete at x=14 (subtle, non-dark)
    for y in range(4, 27):
        if y not in (11, 20) and (y % 3 != 1):
            cv.p(14, y, c[3])

    return cv


def build_wall_mB() -> Canvas:
    """7. mc-rfp-wall-mB.png — Concrete wall bay B with recessed galvanized horizontal louver grille."""
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_wall_mid(cv)

    c = R["concrete"]
    st = R["steel"]
    cw = R["coolwhite"]
    ap = R["asphalt"]
    stn = R["stone"]

    # Keep x=0..1 and x=14..15 pure canonical wall concrete for 100% seamless E-W joins!
    # Formwork tie-rod pinholes flanking upper/lower concrete outside louver
    for tx in (2, 13):
        cv.p(tx, 6, c[2])
        cv.p(tx, 24, c[2])

    # Recessed concrete wall opening reveal & cast flange shadow (x=3..13, y=8..22)
    cv.hline(3, 12, 8, c[1])      # top lintel shadow above louver frame
    cv.vline(13, 9, 22, c[2])     # right cast shadow on concrete
    cv.hline(4, 13, 22, c[2])     # bottom sill shadow on concrete

    # Galvanized steel louver outer flange bezel (x=3..12, y=9..21)
    cv.rect(3, 9, 12, 21, st[2])
    cv.hline(3, 12, 9, st[5])     # sunlit top steel flange
    cv.vline(3, 9, 20, st[5])     # sunlit left steel flange
    cv.vline(12, 10, 21, st[1])   # shaded right steel flange
    cv.hline(3, 12, 21, st[1])    # bottom steel frame lip
    # Corner mounting rivets
    cv.p(3, 9, cw[4])
    cv.p(12, 9, st[4])
    cv.p(3, 21, st[3])

    # Angled horizontal galvanized louver blades + deep shadowed intake slots (x=4..11, y=10..20)
    cv.hline(4, 11, 10, st[0])
    for blade_y in (11, 14, 17, 19):
        cv.hline(4, 11, blade_y, st[5])
        cv.p(4, blade_y, cw[4])   # top-left glint on angled blade edge
        cv.p(11, blade_y, st[3])
        if blade_y + 1 <= 20:
            # Deep shadowed air gap between blades (asphalt[0]/steel[0] — dark & crisp, dark0=0!)
            for lx in range(4, 12):
                cv.p(lx, blade_y + 1, ap[0] if (lx % 2 == 0) else st[0])
        if blade_y + 2 <= 20 and blade_y != 17:
            cv.hline(4, 11, blade_y + 2, st[2])

    # Authentic rainwater & rust-dust drip streaks under louver frame corners (y=22..26)
    cv.vline(4, 23, 25, stn[3])
    cv.vline(11, 23, 26, c[2])

    return cv


def build_wall_r() -> Canvas:
    """8. mc-rfp-wall-r.png — East corner concrete wall + vertical galvanized electrical conduit + curb."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    stn = R["stone"]

    # Fill x=0..11 from canonical seamless wall base so x=0 matches any mid/door/window bay[x=15]!
    for y in range(32):
        for x in range(0, 12):
            cv.p(x, y, wall_facade_base_pixel(x, y))

    # Tie-rod dimples on left concrete area (x=4) — looks natural standalone or behind ladder-overlay!
    for ty in (7, 15, 23):
        cv.p(4, ty, c[2])
        cv.p(4, ty + 1, stn[6])

    # Vertical galvanized electrical conduit pipe + weatherproof junction box at x=9..10
    # (Leaves x=8 clean concrete so ladder-overlay at x=1..7 separates crisply!)
    cv.vline(9, 1, 27, st[5])     # sunlit left half of steel conduit pipe
    cv.vline(10, 1, 27, st[1])    # shaded right half of conduit pipe
    # Steel pipe saddle clamps bolted to concrete
    for cy in (5, 17, 24):
        cv.p(9, cy, cw[5])
        cv.p(10, cy, st[2])
    # Die-cast weatherproof electrical pull/junction box (x=9..10, y=10..13)
    cv.hline(9, 10, 10, cw[4])
    cv.p(9, 11, st[5])
    cv.p(9, 12, st[4])
    cv.vline(10, 11, 13, st[1])
    cv.hline(9, 10, 13, st[0])

    # Shaded East concrete wall corner return (x=11, inset 2px from roof-r x=13!)
    cv.vline(11, 0, 26, c[1])
    cv.vline(11, 0, 2, c[0])

    # Stepped-out dark base flashing curb on East corner (x=11..12, y=27..30)
    cv.p(11, 27, c[2])
    cv.p(12, 27, pv[1])
    cv.hline(10, 12, 28, pv[1])
    cv.hline(10, 12, 29, c[0])
    cv.hline(10, 12, 30, pv[0])

    # Grounded 3/4 top-left-lit East building cast drop shadow (x=12..15)
    for y in range(0, 27):
        cv.p(12, y, pv[0])
        cv.p(13, y, pv[0] if y < 18 else pv[1])
        cv.p(14, y, pv[1])
        if y >= 10:
            cv.p(15, y, pv[1])
    for y in range(27, 31):
        cv.p(13, y, pv[0])
        cv.p(14, y, pv[1])
        cv.p(15, y, pv[1])
    cv.hline(0, 15, 31, pv[0])
    cv.p(15, 31, pv[1])

    return cv


def build_bay_door() -> Canvas:
    """9. mc-rfp-bay-door.png — Recessed heavy steel fire-exit door, wired-glass pane,
    concrete drip-hood overhang, warm amber bulkhead light beside lintel, steel handle,
    and dark grounded concrete threshold step (16px seamless concrete margins!).
    """
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_wall_mid(cv)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # Keep x=0 and x=15 100% canonical wall_facade_base_pixel for seamless concrete joins!

    # 1) Warm Amber Bulkhead Indicator Light beside upper-left lintel (x=1..3, y=9..13)
    # Soft warm ambient glow on concrete around lamp
    cv.p(1, 8, cr[3])
    cv.p(2, 8, cr[4])
    cv.p(1, 14, cr[3])
    cv.p(2, 14, cr[3])
    # Die-cast dark steel oval bulkhead housing (x=1..3, y=9..13)
    cv.rect(1, 9, 3, 13, st[1])
    cv.p(2, 9, st[4])             # sunlit top bezel rim
    # Unbroken glowing warm-amber glass lens core (x=2, y=10..12) + warm inner bevel
    cv.p(2, 10, cr[6])            # hot filament highlight top
    cv.p(2, 11, yl[4])            # rich warm amber core
    cv.p(2, 12, og[4])            # deep amber lower glow
    cv.p(1, 11, og[3])            # warm cage glint left
    cv.p(3, 11, yl[3])            # warm amber spill toward door lintel

    # 2) 3/4 Concrete Drip-Hood Overhang above Doorway (x=2..14, y=5..8)
    cv.hline(3, 13, 5, c[2])      # upper hood-to-wall mortar crease
    cv.hline(2, 13, 6, c[6])      # sunlit 3/4 sloped concrete hood top plane
    cv.p(14, 6, c[4])
    cv.hline(2, 13, 7, c[4])      # front concrete drip-hood fascia
    for rx in (3, 6, 9, 12):
        cv.p(rx, 7, c[5])         # subtle concrete chamfer highlights
    cv.p(14, 7, c[1])
    cv.hline(2, 14, 8, c[0])      # crisp overhanging drip lip + deep lintel shadow
    cv.vline(14, 8, 10, c[1])     # 3/4 cast hood shadow on right concrete cheek

    # 3) Recessed Heavy Steel Fire-Exit Doorway (x=4..13, y=9..27)
    # Deep recessed left concrete jamb & sunlit right concrete reveal
    cv.vline(4, 9, 27, st[1])
    cv.vline(13, 9, 27, st[1])
    cv.vline(14, 11, 26, c[5])    # sunlit right concrete doorway reveal!
    cv.hline(4, 13, 9, st[0])     # shadowed steel head frame under hood

    # Heavy painted/galvanized steel door leaf (x=5..12, y=10..27)
    cv.rect(5, 10, 12, 27, st[3])
    cv.hline(5, 12, 10, st[1])    # hood cast shadow across top of door leaf
    cv.vline(5, 11, 26, st[4])    # sunlit left door stile bevel
    cv.vline(12, 11, 26, st[2])   # shaded right door stile
    # Heavy-duty fire-door barrel hinges on left frame (x=4)
    for hy in (12, 18, 24):
        cv.p(4, hy, st[5])
        cv.p(4, hy + 1, st[0])

    # Small Upper Wired-Glass Vision Window Pane (x=6..11, y=11..17)
    cv.rect(6, 11, 11, 17, st[1])  # recessed steel glazing molding
    cv.hline(6, 11, 17, st[5])     # sunlit bottom steel glazing bead
    cv.vline(11, 12, 17, st[4])
    # Dark stairwell glass + crisp diagonal wire-mesh glints (x=7..10, y=12..16)
    cv.rect(7, 12, 10, 16, gl[1])
    cv.p(7, 12, gl[4])
    cv.p(8, 12, gl[5])
    cv.p(7, 13, gl[5])
    cv.p(9, 13, gl[3])
    cv.p(8, 14, gl[4])
    cv.p(10, 14, gl[2])
    cv.p(9, 15, gl[4])
    cv.p(7, 15, gl[2])
    cv.p(10, 16, gl[3])

    # Steel Panic Bar & Lever Handle (x=6..11, y=20..21)
    cv.hline(6, 11, 20, st[6])
    cv.p(10, 20, cw[5])            # gleaming right lever/latch head
    cv.p(11, 20, st[5])
    cv.p(6, 20, st[4])
    cv.hline(6, 11, 21, st[1])     # crisp handle drop shadow on steel door

    # Lower protective steel kickplate & weatherstrip sweep (x=6..11, y=24..27)
    cv.hline(6, 11, 24, st[4])
    cv.rect(6, 25, 11, 26, st[2])
    cv.hline(5, 12, 27, st[0])

    # 4) Dark Grounded Concrete Threshold Step (x=3..14, y=27..31; botLum <= 95!)
    cv.hline(4, 13, 27, c[6])      # crisp sunlit concrete threshold step nosing
    cv.p(3, 27, c[2])
    cv.p(14, 27, c[2])
    cv.hline(4, 13, 28, pv[3])     # worn concrete threshold tread top
    cv.p(3, 28, pv[1])             # left step cheek shadow cut
    cv.p(14, 28, pv[0])            # right step cheek shadow cut
    cv.hline(3, 14, 29, pv[1])     # dark threshold step riser
    cv.hline(3, 14, 30, c[0])      # dark step base outline
    cv.hline(0, 15, 31, pv[0])     # continuous 1px ground contact shadow

    return cv


def build_bay_window() -> Canvas:
    """10. mc-rfp-bay-window.png — High-set stairwell wired-glass horizontal slit window
    with galvanized metal sill + weathered concrete wall below (16px seamless!).
    """
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_wall_mid(cv)

    c = R["concrete"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    stn = R["stone"]

    # Keep x=0..1 and x=14..15 100% canonical wall_facade_base_pixel!
    # 1) High-set Horizontal Stairwell Clerestory Slit Window (x=2..13, y=7..15)
    cv.hline(2, 13, 7, c[1])       # deep recessed concrete lintel shadow
    cv.vline(2, 7, 13, c[1])       # shaded left concrete jamb reveal
    cv.vline(13, 8, 13, c[5])      # sunlit right concrete jamb reveal

    # Galvanized steel window frame + central vertical mullion at x=7..8 (x=3..12, y=8..13)
    cv.rect(3, 8, 12, 13, st[2])
    cv.hline(3, 12, 8, st[1])
    cv.vline(7, 8, 13, st[4])      # central steel mullion highlight
    cv.vline(8, 8, 13, st[1])      # central mullion shadow

    # Twin recessed wired-glass panes: Left (x=4..6, y=9..12) & Right (x=9..11, y=9..12)
    for px0 in (4, 9):
        cv.rect(px0, 9, px0 + 2, 12, gl[1])
        cv.p(px0, 9, gl[4])
        cv.p(px0 + 1, 9, gl[5])
        cv.p(px0, 10, gl[5])
        cv.p(px0 + 2, 10, gl[3])
        cv.p(px0 + 1, 11, gl[4])
        cv.p(px0 + 2, 12, gl[2])

    # Protruding sloped galvanized metal window sill (x=2..13, y=14) + under-sill drip shadow (y=15)
    cv.hline(2, 13, 14, st[6])
    cv.p(3, 14, cw[5])
    cv.p(4, 14, cw[5])
    cv.p(13, 14, st[4])
    cv.hline(2, 13, 15, c[1])
    cv.p(14, 15, c[2])

    # 2) Weathered concrete below window (y=16..26): sill-corner rain streaks + tie-rod dimples
    cv.vline(3, 16, 19, stn[4])
    cv.vline(12, 16, 21, c[2])
    cv.p(12, 22, c[3])
    for tx in (4, 11):
        cv.p(tx, 23, c[2])
        cv.p(tx, 24, stn[6])

    return cv


# ==============================================================================
# 11: EXTERIOR STEEL ROOF-ACCESS LADDER OVERLAY (16x48, 1x3, transparent bg)
# ==============================================================================
def build_ladder_overlay() -> Canvas:
    """11. mc-rfp-ladder-overlay.png (16x48, transparent bg) — Exterior steel maintenance ladder.

    Stamped at y_tile=1 (global y=16..63):
      - local y=0..15  (global y=16..31): curved top gooseneck grab handles arching above the
        front parapet coping (local y=11..12) and bolting onto the sunken roof deck (local y=9..10)!
      - local y=16..47 (global y=32..63): vertical galvanized side rails (x=1..2 & x=5..6),
        anti-slip rungs every 4px, bolted wall mounting standoff brackets, and base footplates!
      - Leaves x=8..15 completely CLEAR so wall-r's East electrical conduit (x=9..10)
        separates cleanly with a visible concrete gap at x=8!
    """
    cv = Canvas(16, 48, CLEAR)
    st = R["steel"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    c = R["concrete"]

    # 1) Top Curved Gooseneck Grab Handles Gripping the Roof Parapet (local y=4..15)
    # Rear return legs anchoring onto sunken inner roof slab behind parapet (local y=5..10)
    for rx in (0, 4):
        cv.vline(rx, 6, 9, st[3])
        # Bolted steel deck anchor flange on sunken roof slab at local y=9..10 (global y=25..26)
        cv.hline(rx, rx + 1, 9, st[4])
        cv.hline(rx, rx + 1, 10, st[1])

    # Arched gooseneck top crowns rising 6px above front parapet coping (local y=4..6)
    for lx in (1, 5):
        cv.hline(lx - 1, lx + 1, 5, st[5])
        cv.hline(lx, lx + 1, 4, st[6])
        cv.p(lx, 4, cw[5])         # bright top-left specular gleam on curved pipe bend
        cv.p(lx + 1, 5, st[1])     # shaded inner pipe bend

    # Parapet coping clamp plates gripping front concrete coping (local y=11..12 = global y=27..28)
    cv.rect(1, 11, 2, 12, st[2])
    cv.rect(5, 11, 6, 12, st[2])
    cv.p(1, 11, st[5])
    cv.p(5, 11, st[5])

    # 2) Wall Standoff Mounting Brackets (local y=16..45, bolted into concrete facade)
    for by in (19, 31, 41):
        # Left rail wall bracket (x=0..1)
        cv.rect(0, by, 1, by + 1, st[1])
        cv.p(0, by, st[4])
        # Right rail wall bracket (x=6..7)
        cv.rect(6, by, 7, by + 1, st[0])
        cv.p(6, by, st[3])

    # Subtle 1px cast rail shadow on concrete wall along right edge of right rail (x=7)
    for sy in range(17, 44):
        if cv.get(7, sy) == CLEAR:
            cv.p(7, sy, c[2])

    # 3) Continuous Vertical Galvanized Steel Side Rails (x=1..2 and x=5..6, local y=5..45)
    for y in range(5, 46):
        cv.p(1, y, st[6] if y < 44 else st[4])  # sunlit left tube face
        cv.p(2, y, st[1])                       # shaded right tube face
        cv.p(5, y, st[5] if y < 44 else st[3])  # sunlit left tube face of right rail
        cv.p(6, y, st[0])                       # shaded outer right tube edge

    # Bolted base footplates resting on top of concrete base flashing curb (local y=44..45 = global y=60..61)
    cv.hline(1, 2, 44, st[4])
    cv.hline(1, 2, 45, pv[0])
    cv.hline(5, 6, 44, st[4])
    cv.hline(5, 6, 45, pv[0])

    # 4) Horizontal Anti-Slip Steel Rungs every 4px from parapet cornice down facade (local y=14..42)
    for ry in range(14, 43, 4):
        cv.hline(2, 5, ry, st[5])
        cv.p(2, ry, cw[4])
        if ry + 1 <= 44:
            cv.hline(2, 5, ry + 1, st[1])

    return cv


# ==============================================================================
# PURE MODULAR COMPOUND ASSEMBLY (ZERO EXTRA PIXELS PAINTED!)
# ==============================================================================
COMPOUND_RECIPES: list[tuple[str, int, int, list[str], list[str], tuple[int, int]]] = [
    (
        "compact-4x4.png",
        4,
        4,
        ["mc-rfp-roof-l.png", "mc-rfp-roof-mB.png", "mc-rfp-roof-mA.png", "mc-rfp-roof-r.png"],
        ["mc-rfp-wall-l.png", "mc-rfp-bay-door.png", "mc-rfp-wall-mB.png", "mc-rfp-wall-r.png"],
        (3, 1),
    ),
    (
        "standard-5x4.png",
        5,
        4,
        [
            "mc-rfp-roof-l.png",
            "mc-rfp-roof-mB.png",
            "mc-rfp-roof-mA.png",
            "mc-rfp-roof-mA.png",
            "mc-rfp-roof-r.png",
        ],
        [
            "mc-rfp-wall-l.png",
            "mc-rfp-wall-mB.png",
            "mc-rfp-bay-door.png",
            "mc-rfp-wall-mA.png",
            "mc-rfp-wall-r.png",
        ],
        (4, 1),
    ),
    (
        "utility-7x4.png",
        7,
        4,
        [
            "mc-rfp-roof-l.png",
            "mc-rfp-roof-mB.png",
            "mc-rfp-roof-mA.png",
            "mc-rfp-roof-mA.png",
            "mc-rfp-roof-mB.png",
            "mc-rfp-roof-mA.png",
            "mc-rfp-roof-r.png",
        ],
        [
            "mc-rfp-wall-l.png",
            "mc-rfp-wall-mB.png",
            "mc-rfp-bay-door.png",
            "mc-rfp-bay-window.png",
            "mc-rfp-wall-mA.png",
            "mc-rfp-wall-mB.png",
            "mc-rfp-wall-r.png",
        ],
        (6, 1),
    ),
]


def assemble_compounds_from_disk() -> dict[str, Image.Image]:
    """Composes the 3 multi-width compounds strictly by snapping saved part PNGs."""
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    ladder_im = Image.open(PARTS_DIR / "mc-rfp-ladder-overlay.png").convert("RGBA")
    assembled: dict[str, Image.Image] = {}

    for out_name, tw, th, roof_row, wall_row, (lx, ly) in COMPOUND_RECIPES:
        assert len(roof_row) == tw and len(wall_row) == tw
        comp = Image.new("RGBA", (tw * 16, th * 16), CLEAR)
        for col, r_file in enumerate(roof_row):
            part_im = Image.open(PARTS_DIR / r_file).convert("RGBA")
            comp.alpha_composite(part_im, (col * 16, 0))
        for col, w_file in enumerate(wall_row):
            part_im = Image.open(PARTS_DIR / w_file).convert("RGBA")
            comp.alpha_composite(part_im, (col * 16, 32))
        comp.alpha_composite(ladder_im, (lx * 16, ly * 16))

        out_path = ASSEMBLED_DIR / out_name
        comp.save(out_path)
        assembled[out_name] = comp

    return assembled


# ==============================================================================
# 4x QA SHEETS (ZERO TEXT / ZERO NUMERALS!)
# ==============================================================================
def make_stormy_sky_bg(w: int, h: int) -> Image.Image:
    tl = R["tile"]
    kw = R["kawara"]
    cv = Canvas(w, h, tl[1])
    for y in range(h):
        if y < h // 4:
            base = tl[0] if y < 12 else tl[1]
        elif y < (h * 2) // 3:
            base = kw[2] if y < h // 2 else tl[2]
        else:
            base = kw[2]
        cv.hline(0, w - 1, y, base)

    # Subtle overcast cloud bands (pure horizontal rectangles, zero text)
    clouds = [
        (12, 10, 36, 4, kw[2]),
        (78, 16, 46, 5, kw[2]),
        (152, 11, 40, 4, tl[2]),
        (230, 18, 52, 5, kw[2]),
    ]
    for cx, cy, cw_len, ch_len, cc in clouds:
        if cx < w and cy < h:
            cv.rect(cx, cy, min(w - 1, cx + cw_len - 1), min(h - 1, cy + ch_len - 1), cc)
    return cv.to_image()


def draw_slot_frame(canvas_1x: Image.Image, sx: int, sy: int, sw: int, sh: int) -> None:
    """Draws a crisp 1px outer border + subtle 4px alpha checker inside the slot."""
    cpx = canvas_1x.load()
    w1, h1 = canvas_1x.size
    frame_c = R["tile"][4]
    chk_a = R["kawara"][1]
    chk_b = R["tile"][1]

    for yy in range(sy, sy + sh):
        for xx in range(sx, sx + sw):
            if 0 <= xx < w1 and 0 <= yy < h1:
                cpx[xx, yy] = chk_a if (((xx - sx) // 4 + (yy - sy) // 4) % 2 == 0) else chk_b

    for bx in range(sx - 1, sx + sw + 1):
        if 0 <= bx < w1:
            if 0 <= sy - 1 < h1:
                cpx[bx, sy - 1] = frame_c
            if 0 <= sy + sh < h1:
                cpx[bx, sy + sh] = frame_c
    for by in range(sy - 1, sy + sh + 1):
        if 0 <= by < h1:
            if 0 <= sx - 1 < w1:
                cpx[sx - 1, by] = frame_c
            if 0 <= sx + sw < w1:
                cpx[sx + sw, by] = frame_c


def build_parts_qa_sheet(part_images: dict[str, Image.Image]) -> None:
    """Renders all 11 modular parts in crisp framed 1x slots scaled 4x nearest-neighbor."""
    w1, h1 = 188, 96
    canvas_1x = make_stormy_sky_bg(w1, h1)

    # Row 1 (y=10): 4 Roof Parapet Slab parts (16x32 each, 8px spacing)
    roof_names = [
        "mc-rfp-roof-l.png",
        "mc-rfp-roof-mA.png",
        "mc-rfp-roof-mB.png",
        "mc-rfp-roof-r.png",
    ]
    for i, name in enumerate(roof_names):
        sx, sy = 10 + i * 24, 10
        im = part_images[name]
        draw_slot_frame(canvas_1x, sx, sy, im.width, im.height)
        canvas_1x.alpha_composite(im, (sx, sy))

    # Row 2 (y=52): 6 Concrete Wall & Opening Bays (16x32 each, 8px spacing)
    wall_names = [
        "mc-rfp-wall-l.png",
        "mc-rfp-wall-mA.png",
        "mc-rfp-wall-mB.png",
        "mc-rfp-bay-door.png",
        "mc-rfp-bay-window.png",
        "mc-rfp-wall-r.png",
    ]
    for i, name in enumerate(wall_names):
        sx, sy = 10 + i * 24, 52
        im = part_images[name]
        draw_slot_frame(canvas_1x, sx, sy, im.width, im.height)
        canvas_1x.alpha_composite(im, (sx, sy))

    # Right Dedicated Slot: Ladder Overlay (16x48) at x=158, y=10
    ladder_im = part_images["mc-rfp-ladder-overlay.png"]
    draw_slot_frame(canvas_1x, 158, 10, ladder_im.width, ladder_im.height)
    canvas_1x.alpha_composite(ladder_im, (158, 10))

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PARTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PARTS_PATH)


def build_assembled_qa_sheet(assembled_images: dict[str, Image.Image]) -> None:
    """Renders 4x4, 5x4, and 7x4 compounds side-by-side grounded on mc-roof-floor-terrain.png."""
    terrain_im = Image.open(TERRAIN_REF_PATH).convert("RGBA")
    # 5x2 tiled 64x64 rooftop floor = 320x128 deck framed by stormy sky header
    deck_w, deck_h = 320, 96
    pad_x, sky_top, pad_bot = 8, 20, 8
    w1 = deck_w + pad_x * 2
    h1 = sky_top + deck_h + pad_bot
    canvas_1x = make_stormy_sky_bg(w1, h1)

    # Concrete parapet top border at north edge of rooftop slab (y = sky_top - 4 .. sky_top - 1)
    cpx = canvas_1x.load()
    for x in range(pad_x, pad_x + deck_w):
        cpx[x, sky_top - 4] = R["concrete"][1]
        cpx[x, sky_top - 3] = R["concrete"][6]
        cpx[x, sky_top - 2] = R["concrete"][5]
        cpx[x, sky_top - 1] = R["pavement"][1]

    # Tile mc-roof-floor-terrain.png across the rooftop deck
    deck_crop = Image.new("RGBA", (deck_w, deck_h), CLEAR)
    for ty in range(2):
        for tx in range(5):
            deck_crop.alpha_composite(terrain_im, (tx * 64, ty * 64))
    canvas_1x.alpha_composite(deck_crop, (pad_x, sky_top))

    # Seat the 3 assembled compounds side-by-side on the 16px rooftop grid:
    # Total width: 64 + 16 + 80 + 16 + 112 = 288px (centered with 16px left/right deck margin!)
    placements = [
        ("compact-4x4.png", pad_x + 16, sky_top + 16),
        ("standard-5x4.png", pad_x + 16 + 64 + 16, sky_top + 16),
        ("utility-7x4.png", pad_x + 16 + 64 + 16 + 80 + 16, sky_top + 16),
    ]
    for name, px, py in placements:
        canvas_1x.alpha_composite(assembled_images[name], (px, py))

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_ASSEMBLED_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_ASSEMBLED_PATH)


# ==============================================================================
# STRICT MECHANICAL & PROGRAMMATIC SEAM VERIFICATION
# ==============================================================================
def compute_ground_curb_lums(png_path: Path) -> tuple[float, float]:
    """Returns (bot2_lum on y=30..31, curb4_lum on y=28..31) over opaque pixels."""
    arr = np.asarray(Image.open(png_path).convert("RGBA"))
    alpha = arr[:, :, 3]
    lum = luminance_map(arr)
    m2 = alpha[-2:, :] == 255
    m4 = alpha[-4:, :] == 255
    bot2 = float(lum[-2:, :][m2].mean()) if int(m2.sum()) > 0 else 999.0
    curb4 = float(lum[-4:, :][m4].mean()) if int(m4.sum()) > 0 else 999.0
    return bot2, curb4


def verify_horizontal_seam(left_path: Path, right_path: Path) -> tuple[int, float, float]:
    """Checks pixel-accurate horizontal seam continuity between left[x=15] and right[x=0].

    Returns (alpha_mismatch_rows, mean_abs_dL, max_abs_dL).
    """
    arr_l = np.asarray(Image.open(left_path).convert("RGBA"))
    arr_r = np.asarray(Image.open(right_path).convert("RGBA"))
    assert arr_l.shape[0] == arr_r.shape[0], "Height mismatch across horizontal join"

    op_l = arr_l[:, -1, 3] == 255
    op_r = arr_r[:, 0, 3] == 255
    alpha_mismatch = int((op_l != op_r).sum())

    lum_l = luminance_map(arr_l)[:, -1]
    lum_r = luminance_map(arr_r)[:, 0]
    both_op = op_l & op_r
    if int(both_op.sum()) == 0:
        return alpha_mismatch, 0.0, 0.0
    diffs = np.abs(lum_l[both_op] - lum_r[both_op])
    return alpha_mismatch, float(diffs.mean()), float(diffs.max())


def run_strict_qa(pal: LoadedPalette) -> None:
    part_specs = [
        ("mc-rfp-roof-l.png", (16, 32), False),
        ("mc-rfp-roof-mA.png", (16, 32), False),
        ("mc-rfp-roof-mB.png", (16, 32), False),
        ("mc-rfp-roof-r.png", (16, 32), False),
        ("mc-rfp-wall-l.png", (16, 32), True),
        ("mc-rfp-wall-mA.png", (16, 32), True),
        ("mc-rfp-wall-mB.png", (16, 32), True),
        ("mc-rfp-wall-r.png", (16, 32), True),
        ("mc-rfp-bay-door.png", (16, 32), True),
        ("mc-rfp-bay-window.png", (16, 32), True),
        ("mc-rfp-ladder-overlay.png", (16, 48), False),
    ]

    print("=== 11 MODULAR PARTS VERIFICATION ===")
    shas: dict[str, str] = {}
    for fname, exp_size, grounded in part_specs:
        p = PARTS_DIR / fname
        rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.28)
        im = Image.open(p).convert("RGBA")
        sha = pixel_sha256(im)
        shas[fname] = sha
        assert (rep.width, rep.height) == exp_size, f"{fname}: size {(rep.width, rep.height)} != {exp_size}"
        assert rep.ok, f"{fname} failed verify_part_image: {rep.errors}"
        assert rep.palette_violations == 0
        assert rep.alpha_violations == 0
        assert rep.pure_black_pixels == 0
        assert rep.interior_dark0_ratio <= 0.28

        curb_note = ""
        if grounded:
            bot2, curb4 = compute_ground_curb_lums(p)
            assert bot2 <= 95.0 and curb4 <= 95.0, (
                f"{fname}: ungrounded base curb (bot2={bot2:.1f}, curb4={curb4:.1f} > 95.0)"
            )
            curb_note = f" bot2L={bot2:4.1f} curb4L={curb4:4.1f}"
        else:
            # Verify overlay transparency on ladder-overlay
            if fname == "mc-rfp-ladder-overlay.png":
                assert rep.opaque_pixels < (16 * 48) // 2, "Ladder overlay must have transparent background"

        print(
            f"[PASS] {fname:26s} {rep.width:2d}x{rep.height:2d} "
            f"op={rep.opaque_pixels:3d} col={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} sha={sha[:12]}{curb_note}"
        )

    # Distinct mA vs mB verification
    assert shas["mc-rfp-roof-mA.png"] != shas["mc-rfp-roof-mB.png"], "roof-mA and roof-mB must be distinct!"
    assert shas["mc-rfp-wall-mA.png"] != shas["mc-rfp-wall-mB.png"], "wall-mA and wall-mB must be distinct!"
    roof_diff = int(
        (
            np.asarray(Image.open(PARTS_DIR / "mc-rfp-roof-mA.png"))
            != np.asarray(Image.open(PARTS_DIR / "mc-rfp-roof-mB.png"))
        )
        .any(axis=-1)
        .sum()
    )
    wall_diff = int(
        (
            np.asarray(Image.open(PARTS_DIR / "mc-rfp-wall-mA.png"))
            != np.asarray(Image.open(PARTS_DIR / "mc-rfp-wall-mB.png"))
        )
        .any(axis=-1)
        .sum()
    )
    assert roof_diff >= 80 and wall_diff >= 80, f"mA/mB too similar: roof={roof_diff}px, wall={wall_diff}px"
    print(f"[PASS] Variant distinctness: roof mA!=mB ({roof_diff}px diff), wall mA!=mB ({wall_diff}px diff)")

    # Programmatic horizontal seam check across ALL valid roof & wall bay adjacencies
    roof_pairs = [
        ("mc-rfp-roof-l.png", "mc-rfp-roof-mA.png"),
        ("mc-rfp-roof-l.png", "mc-rfp-roof-mB.png"),
        ("mc-rfp-roof-mA.png", "mc-rfp-roof-mA.png"),
        ("mc-rfp-roof-mA.png", "mc-rfp-roof-mB.png"),
        ("mc-rfp-roof-mB.png", "mc-rfp-roof-mA.png"),
        ("mc-rfp-roof-mB.png", "mc-rfp-roof-mB.png"),
        ("mc-rfp-roof-mA.png", "mc-rfp-roof-r.png"),
        ("mc-rfp-roof-mB.png", "mc-rfp-roof-r.png"),
    ]
    wall_lefts = [
        "mc-rfp-wall-l.png",
        "mc-rfp-wall-mA.png",
        "mc-rfp-wall-mB.png",
        "mc-rfp-bay-door.png",
        "mc-rfp-bay-window.png",
    ]
    wall_rights = [
        "mc-rfp-wall-mA.png",
        "mc-rfp-wall-mB.png",
        "mc-rfp-bay-door.png",
        "mc-rfp-bay-window.png",
        "mc-rfp-wall-r.png",
    ]
    wall_pairs = [(a, b) for a in wall_lefts for b in wall_rights]

    max_roof_dl = 0.0
    for a, b in roof_pairs:
        am, mean_dl, max_dl = verify_horizontal_seam(PARTS_DIR / a, PARTS_DIR / b)
        assert am == 0, f"Roof alpha seam mismatch ({am} rows) between {a} and {b}"
        assert max_dl <= 22.0, f"Roof seam luminance jump ({max_dl:.1f}) between {a} and {b}"
        max_roof_dl = max(max_roof_dl, max_dl)

    max_wall_dl = 0.0
    for a, b in wall_pairs:
        am, mean_dl, max_dl = verify_horizontal_seam(PARTS_DIR / a, PARTS_DIR / b)
        assert am == 0, f"Wall alpha seam mismatch ({am} rows) between {a} and {b}"
        assert max_dl <= 22.0, f"Wall seam luminance jump ({max_dl:.1f}) between {a} and {b}"
        max_wall_dl = max(max_wall_dl, max_dl)

    print(
        f"[PASS] Horizontal seam check: {len(roof_pairs)} roof joins (alpha_mismatch=0, max_dL={max_roof_dl:.1f}) "
        f"& {len(wall_pairs)} wall joins (alpha_mismatch=0, max_dL={max_wall_dl:.1f})"
    )

    print("=== 3 ASSEMBLED COMPOUNDS VERIFICATION ===")
    for cname, tw, th, _, _, _ in COMPOUND_RECIPES:
        cp = ASSEMBLED_DIR / cname
        crep = verify_part_image(cp, pal, max_interior_dark0_ratio=0.28)
        csha = pixel_sha256(Image.open(cp))
        assert (crep.width, crep.height) == (tw * 16, th * 16)
        assert crep.ok, f"{cname} failed verify_part_image: {crep.errors}"
        bot2, curb4 = compute_ground_curb_lums(cp)
        assert bot2 <= 95.0 and curb4 <= 95.0
        print(
            f"[PASS] {cname:26s} {crep.width:3d}x{crep.height:2d} "
            f"op={crep.opaque_pixels:4d} col={crep.unique_colors:2d} "
            f"pv={crep.palette_violations} av={crep.alpha_violations} black={crep.pure_black_pixels} "
            f"dark0={crep.interior_dark0_ratio:.3f} sha={csha[:12]} bot2L={bot2:4.1f}"
        )


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("mc-rfp-roof-l.png", build_roof_l),
        ("mc-rfp-roof-mA.png", build_roof_mA),
        ("mc-rfp-roof-mB.png", build_roof_mB),
        ("mc-rfp-roof-r.png", build_roof_r),
        ("mc-rfp-wall-l.png", build_wall_l),
        ("mc-rfp-wall-mA.png", build_wall_mA),
        ("mc-rfp-wall-mB.png", build_wall_mB),
        ("mc-rfp-wall-r.png", build_wall_r),
        ("mc-rfp-bay-door.png", build_bay_door),
        ("mc-rfp-bay-window.png", build_bay_window),
        ("mc-rfp-ladder-overlay.png", build_ladder_overlay),
    ]

    part_images: dict[str, Image.Image] = {}
    for fname, fn in builders:
        cv = fn()
        out_path = PARTS_DIR / fname
        cv.save(out_path)
        part_images[fname] = cv.to_image()

    assembled_images = assemble_compounds_from_disk()
    build_parts_qa_sheet(part_images)
    build_assembled_qa_sheet(assembled_images)

    run_strict_qa(pal)
    print(f"[SHEET] {SHEET_PARTS_PATH}")
    print(f"[SHEET] {SHEET_ASSEMBLED_PATH}")


if __name__ == "__main__":
    main()
