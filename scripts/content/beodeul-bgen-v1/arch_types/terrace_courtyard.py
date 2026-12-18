#!/usr/bin/env python3
"""Archetype Pack 02 — `02_terrace_courtyard` (2층 옥상 테라스 · U자 배너 길드관).

Builds the iconic multi-level 3/4 top-down RPG Maker guildhall architecture:
  - Walkable 2F roof terrace decks (`lower` = intact stone-mortar deck floor,
    `upper` = transparent carved-stone piers & wrought-iron spiky railings) + 2F balcony access doors.
  - Recessed central 1F portico & L-shaped ground courtyard entrances framed by heavy carved
    3/4 stone portico pedestals/pillars & forward-projecting Flemish brick + half-timber wings.
  - Hanging crimson & gold heraldic guild banners (`1x2` upper overlays), triangular slate eave
    dormers, propped wooden attic roof hatch, slate roof ferns, purple blossom windowboxes, and
    climbing woody vines with ground flowers.

Strict Gates:
  - 100% locked to `harness/building-gen/palettes/beodeul-city.json` (`pv=0`, `av=0`, `#000000=0px`,
    `interior_dark0_ratio <= 0.28`).
  - Reuses shared v3 doorway cavities, 4-frame animated door strips, lanterns, and windows from
    `tiledata/beodeul-city/bgen-v1/parts_v2/`.
  - Compiles 2 distinct 2-layer RPG Maker buildings (`pixelDiffVsFlat == 0`, `overlapErrors == 0`):
      1. `house_01_twin_terrace_guild.png` (14w x 13h grand U-shaped blue-slate guildhall)
      2. `house_02_side_terrace_manor.png` (10w x 13h asymmetric right-terrace merchant manor)
  - Outputs `anim_house_01.gif` (2x nearest-neighbor), `qa_showcase.png` (2x), and `manifest.json`.
"""
from __future__ import annotations

import json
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
from building_gen.gates import verify_part_role_rules  # noqa: E402
from building_gen.palette import TILE_SIZE, load_palette, verify_part_image  # noqa: E402

PAL_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
PARTS_V2_DIR = REPO / "tiledata" / "beodeul-city" / "bgen-v1" / "parts_v2"
OUT_ROOT = REPO / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "02_terrace_courtyard"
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

PALETTE = load_palette(PAL_PATH)
ALLOWED_RGB: set[tuple[int, int, int]] = set(PALETTE.allowed_rgb)


def C(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert rgb in ALLOWED_RGB, f"Color {hx} not in locked beodeul-city palette!"
    return (*rgb, 255)


TR = (0, 0, 0, 0)

# =============================================================================
# 1. LOCKED BEODEUL-CITY PALETTE RAMPS (ZERO #000000, ZERO SYNTHETIC COLORS)
# =============================================================================

# Blue-Slate Shingle Ramp (dusty blue-grey + royal indigo + navy bed, zero dark0)
BS_ICE   = C("#cbc6e5")  # sunlit icy slate catchlight
BS_GR_HI = C("#929391")  # weathered grey-slate glint
BS_GR_TP = C("#797a84")  # cool blue-grey slate highlight
BS_BLUE2 = C("#5650b5")  # sunlit indigo-blue slate
BS_BLUE1 = C("#524cb1")  # mid indigo-blue slate
BS_TEAL2 = C("#5b6667")  # muted dusty slate-grey
BS_STEEL = C("#5a5b62")  # cool charcoal-slate mid
BS_LOW   = C("#4b4b52")  # shaded grey-slate
BS_TEAL0 = C("#374243")  # deep teal-slate shadow
BS_CHM   = C("#37383c")  # shingle overlap groove
BS_IND0  = C("#2e2b66")  # deep indigo slate shadow
BS_NAVY  = C("#212d42")  # deep navy-slate course shadow (L=44, NOT dark0)
BS_DEEP  = C("#201e45")  # deepest eave/valley shadow (L=33, NOT dark0)

# Cream Lime-Stucco / Plaster 2F Ramp
PL_HI     = C("#f4ddcc")
PL_BRIGHT = C("#f0d9c9")
PL_LIGHT  = C("#ecd6c6")
PL_BASE   = C("#e5d4c3")
PL_PARCH  = C("#d9d2be")
PL_MID    = C("#c8b5a8")
PL_SHD    = C("#bcaaa0")
PL_AO     = C("#ad9d94")
PL_DEEP   = C("#9a8c81")
PL_EDGE   = C("#867972")

# Dark Seasoned Oak Half-Timber & Window Sash Ramp
TM_OUT  = C("#22150c")  # crisp timber outline / drop shadow (NOT dark0)
TM_DK   = C("#312210")  # shaded oak post
TM_MID  = C("#452a17")  # mid oak beam
TM_BODY = C("#573921")  # warm oak body
TM_WARM = C("#6f4725")  # sunlit oak face
TM_HI   = C("#885a26")  # golden-oak highlight
TM_GOLD = C("#ae6930")  # sunlit bevel / sash
TM_PEG  = C("#c69250")  # joinery peg / brass hardware

# Warm Kiln-Fired Terracotta & Flemish Red 1F Brick Ramp + Pale Sand Mortar
BK_HI2  = C("#c87937")  # sunlit warm terracotta brick
BK_HI1  = C("#ba7033")  # warm orange-ochre brick
BK_GOLD = C("#ad793e")  # sandy ochre brick
BK_FIRE = C("#b85530")  # fired red-orange brick
BK_TC2  = C("#9a5d39")  # warm russet stretcher
BK_TC1  = C("#9b5d2b")  # mid terracotta brick
BK_R3   = C("#923b3a")  # Flemish red header
BK_R2   = C("#863736")  # aged red brick
BK_TC0  = C("#744c2a")  # shaded brown-red brick
BK_PLUM = C("#703f57")  # vitrified header accent
BK_SHD  = C("#5e3a1c")  # under-beam brick shadow
MRT_HI  = C("#e5d4c3")  # pale lime-sand mortar highlight
MRT_MID = C("#c8b5a8")  # warm sand mortar
MRT_SHD = C("#9a8c81")  # shaded mortar under eave

# Carved Ashlar Grey Stone & Wrought-Iron Ramp (Pillars, Railings, Chimneys)
ST_SPEC  = C("#f7fdff")  # top-left bevel specular
ST_HI    = C("#dee0dd")  # sunlit flat stone slab top
ST_LIGHT = C("#c5c7c4")  # bright stone arris
ST_FACE  = C("#a8aaa7")  # upper stone ashlar face
ST_MID   = C("#929391")  # mid grey stone
ST_WARM  = C("#8d8c84")  # warm weathered stone
ST_SHD   = C("#777579")  # shaded stone side
ST_DARK  = C("#595b58")  # deep stone bevel / plinth
ST_IRON2 = C("#797a84")  # iron highlight
ST_IRON1 = C("#5a5b62")  # iron mid
ST_IRON0 = C("#37383c")  # iron bar dark
ST_OUT   = C("#262729")  # dark stone/iron contour (NOT dark0)
SOOT0    = C("#130d06")  # chimney flue hole & deep attic hatch only (dark0)
SOOT1    = C("#1e150a")  # chimney inner flue rim (L=22 <= 50 for P9)

# Walkable 2F Terrace Mortar/Sandstone Deck & Courtyard Flagstone Ramp
DK_HI   = C("#d9d2be")
DK_TOP  = C("#c8b5a8")
DK_BASE = C("#ad9d94")
DK_MID  = C("#9a8c81")
DK_WARM = C("#8d8c84")
DK_GRV  = C("#867972")
DK_AO   = C("#776b6d")
DK_DEEP = C("#595b58")

# Crimson Velvet & Heraldic Gold Guild Banner Ramp
BN_SCARLET = C("#a40100")
BN_RED4    = C("#923b3a")
BN_RED3    = C("#8a3837")
BN_RED2    = C("#7f3433")
BN_RED1    = C("#6b2c2b")
BN_WINE    = C("#502120")
BN_BURG    = C("#5f2b45")
GD_PALE    = C("#f0df97")
GD_BRIGHT  = C("#fbc10d")
GD_WARM    = C("#c69250")
GD_BRONZE  = C("#885a26")

# Glass, Foliage, and Blossom Ramps
GL_DARK = C("#071528")
GL_NAVY = C("#201e45")
GL_MID  = C("#212d42")
GL_REFL = C("#5b6667")
GL_SHINE = C("#929491")

LF_DK   = C("#3f723e")
LF_MID  = C("#618c3b")
LF_BR1  = C("#729c44")
LF_BR2  = C("#7aa34b")
LF_HI   = C("#8bb14e")

FL_LAV2 = C("#ccc7e6")
FL_LAV1 = C("#cbc6e5")
FL_PURP = C("#5650b5")
FL_IND  = C("#524cb1")
FL_PLUM = C("#703f57")

SHD = TM_OUT


# =============================================================================
# 2. PIXEL PRIMITIVES & TEXTURE GENERATORS
# =============================================================================

def _h2(x: int, y: int, seed: int = 7) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


def new_arr(tw: int, th: int) -> np.ndarray:
    return np.zeros((th * TILE_SIZE, tw * TILE_SIZE, 4), dtype=np.uint8)


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    xa = max(0, x0)
    ya = max(0, y0)
    xb = min(a.shape[1], x1)
    yb = min(a.shape[0], y1)
    if xb > xa and yb > ya:
        a[ya:yb, xa:xb] = col


def add_wall_shadow(a: np.ndarray, col: tuple[int, int, int, int] = SHD) -> None:
    """Crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
    h, w, _ = a.shape
    orig_op = a[:, :, 3] == 255
    for y in range(h):
        for x in range(w):
            if orig_op[y, x]:
                continue
            has_left = x > 0 and orig_op[y, x - 1]
            has_top = y > 0 and orig_op[y - 1, x]
            if has_left or has_top:
                a[y, x] = col


def paint_blue_slate_shingles(
    a: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 1,
    light_mode: str = "front",
    x_phase: int = 0,
) -> None:
    """Modulo-16 horizontally seamless hand-chiseled blue-slate shingle courses.

    Course height = 4px; 3 varied shingle widths [5, 6, 5] = 16px per tile!
    Even courses start at [0, 5, 11]; odd courses offset by +3 -> [3, 8, 14],
    guaranteeing 0px seam across repeated 16px roof_mid bays while looking organic!
    """
    even_starts = ((0, 5), (5, 6), (11, 5))
    odd_starts = ((3, 5), (8, 6), (14, 5))

    for y in range(y0, y1):
        ry = y - y0
        course = ry // 4
        cy = ry % 4
        layout = even_starts if (course % 2 == 0) else odd_starts

        for x in range(x0, x1):
            xm = (x + x_phase) % 16
            # Identify which shingle in the 16px cycle owns xm
            sh_idx = 0
            local_x = 0
            sh_w = 5
            for idx, (st, sw) in enumerate(layout):
                rel = (xm - st) % 16
                if rel < sw:
                    sh_idx = idx
                    local_x = rel
                    sh_w = sw
                    break

            hv = _h2(sh_idx + (0 if x_phase == 0 else 19), course, seed)
            tone_pick = hv % 5

            # Select palette shift by 3/4 face orientation (west sunlit vs front vs east shaded)
            # Keep shingles rich cohesive indigo/blue-grey slate (reserve BS_ICE for rare glints only!)
            if light_mode == "west_sun":
                hi_c = BS_ICE if (hv % 13 == 0) else BS_GR_TP
                top_c = BS_BLUE2 if tone_pick in (0, 2, 4) else BS_GR_TP
                mid_c = BS_BLUE1 if tone_pick != 3 else BS_TEAL2
                lo_c = BS_IND0
                bed_c = BS_NAVY
            elif light_mode == "east_shade":
                hi_c = BS_TEAL2 if tone_pick == 0 else BS_STEEL
                top_c = BS_STEEL if tone_pick % 2 == 0 else BS_IND0
                mid_c = BS_IND0 if tone_pick != 2 else BS_TEAL0
                lo_c = BS_NAVY
                bed_c = BS_DEEP
            else:  # "front" canonical top-left lit blue-slate
                hi_c = BS_GR_HI if (hv % 11 == 0) else BS_GR_TP
                top_c = BS_BLUE2 if tone_pick in (0, 2, 3) else (BS_GR_TP if tone_pick == 1 else BS_BLUE1)
                mid_c = BS_BLUE1 if tone_pick in (0, 2, 4) else (BS_TEAL2 if tone_pick == 1 else BS_STEEL)
                lo_c = BS_IND0 if tone_pick != 3 else BS_TEAL0
                bed_c = BS_NAVY

            if local_x == 0:
                # Vertical joint between adjacent slate tiles
                col = bed_c if cy >= 2 else lo_c
            elif cy == 0:
                # Upper tucked edge under previous course's overhang
                col = lo_c if (local_x == sh_w - 1 or (hv & 4)) else mid_c
            elif cy == 1:
                # Sunlit chiseled slate face + subtle top-left arris
                if local_x == 1 and (hv % 3 == 0):
                    col = hi_c
                elif local_x == sh_w - 1:
                    col = mid_c
                else:
                    col = top_c
            elif cy == 2:
                # Lower shingle body with subtle weathered variation
                col = lo_c if local_x == sh_w - 1 else mid_c
            else:
                # cy == 3: Chiseled scalloped overlap shadow step
                notch = (local_x == sh_w - 1) and ((hv >> 3) % 3 == 0)
                col = bed_c if not notch else BS_DEEP
            px(a, x, y, col)


def paint_plaster_panel(
    a: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 3,
    top_ao: int = 2,
    left_ao: bool = True,
) -> None:
    """Warm medieval lime-stucco plaster with subtle trowel mottling & timber-edge AO."""
    for y in range(y0, y1):
        dy = y - y0
        for x in range(x0, x1):
            dx = x - x0
            hv = _h2(x, y, seed)
            if dy < top_ao:
                col = PL_DEEP if dy == 0 else PL_SHD
            elif left_ao and dx == 0:
                col = PL_SHD
            elif y == y1 - 1:
                col = PL_AO
            elif x == x1 - 1:
                col = PL_MID
            else:
                r = hv % 17
                if dy <= top_ao + 2 and dx <= 3 and r < 9:
                    col = PL_HI
                elif r in (0, 1):
                    col = PL_LIGHT
                elif r in (2, 3):
                    col = PL_PARCH
                elif r == 4:
                    col = PL_MID
                else:
                    col = PL_BASE
            px(a, x, y, col)


def paint_terracotta_brick(
    a: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 11,
    x_offset: int = 0,
    top_ao: int = 2,
) -> None:
    """Warm kiln-fired terracotta & Flemish red running-bond brick with pale sand mortar.

    16px horizontally seamless: 2 bricks of 7px + 1px mortar = 16px!
    Course height = 4px (3px brick + 1px pale mortar).
    """
    for y in range(y0, y1):
        ry = y - y0
        course = ry // 4
        cy = ry % 4
        stagger = 0 if (course % 2 == 0) else 4
        in_top_shd = ry < top_ao

        for x in range(x0, x1):
            xm = (x + x_offset + stagger) % 16
            brick_idx = xm // 8
            bx = xm % 8
            hv = _h2(brick_idx + course * 7, course, seed + (x // 16) * 0)

            if cy == 3 or bx == 7:
                # Lime-sand mortar joint
                if in_top_shd:
                    col = MRT_SHD
                else:
                    col = MRT_HI if (cy == 3 and bx in (1, 2) and (hv % 3 == 0)) else MRT_MID
            else:
                # Fired brick body
                pick = hv % 7
                if in_top_shd:
                    col = BK_SHD if cy == 0 else BK_TC0
                elif pick == 0:
                    col = BK_HI2 if cy == 0 else (BK_HI1 if cy == 1 else BK_TC1)
                elif pick == 1:
                    col = BK_FIRE if cy == 0 else (BK_R3 if cy == 1 else BK_R2)
                elif pick == 2:
                    col = BK_GOLD if cy == 0 else (BK_TC2 if cy == 1 else BK_TC0)
                elif pick == 3:
                    col = BK_HI1 if cy == 0 else (BK_TC1 if cy == 1 else BK_TC0)
                elif pick == 4:
                    col = BK_R3 if cy <= 1 else BK_PLUM
                else:
                    col = BK_HI2 if (cy == 0 and bx <= 2) else (BK_TC2 if cy <= 1 else BK_TC1)
            px(a, x, y, col)


# =============================================================================
# 3. BESPOKE MODULAR PARTS FOR `02_terrace_courtyard`
# =============================================================================

def build_main_slate_roof_parts() -> list[tuple[dict[str, Any], np.ndarray]]:
    """Steep blue-slate main hall roof (`l` 2x3, `mA` 1x3, `mB` 1x3, `r` 2x3)."""
    parts: list[tuple[dict[str, Any], np.ndarray]] = []

    def paint_ridge_and_eave(a: np.ndarray, x0: int, x1: int, seed: int) -> None:
        # y=0..2 stays transparent sky so 2x2 chimneys at y=0..1 project cleanly above the ridge!
        # y=3..6: Carved grey stone & slate horizontal ridge crest
        rect(a, x0, 3, x1, 4, ST_OUT)
        rect(a, x0, 4, x1, 5, ST_HI)
        rect(a, x0, 5, x1, 6, ST_MID)
        for rx in range(x0, x1):
            if rx % 6 == 0:
                px(a, rx, 4, ST_SHD)
                px(a, rx, 5, ST_DARK)
        rect(a, x0, 6, x1, 7, BS_NAVY)

        # y=7..42: Rich staggered blue-slate shingle field (9 courses * 4px = 36px)
        paint_blue_slate_shingles(a, x0, 7, x1, 43, seed=seed, light_mode="front", x_phase=(0 if seed == 1 else 8))

        # y=43..47: Overhanging slate eave drip-lip + dark oak fascia soffit
        rect(a, x0, 43, x1, 44, BS_ICE)
        for rx in range(x0, x1):
            if rx % 5 == 0:
                px(a, rx, 43, BS_GR_TP)
        rect(a, x0, 44, x1, 45, BS_BLUE1)
        rect(a, x0, 45, x1, 46, BS_DEEP)
        rect(a, x0, 46, x1, 47, TM_MID)
        rect(a, x0, 47, x1, 48, TM_OUT)

    # Left End (2x3 = 32x48): crisp dressed grey-stone gable verge coping on x=0..2
    al = new_arr(2, 3)
    paint_ridge_and_eave(al, 0, 32, seed=1)
    # Stone gable verge bargeboard along left edge (x=0..2, y=3..46)
    rect(al, 0, 3, 1, 47, ST_OUT)
    rect(al, 1, 4, 2, 45, ST_LIGHT)
    rect(al, 2, 5, 3, 45, ST_SHD)
    for ky in range(9, 43, 8):
        px(al, 1, ky, ST_DARK)
        px(al, 2, ky, BS_DEEP)
    parts.append(({"id": "tc2_roof_main_l", "role": "roof_left", "w": 2, "h": 3}, al))

    # Mid A (1x3 = 16x48)
    am_a = new_arr(1, 3)
    paint_ridge_and_eave(am_a, 0, 16, seed=1)
    parts.append(({"id": "tc2_roof_main_mA", "role": "roof_mid", "w": 1, "h": 3}, am_a))

    # Mid B (1x3 = 16x48): weathered slate + subtle moss/lichen accent
    am_b = new_arr(1, 3)
    paint_ridge_and_eave(am_b, 0, 16, seed=29)
    for mx, my in ((4, 18), (5, 18), (11, 30), (12, 30), (11, 31)):
        px(am_b, mx, my, LF_DK if my % 2 == 1 else LF_MID)
    parts.append(({"id": "tc2_roof_main_mB", "role": "roof_mid", "w": 1, "h": 3}, am_b))

    # Right End (2x3 = 32x48): shaded east stone verge coping on x=29..31
    ar = new_arr(2, 3)
    paint_ridge_and_eave(ar, 0, 32, seed=5)
    rect(ar, 29, 5, 30, 45, BS_DEEP)
    rect(ar, 30, 4, 31, 45, ST_MID)
    rect(ar, 31, 3, 32, 47, ST_OUT)
    for ky in range(9, 43, 8):
        px(ar, 30, ky, ST_DARK)
    parts.append(({"id": "tc2_roof_main_r", "role": "roof_right", "w": 2, "h": 3}, ar))

    return parts


def build_chimney_hatch_fern_parts() -> list[tuple[dict[str, Any], np.ndarray]]:
    """Roof crowns: 2x2 grey ashlar stone chimney (P9), 2x2 wooden attic hatch, 2x2 slate fern."""
    parts: list[tuple[dict[str, Any], np.ndarray]] = []

    # 1. `tc2_chimney_stone_2x2` (32x32, role=chimney_topdown, P9 compliant!)
    ch = new_arr(2, 2)
    # Center 18px wide stone stack x=7..24, y=2..28
    # Top 3/4 bevelled stone crown cap (y=2..10): bright stone rim enclosing dark soot flue well!
    rect(ch, 6, 2, 26, 11, ST_OUT)
    rect(ch, 7, 3, 25, 4, ST_SPEC)
    rect(ch, 7, 4, 25, 9, ST_HI)
    rect(ch, 7, 9, 25, 10, ST_MID)
    # Dark rectangular soot flue hole inside top cap (y=4..7, x=10..21 -> minL <= 50 in upper 12px!)
    rect(ch, 10, 4, 22, 8, SOOT1)
    rect(ch, 11, 5, 21, 8, SOOT0)
    # Necking shadow & ashlar stone courses (y=11..27)
    rect(ch, 7, 11, 25, 28, ST_OUT)
    rect(ch, 8, 11, 24, 12, ST_DARK)
    for cy in range(12, 27):
        row_i = (cy - 12) // 4
        in_joint = ((cy - 12) % 4) == 3
        for cx in range(8, 24):
            stag = 0 if (row_i % 2 == 0) else 4
            v_joint = ((cx - 8 + stag) % 8) == 7
            if in_joint or v_joint:
                col = ST_DARK if cx < 18 else ST_IRON0
            elif cx <= 10:
                col = ST_HI
            elif cx <= 17:
                col = ST_FACE if ((cx + cy) % 5 != 0) else ST_LIGHT
            elif cx <= 21:
                col = ST_MID
            else:
                col = ST_SHD
            px(ch, cx, cy, col)
    # Stepped slate flashing apron & cast shadow onto roof shingles (y=27..29)
    rect(ch, 6, 27, 26, 29, BS_DEEP)
    rect(ch, 25, 13, 27, 29, BS_DEEP)
    parts.append(({"id": "tc2_chimney_stone_2x2", "role": "chimney_topdown", "w": 2, "h": 2}, ch))

    # 2. `tc2_roof_hatch_2w` (32x32, role=crown): Propped wooden attic skylight hatch from reference!
    ht = new_arr(2, 2)
    # Placed in middle-upper region (x=5..26, y=6..23) so it sits cleanly on the slate slope
    # Outer weathered timber curb
    rect(ht, 5, 7, 27, 23, TM_OUT)
    # Hinged golden-oak plank lid propped open at top (y=7..15)
    rect(ht, 5, 6, 27, 7, TM_OUT)
    rect(ht, 6, 7, 26, 15, TM_WARM)
    rect(ht, 6, 7, 26, 8, TM_PEG)
    rect(ht, 6, 8, 26, 9, TM_GOLD)
    rect(ht, 6, 14, 26, 15, TM_MID)
    # Vertical plank seams + iron strap hinges on the wooden hatch lid
    for px_x in (10, 15, 20):
        rect(ht, px_x, 7, px_x + 1, 15, TM_DK)
    rect(ht, 8, 7, 10, 12, ST_IRON0)
    px(ht, 8, 8, ST_IRON2)
    rect(ht, 22, 7, 24, 12, ST_IRON0)
    px(ht, 22, 8, ST_IRON2)
    # Dark recessed attic opening peeking underneath the propped lid (y=15..20)
    rect(ht, 7, 15, 25, 20, SOOT1)
    rect(ht, 8, 16, 24, 20, SOOT0)
    # Wooden prop stick holding lid ajar on right side
    px(ht, 21, 16, TM_GOLD)
    px(ht, 21, 17, TM_WARM)
    px(ht, 21, 18, TM_MID)
    # Front stone/timber flashing sill (y=20..22) + roof drop shadow
    rect(ht, 6, 20, 26, 21, PL_MID)
    rect(ht, 6, 21, 26, 22, PL_DEEP)
    rect(ht, 7, 23, 28, 25, BS_DEEP)
    rect(ht, 27, 9, 29, 24, BS_DEEP)
    parts.append(({"id": "tc2_roof_hatch_2w", "role": "crown", "w": 2, "h": 2}, ht))

    # 3. `tc2_roof_fern_2w` (32x32, role=crown): Lush green fern fronds near ridge (like reference!)
    fn = new_arr(2, 2)
    fronds = [
        # Radiating fern fronds from root cluster around (14, 11)
        [(14, 11), (12, 9), (10, 7), (8, 6), (6, 5)],
        [(14, 11), (11, 11), (8, 11), (5, 12)],
        [(15, 11), (17, 9), (20, 7), (22, 6)],
        [(15, 12), (18, 13), (21, 15), (24, 17), (26, 19)],
        [(14, 13), (13, 16), (11, 19), (10, 21)],
        [(20, 17), (18, 20), (16, 23), (15, 25)],
        [(21, 17), (24, 18), (26, 20), (28, 22)],
    ]
    for stem in fronds:
        for idx, (fx, fy) in enumerate(stem):
            px(fn, fx, fy + 1, BS_DEEP)
            px(fn, fx - 1, fy, LF_DK)
            px(fn, fx + 1, fy, LF_MID)
            px(fn, fx, fy - 1, LF_BR2 if idx < len(stem) - 1 else LF_HI)
            px(fn, fx, fy, LF_HI if idx % 2 == 0 else LF_BR1)
    parts.append(({"id": "tc2_roof_fern_2w", "role": "crown", "w": 2, "h": 2}, fn))

    return parts


def build_2f_plaster_timber_parts() -> list[tuple[dict[str, Any], np.ndarray]]:
    """2F Cream Stucco & Dark Oak Half-Timber Frieze (`1x1`) and Wall (`1x2`)."""
    parts: list[tuple[dict[str, Any], np.ndarray]] = []

    # Upper 1x1 Frieze Band (`y=4`): top oak eave plate + cream plaster transom + bottom oak cross-girt
    for variant, role in (("l", "band_left"), ("mA", "band_mid"), ("mB", "band_mid"), ("r", "band_right")):
        a = new_arr(1, 1)
        paint_plaster_panel(
            a, 0, 2, 16, 13,
            seed=(13 if variant != "mB" else 41),
            top_ao=2,
            left_ao=True,
        )
        # Top dark oak eave header (y=0..1)
        rect(a, 0, 0, 16, 1, TM_OUT)
        rect(a, 0, 1, 16, 2, TM_MID)
        # Bottom horizontal oak cross-girt beam (y=13..15) where 2F banners & windows align!
        rect(a, 0, 13, 16, 14, TM_HI)
        rect(a, 0, 14, 16, 15, TM_BODY)
        rect(a, 0, 15, 16, 16, TM_OUT)

        # Vertical oak half-timber studs matching wall_plaster2f below!
        if variant == "l":
            rect(a, 0, 0, 1, 16, TM_OUT)
            rect(a, 1, 1, 2, 15, TM_WARM)
            rect(a, 2, 1, 3, 15, TM_DK)
            rect(a, 15, 1, 16, 15, TM_WARM)
            px(a, 1, 13, TM_PEG)
        elif variant == "r":
            rect(a, 0, 1, 1, 15, TM_DK)
            rect(a, 13, 1, 14, 15, TM_WARM)
            rect(a, 14, 1, 15, 15, TM_MID)
            rect(a, 15, 0, 16, 16, TM_OUT)
            px(a, 14, 13, TM_PEG)
        else:
            rect(a, 0, 1, 1, 15, TM_DK)
            rect(a, 15, 1, 16, 15, TM_WARM)
            if variant == "mB":
                # Subtle joinery peg & plaster hairline detail so mB != mA
                px(a, 2, 13, TM_PEG)
                px(a, 13, 13, TM_PEG)
                px(a, 7, 6, PL_MID)
                px(a, 8, 7, PL_SHD)
        parts.append(({"id": f"tc2_frieze_plaster_{variant}", "role": role, "w": 1, "h": 1}, a))

    # Main 2F 1x2 Cream Plaster & Vertical Oak Stud Wall (`y=5..6`)
    for variant, role in (("l", "wall_left"), ("mA", "wall_mid"), ("mB", "wall_mid"), ("r", "wall_right")):
        a = new_arr(1, 2)
        paint_plaster_panel(
            a, 0, 0, 16, 29,
            seed=(19 if variant != "mB" else 53),
            top_ao=2,
            left_ao=True,
        )
        # Bottom dark oak sill & baseboard (y=29..31) meeting terrace deck & portico roof ridge!
        rect(a, 0, 29, 16, 30, TM_WARM)
        rect(a, 0, 30, 16, 31, TM_MID)
        rect(a, 0, 31, 16, 32, TM_OUT)

        if variant == "l":
            rect(a, 0, 0, 1, 32, TM_OUT)
            rect(a, 1, 0, 2, 31, TM_WARM)
            rect(a, 2, 0, 3, 31, TM_DK)
            rect(a, 3, 2, 4, 29, PL_SHD)
            rect(a, 15, 0, 16, 31, TM_WARM)
        elif variant == "r":
            rect(a, 0, 0, 1, 31, TM_DK)
            rect(a, 13, 0, 14, 31, TM_WARM)
            rect(a, 14, 0, 15, 31, TM_MID)
            rect(a, 15, 0, 16, 32, TM_OUT)
        else:
            rect(a, 0, 0, 1, 31, TM_DK)
            rect(a, 15, 0, 16, 31, TM_WARM)
            if variant == "mB":
                # Subtle weathered stucco patch near bottom-right for mA/mB variety
                px(a, 9, 22, PL_MID)
                px(a, 10, 22, PL_SHD)
                px(a, 10, 23, PL_MID)
                px(a, 2, 29, TM_PEG)
        parts.append(({"id": f"tc2_wall_plaster2f_{variant}", "role": role, "w": 1, "h": 2}, a))

    return parts


def build_terrace_and_wrap_roof_parts() -> list[tuple[dict[str, Any], np.ndarray]]:
    """Walkable 2F terrace deck, stone/iron railings, wrap-around wing roofs, valleys & dormers."""
    parts: list[tuple[dict[str, Any], np.ndarray]] = []

    # 1. Walkable 2F Terrace Deck Floor (`tc2_deck_floor_l`, `m`, `r`, each 1x2, 100% opaque `lower`!)
    #    Calm, readable warm sandstone/taupe terrace slabs (like reference!) so railings & hero pop cleanly!
    for variant, role in (("l", "deck_edge"), ("m", "deck_fill"), ("r", "deck_edge")):
        d = new_arr(1, 2)
        for y in range(32):
            for x in range(16):
                hv = _h2(x, y, 71 if variant == "m" else 83)
                stag = 8 if ((y // 10) % 2 == 1) else 0
                is_hjoint = y in (10, 20)
                is_vjoint = ((x + stag) % 16 == 0) and (2 < y < 29)
                if y == 0:
                    col = DK_DEEP
                elif y in (1, 2):
                    col = DK_AO if y == 1 else DK_GRV
                elif y == 31:
                    col = ST_OUT
                elif is_hjoint or is_vjoint:
                    col = DK_WARM
                else:
                    r = hv % 15
                    if r == 0:
                        col = DK_TOP
                    elif r in (1, 2, 3):
                        col = DK_BASE
                    elif r == 4:
                        col = DK_WARM
                    else:
                        col = DK_MID
                px(d, x, y, col)
        parts.append(({"id": f"tc2_deck_floor_{variant}", "role": role, "w": 1, "h": 2}, d))

    # 2. `tc2_terrace_rail_3x2` (3x2 = 48x32, `upper` layer overlay!):
    #    Stepped carved grey-stone side piers (West x=0..6, East x=41..47) + South stone-pier &
    #    spiky wrought-iron balustrade (y=18..31), leaving walkable interior transparent!
    rl = new_arr(3, 2)

    def draw_stone_cap_block(a: np.ndarray, x0: int, y0: int, w_px: int, h_px: int) -> None:
        rect(a, x0, y0, x0 + w_px, y0 + h_px, ST_OUT)
        rect(a, x0 + 1, y0 + 1, x0 + w_px - 1, y0 + 2, ST_SPEC)
        rect(a, x0 + 1, y0 + 2, x0 + w_px - 1, y0 + 4, ST_HI)
        if h_px > 5:
            rect(a, x0 + 1, y0 + 4, x0 + w_px - 1, y0 + h_px - 1, ST_MID)
            rect(a, x0 + w_px - 2, y0 + 4, x0 + w_px - 1, y0 + h_px - 1, ST_SHD)

    # West & East stepped 3/4 stone side-balustrade piers (4 stepped blocks going south like reference!)
    for side_x in (0, 41):
        for step_i, sy in enumerate((0, 6, 12, 18)):
            bh = 7 if step_i < 3 else 14
            draw_stone_cap_block(rl, side_x, sy, 7, bh)
            # Chiseled horizontal joint on tall front corner pier
            if step_i == 3:
                rect(rl, side_x + 1, sy + 8, side_x + 6, sy + 9, ST_DARK)
                rect(rl, side_x + 1, sy + 9, side_x + 6, sy + 13, ST_SHD)

    # South front stone curb sill across x=6..42, y=29..31
    rect(rl, 6, 29, 42, 30, ST_LIGHT)
    rect(rl, 6, 30, 42, 31, ST_DARK)
    rect(rl, 6, 31, 42, 32, ST_OUT)

    # Twin intermediate front stone piers at x=16..21 and x=26..31 (creating a classic 3-bayguild balustrade!)
    for px0 in (16, 26):
        draw_stone_cap_block(rl, px0, 18, 6, 14)
        rect(rl, px0 + 1, 26, px0 + 5, 27, ST_DARK)
        rect(rl, px0 + 1, 27, px0 + 5, 31, ST_SHD)

    # Spiky wrought-iron fence bays between stone piers: x=7..15, x=22..25, x=32..40
    for fx0, fx1 in ((7, 16), (22, 26), (32, 41)):
        # Upper & lower horizontal iron rails
        rect(rl, fx0, 22, fx1, 23, ST_IRON1)
        rect(rl, fx0, 23, fx1, 24, ST_OUT)
        rect(rl, fx0, 27, fx1, 28, ST_IRON0)
        rect(rl, fx0, 28, fx1, 29, ST_OUT)
        # Vertical iron spear pickets every 2px (leaving 1px transparent gaps so deck floor shows through!)
        for sx in range(fx0 + 1, fx1, 2):
            px(rl, sx, 19, ST_IRON2)  # spear tip glint
            px(rl, sx, 20, ST_IRON1)
            for sy in range(21, 29):
                px(rl, sx, sy, ST_OUT if sy in (23, 28) else ST_IRON0)

    # Subtle 1px shadow cast eastward onto walkable terrace deck next to West stone pier
    for sy in range(2, 29):
        if rl[sy, 7, 3] == 0:
            px(rl, 7, sy, DK_AO)

    parts.append(({"id": "tc2_terrace_rail_3x2", "role": "crown", "w": 3, "h": 2}, rl))

    # 3. Outer Side Wing Sloping Blue-Slate Roof Skirts (`tc2_wing_outer_l` & `r`, each 1x5 = 16x80)
    #    Wraps from mid-2F wall (y=5..6) alongside 2F terrace (y=7..8) down to 1F wing front eave (y=9)!
    wl = new_arr(1, 5)
    for y in range(80):
        x_start = max(0, 14 - (y * 15) // 22) if y < 22 else 0
        for x in range(x_start, 16):
            if x == x_start:
                col = ST_OUT
            elif x == x_start + 1 and y < 75:
                col = ST_MID if (y % 6 == 0) else BS_GR_TP
            elif y >= 75:
                col = (
                    BS_ICE if y == 75 else
                    BS_BLUE1 if y == 76 else
                    BS_DEEP if y == 77 else
                    TM_MID if y == 78 else TM_OUT
                )
            else:
                hip_x = (y - 60) if y >= 60 else -1
                if x == hip_x:
                    col = BS_GR_TP
                elif x == hip_x + 1:
                    col = BS_IND0
                else:
                    cy = (y + (0 if x < hip_x else 1)) % 4
                    hv = _h2(x // 4, y // 4, 101)
                    if x >= 14 and 32 <= y < 64:
                        col = BS_DEEP if x == 15 else BS_NAVY
                    elif cy == 3 or (x % 5 == 0 and y < 64):
                        col = BS_NAVY
                    elif cy == 1 and (hv % 7 == 0):
                        col = BS_GR_HI
                    elif x > hip_x and y >= 64:
                        col = BS_BLUE1 if cy != 0 else BS_IND0
                    else:
                        col = BS_BLUE2 if (hv % 2 == 0) else BS_BLUE1
            px(wl, x, y, col)
    parts.append(({"id": "tc2_wing_outer_l", "role": "roof_left", "w": 1, "h": 5}, wl))

    wr = new_arr(1, 5)
    for y in range(80):
        x_end = min(16, 2 + (y * 15) // 22) if y < 22 else 16
        for x in range(0, x_end):
            if x == x_end - 1:
                col = ST_OUT
            elif x == x_end - 2 and y < 75:
                col = BS_STEEL if (y % 6 != 0) else BS_NAVY
            elif y >= 75:
                col = (
                    BS_GR_TP if y == 75 else
                    BS_BLUE1 if y == 76 else
                    BS_DEEP if y == 77 else
                    TM_MID if y == 78 else TM_OUT
                )
            else:
                hip_x = 15 - (y - 60) if y >= 60 else 99
                if x == hip_x:
                    col = BS_STEEL
                elif x == hip_x - 1:
                    col = BS_NAVY
                else:
                    cy = y % 4
                    hv = _h2(x // 4, y // 4, 103)
                    if x <= 1 and 32 <= y < 64:
                        col = BS_DEEP if x == 0 else BS_NAVY
                    elif cy == 3 or (x % 5 == 0 and y < 64):
                        col = BS_DEEP
                    elif x < hip_x and y >= 64:
                        col = BS_BLUE1 if cy != 0 else BS_IND0
                    else:
                        col = BS_IND0 if (hv % 2 == 0) else BS_TEAL0
            px(wr, x, y, col)
    parts.append(({"id": "tc2_wing_outer_r", "role": "roof_right", "w": 1, "h": 5}, wr))

    # 4. Transverse Recessed Portico / Courtyard Blue-Slate Roof (`y=7`: `l`, `mA`, `mB`, each 1x1)
    for variant, role, seed in (("l", "porch_left", 61), ("mA", "porch_mid", 63), ("mB", "porch_mid", 67)):
        pr = new_arr(1, 1)
        rect(pr, 0, 0, 16, 1, ST_MID)
        rect(pr, 0, 1, 16, 2, BS_NAVY)
        paint_blue_slate_shingles(pr, 0, 2, 16, 12, seed=seed, light_mode="front", x_phase=(0 if variant != "mB" else 8))
        rect(pr, 0, 12, 16, 13, BS_ICE)
        rect(pr, 0, 13, 16, 14, BS_BLUE1)
        rect(pr, 0, 14, 16, 15, TM_MID)
        rect(pr, 0, 15, 16, 16, TM_OUT)
        if variant == "l":
            rect(pr, 0, 0, 1, 16, ST_OUT)
            rect(pr, 1, 1, 2, 14, BS_GR_TP)
        parts.append(({"id": f"tc2_portico_roof_{variant}", "role": role, "w": 1, "h": 1}, pr))

    # 5. Inner Valley + Forward Hip Blue-Slate Roof (`tc2_valley_hip_l` & `r`, each 1x3 = 16x48)
    vl = new_arr(1, 3)
    paint_blue_slate_shingles(vl, 0, 2, 16, 48, seed=73, light_mode="east_shade")
    rect(vl, 0, 0, 16, 1, ST_MID)
    rect(vl, 0, 1, 16, 2, BS_NAVY)
    pr_ref = new_arr(1, 1)
    rect(pr_ref, 0, 0, 16, 1, ST_MID)
    rect(pr_ref, 0, 1, 16, 2, BS_NAVY)
    paint_blue_slate_shingles(pr_ref, 0, 2, 16, 12, seed=63, light_mode="front")
    rect(pr_ref, 0, 12, 16, 13, BS_ICE)
    rect(pr_ref, 0, 13, 16, 14, BS_BLUE1)
    rect(pr_ref, 0, 14, 16, 15, TM_MID)
    rect(pr_ref, 0, 15, 16, 16, TM_OUT)
    for y in range(16):
        for x in range(16):
            if x > y:
                vl[y, x] = pr_ref[y, x]
            elif x == y:
                vl[y, x] = BS_DEEP  # dark recessed inner roof valley!
            elif x == y - 1:
                vl[y, x] = BS_NAVY
    for y in range(16, 46):
        px(vl, 14, y, BS_DEEP)
        px(vl, 15, y, ST_OUT)
    eave_front = new_arr(1, 1)
    paint_blue_slate_shingles(eave_front, 0, 0, 16, 11, seed=79, light_mode="front")
    rect(eave_front, 0, 11, 16, 12, BS_ICE)
    rect(eave_front, 0, 12, 16, 13, BS_BLUE1)
    rect(eave_front, 0, 13, 16, 14, BS_DEEP)
    rect(eave_front, 0, 14, 16, 15, TM_MID)
    rect(eave_front, 0, 15, 16, 16, TM_OUT)
    for y in range(32, 48):
        ly = y - 32
        for x in range(16):
            if x < ly:
                vl[y, x] = eave_front[ly, x]
            elif x == ly:
                vl[y, x] = TM_OUT if ly >= 14 else BS_STEEL
            elif ly >= 14:
                vl[y, x] = TM_MID if ly == 14 else TM_OUT
    parts.append(({"id": "tc2_valley_hip_l", "role": "porch_left", "w": 1, "h": 3}, vl))

    # Right Inner Valley + Forward Hip (`tc2_valley_hip_r`, 1x3 = 16x48): SUNLIT west-facing inner wing slope!
    vr = new_arr(1, 3)
    paint_blue_slate_shingles(vr, 0, 2, 16, 48, seed=77, light_mode="west_sun")
    rect(vr, 0, 0, 16, 1, ST_MID)
    rect(vr, 0, 1, 16, 2, BS_NAVY)
    for y in range(16):
        for x in range(16):
            inv_x = 15 - x
            if inv_x > y:
                vr[y, x] = pr_ref[y, x]
            elif inv_x == y:
                vr[y, x] = BS_DEEP  # dark recessed inner valley crease!
            elif inv_x == y - 1:
                vr[y, x] = BS_IND0
    for y in range(16, 46):
        px(vr, 0, y, ST_OUT)
        px(vr, 1, y, BS_BLUE2 if y % 4 != 3 else BS_IND0)
    for y in range(32, 48):
        ly = y - 32
        for x in range(16):
            inv_x = 15 - x
            if inv_x < ly:
                vr[y, x] = eave_front[ly, x]
            elif inv_x == ly:
                vr[y, x] = TM_OUT if ly >= 14 else BS_GR_TP
            elif ly >= 14:
                vr[y, x] = TM_MID if ly == 14 else TM_OUT
    parts.append(({"id": "tc2_valley_hip_r", "role": "porch_right", "w": 1, "h": 3}, vr))

    # 6. Front Wing Blue-Slate Eave (`tc2_wing_eave_m`, 1x1) & Triangular Slate Dormer (`tc2_wing_eave_dormer`, 1x1)
    em = new_arr(1, 1)
    paint_blue_slate_shingles(em, 0, 0, 16, 11, seed=79, light_mode="front")
    rect(em, 0, 11, 16, 12, BS_ICE)
    for rx in range(0, 16, 5):
        px(em, rx, 11, BS_GR_TP)
    rect(em, 0, 12, 16, 13, BS_BLUE1)
    rect(em, 0, 13, 16, 14, BS_DEEP)
    rect(em, 0, 14, 16, 15, TM_MID)
    rect(em, 0, 15, 16, 16, TM_OUT)
    parts.append(({"id": "tc2_wing_eave_m", "role": "porch_mid", "w": 1, "h": 1}, em))

    # Triangular Slate Eave Dormer (`1x1` = 16x16, matching the twin pointed eave dormers per wing in reference!)
    ed = em.copy()
    # Peak at (7..8, y=1), widening 1px per row down to (1..14, y=8), timber louver triangle inside!
    for dy in range(1, 12):
        half = min(6, dy - 1)
        lx = 7 - half
        rx = 8 + half
        if dy <= 8:
            # Left sunlit slate verge & right shaded slate verge
            px(ed, max(0, lx - 1), dy, BS_DEEP)
            px(ed, lx, dy, ST_HI if dy <= 4 else BS_ICE)
            if lx + 1 <= 7:
                px(ed, lx + 1, dy, BS_GR_TP)
            px(ed, rx, dy, BS_IND0)
            px(ed, min(15, rx + 1), dy, BS_DEEP)
            if rx - 1 >= 8:
                px(ed, rx - 1, dy, BS_NAVY)
        # Inner triangular timber/cream gable face with dark attic louver slits (dy=4..11)
        if dy >= 4:
            in_l = max(3, lx + 2)
            in_r = min(12, rx - 2)
            for gx in range(in_l, in_r + 1):
                if gx == in_l or gx == in_r:
                    col = TM_WARM if gx == in_l else TM_DK
                elif dy == 11:
                    col = TM_MID
                elif dy in (6, 8, 10):
                    col = TM_OUT  # dark horizontal attic vent slit
                else:
                    col = PL_BASE if gx <= 7 else PL_MID
                px(ed, gx, dy, col)
    # Dormer finial cap at apex
    px(ed, 7, 0, ST_HI)
    px(ed, 8, 0, ST_MID)
    parts.append(({"id": "tc2_wing_eave_dormer", "role": "porch_mid", "w": 1, "h": 1}, ed))

    return parts


def build_1f_brick_timber_and_courtyard_parts() -> list[tuple[dict[str, Any], np.ndarray]]:
    """1F diagonal half-timber brick frieze, grounded warm brick walls, stone portico piers & courtyard."""
    parts: list[tuple[dict[str, Any], np.ndarray]] = []

    # 1. 1F Diagonal Half-Timber Cross-Braced Brick Frieze (`l`, `mA`, `mB`, `r`, each 1x1)
    #    Deep eave-shaded infill + alternating `╲╱` (`mA`) and `╱╲` (`mB`) oak truss bracing!
    for variant, role in (("l", "band_left"), ("mA", "band_mid"), ("mB", "band_mid"), ("r", "band_right")):
        a = new_arr(1, 1)
        paint_terracotta_brick(a, 0, 1, 16, 13, seed=(11 if variant != "mB" else 37), top_ao=7)
        rect(a, 0, 0, 16, 1, TM_OUT)
        rect(a, 0, 1, 16, 2, TM_MID)
        rect(a, 0, 13, 16, 14, TM_HI)
        rect(a, 0, 14, 16, 15, TM_BODY)
        rect(a, 0, 15, 16, 16, TM_OUT)

        invert_a = variant == "mB"
        for dy in range(2, 13):
            t = (dy - 2) if not invert_a else (10 - (dy - 2))
            lx = 2 + t // 2
            rx = 13 - t // 2
            px(a, lx, dy, TM_WARM)
            px(a, lx + 1, dy, TM_DK)
            px(a, rx, dy, TM_BODY)
            px(a, rx - 1, dy, TM_HI if dy < 7 else TM_WARM)

        if variant == "l":
            rect(a, 0, 0, 1, 16, TM_OUT)
            rect(a, 1, 1, 2, 15, TM_WARM)
            rect(a, 2, 1, 3, 15, TM_DK)
            rect(a, 15, 1, 16, 15, TM_WARM)
        elif variant == "r":
            rect(a, 0, 1, 1, 15, TM_DK)
            rect(a, 13, 1, 14, 15, TM_WARM)
            rect(a, 14, 1, 15, 15, TM_MID)
            rect(a, 15, 0, 16, 16, TM_OUT)
        else:
            rect(a, 0, 1, 1, 15, TM_DK)
            rect(a, 15, 1, 16, 15, TM_WARM)

        parts.append(({"id": f"tc2_frieze_brick_{variant}", "role": role, "w": 1, "h": 1}, a))

    # 2. 1F Grounded Warm Terracotta-Red Brick & Timber-Post Wall (`l`, `mA`, `mB`, `r`, each 1x2, grounded=True)
    for variant, role in (("l", "wall_left"), ("mA", "wall_mid"), ("mB", "wall_mid"), ("r", "wall_right")):
        a = new_arr(1, 2)
        paint_terracotta_brick(
            a, 0, 0, 16, 28,
            seed=(23 if variant != "mB" else 59),
            x_offset=(0 if variant != "mB" else 8),
            top_ao=2,
        )
        # Grounded dark cut-stone & oak plinth base (y=28..31 -> mean bottom 2px L ~ 42 < 95 for P8!)
        rect(a, 0, 28, 16, 29, TM_WARM)
        rect(a, 0, 29, 16, 30, ST_MID)
        rect(a, 0, 30, 16, 31, ST_DARK)
        rect(a, 0, 31, 16, 32, ST_OUT)
        for jx in (5, 12):
            px(a, jx, 29, ST_DARK)
            px(a, jx, 30, ST_IRON0)

        if variant == "l":
            rect(a, 0, 0, 1, 32, TM_OUT)
            rect(a, 1, 0, 2, 29, TM_WARM)
            rect(a, 2, 0, 3, 29, TM_DK)
            rect(a, 15, 0, 16, 29, TM_WARM)
        elif variant == "r":
            rect(a, 0, 0, 1, 29, TM_DK)
            rect(a, 13, 0, 14, 29, TM_WARM)
            rect(a, 14, 0, 15, 29, TM_MID)
            rect(a, 15, 0, 16, 32, TM_OUT)
        else:
            rect(a, 0, 0, 1, 29, TM_DK)
            rect(a, 15, 0, 16, 29, TM_WARM)

        parts.append(({
            "id": f"tc2_wall_brick1f_{variant}",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, a))

    # 3. `tc2_portico_pier_1x2` (1x2 = 16x32, role=prop_addon, upper overlay!):
    #    Massive 3/4 Carved Grey-Stone Entrance Portico Pillar / Buttress Pedestal from reference!
    pp = new_arr(1, 2)
    # Leave x=0 and x=15 (plus y=0) transparent so both 16x16 sub-cells stay cleanly in `upper`!
    # Wide 3/4 sunlit flat bevelled stone top slab (y=1..9, x=1..14)
    rect(pp, 1, 1, 15, 10, ST_OUT)
    rect(pp, 2, 2, 14, 3, ST_SPEC)
    rect(pp, 2, 3, 14, 7, ST_HI)
    rect(pp, 2, 7, 14, 8, ST_LIGHT)
    # Moulded cornice front edge & deep throat shadow (y=8..11)
    rect(pp, 2, 8, 14, 9, ST_MID)
    rect(pp, 2, 9, 14, 10, ST_DARK)
    rect(pp, 2, 10, 14, 11, ST_OUT)
    # Heavy weathered grey ashlar shaft (y=11..26, x=2..13)
    rect(pp, 2, 11, 14, 27, ST_OUT)
    rect(pp, 3, 11, 13, 12, ST_SHD)
    for sy in range(12, 27):
        for sx in range(3, 13):
            if sy in (17, 22):
                col = ST_DARK if sx < 10 else ST_IRON0
            elif sx == 3:
                col = ST_LIGHT
            elif sx <= 7:
                col = ST_FACE if ((sx + sy) % 5 != 0) else ST_HI
            elif sx <= 10:
                col = ST_MID
            else:
                col = ST_SHD
            px(pp, sx, sy, col)
    # Projecting stepped stone plinth base (y=27..31, x=1..14)
    rect(pp, 1, 27, 15, 32, ST_OUT)
    rect(pp, 2, 27, 14, 28, ST_LIGHT)
    rect(pp, 2, 28, 14, 30, ST_MID)
    rect(pp, 2, 30, 14, 31, ST_DARK)
    px(pp, 7, 29, ST_DARK)
    px(pp, 7, 30, ST_IRON0)
    parts.append(({"id": "tc2_portico_pier_1x2", "role": "prop_addon", "w": 1, "h": 2}, pp))

    # 4. Walkable Portico & Courtyard Flagstone Pavement (`tc2_courtyard_floor_mA`, `mB`, each 1x1)
    for variant, seed in (("mA", 91), ("mB", 97)):
        cf = new_arr(1, 1)
        for y in range(16):
            for x in range(16):
                hv = _h2(x, y, seed)
                joint = (y == 8) or (y == 0 and x % 2 == 0) or ((x + (8 if y >= 8 else 0)) % 16 == 0)
                if joint:
                    col = DK_MID
                elif hv % 13 == 0:
                    col = PL_BASE
                elif hv % 7 == 1:
                    col = DK_HI
                elif hv % 6 == 2:
                    col = DK_BASE
                else:
                    col = DK_TOP
                px(cf, x, y, col)
        if variant == "mB":
            # Natural warm stepping-stone accent in courtyard pavement (inspired by reference!)
            for sy in range(4, 12):
                for sx in range(3, 13):
                    d = ((sx - 7.5) / 5.0) ** 2 + ((sy - 7.5) / 3.8) ** 2
                    if d <= 1.0:
                        px(cf, sx, sy, DK_GRV if d > 0.72 else (PL_PARCH if sy < 7 else DK_BASE))
        parts.append(({"id": f"tc2_courtyard_floor_{variant}", "role": "deck_fill", "w": 1, "h": 1}, cf))

    # 5. Stone-Pier & Wrought-Iron Courtyard Fence (`tc2_courtyard_fence_1x2`, 1x2, role=crown)
    #    Encloses the west edge of `house_02`'s ground courtyard while keeping `lower` paving intact!
    fc = new_arr(1, 2)
    # Stepped west stone wall/pier along x=0..6, leaving x=7..15 transparent over courtyard paving
    for step_y, sh in ((0, 10), (10, 10), (20, 12)):
        rect(fc, 0, step_y, 7, step_y + sh, ST_OUT)
        rect(fc, 1, step_y + 1, 6, step_y + 2, ST_SPEC)
        rect(fc, 1, step_y + 2, 6, step_y + 4, ST_HI)
        rect(fc, 1, step_y + 4, 6, step_y + sh - 1, ST_MID)
        rect(fc, 5, step_y + 4, 6, step_y + sh - 1, ST_SHD)
    # Short return of spiky wrought-iron courtyard fence at south corner (x=7..14, y=21..31)
    rect(fc, 7, 24, 15, 25, ST_IRON1)
    rect(fc, 7, 29, 15, 30, ST_IRON0)
    rect(fc, 7, 30, 15, 32, ST_OUT)
    for sx in (8, 10, 12, 14):
        px(fc, sx, 21, ST_IRON2)
        for sy in range(22, 30):
            px(fc, sx, sy, ST_IRON0)
    parts.append(({"id": "tc2_courtyard_fence_1x2", "role": "crown", "w": 1, "h": 2}, fc))

    return parts


def build_banners_windows_and_vines() -> list[tuple[dict[str, Any], np.ndarray]]:
    """Crimson & gold heraldic guild banners, custom arched timber windows, flowerbox & climbing vines."""
    parts: list[tuple[dict[str, Any], np.ndarray]] = []

    def make_banner(emblem_mode: str) -> np.ndarray:
        b = new_arr(1, 2)
        # Iron crossbar rod at y=1..2 (x=1..14) with golden end finials
        rect(b, 1, 1, 15, 2, ST_IRON2)
        rect(b, 1, 2, 15, 3, ST_OUT)
        px(b, 1, 1, GD_BRIGHT)
        px(b, 14, 1, GD_BRIGHT)
        px(b, 4, 0, ST_IRON0)
        px(b, 11, 0, ST_IRON0)

        # Crimson velvet cloth (x=2..13, y=3..26)
        for y in range(3, 27):
            for x in range(2, 14):
                if x in (2, 13) or y == 3:
                    col = BN_WINE if (x == 13 or y == 3) else BN_RED1
                elif x in (3, 12) or y in (4, 25):
                    # Woven gold bullion border frame
                    col = GD_BRIGHT if (x == 3 or y == 4) else GD_WARM
                else:
                    # Rich shaded crimson velvet field
                    if x <= 6 and y <= 14:
                        col = BN_SCARLET if ((x + y) % 3 != 0) else BN_RED4
                    elif x >= 10 or y >= 21:
                        col = BN_RED1 if x == 11 else BN_RED2
                    else:
                        col = BN_RED3
                px(b, x, y, col)

        # Ornate symmetrical gold filigree heraldry inside x=5..10, y=6..23!
        if emblem_mode == "guild_cross":
            # Central vertical & horizontal heraldic cross + knotwork diamond & scroll corners (like reference!)
            for y in range(6, 24):
                px(b, 7, y, GD_BRIGHT)
                px(b, 8, y, GD_WARM)
            for x in range(5, 11):
                px(b, x, 13, GD_BRIGHT)
                px(b, x, 14, GD_WARM)
            # Center diamond & pale-gold jewel
            for dx, dy in ((-2, 0), (2, 0), (0, -3), (0, 3), (-1, -2), (1, -2), (-1, 2), (1, 2)):
                px(b, 7 + dx, 13 + dy, GD_BRIGHT)
                px(b, 8 + dx, 14 + dy, GD_WARM)
            rect(b, 7, 13, 9, 15, GD_PALE)
            # Upper & lower scroll flourishes
            for sy in (7, 21):
                px(b, 5, sy, GD_BRIGHT)
                px(b, 6, sy + 1, GD_WARM)
                px(b, 10, sy, GD_BRIGHT)
                px(b, 9, sy + 1, GD_WARM)
            for sy in (10, 18):
                px(b, 5, sy, GD_WARM)
                px(b, 10, sy, GD_WARM)
        else:
            # Merchant guild compass / scales & crown crest
            rect(b, 6, 7, 10, 8, GD_PALE)
            px(b, 5, 8, GD_BRIGHT)
            px(b, 10, 8, GD_BRIGHT)
            for y in range(8, 22):
                px(b, 7, y, GD_BRIGHT)
                px(b, 8, y, GD_WARM)
            # Scales crossbar & twin pans
            rect(b, 5, 12, 11, 13, GD_BRIGHT)
            for sx in (5, 10):
                px(b, sx, 14, GD_WARM)
                px(b, sx, 15, GD_BRIGHT)
                px(b, sx, 16, GD_PALE)
            rect(b, 6, 21, 10, 23, GD_BRIGHT)

        # Golden bullion fringe tassels at bottom (y=27..29, x=2..13)
        for x in range(2, 14):
            px(b, x, 27, GD_BRIGHT if x % 2 == 0 else GD_WARM)
            px(b, x, 28, GD_WARM if x % 2 == 0 else GD_BRONZE)
            if x % 2 == 0:
                px(b, x, 29, GD_BRIGHT)

        add_wall_shadow(b, SHD)
        return b

    parts.append(({"id": "tc2_banner_guild_1x2", "role": "prop_addon", "w": 1, "h": 2}, make_banner("guild_cross")))
    parts.append(({"id": "tc2_banner_crest_alt_1x2", "role": "prop_addon", "w": 1, "h": 2}, make_banner("merchant_scales")))

    # 2. Custom Arched Multi-Pane Golden-Oak Guild Windows (`1x2`, `2x2`, and `2x2` + Purple Flowerbox!)
    #    Matches the exact arched golden-timber multi-pane windows of the reference guildhall!
    def draw_arched_guild_window(
        a: np.ndarray,
        x0: int,
        y0: int,
        w_px: int,
        h_px: int,
        *,
        purple_flowerbox: bool = False,
    ) -> None:
        cx = x0 + (w_px - 1) / 2.0
        arch_r = w_px / 2.0
        arch_cy = y0 + 5

        for y in range(y0, y0 + h_px):
            for x in range(x0, x0 + w_px):
                if y < arch_cy:
                    dist = (((x - cx) / arch_r) ** 2 + ((y - arch_cy) / 5.2) ** 2) ** 0.5
                    if dist > 1.05:
                        continue
                    is_outer = dist > 0.86
                    is_frame = 0.70 < dist <= 0.86
                else:
                    is_outer = x in (x0, x0 + w_px - 1) or y == y0 + h_px - 1
                    is_frame = x in (x0 + 1, x0 + w_px - 2) or y == y0 + h_px - 2

                if is_outer:
                    px(a, x, y, TM_OUT)
                elif is_frame:
                    px(a, x, y, TM_GOLD if (x < cx or y < arch_cy) else TM_WARM)
                else:
                    # Interior glass + golden-oak mullions matching reference!
                    rel_y = y - y0
                    mid_x1 = int(round(cx))
                    if rel_y in (6, 12) or x == mid_x1 or (w_px >= 18 and x in (x0 + 5, x0 + w_px - 6)):
                        px(a, x, y, TM_GOLD if rel_y == 6 else TM_HI)
                    else:
                        # Deep slate-navy glass with subtle daylight reflection
                        if (x + y) % 7 == 0 and rel_y < 12:
                            px(a, x, y, GL_SHINE)
                        elif rel_y < 11:
                            px(a, x, y, GL_NAVY if x > cx else GL_MID)
                        else:
                            px(a, x, y, GL_DARK)

        if not purple_flowerbox:
            # Crisp projecting timber/stone sill at bottom
            sy = y0 + h_px
            rect(a, x0 - 1, sy - 1, x0 + w_px + 1, sy, TM_PEG)
            rect(a, x0 - 1, sy, x0 + w_px + 1, sy + 1, TM_MID)
            rect(a, x0, sy + 1, x0 + w_px, sy + 2, TM_OUT)
        else:
            # Lush cascading green foliage + purple/lavender flowerbox (matching reference!)
            by = y0 + h_px - 2
            # Wooden planter trough underneath blossoms
            rect(a, x0, by + 3, x0 + w_px, by + 7, TM_OUT)
            rect(a, x0 + 1, by + 4, x0 + w_px - 1, by + 6, TM_WARM)
            # Cascading foliage & purple flower clusters
            for fy in range(by - 2, by + 6):
                for fx in range(x0 - 2, x0 + w_px + 2):
                    hv = _h2(fx, fy, 131)
                    edge_dist = max(0, x0 - fx, fx - (x0 + w_px - 1))
                    if fy >= by + 3 and edge_dist == 0 and (hv % 3 != 0):
                        continue  # let wooden box peek through slightly
                    if edge_dist > 1 and fy < by:
                        continue
                    if fy >= by + 4 and (hv % 2 == 0):
                        continue  # organic trailing vine leaves
                    r = hv % 9
                    if fy <= by + 2 and r in (0, 1):
                        col = FL_LAV2 if r == 0 else FL_LAV1
                    elif fy <= by + 2 and r in (2, 3, 4):
                        col = FL_PURP if r != 4 else FL_IND
                    elif fy <= by + 2 and r == 5:
                        col = FL_PLUM
                    elif r in (6, 7):
                        col = LF_HI if fy < by + 1 else LF_BR2
                    else:
                        col = LF_MID if fy < by + 2 else LF_DK
                    px(a, fx, fy, col)

    # 1w Arched Guild Window (`tc2_win_guild_arch_1w`, 1x2 = 16x32)
    w1 = new_arr(1, 2)
    draw_arched_guild_window(w1, 2, 5, 12, 20, purple_flowerbox=False)
    add_wall_shadow(w1, SHD)
    parts.append(({"id": "tc2_win_guild_arch_1w", "role": "window", "w": 1, "h": 2}, w1))

    # 2w Central Arched Guild Window (`tc2_win_guild_arch_2w`, 2x2 = 32x32)
    w2 = new_arr(2, 2)
    draw_arched_guild_window(w2, 6, 4, 20, 21, purple_flowerbox=False)
    add_wall_shadow(w2, SHD)
    parts.append(({"id": "tc2_win_guild_arch_2w", "role": "window", "w": 2, "h": 2}, w2))

    # 2w Arched Guild Window + Purple Blossom Flowerbox (`tc2_win_guild_flower_2w`, 2x2 = 32x32)
    wf = new_arr(2, 2)
    draw_arched_guild_window(wf, 6, 3, 20, 19, purple_flowerbox=True)
    add_wall_shadow(wf, SHD)
    parts.append(({"id": "tc2_win_guild_flower_2w", "role": "window", "w": 2, "h": 2}, wf))

    # 3. Climbing Woody Vines & Leafy Clusters + Blooming White/Gold Ground Shrubs (`2x2` and `1x2`)
    def populate_climbing_vines(a: np.ndarray, tw: int, seed: int) -> None:
        w_px = tw * 16
        # Blooming white/gold ground flower border at bottom (y=26..31) matching reference!
        for y in range(26, 32):
            for x in range(1, w_px - 1):
                hv = _h2(x, y, seed + 5)
                if y == 26 and (hv % 3 == 0):
                    continue
                if y == 31:
                    px(a, x, y, LF_DK)
                elif hv % 8 == 0 and y <= 29:
                    px(a, x, y, ST_SPEC)     # crisp white blossom petal
                elif hv % 8 == 1 and y <= 29:
                    px(a, x, y, GD_BRIGHT)   # warm golden flower center
                elif hv % 4 == 0:
                    px(a, x, y, LF_HI)
                elif hv % 3 == 0:
                    px(a, x, y, LF_BR1)
                else:
                    px(a, x, y, LF_MID if y < 30 else LF_DK)

        # Twisting woody vine stems ascending each 16px bay + layered leaf clusters (y=2..27)
        for bay in range(tw):
            bx0 = bay * 16
            for y in range(2, 28):
                # Sinusoidal woody vine tendrils
                sx1 = bx0 + 5 + int(round(2.2 * np.sin((y + bay * 5) * 0.38)))
                sx2 = bx0 + 11 + int(round(2.0 * np.cos((y + bay * 3) * 0.33)))
                if y >= 5:
                    px(a, sx1, y, TM_WARM if y % 2 == 0 else TM_BODY)
                    px(a, sx1 + 1, y, TM_DK)
                if y >= 3:
                    px(a, sx2, y, TM_HI if y % 3 == 0 else TM_WARM)

                # Organic leaf clusters around stems
                for lx in range(bx0 + 2, bx0 + 14):
                    hv = _h2(lx, y, seed + bay * 17)
                    near = min(abs(lx - sx1), abs(lx - sx2))
                    density = 3 if y > 14 else (4 if y > 7 else 6)
                    if near <= 2 and (hv % density <= 1):
                        col = LF_HI if (hv % 5 == 0) else (LF_BR2 if (hv % 3 == 0) else (LF_MID if near == 1 else LF_DK))
                        px(a, lx, y, col)
                        if y + 1 < 28 and a[y + 1, lx, 3] == 0:
                            px(a, lx, y + 1, SHD)

    v2 = new_arr(2, 2)
    populate_climbing_vines(v2, 2, seed=201)
    parts.append(({"id": "tc2_vine_climb_2x2", "role": "prop_addon", "w": 2, "h": 2}, v2))

    v1 = new_arr(1, 2)
    populate_climbing_vines(v1, 1, seed=223)
    parts.append(({"id": "tc2_vine_climb_1x2", "role": "prop_addon", "w": 1, "h": 2}, v1))

    return parts


# =============================================================================
# 4. HOUSE RECIPES (2-LAYER RPG MAKER ARCHITECTURE, ZERO OVERLAP)
# =============================================================================

def build_2_house_recipes() -> list[BuildingRecipe]:
    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # House 01: `house_01_twin_terrace_guild` (14w x 13h)
    # Grand U-shaped blue-slate guildhall with twin walkable 2F roof terraces,
    # 2F terrace doors, 4 hanging crimson/gold guild banners, recessed stone-pillar
    # portico, triangular slate eave dormers, roof hatch/fern, and climbing vines!
    # -------------------------------------------------------------------------
    stamps_01: list[dict[str, Any]] = [
        # 1) Main Steep Blue-Slate Hall Roof (x=1..12, y=1..3) + Twin Stone Chimneys + Hatch + Fern
        {
            "macro": "ridge_span",
            "x": 1, "y": 1, "w": 12,
            "left": "tc2_roof_main_l",
            "mids": [
                "tc2_roof_main_mA", "tc2_roof_main_mB", "tc2_roof_main_mA", "tc2_roof_main_mB",
                "tc2_roof_main_mA", "tc2_roof_main_mB", "tc2_roof_main_mA", "tc2_roof_main_mB",
            ],
            "right": "tc2_roof_main_r",
        },
        {"part": "tc2_chimney_stone_2x2", "x": 2, "y": 0},
        {"part": "tc2_chimney_stone_2x2", "x": 9, "y": 0},
        {"part": "tc2_roof_hatch_2w", "x": 5, "y": 2},
        {"part": "tc2_roof_fern_2w", "x": 11, "y": 1},

        # 2) 2F Cream Plaster & Dark Oak Half-Timber Frieze (y=4) + Main Wall (y=5..6) across x=1..12
        {
            "macro": "band_span",
            "x": 1, "y": 4, "w": 12,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {
            "macro": "wall_span",
            "x": 1, "y": 5, "w": 12,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        # 2F Overlays (100% non-overlapping across x=1..12!):
        #   x=1..2: Left 2F Balcony Door | x=3..4: Purple Flowerbox Win | x=5: Banner |
        #   x=6..7: Central Arched Win   | x=8: Banner | x=9..10: Purple Flowerbox Win | x=11..12: Right 2F Balcony Door
        {"part": "cavity_double_2x2", "x": 1, "y": 5},
        {"part": "tc2_win_guild_flower_2w", "x": 3, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 4},
        {"part": "tc2_win_guild_arch_2w", "x": 6, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 4},
        {"part": "tc2_win_guild_flower_2w", "x": 9, "y": 5},
        {"part": "cavity_double_2x2", "x": 11, "y": 5},

        # 3) Outer Wrap-Around Blue-Slate Wing Roof Skirts (x=0 & x=13, y=5..9)
        {"part": "tc2_wing_outer_l", "x": 0, "y": 5},
        {"part": "tc2_wing_outer_r", "x": 13, "y": 5},

        # 4) Twin Walkable 2F Roof Terrace Decks (x=1..3 & x=10..12, y=7..8):
        #    `lower` = opaque deck floor, `upper` = transparent stone-pier & wrought-iron balustrade!
        {"part": "tc2_deck_floor_l", "x": 1, "y": 7},
        {"part": "tc2_deck_floor_m", "x": 2, "y": 7},
        {"part": "tc2_deck_floor_r", "x": 3, "y": 7},
        {"part": "tc2_terrace_rail_3x2", "x": 1, "y": 7},

        {"part": "tc2_deck_floor_l", "x": 10, "y": 7},
        {"part": "tc2_deck_floor_m", "x": 11, "y": 7},
        {"part": "tc2_deck_floor_r", "x": 12, "y": 7},
        {"part": "tc2_terrace_rail_3x2", "x": 10, "y": 7},

        # 5) Central Transverse Portico Roof (x=5..8, y=7) + Inner Hip/Valleys (x=4 & x=9, y=7..9)
        {"part": "tc2_valley_hip_l", "x": 4, "y": 7},
        {"part": "tc2_portico_roof_mA", "x": 5, "y": 7},
        {"part": "tc2_portico_roof_mB", "x": 6, "y": 7},
        {"part": "tc2_portico_roof_mA", "x": 7, "y": 7},
        {"part": "tc2_portico_roof_mB", "x": 8, "y": 7},
        {"part": "tc2_valley_hip_r", "x": 9, "y": 7},

        # 6) Wing Front Blue-Slate Eaves with Twin Triangular Slate Dormers (x=1..3 & x=10..12, y=9)
        {"part": "tc2_wing_eave_dormer", "x": 1, "y": 9},
        {"part": "tc2_wing_eave_m", "x": 2, "y": 9},
        {"part": "tc2_wing_eave_dormer", "x": 3, "y": 9},

        {"part": "tc2_wing_eave_dormer", "x": 10, "y": 9},
        {"part": "tc2_wing_eave_m", "x": 11, "y": 9},
        {"part": "tc2_wing_eave_dormer", "x": 12, "y": 9},

        # 7) Recessed Central 1F Portico Back Wall (x=5..8, y=8..10) + Banners + Heavy Stone Pillars + Courtyard Paving!
        {
            "macro": "band_span",
            "x": 5, "y": 8, "w": 4,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 9, "w": 4,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        # Walkable paved stone portico floor (x=5..8, y=11..12)
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 11},
        {"part": "tc2_courtyard_floor_mB", "x": 6, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 7, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 12},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 12},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 12},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 12},

        # Portico Upper Overlays: 1F Crimson/Gold Banners (y=8..9) + Stone Pillars (y=10..11) + Recessed Double Door (x=6..7, y=9..10)
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 8},
        {"part": "tc2_portico_pier_1x2", "x": 5, "y": 10},
        {"part": "cavity_double_2x2", "x": 6, "y": 9},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 8},
        {"part": "tc2_portico_pier_1x2", "x": 8, "y": 10},

        # 8) Twin Forward-Projecting 1F Brick & Half-Timber Wings (x=0..4 & x=9..13, y=10..12)
        {
            "macro": "band_span",
            "x": 0, "y": 10, "w": 5,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 11, "w": 5,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 0, "y": 11},
        {"part": "tc2_vine_climb_2x2", "x": 1, "y": 11},
        {"part": "tc2_vine_climb_1x2", "x": 3, "y": 11},
        {"part": "tc2_win_guild_arch_1w", "x": 4, "y": 11},

        {
            "macro": "band_span",
            "x": 9, "y": 10, "w": 5,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 9, "y": 11, "w": 5,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 9, "y": 11},
        {"part": "tc2_vine_climb_1x2", "x": 10, "y": 11},
        {"part": "tc2_vine_climb_2x2", "x": 11, "y": 11},
        {"part": "tc2_win_guild_arch_1w", "x": 13, "y": 11},
    ]

    door_events_01 = (
        DoorEventSpec(
            x=6, y=9, w=2, h=2,
            cavity_part="cavity_double_2x2",
            door_strip="door_tavern_double_strip",
            door_closed_part="door_tavern_double_f0",
        ),
        DoorEventSpec(
            x=1, y=5, w=2, h=2,
            cavity_part="cavity_double_2x2",
            door_strip="door_tavern_double_strip",
            door_closed_part="door_tavern_double_f0",
        ),
        DoorEventSpec(
            x=11, y=5, w=2, h=2,
            cavity_part="cavity_double_2x2",
            door_strip="door_tavern_double_strip",
            door_closed_part="door_tavern_double_f0",
        ),
    )

    recipes.append(BuildingRecipe(
        id="house_01_twin_terrace_guild",
        name="쌍둥이 2층 옥상 테라스 · U자 배너 대길드관 (14×13)",
        style="beodeul_guild_terrace",
        archetype="courtyard_u",
        mood="guild_crimson_banner",
        width=14,
        height=13,
        stamps=tuple(stamps_01),
        door_events=door_events_01,
        door={"dx": 6, "dy": 10, "w": 2, "h": 1},
        tags=("02_terrace_courtyard", "layered-2l", "courtyard_u", "walkable-terrace", "guildhall"),
        params={"w": 14, "h": 13, "terraces": 2, "banners": 4, "doors": 3},
    ))

    # -------------------------------------------------------------------------
    # House 02: `house_02_side_terrace_manor` (10w x 13h)
    # Asymmetric L-shaped merchant manor with 1 right-side walkable 2F roof terrace,
    # 2F oak balcony door, hanging banners, and fenced ground courtyard entrance!
    # -------------------------------------------------------------------------
    stamps_02: list[dict[str, Any]] = [
        # 1) Main Steep Blue-Slate Roof across x=0..8 (9w) + Stone Chimney + Roof Hatch
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 9,
            "left": "tc2_roof_main_l",
            "mids": [
                "tc2_roof_main_mA", "tc2_roof_main_mB", "tc2_roof_main_mA",
                "tc2_roof_main_mB", "tc2_roof_main_mA",
            ],
            "right": "tc2_roof_main_r",
        },
        {"part": "tc2_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "tc2_roof_hatch_2w", "x": 5, "y": 2},

        # 2) 2F Cream Plaster & Dark Oak Frieze + Wall across x=0..8
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 9,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 9,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        # 2F Overlays (ZERO overlap):
        #   x=1..2: Warm lit flowerbox window | x=3: Crimson/Gold Banner | x=4..5: Arched Guild Window |
        #   x=6: Lit Lantern | x=7: Right-Side 2F Terrace Oak Access Door!
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 3, "y": 4},
        {"part": "tc2_win_guild_arch_2w", "x": 4, "y": 5},
        {"part": "addon_lantern_lit", "x": 6, "y": 5},
        {"part": "cavity_single_1x2", "x": 7, "y": 5},

        # 3) Left Recessed Ground Courtyard Entrance (x=0..4, y=7..12)
        {"part": "tc2_portico_roof_l", "x": 0, "y": 7},
        {"part": "tc2_portico_roof_mA", "x": 1, "y": 7},
        {"part": "tc2_portico_roof_mB", "x": 2, "y": 7},
        {"part": "tc2_portico_roof_mA", "x": 3, "y": 7},
        {"part": "tc2_portico_roof_mB", "x": 4, "y": 7},
        {
            "macro": "band_span",
            "x": 0, "y": 8, "w": 5,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 5,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        # Walkable Flagstone Ground Courtyard (x=0..4, y=11..12) + West Courtyard Fence!
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 1, "y": 11},
        {"part": "tc2_courtyard_floor_mB", "x": 2, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 3, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 11},
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 12},
        {"part": "tc2_courtyard_floor_mA", "x": 1, "y": 12},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 12},
        {"part": "tc2_courtyard_floor_mB", "x": 3, "y": 12},
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 12},
        {"part": "tc2_courtyard_fence_1x2", "x": 0, "y": 11},

        # Courtyard Entrance Overlays: Banner (x=1,y=8..9) + Stone Pillar (x=1,y=10..11) + Arched Door (x=2..3,y=9..10) + Lantern (x=4,y=9..10)
        {"part": "tc2_banner_crest_alt_1x2", "x": 1, "y": 8},
        {"part": "tc2_portico_pier_1x2", "x": 1, "y": 10},
        {"part": "cavity_arch_2x2", "x": 2, "y": 9},
        {"part": "addon_lantern_lit", "x": 4, "y": 9},

        # 4) Right-Side Walkable 2F Roof Terrace + Forward-Projecting Merchant Wing (x=5..9, y=5..12)
        {"part": "tc2_valley_hip_r", "x": 5, "y": 7},
        {"part": "tc2_deck_floor_l", "x": 6, "y": 7},
        {"part": "tc2_deck_floor_m", "x": 7, "y": 7},
        {"part": "tc2_deck_floor_r", "x": 8, "y": 7},
        {"part": "tc2_terrace_rail_3x2", "x": 6, "y": 7},
        {"part": "tc2_wing_outer_r", "x": 9, "y": 5},

        {"part": "tc2_wing_eave_dormer", "x": 6, "y": 9},
        {"part": "tc2_wing_eave_m", "x": 7, "y": 9},
        {"part": "tc2_wing_eave_dormer", "x": 8, "y": 9},

        {
            "macro": "band_span",
            "x": 5, "y": 10, "w": 5,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 11, "w": 5,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 5, "y": 11},
        {"part": "tc2_vine_climb_2x2", "x": 6, "y": 11},
        {"part": "tc2_vine_climb_1x2", "x": 8, "y": 11},
        {"part": "tc2_win_guild_arch_1w", "x": 9, "y": 11},
    ]

    door_events_02 = (
        DoorEventSpec(
            x=2, y=9, w=2, h=2,
            cavity_part="cavity_arch_2x2",
            door_strip="door_arch_iron_strip",
            door_closed_part="door_arch_iron_f0",
        ),
        DoorEventSpec(
            x=7, y=5, w=1, h=2,
            cavity_part="cavity_single_1x2",
            door_strip="door_oak_single_strip",
            door_closed_part="door_oak_single_f0",
        ),
    )

    recipes.append(BuildingRecipe(
        id="house_02_side_terrace_manor",
        name="우측 옥상 테라스 · 중정 입구 상인 저택 (10×13)",
        style="beodeul_guild_terrace",
        archetype="asymmetric_tower_l",
        mood="merchant_courtyard_warm",
        width=10,
        height=13,
        stamps=tuple(stamps_02),
        door_events=door_events_02,
        door={"dx": 2, "dy": 10, "w": 2, "h": 1},
        tags=("02_terrace_courtyard", "layered-2l", "side-terrace", "courtyard-entrance", "merchant-manor"),
        params={"w": 10, "h": 13, "terraces": 1, "banners": 2, "doors": 2},
    ))

    return recipes


# =============================================================================
# 5. SCENE, ANIMATED GIF & 2X QA SHOWCASE RENDERERS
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
    hero_offset_px: tuple[int, int] = (0, 22),
) -> Image.Image:
    """Render assembled building onto tiled Beodeul grass with 24x32 hero at courtyard threshold."""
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


def build_anim_house_01_gif(
    comp_01: CompiledLayeredBuilding,
    compiler: LayeredBuildingCompiler,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    """2x nearest-neighbor animated door GIF of `house_01_twin_terrace_guild` with 24x32 hero."""
    devs = comp_01.recipe.door_events
    strips = [compiler.load_door_strip(d.door_strip) for d in devs]

    # Smooth 4-frame ping-pong swing across the central 1F portico door + twin 2F terrace doors
    main_seq = [0, 1, 2, 3, 3, 2, 1, 0]
    terrace_seq = [0, 0, 1, 2, 3, 2, 1, 0]
    durations = [520, 140, 140, 440, 380, 140, 140, 420]
    frames_rgb: list[Image.Image] = []

    for step_idx in range(len(main_seq)):
        bldg_frame = comp_01.cavity_image.copy()
        for di, dev in enumerate(devs):
            fi = main_seq[step_idx] if di == 0 else terrace_seq[step_idx]
            fw = dev.w * TILE_SIZE
            fh = dev.h * TILE_SIZE
            door_frame = strips[di].crop((fi * fw, 0, (fi + 1) * fw, fh))
            bldg_frame.alpha_composite(door_frame, (dev.x * TILE_SIZE, dev.y * TILE_SIZE))

        scene_1x = render_house_on_grass(
            bldg_frame,
            devs[0],
            grass_tile,
            hero_im,
            pad_x=1,
            pad_top=1,
            pad_bot=2,
            hero_offset_px=(0, 24),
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
    comp_01: CompiledLayeredBuilding,
    parts: list[tuple[dict[str, Any], np.ndarray]],
    out_path: Path,
) -> None:
    """2x zoomed visual QA showcase of both houses + key terrace/banner/pillar/roof parts + 2-layer split."""
    zoom = 2
    bg_col = (24, 27, 34, 255)
    card_bg = (34, 39, 48, 255)
    checker_a = (48, 53, 64, 255)
    checker_b = (40, 44, 54, 255)
    font_title = _load_font(16)
    font_sub = _load_font(12)
    font_sm = _load_font(10)

    h1_2x = scale_nn(house_scenes_1x[0][2], zoom)
    h2_2x = scale_nn(house_scenes_1x[1][2], zoom)

    canvas_w = 1360
    canvas_h = max(h1_2x.height, h2_2x.height) + 470
    sheet = Image.new("RGBA", (canvas_w, canvas_h), bg_col)
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (20, 14),
        "ARCHETYPE PACK 02: 02_terrace_courtyard | 2F Walkable Roof Terraces, Recessed Pillar Portico & Guild Banners (2x QA, pv=0, av=0)",
        fill=(244, 221, 204, 255),
        font=font_title,
    )

    # Top Row: Both assembled houses at 2x nearest-neighbor on Beodeul grass + 24x32 hero
    top_y = 46
    top_h = max(h1_2x.height, h2_2x.height) + 48
    c1_w = 720
    c2_w = canvas_w - c1_w - 56

    draw.rounded_rectangle([20, top_y, 20 + c1_w, top_y + top_h], radius=8, fill=card_bg, outline=(78, 88, 104, 255))
    draw.text((32, top_y + 8), "1. house_01_twin_terrace_guild (14w x 13h U-Shaped Guildhall, 2x)", fill=(235, 240, 246, 255), font=font_sub)
    sheet.alpha_composite(h1_2x, (20 + (c1_w - h1_2x.width) // 2, top_y + 34))

    x2 = 36 + c1_w
    draw.rounded_rectangle([x2, top_y, x2 + c2_w, top_y + top_h], radius=8, fill=card_bg, outline=(78, 88, 104, 255))
    draw.text((x2 + 12, top_y + 8), "2. house_02_side_terrace_manor (10w x 13h Asymmetric Manor, 2x)", fill=(235, 240, 246, 255), font=font_sub)
    sheet.alpha_composite(h2_2x, (x2 + (c2_w - h2_2x.width) // 2, top_y + 34))

    # Bottom Section: Featured Modular Parts (2x) + 1x Lower/Upper 2-Layer Split Verification
    bot_y = top_y + top_h + 16
    bot_h = canvas_h - bot_y - 18
    part_map = {p["id"]: Image.fromarray(arr, mode="RGBA") for p, arr in parts}

    featured = [
        ("tc2_terrace_rail_3x2", "terrace_rail_3x2"),
        ("tc2_deck_floor_m", "deck_floor"),
        ("tc2_banner_guild_1x2", "banner_guild"),
        ("tc2_banner_crest_alt_1x2", "banner_alt"),
        ("tc2_portico_pier_1x2", "portico_pier"),
        ("tc2_win_guild_flower_2w", "win_flower_2w"),
        ("tc2_win_guild_arch_2w", "win_arch_2w"),
        ("tc2_win_guild_arch_1w", "win_arch_1w"),
        ("tc2_roof_hatch_2w", "roof_hatch"),
        ("tc2_chimney_stone_2x2", "chimney_2x2"),
        ("tc2_wing_eave_dormer", "eave_dormer"),
        ("tc2_valley_hip_l", "valley_hip_l"),
        ("tc2_valley_hip_r", "valley_hip_r"),
        ("tc2_vine_climb_2x2", "vine_2x2"),
    ]

    parts_panel_w = 796
    draw.rounded_rectangle([20, bot_y, 20 + parts_panel_w, bot_y + bot_h], radius=8, fill=card_bg, outline=(78, 88, 104, 255))
    draw.text((32, bot_y + 8), "Signature Modular Parts Showcase (2x Nearest-Neighbor on Checkerboard)", fill=(240, 223, 151, 255), font=font_sub)

    cols = 7
    cell_w = (parts_panel_w - 24) // cols
    cell_h = (bot_h - 44) // 2
    for idx, (pid, lbl) in enumerate(featured):
        gx = idx % cols
        gy = idx // cols
        px0 = 32 + gx * cell_w
        py0 = bot_y + 34 + gy * cell_h
        bw = cell_w - 8
        bh = cell_h - 8
        for cy in range(0, bh - 18, 10):
            for cx in range(0, bw, 10):
                cc = checker_a if ((cx // 10 + cy // 10) % 2 == 0) else checker_b
                draw.rectangle([px0 + cx, py0 + 18 + cy, min(px0 + bw, px0 + cx + 10), min(py0 + bh, py0 + 18 + cy + 10)], fill=cc)
        draw.rectangle([px0, py0 + 18, px0 + bw, py0 + bh], outline=(62, 68, 82, 255))
        draw.text((px0 + 2, py0 + 2), lbl, fill=(212, 218, 228, 255), font=font_sm)
        pim = scale_nn(part_map[pid], 2)
        if pim.width > bw - 6 or pim.height > bh - 22:
            pim = part_map[pid]
        ix = px0 + (bw - pim.width) // 2
        iy = py0 + 18 + (bh - 18 - pim.height) // 2
        sheet.alpha_composite(pim, (ix, iy))

    # Right Bottom Card: True 2-Layer Split (`lower` intact roof/walls/terrace floor vs `upper` overlays)
    sp_x = 36 + parts_panel_w
    sp_w = canvas_w - sp_x - 20
    draw.rounded_rectangle([sp_x, bot_y, sp_x + sp_w, bot_y + bot_h], radius=8, fill=card_bg, outline=(78, 88, 104, 255))
    draw.text((sp_x + 12, bot_y + 8), "2-Layer Split (house_01: Lower vs Upper, 1x)", fill=(203, 198, 229, 255), font=font_sub)

    lo_im = comp_01.lower_image
    up_im = comp_01.upper_image
    half_w = (sp_w - 30) // 2
    for side_i, (sim, slbl) in enumerate(((lo_im, "LOWER (intact deck/walls)"), (up_im, "UPPER (transparent overlays)"))):
        sx0 = sp_x + 12 + side_i * (half_w + 6)
        sy0 = bot_y + 34
        sbh = bot_h - 44
        for cy in range(0, sbh - 18, 10):
            for cx in range(0, half_w, 10):
                cc = checker_a if ((cx // 10 + cy // 10) % 2 == 0) else checker_b
                draw.rectangle([sx0 + cx, sy0 + 18 + cy, min(sx0 + half_w, sx0 + cx + 10), min(sy0 + sbh, sy0 + 18 + cy + 10)], fill=cc)
        draw.rectangle([sx0, sy0 + 18, sx0 + half_w, sy0 + sbh], outline=(62, 68, 82, 255))
        draw.text((sx0 + 2, sy0 + 2), slbl, fill=(212, 218, 228, 255), font=font_sm)
        ix = sx0 + (half_w - sim.width) // 2
        iy = sy0 + 18 + (sbh - 18 - sim.height) // 2
        sheet.alpha_composite(sim, (ix, iy))

    sheet.save(out_path)


# =============================================================================
# 6. MAIN EXECUTION & STRICT QUALITY GATES
# =============================================================================

def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    all_parts: list[tuple[dict[str, Any], np.ndarray]] = []
    all_parts.extend(build_main_slate_roof_parts())
    all_parts.extend(build_chimney_hatch_fern_parts())
    all_parts.extend(build_2f_plaster_timber_parts())
    all_parts.extend(build_terrace_and_wrap_roof_parts())
    all_parts.extend(build_1f_brick_timber_and_courtyard_parts())
    all_parts.extend(build_banners_windows_and_vines())

    must_be_opaque = {
        "tc2_frieze_plaster_l", "tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB", "tc2_frieze_plaster_r",
        "tc2_wall_plaster2f_l", "tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_r",
        "tc2_deck_floor_l", "tc2_deck_floor_m", "tc2_deck_floor_r",
        "tc2_portico_roof_l", "tc2_portico_roof_mA", "tc2_portico_roof_mB",
        "tc2_valley_hip_l", "tc2_valley_hip_r",
        "tc2_wing_eave_m", "tc2_wing_eave_dormer",
        "tc2_frieze_brick_l", "tc2_frieze_brick_mA", "tc2_frieze_brick_mB", "tc2_frieze_brick_r",
        "tc2_wall_brick1f_l", "tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB", "tc2_wall_brick1f_r",
        "tc2_courtyard_floor_mA", "tc2_courtyard_floor_mB",
    }

    # Ensure every 16x16 cell of upper overlays has >=1 transparent pixel so `lower` floor/wall stays intact!
    must_keep_transparent_per_cell = {
        "tc2_terrace_rail_3x2",
        "tc2_portico_pier_1x2",
        "tc2_courtyard_fence_1x2",
        "tc2_banner_guild_1x2",
        "tc2_banner_crest_alt_1x2",
        "tc2_win_guild_arch_1w",
        "tc2_win_guild_arch_2w",
        "tc2_win_guild_flower_2w",
        "tc2_vine_climb_2x2",
        "tc2_vine_climb_1x2",
    }

    pv_errors = 0
    part_entries: list[dict[str, Any]] = []
    print(f"=== Validating {len(all_parts)} `02_terrace_courtyard` Modular Parts ===")
    for pdef, arr in all_parts:
        pid = pdef["id"]
        fname = f"{pid}.png"
        fpath = PARTS_DIR / fname
        Image.fromarray(arr, mode="RGBA").save(fpath)

        if pid in must_be_opaque:
            assert (arr[:, :, 3] == 255).all(), f"{pid} MUST be 100% opaque!"

        if pid in must_keep_transparent_per_cell:
            th, tw = arr.shape[0] // 16, arr.shape[1] // 16
            for ry in range(th):
                for rx in range(tw):
                    sub = arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3]
                    assert not (sub == 255).all(), f"{pid} cell ({rx},{ry}) became 100% opaque and would overwrite lower!"

        rep = verify_part_image(fpath, PALETTE, max_interior_dark0_ratio=0.28)
        role_errs = verify_part_role_rules({**pdef, "file": fname}, fpath, PALETTE)
        pv_errors += rep.palette_violations + rep.alpha_violations + rep.pure_black_pixels
        if not rep.ok or role_errs:
            raise AssertionError(f"Part {pid} failed gates: rep={rep.errors}, role={role_errs}")

        print(
            f"  [OK] {fname:30s} {rep.width:2d}x{rep.height:2d}  "
            f"cols={rep.unique_colors:2d}  pv={rep.palette_violations}  av={rep.alpha_violations}  "
            f"dark0={rep.interior_dark0_ratio:.3f}"
        )
        part_entries.append({**pdef, "file": fname})

    kit_path = OUT_ROOT / "kit.json"
    kit_doc = {
        "id": "02_terrace_courtyard",
        "name": "2층 옥상 테라스 · U자 배너 길드관",
        "partsDir": "parts",
        "parts": part_entries,
    }
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    compiler = LayeredBuildingCompiler(kit_path)
    compiler.parts_v2_dir = PARTS_V2_DIR
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = PARTS_V2_DIR / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_2_house_recipes()
    overlap_errors = 0
    house_manifest_list: list[dict[str, Any]] = []
    house_scenes_1x: list[tuple[str, str, Image.Image]] = []
    comp_map: dict[str, CompiledLayeredBuilding] = {}

    print("\n=== Compiling 2 Distinct 2-Layer RPG Maker Terrace/Courtyard Houses ===")
    for rec in recipes:
        o_errs = compiler.verify_no_opening_overlap(rec)
        overlap_errors += len(o_errs)
        if o_errs:
            raise AssertionError(f"Overlap errors in {rec.id}: {o_errs}")

        comp = compiler.compile_recipe(rec, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{rec.id}: pixel_diff_vs_flat={comp.pixel_diff_vs_flat} != 0"

        tmp_check = OUT_ROOT / f"_tmp_{rec.id}.png"
        comp.closed_door_image.save(tmp_check)
        brep = verify_part_image(tmp_check, PALETTE, max_interior_dark0_ratio=0.28)
        tmp_check.unlink(missing_ok=True)
        pv_errors += brep.palette_violations + brep.alpha_violations + brep.pure_black_pixels
        if not brep.ok:
            raise AssertionError(f"Compiled building {rec.id} failed palette/dark0 check: {brep.errors}")

        hero_off = (0, 24) if rec.id == "house_01_twin_terrace_guild" else (2, 22)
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
        scene_1x.save(out_house_png)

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
            "doorEvents": [
                {
                    "x": d.x,
                    "y": d.y,
                    "w": d.w,
                    "h": d.h,
                    "cavityPart": d.cavity_part,
                    "doorStrip": d.door_strip,
                    "doorClosedPart": d.door_closed_part,
                }
                for d in rec.door_events
            ],
        })
        print(
            f"  [OK] {rec.id:30s} ({rec.width:2d}x{rec.height:2d} tiles)  "
            f"lo={comp.lower_only_cells:3d}  up={comp.upper_only_cells:2d}  dual={comp.dual_layer_cells:2d}  "
            f"comp_fb={comp.fallback_composite_cells}  diff={comp.pixel_diff_vs_flat}  dark0={brep.interior_dark0_ratio:.4f}"
        )

    gif_path = OUT_ROOT / "anim_house_01.gif"
    build_anim_house_01_gif(comp_map["house_01_twin_terrace_guild"], compiler, grass_tile, hero_im, gif_path)

    qa_path = OUT_ROOT / "qa_showcase.png"
    build_qa_showcase(house_scenes_1x, comp_map["house_01_twin_terrace_guild"], all_parts, qa_path)

    manifest = {
        "slug": "02_terrace_courtyard",
        "title": "2층 옥상 테라스 · U자 배너 길드관",
        "partsCount": len(all_parts),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "overlapErrors": overlap_errors,
        "houses": house_manifest_list,
    }
    manifest_path = OUT_ROOT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("\n=== Manifest Summary ===")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
