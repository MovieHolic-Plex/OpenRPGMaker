#!/usr/bin/env python3
"""Archetype Pack 10: `10_dormer_stepped_wings` (쌍둥이 벽체 도머 · T자 단차 날개 · 비대칭 현관 박공).

Completes the classic RPG Maker 3/4 oblique silhouette grammar from Reference Image 6:
  1. `house_01_twin_wall_dormers.png` (12w×6h town house — Twin Flush Eave-Breaking Wall-Dormer Gables, Image 6 #14)
     - Flush warm cream-plaster gables rise cleanly through the horizontal terracotta eave line (`y=2 -> y=1`),
       intersecting the main scalloped clay roof along crisp `^` valleys with zero horizontal eave break underneath.
  2. `house_02_t_stepped_wings.png` (12w×8h guildhouse — T-Stepped Tall 2F Center + Twin Low 1F Wings, Image 6 #3)
     - Tall central 2F pavilion (`x=4..7`) steps up 2 tiles at the ridge AND steps forward 1 tile (`y=7`) at the ground
       threshold, flanked by symmetric lower/recessed 1F wings (`x=0..3`, `x=8..11`) with realistic 3/4 east cast shadows.
  3. `house_03_asym_vestibule.png` (10w×9h manor — Steep 7w Tall Gable + Left-Offset 4w Vestibule Gable + 3w Right 1F Annex, Image 6 #2 + #17)
     - 3 stepped ground baselines (`y=8` left-offset vestibule -> `y=7` main steep gable -> `y=6` right 1F annex)
       with true parallel `╱ ╲` wall-flashing intersection and crisp 3/4 east drop shadows across each recessed plane.

Strict compliance:
  - Locked palette `harness/building-gen/palettes/beodeul-city.json` (`pv=0`, `av=0`, `#000000=0px`, `dark0 <= 0.28`).
  - True 2-Layer RPG Maker compilation (`lower` intact walls/roofs + `upper` windows/cavities/dormer-valleys, `pixelDiffVsFlat=0`).
  - Reuses shared `parts_v2/` cavities, 4-frame doors, lanterns, and modular windows.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[4]
BGEN_ROOT = REPO / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.combinator import (  # noqa: E402
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
    V2_EXTRA_PARTS,
)
from building_gen.gates import verify_part_role_rules, verify_parts_collection  # noqa: E402
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image  # noqa: E402

PAL_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
SHARED_PARTS_V1_DIR = REPO / "tiledata" / "beodeul-city" / "bgen-v1" / "parts"
PARTS_V2_DIR = REPO / "tiledata" / "beodeul-city" / "bgen-v1" / "parts_v2"

OUT_ROOT = REPO / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "10_dormer_stepped_wings"
PARTS_DIR = OUT_ROOT / "parts"

GRASS_TILE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-modular/grass_tile.png"
)
HERO_SPRITE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-v2/hero_24x32.png"
)

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
PALETTE = load_palette(PAL_PATH)
ALLOWED_RGB: set[RGB] = set(PALETTE.allowed_rgb)


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `beodeul-city.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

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

    def add_wall_shadow(self, shd_rgb: RGB) -> None:
        """Crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
        orig_op = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig_op[y, x]:
                    continue
                has_left = x > 0 and orig_op[y, x - 1]
                has_top = y > 0 and orig_op[y - 1, x]
                if has_left or has_top:
                    self.px(x, y, shd_rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# =============================================================================
# SHARED BEODEUL ROOF, GABLE SHINGLE & WARM PLASTER / LIMESTONE SURFACE SHADERS
# =============================================================================

def horiz_terracotta_shingle_px(
    pal: LoadedPalette,
    x: int,
    y_roof: int,
    *,
    seed: int = 102,
    shade_bias: int = 0,
) -> RGB:
    """Seamless 16px-periodic Beodeul scalloped terracotta roof shingle at `y_roof in 9..43`."""
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]

    ry = max(0, y_roof - 9)
    span_h = 34
    course = ry // 4
    cy = ry % 4
    stag = 2 if (course % 2 == 1) else 0
    v_frac = min(1.0, ry / span_h)

    # Wrap tile_col mod 4 inside each 16px bay so adjacent roof tiles join with 0.00px seam!
    gx = (x % 16) + stag
    tile_col = (gx // 4) % 4
    tx = gx % 4
    h = _hash2(tile_col, course, seed)

    upper_crowns = (tc[23], tc[22], tc[23], tc[21], tc[22], tc[20], tc[23], tc[21])
    mid_crowns = (tc[22], tc[21], tc[22], tc[19], tc[21], tc[23], tc[18], tc[20])
    lower_crowns = (tc[21], tc[19], tc[20], tc[17], tc[22], tc[19], tc[16], tc[21])
    mid_reds = (rd[14], rd[13], rd[12], tc[16], rd[14], rd[11], tc[15], rd[13])
    deep_shd = (rd[5], rd[6], rd[4], rd[7], rd[5], rd[8])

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
        return overlap if tx == 0 else crown
    if cy == 1:
        if tx == 0:
            return body if (h & 1) else overlap
        return crown if tx in (1, 2) else body
    if cy == 2:
        if tx == 0:
            return overlap
        return body if tx in (1, 2) else (rd[12] if shade_bias >= 0 else rd[8])
    if tx in (1, 2):
        return rd[13] if (v_frac < 0.5 and shade_bias >= 0) else (rd[11] if shade_bias >= 0 else rd[7])
    return overlap


def horiz_roof_ridge_or_eave_px(pal: LoadedPalette, x: int, y_roof: int, *, shade_bias: int = 0) -> RGB | None:
    """Horizontal terracotta ridge roll (`y_roof=6..8`) and oak/dentil eave (`y_roof=44..47`)."""
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]
    xm = x % 16

    if y_roof < 6:
        return None
    if 6 <= y_roof <= 8:
        joint = (xm % 4) == 0
        if shade_bias < 0:
            if y_roof == 6:
                return tc[6] if joint else tc[5]
            if y_roof == 7:
                return tc[13] if not joint else tc[10]
            return rd[4] if joint else rd[7]
        if y_roof == 6:
            return tc[11] if joint else tc[8]
        if y_roof == 7:
            if joint:
                return tc[19]
            return gd[1] if (xm % 8 == 2) else (tc[23] if (xm % 2 == 1) else tc[22])
        return rd[6] if joint else rd[12]

    if 44 <= y_roof <= 47:
        dentil = (xm % 4) in (1, 2)
        if shade_bias < 0:
            if y_roof == 44:
                return rd[7] if dentil else rd[3]
            if y_roof == 45:
                return tc[5] if dentil else tc[4]
            if y_roof == 46:
                return gy[10] if dentil else gy[5]
            return gy[6]
        if y_roof == 44:
            return rd[12] if dentil else rd[5]
        if y_roof == 45:
            return tc[8] if dentil else tc[5]
        if y_roof == 46:
            return gy[15] if dentil else gy[8]
        return tc[6] if (xm % 8 == 0) else gy[11]

    return horiz_terracotta_shingle_px(pal, x, y_roof, shade_bias=shade_bias)


def diag_gable_terracotta_px(
    pal: LoadedPalette,
    x: int,
    y: int,
    *,
    center_x: float,
    slope: float = 0.72,
    outer_w: int = 64,
    outer_verge: bool = True,
) -> RGB:
    """3/4 top-left lit `╱ ╲` diagonal-course terracotta shingles for cross-gables, dormers & steep gables."""
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gd = pal.ramps["gold"]

    if outer_verge:
        if x == 0:
            return tc[11]
        if x == 1:
            return tc[22] if (y % 4 != 0) else rd[12]
        if x == outer_w - 2:
            return rd[9] if (y % 4 != 0) else rd[5]
        if x == outer_w - 1:
            return tc[4]

    r_l = int(math.floor(center_x)) - 1
    r_joint = (y % 4) == 0
    if x == r_l:
        return tc[19] if r_joint else tc[23]
    if x == r_l + 1:
        return tc[17] if r_joint else (gd[1] if (y % 8 == 2) else tc[22])
    if x == r_l + 2:
        return rd[11] if r_joint else tc[16]
    if x == r_l + 3:
        return rd[4] if (y % 4 in (0, 3)) else rd[6]

    dx = int(round(abs(x - center_x)))
    shift = int(round(dx * slope))
    d = y - shift
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < r_l:
        # Sunlit West `╱` slope
        if c_mod == 0:
            return rd[8] if sx == 0 else rd[11]
        if c_mod == 3:
            if sx == 1:
                return gd[1] if (course == 0 and (x % 12 == 5)) else tc[23]
            return tc[23] if sx == 2 else tc[21]
        if sx == 0:
            return rd[11] if c_mod == 1 else rd[13]
        if c_mod == 1:
            return tc[21] if sx == 1 else tc[19]
        return tc[22] if sx in (1, 2) else rd[14]
    else:
        # Shaded East `╲` slope
        if c_mod == 0:
            return rd[3] if sx == 0 else rd[4]
        if c_mod == 3:
            return tc[14] if (sx == 1 and course == 0) else (rd[12] if sx in (1, 2) else rd[9])
        if sx == 0:
            return rd[5]
        if c_mod == 1:
            return rd[7] if course == 1 else rd[6]
        return rd[9] if sx in (1, 2) else rd[7]


def cream_plaster_px(pal: LoadedPalette, x: int, y: int, *, seed: int = 31, shade: int = 0) -> RGB:
    """Warm Beodeul cream lime-plaster (`thouse.png` family) with subtle 16px-seamless lime trowel grain."""
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    xm = x % 16
    ym = y % 16
    h = _hash2(xm, ym, seed)
    diag_tick = (_hash2((xm + ym) // 2, ym // 3, seed + 7) % 19 == 0) and ((xm + ym) % 4 == 0)

    if shade < 0:
        # Smooth, calm warm-taupe 3/4 East cast drop-shadow on plaster (ZERO checkerboard dither!)
        if shade <= -3:
            return gy[9] if (h % 9 == 0) else pl[0]
        if shade == -2:
            return pl[0] if (h % 6 == 0) else pl[1]
        return pl[4] if (h % 5 != 0) else pl[5]

    if diag_tick:
        return pl[6] if (h & 1) else pl[7]
    if h % 13 == 0:
        return pl[12]
    if h % 7 == 0:
        return pl[11]
    if h % 17 == 0:
        return pl[8]
    return pl[10] if ((xm + ym) % 3 != 0) else pl[9]


def paint_plaster_quoin(
    cv: Canvas,
    side: str,
    y0: int,
    y1: int,
    *,
    y_phase: int = 0,
    plinth_top: int = 9999,
    flush_outer: bool = False,
) -> None:
    """Alternating long-and-short dressed limestone corner quoins (`l`: `x=2..7`, `r`: `x=8..13`)."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]

    for y in range(y0, min(y1 + 1, plinth_top)):
        yg = y + y_phase
        ci = yg // 6
        ry = yg % 6
        qw = 6 if (ci % 2 == 0) else 4
        is_mortar = (ry == 5) and (y + 1 < plinth_top)

        if side == "l":
            qx0 = 2
            qx1 = 2 + qw - 1
            if flush_outer:
                # Recessed wing-abutment flashing joint on `x=0..1` (100% opaque, zero grass pinhole!)
                cv.px(0, y, gy[6] if ry == 5 else gy[9])
                cv.px(1, y, pl[1] if ry == 5 else pl[3])
            for x in range(qx0, qx1 + 1):
                if x == qx0 and not flush_outer:
                    cv.px(x, y, gy[12] if is_mortar else gy[17])
                elif is_mortar:
                    cv.px(x, y, pl[2])
                elif x == qx1:
                    cv.px(x, y, pl[4])
                elif ry == 0 or x == qx0 + 1:
                    cv.px(x, y, gy[23] if not flush_outer else gy[22])
                else:
                    cv.px(x, y, gy[20] if ry < 4 else pl[6])
        else:
            qx1 = 13
            qx0 = 13 - qw + 1
            if flush_outer:
                # Crisp 2px East step drop-shadow at `x=14..15` onto adjacent lower right wing!
                cv.px(14, y, gy[5] if ry == 5 else gy[7])
                cv.px(15, y, gy[4] if ry == 5 else gy[6])
            for x in range(qx0, qx1 + 1):
                if x == qx1 and not flush_outer:
                    cv.px(x, y, gy[7] if is_mortar else gy[9])
                elif is_mortar:
                    cv.px(x, y, gy[12])
                elif x == qx0:
                    cv.px(x, y, pl[4])
                elif ry == 0:
                    cv.px(x, y, gy[19])
                else:
                    cv.px(x, y, gy[16] if x < qx1 - 1 else gy[12])


def paint_grounded_granite_plinth(cv: Canvas, x0: int, x1: int, y_bot: int, *, seed: int = 11) -> None:
    """4px dark-granite water-table plinth (`y_bot-3 .. y_bot`, `botLum ~ 60 <= 95` for Gate P8)."""
    gy = cv.ramps["grey"]
    pt = y_bot - 3
    for x in range(x0, x1 + 1):
        joint = ((x + 3) % 8 == 0) and (x0 < x < x1)
        cv.px(x, pt, gy[11] if joint else (gy[19] if (x % 8 == 1) else gy[16]))
        cv.px(x, pt + 1, gy[5] if joint else gy[8])
        cv.px(x, pt + 2, gy[2] if joint else gy[4])
        cv.px(x, pt + 3, gy[1] if ((x + seed) % 3 == 0) else gy[2])


def paint_under_eave_shadow(cv: Canvas, x0: int, x1: int, y0: int = 0) -> None:
    """Soft 3px horizontal under-eave shadow cast by terracotta roof cornice onto plaster wall."""
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    for x in range(x0, x1 + 1):
        cv.px(x, y0, tc[6] if (x % 4 == 0) else gy[8])
        cv.px(x, y0 + 1, pl[2] if (x % 3 != 0) else pl[1])
        if x0 < x < x1:
            cv.px(x, y0 + 2, pl[5] if (x % 2 == 0) else pl[6])


def fill_warm_lit_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm radial candlelight gradient (zero barcode stripes)."""
    gd = cv.ramps["gold"]
    tc = cv.ramps["terracotta"]
    cx = (x0 + x1) / 2.0
    cy = y0 + (y1 - y0) * 0.56
    rx = max(1.0, (x1 - x0 + 1) / 2.0)
    ry = max(1.0, (y1 - y0 + 1) / 2.0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if y == y0:
                col = tc[11] if d > 0.65 else tc[16]
            elif d < 0.42:
                col = gd[1]
            elif d < 0.75:
                col = gd[0] if ((x + y) % 5 != 0) else gd[1]
            elif d < 0.96:
                col = tc[23]
            else:
                col = tc[16]
            cv.px(x, y, col)


# =============================================================================
# 1. MODULAR ROOF PARTS (`dw_roof_*` — Verge Ends, Mid Spans, Wing Step Joins)
# =============================================================================

def build_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]

    # 1. dw_roof_verge_l (1x3 = 16x48): Straight classic RPG Maker left gable-verge roof (`2px` wall overhang!)
    cv_vl = Canvas(1, 3, pal)
    for y in range(6, 48):
        for x in range(16):
            cv_vl.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=0))
        # Sculpted sunlit West terracotta verge coping + oak barge trim (`x=0..2`)
        if 6 <= y <= 43:
            joint = (y % 5) == 0
            cv_vl.px(0, y, tc[10] if joint else tc[13])
            cv_vl.px(1, y, tc[21] if joint else (gd[1] if y % 8 == 3 else tc[23]))
            cv_vl.px(2, y, rd[11] if joint else tc[18])
        else:
            cv_vl.px(0, y, tc[7])
            cv_vl.px(1, y, gy[17] if y == 46 else tc[14])
    out.append((
        {"id": "dw_roof_verge_l", "name": "직선 박공마구리 테라코타 지붕 좌측", "role": "roof_left", "w": 1, "h": 3},
        cv_vl.to_image(),
    ))

    # 2. dw_roof_mid_a (1x3 = 16x48): Seamless horizontal terracotta roof mid A
    cv_ma = Canvas(1, 3, pal)
    for y in range(6, 48):
        for x in range(16):
            cv_ma.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=0))
    out.append((
        {"id": "dw_roof_mid_a", "name": "테라코타 수평 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_ma.to_image(),
    ))

    # 3. dw_roof_mid_b (1x3 = 16x48): Seasoned clay variation B (clean straight ridge!)
    cv_mb = Canvas(1, 3, pal)
    for y in range(6, 48):
        for x in range(16):
            if 9 <= y <= 43:
                cv_mb.px(x, y, horiz_terracotta_shingle_px(pal, x, y, seed=211, shade_bias=0))
            else:
                cv_mb.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=0))
    out.append((
        {"id": "dw_roof_mid_b", "name": "테라코타 수평 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3},
        cv_mb.to_image(),
    ))

    # 4. dw_roof_verge_r (1x3 = 16x48): Straight classic RPG Maker right gable-verge roof (`2px` wall overhang!)
    cv_vr = Canvas(1, 3, pal)
    for y in range(6, 48):
        for x in range(16):
            cv_vr.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=0))
        # Shaded East terracotta verge coping + return (`x=13..15`)
        if 6 <= y <= 43:
            joint = (y % 5) == 0
            cv_vr.px(13, y, rd[8] if joint else rd[12])
            cv_vr.px(14, y, rd[4] if joint else tc[10])
            cv_vr.px(15, y, tc[4])
        else:
            cv_vr.px(14, y, gy[8] if y == 46 else tc[5])
            cv_vr.px(15, y, tc[4])
    out.append((
        {"id": "dw_roof_verge_r", "name": "직선 박공마구리 테라코타 지붕 우측", "role": "roof_right", "w": 1, "h": 3},
        cv_vr.to_image(),
    ))

    # 5. dw_roof_wing_join_r (1x3 = 16x48): Left-wing inner right roof abutment (tucks flush into tall central 2F wall)
    cv_jr = Canvas(1, 3, pal)
    for y in range(6, 48):
        for x in range(16):
            cv_jr.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=0))
        # Lead step-flashing collar (`x=14..15`) abutting central 2F masonry
        cv_jr.px(14, y, gy[13] if (y % 6 != 0) else gy[8])
        cv_jr.px(15, y, gy[6])
    out.append((
        {"id": "dw_roof_wing_join_r", "name": "좌측 단차 날개 지붕 벽체 접합부", "role": "roof_right", "w": 1, "h": 3},
        cv_jr.to_image(),
    ))

    # 6. dw_roof_wing_join_l (1x3 = 16x48): Right-wing inner left roof abutment (with 3/4 East cast shadow!)
    cv_jl = Canvas(1, 3, pal)
    for y in range(6, 48):
        # Diagonal-vertical 3/4 sun shadow cast by taller left block (`w_shd = 5..7px`)
        shd_w = 5 + ((y - 6) // 14)
        for x in range(16):
            if x == 0:
                cv_jl.px(x, y, gy[5])  # lead flashing against tall block
            elif x == 1:
                cv_jl.px(x, y, gy[9] if (y % 6 != 0) else gy[6])
            elif x < shd_w:
                cv_jl.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=-1))
            elif x == shd_w and 9 <= y <= 43:
                # Soft warm penumbra transition
                cv_jl.px(x, y, rd[11] if (y % 2 == 0) else tc[15])
            else:
                cv_jl.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y, shade_bias=0))
    out.append((
        {"id": "dw_roof_wing_join_l", "name": "우측 단차 날개 지붕 음영 접합부", "role": "roof_left", "w": 1, "h": 3},
        cv_jl.to_image(),
    ))

    return out


# =============================================================================
# 2. SIGNATURE SILHOUETTE PARTS:
#    - `dw_wall_dormer_3w` (3x2): Flush Eave-Breaking Wall-Dormer Gable (Image 6 #14!)
#    - `dw_tall_gable_7w` (7x5): Steep 3/4 Front-Facing Tall Gable (Image 6 #2!)
#    - `dw_vestibule_gable_4w` (4x2): Forward-Jutting Vestibule Gable (Image 6 #2/#13!)
# =============================================================================

def build_wall_dormer_3w(pal: LoadedPalette) -> tuple[dict[str, Any], Image.Image]:
    """`3x2` (`48x32`) Flush Eave-Breaking Wall-Dormer Gable (`Image 6 #14`).

    Placed at `y=1..2` (`y_roof = 16..47`) over `dw_roof_mid_*` (`y=0..2`):
      - `ry=0` (`y=0..15`): `^` valley flares from `(x=23.5, y=2)` down to `(x=0, y=15)` & `(x=47, y=15)`.
        Above the `^` valley is 100% transparent so the `lower`-layer horizontal roof shows seamlessly!
      - `ry=1` (`y=16..31`): 100% OPAQUE (`alpha=255`) across all 3 cells! Outer corners carry matching
        horizontal roof shingles + 2px eave margin (`x=0..1`, `x=46..47`), while `x=2..45` opens into a
        flush warm cream-plaster gable triangle with `╱ ╲` oak rake bargeboards and ZERO horizontal eave line!
    """
    cv = Canvas(3, 2, pal)
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    pl = pal.ramps["plaster"]
    cx = 23.5

    for y in range(32):
        y_roof = y + 16  # 16..47 on main 3h roof
        for x in range(48):
            dx = abs(x - cx)
            # Continuous diagonal `^` valley from ridge peak (x=23.5, y=2) straight down to outer eaves (x=1,46, y=27)!
            y_val = 2 + int(round(dx * (25.0 / 22.5)))
            # Front `╱ ╲` dormer bargeboard top edge: y=10 at apex -> y=26 at x=2,45 -> y=28 at x=0,47
            y_barge = 10 + int(round(dx * 0.75))
            is_left = x < cx

            if y < 16:
                # Top tile row (`ry=0`): transparent outside `^` valley so lower-layer roof shows!
                if y < y_val:
                    cv.px(x, y, None)
                    continue
                if y == y_val:
                    cv.px(x, y, rd[8] if is_left else rd[3])
                elif y == y_val + 1 and dx > 2.0:
                    cv.px(x, y, rd[13] if is_left else rd[5])
                elif y < y_barge:
                    cv.px(x, y, diag_gable_terracotta_px(pal, x, y, center_x=cx, slope=0.75, outer_w=48, outer_verge=False))
                elif y == y_barge:
                    cv.px(x, y, rd[6] if is_left else rd[3])
                elif y == y_barge + 1:
                    cv.px(x, y, tc[21] if is_left else tc[13])
                elif y == y_barge + 2:
                    cv.px(x, y, tc[13] if is_left else tc[9])
                elif y == y_barge + 3:
                    cv.px(x, y, tc[6] if is_left else tc[5])
                else:
                    cv.px(x, y, pl[5] if y == y_barge + 4 else cream_plaster_px(pal, x, y, seed=31))
            else:
                # Bottom tile row (`ry=1`, y=16..31): 100% OPAQUE (`alpha=255`) for clean 2-layer lower/upper split!
                if x <= 1 or x >= 46:
                    # Seamless horizontal roof shingles & horizontal eave (`y_roof=32..47`) outside dormer cheeks!
                    cv.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y_roof, shade_bias=0))
                elif y < y_val:
                    cv.px(x, y, horiz_roof_ridge_or_eave_px(pal, x, y_roof, shade_bias=0))
                elif y == y_val and y < y_barge:
                    cv.px(x, y, rd[8] if is_left else rd[3])
                elif y == y_val + 1 and y < y_barge and dx > 2.0:
                    cv.px(x, y, rd[13] if is_left else rd[5])
                elif y < y_barge:
                    cv.px(x, y, diag_gable_terracotta_px(pal, x, y, center_x=cx, slope=0.75, outer_w=48, outer_verge=False))
                elif y == y_barge:
                    cv.px(x, y, rd[6] if is_left else rd[3])
                elif y == y_barge + 1:
                    cv.px(x, y, tc[21] if is_left else tc[13])
                elif y == y_barge + 2:
                    cv.px(x, y, tc[13] if is_left else tc[9])
                elif y == y_barge + 3:
                    cv.px(x, y, tc[6] if is_left else tc[5])
                else:
                    if y == y_barge + 4:
                        cv.px(x, y, pl[4] if is_left else pl[3])  # 1px soffit cast shadow on flush plaster
                    elif x == 2:
                        cv.px(x, y, pl[6])  # subtle vertical reveal at dormer cheek
                    elif x == 45:
                        cv.px(x, y, pl[4])
                    else:
                        # FLUSH warm cream lime-plaster (flows unbroken into `y=3` below — ZERO horizontal eave!)
                        cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))

    # Small sculpted oak apex finial/pendant right under bargeboard peak (`x=23..24, y=14..16`)
    cv.px(23, 14, tc[14]); cv.px(24, 14, tc[9])
    cv.px(23, 15, tc[12]); cv.px(24, 15, tc[7])

    return (
        {
            "id": "dw_wall_dormer_3w",
            "name": "버들 3칸 처마관통 일체형 벽체 도머 박공",
            "role": "dormer_34",
            "w": 3,
            "h": 2,
        },
        cv.to_image(),
    )


def build_tall_gable_7w(pal: LoadedPalette) -> tuple[dict[str, Any], Image.Image]:
    """`7x5` (`112x80`) Steep 3/4 Oblique Front-Facing Tall Gable (`Image 6 #2`).

    - Rear `╱ ╲` receding ridge roofline (`y_top = 2 + round(0.62 * |x - 55.5|)`) exposes full 3/4 pitched
      sunlit West & shaded East terracotta roof slopes!
    - Front `╱ ╲` chamfered oak rake bargeboard (`y_barge = 38 + round(0.62 * |x - 55.5|)`) frames a grand
      warm cream-plaster pediment where center column `gx=3` (`x=48..63, y=48..79`) is 100% opaque in `lower`
      for clean `upper`-layer window placement!
    """
    cv = Canvas(7, 5, pal)
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]
    cx = 55.5

    for x in range(112):
        dx = abs(x - cx)
        y_top = 2 + int(round(dx * 0.62))    # 2 at center -> 36 at x=0, 111
        y_barge = 38 + int(round(dx * 0.62)) # 38 at center -> 72 at x=0, 111
        is_left = x < cx

        for y in range(80):
            if y < y_top:
                cv.px(x, y, None)
            elif y == y_top:
                # Crisp north rake verge cap
                if abs(x - cx) <= 2.0:
                    cv.px(x, y, gd[1] if is_left else tc[18])
                else:
                    cv.px(x, y, tc[21] if is_left else rd[6])
            elif y < y_barge:
                cv.px(x, y, diag_gable_terracotta_px(pal, x, y, center_x=cx, slope=0.62, outer_w=112))
            elif y == y_barge:
                cv.px(x, y, rd[6] if is_left else rd[3])
            elif y == y_barge + 1:
                cv.px(x, y, tc[22] if is_left else tc[14])
            elif y == y_barge + 2:
                cv.px(x, y, tc[14] if is_left else tc[10])
            elif y == y_barge + 3:
                cv.px(x, y, tc[6] if is_left else tc[5])
            elif x <= 1 or x >= 110:
                # Sculpted 4px timber eave corbel bracket right under outer bargeboard tails (`y=76..79`)
                cv.px(x, y, tc[9] if (is_left and x == 1) else tc[5])
            elif y == y_barge + 4:
                cv.px(x, y, pl[4] if is_left else pl[3])
            else:
                cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))

    # Dressed limestone corner quoins emerging beneath outer eaves (`y=74..79`)
    for y in range(74, 80):
        for x in range(2, 8):
            if cv.get_rgb(x, y) is not None and y >= 76:
                cv.px(x, y, gy[17] if x == 2 else (pl[4] if x == 7 else gy[20]))
        for x in range(104, 110):
            if cv.get_rgb(x, y) is not None and y >= 76:
                cv.px(x, y, gy[9] if x == 109 else (pl[4] if x == 104 else gy[16]))

    # Subtle carved apex king-post finial at `x=54..57, y=0..2` + pendant at `y=41..45`
    cv.px(55, 0, gd[1]); cv.px(56, 0, tc[21])
    cv.px(54, 1, tc[22]); cv.px(55, 1, tc[23]); cv.px(56, 1, tc[18]); cv.px(57, 1, rd[9])
    for py in range(42, 46):
        cv.px(55, py, tc[14]); cv.px(56, py, tc[8])

    return (
        {
            "id": "dw_tall_gable_7w",
            "name": "버들 7칸 급경사 대형 정면 박공 지붕·페디먼트",
            "role": "gable_front",
            "w": 7,
            "h": 5,
        },
        cv.to_image(),
    )


def build_vestibule_gable_4w(pal: LoadedPalette) -> tuple[dict[str, Any], Image.Image]:
    """`4x2` (`64x32`) Forward-Jutting Asymmetric Vestibule Gable (`Image 6 #2 / #13`).

    - Intersects the flat vertical main wall behind it along a true parallel `╱ ╲` flashing chevron
      (`y_flash = 1 + round(0.44 * |x - 31.5|)` in `ry=0`), leaving pixels above transparent so any
      underlying wall material shows through cleanly!
    - `ry=1` (`y=16..31`) features a sculpted `╱ ╲` oak rake bargeboard, round limestone attic oculus,
      dressed corner quoins, and molded oak tie-beam cornice (`x=2..61`) ready over a `4w` vestibule wall!
    """
    cv = Canvas(4, 2, pal)
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]
    cx = 31.5

    for x in range(64):
        dx = abs(x - cx)
        y_flash = 1 + int(round(dx * 0.44))  # 1 at apex -> 15 at x=0, 63 (stays strictly inside ry=0!)
        y_barge = 13 + int(round(dx * 0.44)) # 13 at apex -> 27 at x=0, 63
        is_left = x < cx

        for y in range(32):
            if y < y_flash:
                cv.px(x, y, None)
            elif y == y_flash:
                # Lead wall-flashing step against vertical main wall behind vestibule!
                cv.px(x, y, gy[16] if is_left else gy[8])
            elif y < y_barge:
                cv.px(x, y, diag_gable_terracotta_px(pal, x, y, center_x=cx, slope=0.52, outer_w=64))
            elif y == y_barge:
                cv.px(x, y, rd[6] if is_left else rd[3])
            elif y == y_barge + 1:
                cv.px(x, y, tc[22] if is_left else tc[13])
            elif y == y_barge + 2:
                cv.px(x, y, tc[14] if is_left else tc[9])
            elif y == y_barge + 3:
                cv.px(x, y, tc[6] if is_left else tc[5])
            elif x <= 1 or x >= 62:
                cv.px(x, y, None)
            elif y == y_barge + 4 and y <= 28:
                cv.px(x, y, pl[4] if is_left else pl[3])
            else:
                cv.px(x, y, cream_plaster_px(pal, x, y, seed=37))

    # Carved circular limestone attic oculus with warm lantern glow (`cx=31.5, cy=22.5`)
    for y in range(19, 27):
        for x in range(28, 36):
            r = math.hypot(x - 31.5, y - 22.5)
            if r <= 1.9:
                cv.px(x, y, gd[1] if r < 1.1 else gd[0])
            elif r <= 3.1:
                tl_bevel = (x - 31.5) + (y - 22.5) < 0
                cv.px(x, y, gy[23] if tl_bevel else pl[4])

    # Molded oak tie-beam + stone dentil fascia across vestibule eave (`x=2..61, y=29..31`)
    for x in range(2, 62):
        peg = (x % 8) == 4
        cv.px(x, 29, tc[12] if peg else tc[14])
        cv.px(x, 30, tc[8] if peg else tc[10])
        cv.px(x, 31, gy[15] if (x % 4 in (1, 2)) else tc[5])

    return (
        {
            "id": "dw_vestibule_gable_4w",
            "name": "버들 4칸 비대칭 돌출 현관 박공 지붕",
            "role": "gable_front",
            "w": 4,
            "h": 2,
        },
        cv.to_image(),
    )


# =============================================================================
# 3. PLASTER / QUOIN WALLS, STEPPED-WING JUNCTIONS, BANDS & CHIMNEY
# =============================================================================

def build_wall_and_step_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    tc = pal.ramps["terracotta"]

    # --- A. Upper 1x1 Plaster Walls (Eave-Shaded vs Flush Dormer-Bridge) ---
    # 1. dw_wall_plaster_eave_l (1x1)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(2, 16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "l", 0, 15, y_phase=0)
    paint_under_eave_shadow(cv, 2, 15, y0=0)
    out.append(({"id": "dw_wall_plaster_eave_l", "name": "처마음영 회반죽 상부벽 좌측", "role": "wall_left", "w": 1, "h": 1}, cv.to_image()))

    # 2. dw_wall_plaster_eave_mA (1x1, 100% opaque)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_under_eave_shadow(cv, 0, 15, y0=0)
    out.append(({"id": "dw_wall_plaster_eave_mA", "name": "처마음영 회반죽 상부벽 중앙", "role": "wall_mid", "w": 1, "h": 1}, cv.to_image()))

    # 3. dw_wall_plaster_flush_mB (1x1, 100% opaque — NO top eave shadow so wall flows seamlessly into dormers!)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=47))
    out.append(({"id": "dw_wall_plaster_flush_mB", "name": "무단차 일체형 회반죽 벽체 중앙", "role": "wall_mid", "w": 1, "h": 1}, cv.to_image()))

    # 4. dw_wall_plaster_eave_r (1x1)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(0, 14):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "r", 0, 15, y_phase=0)
    paint_under_eave_shadow(cv, 0, 13, y0=0)
    out.append(({"id": "dw_wall_plaster_eave_r", "name": "처마음영 회반죽 상부벽 우측", "role": "wall_right", "w": 1, "h": 1}, cv.to_image()))

    # --- B. Grounded 1x2 Flush Plaster + Granite Plinth 1F Walls (for below upper plaster / bands) ---
    # 5. dw_wall_plaster1f_l (1x2, grounded=True)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(2, 16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "l", 0, 27, y_phase=4, plinth_top=28)
    paint_grounded_granite_plinth(cv, 2, 15, 31, seed=11)
    out.append(({"id": "dw_wall_plaster1f_l", "name": "1층 회반죽·화강석 기단 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 6. dw_wall_plaster1f_mA (1x2, grounded=True, 100% opaque)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_grounded_granite_plinth(cv, 0, 15, 31, seed=12)
    out.append(({"id": "dw_wall_plaster1f_mA", "name": "1층 회반죽·화강석 기단 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 7. dw_wall_plaster1f_mB (1x2, grounded=True, 100% opaque — subtle weathered plaster/plinth B)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=73))
    # Subtle warm lime dado accent near plinth
    for x in range(16):
        if (x + 2) % 5 == 0:
            cv.px(x, 26, pl[7]); cv.px(x, 27, pl[5])
    paint_grounded_granite_plinth(cv, 0, 15, 31, seed=29)
    out.append(({"id": "dw_wall_plaster1f_mB", "name": "1층 회반죽·화강석 기단 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 8. dw_wall_plaster1f_r (1x2, grounded=True)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(0, 14):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "r", 0, 27, y_phase=4, plinth_top=28)
    paint_grounded_granite_plinth(cv, 0, 13, 31, seed=14)
    out.append(({"id": "dw_wall_plaster1f_r", "name": "1층 회반죽·화강석 기단 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # --- C. Grounded 1x2 1F Wing Walls (with top under-eave shadow for 1-storey side wings!) ---
    # 9. dw_wall_wing1f_l (1x2, grounded=True)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(2, 16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "l", 0, 27, y_phase=0, plinth_top=28)
    paint_under_eave_shadow(cv, 2, 15, y0=0)
    paint_grounded_granite_plinth(cv, 2, 15, 31, seed=17)
    out.append(({"id": "dw_wall_wing1f_l", "name": "1층 단차 날개 외벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 10. dw_wall_wing1f_m (1x2, grounded=True, 100% opaque — covers both mid & left-wing inner join)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=53))
    paint_under_eave_shadow(cv, 0, 15, y0=0)
    paint_grounded_granite_plinth(cv, 0, 15, 31, seed=19)
    out.append(({"id": "dw_wall_wing1f_m", "name": "1층 단차 날개 외벽 중앙", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 11. dw_wall_wing1f_r (1x2, grounded=True)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(0, 14):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "r", 0, 27, y_phase=0, plinth_top=28)
    paint_under_eave_shadow(cv, 0, 13, y0=0)
    paint_grounded_granite_plinth(cv, 0, 13, 31, seed=23)
    out.append(({"id": "dw_wall_wing1f_r", "name": "1층 단차 날개 외벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 12. dw_wall_wing_shadow_eave_l (1x2, grounded=True, 100% opaque — Right Wing inner wall with smooth 5px East cast shadow!)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(16):
            sh = -3 if x == 0 else (-2 if x < 4 else (-1 if x == 4 else 0))
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=61, shade=sh))
    paint_under_eave_shadow(cv, 0, 15, y0=0)
    for y in range(3):
        for x in range(4):
            cv.px(x, y, gy[6] if y == 0 else gy[9])
    paint_grounded_granite_plinth(cv, 0, 15, 31, seed=31)
    for x in range(4):
        cv.px(x, 28, gy[9]); cv.px(x, 29, gy[4])
    out.append(({"id": "dw_wall_wing_shadow_eave_l", "name": "우측 단차 날개 수직투영음영 외벽", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 13. dw_wall_vestibule_shadow_l (1x2, grounded=True, 100% opaque — Main Hall wall right of Vestibule: smooth 5px shadow!)
    cv = Canvas(1, 2, pal)
    for y in range(28):
        for x in range(16):
            sh = -3 if x == 0 else (-2 if x < 4 else (-1 if x == 4 else 0))
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=67, shade=sh))
    paint_grounded_granite_plinth(cv, 0, 15, 31, seed=37)
    for x in range(4):
        cv.px(x, 28, gy[9]); cv.px(x, 29, gy[4])
    out.append(({"id": "dw_wall_vestibule_shadow_l", "name": "돌출 현관 우측 수직음영 본채벽", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 13b. dw_wall_vestibule_top_shd_m (1x1, 100% opaque — angled 3/4 roof-eave shadow start at `gx=4, gy=5` of House 3!)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(16):
            # Vestibule right roof verge meets `gx=4` at `y=15`; diagonal 3/4 shadow tapers in `y=13..15`!
            if y >= 13 and x <= (y - 11):
                sh = -3 if x == 0 else (-2 if x < (y - 11) else -1)
            else:
                sh = 0
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=47, shade=sh))
    out.append(({"id": "dw_wall_vestibule_top_shd_m", "name": "돌출 현관 처마 우측 사선음영 시작벽", "role": "wall_mid", "w": 1, "h": 1}, cv.to_image()))

    # --- D. Molded Limestone Stringcourse Band & T-Stepped Central Pavilion Corner Walls ---
    def _paint_stringcourse_rows(target: Canvas, x0: int, x1: int, y_base: int) -> None:
        """Molded cream-limestone stringcourse cornice (`y_base+2 .. y_base+9`) + 2px soffit shadow."""
        for x in range(x0, x1 + 1):
            joint = (x % 8) == 4
            target.px(x, y_base + 2, pl[5])
            target.px(x, y_base + 3, gy[23] if not joint else gy[19])
            target.px(x, y_base + 4, gy[22] if not joint else pl[6])
            target.px(x, y_base + 5, pl[9] if (x % 2 == 0) else gy[20])
            target.px(x, y_base + 6, pl[5] if not joint else pl[3])
            target.px(x, y_base + 7, gy[13] if (x % 4 in (1, 2)) else gy[9])
            target.px(x, y_base + 8, pl[3] if (x % 3 != 0) else pl[2])
            target.px(x, y_base + 9, pl[6] if (x % 2 == 0) else pl[7])

    # 14. dw_band_stone_m (1x1, 100% opaque)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    _paint_stringcourse_rows(cv, 0, 15, 0)
    out.append(({"id": "dw_band_stone_m", "name": "석조 몰딩 층간 코니스 중앙", "role": "band_mid", "w": 1, "h": 1}, cv.to_image()))

    # 15. dw_wall_step_center_l (1x4 = 16x64, 100% opaque — House 2 Central 2F Left Corner `x=4, y=3..6` abutting Left Wing!)
    cv = Canvas(1, 4, pal)
    for y in range(64):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "l", 0, 63, y_phase=0, flush_outer=True)
    paint_under_eave_shadow(cv, 2, 15, y0=0)
    _paint_stringcourse_rows(cv, 2, 15, 32)
    out.append(({"id": "dw_wall_step_center_l", "name": "T자 중앙동 단차 모서리벽 좌측", "role": "wall_left", "w": 1, "h": 4}, cv.to_image()))

    # 16. dw_wall_step_center_r (1x4 = 16x64, 100% opaque — House 2 Central 2F Right Corner `x=7, y=3..6` abutting Right Wing!)
    cv = Canvas(1, 4, pal)
    for y in range(64):
        for x in range(16):
            cv.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv, "r", 0, 63, y_phase=0, flush_outer=True)
    paint_under_eave_shadow(cv, 0, 13, y0=0)
    _paint_stringcourse_rows(cv, 0, 13, 32)
    out.append(({"id": "dw_wall_step_center_r", "name": "T자 중앙동 단차 모서리벽 우측", "role": "wall_right", "w": 1, "h": 4}, cv.to_image()))

    # 17 & 18. dw_wall_plaster_foot_l & dw_wall_plaster_foot_r (1x1, grounded=True — forward `y=7` corner feet of House 2!)
    cv_fl = Canvas(1, 1, pal)
    for y in range(12):
        for x in range(2, 16):
            cv_fl.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv_fl, "l", 0, 11, y_phase=4, plinth_top=12)
    paint_grounded_granite_plinth(cv_fl, 2, 15, 15, seed=41)
    out.append(({"id": "dw_wall_plaster_foot_l", "name": "돌출 중앙동 1층 하단 기단 좌측", "role": "wall_left", "w": 1, "h": 1, "grounded": True}, cv_fl.to_image()))

    cv_fr = Canvas(1, 1, pal)
    for y in range(12):
        for x in range(0, 14):
            cv_fr.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv_fr, "r", 0, 11, y_phase=4, plinth_top=12)
    paint_grounded_granite_plinth(cv_fr, 0, 13, 15, seed=43)
    out.append(({"id": "dw_wall_plaster_foot_r", "name": "돌출 중앙동 1층 하단 기단 우측", "role": "wall_right", "w": 1, "h": 1, "grounded": True}, cv_fr.to_image()))

    # 19. dw_wall_annex_junction_r (1x3 = 16x48, grounded=True — House 3 `x=6, y=5..7`: `y=0..31` flush against Right Annex, `y=32..47` grounded on grass!)
    cv_aj = Canvas(1, 3, pal)
    for y in range(44):
        max_x = 16 if y < 32 else 14
        for x in range(max_x):
            cv_aj.px(x, y, cream_plaster_px(pal, x, y, seed=31))
    paint_plaster_quoin(cv_aj, "r", 0, 31, y_phase=2, flush_outer=True)
    paint_plaster_quoin(cv_aj, "r", 32, 43, y_phase=2, plinth_top=44, flush_outer=False)
    paint_grounded_granite_plinth(cv_aj, 0, 13, 47, seed=47)
    out.append(({"id": "dw_wall_annex_junction_r", "name": "우측 별채 접합 단차 본채 모서리벽", "role": "wall_right", "w": 1, "h": 3, "grounded": True}, cv_aj.to_image()))

    # 20. dw_chimney_limestone_1x2 (1x2 = 16x32, role="chimney_topdown" — Gate P9 compliant!)
    cv_ch = Canvas(1, 2, pal)
    # 3/4 Top-down dressed limestone cap (`y=2..7`): bright rim `gy[23]` (L=214 >= 95) + dark soot flue `tc[1]` (L=22 <= 50)!
    cv_ch.hline(3, 12, 2, gy[17])
    for fy in (3, 4, 5):
        cv_ch.px(2, fy, gy[18]); cv_ch.px(3, fy, gy[22])
        cv_ch.hline(4, 10, fy, tc[1])  # deep soot well L=22.1 <= 50!
        cv_ch.px(11, fy, gy[14]); cv_ch.px(12, fy, gy[8]); cv_ch.px(13, fy, gy[5])
    cv_ch.hline(2, 13, 6, gy[23])
    cv_ch.px(12, 6, gy[14]); cv_ch.px(13, 6, gy[7])
    cv_ch.hline(2, 13, 7, pl[5]); cv_ch.px(13, 7, gy[5])
    cv_ch.hline(3, 12, 8, gy[7])
    # Limestone shaft (`x=3..12, y=9..26`; `x=3..9` sunlit front, `x=10..12` shaded East side)
    for sy in range(9, 27):
        mortar = ((sy - 9) % 5) == 4
        for sx in range(3, 13):
            if sx >= 10:
                cv_ch.px(sx, sy, gy[5] if (sx == 12 or mortar) else gy[9])
            elif sx == 3:
                cv_ch.px(sx, sy, gy[16] if not mortar else gy[11])
            elif mortar:
                cv_ch.px(sx, sy, pl[4])
            else:
                cv_ch.px(sx, sy, gy[22] if (sy % 5 == 0) else pl[9])
    # Terracotta/lead roof saddle step-flashing (`y=27..29`) + 2px East roof shadow (`x=13..14`)
    rd = pal.ramps["red"]
    for sy in range(12, 28):
        cv_ch.px(13, sy, rd[4])
        if sy >= 15:
            cv_ch.px(14, sy, rd[6])
    cv_ch.hline(2, 13, 27, gy[14]); cv_ch.px(13, 27, gy[6])
    cv_ch.hline(2, 14, 28, tc[12]); cv_ch.px(13, 28, rd[4]); cv_ch.px(14, 28, rd[6])
    cv_ch.hline(3, 13, 29, tc[6])
    out.append(({"id": "dw_chimney_limestone_1x2", "name": "석회암 3/4 연통 굴뚝 (1칸)", "role": "chimney_topdown", "w": 1, "h": 2}, cv_ch.to_image()))

    return out


# =============================================================================
# 4. CUSTOM DORMER & GABLE PEDIMENT WINDOWS (`1x2`, transparent + 1px shadow)
# =============================================================================

def build_custom_windows(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    shd = tc[2]  # #22150c crisp 1px wall drop shadow

    # 1. dw_win_dormer_arch_lit_1w (1x2 = 16x32):
    #    Tailored `y=5..24` arched attic dormer window so `y=0..4` stays 100% clear of dormer rake bargeboards!
    cv_d = Canvas(1, 2, pal)
    # Segmented limestone voussoir arch (`y=5..8, x=3..12`)
    cv_d.hline(5, 10, 5, gy[23])
    cv_d.hline(4, 11, 6, gy[22]); cv_d.px(7, 5, gy[25]); cv_d.px(8, 5, pl[7])  # keystone
    cv_d.hline(3, 12, 7, pl[7])
    cv_d.rect(3, 8, 12, 22, tc[6])
    cv_d.rect(4, 8, 11, 21, tc[10])
    fill_warm_lit_glass(cv_d, 5, 9, 10, 20)
    # Cross timber mullion
    cv_d.vline(7, 8, 21, tc[12]); cv_d.vline(8, 8, 21, tc[7])
    cv_d.hline(4, 11, 14, tc[12]); cv_d.hline(4, 11, 15, tc[7])
    # Projecting dressed stone sill + corbels (`y=22..24`)
    cv_d.hline(2, 13, 22, gy[23])
    cv_d.hline(2, 13, 23, pl[6])
    cv_d.px(3, 24, gy[9]); cv_d.px(4, 24, gy[9]); cv_d.px(11, 24, gy[9]); cv_d.px(12, 24, gy[9])
    cv_d.add_wall_shadow(shd)
    out.append((
        {"id": "dw_win_dormer_arch_lit_1w", "name": "벽체 도머 아치 점등 다락창 (1칸)", "role": "window", "w": 1, "h": 2},
        cv_d.to_image(),
    ))

    # 2. dw_win_gable_lancet_lit_1w (1x2 = 16x32):
    #    Tall sculpted pointed/arched manor gable pediment window with balustrade sill (`y=3..27`)
    cv_g = Canvas(1, 2, pal)
    cv_g.hline(6, 9, 3, gy[24])
    cv_g.hline(4, 11, 4, gy[23])
    cv_g.hline(3, 12, 5, pl[9])
    cv_g.rect(3, 6, 12, 24, pl[4])
    cv_g.vline(3, 6, 24, gy[22])
    cv_g.rect(4, 6, 11, 23, tc[7])
    fill_warm_lit_glass(cv_g, 5, 7, 10, 22)
    # Leaded diamond/cross casement muntins
    cv_g.vline(7, 6, 23, tc[13]); cv_g.vline(8, 6, 23, tc[6])
    for my in (11, 17):
        cv_g.hline(4, 11, my, tc[12])
    # Carved stone sill + mini corbel apron (`y=24..27`)
    cv_g.hline(2, 13, 24, gy[24])
    cv_g.hline(2, 13, 25, gy[20])
    cv_g.hline(3, 12, 26, pl[5])
    for bx in (4, 7, 10):
        cv_g.px(bx, 27, gy[9]); cv_g.px(bx + 1, 27, gy[7])
    cv_g.add_wall_shadow(shd)
    out.append((
        {"id": "dw_win_gable_lancet_lit_1w", "name": "대형 박공 페디먼트 랜싯 점등창 (1칸)", "role": "window", "w": 1, "h": 2},
        cv_g.to_image(),
    ))

    return out


# =============================================================================
# 5. THREE CLASSIC RPG MAKER HOUSE RECIPES (2-Layer Lower + Upper + Animated Doors)
# =============================================================================

def build_3_house_recipes() -> list[BuildingRecipe]:
    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # HOUSE 1: `house_01_twin_wall_dormers` (12w x 6h) — Image 6 #14!
    #   Long plaster/stone town house with Twin Flush Eave-Breaking Wall-Dormer Gables
    #   at `x=2..4` and `x=7..9` rising cleanly through `y=2` into `y=1`!
    # -------------------------------------------------------------------------
    st_01: list[dict[str, Any]] = []
    # Main 12w horizontal terracotta roof (`y=0..2`)
    st_01.append({"part": "dw_roof_verge_l", "x": 0, "y": 0})
    for rx in range(1, 11):
        st_01.append({"part": "dw_roof_mid_a" if rx % 2 == 1 else "dw_roof_mid_b", "x": rx, "y": 0})
    st_01.append({"part": "dw_roof_verge_r", "x": 11, "y": 0})

    # Twin Flush Eave-Breaking Wall-Dormers (`3x2` at `x=2..4, y=1..2` & `x=7..9, y=1..2`)!
    st_01.append({"part": "dw_wall_dormer_3w", "x": 2, "y": 1})
    st_01.append({"part": "dw_wall_dormer_3w", "x": 7, "y": 1})
    # Subtle hearth chimney on outer right roof flank (`x=10, y=0`)
    st_01.append({"part": "dw_chimney_limestone_1x2", "x": 10, "y": 0})

    # Upper plaster frieze row (`y=3`): eave-shaded under horizontal eaves (`x=0,1,5,6,10,11`),
    # FLUSH unshaded (`dw_wall_plaster_flush_mB`) under twin wall-dormers (`x=2..4, 7..9`)!
    st_01.append({"part": "dw_wall_plaster_eave_l", "x": 0, "y": 3})
    st_01.append({"part": "dw_wall_plaster_eave_mA", "x": 1, "y": 3})
    for fx in (2, 3, 4, 7, 8, 9):
        st_01.append({"part": "dw_wall_plaster_flush_mB", "x": fx, "y": 3})
    st_01.append({"part": "dw_wall_plaster_eave_mA", "x": 5, "y": 3})
    st_01.append({"part": "dw_wall_plaster_eave_mA", "x": 6, "y": 3})
    st_01.append({"part": "dw_wall_plaster_eave_mA", "x": 10, "y": 3})
    st_01.append({"part": "dw_wall_plaster_eave_r", "x": 11, "y": 3})

    # Grounded 1F plaster + granite plinth wall (`y=4..5`)
    st_01.append({"part": "dw_wall_plaster1f_l", "x": 0, "y": 4})
    for mx in range(1, 11):
        st_01.append({"part": "dw_wall_plaster1f_mA" if mx % 2 == 1 else "dw_wall_plaster1f_mB", "x": mx, "y": 4})
    st_01.append({"part": "dw_wall_plaster1f_r", "x": 11, "y": 4})

    # Upper-Layer Windows, Doorway Cavity & Lanterns (ZERO overlap!)
    st_01.append({"part": "dw_win_dormer_arch_lit_1w", "x": 3, "y": 2})  # Left wall-dormer window (`y=2..3`)
    st_01.append({"part": "dw_win_dormer_arch_lit_1w", "x": 8, "y": 2})  # Right wall-dormer window (`y=2..3`)
    st_01.append({"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 4})    # Left 1F flowerbox window (`x=1..2, y=4..5`)
    st_01.append({"part": "addon_lantern_lit", "x": 4, "y": 4})          # Entry lantern (`x=4, y=4..5`)
    st_01.append({"part": "cavity_arch_2x2", "x": 5, "y": 4})            # Central arched doorway cavity (`x=5..6, y=4..5`)
    st_01.append({"part": "tc_win_casement_lit_1w", "x": 7, "y": 4})     # Inner right 1F casement (`x=7, y=4..5`)
    st_01.append({"part": "tc_win_flowerbox_lit_2w", "x": 9, "y": 4})    # Right 1F flowerbox window (`x=9..10, y=4..5`)

    dev_01 = DoorEventSpec(
        x=5, y=4, w=2, h=2,
        cavity_part="cavity_arch_2x2",
        door_strip="door_arch_iron_strip",
        door_closed_part="door_arch_iron_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_01_twin_wall_dormers",
        name="쌍둥이 처마관통 벽체 도머 타운하우스 (12×6)",
        style="10_dormer_stepped_wings",
        archetype="twin_flush_wall_dormers",
        mood="cozy_lit",
        width=12,
        height=6,
        stamps=tuple(st_01),
        door_events=(dev_01,),
        door={"dx": 5, "dy": 5, "w": 2, "h": 1},
        tags=("wall-dormer", "eave-breaking", "image6-14", "layered-2l"),
        params={"w": 12, "h": 6, "dormers": 2},
    ))

    # -------------------------------------------------------------------------
    # HOUSE 2: `house_02_t_stepped_wings` (12w x 8h) — Image 6 #3!
    #   Symmetric T-Stepped 3-Block Guildhouse:
    #     - Left 1F Wing (`x=0..3, y=2..6`)
    #     - Tall Forward-Projecting Central 2F Pavilion (`x=4..7, y=0..7`)
    #     - Right 1F Wing (`x=8..11, y=2..6`) receiving 3/4 East cast shadow!
    # -------------------------------------------------------------------------
    st_02: list[dict[str, Any]] = []
    # Left 1F Wing (`x=0..3`, roof `y=2..4`, wall `y=5..6`)
    st_02.extend([
        {"part": "dw_roof_verge_l", "x": 0, "y": 2},
        {"part": "dw_roof_mid_a", "x": 1, "y": 2},
        {"part": "dw_roof_mid_b", "x": 2, "y": 2},
        {"part": "dw_roof_wing_join_r", "x": 3, "y": 2},
        {"part": "dw_wall_wing1f_l", "x": 0, "y": 5},
        {"part": "dw_wall_wing1f_m", "x": 1, "y": 5},
        {"part": "dw_wall_wing1f_m", "x": 2, "y": 5},
        {"part": "dw_wall_wing1f_m", "x": 3, "y": 5},
    ])
    # Right 1F Wing (`x=8..11`, roof `y=2..4`, wall `y=5..6` with 3/4 East cast shadow at `x=8`!)
    st_02.extend([
        {"part": "dw_roof_wing_join_l", "x": 8, "y": 2},
        {"part": "dw_roof_mid_b", "x": 9, "y": 2},
        {"part": "dw_roof_mid_a", "x": 10, "y": 2},
        {"part": "dw_roof_verge_r", "x": 11, "y": 2},
        {"part": "dw_wall_wing_shadow_eave_l", "x": 8, "y": 5},
        {"part": "dw_wall_wing1f_m", "x": 9, "y": 5},
        {"part": "dw_wall_wing1f_m", "x": 10, "y": 5},
        {"part": "dw_wall_wing1f_r", "x": 11, "y": 5},
    ])
    # Tall Central 2F Pavilion (`x=4..7`, roof `y=0..2`, 2F+band+1F `y=3..7`)
    st_02.extend([
        {"part": "dw_roof_verge_l", "x": 4, "y": 0},
        {"part": "dw_roof_mid_a", "x": 5, "y": 0},
        {"part": "dw_roof_mid_b", "x": 6, "y": 0},
        {"part": "dw_roof_verge_r", "x": 7, "y": 0},
        {"part": "dw_chimney_limestone_1x2", "x": 6, "y": 0},
        # Full-width corner quoin columns `y=3..6` (`0px` seam against both 1F wings!)
        {"part": "dw_wall_step_center_l", "x": 4, "y": 3},
        {"part": "dw_wall_step_center_r", "x": 7, "y": 3},
        # Center 2F plaster + stringcourse band + 1F grounded wall (`x=5..6`)
        {"part": "dw_wall_plaster_eave_mA", "x": 5, "y": 3},
        {"part": "dw_wall_plaster_eave_mA", "x": 6, "y": 3},
        {"part": "dw_wall_plaster_flush_mB", "x": 5, "y": 4},
        {"part": "dw_wall_plaster_flush_mB", "x": 6, "y": 4},
        {"part": "dw_band_stone_m", "x": 5, "y": 5},
        {"part": "dw_band_stone_m", "x": 6, "y": 5},
        {"part": "dw_wall_plaster1f_mA", "x": 5, "y": 6},
        {"part": "dw_wall_plaster1f_mB", "x": 6, "y": 6},
        # Forward-projecting `y=7` corner feet on open grass (`x=4`, `x=7`)
        {"part": "dw_wall_plaster_foot_l", "x": 4, "y": 7},
        {"part": "dw_wall_plaster_foot_r", "x": 7, "y": 7},
    ])
    # Upper-Layer Windows, Double Guild Doorway Cavity & Twin Lanterns
    st_02.extend([
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 5},  # Left 1F wing window (`x=1..2, y=5..6`)
        {"part": "tc_win_oriel_bay_2w", "x": 5, "y": 3},      # Central 2F projecting Oriel bay (`x=5..6, y=3..4`)
        {"part": "addon_lantern_lit", "x": 4, "y": 6},        # Left guild portal lantern (`x=4, y=6..7`)
        {"part": "cavity_double_2x2", "x": 5, "y": 6},        # Central 1F double doorway cavity (`x=5..6, y=6..7`)
        {"part": "addon_lantern_lit", "x": 7, "y": 6},        # Right guild portal lantern (`x=7, y=6..7`)
        {"part": "tc_win_leaded_tavern_2w", "x": 9, "y": 5},  # Right 1F wing window (`x=9..10, y=5..6`)
    ])

    dev_02 = DoorEventSpec(
        x=5, y=6, w=2, h=2,
        cavity_part="cavity_double_2x2",
        door_strip="door_tavern_double_strip",
        door_closed_part="door_tavern_double_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_02_t_stepped_wings",
        name="T자 고저 단차 3블록 길드하우스 (12×8)",
        style="10_dormer_stepped_wings",
        archetype="t_stepped_3block_wings",
        mood="oriel_guild",
        width=12,
        height=8,
        stamps=tuple(st_02),
        door_events=(dev_02,),
        door={"dx": 5, "dy": 7, "w": 2, "h": 1},
        tags=("t-stepped", "twin-wings", "image6-3", "layered-2l"),
        params={"w": 12, "h": 8, "blocks": 3},
    ))

    # -------------------------------------------------------------------------
    # HOUSE 3: `house_03_asym_vestibule` (10w x 9h) — Image 6 #2 + #17!
    #   Asymmetric Steep 7w Tall Gable (`x=0..6, y=0..7`)
    #   + Left-Offset Forward 4w Vestibule Gable (`x=0..3, y=5..8`)
    #   + Recessed 3w Right 1F Side Annex (`x=7..9, y=2..6`)!
    # -------------------------------------------------------------------------
    st_03: list[dict[str, Any]] = []
    # 1. Right 1F Side Annex (`x=7..9`, roof `y=2..4`, wall `y=5..6` — Image 6 #17!)
    st_03.extend([
        {"part": "dw_roof_wing_join_l", "x": 7, "y": 2},
        {"part": "dw_roof_mid_a", "x": 8, "y": 2},
        {"part": "dw_roof_verge_r", "x": 9, "y": 2},
        {"part": "dw_wall_wing_shadow_eave_l", "x": 7, "y": 5},
        {"part": "dw_wall_wing1f_m", "x": 8, "y": 5},
        {"part": "dw_wall_wing1f_r", "x": 9, "y": 5},
    ])
    # 2. Main 7w Steep Front-Facing Tall Gable (`x=0..6, y=0..4`) + Main Hall Wall (`y=5..7`)
    st_03.append({"part": "dw_tall_gable_7w", "x": 0, "y": 0})
    # Underlying main wall row `y=5` (`x=0..5`) so vestibule `╱ ╲` top flashing overlays real plaster/quoins!
    st_03.append({"part": "dw_wall_plaster_eave_l", "x": 0, "y": 5})  # wait: use flush quoin on `x=0, y=5`!
    # Replace x=0,y=5 top shadow with smooth left wall (`dw_wall_plaster1f_l` at x=0,y=5..6 gives smooth plaster+quoin!)
    st_03.pop()
    st_03.append({"part": "dw_wall_plaster1f_l", "x": 0, "y": 5})
    for mx in (1, 2, 3, 5):
        st_03.append({"part": "dw_wall_plaster_flush_mB", "x": mx, "y": 5})
    st_03.append({"part": "dw_wall_vestibule_top_shd_m", "x": 4, "y": 5})
    # Exposed right half of Main Hall (`x=4..6, y=6..7`, ground baseline at `y=7`!)
    st_03.append({"part": "dw_wall_vestibule_shadow_l", "x": 4, "y": 6})
    st_03.append({"part": "dw_wall_plaster1f_mA", "x": 5, "y": 6})
    st_03.append({"part": "dw_wall_annex_junction_r", "x": 6, "y": 5})  # `y=5..7` (`y=5..6` flush w/ annex, `y=7` grounded!)

    # 3. Asymmetric Left-Offset Forward 4w Vestibule Gable (`x=0..3`, roof `y=5..6`, forward wall `y=7..8` — Image 6 #2!)
    st_03.extend([
        {"part": "dw_vestibule_gable_4w", "x": 0, "y": 5},
        {"part": "dw_wall_plaster1f_l", "x": 0, "y": 7},
        {"part": "dw_wall_plaster1f_mA", "x": 1, "y": 7},
        {"part": "dw_wall_plaster1f_mB", "x": 2, "y": 7},
        {"part": "dw_wall_plaster1f_r", "x": 3, "y": 7},
    ])

    # 4. Upper-Layer Windows, Vestibule Doorway Cavity & Lantern (ZERO overlap!)
    st_03.extend([
        {"part": "dw_win_gable_lancet_lit_1w", "x": 3, "y": 3},  # Tall Gable pediment lancet (`x=3, y=3..4`)
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},             # Forward Vestibule arched doorway (`x=1..2, y=7..8`)
        {"part": "addon_lantern_lit", "x": 3, "y": 7},           # Vestibule threshold lantern (`x=3, y=7..8`)
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 5},        # Wait: let's keep `x=4` cast shadow clean -> `1w` at `x=5, y=6`!
    ])
    st_03.pop()
    st_03.append({"part": "tc_win_casement_lit_1w", "x": 5, "y": 6})     # Recessed Main Hall lit window (`x=5, y=6..7`)
    st_03.append({"part": "tc_win_casement_lit_1w", "x": 8, "y": 5})     # Recessed Right 1F Annex lit window (`x=8, y=5..6`)

    dev_03 = DoorEventSpec(
        x=1, y=7, w=2, h=2,
        cavity_part="cavity_arch_2x2",
        door_strip="door_arch_iron_strip",
        door_closed_part="door_arch_iron_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_03_asym_vestibule",
        name="비대칭 좌편향 현관 박공 · 우측 단차 별채 저택 (10×9)",
        style="10_dormer_stepped_wings",
        archetype="asym_left_vestibule_plus_annex",
        mood="cozy_lit",
        width=10,
        height=9,
        stamps=tuple(st_03),
        door_events=(dev_03,),
        door={"dx": 1, "dy": 8, "w": 2, "h": 1},
        tags=("asym-vestibule", "side-annex", "image6-2-17", "layered-2l"),
        params={"w": 10, "h": 9, "vestibuleOffset": "left", "annexSide": "right"},
    ))

    return recipes


# =============================================================================
# 6. SCENE COMPOSITING, ANIMATED DOOR GIF & 2x QA SHOWCASE SHEET
# =============================================================================

def scale_nn(im: Image.Image, factor: int) -> Image.Image:
    return im.resize((im.width * factor, im.height * factor), Image.Resampling.NEAREST)


def render_house_on_grass(
    bldg_im: Image.Image,
    door_dev: DoorEventSpec,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 2,
    hero_offset_px: tuple[int, int] = (-16, 4),
) -> Image.Image:
    """Composite assembled building onto tiled Beodeul grass with 24x32 hero at doorway threshold."""
    bw_t = bldg_im.width // TILE_SIZE
    bh_t = bldg_im.height // TILE_SIZE
    tot_w = (bw_t + pad_x * 2) * TILE_SIZE
    tot_h = (bh_t + pad_top + pad_bot) * TILE_SIZE

    canvas = Image.new("RGBA", (tot_w, tot_h), (0, 0, 0, 255))
    for gy in range(0, tot_h, TILE_SIZE):
        for gx in range(0, tot_w, TILE_SIZE):
            canvas.paste(grass_tile, (gx, gy))

    bx = pad_x * TILE_SIZE
    by = pad_top * TILE_SIZE
    canvas.alpha_composite(bldg_im, (bx, by))

    door_cx = bx + door_dev.x * TILE_SIZE + (door_dev.w * TILE_SIZE) // 2
    door_bot_y = by + (door_dev.y + door_dev.h) * TILE_SIZE
    hx = door_cx - hero_im.width // 2 + hero_offset_px[0]
    hy = door_bot_y - hero_im.height + 10 + hero_offset_px[1]
    canvas.alpha_composite(hero_im, (hx, hy))
    return canvas


def build_anim_house_02_gif(
    comp_02: CompiledLayeredBuilding,
    compiler: LayeredBuildingCompiler,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    """2x nearest-neighbor animated 4-frame door GIF of `house_02_t_stepped_wings` + 24x32 hero."""
    dev = comp_02.recipe.door_events[0]
    strip = compiler.load_door_strip(dev.door_strip)
    fw = dev.w * TILE_SIZE
    fh = dev.h * TILE_SIZE

    seq = [0, 1, 2, 3, 3, 2, 1, 0]
    durations = [520, 140, 140, 480, 320, 140, 140, 420]
    frames_rgb: list[Image.Image] = []

    for fi in seq:
        door_frame = strip.crop((fi * fw, 0, (fi + 1) * fw, fh))
        bldg_frame = comp_02.cavity_image.copy()
        bldg_frame.alpha_composite(door_frame, (dev.x * TILE_SIZE, dev.y * TILE_SIZE))
        scene_1x = render_house_on_grass(
            bldg_frame,
            dev,
            grass_tile,
            hero_im,
            pad_x=1,
            pad_top=1,
            pad_bot=2,
            hero_offset_px=(-20, 4),
        )
        frames_rgb.append(scale_nn(scene_1x, 2).convert("RGB"))

    frames_rgb[0].save(
        out_path,
        save_all=True,
        append_images=frames_rgb[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_font(size: int = 13) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for fp in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_qa_showcase(
    house_scenes_1x: list[tuple[str, str, Image.Image]],
    parts: list[tuple[dict[str, Any], Image.Image]],
    out_path: Path,
) -> None:
    """2x zoomed QA showcase of all 3 assembled houses on Beodeul grass + key signature parts."""
    zoom = 2
    bg_col = (24, 27, 33, 255)
    card_bg = (36, 41, 50, 255)
    chk_a = (50, 55, 66, 255)
    chk_b = (42, 46, 56, 255)
    font_title = _load_font(16)
    font_lbl = _load_font(12)
    font_sm = _load_font(11)

    scaled_houses = [(hid, title, scale_nn(im, zoom)) for hid, title, im in house_scenes_1x]
    part_map = {p["id"]: im for p, im in parts}

    col_w = max(zim.width for _, _, zim in scaled_houses) + 32
    top_row_h = max(zim.height for _, _, zim in scaled_houses) + 52
    canvas_w = col_w * 3 + 64
    canvas_h = top_row_h + 460

    sheet = Image.new("RGBA", (canvas_w, canvas_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (20, 14),
        "ARCHETYPE PACK 10: 10_dormer_stepped_wings | 3 Houses (Image 6 #14, #3, #2+#17) + Modular Parts (2x NN, pv=0, av=0)",
        fill=(244, 221, 204, 255),
        font=font_title,
    )

    # Top Row: 3 Assembled Houses on Beodeul Grass + 24x32 Hero (2x)
    for idx, (hid, _title, zim) in enumerate(scaled_houses):
        x0 = 16 + idx * (col_w + 16)
        y0 = 46
        draw.rounded_rectangle([x0, y0, x0 + col_w, y0 + top_row_h], radius=8, fill=card_bg, outline=(80, 90, 104, 255))
        draw.text((x0 + 12, y0 + 8), f"{hid} (2x)", fill=(235, 240, 246, 255), font=font_lbl)
        ix = x0 + (col_w - zim.width) // 2
        iy = y0 + 32 + (top_row_h - 40 - zim.height) // 2
        sheet.alpha_composite(zim, (ix, iy))

    def paste_part_card(pid: str, x0: int, y0: int, bw: int, bh: int) -> None:
        im = part_map[pid]
        zim = scale_nn(im, zoom)
        draw.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=6, fill=card_bg, outline=(74, 82, 96, 255))
        ix = x0 + (bw - zim.width) // 2
        iy = y0 + 24 + (bh - 30 - zim.height) // 2
        for cy in range(0, zim.height, 10):
            for cx in range(0, zim.width, 10):
                cc = chk_a if ((cx // 10 + cy // 10) % 2 == 0) else chk_b
                draw.rectangle([ix + cx, iy + cy, min(ix + zim.width, ix + cx + 10), min(iy + zim.height, iy + cy + 10)], fill=cc)
        sheet.alpha_composite(zim, (ix, iy))
        short_lbl = pid.replace("dw_", "")
        draw.text((x0 + 6, y0 + 5), short_lbl, fill=(216, 222, 232, 255), font=font_sm)

    # Middle Row: Signature Gables, Wall-Dormer, Vestibule & Roof Step-Joins (2x)
    py1 = 46 + top_row_h + 16
    featured_row1 = [
        ("dw_tall_gable_7w", 260),
        ("dw_vestibule_gable_4w", 176),
        ("dw_wall_dormer_3w", 156),
        ("dw_roof_verge_l", 112),
        ("dw_roof_mid_a", 112),
        ("dw_roof_mid_b", 112),
        ("dw_roof_verge_r", 112),
        ("dw_roof_wing_join_r", 132),
        ("dw_roof_wing_join_l", 132),
    ]
    cx = 16
    for pid, bw in featured_row1:
        paste_part_card(pid, cx, py1, bw, 204)
        cx += bw + 10

    # Bottom Row: Stepped Corners, Shadow Walls, Plaster/Plinth Walls, Band, Chimney & Dormer Windows (2x)
    py2 = py1 + 216
    featured_row2 = [
        ("dw_wall_step_center_l", 118),
        ("dw_wall_step_center_r", 118),
        ("dw_wall_annex_junction_r", 124),
        ("dw_wall_wing_shadow_eave_l", 136),
        ("dw_wall_vestibule_shadow_l", 136),
        ("dw_wall_plaster1f_l", 100),
        ("dw_wall_plaster1f_mA", 104),
        ("dw_wall_plaster1f_r", 100),
        ("dw_band_stone_m", 98),
        ("dw_chimney_limestone_1x2", 122),
        ("dw_win_dormer_arch_lit_1w", 128),
        ("dw_win_gable_lancet_lit_1w", 128),
    ]
    cx = 16
    for pid, bw in featured_row2:
        paste_part_card(pid, cx, py2, bw, 196)
        cx += bw + 6

    sheet.save(out_path)


# =============================================================================
# MAIN EXECUTION & GATE VERIFICATION
# =============================================================================

def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    all_parts: list[tuple[dict[str, Any], Image.Image]] = []
    all_parts.extend(build_roof_parts(PALETTE))
    all_parts.append(build_wall_dormer_3w(PALETTE))
    all_parts.append(build_tall_gable_7w(PALETTE))
    all_parts.append(build_vestibule_gable_4w(PALETTE))
    all_parts.extend(build_wall_and_step_parts(PALETTE))
    all_parts.extend(build_custom_windows(PALETTE))

    must_be_opaque = {
        "dw_wall_plaster_eave_mA",
        "dw_wall_plaster_flush_mB",
        "dw_wall_plaster1f_mA",
        "dw_wall_plaster1f_mB",
        "dw_wall_wing1f_m",
        "dw_wall_wing_shadow_eave_l",
        "dw_wall_vestibule_shadow_l",
        "dw_wall_vestibule_top_shd_m",
        "dw_band_stone_m",
        "dw_wall_step_center_l",
        "dw_wall_step_center_r",
    }

    pv_errors = 0
    part_entries: list[dict[str, Any]] = []
    print(f"=== Validating {len(all_parts)} `10_dormer_stepped_wings` Modular Parts ===")
    for pdef, im in all_parts:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        fpath = PARTS_DIR / fname
        im.save(fpath)

        arr = np.asarray(im)
        if pid in must_be_opaque:
            assert (arr[:, :, 3] == 255).all(), f"{pid} MUST be 100% opaque!"
        if pid == "dw_wall_dormer_3w":
            assert (arr[16:32, :, 3] == 255).all(), "dw_wall_dormer_3w bottom row MUST be 100% opaque!"

        rep = verify_part_image(fpath, PALETTE, max_interior_dark0_ratio=0.28)
        role_errs = verify_part_role_rules({**pdef, "file": fname}, fpath, PALETTE)
        pv_errors += rep.palette_violations + rep.alpha_violations + rep.pure_black_pixels
        if not rep.ok or role_errs:
            raise AssertionError(f"Part {pid} failed gates: rep={rep.errors}, role={role_errs}")

        print(
            f"  [OK] {fname:32s} {rep.width:3d}x{rep.height:2d}  "
            f"cols={rep.unique_colors:2d}  pv={rep.palette_violations}  av={rep.alpha_violations}  "
            f"dark0={rep.interior_dark0_ratio:.3f}"
        )
        part_entries.append({**pdef, "file": fname})

    col_errs, _col_warns = verify_parts_collection(part_entries, PARTS_DIR, PALETTE)
    if col_errs:
        raise AssertionError(f"Parts collection errors: {col_errs}")

    # Local kit.json inside owned output dir
    kit_path = OUT_ROOT / "kit.json"
    kit_doc = {
        "id": "10_dormer_stepped_wings",
        "name": "쌍둥이 벽체 도머 · T자 단차 날개",
        "partsDir": "parts",
        "parts": part_entries,
    }
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Initialize v3 2-Layer Compiler & register shared `parts_v2/`
    compiler = LayeredBuildingCompiler(kit_path)
    compiler.parts_v2_dir = PARTS_V2_DIR
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = PARTS_V2_DIR / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_3_house_recipes()
    house_manifest_list: list[dict[str, Any]] = []
    house_scenes_1x: list[tuple[str, str, Image.Image]] = []
    comp_map: dict[str, CompiledLayeredBuilding] = {}

    print("\n=== Compiling 3 Classic RPG Maker 2-Layer House Archetypes ===")
    for rec in recipes:
        o_errs = compiler.verify_no_opening_overlap(rec)
        if o_errs:
            raise AssertionError(f"Opening overlap in {rec.id}: {o_errs}")

        comp = compiler.compile_recipe(rec, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{rec.id}: pixel_diff_vs_flat={comp.pixel_diff_vs_flat} != 0"

        # Validate assembled building sprite against locked Beodeul palette & dark0 <= 0.28!
        tmp_check = OUT_ROOT / f"_tmp_{rec.id}.png"
        comp.closed_door_image.save(tmp_check)
        brep = verify_part_image(tmp_check, PALETTE, max_interior_dark0_ratio=0.28)
        tmp_check.unlink(missing_ok=True)
        pv_errors += brep.palette_violations + brep.alpha_violations + brep.pure_black_pixels
        if not brep.ok:
            raise AssertionError(f"Compiled building {rec.id} failed check: {brep.errors}")

        hero_off = (-20, 4) if rec.id == "house_02_t_stepped_wings" else (-14, 4)
        scene_1x = render_house_on_grass(
            comp.closed_door_image,
            rec.door_events[0],
            grass_tile,
            hero_im,
            pad_x=1,
            pad_top=1,
            pad_bot=2,
            hero_offset_px=hero_off,
        )
        out_house_png = OUT_ROOT / f"{rec.id}.png"
        scale_nn(scene_1x, 2).save(out_house_png)

        comp_map[rec.id] = comp
        house_scenes_1x.append((rec.id, rec.name, scene_1x))
        house_manifest_list.append({
            "id": rec.id,
            "name": rec.name,
            "file": out_house_png.name,
            "widthTiles": rec.width,
            "heightTiles": rec.height,
            "lowerOnlyCells": comp.lower_only_cells,
            "upperOnlyCells": comp.upper_only_cells,
            "dualLayerCells": comp.dual_layer_cells,
            "fallbackCompositeCells": comp.fallback_composite_cells,
            "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
            "buildingDark0Ratio": round(brep.interior_dark0_ratio, 4),
            "doorEvent": {
                "x": rec.door_events[0].x,
                "y": rec.door_events[0].y,
                "w": rec.door_events[0].w,
                "h": rec.door_events[0].h,
                "cavityPart": rec.door_events[0].cavity_part,
                "doorStrip": rec.door_events[0].door_strip,
                "doorClosedPart": rec.door_events[0].door_closed_part,
            },
        })
        print(
            f"  [OK] {rec.id:30s} ({rec.width:2d}x{rec.height:2d} tiles)  "
            f"lo={comp.lower_only_cells:2d}  up={comp.upper_only_cells:2d}  dual={comp.dual_layer_cells:2d}  "
            f"comp_fb={comp.fallback_composite_cells}  diff={comp.pixel_diff_vs_flat}  dark0={brep.interior_dark0_ratio:.3f}"
        )

    # Animated 4-frame door GIF of `house_02_t_stepped_wings` (2x nearest-neighbor)
    gif_path = OUT_ROOT / "anim_house_02.gif"
    build_anim_house_02_gif(comp_map["house_02_t_stepped_wings"], compiler, grass_tile, hero_im, gif_path)

    # 2x zoomed QA Showcase of all 3 houses + modular dormer/stepped-wing/vestibule parts
    qa_path = OUT_ROOT / "qa_showcase.png"
    build_qa_showcase(house_scenes_1x, all_parts, qa_path)

    manifest = {
        "slug": "10_dormer_stepped_wings",
        "title": "쌍둥이 벽체 도머 · T자 단차 날개",
        "partsCount": len(all_parts),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "houses": house_manifest_list,
    }
    manifest_path = OUT_ROOT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("\n=== Manifest Summary ===")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
