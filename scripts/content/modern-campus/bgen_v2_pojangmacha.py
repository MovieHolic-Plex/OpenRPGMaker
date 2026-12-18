#!/usr/bin/env python3
"""True `building-gen-v2` 2-Layer Modular Korean Pojangmacha Stall Kit.

Carbon Medium (`gemini-4-carbon`, thought_level="medium") 1-Pass procedural
pixel-art generator targeting `harness/building-gen/palettes/fable-city.json`
with:
- ZERO diagonal trapezoid (`／───＼`) roof edges:
  * `mc-poj2-roof-l.png` (16x16) and `mc-poj2-roof-r.png` (16x16) have crisp 3/4
    vertical side tarpaulin end-flaps + vertical corner steel frame posts/clamps
    with a subtle 2px rounded corner bevel at the very top (`y=1..2`) ONLY, and
    100% straight vertical side edges across `y=3..14` (`left_x == 1`, `right_x == 14`).
- TRUE 2-Layer `building-gen-v2` separation (`lower` intact structural base +
  `upper` 100%-transparent-background feature overlays, `pixelDiff == 0`):
  * 8 `lower` intact parts:
    - `mc-poj2-roof-l`, `mc-poj2-roof-mA`, `mc-poj2-roof-mB`, `mc-poj2-roof-r` (`1x1`, 16x16)
    - `mc-poj2-bay-l`, `mc-poj2-bay-mA`, `mc-poj2-bay-mB`, `mc-poj2-bay-r` (`1x2`, 16x32)
  * 4 `upper` transparent overlay parts (`0` opaque background outside feature!):
    - `mc-poj2-ov-odeng` (`1x2`, steaming odeng pot + red tteokbokki pan + warm bulb + red stool)
    - `mc-poj2-ov-grill` (`1x2`, sizzling griddle + golden tempura + green soju bottles + warm bulb)
    - `mc-poj2-ov-curtain` (`1x2`, glossy clear vinyl wind sheet + 3 blank wooden menu slats + red stool)
    - `mc-poj2-ov-crate` (`1x2`, stacked blue/green beverage crates + tied-back side vinyl flap)
- 3 compiled 2-Layer compounds (`cart-3x3`, `stall-4x3`, `row-6x3`):
  * Emits `assembled/<slug>/lower.png`, `upper.png`, `flat.png` (+ `assembled/<slug>.png`),
    `pack_spec.json`, `sheet_parts_4x.png`, and `sheet_assembled_4x.png`.
"""
from __future__ import annotations

import json
import math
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
OUT_ROOT = ROOT / "tiledata" / "modern-campus" / "pojangmacha-v2"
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


def hhash(x: int, y: int, period: int = 16, salt: int = 0) -> int:
    """Deterministic horizontally-periodic integer hash in 0..255."""
    xm = x % period
    v = (xm * 37 + y * 59 + salt * 97 + (xm * y) * 13) ^ (xm * 17 + y * 23)
    return (v ^ (v >> 4)) & 255


# ==============================================================================
# LOWER LAYER GROUP A — RECTANGULAR 3/4 ORANGE TARP ROOF (16x16, ZERO SLANT!)
# - 8px rafter & scalloped valance period centered so x=15 (xm=3) and x=0 (xm=4)
#   match across ALL roof joins with 0.00 RGB difference.
# - `roof-l` and `roof-r` have ONLY a 2px top rounded corner bevel (y=1..2) and
#   100% CRISP VERTICAL side tarpaulin end-flaps + corner steel frame posts
#   across y=3..14 (ZERO `／───＼` inward trapezoid slant!).
# ==============================================================================


def _paint_roof_valance_col(
    cv: Canvas,
    x: int,
    *,
    warm_glow: bool = False,
    right_shade: int = 0,
) -> None:
    """Paint one column of the 8px-period scalloped front valance (y=12..15)."""
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    ch = R["cha"]

    xm = (x + 4) % 8  # 0 (at x=4, 12) is notch groove; 1..7 is 7px scalloped flap
    is_center_flap = 5 <= x <= 11

    if xm == 0:
        cv.p(x, 12, rd[1] if right_shade == 0 else rd[0])
        cv.p(x, 13, rd[1] if right_shade == 0 else rd[0])
        cv.p(x, 14, rd[0])
        cv.p(x, 15, ch[1])
        return

    if right_shade >= 2:
        c12, c13, c14, c15 = rd[3], rd[2], rd[1], rd[0]
    elif right_shade == 1:
        c12, c13, c14, c15 = og[3], rd[3], rd[2], rd[1]
    else:
        c12 = og[4] if xm in (2, 3, 4, 5) else og[3]
        if warm_glow and is_center_flap and xm in (2, 3, 4, 5, 6):
            c12 = og[5] if xm in (3, 4, 5) else og[4]
            c13 = yl[4] if xm in (3, 4, 5) else og[4]
            c14 = og[3]
        elif is_center_flap:
            c13 = rd[4]
            c14 = rd[2]
        else:
            c13 = og[3]
            c14 = rd[3]
        c15 = rd[1]

    cv.p(x, 12, c12)
    cv.p(x, 13, c13)
    if xm in (1, 7):
        cv.p(x, 14, rd[1] if right_shade == 0 else rd[0])
        cv.p(x, 15, ch[1])
    else:
        cv.p(x, 14, c14)
        cv.p(x, 15, c15)


def _paint_roof_canopy_base_col(
    cv: Canvas,
    x: int,
    *,
    variant: str = "mA",
    right_shade: int = 0,
) -> None:
    """Paint one column (y=1..11) of the 3/4 rectangular orange tarpaulin canopy."""
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]

    xm = (x + 4) % 8
    is_rafter = xm == 0
    is_taut_hl = xm == 7
    is_center_panel = 5 <= x <= 11

    cv.p(x, 1, rd[0])

    if right_shade >= 2:
        cv.p(x, 2, og[3])
    elif right_shade == 1:
        cv.p(x, 2, og[4])
    else:
        if is_rafter:
            cv.p(x, 2, og[4])
        elif variant == "mB" and x in (8, 9):
            cv.p(x, 2, yl[4])
        else:
            cv.p(x, 2, og[5])

    for y in range(3, 11):
        if right_shade >= 2:
            tone = rd[3] if y < 7 else rd[2]
        elif right_shade == 1:
            tone = og[3] if y < 6 else (rd[4] if y < 9 else rd[3])
        else:
            if y <= 4:
                tone = og[5] if xm in (2, 3, 4, 5) else og[4]
            elif y <= 6:
                tone = og[4]
            elif y == 7:
                tone = og[2] if xm in (2, 3, 4, 5) else rd[3]
            elif y == 8:
                tone = og[5] if xm in (2, 3, 4, 5) else og[4]
            elif y == 9:
                tone = rd[4] if is_center_panel else og[3]
            else:
                tone = og[3] if xm in (3, 4) else rd[3]

        if variant == "mB" and right_shade == 0 and 5 <= x <= 10:
            if x in (6, 7, 8, 9):
                if y == 4 and x in (6, 9):
                    tone = og[4]
                elif y == 5 and x in (7, 8):
                    tone = yl[4]
                elif y == 6:
                    tone = og[5]
                elif y == 7:
                    tone = yl[4] if x in (7, 8) else og[5]
                elif y == 8:
                    tone = og[2]
                elif y == 9:
                    tone = yl[4] if x in (7, 8) else og[5]
                elif y == 10:
                    tone = og[4]
            else:
                if y == 5:
                    tone = og[3]
                elif y == 7:
                    tone = og[2]
                elif y == 9:
                    tone = og[4]

        if is_rafter:
            tone = rd[2] if (y >= 7 or right_shade > 0) else og[2]
        elif is_taut_hl and right_shade == 0:
            tone = og[5] if y in (3, 4, 5, 8) else og[4]

        cv.p(x, y, tone)

    if xm == 2 and right_shade < 2:
        cv.p(x, 11, st[5])
    elif is_rafter:
        cv.p(x, 11, rd[1])
    else:
        cv.p(x, 11, rd[2] if right_shade > 0 else og[2])


def build_roof_mA() -> Canvas:
    """mc-poj2-roof-mA.png (16x16, lower): Rectangular 3/4 orange tarp mid canopy A."""
    cv = Canvas(16, 16, CLEAR)
    for x in range(16):
        _paint_roof_canopy_base_col(cv, x, variant="mA", right_shade=0)
        _paint_roof_valance_col(cv, x, warm_glow=False, right_shade=0)
    return cv


def build_roof_mB() -> Canvas:
    """mc-poj2-roof-mB.png (16x16, lower): Rectangular 3/4 orange tarp mid canopy B."""
    cv = Canvas(16, 16, CLEAR)
    for x in range(16):
        _paint_roof_canopy_base_col(cv, x, variant="mB", right_shade=0)
        _paint_roof_valance_col(cv, x, warm_glow=True, right_shade=0)
    return cv


def build_roof_l() -> Canvas:
    """mc-poj2-roof-l.png (16x16, lower): Crisp 3/4 vertical side tarpaulin end-flap
    + vertical galvanized corner steel post/clamps + subtle 2px rounded top bevel ONLY.
    ZERO diagonal `／───＼` inward trapezoid slant (`left_x == 1` for all `y=3..14`).
    """
    cv = Canvas(16, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    cw = R["coolwhite"]
    ch = R["cha"]

    # Fill x=5..15 from canonical mA so x=15 matches mA/mB[x=0] pixel-for-pixel!
    for x in range(5, 16):
        _paint_roof_canopy_base_col(cv, x, variant="mA", right_shade=0)
        _paint_roof_valance_col(cv, x, warm_glow=False, right_shade=0)

    # Subtle 2px rounded corner bevel at top ONLY (y=1 starts at x=3, y=2 starts at x=2)
    # y=1: top ridge cap + corner steel pipe end cap
    cv.p(3, 1, st[2])
    cv.p(4, 1, rd[0])
    # y=2: top-left bevel pixel (x=2) + galvanized corner steel knuckle (x=3..4)
    cv.p(2, 2, rd[0])
    cv.p(3, 2, cw[5])
    cv.p(4, 2, st[4])

    # y=3..10: 100% CRISP VERTICAL side tarpaulin edge at x=1 + vertical end-flap (x=2..3)
    # + vertical corner steel frame post/rafter line at x=4!
    for y in range(3, 11):
        cv.p(1, y, rd[0])  # crisp vertical left outer contour!
        if y <= 4:
            cv.p(2, y, yl[4])
            cv.p(3, y, og[5])
        elif y == 7:
            # Horizontal tarp heat-weld seam wrapping cleanly into vertical corner steel grommet
            cv.p(2, y, og[4])
            cv.p(3, y, og[2])
        elif y <= 8:
            cv.p(2, y, og[5])
            cv.p(3, y, og[4])
        else:
            cv.p(2, y, og[4])
            cv.p(3, y, rd[4])

        # x=4: vertical corner steel post rib + upper clamp & mid grommet tie
        if y == 3:
            cv.p(4, y, st[5])
        elif y == 7:
            cv.p(4, y, st[5])
        elif y >= 8:
            cv.p(4, y, rd[2])
        else:
            cv.p(4, y, og[2])

    # y=11: Crisp vertical corner steel eaves T-joint clamp (x=1..4)
    cv.p(1, 11, st[2])
    cv.p(2, 11, cw[5])
    cv.p(3, 11, st[4])
    cv.p(4, 11, st[5])

    # y=12..14: Vertical left side valance end-flap (x=1..3) + corner notch (x=4)
    cv.vline(1, 12, 14, rd[0])
    cv.p(2, 12, og[5])
    cv.p(2, 13, og[4])
    cv.p(2, 14, rd[2])
    cv.p(3, 12, og[4])
    cv.p(3, 13, og[3])
    cv.p(3, 14, rd[3])
    cv.p(4, 12, rd[1])
    cv.p(4, 13, rd[1])
    cv.p(4, 14, rd[0])

    # y=15: 1px outer eaves overhang step at x=1 (CLEAR), solid eaves shadow x=2..4 over bay-l!
    cv.p(1, 15, CLEAR)
    cv.p(2, 15, ch[1])
    cv.p(3, 15, rd[1])
    cv.p(4, 15, ch[1])

    return cv


def build_roof_r() -> Canvas:
    """mc-poj2-roof-r.png (16x16, lower): Crisp 3/4 vertical right side tarpaulin end-flap
    + vertical corner steel post/clamps + subtle 2px rounded top bevel ONLY.
    ZERO diagonal `／───＼` inward trapezoid slant (`right_x == 14` for all `y=3..14`).
    """
    cv = Canvas(16, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    ch = R["cha"]

    # Fill x=0..10 seamlessly from mA so x=0 matches mA/mB[x=15] with 0.00 diff!
    for x in range(0, 11):
        shade = 0 if x <= 4 else (1 if x <= 8 else 2)
        _paint_roof_canopy_base_col(cv, x, variant="mA", right_shade=shade)
        _paint_roof_valance_col(cv, x, warm_glow=False, right_shade=shade)

    # Subtle 2px rounded corner bevel at top-right ONLY (y=1 ends at x=12, y=2 ends at x=13)
    cv.p(11, 1, rd[0])
    cv.p(12, 1, st[1])
    cv.p(11, 2, st[4])
    cv.p(12, 2, st[2])
    cv.p(13, 2, rd[0])

    # y=3..10: Vertical right corner steel frame post rib (x=12) + shaded vertical end-flap (x=13)
    # + 100% CRISP VERTICAL right outer edge at x=14!
    for y in range(3, 11):
        cv.p(11, y, rd[3] if y < 7 else rd[2])
        if y == 3:
            cv.p(12, y, st[3])
        elif y == 7:
            cv.p(12, y, st[4])
        else:
            cv.p(12, y, rd[1] if y >= 7 else rd[2])

        if y < 7:
            cv.p(13, y, rd[3])
        elif y == 7:
            cv.p(13, y, rd[1])
        else:
            cv.p(13, y, rd[2])

        cv.p(14, y, rd[0])  # crisp vertical right outer contour!

    # y=11: Right corner steel eaves T-joint clamp (x=11..14)
    cv.p(11, 11, rd[2])
    cv.p(12, 11, st[4])
    cv.p(13, 11, st[3])
    cv.p(14, 11, st[1])

    # y=12..14: Shaded flap col (x=11) + corner notch (x=12) + vertical right end-flap (x=13..14)
    _paint_roof_valance_col(cv, 11, warm_glow=False, right_shade=2)
    cv.p(12, 12, rd[0])
    cv.p(12, 13, rd[0])
    cv.p(12, 14, rd[0])
    cv.p(13, 12, rd[2])
    cv.p(13, 13, rd[1])
    cv.p(13, 14, rd[0])
    cv.vline(14, 12, 14, rd[0])

    # y=15: Solid eaves shadow over bay-r (x=11..13), crisp 1px overhang step at x=14 (CLEAR)
    cv.p(12, 15, ch[1])
    cv.p(13, 15, ch[1])
    cv.p(14, 15, CLEAR)

    return cv


# ==============================================================================
# LOWER LAYER GROUP B — INTACT STALL COUNTER BAYS (16x32, botLum <= 95)
# Clean structural bays with zero baked-in foreground dishes/stools/crates so
# `lower.png` is a complete intact stall base and `upper.png` holds pure overlays!
# ==============================================================================


def _paint_intact_counter_lower(
    cv: Canvas, x0: int = 0, x1: int = 15, *, variant: str = "mA"
) -> None:
    """Paint continuous stainless counter, cedar drinking ledge, wooden apron & street shadow (y=11..31)."""
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    fl = R["floorwood"]
    rd = R["red"]
    og = R["orange"]
    asp = R["asphalt"]
    pv = R["pavement"]
    kr = R["kuro"]

    # 1) 3/4 Brushed Stainless-Steel Counter Deck (y=11..15)
    for x in range(x0, x1 + 1):
        xm16 = x % 16
        warm_center = 3 <= xm16 <= 12
        cv.p(x, 11, st[3] if not warm_center else wd[3])
        if variant == "mB" and 5 <= xm16 <= 10:
            # Built-in warm hinoki wood prep board inlay on variant B counter!
            cv.p(x, 12, cd[6] if xm16 in (5, 10) else cr[5])
            cv.p(x, 13, cd[5] if xm16 in (6, 9) else cd[6])
            cv.p(x, 14, wd[3])
        else:
            cv.p(x, 12, cr[4] if warm_center else st[5])
            cv.p(x, 13, cr[4] if (5 <= xm16 <= 10) else st[5])
            cv.p(x, 14, st[4])
        cv.p(x, 15, cr[5] if warm_center else cw[5])

    # 2) Fold-Out Varnished Cedar Customer Drinking Ledge (y=16..17)
    for x in range(x0, x1 + 1):
        xm = (x + 4) % 8
        cv.p(x, 16, cd[5] if xm == 0 else cd[6])
        cv.p(x, 17, wd[3] if xm == 0 else cd[4])

    # 3) Under-Ledge Cast Shadow (y=18)
    cv.hline(x0, x1, 18, rd[0])

    # 4) Lower Warm Cedar / Orange Wooden Stall Apron (y=19..25, 8px-period stiles at x=4, 12)
    for y in range(19, 26):
        for x in range(x0, x1 + 1):
            xm = (x + 4) % 8
            if xm == 0:
                c_apron = rd[1] if y < 24 else wd[1]
            elif xm == 1:
                c_apron = og[3] if y < 22 else fl[3]
            elif y == 22:
                c_apron = wd[2] if xm == 7 else fl[2]
            elif y == 25:
                c_apron = rd[1]
            else:
                c_apron = fl[3] if (y < 22 and xm in (2, 3, 4)) else (og[2] if y < 22 else rd[2])
            cv.p(x, y, c_apron)

    if variant == "mB" and x0 <= 2 and x1 >= 13:
        # Variant B recessed sliding storage cabinet frame & wooden pull handle (x=6..10, y=20..24)
        cv.hline(6, 10, 20, wd[2])
        cv.hline(6, 10, 24, wd[1])
        cv.vline(8, 20, 24, rd[1])
        cv.p(7, 22, wd[1])  # left recessed pull pocket
        cv.p(9, 22, cd[5])  # right wooden handle lip

    # 5) Bottom Galvanized Steel Cart Chassis Rail (y=26)
    for x in range(x0, x1 + 1):
        xm = (x + 4) % 8
        cv.p(x, 26, st[3] if xm in (3, 4) else st[2])

    # 6) Grounded Dark Night-Street Contact & Cast Shadow (y=27..31, botLum ~34 <= 95!)
    cv.rect(x0, 27, x1, 29, asp[0])
    for x in range(x0, x1 + 1):
        xm = (x + 4) % 8
        cv.p(x, 30, asp[0] if xm in (1, 3, 4, 6) else asp[1])
        cv.p(x, 31, asp[1] if xm != 0 else pv[0])

    if variant == "mB" and x0 <= 2 and x1 >= 4:
        # Swivel cart caster wheel peeking at x=2..3 (clear of x=5..11 stool overlay zone!)
        cv.p(2, 26, st[5])
        cv.p(3, 26, st[3])
        cv.rect(2, 27, 3, 28, kr[2])


def _paint_intact_warm_backdrop(
    cv: Canvas,
    *,
    glow_cx: float = 7.5,
    glow_cy: float = 4.0,
    x0: int = 0,
    x1: int = 15,
    variant: str = "mA",
) -> None:
    """Paint clean intact y=0..10 warm interior backdrop locked to ch[1]/ch[2] at x=0, 15."""
    ch = R["cha"]
    wd = R["wood"]
    cd = R["cedar"]

    cv.hline(x0, x1, 0, ch[1])

    for y in range(1, 11):
        for x in range(x0, x1 + 1):
            if x in (0, 15):
                c_bg = ch[1] if y in (1, 10) else ch[2]
            else:
                dist = math.hypot((x - glow_cx) * 0.85, (y - glow_cy) * 1.05)
                if dist < 2.8:
                    c_bg = ch[5]
                elif dist < 5.2:
                    c_bg = ch[4]
                elif dist < 7.4:
                    c_bg = ch[3]
                else:
                    c_bg = ch[2] if y < 10 else ch[1]
            cv.p(x, y, c_bg)

    if variant == "mB" and x0 <= 4 and x1 >= 12:
        # Subtle back vertical tarp-frame steel/wood support batten at x=12 + warm cedar prep rail
        for by in range(1, 8):
            cv.p(12, by, ch[2] if by in (1, 7) else ch[3])
        cv.hline(x0, x1, 8, wd[3])
        cv.hline(4, 11, 8, cd[4])
        cv.hline(4, 11, 9, ch[3])
    else:
        cv.hline(x0, x1, 8, wd[3])
    cv.p(x0, 8, wd[3])
    cv.p(x1, 8, wd[3])


def build_bay_mA() -> Canvas:
    """mc-poj2-bay-mA.png (16x32, lower): Intact wooden/stainless counter bay A."""
    cv = Canvas(16, 32, CLEAR)
    _paint_intact_warm_backdrop(cv, glow_cx=7.5, glow_cy=4.0, x0=0, x1=15, variant="mA")
    _paint_intact_counter_lower(cv, 0, 15, variant="mA")
    return cv


def build_bay_mB() -> Canvas:
    """mc-poj2-bay-mB.png (16x32, lower): Intact counter bay variant B (hinoki board + cabinet + caster)."""
    cv = Canvas(16, 32, CLEAR)
    _paint_intact_warm_backdrop(cv, glow_cx=6.5, glow_cy=4.2, x0=0, x1=15, variant="mB")
    _paint_intact_counter_lower(cv, 0, 15, variant="mB")
    return cv


def build_bay_l() -> Canvas:
    """mc-poj2-bay-l.png (16x32, lower): Intact left tarp side wall + vertical corner steel post + counter end."""
    cv = Canvas(16, 32, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    asp = R["asphalt"]
    pv = R["pavement"]

    _paint_intact_warm_backdrop(cv, glow_cx=14.5, glow_cy=4.2, x0=5, x1=15, variant="mA")
    _paint_intact_counter_lower(cv, 5, 15, variant="mA")

    # Grounded dark street shadow tapering cleanly on left (x=1..4, y=27..31)
    cv.vline(1, 28, 30, asp[1])
    cv.rect(2, 27, 4, 29, asp[0])
    cv.hline(2, 4, 30, asp[1])
    cv.hline(3, 4, 31, pv[0])

    # Left Orange Tarp Side Wall (x=2..3, y=0..26) — sits 1px inside roof-l's x=1 vertical edge!
    for y in range(0, 27):
        cv.p(2, y, rd[0])
        cv.p(3, y, og[2] if y > 2 else rd[2])
    # Side clear vinyl wind-peek window on left tarp flap (x=3, y=4..9)
    cv.vline(3, 4, 8, gl[4])
    cv.p(3, 5, gl[5])
    cv.p(3, 9, og[1])
    cv.p(3, 26, st[2])

    # Exposed Vertical Galvanized Steel Corner Frame Post (x=4..5, y=0..15)
    # Aligns directly with roof-l's x=3..4 steel corner eaves clamp!
    cv.p(4, 0, st[2])
    cv.p(5, 0, st[1])
    for y in range(1, 15):
        cv.p(4, y, cw[5] if y in (3, 4, 9, 10) else st[5])
        cv.p(5, y, st[3] if y in (3, 4, 9, 10) else st[2])
    cv.p(4, 15, st[4])
    cv.p(5, 15, st[2])

    # Left end cap of stainless counter, jutting cedar drinking ledge & corner frame post base
    cv.vline(5, 11, 15, st[3])
    cv.p(4, 16, cd[4])
    cv.p(4, 17, wd[2])
    cv.p(4, 18, rd[0])
    cv.vline(4, 19, 25, og[3])
    cv.vline(5, 19, 25, rd[0])
    cv.p(4, 26, st[3])

    # Rolled left vertical tarp hem tie right beside left steel post (x=6..7, y=1..10)
    for y in range(1, 11):
        cv.p(6, y, og[4] if y > 1 else og[3])
        cv.p(7, y, rd[1])
    cv.hline(5, 7, 6, cr[5])

    return cv


def build_bay_r() -> Canvas:
    """mc-poj2-bay-r.png (16x32, lower): Intact right tarp side wall + vertical corner steel post + counter end."""
    cv = Canvas(16, 32, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    asp = R["asphalt"]
    pv = R["pavement"]

    _paint_intact_warm_backdrop(cv, glow_cx=1.5, glow_cy=4.2, x0=0, x1=10, variant="mA")
    _paint_intact_counter_lower(cv, 0, 10, variant="mA")

    # Grounded dark street shadow on right (x=11..14, y=27..31)
    cv.rect(11, 27, 13, 29, asp[0])
    cv.vline(14, 28, 30, asp[1])
    cv.hline(11, 13, 30, asp[1])
    cv.hline(11, 12, 31, pv[0])

    # Exposed Vertical Galvanized Steel Right Corner Frame Post (x=10..11, y=0..15)
    # Aligns directly with roof-r's x=12..13 steel corner eaves clamp!
    cv.p(10, 0, st[2])
    cv.p(11, 0, st[1])
    for y in range(1, 15):
        cv.p(10, y, st[4] if y in (3, 4, 9, 10) else st[3])
        cv.p(11, y, st[2] if y in (3, 4, 9, 10) else st[1])
    cv.p(10, 15, st[3])
    cv.p(11, 15, st[1])

    # Shaded Right Orange-Red Tarp Side Wall (x=12..13, y=0..26 — 1px inside roof-r's x=14 vertical edge!)
    for y in range(0, 27):
        cv.p(12, y, rd[2] if y < 20 else rd[1])
        cv.p(13, y, rd[0])
    cv.p(12, 26, st[2])

    # Right end cap of counter, cedar drinking ledge & right wooden apron corner
    cv.vline(10, 11, 15, st[2])
    cv.p(11, 16, cd[3])
    cv.p(11, 17, wd[1])
    cv.p(11, 18, rd[0])
    cv.vline(10, 19, 25, rd[0])
    cv.vline(11, 19, 25, rd[2])
    cv.p(11, 26, st[2])

    return cv


# ==============================================================================
# UPPER LAYER GROUP C — 100% TRANSPARENT FEATURE OVERLAYS (16x32, 0 BG PIXELS!)
# Every pixel outside the foreground props/lamps/curtain/stools/crates is CLEAR!
# ==============================================================================


def _paint_overlay_bulb(cv: Canvas, bx: int) -> None:
    """Paint hanging warm tungsten filament bulb + compact 1px warm halo (transparent outside!)."""
    wd = R["wood"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    ch = R["cha"]

    # Tight warm glow halo immediately around bulb glass
    cv.hline(bx - 1, bx + 2, 2, ch[5])
    cv.p(bx - 2, 3, ch[5])
    cv.p(bx + 3, 3, ch[5])
    cv.p(bx - 2, 4, ch[5])
    cv.p(bx + 3, 4, ch[5])
    cv.hline(bx - 1, bx + 2, 5, ch[5])

    # Cord & brass socket (y=1..2)
    cv.p(bx, 1, wd[1])
    cv.hline(bx, bx + 1, 2, st[3])
    # Glowing filament bulb (y=3..5)
    cv.p(bx - 1, 3, yl[4])
    cv.p(bx, 3, wh[6])
    cv.p(bx + 1, 3, yl[5])
    cv.p(bx + 2, 3, og[5])
    cv.p(bx - 1, 4, og[5])
    cv.p(bx, 4, yl[5])
    cv.p(bx + 1, 4, wh[6])
    cv.p(bx + 2, 4, yl[4])
    cv.hline(bx, bx + 1, 5, yl[4])


def _paint_overlay_red_stool(cv: Canvas, sx0: int, sy0: int, *, tucked: bool = False) -> None:
    """Paint 7px-wide molded red Korean plastic stool on transparent background (dark0-safe)."""
    rd = R["red"]
    og = R["orange"]
    asp = R["asphalt"]

    sx1 = sx0 + 6
    leg_top = sy0 + 4
    leg_bot = min(30, sy0 + 8)

    # Contact shadow directly under the 4 plastic feet (no wide opaque background block!)
    cv.hline(sx0, sx0 + 1, min(30, leg_bot), asp[0])
    cv.hline(sx1 - 1, sx1, min(30, leg_bot), asp[0])

    # 4 Splayed Molded Red Plastic Legs + Side Arch Skirt
    cv.vline(sx0, leg_top, leg_bot, rd[3])
    cv.vline(sx0 + 1, leg_top, leg_bot - 1, rd[2])
    cv.vline(sx1 - 1, leg_top, leg_bot - 1, rd[2])
    cv.vline(sx1, leg_top, leg_bot, rd[0])
    # Rear inner legs peeking under arch (rd[1] avoids interior dark0 spike while keeping crisp depth)
    cv.vline(sx0 + 2, leg_top + 1, leg_bot - 1, rd[1])
    cv.vline(sx1 - 2, leg_top + 1, leg_bot - 1, rd[1])
    cv.hline(sx0 + 1, sx1 - 1, leg_top, rd[1])

    # 3/4 Top Molded Square Seat Plane (sy0..sy0+3)
    cv.hline(sx0 + 1, sx1 - 1, sy0, rd[1])
    cv.rect(sx0 + 1, sy0 + 1, sx1 - 1, sy0 + 2, rd[4])
    cv.p(sx0, sy0 + 1, rd[2])
    cv.p(sx1, sy0 + 1, rd[0])
    cv.p(sx0, sy0 + 2, rd[3])
    cv.p(sx1, sy0 + 2, rd[0])

    if tucked:
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, rd[3])
        cv.hline(sx0 + 1, sx0 + 3, sy0 + 2, rd[5])
    else:
        cv.hline(sx0 + 1, sx0 + 3, sy0 + 1, rd[5])
        cv.p(sx0 + 1, sy0 + 2, rd[5])

    cv.hline(sx0 + 1, sx1 - 1, sy0 + 3, og[4] if not tucked else rd[5])
    cv.p(sx0, sy0 + 3, rd[3])
    cv.p(sx1, sy0 + 3, rd[1])
    # Central finger-carry slot hole
    cv.p(sx0 + 3, sy0 + 2, rd[1])


def build_ov_odeng() -> Canvas:
    """mc-poj2-ov-odeng.png (16x32, upper): Steaming odeng pot + red tteokbokki pan
    + warm hanging tungsten bulb + red plastic stool. ZERO opaque background outside features!
    """
    cv = Canvas(16, 32, CLEAR)
    st = R["steel"]
    yl = R["yellow"]
    cr = R["cream"]
    cd = R["cedar"]
    rd = R["red"]
    og = R["orange"]
    gn = R["green"]
    wh = R["white"]

    _paint_overlay_bulb(cv, bx=7)

    # Hanging stainless broth ladle (x=1..2, y=4..7)
    cv.vline(2, 4, 6, st[4])
    cv.hline(1, 2, 7, st[5])

    # A) Steaming Odeng Broth Vat (x=1..7, y=11..14)
    cv.rect(1, 12, 7, 14, yl[2])
    cv.hline(1, 7, 12, st[2])
    cv.vline(1, 12, 14, st[2])
    cv.vline(7, 12, 14, st[2])
    cv.vline(4, 12, 14, st[4])
    for ox in (2, 3, 5, 6):
        cv.p(ox, 13, cr[5] if ox % 2 == 0 else yl[4])
        cv.p(ox, 14, cd[5] if ox in (2, 5) else cr[4])
        if ox in (2, 5, 6):
            cv.p(ox, 11, cd[6])

    # B) Simmering Bright Red Tteokbokki Pan (x=9..14, y=12..14)
    cv.rect(9, 12, 14, 14, rd[2])
    cv.hline(9, 14, 12, st[2])
    cv.vline(9, 12, 14, st[2])
    cv.vline(14, 12, 14, st[2])
    cv.p(10, 13, og[5])
    cv.p(11, 13, cr[5])
    cv.p(12, 13, gn[4])
    cv.p(13, 13, rd[4])
    cv.p(10, 14, rd[4])
    cv.p(11, 14, og[5])
    cv.p(12, 14, cr[5])
    cv.p(13, 14, og[4])

    # Steam curls rising above hot broth & tteokbokki
    for sx, sy, sc in [
        (3, 10, cr[5]),
        (2, 9, wh[5]),
        (3, 7, cr[3]),
        (5, 10, cr[4]),
        (11, 10, cr[5]),
        (12, 9, cr[4]),
    ]:
        cv.p(sx, sy, sc)

    # Red plastic stool tucked beneath counter ledge (x=5..11, y=20..28)
    _paint_overlay_red_stool(cv, sx0=5, sy0=20, tucked=True)

    return cv


def build_ov_grill() -> Canvas:
    """mc-poj2-ov-grill.png (16x32, upper): Sizzling cast-iron griddle & golden tempura
    + green soju bottles & bowls + warm bulb. ZERO opaque background outside features!
    """
    cv = Canvas(16, 32, CLEAR)
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    cd = R["cedar"]
    cr = R["cream"]
    gn = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]

    _paint_overlay_bulb(cv, bx=6)

    # Back-shelf stacked white dishes (x=1..3, y=6..7) & grill tongs (x=9, y=5..7)
    cv.hline(1, 3, 6, cw[4])
    cv.hline(1, 3, 7, wh[5])
    cv.vline(9, 5, 7, st[4])

    # A) Sizzling Cast-Iron Griddle & Golden Tempura Rack (x=1..8, y=11..14)
    cv.rect(1, 12, 8, 14, ib[1])
    cv.hline(1, 8, 11, st[3])
    cv.vline(1, 12, 14, ib[2])
    cv.vline(8, 12, 14, st[2])
    cv.rect(5, 12, 7, 14, kr[2])
    cv.p(2, 11, yl[4])
    cv.p(3, 11, cd[6])
    cv.p(2, 12, og[5])
    cv.p(3, 12, yl[5])
    cv.p(4, 12, cd[5])
    cv.p(2, 13, cd[5])
    cv.p(3, 13, og[4])
    cv.p(4, 13, st[5])
    cv.p(5, 12, og[4])
    cv.p(6, 12, yl[5])
    cv.p(5, 13, cd[5])
    cv.p(6, 13, gn[4])
    cv.p(7, 13, og[5])
    cv.p(6, 14, cr[5])
    cv.p(5, 9, cr[4])
    cv.p(6, 10, wh[5])

    # B) Upright Green Soju Bottles & White Serving Bowls (x=9..14, y=8..14)
    for bx in (11, 13):
        cv.p(bx, 8, gn[5])
        cv.p(bx, 9, gn[4])
        cv.p(bx, 10, gn[4])
        cv.p(bx + 1, 10, gn[2])
        cv.p(bx, 11, cr[5])
        cv.p(bx + 1, 11, gn[3])
        cv.p(bx, 12, gn[3])
        cv.p(bx + 1, 12, gn[1])
    cv.hline(9, 10, 12, wh[6])
    cv.hline(9, 10, 13, cw[4])
    cv.hline(9, 10, 14, wh[5])
    cv.p(12, 14, gl[5])

    return cv


def build_ov_curtain() -> Canvas:
    """mc-poj2-ov-curtain.png (16x32, upper): Glossy clear vinyl wind sheet (x=1..14, y=1..14)
    + 3 blank wooden menu slats + red stool outside (x=5..11, y=22..30).
    ZERO opaque background outside vinyl sheet and stool!
    """
    cv = Canvas(16, 32, CLEAR)
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    cd = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    gl = R["glass"]
    cw = R["coolwhite"]
    st = R["steel"]

    # Heat-welded clear vinyl wind sheet frame (x=1..14, y=1..14; x=0,15 & y=0,15..31 CLEAR!)
    cv.vline(1, 1, 13, gl[3])
    cv.vline(14, 1, 13, ch[3])
    for x in range(1, 15):
        cv.p(x, 1, wd[3] if 2 <= x <= 13 else og[2])
        cv.p(x, 14, st[5] if x in (3, 8, 12) else st[4])

    # Warm diffused amber glow refracting through glossy vinyl sheet (x=2..13, y=2..13)
    for y in range(2, 14):
        for x in range(2, 14):
            dist = math.hypot((x - 7.5) * 0.80, (y - 4.5) * 0.85)
            if dist < 2.3:
                tone = yl[4]
            elif dist < 4.2:
                tone = og[5]
            elif dist < 6.0:
                tone = ch[6]
            elif dist < 7.8:
                tone = ch[4]
            else:
                tone = ch[3] if y < 12 else ch[2]
            cv.p(x, y, tone)

    cv.hline(2, 13, 11, ch[3])
    cv.hline(2, 13, 12, ch[2])
    cv.hline(2, 13, 13, gl[3])
    cv.vline(5, 9, 11, ch[2])
    cv.p(5, 8, ch[3])

    # 3 Blank Hanging Wooden Menu Slats ('안주 나무패', ZERO text/numerals!)
    for mx in (3, 7, 11):
        cv.p(mx, 2, wd[1])
        cv.p(mx + 1, 2, wd[2])
        cv.vline(mx, 3, 7, cr[5])
        cv.vline(mx + 1, 3, 7, cd[5])
        cv.p(mx, 7, cd[5])
        cv.p(mx + 1, 7, wd[3])

    # Crisp diagonal glassy specular vinyl reflections
    for vx, vy, vc in [
        (2, 6, gl[5]),
        (3, 5, cw[5]),
        (2, 10, gl[4]),
        (3, 9, gl[5]),
        (4, 8, cw[5]),
        (9, 12, gl[4]),
        (10, 11, gl[5]),
        (11, 10, cw[5]),
        (12, 9, cr[6]),
        (13, 8, gl[5]),
    ]:
        cv.p(vx, vy, vc)

    # Red plastic street stool positioned outside vinyl bay (x=5..11, y=22..30)
    _paint_overlay_red_stool(cv, sx0=5, sy0=22, tucked=False)

    return cv


def build_ov_crate() -> Canvas:
    """mc-poj2-ov-crate.png (16x32, upper): Rolled/tied-back clear & orange side vinyl flap
    (x=6..10, y=1..11) + stacked blue & green beverage/soju bottle crates (x=7..14, y=19..30).
    ZERO opaque background outside features!
    """
    cv = Canvas(16, 32, CLEAR)
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    cr = R["cream"]
    wd = R["wood"]
    gn = R["green"]
    bl = R["blue"]
    nv = R["navy"]

    # Countertop green soju bottle inside right corner (x=3..4, y=9..13)
    cv.p(3, 9, gn[5])
    cv.p(3, 10, gn[4])
    cv.p(3, 11, cr[5])
    cv.p(4, 11, gn[2])
    cv.p(3, 12, gn[3])
    cv.p(4, 12, gn[1])

    # 1) Rolled / Tied-Back Clear & Orange Vinyl Side Flap (x=6..10, y=1..11)
    for y in range(1, 12):
        cv.p(6, y, rd[1])
        cv.p(7, y, gl[4] if y % 2 == 0 else cr[3])
        cv.p(8, y, gl[5] if y < 6 else og[3])
        cv.p(9, y, og[2])
    cv.hline(6, 10, 6, cr[4])
    cv.hline(6, 10, 7, wd[2])

    # 2) Upper Blue Molded Plastic Bottle Crate (x=7..14, y=19..24)
    cv.hline(8, 13, 19, nv[1])
    cv.rect(8, 20, 13, 21, nv[2])
    cv.vline(7, 20, 24, bl[3])
    cv.vline(14, 20, 24, nv[1])
    for bx, bc in [(8, gn[5]), (10, gn[4]), (12, og[4])]:
        cv.p(bx, 20, bc)
        cv.p(bx + 1, 21, gn[3])
    cv.hline(8, 13, 22, bl[4])
    cv.hline(8, 13, 23, bl[3])
    cv.hline(10, 11, 23, nv[1])
    cv.hline(8, 13, 24, bl[2])

    # 3) Lower Emerald-Green Stacked Bottle Crate (x=7..14, y=25..30)
    cv.hline(7, 14, 25, gn[1])
    cv.vline(7, 25, 29, gn[3])
    cv.vline(14, 25, 29, gn[1])
    cv.rect(8, 26, 13, 28, gn[2])
    cv.hline(8, 13, 26, gn[3])
    cv.hline(10, 11, 27, gn[1])
    cv.hline(8, 13, 29, gn[1])
    cv.hline(7, 8, 30, gn[1])
    cv.hline(13, 14, 30, gn[1])

    return cv


# ==============================================================================
# PART REGISTRY & 3 TRUE 2-LAYER COMPOUND RECIPES
# ==============================================================================

PART_SPECS: list[tuple[str, str, str, Any, tuple[int, int], bool]] = [
    # (part_id, layer, role, builder_fn, expected_size_px, grounded_base)
    ("mc-poj2-roof-l", "lower", "roof_left", build_roof_l, (16, 16), False),
    ("mc-poj2-roof-mA", "lower", "roof_mid", build_roof_mA, (16, 16), False),
    ("mc-poj2-roof-mB", "lower", "roof_mid", build_roof_mB, (16, 16), False),
    ("mc-poj2-roof-r", "lower", "roof_right", build_roof_r, (16, 16), False),
    ("mc-poj2-bay-l", "lower", "wall_left", build_bay_l, (16, 32), True),
    ("mc-poj2-bay-mA", "lower", "wall_mid", build_bay_mA, (16, 32), True),
    ("mc-poj2-bay-mB", "lower", "wall_mid", build_bay_mB, (16, 32), True),
    ("mc-poj2-bay-r", "lower", "wall_right", build_bay_r, (16, 32), True),
    ("mc-poj2-ov-odeng", "upper", "prop_addon", build_ov_odeng, (16, 32), False),
    ("mc-poj2-ov-grill", "upper", "prop_addon", build_ov_grill, (16, 32), False),
    ("mc-poj2-ov-curtain", "upper", "window", build_ov_curtain, (16, 32), False),
    ("mc-poj2-ov-crate", "upper", "prop_addon", build_ov_crate, (16, 32), False),
]

COMPOUND_RECIPES: list[dict[str, Any]] = [
    {
        "slug": "cart-3x3",
        "id": "mc-poj2-cart-3x3",
        "name": "조립식 2-Layer 한국 소형 포장마차 (3×3)",
        "width": 3,
        "height": 3,
        "tier": "small",
        "cat": "commercial",
        "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
        "lower_stamps": [
            {"part": "mc-poj2-roof-l", "x": 0, "y": 0},
            {"part": "mc-poj2-roof-mA", "x": 1, "y": 0},
            {"part": "mc-poj2-roof-r", "x": 2, "y": 0},
            {"part": "mc-poj2-bay-l", "x": 0, "y": 1},
            {"part": "mc-poj2-bay-mA", "x": 1, "y": 1},
            {"part": "mc-poj2-bay-r", "x": 2, "y": 1},
        ],
        "upper_stamps": [
            {"part": "mc-poj2-ov-odeng", "x": 1, "y": 1},
            {"part": "mc-poj2-ov-crate", "x": 2, "y": 1},
        ],
    },
    {
        "slug": "stall-4x3",
        "id": "mc-poj2-stall-4x3",
        "name": "조립식 2-Layer 한국 표준 포장마차 (4×3)",
        "width": 4,
        "height": 3,
        "tier": "small",
        "cat": "commercial",
        "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
        "lower_stamps": [
            {"part": "mc-poj2-roof-l", "x": 0, "y": 0},
            {"part": "mc-poj2-roof-mA", "x": 1, "y": 0},
            {"part": "mc-poj2-roof-mB", "x": 2, "y": 0},
            {"part": "mc-poj2-roof-r", "x": 3, "y": 0},
            {"part": "mc-poj2-bay-l", "x": 0, "y": 1},
            {"part": "mc-poj2-bay-mA", "x": 1, "y": 1},
            {"part": "mc-poj2-bay-mB", "x": 2, "y": 1},
            {"part": "mc-poj2-bay-r", "x": 3, "y": 1},
        ],
        "upper_stamps": [
            {"part": "mc-poj2-ov-odeng", "x": 1, "y": 1},
            {"part": "mc-poj2-ov-grill", "x": 2, "y": 1},
            {"part": "mc-poj2-ov-crate", "x": 3, "y": 1},
        ],
    },
    {
        "slug": "row-6x3",
        "id": "mc-poj2-row-6x3",
        "name": "조립식 2-Layer 한국 대형 야시장 포장마차 (6×3)",
        "width": 6,
        "height": 3,
        "tier": "medium",
        "cat": "commercial",
        "door": {"dx": 2, "dy": 2, "w": 2, "h": 1},
        "lower_stamps": [
            {"part": "mc-poj2-roof-l", "x": 0, "y": 0},
            {"part": "mc-poj2-roof-mA", "x": 1, "y": 0},
            {"part": "mc-poj2-roof-mB", "x": 2, "y": 0},
            {"part": "mc-poj2-roof-mA", "x": 3, "y": 0},
            {"part": "mc-poj2-roof-mB", "x": 4, "y": 0},
            {"part": "mc-poj2-roof-r", "x": 5, "y": 0},
            {"part": "mc-poj2-bay-l", "x": 0, "y": 1},
            {"part": "mc-poj2-bay-mA", "x": 1, "y": 1},
            {"part": "mc-poj2-bay-mB", "x": 2, "y": 1},
            {"part": "mc-poj2-bay-mA", "x": 3, "y": 1},
            {"part": "mc-poj2-bay-mB", "x": 4, "y": 1},
            {"part": "mc-poj2-bay-r", "x": 5, "y": 1},
        ],
        "upper_stamps": [
            {"part": "mc-poj2-ov-odeng", "x": 1, "y": 1},
            {"part": "mc-poj2-ov-grill", "x": 2, "y": 1},
            {"part": "mc-poj2-ov-curtain", "x": 3, "y": 1},
            {"part": "mc-poj2-ov-odeng", "x": 4, "y": 1},
            {"part": "mc-poj2-ov-crate", "x": 5, "y": 1},
        ],
    },
]


# ==============================================================================
# STRICT MECHANICAL, VERTICAL-ROOF-EDGE, SEAM & 2-LAYER PIXELDIFF QA
# ==============================================================================


def compute_bot_lum(im: Image.Image, rows: int = 4) -> tuple[int, float]:
    arr = np.asarray(im.convert("RGBA"))
    lum = luminance_map(arr)
    band_alpha = arr[arr.shape[0] - rows :, :, 3] == 255
    cnt = int(band_alpha.sum())
    if cnt == 0:
        return 0, 999.0
    return cnt, float(lum[arr.shape[0] - rows :, :][band_alpha].mean())


def verify_vertical_roof_edges(roof_l: Image.Image, roof_r: Image.Image) -> None:
    """Strictly forbid `／───＼` inward trapezoid roof slants:
    - Top 2 rows (y=1..2) have a 2px rounded corner bevel ONLY (`left_x` = 3, 2; `right_x` = 12, 13).
    - All 12 canopy + valance rows (y=3..14) MUST have 100% straight vertical side edges
      (`left_x == 1` on roof-l, `right_x == 14` on roof-r — zero diagonal drift!).
    """
    al = np.asarray(roof_l.convert("RGBA"))[:, :, 3] == 255
    ar = np.asarray(roof_r.convert("RGBA"))[:, :, 3] == 255

    left_xs = {y: int(np.where(al[y])[0].min()) for y in range(1, 15)}
    right_xs = {y: int(np.where(ar[y])[0].max()) for y in range(1, 15)}

    assert left_xs[1] == 3 and left_xs[2] == 2, f"roof-l top bevel mismatch: {left_xs}"
    assert right_xs[1] == 12 and right_xs[2] == 13, f"roof-r top bevel mismatch: {right_xs}"
    for y in range(3, 15):
        assert left_xs[y] == 1, f"Diagonal slant on roof-l row y={y}: left_x={left_xs[y]} != 1"
        assert right_xs[y] == 14, f"Diagonal slant on roof-r row y={y}: right_x={right_xs[y]} != 14"


def verify_overlay_transparency(im: Image.Image, pid: str) -> None:
    """Ensure every 16x16 sub-cell of an `upper` overlay has transparent background outside feature."""
    arr = np.asarray(im.convert("RGBA"))
    th, tw = arr.shape[0] // TILE_SIZE, arr.shape[1] // TILE_SIZE
    # Outer perimeter column x=0 and x=w-1 or top row y=0 must be transparent
    assert int((arr[:, 0, 3] == 255).sum()) == 0, f"{pid}: x=0 must be transparent"
    assert int((arr[:, -1, 3] == 255).sum()) == 0, f"{pid}: x=W-1 must be transparent"
    for cy in range(th):
        for cx in range(tw):
            cell_a = arr[cy * 16 : (cy + 1) * 16, cx * 16 : (cx + 1) * 16, 3]
            op = int((cell_a == 255).sum())
            assert op < 256, f"{pid} cell ({cx},{cy}) is 100% opaque (opaque background present!)"


def verify_horizontal_seam(
    left_im: Image.Image,
    right_im: Image.Image,
    pair_label: str,
    *,
    max_mean_rgb_diff: float = 20.0,
) -> dict[str, float | int]:
    la = np.asarray(left_im.convert("RGBA"))
    ra = np.asarray(right_im.convert("RGBA"))
    assert la.shape[0] == ra.shape[0], f"{pair_label}: height mismatch"
    col_l = la[:, -1, :]
    col_r = ra[:, 0, :]
    alpha_mismatches = int((col_l[:, 3] != col_r[:, 3]).sum())
    assert alpha_mismatches == 0, f"Seam alpha mismatch on {pair_label}: {alpha_mismatches} rows"
    both_op = (col_l[:, 3] == 255) & (col_r[:, 3] == 255)
    diffs = np.abs(col_l[both_op, :3].astype(np.float32) - col_r[both_op, :3].astype(np.float32))
    mean_diff = float(diffs.mean()) if diffs.size else 0.0
    max_diff = float(diffs.max()) if diffs.size else 0.0
    assert mean_diff <= max_mean_rgb_diff, f"Seam RGB jump on {pair_label}: {mean_diff:.2f}"
    return {
        "alphaMismatches": alpha_mismatches,
        "meanRgbDiff": round(mean_diff, 2),
        "maxRgbDiff": round(max_diff, 1),
    }


def verify_vertical_join(roof_im: Image.Image, bay_im: Image.Image, label: str) -> None:
    ra = np.asarray(roof_im.convert("RGBA"))
    ba = np.asarray(bay_im.convert("RGBA"))
    uncovered = int(((ba[0, :, 3] == 255) & ~(ra[-1, :, 3] == 255)).sum())
    assert uncovered == 0, f"Vertical pinhole gap on {label}: {uncovered} px uncovered"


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

    # Intern 16x16 lower & upper cells into deduplicated 2-Layer TileAtlas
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

    _, lum4_lo = compute_bot_lum(lower_im, rows=4)
    _, lum4_fl = compute_bot_lum(flat_im, rows=4)
    assert lum4_lo <= 95.0 and lum4_fl <= 95.0, f"{slug}: botLum4 > 95 ({lum4_lo:.1f}, {lum4_fl:.1f})"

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
        "botLum4Lower": round(lum4_lo, 2),
        "botLum4Flat": round(lum4_fl, 2),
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
                "note": "매대 정면 접객구",
            }
        ],
        "access": [{"dx": d["dx"] + d["w"] // 2, "dy": d["dy"] + 1}],
    }
    return entry, {"lower": lower_im, "upper": upper_im, "flat": flat_im}


# ==============================================================================
# 4x QA SHEETS (sheet_parts_4x.png & sheet_assembled_4x.png — ZERO TEXT!)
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


def build_sheet_parts_4x(part_imgs: dict[str, Image.Image]) -> None:
    """Render all 12 parts separated into LOWER intact parts vs UPPER transparent overlays (4x)."""
    tl = R["tile"]
    kw = R["kawara"]
    og = R["orange"]
    gl = R["glass"]

    w1, h1 = 196, 134
    bg = Canvas(w1, h1, tl[0])
    for y in range(h1):
        tone = tl[0] if y < 82 else kw[1]
        bg.hline(0, w1 - 1, y, tone)
    # Divider separating LOWER structural group (top) from UPPER overlay group (bottom)
    bg.hline(8, w1 - 9, 82, kw[3])

    im1x = bg.to_image()

    # Row 1 (y=10): 4 LOWER Roof Parts (16x16) + 1px-exploded 4-part roof strip proving vertical edges!
    roof_ids = ["mc-poj2-roof-l", "mc-poj2-roof-mA", "mc-poj2-roof-mB", "mc-poj2-roof-r"]
    for i, pid in enumerate(roof_ids):
        sx, sy = 10 + i * 24, 10
        im = part_imgs[pid]
        _draw_checker_slot(im1x, sx, sy, im.width, im.height, border_c=tl[4], pip_c=og[4])
        im1x.alpha_composite(im, (sx, sy))

    for i, pid in enumerate(roof_ids):
        im1x.alpha_composite(part_imgs[pid], (116 + i * 17, 10))

    # Row 2 (y=38): 4 LOWER Intact Counter Bay Parts (16x32)
    lower_bays = ["mc-poj2-bay-l", "mc-poj2-bay-mA", "mc-poj2-bay-mB", "mc-poj2-bay-r"]
    for i, pid in enumerate(lower_bays):
        sx, sy = 10 + i * 46, 38
        im = part_imgs[pid]
        _draw_checker_slot(im1x, sx, sy, im.width, im.height, border_c=tl[4], pip_c=og[4])
        im1x.alpha_composite(im, (sx, sy))

    # Row 3 (y=92): 4 UPPER Transparent Feature Overlays (16x32) on checker frames!
    upper_ovs = ["mc-poj2-ov-odeng", "mc-poj2-ov-grill", "mc-poj2-ov-curtain", "mc-poj2-ov-crate"]
    for i, pid in enumerate(upper_ovs):
        sx, sy = 10 + i * 46, 92
        im = part_imgs[pid]
        _draw_checker_slot(im1x, sx, sy, im.width, im.height, border_c=gl[4], pip_c=gl[5])
        im1x.alpha_composite(im, (sx, sy))

    sheet4x = im1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PARTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_PARTS_PATH)


def build_sheet_assembled_4x(compounds: dict[str, dict[str, Image.Image]]) -> None:
    """Render cart-3x3, stall-4x3, and row-6x3 on a nighttime Seoul street scene (top)
    + true 2-Layer `lower.png` | `upper.png` separation showcase strip below (4x, zero text!).
    """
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

    w1, h1 = 264, 166
    bg = Canvas(w1, h1, tl[0])

    # Top Band (y=0..95): Nighttime Seoul Sidewalk & Asphalt Street Scene
    for y in range(24):
        bg.hline(0, w1 - 1, y, tl[0] if y < 12 else kw[1])
    for y in range(24, 47):
        for x in range(w1):
            h = hhash(x, y, period=32, salt=51)
            tone = pv[2] if h < 165 else pv[1]
            if x % 16 == 0 or y in (24, 35):
                tone = pv[1]
            bg.p(x, y, tone)
    for x in range(w1):
        joint = (x % 24) == 0
        bg.p(x, 47, c[2] if joint else ln[2])
        bg.p(x, 48, pv[1] if joint else pv[2])
        bg.p(x, 49, asp[0])
    for y in range(50, 96):
        for x in range(w1):
            h = hhash(x, y, period=64, salt=83)
            tone = asp[1] if h < 145 else (tm[0] if h < 212 else tm[1])
            bg.p(x, y, tone)
    for x in range(12, w1 - 12):
        if (x % 36) < 18:
            bg.p(x, 86, ln[1])
            bg.p(x, 87, tm[3])

    # Bottom Band (y=96..165): 2-Layer `lower` (left) + `upper` (right) split inspection deck
    bg.hline(0, w1 - 1, 96, kw[3])
    for y in range(97, h1):
        bg.hline(0, w1 - 1, y, tl[0])

    placements = [
        ("cart-3x3", 12, 22),
        ("stall-4x3", 74, 22),
        ("row-6x3", 152, 22),
    ]

    for slug, sx, sy in placements:
        sw, sh = compounds[slug]["flat"].size
        cx = sx + sw * 0.5
        rx = sw * 0.46
        for gy in range(sy + sh - 2, sy + sh + 11):
            for gx in range(sx + 2, sx + sw - 2):
                dx = (gx - cx) / rx
                dy = (gy - (sy + sh + 3.0)) / 8.0
                d2 = dx * dx + dy * dy
                if d2 < 0.42 and (gx + gy) % 2 == 0:
                    bg.p(gx, gy, og[0])
                elif d2 < 0.85 and (gx + gy) % 3 == 0:
                    bg.p(gx, gy, rd[0])

    im1x = bg.to_image()
    for slug, sx, sy in placements:
        im1x.alpha_composite(compounds[slug]["flat"], (sx, sy))

    # Bottom 2-Layer Proof Strip: show `stall-4x3` lower (64x48) + `stall-4x3` upper (64x48)
    # and `row-6x3` upper (96x48) on crisp checker frames!
    layer_slots = [
        (compounds["stall-4x3"]["lower"], 12, 108, tl[4], og[4]),
        (compounds["stall-4x3"]["upper"], 86, 108, gl[4], gl[5]),
        (compounds["row-6x3"]["upper"], 156, 108, gl[4], gl[5]),
    ]
    for lim, lx, ly, bcol, pcol in layer_slots:
        _draw_checker_slot(im1x, lx, ly, lim.width, lim.height, border_c=bcol, pip_c=pcol)
        im1x.alpha_composite(lim, (lx, ly))

    sheet4x = im1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_ASSEMBLED_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_ASSEMBLED_PATH)


def main() -> None:
    pal: LoadedPalette = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    part_imgs: dict[str, Image.Image] = {}
    part_records: list[dict[str, Any]] = []

    print("=== 1. VERIFYING 12 BUILDING-GEN-V2 POJANGMACHA PARTS (8 LOWER + 4 UPPER) ===")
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
            cnt4, lum4 = compute_bot_lum(im, rows=4)
            cnt2, lum2 = compute_bot_lum(im, rows=2)
            assert cnt2 >= 8 and lum4 <= 95.0 and lum2 <= 95.0, (
                f"{pid}: ungrounded base lum4={lum4:.1f} lum2={lum2:.1f}"
            )
            bot_lum4 = round(lum4, 2)
            bot_str = f"botLum4={lum4:4.1f} botLum2={lum2:4.1f}"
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

    # Strict vertical-edge check (ZERO `／───＼` trapezoid roof slant!)
    verify_vertical_roof_edges(part_imgs["mc-poj2-roof-l"], part_imgs["mc-poj2-roof-r"])
    print("[PASS] Vertical roof edge check: 2px top bevel ONLY (y=1..2), 0px diagonal slant across y=3..14!")

    # Variant distinctness checks
    diff_roof = int((np.asarray(part_imgs["mc-poj2-roof-mA"]) != np.asarray(part_imgs["mc-poj2-roof-mB"])).any(axis=-1).sum())
    diff_bay = int((np.asarray(part_imgs["mc-poj2-bay-mA"]) != np.asarray(part_imgs["mc-poj2-bay-mB"])).any(axis=-1).sum())
    diff_ov = int((np.asarray(part_imgs["mc-poj2-ov-odeng"]) != np.asarray(part_imgs["mc-poj2-ov-grill"])).any(axis=-1).sum())
    assert diff_roof >= 24 and diff_bay >= 40 and diff_ov >= 80
    print(f"[PASS] Distinctness: roof mA!=mB ({diff_roof}px), bay mA!=mB ({diff_bay}px), ov odeng!=grill ({diff_ov}px)")

    print("\n=== 2. VERIFYING HORIZONTAL & VERTICAL SEAMS ON LOWER BASE ===")
    roof_pairs = [
        ("mc-poj2-roof-l", "mc-poj2-roof-mA"),
        ("mc-poj2-roof-l", "mc-poj2-roof-mB"),
        ("mc-poj2-roof-mA", "mc-poj2-roof-mA"),
        ("mc-poj2-roof-mA", "mc-poj2-roof-mB"),
        ("mc-poj2-roof-mB", "mc-poj2-roof-mA"),
        ("mc-poj2-roof-mB", "mc-poj2-roof-mB"),
        ("mc-poj2-roof-mA", "mc-poj2-roof-r"),
        ("mc-poj2-roof-mB", "mc-poj2-roof-r"),
    ]
    for a, b in roof_pairs:
        info = verify_horizontal_seam(part_imgs[a], part_imgs[b], f"{a}->{b}")
        assert info["meanRgbDiff"] == 0.0, f"Expected 0.00 seam diff on {a}->{b}, got {info}"

    bay_lefts = ["mc-poj2-bay-l", "mc-poj2-bay-mA", "mc-poj2-bay-mB"]
    bay_rights = ["mc-poj2-bay-mA", "mc-poj2-bay-mB", "mc-poj2-bay-r"]
    for a in bay_lefts:
        for b in bay_rights:
            info = verify_horizontal_seam(part_imgs[a], part_imgs[b], f"{a}->{b}")
            assert info["meanRgbDiff"] == 0.0, f"Expected 0.00 seam diff on {a}->{b}, got {info}"

    verify_vertical_join(part_imgs["mc-poj2-roof-l"], part_imgs["mc-poj2-bay-l"], "roof-l/bay-l")
    for rm in ("mc-poj2-roof-mA", "mc-poj2-roof-mB"):
        for bm in ("mc-poj2-bay-mA", "mc-poj2-bay-mB"):
            verify_vertical_join(part_imgs[rm], part_imgs[bm], f"{rm}/{bm}")
    verify_vertical_join(part_imgs["mc-poj2-roof-r"], part_imgs["mc-poj2-bay-r"], "roof-r/bay-r")
    print("[PASS] All 8 roof joins + 9 bay joins have alphaMismatch=0, meanRgbDiff=0.00, vertical uncovered=0!")

    print("\n=== 3. COMPILING 3 TRUE 2-LAYER COMPOUNDS (LOWER + UPPER -> FLAT, PIXELDIFF == 0) ===")
    atlas = LayeredTileAtlas()
    compiled_entries: list[dict[str, Any]] = []
    compound_imgs: dict[str, dict[str, Image.Image]] = {}

    for rec in COMPOUND_RECIPES:
        entry, imgs = compile_2layer_compound(rec, part_imgs, atlas, pal)
        compiled_entries.append(entry)
        compound_imgs[rec["slug"]] = imgs
        print(
            f"[2-LAYER] {entry['slug']:12s} {entry['width']}x{entry['height']} "
            f"lowerOnly={entry['lowerOnlyCells']:2d} dual={entry['dualCells']:2d} "
            f"pixelDiff={entry['pixelDiff']} botLum4={entry['botLum4Flat']:4.1f} "
            f"flatSha={entry['flatSha256'][:12]}"
        )

    pack_doc = {
        "schema": "oprn-building-gen-v2-pack/1",
        "packSlug": "pojangmacha-v2",
        "title": "Korean Pojangmacha Modular Stall Kit (True 2-Layer building-gen-v2, Vertical 3/4 Roof Edges)",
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

    build_sheet_parts_4x(part_imgs)
    build_sheet_assembled_4x(compound_imgs)
    print(f"\n[PACK]  {PACK_SPEC_PATH}")
    print(f"[SHEET] {SHEET_PARTS_PATH}")
    print(f"[SHEET] {SHEET_ASSEMBLED_PATH}")


if __name__ == "__main__":
    main()
