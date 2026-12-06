#!/usr/bin/env python3
"""Style Pack 3: `mossy_cobble` (이끼 낀 거친 석조 · 회반죽 농가/수도원).

Authors all modular 16px-grid RPG Maker 2-layer parts and 4 countryside/chapel house
archetypes strictly locked to `harness/building-gen/palettes/beodeul-city.json` (91 colors):
- `pv=0`, `av=0`, `#000000=0px`, `interior_dark0_ratio <= 0.28` across every part.
- 2F Sun-Baked Cream Stucco Plaster walls (`mc_wall_stucco2f_l/mA/mB/r`) with exposed stone
  corner quoins, climbing green ivy tendrils, and ZERO vertical beam interference.
- 1F Mossy Irregular Fieldstone Rubble walls (`mc_wall_field1f_l/mA/mB/r`) using a 16px-wrapping
  cellular cobble generator so rounded/polygonal stones interlock seamlessly across tile seams.
- Rough Stone Ledge & Moss Band (`mc_band_l/m/r`).
- Rustic Moss-Dappled Ochre/Terracotta 3/4 Hip Roof (`mc_roof_l/mA/mB/r`) + Soaring Stone
  Bell-Tower (`mc_belltower_top_4x4`, `mc_belltower_shaft_4x2`, `mc_belltower_base_4x3`).
- 3 Custom Modular Windows (`mc_win_ivy_lit_2w`, `mc_win_arch_chapel_1w`, `mc_win_cellar_grate_1w`)
  + Climbing Ivy Overlay (`mc_addon_ivy_wall_1x2`) + Country Stone Chimney & Tailored 2px AO Seam.
- 4 Assembled 2-Layer RPG Maker Archetypes + 2x Animated Door GIF + 3x Parts QA + 2x2 Showcase QA.
"""
from __future__ import annotations

import itertools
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
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.gates import verify_part_role_rules
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
KIT_PATH = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "kit.json"
PARTS_V2_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts_v2"

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "modular_styles" / "mossy_cobble"
PARTS_DIR = OUT_DIR / "parts"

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


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel canvas strictly locked to `beodeul-city.json`."""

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
                assert rgb in self.pal.allowed_rgb, f"Color {rgb} outside locked palette"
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
            assert rgb in self.pal.allowed_rgb, f"Color {rgb} outside locked palette"
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def add_drop_shadow(self, shd_rgb: RGB) -> None:
        """Crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x]:
                    continue
                if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                    self.px(x, y, shd_rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# =============================================================================
# ORGANIC SURFACE CRAFT HELPERS (Stucco, Quoins, Cellular Fieldstone, Ivy, Moss)
# =============================================================================


def paint_ivy_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    radius: int = 2,
    *,
    seed: int = 1,
    plaster_shadow: RGB | None = None,
    x_min: int = 0,
    x_max: int | None = None,
) -> None:
    """Paint a sunlit 3/4 top-left lit cluster of climbing ivy leaves (`green[0..6]`)."""
    gr = cv.ramps["green"]
    xb_lim = (cv.w - 1) if x_max is None else x_max
    for dy in range(-radius, radius + 2):
        for dx in range(-radius, radius + 2):
            xx, yy = cx + dx, cy + dy
            if not (x_min <= xx <= xb_lim and 0 <= yy < cv.h):
                continue
            dist = abs(dx) * 0.95 + abs(dy) * 1.05
            h = _hash2(xx, yy, seed)
            if dist <= radius + (0.35 if (h % 3 == 0) else -0.1):
                if dx + dy <= -radius + 1:
                    col = gr[6] if (h % 2 == 0) else gr[5]
                elif dx + dy <= 0:
                    col = gr[4] if (h % 3 != 0) else gr[3]
                elif dx + dy <= radius - 1:
                    col = gr[2] if (h % 2 == 0) else gr[1]
                else:
                    col = gr[0]
                cv.px(xx, yy, col)
            elif plaster_shadow is not None and dx >= 0 and dy >= 0 and dist <= radius + 1.15:
                cur = cv.get_rgb(xx, yy)
                if cur is not None and cur not in gr:
                    cv.px(xx, yy, plaster_shadow)


def paint_sunbaked_stucco(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 10,
    eave_shadow: bool = True,
    weathered_patch: tuple[int, int] | None = None,
) -> None:
    """Paint warm sun-baked Mediterranean/countryside lime-stucco plaster (`plaster[6..12]`).

    - ZERO vertical beams so 1w/2w windows place anywhere without interference.
    - Subtle warm sun-drenched gradient + gentle diagonal trowel marks + optional tiny exposed rubble patch.
    """
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]
    gy = cv.ramps["grey"]

    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            h = _hash2(x, y, seed)
            trowel = (_hash2((x + y) // 2, y // 3, seed + 17) % 19 == 0) and ((x + y) % 4 == 0)
            if eave_shadow and ry == 0:
                col = tc[6] if (x % 4 == 0) else gy[7]
            elif eave_shadow and ry == 1:
                col = pl[3] if (x % 3 == 0) else pl[4]
            elif eave_shadow and ry == 2:
                col = pl[6] if (x % 2 == 0) else pl[7]
            elif y == y1:
                col = pl[6] if (x % 3 == 0) else pl[7]
            elif trowel:
                col = pl[6] if (h & 1) else pl[5]
            elif ry < 11:
                col = pl[12] if (h % 5 in (0, 1)) else (pl[11] if (h % 3 == 0) else pl[10])
            elif ry < 22:
                col = pl[11] if (h % 4 == 0) else (pl[10] if (h % 2 == 0) else pl[9])
            else:
                col = pl[10] if (h % 5 == 0) else (pl[9] if (h % 2 == 0) else pl[8])
            cv.px(x, y, col)

    # Subtle exposed aged stone/brick patch under flaking limewash (calm, low-contrast countryside character)
    if weathered_patch is not None:
        px0, py0 = weathered_patch
        shape = [
            (1, 0, pl[5]), (2, 0, pl[4]), (3, 0, pl[5]),
            (0, 1, pl[4]), (1, 1, tc[17]), (2, 1, tc[15]), (3, 1, pl[3]), (4, 1, pl[5]),
            (1, 2, pl[3]), (2, 2, pl[1]), (3, 2, tc[17]), (4, 2, pl[4]),
            (1, 3, pl[12]), (2, 3, pl[12]), (3, 3, pl[11]),  # sunlit lower plaster lip thickness!
        ]
        for dx, dy, col in shape:
            if x0 <= px0 + dx <= x1 and y0 + 3 <= py0 + dy <= y1 - 1:
                cv.px(px0 + dx, py0 + dy, col)


def paint_stone_quoins(
    cv: Canvas,
    side: str,
    x_edge: int,
    y0: int,
    y1: int,
    *,
    seed: int = 30,
    mossy_bottom: bool = True,
) -> None:
    """Paint exposed rough-dressed long-and-short countryside stone corner quoins."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]
    gr = cv.ramps["green"]

    courses = [0, 5, 11, 16, 22, 27, 32]
    stone_tones = (
        (pl[6], pl[4], pl[1]),
        (gy[19], gy[16], gy[12]),
        (gy[18], pl[5], pl[2]),
        (tc[23], pl[5], pl[1]),
    )

    for ci in range(len(courses) - 1):
        cy0 = y0 + courses[ci]
        cy1 = min(y1, y0 + courses[ci + 1] - 1)
        if cy0 > cy1:
            continue
        qw = 6 if (ci % 2 == 0) else 4
        hi, mid, lo = stone_tones[_hash2(ci, seed, 77) % len(stone_tones)]

        if side == "left":
            xa, xb = x_edge, x_edge + qw - 1
            for y in range(cy0, cy1 + 1):
                for x in range(xa, xb + 1):
                    if x == xa:
                        col = gy[10] if y == cy1 else gy[16]
                    elif y == cy1 and cy1 < y1:
                        col = gr[1] if (mossy_bottom and ci >= 3 and x % 2 == 1) else pl[0]
                    elif x == xb:
                        col = pl[1] if y > cy0 else pl[4]
                    elif y == cy0 or x == xa + 1:
                        col = hi
                    else:
                        col = mid if ((x + y + ci) % 4 != 0) else lo
                    cv.px(x, y, col)
            # Soft plaster lap shadow beside quoin tooth
            for y in range(cy0 + 1, cy1 + 1):
                if xb + 1 < cv.w and cv.get_rgb(xb + 1, y) is not None:
                    cv.px(xb + 1, y, pl[5] if y == cy1 else pl[7])
        else:
            xa, xb = x_edge - qw + 1, x_edge
            for y in range(cy0, cy1 + 1):
                for x in range(xa, xb + 1):
                    if x == xb:
                        col = gy[5] if y == cy1 else gy[6]
                    elif y == cy1 and cy1 < y1:
                        col = gr[0] if (mossy_bottom and ci >= 3 and x % 2 == 0) else gy[9]
                    elif x == xa:
                        col = pl[2]
                    elif y == cy0:
                        col = mid
                    else:
                        col = lo if x >= xb - 1 else mid
                    cv.px(x, y, col)


def paint_mossy_fieldstone_1f(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    variant: str = "mA",
    quoins_left: bool = False,
    quoins_right: bool = False,
    with_plinth: bool = True,
    top_shadow: bool = True,
    wrap_period: int = 16,
) -> None:
    """Paint organic rounded/polygonal fieldstone rubble (`거친 들돌·호박돌 석축`) with mossy crevices.

    Uses a 16px-periodic Voronoi cobble lattice whose seam seeds (`lx in {0, 1, 15}`) are shared
    between `l`, `mA`, `mB`, and `r` so stones cross 16px tile boundaries with ZERO vertical seam!
    """
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]
    gr = cv.ramps["green"]

    plinth_y = (y1 - 3) if with_plinth else (y1 + 1)
    wrap_period_y = 28

    # Shared boundary cobble centers (near x=0/16) guarantee seamless interlocking across l -> mA <-> mB -> r,
    # and 28px Y-torus wrapping guarantees tall 48px tower bases have crisp rounded cobbles (zero vertical stretch)!
    boundary_seeds = [
        (0.2, 2.5, 1.0, 1.25, 0),
        (15.6, 8.0, 1.05, 1.25, 2),
        (0.5, 13.6, 1.0, 1.2, 1),
        (15.4, 19.2, 1.05, 1.25, 3),
        (0.4, 24.8, 1.0, 1.2, 0),
    ]
    interior_mA = [
        (5.5, 2.2, 1.0, 1.25, 1),
        (11.0, 3.0, 1.0, 1.25, 3),
        (4.2, 7.8, 1.05, 1.2, 0),
        (9.8, 8.4, 0.95, 1.2, 4),
        (5.8, 13.4, 0.95, 1.25, 2),
        (11.2, 14.0, 1.05, 1.2, 0),
        (4.6, 19.0, 1.0, 1.25, 4),
        (10.2, 19.5, 1.0, 1.2, 1),
        (5.5, 24.6, 1.0, 1.25, 3),
        (11.0, 25.0, 1.0, 1.25, 2),
    ]
    interior_mB = [
        (5.0, 2.6, 1.0, 1.25, 2),
        (10.8, 2.4, 1.0, 1.25, 0),
        (5.8, 8.0, 0.95, 1.2, 3),
        (11.2, 8.6, 1.05, 1.25, 1),
        (4.5, 13.6, 1.0, 1.2, 4),
        (10.0, 13.3, 1.0, 1.25, 2),
        (5.6, 19.2, 0.95, 1.2, 0),
        (11.0, 18.8, 1.05, 1.25, 2),
        (4.8, 24.8, 1.0, 1.25, 1),
        (10.6, 24.6, 1.0, 1.2, 3),
    ]
    seeds = boundary_seeds + (interior_mB if variant == "mB" else interior_mA)

    # Rich countryside fieldstone color families: (sunlit_hi, main_face, warm_lo, deep_edge)
    families = (
        (gy[19], gy[15], gy[12], gy[9]),    # weathered grey field granite
        (pl[6], pl[4], pl[1], pl[0]),       # warm taupe-sandstone cobble
        (gy[18], pl[5], pl[3], gy[9]),      # rose-taupe river boulder
        (gy[17], gy[14], gy[10], gy[7]),    # cool monastery slate-stone
        (tc[23], pl[5], pl[2], pl[0]),      # sun-warmed sandstone fieldstone
    )

    for y in range(y0, min(y1 + 1, plinth_y)):
        ly_raw = y - y0
        ly = ly_raw % wrap_period_y
        course_band = ly_raw // wrap_period_y
        for x in range(x0, x1 + 1):
            lx = (x + course_band * 5) % wrap_period
            # Find 2 closest Voronoi cobble centers on the (16px x 28px) 2D torus
            d1, d2 = 999.0, 999.0
            best_idx = 0
            best_dx, best_dy = 0.0, 0.0
            for idx, (sx, sy, wx, wy, fam) in enumerate(seeds):
                raw_dx = lx - sx
                if raw_dx > wrap_period * 0.5:
                    raw_dx -= wrap_period
                elif raw_dx < -wrap_period * 0.5:
                    raw_dx += wrap_period
                raw_dy = ly - sy
                if raw_dy > wrap_period_y * 0.5:
                    raw_dy -= wrap_period_y
                elif raw_dy < -wrap_period_y * 0.5:
                    raw_dy += wrap_period_y
                # Slight organic wobble so stone edges look hand-chiseled, not mathematical ellipses
                wob = ((_hash2(x, y, idx + 5) % 5) - 2) * 0.08
                dist = math.hypot(raw_dx * wx, raw_dy * wy) + wob
                if dist < d1:
                    d2 = d1
                    d1 = dist
                    best_idx = idx
                    best_dx, best_dy = raw_dx, raw_dy
                elif dist < d2:
                    d2 = dist

            fam_id = seeds[best_idx][4]
            hi, mid, lo, edge = families[fam_id]
            gap = d2 - d1
            h = _hash2(x, y, 201 if variant == "mB" else 101)

            # Mortar crevice between rounded stones
            if gap < 0.58:
                near_base = ly_raw >= (plinth_y - y0 - 10)
                moss_chance = (
                    (near_base and (h % 3 != 0))
                    or (ly_raw <= 6 and (h % 4 == 0))
                    or (variant == "mB" and 7 <= lx <= 13 and 9 <= ly <= 22 and (h % 2 == 0))
                )
                if moss_chance:
                    col = gr[2] if (best_dy > 0 and h % 3 == 0) else (gr[1] if (h % 2 == 0) else gr[0])
                else:
                    col = gy[8] if (h % 3 == 0) else (pl[0] if (h % 2 == 0) else gy[9])
            else:
                # Rounded 3/4 top-left sunlit boulder shading
                if best_dx + best_dy * 1.25 < -1.15:
                    col = hi
                elif best_dx + best_dy * 1.25 > 1.35 or (gap < 0.95 and (best_dx > 0.4 or best_dy > 0.4)):
                    col = lo if gap >= 0.78 else edge
                else:
                    col = mid if (h % 6 != 0) else lo
            cv.px(x, y, col)

    # Corner boulder quoins on left/right outer edges (supports any height up to 48px+)
    if quoins_left:
        q_courses = [0, 6, 12, 18, 24, 30, 36, 42, 48]
        for ci in range(len(q_courses) - 1):
            qy0 = y0 + q_courses[ci]
            qy1 = min(plinth_y - 1, y0 + q_courses[ci + 1] - 1)
            if qy0 > qy1:
                continue
            qw = 5 if (ci % 2 == 0) else 4
            for y in range(qy0, qy1 + 1):
                for x in range(x0, min(x1, x0 + qw - 1) + 1):
                    if x == x0:
                        cv.px(x, y, gr[1] if (y == qy1 and ci >= 2) else gy[15])
                    elif y == qy1:
                        cv.px(x, y, gr[0] if ci >= 2 else gy[8])
                    elif y == qy0 or x == x0 + 1:
                        cv.px(x, y, gy[19] if ci % 2 == 0 else pl[6])
                    else:
                        cv.px(x, y, gy[15] if ci % 2 == 0 else pl[4])

    if quoins_right:
        q_courses = [0, 6, 12, 18, 24, 30, 36, 42, 48]
        for ci in range(len(q_courses) - 1):
            qy0 = y0 + q_courses[ci]
            qy1 = min(plinth_y - 1, y0 + q_courses[ci + 1] - 1)
            if qy0 > qy1:
                continue
            qw = 5 if (ci % 2 == 0) else 4
            for y in range(qy0, qy1 + 1):
                for x in range(max(x0, x1 - qw + 1), x1 + 1):
                    if x == x1:
                        cv.px(x, y, gy[5])
                    elif y == qy1:
                        cv.px(x, y, gr[0] if ci >= 2 else gy[7])
                    elif y == qy0:
                        cv.px(x, y, gy[16])
                    else:
                        cv.px(x, y, gy[13] if x < x1 - 1 else gy[10])

    # Lush cushion moss tufts (`mB` gets signature cushion tufts, `mA` gets subtle crevice moss)
    if variant == "mB":
        tufts = [(x0 + 4, y0 + 14, 2), (x0 + 10, y0 + 23, 2), (x0 + 9, y0 + 6, 1)]
    else:
        tufts = [(x0 + 6, y0 + 24, 1)]
    for tx, ty, tr in tufts:
        if x0 + 2 <= tx <= x1 - 2 and y0 + 2 <= ty <= plinth_y - 2:
            paint_ivy_cluster(cv, tx, ty, radius=tr, seed=tx * 7 + ty, x_min=x0 + 1, x_max=x1 - 1)

    # Top overhang shadow under stone band / roof eaves
    if top_shadow and (y1 - y0) >= 12:
        for x in range(x0, x1 + 1):
            cv.px(x, y0, gr[0] if (x % 5 == 0) else gy[5])
            if y0 + 1 < plinth_y:
                cv.px(x, y0 + 1, gr[1] if (x % 7 == 0) else gy[8])

    # Grounded dark mossy granite plinth (`y1-3..y1`, `botLum ~ 56 <= 95` -> passes P8 grounded gate!)
    if with_plinth and plinth_y <= y1:
        for x in range(x0, x1 + 1):
            jnt = ((x + 3) % 7 == 0) and (x0 < x < x1)
            moss_lip = ((x + (2 if variant == "mB" else 0)) % 5 in (0, 1)) and (x0 < x < x1)
            cv.px(x, plinth_y, gr[3] if moss_lip else (gy[9] if jnt else gy[15]))
            if plinth_y + 1 <= y1:
                cv.px(x, plinth_y + 1, gr[1] if moss_lip else (gy[5] if jnt else gy[7]))
            if plinth_y + 2 <= y1:
                cv.px(x, plinth_y + 2, gr[0] if (moss_lip and x % 2 == 0) else gy[3])
            if plinth_y + 3 <= y1:
                cv.px(x, plinth_y + 3, gy[1] if (x % 2 == 0) else gy[2])


def paint_mossy_terracotta_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 101,
    moss_patches: list[tuple[int, int, int]] | None = None,
) -> None:
    """Paint sun-weathered ochre/terracotta clay roof shingles with clustered organic moss cushions."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]
    gr = cv.ramps["green"]

    span_h = max(1, y1 - y0)
    upper_ochre = (tc[23], gd[1], tc[22], tc[23], tc[21], tc[22], tc[20], tc[23])
    mid_ochre = (tc[23], tc[21], tc[22], tc[19], tc[20], tc[22], tc[18], tc[21])
    lower_clay = (tc[21], tc[19], tc[17], rd[14], tc[20], tc[18], rd[13], tc[19])
    body_tones = (tc[18], rd[13], tc[16], rd[12], tc[19], rd[14], tc[15], rd[11])
    shd_tones = (tc[8], rd[6], tc[7], rd[5], tc[9], rd[7])

    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // 4
        cy = ry % 4
        stag = 2 if (course % 2 == 1) else 0
        v_frac = ry / span_h

        for x in range(x0, x1 + 1):
            gx = x + stag
            tile_col = gx // 4
            tx = gx % 4
            h = _hash2(tile_col, course, seed)

            if v_frac < 0.30:
                crown = upper_ochre[h % len(upper_ochre)]
            elif v_frac < 0.72:
                crown = mid_ochre[h % len(mid_ochre)]
            else:
                crown = lower_clay[h % len(lower_clay)]
            body = body_tones[(h >> 3) % len(body_tones)]
            overlap = shd_tones[(h >> 6) % len(shd_tones)]

            if cy == 0:
                col = overlap if tx == 0 else crown
            elif cy == 1:
                col = (body if (h & 1) else overlap) if tx == 0 else (crown if tx in (1, 2) else body)
            elif cy == 2:
                col = overlap if tx == 0 else (body if tx in (1, 2) else tc[14])
            else:
                col = (tc[15] if v_frac < 0.5 else rd[11]) if tx in (1, 2) else overlap
            cv.px(x, y, col)

    # Organic multi-pixel moss cushions hugging shingle overlaps (3-tone sunlit chartreuse -> deep moss)
    for mx, my, mr in (moss_patches or ()):
        for dy in range(-mr, mr + 2):
            for dx in range(-mr - 1, mr + 2):
                xx, yy = mx + dx, my + dy
                if not (x0 <= xx <= x1 and y0 <= yy <= y1):
                    continue
                d = abs(dx) * 0.78 + abs(dy) * 1.15
                h = _hash2(xx, yy, seed + 55)
                if d <= mr + (0.35 if (h % 3 == 0) else -0.1):
                    if dy < 0 or (dy == 0 and dx <= 0):
                        col = gr[6] if (h % 3 == 0) else gr[5]
                    elif dy == 0:
                        col = gr[4] if (h % 2 == 0) else gr[3]
                    elif dy == 1:
                        col = gr[2] if (h % 2 == 0) else gr[1]
                    else:
                        col = gr[0]
                    cv.px(xx, yy, col)


def paint_mossy_ridge_and_eaves(
    cv: Canvas,
    x0: int,
    x1: int,
    *,
    ridge_y: int = 6,
    eave_y: int = 44,
    mossy: bool = False,
) -> None:
    """Sculpted ochre/terracotta ridge roll (`y=6..8`) + mossy rough-stone/oak dentil eaves (`y=44..47`)."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gy = cv.ramps["grey"]
    gd = cv.ramps["gold"]
    gr = cv.ramps["green"]

    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        moss_r = mossy and (x % 8 in (2, 3, 4))
        cv.px(x, ridge_y, gr[1] if moss_r else (tc[11] if joint else tc[8]))
        if moss_r:
            cv.px(x, ridge_y + 1, gr[5] if (x % 2 == 0) else gr[3])
        elif joint:
            cv.px(x, ridge_y + 1, tc[19])
        else:
            cv.px(x, ridge_y + 1, gd[1] if (x % 8 in (1, 2)) else tc[23])
        cv.px(x, ridge_y + 2, gr[0] if moss_r else (rd[6] if joint else tc[14]))

    for x in range(x0, x1 + 1):
        moss_e = mossy and (x % 8 in (4, 5, 6))
        cv.px(x, eave_y, gr[3] if moss_e else (tc[16] if (x % 4 in (1, 2)) else tc[8]))
        cv.px(x, eave_y + 1, gr[0] if moss_e else (tc[8] if (x % 4 in (1, 2)) else tc[5]))
        dentil = (x % 4) in (1, 2)
        cv.px(x, eave_y + 2, gy[16] if dentil else gy[8])
        cv.px(x, eave_y + 3, gr[0] if (moss_e and x % 2 == 0) else (tc[6] if (x % 8 == 0) else gy[10]))


# =============================================================================
# AUTHOR ALL `mossy_cobble` MODULAR PARTS
# =============================================================================


def build_all_mossy_cobble_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Path]]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gr = pal.ramps["green"]
    bl = pal.ramps["blue"]
    gd = pal.ramps["gold"]

    authored: list[tuple[dict[str, Any], Path]] = []

    def _save(pdef: dict[str, Any], cv: Canvas) -> None:
        fp = PARTS_DIR / pdef["file"]
        cv.to_image().save(fp)
        authored.append((pdef, fp))

    # -------------------------------------------------------------------------
    # 1. Sun-Baked Cream Stucco Plaster Wall (2F, ZERO vertical beam interference!)
    # -------------------------------------------------------------------------
    # mc_wall_stucco2f_l.png (1x2, exposed stone corner quoins on West edge x=2..7)
    cv = Canvas(1, 2, pal)
    paint_sunbaked_stucco(cv, 2, 0, 15, 31, seed=11)
    paint_stone_quoins(cv, "left", 2, 0, 31, seed=31, mossy_bottom=True)
    _save({"id": "mc_wall_stucco2f_l", "role": "wall_left", "w": 1, "h": 2, "file": "mc_wall_stucco2f_l.png"}, cv)

    # mc_wall_stucco2f_mA.png (1x2, 100% opaque, warm textured plaster + subtle weathered rubble mark)
    cv = Canvas(1, 2, pal)
    paint_sunbaked_stucco(cv, 0, 0, 15, 31, seed=12, weathered_patch=(6, 19))
    _save({"id": "mc_wall_stucco2f_mA", "role": "wall_mid", "w": 1, "h": 2, "file": "mc_wall_stucco2f_mA.png"}, cv)

    # mc_wall_stucco2f_mB.png (1x2, 100% opaque, warm plaster + climbing green ivy tendrils!)
    cv = Canvas(1, 2, pal)
    paint_sunbaked_stucco(cv, 0, 0, 15, 31, seed=13)
    # Woody climbing vine stem + sunlit ivy foliage clusters creeping up from stone ledge
    stem_pts = [
        (7, 31), (7, 30), (6, 29), (6, 28), (6, 27), (7, 26), (8, 25), (8, 24),
        (9, 23), (9, 22), (8, 21), (7, 20), (6, 19), (6, 18), (7, 17), (8, 16),
        (8, 15), (9, 14), (9, 13), (8, 12), (7, 11), (7, 10), (8, 9), (8, 8),
    ]
    for sx, sy in stem_pts:
        cv.px(sx, sy, tc[8])
        if sx + 1 < 16:
            cv.px(sx + 1, sy, pl[5])
    for lx, ly, lr in [(7, 29, 3), (10, 24, 2), (6, 21, 2), (9, 16, 2), (6, 13, 2), (8, 9, 1)]:
        paint_ivy_cluster(cv, lx, ly, radius=lr, seed=lx * 13 + ly, plaster_shadow=pl[5], x_min=0, x_max=15)
    _save({"id": "mc_wall_stucco2f_mB", "role": "wall_mid", "w": 1, "h": 2, "file": "mc_wall_stucco2f_mB.png"}, cv)

    # mc_wall_stucco2f_r.png (1x2, exposed stone corner quoins on East edge x=8..13)
    cv = Canvas(1, 2, pal)
    paint_sunbaked_stucco(cv, 0, 0, 13, 31, seed=14)
    paint_stone_quoins(cv, "right", 13, 0, 31, seed=34, mossy_bottom=True)
    _save({"id": "mc_wall_stucco2f_r", "role": "wall_right", "w": 1, "h": 2, "file": "mc_wall_stucco2f_r.png"}, cv)

    # -------------------------------------------------------------------------
    # 2. Mossy Irregular Fieldstone Rubble Wall (1F, grounded=True)
    # -------------------------------------------------------------------------
    cv = Canvas(1, 2, pal)
    paint_mossy_fieldstone_1f(cv, 2, 0, 15, 31, variant="mA", quoins_left=True, with_plinth=True, top_shadow=True)
    _save({"id": "mc_wall_field1f_l", "role": "wall_left", "w": 1, "h": 2, "grounded": True, "file": "mc_wall_field1f_l.png"}, cv)

    cv = Canvas(1, 2, pal)
    paint_mossy_fieldstone_1f(cv, 0, 0, 15, 31, variant="mA", with_plinth=True, top_shadow=True)
    _save({"id": "mc_wall_field1f_mA", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "file": "mc_wall_field1f_mA.png"}, cv)

    cv = Canvas(1, 2, pal)
    paint_mossy_fieldstone_1f(cv, 0, 0, 15, 31, variant="mB", with_plinth=True, top_shadow=True)
    _save({"id": "mc_wall_field1f_mB", "role": "wall_mid", "w": 1, "h": 2, "grounded": True, "file": "mc_wall_field1f_mB.png"}, cv)

    cv = Canvas(1, 2, pal)
    paint_mossy_fieldstone_1f(cv, 0, 0, 13, 31, variant="mA", quoins_right=True, with_plinth=True, top_shadow=True)
    _save({"id": "mc_wall_field1f_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True, "file": "mc_wall_field1f_r.png"}, cv)

    # -------------------------------------------------------------------------
    # 3. Rough Stone Ledge & Moss Band (1x1 = 16x16)
    # -------------------------------------------------------------------------
    def _paint_mossy_stone_band(cv_b: Canvas, xa: int, xb: int, ledge_xa: int, ledge_xb: int, mode: str) -> None:
        # Upper 4px: base of 2F sun-baked stucco + stone corner quoins on l/r
        paint_sunbaked_stucco(cv_b, xa, 0, xb, 3, seed=51, eave_shadow=False)
        if mode == "left":
            for y in range(0, 4):
                cv_b.px(xa, y, gy[16])
                cv_b.px(xa + 1, y, pl[6])
                cv_b.px(xa + 2, y, pl[4])
                cv_b.px(xa + 3, y, pl[1])
        elif mode == "right":
            for y in range(0, 4):
                cv_b.px(xb - 3, y, pl[2])
                cv_b.px(xb - 2, y, gy[14])
                cv_b.px(xb - 1, y, gy[10])
                cv_b.px(xb, y, gy[6])

        # Middle y=4..9: Rough-hewn stone stringcourse ledge with green moss pads
        for x in range(ledge_xa, ledge_xb + 1):
            joint = (x % 8) == 0 and (ledge_xa < x < ledge_xb)
            moss_pad = (x % 8) in (2, 3, 4)
            cv_b.px(x, 4, gr[5] if moss_pad else (gy[12] if joint else gy[20]))
            cv_b.px(x, 5, gr[3] if moss_pad else (gy[10] if joint else pl[6]))
            cv_b.px(x, 6, gr[1] if (moss_pad and x % 2 == 0) else (gy[9] if joint else gy[16]))
            cv_b.px(x, 7, gr[0] if (moss_pad and x % 8 == 3) else (gy[8] if joint else pl[4]))
            cv_b.px(x, 8, gy[7] if joint else gy[12])
            cv_b.px(x, 9, gy[4] if (x % 4 != 0) else tc[5])
        if mode == "left":
            cv_b.vline(ledge_xa, 4, 9, gy[15])
        elif mode == "right":
            cv_b.vline(ledge_xb, 4, 9, gy[5])

        # Lower y=10..15: Rough stone corbel blocks + mossy shadow into 1F fieldstone
        for x in range(xa, xb + 1):
            corbel = (x % 8) in (2, 3)
            moss_c = (x % 8) in (5, 6)
            cv_b.px(x, 10, gy[14] if corbel else (gr[0] if moss_c else gy[6]))
            cv_b.px(x, 11, pl[4] if corbel else (gr[1] if moss_c else gy[9]))
            cv_b.px(x, 12, gy[11] if corbel else pl[3])
            cv_b.px(x, 13, gy[9] if (x % 6 == 0) else gy[15])
            cv_b.px(x, 14, pl[4] if (x % 5 != 0) else gy[12])
            cv_b.px(x, 15, gr[0] if (x % 7 == 0) else gy[9])
        if mode == "left":
            cv_b.vline(xa, 10, 15, gy[14])
        elif mode == "right":
            cv_b.vline(xb, 10, 15, gy[5])

    cv = Canvas(1, 1, pal)
    _paint_mossy_stone_band(cv, 2, 15, 1, 15, "left")
    _save({"id": "mc_band_l", "role": "band_left", "w": 1, "h": 1, "file": "mc_band_l.png"}, cv)

    cv = Canvas(1, 1, pal)
    _paint_mossy_stone_band(cv, 0, 15, 0, 15, "mid")
    _save({"id": "mc_band_m", "role": "band_mid", "w": 1, "h": 1, "file": "mc_band_m.png"}, cv)

    cv = Canvas(1, 1, pal)
    _paint_mossy_stone_band(cv, 0, 13, 0, 14, "right")
    _save({"id": "mc_band_r", "role": "band_right", "w": 1, "h": 1, "file": "mc_band_r.png"}, cv)

    # -------------------------------------------------------------------------
    # 4. Rustic Moss-Dappled Ochre/Terracotta Roof (mc_roof_l, mA, mB, r)
    # -------------------------------------------------------------------------
    # mc_roof_l (2x3 = 32x48, hip_34, 27px West vertical side eave >= 22px)
    cv_rl = Canvas(2, 3, pal)
    paint_mossy_terracotta_field(
        cv_rl, 0, 9, 31, 43, seed=201,
        moss_patches=[(24, 15, 2), (18, 36, 3), (27, 40, 2)],
    )
    paint_mossy_ridge_and_eaves(cv_rl, 0, 31, ridge_y=6, eave_y=44, mossy=True)
    for y in range(0, 44):
        if y < 6:
            cv_rl.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_edge = int(round((1.0 - (y - 6) / 15.0) * 25))
            if outer_edge > 0:
                cv_rl.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0
        t_rib = (y - 6) / 37.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                cv_rl.px(x, y, gd[1] if (y % 4 == 1) else tc[23])
            elif x == hip_rib + 1:
                cv_rl.px(x, y, tc[21] if (y % 4 != 0) else tc[16])
            elif x == hip_rib + 2 and y >= 8:
                cv_rl.px(x, y, tc[12] if (y % 4 == 0) else rd[12])
            elif x < hip_rib:
                if x == outer_edge:
                    cv_rl.px(x, y, tc[13] if (y % 3 == 2) else tc[22])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_rl.px(x, y, tc[14] if not v_tick else rd[8])
                    elif h_band == 0:
                        cv_rl.px(x, y, gd[1] if (x == outer_edge + 1 and y % 6 == 0) else (tc[23] if not v_tick else tc[21]))
                    else:
                        cv_rl.px(x, y, tc[22] if not v_tick else tc[18])
    # Mossy tuft on lower sunlit West hip corner
    paint_ivy_cluster(cv_rl, 5, 37, radius=2, seed=901, x_min=1, x_max=28)
    cv_rl.vline(0, 44, 47, tc[8])
    _save(
        {
            "id": "mc_roof_l", "role": "roof_left", "w": 2, "h": 3,
            "projection": "hip_34", "minSideEavePx": 22, "file": "mc_roof_l.png",
        },
        cv_rl,
    )

    # mc_roof_mA (1x3 = 16x48, warm sun-weathered ochre/terracotta clay + subtle moss touch)
    cv_rma = Canvas(1, 3, pal)
    paint_mossy_terracotta_field(cv_rma, 0, 9, 15, 43, seed=202, moss_patches=[(10, 39, 1)])
    paint_mossy_ridge_and_eaves(cv_rma, 0, 15, ridge_y=6, eave_y=44, mossy=False)
    _save({"id": "mc_roof_mA", "role": "roof_mid", "w": 1, "h": 3, "file": "mc_roof_mA.png"}, cv_rma)

    # mc_roof_mB (1x3 = 16x48, green moss patches spreading across weathered ochre/terracotta shingles!)
    cv_rmb = Canvas(1, 3, pal)
    paint_mossy_terracotta_field(
        cv_rmb, 0, 9, 15, 43, seed=203,
        moss_patches=[(5, 16, 2), (11, 27, 3), (4, 38, 2)],
    )
    paint_mossy_ridge_and_eaves(cv_rmb, 0, 15, ridge_y=6, eave_y=44, mossy=True)
    _save({"id": "mc_roof_mB", "role": "roof_mid", "w": 1, "h": 3, "file": "mc_roof_mB.png"}, cv_rmb)

    # mc_roof_r (2x3 = 32x48, hip_34, 27px East vertical side eave >= 22px)
    cv_rr = Canvas(2, 3, pal)
    paint_mossy_terracotta_field(
        cv_rr, 0, 9, 31, 43, seed=204,
        moss_patches=[(7, 20, 2), (12, 36, 3), (4, 40, 2)],
    )
    paint_mossy_ridge_and_eaves(cv_rr, 0, 31, ridge_y=6, eave_y=44, mossy=True)
    for y in range(0, 44):
        if y < 6:
            cv_rr.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_inset = int(round((1.0 - (y - 6) / 15.0) * 25))
            x_end = 31 - outer_inset
            if x_end < 31:
                cv_rr.hline(x_end + 1, 31, y, None)
        else:
            x_end = 31
        t_rib = (y - 6) / 37.0
        rib_r = 31 - int(round(26 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(max(0, rib_r - 1), x_end + 1):
            if x == rib_r - 1:
                cv_rr.px(x, y, tc[19] if (y % 4 != 0) else rd[12])
            elif x == rib_r:
                cv_rr.px(x, y, tc[8] if (y % 4 != 0) else rd[5])
            elif x > rib_r:
                if x == x_end:
                    cv_rr.px(x, y, tc[5])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_rr.px(x, y, tc[5] if not v_tick else rd[4])
                    elif h_band == 0:
                        cv_rr.px(x, y, rd[11] if not v_tick else tc[11])
                    else:
                        cv_rr.px(x, y, tc[10] if not v_tick else rd[6])
    paint_ivy_cluster(cv_rr, 25, 36, radius=2, seed=902, x_min=4, x_max=30)
    cv_rr.vline(31, 44, 47, gy[6])
    _save(
        {
            "id": "mc_roof_r", "role": "roof_right", "w": 2, "h": 3,
            "projection": "hip_34", "minSideEavePx": 22, "file": "mc_roof_r.png",
        },
        cv_rr,
    )

    # -------------------------------------------------------------------------
    # 5. Stone Bell-Tower Top, Shaft & Projecting Fieldstone Base
    #    Exact shaft span `x=10..53` (44px) under `x=2..61` (60px) 3/4 hip roof!
    # -------------------------------------------------------------------------
    # mc_belltower_top_4x4.png (4x4 = 64x64, role tower_top, projection pavilion_34)
    cv_bt = Canvas(4, 4, pal)
    # A) Lower stone belfry apron & frieze (`x=10..53`, `y=54..63`)
    paint_mossy_fieldstone_1f(cv_bt, 10, 54, 53, 63, variant="mB", quoins_left=True, quoins_right=True, with_plinth=False, top_shadow=True)

    # B) Open Arched Stone Belfry Chamber (`x=10..53`, `y=28..53`)
    paint_mossy_fieldstone_1f(cv_bt, 10, 28, 53, 53, variant="mA", quoins_left=True, quoins_right=True, with_plinth=False, top_shadow=True)
    # Sculpted arched belfry opening (`x=20..43`, `y=32..49`)
    for y in range(31, 50):
        for x in range(18, 46):
            dx = x - 31.5
            dy = y - 37.0
            in_arch = (y >= 37 and 20 <= x <= 43) or (y < 37 and (dx / 12.0) ** 2 + (dy / 6.2) ** 2 <= 1.0)
            in_ring = (y >= 37 and 18 <= x <= 45) or (y < 37 and (dx / 14.2) ** 2 + (dy / 8.2) ** 2 <= 1.0)
            if in_arch:
                cv_bt.px(x, y, tc[2] if y < 35 else tc[1])
            elif in_ring:
                # Stone arch voussoirs (top-left sunlit, right jamb shaded)
                joint = ((x + y) % 5 == 0)
                if joint:
                    cv_bt.px(x, y, gy[9])
                elif x < 31:
                    cv_bt.px(x, y, gy[20] if y < 36 else pl[6])
                else:
                    cv_bt.px(x, y, gy[13] if y < 36 else gy[10])
    # Heavy oak bell-yoke beam (`x=21..42, y=34..35`) + Gleaming Cast-Bronze Sanctuary Bell (`x=26..37, y=36..46`)
    cv_bt.rect(21, 34, 42, 35, tc[10])
    cv_bt.hline(21, 42, 34, tc[14])
    bell_rows = [
        (36, 29, 34),
        (37, 28, 35),
        (38, 28, 35),
        (39, 27, 36),
        (40, 27, 36),
        (41, 27, 36),
        (42, 26, 37),
        (43, 26, 37),
        (44, 25, 38),
        (45, 24, 39),
    ]
    for by, bx0, bx1 in bell_rows:
        for bx in range(bx0, bx1 + 1):
            rel = (bx - bx0) / max(1, bx1 - bx0)
            if by == 45:
                col = gd[1] if rel < 0.45 else (gd[0] if rel < 0.75 else tc[14])
            elif rel < 0.22:
                col = tc[14]
            elif rel < 0.48:
                col = gd[1] if by in (38, 39, 43) else gd[0]
            elif rel < 0.76:
                col = tc[22] if by < 42 else tc[20]
            else:
                col = tc[11]
            cv_bt.px(bx, by, col)
    # Iron bell clapper tongue at bottom center
    cv_bt.rect(31, 46, 32, 47, gy[16])
    cv_bt.px(31, 46, gy[22])

    # Stone belfry parapet sill (`x=9..54, y=50..53`) + moss cushions on ledge
    cv_bt.hline(9, 54, 50, gy[21])
    cv_bt.hline(9, 54, 51, pl[6])
    cv_bt.hline(9, 54, 52, gy[13])
    cv_bt.hline(10, 53, 53, gy[6])
    paint_ivy_cluster(cv_bt, 16, 50, radius=2, seed=711, x_min=10, x_max=53)
    paint_ivy_cluster(cv_bt, 47, 51, radius=1, seed=712, x_min=10, x_max=53)

    # C) True 3/4 Mossy Ochre/Terracotta 4-Slope Pavilion Belfry Roof (`x=2..61` = 60px wide, `y=3..27`, `16px` vertical side eaves!)
    for y in range(3, 28):
        hw = 1.5 + ((y - 3) / 9.0) * 28.0 if y < 12 else 29.5
        xa, xb = max(2, int(round(31.5 - hw))), min(61, int(round(31.5 + hw)))
        fh_hw = 1.0 + ((y - 3) / 24.0) * 28.5
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        cy_s = (y - 3) % 4
        for x in range(xa, xb + 1):
            if y == 27:
                col = gy[15] if (x % 4 in (1, 2) and x < 46) else gy[6]
            elif y == 26:
                col = tc[14] if (x % 4 in (1, 2) and x < 46) else tc[5]
            elif abs(x - f_lx) <= 1.0:
                col = gd[1] if cy_s == 0 else (tc[23] if cy_s < 3 else tc[16])
            elif abs(x - f_rx) <= 1.0:
                col = tc[17] if cy_s < 2 else rd[6]
            elif x < f_lx:
                pan = (x - xa) % 3
                col = tc[15] if (cy_s == 3 or pan == 0) else (tc[23] if cy_s == 0 else tc[21])
            elif x > f_rx:
                pan = (xb - x) % 3
                col = tc[5] if (cy_s == 3 or pan == 0 or x == xb) else (rd[11] if cy_s == 0 else tc[10])
            else:
                stag = 2 if (((y - 3) // 4) % 2 == 1) else 0
                tx_s = (x + stag) % 4
                if cy_s == 3 or tx_s == 0:
                    col = tc[12] if x < 34 else rd[6]
                elif cy_s == 0:
                    col = gd[1] if (tx_s == 2 and y < 14) else tc[23]
                else:
                    col = tc[21] if x < 34 else tc[18]
            cv_bt.px(x, y, col)
    # Organic moss cushions on the belfry roof + wrought-iron sanctuary cross finial (`y=0..3`)
    paint_ivy_cluster(cv_bt, 21, 19, radius=2, seed=721, x_min=4, x_max=59)
    paint_ivy_cluster(cv_bt, 41, 22, radius=2, seed=722, x_min=4, x_max=59)
    cv_bt.vline(31, 0, 3, gy[2])
    cv_bt.vline(32, 0, 3, gy[12])
    cv_bt.hline(30, 33, 1, gy[16])
    cv_bt.px(31, 0, gd[1])
    _save(
        {
            "id": "mc_belltower_top_4x4", "role": "tower_top", "w": 4, "h": 4,
            "projection": "pavilion_34", "minSideEavePx": 12, "file": "mc_belltower_top_4x4.png",
        },
        cv_bt,
    )

    # mc_belltower_shaft_4x2.png (4x2 = 64x32, role tower_shaft, `x=10..53` sun-baked stucco + quoins + stone band)
    cv_bs = Canvas(4, 2, pal)
    paint_sunbaked_stucco(cv_bs, 10, 0, 53, 25, seed=730, eave_shadow=True, weathered_patch=(38, 14))
    paint_stone_quoins(cv_bs, "left", 10, 0, 25, seed=731, mossy_bottom=True)
    paint_stone_quoins(cv_bs, "right", 53, 0, 25, seed=732, mossy_bottom=True)
    # Warm-lit stone oculus window centered on belfry shaft (`x=26..37, y=6..17`)
    for y in range(5, 19):
        for x in range(25, 39):
            r = math.hypot(x - 31.5, y - 11.5)
            if r <= 3.5:
                cv_bs.px(x, y, gd[1] if r < 1.8 else (gd[0] if r < 2.8 else tc[18]))
            elif r <= 4.6:
                cv_bs.px(x, y, tc[6])
            elif r <= 6.1:
                cv_bs.px(x, y, gy[20] if (x + y < 42) else (pl[5] if (x + y < 45) else gy[9]))
    cv_bs.rect(31, 8, 32, 15, tc[6])
    cv_bs.rect(28, 11, 35, 12, tc[6])
    paint_ivy_cluster(cv_bs, 16, 19, radius=2, seed=733, plaster_shadow=pl[5], x_min=11, x_max=52)
    # Rough mossy stone ledge band across bottom (`x=9..54, y=25..31`)
    cv_bs.hline(9, 54, 25, gy[20])
    cv_bs.hline(9, 54, 26, pl[6])
    cv_bs.hline(9, 54, 27, gy[15])
    cv_bs.hline(9, 54, 28, gy[9])
    cv_bs.hline(10, 53, 29, gy[6])
    cv_bs.hline(10, 53, 30, gy[12])
    cv_bs.hline(10, 53, 31, gy[9])
    paint_ivy_cluster(cv_bs, 23, 26, radius=1, seed=734, x_min=10, x_max=53)
    paint_ivy_cluster(cv_bs, 44, 26, radius=2, seed=735, x_min=10, x_max=53)
    _save({"id": "mc_belltower_shaft_4x2", "role": "tower_shaft", "w": 4, "h": 2, "file": "mc_belltower_shaft_4x2.png"}, cv_bs)

    # mc_belltower_base_4x3.png (4x3 = 64x48, role tower_base, grounded=True, `x=10..53` + arrow slit!)
    cv_bb = Canvas(4, 3, pal)
    paint_mossy_fieldstone_1f(
        cv_bb, 10, 0, 53, 47, variant="mB",
        quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=True,
    )
    # Extra lush moss tufts along damp projecting tower base
    paint_ivy_cluster(cv_bb, 16, 39, radius=2, seed=741, x_min=11, x_max=52)
    paint_ivy_cluster(cv_bb, 46, 40, radius=2, seed=742, x_min=11, x_max=52)
    # Chamfered dressed-stone cross-loophole arrow slit centered at `x=26..37, y=12..34`
    cv_bb.rect(26, 12, 37, 34, gy[13])
    cv_bb.rect(26, 12, 37, 13, gy[7])    # top recessed chamfer
    cv_bb.rect(26, 12, 27, 34, gy[8])    # left recessed chamfer
    cv_bb.rect(36, 14, 37, 34, gy[19])   # right sunlit inner bevel
    cv_bb.rect(26, 33, 37, 34, gy[20])   # bottom sunlit sill bevel
    cv_bb.rect(31, 14, 32, 32, tc[1])    # 2px vertical loophole slit (dark warm interior, zero #000000!)
    cv_bb.rect(28, 20, 35, 22, tc[1])    # horizontal cross-bar of arrow loophole
    cv_bb.vline(38, 13, 35, gy[6])       # 1px right stone drop shadow
    cv_bb.hline(27, 38, 35, gy[6])       # 1px sill drop shadow
    _save(
        {
            "id": "mc_belltower_base_4x3", "role": "tower_base", "w": 4, "h": 3,
            "grounded": True, "file": "mc_belltower_base_4x3.png",
        },
        cv_bb,
    )

    # -------------------------------------------------------------------------
    # 6. 3 Custom Modular Windows + 1 Climbing Ivy Overlay (1px drop shadow, transparent bg)
    # -------------------------------------------------------------------------
    shd = tc[2]  # #22150c crisp warm 1px drop shadow

    # (1) mc_win_ivy_lit_2w.png (2x2 = 32x32, stone-framed cottage window draped in climbing green ivy, warm lit!)
    cv_wi = Canvas(2, 2, pal)
    # Rough warm fieldstone lintel (x=6..25, y=4..6) + side stone jambs (x=7..24, y=7..22)
    cv_wi.rect(6, 4, 25, 6, pl[5])
    cv_wi.hline(6, 25, 4, gy[20])
    cv_wi.hline(6, 25, 6, gy[9])
    cv_wi.px(12, 5, gy[9]); cv_wi.px(19, 5, gy[9])
    cv_wi.rect(7, 7, 24, 22, pl[4])
    cv_wi.vline(7, 7, 22, gy[19])
    cv_wi.vline(24, 7, 22, gy[9])
    for jy in (11, 16, 20):
        cv_wi.hline(7, 9, jy, gy[9])
        cv_wi.hline(22, 24, jy, gy[8])
    # Dark oak casement frame + radial warm candlelight glow (ZERO vertical barcode!)
    cv_wi.rect(9, 7, 22, 21, tc[5])
    cv_wi.rect(10, 8, 21, 20, tc[8])
    for y in range(9, 20):
        for x in range(11, 21):
            d = math.hypot((x - 15.5) / 5.0, (y - 15.0) / 5.5)
            if y == 9:
                col = tc[14] if d > 0.7 else tc[18]
            elif d < 0.42:
                col = gd[1]
            elif d < 0.74:
                col = gd[0] if ((x + y) % 4 != 0) else gd[1]
            elif d < 0.96:
                col = tc[23]
            else:
                col = tc[19]
            cv_wi.px(x, y, col)
    # Oak cross mullions
    cv_wi.rect(15, 8, 16, 20, tc[6]); cv_wi.vline(15, 8, 20, tc[11])
    cv_wi.rect(10, 14, 21, 15, tc[6]); cv_wi.hline(10, 21, 14, tc[11])
    # Projecting rough stone sill + corbel blocks (x=5..26, y=22..25)
    cv_wi.hline(5, 26, 22, gy[21])
    cv_wi.hline(5, 26, 23, pl[5])
    cv_wi.hline(5, 26, 24, gy[9])
    cv_wi.rect(7, 25, 9, 26, gy[7]); cv_wi.rect(22, 25, 24, 26, gy[7])
    # Lush climbing green ivy draped across top-left lintel, left jamb, and right sill!
    for ix, iy, ir in [(7, 5, 2), (11, 4, 2), (15, 5, 1), (6, 9, 2), (6, 14, 2), (7, 19, 1), (23, 22, 2), (25, 18, 1)]:
        paint_ivy_cluster(cv_wi, ix, iy, radius=ir, seed=ix * 11 + iy, x_min=2, x_max=29)
    # Two delicate pale lavender/cream wild blossoms in the ivy
    cv_wi.px(8, 5, bl[7]); cv_wi.px(6, 13, pl[12]); cv_wi.px(23, 21, bl[7])
    cv_wi.add_drop_shadow(shd)
    _save({"id": "mc_win_ivy_lit_2w", "role": "window", "w": 2, "h": 2, "file": "mc_win_ivy_lit_2w.png"}, cv_wi)

    # (2) mc_win_arch_chapel_1w.png (1x2 = 16x32, tall arched chapel leaded window, warm amber/blue tint)
    cv_wc = Canvas(1, 2, pal)
    # Sculpted arched limestone/fieldstone surround (`x=2..13, y=3..24`)
    for y in range(3, 25):
        for x in range(2, 14):
            dx = x - 7.5
            dy = y - 9.0
            in_glass = (y >= 9 and 4 <= x <= 11) or (y < 9 and (dx / 4.2) ** 2 + (dy / 4.8) ** 2 <= 1.0)
            in_stone = (y >= 9 and 2 <= x <= 13) or (y < 9 and (dx / 6.2) ** 2 + (dy / 6.4) ** 2 <= 1.0)
            if in_glass:
                # Upper lancet celestial blue/indigo tint -> lower sanctuary warm amber/gold candle glow!
                if y <= 11:
                    col = bl[7] if (x in (5, 6) and y in (6, 7)) else (bl[5] if y <= 8 else bl[4])
                elif y <= 14:
                    col = bl[2] if ((x + y) % 2 == 0) else tc[19]
                elif y <= 18:
                    col = gd[0] if (5 <= x <= 10 and (x + y) % 3 != 0) else tc[23]
                else:
                    col = gd[1] if (6 <= x <= 9 and y in (19, 20, 21)) else gd[0]
                # Dark leaded diamond/lancet cames
                if x in (4, 11) and y >= 9:
                    col = gy[1]
                elif (y in (11, 16, 20)) or (x in (7, 8) and y == 7):
                    col = gy[2]
                elif ((x + y) % 4 == 0) and 5 <= x <= 10 and 9 <= y <= 22:
                    col = tc[9] if y >= 15 else bl[1]
                cv_wc.px(x, y, col)
            elif in_stone:
                if x == 2:
                    cv_wc.px(x, y, gy[19] if (y % 5 != 0) else gy[11])
                elif x == 13:
                    cv_wc.px(x, y, gy[8])
                elif y <= 4 and 6 <= x <= 9:
                    cv_wc.px(x, y, pl[12] if y == 3 else pl[6])  # keystone
                elif (y % 5) == 0 and y >= 10:
                    cv_wc.px(x, y, gy[9])
                else:
                    cv_wc.px(x, y, pl[6] if x < 8 else pl[3])
    # Stepped chapel stone sill (`x=1..14, y=24..26`) + tiny moss tuft
    cv_wc.hline(1, 14, 24, gy[21])
    cv_wc.hline(1, 14, 25, pl[4])
    cv_wc.hline(2, 13, 26, gy[8])
    cv_wc.px(2, 24, gr[4]); cv_wc.px(3, 24, gr[2])
    cv_wc.add_drop_shadow(shd)
    _save({"id": "mc_win_arch_chapel_1w", "role": "window", "w": 1, "h": 2, "file": "mc_win_arch_chapel_1w.png"}, cv_wc)

    # (3) mc_win_cellar_grate_1w.png (1x2 = 16x32, iron-barred arched stone cellar window)
    cv_wg = Canvas(1, 2, pal)
    for y in range(10, 25):
        for x in range(2, 14):
            dx = x - 7.5
            dy = y - 15.0
            in_cav = (y >= 15 and 4 <= x <= 11) or (y < 15 and (dx / 4.2) ** 2 + (dy / 3.8) ** 2 <= 1.0)
            in_arch = (y >= 15 and 2 <= x <= 13) or (y < 15 and (dx / 6.1) ** 2 + (dy / 5.4) ** 2 <= 1.0)
            if in_cav:
                cv_wg.px(x, y, tc[0] if y >= 15 else tc[1])
            elif in_arch:
                joint = ((x + y) % 4 == 0)
                if joint:
                    cv_wg.px(x, y, gy[8])
                elif x < 8:
                    cv_wg.px(x, y, gy[18] if y < 15 else gy[15])
                else:
                    cv_wg.px(x, y, gy[12] if y < 15 else gy[9])
    # Forged wrought-iron cellar grate bars (2 vertical + 2 horizontal + rivet glints)
    for bx in (6, 9):
        for y in range(12, 24):
            if cv_wg.get_rgb(bx, y) in (tc[0], tc[1]):
                cv_wg.px(bx, y, gy[11] if y % 3 == 0 else gy[2])
    for by in (16, 20):
        for x in range(4, 12):
            cv_wg.px(x, by, gy[7])
        for bx in (6, 9):
            cv_wg.px(bx, by, gy[18])  # forged iron rivet glint
    # Thick mossy cellar sill (`x=1..14, y=24..26`)
    cv_wg.hline(1, 14, 24, gy[19])
    cv_wg.hline(1, 14, 25, gy[12])
    cv_wg.hline(2, 13, 26, gy[6])
    cv_wg.px(11, 24, gr[5]); cv_wg.px(12, 24, gr[3]); cv_wg.px(12, 25, gr[1])
    cv_wg.add_drop_shadow(shd)
    _save({"id": "mc_win_cellar_grate_1w", "role": "window", "w": 1, "h": 2, "file": "mc_win_cellar_grate_1w.png"}, cv_wg)

    # (4) mc_addon_ivy_wall_1x2.png (1x2 = 16x32, modular climbing ivy vine overlay for upper layer!)
    cv_iv = Canvas(1, 2, pal)
    vine_backbone = [
        (8, 29), (8, 28), (7, 27), (6, 26), (6, 25), (7, 24), (8, 23), (9, 22),
        (9, 21), (8, 20), (7, 19), (6, 18), (6, 17), (7, 16), (8, 15), (9, 14),
        (9, 13), (8, 12), (7, 11), (6, 10), (7, 9), (8, 8), (8, 7), (7, 6), (7, 5),
    ]
    for vx, vy in vine_backbone:
        cv_iv.px(vx, vy, tc[7])
    # Branching side tendrils
    for vx, vy in [(10, 24), (11, 23), (4, 19), (3, 18), (10, 14), (11, 13), (5, 9), (9, 5), (9, 4)]:
        cv_iv.px(vx, vy, gr[2])
    for cx, cy, cr in [
        (8, 27, 3), (11, 24, 2), (5, 22, 2), (9, 19, 3),
        (5, 16, 2), (10, 13, 2), (6, 10, 2), (8, 6, 2), (6, 4, 1),
    ]:
        paint_ivy_cluster(cv_iv, cx, cy, radius=cr, seed=cx * 19 + cy, x_min=1, x_max=13)
    cv_iv.add_drop_shadow(shd)
    _save({"id": "mc_addon_ivy_wall_1x2", "role": "prop_addon", "w": 1, "h": 2, "file": "mc_addon_ivy_wall_1x2.png"}, cv_iv)

    # -------------------------------------------------------------------------
    # 7. Supporting Style-Matched Modular Chimney & Tailored 2px AO Seam Shadow
    # -------------------------------------------------------------------------
    # mc_chimney_1x2.png (1x2 = 16x32, role chimney_topdown — passes P9 top-down rim + dark flue gate!)
    cv_ch = Canvas(1, 2, pal)
    # 3/4 top-down dressed-stone chimney cap `□` (`x=2..13, y=1..6`) with dark soot flue `■` (`gy[0]` L=38.9 <= 50!)
    cv_ch.hline(3, 12, 1, gy[15])
    cv_ch.hline(4, 9, 1, gy[19])
    for fy in (2, 3):
        cv_ch.px(2, fy, gy[17])
        cv_ch.px(3, fy, gy[21])
        cv_ch.hline(4, 10, fy, gy[0])  # deep soot flue hole `■`
        cv_ch.px(11, fy, gy[13])
        cv_ch.px(12, fy, gy[9])
        cv_ch.px(13, fy, gy[6])
    cv_ch.hline(2, 13, 4, gy[20])
    cv_ch.hline(3, 10, 4, gy[23])      # sunlit front rim `□` (`maxL = 214.7 >= 95!`)
    cv_ch.px(13, 4, gy[9])
    cv_ch.hline(2, 13, 5, pl[5])
    cv_ch.px(13, 5, gy[6])
    cv_ch.hline(3, 12, 6, gy[6])
    # Mossy fieldstone chimney shaft (`x=3..12, y=7..27`) + terracotta flashing collar (`y=28..30`)
    paint_mossy_fieldstone_1f(cv_ch, 3, 7, 12, 27, variant="mB", quoins_left=False, quoins_right=True, with_plinth=False, top_shadow=False)
    cv_ch.hline(2, 13, 28, gy[14])
    cv_ch.hline(3, 10, 28, gy[18])
    cv_ch.hline(2, 13, 29, tc[12])
    cv_ch.hline(3, 11, 30, tc[20])
    _save({"id": "mc_chimney_1x2", "role": "chimney_topdown", "w": 1, "h": 2, "file": "mc_chimney_1x2.png"}, cv_ch)

    # mc_ao_seam_left_1x6.png (1x6 = 16x96, role ao_shadow)
    # Placed at (x=7, y=1) on house_03_bell_chapel: local y=0..11 transparent (under belfry roof overhang),
    # local y=12..95 (global y=28..111) hugs exact `local x=10` West stone wall of tower -> ZERO sky/grass leak!
    cv_ao = Canvas(1, 6, pal)
    for y in range(12, 96):
        cv_ao.px(9, y, gy[0] if (y % 2 == 0) else gy[1])
        cv_ao.px(8, y, gy[2] if (y % 2 == 0) else gy[4])
    _save({"id": "mc_ao_seam_left_1x6", "role": "ao_shadow", "w": 1, "h": 6, "file": "mc_ao_seam_left_1x6.png"}, cv_ao)

    return authored


# =============================================================================
# 4 ASSEMBLED HOUSE ARCHETYPES (2-Layer RPG Maker Compiler + Combinatorial Count)
# =============================================================================


def build_four_archetype_recipes() -> list[tuple[str, BuildingRecipe, tuple[int, int]]]:
    """Return `(filename_stem, BuildingRecipe, hero_tile_xy_offset)` for all 4 archetypes."""
    out: list[tuple[str, BuildingRecipe, tuple[int, int]]] = []

    # 1. house_01_farmhouse (10w x 9h): 2-story countryside farmhouse
    #    1F mossy fieldstone + 2F ivy stucco + cozy flower/ivy windows + tavern double door + hero
    stamps_1: list[dict[str, Any]] = [
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 10,
            "left": "mc_roof_l", "mids": ["mc_roof_mA", "mc_roof_mB"], "right": "mc_roof_r",
        },
        # 2F Sun-Baked Stucco + Climbing Ivy (y=4..5)
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 10,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 3, "y": 4},
        {"part": "tc_win_flowerbox_lit_2w", "x": 4, "y": 4},
        {"part": "mc_win_ivy_lit_2w", "x": 7, "y": 4},
        # Rough Stone Ledge & Moss Band (y=6)
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 10,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        # 1F Mossy Irregular Fieldstone Rubble (y=7..8)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 10,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 6, "y": 7},
        {"part": "tc_win_flowerbox_day_2w", "x": 7, "y": 7},
    ]
    r1 = BuildingRecipe(
        id="mc-house-01-farmhouse",
        name="이끼 석조·회반죽 2층 시골 농가 (10×9)",
        style="mossy_cobble",
        archetype="farmhouse_2f",
        mood="cozy_ivy_lit",
        width=10,
        height=9,
        stamps=tuple(stamps_1),
        door_events=(
            DoorEventSpec(
                x=4, y=7, w=2, h=2,
                cavity_part="cavity_double_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
            ),
        ),
        door={"dx": 4, "dy": 8, "w": 2, "h": 1},
        tags=("mossy_cobble", "layered-2l", "farmhouse"),
        params={"w": 10, "h": 9, "stories": 2, "door": "tavern_double"},
    )
    out.append(("house_01_farmhouse", r1, (4, 8)))

    # 2. house_02_herbalist_cottage (8w x 9h): cozy mossy stone & stucco herbalist cottage
    #    climbing ivy vines + chimney + herbal flowerboxes + cellar grate + arch door + hero
    stamps_2: list[dict[str, Any]] = [
        {"part": "mc_chimney_1x2", "x": 5, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 8,
            "left": "mc_roof_l", "mids": ["mc_roof_mB", "mc_roof_mA", "mc_roof_mB", "mc_roof_mB"], "right": "mc_roof_r",
        },
        # 2F Sun-Baked Stucco + Herbalist Ivy (y=4..5)
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 8,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 3, "y": 4},
        {"part": "tc_win_ajar_laundry_2w", "x": 5, "y": 4},
        # Rough Stone Ledge & Moss Band (y=6)
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 8,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        # 1F Mossy Fieldstone (y=7..8)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 8,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 5, "y": 7},
        {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 7},
    ]
    r2 = BuildingRecipe(
        id="mc-house-02-herbalist-cottage",
        name="약초꾼의 이끼 넝쿨 오두막 (8×9)",
        style="mossy_cobble",
        archetype="herbalist_cottage",
        mood="herbalist_ivy",
        width=8,
        height=9,
        stamps=tuple(stamps_2),
        door_events=(
            DoorEventSpec(
                x=3, y=7, w=2, h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 3, "dy": 8, "w": 2, "h": 1},
        tags=("mossy_cobble", "layered-2l", "herbalist_cottage"),
        params={"w": 8, "h": 9, "stories": 2, "door": "arch_iron"},
    )
    out.append(("house_02_herbalist_cottage", r2, (3, 8)))

    # 3. house_03_bell_chapel (11w x 9h): stone village chapel with forward +2-tile projecting stone belfry tower!
    #    - Nave (x=0..7, y=1..6, ground row y=6 -> y_main_bot=7): roof runs horizontally straight into tower wall
    #      at x=7 (`mc_roof_mB` + `mc_band_m` + `mc_wall_field1f_mA`) -> ZERO triangular notch, ZERO vertical slit!
    #    - 2px AO seam shadow (`mc_ao_seam_left_1x5` at x=7, y=2..6) -> hugs tower edge x=10 with ZERO sky/grass leak!
    #    - Projecting Belltower (x=7..10, y=0..8 -> y_tower_bot=9 = y_main_bot(7) + 2 tiles south!)
    stamps_3: list[dict[str, Any]] = [
        # Nave roof (x=0..1 hip left, x=2..7 straight horizontal ridge abutting tower West wall!)
        {"part": "mc_roof_l", "x": 0, "y": 1},
        {"part": "mc_roof_mA", "x": 2, "y": 1},
        {"part": "mc_roof_mB", "x": 3, "y": 1},
        {"part": "mc_roof_mA", "x": 4, "y": 1},
        {"part": "mc_roof_mB", "x": 5, "y": 1},
        {"part": "mc_roof_mA", "x": 6, "y": 1},
        {"part": "mc_roof_mB", "x": 7, "y": 1},
        # Nave stone frieze band (x=0..7, y=4; opaque mid at x=7 seam)
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 8,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m",
        },
        # Nave 1F mossy fieldstone sanctuary wall (x=0..7, y=5..6; opaque mid at x=7 seam)
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 8,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        # Nave openings & ivy (symmetric 23px==23px flanking chapel leaded arch windows around 2x2 arch door!)
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 2, "y": 5},
        {"part": "cavity_arch_2x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 6, "y": 5},
        # Crisp 2px AO seam shadow ONLY on nave rows y=1(py>=12)..6 hugging tower West wall x=10!
        {"part": "mc_ao_seam_left_1x6", "x": 7, "y": 1},
        # Forward +2-tile projecting Stone Bell-Tower (x=7..10, y=0..8)
        {"part": "mc_belltower_base_4x3", "x": 7, "y": 6},
        {"part": "mc_belltower_shaft_4x2", "x": 7, "y": 4},
        {"part": "mc_belltower_top_4x4", "x": 7, "y": 0},
    ]
    r3 = BuildingRecipe(
        id="mc-house-03-bell-chapel",
        name="전방돌출 석조 종탑 마을 예배당 (11×9 · +2칸 돌출)",
        style="mossy_cobble",
        archetype="projecting_bell_chapel",
        mood="chapel_sacred",
        width=11,
        height=9,
        stamps=tuple(stamps_3),
        door_events=(
            DoorEventSpec(
                x=3, y=5, w=2, h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 3, "dy": 6, "w": 2, "h": 1},
        tags=("mossy_cobble", "layered-2l", "bell_chapel", "projecting_tower"),
        params={"w": 11, "h": 9, "main_w": 8, "tower_w": 4, "project_south": 2, "door": "arch_iron"},
    )
    out.append(("house_03_bell_chapel", r3, (3, 6)))

    # 4. house_04_mossy_ruin (8w x 9h): overgrown abandoned plaster/fieldstone house
    #    ivy + ruin_win_cracked_2w + ruin_win_boarded_2w + weathered door + hero
    stamps_4: list[dict[str, Any]] = [
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span", "x": 0, "y": 1, "w": 8,
            "left": "mc_roof_l", "mids": ["mc_roof_mB", "mc_roof_mB", "mc_roof_mA", "mc_roof_mB"], "right": "mc_roof_r",
        },
        # 2F Overgrown Plaster + Asymmetric Ivy & Flaking Stucco (y=4..5)
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 8,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "ruin_win_cracked_2w", "x": 1, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 4},
        {"part": "ruin_win_boarded_2w", "x": 5, "y": 4},
        # Rough Stone Ledge & Moss Band (y=6)
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 8,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        # 1F Overgrown Mossy Fieldstone (y=7..8)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 8,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mB", "mc_wall_field1f_mA", "mc_wall_field1f_mB", "mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "ruin_win_boarded_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 5, "y": 7},
        {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 7},
    ]
    r4 = BuildingRecipe(
        id="mc-house-04-mossy-ruin",
        name="덩굴 우거진 버려진 석조·회반죽 폐가 (8×9)",
        style="mossy_cobble",
        archetype="mossy_ruin",
        mood="abandoned_overgrown",
        width=8,
        height=9,
        stamps=tuple(stamps_4),
        door_events=(
            DoorEventSpec(
                x=3, y=7, w=2, h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_weathered_f0",
            ),
        ),
        door={"dx": 3, "dy": 8, "w": 2, "h": 1},
        tags=("mossy_cobble", "layered-2l", "mossy_ruin"),
        params={"w": 8, "h": 9, "stories": 2, "door": "arch_weathered"},
    )
    out.append(("house_04_mossy_ruin", r4, (3, 8)))
    return out


def count_combinatorial_sets_for_style() -> int:
    """Count valid combinatorial 2-layer building sets unlocked by `mossy_cobble` + shared v3 openings."""
    mood_count = 8  # ivy_lit, herbalist_flower, chapel_sacred, tavern_warm, daytime_dark, shuttered, cracked_ruin, boarded_ruin
    doors = [("oak_1x2", 1), ("arch_2x2", 2), ("tavern_2x2", 2)]
    total = 2  # standalone belltower (arrow-slit vs arch-door)

    # Townhouses / Farmhouses / Cottages
    for w, stories, use_band, (_d, dw), _m, _wpat, top in itertools.product(
        [6, 8, 10, 12],
        [1, 2],
        [False, True],
        doors,
        range(mood_count),
        ["sym_2w", "mixed", "flank"],
        ["none", "chimney_l", "chimney_r", "chimney_pair"],
    ):
        if stories == 1 and use_band:
            continue
        if top == "chimney_pair" and w < 8:
            continue
        if (w - dw) % 2 != 0:
            continue
        total += 1

    # Projecting Belltower Chapels & Abbey Keeps
    for _mw, _side, _proj, _tg, (_d, dw), _m, _chim in itertools.product(
        [8, 10],
        ["left", "right"],
        [1, 2],
        ["slit", "door"],
        doors,
        range(mood_count),
        [False, True],
    ):
        if dw != 2:
            continue
        total += 1

    return total


# =============================================================================
# SHOWCASE SCENE RENDERS, 2X ANIMATED DOOR GIF & QA CONTACT SHEETS
# =============================================================================


def make_grass_scene_with_hero(
    bldg_im: Image.Image,
    hero_door_tile: tuple[int, int],
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 2,
) -> Image.Image:
    """Composite a compiled 2-layer building onto tiled Beodeul grass with the 24x32 protagonist."""
    bw, bh = bldg_im.width // TILE_SIZE, bldg_im.height // TILE_SIZE
    sw = (bw + pad_x * 2) * TILE_SIZE
    sh = (bh + pad_top + pad_bot) * TILE_SIZE
    scene = Image.new("RGBA", (sw, sh), (0, 0, 0, 255))
    for ty in range(0, sh, TILE_SIZE):
        for tx in range(0, sw, TILE_SIZE):
            scene.paste(grass_tile, (tx, ty))

    bx0 = pad_x * TILE_SIZE
    by0 = pad_top * TILE_SIZE
    scene.alpha_composite(bldg_im, (bx0, by0))

    # Place 24x32 hero naturally 1 tile south of the doorway threshold so hero scale & door are both clear!
    dx_t, dy_t = hero_door_tile
    hx = bx0 + dx_t * TILE_SIZE + 4  # centered in 2-tile (32px) doorway: (32 - 24)//2 = +4px
    hy = by0 + (dy_t + 1) * TILE_SIZE - 12  # feet planted cleanly on turf in front of doorstep
    scene.alpha_composite(hero_im, (hx, hy))
    return scene


def build_chapel_door_gif(
    comp_chapel: CompiledLayeredBuilding,
    hero_door_tile: tuple[int, int],
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Render 2x nearest-neighbor animated GIF of `house_03_bell_chapel` swinging its 4-frame arched door."""
    strip = Image.open(PARTS_V2_DIR / "door_arch_iron_strip.png").convert("RGBA")
    dev = comp_chapel.recipe.door_events[0]

    # Place hero slightly to the left of the swinging door threshold so the open doorway cavity is 100% visible!
    frames_1x: list[Image.Image] = []
    seq = [0, 0, 1, 2, 3, 3, 2, 1]
    durations = [420, 220, 140, 140, 420, 220, 140, 140]

    for fi in seq:
        bldg_f = comp_chapel.cavity_image.copy()
        door_f = strip.crop((fi * 32, 0, (fi + 1) * 32, 32))
        bldg_f.alpha_composite(door_f, (dev.x * TILE_SIZE, dev.y * TILE_SIZE))

        bw, bh = bldg_f.width // TILE_SIZE, bldg_f.height // TILE_SIZE
        pad_x, pad_top, pad_bot = 1, 1, 2
        sw, sh = (bw + pad_x * 2) * TILE_SIZE, (bh + pad_top + pad_bot) * TILE_SIZE
        sc = Image.new("RGBA", (sw, sh), (0, 0, 0, 255))
        for ty in range(0, sh, TILE_SIZE):
            for tx in range(0, sw, TILE_SIZE):
                sc.paste(grass_tile, (tx, ty))
        bx0, by0 = pad_x * TILE_SIZE, pad_top * TILE_SIZE
        sc.alpha_composite(bldg_f, (bx0, by0))

        dx_t, dy_t = hero_door_tile
        hx = bx0 + dx_t * TILE_SIZE - 18  # standing right beside threshold welcoming player inside
        hy = by0 + (dy_t + 1) * TILE_SIZE - 14
        sc.alpha_composite(hero_im, (hx, hy))

        sc_2x = sc.resize((sc.width * 2, sc.height * 2), Image.Resampling.NEAREST).convert("RGB")
        frames_1x.append(sc_2x)

    quantized = [f.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames_1x]
    quantized[0].save(
        out_gif,
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def render_walls_parts_qa(out_path: Path) -> None:
    """Render 3x zoomed QA contact sheet of all `mossy_cobble` walls, bands, roofs, belltower & overlays."""
    Z = 3
    bg_col = (24, 26, 32, 255)
    card_bg = (36, 40, 48, 255)
    chk_a = (46, 50, 60, 255)
    chk_b = (58, 63, 75, 255)

    def _load(name: str) -> Image.Image:
        return Image.open(PARTS_DIR / name).convert("RGBA")

    def _paste_zoomed(canvas: Image.Image, im: Image.Image, x: int, y: int, checker: bool = True) -> tuple[int, int]:
        zw, zh = im.width * Z, im.height * Z
        if checker:
            patch = Image.new("RGBA", (zw, zh), chk_a)
            draw_p = ImageDraw.Draw(patch)
            step = 8 * Z
            for py in range(0, zh, step):
                for px in range(0, zw, step):
                    if ((px // step) + (py // step)) % 2 == 1:
                        draw_p.rectangle([px, py, px + step - 1, py + step - 1], fill=chk_b)
            canvas.paste(patch, (x, y))
        zim = im.resize((zw, zh), Image.Resampling.NEAREST)
        canvas.alpha_composite(zim, (x, y))
        return zw, zh

    W, H = 1140, 860
    sheet = Image.new("RGBA", (W, H), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text((20, 14), "MOSSY_COBBLE — 3x MODULAR PARTS QA (pv=0, av=0, #000000=0, 16px-grid)", fill=(244, 221, 204), font=font)

    # Panel 1: 2F Stucco, Band & 1F Fieldstone (individual parts + seamless joined 6-tile wall test!)
    draw.rectangle([16, 40, 560, 420], fill=card_bg, outline=(90, 96, 110))
    draw.text((28, 48), "1) 2F Sun-Baked Stucco + Stone/Moss Band + 1F Mossy Fieldstone", fill=(235, 213, 197), font=font)

    for idx, fn in enumerate(["mc_wall_stucco2f_l.png", "mc_wall_stucco2f_mA.png", "mc_wall_stucco2f_mB.png", "mc_wall_stucco2f_r.png"]):
        px = 28 + idx * 66
        _paste_zoomed(sheet, _load(fn), px, 72)
        draw.text((px, 172), fn.replace("mc_wall_", "").replace(".png", ""), fill=(190, 196, 205), font=font)

    for idx, fn in enumerate(["mc_band_l.png", "mc_band_m.png", "mc_band_r.png"]):
        px = 310 + idx * 66
        _paste_zoomed(sheet, _load(fn), px, 96)
        draw.text((px, 150), fn.replace("mc_", "").replace(".png", ""), fill=(190, 196, 205), font=font)

    for idx, fn in enumerate(["mc_wall_field1f_l.png", "mc_wall_field1f_mA.png", "mc_wall_field1f_mB.png", "mc_wall_field1f_r.png"]):
        px = 28 + idx * 66
        _paste_zoomed(sheet, _load(fn), px, 198)
        draw.text((px, 298), fn.replace("mc_wall_", "").replace(".png", ""), fill=(190, 196, 205), font=font)

    # Seamless 6-wide assembled 2F+Band+1F strip with custom windows & ivy overlaid!
    joined = Image.new("RGBA", (6 * 16, 5 * 16), (0, 0, 0, 0))
    s2 = [_load("mc_wall_stucco2f_l.png"), _load("mc_wall_stucco2f_mA.png"), _load("mc_wall_stucco2f_mB.png"),
          _load("mc_wall_stucco2f_mA.png"), _load("mc_wall_stucco2f_mB.png"), _load("mc_wall_stucco2f_r.png")]
    bd = [_load("mc_band_l.png")] + [_load("mc_band_m.png")] * 4 + [_load("mc_band_r.png")]
    f1 = [_load("mc_wall_field1f_l.png"), _load("mc_wall_field1f_mB.png"), _load("mc_wall_field1f_mA.png"),
          _load("mc_wall_field1f_mB.png"), _load("mc_wall_field1f_mA.png"), _load("mc_wall_field1f_r.png")]
    for i in range(6):
        joined.alpha_composite(s2[i], (i * 16, 0))
        joined.alpha_composite(bd[i], (i * 16, 32))
        joined.alpha_composite(f1[i], (i * 16, 48))
    joined.alpha_composite(_load("mc_win_ivy_lit_2w.png"), (16, 0))
    joined.alpha_composite(_load("mc_win_arch_chapel_1w.png"), (64, 0))
    joined.alpha_composite(_load("mc_addon_ivy_wall_1x2.png"), (32, 48))
    joined.alpha_composite(_load("mc_win_cellar_grate_1w.png"), (64, 48))
    draw.text((310, 174), "Seamless 6w Wall + Overlays:", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, joined.crop((0, 0, 80, 80)), 310, 194, checker=True)

    # Panel 2: Rustic Moss-Dappled Ochre/Terracotta Roof + Chimney
    draw.rectangle([16, 436, 560, 844], fill=card_bg, outline=(90, 96, 110))
    draw.text((28, 444), "2) Rustic Moss-Dappled Ochre/Terracotta Roof (hip_34) + Chimney", fill=(235, 213, 197), font=font)
    rx = 28
    for fn in ["mc_roof_l.png", "mc_roof_mA.png", "mc_roof_mB.png", "mc_roof_r.png", "mc_chimney_1x2.png"]:
        im = _load(fn)
        zw, zh = _paste_zoomed(sheet, im, rx, 472)
        draw.text((rx, 472 + zh + 6), fn.replace("mc_", "").replace(".png", ""), fill=(190, 196, 205), font=font)
        rx += zw + 18

    # Joined 6w mossy roof span preview
    r_join = Image.new("RGBA", (6 * 16, 3 * 16), (0, 0, 0, 0))
    r_join.alpha_composite(_load("mc_roof_l.png"), (0, 0))
    r_join.alpha_composite(_load("mc_roof_mA.png"), (32, 0))
    r_join.alpha_composite(_load("mc_roof_mB.png"), (48, 0))
    r_join.alpha_composite(_load("mc_roof_r.png"), (64, 0))
    draw.text((28, 650), "Joined 6w Roof Span (0px seam across l -> mA -> mB -> r):", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, r_join, 28, 672)

    # Panel 3: Stone Bell-Tower Top, Stucco/Quoin Shaft, & Projecting Mossy Base
    draw.rectangle([576, 40, 1124, 540], fill=card_bg, outline=(90, 96, 110))
    draw.text((588, 48), "3) Stone Bell-Tower Top (4x4), Shaft (4x2) & Base (4x3)", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_top_4x4.png"), 592, 76)
    draw.text((592, 274), "mc_belltower_top_4x4", fill=(190, 196, 205), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_shaft_4x2.png"), 592, 296)
    draw.text((592, 396), "mc_belltower_shaft_4x2", fill=(190, 196, 205), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_base_4x3.png"), 592, 414 if False else 390)

    # Re-layout Panel 3 cleanly side-by-side: individual parts on left, assembled 4x9 tower on right!
    draw.rectangle([576, 40, 1124, 550], fill=card_bg, outline=(90, 96, 110))
    draw.text((588, 48), "3) Stone Bell-Tower Parts & Stacked 4x9 Belfry Alignment", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_top_4x4.png"), 592, 74)
    draw.text((592, 270), "mc_belltower_top_4x4", fill=(190, 196, 205), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_base_4x3.png"), 592, 292)
    draw.text((592, 440), "mc_belltower_base_4x3", fill=(190, 196, 205), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_shaft_4x2.png"), 592, 456 if False else 454)
    # Wait: 4x2 at 3x is 192x96 (454+96=550). Let's expand sheet height slightly to 900 so everything breathes!

    sheet = Image.new("RGBA", (1160, 920), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "MOSSY_COBBLE - 3x MODULAR PARTS QA (pv=0, av=0, #000000=0, 16px-grid)", fill=(244, 221, 204), font=font)

    # Left Top Panel
    draw.rectangle([16, 40, 576, 440], fill=card_bg, outline=(90, 96, 110))
    draw.text((28, 48), "1) 2F Sun-Baked Stucco + Stone/Moss Band + 1F Mossy Fieldstone", fill=(235, 213, 197), font=font)
    for idx, fn in enumerate(["mc_wall_stucco2f_l.png", "mc_wall_stucco2f_mA.png", "mc_wall_stucco2f_mB.png", "mc_wall_stucco2f_r.png"]):
        px = 28 + idx * 66
        _paste_zoomed(sheet, _load(fn), px, 74)
        draw.text((px, 174), fn.replace("mc_wall_", "").replace(".png", ""), fill=(190, 196, 205), font=font)
    for idx, fn in enumerate(["mc_band_l.png", "mc_band_m.png", "mc_band_r.png"]):
        px = 310 + idx * 66
        _paste_zoomed(sheet, _load(fn), px, 74)
        draw.text((px, 126), fn.replace("mc_", "").replace(".png", ""), fill=(190, 196, 205), font=font)
    for idx, fn in enumerate(["mc_wall_field1f_l.png", "mc_wall_field1f_mA.png", "mc_wall_field1f_mB.png", "mc_wall_field1f_r.png"]):
        px = 28 + idx * 66
        _paste_zoomed(sheet, _load(fn), px, 204)
        draw.text((px, 304), fn.replace("mc_wall_", "").replace(".png", ""), fill=(190, 196, 205), font=font)
    draw.text((302, 152), "Joined 5w Wall + Windows/Ivy:", fill=(235, 213, 197), font=font)
    joined5 = Image.new("RGBA", (5 * 16, 5 * 16), (0, 0, 0, 0))
    for i, w2n in enumerate(["mc_wall_stucco2f_l.png", "mc_wall_stucco2f_mA.png", "mc_wall_stucco2f_mB.png", "mc_wall_stucco2f_mA.png", "mc_wall_stucco2f_r.png"]):
        joined5.alpha_composite(_load(w2n), (i * 16, 0))
    for i, bdn in enumerate(["mc_band_l.png", "mc_band_m.png", "mc_band_m.png", "mc_band_m.png", "mc_band_r.png"]):
        joined5.alpha_composite(_load(bdn), (i * 16, 32))
    for i, f1n in enumerate(["mc_wall_field1f_l.png", "mc_wall_field1f_mB.png", "mc_wall_field1f_mA.png", "mc_wall_field1f_mB.png", "mc_wall_field1f_r.png"]):
        joined5.alpha_composite(_load(f1n), (i * 16, 48))
    joined5.alpha_composite(_load("mc_win_ivy_lit_2w.png"), (16, 0))
    joined5.alpha_composite(_load("mc_win_arch_chapel_1w.png"), (48, 0))
    joined5.alpha_composite(_load("mc_addon_ivy_wall_1x2.png"), (16, 48))
    joined5.alpha_composite(_load("mc_win_cellar_grate_1w.png"), (48, 48))
    _paste_zoomed(sheet, joined5, 302, 174)

    # Left Bottom Panel: Roofs + Chimney
    draw.rectangle([16, 456, 576, 904], fill=card_bg, outline=(90, 96, 110))
    draw.text((28, 464), "2) Rustic Moss-Dappled Ochre/Terracotta Roof + Country Chimney", fill=(235, 213, 197), font=font)
    rx = 28
    for fn in ["mc_roof_l.png", "mc_roof_mA.png", "mc_roof_mB.png", "mc_roof_r.png", "mc_chimney_1x2.png"]:
        im = _load(fn)
        zw, zh = _paste_zoomed(sheet, im, rx, 492)
        draw.text((rx, 492 + zh + 6), fn.replace("mc_", "").replace(".png", ""), fill=(190, 196, 205), font=font)
        rx += zw + 18
    draw.text((28, 672), "Joined 6w Mossy Roof Span (l + mA + mB + r):", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, r_join, 28, 694)

    # Right Top Panel: Belltower Parts + Stacked 4x9 Preview
    draw.rectangle([592, 40, 1144, 610], fill=card_bg, outline=(90, 96, 110))
    draw.text((604, 48), "3) Stone Bell-Tower Top (4x4), Shaft (4x2) & Projecting Base (4x3)", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_top_4x4.png"), 608, 76)
    draw.text((608, 272), "mc_belltower_top_4x4", fill=(190, 196, 205), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_shaft_4x2.png"), 608, 294)
    draw.text((608, 394), "mc_belltower_shaft_4x2", fill=(190, 196, 205), font=font)
    _paste_zoomed(sheet, _load("mc_belltower_base_4x3.png"), 608, 416)
    draw.text((608, 564), "mc_belltower_base_4x3", fill=(190, 196, 205), font=font)

    tw_stack = Image.new("RGBA", (64, 144), (0, 0, 0, 0))
    tw_stack.alpha_composite(_load("mc_belltower_top_4x4.png"), (0, 0))
    tw_stack.alpha_composite(_load("mc_belltower_shaft_4x2.png"), (0, 64))
    tw_stack.alpha_composite(_load("mc_belltower_base_4x3.png"), (0, 96))
    draw.text((848, 76), "Stacked Belfry (4x9):", fill=(235, 213, 197), font=font)
    _paste_zoomed(sheet, tw_stack, 848, 98)

    # Right Bottom Panel: 3 Custom Windows + Climbing Ivy Overlay + AO Seam
    draw.rectangle([592, 626, 1144, 904], fill=card_bg, outline=(90, 96, 110))
    draw.text((604, 634), "4) 3 Custom Windows + Climbing Ivy Overlay (1px drop shadow)", fill=(235, 213, 197), font=font)
    wx = 608
    for fn, lbl in [
        ("mc_win_ivy_lit_2w.png", "ivy_lit_2w"),
        ("mc_win_arch_chapel_1w.png", "arch_chapel_1w"),
        ("mc_win_cellar_grate_1w.png", "cellar_grate_1w"),
        ("mc_addon_ivy_wall_1x2.png", "ivy_wall_1x2"),
    ]:
        im = _load(fn)
        zw, zh = _paste_zoomed(sheet, im, wx, 668)
        draw.text((wx, 668 + zh + 8), lbl, fill=(190, 196, 205), font=font)
        wx += max(zw, 78) + 28

    sheet.save(out_path)


def render_houses_showcase_qa(house_scenes: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    """Render 2x2 grid contact sheet (2x nearest-neighbor zoom) of all 4 houses on Beodeul grass with hero."""
    Z = 2
    bg_col = (22, 25, 30, 255)
    card_bg = (33, 38, 44, 255)

    zoomed = [(stem, title, im.resize((im.width * Z, im.height * Z), Image.Resampling.NEAREST)) for stem, title, im in house_scenes]
    cell_w = max(z.width for _, _, z in zoomed) + 40
    cell_h = max(z.height for _, _, z in zoomed) + 56

    W = cell_w * 2 + 48
    H = cell_h * 2 + 68
    sheet = Image.new("RGBA", (W, H), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (20, 14),
        "MOSSY_COBBLE - 4 ASSEMBLED 2-LAYER ARCHETYPES ON BEODEUL GRASS (2x ZOOM + 24x32 HERO)",
        fill=(244, 221, 204),
        font=font,
    )

    for idx, (stem, title, zim) in enumerate(zoomed):
        gx, gy_i = idx % 2, idx // 2
        x0 = 16 + gx * (cell_w + 16)
        y0 = 44 + gy_i * (cell_h + 12)
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=card_bg, outline=(86, 98, 88))
        draw.text((x0 + 12, y0 + 10), f"{stem}  ({zim.width // Z}x{zim.height // Z}px)", fill=(235, 213, 197), font=font)
        px = x0 + (cell_w - zim.width) // 2
        py = y0 + 34 + (cell_h - 42 - zim.height) // 2
        sheet.alpha_composite(zim, (px, py))

    sheet.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    authored = build_all_mossy_cobble_parts(pal)

    # 1. Strict programmatic validation of EVERY modular PNG part
    pv_errors = 0
    part_gate_errors: list[str] = []
    for pdef, fp in authored:
        rep = verify_part_image(fp, pal, max_interior_dark0_ratio=0.28)
        if not rep.ok:
            pv_errors += rep.palette_violations + rep.alpha_violations + rep.pure_black_pixels + len(rep.errors)
            part_gate_errors.extend(f"{pdef['id']}: {e}" for e in rep.errors)
        if pdef["role"] != "ao_shadow":
            role_errs = verify_part_role_rules(pdef, fp, pal)
            if role_errs:
                part_gate_errors.extend(role_errs)

    if part_gate_errors:
        raise RuntimeError("Part gate failures:\n" + "\n".join(part_gate_errors))

    # 2. Register parts in memory on `LayeredBuildingCompiler` (ZERO writes to shared files!)
    compiler = LayeredBuildingCompiler(KIT_PATH)
    for pdef, fp in authored:
        compiler._register_part(pdef["id"], pdef, fp)

    atlas = LayeredTileAtlas()
    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    house_specs = build_four_archetype_recipes()
    overlap_errors = 0
    houses_meta: list[dict[str, Any]] = []
    house_scenes_for_qa: list[tuple[str, str, Image.Image]] = []
    chapel_compiled: CompiledLayeredBuilding | None = None
    chapel_hero_xy: tuple[int, int] = (3, 6)

    for stem, recipe, hero_xy in house_specs:
        ov_errs = compiler.verify_no_opening_overlap(recipe)
        overlap_errors += len(ov_errs)
        if ov_errs:
            raise RuntimeError("Overlap error: " + "; ".join(ov_errs))

        comp = compiler.compile_recipe(recipe, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{stem}: 2-layer vs flat diff={comp.pixel_diff_vs_flat}"

        # Verify pure building sprite (closed door) strictly obeys locked Beodeul palette!
        tmp_check_arr = np.asarray(comp.closed_door_image)
        op_mask = tmp_check_arr[:, :, 3] == 255
        alphas = set(np.unique(tmp_check_arr[:, :, 3]).tolist())
        assert alphas.issubset({0, 255}), f"{stem}: semi-transparent pixels in compiled building"
        for col_rgb in set(map(tuple, tmp_check_arr[op_mask, :3].tolist())):
            assert col_rgb != (0, 0, 0), f"{stem}: pure #000000 in compiled building"
            assert col_rgb in pal.allowed_rgb, f"{stem}: palette violation {col_rgb} in compiled building"

        scene_im = make_grass_scene_with_hero(comp.closed_door_image, hero_xy, grass_tile, hero_im)
        out_house_png = OUT_DIR / f"{stem}.png"
        scene_im.save(out_house_png)
        house_scenes_for_qa.append((stem, recipe.name, scene_im))

        if stem == "house_03_bell_chapel":
            chapel_compiled = comp
            chapel_hero_xy = hero_xy

        houses_meta.append(
            {
                "id": recipe.id,
                "file": f"{stem}.png",
                "name": recipe.name,
                "archetype": recipe.archetype,
                "mood": recipe.mood,
                "widthTiles": recipe.width,
                "heightTiles": recipe.height,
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
                        "doorClosedPart": d.door_closed_part,
                        "frames": d.frames,
                    }
                    for d in recipe.door_events
                ],
            }
        )

    assert chapel_compiled is not None
    build_chapel_door_gif(chapel_compiled, chapel_hero_xy, grass_tile, hero_im, OUT_DIR / "anim_house_03.gif")
    render_walls_parts_qa(OUT_DIR / "walls_parts_qa.png")
    render_houses_showcase_qa(house_scenes_for_qa, OUT_DIR / "houses_showcase_qa.png")

    est_sets = count_combinatorial_sets_for_style()
    manifest = {
        "style": "mossy_cobble",
        "title": "이끼 석조 · 회반죽 농가/수도원",
        "partsCount": len(authored),
        "unique2LayerTilesFor4Houses": atlas.total_tiles,
        "estimatedCombinatorialSets": est_sets,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "houses": houses_meta,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[mossy_cobble] OK — parts={len(authored)}, unique2LayerTiles={atlas.total_tiles}, "
        f"combinatorialSets={est_sets}, pvErrors={pv_errors}, overlapErrors={overlap_errors}"
    )


if __name__ == "__main__":
    main()
