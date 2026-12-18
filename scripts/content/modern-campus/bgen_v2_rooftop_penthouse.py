#!/usr/bin/env python3
"""True `building-gen-v2` 2-Layer Modular School Rooftop Penthouse Kit.

Carbon Medium (`gemini-4-carbon`, thought_level="medium") 1-Pass procedural
pixel-art generator targeting `harness/building-gen/palettes/fable-city.json`
with:
- Crisp vertical 3/4 parapet & wall edges (`026` flat-roof lineage, ZERO diagonal
  `／───＼` trapezoid roof slants!).
- TRUE 2-Layer `building-gen-v2` separation (`lower` intact structural slab & walls
  + `upper` 100%-transparent-background feature overlays, `pixelDiff == 0`):
  * 8 `lower` intact parts:
    - `mc-rfp2-roof-l`, `mc-rfp2-roof-mA`, `mc-rfp2-roof-mB`, `mc-rfp2-roof-r` (`1x2`, 16x32)
    - `mc-rfp2-wall-l`, `mc-rfp2-wall-mA`, `mc-rfp2-wall-mB`, `mc-rfp2-wall-r` (`1x2`, 16x32)
  * 5 `upper` transparent overlay parts (`0` opaque background outside feature!):
    - `mc-rfp2-ov-turbine` (`1x2`, rotary exhaust turbine + 180° gooseneck breather pipe)
    - `mc-rfp2-ov-louver` (`1x2`, galvanized horizontal vent louver grille + cast shadow)
    - `mc-rfp2-ov-door` (`1x2`, recessed steel fire door + concrete drip hood + warm amber bulkhead light + threshold)
    - `mc-rfp2-ov-window` (`1x2`, wired-glass stairwell slit window + galvanized metal sill)
    - `mc-rfp2-ov-ladder` (`1x3`, exterior roof-access steel maintenance ladder gripping parapet)
- 3 compiled 2-Layer compounds (`compact-4x4`, `standard-5x4`, `utility-7x4`):
  * Emits `assembled/<slug>/lower.png`, `upper.png`, `flat.png` (+ `assembled/<slug>.png`),
    `pack_spec.json`, `sheet_parts_4x.png`, and `sheet_assembled_4x.png`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.combinator import LayeredTileAtlas  # noqa: E402
from building_gen.palette import (  # noqa: E402
    TILE_SIZE,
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

OUT_ROOT = ROOT / "tiledata" / "modern-campus" / "rooftop-penthouse-v2"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
PACK_SPEC_PATH = OUT_ROOT / "pack_spec.json"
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

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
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
    """Canonical 16px-periodic flat concrete parapet slab cross-section (y=0..31)."""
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
    """Canonical 16px-periodic poured-concrete wall cross-section (y=0..31, botLum <= 95)."""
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
        if y in (11, 20):
            return c[2] if (xm in (5, 13)) else c[3]
        if y in (12, 21):
            return c[5] if (not on_seam and hhash16(xm, y, 41) < 92) else c[4]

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
# LOWER LAYER GROUP A — CLEAN FLAT PARAPET ROOF SLABS (16x32, 1x2, ZERO PROPS!)
# ==============================================================================


def build_roof_l() -> Canvas:
    """mc-rfp2-roof-l.png (16x32, lower): West flat concrete parapet corner + scupper drain."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    md = R["midori"]

    for y in range(4, 32):
        for x in range(1, 16):
            cv.p(x, y, roof_slab_base_pixel(x, y))

    # Crisp vertical West outer parapet edge at x=1 (1px corner chamfer at y=4 ONLY!)
    cv.p(1, 4, CLEAR)
    cv.p(2, 4, c[1])
    cv.vline(1, 5, 30, c[1])
    cv.p(1, 31, c[0])

    # Raised West parapet coping top plane (x=2..3, y=5..28)
    cv.vline(2, 5, 28, c[6])
    cv.vline(3, 5, 27, c[5])
    cv.p(3, 28, c[5])
    cv.p(2, 27, c[6])
    cv.p(3, 26, c[4])

    # West parapet inner drop wall (x=4) & cast shadow on sunken slab (x=5..6)
    cv.vline(4, 7, 26, c[1])
    cv.p(4, 26, pv[2])
    cv.vline(5, 9, 25, pv[2])
    for y in range(10, 26):
        cv.p(6, y, pv[2] if (y in (10, 24, 25)) else c[2])

    # Recessed corner rainwater scupper drain grate + damp moss halo (x=6..10, y=21..25)
    cv.rect(6, 22, 10, 25, c[2])
    cv.p(10, 22, md[3])
    cv.p(9, 21, md[4])
    cv.rect(6, 23, 8, 24, pv[0])
    cv.p(7, 23, st[3])
    cv.p(7, 24, st[2])

    # West front cornice return (x=1..4, y=29..31)
    cv.p(2, 29, c[4])
    cv.p(3, 29, c[3])
    cv.p(2, 30, c[2])
    cv.p(3, 30, c[2])
    cv.hline(1, 4, 31, c[0])

    return cv


def build_roof_mA() -> Canvas:
    """mc-rfp2-roof-mA.png (16x32, lower): Clean flat waterproof concrete parapet slab A."""
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_roof_mid(cv)

    c = R["concrete"]
    pv = R["pavement"]
    ib = R["ibushi"]
    md = R["midori"]
    kw = R["kawara"]
    tl = R["tile"]

    # Control expansion joint across north coping, sunken deck, and south coping (x=10..11)
    cv.vline(10, 5, 6, c[2])
    cv.vline(11, 5, 6, c[6])
    cv.vline(10, 11, 25, c[2])
    for y in range(11, 25):
        if y % 3 != 2:
            cv.p(11, y, ib[5])
    cv.vline(10, 27, 30, c[2])
    cv.vline(11, 27, 28, c[6])

    # Subtle weathered urethane patina drift + shallow rain-film sheen (x=2..8, y=15..19)
    cv.hline(3, 7, 15, md[4])
    cv.hline(2, 8, 16, md[4])
    cv.hline(3, 7, 17, tl[4])
    cv.hline(4, 6, 18, kw[5])
    cv.hline(3, 6, 19, ib[3])
    cv.p(5, 8, pv[2])
    cv.p(5, 11, c[2])

    return cv


def build_roof_mB() -> Canvas:
    """mc-rfp2-roof-mB.png (16x32, lower): Clean flat waterproof concrete parapet slab B
    (offset control joint at x=5..6 + organic weathered urethane & moss patina, ZERO baked props!).
    """
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_roof_mid(cv)

    c = R["concrete"]
    pv = R["pavement"]
    ib = R["ibushi"]
    fg = R["flagstone"]
    md = R["midori"]
    tl = R["tile"]

    # Keep x=0 and x=15 100% locked to roof_slab_base_pixel for 0.00 seam continuity!
    # 1) Architectural slab control expansion joint across coping & sunken deck at x=5..6
    cv.vline(5, 5, 6, c[2])
    cv.vline(6, 5, 6, c[6])
    cv.vline(5, 11, 25, c[2])
    for y in range(11, 25):
        if y % 3 != 1:
            cv.p(6, y, ib[5])
    cv.vline(5, 27, 30, c[2])
    cv.vline(6, 27, 28, c[6])

    # 2) Organic cured concrete & damp moss/rain patina drift on right half (x=7..13, y=13..22)
    cv.hline(8, 12, 13, fg[3])
    cv.hline(7, 13, 14, c[3])
    cv.hline(8, 12, 15, ib[3])
    cv.hline(9, 13, 20, md[4])
    cv.hline(8, 13, 21, md[4])
    cv.hline(9, 12, 22, tl[4])
    cv.hline(8, 11, 23, ib[3])
    cv.p(11, 8, pv[2])
    cv.p(11, 11, c[2])

    return cv


def build_roof_r() -> Canvas:
    """mc-rfp2-roof-r.png (16x32, lower): East flat concrete parapet corner + crisp vertical edge."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]

    for y in range(4, 32):
        for x in range(0, 14):
            cv.p(x, y, roof_slab_base_pixel(x, y))

    # Small low deck flashing curb hatch on upper-left slab (x=3..7, y=12..16; clear of ov-ladder!)
    cv.rect(5, 14, 8, 17, pv[2])
    cv.rect(3, 12, 7, 14, st[5])
    cv.hline(3, 7, 12, st[2])
    cv.p(3, 13, st[6])
    cv.hline(3, 7, 15, st[3])
    cv.vline(7, 13, 15, st[1])
    cv.hline(3, 7, 16, pv[1])

    # East parapet inner west-facing wall (x=10) & coping top plane (x=11..12)
    cv.vline(10, 7, 26, c[4])
    cv.p(10, 7, c[2])
    cv.p(10, 8, c[3])
    cv.p(10, 26, c[2])
    cv.vline(11, 5, 28, c[5])
    cv.vline(12, 5, 28, c[4])
    cv.p(12, 5, c[5])

    # Crisp vertical East outer parapet edge at x=13 (1px corner chamfer at y=4 ONLY!)
    cv.p(13, 4, CLEAR)
    cv.p(12, 4, c[1])
    cv.vline(13, 5, 29, c[1])
    cv.vline(13, 28, 31, c[0])

    # East front cornice shaded corner (x=10..13, y=29..31)
    cv.hline(11, 12, 29, c[2])
    cv.hline(11, 12, 30, c[1])
    cv.hline(10, 13, 31, c[0])

    # 3/4 East eave drop shadow (x=14..15, y=8..31)
    cv.vline(14, 8, 31, pv[0])
    cv.vline(15, 13, 31, pv[1])

    return cv


# ==============================================================================
# LOWER LAYER GROUP B — INTACT POURED-CONCRETE WALLS (16x32, 1x2, botLum <= 95)
# ==============================================================================


def build_wall_l() -> Canvas:
    """mc-rfp2-wall-l.png (16x32, lower): Intact West corner poured-concrete wall + dark base curb."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    stn = R["stone"]

    for y in range(32):
        for x in range(3, 16):
            cv.p(x, y, wall_facade_base_pixel(x, y))

    cv.vline(3, 0, 29, c[1])
    cv.p(3, 30, c[0])
    cv.p(3, 31, pv[0])

    cv.p(4, 1, c[1])
    cv.p(4, 2, c[2])
    cv.p(4, 3, c[3])
    for y in range(4, 27):
        cv.p(4, y, c[5] if (y not in (11, 20)) else c[3])
        if y in (5, 6, 13, 14, 22):
            cv.p(4, y, c[6])
            cv.p(5, y, c[5])

    for ty in (7, 15, 23):
        cv.p(10, ty, c[2])
        cv.p(10, ty + 1, stn[6])

    for dy in range(6):
        cv.p(12, 3 + dy, c[2] if dy < 2 else c[3])

    cv.p(2, 27, c[3])
    cv.p(2, 28, pv[2])
    cv.p(2, 29, pv[1])
    cv.p(2, 30, c[0])
    cv.p(3, 27, c[5])
    cv.p(4, 27, c[6])

    return cv


def build_wall_mA() -> Canvas:
    """mc-rfp2-wall-mA.png (16x32, lower): Intact mid poured-concrete wall A + dark base curb."""
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_wall_mid(cv)

    c = R["concrete"]
    stn = R["stone"]

    for tx in (4, 12):
        for ty in (7, 15, 23):
            cv.p(tx, ty, c[2])
            cv.p(tx, ty + 1, stn[6])

    for dy, tone in enumerate((c[2], c[2], c[2], c[3], stn[4], c[3], stn[4])):
        cv.p(8, 3 + dy, tone)
    cv.p(9, 4, c[2])
    cv.p(9, 5, c[3])

    for y in range(4, 27):
        if y not in (11, 20) and (y % 3 != 1):
            cv.p(14, y, c[3])

    return cv


def build_wall_mB() -> Canvas:
    """mc-rfp2-wall-mB.png (16x32, lower): Intact mid poured-concrete wall B
    (precast panel vertical expansion groove + mineral patina + dark base curb, ZERO openings!).
    """
    cv = Canvas(16, 32, CLEAR)
    fill_seamless_wall_mid(cv)

    c = R["concrete"]
    stn = R["stone"]
    kn = R["kinari"]
    pv = R["pavement"]

    # Keep x=0 and x=15 100% locked to wall_facade_base_pixel for 0.00 seam continuity!
    # 1) Vertical architectural precast concrete control joint at x=7..8 (y=4..26)
    for y in range(4, 27):
        cv.p(7, y, c[2] if y not in (11, 20) else c[1])
        cv.p(8, y, c[5] if y < 22 else c[4])

    # 2) Formwork tie-rod cone dimples flanking the two half-panels (x=3, 12)
    for tx in (3, 12):
        for ty in (6, 16, 24):
            cv.p(tx, ty, c[2])
            cv.p(tx, ty + 1, stn[6])

    # 3) Sun-bleached concrete aggregate patches & lower damp-rise weathering
    cv.hline(2, 5, 8, kn[3])
    cv.hline(10, 13, 14, kn[3])
    cv.hline(9, 13, 15, stn[5])
    cv.hline(2, 6, 25, c[3])
    cv.hline(9, 13, 25, stn[4])
    cv.hline(3, 6, 26, c[2])
    cv.hline(10, 13, 26, c[2])
    cv.p(7, 28, pv[1])  # curb control joint notch
    cv.p(7, 29, c[0])

    return cv


def build_wall_r() -> Canvas:
    """mc-rfp2-wall-r.png (16x32, lower): Intact East corner poured-concrete wall + conduit + curb."""
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    stn = R["stone"]

    for y in range(32):
        for x in range(0, 12):
            cv.p(x, y, wall_facade_base_pixel(x, y))

    for ty in (7, 15, 23):
        cv.p(4, ty, c[2])
        cv.p(4, ty + 1, stn[6])

    # Vertical galvanized electrical conduit pipe + junction box at x=9..10 (clear of ladder x=0..7)
    cv.vline(9, 1, 27, st[5])
    cv.vline(10, 1, 27, st[1])
    for cy in (5, 17, 24):
        cv.p(9, cy, cw[5])
        cv.p(10, cy, st[2])
    cv.hline(9, 10, 10, cw[4])
    cv.p(9, 11, st[5])
    cv.p(9, 12, st[4])
    cv.vline(10, 11, 13, st[1])
    cv.hline(9, 10, 13, st[0])

    cv.vline(11, 0, 26, c[1])
    cv.vline(11, 0, 2, c[0])

    cv.p(11, 27, c[2])
    cv.p(12, 27, pv[1])
    cv.hline(10, 12, 28, pv[1])
    cv.hline(10, 12, 29, c[0])
    cv.hline(10, 12, 30, pv[0])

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


# ==============================================================================
# UPPER LAYER GROUP C — 100% TRANSPARENT FEATURE OVERLAYS (0 OPAQUE BG!)
# ==============================================================================


def build_ov_turbine() -> Canvas:
    """mc-rfp2-ov-turbine.png (1x2 = 16x32, upper): 3/4 ribbed galvanized rotary exhaust
    turbine + flashed curb + cast shadow + 180° curved gooseneck breather pipe.
    100% transparent background outside the equipment & cast shadows!
    """
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]

    # 1) Cast shadow from turbine curb onto sunken slab (x=6..11, y=15..21)
    cv.rect(6, 15, 10, 21, pv[2])
    cv.rect(7, 16, 11, 20, pv[1])
    cv.hline(4, 9, 21, c[2])

    # 2) Raised flashed concrete equipment curb (x=3..8, y=14..20)
    cv.rect(3, 14, 8, 19, c[3])
    cv.hline(3, 8, 14, c[5])
    cv.vline(3, 14, 19, c[5])
    cv.vline(8, 15, 19, c[1])
    cv.hline(3, 8, 20, pv[1])

    # 3) Cylindrical galvanized steel vent riser neck (x=4..7, y=10..15)
    cv.rect(4, 10, 7, 15, st[3])
    cv.vline(4, 10, 15, st[5])
    cv.vline(5, 10, 15, st[4])
    cv.vline(7, 10, 15, st[1])
    cv.hline(4, 7, 15, st[1])

    # 4) 3/4 Ribbed Galvanized Rotary Turbine Dome (x=2..9, y=1..9)
    cv.hline(5, 6, 1, st[2])
    cv.hline(4, 7, 2, cw[5])
    cv.p(4, 2, st[4])
    cv.p(7, 2, st[2])
    cv.hline(3, 8, 3, st[6])
    cv.p(3, 3, st[3])
    cv.p(4, 3, cw[5])
    cv.p(8, 3, st[1])

    for ty in range(4, 8):
        cv.p(2, ty, st[2] if ty < 7 else st[1])
        cv.p(3, ty, cw[5] if ty == 4 else st[6])
        cv.p(4, ty, kr[2])
        cv.p(5, ty, st[5])
        cv.p(6, ty, st[2])
        cv.p(7, ty, st[4])
        cv.p(8, ty, kr[2])
        cv.p(9, ty, st[0])

    cv.hline(3, 8, 8, st[4])
    cv.p(3, 8, st[2])
    cv.p(8, 8, st[1])
    cv.hline(4, 7, 9, st[1])

    # 5) 180° Curved Galvanized Gooseneck Breather Pipe (x=11..14, y=12..22)
    cv.rect(12, 20, 14, 22, pv[2])
    cv.hline(11, 12, 22, pv[1])
    cv.vline(11, 13, 21, st[5])
    cv.vline(12, 13, 21, st[1])
    cv.hline(11, 13, 12, st[6])
    cv.p(11, 12, cw[5])
    cv.hline(12, 13, 13, st[4])
    cv.p(13, 14, st[3])
    cv.p(13, 15, st[0])

    return cv


def build_ov_louver() -> Canvas:
    """mc-rfp2-ov-louver.png (1x2 = 16x32, upper): Galvanized horizontal vent louver grille
    + cast flange shadow & subtle corner drip streaks. 100% transparent background outside!
    """
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    st = R["steel"]
    cw = R["coolwhite"]
    ap = R["asphalt"]
    stn = R["stone"]

    # Recessed opening lintel shadow & right/bottom cast flange shadow (x=3..13, y=8..22)
    cv.hline(3, 12, 8, c[1])
    cv.vline(13, 9, 22, c[2])
    cv.hline(4, 13, 22, c[2])

    # Galvanized steel louver outer flange bezel (x=3..12, y=9..21)
    cv.rect(3, 9, 12, 21, st[2])
    cv.hline(3, 12, 9, st[5])
    cv.vline(3, 9, 20, st[5])
    cv.vline(12, 10, 21, st[1])
    cv.hline(3, 12, 21, st[1])
    cv.p(3, 9, cw[4])
    cv.p(12, 9, st[4])
    cv.p(3, 21, st[3])

    # Angled horizontal galvanized louver blades + shadowed intake slots (dark0-safe!)
    cv.hline(4, 11, 10, st[1])
    for blade_y in (11, 14, 17, 19):
        cv.hline(4, 11, blade_y, st[5])
        cv.p(4, blade_y, cw[4])
        cv.p(11, blade_y, st[3])
        if blade_y + 1 <= 20:
            for lx in range(4, 12):
                cv.p(lx, blade_y + 1, ap[1] if (lx % 2 == 0) else st[1])
        if blade_y + 2 <= 20 and blade_y != 17:
            cv.hline(4, 11, blade_y + 2, st[2])

    # Subtle rainwater drip streaks under louver frame corners (y=23..25)
    cv.vline(4, 23, 25, stn[3])
    cv.vline(11, 23, 25, c[2])

    return cv


def build_ov_door() -> Canvas:
    """mc-rfp2-ov-door.png (1x2 = 16x32, upper): Recessed steel fire door + wired-glass pane
    + concrete drip hood + warm amber bulkhead light + dark grounded threshold step.
    100% transparent background outside hood, bulkhead lamp, doorway reveal, and threshold!
    """
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # 1) Warm Amber Bulkhead Indicator Light beside upper-left lintel (x=1..3, y=8..14)
    cv.p(1, 8, cr[3])
    cv.p(2, 8, cr[4])
    cv.p(1, 14, cr[3])
    cv.p(2, 14, cr[3])
    cv.rect(1, 9, 3, 13, st[1])
    cv.p(2, 9, st[4])
    cv.p(2, 10, cr[6])
    cv.p(2, 11, yl[4])
    cv.p(2, 12, og[4])
    cv.p(1, 11, og[3])
    cv.p(3, 11, yl[3])

    # 2) 3/4 Concrete Drip-Hood Overhang above Doorway (x=2..14, y=5..10)
    cv.hline(3, 13, 5, c[2])
    cv.hline(2, 13, 6, c[6])
    cv.p(14, 6, c[4])
    cv.hline(2, 13, 7, c[4])
    for rx in (3, 6, 9, 12):
        cv.p(rx, 7, c[5])
    cv.p(14, 7, c[1])
    cv.hline(2, 14, 8, c[0])
    cv.vline(14, 8, 10, c[1])

    # 3) Recessed Heavy Steel Fire-Exit Doorway (x=4..14, y=9..27)
    cv.vline(4, 9, 27, st[1])
    cv.vline(13, 9, 27, st[1])
    cv.vline(14, 11, 26, c[5])
    cv.hline(4, 13, 9, st[1])

    cv.rect(5, 10, 12, 27, st[3])
    cv.hline(5, 12, 10, st[1])
    cv.vline(5, 11, 26, st[4])
    cv.vline(12, 11, 26, st[2])
    for hy in (12, 18, 24):
        cv.p(4, hy, st[5])
        cv.p(4, hy + 1, st[0])

    # Wired-glass vision window pane (x=6..11, y=11..17)
    cv.rect(6, 11, 11, 17, st[1])
    cv.hline(6, 11, 17, st[5])
    cv.vline(11, 12, 17, st[4])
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
    cv.p(10, 20, cw[5])
    cv.p(11, 20, st[5])
    cv.p(6, 20, st[4])
    cv.hline(6, 11, 21, st[1])

    # Lower protective steel kickplate (x=6..11, y=24..27)
    cv.hline(6, 11, 24, st[4])
    cv.rect(6, 25, 11, 26, st[2])
    cv.hline(5, 12, 27, st[1])

    # 4) Dark Grounded Concrete Threshold Step (x=3..14, y=27..30; y=31 stays CLEAR to show ground shadow)
    cv.hline(4, 13, 27, c[6])
    cv.p(3, 27, c[2])
    cv.p(14, 27, c[2])
    cv.hline(4, 13, 28, pv[3])
    cv.p(3, 28, pv[1])
    cv.p(14, 28, pv[0])
    cv.hline(3, 14, 29, pv[1])
    cv.hline(3, 14, 30, c[0])

    return cv


def build_ov_window() -> Canvas:
    """mc-rfp2-ov-window.png (1x2 = 16x32, upper): High-set stairwell wired-glass horizontal
    slit window + sloped galvanized metal sill + under-sill shadow. 100% transparent background!
    """
    cv = Canvas(16, 32, CLEAR)
    c = R["concrete"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    stn = R["stone"]

    # Recessed concrete lintel & jamb reveal (x=2..13, y=7..13)
    cv.hline(2, 13, 7, c[1])
    cv.vline(2, 7, 13, c[1])
    cv.vline(13, 8, 13, c[5])

    # Galvanized steel window frame + central mullion (x=3..12, y=8..13)
    cv.rect(3, 8, 12, 13, st[2])
    cv.hline(3, 12, 8, st[1])
    cv.vline(7, 8, 13, st[4])
    cv.vline(8, 8, 13, st[1])

    # Twin recessed wired-glass panes (x=4..6 and x=9..11, y=9..12)
    for px0 in (4, 9):
        cv.rect(px0, 9, px0 + 2, 12, gl[1])
        cv.p(px0, 9, gl[4])
        cv.p(px0 + 1, 9, gl[5])
        cv.p(px0, 10, gl[5])
        cv.p(px0 + 2, 10, gl[3])
        cv.p(px0 + 1, 11, gl[4])
        cv.p(px0 + 2, 12, gl[2])

    # Protruding sloped galvanized metal window sill (y=14) + under-sill shadow (y=15)
    cv.hline(2, 13, 14, st[6])
    cv.p(3, 14, cw[5])
    cv.p(4, 14, cw[5])
    cv.p(13, 14, st[4])
    cv.hline(2, 13, 15, c[1])
    cv.p(14, 15, c[2])

    # Subtle sill-corner drip streaks (y=16..19)
    cv.vline(3, 16, 18, stn[4])
    cv.vline(12, 16, 19, c[2])

    return cv


def build_ov_ladder() -> Canvas:
    """mc-rfp2-ov-ladder.png (1x3 = 16x48, upper): Exterior roof-access galvanized steel
    maintenance ladder gripping the south parapet. 100% transparent background!
    """
    cv = Canvas(16, 48, CLEAR)
    st = R["steel"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    c = R["concrete"]

    # 1) Top Curved Gooseneck Grab Handles Gripping the Roof Parapet (local y=4..12)
    for rx in (0, 4):
        cv.vline(rx, 6, 9, st[3])
        cv.hline(rx, rx + 1, 9, st[4])
        cv.hline(rx, rx + 1, 10, st[1])

    for lx in (1, 5):
        cv.hline(lx - 1, lx + 1, 5, st[5])
        cv.hline(lx, lx + 1, 4, st[6])
        cv.p(lx, 4, cw[5])
        cv.p(lx + 1, 5, st[1])

    # Parapet coping clamp plates (local y=11..12)
    cv.rect(1, 11, 2, 12, st[2])
    cv.rect(5, 11, 6, 12, st[2])
    cv.p(1, 11, st[5])
    cv.p(5, 11, st[5])

    # 2) Wall Standoff Mounting Brackets (local y=19, 31, 41)
    for by in (19, 31, 41):
        cv.rect(0, by, 1, by + 1, st[1])
        cv.p(0, by, st[4])
        cv.rect(6, by, 7, by + 1, st[1])
        cv.p(6, by, st[3])

    # Subtle 1px cast rail shadow on concrete wall along x=7
    for sy in range(17, 44):
        if cv.get(7, sy) == CLEAR:
            cv.p(7, sy, c[2])

    # 3) Continuous Vertical Galvanized Steel Side Rails (x=1..2 and x=5..6, local y=5..45)
    for y in range(5, 46):
        cv.p(1, y, st[6] if y < 44 else st[4])
        cv.p(2, y, st[1])
        cv.p(5, y, st[5] if y < 44 else st[3])
        cv.p(6, y, st[1])

    # Bolted base footplates resting on concrete base flashing curb (local y=44..45)
    cv.hline(1, 2, 44, st[4])
    cv.hline(1, 2, 45, pv[0])
    cv.hline(5, 6, 44, st[4])
    cv.hline(5, 6, 45, pv[0])

    # 4) Horizontal Anti-Slip Steel Rungs every 4px (local y=14..42)
    for ry in range(14, 43, 4):
        cv.hline(2, 5, ry, st[5])
        cv.p(2, ry, cw[4])
        if ry + 1 <= 44:
            cv.hline(2, 5, ry + 1, st[1])

    return cv


# ==============================================================================
# PART REGISTRY & 3 TRUE 2-LAYER COMPOUND RECIPES
# ==============================================================================

PART_SPECS: list[tuple[str, str, str, Any, tuple[int, int], bool]] = [
    # (part_id, layer, role, builder_fn, expected_size_px, grounded_base)
    ("mc-rfp2-roof-l", "lower", "roof_left", build_roof_l, (16, 32), False),
    ("mc-rfp2-roof-mA", "lower", "roof_mid", build_roof_mA, (16, 32), False),
    ("mc-rfp2-roof-mB", "lower", "roof_mid", build_roof_mB, (16, 32), False),
    ("mc-rfp2-roof-r", "lower", "roof_right", build_roof_r, (16, 32), False),
    ("mc-rfp2-wall-l", "lower", "wall_left", build_wall_l, (16, 32), True),
    ("mc-rfp2-wall-mA", "lower", "wall_mid", build_wall_mA, (16, 32), True),
    ("mc-rfp2-wall-mB", "lower", "wall_mid", build_wall_mB, (16, 32), True),
    ("mc-rfp2-wall-r", "lower", "wall_right", build_wall_r, (16, 32), True),
    ("mc-rfp2-ov-turbine", "upper", "prop_addon", build_ov_turbine, (16, 32), False),
    ("mc-rfp2-ov-louver", "upper", "prop_addon", build_ov_louver, (16, 32), False),
    ("mc-rfp2-ov-door", "upper", "door_cavity", build_ov_door, (16, 32), False),
    ("mc-rfp2-ov-window", "upper", "window", build_ov_window, (16, 32), False),
    ("mc-rfp2-ov-ladder", "upper", "prop_addon", build_ov_ladder, (16, 48), False),
]

COMPOUND_RECIPES: list[dict[str, Any]] = [
    {
        "slug": "compact-4x4",
        "id": "mc-rfp2-compact-4x4",
        "name": "옥상 조립식 2-Layer 소형 계단실 옥탑 (4×4)",
        "width": 4,
        "height": 4,
        "tier": "small",
        "cat": "campus",
        "door": {"dx": 1, "dy": 3, "w": 1, "h": 1},
        "lower_stamps": [
            {"part": "mc-rfp2-roof-l", "x": 0, "y": 0},
            {"part": "mc-rfp2-roof-mB", "x": 1, "y": 0},
            {"part": "mc-rfp2-roof-mA", "x": 2, "y": 0},
            {"part": "mc-rfp2-roof-r", "x": 3, "y": 0},
            {"part": "mc-rfp2-wall-l", "x": 0, "y": 2},
            {"part": "mc-rfp2-wall-mA", "x": 1, "y": 2},
            {"part": "mc-rfp2-wall-mB", "x": 2, "y": 2},
            {"part": "mc-rfp2-wall-r", "x": 3, "y": 2},
        ],
        "upper_stamps": [
            {"part": "mc-rfp2-ov-turbine", "x": 1, "y": 0},
            {"part": "mc-rfp2-ov-door", "x": 1, "y": 2},
            {"part": "mc-rfp2-ov-louver", "x": 2, "y": 2},
            {"part": "mc-rfp2-ov-ladder", "x": 3, "y": 1},
        ],
    },
    {
        "slug": "standard-5x4",
        "id": "mc-rfp2-standard-5x4",
        "name": "옥상 조립식 2-Layer 표준 계단실 옥탑 (5×4)",
        "width": 5,
        "height": 4,
        "tier": "small",
        "cat": "campus",
        "door": {"dx": 2, "dy": 3, "w": 1, "h": 1},
        "lower_stamps": [
            {"part": "mc-rfp2-roof-l", "x": 0, "y": 0},
            {"part": "mc-rfp2-roof-mB", "x": 1, "y": 0},
            {"part": "mc-rfp2-roof-mA", "x": 2, "y": 0},
            {"part": "mc-rfp2-roof-mB", "x": 3, "y": 0},
            {"part": "mc-rfp2-roof-r", "x": 4, "y": 0},
            {"part": "mc-rfp2-wall-l", "x": 0, "y": 2},
            {"part": "mc-rfp2-wall-mB", "x": 1, "y": 2},
            {"part": "mc-rfp2-wall-mA", "x": 2, "y": 2},
            {"part": "mc-rfp2-wall-mB", "x": 3, "y": 2},
            {"part": "mc-rfp2-wall-r", "x": 4, "y": 2},
        ],
        "upper_stamps": [
            {"part": "mc-rfp2-ov-turbine", "x": 1, "y": 0},
            {"part": "mc-rfp2-ov-louver", "x": 1, "y": 2},
            {"part": "mc-rfp2-ov-door", "x": 2, "y": 2},
            {"part": "mc-rfp2-ov-window", "x": 3, "y": 2},
            {"part": "mc-rfp2-ov-ladder", "x": 4, "y": 1},
        ],
    },
    {
        "slug": "utility-7x4",
        "id": "mc-rfp2-utility-7x4",
        "name": "옥상 조립식 2-Layer 대형 기계실·계단실 옥탑 (7×4)",
        "width": 7,
        "height": 4,
        "tier": "medium",
        "cat": "campus",
        "door": {"dx": 2, "dy": 3, "w": 1, "h": 1},
        "lower_stamps": [
            {"part": "mc-rfp2-roof-l", "x": 0, "y": 0},
            {"part": "mc-rfp2-roof-mB", "x": 1, "y": 0},
            {"part": "mc-rfp2-roof-mA", "x": 2, "y": 0},
            {"part": "mc-rfp2-roof-mB", "x": 3, "y": 0},
            {"part": "mc-rfp2-roof-mA", "x": 4, "y": 0},
            {"part": "mc-rfp2-roof-mB", "x": 5, "y": 0},
            {"part": "mc-rfp2-roof-r", "x": 6, "y": 0},
            {"part": "mc-rfp2-wall-l", "x": 0, "y": 2},
            {"part": "mc-rfp2-wall-mB", "x": 1, "y": 2},
            {"part": "mc-rfp2-wall-mA", "x": 2, "y": 2},
            {"part": "mc-rfp2-wall-mB", "x": 3, "y": 2},
            {"part": "mc-rfp2-wall-mA", "x": 4, "y": 2},
            {"part": "mc-rfp2-wall-mB", "x": 5, "y": 2},
            {"part": "mc-rfp2-wall-r", "x": 6, "y": 2},
        ],
        "upper_stamps": [
            {"part": "mc-rfp2-ov-turbine", "x": 1, "y": 0},
            {"part": "mc-rfp2-ov-turbine", "x": 4, "y": 0},
            {"part": "mc-rfp2-ov-louver", "x": 1, "y": 2},
            {"part": "mc-rfp2-ov-door", "x": 2, "y": 2},
            {"part": "mc-rfp2-ov-window", "x": 3, "y": 2},
            {"part": "mc-rfp2-ov-louver", "x": 5, "y": 2},
            {"part": "mc-rfp2-ov-ladder", "x": 6, "y": 1},
        ],
    },
]


# ==============================================================================
# STRICT MECHANICAL, VERTICAL-PARAPET, SEAM & 2-LAYER PIXELDIFF QA
# ==============================================================================


def compute_ground_curb_lums(im: Image.Image) -> tuple[float, float]:
    arr = np.asarray(im.convert("RGBA"))
    alpha = arr[:, :, 3]
    lum = luminance_map(arr)
    m2 = alpha[-2:, :] == 255
    m4 = alpha[-4:, :] == 255
    bot2 = float(lum[-2:, :][m2].mean()) if int(m2.sum()) > 0 else 999.0
    curb4 = float(lum[-4:, :][m4].mean()) if int(m4.sum()) > 0 else 999.0
    return bot2, curb4


def verify_vertical_parapet_edges(roof_l: Image.Image, roof_r: Image.Image) -> None:
    """Strictly verify crisp vertical West (`x=1`) and East (`x=13`, plus eave shadow `x=14..15`)
    parapet edges across all rows `y=5..31` (ZERO diagonal `／───＼` trapezoid roof slants!).
    """
    al = np.asarray(roof_l.convert("RGBA"))[:, :, 3] == 255
    ar = np.asarray(roof_r.convert("RGBA"))[:, :, 3] == 255
    assert int(np.where(al[4])[0].min()) == 2, "roof-l y=4 chamfer expected at x=2"
    for y in range(5, 32):
        lx = int(np.where(al[y])[0].min())
        assert lx == 1, f"Diagonal slant on roof-l row y={y}: left_x={lx} != 1"
        assert ar[y, 13], f"Missing East vertical parapet edge at (13, {y})"


def verify_overlay_transparency(im: Image.Image, pid: str) -> None:
    """Ensure every 16x16 sub-cell of an `upper` overlay has transparent background outside feature."""
    arr = np.asarray(im.convert("RGBA"))
    th, tw = arr.shape[0] // TILE_SIZE, arr.shape[1] // TILE_SIZE
    assert int((arr[:, -1, 3] == 255).sum()) == 0, f"{pid}: x=W-1 must be transparent"
    for cy in range(th):
        for cx in range(tw):
            cell_a = arr[cy * 16 : (cy + 1) * 16, cx * 16 : (cx + 1) * 16, 3]
            op = int((cell_a == 255).sum())
            assert op < 256, f"{pid} cell ({cx},{cy}) is 100% opaque (opaque background present!)"


def verify_horizontal_seam(left_im: Image.Image, right_im: Image.Image, label: str) -> tuple[int, float, float]:
    arr_l = np.asarray(left_im.convert("RGBA"))
    arr_r = np.asarray(right_im.convert("RGBA"))
    assert arr_l.shape[0] == arr_r.shape[0], f"{label}: height mismatch"
    op_l = arr_l[:, -1, 3] == 255
    op_r = arr_r[:, 0, 3] == 255
    am = int((op_l != op_r).sum())
    assert am == 0, f"Alpha seam mismatch ({am} rows) on {label}"
    lum_l = luminance_map(arr_l)[:, -1]
    lum_r = luminance_map(arr_r)[:, 0]
    both_op = op_l & op_r
    diffs = np.abs(lum_l[both_op] - lum_r[both_op])
    mean_dl = float(diffs.mean()) if diffs.size else 0.0
    max_dl = float(diffs.max()) if diffs.size else 0.0
    assert max_dl <= 22.0, f"Seam luminance jump ({max_dl:.1f}) on {label}"
    return am, mean_dl, max_dl


def compile_2layer_compound(
    recipe: dict[str, Any],
    part_imgs: dict[str, Image.Image],
    atlas: LayeredTileAtlas,
    pal: LoadedPalette,
) -> tuple[dict[str, Any], dict[str, Image.Image]]:
    tw, th = int(recipe["width"]), int(recipe["height"])
    w_px, h_px = tw * TILE_SIZE, th * TILE_SIZE
    slug = str(recipe["slug"])

    lower_im = Image.new("RGBA", (w_px, h_px), CLEAR)
    upper_im = Image.new("RGBA", (w_px, h_px), CLEAR)
    flat_im = Image.new("RGBA", (w_px, h_px), CLEAR)

    all_stamps: list[dict[str, Any]] = []
    for st in recipe["lower_stamps"]:
        pid = st["part"]
        px, py = int(st["x"]) * TILE_SIZE, int(st["y"]) * TILE_SIZE
        lower_im.alpha_composite(part_imgs[pid], (px, py))
        flat_im.alpha_composite(part_imgs[pid], (px, py))
        all_stamps.append({"part": pid, "x": int(st["x"]), "y": int(st["y"]), "layer": "lower"})

    for st in recipe["upper_stamps"]:
        pid = st["part"]
        px, py = int(st["x"]) * TILE_SIZE, int(st["y"]) * TILE_SIZE
        upper_im.alpha_composite(part_imgs[pid], (px, py))
        flat_im.alpha_composite(part_imgs[pid], (px, py))
        all_stamps.append({"part": pid, "x": int(st["x"]), "y": int(st["y"]), "layer": "upper"})

    # Strict 2-Layer equivalence check: alpha_composite(lower, upper) == flat (0 differing pixels!)
    comp_check = lower_im.copy()
    comp_check.alpha_composite(upper_im)
    diff = np.abs(np.asarray(comp_check, dtype=np.int16) - np.asarray(flat_im, dtype=np.int16))
    pixel_diff = int((diff.sum(axis=2) > 0).sum())
    assert pixel_diff == 0, f"{slug}: pixelDiff(alpha_composite(lower, upper), flat) = {pixel_diff} != 0"

    rows: list[dict[str, list[int]]] = []
    lo_only = 0
    up_only = 0
    dual_cells = 0
    for gy in range(th):
        lo_row = [-1] * tw
        up_row = [-1] * tw
        for gx in range(tw):
            box = (gx * 16, gy * 16, (gx + 1) * 16, (gy + 1) * 16)
            lc = lower_im.crop(box)
            uc = upper_im.crop(box)
            has_l = lc.getbbox() is not None
            has_u = uc.getbbox() is not None
            if has_l:
                lo_row[gx] = atlas.intern(lc, "lower", f"{slug}:L:{gx},{gy}")
            if has_u:
                up_row[gx] = atlas.intern(uc, "upper", f"{slug}:U:{gx},{gy}")
            if has_l and has_u:
                dual_cells += 1
            elif has_l:
                lo_only += 1
            elif has_u:
                up_only += 1
        rows.append({"tiles": lo_row, "upperTiles": up_row})

    cdir = ASSEMBLED_DIR / slug
    cdir.mkdir(parents=True, exist_ok=True)
    lower_path = cdir / "lower.png"
    upper_path = cdir / "upper.png"
    flat_path = cdir / "flat.png"
    compat_flat_path = ASSEMBLED_DIR / f"{slug}.png"

    lower_im.save(lower_path)
    upper_im.save(upper_path)
    flat_im.save(flat_path)
    flat_im.save(compat_flat_path)

    for tag_name, pth in [("lower", lower_path), ("upper", upper_path), ("flat", flat_path)]:
        rep = verify_part_image(pth, pal, max_interior_dark0_ratio=0.28)
        assert rep.ok, f"{slug}/{tag_name}.png failed QA: {rep.errors}"

    bot2_lo, curb4_lo = compute_ground_curb_lums(lower_im)
    bot2_fl, curb4_fl = compute_ground_curb_lums(flat_im)
    assert bot2_lo <= 95.0 and curb4_lo <= 95.0 and bot2_fl <= 95.0 and curb4_fl <= 95.0

    d = recipe["door"]
    entry = {
        "id": recipe["id"],
        "slug": slug,
        "name": recipe["name"],
        "width": tw,
        "height": th,
        "tier": recipe["tier"],
        "cat": recipe["cat"],
        "lowerFile": f"assembled/{slug}/lower.png",
        "upperFile": f"assembled/{slug}/upper.png",
        "flatFile": f"assembled/{slug}/flat.png",
        "stamps": all_stamps,
        "rows": rows,
        "lowerOnlyCells": lo_only,
        "upperOnlyCells": up_only,
        "dualCells": dual_cells,
        "pixelDiff": pixel_diff,
        "botLum4Lower": round(curb4_lo, 2),
        "botLum4Flat": round(curb4_fl, 2),
        "botLum2Flat": round(bot2_fl, 2),
        "lowerSha256": pixel_sha256(lower_im),
        "upperSha256": pixel_sha256(upper_im),
        "flatSha256": pixel_sha256(flat_im),
        "door": d,
        "parts": [
            {
                "id": "door",
                "kind": "entrance",
                "dx": d["dx"],
                "dy": d["dy"],
                "w": d["w"],
                "h": d["h"],
                "note": "옥상 계단실 방화문 출입구",
            }
        ],
        "access": [{"dx": d["dx"] + d["w"] // 2, "dy": d["dy"] + 1}],
    }
    return entry, {"lower": lower_im, "upper": upper_im, "flat": flat_im}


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
            base = kw[1]
        cv.hline(0, w - 1, y, base)

    clouds = [
        (12, 8, 36, 4, kw[2]),
        (78, 13, 46, 5, kw[2]),
        (152, 9, 40, 4, tl[2]),
        (230, 14, 52, 5, kw[2]),
    ]
    for cx, cy, cw_len, ch_len, cc in clouds:
        if cx < w and cy < h:
            cv.rect(cx, cy, min(w - 1, cx + cw_len - 1), min(h - 1, cy + ch_len - 1), cc)
    return cv.to_image()


def draw_slot_frame(
    canvas_1x: Image.Image,
    sx: int,
    sy: int,
    sw: int,
    sh: int,
    *,
    frame_c: tuple[int, int, int, int],
    pip_c: tuple[int, int, int, int],
) -> None:
    cpx = canvas_1x.load()
    w1, h1 = canvas_1x.size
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

    if 0 <= sy - 3 < h1 and sx + 1 < w1:
        cpx[sx, sy - 3] = pip_c
        cpx[sx + 1, sy - 3] = pip_c


def build_parts_qa_sheet(part_images: dict[str, Image.Image]) -> None:
    """Renders all 13 parts grouped into LOWER intact structure vs UPPER transparent overlays (4x)."""
    tl = R["tile"]
    c = R["concrete"]
    gl = R["glass"]
    kw = R["kawara"]

    w1, h1 = 176, 150
    canvas_1x = make_stormy_sky_bg(w1, h1)
    cpx = canvas_1x.load()
    for x in range(8, w1 - 8):
        cpx[x, 86] = kw[3]

    # Row 1 (y=10): 4 LOWER Clean Flat Parapet Roof Slabs (16x32)
    roof_ids = ["mc-rfp2-roof-l", "mc-rfp2-roof-mA", "mc-rfp2-roof-mB", "mc-rfp2-roof-r"]
    for i, pid in enumerate(roof_ids):
        sx, sy = 10 + i * 26, 10
        im = part_images[pid]
        draw_slot_frame(canvas_1x, sx, sy, im.width, im.height, frame_c=tl[4], pip_c=c[5])
        canvas_1x.alpha_composite(im, (sx, sy))

    # Row 2 (y=48): 4 LOWER Intact Poured-Concrete Walls (16x32)
    wall_ids = ["mc-rfp2-wall-l", "mc-rfp2-wall-mA", "mc-rfp2-wall-mB", "mc-rfp2-wall-r"]
    for i, pid in enumerate(wall_ids):
        sx, sy = 10 + i * 26, 48
        im = part_images[pid]
        draw_slot_frame(canvas_1x, sx, sy, im.width, im.height, frame_c=tl[4], pip_c=c[5])
        canvas_1x.alpha_composite(im, (sx, sy))

    # Row 3 (y=96): 4 UPPER 1x2 Transparent Feature Overlays (16x32) + 1x3 Ladder Overlay on right
    ov_ids = ["mc-rfp2-ov-turbine", "mc-rfp2-ov-louver", "mc-rfp2-ov-door", "mc-rfp2-ov-window"]
    for i, pid in enumerate(ov_ids):
        sx, sy = 10 + i * 26, 96
        im = part_images[pid]
        draw_slot_frame(canvas_1x, sx, sy, im.width, im.height, frame_c=gl[4], pip_c=gl[5])
        canvas_1x.alpha_composite(im, (sx, sy))

    # Right Dedicated Tall Slot (x=136, y=92): 1x3 Ladder Overlay (16x48)
    ladder_im = part_images["mc-rfp2-ov-ladder"]
    draw_slot_frame(canvas_1x, 136, 92, ladder_im.width, ladder_im.height, frame_c=gl[4], pip_c=gl[5])
    canvas_1x.alpha_composite(ladder_im, (136, 92))

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PARTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PARTS_PATH)


def build_assembled_qa_sheet(compounds: dict[str, dict[str, Image.Image]]) -> None:
    """Renders compact-4x4, standard-5x4, and utility-7x4 grounded on mc-roof-floor-terrain.png (top)
    + true 2-Layer `lower.png` | `upper.png` separation strip below (4x, zero text!).
    """
    terrain_im = Image.open(TERRAIN_REF_PATH).convert("RGBA")
    tl = R["tile"]
    kw = R["kawara"]
    c = R["concrete"]
    gl = R["glass"]

    deck_w, deck_h = 320, 96
    pad_x, sky_top, split_band_h = 8, 20, 82
    w1 = deck_w + pad_x * 2
    h1 = sky_top + deck_h + split_band_h
    canvas_1x = make_stormy_sky_bg(w1, h1)

    cpx = canvas_1x.load()
    for x in range(pad_x, pad_x + deck_w):
        cpx[x, sky_top - 4] = R["concrete"][1]
        cpx[x, sky_top - 3] = R["concrete"][6]
        cpx[x, sky_top - 2] = R["concrete"][5]
        cpx[x, sky_top - 1] = R["pavement"][1]

    deck_crop = Image.new("RGBA", (deck_w, deck_h), CLEAR)
    for ty in range(2):
        for tx in range(5):
            deck_crop.alpha_composite(terrain_im, (tx * 64, ty * 64))
    canvas_1x.alpha_composite(deck_crop, (pad_x, sky_top))

    placements = [
        ("compact-4x4", pad_x + 16, sky_top + 16),
        ("standard-5x4", pad_x + 16 + 64 + 16, sky_top + 16),
        ("utility-7x4", pad_x + 16 + 64 + 16 + 80 + 16, sky_top + 16),
    ]
    for slug, px, py in placements:
        canvas_1x.alpha_composite(compounds[slug]["flat"], (px, py))

    # Bottom 2-Layer Proof Strip (y=118..197): intact clean concrete `lower` vs transparent `upper`!
    for y in range(sky_top + deck_h, h1):
        for x in range(w1):
            cpx[x, y] = kw[3] if y == sky_top + deck_h else tl[0]

    layer_slots = [
        (compounds["standard-5x4"]["lower"], 16, 128, tl[4], c[5]),
        (compounds["standard-5x4"]["upper"], 108, 128, gl[4], gl[5]),
        (compounds["utility-7x4"]["upper"], 204, 128, gl[4], gl[5]),
    ]
    for lim, lx, ly, fcol, pcol in layer_slots:
        draw_slot_frame(canvas_1x, lx, ly, lim.width, lim.height, frame_c=fcol, pip_c=pcol)
        canvas_1x.alpha_composite(lim, (lx, ly))

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_ASSEMBLED_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_ASSEMBLED_PATH)


def main() -> None:
    pal: LoadedPalette = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    part_imgs: dict[str, Image.Image] = {}
    part_records: list[dict[str, Any]] = []

    print("=== 1. VERIFYING 13 BUILDING-GEN-V2 ROOFTOP PENTHOUSE PARTS (8 LOWER + 5 UPPER) ===")
    for pid, layer, role, fn, exp_sz, is_grounded in PART_SPECS:
        cv = fn()
        out_path = PARTS_DIR / f"{pid}.png"
        cv.save(out_path)
        assert (cv.w, cv.h) == exp_sz, f"{pid}: size {(cv.w, cv.h)} != {exp_sz}"

        rep = verify_part_image(out_path, pal, max_interior_dark0_ratio=0.28)
        assert rep.ok, f"{pid} failed verify_part_image: {rep.errors}"

        im = cv.to_image()
        sha = pixel_sha256(im)
        part_imgs[pid] = im

        bot_lum4: float | None = None
        bot_str = "overlay-clear-bg" if layer == "upper" else "-"
        if is_grounded:
            bot2, curb4 = compute_ground_curb_lums(im)
            assert bot2 <= 95.0 and curb4 <= 95.0, (
                f"{pid}: ungrounded base curb bot2={bot2:.1f} curb4={curb4:.1f}"
            )
            bot_lum4 = round(curb4, 2)
            bot_str = f"botLum4={curb4:4.1f} botLum2={bot2:4.1f}"
        elif layer == "upper":
            verify_overlay_transparency(im, pid)

        part_records.append(
            {
                "id": pid,
                "file": f"parts/{pid}.png",
                "layer": layer,
                "role": role,
                "widthTiles": rep.width // 16,
                "heightTiles": rep.height // 16,
                "widthPx": rep.width,
                "heightPx": rep.height,
                "opaquePx": rep.opaque_pixels,
                "uniqueColors": rep.unique_colors,
                "dark0Ratio": round(rep.interior_dark0_ratio, 4),
                "botLum4": bot_lum4,
                "pixelSha256": sha,
            }
        )
        print(
            f"[PASS] {pid:20s} [{layer:5s}] {rep.width:2d}x{rep.height:2d} "
            f"op={rep.opaque_pixels:3d} col={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} {bot_str:25s} sha={sha[:12]}"
        )

    verify_vertical_parapet_edges(part_imgs["mc-rfp2-roof-l"], part_imgs["mc-rfp2-roof-r"])
    print("[PASS] Vertical parapet check: 0px diagonal slant across y=5..31 on West & East edges!")

    diff_roof = int((np.asarray(part_imgs["mc-rfp2-roof-mA"]) != np.asarray(part_imgs["mc-rfp2-roof-mB"])).any(axis=-1).sum())
    diff_wall = int((np.asarray(part_imgs["mc-rfp2-wall-mA"]) != np.asarray(part_imgs["mc-rfp2-wall-mB"])).any(axis=-1).sum())
    assert diff_roof >= 80 and diff_wall >= 80, f"mA/mB too similar: roof={diff_roof}, wall={diff_wall}"
    print(f"[PASS] Distinctness: intact roof mA!=mB ({diff_roof}px), intact wall mA!=mB ({diff_wall}px)")

    print("\n=== 2. VERIFYING HORIZONTAL SEAMS ON LOWER PARAPET SLABS & CONCRETE WALLS ===")
    roof_pairs = [
        ("mc-rfp2-roof-l", "mc-rfp2-roof-mA"),
        ("mc-rfp2-roof-l", "mc-rfp2-roof-mB"),
        ("mc-rfp2-roof-mA", "mc-rfp2-roof-mA"),
        ("mc-rfp2-roof-mA", "mc-rfp2-roof-mB"),
        ("mc-rfp2-roof-mB", "mc-rfp2-roof-mA"),
        ("mc-rfp2-roof-mB", "mc-rfp2-roof-mB"),
        ("mc-rfp2-roof-mA", "mc-rfp2-roof-r"),
        ("mc-rfp2-roof-mB", "mc-rfp2-roof-r"),
    ]
    max_roof_dl = 0.0
    for a, b in roof_pairs:
        _, _, max_dl = verify_horizontal_seam(part_imgs[a], part_imgs[b], f"{a}->{b}")
        max_roof_dl = max(max_roof_dl, max_dl)

    wall_lefts = ["mc-rfp2-wall-l", "mc-rfp2-wall-mA", "mc-rfp2-wall-mB"]
    wall_rights = ["mc-rfp2-wall-mA", "mc-rfp2-wall-mB", "mc-rfp2-wall-r"]
    max_wall_dl = 0.0
    for a in wall_lefts:
        for b in wall_rights:
            _, _, max_dl = verify_horizontal_seam(part_imgs[a], part_imgs[b], f"{a}->{b}")
            max_wall_dl = max(max_wall_dl, max_dl)
    print(
        f"[PASS] All {len(roof_pairs)} roof joins (max_dL={max_roof_dl:.1f}) & "
        f"{len(wall_lefts) * len(wall_rights)} wall joins (max_dL={max_wall_dl:.1f}) have alphaMismatch=0!"
    )

    print("\n=== 3. COMPILING 3 TRUE 2-LAYER COMPOUNDS (LOWER + UPPER -> FLAT, PIXELDIFF == 0) ===")
    atlas = LayeredTileAtlas()
    compiled_entries: list[dict[str, Any]] = []
    compound_imgs: dict[str, dict[str, Image.Image]] = {}

    for rec in COMPOUND_RECIPES:
        entry, imgs = compile_2layer_compound(rec, part_imgs, atlas, pal)
        compiled_entries.append(entry)
        compound_imgs[rec["slug"]] = imgs
        print(
            f"[2-LAYER] {entry['slug']:14s} {entry['width']}x{entry['height']} "
            f"lowerOnly={entry['lowerOnlyCells']:2d} dual={entry['dualCells']:2d} "
            f"pixelDiff={entry['pixelDiff']} botLum4={entry['botLum4Flat']:4.1f} "
            f"flatSha={entry['flatSha256'][:12]}"
        )

    pack_doc = {
        "schema": "oprn-building-gen-v2-pack/1",
        "packSlug": "rooftop-penthouse-v2",
        "title": "School Rooftop Stairwell & Utility Penthouse Kit (True 2-Layer building-gen-v2)",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "gates": {
            "pv": 0,
            "av": 0,
            "pureBlackPx": 0,
            "maxDark0Ratio": 0.28,
            "maxBotLum": 95.0,
            "pixelDiff": 0,
            "diagonalRoofSlantPx": 0,
        },
        "lowerPartsCount": sum(1 for p in part_records if p["layer"] == "lower"),
        "upperPartsCount": sum(1 for p in part_records if p["layer"] == "upper"),
        "newPartsCount": len(part_records),
        "typesCount": len(compiled_entries),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": 0,
        "overlapErrors": 0,
        "parts": part_records,
        "compounds": compiled_entries,
        "buildings": compiled_entries,
    }
    PACK_SPEC_PATH.write_text(
        json.dumps(pack_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    build_parts_qa_sheet(part_imgs)
    build_assembled_qa_sheet(compound_imgs)
    print(f"\n[PACK]  {PACK_SPEC_PATH}")
    print(f"[SHEET] {SHEET_PARTS_PATH}")
    print(f"[SHEET] {SHEET_ASSEMBLED_PATH}")


if __name__ == "__main__":
    main()
