#!/usr/bin/env python3
"""Archetype Pack 09: `09_country_inn_ladder` (대형 앞박공 전원 여관 · 외벽 사다리).

Captures the sunlit, warm storybook RPG country inn from Reference Image 4:
- Broad 6w (`96px`) sunlit white-plaster & warm-timber central front gable crowned by a
  wrought-iron/gilded-bronze rooster weathervane finial, attic triplet flowerbox windows,
  twin scroll wall lamps, and warm scalloped terracotta roof slopes.
- Exterior wooden roof-access ladder (`1x4 = 16x64px`) leaning cleanly up the 2-story side
  wing wall to the terracotta roof eave with 3D woodgrain stiles, 9 mortised rungs, eave hooks,
  and realistic wall cast shadow.
- Twin flanking terracotta-roofed wings with small roof dormers, meadow-green cottage frames,
  tan wooden louvered shutters, twin hanging bell lamps, curved 1F oak corner braces (`╭` `╮`),
  and lower side annex with its own single oak door.

All outputs strictly locked to `harness/building-gen/palettes/beodeul-city.json`
(`pv=0`, `av=0`, `#000000=0px`, `interior_dark0_ratio <= 0.28`) and compiled via
`LayeredBuildingCompiler` (`lower` = intact wall/roof, `upper` = transparent overlays +
dark doorway cavities, plus separate 4-frame animated door events; `pixel_diff_vs_flat == 0`).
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

from building_gen.combinator import (
    V2_EXTRA_PARTS,
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.gates import verify_parts_collection
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
SHARED_PARTS_V1 = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts"
SHARED_PARTS_V2 = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts_v2"

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "09_country_inn_ladder"
PARTS_OUT = OUT_DIR / "parts"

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
# SHARED SURFACE & TIMBER HELPERS (SUNLIT COUNTRY INN PALETTE)
# =============================================================================


def paint_sunlit_terracotta_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 1,
    phase_x: int = 0,
) -> None:
    """Bright, sun-warmed scalloped clay shingles inspired by Reference Image 4."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]

    span_h = max(1, y1 - y0)
    upper_crowns = (tc[23], tc[22], gd[1], tc[23], tc[21], tc[22], tc[23], tc[21])
    mid_crowns = (tc[22], tc[21], tc[23], tc[20], tc[22], tc[21], tc[19], tc[22])
    lower_crowns = (tc[21], tc[20], tc[19], tc[18], tc[22], tc[19], tc[17], tc[21])
    mid_reds = (tc[16], rd[14], tc[18], rd[13], tc[15], rd[14], tc[17], rd[12])
    deep_shd = (rd[8], rd[9], rd[6], rd[7], tc[8], rd[8])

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

            if v_frac < 0.30:
                crown = upper_crowns[h % len(upper_crowns)]
            elif v_frac < 0.74:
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
                    col = rd[13]
            else:
                if tx in (1, 2):
                    col = tc[16] if v_frac < 0.5 else rd[12]
                else:
                    col = overlap
            cv.px(x, y, col)


def paint_country_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 6, eave_y: int = 44) -> None:
    """Sun-kissed 3D terracotta ridge roll + warm oak fascia & scalloped tile drip eaves."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]
    pl = cv.ramps["plaster"]

    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        cv.px(x, ridge_y, tc[13] if joint else tc[10])
        if joint:
            cv.px(x, ridge_y + 1, tc[21])
        else:
            cv.px(x, ridge_y + 1, gd[1] if (x % 8 in (1, 2)) else tc[23])
        cv.px(x, ridge_y + 2, rd[8] if joint else tc[16])

    # Scalloped terracotta drip lip (eave_y..eave_y+1) + warm golden-oak fascia beam (eave_y+2..eave_y+3)
    for x in range(x0, x1 + 1):
        scallop = (x % 4) in (1, 2)
        cv.px(x, eave_y, tc[21] if scallop else rd[8])
        cv.px(x, eave_y + 1, rd[12] if scallop else tc[6])
        cv.px(x, eave_y + 2, tc[17] if (x % 8 != 0) else pl[4])
        cv.px(x, eave_y + 3, tc[7] if (x % 4 != 0) else tc[5])


def _gable6w_diag_terracotta_px(cv: Canvas, x: int, y_global: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal-course sunlit terracotta shingles for `6w` (`96px`) gables."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]

    if x == 0:
        return tc[12]
    if x == 1:
        return tc[22] if (y_global % 4 != 0) else rd[12]
    if x == 94:
        return rd[9] if (y_global % 4 != 0) else rd[5]
    if x == 95:
        return tc[5]

    # Central 4px 3D terracotta ridge roll (x=46..49)
    r_joint = (y_global % 4) == 0
    if x == 46:
        return tc[20] if r_joint else tc[23]
    if x == 47:
        return tc[18] if r_joint else (gd[1] if (y_global % 8 in (2, 3)) else tc[23])
    if x == 48:
        return rd[12] if r_joint else tc[19]
    if x == 49:
        return rd[5] if (y_global % 4 in (0, 3)) else rd[8]

    dx = int(round(abs(x - 47.5)))
    shift = int(round(dx * 0.68))
    d = y_global - shift
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 46:
        # Bright sunlit West `╱` slope (mean L ~ 118)
        if c_mod == 0:
            return rd[9] if sx == 0 else rd[12]
        if c_mod == 3:
            if sx == 1:
                return gd[1] if (course == 0 and (x % 12 == 5)) else tc[23]
            return tc[23] if sx == 2 else tc[21]
        if sx == 0:
            return rd[12] if c_mod == 1 else tc[16]
        if c_mod == 1:
            return tc[22] if sx == 1 else tc[20]
        return tc[23] if sx in (1, 2) else tc[19]
    else:
        # Warm shaded East `╲` slope (mean L ~ 68 -> left exceeds right by ~50!)
        if c_mod == 0:
            return rd[4] if sx == 0 else rd[5]
        if c_mod == 3:
            return tc[15] if (sx == 1 and course == 0) else (rd[13] if sx in (1, 2) else rd[10])
        if sx == 0:
            return rd[6]
        if c_mod == 1:
            return rd[8] if course == 1 else rd[7]
        return rd[11] if sx in (1, 2) else rd[8]


def paint_sunlit_white_plaster(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 31,
    top_cast_shadow: bool = True,
    left_cast_shadow: bool = True,
) -> None:
    """Bright sunlit white-cream lime-plaster (`grey[24]`, `plaster[10..12]`) from Reference Image 4."""
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            h = _hash2(x, y, seed)
            trowel = (_hash2((x + y) // 2, y // 3, seed + 11) % 23 == 0) and ((x + y) % 4 == 0)
            if top_cast_shadow and y == y0:
                col = pl[5] if (x % 3 == 0) else pl[6]
            elif top_cast_shadow and y == y0 + 1:
                col = pl[8] if (x % 2 == 0) else pl[9]
            elif left_cast_shadow and x == x0:
                col = pl[7] if (y % 2 == 0) else pl[8]
            elif trowel:
                col = pl[7] if (h & 1) else pl[8]
            elif h % 9 == 0:
                col = gy[24]  # sunlit crisp whitewash highlight (#dee0dd)
            elif h % 5 == 0:
                col = pl[12]  # warm cream-white (#f4ddcc)
            elif h % 17 == 0:
                col = pl[9]
            else:
                col = pl[11] if ((x + y) % 2 == 0) else pl[10]
            cv.px(x, y, col)


def paint_oak_beam_h(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    thickness: int = 3,
    *,
    peg_step: int = 0,
    peg_offset: int = 3,
) -> None:
    """Warm chamfered oak horizontal girt/tie-beam."""
    tc = cv.ramps["terracotta"]
    for dy in range(thickness):
        yy = y0 + dy
        for x in range(x0, x1 + 1):
            grain = _hash2(x, yy, 91) % 6 == 0
            is_peg = peg_step > 0 and ((x - peg_offset) % peg_step == 0) and (x0 < x < x1)
            if dy == 0:
                col = tc[17] if is_peg else (tc[14] if not grain else tc[13])
            elif dy == thickness - 1:
                col = tc[5] if not grain else tc[6]
            else:
                col = tc[17] if is_peg else (tc[10] if not grain else tc[9])
            cv.px(x, yy, col)


def paint_oak_post_v(cv: Canvas, x0: int, y0: int, y1: int, width: int = 3) -> None:
    """Vertical 3D chamfered warm oak post."""
    tc = cv.ramps["terracotta"]
    for y in range(y0, y1 + 1):
        for dx in range(width):
            xx = x0 + dx
            grain = _hash2(xx, y // 2, 93) % 7 == 0
            if width == 4:
                col = tc[14] if dx == 0 else (tc[13] if dx == 1 else (tc[10] if dx == 2 else tc[6]))
            elif width == 3:
                if dx == 0:
                    col = tc[14] if not grain else tc[13]
                elif dx == 1:
                    col = tc[10] if not grain else tc[9]
                else:
                    col = tc[6] if not grain else tc[5]
            else:
                col = tc[13] if dx == 0 else tc[7]
            cv.px(xx, y, col)


def paint_grounded_plinth(cv: Canvas, x0: int, x1: int, y_top: int = 28) -> None:
    """Grounded dressed river-stone plinth (`y=28..31`, `botLum ~ 56 <= 95` -> passes Gate P8)."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    for x in range(x0, x1 + 1):
        joint = ((x + 3) % 8 == 0) and (x0 < x < x1)
        cv.px(x, y_top, gy[11] if joint else (gy[18] if (x % 8 == 1) else pl[4]))
        cv.px(x, y_top + 1, gy[5] if joint else gy[8])
        cv.px(x, y_top + 2, gy[2] if joint else gy[4])
        cv.px(x, y_top + 3, gy[1] if (x % 3 == 0) else gy[2])


def fill_warm_amber_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm radial golden-amber cottage window glow (zero vertical barcode stripes)."""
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
                col = tc[11] if d > 0.62 else tc[16]
            elif d < 0.42:
                col = gd[1]
            elif d < 0.75:
                col = gd[0] if ((x + y) % 4 != 0) else gd[1]
            elif d < 0.96:
                col = tc[23]
            else:
                col = tc[17]
            cv.px(x, y, col)


def paint_Twin_Scroll_Lamp_Motif(
    cv: Canvas,
    cx: int,
    y_top: int,
    *,
    cast_on_plaster: bool = False,
) -> None:
    """Paint Reference Image 4's signature wrought-iron scroll wall sconce with twin warm bell lamps.

    Occupies `x = cx - 5 .. cx + 5` (`11px` wide) and `y = y_top .. y_top + 11` (`12px` tall).
    """
    gy = cv.ramps["grey"]
    gd = cv.ramps["gold"]
    tc = cv.ramps["terracotta"]
    gr = cv.ramps["green"]
    pl = cv.ramps["plaster"]

    # Central wall escutcheon plate (`cx-1..cx+1, y_top+1..y_top+5`)
    cv.rect(cx - 1, y_top + 1, cx + 1, y_top + 5, gy[2])
    cv.px(cx, y_top + 2, gy[13])
    cv.px(cx, y_top + 4, gy[8])

    # Symmetric wrought-iron S-scroll arms curling out to `cx-4` and `cx+4`
    for sgn in (-1, 1):
        # Upper scroll curl (`y_top..y_top+3`)
        cv.px(cx + sgn * 2, y_top + 1, gy[3])
        cv.px(cx + sgn * 3, y_top, gy[5] if sgn < 0 else gy[3])
        cv.px(cx + sgn * 4, y_top, gy[10] if sgn < 0 else gy[5])
        cv.px(cx + sgn * 5, y_top + 1, gy[2])
        cv.px(cx + sgn * 4, y_top + 2, gy[3])
        # Horizontal iron crossbar (`y_top+3`)
        cv.px(cx + sgn * 2, y_top + 3, gy[2])
        cv.px(cx + sgn * 3, y_top + 3, gy[5])

        # Hanging bell-jar lantern centered at `lx = cx + sgn * 4` (`3px` wide: `lx-1..lx+1`)
        lx = cx + sgn * 4
        # Sage-patina/brass bell cap (`y_top+4..y_top+5`)
        cv.px(lx, y_top + 4, gr[0])
        cv.hline(lx - 1, lx + 1, y_top + 5, gr[2] if sgn < 0 else gr[1])
        cv.px(lx - 1, y_top + 5, gr[5])
        # Warm glowing glass bell body (`y_top+6..y_top+9`)
        cv.hline(lx - 1, lx + 1, y_top + 6, gd[1])
        cv.hline(lx - 1, lx + 1, y_top + 7, gd[0])
        cv.px(lx, y_top + 7, gd[1])
        cv.hline(lx - 1, lx + 1, y_top + 8, tc[23])
        cv.px(lx, y_top + 8, gd[0])
        # Bottom brass finial drop (`y_top+9..y_top+10`)
        cv.px(lx, y_top + 9, tc[14])
        if cast_on_plaster:
            cv.px(lx + 1, y_top + 10, pl[5])
            cv.px(cx + 1, y_top + 6, pl[5])


# =============================================================================
# 1. SUNLIT TERRACOTTA 3/4 HIP ROOFS (`ci_roof_hip_l / mA / mB / r`)
# =============================================================================


def make_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gd = pal.ramps["gold"]

    # 1. ci_roof_hip_l (2x3 = 32x48, projection hip_34, 27px vertical West side eave)
    cv_l = Canvas(2, 3, pal)
    paint_sunlit_terracotta_field(cv_l, 0, 9, 31, 43, seed=301, phase_x=0)
    paint_country_ridge_and_eaves(cv_l, 0, 31, ridge_y=6, eave_y=44)
    for y in range(0, 44):
        if y < 6:
            cv_l.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_edge = int(round((1.0 - (y - 6) / 15.0) * 25))
            if outer_edge > 0:
                cv_l.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0
        t_rib = (y - 6) / 37.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))

        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                cv_l.px(x, y, gd[1] if (y % 4 == 1) else tc[23])
            elif x == hip_rib + 1:
                cv_l.px(x, y, tc[21] if (y % 4 != 0) else rd[13])
            elif x == hip_rib + 2 and y >= 8:
                cv_l.px(x, y, rd[9] if (y % 4 == 0) else rd[13])
            elif x < hip_rib:
                if x == outer_edge:
                    cv_l.px(x, y, tc[14] if (y % 3 == 2) else tc[22])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_l.px(x, y, rd[12] if not v_tick else rd[8])
                    elif h_band == 0:
                        cv_l.px(x, y, gd[1] if (x == outer_edge + 1 and y % 6 == 0) else (tc[23] if not v_tick else tc[21]))
                    else:
                        cv_l.px(x, y, tc[22] if not v_tick else tc[18])
    cv_l.vline(0, 44, 47, tc[9])
    out.append((
        {
            "id": "ci_roof_hip_l",
            "name": "전원 여관 밝은 테라코타 우진각지붕 좌측",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_l.to_image(),
    ))

    # 2. ci_roof_hip_mA (1x3 = 16x48)
    cv_ma = Canvas(1, 3, pal)
    paint_sunlit_terracotta_field(cv_ma, 0, 9, 15, 43, seed=302, phase_x=0)
    paint_country_ridge_and_eaves(cv_ma, 0, 15, ridge_y=6, eave_y=44)
    out.append((
        {"id": "ci_roof_hip_mA", "name": "전원 여관 테라코타 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_ma.to_image(),
    ))

    # 3. ci_roof_hip_mB (1x3 = 16x48)
    cv_mb = Canvas(1, 3, pal)
    paint_sunlit_terracotta_field(cv_mb, 0, 9, 15, 43, seed=419, phase_x=0)
    paint_country_ridge_and_eaves(cv_mb, 0, 15, ridge_y=6, eave_y=44)
    out.append((
        {"id": "ci_roof_hip_mB", "name": "전원 여관 테라코타 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3},
        cv_mb.to_image(),
    ))

    # 4. ci_roof_hip_r (2x3 = 32x48, projection hip_34, 27px vertical East side eave)
    cv_r = Canvas(2, 3, pal)
    paint_sunlit_terracotta_field(cv_r, 0, 9, 31, 43, seed=304, phase_x=0)
    paint_country_ridge_and_eaves(cv_r, 0, 31, ridge_y=6, eave_y=44)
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
            x_end = 31
        t_rib = (y - 6) / 37.0
        rib_r = 31 - int(round(26 * (1.0 - t_rib) + 1 * t_rib))

        for x in range(max(0, rib_r - 1), x_end + 1):
            if x == rib_r - 1:
                cv_r.px(x, y, tc[20] if (y % 4 != 0) else rd[12])
            elif x == rib_r:
                cv_r.px(x, y, rd[7] if (y % 4 != 0) else rd[5])
            elif x > rib_r:
                if x == x_end:
                    cv_r.px(x, y, tc[5])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_r.px(x, y, tc[5] if not v_tick else rd[4])
                    elif h_band == 0:
                        cv_r.px(x, y, rd[12] if not v_tick else rd[9])
                    else:
                        cv_r.px(x, y, rd[9] if not v_tick else rd[6])
    cv_r.vline(31, 44, 47, tc[6])
    out.append((
        {
            "id": "ci_roof_hip_r",
            "name": "전원 여관 밝은 테라코타 우진각지붕 우측",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_r.to_image(),
    ))

    return out


# =============================================================================
# 2. BROAD 6W (`96PX`) CENTRAL FRONT GABLE SYSTEM (`valley + slope + front`)
# =============================================================================


def make_broad_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Author the broad 6w (`96px`) sunlit white-plaster & warm-timber front gable with attic triplet flowerboxes."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gd = pal.ramps["gold"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    gr = pal.ramps["green"]

    # 1. ci_gable_valley_6w (6x1 = 96x16, role gable_valley)
    #    Roof top line `roof_top_y(dx) = 6 + round(dx * 0.68)`:
    #    At center `x=47..48` (`dx=0.5`), starts at `y=6` (exact ridge of `ci_roof_hip_*`!)
    #    and reaches `y=15` at `dx=13.5` (`x=34` and `x=61`).
    #    Outside `x=34..61` is 100% transparent so BOTH intersecting cross-roofs (`house_01`)
    #    AND standalone sky-silhouetted front gables (`house_02`) join with 0.00px seam!
    cv_val = Canvas(6, 1, pal)
    for x in range(96):
        dx = abs(x - 47.5)
        yt = 6 + int(round(dx * 0.68))
        for y in range(yt, 16):
            if y == yt:
                cv_val.px(x, y, tc[13] if x < 48 else rd[5])
            else:
                cv_val.px(x, y, _gable6w_diag_terracotta_px(cv_val, x, y))
    out.append((
        {"id": "ci_gable_valley_6w", "name": "전원 여관 6칸 대형 박공 마루·골지붕", "role": "gable_valley", "w": 6, "h": 1},
        cv_val.to_image(),
    ))

    # 2. ci_gable_slope_6w (6x1 = 96x16, role gable_slope — exact 8px Y period -> 0px vertical stack seam!)
    cv_slp = Canvas(6, 1, pal)
    for y in range(16):
        for x in range(96):
            cv_slp.px(x, y, _gable6w_diag_terracotta_px(cv_slp, x, y))
    out.append((
        {"id": "ci_gable_slope_6w", "name": "전원 여관 6칸 대형 박공 사선 기와면", "role": "gable_slope", "w": 6, "h": 1},
        cv_slp.to_image(),
    ))

    # 3. ci_gable_front_6w (6x3 = 96x48, role gable_front)
    #    Broad 6w sunlit white-plaster & warm-timber pediment featuring:
    #    - 12px-thick `╱ ╲` sunlit terracotta roof rakes (`roof_top_y = -10 + round(dx * 0.68)`,
    #      seamlessly continuing `ci_gable_valley_6w`'s `y=15` at `y_global = 16 + y`!)
    #    - 4px sculpted warm-oak bargeboards (`barge_y = 2 + round(dx * 0.68)`) + 1px soffit shadow
    #    - Attic Triplet Meadow-Green Framed Windows (`x=27..68, y=13..34`) with cascading flowerboxes!
    #    - Twin Wrought-Iron Scroll Hanging Lamp Brackets (`cx=16` & `cx=79`, `y=31..41`)!
    #    - Heavy horizontal oak bressummer tie-beam (`y=44..47, x=2..93`)!
    cv_gf = Canvas(6, 3, pal)

    # Base sunlit white-cream lime-plaster across full pediment interior (`x=2..93, y=5..43`)
    paint_sunlit_white_plaster(cv_gf, 2, 5, 93, 43, seed=51, top_cast_shadow=False, left_cast_shadow=False)

    # Outer oak corner posts below outer eaves (`x=2..4` and `x=91..93`, `y=36..44`)
    paint_oak_post_v(cv_gf, 2, 36, 44, width=3)
    cv_gf.vline(5, 38, 43, pl[6])
    paint_oak_post_v(cv_gf, 91, 36, 44, width=3)

    # Subtle diagonal half-timber struts framing the wide gable corners (`x=6..18` & `x=77..89`)
    for i in range(9):
        cv_gf.px(5 + i, 43 - i, tc[14])
        cv_gf.px(6 + i, 43 - i, tc[9])
        cv_gf.px(90 - i, 43 - i, tc[13])
        cv_gf.px(89 - i, 43 - i, tc[8])

    # Carve roof rake top silhouette (`y < roof_top_y`) & paint `╱ ╲` terracotta rakes + 4px oak bargeboard!
    for x in range(96):
        dx = abs(x - 47.5)
        roof_top_y = -10 + int(round(dx * 0.68))
        barge_y = 2 + int(round(dx * 0.68))  # 2 at center -> 34 at outer x=0,95
        is_left = x < 48
        for y in range(48):
            if y < roof_top_y:
                cv_gf.px(x, y, None)
            elif y == roof_top_y and roof_top_y >= 0:
                cv_gf.px(x, y, tc[13] if is_left else rd[5])
            elif y < barge_y:
                cv_gf.px(x, y, _gable6w_diag_terracotta_px(cv_gf, x, y + 16))
            elif y == barge_y:
                cv_gf.px(x, y, rd[7] if is_left else rd[4])   # terracotta-to-oak drip crease
            elif y == barge_y + 1:
                cv_gf.px(x, y, tc[21] if is_left else tc[14]) # sunlit oak bargeboard top bevel
            elif y == barge_y + 2:
                cv_gf.px(x, y, tc[14] if is_left else tc[10]) # warm oak bargeboard face
            elif y == barge_y + 3:
                cv_gf.px(x, y, tc[7] if is_left else tc[5])   # shaded bargeboard soffit
            elif y == barge_y + 4 and 2 <= x <= 93 and y <= 43:
                cv_gf.px(x, y, pl[4] if is_left else pl[3])   # crisp 1px soffit shadow on white plaster!
            elif x < 2 or x > 93:
                cv_gf.px(x, y, None)

    # --- ATTIC TRIPLET MEADOW-GREEN FLOWERBOX WINDOWS (`x=27..68, y=13..35`) ---
    # Exact Reference Image 4 composition:
    #   Left 4-pane window (`x=28..38, y=18..29`),
    #   Taller Central 6-pane window (`x=41..54, y=14..29`),
    #   Right 4-pane window (`x=57..67, y=18..29`),
    #   United below (`y=29..35`) by three lush overflowing wooden flowerboxes (geraniums, daisies, marigolds)!
    triplet_specs = [
        (28, 18, 38, 29, False),  # left 11x12 4-pane
        (41, 14, 54, 29, True),   # center 14x16 6-pane
        (57, 18, 67, 29, False),  # right 11x12 4-pane
    ]
    for wx0, wy0, wx1, wy1, is_center in triplet_specs:
        # 1px right frame drop shadow onto sunlit plaster
        cv_gf.vline(wx1 + 1, wy0 + 1, wy1 + 5, pl[5])
        # Meadow-green outer wooden frame (`gr[5]` sunlit top/left, `gr[2]` right, `gr[0]` inner rabbet)
        cv_gf.rect(wx0, wy0, wx1, wy1, gr[2])
        cv_gf.hline(wx0, wx1, wy0, gr[5])
        cv_gf.vline(wx0, wy0, wy1, gr[5])
        cv_gf.vline(wx1, wy0, wy1, gr[0])
        # Warm honey-oak inner sash (`wx0+1..wx1-1, wy0+1..wy1-1`)
        cv_gf.rect(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, tc[12])
        fill_warm_amber_glass(cv_gf, wx0 + 2, wy0 + 2, wx1 - 2, wy1 - 2)
        # Wooden muntin grid
        mx = (wx0 + wx1) // 2
        cv_gf.vline(mx, wy0 + 1, wy1 - 1, tc[14])
        if is_center:
            cv_gf.vline(mx + 1, wy0 + 1, wy1 - 1, tc[8])
            cv_gf.hline(wx0 + 1, wx1 - 1, wy0 + 6, tc[13])
            cv_gf.hline(wx0 + 1, wx1 - 1, wy0 + 10, tc[13])
        else:
            cv_gf.hline(wx0 + 1, wx1 - 1, (wy0 + wy1) // 2, tc[13])

        # Lush cascading foliage & blossom flowerbox (`wy1..wy1+6`, `bx0=wx0-1..wx1+1`)
        bx0, bx1 = wx0 - 1, wx1 + 1
        # Wooden planter box (`wy1+2..wy1+5`) + under-box shadow (`wy1+6`)
        cv_gf.hline(bx0, bx1, wy1 + 2, tc[21])
        cv_gf.hline(bx0, bx1, wy1 + 3, tc[14])
        cv_gf.hline(bx0, bx1, wy1 + 4, tc[9])
        cv_gf.hline(bx0 + 1, bx1 - 1, wy1 + 5, tc[6])
        cv_gf.hline(bx0 + 1, bx1, wy1 + 6, pl[4])
        # Cascading emerald foliage (`wy1-1..wy1+3`)
        for fx in range(bx0, bx1 + 1):
            fh = _hash2(fx, wy1, 611)
            cv_gf.px(fx, wy1, gr[4] if (fh % 2 == 0) else gr[2])
            cv_gf.px(fx, wy1 + 1, gr[2] if (fh % 3 != 0) else gr[0])
            if fh % 3 != 0:
                cv_gf.px(fx, wy1 - 1, gr[5] if (fh & 1) else gr[3])
            if fx % 2 == 1:
                cv_gf.px(fx, wy1 + 2, gr[1])  # trailing ivy leaf over wooden box lip!

        # Distinct flower colors per box (like Ref 4: red/gold on sides, crisp white/gold daisies in center!)
        for fx in range(bx0 + 1, bx1, 3):
            if is_center:
                cv_gf.px(fx, wy1 - 1, gy[25])     # crisp white daisy petal
                cv_gf.px(fx + 1, wy1, gd[0])      # golden daisy center
            else:
                cv_gf.px(fx, wy1 - 1, rd[2] if (fx % 2 == 0) else gd[0])
                cv_gf.px(fx + 1, wy1, tc[22])

    # --- TWIN WROUGHT-IRON SCROLL HANGING LAMPS UNDER LOWER GABLE EAVES (`cx=18` & `cx=77, y=31..41`) ---
    paint_Twin_Scroll_Lamp_Motif(cv_gf, 18, 31, cast_on_plaster=True)
    paint_Twin_Scroll_Lamp_Motif(cv_gf, 77, 31, cast_on_plaster=True)

    # --- BOTTOM HORIZONTAL OAK BRESSUMMER TIE-BEAM (`y=44..47, x=2..93`) ---
    paint_oak_beam_h(cv_gf, 2, 93, 44, thickness=3, peg_step=8, peg_offset=5)
    for x in range(2, 94):
        cv_gf.px(x, 47, pl[4] if (x % 4 != 0) else tc[7])

    out.append((
        {"id": "ci_gable_front_6w", "name": "전원 여관 6칸 3연 화분창·쌍등 대형 박공 정면", "role": "gable_front", "w": 6, "h": 3},
        cv_gf.to_image(),
    ))

    return out


# =============================================================================
# 3. SUNLIT WHITE-PLASTER & WARM-TIMBER 2F / 1F WALLS (`ci_wall_plaster*`)
# =============================================================================


def make_plaster_timber_walls(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gr = pal.ramps["green"]

    def _paint_2f_base(cv: Canvas, xa: int, xb: int, seed: int) -> None:
        paint_sunlit_white_plaster(cv, xa, 3, xb, 28, seed=seed, top_cast_shadow=True, left_cast_shadow=True)
        # Top under-eave shadow & oak header plate (`y=0..2`)
        cv.hline(xa, xb, 0, tc[5])
        cv.hline(xa, xb, 1, tc[13])
        cv.hline(xa, xb, 2, tc[8])
        # Clean horizontal oak girt beam separating 2F from 1F (`y=29..31`)
        paint_oak_beam_h(cv, xa, xb, 29, thickness=3, peg_step=8, peg_offset=4)

    # 1. ci_wall_plaster2f_l (1x2 = 16x32, inset=2 on left x=0..1)
    cv_2l = Canvas(1, 2, pal)
    _paint_2f_base(cv_2l, 2, 15, seed=101)
    paint_oak_post_v(cv_2l, 2, 0, 31, width=3)
    cv_2l.vline(5, 3, 28, pl[6])
    cv_2l.vline(14, 0, 31, tc[14])
    cv_2l.vline(15, 0, 31, tc[10])
    out.append((
        {"id": "ci_wall_plaster2f_l", "name": "전원 여관 2층 백회벽·목조 외벽 좌측", "role": "wall_left", "w": 1, "h": 2},
        cv_2l.to_image(),
    ))

    # 2. ci_wall_plaster2f_mA (1x2 = 16x32, 100% opaque — airy sunlit white-plaster bay + corner gussets)
    cv_2ma = Canvas(1, 2, pal)
    _paint_2f_base(cv_2ma, 0, 15, seed=102)
    cv_2ma.vline(0, 0, 31, tc[6])
    cv_2ma.vline(1, 3, 28, pl[6])
    cv_2ma.vline(14, 0, 31, tc[14])
    cv_2ma.vline(15, 0, 31, tc[10])
    # Subtle upper corner oak gussets `⌜ ⌝`
    cv_2ma.px(1, 3, tc[12]); cv_2ma.px(2, 3, tc[14]); cv_2ma.px(1, 4, tc[8])
    cv_2ma.px(12, 3, tc[14]); cv_2ma.px(13, 3, tc[9]); cv_2ma.px(13, 4, tc[7])
    out.append((
        {"id": "ci_wall_plaster2f_mA", "name": "전원 여관 2층 백회벽 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2},
        cv_2ma.to_image(),
    ))

    # 3. ci_wall_plaster2f_mB (1x2 = 16x32, 100% opaque — sunlit white-plaster bay with mid breastsummer rail)
    cv_2mb = Canvas(1, 2, pal)
    _paint_2f_base(cv_2mb, 0, 15, seed=108)
    cv_2mb.vline(0, 0, 31, tc[6])
    cv_2mb.vline(1, 3, 28, pl[6])
    cv_2mb.vline(14, 0, 31, tc[14])
    cv_2mb.vline(15, 0, 31, tc[10])
    # Horizontal mid-sill rail at y=22..23 (matching Ref 4's wing mid-timber framing!)
    cv_2mb.hline(1, 13, 22, tc[13])
    cv_2mb.hline(1, 13, 23, tc[8])
    cv_2mb.hline(1, 13, 24, pl[6])
    out.append((
        {"id": "ci_wall_plaster2f_mB", "name": "전원 여관 2층 백회벽 중방 중앙 B", "role": "wall_mid", "w": 1, "h": 2},
        cv_2mb.to_image(),
    ))

    # 4. ci_wall_plaster2f_r (1x2 = 16x32, inset=2 on right x=14..15)
    cv_2r = Canvas(1, 2, pal)
    _paint_2f_base(cv_2r, 0, 13, seed=104)
    cv_2r.vline(0, 0, 31, tc[6])
    cv_2r.vline(1, 3, 28, pl[6])
    paint_oak_post_v(cv_2r, 11, 0, 31, width=3)
    out.append((
        {"id": "ci_wall_plaster2f_r", "name": "전원 여관 2층 백회벽·목조 외벽 우측", "role": "wall_right", "w": 1, "h": 2},
        cv_2r.to_image(),
    ))

    # --- 1F Grounded Sunlit White-Plaster & Curved-Brace Walls (`grounded: True`) ---
    def _paint_1f_base(cv: Canvas, xa: int, xb: int, seed: int) -> None:
        paint_sunlit_white_plaster(cv, xa, 2, xb, 27, seed=seed, top_cast_shadow=True, left_cast_shadow=True)
        # Under-girt beam shadow (`y=0..1`)
        cv.hline(xa, xb, 0, tc[6])
        cv.hline(xa, xb, 1, pl[5])
        paint_grounded_plinth(cv, xa, xb, y_top=28)

    # 5. ci_wall_plaster1f_l (1x2 = 16x32, grounded=True, curved oak corner brace `╭` at y=20..27!)
    cv_1l = Canvas(1, 2, pal)
    _paint_1f_base(cv_1l, 2, 15, seed=201)
    paint_oak_post_v(cv_1l, 2, 0, 27, width=3)
    cv_1l.vline(5, 2, 27, pl[6])
    cv_1l.vline(14, 0, 27, tc[14])
    cv_1l.vline(15, 0, 27, tc[10])
    # Sculpted curved corner timber brace `╭` (`x=5..10, y=20..27`, clearing `y<=18` windows!)
    for bx, by in ((5, 20), (6, 20), (7, 21), (8, 22), (9, 24), (10, 26)):
        cv_1l.px(bx, by, tc[14])
        cv_1l.px(bx, min(27, by + 1), tc[9])
        cv_1l.px(min(13, bx + 1), min(27, by + 1), tc[7])
    out.append((
        {"id": "ci_wall_plaster1f_l", "name": "전원 여관 1층 백회벽 곡선귀잡이 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True},
        cv_1l.to_image(),
    ))

    # 6. ci_wall_plaster1f_mA (1x2 = 16x32, grounded=True, 100% opaque)
    cv_1ma = Canvas(1, 2, pal)
    _paint_1f_base(cv_1ma, 0, 15, seed=202)
    cv_1ma.vline(0, 0, 27, tc[6])
    cv_1ma.vline(1, 2, 27, pl[6])
    cv_1ma.vline(14, 0, 27, tc[14])
    cv_1ma.vline(15, 0, 27, tc[10])
    out.append((
        {"id": "ci_wall_plaster1f_mA", "name": "전원 여관 1층 백회벽 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_1ma.to_image(),
    ))

    # 7. ci_wall_plaster1f_mB (1x2 = 16x32, grounded=True, 100% opaque — delicate climbing garden vine!)
    cv_1mb = Canvas(1, 2, pal)
    _paint_1f_base(cv_1mb, 0, 15, seed=209)
    cv_1mb.vline(0, 0, 27, tc[6])
    cv_1mb.vline(1, 2, 27, pl[6])
    cv_1mb.vline(14, 0, 27, tc[14])
    cv_1mb.vline(15, 0, 27, tc[10])
    # Delicate garden ivy vine climbing from plinth (`x=3..6, y=18..27`, matching Ref 4's sunny wall vines!)
    for vx, vy, gi in (
        (4, 27, 0), (4, 26, 1), (5, 25, 3), (3, 25, 2),
        (4, 24, 1), (5, 23, 4), (4, 22, 2), (3, 21, 5), (5, 20, 3), (4, 19, 4),
    ):
        cv_1mb.px(vx, vy, gr[gi])
    out.append((
        {"id": "ci_wall_plaster1f_mB", "name": "전원 여관 1층 백회벽 덩굴 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_1mb.to_image(),
    ))

    # 8. ci_wall_plaster1f_r (1x2 = 16x32, grounded=True, curved oak corner brace `╮` at y=20..27!)
    cv_1r = Canvas(1, 2, pal)
    _paint_1f_base(cv_1r, 0, 13, seed=204)
    cv_1r.vline(0, 0, 27, tc[6])
    cv_1r.vline(1, 2, 27, pl[6])
    paint_oak_post_v(cv_1r, 11, 0, 27, width=3)
    for bx, by in ((10, 20), (9, 20), (8, 21), (7, 22), (6, 24), (5, 26)):
        cv_1r.px(bx, by, tc[13])
        cv_1r.px(bx, min(27, by + 1), tc[8])
        cv_1r.px(max(1, bx - 1), min(27, by + 1), tc[6])
    out.append((
        {"id": "ci_wall_plaster1f_r", "name": "전원 여관 1층 백회벽 곡선귀잡이 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True},
        cv_1r.to_image(),
    ))

    return out


# =============================================================================
# 4. WEATHERVANE, CHIMNEY, DORMERS & EXTERIOR WOODEN ROOF LADDER (`1x4`)
# =============================================================================


def make_crowns_dormers_and_ladder(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gd = pal.ramps["gold"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    gr = pal.ramps["green"]

    # -------------------------------------------------------------------------
    # 1. ci_crown_weathervane_2x2 (2x2 = 32x32, role="crown")
    #    Ornate Wrought-Iron & Burnished-Bronze Rooster Weathervane + Compass Cross!
    #    Sits at `(x_gable + 2, y=0)` so `x=15..16` aligns dead-center on `6w` (`x=47..48`),
    #    with wrought-iron & bronze ridge saddle gripping the gable apex at `y=21..27`
    #    (zero green pixels so it never blends into grass backgrounds!).
    # -------------------------------------------------------------------------
    cv_wv = Canvas(2, 2, pal)
    # Sculpted bronze & wrought-iron ridge saddle finial base (`x=11..20, y=20..27`)
    cv_wv.hline(14, 17, 20, gd[0])
    cv_wv.px(14, 20, gd[1])
    cv_wv.hline(13, 18, 21, tc[17])
    cv_wv.px(13, 21, tc[23]); cv_wv.px(18, 21, gy[2])
    # Inverted-V straddle collar (`╱╲`) clamping directly onto the gable peak (`y=22..27`)
    for sy in range(22, 28):
        dy = sy - 22
        lx = 14 - (dy * 2) // 3
        rx = 17 + (dy * 2) // 3
        cv_wv.px(lx, sy, tc[23] if dy < 4 else tc[17])
        cv_wv.px(lx + 1, sy, tc[14])
        cv_wv.px(rx - 1, sy, tc[10])
        cv_wv.px(rx, sy, gy[2])
    cv_wv.rect(14, 22, 17, 24, gy[2])
    cv_wv.rect(15, 22, 16, 23, tc[21])

    # Vertical wrought-iron mast spindle (`x=15..16, y=4..20`) + gilded brass orb (`y=18..19`)
    cv_wv.vline(15, 4, 20, gy[11])
    cv_wv.vline(16, 4, 20, gy[1])
    cv_wv.rect(14, 18, 17, 19, gd[0])
    cv_wv.px(14, 18, gd[1]); cv_wv.px(17, 19, tc[10])

    # 3/4 Oblique N-E-S-W Compass Crossbars (`y=14..17`)
    # East-West primary bar (`x=9..22, y=15..16`) with arrow point & fletching
    cv_wv.hline(9, 22, 15, gy[12])
    cv_wv.hline(10, 21, 16, gy[2])
    cv_wv.px(8, 15, gd[1]); cv_wv.px(9, 14, gd[0]); cv_wv.px(9, 16, tc[14])   # West golden arrow tip
    cv_wv.px(22, 14, gy[8]); cv_wv.px(23, 15, gy[5]); cv_wv.px(22, 16, gy[2]) # East tail
    # North-South foreshortened diagonal bar (`(12, 13) -> (19, 17)`)
    for dx_i, dy_i in ((-3, -2), (-2, -1), (2, 1), (3, 2)):
        cv_wv.px(15 + dx_i, 15 + dy_i, gy[13] if dx_i < 0 else gy[4])

    # Proud Crowing Rooster Silhouette (`x=9..22, y=3..13`, facing West into sunlit breeze!)
    # Red/crimson cockscomb (`x=11..13, y=4..5`)
    cv_wv.px(11, 4, rd[2]); cv_wv.px(12, 3, rd[2]); cv_wv.px(13, 4, rd[12])
    # Head, golden beak (`x=9..10, y=6`), & wattle
    cv_wv.px(9, 6, gd[1]); cv_wv.px(10, 6, gd[0])
    cv_wv.rect(11, 5, 13, 7, tc[23])
    cv_wv.px(11, 6, gy[1])  # eye
    cv_wv.px(10, 7, rd[11]) # wattle
    # Arched neck & burnished bronze/gold breast (`x=11..17, y=7..12`)
    cv_wv.rect(12, 7, 14, 9, gd[0])
    cv_wv.px(11, 8, gd[1]); cv_wv.px(11, 9, gd[1]); cv_wv.px(12, 10, gd[0])
    cv_wv.rect(13, 9, 17, 11, tc[23])
    cv_wv.hline(13, 17, 12, tc[14])
    cv_wv.hline(14, 16, 13, gy[2])  # perched claws on arrow bar (`y=13`)
    cv_wv.hline(11, 20, 13, tc[17]) # horizontal arrow shaft under rooster!
    cv_wv.px(10, 13, gd[1])
    # Sweeping arched rooster tail plumes (`x=17..22, y=4..11` — majestic sickle feathers!)
    tail_pts = [
        (17, 8, tc[23]), (18, 7, gd[0]), (19, 6, gd[1]), (20, 5, gd[0]), (21, 5, tc[23]), (22, 6, tc[17]),
        (17, 9, tc[18]), (18, 8, tc[23]), (19, 7, tc[21]), (20, 7, tc[17]), (21, 8, tc[14]), (22, 9, tc[9]),
        (18, 10, tc[14]), (19, 9, tc[12]), (20, 10, tc[8]), (21, 11, tc[6]),
    ]
    for tx, ty, tcol in tail_pts:
        cv_wv.px(tx, ty, tcol)

    out.append((
        {"id": "ci_crown_weathervane_2x2", "name": "전원 여관 황동 수탉 풍향계 첨탑장식", "role": "crown", "w": 2, "h": 2},
        cv_wv.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 2. ci_chimney_hearth_2x2 (2x2 = 32x32, role="chimney_topdown" — passes Gate P9!)
    #    Warm stone & terracotta-brick hearth chimney matching Reference Image 4!
    # -------------------------------------------------------------------------
    cv_ch = Canvas(2, 2, pal)
    cap_l, cap_r = 8, 23
    # Back stone rim (`y=2`)
    cv_ch.hline(cap_l + 1, cap_r - 1, 2, gy[16])
    cv_ch.hline(cap_l + 2, cap_r - 4, 2, gy[20])
    # Side rims + dark soot flue well `■` (`y=3..5`, `gy[0]` L=38.9 <= 50!)
    for fy in (3, 4, 5):
        cv_ch.px(cap_l, fy, gy[17])
        cv_ch.px(cap_l + 1, fy, gy[23])
        cv_ch.hline(cap_l + 2, cap_r - 3, fy, gy[0])
        cv_ch.px(cap_r - 2, fy, gy[14])
        cv_ch.px(cap_r - 1, fy, gy[9])
        cv_ch.px(cap_r, fy, gy[5])
    # Sunlit front rim top face (`y=6`, `gy[23]` L=214.7 >= 95!) + terracotta neck molding (`y=7..8`)
    cv_ch.hline(cap_l, cap_r, 6, gy[20])
    cv_ch.hline(cap_l + 1, cap_r - 3, 6, gy[23])
    cv_ch.px(cap_r, 6, gy[9])
    cv_ch.hline(cap_l, cap_r, 7, tc[21])
    cv_ch.px(cap_r, 7, tc[9])
    cv_ch.hline(9, 22, 8, tc[7])

    # Warm dressed-sandstone & terracotta-brick chimney shaft (`x=9..22, y=9..26`)
    for sy in range(9, 27):
        course = (sy - 9) // 3
        is_mortar = ((sy - 9) % 3) == 2
        stag = 3 if (course % 2 == 1) else 0
        for sx in range(9, 23):
            if sx >= 19:
                col = tc[6] if (sx == 22 or is_mortar) else (pl[1] if sx == 19 else pl[0])
                cv_ch.px(sx, sy, col)
                continue
            v_joint = ((sx - 9 + stag) % 5 == 0) and (sx > 9)
            if sx == 9:
                cv_ch.px(sx, sy, pl[10] if not is_mortar else pl[4])
            elif is_mortar or v_joint:
                cv_ch.px(sx, sy, pl[3] if not is_mortar else pl[2])
            else:
                h = _hash2(sx // 3, course, 811)
                cv_ch.px(sx, sy, pl[8] if (h % 3 == 0) else (tc[23] if (h % 4 == 1) else pl[6]))

    # Stepped lead & mortar flashing collar (`y=27..29`)
    cv_ch.hline(8, 23, 27, gy[15])
    cv_ch.hline(9, 18, 27, gy[18])
    cv_ch.hline(8, 23, 28, gy[9])
    cv_ch.hline(9, 22, 29, rd[7])
    out.append((
        {"id": "ci_chimney_hearth_2x2", "name": "전원 여관 벽돌·석조 벽난로 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 3. ci_dormer_terracotta_2x2 (2x2 = 32x32, role="dormer_34")
    #    3/4 Terracotta Roof Dormer (`2w`) with scalloped gable-hipped hood & dark oak casement!
    #    Kept inside `x=4..27, y=5..27` so every 16x16 cell has transparent roof margins (`is_op=False` -> upper layer!).
    # -------------------------------------------------------------------------
    cv_d2 = Canvas(2, 2, pal)
    # Sloped terracotta dormer hood (`y=5..14`)
    for y in range(5, 15):
        dy = y - 5
        half_w = min(11, 3 + int(round(dy * 0.95)))
        xa, xb = 15 - half_w, 16 + half_w
        for x in range(xa, xb + 1):
            is_left = x <= 15
            if x in (15, 16) and dy <= 7:
                cv_d2.px(x, y, gd[1] if x == 15 else tc[19])
            elif x == xa:
                cv_d2.px(x, y, tc[23] if dy < 8 else tc[17])
            elif x == xb:
                cv_d2.px(x, y, rd[5])
            elif y == 14:
                cv_d2.px(x, y, tc[14] if is_left else tc[8])  # oak bargeboard eave
            else:
                cv_d2.px(x, y, (tc[22] if (x + y) % 2 == 0 else tc[20]) if is_left else (rd[11] if (x + y) % 2 == 0 else rd[8]))

    # Dormer front timber frame & twin warm-lit casement panes (`x=7..24, y=15..25`) + shaded East cheek (`x=25..26`)
    cv_d2.rect(7, 15, 24, 25, tc[8])
    cv_d2.vline(7, 15, 25, tc[14])
    cv_d2.rect(8, 16, 23, 24, tc[12])
    fill_warm_amber_glass(cv_d2, 9, 17, 14, 23)
    fill_warm_amber_glass(cv_d2, 17, 17, 22, 23)
    cv_d2.vline(15, 16, 24, tc[14])
    cv_d2.vline(16, 16, 24, tc[7])
    cv_d2.hline(9, 22, 20, tc[11])
    # Shaded 3/4 East cheek wall + roof valley step (`x=25..26, y=15..24`)
    cv_d2.rect(25, 15, 26, 23, pl[2])
    cv_d2.vline(26, 15, 23, tc[6])
    # Projecting oak sill & roof apron shadow (`x=6..26, y=25..27`)
    cv_d2.hline(6, 25, 25, tc[18])
    cv_d2.hline(6, 26, 26, tc[7])
    cv_d2.hline(7, 26, 27, rd[5])

    out.append((
        {"id": "ci_dormer_terracotta_2x2", "name": "전원 여관 테라코타 지붕 도머창 (2칸)", "role": "dormer_34", "w": 2, "h": 2},
        cv_d2.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 4. ci_dormer_terracotta_1w (1x2 = 16x32, role="dormer_34")
    #    Compact 3/4 Terracotta Wing Dormer (`1w`) matching Ref 4's row of cute wing dormers!
    #    Kept inside `x=1..14, y=8..25` -> `is_op=False` in both 16x16 cells!
    # -------------------------------------------------------------------------
    cv_d1 = Canvas(1, 2, pal)
    # Gently pitched terracotta cap (`x=2..13, y=9..14`)
    cv_d1.hline(4, 11, 9, tc[23])
    cv_d1.hline(3, 12, 10, tc[22]); cv_d1.px(12, 10, rd[9])
    cv_d1.hline(2, 13, 11, tc[21]); cv_d1.px(13, 11, rd[7])
    cv_d1.hline(1, 14, 12, tc[19]); cv_d1.px(1, 12, gd[1]); cv_d1.px(14, 12, rd[5])
    cv_d1.hline(1, 14, 13, tc[14])  # oak fascia lip
    # Dark oak horizontal twin-pane attic casement (`x=2..13, y=14..22`) + shaded East cheek (`x=14`)
    cv_d1.rect(2, 14, 13, 22, tc[7])
    cv_d1.vline(2, 14, 22, tc[14])
    cv_d1.rect(3, 15, 12, 21, tc[11])
    fill_warm_amber_glass(cv_d1, 4, 16, 6, 20)
    fill_warm_amber_glass(cv_d1, 9, 16, 11, 20)
    cv_d1.vline(7, 15, 21, tc[14])
    cv_d1.vline(8, 15, 21, tc[7])
    cv_d1.vline(14, 13, 22, tc[5])  # East shadow on roof tiles
    cv_d1.hline(2, 14, 23, tc[17])
    cv_d1.hline(2, 14, 24, rd[5])
    out.append((
        {"id": "ci_dormer_terracotta_1w", "name": "전원 여관 소형 날개지붕 도머창 (1칸)", "role": "dormer_34", "w": 1, "h": 2},
        cv_d1.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 5. ci_addon_roof_ladder_1x4 (1x4 = 16x64, role="prop_addon")
    #    SIGNATURE EXTERIOR WOODEN ROOF-ACCESS LADDER (`1x4 = 16x64px`)!
    #    Leans cleanly up a 4-tile (`64px`) 2-story wing wall right to the terracotta roof eave:
    #    - `x=2..4` & `x=11..13`: Golden-seasoned pine/oak side stiles (`gd[1]`/`tc[23]` sunlit chamfer,
    #      `tc[18]` warm body, `tc[8]` shaded edge)
    #    - `x=14`: Crisp 3/4 diagonal cast shadow onto the sunlit white-plaster wall (`pl[4]` / `tc[6]`)
    #    - `y=0..3`: Curved wrought-iron eave hooks gripping the terracotta roof eave!
    #    - `9` mortised wooden rungs (`y = 6, 13, 20, 27, 34, 41, 48, 55`), each casting a realistic
    #      offset shadow (`y + 3`) on the wall behind (`pl[4]`), leaving `x=0..1` and `x=15` 100% transparent
    #      so every 16x16 cell stays on the `upper` overlay layer while `lower` wall stays 100% intact!
    # -------------------------------------------------------------------------
    cv_ld = Canvas(1, 4, pal)

    # Offset wall cast shadow behind stiles (`x=5` inner-left & `x=14` outer-right across `y=2..62`)
    for y in range(2, 62):
        shd_c = tc[6] if y in (0, 1, 29, 30, 31, 32) or y >= 60 else pl[4]
        cv_ld.px(5, y, shd_c)
        cv_ld.px(14, y, shd_c)

    # 9 horizontal rung shadows cast onto the wall (`y_r + 3`, `x=5..11`)
    rung_ys = (6, 13, 20, 27, 34, 41, 48, 55)
    for ry in rung_ys:
        sh_y = ry + 3
        sh_c = tc[6] if sh_y in (29, 30, 31, 32) else pl[4]
        cv_ld.hline(5, 10, sh_y, sh_c)

    # Left stile (`x=2..4`) & Right stile (`x=11..13`) across `y=1..63`
    for y in range(1, 64):
        grain = (y % 7) == 3
        # Left stile: x=2 sunlit golden lip, x=3 warm golden-ochre face, x=4 inner bevel
        cv_ld.px(2, y, gd[1] if (y % 5 != 0) else tc[23])
        cv_ld.px(3, y, tc[23] if not grain else tc[18])
        cv_ld.px(4, y, tc[14] if not grain else tc[10])
        # Right stile: x=11 sunlit inner lip, x=12 warm golden-ochre face, x=13 shaded outer bevel
        cv_ld.px(11, y, tc[23] if (y % 4 != 0) else gd[1])
        cv_ld.px(12, y, tc[18] if not grain else tc[15])
        cv_ld.px(13, y, tc[9] if not grain else tc[7])

    # Top wrought-iron roof-eave anchor hooks (`y=0..2` at `x=2..4` and `x=11..13`)
    for hx0 in (2, 11):
        cv_ld.hline(hx0, hx0 + 2, 0, gy[8])
        cv_ld.px(hx0, 0, gy[15])
        cv_ld.hline(hx0, hx0 + 2, 1, gy[2])
        cv_ld.px(hx0 + 1, 2, gy[5])

    # Iron-shod ground shoes resting on plinth (`y=62..63`)
    for fx0 in (2, 11):
        cv_ld.hline(fx0, fx0 + 2, 62, gy[5])
        cv_ld.hline(fx0, fx0 + 2, 63, gy[1])

    # 9 sculpted 2px wooden rungs (`x=5..10`) + mortise tenon pegs at `x=3` & `x=12`
    for ry in rung_ys:
        for rx in range(5, 11):
            cv_ld.px(rx, ry, gd[1] if rx in (6, 7, 8) else tc[23])
            cv_ld.px(rx, ry + 1, tc[14] if rx < 9 else tc[10])
        # Dark oak mortise tenon ends inside the stiles
        cv_ld.px(3, ry + 1, tc[10])
        cv_ld.px(12, ry + 1, tc[8])

    out.append((
        {"id": "ci_addon_roof_ladder_1x4", "name": "전원 여관 외벽 목제 지붕 사다리 (1×4)", "role": "prop_addon", "w": 1, "h": 4},
        cv_ld.to_image(),
    ))

    return out


# =============================================================================
# 5. CUSTOM COUNTRY INN WINDOWS & TWIN HANGING SCROLL LAMPS (`4` PARTS)
# =============================================================================


def make_inn_windows_and_lamps(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gd = pal.ramps["gold"]
    gy = pal.ramps["grey"]
    gr = pal.ramps["green"]
    shd = tc[2]  # #22150c crisp 1px wall drop shadow

    # -------------------------------------------------------------------------
    # 1. ci_win_green_flowerbox_2w (2x2 = 32x32, role="window")
    #    Meadow-Green Framed Tall 6-Pane Country Inn Window + Overflowing Flowerbox!
    #    Strictly kept inside `x=6..24` (+1px shadow at `x=25`) so ALL outer `2px` corner posts
    #    (`x=2..4` and `x=27..29`) AND shared `3px` seam posts (`x=30..31/0`) stay 100% intact!
    # -------------------------------------------------------------------------
    cv_wf = Canvas(2, 2, pal)
    # Meadow-green outer wooden frame (`x=7..24, y=4..21`)
    cv_wf.rect(7, 4, 24, 21, gr[2])
    cv_wf.hline(7, 24, 4, gr[5])
    cv_wf.vline(7, 4, 21, gr[5])
    cv_wf.vline(24, 4, 21, gr[0])
    cv_wf.hline(8, 23, 5, gr[3])

    # Warm honey-oak inner sash (`x=9..22, y=6..20`) + golden candlelit 6-pane glass
    cv_wf.rect(9, 6, 22, 20, tc[11])
    fill_warm_amber_glass(cv_wf, 10, 7, 15, 19)
    fill_warm_amber_glass(cv_wf, 16, 7, 21, 19)
    # Center vertical mullion (`x=15..16`) + 2 horizontal muntins (`y=11`, `y=15`)
    cv_wf.vline(15, 6, 20, tc[15])
    cv_wf.vline(16, 6, 20, tc[8])
    cv_wf.hline(9, 22, 11, tc[14])
    cv_wf.hline(9, 22, 15, tc[14])

    # Overflowing wooden flowerbox (`x=6..24, y=20..26`) with marigolds, geraniums & daisies!
    cv_wf.hline(6, 24, 22, tc[21])
    cv_wf.hline(6, 24, 23, tc[15])
    cv_wf.hline(7, 23, 24, tc[10])
    cv_wf.hline(7, 23, 25, tc[6])
    # Lush foliage bed (`y=19..22`)
    for fx in range(6, 25):
        fh = _hash2(fx, 21, 905)
        cv_wf.px(fx, 20, gr[4] if (fh % 2 == 0) else gr[2])
        cv_wf.px(fx, 21, gr[2] if (fh % 3 != 0) else gr[0])
        if fx in (7, 10, 13, 16, 19, 22):
            cv_wf.px(fx, 19, gr[5])
        if fx % 3 == 1:
            cv_wf.px(fx, 22, gr[1])
    # Bright orange/gold/crimson/white blooms (`y=19..21`)
    for fx, fc1, fc2 in ((8, gd[0], tc[22]), (12, rd[2], gd[1]), (16, gy[25], gd[0]), (20, gd[0], rd[12]), (23, tc[22], gd[1])):
        cv_wf.px(fx, 19, fc1)
        cv_wf.px(fx + 1, 20, fc2)

    cv_wf.add_wall_shadow(shd)
    out.append((
        {"id": "ci_win_green_flowerbox_2w", "name": "전원 여관 녹색틀 6분할 화분창 (2칸)", "role": "window", "w": 2, "h": 2},
        cv_wf.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 2. ci_win_green_shutter_2w (2x2 = 32x32, role="window")
    #    Meadow-Green Framed Golden-Tan Louvered Wooden Shutters (`2w`) from Reference Image 4!
    #    Kept inside `x=6..24` (+1px shadow at `x=25`) -> zero post collision!
    # -------------------------------------------------------------------------
    cv_ws = Canvas(2, 2, pal)
    cv_ws.rect(6, 5, 24, 22, gr[2])
    cv_ws.hline(6, 24, 5, gr[5])
    cv_ws.vline(6, 5, 22, gr[5])
    cv_ws.vline(24, 5, 22, gr[0])

    # Twin closed golden-tan louvered wooden shutters (`x=8..14` & `x=16..22, y=7..20`)
    cv_ws.rect(8, 7, 22, 20, tc[8])
    for sx0, is_l in ((8, True), (16, False)):
        cv_ws.rect(sx0, 7, sx0 + 6, 20, tc[18] if is_l else tc[15])
        for ly in range(8, 20, 2):
            cv_ws.hline(sx0 + 1, sx0 + 5, ly, tc[23] if is_l else tc[18])
            cv_ws.hline(sx0 + 1, sx0 + 5, ly + 1, tc[10] if is_l else tc[8])
    cv_ws.vline(15, 7, 20, tc[5])  # center shutter seam
    # Wrought-iron hinges & center latch bar
    for hy in (9, 18):
        cv_ws.hline(8, 9, hy, gy[1])
        cv_ws.hline(21, 22, hy, gy[1])
    cv_ws.hline(13, 17, 13, gy[2])
    # Projecting wooden sill (`x=6..24, y=22..23`)
    cv_ws.hline(6, 24, 22, tc[21])
    cv_ws.hline(6, 24, 23, tc[8])

    cv_ws.add_wall_shadow(shd)
    out.append((
        {"id": "ci_win_green_shutter_2w", "name": "전원 여관 녹색틀 목조 갤러리 덧창 (2칸)", "role": "window", "w": 2, "h": 2},
        cv_ws.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 3. ci_win_green_1w (1x2 = 16x32, role="window")
    #    Compact Meadow-Green 4-Pane Square Cottage Window (`1w`)!
    #    Art strictly at `x=5..12, y=6..17` (+1px shadow at `x=13, y=18`) -> clears left corner post (`x=2..4`),
    #    right seam post (`x=14..15`), 2F mid-rail (`y=22..23`), AND 1F curved corner brace (`y=20..27`)!
    # -------------------------------------------------------------------------
    cv_w1 = Canvas(1, 2, pal)
    cv_w1.rect(5, 6, 12, 16, gr[2])
    cv_w1.hline(5, 12, 6, gr[5])
    cv_w1.vline(5, 6, 16, gr[5])
    cv_w1.vline(12, 6, 16, gr[0])
    # Inner oak sash + 4-pane warm amber glow (`x=6..11, y=7..15`)
    cv_w1.rect(6, 7, 11, 15, tc[11])
    fill_warm_amber_glass(cv_w1, 7, 8, 10, 14)
    cv_w1.vline(8, 7, 15, tc[14])
    cv_w1.vline(9, 7, 15, tc[8])
    cv_w1.hline(6, 11, 11, tc[13])
    # Green/oak sill (`x=5..12, y=17`)
    cv_w1.hline(5, 12, 17, gr[4])
    cv_w1.add_wall_shadow(shd)
    out.append((
        {"id": "ci_win_green_1w", "name": "전원 여관 녹색틀 4분할 소형창 (1칸)", "role": "window", "w": 1, "h": 2},
        cv_w1.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 4. ci_addon_twin_lamp_1w (1x2 = 16x32, role="prop_addon")
    #    Ornate Wrought-Iron Scroll Bracket + Twin Hanging Bell Lamps (`1w`)!
    #    Centered at `cx=7`, `y=5..16` (`x=2..12`, +1px shadow at `x=13`) -> zero seam-post collision!
    # -------------------------------------------------------------------------
    cv_lp = Canvas(1, 2, pal)
    paint_Twin_Scroll_Lamp_Motif(cv_lp, 7, 5, cast_on_plaster=False)
    cv_lp.add_wall_shadow(shd)
    out.append((
        {"id": "ci_addon_twin_lamp_1w", "name": "전원 여관 연철 스크롤 쌍걸이 등불 (1칸)", "role": "prop_addon", "w": 1, "h": 2},
        cv_lp.to_image(),
    ))

    return out


# =============================================================================
# 6. TWO DISTINCT STORYBOOK COUNTRY INN / BAKERY RECIPES (2-LAYER RPG MAKER)
# =============================================================================


def build_two_archetype_recipes() -> list[BuildingRecipe]:
    """Build `house_01_storybook_inn` (16w×9h) and `house_02_bakery_ladder_annex` (10w×9h) with ZERO overlap."""
    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # Build 1: `house_01_storybook_inn` (16w x 9h = 256 x 144 px)
    # - Broad 6w (`x=5..10`) forward-stepping sunlit white-plaster & warm-timber central gable
    #   crowned by rooster weathervane (`x=7..8, y=0..1`) + hearth chimney (`x=5..6, y=0..1`)
    # - Attic triplet flowerbox windows + twin scroll lamps inside pediment (`y=2..4`)
    # - Twin flanking terracotta dormered wings (`x=0..4` & `x=11..15`, roof `y=1..3`, walls `y=4..7`)
    # - Exterior wooden roof-access ladder (`1x4`) leaning up Right Wing (`x=12, y=4..7`) right to roof eave!
    # - Central 2x2 tavern double door (`x=7..8, y=7..8`) + Right Wing 1x2 oak side door (`x=14, y=6..7`)!
    # -------------------------------------------------------------------------
    roof_mids_16 = [
        "ci_roof_hip_mA", "ci_roof_hip_mB", "ci_roof_hip_mA", "ci_roof_hip_mB",
        "ci_roof_hip_mA", "ci_roof_hip_mB", "ci_roof_hip_mA", "ci_roof_hip_mB",
        "ci_roof_hip_mA", "ci_roof_hip_mB", "ci_roof_hip_mA", "ci_roof_hip_mB",
    ]
    st1: list[dict[str, Any]] = [
        # 1) Continuous 16w Terracotta 3/4 Hip Roof (`y=1..3`) + Wing Dormers
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 16,
            "left": "ci_roof_hip_l",
            "mids": roof_mids_16,
            "right": "ci_roof_hip_r",
        },
        {"part": "ci_dormer_terracotta_2x2", "x": 2, "y": 1},
        {"part": "ci_dormer_terracotta_1w", "x": 11, "y": 1},
        {"part": "ci_dormer_terracotta_1w", "x": 13, "y": 1},

        # 2) Left Wing 2F + 1F Sunlit White-Plaster Walls (`x=0..5, y=4..7`; `x=5` tucks behind central gable!)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_mA",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_mA",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
        {"part": "ci_addon_twin_lamp_1w", "x": 3, "y": 4},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 6},
        {"part": "ci_win_green_1w", "x": 3, "y": 6},

        # 3) Right Wing 2F + 1F Walls (`x=10..15, y=4..7`) + 1x4 Roof Ladder + Shutters + Side Oak Door!
        {
            "macro": "wall_span",
            "x": 10,
            "y": 4,
            "w": 6,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {
            "macro": "wall_span",
            "x": 10,
            "y": 6,
            "w": 6,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_1w", "x": 11, "y": 4},
        {"part": "ci_addon_roof_ladder_1x4", "x": 12, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 13, "y": 4},
        {"part": "addon_lantern_lit", "x": 13, "y": 6},
        {"part": "cavity_single_1x2", "x": 14, "y": 6},

        # 4) Broad 6w Forward-Stepping Central Front Gable Pavilion (`x=5..10, y=0..8`, 1 tile south!)
        {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 0},
        {"part": "ci_gable_valley_6w", "x": 5, "y": 1},
        {"part": "ci_crown_weathervane_2x2", "x": 7, "y": 0},
        {"part": "ci_gable_front_6w", "x": 5, "y": 2},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 5,
            "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 5, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 7,
            "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_1w", "x": 5, "y": 7},
        {"part": "ci_addon_twin_lamp_1w", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "ci_addon_twin_lamp_1w", "x": 9, "y": 7},
    ]

    recipes.append(
        BuildingRecipe(
            id="house_01_storybook_inn",
            name="대형 앞박공 동화풍 전원 여관 · 외벽 사다리 (16w)",
            style="country_inn_ladder",
            archetype="storybook_country_inn",
            mood="sunlit_storybook_warm",
            width=16,
            height=9,
            stamps=tuple(st1),
            door_events=(
                DoorEventSpec(
                    x=7,
                    y=7,
                    w=2,
                    h=2,
                    cavity_part="cavity_double_2x2",
                    door_strip="door_tavern_double_strip",
                    door_closed_part="door_tavern_double_f0",
                ),
                DoorEventSpec(
                    x=14,
                    y=6,
                    w=1,
                    h=2,
                    cavity_part="cavity_single_1x2",
                    door_strip="door_oak_single_strip",
                    door_closed_part="door_oak_single_f0",
                ),
            ),
            door={"dx": 7, "dy": 8, "w": 2, "h": 1},
            tags=("09_country_inn_ladder", "layered-2l", "broad-6w-gable", "roof-ladder", "weathervane", "dormers"),
            params={"w": 16, "h": 9, "central_gable_w": 6, "ladder": "1x4", "doors": 2},
        )
    )

    # -------------------------------------------------------------------------
    # Build 2: `house_02_bakery_ladder_annex` (10w x 10h = 160 x 160 px)
    # - Left 6w (`x=0..5`) cozy broad-gable village bakery (`y=0..9`) with rooster weathervane,
    #   attic triplet flowerbox windows, oak jetty cornice (`tc_band_oak_*`), striped bakery
    #   shop-awning window, and arched oak-and-iron doorway!
    # - Right 4w (`x=6..9`, tucked at `x=5`) genuinely lower terracotta-roofed side annex
    #   (`y=3..5` roof whose `y_px=54` ridge meets the 6w gable's outer East eave to the exact pixel!,
    #   plus brick bread-oven chimney & 1w dormer, and `y=6..9` 4-tile wall) with exterior `1x4`
    #   wooden roof ladder (`x=6, y=6..9`), green louvered wooden shutters (`x=7..8, y=6..7`),
    #   lantern (`x=7, y=8..9`), and its own side oak single door (`x=8, y=8..9`)!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        # 1) Right Stepped Lower Terracotta Side Annex (`x=5..9, y=2..9`; `y=3` ridge meets 6w gable at y_px=54!)
        {"part": "ci_roof_hip_mA", "x": 5, "y": 3},
        {"part": "ci_roof_hip_mB", "x": 6, "y": 3},
        {"part": "ci_roof_hip_mA", "x": 7, "y": 3},
        {"part": "ci_roof_hip_r", "x": 8, "y": 3},
        {"part": "ci_dormer_terracotta_1w", "x": 7, "y": 3},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 6,
            "w": 5,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {
            "macro": "wall_span",
            "x": 5,
            "y": 8,
            "w": 5,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_addon_roof_ladder_1x4", "x": 6, "y": 6},
        {"part": "ci_win_green_shutter_2w", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 8},
        {"part": "cavity_single_1x2", "x": 8, "y": 8},

        # 2) Left Main 6w Broad-Gable Village Bakery (`x=0..5, y=0..9`) + Shared Oak Cornice Band (`y=7`)
        {"part": "ci_gable_valley_6w", "x": 0, "y": 1},
        {"part": "ci_crown_weathervane_2x2", "x": 2, "y": 0},
        {"part": "ci_gable_front_6w", "x": 0, "y": 2},
        {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
    ]

    recipes.append(
        BuildingRecipe(
            id="house_02_bakery_ladder_annex",
            name="넓은 앞박공 마을 빵집 · 우측 사다리 별채 (10w)",
            style="country_inn_ladder",
            archetype="bakery_ladder_annex",
            mood="cozy_bakery_warm",
            width=10,
            height=10,
            stamps=tuple(st2),
            door_events=(
                DoorEventSpec(
                    x=3,
                    y=8,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
                DoorEventSpec(
                    x=8,
                    y=8,
                    w=1,
                    h=2,
                    cavity_part="cavity_single_1x2",
                    door_strip="door_oak_single_strip",
                    door_closed_part="door_oak_single_f0",
                ),
            ),
            door={"dx": 3, "dy": 9, "w": 2, "h": 1},
            tags=("09_country_inn_ladder", "layered-2l", "bakery", "broad-6w-gable", "side-annex", "roof-ladder"),
            params={"w": 10, "h": 10, "gable_w": 6, "annex_w": 4, "ladder": "1x4", "doors": 2},
        )
    )

    return recipes


# =============================================================================
# 7. GRASS + HERO SCENE RENDERING, ANIMATED GIF & 2X QA SHOWCASE SHEET
# =============================================================================


def make_grass_canvas(w_px: int, h_px: int, grass_tile: Image.Image) -> Image.Image:
    bg = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 255))
    tw, th = grass_tile.size
    for y in range(0, h_px, th):
        for x in range(0, w_px, tw):
            bg.paste(grass_tile, (x, y))
    return bg


def render_house_with_hero(
    compiled: CompiledLayeredBuilding,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    door_overrides: dict[int, Image.Image | None] | None = None,
    closed_parts_map: dict[str, Image.Image] | None = None,
) -> Image.Image:
    """Render compiled 2-layer building (`lower` + `upper` + separate door events) on Beodeul grass + 24x32 hero."""
    pad_x = 16
    pad_top = 12
    pad_bot = 28
    bw, bh = compiled.cavity_image.size
    scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)

    # Layer 1 (lower intact wall/roof) + Layer 2 (upper windows/cavities/ladder/weathervane/dormers)
    scene.alpha_composite(compiled.lower_image, (pad_x, pad_top))
    scene.alpha_composite(compiled.upper_image, (pad_x, pad_top))

    # Event Layer: separate 4-frame animated door overlays over dark doorway cavities
    if door_overrides is None:
        scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)
        scene.alpha_composite(compiled.closed_door_image, (pad_x, pad_top))
    else:
        for idx, dev in enumerate(compiled.recipe.door_events):
            if idx in door_overrides:
                d_im = door_overrides[idx]
                if d_im is not None:
                    scene.alpha_composite(d_im, (pad_x + dev.x * TILE_SIZE, pad_top + dev.y * TILE_SIZE))
            elif closed_parts_map is not None:
                c_im = closed_parts_map.get(dev.door_closed_part)
                if c_im is not None:
                    scene.alpha_composite(c_im, (pad_x + dev.x * TILE_SIZE, pad_top + dev.y * TILE_SIZE))

    # Place 24x32 hero naturally beside the primary doorway threshold on grass (zero door occlusion!)
    dev0 = compiled.recipe.door_events[0]
    door_right_px = pad_x + (dev0.x + dev0.w) * TILE_SIZE
    hx = min(scene.width - hero_im.width - 8, door_right_px + 4)
    hy = pad_top + (dev0.y + dev0.h) * TILE_SIZE - hero_im.height + 14
    scene.alpha_composite(hero_im, (hx, hy))
    return scene


def build_anim_house_01_gif(
    compiled_h1: CompiledLayeredBuilding,
    tavern_strip: Image.Image,
    oak_single_strip: Image.Image,
    closed_parts_map: dict[str, Image.Image],
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Create 2x nearest-neighbor animated door GIF of `house_01_storybook_inn` with 24x32 hero."""
    seq: list[tuple[int | None, int]] = [
        (0, 520),
        (1, 140),
        (2, 140),
        (3, 240),
        (None, 420),  # wide-open dark doorway cavity!
        (3, 140),
        (2, 140),
        (1, 140),
    ]
    frames_2x: list[Image.Image] = []
    durations: list[int] = []

    for fi, dur in seq:
        if fi is None:
            d0 = None
            d1 = None
        else:
            d0 = tavern_strip.crop((fi * 32, 0, (fi + 1) * 32, 32))
            d1 = oak_single_strip.crop((fi * 16, 0, (fi + 1) * 16, 32))
        f1x = render_house_with_hero(
            compiled_h1,
            grass_tile,
            hero_im,
            door_overrides={0: d0, 1: d1},
            closed_parts_map=closed_parts_map,
        )
        f2x = f1x.resize((f1x.width * 2, f1x.height * 2), Image.Resampling.NEAREST).convert("RGB")
        frames_2x.append(f2x)
        durations.append(dur)

    frames_2x[0].save(
        out_gif,
        save_all=True,
        append_images=frames_2x[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_qa_font(size: int = 13) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for fp in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_qa_showcase(
    house_renders: list[tuple[str, str, Image.Image]],
    part_map: dict[str, Image.Image],
    out_png: Path,
) -> None:
    """Render 2x nearest-neighbor `qa_showcase.png` displaying both builds + signature modular parts."""
    scale = 2
    bg_col = (18, 22, 29, 255)
    card_bg = (28, 35, 46, 255)
    border_col = (64, 80, 102, 255)

    h1_z = house_renders[0][2].resize(
        (house_renders[0][2].width * scale, house_renders[0][2].height * scale), Image.Resampling.NEAREST
    )
    h2_z = house_renders[1][2].resize(
        (house_renders[1][2].width * scale, house_renders[1][2].height * scale), Image.Resampling.NEAREST
    )

    font = _load_qa_font(12)
    title_font = _load_qa_font(14)

    c1_w = h1_z.width + 32
    c2_w = max(h2_z.width + 32, 496)
    sheet_w = max(1196, 24 + c1_w + 16 + c2_w + 24)
    c_h = max(h1_z.height, h2_z.height) + 46
    sheet_h = 44 + c_h + 18 + 236 + 20
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (24, 14),
        "ARCHETYPE 09: COUNTRY INN LADDER — 2x SHOWCASE & SIGNATURE MODULAR PARTS (pv=0, av=0, #000=0)",
        fill=(246, 224, 162, 255),
        font=title_font,
    )

    # Top row: House 01 (16w Storybook Inn) & House 02 (10w Bakery + Right Lower Annex & Ladder)
    y_top = 44
    x1 = 24
    draw.rectangle([x1, y_top, x1 + c1_w, y_top + c_h], fill=card_bg, outline=border_col)
    sheet.alpha_composite(h1_z, (x1 + (c1_w - h1_z.width) // 2, y_top + 10))
    draw.text(
        (x1 + 14, y_top + c_h - 24),
        f"{house_renders[0][0]}  |  {house_renders[0][1]}",
        fill=(226, 234, 245, 255),
        font=font,
    )

    x2 = x1 + c1_w + 16
    c2_w_actual = sheet_w - x2 - 24
    draw.rectangle([x2, y_top, x2 + c2_w_actual, y_top + c_h], fill=card_bg, outline=border_col)
    sheet.alpha_composite(h2_z, (x2 + (c2_w_actual - h2_z.width) // 2, y_top + 10))
    draw.text(
        (x2 + 14, y_top + c_h - 24),
        f"{house_renders[1][0]}  |  {house_renders[1][1]}",
        fill=(226, 234, 245, 255),
        font=font,
    )

    # Bottom row: 2x zoomed signature parts with centered auto-sized label cards (zero text clipping!)
    y_parts = y_top + c_h + 18
    draw.rectangle([24, y_parts, sheet_w - 24, sheet_h - 18], fill=card_bg, outline=border_col)
    draw.text(
        (36, y_parts + 8),
        "SIGNATURE 16px-GRID MODULAR PARTS (2x Nearest-Neighbor): Broad 6w Gable + Weathervane | 1x4 Roof Ladder | Dormers | Green Windows & Twin Scroll Lamps",
        fill=(210, 224, 242, 255),
        font=font,
    )

    def paste_part_2x(im: Image.Image, px_x: int, px_y: int, lbl: str) -> int:
        z = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        tb = draw.textbbox((0, 0), lbl, font=font)
        tw_lbl = tb[2] - tb[0]
        box_w = max(z.width + 14, tw_lbl + 14)
        draw.rectangle(
            [px_x, px_y - 4, px_x + box_w, px_y + z.height + 22],
            fill=(22, 27, 36, 255),
            outline=(52, 65, 84, 255),
        )
        sheet.alpha_composite(z, (px_x + (box_w - z.width) // 2, px_y))
        draw.text((px_x + (box_w - tw_lbl) // 2, px_y + z.height + 4), lbl, fill=(205, 216, 232, 255), font=font)
        return px_x + box_w + 10

    cur_x = 36
    py = y_parts + 34

    # 1) Assembled 6w Broad Gable + Weathervane (`6x5 = 96x80`)
    gable_demo = Image.new("RGBA", (96, 80), (0, 0, 0, 0))
    gable_demo.alpha_composite(part_map["ci_gable_valley_6w"], (0, 16))
    gable_demo.alpha_composite(part_map["ci_crown_weathervane_2x2"], (32, 0))
    gable_demo.alpha_composite(part_map["ci_gable_front_6w"], (0, 32))
    cur_x = paste_part_2x(gable_demo, cur_x, py, "6w Gable + Vane")

    # 2) 1x4 Wooden Roof Ladder mounted on 2F+1F Plaster Wall + Raw 1x4 Ladder
    ladder_mounted = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    ladder_mounted.alpha_composite(part_map["ci_wall_plaster2f_mB"], (0, 0))
    ladder_mounted.alpha_composite(part_map["ci_wall_plaster2f_mA"], (16, 0))
    ladder_mounted.alpha_composite(part_map["ci_wall_plaster1f_mB"], (0, 32))
    ladder_mounted.alpha_composite(part_map["ci_wall_plaster1f_mA"], (16, 32))
    ladder_mounted.alpha_composite(part_map["ci_win_green_1w"], (0, 0))
    ladder_mounted.alpha_composite(part_map["ci_addon_roof_ladder_1x4"], (16, 0))
    cur_x = paste_part_2x(ladder_mounted, cur_x, py, "ladder + wall")
    cur_x = paste_part_2x(part_map["ci_addon_roof_ladder_1x4"], cur_x, py, "ladder_1x4")

    # 3) Weathervane, Chimney, 2w & 1w Dormers
    cur_x = paste_part_2x(part_map["ci_crown_weathervane_2x2"], cur_x, py, "weathervane")
    cur_x = paste_part_2x(part_map["ci_chimney_hearth_2x2"], cur_x, py, "chimney")
    cur_x = paste_part_2x(part_map["ci_dormer_terracotta_2x2"], cur_x, py, "dormer_2w")
    cur_x = paste_part_2x(part_map["ci_dormer_terracotta_1w"], cur_x, py, "dormer_1w")

    # 4) Custom Windows & Twin Hanging Lamp mounted on sunlit plaster wall
    for wid, wlbl in (
        ("ci_win_green_flowerbox_2w", "flowerbox_2w"),
        ("ci_win_green_shutter_2w", "shutter_2w"),
        ("ci_win_green_1w", "green_1w"),
        ("ci_addon_twin_lamp_1w", "twin_lamp"),
    ):
        wim = part_map[wid]
        w_demo = Image.new("RGBA", wim.size, (0, 0, 0, 0))
        for tx in range(wim.width // 16):
            w_demo.alpha_composite(part_map["ci_wall_plaster2f_mA"], (tx * 16, 0))
        w_demo.alpha_composite(wim, (0, 0))
        cur_x = paste_part_2x(w_demo, cur_x, py, wlbl)

    sheet.save(out_png)


# =============================================================================
# 8. MAIN EXECUTION & STRICT PROGRAMMATIC VERIFICATION
# =============================================================================


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_roof_parts(pal))
    authored.extend(make_broad_gable_parts(pal))
    authored.extend(make_plaster_timber_walls(pal))
    authored.extend(make_crowns_dormers_and_ladder(pal))
    authored.extend(make_inn_windows_and_lamps(pal))

    part_defs: list[dict[str, Any]] = []
    part_map: dict[str, Image.Image] = {}
    for pdef, im in authored:
        pid = pdef["id"]
        fname = f"{pid}.png"
        pdef_full = {**pdef, "file": fname}
        im.save(PARTS_OUT / fname)
        part_defs.append(pdef_full)
        part_map[pid] = im

    # Assert 100% opacity on repeatable mid-wall & mid-roof cells where required
    for opaque_pid in (
        "ci_wall_plaster2f_mA",
        "ci_wall_plaster2f_mB",
        "ci_wall_plaster1f_mA",
        "ci_wall_plaster1f_mB",
    ):
        arr_op = np.asarray(part_map[opaque_pid])
        assert bool((arr_op[:, :, 3] == 255).all()), f"{opaque_pid} must be 100% opaque"

    # Run all programmatic role & palette gates (`pv=0`, `av=0`, `#000000=0`, `dark0 <= 0.28`, P1-P9)
    gate_errs, _gate_warns = verify_parts_collection(part_defs, PARTS_OUT, pal)
    pv_errors = 0
    max_dark0 = 0.0
    for pdef in part_defs:
        rep = verify_part_image(PARTS_OUT / pdef["file"], pal, max_interior_dark0_ratio=0.28)
        pv_errors += rep.palette_violations
        max_dark0 = max(max_dark0, rep.interior_dark0_ratio)
        if not rep.ok:
            gate_errs.extend(f"{pdef['id']}: {e}" for e in rep.errors)

    if gate_errs:
        raise RuntimeError("Part gate failures:\n  - " + "\n  - ".join(gate_errs))

    # Register local parts + shared v2/v1 parts into LayeredBuildingCompiler
    local_kit_path = OUT_DIR / "_arch_kit.json"
    local_kit_path.write_text(
        json.dumps({"id": "09_country_inn_ladder", "partsDir": "parts", "parts": part_defs}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    compiler = LayeredBuildingCompiler(local_kit_path)
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = SHARED_PARTS_V2 / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)
    for b_id, b_role in (
        ("tc_band_oak_l", "band_left"),
        ("tc_band_oak_m", "band_mid"),
        ("tc_band_oak_r", "band_right"),
    ):
        bfp = SHARED_PARTS_V1 / f"{b_id}.png"
        if bfp.is_file():
            compiler._register_part(b_id, {"id": b_id, "role": b_role, "w": 1, "h": 1, "file": f"{b_id}.png"}, bfp)
    local_kit_path.unlink(missing_ok=True)

    # Compile both buildings into true 2-Layer RPG Maker tiles
    recipes = build_two_archetype_recipes()
    atlas = LayeredTileAtlas()
    compiled_list: list[CompiledLayeredBuilding] = []
    overlap_errors = 0

    for rec in recipes:
        ov_errs = compiler.verify_no_opening_overlap(rec)
        overlap_errors += len(ov_errs)
        if ov_errs:
            raise RuntimeError("Opening overlap errors:\n  - " + "\n  - ".join(ov_errs))
        comp = compiler.compile_recipe(rec, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{rec.id}: 2-layer diff vs flat = {comp.pixel_diff_vs_flat}"

        for layer_tag, layer_im in (("lower", comp.lower_image), ("upper", comp.upper_image), ("closed", comp.closed_door_image)):
            tmp_v = OUT_DIR / f"_verify_{rec.id}_{layer_tag}.png"
            layer_im.save(tmp_v)
            rep_b = verify_part_image(tmp_v, pal, max_interior_dark0_ratio=0.28)
            tmp_v.unlink(missing_ok=True)
            pv_errors += rep_b.palette_violations
            max_dark0 = max(max_dark0, rep_b.interior_dark0_ratio)
            if not rep_b.ok:
                raise RuntimeError(f"{rec.id} ({layer_tag}) failed palette/dark0 gate: {rep_b.errors}")

        compiled_list.append(comp)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    house_renders: list[tuple[str, str, Image.Image]] = []
    manifest_houses: list[dict[str, Any]] = []

    for comp in compiled_list:
        rec = comp.recipe
        scene_im = render_house_with_hero(comp, grass_tile, hero_im)
        out_house_png = OUT_DIR / f"{rec.id}.png"
        scene_im.save(out_house_png)
        house_renders.append((rec.id, rec.name, scene_im))

        manifest_houses.append(
            {
                "id": rec.id,
                "name": rec.name,
                "archetype": rec.archetype,
                "file": f"{rec.id}.png",
                "widthTiles": rec.width,
                "heightTiles": rec.height,
                "buildingPixelSize": [rec.width * TILE_SIZE, rec.height * TILE_SIZE],
                "scenePixelSize": [scene_im.width, scene_im.height],
                "lowerOnlyCells": comp.lower_only_cells,
                "upperOnlyCells": comp.upper_only_cells,
                "dualLayerCells": comp.dual_layer_cells,
                "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
                "doorEvents": [
                    {
                        "x": d.x,
                        "y": d.y,
                        "w": d.w,
                        "h": d.h,
                        "cavityPart": d.cavity_part,
                        "doorStrip": d.door_strip,
                        "doorClosedPart": d.door_closed_part,
                        "frames": d.frames,
                    }
                    for d in rec.door_events
                ],
            }
        )

    # Build 2x animated door GIF of `house_01_storybook_inn`
    tavern_strip = Image.open(SHARED_PARTS_V2 / "door_tavern_double_strip.png").convert("RGBA")
    oak_single_strip = Image.open(SHARED_PARTS_V2 / "door_oak_single_strip.png").convert("RGBA")
    closed_map = {
        "door_tavern_double_f0": Image.open(SHARED_PARTS_V2 / "door_tavern_double_f0.png").convert("RGBA"),
        "door_oak_single_f0": Image.open(SHARED_PARTS_V2 / "door_oak_single_f0.png").convert("RGBA"),
    }
    build_anim_house_01_gif(
        compiled_list[0],
        tavern_strip,
        oak_single_strip,
        closed_map,
        grass_tile,
        hero_im,
        OUT_DIR / "anim_house_01.gif",
    )

    # Build 2x zoomed `qa_showcase.png`
    build_qa_showcase(house_renders, part_map, OUT_DIR / "qa_showcase.png")

    manifest = {
        "slug": "09_country_inn_ladder",
        "title": "대형 앞박공 전원 여관 · 외벽 사다리",
        "partsCount": len(part_defs),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "maxInteriorDark0Ratio": round(max_dark0, 4),
        "houses": manifest_houses,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[09_country_inn_ladder] OK: parts={len(part_defs)}, "
        f"unique2LayerTiles={atlas.total_tiles}, pv={pv_errors}, "
        f"overlap={overlap_errors}, maxDark0={max_dark0:.4f}"
    )


if __name__ == "__main__":
    main()
