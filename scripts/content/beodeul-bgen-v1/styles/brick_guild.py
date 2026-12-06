#!/usr/bin/env python3
"""Style Pack 1: `brick_guild` (붉은 적벽돌 · 슬레이트 지붕 상인/길드 하우스).

Authors 20 modular 16px-grid architectural parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0, #000000=0px,
interior_dark0_ratio <= 0.28) and compiles 4 distinct 2-layer RPG-Maker house archetypes
plus an animated 4-frame door GIF and 3x/2x visual QA contact sheets:

  1. Flemish Red-Brick 2F/3F Walls (`bg_wall_brick2f_l`, `mA`, `mB`, `r`)
     - True staggered Flemish bond (9px stretcher + 1px lime-taupe mortar + 5px glazed header + 1px mortar = 16px seamless!)
     - Distinct weathered kiln/lime-efflorescence `mB` variation, dressed cream-limestone corner quoins on `l`/`r`.
  2. Rusticated Dark-Slate 1F Stone Walls (`bg_wall_slate1f_l`, `mA`, `mB`, `r`)
     - Beveled pillowed dark blue-slate blocks + grounded heavy cut-stone water-table plinth at bottom.
  3. Molded Brick/Limestone Corbel Stringcourse Band (`bg_band_l`, `m`, `r`)
  4. Deep Charcoal-Slate Hip Roof + Guild Dormer + Hanseatic Stepped Gable + Twin-Flue Brick Chimney
     - `bg_roof_l` (2x3), `bg_roof_mA` (1x3), `bg_roof_mB` (1x3 dormer), `bg_roof_r` (2x3)
     - `bg_stepped_gable_4w` (4x3 stepped Flemish brick gable with compass-keystoned attic oculus & hoist beam)
     - `bg_chimney_2x2` (2x2 3/4 twin-flue red-brick chimney with limestone crown & soot flue wells, P9 compliant)
  5. 3 Custom Style-Specific Modular Windows (1px drop shadow, transparent background)
     - `bg_win_arch_lit_2w` (2x2 polychrome brick-voussoir arched lit guild window)
     - `bg_win_balcony_2w` (2x2 wrought-iron Juliette balcony French guild window)
     - `bg_win_merchant_1w` (1x2 arched brick merchant daytime window)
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
OUT_ROOT = REPO / "tiledata" / "beodeul-city" / "bgen-v1" / "modular_styles" / "brick_guild"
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
PAL_DOC = json.loads(PAL_PATH.read_text(encoding="utf-8"))
ALLOWED_RGB: set[tuple[int, int, int]] = set(PALETTE.allowed_rgb)


def C(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert rgb in ALLOWED_RGB, f"Color {hx} not in locked beodeul-city palette!"
    return (*rgb, 255)


TR = (0, 0, 0, 0)

# -----------------------------------------------------------------------------
# Locked Palette Ramps for `brick_guild`
# -----------------------------------------------------------------------------
# Flemish Red & Terracotta Kiln Brick Ramp (warm crimson + terracotta + vitrified plum header)
BR_HI2 = C("#ad793e")  # sunlit terracotta catchlight
BR_HI1 = C("#b85530")  # warm fired orange-red highlight
BR_LIME = C("#aa8a7e")  # warm rose-lime arris highlight
BR_R4 = C("#923b3a")   # bright Flemish crimson
BR_R3 = C("#8a3837")   # mid Flemish red
BR_R2 = C("#863736")   # deep Flemish red
BR_R1 = C("#7f3433")   # aged crimson
BR_R0 = C("#793130")   # shaded brick lower edge
BR_TC2 = C("#9a5d39")  # warm terracotta stretcher
BR_TC1 = C("#9b5d2b")  # warm russet brick
BR_TC0 = C("#744c2a")  # weathered brown-red brick
BR_HDR = C("#703f57")  # vitrified Flemish blue-plum header
BR_HDR2 = C("#6b3356")  # glazed dark header
BR_SHD = C("#6b2c2b")  # warm brick shadow / recessed bed
BR_DEEP = C("#5f2b45")  # deep eave / return shadow (L~52, zero dark0!)
BR_DARK = C("#502120")  # darkest brick corner accent (L~41, zero dark0!)

# Subtle Warm Lime-Sand Mortar (cohesive mid-value so ZERO harsh grid!)
MRT_WARM = C("#867972")
MRT_LIGHT = C("#9a8c81")
MRT_SHD = C("#776b6d")

# Dressed Cream-Limestone Quoin / Stringcourse / Coping Ramp
LM_HI = C("#f4ddcc")
LM_TOP = C("#ebd5c5")
LM_FACE = C("#e5d4c3")
LM_MID = C("#c8b5a8")
LM_LOW = C("#bcaaa0")
LM_MRT = C("#ad9d94")
LM_SHD = C("#9a8c81")
LM_EDGE = C("#867972")

# Deep Charcoal-Navy Slate Roof & 1F Rusticated Dark-Slate Stone Ramp
SL_GLINT = C("#929391")
SL_HI = C("#797a84")
SL_TOP = C("#777579")
SL_MID = C("#5b6667")
SL_FACE = C("#5a5b62")
SL_WARM = C("#595b58")
SL_LOW = C("#4b4b52")
SL_CHM = C("#3c3e3c")
SL_GROOVE = C("#37383c")
SL_NAVY = C("#212d42")
SL_DEEP = C("#262729")
SL_TEAL = C("#374243")
SL_MOSS = C("#3f723e")

# Timber / Window Sash / Shutters / Candlelight / Glass / Iron
W0 = C("#22150c")
W1 = C("#312210")
W2 = C("#452a17")
W3 = C("#573921")
W4 = C("#6f4725")
W5 = C("#885a26")
W6 = C("#ae6930")
W7 = C("#c69250")

SH_GR0 = C("#3f723e")  # Flemish heritage green shutter dark
SH_GR1 = C("#618c3b")  # Flemish heritage green shutter mid
SH_GR2 = C("#729c44")  # Flemish heritage green shutter highlight

G0 = C("#071528")
G1 = C("#201e45")
G2 = C("#212d42")
G3 = C("#374243")
G4 = C("#5b6667")
G5 = C("#929491")

L0 = C("#9b5d2b")
L1 = C("#ba7033")
L2 = C("#c69250")
L3 = C("#f0df97")
L4 = C("#fbc10d")

I0 = C("#262729")
I1 = C("#37383c")
I2 = C("#5a5b62")
I3 = C("#797a84")

SHD = C("#22150c")     # Crisp 1px overlay wall drop shadow
SOOT0 = C("#1e150a")   # Deep chimney flue soot (L=22.1 <= 50 for P9!)


def _h2(x: int, y: int, seed: int = 1) -> int:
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


# =============================================================================
# 1. FLEMISH RED-BRICK WALL SHADER & PARTS (`bg_wall_brick2f_l`, `mA`, `mB`, `r`)
# =============================================================================

def flemish_brick_px(
    x: int,
    y: int,
    *,
    weathered: bool = False,
    eave_shadow: bool = True,
    shade_bias: int = 0,
) -> tuple[int, int, int, int]:
    """Authentic 16px-seamless Flemish bond (9px stretcher + 1px mortar + 5px header + 1px mortar = 16px).

    Even courses (`c % 2 == 0`):
      - `xm = 0..8`  (9px stretcher, center=4)
      - `xm = 9`     (1px vertical mortar)
      - `xm = 10..14`(5px header, center=12)
      - `xm = 15`    (1px vertical mortar)
    Odd courses (`c % 2 == 1`):
      - `xm = 8..15` + `xm = 0` (9px wrap-around stretcher, center=12 — shared tone across `15|0` seam!)
      - `xm = 1`     (1px vertical mortar)
      - `xm = 2..6`  (5px header, center=4)
      - `xm = 7`     (1px vertical mortar)
    """
    course = y // 4
    ry = y % 4
    xm = x % 16

    if course % 2 == 0:
        is_v_mortar = xm in (9, 15)
        is_header = 10 <= xm <= 14
        is_wrap_brick = False
        b_pos = xm if xm <= 8 else (xm - 10)
        brick_idx = 0 if xm <= 8 else 1
    else:
        is_v_mortar = xm in (1, 7)
        is_header = 2 <= xm <= 6
        is_wrap_brick = (xm >= 8) or (xm == 0)
        b_pos = (xm - 2) if is_header else ((xm - 8) if xm >= 8 else 8)
        brick_idx = 1 if is_header else 0

    # Keep wrap-around bricks (`is_wrap_brick` or `xm <= 1` / `xm >= 14`) deterministic across mA/mB
    # so mA|mB and mB|mA have ZERO vertical seam!
    local_weathered = weathered and (not is_wrap_brick) and (2 <= xm <= 13)
    seed = 313 if (local_weathered and brick_idx == 1) else 107
    hv = _h2(brick_idx + (17 if local_weathered else 0), course, seed)

    # Shaded right return (e.g., 3/4 side of chimney or gable step)
    if shade_bias < 0:
        if ry == 3 or is_v_mortar:
            return BR_DARK
        return BR_SHD if (hv % 2 == 0) else BR_DEEP

    # Subtle 2px top under-eave / under-stringcourse shadow
    if eave_shadow and y == 0:
        return BR_DEEP if (ry == 3 or is_v_mortar) else BR_SHD
    if eave_shadow and y == 1:
        return BR_SHD if is_v_mortar else (BR_R0 if not is_header else BR_HDR2)

    # Horizontal mortar bed (`ry == 3`) — soft warm lime-taupe & recessed rose-umber (ZERO black lines!)
    if ry == 3:
        if local_weathered and ((course == 2 and xm <= 8) or (course == 5 and xm >= 7)):
            # Staggered aged lime-efflorescence mortar ticks on mB (avoids center blob!)
            return MRT_LIGHT if ((xm + course) % 2 == 0) else MRT_WARM
        if (xm + course * 3) % 5 == 0:
            return MRT_WARM
        if (xm + course) % 4 == 0:
            return MRT_SHD
        return BR_SHD

    # Vertical mortar joint (`1px`)
    if is_v_mortar:
        if local_weathered and course in (2, 5):
            return MRT_LIGHT if ry == 1 else MRT_WARM
        return MRT_WARM if (ry == 0 and (course % 2 == 0)) else (MRT_SHD if ry == 1 else BR_SHD)

    # Distinct weathered spalled/kiln-pale bricks on mB (`2..13`), staggered left/right across courses!
    if local_weathered:
        # Course 1 header (left `xm=2..6`) & Course 4 header (right `xm=10..13`): warm weathered ochre-clay brick
        if (course == 1 and is_header) or (course == 4 and is_header):
            if ry == 0:
                return BR_LIME if b_pos < 2 else BR_HI2
            if ry == 1:
                return BR_HI2 if (b_pos % 2 == 0) else BR_TC2
            return BR_TC1
        # Course 3 & Course 6..7: deeper rain-aged russet & kiln-plum courses
        if course in (3, 6, 7):
            if ry == 0:
                return BR_TC2 if not is_header else BR_HDR
            if ry == 1:
                return BR_TC0 if (b_pos + course) % 2 == 0 else BR_R0
            return BR_SHD

    # Vitrified Flemish header bricks (signature blue-plum / dark kiln glaze!)
    if is_header:
        glazed = (hv % 3 != 0)
        if glazed:
            if ry == 0:
                return BR_R2 if b_pos == 0 else BR_HDR
            if ry == 1:
                return BR_HDR if b_pos < 3 else BR_HDR2
            return BR_HDR2
        else:
            if ry == 0:
                return BR_HI1 if b_pos <= 1 else BR_R4
            if ry == 1:
                return BR_R3
            return BR_R1

    # Full 9px Flemish stretcher brick with top-left warm kiln bevel
    variant = hv % 4
    if ry == 0:
        if b_pos == 0 and variant == 0:
            return BR_LIME
        if variant == 0:
            return BR_HI1 if b_pos < 6 else BR_R4
        if variant == 1:
            return BR_R4
        if variant == 2:
            return BR_TC2 if b_pos < 5 else BR_R3
        return BR_R3
    if ry == 1:
        if variant == 0:
            return BR_R4 if b_pos < 5 else BR_R3
        if variant == 1:
            return BR_R3 if b_pos != 6 else BR_TC2
        if variant == 2:
            return BR_TC2 if b_pos < 6 else BR_TC1
        return BR_R2
    # ry == 2 (subtle warm lower brick edge)
    if variant in (0, 1):
        return BR_R1 if b_pos < 7 else BR_R0
    return BR_R0 if variant == 3 else BR_TC0


def paint_limestone_quoin(a: np.ndarray, side: str, *, eave_shadow: bool = True) -> None:
    """Alternating long-and-short dressed cream-limestone corner quoins on `l` (`x=2..7`) or `r` (`x=8..13`)."""
    h = a.shape[0]
    for y in range(h):
        q_idx = y // 8
        ry = y % 8
        is_long = (q_idx % 2 == 0)
        if side == "l":
            qx0 = 2
            qx1 = 8 if is_long else 6  # long=6px (x=2..7), short=4px (x=2..5)
            for x in range(qx0, qx1):
                if x == qx0:
                    c = LM_EDGE if ry != 7 else MRT_SHD
                elif ry == 7:
                    c = LM_MRT if x < qx1 - 1 else LM_SHD
                elif x == qx1 - 1:
                    c = LM_SHD
                elif eave_shadow and y == 0:
                    c = LM_SHD
                elif ry == 0 or x == qx0 + 1:
                    c = LM_HI if (ry == 0 and x <= qx0 + 2 and not (eave_shadow and y <= 1)) else LM_TOP
                elif ry >= 5:
                    c = LM_LOW
                else:
                    c = LM_FACE if ((x + q_idx) % 3 != 0) else LM_MID
                a[y, x] = c
        else:
            qx1 = 14
            qx0 = 8 if is_long else 10  # long=6px (x=8..13), short=4px (x=10..13)
            for x in range(qx0, qx1):
                if x == qx1 - 1:
                    c = SL_WARM  # crisp 3/4 shaded East outer sel-out
                elif ry == 7:
                    c = LM_EDGE
                elif x == qx0:
                    c = LM_SHD
                elif eave_shadow and y == 0:
                    c = LM_EDGE
                elif ry == 0 and x < qx1 - 2:
                    c = LM_TOP
                elif x == qx1 - 2:
                    c = LM_SHD if ry > 0 else LM_MID
                else:
                    c = LM_MID if ry < 5 else LM_LOW
                a[y, x] = c


def build_brick_2f_walls() -> list[tuple[dict[str, Any], np.ndarray]]:
    out: list[tuple[dict[str, Any], np.ndarray]] = []

    # 1. bg_wall_brick2f_l (1x2, x=2..15 opaque, limestone left quoins)
    al = new_arr(1, 2)
    for y in range(32):
        for x in range(2, 16):
            al[y, x] = flemish_brick_px(x, y, weathered=False)
    paint_limestone_quoin(al, "l")
    out.append(({"id": "bg_wall_brick2f_l", "role": "wall_left", "w": 1, "h": 2}, al))

    # 2. bg_wall_brick2f_mA (1x2, 100% opaque, rich Flemish brick + subtle wrought-iron S-tie)
    ama = new_arr(1, 2)
    for y in range(32):
        for x in range(16):
            ama[y, x] = flemish_brick_px(x, y, weathered=False)
    # Subtle forged iron guild wall-anchor tie at x=6..7, y=13..18
    px(ama, 7, 13, I2); px(ama, 6, 14, I1); px(ama, 6, 15, I2); px(ama, 6, 16, I0); px(ama, 5, 17, I1)
    px(ama, 7, 15, BR_DARK)  # tiny pin shadow
    out.append(({"id": "bg_wall_brick2f_mA", "role": "wall_mid", "w": 1, "h": 2}, ama))

    # 3. bg_wall_brick2f_mB (1x2, 100% opaque, distinct weathered kiln & staggered lime-repair variation)
    amb = new_arr(1, 2)
    for y in range(32):
        for x in range(16):
            amb[y, x] = flemish_brick_px(x, y, weathered=True)
    # Subtle staggered mortar repair & aged terracotta chips (avoids vertical center clustering)
    px(amb, 11, 9, BR_HI2); px(amb, 12, 9, BR_LIME)
    px(amb, 3, 22, MRT_LIGHT); px(amb, 4, 23, MRT_WARM)
    out.append(({"id": "bg_wall_brick2f_mB", "role": "wall_mid", "w": 1, "h": 2}, amb))

    # 4. bg_wall_brick2f_r (1x2, x=0..13 opaque, limestone right quoins)
    ar = new_arr(1, 2)
    for y in range(32):
        for x in range(0, 14):
            ar[y, x] = flemish_brick_px(x, y, weathered=False)
    paint_limestone_quoin(ar, "r")
    out.append(({"id": "bg_wall_brick2f_r", "role": "wall_right", "w": 1, "h": 2}, ar))

    return out


# =============================================================================
# 2. RUSTICATED DARK-SLATE STONE WALL (1F) (`bg_wall_slate1f_l`, `mA`, `mB`, `r`)
# =============================================================================

def rusticated_slate_1f_px(x: int, y: int, *, alt: bool = False) -> tuple[int, int, int, int]:
    """16px-seamless chamfered dark-slate rusticated blocks (`y=0..23`) + heavy cut-stone plinth (`y=24..31`)."""
    xm = x % 16

    # Grounded Heavy Cut-Stone Plinth (`y=24..31`, 8px tall)
    if y >= 24:
        if y == 24:
            # Projecting sloped water-table bevel highlight
            return SL_GLINT if (xm % 8 != 7) else SL_HI
        if y == 25:
            return SL_HI if (xm % 8 != 7) else SL_MID
        if y == 31:
            # Crisp grounded contact shadow at grass line
            return SL_DEEP if (xm % 4 != 0) else SL_NAVY
        # Massive 8px-wide cut-granite/slate base blocks (`y=26..30`)
        v_joint = xm in (7, 15) if not alt else xm in (3, 11)
        if v_joint:
            return SL_GROOVE if y < 29 else SL_NAVY
        if y == 26:
            return SL_MID if not (alt and 4 <= xm <= 10 and xm % 3 == 0) else SL_FACE
        if y <= 28:
            if alt and y == 28 and xm in (5, 6, 13):
                return SL_MOSS  # subtle damp moss hint at base of mB
            return SL_FACE if ((xm + y) % 3 != 0) else SL_TEAL
        return SL_LOW if y == 29 else SL_CHM

    # Upper 4 courses of beveled rusticated dark-slate ashlar (`y=0..23`, 6px per course!)
    course = y // 6
    ry = y % 6
    if course % 2 == 0:
        # Even course: [0..9] (10px block) | 10 (groove) | [11..14] (4px? wait: wrap across 15|0!)
        # Make joint at xm=7 and xm=15 -> two 8px blocks, or xm=9 and xm=15 (10px + 6px = 16px exact!)
        v_groove = xm in (9, 15)
        is_left_bevel = xm in (0, 10)
        is_right_bevel = xm in (8, 14)
        blk = 0 if xm < 9 else 1
    else:
        # Odd course staggered by +5px: joint at xm=4 and xm=12!
        # Wrap-around block spans xm=13,14,15,0,1,2,3 (7px centered over xm=15|0 — shared across mA/mB!)
        v_groove = xm in (4, 12)
        is_left_bevel = xm in (5, 13)
        is_right_bevel = xm in (3, 11)
        blk = 0 if (5 <= xm <= 11) else 1  # blk=1 is the wrap-around stone!

    local_alt = alt and (blk == 0) and (2 <= xm <= 13)
    hv = _h2(blk + (9 if local_alt else 0), course, 503)

    # Under-band top shadow at y=0
    if y == 0:
        return SL_NAVY if v_groove else SL_GROOVE

    # Recessed rustication groove (`ry == 5` or `v_groove`) — ZERO dark0, crisp chiseled channel!
    if ry == 5 or v_groove:
        return SL_NAVY if (ry == 5 and v_groove) else SL_GROOVE

    # Top-left chamfered pillow bevel of each rusticated slate stone
    if ry == 0:
        if is_right_bevel:
            return SL_MID
        return SL_GLINT if (hv % 3 == 0 and not is_left_bevel) else SL_HI
    if is_left_bevel and ry < 4:
        return SL_HI if ry == 1 else SL_MID
    if is_right_bevel or ry == 4:
        return SL_LOW if (ry < 4 and not is_right_bevel) else SL_CHM

    # Pillowed boss face (`ry = 1..3`)
    if local_alt and course in (1, 2):
        # Weathered mineral slate variation on mB
        return SL_WARM if (ry == 1) else (SL_TEAL if (xm + ry) % 2 == 0 else SL_LOW)
    if hv % 3 == 0:
        return SL_MID if ry == 1 else SL_FACE
    if hv % 3 == 1:
        return SL_FACE if ry <= 2 else SL_LOW
    return SL_TEAL if ry == 2 else SL_FACE


def paint_slate_corner_1f(a: np.ndarray, side: str) -> None:
    """Heavy dressed corner rustication & stepped base plinth on `l` (`x=1..6`) or `r` (`x=9..14`)."""
    for y in range(32):
        if y >= 24:
            # Plinth kicks out 1px (`x=1..15` on l, `x=0..14` on r) for grounded monumentality!
            if side == "l":
                a[y, 1] = SL_LOW if y < 31 else SL_DEEP
                a[y, 2] = SL_GLINT if y == 24 else (SL_HI if y < 29 else SL_LOW)
            else:
                a[y, 13] = SL_LOW if y > 24 else SL_MID
                a[y, 14] = SL_GROOVE if y < 31 else SL_DEEP
            continue

        c_idx = y // 6
        ry = y % 6
        q_w = 6 if (c_idx % 2 == 0) else 4
        if side == "l":
            for x in range(2, 2 + q_w):
                if x == 2:
                    col = SL_LOW if ry < 5 else SL_GROOVE
                elif ry == 5 or x == 2 + q_w - 1:
                    col = SL_GROOVE
                elif y == 0:
                    col = SL_LOW
                elif ry == 0 or x == 3:
                    col = SL_GLINT if (ry == 0 and x == 3) else SL_HI
                else:
                    col = SL_MID if ry < 4 else SL_FACE
                a[y, x] = col
        else:
            for x in range(14 - q_w, 14):
                if x == 13:
                    col = SL_DEEP if ry == 5 else SL_GROOVE
                elif ry == 5 or x == 14 - q_w:
                    col = SL_GROOVE
                elif ry == 0 and x < 12:
                    col = SL_HI
                else:
                    col = SL_LOW if x < 12 else SL_CHM
                a[y, x] = col


def build_slate_1f_walls() -> list[tuple[dict[str, Any], np.ndarray]]:
    out: list[tuple[dict[str, Any], np.ndarray]] = []

    al = new_arr(1, 2)
    for y in range(32):
        for x in range(2, 16):
            al[y, x] = rusticated_slate_1f_px(x, y, alt=False)
    paint_slate_corner_1f(al, "l")
    out.append(({"id": "bg_wall_slate1f_l", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, al))

    ama = new_arr(1, 2)
    for y in range(32):
        for x in range(16):
            ama[y, x] = rusticated_slate_1f_px(x, y, alt=False)
    out.append(({"id": "bg_wall_slate1f_mA", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, ama))

    amb = new_arr(1, 2)
    for y in range(32):
        for x in range(16):
            amb[y, x] = rusticated_slate_1f_px(x, y, alt=True)
    out.append(({"id": "bg_wall_slate1f_mB", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, amb))

    ar = new_arr(1, 2)
    for y in range(32):
        for x in range(0, 14):
            ar[y, x] = rusticated_slate_1f_px(x, y, alt=False)
    paint_slate_corner_1f(ar, "r")
    out.append(({"id": "bg_wall_slate1f_r", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, ar))

    return out


# =============================================================================
# 3. MOLDED BRICK / LIMESTONE STRINGCOURSE BAND (`bg_band_l`, `bg_band_m`, `bg_band_r`)
# =============================================================================

def paint_band_tile(side: str) -> np.ndarray:
    """1x1 (`16x16`) Molded Cream-Limestone & Terracotta-Brick Dentil Stringcourse.

    Full-height (`y=2..14`) architectural entablature + crisp `1px` bottom shadow (`y=15`)
    so it transitions seamlessly onto BOTH 2F red-brick (in 3-story guildhalls) AND 1F dark-slate!
    """
    a = new_arr(1, 1)
    wall_xa = 2 if side == "l" else 0
    wall_xb = 14 if side == "r" else 16
    lip_xa = 1 if side == "l" else 0
    lip_xb = 15 if side == "r" else 16

    # y=0..1: seamless continuation of upper Flemish brick + corner quoins
    for y in range(0, 2):
        for x in range(wall_xa, wall_xb):
            a[y, x] = flemish_brick_px(x, y + 30, weathered=False, eave_shadow=False)
    if side in ("l", "r"):
        qx0, qx1 = (2, 6) if side == "l" else (10, 14)
        for y in range(0, 2):
            for x in range(qx0, qx1):
                a[y, x] = LM_EDGE if (x in (2, 13)) else (LM_MID if side == "r" else LM_FACE)

    # y=2..14: Projecting molded limestone cornice + brick dentil frieze + lower architrave (`lip_xa..lip_xb`)
    for x in range(lip_xa, lip_xb):
        is_l_edge = (side == "l" and x == lip_xa)
        is_r_edge = (side == "r" and x == lip_xb - 1)
        joint = (x % 8 == 0) and not is_l_edge and not is_r_edge

        # Upper projecting limestone fascia (`y=2..5`)
        a[2, x] = LM_SHD if is_r_edge else (LM_MRT if joint else LM_HI)
        a[3, x] = LM_EDGE if is_r_edge else (LM_TOP if is_l_edge else (LM_MRT if joint else LM_TOP))
        a[4, x] = LM_EDGE if is_r_edge else (LM_FACE if not joint else LM_MRT)
        a[5, x] = LM_EDGE if is_r_edge else LM_LOW

        # Sculpted terracotta-brick corbel/dentil frieze (`y=6..9`)
        is_dentil = (x % 4) in (0, 1, 2)
        if is_l_edge:
            for dy in range(6, 10):
                a[dy, x] = LM_MID if dy < 8 else LM_SHD
        elif is_r_edge:
            for dy in range(6, 10):
                a[dy, x] = SL_WARM if dy < 9 else SL_LOW
        elif is_dentil:
            dent_hi = (x % 4 == 0)
            a[6, x] = BR_HI1 if dent_hi else BR_R4
            a[7, x] = BR_R4 if dent_hi else BR_R3
            a[8, x] = BR_R2 if dent_hi else BR_R1
            a[9, x] = BR_SHD
        else:
            for dy in range(6, 10):
                a[dy, x] = BR_DEEP if dy < 9 else MRT_SHD

        # Lower molded limestone drip-architrave (`y=10..14`)
        a[10, x] = LM_EDGE if is_r_edge else LM_HI
        a[11, x] = LM_EDGE if is_r_edge else (LM_MRT if joint else LM_FACE)
        a[12, x] = LM_EDGE if is_r_edge else (LM_MRT if joint else LM_MID)
        a[13, x] = SL_WARM if is_r_edge else LM_LOW
        a[14, x] = SL_GROOVE if is_r_edge else LM_SHD

    # y=15: Crisp 1px underside drip shadow across wall width (`wall_xa..wall_xb`)
    for x in range(wall_xa, wall_xb):
        a[15, x] = SL_GROOVE

    return a


def build_bands() -> list[tuple[dict[str, Any], np.ndarray]]:
    return [
        ({"id": "bg_band_l", "role": "band_left", "w": 1, "h": 1}, paint_band_tile("l")),
        ({"id": "bg_band_m", "role": "band_mid", "w": 1, "h": 1}, paint_band_tile("m")),
        ({"id": "bg_band_r", "role": "band_right", "w": 1, "h": 1}, paint_band_tile("r")),
    ]


# =============================================================================
# 4. DEEP CHARCOAL-SLATE HIP ROOF + DORMER + STEPPED GABLE + BRICK CHIMNEY
# =============================================================================

def slate_roof_shingle_px(x: int, y: int, *, tone: int = 0, seed: int = 23) -> tuple[int, int, int, int]:
    """Staggered Northern-European dark charcoal-blue slate shingles (`4x4` diamond/scallop grid, 16px seamless!)."""
    course_h = 4
    row_idx = y // course_h
    cy = y % course_h
    stag = (row_idx % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, row_idx, seed)

    if tone >= 1:
        # Sunlit West hip facet
        if sx == 3 or cy == 3:
            return SL_LOW if sx != 3 else SL_GROOVE
        if cy == 0:
            return SL_GLINT if (sx == 0 and hv % 5 == 0) else SL_HI
        return SL_TOP if sx <= 1 else SL_MID

    if tone <= -1:
        # Shaded East hip facet
        if sx == 3 or cy == 3:
            return SL_NAVY
        if cy == 0:
            return SL_MID if sx == 0 else SL_LOW
        return SL_CHM if sx <= 1 else SL_GROOVE

    # Main front slope (`tone == 0`): crisp dark slate scales with restrained cool sky glints
    if sx == 3:
        return SL_GROOVE if cy < 2 else SL_NAVY
    if cy == 3:
        return SL_NAVY if sx == 2 else SL_GROOVE
    glint = (hv % 19 == 0)
    darker = (hv % 5 == 0)
    if cy == 0:
        if glint and sx in (0, 1):
            return SL_GLINT
        return (SL_MID if darker else SL_HI) if sx in (0, 1) else SL_MID
    if cy == 1:
        return SL_HI if (glint and sx == 0) else (SL_LOW if darker else SL_MID)
    return SL_LOW if darker else SL_FACE


def paint_terracotta_ridge(a: np.ndarray, x0: int, x1: int, y_top: int = 4) -> None:
    """3px fired red-terracotta crest ridge tiles (`y=4..6`) crowning the dark slate roof."""
    for x in range(max(0, x0), min(a.shape[1], x1)):
        joint = (x % 6 == 0)
        px(a, x, y_top, BR_R1 if joint else (BR_HI2 if x % 6 in (1, 2) else BR_HI1))
        px(a, x, y_top + 1, BR_SHD if joint else BR_R4)
        px(a, x, y_top + 2, SL_NAVY if joint else BR_R0)


def paint_roof_eave_cornice(a: np.ndarray, x0: int, x1: int, y0: int = 43) -> None:
    """5px molded cream-limestone & dark-timber eave cornice (`y=43..47`, 100% opaque)."""
    for x in range(max(0, x0), min(a.shape[1], x1)):
        px(a, x, y0 - 2, SL_HI if x % 4 != 3 else SL_MID)     # slate drip edge highlight (y=41)
        px(a, x, y0 - 1, SL_NAVY)                              # crisp slate eave shadow (y=42)
        px(a, x, y0, LM_HI if x % 8 != 7 else LM_MRT)          # limestone fascia top (y=43)
        px(a, x, y0 + 1, LM_FACE if (x // 4) % 2 == 0 else LM_MID)  # fascia face (y=44)
        tooth = (x % 4) in (0, 1)
        px(a, x, y0 + 2, LM_TOP if tooth else BR_SHD)          # corbel dentil row (y=45)
        px(a, x, y0 + 3, LM_SHD if tooth else BR_DEEP)         # lower trim (y=46)
        px(a, x, y0 + 4, W1)                                   # dark oak soffit shadow line (y=47)


def build_roof_mid(with_dormer: bool) -> np.ndarray:
    a = new_arr(1, 3)  # 16x48
    paint_terracotta_ridge(a, 0, 16, y_top=4)
    for y in range(7, 41):
        for x in range(16):
            a[y, x] = slate_roof_shingle_px(x, y - 7, tone=0, seed=29 if with_dormer else 17)
    paint_roof_eave_cornice(a, 0, 16, y0=43)

    if with_dormer:
        # Authentic 3/4 Flemish Gabled Guild Dormer (`x=2..13, y=14..36`)
        # 1) Peaked mini slate dormer roof + warm terracotta ridge cap (`y=14..22`)
        px(a, 7, 13, BR_HI2); px(a, 8, 13, BR_HI1)
        for dy in range(9):
            y = 14 + dy
            hw = 1 + (dy * 5) // 8  # widens from 2px to 12px (`x=2..13`)
            xl = 8 - hw
            xr = 7 + hw
            for x in range(xl, xr + 1):
                if x in (xl, xl + 1):
                    a[y, x] = LM_HI if x == xl else LM_FACE  # sunlit left stone raking bargeboard
                elif x in (xr - 1, xr):
                    a[y, x] = LM_MID if x == xr - 1 else SL_GROOVE  # shaded right bargeboard
                elif x < 8:
                    a[y, x] = SL_HI if dy % 2 == 0 else SL_MID
                else:
                    a[y, x] = SL_LOW if dy % 2 == 0 else SL_CHM
        # 2) Red-brick & limestone dormer cheeks + calm unlit slate-navy casement (`y=22..33`)
        rect(a, 3, 22, 13, 34, BR_R3)
        rect(a, 3, 22, 4, 34, LM_TOP)      # sunlit left stone jamb
        rect(a, 12, 22, 13, 34, LM_EDGE)   # shaded right stone jamb
        rect(a, 13, 23, 14, 35, SL_NAVY)   # 3/4 East cast shadow onto slate roof!
        # Dormer sash & calm navy glass (works on BOTH lit inns & daytime/abandoned houses!)
        rect(a, 4, 23, 12, 33, W1)
        rect(a, 5, 24, 11, 32, G2)
        rect(a, 5, 24, 11, 25, G0)
        px(a, 6, 25, G5); px(a, 7, 25, G4); px(a, 6, 26, G4)  # crisp sky glint
        rect(a, 7, 24, 9, 32, W3)  # center mullion
        rect(a, 5, 28, 11, 29, W3)  # transom
        # Projecting limestone dormer sill (`y=33..34`) + 2px roof shadow (`y=35..36`)
        rect(a, 2, 33, 14, 34, LM_HI)
        rect(a, 3, 34, 14, 35, LM_SHD)
        rect(a, 3, 35, 14, 37, SL_NAVY)

    return a


def build_roof_end(side: str) -> np.ndarray:
    """`2x3` (`32x48`) True 3/4 Deep Charcoal-Slate Hip Roof End (`l` or `r`)."""
    a = new_arr(2, 3)  # 32x48
    w = 32
    is_left = side == "l"

    for y in range(4, 41):
        if y < 20:
            outer_edge = int(round((1.0 - (y - 4) / 16.0) * 25))  # 25 at y=4 -> 0 at y=20
        else:
            outer_edge = 0  # vertical side eave y=20..47 (28px tall -> true 3/4 hip!)
        t_rib = (y - 4) / 36.0
        hip_rib = int(round(26 * (1.0 - t_rib) + 1 * t_rib))

        if is_left:
            x_start = outer_edge
            for x in range(x_start, w):
                if y <= 6 and x >= hip_rib:
                    joint = (x % 6 == 0)
                    c = (BR_R1 if joint else BR_HI1) if y == 4 else (BR_R4 if y == 5 else BR_R0)
                elif x in (hip_rib - 1, hip_rib):
                    # Terracotta hip roll (`／`)
                    c = BR_HI2 if x == hip_rib - 1 else BR_R3
                elif x < hip_rib - 1:
                    if x == x_start:
                        c = SL_GROOVE if y >= 20 else SL_HI
                    elif x == x_start + 1 and y >= 20:
                        c = SL_HI
                    else:
                        c = slate_roof_shingle_px(x, y - 4, tone=1, seed=37)
                else:
                    c = slate_roof_shingle_px(x, y - 7, tone=0, seed=17)
                a[y, x] = c
        else:
            x_end = (w - 1) - outer_edge
            rib_r = (w - 1) - hip_rib
            for x in range(0, x_end + 1):
                if y <= 6 and x <= rib_r:
                    joint = (x % 6 == 0)
                    c = (BR_R1 if joint else BR_HI1) if y == 4 else (BR_R4 if y == 5 else BR_R0)
                elif x in (rib_r, rib_r + 1):
                    # Terracotta hip roll (`＼`)
                    c = BR_R4 if x == rib_r else BR_SHD
                elif x > rib_r + 1:
                    if x == x_end:
                        c = SL_NAVY
                    else:
                        c = slate_roof_shingle_px(x, y - 4, tone=-1, seed=37)
                else:
                    c = slate_roof_shingle_px(x, y - 7, tone=0, seed=17)
                a[y, x] = c

    paint_roof_eave_cornice(a, 0, w, y0=43)
    if not is_left:
        rect(a, w - 1, 43, w, 48, SL_GROOVE)
    return a


def build_stepped_gable_4w() -> np.ndarray:
    """`4x3` (`64x48`) Iconic Hanseatic / Flemish Crow-Stepped Brick Gable with Attic Oculus!

    Engineered for seamless 2-layer RPG Maker composition over `bg_roof_*`:
      - Rows 0..1 (`y=0..31`): transparent sky/roof outside the 5 limestone-coped crow-steps + 1px 3/4
        East return shadow so the slate roof behind shows through cleanly!
      - Row 2 (`y=32..47`): 100% opaque (`x=0..63`), with `2px` outer slate+cornice seam blend (`x=0..1`, `62..63`),
        sculpted limestone kneeler corbels (`x=2..6`, `57..61`), Flemish brick tympanum, wrought-iron guild
        anchors, oak cargo hoist beam, and glowing compass-keystoned round attic oculus!
    """
    a = new_arr(4, 3)  # 64x48

    # 1) Base row 2 (`y=32..47`) outer 2px roof-eave seam blend (`x=0..1` and `x=62..63`)
    for y in range(32, 43):
        for x in (0, 1, 62, 63):
            a[y, x] = slate_roof_shingle_px(x, y - 7, tone=0, seed=17)
    paint_roof_eave_cornice(a, 0, 3, y0=43)
    paint_roof_eave_cornice(a, 61, 64, y0=43)

    # 2) 5 Symmetrical Crow-Step Tiers from y=3..47:
    #    tier 0: y=3..9,   brick x=26..37 (12px), cap x=25..38
    #    tier 1: y=10..16, brick x=19..44 (26px), cap x=18..45
    #    tier 2: y=17..24, brick x=13..50 (38px), cap x=12..51
    #    tier 3: y=25..31, brick x=7..56  (50px), cap x=6..57
    #    tier 4: y=32..47, brick x=2..61  (60px), cap x=1..62 (at y=32..33)
    tiers = [
        (3, 10, 26, 38),
        (10, 17, 19, 45),
        (17, 25, 13, 51),
        (25, 32, 7, 57),
        (32, 48, 2, 62),
    ]
    prev_xl, prev_xr = 32, 32
    for t_idx, (ya, yb, xl, xr) in enumerate(tiers):
        # Fill Flemish red brickwork + 3/4 shaded right step return (`xr-2 .. xr-1`)
        for y in range(ya, yb):
            for x in range(xl, xr):
                if x == xl:
                    a[y, x] = LM_SHD if y % 6 == 5 else LM_TOP  # crisp sunlit left stone trim
                elif x >= xr - 2:
                    # 3/4 East shaded brick return!
                    a[y, x] = flemish_brick_px(x, y, shade_bias=-1, eave_shadow=False)
                else:
                    a[y, x] = flemish_brick_px(x, y, weathered=(t_idx % 2 == 1 and 18 <= x <= 45), eave_shadow=False)
            # 1px crisp cast shadow onto slate roof to the right of upper steps
            if yb <= 32 and xr < 63:
                px(a, xr, y, SL_NAVY)

        # Overhanging 2px dressed cream-limestone step coping caps on exposed horizontal shoulders!
        cap_pad = 1 if t_idx < 4 else 0
        if t_idx == 0:
            # Top pediment cap spans full apex `xl-1 .. xr+1`
            rect(a, xl - 1, ya, xr + 1, ya + 1, LM_HI)
            rect(a, xl - 1, ya + 1, xr + 1, ya + 2, LM_FACE)
            px(a, xr, ya, LM_MID); px(a, xr, ya + 1, LM_EDGE)
            rect(a, xl, ya + 2, xr, ya + 3, BR_SHD)  # cap underside shadow
        else:
            # Left shoulder cap (`xl - cap_pad .. prev_xl + 1`)
            rect(a, xl - cap_pad, ya, prev_xl + 1, ya + 1, LM_HI)
            rect(a, xl - cap_pad, ya + 1, prev_xl + 1, ya + 2, LM_FACE)
            rect(a, xl, ya + 2, prev_xl + 1, ya + 3, BR_SHD)
            # Right shoulder cap (`prev_xr - 1 .. xr + cap_pad`)
            rect(a, prev_xr - 1, ya, xr + cap_pad, ya + 1, LM_TOP)
            rect(a, prev_xr - 1, ya + 1, xr + cap_pad, ya + 2, LM_MID)
            px(a, xr + cap_pad - 1, ya + 1, LM_EDGE)
            rect(a, prev_xr - 1, ya + 2, xr, ya + 3, BR_DEEP)

        prev_xl, prev_xr = xl, xr

    # 3) Carved Limestone Apex Finial + Brass Weathervane Spike (`y=0..2, x=30..33`)
    rect(a, 31, 0, 33, 1, L3)
    rect(a, 30, 1, 34, 2, LM_HI); px(a, 33, 1, LM_MID)
    rect(a, 29, 2, 35, 3, LM_FACE); px(a, 34, 2, LM_SHD)

    # 4) Recessed Blind Brick Lancet Panels flanking the Oculus (`x=14..19` & `x=44..49`, `y=26..41`)
    for px0 in (14, 44):
        rect(a, px0, 28, px0 + 6, 41, BR_SHD)
        rect(a, px0 + 1, 27, px0 + 5, 29, BR_SHD)
        rect(a, px0 + 1, 29, px0 + 5, 40, BR_R1)
        rect(a, px0 + 1, 29, px0 + 2, 40, BR_DEEP)  # top-left inner recess shadow
        rect(a, px0, 40, px0 + 6, 41, LM_TOP)       # mini stone sill
        # Forged wrought-iron I-tie anchor inside/above blind arch (`y=21..25`)
        ax = px0 + 2
        rect(a, ax, 21, ax + 2, 26, I1)
        px(a, ax - 1, 21, I2); px(a, ax + 2, 21, I0)
        px(a, ax - 1, 25, I2); px(a, ax + 2, 25, I0)

    # 5) Projecting 3/4 Oak & Forged-Iron Merchant Hoist Beam + Pulley Hook (`x=29..34, y=8..15`)
    rect(a, 29, 8, 35, 10, LM_TOP)       # stone corbel wall-socket
    px(a, 34, 8, LM_SHD); px(a, 34, 9, LM_EDGE)
    rect(a, 30, 9, 34, 13, W1)           # crisp dark-oak beam silhouette
    rect(a, 30, 9, 33, 10, L3)           # bright sunlit oak beam top edge
    rect(a, 30, 10, 33, 12, W6)          # warm oak beam front end
    rect(a, 31, 13, 35, 15, BR_DEEP)     # 3/4 cast shadow onto brick
    px(a, 31, 13, I3); px(a, 32, 13, I0) # iron pulley wheel
    px(a, 31, 14, I0); px(a, 31, 15, L3) # forged hook & brass tackle

    # 6) Grand Compass-Keystoned Attic Oculus Window (`cx=31.5, cy=27.5`, outer r=8.2)
    cx, cy = 31.5, 27.5
    for y in range(18, 38):
        for x in range(22, 42):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r <= 4.6:
                # Warm radial guild attic glow (zero 1px checkerboard!)
                if r < 1.9:
                    a[y, x] = L3
                elif r < 3.4:
                    a[y, x] = L4
                else:
                    a[y, x] = L2 if (dx + dy < 0) else L1
            elif r <= 5.8:
                # Dark oak circular window sash
                a[y, x] = W1 if (dx + dy < 0) else W3
            elif r <= 7.8:
                # Polychrome brick-and-limestone voussoir ring with 4 compass keystones!
                is_compass = (abs(dx) <= 1.6) or (abs(dy) <= 1.6)
                if is_compass:
                    a[y, x] = LM_HI if (dx + dy < 0) else LM_MID
                else:
                    a[y, x] = BR_HI1 if (dx + dy < -1.5) else (BR_R4 if dx < 2 else BR_R1)
            elif r <= 8.6 and (dx > 0.5 and dy > 0.5):
                # Crisp bottom-right 1px shadow of oculus surround
                a[y, x] = BR_DEEP

    # Wooden cross-mullion spokes inside oculus
    rect(a, 31, 23, 33, 33, W2); rect(a, 31, 23, 32, 33, W4)
    rect(a, 27, 27, 37, 29, W2); rect(a, 27, 27, 37, 28, W4)

    # 7) Dressed Limestone Kneeler Corbels (`x=2..7` & `x=57..62` at `y=41..47`) + Gable Tie Molding (`y=45..47`)
    rect(a, 2, 41, 7, 47, LM_FACE)
    rect(a, 2, 41, 7, 42, LM_HI)
    rect(a, 2, 41, 3, 47, LM_EDGE)
    rect(a, 57, 41, 62, 47, LM_MID)
    rect(a, 57, 41, 62, 42, LM_TOP)
    rect(a, 61, 41, 62, 47, LM_EDGE)

    # Molded limestone gable base stringcourse (`y=45..47` across `x=2..62`)
    rect(a, 2, 45, 62, 46, LM_TOP)
    rect(a, 2, 46, 62, 47, LM_LOW)
    rect(a, 2, 47, 62, 48, BR_DEEP)

    return a


def build_chimney_2x2() -> np.ndarray:
    """`2x2` (`32x32`, role `chimney_topdown`) True 3/4 Twin-Flue Flemish Brick Chimney Stack.

    Satisfies Official Gate P9:
      - Upper 12px (`y=0..11`) has bright 3/4 foreshortened limestone top rim `□` (`LM_HI` L=224 >= 95)
        enclosing TWO dark soot flue wells `■ ■` (`SOOT0` L=22.1 <= 50)!
      - 3/4 sunlit Flemish brick front face (`x=6..21`) + shaded East brick return (`x=22..25`)
      - Stepped lead roof flashing saddle (`y=23..26`) sitting cleanly over `bg_roof_*` ridge!
    """
    a = new_arr(2, 2)  # 32x32

    # 1) 3/4 Top-Down Sculpted Cream-Limestone Chimney Crown (`x=4..27, y=1..6`)
    rect(a, 5, 1, 26, 2, LM_MID)          # north back rim
    rect(a, 4, 2, 27, 5, LM_FACE)         # side & center divider rims
    # Twin dark rectangular soot flue holes `■ ■` (`x=7..13` & `x=18..24`, `y=2..3`)
    rect(a, 7, 2, 14, 4, SOOT0)
    rect(a, 18, 2, 25, 4, SOOT0)
    px(a, 13, 3, SL_DEEP); px(a, 24, 3, SL_DEEP)
    # Bright sunlit front rim top face (`y=4`, completes `□` 3/4 rim!)
    rect(a, 4, 4, 25, 5, LM_HI)
    rect(a, 25, 2, 27, 5, LM_SHD)         # shaded East rim
    # Molded front cornice lip (`y=5`) + corbeled brick neck (`y=6..7`)
    rect(a, 4, 5, 25, 6, LM_LOW)
    rect(a, 25, 5, 27, 6, LM_EDGE)
    rect(a, 5, 6, 26, 7, BR_DEEP)
    rect(a, 5, 7, 23, 8, BR_HI1)
    rect(a, 23, 7, 26, 8, BR_SHD)

    # 2) 3/4 Flemish Red-Brick Shaft (`x=6..25, y=8..23`)
    #    Front face `x=6..21` (16px wide), East shaded return `x=22..25` (4px wide)
    for y in range(8, 24):
        for x in range(6, 26):
            if x == 6:
                a[y, x] = BR_LIME if (y % 4 == 0) else BR_R4
            elif x >= 22:
                a[y, x] = BR_DARK if x == 25 else flemish_brick_px(x, y, shade_bias=-1, eave_shadow=False)
            else:
                a[y, x] = flemish_brick_px(x - 6, y, weathered=False, eave_shadow=False)
        # Subtle recessed vertical flue pilasters on front face (`x=9..12` & `x=16..19`, `y=10..20`)
        if 10 <= y <= 20:
            a[y, 9] = BR_SHD
            a[y, 16] = BR_SHD

    # 3) Stepped Lead Roof Flashing Collar (`x=5..26, y=23..26`)
    rect(a, 5, 23, 23, 24, SL_GLINT)
    rect(a, 23, 23, 26, 24, SL_LOW)
    rect(a, 5, 24, 23, 25, SL_MID)
    rect(a, 23, 24, 27, 25, SL_GROOVE)
    rect(a, 6, 25, 26, 26, SL_NAVY)

    return a


# =============================================================================
# 5. THREE CUSTOM STYLE-SPECIFIC MODULAR WINDOWS (`parts/`)
# =============================================================================

def fill_warm_guild_glass(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, *, velvet_drape: bool = True) -> None:
    """Smooth radial amber-gold guild candlelight (ZERO 1px checkerboard or vertical barcode!)."""
    cx = (x0 + x1 - 1) / 2.0
    cy = y0 + (y1 - y0) * 0.58
    rx = max(1.0, (x1 - x0) / 2.0)
    ry = max(1.0, (y1 - y0) / 2.0)
    for y in range(y0, y1):
        for x in range(x0, x1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if velvet_drape and y < y0 + 3 and (x <= x0 + 1 or x >= x1 - 2):
                a[y, x] = BR_R4 if y == y0 else BR_SHD
            elif y == y0:
                a[y, x] = L0 if d > 0.65 else L1
            elif d < 0.40:
                a[y, x] = L3
            elif d < 0.72:
                a[y, x] = L4 if ((x + y) % 5 != 0) else L3
            elif d < 0.96:
                a[y, x] = L2
            else:
                a[y, x] = L1


def fill_calm_day_glass(a: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> None:
    """Muted medieval navy/slate daytime glass with top-left diagonal sky specular glint."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            rx = x - x0
            ry = y - y0
            if ry == 0:
                a[y, x] = G0
            elif rx + ry in (2, 3) and rx <= 3 and ry <= 3:
                a[y, x] = G5 if (rx + ry == 2) else G4
            elif ry < (y1 - y0) // 2:
                a[y, x] = G1
            else:
                a[y, x] = G0 if rx > (x1 - x0) // 2 else G2


def draw_limestone_sill(a: np.ndarray, x0: int, y0: int, x1: int) -> None:
    """Projecting cream-limestone sill with bevel, mortar joint, and twin brick/stone corbels."""
    rect(a, x0, y0, x1, y0 + 1, LM_HI)
    rect(a, x0, y0 + 1, x1, y0 + 2, LM_FACE)
    rect(a, x0, y0 + 2, x1, y0 + 3, LM_SHD)
    px(a, x1 - 1, y0, LM_MID); px(a, x1 - 1, y0 + 1, LM_EDGE)
    px(a, (x0 + x1) // 2, y0 + 1, LM_MRT)
    # Corbel brackets under sill
    rect(a, x0 + 1, y0 + 3, x0 + 3, y0 + 4, LM_MID)
    rect(a, x1 - 3, y0 + 3, x1 - 1, y0 + 4, LM_SHD)


def build_custom_windows() -> list[tuple[dict[str, Any], np.ndarray]]:
    out: list[tuple[dict[str, Any], np.ndarray]] = []

    # -------------------------------------------------------------------------
    # Window 1: `bg_win_arch_lit_2w.png` (2x2 = 32x32)
    # Polychrome brick-voussoir arched lit guild window + cream keystone & imposts!
    # -------------------------------------------------------------------------
    w1 = new_arr(2, 2)
    # Polychrome semicircular/segmental arch (`x=6..26, y=3..11`) + side brick/quoin jambs (`y=9..23`)
    cx, cy = 15.5, 11.0
    for y in range(3, 12):
        for x in range(6, 26):
            dx = x - cx
            dy = (y - cy) * 1.15
            r = math.hypot(dx, dy)
            if 6.8 <= r <= 10.2:
                ang = math.atan2(-dy, dx)  # 0..pi
                wedge = int(ang / (math.pi / 7.0))
                if abs(dx) <= 1.6 and y <= 6:
                    # Projecting central cream-limestone keystone!
                    w1[y, x] = LM_HI if dx <= 0 else LM_FACE
                elif wedge % 2 == 1:
                    w1[y, x] = LM_TOP if dx < 0 else LM_MID
                else:
                    w1[y, x] = BR_HI1 if dx < 0 else BR_R3
    # Keystone cap highlight at y=2
    rect(w1, 14, 2, 18, 4, LM_HI); px(w1, 17, 2, LM_MID); px(w1, 17, 3, LM_SHD)
    # Cream-limestone impost blocks at arch springings (`y=10..12`)
    rect(w1, 5, 10, 9, 12, LM_TOP); rect(w1, 5, 11, 9, 12, LM_MID)
    rect(w1, 23, 10, 27, 12, LM_FACE); rect(w1, 23, 11, 27, 12, LM_SHD)
    # Alternating brick/limestone side jambs (`x=6..8` and `x=24..26`, `y=12..23`)
    for y in range(12, 23):
        is_stone = ((y - 12) // 4) % 2 == 1
        rect(w1, 6, y, 8, y + 1, LM_FACE if is_stone else BR_R4)
        rect(w1, 24, y, 26, y + 1, LM_SHD if is_stone else BR_R1)

    # Dark-oak arched frame + warm radial guild candlelight (`x=8..24, y=6..23`)
    rect(w1, 8, 9, 24, 23, W1)
    rect(w1, 9, 7, 23, 10, W1)
    rect(w1, 11, 6, 21, 8, W1)
    fill_warm_guild_glass(w1, 9, 9, 23, 22, velvet_drape=True)
    fill_warm_guild_glass(w1, 11, 7, 21, 10, velvet_drape=False)
    # Twin-arch timber mullion & transom
    rect(w1, 15, 7, 17, 22, W2); rect(w1, 15, 7, 16, 22, W4)
    rect(w1, 9, 14, 23, 16, W2); rect(w1, 9, 14, 23, 15, W4)
    # Subtle warm leaded diamond lattice glints on lower panes
    for lx, ly in [(11, 17), (13, 19), (18, 17), (20, 19)]:
        px(w1, lx, ly, W5)

    draw_limestone_sill(w1, 5, 22, 27)
    add_wall_shadow(w1)
    out.append(({"id": "bg_win_arch_lit_2w", "role": "window", "w": 2, "h": 2}, w1))

    # -------------------------------------------------------------------------
    # Window 2: `bg_win_balcony_2w.png` (2x2 = 32x32)
    # Wrought-iron Juliette balcony brick window + heritage green shutters + corbels!
    # -------------------------------------------------------------------------
    w2 = new_arr(2, 2)
    # Brick-and-limestone flat/relieving arch lintel + central keystone (`x=6..26, y=2..6`)
    rect(w2, 6, 3, 26, 6, BR_R4)
    for vx in (7, 11, 19, 23):
        rect(w2, vx, 3, vx + 2, 6, LM_TOP if vx < 16 else LM_MID)
    rect(w2, 5, 2, 27, 3, LM_HI); px(w2, 26, 2, LM_SHD)
    rect(w2, 14, 2, 18, 6, LM_HI); rect(w2, 16, 2, 18, 6, LM_FACE)  # keystone

    # Open Flemish heritage-green louvered wooden shutters (`x=4..8` & `x=24..28`, `y=6..23`)
    for sx, is_l in [(4, True), (24, False)]:
        rect(w2, sx, 6, sx + 4, 23, W1)
        rect(w2, sx + 1, 7, sx + 3, 22, SH_GR2 if is_l else SH_GR1)
        for sy in range(8, 22, 2):
            rect(w2, sx + 1, sy, sx + 3, sy + 1, SH_GR0)
        hx = sx + 3 if is_l else sx
        px(w2, hx, 8, I0); px(w2, hx, 19, I0)

    # Tall French double casement (`x=8..24, y=6..23`)
    rect(w2, 8, 6, 24, 23, W1)
    rect(w2, 9, 7, 23, 22, W3)
    fill_warm_guild_glass(w2, 10, 8, 22, 22, velvet_drape=True)
    rect(w2, 15, 7, 17, 22, W2); rect(w2, 15, 7, 16, 22, W5)
    rect(w2, 9, 12, 23, 13, W3)

    # Wrought-Iron Juliette Balcony Railing (`x=5..27, y=16..23`) — open vertical balusters so warm glow shines through!
    rect(w2, 5, 17, 27, 18, I3)  # sunlit top forged rail
    rect(w2, 5, 18, 27, 19, I0)  # rail shadow core
    # Brass corner finials
    px(w2, 5, 16, L3); px(w2, 6, 16, L2)
    px(w2, 25, 16, L3); px(w2, 26, 16, L2)
    # Vertical iron balusters + central gilded guild scroll medallion
    for bx in (5, 6, 9, 12, 15, 16, 19, 22, 25, 26):
        rect(w2, bx, 18, bx + 1, 23, I0 if bx not in (5, 25) else I2)
    # Gilded scrollwork center crest (`x=14..18, y=19..22`)
    px(w2, 14, 20, L2); px(w2, 15, 19, L3); px(w2, 16, 19, L4); px(w2, 17, 20, L2)
    px(w2, 15, 21, L2); px(w2, 16, 21, L3)

    # Projecting 3/4 Limestone Balcony Deck (`x=4..28, y=23..25`) + 3 Sculpted Stone Corbel Consoles (`y=25..28`)
    rect(w2, 4, 23, 28, 24, LM_HI)
    rect(w2, 4, 24, 28, 25, LM_MID); px(w2, 27, 24, LM_EDGE)
    rect(w2, 5, 25, 27, 26, SL_GROOVE)
    for cx0 in (6, 15, 24):
        rect(w2, cx0, 25, cx0 + 2, 28, LM_FACE if cx0 < 20 else LM_MID)
        px(w2, cx0 + 1, 27, LM_EDGE)

    add_wall_shadow(w2)
    out.append(({"id": "bg_win_balcony_2w", "role": "window", "w": 2, "h": 2}, w2))

    # -------------------------------------------------------------------------
    # Window 3: `bg_win_merchant_1w.png` (1x2 = 16x32)
    # Arched brick merchant single window (dark / daytime slate-navy glass)!
    # -------------------------------------------------------------------------
    w3 = new_arr(1, 2)
    # Polychrome brick & cream-limestone rounded arch (`x=2..14, y=3..9`)
    rect(w3, 3, 5, 13, 9, BR_R4)
    rect(w3, 4, 4, 12, 6, BR_HI1)
    # Alternating limestone voussoirs + central keystone (`x=7..9, y=3..6`)
    rect(w3, 7, 3, 9, 6, LM_HI); px(w3, 8, 4, LM_FACE)
    rect(w3, 3, 6, 5, 8, LM_TOP)
    rect(w3, 11, 6, 13, 8, LM_MID)
    # Limestone imposts at y=9..10
    rect(w3, 2, 9, 4, 11, LM_TOP)
    rect(w3, 12, 9, 14, 11, LM_MID)
    # Brick jambs (`y=11..22`)
    rect(w3, 2, 11, 4, 22, BR_R3)
    rect(w3, 12, 11, 14, 22, BR_R1)

    # Recessed dark-oak sash + calm daytime slate-navy glass (`x=4..12, y=6..22`)
    rect(w3, 3, 8, 13, 22, W1)
    rect(w3, 5, 6, 11, 9, W1)
    rect(w3, 4, 9, 12, 21, W3)
    fill_calm_day_glass(w3, 5, 9, 11, 21)
    rect(w3, 6, 7, 10, 9, G1); px(w3, 6, 7, G4)
    # Cross muntin
    rect(w3, 7, 7, 9, 21, W2); rect(w3, 7, 7, 8, 21, W4)
    rect(w3, 4, 14, 12, 16, W2); rect(w3, 4, 14, 12, 15, W4)

    draw_limestone_sill(w3, 2, 22, 14)
    add_wall_shadow(w3)
    out.append(({"id": "bg_win_merchant_1w", "role": "window", "w": 1, "h": 2}, w3))

    return out


# =============================================================================
# 6. FOUR DISTINCT ASSEMBLED HOUSE ARCHETYPES + COMBINATORIAL ESTIMATOR
# =============================================================================

def build_4_house_recipes() -> list[BuildingRecipe]:
    mids_2f = ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"]
    mids_1f = ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"]
    ruin_2f = ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA", "bg_wall_brick2f_mB"]
    ruin_1f = ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA", "bg_wall_slate1f_mB"]

    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # House 01: `house_01_narrow_shop` (6w x 8h)
    # Narrow 2-story Flemish merchant shop with stepped gable + 1F awning window + 2x2 door!
    # -------------------------------------------------------------------------
    stamps_01: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "bg_roof_l", "mids": ["bg_roof_mA"], "right": "bg_roof_r"},
        {"part": "bg_stepped_gable_4w", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "bg_wall_brick2f_l", "mids": mids_2f, "right": "bg_wall_brick2f_r"},
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 3},
        {"part": "bg_win_arch_lit_2w", "x": 3, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 6, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "bg_wall_slate1f_l", "mids": mids_1f, "right": "bg_wall_slate1f_r"},
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
    ]
    dev_01 = DoorEventSpec(
        x=3, y=6, w=2, h=2,
        cavity_part="cavity_arch_2x2",
        door_strip="door_arch_iron_strip",
        door_closed_part="door_arch_iron_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_01_narrow_shop",
        name="좁은 2층 플랑드르 적벽돌 상점 (6×8)",
        style="brick_guild",
        archetype="narrow_flemish_shop",
        mood="guild_shop_lit",
        width=6,
        height=8,
        stamps=tuple(stamps_01),
        door_events=(dev_01,),
        door={"dx": 3, "dy": 7, "w": 2, "h": 1},
        tags=("brick_guild", "layered-2l", "shop", "stepped-gable"),
        params={"w": 6, "stories": 2, "gable": "stepped"},
    ))

    # -------------------------------------------------------------------------
    # House 02: `house_02_stepped_guildhall` (10w x 12h)
    # Grand 3-story stepped-gable brick guildhall with Juliette balcony windows + twin chimneys!
    # -------------------------------------------------------------------------
    stamps_02: list[dict[str, Any]] = [
        # Roof (y=1..3) + Twin Brick Chimneys (y=0..1, stamped AFTER roof so lead flashing sits on ridge!) + Central Stepped Gable (x=3..6, y=1..3)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "bg_roof_l", "mids": ["bg_roof_mA"], "right": "bg_roof_r"},
        {"part": "bg_chimney_2x2", "x": 1, "y": 0},
        {"part": "bg_chimney_2x2", "x": 7, "y": 0},
        {"part": "bg_stepped_gable_4w", "x": 3, "y": 1},
        # 3F Registry Gallery (y=4..5): paired arched brick merchant 1w windows flanking central lit guild arch!
        {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "bg_wall_brick2f_l", "mids": mids_2f, "right": "bg_wall_brick2f_r"},
        {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 2, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 7, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 4},
        # Upper Stringcourse Band (y=6)
        {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        # 2F Piano Nobile Guild Hall (y=7..8): 3 symmetric wrought-iron Juliette balcony windows!
        {"macro": "wall_span", "x": 0, "y": 7, "w": 10, "left": "bg_wall_brick2f_l", "mids": list(reversed(mids_2f)), "right": "bg_wall_brick2f_r"},
        {"part": "bg_win_balcony_2w", "x": 1, "y": 7},
        {"part": "bg_win_balcony_2w", "x": 4, "y": 7},
        {"part": "bg_win_balcony_2w", "x": 7, "y": 7},
        # Lower Stringcourse Band (y=9)
        {"macro": "band_span", "x": 0, "y": 9, "w": 10, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        # 1F Rusticated Dark-Slate Ground Story (y=10..11): ashlar lit guild windows + lanterns + iron-bound arch portal!
        {"macro": "wall_span", "x": 0, "y": 10, "w": 10, "left": "bg_wall_slate1f_l", "mids": mids_1f, "right": "bg_wall_slate1f_r"},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 10},
        {"part": "addon_lantern_lit", "x": 3, "y": 10},
        {"part": "cavity_arch_2x2", "x": 4, "y": 10},
        {"part": "addon_lantern_lit", "x": 6, "y": 10},
        {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 10},
    ]
    dev_02 = DoorEventSpec(
        x=4, y=10, w=2, h=2,
        cavity_part="cavity_arch_2x2",
        door_strip="door_arch_iron_strip",
        door_closed_part="door_arch_iron_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_02_stepped_guildhall",
        name="3층 계단박공 적벽돌 대길드관 (10×12)",
        style="brick_guild",
        archetype="stepped_guildhall_3f",
        mood="balcony_noble_lit",
        width=10,
        height=12,
        stamps=tuple(stamps_02),
        door_events=(dev_02,),
        door={"dx": 4, "dy": 11, "w": 2, "h": 1},
        tags=("brick_guild", "layered-2l", "guildhall", "3-story", "stepped-gable"),
        params={"w": 10, "stories": 3, "gable": "stepped", "chimneys": 2},
    ))

    # -------------------------------------------------------------------------
    # House 03: `house_03_brick_inn` (12w x 9h)
    # Wide brick inn with 1F striped awnings + 2F oriel bays & arched brick windows + tavern double door!
    # -------------------------------------------------------------------------
    # Roof mids across x=2..9 (8 tiles): [mA, mA, mB(x=4 dormer), mA, mA, mB(x=7 dormer), mA, mA] -> 100% mirror-symmetric!
    inn_roof_mids = [
        "bg_roof_mA", "bg_roof_mA", "bg_roof_mB", "bg_roof_mA",
        "bg_roof_mA", "bg_roof_mB", "bg_roof_mA", "bg_roof_mA",
    ]
    stamps_03: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "bg_roof_l", "mids": inn_roof_mids, "right": "bg_roof_r"},
        {"part": "bg_chimney_2x2", "x": 2, "y": 0},
        {"part": "bg_chimney_2x2", "x": 8, "y": 0},
        # 2F Brick Wall (y=4..5): outer projecting Oriel Bays (x=1..2, 9..10) + inner Arched Brick Windows (x=4..5, 6..7)!
        {"macro": "wall_span", "x": 0, "y": 4, "w": 12, "left": "bg_wall_brick2f_l", "mids": mids_2f, "right": "bg_wall_brick2f_r"},
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 6, "y": 4},
        {"part": "tc_win_oriel_bay_2w", "x": 9, "y": 4},
        # Band (y=6)
        {"macro": "band_span", "x": 0, "y": 6, "w": 12, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        # 1F Dark-Slate Wall (y=7..8): Striped Awnings (x=1..2, 9..10) + Lanterns (x=4, 7) + Tavern Double Door (x=5..6)!
        {"macro": "wall_span", "x": 0, "y": 7, "w": 12, "left": "bg_wall_slate1f_l", "mids": mids_1f, "right": "bg_wall_slate1f_r"},
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
        {"part": "tc_win_shop_awning_2w", "x": 9, "y": 7},
    ]
    dev_03 = DoorEventSpec(
        x=5, y=7, w=2, h=2,
        cavity_part="cavity_double_2x2",
        door_strip="door_tavern_double_strip",
        door_closed_part="door_tavern_double_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_03_brick_inn",
        name="넓은 적벽돌 상단 여관·주점 (12×9)",
        style="brick_guild",
        archetype="wide_brick_inn",
        mood="inn_oriel_warm",
        width=12,
        height=9,
        stamps=tuple(stamps_03),
        door_events=(dev_03,),
        door={"dx": 5, "dy": 8, "w": 2, "h": 1},
        tags=("brick_guild", "layered-2l", "inn", "oriel-bay", "awning"),
        params={"w": 12, "stories": 2, "dormers": 2, "chimneys": 2},
    ))

    # -------------------------------------------------------------------------
    # House 04: `house_04_brick_ruin` (8w x 9h)
    # Abandoned weathered brick townhouse with `ruin_win_cracked_2w` & `ruin_win_boarded_2w` + weathered door!
    # -------------------------------------------------------------------------
    ruin_roof_mids = ["bg_roof_mA", "bg_roof_mA", "bg_roof_mB", "bg_roof_mA"]
    stamps_04: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "bg_roof_l", "mids": ruin_roof_mids, "right": "bg_roof_r"},
        {"part": "bg_chimney_2x2", "x": 1, "y": 0},
        # 2F Weathered Brick Wall (y=4..5): symmetric outer 2w cracked & boarded ruin windows!
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "bg_wall_brick2f_l", "mids": ruin_2f, "right": "bg_wall_brick2f_r"},
        {"part": "ruin_win_cracked_2w", "x": 1, "y": 4},
        {"part": "ruin_win_boarded_2w", "x": 5, "y": 4},
        # Band (y=6)
        {"macro": "band_span", "x": 0, "y": 6, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        # 1F Weathered Dark-Slate Wall (y=7..8): boarded + weathered arched door + cracked!
        {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "bg_wall_slate1f_l", "mids": ruin_1f, "right": "bg_wall_slate1f_r"},
        {"part": "ruin_win_boarded_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "ruin_win_cracked_2w", "x": 5, "y": 7},
    ]
    dev_04 = DoorEventSpec(
        x=3, y=7, w=2, h=2,
        cavity_part="cavity_arch_2x2",
        door_strip="door_arch_iron_strip",
        door_closed_part="door_arch_weathered_f0",
    )
    recipes.append(BuildingRecipe(
        id="house_04_brick_ruin",
        name="버려진 풍화 적벽돌 폐가 (8×9)",
        style="brick_guild",
        archetype="weathered_brick_ruin",
        mood="abandoned_ruin",
        width=8,
        height=9,
        stamps=tuple(stamps_04),
        door_events=(dev_04,),
        door={"dx": 3, "dy": 8, "w": 2, "h": 1},
        tags=("brick_guild", "layered-2l", "ruin", "weathered"),
        params={"w": 8, "stories": 2, "chimneys": 1},
    ))

    return recipes


def count_combinatorial_space() -> int:
    """Exact count of valid non-overlapping 2-layer `brick_guild` building recipes across widths, stories, crowns, moods & doors."""
    widths = [6, 8, 10, 12, 14]
    stories_opts = [1, 2, 3]
    roof_crowns = ["plain_hip", "dormer_hip", "stepped_gable", "chimney_l", "chimney_pair", "stepped_plus_twin_chimney"]
    moods = [
        "guild_arch_lit",
        "juliette_balcony_lit",
        "inn_oriel_awning",
        "merchant_daytime",
        "shuttered_closed",
        "cracked_abandoned",
        "boarded_ruin",
    ]
    win_patterns = ["sym_2w", "mixed_bifora", "flank"]
    doors = [("oak_1w", 1), ("arch_2w", 2), ("tavern_2w", 2)]

    total = 0
    for w, st, rc, _m, _wp, (_dn, dw) in itertools.product(
        widths, stories_opts, roof_crowns, moods, win_patterns, doors
    ):
        # Symmetry & architectural constraints
        if (w - dw) % 2 != 0 and w > 6:
            continue
        if w == 6 and dw != 2:
            continue
        if rc in ("chimney_pair", "stepped_plus_twin_chimney") and w < 8:
            continue
        if rc == "stepped_plus_twin_chimney" and w < 10:
            continue
        if st == 1 and rc == "stepped_plus_twin_chimney":
            continue
        total += 1
    return total


# =============================================================================
# 7. SHOWCASE SCENE, ANIMATED GIF, AND 3x/2x QA CONTACT SHEET RENDERERS
# =============================================================================

def render_house_on_grass(
    bldg_im: Image.Image,
    door_dev: DoorEventSpec,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 2,
    hero_offset_px: tuple[int, int] = (0, 0),
) -> Image.Image:
    """Render assembled building onto tiled Beodeul grass with 24x32 hero sprite for scale verification."""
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

    # Place 24x32 hero centered right in front of the doorway threshold (realistic scale!)
    door_cx = bx + door_dev.x * TILE_SIZE + (door_dev.w * TILE_SIZE) // 2
    door_bot_y = by + (door_dev.y + door_dev.h) * TILE_SIZE
    hx = door_cx - hero_im.width // 2 + hero_offset_px[0]
    hy = door_bot_y - hero_im.height + 10 + hero_offset_px[1]
    canvas.alpha_composite(hero_im, (hx, hy))
    return canvas


def scale_nn(im: Image.Image, factor: int) -> Image.Image:
    return im.resize((im.width * factor, im.height * factor), Image.Resampling.NEAREST)


def build_anim_house_03_gif(
    comp_03: CompiledLayeredBuilding,
    compiler: LayeredBuildingCompiler,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    """2x nearest-neighbor animated GIF of `house_03_brick_inn` showing its 4-frame tavern door swinging open/closed!"""
    dev = comp_03.recipe.door_events[0]
    strip = compiler.load_door_strip(dev.door_strip)
    fw = dev.w * TILE_SIZE
    fh = dev.h * TILE_SIZE

    # Ping-pong 4-frame door cycle: closed -> 1/3 -> 2/3 -> full open -> 2/3 -> 1/3
    seq = [0, 1, 2, 3, 3, 2, 1, 0]
    durations = [520, 140, 140, 480, 320, 140, 140, 420]
    frames_rgb: list[Image.Image] = []

    for fi in seq:
        door_frame = strip.crop((fi * fw, 0, (fi + 1) * fw, fh))
        bldg_frame = comp_03.cavity_image.copy()
        bldg_frame.alpha_composite(door_frame, (dev.x * TILE_SIZE, dev.y * TILE_SIZE))
        # Place hero slightly to the left-front of the double door so the full dark cavity + swinging leaves are unobstructed!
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


def build_walls_parts_qa_sheet(parts: list[tuple[dict[str, Any], np.ndarray]], out_path: Path) -> None:
    """3x zoomed contact sheet of all 20 `brick_guild` modular parts + seamless 4-bay wall/roof swatch strips!"""
    zoom = 3
    bg_col = (30, 32, 38, 255)
    card_bg = (42, 45, 54, 255)
    checker_a = (54, 58, 68, 255)
    checker_b = (46, 49, 58, 255)
    font_title = _load_font(16)
    font_lbl = _load_font(11)

    part_map = {p["id"]: Image.fromarray(arr, mode="RGBA") for p, arr in parts}

    # Build a 3x zoomed composite swatch showing l + mA + mB + mA + r seamless assembly!
    swatch_w, swatch_h = 5 * TILE_SIZE, 8 * TILE_SIZE
    swatch = Image.new("RGBA", (swatch_w, swatch_h), TR)
    # Roof (y=0..2): l(2w) + mB(1w) + r(2w) = 5w!
    swatch.alpha_composite(part_map["bg_roof_l"], (0, 0))
    swatch.alpha_composite(part_map["bg_roof_mB"], (2 * 16, 0))
    swatch.alpha_composite(part_map["bg_roof_r"], (3 * 16, 0))
    # 2F Brick Wall (y=3..4): l + mA + mB + mA + r
    for idx, pid in enumerate(["bg_wall_brick2f_l", "bg_wall_brick2f_mA", "bg_wall_brick2f_mB", "bg_wall_brick2f_mA", "bg_wall_brick2f_r"]):
        swatch.alpha_composite(part_map[pid], (idx * 16, 3 * 16))
    # Band (y=5)
    for idx, pid in enumerate(["bg_band_l", "bg_band_m", "bg_band_m", "bg_band_m", "bg_band_r"]):
        swatch.alpha_composite(part_map[pid], (idx * 16, 5 * 16))
    # 1F Slate Wall (y=6..7)
    for idx, pid in enumerate(["bg_wall_slate1f_l", "bg_wall_slate1f_mA", "bg_wall_slate1f_mB", "bg_wall_slate1f_mA", "bg_wall_slate1f_r"]):
        swatch.alpha_composite(part_map[pid], (idx * 16, 6 * 16))

    canvas_w = 1180
    canvas_h = 820
    sheet = Image.new("RGBA", (canvas_w, canvas_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (20, 14),
        "STYLE PACK 1: brick_guild | 20 Modular Parts & Seamless Swatch QA (3x Nearest-Neighbor, pv=0, av=0)",
        fill=(244, 221, 204, 255),
        font=font_title,
    )

    def paste_card(im: Image.Image, label: str, x0: int, y0: int, box_w: int, box_h: int) -> None:
        draw.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=6, fill=card_bg, outline=(82, 86, 100, 255))
        zim = scale_nn(im, zoom)
        ix = x0 + (box_w - zim.width) // 2
        iy = y0 + 24 + (box_h - 30 - zim.height) // 2
        # Subtle transparency checkerboard behind part
        for cy in range(0, zim.height, 12):
            for cx in range(0, zim.width, 12):
                cc = checker_a if ((cx // 12 + cy // 12) % 2 == 0) else checker_b
                draw.rectangle([ix + cx, iy + cy, min(ix + zim.width, ix + cx + 12), min(iy + zim.height, iy + cy + 12)], fill=cc)
        sheet.alpha_composite(zim, (ix, iy))
        draw.text((x0 + 8, y0 + 6), label, fill=(220, 224, 232, 255), font=font_lbl)

    # Row 1: 2F Brick Walls (4) + 1F Slate Walls (4)
    row1_ids = [
        "bg_wall_brick2f_l", "bg_wall_brick2f_mA", "bg_wall_brick2f_mB", "bg_wall_brick2f_r",
        "bg_wall_slate1f_l", "bg_wall_slate1f_mA", "bg_wall_slate1f_mB", "bg_wall_slate1f_r",
    ]
    for i, pid in enumerate(row1_ids):
        paste_card(part_map[pid], pid.replace("bg_", ""), 20 + i * 142, 48, 134, 140)

    # Row 2: Bands (3) + Custom Windows (3) + Twin Chimney (1)
    row2_specs = [
        ("bg_band_l", 110), ("bg_band_m", 110), ("bg_band_r", 110),
        ("bg_win_arch_lit_2w", 165), ("bg_win_balcony_2w", 165), ("bg_win_merchant_1w", 140),
        ("bg_chimney_2x2", 165),
    ]
    cx = 20
    for pid, bw in row2_specs:
        paste_card(part_map[pid], pid.replace("bg_", ""), cx, 204, bw, 148)
        cx += bw + 12

    # Row 3: Roofs (4) + Stepped Flemish Gable (1) + Seamless 5x8 Wall/Roof Swatch (1)
    row3_specs = [
        ("bg_roof_l", 145), ("bg_roof_mA", 110), ("bg_roof_mB", 110), ("bg_roof_r", 145),
        ("bg_stepped_gable_4w", 240),
    ]
    cx = 20
    for pid, bw in row3_specs:
        paste_card(part_map[pid], pid.replace("bg_", ""), cx, 368, bw, 200)
        cx += bw + 12

    # Seamless 5x8 wall+band+roof swatch on the right (3x = 240x384!)
    paste_card(swatch, "seamless_5x8_swatch (3x)", 836, 368, 320, 432)

    # Bottom-left info summary box + 3x window-on-brick test preview!
    win_preview = Image.new("RGBA", (9 * 16, 2 * 16), TR)
    for idx in range(9):
        pid = "bg_wall_brick2f_l" if idx == 0 else ("bg_wall_brick2f_r" if idx == 8 else ("bg_wall_brick2f_mA" if idx % 2 == 1 else "bg_wall_brick2f_mB"))
        win_preview.alpha_composite(part_map[pid], (idx * 16, 0))
    win_preview.alpha_composite(part_map["bg_win_arch_lit_2w"], (1 * 16, 0))
    win_preview.alpha_composite(part_map["bg_win_balcony_2w"], (4 * 16, 0))
    win_preview.alpha_composite(part_map["bg_win_merchant_1w"], (7 * 16, 0))
    paste_card(win_preview, "custom_windows_on_flemish_brick (3x)", 20, 584, 800, 216)

    sheet.save(out_path)


def build_houses_showcase_qa_sheet(
    house_scenes_1x: list[tuple[str, str, Image.Image]],
    out_path: Path,
) -> None:
    """2x2 grid contact sheet of all 4 assembled houses on Beodeul grass with 24x32 hero (2x nearest-neighbor)!"""
    zoom = 2
    bg_col = (26, 29, 34, 255)
    card_bg = (36, 42, 48, 255)
    font_title = _load_font(16)
    font_lbl = _load_font(13)

    scaled = [(hid, title, scale_nn(im, zoom)) for hid, title, im in house_scenes_1x]
    col_w = max(im.width for _, _, im in scaled) + 40
    row_h = max(im.height for _, _, im in scaled) + 54

    canvas_w = col_w * 2 + 48
    canvas_h = row_h * 2 + 72
    sheet = Image.new("RGBA", (canvas_w, canvas_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (20, 14),
        "STYLE PACK 1: brick_guild | 4 Assembled 2-Layer RPG Maker Archetypes on Beodeul Grass + 24x32 Hero (2x)",
        fill=(244, 221, 204, 255),
        font=font_title,
    )

    for idx, (hid, title, zim) in enumerate(scaled):
        gx = idx % 2
        gy = idx // 2
        x0 = 16 + gx * (col_w + 16)
        y0 = 48 + gy * (row_h + 12)
        draw.rounded_rectangle([x0, y0, x0 + col_w, y0 + row_h], radius=8, fill=card_bg, outline=(78, 88, 96, 255))
        draw.text((x0 + 12, y0 + 8), f"{hid}  [{zim.width // (16 * zoom)}x{zim.height // (16 * zoom)} scene]", fill=(235, 238, 242, 255), font=font_lbl)
        ix = x0 + (col_w - zim.width) // 2
        iy = y0 + 34 + (row_h - 42 - zim.height) // 2
        sheet.alpha_composite(zim, (ix, iy))

    sheet.save(out_path)


# =============================================================================
# MAIN EXECUTION & STRICT VALIDATION
# =============================================================================

def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    all_parts: list[tuple[dict[str, Any], np.ndarray]] = []
    all_parts.extend(build_brick_2f_walls())
    all_parts.extend(build_slate_1f_walls())
    all_parts.extend(build_bands())
    all_parts.extend([
        ({"id": "bg_roof_l", "role": "roof_left", "w": 2, "h": 3}, build_roof_end("l")),
        ({"id": "bg_roof_mA", "role": "roof_mid", "w": 1, "h": 3}, build_roof_mid(with_dormer=False)),
        ({"id": "bg_roof_mB", "role": "roof_mid", "w": 1, "h": 3}, build_roof_mid(with_dormer=True)),
        ({"id": "bg_roof_r", "role": "roof_right", "w": 2, "h": 3}, build_roof_end("r")),
        ({"id": "bg_stepped_gable_4w", "role": "gable_front", "w": 4, "h": 3}, build_stepped_gable_4w()),
        ({"id": "bg_chimney_2x2", "role": "chimney_topdown", "w": 2, "h": 2}, build_chimney_2x2()),
    ])
    all_parts.extend(build_custom_windows())

    # Verify opaque requirement on mA/mB walls & band_m
    must_be_opaque = {
        "bg_wall_brick2f_mA", "bg_wall_brick2f_mB",
        "bg_wall_slate1f_mA", "bg_wall_slate1f_mB",
        "bg_band_m",
    }

    pv_errors = 0
    part_entries: list[dict[str, Any]] = []
    print(f"=== Validating {len(all_parts)} `brick_guild` Modular Parts ===")
    for pdef, arr in all_parts:
        pid = pdef["id"]
        fname = f"{pid}.png"
        fpath = PARTS_DIR / fname
        Image.fromarray(arr, mode="RGBA").save(fpath)

        if pid in must_be_opaque:
            assert (arr[:, :, 3] == 255).all(), f"{pid} MUST be 100% opaque!"

        rep = verify_part_image(fpath, PALETTE, max_interior_dark0_ratio=0.28)
        role_errs = verify_part_role_rules({**pdef, "file": fname}, fpath, PALETTE)
        pv_errors += rep.palette_violations + rep.alpha_violations + rep.pure_black_pixels
        if not rep.ok or role_errs:
            raise AssertionError(f"Part {pid} failed gates: rep={rep.errors}, role={role_errs}")

        print(
            f"  [OK] {fname:26s} {rep.width:2d}x{rep.height:2d}  "
            f"cols={rep.unique_colors:2d}  pv={rep.palette_violations}  av={rep.alpha_violations}  "
            f"dark0={rep.interior_dark0_ratio:.3f}"
        )
        part_entries.append({**pdef, "file": fname})

    # Write local kit.json inside owned output dir so LayeredBuildingCompiler compiles cleanly
    kit_path = OUT_ROOT / "kit.json"
    kit_doc = {
        "id": "brick_guild",
        "name": "붉은 적벽돌 · 길드 상가",
        "partsDir": "parts",
        "parts": part_entries,
    }
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Initialize v3 2-Layer Compiler & register shared `parts_v2`
    compiler = LayeredBuildingCompiler(kit_path)
    compiler.parts_v2_dir = PARTS_V2_DIR
    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = PARTS_V2_DIR / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_4_house_recipes()
    overlap_errors = 0
    house_manifest_list: list[dict[str, Any]] = []
    house_scenes_1x: list[tuple[str, str, Image.Image]] = []
    comp_map: dict[str, CompiledLayeredBuilding] = {}

    print("\n=== Compiling 4 Distinct 2-Layer RPG Maker House Archetypes ===")
    for rec in recipes:
        o_errs = compiler.verify_no_opening_overlap(rec)
        overlap_errors += len(o_errs)
        if o_errs:
            raise AssertionError(f"Overlap errors in {rec.id}: {o_errs}")

        comp = compiler.compile_recipe(rec, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{rec.id}: 2-layer pixel_diff_vs_flat={comp.pixel_diff_vs_flat} != 0"

        # Validate the assembled building sprite (prior to grass/hero overlay) against locked palette!
        tmp_bldg_check = OUT_ROOT / f"_tmp_{rec.id}.png"
        comp.closed_door_image.save(tmp_bldg_check)
        brep = verify_part_image(tmp_bldg_check, PALETTE, max_interior_dark0_ratio=0.28)
        tmp_bldg_check.unlink(missing_ok=True)
        pv_errors += brep.palette_violations + brep.alpha_violations + brep.pure_black_pixels
        if not brep.ok:
            raise AssertionError(f"Compiled building {rec.id} failed palette/dark0 check: {brep.errors}")

        # Render showcase PNG on Beodeul grass with 24x32 hero (2x nearest-neighbor for crisp viewing)
        hero_off = (-18, 4) if rec.id == "house_03_brick_inn" else (-14, 4)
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
            "doorEvent": dataclasses.asdict(rec.door_events[0]) if hasattr(sys.modules[__name__], "dataclasses") else {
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
            f"  [OK] {rec.id:28s} ({rec.width:2d}x{rec.height:2d} tiles)  "
            f"lo={comp.lower_only_cells:2d}  up={comp.upper_only_cells:2d}  dual={comp.dual_layer_cells:2d}  "
            f"comp_fb={comp.fallback_composite_cells}  diff={comp.pixel_diff_vs_flat}  dark0={brep.interior_dark0_ratio:.3f}"
        )

    # Build 2x animated GIF of house_03_brick_inn
    gif_path = OUT_ROOT / "anim_house_03.gif"
    build_anim_house_03_gif(comp_map["house_03_brick_inn"], compiler, grass_tile, hero_im, gif_path)

    # Build QA contact sheets
    walls_qa_path = OUT_ROOT / "walls_parts_qa.png"
    build_walls_parts_qa_sheet(all_parts, walls_qa_path)

    houses_qa_path = OUT_ROOT / "houses_showcase_qa.png"
    build_houses_showcase_qa_sheet(house_scenes_1x, houses_qa_path)

    est_sets = count_combinatorial_space()
    manifest = {
        "style": "brick_guild",
        "title": "붉은 적벽돌 · 길드 상가",
        "partsCount": len(all_parts),
        "unique2LayerTilesFor4Houses": atlas.total_tiles,
        "estimatedCombinatorialSets": est_sets,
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
