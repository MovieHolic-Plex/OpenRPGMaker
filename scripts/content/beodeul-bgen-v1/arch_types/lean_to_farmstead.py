#!/usr/bin/env python3
"""Archetype Pack 03: `03_lean_to_farmstead` (세로 앞박공 L자 농가 · 개방형 기둥 처마 창고 & 전면 베란다).

Authors 34 modular 16px-grid village cottage & farmstead parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0, #000000=0px,
interior_dark0_ratio <= 0.28) and compiles 3 signature countryside cottages in true
RPG Maker 2-Layer architecture (`lower` = intact cream plaster walls & clay-shingle roofs,
`upper` = transparent windows, doorway cavities, pointed dormers, open barrel lean-to,
and veranda posts/props + separate 4-frame animated door overlays):

  1. `house_01_l_gable_cottage.png` — 10w steep 6w front-gable cream plaster cottage
     with collar beam, centered round attic oculus, sloped chimney, hooded flowerbox
     windows, and stepped-back lower 4w right annex wing (L-shape, Ref Image 2 Left).
  2. `house_02_leanto_shed_house.png` — 12w twin-dormered village cottage with 2w left
     open timber-post barrel/crock lean-to shed, broad 3w hooded flowerbox bay window,
     oak double doorway, and 4w right front covered woodshed porch over split firewood
     & barrels (Ref Image 2 Right).
  3. `house_03_veranda_gable.png` — 8w steep 6w front-gable farmhouse with full-width
     columned front veranda porch + 2w right lower side annex (Ref Image 6 #10).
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

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "03_lean_to_farmstead"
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
    """Deterministic RGBA pixel canvas strictly locked to `beodeul-city.json`."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def hex(self, hx: str) -> RGB:
        s = hx.strip().lstrip("#")
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        assert rgb in self.pal.allowed_rgb, f"{hx} not in locked beodeul-city palette"
        return rgb

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                assert rgb in self.pal.allowed_rgb, f"{rgb} not in locked palette"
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
            assert rgb in self.pal.allowed_rgb, f"{rgb} not in locked palette"
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def add_drop_shadow(self, shd_rgb: RGB, *, x_max: int | None = None, y_max: int | None = None) -> None:
        """Crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
        orig = self.buf[:, :, 3] == 255
        xlim = self.w - 1 if x_max is None else min(self.w - 1, x_max)
        ylim = self.h - 1 if y_max is None else min(self.h - 1, y_max)
        for y in range(ylim + 1):
            for x in range(xlim + 1):
                if orig[y, x]:
                    continue
                if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                    self.px(x, y, shd_rgb)

    def crop_tiles(self, tx0: int, ty0: int, tw: int, th: int) -> Image.Image:
        sub = self.buf[
            ty0 * TILE_SIZE : (ty0 + th) * TILE_SIZE,
            tx0 * TILE_SIZE : (tx0 + tw) * TILE_SIZE,
        ].copy()
        return Image.fromarray(sub, mode="RGBA")

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# =============================================================================
# 1. SURFACE CRAFT HELPERS (Cream Limewash Plaster, Clay Shingles, Coopered Oak)
# =============================================================================


def paint_cream_plaster_surface(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 11,
    eave_shadow: bool = False,
    global_y_offset: int = 0,
) -> None:
    """Warm village cream-peach limewash plaster matching Reference Image 2."""
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]

    for y in range(y0, y1 + 1):
        gy = y - y0 + global_y_offset
        for x in range(x0, x1 + 1):
            h = _hash2(x, gy, seed)
            trowel = (_hash2((x + gy) // 3, gy // 4, seed + 29) % 23 == 0) and ((x + gy) % 3 == 0)
            if eave_shadow and (y - y0) == 0:
                col = tc[6] if (x % 4 == 0) else pl[0]
            elif eave_shadow and (y - y0) == 1:
                col = pl[3] if (x % 3 == 0) else pl[5]
            elif eave_shadow and (y - y0) == 2:
                col = pl[6] if (x % 2 == 0) else pl[8]
            elif trowel:
                col = pl[6] if (h & 1) else pl[7]
            elif gy < 18:
                col = pl[12] if (h % 3 != 0) else (pl[11] if (h % 2 == 0) else pl[10])
            elif gy < 32:
                col = pl[11] if (h % 3 != 0) else (pl[10] if (h % 2 == 0) else pl[9])
            else:
                col = pl[10] if (h % 3 != 0) else (pl[9] if (h % 2 == 0) else pl[7])
            cv.px(x, y, col)


def paint_grounded_plinth(cv: Canvas, x0: int, x1: int, y_bot: int, *, seed: int = 7) -> None:
    """Warm dressed sandstone/granite plinth (`y_bot-3 .. y_bot`) with botLum ~ 58 <= 95."""
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]
    tc = cv.ramps["terracotta"]

    p0 = y_bot - 3
    for x in range(x0, x1 + 1):
        joint = ((x + 3) % 8 == 0) and (x0 < x < x1)
        cv.px(x, p0, pl[3] if joint else pl[6])
        cv.px(x, p0 + 1, gy[9] if joint else pl[1])
        cv.px(x, p0 + 2, tc[6] if joint else gy[5])
        cv.px(x, p0 + 3, gy[2] if ((x + seed) % 3 != 0) else tc[5])


def paint_plaster_edge_trim(cv: Canvas, side: str, y0: int, y1: int, *, plinth_h: int = 4) -> None:
    """Subtle warm-stone corner trim on `x=2..3` (left) or `x=12..13` (right), leaving 2px eave overhang."""
    pl = cv.ramps["plaster"]
    gy = cv.ramps["grey"]
    y_body_end = y1 - plinth_h
    if side == "left":
        for y in range(y0, y_body_end + 1):
            notch = ((y + 2) % 6) == 0
            cv.px(2, y, pl[0] if notch else pl[2])
            cv.px(3, y, pl[6] if notch else pl[12])
    elif side == "right":
        for y in range(y0, y_body_end + 1):
            notch = ((y + 2) % 6) == 0
            cv.px(12, y, pl[5] if notch else pl[7])
            cv.px(13, y, gy[7] if notch else pl[0])


def paint_cottage_clay_shingles(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 3,
    phase_x: int = 0,
    shade_bias: int = 0,
) -> None:
    """Warm golden-ochre & baked-clay staggered scalloped shingles matching Ref Image 2."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]
    wd = cv.ramps["wood"]

    span_h = max(1, y1 - y0)
    hi_crowns = (tc[23], tc[22], tc[23], tc[20], tc[21], tc[23], tc[19], tc[22])
    mid_crowns = (tc[23], tc[20], tc[21], tc[17], tc[22], tc[19], tc[18], tc[20])
    lo_crowns = (tc[20], tc[17], tc[19], tc[15], tc[21], tc[17], tc[14], tc[18])
    warm_bodies = (tc[14], tc[13], tc[16], tc[11], tc[15], wd[0], tc[13], tc[14])
    deep_laps = (tc[6], tc[7], tc[5], rd[3], tc[6], tc[8])

    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // 5
        cy = ry % 5
        stag = 2 if (course % 2 == 1) else 0
        v_frac = ry / span_h

        for x in range(x0, x1 + 1):
            gx = x + phase_x + stag
            tcol = gx // 4
            tx = gx % 4
            h = _hash2(tcol, course, seed)

            if shade_bias < 0:
                crown = tc[16] if (h % 3 == 0) else (tc[14] if (h % 2 == 0) else tc[12])
                body = tc[10] if (h % 2 == 0) else tc[8]
                lap = tc[5] if (h % 3 != 0) else tc[3]
            elif shade_bias > 0:
                crown = gd[1] if (h % 7 == 0 and cy == 1) else (tc[23] if (h % 2 == 0) else tc[22])
                body = tc[19] if (h % 2 == 0) else tc[16]
                lap = tc[8] if (h % 2 == 0) else tc[7]
            else:
                if v_frac < 0.30:
                    crown = hi_crowns[h % len(hi_crowns)]
                elif v_frac < 0.72:
                    crown = mid_crowns[h % len(mid_crowns)]
                else:
                    crown = lo_crowns[h % len(lo_crowns)]
                body = warm_bodies[(h >> 3) % len(warm_bodies)]
                lap = deep_laps[(h >> 6) % len(deep_laps)]

            if cy == 0:
                col = lap if tx == 0 else crown
            elif cy == 1:
                col = body if tx == 0 else (crown if tx in (1, 2) else body)
            elif cy == 2:
                col = lap if tx == 0 else (body if tx in (1, 2) else tc[11 if shade_bias >= 0 else 7])
            elif cy == 3:
                col = lap if tx in (0, 3) else (tc[13] if shade_bias >= 0 else tc[8])
            else:
                # Scalloped bottom overlap shadow line (creates signature rounded clay tile rows!)
                col = lap if tx in (0, 3) else (tc[7] if shade_bias >= 0 else tc[5])
            cv.px(x, y, col)


def paint_barrel(cv: Canvas, x0: int, y0: int, w: int, h: int, *, shaded: bool = False) -> None:
    """Paint a coopered oak stave barrel with top 3/4 lid ellipse & 2 riveted iron hoops."""
    tc = cv.ramps["terracotta"]
    gy = cv.ramps["grey"]
    pl = cv.ramps["plaster"]

    cx = x0 + (w - 1) * 0.5
    lid_h = max(4, h // 4)
    hoop_rows = {y0 + lid_h + 2, y0 + h - 4}

    for y in range(y0, y0 + h):
        dy_norm = (y - (y0 + h * 0.52)) / max(1.0, h * 0.5)
        bulge = 1.0 - 0.16 * (dy_norm * dy_norm)
        half_w = (w * 0.5) * bulge
        xl = int(round(cx - half_w + 0.4))
        xr = int(round(cx + half_w - 0.4))
        for x in range(xl, xr + 1):
            # Top elliptical wooden lid
            if y < y0 + lid_h:
                ldx = (x - cx) / max(1.0, half_w)
                ldy = (y - (y0 + lid_h * 0.5)) / max(1.0, lid_h * 0.55)
                if ldx * ldx + ldy * ldy > 1.15:
                    continue
                if y == y0 or x in (xl, xr):
                    cv.px(x, y, tc[5])
                elif y == y0 + lid_h - 1:
                    cv.px(x, y, tc[7])
                else:
                    cv.px(x, y, pl[4] if (not shaded and x < cx) else tc[16 if not shaded else 12])
                continue

            if x == xl or x == xr or y == y0 + h - 1:
                cv.px(x, y, tc[4] if x == xr else tc[5])
            elif y in hoop_rows:
                cv.px(x, y, gy[6] if x < cx else gy[2])
            else:
                stave_sep = ((x - x0) % 3 == 0)
                if stave_sep:
                    cv.px(x, y, tc[6] if shaded else tc[7])
                elif x < cx - 1:
                    cv.px(x, y, tc[16] if shaded else tc[23])
                elif x <= cx + 1:
                    cv.px(x, y, tc[12] if shaded else tc[17])
                else:
                    cv.px(x, y, tc[7] if shaded else tc[9])


# =============================================================================
# 2. WALLS & JUNCTIONS (Warm Cream Plaster 1F + Upper Frieze + Seamless L-Joins)
# =============================================================================


def make_plaster_walls_and_friezes(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # Upper 1x1 plaster frieze under eaves/cornice (`y=0..15`, flows seamlessly into 1F wall `y=0..31`)
    for suffix, role, side, seed in (
        ("l", "band_left", "left", 11),
        ("mA", "band_mid", "mid", 12),
        ("mB", "band_mid", "mid", 19),
        ("r", "band_right", "right", 14),
    ):
        cv = Canvas(1, 1, pal)
        xa = 2 if side == "left" else 0
        xb = 13 if side == "right" else 15
        paint_cream_plaster_surface(cv, xa, 0, xb, 15, seed=seed, eave_shadow=True, global_y_offset=0)
        if side in ("left", "right"):
            paint_plaster_edge_trim(cv, side, 2, 15, plinth_h=0)
        out.append(({"id": f"lf_wall_frieze_{suffix}", "role": role, "w": 1, "h": 1}, cv.to_image()))

    # Grounded 1x2 cream plaster 1F wall (`y=0..31`, warm sandstone plinth at `y=28..31`)
    for suffix, role, side, seed in (
        ("l", "wall_left", "left", 21),
        ("mA", "wall_mid", "mid", 22),
        ("mB", "wall_mid", "mid", 29),
        ("r", "wall_right", "right", 24),
    ):
        cv = Canvas(1, 2, pal)
        xa = 2 if side == "left" else 0
        xb = 13 if side == "right" else 15
        paint_cream_plaster_surface(cv, xa, 0, xb, 27, seed=seed, eave_shadow=False, global_y_offset=16)
        if side in ("left", "right"):
            paint_plaster_edge_trim(cv, side, 0, 31, plinth_h=4)
        paint_grounded_plinth(cv, xa, xb, 31, seed=seed)
        out.append(
            (
                {
                    "id": f"lf_wall_plaster1f_{suffix}",
                    "role": role,
                    "w": 1,
                    "h": 2,
                    "grounded": True,
                },
                cv.to_image(),
            )
        )

    # Flush Left-Junction Frieze & 1F Wall (`100% opaque` x=0..15 for main wall where left lean-to attaches!)
    cv_jl_f = Canvas(1, 1, pal)
    paint_cream_plaster_surface(cv_jl_f, 0, 0, 15, 15, seed=31, eave_shadow=True, global_y_offset=0)
    paint_plaster_edge_trim(cv_jl_f, "left", 2, 15, plinth_h=0)
    # Fill x=0..1 with dark timber lean-to ledger post so 0px gap exists between lean-to and cottage wall
    tc = cv_jl_f.ramps["terracotta"]
    cv_jl_f.vline(0, 0, 15, tc[6])
    cv_jl_f.vline(1, 0, 15, tc[8])
    out.append(({"id": "lf_wall_junc_frieze_l", "role": "band_left", "w": 1, "h": 1}, cv_jl_f.to_image()))

    cv_jl_w = Canvas(1, 2, pal)
    paint_cream_plaster_surface(cv_jl_w, 0, 0, 15, 27, seed=32, eave_shadow=False, global_y_offset=16)
    paint_plaster_edge_trim(cv_jl_w, "left", 0, 31, plinth_h=4)
    cv_jl_w.vline(0, 0, 27, tc[6])
    cv_jl_w.vline(1, 0, 27, tc[8])
    paint_grounded_plinth(cv_jl_w, 0, 15, 31, seed=32)
    out.append(
        (
            {"id": "lf_wall_junc_plaster1f_l", "role": "wall_left", "w": 1, "h": 2, "grounded": True},
            cv_jl_w.to_image(),
        )
    )

    # Flush Right-Junction Frieze & 1F Wall (`100% opaque` x=0..15 where main 6w block meets recessed right annex!)
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    cv_jr_f = Canvas(1, 1, pal)
    paint_cream_plaster_surface(cv_jr_f, 0, 0, 13, 15, seed=35, eave_shadow=True, global_y_offset=0)
    paint_plaster_edge_trim(cv_jr_f, "right", 2, 15, plinth_h=0)
    # x=14..15 bridges into recessed right annex wall with crisp 2px corner AO shadow
    cv_jr_f.vline(14, 0, 15, gy[6])
    cv_jr_f.vline(15, 0, 15, pl[1])
    out.append(({"id": "lf_wall_junc_frieze_r", "role": "band_right", "w": 1, "h": 1}, cv_jr_f.to_image()))

    cv_jr_w = Canvas(1, 2, pal)
    paint_cream_plaster_surface(cv_jr_w, 0, 0, 13, 27, seed=36, eave_shadow=False, global_y_offset=16)
    paint_plaster_edge_trim(cv_jr_w, "right", 0, 31, plinth_h=4)
    cv_jr_w.vline(14, 0, 27, gy[6])
    cv_jr_w.vline(15, 0, 27, pl[1])
    paint_grounded_plinth(cv_jr_w, 0, 15, 31, seed=36)
    out.append(
        (
            {"id": "lf_wall_junc_plaster1f_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True},
            cv_jr_w.to_image(),
        )
    )

    # Non-grounded Mid-Height Plaster Wall (`1x1`, for `house_01` upper rows `y=6..7` above `y=7..8` grounded base!)
    # Wait: in `house_01`, main block wall is `y=6` (`frieze`) + `y=7..8` (`1F grounded`), while right annex is
    # `y=5` (`frieze`) + `y=6..7` (`1F grounded`)! Look at `x=5`:
    #   `y=6` is main frieze, `y=7..8` is main 1F wall (`y=7` touches annex `y=7` plinth, `y=8` touches open grass!).
    # So a dedicated `lf_wall_step_r_1x2` (`x=0..15` opaque on top half `y=0..15` touching annex `y=7`,
    # and `x=0..13` opaque + `x=14..15` transparent on bottom half `y=16..31` next to open grass `y=8`!)
    # makes the L-stepped forward corner 100% airtight!
    cv_step_r = Canvas(1, 2, pal)
    paint_cream_plaster_surface(cv_step_r, 0, 0, 13, 27, seed=38, eave_shadow=False, global_y_offset=16)
    paint_plaster_edge_trim(cv_step_r, "right", 0, 31, plinth_h=4)
    # Top tile `y=0..15` touches annex grounded row (`y=7`): bridge `x=14..15` cleanly into annex plinth!
    cv_step_r.vline(14, 0, 11, gy[6])
    cv_step_r.vline(15, 0, 11, pl[1])
    paint_grounded_plinth(cv_step_r, 14, 15, 15, seed=38)
    # Bottom tile `y=16..31` projects forward into open grass (`y=8`): keep `x=14..15` transparent!
    paint_grounded_plinth(cv_step_r, 0, 13, 31, seed=38)
    out.append(
        (
            {"id": "lf_wall_step_plaster1f_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True},
            cv_step_r.to_image(),
        )
    )

    return out


# =============================================================================
# 3. VILLAGE SCALLOPED TERRACOTTA SHINGLE ROOFS & ANNEX VALLEY ROOFS
# =============================================================================


def _paint_horizontal_roof_ridge_and_eave(cv: Canvas, x0: int, x1: int, ridge_y: int = 3, eave_y: int = 44) -> None:
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]
    pl = cv.ramps["plaster"]

    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        cv.px(x, ridge_y, tc[7] if joint else tc[9])
        cv.px(x, ridge_y + 1, tc[18] if joint else (gd[1] if (x % 8 == 2) else tc[23]))
        cv.px(x, ridge_y + 2, tc[8] if joint else tc[15])

    for x in range(x0, x1 + 1):
        scallop = (x % 4) in (1, 2)
        cv.px(x, eave_y, tc[16] if scallop else tc[7])
        cv.px(x, eave_y + 1, tc[8] if scallop else tc[5])
        cv.px(x, eave_y + 2, pl[4] if scallop else tc[7])
        cv.px(x, eave_y + 3, tc[5] if (x % 4 == 0) else rd[3])


def make_village_shingle_roofs(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]

    # 1. Left Gable-Verge Roof (`2x3` = 32x48px)
    cv_l = Canvas(2, 3, pal)
    paint_cottage_clay_shingles(cv_l, 0, 6, 31, 43, seed=41, phase_x=0)
    _paint_horizontal_roof_ridge_and_eave(cv_l, 0, 31, ridge_y=3, eave_y=44)
    # Crisp West timber/terracotta verge board (`x=0..2`, `y=3..47` = 45px vertical span!)
    for y in range(3, 48):
        cv_l.px(0, y, tc[6])
        cv_l.px(1, y, tc[23] if (y % 5 != 4) else tc[14])
        cv_l.px(2, y, tc[9] if (y % 5 != 4) else tc[5])
    out.append(
        (
            {"id": "lf_roof_shingle_l", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34"},
            cv_l.to_image(),
        )
    )

    # 2. Repeatable Mid Roofs (`1x3` = 16x48px, distinct mA & mB)
    for suffix, seed in (("mA", 42), ("mB", 49)):
        cv_m = Canvas(1, 3, pal)
        paint_cottage_clay_shingles(cv_m, 0, 6, 15, 43, seed=seed, phase_x=0)
        _paint_horizontal_roof_ridge_and_eave(cv_m, 0, 15, ridge_y=3, eave_y=44)
        out.append(({"id": f"lf_roof_shingle_{suffix}", "role": "roof_mid", "w": 1, "h": 3}, cv_m.to_image()))

    # 3. Right Gable-Verge Roof (`2x3` = 32x48px)
    cv_r = Canvas(2, 3, pal)
    paint_cottage_clay_shingles(cv_r, 0, 6, 31, 43, seed=44, phase_x=0)
    _paint_horizontal_roof_ridge_and_eave(cv_r, 0, 31, ridge_y=3, eave_y=44)
    for y in range(3, 48):
        cv_r.px(29, y, tc[12] if (y % 5 != 4) else tc[7])
        cv_r.px(30, y, tc[7] if (y % 5 != 4) else tc[5])
        cv_r.px(31, y, tc[4])
    out.append(
        (
            {"id": "lf_roof_shingle_r", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34"},
            cv_r.to_image(),
        )
    )

    # 4. L-Annex Left Valley-Join Roof (`2x3` = 32x48px): tucks seamlessly into main 6w gable East slope!
    cv_aj = Canvas(2, 3, pal)
    paint_cottage_clay_shingles(cv_aj, 0, 6, 31, 43, seed=46, phase_x=0)
    _paint_horizontal_roof_ridge_and_eave(cv_aj, 0, 31, ridge_y=3, eave_y=44)
    # Cast diagonal valley shadow on left (`x=0..8`) where taller 6w front-gable block rises on the West!
    for y in range(3, 48):
        sh_w = 5 + ((y - 3) // 11)
        for x in range(0, min(31, sh_w)):
            if x == 0:
                cv_aj.px(x, y, tc[4])
            elif x <= 2:
                cv_aj.px(x, y, rd[3] if (y % 5 == 4) else tc[6])
            else:
                cur = cv_aj.get_rgb(x, y)
                if cur in (tc[23], tc[22], tc[21], tc[20], tc[19]):
                    cv_aj.px(x, y, tc[14])
                elif cur is not None:
                    cv_aj.px(x, y, tc[8])
    out.append(
        (
            {"id": "lf_annex_roof_join_l", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34"},
            cv_aj.to_image(),
        )
    )

    # 5. Compact 2w Side-Annex Complete Roof (`2x3` = 32x48px, for `house_03` Image 6 #10!)
    cv_a2 = Canvas(2, 3, pal)
    paint_cottage_clay_shingles(cv_a2, 0, 6, 31, 43, seed=48, phase_x=0)
    _paint_horizontal_roof_ridge_and_eave(cv_a2, 0, 31, ridge_y=3, eave_y=44)
    for y in range(3, 48):
        cv_a2.px(0, y, tc[4])
        cv_a2.px(1, y, tc[6])
        cv_a2.px(2, y, tc[8] if (y % 5 == 4) else tc[13])
        cv_a2.px(29, y, tc[12] if (y % 5 != 4) else tc[7])
        cv_a2.px(30, y, tc[7] if (y % 5 != 4) else tc[5])
        cv_a2.px(31, y, tc[4])
    out.append(
        (
            {"id": "lf_annex_roof_2w", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34"},
            cv_a2.to_image(),
        )
    )

    return out


# =============================================================================
# 4. STEEP 6w FRONT-FACING GABLE (`lf_gable_ridge_6w` + `lf_gable_tympanum_6w` + Oculus)
# =============================================================================


def _gable_slope_shingle_px(cv: Canvas, x: int, y: int) -> RGB:
    """3/4 receding clay-shingle pixel for steep `6w` (`96px`) front-gable roof (`x=0..95`)."""
    tc = cv.ramps["terracotta"]
    rd = cv.ramps["red"]
    gd = cv.ramps["gold"]

    # Central 4px sculpted 3D terracotta ridge roll (`x=46..49`)
    r_joint = (y % 5) == 0
    if x == 46:
        return tc[17] if r_joint else tc[23]
    if x == 47:
        return tc[15] if r_joint else (gd[1] if (y % 10 == 3) else tc[22])
    if x == 48:
        return tc[11] if r_joint else tc[17]
    if x == 49:
        return tc[5] if r_joint else tc[8]

    dx = abs(x - 47.5)
    diag = int(round(y - dx * 0.78))
    course = diag // 5
    cy = diag % 5
    sx = (x + (course & 1) * 2) % 4
    h = _hash2(x // 4, course, 61)

    if x < 46:
        # Sunlit West `╱` slope
        if x == 0:
            return tc[7]
        if x == 1:
            return tc[23] if cy != 4 else tc[13]
        if cy == 4:
            return tc[7] if sx in (0, 3) else tc[11]
        if cy == 0:
            return tc[13] if sx == 0 else (gd[1] if (h % 9 == 0 and sx == 1) else tc[23])
        if sx == 0:
            return tc[11] if cy == 3 else tc[15]
        if cy == 1:
            return tc[23] if sx in (1, 2) else tc[21]
        return tc[21] if (h & 1) else tc[19]
    else:
        # Shaded East `╲` slope
        if x == 95:
            return tc[4]
        if x == 94:
            return tc[8] if cy != 4 else tc[5]
        if cy == 4:
            return tc[4] if sx in (0, 3) else tc[6]
        if cy == 0:
            return tc[8] if sx == 0 else (tc[16] if (h % 3 == 0) else tc[14])
        if sx == 0:
            return tc[6]
        if cy == 1:
            return tc[14] if (h & 1) else rd[12]
        return tc[10] if (sx in (1, 2)) else tc[8]


def make_steep_front_gable_6w(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Author unified `6w x 6h` (`96x96px`) steep front gable and slice cleanly into `ridge` + `tympanum`."""
    full = Canvas(6, 6, pal)  # 96 x 96 px
    tc = full.ramps["terracotta"]
    pl = full.ramps["plaster"]
    gy = full.ramps["grey"]
    gd = full.ramps["gold"]

    # 1. Paint receding steep 3/4 gable roof silhouette across `y=2..91`
    # Top roof outline widens from center `(x=46..49, y=2)` down to `(x=0..95, y=34)` (`slope ~ 0.69`),
    # so at `y=32` (`ty=2` annex join!) it already spans almost full width (`x=2..93`, reaching `0..95` at `y=34`)!
    for y in range(2, 91):
        if y < 34:
            half_span = 2 + int(round((y - 2) * (46.0 / 32.0)))
            xl = max(0, 47 - half_span)
            xr = min(95, 48 + half_span)
        else:
            xl, xr = 0, 95
        for x in range(xl, xr + 1):
            if y < 34 and (x == xl or x == xl + 1):
                full.px(x, y, tc[7] if x == xl else tc[23])
            elif y < 34 and (x == xr or x == xr - 1):
                full.px(x, y, tc[4] if x == xr else tc[9])
            else:
                full.px(x, y, _gable_slope_shingle_px(full, x, y))

    # 2. Carve & paint the steep front-facing inverted-V (`∧`) bargeboard & cream plaster attic tympanum (`y=48..95`)
    # Front gable apex at `(x=47.5, y=50)` (`y=2` of `lf_gable_tympanum_6w`), descending at steep village angle
    # to `(x=0, y=90)` and `(x=95, y=90)` (`slope = 40 / 47.5 = 0.842`, matching Ref Image 2 Left Cottage!).
    apex_y = 50.0
    barge_thick = 5.0  # 5px sculpted timber + terracotta bargeboard

    for y in range(50, 96):
        for x in range(0, 96):
            dx = abs(x - 47.5)
            y_outer = apex_y + dx * 0.842  # outer top edge of front bargeboard
            y_inner = y_outer + barge_thick

            if y > 90 and (x < 2 or x > 93):
                # Below overhanging gable eave tips (`y=91..95`), step cleanly inward to `x=2..93` wall width!
                full.px(x, y, None)
                continue

            if y >= y_outer and y < y_inner:
                # Sculpted diagonal clay-verge & seasoned-oak bargeboard (`∧`)
                rel = y - y_outer
                if rel < 1.1:
                    full.px(x, y, tc[6] if x >= 48 else tc[8])
                elif rel < 2.6:
                    full.px(x, y, tc[23] if x < 48 else tc[16])
                elif rel < 3.9:
                    full.px(x, y, pl[4] if x < 48 else pl[1])
                else:
                    full.px(x, y, tc[5])
            elif y >= y_inner and y <= 89:
                # Inside warm cream-beige plaster triangular attic tympanum!
                # Collar tie-beam near apex (`y=60..62`, matching Ref Image 2!)
                if 60 <= y <= 62:
                    if y == 60:
                        full.px(x, y, tc[8])
                    elif y == 61:
                        full.px(x, y, pl[4] if (x % 4 != 0) else tc[16])
                    else:
                        full.px(x, y, tc[6])
                elif y < y_inner + 2.0:
                    # Crisp 2px warm under-bargeboard shadow onto cream plaster
                    full.px(x, y, pl[1] if y < y_inner + 1.0 else pl[5])
                else:
                    h = _hash2(x, y, 67)
                    col = pl[12] if (h % 3 != 0) else (pl[11] if (h & 1) else pl[10])
                    if x >= 76:
                        col = pl[9] if (h & 1) else pl[10]
                    full.px(x, y, col)

    # 3. Horizontal molded timber & cream-stone cornice stringcourse across `y=90..95`, `x=2..93`
    for x in range(2, 94):
        dentil = (x % 4) in (1, 2)
        full.px(x, 90, tc[6])
        full.px(x, 91, gd[1] if (x % 12 == 4) else pl[7])
        full.px(x, 92, tc[17] if dentil else tc[14])
        full.px(x, 93, tc[7] if dentil else tc[5])
        full.px(x, 94, pl[3] if dentil else gy[8])
        full.px(x, 95, tc[6] if (x % 4 == 0) else pl[0])
    # Clean West/East sel-out ends on cornice
    for y in range(90, 96):
        full.px(2, y, tc[7])
        full.px(93, y, tc[5])

    ridge_im = full.crop_tiles(0, 0, 6, 3)
    tymp_im = full.crop_tiles(0, 3, 6, 3)

    # 4. Centered Round Attic Oculus Window (`2x2` = 32x32px, stamped at `x=2, y=3` -> exact `x=47.5` gable center!)
    cv_oc = Canvas(2, 2, pal)
    bl = cv_oc.ramps["blue"]
    cx, cy = 15.5, 22.5  # sits cleanly below `y=60..62` (`py=12..14`) collar beam inside `y=64..88` (`py=14..30`)!
    r_out = 7.4
    r_in = 4.6
    for y in range(13, 32):
        for x in range(6, 26):
            d = math.hypot(x - cx, y - cy)
            if d <= r_in:
                # Cross mullions (`+`) + warm dark attic glass with amber reflection
                if abs(x - cx) < 0.85 or abs(y - cy) < 0.85:
                    cv_oc.px(x, y, tc[16] if (x + y < cx + cy) else tc[8])
                elif x < cx and y < cy:
                    cv_oc.px(x, y, gd[1] if (d < 2.6) else tc[17])
                else:
                    cv_oc.px(x, y, bl[3] if (x > cx and y > cy) else bl[1])
            elif d <= r_out:
                # Molded circular oak/sandstone frame (`⊕` matching Ref Image 2!)
                if d >= r_out - 0.95:
                    cv_oc.px(x, y, tc[6] if (x + y > cx + cy) else pl[1])
                elif (x - cx) + (y - cy) < -1.5:
                    cv_oc.px(x, y, pl[12])
                elif (x - cx) + (y - cy) < 2.0:
                    cv_oc.px(x, y, pl[6])
                else:
                    cv_oc.px(x, y, pl[2])
    cv_oc.add_drop_shadow(pl[0], x_max=26, y_max=31)

    return [
        ({"id": "lf_gable_ridge_6w", "role": "gable_front", "w": 6, "h": 3}, ridge_im),
        ({"id": "lf_gable_tympanum_6w", "role": "gable_front", "w": 6, "h": 3}, tymp_im),
        ({"id": "lf_win_attic_oculus_2w", "role": "window", "w": 2, "h": 2}, cv_oc.to_image()),
    ]


# =============================================================================
# 5. OPEN SIDE BARREL LEAN-TO SHED (`lf_leanto_roof_l_2w` + `lf_leanto_barrels_l_2w`)
# =============================================================================


def make_open_leanto_shed_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    tc = pal.ramps["terracotta"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    gd = pal.ramps["gold"]

    # 1. `lf_leanto_roof_l_2w` (`2x3` = 32x48px): Sloped clay-shingle lean-to shed roof bolted at `x=31`!
    cv_rf = Canvas(2, 3, pal)
    # Slopes downward-left from `x=31` (`y_top=6, y_bot=28`) to `x=1` (`y_top=23, y_bot=41`)
    for x in range(1, 32):
        frac = (31 - x) / 30.0
        yt = int(round(6 + frac * 17))
        yb = int(round(28 + frac * 13))
        for y in range(yt, yb + 1):
            ry = y - yt
            course = ry // 5
            cy = ry % 5
            sx = (x + course * 2) % 4
            h = _hash2(x // 4, course, 73)
            if y == yt:
                cv_rf.px(x, y, tc[7])
            elif y == yt + 1:
                cv_rf.px(x, y, gd[1] if (x % 7 == 2) else tc[23])
            elif x == 1:
                cv_rf.px(x, y, tc[6])
            elif x == 2:
                cv_rf.px(x, y, tc[22] if cy != 4 else tc[9])
            elif x == 31:
                # Flush dark flashing bolted right against cottage wall (`x=2` tile!)
                cv_rf.px(x, y, tc[5])
            elif y >= yb - 1:
                cv_rf.px(x, y, tc[5] if y == yb else (tc[15] if sx in (1, 2) else tc[7]))
            elif cy == 4:
                cv_rf.px(x, y, tc[6] if sx in (0, 3) else tc[9])
            elif sx == 0:
                cv_rf.px(x, y, tc[9] if cy >= 2 else tc[14])
            elif cy in (0, 1):
                cv_rf.px(x, y, tc[23] if (h & 1) else tc[21])
            else:
                cv_rf.px(x, y, tc[17] if (h % 3 != 0) else tc[14])

    # Angled dark-oak under-rafter beam + top of outer West timber post (`x=4..7, y=40..47`) + knee-brace
    for x in range(4, 32):
        yb_beam = int(round(29 + ((31 - x) / 30.0) * 13))
        for dy in range(1, 4):
            yy = yb_beam + dy
            if yy < 48:
                cv_rf.px(x, yy, tc[8] if dy == 1 else tc[5])
    # Outer left timber post top (`x=4..7, y=41..47`) + diagonal brace (`x=8..13`)
    for y in range(41, 48):
        cv_rf.px(4, y, tc[6])
        cv_rf.px(5, y, tc[17])
        cv_rf.px(6, y, tc[11])
        cv_rf.px(7, y, tc[5])
    for i in range(5):
        cv_rf.px(8 + i, 46 - i, tc[11])
        cv_rf.px(8 + i, 47 - i, tc[5])
    # Shaded back wall corner pocket under the lean-to (`x=22..31, y=31..47`)
    for x in range(22, 32):
        y_start = int(round(32 + ((31 - x) / 30.0) * 13))
        for y in range(y_start, 48):
            if x >= 29:
                cv_rf.px(x, y, tc[5])
            elif y < y_start + 3:
                cv_rf.px(x, y, tc[6])
    # Top of back tall oak barrel peeking right under the lean-to shadow (`x=18..29, y=42..47`)
    paint_barrel(cv_rf, 18, 41, 12, 14, shaded=True)

    # 2. `lf_leanto_barrels_l_2w` (`2x2` = 32x32px): Open timber post on left + stacked barrels & crock jar!
    cv_br = Canvas(2, 2, pal)
    # Continuation of outer left oak support post (`x=4..7, y=0..26`) + dressed stone plinth (`x=3..8, y=27..31`)
    for y in range(0, 27):
        cv_br.px(4, y, tc[6])
        cv_br.px(5, y, tc[17] if (y % 7 != 0) else tc[14])
        cv_br.px(6, y, tc[11])
        cv_br.px(7, y, tc[5])
    cv_br.rect(3, 27, 8, 28, gy[15])
    cv_br.rect(3, 29, 8, 30, gy[7])
    cv_br.hline(3, 8, 31, gy[2])
    cv_br.px(3, 27, pl[12])

    # Ground contact shadow pad under the barrels (`x=11..31, y=18..29`)
    cv_br.rect(28, 0, 31, 29, tc[5])  # flush shadow against cottage side wall
    for y in range(18, 29):
        for x in range(12, 31):
            if (x - 21) ** 2 / 95.0 + (y - 23) ** 2 / 32.0 <= 1.0:
                cv_br.px(x, y, tc[5])

    # Back barrel lower half (`x=18..29, y=0..12`, seamlessly continuing `y=41..47` above!)
    paint_barrel(cv_br, 18, -7, 12, 19, shaded=True)
    # Front sunlit coopered oak barrel (`x=11..23, y=4..22`)
    paint_barrel(cv_br, 11, 4, 13, 18, shaded=False)

    # Glazed warm-grey stoneware pickle/grain crock jar in front (`x=17..26, y=20..31`, matching Ref Image 2!)
    jcx, jcy = 21.5, 26.0
    for y in range(20, 32):
        for x in range(16, 28):
            if y in (20, 21):
                # Rolled ceramic jar rim & dark mouth
                if 18 <= x <= 25:
                    if y == 20:
                        cv_br.px(x, y, gy[18] if x < 22 else gy[11])
                    else:
                        cv_br.px(x, y, tc[5] if 19 <= x <= 24 else gy[8])
                continue
            dx = (x - jcx) / 4.8
            dy = (y - jcy) / 5.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.78 or y == 31:
                    cv_br.px(x, y, gy[2] if x > jcx else gy[5])
                elif x < jcx - 0.8 and y < jcy:
                    cv_br.px(x, y, gy[21] if (x == 19 and y == 24) else gy[17])
                elif x < jcx + 1.0:
                    cv_br.px(x, y, gy[13])
                else:
                    cv_br.px(x, y, gy[7])

    return [
        ({"id": "lf_leanto_roof_l_2w", "role": "porch_left", "w": 2, "h": 3}, cv_rf.to_image()),
        ({"id": "lf_leanto_barrels_l_2w", "role": "prop_addon", "w": 2, "h": 2}, cv_br.to_image()),
    ]


# =============================================================================
# 6. MODULAR SLOPED VERANDA ROOF, FOREGROUND POSTS (`P10`), & WOODSHED LOGS/BARRELS
# =============================================================================


def make_veranda_and_woodshed_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    gd = pal.ramps["gold"]

    # 1. Modular Sloped Veranda Roof (`1x2` = 16x32px: `l`, `mA`, `mB`, `r`)
    #    - `y=1..2`: wall ledger flashing
    #    - `y=3..16`: 3 staggered courses of sloped terracotta clay shingles
    #    - `y=17..18`: scalloped clay drip lip
    #    - `y=19..21`: sturdy horizontal seasoned-oak front lintel beam (`rows 3..5` of 2nd tile!)
    #    - `y=22..23`: crisp 2px cast shadow onto recessed wall below (leaves `y=24..31` = `py=8..15` clear!)
    for suffix, role, side, seed in (
        ("l", "porch_left", "left", 81),
        ("mA", "porch_mid", "mid", 82),
        ("mB", "porch_mid", "mid", 89),
        ("r", "porch_right", "right", 84),
    ):
        cv = Canvas(1, 2, pal)
        xa = 1 if side == "left" else 0
        xb = 14 if side == "right" else 15
        paint_cottage_clay_shingles(cv, xa, 3, xb, 16, seed=seed, phase_x=0)
        for x in range(xa, xb + 1):
            scallop = (x % 4) in (1, 2)
            cv.px(x, 1, tc[6])
            cv.px(x, 2, gd[1] if (x % 8 == 3) else tc[22])
            cv.px(x, 17, tc[16] if scallop else tc[7])
            cv.px(x, 18, tc[7] if scallop else tc[5])
            # Horizontal oak lintel beam (`y=19..21`)
            cv.px(x, 19, tc[17] if (x % 6 != 0) else tc[14])
            cv.px(x, 20, tc[11] if (x % 4 != 0) else tc[8])
            cv.px(x, 21, tc[5])
        # Wall shadow under beam (`x=2..15` on left, `0..15` on mid, `0..13` on right so it never bleeds outside wall!)
        sxa = 2 if side == "left" else 0
        sxb = 13 if side == "right" else 15
        for x in range(sxa, sxb + 1):
            cv.px(x, 22, tc[6])
            cv.px(x, 23, pl[2])

        if side == "left":
            for y in range(1, 22):
                cv.px(1, y, tc[6])
                cv.px(2, y, tc[23] if y < 18 else tc[14])
        elif side == "right":
            for y in range(1, 22):
                cv.px(13, y, tc[11] if y < 18 else tc[8])
                cv.px(14, y, tc[4])

        out.append(({"id": f"lf_veranda_roof_{suffix}", "role": role, "w": 1, "h": 2}, cv.to_image()))

    # 2. Foreground Full-Height Veranda Posts (`1x3` = 16x48px, `porch_column` passing `P10` >= 38px!)
    #    Stamped starting at the 2nd tile of `lf_veranda_roof_*`:
    #    `py=3..5` locks directly into `y=19..21` horizontal oak lintel beam -> `py=3..46` = `44px >= 38px`!
    for suffix, is_left in (("l", True), ("r", False)):
        cv_p = Canvas(1, 3, pal)
        px0 = 3 if is_left else 8  # x=3..7 on left post, x=8..12 on right post
        for y in range(3, 42):
            cv_p.px(px0, y, tc[6])
            cv_p.px(px0 + 1, y, tc[23] if (y % 8 != 0) else tc[17])
            cv_p.px(px0 + 2, y, tc[16] if (y % 6 != 0) else tc[13])
            cv_p.px(px0 + 3, y, tc[9])
            cv_p.px(px0 + 4, y, tc[5])
        # Sculpted capital collar (`y=6..7`)
        cv_p.hline(px0 - 1, px0 + 5, 6, tc[17])
        cv_p.hline(px0 - 1, px0 + 5, 7, tc[6])
        # Diagonal timber knee-brace (`⌜` on left post, `⌝` on right post)
        for i in range(6):
            bx = (px0 + 5 + i) if is_left else (px0 - 1 - i)
            by = 11 - i
            cv_p.px(bx, by, tc[16] if is_left else tc[12])
            cv_p.px(bx, by + 1, tc[6])
        # Dressed warm-stone plinth pedestal (`y=42..46`, total continuous vertical run `3..46` = 44px >= 38px!)
        cv_p.rect(px0 - 1, 42, px0 + 5, 43, pl[7])
        cv_p.hline(px0 - 1, px0 + 4, 42, pl[12])
        cv_p.rect(px0 - 1, 44, px0 + 5, 45, gy[8])
        cv_p.hline(px0 - 1, px0 + 5, 46, gy[2])

        out.append(({"id": f"lf_veranda_post_{suffix}", "role": "porch_column", "w": 1, "h": 3}, cv_p.to_image()))

    # 3. `lf_woodshed_logs_barrels_4w` (`4x2` = 64x32px): Sheltered split firewood crib + twin oak barrels!
    cv_ws = Canvas(4, 2, pal)
    # Smooth warm recessed porch shadow cast onto the cream plaster wall (`x=2..61, y=6..14`)
    for y in range(6, 15):
        for x in range(2, 62):
            if y == 6:
                cv_ws.px(x, y, tc[6])
            elif y in (7, 8):
                cv_ws.px(x, y, pl[1] if ((x + y) % 4 != 0) else pl[0])
            elif y in (9, 10):
                cv_ws.px(x, y, pl[3] if ((x + y) % 3 != 0) else pl[4])
            elif y in (11, 12):
                cv_ws.px(x, y, pl[5])
            else:
                cv_ws.px(x, y, pl[7])

    # Left half (`x=10..34, y=13..31`): Timber-framed firewood rack packed with split golden-oak log end-grains!
    # Rack side cradles (`x=10..11` and `x=33..34`) + bottom sleeper (`y=29..31`)
    cv_ws.rect(10, 14, 11, 31, tc[8])
    cv_ws.vline(10, 14, 31, tc[16])
    cv_ws.rect(33, 14, 34, 31, tc[6])
    cv_ws.rect(10, 29, 34, 31, tc[5])
    cv_ws.hline(11, 33, 29, tc[11])

    # 4 staggered tiers of split round/half-round firewood logs (`x=12..32, y=14..28`)
    log_rows = [
        (26, [13, 17, 21, 25, 29]),
        (23, [15, 19, 23, 27, 31]),
        (20, [13, 17, 21, 25, 29]),
        (17, [16, 20, 24, 28]),
    ]
    # First draw dark bark crevices behind logs
    cv_ws.rect(12, 17, 32, 28, tc[5])
    for ly, lxs in log_rows:
        # Receding top bark length (`ly-3 .. ly-1`) visible on top tier!
        if ly == 17:
            for lx in lxs:
                cv_ws.rect(lx - 1, 13, lx + 1, 15, tc[11])
                cv_ws.px(lx, 13, tc[16])
        for lx in lxs:
            # 3x3 split heartwood end-grain face (`pl[11..12]` / `gd[1]` center + `tc[19]` ring + `tc[6]` bark)
            cv_ws.rect(lx - 1, ly - 1, lx + 1, ly + 1, tc[19])
            cv_ws.px(lx - 1, ly - 1, gd[1])
            cv_ws.px(lx, ly - 1, pl[12])
            cv_ws.px(lx, ly, pl[10])
            cv_ws.px(lx + 1, ly + 1, tc[8])

    # Right half (`x=37..57, y=9..31`): Back barrel + front coopered oak barrel nested under the right porch eave!
    paint_barrel(cv_ws, 44, 9, 12, 18, shaded=True)
    paint_barrel(cv_ws, 37, 13, 12, 18, shaded=False)

    out.append(({"id": "lf_woodshed_logs_barrels_4w", "role": "prop_addon", "w": 4, "h": 2}, cv_ws.to_image()))
    return out


# =============================================================================
# 7. POINTED DORMER, BROAD 3w FLOWERBOX BAY WINDOW, HOODED WINDOW, CHIMNEY & AO
# =============================================================================


def make_dormer_windows_chimney_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    pl = pal.ramps["plaster"]
    gy = pal.ramps["grey"]
    gd = pal.ramps["gold"]
    gr = pal.ramps["green"]
    bl = pal.ramps["blue"]
    rd = pal.ramps["red"]

    # 1. `lf_dormer_pointed_2w` (`2x2` = 32x32px, role `crown`): Steep pointed roof dormer (Ref Image 2 Right!)
    cv_dm = Canvas(2, 2, pal)
    # Mini receding ridge roll (`x=15..16, y=2..10`) tying into main roof + widening roof cheeks (`y=2..26`)
    for y in range(2, 28):
        half_w = min(14, 2 + int(round((y - 2) * 0.62)))
        xl, xr = 15 - half_w, 16 + half_w
        for x in range(xl, xr + 1):
            # Front inverted-V dormer gable starts at apex `(15.5, 8)`
            dx = abs(x - 15.5)
            y_barge = 8.0 + dx * 1.05
            if y < y_barge:
                if x in (15, 16):
                    cv_dm.px(x, y, tc[23] if x == 15 else tc[14])
                elif x < 15:
                    cv_dm.px(x, y, tc[22] if ((x + y) % 3 != 0) else tc[16])
                else:
                    cv_dm.px(x, y, tc[12] if ((x + y) % 3 != 0) else tc[7])
            elif y < y_barge + 3.2:
                # Pointed timber bargeboard (`∧`)
                rel = y - y_barge
                if rel < 1.1:
                    cv_dm.px(x, y, tc[6])
                elif rel < 2.2:
                    cv_dm.px(x, y, gd[1] if x < 16 else tc[19])
                else:
                    cv_dm.px(x, y, tc[5])
            elif 6 <= x <= 25 and y <= 27:
                # Warm timber dormer face + recessed attic casement window (`x=11..20, y=16..25`)
                cv_dm.px(x, y, pl[5] if x < 16 else pl[2])
    # Dormer attic window (`x=11..20, y=16..25`) + sill (`y=26..27`)
    cv_dm.rect(10, 15, 21, 26, tc[7])
    cv_dm.rect(11, 16, 20, 25, bl[0])
    cv_dm.rect(12, 17, 14, 24, bl[2])
    cv_dm.rect(17, 17, 19, 24, bl[1])
    cv_dm.px(12, 17, gd[1])
    cv_dm.px(17, 17, tc[23])
    cv_dm.vline(15, 16, 25, tc[16])
    cv_dm.vline(16, 16, 25, tc[8])
    cv_dm.hline(11, 20, 20, tc[14])
    cv_dm.hline(8, 23, 27, tc[17])
    cv_dm.hline(7, 24, 28, tc[5])
    cv_dm.add_drop_shadow(tc[4], x_max=30, y_max=30)
    out.append(({"id": "lf_dormer_pointed_2w", "role": "crown", "w": 2, "h": 2}, cv_dm.to_image()))

    # 2. `lf_win_bay_flower_3w` (`3x2` = 48x32px, role `window`): Broad 3-bay hooded flowerbox window (Ref Image 2 Right!)
    cv_bw = Canvas(3, 2, pal)
    # Mini hipped 2-course clay-shingle hood roof (`y=1..9`, widening from `x=6..41` to `x=2..45`)
    for y in range(1, 10):
        inset = max(0, (8 - y) // 2)
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if y == 1:
                cv_bw.px(x, y, tc[7])
            elif y == 2:
                cv_bw.px(x, y, gd[1] if (x % 6 == 2) else tc[23])
            elif y == 9:
                cv_bw.px(x, y, tc[5] if (x % 4 in (0, 3)) else tc[15])
            elif x in (xl, xl + 1):
                cv_bw.px(x, y, tc[7] if x == xl else tc[23])
            elif x in (xr, xr - 1):
                cv_bw.px(x, y, tc[4] if x == xr else tc[9])
            else:
                cy = (y - 3) % 3
                sx = (x + ((y - 3) // 3) * 2) % 4
                cv_bw.px(x, y, tc[7] if (cy == 2 and sx in (0, 3)) else (tc[22] if cy == 0 else tc[16]))

    # 3-Bay Warm Leaded Timber Window Frame (`x=5..42, y=10..23`)
    cv_bw.rect(5, 10, 42, 23, tc[7])
    cv_bw.rect(6, 11, 41, 22, tc[17])
    for bay_x in (7, 19, 31):
        # 10x10 bay aperture divided into warm sunlit cream/amber lattice panes (matching Ref Image 2!)
        cv_bw.rect(bay_x, 12, bay_x + 9, 21, tc[8])
        for py in (12, 17):
            for px_i in (bay_x, bay_x + 5):
                cv_bw.rect(px_i, py, px_i + 3, py + 3, pl[6] if py == 12 else pl[3])
                cv_bw.px(px_i, py, pl[12])
                cv_bw.px(px_i + 1, py + 1, gd[1] if py == 12 else pl[9])
        # Crisp oak mullions
        cv_bw.vline(bay_x + 4, 12, 21, tc[16])
        cv_bw.hline(bay_x, bay_x + 9, 16, tc[16])

    # Lush Full-Width Timber Flowerbox (`x=4..43, y=24..29`) with foliage & white/pink/lavender blossoms!
    cv_bw.rect(5, 26, 42, 29, tc[11])
    cv_bw.hline(5, 42, 26, tc[19])
    cv_bw.hline(5, 42, 29, tc[5])
    for x in range(4, 44):
        h = _hash2(x, 24, 91)
        cv_bw.px(x, 23, gr[5] if (h & 1) else gr[3])
        cv_bw.px(x, 24, gr[6] if (h % 3 == 0) else gr[4])
        cv_bw.px(x, 25, gr[2] if (h & 1) else gr[0])
        if x % 3 == 1:
            blossom = gy[25] if (x % 6 == 1) else (bl[7] if (x % 9 == 4) else gy[23])
            cv_bw.px(x, 23 if (h & 1) else 24, blossom)
    cv_bw.add_drop_shadow(tc[5], x_max=46, y_max=30)
    out.append(({"id": "lf_win_bay_flower_3w", "role": "window", "w": 3, "h": 2}, cv_bw.to_image()))

    # 3. `lf_win_hood_flower_2w` (`2x2` = 32x32px, role `window`): Cottage hooded flowerbox window (Ref Image 2 Left!)
    cv_hw = Canvas(2, 2, pal)
    for y in range(2, 10):
        inset = max(0, (8 - y) // 2)
        xl, xr = 4 + inset, 27 - inset
        for x in range(xl, xr + 1):
            if y == 2:
                cv_hw.px(x, y, tc[7])
            elif y == 3:
                cv_hw.px(x, y, tc[23])
            elif y == 9:
                cv_hw.px(x, y, tc[5] if (x % 4 in (0, 3)) else tc[15])
            elif x == xl:
                cv_hw.px(x, y, tc[7])
            elif x == xr:
                cv_hw.px(x, y, tc[4])
            else:
                cv_hw.px(x, y, tc[22] if ((x + y) % 3 != 0) else tc[14])

    # Mullioned cottage window (`x=8..23, y=10..23`) + lavender flowerbox (`x=7..24, y=24..28`)
    cv_hw.rect(8, 10, 23, 23, tc[7])
    cv_hw.rect(9, 11, 22, 22, tc[17])
    for py in (12, 17):
        for px_i in (10, 16):
            cv_hw.rect(px_i, py, px_i + 4, py + 3, pl[7] if py == 12 else pl[4])
            cv_hw.px(px_i, py, pl[12])
            cv_hw.px(px_i + 1, py + 1, gd[1])
    cv_hw.vline(15, 11, 22, tc[16])
    cv_hw.hline(9, 22, 16, tc[16])

    cv_hw.rect(7, 25, 24, 28, tc[11])
    cv_hw.hline(7, 24, 25, tc[19])
    cv_hw.hline(7, 24, 28, tc[5])
    for x in range(7, 25):
        h = _hash2(x, 24, 97)
        cv_hw.px(x, 23, gr[5] if (h & 1) else gr[3])
        cv_hw.px(x, 24, gr[2] if (h & 1) else gr[0])
        if x % 2 == 0 and 8 <= x <= 23:
            cv_hw.px(x, 23, bl[7] if (x % 4 == 0) else gy[23])
    cv_hw.add_drop_shadow(tc[5], x_max=29, y_max=29)
    out.append(({"id": "lf_win_hood_flower_2w", "role": "window", "w": 2, "h": 2}, cv_hw.to_image()))

    # 4. `lf_chimney_stone_2x2` (`2x2` = 32x32px, role `chimney_topdown`, passes `P9`!)
    #    Sculpted pale-stone rim cap (`□`, maxL >= 210) enclosing deep dark flue well (`■`, minL <= 20)
    #    over coursed warm sandstone/brick shaft (matching Ref Image 2 chimneys!).
    cv_ch = Canvas(2, 2, pal)
    # Top 3/4 rectangular stone rim cap (`x=6..25, y=1..9`)
    cv_ch.rect(6, 1, 25, 9, gy[18])
    cv_ch.hline(6, 25, 1, gy[25])  # bright sunlit rim (`#f7fdff`, L ~ 251 >= 95!)
    cv_ch.vline(6, 1, 9, gy[22])
    cv_ch.vline(25, 1, 9, gy[8])
    cv_ch.hline(6, 25, 9, gy[7])
    # Deep soot flue well (`x=9..22, y=3..7`, `tc[1]` L ~ 22 <= 50!)
    cv_ch.rect(9, 3, 22, 7, tc[1])
    cv_ch.hline(9, 22, 3, tc[4])
    cv_ch.vline(9, 3, 7, tc[5])
    # Neck cornice (`y=10..11`) + coursed warm stone/brick chimney shaft (`x=7..24, y=12..28`)
    cv_ch.hline(7, 24, 10, gy[5])
    cv_ch.hline(7, 24, 11, pl[3])
    for y in range(12, 29):
        course = (y - 12) // 3
        is_m = ((y - 12) % 3) == 2
        for x in range(7, 25):
            v_j = ((x + course * 3) % 6) == 0
            if x == 7:
                cv_ch.px(x, y, pl[6])
            elif x >= 22:
                cv_ch.px(x, y, gy[6] if x == 24 else pl[0])
            elif is_m or v_j:
                cv_ch.px(x, y, pl[1])
            else:
                h = _hash2(x // 6, course, 103)
                cv_ch.px(x, y, pl[6] if (h % 3 == 0) else (tc[16] if (h % 4 == 1) else pl[4]))
    # Warm terracotta-and-mortar saddle collar (`y=26..29`) that sits naturally on any shingle slope
    for x in range(7, 25):
        cv_ch.px(x, 26, tc[15] if x < 16 else tc[11])
        cv_ch.px(x, 27, tc[8] if (x % 3 != 0) else tc[6])
        if 8 <= x <= 23:
            cv_ch.px(x, 28, tc[6] if x < 17 else rd[3])
    out.append(({"id": "lf_chimney_stone_2x2", "role": "chimney_topdown", "w": 2, "h": 2}, cv_ch.to_image()))

    # 5. `lf_ao_wing_seam_1x3` (`1x3` = 16x48px, role `crown`): Soft 2px L-wing ambient occlusion shadow!
    cv_ao = Canvas(1, 3, pal)
    for y in range(0, 48):
        cv_ao.px(0, y, gy[5] if y < 44 else gy[2])
        cv_ao.px(1, y, pl[1] if y < 44 else gy[5])
    out.append(({"id": "lf_ao_wing_seam_1x3", "role": "crown", "w": 1, "h": 3}, cv_ao.to_image()))

    # 6. `lf_gable_junc_r_1x1` (`1x1` = 16x16px, role `crown`): Seals `x=14..15, y=10..15` right gable-cornice to annex join!
    cv_gj = Canvas(1, 1, pal)
    for x in (14, 15):
        cv_gj.px(x, 10, tc[6])
        cv_gj.px(x, 11, pl[3])
        cv_gj.px(x, 12, tc[11])
        cv_gj.px(x, 13, tc[5])
        cv_gj.px(x, 14, gy[6])
        cv_gj.px(x, 15, tc[5])
    out.append(({"id": "lf_gable_junc_r_1x1", "role": "crown", "w": 1, "h": 1}, cv_gj.to_image()))

    return out


# =============================================================================
# 8. THREE SIGNATURE FARMSTEAD RECIPES (2-Layer RPG Maker + Shared v3 Parts)
# =============================================================================


def build_three_farmstead_recipes() -> list[BuildingRecipe]:
    """Build the 3 distinct `03_lean_to_farmstead` houses matching Ref Image 2 & Image 6 #10."""

    # -------------------------------------------------------------------------
    # House 1: `house_01_l_gable_cottage` (10w x 9h)
    # 10w steep 6w front-gable plaster house with attic oculus + lower 4w right annex wing!
    # -------------------------------------------------------------------------
    h1_stamps: list[dict[str, Any]] = [
        # Lower 4w Right Annex Wing (`x=6..9, y=2..7`, stepped 1 tile north -> true L-footprint!)
        {"part": "lf_annex_roof_join_l", "x": 6, "y": 2},
        {"part": "lf_roof_shingle_r", "x": 8, "y": 2},
        {"part": "lf_wall_frieze_mA", "x": 6, "y": 5},
        {"part": "lf_wall_frieze_mB", "x": 7, "y": 5},
        {"part": "lf_wall_frieze_mA", "x": 8, "y": 5},
        {"part": "lf_wall_frieze_r", "x": 9, "y": 5},
        {"part": "lf_wall_plaster1f_mA", "x": 6, "y": 6},
        {"part": "lf_wall_plaster1f_mB", "x": 7, "y": 6},
        {"part": "lf_wall_plaster1f_mA", "x": 8, "y": 6},
        {"part": "lf_wall_plaster1f_r", "x": 9, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 5},
        # Main Steep 6w Front-Gable Block (`x=0..5, y=0..8`, projects 1 tile south to `y=8`!)
        {"part": "lf_gable_ridge_6w", "x": 0, "y": 0},
        {"part": "lf_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "lf_gable_tympanum_6w", "x": 0, "y": 3},
        {"part": "lf_gable_junc_r_1x1", "x": 5, "y": 5},
        {"part": "lf_win_attic_oculus_2w", "x": 2, "y": 3},
        # 1F Warm Cream Plaster Facade (`y=6..8`, airtight step-corner at `x=5`!)
        {"part": "lf_wall_frieze_l", "x": 0, "y": 6},
        {"part": "lf_wall_frieze_mA", "x": 1, "y": 6},
        {"part": "lf_wall_frieze_mB", "x": 2, "y": 6},
        {"part": "lf_wall_frieze_mA", "x": 3, "y": 6},
        {"part": "lf_wall_frieze_mB", "x": 4, "y": 6},
        {"part": "lf_wall_junc_frieze_r", "x": 5, "y": 6},
        {"part": "lf_wall_plaster1f_l", "x": 0, "y": 7},
        {"part": "lf_wall_plaster1f_mB", "x": 1, "y": 7},
        {"part": "lf_wall_plaster1f_mA", "x": 2, "y": 7},
        {"part": "lf_wall_plaster1f_mB", "x": 3, "y": 7},
        {"part": "lf_wall_plaster1f_mA", "x": 4, "y": 7},
        {"part": "lf_wall_step_plaster1f_r", "x": 5, "y": 7},
        # Upper Overlays: Hooded flowerbox windows + shared v3 doorway cavity (ZERO overlap!)
        {"part": "lf_win_hood_flower_2w", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "lf_win_hood_flower_2w", "x": 4, "y": 6},
        {"part": "lf_win_hood_flower_2w", "x": 7, "y": 5},
    ]
    rec_h1 = BuildingRecipe(
        id="house_01_l_gable_cottage",
        name="세로 앞박공 원형다락창 회반죽 농가 + 우측 단층 L자 별채 (10×9)",
        style="03_lean_to_farmstead",
        archetype="l_gable_cottage",
        mood="sunny_flowerbox",
        width=10,
        height=9,
        stamps=tuple(h1_stamps),
        door_events=(
            DoorEventSpec(
                x=2,
                y=7,
                w=2,
                h=2,
                cavity_part="cavity_double_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
                frames=4,
            ),
        ),
        door={"x": 2, "y": 7, "w": 2, "h": 2},
        tags=("front_gable_6w", "attic_oculus", "l_wing_annex", "plaster"),
        params={"heroOffset": (68, 124)},
    )

    # -------------------------------------------------------------------------
    # House 2: `house_02_leanto_shed_house` (12w x 8h)
    # 12w dormered village house with left open barrel lean-to shed + right front covered woodshed porch!
    # -------------------------------------------------------------------------
    h2_stamps: list[dict[str, Any]] = [
        # Main 10w Village Shingle Roof (`x=2..11, y=1..3`) + Central Ridge Chimney + Twin Pointed Dormers!
        {"part": "lf_roof_shingle_l", "x": 2, "y": 1},
        {"part": "lf_roof_shingle_mA", "x": 4, "y": 1},
        {"part": "lf_roof_shingle_mB", "x": 5, "y": 1},
        {"part": "lf_roof_shingle_mA", "x": 6, "y": 1},
        {"part": "lf_roof_shingle_mB", "x": 7, "y": 1},
        {"part": "lf_roof_shingle_mA", "x": 8, "y": 1},
        {"part": "lf_roof_shingle_mB", "x": 9, "y": 1},
        {"part": "lf_roof_shingle_r", "x": 10, "y": 1},
        {"part": "lf_chimney_stone_2x2", "x": 6, "y": 0},
        {"part": "lf_dormer_pointed_2w", "x": 4, "y": 1},
        {"part": "lf_dormer_pointed_2w", "x": 8, "y": 1},
        # Main 10w Warm Cream Plaster Facade (`x=2..11, y=4..6`, flush left ledger at `x=2`!)
        {"part": "lf_wall_junc_frieze_l", "x": 2, "y": 4},
        {"part": "lf_wall_frieze_mA", "x": 3, "y": 4},
        {"part": "lf_wall_frieze_mB", "x": 4, "y": 4},
        {"part": "lf_wall_frieze_mA", "x": 5, "y": 4},
        {"part": "lf_wall_frieze_mB", "x": 6, "y": 4},
        {"part": "lf_wall_frieze_mA", "x": 7, "y": 4},
        {"part": "lf_wall_frieze_mB", "x": 8, "y": 4},
        {"part": "lf_wall_frieze_mA", "x": 9, "y": 4},
        {"part": "lf_wall_frieze_mB", "x": 10, "y": 4},
        {"part": "lf_wall_frieze_r", "x": 11, "y": 4},
        {"part": "lf_wall_junc_plaster1f_l", "x": 2, "y": 5},
        {"part": "lf_wall_plaster1f_mA", "x": 3, "y": 5},
        {"part": "lf_wall_plaster1f_mB", "x": 4, "y": 5},
        {"part": "lf_wall_plaster1f_mA", "x": 5, "y": 5},
        {"part": "lf_wall_plaster1f_mB", "x": 6, "y": 5},
        {"part": "lf_wall_plaster1f_mA", "x": 7, "y": 5},
        {"part": "lf_wall_plaster1f_mB", "x": 8, "y": 5},
        {"part": "lf_wall_plaster1f_mA", "x": 9, "y": 5},
        {"part": "lf_wall_plaster1f_mB", "x": 10, "y": 5},
        {"part": "lf_wall_plaster1f_r", "x": 11, "y": 5},
        # Left 2w Open Timber-Post Barrel & Crock Lean-To Shed (`x=0..1, y=2..6`)
        {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 2},
        {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 5},
        # Left Facade: Broad 3w Projecting Flowerbox Bay Window (`x=3..5, y=4..5`)
        {"part": "lf_win_bay_flower_3w", "x": 3, "y": 4},
        # Center Facade: Shared v3 Cottage Doorway Cavity (`x=6..7, y=5..6`)
        {"part": "cavity_double_2x2", "x": 6, "y": 5},
        # Right Facade: 4w Covered Woodshed Porch (`x=8..11, y=4..7` — sloped roof + firewood/barrels + front posts!)
        {"part": "lf_woodshed_logs_barrels_4w", "x": 8, "y": 5},
        {"part": "lf_veranda_roof_l", "x": 8, "y": 4},
        {"part": "lf_veranda_roof_mA", "x": 9, "y": 4},
        {"part": "lf_veranda_roof_mB", "x": 10, "y": 4},
        {"part": "lf_veranda_roof_r", "x": 11, "y": 4},
        {"part": "lf_veranda_post_l", "x": 8, "y": 5},
        {"part": "lf_veranda_post_r", "x": 11, "y": 5},
    ]
    rec_h2 = BuildingRecipe(
        id="house_02_leanto_shed_house",
        name="쌍도머 농가 + 좌측 개방형 오크통 처마창고 & 우측 장작 베란다 (12×8)",
        style="03_lean_to_farmstead",
        archetype="leanto_shed_house",
        mood="village_harvest",
        width=12,
        height=8,
        stamps=tuple(h2_stamps),
        door_events=(
            DoorEventSpec(
                x=6,
                y=5,
                w=2,
                h=2,
                cavity_part="cavity_double_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
                frames=4,
            ),
        ),
        door={"x": 6, "y": 5, "w": 2, "h": 2},
        tags=("twin_dormer", "open_barrel_leanto", "woodshed_porch_4w", "bay_flowerbox_3w"),
        params={"heroOffset": (66, 98)},
    )

    # -------------------------------------------------------------------------
    # House 3: `house_03_veranda_gable` (8w x 10h)
    # 8w front-gable farmhouse with full-width columned front veranda porch + side annex (Ref Image 6 #10!)
    # -------------------------------------------------------------------------
    h3_stamps: list[dict[str, Any]] = [
        # Right 2w Lower Side Annex (`x=6..7, y=3..8`, tucked cleanly into East side of 6w gable!)
        {"part": "lf_annex_roof_2w", "x": 6, "y": 3},
        {"part": "lf_wall_frieze_mA", "x": 6, "y": 6},
        {"part": "lf_wall_frieze_r", "x": 7, "y": 6},
        {"part": "lf_wall_plaster1f_mA", "x": 6, "y": 7},
        {"part": "lf_wall_plaster1f_r", "x": 7, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 6, "y": 6},
        # Main 6w Steep Front-Gable Block (`x=0..5, y=0..8`)
        {"part": "lf_gable_ridge_6w", "x": 0, "y": 0},
        {"part": "lf_chimney_stone_2x2", "x": 3, "y": 0},
        {"part": "lf_gable_tympanum_6w", "x": 0, "y": 3},
        {"part": "lf_gable_junc_r_1x1", "x": 5, "y": 5},
        {"part": "lf_win_attic_oculus_2w", "x": 2, "y": 3},
        # 1F Warm Cream Plaster Wall (`x=0..5, y=6..8`, flush right join at `x=5`!)
        {"part": "lf_wall_frieze_l", "x": 0, "y": 6},
        {"part": "lf_wall_frieze_mA", "x": 1, "y": 6},
        {"part": "lf_wall_frieze_mB", "x": 2, "y": 6},
        {"part": "lf_wall_frieze_mA", "x": 3, "y": 6},
        {"part": "lf_wall_frieze_mB", "x": 4, "y": 6},
        {"part": "lf_wall_junc_frieze_r", "x": 5, "y": 6},
        {"part": "lf_wall_plaster1f_l", "x": 0, "y": 7},
        {"part": "lf_wall_plaster1f_mB", "x": 1, "y": 7},
        {"part": "lf_wall_plaster1f_mA", "x": 2, "y": 7},
        {"part": "lf_wall_plaster1f_mB", "x": 3, "y": 7},
        {"part": "lf_wall_plaster1f_mA", "x": 4, "y": 7},
        {"part": "lf_wall_junc_plaster1f_r", "x": 5, "y": 7},
        # Sheltered 1F Windows + Shared v3 Cottage Double Doorway Cavity (`y=7..8`)
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 7},
        # Full-Width 6w Columned Front Veranda Porch (`x=0..5, y=6..9`, projecting 1 tile forward to `y=9`!)
        {"part": "lf_veranda_roof_l", "x": 0, "y": 6},
        {"part": "lf_veranda_roof_mA", "x": 1, "y": 6},
        {"part": "lf_veranda_roof_mB", "x": 2, "y": 6},
        {"part": "lf_veranda_roof_mA", "x": 3, "y": 6},
        {"part": "lf_veranda_roof_mB", "x": 4, "y": 6},
        {"part": "lf_veranda_roof_r", "x": 5, "y": 6},
        {"part": "lf_veranda_post_l", "x": 0, "y": 7},
        {"part": "lf_veranda_post_r", "x": 5, "y": 7},
    ]
    rec_h3 = BuildingRecipe(
        id="house_03_veranda_gable",
        name="세로 앞박공 전폭 기둥 베란다 농가 + 우측 측익 별채 (8×10, Image 6 #10)",
        style="03_lean_to_farmstead",
        archetype="veranda_gable",
        mood="cozy_evening_veranda",
        width=8,
        height=10,
        stamps=tuple(h3_stamps),
        door_events=(
            DoorEventSpec(
                x=2,
                y=7,
                w=2,
                h=2,
                cavity_part="cavity_double_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
                frames=4,
            ),
        ),
        door={"x": 2, "y": 7, "w": 2, "h": 2},
        tags=("front_gable_6w", "full_width_veranda", "side_annex_2w", "image6_10"),
        params={"heroOffset": (52, 134)},
    )

    return [rec_h1, rec_h2, rec_h3]


# =============================================================================
# 9. GRASS + 24x32 HERO SCENE RENDERING, ANIMATED DOOR GIF, & 2x QA SHOWCASE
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
    show_closed_door: bool = True,
) -> Image.Image:
    """Render compiled 2-layer house (`lower` + `upper` + separate door overlay) on grass + 24x32 hero."""
    pad_x = 16
    pad_top = 12
    pad_bot = 24
    bw, bh = compiled.cavity_image.size
    scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)

    # 1. RPG Maker Lower Layer (`intact walls & shingle roofs`)
    scene.alpha_composite(compiled.lower_image, (pad_x, pad_top))
    # 2. RPG Maker Upper Layer (`transparent windows, cavities, dormers, lean-to, veranda`)
    scene.alpha_composite(compiled.upper_image, (pad_x, pad_top))

    # 3. Separate Event Layer: 4-frame animated door sprite over dark doorway cavity
    if door_override is not None:
        dev = compiled.recipe.door_events[0]
        scene.alpha_composite(door_override, (pad_x + dev.x * TILE_SIZE, pad_top + dev.y * TILE_SIZE))
    elif show_closed_door:
        scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)
        scene.alpha_composite(compiled.closed_door_image, (pad_x, pad_top))

    # 4. 24x32 Hero standing naturally on grass beside/front of threshold (zero door occlusion!)
    hx_rel, hy_rel = compiled.recipe.params.get("heroOffset", (32, bh - 20))
    scene.alpha_composite(hero_im, (pad_x + int(hx_rel), pad_top + int(hy_rel)))
    return scene


def build_anim_house_02_gif(
    compiled_h2: CompiledLayeredBuilding,
    door_strip: Image.Image,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Create 2x nearest-neighbor animated GIF of `house_02_leanto_shed_house` swinging its 4-frame door."""
    frame_specs: list[tuple[Image.Image | None, int]] = [
        (door_strip.crop((0, 0, 32, 32)), 520),
        (door_strip.crop((32, 0, 64, 32)), 140),
        (door_strip.crop((64, 0, 96, 32)), 140),
        (door_strip.crop((96, 0, 128, 32)), 220),
        (None, 420),  # wide-open dark doorway cavity!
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
            show_closed_door=(d_im is not None),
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


def build_qa_showcase(
    house_renders: list[tuple[CompiledLayeredBuilding, Image.Image]],
    part_map: dict[str, Image.Image],
    out_png: Path,
) -> None:
    """Render 2x nearest-neighbor zoomed QA showcase of all 3 houses + gable/lean-to/veranda/window parts."""
    scale = 2
    bg_col = (18, 22, 28, 255)
    card_bg = (28, 34, 44, 255)
    border_col = (64, 78, 96, 255)

    font = _load_qa_font(12)
    sub_font = _load_qa_font(11)
    title_font = _load_qa_font(15)

    scaled_houses = [
        (comp, im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST))
        for comp, im in house_renders
    ]

    # Sheet width fits all 3 zoomed houses side-by-side cleanly (`~1300 x 820`)
    pad_outer = 20
    gap_h = 16
    card_widths = [zim.width + 28 for _, zim in scaled_houses]
    top_row_w = sum(card_widths) + gap_h * 2 + pad_outer * 2
    sheet_w = max(1260, top_row_w)
    top_card_h = max(zim.height for _, zim in scaled_houses) + 64
    sheet_h = 52 + top_card_h + 310

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (pad_outer, 14),
        "ARCHETYPE PACK 03: 03_lean_to_farmstead — 2x QA SHOWCASE (2-Layer RPG Maker, pv=0, av=0, #000=0)",
        fill=(245, 222, 160, 255),
        font=title_font,
    )

    # Row 1: All 3 Assembled Houses on Grass + 24x32 Hero (2x Nearest-Neighbor)
    cur_x = pad_outer
    y_top = 46
    for comp, zim in scaled_houses:
        rec = comp.recipe
        cw = zim.width + 28
        draw.rectangle([cur_x, y_top, cur_x + cw, y_top + top_card_h], fill=card_bg, outline=border_col)
        ix = cur_x + (cw - zim.width) // 2
        iy = y_top + 12 + (top_card_h - 58 - zim.height) // 2
        sheet.alpha_composite(zim, (ix, iy))
        draw.text((cur_x + 10, y_top + top_card_h - 42), f"{rec.id} ({rec.width}x{rec.height})", fill=(235, 240, 248, 255), font=font)
        draw.text(
            (cur_x + 10, y_top + top_card_h - 23),
            f"lo={comp.lower_only_cells} up={comp.upper_only_cells} dual={comp.dual_layer_cells} diff={comp.pixel_diff_vs_flat}",
            fill=(166, 186, 210, 255),
            font=sub_font,
        )
        cur_x += cw + gap_h

    # Row 2: 2x Zoomed Modular Sub-Assemblies & Signature Parts (`y_parts`)
    y_parts = y_top + top_card_h + 18
    draw.text(
        (pad_outer, y_parts),
        "MODULAR SUB-ASSEMBLIES & PARTS (2x Nearest-Neighbor — Steep 6w Gable, Open Barrel Lean-To, Woodshed Veranda, Dormer & Bay Window)",
        fill=(215, 226, 240, 255),
        font=font,
    )
    py0 = y_parts + 24

    def paste_card_2x(im: Image.Image, x: int, y: int, label: str) -> int:
        z = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cw = max(z.width + 20, len(label) * 7 + 16)
        ch = z.height + 34
        draw.rectangle([x, y, x + cw, y + ch], fill=card_bg, outline=border_col)
        sheet.alpha_composite(z, (x + (cw - z.width) // 2, y + 8))
        draw.text((x + 8, y + z.height + 13), label, fill=(224, 232, 242, 255), font=sub_font)
        return x + cw + 14

    # (A) Steep 6w Front-Gable + Collar Beam + Attic Oculus + Chimney
    gable_demo = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    gable_demo.alpha_composite(part_map["lf_gable_ridge_6w"], (0, 0))
    gable_demo.alpha_composite(part_map["lf_chimney_stone_2x2"], (16, 0))
    gable_demo.alpha_composite(part_map["lf_gable_tympanum_6w"], (0, 48))
    gable_demo.alpha_composite(part_map["lf_win_attic_oculus_2w"], (32, 48))

    # (B) Open Side Barrel Lean-To (`2x5` = 32x80px)
    leanto_demo = Image.new("RGBA", (32, 80), (0, 0, 0, 0))
    leanto_demo.alpha_composite(part_map["lf_leanto_roof_l_2w"], (0, 0))
    leanto_demo.alpha_composite(part_map["lf_leanto_barrels_l_2w"], (0, 48))

    # (C) 4w Covered Woodshed Veranda (`4x4` = 64x64px over cream plaster wall!)
    veranda_demo = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    veranda_demo.alpha_composite(part_map["lf_wall_frieze_l"], (0, 0))
    veranda_demo.alpha_composite(part_map["lf_wall_frieze_mA"], (16, 0))
    veranda_demo.alpha_composite(part_map["lf_wall_frieze_mB"], (32, 0))
    veranda_demo.alpha_composite(part_map["lf_wall_frieze_r"], (48, 0))
    veranda_demo.alpha_composite(part_map["lf_wall_plaster1f_l"], (0, 16))
    veranda_demo.alpha_composite(part_map["lf_wall_plaster1f_mA"], (16, 16))
    veranda_demo.alpha_composite(part_map["lf_wall_plaster1f_mB"], (32, 16))
    veranda_demo.alpha_composite(part_map["lf_wall_plaster1f_r"], (48, 16))
    veranda_demo.alpha_composite(part_map["lf_woodshed_logs_barrels_4w"], (0, 16))
    veranda_demo.alpha_composite(part_map["lf_veranda_roof_l"], (0, 0))
    veranda_demo.alpha_composite(part_map["lf_veranda_roof_mA"], (16, 0))
    veranda_demo.alpha_composite(part_map["lf_veranda_roof_mB"], (32, 0))
    veranda_demo.alpha_composite(part_map["lf_veranda_roof_r"], (48, 0))
    veranda_demo.alpha_composite(part_map["lf_veranda_post_l"], (0, 16))
    veranda_demo.alpha_composite(part_map["lf_veranda_post_r"], (48, 16))

    # (D) Broad 3w Flowerbox Bay Window + Hooded 2w Window + Pointed Dormer on Wall/Roof backing
    bay_demo = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    for tx in range(3):
        bay_demo.alpha_composite(part_map["lf_wall_frieze_mA" if tx % 2 == 0 else "lf_wall_frieze_mB"], (tx * 16, 0))
        bay_demo.alpha_composite(part_map["lf_wall_plaster1f_mA" if tx % 2 == 0 else "lf_wall_plaster1f_mB"], (tx * 16, 16))
    bay_demo.alpha_composite(part_map["lf_win_bay_flower_3w"], (0, 0))

    hood_demo = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    for tx in range(2):
        hood_demo.alpha_composite(part_map["lf_wall_frieze_mA"], (tx * 16, 0))
        hood_demo.alpha_composite(part_map["lf_wall_plaster1f_mB"], (tx * 16, 16))
    hood_demo.alpha_composite(part_map["lf_win_hood_flower_2w"], (0, 0))

    dormer_demo = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    for tx in range(3):
        dormer_demo.alpha_composite(part_map["lf_roof_shingle_mA" if tx % 2 == 0 else "lf_roof_shingle_mB"], (tx * 16, 0))
    dormer_demo.alpha_composite(part_map["lf_dormer_pointed_2w"], (8, 0))

    # (E) 4w Seamless Plaster + Shingle Roof Strip
    strip_demo = Image.new("RGBA", (64, 96), (0, 0, 0, 0))
    strip_demo.alpha_composite(part_map["lf_roof_shingle_l"], (0, 0))
    strip_demo.alpha_composite(part_map["lf_roof_shingle_r"], (32, 0))
    strip_demo.alpha_composite(part_map["lf_wall_frieze_l"], (0, 48))
    strip_demo.alpha_composite(part_map["lf_wall_frieze_mA"], (16, 48))
    strip_demo.alpha_composite(part_map["lf_wall_frieze_mB"], (32, 48))
    strip_demo.alpha_composite(part_map["lf_wall_frieze_r"], (48, 48))
    strip_demo.alpha_composite(part_map["lf_wall_plaster1f_l"], (0, 64))
    strip_demo.alpha_composite(part_map["lf_wall_plaster1f_mA"], (16, 64))
    strip_demo.alpha_composite(part_map["lf_wall_plaster1f_mB"], (32, 64))
    strip_demo.alpha_composite(part_map["lf_wall_plaster1f_r"], (48, 64))

    px = pad_outer
    px = paste_card_2x(gable_demo, px, py0, "6w Gable + Oculus")
    px = paste_card_2x(leanto_demo, px, py0, "2w Barrel Lean-To")
    px = paste_card_2x(veranda_demo, px, py0, "4w Woodshed Veranda")
    px = paste_card_2x(bay_demo, px, py0, "3w Bay Flowerbox")
    px = paste_card_2x(hood_demo, px, py0, "2w Hooded Win")
    px = paste_card_2x(dormer_demo, px, py0, "Pointed Dormer")
    paste_card_2x(strip_demo, px, py0, "Plaster+Roof Seam")

    sheet.save(out_png)


# =============================================================================
# 10. MAIN EXECUTION & STRICT GATE VERIFICATION
# =============================================================================


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    # 1. Author all custom `lf_*` modular parts
    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_plaster_walls_and_friezes(pal))
    authored.extend(make_village_shingle_roofs(pal))
    authored.extend(make_steep_front_gable_6w(pal))
    authored.extend(make_open_leanto_shed_parts(pal))
    authored.extend(make_veranda_and_woodshed_parts(pal))
    authored.extend(make_dormer_windows_chimney_parts(pal))

    part_defs: list[dict[str, Any]] = []
    part_map: dict[str, Image.Image] = {}
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        full_def = {**pdef, "file": fname}
        im.save(PARTS_OUT / fname)
        part_defs.append(full_def)
        part_map[pid] = im

    # Verify opaque mid-wall/frieze contracts
    for op_pid in (
        "lf_wall_frieze_mA",
        "lf_wall_frieze_mB",
        "lf_wall_plaster1f_mA",
        "lf_wall_plaster1f_mB",
        "lf_wall_junc_frieze_l",
        "lf_wall_junc_plaster1f_l",
        "lf_wall_junc_frieze_r",
        "lf_wall_junc_plaster1f_r",
    ):
        arr_op = np.asarray(part_map[op_pid])
        assert bool((arr_op[:, :, 3] == 255).all()), f"{op_pid} must be 100% opaque"

    # 2. Strict Gate Verification (`pv=0`, `av=0`, `#000000=0px`, `interior_dark0_ratio <= 0.28`, `P1-P10`)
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

    # 3. Register local parts + shared v3 `parts_v2` & `parts` into `LayeredBuildingCompiler`
    tmp_kit = OUT_DIR / "_tmp_arch_kit.json"
    tmp_kit.write_text(
        json.dumps({"id": "03_lean_to_farmstead", "partsDir": "parts", "parts": part_defs}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    compiler = LayeredBuildingCompiler(tmp_kit)
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = SHARED_PARTS_V2 / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)
    tmp_kit.unlink(missing_ok=True)

    # 4. Compile all 3 farmstead houses into 2-layer RPG Maker tiles
    recipes = build_three_farmstead_recipes()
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

        # Verify assembled building closed-door render against locked Beodeul palette!
        tmp_v = OUT_DIR / f"_verify_{rec.id}.png"
        comp.closed_door_image.save(tmp_v)
        rep_b = verify_part_image(tmp_v, pal, max_interior_dark0_ratio=0.28)
        tmp_v.unlink(missing_ok=True)
        pv_errors += rep_b.palette_violations
        max_dark0 = max(max_dark0, rep_b.interior_dark0_ratio)
        if not rep_b.ok:
            raise RuntimeError(f"Assembled house {rec.id} failed palette/dark0 gate: {rep_b.errors}")

        compiled_list.append(comp)

    # 5. Render 3 houses on grass + 24x32 hero, animated GIF, QA showcase, and manifest.json
    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    house_renders: list[tuple[CompiledLayeredBuilding, Image.Image]] = []
    manifest_houses: list[dict[str, Any]] = []

    for comp in compiled_list:
        rec = comp.recipe
        scene_im = render_house_with_hero(comp, grass_tile, hero_im)
        out_png = OUT_DIR / f"{rec.id}.png"
        scene_im.save(out_png)
        house_renders.append((comp, scene_im))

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
                    for d in rec.door_events
                ],
            }
        )

    # Animated 2x nearest-neighbor GIF of `house_02_leanto_shed_house`
    tavern_strip = Image.open(SHARED_PARTS_V2 / "door_tavern_double_strip.png").convert("RGBA")
    build_anim_house_02_gif(compiled_list[1], tavern_strip, grass_tile, hero_im, OUT_DIR / "anim_house_02.gif")

    # 2x QA Showcase Sheet
    build_qa_showcase(house_renders, part_map, OUT_DIR / "qa_showcase.png")

    manifest = {
        "slug": "03_lean_to_farmstead",
        "title": "L자 앞박공 농가 · 개방형 처마 창고",
        "partsCount": len(part_defs),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "maxInteriorDark0Ratio": round(max_dark0, 4),
        "houses": manifest_houses,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[03_lean_to_farmstead] OK: parts={len(part_defs)}, "
        f"unique2LayerTiles={atlas.total_tiles}, pv={pv_errors}, "
        f"overlap={overlap_errors}, maxDark0={max_dark0:.4f}"
    )


if __name__ == "__main__":
    main()
