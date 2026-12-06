#!/usr/bin/env python3
"""Archetype Pack 04: `04_twin_gable_gatehouse` (쌍둥이 앞박공 · 마차 아치 게이트하우스 & U/H자 저택).

Authors 21 custom 16px-grid modular parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (pv=0, av=0, #000000=0px,
interior_dark0_ratio <= 0.28), reuses shared v3 parts from `parts/` and
`parts_v2/`, and compiles 3 distinct 2-layer RPG Maker twin-gable compounds:
  1. `house_01_arch_gatehouse.png` (14w x 11h twin 5w front-gable gatehouse +
     open 64x64 central stone carriageway arch tunnel + symmetric flanking doors)
  2. `house_02_h_twin_gable.png` (12w x 10h H-plan twin 4w vertical-gable manor
     connected by a recessed central terracotta wing + courtyard cast shadows)
  3. `house_03_u_projecting_gables.png` (12w x 10h continuous E-W main hall with
     twin forward-projecting 4w cross-gable wings framing a U-courtyard)

Owned outputs ONLY:
  - scripts/content/beodeul-bgen-v1/arch_types/twin_gable_gatehouse.py
  - tiledata/beodeul-city/bgen-v1/arch_types/04_twin_gable_gatehouse/**
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[4]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.combinator import (  # noqa: E402
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.palette import (  # noqa: E402
    TILE_SIZE,
    LoadedPalette,
    load_palette,
    verify_part_image,
)

SLUG = "04_twin_gable_gatehouse"
TITLE = "쌍둥이 앞박공 · 마차 아치 게이트하우스"

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
KIT_PATH = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "kit.json"
OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / SLUG
PARTS_OUT_DIR = OUT_DIR / "parts"

GRASS_TILE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/pilot-modular/grass_tile.png"
)
HERO_SPRITE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/pilot-v2/hero_24x32.png"
)

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
TR: RGBA = (0, 0, 0, 0)


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel canvas strictly bound to `beodeul-city.json` ramps."""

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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# =============================================================================
# SHARED BEODEUL SURFACE & GABLE SHADERS (0.00px Seam Guaranteed)
# =============================================================================


def gable_diag_terracotta_px(cv: Canvas, x: int, y: int, width_px: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal-course terracotta shingles for `4w` (64px) or `5w` (80px) gables.

    Every vertical term is strictly periodic mod 4 or mod 8, so stacking
    `north_cap -> slope * N -> front_gable` yields 0.00px horizontal seam!
    """
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]

    mid_f = (width_px - 1) / 2.0
    r0 = width_px // 2 - 2  # 30 for 64px, 38 for 80px

    # Outer sculpted terracotta roof eave trim (zero black ink)
    if x == 0:
        return tc[11]
    if x == 1:
        return tc[22] if (y % 4 != 0) else rd[12]
    if x == width_px - 2:
        return rd[9] if (y % 4 != 0) else rd[5]
    if x == width_px - 1:
        return tc[4]

    # Central 4px 3D cylindrical terracotta ridge roll
    r_joint = (y % 4) == 0
    if x == r0:
        return tc[19] if r_joint else tc[23]
    if x == r0 + 1:
        return tc[17] if r_joint else (gd[1] if (y % 8 == 2) else tc[22])
    if x == r0 + 2:
        return rd[11] if r_joint else tc[16]
    if x == r0 + 3:
        return rd[4] if (y % 4 in (0, 3)) else rd[6]

    dx = int(round(abs(x - mid_f)))
    shift = int(round(dx * 0.72))
    d = y - shift
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < r0:
        # Sunlit West `╱` slope
        if c_mod == 0:
            return rd[8] if sx == 0 else rd[11]
        if c_mod == 3:
            if sx == 1:
                return gd[1] if (course == 0 and (x % 12 == 9)) else tc[23]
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


def paint_scalloped_terracotta(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 102,
    phase_x: int = 0,
    shade_bias: int = 0,
) -> None:
    """Authentic Beodeul staggered scalloped clay shingles matching `tc_roof_hip_mA/mB`."""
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
            gx = x + phase_x + stag
            tile_col = gx // 4
            tx = gx % 4
            h = _hash2(tile_col, course, seed)

            if shade_bias < 0:
                crown = rd[11] if (h % 3 == 0) else (rd[9] if (h % 2 == 0) else tc[14])
                body = rd[7] if (h % 3 == 0) else (rd[6] if (h % 2 == 0) else rd[8])
                overlap = rd[3] if (h % 2 == 0) else tc[4]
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
                    col = rd[12] if shade_bias >= 0 else rd[6]
            else:
                if tx in (1, 2):
                    col = rd[13] if (v_frac < 0.5 and shade_bias >= 0) else (rd[11] if shade_bias >= 0 else rd[5])
                else:
                    col = overlap
            cv.px(x, y, col)


def paint_roof_ridge_and_eaves(
    cv: Canvas, x0: int, x1: int, ridge_y: int = 6, eave_y: int = 44, *, shaded: bool = False
) -> None:
    """Sculpted terracotta ridge roll and stone dentil eaves matching `tc_roof_hip_*`."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gy = cv.ramps["grey"]
    gd = cv.ramps["gold"]

    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        if shaded:
            cv.px(x, ridge_y, tc[5] if joint else tc[6])
            cv.px(x, ridge_y + 1, rd[11] if not joint else rd[8])
            cv.px(x, ridge_y + 2, rd[4])
        else:
            cv.px(x, ridge_y, tc[11] if joint else tc[8])
            if joint:
                cv.px(x, ridge_y + 1, tc[19])
            else:
                cv.px(x, ridge_y + 1, gd[1] if (x % 8 == 2) else (tc[23] if (x % 2 == 1) else tc[22]))
            cv.px(x, ridge_y + 2, rd[6] if joint else rd[12])

    for x in range(x0, x1 + 1):
        dentil = (x % 4) in (1, 2)
        if shaded:
            cv.px(x, eave_y, rd[6] if dentil else rd[3])
            cv.px(x, eave_y + 1, tc[5] if dentil else tc[3])
            cv.px(x, eave_y + 2, gy[9] if dentil else gy[4])
            cv.px(x, eave_y + 3, gy[5])
        else:
            cv.px(x, eave_y, rd[12] if dentil else rd[5])
            cv.px(x, eave_y + 1, tc[8] if dentil else tc[5])
            cv.px(x, eave_y + 2, gy[15] if dentil else gy[8])
            cv.px(x, eave_y + 3, tc[6] if (x % 8 == 0) else gy[11])


def paint_plaster_surface(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 21,
    shade: int = 0,
    top_shadow: bool = False,
) -> None:
    """Warm Beodeul cream lime-plaster (`thouse.png` / Reference #5, #12, #15 aesthetic)."""
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            h = _hash2(x, y, seed)
            diag_tick = (_hash2((x + y) // 2, y // 3, seed + 7) % 19 == 0) and ((x + y) % 4 == 0)
            if shade < 0:
                if top_shadow and y == y0:
                    col = gy[6]
                elif top_shadow and y == y0 + 1:
                    col = pl[1]
                elif diag_tick:
                    col = pl[1]
                else:
                    col = pl[4] if ((x + y + h) % 3 != 0) else pl[3]
            else:
                if top_shadow and y == y0:
                    col = pl[4] if (x % 4 == 0) else pl[5]
                elif top_shadow and y == y0 + 1:
                    col = pl[7] if (x % 3 != 0) else pl[6]
                elif diag_tick:
                    col = pl[6] if (h & 1) else pl[7]
                elif h % 11 == 0:
                    col = pl[12]
                elif h % 7 == 0:
                    col = pl[11]
                elif h % 17 == 0:
                    col = pl[8]
                else:
                    col = pl[10] if ((x + y) % 3 != 0) else pl[9]
            cv.px(x, y, col)


def paint_corner_quoins_2f(cv: Canvas, x0: int, x1: int, y0: int, y1: int, side: str) -> None:
    """Dressed long-and-short warm limestone corner quoins on cream plaster walls."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    courses = [0, 5, 11, 16, 22, 27, 32, 38, 44, 48]
    for ci in range(len(courses) - 1):
        cy0 = max(y0, courses[ci])
        cy1 = min(y1, courses[ci + 1] - 1)
        if cy0 > cy1:
            continue
        qw = 6 if (ci % 2 == 0) else 4
        if side == "left":
            qa, qb = x0, min(x1, x0 + qw - 1)
            for yy in range(cy0, cy1 + 1):
                for xx in range(qa, qb + 1):
                    if xx == qa:
                        cv.px(xx, yy, gy[13] if yy == cy1 else gy[18])
                    elif yy == cy1 and cy1 < y1:
                        cv.px(xx, yy, pl[1])
                    elif xx == qb:
                        cv.px(xx, yy, pl[3])
                    elif yy == cy0 or xx == qa + 1:
                        cv.px(xx, yy, gy[24] if yy == cy0 else gy[22])
                    else:
                        cv.px(xx, yy, pl[7] if yy < cy1 - 1 else pl[5])
            # 1px subtle stone relief shadow on adjacent plaster
            if qb + 1 <= x1:
                for yy in range(cy0, cy1 + 1):
                    cv.px(qb + 1, yy, pl[6])
        else:
            qa, qb = max(x0, x1 - qw + 1), x1
            for yy in range(cy0, cy1 + 1):
                for xx in range(qa, qb + 1):
                    if xx == qb:
                        cv.px(xx, yy, gy[7])
                    elif yy == cy1 and cy1 < y1:
                        cv.px(xx, yy, gy[10])
                    elif xx == qa:
                        cv.px(xx, yy, pl[3])
                    elif yy == cy0:
                        cv.px(xx, yy, gy[19])
                    else:
                        cv.px(xx, yy, gy[16] if xx < qb - 1 else gy[12])


def paint_stone_courses_1f(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 12,
    shade: int = 0,
    with_plinth: bool = True,
    top_shadow: bool = True,
) -> None:
    """Warm dressed limestone ashlar matching `tc_wall_stone1f_*` horizontal course heights."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]

    plinth_top = y1 - 3 if with_plinth else y1 + 1
    courses = [0, 5, 11, 16, 22, 28, 34, 40, 46, 52, 58, 64]

    if shade < 0:
        families = (
            (gy[12], gy[9], gy[6]),
            (pl[1], gy[8], gy[5]),
            (gy[11], gy[8], gy[5]),
            (pl[0], gy[7], gy[4]),
        )
    else:
        families = (
            (gy[18], pl[5], pl[3]),
            (pl[6], pl[4], pl[1]),
            (gy[19], gy[16], gy[14]),
            (pl[5], pl[3], gy[13]),
            (gy[17], gy[15], gy[13]),
            (pl[6], gy[18], pl[3]),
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
        is_bot_mortar = (y0 + courses[ci + 1] - 1) < plinth_top
        pat = widths_pool[(ci + seed) % len(widths_pool)]
        cur_x = x0 - ((ci * 4 + seed * 3) % 6)
        bi = 0
        while cur_x <= x1:
            bw = pat[bi % len(pat)]
            bx0 = max(x0, cur_x)
            bx1 = min(x1, cur_x + bw - 1)
            if bx0 <= bx1:
                h = _hash2(bi, ci, seed)
                hi, mid, lo = families[h % len(families)]
                m_h = (gy[4] if shade < 0 else gy[9]) if ((bi + ci) % 3 == 0) else (gy[5] if shade < 0 else pl[0])
                m_v = gy[4] if shade < 0 else (pl[0] if (bi % 2 == 0) else gy[12])
                for yy in range(cy0, cy1 + 1):
                    for xx in range(bx0, bx1 + 1):
                        if is_bot_mortar and yy == cy1:
                            col = m_h
                        elif xx == bx1 and bx1 < x1:
                            col = m_v
                        elif yy == cy0:
                            col = hi if xx < bx1 else mid
                        elif is_bot_mortar and yy == cy1 - 1:
                            col = lo if ((xx + h) % 3 != 0) else mid
                        elif xx == bx0 and bx0 > x0:
                            col = hi if yy <= cy0 + 1 else mid
                        else:
                            col = mid if ((xx + yy + h) % 7 != 0) else lo
                        cv.px(xx, yy, col)
            cur_x += bw
            bi += 1

    if top_shadow and y1 - y0 >= 12:
        for xx in range(x0, x1 + 1):
            cv.px(xx, y0, gy[3] if shade < 0 else (tc[6] if (xx % 4 == 0) else gy[5]))
            if y0 + 1 < plinth_top:
                cv.px(xx, y0 + 1, gy[5] if shade < 0 else (gy[9] if (xx % 3 != 0) else pl[0]))

    if with_plinth and plinth_top <= y1:
        for xx in range(x0, x1 + 1):
            joint = ((xx - x0 + 3) % 8 == 0) and (x0 < xx < x1)
            if shade < 0:
                cv.px(xx, plinth_top, gy[6] if joint else gy[9])
                if plinth_top + 1 <= y1:
                    cv.px(xx, plinth_top + 1, gy[3] if joint else gy[4])
                if plinth_top + 2 <= y1:
                    cv.px(xx, plinth_top + 2, gy[1] if joint else gy[2])
                if plinth_top + 3 <= y1:
                    cv.px(xx, plinth_top + 3, gy[0])
            else:
                cv.px(xx, plinth_top, gy[10] if joint else (gy[18] if (xx % 8 == 1) else gy[15]))
                if plinth_top + 1 <= y1:
                    cv.px(xx, plinth_top + 1, gy[5] if joint else gy[7])
                if plinth_top + 2 <= y1:
                    cv.px(xx, plinth_top + 2, gy[2] if joint else gy[4])
                if plinth_top + 3 <= y1:
                    cv.px(xx, plinth_top + 3, gy[1] if ((xx + seed) % 3 == 0) else gy[2])


def fill_warm_candle_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm radial candlelight glow (zero 1px barcode stripes)."""
    tc = cv.ramps["terracotta"]
    gd = cv.ramps["gold"]
    cx = (x0 + x1) / 2.0
    cy = y0 + (y1 - y0) * 0.58
    rx = max(1.0, (x1 - x0 + 1) / 2.0)
    ry = max(1.0, (y1 - y0 + 1) / 2.0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if y == y0:
                col = tc[14] if d > 0.65 else tc[19]
            elif d < 0.42:
                col = gd[1]
            elif d < 0.75:
                col = gd[0] if ((x + y) % 5 != 0) else gd[1]
            elif d < 0.98:
                col = tc[23]
            else:
                col = tc[19]
            cv.px(x, y, col)


def add_overlay_drop_shadow(cv: Canvas, col: RGB) -> None:
    """Crisp 1px right & bottom wall drop shadow onto transparent pixels."""
    orig = cv.buf[:, :, 3] == 255
    for y in range(cv.h):
        for x in range(cv.w):
            if orig[y, x]:
                continue
            if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                cv.px(x, y, col)


# =============================================================================
# AUTHOR ALL 21 MODULAR PARTS FOR `04_twin_gable_gatehouse`
# =============================================================================


def author_parts(pal: LoadedPalette) -> list[dict[str, Any]]:
    PARTS_OUT_DIR.mkdir(parents=True, exist_ok=True)
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    gd = pal.ramps["gold"]

    catalog: list[dict[str, Any]] = []

    def save_part(cv: Canvas, pid: str, role: str, desc: str, **extra: Any) -> None:
        fname = f"{pid}.png"
        out_path = PARTS_OUT_DIR / fname
        cv.to_image().save(out_path)
        rep = verify_part_image(out_path, pal, max_interior_dark0_ratio=0.28)
        if not rep.ok:
            raise AssertionError(f"Part verification failed for {pid}: {rep.errors}")
        entry: dict[str, Any] = {
            "id": pid,
            "file": fname,
            "role": role,
            "w": cv.w // TILE_SIZE,
            "h": cv.h // TILE_SIZE,
            "description": desc,
            "opaquePixels": rep.opaque_pixels,
            "uniqueColors": rep.unique_colors,
            "interiorDark0Ratio": round(rep.interior_dark0_ratio, 4),
        }
        entry.update(extra)
        catalog.append(entry)

    # -------------------------------------------------------------------------
    # 1. `tg_gable5_north_cap_5x2` (5x2 = 80x32): Standalone `ʌ` North Ridge Cap
    #    Matches Reference Image Row 2 #12 pointed northern twin-gable peaks!
    # -------------------------------------------------------------------------
    cv_n5 = Canvas(5, 2, pal)
    for x in range(80):
        dx = int(round(abs(x - 39.5)))
        yt = 2 + int(round(dx * 0.72))  # y=2 at apex (x=39..40) -> y=30 at outer edges (x=0, 79)
        is_left = x < 40
        for y in range(yt, 32):
            if y == yt:
                # Sculpted terracotta north verge cap tile
                if 38 <= x <= 41:
                    cv_n5.px(x, y, gd[1] if x in (38, 39) else tc[21])
                else:
                    cv_n5.px(x, y, tc[21] if is_left else rd[9])
            elif y == yt + 1 and not (38 <= x <= 41):
                cv_n5.px(x, y, tc[23] if is_left else rd[12])
            else:
                cv_n5.px(x, y, gable_diag_terracotta_px(cv_n5, x, y, 80))
    # Sculpted stone-and-terracotta north ridge finial tip at apex (x=38..41, y=0..2)
    cv_n5.px(39, 0, tc[23]); cv_n5.px(40, 0, tc[19])
    cv_n5.px(38, 1, tc[22]); cv_n5.px(39, 1, gd[1]); cv_n5.px(40, 1, tc[22]); cv_n5.px(41, 1, rd[12])
    save_part(cv_n5, "tg_gable5_north_cap_5x2", "gable_valley", "5칸(80px) 쌍둥이 앞박공 북측 3/4 뾰족 용마루 마감 지붕")

    # -------------------------------------------------------------------------
    # 2. `tg_gable5_slope_5x1` (5x1 = 80x16): Repeatable N-S `╱ ╲` Gable Slope
    # -------------------------------------------------------------------------
    cv_s5 = Canvas(5, 1, pal)
    for y in range(16):
        for x in range(80):
            cv_s5.px(x, y, gable_diag_terracotta_px(cv_s5, x, y, 80))
    save_part(cv_s5, "tg_gable5_slope_5x1", "gable_slope", "5칸(80px) 쌍둥이 박공 8px 주기 무이음 사선 기와 사면")

    # -------------------------------------------------------------------------
    # 3. `tg_gable5_front_ashlar_5x3` (5x3 = 80x48): Monumental 5w Front Gable
    #    Reference #12: crisp stone-coped bargeboard + cream lime-plaster wall +
    #    corner quoins + centered arched twin-lancet attic window!
    # -------------------------------------------------------------------------
    cv_f5 = Canvas(5, 3, pal)
    paint_plaster_surface(cv_f5, 2, 6, 77, 45, seed=51)
    paint_corner_quoins_2f(cv_f5, 2, 77, 34, 45, "left")
    paint_corner_quoins_2f(cv_f5, 2, 77, 34, 45, "right")

    for x in range(80):
        dx = int(round(abs(x - 39.5)))
        barge_y = 2 + int(round(dx * 0.72))  # y=2 at apex -> y=30 at outer eaves
        is_left = x < 40
        for y in range(48):
            if y < barge_y:
                cv_f5.px(x, y, gable_diag_terracotta_px(cv_f5, x, y, 80))
            elif y == barge_y:
                cv_f5.px(x, y, rd[6] if is_left else rd[3])  # roof-to-coping drip line
            elif y == barge_y + 1:
                cv_f5.px(x, y, gy[24] if is_left else gy[19])  # sunlit dressed limestone raking coping top
            elif y == barge_y + 2:
                cv_f5.px(x, y, pl[8] if is_left else gy[16])   # limestone coping face
            elif y == barge_y + 3:
                cv_f5.px(x, y, tc[12] if is_left else tc[8])   # warm oak under-barge molding
            elif y == barge_y + 4:
                cv_f5.px(x, y, tc[6] if is_left else tc[4])    # deep soffit shadow line
            elif y in (barge_y + 5, barge_y + 6) and 2 <= x <= 77 and y <= 44:
                cv_f5.px(x, y, pl[4] if y == barge_y + 5 else pl[6])  # 2px soffit cast shadow onto plaster
            elif x < 2 or x > 77:
                cv_f5.px(x, y, None)

    # Carved stone eave corbel kneelers at outer gable corners (`x=1..5` & `x=74..78, y=32..36`)
    cv_f5.rect(1, 33, 5, 35, gy[19]); cv_f5.hline(1, 5, 35, gy[11])
    cv_f5.rect(74, 33, 78, 35, gy[15]); cv_f5.hline(74, 78, 35, gy[7])
    # Sculpted stone apex finial block (`x=38..41, y=0..4`)
    cv_f5.rect(39, 0, 40, 1, gy[24])
    cv_f5.rect(38, 1, 41, 3, gy[22]); cv_f5.vline(41, 1, 3, gy[14])

    # Centered Twin-Lancet Stone Attic Window (`x=31..48, y=17..37`, dead-center at x=39.5!)
    for y in range(17, 36):
        for x in range(31, 49):
            # Twin pointed/arched lancets centered at x=35.5 and x=43.5
            in_outer = False
            for lcx in (35.5, 43.5):
                if y >= 22:
                    if abs(x - lcx) <= 4.0:
                        in_outer = True
                else:
                    if math.hypot((x - lcx) / 4.2, (y - 22.0) / 5.0) <= 1.0:
                        in_outer = True
            if in_outer:
                cv_f5.px(x, y, gy[22] if x < 40 else gy[15])
    # Carve & fill twin warm-lit lancet apertures (`x=33..37` and `x=42..46`, `y=20..34`)
    for lx0 in (33, 42):
        cv_f5.rect(lx0 - 1, 21, lx0 + 5, 34, tc[6])
        fill_warm_candle_glass(cv_f5, lx0, 22, lx0 + 4, 33)
        # Pointed arch top of glass
        cv_f5.hline(lx0 + 1, lx0 + 3, 20, tc[19])
        cv_f5.hline(lx0 + 1, lx0 + 3, 21, gd[1])
        # Leaded cross muntin
        cv_f5.vline(lx0 + 2, 20, 33, tc[8])
        cv_f5.hline(lx0, lx0 + 4, 27, tc[8])
    # Central carved stone mullion (`x=39..40`) + projecting corbelled sill (`x=30..49, y=35..38`)
    cv_f5.vline(39, 20, 34, gy[22]); cv_f5.vline(40, 20, 34, gy[13])
    cv_f5.hline(30, 49, 35, gy[24])
    cv_f5.hline(30, 49, 36, gy[17])
    cv_f5.hline(31, 48, 37, gy[9])
    cv_f5.vline(49, 22, 36, pl[4])  # 1px window frame shadow on plaster

    # Subtle horizontal limestone & oak gable-base stringcourse (`y=45..47, x=2..77`)
    cv_f5.hline(2, 77, 45, gy[22])
    cv_f5.hline(2, 77, 46, gy[14])
    cv_f5.hline(2, 77, 47, pl[3])
    cv_f5.px(2, 46, gy[18]); cv_f5.px(77, 46, gy[7])
    save_part(cv_f5, "tg_gable5_front_ashlar_5x3", "gable_front", "5칸(80px) 석재 코핑·크림 회반죽 정면 대형 박공 페디먼트(쌍란셋 다락창)")

    # -------------------------------------------------------------------------
    # 4. `tg_gable4_north_cap_4x2` (4x2 = 64x32): Standalone `ʌ` North Cap (H-plan)
    #    Joins shared `tc_gable_slope_4w` (64x16) with 0.00px seam!
    # -------------------------------------------------------------------------
    cv_n4 = Canvas(4, 2, pal)
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        yt = 2 + int(round(dx * 0.72))  # y=2 at apex -> y=25 at outer edges (x=0, 63)
        is_left = x < 32
        for y in range(yt, 32):
            if y == yt:
                if 30 <= x <= 33:
                    cv_n4.px(x, y, gd[1] if x in (30, 31) else tc[21])
                else:
                    cv_n4.px(x, y, tc[21] if is_left else rd[9])
            elif y == yt + 1 and not (30 <= x <= 33):
                cv_n4.px(x, y, tc[23] if is_left else rd[12])
            else:
                cv_n4.px(x, y, gable_diag_terracotta_px(cv_n4, x, y, 64))
    cv_n4.px(31, 0, tc[23]); cv_n4.px(32, 0, tc[19])
    cv_n4.px(30, 1, tc[22]); cv_n4.px(31, 1, gd[1]); cv_n4.px(32, 1, tc[22]); cv_n4.px(33, 1, rd[12])
    save_part(cv_n4, "tg_gable4_north_cap_4x2", "gable_valley", "4칸(64px) H자 독립 박공 북측 3/4 뾰족 용마루 마감 지붕")

    # -------------------------------------------------------------------------
    # 5. `tg_gable4_front_plaster_4x2` (4x2 = 64x32): 4w Plaster/Quoin Front Gable
    #    Matches Reference #5 smooth cream-plaster vertical gable tower!
    # -------------------------------------------------------------------------
    cv_f4 = Canvas(4, 2, pal)
    paint_plaster_surface(cv_f4, 2, 5, 61, 29, seed=55)
    paint_corner_quoins_2f(cv_f4, 2, 61, 25, 29, "left")
    paint_corner_quoins_2f(cv_f4, 2, 61, 25, 29, "right")

    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        barge_y = 2 + int(round(dx * 0.72))  # y=2 at apex -> y=25 at outer eaves
        is_left = x < 32
        for y in range(32):
            if y < barge_y:
                cv_f4.px(x, y, gable_diag_terracotta_px(cv_f4, x, y, 64))
            elif y == barge_y:
                cv_f4.px(x, y, rd[6] if is_left else rd[3])
            elif y == barge_y + 1:
                cv_f4.px(x, y, gy[24] if is_left else gy[19])
            elif y == barge_y + 2:
                cv_f4.px(x, y, pl[8] if is_left else gy[16])
            elif y == barge_y + 3:
                cv_f4.px(x, y, tc[8] if is_left else tc[5])
            elif y == barge_y + 4 and 2 <= x <= 61 and y <= 28:
                cv_f4.px(x, y, pl[4] if is_left else pl[3])
            elif x < 2 or x > 61:
                cv_f4.px(x, y, None)

    cv_f4.rect(1, 26, 4, 28, gy[19])
    cv_f4.rect(59, 26, 62, 28, gy[14])
    # Centered arched attic window (`x=26..37, y=13..25`)
    cv_f4.rect(26, 15, 37, 24, gy[20]); cv_f4.vline(37, 15, 24, gy[13])
    cv_f4.hline(27, 36, 14, gy[22]); cv_f4.hline(28, 35, 13, gy[24])
    cv_f4.rect(28, 15, 35, 23, tc[7])
    fill_warm_candle_glass(cv_f4, 29, 16, 34, 22)
    cv_f4.vline(31, 15, 23, tc[9]); cv_f4.hline(28, 35, 19, tc[9])
    cv_f4.hline(25, 38, 24, gy[24]); cv_f4.hline(26, 37, 25, gy[11])
    cv_f4.vline(38, 16, 25, pl[4])

    # Subtle stringcourse tie molding (`y=29..31, x=2..61`)
    cv_f4.hline(2, 61, 29, gy[22])
    cv_f4.hline(2, 61, 30, gy[14])
    cv_f4.hline(2, 61, 31, pl[3])
    save_part(cv_f4, "tg_gable4_front_plaster_4x2", "gable_front", "4칸(64px) 석재 코핑·크림 회반죽 정면 박공 페디먼트")

    # -------------------------------------------------------------------------
    # 6. `tg_bridge_roof_terrace_6x3` (6x3 = 96x48): Central Flat-Terrace &
    #    Scalloped-Terracotta Connecting Roof (Reference #12!)
    #    Visible center is x=16..79 (cols 5..8), with x=0..15 & x=80..95 under-wing tie-ins!
    # -------------------------------------------------------------------------
    cv_br = Canvas(6, 3, pal)
    # A) Lower front scalloped terracotta skirt (`y=25..43`) + dentil cornice (`y=44..47`)
    paint_scalloped_terracotta(cv_br, 0, 25, 95, 43, seed=108)
    paint_roof_ridge_and_eaves(cv_br, 0, 95, ridge_y=22, eave_y=44)

    # B) Upper Flat Terracotta Parapet Terrace Deck (`y=5..24`, exact Reference #12 `□` deck!)
    # North raised terracotta curb (`y=5..7`)
    for x in range(0, 96):
        joint = (x % 6) == 0
        cv_br.px(x, 5, tc[10] if joint else tc[13])
        cv_br.px(x, 6, tc[21] if joint else (gd[1] if x % 12 == 3 else tc[23]))
        cv_br.px(x, 7, rd[11] if joint else tc[18])
    # Inner north curb drop shadow onto flat deck (`y=8..9`)
    cv_br.hline(0, 95, 8, rd[6])
    cv_br.hline(0, 95, 9, tc[14])

    # Flat baked-terracotta deck field (`y=10..21`) with subtle 8x6 terrace slab seams
    for y in range(10, 22):
        for x in range(0, 96):
            sj_x = (x % 8) == 0
            sj_y = (y - 10) % 6 == 0
            h = _hash2(x // 8, (y - 10) // 6, 77)
            if sj_y:
                col = tc[14] if sj_x else tc[16]
            elif sj_x:
                col = tc[16]
            elif (y - 10) % 6 == 1:
                col = tc[22] if (h % 3 == 0) else tc[21]
            else:
                tones = (tc[20], tc[19], tc[21], tc[18])
                col = tones[(h + (x % 3)) % len(tones)]
            cv_br.px(x, y, col)

    # Framed inner side curbs along visible junction borders (`x=16..18` left, `x=77..79` right, `y=6..23`)
    for y in range(6, 24):
        cv_br.px(16, y, tc[12]); cv_br.px(17, y, tc[22]); cv_br.px(18, y, rd[8])
        cv_br.px(77, y, rd[8]);  cv_br.px(78, y, tc[18]); cv_br.px(79, y, tc[8])

    # C) Genuine 3/4 Diagonal Cast Shadow from the taller West 5w Gable Wing (`x=0..30`)!
    for y in range(5, 48):
        sh_end = 30 - int((y - 5) * 0.28)  # tapers 30 -> 18 (stays 2..14px into visible col 5!)
        for x in range(0, sh_end + 1):
            cur = cv_br.get_rgb(x, y)
            if cur is None:
                continue
            if y >= 44:
                dentil = (x % 4) in (1, 2)
                if y == 44:
                    cv_br.px(x, y, rd[6] if dentil else rd[3])
                elif y == 45:
                    cv_br.px(x, y, tc[5] if dentil else tc[3])
                elif y == 46:
                    cv_br.px(x, y, gy[9] if dentil else gy[4])
                else:
                    cv_br.px(x, y, gy[5])
            elif y >= 25:
                # Ramp-preserving darkened scalloped terracotta
                ry = y - 25
                cy = ry % 4
                tx = (x + (2 if (ry // 4) % 2 else 0)) % 4
                if cy in (0, 3) and tx == 0:
                    cv_br.px(x, y, rd[3])
                elif cy in (1, 2) and tx in (1, 2):
                    cv_br.px(x, y, rd[9] if x < sh_end - 1 else rd[11])
                else:
                    cv_br.px(x, y, rd[6])
            elif 10 <= y <= 21:
                cv_br.px(x, y, tc[11] if ((x % 8 == 0) or ((y - 10) % 6 == 0)) else (tc[14] if x < sh_end - 1 else tc[16]))
            else:
                cv_br.px(x, y, rd[5] if y in (5, 8, 22, 24) else tc[13])

    # D) Clear top-outer under-wing triangles (`x=0..15, y=0..15` and `x=80..95, y=0..15`)
    #    so the bridge roof NEVER pokes above the north diagonal rakes of the twin 5w gables!
    cv_br.rect(0, 0, 15, 15, None)
    cv_br.rect(80, 0, 95, 15, None)
    save_part(cv_br, "tg_bridge_roof_terrace_6x3", "roof_mid", "게이트하우스 중앙 평테라스·기와 연결지붕(좌측 3/4 박공 그림자 포함, 6x3)")

    # -------------------------------------------------------------------------
    # 7 & 8. `tg_roof_verge_l_1x3` & `tg_roof_verge_r_1x3` (1x3 = 16x48 each)
    #        Straight vertical gable-verge E-W roof end caps for `house_03` (#15)!
    # -------------------------------------------------------------------------
    cv_vl = Canvas(1, 3, pal)
    paint_scalloped_terracotta(cv_vl, 2, 9, 15, 43, seed=102)
    paint_roof_ridge_and_eaves(cv_vl, 1, 15, ridge_y=6, eave_y=44)
    # Sculpted West stone/terracotta verge bargeboard (`x=1..3, y=6..47`)
    for y in range(6, 48):
        cv_vl.px(1, y, tc[8] if y < 44 else gy[10])
        cv_vl.px(2, y, gy[22] if y < 44 else gy[16])
        if y < 44:
            cv_vl.px(3, y, tc[21] if (y % 4 != 0) else rd[12])
    save_part(cv_vl, "tg_roof_verge_l_1x3", "roof_left", "연속 본관 수직 박공처마 마감 지붕 좌측(1x3)")

    cv_vr = Canvas(1, 3, pal)
    paint_scalloped_terracotta(cv_vr, 0, 9, 13, 43, seed=104)
    paint_roof_ridge_and_eaves(cv_vr, 0, 14, ridge_y=6, eave_y=44)
    for y in range(6, 48):
        if y < 44:
            cv_vr.px(12, y, rd[8] if (y % 4 != 0) else rd[4])
        cv_vr.px(13, y, gy[15] if y < 44 else gy[11])
        cv_vr.px(14, y, tc[4] if y < 44 else gy[6])
    save_part(cv_vr, "tg_roof_verge_r_1x3", "roof_right", "연속 본관 수직 박공처마 마감 지붕 우측(1x3)")

    # -------------------------------------------------------------------------
    # 9. `tg_arch_carriage_4x4` (4x4 = 64x64, role `arcade_bay`):
    #    MONUMENTAL STONE CARRIAGEWAY ARCH TUNNEL (Reference Image Row 2 #12!)
    #    - 40px wide (`x=12..51`) x 42px clear grass pass-through (`alpha=0`)!
    #    - 13 radial wedge stone voussoirs + sculpted central keystone!
    #    - 3/4 dark stone barrel-vault ceiling soffit + receding West inner pier!
    #    - Stone wheel-guard bollards + 3px West-wing 3/4 vertical drop shadow!
    # -------------------------------------------------------------------------
    cv_arch = Canvas(4, 4, pal)
    # 1) Paint full dressed warm limestone spandrel & pier masonry (`64x64`)
    paint_stone_courses_1f(cv_arch, 0, 0, 63, 63, seed=19, with_plinth=True, top_shadow=True)

    # 3px 3/4 vertical cast shadow down the left pier (`x=0..3`) from projecting West 5w wing
    paint_stone_courses_1f(cv_arch, 0, 0, 3, 63, seed=19, shade=-1, with_plinth=True, top_shadow=True)

    # 2) Carve the Open Semicircular Carriageway Arch + Paint Radial Stone Voussoirs & 3/4 Barrel Vault!
    cx_a = 31.5
    cy_spring = 31.0
    r_in_x, r_in_y = 20.0, 19.0   # Intrados: x=12..51 (40px wide!), crown at y=12
    r_out_x, r_out_y = 26.5, 25.5  # Extrados: 6.5px thick radial voussoir ring, crown at y=5..6

    for y in range(0, 64):
        for x in range(0, 64):
            dx = x - cx_a
            dy = y - cy_spring

            if y <= int(cy_spring):
                d_in = math.hypot(dx / r_in_x, dy / r_in_y)
                d_out = math.hypot(dx / r_out_x, dy / r_out_y)
                in_opening = d_in < 1.0
                in_voussoir = (d_in >= 1.0) and (d_out <= 1.0)
            else:
                in_opening = abs(dx) < r_in_x  # x=12..51 (40px wide!)
                in_voussoir = r_in_x <= abs(dx) <= (r_in_x + 5.5)  # x=6..11 and x=52..57 vertical pier jamb blocks

            if in_voussoir:
                if y <= int(cy_spring):
                    # Radial angle divided into 13 wedge voussoirs (index 6 = central keystone!)
                    ang = math.atan2(-dy, dx)  # 0 (East) .. pi (West)
                    v_pos = (ang / math.pi) * 13.0
                    v_idx = min(12, max(0, int(v_pos)))
                    v_frac = v_pos - v_idx
                    is_seam = (v_frac < 0.085 or v_frac > 0.915) and (v_idx != 6)
                    is_outer_rim = d_out > 0.93
                    is_inner_chamfer = d_in < 1.06

                    if v_idx == 6:
                        # Prominent central sculpted keystone (raised brighter limestone)
                        col = gy[25] if (dx < 0 and d_out < 0.90) else (gy[22] if dx < 0 else gy[18])
                        if abs(dx) <= 0.6 and -23 <= dy <= -20:
                            col = gd[1]  # subtle gilded keystone boss
                    elif is_outer_rim or is_seam:
                        col = gy[7] if dx > 0 else gy[9]
                    elif is_inner_chamfer:
                        col = gy[24] if dx < 4 else gy[18]
                    else:
                        even_v = (v_idx % 2) == 0
                        if dx < 0:
                            col = (gy[22] if even_v else pl[7]) if v_frac < 0.35 else (gy[18] if even_v else pl[5])
                        else:
                            col = (gy[17] if even_v else pl[4]) if v_frac > 0.65 else (gy[14] if even_v else pl[3])
                    cv_arch.px(x, y, col)
                else:
                    # Heavy dressed vertical pier jamb blocks (`x=6..11` left, `x=52..57` right)
                    c_row = (y - 31) // 6
                    c_ym = (y - 31) % 6
                    is_left_j = x < 32
                    if y >= 60:
                        # Dark granite pier plinth
                        cv_arch.px(x, y, gy[4] if y < 62 else gy[1])
                    elif c_ym == 5:
                        cv_arch.px(x, y, gy[8])
                    elif is_left_j:
                        if x == 11:
                            cv_arch.px(x, y, gy[22] if c_ym == 0 else gy[19])
                        elif x == 6:
                            cv_arch.px(x, y, pl[1])
                        else:
                            cv_arch.px(x, y, gy[20] if c_ym == 0 else (gy[17] if c_row % 2 == 0 else pl[5]))
                    else:
                        if x == 52:
                            cv_arch.px(x, y, gy[8] if c_ym > 0 else gy[12])
                        elif x == 57:
                            cv_arch.px(x, y, pl[1])
                        else:
                            cv_arch.px(x, y, gy[16] if c_ym == 0 else (gy[14] if c_row % 2 == 0 else pl[3]))

            elif in_opening:
                # Inside the 40px archway: compute 3/4 Barrel-Vault Soffit + Receding Inner West Pier
                # Intrados top y at this column x:
                t_x = min(0.999, abs(dx) / r_in_x)
                y_intrados = cy_spring - r_in_y * math.sqrt(max(0.0, 1.0 - t_x * t_x))
                # 3/4 perspective: vault ceiling thickness is 9px at center/left, 6px on right
                vault_depth = 9.0 - 2.5 * max(0.0, dx / r_in_x)
                y_vault_end = y_intrados + vault_depth

                if y <= y_vault_end:
                    # Curved 3/4 dark stone barrel-vault ceiling soffit (receding stone courses, NO #000000!)
                    v_t = (y - y_intrados) / max(1.0, vault_depth)
                    rib = (int(round(ang := math.atan2(max(0.1, cy_spring + 8 - y), dx) * 9.0)) % 3 == 0)
                    if y >= y_vault_end - 1.0:
                        # Rear north arch exit rim silhouette!
                        cv_arch.px(x, y, gy[5] if dx < 0 else gy[3])
                    elif v_t < 0.32:
                        cv_arch.px(x, y, gy[1] if rib else gy[2])
                    elif v_t < 0.70:
                        cv_arch.px(x, y, gy[2] if rib else gy[3])
                    else:
                        cv_arch.px(x, y, gy[4] if dx < 0 else gy[2])
                elif 12 <= x <= 17 and y <= 56 - (x - 12) // 2:
                    # Receding 3/4 West inner tunnel stone pier wall!
                    # Terminates diagonally at y=54..56 (north tunnel exit plinth -> opens to grass below!)
                    y_north_base = 56 - (x - 12) // 2
                    if y >= y_north_base - 1:
                        cv_arch.px(x, y, gy[1])
                    elif (y % 6) == 0:
                        cv_arch.px(x, y, gy[2])
                    elif x == 17:
                        cv_arch.px(x, y, gy[3])
                    else:
                        cv_arch.px(x, y, gy[5] if (x in (13, 14) and y % 6 == 1) else gy[4])
                elif 50 <= x <= 51 and y <= 57:
                    # Subtle 2px dark shaded East inner jamb reveal
                    cv_arch.px(x, y, gy[1] if y >= 56 else (gy[2] if x == 50 else gy[3]))
                else:
                    # 100% OPEN TRANSPARENT CARRIAGEWAY PASS-THROUGH (real grass shows underneath!)
                    cv_arch.px(x, y, None)

    # Raised sculpted central Keystone cap (`x=29..34, y=3..11`) + Wheel-Guard Stone Bollards at pier bases
    for y in range(3, 12):
        for x in range(29, 35):
            if y == 3:
                cv_arch.px(x, y, gy[25] if x < 33 else gy[19])
            elif x == 29:
                cv_arch.px(x, y, gy[24])
            elif x == 34:
                cv_arch.px(x, y, gy[11])
            elif y == 11:
                cv_arch.px(x, y, gy[16])
            elif 31 <= x <= 32 and 6 <= y <= 8:
                cv_arch.px(x, y, gd[1] if x == 31 else gd[0])
            else:
                cv_arch.px(x, y, gy[22] if x < 32 else gy[18])

    # Carved chamfered stone wheel-guard bollards at tunnel entrance corners (`x=11..14` & `x=49..52, y=57..63`)
    for bx0, is_l in ((11, True), (49, False)):
        cv_arch.hline(bx0 + 1, bx0 + 2, 57, gy[22] if is_l else gy[17])
        cv_arch.rect(bx0, 58, bx0 + 3, 61, gy[17] if is_l else gy[13])
        cv_arch.vline(bx0, 58, 61, gy[22] if is_l else gy[9])
        cv_arch.vline(bx0 + 3, 58, 61, gy[8] if is_l else gy[5])
        cv_arch.rect(bx0, 62, bx0 + 3, 63, gy[2])

    save_part(cv_arch, "tg_arch_carriage_4x4", "arcade_bay", "4x4(64x64) 대형 석조 홍예 마차 아치 터널(3/4 원통 볼트 천장·40px 잔디 관통)")

    # -------------------------------------------------------------------------
    # 10. `tg_cavity_gate_arch_2x2` (2x2 = 32x32, role `door_cavity`):
    #     Warm Limestone Radial-Voussoir Postern Doorway Cavity (`x=7..24, y=4..29`
    #     exact match to `door_arch_iron_strip.png`, `interiorDark0Ratio <= 0.12`!)
    # -------------------------------------------------------------------------
    cv_dc = Canvas(2, 2, pal)
    # Sculpted warm limestone arch surround (`x=3..28, y=1..31`)
    cv_dc.rect(3, 5, 28, 31, pl[5])
    cv_dc.rect(5, 3, 26, 5, gy[19])
    cv_dc.rect(8, 1, 23, 3, gy[22])
    cv_dc.vline(3, 5, 28, gy[22]); cv_dc.vline(28, 5, 28, gy[9])
    # Keystone + radial voussoir mortar joints
    cv_dc.rect(14, 0, 17, 3, gy[24]); cv_dc.vline(17, 0, 3, gy[14])
    for jy in (9, 15, 21, 26):
        cv_dc.hline(3, 6, jy, gy[10]); cv_dc.hline(25, 28, jy, gy[8])
    cv_dc.px(10, 2, gy[10]); cv_dc.px(21, 2, gy[10])

    # 18px wide arched interior cavity (`x=7..24, y=4..28`) — warm deep shadow gradient (`dark0` < 0.12!)
    for y in range(4, 29):
        for x in range(7, 25):
            if y == 4 and not (10 <= x <= 21):
                continue
            if y == 5 and not (8 <= x <= 23):
                continue
            if y <= 7:
                col = tc[0] if y <= 5 else tc[1]
            elif x in (7, 24):
                col = tc[1]
            elif y <= 16:
                col = tc[2] if ((x + y) % 3 != 0) else tc[1]
            else:
                col = tc[3] if ((x + y) % 4 != 0) else tc[5]
            cv_dc.px(x, y, col)

    # Inner stone reveal rim (`x=6` & `x=25`) + stepped limestone threshold (`y=29..31`)
    cv_dc.vline(6, 6, 28, gy[13]); cv_dc.vline(25, 6, 28, gy[6])
    cv_dc.rect(2, 29, 29, 31, gy[16])
    cv_dc.hline(3, 28, 29, gy[24])
    cv_dc.hline(2, 29, 31, gy[3])
    add_overlay_drop_shadow(cv_dc, gy[5])
    save_part(cv_dc, "tg_cavity_gate_arch_2x2", "door_cavity", "석회암 홍예 보스턴 현관 개구부(18px 내경, 4프레임 철장 아치문 호환)")

    # -------------------------------------------------------------------------
    # 11. `tg_win_mullion_3x2_lit` (3x2 = 48x32, role `window`):
    #     Centered Coupled Stone-Mullioned Lit Casement for `5w` Gable Wings!
    #     Sits at `dx=1..3` -> dead-center at `x=23.5` of `48px` = `x=39.5` of `80px`!
    # -------------------------------------------------------------------------
    cv_w3 = Canvas(3, 2, pal)
    # Projecting carved limestone hood-mold lintel (`x=7..40, y=3..6`)
    cv_w3.hline(7, 40, 3, gy[25])
    cv_w3.hline(7, 40, 4, gy[20])
    cv_w3.hline(8, 39, 5, gy[13])
    cv_w3.px(7, 5, gy[18]); cv_w3.px(8, 6, gy[11])
    cv_w3.px(39, 6, gy[9]); cv_w3.px(40, 5, gy[9])
    # Stone surround (`x=9..38, y=6..23`) + central carved stone mullion (`x=23..24`)
    cv_w3.rect(9, 6, 38, 23, gy[19])
    cv_w3.vline(9, 6, 23, gy[24]); cv_w3.vline(38, 6, 23, gy[11])
    for jy in (11, 17):
        cv_w3.hline(9, 11, jy, pl[2]); cv_w3.hline(36, 38, jy, gy[10])

    # Twin warm-lit leaded casements (`x=12..22` and `x=25..35`, `y=8..22`)
    for lx0 in (12, 25):
        cv_w3.rect(lx0 - 1, 7, lx0 + 11, 22, tc[7])
        fill_warm_candle_glass(cv_w3, lx0, 8, lx0 + 10, 21)
        # Oak & lead crossbars
        cv_w3.vline(lx0 + 5, 7, 22, tc[8]); cv_w3.vline(lx0 + 4, 8, 21, tc[12])
        cv_w3.hline(lx0, lx0 + 10, 14, tc[8]); cv_w3.hline(lx0, lx0 + 10, 13, tc[12])
    # Central stone mullion column (`x=23..24`)
    cv_w3.vline(23, 6, 22, gy[22]); cv_w3.vline(24, 6, 22, gy[13])

    # Projecting corbelled limestone sill (`x=7..40, y=23..27`)
    cv_w3.hline(7, 40, 23, gy[25])
    cv_w3.hline(7, 40, 24, gy[18])
    cv_w3.hline(8, 39, 25, gy[10])
    for cx_b in (11, 23, 35):
        cv_w3.rect(cx_b, 26, cx_b + 1, 27, gy[13])
    add_overlay_drop_shadow(cv_w3, pl[3])
    save_part(cv_w3, "tg_win_mullion_3x2_lit", "window", "5칸 박공 중심 정렬용 3x2 석조 멀리언 쌍창(촛불 점등)")

    # 11b. `tg_win_guard_lancet_2x2` (2x2 = 32x32, role `window`):
    #      Warm-lit twin arched limestone guardhouse window for the 2F gatehouse bridge!
    cv_wg = Canvas(2, 2, pal)
    for y in range(4, 24):
        for x in range(5, 27):
            in_frame = False
            for lcx in (10.5, 20.5):
                if y >= 9:
                    if abs(x - lcx) <= 5.0:
                        in_frame = True
                else:
                    if math.hypot((x - lcx) / 5.2, (y - 9.0) / 5.0) <= 1.0:
                        in_frame = True
            if in_frame:
                cv_wg.px(x, y, gy[22] if x < 16 else gy[16])
    for lx0 in (7, 18):
        cv_wg.rect(lx0, 8, lx0 + 6, 22, tc[7])
        fill_warm_candle_glass(cv_wg, lx0 + 1, 9, lx0 + 5, 21)
        cv_wg.hline(lx0 + 2, lx0 + 4, 7, tc[19])
        cv_wg.hline(lx0 + 2, lx0 + 4, 8, gd[1])
        cv_wg.vline(lx0 + 3, 7, 21, tc[8])
        cv_wg.hline(lx0 + 1, lx0 + 5, 15, tc[8])
    cv_wg.vline(15, 7, 22, gy[22]); cv_wg.vline(16, 7, 22, gy[13])
    cv_wg.hline(4, 27, 22, gy[25])
    cv_wg.hline(4, 27, 23, gy[18])
    cv_wg.hline(5, 26, 24, gy[10])
    cv_wg.rect(7, 25, 8, 26, gy[12]); cv_wg.rect(23, 25, 24, 26, gy[12])
    add_overlay_drop_shadow(cv_wg, pl[3])
    save_part(cv_wg, "tg_win_guard_lancet_2x2", "window", "게이트하우스 중앙 2층 연결홀 쌍아치 경비창(촛불 점등, 2x2)")

    # -------------------------------------------------------------------------
    # 12..15. 2F Cream Lime-Plaster & Limestone Quoin Walls (`1x2` = `16x32`)
    # -------------------------------------------------------------------------
    def _finish_plaster2f_top_bot(cv: Canvas, xa: int, xb: int, shaded: bool = False) -> None:
        # Subtle under-cornice shadow at y=0..1 and base molding at y=30..31
        cv.hline(xa, xb, 0, gy[6] if shaded else pl[3])
        cv.hline(xa, xb, 1, pl[2] if shaded else pl[6])
        cv.hline(xa, xb, 30, pl[2] if shaded else pl[7])
        cv.hline(xa, xb, 31, gy[8] if shaded else pl[4])

    cv_pl = Canvas(1, 2, pal)
    paint_plaster_surface(cv_pl, 2, 0, 15, 31, seed=61)
    _finish_plaster2f_top_bot(cv_pl, 2, 15)
    paint_corner_quoins_2f(cv_pl, 2, 15, 0, 31, "left")
    save_part(cv_pl, "tg_wall_plaster2f_l", "wall_left", "2층 크림 회반죽·석회암 귀돌(Quoin) 좌측 외벽")

    cv_pma = Canvas(1, 2, pal)
    paint_plaster_surface(cv_pma, 0, 0, 15, 31, seed=62)
    _finish_plaster2f_top_bot(cv_pma, 0, 15)
    save_part(cv_pma, "tg_wall_plaster2f_mA", "wall_mid", "2층 크림 회반죽 중앙 외벽 A")

    cv_pmb = Canvas(1, 2, pal)
    paint_plaster_surface(cv_pmb, 0, 0, 15, 31, seed=63)
    _finish_plaster2f_top_bot(cv_pmb, 0, 15)
    # Subtle wrought-iron S-anchor wall tie (`x=7..8, y=12..18`) for authentic European masonry craft
    cv_pmb.vline(7, 13, 17, gy[5]); cv_pmb.px(8, 12, gy[7]); cv_pmb.px(6, 18, gy[7])
    cv_pmb.px(8, 15, pl[5])
    save_part(cv_pmb, "tg_wall_plaster2f_mB", "wall_mid", "2층 크림 회반죽·철제 앵커 타이 중앙 외벽 B")

    cv_pr = Canvas(1, 2, pal)
    paint_plaster_surface(cv_pr, 0, 0, 13, 31, seed=64)
    _finish_plaster2f_top_bot(cv_pr, 0, 13)
    paint_corner_quoins_2f(cv_pr, 0, 13, 0, 31, "right")
    save_part(cv_pr, "tg_wall_plaster2f_r", "wall_right", "2층 크림 회반죽·석회암 귀돌(Quoin) 우측 외벽")

    # -------------------------------------------------------------------------
    # 16..18. Dressed Stone Dentil-Corbel Stringcourse Bands (`1x1` = `16x16`)
    # -------------------------------------------------------------------------
    def _paint_stone_band(cv: Canvas, xa: int, xb: int, jxa: int, jxb: int, mode: str, shaded: bool = False) -> None:
        paint_plaster_surface(cv, xa, 0, xb, 3, seed=71, shade=(-1 if shaded else 0))
        if mode == "left":
            paint_corner_quoins_2f(cv, xa, xb, 0, 3, "left")
        elif mode == "right":
            paint_corner_quoins_2f(cv, xa, xb, 0, 3, "right")

        # Projecting dressed limestone cornice (`y=4..9`)
        cv.hline(jxa, jxb, 4, gy[15] if shaded else gy[25])
        cv.hline(jxa, jxb, 5, gy[12] if shaded else gy[22])
        for x in range(jxa, jxb + 1):
            dent = (x % 4) in (1, 2)
            if shaded:
                cv.px(x, 6, gy[9] if dent else gy[5])
                cv.px(x, 7, gy[8] if dent else gy[4])
            else:
                cv.px(x, 6, gy[19] if dent else gy[10])
                cv.px(x, 7, pl[6] if dent else gy[8])
        cv.hline(jxa, jxb, 8, gy[5] if shaded else pl[2])
        cv.hline(jxa, jxb, 9, gy[3] if shaded else gy[7])
        if mode == "left":
            cv.vline(jxa, 4, 9, gy[18])
        elif mode == "right":
            cv.vline(jxb, 4, 9, gy[6])

        # Lower ashlar frieze + overhang shadow (`y=10..15`)
        for x in range(xa, xb + 1):
            corb = (x % 8) in (2, 3)
            if shaded:
                cv.px(x, 10, gy[6] if corb else gy[3])
                cv.px(x, 11, gy[7] if corb else gy[4])
                cv.px(x, 12, gy[5])
                cv.px(x, 13, gy[8])
                cv.px(x, 14, gy[7])
                cv.px(x, 15, gy[4])
            else:
                cv.px(x, 10, gy[16] if corb else gy[7])
                cv.px(x, 11, gy[14] if corb else gy[9])
                cv.px(x, 12, pl[3] if corb else gy[11])
                cv.px(x, 13, pl[5])
                cv.px(x, 14, pl[3])
                cv.px(x, 15, gy[9])
        if mode == "left":
            cv.vline(xa, 10, 15, gy[15])
        elif mode == "right":
            cv.vline(xb, 10, 15, gy[6])

    cv_bl = Canvas(1, 1, pal)
    _paint_stone_band(cv_bl, 2, 15, 1, 15, "left")
    save_part(cv_bl, "tg_band_stone_l", "band_left", "석회암 치형(Dentil) 층간 코니스 좌측")

    cv_bm = Canvas(1, 1, pal)
    _paint_stone_band(cv_bm, 0, 15, 0, 15, "mid")
    save_part(cv_bm, "tg_band_stone_m", "band_mid", "석회암 치형(Dentil) 층간 코니스 중앙")

    cv_br_b = Canvas(1, 1, pal)
    _paint_stone_band(cv_br_b, 0, 13, 0, 14, "right")
    save_part(cv_br_b, "tg_band_stone_r", "band_right", "석회암 치형(Dentil) 층간 코니스 우측")

    # Shaded Junction Backing Tiles (eliminates 2px bright seam at `x=14..15` / `x=0..1` of inner wing quoins!)
    cv_pshd = Canvas(1, 2, pal)
    paint_plaster_surface(cv_pshd, 0, 0, 15, 31, seed=62, shade=-1)
    _finish_plaster2f_top_bot(cv_pshd, 0, 15, shaded=True)
    save_part(cv_pshd, "tg_wall_plaster2f_shaded_m", "wall_mid", "후퇴 내각 접합부 음영 2층 회반죽 배경벽(1x2)")

    cv_bshd = Canvas(1, 1, pal)
    _paint_stone_band(cv_bshd, 0, 15, 0, 15, "mid", shaded=True)
    save_part(cv_bshd, "tg_band_stone_shaded_m", "band_mid", "후퇴 내각 접합부 음영 석회암 층간 코니스(1x1)")

    cv_sshd = Canvas(1, 2, pal)
    paint_stone_courses_1f(cv_sshd, 0, 0, 15, 31, seed=12, shade=-1, with_plinth=True, top_shadow=True)
    save_part(cv_sshd, "tg_wall_stone1f_shaded_m", "wall_mid", "후퇴 내각 접합부 음영 1층 석축 배경벽(1x2)")

    # -------------------------------------------------------------------------
    # Genuine 3/4 Courtyard & Bridge Depth Shadow Overlays (`ao_shadow`)
    # Ramp-preserving material shadows (keeps shingles, bands & mortar intact!)
    # -------------------------------------------------------------------------

    # `tg_courtyard_roof_shadow_l_2x3` (2x3 = 32x48):
    # Diagonal 3/4 terracotta-ramp shadow cast onto recessed H-plan roof (`x=4..5, y=3..5`)!
    cv_rs = Canvas(2, 3, pal)
    paint_scalloped_terracotta(cv_rs, 0, 9, 31, 43, seed=102, shade_bias=-1)
    paint_roof_ridge_and_eaves(cv_rs, 0, 31, ridge_y=6, eave_y=44, shaded=True)
    for y in range(48):
        if y < 6:
            cv_rs.hline(0, 31, y, None)
            continue
        sh_w = int(round(22 - (y - 6) * (15.0 / 41.0)))
        for x in range(sh_w, 32):
            cv_rs.px(x, y, None)
    save_part(cv_rs, "tg_courtyard_roof_shadow_l_2x3", "ao_shadow", "H자 후퇴 중앙 지붕 좌측 3/4 대각선 기와 그림자 오버레이(2x3)")

    # `tg_courtyard_wall_shadow_l_1x3` (1x3 = 16x48):
    # Material-preserving 5px 3/4 vertical shadow for `1h stone band + 2h 1F stone wall` (H-plan)
    cv_ws_h = Canvas(1, 3, pal)
    _paint_stone_band(cv_ws_h, 0, 6, 0, 6, "mid", shaded=True)
    sub_stone = Canvas(1, 2, pal)
    paint_stone_courses_1f(sub_stone, 0, 0, 6, 31, seed=12, shade=-1, with_plinth=True, top_shadow=True)
    cv_ws_h.buf[16:48, 0:7] = sub_stone.buf[:, 0:7]
    for y in range(48):
        sh_x = 5 if (y % 2 == 0) else 6
        cv_ws_h.hline(sh_x, 15, y, None)
    save_part(cv_ws_h, "tg_courtyard_wall_shadow_l_1x3", "ao_shadow", "H자 중정 좌측 벽면·코니스 3/4 수직 투영 그림자(1x3)")

    # `tg_bridge_shadow_l_1x3` (1x3 = 16x48): 4px left bridge shadow (`2F plaster + band`)
    cv_bs = Canvas(1, 3, pal)
    paint_plaster_surface(cv_bs, 0, 0, 5, 31, seed=62, shade=-1)
    _finish_plaster2f_top_bot(cv_bs, 0, 5, shaded=True)
    sub_band = Canvas(1, 1, pal)
    _paint_stone_band(sub_band, 0, 5, 0, 5, "mid", shaded=True)
    cv_bs.buf[32:48, 0:6] = sub_band.buf[:, 0:6]
    for y in range(48):
        sh_x = 3 if (y % 2 == 0) else 4
        cv_bs.hline(sh_x, 15, y, None)
    save_part(cv_bs, "tg_bridge_shadow_l_1x3", "ao_shadow", "게이트하우스 2층 연결홀 좌측 3/4 수직 투영 그림자(1x3)")

    # `tg_u_courtyard_shadow_l_1x5` & `tg_u_flank_shadow_l_1x5` (1x5 = 16x80):
    # Full 5-tile height (`2F timber y=0..31 + oak band y=32..47 + 1F stone y=48..79`)
    def _make_u_shadow_1x5(wide_bottom: bool) -> Canvas:
        cv_u = Canvas(1, 5, pal)
        paint_plaster_surface(cv_u, 0, 3, 6, 28, seed=32, shade=-1, top_shadow=True)
        cv_u.hline(0, 6, 0, tc[3]); cv_u.hline(0, 6, 1, tc[7]); cv_u.hline(0, 6, 2, tc[4])
        cv_u.hline(0, 6, 23, tc[8]); cv_u.hline(0, 6, 24, tc[4]); cv_u.hline(0, 6, 25, pl[2])
        cv_u.hline(0, 6, 29, tc[8]); cv_u.hline(0, 6, 30, tc[6]); cv_u.hline(0, 6, 31, tc[3])
        cv_u.vline(0, 0, 31, tc[3])
        paint_plaster_surface(cv_u, 0, 32, 6, 36, seed=62, shade=-1)
        cv_u.hline(0, 6, 37, tc[12]); cv_u.hline(0, 6, 38, tc[8]); cv_u.hline(0, 6, 39, tc[7])
        cv_u.hline(0, 6, 40, tc[5]); cv_u.hline(0, 6, 41, tc[4]); cv_u.hline(0, 6, 42, tc[2])
        cv_u.hline(0, 6, 43, gy[4]); cv_u.hline(0, 6, 44, gy[6]); cv_u.hline(0, 6, 45, gy[7])
        cv_u.hline(0, 6, 46, gy[6]); cv_u.hline(0, 6, 47, gy[4])
        sub_s = Canvas(1, 2, pal)
        paint_stone_courses_1f(sub_s, 0, 0, 6, 31, seed=12, shade=-1, with_plinth=True, top_shadow=True)
        cv_u.buf[48:80, 0:7] = sub_s.buf[:, 0:7]
        for y in range(80):
            if not wide_bottom and y >= 48:
                lim = 2  # leaves x>=2 (`cavity_double_2x2`) completely intact!
            else:
                lim = 5 if (y % 2 == 0) else 6
            cv_u.hline(lim, 15, y, None)
            if wide_bottom and y >= 48:
                # Keep 2px right sky inset (`x=14..15` already cleared)
                pass
        return cv_u

    save_part(_make_u_shadow_1x5(wide_bottom=False), "tg_u_courtyard_shadow_l_1x5", "ao_shadow", "U자 돌출 쌍박공 중앙 중정 좌측 3/4 수직 그림자(1x5)")
    save_part(_make_u_shadow_1x5(wide_bottom=True), "tg_u_flank_shadow_l_1x5", "ao_shadow", "U자 돌출 쌍박공 우측 본관 외벽 5px 3/4 수직 그림자(1x5)")

    return catalog


def register_custom_parts(compiler: LayeredBuildingCompiler, catalog: list[dict[str, Any]]) -> None:
    for entry in catalog:
        pid = str(entry["id"])
        fp = PARTS_OUT_DIR / str(entry["file"])
        compiler._register_part(pid, entry, fp)


# =============================================================================
# 3 DISTINCT 2-LAYER SHOWCASE RECIPES (Image 6 #12, #5, #15)
# =============================================================================


def build_3_recipes() -> list[tuple[str, BuildingRecipe]]:
    out: list[tuple[str, BuildingRecipe]] = []

    # -------------------------------------------------------------------------
    # HOUSE 01: `house_01_arch_gatehouse.png` (14w x 11h) — Image 6 Row 2 #12!
    # Monumental Twin `5w` Front-Facing Gables (`x=0..4` & `x=9..13`) bridged by
    # a flat-terraced 2F guard hall + `64x64` Open Stone Carriageway Arch (`x=5..8`)
    # + symmetric flanking arched postern doors + wrought-iron lanterns!
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = [
        # 1) Recessed Central Connecting Guard Hall & Carriageway Arch (`x=4..9` backing, visible `x=5..8`)
        {"part": "tg_bridge_roof_terrace_6x3", "x": 4, "y": 1},
        # Shaded junction backing at `x=4` & `x=9` -> 0px bright seam + crisp inner-corner AO!
        {"part": "tg_wall_plaster2f_shaded_m", "x": 4, "y": 4},
        {"part": "tg_wall_plaster2f_mA", "x": 5, "y": 4},
        {"part": "tg_wall_plaster2f_mA", "x": 6, "y": 4},
        {"part": "tg_wall_plaster2f_mA", "x": 7, "y": 4},
        {"part": "tg_wall_plaster2f_mA", "x": 8, "y": 4},
        {"part": "tg_wall_plaster2f_shaded_m", "x": 9, "y": 4},
        {"part": "tg_win_guard_lancet_2x2", "x": 6, "y": 4},
        {"part": "tg_band_stone_shaded_m", "x": 4, "y": 6},
        {"part": "tg_band_stone_m", "x": 5, "y": 6},
        {"part": "tg_band_stone_m", "x": 6, "y": 6},
        {"part": "tg_band_stone_m", "x": 7, "y": 6},
        {"part": "tg_band_stone_m", "x": 8, "y": 6},
        {"part": "tg_band_stone_shaded_m", "x": 9, "y": 6},
        {"part": "tg_bridge_shadow_l_1x3", "x": 5, "y": 4},
        # Shaded stone backing behind inner wing quoins (`x=4` & `x=9`, `y=7..10`) -> 0px seam!
        {"part": "tg_wall_stone1f_shaded_m", "x": 4, "y": 7},
        {"part": "tg_wall_stone1f_shaded_m", "x": 4, "y": 9},
        {"part": "tg_wall_stone1f_shaded_m", "x": 9, "y": 7},
        {"part": "tg_wall_stone1f_shaded_m", "x": 9, "y": 9},
        # Open 64x64 Central Stone Carriageway Arch Tunnel (`x=5..8, y=7..10`)!
        {"part": "tg_arch_carriage_4x4", "x": 5, "y": 7},

        # 2) West `5w` Monumental Front-Facing Gable Wing (`x=0..4, y=0..10`, ground=row 10)
        {"part": "tg_gable5_north_cap_5x2", "x": 0, "y": 0},
        {"part": "tg_gable5_slope_5x1", "x": 0, "y": 2},
        {"part": "tg_gable5_front_ashlar_5x3", "x": 0, "y": 3},
        {"part": "tg_wall_plaster2f_l", "x": 0, "y": 6},
        {"part": "tg_wall_plaster2f_mA", "x": 1, "y": 6},
        {"part": "tg_wall_plaster2f_mA", "x": 2, "y": 6},
        {"part": "tg_wall_plaster2f_mA", "x": 3, "y": 6},
        {"part": "tg_wall_plaster2f_r", "x": 4, "y": 6},
        {"part": "tg_win_mullion_3x2_lit", "x": 1, "y": 6},
        {"macro": "band_span", "x": 0, "y": 8, "w": 5, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
        {"part": "tc_wall_stone1f_l", "x": 0, "y": 9},
        {"part": "tc_wall_stone1f_mA", "x": 1, "y": 9},
        {"part": "tc_wall_stone1f_mB", "x": 2, "y": 9},
        {"part": "tc_wall_stone1f_mA", "x": 3, "y": 9},
        {"part": "tc_wall_stone1f_r", "x": 4, "y": 9},
        {"part": "tg_cavity_gate_arch_2x2", "x": 1, "y": 9},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 9},
        {"part": "addon_lantern_lit", "x": 4, "y": 9},

        # 3) East `5w` Monumental Front-Facing Gable Wing (`x=9..13, y=0..10`, mirror-symmetric!)
        {"part": "tg_gable5_north_cap_5x2", "x": 9, "y": 0},
        {"part": "tg_gable5_slope_5x1", "x": 9, "y": 2},
        {"part": "tg_gable5_front_ashlar_5x3", "x": 9, "y": 3},
        {"part": "tg_wall_plaster2f_l", "x": 9, "y": 6},
        {"part": "tg_wall_plaster2f_mA", "x": 10, "y": 6},
        {"part": "tg_wall_plaster2f_mA", "x": 11, "y": 6},
        {"part": "tg_wall_plaster2f_mA", "x": 12, "y": 6},
        {"part": "tg_wall_plaster2f_r", "x": 13, "y": 6},
        {"part": "tg_win_mullion_3x2_lit", "x": 10, "y": 6},
        {"macro": "band_span", "x": 9, "y": 8, "w": 5, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
        {"part": "tc_wall_stone1f_l", "x": 9, "y": 9},
        {"part": "tc_wall_stone1f_mA", "x": 10, "y": 9},
        {"part": "tc_wall_stone1f_mB", "x": 11, "y": 9},
        {"part": "tc_wall_stone1f_mA", "x": 12, "y": 9},
        {"part": "tc_wall_stone1f_r", "x": 13, "y": 9},
        {"part": "addon_lantern_lit", "x": 9, "y": 9},
        {"part": "sl_win_balustrade_1w", "x": 10, "y": 9},
        {"part": "tg_cavity_gate_arch_2x2", "x": 11, "y": 9},
    ]
    r1 = BuildingRecipe(
        id="tg-house-01-arch-gatehouse",
        name="쌍둥이 5칸 앞박공 · 중앙 마차 아치 게이트하우스 (14×11)",
        style=SLUG,
        archetype="twin_gable_arch_gatehouse",
        mood="gatehouse_lit",
        width=14,
        height=11,
        stamps=tuple(st1),
        door_events=(
            DoorEventSpec(
                x=1, y=9, w=2, h=2,
                cavity_part="tg_cavity_gate_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
            DoorEventSpec(
                x=11, y=9, w=2, h=2,
                cavity_part="tg_cavity_gate_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 1, "dy": 10, "w": 2, "h": 1},
        tags=(SLUG, "layered-2l", "arch_gatehouse", "twin_gable_5w"),
        params={"w": 14, "h": 11, "wing_w": 5, "arch_w": 4},
    )
    out.append(("house_01_arch_gatehouse.png", r1))

    # -------------------------------------------------------------------------
    # HOUSE 02: `house_02_h_twin_gable.png` (12w x 10h) — Image 6 Row 1 #5!
    # True H-Plan Compound: Twin standalone `4w` vertical N-S gable wings
    # (`x=0..3` & `x=8..11`, `y=0..9`) projecting BOTH north and south past a
    # recessed central terracotta connecting wing (`x=4..7`, `y=3..8`)!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        # 1) Recessed Central Connecting Wing (`x=3..8` backing, visible `x=4..7, y=3..8`, ground=row 8!)
        {"part": "tc_roof_hip_mA", "x": 3, "y": 3},
        {"part": "tc_roof_hip_mB", "x": 4, "y": 3},
        {"part": "tc_roof_hip_mA", "x": 5, "y": 3},
        {"part": "tc_roof_hip_mA", "x": 6, "y": 3},
        {"part": "tc_roof_hip_mB", "x": 7, "y": 3},
        {"part": "tc_roof_hip_mA", "x": 8, "y": 3},
        {"part": "tg_courtyard_roof_shadow_l_2x3", "x": 3, "y": 3},
        {"part": "tg_courtyard_roof_shadow_l_2x3", "x": 4, "y": 3},
        {"part": "tg_band_stone_shaded_m", "x": 3, "y": 6},
        {"part": "tg_band_stone_m", "x": 4, "y": 6},
        {"part": "tg_band_stone_m", "x": 5, "y": 6},
        {"part": "tg_band_stone_m", "x": 6, "y": 6},
        {"part": "tg_band_stone_m", "x": 7, "y": 6},
        {"part": "tg_band_stone_shaded_m", "x": 8, "y": 6},
        {"part": "tg_wall_stone1f_shaded_m", "x": 3, "y": 7},
        {"part": "tc_wall_stone1f_mB", "x": 4, "y": 7},
        {"part": "tc_wall_stone1f_mA", "x": 5, "y": 7},
        {"part": "tc_wall_stone1f_mA", "x": 6, "y": 7},
        {"part": "tc_wall_stone1f_mB", "x": 7, "y": 7},
        {"part": "tg_wall_stone1f_shaded_m", "x": 8, "y": 7},
        {"part": "tg_courtyard_wall_shadow_l_1x3", "x": 4, "y": 6},
        {"part": "tg_cavity_gate_arch_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},

        # 2) West `4w` Vertical N-S Gable Wing (`x=0..3, y=0..9`, ground=row 9!)
        {"part": "tg_gable4_north_cap_4x2", "x": 0, "y": 0},
        {"part": "tc_gable_slope_4w", "x": 0, "y": 2},
        {"part": "tg_gable4_front_plaster_4x2", "x": 0, "y": 3},
        {"part": "tg_wall_plaster2f_l", "x": 0, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 1, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 2, "y": 5},
        {"part": "tg_wall_plaster2f_r", "x": 3, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
        {"part": "tc_wall_stone1f_l", "x": 0, "y": 8},
        {"part": "tc_wall_stone1f_mA", "x": 1, "y": 8},
        {"part": "tc_wall_stone1f_mB", "x": 2, "y": 8},
        {"part": "tc_wall_stone1f_r", "x": 3, "y": 8},
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 8},

        # 3) East `4w` Vertical N-S Gable Wing (`x=8..11, y=0..9`, ground=row 9!)
        {"part": "tg_gable4_north_cap_4x2", "x": 8, "y": 0},
        {"part": "tc_gable_slope_4w", "x": 8, "y": 2},
        {"part": "tg_gable4_front_plaster_4x2", "x": 8, "y": 3},
        {"part": "tg_wall_plaster2f_l", "x": 8, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 9, "y": 5},
        {"part": "tg_wall_plaster2f_mA", "x": 10, "y": 5},
        {"part": "tg_wall_plaster2f_r", "x": 11, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 5},
        {"macro": "band_span", "x": 8, "y": 7, "w": 4, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
        {"part": "tc_wall_stone1f_l", "x": 8, "y": 8},
        {"part": "tc_wall_stone1f_mB", "x": 9, "y": 8},
        {"part": "tc_wall_stone1f_mA", "x": 10, "y": 8},
        {"part": "tc_wall_stone1f_r", "x": 11, "y": 8},
        {"part": "tc_win_flowerbox_lit_2w", "x": 9, "y": 8},
    ]
    r2 = BuildingRecipe(
        id="tg-house-02-h-twin-gable",
        name="H자 평면 쌍둥이 수직박공 · 후퇴 중앙익 저택 (12×10)",
        style=SLUG,
        archetype="h_plan_twin_gable",
        mood="noble_courtyard_lit",
        width=12,
        height=10,
        stamps=tuple(st2),
        door_events=(
            DoorEventSpec(
                x=5, y=7, w=2, h=2,
                cavity_part="tg_cavity_gate_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 5, "dy": 8, "w": 2, "h": 1},
        tags=(SLUG, "layered-2l", "h_plan", "twin_gable_4w"),
        params={"w": 12, "h": 10, "wing_w": 4, "courtyard_w": 4},
    )
    out.append(("house_02_h_twin_gable.png", r2))

    # -------------------------------------------------------------------------
    # HOUSE 03: `house_03_u_projecting_gables.png` (12w x 10h) — Image 6 Row 3 #15!
    # Continuous `12w` E-W Main Hall (`x=0..11, y=0..7`, straight gable-verge roof)
    # with Twin Forward-Projecting `4w` Cross-Gable Wings (`x=1..4` & `x=7..10`,
    # stepping +2 tiles south to `y=9`) framing a deeply shadowed U-courtyard!
    # -------------------------------------------------------------------------
    st3: list[dict[str, Any]] = [
        # 1) Continuous `12w` E-W Main Hall (`x=0..11, y=0..7`, ground=row 7!)
        {"part": "tg_roof_verge_l_1x3", "x": 0, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 1, "y": 0},
        {"part": "tc_roof_hip_mB", "x": 2, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 3, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 4, "y": 0},
        {"part": "tc_roof_hip_mB", "x": 5, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 6, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 7, "y": 0},
        {"part": "tc_roof_hip_mB", "x": 8, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 9, "y": 0},
        {"part": "tc_roof_hip_mA", "x": 10, "y": 0},
        {"part": "tg_roof_verge_r_1x3", "x": 11, "y": 0},
        {"part": "tc_wall_timber2f_l", "x": 0, "y": 3},
        {"part": "tc_wall_timber2f_mB", "x": 1, "y": 3},
        {"part": "tc_wall_timber2f_mA", "x": 2, "y": 3},
        {"part": "tc_wall_timber2f_mB", "x": 3, "y": 3},
        {"part": "tg_wall_plaster2f_shaded_m", "x": 4, "y": 3},
        {"part": "tc_wall_timber2f_mB", "x": 5, "y": 3},
        {"part": "tc_wall_timber2f_mA", "x": 6, "y": 3},
        {"part": "tg_wall_plaster2f_shaded_m", "x": 7, "y": 3},
        {"part": "tc_wall_timber2f_mB", "x": 8, "y": 3},
        {"part": "tc_wall_timber2f_mA", "x": 9, "y": 3},
        {"part": "tg_wall_plaster2f_shaded_m", "x": 10, "y": 3},
        {"part": "tc_wall_timber2f_r", "x": 11, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 12, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {"part": "tc_wall_stone1f_l", "x": 0, "y": 6},
        {"part": "tc_wall_stone1f_mA", "x": 1, "y": 6},
        {"part": "tc_wall_stone1f_mB", "x": 2, "y": 6},
        {"part": "tc_wall_stone1f_mA", "x": 3, "y": 6},
        {"part": "tg_wall_stone1f_shaded_m", "x": 4, "y": 6},
        {"part": "tc_wall_stone1f_mB", "x": 5, "y": 6},
        {"part": "tc_wall_stone1f_mA", "x": 6, "y": 6},
        {"part": "tg_wall_stone1f_shaded_m", "x": 7, "y": 6},
        {"part": "tc_wall_stone1f_mB", "x": 8, "y": 6},
        {"part": "tc_wall_stone1f_mA", "x": 9, "y": 6},
        {"part": "tg_wall_stone1f_shaded_m", "x": 10, "y": 6},
        {"part": "tc_wall_stone1f_r", "x": 11, "y": 6},
        # Genuine 3/4 cast shadows on recessed U-courtyard wall (`x=5`) & right outer flank (`x=11`) BEFORE openings!
        {"part": "tg_u_flank_shadow_l_1x5", "x": 5, "y": 3},
        {"part": "tg_u_flank_shadow_l_1x5", "x": 11, "y": 3},
        {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 3},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},

        # 2) Forward-Projecting (+2 tiles south!) West `4w` Cross-Gable Wing (`x=1..4, y=1..9`, ground=row 9!)
        {"part": "tc_gable_valley_4w", "x": 1, "y": 1},
        {"part": "tc_gable_front_4w", "x": 1, "y": 3},
        {"part": "tc_wall_timber2f_l", "x": 1, "y": 5},
        {"part": "tc_wall_timber2f_mA", "x": 2, "y": 5},
        {"part": "tc_wall_timber2f_mB", "x": 3, "y": 5},
        {"part": "tc_wall_timber2f_r", "x": 4, "y": 5},
        {"part": "tc_win_twin_post_lit_2w", "x": 2, "y": 5},
        {"macro": "band_span", "x": 1, "y": 7, "w": 4, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {"part": "tc_wall_stone1f_l", "x": 1, "y": 8},
        {"part": "tc_wall_stone1f_mA", "x": 2, "y": 8},
        {"part": "tc_wall_stone1f_mB", "x": 3, "y": 8},
        {"part": "tc_wall_stone1f_r", "x": 4, "y": 8},
        {"part": "tc_win_leaded_tavern_2w", "x": 2, "y": 8},

        # 3) Forward-Projecting (+2 tiles south!) East `4w` Cross-Gable Wing (`x=7..10, y=1..9`, ground=row 9!)
        {"part": "tc_gable_valley_4w", "x": 7, "y": 1},
        {"part": "tc_gable_front_4w", "x": 7, "y": 3},
        {"part": "tc_wall_timber2f_l", "x": 7, "y": 5},
        {"part": "tc_wall_timber2f_mB", "x": 8, "y": 5},
        {"part": "tc_wall_timber2f_mA", "x": 9, "y": 5},
        {"part": "tc_wall_timber2f_r", "x": 10, "y": 5},
        {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 5},
        {"macro": "band_span", "x": 7, "y": 7, "w": 4, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {"part": "tc_wall_stone1f_l", "x": 7, "y": 8},
        {"part": "tc_wall_stone1f_mB", "x": 8, "y": 8},
        {"part": "tc_wall_stone1f_mA", "x": 9, "y": 8},
        {"part": "tc_wall_stone1f_r", "x": 10, "y": 8},
        {"part": "tc_win_leaded_tavern_2w", "x": 8, "y": 8},
    ]
    r3 = BuildingRecipe(
        id="tg-house-03-u-projecting-gables",
        name="12칸 본관 · 전면 U중정 돌출 쌍박공 길드저택 (12×10)",
        style=SLUG,
        archetype="u_projecting_twin_gables",
        mood="guild_courtyard_warm",
        width=12,
        height=10,
        stamps=tuple(st3),
        door_events=(
            DoorEventSpec(
                x=5, y=6, w=2, h=2,
                cavity_part="cavity_double_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
            ),
        ),
        door={"dx": 5, "dy": 7, "w": 2, "h": 1},
        tags=(SLUG, "layered-2l", "u_courtyard", "projecting_twin_gables"),
        params={"w": 12, "h": 10, "wing_w": 4, "project_south": 2},
    )
    out.append(("house_03_u_projecting_gables.png", r3))

    return out


# =============================================================================
# VERIFICATION, GRASS + 24x32 HERO RENDERS, ANIMATED GIF & 2X QA SHOWCASE
# =============================================================================


def verify_assembled_palette(im: Image.Image, label: str, pal: LoadedPalette) -> int:
    arr = np.asarray(im.convert("RGBA"))
    alpha = arr[:, :, 3]
    av = int(((alpha != 0) & (alpha != 255)).sum())
    if av > 0:
        raise AssertionError(f"{label}: alpha violations={av}")
    mask = alpha == 255
    rgb = arr[:, :, :3][mask]
    pb = int(((rgb[:, 0] == 0) & (rgb[:, 1] == 0) & (rgb[:, 2] == 0)).sum())
    if pb > 0:
        raise AssertionError(f"{label}: pure #000000 pixels={pb}")
    pv = 0
    for col in set(map(tuple, rgb.tolist())):
        if col not in pal.allowed_rgb:
            pv += 1
    if pv > 0:
        raise AssertionError(f"{label}: palette violations={pv}")
    return 0


def render_house_on_grass(
    building_im: Image.Image,
    door_events: tuple[DoorEventSpec, ...],
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 2,
    door_overlays: list[Image.Image] | None = None,
) -> Image.Image:
    bw_t = building_im.width // TILE_SIZE
    bh_t = building_im.height // TILE_SIZE
    sw_t = bw_t + pad_x * 2
    sh_t = bh_t + pad_top + pad_bot

    scene = Image.new("RGBA", (sw_t * TILE_SIZE, sh_t * TILE_SIZE), (0, 0, 0, 255))
    for gy in range(sh_t):
        for gx in range(sw_t):
            scene.paste(grass_tile, (gx * TILE_SIZE, gy * TILE_SIZE))

    bx_px = pad_x * TILE_SIZE
    by_px = pad_top * TILE_SIZE
    scene.alpha_composite(building_im, (bx_px, by_px))

    if door_overlays is not None:
        for dev, d_im in zip(door_events, door_overlays):
            scene.alpha_composite(
                d_im,
                (bx_px + dev.x * TILE_SIZE, by_px + dev.y * TILE_SIZE),
            )

    # Place 24x32 hero right in front of primary doorway threshold
    dev0 = door_events[0]
    door_px_x = bx_px + dev0.x * TILE_SIZE
    door_px_bot = by_px + (dev0.y + dev0.h) * TILE_SIZE
    hero_x = door_px_x + (dev0.w * TILE_SIZE - hero_im.width) // 2
    hero_y = door_px_bot + 1
    scene.alpha_composite(hero_im, (hero_x, hero_y))
    return scene


def build_anim_gif(
    comp: CompiledLayeredBuilding,
    compiler: LayeredBuildingCompiler,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    """2x nearest-neighbor animated GIF of `house_01_arch_gatehouse` flanking doors + 24x32 hero."""
    door_events = comp.recipe.door_events
    strips_frames: list[list[Image.Image]] = []
    for dev in door_events:
        strip = compiler.load_door_strip(dev.door_strip)
        fw = dev.w * TILE_SIZE
        fh = dev.h * TILE_SIZE
        strips_frames.append([strip.crop((i * fw, 0, (i + 1) * fw, fh)) for i in range(dev.frames)])

    seq = [0, 1, 2, 3, 2, 1]
    durations = [560, 130, 130, 650, 130, 130]
    frames_2x: list[Image.Image] = []

    for fi in seq:
        overlays = [sf[fi] for sf in strips_frames]
        sc = render_house_on_grass(
            comp.cavity_image,
            door_events,
            grass_tile,
            hero_im,
            door_overlays=overlays,
        )
        sc_2x = sc.resize((sc.width * 2, sc.height * 2), Image.Resampling.NEAREST).convert("RGB")
        p_im = sc_2x.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        frames_2x.append(p_im)

    frames_2x[0].save(
        out_path,
        save_all=True,
        append_images=frames_2x[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_font(size: int = 13) -> ImageFont.ImageFont:
    for candidate in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def build_qa_showcase(
    house_scenes: list[tuple[str, str, Image.Image]],
    catalog: list[dict[str, Any]],
    unique_tiles: int,
    out_path: Path,
) -> None:
    """2x zoomed showcase of all 3 houses + custom arch/gable/shadow modular parts."""
    zoom = 2
    bg_col = (22, 26, 34, 255)
    card_col = (34, 40, 52, 255)
    chk_a = (48, 54, 68, 255)
    chk_b = (60, 67, 84, 255)

    font_h = _load_font(16)
    font_m = _load_font(13)
    font_s = _load_font(11)

    scaled_houses = [
        (fname, name, sc.resize((sc.width * zoom, sc.height * zoom), Image.Resampling.NEAREST))
        for fname, name, sc in house_scenes
    ]

    # Top row: 3 houses side-by-side at 2x zoom!
    h_cards_w = [im.width + 28 for _, _, im in scaled_houses]
    top_row_w = sum(h_cards_w) + 16 * 2 + 48
    max_house_h = max(im.height for _, _, im in scaled_houses) + 52

    sheet_w = max(1620, top_row_w)
    # Pre-layout parts rows to compute exact sheet height
    part_cards: list[tuple[str, Image.Image]] = []
    for entry in catalog:
        pid = str(entry["id"])
        pim = Image.open(PARTS_OUT_DIR / str(entry["file"])).convert("RGBA")
        z_pim = pim.resize((pim.width * zoom, pim.height * zoom), Image.Resampling.NEAREST)
        part_cards.append((pid.replace("tg_", ""), z_pim))

    rows_parts: list[tuple[int, list[tuple[str, Image.Image, int, int]]]] = []
    cur_row: list[tuple[str, Image.Image, int, int]] = []
    cur_x = 24
    cur_max_h = 0
    for lbl, zim in part_cards:
        cw = max(zim.width + 20, len(lbl) * 7 + 16)
        ch = zim.height + 34
        if cur_row and cur_x + cw > sheet_w - 24:
            rows_parts.append((cur_max_h, cur_row))
            cur_row = []
            cur_x = 24
            cur_max_h = 0
        cur_row.append((lbl, zim, cw, ch))
        cur_x += cw + 12
        cur_max_h = max(cur_max_h, ch)
    if cur_row:
        rows_parts.append((cur_max_h, cur_row))

    parts_total_h = sum(rh + 14 for rh, _ in rows_parts) + 46
    sheet_h = 56 + max_house_h + 24 + parts_total_h + 20

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (24, 16),
        f"ARCHETYPE PACK 04: {SLUG} ({TITLE}) — 2x Showcase (parts={len(catalog)}, unique2LayerTiles={unique_tiles}, pv=0, av=0, #000=0)",
        fill=(244, 221, 204, 255),
        font=font_h,
    )

    # Render 3 House Cards
    hx = 24
    hy = 52
    for (fname, name, zim), cw in zip(scaled_houses, h_cards_w):
        draw.rounded_rectangle(
            (hx, hy, hx + cw, hy + max_house_h),
            radius=8,
            fill=card_col,
            outline=(90, 102, 126, 255),
        )
        ix = hx + (cw - zim.width) // 2
        iy = hy + (max_house_h - 36 - zim.height) // 2 + 6
        sheet.alpha_composite(zim, (ix, iy))
        draw.text((hx + 10, hy + max_house_h - 34), fname, fill=(240, 223, 151, 255), font=font_m)
        draw.text((hx + 10, hy + max_house_h - 18), name, fill=(210, 216, 224, 255), font=font_s)
        hx += cw + 16

    # Render Custom Parts Section
    py = hy + max_house_h + 20
    draw.text(
        (24, py),
        f"Custom Modular Parts ({len(catalog)} parts @ 2x Nearest-Neighbor — 5w/4w Twin Gables, 64x64 Carriageway Arch, Terrace Roof & 3/4 Shadows)",
        fill=(240, 223, 151, 255),
        font=font_m,
    )
    py += 26

    for rh, ritems in rows_parts:
        px_cur = 24
        for lbl, zim, cw, ch in ritems:
            draw.rounded_rectangle(
                (px_cur, py, px_cur + cw, py + rh),
                radius=6,
                fill=card_col,
                outline=(76, 86, 108, 255),
            )
            ix = px_cur + (cw - zim.width) // 2
            iy = py + 8
            for cy in range(0, zim.height, 8):
                for cx in range(0, zim.width, 8):
                    cc = chk_a if ((cx // 8 + cy // 8) % 2 == 0) else chk_b
                    draw.rectangle(
                        (ix + cx, iy + cy, min(ix + zim.width, ix + cx + 8), min(iy + zim.height, iy + cy + 8)),
                        fill=cc,
                    )
            sheet.alpha_composite(zim, (ix, iy))
            draw.text((px_cur + 6, py + rh - 20), lbl, fill=(222, 224, 221, 255), font=font_s)
            px_cur += cw + 12
        py += rh + 14

    sheet.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    catalog = author_parts(pal)

    compiler = LayeredBuildingCompiler(KIT_PATH)
    register_custom_parts(compiler, catalog)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_3_recipes()

    houses_manifest: list[dict[str, Any]] = []
    house_scenes: list[tuple[str, str, Image.Image]] = []
    compiled_by_file: dict[str, CompiledLayeredBuilding] = {}
    pv_errors = 0
    overlap_errors = 0

    for fname, recipe in recipes:
        ov_errs = compiler.verify_no_opening_overlap(recipe)
        overlap_errors += len(ov_errs)
        if ov_errs:
            raise AssertionError(f"Opening overlap in {fname}: {ov_errs}")

        comp = compiler.compile_recipe(recipe, atlas, render_images=True, check_openings=True)
        if comp.pixel_diff_vs_flat != 0:
            raise AssertionError(f"{fname}: pixel_diff_vs_flat={comp.pixel_diff_vs_flat} (must be 0)")

        pv_errors += verify_assembled_palette(comp.cavity_image, f"{fname}:cavity", pal)
        pv_errors += verify_assembled_palette(comp.closed_door_image, f"{fname}:closed", pal)

        scene_im = render_house_on_grass(
            comp.closed_door_image,
            recipe.door_events,
            grass_tile,
            hero_im,
        )
        scene_im.save(OUT_DIR / fname)

        compiled_by_file[fname] = comp
        house_scenes.append((fname, recipe.name, scene_im))
        houses_manifest.append({
            "id": recipe.id,
            "file": fname,
            "name": recipe.name,
            "archetype": recipe.archetype,
            "gridWidth": recipe.width,
            "gridHeight": recipe.height,
            "sceneWidthPx": scene_im.width,
            "sceneHeightPx": scene_im.height,
            "lowerOnlyCells": comp.lower_only_cells,
            "upperOnlyCells": comp.upper_only_cells,
            "dualLayerCells": comp.dual_layer_cells,
            "fallbackCompositeCells": comp.fallback_composite_cells,
            "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
            "doorEvents": [
                {
                    "x": d.x,
                    "y": d.y,
                    "w": d.w,
                    "h": d.h,
                    "cavityPart": d.cavity_part,
                    "doorStrip": d.door_strip,
                    "frames": d.frames,
                }
                for d in recipe.door_events
            ],
        })

    build_anim_gif(
        compiled_by_file["house_01_arch_gatehouse.png"],
        compiler,
        grass_tile,
        hero_im,
        OUT_DIR / "anim_house_01.gif",
    )

    build_qa_showcase(
        house_scenes,
        catalog,
        atlas.total_tiles,
        OUT_DIR / "qa_showcase.png",
    )

    manifest = {
        "slug": SLUG,
        "title": TITLE,
        "palette": "harness/building-gen/palettes/beodeul-city.json",
        "partsCount": len(catalog),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "parts": catalog,
        "houses": houses_manifest,
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(json.dumps({
        "status": "ok",
        "slug": SLUG,
        "partsCount": len(catalog),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
