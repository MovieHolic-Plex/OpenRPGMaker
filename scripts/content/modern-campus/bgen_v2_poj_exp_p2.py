#!/usr/bin/env python3
"""Pojangmacha-v2 Expansion Pack P2 — 6 Seamless Vertical Wing Parts (West & East).

Carbon Medium (`gemini-4-carbon`, thought_level="medium") Strict 1-Pass procedural
pixel-art generator targeting `harness/building-gen/palettes/fable-city.json`.

Adds 6 `lower` modular vertical wing parts (`32x16`px = `2x1` tiles each) to
`tiledata/modern-campus/pojangmacha-v2/parts/` so builders and AI can extend
`pojangmacha-v2` southward into:
  - `ㄱ`자 L-corner night-market stalls (`6x5`),
  - `ㄷ`자 U-shaped pojangmacha alleys, and
  - Standalone `2x4` vertical side-street stalls!

Parts emitted (`32x16`px each, `pv=0, av=0, pure_black=0`):
  1. `mc-poj2-wing-l-top.png` — West wing north cap (clean y=1 horizontal roof ridge,
     zero-gap tuck under `mc-poj2-bay-l` + `bay-mA`, steaming odeng pot peek, steel post x=29)
  2. `mc-poj2-wing-l-mid.png` — West wing repeatable mid (8px vertical rafter/valance period,
     warm East-facing stainless counter, soju/dish detail, tucked red plastic stool x=26..30)
  3. `mc-poj2-wing-l-end.png` — West wing south cap (horizontal south scalloped valance y=8..11,
     corrugated skirt & steel pole y=11..14, SE blue/green drink crate x=23..28, dark shadow y=14..15)
  4. `mc-poj2-wing-r-top.png` — East wing north cap (NW->SE shaded orange-red tarp x=13..30,
     crisp vertical outer edge x=30, West-facing glowing counter & steel post x=2..9)
  5. `mc-poj2-wing-r-mid.png` — East wing repeatable mid (West-facing glowing counter + tucked
     red plastic stool x=1..5, inner scalloped valance x=10..12, right-shaded 8px-rafter tarp)
  6. `mc-poj2-wing-r-end.png` — East wing south cap (horizontal south scalloped valance y=8..11,
     corrugated skirt & steel pole y=11..14, SW stacked drink crate x=3..8, contact shadow y=14..15)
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

from building_gen.palette import (  # noqa: E402
    TILE_SIZE,
    LoadedPalette,
    load_palette,
    luminance_map,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
PARTS_DIR = ROOT / "tiledata" / "modern-campus" / "pojangmacha-v2" / "parts"
PREVIEW_PATH = ROOT / ".cache" / "pojangmacha-v2-exp" / "p2_preview_4x.png"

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


def hhash(x: int, y: int, period: int = 16, salt: int = 0) -> int:
    """Deterministic periodic integer hash in 0..255."""
    xm = x % period
    v = (xm * 37 + y * 59 + salt * 97 + (xm * y) * 13) ^ (xm * 17 + y * 23)
    return (v ^ (v >> 4)) & 255


# ==============================================================================
# WEST VERTICAL WING BASE HELPERS (`wing-l-*`, 32x16, NW SUNLIT CANOPY + EAST COUNTER)
# - 8px vertical rafter/valance period phased via `ym = (y + 4) % 8`:
#   * Rafter grooves & valance scallop notches fall cleanly inside tiles at y=4, 12 (`ym == 0`).
#   * Bottom row y=15 (`ym == 3`) and top row y=0 (`ym == 4`) are twin mid-panel rows,
#     producing 0.00 RGB difference across ALL vertical joins (`top->mid`, `mid->mid`,
#     `mid->end`, and `top->end`!).
# ==============================================================================


def _paint_west_wing_row(cv: Canvas, y: int) -> None:
    """Paint one canonical 8px-periodic row (x=1..29) of the West vertical wing."""
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    cw = R["coolwhite"]
    ch = R["cha"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    fl = R["floorwood"]
    asp = R["asphalt"]

    ym = (y + 4) % 8  # ym==0 at y=4, 12 (horizontal steel rafter rib & valance notch)
    is_rafter = ym == 0
    is_south_hl = ym == 1
    is_north_pocket = ym == 7
    is_belly = ym in (2, 3, 4, 5)
    is_center_twin = ym in (3, 4)  # y=15 (ym=3) and y=0 (ym=4) share identical tones!

    # 1) West Outer Vertical Tarp Edge & Steel Frame Hem (x=1..4) — ZERO diagonal slant!
    if is_rafter:
        cv.p(1, y, st[2])
        cv.p(2, y, cw[5])
        cv.p(3, y, st[4])
        cv.p(4, y, st[5])
    else:
        cv.p(1, y, rd[0])
        cv.p(2, y, yl[4] if is_belly else og[5])
        cv.p(3, y, og[5] if is_belly else og[4])
        cv.p(4, y, og[3] if is_center_twin else og[2])

    # 2) Bright NW-Sunlit Orange Tarpaulin Canopy (x=5..18, pitching down toward East eaves)
    for x in range(5, 19):
        if is_rafter:
            if x <= 10:
                tone = og[2]
            elif x <= 16:
                tone = rd[2]
            elif x == 17:
                tone = st[5]  # galvanized grommet tie on inner eaves bar
            else:
                tone = rd[1]
        else:
            if x in (6, 7):
                # High sunlit ridge crest
                tone = yl[4] if is_center_twin else (og[5] if not is_north_pocket else og[4])
            elif x in (5, 8, 9):
                tone = og[5] if (is_belly or is_south_hl) else og[4]
            elif x == 10:
                tone = og[4] if not is_north_pocket else og[3]
            elif x == 11:
                # Subtle longitudinal heat-weld tarp seam
                tone = og[3] if is_south_hl else og[2]
            elif x in (12, 13):
                tone = og[5] if is_south_hl else (og[4] if is_belly else og[3])
            elif x in (14, 15):
                tone = og[4] if is_south_hl else (og[3] if is_belly else rd[4])
            elif x in (16, 17):
                tone = og[3] if is_south_hl else (rd[4] if is_center_twin else rd[3])
            else:  # x == 18: inner vertical eaves pipe line
                tone = og[2] if is_belly else rd[2]
        cv.p(x, y, tone)

    # 3) Vertical Scalloped East-Facing Tarp Valance Drip-Edge (x=19..21)
    if is_rafter:
        # Scallop notch at y=4, 12
        cv.p(19, y, rd[1])
        cv.p(20, y, rd[0])
        cv.p(21, y, ch[1])
    elif ym in (1, 7):
        # Rounded flap shoulders curving inward by 1px
        cv.p(19, y, og[3])
        cv.p(20, y, rd[2])
        cv.p(21, y, ch[1])
    else:
        # Scallop flap belly catching warm counter glow
        cv.p(19, y, og[5] if is_center_twin else og[4])
        cv.p(20, y, og[4] if is_center_twin else rd[4])
        cv.p(21, y, rd[1])

    # 4) Inward East-Facing Glowing Food Counter + Stainless Deck + Cedar Ledge (x=22..29)
    cv.p(22, y, ch[3] if is_center_twin else (ch[4] if is_belly else ch[2]))
    cv.p(23, y, wd[3])
    cv.p(24, y, cr[4] if is_belly else st[5])
    cv.p(25, y, st[5] if is_center_twin else st[4])
    cv.p(26, y, cr[5] if is_belly else cw[5])
    cv.p(27, y, wd[3] if is_rafter else cd[6])
    cv.p(28, y, rd[1] if is_rafter else (rd[2] if is_center_twin else fl[3]))
    cv.p(29, y, asp[0])


def _paint_tucked_red_stool_east(cv: Canvas, sx0: int, sy0: int) -> None:
    """Paint 5x8 tucked red Korean plastic stool on East counter side (x=26..30, y=5..12)."""
    rd = R["red"]
    og = R["orange"]
    asp = R["asphalt"]

    # Top molded square seat (y=5..8, x=26..30)
    cv.hline(sx0 + 1, sx0 + 3, sy0, rd[1])
    cv.p(sx0, sy0 + 1, rd[3])
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 1, rd[5])
    cv.p(sx0 + 4, sy0 + 1, rd[1])

    cv.p(sx0, sy0 + 2, rd[4])
    cv.p(sx0 + 1, sy0 + 2, rd[5])
    cv.p(sx0 + 2, sy0 + 2, rd[1])  # central finger-carry slot hole
    cv.p(sx0 + 3, sy0 + 2, rd[4])
    cv.p(sx0 + 4, sy0 + 2, rd[1])

    cv.p(sx0, sy0 + 3, rd[3])
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 3, og[4])
    cv.p(sx0 + 4, sy0 + 3, rd[2])

    # 4 splayed molded red plastic legs + under-arch shadow (y=9..12)
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 4, rd[1])
    for ly in range(sy0 + 4, sy0 + 7):
        cv.p(sx0, ly, rd[3])
        cv.p(sx0 + 1, ly, rd[2])
        if ly > sy0 + 4:
            cv.p(sx0 + 2, ly, asp[0])
        cv.p(sx0 + 3, ly, rd[2])
        cv.p(sx0 + 4, ly, rd[0])
    # Contact feet shadow at y=12
    cv.p(sx0, sy0 + 7, asp[0])
    cv.p(sx0 + 1, sy0 + 7, rd[1])
    cv.p(sx0 + 2, sy0 + 7, asp[0])
    cv.p(sx0 + 3, sy0 + 7, rd[0])
    cv.p(sx0 + 4, sy0 + 7, asp[0])


def _paint_stacked_drink_crate(
    cv: Canvas, cx0: int, cy0: int, *, lit_left: bool = True
) -> None:
    """Paint 6x7 stacked blue & emerald-green beverage bottle crates (y=8..14)."""
    bl = R["blue"]
    nv = R["navy"]
    gn = R["green"]
    og = R["orange"]
    kr = R["kuro"]

    cx1 = cx0 + 5
    # Upper Blue Bottle Crate (cy0..cy0+2 -> y=8..10)
    cv.hline(cx0 + 1, cx1 - 1, cy0, nv[1])
    cv.p(cx0, cy0, bl[3] if lit_left else nv[2])
    cv.p(cx1, cy0, nv[1])

    cv.p(cx0, cy0 + 1, bl[4] if lit_left else bl[3])
    cv.p(cx0 + 1, cy0 + 1, gn[5])  # green soju cap peek
    cv.p(cx0 + 2, cy0 + 1, nv[2])
    cv.p(cx0 + 3, cy0 + 1, gn[4])  # green soju cap peek
    cv.p(cx0 + 4, cy0 + 1, og[4])  # beer bottle cap peek
    cv.p(cx1, cy0 + 1, nv[1])

    cv.p(cx0, cy0 + 2, bl[4] if lit_left else bl[3])
    cv.hline(cx0 + 1, cx1 - 1, cy0 + 2, bl[3])
    cv.hline(cx0 + 2, cx0 + 3, cy0 + 2, nv[1])  # crate handle slot
    cv.p(cx1, cy0 + 2, bl[2] if not lit_left else nv[1])

    # Lower Emerald-Green Stacked Crate (cy0+3..cy0+5 -> y=11..13)
    cv.hline(cx0, cx1, cy0 + 3, gn[1])
    cv.p(cx0, cy0 + 4, gn[4] if lit_left else gn[3])
    cv.hline(cx0 + 1, cx1 - 1, cy0 + 4, gn[3])
    cv.hline(cx0 + 2, cx0 + 3, cy0 + 4, gn[1])  # crate handle slot
    cv.p(cx1, cy0 + 4, gn[1])

    cv.p(cx0, cy0 + 5, gn[3] if lit_left else gn[2])
    cv.hline(cx0 + 1, cx1 - 1, cy0 + 5, gn[2])
    cv.p(cx1, cy0 + 5, gn[1])

    # Grounded crate feet & deep contact shadow (cy0+6 -> y=14)
    cv.p(cx0, cy0 + 6, gn[1])
    cv.hline(cx0 + 1, cx1 - 1, cy0 + 6, nv[0])
    cv.p(cx1, cy0 + 6, kr[0])


def build_wing_l_top() -> Canvas:
    """1. mc-poj2-wing-l-top.png (32x16, lower):
    Top/north cap of a West vertical wing (y=0..15):
    - y=0 dark junction trim (x=3..29) bridges seamlessly under `mc-poj2-bay-l` + `bay-mA`
      with ZERO pinhole gaps while forming a crisp 2px rounded NW corner bevel standalone.
    - Clean horizontal north roof edge at y=1 (matching `mc-poj2-roof-l`'s top border).
    - Bright NW-sunlit orange tarpaulin canopy (x=1..19), scalloped vertical inner valance (x=19..21),
      warm glowing counter interior & steaming odeng pot peek (x=22..28), steel frame post at x=29.
    """
    cv = Canvas(32, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    cw = R["coolwhite"]
    ch = R["cha"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    asp = R["asphalt"]

    # Fill y=2..15 from canonical 8px periodic builder so y=15 matches wing-l-mid[y=0] 100%!
    for y in range(2, 16):
        _paint_west_wing_row(cv, y)

    # y=0: Zero-gap dark junction bridge under bay-l (x=3..15) + bay-mA (x=16..29)
    cv.hline(3, 20, 0, asp[0])
    cv.p(21, 0, ch[1])
    cv.hline(22, 28, 0, ch[1])
    cv.p(29, 0, st[1])

    # y=1: Clean horizontal north roof edge (matching mc-poj2-roof-l y=1!) + north partition bar
    cv.p(2, 1, st[2])
    cv.p(3, 1, st[3])
    cv.hline(4, 20, 1, rd[0])
    cv.p(21, 1, st[2])
    cv.hline(22, 28, 1, st[3])
    cv.p(29, 1, st[4])

    # y=2: Galvanized NW corner steel knuckle (x=1..4) + sunlit north tarp ridge highlight (x=5..18)
    cv.p(1, 2, rd[0])
    cv.p(2, 2, cw[5])
    cv.p(3, 2, st[4])
    cv.p(4, 2, st[5])
    for x in range(5, 18):
        cv.p(x, 2, yl[4] if x in (6, 7, 8) else (og[5] if x <= 13 else og[4]))
    cv.p(18, 2, og[3])

    # y=2..5 (x=22..28): 3/4 South-Facing North Tarp/Wood End-Partition above Counter Deck!
    cv.hline(22, 28, 2, og[2])
    cv.hline(22, 27, 3, ch[3])
    cv.hline(23, 26, 3, ch[4])
    cv.p(28, 3, rd[2])
    cv.hline(22, 27, 4, ch[4])
    cv.hline(23, 25, 4, yl[4])  # warm under-hood tungsten reflection on north partition
    cv.p(28, 4, rd[1])
    cv.p(22, 5, wh[5])  # rising steam curl above broth vat
    cv.hline(23, 26, 5, wd[3])  # north wooden counter backboard lip
    cv.p(27, 5, cd[5])
    cv.p(28, 5, fl_c := R["floorwood"][3])

    # Warm glowing interior spill beside steaming odeng vat (x=22, y=6..10)
    cv.p(22, 6, ch[5])
    cv.p(22, 7, og[5])
    cv.p(22, 8, yl[5])
    cv.p(22, 9, ch[5])

    # Recessed Steaming Odeng Broth Pot Peek on Stainless Counter (x=23..26, y=6..12)
    cv.hline(23, 26, 6, st[2])
    cv.hline(23, 26, 12, st[2])
    cv.vline(23, 6, 12, st[2])
    cv.vline(26, 6, 12, st[3])
    cv.rect(24, 7, 25, 11, yl[2])
    cv.hline(24, 25, 9, st[4])  # broth vat divider bar
    cv.p(24, 7, cr[5])
    cv.p(25, 8, yl[4])
    cv.p(24, 8, cd[6])  # wooden skewer tip
    cv.p(24, 10, cd[5])
    cv.p(25, 10, cr[5])
    cv.p(25, 11, yl[4])

    # Vertical Galvanized Steel Corner/Support Frame Post at x=29 (y=1..14; y=15 stays asp[0] for seam!)
    for y in range(2, 15):
        cv.p(29, y, cw[5] if y in (3, 4, 9, 10) else (st[4] if y < 12 else st[3]))
    cv.p(28, 2, st[3])  # upper steel tie-bracket
    cv.p(28, 11, st[2])  # lower counter frame bracket

    return cv


def build_wing_l_mid() -> Canvas:
    """2. mc-poj2-wing-l-mid.png (32x16, lower):
    Seamlessly repeatable middle segment of a West vertical wing (y=0..15):
    - Exact 8px vertical rafter/valance period (y=15 matches y=0 with 0.00 RGB diff!).
    - Orange tarp roof (x=1..19), scalloped inner valance (x=19..21), warm-lit East-facing
      stainless food counter (x=22..28) with warm bulb spill, green soju bottle & odeng/tteokbokki
      dish detail, plus tucked red plastic stool (x=26..30, y=5..12).
    """
    cv = Canvas(32, 16, CLEAR)
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cr = R["cream"]
    gn = R["green"]
    gl = R["glass"]
    st = R["steel"]
    ch = R["cha"]

    for y in range(16):
        _paint_west_wing_row(cv, y)

    # Warm bulb glow spill along inner counter recess (x=22..23, y=6..10)
    cv.p(22, 6, ch[5])
    cv.p(22, 7, og[5])
    cv.p(22, 8, yl[5])
    cv.p(23, 8, yl[4])
    cv.p(22, 9, og[5])
    cv.p(22, 10, ch[5])

    # Miniature Upright Green Soju Bottle & Glass Cup on Counter (x=24..25, y=2..5)
    cv.p(24, 2, gn[5])
    cv.p(24, 3, gn[4])
    cv.p(24, 4, cr[5])  # white bottle label
    cv.p(25, 4, gn[3])
    cv.p(24, 5, gn[2])
    cv.p(25, 6, gl[5])  # clear soju shot glass

    # Miniature Simmering Tteokbokki / Odeng Serving Tray (x=23..25, y=10..13)
    cv.hline(23, 25, 10, st[2])
    cv.p(23, 11, st[2])
    cv.p(24, 11, og[5])
    cv.p(25, 11, cr[5])
    cv.p(23, 12, st[2])
    cv.p(24, 12, rd[4])
    cv.p(25, 12, gn[4])
    cv.hline(23, 25, 13, wh[5])

    # Tucked Red Plastic Stool (x=26..30, y=5..12 — clear of y=0 and y=15 seams!)
    _paint_tucked_red_stool_east(cv, sx0=26, sy0=5)

    return cv


def build_wing_l_end() -> Canvas:
    """3. mc-poj2-wing-l-end.png (32x16, lower):
    Crisp South end cap of a West vertical wing:
    - Seamless north join at y=0 (0.00 diff from wing-l-top / wing-l-mid y=15).
    - Orange tarp roof (y=0..7) finishing in a strictly horizontal south scalloped valance
      (y=8..11, matching `mc-poj2-roof-l`!)
    - Visible south corrugated skirt & steel corner pole (y=11..14, x=1..28)
    - Small blue/green drink crate at SE corner (x=23..28, y=8..14)
    - Dark grounded contact shadow (y=14..15, `kuro[0]`/`navy[0]`/`asphalt[0]`).
    """
    cv = Canvas(32, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    cw = R["coolwhite"]
    ch = R["cha"]
    fl = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    nv = R["navy"]
    asp = R["asphalt"]

    # 1) y=0..6: Seamless continuation of West tarp roof + valance + counter from wing-l-mid/top
    for y in range(7):
        _paint_west_wing_row(cv, y)

    # South counter end-cap trim at y=6..7 (x=22..29) before SE drink crate
    cv.hline(23, 27, 6, st[3])
    cv.p(28, 6, wd[2])
    cv.hline(22, 27, 7, cd[4])
    cv.p(28, 7, rd[1])
    cv.p(29, 7, asp[0])

    # 2) y=7: South Galvanized Steel Eaves Bar & Corner T-Joint Clamps (x=1..21, matches roof-l y=11)
    cv.p(1, 7, st[2])
    cv.p(2, 7, cw[5])
    cv.p(3, 7, st[4])
    cv.p(4, 7, st[5])
    for x in range(5, 19):
        xm = (x + 4) % 8
        if xm == 2:
            cv.p(x, 7, st[5])
        elif xm == 0:
            cv.p(x, 7, rd[1])
        else:
            cv.p(x, 7, og[2] if x <= 13 else rd[2])
    cv.p(19, 7, st[4])
    cv.p(20, 7, st[3])
    cv.p(21, 7, st[2])

    # 3) y=8..11: Strictly Horizontal South Scalloped Valance (x=1..21, matching mc-poj2-roof-l!)
    # Left corner end-flap (x=1..3) + corner notch (x=4)
    cv.vline(1, 8, 10, rd[0])
    cv.p(2, 8, og[5])
    cv.p(2, 9, og[4])
    cv.p(2, 10, rd[2])
    cv.p(3, 8, og[4])
    cv.p(3, 9, og[3])
    cv.p(3, 10, rd[3])
    cv.p(4, 8, rd[1])
    cv.p(4, 9, rd[1])
    cv.p(4, 10, rd[0])
    cv.p(2, 11, ch[1])
    cv.p(3, 11, rd[1])
    cv.p(4, 11, ch[1])

    # Scalloped horizontal valance across x=5..21 (8px period, notch at x=12, corner notch at x=20)
    for x in range(5, 20):
        xm = (x + 4) % 8
        if xm == 0:  # x == 12 notch
            cv.p(x, 8, rd[1])
            cv.p(x, 9, rd[1])
            cv.p(x, 10, rd[0])
            cv.p(x, 11, ch[1])
        else:
            c8 = og[4] if xm in (2, 3, 4, 5) else og[3]
            c9 = rd[4] if x >= 13 else og[3]
            c10 = rd[2] if x >= 13 else rd[3]
            cv.p(x, 8, c8)
            cv.p(x, 9, c9)
            if xm in (1, 7):
                cv.p(x, 10, rd[1])
                cv.p(x, 11, ch[1])
            else:
                cv.p(x, 10, c10)
                cv.p(x, 11, rd[1])
    # SE valance corner hem (x=20..21)
    cv.p(20, 8, rd[2])
    cv.p(20, 9, rd[1])
    cv.p(20, 10, rd[0])
    cv.p(20, 11, ch[1])
    cv.vline(21, 8, 10, rd[0])
    cv.p(21, 11, ch[1])

    # 4) y=11..14: Visible South Corrugated Skirt & Galvanized Steel Corner Poles (x=1..22)
    cv.vline(1, 11, 13, asp[1])
    cv.vline(2, 11, 13, rd[0])
    cv.vline(3, 11, 13, og[2])
    # Exposed SW vertical steel corner pole (x=4..5, y=11..14)
    cv.vline(4, 11, 13, cw[5])
    cv.vline(5, 11, 13, st[3])
    cv.p(4, 14, st[4])
    cv.p(5, 14, st[2])

    # Corrugated warm cedar/orange south skirt (x=6..19, y=12..13) + bottom steel chassis rail (y=14)
    for x in range(6, 20):
        xm4 = (x - 6) % 4
        if xm4 == 0:
            c12, c13 = rd[1], wd[1]
        elif xm4 == 1:
            c12, c13 = og[3], fl[3]
        elif xm4 == 2:
            c12, c13 = fl[3], og[2]
        else:
            c12, c13 = og[2], rd[2]
        cv.p(x, 12, c12)
        cv.p(x, 13, c13)
        cv.p(x, 14, st[3] if xm4 in (1, 2) else st[2])

    # SE vertical steel inner corner pole (x=20..22, y=11..14)
    cv.vline(20, 11, 13, st[4])
    cv.vline(21, 11, 13, st[2])
    cv.vline(22, 8, 13, rd[0])
    cv.p(20, 14, st[3])
    cv.p(21, 14, st[2])
    cv.p(22, 14, kr[0])

    # 5) SE Corner Stacked Blue/Green Drink Crate (x=23..28, y=8..14)
    _paint_stacked_drink_crate(cv, cx0=23, cy0=8, lit_left=True)
    cv.vline(29, 8, 14, asp[0])

    # 6) Dark Grounded Contact Shadow (y=14..15, kuro[0] / navy[0] / asphalt[0])
    cv.p(2, 14, kr[0])
    cv.p(3, 14, nv[0])
    cv.p(2, 15, asp[0])
    for x in range(3, 29):
        cv.p(x, 15, kr[0] if (x % 3 != 0) else nv[0])
    cv.p(29, 15, asp[0])

    return cv


# ==============================================================================
# EAST VERTICAL WING BASE HELPERS (`wing-r-*`, 32x16, PROPER NW->SE SHADING!)
# - NOT a naive horizontal mirror!
#   * Inward West-facing counter (`x=2..9`) faces the NW light & warm interior glow.
#   * Right/East orange tarp canopy (`x=13..30`) gets authentic NW->SE warm-red
#     slope shading (`orange[3..4]` -> `red[4]` -> `red[3]` -> `red[2]`, crisp `red[0]`
#     vertical outer edge at `x=30`), matching `mc-poj2-roof-r`!
# ==============================================================================


def _paint_east_wing_row(cv: Canvas, y: int) -> None:
    """Paint one canonical 8px-periodic row (x=2..30) of the East vertical wing (NW-lit)."""
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    ch = R["cha"]
    cr = R["cream"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    fl = R["floorwood"]
    asp = R["asphalt"]

    ym = (y + 4) % 8  # ym==0 at y=4, 12 (horizontal steel rafter rib & valance notch)
    is_rafter = ym == 0
    is_south_hl = ym == 1
    is_north_pocket = ym == 7
    is_belly = ym in (2, 3, 4, 5)
    is_center_twin = ym in (3, 4)  # y=15 (ym=3) and y=0 (ym=4) match with 0.00 RGB diff!

    # 1) Inward West-Facing Warm-Lit Food Counter + Cedar Ledge + Stainless Deck (x=2..9)
    cv.p(2, y, asp[0])
    cv.p(3, y, rd[1] if is_rafter else (og[3] if is_center_twin else fl[4]))  # NW-lit wooden apron
    cv.p(4, y, wd[3] if is_rafter else cd[6])  # NW-lit varnished cedar drinking ledge
    cv.p(5, y, cw[5] if is_belly else cr[5])  # bright NW-lit outer stainless counter lip
    cv.p(6, y, cr[5] if is_center_twin else cr[4])
    cv.p(7, y, st[5] if is_belly else st[4])
    cv.p(8, y, wd[3])
    cv.p(9, y, ch[3] if is_center_twin else (ch[4] if is_belly else ch[2]))

    # 2) Scalloped Inner West-Facing Tarp Valance (x=10..12, catching NW light + counter glow)
    if is_rafter:
        cv.p(10, y, ch[1])
        cv.p(11, y, rd[0])
        cv.p(12, y, rd[1])
    elif ym in (1, 7):
        cv.p(10, y, ch[1])
        cv.p(11, y, rd[3])
        cv.p(12, y, og[3])
    else:
        cv.p(10, y, rd[2])
        cv.p(11, y, og[5] if is_center_twin else og[4])
        cv.p(12, y, og[4] if is_center_twin else og[3])

    # 3) Right-Shaded Orange Tarp Canopy (x=13..27, NW->SE shading matching mc-poj2-roof-r!)
    for x in range(13, 28):
        if is_rafter:
            if x == 13:
                tone = rd[1]
            elif x == 14:
                tone = st[4]  # inner eaves steel grommet
            elif x <= 20:
                tone = rd[2]
            else:
                tone = rd[1]
        else:
            if x == 13:
                tone = og[3] if is_belly else rd[2]
            elif x in (14, 15):
                # Upper-west ridge shoulder facing NW sun
                tone = og[4] if (is_belly or is_south_hl) else og[3]
            elif x in (16, 17, 18):
                # Tarp crown (warm orange, noticeably deeper than West wing's yellow[4] highlight)
                tone = og[4] if is_center_twin else (og[4] if is_south_hl else og[3])
            elif x in (19, 20):
                tone = og[3] if (is_belly or is_south_hl) else rd[4]
            elif x == 21:
                # Longitudinal tarp heat-weld seam
                tone = rd[3] if is_south_hl else rd[2]
            elif x in (22, 23, 24):
                tone = rd[4] if (is_center_twin or is_south_hl) else rd[3]
            else:  # x in (25, 26, 27): deep warm-red East slope matching roof-r!
                tone = rd[3] if (is_belly or is_south_hl) else rd[2]
        cv.p(x, y, tone)

    # 4) Right Corner Steel Frame Rib (x=28) + Shaded East End-Flap (x=29) + Crisp Outer Edge (x=30)
    if is_rafter:
        cv.p(28, y, st[4])
        cv.p(29, y, st[3])
        cv.p(30, y, st[1])
    else:
        cv.p(28, y, rd[2] if is_belly else rd[1])
        cv.p(29, y, rd[3] if (is_south_hl or is_center_twin) else rd[2])
        cv.p(30, y, rd[0])  # 100% crisp vertical East outer contour!


def _paint_tucked_red_stool_west(cv: Canvas, sx0: int, sy0: int) -> None:
    """Paint 5x8 NW-lit tucked red plastic stool on West counter side (x=1..5, y=5..12)."""
    rd = R["red"]
    og = R["orange"]
    asp = R["asphalt"]

    # Top molded square seat (y=5..8, x=1..5) — NW top-left edge highlighted!
    cv.hline(sx0 + 1, sx0 + 3, sy0, rd[2])
    cv.p(sx0, sy0 + 1, rd[4])
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 1, rd[5])
    cv.p(sx0 + 4, sy0 + 1, rd[2])

    cv.p(sx0, sy0 + 2, og[4])
    cv.p(sx0 + 1, sy0 + 2, rd[5])
    cv.p(sx0 + 2, sy0 + 2, rd[1])  # central finger-carry slot hole
    cv.p(sx0 + 3, sy0 + 2, rd[4])
    cv.p(sx0 + 4, sy0 + 2, rd[1])

    cv.p(sx0, sy0 + 3, rd[3])
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 3, rd[4])
    cv.p(sx0 + 4, sy0 + 3, rd[1])

    # 4 splayed molded red plastic legs (y=9..12)
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 4, rd[1])
    for ly in range(sy0 + 4, sy0 + 7):
        cv.p(sx0, ly, rd[4])
        cv.p(sx0 + 1, ly, rd[3])
        if ly > sy0 + 4:
            cv.p(sx0 + 2, ly, asp[0])
        cv.p(sx0 + 3, ly, rd[2])
        cv.p(sx0 + 4, ly, rd[0])
    cv.p(sx0, sy0 + 7, asp[0])
    cv.p(sx0 + 1, sy0 + 7, rd[1])
    cv.p(sx0 + 2, sy0 + 7, asp[0])
    cv.p(sx0 + 3, sy0 + 7, rd[0])
    cv.p(sx0 + 4, sy0 + 7, asp[0])


def build_wing_r_top() -> Canvas:
    """4. mc-poj2-wing-r-top.png (32x16, lower):
    Top/north cap of an East vertical wing:
    - Inward West-facing glowing counter & steel frame (x=2..9),
    - Scalloped inner valance (x=10..12),
    - Right-shaded orange tarp canopy (x=13..30, `orange[3..4]`/`red[2..4]` NW->SE shading,
      crisp vertical outer edge at `x=30`).
    """
    cv = Canvas(32, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    cw = R["coolwhite"]
    ch = R["cha"]
    cr = R["cream"]
    wd = R["wood"]
    gn = R["green"]
    wh = R["white"]
    asp = R["asphalt"]

    for y in range(2, 16):
        _paint_east_wing_row(cv, y)

    # y=0: Zero-gap dark junction bridge under bay-mB (x=2..15) + bay-r (x=16..28)
    cv.p(2, 0, st[2])
    cv.hline(3, 9, 0, ch[1])
    cv.p(10, 0, ch[1])
    cv.hline(11, 28, 0, asp[0])

    # y=1: North partition bar (x=2..10) + clean horizontal north roof edge (x=11..29, matches roof-r!)
    cv.p(2, 1, st[5])
    cv.hline(3, 9, 1, st[3])
    cv.p(10, 1, st[2])
    cv.hline(11, 27, 1, rd[0])
    cv.p(28, 1, st[2])
    cv.p(29, 1, st[1])

    # y=2: Shaded NE corner steel knuckle (x=27..30) + NW->SE north tarp ridge highlight (x=13..27)
    for x in range(13, 27):
        cv.p(x, 2, og[5] if x <= 17 else (og[4] if x <= 22 else og[3]))
    cv.p(27, 2, st[4])
    cv.p(28, 2, st[3])
    cv.p(29, 2, st[2])
    cv.p(30, 2, rd[0])

    # y=2..5 (x=3..9): 3/4 South-Facing North Tarp/Wood End-Partition above West-Facing Counter!
    cv.hline(3, 9, 2, og[3])
    cv.p(3, 3, og[2])
    cv.hline(4, 9, 3, ch[3])
    cv.hline(5, 8, 3, ch[4])
    cv.p(3, 4, rd[1])
    cv.hline(4, 9, 4, ch[4])
    cv.hline(6, 8, 4, yl[4])  # warm under-hood tungsten reflection
    cv.p(3, 5, R["floorwood"][3])
    cv.p(4, 5, R["cedar"][5])
    cv.hline(5, 8, 5, wd[3])
    cv.p(9, 5, wh[5])  # steam wisp above tteokbokki pan

    # Warm glowing interior tungsten spill (x=9, y=6..10)
    cv.p(9, 6, ch[5])
    cv.p(9, 7, og[5])
    cv.p(9, 8, yl[5])
    cv.p(9, 9, ch[5])

    # Simmering Red Tteokbokki / Broth Pan on West-Facing Counter (x=5..8, y=6..12)
    cv.hline(5, 8, 6, st[3])
    cv.hline(5, 8, 12, st[2])
    cv.vline(5, 6, 12, st[4])
    cv.vline(8, 6, 12, st[2])
    cv.rect(6, 7, 7, 11, rd[2])
    cv.hline(6, 7, 9, st[4])
    cv.p(6, 7, og[5])
    cv.p(7, 8, cr[5])
    cv.p(6, 8, gn[4])
    cv.p(6, 10, yl[4])
    cv.p(7, 10, cr[5])
    cv.p(7, 11, og[4])

    # NW-Lit Vertical Galvanized Steel Frame Post at x=2 (y=1..14; y=15 stays asp[0] for seam!)
    for y in range(2, 15):
        cv.p(2, y, cw[5] if y in (2, 3, 4, 9, 10) else st[5])
    cv.p(3, 2, st[3])
    cv.p(3, 11, st[3])

    return cv


def build_wing_r_mid() -> Canvas:
    """5. mc-poj2-wing-r-mid.png (32x16, lower):
    Seamlessly repeatable middle segment of an East vertical wing:
    - Inward West-facing glowing food counter + tucked red plastic stool (x=1..9),
    - Inner scalloped valance (x=10..12),
    - Right-shaded orange tarp roof with 8px horizontal rafters (x=13..30).
    """
    cv = Canvas(32, 16, CLEAR)
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    cd = R["cedar"]
    gn = R["green"]
    wh = R["white"]
    ib = R["ibushi"]
    st = R["steel"]
    ch = R["cha"]

    for y in range(16):
        _paint_east_wing_row(cv, y)

    # Warm bulb glow spill along inner counter recess (x=8..9, y=6..10)
    cv.p(9, 6, ch[5])
    cv.p(9, 7, og[5])
    cv.p(9, 8, yl[5])
    cv.p(8, 8, yl[4])
    cv.p(9, 9, og[5])
    cv.p(9, 10, ch[5])

    # Miniature Tempura / Griddle Plate on Counter (x=6..8, y=2..5)
    cv.hline(6, 8, 2, st[3])
    cv.p(6, 3, yl[5])
    cv.p(7, 3, og[5])
    cv.p(8, 3, ib[2])
    cv.p(6, 4, cd[6])
    cv.p(7, 4, yl[4])
    cv.p(8, 4, ib[1])
    cv.hline(6, 8, 5, wh[5])

    # Upright Green Soju Bottles & White Bowl (x=6..7, y=10..13)
    cv.p(7, 10, gn[5])
    cv.p(7, 11, gn[4])
    cv.p(7, 12, cr[5])
    cv.p(6, 12, gn[3])
    cv.p(7, 13, gn[2])
    cv.p(6, 13, wh[6])

    # NW-Lit Tucked Red Plastic Stool (x=1..5, y=5..12 — clear of y=0 and y=15 seams!)
    _paint_tucked_red_stool_west(cv, sx0=1, sy0=5)

    return cv


def build_wing_r_end() -> Canvas:
    """6. mc-poj2-wing-r-end.png (32x16, lower):
    Crisp South end cap of an East vertical wing:
    - South horizontal scalloped valance (y=8..11, shaded NW->SE matching `mc-poj2-roof-r`!),
    - Corrugated skirt & steel pole (y=11..14),
    - Stacked drink crate on SW corner (x=3..8, y=8..14),
    - Grounded contact shadow (y=14..15).
    """
    cv = Canvas(32, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    ch = R["cha"]
    fl = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    nv = R["navy"]
    asp = R["asphalt"]

    # 1) y=0..6: Seamless continuation of East wing from wing-r-mid/top
    for y in range(7):
        _paint_east_wing_row(cv, y)

    # South counter end-cap trim at y=6..7 (x=2..9) above SW drink crate
    cv.p(3, 6, wd[3])
    cv.hline(4, 8, 6, st[4])
    cv.p(2, 7, asp[0])
    cv.p(3, 7, og[2])
    cv.hline(4, 9, 7, cd[5])

    # 2) y=7: South Steel Eaves Bar & Right Corner T-Joint Clamp (x=10..30, matches roof-r y=11)
    cv.p(10, 7, st[3])
    cv.p(11, 7, st[4])
    cv.p(12, 7, st[5])
    for x in range(13, 27):
        xm = (x + 4) % 8
        if xm == 2 and x <= 22:
            cv.p(x, 7, st[4])
        elif xm == 0:
            cv.p(x, 7, rd[1])
        else:
            cv.p(x, 7, rd[2])
    cv.p(27, 7, rd[2])
    cv.p(28, 7, st[4])
    cv.p(29, 7, st[3])
    cv.p(30, 7, st[1])

    # 3) y=8..11: Strictly Horizontal South Scalloped Valance (x=10..30, NW->SE shaded!)
    cv.vline(10, 8, 10, rd[0])
    cv.p(10, 11, ch[1])
    cv.p(11, 8, og[4])
    cv.p(11, 9, og[3])
    cv.p(11, 10, rd[2])
    cv.p(11, 11, ch[1])

    for x in range(12, 28):
        xm = (x + 4) % 8
        shade = 0 if x <= 17 else (1 if x <= 23 else 2)
        if xm == 0:  # notches at x=12, 20
            cv.p(x, 8, rd[1] if shade == 0 else rd[0])
            cv.p(x, 9, rd[1] if shade == 0 else rd[0])
            cv.p(x, 10, rd[0])
            cv.p(x, 11, ch[1])
        else:
            if shade >= 2:
                c8, c9, c10, c11 = rd[3], rd[2], rd[1], rd[0]
            elif shade == 1:
                c8, c9, c10, c11 = og[3], rd[3], rd[2], rd[1]
            else:
                c8 = og[4] if xm in (2, 3, 4, 5) else og[3]
                c9, c10, c11 = rd[4], rd[2], rd[1]
            cv.p(x, 8, c8)
            cv.p(x, 9, c9)
            if xm in (1, 7):
                cv.p(x, 10, rd[1] if shade == 0 else rd[0])
                cv.p(x, 11, ch[1])
            else:
                cv.p(x, 10, c10)
                cv.p(x, 11, c11)

    # SE corner notch (x=28) + shaded East vertical end-flap (x=29..30, matching roof-r!)
    cv.vline(28, 8, 10, rd[0])
    cv.p(28, 11, ch[1])
    cv.p(29, 8, rd[2])
    cv.p(29, 9, rd[1])
    cv.p(29, 10, rd[0])
    cv.p(29, 11, ch[1])
    cv.vline(30, 8, 10, rd[0])

    # 4) y=11..14: Corrugated South Skirt & Galvanized Steel Corner Poles (x=9..30)
    cv.vline(9, 8, 13, rd[0])
    cv.p(9, 14, nv[0])
    # SW inner steel pole (x=10..11)
    cv.vline(10, 11, 13, st[5])
    cv.vline(11, 11, 13, st[3])
    cv.p(10, 14, st[4])
    cv.p(11, 14, st[2])

    for x in range(12, 26):
        xm4 = (x - 12) % 4
        if xm4 == 0:
            c12, c13 = rd[1], wd[1]
        elif xm4 == 1:
            c12, c13 = og[3] if x < 21 else rd[3], fl[3] if x < 21 else rd[2]
        elif xm4 == 2:
            c12, c13 = og[2], rd[2]
        else:
            c12, c13 = rd[2], rd[1]
        cv.p(x, 12, c12)
        cv.p(x, 13, c13)
        cv.p(x, 14, st[3] if xm4 == 1 else st[2])

    # SE outer steel corner pole (x=26..27) + shaded right tarp skirt wall (x=28..29)
    cv.vline(26, 11, 13, st[4])
    cv.vline(27, 11, 13, st[2])
    cv.p(26, 14, st[3])
    cv.p(27, 14, st[1])
    cv.vline(28, 11, 13, rd[1])
    cv.vline(29, 11, 13, rd[0])
    cv.vline(30, 11, 13, asp[1])

    # 5) SW Corner Stacked Blue/Green Drink Crate (x=3..8, y=8..14)
    cv.vline(2, 8, 14, asp[0])
    _paint_stacked_drink_crate(cv, cx0=3, cy0=8, lit_left=True)

    # 6) Grounded Contact Shadow (y=14..15, kuro[0] / navy[0] / asphalt[0])
    cv.p(28, 14, nv[0])
    cv.p(29, 14, kr[0])
    cv.p(2, 15, asp[0])
    for x in range(3, 29):
        cv.p(x, 15, kr[0] if (x % 3 != 1) else nv[0])
    cv.p(29, 15, asp[0])

    return cv


# ==============================================================================
# PART SPECS & STRICT SEAM / LIGHTING / GEOMETRY VERIFICATION
# ==============================================================================

WING_SPECS: list[tuple[str, str, Any, bool]] = [
    ("mc-poj2-wing-l-top", "wing_left_top", build_wing_l_top, False),
    ("mc-poj2-wing-l-mid", "wing_left_mid", build_wing_l_mid, False),
    ("mc-poj2-wing-l-end", "wing_left_end", build_wing_l_end, True),
    ("mc-poj2-wing-r-top", "wing_right_top", build_wing_r_top, False),
    ("mc-poj2-wing-r-mid", "wing_right_mid", build_wing_r_mid, False),
    ("mc-poj2-wing-r-end", "wing_right_end", build_wing_r_end, True),
]


def compute_bot_lum(im: Image.Image, rows: int = 2) -> tuple[int, float]:
    arr = np.asarray(im.convert("RGBA"))
    lum = luminance_map(arr)
    band_alpha = arr[arr.shape[0] - rows :, :, 3] == 255
    cnt = int(band_alpha.sum())
    if cnt == 0:
        return 0, 999.0
    return cnt, float(lum[arr.shape[0] - rows :, :][band_alpha].mean())


def verify_vertical_seam(
    north_im: Image.Image, south_im: Image.Image, label: str
) -> dict[str, float | int]:
    na = np.asarray(north_im.convert("RGBA"))
    sa = np.asarray(south_im.convert("RGBA"))
    assert na.shape[1] == sa.shape[1] == 32, f"{label}: width mismatch"
    row_n = na[-1, :, :]
    row_s = sa[0, :, :]
    alpha_mismatches = int((row_n[:, 3] != row_s[:, 3]).sum())
    assert alpha_mismatches == 0, f"{label}: vertical seam alpha mismatch ({alpha_mismatches} cols)"
    both_op = (row_n[:, 3] == 255) & (row_s[:, 3] == 255)
    diffs = np.abs(row_n[both_op, :3].astype(np.float32) - row_s[both_op, :3].astype(np.float32))
    mean_diff = float(diffs.mean()) if diffs.size else 0.0
    max_diff = float(diffs.max()) if diffs.size else 0.0
    assert mean_diff == 0.0, f"{label}: expected 0.00 seam RGB diff, got {mean_diff:.2f}"
    return {
        "alphaMismatches": alpha_mismatches,
        "meanRgbDiff": round(mean_diff, 2),
        "maxRgbDiff": round(max_diff, 1),
    }


def verify_outer_vertical_edges_and_lighting(imgs: dict[str, Image.Image]) -> tuple[float, float]:
    """Assert ZERO diagonal slant on outer tarp edges (x=1 on L, x=30 on R) + authentic NW->SE shading."""
    for pid, y_range in [
        ("mc-poj2-wing-l-top", range(2, 16)),
        ("mc-poj2-wing-l-mid", range(0, 16)),
        ("mc-poj2-wing-l-end", range(0, 11)),
    ]:
        al = np.asarray(imgs[pid])[:, :, 3] == 255
        for y in y_range:
            lx = int(np.where(al[y])[0].min())
            assert lx == 1, f"{pid} row y={y}: diagonal slant left_x={lx} != 1"

    for pid, y_range in [
        ("mc-poj2-wing-r-top", range(2, 16)),
        ("mc-poj2-wing-r-mid", range(0, 16)),
        ("mc-poj2-wing-r-end", range(0, 11)),
    ]:
        ar = np.asarray(imgs[pid])[:, :, 3] == 255
        for y in y_range:
            rx = int(np.where(ar[y])[0].max())
            assert rx == 30, f"{pid} row y={y}: diagonal slant right_x={rx} != 30"

    # Prove wing-r is NOT a horizontal flip of wing-l (NW sunlit West canopy > shaded East canopy)
    l_arr = np.asarray(imgs["mc-poj2-wing-l-mid"])
    r_arr = np.asarray(imgs["mc-poj2-wing-r-mid"])
    assert not np.array_equal(l_arr[:, ::-1, :], r_arr), "wing-r-mid must NOT be a horizontal flip!"
    lum_west_tarp = float(luminance_map(l_arr[:, 2:19, :]).mean())
    lum_east_tarp = float(luminance_map(r_arr[:, 13:30, :]).mean())
    assert lum_west_tarp > lum_east_tarp + 14.0, (
        f"NW lighting contrast too weak: west={lum_west_tarp:.1f} vs east={lum_east_tarp:.1f}"
    )
    return lum_west_tarp, lum_east_tarp


# ==============================================================================
# 4x PREVIEW SHEET COMPOSER (.cache/pojangmacha-v2-exp/p2_preview_4x.png)
# Shows:
#  1. All 6 wing parts individually on checker inspection frames,
#  2. 2x4 standalone vertical East-facing wing (`wing-l-top` + 2x `wing-l-mid` + `wing-l-end`)
#     + 2x4 standalone vertical West-facing wing (`wing-r-top` + 2x `wing-r-mid` + `wing-r-end`),
#  3. 6x5 `ㄱ`자 L-Corner Stall snapping existing `mc-poj2-roof-*` + `mc-poj2-bay-*`
#     + `mc-poj2-wing-l-*` together with ZERO gaps!
# ==============================================================================


def _draw_checker_slot(
    im1x: Image.Image,
    sx: int,
    sy: int,
    sw: int,
    sh: int,
    *,
    border_c: tuple[int, int, int, int],
    pip_c: tuple[int, int, int, int],
) -> None:
    px = im1x.load()
    chk_a = R["pavement"][0]
    chk_b = R["kawara"][1]
    for yy in range(sy, sy + sh):
        for xx in range(sx, sx + sw):
            px[xx, yy] = chk_a if (((xx - sx) // 4 + (yy - sy) // 4) % 2 == 0) else chk_b
    for bx in range(sx - 1, sx + sw + 1):
        px[bx, sy - 1] = border_c
        px[bx, sy + sh] = border_c
    for by in range(sy - 1, sy + sh + 1):
        px[sx - 1, by] = border_c
        px[sx + sw, by] = border_c
    px[sx, sy - 3] = pip_c
    px[sx + 1, sy - 3] = pip_c


def compose_vertical_2x4(imgs: dict[str, Image.Image], side: str) -> Image.Image:
    """Compose a 2x4 tile (32x64px) standalone vertical wing (`top` + 2x `mid` + `end`)."""
    out = Image.new("RGBA", (32, 64), CLEAR)
    seq = [
        f"mc-poj2-wing-{side}-top",
        f"mc-poj2-wing-{side}-mid",
        f"mc-poj2-wing-{side}-mid",
        f"mc-poj2-wing-{side}-end",
    ]
    for idx, pid in enumerate(seq):
        out.alpha_composite(imgs[pid], (0, idx * TILE_SIZE))
    return out


def compose_l_corner_6x5(
    wing_imgs: dict[str, Image.Image],
) -> tuple[Image.Image, Image.Image]:
    """Compose the 6x5 (96x80px) `ㄱ`자 L-Corner Stall (`lower` intact + `flat` with upper props)
    and mechanically verify ZERO pinhole gaps at the horizontal-to-vertical wing junction!
    """
    existing_ids = [
        "mc-poj2-roof-l",
        "mc-poj2-roof-mA",
        "mc-poj2-roof-mB",
        "mc-poj2-roof-r",
        "mc-poj2-bay-l",
        "mc-poj2-bay-mA",
        "mc-poj2-bay-mB",
        "mc-poj2-bay-r",
        "mc-poj2-ov-odeng",
        "mc-poj2-ov-grill",
        "mc-poj2-ov-curtain",
        "mc-poj2-ov-crate",
    ]
    all_parts: dict[str, Image.Image] = dict(wing_imgs)
    for pid in existing_ids:
        all_parts[pid] = Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")

    # Verify zero transparent pinhole gap where wing-l-top tucks under (bay-l + bay-mA)
    bay_pair = Image.new("RGBA", (32, 32), CLEAR)
    bay_pair.alpha_composite(all_parts["mc-poj2-bay-l"], (0, 0))
    bay_pair.alpha_composite(all_parts["mc-poj2-bay-mA"], (16, 0))
    ba = np.asarray(bay_pair)
    wa = np.asarray(all_parts["mc-poj2-wing-l-top"])
    pinholes = int(((wa[0, :, 3] == 255) & (ba[-1, :, 3] == 0)).sum())
    assert pinholes == 0, f"L-corner junction pinhole gap under bay-l+bay-mA: {pinholes}px"

    # Also verify East wing tucks cleanly under (bay-mB + bay-r) for U-alley builds!
    bay_pair_r = Image.new("RGBA", (32, 32), CLEAR)
    bay_pair_r.alpha_composite(all_parts["mc-poj2-bay-mB"], (0, 0))
    bay_pair_r.alpha_composite(all_parts["mc-poj2-bay-r"], (16, 0))
    bar = np.asarray(bay_pair_r)
    war = np.asarray(all_parts["mc-poj2-wing-r-top"])
    pinholes_r = int(((war[0, :, 3] == 255) & (bar[-1, :, 3] == 0)).sum())
    assert pinholes_r == 0, f"U-alley East junction pinhole gap under bay-mB+bay-r: {pinholes_r}px"

    lower_im = Image.new("RGBA", (6 * TILE_SIZE, 5 * TILE_SIZE), CLEAR)
    roof_row = [
        "mc-poj2-roof-l",
        "mc-poj2-roof-mA",
        "mc-poj2-roof-mB",
        "mc-poj2-roof-mA",
        "mc-poj2-roof-mB",
        "mc-poj2-roof-r",
    ]
    bay_row = [
        "mc-poj2-bay-l",
        "mc-poj2-bay-mA",
        "mc-poj2-bay-mB",
        "mc-poj2-bay-mA",
        "mc-poj2-bay-mB",
        "mc-poj2-bay-r",
    ]
    for gx, pid in enumerate(roof_row):
        lower_im.alpha_composite(all_parts[pid], (gx * 16, 0))
    for gx, pid in enumerate(bay_row):
        lower_im.alpha_composite(all_parts[pid], (gx * 16, 16))

    # Snap West vertical wing directly underneath (bay-l + bay-mA) at y_tile=3..4!
    lower_im.alpha_composite(all_parts["mc-poj2-wing-l-top"], (0, 3 * 16))
    lower_im.alpha_composite(all_parts["mc-poj2-wing-l-end"], (0, 4 * 16))

    # Assert continuous vertical opaque span across the entire 80px West L-corner spine (y=1..79)!
    la = np.asarray(lower_im)[:, :, 3] == 255
    for y in range(1, 80):
        assert int(la[y, 1:30].sum()) >= 24, f"Horizontal gap in 6x5 L-corner at row y={y}!"

    flat_im = lower_im.copy()
    upper_stamps = [
        ("mc-poj2-ov-grill", 1, 1),
        ("mc-poj2-ov-odeng", 2, 1),
        ("mc-poj2-ov-curtain", 3, 1),
        ("mc-poj2-ov-odeng", 4, 1),
        ("mc-poj2-ov-crate", 5, 1),
    ]
    for pid, gx, gy in upper_stamps:
        flat_im.alpha_composite(all_parts[pid], (gx * 16, gy * 16))

    return lower_im, flat_im


def build_preview_4x(
    wing_imgs: dict[str, Image.Image],
    vert_l_2x4: Image.Image,
    vert_r_2x4: Image.Image,
    l_corner_lower: Image.Image,
    l_corner_flat: Image.Image,
) -> None:
    """Compose 4x QA preview sheet at `.cache/pojangmacha-v2-exp/p2_preview_4x.png`."""
    tl = R["tile"]
    kw = R["kawara"]
    pv = R["pavement"]
    asp = R["asphalt"]
    tm = R["tarmac"]
    ln = R["lane"]
    c = R["concrete"]
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]

    w1, h1 = 276, 174
    bg = Canvas(w1, h1, tl[0])

    # Top Band (y=0..63): All 6 individual 32x16 parts in checker inspection slots
    for y in range(64):
        bg.hline(0, w1 - 1, y, tl[0])
    bg.hline(8, w1 - 9, 64, kw[3])

    # Bottom Left Band (x=0..118, y=65..173): Checker inspection deck for 2x4 wings & lower L-corner
    for y in range(65, h1):
        bg.hline(0, 127, y, kw[1])
    bg.vline(128, 65, h1 - 1, kw[3])

    # Bottom Right Band (x=129..275, y=65..173): Nighttime Seoul Asphalt & Sidewalk Scene for 6x5 L-Corner!
    for y in range(65, 86):
        for x in range(129, w1):
            h = hhash(x, y, period=32, salt=41)
            tone = pv[2] if h < 165 else pv[1]
            if x % 16 == 0 or y in (65, 76):
                tone = pv[1]
            bg.p(x, y, tone)
    for x in range(129, w1):
        joint = (x % 24) == 0
        bg.p(x, 86, c[2] if joint else ln[2])
        bg.p(x, 87, pv[1] if joint else pv[2])
        bg.p(x, 88, asp[0])
    for y in range(89, h1):
        for x in range(129, w1):
            h = hhash(x, y, period=64, salt=77)
            tone = asp[1] if h < 145 else (tm[0] if h < 212 else tm[1])
            bg.p(x, y, tone)

    # Warm orange lantern spill on the wet asphalt inside the `ㄱ`자 L-corner courtyard!
    lx0, ly0 = 154, 76
    for gy in range(ly0 + 44, ly0 + 84):
        for gx in range(lx0 + 28, lx0 + 94):
            if 0 <= gx < w1 and 0 <= gy < h1:
                if (gx + gy) % 3 == 0:
                    bg.p(gx, gy, og[0] if gy < ly0 + 66 else rd[0])

    im1x = bg.to_image()

    # Section 1: All 6 parts individually (Row 1: West wing L top/mid/end, Row 2: East wing R top/mid/end)
    left_ids = ["mc-poj2-wing-l-top", "mc-poj2-wing-l-mid", "mc-poj2-wing-l-end"]
    right_ids = ["mc-poj2-wing-r-top", "mc-poj2-wing-r-mid", "mc-poj2-wing-r-end"]
    for i, pid in enumerate(left_ids):
        sx, sy = 12 + i * 44, 10
        _draw_checker_slot(im1x, sx, sy, 32, 16, border_c=tl[4], pip_c=og[4])
        im1x.alpha_composite(wing_imgs[pid], (sx, sy))
    for i, pid in enumerate(right_ids):
        sx, sy = 12 + i * 44, 38
        _draw_checker_slot(im1x, sx, sy, 32, 16, border_c=gl[4], pip_c=rd[4])
        im1x.alpha_composite(wing_imgs[pid], (sx, sy))

    # Top-right: Pure lower-layer 6x5 L-corner wireframe/checker proof (scaled 1x, 96x80? Wait: place in top/bottom!)
    # Let's show 1px-exploded vertical 3-part strips on top-right (x=156..260) so seam edges are visible too!
    for i, pid in enumerate(left_ids):
        im1x.alpha_composite(wing_imgs[pid], (158, 8 + i * 17))
    for i, pid in enumerate(right_ids):
        im1x.alpha_composite(wing_imgs[pid], (204, 8 + i * 17))

    # Section 2 (Bottom-Left): 2x4 Standalone Vertical East-Facing Wing (`wing-l`)
    # + 2x4 Standalone Vertical West-Facing Wing (`wing-r`) on checker frames!
    _draw_checker_slot(im1x, 16, 86, 32, 64, border_c=tl[4], pip_c=og[4])
    im1x.alpha_composite(vert_l_2x4, (16, 86))

    _draw_checker_slot(im1x, 68, 86, 32, 64, border_c=gl[4], pip_c=rd[4])
    im1x.alpha_composite(vert_r_2x4, (68, 86))

    # Section 3 (Bottom-Right): 6x5 `ㄱ`자 L-Corner Stall assembled on Nighttime Seoul Street!
    im1x.alpha_composite(l_corner_flat, (lx0, ly0))

    sheet4x = im1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(PREVIEW_PATH)


def main() -> None:
    pal: LoadedPalette = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    wing_imgs: dict[str, Image.Image] = {}
    print("=== 1. GENERATING & VERIFYING 6 POJANGMACHA-V2 VERTICAL WING PARTS (32x16 LOWER) ===")
    for pid, role, builder_fn, is_end_cap in WING_SPECS:
        cv = builder_fn()
        out_path = PARTS_DIR / f"{pid}.png"
        cv.save(out_path)
        assert (cv.w, cv.h) == (32, 16), f"{pid}: unexpected size {(cv.w, cv.h)}"

        rep = verify_part_image(out_path, pal, max_interior_dark0_ratio=0.28)
        assert rep.ok, f"{pid} failed verify_part_image: {rep.errors}"
        assert rep.palette_violations == 0
        assert rep.alpha_violations == 0
        assert rep.pure_black_pixels == 0

        im = cv.to_image()
        wing_imgs[pid] = im
        sha = pixel_sha256(im)

        extra = "-"
        if is_end_cap:
            cnt2, lum2 = compute_bot_lum(im, rows=2)
            cnt4, lum4 = compute_bot_lum(im, rows=4)
            assert cnt2 >= 48 and lum2 <= 95.0 and lum4 <= 95.0, (
                f"{pid}: ungrounded south cap lum2={lum2:.1f}, lum4={lum4:.1f}"
            )
            extra = f"botLum2={lum2:4.1f} botLum4={lum4:4.1f}"

        print(
            f"[PASS] {pid:22s} [lower] {rep.width}x{rep.height} "
            f"op={rep.opaque_pixels:3d} col={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} {extra:25s} sha={sha[:12]}"
        )

    print("\n=== 2. VERIFYING VERTICAL SEAMS, ZERO DIAGONAL SLANT & NW->SE LIGHTING ===")
    for side in ("l", "r"):
        top_id = f"mc-poj2-wing-{side}-top"
        mid_id = f"mc-poj2-wing-{side}-mid"
        end_id = f"mc-poj2-wing-{side}-end"
        for a, b in [
            (top_id, mid_id),
            (mid_id, mid_id),
            (mid_id, end_id),
            (top_id, end_id),
        ]:
            info = verify_vertical_seam(wing_imgs[a], wing_imgs[b], f"{a}->{b}")
            print(f"[SEAM] {a} -> {b}: {info}")

    lum_w, lum_e = verify_outer_vertical_edges_and_lighting(wing_imgs)
    print(
        f"[PASS] Crisp vertical outer edges (L x=1, R x=30, 0px slant) & NW->SE lighting "
        f"(West tarp meanLum={lum_w:.1f} > East tarp meanLum={lum_e:.1f})!"
    )

    print("\n=== 3. COMPOSING 2x4 STANDALONE VERTICAL WINGS & 6x5 L-CORNER STALL PREVIEW ===")
    vert_l_2x4 = compose_vertical_2x4(wing_imgs, "l")
    vert_r_2x4 = compose_vertical_2x4(wing_imgs, "r")
    l_corner_lower, l_corner_flat = compose_l_corner_6x5(wing_imgs)

    # Also verify assembled compounds against fable-city locked palette!
    tmp_check_dir = PREVIEW_PATH.parent
    tmp_check_dir.mkdir(parents=True, exist_ok=True)
    for cname, cim in [
        ("_check_vert_l_2x4.png", vert_l_2x4),
        ("_check_vert_r_2x4.png", vert_r_2x4),
        ("_check_l_corner_6x5.png", l_corner_flat),
    ]:
        cpath = tmp_check_dir / cname
        cim.save(cpath)
        crep = verify_part_image(cpath, pal, max_interior_dark0_ratio=0.28)
        cpath.unlink(missing_ok=True)
        assert crep.ok, f"Compound {cname} failed palette/alpha/dark0 QA: {crep.errors}"

    build_preview_4x(wing_imgs, vert_l_2x4, vert_r_2x4, l_corner_lower, l_corner_flat)
    print(f"[PREVIEW] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
