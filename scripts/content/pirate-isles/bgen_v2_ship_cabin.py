#!/usr/bin/env python3
"""TRUE `building-gen-v2` 2-Layer `026` Flat-Roof Pirate Ship Stern Cabin Kit.

Carbon Medium (`gemini-4-carbon`, `thought_level: "medium"`) procedural pixel-art
generator for OpenRPGMaker (`pirate_isles`), strictly locked to:
  `harness/building-gen/palettes/pirate-isles.json` (`pv=0`, `av=0`, `#000000=0px`).

Fixes both architectural defects from v1 (`ship-cabin-mod`):
  1. ZERO diagonal trapezoid roof edges (`／───＼` banned!):
     Follows `building-gen-v2` `026` flat-roof architecture (`cat12` Building #03)
     with 100% crisp VERTICAL outer left & right parapet edges (`x=0` on `roof-l`,
     `x=15` on `roof-r`), flat horizontal 3/4 poop-deck teak planking, low carved
     oak & brass parapet balustrade, and a clean horizontal eave fascia shadow line.
  2. TRUE `building-gen-v2` 2-Layer Modular Separation (`lower` + `upper`, `pixelDiff == 0`):
     - `lower` intact base parts (8 parts in `tiledata/pirate-isles/ship-cabin-v2/parts/`):
         1. pi-scab2-roof-l.png      (16x32, 1x2 — vertical left parapet + flat poop-deck + eave)
         2. pi-scab2-roof-mA.png     (16x32, 1x2 — mid flat poop-deck slab A, seamless E-W)
         3. pi-scab2-roof-mB.png     (16x32, 1x2 — mid flat poop-deck slab B w/ flush deck cleat)
         4. pi-scab2-roof-r.png      (16x32, 1x2 — vertical right parapet + SE shade + eave)
         5. pi-scab2-wall-l.png      (16x64, 1x4 — port corner pillar + bracket + sill)
         6. pi-scab2-wall-mA.png     (16x64, 1x4 — intact horizontal teak wall bay A)
         7. pi-scab2-wall-mB.png     (16x64, 1x4 — intact horizontal teak wall bay B w/ rivets)
         8. pi-scab2-wall-r.png      (16x64, 1x4 — starboard corner pillar + SE shade + sill)
     - `upper` transparent overlay parts (6 parts in `tiledata/pirate-isles/ship-cabin-v2/parts/`):
         9. pi-scab2-ov-window.png   (32x32, 2x2 — glowing diamond-leaded stern cabin window)
        10. pi-scab2-ov-door.png     (16x48, 1x3 — arched captain's door + lanterns + compass)
        11. pi-scab2-ov-porthole.png (16x32, 1x2 — round riveted brass porthole + drop shadow)
        12. pi-scab2-ov-skylight.png (32x16, 2x1 — raised 3/4 brass-framed glass roof skylight)
        13. pi-scab2-ov-strap.png    (16x48, 1x3 — vertical riveted iron strap + brass ring)
        14. pi-scab2-ov-helm.png     (32x32, 2x2 — raised poop-deck ship's wheel & binnacle)

Emits:
  - `tiledata/pirate-isles/ship-cabin-v2/parts/*.png` (all 14 parts)
  - `tiledata/pirate-isles/ship-cabin-v2/pack_spec.json`
  - 3 TRUE 2-Layer assembled compounds (`compact-5x6`, `standard-7x6`, `galleon-9x6`)
    with separate `lower.png`, `upper.png`, and `flat.png` (`pixelDiff == 0`)
  - `tiledata/pirate-isles/ship-cabin-v2/sheet_parts_4x.png`
  - `tiledata/pirate-isles/ship-cabin-v2/sheet_assembled_4x.png`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Sequence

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

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
DECK_TERRAIN_PATH = (
    ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces" / "pi-ship-deck-terrain.png"
)
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "ship-cabin-v2"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
PACK_SPEC_PATH = OUT_ROOT / "pack_spec.json"
SHEET_PARTS_PATH = OUT_ROOT / "sheet_parts_4x.png"
SHEET_ASSEMBLED_PATH = OUT_ROOT / "sheet_assembled_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)
        return path


# ==============================================================================
# LOWER LAYER 1..4: `026` Flat-Roof Poop-Deck Slab & Vertical Parapet (16x32)
# ==============================================================================
def canonical_roof_row_color(y: int) -> RGBA:
    """Exact horizontal E-W seam column profile shared across all flat-roof tiles.

    100% opaque across y = 0..31:
      - y = 0..5:   Rear (north) low carved oak & brass parapet balustrade
      - y = 6..21:  4 horizontal 4px courses of weathered teak poop-deck planking
      - y = 22..27: Front (south) low carved oak & brass parapet balustrade
      - y = 28..31: Clean horizontal eave cornice fascia & drip-edge shadow line
    """
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    yl = R["yellow"]

    # Rear (north) low parapet balustrade (y = 0..5)
    if y == 0:
        return dw[0]   # Crisp straight horizontal north parapet top contour
    if y == 1:
        return yl[4]   # Continuous inlaid brass top handrail
    if y == 2:
        return cha[5]  # Carved sunlit teak upper rail
    if y == 3:
        return dw[2]   # Recessed dark balustrade trough
    if y == 4:
        return wd[2]   # Lower balustrade shadow recess
    if y == 5:
        return cha[3]  # Rear parapet inner deck curb shoe

    # Flat horizontal 3/4 weathered teak poop-deck plank courses (y = 6..21, 4x4px)
    if 6 <= y <= 21:
        course = (y - 6) // 4
        ry = (y - 6) % 4
        if course == 0 and ry == 0:
            return dw[1]  # Crisp cast shadow directly south of north parapet curb
        if ry == 0:
            return cd[4] if course % 2 == 1 else fw[4]  # Sunlit plank top bevel
        if ry == 1:
            return fw[3] if course != 2 else sl[3]      # Weathered teak upper grain
        if ry == 2:
            return fw[2] if course in (0, 3) else sl[3] # Teak heartwood body
        return fw[1] if course < 3 else dw[2]           # Pitch-caulked horizontal plank seam

    # Front (south) low parapet balustrade (y = 22..27)
    if y == 22:
        return dw[1]   # Inner edge contour of front parapet rail
    if y == 23:
        return yl[4]   # Gleaming continuous brass front handrail
    if y == 24:
        return cha[5]  # Sunlit carved teak front rail beam
    if y == 25:
        return wd[2]   # Recessed dark balustrade fascia between balusters
    if y == 26:
        return dw[2]
    if y == 27:
        return cha[3]  # Front parapet plinth molding

    # Horizontal overhanging eave fascia below parapet (y = 28..31)
    if y == 28:
        return cha[6]  # Sunlit projecting cornice lip
    if y == 29:
        return cha[4]  # Molded teak cornice fascia
    if y == 30:
        return wd[2]   # Dentil soffit band (brass dentils placed every 8px)
    return dw[0]       # Crisp horizontal bottom eave shadow line (y = 31)


def fill_canonical_roof_span(
    cv: Canvas,
    x0: int = 0,
    x1: int | None = None,
    *,
    stagger_seed: int = 0,
) -> None:
    """Paint repeatable flat poop-deck planks + low parapet across [x0..x1].

    Preserves `canonical_roof_row_color(y)` on seam columns x=0 and x=cv.w-1.
    """
    if x1 is None:
        x1 = cv.w - 1
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]

    for y in range(32):
        cv.hline(x0, x1, y, canonical_roof_row_color(y))

    ix0 = max(x0, 1)
    ix1 = min(x1, cv.w - 2)
    if ix0 > ix1:
        return

    # Subtle NW brass glints along rear & front handrails (away from seam cols)
    for gx in range(ix0, ix1 + 1):
        if gx % 8 in (2, 3, 4):
            cv.p(gx, 1, yl[5])
            cv.p(gx, 23, yl[5])

    # Turned teak balusters at 8px pitch: x in (2..4) and (10..12)
    # Interior gap = 5px (5..9); cross-seam gap = 5px (13,14,15,0,1) -> 100% uniform!
    for bx in (2, 10):
        if bx >= ix0 and bx + 2 <= ix1:
            # Rear balustrade post (y = 3..4) + brass pin cap on rail
            cv.vline(bx, 3, 4, dw[1])
            cv.vline(bx + 1, 3, 4, cha[5])
            cv.vline(bx + 2, 3, 4, cha[3])
            cv.p(bx + 1, 1, yl[5])

            # Front balustrade post (y = 25..26) + brass pin cap
            cv.vline(bx, 25, 26, dw[1])
            cv.vline(bx + 1, 25, 26, cha[5])
            cv.vline(bx + 2, 25, 26, cha[3])
            cv.p(bx + 1, 23, yl[5])

    # Flat poop-deck horizontal plank butt joints, treenail pegs & sea-weathered grain
    butt_offsets = (
        (4 + stagger_seed * 5) % 10 + 3,
        (10 + stagger_seed * 3) % 10 + 3,
        (6 + stagger_seed * 7) % 10 + 3,
        (12 + stagger_seed * 5) % 10 + 3,
    )
    for course in range(4):
        y_top = 6 + course * 4
        jx = butt_offsets[course]
        if ix0 + 1 <= jx <= ix1 - 1:
            cv.vline(jx, y_top, y_top + 2, fw[1] if course > 0 else dw[1])
            # End-grain highlight & tiny wooden treenail peg flanking joint
            if course > 0:
                cv.p(jx + 1, y_top, cd[5] if course % 2 else fw[4])
            cv.p(jx - 1, y_top + 1, dw[2])
            if jx + 2 <= ix1:
                cv.p(jx + 2, y_top + 1, cd[3])

        for x in range(ix0, ix1 + 1):
            if x == jx:
                continue
            h = (x * 7 + course * 13 + stagger_seed * 17) % 13
            if h == 0 and course > 0:
                cv.p(x, y_top + 1, cd[4])
            elif h == 5:
                cv.p(x, y_top + 2, fw[2] if course in (1, 2) else sl[2])
            elif h == 9 and course > 0:
                cv.p(x, y_top, fw[3])

    # Gleaming 2px brass dentil studs on overhanging eave fascia (y = 30, 8px pitch)
    for dx in (3, 11):
        if dx >= ix0 and dx + 1 <= ix1:
            cv.p(dx, 30, yl[4])
            cv.p(dx + 1, 30, og[3])


def build_roof_l() -> Canvas:
    """1. pi-scab2-roof-l.png (16x32, 1x2) — Flat-roof port end-cap.

    100% VERTICAL outer left edge at x=0 across y=0..31 (ZERO diagonal slant!):
    - Crisp vertical left oak & brass parapet wall (x=0..4, y=0..27)
    - Flush square brass-capped NW & SW corner newel posts
    - 1px NW->SE cast shadow (x=5, y=6..21) onto flat horizontal poop-deck planks
    - Clean horizontal eave fascia & drip shadow at y=28..31 (x=0..15)
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    fill_canonical_roof_span(cv, 0, 15, stagger_seed=1)

    # Vertical Left Parapet Coping Wall (x=0..4, y=0..27) — 100% straight vertical x=0!
    for y in range(0, 28):
        cv.p(0, y, dw[0])       # Razor-crisp vertical outer left silhouette edge!
        if 1 <= y <= 26:
            cv.p(1, y, cha[6] if y % 7 != 0 else cha[4])  # Sunlit NW outer teak coping
            cv.p(2, y, yl[4] if y % 6 != 0 else og[3])    # Continuous inlaid vertical brass rail
            cv.p(3, y, cha[4])                            # Inner coping bevel
            cv.p(4, y, dw[1])                             # Crisp inner parapet drop wall
        # Subtle 1px cast shadow from vertical left parapet onto horizontal deck planks
        if 6 <= y <= 21:
            cv.p(5, y, dw[1] if (y - 6) % 4 == 3 else fw[1])

    # Mid-span side parapet stanchion tie-joint & brass rivet (x=1..3, y=13..14)
    cv.hline(1, 3, 13, dw[1])
    cv.p(1, 14, cha[6])
    cv.p(2, 14, cr[6])
    cv.p(3, 14, yl[4])

    # Flush Square NW Corner Brass-Capped Newel Post (x=0..4, y=0..5)
    cv.rect(0, 0, 4, 5, dw[0])
    cv.rect(1, 1, 3, 4, cha[5])
    cv.p(1, 1, cr[6])
    cv.p(2, 1, yl[5])
    cv.p(3, 1, yl[4])
    cv.p(1, 2, yl[5])
    cv.p(2, 2, og[4])
    cv.p(3, 2, cha[4])

    # Flush Square SW Corner Brass-Capped Newel Post (x=0..4, y=22..27)
    cv.rect(0, 22, 4, 27, dw[0])
    cv.rect(1, 23, 3, 26, cha[5])
    cv.p(1, 23, cr[6])
    cv.p(2, 23, yl[5])
    cv.p(3, 23, yl[4])
    cv.p(1, 24, yl[5])
    cv.p(2, 24, og[4])
    cv.p(3, 24, cha[4])

    # Vertical Left End of Horizontal Eave Fascia (y=28..31, x=0..14)
    cv.p(0, 28, dw[0])
    cv.p(1, 28, yl[5])  # Corner brass cornice cap glint
    cv.hline(2, 14, 28, cha[6])

    cv.p(0, 29, dw[0])
    cv.p(1, 29, cha[6])
    cv.hline(2, 14, 29, cha[4])

    cv.p(0, 30, dw[0])
    cv.p(1, 30, cha[4])
    cv.p(3, 30, yl[4])
    cv.p(4, 30, og[3])
    cv.hline(5, 10, 30, wd[2])
    cv.p(11, 30, yl[4])
    cv.p(12, 30, og[3])

    cv.hline(0, 14, 31, dw[0])

    # Guarantee right seam column x=15 is 100% canonical
    for y in range(32):
        cv.p(15, y, canonical_roof_row_color(y))

    return cv


def build_roof_mA() -> Canvas:
    """2. pi-scab2-roof-mA.png (16x32, 1x2) — Mid flat poop-deck slab A (seamless E-W)."""
    cv = Canvas(16, 32)
    fill_canonical_roof_span(cv, 0, 15, stagger_seed=0)
    return cv


def build_roof_mB() -> Canvas:
    """3. pi-scab2-roof-mB.png (16x32, 1x2) — Mid flat poop-deck slab B.

    Subtly varied staggered plank joints + low-profile flush teak deck-seam plate
    & twin bronze tie-down ring cleats set harmoniously into the flat poop-deck planks
    (16px seamless E-W, mB != mA).
    """
    cv = Canvas(16, 32)
    fill_canonical_roof_span(cv, 0, 15, stagger_seed=3)

    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]

    # Flush inlaid teak deck-hatch seam & twin low-profile bronze deck cleats (x=4..11, y=14..17)
    cv.hline(4, 11, 14, cd[4])
    cv.vline(4, 14, 16, fw[1])
    cv.vline(11, 14, 16, fw[1])
    cv.hline(5, 10, 15, fw[3])
    cv.hline(5, 10, 16, fw[2])
    # Twin recessed bronze tie-down cleats at x=5..6 and x=9..10
    cv.p(5, 15, yl[4])
    cv.p(6, 15, og[3])
    cv.p(9, 15, yl[4])
    cv.p(10, 15, og[3])
    cv.p(5, 16, dw[2])
    cv.p(9, 16, dw[2])

    return cv


def build_roof_r() -> Canvas:
    """4. pi-scab2-roof-r.png (16x32, 1x2) — Flat-roof starboard end-cap.

    100% VERTICAL outer right edge at x=15 across y=0..31 (ZERO diagonal slant!):
    - Crisp vertical right oak & brass parapet wall (x=11..15, y=0..27) with SE shading
    - Flush square brass-capped NE & SE corner newel posts
    - Clean horizontal eave fascia & drip shadow at y=28..31 (x=0..15)
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]

    fill_canonical_roof_span(cv, 0, 15, stagger_seed=2)

    # Vertical Right Parapet Coping Wall (x=11..15, y=0..27) — 100% straight vertical x=15!
    for y in range(0, 28):
        cv.p(15, y, dw[0])      # Razor-crisp vertical outer right silhouette edge!
        if 1 <= y <= 26:
            cv.p(11, y, dw[1])                            # Inner parapet drop rim
            cv.p(12, y, cha[5] if y % 7 != 0 else cha[3]) # NW-lit inner teak coping edge
            cv.p(13, y, yl[3] if y % 6 != 0 else og[2])   # Shaded vertical brass rail strip
            cv.p(14, y, cha[2])                           # Shaded starboard outer teak bevel

    # Mid-span starboard parapet stanchion tie-joint (x=12..14, y=13..14)
    cv.hline(12, 14, 13, dw[1])
    cv.p(12, 14, cha[5])
    cv.p(13, 14, yl[4])
    cv.p(14, 14, og[2])

    # Flush Square NE Corner Brass-Capped Newel Post (x=11..15, y=0..5)
    cv.rect(11, 0, 15, 5, dw[0])
    cv.rect(12, 1, 14, 4, cha[3])
    cv.p(12, 1, yl[5])
    cv.p(13, 1, yl[4])
    cv.p(14, 1, og[3])
    cv.p(12, 2, yl[4])
    cv.p(13, 2, og[3])
    cv.p(14, 2, cha[2])

    # Flush Square SE Corner Brass-Capped Newel Post (x=11..15, y=22..27)
    cv.rect(11, 22, 15, 27, dw[0])
    cv.rect(12, 23, 14, 26, cha[3])
    cv.p(12, 23, yl[5])
    cv.p(13, 23, yl[4])
    cv.p(14, 23, og[3])
    cv.p(12, 24, yl[4])
    cv.p(13, 24, og[3])
    cv.p(14, 24, cha[2])

    # Vertical Right End of Horizontal Eave Fascia (y=28..31, x=1..15)
    cv.hline(1, 11, 28, cha[6])
    cv.hline(12, 13, 28, cha[4])
    cv.p(14, 28, og[3])
    cv.p(15, 28, dw[0])

    cv.hline(1, 11, 29, cha[4])
    cv.hline(12, 14, 29, cha[2])
    cv.p(15, 29, dw[0])

    cv.hline(1, 14, 30, wd[2])
    cv.p(3, 30, yl[4])
    cv.p(4, 30, og[3])
    cv.p(11, 30, yl[3])
    cv.p(12, 30, og[2])
    cv.p(14, 30, dw[2])
    cv.p(15, 30, dw[0])

    cv.hline(1, 15, 31, dw[0])

    # Guarantee left seam column x=0 is 100% canonical
    for y in range(32):
        cv.p(0, y, canonical_roof_row_color(y))

    return cv


# ==============================================================================
# LOWER LAYER 5..8: Intact Cabin Bulkhead Wall Bays (16x64, 1x4)
# ==============================================================================
def canonical_wall_row_color(y: int) -> RGBA:
    """Exact horizontal E-W seam column profile shared across all lower wall tiles.

    - y = 0..5:   Under-eave cast shadow & carved top cornice fascia
    - y = 6..45:  10 courses of 4px horizontal dark-teak ship strake planking
    - y = 46..49: Carved crimson-mahogany & teak waist / dado molding band
    - y = 50..57: 2 courses of lower 4px horizontal dark-teak strake planking
    - y = 58..62: Grounded dark-teak deck-sill coaming (`botLum <= 95`)
    - y = 63:     1px deck contact shadow (`ink[0]`)
    """
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    mp = R["maple"]
    rd = R["red"]

    # Under-eave cast shadow & carved top cornice fascia (y = 0..5)
    if y == 0:
        return dw[0]
    if y == 1:
        return dw[1]
    if y == 2:
        return wd[2]
    if y == 3:
        return cha[4]  # Carved teak upper cornice molding
    if y == 4:
        return cha[2]
    if y == 5:
        return dw[1]

    # Upper 10 courses of 4px horizontal dark-teak strake planking (y = 6..45)
    if 6 <= y <= 45:
        course = (y - 6) // 4
        ry = (y - 6) % 4
        if ry == 0:
            return dw[1]  # Pitch-caulked horizontal strake seam
        if ry == 1:
            return cha[3] if (course % 2 == 0) else wd[3]  # Overhead-lit plank top bevel
        if ry == 2:
            return wd[2]  # Rich dark-teak heartwood face
        return dw[2]      # Lower strake roundoff

    # Carved crimson-mahogany & teak waist molding band (y = 46..49)
    if y == 46:
        return dw[1]
    if y == 47:
        return cha[4]
    if y == 48:
        return rd[2]   # Rich pirate-crimson / oxblood waist molding stripe
    if y == 49:
        return mp[1]

    # Lower 2 courses of 4px horizontal dark-teak strakes (y = 50..57)
    if 50 <= y <= 57:
        ry = (y - 50) % 4
        if ry == 0:
            return dw[1]
        if ry == 1:
            return wd[3]
        if ry == 2:
            return wd[2]
        return dw[2]

    # Grounded dark-teak deck-sill waterway molding + 1px contact shadow (y = 58..63)
    if y == 58:
        return dw[1]
    if y == 59:
        return cha[3]  # Beveled top lip of dark-teak deck sill
    if y == 60:
        return wd[2]   # Solid teak sill face
    if y == 61:
        return dw[2]   # Lower sill chamfer
    if y == 62:
        return dw[1]   # Grounded dark sill shoe
    return ink[0]      # 1px deck contact shadow (y = 63)


def fill_canonical_wall_span(
    cv: Canvas,
    x0: int = 0,
    x1: int | None = None,
    *,
    stagger_seed: int = 0,
    add_fascia_studs: bool = True,
    extra_rivets: bool = False,
) -> None:
    """Paint seamless intact dark-teak cabin bulkhead across [x0..x1].

    Preserves `canonical_wall_row_color(y)` at seam columns x=0 and x=cv.w-1.
    """
    if x1 is None:
        x1 = cv.w - 1
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    rd = R["red"]

    for y in range(64):
        cv.hline(x0, x1, y, canonical_wall_row_color(y))

    ix0 = max(x0, 1)
    ix1 = min(x1, cv.w - 2)
    if ix0 > ix1:
        return

    # Subtle brass cornice studs at y=3, crimson waist highlights, & steel sill bolts at y=60
    if add_fascia_studs:
        for tx in range(0, cv.w, 16):
            for off in (4, 12):
                sx = tx + off
                if ix0 <= sx <= ix1:
                    cv.p(sx, 3, yl[4])
                    cv.p(sx, 60, st[3])
            for coff in (3, 7, 11):
                cx = tx + coff
                if ix0 <= cx <= ix1:
                    cv.p(cx, 48, rd[3])

    # Staggered vertical plank butt-joints, brass treenail rivets & organic teak grain
    course_starts = [6 + c * 4 for c in range(10)] + [50 + c * 4 for c in range(2)]
    for c_idx, y_c in enumerate(course_starts):
        for tile_off in range(0, cv.w, 16):
            local_j = ((c_idx * 7 + stagger_seed * 5 + (tile_off // 16) * 3) % 9) + 3
            jx = tile_off + local_j
            if ix0 + 1 <= jx <= ix1 - 1:
                cv.vline(jx, y_c + 1, y_c + 3, dw[1])
                cv.p(jx + 1, y_c + 1, cha[4] if c_idx < 10 else cha[3])
                if c_idx % 2 == 0 and jx - 2 >= ix0:
                    cv.p(jx - 2, y_c + 2, yl[3] if c_idx < 10 else cha[4])
                elif c_idx % 2 == 1 and jx + 2 <= ix1:
                    cv.p(jx + 2, y_c + 2, og[3] if c_idx < 7 else cha[4])

        # Subtle horizontal woodgrain modulation
        for x in range(ix0, ix1 + 1):
            if cv.get(x, y_c + 2) != wd[2]:
                continue
            g = (x * 11 + c_idx * 17 + stagger_seed * 23) % 13
            if g == 0:
                cv.p(x, y_c + 2, cha[2])
            elif g == 3:
                cv.p(x, y_c + 2, wd[3])
            elif g == 7:
                cv.p(x, y_c + 3, dw[3])

    # Variant B subtle bronze scarph-joint rivets & warm treenail pairs (clean, non-speckled)
    if extra_rivets:
        for bx, yc in ((4, 14), (11, 26), (5, 38), (10, 50)):
            if ix0 + 1 <= bx <= ix1 - 1:
                cv.vline(bx, yc + 1, yc + 3, dw[1])
                cv.p(bx - 1, yc + 2, og[3])
                cv.p(bx + 1, yc + 1, cha[4])
                cv.p(bx + 1, yc + 2, yl[3] if yc < 45 else og[2])


def build_wall_l() -> Canvas:
    """5. pi-scab2-wall-l.png (16x64, 1x4) — Port corner structural timber pillar.

    2px crisp vertical eave overhang under `roof-l` (`x=2..7` vertical corner pillar,
    matching `cat12` Building #03) + carved teak & gilded scroll corner bracket +
    horizontal teak hull planking + crimson waist molding + dark grounded deck sill.
    """
    cv = Canvas(16, 64)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    rd = R["red"]

    fill_canonical_wall_span(cv, 7, 15, stagger_seed=1, add_fascia_studs=False)
    cv.p(12, 3, yl[4])
    cv.p(11, 48, rd[3])
    cv.p(13, 60, st[3])

    # Port Structural Corner Timber Pillar (x=2..7, y=0..57 — 100% vertical x=2!)
    for y in range(0, 58):
        under_eave = y <= 2
        cv.p(2, y, dw[0])  # Crisp straight vertical port wall contour (2px inset under roof x=0!)
        if under_eave:
            cv.p(3, y, dw[1])
            cv.p(4, y, dw[2] if y == 2 else dw[1])
            cv.p(5, y, dw[1])
            cv.p(6, y, dw[2])
            cv.p(7, y, dw[1])
        else:
            cv.p(3, y, cha[6] if (4 <= y <= 28 and y % 6 != 0) else cha[5])
            cv.p(4, y, cha[5] if y < 44 else cha[4])
            cv.p(5, y, cha[3] if (8 <= y <= 54) else cha[4])  # Vertical carved flute
            cv.p(6, y, cha[4] if y < 40 else cha[3])
            cv.p(7, y, dw[1])  # Inner pillar rebate
            if y >= 13 and cv.get(8, y) in (wd[2], wd[3], cha[3]):
                cv.p(8, y, dw[2])  # 1px east cast shadow onto hull planks

    # Pillar upper capital brass collar ring (x=3..6, y=3..6)
    cv.hline(3, 6, 3, cha[6])
    cv.hline(3, 6, 4, yl[4])
    cv.p(3, 4, yl[5])
    cv.hline(3, 6, 5, cha[4])
    cv.hline(3, 7, 6, dw[1])

    # Pillar crimson-trimmed waist collar aligning with y=46..49 waist molding
    cv.hline(3, 6, 46, dw[1])
    cv.hline(3, 6, 47, cha[5])
    cv.p(3, 47, cha[6])
    cv.hline(3, 6, 48, rd[3])
    cv.p(6, 48, rd[2])
    cv.hline(3, 6, 49, dw[1])

    # Gleaming brass drift-bolts down the port corner pillar
    for by in (15, 27, 38, 53):
        cv.p(4, by, yl[5])
        cv.p(5, by, og[3])
        cv.p(4, by + 1, dw[2])

    # Carved Teak & Gilded Corbel Scroll Bracket under eave (x=7..12, y=2..11)
    bracket_rows = [
        (2, 7, 12, cha[5]),
        (3, 7, 12, cha[6]),
        (4, 7, 11, cha[4]),
        (5, 7, 11, cha[4]),
        (6, 7, 10, cha[4]),
        (7, 7, 10, cha[3]),
        (8, 7, 9, cha[4]),
        (9, 7, 9, cha[3]),
        (10, 7, 8, cha[4]),
        (11, 7, 8, cha[3]),
    ]
    for by, bx0, bx1, bcol in bracket_rows:
        cv.hline(bx0, bx1, by, bcol)
        cv.p(bx1 + 1, by, dw[1])
    cv.p(8, 3, yl[5])
    cv.p(9, 4, yl[4])
    cv.p(8, 5, og[3])
    cv.p(8, 12, dw[1])

    # Grounded Flared Oak Deck-Knee Base Sill + 1px Contact Shadow (x=1..15, y=57..63)
    cv.hline(2, 8, 57, dw[0])
    cv.hline(3, 7, 57, cha[4])
    for y in range(58, 63):
        cv.p(1, y, dw[0])
    cv.hline(2, 8, 58, cha[5])
    cv.hline(2, 8, 59, cha[4])
    cv.hline(2, 8, 60, wd[3])
    cv.p(4, 60, yl[4])
    cv.p(5, 60, og[3])
    cv.hline(2, 8, 61, dw[2])
    cv.hline(2, 8, 62, dw[1])
    cv.p(9, 58, dw[1])
    cv.p(9, 59, cha[3])

    cv.hline(1, 15, 63, ink[0])

    # Guarantee right seam x=15 is 100% canonical
    for y in range(64):
        cv.p(15, y, canonical_wall_row_color(y))

    return cv


def build_wall_mA() -> Canvas:
    """6. pi-scab2-wall-mA.png (16x64, 1x4) — Intact horizontal teak planking bay A."""
    cv = Canvas(16, 64)
    fill_canonical_wall_span(cv, 0, 15, stagger_seed=0, add_fascia_studs=True, extra_rivets=False)
    return cv


def build_wall_mB() -> Canvas:
    """7. pi-scab2-wall-mB.png (16x64, 1x4) — Intact horizontal teak planking bay B.

    Staggered wood seams + disciplined brass hull-rivet rows (16px seamless E-W, mB != mA).
    """
    cv = Canvas(16, 64)
    fill_canonical_wall_span(cv, 0, 15, stagger_seed=4, add_fascia_studs=True, extra_rivets=True)
    return cv


def build_wall_r() -> Canvas:
    """8. pi-scab2-wall-r.png (16x64, 1x4) — Starboard corner structural timber pillar.

    2px crisp vertical eave overhang under `roof-r` (`x=8..13` vertical corner pillar)
    with deeper NW->SE right-side shading + carved corbel bracket + grounded deck sill.
    """
    cv = Canvas(16, 64)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    rd = R["red"]

    fill_canonical_wall_span(cv, 0, 8, stagger_seed=3, add_fascia_studs=False)
    cv.p(3, 3, yl[4])
    cv.p(4, 48, rd[3])
    cv.p(2, 60, st[3])

    # Starboard Structural Corner Timber Pillar (x=8..13, y=0..57 — 100% vertical x=13!)
    for y in range(0, 58):
        under_eave = y <= 2
        cv.p(13, y, dw[0])  # Crisp straight vertical starboard wall contour (2px inset under roof x=15!)
        if under_eave:
            cv.p(8, y, dw[1])
            cv.p(9, y, dw[2])
            cv.p(10, y, dw[1])
            cv.p(11, y, dw[1])
            cv.p(12, y, dw[1])
        else:
            cv.p(8, y, dw[1])   # Inner pillar rebate
            cv.p(9, y, cha[4] if y < 42 else cha[3])   # Narrow NW-lit inner bevel
            cv.p(10, y, cha[3] if (8 <= y <= 54) else cha[4])
            cv.p(11, y, wd[2])  # Shaded east face
            cv.p(12, y, dw[2])  # Deep starboard corner shadow

    # Pillar upper capital brass collar ring (x=9..12, y=3..6)
    cv.hline(9, 12, 3, cha[4])
    cv.hline(9, 12, 4, yl[3])
    cv.p(9, 4, yl[4])
    cv.p(12, 4, og[2])
    cv.hline(9, 12, 5, cha[3])
    cv.hline(8, 12, 6, dw[1])

    # Pillar crimson-trimmed waist collar (x=9..12, y=46..49)
    cv.hline(9, 12, 46, dw[1])
    cv.hline(9, 12, 47, cha[4])
    cv.p(12, 47, cha[2])
    cv.hline(9, 12, 48, rd[2])
    cv.p(12, 48, rd[1])
    cv.hline(9, 12, 49, dw[1])

    # Shaded brass drift-bolts down starboard pillar
    for by in (15, 27, 38, 53):
        cv.p(10, by, yl[4])
        cv.p(11, by, og[2])
        cv.p(10, by + 1, dw[1])

    # Carved Teak Corbel Scroll Bracket under eave (x=3..8, y=2..11)
    bracket_rows = [
        (2, 3, 8, cha[4]),
        (3, 3, 8, cha[5]),
        (4, 4, 8, cha[4]),
        (5, 4, 8, cha[3]),
        (6, 5, 8, cha[3]),
        (7, 5, 8, wd[2]),
        (8, 6, 8, cha[3]),
        (9, 6, 8, wd[2]),
        (10, 7, 8, cha[3]),
        (11, 7, 8, wd[2]),
    ]
    for by, bx0, bx1, bcol in bracket_rows:
        cv.hline(bx0, bx1, by, bcol)
        cv.p(bx0 - 1, by, dw[1])
    cv.p(7, 3, yl[4])
    cv.p(6, 4, og[3])
    cv.p(7, 12, dw[1])

    # Grounded Flared Oak Deck-Knee Base Sill + 1px Contact Shadow (x=0..14, y=57..63)
    cv.hline(8, 12, 57, cha[3])
    cv.p(7, 57, dw[1])
    cv.p(13, 57, dw[0])

    for y in range(58, 63):
        cv.p(14, y, dw[0])
    cv.hline(7, 13, 58, cha[4])
    cv.p(13, 58, cha[2])
    cv.hline(7, 13, 59, cha[3])
    cv.p(13, 59, wd[2])
    cv.hline(7, 13, 60, wd[2])
    cv.p(10, 60, yl[3])
    cv.p(11, 60, og[2])
    cv.p(13, 60, dw[2])
    cv.hline(7, 13, 61, dw[2])
    cv.hline(7, 13, 62, dw[1])

    cv.hline(0, 14, 63, ink[0])

    # Guarantee left seam x=0 is 100% canonical
    for y in range(64):
        cv.p(0, y, canonical_wall_row_color(y))

    return cv


# ==============================================================================
# UPPER LAYER 9..14: Transparent Modular Overlays (100% transparent exterior!)
# ==============================================================================
def build_ov_window() -> Canvas:
    """9. pi-scab2-ov-window.png (32x32, 2x2) — Glowing diamond-leaded stern cabin window.

    100% transparent outside the cambered carved-teak casing, projecting sill,
    corbel brackets, and 1px SE drop shadow so it composites onto ANY lower wall!
    """
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]

    wx0, wx1 = 4, 27
    w_mid = 15.5

    # Cambered dark carved teak window casing (x=4..27, y=1..25)
    for x in range(wx0, wx1 + 1):
        arch_drop = int(round(2.0 * (((x - w_mid) / 11.5) ** 2)))
        yt = 1 + arch_drop
        cv.vline(x, yt, 25, dw[0])
        if wx0 + 1 <= x <= wx1 - 1:
            lit_jamb = cha[5] if x < 10 else (cha[4] if x < 22 else cha[3])
            cv.vline(x, yt + 1, 24, lit_jamb)
            cv.p(x, yt + 1, cha[6] if x < 18 else cha[5])
        if x == wx1:
            cv.vline(wx1 + 1, yt + 2, 25, dw[1])  # 1px SE outer frame drop shadow

    # Left jamb sunlit highlight & brass frame rivets + keystone pair
    cv.vline(wx0 + 1, 4, 24, cha[5])
    for sx, sy, scol in (
        (5, 6, yl[5]),
        (5, 14, yl[5]),
        (5, 22, yl[4]),
        (26, 6, yl[4]),
        (26, 14, og[4]),
        (26, 22, og[3]),
        (15, 2, yl[5]),
        (16, 2, og[4]),
    ):
        cv.p(sx, sy, scol)

    # Inner window sash rebate + Warm Candlelit Diamond-Leaded Glass (x=7..24, y=4..24)
    gx0, gx1 = 7, 24
    gy1 = 24
    w_cx, w_cy = 15.5, 14.5
    for gx in range(gx0 - 1, gx1 + 2):
        arch_g = int(round(1.5 * (((gx - w_mid) / 9.0) ** 2)))
        gy0 = 4 + arch_g
        cv.vline(gx, gy0, gy1 + 1, dw[0])
        if gx0 <= gx <= gx1:
            for gy in range(gy0 + 1, gy1 + 1):
                dist = math.hypot((gx - w_cx) * 0.92, (gy - w_cy) * 0.98)
                if dist < 2.5:
                    col = cr[6]
                elif dist < 4.7:
                    col = yl[5]
                elif dist < 7.2:
                    col = og[5]
                elif dist < 9.6:
                    col = og[4]
                elif dist < 11.8:
                    col = og[3]
                else:
                    col = rt[3]

                # Crisp 5px diamond-leaded bronze lattice cames (zero black ink)
                lx = gx - gx0
                ly = gy - 5
                if (lx + ly) % 5 == 0 or (lx - ly) % 5 == 0:
                    col = og[3] if dist < 5.0 else (og[2] if dist < 9.0 else rt[2])

                # NW upper-left glass specular glint
                if gx in (gx0 + 1, gx0 + 2) and gy in (gy0 + 2, gy0 + 3):
                    col = cr[6]
                cv.p(gx, gy, col)

    # Carved Teak & Gleaming Brass Cross-Mullion (x=15..16, y=14..15)
    cv.vline(15, 5, gy1, yl[5])
    cv.vline(16, 5, gy1, cha[3])
    cv.hline(gx0, gx1, 14, yl[4])
    cv.hline(gx0, 15, 14, yl[5])
    cv.hline(gx0, gx1, 15, cha[2])
    cv.p(15, 14, cr[6])
    cv.p(16, 14, yl[5])

    # Projecting Carved Teak Window Sill + Warm Amber Bounce Light (x=3..28, y=25..27)
    cv.rect(3, 25, 28, 27, dw[0])
    cv.hline(4, 27, 25, yl[4])
    cv.hline(8, 23, 25, yl[5])
    cv.hline(4, 27, 26, cha[4])
    cv.hline(20, 27, 26, cha[3])
    cv.p(29, 26, dw[1])
    cv.p(29, 27, dw[1])

    # Sill drop shadow & twin carved corbel brackets (y=28..30; y=31 stays CLEAR!)
    cv.hline(4, 29, 28, dw[1])
    for kbx, lit_b in ((6, cha[5]), (24, cha[4])):
        cv.rect(kbx - 1, 28, kbx + 2, 30, dw[1])
        cv.vline(kbx, 28, 29, lit_b)
        cv.vline(kbx + 1, 28, 29, cha[3] if lit_b == cha[5] else wd[2])
        cv.p(kbx, 29, yl[4])

    return cv


def build_ov_door() -> Canvas:
    """10. pi-scab2-ov-door.png (16x48, 1x3) — Arched captain's door + lanterns + compass.

    100% transparent outside the upper 8-point brass compass medallion (y=1..10),
    flanking glowing brass storm lanterns (y=14..23), arched iron-strapped oak door
    (y=12..46), and grounded threshold (y=43..47). Placed at ty=3 (wy=16..63).
    """
    cv = Canvas(16, 48)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    sl = R["soil"]
    cha = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # 1. Symmetric 10x10 8-Point Brass Compass-Rose Medallion above arch (x=3..12, y=1..10)
    cx_m, cy_m = 7.5, 5.5
    for y in range(1, 11):
        for x in range(3, 13):
            dist = math.hypot(x - cx_m, y - cy_m)
            if dist <= 4.7:
                if dist > 3.7:
                    cv.p(x, y, dw[0])
                elif dist > 2.7:
                    cv.p(x, y, cha[5] if (x + y) < 13 else cha[3])
                else:
                    cv.p(x, y, dw[1])

    compass_pts = [
        # N / S / W / E cardinal needles
        (7, 1, yl[5]), (8, 1, yl[4]),
        (7, 2, cr[6]), (8, 2, yl[5]),
        (7, 8, yl[4]), (8, 8, og[3]),
        (7, 9, yl[3]), (8, 9, og[2]),
        (3, 5, yl[5]), (3, 6, yl[4]),
        (4, 5, cr[6]), (4, 6, yl[5]),
        (11, 5, yl[4]), (11, 6, og[3]),
        (12, 5, og[3]), (12, 6, og[2]),
        # Diagonal NW / NE / SW / SE rays
        (5, 3, yl[5]), (10, 3, yl[4]),
        (5, 8, yl[4]), (10, 8, og[3]),
        # Center gilded compass hub
        (6, 5, yl[5]), (9, 5, og[4]),
        (6, 6, og[4]), (9, 6, og[3]),
        (7, 4, yl[5]), (8, 4, og[4]),
        (7, 7, og[4]), (8, 7, og[3]),
        (7, 5, cr[6]), (8, 5, yl[5]),
        (7, 6, yl[5]), (8, 6, og[4]),
    ]
    for px, py, pcol in compass_pts:
        cv.p(px, py, pcol)

    # 2. Arched Carved Teak Door Surround & Oak Door Leaf (x=1..14, y=13..47)
    for y in range(13, 47):
        for x in range(1, 15):
            if y < 20:
                dx_a = (x - 7.5) / 6.8
                dy_a = (y - 20.0) / 7.2
                if dx_a * dx_a + dy_a * dy_a > 1.0:
                    continue
            cv.p(x, y, dw[0])

    for y in range(14, 46):
        for x in range(2, 14):
            if y < 20:
                dx_a = (x - 7.5) / 5.8
                dy_a = (y - 20.0) / 6.1
                if dx_a * dx_a + dy_a * dy_a > 1.0:
                    continue
            cv.p(x, y, cha[5] if x < 8 else cha[3])

    # Gilded brass keystone crest at arch apex (x=6..9, y=12..15)
    cv.rect(6, 12, 9, 15, dw[0])
    cv.p(7, 12, yl[5])
    cv.p(8, 12, yl[4])
    cv.p(7, 13, cr[6])
    cv.p(8, 13, yl[5])
    cv.p(7, 14, yl[4])
    cv.p(8, 14, og[4])

    # Recessed Arched Oak Door Leaf (x=3..12, y=16..44)
    for y in range(16, 45):
        for x in range(3, 13):
            if y < 21:
                dx_d = (x - 7.5) / 5.0
                dy_d = (y - 21.0) / 5.2
                if dx_d * dx_d + dy_d * dy_d > 1.0:
                    continue
            if x in (3, 12) and y >= 20:
                col = dw[1]
            elif y < 21 and (((x - 7.5) / 4.1) ** 2 + ((y - 21.0) / 4.2) ** 2 > 1.0):
                col = dw[1]
            else:
                if x in (4, 5):
                    col = cha[5] if x == 4 else sl[3]
                elif x == 6:
                    col = dw[2]
                elif x in (7, 8):
                    col = cha[4] if x == 7 else sl[3]
                elif x == 9:
                    col = dw[2]
                else:
                    col = cha[4] if x == 10 else cha[3]
            cv.p(x, y, col)

    # Upper & lower recessed oak door panels (x=5..10)
    for py0, py1 in ((21, 28), (33, 41)):
        cv.rect(5, py0, 10, py1, dw[2])
        cv.rect(6, py0 + 1, 9, py1 - 1, cha[3])
        cv.hline(6, 9, py0 + 1, cha[2])
        cv.hline(6, 9, py1 - 1, cha[5])
        cv.vline(6, py0 + 2, py1 - 2, cha[4])

    # Twin Forged Wrought-Iron Strap Hinges (y=24..25 and y=37..38, x=3..9)
    for hy in (24, 37):
        cv.rect(3, hy, 9, hy + 1, kr[1])
        cv.hline(4, 8, hy, st[3])
        cv.p(5, hy, st[5])
        cv.p(7, hy, st[5])
        cv.p(9, hy, st[4])

    # Gleaming Brass Lockplate & Ring Handle (x=10..11, y=29..32)
    cv.rect(10, 29, 11, 32, dw[1])
    cv.p(10, 29, yl[5])
    cv.p(11, 29, og[4])
    cv.p(10, 30, cr[6])
    cv.p(11, 30, yl[5])
    cv.p(10, 31, yl[4])
    cv.p(11, 31, og[3])

    # Grounded Bronze-Edged Oak Threshold Sill + y=47 Deck Contact Shadow
    cv.hline(2, 13, 43, cha[4])
    cv.hline(4, 11, 43, yl[4])
    cv.hline(2, 13, 44, wd[2])
    cv.hline(2, 13, 45, dw[2])
    cv.hline(1, 14, 46, dw[1])
    cv.hline(1, 14, 47, ink[0])

    # 3. Flanking Warm Brass Wall Lantern Sconces (x=1..3 & x=12..14, y=13..22)
    for sx in (2, 13):
        cv.p(sx, 13, yl[4])
        cv.hline(sx - 1, sx + 1, 14, kr[1])
        cv.p(sx, 14, yl[5])
        cv.hline(sx - 1, sx + 1, 15, dw[0])
        for ly in range(16, 20):
            cv.p(sx - 1, ly, og[4] if ly in (17, 18) else dw[1])
            cv.p(sx, ly, cr[6] if ly == 17 else (yl[5] if ly == 18 else og[5]))
            cv.p(sx + 1, ly, og[3] if ly in (17, 18) else dw[1])
        cv.hline(sx - 1, sx + 1, 20, dw[0])
        cv.p(sx, 20, yl[4])
        cv.p(sx, 21, og[3])
        cv.p(sx, 22, dw[1])

    return cv


def build_ov_porthole() -> Canvas:
    """11. pi-scab2-ov-porthole.png (16x32, 1x2) — Riveted brass porthole overlay.

    100% transparent background outside the symmetric round riveted brass porthole
    (centered at 7.5, 14.5), top brass hinge lug, and SE hull drop shadow.
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]

    cx, cy = 7.5, 14.5

    # Top forged brass hinge lug (x=6..9, y=6..8)
    cv.rect(6, 6, 9, 8, dw[0])
    cv.p(7, 6, yl[5])
    cv.p(8, 6, yl[4])
    cv.p(7, 7, cr[6])
    cv.p(8, 7, og[4])

    # Circular SE cast shadow on hull planks (x=2..14, y=9..23)
    for y in range(9, 24):
        for x in range(2, 15):
            if math.hypot(x - (cx + 0.7), y - (cy + 1.2)) <= 5.95:
                cv.p(x, y, dw[1])

    # 8-way symmetric circular cast-brass flange + warm amber glowing glass
    for y in range(8, 22):
        for x in range(1, 15):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > 5.85:
                continue
            if dist > 5.05:
                cv.p(x, y, dw[0])
            elif dist > 3.55:
                nw = (-dx - dy) / 7.0
                if nw > 0.35:
                    col = yl[5]
                elif nw > 0.0:
                    col = yl[4]
                elif nw > -0.35:
                    col = og[4]
                else:
                    col = og[2]
                cv.p(x, y, col)
            elif dist > 2.85:
                cv.p(x, y, dw[0] if (dx + dy) < 0 else cha[2])
            else:
                g_dist = math.hypot(dx - 0.2, dy - 0.3)
                if g_dist < 1.1:
                    col = cr[6]
                elif g_dist < 1.9:
                    col = yl[5]
                elif g_dist < 2.5:
                    col = og[5]
                else:
                    col = og[4] if dy > 0 else rt[3]
                cv.p(x, y, col)

    # Curved NW glass catchlight & warm bronze cross-muntin
    cv.p(6, 13, cr[6])
    cv.p(6, 14, yl[5])
    cv.p(7, 13, yl[5])
    for gx in range(5, 11):
        if gx != 6:
            cv.p(gx, 15, og[3] if gx in (7, 8) else og[2])
    for gy in range(12, 18):
        if gy != 13:
            cv.p(8, gy, og[3] if gy in (14, 15) else og[2])
    cv.p(7, 15, yl[5])

    # 8 Symmetric Brass Flange Rivets
    for rx, ry, rcol in (
        (6, 10, cr[6]),
        (9, 10, yl[5]),
        (3, 13, yl[5]),
        (12, 13, yl[4]),
        (3, 16, yl[4]),
        (12, 16, og[3]),
        (6, 19, yl[4]),
        (9, 19, og[3]),
    ):
        cv.p(rx, ry, rcol)

    cv.hline(6, 10, 22, dw[1])
    cv.hline(7, 9, 23, dw[2])

    return cv


def build_ov_skylight() -> Canvas:
    """12. pi-scab2-ov-skylight.png (32x16, 2x1) — Raised 3/4 brass-framed roof skylight.

    100% transparent outside the hatch coaming & SE cast shadow (`y=0..5` stays
    100% transparent so the ENTIRE rear parapet balustrade & `y=5` curb shoe remain
    unbroken behind the skylight on the flat poop-deck planks!).
    """
    cv = Canvas(32, 16)
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    cr = R["cream"]

    # Crisp 1px SE cast shadow resting on the flat poop-deck planks (x=5..27, y=15 & x=27, y=7..15)
    cv.hline(5, 27, 15, dw[1])
    cv.vline(27, 7, 15, dw[1])

    # Raised 3/4 carved dark-teak skylight coaming box (x=4..26, y=6..14)
    cv.rect(4, 6, 26, 14, dw[1])
    cv.hline(4, 26, 6, dw[0])
    cv.vline(4, 6, 14, dw[0])
    cv.vline(26, 6, 14, dw[0])
    cv.hline(5, 25, 6, cha[6])    # Sunlit NW coaming top rim
    cv.vline(5, 7, 13, cha[5])    # Sunlit port coaming cheek
    cv.vline(25, 7, 13, cha[2])   # Shaded starboard coaming cheek

    # Brass corner reinforcement L-brackets
    for bx, by, bcol in (
        (4, 6, cr[6]), (5, 6, yl[5]), (4, 7, yl[5]),
        (26, 6, yl[4]), (25, 6, yl[4]), (26, 7, og[3]),
        (4, 11, yl[5]), (26, 11, og[3]),
    ):
        cv.p(bx, by, bcol)

    # Twin sloped 3/4 brass-framed glazed skylight casements (x=6..14 and x=16..24, y=7..11)
    for px0, px1 in ((6, 14), (16, 24)):
        for py in range(7, 12):
            for px in range(px0, px1 + 1):
                lx = px - px0
                ly = py - 7
                if lx + ly in (1, 2) and ly <= 2:
                    col = cr[6] if (lx + ly == 1) else gl[5]  # Crisp sky specular glint
                elif lx + ly == 3 and ly <= 2:
                    col = gl[4]
                elif py == 11 and 2 <= lx <= 6:
                    col = yl[5] if 3 <= lx <= 5 else yl[4]    # Warm interior cabin lantern glow
                elif py == 10 and 2 <= lx <= 6:
                    col = og[4]
                elif py >= 9 and 1 <= lx <= 7:
                    col = gl[3]
                else:
                    col = gl[2] if ly < 2 else gl[1]
                cv.p(px, py, col)
        # Protective brass skylight guard bars (vertical muntins every 3px)
        for mx in (px0 + 3, px0 + 6):
            for my in range(7, 12):
                cv.p(mx, my, yl[4] if my < 10 else og[3])
        cv.hline(px0, px1, 7, yl[4])

    # Gleaming central brass skylight ridge spine (x=15, y=6..11)
    cv.vline(15, 6, 11, yl[5])
    cv.p(15, 7, cr[6])

    # Brass mid-sill separating pitched glass from 3/4 front teak coaming apron (y=11..12)
    cv.hline(5, 25, 11, yl[4])
    cv.hline(5, 15, 11, yl[5])

    # Front 3/4 vertical carved teak coaming face with slatted vent slots (x=5..25, y=12..14)
    cv.hline(5, 25, 12, cha[5])
    cv.hline(20, 25, 12, cha[4])
    cv.hline(5, 25, 13, cha[3])
    for vx0, vx1 in ((7, 13), (17, 23)):
        cv.hline(vx0, vx1, 13, dw[1])
    cv.p(15, 13, yl[4])
    cv.hline(5, 25, 14, wd[1])

    return cv


def build_ov_strap() -> Canvas:
    """13. pi-scab2-ov-strap.png (16x48, 1x3) — Vertical riveted iron strap + brass ring.

    100% transparent background outside the forged iron reinforcement strap,
    horned brass belaying cleat, hanging brass mooring ring, and 1px cast shadow.
    """
    cv = Canvas(16, 48)
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # Forged top & bottom flared iron mounting shoes (x=6..9, y=5..7 & y=44..46)
    for sy0 in (5, 44):
        cv.rect(6, sy0, 9, sy0 + 2, kr[1])
        cv.hline(6, 8, sy0, st[4])
        cv.p(7, sy0 + 1, st[5])
        cv.p(8, sy0 + 1, st[3])
        cv.p(10, sy0 + 1, dw[1])
        cv.p(10, sy0 + 2, dw[1])
    cv.hline(7, 10, 47, dw[1])

    # Vertical Wrought-Iron Hull Reinforcement Strap (x=7..9, y=8..43) + 1px SE shadow
    for y in range(8, 44):
        cv.p(7, y, st[3])
        cv.p(8, y, st[2])
        cv.p(9, y, kr[1])
        cv.p(10, y, dw[1])

    # Forged iron rivets along the vertical strap
    for ry in (11, 16, 37, 42):
        cv.p(7, ry, st[5])
        cv.p(8, ry, st[4])
        cv.p(8, ry + 1, kr[1])

    # Beveled Iron Mounting Boss Escutcheon (x=5..10, y=20..27)
    cv.rect(5, 20, 10, 27, kr[1])
    cv.rect(6, 21, 9, 26, st[2])
    cv.hline(6, 9, 21, st[4])
    cv.vline(6, 21, 26, st[3])
    cv.p(11, 22, dw[1])
    cv.p(11, 26, dw[1])

    # Horned Brass Belaying Cleat across the boss (x=3..12, y=23..24)
    cv.hline(3, 12, 23, yl[4])
    cv.hline(4, 7, 23, yl[5])
    cv.p(3, 23, cr[6])
    cv.p(12, 23, og[3])
    cv.hline(4, 11, 24, og[3])
    cv.hline(5, 10, 25, dw[1])

    # Heavy Hanging Brass Mooring Ring below cleat (y=25..33) + cast shadow
    ring_pixels = [
        (7, 25, yl[5]), (8, 25, og[4]),
        (7, 26, yl[4]), (8, 26, og[3]),
        (5, 27, yl[5]), (6, 27, yl[5]), (9, 27, yl[4]), (10, 27, og[3]),
        (4, 28, yl[5]), (5, 28, og[4]), (10, 28, og[4]), (11, 28, og[2]),
        (4, 29, yl[4]), (5, 29, og[3]), (10, 29, og[3]), (11, 29, yl[1]),
        (4, 30, yl[4]), (5, 30, yl[2]), (10, 30, og[3]), (11, 30, yl[1]),
        (5, 31, yl[3]), (6, 31, og[3]), (9, 31, og[3]), (10, 31, yl[1]),
        (6, 32, yl[4]), (7, 32, yl[4]), (8, 32, og[3]), (9, 32, yl[1]),
        (6, 33, dw[1]), (7, 33, kr[1]), (8, 33, kr[1]), (9, 33, dw[1]), (10, 33, dw[1]),
        (11, 31, dw[1]), (12, 29, dw[1]), (12, 30, dw[1]),
    ]
    for rx, ry, rcol in ring_pixels:
        cv.p(rx, ry, rcol)

    return cv


def build_ov_helm() -> Canvas:
    """14. pi-scab2-ov-helm.png (32x32, 2x2) — Poop-deck brass ship's wheel & binnacle.

    100% transparent background outside the raised teak grating platform, octagonal
    brass-hooded binnacle compass (left), and 8-spoke carved mahogany & brass
    ship's wheel (right). Uses warm `dw[1]`/`wd[1]`/`cha[2]` interior shadows
    (`dark0 <= 0.14`, zero black/dark0 clumping!) and keeps `y=22..31` 100% transparent
    so the front parapet balustrade passes unbroken in the foreground!
    """
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    cr = R["cream"]

    # 1. Raised 3/4 Slatted Teak Quarterdeck Helm Grating Platform (x=5..26, y=15..20)
    #    + 1px SE deck cast shadow (y=21, x=27)
    cv.hline(6, 27, 21, dw[1])
    cv.vline(27, 16, 21, dw[1])

    cv.rect(5, 15, 26, 20, dw[1])
    cv.hline(6, 25, 15, cd[5])   # Sunlit NW platform curb bevel
    cv.vline(5, 15, 19, cha[5])
    cv.vline(26, 15, 19, wd[1])
    cv.hline(5, 26, 20, dw[0])   # Grounded bottom contour of platform
    cv.hline(6, 25, 19, cha[4])  # Front 3/4 vertical platform step
    cv.hline(19, 25, 19, cha[3])
    # Warm slatted teak grating lattice on top of platform (x=6..25, y=16..18)
    for gy in range(16, 19):
        for gx in range(6, 26):
            is_slot = (gx % 2 == 1) and (gy in (16, 18))
            cv.p(gx, gy, wd[2] if is_slot else (cd[4] if gy == 16 else fw[3]))
    # Brass corner shoes on grating platform
    cv.p(5, 15, yl[5])
    cv.p(26, 15, yl[4])
    cv.p(5, 19, yl[4])
    cv.p(26, 19, og[3])

    # 2. Brass-Hooded Binnacle Compass Pedestal on Port Side (x=7..12, y=7..18)
    cv.rect(7, 12, 12, 18, dw[1])
    cv.vline(7, 9, 18, dw[1])
    cv.vline(8, 13, 17, cha[5])
    cv.vline(9, 13, 17, cha[4])
    cv.vline(10, 13, 17, cha[3])
    cv.vline(11, 13, 17, wd[2])
    cv.hline(8, 11, 15, yl[4])  # Brass binnacle waist ring
    cv.p(8, 15, yl[5])
    cv.hline(7, 12, 18, cha[4])

    # Domed gleaming brass binnacle hood + warm lit compass card window (x=7..12, y=7..12)
    cv.hline(8, 11, 7, dw[0])
    cv.rect(7, 8, 12, 12, dw[1])
    cv.p(8, 8, cr[6])
    cv.p(9, 8, yl[5])
    cv.p(10, 8, yl[4])
    cv.p(11, 8, og[3])
    cv.p(8, 9, yl[5])
    cv.p(9, 9, yl[5])
    cv.p(10, 9, yl[4])
    cv.p(11, 9, og[3])
    # Illuminated compass viewing aperture (x=8..10, y=10..11)
    cv.p(8, 10, cr[6])
    cv.p(9, 10, gl[5])
    cv.p(10, 10, yl[5])
    cv.p(8, 11, yl[5])
    cv.p(9, 11, cr[6])
    cv.p(10, 11, og[4])
    cv.p(11, 10, og[3])
    cv.p(11, 11, og[2])
    # Side brass binnacle oil-lamp housing at x=6, y=9..11
    cv.p(6, 9, dw[1])
    cv.p(6, 10, yl[5])
    cv.p(6, 11, og[3])

    # 3. Iconic 8-Spoke Carved Mahogany & Brass Ship's Wheel on Starboard/Center (x=13..26, y=2..18)
    #    Rear A-frame teak wheel stanchion & brass steering drum (x=18..22, y=11..18)
    cv.rect(18, 11, 22, 18, dw[1])
    cv.vline(19, 12, 17, cha[5])
    cv.vline(20, 12, 17, cha[4])
    cv.vline(21, 12, 17, wd[2])

    # Circular 3/4 carved teak & brass wheel rim centered at (19.5, 9.5)
    wcx, wcy = 19.5, 9.5
    # 8 turned brass-tipped spoke handles radiating cleanly around the felloe
    spoke_handles = [
        # N & S handles
        [(19, 2, dw[0]), (20, 2, dw[0]), (19, 3, cr[6]), (20, 3, yl[5])],
        [(19, 16, yl[4]), (20, 16, og[3]), (19, 17, dw[1]), (20, 17, dw[1])],
        # W & E handles
        [(13, 9, dw[0]), (13, 10, dw[1]), (14, 9, cr[6]), (14, 10, yl[5])],
        [(25, 9, yl[4]), (25, 10, og[3]), (26, 9, dw[0]), (26, 10, dw[0])],
        # NW, NE, SW, SE diagonal handles
        [(14, 4, dw[0]), (15, 4, yl[5]), (14, 5, yl[5]), (15, 5, cha[5])],
        [(24, 4, yl[4]), (25, 4, dw[0]), (24, 5, cha[4]), (25, 5, dw[1])],
        [(14, 14, dw[1]), (15, 14, yl[4]), (14, 15, dw[1]), (15, 15, cha[3])],
        [(24, 14, og[3]), (25, 14, dw[1]), (24, 15, dw[1]), (25, 15, dw[1])],
    ]
    for grp in spoke_handles:
        for hx, hy, hcol in grp:
            cv.p(hx, hy, hcol)

    # Outer carved mahogany & inlaid-brass wheel felloe ring (r = 3.35 .. 5.35)
    for y in range(4, 16):
        for x in range(14, 26):
            dx = x - wcx
            dy = y - wcy
            dist = math.hypot(dx, dy)
            if 4.65 < dist <= 5.35:
                cv.p(x, y, dw[1] if dy > 0 else dw[0])
            elif 3.35 <= dist <= 4.65:
                nw = (-dx - dy) / 6.5
                if nw > 0.25:
                    col = cha[6] if dist < 4.05 else yl[5]
                elif nw > -0.15:
                    col = cha[5] if dist < 4.05 else yl[4]
                else:
                    col = cha[3] if dist < 4.05 else og[3]
                cv.p(x, y, col)

    # 8 interior spokes connecting hub to rim
    interior_spokes = [
        (19, 6, cha[5]), (20, 6, cha[4]), (19, 7, yl[4]), (20, 7, cha[3]),
        (19, 12, cha[4]), (20, 12, wd[2]), (19, 13, cha[4]), (20, 13, wd[2]),
        (16, 9, cha[5]), (17, 9, yl[4]), (16, 10, cha[4]), (17, 10, cha[3]),
        (22, 9, cha[4]), (23, 9, cha[3]), (22, 10, wd[2]), (23, 10, wd[2]),
        (17, 7, cha[5]), (22, 7, cha[4]),
        (17, 12, cha[4]), (22, 12, wd[2]),
    ]
    for sx, sy, scol in interior_spokes:
        cv.p(sx, sy, scol)

    # Gleaming central brass wheel hub boss (x=18..21, y=8..11)
    cv.rect(18, 8, 21, 11, dw[1])
    cv.p(19, 9, cr[6])
    cv.p(20, 9, yl[5])
    cv.p(19, 10, yl[5])
    cv.p(20, 10, og[4])

    return cv


# ==============================================================================
# TRUE 2-Layer Compound Compiler (`lower.png`, `upper.png`, `flat.png`, `pack_spec.json`)
# ==============================================================================
LOWER_PART_IDS = (
    "pi-scab2-roof-l",
    "pi-scab2-roof-mA",
    "pi-scab2-roof-mB",
    "pi-scab2-roof-r",
    "pi-scab2-wall-l",
    "pi-scab2-wall-mA",
    "pi-scab2-wall-mB",
    "pi-scab2-wall-r",
)

UPPER_PART_IDS = (
    "pi-scab2-ov-window",
    "pi-scab2-ov-door",
    "pi-scab2-ov-porthole",
    "pi-scab2-ov-skylight",
    "pi-scab2-ov-strap",
    "pi-scab2-ov-helm",
)

PART_ROLES: dict[str, str] = {
    **{pid: "structural" for pid in LOWER_PART_IDS},
    "pi-scab2-ov-window": "window",
    "pi-scab2-ov-door": "door_cavity",
    "pi-scab2-ov-porthole": "window",
    "pi-scab2-ov-skylight": "crown",
    "pi-scab2-ov-strap": "prop_addon",
    "pi-scab2-ov-helm": "prop_addon",
}


def get_compound_specs() -> list[dict[str, Any]]:
    """Define the 3 TRUE 2-Layer `026` flat-roof cabin compounds (`5x6`, `7x6`, `9x6`)."""
    return [
        {
            "id": "compact-5x6",
            "name": "소형 슬루프 선미 평지붕 선장실",
            "enName": "Compact Sloop Flat-Roof Stern Cabin",
            "description": "100% 수직 평지붕 파라펫과 수평 티크 후갑판(Poop Deck), 좌우 황동 현창과 중앙 아치형 선장실 출입구가 2-Layer로 분리 조립된 5x6 소형 선미 선실.",
            "cat": "harbour",
            "tier": "small",
            "interior": ["inn_room", "storeroom"],
            "tags": [
                "building-gen-v2",
                "layered-2l",
                "flat-roof",
                "026-flatroof",
                "pirate-isles",
                "ship-cabin",
                "stern-cabin",
                "poop-deck",
                "해적선",
                "선장실",
                "평지붕",
            ],
            "width": 5,
            "height": 6,
            "doorX": 2,
            "stamps": [
                # LOWER intact roof (y=0, h=2)
                {"part": "pi-scab2-roof-l", "x": 0, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 1, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mB", "x": 2, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 3, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-r", "x": 4, "y": 0, "layer": "lower"},
                # LOWER intact wall (y=2, h=4)
                {"part": "pi-scab2-wall-l", "x": 0, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 1, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mB", "x": 2, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 3, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-r", "x": 4, "y": 2, "layer": "lower"},
                # UPPER transparent overlays
                {"part": "pi-scab2-ov-porthole", "x": 1, "y": 3, "layer": "upper"},
                {"part": "pi-scab2-ov-door", "x": 2, "y": 3, "layer": "upper"},
                {"part": "pi-scab2-ov-porthole", "x": 3, "y": 3, "layer": "upper"},
            ],
        },
        {
            "id": "standard-7x6",
            "name": "프리깃함 평지붕 선미 선장실",
            "enName": "Standard Frigate Flat-Roof Stern Cabin",
            "description": "수직 참나무·황동 파라펫으로 둘러싸인 평평한 후갑판 지붕 위에 쌍둥이 채광 천창이 놓이고, 전면 격자 스테인드 선미창과 선장실 문이 2-Layer 오버레이로 얹힌 7x6 표준 선미 선실.",
            "cat": "harbour",
            "tier": "medium",
            "interior": ["waiting_room", "inn_room"],
            "tags": [
                "building-gen-v2",
                "layered-2l",
                "flat-roof",
                "026-flatroof",
                "pirate-isles",
                "ship-cabin",
                "frigate-cabin",
                "skylight",
                "해적선",
                "프리깃",
                "선장실",
                "평지붕",
            ],
            "width": 7,
            "height": 6,
            "doorX": 3,
            "stamps": [
                # LOWER intact roof (y=0, h=2)
                {"part": "pi-scab2-roof-l", "x": 0, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 1, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mB", "x": 2, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 3, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mB", "x": 4, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 5, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-r", "x": 6, "y": 0, "layer": "lower"},
                # LOWER intact wall (y=2, h=4)
                {"part": "pi-scab2-wall-l", "x": 0, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 1, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mB", "x": 2, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 3, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mB", "x": 4, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 5, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-r", "x": 6, "y": 2, "layer": "lower"},
                # UPPER transparent roof overlays (1 + 2 + 1 + 2 + 1 = 7 symmetric!)
                {"part": "pi-scab2-ov-skylight", "x": 1, "y": 0, "layer": "upper"},
                {"part": "pi-scab2-ov-skylight", "x": 4, "y": 0, "layer": "upper"},
                # UPPER transparent wall overlays
                {"part": "pi-scab2-ov-window", "x": 1, "y": 3, "layer": "upper"},
                {"part": "pi-scab2-ov-door", "x": 3, "y": 3, "layer": "upper"},
                {"part": "pi-scab2-ov-window", "x": 4, "y": 3, "layer": "upper"},
            ],
        },
        {
            "id": "galleon-9x6",
            "name": "기함 갈레온 평지붕 후갑판 대선장실",
            "enName": "Flagship Galleon Flat-Roof Poop-Deck Cabin",
            "description": "026 평지붕 후갑판 위에 황동 천창과 조타륜·나침반 비너클(Helm & Binnacle)이 배치되고, 단조 철제 보강대·계류 고리·다이아몬드 납유리 선미창·선장실 문이 2-Layer로 조립된 9x6 기함 대선장실.",
            "cat": "harbour",
            "tier": "medium",
            "interior": ["great_hall", "waiting_room"],
            "tags": [
                "building-gen-v2",
                "layered-2l",
                "flat-roof",
                "026-flatroof",
                "pirate-isles",
                "ship-cabin",
                "galleon",
                "helm",
                "binnacle",
                "해적선",
                "갈레온",
                "조타륜",
                "대선장실",
                "평지붕",
            ],
            "width": 9,
            "height": 6,
            "doorX": 4,
            "stamps": [
                # LOWER intact roof (y=0, h=2)
                {"part": "pi-scab2-roof-l", "x": 0, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 1, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mB", "x": 2, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 3, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mB", "x": 4, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 5, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mB", "x": 6, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-mA", "x": 7, "y": 0, "layer": "lower"},
                {"part": "pi-scab2-roof-r", "x": 8, "y": 0, "layer": "lower"},
                # LOWER intact wall (y=2, h=4)
                {"part": "pi-scab2-wall-l", "x": 0, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 1, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mB", "x": 2, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 3, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mB", "x": 4, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 5, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mB", "x": 6, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-mA", "x": 7, "y": 2, "layer": "lower"},
                {"part": "pi-scab2-wall-r", "x": 8, "y": 2, "layer": "lower"},
                # UPPER transparent roof overlays (2 + 2 + 1 + 2 + 2 = 9 balanced!)
                {"part": "pi-scab2-ov-skylight", "x": 2, "y": 0, "layer": "upper"},
                {"part": "pi-scab2-ov-helm", "x": 5, "y": 0, "layer": "upper"},
                # UPPER transparent wall overlays (1..2 win | 3 strap | 4 door | 5 strap | 6..7 win)
                {"part": "pi-scab2-ov-window", "x": 1, "y": 3, "layer": "upper"},
                {"part": "pi-scab2-ov-strap", "x": 3, "y": 2, "layer": "upper"},
                {"part": "pi-scab2-ov-door", "x": 4, "y": 3, "layer": "upper"},
                {"part": "pi-scab2-ov-strap", "x": 5, "y": 2, "layer": "upper"},
                {"part": "pi-scab2-ov-window", "x": 6, "y": 3, "layer": "upper"},
            ],
        },
    ]


def compile_2layer_compounds(
    specs: Sequence[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Path]]]:
    """Assemble lower.png, upper.png, flat.png + 2-Layer tile grid & pack_spec.json."""
    part_imgs = {
        pid: Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")
        for pid in (*LOWER_PART_IDS, *UPPER_PART_IDS)
    }
    atlas = LayeredTileAtlas()
    compiled_buildings: list[dict[str, Any]] = []
    compound_files: dict[str, dict[str, Path]] = {}

    for spec in specs:
        bid = str(spec["id"])
        tw, th = int(spec["width"]), int(spec["height"])
        pw, ph = tw * TILE_SIZE, th * TILE_SIZE

        lower_im = Image.new("RGBA", (pw, ph), CLEAR)
        upper_im = Image.new("RGBA", (pw, ph), CLEAR)
        flat_im = Image.new("RGBA", (pw, ph), CLEAR)

        # Enforce C_NO_OPENING_OVERLAP on upper overlays
        upper_boxes: list[tuple[str, int, int, int, int]] = []
        for st in spec["stamps"]:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            layer = str(st["layer"])
            pim = part_imgs[pid]
            flat_im.alpha_composite(pim, (sx * TILE_SIZE, sy * TILE_SIZE))
            if layer == "lower":
                lower_im.alpha_composite(pim, (sx * TILE_SIZE, sy * TILE_SIZE))
            elif layer == "upper":
                upper_im.alpha_composite(pim, (sx * TILE_SIZE, sy * TILE_SIZE))
                uw, uh = pim.width // TILE_SIZE, pim.height // TILE_SIZE
                upper_boxes.append((pid, sx, sy, sx + uw, sy + uh))
            else:
                raise ValueError(f"{bid}: invalid layer '{layer}' on {pid}")

        for i in range(len(upper_boxes)):
            p1, x1a, y1a, x1b, y1b = upper_boxes[i]
            for j in range(i + 1, len(upper_boxes)):
                p2, x2a, y2a, x2b, y2b = upper_boxes[j]
                if not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a):
                    raise ValueError(
                        f"{bid}: upper overlay overlap {p1}({x1a},{y1a}-{x1b},{y1b}) "
                        f"vs {p2}({x2a},{y2a}-{x2b},{y2b})"
                    )

        # Verify pixelDiff(alpha_composite(lower, upper), flat) == 0
        recomp = Image.alpha_composite(lower_im, upper_im)
        diff_arr = np.abs(
            np.asarray(recomp, dtype=np.int16) - np.asarray(flat_im, dtype=np.int16)
        )
        pdiff = int((diff_arr.sum(axis=2) > 0).sum())
        if pdiff != 0:
            raise AssertionError(f"{bid}: 2-layer pixelDiff = {pdiff} (expected 0)!")

        # Intern 16x16 lower & upper cells into 2-Layer RPG Maker rows
        rows: list[dict[str, list[int]]] = []
        dual_cells = 0
        lo_arr = np.asarray(lower_im)
        up_arr = np.asarray(upper_im)
        for gy in range(th):
            lo_row = [-1] * tw
            up_row = [-1] * tw
            for gx in range(tw):
                y0, y1 = gy * TILE_SIZE, (gy + 1) * TILE_SIZE
                x0, x1 = gx * TILE_SIZE, (gx + 1) * TILE_SIZE
                has_lo = bool(lo_arr[y0:y1, x0:x1, 3].any())
                has_up = bool(up_arr[y0:y1, x0:x1, 3].any())
                if has_lo:
                    lo_cell = lower_im.crop((x0, y0, x1, y1))
                    lo_row[gx] = atlas.intern(lo_cell, "lower", f"{bid}:lo:{gx},{gy}")
                if has_up:
                    up_cell = upper_im.crop((x0, y0, x1, y1))
                    up_row[gx] = atlas.intern(up_cell, "upper", f"{bid}:up:{gx},{gy}")
                if has_lo and has_up:
                    dual_cells += 1
            rows.append({"tiles": lo_row, "upperTiles": up_row})

        cdir = ASSEMBLED_DIR / bid
        cdir.mkdir(parents=True, exist_ok=True)
        lo_path = cdir / "lower.png"
        up_path = cdir / "upper.png"
        fl_path = cdir / "flat.png"
        lower_im.save(lo_path)
        upper_im.save(up_path)
        flat_im.save(fl_path)

        compound_files[bid] = {"lower": lo_path, "upper": up_path, "flat": fl_path}

        dx = int(spec["doorX"])
        b_entry = {
            "id": bid,
            "name": spec["name"],
            "enName": spec["enName"],
            "description": spec["description"],
            "cat": spec["cat"],
            "tier": spec["tier"],
            "interior": spec["interior"],
            "tags": spec["tags"],
            "width": tw,
            "height": th,
            "dualCells": dual_cells,
            "pixelDiff": pdiff,
            "files": {
                "lower": f"assembled/{bid}/lower.png",
                "upper": f"assembled/{bid}/upper.png",
                "flat": f"assembled/{bid}/flat.png",
            },
            "parts": [
                {
                    "id": "door",
                    "kind": "entrance",
                    "dx": dx,
                    "dy": th - 1,
                    "w": 1,
                    "h": 1,
                    "note": "선장실 출입구",
                }
            ],
            "access": [{"dx": dx, "dy": th}],
            "stamps": spec["stamps"],
            "rows": rows,
        }
        compiled_buildings.append(b_entry)

    pack_doc = {
        "schema": "oprn-modular-catalog100-pack/1",
        "packSlug": "pirate_isles_ship_cabin_v2",
        "title": "Pirate Ship Stern Cabin — TRUE building-gen-v2 2-Layer 026 Flat-Roof Kit",
        "palette": "harness/building-gen/palettes/pirate-isles.json",
        "newPartsCount": len(LOWER_PART_IDS) + len(UPPER_PART_IDS),
        "lowerPartsCount": len(LOWER_PART_IDS),
        "upperPartsCount": len(UPPER_PART_IDS),
        "typesCount": len(compiled_buildings),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": 0,
        "overlapErrors": 0,
        "partsCatalog": [
            {
                "id": pid,
                "layer": "lower" if pid in LOWER_PART_IDS else "upper",
                "role": PART_ROLES[pid],
                "widthTiles": part_imgs[pid].width // TILE_SIZE,
                "heightTiles": part_imgs[pid].height // TILE_SIZE,
                "file": f"parts/{pid}.png",
            }
            for pid in (*LOWER_PART_IDS, *UPPER_PART_IDS)
        ],
        "buildings": compiled_buildings,
    }
    PACK_SPEC_PATH.parent.mkdir(parents=True, exist_ok=True)
    PACK_SPEC_PATH.write_text(
        json.dumps(pack_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return compiled_buildings, compound_files


# ==============================================================================
# 4x Nearest-Neighbor QA Sheets
# ==============================================================================
def draw_framed_grid_cell(
    sheet_1x: Image.Image,
    x0: int,
    y0: int,
    part_im: Image.Image,
    *,
    is_upper: bool = False,
) -> None:
    """Paste a part onto a crisp 16px-checker frame (distinct border hue for Upper vs Lower)."""
    w, h = part_im.size
    cell = Image.new("RGBA", (w + 8, h + 8), (38, 49, 62, 255))
    cpx = cell.load()
    border_col = (134, 184, 200, 255) if is_upper else (168, 144, 132, 255)
    c0 = (54, 66, 80, 255) if is_upper else (49, 58, 69, 255)
    c1 = (38, 48, 60, 255) if is_upper else (39, 51, 64, 255)

    for cy in range(h + 8):
        for cx in range(w + 8):
            if cx in (0, w + 7) or cy in (0, h + 7):
                cpx[cx, cy] = border_col
            elif cx in (1, 2, 3, w + 4, w + 5, w + 6) or cy in (1, 2, 3, h + 4, h + 5, h + 6):
                cpx[cx, cy] = (20, 29, 41, 255)
            else:
                tx = (cx - 4) // 16
                ty = (cy - 4) // 16
                cpx[cx, cy] = c0 if (tx + ty) % 2 == 0 else c1

    cell.alpha_composite(part_im, (4, 4))
    sheet_1x.alpha_composite(cell, (x0, y0))


def render_parts_sheet() -> Path:
    """Render all 14 parts at 4x: Row 1 = 8 Lower intact base parts, Row 2 = 6 Upper transparent overlays."""
    bg = (20, 29, 41, 255)
    gap = 6
    margin = 10

    lower_imgs = [(pid, Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")) for pid in LOWER_PART_IDS]
    upper_imgs = [(pid, Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")) for pid in UPPER_PART_IDS]

    row1_w = sum(im.width + 8 for _, im in lower_imgs) + gap * (len(lower_imgs) - 1)
    row2_w = sum(im.width + 8 for _, im in upper_imgs) + (gap + 4) * (len(upper_imgs) - 1)
    row1_h = max(im.height + 8 for _, im in lower_imgs)
    row2_h = max(im.height + 8 for _, im in upper_imgs)

    sheet_w = max(row1_w, row2_w) + margin * 2
    sheet_h = margin + row1_h + 12 + row2_h + margin
    sheet_1x = Image.new("RGBA", (sheet_w, sheet_h), bg)

    # Row 1: 8 Lower intact base parts (4 flat-roof parts + 4 intact wall parts), bottom-aligned
    lx = margin
    y1_base = margin + row1_h
    for _, im in lower_imgs:
        draw_framed_grid_cell(sheet_1x, lx, y1_base - (im.height + 8), im, is_upper=False)
        lx += im.width + 8 + gap

    # Subtle horizontal divider line between Lower row and Upper overlay row
    div_y = margin + row1_h + 5
    for dx in range(margin, sheet_w - margin):
        sheet_1x.putpixel((dx, div_y), (65, 76, 89, 255))

    # Row 2: 6 Upper transparent overlay parts on high-contrast checker cells
    ux = margin
    y2_top = margin + row1_h + 12
    for _, im in upper_imgs:
        y_off = (row2_h - (im.height + 8)) // 2
        draw_framed_grid_cell(sheet_1x, ux, y2_top + y_off, im, is_upper=True)
        ux += im.width + 8 + (gap + 4)

    sheet_4x = sheet_1x.resize((sheet_1x.width * 4, sheet_1x.height * 4), Image.Resampling.NEAREST)
    SHEET_PARTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PARTS_PATH)
    return SHEET_PARTS_PATH


def render_assembled_sheet(compound_files: dict[str, dict[str, Path]]) -> Path:
    """Render `5x6`, `7x6`, `9x6` side-by-side on `pi-ship-deck-terrain.png` at 4x.

    Top band: full 2-Layer assembled compounds (`alpha_composite(lower, upper)` == `flat.png`).
    Bottom band: separated `lower.png` vs `upper.png` proof strip on deck terrain & checker
    confirming TRUE 2-Layer modularity alongside the crisp rectangular `026` flat-roof silhouette!
    """
    deck_tile = Image.open(DECK_TERRAIN_PATH).convert("RGBA")
    tw, th = deck_tile.size
    order = ("compact-5x6", "standard-7x6", "galleon-9x6")
    flats = [Image.open(compound_files[k]["flat"]).convert("RGBA") for k in order]
    lowers = [Image.open(compound_files[k]["lower"]).convert("RGBA") for k in order]
    uppers = [Image.open(compound_files[k]["upper"]).convert("RGBA") for k in order]

    pad_outer = 16
    gap = 16
    deck_w = pad_outer * 2 + sum(im.width for im in flats) + gap * (len(flats) - 1)
    top_deck_h = 96 + pad_outer * 2
    bot_strip_h = 96 + 16

    # Top main stage: `5x6`, `7x6`, `9x6` side-by-side on real `pi-ship-deck-terrain.png`
    deck_stage = Image.new("RGBA", (deck_w, top_deck_h), (20, 29, 41, 255))
    for ty in range(0, top_deck_h, th):
        for tx in range(0, deck_w, tw):
            deck_stage.paste(deck_tile, (tx, ty))

    cx = pad_outer
    for im in flats:
        deck_stage.alpha_composite(im, (cx, pad_outer))
        cx += im.width + gap

    # Bottom 2-Layer breakdown strip: Lower intact base on left -> Upper transparent overlays on checker
    # Wait: keep equal column alignment directly under each of the 3 buildings (`lower` on top? No,
    # showing Lower row and Upper row or keeping `sheet_assembled_4x.png` clean & scannable!)
    # Let's stack:
    #   Band 1 (y=8): Full 2-Layer Assembled `5x6`, `7x6`, `9x6` on `pi-ship-deck-terrain.png`
    #   Band 2: Intact `lower.png` + Transparent `upper.png` verification strip?
    # Let's check prompt: "sheet_assembled_4x.png (showing 5x6, 7x6, 9x6 side-by-side on
    # pi-ship-deck-terrain.png — confirming 100% crisp vertical flat-roof silhouette,
    # ZERO diagonal roof edges, ZERO seam breaks!)".
    # Keeping `sheet_assembled_4x.png` focused on `5x6`, `7x6`, `9x6` side-by-side on
    # `pi-ship-deck-terrain.png` (plus a compact lower/upper split row directly underneath
    # on dark-slate checker so 2-Layer separation is ALSO visible at a glance!) gives both!
    split_stage = Image.new("RGBA", (deck_w, bot_strip_h * 2 + 4), (24, 33, 46, 255))
    spx = split_stage.load()
    for sy in range(split_stage.height):
        for sx in range(deck_w):
            c_even = ((sx // 16) + (sy // 16)) % 2 == 0
            spx[sx, sy] = (44, 53, 64, 255) if c_even else (35, 45, 56, 255)

    cx = pad_outer
    for lo_im, up_im in zip(lowers, uppers):
        split_stage.alpha_composite(lo_im, (cx, 8))
        split_stage.alpha_composite(up_im, (cx, bot_strip_h + 8))
        cx += lo_im.width + gap

    total_h = 8 + top_deck_h + 6 + split_stage.height + 8
    outer = Image.new("RGBA", (deck_w + 16, total_h), (20, 29, 41, 255))
    frame1 = Image.new("RGBA", (deck_w + 2, top_deck_h + 2), (168, 144, 132, 255))
    outer.paste(frame1, (7, 7))
    outer.paste(deck_stage, (8, 8))

    y_split = 8 + top_deck_h + 6
    frame2 = Image.new("RGBA", (deck_w + 2, split_stage.height + 2), (94, 106, 118, 255))
    outer.paste(frame2, (7, y_split - 1))
    outer.paste(split_stage, (8, y_split))

    sheet_4x = outer.resize((outer.width * 4, outer.height * 4), Image.Resampling.NEAREST)
    SHEET_ASSEMBLED_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_ASSEMBLED_PATH)
    return SHEET_ASSEMBLED_PATH


# ==============================================================================
# Strict Mechanical, 2-Layer, Flat-Roof Vertical Edge & Seam QA Verifier
# ==============================================================================
def check_horizontal_seam(left_path: Path, right_path: Path) -> tuple[int, float]:
    """Return (alpha_mismatch_rows, max_rgb_channel_delta) between left[w-1] and right[0]."""
    a_l = np.asarray(Image.open(left_path).convert("RGBA"))
    a_r = np.asarray(Image.open(right_path).convert("RGBA"))
    if a_l.shape[0] != a_r.shape[0]:
        raise ValueError(f"Height mismatch: {left_path.name} vs {right_path.name}")

    col_l = a_l[:, -1, :]
    col_r = a_r[:, 0, :]
    op_l = col_l[:, 3] == 255
    op_r = col_r[:, 3] == 255
    alpha_mismatch = int((op_l != op_r).sum())

    both_op = op_l & op_r
    if int(both_op.sum()) == 0:
        max_delta = 0.0
    else:
        diff = np.abs(col_l[both_op, :3].astype(np.float32) - col_r[both_op, :3].astype(np.float32))
        max_delta = float(diff.max())
    return alpha_mismatch, max_delta


def run_qa(
    compiled_buildings: Sequence[dict[str, Any]],
    compound_files: dict[str, dict[str, Path]],
) -> None:
    pal: LoadedPalette = load_palette(PALETTE_PATH)
    errors: list[str] = []
    shas: dict[str, str] = {}

    all_parts = (*LOWER_PART_IDS, *UPPER_PART_IDS)
    print("=== PIRATE SHIP STERN CABIN v2 (`026` FLAT-ROOF + 2-LAYER) — PART QA ===")
    for pid in all_parts:
        p = PARTS_DIR / f"{pid}.png"
        rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.28)
        im = Image.open(p).convert("RGBA")
        arr = np.asarray(im)
        sha = pixel_sha256(im)
        shas[pid] = sha
        alpha = arr[:, :, 3]
        lum = luminance_map(arr)

        is_lower_roof = pid.startswith("pi-scab2-roof-")
        is_lower_wall = pid.startswith("pi-scab2-wall-")
        is_upper_ov = pid.startswith("pi-scab2-ov-")

        extra = ""
        if is_lower_roof:
            # STRICT `026` FLAT-ROOF VERTICAL EDGE CHECK:
            # All 4 roof parts MUST have 100% opaque vertical outer edges x=0..15 across y=0..31!
            op_pct = float((alpha == 255).mean()) * 100.0
            left_op = int((alpha[:, 0] == 255).sum())
            right_op = int((alpha[:, -1] == 255).sum())
            if left_op != 32 or right_op != 32 or op_pct < 100.0:
                errors.append(
                    f"{pid}: non-vertical/diagonal roof edge detected! "
                    f"(left_op={left_op}/32, right_op={right_op}/32, opaque={op_pct:.1f}%)"
                )
            extra = f"layer=lower(roof) vertL={left_op}/32 vertR={right_op}/32 op=100%"
        elif is_lower_wall:
            m2 = alpha[-2:, :] == 255
            m16 = alpha[48:64, :] == 255
            contact_op = int((alpha[63, :] == 255).sum())
            bot2_lum = float(lum[-2:, :][m2].mean()) if int(m2.sum()) else 999.0
            bot16_lum = float(lum[48:64, :][m16].mean()) if int(m16.sum()) else 999.0
            if bot2_lum > 95.0 or bot16_lum > 95.0:
                errors.append(
                    f"{pid}: ungrounded bottom sill (bot2={bot2_lum:.1f}, bot16={bot16_lum:.1f} > 95)"
                )
            if contact_op < 14:
                errors.append(f"{pid}: insufficient y=63 contact shadow ({contact_op}px)")
            extra = f"layer=lower(wall) bot16Lum={bot16_lum:4.1f} bot2Lum={bot2_lum:4.1f} y63={contact_op:2d}"
        elif is_upper_ov:
            # Upper overlays MUST have transparent exterior margins & non-empty feature pixels
            trans_px = int((alpha == 0).sum())
            op_px = int((alpha == 255).sum())
            border_trans = (
                int((alpha[0, :] == 0).sum())
                + int((alpha[:, 0] == 0).sum())
                + int((alpha[:, -1] == 0).sum())
            )
            if trans_px == 0 or border_trans < (im.width + im.height):
                errors.append(f"{pid}: upper overlay lacks clean transparent exterior margin!")
            if op_px == 0:
                errors.append(f"{pid}: upper overlay is empty!")
            extra = f"layer=upper(ov)   opPx={op_px:3d} clearPx={trans_px:3d}"

        if not rep.ok:
            errors.extend(f"{pid}: {e}" for e in rep.errors)

        print(
            f"  {pid:24s} {rep.width:2d}x{rep.height:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} {extra} sha={sha[:10]}"
        )

    # Distinctness checks
    if shas["pi-scab2-roof-mA"] == shas["pi-scab2-roof-mB"]:
        errors.append("pi-scab2-roof-mA and pi-scab2-roof-mB are identical!")
    if shas["pi-scab2-wall-mA"] == shas["pi-scab2-wall-mB"]:
        errors.append("pi-scab2-wall-mA and pi-scab2-wall-mB are identical!")

    # Exhaustive E-W seam checks across all lower roof & lower wall combinations
    roof_mids = ("pi-scab2-roof-mA", "pi-scab2-roof-mB")
    roof_pairs = (
        [("pi-scab2-roof-l", m) for m in roof_mids]
        + [(m, "pi-scab2-roof-r") for m in roof_mids]
        + [(m1, m2) for m1 in roof_mids for m2 in roof_mids]
    )
    wall_mids = ("pi-scab2-wall-mA", "pi-scab2-wall-mB")
    wall_pairs = (
        [("pi-scab2-wall-l", m) for m in wall_mids]
        + [(m, "pi-scab2-wall-r") for m in wall_mids]
        + [(m1, m2) for m1 in wall_mids for m2 in wall_mids]
    )

    max_roof_delta = 0.0
    roof_alpha_err = 0
    for lp, rp in roof_pairs:
        am, md = check_horizontal_seam(PARTS_DIR / f"{lp}.png", PARTS_DIR / f"{rp}.png")
        roof_alpha_err += am
        max_roof_delta = max(max_roof_delta, md)
        if am > 0 or md > 0.0:
            errors.append(f"Roof seam mismatch {lp} -> {rp}: alpha={am}, delta={md:.1f}")

    max_wall_delta = 0.0
    wall_alpha_err = 0
    for lp, rp in wall_pairs:
        am, md = check_horizontal_seam(PARTS_DIR / f"{lp}.png", PARTS_DIR / f"{rp}.png")
        wall_alpha_err += am
        max_wall_delta = max(max_wall_delta, md)
        if am > 0 or md > 0.0:
            errors.append(f"Wall seam mismatch {lp} -> {rp}: alpha={am}, delta={md:.1f}")

    print(
        f"\n  Horizontal Seams Checked: roof_pairs={len(roof_pairs)} "
        f"(alpha_err={roof_alpha_err}, max_rgb_delta={max_roof_delta:.1f}) | "
        f"wall_pairs={len(wall_pairs)} "
        f"(alpha_err={wall_alpha_err}, max_rgb_delta={max_wall_delta:.1f})"
    )

    # Verify all 3 assembled compounds (lower.png, upper.png, flat.png, pixelDiff == 0)
    print("\n=== 2-LAYER ASSEMBLED COMPOUNDS VERIFY (`alpha_composite(lower, upper) == flat`) ===")
    for b in compiled_buildings:
        bid = str(b["id"])
        paths = compound_files[bid]
        lo_im = Image.open(paths["lower"]).convert("RGBA")
        up_im = Image.open(paths["upper"]).convert("RGBA")
        fl_im = Image.open(paths["flat"]).convert("RGBA")

        recomp = Image.alpha_composite(lo_im, up_im)
        pdiff = int(
            (np.abs(np.asarray(recomp, dtype=np.int16) - np.asarray(fl_im, dtype=np.int16)).sum(axis=2) > 0).sum()
        )
        if pdiff != 0:
            errors.append(f"{bid}: pixelDiff(alpha_composite(lower, upper), flat) = {pdiff} != 0")

        for layer_tag, lpath in (("lower", paths["lower"]), ("upper", paths["upper"]), ("flat", paths["flat"])):
            lrep = verify_part_image(lpath, pal, max_interior_dark0_ratio=0.28)
            if not lrep.ok:
                errors.extend(f"{bid}/{layer_tag}.png: {e}" for e in lrep.errors)

        fl_rep = verify_part_image(paths["flat"], pal, max_interior_dark0_ratio=0.28)
        fl_arr = np.asarray(fl_im)
        lum = luminance_map(fl_arr)
        m16 = fl_arr[80:96, :, 3] == 255
        bot_lum = float(lum[80:96, :][m16].mean())
        if bot_lum > 95.0:
            errors.append(f"{bid}: compound botLum={bot_lum:.1f} > 95")

        # Verify 100% crisp vertical flat-roof outer edges x=0 and x=w-1 across y=0..31
        roof_left_op = int((fl_arr[0:32, 0, 3] == 255).sum())
        roof_right_op = int((fl_arr[0:32, -1, 3] == 255).sum())
        if roof_left_op != 32 or roof_right_op != 32:
            errors.append(
                f"{bid}: assembled roof vertical silhouette broken ({roof_left_op}/32, {roof_right_op}/32)"
            )

        print(
            f"  {bid:15s} {fl_rep.width:3d}x{fl_rep.height:2d} "
            f"pv={fl_rep.palette_violations} av={fl_rep.alpha_violations} black={fl_rep.pure_black_pixels} "
            f"dark0={fl_rep.interior_dark0_ratio:.3f} botLum={bot_lum:4.1f} "
            f"pixelDiff={pdiff} dualCells={b['dualCells']:2d} roofVert={roof_left_op}&{roof_right_op}/32"
        )

    if errors:
        print("\nQA FAILED:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("\nALL 14 PARTS + 3 TRUE 2-LAYER FLAT-ROOF COMPOUNDS PASSED STRICT QA!")


def main() -> None:
    builders = [
        ("pi-scab2-roof-l", build_roof_l),
        ("pi-scab2-roof-mA", build_roof_mA),
        ("pi-scab2-roof-mB", build_roof_mB),
        ("pi-scab2-roof-r", build_roof_r),
        ("pi-scab2-wall-l", build_wall_l),
        ("pi-scab2-wall-mA", build_wall_mA),
        ("pi-scab2-wall-mB", build_wall_mB),
        ("pi-scab2-wall-r", build_wall_r),
        ("pi-scab2-ov-window", build_ov_window),
        ("pi-scab2-ov-door", build_ov_door),
        ("pi-scab2-ov-porthole", build_ov_porthole),
        ("pi-scab2-ov-skylight", build_ov_skylight),
        ("pi-scab2-ov-strap", build_ov_strap),
        ("pi-scab2-ov-helm", build_ov_helm),
    ]
    for pid, fn in builders:
        fn().save(PARTS_DIR / f"{pid}.png")

    specs = get_compound_specs()
    compiled_buildings, compound_files = compile_2layer_compounds(specs)
    render_parts_sheet()
    render_assembled_sheet(compound_files)
    run_qa(compiled_buildings, compound_files)


if __name__ == "__main__":
    main()
