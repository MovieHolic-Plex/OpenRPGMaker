#!/usr/bin/env python3
"""Worker B1 (v3 Master Remaster) — Beodeul (`버들항`) Harbour & Civic Modular Kit (`tc_*`) + 4 Compounds.

Strictly locked to `harness/building-gen/palettes/beodeul-city.json` (pv=0, av=0, pb=0).
Anchored directly to gold pixel references:
  - `tiledata/beodeul-massing/sources/market-hall.png` (5-6px 3D cylindrical/chamfered oak columns,
    2-3px diagonal knee-braces `╲ ╱`, sculpted light-grey stone plinth pedestals `┴`, recessed dark arcade)
  - `tiledata/beodeul-massing/sources/thouse.png` (quiet low-contrast warm limestone + soft taupe mortar,
    airy cream half-timber panels without ladder clutter, `╱ ╲` diagonal-course cross-gable with 0px seam)
  - `tiledata/beodeul-massing/sources/inn.png` (true 3/4 top-down stone chimney rims `□` + soot flues `■`)

Generates:
  - 30 `tc_*` modular parts in `tiledata/beodeul-city/bgen-v1/parts/`
  - 4 assembled L/XL compounds across 4 distinct topologies (`skybridge_twin`, `arcade_hall`, `courtyard_u`, `canopy_annex`)
  - `tiledata/beodeul-city/bgen-v1/meta_b1.json`
  - 4 crisp 1:1 in-world preview scenes `tiledata/beodeul-city/bgen-v1/scenes/b1_1..4.png` (+ `b1_watchtower.png`)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import AssembledCompound, assemble_compound
from building_gen.gates import verify_parts_collection
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
SCENES_DIR = OUT_ROOT / "scenes"
META_PATH = OUT_ROOT / "meta_b1.json"

CHIPSET_PATH = REPO_ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
ACTOR_PATH = REPO_ROOT / "public" / "assets" / "easyrpg" / "charset" / "Actor1.png"

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer locked to `beodeul-city.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def c(self, ramp: str, idx: int) -> RGB:
        cols = self.ramps[ramp]
        return cols[max(0, min(len(cols) - 1, idx))]

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def get_rgb(self, x: int, y: int) -> RGB | None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            return (int(self.buf[y, x, 0]), int(self.buf[y, x, 1]), int(self.buf[y, x, 2]))
        return None

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa > xb or ya > yb:
            return
        if rgb is None:
            self.buf[ya : yb + 1, xa : xb + 1] = (0, 0, 0, 0)
        else:
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Shared v3 Beodeul Surface & Structural Craft Helpers
# ---------------------------------------------------------------------------


def paint_scalloped_terracotta_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 1,
    phase_x: int = 0,
    shade_bias: int = 0,
) -> None:
    """Paint authentic Beodeul staggered scalloped clay shingles (`thouse.png` / `market-hall.png` craft).

    - Zero mechanical green moss dots!
    - Smooth vertical warmth gradient: sun-kissed terracotta-amber near ridge -> classic terracotta
      across mid-roof -> deep baked clay & plum-burgundy shadows toward eaves.
    - 4px shingle width wraps mod 16 seamlessly across `roof_left -> roof_mid -> roof_right`.
    """
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]

    span_h = max(1, y1 - y0)
    upper_crowns = (tc[23], tc[22], tc[23], tc[21], tc[22], tc[20], tc[23], tc[21])
    mid_crowns = (tc[22], tc[21], tc[22], tc[19], tc[21], tc[23], tc[18], tc[20])
    lower_crowns = (tc[21], tc[19], tc[20], tc[17], tc[22], tc[19], tc[16], tc[21])
    mid_reds = (rd[14], rd[13], rd[12], tc[16], rd[14], rd[11], tc[15], rd[13])
    deep_shd = (rd[5], rd[6], rd[4], rd[7], rd[5], rd[8])

    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // 4
        cy = ry % 4
        stag = 2 if (course % 2 == 1) else 0
        v_frac = ry / span_h

        for x in range(x0, x1 + 1):
            # Wrap tile_col mod 4 inside each 16px span when x0==0 so mid-tiles join seamlessly
            gx = x + phase_x + stag
            tile_col = gx // 4
            tx = gx % 4
            h = _hash2(tile_col, course, seed)

            if shade_bias < 0:
                crown = tc[15] if (h % 4 == 0) else (rd[13] if (h % 2 == 0) else tc[17])
                body = rd[9] if (h % 3 == 0) else (rd[11] if (h % 2 == 0) else rd[8])
                overlap = rd[3] if (h % 3 == 0) else rd[4]
            elif shade_bias > 0:
                crown = tc[23] if (h % 3 != 0) else tc[22]
                body = tc[21] if (h % 2 == 0) else rd[14]
                overlap = rd[9] if (h % 2 == 0) else rd[7]
            else:
                if v_frac < 0.28:
                    crown = upper_crowns[h % len(upper_crowns)]
                elif v_frac < 0.72:
                    crown = mid_crowns[h % len(mid_crowns)]
                else:
                    crown = lower_crowns[h % len(lower_crowns)]
                body = mid_reds[(h >> 3) % len(mid_reds)]
                overlap = deep_shd[(h >> 6) % len(deep_shd)]

            if cy == 0:
                col = overlap if tx == 0 else crown
            elif cy == 1:
                if tx == 0:
                    col = body if (h & 1) else overlap
                elif tx in (1, 2):
                    col = crown
                else:
                    col = body
            elif cy == 2:
                if tx == 0:
                    col = overlap
                elif tx in (1, 2):
                    col = body
                else:
                    col = rd[12] if shade_bias >= 0 else rd[8]
            else:
                if tx in (1, 2):
                    col = rd[13] if (v_frac < 0.5 and shade_bias >= 0) else (rd[11] if shade_bias >= 0 else rd[7])
                else:
                    col = overlap
            cv.px(x, y, col)


def paint_roof_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 6, eave_y: int = 44) -> None:
    """Paint sculpted 3D terracotta ridge roll (`ridge_y..ridge_y+2`) and oak/stone dentil eaves (`eave_y..eave_y+3`)."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gy = cv.ramps["grey"]
    gd = cv.ramps["gold"]

    # 3D cylindrical terracotta ridge roll with periodic joint notches (mod 4 -> seamless across 16px)
    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        cv.px(x, ridge_y, tc[11] if joint else tc[8])
        if joint:
            cv.px(x, ridge_y + 1, tc[19])
        else:
            cv.px(x, ridge_y + 1, gd[1] if (x % 8 == 2) else (tc[23] if (x % 2 == 1) else tc[22]))
        cv.px(x, ridge_y + 2, rd[6] if joint else rd[12])

    # Eaves fascia + warm oak rafter shadow + dressed stone under-cornice (mod 4/8 -> seamless across 16px)
    for x in range(x0, x1 + 1):
        cv.px(x, eave_y, rd[12] if (x % 4 in (1, 2)) else rd[5])
        cv.px(x, eave_y + 1, tc[8] if (x % 4 in (1, 2)) else tc[5])
        dentil = (x % 4) in (1, 2)
        cv.px(x, eave_y + 2, gy[15] if dentil else gy[8])
        cv.px(x, eave_y + 3, tc[6] if (x % 8 == 0) else gy[11])


def _gable_diag_terracotta_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal-course terracotta shingles for `4w` (`64px`) cross-gables.

    Because every term depends on `y` strictly mod 4 or mod 8, and 8 divides both 16 (`tc_gable_slope_4w`)
    and 32 (`tc_gable_valley_4w` / `tc_gable_front_4w`), stacking `valley -> slope * N -> front`
    produces ZERO horizontal seam (`0.00px` discontinuity) while preserving `thouse.png` `╱ ╲` shingle courses!
    """
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]

    # Material-colored outer eave trim (zero black wireframe)
    if x == 0:
        return tc[11]
    if x == 1:
        return tc[22] if (y % 4 != 0) else rd[12]
    if x == 62:
        return rd[9] if (y % 4 != 0) else rd[5]
    if x == 63:
        return tc[4]

    # Central 4px sculpted 3D terracotta ridge roll (x=30..33)
    r_joint = (y % 4) == 0
    if x == 30:
        return tc[19] if r_joint else tc[23]
    if x == 31:
        return tc[17] if r_joint else (gd[1] if (y % 8 == 2) else tc[22])
    if x == 32:
        return rd[11] if r_joint else tc[16]
    if x == 33:
        return rd[4] if (y % 4 in (0, 3)) else rd[6]

    dx = int(round(abs(x - 31.5)))
    shift = int(round(dx * 0.72))
    d = y - shift
    course = (d // 4) % 2   # exact 8px vertical period -> divides 16px and 32px!
    c_mod = d % 4           # 0..3 within 4px diagonal course
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` slope (mean L ~ 115)
        if c_mod == 0:
            return rd[8] if sx == 0 else rd[11]
        if c_mod == 3:
            # Continuous `╱` sunlit terracotta butt bevel
            if sx == 1:
                return gd[1] if (course == 0 and x in (9, 21)) else tc[23]
            return tc[23] if sx == 2 else tc[21]
        if sx == 0:
            return rd[11] if c_mod == 1 else rd[13]
        if c_mod == 1:
            return tc[21] if sx == 1 else tc[19]
        # c_mod == 2
        return tc[22] if sx in (1, 2) else rd[14]
    else:
        # Shaded East `╲` slope (mean L ~ 63 -> left exceeds right by > 50!)
        if c_mod == 0:
            return rd[3] if sx == 0 else rd[4]
        if c_mod == 3:
            return tc[14] if (sx == 1 and course == 0) else (rd[12] if sx in (1, 2) else rd[9])
        if sx == 0:
            return rd[5]
        if c_mod == 1:
            return rd[7] if course == 1 else rd[6]
        # c_mod == 2
        return rd[9] if sx in (1, 2) else rd[7]


def paint_stone_wall_1f(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 10,
    quoins_left: bool = False,
    quoins_right: bool = False,
    with_plinth: bool = True,
    top_shadow: bool = True,
    wrap_16: bool = False,
) -> None:
    """Paint `thouse.png` / `inn.png` quiet warm limestone & taupe ashlar courses.

    - Eliminates dark `#37383c` / `red[3..4]` brick prison-grid outlines!
    - Uses warm rose-grey & taupe limestone (`plaster[1..6]`, `grey[13..19]`) with gentle
      1-2 step mortar (`grey[12]`, `plaster[0]`, `grey[9]`).
    - Casts a 3px under-jetty overhang shadow (`y0..y0+2`) at the top and anchors to the ground
      with a stepped dark granite plinth (`y1-3..y1`, `botLum <= 66 <= 95`).
    """
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]

    plinth_top = y1 - 3 if with_plinth else y1 + 1

    # Fixed 5-6px horizontal course rhythm so `l -> mA -> mB -> r` align horizontally to the pixel!
    courses = [0, 5, 11, 16, 22, 28, 34, 40, 46, 52, 58, 64]

    # Soft, cohesive warm stone families (L = 140..186, mortar L = 110..135 -> calm 20-40 L contrast!)
    stone_families = (
        (gy[18], pl[5], pl[3]),   # warm rose-limestone
        (pl[6], pl[4], pl[1]),    # warm sandstone-taupe
        (gy[19], gy[16], gy[14]), # pale dressed limestone
        (pl[5], pl[3], gy[13]),   # weathered taupe-grey
        (gy[17], gy[15], gy[13]), # calm harbour grey-stone
        (pl[6], gy[18], pl[3]),   # sunlit warm cream-stone
    )

    # For 16px repeatable mid walls, use exact 16px-wrapping joint splits so no double-joint occurs at x=0/15
    wrap_splits = (
        (0, 8),    # 2 stones: 8px + 8px
        (3, 11),   # 2 stones: 8px + 8px (wraps across 15->0!)
        (6, 13),   # 2 stones: 7px + 9px (wraps across 15->0!)
        (2, 9),    # 2 stones: 7px + 9px (wraps across 15->0!)
        (5, 12),   # 2 stones: 7px + 9px (wraps across 15->0!)
    )
    widths_pool = (
        (8, 10, 7, 9, 11, 8),
        (10, 7, 9, 8, 10, 7),
        (7, 9, 11, 8, 9, 10),
        (9, 8, 10, 7, 11, 8),
    )

    for ci in range(len(courses) - 1):
        cy0 = y0 + courses[ci]
        cy1 = min(plinth_top - 1, y0 + courses[ci + 1] - 1)
        if cy0 > cy1:
            continue
        is_bottom_mortar = (y0 + courses[ci + 1] - 1) < plinth_top

        if wrap_16 and (x1 - x0 + 1) == 16:
            j0, j1 = wrap_splits[(ci + seed) % len(wrap_splits)]
            for xx in range(x0, x1 + 1):
                lx = xx - x0
                # Determine which of the 2 wrapping blocks `lx` belongs to
                if j0 <= lx < j1:
                    b_id = 0
                    is_v_joint = (lx == j0)
                    is_left_bevel = (lx == j0 + 1)
                else:
                    b_id = 1
                    is_v_joint = (lx == j1)
                    is_left_bevel = (lx == (j1 + 1) % 16)
                h = _hash2(b_id + seed * 3, ci, seed)
                hi, mid, lo = stone_families[h % len(stone_families)]
                mortar_h = gy[9] if ((lx + ci) % 5 == 0) else (pl[0] if (ci % 2 == 0) else gy[12])
                mortar_v = pl[0] if (b_id == 0) else gy[12]

                for yy in range(cy0, cy1 + 1):
                    if is_bottom_mortar and yy == cy1:
                        col = lo if ((lx + ci * 3) % 13 == 0) else mortar_h
                    elif is_v_joint:
                        col = mortar_v if yy > cy0 else lo
                    elif yy == cy0:
                        col = hi
                    elif is_bottom_mortar and yy == cy1 - 1:
                        col = lo if ((lx + h) % 4 != 0) else mid
                    elif is_left_bevel:
                        col = hi if yy == cy0 + 1 else mid
                    else:
                        col = mid if ((lx * 3 + yy + h) % 7 != 0) else lo
                    cv.px(xx, yy, col)
        else:
            pat = widths_pool[(ci + seed) % len(widths_pool)]
            cur_x = x0 - ((ci * 4 + seed * 3) % 6)
            bi = 0
            while cur_x <= x1:
                bw = pat[bi % len(pat)]
                bx0 = max(x0, cur_x)
                bx1 = min(x1, cur_x + bw - 1)
                if bx0 <= bx1:
                    h = _hash2(bi, ci, seed)
                    hi, mid, lo = stone_families[h % len(stone_families)]
                    mortar_h = gy[9] if ((bi + ci) % 3 == 0) else (pl[0] if (ci % 2 == 0) else gy[12])
                    mortar_v = pl[0] if (bi % 2 == 0) else gy[12]

                    for yy in range(cy0, cy1 + 1):
                        for xx in range(bx0, bx1 + 1):
                            if is_bottom_mortar and yy == cy1:
                                col = lo if ((xx + ci) % 11 == 0) else mortar_h
                            elif xx == bx1 and bx1 < x1:
                                col = mortar_v
                            elif yy == cy0:
                                col = hi if xx < bx1 else mid
                            elif is_bottom_mortar and yy == cy1 - 1:
                                col = lo if ((xx + h) % 3 != 0) else mid
                            elif xx == bx0 and bx0 > x0:
                                col = hi if yy <= cy0 + 1 else mid
                            else:
                                col = mid if ((xx + yy + h) % 7 != 0) else lo
                            cv.px(xx, yy, col)
                cur_x += bw
                bi += 1

    # Dressed long-and-short limestone corner quoins (soft mortar, zero black outlines!)
    if quoins_left:
        for ci in range(len(courses) - 1):
            qy0 = y0 + courses[ci]
            qy1 = min(plinth_top - 1, y0 + courses[ci + 1] - 1)
            if qy0 > qy1:
                continue
            qw = 6 if (ci % 2 == 0) else 4
            qx1 = min(x1, x0 + qw - 1)
            for yy in range(qy0, qy1 + 1):
                for xx in range(x0, qx1 + 1):
                    if xx == x0:
                        cv.px(xx, yy, gy[11] if yy == qy1 else gy[16])  # clean West sel-out contour
                    elif yy == qy1 and qy1 < plinth_top - 1:
                        cv.px(xx, yy, gy[9])
                    elif xx == qx1 and qx1 < x1:
                        cv.px(xx, yy, pl[0])
                    elif yy == qy0 or xx == x0 + 1:
                        cv.px(xx, yy, gy[20])
                    else:
                        cv.px(xx, yy, gy[17] if yy < qy1 - 1 else pl[3])

    if quoins_right:
        for ci in range(len(courses) - 1):
            qy0 = y0 + courses[ci]
            qy1 = min(plinth_top - 1, y0 + courses[ci + 1] - 1)
            if qy0 > qy1:
                continue
            qw = 6 if (ci % 2 == 0) else 4
            qx0 = max(x0, x1 - qw + 1)
            for yy in range(qy0, qy1 + 1):
                for xx in range(qx0, x1 + 1):
                    if xx == x1:
                        cv.px(xx, yy, gy[6])  # shaded East return sel-out
                    elif yy == qy1 and qy1 < plinth_top - 1:
                        cv.px(xx, yy, gy[9])
                    elif xx == qx0 and qx0 > x0:
                        cv.px(xx, yy, pl[0])
                    elif yy == qy0:
                        cv.px(xx, yy, gy[17])
                    else:
                        cv.px(xx, yy, gy[14] if xx < x1 - 1 else gy[10])

    # Deep warm 2F-jetty overhang shadow across top 3 rows (`thouse.png` lines 88-90)
    if top_shadow and y1 - y0 >= 12:
        for xx in range(x0, x1 + 1):
            cv.px(xx, y0, tc[6] if (xx % 4 == 0) else gy[5])
            if y0 + 1 < plinth_top:
                cv.px(xx, y0 + 1, gy[9] if (xx % 3 != 0) else pl[0])
            if y0 + 2 < plinth_top and xx not in (x0, x1):
                cur = cv.get_rgb(xx, y0 + 2)
                if cur in (gy[19], gy[20], gy[18], pl[6]):
                    cv.px(xx, y0 + 2, pl[3])

    # Grounded dark-granite water-table & plinth (`thouse.png` lines 108-111 -> botLum ~ 62 <= 95!)
    if with_plinth and plinth_top <= y1:
        for xx in range(x0, x1 + 1):
            joint = ((xx - x0 + 3) % 8 == 0) and (x0 < xx < x1)
            cv.px(xx, plinth_top, gy[10] if joint else (gy[18] if (xx % 8 == 1) else gy[15]))
            if plinth_top + 1 <= y1:
                cv.px(xx, plinth_top + 1, gy[5] if joint else gy[7])
            if plinth_top + 2 <= y1:
                cv.px(xx, plinth_top + 2, gy[2] if joint else gy[4])
            if plinth_top + 3 <= y1:
                cv.px(xx, plinth_top + 3, gy[1] if ((xx + seed) % 3 == 0) else gy[2])


def paint_plaster_panel(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 21,
    top_cast_shadow: bool = True,
    left_cast_shadow: bool = True,
) -> None:
    """Paint airy `thouse.png` warm cream lime-plaster (`plaster[9..12]`) with subtle diagonal trowel ticks."""
    pl = cv.ramps["plaster"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            h = _hash2(x, y, seed)
            # Subtle 2px diagonal trowel grain `╱` like `thouse.png` (`pl[5..6]`), sparse & quiet
            diag_tick = (_hash2((x + y) // 2, y // 3, seed + 7) % 17 == 0) and ((x + y) % 4 == 0)
            if top_cast_shadow and y == y0:
                col = pl[5] if (x % 3 == 0) else pl[6]
            elif left_cast_shadow and x == x0:
                col = pl[6] if (y % 2 == 0) else pl[7]
            elif diag_tick:
                col = pl[5] if (h & 1) else pl[6]
            elif h % 13 == 0:
                col = pl[12]
            elif h % 7 == 0:
                col = pl[11]
            elif h % 19 == 0:
                col = pl[8]
            else:
                col = pl[10] if ((x + y) % 3 != 0) else pl[9]
            cv.px(x, y, col)


def paint_oak_beam_h(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    thickness: int = 3,
    *,
    peg_step: int = 0,
    peg_offset: int = 2,
) -> None:
    """Horizontal warm chamfered oak timber beam (`market-hall.png` `terracotta[5..14]` palette)."""
    tc = cv.ramps["terracotta"]
    for dy in range(thickness):
        yy = y0 + dy
        for x in range(x0, x1 + 1):
            grain = _hash2(x, yy, 91) % 6 == 0
            is_peg = peg_step > 0 and ((x - peg_offset) % peg_step == 0) and (x0 < x < x1)
            if dy == 0:
                col = tc[12] if is_peg else (tc[14] if not grain else tc[13])
            elif dy == 1 and thickness >= 4:
                col = tc[17] if is_peg else (tc[11] if not grain else tc[12])
            elif dy == thickness - 1:
                col = tc[5] if not grain else tc[6]
            else:
                col = tc[14] if (is_peg and dy == 1) else (tc[9] if not grain else tc[8])
            cv.px(x, yy, col)


def paint_oak_post_v(cv: Canvas, x0: int, y0: int, y1: int, width: int = 3) -> None:
    """Vertical 3D chamfered/cylindrical oak post (`market-hall.png` column shading!)."""
    tc = cv.ramps["terracotta"]
    for y in range(y0, y1 + 1):
        for dx in range(width):
            xx = x0 + dx
            grain = _hash2(xx, y // 2, 93) % 7 == 0
            if width >= 5:
                # Full cylindrical `market-hall.png` column: [tc13, tc14, tc12, tc11, (tc10), tc08]
                if dx == 0:
                    col = tc[13] if not grain else tc[12]
                elif dx == 1:
                    col = tc[14] if not grain else tc[17]
                elif dx == width - 1:
                    col = tc[7] if not grain else tc[6]
                elif dx == width - 2:
                    col = tc[10] if not grain else tc[9]
                else:
                    col = tc[12] if not grain else tc[11]
            elif width == 4:
                if dx == 0:
                    col = tc[13]
                elif dx == 1:
                    col = tc[14] if not grain else tc[12]
                elif dx == 2:
                    col = tc[11] if not grain else tc[10]
                else:
                    col = tc[7]
            elif width == 3:
                if dx == 0:
                    col = tc[13] if not grain else tc[12]
                elif dx == 1:
                    col = tc[10] if not grain else tc[9]
                else:
                    col = tc[6] if not grain else tc[5]
            else:
                col = tc[13] if dx == 0 else tc[7]
            cv.px(xx, y, col)


def paint_stone_column_plinth(
    cv: Canvas,
    x_post: int,
    w_post: int,
    y_top: int,
    y_bot: int,
    *,
    flare_left: int = 1,
    flare_right: int = 1,
) -> None:
    """Sculpt `market-hall.png` signature light-grey stepped limestone plinth `┴` (`y_top..y_bot`).

    Upper rows (`y_top..y_bot-2`) expose bright bevelled `grey[20]/grey[19]/grey[16]/grey[15]` stone
    flaring 1px wider on each side of the oak shaft; bottom 2 rows (`y_bot-1..y_bot`) anchor to ground
    with dark granite curb + contact shadow (`botLum <= 72 <= 95`).
    """
    gy = cv.ramps["grey"]
    xa = max(0, x_post - flare_left)
    xb = min(cv.w - 1, x_post + w_post - 1 + flare_right)
    for y in range(y_top, y_bot + 1):
        dy = y - y_top
        from_bot = y_bot - y
        for x in range(xa, xb + 1):
            is_l = x == xa
            is_r = x == xb
            is_r2 = (xb - x) == 1 and (xb - xa >= 5)
            if dy == 0:
                # Bright bevelled plinth cap flaring out under oak column (`┴` top lip!)
                col = gy[20] if is_l else (gy[14] if is_r else (gy[16] if is_r2 else gy[19]))
            elif from_bot >= 3:
                col = gy[17] if is_l else (gy[10] if is_r else (gy[13] if is_r2 else gy[16]))
            elif from_bot == 2:
                col = gy[16] if is_l else (gy[8] if is_r else (gy[12] if is_r2 else gy[15]))
            elif from_bot == 1:
                col = gy[8] if is_l else (gy[5] if is_r else gy[7])
            else:
                col = gy[2] if not is_r else gy[1]
            cv.px(x, y, col)


def paint_knee_brace(
    cv: Canvas,
    x_post_edge: int,
    y_post: int,
    direction: int,
    span: int = 5,
    *,
    cast_bg: RGB | None = None,
) -> None:
    """Sculpt chunky 2.5px-thick `market-hall.png` diagonal oak knee-brace (`direction=+1` -> `╱` right of post,
    `direction=-1` -> `╲` left of post) rising from `(x_post_edge, y_post)` up to `(x_post_edge + dir*(span-1), y_post - (span-1))`."""
    tc = cv.ramps["terracotta"]
    for i in range(span):
        bx = x_post_edge + direction * i
        by = y_post - i
        if direction > 0:
            # Right side of post: rises up-right `╱` (sunlit top-left edge, shaded bottom-right underside)
            cv.px(bx, by - 1, tc[14] if i > 0 else tc[13])
            cv.px(bx, by, tc[12] if i < span - 1 else tc[11])
            cv.px(bx + 1, by, tc[8])
            if cast_bg is not None and i < span - 1:
                cv.px(bx + 1, by + 1, cast_bg)
        else:
            # Left side of post: rises up-left `╲` (sunlit top-left edge, warm core, dark underside)
            cv.px(bx - 1, by, tc[13])
            cv.px(bx, by, tc[14] if i < span - 1 else tc[12])
            cv.px(bx, by + 1, tc[8] if i > 0 else tc[7])
            if cast_bg is not None and i > 0:
                cv.px(bx, by + 2, cast_bg)


def paint_oak_brace_diag(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    plaster_shadow: bool = False,
) -> None:
    """Sculpted 2px diagonal oak brace for half-timber panels, with highlight & optional 1px plaster shadow."""
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = round(x0 + (x1 - x0) * i / steps)
        y = round(y0 + (y1 - y0) * i / steps)
        cv.px(x, y, tc[13])
        cv.px(x + 1, y, tc[8])
        cv.px(x, y + 1, tc[7])
        if plaster_shadow:
            cv.px(x + 1, y + 1, pl[5])


# ---------------------------------------------------------------------------
# 1. Roof Parts (`tc_roof_hip_l`, `tc_roof_hip_mA`, `tc_roof_hip_mB`, `tc_roof_hip_r`)
# ---------------------------------------------------------------------------


def make_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]

    # 1. tc_roof_hip_l (2x3 = 32x48, projection hip_34, 27px vertical West side eave)
    cv_l = Canvas(2, 3, pal)
    paint_scalloped_terracotta_field(cv_l, 0, 9, 31, 43, seed=101, phase_x=0)
    paint_roof_ridge_and_eaves(cv_l, 0, 31, ridge_y=6, eave_y=44)
    for y in range(0, 44):
        if y < 6:
            cv_l.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_edge = int(round((1.0 - (y - 6) / 15.0) * 25))
            if outer_edge > 0:
                cv_l.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0  # Straight vertical side eave y=21..47 (27px >= 22px!)
        t_rib = (y - 6) / 37.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))

        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                cv_l.px(x, y, gd[1] if (y % 4 == 1) else tc[23])
            elif x == hip_rib + 1:
                cv_l.px(x, y, tc[21] if (y % 4 != 0) else rd[13])
            elif x == hip_rib + 2 and y >= 8:
                cv_l.px(x, y, rd[8] if (y % 4 == 0) else rd[12])
            elif x < hip_rib:
                # Sunlit West 3/4 hip facet — horizontal foreshortened terracotta courses
                if x == outer_edge:
                    cv_l.px(x, y, tc[12] if (y % 3 == 2) else tc[22])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_l.px(x, y, rd[11] if not v_tick else rd[7])
                    elif h_band == 0:
                        cv_l.px(x, y, gd[1] if (x == outer_edge + 1 and y % 6 == 0) else (tc[23] if not v_tick else tc[21]))
                    else:
                        cv_l.px(x, y, tc[22] if not v_tick else rd[14])
    cv_l.vline(0, 44, 47, tc[8])
    out.append((
        {
            "id": "tc_roof_hip_l",
            "name": "버들 3/4 테라코타 우진각지붕 좌측",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_l.to_image(),
    ))

    # 2. tc_roof_hip_mA (1x3 = 16x48) — pure warm terracotta span A (zero green dots!)
    cv_ma = Canvas(1, 3, pal)
    paint_scalloped_terracotta_field(cv_ma, 0, 9, 15, 43, seed=102, phase_x=0)
    paint_roof_ridge_and_eaves(cv_ma, 0, 15, ridge_y=6, eave_y=44)
    out.append((
        {"id": "tc_roof_hip_mA", "name": "버들 테라코타 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_ma.to_image(),
    ))

    # 3. tc_roof_hip_mB (1x3 = 16x48) — warm seasoned clay variation B (zero green dots!)
    cv_mb = Canvas(1, 3, pal)
    paint_scalloped_terracotta_field(cv_mb, 0, 9, 15, 43, seed=209, phase_x=0)
    paint_roof_ridge_and_eaves(cv_mb, 0, 15, ridge_y=6, eave_y=44)
    out.append((
        {"id": "tc_roof_hip_mB", "name": "버들 테라코타 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3},
        cv_mb.to_image(),
    ))

    # 4. tc_roof_hip_r (2x3 = 32x48, projection hip_34, 27px vertical East side eave)
    cv_r = Canvas(2, 3, pal)
    paint_scalloped_terracotta_field(cv_r, 0, 9, 31, 43, seed=104, phase_x=0)
    paint_roof_ridge_and_eaves(cv_r, 0, 31, ridge_y=6, eave_y=44)
    for y in range(0, 44):
        if y < 6:
            cv_r.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_inset = int(round((1.0 - (y - 6) / 15.0) * 25))
            x_end = 31 - outer_inset
            if x_end < 31:
                cv_r.hline(x_end + 1, 31, y, None)
        else:
            x_end = 31  # Straight vertical side eave y=21..47!
        t_rib = (y - 6) / 37.0
        rib_r = 31 - int(round(26 * (1.0 - t_rib) + 1 * t_rib))

        for x in range(max(0, rib_r - 1), x_end + 1):
            if x == rib_r - 1:
                cv_r.px(x, y, tc[19] if (y % 4 != 0) else rd[12])
            elif x == rib_r:
                cv_r.px(x, y, rd[6] if (y % 4 != 0) else rd[4])
            elif x > rib_r:
                # Shaded East 3/4 hip facet — horizontal foreshortened clay courses
                if x == x_end:
                    cv_r.px(x, y, tc[4])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_r.px(x, y, tc[4] if not v_tick else rd[3])
                    elif h_band == 0:
                        cv_r.px(x, y, rd[11] if not v_tick else rd[8])
                    else:
                        cv_r.px(x, y, rd[8] if not v_tick else rd[5])
    cv_r.vline(31, 44, 47, gy[6])
    out.append((
        {
            "id": "tc_roof_hip_r",
            "name": "버들 3/4 테라코타 우진각지붕 우측",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_r.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 2. Cross-Gable Parts (`tc_gable_valley_4w`, `tc_gable_slope_4w`, `tc_gable_front_4w`)
# ---------------------------------------------------------------------------


def make_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    bl = pal.ramps["blue"]
    gd = pal.ramps["gold"]

    # 5. tc_gable_valley_4w (4x2 = 64x32, role gable_valley)
    # `^` valley fold: apex y=0 at center -> y=28 at outer edges (top 6x6 corners 100% transparent,
    # while y=28..31 covers 100% of main roof's eave_y=44..47 and meets slope/front with 0px seam!)
    cv_val = Canvas(4, 2, pal)
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        yt = int(round(dx * 0.88))
        for y in range(yt, 32):
            if y == yt:
                cv_val.px(x, y, rd[7] if x < 32 else rd[3])
            elif y == yt + 1 and x not in (30, 31, 32):
                cv_val.px(x, y, rd[12] if x < 30 else rd[5])
            else:
                cv_val.px(x, y, _gable_diag_terracotta_px(cv_val, x, y))
    out.append((
        {"id": "tc_gable_valley_4w", "name": "버들 4칸 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 2},
        cv_val.to_image(),
    ))

    # 6. tc_gable_slope_4w (4x1 = 64x16, role gable_slope — exact 8px Y period -> 0px seam!)
    cv_slp = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv_slp.px(x, y, _gable_diag_terracotta_px(cv_slp, x, y))
    out.append((
        {"id": "tc_gable_slope_4w", "name": "버들 4칸 박공 사선 기와 사면", "role": "gable_slope", "w": 4, "h": 1},
        cv_slp.to_image(),
    ))

    # 7. tc_gable_front_4w (4x2 = 64x32, role gable_front — ╱╲ shingles + oak bargeboard + king-post truss!)
    cv_gf = Canvas(4, 2, pal)
    # Paint smooth cream plaster across full pediment region first (fixed y0=5 -> ZERO vertical pinstripes!)
    paint_plaster_panel(cv_gf, 2, 5, 61, 27, seed=41, top_cast_shadow=False, left_cast_shadow=False)

    # Carve outer transparency outside x=2..61 below bargeboard, and paint ╱╲ shingles + 4px bargeboard rake
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        barge_y = 2 + int(round(dx * 0.72))  # 2 at apex -> 25 at outer eaves (exact 0.72 parallel slope!)
        is_left = x < 32
        for y in range(32):
            if y < barge_y:
                cv_gf.px(x, y, _gable_diag_terracotta_px(cv_gf, x, y))
            elif y == barge_y:
                cv_gf.px(x, y, rd[6] if is_left else rd[3])  # roof-to-bargeboard drip crease
            elif y == barge_y + 1:
                cv_gf.px(x, y, tc[21] if is_left else tc[13])  # sunlit top bevel of bargeboard
            elif y == barge_y + 2:
                cv_gf.px(x, y, tc[13] if is_left else tc[9])   # warm oak bargeboard face
            elif y == barge_y + 3:
                cv_gf.px(x, y, tc[6] if is_left else tc[5])    # shaded bargeboard soffit
            elif y == barge_y + 4 and 2 <= x <= 61 and y <= 26:
                cv_gf.px(x, y, pl[4] if is_left else pl[3])    # crisp 1px soffit cast shadow onto plaster!
            elif x < 2 or x > 61:
                cv_gf.px(x, y, None)

    # Sculpted Oak King-Post Truss + Diagonal Struts inside pediment (clipped cleanly below bargeboard)
    paint_oak_brace_diag(cv_gf, 13, 26, 22, 16, plaster_shadow=True)
    paint_oak_brace_diag(cv_gf, 49, 26, 40, 16, plaster_shadow=True)
    paint_oak_post_v(cv_gf, 30, 6, 26, width=4)
    cv_gf.vline(34, 8, 26, pl[5])  # 1px king-post cast shadow on plaster
    paint_oak_post_v(cv_gf, 2, 24, 29, width=3)
    paint_oak_post_v(cv_gf, 59, 24, 29, width=3)

    # Re-stamp bargeboard over king-post apex (`x=28..35`) so bargeboard cleanly caps the king-post
    for x in range(28, 36):
        dx = int(round(abs(x - 31.5)))
        barge_y = 2 + int(round(dx * 0.72))
        is_left = x < 32
        cv_gf.px(x, barge_y, rd[6] if is_left else rd[3])
        cv_gf.px(x, barge_y + 1, tc[21] if is_left else tc[13])
        cv_gf.px(x, barge_y + 2, tc[13] if is_left else tc[9])
        cv_gf.px(x, barge_y + 3, tc[6] if is_left else tc[5])

    # Attic 4-pane chamfered oak window (x=25..38, y=13..24) + stone sill
    cv_gf.vline(39, 14, 25, pl[5])  # subtle window frame drop-shadow
    cv_gf.rect(25, 13, 38, 24, tc[7])
    cv_gf.hline(25, 38, 13, tc[13])
    cv_gf.vline(25, 13, 24, tc[12])
    cv_gf.rect(26, 14, 37, 23, tc[10])
    cv_gf.rect(27, 15, 36, 22, bl[1])
    cv_gf.px(28, 16, bl[7])
    cv_gf.px(29, 16, bl[5])
    cv_gf.px(28, 17, bl[5])
    cv_gf.px(33, 16, bl[6])
    cv_gf.rect(28, 20, 30, 21, gd[1])
    cv_gf.rect(33, 20, 35, 21, gd[0])
    cv_gf.vline(31, 14, 23, tc[12])
    cv_gf.vline(32, 14, 23, tc[7])
    cv_gf.hline(26, 37, 18, tc[11])
    cv_gf.hline(24, 39, 24, gy[19])
    cv_gf.hline(25, 38, 25, gy[11])

    # Heavy horizontal oak tie-beam (y=27..29, x=1..62) + dentil under-cornice (y=30..31, x=2..61)
    paint_oak_beam_h(cv_gf, 1, 62, 27, thickness=3, peg_step=8, peg_offset=5)
    for x in range(2, 62):
        cv_gf.px(x, 30, gy[15] if (x % 4 in (1, 2)) else gy[8])
        cv_gf.px(x, 31, tc[8] if (x % 8 in (1, 2)) else tc[6])
    out.append((
        {"id": "tc_gable_front_4w", "name": "버들 4칸 하프팀버 박공 정면", "role": "gable_front", "w": 4, "h": 2},
        cv_gf.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 3. 1F Quiet Stone Walls, 2F Airy Half-Timber Walls, & Oak Jetty Bands
# ---------------------------------------------------------------------------


def make_wall_and_band_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]

    # --- 1F Quiet Warm Limestone Walls (`thouse.png` low-contrast mortar, grounded=True) ---
    # 8. tc_wall_stone1f_l (inset=2 on left x=0..1)
    cv_sl = Canvas(1, 2, pal)
    paint_stone_wall_1f(cv_sl, 2, 0, 15, 31, seed=11, quoins_left=True, with_plinth=True, top_shadow=True)
    out.append((
        {"id": "tc_wall_stone1f_l", "name": "버들 1층 석축 외벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True},
        cv_sl.to_image(),
    ))

    # 9. tc_wall_stone1f_mA (16px seamless wrapping ashlar phase A)
    cv_sma = Canvas(1, 2, pal)
    paint_stone_wall_1f(cv_sma, 0, 0, 15, 31, seed=12, with_plinth=True, top_shadow=True, wrap_16=True)
    out.append((
        {"id": "tc_wall_stone1f_mA", "name": "버들 1층 석축 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_sma.to_image(),
    ))

    # 10. tc_wall_stone1f_mB (16px seamless wrapping ashlar phase B)
    cv_smb = Canvas(1, 2, pal)
    paint_stone_wall_1f(cv_smb, 0, 0, 15, 31, seed=29, with_plinth=True, top_shadow=True, wrap_16=True)
    out.append((
        {"id": "tc_wall_stone1f_mB", "name": "버들 1층 석축 외벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_smb.to_image(),
    ))

    # 11. tc_wall_stone1f_r (inset=2 on right x=14..15)
    cv_sr = Canvas(1, 2, pal)
    paint_stone_wall_1f(cv_sr, 0, 0, 13, 31, seed=14, quoins_right=True, with_plinth=True, top_shadow=True)
    out.append((
        {"id": "tc_wall_stone1f_r", "name": "버들 1층 석축 외벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True},
        cv_sr.to_image(),
    ))

    # --- 2F Airy Half-Timber (`Fachwerk`) Walls (`thouse.png` wide cream plaster + 3px shared seam posts!) ---
    # Shared seam-post convention across 16px bays:
    #   - Left tile ends at `x=14..15` with `[tc[13], tc[10]]` (sunlit chamfer + oak core)
    #   - Right tile begins at `x=0` with `tc[6]` + `x=1` `pl[6]` 1px cast shadow!
    #   -> Together across EVERY bay seam they form ONE clean `3px` 3D oak post `[tc[13], tc[10], tc[6]]`,
    #      leaving a spacious `13px`-wide (`x=1..13`) uninterrupted cream plaster panel with ZERO ladder clutter!
    def _paint_half_timber_base(cv: Canvas, xa: int, xb: int, seed: int) -> None:
        paint_plaster_panel(cv, xa, 3, xb, 28, seed=seed, top_cast_shadow=True, left_cast_shadow=True)
        # Top under-eave wall-plate beam (y=0..2: eave shadow y=0 -> oak beam y=1..2)
        cv.hline(xa, xb, 0, tc[5])
        cv.hline(xa, xb, 1, tc[12])
        cv.hline(xa, xb, 2, tc[7])
        # Single clean breastsummer sill rail at y=23..24 (windows rest directly on this rail, `inn.png`!)
        cv.hline(xa, xb, 23, tc[13])
        cv.hline(xa, xb, 24, tc[7])
        cv.hline(xa, xb, 25, pl[6])  # 1px subtle rail shadow onto lower plaster dado
        # Bottom sill plate (y=29..31)
        paint_oak_beam_h(cv, xa, xb, 29, thickness=3)

    # 12. tc_wall_timber2f_l (inset=2 on left x=0..1)
    cv_tl = Canvas(1, 2, pal)
    _paint_half_timber_base(cv_tl, 2, 15, seed=31)
    paint_oak_post_v(cv_tl, 2, 0, 31, width=3)
    cv_tl.vline(5, 3, 22, pl[6])
    cv_tl.vline(5, 25, 28, pl[6])
    # Shared right seam post start (`x=14..15`)
    cv_tl.vline(14, 0, 31, tc[13])
    cv_tl.vline(15, 0, 31, tc[10])
    paint_oak_brace_diag(cv_tl, 5, 11, 12, 22, plaster_shadow=True)
    cv_tl.px(3, 23, tc[17])  # oak mortise peg
    out.append((
        {"id": "tc_wall_timber2f_l", "name": "버들 2층 하프팀버 외벽 좌측", "role": "wall_left", "w": 1, "h": 2},
        cv_tl.to_image(),
    ))

    # 13. tc_wall_timber2f_mA — spacious 13px cream plaster bay with sculptural `╱` oak wind-brace
    cv_tma = Canvas(1, 2, pal)
    _paint_half_timber_base(cv_tma, 0, 15, seed=32)
    cv_tma.vline(0, 0, 31, tc[6])
    cv_tma.vline(1, 3, 22, pl[6])
    cv_tma.vline(1, 25, 28, pl[6])
    cv_tma.vline(14, 0, 31, tc[13])
    cv_tma.vline(15, 0, 31, tc[10])
    paint_oak_brace_diag(cv_tma, 2, 21, 11, 4, plaster_shadow=True)
    cv_tma.px(14, 2, tc[17])
    cv_tma.px(14, 23, tc[17])
    out.append((
        {"id": "tc_wall_timber2f_mA", "name": "버들 2층 하프팀버 사선가새 중앙 A", "role": "wall_mid", "w": 1, "h": 2},
        cv_tma.to_image(),
    ))

    # 14. tc_wall_timber2f_mB — calm, wide open cream lime-plaster bay (NO cramped cross-ladder!)
    #     Features small upper corner knee-gussets `⌜ ⌝` (`market-hall.png` / `thouse.png` elegance!)
    cv_tmb = Canvas(1, 2, pal)
    _paint_half_timber_base(cv_tmb, 0, 15, seed=48)
    cv_tmb.vline(0, 0, 31, tc[6])
    cv_tmb.vline(1, 3, 22, pl[6])
    cv_tmb.vline(1, 25, 28, pl[6])
    cv_tmb.vline(14, 0, 31, tc[13])
    cv_tmb.vline(15, 0, 31, tc[8])  # crisp warm-dark edge even when terminating a wing!
    # Subtle 3px upper corner timber gussets under top plate (`y=3..6`) leaving center wide open & airy
    cv_tmb.px(1, 3, tc[11]); cv_tmb.px(2, 3, tc[13]); cv_tmb.px(3, 3, tc[8])
    cv_tmb.px(1, 4, tc[11]); cv_tmb.px(2, 4, tc[8]);  cv_tmb.px(3, 4, pl[5])
    cv_tmb.px(1, 5, tc[8]);  cv_tmb.px(2, 5, pl[5])
    cv_tmb.px(11, 3, tc[13]); cv_tmb.px(12, 3, tc[11]); cv_tmb.px(13, 3, tc[7])
    cv_tmb.px(12, 4, tc[13]); cv_tmb.px(13, 4, tc[8])
    cv_tmb.px(13, 5, tc[7])
    cv_tmb.px(14, 2, tc[17])
    cv_tmb.px(14, 23, tc[17])
    out.append((
        {"id": "tc_wall_timber2f_mB", "name": "버들 2층 하프팀버 회반죽 중앙 B", "role": "wall_mid", "w": 1, "h": 2},
        cv_tmb.to_image(),
    ))

    # 15. tc_wall_timber2f_r (inset=2 on right x=14..15)
    cv_tr = Canvas(1, 2, pal)
    _paint_half_timber_base(cv_tr, 0, 13, seed=34)
    cv_tr.vline(0, 0, 31, tc[6])
    cv_tr.vline(1, 3, 22, pl[6])
    cv_tr.vline(1, 25, 28, pl[6])
    paint_oak_brace_diag(cv_tr, 9, 11, 2, 22, plaster_shadow=True)
    paint_oak_post_v(cv_tr, 11, 0, 31, width=3)
    cv_tr.px(12, 23, tc[17])
    out.append((
        {"id": "tc_wall_timber2f_r", "name": "버들 2층 하프팀버 외벽 우측", "role": "wall_right", "w": 1, "h": 2},
        cv_tr.to_image(),
    ))

    # --- Oak Jetty Cornice Bands (1x1 = 16x16, 8px-periodic corbels -> 0px 16px-seam!) ---
    def _paint_oak_band(cv: Canvas, xa: int, xb: int, jetty_xa: int, jetty_xb: int, mode: str, seed: int) -> None:
        paint_plaster_panel(cv, xa, 0, xb, 4, seed=seed, top_cast_shadow=False, left_cast_shadow=False)
        if mode == "left":
            paint_oak_post_v(cv, 2, 0, 4, width=3)
            cv.vline(5, 0, 4, pl[6])
            cv.vline(14, 0, 4, tc[13])
            cv.vline(15, 0, 4, tc[10])
        elif mode == "mid":
            cv.vline(0, 0, 4, tc[6])
            cv.vline(1, 0, 4, pl[6])
            cv.vline(14, 0, 4, tc[13])
            cv.vline(15, 0, 4, tc[10])
        else:
            cv.vline(0, 0, 4, tc[6])
            cv.vline(1, 0, 4, pl[6])
            paint_oak_post_v(cv, 11, 0, 4, width=3)

        # Projecting carved oak jetty bressummer molding (y=5..10)
        cv.hline(jetty_xa, jetty_xb, 5, tc[20])
        for x in range(jetty_xa, jetty_xb + 1):
            peg = (x % 8) == 3
            cv.px(x, 6, tc[17] if peg else tc[13])
            cv.px(x, 7, tc[14] if peg else tc[11])
            cv.px(x, 8, tc[9])
            cv.px(x, 9, tc[7])
            cv.px(x, 10, tc[5])
        if mode == "left":
            cv.vline(jetty_xa, 5, 10, tc[12])
        elif mode == "right":
            cv.vline(jetty_xb, 5, 10, tc[4])

        # 8px-periodic carved oak corbel brackets + quiet `thouse.png` stone under-frieze (y=11..15)
        for x in range(xa, xb + 1):
            rx8 = x % 8
            if rx8 in (2, 3):
                # Carved 2px oak corbel bracket (`tc[13]` lit left, `tc[8]` right)
                c_top = tc[13] if rx8 == 2 else tc[9]
                c_mid = tc[11] if rx8 == 2 else tc[7]
                cv.px(x, 11, c_top)
                cv.px(x, 12, c_mid)
                cv.px(x, 13, tc[6])
                cv.px(x, 14, gy[12])
            else:
                in_corbel_sh = rx8 == 4
                cv.px(x, 11, gy[6] if in_corbel_sh else gy[8])
                cv.px(x, 12, gy[10] if in_corbel_sh else pl[3])
                cv.px(x, 13, gy[12] if in_corbel_sh else pl[5])
                cv.px(x, 14, pl[3] if (x % 8 != 0) else gy[12])
            cv.px(x, 15, gy[9])
        if mode == "left":
            cv.vline(xa, 11, 15, gy[14])
        elif mode == "right":
            cv.vline(xb, 11, 15, gy[6])

    # 16. tc_band_oak_l
    cv_bl = Canvas(1, 1, pal)
    _paint_oak_band(cv_bl, 2, 15, 1, 15, "left", seed=61)
    out.append((
        {"id": "tc_band_oak_l", "name": "버들 참나무 층간 코니스 좌측", "role": "band_left", "w": 1, "h": 1},
        cv_bl.to_image(),
    ))

    # 17. tc_band_oak_m
    cv_bm = Canvas(1, 1, pal)
    _paint_oak_band(cv_bm, 0, 15, 0, 15, "mid", seed=62)
    out.append((
        {"id": "tc_band_oak_m", "name": "버들 참나무 층간 코니스 중앙", "role": "band_mid", "w": 1, "h": 1},
        cv_bm.to_image(),
    ))

    # 18. tc_band_oak_r
    cv_br = Canvas(1, 1, pal)
    _paint_oak_band(cv_br, 0, 13, 0, 14, "right", seed=63)
    out.append((
        {"id": "tc_band_oak_r", "name": "버들 참나무 층간 코니스 우측", "role": "band_right", "w": 1, "h": 1},
        cv_br.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 4. Window Parts (`tc_win_flowerbox`, `tc_win_amber_lit`)
# ---------------------------------------------------------------------------


def make_window_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    bl = pal.ramps["blue"]
    gr = pal.ramps["green"]
    gd = pal.ramps["gold"]

    # 19. tc_win_flowerbox (2x2 = 32x32, role window)
    cv_wf = Canvas(2, 2, pal)
    # Stone lintel & chamfered oak frame (x=8..23, y=4..21)
    cv_wf.hline(8, 23, 4, gy[20])
    cv_wf.hline(8, 23, 5, gy[15])
    cv_wf.px(24, 5, pl[4])
    cv_wf.hline(8, 23, 6, tc[6])
    cv_wf.rect(9, 7, 22, 20, tc[8])
    cv_wf.vline(9, 7, 20, tc[13])
    cv_wf.rect(10, 8, 21, 19, bl[2])
    # 4-pane window glass + sky reflections
    for px0, py0 in ((10, 8), (16, 8), (10, 14), (16, 14)):
        cv_wf.rect(px0, py0, px0 + 4, py0 + 4, bl[1])
        cv_wf.px(px0 + 1, py0 + 1, bl[7])
        cv_wf.px(px0 + 2, py0 + 1, bl[5])
        cv_wf.px(px0 + 1, py0 + 2, bl[5])
        cv_wf.px(px0 + 3, py0 + 3, bl[3])
    # Cross mullions
    cv_wf.vline(15, 7, 20, tc[13])
    cv_wf.hline(9, 22, 13, tc[11])
    # Open louvred oak shutters (left x=4..8, right x=23..27) + right shutter drop-shadow (x=28)
    cv_wf.vline(28, 8, 21, pl[4])
    for sx0, sun in ((4, True), (23, False)):
        cv_wf.rect(sx0, 7, sx0 + 4, 20, tc[11] if sun else tc[8])
        cv_wf.vline(sx0, 7, 20, tc[14] if sun else tc[11])
        cv_wf.vline(sx0 + 4, 7, 20, tc[6] if sun else tc[5])
        for ly in range(9, 19, 2):
            cv_wf.hline(sx0 + 1, sx0 + 3, ly, tc[6] if sun else tc[5])
            cv_wf.hline(sx0 + 1, sx0 + 3, ly + 1, tc[13] if sun else tc[10])
    # Lush flowerbox (x=7..24, y=19..26) with red/gold blossoms
    cv_wf.rect(8, 20, 23, 22, gr[2])
    for fx in range(8, 24):
        cv_wf.px(fx, 19 + (fx % 2), gr[4] if (fx % 3 != 0) else gr[1])
        cv_wf.px(fx, 21, gr[3] if (fx % 2 == 0) else gr[0])
    for bx, col in ((9, rd[2]), (12, gd[0]), (15, rd[14]), (18, gd[1]), (21, rd[2]), (14, gd[0]), (19, rd[13])):
        cv_wf.px(bx, 19, col)
        cv_wf.px(bx, 20, gr[5])
    # Planter trough + corbel brackets + subtle under-shadow
    cv_wf.rect(7, 22, 24, 25, tc[11])
    cv_wf.hline(7, 24, 22, tc[14])
    cv_wf.hline(7, 24, 25, tc[6])
    cv_wf.hline(8, 24, 26, pl[4])
    cv_wf.rect(9, 26, 10, 27, tc[8])
    cv_wf.rect(21, 26, 22, 27, tc[7])
    out.append((
        {"id": "tc_win_flowerbox", "name": "버들 덧창·꽃상자 창문", "role": "window", "w": 2, "h": 2},
        cv_wf.to_image(),
    ))

    # 20. tc_win_amber_lit (1x2 = 16x32, role window — fits cleanly inside x=2..13!)
    cv_wa = Canvas(1, 2, pal)
    cv_wa.hline(2, 13, 5, gy[20])
    cv_wa.hline(2, 13, 6, gy[14])
    cv_wa.vline(13, 7, 24, pl[3])  # subtle right recess shadow
    cv_wa.rect(3, 7, 12, 22, tc[7])
    cv_wa.vline(3, 7, 22, tc[13])
    cv_wa.hline(3, 12, 7, tc[12])
    cv_wa.rect(4, 8, 11, 21, tc[21])
    # Warm golden-amber candlelit panes
    for px0 in (4, 8):
        cv_wa.rect(px0, 8, px0 + 2, 11, gd[1])
        cv_wa.rect(px0, 12, px0 + 2, 13, gd[0])
        cv_wa.rect(px0, 15, px0 + 2, 18, gd[0])
        cv_wa.rect(px0, 19, px0 + 2, 20, tc[22])
        cv_wa.px(px0 + 1, 9, gy[25])
    # Mullions & bevelled stone sill
    cv_wa.vline(7, 7, 21, tc[9])
    cv_wa.hline(3, 12, 14, tc[9])
    cv_wa.hline(2, 13, 22, gy[20])
    cv_wa.hline(2, 13, 23, gy[15])
    cv_wa.hline(2, 13, 24, gy[9])
    out.append((
        {"id": "tc_win_amber_lit", "name": "버들 호박빛 촛불 창문", "role": "window", "w": 1, "h": 2},
        cv_wa.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# 5. Monumental Portals, Market/Forge Arcades, Skybridge, Cupola, Chimneys & Tower
# ---------------------------------------------------------------------------


def make_monumental_and_special_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    bl = pal.ramps["blue"]
    gr = pal.ramps["green"]
    gd = pal.ramps["gold"]
    tl = pal.ramps["teal"]

    # =========================================================================
    # 21. tc_portal_customs_hoist (4x3 = 64x48, role grand_portal, grounded=True)
    #     Quiet `thouse.png` limestone masonry + sculpted radial stone voussoir arch +
    #     3/4 recessed intrados shadow + 38x40px iron-strapped double customs doors + granite steps!
    # =========================================================================
    cv_cp = Canvas(4, 3, pal)
    paint_stone_wall_1f(cv_cp, 0, 0, 63, 47, seed=71, quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=False)
    paint_oak_beam_h(cv_cp, 0, 63, 0, thickness=3, peg_step=8, peg_offset=4)
    cv_cp.hline(0, 63, 3, gy[8])

    cx = 31.5
    cy_arch = 22.0
    for y in range(4, 48):
        for x in range(8, 56):
            dx = x - cx
            dy = min(0.0, y - cy_arch)
            dist = math.hypot(dx, dy * 1.18)
            in_door = (13 <= x <= 50) and (y >= 8) and (y >= cy_arch or dist <= 18.6)
            in_voussoir = (not in_door) and (
                (y < cy_arch and 18.6 < dist <= 23.6)
                or (y >= cy_arch and (9 <= x <= 12 or 51 <= x <= 54))
            )
            if in_voussoir:
                if abs(dx) < 2.6 and y < 10:
                    # Projecting dressed limestone keystone
                    col = gy[22] if y <= 5 else (gy[19] if dx < 0.8 else gy[16])
                elif y < cy_arch:
                    ang = int((math.atan2(abs(dy) + 0.5, dx) + math.pi) * 4.5)
                    is_seam = abs((math.atan2(abs(dy) + 0.5, dx) + math.pi) * 4.5 - ang) < 0.13
                    alt = (ang % 2) == 0
                    if dist >= 22.8 or dist <= 19.3:
                        col = gy[10] if dist >= 22.8 else gy[8]
                    elif is_seam:
                        col = gy[11]
                    else:
                        col = (gy[20] if dx < 4 else gy[18]) if alt else (pl[6] if dx < 4 else gy[15])
                else:
                    # Vertical dressed stone jamb quoins (`x=9..12` & `x=51..54`)
                    j_course = (y - 22) // 5
                    j_seam = ((y - 22) % 5) == 4
                    is_left_j = x <= 12
                    if j_seam:
                        col = gy[10]
                    elif x in (9, 54):
                        col = gy[12] if is_left_j else gy[8]
                    elif x in (12, 51):
                        col = gy[19] if is_left_j else gy[9]
                    else:
                        col = (gy[20] if j_course % 2 == 0 else pl[6]) if is_left_j else (gy[16] if j_course % 2 == 0 else pl[4])
                cv_cp.px(x, y, col)
            elif in_door:
                if y >= 43:
                    # 2-step dressed granite threshold stairs (`y=43..47`, botLum ~ 62 <= 95!)
                    if y == 43:
                        col = gy[19] if x < 48 else gy[16]
                    elif y == 44:
                        col = gy[9]
                    elif y == 45:
                        col = gy[15] if (x % 7 != 0) else gy[8]
                    elif y == 46:
                        col = gy[5]
                    else:
                        col = gy[1] if (x % 2 == 0) else gy[2]
                    cv_cp.px(x, y, col)
                    continue

                # Deep 3/4 arch intrados recess shadow along upper/left arch pocket (`2-3px` thick!)
                in_intrados = (y < cy_arch and dist > 16.2) or (x in (13, 14))
                if in_intrados:
                    cv_cp.px(x, y, tc[4] if (dist > 17.4 or x == 13) else tc[6])
                    continue

                is_left_leaf = x <= 31
                plank_seam = ((x - 14) % 4 == 0)
                if x == 31:
                    col = tc[13]
                elif x == 32:
                    col = tc[4]  # deep center meeting astragal shadow
                elif x == 50:
                    col = tc[6]
                elif plank_seam:
                    col = tc[7] if is_left_leaf else tc[6]
                elif ((x - 14) % 4 == 1):
                    col = tc[13] if is_left_leaf else tc[11]
                else:
                    col = (tc[12] if ((x + y) % 6 != 0) else tc[11]) if is_left_leaf else (tc[10] if ((x + y) % 6 != 0) else tc[9])
                cv_cp.px(x, y, col)

    # Wrought-iron strap hinges with rivets & brass customs ring handles
    for hy in (18, 28, 38):
        cv_cp.rect(14, hy, 26, hy + 1, gy[2])
        cv_cp.hline(15, 25, hy, gy[7])
        cv_cp.rect(37, hy, 49, hy + 1, gy[2])
        cv_cp.hline(38, 48, hy, gy[5])
        for sx in (16, 20, 24, 39, 43, 47):
            cv_cp.px(sx, hy, gy[17])
    for hx in (28, 35):
        cv_cp.rect(hx - 1, 31, hx + 1, 34, gd[0])
        cv_cp.px(hx, 32, tc[5])
        cv_cp.px(hx, 31, gd[1])

    # Projecting oak hoist cathead & iron pulley hook at keystone (x=30..33, y=2..10)
    paint_oak_post_v(cv_cp, 30, 2, 7, width=4)
    cv_cp.rect(31, 8, 32, 9, gy[17])
    cv_cp.px(31, 10, gd[0])

    # Warm glowing wrought-iron lantern on left pier (x=3..7, y=19..28) + soft bounce warmth
    for by_l in range(21, 28):
        for bx_l in (2, 8):
            cv_cp.px(bx_l, by_l, pl[6])
    cv_cp.hline(3, 8, 19, gy[2])
    cv_cp.px(5, 20, gy[2])
    cv_cp.rect(3, 21, 7, 27, gy[3])
    cv_cp.rect(4, 22, 6, 26, gd[0])
    cv_cp.rect(4, 23, 5, 25, gd[1])
    cv_cp.px(5, 24, gy[25])
    cv_cp.hline(4, 6, 28, gy[2])

    # Carved wooden customs plaque with brass scale & iron anchor emblem on right pier (x=53..61, y=19..30)
    cv_cp.rect(53, 19, 61, 30, tc[6])
    cv_cp.hline(53, 61, 19, tc[13])
    cv_cp.rect(54, 20, 60, 29, pl[10])
    cv_cp.vline(57, 21, 28, gy[3])
    cv_cp.hline(55, 59, 23, gd[0])
    cv_cp.px(55, 25, gd[0])
    cv_cp.px(59, 25, gd[0])
    cv_cp.hline(55, 59, 28, gy[3])
    cv_cp.px(57, 21, gd[1])

    # 3/4 shaded East return-wall edge (`x=62..63`) & grounded contact line
    cv_cp.vline(62, 3, 45, gy[9])
    cv_cp.vline(63, 3, 45, gy[5])
    cv_cp.hline(0, 63, 46, gy[4])
    cv_cp.hline(0, 63, 47, gy[1])

    out.append((
        {"id": "tc_portal_customs_hoist", "name": "버들 해관·창고 대아치 쌍문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True},
        cv_cp.to_image(),
    ))

    # =========================================================================
    # 22. tc_portal_carriage_canopy (5x3 = 80x48, role canopy_portal, grounded=True)
    #     v3 Complete Architectural Remaster:
    #       - True 3/4 Hipped Projecting Terracotta Canopy Roof (`y=0..14`) with `8px` vertical
    #         left/right side eaves (`y=7..14`) + sunlit West / shaded East hip facets!
    #       - Heavy carved oak bressummer beam (`y=15..18`) + 2px soffit cast shadow (`y=19..20`)!
    #       - Deeply recessed dark-shaded loggia wall (`y=19..39`, `grey[2..5]`) so the 4 bold
    #         `5-6px` cylindrical foreground oak columns POP forward in 3D!
    #       - Every column unbroken (`y=19..40`) with `2-3px` diagonal knee-braces `╲ ╱` and
    #         `market-hall.png` sculpted light-grey stone plinth pedestals `┴` (`y=40..44`)!
    #       - Broad 3-step dressed stone entrance stairway (`x=19..60, y=41..47`, `botLum <= 68`)!
    # =========================================================================
    cv_cc = Canvas(5, 3, pal)

    # A. True 3/4 Hipped Terracotta Canopy Roof (`y=1..14`, `x=1..78`)
    paint_scalloped_terracotta_field(cv_cc, 1, 3, 78, 14, seed=303, phase_x=2)
    # Flashing ridge tucked against main building wall (`y=1..2`, `x=9..70`)
    for x in range(9, 71):
        joint = (x % 4) == 0
        cv_cc.px(x, 1, tc[11] if joint else tc[8])
        cv_cc.px(x, 2, tc[19] if joint else (tc[23] if x % 2 == 0 else tc[22]))

    for y in range(1, 15):
        if y < 7:
            # Upper 3/4 back-hip flare (`y=1..6` flares from `x=9..70` out to `x=1..78`)
            outer_l = int(round(1 + (7 - y) * (8.0 / 6.0)))
        else:
            # Straight vertical 3/4 side eaves (`y=7..14` -> `8px` vertical side-eave span!)
            outer_l = 1
        outer_r = 79 - outer_l
        if outer_l > 0:
            cv_cc.hline(0, outer_l - 1, y, None)
        if outer_r < 79:
            cv_cc.hline(outer_r + 1, 79, y, None)

        # Diagonal front-left (`／`) and front-right (`＼`) hip ridge rolls
        t_h = (y - 1) / 13.0
        rib_l = int(round(10 * (1.0 - t_h) + 2 * t_h))
        rib_r = 79 - rib_l

        # Paint sunlit West 3/4 side hip facet (`outer_l .. rib_l`)
        for x in range(outer_l, rib_l + 2):
            if x == rib_l:
                cv_cc.px(x, y, gd[1] if (y % 4 == 2) else tc[23])
            elif x == rib_l + 1:
                cv_cc.px(x, y, tc[21] if (y % 3 != 0) else rd[12])
            elif x == outer_l:
                cv_cc.px(x, y, tc[12] if (y % 3 == 2) else tc[22])
            else:
                hb = (y - 1) % 3
                cv_cc.px(x, y, rd[11] if hb == 2 else (tc[23] if hb == 0 else tc[21]))

        # Paint shaded East 3/4 side hip facet (`rib_r - 1 .. outer_r`)
        for x in range(rib_r - 1, outer_r + 1):
            if x == rib_r - 1:
                cv_cc.px(x, y, tc[18] if (y % 3 != 0) else rd[11])
            elif x == rib_r:
                cv_cc.px(x, y, rd[6] if (y % 3 != 0) else rd[4])
            elif x == outer_r:
                cv_cc.px(x, y, tc[4])
            else:
                hb = (y - 1) % 3
                cv_cc.px(x, y, tc[4] if hb == 2 else (rd[10] if hb == 0 else rd[7]))

    # B. Heavy Carved Oak Canopy Bressummer Beam (`y=15..18`, `x=1..78`)
    paint_oak_beam_h(cv_cc, 1, 78, 15, thickness=4, peg_step=6, peg_offset=5)
    cv_cc.vline(1, 15, 18, tc[12])
    cv_cc.vline(78, 15, 18, tc[4])

    # C. Deeply Recessed Shaded Loggia Back Wall (`x=3..76, y=19..39`) + Shaded Porch Deck (`y=39..43`)
    #    Keep `x=0..2` and `x=77..79` transparent below roof (except flared plinths at `x=2, 77`)
    #    so the canopy portico stands out cleanly in 3/4 relief!
    for y in range(19, 40):
        is_mortar = ((y - 19) % 5) == 4
        for x in range(3, 77):
            if y == 19:
                col = gy[0]  # deep bressummer soffit shadow
            elif y == 20:
                col = gy[1]
            elif x >= 75:
                col = gy[1]  # deep East inner return shadow
            elif is_mortar:
                col = gy[2]
            else:
                v_j = ((x + ((y - 19) // 5) * 4) % 9) == 0
                col = gy[2] if v_j else (gy[4] if y >= 28 else gy[3])
            cv_cc.px(x, y, col)

    # Shaded stone loggia floor (`x=3..76, y=39..44`) behind foreground columns & flanking curb (`y=44..47`)
    for y in range(39, 48):
        for x in range(2, 78):
            if y < 40 and x in (2, 77):
                continue
            if y <= 43:
                seam = (y == 41) or ((x + (4 if y >= 41 else 0)) % 8 == 0)
                cv_cc.px(x, y, gy[5] if seam else (gy[8] if y >= 41 else gy[6]))
            elif y == 44:
                cv_cc.px(x, y, gy[14] if (2 < x < 77) else gy[8])
            elif y == 45:
                cv_cc.px(x, y, gy[7] if (x % 8 != 0) else gy[5])
            elif y == 46:
                cv_cc.px(x, y, gy[4])
            else:
                cv_cc.px(x, y, gy[1] if (x % 2 == 0) else gy[2])

    # D. Recessed Central Double Oak Carriage Doors + Glowing Transom (`x=27..52, y=20..40`)
    cv_cc.rect(26, 20, 53, 40, gy[11])  # shaded dressed-stone door surround inside loggia
    cv_cc.vline(26, 20, 40, gy[14])
    cv_cc.vline(53, 20, 40, gy[6])
    cv_cc.rect(27, 21, 52, 40, tc[6])
    # Warm candlelit 4-pane transom fanlight (`y=23..26`, cleanly below corner knee-braces!)
    cv_cc.hline(27, 52, 22, tc[8])
    for tx0 in (29, 35, 41, 47):
        cv_cc.rect(tx0, 23, tx0 + 3, 26, gd[0])
        cv_cc.rect(tx0 + 1, 23, tx0 + 2, 25, gd[1])
        cv_cc.px(tx0 + 1, 24, gy[25])
    cv_cc.hline(27, 52, 27, tc[9])
    cv_cc.hline(27, 52, 28, tc[5])
    # Sculpted double oak doors (`x=28..51, y=29..40`)
    for y in range(29, 41):
        for x in range(28, 52):
            if x == 39:
                col = tc[13]
            elif x == 40:
                col = tc[4]
            elif (x - 28) % 4 == 0:
                col = tc[6]
            elif (x - 28) % 4 == 1:
                col = tc[13] if x < 40 else tc[11]
            else:
                col = tc[11] if x < 40 else tc[9]
            cv_cc.px(x, y, col)
    for hy in (32, 37):
        cv_cc.hline(28, 37, hy, gy[2])
        cv_cc.hline(42, 51, hy, gy[2])
        for rx_s in (30, 35, 44, 49):
            cv_cc.px(rx_s, hy, gy[15])
    cv_cc.rect(37, 34, 38, 36, gd[0]); cv_cc.px(37, 34, gd[1])
    cv_cc.rect(41, 34, 42, 36, gd[0]); cv_cc.px(41, 34, gd[1])

    # E. Left Loggia Bay Warm Wrought-Iron Lantern (`x=13..17, y=22..30`) + Subtle Warm Glow on Shaded Wall
    for gy_w in range(23, 30):
        for gx_w in range(11, 20):
            if abs(gx_w - 15) + abs(gy_w - 26) <= 5:
                cv_cc.px(gx_w, gy_w, tc[6] if abs(gx_w - 15) >= 3 else tc[8])
    cv_cc.vline(15, 20, 23, gy[2])
    cv_cc.hline(13, 17, 23, gy[2])
    cv_cc.rect(13, 24, 17, 29, gy[2])
    cv_cc.rect(14, 25, 16, 28, gd[0])
    cv_cc.rect(14, 25, 15, 27, gd[1])
    cv_cc.px(15, 26, gy[25])
    cv_cc.hline(14, 16, 30, gy[1])

    # F. Right Loggia Bay Hanging Guild/Coaching Emblem Sign (`x=61..68, y=21..32`, zero text!)
    cv_cc.px(63, 20, gy[9]); cv_cc.px(66, 20, gy[9])
    cv_cc.px(63, 21, gy[12]); cv_cc.px(66, 21, gy[12])
    cv_cc.rect(61, 22, 68, 31, tc[6])
    cv_cc.hline(61, 68, 22, tc[13])
    cv_cc.rect(62, 23, 67, 30, tc[10])
    # Brass anvil/carriage-cup emblem
    cv_cc.hline(63, 66, 25, gd[1])
    cv_cc.rect(64, 26, 65, 28, gd[0])
    cv_cc.hline(63, 66, 29, gy[19])

    # G. Broad Solid Dressed-Stone Entrance Steps (`x=19..60, y=40..47` — chunky 2px treads + soft risers, ZERO dark slice!)
    #    Step 1 (`y=40..42`, `x=26..53`, directly beneath oak door sill):
    cv_cc.hline(26, 53, 40, gy[22])
    cv_cc.hline(26, 53, 41, gy[18])
    cv_cc.hline(26, 53, 42, gy[13])
    #    Step 2 (`y=43..45`, `x=21..58`):
    for sx_st in range(21, 59):
        s_joint = (sx_st % 9) == 0
        cv_cc.px(sx_st, 43, gy[16] if s_joint else gy[21])
        cv_cc.px(sx_st, 44, gy[14] if s_joint else gy[17])
        cv_cc.px(sx_st, 45, gy[11])
    #    Grounded base riser & contact shadow (`y=46..47`, `x=19..60`):
    for sx_st in range(20, 60):
        cv_cc.px(sx_st, 46, gy[6] if (sx_st % 8) != 0 else gy[4])
        cv_cc.px(sx_st, 47, gy[1] if (sx_st % 2 == 0) else gy[2])
    # Stone stair cheek blocks at `x=19..20` and `x=59..60` (`y=43..46`)
    cv_cc.rect(19, 43, 20, 45, gy[18]); cv_cc.px(19, 43, gy[22]); cv_cc.hline(19, 20, 46, gy[6])
    cv_cc.rect(59, 43, 60, 45, gy[15]); cv_cc.px(59, 43, gy[19]); cv_cc.hline(59, 60, 46, gy[5])

    # H. 4 Bold Foreground Cylindrical Oak Columns (`y=19..40` unbroken!) + Crisp `╱ ── ╲` Knee-Braces +
    #    Sculpted `market-hall.png` Light-Grey Stone Plinth Pedestals `┴` (`y=40..45`)!
    #    Side bays (`12px` wide) use `span=4` so a flat `4px` horizontal soffit separates left/right braces!
    paint_knee_brace(cv_cc, 9, 22, +1, span=4, cast_bg=gy[1])     # left outer post right brace `╱`
    paint_knee_brace(cv_cc, 20, 22, -1, span=4, cast_bg=gy[1])    # left inner post left brace `╲`
    paint_knee_brace(cv_cc, 26, 22, +1, span=4, cast_bg=tc[4])    # doorway left brace `╱`
    paint_knee_brace(cv_cc, 53, 22, -1, span=4, cast_bg=tc[4])    # doorway right brace `╲`
    paint_knee_brace(cv_cc, 59, 22, +1, span=4, cast_bg=gy[1])    # right inner post right brace `╱`
    paint_knee_brace(cv_cc, 70, 22, -1, span=4, cast_bg=gy[1])    # right outer post left brace `╲`

    for px0, pw in ((3, 6), (21, 5), (54, 5), (71, 6)):
        paint_oak_post_v(cv_cc, px0, 19, 40, width=pw)
        # Subtle capital necking shadow directly under bressummer (`y=19`)
        cv_cc.hline(px0, px0 + pw - 1, 19, tc[6])
        cv_cc.px(px0 + 1, 19, tc[9])
        # `market-hall.png` sculpted light-grey stone plinth `┴` (`y=40..45`)!
        paint_stone_column_plinth(cv_cc, px0, pw, 40, 45, flare_left=1, flare_right=1)
        # Re-anchor bottom contact shadow at `y=46..47` under plinth
        cv_cc.hline(px0 - 1, px0 + pw, 46, gy[4])
        cv_cc.hline(px0 - 1, px0 + pw, 47, gy[1])

    out.append((
        {"id": "tc_portal_carriage_canopy", "name": "버들 돌출 마차 캐노피 대문", "role": "canopy_portal", "w": 5, "h": 3, "grounded": True},
        cv_cc.to_image(),
    ))

    # =========================================================================
    # Shared v3 Market / Forge Arcade Colonnade Shell (`market-hall.png` Grade!)
    # =========================================================================
    def _make_arcade_shell(*, with_shop_transoms: bool = True) -> Canvas:
        cv = Canvas(4, 2, pal)
        # 1. Calm recessed dark-stone arcade rear wall (`y=4..17`)
        for y in range(4, 18):
            is_h_j = ((y - 4) % 4) == 3
            for x in range(64):
                if y == 4:
                    col = gy[0]
                elif y == 5:
                    col = gy[1]
                elif is_h_j:
                    col = gy[1]
                else:
                    is_v_j = ((x + ((y - 4) // 4) * 5) % 10) == 0
                    col = gy[1] if is_v_j else (gy[3] if y >= 11 else gy[2])
                cv.px(x, y, col)

        # Optional `market-hall.png` recessed green shop-transom shutters (`y=10..13`) + hanging lanterns
        if with_shop_transoms:
            for tx0, tx1 in ((8, 16), (19, 26), (37, 44), (47, 55)):
                cv.rect(tx0, 10, tx1, 13, gr[0])
                for gx_t in range(tx0, tx1 + 1):
                    if (gx_t + 1) % 3 == 0:
                        cv.px(gx_t, 11, gr[1])
                        cv.px(gx_t, 12, gr[1])
                cv.hline(tx0, tx1, 14, gy[1])
            for mx_post in (17, 45):
                cv.vline(mx_post, 8, 16, tc[5])
                cv.vline(mx_post + 1, 8, 16, tc[3])

        # Warm hanging brass arcade lanterns (`x=23, 52` or `x=52` on forge)
        lantern_xs = (23, 52) if with_shop_transoms else (52,)
        for lx_i in lantern_xs:
            cv.px(lx_i, 6, gy[5])
            cv.px(lx_i, 7, gd[0])
            cv.rect(lx_i - 1, 8, lx_i + 1, 10, gd[0])
            cv.px(lx_i, 9, gd[1])
            cv.px(lx_i, 11, tc[14])

        # 2. Receding 3/4 flagstone interior floor (`y=18..29`) + grounded curb (`y=30..31`)
        for y in range(18, 30):
            band = (y - 18) // 4
            is_h_s = ((y - 18) % 4) == 0
            base_g = gy[5] if band == 0 else (gy[8] if band == 1 else gy[11])
            seam_g = gy[3] if band == 0 else (gy[5] if band == 1 else gy[7])
            for x in range(64):
                is_v_s = ((x + (4 if band % 2 else 0)) % 8) == 0
                cv.px(x, y, seam_g if (is_h_s or is_v_s) else base_g)
        cv.hline(0, 63, 29, gy[13])
        cv.hline(0, 63, 30, gy[6])
        cv.hline(0, 63, 31, gy[2])

        # 3. Heavy `market-hall.png` Oak Bressummer Beam (`y=0..3`) with peg dowels every 6px!
        for x in range(64):
            peg = (x % 6) == 3
            cv.px(x, 0, tc[12] if peg else tc[13])
            cv.px(x, 1, tc[14] if peg else tc[11])
            cv.px(x, 2, tc[8])
            cv.px(x, 3, tc[6] if peg else tc[5])

        # 4. Chunky `2-3px` Diagonal Oak Knee-Braces `╱` and `╲` (`y=4..9`) in both arches!
        paint_knee_brace(cv, 6, 9, +1, span=6, cast_bg=gy[1])
        paint_knee_brace(cv, 28, 9, -1, span=6, cast_bg=gy[1])
        paint_knee_brace(cv, 35, 9, +1, span=6, cast_bg=gy[1])
        paint_knee_brace(cv, 57, 9, -1, span=6, cast_bg=gy[1])

        # 5. Three Bold Cylindrical Oak Columns (`x=1..5` [5px], `x=29..34` [6px], `x=58..62` [5px])
        #    + Outer jamb molding (`x=0` `tc[8]`, `x=63` `tc[5]`)
        #    + Sculpted `market-hall.png` Light-Grey Stone Plinths `┴` (`y=26..31`)!
        cv.vline(0, 4, 25, tc[8])
        cv.vline(63, 4, 25, tc[5])
        paint_oak_post_v(cv, 1, 4, 25, width=5)
        paint_oak_post_v(cv, 29, 4, 25, width=6)
        paint_oak_post_v(cv, 58, 4, 25, width=5)
        # Sculpted `┴` stone plinth pedestals (`y=26..31`) under all 3 columns!
        paint_stone_column_plinth(cv, 1, 5, 26, 31, flare_left=1, flare_right=1)   # x=0..6
        paint_stone_column_plinth(cv, 29, 6, 26, 31, flare_left=1, flare_right=1)  # x=28..35
        paint_stone_column_plinth(cv, 58, 5, 26, 31, flare_left=1, flare_right=1)  # x=57..63
        return cv

    # =========================================================================
    # 23. tc_arcade_market_bayA (4x2 = 64x32, role arcade_bay, grounded=True)
    #     Fruit & Produce Slatted Crates + Baker & Cheesemonger Stall Table
    # =========================================================================
    cv_aa = _make_arcade_shell(with_shop_transoms=True)
    # Left arch (`x=7..27`): Two stepped 3/4 open-top slatted wooden crates (`apples` + `cabbages/pears`)
    # Crate 1 (`x=8..17, y=17..28` — red apples!)
    cv_aa.rect(8, 17, 17, 22, tc[19])
    for ay in range(18, 22):
        for ax in range(9, 17):
            if (ax == 11 and ay == 18) or (ax == 15 and ay == 20):
                cv_aa.px(ax, ay, gd[1])  # glossy apple highlight
            elif ax == 13 and ay == 19:
                cv_aa.px(ax, ay, gr[3])  # tiny leaf stem
            else:
                cv_aa.px(ax, ay, rd[2] if (ax + ay) % 2 == 0 else rd[14])
    cv_aa.rect(8, 22, 17, 28, tc[12])
    cv_aa.hline(8, 17, 22, tc[21])
    cv_aa.hline(9, 16, 25, tc[7])   # horizontal crate slat groove
    cv_aa.vline(8, 22, 28, tc[14])
    cv_aa.vline(17, 22, 28, tc[8])
    cv_aa.hline(8, 17, 29, gy[4])   # crate floor shadow

    # Crate 2 (`x=18..27, y=19..29` — crisp green cabbages & pears!)
    cv_aa.rect(18, 19, 27, 24, tc[18])
    for py_i in range(20, 24):
        for px_i in range(19, 27):
            cv_aa.px(px_i, py_i, gr[6] if (px_i + py_i) % 4 == 0 else (gr[4] if (px_i + py_i) % 2 == 0 else gr[1]))
    cv_aa.rect(18, 24, 27, 29, tc[11])
    cv_aa.hline(18, 27, 24, tc[20])
    cv_aa.hline(19, 26, 27, tc[6])
    cv_aa.vline(27, 24, 29, tc[7])

    # Right arch (`x=36..56`): 3/4 Baker's Stall Table (`y=17..29`)
    cv_aa.rect(36, 17, 56, 23, tc[20])
    cv_aa.hline(36, 56, 17, tc[23])
    cv_aa.hline(36, 56, 20, tc[17])
    cv_aa.hline(36, 56, 23, tc[22])
    cv_aa.rect(36, 24, 56, 26, tc[9])
    cv_aa.hline(36, 56, 26, tc[6])
    paint_oak_post_v(cv_aa, 37, 26, 29, width=2)
    paint_oak_post_v(cv_aa, 54, 26, 29, width=2)
    # Golden cheese wheel (`x=38..42, y=15..19`)
    cv_aa.rect(38, 16, 42, 19, gd[0])
    cv_aa.hline(38, 42, 15, gd[1])
    cv_aa.hline(39, 41, 16, gd[1])
    cv_aa.px(42, 18, tc[18])
    # Two crusty scored bread loaves (`x=44..49, y=15..20`) + berry tart (`x=51..55, y=17..21`)
    cv_aa.rect(44, 15, 49, 17, tc[22]); cv_aa.hline(45, 48, 15, gd[1]); cv_aa.px(46, 16, tc[14])
    cv_aa.rect(44, 18, 49, 20, tc[21]); cv_aa.hline(45, 48, 18, gd[1]); cv_aa.px(47, 19, tc[14])
    cv_aa.rect(51, 17, 55, 20, tc[21])
    cv_aa.rect(52, 18, 54, 19, rd[2])
    cv_aa.px(52, 18, bl[7])
    out.append((
        {"id": "tc_arcade_market_bayA", "name": "버들 1층 3/4 과일·빵집 시장 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_aa.to_image(),
    ))

    # =========================================================================
    # 24. tc_arcade_market_bayB (4x2 = 64x32, role arcade_bay, grounded=True)
    #     Coopered 3/4 Elliptical-Top Oak Barrels + Tied Flour Sacks & Brass-Bound Chest
    # =========================================================================
    cv_ab = _make_arcade_shell(with_shop_transoms=True)
    # Left arch (`x=7..27`): Two upright oak casks with 3/4 elliptical wooden heads & iron bilge hoops
    for bx0, by0, bh in ((8, 16, 13), (17, 15, 14)):
        bcx_b = bx0 + 4.0
        for dy in range(3, bh):
            yy = by0 + dy
            bulge = 0 if dy >= bh - 2 else 1
            for xx in range(max(7, bx0 - bulge), min(28, bx0 + 9 + bulge)):
                sag_h = int(round(1.5 * math.sqrt(max(0.0, 1.0 - ((xx - bcx_b) / 5.0) ** 2))))
                if (dy - sag_h) in (4, bh - 4):
                    col = gy[18] if xx < bcx_b else (gy[12] if xx < bcx_b + 2.0 else gy[6])
                else:
                    col = tc[17] if xx < bcx_b - 1.5 else (tc[13] if xx < bcx_b + 1.0 else (tc[10] if xx < bcx_b + 2.8 else tc[6]))
                cv_ab.px(xx, yy, col)
        for ey_i in range(-3, 4):
            for xx in range(max(7, bx0 - 1), min(28, bx0 + 10)):
                r2_b = ((xx - bcx_b) / 4.5) ** 2 + (ey_i / 2.8) ** 2
                if r2_b <= 1.05:
                    if r2_b >= 0.72:
                        col = gy[19] if ey_i < 0 else gy[10]
                    else:
                        col = tc[22] if (ey_i <= 0 and xx < bcx_b + 1.5) else tc[18]
                    cv_ab.px(xx, by0 + 3 + ey_i, col)

    # Right arch (`x=36..56`): Tied linen grain sacks (`x=37..46`) + brass-clasped merchant chest (`x=47..56`)
    for sx0, sy0 in ((41, 16), (37, 19)):
        cv_ab.rect(sx0, sy0 + 2, sx0 + 5, sy0 + 9, pl[9])
        cv_ab.rect(sx0 + 1, sy0, sx0 + 4, sy0 + 3, pl[12])
        cv_ab.px(sx0, sy0, pl[11]); cv_ab.px(sx0 + 5, sy0, pl[8])  # tied sack ears!
        cv_ab.hline(sx0 + 1, sx0 + 4, sy0 + 2, tc[13])              # hemp rope tie
        cv_ab.vline(sx0, sy0 + 3, sy0 + 9, pl[11])
        cv_ab.vline(sx0 + 5, sy0 + 2, sy0 + 9, pl[4])
        cv_ab.hline(sx0, sx0 + 5, sy0 + 9, pl[3])
    # 3/4 wooden merchant chest (`x=47..56, y=18..29`)
    cv_ab.rect(47, 18, 56, 22, tc[20])
    cv_ab.hline(47, 56, 18, tc[23])
    cv_ab.hline(47, 56, 22, tc[21])
    cv_ab.rect(47, 23, 56, 29, tc[11])
    cv_ab.vline(47, 23, 29, tc[14])
    cv_ab.vline(56, 23, 29, tc[7])
    cv_ab.hline(47, 56, 29, tc[6])
    cv_ab.rect(51, 22, 52, 24, gd[0])
    cv_ab.px(51, 22, gd[1])
    out.append((
        {"id": "tc_arcade_market_bayB", "name": "버들 1층 3/4 오크통·보세상자 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_ab.to_image(),
    ))

    # =========================================================================
    # 24b. tc_arcade_forge_bay (4x2 = 64x32, role arcade_bay, grounded=True)
    #      Dressed-Stone Blacksmith Hearth + White-Hot Coal Bed + Steel Horn Anvil + Quench Tub
    # =========================================================================
    cv_af = _make_arcade_shell(with_shop_transoms=False)
    # Left arch (`x=7..27`): Tapered dressed-stone forge hood + glowing coal bed (`x=8..26, y=7..29`)
    for hy in range(7, 15):
        pad_h = (hy - 7) // 2
        hx0, hx1 = 11 - pad_h, 23 + pad_h
        is_c = (hy - 7) % 3 == 2
        for xx in range(hx0, hx1 + 1):
            if xx == hx0:
                col = gy[16]
            elif xx == hx1:
                col = gy[6]
            elif is_c:
                col = gy[9]
            else:
                col = gy[14] if xx < 18 else gy[11]
            cv_af.px(xx, hy, col)
    cv_af.hline(8, 26, 15, gy[18])
    # Warm stone & brick hearth base (`x=8..26, y=16..29`)
    cv_af.rect(8, 22, 26, 29, rd[8])
    for yy_f in range(22, 29):
        for xx_f in range(8, 27):
            if yy_f in (25, 28):
                cv_af.px(xx_f, yy_f, rd[4])
            elif (xx_f + (3 if yy_f >= 26 else 0)) % 6 == 0:
                cv_af.px(xx_f, yy_f, rd[5])
            else:
                cv_af.px(xx_f, yy_f, rd[11] if xx_f < 18 else rd[8])
    cv_af.hline(8, 26, 29, gy[4])
    # 3/4 stone hearth rim (`y=16..21`) + incandescent coal pit (`x=10..24, y=17..20`)!
    cv_af.rect(8, 16, 26, 21, gy[14])
    cv_af.vline(8, 16, 21, gy[18])
    cv_af.vline(26, 16, 21, gy[8])
    cv_af.rect(10, 17, 24, 20, gy[1])
    for cy_f in range(17, 21):
        for cx_f in range(11, 24):
            dist_c = abs(cx_f - 17) + abs(cy_f - 18.5)
            if dist_c <= 2.2:
                cv_af.px(cx_f, cy_f, gy[25] if (cx_f == 17 and cy_f == 18) else gd[1])
            elif dist_c <= 4.2:
                cv_af.px(cx_f, cy_f, gd[0] if (cx_f + cy_f) % 2 == 0 else tc[22])
            elif (cx_f + cy_f) % 2 == 0:
                cv_af.px(cx_f, cy_f, tc[21] if cy_f <= 18 else rd[14])
    cv_af.hline(8, 26, 21, gy[19])  # sunlit front hearth lip

    # Right arch (`x=36..56`): 3/4 Forged-Steel Horn Anvil on Oak Block + Shimmering Water Quench Tub
    cv_af.rect(39, 23, 45, 29, tc[10])
    cv_af.vline(39, 23, 29, tc[14])
    cv_af.vline(40, 23, 29, tc[13])
    cv_af.vline(45, 23, 29, tc[6])
    cv_af.hline(39, 45, 29, gy[3])
    # Anvil (`x=36..47, y=18..23`) + blacksmith hammer resting on top (`x=43..45, y=17`)
    cv_af.hline(39, 47, 18, gy[24])
    cv_af.hline(36, 47, 19, gy[19])
    cv_af.px(36, 19, gy[22])  # pointed horn tip glint
    cv_af.hline(38, 46, 20, gy[13])
    cv_af.rect(40, 21, 44, 22, gy[6])
    cv_af.vline(40, 21, 22, gy[12])
    cv_af.hline(39, 45, 23, gy[15])
    cv_af.rect(44, 16, 45, 17, gy[16]); cv_af.hline(41, 43, 17, tc[14])  # hammer on anvil!

    # Coopered water-quench tub (`x=49..56, y=17..29`)
    for yy_q in range(20, 30):
        for xx_q in range(49, 57):
            if yy_q in (22, 27):
                cv_af.px(xx_q, yy_q, gy[17] if xx_q < 53 else gy[7])
            elif yy_q == 29:
                cv_af.px(xx_q, yy_q, gy[3])
            else:
                cv_af.px(xx_q, yy_q, tc[16] if xx_q < 51 else (tc[12] if xx_q < 54 else tc[7]))
    cv_af.rect(49, 17, 56, 20, tc[19])
    cv_af.rect(50, 18, 55, 19, tl[1])
    cv_af.px(51, 18, gy[25])
    cv_af.px(54, 19, bl[5])
    out.append((
        {"id": "tc_arcade_forge_bay", "name": "버들 1층 3/4 대장간 화덕·모루 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_af.to_image(),
    ))

    # =========================================================================
    # 25. tc_skybridge_arch_2f (4x3 = 64x48, role skybridge, grounded=True)
    #     Smooth Radial Voussoir Arch + Keystone + True 3/4 Recessed Barrel-Vault Intrados!
    # =========================================================================
    cv_sb = Canvas(4, 3, pal)
    # 1. Bridge terracotta roof (`y=1..12`, zero green dots!)
    paint_scalloped_terracotta_field(cv_sb, 0, 3, 63, 9, seed=401, phase_x=0)
    paint_roof_ridge_and_eaves(cv_sb, 0, 63, ridge_y=1, eave_y=9)

    # 2. 2F Half-timber enclosed gallery (`y=13..24`) + oak jetty floor-beam (`y=24..26`)
    paint_plaster_panel(cv_sb, 0, 13, 63, 24, seed=402, top_cast_shadow=True, left_cast_shadow=False)
    cv_sb.hline(0, 63, 13, tc[5])  # roof eave soffit shadow
    paint_oak_beam_h(cv_sb, 0, 63, 14, thickness=2)
    for px0 in (0, 15, 31, 47, 62):
        paint_oak_post_v(cv_sb, px0, 14, 24, width=2)
        if px0 + 2 < 64:
            cv_sb.vline(px0 + 2, 16, 23, pl[6])
    paint_oak_brace_diag(cv_sb, 3, 23, 12, 16, plaster_shadow=True)
    paint_oak_brace_diag(cv_sb, 59, 23, 50, 16, plaster_shadow=True)
    # Two mullioned gallery windows (`x=19..27` and `x=36..44`, `y=16..22`)
    for wx0 in (19, 36):
        cv_sb.rect(wx0, 16, wx0 + 8, 22, tc[7])
        cv_sb.hline(wx0, wx0 + 8, 16, tc[13])
        cv_sb.rect(wx0 + 1, 17, wx0 + 7, 21, bl[1])
        cv_sb.px(wx0 + 2, 18, bl[7])
        cv_sb.px(wx0 + 6, 18, bl[5])
        cv_sb.px(wx0 + 2, 20, gd[1])
        cv_sb.px(wx0 + 6, 20, gd[0])
        cv_sb.vline(wx0 + 4, 16, 22, tc[12])
        cv_sb.hline(wx0, wx0 + 8, 22, gy[19])
    # Projecting oak jetty floor-beam (`y=24..26`)
    paint_oak_beam_h(cv_sb, 0, 63, 24, thickness=3, peg_step=8, peg_offset=4)

    # 3. Quiet limestone bridge spandrels & piers (`y=27..47`) + smooth segmental voussoir arch + 3/4 vault soffit!
    paint_stone_wall_1f(cv_sb, 0, 27, 63, 47, seed=403, with_plinth=True, top_shadow=True)

    # Carve 40px-wide transparent breezeway (`x=12..51` at `y=47` -> `bot_trans=40 >= 24`),
    # surrounded by radial stone voussoirs + 3px recessed 3/4 barrel-vault intrados shadow!
    acx = 31.5
    acy = 39.0
    for y in range(27, 48):
        for x in range(8, 56):
            dx = x - acx
            dy = min(0.0, y - acy)
            # Normalized elliptical radius (`rx=20.0` -> `x=12..51` clear opening below `y=39`)
            r_norm = math.hypot(dx / 20.0, dy / 10.2) if y < acy else (abs(dx) / 20.0)
            # Shaded 3/4 recessed barrel-vault underside shifted +2.5px south/down-right inside arch!
            r_vault = math.hypot((dx - 1.2) / 20.0, min(0.0, (y - (acy + 2.8))) / 10.2) if y < acy + 3 else (abs(dx - 1.2) / 20.0)

            if r_norm < 1.0:
                # Inside outer arch opening: show 3/4 recessed stone barrel-vault thickness (`r_vault >= 0.90` at top & left pier return!)
                in_vault_arch = (y < acy + 2) and (r_vault >= 0.87)
                in_left_pier_return = (y >= acy - 2) and (12 <= x <= 13) and (y <= 45)
                if in_vault_arch:
                    cv_sb.px(x, y, gy[2] if r_vault < 0.93 else gy[5])
                elif in_left_pier_return and y < 45:
                    # Note: keep y=47 (`x=12..51`) 100% transparent (`40px >= 24px`), taper return cleanly above y=45
                    cv_sb.px(x, y, gy[7] if x == 12 else gy[4])
                else:
                    cv_sb.px(x, y, None)
            elif r_norm <= 1.18 and y >= 27:
                # Smooth radial stone voussoir arch ring + central keystone (`x=29..34, y=27..30`)
                if abs(dx) <= 2.6 and y <= 30:
                    col = gy[22] if y == 27 else (gy[20] if dx < 0.8 else gy[16])
                elif y < acy:
                    ang_v = (math.atan2(abs(dy) + 0.5, dx) + math.pi) * 5.0
                    k_v = int(ang_v)
                    seam_v = abs(ang_v - k_v) < 0.14
                    if r_norm > 1.14:
                        col = gy[11]
                    elif seam_v:
                        col = gy[10]
                    else:
                        col = (gy[20] if dx < 2 else gy[18]) if (k_v % 2 == 0) else (pl[6] if dx < 2 else gy[15])
                else:
                    # Pier inner stone jambs (`x=9..11` & `x=52..54`)
                    j_seam = ((y - 39) % 4) == 3
                    if j_seam:
                        col = gy[10]
                    elif x <= 11:
                        col = gy[19] if x == 11 else gy[16]
                    else:
                        col = gy[11] if x == 52 else gy[15]
                cv_sb.px(x, y, col)

    # Sculpted grounded stone plinth caps on both piers (`x=0..11` and `x=52..63`, `y=44..47`)
    for px0, px1 in ((0, 11), (52, 63)):
        cv_sb.hline(px0, px1, 44, gy[17])
        cv_sb.hline(px0, px1, 45, gy[8])
        cv_sb.hline(px0, px1, 46, gy[4])
        cv_sb.hline(px0, px1, 47, gy[1])
    out.append((
        {"id": "tc_skybridge_arch_2f", "name": "버들 2층 하프팀버 석조 아치 구름다리", "role": "skybridge", "w": 4, "h": 3, "grounded": True},
        cv_sb.to_image(),
    ))

    # =========================================================================
    # 26. tc_crown_belfry_cupola (4x3 = 64x48, role crown, projection pavilion_34)
    #     Crisp 3/4 Indigo-Slate 4-Slope Pavilion Roof + Brass Clock + Oak Knee-Braces
    # =========================================================================
    cv_cup = Canvas(4, 3, pal)
    # Brass finial weathervane (y=0..4)
    cv_cup.vline(31, 0, 4, gd[0])
    cv_cup.vline(32, 0, 4, tc[13])
    cv_cup.hline(29, 34, 2, gd[1])
    cv_cup.px(31, 0, gd[1])

    # Narrower cream-plaster & oak clock/belfry lantern body (`x=17..46` = `30px` wide, `y=24..39`)
    paint_plaster_panel(cv_cup, 18, 24, 45, 39, seed=501, top_cast_shadow=False, left_cast_shadow=False)
    paint_oak_brace_diag(cv_cup, 11, 24, 16, 29)
    paint_oak_brace_diag(cv_cup, 52, 24, 47, 29)
    paint_oak_beam_h(cv_cup, 16, 47, 24, thickness=2)
    paint_oak_post_v(cv_cup, 17, 24, 39, width=3)
    paint_oak_post_v(cv_cup, 24, 24, 39, width=2)
    paint_oak_post_v(cv_cup, 38, 24, 39, width=2)
    paint_oak_post_v(cv_cup, 44, 24, 39, width=3)
    cv_cup.hline(17, 46, 24, tc[5])
    cv_cup.hline(17, 46, 25, tc[7])
    for lx0 in (20, 40):
        cv_cup.rect(lx0, 27, lx0 + 3, 36, tc[6])
        for ly in range(28, 36, 2):
            cv_cup.hline(lx0, lx0 + 3, ly, tc[13] if lx0 == 20 else tc[11])
    # Brass-rimmed civic clock dial (`x=27..36, y=27..36`)
    for y in range(27, 37):
        for x in range(27, 37):
            d = math.hypot(x - 31.5, y - 31.5)
            if d <= 3.6:
                cv_cup.px(x, y, gy[25] if (x < 31 and y < 31) else pl[12])
            elif d <= 4.9:
                cv_cup.px(x, y, gd[1] if (x + y < 61) else (gd[0] if (x + y < 64) else tc[13]))
    cv_cup.px(31, 31, gy[1]); cv_cup.px(31, 29, gy[1]); cv_cup.px(31, 30, gy[1])
    cv_cup.px(32, 31, gy[1]); cv_cup.px(33, 30, gy[1])

    # True 3/4 Indigo-Slate 4-Slope Pavilion Roof (`x=9..54` = `46px` wide, `y=4..23`, `12px` side eaves!)
    # Rich royal-indigo slate shingles (`market-hall.png` cupola style, crisp ridge speculars, zero chalkiness!)
    for y in range(4, 24):
        hw = 1.5 + ((y - 4) / 8.0) * 21.0 if y < 12 else 22.5
        xa, xb = int(round(31.5 - hw)), int(round(31.5 + hw))
        fh_hw = 1.0 + ((y - 4) / 19.0) * 21.5
        f_lx = 31.5 - fh_hw
        f_rx = 31.5 + fh_hw
        c_row = (y - 4) // 3
        cy_s = (y - 4) % 3
        stag_s = 2 if (c_row % 2 == 1) else 0

        for x in range(xa, xb + 1):
            tx_s = (x + stag_s) % 4
            if y == 23:
                col = bl[6] if x < 24 else (bl[4] if x < 42 else bl[1])
            elif abs(x - f_lx) < 0.85:
                col = bl[7] if cy_s != 2 else bl[5]
            elif abs(x - f_rx) < 0.85:
                col = bl[5] if y < 16 else bl[3]
            elif x < f_lx:
                # Sunlit West royal-indigo slate slope (rich indigo with sparse sky glints)
                if x == xa:
                    col = bl[5] if cy_s == 2 else bl[6]
                elif cy_s == 2:
                    col = bl[4] if tx_s == 0 else bl[5]
                else:
                    glint_w = (x == xa + 2 and y in (13, 19))
                    col = bl[7] if glint_w else (bl[6] if tx_s in (1, 2) else bl[5])
            elif x > f_rx:
                # Shaded East deep-indigo slate slope
                if x == xb or cy_s == 2:
                    col = bl[1]
                else:
                    col = bl[4] if (tx_s == 1 and cy_s == 0) else bl[2]
            else:
                # South front slate slope
                if cy_s == 2:
                    col = bl[3] if x < 34 else bl[1]
                elif tx_s == 0:
                    col = bl[4] if x < 34 else bl[2]
                else:
                    glint_f = (x == 28 and y in (12, 18))
                    col = bl[7] if glint_f else (bl[6] if x < 33 else bl[5])
            cv_cup.px(x, y, col)

    # Compact `market-hall.png` oak & lead saddle collar (`x=15..48, y=39..43`), leaving `y=44..47`
    # transparent so the cupola sits directly into the real terracotta roof shingles!
    paint_oak_beam_h(cv_cup, 16, 47, 39, thickness=3)
    cv_cup.hline(15, 48, 42, gy[12])
    cv_cup.hline(16, 47, 42, gy[15])
    cv_cup.hline(15, 48, 43, rd[6])
    cv_cup.hline(17, 46, 43, rd[12])
    out.append((
        {
            "id": "tc_crown_belfry_cupola",
            "name": "버들 3/4 사모지붕 시계·종탑 큐폴라",
            "role": "crown",
            "w": 4,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
        },
        cv_cup.to_image(),
    ))

    # =========================================================================
    # 27. tc_addon_chimney_pair (2x2 = 32x32, role="chimney_topdown" — P9 Official Gate!)
    #     `inn.png` & `thouse.png` True 3/4 Top-Down Stone Rim `□` (`maxL >= 214 >= 95`) +
    #     Deep Soot-Blackened Rectangular Flue Well `■` (`minL = 38.9 <= 50`) +
    #     Quiet Dressed Limestone Shafts (Zero Dark Brick Grid!) + Roof Flashing Collar!
    # =========================================================================
    cv_ch = Canvas(2, 2, pal)
    for x0, y_top, y_bot, seed in ((5, 1, 27, 601), (19, 3, 29, 602)):
        # 1. `6px`-tall sculpted 3/4 top-down stone chimney cap `□` (`x0-1 .. x0+9` = 11px wide)
        #    enclosing dark rectangular soot flue `■` (`x0+1 .. x0+6`, `y_top+1 .. y_top+2`, `gy[0]` L=38.9!)
        cap_l, cap_r = x0 - 1, x0 + 9
        # Back top rim (`y_top`) with chamfered outer corners
        cv_ch.hline(cap_l + 1, cap_r - 1, y_top, gy[15])
        cv_ch.hline(cap_l + 2, cap_l + 6, y_top, gy[18])
        # Left & right side rims (`y_top+1 .. y_top+2`) + dark soot flue well `■` (`gy[0]`!)
        for fy in (y_top + 1, y_top + 2):
            cv_ch.px(cap_l, fy, gy[16])
            cv_ch.px(cap_l + 1, fy, gy[20])
            # 6px-wide deep soot flue hole `■` (`gy[0]` = #262729, L=38.9 <= 50.0!)
            cv_ch.hline(cap_l + 2, cap_r - 3, fy, gy[0])
            cv_ch.px(cap_r - 3, fy, gy[1] if fy == y_top + 2 else gy[0])
            cv_ch.px(cap_r - 2, fy, gy[13])
            cv_ch.px(cap_r - 1, fy, gy[10])
            cv_ch.px(cap_r, fy, gy[6])
        # Bright sunlit front rim top face (`y_top+3`, `gy[23]` L=214.7 >= 95.0!) — completes the `□` 3/4 rim!
        cv_ch.hline(cap_l, cap_r, y_top + 3, gy[20])
        cv_ch.hline(cap_l + 1, cap_r - 3, y_top + 3, gy[23])
        cv_ch.px(cap_r, y_top + 3, gy[10])
        # Bevelled front stone fascia of cap (`y_top+4`) + neck overhang shadow (`y_top+5`)
        cv_ch.hline(cap_l, cap_r, y_top + 4, gy[14])
        cv_ch.hline(cap_l + 1, cap_r - 3, y_top + 4, gy[16])
        cv_ch.px(cap_r, y_top + 4, gy[7])
        cv_ch.hline(x0, x0 + 8, y_top + 5, gy[6])
        cv_ch.px(x0 + 7, y_top + 5, gy[4])
        cv_ch.px(x0 + 8, y_top + 5, gy[3])

        # 2. Quiet `thouse.png` dressed grey-taupe limestone shaft (`x0 .. x0+8` = 9px wide, `y_top+6 .. y_bot-1`)
        #    Left `6px` = sunlit front face (`gy[19]/gy[17]/gy[14]` + soft `gy[10]` mortar),
        #    Right `3px` = shaded 3/4 East return face (`gy[9]/gy[6]/gy[4]`)!
        for sy in range(y_top + 6, y_bot):
            ry_c = (sy - (y_top + 6)) % 4
            c_num = (sy - (y_top + 6)) // 4
            is_h_m = (ry_c == 3)
            v_split = x0 + (3 if (c_num % 2 == 0) else 4)
            for sx in range(x0, x0 + 9):
                if sx == x0:
                    col = gy[12] if is_h_m else gy[17]
                elif sx == x0 + 8:
                    col = gy[4] if is_h_m else gy[5]
                elif sx >= x0 + 6:
                    # 3/4 East shaded chimney side face
                    col = gy[6] if is_h_m else (gy[10] if sx == x0 + 6 else gy[7])
                elif is_h_m:
                    col = gy[10]
                elif sx == v_split:
                    col = gy[11]
                elif ry_c == 0:
                    col = gy[19] if sx < v_split else gy[18]
                else:
                    col = (gy[17] if (sx + c_num) % 2 == 0 else pl[5]) if sx < v_split else gy[15]
                cv_ch.px(sx, sy, col)

        # 3. Compact lead step-flashing & terracotta roof-saddle water-cut collar (`x0 .. x0+8`)
        cv_ch.hline(x0, x0 + 8, y_bot, gy[11])
        cv_ch.hline(x0 + 1, x0 + 6, y_bot, gy[14])
        cv_ch.px(x0 + 8, y_bot, gy[5])
        if y_bot + 1 <= 31:
            cv_ch.hline(x0, x0 + 8, y_bot + 1, rd[6])
            cv_ch.hline(x0 + 1, x0 + 5, y_bot + 1, rd[12])
        if y_bot + 2 <= 31:
            cv_ch.hline(x0 + 1, x0 + 7, y_bot + 2, tc[19])

    out.append((
        {"id": "tc_addon_chimney_pair", "name": "버들 3/4 연통 쌍둥이 석조 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))

    # =========================================================================
    # 28. tc_addon_harbour_crane (3x3 = 48x48, role prop_addon, grounded=True)
    #     Cylindrical Oak Mast on `market-hall.png` Stone Plinth + Jib + Cargo Crate & Cask
    # =========================================================================
    cv_cr = Canvas(3, 3, pal)
    # Sculpted stone pedestal (`x=4..22, y=42..47`, `botLum <= 66`)
    cv_cr.rect(4, 42, 22, 44, gy[16])
    cv_cr.hline(4, 22, 42, gy[20])
    cv_cr.hline(4, 22, 45, gy[8])
    cv_cr.hline(4, 22, 46, gy[4])
    cv_cr.hline(4, 22, 47, gy[1])
    paint_oak_beam_h(cv_cr, 6, 20, 39, thickness=3)
    # Vertical cylindrical oak king-mast (`x=10..14, y=4..40`) + knee struts
    paint_oak_post_v(cv_cr, 10, 4, 40, width=5)
    paint_oak_brace_diag(cv_cr, 6, 39, 10, 29)
    paint_oak_brace_diag(cv_cr, 19, 39, 14, 29)
    # Angled wooden jib boom reaching out to (41, 6)
    for i in range(30):
        bx = 12 + i
        by = 15 - (i * 9) // 29
        cv_cr.px(bx, by, tc[20])
        cv_cr.px(bx, by + 1, tc[12])
        cv_cr.px(bx, by + 2, tc[7])
    paint_oak_brace_diag(cv_cr, 14, 24, 28, 12)
    for i in range(27):
        cv_cr.px(13 + i, 5 + (i * 2) // 26, pl[6])
    # Iron pulley sheave & hoist cable
    cv_cr.rect(37, 8, 41, 12, gy[5])
    cv_cr.rect(38, 9, 40, 11, gy[18])
    cv_cr.px(39, 10, gy[2])
    cv_cr.vline(38, 12, 24, pl[7])
    cv_cr.vline(39, 12, 24, pl[4])
    cv_cr.rect(38, 23, 39, 24, gy[17])
    for i in range(5):
        cv_cr.px(38 - i, 24 + i // 2, pl[6])
        cv_cr.px(39 + i, 24 + i // 2, pl[4])
    # Suspended 3/4 wooden cargo crate (`x=31..45, y=25..38`) + dock cast shadow (`y=45..47`)
    cv_cr.rect(31, 25, 45, 28, tc[20])
    cv_cr.hline(31, 45, 25, tc[23])
    cv_cr.rect(31, 29, 45, 38, tc[7])
    cv_cr.rect(32, 29, 44, 37, tc[13])
    cv_cr.hline(32, 44, 29, tc[21])
    cv_cr.vline(32, 29, 37, tc[19])
    paint_oak_brace_diag(cv_cr, 33, 36, 42, 30)
    for cx_b in (31, 44):
        for cy_b in (25, 37):
            cv_cr.rect(cx_b, cy_b, min(45, cx_b + 1), min(38, cy_b + 1), gy[5])
    cv_cr.hline(34, 42, 45, gy[4])
    cv_cr.hline(32, 44, 46, gy[2])
    cv_cr.hline(34, 42, 47, gy[2])

    # Dockside coopered oak cask (`x=18..26, y=35..47`)
    for dy in range(3, 12):
        yy = 35 + dy
        bulge = 0 if dy >= 10 else 1
        for xx in range(19 - bulge, 26 + bulge):
            if dy in (5, 9):
                col = gy[17] if xx < 23 else gy[7]
            elif dy == 11:
                col = gy[1]
            else:
                col = tc[16] if xx < 22 else (tc[12] if xx < 24 else tc[7])
            cv_cr.px(xx, yy, col)
    cv_cr.rect(19, 35, 25, 38, tc[19])
    cv_cr.rect(20, 36, 24, 37, tc[22])
    cv_cr.hline(19, 25, 38, gy[17])

    out.append((
        {"id": "tc_addon_harbour_crane", "name": "버들 부두 목재 하역 크레인", "role": "prop_addon", "w": 3, "h": 3, "grounded": True},
        cv_cr.to_image(),
    ))

    # =========================================================================
    # 29. tc_tower_pavilion_balcony (4x4 = 64x64, role tower_top, projection pavilion_34)
    #     Quiet `thouse.png` Stone Masonry + Cantilevered Oak X-Balustrade + 3/4 Pavilion Roof
    # =========================================================================
    cv_wt = Canvas(4, 4, pal)
    # A. Lower narrower stone shaft transition (`x=11..52` = `42px` wide, `y=55..63`)
    paint_stone_wall_1f(cv_wt, 12, 55, 51, 63, seed=701, with_plinth=False, top_shadow=False)
    paint_oak_post_v(cv_wt, 11, 55, 63, width=3)
    paint_oak_post_v(cv_wt, 50, 55, 63, width=3)
    cv_wt.rect(11, 55, 52, 56, gy[4])
    cv_wt.hline(14, 49, 57, gy[8])
    for jx in (17, 25, 37, 45):
        cv_wt.rect(jx, 55, jx + 2, 57, tc[13] if jx < 32 else tc[8])
        cv_wt.px(jx, 55, tc[17])

    # B. Cantilevered Oak X-Railing Gallery Balcony (`x=6..57` = `52px` wide -> `62px` roof overhangs by `+10px` >= 8px!)
    for gx0, gx1 in ((8, 13), (50, 55)):
        for gy_b in range(35, 53):
            cv_wt.hline(gx0, gx1, gy_b, tc[5] if gy_b < 41 else (tc[8] if gy_b % 2 == 0 else tc[6]))
    paint_stone_wall_1f(cv_wt, 15, 35, 48, 52, seed=703, with_plinth=False, top_shadow=False)
    cv_wt.rect(25, 35, 38, 51, tc[7])
    cv_wt.rect(26, 36, 37, 51, gy[0])
    cv_wt.rect(6, 34, 57, 36, gy[1])
    cv_wt.hline(15, 48, 37, gy[7])
    for px0 in (6, 13, 48, 55):
        paint_oak_post_v(cv_wt, px0, 34, 54, width=3)
    paint_oak_beam_h(cv_wt, 6, 57, 53, thickness=2)
    paint_oak_beam_h(cv_wt, 6, 57, 44, thickness=2)
    for bx0, bx1 in ((9, 13), (16, 31), (32, 47), (50, 54)):
        cv_wt.vline((bx0 + bx1) // 2, 46, 52, tc[7])
        paint_oak_brace_diag(cv_wt, bx0, 46, bx1, 52)
        paint_oak_brace_diag(cv_wt, bx0, 52, bx1, 46)

    # C. True 3/4 Terracotta Barrel-Tile 4-Slope Pavilion Roof (`x=1..62` = `62px`, `y=1..33`, `22px` side eaves!)
    for y in range(1, 34):
        hw = 1.5 + ((y - 1) / 11.0) * 29.0 if y < 12 else 30.5
        xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
        fh_hw = 1.0 + ((y - 1) / 32.0) * 29.5
        f_lx = 31.5 - fh_hw
        f_rx = 31.5 + fh_hw
        course_y = (y - 1) % 4
        row_idx = (y - 1) // 4
        for x in range(xa, xb + 1):
            if y == 33:
                col = tc[14] if (x % 4 in (1, 2) and x < 44) else (tc[8] if x < 44 else tc[5])
            elif y == 32:
                col = rd[13] if (x % 4 in (1, 2) and x < 46) else rd[6]
            elif abs(x - f_lx) <= 1.05:
                col = tc[22] if course_y < 2 else rd[14]
            elif abs(x - f_rx) <= 1.05:
                col = tc[16] if course_y < 2 else rd[6]
            elif y < 12 and (x <= xa + 1 or x >= xb - 1):
                col = tc[22] if x < 32 else rd[7]
            elif x < f_lx:
                pan = (x - xa) % 3
                if course_y == 3 or pan == 0:
                    col = rd[9] if x > xa + 1 else tc[19]
                elif course_y == 0:
                    col = tc[23] if pan == 1 else tc[21]
                else:
                    col = tc[21] if pan == 1 else rd[13]
            elif x > f_rx:
                pan = (xb - x) % 3
                if course_y == 3 or pan == 0 or x == xb:
                    col = tc[4] if course_y == 3 else rd[3]
                elif course_y == 0:
                    col = rd[9] if pan == 1 else rd[7]
                else:
                    col = rd[7] if pan == 1 else rd[5]
            else:
                pan = (x + (2 if row_idx % 2 else 0)) % 4
                u_front = (x - f_lx) / max(1.0, f_rx - f_lx)
                if course_y == 3:
                    col = rd[5] if u_front < 0.65 else tc[4]
                elif pan == 0:
                    col = rd[7] if u_front < 0.62 else rd[4]
                elif pan == 1:
                    col = (tc[22] if course_y == 0 else tc[19]) if u_front < 0.58 else rd[12]
                elif pan == 2:
                    col = rd[14] if u_front < 0.62 else rd[9]
                else:
                    col = rd[11] if u_front < 0.62 else rd[6]
            cv_wt.px(x, y, col)

    out.append((
        {
            "id": "tc_tower_pavilion_balcony",
            "name": "버들 3/4 사모지붕·목조 X난간 돌출발코니 망루 상부",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
        },
        cv_wt.to_image(),
    ))

    # =========================================================================
    # 30. tc_tower_stone_base (4x3 = 64x48, role tower_base, grounded=True)
    #     Quiet `thouse.png` Warm Limestone Shaft + Oak Corner Posts + 3-Step Entrance Stair
    # =========================================================================
    cv_wb = Canvas(4, 3, pal)
    paint_stone_wall_1f(cv_wb, 12, 0, 51, 45, seed=709, with_plinth=True, top_shadow=False)
    paint_oak_post_v(cv_wb, 11, 0, 41, width=3)
    paint_oak_post_v(cv_wb, 50, 0, 41, width=3)
    # Smooth shaded East return zone (`x=46..49`) with soft mortar
    for yy in range(0, 42):
        is_mortar = yy in (5, 11, 16, 22, 28, 34, 40)
        for xx in range(46, 50):
            cv_wb.px(xx, yy, gy[8] if is_mortar else (gy[12] if xx < 48 else gy[9]))
    # Grounded dark-granite plinth (`x=10..53, y=42..45`)
    cv_wb.hline(10, 53, 42, gy[17])
    cv_wb.hline(10, 53, 43, gy[9])
    cv_wb.hline(10, 53, 44, gy[5])
    cv_wb.hline(10, 53, 45, gy[1])
    # Recessed oak-framed doorway (`x=22..41, y=18..41`)
    paint_oak_beam_h(cv_wb, 22, 41, 18, thickness=3)
    paint_oak_post_v(cv_wb, 23, 21, 41, width=2)
    paint_oak_post_v(cv_wb, 39, 21, 41, width=2)
    cv_wb.rect(25, 21, 38, 41, gy[0])
    cv_wb.vline(25, 21, 41, tc[5])
    cv_wb.hline(25, 38, 21, tc[4])
    # Projecting 3-step grounded stone entrance stair (`x=22..41, y=42..47`)
    for si, (sy, tread_c, riser_c) in enumerate(((42, gy[20], gy[9]), (44, gy[17], gy[6]), (46, gy[12], gy[1]))):
        cv_wb.hline(23, 40, sy, tread_c)
        cv_wb.hline(23, 40, sy + 1, riser_c)
        cv_wb.rect(22, sy, 23, sy + 1, gy[15] if si < 2 else gy[5])
        cv_wb.rect(40, sy, 41, sy + 1, gy[9] if si < 2 else gy[3])
    cv_wb.hline(22, 41, 47, gy[1])
    out.append((
        {
            "id": "tc_tower_stone_base",
            "name": "버들 목조기둥·석축 계단문 망루 하부 탑신",
            "role": "tower_base",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_wb.to_image(),
    ))

    return out


# ---------------------------------------------------------------------------
# Part 2 — 4 Diverse Multi-Topology Compounds
# ---------------------------------------------------------------------------


def build_compound_specs() -> list[dict[str, Any]]:
    r_mids = ["tc_roof_hip_mA", "tc_roof_hip_mB"]
    t_mids = ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"]
    s_mids = ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"]

    return [
        # 1. 18x12 xlarge skybridge_twin
        {
            "id": "bd-bgen-harbour-customs-skybridge",
            "name": "버들항 쌍둥이 해관·보세창고 & 2층 아치 구름다리",
            "topology": "skybridge_twin",
            "tier": "xlarge",
            "w": 18,
            "h": 12,
            "door": {"dx": 3, "dy": 10, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 9, "w": 1, "h": 1},
            "labels": {
                "ko": "버들항 해관",
                "en": "CUSTOMS",
                "ja": "柳港税関",
                "zh": "柳港海关",
            },
            "description": "좌측 3층 버들항 해관 본청과 우측 2층 하역 보세창고를 4칸 폭 포석 부두 도로 위 2층 아치 구름다리로 연결한 항만 복합청사.",
            "tags": ["beodeul", "harbour", "customs", "warehouse", "skybridge"],
            "passableCells": [
                [9, 8], [10, 8],
                [8, 9], [9, 9], [10, 9], [11, 9],
                [8, 10], [9, 10], [10, 10], [11, 10],
                [8, 11], [9, 11], [10, 11], [11, 11],
            ],
            "stamps": [
                # Left 3F Customs House (x=0..7, y=0..10)
                {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_flowerbox", "x": 1, "y": 4},
                {"part": "tc_win_amber_lit", "x": 3, "y": 4},
                {"part": "tc_win_amber_lit", "x": 4, "y": 4},
                {"part": "tc_win_flowerbox", "x": 5, "y": 4},
                {"macro": "band_span", "x": 0, "y": 6, "w": 8, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
                {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_mB"},
                {"part": "tc_win_amber_lit", "x": 1, "y": 7},
                {"part": "tc_win_amber_lit", "x": 6, "y": 7},
                {"macro": "wall_span", "x": 0, "y": 9, "w": 8, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_win_amber_lit", "x": 1, "y": 9},
                {"part": "tc_win_amber_lit", "x": 6, "y": 9},
                {"part": "tc_portal_customs_hoist", "x": 2, "y": 8},

                # 4-tile walkable cobble quay bridged by 2F covered arch skybridge (x=8..11, y=6..8)
                {"part": "tc_skybridge_arch_2f", "x": 8, "y": 6},

                # Right 2F Bonded Warehouse stepped 1 tile south (x=12..17, y=4..11)
                {"macro": "ridge_span", "x": 12, "y": 4, "w": 6, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
                {"macro": "wall_span", "x": 12, "y": 7, "w": 6, "left": "tc_wall_timber2f_mA", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_flowerbox", "x": 13, "y": 7},
                {"part": "tc_win_amber_lit", "x": 16, "y": 7},
                {"macro": "band_span", "x": 12, "y": 9, "w": 6, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
                {"macro": "wall_span", "x": 12, "y": 10, "w": 6, "left": "tc_wall_stone1f_mA", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_arcade_market_bayB", "x": 12, "y": 10},
                {"part": "tc_addon_harbour_crane", "x": 15, "y": 9},
            ],
        },

        # 2. 16x12 xlarge arcade_hall — 3D Forward-Stepping Central Clock-Gable Pavilion (`凸` 3/4 depth!)
        {
            "id": "bd-bgen-grand-arcade-market-hall",
            "name": "버들항 1층 개방 아케이드·돌출 시계박공 중앙 대시장홀",
            "topology": "arcade_hall",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 11, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 10, "w": 1, "h": 1},
            "labels": {
                "ko": "중앙 대시장",
                "en": "MARKET HALL",
                "ja": "中央大市場",
                "zh": "中央大市场",
            },
            "description": "좌·우 3/4 옆지붕 사면이 살아 있는 16칸 우진각 본채 앞으로 중앙 4칸 시계탑 박공익랑이 2칸 남향 돌출하고, 양옆 포석 전정 안으로 1층 과일·빵·오크통 3/4 아케이드가 열리는 대시장홀.",
            "tags": ["beodeul", "civic", "market", "arcade", "cupola"],
            "stamps": [
                # 16w Main 3/4 Hip Roof (y=2..4) + Central 3/4 Pavilion Clock-Belfry Cupola (x=6, y=0)!
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 16, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},

                # 2F Half-Timber Flanking Wings (y=5..6) + Oak Arcade Cornice (y=7) + 1F Open Market Colonnades (y=8..9)
                {"macro": "wall_span", "x": 0, "y": 5, "w": 16, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_flowerbox", "x": 1, "y": 5},
                {"part": "tc_win_amber_lit", "x": 4, "y": 5},
                {"part": "tc_win_amber_lit", "x": 11, "y": 5},
                {"part": "tc_win_flowerbox", "x": 13, "y": 5},
                {"macro": "band_span", "x": 0, "y": 7, "w": 16, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
                {"macro": "wall_span", "x": 0, "y": 8, "w": 16, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_arcade_market_bayA", "x": 1, "y": 8},
                {"part": "tc_arcade_market_bayB", "x": 11, "y": 8},

                # Central 4-Tile Forward-Stepping Gable Pavilion (`x=6..9`, projecting 2 tiles SOUTH to `y=11` -> true 3/4 `凸` depth!)
                {
                    "macro": "gable_wing",
                    "x": 6,
                    "y": 3,
                    "valley": "tc_gable_valley_4w",
                    "slope": "tc_gable_slope_4w",
                    "slopeRows": 0,
                    "front": "tc_gable_front_4w",
                },
                {"part": "tc_crown_belfry_cupola", "x": 6, "y": 0},
                {"macro": "wall_span", "x": 6, "y": 7, "w": 4, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_flowerbox", "x": 7, "y": 7},
                {"macro": "wall_span", "x": 6, "y": 9, "w": 4, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_portal_customs_hoist", "x": 6, "y": 9},
            ],
        },

        # 3. 16x13 xlarge courtyard_u
        {
            "id": "bd-bgen-coaching-inn-courtyard",
            "name": "황금마차 대여관·마구간 ㄷ자 포석 중정",
            "topology": "courtyard_u",
            "tier": "xlarge",
            "w": 16,
            "h": 13,
            "door": {"dx": 7, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "황금마차 여관",
                "en": "COACHING INN",
                "ja": "黄金馬車宿",
                "zh": "黄金马车驿馆",
            },
            "description": "북측 2층 연회장 본채 앞으로 돌출 마차 캐노피가 1칸 남향 전진하고, 좌측 4칸 객실 박공날개와 우측 4칸 마구간·오크통 박공날개가 중앙 포석 중정을 감싸는 ㄷ자 대여관.",
            "tags": ["beodeul", "inn", "tavern", "courtyard", "stable"],
            "stamps": [
                # North Tavern Main Hall (x=0..15, y=0..8 — canopy projects +1 tile south to y=9, courtyard x=4..11, y=9..12 open!)
                {"part": "tc_addon_chimney_pair", "x": 5, "y": 0},
                {"part": "tc_addon_chimney_pair", "x": 9, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 16, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_flowerbox", "x": 4, "y": 4},
                {"part": "tc_win_amber_lit", "x": 7, "y": 4},
                {"part": "tc_win_amber_lit", "x": 8, "y": 4},
                {"part": "tc_win_flowerbox", "x": 10, "y": 4},
                {"macro": "band_span", "x": 0, "y": 6, "w": 16, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
                {"macro": "wall_span", "x": 0, "y": 7, "w": 16, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_win_amber_lit", "x": 4, "y": 7},
                {"part": "tc_win_amber_lit", "x": 11, "y": 7},
                {"part": "tc_portal_carriage_canopy", "x": 5, "y": 7},

                # Forward-stepping Left 4w Guest Gable Wing (x=0..3, y=2..12) fusing via tc_gable_valley_4w
                {
                    "macro": "gable_wing",
                    "x": 0,
                    "y": 2,
                    "valley": "tc_gable_valley_4w",
                    "slope": "tc_gable_slope_4w",
                    "slopeRows": 3,
                    "front": "tc_gable_front_4w",
                },
                {"macro": "wall_span", "x": 0, "y": 9, "w": 4, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_flowerbox", "x": 1, "y": 9},
                {"macro": "wall_span", "x": 0, "y": 11, "w": 4, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_win_amber_lit", "x": 1, "y": 11},
                {"part": "tc_win_amber_lit", "x": 2, "y": 11},

                # Forward-stepping Right 4w Stable/Barrel Gable Wing (x=12..15, y=2..12) fusing via tc_gable_valley_4w
                {
                    "macro": "gable_wing",
                    "x": 12,
                    "y": 2,
                    "valley": "tc_gable_valley_4w",
                    "slope": "tc_gable_slope_4w",
                    "slopeRows": 3,
                    "front": "tc_gable_front_4w",
                },
                {"macro": "wall_span", "x": 12, "y": 9, "w": 4, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
                {"part": "tc_win_amber_lit", "x": 13, "y": 9},
                {"part": "tc_win_amber_lit", "x": 14, "y": 9},
                {"macro": "wall_span", "x": 12, "y": 11, "w": 4, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_arcade_market_bayB", "x": 12, "y": 11},
            ],
        },

        # 4. 14x10 large canopy_annex
        {
            "id": "bd-bgen-guild-canopy-forge-hall",
            "name": "대장장이·모험가 길드 본부 & 돌출 마차 캐노피",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 4, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "모험가·대장 길드",
                "en": "FORGE GUILD",
                "ja": "鍛冶・冒険者ギルド",
                "zh": "锻造冒险者公会",
            },
            "description": "쌍둥이 화덕 굴뚝이 솟은 10칸 길드 본관 남측에 5x3 돌출 마차 캐노피 현관을 내고 우측에 4칸 단층 3/4 대장간 화덕·모루 아케이드 별관을 밀착 결합한 길드 본부.",
            "tags": ["beodeul", "guild", "forge", "smithy", "canopy"],
            "stamps": [
                # 10w Main Guildhall (x=0..9, y=0..8, with 5x3 canopy projecting +1 tile south to y=9)
                {"part": "tc_addon_chimney_pair", "x": 2, "y": 0},
                {"part": "tc_addon_chimney_pair", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_mB"},
                {"part": "tc_win_flowerbox", "x": 1, "y": 4},
                {"part": "tc_win_amber_lit", "x": 4, "y": 4},
                {"part": "tc_win_amber_lit", "x": 5, "y": 4},
                {"part": "tc_win_flowerbox", "x": 7, "y": 4},
                {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
                {"macro": "wall_span", "x": 0, "y": 7, "w": 10, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_mB"},
                {"part": "tc_win_amber_lit", "x": 1, "y": 7},
                {"part": "tc_win_amber_lit", "x": 8, "y": 7},
                {"part": "tc_portal_carriage_canopy", "x": 2, "y": 7},

                # 4w Single-Storey Blacksmith Forge Wing tucked flush into main hall (`x=10..13, y=3..8`)!
                {"part": "tc_addon_chimney_pair", "x": 11, "y": 3},
                {"part": "tc_roof_hip_mA", "x": 10, "y": 4},
                {"part": "tc_roof_hip_mB", "x": 11, "y": 4},
                {"part": "tc_roof_hip_r", "x": 12, "y": 4},
                {"macro": "wall_span", "x": 10, "y": 7, "w": 4, "left": "tc_wall_stone1f_mA", "mids": s_mids, "right": "tc_wall_stone1f_r"},
                {"part": "tc_arcade_forge_bay", "x": 10, "y": 7},
            ],
        },
    ]


# ---------------------------------------------------------------------------
# In-World 1:1 Scene Renderer (Beodeul Chipset Grass/Paving + Actor1 Sprite)
# ---------------------------------------------------------------------------


def _crop_chipset_tile(chipset: Image.Image, tid: int, cols: int = 128) -> Image.Image:
    tx = (tid % cols) * TILE_SIZE
    ty = (tid // cols) * TILE_SIZE
    return chipset.crop((tx, ty, tx + TILE_SIZE, ty + TILE_SIZE))


def _load_actor1_front_sprite(actor_path: Path) -> Image.Image:
    raw = Image.open(actor_path)
    rgba = raw.convert("RGBA").crop((24, 0, 48, 32))
    arr = np.asarray(rgba).copy()
    bg = arr[0, 0, :3].copy()
    mask = (arr[:, :, 0] == bg[0]) & (arr[:, :, 1] == bg[1]) & (arr[:, :, 2] == bg[2])
    arr[mask, 3] = 0
    return Image.fromarray(arr, mode="RGBA")


def render_inworld_scene(
    comp: AssembledCompound,
    chipset: Image.Image,
    actor_sprite: Image.Image,
    out_path: Path,
) -> None:
    pad_x = 2
    pad_top = 1
    pad_bot = 3
    map_w = comp.width + pad_x * 2
    map_h = comp.height + pad_top + pad_bot

    grass = _crop_chipset_tile(chipset, 737, cols=128)
    border_stone = _crop_chipset_tile(chipset, 1509, cols=128)
    pave_tiles = [_crop_chipset_tile(chipset, tid, cols=128) for tid in (59792, 59793, 59794, 59795)]

    scene = Image.new("RGBA", (map_w * TILE_SIZE, map_h * TILE_SIZE), (0, 0, 0, 255))
    bx0, by0 = pad_x, pad_top

    for my in range(map_h):
        for mx in range(map_w):
            scene.paste(grass, (mx * TILE_SIZE, my * TILE_SIZE))

            lx = mx - bx0
            ly = my - by0
            in_plaza = False
            is_edging = False

            if 1 <= mx <= map_w - 2 and my >= by0 + comp.height - 2:
                in_plaza = True
                if mx in (1, map_w - 2) or my == map_h - 1:
                    is_edging = True

            if 0 <= lx < comp.width and 0 <= ly < comp.height:
                wcode = comp.walk_grid[ly][lx]
                if ly >= comp.height - 5 and wcode in (".", "B", "D"):
                    in_plaza = True
                elif comp.topology == "skybridge_twin" and 7 <= lx <= 12 and ly >= 7:
                    in_plaza = True
                elif comp.topology == "courtyard_u" and 4 <= lx <= 11 and ly >= 8:
                    in_plaza = True

            if in_plaza:
                pt = border_stone if is_edging else pave_tiles[((mx % 2) + 2 * (my % 2)) % 4]
                scene.paste(pt, (mx * TILE_SIZE, my * TILE_SIZE))

    scene.alpha_composite(comp.image, (bx0 * TILE_SIZE, by0 * TILE_SIZE))

    door_center_px = (bx0 + comp.door["dx"] + comp.door["w"] / 2.0) * TILE_SIZE
    door_south_py = (by0 + comp.door["dy"] + 1) * TILE_SIZE
    actor_x = int(round(door_center_px - actor_sprite.width / 2.0))
    actor_y = int(round(door_south_py + 12 - actor_sprite.height))
    scene.alpha_composite(actor_sprite, (actor_x, actor_y))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(out_path, format="PNG", optimize=True)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_roof_parts(pal))
    authored.extend(make_gable_parts(pal))
    authored.extend(make_wall_and_band_parts(pal))
    authored.extend(make_window_parts(pal))
    authored.extend(make_monumental_and_special_parts(pal))

    parts_meta: list[dict[str, Any]] = []
    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}

    for pdef, pim in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        out_png = PARTS_DIR / fname
        pim.save(out_png, format="PNG", optimize=True)
        entry = {
            **pdef,
            "file": fname,
        }
        parts_meta.append(entry)
        part_defs[pid] = entry
        part_images[pid] = pim

    # Gate check P1~P10 on all authored tc_* parts
    part_errors, part_warnings = verify_parts_collection(parts_meta, PARTS_DIR, pal)
    if part_warnings:
        print("Part warnings:", part_warnings)
    assert not part_errors, "Part gate errors:\n  - " + "\n  - ".join(part_errors)

    # Assemble & verify 4 diverse compounds (C1~C5)
    comp_specs = build_compound_specs()
    compounds: list[AssembledCompound] = []
    comp_errors: list[str] = []
    used_topologies: set[str] = set()

    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        comp_errors.extend(cerrs)
        compounds.append(comp)
        used_topologies.add(comp.topology)
        comp.image.save(ASSEMBLED_DIR / f"{comp.id}.png", format="PNG", optimize=True)

    if len(compounds) >= 3 and len(used_topologies) < 3:
        comp_errors.append(f"C4 topology diversity failed: {sorted(used_topologies)}")
    assert not comp_errors, "Compound gate errors:\n  - " + "\n  - ".join(comp_errors)

    # Render 4 crisp 1:1 in-world scenes (b1_1.png .. b1_4.png) + standalone Reference-2 Harbour Watchtower!
    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    actor_sprite = _load_actor1_front_sprite(ACTOR_PATH)
    for idx, comp in enumerate(compounds, start=1):
        render_inworld_scene(comp, chipset, actor_sprite, SCENES_DIR / f"b1_{idx}.png")

    wt_comp, _ = assemble_compound(
        {
            "id": "bd-bgen-harbour-watchtower-ref2",
            "name": "버들항 3/4 사모지붕·목조발코니 부두 망루",
            "topology": "watchtower",
            "tier": "medium",
            "w": 4,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "stamps": [
                {"part": "tc_tower_stone_base", "x": 0, "y": 4},
                {"part": "tc_tower_pavilion_balcony", "x": 0, "y": 0},
            ],
        },
        part_defs,
        part_images,
    )
    render_inworld_scene(wt_comp, chipset, actor_sprite, SCENES_DIR / "b1_watchtower.png")

    # Save meta_b1.json
    meta_doc = {
        "parts": parts_meta,
        "compounds": comp_specs,
    }
    META_PATH.write_text(json.dumps(meta_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: {len(parts_meta)} tc_* parts verified (0 errors), {len(compounds)} compounds assembled across {sorted(used_topologies)}!")
    for idx, comp in enumerate(compounds, start=1):
        print(
            f"  [{idx}] {comp.id}: {comp.width}x{comp.height} ({comp.tier}, {comp.topology}) "
            f"open_ratio={comp.open_cell_ratio:.2f} -> scenes/b1_{idx}.png"
        )


if __name__ == "__main__":
    main()
