#!/usr/bin/env python3
"""Modular ('조립식') Korean Pojangmacha / Street Food Stall Architectural Part Kit.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/building-gen/palettes/fable-city.json with:
- 9 seamlessly assemblable modular parts:
  * 4 Orange Tarp Awning Roof parts (h=1, 16x16):
    mc-poj-roof-l.png, mc-poj-roof-mA.png, mc-poj-roof-mB.png, mc-poj-roof-r.png
  * 5 Stall Front Bay parts (h=2, 16x32):
    mc-poj-bay-l.png, mc-poj-bay-odeng.png, mc-poj-bay-grill.png,
    mc-poj-bay-curtain.png, mc-poj-bay-r.png
- 3 multi-width demonstration stalls composed purely by snapping the 9 modular PNGs
  (ZERO extra pixels painted):
  * cart-3x3.png  (48x48)
  * stall-4x3.png (64x48)
  * row-6x3.png   (96x48)
- 2 4x QA sheets:
  * sheet_parts_4x.png
  * sheet_assembled_4x.png
- Strict mechanical QA: pv=0, av=0, black=0, interior_dark0_ratio <= 0.28,
  mA != mB, odeng != grill, botLum <= 95, and programmatic horizontal/vertical seam verification.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    LoadedPalette,
    luminance_map,
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
OUT_ROOT = ROOT / "tiledata" / "modern-campus" / "pojangmacha-mod"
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
# PART GROUP A — ORANGE TARP AWNING ROOF (h=1 = 16x16, y=0..15)
# Canonical E-W Modular Rhythm (Phase-centered so x=15 and x=0 are IDENTICAL!):
# - 8px rafter & valance-notch period placed at x=4 and x=12 ((x + 4) % 8 == 0)!
#   * Inside a tile: 12 - 4 = 8px.
#   * Across ANY tile seam (x=15 -> x=0): x=13..15 (3px) + x=0..3 (4px) = 7px
#     unbroken tarp panel & scalloped valance flap, with x=15 (xm=3) and x=0 (xm=4)
#     having 0.00 RGB difference across ALL roof combinations!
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

    xm = (x + 4) % 8  # 0 (at x=4, 12) is notch groove; 1..7 is 7px scalloped flap!
    is_center_flap = 5 <= x <= 11  # central flap strictly inside tile (never touches x=0 or x=15)

    if xm == 0:
        # Crisp vertical valance flap seam notch (x=4, 12)
        cv.p(x, 12, rd[1] if right_shade == 0 else rd[0])
        cv.p(x, 13, rd[1] if right_shade == 0 else rd[0])
        cv.p(x, 14, rd[0])
        cv.p(x, 15, ch[1])  # under-eaves stall recess shadow (zero pinholes!)
        return

    if right_shade >= 2:
        c12 = rd[3]
        c13 = rd[2]
        c14 = rd[1]
        c15 = rd[0]
    elif right_shade == 1:
        c12 = og[3]
        c13 = rd[3]
        c14 = rd[2]
        c15 = rd[1]
    else:
        c12 = og[4] if xm in (2, 3, 4, 5) else og[3]
        if warm_glow and is_center_flap and xm in (2, 3, 4, 5, 6):
            # Subtle warm tungsten underside glow shining through central valance belly (x=6..10)!
            c12 = og[5] if xm in (3, 4, 5) else og[4]
            c13 = yl[4] if xm in (3, 4, 5) else og[4]
            c14 = og[3]
        elif is_center_flap:
            # Rich vermilion-orange accent on central flap (x=5..11) vs warm orange on boundary flap
            c13 = rd[4]
            c14 = rd[2]
        else:
            # Boundary-bridging flap (x=13..15 + x=0..3): identical on mA, mB, roof-l(13..15), roof-r(0..3)!
            c13 = og[3]
            c14 = rd[3]
        c15 = rd[1]

    cv.p(x, 12, c12)
    cv.p(x, 13, c13)

    # Rounded scallop bottom contour across xm = 1..7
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
    """Paint one column (y=1..11) of the modular sloped orange tarp roof."""
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]

    xm = (x + 4) % 8  # 0 at x=4, 12 (rafter rib); 7 at x=3, 11 (1px taut highlight left of rib)
    is_rafter = xm == 0
    is_taut_hl = xm == 7
    is_center_panel = 5 <= x <= 11

    # y=1: Ridge cap outline
    cv.p(x, 1, rd[0])

    # y=2: Sunlit ridge pole tarp wrap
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

    # y=3..10: Sloped 3/4 orange-red tarpaulin plane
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
                # Horizontal waterproof tarp heat-weld seam (identical at x=15 and x=0!)
                tone = og[2] if xm in (2, 3, 4, 5) else rd[3]
            elif y == 8:
                tone = og[5] if xm in (2, 3, 4, 5) else og[4]
            elif y == 9:
                tone = rd[4] if is_center_panel else og[3]
            else:
                tone = og[3] if xm in (3, 4) else rd[3]

        # Variant B natural catenary canvas sag + warm underside lantern glow (x=5..10)!
        # The horizontal heat-weld seam at y=7 gently sags by 1px down to y=8 across x=6..9,
        # while a warm tungsten bulb backlight blooms up through the lower canopy!
        if variant == "mB" and right_shade == 0 and 5 <= x <= 10:
            if x in (6, 7, 8, 9):
                if y == 4 and x in (6, 9):
                    tone = og[4]
                elif y == 5 and x in (7, 8):
                    tone = yl[4]  # warm upper canopy glow
                elif y == 6:
                    tone = og[5]
                elif y == 7:
                    # Smoothly replace straight y=7 seam with warm taut glow above sagging seam!
                    tone = yl[4] if x in (7, 8) else og[5]
                elif y == 8:
                    # Heat-weld seam sags 1px lower across x=6..9
                    tone = og[2]
                elif y == 9:
                    tone = yl[4] if x in (7, 8) else og[5]
                elif y == 10:
                    tone = og[4]
            else:
                # x in (5, 10): diagonal sag transition shoulders
                if y == 5:
                    tone = og[3]
                elif y == 7:
                    tone = og[2]
                elif y == 9:
                    tone = og[4]

        # 8px-period internal frame rafter rib (x=4, 12) & taut 1px highlight (x=3, 11)
        if is_rafter:
            tone = rd[2] if (y >= 7 or right_shade > 0) else og[2]
        elif is_taut_hl and right_shade == 0:
            tone = og[5] if y in (3, 4, 5, 8) else og[4]

        cv.p(x, y, tone)

    # y=11: Front eaves horizontal steel support bar & metal tarp grommets (at xm==2 -> x=6, 14)
    if xm == 2 and right_shade < 2:
        cv.p(x, 11, st[5])  # galvanized grommet tie ring
    elif is_rafter:
        cv.p(x, 11, rd[1])
    else:
        cv.p(x, 11, rd[2] if right_shade > 0 else og[2])


def build_roof_mA() -> Canvas:
    """mc-poj-roof-mA.png (16x16): Mid orange tarp awning A (taut ribbed seams + scalloped valance)."""
    cv = Canvas(16, 16, CLEAR)
    for x in range(16):
        _paint_roof_canopy_base_col(cv, x, variant="mA", right_shade=0)
        _paint_roof_valance_col(cv, x, warm_glow=False, right_shade=0)
    return cv


def build_roof_mB() -> Canvas:
    """mc-poj-roof-mB.png (16x16): Mid orange tarp awning B (canvas sag fold + warm underside glow)."""
    cv = Canvas(16, 16, CLEAR)
    for x in range(16):
        _paint_roof_canopy_base_col(cv, x, variant="mB", right_shade=0)
        _paint_roof_valance_col(cv, x, warm_glow=True, right_shade=0)
    return cv


def build_roof_l() -> Canvas:
    """mc-poj-roof-l.png (16x16): Left corner sloped orange tarp + tubular frame end + left valance fold."""
    cv = Canvas(16, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    cw = R["coolwhite"]
    ch = R["cha"]

    # Paint canonical mid-A columns across x=4..15 so x=15 matches mA/mB x=0 with 0.00 diff!
    for x in range(4, 16):
        _paint_roof_canopy_base_col(cv, x, variant="mA", right_shade=0)

    # Left sloped 3/4 canopy edge flaring from ridge (x=5 at y=2) down-left to eaves (x=1 at y=11)
    left_edge_by_y = {
        1: 6,
        2: 5,
        3: 4,
        4: 4,
        5: 3,
        6: 3,
        7: 2,
        8: 2,
        9: 1,
        10: 1,
    }
    for y, xl in left_edge_by_y.items():
        for cx in range(0, xl):
            cv.p(cx, y, CLEAR)
        if y == 1:
            cv.p(5, 1, st[1])
            cv.p(6, 1, rd[0])
        elif y == 2:
            # Exposed left galvanized tubular ridge pole end cap & corner clamp!
            cv.p(4, 2, st[2])
            cv.p(5, 2, cw[5])
            cv.p(6, 2, st[4])
            cv.p(7, 2, og[5])
        else:
            cv.p(xl, y, rd[0])
            cv.p(xl + 1, y, yl[4] if y <= 5 else og[5])
            if xl + 2 <= 4:
                for ix in range(xl + 2, 5):
                    cv.p(ix, y, og[2] if y == 7 else (og[5] if y <= 5 else og[4]))

    # y=11: Left corner tubular eaves frame knuckle at x=1..3 + canonical eaves bar x=4..15
    cv.p(0, 11, CLEAR)
    cv.p(1, 11, st[2])
    cv.p(2, 11, cw[5])
    cv.p(3, 11, st[4])

    # y=12..15: Canonical valance across x=4..15 (notch at 4, 7px flap 5..11, notch at 12, shared half-flap 13..15!)
    for x in range(4, 16):
        _paint_roof_valance_col(cv, x, warm_glow=False, right_shade=0)

    # Left corner valance turn (x=2..3) & 1px outer eaves overhang hem (x=1)
    cv.vline(1, 12, 14, rd[0])
    cv.p(1, 15, CLEAR)  # crisp 1px overhang step outside bay-l's x=2 side wall!
    cv.p(2, 12, og[5])
    cv.p(2, 13, og[4])
    cv.p(2, 14, rd[2])
    cv.p(2, 15, ch[1])
    cv.p(3, 12, og[4])
    cv.p(3, 13, og[3])
    cv.p(3, 14, rd[3])
    cv.p(3, 15, rd[1])

    return cv


def build_roof_r() -> Canvas:
    """mc-poj-roof-r.png (16x16): Right corner sloped orange tarp + deeper right-side shading."""
    cv = Canvas(16, 16, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    ch = R["cha"]

    # x=0..11 seamlessly continues from roof-mA/mB x=15 (x=0 matches x=15 with 0.00 diff!)
    for x in range(0, 12):
        shade = 0 if x <= 4 else (1 if x <= 8 else 2)
        _paint_roof_canopy_base_col(cv, x, variant="mA", right_shade=shade)

    # Right sloped 3/4 canopy edge flaring from ridge (x=10 at y=2) down-right to eaves (x=14 at y=11)
    right_edge_by_y = {
        1: 9,
        2: 10,
        3: 11,
        4: 11,
        5: 12,
        6: 12,
        7: 13,
        8: 13,
        9: 14,
        10: 14,
    }
    for y, xr in right_edge_by_y.items():
        for cx in range(xr + 1, 16):
            cv.p(cx, y, CLEAR)
        if y == 1:
            cv.p(9, 1, rd[0])
            cv.p(10, 1, st[1])
        elif y == 2:
            cv.p(8, 2, og[3])
            cv.p(9, 2, st[4])
            cv.p(10, 2, st[2])
            cv.p(11, 2, st[1])
        else:
            for ix in range(9, xr):
                if ix == 12:
                    cv.p(ix, y, rd[1])
                elif ix == xr - 1:
                    cv.p(ix, y, rd[1])
                else:
                    cv.p(ix, y, rd[2] if y >= 7 else rd[3])
            cv.p(xr, y, rd[0])

    # y=11: Eaves bar x=0..11 + right corner tubular eaves frame knuckle at x=12..14
    cv.p(12, 11, st[4])
    cv.p(13, 11, st[3])
    cv.p(14, 11, st[1])
    cv.p(15, 11, CLEAR)

    # y=12..15: Shared half-flap (x=0..3) + Notch (x=4) + Shaded 7px Flap (x=5..11) + Notch (x=12) + Corner fold (x=13..14)
    for x in range(0, 13):
        shade = 0 if x <= 4 else (1 if x <= 8 else 2)
        _paint_roof_valance_col(cv, x, warm_glow=False, right_shade=shade)

    cv.p(13, 12, rd[2])
    cv.p(13, 13, rd[1])
    cv.p(13, 14, rd[0])
    cv.p(13, 15, ch[1])  # directly over bay-r x=13 outer wall!
    cv.vline(14, 12, 14, rd[0])
    cv.p(14, 15, CLEAR)  # crisp 1px outer eaves overhang step!

    return cv


# ==============================================================================
# PART GROUP B — STALL FRONT BAYS (h=2 = 16x32, y=0..31)
# Shared Vertical Band Architecture (100% locked across all 5 bays!):
# - y=0:      Under-valance deep warm eaves cast shadow (ch[1])
# - y=1..10:  Warm tungsten-lit open interior OR translucent clear vinyl window
# - y=11..15: 3/4 stainless-steel & wood prep counter top deck
# - y=16..17: Continuous fold-out varnished cedar customer drinking ledge
# - y=18:     Crisp dark under-ledge shadow (rd[0])
# - y=19..25: Lower warm cedar-and-orange wooden stall apron (8px-period slats)
# - y=26:     Galvanized steel lower cart chassis bar (st[2])
# - y=27..31: Grounded dark night-street cast & contact shadow (asp[0]/asp[1], botLum <= 95!)
# ==============================================================================


def _paint_common_mid_lower(cv: Canvas, x0: int = 0, x1: int = 15) -> None:
    """Paint continuous counter deck, cedar drinking ledge, wooden apron & street shadow (y=11..31)."""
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

    # 1) 3/4 Brushed Stainless-Steel Counter Deck (y=11..15)
    for x in range(x0, x1 + 1):
        warm_center = 3 <= (x % 16) <= 12
        cv.p(x, 11, st[3] if not warm_center else wd[3])
        cv.p(x, 12, cr[4] if warm_center else st[5])
        cv.p(x, 13, cr[4] if (5 <= (x % 16) <= 10) else st[5])
        cv.p(x, 14, st[4])
        cv.p(x, 15, cr[5] if warm_center else cw[5])  # gleaming front stainless lip

    # 2) Fold-Out Varnished Cedar Customer Drinking Ledge (y=16..17)
    for x in range(x0, x1 + 1):
        xm = (x + 4) % 8
        cv.p(x, 16, cd[5] if xm == 0 else cd[6])
        cv.p(x, 17, wd[3] if xm == 0 else cd[4])

    # 3) Under-Ledge Cast Shadow (y=18)
    cv.hline(x0, x1, 18, rd[0])

    # 4) Lower Warm Cedar / Orange Wooden Stall Apron (y=19..25, 8px-period stiles at x=4, 12!)
    for y in range(19, 26):
        for x in range(x0, x1 + 1):
            xm = (x + 4) % 8
            if xm == 0:
                # Periodic vertical panel stile groove (at x=4 and x=12, matching roof rafters!)
                c_apron = rd[1] if y < 24 else wd[1]
            elif xm == 1:
                # 1px sunlit plank bevel immediately right of groove
                c_apron = og[3] if y < 22 else fl[3]
            elif y == 22:
                # Horizontal mid-apron wooden batten rail
                c_apron = wd[2] if xm == 7 else fl[2]
            elif y == 25:
                c_apron = rd[1]
            else:
                c_apron = fl[3] if (y < 22 and xm in (2, 3, 4)) else (og[2] if y < 22 else rd[2])
            cv.p(x, y, c_apron)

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


def _paint_warm_interior_top(
    cv: Canvas,
    *,
    bulb_cx: float = 7.5,
    bulb_cy: float = 3.2,
    draw_bulb: bool = True,
    x0: int = 0,
    x1: int = 15,
) -> None:
    """Paint y=0..10 warm tungsten-lit interior with radial glow locked to ch[2] at x=0, 15."""
    ch = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    st = R["steel"]

    # y=0: Continuous under-valance eaves shadow
    cv.hline(x0, x1, 0, ch[1])

    for y in range(1, 11):
        for x in range(x0, x1 + 1):
            # Lock seam edges x=0 and x=15 to exact canonical warm interior tones!
            if x in (0, 15):
                c_bg = ch[1] if y in (1, 10) else ch[2]
            else:
                dist = math.hypot((x - bulb_cx) * 0.85, (y - bulb_cy) * 1.05)
                if draw_bulb and dist < 2.2:
                    c_bg = ch[6]
                elif draw_bulb and dist < 3.8:
                    c_bg = ch[5]
                elif dist < 5.6:
                    c_bg = ch[4]
                elif dist < 7.5:
                    c_bg = ch[3]
                else:
                    c_bg = ch[2] if y < 10 else ch[1]
            cv.p(x, y, c_bg)

    # Continuous back wooden prep rail at y=8
    cv.hline(x0, x1, 8, wd[3])

    if draw_bulb:
        bx = int(round(bulb_cx - 0.5))
        # Cord & brass socket (y=1..2)
        cv.p(bx, 1, wd[1])
        cv.hline(bx, bx + 1, 2, st[3])
        # Warm glowing tungsten filament glass bulb (y=3..4)
        cv.p(bx - 1, 3, yl[4])
        cv.p(bx, 3, wh[6])
        cv.p(bx + 1, 3, yl[5])
        cv.p(bx + 2, 3, og[5])
        cv.p(bx - 1, 4, og[5])
        cv.p(bx, 4, yl[5])
        cv.p(bx + 1, 4, wh[6])
        cv.p(bx + 2, 4, yl[4])
        cv.hline(bx, bx + 1, 5, yl[4])


def _paint_red_plastic_stool(cv: Canvas, sx0: int, sy0: int, *, tucked: bool = False) -> None:
    """Paint an iconic 7px-wide molded red Korean street plastic stool in 3/4 top-down view.

    sx0..sx0+6 (7px wide), sy0..sy0+8 (9px tall). Always stays strictly inside [1..14] so
    stools NEVER clip across modular bay seams!
    """
    rd = R["red"]
    og = R["orange"]
    asp = R["asphalt"]

    sx1 = sx0 + 6  # 7px wide

    # Grounded shadow pad around the 4 splayed plastic legs
    cv.hline(max(0, sx0 - 1), min(cv.w - 1, sx1 + 1), min(30, sy0 + 8), asp[0])
    cv.hline(sx0, sx1, min(31, sy0 + 9), asp[0])

    # 4 Splayed Molded Red Plastic Legs + Side Arch Skirt (sy0+4 .. sy0+8)
    leg_top = sy0 + 4
    leg_bot = min(30, sy0 + 8)
    cv.vline(sx0, leg_top, leg_bot, rd[3])          # sunlit front-left leg
    cv.vline(sx0 + 1, leg_top, leg_bot - 1, rd[1])  # inner leg shadow bevel
    cv.vline(sx1 - 1, leg_top, leg_bot - 1, rd[2])  # front-right leg face
    cv.vline(sx1, leg_top, leg_bot, rd[0])          # front-right dark contour
    # Rear inner legs peeking beneath arch (leg_top+1 .. leg_bot-1)
    cv.vline(sx0 + 2, leg_top + 1, leg_bot - 1, rd[0])
    cv.vline(sx1 - 2, leg_top + 1, leg_bot - 1, rd[0])
    # Molded plastic cross-brace apron arch right below seat (sy0+4)
    cv.hline(sx0 + 1, sx1 - 1, leg_top, rd[1])

    # 3/4 Top Molded Square Seat Plane (sy0 .. sy0+3 — crisp 4px visible top face!)
    cv.hline(sx0 + 1, sx1 - 1, sy0, rd[0] if not tucked else rd[1])
    cv.rect(sx0 + 1, sy0 + 1, sx1 - 1, sy0 + 2, rd[4])
    cv.p(sx0, sy0 + 1, rd[2])
    cv.p(sx1, sy0 + 1, rd[0])
    cv.p(sx0, sy0 + 2, rd[3])
    cv.p(sx1, sy0 + 2, rd[0])

    if tucked:
        # Back row of seat softly shaded by overhanging wooden counter ledge
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, rd[3])
        cv.hline(sx0 + 1, sx0 + 3, sy0 + 2, rd[5])
    else:
        # Full top-left sunlit plastic highlight
        cv.hline(sx0 + 1, sx0 + 3, sy0 + 1, rd[5])
        cv.p(sx0 + 1, sy0 + 2, rd[5])

    # Gleaming front molded seat rim (sy0+3)
    cv.hline(sx0 + 1, sx1 - 1, sy0 + 3, og[4] if not tucked else rd[5])
    cv.p(sx0, sy0 + 3, rd[3])
    cv.p(sx1, sy0 + 3, rd[1])

    # Iconic central finger-carry slot hole in center of Korean plastic stool top!
    cv.p(sx0 + 3, sy0 + 2, rd[1])


def build_bay_odeng() -> Canvas:
    """mc-poj-bay-odeng.png (16x32): Odeng broth pot + red tteokbokki pan + bulb + tucked stool."""
    cv = Canvas(16, 32, CLEAR)
    st = R["steel"]
    yl = R["yellow"]
    cr = R["cream"]
    cd = R["cedar"]
    rd = R["red"]
    og = R["orange"]
    gn = R["green"]
    wh = R["white"]

    _paint_warm_interior_top(cv, bulb_cx=7.5, bulb_cy=3.2, draw_bulb=True)
    _paint_common_mid_lower(cv, 0, 15)

    # Hanging stainless broth ladle on left back rail (x=2, y=4..7)
    cv.vline(2, 4, 6, st[4])
    cv.hline(1, 2, 7, st[5])

    # A) Left Recessed Stainless Vat: Steaming Odeng Broth Pot (x=1..7, y=12..14)
    cv.rect(1, 12, 7, 14, yl[2])
    cv.hline(1, 7, 12, st[2])
    cv.vline(1, 12, 14, st[2])
    cv.vline(7, 12, 14, st[2])
    cv.vline(4, 12, 14, st[4])  # broth compartment divider
    # Folded cream/golden fishcake skewers + bamboo skewer tips sticking out at y=11!
    for ox in (2, 3, 5, 6):
        cv.p(ox, 13, cr[5] if ox % 2 == 0 else yl[4])
        cv.p(ox, 14, cd[5] if ox in (2, 5) else cr[4])
        if ox in (2, 5, 6):
            cv.p(ox, 11, cd[6])  # bamboo skewer stick tip

    # B) Right Recessed Vat: Simmering Bright Red Tteokbokki Pan (x=9..14, y=12..14)
    cv.rect(9, 12, 14, 14, rd[2])
    cv.hline(9, 14, 12, st[2])
    cv.vline(9, 12, 14, st[2])
    cv.vline(14, 12, 14, st[2])
    cv.rect(10, 13, 13, 14, rd[3])
    # Plump glazed white-orange cylindrical tteok rice cakes & green scallion speck
    cv.p(10, 13, og[5])
    cv.p(11, 13, cr[5])
    cv.p(12, 13, gn[4])  # green scallion garnish
    cv.p(13, 13, rd[4])
    cv.p(10, 14, rd[4])
    cv.p(11, 14, og[5])
    cv.p(12, 14, cr[5])
    cv.p(13, 14, og[4])

    # Delicate opaque steam curls rising over hot odeng broth & tteokbokki (y=7..10)
    for sx, sy, sc in [
        (3, 10, cr[5]),
        (2, 9, wh[5]),
        (3, 7, cr[3]),
        (5, 10, cr[4]),
        (11, 10, cr[5]),
        (12, 9, cr[4]),
    ]:
        cv.p(sx, sy, sc)

    # Red plastic stool tucked neatly underneath the cedar drinking ledge (x=5..11, y=20..28)
    _paint_red_plastic_stool(cv, sx0=5, sy0=20, tucked=True)

    return cv


def build_bay_grill() -> Canvas:
    """mc-poj-bay-grill.png (16x32): Sizzling dark griddle/tempura + green bottles & bowls + open wooden apron."""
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

    _paint_warm_interior_top(cv, bulb_cx=6.5, bulb_cy=3.2, draw_bulb=True)
    _paint_common_mid_lower(cv, 0, 15)

    # Back-shelf stacked white dishes on left (x=1..3, y=6..7) & hanging grill tongs at x=9 (away from bottles!)
    cv.hline(1, 3, 6, cw[4])
    cv.hline(1, 3, 7, wh[5])
    cv.vline(9, 5, 7, st[4])

    # A) Sizzling Seasoned Cast-Iron Griddle & Crispy Golden Tempura Tray (x=1..8, y=11..14)
    cv.rect(1, 12, 8, 14, ib[1])
    cv.hline(1, 8, 11, st[3])  # raised stainless splash guard rim
    cv.vline(1, 12, 14, ib[2])
    cv.vline(8, 12, 14, st[2])
    # Sizzling dark iron cooking surface (x=5..7) + crispy golden twigim/jeon wire rack (x=2..4)
    cv.rect(5, 12, 7, 14, kr[2])
    cv.p(2, 11, yl[4])
    cv.p(3, 11, cd[6])
    cv.p(2, 12, og[5])
    cv.p(3, 12, yl[5])
    cv.p(4, 12, cd[5])
    cv.p(2, 13, cd[5])
    cv.p(3, 13, og[4])
    cv.p(4, 13, st[5])  # wire mesh glint
    # Sizzling pajeon / skewer items & oil sparkle on dark griddle (x=5..7, y=12..14)
    cv.p(5, 12, og[4])
    cv.p(6, 12, yl[5])
    cv.p(5, 13, cd[5])
    cv.p(6, 13, gn[4])  # scallion pajeon fleck
    cv.p(7, 13, og[5])
    cv.p(6, 14, cr[5])  # hot oil sizzle glint
    cv.p(5, 9, cr[4])   # sizzle wisp
    cv.p(6, 10, wh[5])

    # B) Upright Green Soju Bottles & White Bowls on Right Counter (x=9..14, y=8..14)
    #    Clean dark warm interior behind bottle caps (y=6..8) so emerald bottle silhouettes pop!
    for bx in (11, 13):
        cv.p(bx, 8, gn[5])      # emerald bottle cap glint
        cv.p(bx, 9, gn[4])      # slender bottle neck
        cv.p(bx, 10, gn[4])     # sunlit left shoulder
        cv.p(bx + 1, 10, gn[2]) # shaded right shoulder
        cv.p(bx, 11, cr[5])     # 1px blank label band (ZERO text!)
        cv.p(bx + 1, 11, gn[3])
        cv.p(bx, 12, gn[3])
        cv.p(bx + 1, 12, gn[1])
    # Stacked white melamine serving bowls at x=9..10, y=12..14 + clear soju cup at x=12, y=14
    cv.hline(9, 10, 12, wh[6])
    cv.hline(9, 10, 13, cw[4])
    cv.hline(9, 10, 14, wh[5])
    cv.p(12, 14, gl[5])

    # Heavy rubber swivel caster wheel peeking beneath steel cart chassis at x=3..4, y=26..28
    cv.p(3, 26, st[5])
    cv.p(4, 26, st[3])
    cv.rect(3, 27, 4, 28, kr[2])

    return cv


def build_bay_curtain() -> Canvas:
    """mc-poj-bay-curtain.png (16x32): Translucent vinyl window bay + warm amber glow + blank wooden menu slats + stool outside."""
    cv = Canvas(16, 32, CLEAR)
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    cd = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    gl = R["glass"]
    cw = R["coolwhite"]
    st = R["steel"]

    # Base lower counter, cedar ledge, wooden apron & street shadow (y=11..31)
    _paint_common_mid_lower(cv, 0, 15)

    # y=0: Continuous under-valance eaves shadow
    cv.hline(0, 15, 0, ch[1])

    # Seam columns x=0 and x=15 (y=1..10) match canonical ch[1]/ch[2] + wd[3] shelf join!
    for y in range(1, 11):
        c_edge = ch[1] if y in (1, 10) else ch[2]
        cv.p(0, y, c_edge)
        cv.p(15, y, c_edge)
    cv.p(0, 8, wd[3])
    cv.p(15, 8, wd[3])

    # Translucent Roll-Down Clear Vinyl Wind-Curtain Panel spanning x=1..14, y=1..14!
    # Vertical heat-welded vinyl side hems (x=1, x=14) & bottom snap-button batten on counter (y=14)
    cv.vline(1, 1, 13, gl[3])
    cv.vline(14, 1, 13, ch[3])
    for x in range(1, 15):
        cv.p(x, 1, wd[3] if 2 <= x <= 13 else og[2])  # upper wooden menu rail behind clear vinyl
        cv.p(x, 14, st[5] if x in (3, 8, 12) else st[4])  # steel snap fasteners clamping vinyl to counter

    # Warm Amber Indoor Dining Glow diffused behind clear vinyl (centered near upper lantern height y=4.2!)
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

    # Soft amber-tinted indoor counter/table & diner bottle silhouettes behind vinyl (y=9..13)
    cv.hline(2, 13, 11, ch[3])
    cv.hline(2, 13, 12, ch[2])
    cv.hline(2, 13, 13, gl[3])  # cool translucent plastic lower edge refraction
    cv.vline(5, 9, 11, ch[2])   # indoor bottle silhouette behind vinyl
    cv.p(5, 8, ch[3])

    # 3 Iconic Blank Hanging Wooden Menu Slats ('안주 나무패', ZERO text/numerals!) at y=2..7
    for mx in (3, 7, 11):
        # Dark wooden peg hook on header rail (y=2)
        cv.p(mx, 2, wd[1])
        cv.p(mx + 1, 2, wd[2])
        # Warm hinoki/cedar vertical blank wooden plank (2x5 px, y=3..7) — pure wood bevel, zero text!
        cv.vline(mx, 3, 7, cr[5])
        cv.vline(mx + 1, 3, 7, cd[5])
        cv.p(mx, 7, cd[5])
        cv.p(mx + 1, 7, wd[3])

    # Crisp diagonal glassy specular clear-vinyl reflections across the window sheet!
    vinyl_sheen = [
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
    ]
    for vx, vy, vc in vinyl_sheen:
        cv.p(vx, vy, vc)

    # Red plastic stool positioned outside the vinyl window bay on the street (x=5..11, y=22..30)
    _paint_red_plastic_stool(cv, sx0=5, sy0=22, tucked=False)

    return cv


def build_bay_l() -> Canvas:
    """mc-poj-bay-l.png (16x32): Left steel corner pole + rolled-back vinyl curtain + counter end + red stool."""
    cv = Canvas(16, 32, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    asp = R["asphalt"]
    pv = R["pavement"]

    # Paint right-side interior & counter from x=5..15 so x=15 matches ANY mid bay x=0 pixel-for-pixel!
    _paint_warm_interior_top(cv, bulb_cx=15.5, bulb_cy=3.5, draw_bulb=False, x0=5, x1=15)
    _paint_common_mid_lower(cv, 5, 15)

    # Grounded dark street shadow tapering cleanly on left (x=2..4, y=27..31; x=1 at y=28..30)
    cv.vline(1, 28, 30, asp[1])
    cv.rect(2, 27, 4, 29, asp[0])
    cv.hline(2, 4, 30, asp[1])
    cv.hline(3, 4, 31, pv[0])

    # Left Orange Tarp Side Wall (x=2..4, y=0..26) — sits 1px inside roof-l's x=1 eaves overhang!
    for y in range(0, 27):
        cv.p(2, y, rd[0])  # material-tinted dark burgundy outer contour
        cv.p(3, y, og[2] if y > 2 else rd[2])
        cv.p(4, y, og[3] if (2 < y < 23) else og[2])
    # Small clear vinyl side wind-peek window on left tarp wall (x=3..4, y=4..9)
    cv.rect(3, 4, 4, 9, gl[3])
    cv.p(3, 5, gl[5])
    cv.p(4, 5, cr[4])
    cv.p(4, 7, og[4])
    cv.hline(3, 4, 9, og[1])
    # Bottom steel side frame corner foot at x=3..4, y=26
    cv.hline(3, 4, 26, st[2])

    # Left Galvanized Steel Corner Tent Pole (x=5, y=0..15)
    cv.p(5, 0, st[2])
    for y in range(1, 15):
        cv.p(5, y, cw[4] if y in (3, 4, 9, 10) else st[5])
    cv.p(5, 15, st[3])

    # Translucent Rolled-Back Clear & Orange Vinyl Wind Curtain tied to left pole (x=6..9, y=1..11)
    for y in range(1, 12):
        cv.p(6, y, og[4] if y > 1 else og[3])      # orange vinyl hem roll
        cv.p(7, y, gl[5] if y % 2 == 0 else cw[4]) # translucent clear plastic roll sheen
        cv.p(8, y, cr[4] if y < 8 else gl[4])      # warm indoor light refracting through clear roll
        cv.p(9, y, rd[1])                          # inner edge shadow of rolled curtain
    # Cream canvas tie-back strap cinching the rolled vinyl curtain at y=6..7!
    cv.hline(5, 9, 6, cr[5])
    cv.hline(5, 9, 7, wd[2])

    # Neat stack of white melamine udon bowls on left back shelf (x=11..13, y=6..7)
    cv.hline(11, 13, 6, cw[4])
    cv.hline(11, 13, 7, wh[5])

    # Left end cap of stainless counter (x=5, y=11..15) & jutting cedar drinking ledge end (x=4, y=16..17)
    cv.vline(5, 11, 15, st[3])
    cv.p(4, 16, cd[4])
    cv.p(4, 17, wd[2])
    cv.p(4, 18, rd[0])
    cv.vline(5, 19, 25, rd[0])

    # Red plastic street stool in front of left counter (x=7..13, y=22..30 — 2px clear of right seam!)
    _paint_red_plastic_stool(cv, sx0=7, sy0=22, tucked=False)

    return cv


def build_bay_r() -> Canvas:
    """mc-poj-bay-r.png (16x32): Right steel corner pole + tied-back vinyl flap + stacked bottle crate + counter end."""
    cv = Canvas(16, 32, CLEAR)
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    gl = R["glass"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    gn = R["green"]
    bl = R["blue"]
    nv = R["navy"]
    asp = R["asphalt"]
    pv = R["pavement"]

    # Paint left-side interior & counter from x=0..10 so x=0 matches ANY mid bay x=15 pixel-for-pixel!
    _paint_warm_interior_top(cv, bulb_cx=-0.5, bulb_cy=3.5, draw_bulb=False, x0=0, x1=10)
    _paint_common_mid_lower(cv, 0, 10)

    # Grounded dark street shadow extending under stacked right-side bottle crates (x=11..14, y=27..31)
    cv.rect(11, 27, 14, 29, asp[0])
    cv.hline(11, 14, 30, asp[1])
    cv.hline(11, 13, 31, pv[0])

    # Extra green soju bottle on right back shelf (x=2..3, y=5..7) & counter bottle (x=3..4, y=9..13)
    cv.p(2, 5, gn[5])
    cv.vline(2, 6, 7, gn[3])
    cv.p(3, 7, gn[1])

    cv.p(3, 9, gn[5])
    cv.p(3, 10, gn[4])
    cv.p(3, 11, cr[5])
    cv.p(4, 11, gn[2])
    cv.p(3, 12, gn[3])
    cv.p(4, 12, gn[1])

    # Tied-Back Orange & Translucent Clear Vinyl Wind Flap (x=6..9, y=1..11)
    for y in range(1, 12):
        cv.p(6, y, rd[1])                          # inner fold contour
        cv.p(7, y, gl[4] if y % 2 == 0 else cr[3]) # clear vinyl inner fold catching warm light
        cv.p(8, y, gl[5] if y < 6 else og[3])      # translucent vinyl / orange tarp overlap
        cv.p(9, y, og[2])                          # shaded right side of roll
    # Cream canvas tie-back strap cinching flap to right corner pole (y=6..7)
    cv.hline(6, 10, 6, cr[4])
    cv.hline(6, 10, 7, wd[2])

    # Right Galvanized Steel Corner Tent Pole (x=10, y=0..15)
    cv.p(10, 0, st[1])
    for y in range(1, 15):
        cv.p(10, y, st[4] if y in (3, 4, 9, 10) else st[3])
    cv.p(10, 15, st[2])

    # Shaded Right Orange-Red Tarp Side Wall (x=11..13, y=0..26 — 1px inside roof-r's x=14 overhang!)
    for y in range(0, 27):
        cv.p(11, y, og[2] if y > 2 else rd[2])
        cv.p(12, y, rd[2] if y < 20 else rd[1])
        cv.p(13, y, rd[0])  # dark burgundy outer edge

    # Right end cap of stainless counter (x=10, y=11..15) & cedar drinking ledge end (x=11, y=16..17)
    cv.vline(10, 11, 15, st[2])
    cv.p(11, 16, cd[3])
    cv.p(11, 17, wd[1])
    cv.p(11, 18, rd[0])
    cv.vline(10, 19, 25, rd[0])

    # Stacked Korean Plastic Beverage/Soju Bottle Crates at Right Corner (x=7..14, y=19..29)!
    # 1) Upper Blue Molded Plastic Bottle Crate (x=7..14, y=19..24) in 3/4 view
    cv.hline(8, 13, 19, nv[1])
    cv.rect(8, 20, 13, 21, nv[2])
    cv.vline(7, 20, 24, bl[3])   # sunlit left crate corner rib
    cv.vline(14, 20, 24, nv[0])  # dark right crate edge
    # Green & amber glass bottle caps peeking inside the 3/4 open crate grid (y=20..21)!
    for bx, bc in [(8, gn[5]), (10, gn[4]), (12, og[4])]:
        cv.p(bx, 20, bc)
        cv.p(bx + 1, 21, gn[3])
    # Molded blue crate front wall & hand-grip slot (y=22..24)
    cv.hline(8, 13, 22, bl[4])
    cv.hline(8, 13, 23, bl[3])
    cv.hline(10, 11, 23, nv[1])  # central molded carry handle slot!
    cv.hline(8, 13, 24, bl[2])

    # 2) Lower Emerald-Green Stacked Plastic Bottle Crate (x=7..14, y=25..30)
    cv.hline(7, 14, 25, gn[1])   # crate stacking seam
    cv.vline(7, 25, 29, gn[3])   # sunlit left corner rib
    cv.vline(14, 25, 29, gn[0])  # shaded right corner rib
    cv.rect(8, 26, 13, 28, gn[2])
    cv.hline(8, 13, 26, gn[3])
    cv.hline(10, 11, 27, gn[0])  # lower crate carry handle slot
    cv.hline(8, 13, 29, gn[1])
    # Molded crate corner feet resting firmly in dark street shadow (y=30)
    cv.p(7, 30, gn[1])
    cv.p(8, 30, gn[1])
    cv.hline(9, 12, 30, asp[0])
    cv.p(13, 30, gn[0])
    cv.p(14, 30, asp[0])

    return cv


# ==============================================================================
# PURE MODULAR ASSEMBLY (ZERO EXTRA PIXELS PAINTED!)
# ==============================================================================


def assemble_stall(
    parts: dict[str, Image.Image],
    roof_names: list[str],
    bay_names: list[str],
) -> Image.Image:
    """Snap modular 16x16 roof PNGs and 16x32 bay PNGs onto a pure transparent grid."""
    assert len(roof_names) == len(bay_names), "Roof and bay column counts must match"
    cols = len(roof_names)
    out = Image.new("RGBA", (cols * 16, 48), CLEAR)
    for idx, rname in enumerate(roof_names):
        out.paste(parts[rname], (idx * 16, 0))
    for idx, bname in enumerate(bay_names):
        out.paste(parts[bname], (idx * 16, 16))
    return out


# ==============================================================================
# STRICT MECHANICAL & SEAM QA VERIFICATION
# ==============================================================================


def compute_bot_lum(im: Image.Image, rows: int = 4) -> tuple[int, float]:
    """Compute opaque pixel count and mean luminance over bottom `rows` rows."""
    arr = np.asarray(im.convert("RGBA"))
    lum = luminance_map(arr)
    band_alpha = arr[arr.shape[0] - rows :, :, 3] == 255
    cnt = int(band_alpha.sum())
    if cnt == 0:
        return 0, 999.0
    return cnt, float(lum[arr.shape[0] - rows :, :][band_alpha].mean())


def verify_horizontal_seam(
    left_im: Image.Image,
    right_im: Image.Image,
    pair_label: str,
    *,
    max_mean_rgb_diff: float = 28.0,
) -> dict[str, float | int]:
    """Programmatically verify pixel-level alpha & RGB continuity across x=15 -> x=0."""
    la = np.asarray(left_im.convert("RGBA"))
    ra = np.asarray(right_im.convert("RGBA"))
    assert la.shape[0] == ra.shape[0], f"{pair_label}: height mismatch"
    h = la.shape[0]

    col_l = la[:, -1, :]  # x = 15
    col_r = ra[:, 0, :]   # x = 0

    # 1) Exact opaque silhouette alignment across seam
    alpha_mismatches = int((col_l[:, 3] != col_r[:, 3]).sum())
    assert alpha_mismatches == 0, (
        f"Seam alpha mismatch on {pair_label}: {alpha_mismatches}/{h} rows differ!"
    )

    # 2) Color step continuity across opaque rows
    both_opaque = (col_l[:, 3] == 255) & (col_r[:, 3] == 255)
    diffs = np.abs(col_l[both_opaque, :3].astype(np.float32) - col_r[both_opaque, :3].astype(np.float32))
    mean_diff = float(diffs.mean()) if diffs.size else 0.0
    max_diff = float(diffs.max()) if diffs.size else 0.0
    assert mean_diff <= max_mean_rgb_diff, (
        f"Seam harsh RGB jump on {pair_label}: mean_diff={mean_diff:.2f} > {max_mean_rgb_diff}"
    )
    return {
        "alphaMismatches": alpha_mismatches,
        "meanRgbDiff": round(mean_diff, 2),
        "maxRgbDiff": round(max_diff, 1),
    }


def verify_vertical_join(roof_im: Image.Image, bay_im: Image.Image, label: str) -> None:
    """Ensure every opaque top pixel of a front bay (y=0) sits under an opaque roof valance pixel (y=15)."""
    ra = np.asarray(roof_im.convert("RGBA"))
    ba = np.asarray(bay_im.convert("RGBA"))
    roof_bot_op = ra[-1, :, 3] == 255
    bay_top_op = ba[0, :, 3] == 255
    uncovered = int((bay_top_op & (~roof_bot_op)).sum())
    assert uncovered == 0, (
        f"Vertical pinhole gap on {label}: {uncovered} bay top pixels uncovered by roof y=15!"
    )


# ==============================================================================
# 4x QA SHEETS (sheet_parts_4x.png & sheet_assembled_4x.png)
# ==============================================================================


def build_sheet_parts_4x(parts: dict[str, Image.Image]) -> None:
    """Render all 9 modular parts clearly laid out in framed cells at 4x."""
    tl = R["tile"]
    kw = R["kawara"]
    pv = R["pavement"]
    og = R["orange"]

    w1, h1 = 192, 92
    bg = Canvas(w1, h1, tl[0])
    for y in range(h1):
        tone = tl[0] if y < 38 else (tl[1] if y < 42 else kw[1])
        bg.hline(0, w1 - 1, y, tone)

    # Subtle divider line between Roof row and Front Bay row (y=39)
    bg.hline(8, w1 - 9, 39, kw[3])

    im1x = bg.to_image()
    px = im1x.load()

    # Row 1: 4 Roof Parts (16x16 each) + 1px-exploded 4-part roof strip on right
    roof_order = [
        "mc-poj-roof-l.png",
        "mc-poj-roof-mA.png",
        "mc-poj-roof-mB.png",
        "mc-poj-roof-r.png",
    ]
    for i, name in enumerate(roof_order):
        sx = 10 + i * 24
        sy = 12
        part = parts[name]
        sw, sh = part.size
        for yy in range(sy, sy + sh):
            for xx in range(sx, sx + sw):
                px[xx, yy] = pv[0]
        for bx in range(sx - 1, sx + sw + 1):
            px[bx, sy - 1] = tl[4]
            px[bx, sy + sh] = tl[4]
        for by in range(sy - 1, sy + sh + 1):
            px[sx - 1, by] = tl[4]
            px[sx + sw, by] = tl[4]
        px[sx, sy - 3] = og[4]
        im1x.alpha_composite(part, (sx, sy))

    # Mini 1px-gap exploded roof alignment strip at top-right (x=114..180, y=12 — 11px right margin!)
    for i, name in enumerate(roof_order):
        im1x.alpha_composite(parts[name], (114 + i * 17, 12))

    # Row 2: 5 Stall Front Bay Parts (16x32 each) evenly spaced across x=10..181
    bay_order = [
        "mc-poj-bay-l.png",
        "mc-poj-bay-odeng.png",
        "mc-poj-bay-grill.png",
        "mc-poj-bay-curtain.png",
        "mc-poj-bay-r.png",
    ]
    for i, name in enumerate(bay_order):
        sx = 10 + i * 38
        sy = 49
        part = parts[name]
        sw, sh = part.size
        for yy in range(sy, sy + sh):
            for xx in range(sx, sx + sw):
                px[xx, yy] = pv[0]
        for bx in range(sx - 1, sx + sw + 1):
            px[bx, sy - 1] = tl[4]
            px[bx, sy + sh] = tl[4]
        for by in range(sy - 1, sy + sh + 1):
            px[sx - 1, by] = tl[4]
            px[sx + sw, by] = tl[4]
        px[sx, sy - 3] = og[4]
        im1x.alpha_composite(part, (sx, sy))

    sheet4x = im1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PARTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_PARTS_PATH)


def build_sheet_assembled_4x(assembled: dict[str, Image.Image]) -> None:
    """Render cart-3x3, stall-4x3, and row-6x3 side-by-side on a dark night-sidewalk street scene."""
    tl = R["tile"]
    kw = R["kawara"]
    pv = R["pavement"]
    asp = R["asphalt"]
    tm = R["tarmac"]
    ln = R["lane"]
    c = R["concrete"]
    og = R["orange"]
    rd = R["red"]

    # Wide enough for 48 + 64 + 96 = 208px of stalls + generous street margins = 264x104
    w1, h1 = 264, 104
    bg = Canvas(w1, h1, tl[0])

    # Night sky / dark urban wall backdrop (y=0..25)
    for y in range(26):
        bg.hline(0, w1 - 1, y, tl[0] if y < 14 else kw[1])

    # Nighttime Seoul Concrete Block Sidewalk (y=26..48)
    for y in range(26, 49):
        for x in range(w1):
            h = hhash(x, y, period=32, salt=51)
            tone = pv[2] if h < 165 else pv[1]
            if x % 16 == 0 or y in (26, 37):
                tone = pv[1]
            bg.p(x, y, tone)

    # Granite Sidewalk Curb Stones (y=49..51)
    for x in range(w1):
        joint = (x % 24) == 0
        bg.p(x, 49, c[2] if joint else ln[2])
        bg.p(x, 50, pv[1] if joint else pv[2])
        bg.p(x, 51, asp[0])

    # Dark Nighttime Asphalt Street Roadway (y=52..103)
    for y in range(52, h1):
        for x in range(w1):
            h = hhash(x, y, period=64, salt=83)
            tone = asp[1] if h < 145 else (tm[0] if h < 212 else tm[1])
            bg.p(x, y, tone)

    # Dashed white/slate road lane line along bottom (y=92..93)
    for x in range(12, w1 - 12):
        if (x % 36) < 18:
            bg.p(x, 92, ln[1])
            bg.p(x, 93, tm[3])

    placements = [
        ("cart-3x3.png", 12, 24),    # x=12..59  (48x48)
        ("stall-4x3.png", 74, 24),   # x=74..137 (64x48)
        ("row-6x3.png", 152, 24),    # x=152..247 (96x48)
    ]

    # Subtle warm ambient tungsten spill onto the dark asphalt in front of each stall
    for name, sx, sy in placements:
        sw, sh = assembled[name].size
        cx = sx + sw * 0.5
        rx = sw * 0.46
        for gy in range(sy + sh - 2, sy + sh + 12):
            for gx in range(sx + 2, sx + sw - 2):
                dx = (gx - cx) / rx
                dy = (gy - (sy + sh + 3.0)) / 8.5
                d2 = dx * dx + dy * dy
                if d2 < 0.42 and (gx + gy) % 2 == 0:
                    bg.p(gx, gy, og[0])
                elif d2 < 0.85 and (gx + gy) % 3 == 0:
                    bg.p(gx, gy, rd[0])

    im1x = bg.to_image()
    for name, sx, sy in placements:
        im1x.alpha_composite(assembled[name], (sx, sy))

    sheet4x = im1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_ASSEMBLED_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_ASSEMBLED_PATH)


def main() -> None:
    pal: LoadedPalette = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)

    part_builders: list[tuple[str, Canvas, tuple[int, int], bool]] = [
        ("mc-poj-roof-l.png", build_roof_l(), (16, 16), False),
        ("mc-poj-roof-mA.png", build_roof_mA(), (16, 16), False),
        ("mc-poj-roof-mB.png", build_roof_mB(), (16, 16), False),
        ("mc-poj-roof-r.png", build_roof_r(), (16, 16), False),
        ("mc-poj-bay-l.png", build_bay_l(), (16, 32), True),
        ("mc-poj-bay-odeng.png", build_bay_odeng(), (16, 32), True),
        ("mc-poj-bay-grill.png", build_bay_grill(), (16, 32), True),
        ("mc-poj-bay-curtain.png", build_bay_curtain(), (16, 32), True),
        ("mc-poj-bay-r.png", build_bay_r(), (16, 32), True),
    ]

    part_imgs: dict[str, Image.Image] = {}
    part_shas: dict[str, str] = {}

    print("=== 1. VERIFYING 9 MODULAR PARTS ===")
    for filename, cv, expected_size, is_grounded_bay in part_builders:
        out_path = PARTS_DIR / filename
        cv.save(out_path)
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"

        rep = verify_part_image(out_path, pal, max_interior_dark0_ratio=0.28)
        assert rep.ok, f"Verification failed for {filename}: {rep.errors}"

        im = cv.to_image()
        sha = pixel_sha256(im)
        part_imgs[filename] = im
        part_shas[filename] = sha

        bot_str = "-"
        if is_grounded_bay:
            cnt4, lum4 = compute_bot_lum(im, rows=4)
            cnt2, lum2 = compute_bot_lum(im, rows=2)
            assert cnt2 >= 8 and lum4 <= 95.0 and lum2 <= 95.0, (
                f"{filename}: floating base! lum4={lum4:.1f}, lum2={lum2:.1f}, cnt2={cnt2}"
            )
            bot_str = f"botLum4={lum4:4.1f} botLum2={lum2:4.1f}"

        print(
            f"[PASS] {filename:24s} {rep.width:2d}x{rep.height:2d} "
            f"op={rep.opaque_pixels:3d} col={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} {bot_str:27s} sha={sha[:12]}"
        )

    # Distinctness checks: roof-mA != roof-mB, bay-odeng != bay-grill != bay-curtain
    assert part_shas["mc-poj-roof-mA.png"] != part_shas["mc-poj-roof-mB.png"], "roof-mA == roof-mB!"
    mA_arr = np.asarray(part_imgs["mc-poj-roof-mA.png"])
    mB_arr = np.asarray(part_imgs["mc-poj-roof-mB.png"])
    diff_px_roof = int((mA_arr != mB_arr).any(axis=-1).sum())
    assert diff_px_roof >= 24, f"roof-mA and roof-mB too similar ({diff_px_roof} px differ)"

    od_arr = np.asarray(part_imgs["mc-poj-bay-odeng.png"])
    gr_arr = np.asarray(part_imgs["mc-poj-bay-grill.png"])
    diff_px_bay = int((od_arr != gr_arr).any(axis=-1).sum())
    assert diff_px_bay >= 80, f"bay-odeng and bay-grill too similar ({diff_px_bay} px differ)"
    print(f"[DISTINCT] roof-mA vs roof-mB = {diff_px_roof} differing px | bay-odeng vs bay-grill = {diff_px_bay} differing px")

    print("\n=== 2. VERIFYING HORIZONTAL & VERTICAL SEAMS ===")
    roof_pairs = [
        ("mc-poj-roof-l.png", "mc-poj-roof-mA.png"),
        ("mc-poj-roof-l.png", "mc-poj-roof-mB.png"),
        ("mc-poj-roof-mA.png", "mc-poj-roof-mA.png"),
        ("mc-poj-roof-mA.png", "mc-poj-roof-mB.png"),
        ("mc-poj-roof-mB.png", "mc-poj-roof-mA.png"),
        ("mc-poj-roof-mB.png", "mc-poj-roof-mB.png"),
        ("mc-poj-roof-mA.png", "mc-poj-roof-r.png"),
        ("mc-poj-roof-mB.png", "mc-poj-roof-r.png"),
    ]
    for ln_name, rn_name in roof_pairs:
        info = verify_horizontal_seam(
            part_imgs[ln_name], part_imgs[rn_name], f"{ln_name} -> {rn_name}"
        )
        print(f"[SEAM-H] {ln_name:20s} -> {rn_name:20s} alphaMismatch={info['alphaMismatches']} meanRGB={info['meanRgbDiff']:5.2f} maxRGB={info['maxRgbDiff']:4.1f}")

    left_bays = [
        "mc-poj-bay-l.png",
        "mc-poj-bay-odeng.png",
        "mc-poj-bay-grill.png",
        "mc-poj-bay-curtain.png",
    ]
    right_bays = [
        "mc-poj-bay-odeng.png",
        "mc-poj-bay-grill.png",
        "mc-poj-bay-curtain.png",
        "mc-poj-bay-r.png",
    ]
    for lb in left_bays:
        for rb in right_bays:
            info = verify_horizontal_seam(part_imgs[lb], part_imgs[rb], f"{lb} -> {rb}")
            print(f"[SEAM-H] {lb:22s} -> {rb:22s} alphaMismatch={info['alphaMismatches']} meanRGB={info['meanRgbDiff']:5.2f} maxRGB={info['maxRgbDiff']:4.1f}")

    # Verify Roof -> Bay vertical joins
    verify_vertical_join(part_imgs["mc-poj-roof-l.png"], part_imgs["mc-poj-bay-l.png"], "roof-l / bay-l")
    for rm in ("mc-poj-roof-mA.png", "mc-poj-roof-mB.png"):
        for bm in ("mc-poj-bay-odeng.png", "mc-poj-bay-grill.png", "mc-poj-bay-curtain.png"):
            verify_vertical_join(part_imgs[rm], part_imgs[bm], f"{rm} / {bm}")
    verify_vertical_join(part_imgs["mc-poj-roof-r.png"], part_imgs["mc-poj-bay-r.png"], "roof-r / bay-r")
    print("[SEAM-V] All Roof (y=15) -> Front Bay (y=0) vertical joins have 0 uncovered pinhole pixels!")

    print("\n=== 3. COMPOSING 3 DEMONSTRATION STALLS (PURE SNAP, ZERO EXTRA PIXELS) ===")
    recipes = [
        (
            "cart-3x3.png",
            (48, 48),
            ["mc-poj-roof-l.png", "mc-poj-roof-mA.png", "mc-poj-roof-r.png"],
            ["mc-poj-bay-l.png", "mc-poj-bay-odeng.png", "mc-poj-bay-r.png"],
        ),
        (
            "stall-4x3.png",
            (64, 48),
            [
                "mc-poj-roof-l.png",
                "mc-poj-roof-mA.png",
                "mc-poj-roof-mB.png",
                "mc-poj-roof-r.png",
            ],
            [
                "mc-poj-bay-l.png",
                "mc-poj-bay-odeng.png",
                "mc-poj-bay-grill.png",
                "mc-poj-bay-r.png",
            ],
        ),
        (
            "row-6x3.png",
            (96, 48),
            [
                "mc-poj-roof-l.png",
                "mc-poj-roof-mA.png",
                "mc-poj-roof-mB.png",
                "mc-poj-roof-mA.png",
                "mc-poj-roof-mB.png",
                "mc-poj-roof-r.png",
            ],
            [
                "mc-poj-bay-l.png",
                "mc-poj-bay-odeng.png",
                "mc-poj-bay-grill.png",
                "mc-poj-bay-curtain.png",
                "mc-poj-bay-odeng.png",
                "mc-poj-bay-r.png",
            ],
        ),
    ]

    assembled_imgs: dict[str, Image.Image] = {}
    for out_name, expected_sz, r_list, b_list in recipes:
        im = assemble_stall(part_imgs, r_list, b_list)
        assert im.size == expected_sz, f"{out_name}: got {im.size}, expected {expected_sz}"
        out_path = ASSEMBLED_DIR / out_name
        im.save(out_path)
        rep = verify_part_image(out_path, pal, max_interior_dark0_ratio=0.28)
        assert rep.ok, f"Assembled verification failed for {out_name}: {rep.errors}"
        _, lum4 = compute_bot_lum(im, rows=4)
        sha = pixel_sha256(im)
        assembled_imgs[out_name] = im
        print(
            f"[ASSEMBLED] {out_name:16s} {rep.width:2d}x{rep.height:2d} "
            f"op={rep.opaque_pixels:4d} col={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} botLum4={lum4:4.1f} sha={sha[:12]}"
        )

    build_sheet_parts_4x(part_imgs)
    build_sheet_assembled_4x(assembled_imgs)
    print(f"\n[SHEET] {SHEET_PARTS_PATH}")
    print(f"[SHEET] {SHEET_ASSEMBLED_PATH}")


if __name__ == "__main__":
    main()
