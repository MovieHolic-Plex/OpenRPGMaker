#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `steampunk_city` (`sp_stall2`, prefix `sp-stall2`).

Strict 3/4 Orthographic RPG top-down pixel art locked to `fable-city.json`.
Outputs (inside target scratch directory only):
  1.  parts/sp-stall2-roof-l.png       (16x16)
  2.  parts/sp-stall2-roof-m.png       (16x16)
  3.  parts/sp-stall2-roof-r.png       (16x16)
  4.  parts/sp-stall2-bay-l.png        (16x32)
  5.  parts/sp-stall2-bay-m.png        (16x32)
  6.  parts/sp-stall2-bay-r.png        (16x32)
  7.  parts/sp-stall2-ov-clockwork.png (16x32, transparent upper overlay)
  8.  parts/sp-stall2-ov-newsboy.png   (16x32, transparent upper overlay)
  9.  parts/sp-stall2-ov-elixir.png    (16x32, transparent upper overlay)
  10. parts/sp-stall2-ov-tea.png       (16x32, transparent upper overlay)
  11. parts/sp-stall2-seat-iron.png    (32x32, lower courtyard snap)
  -   preview_4x.png                   (4x nearest-neighbor composite preview)
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import Mapping

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    LoadedPalette,
    PartVerifyReport,
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
BASE_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2c_draw/sp_stall2"
)
PARTS_DIR = BASE_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def ramp_rgba(pal: LoadedPalette, name: str, idx: int) -> RGBA:
    r, g, b = pal.ramps[name][idx]
    return (r, g, b, 255)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


# ===========================================================================
# PART GROUP A: 6 Structural Tiles (roof-{l,m,r} 16x16 + bay-{l,m,r} 16x32)
# ===========================================================================


def roof_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Periodic 4px ribbed verdigris-copper & riveted brass pitched canopy roof.

    4px periodicity:
      - x % 4 in (0, 3) -> flat verdigris-copper patina sheet
      - x % 4 == 1      -> dark standing-seam groove
      - x % 4 == 2      -> NW-lit raised riveted brass/copper standing rib
    Because x=15 (15 % 4 == 3) and x=0 (0 % 4 == 0) both evaluate to the flat base,
    col[15] and col[0] match 100% pixel-for-pixel across all horizontal tile seams.
    """
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    phase = x % 4  # 0=base, 1=groove, 2=standing rib, 3=base

    if y < 2:
        return TRANSPARENT
    if y == 2:
        # 0-degree horizontal crest silhouette outline
        return C("kuro", 0)
    if y == 3:
        # Burnished riveted brass horizontal ridge crest beam
        if phase == 1:
            return C("yellow", 3)
        if phase == 2:
            return C("yellow", 5)
        return C("yellow", 4)
    if y == 4:
        # Brass ridge under-flange casting crisp shadow onto upper copper sheet
        if phase == 1:
            return C("cha", 2)
        if phase == 2:
            return C("orange", 4)
        return C("orange", 2)

    # Upper pitched verdigris-copper canopy slope (y=5..7, NW sunlit)
    if y == 5:
        if phase == 1:
            return C("midori", 2)
        if phase == 2:
            return C("yellow", 4)
        return C("midori", 5)
    if y == 6:
        if phase == 1:
            return C("midori", 2)
        if phase == 2:
            return C("straw", 4)
        return C("midori", 4)
    if y == 7:
        if phase == 1:
            return C("midori", 1)
        if phase == 2:
            return C("straw", 3)
        return C("teal", 3)

    # Horizontal riveted brass purlin batten strap across canopy (y=8)
    if y == 8:
        if phase == 1:
            return C("cha", 2)
        if phase == 2:
            return C("yellow", 5)  # bright brass rivet boss on standing rib
        return C("yellow", 3)

    # Lower pitched verdigris-copper canopy slope (y=9..11)
    if y == 9:
        if phase == 1:
            return C("midori", 1)
        if phase == 2:
            return C("straw", 3)
        return C("midori", 4)
    if y == 10:
        if phase == 1:
            return C("midori", 1)
        if phase == 2:
            return C("midori", 5)
        return C("midori", 3)
    if y == 11:
        if phase == 1:
            return C("kuro", 1)
        if phase == 2:
            return C("midori", 4)
        return C("midori", 2)

    # Wrought-iron & bronze eave molding bezel (y=12)
    if y == 12:
        if phase == 2:
            return C("yellow", 2)
        return C("kuro", 1)

    # Riveted burnished brass & copper eave valance fascia (y=13..14)
    if y == 13:
        if phase == 2:
            return C("yellow", 5)
        if phase == 1:
            return C("orange", 3)
        return C("yellow", 4)
    if y == 14:
        if phase == 2:
            return C("orange", 4)
        if phase == 1:
            return C("cha", 2)
        return C("yellow", 3)

    # Crisp wrought-iron bottom drip lip (y=15)
    return C("kuro", 0)


def build_roof_l(pal: LoadedPalette) -> Image.Image:
    """16x16 Left vertical-eave steampunk canopy (x=0 transparent, left brass spire finial, x=15 seam)."""
    cv = Canvas(16, 16)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(2, 16):
        for x in range(1, 16):
            cv.set(x, y, roof_core_pixel(pal, x, y))

    # Turned brass corner finial rising at x=2..3, y=0..2
    cv.set(2, 0, C("yellow", 5))
    cv.set(3, 0, C("kuro", 1))
    cv.set(1, 1, C("kuro", 0))
    cv.set(2, 1, C("yellow", 5))
    cv.set(3, 1, C("orange", 4))
    cv.set(4, 1, C("kuro", 0))

    # Strictly vertical left wrought-iron outline at x=1 (y=1..15)
    cv.vline(1, 2, 15, C("kuro", 0))

    # NW-lit riveted brass & wrought-iron vertical bargeboard trim (x=2..3)
    cv.set(2, 2, C("yellow", 4))
    cv.set(3, 2, C("orange", 3))
    cv.set(2, 3, C("yellow", 5))
    cv.set(3, 3, C("yellow", 4))
    cv.vline(2, 4, 11, C("yellow", 4))
    cv.set(2, 5, C("yellow", 5))
    cv.set(2, 8, C("orange", 4))
    cv.set(2, 10, C("yellow", 5))
    cv.vline(3, 4, 11, C("cha", 2))
    cv.set(3, 6, C("kuro", 2))
    cv.set(3, 8, C("yellow", 3))

    # Left corner wrought-iron & copper rosette corner plate (x=2..4, y=12..14)
    cv.hline(2, 4, 12, C("kuro", 1))
    cv.set(2, 13, C("yellow", 5))
    cv.set(3, 13, C("orange", 4))
    cv.set(4, 13, C("kuro", 2))
    cv.set(2, 14, C("orange", 4))
    cv.set(3, 14, C("orange", 3))
    cv.set(4, 14, C("kuro", 1))
    cv.hline(2, 4, 15, C("kuro", 0))

    return cv.im


def build_roof_m(pal: LoadedPalette) -> Image.Image:
    """16x16 Seamless middle steampunk canopy (x=0..15 full width + central brass finial at x=7..8)."""
    cv = Canvas(16, 16)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(2, 16):
        for x in range(0, 16):
            cv.set(x, y, roof_core_pixel(pal, x, y))

    # Central turned brass ridge finial at x=7..8, y=0..2 (away from x=0 and x=15 seams)
    cv.set(7, 0, C("yellow", 5))
    cv.set(8, 0, C("kuro", 1))
    cv.set(6, 1, C("kuro", 0))
    cv.set(7, 1, C("yellow", 5))
    cv.set(8, 1, C("orange", 4))
    cv.set(9, 1, C("kuro", 0))
    cv.set(7, 2, C("yellow", 4))
    cv.set(8, 2, C("orange", 3))

    # Central riveted brass vertical seam batten at x=7..8 (y=3..14)
    cv.set(7, 3, C("yellow", 5))
    cv.set(8, 3, C("yellow", 4))
    cv.vline(7, 4, 11, C("cha", 2))
    cv.vline(8, 4, 11, C("yellow", 4))
    cv.set(8, 6, C("yellow", 5))
    cv.set(7, 8, C("orange", 3))
    cv.set(8, 8, C("yellow", 5))
    cv.set(8, 10, C("straw", 4))
    cv.set(7, 12, C("kuro", 2))
    cv.set(8, 12, C("steel", 3))
    cv.set(7, 13, C("orange", 4))
    cv.set(8, 13, C("yellow", 5))
    cv.set(7, 14, C("cha", 3))
    cv.set(8, 14, C("orange", 4))

    return cv.im


def build_roof_r(pal: LoadedPalette) -> Image.Image:
    """16x16 Right vertical-eave steampunk canopy (x=0..14 solid, x=15 transparent, right brass finial)."""
    cv = Canvas(16, 16)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(2, 16):
        for x in range(0, 15):
            cv.set(x, y, roof_core_pixel(pal, x, y))

    for y in range(5, 12):
        if y != 8:
            cv.set(11, y, C("midori", 2))

    # Shaded right turned brass finial at x=12..13, y=0..2
    cv.set(12, 0, C("yellow", 4))
    cv.set(13, 0, C("kuro", 1))
    cv.set(11, 1, C("kuro", 0))
    cv.set(12, 1, C("yellow", 4))
    cv.set(13, 1, C("orange", 3))
    cv.set(14, 1, C("kuro", 0))

    cv.vline(14, 2, 15, C("kuro", 0))

    # Shaded right brass & wrought-iron vertical bargeboard (x=12..13)
    cv.set(12, 2, C("yellow", 3))
    cv.set(13, 2, C("cha", 2))
    cv.set(12, 3, C("yellow", 4))
    cv.set(13, 3, C("yellow", 2))
    cv.vline(12, 4, 11, C("cha", 2))
    cv.set(12, 8, C("orange", 3))
    cv.vline(13, 4, 11, C("yellow", 3))
    cv.set(13, 5, C("yellow", 4))
    cv.set(13, 8, C("orange", 3))
    cv.set(13, 10, C("straw", 3))

    # Shaded right corner bronze rosette plate (x=11..13, y=12..14)
    cv.hline(11, 13, 12, C("kuro", 1))
    cv.set(11, 13, C("kuro", 2))
    cv.set(12, 13, C("yellow", 4))
    cv.set(13, 13, C("orange", 3))
    cv.set(11, 14, C("kuro", 1))
    cv.set(12, 14, C("orange", 3))
    cv.set(13, 14, C("cha", 2))
    cv.hline(11, 13, 15, C("kuro", 0))

    return cv.im


def bay_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Seamless 4px-periodic base column pattern for 16x32 Victorian Steampunk stall bay."""
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    phase = x % 4  # 0=base, 1=groove, 2=rib/bracket, 3=base

    if y == 0:
        return C("kuro", 0)
    if y == 1:
        return C("darkwood", 1) if phase in (1, 2) else C("kuro", 1)

    # y=2..13: Recessed dark wainscoted kiosk interior + copper steam pipe (y=3) + shelf (y=7)
    if y == 2:
        return C("kuro", 1)
    if y == 3:
        if phase == 2:
            return C("yellow", 2)
        if phase == 1:
            return C("cha", 1)
        return C("cha", 2)
    if y in (4, 5, 6):
        if phase == 1 and y >= 5:
            return C("kuro", 1)
        return C("darkwood", 2) if y == 5 else C("darkwood", 1)
    if y == 7:
        return C("cha", 2) if phase == 2 else C("wood", 2)
    if y == 8:
        return C("kuro", 1)
    if y in (9, 10, 11, 12):
        if phase == 1 and y in (10, 11):
            return C("darkwood", 1)
        return C("wood", 1) if y <= 10 else C("darkwood", 2)
    if y == 13:
        return C("darkwood", 1)

    # y=14..18: Polished dark mahogany counter top + gleaming brass-inlaid front lip
    if y == 14:
        return C("wood", 2)
    if y == 15:
        return C("cha", 4)
    if y == 16:
        return C("maple", 3)
    if y == 17:
        return C("cha", 3)
    if y == 18:
        if phase == 2:
            return C("yellow", 4)
        return C("cha", 5)

    # y=19..28: Mahogany front apron with wrought-iron brackets & riveted brass trim
    if y == 19:
        return C("steel", 2) if phase == 2 else C("kuro", 1)
    if y == 20:
        if phase == 2:
            return C("yellow", 4)
        if phase == 1:
            return C("yellow", 2)
        return C("straw", 3)
    if y == 21:
        return C("steel", 3) if phase == 2 else C("kuro", 2)
    if 22 <= y <= 26:
        if phase == 1:
            return C("darkwood", 1)
        if phase == 2:
            return C("steel", 3) if y <= 24 else C("kuro", 3)
        return C("cha", 2) if y <= 24 else C("wood", 2)
    if y == 27:
        if phase == 2:
            return C("steel", 3)
        if phase == 1:
            return C("kuro", 2)
        return C("straw", 2)
    if y == 28:
        return C("kuro", 1)

    # y=29..31: Cast-iron plinth kickplate + contact shadow
    if y == 29:
        return C("steel", 2) if phase == 2 else C("kuro", 2)
    if y == 30:
        return C("asphalt", 0)
    return C("ink", 0)


def _draw_brass_pressure_gauge(cv: Canvas, pal: LoadedPalette, gx: int, gy: int) -> None:
    """Draw a 4x4 round Victorian brass pressure gauge with porcelain dial, red needle & copper pipes."""
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    cv.set(gx - 1, gy + 1, C("orange", 4))
    cv.set(gx - 1, gy + 2, C("orange", 2))
    cv.set(gx + 4, gy + 1, C("orange", 3))
    cv.set(gx + 4, gy + 2, C("cha", 2))

    cv.set(gx, gy, C("yellow", 4))
    cv.set(gx + 1, gy, C("yellow", 5))
    cv.set(gx + 2, gy, C("yellow", 4))
    cv.set(gx + 3, gy, C("orange", 3))

    cv.set(gx, gy + 1, C("yellow", 5))
    cv.set(gx + 1, gy + 1, C("white", 6))
    cv.set(gx + 2, gy + 1, C("red", 3))
    cv.set(gx + 3, gy + 1, C("yellow", 3))

    cv.set(gx, gy + 2, C("yellow", 4))
    cv.set(gx + 1, gy + 2, C("kuro", 2))
    cv.set(gx + 2, gy + 2, C("cream", 5))
    cv.set(gx + 3, gy + 2, C("orange", 3))

    cv.set(gx, gy + 3, C("orange", 3))
    cv.set(gx + 1, gy + 3, C("yellow", 3))
    cv.set(gx + 2, gy + 3, C("orange", 3))
    cv.set(gx + 3, gy + 3, C("cha", 2))


def build_bay_l(pal: LoadedPalette) -> Image.Image:
    """16x32 Left structural steampunk bay (wrought-iron post + copper pipe + scrolled iron apron panel)."""
    cv = Canvas(16, 32)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(0, 32):
        for x in range(1, 16):
            cv.set(x, y, bay_core_pixel(pal, x, y))

    cv.vline(1, 0, 30, C("kuro", 0))
    cv.set(1, 31, C("ink", 0))

    # x=2..3 Wrought-iron corner pillar + gleaming copper steam riser pipe + red valve wheel (y=0..13)
    cv.set(2, 0, C("kuro", 0))
    cv.set(3, 0, C("kuro", 0))
    cv.set(2, 1, C("kuro", 2))
    cv.set(3, 1, C("cha", 2))
    for y in range(2, 14):
        cv.set(2, y, C("steel", 3) if y < 9 else C("kuro", 3))
        cv.set(3, y, C("orange", 3))
        cv.set(4, y, C("kuro", 1))
    cv.set(2, 4, C("yellow", 4))
    cv.set(2, 11, C("yellow", 3))
    cv.set(3, 5, C("yellow", 4))
    cv.set(3, 10, C("yellow", 4))
    cv.set(2, 7, C("red", 3))
    cv.set(3, 7, C("red", 4))
    cv.set(2, 8, C("red", 2))
    cv.set(3, 8, C("yellow", 5))

    # Counter left brass corner binding & polished mahogany sheen (y=14..18)
    cv.set(2, 14, C("yellow", 3))
    cv.set(3, 14, C("wood", 3))
    cv.vline(2, 15, 17, C("yellow", 4))
    cv.set(3, 15, C("cha", 5))
    cv.hline(5, 10, 15, C("cha", 5))
    cv.hline(11, 13, 16, C("cha", 4))
    cv.set(2, 18, C("yellow", 5))
    cv.set(3, 18, C("yellow", 4))
    cv.hline(4, 9, 18, C("cha", 6))

    # Lower left wrought-iron S-scroll corbel bracket + framed mahogany panel w/ copper steam feeder
    cv.set(2, 19, C("steel", 4))
    cv.set(3, 19, C("steel", 3))
    cv.set(4, 19, C("steel", 2))
    cv.vline(2, 20, 27, C("steel", 3))
    cv.vline(3, 20, 27, C("kuro", 2))
    cv.set(2, 20, C("yellow", 4))
    cv.set(4, 20, C("steel", 4))
    cv.set(4, 21, C("steel", 4))
    cv.set(5, 21, C("steel", 3))
    cv.set(3, 22, C("steel", 4))
    cv.set(4, 22, C("steel", 3))
    cv.set(2, 26, C("yellow", 4))
    cv.set(2, 28, C("kuro", 2))
    cv.set(3, 28, C("kuro", 1))

    # Recessed bevel mahogany frame (x=6..12, y=22..26) + horizontal copper steam pipe & brass valve tap
    cv.rect(6, 22, 12, 26, C("cha", 2))
    cv.hline(6, 12, 22, C("cha", 3))
    cv.hline(6, 12, 26, C("darkwood", 2))
    cv.hline(7, 13, 24, C("orange", 3))  # copper manifold line feeding right toward middle gauges
    cv.set(8, 23, C("yellow", 5))        # small brass petcock valve on manifold
    cv.set(8, 24, C("yellow", 4))
    cv.set(11, 24, C("orange", 4))

    cv.set(2, 29, C("steel", 3))
    cv.set(3, 29, C("steel", 2))
    cv.set(2, 30, C("kuro", 1))
    cv.set(3, 30, C("kuro", 1))

    return cv.im


def build_bay_m(pal: LoadedPalette) -> Image.Image:
    """16x32 Seamless middle steampunk bay (x=0..15 full width, hero central brass pressure gauge)."""
    cv = Canvas(16, 32)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(0, 32):
        for x in range(0, 16):
            cv.set(x, y, bay_core_pixel(pal, x, y))

    # Subtle recessed interior vertical copper feeder pipe at x=8
    cv.set(8, 3, C("yellow", 3))
    cv.vline(8, 4, 6, C("cha", 2))
    cv.set(8, 7, C("cha", 3))
    cv.vline(8, 9, 12, C("wood", 2))

    # Polished mahogany counter top woodgrain sheen + inlaid brass join strip at x=8 (y=15..17)
    cv.hline(2, 6, 15, C("cha", 5))
    cv.set(8, 15, C("yellow", 3))
    cv.set(8, 16, C("straw", 3))
    cv.set(8, 17, C("yellow", 2))
    cv.hline(10, 13, 15, C("cha", 5))
    cv.hline(3, 6, 18, C("cha", 6))

    # Wrought-iron scroll brackets at x=3..4 and x=11..12 + central 4x4 Brass Pressure Gauge (x=6..9, y=22..25)
    cv.set(3, 21, C("steel", 3))
    cv.set(4, 21, C("steel", 4))
    cv.set(4, 22, C("steel", 3))
    cv.set(11, 21, C("steel", 4))
    cv.set(12, 21, C("steel", 3))
    cv.set(11, 22, C("steel", 3))
    _draw_brass_pressure_gauge(cv, pal, gx=6, gy=22)

    return cv.im


def build_bay_r(pal: LoadedPalette) -> Image.Image:
    """16x32 Right structural steampunk bay (shaded wrought-iron post + scrolled iron mahogany panel)."""
    cv = Canvas(16, 32)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(0, 32):
        for x in range(0, 15):
            cv.set(x, y, bay_core_pixel(pal, x, y))

    cv.vline(14, 0, 30, C("kuro", 0))
    cv.set(14, 31, C("ink", 0))

    # x=12..13 Shaded right wrought-iron corner pillar + copper riser pipe (y=0..13)
    cv.set(12, 0, C("kuro", 0))
    cv.set(13, 0, C("kuro", 0))
    cv.set(12, 1, C("cha", 1))
    cv.set(13, 1, C("kuro", 1))
    for y in range(2, 14):
        cv.set(11, y, C("kuro", 1))
        cv.set(12, y, C("orange", 2))
        cv.set(13, y, C("kuro", 2))
    cv.set(12, 5, C("yellow", 3))
    cv.set(12, 10, C("yellow", 3))
    cv.set(13, 4, C("yellow", 2))
    cv.set(13, 11, C("yellow", 2))

    # Shaded right brass-cornered mahogany counter end-cap (x=12..13, y=14..18)
    cv.hline(3, 7, 15, C("cha", 5))
    cv.set(12, 14, C("wood", 2))
    cv.set(13, 14, C("yellow", 2))
    cv.vline(12, 15, 17, C("cha", 3))
    cv.vline(13, 15, 17, C("yellow", 3))
    cv.set(12, 18, C("yellow", 3))
    cv.set(13, 18, C("yellow", 4))

    # Shaded right wrought-iron S-scroll corbel bracket (x=10..13, y=19..28)
    cv.set(11, 19, C("steel", 2))
    cv.set(12, 19, C("steel", 2))
    cv.set(13, 19, C("steel", 3))
    cv.vline(12, 20, 27, C("kuro", 2))
    cv.vline(13, 20, 27, C("steel", 2))
    cv.set(13, 20, C("yellow", 3))
    cv.set(11, 20, C("steel", 3))
    cv.set(10, 21, C("steel", 2))
    cv.set(11, 21, C("steel", 3))
    cv.set(11, 22, C("steel", 2))
    cv.set(12, 22, C("steel", 3))
    cv.set(13, 26, C("yellow", 3))
    cv.set(12, 28, C("kuro", 1))
    cv.set(13, 28, C("kuro", 1))

    # Symmetrical recessed mahogany panel (x=3..9, y=22..26) w/ copper return manifold & brass union
    cv.rect(3, 22, 9, 26, C("cha", 2))
    cv.hline(3, 9, 22, C("cha", 3))
    cv.hline(3, 9, 26, C("darkwood", 2))
    cv.hline(2, 8, 24, C("orange", 2))
    cv.set(4, 24, C("orange", 3))
    cv.set(7, 23, C("yellow", 4))
    cv.set(7, 24, C("yellow", 3))

    cv.set(12, 29, C("steel", 2))
    cv.set(13, 29, C("steel", 1))
    cv.set(12, 30, C("kuro", 0))
    cv.set(13, 30, C("kuro", 0))

    return cv.im


# ===========================================================================
# PART GROUP B: 4 Transparent Upper Overlays (16x32) + 1 Courtyard Seat (32x32)
# ===========================================================================


def build_color_tokens(pal: LoadedPalette) -> dict[str, RGBA]:
    """Single-character ASCII color token table mapped strictly to `fable-city.json`."""
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    return {
        ".": TRANSPARENT,
        # Ground & contact shadows (no #000000; `z` is non-dark0 asphalt[0] for low dark0 ratio)
        "s": C("ink", 0),        # #1a1226 crisp core umbra under iron feet
        "z": C("asphalt", 0),    # #1c1a2c grounded cobblestone shadow penumbra
        "k": C("darkwood", 1),   # #22141c warm mahogany counter contact shadow
        # Wrought-iron & brushed tin / steel
        "i": C("kuro", 1),       # #201e30 dark wrought iron / litho ink
        "I": C("kuro", 2),       # #2f2e42 wrought iron mid-dark
        "m": C("steel", 3),      # #646874 mid wrought iron / tin shade
        "M": C("steel", 4),      # #848a92 lit iron scroll / tin mid
        "S": C("steel", 5),      # #a8aeb0 bright brushed tin / silver case
        "T": C("steel", 6),      # #cdd2d0 embossed tin highlight
        # Burnished brass & gold
        "y": C("yellow", 2),     # #aa8024 deep antique brass shade
        "Y": C("yellow", 3),     # #d4ac38 rich burnished brass mid
        "B": C("yellow", 4),     # #ecd060 bright polished brass
        "F": C("yellow", 5),     # #f8eca0 gleaming gold specular / gas flame core
        # Gleaming copper, bronze & amber elixir
        "c": C("cha", 2),        # #5a2e33 deep bronze / twine shade
        "C": C("orange", 2),     # #a85420 dark hammered copper
        "o": C("orange", 3),     # #d07a2c mid copper / rich amber tonic
        "O": C("orange", 4),     # #e8a448 bright copper / glowing amber elixir
        "A": C("orange", 5),     # #f6cc7c pale glowing amber highlight
        # Mahogany, cedar cork & crimson velvet
        "w": C("wood", 2),       # #4a2e2c dark mahogany rack/tabletop shade
        "W": C("wood", 3),       # #633f2e mid mahogany wood
        "h": C("cha", 4),        # #95593f warm mahogany slat / hemp twine
        "H": C("cha", 5),        # #b47a4c sunlit mahogany slat / cork stopper
        "E": C("cha", 6),        # #d0a068 bright mahogany bullnose highlight
        "r": C("maple", 2),      # #701c2c deep velvet tray shadow
        "R": C("red", 3),        # #b84434 crimson velvet / berry tart / needle
        "P": C("pink", 4),       # #e09aa8 berry glaze highlight
        # Verdigris patina
        "v": C("midori", 2),     # #2a4e48 deep verdigris enamel
        "V": C("midori", 4),     # #588868 lit verdigris copper hood
        # Glowing teal apothecary elixir & crystal glass dome
        "t": C("teal", 3),       # #3c9888 deep glowing teal elixir
        "G": C("teal", 4),       # #6cbca0 bright glowing teal elixir
        "Q": C("teal", 5),       # #a4dcc0 radiant aqua-teal elixir core
        "g": C("glass", 4),      # #5490a8 glass cloche shaded edge
        "L": C("glass", 5),      # #86b8c8 glass cloche mid arc
        "Z": C("glass", 6),      # #c4e0e4 crystal glass specular rim
        "b": C("blue", 4),       # #6c98cc cobalt blue porcelain trim
        # Gazette newsprint, porcelain & pure specular white
        "d": C("cream", 2),      # #ab9a78 newspaper stack shaded page crease
        "n": C("cream", 3),      # #cdbd92 folded newsprint side edge shade
        "N": C("cream", 5),      # #f2e8c4 warm Victorian gazette paper
        "p": C("cream", 6),      # #faf3dc bright cream broadsheet / dial
        "u": C("coolwhite", 4),  # #dde2e8 porcelain shade / steam wisp
        "X": C("white", 6),      # #fcfaf4 pure specular glint / steam / mantle heart
    }


def render_grid(rows: list[str], tokens: Mapping[str, RGBA], w: int, h: int, name: str) -> Image.Image:
    if len(rows) != h:
        raise ValueError(f"{name}: expected {h} rows, got {len(rows)}")
    cv = Canvas(w, h)
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"{name} row {y}: expected length {w}, got {len(row)} ({row!r})")
        for x, ch in enumerate(row):
            if ch not in tokens:
                raise ValueError(f"{name} ({x},{y}): unknown token {ch!r}")
            cv.set(x, y, tokens[ch])
    return cv.im


# ---------------------------------------------------------------------------
# 7. sp-stall2-ov-clockwork.png (16x32)
#    Eave (y=1..8): Interlocking hanging brass & copper cogwheels on iron chains.
#    Counter (y=10..17): Articulated brass swing-arm lamp (right) illuminating
#    crimson-velvet horologist tray with open gold & silver pocket watches (left).
# ---------------------------------------------------------------------------
OV_CLOCKWORK: list[str] = [
    "................",  # y=00
    "...M.....m......",  # y=01 wrought-iron suspension chains under eave
    "...FB..YF.O.O...",  # y=02 big brass cog teeth + meshing copper gear top teeth
    "..BFBBBF.OOOOO..",  # y=03 upper brass gear ring + copper gear rim
    ".FBYiiYBF.OFO...",  # y=04 spoked hollow + copper gear brass axle pin
    "..BYTSYB.OOOOO..",  # y=05 steel hub + interlocking brass/copper gear teeth
    ".FBYiiYBF.CoC...",  # y=06 lower brass gear spokes + copper bottom teeth
    "..BYBBYB........",  # y=07 big brass gear bottom rim
    "...Y..Y.........",  # y=08 bottom gear teeth (aligned within eave y=0..8)
    "................",  # y=09 dark-wall separation gap
    "..........BFB...",  # y=10 articulated brass lamp bell shade crown
    ".........BFXFY..",  # y=11 glowing incandescent bulb inside brass shade + neck
    "...FB........BO.",  # y=12 open gold pocket-watch lid + upper brass swing arm
    "..wFXBw.SB....B.",  # y=13 gold watch dial + silver pocket watch + elbow joint
    ".wBXpYBSXpYw.YB.",  # y=14 two pocket watches + gold chain on velvet tray + lower arm
    ".wrrBYRrrYrw.BY.",  # y=15 crimson velvet brass-cornered tray + weighted lamp base
    ".ywwwwwwwwwy.yY.",  # y=16 mahogany tray base + brass lamp plinth on counter
    "..kkkkkkkkk..kk.",  # y=17 1px contact shadow on mahogany counter
    "................",  # y=18 (mahogany & brass counter lip uncovered)
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    "................",  # y=23
    "................",  # y=24
    "................",  # y=25
    "................",  # y=26
    "................",  # y=27
    "................",  # y=28
    "................",  # y=29
    "................",  # y=30
    "................",  # y=31
]


# ---------------------------------------------------------------------------
# 8. sp-stall2-ov-newsboy.png (16x32)
#    Eave (y=1..6): Embossed tin headline plaque with brass corner rivets.
#    Counter (y=11..17): Two stepped 3/4 bundles of folded Victorian gazette
#    newspapers w/ masthead & twine (left/center) + domed brass bell (right).
# ---------------------------------------------------------------------------
OV_NEWSBOY: list[str] = [
    "................",  # y=00
    "...M........m...",  # y=01 wrought-iron plaque hooks
    "..FTTTTTTTTTTB..",  # y=02 embossed tin plaque top frame + brass corner rivets
    "..TiXXpFFpXXiM..",  # y=03 bold embossed masthead banner + gold crown emblem
    "..Tiiiiiiiiiim..",  # y=04 dark lithographed rule separator
    "..TiSSSu.SSSiM..",  # y=05 embossed sub-headline columns
    "..BmmmmmmmmmmY..",  # y=06 shaded tin bottom bezel + lower brass corner rivets
    "................",  # y=07
    "................",  # y=08
    "................",  # y=09
    "................",  # y=10
    "..pXHXp.........",  # y=11 tall left broadsheet stack top fold + twine strap
    ".pXiHiXp....F...",  # y=12 bold dark ink masthead + brass bell striker pin
    ".pmmHmmppN.FBY..",  # y=13 newsprint columns + stepped 2nd stack + bell dome top
    ".NNNhNNpiNBXFBo.",  # y=14 alternating layered broadsheet striations + gleaming bell
    ".dddcddNNNiyBYi.",  # y=15 folded sheet edges + tied twine + flared bell rim
    ".NNNcNNddn.iMi..",  # y=16 bottom paper layers + dark cast-iron bell base
    "..kkkkkkk..kkk..",  # y=17 1px contact shadow on mahogany counter
    "................",  # y=18 (counter lip uncovered)
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    "................",  # y=23
    "................",  # y=24
    "................",  # y=25
    "................",  # y=26
    "................",  # y=27
    "................",  # y=28
    "................",  # y=29
    "................",  # y=30
    "................",  # y=31
]


# ---------------------------------------------------------------------------
# 9. sp-stall2-ov-elixir.png (16x32)
#    Eave (y=1..6): Brass-framed apothecary alembic & glowing vial sign plaque.
#    Counter (y=10..17): Glowing teal & amber glass apothecary vials with cork
#    stoppers arranged in a brass-bound dark mahogany wooden rack.
# ---------------------------------------------------------------------------
OV_ELIXIR: list[str] = [
    "................",  # y=00
    "....M......m....",  # y=01 wrought-iron sign chains
    "...FBBBBBBBBY...",  # y=02 burnished brass apothecary sign top frame
    "...BwiXQiOAiw...",  # y=03 glowing teal flask & amber vial necks on dark wood
    "...BwQGQiiOow...",  # y=04 luminous teal & amber alchemical flasks emblem
    "...Bwittiiocw...",  # y=05 flask bases in dark carved recess
    "...Yyyyyyyyyy...",  # y=06 shaded antique brass sign lower frame
    "................",  # y=07
    "................",  # y=08
    "................",  # y=09
    "..Hh.Hh..Hh.Hh..",  # y=10 four cedar cork stoppers topping apothecary vials
    "..ZL.ZA..ZL.ZA..",  # y=11 flared crystal glass vial necks
    ".BXQwXOwBXQwXOY.",  # y=12 brass-bound wooden rack top + glowing teal & amber vials
    ".BGtwAowBGtwAoY.",  # y=13 radiant aqua-teal & golden-amber elixir columns
    ".FBBBBBBBBBBBBY.",  # y=14 continuous brass retaining strap across wooden rack
    ".BGtwOowBGtwOoY.",  # y=15 lower vial bellies glowing through brass-bound slots
    ".ywwwwBBwwwwwwy.",  # y=16 mahogany apothecary rack base with brass corner clasps
    "..kkkkkkkkkkkk..",  # y=17 1px contact shadow on mahogany counter
    "................",  # y=18 (counter lip uncovered)
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    "................",  # y=23
    "................",  # y=24
    "................",  # y=25
    "................",  # y=26
    "................",  # y=27
    "................",  # y=28
    "................",  # y=29
    "................",  # y=30
    "................",  # y=31
]


# ---------------------------------------------------------------------------
# 10. sp-stall2-ov-tea.png (16x32)
#     Eave (y=1..6): Brass-rimmed verdigris enamel Victorian tea-house plaque.
#     Counter (y=9..17): Gleaming copper steam samovar urn (x=1..5), fine white-and-blue
#     porcelain teacup set (x=6..9), glass pastry dome over golden scones (x=10..14).
# ---------------------------------------------------------------------------
OV_TEA: list[str] = [
    "................",  # y=00
    "....M......m....",  # y=01 wrought-iron hangers
    "...FBBBBBBBBY...",  # y=02 brass-rimmed tea sign top frame
    "...BvvXuvvvvY...",  # y=03 rising steam wisp on verdigris enamel plaque
    "...BvBFBBFvvY...",  # y=04 embossed golden Victorian teapot handle, lid & spout
    "...BvvBOovvvY...",  # y=05 golden teapot belly on deep verdigris background
    "...Yyyyyyyyyy...",  # y=06 shaded brass bottom frame
    "................",  # y=07
    "................",  # y=08
    ".X.F.u..........",  # y=09 samovar steam puffs + brass chimney crown
    "..AOo...........",  # y=10 stepped copper samovar lid
    ".BXOOo......X...",  # y=11 brass handle + gleaming copper shoulder + crystal dome knob
    ".FBOOC.....ZLZ..",  # y=12 brass loop handle + hammered copper urn + glass cloche arc
    "..COoC....ZORZL.",  # y=13 tapered copper boiler + berry-topped pastry under glass dome
    "..CYoF.XOX.ZOPAg",  # y=14 — keep x=15 transparent below!
    "..yBBo.ubu.ZHOog",  # y=15 — keep x=15 transparent below!
    "..FBBY.uuu.oBBBY",  # y=16 — keep x=15 transparent below!
    "..kkkk.kkk.kkkk.",  # y=17 1px contact shadow on mahogany counter
    "................",  # y=18 (counter lip uncovered)
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    "................",  # y=23
    "................",  # y=24
    "................",  # y=25
    "................",  # y=26
    "................",  # y=27
    "................",  # y=28
    "................",  # y=29
    "................",  # y=30
    "................",  # y=31
]
# Clean 1px gap at x=5/6 and x=9/10 while keeping x=15 strictly '.' transparent:
OV_TEA[11] = ".BXOO.......X..."
OV_TEA[12] = ".FBOOB.....ZLZ.."
OV_TEA[13] = "..COo.....ZORZL."
OV_TEA[14] = "..CYoF.XOXZOPAg."
OV_TEA[15] = "..yBBo.ubu.ZOog."
OV_TEA[16] = ".FBBY..uuu.oBBY."
OV_TEA[17] = "..kkk..kkk.kkkk."


# ---------------------------------------------------------------------------
# 11. sp-stall2-seat-iron.png (32x32)
#     Lower courtyard snap: Ornate wrought-iron & mahogany street bench (x=2..20)
#     + small brass-trimmed round side table (x=21..29, y=14..18) topped with a
#     compact glowing Victorian gas lantern (x=23..27, y=6..14) + two-tone
#     grounded contact shadow (asphalt[0] + ink[0], zero #000000).
# ---------------------------------------------------------------------------
SEAT_IRON_32: list[str] = [
    "................................",  # y=00
    "................................",  # y=01
    "................................",  # y=02
    "................................",  # y=03
    "................................",  # y=04
    "................................",  # y=05
    ".........................F......",  # y=06 brass vent finial of Victorian gas lantern
    "........................VBV.....",  # y=07 pitched verdigris-copper lantern cap
    ".......................iBFYi....",  # y=08 crisp lantern hood brim
    "...F......BFB......B....FXF.....",  # y=09 bench brass finials & crest + bright 3px gas mantle
    "...IMMMMMBYFYBMMMMmI....AXO.....",  # y=10 scrolled wrought-iron crest rail + warm mantle glow
    "...IhhhhImhhhMIhhhhI....LFL.....",  # y=11 upper mahogany backrest slat + lower glass cage
    "...IWWWWImWWWMIWWWWI....iBi.....",  # y=12 upper slat bevel + dark iron/brass lantern neck
    "...IiiiiIMiiiMIiiiiI...BYYYB....",  # y=13 open iron gap + brass-trimmed table back rim
    "..SMhhhhImhhhMIhhhhMm.BwwiwwY...",  # y=14 S-scroll armrests + dark mahogany table & lantern foot
    "..MIWWWWImWWWMIWWWWImBFwHoHwFY..",  # y=15 backrest lower slat + warm gaslight pool on mahogany
    "..mIiiiiIMiiiMIiiiiIm.BWwwwWY...",  # y=16 open iron frame + 3/4 round mahogany tabletop
    "..MIHHHHHHHHHHHHHHHIm..BYYYB....",  # y=17 3/4 bench rear mahogany seat slat + front brass table rim
    "..mIwwwIwwwIwwwIwwwIm...ooo.....",  # y=18 slat shadow seam + table bronze under-apron
    "..MSEEEHEEEHEEEHHHHI....mIi.....",  # y=19 sunlit middle mahogany seat slat + iron table column
    "..iIBHHHHHHBHHHHHHBI....mIi.....",  # y=20 front bullnose mahogany slat w/ brass rivets
    "...ImIwwwwImIwwwwImI...BFBY.....",  # y=21 wrought-iron under-seat apron arches + brass collar
    "...MI.i..i.MI.i..i.M....mIi.....",  # y=22 cabriole wrought-iron legs + rear leg hints
    "...MI.I....MI....I.M...Mm.iM....",  # y=23 front & center iron legs + splaying tripod table legs
    "...MImmmmmmmmmmmmmmI...Mi.iI....",  # y=24 wrought-iron stretcher bar + tripod iron legs
    "...MIzizzzzIzizzzzIM..zMi.iIz...",  # y=25 iron legs meeting grounded cobblestone shadow
    "..zMIszzzzzszzzzzzIMzzMis.sIiz..",  # y=26 curled iron bench & table feet on contact shadow
    "..zzzzzzzzzzzzzzzzzzzzzz..zzzz..",  # y=27 grounded contact shadow penumbra
    "...zzzzzzzzzzzzzzzzzz......zz...",  # y=28 soft stepped shadow edge
    "................................",  # y=29
    "................................",  # y=30
    "................................",  # y=31
]


# ===========================================================================
# Verification & 4x Preview Composition (ZERO assert statements; ValueError)
# ===========================================================================


def verify_zero_assert_nodes() -> None:
    """Verify via Python AST that zero Assert nodes exist anywhere in this script."""
    src = Path(__file__).read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(__file__))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            raise ValueError(f"Forbidden assert statement at line {node.lineno}")


def check_seam(im_left: Image.Image, x_left: int, im_right: Image.Image, x_right: int, label: str) -> None:
    a = np.asarray(im_left.convert("RGBA"))[:, x_left, :]
    b = np.asarray(im_right.convert("RGBA"))[:, x_right, :]
    alpha_mismatch = int(((a[:, 3] == 255) != (b[:, 3] == 255)).sum())
    exact_pixel_mismatch = int((a != b).any(axis=1).sum())
    max_rgb_diff = int(np.abs(a[:, :3].astype(int) - b[:, :3].astype(int)).max())
    print(
        f"[SEAM] {label:26s} | rows={a.shape[0]:2d} | alpha_mismatch={alpha_mismatch} "
        f"| pixel_mismatch_rows={exact_pixel_mismatch} | max_rgb_diff={max_rgb_diff}"
    )
    if alpha_mismatch != 0 or exact_pixel_mismatch != 0:
        raise ValueError(f"Seam continuity check failed for {label}")


def check_overlay_rules(name: str, im: Image.Image) -> float:
    arr = np.asarray(im.convert("RGBA"))
    if arr.shape != (32, 16, 4):
        raise ValueError(f"{name}: expected shape (32, 16, 4), got {arr.shape}")
    alpha = arr[:, :, 3]
    total_px = 32 * 16
    opaque_px = int((alpha == 255).sum())
    trans_ratio = (total_px - opaque_px) / total_px
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: overlay pixels must not spill onto x=0 or x=15 seams")
    if int(alpha[0, :].sum()) != 0:
        raise ValueError(f"{name}: y=0 top row must remain transparent")
    if int(alpha[1:9, :].sum()) == 0:
        raise ValueError(f"{name}: missing eave alignment detail in y=0..8")
    if int(alpha[11:18, :].sum()) == 0:
        raise ValueError(f"{name}: missing counter alignment detail in y=11..18")
    if int(alpha[17, :].sum()) == 0:
        raise ValueError(f"{name}: missing 1px counter contact shadow at y=17")
    if int(alpha[18:, :].sum()) != 0:
        raise ValueError(f"{name}: y=18..31 must stay transparent so mahogany lip & brass gauge show")
    return trans_ratio


def check_seat_rules(name: str, im: Image.Image) -> float:
    arr = np.asarray(im.convert("RGBA"))
    if arr.shape != (32, 32, 4):
        raise ValueError(f"{name}: expected shape (32, 32, 4), got {arr.shape}")
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha == 255)
    if len(xs) == 0:
        raise ValueError(f"{name}: empty image")
    if int(xs.min()) < 2 or int(xs.max()) > 29 or int(ys.min()) < 5 or int(ys.max()) > 28:
        raise ValueError(
            f"{name}: bounds x={int(xs.min())}..{int(xs.max())}, y={int(ys.min())}..{int(ys.max())} out of safe margin"
        )
    return (1024 - int((alpha == 255).sum())) / 1024.0


def build_preview_4x(parts: dict[str, Image.Image], pal: LoadedPalette) -> Image.Image:
    """Compose 4x nearest-neighbor preview (184x96 -> 736x384) on dark neutral locked-palette ground."""
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    stage_w, stage_h = 184, 96
    stage = Image.new("RGBA", (stage_w, stage_h), C("kuro", 0))
    px = stage.load()

    for y in range(2, stage_h - 2):
        for x in range(2, stage_w - 2):
            if x % 16 == 0 or y % 16 == 0:
                px[x, y] = C("asphalt", 0)
            elif (x + y) % 9 == 0:
                px[x, y] = C("tarmac", 1)
            else:
                px[x, y] = C("asphalt", 1)

    def fill_checker(ox: int, oy: int, w: int, h: int) -> None:
        for cy in range(h):
            for cx in range(w):
                col = C("asphalt", 2) if ((cx // 2) + (cy // 2)) % 2 == 0 else C("asphalt", 1)
                px[ox + cx, oy + cy] = col

    def paste_4x3_stall(ox: int, oy: int, ov_col1: str, ov_col2: str) -> None:
        roofs = [
            parts["sp-stall2-roof-l.png"],
            parts["sp-stall2-roof-m.png"],
            parts["sp-stall2-roof-m.png"],
            parts["sp-stall2-roof-r.png"],
        ]
        bays = [
            parts["sp-stall2-bay-l.png"],
            parts["sp-stall2-bay-m.png"],
            parts["sp-stall2-bay-m.png"],
            parts["sp-stall2-bay-r.png"],
        ]
        for idx, rim in enumerate(roofs):
            stage.alpha_composite(rim, (ox + idx * 16, oy))
        for idx, bim in enumerate(bays):
            stage.alpha_composite(bim, (ox + idx * 16, oy + 16))
        stage.alpha_composite(parts[ov_col1], (ox + 1 * 16, oy + 16))
        stage.alpha_composite(parts[ov_col2], (ox + 2 * 16, oy + 16))

    # Top row: Two 4x3 assembled stalls showing all 4 overlays live + 32x32 seat-iron on dark ground
    paste_4x3_stall(4, 4, "sp-stall2-ov-clockwork.png", "sp-stall2-ov-newsboy.png")
    paste_4x3_stall(76, 4, "sp-stall2-ov-elixir.png", "sp-stall2-ov-tea.png")
    stage.alpha_composite(parts["sp-stall2-seat-iron.png"], (148, 12))

    # Bottom row (y=58..89): 4 raw overlays on subtle dark checker + raw roof trio + raw 32x32 seat-iron
    raw_overlays = [
        "sp-stall2-ov-clockwork.png",
        "sp-stall2-ov-newsboy.png",
        "sp-stall2-ov-elixir.png",
        "sp-stall2-ov-tea.png",
    ]
    rx = 4
    ry = 58
    for ov_name in raw_overlays:
        fill_checker(rx, ry, 16, 32)
        stage.alpha_composite(parts[ov_name], (rx, ry))
        rx += 20

    fill_checker(88, ry, 48, 16)
    stage.alpha_composite(parts["sp-stall2-roof-l.png"], (88, ry))
    stage.alpha_composite(parts["sp-stall2-roof-m.png"], (104, ry))
    stage.alpha_composite(parts["sp-stall2-roof-r.png"], (120, ry))

    fill_checker(148, ry, 32, 32)
    stage.alpha_composite(parts["sp-stall2-seat-iron.png"], (148, ry))

    return stage.resize((stage_w * 4, stage_h * 4), resample=Image.Resampling.NEAREST)


def main() -> None:
    verify_zero_assert_nodes()
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    tokens = build_color_tokens(pal)

    parts: dict[str, Image.Image] = {
        "sp-stall2-roof-l.png": build_roof_l(pal),
        "sp-stall2-roof-m.png": build_roof_m(pal),
        "sp-stall2-roof-r.png": build_roof_r(pal),
        "sp-stall2-bay-l.png": build_bay_l(pal),
        "sp-stall2-bay-m.png": build_bay_m(pal),
        "sp-stall2-bay-r.png": build_bay_r(pal),
        "sp-stall2-ov-clockwork.png": render_grid(OV_CLOCKWORK, tokens, 16, 32, "ov-clockwork"),
        "sp-stall2-ov-newsboy.png": render_grid(OV_NEWSBOY, tokens, 16, 32, "ov-newsboy"),
        "sp-stall2-ov-elixir.png": render_grid(OV_ELIXIR, tokens, 16, 32, "ov-elixir"),
        "sp-stall2-ov-tea.png": render_grid(OV_TEA, tokens, 16, 32, "ov-tea"),
        "sp-stall2-seat-iron.png": render_grid(SEAT_IRON_32, tokens, 32, 32, "seat-iron"),
    }

    if len(parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(parts)}")

    print(f"Loaded locked palette '{pal.name}' ({len(pal.allowed_rgb)} allowed RGB colors)")
    print("=" * 108)

    for fname, im in parts.items():
        out_path = PARTS_DIR / fname
        im.save(out_path)
        rep: PartVerifyReport = verify_part_image(out_path, pal)
        sha12 = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"[PART] {fname:28s} | ok={str(rep.ok):5s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:5.1f}%) | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha12}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"Mechanical gate failed for {fname}: {rep.errors}")

    print("-" * 108)
    check_seam(parts["sp-stall2-roof-l.png"], 15, parts["sp-stall2-roof-m.png"], 0, "roof-l[15] == roof-m[0]")
    check_seam(parts["sp-stall2-roof-m.png"], 15, parts["sp-stall2-roof-m.png"], 0, "roof-m[15] == roof-m[0]")
    check_seam(parts["sp-stall2-roof-m.png"], 15, parts["sp-stall2-roof-r.png"], 0, "roof-m[15] == roof-r[0]")
    check_seam(parts["sp-stall2-bay-l.png"], 15, parts["sp-stall2-bay-m.png"], 0, "bay-l[15]  == bay-m[0]")
    check_seam(parts["sp-stall2-bay-m.png"], 15, parts["sp-stall2-bay-m.png"], 0, "bay-m[15]  == bay-m[0]")
    check_seam(parts["sp-stall2-bay-m.png"], 15, parts["sp-stall2-bay-r.png"], 0, "bay-m[15]  == bay-r[0]")

    print("-" * 108)
    for ov_name in (
        "sp-stall2-ov-clockwork.png",
        "sp-stall2-ov-newsboy.png",
        "sp-stall2-ov-elixir.png",
        "sp-stall2-ov-tea.png",
    ):
        tr = check_overlay_rules(ov_name, parts[ov_name])
        print(f"[OVERLAY] {ov_name:25s} | transparent_ratio={tr * 100:.1f}% (>=45.0% PASS) | eave & counter aligned")

    seat_tr = check_seat_rules("sp-stall2-seat-iron.png", parts["sp-stall2-seat-iron.png"])
    print(f"[SEAT]    sp-stall2-seat-iron.png   | transparent_ratio={seat_tr * 100:.1f}% | 32x32 courtyard margin PASS")

    preview_im = build_preview_4x(parts, pal)
    preview_path = BASE_DIR / "preview_4x.png"
    preview_im.save(preview_path)
    prev_rep = verify_part_image(preview_path, pal)
    print("-" * 108)
    print(
        f"[PREVIEW] preview_4x.png            | ok={prev_rep.ok} | {prev_rep.width}x{prev_rep.height} | "
        f"pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} pure_black={prev_rep.pure_black_pixels}"
    )
    if not prev_rep.ok:
        raise ValueError(f"Preview verification failed: {prev_rep.errors}")
    print("=" * 108)
    print("ALL 11 PARTS + SEAMS + PREVIEW VERIFIED PASS.")


if __name__ == "__main__":
    main()
