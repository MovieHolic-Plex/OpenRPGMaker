#!/usr/bin/env python3
"""Archetype Pack 06: `06_rooftop_deck_stepped` (석조 옥상 테라스 · 2단 지붕 · 중앙탑동).

Authors modular 16px-grid RPG Maker 2-layer rooftop-terrace, 2-tier stepped hip clerestory,
and central square watchtower-over-wings parts & 3 unmistakable multi-level roof houses from Image 6:
  1. `house_01_cobble_roofdeck.png` (10w x 9h — L-Gable House with Walkable Cobblestone Rooftop
     Terrace nestled behind a low cut-stone parapet wall, Image 6 #11!)
  2. `house_02_tiered_hip_hall.png` (10w x 9h — 2-Tier Stepped Hip / Wedding-Cake Pavilion with
     upper windowed clerestory lantern & molded flat-deck crown cap, Image 6 #7!)
  3. `house_03_central_tower_wings.png` (12w x 10h — Central Tall Square Watchtower Keep with
     recessed rectangular lookout cap rising above twin low wings, Image 6 #8!)

Strict gates enforced programmatically:
  - Locked palette `harness/building-gen/palettes/beodeul-city.json` (`pv=0`, `av=0`, `#000000=0px`,
    `interior_dark0_ratio <= 0.28`).
  - Reuses shared v3 parts in `tiledata/beodeul-city/bgen-v1/parts_v2/` & `parts/`.
  - True RPG Maker 2-Layer split: `lower` = intact wall / roof / walkable cobblestone deck,
    `upper` = transparent windows / doorway cavities / low stone parapet; `pixelDiffVsFlat == 0`;
    `verify_no_opening_overlap == []`.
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

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "06_rooftop_deck_stepped"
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
# CANONICAL BEODEUL TERRACOTTA, PLASTER, COBBLE DECK & MASONRY CRAFT HELPERS
# =============================================================================


def paint_scalloped_terracotta_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 101,
    phase_x: int = 0,
    phase_y: int = 0,
    shade_bias: int = 0,
) -> None:
    """Paint staggered scalloped clay shingles identical in material craft to `tc_roof_hip_*`."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]

    span_h = max(1, y1 - y0)
    upper_crowns = (tc[23], tc[22], tc[23], tc[21], tc[22], tc[20], tc[23], tc[21])
    mid_crowns = (tc[22], tc[21], tc[22], tc[19], tc[21], tc[23], tc[18], tc[20])
    lower_crowns = (tc[21], tc[19], tc[20], tc[17], tc[22], tc[19], tc[16], tc[21])
    mid_reds = (rd[14], rd[13], rd[12], tc[16], rd[14], rd[11], tc[15], rd[13])
    deep_shd = (rd[5], rd[6], rd[4], rd[7], rd[5], rd[8])

    for y in range(y0, y1 + 1):
        ry = (y - y0) + phase_y
        course = ry // 4
        cy = ry % 4
        stag = 2 if (course % 2 == 1) else 0
        v_frac = min(1.0, max(0.0, (y - y0) / span_h))

        for x in range(x0, x1 + 1):
            gx = x + phase_x + stag
            tile_col = gx // 4
            tx = gx % 4
            h = _hash2(tile_col, course, seed)

            if shade_bias <= -2:
                # Cast shadow region on terracotta roof (warm deep umber/burgundy clay, zero black!)
                crown = rd[9] if (h % 3 == 0) else (rd[11] if (h % 2 == 0) else tc[10])
                body = rd[5] if (h % 2 == 0) else rd[6]
                overlap = rd[0] if (h % 5 == 0) else tc[6]
            elif shade_bias == -1:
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
                    col = rd[12] if shade_bias >= 0 else rd[6]
            else:
                if tx in (1, 2):
                    col = rd[13] if (v_frac < 0.5 and shade_bias >= 0) else (rd[11] if shade_bias >= 0 else rd[5])
                else:
                    col = overlap
            cv.px(x, y, col)


def paint_ridge_roll(cv: Canvas, x0: int, x1: int, ridge_y: int) -> None:
    """3px sculpted cylindrical terracotta ridge roll (`ridge_y..ridge_y+2`)."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]
    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        cv.px(x, ridge_y, tc[11] if joint else tc[8])
        if joint:
            cv.px(x, ridge_y + 1, tc[19])
        else:
            cv.px(x, ridge_y + 1, gd[1] if (x % 8 == 2) else (tc[23] if (x % 2 == 1) else tc[22]))
        cv.px(x, ridge_y + 2, rd[6] if joint else rd[12])


def paint_dentil_eaves(cv: Canvas, x0: int, x1: int, eave_y: int) -> None:
    """4px oak/stone dentil cornice (`eave_y..eave_y+3`) matching `tc_roof_hip_*` pixel-for-pixel."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gy = cv.ramps["grey"]
    for x in range(x0, x1 + 1):
        cv.px(x, eave_y, rd[12] if (x % 4 in (1, 2)) else rd[5])
        cv.px(x, eave_y + 1, tc[8] if (x % 4 in (1, 2)) else tc[5])
        dentil = (x % 4) in (1, 2)
        cv.px(x, eave_y + 2, gy[15] if dentil else gy[8])
        cv.px(x, eave_y + 3, tc[6] if (x % 8 == 0) else gy[11])


def _gable_diag_terracotta_px(cv: Canvas, x: int, y: int) -> RGB:
    """Exact 8px-Y-periodic `╱ ╲` diagonal terracotta shingles matching `tc_gable_front_4w`."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]

    if x == 0:
        return tc[11]
    if x == 1:
        return tc[22] if (y % 4 != 0) else rd[12]
    if x == 62:
        return rd[9] if (y % 4 != 0) else rd[5]
    if x == 63:
        return tc[4]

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
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 30:
        if c_mod == 0:
            return rd[8] if sx == 0 else rd[11]
        if c_mod == 3:
            if sx == 1:
                return gd[1] if (course == 0 and x in (9, 21)) else tc[23]
            return tc[23] if sx == 2 else tc[21]
        if sx == 0:
            return rd[11] if c_mod == 1 else rd[13]
        if c_mod == 1:
            return tc[21] if sx == 1 else tc[19]
        return tc[22] if sx in (1, 2) else rd[14]
    else:
        if c_mod == 0:
            return rd[3] if sx == 0 else rd[4]
        if c_mod == 3:
            return tc[14] if (sx == 1 and course == 0) else (rd[12] if sx in (1, 2) else rd[9])
        if sx == 0:
            return rd[5]
        if c_mod == 1:
            return rd[7] if course == 1 else rd[6]
        return rd[9] if sx in (1, 2) else rd[7]


def paint_plaster_panel(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 21,
    eave_shadow: bool = True,
) -> None:
    """Warm sunlit Beodeul lime-plaster / ashlar stucco (`plaster[6..12]`) with optional top eave shadow."""
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]
    gy = cv.ramps["grey"]
    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            h = _hash2(x, y, seed)
            diag_tick = (_hash2((x + y) // 2, y // 3, seed + 7) % 17 == 0) and ((x + y) % 4 == 0)
            if eave_shadow and ry == 0:
                col = tc[6] if (x % 4 == 0) else gy[7]
            elif eave_shadow and ry == 1:
                col = pl[4] if (x % 3 == 0) else pl[5]
            elif eave_shadow and ry == 2:
                col = pl[7] if (x % 2 == 0) else pl[8]
            elif diag_tick:
                col = pl[5] if (h & 1) else pl[6]
            elif h % 11 == 0:
                col = pl[12]
            elif h % 5 == 0:
                col = pl[11]
            elif h % 13 == 0:
                col = pl[8]
            else:
                col = pl[10] if ((x + y) % 3 != 0) else pl[9]
            cv.px(x, y, col)


def paint_stone_quoins(cv: Canvas, side: str, x_edge: int, y0: int, y1: int, *, seed: int = 33) -> None:
    """Long-and-short dressed limestone corner quoins (`side in {'left', 'right'}`)."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    courses = [0, 5, 11, 16, 22, 27, 32, 38, 44, 48]
    tones = (
        (gy[20], gy[17], pl[3]),
        (pl[7], pl[5], pl[2]),
        (gy[19], gy[16], gy[13]),
        (pl[8], gy[18], pl[4]),
    )
    for ci in range(len(courses) - 1):
        cy0 = y0 + courses[ci]
        cy1 = min(y1, y0 + courses[ci + 1] - 1)
        if cy0 > cy1:
            continue
        qw = 6 if (ci % 2 == 0) else 4
        hi, mid, lo = tones[_hash2(ci, seed, 71) % len(tones)]
        if side == "left":
            xa, xb = x_edge, x_edge + qw - 1
            for y in range(cy0, cy1 + 1):
                for x in range(xa, xb + 1):
                    if x == xa:
                        col = gy[11] if y == cy1 else gy[16]
                    elif y == cy1 and cy1 < y1:
                        col = gy[9]
                    elif x == xb:
                        col = pl[1]
                    elif y == cy0 or x == xa + 1:
                        col = hi
                    else:
                        col = mid if ((x + y + ci) % 4 != 0) else lo
                    cv.px(x, y, col)
        else:
            xa, xb = x_edge - qw + 1, x_edge
            for y in range(cy0, cy1 + 1):
                for x in range(xa, xb + 1):
                    if x == xb:
                        col = gy[5] if y == cy1 else gy[6]
                    elif y == cy1 and cy1 < y1:
                        col = gy[9]
                    elif x == xa:
                        col = pl[2]
                    elif y == cy0:
                        col = mid
                    else:
                        col = lo if x >= xb - 1 else mid
                    cv.px(x, y, col)


def paint_cobblestone_deck_16(cv: Canvas, x0: int, y0: int, *, variant: str = "A") -> None:
    """Paint a 16x16 seamless walkable polygonal flagstone/cobblestone rooftop terrace tile.

    Inspired directly by Image 6 #11: bright sunlit limestone, buff cream, and pale grey fitted
    flagstones & cobbles (`plaster[6..12]`, `grey[16..22]`) with soft taupe mortar joints (`plaster[2]`,
    `grey[12..13]`). Shared toroidal boundary seeds guarantee ZERO 16px grid seams across A/B/C/D!
    """
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    tc = cv.ramps["terracotta"]

    # Shared edge-anchoring stone centers (guarantee seamless continuity across x=0/15 and y=0/15)
    shared_seeds = [
        (1.8, 2.2, 0),
        (8.8, 1.6, 1),
        (14.3, 3.0, 2),
        (1.5, 9.6, 3),
        (14.4, 10.4, 4),
        (3.4, 14.3, 5),
        (10.4, 14.2, 6),
    ]
    inner_map = {
        "A": [(5.6, 5.4, 7), (10.9, 6.4, 8), (6.4, 10.6, 9)],
        "B": [(5.0, 6.9, 10), (9.7, 5.0, 11), (8.6, 10.3, 12)],
        "C": [(6.8, 4.8, 13), (5.2, 9.8, 14), (10.4, 8.6, 15)],
        "D": [(4.8, 5.2, 16), (9.8, 6.8, 17), (7.4, 10.8, 18)],
    }
    seeds = shared_seeds + inner_map.get(variant, inner_map["A"])

    stone_families = (
        (pl[12], pl[10], pl[8]),   # sunlit cream limestone
        (gy[22], gy[19], gy[16]),  # pale dressed flagstone
        (pl[11], pl[9], pl[6]),    # warm buff sandstone
        (gy[24], gy[20], pl[7]),   # bright chalk-stone
        (pl[12], gy[19], pl[7]),   # ivory cobble
        (tc[23], pl[10], pl[6]),   # warm ochre-cream cobble accent
        (pl[11], gy[18], gy[15]),  # weathered limestone slab
    )

    for ly in range(16):
        for lx in range(16):
            best_d1 = 999.0
            best_d2 = 999.0
            best_id = 0
            best_dx = 0.0
            best_dy = 0.0
            for sx, sy, sid in seeds:
                dx = (lx + 0.5) - sx
                if dx > 8.0:
                    dx -= 16.0
                elif dx < -8.0:
                    dx += 16.0
                dy = (ly + 0.5) - sy
                if dy > 8.0:
                    dy -= 16.0
                elif dy < -8.0:
                    dy += 16.0
                d = math.hypot(dx * 0.94, dy * 1.10)
                if d < best_d1:
                    best_d2 = best_d1
                    best_d1 = d
                    best_id = sid
                    best_dx = dx
                    best_dy = dy
                elif d < best_d2:
                    best_d2 = d

            edge_gap = best_d2 - best_d1
            fam = stone_families[(best_id * 3 + 1) % len(stone_families)]
            hi, mid, lo = fam

            if edge_gap < 0.52:
                # Calm warm-taupe mortar joint (avoids busy dark speckles while keeping crisp stone shapes)
                col = gy[12] if ((lx + ly + best_id) % 3 == 0) else pl[2]
            elif edge_gap < 1.02:
                if best_dx + best_dy < -0.25:
                    col = hi
                elif best_dx + best_dy > 0.45:
                    col = lo
                else:
                    col = mid
            else:
                grain = _hash2(lx, ly, best_id * 19 + 5) % 11
                col = hi if grain == 0 else (lo if grain == 1 else mid)

            cv.px(x0 + lx, y0 + ly, col)


def paint_molded_flat_deck_well(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    open_left: bool = False,
    open_right: bool = False,
) -> None:
    """Paint the signature Image 6 #6/#7/#8 sculpted flat-top rooftop deck cap & bevelled rim."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            on_n = (y - y0) < 3
            on_s = (y1 - y) < 3
            on_w = (not open_left) and ((x - x0) < 3)
            on_e = (not open_right) and ((x1 - x) < 3)

            if on_n or on_s or on_w or on_e:
                # 3px raised stone/terracotta coping rim around flat deck
                joint = ((x + y) % 8 == 0)
                if y == y0 or (not open_left and x == x0):
                    col = tc[10] if joint else tc[14]
                elif y == y0 + 1 or (not open_left and x == x0 + 1) or y == y1 - 1:
                    col = pl[7] if joint else (gd[1] if ((x % 8) in (2, 3) and y == y0 + 1) else tc[23])
                elif y == y1 or (not open_right and x == x1):
                    col = rd[6] if not joint else rd[4]
                else:
                    col = tc[21] if not joint else tc[18]
            else:
                # Warm sunken weathered copper-terracotta deck floor with subtle standing-seam ribs
                in_n = y == y0 + 3
                in_w = (not open_left) and (x == x0 + 3)
                seam = (x % 8 == 0)
                h = _hash2(x, y, 707)
                if in_n and in_w:
                    col = rd[5]
                elif in_n or in_w:
                    col = rd[8] if not seam else rd[6]
                elif seam:
                    col = tc[20] if (y % 2 == 0) else tc[16]
                else:
                    col = tc[18] if (h % 5 == 0) else (tc[17] if (h % 2 == 0) else tc[15])
            cv.px(x, y, col)


def fill_lit_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm radial candlelight gradient (`L0..L4`, zero vertical barcode stripes)."""
    tc = cv.ramps["terracotta"]
    gd = cv.ramps["gold"]
    l0, l1, l2, l3, l4 = tc[14], tc[19], tc[23], gd[1], gd[0]
    cx = (x0 + x1) / 2.0
    cy = y0 + (y1 - y0) * 0.58
    rx = max(1.0, (x1 - x0 + 1) / 2.0)
    ry = max(1.0, (y1 - y0 + 1) / 2.0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if y == y0:
                col = l0 if d > 0.7 else l1
            elif d < 0.42:
                col = l3
            elif d < 0.74:
                col = l4 if ((x + y) % 4 != 0) else l3
            elif d < 0.98:
                col = l2
            else:
                col = l1
            cv.px(x, y, col)


# =============================================================================
# AUTHOR ALL `06_rooftop_deck_stepped` MODULAR PARTS
# =============================================================================


def build_all_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Path]]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gd = pal.ramps["gold"]
    shd_wall = tc[2]  # #22150c crisp warm wall drop shadow

    authored: list[tuple[dict[str, Any], Path]] = []

    def _save(pdef: dict[str, Any], cv: Canvas) -> None:
        fp = PARTS_DIR / pdef["file"]
        cv.to_image().save(fp)
        authored.append((pdef, fp))

    # -------------------------------------------------------------------------
    # GROUP 1: Walkable Cobblestone Rooftop Deck + Low Cut-Stone Parapet (#11)
    # -------------------------------------------------------------------------
    # 1-4. Intact `lower` Walkable Cobblestone Deck tiles (16x16, 100% opaque, 4 organic variants!)
    for var, pid in [
        ("A", "rd_cobble_deck_mA"),
        ("B", "rd_cobble_deck_mB"),
        ("C", "rd_cobble_deck_mC"),
        ("D", "rd_cobble_deck_mD"),
    ]:
        cv = Canvas(1, 1, pal)
        paint_cobblestone_deck_16(cv, 0, 0, variant=var)
        _save({"id": pid, "role": "deck_fill", "w": 1, "h": 1, "file": f"{pid}.png"}, cv)

    # 3-5. North Stone Parapet Edge + Corner Piers (`y=0..5` sky, `y=6..12` stone parapet, `y=13..15` cobbles)
    def _make_north_parapet(mode: str) -> Canvas:
        cv = Canvas(1, 1, pal)
        paint_cobblestone_deck_16(cv, 0, 0, variant="A" if mode != "mid" else "B")
        cv.rect(0, 0, 15, 5, None)  # transparent sky above y=6 roof ridge line!

        # Parapet top coping y=6..9 + inner vertical ashlar face y=10..12 + cast shadow y=13..14
        xa = 0
        xb = 15
        for x in range(xa, xb + 1):
            joint = (x in (7, 15)) if mode == "mid" else (x == 9 if mode == "nw" else x == 6)
            cv.px(x, 6, gy[11] if not joint else gy[8])
            cv.px(x, 7, gy[23] if not joint else gy[15])
            cv.px(x, 8, pl[11] if (x % 3 != 0 and not joint) else gy[18])
            cv.px(x, 9, gy[15] if not joint else gy[10])
            # Inner south-facing vertical stone parapet cheek visible in 3/4 view!
            cv.px(x, 10, gy[17] if not joint else gy[11])
            cv.px(x, 11, pl[5] if not joint else gy[9])
            cv.px(x, 12, gy[10])
            # Crisp 2px warm cast shadow onto walkable cobblestones at y=13..14
            if (mode == "nw" and x >= 6) or (mode == "ne" and x <= 9) or (mode == "mid"):
                cv.px(x, 13, pl[0])
                cv.px(x, 14, pl[3])

        if mode == "nw":
            # Turn corner down West side x=0..5 (y=6..15) with sculpted square corner pier!
            for y in range(6, 16):
                j_y = y == 12
                cv.px(0, y, gy[12])
                cv.px(1, y, gy[23] if not j_y else gy[15])
                cv.px(2, y, pl[11] if not j_y else gy[16])
                cv.px(3, y, gy[19] if not j_y else gy[14])
                cv.px(4, y, gy[15])
                cv.px(5, y, gy[9])
                if y >= 13:
                    cv.px(6, y, pl[1])
                    cv.px(7, y, pl[4])
        elif mode == "ne":
            # Turn corner down East side x=10..15 (y=6..15) with sculpted square corner pier!
            for y in range(6, 16):
                j_y = y == 12
                cv.px(10, y, gy[16])
                cv.px(11, y, gy[21] if not j_y else gy[14])
                cv.px(12, y, pl[10] if not j_y else gy[15])
                cv.px(13, y, gy[18] if not j_y else gy[13])
                cv.px(14, y, gy[14])
                cv.px(15, y, gy[7])
        return cv

    _save({"id": "rd_parapet_north_nw_1x1", "role": "deck_corner", "w": 1, "h": 1, "file": "rd_parapet_north_nw_1x1.png"}, _make_north_parapet("nw"))
    _save({"id": "rd_parapet_north_m_1x1", "role": "deck_edge", "w": 1, "h": 1, "file": "rd_parapet_north_m_1x1.png"}, _make_north_parapet("mid"))
    _save({"id": "rd_parapet_north_ne_1x1", "role": "deck_corner", "w": 1, "h": 1, "file": "rd_parapet_north_ne_1x1.png"}, _make_north_parapet("ne"))

    # 6. West Stone Parapet Wall (`upper` overlay: x=0..7 parapet + shadow, x=8..15 transparent cobbles!)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        j_y = (y % 8) == 0
        cv.px(0, y, gy[12])
        cv.px(1, y, gy[23] if not j_y else gy[15])
        cv.px(2, y, pl[11] if not j_y else gy[16])
        cv.px(3, y, gy[19] if not j_y else gy[14])
        cv.px(4, y, gy[15] if not j_y else gy[11])
        cv.px(5, y, gy[9])
        # Crisp 2px Eastward cast shadow onto `lower` cobblestones
        cv.px(6, y, pl[1])
        cv.px(7, y, pl[4])
    _save({"id": "rd_parapet_west_1x1", "role": "wall_fence", "w": 1, "h": 1, "file": "rd_parapet_west_1x1.png"}, cv)

    # 7. East Stone Parapet Wall (`upper` overlay: x=0..9 transparent cobbles, x=10..15 parapet!)
    cv = Canvas(1, 1, pal)
    for y in range(16):
        j_y = (y % 8) == 4
        cv.px(9, y, pl[4])  # subtle 1px mortar/AO crease on cobbles beside inner parapet cheek
        cv.px(10, y, gy[15])
        cv.px(11, y, gy[22] if not j_y else gy[15])
        cv.px(12, y, pl[10] if not j_y else gy[16])
        cv.px(13, y, gy[18] if not j_y else gy[13])
        cv.px(14, y, gy[13] if not j_y else gy[10])
        cv.px(15, y, gy[7])
    _save({"id": "rd_parapet_east_1x1", "role": "wall_fence", "w": 1, "h": 1, "file": "rd_parapet_east_1x1.png"}, cv)

    # 8-10. Low South Stone Parapet Wall (`upper` overlay: y=0..7 transparent cobbles, y=8..15 stone parapet!)
    def _make_south_parapet(mode: str) -> Canvas:
        cv_s = Canvas(1, 1, pal)
        if mode == "sw":
            for y in range(0, 9):
                j_y = y == 0
                cv_s.px(0, y, gy[12])
                cv_s.px(1, y, gy[23] if not j_y else gy[15])
                cv_s.px(2, y, pl[11] if not j_y else gy[16])
                cv_s.px(3, y, gy[19] if not j_y else gy[14])
                cv_s.px(4, y, gy[15])
                cv_s.px(5, y, gy[9])
                cv_s.px(6, y, pl[1])
                cv_s.px(7, y, pl[4])
        elif mode == "se":
            for y in range(0, 9):
                j_y = y == 4
                cv_s.px(9, y, pl[4])
                cv_s.px(10, y, gy[15])
                cv_s.px(11, y, gy[22] if not j_y else gy[15])
                cv_s.px(12, y, pl[10] if not j_y else gy[16])
                cv_s.px(13, y, gy[18] if not j_y else gy[13])
                cv_s.px(14, y, gy[13])
                cv_s.px(15, y, gy[7])

        # South horizontal stone parapet (y=8..15): coping top + dressed front elevation + roof flashing shadow
        for x in range(16):
            joint = (x in (7, 15)) if mode == "mid" else (x == 9 if mode == "sw" else x == 6)
            # Corner pier accents at SW (x=0..5) and SE (x=10..15)
            is_pier = (mode == "sw" and x <= 5) or (mode == "se" and x >= 10)
            cv_s.px(x, 8, gy[13] if not joint else gy[9])
            cv_s.px(x, 9, gy[24] if is_pier else (gy[23] if not joint else gy[16]))
            cv_s.px(x, 10, pl[11] if not joint else gy[15])
            cv_s.px(x, 11, gy[16] if not joint else gy[11])
            # Front vertical ashlar face of low parapet wall (y=12..14)
            cv_s.px(x, 12, gy[19] if is_pier else (gy[18] if not joint else gy[11]))
            cv_s.px(x, 13, pl[6] if not joint else gy[10])
            cv_s.px(x, 14, gy[12] if not joint else gy[8])
            # Drip flashing crease onto front terracotta roof skirt below
            cv_s.px(x, 15, rd[5] if (x % 2 == 0) else tc[6])
        if mode == "sw":
            cv_s.vline(0, 8, 14, gy[12])
        elif mode == "se":
            cv_s.vline(15, 8, 14, gy[6])
        return cv_s

    _save({"id": "rd_parapet_south_sw_1x1", "role": "wall_fence", "w": 1, "h": 1, "file": "rd_parapet_south_sw_1x1.png"}, _make_south_parapet("sw"))
    _save({"id": "rd_parapet_south_m_1x1", "role": "wall_fence", "w": 1, "h": 1, "file": "rd_parapet_south_m_1x1.png"}, _make_south_parapet("mid"))
    _save({"id": "rd_parapet_south_se_1x1", "role": "wall_fence", "w": 1, "h": 1, "file": "rd_parapet_south_se_1x1.png"}, _make_south_parapet("se"))

    # 11. West 3/4 Sloped Terracotta Hip Skirt alongside Terrace (`1x5` = 16x80, `hip_34`)
    cv_wh = Canvas(1, 5, pal)
    paint_scalloped_terracotta_field(cv_wh, 0, 9, 15, 75, seed=301, phase_x=0)
    paint_dentil_eaves(cv_wh, 0, 15, eave_y=76)
    for y in range(0, 76):
        if y < 6:
            cv_wh.hline(0, 15, y, None)
            continue
        if y < 22:
            outer_edge = int(round((1.0 - (y - 6) / 16.0) * 14))
            if outer_edge > 0:
                cv_wh.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0  # 58px crisp vertical West side eave (y=22..79 >= 48px)!

        # Diagonal sunlit hip rib near bottom (y=60..75) + sunlit West foreshortened facet above
        if y >= 60:
            hip_rib = int(round(14 * (1.0 - (y - 60) / 15.0) + 1))
        else:
            hip_rib = 15

        for x in range(outer_edge, 16):
            if y >= 60 and x == hip_rib:
                cv_wh.px(x, y, gd[1] if (y % 4 == 1) else tc[23])
            elif y >= 60 and x == hip_rib + 1:
                cv_wh.px(x, y, tc[21])
            elif x < hip_rib:
                if x == outer_edge:
                    cv_wh.px(x, y, tc[12] if (y % 3 == 2) else tc[22])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_wh.px(x, y, rd[11] if not v_tick else rd[7])
                    elif h_band == 0:
                        cv_wh.px(x, y, tc[23] if not v_tick else tc[21])
                    else:
                        cv_wh.px(x, y, tc[22] if not v_tick else rd[14])
        # Subtle mortar flashing crease along x=15 where West hip meets stone parapet (y=6..63)
        if 6 <= y <= 63:
            cv_wh.px(15, y, rd[8] if (y % 3 != 0) else rd[5])
    cv_wh.vline(0, 76, 79, tc[8])
    _save(
        {
            "id": "rd_deck_west_hip_1x5",
            "role": "roof_left",
            "w": 1,
            "h": 5,
            "projection": "hip_34",
            "minSideEavePx": 48,
            "file": "rd_deck_west_hip_1x5.png",
        },
        cv_wh,
    )

    # 12-14. Lower Terracotta Eave Skirts (`1x1` = 16x16)
    for seed_i, pid in [(311, "rd_skirt_eave_mA"), (319, "rd_skirt_eave_mB")]:
        cv_sk = Canvas(1, 1, pal)
        paint_scalloped_terracotta_field(cv_sk, 0, 0, 15, 11, seed=seed_i, phase_y=1)
        # Warm 1px top flashing shadow under parapet / penthouse wall
        for x in range(16):
            cv_sk.px(x, 0, rd[5] if (x % 3 == 0) else rd[8])
        paint_dentil_eaves(cv_sk, 0, 15, eave_y=12)
        _save({"id": pid, "role": "roof_mid", "w": 1, "h": 1, "file": f"{pid}.png"}, cv_sk)

    cv_skr = Canvas(1, 1, pal)
    # Seamless continuation from `rd_l_valley_step_1x1` (`y=5`, 16px = 4 shingle courses -> same `phase_y=1`, ZERO top shadow line!)
    paint_scalloped_terracotta_field(cv_skr, 0, 0, 15, 11, seed=323, phase_y=1)
    # Shaded East hip return bevel along x=13..15
    for y in range(0, 12):
        cv_skr.px(13, y, rd[11] if (y % 2 == 0) else rd[8])
        cv_skr.px(14, y, rd[6])
        cv_skr.px(15, y, tc[4])
    paint_dentil_eaves(cv_skr, 0, 15, eave_y=12)
    cv_skr.vline(15, 12, 15, gy[6])
    _save({"id": "rd_skirt_eave_r", "role": "roof_right", "w": 1, "h": 1, "file": "rd_skirt_eave_r.png"}, cv_skr)

    # 15. L-Valley Roof Step (`x=5, y=5` bridging left wing's `y=6` skirt and right wing's `y=5` eave!)
    cv_lv = Canvas(1, 1, pal)
    paint_scalloped_terracotta_field(cv_lv, 0, 0, 15, 15, seed=329, phase_y=1)
    for x in range(16):
        cv_lv.px(x, 0, rd[5] if (x % 3 == 0) else rd[8])
    # Diagonal inner L-valley crease from (x=15, y=12) down-left to (x=11, y=15) + right eave trim at x=14..15!
    paint_dentil_eaves(cv_lv, 13, 15, eave_y=12)
    for d in range(4):
        cv_lv.px(12 - d, 12 + d, rd[4])
        cv_lv.px(11 - d, 12 + d, rd[8])
    _save({"id": "rd_l_valley_step_1x1", "role": "roof_mid", "w": 1, "h": 1, "file": "rd_l_valley_step_1x1.png"}, cv_lv)

    # 16. Penthouse 3/4 Receding Gable Cap (`4x2` = 64x32, exact 0px shingle seam into `tc_gable_front_4w`!)
    cv_gc = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(64):
            dx = int(round(abs(x - 31.5)))
            # 3/4 receding hipped gable top profile: apex ridge starts at y=4, outer corners taper to y=16
            top_y = 4 + max(0, int(round((dx - 2) * 0.40)))
            if y < top_y:
                cv_gc.px(x, y, None)
            elif y == top_y:
                cv_gc.px(x, y, tc[10] if x < 32 else rd[4])
            elif y == top_y + 1 and dx > 2:
                cv_gc.px(x, y, tc[23] if x < 32 else rd[11])
            else:
                cv_gc.px(x, y, _gable_diag_terracotta_px(cv_gc, x, y))
    _save({"id": "rd_gable_cap_4x2", "role": "tower_top", "w": 4, "h": 2, "file": "rd_gable_cap_4x2.png"}, cv_gc)

    # 17-18. Roof valley backing tiles behind lower outer 2px of `tc_gable_front_4w` (`0` pinhole guarantee!)
    cv_bl = Canvas(1, 1, pal)
    paint_scalloped_terracotta_field(cv_bl, 0, 0, 15, 15, seed=331)
    _save({"id": "rd_penthouse_back_l_1x1", "role": "roof_mid", "w": 1, "h": 1, "file": "rd_penthouse_back_l_1x1.png"}, cv_bl)

    cv_br = Canvas(1, 1, pal)
    paint_scalloped_terracotta_field(cv_br, 0, 0, 15, 15, seed=332, shade_bias=-1)
    _save({"id": "rd_penthouse_back_r_1x1", "role": "roof_mid", "w": 1, "h": 1, "file": "rd_penthouse_back_r_1x1.png"}, cv_br)

    # 19. Penthouse 2F Plaster & Timber Wall Skirt (`4x1` = 64x16)
    cv_pw = Canvas(4, 1, pal)
    # Outer 2px margins (x=0..1 and x=62..63) carry terracotta roof valley flashing so 64x16 is 100% opaque!
    paint_scalloped_terracotta_field(cv_pw, 0, 0, 63, 15, seed=335, shade_bias=-1)
    paint_plaster_panel(cv_pw, 2, 0, 61, 12, seed=45, eave_shadow=False)
    # Top 2px warm oak tie-beam soffit shadow under `tc_gable_front_4w`
    for x in range(2, 62):
        cv_pw.px(x, 0, tc[6] if (x % 4 == 0) else pl[4])
        cv_pw.px(x, 1, pl[6] if (x % 2 == 0) else pl[7])
    # Matching 3px corner oak posts (`x=2..4` and `x=59..61`) continuing down from `tc_gable_front_4w`!
    for y in range(0, 13):
        cv_pw.px(2, y, tc[13]); cv_pw.px(3, y, tc[10]); cv_pw.px(4, y, tc[6])
        cv_pw.px(59, y, tc[12]); cv_pw.px(60, y, tc[9]); cv_pw.px(61, y, tc[5])
    # Central decorative half-timber sill & twin small sunlit louver vents (x=18..25 and x=38..45)
    for vx in (17, 39):
        cv_pw.rect(vx, 2, vx + 7, 10, tc[7])
        cv_pw.rect(vx + 1, 3, vx + 6, 9, tc[11])
        for ly in (4, 6, 8):
            cv_pw.hline(vx + 2, vx + 5, ly, gd[1] if ly == 6 else tc[22])
    # Stepped lead/stone roof-flashing base (`y=13..15`) sitting squarely on lower terracotta roof!
    for x in range(2, 62):
        joint = (x % 8) == 0
        cv_pw.px(x, 13, gy[18] if not joint else gy[11])
        cv_pw.px(x, 14, gy[12] if not joint else gy[8])
        cv_pw.px(x, 15, rd[5] if (x % 2 == 0) else tc[5])
    _save({"id": "rd_penthouse_wall_4x1", "role": "tower_shaft", "w": 4, "h": 1, "file": "rd_penthouse_wall_4x1.png"}, cv_pw)

    # 20. Right-Wing Shaded East 3/4 Hip Roof Slope (`1x4` = 16x64, `hip_34`)
    cv_eh = Canvas(1, 4, pal)
    paint_scalloped_terracotta_field(cv_eh, 0, 8, 15, 59, seed=341, shade_bias=-1)
    paint_dentil_eaves(cv_eh, 0, 15, eave_y=60)
    for y in range(0, 60):
        if y < 8:
            cv_eh.hline(0, 15, y, None)
            continue
        if y < 22:
            inset = int(round((1.0 - (y - 8) / 14.0) * 14))
            x_end = 15 - inset
            if x_end < 15:
                cv_eh.hline(x_end + 1, 15, y, None)
        else:
            x_end = 15  # 42px crisp vertical East side eave (y=22..63 >= 36px)!

        rib_r = 2 if y < 44 else (2 + int(round(((y - 44) / 15.0) * 11)))
        for x in range(0, x_end + 1):
            if x < rib_r:
                # Cast shadow from adjacent 2F penthouse wall onto narrow roof valley!
                if x < 5 and y < 48:
                    cv_eh.px(x, y, rd[4] if (y % 2 == 0) else rd[5])
            elif x == rib_r:
                cv_eh.px(x, y, rd[6] if (y % 4 != 0) else rd[4])
            else:
                if x == x_end:
                    cv_eh.px(x, y, tc[4])
                else:
                    h_band = (y - 8) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_eh.px(x, y, tc[4] if not v_tick else rd[3])
                    elif h_band == 0:
                        cv_eh.px(x, y, rd[11] if not v_tick else rd[8])
                    else:
                        cv_eh.px(x, y, rd[8] if not v_tick else rd[5])
    cv_eh.vline(15, 60, 63, gy[6])
    _save(
        {
            "id": "rd_wing_east_hip_1x4",
            "role": "roof_right",
            "w": 1,
            "h": 4,
            "projection": "hip_34",
            "minSideEavePx": 36,
            "file": "rd_wing_east_hip_1x4.png",
        },
        cv_eh,
    )

    # 21. 2px Vertical AO Seam Shadow for recessed right wing (`1x2` = 16x32)
    cv_ao = Canvas(1, 2, pal)
    for y in range(32):
        cv_ao.px(0, y, gy[2] if y >= 28 else gy[6])
        cv_ao.px(1, y, gy[4] if y >= 28 else pl[0])
    _save({"id": "rd_ao_seam_right_1x2", "role": "ao_shadow", "w": 1, "h": 2, "file": "rd_ao_seam_right_1x2.png"}, cv_ao)

    # -------------------------------------------------------------------------
    # GROUP 2: 2-Tier Stepped Hip Pavilion + Clerestory Lantern (#7)
    # -------------------------------------------------------------------------
    # 22. Upper Stepped Hip Roof Left + Molded Flat-Deck Crown Cap (`2x3` = 32x48)
    cv_ul = Canvas(2, 3, pal)
    paint_scalloped_terracotta_field(cv_ul, 0, 9, 31, 43, seed=401)
    paint_dentil_eaves(cv_ul, 0, 31, eave_y=44)
    # Molded flat-deck cap on upper-right (`x=16..31, y=6..25`), open on right to join `m` & `r` seamlessly!
    paint_molded_flat_deck_well(cv_ul, 16, 6, 31, 25, open_left=False, open_right=True)
    for y in range(0, 44):
        if y < 6:
            cv_ul.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_edge = int(round((1.0 - (y - 6) / 15.0) * 16))
            if outer_edge > 0:
                cv_ul.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0
        # Diagonal hip rib from flat-deck SW corner (x=16, y=25) to outer SW eave (x=1, y=43)
        if y <= 25:
            hip_rib = 16
        else:
            hip_rib = int(round(16 * (1.0 - (y - 25) / 18.0) + 1))

        for x in range(outer_edge, hip_rib + 2):
            if y > 25 and x == hip_rib:
                cv_ul.px(x, y, gd[1] if (y % 4 == 1) else tc[23])
            elif y > 25 and x == hip_rib + 1:
                cv_ul.px(x, y, tc[21])
            elif x < hip_rib:
                if x == outer_edge:
                    cv_ul.px(x, y, tc[12] if (y % 3 == 2) else tc[22])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_ul.px(x, y, rd[11] if not v_tick else rd[7])
                    elif h_band == 0:
                        cv_ul.px(x, y, tc[23] if not v_tick else tc[21])
                    else:
                        cv_ul.px(x, y, tc[22] if not v_tick else rd[14])
    cv_ul.vline(0, 44, 47, tc[8])
    _save(
        {
            "id": "rd_upper_hip_l_2x3",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
            "file": "rd_upper_hip_l_2x3.png",
        },
        cv_ul,
    )

    # 23. Upper Stepped Hip Roof Mid + Molded Flat-Deck Crown Cap (`1x3` = 16x48)
    #     Uses `y0=9` identical to `rd_upper_hip_l_2x3` & `rd_upper_hip_r_2x3` -> 0px shingle course step!
    cv_um = Canvas(1, 3, pal)
    paint_scalloped_terracotta_field(cv_um, 0, 9, 15, 43, seed=402)
    paint_molded_flat_deck_well(cv_um, 0, 6, 15, 25, open_left=True, open_right=True)
    paint_dentil_eaves(cv_um, 0, 15, eave_y=44)
    _save({"id": "rd_upper_hip_m_1x3", "role": "roof_mid", "w": 1, "h": 3, "file": "rd_upper_hip_m_1x3.png"}, cv_um)

    # 24. Upper Stepped Hip Roof Right + Molded Flat-Deck Crown Cap (`2x3` = 32x48)
    cv_ur = Canvas(2, 3, pal)
    paint_scalloped_terracotta_field(cv_ur, 0, 9, 31, 43, seed=403)
    paint_dentil_eaves(cv_ur, 0, 31, eave_y=44)
    paint_molded_flat_deck_well(cv_ur, 0, 6, 15, 25, open_left=True, open_right=False)
    for y in range(0, 44):
        if y < 6:
            cv_ur.hline(0, 31, y, None)
            continue
        if y < 21:
            inset = int(round((1.0 - (y - 6) / 15.0) * 16))
            x_end = 31 - inset
            if x_end < 31:
                cv_ur.hline(x_end + 1, 31, y, None)
        else:
            x_end = 31
        if y <= 25:
            rib_r = 15
        else:
            rib_r = 31 - int(round(16 * (1.0 - (y - 25) / 18.0) + 1))

        for x in range(rib_r, x_end + 1):
            if y > 25 and x == rib_r:
                cv_ur.px(x, y, rd[6] if (y % 4 != 0) else rd[4])
            elif x > rib_r:
                if x == x_end:
                    cv_ur.px(x, y, tc[4])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_ur.px(x, y, tc[4] if not v_tick else rd[3])
                    elif h_band == 0:
                        cv_ur.px(x, y, rd[11] if not v_tick else rd[8])
                    else:
                        cv_ur.px(x, y, rd[8] if not v_tick else rd[5])
    cv_ur.vline(31, 44, 47, gy[6])
    _save(
        {
            "id": "rd_upper_hip_r_2x3",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
            "file": "rd_upper_hip_r_2x3.png",
        },
        cv_ur,
    )

    # 25-28. Clerestory Lantern Walls (`1x2` = 16x32, 100% opaque in roof well!)
    def _add_clerestory_flashing(cv_c: Canvas, xa: int, xb: int) -> None:
        for x in range(xa, xb + 1):
            joint = (x % 8) == 0
            cv_c.px(x, 29, gy[20] if not joint else gy[12])
            cv_c.px(x, 30, gy[14] if not joint else gy[9])
            cv_c.px(x, 31, gy[8] if not joint else tc[5])

    cv_cl = Canvas(1, 2, pal)
    paint_scalloped_terracotta_field(cv_cl, 0, 0, 1, 31, seed=411, phase_y=2)
    paint_plaster_panel(cv_cl, 2, 0, 15, 28, seed=412, eave_shadow=True)
    paint_stone_quoins(cv_cl, "left", 2, 0, 28, seed=413)
    _add_clerestory_flashing(cv_cl, 2, 15)
    _save({"id": "rd_clerestory_wall_l", "role": "wall_left", "w": 1, "h": 2, "file": "rd_clerestory_wall_l.png"}, cv_cl)

    for seed_c, pid in [(414, "rd_clerestory_wall_mA"), (415, "rd_clerestory_wall_mB")]:
        cv_cm = Canvas(1, 2, pal)
        paint_plaster_panel(cv_cm, 0, 0, 15, 28, seed=seed_c, eave_shadow=True)
        _add_clerestory_flashing(cv_cm, 0, 15)
        _save({"id": pid, "role": "wall_mid", "w": 1, "h": 2, "file": f"{pid}.png"}, cv_cm)

    cv_cr = Canvas(1, 2, pal)
    paint_scalloped_terracotta_field(cv_cr, 14, 0, 15, 31, seed=416, phase_y=2, shade_bias=-2)
    paint_plaster_panel(cv_cr, 0, 0, 13, 28, seed=417, eave_shadow=True)
    paint_stone_quoins(cv_cr, "right", 13, 0, 28, seed=418)
    _add_clerestory_flashing(cv_cr, 0, 13)
    _save({"id": "rd_clerestory_wall_r", "role": "wall_right", "w": 1, "h": 2, "file": "rd_clerestory_wall_r.png"}, cv_cr)

    # 29. Upper Clerestory 3-Light Arched Lantern Window (`2x2` = 32x32, `upper` overlay)
    cv_cw = Canvas(2, 2, pal)
    # Sculpted continuous limestone arcade hood-mould (x=3..28, y=5..8)
    cv_cw.rect(3, 5, 28, 6, pl[12])
    cv_cw.rect(3, 6, 28, 7, pl[9])
    cv_cw.rect(3, 7, 28, 8, pl[4])
    for jx in (11, 20):
        cv_cw.px(jx, 6, pl[3]); cv_cw.px(jx, 7, gy[9])
    # 3 arched warm-lit clerestory lancets separated by dressed limestone colonnettes
    cv_cw.rect(4, 8, 27, 22, tc[4])
    for lx0, lx1 in [(5, 10), (13, 18), (21, 26)]:
        fill_lit_glass(cv_cw, lx0, 10, lx1, 21)
        # Rounded arch head inside each lancet
        fill_lit_glass(cv_cw, lx0 + 1, 9, lx1 - 1, 9)
        cv_cw.px(lx0, 9, tc[6]); cv_cw.px(lx1, 9, tc[6])
        # Delicate horizontal lead muntin bar across lancet
        cv_cw.hline(lx0, lx1, 15, tc[8])
    # Colonnette mullions (`x=11..12` and `x=19..20`) + outer stone jambs
    for mx in (4, 11, 19, 27):
        cv_cw.vline(mx, 8, 22, pl[9] if mx < 27 else pl[4])
        if mx in (11, 19):
            cv_cw.vline(mx + 1, 8, 22, pl[4])
            cv_cw.px(mx, 9, pl[12])  # tiny capital highlight
    # Projecting stone sill + corbels (y=22..25)
    cv_cw.rect(2, 22, 29, 22, pl[12])
    cv_cw.rect(2, 23, 29, 23, pl[8])
    cv_cw.rect(3, 24, 28, 24, pl[3])
    for cx_b in (5, 15, 25):
        cv_cw.rect(cx_b, 25, cx_b + 1, 25, gy[9])
    cv_cw.add_drop_shadow(shd_wall)
    _save({"id": "rd_win_clerestory_lantern_2w", "role": "window", "w": 2, "h": 2, "file": "rd_win_clerestory_lantern_2w.png"}, cv_cw)

    # 30. Lower Stepped Hip Roof West Wing (`2x4` = 32x64, `hip_34`)
    cv_lw = Canvas(2, 4, pal)
    paint_scalloped_terracotta_field(cv_lw, 0, 9, 31, 59, seed=421)
    paint_ridge_roll(cv_lw, 24, 31, ridge_y=6)
    paint_dentil_eaves(cv_lw, 0, 31, eave_y=60)
    for y in range(0, 60):
        if y < 6:
            cv_lw.hline(0, 31, y, None)
            continue
        if y < 22:
            outer_edge = int(round((1.0 - (y - 6) / 16.0) * 25))
            if outer_edge > 0:
                cv_lw.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0  # 42px vertical West side eave (y=22..63 >= 38px)!
        t_rib = (y - 6) / 53.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                cv_lw.px(x, y, gd[1] if (y % 4 == 1) else tc[23])
            elif x == hip_rib + 1:
                cv_lw.px(x, y, tc[21] if (y % 4 != 0) else rd[13])
            elif x == hip_rib + 2 and y >= 8:
                cv_lw.px(x, y, rd[8] if (y % 4 == 0) else rd[12])
            elif x < hip_rib:
                if x == outer_edge:
                    cv_lw.px(x, y, tc[12] if (y % 3 == 2) else tc[22])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_lw.px(x, y, rd[11] if not v_tick else rd[7])
                    elif h_band == 0:
                        cv_lw.px(x, y, tc[23] if not v_tick else tc[21])
                    else:
                        cv_lw.px(x, y, tc[22] if not v_tick else rd[14])
    cv_lw.vline(0, 60, 63, tc[8])
    _save(
        {
            "id": "rd_lower_hip_west_2x4",
            "role": "roof_left",
            "w": 2,
            "h": 4,
            "projection": "hip_34",
            "minSideEavePx": 38,
            "file": "rd_lower_hip_west_2x4.png",
        },
        cv_lw,
    )

    # 31-32. Lower Stepped Hip Roof Center Skirt (`1x2` = 16x32, seamlessly joins `rd_lower_hip_west/east` y=32..63!)
    for seed_ls, pid in [(425, "rd_lower_skirt_mid_mA"), (429, "rd_lower_skirt_mid_mB")]:
        cv_ls = Canvas(1, 2, pal)
        paint_scalloped_terracotta_field(cv_ls, 0, 0, 15, 27, seed=seed_ls, phase_y=23)
        # Crisp 2px warm cast shadow from clerestory flashing ledge above
        for x in range(16):
            cv_ls.px(x, 0, rd[5] if (x % 2 == 0) else tc[6])
            cv_ls.px(x, 1, rd[8] if (x % 3 != 0) else rd[11])
        paint_dentil_eaves(cv_ls, 0, 15, eave_y=28)
        _save({"id": pid, "role": "roof_mid", "w": 1, "h": 2, "file": f"{pid}.png"}, cv_ls)

    # 33. Lower Stepped Hip Roof East Wing with 3/4 Clerestory Cast Shadow (`2x4` = 32x64, `hip_34`)
    cv_le = Canvas(2, 4, pal)
    paint_scalloped_terracotta_field(cv_le, 0, 9, 31, 59, seed=431)
    # Realistic 3/4 diagonal cast shadow thrown by taller clerestory drum across x=0..11, y=9..37!
    for sy in range(9, 38):
        sw_max = max(0, 12 - max(0, (sy - 28)))
        if sw_max > 0:
            paint_scalloped_terracotta_field(cv_le, 0, sy, sw_max - 1, sy, seed=431, phase_y=sy - 9, shade_bias=-2)
    paint_ridge_roll(cv_le, 0, 7, ridge_y=6)
    paint_dentil_eaves(cv_le, 0, 31, eave_y=60)
    for y in range(0, 60):
        if y < 6:
            cv_le.hline(0, 31, y, None)
            continue
        if y < 22:
            inset = int(round((1.0 - (y - 6) / 16.0) * 25))
            x_end = 31 - inset
            if x_end < 31:
                cv_le.hline(x_end + 1, 31, y, None)
        else:
            x_end = 31
        t_rib = (y - 6) / 53.0
        rib_r = 31 - int(round(26 * (1.0 - t_rib) + 1 * t_rib))
        for x in range(max(0, rib_r - 1), x_end + 1):
            if x == rib_r - 1:
                cv_le.px(x, y, tc[19] if (y % 4 != 0) else rd[12])
            elif x == rib_r:
                cv_le.px(x, y, rd[6] if (y % 4 != 0) else rd[4])
            elif x > rib_r:
                if x == x_end:
                    cv_le.px(x, y, tc[4])
                else:
                    h_band = (y - 6) % 3
                    v_tick = ((x + (y // 3) * 2) % 4) == 0
                    if h_band == 2:
                        cv_le.px(x, y, tc[4] if not v_tick else rd[3])
                    elif h_band == 0:
                        cv_le.px(x, y, rd[11] if not v_tick else rd[8])
                    else:
                        cv_le.px(x, y, rd[8] if not v_tick else rd[5])
    cv_le.vline(31, 60, 63, gy[6])
    _save(
        {
            "id": "rd_lower_hip_east_2x4",
            "role": "roof_right",
            "w": 2,
            "h": 4,
            "projection": "hip_34",
            "minSideEavePx": 38,
            "file": "rd_lower_hip_east_2x4.png",
        },
        cv_le,
    )

    # -------------------------------------------------------------------------
    # GROUP 3: Central Square Watchtower Keep Rising Above Twin Low Wings (#8)
    # -------------------------------------------------------------------------
    # 34. Watchtower Hipped Roof + Recessed Rectangular Lookout Well (`4x3` = 64x48, `pavilion_34`)
    #     - Roof spans x=1..62 (`w_roof = 62px`), vertical side-eaves y=13..35 (`>= 18px >= 16px`).
    #     - Shaft collar below (`y=36..47`) spans x=5..58 (`w_shaft = 54px` -> overhang = 8px!).
    cv_tc = Canvas(4, 3, pal)
    paint_scalloped_terracotta_field(cv_tc, 1, 5, 62, 32, seed=501)
    # Image 6 #8 iconic elongated rectangular lookout deck well (`x=22..41, y=4..22`) in roof center!
    paint_molded_flat_deck_well(cv_tc, 22, 4, 41, 22, open_left=False, open_right=False)
    for y in range(0, 33):
        if y < 3:
            cv_tc.hline(0, 63, y, None)
            continue
        if y == 3:
            cv_tc.hline(0, 21, y, None)
            cv_tc.hline(22, 41, y, tc[10])
            cv_tc.hline(42, 63, y, None)
            continue
        if y < 14:
            inset = int(round((1.0 - (y - 4) / 10.0) * 20))
            xl = 1 + inset
            xr = 62 - inset
            if xl > 0:
                cv_tc.hline(0, xl - 1, y, None)
            if xr < 63:
                cv_tc.hline(xr + 1, 63, y, None)
        else:
            xl, xr = 1, 62
            cv_tc.px(0, y, None)
            cv_tc.px(63, y, None)

        # West sunlit hip facet (`xl .. rib_l`) & East shaded hip facet (`rib_r .. xr`)
        if y <= 22:
            rib_l, rib_r = 21, 42
        else:
            t_b = (y - 22) / 10.0
            rib_l = int(round(21 * (1.0 - t_b) + 2 * t_b))
            rib_r = int(round(42 * (1.0 - t_b) + 61 * t_b))

        for x in range(xl, min(22, rib_l + 2)):
            if x == rib_l and y > 22:
                cv_tc.px(x, y, gd[1] if (y % 3 == 0) else tc[23])
            elif x < rib_l:
                if x == xl:
                    cv_tc.px(x, y, tc[12] if (y % 3 == 2) else tc[22])
                else:
                    hb = (y - 4) % 3
                    vt = ((x + y) % 4) == 0
                    cv_tc.px(x, y, tc[23] if hb == 0 else (rd[11] if (hb == 2 and vt) else tc[21]))

        for x in range(max(42, rib_r - 1), xr + 1):
            if x == rib_r and y > 22:
                cv_tc.px(x, y, rd[5])
            elif x > rib_r:
                if x == xr:
                    cv_tc.px(x, y, tc[4])
                else:
                    hb = (y - 4) % 3
                    vt = ((x + y) % 4) == 0
                    cv_tc.px(x, y, rd[11] if hb == 0 else (tc[4] if (hb == 2 and vt) else rd[8]))

    # Corbelled watchtower stone cornice & dentil eaves (`y=33..35`, x=1..62)
    paint_dentil_eaves(cv_tc, 1, 62, eave_y=32)
    cv_tc.vline(1, 32, 35, tc[8])
    cv_tc.vline(62, 32, 35, gy[6])

    # Upper Square Watchtower Shaft Collar (`y=36..47`, `x=5..58` -> 54px wide, exact 8px roof overhang!)
    paint_plaster_panel(cv_tc, 5, 36, 58, 47, seed=505, eave_shadow=True)
    paint_stone_quoins(cv_tc, "left", 5, 36, 47, seed=506)
    paint_stone_quoins(cv_tc, "right", 58, 36, 47, seed=507)
    _save(
        {
            "id": "rd_watchtower_crown_4x3",
            "role": "tower_top",
            "w": 4,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
            "requireOverhang": True,
            "file": "rd_watchtower_crown_4x3.png",
        },
        cv_tc,
    )

    # 35. Central Square Watchtower Shaft (`4x2` = 64x32, `x=5..58` matching crown collar!)
    cv_ts = Canvas(4, 2, pal)
    paint_plaster_panel(cv_ts, 5, 0, 58, 31, seed=511, eave_shadow=False)
    paint_stone_quoins(cv_ts, "left", 5, 0, 31, seed=512)
    paint_stone_quoins(cv_ts, "right", 58, 0, 31, seed=513)
    # Moulded stone stringcourse belt across x=5..58 at y=28..30
    for x in range(5, 59):
        j = (x % 8) == 0
        cv_ts.px(x, 28, gy[21] if not j else gy[13])
        cv_ts.px(x, 29, pl[6] if not j else gy[10])
        cv_ts.px(x, 30, gy[10])
    _save({"id": "rd_watchtower_shaft_4x2", "role": "tower_shaft", "w": 4, "h": 2, "file": "rd_watchtower_shaft_4x2.png"}, cv_ts)

    # 36. Twin Arched Watchtower Belfry Window (`2x2` = 32x32, `upper` overlay on `x=5..6, y=3..4`)
    cv_tw = Canvas(2, 2, pal)
    # Twin sculpted stone archivolts (`x=3..28, y=3..23`)
    cv_tw.rect(3, 4, 28, 6, gy[20])
    cv_tw.rect(5, 3, 13, 4, gy[22])
    cv_tw.rect(18, 3, 26, 4, gy[22])
    cv_tw.rect(4, 6, 27, 22, tc[4])
    for lx0, lx1 in [(6, 13), (18, 25)]:
        fill_lit_glass(cv_tw, lx0, 8, lx1, 21)
        fill_lit_glass(cv_tw, lx0 + 1, 6, lx1 - 1, 7)
        # Iron watch-bell louver bars across upper arch
        cv_tw.hline(lx0, lx1, 11, tc[6])
        cv_tw.hline(lx0, lx1, 16, tc[8])
    # Central stone column mullion (`x=14..17`) + outer dressed jambs (`x=4..5`, `x=26..27`)
    for mx0, mx1, hi_c, lo_c in [(4, 5, gy[20], gy[14]), (14, 17, gy[21], gy[13]), (26, 27, gy[16], gy[10])]:
        cv_tw.rect(mx0, 6, mx0, 22, hi_c)
        cv_tw.rect(mx0 + 1, 6, mx1, 22, lo_c)
    # Corbelled stone watch-balcony sill (`y=22..26`)
    cv_tw.rect(2, 22, 29, 22, gy[23])
    cv_tw.rect(2, 23, 29, 24, gy[17])
    cv_tw.rect(3, 25, 28, 25, gy[11])
    for bx in (5, 15, 25):
        cv_tw.rect(bx, 26, bx + 1, 27, gy[8])
    cv_tw.add_drop_shadow(shd_wall)
    _save({"id": "rd_win_watchtower_belfry_2w", "role": "window", "w": 2, "h": 2, "file": "rd_win_watchtower_belfry_2w.png"}, cv_tw)

    # 37. Watchtower Roof-Saddle & Continuous Front Terracotta Skirt (`4x3` = 64x48, Image 6 #8!)
    #     - `y=0..5`: tower shaft `x=5..58` rises above wing ridge line `y=6` (`x=0..4, 59..63` sky).
    #     - `y=6..27`: tower lower saddle wall (`x=5..58`) flanked by wing roof ridge & shingles (`x=0..4`, `x=59..63`)!
    #     - `y=28..47`: unbroken scalloped terracotta roof skirt (`y=28..43`) + 4px dentil eaves (`y=44..47`)!
    cv_sd = Canvas(4, 3, pal)
    paint_scalloped_terracotta_field(cv_sd, 0, 9, 63, 43, seed=102, phase_x=0)
    # Continuous 3/4 diagonal East tower shadow starting at `x=59..63, y=9..27` and flowing into `x=8` (`rd_wing_roof_shadow_1x3`)!
    paint_scalloped_terracotta_field(cv_sd, 59, 9, 63, 27, seed=102, phase_x=0, shade_bias=-2)
    paint_ridge_roll(cv_sd, 0, 4, ridge_y=6)
    paint_ridge_roll(cv_sd, 59, 63, ridge_y=6)
    for x in range(59, 64):
        cv_sd.px(x, 6, tc[5])
        cv_sd.px(x, 7, tc[12] if (x % 4 != 0) else tc[9])
        cv_sd.px(x, 8, rd[4])
    paint_dentil_eaves(cv_sd, 0, 63, eave_y=44)

    # Paint square tower lower shaft (`x=5..58, y=0..24`) + stepped stone roof-saddle flashing (`y=25..27`)
    paint_plaster_panel(cv_sd, 5, 0, 58, 24, seed=522, eave_shadow=False)
    paint_stone_quoins(cv_sd, "left", 5, 0, 24, seed=523)
    paint_stone_quoins(cv_sd, "right", 58, 0, 24, seed=524)
    # Small carved stone slit-niches (`x=20..22` & `x=41..43`, `y=7..17`) adding fortress scale without clutter
    for sx in (20, 41):
        cv_sd.rect(sx - 1, 6, sx + 3, 18, pl[6])
        cv_sd.rect(sx, 7, sx + 2, 17, tc[4])
        cv_sd.vline(sx + 1, 8, 16, tc[2])
        cv_sd.hline(sx - 1, sx + 3, 18, gy[19])
    # Stepped lead/limestone roof-saddle flashing (`x=4..59, y=25..27`) + 2px roof cast shadow (`y=28..29`)
    for x in range(4, 60):
        j = (x % 8) == 0
        cv_sd.px(x, 25, gy[21] if not j else gy[13])
        cv_sd.px(x, 26, gy[15] if not j else gy[10])
        cv_sd.px(x, 27, gy[9])
        cv_sd.px(x, 28, rd[5] if (x % 2 == 0) else tc[6])
        cv_sd.px(x, 29, rd[8] if (x % 3 != 0) else rd[11])
    _save({"id": "rd_watchtower_saddle_4x3", "role": "tower_shaft", "w": 4, "h": 3, "file": "rd_watchtower_saddle_4x3.png"}, cv_sd)

    # 38. Right Wing Roof Bay with 3/4 Watchtower Cast Shadow (`1x3` = 16x48, `roof_mid`)
    cv_ws = Canvas(1, 3, pal)
    paint_scalloped_terracotta_field(cv_ws, 0, 9, 15, 43, seed=102, phase_x=0)
    # Diagonal 3/4 tower shadow continuing seamlessly from `x=63, y=27` across `x=0..9, y=9..27`!
    for sy in range(9, 28):
        sw_lim = max(0, min(10, 28 - sy))
        if sw_lim > 0:
            paint_scalloped_terracotta_field(cv_ws, 0, sy, sw_lim - 1, sy, seed=102, phase_y=sy - 9, shade_bias=-2)
    paint_ridge_roll(cv_ws, 0, 15, ridge_y=6)
    # Darken left half of ridge roll (`x=0..9`) where tower casts shadow
    for x in range(0, 10):
        cv_ws.px(x, 6, tc[5])
        cv_ws.px(x, 7, tc[12] if (x % 4 != 0) else tc[9])
        cv_ws.px(x, 8, rd[4])
    paint_dentil_eaves(cv_ws, 0, 15, eave_y=44)
    _save({"id": "rd_wing_roof_shadow_1x3", "role": "roof_mid", "w": 1, "h": 3, "file": "rd_wing_roof_shadow_1x3.png"}, cv_ws)

    return authored


# =============================================================================
# BUILD THE 3 MULTI-LEVEL ROOF ARCHETYPE RECIPES (IMAGE 6 #11, #7, #8)
# =============================================================================


def build_three_house_recipes() -> list[tuple[str, BuildingRecipe, tuple[int, int]]]:
    out: list[tuple[str, BuildingRecipe, tuple[int, int]]] = []

    # -------------------------------------------------------------------------
    # 1. `house_01_cobble_roofdeck` (10w x 9h — Image 6 #11!)
    #    L-Gable House with Walkable Cobblestone Rooftop Terrace + Low Stone Parapet
    # -------------------------------------------------------------------------
    stamps_1: list[dict[str, Any]] = [
        # West 3/4 sloped terracotta hip skirt alongside rooftop terrace (x=0, y=2..6)
        {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 2},

        # Walkable Cobblestone Rooftop Terrace (`lower` intact cobble deck + `upper` stone parapet!)
        # North stone parapet edge + cobble strip (x=1..4, y=2)
        {"part": "rd_parapet_north_nw_1x1", "x": 1, "y": 2},
        {"part": "rd_parapet_north_m_1x1", "x": 2, "y": 2},
        {"part": "rd_parapet_north_m_1x1", "x": 3, "y": 2},
        {"part": "rd_parapet_north_ne_1x1", "x": 4, "y": 2},

        # Intact walkable cobblestone floor on `lower` across x=1..4, y=3..5 (12 opaque cells, 4 variants!)
        {"part": "rd_cobble_deck_mA", "x": 1, "y": 3},
        {"part": "rd_cobble_deck_mC", "x": 2, "y": 3},
        {"part": "rd_cobble_deck_mB", "x": 3, "y": 3},
        {"part": "rd_cobble_deck_mD", "x": 4, "y": 3},
        {"part": "rd_cobble_deck_mD", "x": 1, "y": 4},
        {"part": "rd_cobble_deck_mB", "x": 2, "y": 4},
        {"part": "rd_cobble_deck_mD", "x": 3, "y": 4},
        {"part": "rd_cobble_deck_mA", "x": 4, "y": 4},
        {"part": "rd_cobble_deck_mB", "x": 1, "y": 5},
        {"part": "rd_cobble_deck_mA", "x": 2, "y": 5},
        {"part": "rd_cobble_deck_mC", "x": 3, "y": 5},
        {"part": "rd_cobble_deck_mB", "x": 4, "y": 5},

        # Transparent-interior `upper` West, East & South low cut-stone parapet walls!
        {"part": "rd_parapet_west_1x1", "x": 1, "y": 3},
        {"part": "rd_parapet_west_1x1", "x": 1, "y": 4},
        {"part": "rd_parapet_east_1x1", "x": 4, "y": 3},
        {"part": "rd_parapet_east_1x1", "x": 4, "y": 4},
        {"part": "rd_parapet_south_sw_1x1", "x": 1, "y": 5},
        {"part": "rd_parapet_south_m_1x1", "x": 2, "y": 5},
        {"part": "rd_parapet_south_m_1x1", "x": 3, "y": 5},
        {"part": "rd_parapet_south_se_1x1", "x": 4, "y": 5},

        # Lower front terracotta eave skirt under cobblestone terrace (x=1..5, y=6)
        {"part": "rd_skirt_eave_mA", "x": 1, "y": 6},
        {"part": "rd_skirt_eave_mB", "x": 2, "y": 6},
        {"part": "rd_skirt_eave_mA", "x": 3, "y": 6},
        {"part": "rd_skirt_eave_mB", "x": 4, "y": 6},
        {"part": "rd_skirt_eave_r", "x": 5, "y": 6},

        # Elevated 2F Cross-Gable Penthouse on Right Wing (x=5..8, y=0..4) + East Hip Slope (x=9, y=2..5)
        {"part": "rd_gable_cap_4x2", "x": 5, "y": 0},
        {"part": "rd_penthouse_back_l_1x1", "x": 5, "y": 3},
        {"part": "rd_penthouse_back_r_1x1", "x": 8, "y": 3},
        {"part": "tc_gable_front_4w", "x": 5, "y": 2},
        {"part": "rd_penthouse_wall_4x1", "x": 5, "y": 4},
        {"part": "rd_wing_east_hip_1x4", "x": 9, "y": 2},

        # Right-wing lower terracotta roof skirt stepping 1 tile north (x=5..8, y=5)
        {"part": "rd_l_valley_step_1x1", "x": 5, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 6, "y": 5},
        {"part": "rd_skirt_eave_mB", "x": 7, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 8, "y": 5},

        # Forward Left-Wing 1F Stone Wall (x=0..5, y=7..8, grounded at y=8!)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},

        # Recessed Right-Wing 1F Stone Wall (x=6..9, y=6..7, grounded at y=7 — L-footprint!)
        {
            "macro": "wall_span", "x": 6, "y": 6, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 7, "y": 6},
    ]
    r1 = BuildingRecipe(
        id="rd-house-01-cobble-roofdeck",
        name="석조 난간 조약돌 옥상 테라스 L자 박공 저택 (10×9)",
        style="06_rooftop_deck_stepped",
        archetype="l_gable_cobble_roofdeck",
        mood="warm_terrace_evening",
        width=10,
        height=9,
        stamps=tuple(stamps_1),
        door_events=(
            DoorEventSpec(
                x=3, y=7, w=2, h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 3, "dy": 8, "w": 2, "h": 1},
        tags=("06_rooftop_deck_stepped", "layered-2l", "cobble_roofdeck", "l_gable"),
        params={"w": 10, "h": 9, "deck_tiles": "4x3", "ref": "Image6_#11"},
    )
    out.append(("house_01_cobble_roofdeck", r1, (3, 8)))

    # -------------------------------------------------------------------------
    # 2. `house_02_tiered_hip_hall` (10w x 9h — Image 6 #7!)
    #    2-Tier Stepped Hip Pavilion (Wedding-Cake / Clerestory Roof) + Upper Windowed Band
    # -------------------------------------------------------------------------
    stamps_2: list[dict[str, Any]] = [
        # Upper Tier Stepped Hip Roof + Molded Flat-Deck Crown Cap (x=2..7, y=0..2)
        {"part": "rd_upper_hip_l_2x3", "x": 2, "y": 0},
        {"part": "rd_upper_hip_m_1x3", "x": 4, "y": 0},
        {"part": "rd_upper_hip_m_1x3", "x": 5, "y": 0},
        {"part": "rd_upper_hip_r_2x3", "x": 6, "y": 0},

        # Lower Tier West & East Hip Roof Wings wrapping around Clerestory (x=0..1 & x=8..9, y=3..6)
        {"part": "rd_lower_hip_west_2x4", "x": 0, "y": 3},
        {"part": "rd_lower_hip_east_2x4", "x": 8, "y": 3},

        # Elevated Upper Clerestory Lantern Wall (`lower` intact masonry, x=2..7, y=3..4)
        {
            "macro": "wall_span", "x": 2, "y": 3, "w": 6,
            "left": "rd_clerestory_wall_l",
            "mids": ["rd_clerestory_wall_mA", "rd_clerestory_wall_mB"],
            "right": "rd_clerestory_wall_r",
        },
        # Upper Clerestory Arched Lantern Windows (`upper` transparent overlays, x=3..6, y=3..4)
        {"part": "rd_win_clerestory_lantern_2w", "x": 3, "y": 3},
        {"part": "rd_win_clerestory_lantern_2w", "x": 5, "y": 3},

        # Lower Tier Front Terracotta Skirt below Clerestory Flashing (x=2..7, y=5..6)
        {"part": "rd_lower_skirt_mid_mA", "x": 2, "y": 5},
        {"part": "rd_lower_skirt_mid_mB", "x": 3, "y": 5},
        {"part": "rd_lower_skirt_mid_mA", "x": 4, "y": 5},
        {"part": "rd_lower_skirt_mid_mB", "x": 5, "y": 5},
        {"part": "rd_lower_skirt_mid_mA", "x": 6, "y": 5},
        {"part": "rd_lower_skirt_mid_mB", "x": 7, "y": 5},

        # Main 1F Noble Dressed Ashlar Hall Wall (x=0..9, y=7..8, grounded!)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 10,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 7},
    ]
    r2 = BuildingRecipe(
        id="rd-house-02-tiered-hip-hall",
        name="2단 계단식 모임지붕 채광창 회관 (10×9)",
        style="06_rooftop_deck_stepped",
        archetype="tiered_hip_clerestory_pavilion",
        mood="civic_lantern_glow",
        width=10,
        height=9,
        stamps=tuple(stamps_2),
        door_events=(
            DoorEventSpec(
                x=4, y=7, w=2, h=2,
                cavity_part="cavity_double_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
            ),
        ),
        door={"dx": 4, "dy": 8, "w": 2, "h": 1},
        tags=("06_rooftop_deck_stepped", "layered-2l", "stepped_hip", "clerestory_lantern"),
        params={"w": 10, "h": 9, "clerestory_w": 6, "ref": "Image6_#7"},
    )
    out.append(("house_02_tiered_hip_hall", r2, (4, 8)))

    # -------------------------------------------------------------------------
    # 3. `house_03_central_tower_wings` (12w x 10h — Image 6 #8!)
    #    Central Tall Square Watchtower Keep Rising Above Twin Low Wings
    # -------------------------------------------------------------------------
    stamps_3: list[dict[str, Any]] = [
        # Central Square Watchtower Crown Roof + Recessed Lookout Well (x=4..7, y=0..2)
        {"part": "rd_watchtower_crown_4x3", "x": 4, "y": 0},

        # Central Square Watchtower Upper Shaft (`lower`) + Twin Arched Belfry Windows (`upper`) (x=4..7, y=3..4)
        {"part": "rd_watchtower_shaft_4x2", "x": 4, "y": 3},
        {"part": "rd_win_watchtower_belfry_2w", "x": 5, "y": 3},

        # Left Low Wing Terracotta Roof (x=0..3, y=5..7)
        {"part": "tc_roof_hip_l", "x": 0, "y": 5},
        {"part": "tc_roof_hip_mA", "x": 2, "y": 5},
        {"part": "tc_roof_hip_mB", "x": 3, "y": 5},

        # Central Square Watchtower Roof-Saddle + Unbroken Front Terracotta Skirt (x=4..7, y=5..7)
        {"part": "rd_watchtower_saddle_4x3", "x": 4, "y": 5},

        # Right Low Wing Terracotta Roof with 3/4 Tower Cast Shadow (x=8..11, y=5..7)
        {"part": "rd_wing_roof_shadow_1x3", "x": 8, "y": 5},
        {"part": "tc_roof_hip_mB", "x": 9, "y": 5},
        {"part": "tc_roof_hip_r", "x": 10, "y": 5},

        # Unified 12w 1F Guardhouse & Twin-Wing Stone Wall (x=0..11, y=8..9, grounded!)
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 12,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 4, "y": 8},
        {"part": "cavity_arch_2x2", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 7, "y": 8},
        {"part": "tc_win_casement_lit_2w", "x": 9, "y": 8},
    ]
    r3 = BuildingRecipe(
        id="rd-house-03-central-tower-wings",
        name="양익 단층동 위 중앙 사각 망루 본관 (12×10)",
        style="06_rooftop_deck_stepped",
        archetype="central_square_watchtower_wings",
        mood="watchtower_beacon_lit",
        width=12,
        height=10,
        stamps=tuple(stamps_3),
        door_events=(
            DoorEventSpec(
                x=5, y=8, w=2, h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 5, "dy": 9, "w": 2, "h": 1},
        tags=("06_rooftop_deck_stepped", "layered-2l", "central_watchtower", "twin_low_wings"),
        params={"w": 12, "h": 10, "tower_w": 4, "wing_w": 4, "ref": "Image6_#8"},
    )
    out.append(("house_03_central_tower_wings", r3, (5, 9)))

    return out


# =============================================================================
# GRASS + 24x32 HERO SCENE COMPOSITING, 2X ANIMATED GIF & 2X QA SHOWCASE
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

    dx_t, dy_t = hero_door_tile
    hx = bx0 + dx_t * TILE_SIZE + 4  # centered in 2-tile (32px) doorway
    hy = by0 + (dy_t + 1) * TILE_SIZE - 12  # planted cleanly on turf in front of threshold
    scene.alpha_composite(hero_im, (hx, hy))
    return scene


def build_house_01_door_gif(
    comp_h1: CompiledLayeredBuilding,
    hero_door_tile: tuple[int, int],
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Render 2x nearest-neighbor animated door GIF of `house_01_cobble_roofdeck` with 24x32 hero."""
    dev = comp_h1.recipe.door_events[0]
    strip = Image.open(PARTS_V2_DIR / f"{dev.door_strip}.png").convert("RGBA")

    frames_2x: list[Image.Image] = []
    seq = [0, 0, 1, 2, 3, 3, 2, 1]
    durations = [420, 220, 140, 140, 420, 220, 140, 140]

    for fi in seq:
        bldg_f = comp_h1.cavity_image.copy()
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

        # Place hero right beside the swinging door threshold so the open cavity & swing are 100% clear!
        dx_t, dy_t = hero_door_tile
        hx = bx0 + dx_t * TILE_SIZE - 18
        hy = by0 + (dy_t + 1) * TILE_SIZE - 12
        sc.alpha_composite(hero_im, (hx, hy))

        sc_2x = sc.resize((sc.width * 2, sc.height * 2), Image.Resampling.NEAREST).convert("RGB")
        frames_2x.append(sc_2x)

    quantized = [
        f.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for f in frames_2x
    ]
    quantized[0].save(
        out_gif,
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def render_qa_showcase(
    house_scenes: list[tuple[str, str, Image.Image, CompiledLayeredBuilding]],
    out_path: Path,
) -> None:
    """Render 2x zoomed QA showcase of all 3 houses + rooftop-deck / stepped-hip / watchtower parts."""
    Z = 2
    bg_col = (20, 23, 28, 255)
    card_bg = (31, 36, 44, 255)
    chk_a = (44, 49, 60, 255)
    chk_b = (56, 62, 74, 255)

    def _load_p(name: str) -> Image.Image:
        return Image.open(PARTS_DIR / name).convert("RGBA")

    def _paste_z(canvas: Image.Image, im: Image.Image, x: int, y: int, checker: bool = True) -> tuple[int, int]:
        zw, zh = im.width * Z, im.height * Z
        if checker:
            patch = Image.new("RGBA", (zw, zh), chk_a)
            dp = ImageDraw.Draw(patch)
            step = 8 * Z
            for py in range(0, zh, step):
                for px in range(0, zw, step):
                    if ((px // step) + (py // step)) % 2 == 1:
                        dp.rectangle([px, py, px + step - 1, py + step - 1], fill=chk_b)
            canvas.paste(patch, (x, y))
        zim = im.resize((zw, zh), Image.Resampling.NEAREST)
        canvas.alpha_composite(zim, (x, y))
        return zw, zh

    zoomed_houses = [
        (stem, title, sc.resize((sc.width * Z, sc.height * Z), Image.Resampling.NEAREST), comp)
        for stem, title, sc, comp in house_scenes
    ]

    W = 1360
    H = 980
    sheet = Image.new("RGBA", (W, H), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (20, 14),
        "06_ROOFTOP_DECK_STEPPED - 2x QA SHOWCASE (pv=0, av=0, #000=0, 2-Layer Cobble Deck + Stepped Hip + Watchtower)",
        fill=(244, 221, 204),
        font=font,
    )

    # Top Row: 3 Assembled Multi-Level Houses on Beodeul Grass with 24x32 Hero (2x Zoom)
    cx = 16
    top_card_h = 492
    for stem, _title, zim, comp in zoomed_houses:
        cw = zim.width + 32
        draw.rectangle([cx, 40, cx + cw, 40 + top_card_h], fill=card_bg, outline=(88, 98, 112))
        draw.text((cx + 12, 48), stem, fill=(244, 221, 204), font=font)
        stats = (
            f"{comp.recipe.width}x{comp.recipe.height}t | "
            f"L:{comp.lower_only_cells} U:{comp.upper_only_cells} 2L:{comp.dual_layer_cells} "
            f"diff:{comp.pixel_diff_vs_flat}"
        )
        draw.text((cx + 12, 64), stats, fill=(176, 192, 210), font=font)
        py = 86 + (top_card_h - 94 - zim.height) // 2
        sheet.alpha_composite(zim, (cx + 16, py))
        cx += cw + 14

    # Bottom Row Panel A: Walkable Cobblestone Deck (`lower`) vs Stone Parapet (`upper`) 2-Layer Proof!
    p_y0 = 548
    p_h = 416
    draw.rectangle([16, p_y0, 456, p_y0 + p_h], fill=card_bg, outline=(88, 98, 112))
    draw.text((28, p_y0 + 10), "A) #11 Walkable Cobble Deck (Lower) + Stone Parapet (Upper)", fill=(244, 221, 204), font=font)

    # Build 4x3 lower cobble grid + 4x4 upper parapet frame + combined terrace
    deck_lo = Image.new("RGBA", (64, 48), (0, 0, 0, 0))
    cob_pat = [
        ["rd_cobble_deck_mA.png", "rd_cobble_deck_mC.png", "rd_cobble_deck_mB.png", "rd_cobble_deck_mD.png"],
        ["rd_cobble_deck_mD.png", "rd_cobble_deck_mB.png", "rd_cobble_deck_mD.png", "rd_cobble_deck_mA.png"],
        ["rd_cobble_deck_mB.png", "rd_cobble_deck_mA.png", "rd_cobble_deck_mC.png", "rd_cobble_deck_mB.png"],
    ]
    for gy_i in range(3):
        for gx_i in range(4):
            deck_lo.alpha_composite(_load_p(cob_pat[gy_i][gx_i]), (gx_i * 16, gy_i * 16))
    draw.text((28, p_y0 + 36), "Lower (4x3 Cobble):", fill=(190, 198, 210), font=font)
    _paste_z(sheet, deck_lo, 28, p_y0 + 54)

    par_up = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    par_up.alpha_composite(_load_p("rd_parapet_north_nw_1x1.png"), (0, 0))
    par_up.alpha_composite(_load_p("rd_parapet_north_m_1x1.png"), (16, 0))
    par_up.alpha_composite(_load_p("rd_parapet_north_m_1x1.png"), (32, 0))
    par_up.alpha_composite(_load_p("rd_parapet_north_ne_1x1.png"), (48, 0))
    par_up.alpha_composite(_load_p("rd_parapet_west_1x1.png"), (0, 16))
    par_up.alpha_composite(_load_p("rd_parapet_west_1x1.png"), (0, 32))
    par_up.alpha_composite(_load_p("rd_parapet_east_1x1.png"), (48, 16))
    par_up.alpha_composite(_load_p("rd_parapet_east_1x1.png"), (48, 32))
    par_up.alpha_composite(_load_p("rd_parapet_south_sw_1x1.png"), (0, 48))
    par_up.alpha_composite(_load_p("rd_parapet_south_m_1x1.png"), (16, 48))
    par_up.alpha_composite(_load_p("rd_parapet_south_m_1x1.png"), (32, 48))
    par_up.alpha_composite(_load_p("rd_parapet_south_se_1x1.png"), (48, 48))
    draw.text((180, p_y0 + 36), "Upper (Parapet Frame):", fill=(190, 198, 210), font=font)
    _paste_z(sheet, par_up, 180, p_y0 + 54)

    # Penthouse gable cap + wall + West/East hip skirts
    draw.text((28, p_y0 + 202), "Penthouse Cap (4x2) + Wall (4x1) + Hip Skirts:", fill=(190, 198, 210), font=font)
    _paste_z(sheet, _load_p("rd_gable_cap_4x2.png"), 28, p_y0 + 224)
    _paste_z(sheet, _load_p("rd_penthouse_wall_4x1.png"), 28, p_y0 + 298)
    _paste_z(sheet, _load_p("rd_deck_west_hip_1x5.png"), 184, p_y0 + 224)
    _paste_z(sheet, _load_p("rd_wing_east_hip_1x4.png"), 232, p_y0 + 224)
    _paste_z(sheet, _load_p("rd_skirt_eave_mA.png"), 280, p_y0 + 224)
    _paste_z(sheet, _load_p("rd_l_valley_step_1x1.png"), 320, p_y0 + 224)
    _paste_z(sheet, _load_p("rd_skirt_eave_r.png"), 360, p_y0 + 224)

    # Bottom Row Panel B: 2-Tier Stepped Hip Roof + Clerestory Lantern Parts (#7)
    draw.rectangle([470, p_y0, 910, p_y0 + p_h], fill=card_bg, outline=(88, 98, 112))
    draw.text((482, p_y0 + 10), "B) #7 2-Tier Stepped Hip Crown + Clerestory Lantern Parts", fill=(244, 221, 204), font=font)

    up_join = Image.new("RGBA", (96, 48), (0, 0, 0, 0))
    up_join.alpha_composite(_load_p("rd_upper_hip_l_2x3.png"), (0, 0))
    up_join.alpha_composite(_load_p("rd_upper_hip_m_1x3.png"), (32, 0))
    up_join.alpha_composite(_load_p("rd_upper_hip_m_1x3.png"), (48, 0))
    up_join.alpha_composite(_load_p("rd_upper_hip_r_2x3.png"), (64, 0))
    draw.text((482, p_y0 + 36), "Upper Molded Flat-Deck Hip Crown (6x3):", fill=(190, 198, 210), font=font)
    _paste_z(sheet, up_join, 482, p_y0 + 54)

    _paste_z(sheet, _load_p("rd_win_clerestory_lantern_2w.png"), 700, p_y0 + 54)
    draw.text((700, p_y0 + 124), "clerestory_2w", fill=(176, 192, 210), font=font)

    draw.text((482, p_y0 + 168), "Lower Hip Wings (2x4) + Center Skirt (1x2) + Clerestory Walls:", fill=(190, 198, 210), font=font)
    _paste_z(sheet, _load_p("rd_lower_hip_west_2x4.png"), 482, p_y0 + 190)
    _paste_z(sheet, _load_p("rd_lower_skirt_mid_mA.png"), 560, p_y0 + 254)
    _paste_z(sheet, _load_p("rd_lower_hip_east_2x4.png"), 606, p_y0 + 190)
    _paste_z(sheet, _load_p("rd_clerestory_wall_l.png"), 688, p_y0 + 190)
    _paste_z(sheet, _load_p("rd_clerestory_wall_mA.png"), 730, p_y0 + 190)
    _paste_z(sheet, _load_p("rd_clerestory_wall_r.png"), 772, p_y0 + 190)

    # Bottom Row Panel C: Central Square Watchtower Keep Parts (#8)
    draw.rectangle([924, p_y0, 1344, p_y0 + p_h], fill=card_bg, outline=(88, 98, 112))
    draw.text((936, p_y0 + 10), "C) #8 Central Square Watchtower Keep Parts", fill=(244, 221, 204), font=font)

    draw.text((936, p_y0 + 36), "Crown + Shaft + Saddle:", fill=(190, 198, 210), font=font)
    _paste_z(sheet, _load_p("rd_watchtower_crown_4x3.png"), 936, p_y0 + 56)
    _paste_z(sheet, _load_p("rd_watchtower_shaft_4x2.png"), 936, p_y0 + 162)
    _paste_z(sheet, _load_p("rd_watchtower_saddle_4x3.png"), 936, p_y0 + 236)

    # Assembled stacked watchtower + belfry window + wing shadow bay on right
    tw_stack = Image.new("RGBA", (64, 128), (0, 0, 0, 0))
    tw_stack.alpha_composite(_load_p("rd_watchtower_crown_4x3.png"), (0, 0))
    tw_stack.alpha_composite(_load_p("rd_watchtower_shaft_4x2.png"), (0, 48))
    tw_stack.alpha_composite(_load_p("rd_win_watchtower_belfry_2w.png"), (16, 48))
    tw_stack.alpha_composite(_load_p("rd_watchtower_saddle_4x3.png"), (0, 80))
    draw.text((1092, p_y0 + 36), "Stacked Keep (4x8):", fill=(190, 198, 210), font=font)
    _paste_z(sheet, tw_stack, 1092, p_y0 + 56)

    _paste_z(sheet, _load_p("rd_win_watchtower_belfry_2w.png"), 1242, p_y0 + 56)
    draw.text((1242, p_y0 + 126), "belfry_2w", fill=(176, 192, 210), font=font)
    _paste_z(sheet, _load_p("rd_wing_roof_shadow_1x3.png"), 1242, p_y0 + 156)
    draw.text((1242, p_y0 + 258), "wing_shd", fill=(176, 192, 210), font=font)

    sheet.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    authored = build_all_parts(pal)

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

    # 2. Register authored parts in memory on `LayeredBuildingCompiler` (ZERO writes outside owned paths!)
    compiler = LayeredBuildingCompiler(KIT_PATH)
    for pdef, fp in authored:
        compiler._register_part(pdef["id"], pdef, fp)

    atlas = LayeredTileAtlas()
    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    house_specs = build_three_house_recipes()
    overlap_errors = 0
    houses_meta: list[dict[str, Any]] = []
    house_scenes_for_qa: list[tuple[str, str, Image.Image, CompiledLayeredBuilding]] = []
    house_01_compiled: CompiledLayeredBuilding | None = None
    house_01_hero_xy: tuple[int, int] = (3, 8)

    for stem, recipe, hero_xy in house_specs:
        ov_errs = compiler.verify_no_opening_overlap(recipe)
        overlap_errors += len(ov_errs)
        if ov_errs:
            raise RuntimeError("Overlap error: " + "; ".join(ov_errs))

        comp = compiler.compile_recipe(recipe, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{stem}: 2-layer vs flat diff={comp.pixel_diff_vs_flat}"

        # Verify compiled building sprite (closed door) strictly obeys locked Beodeul palette!
        tmp_arr = np.asarray(comp.closed_door_image)
        op_mask = tmp_arr[:, :, 3] == 255
        alphas = set(np.unique(tmp_arr[:, :, 3]).tolist())
        assert alphas.issubset({0, 255}), f"{stem}: semi-transparent pixels in compiled building"
        for col_rgb in set(map(tuple, tmp_arr[op_mask, :3].tolist())):
            assert col_rgb != (0, 0, 0), f"{stem}: pure #000000 in compiled building"
            assert col_rgb in pal.allowed_rgb, f"{stem}: palette violation {col_rgb} in compiled building"

        scene_im = make_grass_scene_with_hero(comp.closed_door_image, hero_xy, grass_tile, hero_im)
        out_house_png = OUT_DIR / f"{stem}.png"
        scene_im.save(out_house_png)
        house_scenes_for_qa.append((stem, recipe.name, scene_im, comp))

        if stem == "house_01_cobble_roofdeck":
            house_01_compiled = comp
            house_01_hero_xy = hero_xy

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

    assert house_01_compiled is not None
    build_house_01_door_gif(house_01_compiled, house_01_hero_xy, grass_tile, hero_im, OUT_DIR / "anim_house_01.gif")
    render_qa_showcase(house_scenes_for_qa, OUT_DIR / "qa_showcase.png")

    manifest = {
        "slug": "06_rooftop_deck_stepped",
        "title": "석조 옥상 테라스 · 2단 지붕 · 중앙탑동",
        "partsCount": len(authored),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "houses": houses_meta,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[06_rooftop_deck_stepped] OK — parts={len(authored)}, unique2LayerTiles={atlas.total_tiles}, "
        f"pvErrors={pv_errors}, overlapErrors={overlap_errors}"
    )


if __name__ == "__main__":
    main()
