#!/usr/bin/env python3
r"""Archetype Pack 05: `05_cruciform_crossroof` (십자(+) 교차 지붕 회관/성당 · 중첩 전방 현관 박공).

Authors true 3/4 top-down intersecting cross-ridge (`+`) terracotta barrel-pantile roofs,
rear gable peaks sticking north behind the main ridge, crisp diagonal roof valleys (`/` & `\`),
nested steep double-front chapel gables, warm abbey lime-plaster walls with deep right-side
cast shadows on recessed wings, and mullioned Romanesque/Gothic windows & abbey cavities.

Strictly locked to `harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0,
#000000=0px, interior_dark0_ratio <= 0.28) and compiled via `LayeredBuildingCompiler` into
authentic 2-layer RPG Maker tilemaps (`lower` = intact wall/roof, `upper` = transparent
windows/cavities/cross-valleys) + separate 4-frame animated door overlays.

Owned outputs ONLY:
  - scripts/content/beodeul-bgen-v1/arch_types/cruciform_crossroof.py
  - tiledata/beodeul-city/bgen-v1/arch_types/05_cruciform_crossroof/**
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
from building_gen.gates import verify_part_role_rules  # noqa: E402
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image  # noqa: E402

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
KIT_PATH = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "kit.json"
OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "05_cruciform_crossroof"
PARTS_DIR = OUT_DIR / "parts"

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

TR: tuple[int, int, int, int] = (0, 0, 0, 0)


def _load_color_lookup(
    pal_path: Path,
) -> tuple[set[tuple[int, int, int]], dict[str, list[tuple[int, int, int, int]]]]:
    doc = json.loads(pal_path.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for rname, hexes in doc["ramps"].items():
        lst: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            allowed.add(rgb)
            lst.append((*rgb, 255))
        ramps[rname] = lst
    return allowed, ramps


ALLOWED_RGB, RAMPS = _load_color_lookup(PALETTE_PATH)


def C(hx: str) -> tuple[int, int, int, int]:
    s = hx.lstrip("#")
    rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    assert rgb in ALLOWED_RGB, f"Color {hx} not in locked beodeul-city.json palette"
    return (*rgb, 255)


BL = RAMPS["blue"]
GD = RAMPS["gold"]
GR = RAMPS["green"]
GY = RAMPS["grey"]
PL = RAMPS["plaster"]
RD = RAMPS["red"]
TL = RAMPS["teal"]
TC = RAMPS["terracotta"]

# Named Material Tokens (ZERO #000000, ZERO ramp[0] dark0 inside walls/roofs!)
CAV_DEEP = C("#1e150a")   # L=22.1 (terracotta[1], NOT dark0, rich warm doorway void)
CAV_MID = C("#22150c")    # L=23.6 (terracotta[2], crisp 1px drop shadow / jamb recess)
CAV_RIM = C("#312210")    # warm umber inner threshold shadow

# Terracotta Roof Ramp
RF_GOLD = C("#f0df97")    # sunlit ridge glint
RF_CROWN = C("#c69250")   # sunlit barrel-tile crown
RF_BRIGHT = C("#c97a33")  # warm fired orange-terracotta
RF_LIGHT = C("#c87937")   # upper terracotta highlight
RF_WARM = C("#ba7033")    # mid sunlit terracotta
RF_OCHRE = C("#ad793e")   # weathered ochre-clay tile
RF_AMBER = C("#ae6930")   # rich amber-clay
RF_CLAY = C("#9b5d2b")    # classic baked clay
RF_RUSSET = C("#9a5d39")  # warm russet terracotta
RF_RED_HI = C("#923b3a")  # sunlit red-clay bevel
RF_RED_MID = C("#863736") # mid shaded terracotta-red
RF_RED_LO = C("#793130")  # lower shaded barrel trough
RF_BROWN = C("#744c2a")   # mortar/bargeboard brown
RF_UMBER = C("#653f23")   # shaded verge umber
RF_SOFFIT = C("#573921")  # eave soffit / ridge contour
RF_VAL_MID = C("#5f2b45") # shaded east-slope trough
RF_VAL_DK = C("#502120")  # deep valley channel (not dark0!)
RF_EDGE_DK = C("#452a17") # darkest outer roof sel-out

# Abbey Cream Lime-Plaster & Dressed Stone Quoins + Cast Shadow Ramp
WL_HI = C("#f4ddcc")      # sunlit plaster highlight
WL_BRIGHT = C("#f0d9c9")  # upper sunlit cream plaster
WL_CREAM = C("#ecd6c6")   # main warm cream plaster A
WL_WARM = C("#ebd5c5")    # main warm cream plaster B
WL_SOFT = C("#e5d4c3")    # subtle trowel tone
WL_TAUPE_HI = C("#c8b5a8")# subtle stone/quoins light
WL_TAUPE = C("#bcaaa0")   # dressed quoin mid / belt
WL_MORTAR = C("#ad9d94")  # gentle mortar / penumbra
WL_QUOIN_SH = C("#9a8c81")# quoin shadow bevel
WL_CAST_MID = C("#867972")# deep architectural cast shadow body
WL_CAST_DK = C("#776b6d") # deep cast shadow core near re-entrant corner
WL_CAST_PL = C("#595b58") # cast shadow over stone belt

# Grounded Masonry Plinth Ramp (matching Reference Image 5's dark textured stone base)
PL_TOP = C("#9a8c81")
PL_FACE = C("#777579")
PL_DARK = C("#565755")
PL_BASE = C("#3c3e3c")
PL_CAST = C("#262729")

# Mullioned Abbey Window Ramp
WN_FRAME_HI = C("#e5d4c3")
WN_FRAME_MID = C("#bcaaa0")
WN_FRAME_LO = C("#867972")
WN_SASH_HI = C("#885a26")
WN_SASH_MID = C("#573921")
WN_SASH_DK = C("#312210")
GL_DARK = C("#201e45")    # deep slate-navy glass (avoids blue[0] dark0!)
GL_MID = C("#212d42")
GL_SLATE = C("#374243")
GL_REFL = C("#5b6667")
GL_SPARK = C("#929491")
LIT_CORE = C("#fbc10d")
LIT_GLOW = C("#f0df97")
LIT_WARM = C("#c69250")
LIT_EDGE = C("#9b5d2b")


def _h2(x: int, y: int, seed: int = 37) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


def new_arr(tw: int, th: int) -> np.ndarray:
    return np.zeros((th * TILE_SIZE, tw * TILE_SIZE, 4), dtype=np.uint8)


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(a.shape[1], x1), min(a.shape[0], y1)
    if xb > xa and yb > ya:
        a[ya:yb, xa:xb] = col


def add_wall_shadow(a: np.ndarray, col: tuple[int, int, int, int] = CAV_MID) -> None:
    """Crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
    h, w, _ = a.shape
    orig = a[:, :, 3] == 255
    for y in range(h):
        for x in range(w):
            if orig[y, x]:
                continue
            if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                a[y, x] = col


# =============================================================================
# 1. ROOF SURFACE SHADERS (E-W VERTICAL BARREL PANTILES vs N-S DIAGONAL COURSES)
# =============================================================================

def ew_barrel_pantile_px(
    x: int,
    y: int,
    *,
    span_h: int = 40,
    kiln_varied: bool = False,
) -> tuple[int, int, int, int]:
    """East-West roof south slope: crisp vertical Roman/barrel pantile ribs (`4px` period = mod 16 seamless!).

    Matches Reference Image 5's rhythmic vertical terracotta ribs running perpendicular to the
    horizontal E-W ridge, with curved horizontal tile lip overlaps every 6px.
    """
    xm = x % 16
    tx = xm % 4
    col_idx = xm // 4
    course = y // 6
    cy = y % 6
    v_frac = y / max(1.0, float(span_h))

    local_var = kiln_varied and (1 <= col_idx <= 2)
    hv = _h2(col_idx + (19 if local_var else 0), course, 71)

    if v_frac < 0.30:
        crown = RF_CROWN if (hv % 3 != 0) else RF_BRIGHT
        body = RF_BRIGHT if (hv % 2 == 0) else RF_WARM
        bevel = RF_RED_HI
    elif v_frac < 0.72:
        crown = RF_LIGHT if (hv % 3 != 0) else RF_CROWN
        body = RF_WARM if (hv % 2 == 0) else RF_CLAY
        bevel = RF_RED_MID
    else:
        crown = RF_WARM if (hv % 2 == 0) else RF_OCHRE
        body = RF_CLAY if (hv % 2 == 0) else RF_RUSSET
        bevel = RF_RED_LO

    if local_var and (course in (1, 4)):
        crown = RF_OCHRE if (hv % 2 == 0) else RF_CROWN
        body = RF_AMBER

    # Horizontal overlapping pantile lip every 6px (`cy == 5`)
    if cy == 5:
        if tx == 0:
            return RF_VAL_DK
        if tx in (1, 2):
            return RF_RED_LO if v_frac > 0.35 else RF_RED_MID
        return RF_VAL_MID
    if cy == 0 and tx in (1, 2):
        # Sunlit top lip below overlap
        return RF_CROWN if tx == 1 else crown

    # Convex 4px vertical barrel rib profile:
    # tx=0: concave pan trough | tx=1: sunlit left crown | tx=2: warm barrel center | tx=3: shaded right roll
    if tx == 0:
        return RF_RED_LO if (cy in (1, 2) and v_frac < 0.6) else RF_VAL_MID
    if tx == 1:
        return crown
    if tx == 2:
        return body
    return bevel


def paint_ew_ridge_and_eaves(a: np.ndarray, x0: int, x1: int) -> None:
    """Paint horizontal E-W ridge roll (`y=0..3`) and stone-cornice eaves (`y=44..47`) on a `3h (48px)` roof."""
    for x in range(x0, x1):
        joint = (x % 4) == 0
        px(a, x, 0, RF_UMBER if joint else RF_SOFFIT)
        px(a, x, 1, RF_WARM if joint else (RF_GOLD if (x % 8 == 2) else RF_CROWN))
        px(a, x, 2, RF_CLAY if joint else RF_BRIGHT)
        px(a, x, 3, RF_VAL_DK if joint else RF_RED_LO)

        # Bottom eaves (`y=44..47`): barrel drip + dark soffit + cream limestone cornice + shadow
        rib = (x % 4) in (1, 2)
        px(a, x, 44, RF_WARM if rib else RF_VAL_DK)
        px(a, x, 45, RF_SOFFIT if rib else RF_EDGE_DK)
        px(a, x, 46, WL_SOFT if (x % 4 != 0) else WL_TAUPE)
        px(a, x, 47, WL_CAST_MID if (x % 4 != 0) else WL_CAST_PL)


def ns_cross_slope_px(
    lx: int,
    gy: int,
    *,
    width_px: int = 64,
) -> tuple[int, int, int, int]:
    """8px-Y-periodic `╱ | ╲` North-South cross-gable terracotta pantile shader (`0px` horizontal seam!).

    Works for both `4w (64px)` cross-naves and `8w (128px)` steep chapel roofs:
    - Central 4px sculpted N-S cylindrical terracotta ridge roll (`mid-2 .. mid+1`)
    - Sunlit West `╱` diagonal-stepped pantile courses (`lx < mid-2`, top-left lit!)
    - Shaded East `╲` diagonal-stepped pantile courses (`lx >= mid+2`, rich clay-burgundy shade!)
    """
    mid = width_px // 2  # 32 for 4w, 64 for 8w
    r_joint = (gy % 4) == 0

    # Central 4px N-S cylindrical ridge roll (`mid-2 .. mid+1`)
    if lx == mid - 2:
        return RF_WARM if r_joint else RF_CROWN
    if lx == mid - 1:
        return RF_AMBER if r_joint else (RF_GOLD if (gy % 8 == 2) else RF_LIGHT)
    if lx == mid:
        return RF_RED_MID if r_joint else RF_CLAY
    if lx == mid + 1:
        return RF_VAL_DK if r_joint else RF_VAL_MID

    dx = abs(lx - (mid - 0.5))
    shift = int(round(dx * 0.75))
    d = gy - shift
    course = (d // 4) % 2   # strict 8px Y-period -> divides 16px, 32px, and 48px!
    c_mod = d % 4
    sx = (lx + course * 2) % 4

    if lx < mid - 2:
        # Sunlit West `╱` slope (bright warm golden-terracotta, mean L ~ 124)
        if c_mod == 0:
            return RF_RED_LO if sx == 0 else RF_RED_MID
        if c_mod == 3:
            if sx == 1:
                return RF_GOLD if (course == 0 and (lx % 12 == 5)) else RF_CROWN
            return RF_CROWN if sx == 2 else RF_BRIGHT
        if sx == 0:
            return RF_RED_HI if c_mod == 2 else RF_CLAY
        if c_mod == 1:
            return RF_LIGHT if sx == 1 else RF_WARM
        return RF_CROWN if sx == 1 else (RF_BRIGHT if sx == 2 else RF_WARM)
    else:
        # Shaded East `╲` slope (deep russet & baked terracotta shadow, mean L ~ 74)
        if c_mod == 0:
            return RF_VAL_DK if sx == 0 else RF_VAL_MID
        if c_mod == 3:
            return RF_CLAY if (sx in (1, 2) and course == 0) else (RF_RED_HI if sx == 1 else RF_RED_MID)
        if sx == 0:
            return RF_VAL_MID
        if c_mod == 1:
            return RF_RED_LO if course == 1 else RF_RED_MID
        return RF_RUSSET if sx == 1 else (RF_RED_MID if sx == 2 else RF_RED_LO)


# =============================================================================
# 2. ABBEY CREAM LIME-PLASTER & QUOIN & DEEP CAST-SHADOW WALL SHADERS
# =============================================================================

def abbey_plaster_px(
    lx: int,
    ly: int,
    *,
    seed: int = 11,
    shaded: bool = False,
) -> tuple[int, int, int, int]:
    """Warm sunlit Abbey cream lime-plaster (`uploaded_media_4` / `uploaded_media_5` masonry wall).

    Features very subtle 8px dressed plaster/limestone courses & sparse diagonal trowel ticks
    so windows, quoins, and right-side architectural cast shadows pop cleanly.
    """
    xm = lx % 16
    ym = ly % 16
    hv = _h2(xm, ym, seed)

    if shaded:
        # Deep architectural cast shadow from forward-projecting nave/vestibule!
        if ym == 7 or ym == 15:
            return WL_CAST_PL if (xm % 4 == 0) else WL_CAST_DK
        if hv % 9 == 0:
            return WL_CAST_DK
        if hv % 5 == 0:
            return WL_QUOIN_SH
        return WL_CAST_MID

    # Subtle warm lime-plaster texture
    if (ym == 7 and xm in (2, 3, 11)) or (ym == 15 and xm in (6, 7, 14)):
        return WL_SOFT
    if hv % 17 == 0:
        return WL_HI
    if hv % 11 == 0:
        return WL_SOFT
    if hv % 7 == 0:
        return WL_BRIGHT
    return WL_CREAM if ((xm + ym) % 2 == 0) else WL_WARM


def paint_quoins_left(a: np.ndarray, y0: int, y1: int, *, shaded: bool = False) -> None:
    """Paint dressed long-and-short warm limestone corner quoins on left outer edge (`x=0..4`)."""
    for y in range(y0, y1):
        ci = y // 4
        ry = y % 4
        qw = 5 if (ci % 2 == 0) else 3
        for x in range(qw):
            if x == 0:
                col = WL_CAST_DK if shaded else WL_QUOIN_SH
            elif ry == 3:
                col = WL_CAST_DK if shaded else WL_MORTAR
            elif x == qw - 1:
                col = WL_CAST_MID if shaded else WL_TAUPE
            elif ry == 0 or x == 1:
                col = WL_TAUPE_HI if shaded else WL_HI
            else:
                col = WL_QUOIN_SH if shaded else WL_TAUPE_HI
            px(a, x, y, col)


def paint_quoins_right(a: np.ndarray, y0: int, y1: int) -> None:
    """Paint dressed long-and-short warm limestone corner quoins on right outer edge (`x=w-5..w-1`)."""
    w = a.shape[1]
    for y in range(y0, y1):
        ci = y // 4
        ry = y % 4
        qw = 5 if (ci % 2 == 0) else 3
        x_start = w - qw
        for x in range(x_start, w):
            if x == w - 1:
                col = WL_CAST_PL  # crisp shaded East building contour
            elif ry == 3:
                col = WL_QUOIN_SH
            elif x == x_start:
                col = WL_MORTAR
            elif ry == 0:
                col = WL_SOFT
            else:
                col = WL_TAUPE if x < w - 2 else WL_MORTAR
            px(a, x, y, col)


def paint_grounded_plinth(
    a: np.ndarray,
    *,
    cast_px: int = 0,
    left_edge: bool = False,
    right_edge: bool = False,
) -> None:
    """Paint Reference Image 5's grounded 4px dark dressed-masonry plinth along `y = h-4 .. h-1`."""
    h, w, _ = a.shape
    y0 = h - 4
    for x in range(w):
        in_cast = x < cast_px
        joint = ((x + 3) % 6 == 0) and not (left_edge and x == 0) and not (right_edge and x == w - 1)
        if right_edge and x == w - 1:
            px(a, x, y0, PL_DARK)
            px(a, x, y0 + 1, PL_BASE)
            px(a, x, y0 + 2, PL_CAST)
            px(a, x, y0 + 3, PL_CAST)
        elif in_cast:
            px(a, x, y0, PL_DARK if not joint else PL_BASE)
            px(a, x, y0 + 1, PL_BASE)
            px(a, x, y0 + 2, PL_CAST)
            px(a, x, y0 + 3, PL_CAST)
        else:
            px(a, x, y0, PL_DARK if joint else WL_QUOIN_SH)
            px(a, x, y0 + 1, PL_BASE if joint else PL_FACE)
            px(a, x, y0 + 2, PL_CAST if joint else PL_DARK)
            px(a, x, y0 + 3, PL_CAST if (x % 3 == 0) else PL_BASE)


def build_wall_tile(
    *,
    th: int = 2,
    left_quoin: bool = False,
    right_quoin: bool = False,
    top_eave_shadow: bool = False,
    top_belt: bool = False,
    plinth: bool = False,
    cast_shadow_px: int = 0,
    diag_top_cast: bool = False,
    seed: int = 11,
) -> np.ndarray:
    """Build a 1w x `th` (16x32 or 16x16) modular abbey plaster wall tile."""
    a = new_arr(1, th)
    h = th * TILE_SIZE
    y_end = h - 4 if plinth else h

    for y in range(y_end):
        eff_cast = min(cast_shadow_px, y + 1) if (diag_top_cast and cast_shadow_px > 0) else cast_shadow_px
        for x in range(16):
            if eff_cast > 0 and x < eff_cast:
                col = abbey_plaster_px(x, y, seed=seed, shaded=True)
                if x == 0:
                    col = WL_CAST_DK
            elif eff_cast > 0 and x == eff_cast:
                # 1px soft penumbra transition so shadow edge looks crisp yet architectural
                col = WL_MORTAR if (y % 2 == 0) else WL_TAUPE
            else:
                col = abbey_plaster_px(x, y, seed=seed, shaded=False)
            px(a, x, y, col)

    if left_quoin:
        paint_quoins_left(a, 0, y_end, shaded=(cast_shadow_px >= 5))
    if right_quoin:
        paint_quoins_right(a, 0, y_end)

    if top_eave_shadow:
        for x in range(16):
            in_c = x < cast_shadow_px
            px(a, x, 0, WL_CAST_PL if in_c else WL_CAST_MID)
            px(a, x, 1, WL_CAST_DK if in_c else WL_QUOIN_SH)
            if not (left_quoin and x == 0) and not (right_quoin and x == 15):
                if not in_c:
                    px(a, x, 2, WL_TAUPE_HI)
    elif top_belt:
        # Subtle 2px molded limestone stringcourse along y=0..1 (clears windows at y>=3!)
        for x in range(16):
            if right_quoin and x == 15:
                px(a, x, 0, WL_CAST_PL)
                px(a, x, 1, WL_CAST_PL)
            elif x < cast_shadow_px:
                px(a, x, 0, WL_CAST_MID)
                px(a, x, 1, WL_CAST_DK)
            else:
                px(a, x, 0, WL_HI if (x % 8 != 0) else WL_TAUPE)
                px(a, x, 1, WL_TAUPE if (x % 4 != 0) else WL_MORTAR)

    if plinth:
        paint_grounded_plinth(a, cast_px=cast_shadow_px, left_edge=left_quoin, right_edge=right_quoin)
    return a


# =============================================================================
# 3. CRUCIFORM (`+`) CROSS-RIDGE, DIAGONAL VALLEYS & NESTED CHAPEL GABLE PARTS
# =============================================================================

def build_ew_roof_part(kind: str) -> np.ndarray:
    """Build `1w x 3h` (`16x48px`) East-West barrel-pantile gable-end roof (`l`, `mA`, `mB`, `r`)."""
    a = new_arr(1, 3)
    kiln = kind == "mB"
    for y in range(4, 44):
        for x in range(16):
            px(a, x, y, ew_barrel_pantile_px(x, y - 4, span_h=40, kiln_varied=kiln))
    paint_ew_ridge_and_eaves(a, 0, 16)

    if kind == "l":
        # Straight vertical West gable-end terracotta verge cap (`x=0..2`)
        for y in range(0, 48):
            joint = (y % 6) == 0
            if y < 44:
                px(a, 0, y, RF_SOFFIT if joint else RF_UMBER)
                px(a, 1, y, RF_WARM if joint else RF_CROWN)
                px(a, 2, y, RF_RED_LO if joint else RF_BRIGHT)
            elif y in (44, 45):
                px(a, 0, y, RF_EDGE_DK)
                px(a, 1, y, RF_UMBER)
                px(a, 2, y, RF_SOFFIT)
            else:
                px(a, 0, y, WL_QUOIN_SH)
                px(a, 1, y, WL_TAUPE_HI)
    elif kind == "r":
        # Straight vertical East gable-end shaded terracotta verge cap (`x=13..15`)
        for y in range(0, 48):
            joint = (y % 6) == 0
            if y < 44:
                px(a, 13, y, RF_RED_HI if not joint else RF_RED_LO)
                px(a, 14, y, RF_VAL_MID if joint else RF_RED_LO)
                px(a, 15, y, RF_EDGE_DK)
            elif y in (44, 45):
                px(a, 13, y, RF_SOFFIT)
                px(a, 14, y, RF_EDGE_DK)
                px(a, 15, y, RF_EDGE_DK)
            else:
                px(a, 14, y, WL_CAST_MID)
                px(a, 15, y, WL_CAST_PL)
    return a


def build_cross_rear_peak_4x2() -> np.ndarray:
    """`cc_cross_rear_peak_4x2` (`64x32px`, `role=gable_valley`):
    Rear North-South gable peak sticking out NORTH behind the East-West main roof ridge!
    Exact 45-degree raking sky verges (`╱ | ╲`) landing at `(0, 31)` and `(63, 31)`.
    """
    a = new_arr(4, 2)  # 64x32, global_y = 0..31
    for ly in range(1, 32):
        gy = ly
        lx_l = max(0, 30 - (ly - 1))
        lx_r = min(63, 33 + (ly - 1))
        for lx in range(lx_l, lx_r + 1):
            if ly == 1 and 30 <= lx <= 33:
                # Crisp terracotta apex finial cap
                px(a, lx, ly, RF_SOFFIT if lx in (30, 33) else RF_CROWN)
                continue

            # Left raking sky verge (`3px` sculpted sunlit terracotta bargeboard)
            if lx == lx_l:
                px(a, lx, ly, RF_UMBER)
            elif lx == lx_l + 1 and lx < 30:
                px(a, lx, ly, RF_CROWN if (ly % 4 != 0) else RF_WARM)
            elif lx == lx_l + 2 and lx < 30:
                px(a, lx, ly, RF_RED_HI)
            # Right raking sky verge (`3px` sculpted shaded terracotta bargeboard)
            elif lx == lx_r:
                px(a, lx, ly, RF_EDGE_DK)
            elif lx == lx_r - 1 and lx > 33:
                px(a, lx, ly, RF_RED_LO if (ly % 4 != 0) else RF_VAL_MID)
            elif lx == lx_r - 2 and lx > 33:
                px(a, lx, ly, RF_VAL_MID)
            else:
                col = ns_cross_slope_px(lx, gy, width_px=64)
                # At `ly == 31` outside the central N-S ridge (`lx < 29` or `lx > 34`),
                # subtle 1px valley shadow where rear cross-slopes tuck behind the horizontal E-W ridge!
                if ly == 31 and (lx < 29 or lx > 34):
                    col = RF_RED_LO if lx < 29 else RF_VAL_DK
                px(a, lx, ly, col)
    return a


def build_cross_valley_4x3() -> np.ndarray:
    r"""`cc_cross_valley_4x3` (`64x48px`, `role=crown`):
    True `+` Cross-Ridge Intersection & Diagonal Roof Valleys (`/` & `\`) overlay!

    Stamped at `y=2..4` directly over `cc_roof_ew_*` (`lower` layer):
    - Transparent outside the valley chevron so the intact E-W barrel-tile roof + E-W ridge
      show cleanly on `lower`, while cross-valleys live on `upper`!
    - At `(28..35, 0..3)`: sculpted `+` mitered terracotta ridge boss joining N-S and E-W ridges.
    - From `ly=3` down to `ly=47`: crisp `/` (`29 -> 0`) and `\` (`34 -> 63`) diagonal valleys.
    """
    a = new_arr(4, 3)  # 64x48, global_y = 32..79

    # 1) Sculpted `+` Cross-Ridge Boss (`lx = 28..35, ly = 0..3`)
    # Connects `cc_cross_rear_peak_4x2` (`lx=30..33, ly=31`) with E-W ridge (`ly=0..3`) & south N-S ridge!
    for ly in range(0, 4):
        gy = 32 + ly
        for lx in range(28, 36):
            if ly == 0:
                if 30 <= lx <= 33:
                    # Continuous N-S ridge passing straight north-to-south!
                    px(a, lx, ly, ns_cross_slope_px(lx, gy, width_px=64))
                elif lx == 29:
                    px(a, lx, ly, RF_UMBER)
                elif lx == 34:
                    px(a, lx, ly, RF_SOFFIT)
            elif ly == 1:
                # Horizontal E-W sunlit crown meets vertical N-S crown in a raised `+` highlight
                if lx in (30, 31):
                    px(a, lx, ly, RF_GOLD)
                elif lx in (28, 29, 32):
                    px(a, lx, ly, RF_CROWN)
                else:
                    px(a, lx, ly, RF_WARM)
            elif ly == 2:
                if lx in (30, 31):
                    px(a, lx, ly, RF_CROWN if lx == 30 else RF_LIGHT)
                elif lx == 32:
                    px(a, lx, ly, RF_CLAY)
                elif lx == 29:
                    px(a, lx, ly, RF_BRIGHT)
                elif lx == 33:
                    px(a, lx, ly, RF_RED_MID)
                else:
                    px(a, lx, ly, RF_CLAY if lx == 28 else RF_RED_LO)
            else:  # ly == 3
                if 30 <= lx <= 33:
                    px(a, lx, ly, ns_cross_slope_px(lx, gy, width_px=64))
                elif lx == 29:
                    px(a, lx, ly, RF_RED_HI)
                elif lx == 34:
                    px(a, lx, ly, RF_VAL_DK)

    # 2) Diagonal `^` Roof Valleys (`ly = 3..47`: `lx_l` goes `29 -> 0`, `lx_r` goes `34 -> 63`)
    for ly in range(3, 48):
        gy = 32 + ly
        t = (ly - 3) / 44.0
        lx_l = int(round(29.0 * (1.0 - t)))
        lx_r = 63 - lx_l

        for lx in range(lx_l, lx_r + 1):
            if 30 <= lx <= 33:
                px(a, lx, ly, ns_cross_slope_px(lx, gy, width_px=64))
            elif lx == lx_l:
                # Crisp outer West valley flashing lip against E-W barrel tiles
                px(a, lx, ly, RF_VAL_DK if (ly % 2 == 0) else RF_SOFFIT)
            elif lx == lx_l + 1 and lx < 30:
                # Sunlit West valley mortar/tile bevel
                px(a, lx, ly, RF_AMBER if (ly % 3 != 0) else RF_RED_MID)
            elif lx == lx_r:
                # Crisp outer East valley shadow edge
                px(a, lx, ly, RF_EDGE_DK if ly >= 44 else RF_VAL_DK)
            elif lx == lx_r - 1 and lx > 33:
                # Deep shaded East valley channel
                px(a, lx, ly, RF_VAL_DK)
            else:
                px(a, lx, ly, ns_cross_slope_px(lx, gy, width_px=64))

    return a


def build_nave_front_gable_4x2() -> np.ndarray:
    """`cc_nave_front_gable_4x2` (`64x32px`, `role=gable_front`):
    Forward-projecting 4w N-S cross-nave roof eaves & clean cream plaster front gable (`^`).
    Continues `ns_cross_slope_px` (`gy = 80..111`) with 0px seam from `cc_cross_valley_4x3`,
    and transitions seamlessly into `cc_wall_nave_*` below (`y=31`) with zero horizontal beam!
    """
    a = new_arr(4, 2)  # 64x32, global_y = 80..111
    for lx in range(64):
        dx = abs(lx - 31.5)
        y_verge = int(round(2.0 + (dx - 0.5) * (24.0 / 31.0)))  # 2 at center -> 26 at outer edges

        for ly in range(32):
            gy = 80 + ly
            if ly < y_verge:
                # Forward-sloping N-S terracotta cross-roof above the front gable bargeboard
                if lx == 0:
                    col = RF_UMBER
                elif lx == 1:
                    col = RF_CROWN if (gy % 4 != 0) else RF_RED_HI
                elif lx == 62:
                    col = RF_RED_LO if (gy % 4 != 0) else RF_VAL_MID
                elif lx == 63:
                    col = RF_EDGE_DK
                else:
                    col = ns_cross_slope_px(lx, gy, width_px=64)
                px(a, lx, ly, col)
            elif ly == y_verge:
                # Top tile-step edge of raking gable bargeboard
                px(a, lx, ly, RF_SOFFIT if lx < 32 else RF_EDGE_DK)
            elif ly == y_verge + 1:
                # Sculpted sunlit/shaded terracotta raking verge cap (+ golden apex stone)
                if 30 <= lx <= 33:
                    px(a, lx, ly, RF_GOLD if lx in (31, 32) else RF_CROWN)
                elif lx < 30:
                    px(a, lx, ly, RF_CROWN if (lx % 4 != 0) else RF_WARM)
                else:
                    px(a, lx, ly, RF_CLAY if (lx % 4 != 0) else RF_RED_MID)
            elif ly == y_verge + 2:
                # Dressed cream-limestone raking cornice molding
                px(a, lx, ly, WL_HI if lx < 32 else WL_TAUPE)
            elif ly == y_verge + 3:
                # Crisp raking under-verge shadow cast onto plaster tympanum
                px(a, lx, ly, WL_CAST_MID if lx < 32 else WL_CAST_DK)
            else:
                # Pure continuous Abbey cream plaster tympanum wall
                px(a, lx, ly, abbey_plaster_px(lx, ly, seed=11, shaded=False))

    # Corner stone kneelers & quoins at bottom-left (`lx=0..4, ly=29..31`) & bottom-right (`lx=59..63, ly=29..31`)
    paint_quoins_left(a, 30, 32, shaded=False)
    paint_quoins_right(a, 30, 32)

    # Subtle carved limestone Gothic trefoil/cross boss high in the gable peak (`lx=29..34, ly=9..16`)
    rect(a, 31, 9, 33, 16, WL_MORTAR)
    rect(a, 29, 11, 35, 13, WL_MORTAR)
    rect(a, 31, 9, 32, 15, WL_HI)
    rect(a, 29, 11, 34, 12, WL_HI)
    px(a, 32, 12, WL_QUOIN_SH)
    return a


def build_chapel_peak_8x3() -> np.ndarray:
    """`cc_chapel_peak_8x3` (`128x48px`, `role=gable_valley`):
    Steep `8w` North-South chapel main roof top apex (`Image 6 #1`!).
    """
    a = new_arr(8, 3)  # 128x48, global_y = 0..47
    for ly in range(2, 48):
        gy = ly
        t = (ly - 2) / 45.0
        lx_l = max(0, int(round(62.0 * (1.0 - t))))
        lx_r = 127 - lx_l
        for lx in range(lx_l, lx_r + 1):
            if ly == 2 and 62 <= lx <= 65:
                px(a, lx, ly, RF_GOLD if lx in (63, 64) else RF_SOFFIT)
                continue
            if lx == lx_l and ly < 47:
                px(a, lx, ly, RF_UMBER)
            elif lx == lx_l + 1 and ly < 47 and lx < 62:
                px(a, lx, ly, RF_CROWN if (ly % 4 != 0) else RF_WARM)
            elif lx == lx_l + 2 and ly < 47 and lx < 62:
                px(a, lx, ly, RF_RED_HI)
            elif lx == lx_r and ly < 47:
                px(a, lx, ly, RF_EDGE_DK)
            elif lx == lx_r - 1 and ly < 47 and lx > 65:
                px(a, lx, ly, RF_RED_LO if (ly % 4 != 0) else RF_VAL_MID)
            elif lx == lx_r - 2 and ly < 47 and lx > 65:
                px(a, lx, ly, RF_VAL_MID)
            else:
                if lx == 0:
                    col = RF_UMBER
                elif lx == 1:
                    col = RF_CROWN
                elif lx == 126:
                    col = RF_RED_LO
                elif lx == 127:
                    col = RF_EDGE_DK
                else:
                    col = ns_cross_slope_px(lx, gy, width_px=128)
                px(a, lx, ly, col)
    return a


def build_chapel_slope_8x1() -> np.ndarray:
    """`cc_chapel_slope_8x1` (`128x16px`, `role=gable_slope`):
    Repeatable `8w` North-South chapel roof slope section (`gy = 48..63`, 8px Y-periodic -> 0px seam!).
    """
    a = new_arr(8, 1)  # 128x16
    for ly in range(16):
        gy = 48 + ly
        for lx in range(128):
            if lx == 0:
                col = RF_UMBER
            elif lx == 1:
                col = RF_CROWN if (gy % 4 != 0) else RF_RED_HI
            elif lx == 126:
                col = RF_RED_LO if (gy % 4 != 0) else RF_VAL_MID
            elif lx == 127:
                col = RF_EDGE_DK
            else:
                col = ns_cross_slope_px(lx, gy, width_px=128)
            px(a, lx, ly, col)
    return a


def build_chapel_front_gable_8x3() -> np.ndarray:
    """`cc_chapel_front_gable_8x3` (`128x48px`, `role=gable_front`):
    Grand `8w` steep front-facing chapel gable (`Image 6 #1` main gable!).
    """
    a = new_arr(8, 3)  # 128x48, global_y = 64..111
    for lx in range(128):
        dx = abs(lx - 63.5)
        y_verge = int(round(2.0 + (dx - 0.5) * (40.0 / 63.0)))  # 2 at center -> 42 at outer edges

        for ly in range(48):
            gy = 64 + ly
            if ly < y_verge:
                if lx == 0:
                    col = RF_UMBER
                elif lx == 1:
                    col = RF_CROWN if (gy % 4 != 0) else RF_RED_HI
                elif lx == 126:
                    col = RF_RED_LO if (gy % 4 != 0) else RF_VAL_MID
                elif lx == 127:
                    col = RF_EDGE_DK
                else:
                    col = ns_cross_slope_px(lx, gy, width_px=128)
                px(a, lx, ly, col)
            elif ly == y_verge:
                px(a, lx, ly, RF_SOFFIT if lx < 64 else RF_EDGE_DK)
            elif ly == y_verge + 1:
                if 62 <= lx <= 65:
                    px(a, lx, ly, RF_GOLD if lx in (63, 64) else RF_CROWN)
                elif lx < 62:
                    px(a, lx, ly, RF_CROWN if (lx % 4 != 0) else RF_WARM)
                else:
                    px(a, lx, ly, RF_CLAY if (lx % 4 != 0) else RF_RED_MID)
            elif ly == y_verge + 2:
                px(a, lx, ly, WL_HI if lx < 64 else WL_TAUPE)
            elif ly == y_verge + 3:
                px(a, lx, ly, WL_CAST_MID if lx < 64 else WL_CAST_DK)
            else:
                px(a, lx, ly, abbey_plaster_px(lx, ly, seed=11, shaded=False))

    paint_quoins_left(a, 46, 48, shaded=False)
    paint_quoins_right(a, 46, 48)
    return a


def build_vestibule_gable_4x2() -> np.ndarray:
    """`cc_vestibule_gable_4x2` (`64x32px`, `role=crown`):
    Nested smaller projecting front entry porch/vestibule gable (`Image 6 #1`!).

    Because this `4w` vestibule projects forward out of the flat vertical `8w` chapel wall:
    - Top corners above the rear `^` wall-flashing line are **TRANSPARENT**, so on `upper`
      layer it composites cleanly over the intact `8w` chapel cream wall on `lower`!
    - Between `y_back(lx)` (`^` wall flashing) and `y_front(lx)` (`^` front bargeboard) is a
      rich 14px-deep 3/4 top-down terracotta gable roof (`╱ | ╲`).
    - Below `y_front(lx)` is the vestibule's cream front gable tympanum + corner quoins!
    """
    a = new_arr(4, 2)  # 64x32
    for lx in range(64):
        dx = abs(lx - 31.5)
        y_back = int(round(1.0 + (dx - 0.5) * (14.0 / 31.0)))   # 1 at apex -> 15 at outer eaves
        y_front = int(round(13.0 + (dx - 0.5) * (14.0 / 31.0))) # 13 at apex -> 27 at outer eaves

        for ly in range(32):
            if ly < y_back:
                continue  # transparent -> main chapel wall shows behind!
            elif ly == y_back:
                # Lead/stone wall-flashing seam where porch roof meets vertical chapel wall
                px(a, lx, ly, RF_SOFFIT if lx < 32 else RF_EDGE_DK)
            elif ly < y_front:
                gy = 64 + ly
                if lx == 0:
                    col = RF_UMBER
                elif lx == 1:
                    col = RF_CROWN
                elif lx == 62:
                    col = RF_RED_LO
                elif lx == 63:
                    col = RF_EDGE_DK
                else:
                    col = ns_cross_slope_px(lx, gy, width_px=64)
                px(a, lx, ly, col)
            elif ly == y_front:
                px(a, lx, ly, RF_SOFFIT if lx < 32 else RF_EDGE_DK)
            elif ly == y_front + 1:
                if 30 <= lx <= 33:
                    px(a, lx, ly, RF_GOLD if lx in (31, 32) else RF_CROWN)
                elif lx < 30:
                    px(a, lx, ly, RF_CROWN if (lx % 4 != 0) else RF_WARM)
                else:
                    px(a, lx, ly, RF_CLAY if (lx % 4 != 0) else RF_RED_MID)
            elif ly == y_front + 2:
                px(a, lx, ly, WL_HI if lx < 32 else WL_TAUPE)
            elif ly == y_front + 3:
                px(a, lx, ly, WL_CAST_MID if lx < 32 else WL_CAST_DK)
            else:
                px(a, lx, ly, abbey_plaster_px(lx, ly, seed=17, shaded=False))

    paint_quoins_left(a, 29, 32, shaded=False)
    paint_quoins_right(a, 29, 32)
    return a


# =============================================================================
# 4. MODULAR WINDOWS & ABBEY PORTAL CAVITY (`upper` LAYER OVERLAYS)
# =============================================================================

def _draw_mullioned_arch_unit(
    a: np.ndarray,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    lit: bool = False,
) -> None:
    """Draw Reference Image 5's signature arched mullioned abbey window (`w` wide, `h` tall)."""
    cx = x0 + (w - 1) / 2.0
    arch_r = w / 2.0
    spring_y = y0 + int(round(w * 0.45))

    for y in range(y0, y0 + h - 2):
        for x in range(x0, x0 + w):
            if y < spring_y:
                dy = (spring_y - y) * 1.05
                dist = math.hypot(x - cx, dy)
                if dist > arch_r + 0.35:
                    continue
                is_stone_border = dist >= arch_r - 1.55
                is_wood_sash = (not is_stone_border) and (dist >= arch_r - 2.55)
            else:
                is_stone_border = x in (x0, x0 + 1, x0 + w - 2, x0 + w - 1)
                is_wood_sash = x in (x0 + 2, x0 + w - 3) or y == (y0 + h - 3)

            if is_stone_border:
                # Segmented dressed stone arch voussoirs & jambs
                voussoir = ((x + y) % 4 == 0) and (y < spring_y)
                if voussoir:
                    col = WL_QUOIN_SH
                elif x < cx and y < spring_y + 4:
                    col = WL_HI
                elif x > cx + 2:
                    col = WL_TAUPE
                else:
                    col = WN_FRAME_HI
                px(a, x, y, col)
            elif is_wood_sash:
                px(a, x, y, WN_SASH_DK if (x > cx or y == y0 + h - 3) else WN_SASH_MID)
            else:
                # Interior glass panes + central vertical mullion + 2 horizontal transoms (6-pane grid!)
                mid_x = x0 + w // 2
                is_mullion = (x == mid_x) or (w >= 14 and x == mid_x - 1 and False)
                t1 = spring_y + (y0 + h - 3 - spring_y) // 3
                t2 = spring_y + (2 * (y0 + h - 3 - spring_y)) // 3
                if x in (mid_x - 1, mid_x) and w >= 14:
                    px(a, x, y, WN_SASH_HI if x == mid_x - 1 else WN_SASH_DK)
                elif x == mid_x and w < 14:
                    px(a, x, y, WN_SASH_MID)
                elif y in (spring_y, t1, t2):
                    px(a, x, y, WN_SASH_HI if (x < cx) else WN_SASH_MID)
                elif lit:
                    d_norm = math.hypot((x - cx) / max(1.0, w * 0.35), (y - (y0 + h * 0.56)) / max(1.0, h * 0.38))
                    if d_norm < 0.42:
                        px(a, x, y, LIT_GLOW)
                    elif d_norm < 0.72:
                        px(a, x, y, LIT_CORE if ((x + y) % 4 != 0) else LIT_GLOW)
                    elif d_norm < 0.96:
                        px(a, x, y, LIT_WARM)
                    else:
                        px(a, x, y, LIT_EDGE)
                else:
                    if (x - x0 + y - y0) in (5, 6) and y < t1:
                        px(a, x, y, GL_SPARK if (x - x0 + y - y0) == 5 else GL_REFL)
                    elif y < t1:
                        px(a, x, y, GL_DARK)
                    elif y < t2:
                        px(a, x, y, GL_MID if x < cx else GL_DARK)
                    else:
                        px(a, x, y, GL_SLATE if (x < cx and y == y0 + h - 4) else GL_DARK)

    # Projecting dressed-stone window sill (`y0 + h - 2 .. y0 + h - 1`)
    rect(a, x0 - 1, y0 + h - 2, x0 + w + 1, y0 + h - 1, WL_HI)
    rect(a, x0 - 1, y0 + h - 1, x0 + w + 1, y0 + h, WL_QUOIN_SH)
    px(a, x0 + w, y0 + h - 2, WL_TAUPE)


def build_win_abbey_arch_2w(*, lit: bool = False) -> np.ndarray:
    """`cc_win_abbey_arch_2w` / `cc_win_abbey_lit_2w` (`32x32px`, `role=window`):
    Centered 14px arched mullioned abbey window (`x=9..22, y=4..26`) leaving clean 9px margins
    so side-by-side placement on a 4w wing gives Reference Image 5's exact spacing!
    """
    a = new_arr(2, 2)
    _draw_mullioned_arch_unit(a, 9, 4, 14, 23, lit=lit)
    add_wall_shadow(a, CAV_MID)
    return a


def build_win_abbey_twin_2w() -> np.ndarray:
    """`cc_win_abbey_twin_2w` (`32x32px`, `role=window`):
    Closer-paired twin mullioned arched abbey windows (`x=3..14` and `x=17..28`) for the
    central projecting 4w nave 2F facade (exact Reference Image 5 centerpiece!).
    """
    a = new_arr(2, 2)
    _draw_mullioned_arch_unit(a, 3, 4, 12, 23, lit=False)
    _draw_mullioned_arch_unit(a, 17, 4, 12, 23, lit=False)
    # Shared continuous stone sill across the twin pair
    rect(a, 2, 25, 30, 26, WL_HI)
    rect(a, 2, 26, 30, 27, WL_QUOIN_SH)
    add_wall_shadow(a, CAV_MID)
    return a


def build_win_quatrefoil_2w() -> np.ndarray:
    """`cc_win_quatrefoil_2w` (`32x16px`, `role=window`):
    Carved limestone Gothic quatrefoil oculus (`2w x 1h`) for monastery upper chapel gables.
    """
    a = new_arr(2, 1)
    cx, cy = 15.5, 7.5
    for y in range(1, 15):
        for x in range(9, 23):
            d = math.hypot(x - cx, y - cy)
            if d > 6.4:
                continue
            if d >= 4.7:
                col = WL_HI if (x + y < 23) else (WL_QUOIN_SH if x > 18 else WL_TAUPE)
                px(a, x, y, col)
            elif d >= 3.8:
                px(a, x, y, WN_SASH_DK)
            else:
                # Warm golden-ruby quatrefoil stained glass petals
                if abs(x - cx) < 0.8 or abs(y - cy) < 0.8:
                    px(a, x, y, LIT_GLOW if d < 1.5 else WN_SASH_MID)
                else:
                    px(a, x, y, RF_RED_HI if ((x < cx) == (y < cy)) else BL[5])
    add_wall_shadow(a, CAV_MID)
    return a


def build_win_rose_chapel_2w() -> np.ndarray:
    """`cc_win_rose_chapel_2w` (`32x32px`, `role=window`):
    Sculpted cathedral stained-glass rose window (`2w x 2h`) for the steep `8w` chapel gable peak!
    """
    a = new_arr(2, 2)
    cx, cy = 15.5, 15.5
    for y in range(4, 28):
        for x in range(4, 28):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > 11.4:
                continue
            if d >= 9.3:
                # Carved outer limestone wheel molding with voussoir joints
                ang_idx = int((math.atan2(dy, dx) + math.pi) / (math.pi / 6.0))
                if d >= 10.5:
                    col = WL_QUOIN_SH if (dx + dy > 2) else WL_HI
                else:
                    col = WL_MORTAR if (ang_idx % 2 == 0 and abs(d - 9.8) < 0.5) else WN_FRAME_HI
                px(a, x, y, col)
            elif d >= 8.2:
                px(a, x, y, WN_SASH_DK)
            elif d < 2.2:
                # Golden sunburst center boss
                px(a, x, y, LIT_CORE if d < 1.2 else LIT_WARM)
            else:
                # 8 radial stone tracery spokes + jewel ruby/sapphire/gold stained glass!
                on_spoke = (abs(dx) < 0.65) or (abs(dy) < 0.65) or (abs(abs(dx) - abs(dy)) < 0.75)
                if on_spoke:
                    px(a, x, y, WN_FRAME_MID if d > 5.0 else WN_SASH_MID)
                elif d < 5.2:
                    px(a, x, y, LIT_GLOW if ((x + y) % 2 == 0) else RF_RED_HI)
                else:
                    sec = int((math.atan2(dy, dx) + math.pi) / (math.pi / 4.0)) % 2
                    px(a, x, y, BL[5] if sec == 0 else C("#a40100"))
    add_wall_shadow(a, CAV_MID)
    return a


def build_cavity_abbey_2x2() -> np.ndarray:
    """`cc_cavity_abbey_2x2` (`32x32px`, `role=door_cavity`):
    Warm dressed-limestone Romanesque/Abbey arched doorway cavity (`x=4..27` outer stone jambs,
    exact `x=7..24, y=4..28` inner dark aperture so `door_arch_iron_f0` and 4-frame
    `door_arch_iron_strip` from `parts_v2/` fit with 0px gap, leaving `x=28..31` clear for right quoins!).
    """
    a = new_arr(2, 2)
    # 1) Carved stone arch hood & jambs (`x=4..27, y=1..28`)
    for y in range(1, 29):
        for x in range(4, 28):
            if y < 8:
                dy = (8 - y) * 1.15
                dist = math.hypot(x - 15.5, dy)
                if dist > 12.2:
                    continue
                if dist >= 8.6:
                    voussoir = ((x + y) % 4 == 0)
                    col = WL_QUOIN_SH if voussoir else (WL_HI if x < 16 else WL_TAUPE)
                    px(a, x, y, col)
                else:
                    px(a, x, y, CAV_DEEP if dist < 7.6 else CAV_RIM)
            else:
                if x in (4, 5, 6):
                    col = WL_QUOIN_SH if (y % 5 == 0) else (WL_HI if x == 4 else WL_TAUPE_HI)
                    px(a, x, y, col)
                elif x in (25, 26, 27):
                    col = WL_QUOIN_SH if (y % 5 == 0 or x == 27) else WL_TAUPE
                    px(a, x, y, col)
                else:
                    # Exact 18px dark doorway cavity (`x=7..24, y=4..28`) — 0% ramp[0] dark0!
                    px(a, x, y, CAV_RIM if (x == 7 or y == 28) else CAV_DEEP)

    # 2) Grounded dressed-stone threshold step (`x=3..28, y=29..31`)
    rect(a, 3, 29, 29, 30, WL_HI)
    rect(a, 3, 30, 29, 31, PL_FACE)
    rect(a, 3, 31, 29, 32, PL_BASE)
    # 1px drop shadow on right jamb (`x=28, y=5..28`)
    for y in range(6, 29):
        if a[y, 27, 3] == 255 and a[y, 28, 3] == 0:
            px(a, 28, y, CAV_MID)
    return a


# =============================================================================
# 5. AUTHOR & VERIFY ALL CUSTOM PARTS (`pv=0, av=0, #000=0, dark0 <= 0.28`)
# =============================================================================

def author_cruciform_parts(pal: LoadedPalette) -> list[dict[str, Any]]:
    specs: list[tuple[str, str, int, int, str, np.ndarray]] = [
        # E-W Main Barrel-Pantile Gable-End Roof (4)
        ("cc_roof_ew_l", "roof_left", 1, 3, "동서 본채 테라코타 원통기와 좌측 박공 마감 지붕", build_ew_roof_part("l")),
        ("cc_roof_ew_mA", "roof_mid", 1, 3, "동서 본채 테라코타 원통기와 중앙 지붕 A", build_ew_roof_part("mA")),
        ("cc_roof_ew_mB", "roof_mid", 1, 3, "동서 본채 테라코타 소성 변주 원통기와 중앙 지붕 B", build_ew_roof_part("mB")),
        ("cc_roof_ew_r", "roof_right", 1, 3, "동서 본채 테라코타 원통기와 우측 박공 마감 지붕", build_ew_roof_part("r")),
        # Cruciform (`+`) Cross-Ridge, Valleys & Nested Chapel Gable Parts (7)
        ("cc_cross_rear_peak_4x2", "gable_valley", 4, 2, "본채 용마루 뒤로 돌출된 북측 십자(+) 교차 박공 후면 봉우리(4x2)", build_cross_rear_peak_4x2()),
        ("cc_cross_valley_4x3", "crown", 4, 3, "십자(+) 용마루 교차점 및 대각선 지붕 골(valley / \\) 상부 레이어 오버레이(4x3)", build_cross_valley_4x3()),
        ("cc_nave_front_gable_4x2", "gable_front", 4, 2, "전방 돌출 네이브(현관익) 4w 전면 삼각 박공 및 크림 회벽 팀파눔(4x2)", build_nave_front_gable_4x2()),
        ("cc_chapel_peak_8x3", "gable_valley", 8, 3, "8w 급경사 전면 박공 예배당 상단 북남 용마루 지붕 봉우리(8x3)", build_chapel_peak_8x3()),
        ("cc_chapel_slope_8x1", "gable_slope", 8, 1, "8w 급경사 예배당 북남 테라코타 지붕 반복 경사면(8x1)", build_chapel_slope_8x1()),
        ("cc_chapel_front_gable_8x3", "gable_front", 8, 3, "8w 급경사 대형 전면 박공(Nested Main Gable) 지붕 처마·회벽(8x3)", build_chapel_front_gable_8x3()),
        ("cc_vestibule_gable_4x2", "crown", 4, 2, "8w 본당 전면벽 앞에 중첩 돌출된 4w 현관 포치(Vestibule) 이중 박공(4x2)", build_vestibule_gable_4x2()),
        # Recessed Wing 2F & 1F Cream Lime-Plaster Walls + Deep Right-Side Cast Shadows (10)
        ("cc_wall_plaster2f_l", "wall_left", 1, 2, "본채 2F 크림 회벽 좌측 석조 귀돌(Quoin) 마감벽", build_wall_tile(th=2, left_quoin=True, top_eave_shadow=True, seed=11)),
        ("cc_wall_plaster2f_mA", "wall_mid", 1, 2, "본채 2F 크림 회벽 처마 그림자 중앙벽 A", build_wall_tile(th=2, top_eave_shadow=True, seed=11)),
        ("cc_wall_plaster2f_mB", "wall_mid", 1, 2, "본채 2F 크림 회벽 미세 흙손 질감 중앙벽 B", build_wall_tile(th=2, top_eave_shadow=True, seed=29)),
        ("cc_wall_plaster2f_r", "wall_right", 1, 2, "본채 2F 크림 회벽 우측 석조 귀돌 마감벽", build_wall_tile(th=2, right_quoin=True, top_eave_shadow=True, seed=11)),
        ("cc_wall_plaster2f_cast_l", "wall_left", 1, 2, "전방 돌출익 우측 후퇴벽 2F 깊은 투영 그림자(Cast Shadow) 벽", build_wall_tile(th=2, top_eave_shadow=True, cast_shadow_px=8, seed=11)),
        ("cc_wall_plaster1f_l", "wall_left", 1, 2, "본채 1F 크림 회벽·석조 기단 좌측 귀돌 마감벽", build_wall_tile(th=2, left_quoin=True, top_belt=True, plinth=True, seed=17)),
        ("cc_wall_plaster1f_mA", "wall_mid", 1, 2, "본채 1F 크림 회벽·석조 기단 중앙벽 A", build_wall_tile(th=2, top_belt=True, plinth=True, seed=17)),
        ("cc_wall_plaster1f_mB", "wall_mid", 1, 2, "본채 1F 크림 회벽·석조 기단 중앙벽 B", build_wall_tile(th=2, top_belt=True, plinth=True, seed=41)),
        ("cc_wall_plaster1f_r", "wall_right", 1, 2, "본채 1F 크림 회벽·석조 기단 우측 귀돌 마감벽", build_wall_tile(th=2, right_quoin=True, top_belt=True, plinth=True, seed=17)),
        ("cc_wall_plaster1f_cast_l", "wall_left", 1, 2, "전방 돌출익 우측 후퇴벽 1F 깊은 투영 그림자·기단 벽", build_wall_tile(th=2, top_belt=True, plinth=True, cast_shadow_px=8, seed=17)),
        # Seamless Under-Gable Nave & Chapel Monolithic Walls (11)
        ("cc_wall_nave2f_l", "wall_left", 1, 2, "박공 직하부 무이음새 크림 회벽 2F 좌측 귀돌벽", build_wall_tile(th=2, left_quoin=True, seed=23)),
        ("cc_wall_nave2f_m", "wall_mid", 1, 2, "박공 직하부 무이음새 크림 회벽 2F 중앙벽", build_wall_tile(th=2, seed=23)),
        ("cc_wall_nave2f_r", "wall_right", 1, 2, "박공 직하부 무이음새 크림 회벽 2F 우측 귀돌벽", build_wall_tile(th=2, right_quoin=True, seed=23)),
        ("cc_wall_nave1h_l", "wall_left", 1, 1, "박공 직하부 1h 무이음새 회벽 좌측 귀돌벽", build_wall_tile(th=1, left_quoin=True, seed=23)),
        ("cc_wall_nave1h_m", "wall_mid", 1, 1, "박공 직하부 1h 무이음새 회벽 중앙벽", build_wall_tile(th=1, seed=23)),
        ("cc_wall_nave1h_r", "wall_right", 1, 1, "박공 직하부 1h 무이음새 회벽 우측 귀돌벽", build_wall_tile(th=1, right_quoin=True, seed=23)),
        ("cc_wall_nave1f_l", "wall_left", 1, 2, "예배당/수도원 무벨트 일체형 1F 석조 기단 좌측 귀돌벽", build_wall_tile(th=2, left_quoin=True, plinth=True, seed=31)),
        ("cc_wall_nave1f_m", "wall_mid", 1, 2, "예배당/수도원 무벨트 일체형 1F 석조 기단 중앙벽", build_wall_tile(th=2, plinth=True, seed=31)),
        ("cc_wall_nave1f_r", "wall_right", 1, 2, "예배당/수도원 무벨트 일체형 1F 석조 기단 우측 귀돌벽", build_wall_tile(th=2, right_quoin=True, plinth=True, seed=31)),
        ("cc_wall_nave1f_porch_cast_l", "wall_left", 1, 2, "중첩 포치 우측 처마 사선(45도) 시작 투영 그림자·기단 벽", build_wall_tile(th=2, plinth=True, cast_shadow_px=8, diag_top_cast=True, seed=31)),
        # Abbey Windows & Arched Doorway Cavity (6)
        ("cc_win_abbey_arch_2w", "window", 2, 2, "수도원/회관 6분할 멀리언 아치 주간 창문(2x2)", build_win_abbey_arch_2w(lit=False)),
        ("cc_win_abbey_lit_2w", "window", 2, 2, "수도원/예배당 6분할 멀리언 아치 촛불 점등 창문(2x2)", build_win_abbey_lit_2w := build_win_abbey_arch_2w(lit=True)),
        ("cc_win_abbey_twin_2w", "window", 2, 2, "전방 네이브 2F 쌍둥이 멀리언 아치 창문(2x2)", build_win_abbey_twin_2w()),
        ("cc_win_quatrefoil_2w", "window", 2, 1, "석회암 고딕 사엽(Quatrefoil) 원형 채광창(2x1)", build_win_quatrefoil_2w()),
        ("cc_win_rose_chapel_2w", "window", 2, 2, "스테인드글라스 성당 장미창(Rose Window, 2x2)", build_win_rose_chapel_2w()),
        ("cc_cavity_abbey_2x2", "door_cavity", 2, 2, "수도원 석조 아치 현관 개구부(18px 암실 내경, 4프레임 철문 호환, 2x2)", build_cavity_abbey_2x2()),
    ]

    catalog: list[dict[str, Any]] = []
    for pid, role, tw, th, desc, arr in specs:
        out_fp = PARTS_DIR / f"{pid}.png"
        Image.fromarray(arr, mode="RGBA").save(out_fp)

        rep = verify_part_image(out_fp, pal, max_interior_dark0_ratio=0.28)
        if not rep.ok:
            raise AssertionError(f"Part {pid} failed palette/alpha/dark0 gate: {rep.errors}")

        pdef = {
            "id": pid,
            "file": f"{pid}.png",
            "role": role,
            "w": tw,
            "h": th,
            "description": desc,
            "opaquePixels": rep.opaque_pixels,
            "uniqueColors": rep.unique_colors,
            "interiorDark0Ratio": round(rep.interior_dark0_ratio, 4),
        }
        # Validate part role rules (note `door_cavity` is an overlay role from combinator.py)
        gate_role_def = {**pdef, "role": "portal" if role == "door_cavity" and tw >= 3 else ("prop_addon" if role == "door_cavity" else role)}
        role_errs = verify_part_role_rules(gate_role_def, out_fp, pal)
        if role_errs:
            raise AssertionError(f"Part {pid} failed role gate: {role_errs}")

        catalog.append(pdef)

    return catalog


def register_custom_parts(compiler: LayeredBuildingCompiler, catalog: list[dict[str, Any]]) -> None:
    for pdef in catalog:
        pid = str(pdef["id"])
        compiler._register_part(pid, pdef, PARTS_DIR / pdef["file"])


# =============================================================================
# 6. THREE SHOWCASE 2-LAYER RECIPES (REUSING SHARED `parts_v2/` + `cc_*`)
# =============================================================================

def build_3_cruciform_recipes() -> list[tuple[str, BuildingRecipe]]:
    recipes: list[tuple[str, BuildingRecipe]] = []

    # -------------------------------------------------------------------------
    # HOUSE 01: `house_01_cruciform_hall.png` (12w x 11h)
    # True `+` Cruciform Cross-Ridge Abbey / Town Hall (Reference Image 5!):
    # - Rear N-S gable peak (`x=4..7, y=0..1`) sticking out north behind main E-W ridge!
    # - 12w E-W barrel-pantile roof (`y=2..4`) + `+` cross-ridge & `/` `\` valleys (`x=4..7, y=2..4`)!
    # - Recessed Left (`x=0..3`) & Right (`x=8..11`) 2-story wings (`y=5..8`) with deep cast shadow at `x=8`!
    # - Forward-projecting (+2 tiles south!) 4w entrance nave (`x=4..7, y=5..10`) with front gable,
    #   2F twin arched windows, 1F left arched window + right dark doorway cavity + 4-frame iron door!
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = [
        # 1) Rear peak sticking north behind main E-W ridge (`y=0..1`)
        {"part": "cc_cross_rear_peak_4x2", "x": 4, "y": 0},
        # 2) Intact 12w E-W barrel-pantile roof on `lower` (`y=2..4`) + `+` cross-ridge/valleys on `upper`!
        {"part": "cc_roof_ew_l", "x": 0, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 1, "y": 2},
        {"part": "cc_roof_ew_mB", "x": 2, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 3, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 4, "y": 2},
        {"part": "cc_roof_ew_mB", "x": 5, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 6, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 7, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 8, "y": 2},
        {"part": "cc_roof_ew_mB", "x": 9, "y": 2},
        {"part": "cc_roof_ew_mA", "x": 10, "y": 2},
        {"part": "cc_roof_ew_r", "x": 11, "y": 2},
        {"part": "cc_cross_valley_4x3", "x": 4, "y": 2},
        # 3) Recessed Left Wing (`x=0..3, y=5..8`)
        {"part": "cc_wall_plaster2f_l", "x": 0, "y": 5},
        {"part": "cc_wall_plaster2f_mA", "x": 1, "y": 5},
        {"part": "cc_wall_plaster2f_mB", "x": 2, "y": 5},
        {"part": "cc_wall_plaster2f_mA", "x": 3, "y": 5},
        {"part": "cc_win_abbey_arch_2w", "x": 0, "y": 5},
        {"part": "cc_win_abbey_arch_2w", "x": 2, "y": 5},
        {"part": "cc_wall_plaster1f_l", "x": 0, "y": 7},
        {"part": "cc_wall_plaster1f_mA", "x": 1, "y": 7},
        {"part": "cc_wall_plaster1f_mB", "x": 2, "y": 7},
        {"part": "cc_wall_plaster1f_mA", "x": 3, "y": 7},
        {"part": "cc_win_abbey_arch_2w", "x": 0, "y": 7},
        {"part": "cc_win_abbey_arch_2w", "x": 2, "y": 7},
        # 4) Recessed Right Wing (`x=8..11, y=5..8`) — deep right-side cast shadow at `x=8`!
        {"part": "cc_wall_plaster2f_cast_l", "x": 8, "y": 5},
        {"part": "cc_wall_plaster2f_mB", "x": 9, "y": 5},
        {"part": "cc_wall_plaster2f_mA", "x": 10, "y": 5},
        {"part": "cc_wall_plaster2f_r", "x": 11, "y": 5},
        {"part": "cc_win_abbey_arch_2w", "x": 8, "y": 5},
        {"part": "cc_win_abbey_arch_2w", "x": 10, "y": 5},
        {"part": "cc_wall_plaster1f_cast_l", "x": 8, "y": 7},
        {"part": "cc_wall_plaster1f_mA", "x": 9, "y": 7},
        {"part": "cc_wall_plaster1f_mB", "x": 10, "y": 7},
        {"part": "cc_wall_plaster1f_r", "x": 11, "y": 7},
        {"part": "cc_win_abbey_arch_2w", "x": 8, "y": 7},
        {"part": "cc_win_abbey_arch_2w", "x": 10, "y": 7},
        # 5) Forward-Projecting Central Entrance Nave (`x=4..7, y=5..10`, +2 tiles south!)
        {"part": "cc_nave_front_gable_4x2", "x": 4, "y": 5},
        {"part": "cc_wall_nave2f_l", "x": 4, "y": 7},
        {"part": "cc_wall_nave2f_m", "x": 5, "y": 7},
        {"part": "cc_wall_nave2f_m", "x": 6, "y": 7},
        {"part": "cc_wall_nave2f_r", "x": 7, "y": 7},
        {"part": "cc_win_abbey_twin_2w", "x": 5, "y": 7},
        {"part": "cc_wall_plaster1f_l", "x": 4, "y": 9},
        {"part": "cc_wall_plaster1f_mA", "x": 5, "y": 9},
        {"part": "cc_wall_plaster1f_mB", "x": 6, "y": 9},
        {"part": "cc_wall_plaster1f_r", "x": 7, "y": 9},
        {"part": "cc_win_abbey_arch_2w", "x": 4, "y": 9},
        {"part": "cc_cavity_abbey_2x2", "x": 6, "y": 9},
    ]
    r1 = BuildingRecipe(
        id="cc-house-01-cruciform-hall",
        name="십자(+) 교차 지붕 수도원 참사회관 (12×11)",
        style="05_cruciform_crossroof",
        archetype="cruciform_hall",
        mood="abbey_daylight",
        width=12,
        height=11,
        stamps=tuple(st1),
        door_events=(
            DoorEventSpec(
                x=6,
                y=9,
                w=2,
                h=2,
                cavity_part="cc_cavity_abbey_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 6, "dy": 10, "w": 2, "h": 1},
        tags=("05_cruciform_crossroof", "layered-2l", "cruciform_portico"),
        params={"w": 12, "h": 11, "cross_gables": 1, "nave_proj_south": 2},
    )
    recipes.append(("house_01_cruciform_hall.png", r1))

    # -------------------------------------------------------------------------
    # HOUSE 02: `house_02_double_cross_manor.png` (14w x 10h)
    # Double-Cross Twin-Gable Monastery (`Image 6 #16`!):
    # - Twin rear peaks (`x=2..5` & `x=8..11`, `y=0..1`) + twin `+` cross-valleys (`y=2..4`)!
    # - Twin forward-projecting (+1 tile south!) 4w chapel gables (`x=2..5` & `x=8..11`, `y=5..9`)
    #   with Gothic quatrefoil oculus (`y=7`) + shared `parts_v2` `sl_win_lancet_pair_2w` (`y=8..9`)!
    # - Deep right-side cast shadows on BOTH recessed right bays (`x=6` and `x=12`)!
    # - Central recessed cloister entrance (`x=6..7, y=7..8`) using shared `parts_v2`
    #   `cavity_arch_2x2` + `door_tavern_double_f0`, plus `sl_win_ashlar_lit_2w` on outer wings!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        # 1) Twin Rear Peaks (`x=2..5` and `x=8..11`, `y=0..1`)
        {"part": "cc_cross_rear_peak_4x2", "x": 2, "y": 0},
        {"part": "cc_cross_rear_peak_4x2", "x": 8, "y": 0},
        # 2) 14w E-W Main Roof (`y=2..4`) + Twin `+` Cross-Valleys (`x=2..5` & `x=8..11`)
        {"part": "cc_roof_ew_l", "x": 0, "y": 2},
        *[
            {"part": "cc_roof_ew_mB" if (ix in (1, 4, 7, 10, 12)) else "cc_roof_ew_mA", "x": ix, "y": 2}
            for ix in range(1, 13)
        ],
        {"part": "cc_roof_ew_r", "x": 13, "y": 2},
        {"part": "cc_cross_valley_4x3", "x": 2, "y": 2},
        {"part": "cc_cross_valley_4x3", "x": 8, "y": 2},
        # 3) Outer Left Recessed Wing (`x=0..1, y=5..8`)
        {"part": "cc_wall_plaster2f_l", "x": 0, "y": 5},
        {"part": "cc_wall_plaster2f_mA", "x": 1, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 0, "y": 5},
        {"part": "cc_wall_plaster1f_l", "x": 0, "y": 7},
        {"part": "cc_wall_plaster1f_mA", "x": 1, "y": 7},
        {"part": "cc_win_abbey_arch_2w", "x": 0, "y": 7},
        # 4) Center Recessed Cloister Entrance Bay (`x=6..7, y=5..8`) — deep cast shadow at `x=6`!
        {"part": "cc_wall_plaster2f_cast_l", "x": 6, "y": 5},
        {"part": "cc_wall_plaster2f_mA", "x": 7, "y": 5},
        {"part": "cc_win_abbey_lit_2w", "x": 6, "y": 5},
        {"part": "cc_wall_plaster1f_cast_l", "x": 6, "y": 7},
        {"part": "cc_wall_plaster1f_mA", "x": 7, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        # 5) Outer Right Recessed Wing (`x=12..13, y=5..8`) — deep cast shadow at `x=12`!
        {"part": "cc_wall_plaster2f_cast_l", "x": 12, "y": 5},
        {"part": "cc_wall_plaster2f_r", "x": 13, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 12, "y": 5},
        {"part": "cc_wall_plaster1f_cast_l", "x": 12, "y": 7},
        {"part": "cc_wall_plaster1f_r", "x": 13, "y": 7},
        {"part": "cc_win_abbey_arch_2w", "x": 12, "y": 7},
        # 6) West Forward-Projecting (+1 tile south!) Cross-Gable Wing (`x=2..5, y=5..9`)
        {"part": "cc_nave_front_gable_4x2", "x": 2, "y": 5},
        {"part": "cc_wall_nave1h_l", "x": 2, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 3, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 4, "y": 7},
        {"part": "cc_wall_nave1h_r", "x": 5, "y": 7},
        {"part": "cc_win_quatrefoil_2w", "x": 3, "y": 7},
        {"part": "cc_wall_nave1f_l", "x": 2, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 3, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 4, "y": 8},
        {"part": "cc_wall_nave1f_r", "x": 5, "y": 8},
        {"part": "sl_win_lancet_pair_2w", "x": 3, "y": 8},
        # 7) East Forward-Projecting (+1 tile south!) Cross-Gable Wing (`x=8..11, y=5..9`)
        {"part": "cc_nave_front_gable_4x2", "x": 8, "y": 5},
        {"part": "cc_wall_nave1h_l", "x": 8, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 9, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 10, "y": 7},
        {"part": "cc_wall_nave1h_r", "x": 11, "y": 7},
        {"part": "cc_win_quatrefoil_2w", "x": 9, "y": 7},
        {"part": "cc_wall_nave1f_l", "x": 8, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 9, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 10, "y": 8},
        {"part": "cc_wall_nave1f_r", "x": 11, "y": 8},
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 8},
    ]
    r2 = BuildingRecipe(
        id="cc-house-02-double-cross-manor",
        name="쌍십자(++) 쌍박공 대수도원 (14×10)",
        style="05_cruciform_crossroof",
        archetype="double_cross_manor",
        mood="monastery_twilight",
        width=14,
        height=10,
        stamps=tuple(st2),
        door_events=(
            DoorEventSpec(
                x=6,
                y=7,
                w=2,
                h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_tavern_double_strip",
                door_closed_part="door_tavern_double_f0",
            ),
        ),
        door={"dx": 6, "dy": 8, "w": 2, "h": 1},
        tags=("05_cruciform_crossroof", "layered-2l", "double_cross_gable"),
        params={"w": 14, "h": 10, "cross_gables": 2, "wing_proj_south": 1},
    )
    recipes.append(("house_02_double_cross_manor.png", r2))

    # -------------------------------------------------------------------------
    # HOUSE 03: `house_03_nested_gable_chapel.png` (8w x 11h)
    # Steep Front-Facing Gable Chapel + Nested Smaller Front Vestibule Gable (`Image 6 #1`!):
    # - 8w steep N-S chapel roof (`y=0..3`) + 8w steep front-facing gable (`y=4..6`)!
    # - Stained-glass cathedral rose window (`cc_win_rose_chapel_2w`) at `(x=3, y=5)`!
    # - Recessed 8w chapel nave wall (`y=7..9`) with warm lit arched windows on `x=0..1` & `x=6..7`
    #   and deep right-side cast shadow at `x=6` from the projecting vestibule!
    # - Nested smaller 4w projecting front vestibule gable (`x=2..5, y=7..10`, +1 tile south!)
    #   with `cavity_arch_2x2` + `door_arch_iron_f0` + flanking `addon_lantern_lit` from `parts_v2`!
    # -------------------------------------------------------------------------
    st3: list[dict[str, Any]] = [
        # 1) Main 8w Steep Front-Facing Gable Chapel (`x=0..7, y=0..9`, ground = row 9)
        {"part": "cc_chapel_peak_8x3", "x": 0, "y": 0},
        {"part": "cc_chapel_slope_8x1", "x": 0, "y": 3},
        {"part": "cc_chapel_front_gable_8x3", "x": 0, "y": 4},
        {"part": "cc_win_rose_chapel_2w", "x": 3, "y": 5},
        # Main chapel wall row `y=7` (continuous backing `x=0..7` so nested vestibule `^` roof sits over intact wall!)
        {"part": "cc_wall_nave1h_l", "x": 0, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 1, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 2, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 3, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 4, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 5, "y": 7},
        {"part": "cc_wall_nave1h_m", "x": 6, "y": 7},
        {"part": "cc_wall_nave1h_r", "x": 7, "y": 7},
        # Main chapel 1F plinth wall `y=8..9` (with 45-degree eave-hugging cast shadow starting right under porch eave at `x=6`!)
        {"part": "cc_wall_nave1f_l", "x": 0, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 1, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 2, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 3, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 4, "y": 8},
        {"part": "cc_wall_nave1f_m", "x": 5, "y": 8},
        {"part": "cc_wall_nave1f_porch_cast_l", "x": 6, "y": 8},
        {"part": "cc_wall_nave1f_r", "x": 7, "y": 8},
        {"part": "cc_win_abbey_lit_2w", "x": 0, "y": 7},
        {"part": "cc_win_abbey_lit_2w", "x": 6, "y": 7},
        # 2) Smaller Nested Forward-Projecting (+1 tile south!) 4w Vestibule Gable (`x=2..5, y=7..10`)
        {"part": "cc_vestibule_gable_4x2", "x": 2, "y": 7},
        {"part": "cc_wall_nave1f_l", "x": 2, "y": 9},
        {"part": "cc_wall_nave1f_m", "x": 3, "y": 9},
        {"part": "cc_wall_nave1f_m", "x": 4, "y": 9},
        {"part": "cc_wall_nave1f_r", "x": 5, "y": 9},
        {"part": "addon_lantern_lit", "x": 2, "y": 9},
        {"part": "cavity_arch_2x2", "x": 3, "y": 9},
        {"part": "addon_lantern_lit", "x": 5, "y": 9},
    ]
    r3 = BuildingRecipe(
        id="cc-house-03-nested-gable-chapel",
        name="중첩 전면 박공 성당·예배당 (8×11)",
        style="05_cruciform_crossroof",
        archetype="nested_gable_chapel",
        mood="chapel_rose_lit",
        width=8,
        height=11,
        stamps=tuple(st3),
        door_events=(
            DoorEventSpec(
                x=3,
                y=9,
                w=2,
                h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 3, "dy": 10, "w": 2, "h": 1},
        tags=("05_cruciform_crossroof", "layered-2l", "nested_double_front_gable"),
        params={"w": 8, "h": 11, "nested_vestibule": True, "vestibule_proj_south": 1},
    )
    recipes.append(("house_03_nested_gable_chapel.png", r3))

    return recipes


# =============================================================================
# 7. PALETTE VERIFICATION, GRASS + HERO RENDERS, ANIMATED GIF & 2X QA SHOWCASE
# =============================================================================

def verify_assembled_building_palette(im: Image.Image, label: str, pal: LoadedPalette) -> int:
    """Verify compiled building (before grass/hero backdrop) has 0 palette/alpha/#000000 violations."""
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
    door_ev: DoorEventSpec,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 2,
    door_overlay: Image.Image | None = None,
) -> Image.Image:
    """Render compiled 2-layer building + door event + 24x32 hero onto tiled Beodeul grass."""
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

    if door_overlay is not None:
        scene.alpha_composite(
            door_overlay,
            (bx_px + door_ev.x * TILE_SIZE, by_px + door_ev.y * TILE_SIZE),
        )

    door_px_x = bx_px + door_ev.x * TILE_SIZE
    door_px_bot = by_px + (door_ev.y + door_ev.h) * TILE_SIZE
    hero_x = door_px_x + (door_ev.w * TILE_SIZE - hero_im.width) // 2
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
    """Create 2x nearest-neighbor animated GIF of `house_01_cruciform_hall` 4-frame door swing."""
    dev = comp.recipe.door_events[0]
    strip = compiler.load_door_strip(dev.door_strip)
    fw = dev.w * TILE_SIZE
    fh = dev.h * TILE_SIZE
    door_frames = [strip.crop((i * fw, 0, (i + 1) * fw, fh)) for i in range(dev.frames)]

    seq = [0, 1, 2, 3, 2, 1]
    durations = [560, 130, 130, 650, 130, 130]
    frames_2x: list[Image.Image] = []

    for fi in seq:
        sc = render_house_on_grass(
            comp.cavity_image,
            dev,
            grass_tile,
            hero_im,
            door_overlay=door_frames[fi],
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
    out_path: Path,
) -> None:
    """Build 2x nearest-neighbor zoomed `qa_showcase.png` showing all 3 houses + key cross-ridge/valley & nested-gable parts."""
    zoom = 2
    bg_col = (24, 28, 36, 255)
    card_col = (35, 41, 52, 255)
    chk_a = (48, 54, 68, 255)
    chk_b = (60, 68, 84, 255)
    font_h = _load_font(16)
    font_s = _load_font(12)
    font_xs = _load_font(11)

    scaled_houses = [
        (fname, title, sc.resize((sc.width * zoom, sc.height * zoom), Image.Resampling.NEAREST))
        for fname, title, sc in house_scenes
    ]

    # Top row: 3 assembled houses on grass + 24x32 hero at 2x zoom
    pad = 18
    gap = 14
    dummy_draw = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    house_cards_w = [
        max(im.width + 28, int(dummy_draw.textbbox((0, 0), f"{fn} — {tt}", font=font_s)[2]) + 28)
        for fn, tt, im in scaled_houses
    ]
    top_row_w = sum(house_cards_w) + gap * (len(scaled_houses) - 1)
    max_house_h = max(im.height for _, _, im in scaled_houses) + 46

    featured_parts = [
        ("cc_cross_rear_peak_4x2", "Rear Peak (4x2)"),
        ("cc_cross_valley_4x3", "+ Cross-Valley (4x3)"),
        ("cc_nave_front_gable_4x2", "Nave Gable (4x2)"),
        ("cc_vestibule_gable_4x2", "Nested Porch (4x2)"),
        ("cc_chapel_peak_8x3", "Chapel Peak (8x3)"),
        ("cc_chapel_front_gable_8x3", "Chapel Gable (8x3)"),
        ("cc_roof_ew_l", "EW L"),
        ("cc_roof_ew_mA", "EW mA"),
        ("cc_roof_ew_r", "EW R"),
        ("cc_wall_plaster2f_cast_l", "Cast 2F"),
        ("cc_wall_plaster1f_cast_l", "Cast 1F"),
        ("cc_wall_nave1f_porch_cast_l", "Porch Cast"),
        ("cc_win_abbey_arch_2w", "Abbey Win"),
        ("cc_win_abbey_twin_2w", "Twin Win"),
        ("cc_win_rose_chapel_2w", "Rose Win"),
        ("cc_cavity_abbey_2x2", "Abbey Cav"),
    ]

    sheet_w = max(1420, top_row_w + pad * 2)
    sheet_h = 54 + max_house_h + 36 + 340
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (pad, 16),
        "05_cruciform_crossroof — 십자(+) 교차 지붕 · 중첩 박공 성당 (2x Zoom Showcase | pv=0, av=0, #000=0, 2-Layer)",
        fill=(244, 221, 204, 255),
        font=font_h,
    )

    cx = pad
    cy = 50
    for (fname, title, z_im), cw in zip(scaled_houses, house_cards_w):
        draw.rounded_rectangle(
            (cx, cy, cx + cw, cy + max_house_h),
            radius=8,
            fill=card_col,
            outline=(88, 98, 120, 255),
        )
        ix = cx + (cw - z_im.width) // 2
        iy = cy + (max_house_h - 34 - z_im.height) // 2 + 6
        sheet.alpha_composite(z_im, (ix, iy))
        draw.text((cx + 10, cy + max_house_h - 26), f"{fname} — {title}", fill=(240, 223, 151, 255), font=font_s)
        cx += cw + gap

    # Bottom section: 2x zoomed Cross-Ridge / Valley / Nested-Gable / Cast-Shadow modular parts
    py_sec = cy + max_house_h + 18
    draw.text(
        (pad, py_sec),
        "Modular 2-Layer Cross-Ridge (`+`), Valley (`^`), Nested Gable & Cast-Shadow Parts (2x Nearest-Neighbor on Alpha Grid)",
        fill=(240, 223, 151, 255),
        font=font_s,
    )
    px_cur = pad
    py_cur = py_sec + 26
    row_h = 0

    for pid, label in featured_parts:
        pim = Image.open(PARTS_DIR / f"{pid}.png").convert("RGBA")
        zw, zh = pim.width * zoom, pim.height * zoom
        cw = max(zw + 16, len(label) * 7 + 14)
        ch = zh + 30
        if px_cur + cw > sheet_w - pad:
            px_cur = pad
            py_cur += row_h + 12
            row_h = 0

        draw.rounded_rectangle((px_cur, py_cur, px_cur + cw, py_cur + ch), radius=6, fill=card_col, outline=(78, 88, 108, 255))
        ix = px_cur + (cw - zw) // 2
        iy = py_cur + 6
        for gy in range(0, zh, 6):
            for gx in range(0, zw, 6):
                cc = chk_a if ((gx // 6 + gy // 6) % 2 == 0) else chk_b
                draw.rectangle((ix + gx, iy + gy, min(ix + zw, ix + gx + 6), min(iy + zh, iy + gy + 6)), fill=cc)
        sheet.alpha_composite(pim.resize((zw, zh), Image.Resampling.NEAREST), (ix, iy))
        draw.text((px_cur + 6, iy + zh + 5), label, fill=(222, 224, 221, 255), font=font_xs)

        px_cur += cw + 10
        row_h = max(row_h, ch)

    final_h = py_cur + row_h + 18
    if final_h < sheet_h:
        sheet = sheet.crop((0, 0, sheet_w, final_h))
    sheet.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale_fp in PARTS_DIR.glob("*.png"):
        stale_fp.unlink()

    pal = load_palette(PALETTE_PATH)
    part_catalog = author_cruciform_parts(pal)

    compiler = LayeredBuildingCompiler(KIT_PATH)
    register_custom_parts(compiler, part_catalog)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_3_cruciform_recipes()

    houses_manifest: list[dict[str, Any]] = []
    house_scenes: list[tuple[str, str, Image.Image]] = []
    compiled_by_file: dict[str, CompiledLayeredBuilding] = {}
    pv_errors_total = 0
    overlap_errors_total = 0

    for fname, recipe in recipes:
        ov_errs = compiler.verify_no_opening_overlap(recipe)
        overlap_errors_total += len(ov_errs)
        if ov_errs:
            raise AssertionError(f"Opening overlap in {fname}: {ov_errs}")

        comp = compiler.compile_recipe(recipe, atlas, render_images=True, check_openings=True)
        if comp.pixel_diff_vs_flat != 0:
            raise AssertionError(f"{fname}: 2-layer vs flat pixel diff = {comp.pixel_diff_vs_flat} (must be 0)")

        pv_errors_total += verify_assembled_building_palette(comp.cavity_image, f"{fname}:cavity", pal)
        pv_errors_total += verify_assembled_building_palette(comp.closed_door_image, f"{fname}:closed", pal)

        scene_im = render_house_on_grass(
            comp.closed_door_image,
            recipe.door_events[0],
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
            "doorEvent": {
                "x": recipe.door_events[0].x,
                "y": recipe.door_events[0].y,
                "w": recipe.door_events[0].w,
                "h": recipe.door_events[0].h,
                "cavityPart": recipe.door_events[0].cavity_part,
                "doorStrip": recipe.door_events[0].door_strip,
                "frames": recipe.door_events[0].frames,
            },
        })

    build_anim_gif(
        compiled_by_file["house_01_cruciform_hall.png"],
        compiler,
        grass_tile,
        hero_im,
        OUT_DIR / "anim_house_01.gif",
    )

    build_qa_showcase(house_scenes, OUT_DIR / "qa_showcase.png")

    manifest = {
        "slug": "05_cruciform_crossroof",
        "title": "십자(+) 교차 지붕 · 중첩 박공 성당",
        "palette": "harness/building-gen/palettes/beodeul-city.json",
        "partsCount": len(part_catalog),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors_total,
        "overlapErrors": overlap_errors_total,
        "parts": part_catalog,
        "houses": houses_manifest,
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(json.dumps({
        "status": "ok",
        "slug": manifest["slug"],
        "partsCount": manifest["partsCount"],
        "unique2LayerTiles": manifest["unique2LayerTiles"],
        "pvErrors": manifest["pvErrors"],
        "overlapErrors": manifest["overlapErrors"],
        "houses": [
            {
                "file": h["file"],
                "lower": h["lowerOnlyCells"],
                "upper": h["upperOnlyCells"],
                "dual": h["dualLayerCells"],
                "fallback": h["fallbackCompositeCells"],
            }
            for h in houses_manifest
        ],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
