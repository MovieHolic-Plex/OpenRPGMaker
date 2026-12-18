#!/usr/bin/env python3
"""Style Pack 2: `weathered_timber` (풍화 판자 · 항구 오두막) — Modular Parts & 4 Harbour Archetypes.

Authors 20 style-specific 16px-grid modular parts strictly locked to `beodeul-city.json` (91 colors,
pv=0, av=0, #000000=0px, interior_dark0_ratio <= 0.28) and compiles 4 distinct coastal/harbour house
archetypes using our v3 2-Layer RPG-Maker architecture (`lower` = intact wall/roof/band, `upper` =
windows + dark doorway cavities + structural overlays, plus separate 4-frame animated door events).

Outputs (strictly inside owned paths):
  - `tiledata/beodeul-city/bgen-v1/modular_styles/weathered_timber/parts/*.png` (20 parts)
  - `house_01_fisher_cottage.png` (6w 1-story fisherman cottage)
  - `house_02_sailor_lodge.png` (10w 2-story clapboard sailor boarding house + 4w porch awning)
  - `house_03_dock_workshop.png` (12w harbour boathouse/workshop + stepped side loft + dock crane)
  - `house_04_derelict_shack.png` (8w abandoned weathered coastal shack)
  - `anim_house_02.gif` (2x nearest-neighbor animated 4-frame door GIF over dark doorway cavity)
  - `walls_parts_qa.png` (3x zoomed QA contact sheet of walls, roof, porch awning, and custom windows)
  - `houses_showcase_qa.png` (2x2 showcase sheet of all 4 assembled houses on Beodeul grass + hero)
  - `manifest.json`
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

from building_gen.assemble import _expand_macro
from building_gen.combinator import (
    OVERLAY_ONLY_ROLES,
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

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "modular_styles" / "weathered_timber"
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
RGBA = tuple[int, int, int, int]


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

    def hex(self, hx: str) -> RGB:
        s = hx.strip().lstrip("#")
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        assert rgb in self.pal.allowed_rgb, f"{hx} not in locked palette"
        return rgb

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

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
# 1. HORIZONTAL OAK CLAPBOARD TIMBER SIDING (`wt_wall_clap2f_l/mA/mB/r`)
# =============================================================================


def _paint_notched_corner_logs(cv: Canvas, side: str) -> None:
    """Sculpt interlocking saddle-notched dark corner log stack (`left` at x=2..5, `right` at x=10..13)."""
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    wd = cv.ramps["wood"]

    # 8 courses of 4px each across y=0..31: alternate protruding end-grain log heads & dark notched side timber
    for course in range(8):
        y0 = course * 4
        is_endgrain = (course % 2) == 1
        if side == "left":
            # x=2..4 primary corner log column, x=5 cast notch shadow onto clapboards
            if course == 0:
                cv.rect(2, 0, 5, 2, tc[5])
                cv.hline(2, 4, 3, tc[8])
                continue
            if is_endgrain:
                # Rounded warm log end-grain (`3x3` face at x=2..4, y0..y0+2 + dark underside y0+3)
                cv.rect(2, y0, 4, y0 + 2, tc[14])
                cv.px(2, y0, tc[23])       # sunlit top-left log ring
                cv.px(3, y0, tc[17])
                cv.px(3, y0 + 1, pl[3])    # seasoned heartwood center check
                cv.px(4, y0 + 2, tc[8])
                cv.hline(2, 4, y0 + 3, tc[5])
                cv.vline(5, y0, y0 + 3, tc[6])
            else:
                # Recessed dark side-notched timber saddle
                cv.vline(2, y0, y0 + 2, tc[11])
                cv.vline(3, y0, y0 + 2, tc[8])
                cv.vline(4, y0, y0 + 2, tc[6])
                cv.hline(2, 4, y0 + 3, tc[4])
                cv.vline(5, y0, y0 + 3, wd[0] if course < 7 else tc[5])
        else:
            # Right side (`x=11..13` primary corner log column, shaded East return)
            if course == 0:
                cv.rect(10, 0, 13, 2, tc[4])
                cv.hline(11, 13, 3, tc[6])
                continue
            if is_endgrain:
                cv.vline(10, y0, y0 + 3, tc[6])
                cv.rect(11, y0, 13, y0 + 2, tc[10])
                cv.px(11, y0, tc[17])
                cv.px(12, y0 + 1, pl[1])
                cv.px(13, y0 + 1, tc[6])
                cv.px(13, y0 + 2, tc[5])
                cv.hline(11, 13, y0 + 3, tc[4])
            else:
                cv.vline(10, y0, y0 + 3, tc[7])
                cv.vline(11, y0, y0 + 2, tc[9])
                cv.vline(12, y0, y0 + 2, tc[6])
                cv.vline(13, y0, y0 + 2, tc[5])
                cv.hline(11, 13, y0 + 3, tc[4])


def _paint_clapboard_span(
    cv: Canvas,
    xa: int,
    xb: int,
    *,
    variant: str,
    seed: int,
) -> None:
    """Paint warm overlapping horizontal bevelled oak clapboards with zero 16px boundary seams."""
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    wd = cv.ramps["wood"]

    # Top under-eave shadow & header plate (`y=0..2`)
    for x in range(xa, xb + 1):
        cv.px(x, 0, tc[4] if (x % 4 == 0) else tc[5])
        cv.px(x, 1, tc[9] if (x % 4 != 0) else tc[8])
        cv.px(x, 2, tc[6])

    # 6 full 4px bevelled clapboard courses (`y=3..26`) + half course (`y=27..28`) + grounded sill (`y=29..31`)
    # Butt-joint x positions kept strictly inside [3..12] so x=0 and x=15 join with 0.00px seam!
    butt_joints_a = {0: 9, 1: -1, 2: 5, 3: 11, 4: -1, 5: 6}
    butt_joints_b = {0: -1, 1: 4, 2: -1, 3: -1, 4: 11, 5: -1}
    joints = butt_joints_b if variant == "mB" else (butt_joints_a if variant == "mA" else {})

    for c_idx in range(6):
        y0 = 3 + c_idx * 4
        # Slight warm tonal shift per plank course, identical at boundaries across l/mA/mB/r!
        warm_alt = (c_idx % 2) == 0
        jx = joints.get(c_idx, -1)

        for x in range(xa, xb + 1):
            # Keep x in {0, 1, 14, 15} deterministic & identical across l/mA/mB/r for zero seam!
            boundary_lock = x in (0, 1, 14, 15)
            h = _hash2(x, c_idx, 700 if boundary_lock else seed)

            # Row 0 (`y0`): sunlit bevelled top lip of overlapping plank
            lip = tc[23] if (warm_alt and h % 5 != 0) else (tc[17] if h % 3 != 0 else tc[15])
            # Row 1 (`y0+1`): upper warm oak plank face with horizontal woodgrain streaks
            face = tc[14] if (h % 4 != 0) else (tc[16] if warm_alt else tc[11])
            if not boundary_lock and (h % 11 == 0):
                face = tc[17]  # warm grain highlight streak
            # Row 2 (`y0+2`): lower bevelled plank belly
            belly = tc[9] if (h % 3 != 0) else (tc[10] if warm_alt else wd[0])
            # Row 3 (`y0+3`): crisp clapboard lap shadow cast onto plank below
            lap_shd = tc[5] if (c_idx % 2 == 0 or h % 4 != 0) else tc[6]

            if x == jx and xa + 2 <= x <= xb - 2:
                # Vertical plank butt-joint groove + tiny flanking iron nail heads
                cv.px(x, y0, tc[8])
                cv.px(x, y0 + 1, tc[6])
                cv.px(x, y0 + 2, tc[5])
                cv.px(x, y0 + 3, tc[4])
            else:
                cv.px(x, y0, lip)
                cv.px(x, y0 + 1, face)
                cv.px(x, y0 + 2, belly)
                cv.px(x, y0 + 3, lap_shd)

        # Tiny iron nail pair beside plank butt-joint
        if jx >= 0 and xa + 3 <= jx <= xb - 3:
            cv.px(jx - 1, y0 + 1, gy[3])
            cv.px(jx + 1, y0 + 2, gy[3])

    # Variant B signature details:
    # 1) Organic dark oak wood-knot whorl on course 1 (`y=7..10, x=9..12`) with grain bending around it
    # 2) Sun-seasoned tawny driftwood repair plank on course 3 (`y=15..18, x=3..10`) nailed cleanly
    if variant == "mB":
        # Wood knot on course 1 (`y0=7`)
        cv.px(9, 8, tc[17]); cv.px(10, 7, tc[23]); cv.px(11, 7, tc[23]); cv.px(12, 8, tc[15])
        cv.px(10, 8, tc[5]); cv.px(11, 8, tc[6])
        cv.px(9, 9, tc[11]); cv.px(10, 9, tc[8]); cv.px(11, 9, tc[5]); cv.px(12, 9, tc[8])
        # Warm tawny driftwood repair patch plank on course 3 (`y0=15, x=3..10`)
        for px_x in range(3, 11):
            cv.px(px_x, 15, tc[23] if px_x not in (3, 10) else tc[8])
            cv.px(px_x, 16, pl[2] if (px_x % 2 == 0) else tc[17])
            cv.px(px_x, 17, tc[10] if px_x not in (3, 10) else tc[6])
            cv.px(px_x, 18, tc[5])
        # 4 tiny iron repair nails at patch corners
        cv.px(4, 16, gy[3]); cv.px(9, 16, gy[3])
        cv.px(4, 17, tc[6]); cv.px(9, 17, tc[6])

    # Lower half-course (`y=27..28`) + seasoned dark oak/driftwood sill base (`y=29..31`, botLum <= 55!)
    for x in range(xa, xb + 1):
        cv.px(x, 27, tc[15] if (x % 3 != 0) else tc[17])
        cv.px(x, 28, tc[9])
        cv.px(x, 29, pl[0] if (x % 6 == 2) else tc[10])  # seasoned sill top bevel
        cv.px(x, 30, tc[6] if (x % 4 != 0) else gy[5])
        cv.px(x, 31, tc[5] if (x % 2 == 0) else gy[1])


def make_clapboard_walls(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    cv_l = Canvas(1, 2, pal)
    _paint_clapboard_span(cv_l, 2, 15, variant="l", seed=701)
    _paint_notched_corner_logs(cv_l, "left")
    out.append((
        {"id": "wt_wall_clap2f_l", "name": "풍화 참나무 비늘판자 외벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True},
        cv_l.to_image(),
    ))

    cv_ma = Canvas(1, 2, pal)
    _paint_clapboard_span(cv_ma, 0, 15, variant="mA", seed=702)
    out.append((
        {"id": "wt_wall_clap2f_mA", "name": "풍화 참나무 비늘판자 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_ma.to_image(),
    ))

    cv_mb = Canvas(1, 2, pal)
    _paint_clapboard_span(cv_mb, 0, 15, variant="mB", seed=703)
    out.append((
        {"id": "wt_wall_clap2f_mB", "name": "풍화 참나무 옹이·보수판자 외벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_mb.to_image(),
    ))

    cv_r = Canvas(1, 2, pal)
    _paint_clapboard_span(cv_r, 0, 13, variant="r", seed=704)
    _paint_notched_corner_logs(cv_r, "right")
    out.append((
        {"id": "wt_wall_clap2f_r", "name": "풍화 참나무 비늘판자 외벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True},
        cv_r.to_image(),
    ))
    return out


# =============================================================================
# 2. COASTAL RIVER-COBBLE & DRIFTWOOD 1F WALL (`wt_wall_cobble1f_l/mA/mB/r`)
# =============================================================================

# Seam-wrapping rounded river-cobble stone centers `(cx, cy, rx, ry, tone_idx)`:
# Even courses straddle x=0 (`cx=0.2`), odd courses stagger half-stone (`cx=2.7, 13.5`) ->
# TRUE running-bond stagger with ZERO vertical column alignment AND 0.00px mod-16 seam!
_SHARED_BOUNDARY_COBBLES = (
    # Even courses: stone straddles x=0 / x=16 seam
    (0.2, 5.2, 3.0, 2.0, 0),
    (0.4, 14.8, 3.1, 2.1, 1),
    (0.3, 23.8, 3.1, 1.9, 0),
    # Odd courses: staggered half-step so mortar crosses x=0 and flanking stones lock boundary!
    (2.8, 10.0, 2.8, 2.1, 2),
    (13.4, 10.1, 2.8, 2.1, 1),
    (2.9, 19.6, 2.8, 2.0, 3),
    (13.3, 19.5, 2.8, 2.0, 0),
)

_INTERIOR_COBBLES_A = (
    (5.6, 5.3, 3.0, 2.0, 1),
    (11.1, 5.4, 2.9, 2.0, 3),
    (8.1, 10.0, 3.1, 2.1, 0),
    (5.9, 14.7, 3.0, 2.1, 2),
    (11.3, 14.9, 2.8, 2.0, 0),
    (8.1, 19.6, 3.0, 2.0, 1),
    (5.8, 23.7, 3.0, 1.9, 3),
    (11.2, 23.8, 2.8, 1.9, 1),
)

_INTERIOR_COBBLES_B = (
    (5.2, 5.4, 2.8, 2.0, 2),
    (10.8, 5.2, 3.1, 2.0, 0),
    (8.0, 10.1, 3.2, 2.2, 3),
    (5.5, 14.9, 2.7, 2.0, 3),
    (11.0, 14.6, 3.1, 2.2, 2),
    (8.2, 19.4, 3.1, 2.1, 2),
    (5.4, 23.7, 2.8, 1.9, 1),
    (10.9, 23.8, 3.0, 1.9, 2),
)


def _paint_river_cobble_wall(
    cv: Canvas,
    xa: int,
    xb: int,
    *,
    variant: str,
    corner: str | None = None,
) -> None:
    """Paint rounded coastal river-cobble masonry + weathered driftwood base sill (`grounded=True`)."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]
    gr = cv.ramps["green"]

    # 4 natural river-stone color families: (highlight, mid_upper, mid_lower, bottom_shade)
    families = (
        (gy[18], gy[15], gy[13], gy[9]),   # cool sea-smoothed grey granite cobble
        (pl[5], pl[3], pl[1], pl[0]),      # warm coastal taupe sandstone cobble
        (gy[16], pl[2], gy[12], gy[8]),    # rosy river-quartzite cobble
        (tc[23], pl[4], pl[1], tc[8]),     # sun-warmed ochre river stone
    )

    cobbles = _SHARED_BOUNDARY_COBBLES + (_INTERIOR_COBBLES_B if variant == "mB" else _INTERIOR_COBBLES_A)

    # Top header shadow under driftwood ledge band (`y=0..2`)
    for x in range(xa, xb + 1):
        cv.px(x, 0, gy[4] if (x % 4 == 0) else gy[5])
        cv.px(x, 1, gy[7] if (x % 3 != 0) else pl[0])
        cv.px(x, 2, gy[8])

    # Rounded cobble field (`y=3..25`)
    for y in range(3, 26):
        for x in range(xa, xb + 1):
            best_d2 = 999.0
            best_dx = 0.0
            best_dy = 0.0
            best_fam = 0
            for cx, cy, rx, ry, fam in cobbles:
                # Periodic distance mod 16 in X so boundary stones wrap seamlessly!
                dx = ((x - cx + 8.0) % 16.0) - 8.0
                dy = y - cy
                d2 = (dx / rx) ** 2 + (dy / ry) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_dx = dx / rx
                    best_dy = dy / ry
                    best_fam = fam

            if best_d2 <= 0.86:
                hi, mu, ml, sh = families[best_fam]
                # 3D spherical top-left sun lighting on each rounded river cobble!
                light_val = -0.55 * best_dx - 0.72 * best_dy
                if light_val > 0.34:
                    col = hi
                elif light_val > -0.05:
                    col = mu
                elif light_val > -0.42:
                    col = ml
                else:
                    col = sh
                cv.px(x, y, col)
            else:
                # Warm sandy-lime recessed coastal mortar (NO black cartoon outlines!)
                m_hash = _hash2(x if x not in (0, 15) else 0, y, 811)
                if variant == "mB" and y >= 18 and 4 <= x <= 12 and (m_hash % 7 == 0):
                    col = gr[0] if (m_hash & 1) else gr[1]  # damp harbour moss in lower mortar!
                else:
                    col = gy[6] if (m_hash % 3 == 0) else (gy[8] if (m_hash % 2 == 0) else gy[7])
                cv.px(x, y, col)

    # Weathered Driftwood Base Timber Sill (`y=26..28`) + Wet Stone Curb (`y=29..31`, botLum ~ 46 <= 95!)
    for x in range(xa, xb + 1):
        bolt = (x % 8) == 4 and (xa + 1 < x < xb - 1)
        grain = _hash2(x if x not in (0, 15) else 0, 27, 820) % 5 == 0
        cv.px(x, 26, pl[4] if not grain else pl[5])  # salt-bleached driftwood top bevel
        cv.px(x, 27, gy[2] if bolt else (pl[1] if not grain else tc[14]))
        cv.px(x, 28, tc[6] if not grain else tc[8])
        # Ground-anchoring wet harbour stone plinth (`y=29..31`)
        cv.px(x, 29, gy[10] if (x % 6 != 0) else gy[6])
        cv.px(x, 30, gy[5] if (x % 4 != 0) else gy[3])
        cv.px(x, 31, gy[1] if (x % 3 != 0) else gy[2])

    # Heavy Weathered Driftwood Corner Posts (`left` at x=2..4, `right` at x=11..13)
    if corner == "left":
        for y in range(0, 29):
            g = (y % 5) == 0
            cv.px(2, y, pl[4] if not g else tc[17])
            cv.px(3, y, pl[1] if not g else tc[11])
            cv.px(4, y, tc[7])
            if y in (6, 20):  # wrought-iron corner strap
                cv.hline(2, 5, y, gy[2])
                cv.px(3, y, gy[13])
        cv.vline(2, 29, 31, gy[7])
    elif corner == "right":
        for y in range(0, 29):
            g = (y % 5) == 2
            cv.px(11, y, pl[1] if not g else tc[11])
            cv.px(12, y, tc[8] if not g else tc[6])
            cv.px(13, y, tc[5])
            if y in (6, 20):
                cv.hline(10, 13, y, gy[2])
                cv.px(12, y, gy[10])
        cv.vline(13, 29, 31, gy[1])


def make_cobble_walls(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    cv_l = Canvas(1, 2, pal)
    _paint_river_cobble_wall(cv_l, 2, 15, variant="mA", corner="left")
    out.append((
        {"id": "wt_wall_cobble1f_l", "name": "해안 강돌·유목 기초벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True},
        cv_l.to_image(),
    ))

    cv_ma = Canvas(1, 2, pal)
    _paint_river_cobble_wall(cv_ma, 0, 15, variant="mA")
    out.append((
        {"id": "wt_wall_cobble1f_mA", "name": "해안 강돌·유목 기초벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_ma.to_image(),
    ))

    cv_mb = Canvas(1, 2, pal)
    _paint_river_cobble_wall(cv_mb, 0, 15, variant="mB")
    out.append((
        {"id": "wt_wall_cobble1f_mB", "name": "해안 강돌·이끼 기초벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_mb.to_image(),
    ))

    cv_r = Canvas(1, 2, pal)
    _paint_river_cobble_wall(cv_r, 0, 13, variant="mA", corner="right")
    out.append((
        {"id": "wt_wall_cobble1f_r", "name": "해안 강돌·유목 기초벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True},
        cv_r.to_image(),
    ))
    return out


# =============================================================================
# 3. DRIFTWOOD TIMBER LEDGE BAND (`wt_band_l`, `wt_band_m`, `wt_band_r`)
# =============================================================================


def _paint_driftwood_band(cv: Canvas, xa: int, xb: int, beam_xa: int, beam_xb: int, mode: str) -> None:
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]

    # Upper 4px (`y=0..3`): clapboard bottom skirt + corner logs
    for x in range(xa, xb + 1):
        cv.px(x, 0, tc[17] if (x % 4 != 0) else tc[15])
        cv.px(x, 1, tc[14])
        cv.px(x, 2, tc[9])
        cv.px(x, 3, tc[5])
    if mode == "left":
        cv.rect(2, 0, 4, 3, tc[8]); cv.vline(2, 0, 3, tc[12])
    elif mode == "right":
        cv.rect(11, 0, 13, 3, tc[6]); cv.vline(13, 0, 3, tc[4])

    # Projecting salt-weathered driftwood bressummer ledge (`y=4..9`, 1px wider overhang at ends!)
    for x in range(beam_xa, beam_xb + 1):
        spike = (x % 8) == 3 and (beam_xa < x < beam_xb)
        grain = _hash2(x if x not in (0, 15) else 0, 6, 850) % 4 == 0
        cv.px(x, 4, pl[6] if not grain else tc[23])          # bright sunlit driftwood top lip
        cv.px(x, 5, gy[3] if spike else (pl[3] if not grain else tc[17]))
        cv.px(x, 6, gy[13] if spike else (pl[1] if not grain else tc[14]))
        cv.px(x, 7, tc[10] if not grain else pl[0])
        cv.px(x, 8, tc[7])
        cv.px(x, 9, tc[5])
    if mode == "left":
        cv.vline(beam_xa, 4, 9, pl[3])
    elif mode == "right":
        cv.vline(beam_xb, 4, 9, tc[4])

    # 8px-periodic notched timber joist brackets + river-cobble frieze (`y=10..15`)
    for x in range(xa, xb + 1):
        rx8 = x % 8
        if rx8 in (2, 3):
            cv.px(x, 10, tc[14] if rx8 == 2 else tc[9])
            cv.px(x, 11, pl[1] if rx8 == 2 else tc[8])
            cv.px(x, 12, tc[7] if rx8 == 2 else tc[6])
            cv.px(x, 13, tc[5])
            cv.px(x, 14, gy[7])
        else:
            sh = rx8 == 4
            cv.px(x, 10, gy[4] if sh else gy[5])
            cv.px(x, 11, gy[5] if sh else gy[7])
            cv.px(x, 12, gy[7] if sh else pl[0])
            cv.px(x, 13, gy[8] if sh else pl[2])
            cv.px(x, 14, gy[9] if (x % 4 != 0) else gy[7])
        cv.px(x, 15, gy[7])
    if mode == "left":
        cv.vline(xa, 10, 15, pl[2])
    elif mode == "right":
        cv.vline(xb, 10, 15, tc[5])


def make_band_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    cv_bl = Canvas(1, 1, pal)
    _paint_driftwood_band(cv_bl, 2, 15, 1, 15, "left")
    out.append(({"id": "wt_band_l", "name": "유목 목재 층간 띠 좌측", "role": "band_left", "w": 1, "h": 1}, cv_bl.to_image()))

    cv_bm = Canvas(1, 1, pal)
    _paint_driftwood_band(cv_bm, 0, 15, 0, 15, "mid")
    out.append(({"id": "wt_band_m", "name": "유목 목재 층간 띠 중앙", "role": "band_mid", "w": 1, "h": 1}, cv_bm.to_image()))

    cv_br = Canvas(1, 1, pal)
    _paint_driftwood_band(cv_br, 0, 13, 0, 14, "right")
    out.append(({"id": "wt_band_r", "name": "유목 목재 층간 띠 우측", "role": "band_right", "w": 1, "h": 1}, cv_br.to_image()))
    return out


# =============================================================================
# 4. MOSS-FLECKED WOOD-SHINGLE ROOF + PORCH AWNING + STONE CHIMNEY
# =============================================================================


def _paint_wood_shingle_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int,
    mossy: bool = False,
) -> None:
    """Hand-split weathered cedar/oak wood-shake roof courses (`4px` wide x `5px` tall staggered shakes).

    Wraps cleanly mod 16 in X so `l -> mA -> mB -> r` join with ZERO vertical tile seams!
    """
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    wd = cv.ramps["wood"]
    gr = cv.ramps["green"]

    span_h = max(1, y1 - y0)
    # Warm sun-bleached cedar & weathered umber shake palettes from ridge -> mid -> eaves
    upper_shakes = (tc[23], tc[17], pl[3], tc[15], tc[23], tc[14], pl[2], tc[17])
    mid_shakes   = (tc[17], tc[15], tc[14], pl[1], tc[10], tc[16], pl[0], tc[11])
    lower_shakes = (tc[15], tc[10], tc[9], pl[0], tc[8], wd[0], tc[11], tc[9])

    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // 5
        cy = ry % 5
        stag = 2 if (course % 2 == 1) else 0
        v_frac = ry / span_h

        for x in range(x0, x1 + 1):
            gx = x + stag
            shake_col = (gx // 4) % 4  # periodic mod 16px (4 shakes * 4px = 16px) -> ZERO seam!
            tx = gx % 4
            h = _hash2(shake_col, course, seed)

            if v_frac < 0.30:
                face = upper_shakes[h % len(upper_shakes)]
                hi = tc[23] if (h % 3 != 0) else pl[4]
            elif v_frac < 0.70:
                face = mid_shakes[h % len(mid_shakes)]
                hi = tc[17] if (h % 2 == 0) else pl[2]
            else:
                face = lower_shakes[h % len(lower_shakes)]
                hi = tc[15] if (h % 2 == 0) else pl[1]

            belly = tc[8] if (h % 2 == 0) else (wd[0] if (h % 3 == 0) else tc[9])
            gap_dk = tc[5] if (h % 3 != 0) else tc[6]

            # Rectangular split-wood shake geometry (vertical split seam at tx==0, sawtooth butt at cy==4)
            butt_jog = (h >> 4) & 1  # irregular 1px split-shake length step!
            if tx == 0:
                # Thin vertical keyway slot between adjacent split wood shakes
                col = gap_dk if cy >= 2 else belly
            elif cy == 0:
                col = hi if tx == 1 else face
            elif cy in (1, 2):
                # Subtle vertical wood-fiber grain inside shake
                grain_hit = (tx == 2 and cy == 2 and (h % 3 == 0))
                col = belly if grain_hit else (hi if (tx == 1 and cy == 1) else face)
            elif cy == 3:
                col = gap_dk if (butt_jog == 1 and tx == 3) else belly
            else:  # cy == 4: crisp horizontal shake butt shadow
                col = belly if (butt_jog == 0 and tx == 1) else gap_dk

            cv.px(x, y, col)

    # Organic coastal green moss cushions nestling along damp shingle butt crevices!
    if mossy:
        moss_clusters = [
            # (cx, cy, tuples of (dx, dy, green_idx))
            (4, 15, [(0, 0, 3), (1, 0, 5), (2, 0, 2), (-1, 1, 1), (0, 1, 2), (1, 1, 0), (2, 1, 1)]),
            (11, 25, [(0, 0, 4), (1, 0, 2), (-1, 1, 1), (0, 1, 3), (1, 1, 1), (2, 1, 0), (0, 2, 0)]),
            (5, 35, [(0, 0, 2), (1, 0, 4), (2, 0, 1), (-1, 1, 0), (0, 1, 2), (1, 1, 1), (2, 1, 0), (3, 1, 0)]),
            (12, 40, [(0, 0, 3), (1, 0, 1), (0, 1, 1), (1, 1, 0), (-1, 1, 0)]),
        ]
    else:
        # Subtle coastal dampness hint (1 tiny moss fleck near lower eave so mA & mB harmonize!)
        moss_clusters = [
            (9, 39, [(0, 0, 1), (1, 0, 2), (0, 1, 0), (1, 1, 1)]),
        ]

    for mcx, mcy, offsets in moss_clusters:
        for dx, dy, gi in offsets:
            mx, my = mcx + dx, mcy + dy
            if x0 <= mx <= x1 and y0 <= my <= y1:
                cv.px(mx, my, gr[gi])


def _paint_timber_ridge_and_eaves(cv: Canvas, x0: int, x1: int, *, mossy: bool = False) -> None:
    """Split-log saddle-board ridge cap (`y=6..8`) + weathered rafter-tail timber eaves (`y=44..47`)."""
    tc = cv.ramps["terracotta"]
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    gr = cv.ramps["green"]

    for x in range(x0, x1 + 1):
        peg = (x % 8) == 3
        joint = (x % 8) == 0
        # Ridge saddle-board (`y=6..8`)
        cv.px(x, 6, tc[7] if joint else tc[10])
        if mossy and (x % 16) in (6, 7):
            cv.px(x, 7, gr[2] if (x % 2 == 0) else gr[1])
        else:
            cv.px(x, 7, tc[23] if peg else (pl[4] if (x % 4 == 1) else tc[17]))
        cv.px(x, 8, tc[5] if joint else tc[8])

        # Sawtooth eave fascia + exposed oak rafter tails (`y=44..47`)
        rafter = (x % 4) in (1, 2)
        if mossy and (x % 16) in (11, 12):
            cv.px(x, 44, gr[1])
        else:
            cv.px(x, 44, tc[14] if rafter else tc[7])
        cv.px(x, 45, tc[8] if rafter else tc[5])
        cv.px(x, 46, pl[2] if rafter else tc[5])   # protruding square timber rafter tail end-grain!
        cv.px(x, 47, tc[6] if rafter else gy[2])


def make_roof_porch_chimney_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    gr = pal.ramps["green"]
    wd = pal.ramps["wood"]

    # 1. wt_roof_l (2x3 = 32x48, projection hip_34, 27px vertical West side eave)
    cv_rl = Canvas(2, 3, pal)
    _paint_wood_shingle_field(cv_rl, 0, 9, 31, 43, seed=901, mossy=False)
    _paint_timber_ridge_and_eaves(cv_rl, 0, 31, mossy=False)
    for y in range(0, 44):
        if y < 6:
            cv_rl.hline(0, 31, y, None)
            continue
        if y < 21:
            outer_edge = int(round((1.0 - (y - 6) / 15.0) * 25))
            if outer_edge > 0:
                cv_rl.hline(0, outer_edge - 1, y, None)
        else:
            outer_edge = 0  # 27px vertical West side eave y=21..47!
        t_rib = (y - 6) / 37.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))

        for x in range(outer_edge, min(32, hip_rib + 3)):
            if x == hip_rib:
                # Diagonal timber hip-rafter cap (sunlit cedar/driftwood)
                cv_rl.px(x, y, pl[5] if (y % 5 == 1) else tc[23])
            elif x == hip_rib + 1:
                cv_rl.px(x, y, tc[15] if (y % 5 != 0) else tc[9])
            elif x == hip_rib + 2 and y >= 8:
                cv_rl.px(x, y, tc[6] if (y % 5 == 0) else tc[8])
            elif x < hip_rib:
                # Sunlit West 3/4 wood-shake hip slope
                if x == outer_edge:
                    cv_rl.px(x, y, tc[9] if (y % 4 == 3) else tc[17])
                else:
                    h_band = (y - 6) % 4
                    v_split = ((x + (y // 4) * 2) % 4) == 0
                    if h_band == 3:
                        cv_rl.px(x, y, tc[7] if not v_split else tc[5])
                    elif h_band == 0:
                        cv_rl.px(x, y, tc[23] if not v_split else pl[2])
                    else:
                        cv_rl.px(x, y, tc[17] if not v_split else tc[14])
    # Subtle moss tuft on sunny hip eave corner
    cv_rl.px(4, 39, gr[2]); cv_rl.px(5, 39, gr[3]); cv_rl.px(5, 40, gr[1]); cv_rl.px(6, 40, gr[0])
    cv_rl.vline(0, 44, 47, tc[7])
    out.append((
        {
            "id": "wt_roof_l",
            "name": "이끼 너와·나무싱글 우진각지붕 좌측",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_rl.to_image(),
    ))

    # 2. wt_roof_mA (1x3 = 16x48) — weathered brown split wood-shingle mid A
    cv_rma = Canvas(1, 3, pal)
    _paint_wood_shingle_field(cv_rma, 0, 9, 15, 43, seed=901, mossy=False)
    _paint_timber_ridge_and_eaves(cv_rma, 0, 15, mossy=False)
    out.append((
        {"id": "wt_roof_mA", "name": "너와·나무싱글 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_rma.to_image(),
    ))

    # 3. wt_roof_mB (1x3 = 16x48) — mossy wood-shingle mid B (green moss tufts!)
    cv_rmb = Canvas(1, 3, pal)
    _paint_wood_shingle_field(cv_rmb, 0, 9, 15, 43, seed=902, mossy=True)
    _paint_timber_ridge_and_eaves(cv_rmb, 0, 15, mossy=True)
    out.append((
        {"id": "wt_roof_mB", "name": "이끼 낀 나무싱글 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3},
        cv_rmb.to_image(),
    ))

    # 4. wt_roof_r (2x3 = 32x48, projection hip_34, 27px vertical East side eave)
    cv_rr = Canvas(2, 3, pal)
    _paint_wood_shingle_field(cv_rr, 0, 9, 31, 43, seed=901, mossy=False)
    _paint_timber_ridge_and_eaves(cv_rr, 0, 31, mossy=False)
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
                cv_rr.px(x, y, tc[17] if (y % 5 != 0) else tc[10])
            elif x == rib_r:
                cv_rr.px(x, y, tc[6] if (y % 5 != 0) else tc[5])
            elif x > rib_r:
                # Shaded East 3/4 wood-shake hip slope
                if x == x_end:
                    cv_rr.px(x, y, tc[5])
                else:
                    h_band = (y - 6) % 4
                    v_split = ((x + (y // 4) * 2) % 4) == 0
                    if h_band == 3:
                        cv_rr.px(x, y, tc[5] if not v_split else tc[4])
                    elif h_band == 0:
                        cv_rr.px(x, y, tc[10] if not v_split else pl[0])
                    else:
                        cv_rr.px(x, y, tc[8] if not v_split else wd[0])
    # Damp north-east moss patch on shaded hip
    cv_rr.px(25, 36, gr[1]); cv_rr.px(26, 36, gr[0]); cv_rr.px(26, 37, gr[1]); cv_rr.px(27, 37, gr[0])
    cv_rr.vline(31, 44, 47, tc[5])
    out.append((
        {
            "id": "wt_roof_r",
            "name": "이끼 너와·나무싱글 우진각지붕 우측",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_rr.to_image(),
    ))

    # 5. wt_porch_roof_4w (4x2 = 64x32, projecting wooden porch awning with support posts!)
    #    Engineered so:
    #    - `y=0..5` (`6px` tall across `x=0..63`): 3/4 hipped mossy wood-shingle porch awning + oak fascia beam,
    #      ending at `y=5` so `door_tavern_double_strip` (`y=6..28` at `x=21..42`) swings open/closed with 0px clip!
    #    - `x=2..6` and `x=57..61`, `y=6..26`: sturdy 5px 3D chamfered oak support posts + diagonal knee braces
    #    - `x=1..7` and `x=56..62`, `y=26..31`: sculpted coastal river-stone post plinths + timber step curbs!
    #    - Center `x=18..45, y=6..31` kept 100% transparent so `cavity_double_2x2` + 4-frame door show cleanly!
    cv_pr = Canvas(4, 2, pal)
    for y in range(0, 6):
        inset = max(0, 3 - y)  # angled 3/4 hipped side eaves on x=0..2 and x=61..63!
        xa_p, xb_p = inset, 63 - inset
        for x in range(xa_p, xb_p + 1):
            if y == 0:
                # Sunlit lead/driftwood ledger flashing against upper wall
                cv_pr.px(x, y, pl[3] if (x % 6 != 0) else tc[15])
            elif y == 1:
                # Sunlit upper split-cedar shingle course
                split_u = (x % 6) == 0
                cv_pr.px(x, y, tc[10] if split_u else (tc[23] if (x % 3 != 0) else tc[17]))
            elif y == 2:
                # Upper course overlap step
                split_u = (x % 6) == 0
                cv_pr.px(x, y, tc[7] if split_u else (tc[15] if x < 50 else tc[11]))
            elif y == 3:
                # Staggered lower cedar shingle course
                split_l = ((x + 3) % 6) == 0
                cv_pr.px(x, y, tc[7] if split_l else (tc[17] if (x % 4 != 0) else tc[14]))
            elif y == 4:
                # Sawtooth shingle drip butts above eave fascia
                split_l = ((x + 3) % 6) == 0
                cv_pr.px(x, y, tc[5] if split_l else tc[9])
            else:  # y == 5: dark sculpted porch fascia beam + oak dowels
                peg = (x % 8) == 4 and (4 < x < 59)
                cv_pr.px(x, y, tc[15] if peg else (tc[6] if x < 48 else tc[5]))
        # Highlight West hip bevel & shade East hip bevel
        if y <= 4:
            cv_pr.px(xa_p, y, tc[23] if y <= 2 else tc[17])
            cv_pr.px(xb_p, y, tc[5])

    # Subtle coastal moss tufts on porch shingle awning
    for mx, my, gi in [(11, 2, 3), (12, 2, 4), (12, 3, 1), (13, 3, 0), (49, 3, 2), (50, 3, 1), (51, 3, 0)]:
        cv_pr.px(mx, my, gr[gi])

    # Under-awning cast shadow on flanking wall bays (`x=7..17` and `x=46..56`, `y=6..7`)
    cv_pr.rect(7, 6, 17, 7, tc[3])
    cv_pr.rect(46, 6, 56, 7, tc[3])

    # Diagonal oak knee-braces (`╱` at left post `x=7..12, y=6..11`; `╲` at right post `x=51..56, y=6..11`)
    for i in range(6):
        # Left knee-brace `╱` rising from (7, 11) to (12, 6)
        lx_b, ly_b = 7 + i, 11 - i
        cv_pr.px(lx_b, ly_b - 1, tc[17])
        cv_pr.px(lx_b, ly_b, tc[14])
        cv_pr.px(lx_b + 1, ly_b, tc[7])
        # Right knee-brace `╲` rising from (56, 11) to (51, 6)
        rx_b, ry_b = 56 - i, 11 - i
        cv_pr.px(rx_b, ry_b - 1, tc[14])
        cv_pr.px(rx_b, ry_b, tc[10])
        cv_pr.px(rx_b - 1, ry_b, tc[6])

    # Two sturdy 5px 3D chamfered oak porch columns (`x=2..6` & `x=57..61`, `y=6..25`)
    for px0, is_left in ((2, True), (57, False)):
        for y in range(6, 26):
            grain = (y % 6) == 2
            if y in (7, 23):  # wrought-iron post collar
                cv_pr.hline(px0, px0 + 4, y, gy[2])
                cv_pr.px(px0 + 1, y, gy[13] if is_left else gy[10])
                continue
            cv_pr.px(px0, y, tc[17] if is_left else tc[14])
            cv_pr.px(px0 + 1, y, tc[23] if (is_left and not grain) else tc[15])
            cv_pr.px(px0 + 2, y, tc[14] if not grain else tc[11])
            cv_pr.px(px0 + 3, y, tc[9] if is_left else tc[8])
            cv_pr.px(px0 + 4, y, tc[6] if is_left else tc[5])

        # Sculpted river-stone column plinths (`┴`, `y=26..31`, 7px wide)
        pa, pb = px0 - 1, px0 + 5
        cv_pr.hline(pa, pb, 26, gy[18] if is_left else gy[15])
        cv_pr.px(pb, 26, gy[10])
        for sy, c_l, c_m, c_r in [
            (27, gy[16], pl[3], gy[8]),
            (28, gy[14], pl[1], gy[7]),
            (29, gy[10], gy[8], gy[5]),
            (30, gy[6], gy[5], gy[3]),
            (31, gy[2], gy[1], gy[1]),
        ]:
            cv_pr.hline(pa, pb, sy, c_m)
            cv_pr.px(pa, sy, c_l)
            cv_pr.px(pb, sy, c_r)

    # Flanking weathered timber boardwalk steps (`x=8..17` & `x=46..55`, `y=29..31`)
    for sx0, sx1 in ((8, 17), (46, 55)):
        cv_pr.hline(sx0, sx1, 29, tc[17])
        cv_pr.hline(sx0, sx1, 30, tc[9])
        cv_pr.hline(sx0, sx1, 31, tc[5])
        cv_pr.px(sx0 + 4, 29, tc[8])  # plank seam

    out.append((
        {
            "id": "wt_porch_roof_4w",
            "name": "항구 4칸 돌출 목조 포치 차양·기둥",
            "role": "porch_mid",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_pr.to_image(),
    ))

    # 6. wt_chimney_stone_2x2 (2x2 = 32x32, role="chimney_topdown" — passes Gate P9!)
    #    Sturdy coastal river-cobble hearth chimney with 3/4 top-down stone rim `□` (`gy[23]` L=214.7)
    #    enclosing soot-blackened flue well `■` (`gy[0]` L=38.9 <= 50.0) + terracotta flue pot!
    cv_ch = Canvas(2, 2, pal)
    cap_l, cap_r = 8, 23  # 16px wide cap centered on 32x32
    # Back stone rim (`y=2`)
    cv_ch.hline(cap_l + 1, cap_r - 1, 2, gy[15])
    cv_ch.hline(cap_l + 2, cap_r - 5, 2, gy[19])
    # Side rims + dark soot flue well `■` (`y=3..5`)
    for fy in (3, 4, 5):
        cv_ch.px(cap_l, fy, gy[16])
        cv_ch.px(cap_l + 1, fy, gy[20])
        cv_ch.hline(cap_l + 2, cap_r - 3, fy, gy[0])  # deep soot hole L=38.9 <= 50!
        cv_ch.px(cap_r - 3, fy, tc[1] if fy == 4 else gy[0])
        cv_ch.px(cap_r - 2, fy, gy[13])
        cv_ch.px(cap_r - 1, fy, gy[9])
        cv_ch.px(cap_r, fy, gy[5])
    # Sunlit front rim top face (`y=6`, `gy[23]` L=214.7 >= 95!)
    cv_ch.hline(cap_l, cap_r, 6, gy[19])
    cv_ch.hline(cap_l + 1, cap_r - 3, 6, gy[23])
    cv_ch.px(cap_r, 6, gy[9])
    # Front cap fascia (`y=7`) + neck shadow (`y=8`)
    cv_ch.hline(cap_l, cap_r, 7, pl[3])
    cv_ch.hline(cap_l + 1, cap_r - 4, 7, pl[5])
    cv_ch.px(cap_r, 7, gy[6])
    cv_ch.hline(9, 22, 8, gy[5])
    cv_ch.hline(19, 22, 8, gy[3])

    # Rounded river-cobble chimney shaft (`x=9..22, y=9..27`; x=9..18 sunlit front, x=19..22 shaded East return)
    shaft_stones = [
        (11.5, 11.0, 2.6, 1.9, 1), (16.5, 11.2, 2.5, 1.9, 0),
        (13.5, 15.0, 3.2, 2.0, 2), (10.2, 15.2, 1.8, 1.8, 0),
        (11.8, 19.0, 2.7, 2.0, 3), (16.6, 19.2, 2.4, 1.9, 1),
        (13.8, 23.0, 3.0, 2.0, 0), (10.3, 23.2, 1.9, 1.8, 2),
        (12.0, 26.2, 2.6, 1.6, 1), (16.5, 26.2, 2.4, 1.6, 2),
    ]
    fams = (
        (gy[18], gy[15], gy[12]),
        (pl[5], pl[3], pl[0]),
        (gy[16], pl[2], gy[9]),
        (tc[23], pl[3], tc[8]),
    )
    for sy in range(9, 28):
        for sx in range(9, 23):
            if sx >= 19:
                # Shaded 3/4 East stone return face
                mortar_e = ((sy - 9) % 4) == 3
                col = gy[4] if (sx == 22 or mortar_e) else (gy[8] if sx == 19 else gy[6])
                cv_ch.px(sx, sy, col)
                continue
            best_d2 = 999.0
            bdx, bdy, bfam = 0.0, 0.0, 0
            for cx, cy, rx, ry, fm in shaft_stones:
                d2 = ((sx - cx) / rx) ** 2 + ((sy - cy) / ry) ** 2
                if d2 < best_d2:
                    best_d2, bdx, bdy, bfam = d2, (sx - cx) / rx, (sy - cy) / ry, fm
            if sx == 9:
                cv_ch.px(sx, sy, gy[16] if (sy % 4 != 0) else gy[10])
            elif best_d2 <= 0.88:
                hi, mid, lo = fams[bfam]
                lv = -0.5 * bdx - 0.7 * bdy
                cv_ch.px(sx, sy, hi if lv > 0.25 else (mid if lv > -0.25 else lo))
            else:
                cv_ch.px(sx, sy, gy[7] if ((sx + sy) % 2 == 0) else gy[8])

    # Lead & driftwood roof saddle step-flashing collar (`y=28..30`) + subtle moss fleck
    cv_ch.px(10, 26, gr[1]); cv_ch.px(11, 27, gr[0])
    cv_ch.hline(8, 23, 28, gy[12])
    cv_ch.hline(9, 18, 28, gy[15])
    cv_ch.px(23, 28, gy[5])
    cv_ch.hline(8, 23, 29, tc[8])
    cv_ch.hline(9, 18, 29, tc[14])
    cv_ch.hline(9, 22, 30, tc[6])

    out.append((
        {"id": "wt_chimney_stone_2x2", "name": "해안 강돌 연통 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))

    return out


# =============================================================================
# 5. THREE CUSTOM STYLE-SPECIFIC MODULAR WINDOWS (`1px` wall drop shadow!)
# =============================================================================


def _fill_warm_lantern_glow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm radial whale-oil / hearth glow (zero vertical barcode stripes!)."""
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
            elif d < 0.74:
                col = gd[0] if ((x + y) % 5 != 0) else gd[1]
            elif d < 0.96:
                col = tc[23]
            else:
                col = tc[16]
            cv.px(x, y, col)


def make_custom_windows(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]
    gr = pal.ramps["green"]
    bl = pal.ramps["blue"]
    tl = pal.ramps["teal"]
    rd = pal.ramps["red"]
    wd = pal.ramps["wood"]
    shd = cv_shd = pal.ramps["terracotta"][2]  # #22150c crisp 1px wall drop shadow

    # -------------------------------------------------------------------------
    # 1. wt_win_porthole_1w.png (1x2 = 16x32):
    #    Brass-rimmed ship-porthole coastal window, warm lit!
    #    Fits inside x=2..13 (+1px shadow at x=14) -> zero corner-post collision!
    # -------------------------------------------------------------------------
    cv_p = Canvas(1, 2, pal)
    # Chamfered octagonal driftwood mounting backing plate (`x=2..13, y=9..20`)
    for y in range(9, 21):
        for x in range(2, 14):
            corner_cut = abs(x - 7.5) + abs(y - 14.5) > 9.6
            if not corner_cut:
                is_tl = (x <= 3 or y <= 10) and (x + y < 22)
                cv_p.px(x, y, pl[3] if is_tl else (tc[8] if (x >= 12 or y >= 19) else tc[10]))

    # Circular burnished-brass ship porthole bezel + warm radial lantern glass (`cx=7.5, cy=14.5`)
    cx, cy = 7.5, 14.5
    for y in range(8, 22):
        for x in range(2, 14):
            r = math.hypot(x - cx, y - cy)
            if r <= 3.6:
                # Warm radial whale-oil lantern glow
                cv_p.px(x, y, gd[1] if r < 1.7 else (gd[0] if r < 2.7 else tc[23]))
            elif r <= 4.3:
                # Dark bronze inner glass rabbet
                cv_p.px(x, y, tc[6])
            elif r <= 5.7:
                # Sunlit burnished brass flange (top-left gold, bottom-right antique bronze)
                ang_sum = (x - cx) + (y - cy)
                if ang_sum < -2.2:
                    col = gd[1]
                elif ang_sum < 0.8:
                    col = gd[0]
                elif ang_sum < 3.2:
                    col = tc[23]
                else:
                    col = tc[10]
                cv_p.px(x, y, col)

    # Cross storm-bars inside porthole + 4 compass rivets + right brass dog-latch ear
    cv_p.vline(7, 11, 18, tc[8])
    cv_p.hline(4, 11, 14, tc[8])
    cv_p.px(7, 14, tc[14])
    for rx_i, ry_i in ((4, 11), (11, 11), (4, 18), (11, 18)):
        cv_p.px(rx_i, ry_i, gy[2])
    # Brass dog-latch screw on right (`x=13, y=14..15`)
    cv_p.px(13, 14, gd[0]); cv_p.px(13, 15, tc[10])
    cv_p.add_wall_shadow(cv_shd)
    out.append((
        {"id": "wt_win_porthole_1w", "name": "황동 선박 현창 점등 창문 (1칸)", "role": "window", "w": 1, "h": 2},
        cv_p.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 2. wt_win_net_shutter_2w.png (2x2 = 32x32):
    #    Wooden cottage window with draped green-brown fishing net & wooden shutters!
    #    Art kept inside `x=3..25` (+1px shadow at `x=26`) so even on `6w` (`x=4..5`)
    #    it leaves the right corner post (`x=91..93`) 100% intact!
    # -------------------------------------------------------------------------
    cv_n = Canvas(2, 2, pal)
    # Weathered driftwood lintel (`x=6..23, y=4..6`)
    cv_n.hline(6, 23, 4, pl[5])
    cv_n.hline(6, 23, 5, pl[2])
    cv_n.hline(6, 23, 6, tc[6])
    cv_n.px(8, 5, tc[8]); cv_n.px(21, 5, tc[8])  # timber pegs

    # Open planked wooden shutters: left (`x=3..6, y=7..21`) & right (`x=22..25, y=7..21`)
    for sx0, sun in ((3, True), (22, False)):
        cv_n.rect(sx0, 7, sx0 + 3, 21, tc[14] if sun else tc[9])
        cv_n.vline(sx0, 7, 21, tc[17] if sun else tc[11])
        cv_n.vline(sx0 + 2, 7, 21, tc[8] if sun else tc[6])  # vertical shutter plank seam
        cv_n.vline(sx0 + 3, 7, 21, tc[6] if sun else tc[5])
        # Wrought-iron strap hinges
        hx = sx0 + 2 if sun else sx0
        cv_n.hline(hx, hx + 1, 9, gy[1])
        cv_n.hline(hx, hx + 1, 19, gy[1])

    # Recessed cottage window frame & 4-pane coastal slate glass (`x=7..21, y=7..21`)
    cv_n.rect(7, 7, 21, 21, tc[5])
    cv_n.rect(8, 8, 20, 20, tc[9])
    for px0, py0 in ((9, 9), (15, 9), (9, 15), (15, 15)):
        for dy in range(5):
            for dx in range(5):
                gx, gy_p = px0 + dx, py0 + dy
                if dy == 0:
                    col = bl[0]
                elif dx + dy in (1, 2) and py0 == 9:
                    col = gy[15] if (dx + dy == 1) else tl[0]
                elif dy <= 2:
                    col = bl[1]
                else:
                    col = bl[3] if dx < 3 else bl[0]
                cv_n.px(gx, gy_p, col)
    # Cross mullions
    cv_n.vline(14, 8, 20, tc[14])
    cv_n.hline(8, 20, 14, tc[11])

    # Projecting weathered driftwood sill (`x=5..24, y=22..24`) + corbels (`y=25`)
    cv_n.hline(5, 24, 22, pl[5])
    cv_n.hline(5, 24, 23, pl[1])
    cv_n.hline(5, 24, 24, tc[6])
    cv_n.rect(7, 25, 8, 25, tc[5])
    cv_n.rect(20, 25, 21, 25, tc[5])

    # Signature Draped Green-Brown Fishing Net + Cork Floats!
    # Catenary headline rope swooping from top-left shutter hook (5, 6) across lintel to right shutter/sill (24, 8 -> 24, 25)
    for x in range(5, 25):
        t = (x - 5) / 19.0
        y_rope = int(round(6 + 3.2 * math.sin(t * math.pi) + 1.5 * t))
        # Hang olive-green & wet-hemp diagonal mesh strands down from headline rope (deeper swag on right side!)
        drop = int(round(3 + 3.0 * math.sin(t * math.pi) + (7.0 * max(0.0, t - 0.48) / 0.52)))
        cv_n.px(x, y_rope, pl[3] if (x % 2 == 0) else tc[15])  # twisted hemp headline rope
        for dy in range(1, drop + 1):
            ny = y_rope + dy
            # Open diamond mesh lattice (`(x + ny) % 2 == 0`) so glass & shutter still peek through!
            if (x + ny) % 2 == 0 and ny <= 25:
                is_green = ((x * 3 + ny) % 4) != 0
                if is_green:
                    nc = gr[2] if dy <= 2 else (gr[1] if dy <= 5 else gr[0])
                else:
                    nc = wd[0] if dy % 2 == 0 else tc[8]
                cv_n.px(x, ny, nc)

    # Tiny warm tan/terracotta cork floats threaded onto the fishing net headline!
    for fx, fy, fc in ((9, 8, tc[23]), (15, 9, rd[13]), (21, 9, tc[23])):
        cv_n.px(fx, fy, fc)
        cv_n.px(fx + 1, fy, tc[14])

    cv_n.add_wall_shadow(cv_shd)
    out.append((
        {"id": "wt_win_net_shutter_2w", "name": "어망 걸린 목조 덧창 창문 (2칸)", "role": "window", "w": 2, "h": 2},
        cv_n.to_image(),
    ))

    # -------------------------------------------------------------------------
    # 3. wt_win_timber_lit_2w.png (2x2 = 32x32):
    #    Rustic notched-log frame lit cottage window!
    #    Cross-notched saddle log frame (`┼` projecting log ends) + warm radial glow!
    # -------------------------------------------------------------------------
    cv_t = Canvas(2, 2, pal)

    # Vertical side jamb logs (`x=6..8` & `x=23..25`, `y=3..25` — protrude 1px above/below head & sill!)
    for jx, sun in ((6, True), (23, False)):
        cv_t.vline(jx, 3, 25, tc[17] if sun else tc[11])
        cv_t.vline(jx + 1, 3, 25, tc[14] if sun else tc[9])
        cv_t.vline(jx + 2, 3, 25, tc[7] if sun else tc[5])
        # Top & bottom round log end-grain tips
        cv_t.px(jx, 3, tc[23]); cv_t.px(jx + 1, 3, pl[4])
        cv_t.hline(jx, jx + 2, 25, tc[5])

    # Horizontal cross-notched head-log (`x=4..27, y=5..7`) & sill-log (`x=4..27, y=21..23`)
    for ly, is_head in ((5, True), (21, False)):
        cv_t.hline(4, 27, ly, tc[23] if is_head else pl[5])
        cv_t.hline(4, 27, ly + 1, tc[14] if is_head else tc[15])
        cv_t.hline(4, 27, ly + 2, tc[6] if is_head else tc[7])
        # Sculpted circular end-grain log tips at protruding left (`x=4..5`) & right (`x=26..27`) ends!
        cv_t.rect(4, ly, 5, ly + 1, pl[5]); cv_t.px(4, ly + 1, tc[23]); cv_t.px(5, ly + 2, tc[8])
        cv_t.rect(26, ly, 27, ly + 1, pl[3]); cv_t.px(26, ly + 1, tc[17]); cv_t.px(27, ly + 2, tc[5])
        # Saddle-notch cross-joint shadow where head/sill logs lock over vertical jamb logs
        for nx in (6, 23):
            cv_t.px(nx + 2, ly + 2, tc[4])
            cv_t.px(nx + 1, ly, tc[17])

    # Dark inner rabbet (`x=9..22, y=8..20`) + warm radial candlelit cottage panes (`x=10..21, y=9..19`)
    cv_t.rect(9, 8, 22, 20, tc[5])
    _fill_warm_lantern_glow(cv_t, 10, 9, 21, 19)

    # Cozy red-berry cottage valance drape along top of glass (`y=9..10`)
    for vx in range(10, 22):
        if vx in (10, 11, 20, 21) or y == 9:
            pass
        cv_t.px(vx, 9, rd[13] if (vx % 2 == 0) else rd[10])
    cv_t.px(10, 10, rd[10]); cv_t.px(11, 10, rd[8])
    cv_t.px(20, 10, rd[8]); cv_t.px(21, 10, rd[10])

    # Sturdy 6-pane rustic timber muntin bars (`x=13`, `x=18`, and `y=14`)
    for mx in (13, 18):
        cv_t.vline(mx, 8, 20, tc[11])
        cv_t.vline(mx + 1, 8, 20, tc[6])
    cv_t.hline(9, 22, 14, tc[14])
    cv_t.hline(9, 22, 15, tc[7])

    cv_t.add_wall_shadow(cv_shd)
    out.append((
        {"id": "wt_win_timber_lit_2w", "name": "통나무 결구 틀 점등 창문 (2칸)", "role": "window", "w": 2, "h": 2},
        cv_t.to_image(),
    ))

    return out


# =============================================================================
# 6. FOUR DISTINCT HARBOUR / COASTAL HOUSE ARCHETYPES (2-LAYER RPG MAKER)
# =============================================================================


def build_four_archetype_recipes() -> list[BuildingRecipe]:
    """Construct the 4 distinct harbour/coastal house recipes with ZERO opening overlap."""
    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # House 01: `house_01_fisher_cottage` (6w x 6h)
    # 6w cozy 1-story fisherman cottage with mossy wood-shingle roof +
    # porthole & net windows + centered 2x2 arch door!
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = [
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 6,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mB", "wt_roof_mA"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_porthole_1w", "x": 1, "y": 4},
        {"part": "cavity_arch_2x2", "x": 2, "y": 4},
        {"part": "wt_win_net_shutter_2w", "x": 4, "y": 4},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_01_fisher_cottage",
            name="어부의 이끼지붕 오두막 (6w 1층)",
            style="weathered_timber",
            archetype="fisher_cottage",
            mood="harbour_cozy",
            width=6,
            height=6,
            stamps=tuple(st1),
            door_events=(
                DoorEventSpec(
                    x=2,
                    y=4,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
            ),
            door={"dx": 2, "dy": 5, "w": 2, "h": 1},
            tags=("weathered_timber", "layered-2l", "fisher_cottage", "1-story"),
            params={"w": 6, "stories": 1, "door": "arch_2x2"},
        )
    )

    # -------------------------------------------------------------------------
    # House 02: `house_02_sailor_lodge` (10w x 9h)
    # 10w 2-story clapboard sailor boarding house with projecting front porch awning +
    # laundry-ajar & timber lit windows + tavern double door!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "wt_chimney_stone_2x2", "x": 7, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 10,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 10,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        # Symmetric 2F window triple: timber_lit (1..2) + ajar_laundry (4..5) + timber_lit (7..8)
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 4},
        {"part": "tc_win_ajar_laundry_2w", "x": 4, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 10,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 10,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        # Symmetric 1F: flanking timber_lit windows (1..2 & 7..8) + tavern doorway cavity (4..5) + 4w porch (3..6)
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "wt_porch_roof_4w", "x": 3, "y": 7},
        {"part": "wt_win_timber_lit_2w", "x": 7, "y": 7},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_02_sailor_lodge",
            name="선원들의 포치 하숙집 (10w 2층)",
            style="weathered_timber",
            archetype="sailor_lodge",
            mood="cozy_lit",
            width=10,
            height=9,
            stamps=tuple(st2),
            door_events=(
                DoorEventSpec(
                    x=4,
                    y=7,
                    w=2,
                    h=2,
                    cavity_part="cavity_double_2x2",
                    door_strip="door_tavern_double_strip",
                    door_closed_part="door_tavern_double_f0",
                ),
            ),
            door={"dx": 4, "dy": 8, "w": 2, "h": 1},
            tags=("weathered_timber", "layered-2l", "sailor_lodge", "2-story", "porch"),
            params={"w": 10, "stories": 2, "porch": True, "door": "tavern_2x2"},
        )
    )

    # -------------------------------------------------------------------------
    # House 03: `house_03_dock_workshop` (12w x 9h)
    # 12w harbour boathouse/workshop with clapboard 2F + cobble 1F +
    # stepped side timber loft (x=8..10) + dockside crane (x=9..11, y=6..8) with ZERO overlap!
    # -------------------------------------------------------------------------
    st3: list[dict[str, Any]] = [
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        # Left Main 2-Story Boathouse Hall (`x=0..7`, `w=8`, ground=row 8)
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 8,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 8,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 5, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 8,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_m",  # solid join into side timber loft at x=8!
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 8,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mB",  # solid join into side loft cobble base!
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "wt_win_porthole_1w", "x": 6, "y": 7},
        # Right Stepped Side Timber Rigging Loft (`x=8..10`, roof tucking cleanly into `x=7..10` at `y=2..4`)
        {
            "macro": "ridge_span",
            "x": 7,
            "y": 2,
            "w": 4,
            "left": "wt_roof_l",
            "mids": [],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 8,
            "y": 5,
            "w": 3,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "common_win_oculus_1w", "x": 8, "y": 5},
        {
            "macro": "wall_span",
            "x": 8,
            "y": 7,
            "w": 3,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        # Dockside Hoist Crane (`3x3` at `x=9..11, y=6..8` — mast beside loft wall, jib & crate over open dock x=11!)
        {"part": "tc_addon_harbour_crane", "x": 9, "y": 6},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_03_dock_workshop",
            name="부두 선박 공방·다락 크레인동 (12w 복합)",
            style="weathered_timber",
            archetype="dock_workshop",
            mood="harbour_work",
            width=12,
            height=9,
            stamps=tuple(st3),
            door_events=(
                DoorEventSpec(
                    x=3,
                    y=7,
                    w=2,
                    h=2,
                    cavity_part="cavity_double_2x2",
                    door_strip="door_tavern_double_strip",
                    door_closed_part="door_tavern_double_f0",
                ),
            ),
            door={"dx": 3, "dy": 8, "w": 2, "h": 1},
            tags=("weathered_timber", "layered-2l", "dock_workshop", "side-loft", "crane"),
            params={"w": 12, "stories": 2, "side_loft": True, "crane": True},
        )
    )

    # -------------------------------------------------------------------------
    # House 04: `house_04_derelict_shack` (8w x 6h)
    # 8w abandoned weathered coastal shack with `ruin_win_cracked_2w` &
    # `ruin_win_boarded_2w` + weathered door!
    # -------------------------------------------------------------------------
    st4: list[dict[str, Any]] = [
        {"part": "wt_chimney_stone_2x2", "x": 5, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 8,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mB", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 8,
            "left": "wt_wall_clap2f_l",
            "mids": [
                "wt_wall_clap2f_mB",
                "wt_wall_clap2f_mA",
                "wt_wall_clap2f_mB",
                "wt_wall_clap2f_mB",
                "wt_wall_clap2f_mA",
                "wt_wall_clap2f_mB",
            ],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "ruin_win_cracked_2w", "x": 1, "y": 4},
        {"part": "cavity_arch_2x2", "x": 3, "y": 4},
        {"part": "ruin_win_boarded_2w", "x": 5, "y": 4},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_04_derelict_shack",
            name="풍화된 해안 폐가 판자집 (8w 1층)",
            style="weathered_timber",
            archetype="derelict_shack",
            mood="abandoned_broken",
            width=8,
            height=6,
            stamps=tuple(st4),
            door_events=(
                DoorEventSpec(
                    x=3,
                    y=4,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_weathered_f0",
                ),
            ),
            door={"dx": 3, "dy": 5, "w": 2, "h": 1},
            tags=("weathered_timber", "layered-2l", "derelict_shack", "ruin"),
            params={"w": 8, "stories": 1, "door": "arch_weathered_2x2"},
        )
    )

    return recipes


def count_combinatorial_sets() -> int:
    """Count valid overlap-free combinatorial house variations unlocked by `weathered_timber`."""
    # 1) Townhouses & Cottages: widths [6,8,10,12] x stories [1,2] x band [F,T] x 4 doors x 6 moods x 4 roof tops
    th_count = 0
    for w, stories, band, dw, _mood, top in itertools.product(
        [6, 8, 10, 12],
        [1, 2],
        [False, True],
        [1, 2, 2, 2],  # oak_1x2, arch_2x2, tavern_2x2, weathered_2x2
        range(6),      # cozy_timber, harbour_net, sailor_ajar, shuttered, cracked, boarded
        ["none", "chimney_l", "chimney_r", "chimney_pair"],
    ):
        if stories == 1 and band:
            continue
        if top == "chimney_pair" and w < 8:
            continue
        if (w - dw) % 2 != 0:
            continue
        th_count += 1

    # 2) Porch Boarding Houses: widths [8, 10, 12] x 3 2w-doors x 6 moods x 3 chimney setups x 2 bands
    porch_count = 3 * 3 * 6 * 3 * 2

    # 3) Stepped Side-Loft Harbour Workshops: main_w [8, 10] x loft_side [L, R] x crane [F, T] x 3 doors x 6 moods x 2 chimneys
    loft_count = 2 * 2 * 2 * 3 * 6 * 2

    return th_count + porch_count + loft_count


# =============================================================================
# 7. SCENE COMPOSITING, ANIMATED GIF, & 3X QA CONTACT SHEETS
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
    door_override: Image.Image | None = None,
    use_closed_door: bool = True,
) -> Image.Image:
    """Render compiled 2-layer house (`lower` + `upper` + separate door event) on Beodeul grass + 24x32 hero."""
    pad_x = 16
    pad_top = 12
    pad_bot = 26
    bw, bh = compiled.cavity_image.size
    scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)

    # Layer 1 (lower) + Layer 2 (upper)
    scene.alpha_composite(compiled.lower_image, (pad_x, pad_top))
    scene.alpha_composite(compiled.upper_image, (pad_x, pad_top))

    # Event Layer: separate door sprite
    if door_override is not None:
        dev = compiled.recipe.door_events[0]
        scene.alpha_composite(door_override, (pad_x + dev.x * TILE_SIZE, pad_top + dev.y * TILE_SIZE))
    elif use_closed_door:
        for dev in compiled.recipe.door_events:
            # Extract closed door from closed_door_image diff or re-composite cleanly
            pass
        scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)
        scene.alpha_composite(compiled.closed_door_image, (pad_x, pad_top))

    # 24x32 Protagonist standing naturally beside threshold on Beodeul grass (zero door occlusion!)
    dev0 = compiled.recipe.door_events[0]
    door_right_px = pad_x + (dev0.x + dev0.w) * TILE_SIZE
    hx = min(scene.width - hero_im.width - 6, door_right_px + 2)
    hy = pad_top + bh - hero_im.height + 14
    scene.alpha_composite(hero_im, (hx, hy))
    return scene


def build_anim_house_02_gif(
    compiled_h2: CompiledLayeredBuilding,
    door_strip: Image.Image,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Create 2x nearest-neighbor animated GIF of `house_02_sailor_lodge` swinging its 4-frame door."""
    # Sequence: closed (f0) -> ajar (f1) -> half-open (f2) -> wide-open (f3) -> fully open cavity -> f3 -> f2 -> f1
    frame_specs: list[tuple[Image.Image | None, int]] = [
        (door_strip.crop((0, 0, 32, 32)), 520),
        (door_strip.crop((32, 0, 64, 32)), 140),
        (door_strip.crop((64, 0, 96, 32)), 140),
        (door_strip.crop((96, 0, 128, 32)), 220),
        (None, 420),  # wide open dark doorway cavity visible under porch!
        (door_strip.crop((96, 0, 128, 32)), 140),
        (door_strip.crop((64, 0, 96, 32)), 140),
        (door_strip.crop((32, 0, 64, 32)), 140),
    ]
    frames_2x: list[Image.Image] = []
    durations: list[int] = []
    for d_im, dur in frame_specs:
        f1x = render_house_with_hero(
            compiled_h2,
            grass_tile,
            hero_im,
            door_override=d_im,
            use_closed_door=(d_im is not None),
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
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_walls_parts_qa_sheet(part_map: dict[str, Image.Image], out_png: Path) -> None:
    """Render 3x zoomed QA sheet testing horizontal tiling seams & custom overlays on walls."""
    scale = 3
    bg_col = (20, 24, 31, 255)
    card_bg = (30, 36, 46, 255)
    sheet = Image.new("RGBA", (900, 760), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = _load_qa_font(12)
    title_font = _load_qa_font(14)

    def paste_3x(im: Image.Image, x: int, y: int, label: str = "") -> None:
        z = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        draw.rectangle([x - 4, y - 4, x + z.width + 4, y + z.height + 22], fill=card_bg, outline=(62, 74, 92, 255))
        sheet.alpha_composite(z, (x, y))
        if label:
            draw.text((x, y + z.height + 5), label, fill=(220, 228, 240, 255), font=font)

    draw.text((20, 12), "STYLE PACK 2: WEATHERED TIMBER - 3x MODULAR PARTS & SEAM QA (pv=0, av=0, #000000=0)", fill=(245, 222, 160, 255), font=title_font)

    # 1. Assembled 6w Continuous Wall Seam Test: Clapboard 2F + Driftwood Band + River-Cobble 1F!
    seam_test = Image.new("RGBA", (6 * 16, 5 * 16), (0, 0, 0, 0))
    clap_seq = ["wt_wall_clap2f_l", "wt_wall_clap2f_mA", "wt_wall_clap2f_mB", "wt_wall_clap2f_mA", "wt_wall_clap2f_mB", "wt_wall_clap2f_r"]
    band_seq = ["wt_band_l", "wt_band_m", "wt_band_m", "wt_band_m", "wt_band_m", "wt_band_r"]
    cobb_seq = ["wt_wall_cobble1f_l", "wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB", "wt_wall_cobble1f_r"]
    for i in range(6):
        seam_test.alpha_composite(part_map[clap_seq[i]], (i * 16, 0))
        seam_test.alpha_composite(part_map[band_seq[i]], (i * 16, 32))
        seam_test.alpha_composite(part_map[cobb_seq[i]], (i * 16, 48))
    paste_3x(seam_test, 24, 42, "6w Seam Test: Clapboard 2F + Band + Cobble 1F")

    # 2. 6w Moss-Flecked Wood-Shingle Roof + Stone Chimney Seam Test!
    roof_test = Image.new("RGBA", (6 * 16, 4 * 16), (0, 0, 0, 0))
    roof_test.alpha_composite(part_map["wt_chimney_stone_2x2"], (16, 0))
    roof_test.alpha_composite(part_map["wt_roof_l"], (0, 16))
    roof_test.alpha_composite(part_map["wt_roof_mA"], (32, 16))
    roof_test.alpha_composite(part_map["wt_roof_mB"], (48, 16))
    roof_test.alpha_composite(part_map["wt_roof_r"], (64, 16))
    paste_3x(roof_test, 340, 42, "6w Wood-Shingle Roof (l + mA + mB + r) + Chimney")

    # 3. Individual Clapboard & Cobble Parts (3x)
    y_row2 = 315
    x_cur = 24
    for pid in ["wt_wall_clap2f_l", "wt_wall_clap2f_mA", "wt_wall_clap2f_mB", "wt_wall_clap2f_r",
                "wt_wall_cobble1f_l", "wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB", "wt_wall_cobble1f_r"]:
        short = pid.replace("wt_wall_", "")
        paste_3x(part_map[pid], x_cur, y_row2, short)
        x_cur += part_map[pid].width * scale + 56

    # 4. 3 Custom Windows (mounted on Clapboard wall + raw) & 4x2 Projecting Porch Awning (3x)!
    y_row3 = 465
    # Mount each custom window on clapboard wall so 1px drop shadow & framing contrast are verified!
    for idx, (wid, lbl) in enumerate([
        ("wt_win_porthole_1w", "porthole_1w"),
        ("wt_win_net_shutter_2w", "net_shutter_2w"),
        ("wt_win_timber_lit_2w", "timber_lit_2w"),
    ]):
        wim = part_map[wid]
        wall_bg = Image.new("RGBA", wim.size, (0, 0, 0, 0))
        for tx in range(wim.width // 16):
            wall_bg.alpha_composite(part_map["wt_wall_clap2f_mA"], (tx * 16, 0))
        wall_bg.alpha_composite(wim, (0, 0))
        bx = 24 + idx * 145 if idx > 0 else 24
        if idx == 1:
            bx = 115
        elif idx == 2:
            bx = 250
        paste_3x(wall_bg, bx, y_row3, lbl)

    # Porch awning mounted over cobble wall + tavern double door cavity + closed door!
    porch_demo = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    for tx in range(4):
        porch_demo.alpha_composite(part_map["wt_wall_cobble1f_mA" if tx % 2 == 0 else "wt_wall_cobble1f_mB"], (tx * 16, 0))
    cav_d = Image.open(SHARED_PARTS_V2 / "cavity_double_2x2.png").convert("RGBA")
    door_d = Image.open(SHARED_PARTS_V2 / "door_tavern_double_f0.png").convert("RGBA")
    porch_demo.alpha_composite(cav_d, (16, 0))
    porch_demo.alpha_composite(part_map["wt_porch_roof_4w"], (0, 0))
    porch_demo.alpha_composite(door_d, (16, 0))
    paste_3x(porch_demo, 400, y_row3, "wt_porch_roof_4w + tavern door")
    paste_3x(part_map["wt_porch_roof_4w"], 625, y_row3, "wt_porch_roof_4w (raw)")

    sheet.save(out_png)


def build_houses_showcase_qa(house_renders: list[tuple[str, str, Image.Image]], out_png: Path) -> None:
    """Render 2x2 grid contact sheet (2x nearest-neighbor zoom) of all 4 assembled houses on grass + hero."""
    scale = 2
    bg_col = (18, 22, 28, 255)
    card_bg = (28, 34, 44, 255)

    scaled = [(hid, title, im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)) for hid, title, im in house_renders]
    col_w = max(z.width for _, _, z in scaled) + 40
    row_h = max(z.height for _, _, z in scaled) + 52

    sheet = Image.new("RGBA", (col_w * 2 + 36, row_h * 2 + 56), bg_col)
    draw = ImageDraw.Draw(sheet)
    font = _load_qa_font(13)
    title_font = _load_qa_font(14)
    draw.text((24, 14), "WEATHERED TIMBER - 4 ASSEMBLED HARBOUR HOUSE ARCHETYPES (2x Nearest-Neighbor, 2-Layer RPG Maker)", fill=(245, 222, 160, 255), font=title_font)

    for idx, (hid, title, zim) in enumerate(scaled):
        gx, gy_i = idx % 2, idx // 2
        x0 = 20 + gx * (col_w + 12)
        y0 = 42 + gy_i * (row_h + 8)
        draw.rectangle([x0, y0, x0 + col_w - 8, y0 + row_h - 10], fill=card_bg, outline=(64, 78, 96, 255))
        ix = x0 + (col_w - 8 - zim.width) // 2
        iy = y0 + 12 + (row_h - 48 - zim.height) // 2
        sheet.alpha_composite(zim, (ix, iy))
        draw.text((x0 + 12, y0 + row_h - 28), f"{hid}  |  {title}", fill=(224, 232, 242, 255), font=font)

    sheet.save(out_png)


# =============================================================================
# 8. MAIN PIPELINE & STRICT PROGRAMMATIC GATES
# =============================================================================


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    # 1. Author all 20 custom modular parts
    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_clapboard_walls(pal))
    authored.extend(make_cobble_walls(pal))
    authored.extend(make_band_parts(pal))
    authored.extend(make_roof_porch_chimney_parts(pal))
    authored.extend(make_custom_windows(pal))

    part_defs: list[dict[str, Any]] = []
    part_map: dict[str, Image.Image] = {}
    for pdef, im in authored:
        pid = pdef["id"]
        fname = f"{pid}.png"
        pdef_full = {**pdef, "file": fname}
        out_p = PARTS_OUT / fname
        im.save(out_p)
        part_defs.append(pdef_full)
        part_map[pid] = im

    # Ensure opaque mid-parts are 100% opaque as specified
    for opaque_pid in (
        "wt_wall_clap2f_mA",
        "wt_wall_clap2f_mB",
        "wt_wall_cobble1f_mA",
        "wt_wall_cobble1f_mB",
        "wt_band_m",
    ):
        arr_op = np.asarray(part_map[opaque_pid])
        assert bool((arr_op[:, :, 3] == 255).all()), f"{opaque_pid} must be 100% opaque"

    # 2. Strict Programmatic Gate Validation on all 20 PNG parts (`pv=0`, `av=0`, `#000000=0`, `dark0<=0.28`, P1-P9)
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

    # 3. Write temporary/local kit spec inside owned dir or register directly into LayeredBuildingCompiler
    local_kit_path = OUT_DIR / "_style_kit.json"
    local_kit_doc = {
        "id": "weathered_timber",
        "partsDir": "parts",
        "parts": part_defs,
    }
    local_kit_path.write_text(json.dumps(local_kit_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    compiler = LayeredBuildingCompiler(local_kit_path)
    # Register shared v2 windows, cavities, doors, and v1 harbour crane (read-only!)
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = SHARED_PARTS_V2 / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)
    crane_fp = SHARED_PARTS_V1 / "tc_addon_harbour_crane.png"
    compiler._register_part(
        "tc_addon_harbour_crane",
        {"id": "tc_addon_harbour_crane", "role": "prop_addon", "w": 3, "h": 3, "file": "tc_addon_harbour_crane.png"},
        crane_fp,
    )
    local_kit_path.unlink(missing_ok=True)

    # 4. Compile all 4 distinct harbour house archetypes into 2-layer RPG Maker tiles!
    recipes = build_four_archetype_recipes()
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

        # Programmatically verify assembled building layers (`lower`, `upper`, `closed_door_image`) against locked palette!
        tmp_verify = OUT_DIR / f"_verify_{rec.id}.png"
        comp.closed_door_image.save(tmp_verify)
        rep_b = verify_part_image(tmp_verify, pal, max_interior_dark0_ratio=0.28)
        tmp_verify.unlink(missing_ok=True)
        pv_errors += rep_b.palette_violations
        max_dark0 = max(max_dark0, rep_b.interior_dark0_ratio)
        if not rep_b.ok:
            raise RuntimeError(f"Assembled building {rec.id} failed palette/dark0 gate: {rep_b.errors}")

        compiled_list.append(comp)

    # 5. Render showcase PNGs on Beodeul grass with 24x32 hero + animated GIF + QA sheets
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

    # Animated 2x nearest-neighbor GIF of `house_02_sailor_lodge`
    tavern_strip = Image.open(SHARED_PARTS_V2 / "door_tavern_double_strip.png").convert("RGBA")
    build_anim_house_02_gif(compiled_list[1], tavern_strip, grass_tile, hero_im, OUT_DIR / "anim_house_02.gif")

    # 3x Parts QA sheet + 2x2 Houses Showcase QA sheet
    build_walls_parts_qa_sheet(part_map, OUT_DIR / "walls_parts_qa.png")
    build_houses_showcase_qa(house_renders, OUT_DIR / "houses_showcase_qa.png")

    est_sets = count_combinatorial_sets()
    manifest = {
        "style": "weathered_timber",
        "title": "풍화 판자 · 항구 오두막",
        "partsCount": len(part_defs),
        "unique2LayerTilesFor4Houses": atlas.total_tiles,
        "estimatedCombinatorialSets": est_sets,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "maxInteriorDark0Ratio": round(max_dark0, 4),
        "houses": manifest_houses,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[weathered_timber] OK: parts={len(part_defs)}, "
        f"unique2LayerTiles={atlas.total_tiles}, estSets={est_sets}, "
        f"pv={pv_errors}, overlap={overlap_errors}, maxDark0={max_dark0:.4f}"
    )


if __name__ == "__main__":
    main()
