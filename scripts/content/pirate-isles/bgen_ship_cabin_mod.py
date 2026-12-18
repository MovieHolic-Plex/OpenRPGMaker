#!/usr/bin/env python3
"""True Modular ('조립식') Pirate Ship Stern Cabin Architectural Part Kit.

Carbon Medium (`gemini-4-carbon`, `thought_level: "medium"`) procedural pixel-art
generator for OpenRPGMaker (`pirate_isles`), strictly locked to:
  `harness/building-gen/palettes/pirate-isles.json` (`pv=0`, `av=0`, `#000000=0px`).

Generates 11 seamlessly assemblable modular parts into:
  `tiledata/pirate-isles/ship-cabin-mod/parts/`
    Roof / Poop-Deck Cap (`h=2` = 32px):
      1. pi-scab-roof-l.png        (16x32, 1x2)
      2. pi-scab-roof-mA.png       (16x32, 1x2)
      3. pi-scab-roof-mB.png       (16x32, 1x2)
      4. pi-scab-roof-r.png        (16x32, 1x2)
    Cabin Facade Wall Bays (`h=4` = 64px):
      5. pi-scab-wall-l.png        (16x64, 1x4)
      6. pi-scab-wall-mA.png       (16x64, 1x4)
      7. pi-scab-wall-mB.png       (16x64, 1x4)
      8. pi-scab-wall-r.png        (16x64, 1x4)
      9. pi-scab-bay-window.png    (32x64, 2x4)
     10. pi-scab-bay-door.png      (16x64, 1x4)
     11. pi-scab-bay-porthole.png  (16x64, 1x4)

Snaps those 11 saved modular PNGs together (with ZERO extra pixels painted on top)
into 3 multi-width demonstration compounds in:
  `tiledata/pirate-isles/ship-cabin-mod/assembled/`
    - compact-5x6.png  ( 80x96, 5x6)
    - standard-7x6.png (112x96, 7x6)
    - galleon-9x6.png  (144x96, 9x6)

And renders two 4x nearest-neighbor QA sheets:
  - `tiledata/pirate-isles/ship-cabin-mod/sheet_parts_4x.png`
  - `tiledata/pirate-isles/ship-cabin-mod/sheet_assembled_4x.png`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Sequence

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

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
DECK_TERRAIN_PATH = (
    ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces" / "pi-ship-deck-terrain.png"
)
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "ship-cabin-mod"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)
        return path


# ==============================================================================
# Canonical Roof Seam & Span Helpers (y = 0..31)
# ==============================================================================
def canonical_roof_row_color(y: int) -> RGBA:
    """Exact horizontal E-W seam column profile shared at every roof tile boundary."""
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    yl = R["yellow"]

    if y in (0, 1):
        # Sky margin above low taffrail handrail (corner finials occupy inner cols of roof-l/r)
        return CLEAR
    # Rear (north) low taffrail balustrade (y = 2..7)
    if y == 2:
        return dw[1]
    if y == 3:
        return yl[4]  # Continuous gleaming brass taffrail bar
    if y == 4:
        return cha[4]  # Oiled teak rail beam
    if y == 5:
        return dw[2]  # Recessed dark gutter behind open baluster spacing
    if y == 6:
        return wd[2]
    if y == 7:
        return cha[3]  # Rear taffrail bottom shoe

    # Weathered horizontal teak poop-deck plank courses (5 courses x 3px = y 8..22)
    if 8 <= y <= 22:
        course = (y - 8) // 3
        ry = (y - 8) % 3
        if course == 0:
            # Cast shadow directly south of north taffrail
            return (dw[2], fw[2], fw[2])[ry]
        if ry == 0:
            return fw[1]  # Caulked horizontal deck plank seam
        if ry == 1:
            bevels = (fw[2], cd[4], fw[4], cd[4], sl[4])
            return bevels[course]
        bodies = (fw[2], fw[3], sl[3], fw[3], fw[2])
        return bodies[course]

    # Front quarterdeck low balustrade rail (y = 23..27)
    if y == 23:
        return dw[1]
    if y == 24:
        return yl[4]  # Continuous gleaming brass front rail
    if y == 25:
        return cha[5]  # Sunlit carved teak front rail
    if y == 26:
        return wd[2]  # Recessed dark teak fascia between balusters
    if y == 27:
        return dw[2]

    # Overhanging eaves at bottom 4px (y = 28..31)
    if y == 28:
        return cha[6]  # Sunlit projecting cornice upper lip
    if y == 29:
        return cha[4]  # Molded teak cornice fascia
    if y == 30:
        return wd[2]  # Dentil trim band (brass dentils placed at x=3..4, 11..12)
    return dw[0]  # Crisp bottom eave drip-edge shadow (y = 31)


def fill_canonical_roof_span(
    cv: Canvas,
    x0: int = 0,
    x1: int | None = None,
    *,
    stagger_seed: int = 0,
) -> None:
    """Paint the repeatable horizontal poop-deck roof profile across [x0..x1].

    Columns x=0 and x=cv.w-1 strictly retain `canonical_roof_row_color(y)` when
    spanning the full tile width so adjacent roof parts join with 0px seam delta.
    """
    if x1 is None:
        x1 = cv.w - 1
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]

    for y in range(32):
        base = canonical_roof_row_color(y)
        if base == CLEAR:
            continue
        cv.hline(x0, x1, y, base)

    # Interior woodgrain & specular variation (strictly inside seam columns)
    ix0 = max(x0, 1)
    ix1 = min(x1, cv.w - 2)

    # Subtle NW brass glints along rear & front rails (away from x=0, 15 seams)
    for gx in range(ix0, ix1 + 1):
        if gx % 8 in (2, 3, 4):
            cv.p(gx, 3, yl[5])
            cv.p(gx, 24, yl[5])

    # Turned teak balusters at 8px pitch: x%16 in (2,3,4) and (10,11,12)
    # Gap inside tile = 5px (5..9); gap across tile seam = 5px (13,14,15,0,1)!
    for bx_start in (2, 10):
        if bx_start >= ix0 and bx_start + 2 <= ix1:
            # Rear taffrail baluster (y = 5..6) + brass post pin at y = 2
            cv.vline(bx_start, 5, 6, dw[1])
            cv.vline(bx_start + 1, 5, 6, cha[5])
            cv.vline(bx_start + 2, 5, 6, cha[3])
            cv.p(bx_start + 1, 2, yl[4])

            # Front quarterdeck baluster (y = 26..27)
            cv.vline(bx_start, 26, 27, dw[1])
            cv.vline(bx_start + 1, 26, 27, cha[5])
            cv.vline(bx_start + 2, 26, 27, cha[3])

    # Poop-deck plank butt joints, treenail pegs, and subtle sea-salt grain (y = 8..22)
    butt_offsets = (
        (5 + stagger_seed * 4) % 10 + 3,
        (11 + stagger_seed * 5) % 10 + 3,
        (3 + stagger_seed * 7) % 10 + 3,
        (9 + stagger_seed * 3) % 10 + 3,
        (6 + stagger_seed * 6) % 10 + 3,
    )
    for course in range(5):
        y_top = 8 + course * 3
        jx = butt_offsets[course]
        if ix0 + 1 <= jx <= ix1 - 1:
            cv.vline(jx, y_top + 1, y_top + 2, fw[1] if course > 0 else dw[1])
            if course > 0:
                cv.p(jx - 1, y_top + 1, fw[2])
                cv.p(jx + 1, y_top + 1, cd[5] if course in (1, 3) else fw[4])
        # Subtle woodgrain ticks on interior pixels
        for x in range(ix0, ix1 + 1):
            if x == jx:
                continue
            h = (x * 7 + course * 13 + stagger_seed * 19) % 11
            if course > 0 and h == 0:
                cv.p(x, y_top + 2, sl[4] if course % 2 else cd[3])
            elif course > 0 and h == 4:
                cv.p(x, y_top + 1, cd[5] if course % 2 else fw[4])

    # Gleaming brass dentil studs on overhanging cornice fascia (y = 30, 8px pitch)
    for dx in (3, 11):
        if dx >= ix0 and dx + 1 <= ix1:
            cv.p(dx, 30, yl[4])
            cv.p(dx + 1, 30, og[3])


# ==============================================================================
# 1-4. Roof Modular Parts (16x32 each)
# ==============================================================================
def build_roof_mA() -> Canvas:
    """2. pi-scab-roof-mA.png (16x32, 1x2) — Mid roof span A."""
    cv = Canvas(16, 32)
    fill_canonical_roof_span(cv, 0, 15, stagger_seed=0)
    return cv


def build_roof_mB() -> Canvas:
    """3. pi-scab-roof-mB.png (16x32, 1x2) — Mid roof span B w/ brass skylight & wood louver."""
    cv = Canvas(16, 32)
    fill_canonical_roof_span(cv, 0, 15, stagger_seed=2)

    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    cr = R["cream"]

    # Raised clerestory skylight hatch + angled wood louver centered in x=2..13, y=9..21
    # Leaves x=0..1 and x=14..15 on the exact canonical poop-deck plank profile!
    # SE deck AO drop shadow around raised coaming
    cv.hline(3, 14, 21, dw[2])
    cv.vline(14, 10, 21, dw[2])

    # Outer carved dark-teak clerestory coaming box (x=2..13, y=9..20)
    cv.rect(2, 9, 13, 20, dw[1])
    cv.hline(3, 12, 9, cha[6])   # Top NW sunlit coaming bevel
    cv.vline(2, 10, 19, cha[5])  # Left NW sunlit coaming bevel
    cv.vline(13, 10, 19, cha[2]) # Right SE shaded coaming edge

    # Brass corner reinforcement L-plates
    for cx_b, cy_b, col_b in (
        (2, 9, yl[5]),
        (13, 9, yl[4]),
        (2, 16, yl[4]),
        (13, 16, og[3]),
    ):
        cv.p(cx_b, cy_b, col_b)

    # Upper sloped brass-framed glazed skylight panes (x=3..12, y=10..15)
    # Twin casements: left pane x=3..6, brass central ridge spine x=7..8, right pane x=9..12
    for px0, px1 in ((3, 6), (9, 12)):
        for py in range(10, 16):
            for px in range(px0, px1 + 1):
                lx = px - px0
                ly = py - 10
                if lx + ly == 1:
                    col = gl[5]  # Crisp NW sky reflection glint
                elif lx + ly == 2 and ly <= 2:
                    col = gl[4]
                elif py == 15 and 1 <= lx <= 2:
                    col = yl[4]  # Warm interior cabin candle core
                elif py >= 13 and 1 <= lx <= 2:
                    col = og[4] if py == 14 else og[3]
                elif py >= 14:
                    col = og[2]
                else:
                    col = gl[2] if ly < 3 else gl[1]
                cv.p(px, py, col)
        # Subtle horizontal brass muntin bar across mid-skylight (y=12)
        cv.hline(px0, px1, 12, yl[3])
        cv.p(px0, 12, yl[4])

    # Gleaming central brass skylight ridge spine (x=7..8, y=9..16)
    cv.vline(7, 9, 16, yl[5])
    cv.vline(8, 9, 16, og[3])
    cv.p(7, 10, cr[6])

    # Brass mid-sill separating glass skylight from front 3/4 wood louver ventilator (y=16)
    cv.hline(3, 12, 16, yl[4])
    cv.hline(3, 7, 16, yl[5])

    # Front 3/4 vertical clerestory face with slatted teak wood louver vents (x=3..12, y=17..20)
    cv.hline(3, 12, 17, cha[5])  # Upper louver slat (sunlit lip)
    cv.hline(4, 11, 18, dw[0])   # Deep louver vent shadow slot 1
    cv.hline(3, 12, 19, cha[4])  # Lower louver slat
    cv.hline(4, 11, 20, dw[0])   # Deep louver vent shadow slot 2
    cv.p(3, 18, cha[4])
    cv.p(12, 18, wd[2])
    cv.p(3, 20, cha[3])
    cv.p(12, 20, wd[1])

    return cv


def build_roof_l() -> Canvas:
    """1. pi-scab-roof-l.png (16x32, 1x2) — Port roof end-cap.

    Sloped 3/4 left roof edge, rear & front corner timber posts + brass finials,
    and overhanging port eave (x=0..15 at y=28..31 overhanging wall-l x=3 pillar).
    Right edge x=15 aligns pixel-perfectly with roof-mA / roof-mB x=0.
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # Start from canonical span across x=0..15, then carve the sloped left 3/4 port edge
    fill_canonical_roof_span(cv, 0, 15, stagger_seed=1)

    # Clear sky left of sloped port roof edge & rebuild crisp 3/4 angled coping + posts
    for y in range(0, 28):
        if y < 2:
            x_edge = 16  # Cleared except where corner post is drawn below
        elif y <= 6:
            x_edge = 5
        else:
            # Smooth 3/4 oblique slope from x=5 at y=6 out to x=1 at y=24..27
            t = min(1.0, (y - 6) / 18.0)
            x_edge = int(round(5 - 4 * t))
        for x in range(0, min(15, x_edge)):
            cv.p(x, y, CLEAR)

        # Draw sloped port teak & brass coping beam along [x_edge .. x_edge+3] for y=6..24
        if 6 <= y <= 24 and x_edge <= 11:
            cv.p(x_edge, y, dw[0])          # Crisp outer silhouette contour
            cv.p(x_edge + 1, y, cha[6])     # NW sunlit outer teak coping edge
            cv.p(x_edge + 2, y, yl[4])      # Gleaming inlaid brass side-rail strip
            cv.p(x_edge + 3, y, cha[3])     # Inner rail bevel
            if y >= 8:
                cv.p(x_edge + 4, y, dw[2])  # Subtle cast shadow onto port deck planks

    # Rear-Port Corner Timber Newel Post + Turned Brass Finial (x=5..8, y=0..7)
    cv.rect(5, 1, 8, 7, dw[0])
    cv.rect(6, 3, 7, 6, cha[5])
    cv.p(7, 4, cha[4])
    cv.p(7, 5, cha[4])
    # Turned brass ball finial (y=0..2)
    cv.hline(6, 7, 0, dw[0])
    cv.p(6, 1, cr[6])
    cv.p(7, 1, yl[5])
    cv.p(6, 2, yl[5])
    cv.p(7, 2, og[4])

    # Mid-slope side baluster post along port rail (x=3..5, y=12..16)
    cv.rect(3, 12, 5, 15, dw[1])
    cv.vline(4, 12, 15, cha[5])
    cv.p(4, 11, yl[5])

    # Front-Port Corner Timber Newel Post + Turned Brass Finial (x=1..4, y=19..27)
    cv.rect(1, 20, 4, 27, dw[0])
    cv.vline(2, 22, 26, cha[6])
    cv.vline(3, 22, 26, cha[4])
    # Brass finial cap (y=19..21)
    cv.hline(2, 3, 19, dw[0])
    cv.p(2, 20, cr[6])
    cv.p(3, 20, yl[5])
    cv.p(2, 21, yl[5])
    cv.p(3, 21, og[4])

    # Left Eave Overhang (y=28..31, flaring to x=0..14 while x=15 stays canonical!)
    cv.p(0, 28, CLEAR)
    cv.p(1, 28, dw[0])
    cv.hline(2, 14, 28, cha[6])
    cv.p(2, 28, yl[5])  # Brass corner cap glint on projecting port eave

    cv.p(0, 29, dw[0])
    cv.p(1, 29, cha[6])
    cv.hline(2, 14, 29, cha[5])

    cv.p(0, 30, dw[0])
    cv.p(1, 30, yl[5])  # Corner brass eave stud
    cv.p(2, 30, og[4])
    cv.hline(3, 14, 30, wd[2])
    cv.p(11, 30, yl[4])
    cv.p(12, 30, og[3])

    cv.hline(0, 14, 31, dw[0])

    # Guarantee right edge x=15 is 100% canonical
    for y in range(32):
        cv.p(15, y, canonical_roof_row_color(y))

    return cv


def build_roof_r() -> Canvas:
    """4. pi-scab-roof-r.png (16x32, 1x2) — Starboard roof end-cap.

    Matching sloped right roof edge + subtle right-side (SE) shadow + overhanging
    starboard eave. Left edge x=0 aligns pixel-perfectly with roof-mA / roof-mB x=15.
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]

    fill_canonical_roof_span(cv, 0, 15, stagger_seed=3)

    for y in range(0, 28):
        if y < 2:
            x_edge = -1
        elif y <= 6:
            x_edge = 10
        else:
            # Smooth 3/4 oblique slope from x=10 at y=6 out to x=14 at y=24..27
            t = min(1.0, (y - 6) / 18.0)
            x_edge = int(round(10 + 4 * t))
        for x in range(max(1, x_edge + 1), 16):
            cv.p(x, y, CLEAR)

        # Sloped starboard coping beam with deeper SE right-side shading
        if 6 <= y <= 24 and x_edge >= 4:
            cv.p(x_edge, y, dw[0])          # Outer starboard contour
            cv.p(x_edge - 1, y, cha[2])     # Shaded starboard outer teak bevel
            cv.p(x_edge - 2, y, og[3])      # Warm shaded brass side-rail strip
            cv.p(x_edge - 3, y, cha[4])     # NW-facing inner rail edge catching light

    # Rear-Starboard Corner Timber Newel Post + Brass Finial (x=7..10, y=0..7)
    cv.rect(7, 1, 10, 7, dw[0])
    cv.vline(8, 3, 6, cha[4])
    cv.vline(9, 3, 6, cha[2])
    cv.hline(8, 9, 0, dw[0])
    cv.p(8, 1, yl[5])
    cv.p(9, 1, og[3])
    cv.p(8, 2, yl[4])
    cv.p(9, 2, yl[2])

    # Mid-slope side baluster post along starboard rail (x=10..12, y=12..16)
    cv.rect(10, 12, 12, 15, dw[1])
    cv.vline(11, 12, 15, cha[3])
    cv.p(11, 11, yl[4])

    # Front-Starboard Corner Timber Newel Post + Brass Finial (x=11..14, y=19..27)
    cv.rect(11, 20, 14, 27, dw[0])
    cv.vline(12, 22, 26, cha[4])
    cv.vline(13, 22, 26, cha[2])
    cv.hline(12, 13, 19, dw[0])
    cv.p(12, 20, yl[5])
    cv.p(13, 20, og[3])
    cv.p(12, 21, yl[4])
    cv.p(13, 21, yl[2])

    # Right Eave Overhang (y=28..31, flaring to x=15 with subtle SE shadow)
    cv.p(15, 28, CLEAR)
    cv.p(14, 28, dw[0])
    cv.hline(1, 13, 28, cha[5])
    cv.hline(10, 13, 28, cha[4])

    cv.hline(1, 11, 29, cha[4])
    cv.hline(12, 14, 29, cha[3])  # Deeper right-side eave shade
    cv.p(15, 29, dw[0])

    cv.hline(1, 12, 30, wd[2])
    cv.p(3, 30, yl[4])
    cv.p(4, 30, og[3])
    cv.p(13, 30, og[3])  # Shaded starboard corner brass stud
    cv.p(14, 30, dw[2])
    cv.p(15, 30, dw[0])

    cv.hline(1, 15, 31, dw[0])

    # Guarantee left edge x=0 is 100% canonical
    for y in range(32):
        cv.p(0, y, canonical_roof_row_color(y))

    return cv


# ==============================================================================
# Canonical Wall Facade Seam & Span Helpers (y = 0..63)
# ==============================================================================
def canonical_wall_row_color(y: int) -> RGBA:
    """Exact horizontal E-W seam column profile shared at every cabin wall boundary.

    - y = 0..5:   Under-eave cast shadow & carved top cornice fascia
    - y = 6..41:  9 courses of 4px horizontal dark-teak ship strake planking
    - y = 42..45: Carved mahogany & teak dado / waist molding band
    - y = 46..57: 3 courses of lower dark-teak ship strake planking
    - y = 58..62: Grounded dark-teak deck-sill waterway molding (`botLum <= 95`)
    - y = 63:     1px deck contact shadow (`ink[0]`)
    """
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    mp = R["maple"]

    # Under-eave cast shadow & top cornice fascia (y = 0..5)
    if y == 0:
        return dw[1]
    if y == 1:
        return dw[2]
    if y == 2:
        return wd[2]
    if y == 3:
        return cha[4]  # Carved teak upper cornice fascia
    if y == 4:
        return cha[2]
    if y == 5:
        return dw[1]

    # Upper & mid 4px horizontal dark-teak strake courses (y = 6..41)
    if 6 <= y <= 41:
        course = (y - 6) // 4
        ry = (y - 6) % 4
        if ry == 0:
            return dw[1]  # Pitch-caulked horizontal strake seam
        if ry == 1:
            return cha[3] if (course % 2 == 0) else wd[3]  # Overhead-lit plank top bevel
        if ry == 2:
            return wd[2]  # Rich dark-teak heartwood face
        return dw[2]      # Lower strake roundoff

    # Carved mahogany & teak waist / dado molding band (y = 42..45)
    if y == 42:
        return dw[1]
    if y == 43:
        return cha[4]
    if y == 44:
        return mp[2]  # Signature oxblood-mahogany trim line (matches ship-deck-ogv2)
    if y == 45:
        return dw[1]

    # Lower 4px horizontal dark-teak strake courses (y = 46..57)
    if 46 <= y <= 57:
        ry = (y - 46) % 4
        if ry == 0:
            return dw[1]
        if ry == 1:
            return wd[3]
        if ry == 2:
            return wd[2]
        return dw[2]

    # Grounded dark-teak deck-sill molding + 1px contact shadow (y = 58..63)
    if y == 58:
        return dw[1]
    if y == 59:
        return cha[3]  # Beveled top lip of dark-teak deck coaming sill
    if y == 60:
        return wd[2]   # Solid teak waterway sill face
    if y == 61:
        return dw[2]   # Lower sill chamfer
    if y == 62:
        return dw[1]   # Grounded dark sill shoe
    return ink[0]      # 1px contact shadow at y = 63


def fill_canonical_wall_span(
    cv: Canvas,
    x0: int = 0,
    x1: int | None = None,
    *,
    stagger_seed: int = 0,
    add_fascia_studs: bool = True,
) -> None:
    """Paint the seamless dark-teak cabin bulkhead across [x0..x1].

    Preserves `canonical_wall_row_color(y)` at outer seam columns x=0 and x=cv.w-1.
    """
    if x1 is None:
        x1 = cv.w - 1
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    for y in range(64):
        cv.hline(x0, x1, y, canonical_wall_row_color(y))

    ix0 = max(x0, 1)
    ix1 = min(x1, cv.w - 2)
    if ix0 > ix1:
        return

    # Subtle brass cornice studs at y=3 and steel deck-sill bolts at y=60 (8px pitch)
    if add_fascia_studs:
        for tx in range(0, cv.w, 16):
            for off in (4, 12):
                sx = tx + off
                if ix0 <= sx <= ix1:
                    cv.p(sx, 3, yl[4])
                    cv.p(sx, 60, st[3])

    # Staggered vertical plank butt-joints, brass treenail rivets & organic teak grain
    course_starts = [6 + c * 4 for c in range(9)] + [46 + c * 4 for c in range(3)]
    for c_idx, y_c in enumerate(course_starts):
        # Place 1 staggered butt joint per 16px span strictly within local [3..12]
        for tile_off in range(0, cv.w, 16):
            local_j = ((c_idx * 7 + stagger_seed * 5 + (tile_off // 16) * 3) % 9) + 3
            jx = tile_off + local_j
            if ix0 + 1 <= jx <= ix1 - 1:
                cv.vline(jx, y_c + 1, y_c + 3, dw[1])
                # Warm teak end-grain highlight to right of joint
                cv.p(jx + 1, y_c + 1, cha[4] if c_idx < 9 else cha[3])
                # Tiny brass/bronze hull rivet / treenail flanking butt joint
                if c_idx % 2 == 0 and jx - 2 >= ix0:
                    cv.p(jx - 2, y_c + 2, yl[3] if c_idx < 9 else cha[4])
                elif c_idx % 2 == 1 and jx + 2 <= ix1:
                    cv.p(jx + 2, y_c + 2, og[3] if c_idx < 6 else cha[4])

        # Subtle horizontal woodgrain modulation (prevents flat banded look)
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


# ==============================================================================
# 5-11. Cabin Facade Wall Bay Modular Parts (h=4 = 64px)
# ==============================================================================
def build_wall_l() -> Canvas:
    """5. pi-scab-wall-l.png (16x64, 1x4) — Port corner structural timber pillar.

    Port corner structural timber pillar (x=3..8) + carved teak corbel bracket +
    horizontal hull siding (x=9..15) + grounded flared base sill (x=2..15).
    Right edge x=15 joins any mid bay pixel-perfectly.
    """
    cv = Canvas(16, 64)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    # Paint canonical horizontal siding across x=8..15
    fill_canonical_wall_span(cv, 8, 15, stagger_seed=1, add_fascia_studs=False)
    cv.p(12, 3, yl[4])
    cv.p(13, 60, st[3])

    # Port Structural Corner Timber Pillar (x=3..8, y=0..57)
    for y in range(0, 58):
        under_eave = y <= 2
        cv.p(3, y, dw[0])  # Crisp outer port hull contour
        if under_eave:
            cv.p(4, y, dw[2] if y == 2 else dw[1])
            cv.p(5, y, dw[2])
            cv.p(6, y, dw[1])
            cv.p(7, y, dw[2])
            cv.p(8, y, dw[1])
        else:
            # Strong top-left (NW) illumination on port corner timber post
            cv.p(4, y, cha[6] if (4 <= y <= 26 and y % 5 != 0) else cha[5])
            cv.p(5, y, cha[5] if y < 42 else cha[4])
            # Recessed carved vertical fluting groove along center of pillar
            cv.p(6, y, cha[3] if (8 <= y <= 53) else cha[4])
            cv.p(7, y, cha[4] if y < 38 else cha[3])
            cv.p(8, y, dw[1])  # Inner pillar shadow rebate
            # Subtle 1px east cast shadow from pillar onto hull planks
            if y >= 13 and cv.get(9, y) in (wd[2], wd[3], cha[3]):
                cv.p(9, y, dw[2])

    # Pillar upper capital collar ring (x=3..8, y=3..6)
    cv.hline(4, 7, 3, cha[6])
    cv.hline(4, 7, 4, yl[4])  # Brass collar band
    cv.p(4, 4, yl[5])
    cv.hline(4, 7, 5, cha[4])
    cv.hline(4, 8, 6, dw[1])

    # Pillar waist ring aligning with cabin dado band (x=3..8, y=42..45)
    cv.hline(4, 7, 42, dw[1])
    cv.hline(4, 7, 43, cha[5])
    cv.p(4, 43, cha[6])
    cv.hline(4, 7, 44, cha[3])
    cv.hline(4, 7, 45, dw[1])

    # Gleaming brass drift-bolts down the corner pillar shaft
    for by in (15, 27, 36, 50):
        cv.p(5, by, yl[5])
        cv.p(6, by, og[3])
        cv.p(5, by + 1, dw[2])

    # Carved Teak & Gilded Corbel Scroll Bracket under eave (x=8..13, y=2..12)
    bracket_rows = [
        (2, 8, 13, cha[5]),
        (3, 8, 13, cha[6]),
        (4, 8, 12, cha[4]),
        (5, 8, 12, cha[4]),
        (6, 8, 11, cha[4]),
        (7, 8, 11, cha[3]),
        (8, 8, 10, cha[4]),
        (9, 8, 10, cha[3]),
        (10, 8, 9, cha[4]),
        (11, 8, 9, cha[3]),
    ]
    for by, bx0, bx1, bcol in bracket_rows:
        cv.hline(bx0, bx1, by, bcol)
        cv.p(bx1 + 1, by, dw[1])  # Scroll outer shadow contour
    cv.p(9, 3, yl[5])   # Carved gilded scroll volute eye
    cv.p(10, 4, yl[4])
    cv.p(9, 5, og[3])
    cv.p(9, 12, dw[1])

    # Grounded Flared Oak Deck-Knee Base Sill + 1px Contact Shadow (x=2..15, y=57..63)
    cv.hline(3, 9, 57, dw[0])
    cv.hline(4, 8, 57, cha[4])
    cv.p(3, 57, dw[0])

    for y in range(58, 63):
        cv.p(2, y, dw[0])
    cv.hline(3, 9, 58, cha[5])   # Flared knee top bevel
    cv.hline(3, 9, 59, cha[4])
    cv.hline(3, 9, 60, wd[3])
    cv.p(5, 60, yl[4])           # Brass base knee bolt
    cv.p(6, 60, og[3])
    cv.hline(3, 9, 61, dw[2])
    cv.hline(3, 9, 62, dw[1])
    cv.p(10, 58, dw[1])
    cv.p(10, 59, cha[3])

    # Continuous 1px contact shadow across grounded base (x=2..15, y=63)
    cv.hline(2, 15, 63, ink[0])

    # Guarantee right seam x=15 is 100% canonical
    for y in range(64):
        cv.p(15, y, canonical_wall_row_color(y))

    return cv


def build_wall_r() -> Canvas:
    """8. pi-scab-wall-r.png (16x64, 1x4) — Starboard corner timber pillar.

    Starboard corner structural timber pillar (x=7..12) with deeper SE right-side
    shading + carved teak corbel bracket + grounded base sill (x=0..13).
    Left edge x=0 joins any mid bay pixel-perfectly.
    """
    cv = Canvas(16, 64)
    ink = R["ink"]
    dw = R["darkwood"]
    cha = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    # Paint canonical horizontal siding across x=0..7
    fill_canonical_wall_span(cv, 0, 7, stagger_seed=4, add_fascia_studs=False)
    cv.p(3, 3, yl[4])
    cv.p(2, 60, st[3])

    # Starboard Structural Corner Timber Pillar (x=7..12, y=0..57) — deeper right-side shade
    for y in range(0, 58):
        under_eave = y <= 2
        cv.p(12, y, dw[0])  # Crisp outer starboard hull contour
        if under_eave:
            cv.p(7, y, dw[1])
            cv.p(8, y, dw[2])
            cv.p(9, y, dw[1])
            cv.p(10, y, dw[1])
            cv.p(11, y, dw[1])
        else:
            cv.p(7, y, dw[1])  # Inner pillar rebate
            cv.p(8, y, cha[4] if y < 40 else cha[3])  # Narrow NW-facing lit inner bevel
            cv.p(9, y, cha[3] if (8 <= y <= 53) else cha[4])
            cv.p(10, y, wd[2])  # Shaded east face
            cv.p(11, y, dw[2])  # Deep starboard corner shadow

    # Pillar upper capital collar ring (x=8..11, y=3..6)
    cv.hline(8, 11, 3, cha[4])
    cv.hline(8, 11, 4, yl[3])
    cv.p(8, 4, yl[4])
    cv.p(11, 4, og[2])
    cv.hline(8, 11, 5, cha[3])
    cv.hline(7, 11, 6, dw[1])

    # Pillar waist ring (x=8..11, y=42..45)
    cv.hline(8, 11, 42, dw[1])
    cv.hline(8, 11, 43, cha[4])
    cv.p(11, 43, cha[2])
    cv.hline(8, 11, 44, wd[2])
    cv.hline(8, 11, 45, dw[1])

    # Shaded brass drift-bolts down starboard pillar
    for by in (15, 27, 36, 50):
        cv.p(9, by, yl[4])
        cv.p(10, by, og[2])
        cv.p(9, by + 1, dw[1])

    # Carved Teak Corbel Scroll Bracket under eave (x=2..7, y=2..12)
    bracket_rows = [
        (2, 2, 7, cha[4]),
        (3, 2, 7, cha[5]),
        (4, 3, 7, cha[4]),
        (5, 3, 7, cha[3]),
        (6, 4, 7, cha[3]),
        (7, 4, 7, wd[2]),
        (8, 5, 7, cha[3]),
        (9, 5, 7, wd[2]),
        (10, 6, 7, cha[3]),
        (11, 6, 7, wd[2]),
    ]
    for by, bx0, bx1, bcol in bracket_rows:
        cv.hline(bx0, bx1, by, bcol)
        cv.p(bx0 - 1, by, dw[1])
    cv.p(6, 3, yl[4])
    cv.p(5, 4, og[3])
    cv.p(6, 12, dw[1])

    # Grounded Flared Oak Deck-Knee Base Sill + 1px Contact Shadow (x=0..13, y=57..63)
    cv.hline(7, 11, 57, cha[3])
    cv.p(6, 57, dw[1])
    cv.p(12, 57, dw[0])

    for y in range(58, 63):
        cv.p(13, y, dw[0])
    cv.hline(6, 12, 58, cha[4])
    cv.p(12, 58, cha[2])
    cv.hline(6, 12, 59, cha[3])
    cv.p(12, 59, wd[2])
    cv.hline(6, 12, 60, wd[2])
    cv.p(9, 60, yl[3])
    cv.p(10, 60, og[2])
    cv.p(12, 60, dw[2])
    cv.hline(6, 12, 61, dw[2])
    cv.hline(6, 12, 62, dw[1])

    cv.hline(0, 13, 63, ink[0])

    # Guarantee left seam x=0 is 100% canonical
    for y in range(64):
        cv.p(0, y, canonical_wall_row_color(y))

    return cv


def build_wall_mA() -> Canvas:
    """6. pi-scab-wall-mA.png (16x64, 1x4) — Solid weathered dark-teak planking bay A."""
    cv = Canvas(16, 64)
    fill_canonical_wall_span(cv, 0, 15, stagger_seed=0, add_fascia_studs=True)
    return cv


def build_wall_mB() -> Canvas:
    """7. pi-scab-wall-mB.png (16x64, 1x4) — Planking bay B w/ iron strap & brass ring/cleat."""
    cv = Canvas(16, 64)
    fill_canonical_wall_span(cv, 0, 15, stagger_seed=3, add_fascia_studs=True)

    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # Vertical Wrought-Iron Hull Reinforcement Strap (x=7..9, y=5..58)
    for y in range(5, 59):
        cv.p(7, y, st[3] if y > 6 else kr[2])  # NW lit iron edge
        cv.p(8, y, st[2] if y > 6 else kr[1])  # Forged dark-iron flat
        cv.p(9, y, kr[1])                      # Right iron bevel
        if y not in (42, 45, 58):
            cv.p(10, y, dw[1])                 # 1px cast shadow on teak planks

    # Forged iron strap step over the waist molding (y=42..45)
    cv.p(7, 43, st[4])
    cv.p(8, 43, st[3])
    cv.p(7, 44, st[3])

    # Bright forged iron rivets along the vertical strap
    for ry in (9, 17, 48, 55):
        cv.p(7, ry, st[5])
        cv.p(8, ry, st[4])
        cv.p(8, ry + 1, kr[1])

    # Beveled Iron Mounting Boss Escutcheon (x=5..10, y=23..30)
    cv.rect(5, 23, 10, 30, kr[1])
    cv.rect(6, 24, 9, 29, st[2])
    cv.hline(6, 9, 24, st[4])
    cv.vline(6, 24, 29, st[3])
    cv.p(11, 25, dw[1])
    cv.p(11, 29, dw[1])

    # Horned Brass Belaying Cleat across the boss (x=3..12, y=26..27)
    cv.hline(3, 12, 26, yl[4])
    cv.hline(4, 7, 26, yl[5])
    cv.p(3, 26, cr[6])          # Left brass horn glint
    cv.p(12, 26, og[3])         # Right brass horn tip
    cv.hline(4, 11, 27, og[3])
    cv.hline(5, 10, 28, dw[1])  # Cleat drop shadow

    # Hanging Heavy Brass Mooring Ring below cleat (cx=7.5, cy=33.0, y=29..37)
    ring_pixels = [
        # Top eye collar holding the ring (y=28..29)
        (7, 28, yl[5]), (8, 28, og[4]),
        (7, 29, yl[4]), (8, 29, og[3]),
        # Sunlit NW upper-left arc of brass ring
        (5, 30, yl[5]), (6, 30, yl[5]), (9, 30, yl[4]), (10, 30, og[3]),
        (4, 31, yl[5]), (5, 31, og[4]), (10, 31, og[4]), (11, 31, og[2]),
        (4, 32, yl[4]), (5, 32, og[3]), (10, 32, og[3]), (11, 32, yl[1]),
        (4, 33, yl[4]), (5, 33, yl[2]), (10, 33, og[3]), (11, 33, yl[1]),
        # Lower arc catching upward bounce + SE shadow
        (5, 34, yl[3]), (6, 34, og[3]), (9, 34, og[3]), (10, 34, yl[1]),
        (6, 35, yl[4]), (7, 35, yl[4]), (8, 35, og[3]), (9, 35, yl[1]),
        # Cast shadow of hanging ring onto teak wall & iron strap
        (6, 36, dw[1]), (7, 36, kr[1]), (8, 36, kr[1]), (9, 36, dw[1]), (10, 36, dw[1]),
        (11, 34, dw[1]), (12, 32, dw[1]), (12, 33, dw[1]),
    ]
    for rx, ry, rcol in ring_pixels:
        cv.p(rx, ry, rcol)

    return cv


def build_bay_window() -> Canvas:
    """9. pi-scab-bay-window.png (32x64, 2x4) — Candlelit diamond-leaded stern cabin window.

    Warm candlelit 4-pane diamond-leaded mullioned stern cabin window framed in
    dark carved teak & brass studs. Columns x=0 and x=31 preserve the exact
    horizontal plank rows, top cornice fascia, waist rail, and bottom deck sill.
    """
    cv = Canvas(32, 64)
    fill_canonical_wall_span(cv, 0, 31, stagger_seed=2, add_fascia_studs=True)

    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]

    wx0, wx1 = 4, 27
    w_mid = 15.5

    # Cambered (gently arched) dark carved teak window casing (x=4..27, y=8..38)
    for x in range(wx0, wx1 + 1):
        arch_drop = int(round(2.2 * (((x - w_mid) / 11.5) ** 2)))
        yt = 8 + arch_drop
        cv.vline(x, yt, 38, dw[0])
        if wx0 + 1 <= x <= wx1 - 1:
            lit_jamb = cha[5] if x < 10 else (cha[4] if x < 22 else cha[3])
            cv.vline(x, yt + 1, 37, lit_jamb)
            cv.p(x, yt + 1, cha[6] if x < 18 else cha[5])  # Sunlit arch extrados bevel
        # Subtle SE outer frame shadow onto right planks
        if x == wx1:
            cv.vline(wx1 + 1, yt + 2, 38, dw[1])

    # Left outer casing sunlit highlight & brass frame studs
    cv.vline(wx0 + 1, 11, 37, cha[5])
    for sx, sy, scol in (
        (5, 13, yl[5]),
        (5, 24, yl[5]),
        (5, 35, yl[4]),
        (26, 13, yl[4]),
        (26, 24, og[4]),
        (26, 35, og[3]),
        (15, 9, yl[5]),   # Brass arch keystone pair
        (16, 9, og[4]),
    ):
        cv.p(sx, sy, scol)

    # Inner dark-bronze window sash rebate + Warm Candlelit Diamond-Leaded Glass (x=7..24, y=11..36)
    gx0, gx1 = 7, 24
    gy1 = 36
    w_cx, w_cy = 15.5, 25.0
    for gx in range(gx0 - 1, gx1 + 2):
        arch_g = int(round(1.6 * (((gx - w_mid) / 9.0) ** 2)))
        gy0 = 11 + arch_g
        cv.vline(gx, gy0, gy1 + 1, dw[0])
        if gx0 <= gx <= gx1:
            for gy in range(gy0 + 1, gy1 + 1):
                dist = math.hypot((gx - w_cx) * 0.88, (gy - w_cy) * 0.76)
                if dist < 2.6:
                    col = cr[6]
                elif dist < 4.8:
                    col = yl[5]
                elif dist < 7.4:
                    col = og[5]
                elif dist < 10.0:
                    col = og[4]
                elif dist < 12.6:
                    col = og[3]
                else:
                    col = rt[3]

                # Crisp diamond-leaded cames (6px lattice pitch — zero black ink, warm dark bronze)
                lx = gx - gx0
                ly = gy - 12
                if (lx + ly) % 6 == 0 or (lx - ly) % 6 == 0:
                    col = og[3] if dist < 5.5 else (og[2] if dist < 9.5 else rt[2])

                # Upper-left glass pane specular reflection glint
                if gx in (gx0 + 1, gx0 + 2) and gy in (gy0 + 2, gy0 + 3):
                    col = cr[6]
                cv.p(gx, gy, col)

    # Carved Teak & Gleaming Brass Central Mullion (x=15..16) + Horizontal Transom Bar (y=24..25)
    cv.vline(15, 12, gy1, yl[5])
    cv.vline(16, 12, gy1, cha[3])
    cv.hline(gx0, gx1, 24, yl[4])
    cv.hline(gx0, 15, 24, yl[5])
    cv.hline(gx0, gx1, 25, cha[2])
    # Mullion intersection brass boss
    cv.p(15, 24, cr[6])
    cv.p(16, 24, yl[5])

    # Projecting Carved Teak Window Sill + Warm Amber Bounce Light (x=3..28, y=37..40)
    cv.rect(3, 37, 28, 40, dw[0])
    cv.hline(4, 27, 38, yl[4])   # Warm candlelit brass-edged sill top
    cv.hline(8, 23, 38, yl[5])
    cv.hline(4, 27, 39, cha[4])  # Molded teak sill front
    cv.hline(20, 27, 39, cha[3])

    # Cast shadow beneath projecting sill + twin carved teak corbel brackets (y=41..44)
    cv.hline(4, 28, 41, dw[1])
    for kbx, lit_b in ((6, cha[5]), (24, cha[4])):
        cv.rect(kbx - 1, 41, kbx + 2, 44, dw[1])
        cv.vline(kbx, 41, 43, lit_b)
        cv.vline(kbx + 1, 41, 43, cha[3] if lit_b == cha[5] else wd[2])
        cv.p(kbx, 42, yl[4])

    return cv


def build_bay_door() -> Canvas:
    """10. pi-scab-bay-door.png (16x64, 1x4) — Captain's cabin door + compass rose + sconces.

    Arched oak & iron-strapped captain's cabin entrance door (y=21..63) with a
    brass compass-rose medallion on the upper transom (y=5..17) and warm glowing
    brass door sconces (y=22..31). Columns x=0 and x=15 remain 100% canonical.
    """
    cv = Canvas(16, 64)
    fill_canonical_wall_span(cv, 0, 15, stagger_seed=5, add_fascia_studs=False)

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

    # ------------------------------------------------------------------
    # 1. Brass Compass-Rose Medallion on Upper Transom (x=2..13, y=5..16)
    #    Symmetric 12x12 half-integer circle centered at (7.5, 10.5)
    # ------------------------------------------------------------------
    cx_m, cy_m = 7.5, 10.5
    for y in range(5, 17):
        for x in range(2, 14):
            dist = math.hypot(x - cx_m, y - cy_m)
            if dist <= 5.6:
                if dist > 4.6:
                    cv.p(x, y, dw[0])
                elif dist > 3.6:
                    cv.p(x, y, cha[5] if (x + y) < 18 else cha[3])
                else:
                    cv.p(x, y, dw[1])

    # Crisp 8-point gilded brass compass-rose star inside dial
    compass_pts = [
        # N / S / W / E cardinal needles
        (7, 5, yl[5]), (8, 5, yl[4]),
        (7, 6, cr[6]), (8, 6, yl[5]),
        (7, 7, yl[5]), (8, 7, og[4]),
        (7, 13, yl[4]), (8, 13, og[3]),
        (7, 14, yl[4]), (8, 14, og[3]),
        (7, 15, yl[3]), (8, 15, og[2]),
        (2, 10, yl[5]), (2, 11, yl[4]),
        (3, 10, cr[6]), (3, 11, yl[5]),
        (4, 10, yl[5]), (4, 11, og[4]),
        (11, 10, yl[4]), (11, 11, og[3]),
        (12, 10, yl[4]), (12, 11, og[3]),
        (13, 10, og[3]), (13, 11, og[2]),
        # Diagonal NW / NE / SW / SE rays
        (4, 7, yl[5]), (5, 8, yl[4]),
        (11, 7, yl[4]), (10, 8, og[4]),
        (4, 13, yl[4]), (5, 12, og[4]),
        (11, 13, og[3]), (10, 12, og[3]),
        # Center gilded hub
        (6, 10, yl[5]), (9, 10, og[4]),
        (6, 11, og[4]), (9, 11, og[3]),
        (7, 9, yl[5]), (8, 9, og[4]),
        (7, 12, og[4]), (8, 12, og[3]),
        (7, 10, cr[6]), (8, 10, yl[5]),
        (7, 11, yl[5]), (8, 11, og[4]),
    ]
    for px, py, pcol in compass_pts:
        cv.p(px, py, pcol)

    # ------------------------------------------------------------------
    # 2. Sturdy Arched Carved Teak Surround & Oak Door Leaf (x=1..14, y=21..62)
    # ------------------------------------------------------------------
    for y in range(21, 63):
        for x in range(1, 15):
            if y < 28:
                dx_a = (x - 7.5) / 6.9
                dy_a = (y - 28.0) / 7.2
                if dx_a * dx_a + dy_a * dy_a > 1.0:
                    continue
            cv.p(x, y, dw[0])

    for y in range(22, 62):
        for x in range(2, 14):
            if y < 28:
                dx_a = (x - 7.5) / 5.9
                dy_a = (y - 28.0) / 6.1
                if dx_a * dx_a + dy_a * dy_a > 1.0:
                    continue
            cv.p(x, y, cha[5] if x < 8 else cha[3])

    # Gilded brass keystone crest at apex of arch (x=6..9, y=20..23)
    cv.rect(6, 20, 9, 23, dw[0])
    cv.p(7, 20, yl[5])
    cv.p(8, 20, yl[4])
    cv.p(7, 21, cr[6])
    cv.p(8, 21, yl[5])
    cv.p(7, 22, yl[4])
    cv.p(8, 22, og[4])

    # Recessed Arched Oak Door Leaf (x=3..12, y=24..60 — broad 10px doorway!)
    for y in range(24, 61):
        for x in range(3, 13):
            if y < 29:
                dx_d = (x - 7.5) / 5.0
                dy_d = (y - 29.0) / 5.2
                if dx_d * dx_d + dy_d * dy_d > 1.0:
                    continue
            if x in (3, 12) and y >= 28:
                col = dw[1]
            elif y < 29 and (((x - 7.5) / 4.1) ** 2 + ((y - 29.0) / 4.2) ** 2 > 1.0):
                col = dw[1]
            else:
                # Vertical carved warm oak planks (x=4..11)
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
    for py0, py1 in ((29, 37), (44, 55)):
        cv.rect(5, py0, 10, py1, dw[2])
        cv.rect(6, py0 + 1, 9, py1 - 1, cha[3])
        cv.hline(6, 9, py0 + 1, cha[2])
        cv.hline(6, 9, py1 - 1, cha[5])
        cv.vline(6, py0 + 2, py1 - 2, cha[4])

    # Two Forged Wrought-Iron Strap Hinges (y=32..33 and y=49..50, x=3..9)
    for hy in (32, 49):
        cv.rect(3, hy, 9, hy + 1, kr[1])
        cv.hline(4, 8, hy, st[3])
        cv.p(5, hy, st[5])
        cv.p(7, hy, st[5])
        cv.p(9, hy, st[4])

    # Gleaming Brass Lockplate & Ring Handle on right side (x=10..11, y=39..42)
    cv.rect(10, 39, 11, 42, dw[1])
    cv.p(10, 39, yl[5])
    cv.p(11, 39, og[4])
    cv.p(10, 40, cr[6])
    cv.p(11, 40, yl[5])
    cv.p(10, 41, yl[4])
    cv.p(11, 41, og[3])

    # Grounded Dark-Oak & Bronze Cabin Threshold Sill (x=1..14, y=59..62) + y=63 shadow
    cv.hline(2, 13, 59, cha[4])
    cv.hline(4, 11, 59, yl[4])
    cv.hline(2, 13, 60, wd[2])
    cv.hline(2, 13, 61, dw[2])
    cv.hline(1, 14, 62, dw[1])
    cv.hline(0, 15, 63, ink[0])

    # ------------------------------------------------------------------
    # 3. Twin Warm Glowing Brass Door Sconces (x=1..3 & x=12..14, y=21..30)
    #    Crisp dark-iron/brass storm hood + glowing glass cage + bottom finial
    # ------------------------------------------------------------------
    for sx in (2, 13):
        cv.p(sx, 21, yl[4])                       # Brass wall bracket ring
        cv.hline(sx - 1, sx + 1, 22, kr[1])       # Forged storm hood rim
        cv.p(sx, 22, yl[5])                       # Brass hood crown
        cv.hline(sx - 1, sx + 1, 23, dw[0])       # Crisp hood brim shadow
        # Glowing warm-amber glass cage (y=24..27)
        for ly in range(24, 28):
            cv.p(sx - 1, ly, og[4] if ly in (25, 26) else dw[1])
            cv.p(sx, ly, cr[6] if ly == 25 else (yl[5] if ly == 26 else og[5]))
            cv.p(sx + 1, ly, og[3] if ly in (25, 26) else dw[1])
        cv.hline(sx - 1, sx + 1, 28, dw[0])       # Lantern base pan
        cv.p(sx, 28, yl[4])
        cv.p(sx, 29, og[3])                       # Brass drop finial
        cv.p(sx, 30, dw[1])

    # Re-assert canonical x=0 and x=15
    for y in range(64):
        c = canonical_wall_row_color(y)
        cv.p(0, y, c)
        cv.p(15, y, c)

    return cv


def build_bay_porthole() -> Canvas:
    """11. pi-scab-bay-porthole.png (16x64, 1x4) — Riveted brass round porthole.

    Heavy riveted brass round porthole with warm amber interior glow (y=22..40)
    set into the exact same seamless teak wall bay. Uses half-integer center
    (7.5, 31.5) for a true 8-way symmetric pixel-art circle (x=2..13, y=26..37).
    """
    cv = Canvas(16, 64)
    fill_canonical_wall_span(cv, 0, 15, stagger_seed=6, add_fascia_studs=True)

    dw = R["darkwood"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]

    cx, cy = 7.5, 31.5

    # Top forged brass hinge lug (x=6..9, y=23..25)
    cv.rect(6, 23, 9, 25, dw[0])
    cv.p(7, 23, yl[5])
    cv.p(8, 23, yl[4])
    cv.p(7, 24, cr[6])
    cv.p(8, 24, og[4])

    # Circular SE cast shadow on hull planks (reaching y=39..40)
    for y in range(25, 41):
        for x in range(2, 15):
            if math.hypot(x - (cx + 0.7), y - (cy + 1.2)) <= 6.0:
                cv.p(x, y, dw[1])

    # True 8-way symmetric circular heavy brass flange + warm amber glowing glass
    # Half-integer center (7.5, 31.5) with r_outer = 5.85 gives exact 4-2-1-1-2-4 pixel circle!
    for y in range(25, 39):
        for x in range(1, 15):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > 5.85:
                continue
            if dist > 5.05:
                cv.p(x, y, dw[0])  # Crisp round outer contour
            elif dist > 3.55:
                # Heavy cast-brass flange shaded NW -> SE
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
                # Recessed dark-bronze inner sash bezel
                cv.p(x, y, dw[0] if (dx + dy) < 0 else cha[2])
            else:
                # Warm amber candlelit cabin interior glow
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

    # Curved NW glass catchlight & subtle warm bronze cross-muntin inside porthole
    cv.p(6, 30, cr[6])
    cv.p(6, 31, yl[5])
    cv.p(7, 30, yl[5])
    for gx in range(5, 11):
        if gx != 6:
            cv.p(gx, 32, og[3] if gx in (7, 8) else og[2])
    for gy in range(29, 35):
        if gy != 30:
            cv.p(8, gy, og[3] if gy in (31, 32) else og[2])
    cv.p(7, 32, yl[5])

    # 8 Symmetric Brass Flange Rivets around the circular ring
    rivets = [
        (6, 27, cr[6]),
        (9, 27, yl[5]),
        (3, 30, yl[5]),
        (12, 30, yl[4]),
        (3, 33, yl[4]),
        (12, 33, og[3]),
        (6, 36, yl[4]),
        (9, 36, og[3]),
    ]
    for rx, ry, rcol in rivets:
        cv.p(rx, ry, rcol)

    # Bottom drip shadow at y=39..40 (total porthole feature span y=23..40 within y=22..40)
    cv.hline(6, 10, 39, dw[1])
    cv.hline(7, 9, 40, dw[2])

    # Re-assert canonical x=0 and x=15
    for y in range(64):
        c = canonical_wall_row_color(y)
        cv.p(0, y, c)
        cv.p(15, y, c)

    return cv


# ==============================================================================
# Pure Modular Compound Assembly (NO post-paint pixels allowed!)
# ==============================================================================
def snap_compound(
    roof_part_ids: Sequence[str],
    wall_part_ids: Sequence[str],
    out_path: Path,
) -> Path:
    """Assemble a cabin compound purely by pasting saved modular PNGs side-by-side."""
    roof_imgs = [Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA") for pid in roof_part_ids]
    wall_imgs = [Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA") for pid in wall_part_ids]

    roof_w = sum(im.width for im in roof_imgs)
    wall_w = sum(im.width for im in wall_imgs)
    if roof_w != wall_w:
        raise ValueError(f"Roof width {roof_w} != wall width {wall_w} for {out_path.name}")

    comp = Image.new("RGBA", (roof_w, 96), CLEAR)
    x = 0
    for im in roof_imgs:
        if im.height != 32:
            raise ValueError(f"Expected 32px roof height, got {im.size}")
        comp.paste(im, (x, 0))
        x += im.width

    x = 0
    for im in wall_imgs:
        if im.height != 64:
            raise ValueError(f"Expected 64px wall height, got {im.size}")
        comp.paste(im, (x, 32))
        x += im.width

    out_path.parent.mkdir(parents=True, exist_ok=True)
    comp.save(out_path)
    return out_path


# ==============================================================================
# 4x QA Sheets (Zero text/numerals inside part PNGs or sheets)
# ==============================================================================
def draw_framed_grid_cell(
    sheet_1x: Image.Image,
    x0: int,
    y0: int,
    part_im: Image.Image,
) -> None:
    """Paste a part onto a neutral dark-slate 16px-checker cell with 1px frame."""
    w, h = part_im.size
    cell = Image.new("RGBA", (w + 8, h + 8), (38, 49, 62, 255))
    cpx = cell.load()
    # 1px crisp outer border & inner 16px subtle dark-slate checker
    for cy in range(h + 8):
        for cx in range(w + 8):
            if cx in (0, w + 7) or cy in (0, h + 7):
                cpx[cx, cy] = (94, 106, 118, 255)
            elif cx in (1, 2, 3, w + 4, w + 5, w + 6) or cy in (1, 2, 3, h + 4, h + 5, h + 6):
                cpx[cx, cy] = (24, 33, 46, 255)
            else:
                tx = (cx - 4) // 16
                ty = (cy - 4) // 16
                cpx[cx, cy] = (49, 58, 69, 255) if (tx + ty) % 2 == 0 else (39, 51, 64, 255)

    cell.alpha_composite(part_im, (4, 4))
    sheet_1x.alpha_composite(cell, (x0, y0))


def render_parts_sheet(part_order: Sequence[str]) -> Path:
    """Render all 11 modular parts clearly on a neutral dark-slate grid at 4x."""
    # Row 1: 4 roof parts (each 16x32 -> 24x40 framed)
    # Row 2: 7 wall parts (6 x 24px + 1 x 40px + 6 x 6px gaps = 220px -> 244px w/ 12px margins)
    bg = (20, 29, 41, 255)
    sheet_1x = Image.new("RGBA", (244, 142), bg)

    roof_ids = part_order[:4]
    wall_ids = part_order[4:]

    rx = 12
    for pid in roof_ids:
        im = Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")
        draw_framed_grid_cell(sheet_1x, rx, 12, im)
        rx += im.width + 8 + 10

    wx = 12
    for pid in wall_ids:
        im = Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")
        draw_framed_grid_cell(sheet_1x, wx, 60, im)
        wx += im.width + 8 + 6

    sheet_4x = sheet_1x.resize((sheet_1x.width * 4, sheet_1x.height * 4), Image.Resampling.NEAREST)
    SHEET_PARTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PARTS_PATH)
    return SHEET_PARTS_PATH


def render_assembled_sheet(compound_paths: Sequence[Path]) -> Path:
    """Render the 3 assembled compounds side-by-side on real pi-ship-deck-terrain.png at 4x."""
    deck_tile = Image.open(DECK_TERRAIN_PATH).convert("RGBA")
    tw, th = deck_tile.size
    comps = [Image.open(p).convert("RGBA") for p in compound_paths]

    pad_outer = 16
    gap = 16
    deck_w = pad_outer * 2 + sum(im.width for im in comps) + gap * (len(comps) - 1)
    deck_h = 96 + pad_outer * 2

    # Tile real pi-ship-deck-terrain.png across the deck stage
    deck_stage = Image.new("RGBA", (deck_w, deck_h), (20, 29, 41, 255))
    for ty in range(0, deck_h, th):
        for tx in range(0, deck_w, tw):
            deck_stage.paste(deck_tile, (tx, ty))

    cx = pad_outer
    for im in comps:
        deck_stage.alpha_composite(im, (cx, pad_outer))
        cx += im.width + gap

    # Frame the deck stage inside a dark-slate border
    outer = Image.new("RGBA", (deck_w + 16, deck_h + 16), (20, 29, 41, 255))
    frame = Image.new("RGBA", (deck_w + 2, deck_h + 2), (94, 106, 118, 255))
    outer.paste(frame, (7, 7))
    outer.paste(deck_stage, (8, 8))

    sheet_4x = outer.resize((outer.width * 4, outer.height * 4), Image.Resampling.NEAREST)
    SHEET_ASSEMBLED_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_ASSEMBLED_PATH)
    return SHEET_ASSEMBLED_PATH


# ==============================================================================
# Strict Mechanical & Seam QA Verifier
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


def run_qa(part_order: Sequence[str], compound_paths: Sequence[Path]) -> None:
    pal: LoadedPalette = load_palette(PALETTE_PATH)
    errors: list[str] = []
    shas: dict[str, str] = {}

    print("=== PIRATE SHIP STERN CABIN MODULAR KIT — MECHANICAL & SEAM QA ===")
    for pid in part_order:
        p = PARTS_DIR / f"{pid}.png"
        rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.28)
        im = Image.open(p).convert("RGBA")
        arr = np.asarray(im)
        sha = pixel_sha256(im)
        shas[pid] = sha

        alpha = arr[:, :, 3]
        lum = luminance_map(arr)

        is_wall = pid.startswith("pi-scab-wall-") or pid.startswith("pi-scab-bay-")
        bot2_lum = 0.0
        bot16_lum = 0.0
        contact_op = 0
        if is_wall:
            m2 = alpha[-2:, :] == 255
            m16 = alpha[48:64, :] == 255
            contact_op = int((alpha[63, :] == 255).sum())
            bot2_lum = float(lum[-2:, :][m2].mean()) if int(m2.sum()) else 999.0
            bot16_lum = float(lum[48:64, :][m16].mean()) if int(m16.sum()) else 999.0
            if bot2_lum > 95.0 or bot16_lum > 95.0:
                errors.append(
                    f"{pid}: ungrounded bottom row (bot2_lum={bot2_lum:.1f}, bot16_lum={bot16_lum:.1f} > 95)"
                )
            if contact_op < 12:
                errors.append(f"{pid}: y=63 contact shadow has too few opaque pixels ({contact_op})")

        if not rep.ok:
            errors.extend(f"{pid}: {e}" for e in rep.errors)

        extra = (
            f"bot16Lum={bot16_lum:4.1f} bot2Lum={bot2_lum:4.1f} y63_op={contact_op:2d}"
            if is_wall
            else "tier=roof                    "
        )
        print(
            f"  {pid:24s} {rep.width:2d}x{rep.height:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} {extra} sha={sha[:12]}"
        )

    # Distinctness checks
    if shas["pi-scab-roof-mA"] == shas["pi-scab-roof-mB"]:
        errors.append("roof-mA and roof-mB have identical pixel SHA!")
    if shas["pi-scab-wall-mA"] == shas["pi-scab-wall-mB"]:
        errors.append("wall-mA and wall-mB have identical pixel SHA!")

    # Exhaustive horizontal seam checks across ALL valid roof & wall joins
    roof_mids = ("pi-scab-roof-mA", "pi-scab-roof-mB")
    roof_pairs: list[tuple[str, str]] = []
    for m in roof_mids:
        roof_pairs.append(("pi-scab-roof-l", m))
        roof_pairs.append((m, "pi-scab-roof-r"))
    for m1 in roof_mids:
        for m2 in roof_mids:
            roof_pairs.append((m1, m2))

    wall_mids = (
        "pi-scab-wall-mA",
        "pi-scab-wall-mB",
        "pi-scab-bay-window",
        "pi-scab-bay-door",
        "pi-scab-bay-porthole",
    )
    wall_pairs: list[tuple[str, str]] = []
    for m in wall_mids:
        wall_pairs.append(("pi-scab-wall-l", m))
        wall_pairs.append((m, "pi-scab-wall-r"))
    for m1 in wall_mids:
        for m2 in wall_mids:
            wall_pairs.append((m1, m2))

    max_roof_delta = 0.0
    roof_alpha_mismatches = 0
    for lp, rp in roof_pairs:
        am, md = check_horizontal_seam(PARTS_DIR / f"{lp}.png", PARTS_DIR / f"{rp}.png")
        roof_alpha_mismatches += am
        max_roof_delta = max(max_roof_delta, md)
        if am > 0 or md > 0.0:
            errors.append(f"Roof seam mismatch {lp} -> {rp}: alpha_rows={am}, max_rgb_delta={md:.1f}")

    max_wall_delta = 0.0
    wall_alpha_mismatches = 0
    for lp, rp in wall_pairs:
        am, md = check_horizontal_seam(PARTS_DIR / f"{lp}.png", PARTS_DIR / f"{rp}.png")
        wall_alpha_mismatches += am
        max_wall_delta = max(max_wall_delta, md)
        if am > 0 or md > 0.0:
            errors.append(f"Wall seam mismatch {lp} -> {rp}: alpha_rows={am}, max_rgb_delta={md:.1f}")

    print(
        f"\n  Horizontal Seams Checked: roof_pairs={len(roof_pairs)} "
        f"(alpha_err={roof_alpha_mismatches}, max_rgb_delta={max_roof_delta:.1f}) | "
        f"wall_pairs={len(wall_pairs)} "
        f"(alpha_err={wall_alpha_mismatches}, max_rgb_delta={max_wall_delta:.1f})"
    )

    # Verify assembled compounds (pv=0, av=0, black=0, zero vertical roof-to-wall cracks)
    print("\n=== ASSEMBLED COMPOUNDS VERIFY ===")
    for cp in compound_paths:
        crep = verify_part_image(cp, pal, max_interior_dark0_ratio=0.28)
        im = Image.open(cp).convert("RGBA")
        arr = np.asarray(im)
        csha = pixel_sha256(im)
        # Check roof bottom (y=31) & wall top (y=32) opaque continuity across cabin body x=3..w-4
        y31_op = arr[31, 3 : im.width - 3, 3] == 255
        y32_op = arr[32, 3 : im.width - 3, 3] == 255
        v_cracks = int((~y31_op | ~y32_op).sum())
        if v_cracks > 0:
            errors.append(f"{cp.name}: {v_cracks}px vertical eave-to-wall crack at y=31..32")
        if not crep.ok:
            errors.extend(f"{cp.name}: {e}" for e in crep.errors)
        print(
            f"  {cp.name:20s} {crep.width:3d}x{crep.height:2d} "
            f"pv={crep.palette_violations} av={crep.alpha_violations} black={crep.pure_black_pixels} "
            f"dark0={crep.interior_dark0_ratio:.3f} eave_wall_cracks={v_cracks} sha={csha[:12]}"
        )

    if errors:
        print("\nQA FAILED:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("\nALL 11 MODULAR PARTS + 3 ASSEMBLED COMPOUNDS PASSED STRICT QA!")


def main() -> None:
    builders = [
        ("pi-scab-roof-l", build_roof_l),
        ("pi-scab-roof-mA", build_roof_mA),
        ("pi-scab-roof-mB", build_roof_mB),
        ("pi-scab-roof-r", build_roof_r),
        ("pi-scab-wall-l", build_wall_l),
        ("pi-scab-wall-mA", build_wall_mA),
        ("pi-scab-wall-mB", build_wall_mB),
        ("pi-scab-wall-r", build_wall_r),
        ("pi-scab-bay-window", build_bay_window),
        ("pi-scab-bay-door", build_bay_door),
        ("pi-scab-bay-porthole", build_bay_porthole),
    ]
    part_order = [pid for pid, _ in builders]
    for pid, fn in builders:
        fn().save(PARTS_DIR / f"{pid}.png")

    compounds = [
        snap_compound(
            [
                "pi-scab-roof-l",
                "pi-scab-roof-mA",
                "pi-scab-roof-mB",
                "pi-scab-roof-mA",
                "pi-scab-roof-r",
            ],
            [
                "pi-scab-wall-l",
                "pi-scab-bay-porthole",
                "pi-scab-bay-door",
                "pi-scab-bay-porthole",
                "pi-scab-wall-r",
            ],
            ASSEMBLED_DIR / "compact-5x6.png",
        ),
        snap_compound(
            [
                "pi-scab-roof-l",
                "pi-scab-roof-mA",
                "pi-scab-roof-mB",
                "pi-scab-roof-mB",
                "pi-scab-roof-mB",
                "pi-scab-roof-mA",
                "pi-scab-roof-r",
            ],
            [
                "pi-scab-wall-l",
                "pi-scab-bay-window",
                "pi-scab-bay-door",
                "pi-scab-bay-window",
                "pi-scab-wall-r",
            ],
            ASSEMBLED_DIR / "standard-7x6.png",
        ),
        snap_compound(
            [
                "pi-scab-roof-l",
                "pi-scab-roof-mA",
                "pi-scab-roof-mB",
                "pi-scab-roof-mA",
                "pi-scab-roof-mB",
                "pi-scab-roof-mA",
                "pi-scab-roof-mB",
                "pi-scab-roof-mA",
                "pi-scab-roof-r",
            ],
            [
                "pi-scab-wall-l",
                "pi-scab-bay-window",
                "pi-scab-wall-mB",
                "pi-scab-bay-door",
                "pi-scab-wall-mA",
                "pi-scab-bay-window",
                "pi-scab-wall-r",
            ],
            ASSEMBLED_DIR / "galleon-9x6.png",
        ),
    ]

    render_parts_sheet(part_order)
    render_assembled_sheet(compounds)
    run_qa(part_order, compounds)


if __name__ == "__main__":
    main()
