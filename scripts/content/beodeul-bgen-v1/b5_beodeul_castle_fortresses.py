#!/usr/bin/env python3
"""Beodeul (`버들항`) B5 Castle & Fortress Masonry Kit (`cf_*`) — Adversarial VQA Remaster.

Modeled directly on `harness/building-gen/references/{gatehouse,great-hall,manor,thouse}.png`
to satisfy `FINAL_SYSTEM` charges `1~8` (true 3/4 top surfaces on ALL towers, ramparts, curtain walls,
skybridges, bastions, terraces, and projecting gatehouses), `P1~P10`, and `C1~C8`:
  17. `bd-bgen-granite-royal-citadel`      (`cloister_quad`,     XL 18x14)
      - True 4-sided quadrangle with visible N, S, E, and W 3/4 paved stone rampart walkways (`allure`),
        `great-hall.png` 3/4 box-deck corner towers (`16px` horizontal roof floor + stairwell hatch +
        north/south merlons), `36px`-deep 3/4 hipped indigo-slate Donjon crown (`>=24px` side eaves),
        `20px` 3/4 hipped slate keep-gatehouse roof, and `6px` 3D barrel-vault barbican tunnel.
  18. `bd-bgen-basalt-ironclad-keep`       (`skybridge_twin`,    XL 16x13)
      - Steep `36px` 3/4 dark-slate Fortress Hip Roofs on both keep wings, `16px`-deep horizontal
        basalt tower decks with 3/4 elliptical-bowl cresset braziers, `16px`-deep cobbled 3/4 skybridge
        allure deck with level piers (`0` jagged pier notch), `20px` 3/4 armored gatehouse hood roof +
        bespoke riveted steel blast doors (`botLum <= 40`), and recessed 3D vaulted armory arcade.
  19. `bd-bgen-sandstone-frontier-bastion` (`terrace_acropolis`, XL 16x13)
      - `16px`-deep 3/4 sandstone cannon/brazier deck on the foreground bastion, `14px`-deep sunlit
        horizontal paved sandstone terrace floor behind south merlons, 3/4 stepped stair cheek walls,
        `20px` 3/4 terracotta gatehouse roof + desert-bronze double doors, `24px` West hip side eave,
        and `8px/side` overhanging 5-storey beacon pavilion watchtower (`a/b` varied shafts).
  20. `bd-bgen-crimson-garrison-castle`    (`courtyard_u`,       XL 16x13)
      - Steep `56px` (`H/W=0.97`) `gatehouse.png`-grade conical indigo-slate spires overhanging `46px`
        curved `◡` crimson-brick drums (`6px/side` overhang), windows & arrow-slits curved along `sag(x)`
        (`0` flat sills!), main slate roof tucked cleanly behind towers with 3/4 receding dormers,
        dark granite cylinder plinths, and `great-hall.png` `20px` 3/4 slate gatehouse roof + Tudor gates.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = ROOT / "harness" / "building-gen"
THIS_DIR = Path(__file__).resolve().parent
for p in (str(BGEN_ROOT), str(THIS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from building_gen.assemble import AssembledCompound, assemble_compound  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image  # noqa: E402

import b2_beodeul_noble_citadel as B2  # noqa: E402

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
OUT_ROOT = ROOT / "tiledata" / "beodeul-city" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
SCENES_DIR = OUT_ROOT / "scenes"
META_B1_PATH = OUT_ROOT / "meta_b1.json"
META_B2_PATH = OUT_ROOT / "meta_b2.json"
META_B3_PATH = OUT_ROOT / "meta_b3.json"
META_B4_PATH = OUT_ROOT / "meta_b4.json"
META_B5_PATH = OUT_ROOT / "meta_b5.json"

CHIPSET_PATH = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"

BL = B2.BL
BK = [(0x70, 0x3F, 0x57, 255)]
GD = B2.GD
GR = B2.GR
GY = B2.GY
PL = B2.PL
RD = B2.RD
TL = B2.TL
TC = B2.TC


def _hash2(a: int, b: int, seed: int = 17) -> int:
    v = (a * 73856093) ^ (b * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


def fill_rect(px: Any, w: int, h: int, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for yy in range(max(0, y0), min(h, y1 + 1)):
        for xx in range(max(0, x0), min(w, x1 + 1)):
            px[xx, yy] = c


# Irregular 32px vertical course table (`6+5+6+5+5+5 = 32px`) + multi-length broken-course joints!
_COURSE_ENDS_32 = (6, 11, 17, 22, 27, 32)
_JOINTS_A = (
    (10,),
    (4, 13),
    (8,),
    (3, 12),
    (11,),
    (5, 14),
)
_JOINTS_B = (
    (5, 14),
    (9,),
    (3, 12),
    (8,),
    (4, 13),
    (10,),
)


def _irregular_course_cell(x: int, y: int, *, alt: bool = False) -> tuple[int, int, int, bool, bool, int]:
    """Return `(course_idx, ry, ch, is_h_mortar, is_v_mortar, block_id)` for organic broken-course ashlar."""
    y32 = y % 32
    band32 = y // 32
    prev = 0
    c_idx = 0
    for idx, end_y in enumerate(_COURSE_ENDS_32):
        if y32 < end_y:
            c_idx = idx
            ry = y32 - prev
            ch = end_y - prev
            break
        prev = end_y
    else:
        c_idx, ry, ch = 5, 0, 5

    use_b = alt ^ ((band32 % 2) == 1)
    j_table = _JOINTS_B if use_b else _JOINTS_A
    joints = j_table[c_idx]
    xm = x % 16
    tile_x = x // 16
    is_h_m = ry == ch - 1
    is_v_m = xm in joints
    seg = 0
    for jx in joints:
        if xm > jx:
            seg += 1
    global_seg = tile_x * len(joints) + seg
    blk_id = _hash2(global_seg, band32 * 6 + c_idx, 97 if alt else 43)
    is_left_arris = any(xm == (jx + 1) % 16 for jx in joints)
    return c_idx, ry, ch, is_h_m, is_v_m, (blk_id * 2 + (1 if is_left_arris else 0))


# ===========================================================================
# 4 Distinct `gatehouse.png`-Grade Fortress Masonry Pixel Shaders
# ===========================================================================


def granite_boss_pixel(
    x: int,
    y: int,
    *,
    w: int = 16,
    alt: bool = False,
    left_quoin: bool = False,
    right_quoin: bool = False,
    shade_bias: int = 0,
) -> tuple[int, int, int, int]:
    """Texture 1: Irregular Dressed Pale-Granite Ashlar (`화강암 마름돌 성벽`)."""
    if left_quoin and x < 6:
        q_row = y // 6
        q_w = 6 if (q_row % 2 == 0) else 4
        if x < q_w:
            ry = y % 6
            if x == 0:
                return GY[10]
            if ry == 5 or x == q_w - 1:
                return GY[12]
            if ry == 0 or x == 1:
                return GY[25]
            return GY[23] if ry < 4 else GY[19]
    if right_quoin and x >= w - 6:
        q_row = y // 6
        q_w = 6 if (q_row % 2 == 0) else 4
        if x >= w - q_w:
            ry = y % 6
            if x == w - 1:
                return GY[7]
            if ry == 5 or x == w - q_w:
                return GY[10]
            if ry == 0:
                return GY[21]
            return GY[17] if x < w - 2 else GY[14]

    _ci, ry, ch, is_hm, is_vm, bid = _irregular_course_cell(x, y, alt=alt)
    is_left_arris = (bid & 1) == 1
    blk = bid >> 1
    tone = ((blk % 4) - 1) + shade_bias

    if is_hm:
        return GY[max(8, min(19, 12 + shade_bias))]
    if is_vm:
        return GY[max(9, min(20, 13 + shade_bias))]
    if ry == 0:
        return GY[max(15, min(25, 24 + min(1, tone)))]
    if is_left_arris:
        return GY[max(15, min(25, 23 + min(1, tone)))]
    if ry == ch - 2:
        return GY[max(11, min(21, 16 + tone))]
    hv = _hash2(x, y, 109) % 19
    if hv == 0:
        return PL[10] if shade_bias >= 0 else GY[max(12, min(22, 18 + tone))]
    return GY[max(13, min(24, 19 + tone))]


def basalt_iron_pixel(
    x: int,
    y: int,
    *,
    w: int = 16,
    alt: bool = False,
    left_quoin: bool = False,
    right_quoin: bool = False,
    shade_bias: int = 0,
) -> tuple[int, int, int, int]:
    """Texture 2: 16px-Periodic Seamless Volcanic Basalt Ashlar (`0` tile-seam mid-brick butt-splices, `0` 1px course steps, `0` 5x5 flat blocks!)."""
    y16 = y % 16
    course4 = y16 // 4
    ry = y16 % 4

    if left_quoin and x < 6:
        q_w = 5 if (course4 in (0, 1)) else 3
        if x == 0:
            return BL[1]
        if x < q_w:
            if (course4 in (1, 3)) and ry == 3:
                return BL[1]
            if (course4 in (0, 2)) and ry == 0:
                return GY[14]
            if x == 1:
                return GY[13] if ry < 2 else GY[10]
            return GY[11] if (course4 in (0, 2) or ry == 0) else (GY[8] if ry < 3 else GY[6])
        if x == q_w:
            return BL[1] if ry == 3 else BL[2]

    if right_quoin and x >= w - 6:
        q_w = 5 if (course4 in (0, 1)) else 3
        if x == w - 1:
            return BL[1]
        if x >= w - q_w:
            if (course4 in (1, 3)) and ry == 3:
                return BL[1]
            if (course4 in (0, 2)) and ry == 0:
                return GY[11]
            if x == w - 2:
                return GY[6] if ry < 2 else GY[4]
            return GY[9] if (course4 in (0, 2) or ry == 0) else (GY[7] if ry < 3 else GY[5])
        if x == w - 1 - q_w:
            return BL[1] if ry == 3 else BL[2]

    xm = x % 16
    if ry == 3:
        return BL[1]

    if course4 == 0:
        if xm in (7, 15):
            return BL[2]
        is_first = xm < 7
        pos = xm if is_first else (xm - 8)
        blk = (1 if alt else 0) + (0 if is_first else 2)
        in_fleck = pos in (3, 4) and (blk % 2 == 0)
    elif course4 == 1:
        if xm in (3, 11):
            return BL[2]
        if 4 <= xm <= 10:
            pos = xm - 4
            blk = 2 if alt else 0
            in_fleck = pos in (3, 4)
        else:
            # Wrap-around stretcher across `xm=15|0`: identical `blk=1` & identical color at `xm=15` (`pos=3`) and `xm=0` (`pos=4`)!
            pos = (xm - 12) if xm >= 12 else (xm + 4)
            blk = 1
            in_fleck = pos in (1, 2)
    elif course4 == 2:
        if xm in (9, 15):
            return BL[2]
        is_first = xm < 9
        pos = xm if is_first else (xm - 10)
        blk = (2 if alt else 1) if is_first else (0 if alt else 3)
        in_fleck = pos in (4, 5) if is_first else (pos == 2)
    else:
        if xm in (5, 12):
            return BL[2]
        if 6 <= xm <= 11:
            pos = xm - 6
            blk = 0 if alt else 3
            in_fleck = pos in (2, 3)
        else:
            # Wrap-around stretcher across `xm=15|0`: identical `blk=2` & identical color at `xm=15` (`pos=2`) and `xm=0` (`pos=3`)!
            pos = (xm - 13) if xm >= 13 else (xm + 3)
            blk = 2
            in_fleck = pos in (5, 6)

    tone = (blk % 4) + shade_bias
    if ry == 0:
        return GY[max(6, min(15, 10 + tone))]
    if ry == 1:
        if pos == 0:
            return GY[max(6, min(15, 10 + tone))]
        if in_fleck:
            return BL[3] if shade_bias >= 0 else BL[2]
        return GY[max(4, min(12, 7 + tone))]
    return GY[max(3, min(10, 5 + max(0, tone)))]


def sandstone_rampart_pixel(
    x: int,
    y: int,
    *,
    w: int = 16,
    alt: bool = False,
    left_quoin: bool = False,
    right_quoin: bool = False,
    shade_bias: int = 0,
) -> tuple[int, int, int, int]:
    """Texture 3: Irregular Warm Ochre-Sandstone Ashlar (`황토·사암 거석 성벽`)."""
    if left_quoin and x < 6:
        q_row = y // 6
        q_w = 6 if (q_row % 2 == 0) else 4
        if x < q_w:
            ry = y % 6
            if x == 0 or ry == 5 or x == q_w - 1:
                return TC[7]
            if ry == 0 or x == 1:
                return PL[7]
            return TC[23] if ry < 4 else TC[18]
    if right_quoin and x >= w - 6:
        q_row = y // 6
        q_w = 6 if (q_row % 2 == 0) else 4
        if x >= w - q_w:
            ry = y % 6
            if x == w - 1 or ry == 5 or x == w - q_w:
                return TC[4]
            if ry == 0:
                return TC[19]
            return TC[14] if x < w - 2 else TC[9]

    _ci, ry, ch, is_hm, is_vm, bid = _irregular_course_cell(x, y, alt=alt)
    is_left_arris = (bid & 1) == 1
    blk = bid >> 1

    if shade_bias < 0:
        if is_hm or is_vm:
            return TC[4]
        if ry == 0:
            return TC[15]
        return TC[12] if (blk % 2 == 0) else TC[9]

    if is_hm:
        return TC[8]
    if is_vm:
        return TC[10]
    if ry == 0:
        return PL[6] if (blk % 2 == 0) else TC[23]
    if is_left_arris:
        return TC[23]
    if ry == ch - 2:
        return TC[15] if (blk % 2 == 0) else TC[13]
    return TC[23] if (blk % 3 == 0) else (TC[20] if (blk % 3 == 1) else TC[18])


def crimson_brick_pixel(
    x: int,
    y: int,
    *,
    w: int = 16,
    alt: bool = False,
    left_quoin: bool = False,
    right_quoin: bool = False,
    shade_bias: int = 0,
) -> tuple[int, int, int, int]:
    """Texture 4: Calm Flemish-Bond Crimson Fortress Brick + Square-Corner Pale Quoins."""
    if left_quoin:
        q_row = y // 6
        q_w = 6 if (q_row % 2 == 0) else 4
        if x < q_w:
            ry = y % 6
            if x == 0 or ry == 5 or x == q_w - 1:
                return GY[10]
            if ry == 0 or x == 1:
                return GY[25]
            return GY[23] if ry < 4 else GY[19]
    if right_quoin:
        q_row = y // 6
        q_w = 6 if (q_row % 2 == 0) else 4
        if x >= w - q_w:
            ry = y % 6
            if x == w - 1 or ry == 5 or x == w - q_w:
                return GY[8]
            if ry == 0:
                return GY[21]
            return GY[17] if x < w - 2 else GY[13]

    course = y // 4
    ry = y % 4
    stag = (8 if (course % 2 == 1) else 0) + (4 if alt else 0)
    bx = (x + stag) % 16
    is_v_joint = bx in (9, 15)
    blk = _hash2((x + stag) // 8, course, 409)

    if shade_bias < 0:
        if ry == 3 or is_v_joint:
            return RD[1]
        return RD[8] if (blk % 2 == 0) else RD[5]

    if ry == 3:
        return RD[4] if (x + course) % 5 != 0 else BK[0]
    if is_v_joint:
        return BK[0] if ry == 1 else RD[5]
    if ry == 0:
        return RD[14] if (blk % 3 != 2) else RD[12]
    if ry == 2:
        return RD[8] if (blk % 2 == 0) else RD[6]
    return RD[13] if (blk % 3 == 0) else (RD[11] if (blk % 3 == 1) else BK[0])


def _wall_px(
    style: str,
    x: int,
    y: int,
    *,
    w: int = 16,
    alt: bool = False,
    left_quoin: bool = False,
    right_quoin: bool = False,
    shade_bias: int = 0,
) -> tuple[int, int, int, int]:
    if style == "granite":
        return granite_boss_pixel(x, y, w=w, alt=alt, left_quoin=left_quoin, right_quoin=right_quoin, shade_bias=shade_bias)
    if style == "basalt":
        return basalt_iron_pixel(x, y, w=w, alt=alt, left_quoin=left_quoin, right_quoin=right_quoin, shade_bias=shade_bias)
    if style == "sandstone":
        return sandstone_rampart_pixel(x, y, w=w, alt=alt, left_quoin=left_quoin, right_quoin=right_quoin, shade_bias=shade_bias)
    return crimson_brick_pixel(x, y, w=w, alt=alt, left_quoin=left_quoin, right_quoin=right_quoin, shade_bias=shade_bias)


def _deck_slab_px(style: str, x: int, y: int, *, in_shadow: bool = False) -> tuple[int, int, int, int]:
    """Horizontal 3/4 stone fighting-deck (`allure`) paving — calm broad flagstones distinct from vertical wall bricks!"""
    ry = y % 5
    row = y // 5
    stag = (row % 2) * 6
    is_joint = (ry == 4) or (((x + stag) % 12) == 0)
    hv = _hash2((x + stag) // 6, row, 521)

    if style == "granite":
        if in_shadow:
            return GY[9] if is_joint else (GY[13] if hv % 2 == 0 else GY[12])
        return GY[16] if is_joint else (PL[11] if (ry == 0 and hv % 3 == 0) else (PL[10] if hv % 2 == 0 else GY[21]))
    if style == "basalt":
        if in_shadow:
            return GY[1] if is_joint else (GY[4] if (hv + y) % 2 == 0 else GY[3])
        return GY[4] if is_joint else (GY[12] if (ry == 0 and hv % 3 == 0) else (GY[10] if hv % 2 == 0 else GY[8]))
    if style == "sandstone":
        if in_shadow:
            return TC[6] if is_joint else (TC[11] if (hv + y) % 2 == 0 else TC[9])
        return TC[14] if is_joint else (TC[23] if (ry == 0 and hv % 3 == 0) else (TC[22] if hv % 2 == 0 else TC[20]))
    if in_shadow:
        return GY[9] if is_joint else GY[13]
    return GY[16] if is_joint else (PL[10] if hv % 2 == 0 else GY[21])


# ===========================================================================
# Shared Fortress Architectural Builders (`gatehouse.png` & `great-hall.png`)
# ===========================================================================


def _paint_plinth_base(
    px: Any,
    w: int,
    h: int,
    style: str,
    *,
    y0: int = 22,
    left_edge: bool = False,
    right_edge: bool = False,
    alt: bool = False,
) -> None:
    stag_off = 5 if alt else 0
    for y in range(y0, h):
        dy = y - y0
        for x in range(w):
            xm = x + stag_off
            if style == "granite":
                if dy == 0:
                    c = GY[23]
                elif dy == 1:
                    c = GY[15]
                elif y >= h - 2:
                    c = GY[1] if y == h - 1 else (GR[0] if (xm + y) % 13 == 0 else GY[3])
                else:
                    c = GY[10] if ((xm + (dy // 4) * 5) % 9 != 8 and dy % 4 != 3) else GY[5]
                if left_edge and x == 0:
                    c = GY[4]
                if right_edge and x == w - 1:
                    c = GY[1]
            elif style == "basalt":
                if dy == 0:
                    c = GY[12]
                elif dy == 1:
                    c = BL[2]
                elif y >= h - 2:
                    c = BL[0] if y == h - 1 else BL[1]
                else:
                    is_bpj = (dy % 4 == 3) or (((xm + (dy // 4) * 5) % 9) == 8)
                    blk_bp = _hash2((xm + (dy // 4) * 5) // 4, dy // 4, 313) % 3
                    c = BL[2] if is_bpj else (GY[7] if blk_bp == 0 else (GY[5] if blk_bp == 1 else BL[3]))
                if left_edge and x == 0:
                    c = BL[1]
                if right_edge and x == w - 1:
                    c = BL[1]
            elif style == "sandstone":
                if dy == 0:
                    c = PL[6]
                elif dy == 1:
                    c = TC[17]
                elif y >= h - 2:
                    c = TC[1] if y == h - 1 else TC[4]
                else:
                    c = TC[10] if ((xm + (dy // 4) * 5) % 9 != 8 and dy % 4 != 3) else TC[5]
                if right_edge and x == w - 1:
                    c = TC[3]
            else:
                if dy == 0:
                    c = GY[21]
                elif dy == 1:
                    c = GY[14]
                elif y >= h - 2:
                    c = GY[0] if y == h - 1 else GY[3]
                else:
                    c = GY[9] if ((xm + (dy // 4) * 5) % 9 != 8 and dy % 4 != 3) else GY[4]
            B2.put(px, w, h, x, y, c)


def _paint_34_crenel_parapet_band(
    style: str,
    end: str,  # "l" | "m" | "r"
    *,
    under_roof: bool = False,
) -> Image.Image:
    """Build a `1x2` (`16x32px`) `gatehouse.png` / `great-hall.png`-grade 3/4 Allure Rampart Parapet!

    Exposes:
      - `y=0..5`: Either North (rear) merlons with clear sky embrasures (`under_roof=False`) OR
        pitched-roof gutter + deep eave cast shadow (`under_roof=True`, ZERO grass bleed under roofs!).
      - `y=6..21`: **16px-deep recessed 3/4 horizontal stone fighting-deck (`allure`)** with dark recessed
        inner north wall shadow (`y=6..9`, `great-hall.png` style!) + calm sunlit horizontal paving (`y=10..21`)!
      - `y=17..25`: South (foreground) merlons (`x=3..12`) & embrasure sills (`y=22`), revealing `15px` of horizontal deck!
      - `y=26..31`: Moulded stringcourse, spaced 3D consoles, and **`3px` dark drop shadow** (`y=29..31`) onto wall below!
    """
    im = B2.new_canvas(1, 2)
    w, h = im.size
    px = im.load()

    if style == "granite":
        c_cap_hi, c_cap_mid, c_con_sh, c_shadow = GY[25], GY[20], GY[12], GY[4]
    elif style == "basalt":
        c_cap_hi, c_cap_mid, c_con_sh, c_shadow = GY[16], GY[10], GY[4], GY[1]
    elif style == "sandstone":
        c_cap_hi, c_cap_mid, c_con_sh, c_shadow = PL[8], TC[22], TC[10], TC[3]
    else:
        c_cap_hi, c_cap_mid, c_con_sh, c_shadow = GY[24], GY[19], GY[11], RD[1]

    # 1. North merlons (`under_roof=False`) OR solid dark roof-gutter eave transition (`under_roof=True`)!
    for y in range(0, 6):
        for x in range(w):
            if under_roof:
                px[x, y] = BL[0] if y <= 1 else (GY[5] if y == 2 else _deck_slab_px(style, x, y, in_shadow=True))
                continue
            in_n_mer = (3 <= x <= 12) or (end == "l" and x < 5) or (end == "r" and x >= 11)
            if y < 3 and not in_n_mer:
                continue
            ty_n = 0 if in_n_mer else 3
            if style == "basalt":
                # Closed dark basalt rim against `alpha=0` sky (`0` bright sky-bleed pixels!) + lit horizontal stone cap below!
                is_mer_side = in_n_mer and (y < 3) and (
                    (x == 3 and end != "l") or (x == 12 and end != "r") or (x == 0 and end == "l") or (x == 15 and end == "r")
                )
                if y == ty_n or is_mer_side:
                    c = GY[4]
                elif y == ty_n + 1:
                    c = c_cap_hi
                elif y == ty_n + 2:
                    c = c_cap_mid
                else:
                    c = _deck_slab_px(style, x, y, in_shadow=True)
            elif y == ty_n:
                c = c_cap_hi
            elif y == ty_n + 1:
                c = c_cap_mid
            else:
                c = _deck_slab_px(style, x, y, in_shadow=True)
            px[x, y] = c

    # 2. Foreshortened 16px-deep Horizontal Stone Allure Walkway (`y=6..21`) + West/East Side Curbs
    for y in range(6, 22):
        for x in range(w):
            if end == "l" and x < 3:
                c = c_cap_hi if x == 0 else c_cap_mid
            elif end == "r" and x >= 13:
                c = c_cap_mid if x < 15 else c_con_sh
            else:
                # Deep `great-hall.png` inner north parapet shadow (`y=6..9`) so the 3D recessed box pops at 1x!
                in_sh = (y <= 9) or (end == "l" and x == 3)
                c = _deck_slab_px(style, x, y, in_shadow=in_sh)
            px[x, y] = c

    # 3. Foreground South Merlons (`y=17..25`, embrasures dip to `y=22` so horizontal deck shines through!)
    for y in range(17, 26):
        for x in range(w):
            in_s_mer = (3 <= x <= 12) or (end == "l" and x < 5) or (end == "r" and x >= 11)
            if not in_s_mer and y < 22:
                continue
            ty_s = 17 if in_s_mer else 22
            if y == ty_s:
                c = c_cap_hi
            elif y == ty_s + 1:
                c = c_cap_mid
            elif in_s_mer and x in (11, 12) and end != "r":
                c = c_con_sh
            else:
                c = _wall_px(style, x, y, w=w, left_quoin=(end == "l"), right_quoin=(end == "r"))
            px[x, y] = c

    # 4. Moulded Stringcourse (`y=26`), Spaced 3D Consoles (`y=27..28`), & 3px Dark Drop Shadow (`y=29..31`)!
    B2.hline(px, w, h, 0, w - 1, 26, c_cap_hi)
    for y_c in (27, 28):
        for x in range(w):
            xm8 = x % 8
            in_con = (1 <= xm8 <= 6) if y_c == 27 else (2 <= xm8 <= 5)
            px[x, y_c] = (c_cap_mid if xm8 <= 3 else c_con_sh) if in_con else c_shadow
    for y_s in range(29, 32):
        for x in range(w):
            if y_s <= 30:
                px[x, y_s] = c_shadow if y_s == 29 else _wall_px(style, x, y_s, w=w, shade_bias=-2)
            else:
                px[x, y_s] = _wall_px(style, x, y_s, w=w, left_quoin=(end == "l"), right_quoin=(end == "r"), shade_bias=-1)

    return im


def _paint_wall_tile(style: str, variant: str) -> Image.Image:
    im = B2.new_canvas(1, 2)
    w, h = im.size
    px = im.load()
    is_plinth = variant.startswith("p")
    lq = variant in ("l", "pl")
    rq = variant in ("r", "pr")
    alt = variant.endswith("B")

    for y in range(h):
        for x in range(w):
            B2.put(px, w, h, x, y, _wall_px(style, x, y, w=w, alt=alt, left_quoin=lq, right_quoin=rq))

    if is_plinth:
        _paint_plinth_base(px, w, h, style, y0=22, left_edge=lq, right_edge=rq, alt=alt)

    return im


def _paint_heraldic_banner(
    px: Any,
    w: int,
    h: int,
    x0: int,
    y0: int,
    bh: int,
    theme: str,
) -> None:
    B2.hline(px, w, h, x0 - 1, x0 + 6, y0, GD[1])
    for dy in range(1, bh):
        yy = y0 + dy
        for dx in range(6):
            if dy >= bh - 3 and dx in (2, 3) and dy - (bh - 3) >= (2 - min(dx, 5 - dx)):
                continue
            if theme == "royal_blue":
                c = GD[1] if (dx in (2, 3) and 3 <= dy <= bh - 5) or (dy == 5 and 1 <= dx <= 4) else (BL[6] if dx < 3 else BL[4])
            elif theme == "crimson_gold":
                c = GD[1] if (dx in (2, 3) and 3 <= dy <= bh - 5) else (RD[13] if dx < 3 else RD[7])
            else:
                c = GD[1] if (dx in (2, 3) and 3 <= dy <= bh - 5) else (TC[22] if dx < 3 else TC[14])
            B2.put(px, w, h, x0 + dx, yy, c)


def _paint_iron_tripod_brazier(px: Any, w: int, h: int, cx: int, y_base: int) -> None:
    """Paint a 3/4 wrought-iron tripod cresset brazier exposing a `10x4px` elliptical coal bowl top (`>=4px` mouth)!"""
    B2.put(px, w, h, cx - 4, y_base, GY[0])
    B2.put(px, w, h, cx - 3, y_base - 1, GY[2])
    B2.put(px, w, h, cx, y_base, GY[0])
    B2.put(px, w, h, cx, y_base - 1, GY[3])
    B2.put(px, w, h, cx + 4, y_base, GY[0])
    B2.put(px, w, h, cx + 3, y_base - 1, GY[1])

    # Basket belly (`y_base-4 .. y_base-2`)
    for by in range(y_base - 4, y_base - 1):
        hw_b = 4 if by == y_base - 4 else 3
        for bx in range(cx - hw_b, cx + hw_b + 1):
            is_rib = (bx - cx) in (-4, -2, 0, 2, 4) or by == y_base - 2
            c = (GY[12] if bx < cx else GY[3]) if is_rib else (RD[13] if by == y_base - 3 else TC[21])
            B2.put(px, w, h, bx, by, c)

    # 3/4 Elliptical Open Bowl Mouth (`y_base-8 .. y_base-5` = `4px` tall interior coal bed!)
    for by in range(y_base - 8, y_base - 4):
        dy_m = (by - (y_base - 6.5)) / 2.0
        for bx in range(cx - 5, cx + 6):
            dx_m = (bx - cx) / 5.2
            d = math.hypot(dx_m, dy_m)
            if d > 1.05:
                continue
            if d >= 0.78:
                c = GY[18] if (by <= y_base - 7 and bx <= cx) else GY[6]
            else:
                c = GD[1] if (abs(bx - cx) <= 1 and by == y_base - 6) else (GD[0] if (bx + by) % 2 == 0 else RD[13])
            B2.put(px, w, h, bx, by, c)

    # Flickering flame tongues rising out of the center of the coal bed (`y_base-13 .. y_base-8`)
    for dx_f, h_f, c_top, c_core in (
        (-2, 3, RD[13], TC[22]),
        (-1, 5, TC[22], GD[1]),
        (0, 6, GD[0], GD[1]),
        (1, 5, TC[21], GD[0]),
        (2, 3, RD[12], TC[19]),
    ):
        for dy_f in range(h_f):
            yy = y_base - 8 - dy_f
            B2.put(px, w, h, cx + dx_f, yy, c_top if dy_f >= h_f - 1 else c_core)


def _paint_porch_hip_roof_4w(px: Any, w: int, h: int, style: str, *, y_top: int = 0, y_eave: int = 19) -> None:
    """Paint `great-hall.png` (`x=68..107, y=71..90`)-style `20px`-deep 3/4 Hipped Porch Roof + `3px` Eave Drop Shadow!"""
    if style == "basalt":
        # Single-vertex 3/4 hip convergence (`(16, y_top)` & `(47, y_top)`), closed `1px` dark sky outline, & symmetric hip flashing!
        for y in range(y_top, y_eave + 1):
            t = (y - y_top) / max(1.0, float(y_eave - y_top))
            hw_outer = 15.5 + t * 16.0
            xa = max(0, int(math.floor(31.5 - hw_outer + 0.5)))
            xb = min(w - 1, w - 1 - xa)
            f_lx = 31.5 - (15.5 + t * 11.0)
            f_rx = 31.5 + (15.5 + t * 11.0)
            cy = (y - y_top) % 4
            for x in range(xa, xb + 1):
                if y == y_top:
                    c = TC[4]
                elif x in (xa, xb):
                    c = BL[1]
                elif y == y_top + 1 and f_lx - 0.5 <= x <= f_rx + 0.5:
                    c = GD[1] if x % 3 != 0 else TC[19]
                elif y == y_eave:
                    c = GY[15] if x <= f_rx else GY[9]
                elif y == y_eave - 1:
                    c = BL[1]
                elif abs(x - f_lx) <= 0.95:
                    c = GD[0] if cy < 2 else TC[18]
                elif abs(x - f_rx) <= 0.95:
                    c = TC[19] if cy < 2 else BL[4]
                else:
                    tone = 1 if x < f_lx else (-1 if x > f_rx else 0)
                    c = B2.slate_scale_pixel(x, y, tone=tone, seed=839)
                B2.put(px, w, h, x, y, c)
        return

    for y in range(y_top, y_eave + 1):
        t = (y - y_top) / max(1.0, float(y_eave - y_top))
        hw_outer = 18.0 + t * 13.5  # `36px` ridge -> `63px` eave (`x=0..63`)
        xa, xb = max(0, int(round(31.5 - hw_outer))), min(w - 1, int(round(31.5 + hw_outer)))
        f_lx = 31.5 - (13.0 + t * 17.5)
        f_rx = 31.5 + (13.0 + t * 17.5)
        cy = (y - y_top) % 4
        for x in range(xa, xb + 1):
            if y == y_top and f_lx <= x <= f_rx:
                c = (GD[1] if x % 3 != 0 else TC[20]) if style != "basalt" else (GY[16] if x % 3 != 0 else GY[9])
            elif y == y_eave:
                if style == "basalt":
                    c = GY[14] if x <= f_rx else GY[8]
                else:
                    c = (TC[14] if style == "sandstone" else BL[2]) if x < 44 else (TC[5] if style == "sandstone" else BL[0])
            elif abs(x - f_lx) <= 1.0:
                c = (TC[23] if style == "sandstone" else (GY[17] if style == "basalt" else GD[0])) if cy < 2 else (RD[12] if style == "sandstone" else TC[16])
            elif abs(x - f_rx) <= 1.0:
                c = (TC[16] if style == "sandstone" else (GY[9] if style == "basalt" else TC[18])) if cy < 2 else (TC[7] if style == "sandstone" else BL[2])
            else:
                tone = 1 if x < f_lx else (-1 if x > f_rx else 0)
                if style == "sandstone":
                    row_r = (y - y_top) // 4
                    pan = (x + (2 if row_r % 2 else 0)) % 4
                    if cy == 3 or pan == 0:
                        c = TC[7] if tone <= 0 else RD[9]
                    elif tone >= 1:
                        c = TC[23] if cy == 0 else TC[21]
                    elif tone <= -1:
                        c = RD[9] if cy == 0 else TC[9]
                    else:
                        c = TC[21] if cy == 0 else RD[12]
                else:
                    c = B2.slate_scale_pixel(x, y, tone=tone, seed=(811 if style == "basalt" else 809))
            B2.put(px, w, h, x, y, c)


def _build_fortress_gatehouse_4w(
    style: str,
    *,
    open_breezeway: bool = False,
    grounded: bool = True,
    seamless_sides: bool = False,
) -> Image.Image:
    """Monumental `4x4` (`64x64px`) Fortress Gatehouse:
    - If `open_breezeway=True` (`#17` south barbican): `18px`-deep 3/4 stone allure deck (`y=0..25`) + `6px` 3D barrel-vault tunnel!
    - If `open_breezeway=False` (protruding keep gatehouses `#17/#18/#19/#20`): `great-hall.png` `20px`-deep 3/4 hipped roof (`y=0..19`)
      + `3px` dark eave shadow + **4 bespoke, non-cloned architectural gate designs**!
    """
    im = B2.new_canvas(4, 4)
    w, h = im.size
    px = im.load()

    if open_breezeway:
        for p_tx in range(4):
            end = "m" if seamless_sides else ("l" if p_tx == 0 else ("r" if p_tx == 3 else "m"))
            im.alpha_composite(_paint_34_crenel_parapet_band(style, end), (p_tx * 16, 0))
        px = im.load()
        y_wall0 = 29
    else:
        y_wall0 = 20

    for y in range(y_wall0, h):
        for x in range(w):
            sh_b = -2 if (not open_breezeway and y <= 22) else 0
            B2.put(
                px,
                w,
                h,
                x,
                y,
                _wall_px(style, x, y, w=w, left_quoin=not seamless_sides, right_quoin=not seamless_sides, shade_bias=sh_b),
            )

    if not open_breezeway:
        _paint_porch_hip_roof_4w(px, w, h, style, y_top=0, y_eave=19)
        # Crisp 3px dark eave drop shadow onto gatehouse masonry (`y=20..22`)!
        c_esh = TC[3] if style == "sandstone" else (GY[1] if style == "basalt" else GY[2])
        B2.hline(px, w, h, 2, w - 3, 20, c_esh)
        B2.hline(px, w, h, 2, w - 3, 21, GY[2] if style == "basalt" else _wall_px(style, 8, 21, w=w, shade_bias=-3))

    if grounded:
        _paint_plinth_base(px, w, h, style, y0=55, left_edge=not seamless_sides, right_edge=not seamless_sides)

    # Flanking ashlar gatehouse buttresses (`x=3..11` & `x=52..60`, `y=22..63`)
    for bx0, bx1 in ((3, 11), (52, 60)):
        for y in range(22, h):
            for x in range(bx0, bx1 + 1):
                c = _wall_px(style, x, y, w=w, shade_bias=(1 if x <= bx0 + 2 else (-1 if x >= bx1 - 1 else 0)))
                if y == 22:
                    c = PL[7] if style == "sandstone" else (GY[13] if style == "basalt" else GY[24])
                elif grounded and y >= 62:
                    c = TC[1] if style == "sandstone" else (BL[0] if style == "basalt" else GY[1])
                elif not grounded and y >= 62:
                    c = PL[7] if style == "sandstone" else GY[22]
                B2.put(px, w, h, x, y, c)

    cx = 31.5
    spring_y = 40 if style == "basalt" else 38
    r_in_x, r_in_y = (16.0, 12.5) if style == "basalt" else (16.0, 13.5)
    r_out_x, r_out_y = (20.0, 16.0) if style == "basalt" else (20.0, 17.5)

    c_vous_hi = GY[25] if style in ("granite", "crimson") else (PL[8] if style == "sandstone" else GY[14])
    c_vous_mid = GY[19] if style in ("granite", "crimson") else (TC[21] if style == "sandstone" else GY[8])
    c_vous_sh = GY[11] if style in ("granite", "crimson") else (TC[10] if style == "sandstone" else GY[2])

    for y in range(20, h):
        for x in range(11, 53):
            dx = x - cx
            if y <= spring_y:
                dy = y - spring_y
                if style == "crimson":
                    # Tudor four-centered pointed arch profile!
                    d_in = math.hypot(dx / r_in_x, (dy / r_in_y) * (1.12 if abs(dx) < 6 else 0.96))
                    d_out = math.hypot(dx / r_out_x, (dy / r_out_y) * (1.12 if abs(dx) < 6 else 0.96))
                else:
                    d_in = math.hypot(dx / r_in_x, dy / r_in_y)
                    d_out = math.hypot(dx / r_out_x, dy / r_out_y)
                d_back = math.hypot((dx - 5.5) / r_in_x, min(0.0, (y - (spring_y + 4.5))) / r_in_y)
            else:
                d_in = abs(dx) / r_in_x
                d_out = abs(dx) / r_out_x
                d_back = abs(dx - 5.5) / r_in_x

            if d_in <= 1.0:
                if open_breezeway:
                    if y < 29:
                        is_bar = (x % 4 == 0) or (y == 26)
                        px[x, y] = GY[15] if (is_bar and x < 32) else (GY[6] if is_bar else GY[0])
                    elif y in (29, 30) and (x % 4 == 0):
                        px[x, y] = GY[20] if y == 29 else GY[12]
                    elif x < cx + 11 and d_back >= 1.0:
                        # 6px 3D receding stone barrel-vault tunnel wall & soffit!
                        is_jm = (y % 5 == 4)
                        px[x, y] = GY[1] if y >= 62 else (GY[5] if is_jm else (GY[12] if y > spring_y else GY[8]))
                    else:
                        px[x, y] = (0, 0, 0, 0)
                else:
                    # Symmetric 2px jamb reveal on `basalt`; 3px left-only intrados reveal on `#17`, `#19`, `#20`!
                    if style == "basalt":
                        if abs(dx) > 13.5 and y < 62:
                            B2.put(px, w, h, x, y, (c_vous_mid if dx < 0 else c_vous_sh) if y % 5 != 4 else BL[1])
                            continue
                    elif dx < -13.0 and y < 61:
                        B2.put(px, w, h, x, y, c_vous_mid if y % 5 != 4 else c_vous_sh)
                        continue
                    if y >= 61 and not grounded:
                        # Sunlit threshold landing for C6 stair overbite (`#17`, `#19`, `#20`)
                        B2.put(px, w, h, x, y, (PL[7] if y < 63 else TC[22]) if style == "sandstone" else (GY[23] if y < 63 else PL[10]))
                        continue
                    if grounded and y >= 62:
                        # Dark iron/stone contact sill (`P8`: `botLum <= 40` on `#18`!)
                        B2.put(px, w, h, x, y, BL[0] if y == 63 else GY[1])
                        continue

                    # --- 4 BESPOKE CASTLE GATE LEAF DESIGNS (ZERO CLONING!) ---
                    if style == "granite":
                        # #17 Royal Citadel: Iron portcullis tympanum + gilded bronze-hinged royal oak leaves
                        if y < 31:
                            is_bar = (x % 4 == 0) or (y == 28)
                            c_d = GY[16] if (is_bar and x < 32) else (GY[7] if is_bar else BL[0])
                        elif y == 31:
                            c_d = GD[1] if (x % 4 == 0) else GY[1]
                        elif x in (31, 32):
                            c_d = TC[1]
                        elif y in (36, 48, 58):
                            c_d = GD[1] if (x % 5 == 1) else GD[0]
                        elif (x - 16) % 5 == 0:
                            c_d = TC[6]
                        else:
                            c_d = TC[16] if x < 31 else TC[12]
                    elif style == "basalt":
                        # #18 Basalt Ironclad Keep: Symmetric portcullis + multi-tone vertical riveted steel planks!
                        if y < 32:
                            is_bar = (x % 3 == 0) or (y in (27, 30))
                            c_d = (GY[13] if x < 32 else GY[10]) if is_bar else BL[0]
                        elif y == 32:
                            c_d = GY[16] if (x % 3 == 0) else BL[1]
                        elif x in (31, 32):
                            c_d = BL[0]
                        elif 37 <= y <= 40 and (21 <= x <= 27 or 36 <= x <= 42):
                            c_d = BL[1] if (x % 2 == 0 or y in (37, 40)) else (GD[0] if y == 38 else TC[20])
                        else:
                            in_xbrace = abs(abs(x - (24.0 if x < 31 else 39.0)) - abs(y - 50) * 0.55) <= 1.1
                            plk_x = (x - 16) % 4
                            if y in (35, 43, 52, 59) or in_xbrace:
                                c_d = GY[15] if ((x // 2 + y // 2) % 2 == 0 and x < 32) else (GY[11] if x < 32 else GY[8])
                            elif plk_x == 0:
                                c_d = BL[2] if x >= 32 else GY[3]
                            elif plk_x == 1:
                                c_d = GY[10] if x < 31 else GY[7]
                            else:
                                c_d = (GY[8] if (y % 5 != 0) else GY[6]) if x < 31 else (GY[5] if (y % 5 != 0) else BL[2])
                    elif style == "sandstone":
                        # #19 Desert Bastion: Carved sandstone sun-tympanum + cedar planks with turquoise/gold medallions!
                        if y < 32:
                            d_sun = math.hypot(dx, y - 30.0)
                            c_d = GD[1] if d_sun <= 3.2 else (TL[1] if 3.2 < d_sun <= 5.2 else (TC[22] if (x + y) % 3 != 0 else TC[15]))
                        elif y == 32:
                            c_d = PL[7]
                        elif x in (31, 32):
                            c_d = TC[2]
                        elif math.hypot(x - (24.5 if x < 31 else 39.5), y - 45.0) <= 3.2:
                            d_m = math.hypot(x - (24.5 if x < 31 else 39.5), y - 45.0)
                            c_d = TL[1] if d_m <= 1.6 else GD[1]
                        elif y in (36, 54):
                            c_d = GD[0] if x % 3 != 0 else TC[18]
                        else:
                            c_d = TC[15] if ((x - 15) % 4 != 0 and x < 31) else (TC[11] if (x - 15) % 4 != 0 else TC[5])
                    else:
                        # #20 Crimson Garrison: Tudor gothic traceried upper grille + linenfold oak coffered panels!
                        if y < 34:
                            is_tr = (x % 4 == 1) or (y == 30)
                            c_d = GY[21] if is_tr else (BL[5] if x < 31 else BL[2])
                        elif y == 34:
                            c_d = GY[23]
                        elif x in (31, 32):
                            c_d = TC[1]
                        else:
                            in_cof = (21 <= x <= 28 or 35 <= x <= 42) and (38 <= y <= 47 or 50 <= y <= 58)
                            if in_cof:
                                is_rim = x in (21, 28, 35, 42) or y in (38, 47, 50, 58)
                                c_d = TC[18] if is_rim else (TC[13] if x < 31 else TC[9])
                            else:
                                c_d = GD[1] if (y == 48 and x in (28, 29, 34, 35)) else (TC[8] if x < 31 else TC[5])
                    B2.put(px, w, h, x, y, c_d)
            elif d_out <= 1.0:
                if y <= spring_y:
                    ang = int(round(math.atan2(y - spring_y, abs(dx) if style == "basalt" else dx) * 8.0))
                    if abs(dx) <= 2.2 and y < spring_y - 10:
                        c_v = GD[1] if style != "basalt" else GY[20]
                    elif ang % 2 == 0:
                        c_v = c_vous_hi if (dx < 0 if style == "basalt" else dx < 4) else c_vous_mid
                    else:
                        c_v = c_vous_mid if dx < 0 else c_vous_sh
                else:
                    ry_j = (y - spring_y) % 6
                    c_v = c_vous_sh if ry_j == 5 else (c_vous_hi if (ry_j == 0 and dx < 0) else c_vous_mid)
                if grounded and y >= 62:
                    c_v = BL[0] if style == "basalt" else (TC[2] if style == "sandstone" else GY[1])
                elif not grounded and y >= 62:
                    c_v = PL[7] if style == "sandstone" else GY[22]
                B2.put(px, w, h, x, y, c_v)

    b_theme = "royal_blue" if style == "granite" else ("crimson_gold" if style in ("basalt", "crimson") else "amber_sun")
    _paint_heraldic_banner(px, w, h, 5, 28, 17, b_theme)
    _paint_heraldic_banner(px, w, h, 53, 28, 17, b_theme)

    return im


def _build_square_battlement_tower_4w(style: str) -> list[tuple[dict[str, Any], Image.Image]]:
    """Build `great-hall.png`-grade 3/4 Square Fortress Bastion Tower:
    - For `granite` & `basalt`: clear `□` 3/4 stone box crown (`5px` West/East curbs + North merlons +
      **16px-deep sunlit horizontal stone roof floor** + rooftop trapdoor/braziers + South merlons + `3px` drop shadow)
      overhanging a `48px` (`x=8..55`) tower shaft (`+12px` total overhang!).
    - For `sandstone`: `62px`-wide (`x=1..62`) 3/4 barrel-tile pavilion roof overhanging a `46px` (`x=9..54`)
      3-arch lookout belfry & shaft (`8px/side = 16px` total overhang!) + `a`/`b` distinct shafts!
    """
    out: list[tuple[dict[str, Any], Image.Image]] = []

    im_top = B2.new_canvas(4, 4)
    w, h = im_top.size
    px = im_top.load()

    c_hi = PL[8] if style == "sandstone" else (GY[16] if style == "basalt" else GY[25])
    c_mid = TC[20] if style == "sandstone" else (GY[10] if style == "basalt" else GY[20])
    c_sh = TC[9] if style == "sandstone" else (GY[5] if style == "basalt" else GY[12])
    c_pocket = TC[2] if style == "sandstone" else (GY[1] if style == "basalt" else GY[2])

    if style in ("granite", "basalt"):
        # 1. North merlons (`y=2..6`) with transparent sky embrasures (`y=2..4`)!
        for y in range(2, 7):
            for x in range(2, 62):
                in_n_mer = (2 <= x <= 14) or (19 <= x <= 30) or (34 <= x <= 45) or (50 <= x <= 61)
                if y < 5 and not in_n_mer:
                    continue
                ty_n = 2 if in_n_mer else 5
                c = c_hi if y == ty_n else (c_mid if y == ty_n + 1 else _wall_px(style, x, y, w=64, shade_bias=-1))
                B2.put(px, w, h, x, y, c)

        # 2. `□` West (`x=2..6`) & East (`x=57..61`) 3/4 Parapet Curbs + 16px-deep Sunlit Horizontal Stone Deck (`y=7..23`)!
        for y in range(7, 24):
            for x in range(2, 62):
                if x <= 6:
                    c = c_hi if x in (2, 3) else (c_mid if x <= 5 else c_sh)
                elif x >= 57:
                    c = c_mid if x <= 59 else c_sh
                else:
                    # `great-hall.png` recessed inner north parapet shadow (`y=7..11`) + sunlit stone floor (`y=12..23`)!
                    in_sh = (y <= 11) or (x <= 10)
                    c = _deck_slab_px(style, x, y, in_shadow=in_sh)
                B2.put(px, w, h, x, y, c)

        if style == "basalt":
            # `great-hall.png` signature iron-bound turret stairwell hatch (`x=38..49, y=10..17`, 100% clear of `y=18` merlons!) + crimson-gold standard!
            for hy in range(10, 18):
                for hx in range(38, 50):
                    if hy in (10, 17) or hx in (38, 49):
                        B2.put(px, w, h, hx, hy, BL[1] if hy == 17 or hx == 49 else GY[14])
                    else:
                        B2.put(px, w, h, hx, hy, GD[1] if (hx == 47 and hy == 13) else (TC[13] if (hx - 38) % 3 != 0 else TC[7]))
            B2.vline(px, w, h, 19, 0, 17, GY[12])
            B2.put(px, w, h, 19, 0, GD[1])
            for fy in range(1, 7):
                span_f = max(2, 10 - fy)
                for fx in range(20, 20 + span_f):
                    B2.put(px, w, h, fx, fy, GD[1] if fy in (1, 6) or fx == 21 else RD[12])
        else:
            # `great-hall.png` signature dark-oak stairwell trapdoor hatch (`x=39..50, y=11..18`) on horizontal stone deck!
            for hy in range(11, 19):
                for hx in range(39, 51):
                    if hy in (11, 18) or hx in (39, 50):
                        B2.put(px, w, h, hx, hy, TC[5] if hy == 18 or hx == 50 else TC[18])
                    else:
                        B2.put(px, w, h, hx, hy, GD[1] if (hx == 48 and hy == 14) else (TC[14] if (hx - 39) % 3 != 0 else TC[8]))
            # Royal standard pole planted behind left merlon (`x=19`)
            B2.vline(px, w, h, 19, 0, 17, GY[11])
            B2.put(px, w, h, 19, 0, GD[1])
            for fy in range(1, 7):
                span_f = max(2, 10 - fy)
                for fx in range(20, 20 + span_f):
                    B2.put(px, w, h, fx, fy, GD[1] if fy in (1, 6) or fx == 21 else BL[6])

        # 3. Foreground South Merlons (`y=18..27`, embrasures dip to `y=23` revealing `16px` horizontal deck!)
        for y in range(18, 28):
            for x in range(2, 62):
                in_s_mer = (2 <= x <= 13) or (18 <= x <= 29) or (34 <= x <= 45) or (50 <= x <= 61)
                if not in_s_mer and y < 23:
                    continue
                ty_m = 18 if in_s_mer else 23
                if y == ty_m:
                    c = c_hi
                elif y == ty_m + 1:
                    c = c_mid
                elif (in_s_mer and x in (12, 13, 28, 29, 44, 45)) or x >= 56:
                    c = _wall_px(style, x, y, w=64, shade_bias=-2)
                else:
                    c = _wall_px(style, x, y, w=64, left_quoin=(x < 7), right_quoin=(x > 56))
                B2.put(px, w, h, x, y, c)

        # 4. Moulded Cornice (`y=28..29`), Spaced 3D Consoles (`y=30..33`), & 3px Dark Cast Shadow (`y=34..36`) over `x=8..55` (`48px` shaft)!
        B2.hline(px, w, h, 2, 61, 28, c_hi)
        B2.hline(px, w, h, 2, 61, 29, c_mid)
        console_spans = ((4, 10), (16, 22), (28, 35), (41, 47), (53, 59))
        for sy_c in range(30, 35):
            inset = min(6, sy_c - 29)
            xa, xb = 2 + inset, 61 - inset
            for xx in range(xa, xb + 1):
                in_con = any((c0 + (1 if sy_c >= 32 else 0)) <= xx <= (c1 - (1 if sy_c >= 32 else 0)) for c0, c1 in console_spans)
                if sy_c == 34:
                    c = BL[1] if (style == "basalt" and xx % 4 == 0) else c_pocket
                elif in_con:
                    c = c_hi if sy_c == 30 else (c_mid if xx < 46 else c_sh)
                else:
                    c = BL[2] if (style == "basalt" and (xx // 2 + sy_c) % 2 == 0) else c_pocket
                B2.put(px, w, h, xx, sy_c, c)
        y_shaft0 = 35
        sx0, sx1 = 8, 55
    else:
        # Sandstone 3/4 Barrel-Tile Pavilion Roof (`x=1..62` = `62px` wide, `y=2..29`) overhanging `46px` (`x=9..54`) shaft by `8px/side`!
        for y in range(2, 30):
            hw = 3.0 + ((y - 2) / 9.0) * 27.5 if y < 11 else 30.5
            xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
            fh_hw = 1.5 + ((y - 2) / 27.0) * 29.0
            f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
            course_y = (y - 2) % 4
            row_idx = (y - 2) // 4
            for x in range(xa, xb + 1):
                if y == 29:
                    col = TC[14] if (x % 4 in (1, 2) and x < 44) else (TC[8] if x < 44 else TC[4])
                elif y == 28:
                    col = RD[13] if (x % 4 in (1, 2) and x < 46) else RD[6]
                elif abs(x - f_lx) <= 1.0:
                    col = TC[23] if course_y < 2 else RD[14]
                elif abs(x - f_rx) <= 1.0:
                    col = TC[16] if course_y < 2 else RD[6]
                elif x < f_lx:
                    pan = (x - xa) % 3
                    col = RD[9] if (course_y == 3 or pan == 0) else (TC[23] if course_y == 0 else TC[21])
                elif x > f_rx:
                    pan = (xb - x) % 3
                    col = TC[4] if (course_y == 3 or pan == 0) else (RD[9] if course_y == 0 else RD[6])
                else:
                    pan = (x + (2 if row_idx % 2 else 0)) % 4
                    u_f = (x - f_lx) / max(1.0, f_rx - f_lx)
                    if course_y == 3 or pan == 0:
                        col = RD[6] if u_f < 0.65 else TC[4]
                    elif pan == 1:
                        col = (TC[22] if course_y == 0 else TC[19]) if u_f < 0.6 else RD[12]
                    else:
                        col = TC[17] if u_f < 0.6 else RD[9]
                B2.put(px, w, h, x, y, col)
        B2.vline(px, w, h, 31, 0, 3, GD[1])
        B2.vline(px, w, h, 32, 0, 3, GD[0])

        # 3-Arch Lookout Belfry (`x=9..54` = `46px` wide, `y=30..42`) with `3px` eave cast shadow at `y=30..32`!
        for y in range(30, 43):
            for x in range(9, 55):
                in_east = x >= 43
                sh_b = -2 if (y <= 32 or in_east) else 0
                c = TC[3] if y == 30 else sandstone_rampart_pixel(x - 9, y, w=46, shade_bias=sh_b)
                B2.put(px, w, h, x, y, c)
        for acx_b in (17.5, 29.0, 40.0):
            for y in range(33, 41):
                for x in range(int(acx_b - 3), int(acx_b + 4)):
                    if y < 36 and math.hypot(x - acx_b, y - 36) > 3.4:
                        continue
                    if x == int(acx_b - 3):
                        B2.put(px, w, h, x, y, TC[12])
                    elif acx_b == 29.0 and y >= 36 and abs(x - 29.0) <= 1.8:
                        B2.put(px, w, h, x, y, GD[1] if y <= 38 else TC[22])
                    else:
                        B2.put(px, w, h, x, y, (TC[3] if (x + y) % 3 == 0 else TC[2]) if y < 39 else TC[6])
        B2.hline(px, w, h, 8, 42, 41, PL[7])
        B2.hline(px, w, h, 43, 55, 41, TC[16])
        B2.hline(px, w, h, 8, 42, 42, TC[11])
        B2.hline(px, w, h, 43, 55, 42, TC[5])
        y_shaft0 = 43
        sx0, sx1 = 9, 54

    sw_w = sx1 - sx0 + 1
    for y in range(y_shaft0, h):
        for x in range(sx0, sx1 + 1):
            in_east_facet = x >= sx1 - 11
            sh_b = -2 if (y == y_shaft0 or in_east_facet) else 0
            c = _wall_px(style, x - sx0, y, w=sw_w, left_quoin=not in_east_facet, right_quoin=in_east_facet, shade_bias=sh_b)
            B2.put(px, w, h, x, y, c)
    B2.vline(px, w, h, sx0 + 17, y_shaft0 + 6, h - 6, c_pocket)
    B2.vline(px, w, h, sx0 + 16, y_shaft0 + 6, h - 6, c_hi)
    B2.hline(px, w, h, sx0 + 15, sx0 + 19, y_shaft0 + 10, c_pocket)

    out.append((
        {
            "id": f"cf_tower_{style}_top_4w",
            "name": f"버들 성곽 {style} 3/4 망루 상부 4w",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 18,
        },
        im_top,
    ))

    # Build `shaft`, `shaft_b` (staggered mortar -> ZERO vertical repetition!), and `base`!
    for part_kind, alt_s in (("shaft", False), ("shaft_b", True), ("base", False)):
        im_s = B2.new_canvas(4, 2)
        sw, sh = im_s.size
        spx = im_s.load()
        for y in range(sh):
            flare = 0 if (part_kind != "base" or style == "basalt") else max(0, (y - 14) // 5)
            xa, xb = sx0 - flare, sx1 + flare
            for x in range(xa, xb + 1):
                in_east = x >= xb - 11
                if part_kind == "base" and y >= 22:
                    if y >= 30:
                        c = (TC[1] if style == "sandstone" else (BL[0] if style == "basalt" else GY[1])) if y == 31 else (TC[4] if style == "sandstone" else GY[3])
                    elif y == 22:
                        c = (PL[6] if not in_east else TC[15]) if style == "sandstone" else (
                            (GY[9] if not in_east else GY[4]) if style == "basalt" else (GY[24] if not in_east else GY[16])
                        )
                    else:
                        is_pj = (y == 26) or ((x + (y // 4) * 5) % 9 == 0)
                        c = (TC[5] if is_pj else (TC[11] if not in_east else TC[6])) if style == "sandstone" else (
                            (GY[0] if is_pj else (GY[3] if not in_east else GY[1])) if style == "basalt" else (GY[6] if is_pj else (GY[12] if not in_east else GY[8]))
                        )
                else:
                    c = _wall_px(style, x - xa, y + (16 if alt_s else 0), w=xb - xa + 1, alt=alt_s, left_quoin=not in_east, right_quoin=in_east, shade_bias=(-2 if in_east else 0))
                B2.put(spx, sw, sh, x, y, c)
        if part_kind != "shaft_b":
            if style == "basalt":
                B2.hline(spx, sw, sh, sx0 + 1, sx1 - 12, 0, GY[15])
                B2.hline(spx, sw, sh, sx1 - 11, sx1 - 1, 0, GY[10])
                B2.hline(spx, sw, sh, sx0 + 1, sx1 - 1, 1, BL[1])
            else:
                B2.hline(spx, sw, sh, sx0, sx1 - 12, 0, c_hi)
                B2.hline(spx, sw, sh, sx1 - 11, sx1, 0, c_mid)
                B2.hline(spx, sw, sh, sx0, sx1 - 12, 1, c_sh)
                B2.hline(spx, sw, sh, sx1 - 11, sx1, 1, c_pocket)
        if part_kind == "shaft":
            B2.vline(spx, sw, sh, sx0 + 17, 9, 21, GD[0] if style == "basalt" else c_pocket)
            B2.vline(spx, sw, sh, sx0 + 16, 9, 21, c_hi)

        meta: dict[str, Any] = {
            "id": f"cf_tower_{style}_{part_kind}_4w",
            "name": f"버들 성곽 {style} 탑 {'기단' if part_kind == 'base' else ('탑신B' if alt_s else '탑신')} 4w",
            "role": "tower_base" if part_kind == "base" else "tower_shaft",
            "w": 4,
            "h": 2,
        }
        if part_kind == "base":
            meta["grounded"] = True
        out.append((meta, im_s))

    return out


# ===========================================================================
# Cylindrical Crimson-Brick Drum Helper (`gatehouse.png` curved `◡` courses!)
# ===========================================================================


def _draw_crimson_cylinder_drum(
    px: Any,
    w: int,
    h: int,
    *,
    y_start: int,
    y_end: int,
    cx: float = 31.5,
    R: float = 22.5,
    B_sag: float = 10.5,
    curved_bottom: bool = False,
    top_cornice: bool = False,
    battered_flare: float = 0.0,
    alt_seed: int = 433,
) -> None:
    """Render a `46px`-wide (`R=22.5`) 3/4 round crimson-brick tower cylinder:
    curved `◡` brick courses, foreshortened angular brick widths, and DARK granite radial plinth
    (`GY[1..10]`, contrasting crisply against light Beodeul plaza flagstones)!"""
    for y in range(max(0, y_start), min(h, y_end + 1)):
        t_v = (y - y_start) / max(1.0, float(y_end - y_start))
        R_row = R + battered_flare * max(0.0, t_v - 0.25) / 0.75
        for x in range(w):
            dx = x - cx
            if abs(dx) > R_row:
                continue
            nx = max(-1.0, min(1.0, dx / R_row))
            sag = B_sag * math.sqrt(max(0.0, 1.0 - nx * nx))
            u = (nx + 1.0) * 0.5

            if curved_bottom:
                y_bot_lim = int(round((y_end - B_sag) + sag))
                if y > y_bot_lim:
                    continue
            else:
                y_bot_lim = y_end

            yl = y - sag
            ring_d = yl - y_start
            if top_cornice and (0.0 <= ring_d < 2.6):
                dyc = int(ring_d)
                c = (GY[23] if u < 0.55 else GY[14]) if dyc == 0 else (GY[15] if u < 0.55 else GY[7])
            elif curved_bottom and y >= y_bot_lim - 9:
                # DARK Granite Radial Plinth (`GY[0..12]`) so base contrasts sharply against pale plaza cobbles!
                d_bot = y_bot_lim - y
                ang_p = (math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 9.0
                vj_p = abs(ang_p - round(ang_p) - (0.5 if (d_bot // 4) % 2 else 0.0)) < 0.085
                if d_bot == 0:
                    c = BL[0]
                elif d_bot == 1:
                    c = GY[2] if u < 0.55 else GY[0]
                elif d_bot == 9:
                    c = GY[20] if u < 0.50 else (GY[13] if u < 0.80 else GY[7])
                elif d_bot == 5 or vj_p:
                    c = GY[3] if u < 0.55 else GY[1]
                else:
                    c = GY[11] if u < 0.38 else (GY[8] if u < 0.72 else GY[4])
            else:
                cy_mod = int(round(yl)) % 4
                row_i = int(round(yl)) // 4
                ang_pos = (math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 10.0
                vjoint = abs(ang_pos - round(ang_pos) - (0.5 if row_i % 2 else 0.0)) < 0.08
                hv = _hash2(int(round(ang_pos)), row_i, alt_seed)
                if abs(nx) > 0.93:
                    c = RD[12] if nx < 0 else RD[1]
                elif cy_mod == 3 or vjoint:
                    c = RD[5] if u < 0.65 else RD[1]
                elif u < 0.28:
                    c = RD[14] if hv % 3 != 2 else RD[12]
                elif u < 0.64:
                    c = RD[12] if hv % 2 == 0 else RD[9]
                elif u < 0.84:
                    c = RD[7] if hv % 2 == 0 else BK[0]
                else:
                    c = RD[4] if u < 0.92 else RD[1]
            B2.put(px, w, h, x, y, c)


def _paint_curved_cylinder_window(
    px: Any,
    w: int,
    h: int,
    *,
    cx_drum: float,
    R_drum: float,
    B_sag: float,
    wcx: float,
    half_w: float,
    y_base_top: float,
    win_h: float,
) -> None:
    """Paint a window on a cylinder where EVERY column `x` shifts vertically by `sag(x)` — curved head AND curved sill!"""
    for x in range(max(0, int(math.floor(wcx - half_w - 1.5))), min(w, int(math.ceil(wcx + half_w + 2.5)))):
        if abs(x - cx_drum) > R_drum - 2.2:
            continue
        nx = (x - cx_drum) / R_drum
        sag_x = B_sag * math.sqrt(max(0.0, 1.0 - nx * nx))
        adx = abs(x - wcx)
        if adx > half_w + 1.2:
            continue
        arch_rise = math.sqrt(max(0.0, 1.0 - min(1.0, adx / max(1.0, half_w + 1.0)) ** 2)) * (half_w * 0.85)
        yt = int(round(y_base_top + sag_x - arch_rise))
        yb = int(round(y_base_top + win_h + sag_x))
        lit_side = x < cx_drum
        c_fr = GY[24] if lit_side else GY[15]
        c_sill_sh = RD[2]
        for y in range(max(0, yt), min(h, yb + 3)):
            if y == yb + 2:
                px[x, y] = c_sill_sh
            elif y in (yb, yb + 1):
                px[x, y] = c_fr if y == yb else GY[12]
            elif adx >= half_w or y <= yt + 1:
                px[x, y] = c_fr
            elif abs(x - wcx) < 0.65 or y == int(round(y_base_top + win_h * 0.48 + sag_x)):
                px[x, y] = GY[3]
            else:
                px[x, y] = BL[6] if (x < wcx and y < yt + 5) else (BL[4] if lit_side else BL[2])


def _paint_curved_cruciform_slit(
    px: Any,
    w: int,
    h: int,
    *,
    cx_drum: float,
    R_drum: float,
    B_sag: float,
    sx: int,
    y_mid_base: float,
) -> None:
    """Paint a `gatehouse.png`-style cruciform arrow-slit (`+`) warped along `sag(x)`!"""
    for x in range(sx - 2, sx + 3):
        if abs(x - cx_drum) > R_drum - 3.0:
            continue
        nx = (x - cx_drum) / R_drum
        sag_x = B_sag * math.sqrt(max(0.0, 1.0 - nx * nx))
        ym = int(round(y_mid_base + sag_x))
        if x == sx:
            for yy in range(ym - 4, ym + 5):
                B2.put(px, w, h, x, yy, BL[0])
                B2.put(px, w, h, x - 1, yy, GY[22] if x < cx_drum else GY[14])
        elif abs(x - sx) <= 2:
            B2.put(px, w, h, x, ym - 1, BL[0])
            B2.put(px, w, h, x, ym, GY[18] if x < cx_drum else GY[10])


# ===========================================================================
# Special Landmark Parts for Castles #17, #18, #19, #20
# ===========================================================================


def build_special_castle_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. `cf_crown_granite_donjon_6w` (`6x4 = 96x64`, `crown`, `pavilion_34` — `36px` tall 3/4 slate roof, `>=24px` side eaves!)
    im_dj = B2.new_canvas(6, 4)
    w, h = im_dj.size
    px = im_dj.load()
    for fx_r in (30, 65):
        B2.vline(px, w, h, fx_r, 0, 5, GD[1])
        B2.hline(px, w, h, fx_r - 1, fx_r + 1, 2, GD[0])
    for y in range(4, 41):
        hw = 21.0 + ((y - 4) / 11.0) * 24.5 if y < 15 else 45.5
        xa, xb = max(2, int(round(47.5 - hw))), min(93, int(round(47.5 + hw)))
        fh_hw = 17.0 + ((y - 4) / 36.0) * 28.5
        f_lx, f_rx = 47.5 - fh_hw, 47.5 + fh_hw
        cy_s = (y - 4) % 4
        for x in range(xa, xb + 1):
            if y == 40:
                col = BL[1] if x < 72 else BL[0]
            elif y in (4, 5) and f_lx <= x <= f_rx:
                col = (GD[1] if x % 3 != 0 else TC[21]) if y == 4 else TC[16]
            elif abs(x - f_lx) <= 1.0:
                col = GD[0] if cy_s < 2 else TC[18]
            elif abs(x - f_rx) <= 1.0:
                col = TC[19] if cy_s < 2 else BL[3]
            elif x < f_lx:
                col = B2.slate_scale_pixel(x, y, tone=1, seed=821)
            elif x > f_rx:
                col = B2.slate_scale_pixel(x, y, tone=-1, seed=821)
            else:
                col = B2.slate_scale_pixel(x, y, tone=0, seed=821)
            B2.put(px, w, h, x, y, col)

    # Clerestory wall (`x=8..87 = 80px` -> `92px` roof overhangs by `12px >= 8px`!) + `3px` eave shadow (`y=41..43`)
    for y in range(41, h):
        for x in range(8, 88):
            if y in (41, 42):
                c = GY[2] if y == 41 else GY[6]
            elif y == 43:
                c = GY[24] if x < 68 else GY[16]
            elif y in (44, 45):
                in_con = ((x - 8) % 10) in (2, 3, 4, 5, 6, 7)
                c = (GY[20] if x < 64 else GY[13]) if in_con else GY[3]
            else:
                c = granite_boss_pixel(x - 8, y, w=80, left_quoin=True, right_quoin=True)
            B2.put(px, w, h, x, y, c)
    for wx_l in (19, 37, 55, 71):
        for wy in range(48, 61):
            for wx in range(wx_l, wx_l + 6):
                if wy < 51 and abs(wx - (wx_l + 2.5)) > (wy - 47) * 0.85:
                    continue
                is_fr = wx in (wx_l, wx_l + 5) or wy == 60
                px[wx, wy] = (GY[24] if wx < wx_l + 3 else GY[15]) if is_fr else (
                    GY[3] if wy == 54 else (BL[6] if (wx == wx_l + 1 and wy < 54) else BL[3])
                )

    out.append((
        {
            "id": "cf_crown_granite_donjon_6w",
            "name": "버들 화강암 왕성 대천수각 3/4 청석지붕 크라운 6x4",
            "role": "crown",
            "w": 6,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 22,
        },
        im_dj,
    ))

    # 1b. `#17` True `cloister_quad` East & West N-S 3/4 Stone Rampart Walkways (`2x5 = 32x80`)!
    for side, s_ko in (("w", "서측"), ("e", "동측")):
        im_sr = B2.new_canvas(2, 5)
        sw, sh = im_sr.size
        spx = im_sr.load()
        for y in range(sh):
            for x in range(sw):
                if side == "w":
                    # Outer West parapet curb (`x=2..7`), 17px sunlit N-S stone allure walkway (`x=8..24`),
                    # inner East parapet curb (`x=25..28`), shaded courtyard retaining wall (`x=29..31`)
                    if x < 2:
                        continue
                    if 2 <= x <= 7:
                        in_mer = (y % 14) < 9
                        c = GY[25] if (x in (2, 3) and in_mer) else (GY[20] if in_mer else GY[15])
                    elif 8 <= x <= 24:
                        c = _deck_slab_px("granite", x, y, in_shadow=(x <= 10))
                    elif 25 <= x <= 28:
                        c = GY[24] if x == 25 else GY[17]
                    else:
                        c = GY[4] if y >= sh - 2 else granite_boss_pixel(x, y, w=32, shade_bias=-2)
                else:
                    # Shaded inner courtyard wall (`x=0..2`), inner West parapet curb (`x=3..6`),
                    # 17px sunlit N-S stone allure walkway (`x=7..23`), outer East parapet (`x=24..29`)
                    if x > 29:
                        continue
                    if x <= 2:
                        c = GY[4] if y >= sh - 2 else granite_boss_pixel(x, y, w=32, shade_bias=-1)
                    elif 3 <= x <= 6:
                        c = GY[25] if x == 3 else GY[19]
                    elif 7 <= x <= 23:
                        c = _deck_slab_px("granite", x, y, in_shadow=(x <= 8))
                    else:
                        in_mer = (y % 14) < 9
                        c = GY[22] if (x in (24, 25) and in_mer) else (GY[16] if in_mer else GY[11])
                B2.put(spx, sw, sh, x, y, c)
        out.append((
            {
                "id": f"cf_side_rampart_granite_{side}_2w",
                "name": f"버들 화강암 왕성 3/4 남북 측면 성곽보도 {s_ko} 2x5",
                "role": "prop_addon",
                "w": 2,
                "h": 5,
            },
            im_sr,
        ))

    # 2. `#18` Basalt Keep Steep 3/4 Royal-Blue Slate Fortress Hip Roof (`cf_basalt_roof_l/mA/mB/r`, `1x3 = 16x48`, `hip_34`)!
    #    Uses genuine 5-tone Beodeul `slate_scale_pixel` + golden-ochre diagonal hip rafters (`／`·`＼`) -> `0` 1-tone `5x5` blocks!
    for end, role, ko in (("l", "roof_left", "좌"), ("mA", "roof_mid", "중A"), ("mB", "roof_mid", "중B"), ("r", "roof_right", "우")):
        im_br = B2.new_canvas(1, 3)
        rw, rh = im_br.size
        rpx = im_br.load()
        off_x = 8 if end == "mB" else 0
        for y in range(4, 38):
            for x in range(rw):
                if end == "l":
                    if y < 16 - x:
                        continue
                    hip_d = 15 - (y - 4) * 13 // 33
                    tone = 1 if x <= hip_d else 0
                elif end == "r":
                    if y < 4 + x:
                        continue
                    hip_d = (y - 4) * 13 // 33
                    tone = -1 if x >= hip_d else 0
                else:
                    hip_d = -999
                    tone = 0
                if y in (4, 5) and ((end not in ("l", "r")) or (end == "l" and x >= 12) or (end == "r" and x <= 3)):
                    c = GD[1] if (y == 4 and (x + off_x) % 3 != 0) else TC[19]
                elif y == 37:
                    c = BL[1]
                elif end == "l" and abs(x - hip_d) <= 1:
                    c = GD[0] if (y % 4 < 2) else TC[18]
                elif end == "r" and abs(x - hip_d) <= 1:
                    c = TC[19] if (y % 4 < 2) else BL[3]
                else:
                    c = B2.slate_scale_pixel(x + off_x, y, tone=tone, seed=839)
                rpx[x, y] = c
        # Crenellated basalt eave parapet + `2px` cast shadow (`y=38..47`, `GY[1..3]` dark stone, ZERO `BL[0]` ink!)
        for y in range(38, rh):
            for x in range(rw):
                if y in (38, 39):
                    c = GY[15] if y == 38 else GY[9]
                elif y in (40, 41):
                    in_con = ((x + off_x) % 8) in (1, 2, 3, 4, 5, 6)
                    c = GY[10] if in_con else GY[2]
                elif y in (42, 43):
                    c = GY[1] if y == 42 else GY[3]
                else:
                    c = basalt_iron_pixel(x, y, w=rw, alt=(end == "mB"), left_quoin=(end == "l"), right_quoin=(end == "r"))
                rpx[x, y] = c
        rmeta: dict[str, Any] = {
            "id": f"cf_basalt_roof_{end}",
            "name": f"버들 흑현무암 본성 3/4 청석 우진각지붕 {ko}",
            "role": role,
            "w": 1,
            "h": 3,
        }
        if end in ("l", "r"):
            rmeta["projection"] = "hip_34"
            rmeta["minSideEavePx"] = 22
        out.append((rmeta, im_br))

    # 2a-crown. `cf_basalt_keep_crown_6w` (`6x3 = 96x48`, `crown` — 100% symmetric `47.5` hipped roof descending continuously
    #           from `(17, 4)` & `(78, 4)` all the way to `(0, 37)` & `(95, 37)`: ZERO side-hip cliffs, closed `1px` dark sky border!)
    im_bkc = B2.new_canvas(6, 3)
    w, h = im_bkc.size
    px = im_bkc.load()
    for y in range(4, 38):
        t_k = (y - 4) / 33.0
        hw_k = 30.5 + t_k * 17.0
        xa_k = max(0, int(math.floor(47.5 - hw_k + 0.5)))
        xb_k = min(w - 1, w - 1 - xa_k)
        f_lx = 47.5 - (30.5 + t_k * 9.5)
        f_rx = 47.5 + (30.5 + t_k * 9.5)
        cy_k = (y - 4) % 4
        for x in range(xa_k, xb_k + 1):
            if y == 4:
                c_k = TC[4]
            elif x in (xa_k, xb_k):
                c_k = BL[1]
            elif y == 5 and f_lx - 0.5 <= x <= f_rx + 0.5:
                c_k = GD[1] if x % 3 != 0 else TC[19]
            elif y == 37:
                c_k = BL[1]
            elif abs(x - f_lx) <= 0.95:
                c_k = GD[0] if cy_k < 2 else TC[18]
            elif abs(x - f_rx) <= 0.95:
                c_k = TC[19] if cy_k < 2 else BL[4]
            else:
                tone_k = 1 if x < f_lx else (-1 if x > f_rx else 0)
                c_k = B2.slate_scale_pixel(x, y, tone=tone_k, seed=839)
            px[x, y] = c_k
    for y in range(38, h):
        for x in range(w):
            if x in (0, w - 1):
                c_k = BL[1]
            elif y in (38, 39):
                c_k = GY[15] if y == 38 else GY[9]
            elif y in (40, 41):
                in_con = (x % 8) in (1, 2, 3, 4, 5, 6)
                c_k = GY[10] if in_con else GY[2]
            elif y in (42, 43):
                c_k = GY[1] if y == 42 else GY[3]
            else:
                c_k = basalt_iron_pixel(x, y, w=w, left_quoin=(x < 6), right_quoin=(x >= w - 6))
            px[x, y] = c_k
    out.append((
        {
            "id": "cf_basalt_keep_crown_6w",
            "name": "버들 흑현무암 본성 무절벽 대칭 3/4 청석 우진각지붕 6x3",
            "role": "crown",
            "w": 6,
            "h": 3,
        },
        im_bkc,
    ))

    # 2b. `cf_skybridge_basalt_4w` (`4x5 = 64x80`, `skybridge`, `grounded=True` — LEVEL piers at `y=79`, `16px` 3/4 walkway!)
    im_sb = B2.new_canvas(4, 5)  # 64x80 (`x=6..9, y=7..11` -> lands at `y=191`, ZERO jagged right pier step!)
    w, h = im_sb.size
    for tx_b in range(4):
        im_sb.alpha_composite(_paint_34_crenel_parapet_band("basalt", "m"), (tx_b * 16, 0))
    px = im_sb.load()
    for y in range(29, h):
        for x in range(w):
            B2.put(px, w, h, x, y, basalt_iron_pixel(x, y, w=w, shade_bias=(-2 if y <= 30 else 0)))

    # Strictly X-symmetric `gatehouse.png`-style skybridge archway (`0` oblique east-facing side-wall jamb, `0` `(137..139,151)` notch!)
    cx_b, sy_b = 31.5, 49
    for y in range(33, h):
        for x in range(10, 54):
            dx = x - cx_b
            if y <= sy_b:
                d_in = math.hypot(dx / 17.5, (y - sy_b) / 14.0)
                d_out = math.hypot(dx / 21.0, (y - sy_b) / 17.5)
                d_soffit = math.hypot(dx / 17.5, (y - (sy_b + 3.0)) / 14.0)
            else:
                d_in = abs(dx) / 17.5
                d_out = abs(dx) / 21.0
                d_soffit = 0.0
            if d_in <= 1.0:
                if y <= sy_b - 2 and d_soffit >= 1.0:
                    # Symmetric 3px overhead curved stone arch soffit shadow (ZERO side-wall plane!)
                    px[x, y] = GY[3] if abs(dx) < 10.0 else GY[2]
                else:
                    px[x, y] = (0, 0, 0, 0)
            elif d_out <= 1.0:
                if y <= sy_b:
                    ang = int(round(math.atan2(y - sy_b, abs(dx)) * 8.0))
                    col = GY[15] if (abs(dx) <= 2.0 and y < sy_b - 10) else (GY[10] if ang % 2 == 0 else GY[4])
                else:
                    ry_j = (y - sy_b) % 6
                    col = GY[1] if ry_j == 5 else (GY[10] if ry_j == 0 else GY[6])
                if y >= 78:
                    col = BL[0]
                B2.put(px, w, h, x, y, col)

    # Symmetric, level grounded 10px plinths (`y=70..79` -> `global y=182..191`) matching West & East Keeps to the pixel!
    for px0, px1 in ((0, 13), (50, 63)):
        for y in range(70, h):
            dy_p = y - 70
            for x in range(px0, px1 + 1):
                if dy_p == 0:
                    c_p = GY[12]
                elif dy_p == 1:
                    c_p = BL[2]
                elif y >= h - 2:
                    c_p = BL[0] if y == h - 1 else BL[1]
                else:
                    is_bpj = (dy_p % 4 == 3) or (((x + (dy_p // 4) * 5) % 9) == 8)
                    blk_bp = _hash2((x + (dy_p // 4) * 5) // 4, dy_p // 4, 313) % 3
                    c_p = BL[2] if is_bpj else (GY[7] if blk_bp == 0 else (GY[5] if blk_bp == 1 else BL[3]))
                if x in (px0, px1) and y < h - 1:
                    c_p = BL[1]
                B2.put(px, w, h, x, y, c_p)

    # Close the `1px` dark slate-indigo border (`BL[1]`) continuously around the ENTIRE archway intrados & vertical jambs (`y=33..78`)!
    arch_rim: list[tuple[int, int]] = []
    for y in range(33, h - 1):
        for x in range(1, w - 1):
            if px[x, y][3] == 255 and any(px[x + dx_n, y + dy_n][3] == 0 for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                arch_rim.append((x, y))
    for rx_a, ry_a in arch_rim:
        px[rx_a, ry_a] = BL[1]

    out.append((
        {
            "id": "cf_skybridge_basalt_4w",
            "name": "버들 흑현무암 3/4 성벽보도 구름다리 대아치 4x5",
            "role": "skybridge",
            "w": 4,
            "h": 5,
            "grounded": True,
        },
        im_sb,
    ))

    # 3. `cf_arcade_basalt_armory_4w` (`4x4 = 64x64`, `arcade_bay`, `grounded=True` — 100% X-symmetric `acx = (18.0, 45.0)` around `31.5`!)
    im_ar = B2.new_canvas(4, 4)
    w, h = im_ar.size
    px = im_ar.load()
    for y in range(20, h):
        for x in range(w):
            B2.put(
                px,
                w,
                h,
                x,
                y,
                basalt_iron_pixel(x, y, w=w, left_quoin=True, right_quoin=True, shade_bias=(-2 if y <= 22 else 0)),
            )
    _paint_porch_hip_roof_4w(px, w, h, "basalt", y_top=0, y_eave=19)
    B2.hline(px, w, h, 2, w - 3, 20, GY[1])
    B2.hline(px, w, h, 2, w - 3, 21, GY[2])
    _paint_plinth_base(px, w, h, "basalt", y0=55, left_edge=True, right_edge=True)

    for acx in (18.0, 45.0):
        for y in range(27, 62):
            for x in range(int(acx - 12), int(acx + 13)):
                dx = x - acx
                if y <= 36:
                    d_in = math.hypot(dx / 9.5, (y - 36) / 8.5)
                    d_out = math.hypot(dx / 12.0, (y - 36) / 11.0)
                else:
                    d_in = abs(dx) / 9.5
                    d_out = abs(dx) / 12.0
                if d_in <= 1.0:
                    if abs(dx) > 7.5 and y < 56:
                        c_in = (GY[7] if x < 32 else GY[4]) if y % 5 != 4 else GY[1]
                    elif y >= 56:
                        ry_f = (y - 56) % 3
                        is_fj = (ry_f == 2) or (((x + ((y - 56) // 3) * 5) % 8) == 0)
                        c_in = BL[0] if y == 61 else (GY[2] if is_fj else (GY[6] if ry_f == 0 else GY[5]))
                    else:
                        ry_v = y % 5
                        stag_v = (y // 5) * 5
                        is_am = (ry_v == 4) or (((x + stag_v) % 9) == 0)
                        c_in = BL[0] if is_am else (GY[2] if y < 40 else (GY[4] if ry_v == 0 else GY[3]))
                    B2.put(px, w, h, x, y, c_in)
                elif d_out <= 1.0:
                    if y <= 36:
                        ang_a = int(round(math.atan2(y - 36, abs(dx)) * 7.0))
                        c_av = GY[14] if (abs(dx) <= 1.6 and y < 29) else (GY[11] if ang_a % 2 == 0 else GY[5])
                    else:
                        c_av = GY[1] if (y - 36) % 5 == 4 else (GY[11] if x < 32 else GY[7])
                    if y >= 62:
                        c_av = BL[0] if y == 63 else BL[1]
                    B2.put(px, w, h, x, y, c_av)

        icx = int(round(acx))
        B2.hline(px, w, h, icx - 6, icx + 6, 42, TC[13])
        B2.hline(px, w, h, icx - 6, icx + 6, 52, TC[9])
        for hx_s in (icx - 5, icx + 5):
            B2.vline(px, w, h, hx_s, 36, 56, TC[16])
            B2.vline(px, w, h, hx_s, 33, 36, GY[22])
            B2.put(px, w, h, hx_s + (1 if hx_s < icx else -1), 34, GY[18])
        for sy_s in range(40, 49):
            shw = 3 if sy_s < 45 else max(0, 3 - (sy_s - 44))
            for sx_s in range(icx - shw, icx + shw + 1):
                c_s = GY[22] if (sy_s == 40 or abs(sx_s - icx) == shw) else (GD[1] if sx_s == icx or sy_s == 43 else RD[12])
                B2.put(px, w, h, sx_s, sy_s, c_s)

    # Central load-bearing basalt pier capital (`x=29..34, y=35..37`) + wrought-iron cresset sconce!
    B2.hline(px, w, h, 29, 34, 35, GY[15])
    B2.hline(px, w, h, 29, 34, 36, GY[9])
    B2.put(px, w, h, 31, 41, GD[1])
    B2.put(px, w, h, 32, 41, GD[0])
    B2.put(px, w, h, 31, 42, RD[13])
    B2.put(px, w, h, 32, 42, TC[20])
    B2.hline(px, w, h, 30, 33, 43, GY[12])

    out.append((
        {
            "id": "cf_arcade_basalt_armory_4w",
            "name": "버들 흑현무암 3/4 우진각지붕 병기고 쌍아치 전진보루 4x4",
            "role": "arcade_bay",
            "w": 4,
            "h": 4,
            "grounded": True,
        },
        im_ar,
    ))

    # 4. `#19` Bespoke Sandstone Terracotta Hip Roof (`cf_sand_roof_l2` `2x3` + `mA/mB` `1x3`, `hip_34`, `0` pinholes & `0` wall cutout!)
    im_srl = B2.new_canvas(2, 3)  # 32x48 (`x=0..1, y=2..4`) -> flush `x=0` outer eave & wall (`0` `(2,47)` pinhole, `0` `2x12` cutout!)
    lw_s, lh_s = im_srl.size
    lpx = im_srl.load()
    for y in range(4, 36):
        for x in range(0, lw_s):
            # Clean 45-deg roof outer edge from `(12,4)` down to `(0,16)` -> `20px` vertical West side eave at `x=0` (`y=16..35`)!
            if y < 16 - x:
                continue
            hip_d = 12 + (y - 4) * 17 // 31
            tone = 1 if x <= hip_d else 0
            cy = (y - 4) % 4
            row_r = (y - 4) // 4
            pan = (x + (2 if row_r % 2 else 0)) % 4
            if y in (4, 5) and x >= 12:
                c = PL[7] if x % 3 != 0 else TC[22]
            elif y == 35:
                c = TC[5]
            elif abs(x - hip_d) <= 1:
                c = PL[7] if cy == 0 else (TC[23] if cy < 3 else RD[13])
            elif cy == 3 or pan == 0:
                c = TC[7] if tone <= 0 else RD[9]
            elif tone >= 1:
                c = PL[6] if (cy == 0 and pan == 1) else (TC[23] if cy < 2 else TC[20])
            else:
                c = TC[21] if cy == 0 else RD[12]
            lpx[x, y] = c
    for y in range(36, lh_s):
        for x in range(0, lw_s):
            if y in (36, 37):
                c = TC[2] if y == 36 else TC[5]
            elif y == 38:
                c = PL[7]
            else:
                c = sandstone_rampart_pixel(x, y, w=32, left_quoin=(x < 6), right_quoin=False)
            lpx[x, y] = c
    out.append((
        {
            "id": "cf_sand_roof_l2",
            "name": "버들 황토사암 변경성채 3/4 광폭 서측 우진각지붕 2x3",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 20,
        },
        im_srl,
    ))

    for end, role, ko in (("mA", "roof_mid", "중A"), ("mB", "roof_mid", "중B")):
        im_sr = B2.new_canvas(1, 3)
        rw, rh = im_sr.size
        rpx = im_sr.load()
        off_x = 8 if end == "mB" else 0
        for y in range(4, 36):
            for x in range(rw):
                cy = (y - 4) % 4
                row_r = (y - 4) // 4
                pan = (x + off_x + (2 if row_r % 2 else 0)) % 4
                if y in (4, 5):
                    c = PL[7] if (x + off_x) % 3 != 0 else TC[22]
                elif y == 35:
                    c = TC[5]
                elif cy == 3 or pan == 0:
                    c = TC[7]
                else:
                    c = TC[21] if cy == 0 else RD[12]
                rpx[x, y] = c
        for y in range(36, rh):
            for x in range(rw):
                if y in (36, 37):
                    c = TC[2] if y == 36 else TC[5]
                elif y == 38:
                    c = PL[7]
                else:
                    c = sandstone_rampart_pixel(x, y, w=rw, alt=(end == "mB"))
                rpx[x, y] = c
        out.append((
            {
                "id": f"cf_sand_roof_{end}",
                "name": f"버들 황토사암 변경성채 3/4 기와 우진각지붕 {ko}",
                "role": role,
                "w": 1,
                "h": 3,
            },
            im_sr,
        ))

    # 4b. Sandstone Foreground Left Corner Bastion Outwork (`cf_bastion_sandstone_outwork_4w`, `4x4 = 64x64`, `grounded=True`)
    #     Features a deep `16px` 3/4 horizontal sandstone cannon/brazier platform (`y=5..21`) bounded by `□` curbs!
    im_bo = B2.new_canvas(4, 4)
    w, h = im_bo.size
    px = im_bo.load()
    # North merlons (`y=2..6`) with sky embrasures (`y=2..4`)!
    for y in range(2, 7):
        for x in range(0, 59):
            in_rm = (0 <= x <= 12) or (17 <= x <= 28) or (33 <= x <= 44) or (48 <= x <= 58)
            if y < 5 and not in_rm:
                continue
            ty_r = 2 if in_rm else 5
            c = PL[8] if y == ty_r else (TC[21] if y == ty_r + 1 else sandstone_rampart_pixel(x, y, w=60, shade_bias=-1))
            B2.put(px, w, h, x, y, c)
    # 16px-deep Horizontal Sandstone Firing Platform (`y=7..23`) + `□` West/East Side Curbs (`x=0..4` & `x=54..58`)!
    for y in range(7, 24):
        for x in range(0, 59):
            if x <= 4:
                c = PL[8] if x <= 1 else TC[21]
            elif x >= 54:
                c = TC[18] if x <= 56 else TC[10]
            else:
                c = _deck_slab_px("sandstone", x, y, in_shadow=(y <= 9 or x <= 7))
            B2.put(px, w, h, x, y, c)
    _paint_iron_tripod_brazier(px, w, h, 29, 21)
    # Foreground South Merlons (`y=18..26`, embrasures dip to `y=23` revealing sunlit horizontal deck!)
    for y in range(18, 27):
        for x in range(0, 59):
            in_fm = (0 <= x <= 12) or (17 <= x <= 28) or (33 <= x <= 44) or (48 <= x <= 58)
            if not in_fm and y < 23:
                continue
            ty_f = 18 if in_fm else 23
            c = PL[8] if y == ty_f else (TC[22] if y == ty_f + 1 else sandstone_rampart_pixel(x, y, w=60, left_quoin=(x < 6), shade_bias=(-2 if x >= 46 else 0)))
            B2.put(px, w, h, x, y, c)
    B2.hline(px, w, h, 0, 45, 27, PL[8])
    B2.hline(px, w, h, 46, 58, 27, TC[16])
    for sy_o in range(28, 32):
        for xx in range(0, 59 - (sy_o - 28)):
            in_con = (xx % 10) in (2, 3, 4, 5, 6, 7)
            B2.put(px, w, h, xx, sy_o, (TC[20] if xx < 45 else TC[11]) if (in_con and sy_o < 31) else TC[2])
    for y in range(32, h):
        flare_o = max(0, (y - 48) // 5)
        xb_o = min(61, 56 + flare_o)
        for x in range(0, xb_o + 1):
            in_east = x >= 44
            if y >= 54:
                # Staggered multi-tone sandstone plinth blocks (`0` `5x5` 1-tone flat blocks!)
                dy_p = y - 54
                is_pj = (dy_p in (4, 7)) or (((x + (dy_p // 4) * 5) % 8) == 0)
                if y == 63:
                    c = TC[1]
                elif y == 62:
                    c = TC[4]
                elif y == 54:
                    c = PL[6] if not in_east else TC[15]
                elif is_pj:
                    c = TC[5] if not in_east else TC[3]
                else:
                    hv_p = _hash2(x // 4, dy_p, 907) % 3
                    c = (TC[14] if hv_p == 0 else (TC[12] if hv_p == 1 else TC[9])) if not in_east else (TC[8] if hv_p == 0 else TC[6])
            else:
                c = sandstone_rampart_pixel(x, y, w=xb_o + 1, left_quoin=not in_east, right_quoin=in_east, shade_bias=(-2 if in_east else 0))
            B2.put(px, w, h, x, y, c)
    # Stringcourse aligned cleanly on mortar boundary `y=42..43` (NOT mid-course `y=44`!)
    B2.hline(px, w, h, 0, 43, 42, PL[7])
    B2.hline(px, w, h, 44, 56, 42, TC[16])
    B2.hline(px, w, h, 0, 43, 43, TC[8])
    B2.hline(px, w, h, 44, 56, 43, TC[4])
    B2.vline(px, w, h, 22, 34, 41, TC[2])
    B2.vline(px, w, h, 21, 34, 41, PL[7])

    out.append((
        {
            "id": "cf_bastion_sandstone_outwork_4w",
            "name": "버들 황토사암 3/4 포대데크 전진 치성 보루 4x4",
            "role": "prop_addon",
            "w": 4,
            "h": 4,
            "grounded": True,
        },
        im_bo,
    ))

    # 5. Sandstone Rampart Terrace Wall (`cf_rampart_sandstone_2w` & right-quoin `cf_rampart_sandstone_r_2w`, `2x2 = 32x32`, `grounded=True`)
    for r_end in ("m", "r"):
        im_rw = B2.new_canvas(2, 2)
        w, h = im_rw.size
        px = im_rw.load()
        xb_lim = 27 if r_end == "r" else 31  # Terminates at `x=251` (`14*16 + 27 = 251`) with shaded right corner quoin!
        for y in range(h):
            for x in range(0, xb_lim + 1):
                if r_end == "r" and x >= 24 and y < 19:
                    c = TC[16] if x < 26 else TC[9]
                elif y < 14:
                    c = _deck_slab_px("sandstone", x, y, in_shadow=(y <= 1))
                elif y <= 18:
                    c = sandstone_rampart_pixel(x, y, w=xb_lim + 1, right_quoin=(r_end == "r"))
                elif y == 19:
                    c = PL[8] if x < 24 else TC[16]
                elif y in (20, 21):
                    c = TC[3] if y == 20 else TC[8]
                else:
                    c = sandstone_rampart_pixel(x, y, w=xb_lim + 1, right_quoin=(r_end == "r"))
                B2.put(px, w, h, x, y, c)
        for y in range(9, 19):
            for x in range(0, xb_lim + 1):
                in_mer = (2 <= x <= 12) or (18 <= x <= min(28, xb_lim))
                if not in_mer and y < 14:
                    continue
                ty_m = 9 if in_mer else 14
                c = PL[8] if y == ty_m else (TC[22] if y == ty_m + 1 else sandstone_rampart_pixel(x, y, w=xb_lim + 1, right_quoin=(r_end == "r")))
                B2.put(px, w, h, x, y, c)
        _paint_plinth_base(px, xb_lim + 1, h, "sandstone", y0=26, right_edge=(r_end == "r"))
        out.append((
            {
                "id": "cf_rampart_sandstone_2w" if r_end == "m" else "cf_rampart_sandstone_r_2w",
                "name": f"버들 황토사암 3/4 테라스보도·총안 축대 {'우단' if r_end == 'r' else '중'} 2x2",
                "role": "wall_fence",
                "w": 2,
                "h": 2,
                "grounded": True,
            },
            im_rw,
        ))

    # 6. Sandstone Fortress Grand Ramp Stair (`cf_stair_sandstone_4w`, `4x2 = 64x32`, `terrace_stair`, `grounded=True`)
    #    3/4 Stepped Sloped Stair Cheek Walls (`y_cheek` steps down from `y=0` to `y=16`!) + cast shadow on steps!
    im_st = B2.new_canvas(4, 2)
    w, h = im_st.size
    px = im_st.load()
    for y in range(h):
        step_idx = y // 5
        sy_in = y % 5
        for x in range(w):
            if x < 12 or x >= 52:
                is_r = x >= 52
                # Stepped 3/4 cheek-wall coping descending toward foreground!
                cheek_top = min(14, (y // 6) * 3) if y < 18 else 14
                if y < cheek_top:
                    c = _deck_slab_px("sandstone", x, y, in_shadow=(y <= 1))
                elif y in (cheek_top, cheek_top + 1):
                    c = PL[8] if not is_r else TC[22]
                elif y >= 30:
                    c = TC[1] if y == 31 else TC[4]
                else:
                    c = sandstone_rampart_pixel(x, y, w=w, left_quoin=(x < 12), right_quoin=is_r, shade_bias=(-1 if is_r else 0))
            else:
                in_cheek_sh = x in (12, 13)
                if y >= 30:
                    c = TC[3] if y == 31 else TC[11]
                elif sy_in == 0:
                    c = TC[15] if in_cheek_sh else (PL[7] if x < 42 else TC[23])
                elif sy_in in (1, 2, 3):
                    is_v_slab = ((x + step_idx * 5) % 10) == 0
                    if 27 <= x <= 36:
                        c = GD[0] if x in (27, 36) else (RD[12] if sy_in < 3 else RD[7])
                    elif in_cheek_sh:
                        c = TC[13]
                    else:
                        c = TC[16] if is_v_slab else (TC[23] if x < 38 else TC[20])
                else:
                    c = TC[10] if (x < 38 and not in_cheek_sh) else TC[7]
            B2.put(px, w, h, x, y, c)
    for bx_s in (6, 57):
        _paint_iron_tripod_brazier(px, w, h, bx_s, 27)

    out.append((
        {
            "id": "cf_stair_sandstone_4w",
            "name": "버들 황토사암 3/4 경사소매돌 광폭 대계단 4x2",
            "role": "terrace_stair",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        im_st,
    ))

    # 7. `#20` `gatehouse.png`-Grade Steep Conical Indigo-Slate Spire (`4x5 = 64x80`, `H/W = 0.97`!)
    #    & Curved `◡` Crimson-Brick Cylinder (`R=22.5 = 46px` shaft -> `58px` cone overhangs by `6px/side`!)
    im_ct = B2.new_canvas(4, 5)  # 64x80 (`y=0..4` in compound!)
    w, h = im_ct.size
    px = im_ct.load()
    cx = 31.5
    R_drum, B_drum = 22.5, 10.5
    _draw_crimson_cylinder_drum(px, w, h, y_start=42, y_end=79, cx=cx, R=R_drum, B_sag=B_drum)

    # Curved radial stone machicolation consoles + `3px` dark curved eave shadow along cone skirt!
    for x in range(4, 60):
        dx = x - cx
        if abs(dx) > R_drum + 1.5:
            continue
        nx_d = max(-1.0, min(1.0, dx / (R_drum + 1.5)))
        nx_c = max(-1.0, min(1.0, dx / 29.0))
        ye = int(round(45.5 + 13.5 * math.sqrt(max(0.0, 1.0 - nx_c * nx_c))))
        u = (nx_d + 1.0) * 0.5
        corb = (int(round(math.acos(max(-0.99, min(0.99, -nx_d))) * 9.0)) % 3) != 2
        B2.put(px, w, h, x, min(79, ye + 1), BL[0])
        if abs(dx) <= R_drum + 1.0:
            B2.put(px, w, h, x, min(79, ye + 2), (GY[23] if u < 0.48 else GY[15]) if corb else RD[1])
            B2.put(px, w, h, x, min(79, ye + 3), (GY[18] if u < 0.48 else GY[10]) if corb else RD[2])

    # Curved `◡` belfry windows placed on the curved flanks (`wcx=19.5, 43.5`) so `sag(x)` curves BOTH head & sill visibly!
    _paint_curved_cylinder_window(px, w, h, cx_drum=cx, R_drum=R_drum, B_sag=B_drum, wcx=19.5, half_w=2.8, y_base_top=57.5, win_h=9.0)
    _paint_curved_cylinder_window(px, w, h, cx_drum=cx, R_drum=R_drum, B_sag=B_drum, wcx=43.5, half_w=2.8, y_base_top=57.5, win_h=9.0)

    # Steep Analytic 3D Conical Indigo-Slate Spire (`y_a=4.0, H=41.5, R=29.0, B=13.5` -> total spire height `55px` vs `58px` width = `0.95`!)
    y_a, H, R, B = 4.0, 41.5, 29.0, 13.5
    H2_B2 = H * H - B * B
    for y in range(4, 61):
        dy = y - y_a
        if dy < 0.0:
            continue
        for x in range(w):
            dx = x - cx
            if abs(dx) > R:
                continue
            disc = dy * dy - H2_B2 * ((dx / R) ** 2)
            if disc < 0.0:
                continue
            s = (H * dy - B * math.sqrt(disc)) / H2_B2
            if s < 0.0 or s > 1.0:
                continue
            y_max_eave = y_a + H + B * math.sqrt(max(0.0, 1.0 - (dx / R) ** 2))
            if y > y_max_eave + 0.25:
                continue

            nx_c = max(-1.0, min(1.0, dx / max(1.2, s * R)))
            u = (nx_c + 1.0) * 0.5
            ring_f = s * 12.0
            row_i = int(ring_f)
            cy_frac = ring_f - row_i
            ang_f = (math.acos(max(-0.99, min(0.99, -nx_c))) / math.pi) * max(3.0, round(s * 15.0))
            sx_frac = (ang_f + (0.5 if row_i % 2 else 0.0)) % 1.0
            hv = _hash2(int(ang_f), row_i, 137)

            if y >= y_max_eave - 0.95 or s >= 0.97:
                c = BL[6] if u < 0.26 else (BL[4] if u < 0.62 else BL[1])
            elif disc < 3.0 and y < 38:
                c = BL[6] if dx < 0 else BL[1]
            else:
                is_seam = (cy_frac > 0.76) or (sx_frac > 0.80)
                if u < 0.34:
                    c = (BL[4] if cy_frac <= 0.82 else BL[1]) if is_seam else (BL[7] if (cy_frac < 0.32 and sx_frac < 0.42 and hv % 6 == 0) else (BL[6] if cy_frac < 0.58 else BL[5]))
                elif u < 0.64:
                    c = BL[1] if is_seam else (BL[7] if (cy_frac < 0.30 and sx_frac < 0.38 and hv % 11 == 0) else (BL[6] if cy_frac < 0.32 else (BL[5] if cy_frac < 0.58 else BL[4])))
                elif u < 0.86:
                    c = BL[1] if is_seam else ((BL[4] if hv % 2 == 0 else BL[3]) if cy_frac < 0.45 else BL[2])
                else:
                    c = BL[1] if (is_seam or cy_frac > 0.5) else BL[2]
            B2.put(px, w, h, x, y, c)

    B2.vline(px, w, h, 31, 0, 5, GD[1])
    B2.vline(px, w, h, 32, 1, 5, TC[21])
    B2.hline(px, w, h, 33, 38, 1, GD[1])
    B2.hline(px, w, h, 33, 36, 2, GD[0])

    out.append((
        {
            "id": "cf_tower_crimson_conical_4w",
            "name": "버들 적벽돌 원통·급경사 청석 원뿔 포탑 크라운 4x5",
            "role": "tower_top",
            "w": 4,
            "h": 5,
            "projection": "radial_34",
        },
        im_ct,
    ))

    # 7b. `cf_tower_crimson_cyl_shaft_a_4w` & `b_4w` (`4x2 = 64x32`, curved `◡` windows & `gatehouse.png` cruciform slits!)
    for s_var, alt_sd in (("a", 433), ("b", 577)):
        im_cs = B2.new_canvas(4, 2)
        w, h = im_cs.size
        px = im_cs.load()
        _draw_crimson_cylinder_drum(px, w, h, y_start=0, y_end=31, cx=31.5, R=22.5, B_sag=10.0, top_cornice=(s_var == "a"), alt_seed=alt_sd)
        if s_var == "a":
            _paint_curved_cylinder_window(px, w, h, cx_drum=31.5, R_drum=22.5, B_sag=10.0, wcx=20.0, half_w=2.8, y_base_top=7.0, win_h=9.5)
            _paint_curved_cylinder_window(px, w, h, cx_drum=31.5, R_drum=22.5, B_sag=10.0, wcx=43.0, half_w=2.8, y_base_top=7.0, win_h=9.5)
        else:
            _paint_curved_cruciform_slit(px, w, h, cx_drum=31.5, R_drum=22.5, B_sag=10.0, sx=22, y_mid_base=11.0)
            _paint_curved_cruciform_slit(px, w, h, cx_drum=31.5, R_drum=22.5, B_sag=10.0, sx=41, y_mid_base=11.0)
            _paint_heraldic_banner(px, w, h, 29, 13, 15, "crimson_gold")
        out.append((
            {
                "id": f"cf_tower_crimson_cyl_shaft_{s_var}_4w",
                "name": f"버들 적벽돌 원통형 곡률 포탑 탑신 {s_var.upper()} 4w",
                "role": "tower_shaft",
                "w": 4,
                "h": 2,
            },
            im_cs,
        ))

    # 7c. `cf_tower_crimson_cyl_base_4w` (`4x2 = 64x32`, `radial_34`, `grounded=True`, DARK granite radial plinth!)
    im_cb = B2.new_canvas(4, 2)
    w, h = im_cb.size
    px = im_cb.load()
    _draw_crimson_cylinder_drum(
        px,
        w,
        h,
        y_start=0,
        y_end=31,
        cx=31.5,
        R=22.5,
        B_sag=9.0,
        curved_bottom=True,
        top_cornice=True,
        battered_flare=2.5,
    )
    out.append((
        {
            "id": "cf_tower_crimson_cyl_base_4w",
            "name": "버들 적벽돌 원통형 포탑 암화강암 방사석축 기단 4w",
            "role": "tower_base",
            "w": 4,
            "h": 2,
            "projection": "radial_34",
            "minEllipseSagPx": 7,
            "minEllipseRatio": 0.25,
            "grounded": True,
        },
        im_cb,
    ))

    # 7d. `#20` Garrison Curtain-Roof (`cf_crimson_curtain_roof_mA/mB`, `1x2 = 16x32`, `roof_mid`) + True 3/4 Dormer (`dormer_34`)!
    #     Tucks horizontal indigo-slate courses cleanly behind the flanking conical turrets (ZERO colliding orange hip rafters!)
    for r_var, seed_r in (("mA", 853), ("mB", 863)):
        im_cr = B2.new_canvas(1, 2)
        rw, rh = im_cr.size
        rpx = im_cr.load()
        off_r = 8 if r_var == "mB" else 0
        for y in range(2, rh):
            for x in range(rw):
                if y in (2, 3):
                    c = GD[1] if (y == 2 and (x + off_r) % 3 != 0) else TC[18]
                elif y == 31:
                    c = BL[0]
                else:
                    c = B2.slate_scale_pixel(x + off_r, y, tone=0, seed=seed_r)
                rpx[x, y] = c
        out.append((
            {"id": f"cf_crimson_curtain_roof_{r_var}", "name": f"버들 적벽돌 기사단성 본성 청석지붕 {r_var}", "role": "roof_mid", "w": 1, "h": 2},
            im_cr,
        ))

    # True 3/4 Receding Dormer (`cf_crimson_dormer_2w`, `2x2 = 32x32`, `dormer_34`) — `10px` receding ridge + sunlit left / shaded right slope!
    im_dm = B2.new_canvas(2, 2)
    dw, dh = im_dm.size
    dpx = im_dm.load()
    for y in range(6, 20):
        hw_d = 2 + (y - 6) * 8 // 13
        for x in range(16 - hw_d, 16 + hw_d + 1):
            if y < 14:
                # 3/4 Receding ridge & sunlit left (`BL[6]`) vs shaded right (`BL[2]`) dormer roof slopes!
                c = GD[1] if x == 16 else (BL[6] if x < 16 else BL[2])
            else:
                c = GY[24] if abs(x - 16) >= hw_d - 1 else (BL[5] if x < 16 else BL[3])
            B2.put(dpx, dw, dh, x, y, c)
    for y in range(16, 28):
        for x in range(10, 23):
            if x >= 21:
                # 3/4 Shaded East dormer cheek wall!
                c = RD[5] if y % 4 != 3 else RD[1]
            elif x in (10, 11, 20) or y in (16, 26):
                c = GY[24] if x < 16 else GY[16]
            elif y == 27:
                c = BL[0]
            elif x == 15 or y == 21:
                c = GY[3]
            else:
                c = BL[6] if (x < 15 and y < 21) else BL[3]
            B2.put(dpx, dw, dh, x, y, c)
    out.append(({"id": "cf_crimson_dormer_2w", "name": "버들 적벽돌 기사단성 3/4 입체 지붕창 2w", "role": "dormer_34", "w": 2, "h": 2}, im_dm))
    out.append((
        {"id": "cf_eave_parapet_crimson_m", "name": "버들 적벽돌 본성 처마밑 3/4 성벽보도 총안 중", "role": "band_mid", "w": 1, "h": 2},
        _paint_34_crenel_parapet_band("crimson", "m", under_roof=True),
    ))

    # 8. Fortress Arched Twin Windows (`2x2 = 32x32`, `window` — calm Beodeul glass + sub-sill shadow, ZERO flat 6x6 or static!)
    for w_style, w_name in (
        ("granite", "버들 화강암 성곽 철창 쌍아치창 2w"),
        ("basalt", "버들 흑현무암 화톳불 총안 쌍창 2w"),
        ("sandstone", "버들 황토사암 아치 격자 성곽창 2w"),
        ("crimson", "버들 적벽돌 백석귀돌 아치 성곽창 2w"),
    ):
        im_w = B2.new_canvas(2, 2)
        ww, wh = im_w.size
        wpx = im_w.load()
        for ox in ((4, 18)):
            wcx = ox + 4.5
            c_fr_hi = PL[8] if w_style == "sandstone" else (GY[14] if w_style == "basalt" else GY[24])
            c_fr_sh = TC[10] if w_style == "sandstone" else (GY[4] if w_style == "basalt" else GY[12])
            c_sill_sh = TC[3] if w_style == "sandstone" else (BL[0] if w_style == "basalt" else GY[3])
            for wy in range(5, 25):
                for wx in range(ox, ox + 10):
                    if wy < 10 and math.hypot(wx - wcx, wy - 10) > 5.0:
                        continue
                    is_border = wx in (ox, ox + 9) or (wy < 10 and math.hypot(wx - wcx, wy - 10) >= 3.6)
                    if is_border:
                        wpx[wx, wy] = c_fr_hi if wx < wcx else c_fr_sh
                    elif wx == int(wcx) or wy in (14, 19):
                        wpx[wx, wy] = GY[2]
                    elif w_style in ("basalt", "sandstone") and wy >= 15:
                        # Smooth clustered candle/forge glow (no 1px checkerboard!)
                        wpx[wx, wy] = GD[1] if (wy in (16, 17) and wx in (ox + 2, ox + 3)) else (GD[0] if wy < 20 else TC[20])
                    else:
                        # Calm deep slate-navy glass with 2px diagonal sky glint!
                        is_glint = (wx - ox + wy) in (10, 11) and wy < 14
                        wpx[wx, wy] = BL[6] if is_glint else (BL[3] if wx < wcx else BL[2])
            B2.hline(wpx, ww, wh, ox - 1, ox + 10, 25, c_fr_hi)
            B2.hline(wpx, ww, wh, ox - 1, ox + 10, 26, c_fr_sh)
            B2.hline(wpx, ww, wh, ox, ox + 9, 27, c_sill_sh)
        out.append((
            {"id": f"cf_win_{w_style}_2w", "name": w_name, "role": "window", "w": 2, "h": 2},
            im_w,
        ))

    # Dedicated centered Right-Wing Basalt Window (`ox=(7, 19)` -> `global x=167..188`, center `177.5` inside `x=160..199`!)
    im_wbr = B2.new_canvas(2, 2)
    wpx = im_wbr.load()
    for ox in (7, 20):
        wcx = ox + 4.5
        for wy in range(5, 25):
            for wx in range(ox, ox + 10):
                if wy < 10 and math.hypot(wx - wcx, wy - 10) > 5.0:
                    continue
                is_border = wx in (ox, ox + 9) or (wy < 10 and math.hypot(wx - wcx, wy - 10) >= 3.6)
                if is_border:
                    wpx[wx, wy] = GY[14] if wx < wcx else GY[4]
                elif wx == int(wcx) or wy in (14, 19):
                    wpx[wx, wy] = GY[2]
                elif wy >= 15:
                    wpx[wx, wy] = GD[1] if (wy in (16, 17) and wx in (ox + 2, ox + 3)) else (GD[0] if wy < 20 else TC[20])
                else:
                    is_glint = (wx - ox + wy) in (10, 11) and wy < 14
                    wpx[wx, wy] = BL[6] if is_glint else (BL[3] if wx < wcx else BL[2])
        B2.hline(wpx, 32, 32, ox - 1, ox + 10, 25, GY[14])
        B2.hline(wpx, 32, 32, ox - 1, ox + 10, 26, GY[4])
        B2.hline(wpx, 32, 32, ox, ox + 9, 27, BL[0])
    out.append(({"id": "cf_win_basalt_r_2w", "name": "버들 흑현무암 우익 중앙정렬 쌍창 2w", "role": "window", "w": 2, "h": 2}, im_wbr))

    return out


def build_all_b5_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    style_labels = {
        "granite": "화강암 마름돌",
        "basalt": "흑현무암 철갑석",
        "sandstone": "황토사암 거석",
        "crimson": "적벽돌 백석귀돌",
    }
    for style, ko in style_labels.items():
        for end, r_role, end_ko in (("l", "band_left", "좌"), ("m", "band_mid", "중"), ("r", "band_right", "우")):
            out.append((
                {
                    "id": f"cf_parapet_{style}_{end}",
                    "name": f"버들 {ko} 3/4 성벽보도 총안 상단 {end_ko}",
                    "role": r_role,
                    "w": 1,
                    "h": 2,
                },
                _paint_34_crenel_parapet_band(style, end),
            ))
        for var, r_role, v_ko, is_gr in (
            ("l", "wall_left", "외벽 좌", False),
            ("mA", "wall_mid", "외벽 중A", False),
            ("mB", "wall_mid", "외벽 중B", False),
            ("r", "wall_right", "외벽 우", False),
            ("pl", "wall_left", "성벽 기단 좌", True),
            ("pmA", "wall_mid", "성벽 기단 중A", True),
            ("pmB", "wall_mid", "성벽 기단 중B", True),
            ("pr", "wall_right", "성벽 기단 우", True),
        ):
            pdef: dict[str, Any] = {
                "id": f"cf_wall_{style}_{var}",
                "name": f"버들 {ko} {v_ko}",
                "role": r_role,
                "w": 1,
                "h": 2,
            }
            if is_gr:
                pdef["grounded"] = True
            out.append((pdef, _paint_wall_tile(style, var)))

        # `basalt` gate sits directly on plaza (`grounded=True`, `botLum <= 40`); `#17`, `#19`, `#20` sit above threshold stairs (`C6=0`)!
        is_grounded_gate = style == "basalt"
        out.append((
            {
                "id": f"cf_gate_{style}_4w",
                "name": f"버들 {ko} 3/4 문루지붕 대성문 4x4",
                "role": "grand_portal",
                "w": 4,
                "h": 4,
                **({"grounded": True} if is_grounded_gate else {}),
            },
            _build_fortress_gatehouse_4w(style, open_breezeway=False, grounded=is_grounded_gate, seamless_sides=False),
        ))

    out.append((
        {
            "id": "cf_barbican_granite_open_4w",
            "name": "버들 화강암 왕성 3/4 성벽보도·개방 옹성 대성문 4x4",
            "role": "piloti_bay",
            "w": 4,
            "h": 4,
            "grounded": True,
        },
        _build_fortress_gatehouse_4w("granite", open_breezeway=True, grounded=True, seamless_sides=True),
    ))

    for sq_style in ("granite", "basalt", "sandstone"):
        out.extend(_build_square_battlement_tower_4w(sq_style))

    out.extend(build_special_castle_parts(pal))
    return out


def _fwall(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_wall_{style}_l" if l_out else f"cf_wall_{style}_mA",
        "mids": [f"cf_wall_{style}_mA", f"cf_wall_{style}_mB"],
        "right": f"cf_wall_{style}_r" if r_out else f"cf_wall_{style}_mB",
    }


def _fplinth(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_wall_{style}_pl" if l_out else f"cf_wall_{style}_pmA",
        "mids": [f"cf_wall_{style}_pmA", f"cf_wall_{style}_pmB"],
        "right": f"cf_wall_{style}_pr" if r_out else f"cf_wall_{style}_pmB",
    }


def _fparapet(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_parapet_{style}_l" if l_out else f"cf_parapet_{style}_m",
        "mids": [f"cf_parapet_{style}_m"],
        "right": f"cf_parapet_{style}_r" if r_out else f"cf_parapet_{style}_m",
    }


def build_b5_compound_specs() -> list[dict[str, Any]]:
    # -----------------------------------------------------------------------
    # 17. bd-bgen-granite-royal-citadel (`cloister_quad`, XL 18x14)
    #     Connected 4-sided Quadrangle (`N`, `S`, `E`, `W` 3/4 rampart walkways!),
    #     `16px`-deep tower box-decks + hatches, `36px` 3/4 Donjon hip roof, `20px` 3/4 gate roof!
    # -----------------------------------------------------------------------
    c17_stamps: list[dict[str, Any]] = [
        _fparapet("granite", 3, 2, 12, l_out=False, r_out=False),
        _fwall("granite", 3, 4, 12, l_out=False, r_out=False),
        _fplinth("granite", 3, 6, 12, l_out=False, r_out=False),
        {"part": "cf_win_granite_2w", "x": 4, "y": 4},
        {"part": "cf_win_granite_2w", "x": 12, "y": 4},
        {"part": "cf_crown_granite_donjon_6w", "x": 6, "y": 0},
        {"part": "cf_gate_granite_4w", "x": 7, "y": 4},
        {"part": "sl_portal_stair_4w", "x": 7, "y": 8},

        # True `cloister_quad` West & East N-S 3/4 Paved Rampart Walkways (`x=1..2` & `x=15..16, y=5..9`)!
        {"part": "cf_side_rampart_granite_w_2w", "x": 1, "y": 5},
        {"part": "cf_side_rampart_granite_e_2w", "x": 15, "y": 5},

        # NW & NE Corner Bastion Towers (`x=0..3` & `x=14..17, y=1..6`)
        {"part": "cf_tower_granite_base_4w", "x": 0, "y": 5},
        {"part": "cf_tower_granite_shaft_b_4w", "x": 0, "y": 4},
        {"part": "cf_tower_granite_top_4w", "x": 0, "y": 1},
        {"part": "cf_tower_granite_base_4w", "x": 14, "y": 5},
        {"part": "cf_tower_granite_shaft_b_4w", "x": 14, "y": 4},
        {"part": "cf_tower_granite_top_4w", "x": 14, "y": 1},

        # South Crenellated Allure Curtain Walls (`x=3..6` & `x=11..14, y=10..13`) + Open 3D Barbican (`x=7..10, y=10..13`)!
        _fparapet("granite", 3, 10, 4, l_out=False, r_out=False),
        _fplinth("granite", 3, 12, 4, l_out=False, r_out=False),
        _fparapet("granite", 11, 10, 4, l_out=False, r_out=False),
        _fplinth("granite", 11, 12, 4, l_out=False, r_out=False),
        {"part": "cf_barbican_granite_open_4w", "x": 7, "y": 10},

        # Forward SW & SE Granite Corner Bastion Towers (`x=0..3` & `x=14..17, y=6..13`, varied `shaft` + `shaft_b`!)
        {"part": "cf_tower_granite_base_4w", "x": 0, "y": 12},
        {"part": "cf_tower_granite_shaft_b_4w", "x": 0, "y": 10},
        {"part": "cf_tower_granite_shaft_4w", "x": 0, "y": 8},
        {"part": "cf_tower_granite_top_4w", "x": 0, "y": 6},
        {"part": "cf_tower_granite_base_4w", "x": 14, "y": 12},
        {"part": "cf_tower_granite_shaft_b_4w", "x": 14, "y": 10},
        {"part": "cf_tower_granite_shaft_4w", "x": 14, "y": 8},
        {"part": "cf_tower_granite_top_4w", "x": 14, "y": 6},
    ]

    # -----------------------------------------------------------------------
    # 18. bd-bgen-basalt-ironclad-keep (`skybridge_twin`, XL 16x13)
    #     Every single column `x=0..255` has a deep 3/4 top surface:
    #     `16px` tower decks, `36px` 3/4 dark-slate Fortress Hip Roofs on both keep wings,
    #     `16px` cobbled skybridge allure deck with level piers (`y=191`), `20px` 3/4 gate roof,
    #     and forward-stepping East Armory Bastion (`y=207` cleanly at `x=160` wing boundary)!
    # -----------------------------------------------------------------------
    c18_stamps: list[dict[str, Any]] = [
        # Ground Plane A (`y=191`): Unified `6w` West Donjon Keep (`x=0..5, y=1..11`) + Skybridge (`x=6..9, y=7..11`)
        # + Unified `6w` East Armory Keep (`x=10..15, y=2..11`, full `34px` cliff-free symmetric 3/4 slate hipped roof)!
        {"part": "cf_basalt_keep_crown_6w", "x": 0, "y": 1},
        _fwall("basalt", 0, 4, 6, l_out=True, r_out=True),
        _fwall("basalt", 0, 6, 6, l_out=True, r_out=True),
        _fwall("basalt", 0, 8, 6, l_out=True, r_out=True),
        _fplinth("basalt", 0, 10, 6, l_out=True, r_out=True),
        {"part": "cf_win_basalt_2w", "x": 1, "y": 5},
        {"part": "cf_win_basalt_2w", "x": 3, "y": 5},

        # Central `4x5` Level-Pier 3/4 Allure Basalt Skybridge (`x=6..9, y=7..11` -> `y=191`, pixel-exact `10px` plinth!)
        {"part": "cf_skybridge_basalt_4w", "x": 6, "y": 7},

        # Unified `6w` East Armory Keep (`x=10..15, y=2..11`, cliff-free symmetric `cf_basalt_keep_crown_6w`, `25px` window-cornice clearance!)
        {"part": "cf_basalt_keep_crown_6w", "x": 10, "y": 2},
        _fwall("basalt", 10, 5, 6, l_out=True, r_out=True),
        _fwall("basalt", 10, 7, 6, l_out=True, r_out=True),
        _fwall("basalt", 10, 8, 6, l_out=True, r_out=True),
        _fplinth("basalt", 10, 10, 6, l_out=True, r_out=True),
        {"part": "cf_win_basalt_2w", "x": 11, "y": 6},
        {"part": "cf_win_basalt_2w", "x": 13, "y": 6},

        # Ground Plane B (`+16px` forward step to `y=207`!): Symmetric `4x4` West Barbican (`x=1..4, y=9..12`) & East Armory Outwork (`x=11..14, y=9..12`)!
        {"part": "cf_gate_basalt_4w", "x": 1, "y": 9},
        {"part": "cf_arcade_basalt_armory_4w", "x": 11, "y": 9},
    ]

    # -----------------------------------------------------------------------
    # 19. bd-bgen-sandstone-frontier-bastion (`terrace_acropolis`, XL 16x13)
    #     `16px` 3/4 bastion cannon deck, `14px` sunlit terrace walkway behind south merlons,
    #     3/4 sloped stair cheek walls, `20px` 3/4 terracotta gate roof, and `8px/side` tower overhang!
    # -----------------------------------------------------------------------
    c19_stamps: list[dict[str, Any]] = [
        {"part": "cf_sand_roof_l2", "x": 0, "y": 2},
        {"macro": "band_span", "x": 2, "y": 2, "w": 12, "left": "cf_sand_roof_mA", "mids": ["cf_sand_roof_mB", "cf_sand_roof_mA"], "right": "cf_sand_roof_mB"},
        _fwall("sandstone", 0, 5, 13, l_out=True, r_out=False),
        _fwall("sandstone", 0, 6, 13, l_out=True, r_out=False),
        _fplinth("sandstone", 0, 8, 13, l_out=True, r_out=False),
        {"part": "cf_win_sandstone_2w", "x": 1, "y": 6},
        {"part": "cf_win_sandstone_2w", "x": 4, "y": 6},
        {"part": "cf_win_sandstone_2w", "x": 10, "y": 6},
        {"part": "cf_gate_sandstone_4w", "x": 6, "y": 6},

        # East 5-Storey 3-Arch Frontier Beacon Pavilion Watchtower (`x=12..15, y=0..9`, varied `shaft` + `shaft_b`!)
        {"part": "cf_tower_sandstone_base_4w", "x": 12, "y": 8},
        {"part": "cf_tower_sandstone_shaft_b_4w", "x": 12, "y": 6},
        {"part": "cf_tower_sandstone_shaft_4w", "x": 12, "y": 4},
        {"part": "cf_tower_sandstone_top_4w", "x": 12, "y": 0},

        # Lower Rampart Terrace (`x=2..15, y=10..11`, capped cleanly on East by `cf_rampart_sandstone_r_2w`!)
        {"part": "cf_rampart_sandstone_2w", "x": 2, "y": 10},
        {"part": "cf_rampart_sandstone_2w", "x": 4, "y": 10},
        {"part": "cf_stair_sandstone_4w", "x": 6, "y": 10},
        {"part": "cf_rampart_sandstone_2w", "x": 10, "y": 10},
        {"part": "cf_rampart_sandstone_2w", "x": 12, "y": 10},
        {"part": "cf_rampart_sandstone_r_2w", "x": 14, "y": 10},
        {"part": "cf_bastion_sandstone_outwork_4w", "x": 0, "y": 9},
    ]

    # -----------------------------------------------------------------------
    # 20. bd-bgen-crimson-garrison-castle (`courtyard_u`, XL 16x13)
    #     Steep `56px` (`H/W=0.97`) conical spires overhanging `46px` curved drums, `sag(x)`-curved
    #     windows & cruciform slits, horizontal curtain roof tucked behind cones + 3/4 dormers,
    #     `great-hall.png` `20px` 3/4 slate gatehouse roof + Tudor gates, and dark granite plinths!
    # -----------------------------------------------------------------------
    c20_stamps: list[dict[str, Any]] = [
        {"macro": "band_span", "x": 2, "y": 1, "w": 12, "left": "cf_crimson_curtain_roof_mA", "mids": ["cf_crimson_curtain_roof_mB", "cf_crimson_curtain_roof_mA"], "right": "cf_crimson_curtain_roof_mB"},
        {"part": "cf_crimson_dormer_2w", "x": 4, "y": 1},
        {"part": "cf_crimson_dormer_2w", "x": 10, "y": 1},
        {"macro": "band_span", "x": 2, "y": 3, "w": 12, "left": "cf_eave_parapet_crimson_m", "mids": ["cf_eave_parapet_crimson_m"], "right": "cf_eave_parapet_crimson_m"},
        _fwall("crimson", 2, 5, 12, l_out=False, r_out=False),
        _fplinth("crimson", 2, 7, 12, l_out=False, r_out=False),
        {"part": "cf_win_crimson_2w", "x": 4, "y": 5},
        {"part": "cf_win_crimson_2w", "x": 10, "y": 5},
        {"part": "cf_gate_crimson_4w", "x": 6, "y": 5},
        {"part": "sl_portal_stair_4w", "x": 6, "y": 9},

        # Twin Forward-Projecting Cylindrical Crimson-Brick Conical Turrets (`x=0..3` & `x=12..15, y=0..12`!)
        {"part": "cf_tower_crimson_cyl_base_4w", "x": 0, "y": 11},
        {"part": "cf_tower_crimson_cyl_shaft_b_4w", "x": 0, "y": 9},
        {"part": "cf_tower_crimson_cyl_shaft_a_4w", "x": 0, "y": 7},
        {"part": "cf_tower_crimson_cyl_shaft_b_4w", "x": 0, "y": 5},
        {"part": "cf_tower_crimson_conical_4w", "x": 0, "y": 0},

        {"part": "cf_tower_crimson_cyl_base_4w", "x": 12, "y": 11},
        {"part": "cf_tower_crimson_cyl_shaft_b_4w", "x": 12, "y": 9},
        {"part": "cf_tower_crimson_cyl_shaft_a_4w", "x": 12, "y": 7},
        {"part": "cf_tower_crimson_cyl_shaft_b_4w", "x": 12, "y": 5},
        {"part": "cf_tower_crimson_conical_4w", "x": 12, "y": 0},
    ]

    return [
        {
            "id": "bd-bgen-granite-royal-citadel",
            "name": "버들 화강암 마름돌 왕성 & 4각 총안 옹성",
            "topology": "cloister_quad",
            "tier": "xlarge",
            "w": 18,
            "h": 14,
            "door": {"dx": 8, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 12, "w": 1, "h": 1},
            "labels": {
                "ko": "버들 왕성",
                "en": "ROYAL CITADEL",
                "ja": "柳港王城",
                "zh": "柳港王城",
            },
            "passableCells": [
                [8, 12], [9, 12],
                [8, 11], [9, 11],
                [8, 10], [9, 10],
                *[[qx, 9] for qx in range(4, 14)],
                [8, 8], [9, 8],
            ],
            "description": "불규칙 다듬돌 화강암 사면 성벽보도(Allure)와 4각 옥상보도 귀탑 4기가 내성 광장을 감싸고, 3/4 청석 우진각 대천수각과 입체 궁륭 옹성 대성문이 자리한 버들 왕성.",
            "tags": ["beodeul", "castle", "citadel", "fortress", "granite", "royal", "keep"],
            "stamps": c17_stamps,
        },
        {
            "id": "bd-bgen-basalt-ironclad-keep",
            "name": "흑현무암 철갑 요새성 & 성벽 구름다리",
            "topology": "skybridge_twin",
            "tier": "xlarge",
            "w": 16,
            "h": 13,
            "door": {"dx": 2, "dy": 12, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 11, "w": 1, "h": 1},
            "labels": {
                "ko": "흑철 요새성",
                "en": "IRONCLAD KEEP",
                "ja": "黒鉄要塞城",
                "zh": "黑铁要塞城",
            },
            "passableCells": [
                [7, 11], [8, 11],
                [7, 10], [8, 10],
                [7, 9], [8, 9],
            ],
            "description": "암회색 현무암 거석 성벽과 암청석 우진각 본성 지붕 위로 쇠삼발이 화톳불 쌍망루가 타오르고, 3/4 석재 보도 구름다리와 철갑 대성문이 위용을 뽐내는 요새성.",
            "tags": ["beodeul", "castle", "fortress", "keep", "basalt", "ironclad", "skybridge"],
            "stamps": c18_stamps,
        },
        {
            "id": "bd-bgen-sandstone-frontier-bastion",
            "name": "황토사암 변경 대성채 & 성곽 축대계단",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 16,
            "h": 13,
            "door": {"dx": 7, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "황토 변경성채",
                "en": "SAND BASTION",
                "ja": "砂岩辺境城砦",
                "zh": "砂岩边塞堡",
            },
            "description": "풍화된 황토·사암 거석 성벽과 3/4 포대데크 치성 보루·테라스 성곽 축대 위로 경사 소매돌 대계단이 오르고, 3연 아치 봉화대 사모망루가 방어선을 지키는 변경 대성채.",
            "tags": ["beodeul", "castle", "fortress", "bastion", "sandstone", "rampart", "terrace"],
            "stamps": c19_stamps,
        },
        {
            "id": "bd-bgen-crimson-garrison-castle",
            "name": "적벽돌·백석귀돌 근위 기사단성",
            "topology": "courtyard_u",
            "tier": "xlarge",
            "w": 16,
            "h": 13,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "적벽돌 기사단성",
                "en": "GARRISON CASTLE",
                "ja": "赤煉瓦騎士団城",
                "zh": "红砖骑士团城",
            },
            "passableCells": [
                *[[cx, cy] for cy in range(9, 13) for cx in range(4, 12)],
            ],
            "description": "백석 귀돌로 사각 모서리를 치장한 적벽돌 본성과 급경사 방사형 청석 원뿔 쌍포탑·튜더 아치 문루가 석계단 연병장 중정을 감싸는 근위 기사단성.",
            "tags": ["beodeul", "castle", "fortress", "garrison", "brick", "crimson", "courtyard"],
            "stamps": c20_stamps,
        },
    ]


def render_castle_scene(
    comp: AssembledCompound,
    cspec: dict[str, Any],
    chipset: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    grass_tile = B2._crop_chipset_tile(chipset, 737)
    flag_tile = B2._crop_chipset_tile(chipset, 1509)
    plaza_tiles = [B2._crop_chipset_tile(chipset, t) for t in (59792, 59793, 59794, 59795)]

    cw, ch = comp.width, comp.height
    mx, mtop, mbot = 2, 2, 3
    sw, sh = cw + mx * 2, ch + mtop + mbot
    scene = Image.new("RGBA", (sw * TILE_SIZE, sh * TILE_SIZE), (0, 0, 0, 255))

    door = comp.door
    door_cx = mx + door["dx"]
    cid = comp.id

    for gy in range(sh):
        for gx in range(sw):
            lx, ly = gx - mx, gy - mtop
            tile_im = grass_tile
            if gy >= mtop + ch - 1 and 1 <= gx <= sw - 2:
                tile_im = flag_tile if abs(gx - door_cx - 0.5) <= 2.0 else plaza_tiles[(gx + gy * 2) % 4]
            elif cid == "bd-bgen-granite-royal-citadel" and 3 <= lx <= 14 and 8 <= ly <= 13:
                tile_im = flag_tile if lx in (8, 9) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-basalt-ironclad-keep" and ((6 <= lx <= 9 and ly >= 9) or (0 <= lx <= 9 and ly >= 11) or (10 <= lx <= 15 and ly >= 12)):
                tile_im = flag_tile if lx in (2, 3, 7, 8) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-sandstone-frontier-bastion" and 2 <= lx <= 15 and ly >= 11:
                tile_im = flag_tile if lx in (7, 8) else plaza_tiles[(gx + gy) % 4]
            elif cid == "bd-bgen-crimson-garrison-castle" and 3 <= lx <= 12 and ly >= 8:
                tile_im = flag_tile if lx in (7, 8) else plaza_tiles[(gx + gy) % 4]
            scene.paste(tile_im, (gx * TILE_SIZE, gy * TILE_SIZE))

    ox, oy = mx * TILE_SIZE, mtop * TILE_SIZE
    scene.alpha_composite(comp.image, (ox, oy))

    door_south_y = ch if cid in ("bd-bgen-sandstone-frontier-bastion", "bd-bgen-granite-royal-citadel") else (
        door["dy"] + 2 if cid == "bd-bgen-crimson-garrison-castle" else door["dy"] + 1
    )
    hx = ox + door["dx"] * TILE_SIZE + (door["w"] * TILE_SIZE - hero_im.width) // 2
    hy = oy + (door_south_y + 1) * TILE_SIZE - hero_im.height - 4
    scene.alpha_composite(hero_im, (hx, hy))

    if cid == "bd-bgen-basalt-ironclad-keep":
        sx = ox + 7 * TILE_SIZE + (2 * TILE_SIZE - hero_im.width) // 2
        sy = oy + 12 * TILE_SIZE - hero_im.height - 2
        scene.alpha_composite(hero_im, (sx, sy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(out_path, format="PNG", optimize=True)


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    authored = build_all_b5_parts(pal)

    b5_parts_meta: list[dict[str, Any]] = []
    for pdef, pim in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        out_png = PARTS_DIR / fname
        pim.save(out_png, format="PNG", optimize=True)
        rep = verify_part_image(out_png, pal)
        assert rep.ok, f"{pid} failed verify_part_image: {rep}"
        b5_parts_meta.append({**pdef, "file": fname})

    p_errs, p_warns = verify_parts_collection(b5_parts_meta, PARTS_DIR, pal)
    if p_warns:
        print("B5 part warnings:", p_warns)
    assert not p_errs, "B5 part gate errors:\n  - " + "\n  - ".join(p_errs)

    all_parts: list[dict[str, Any]] = []
    for mp in (META_B1_PATH, META_B2_PATH, META_B3_PATH, META_B4_PATH):
        if mp.is_file():
            all_parts.extend(json.loads(mp.read_text(encoding="utf-8"))["parts"])
    all_parts.extend(b5_parts_meta)

    part_defs = {str(p["id"]): p for p in all_parts}
    part_images = {str(p["id"]): Image.open(PARTS_DIR / str(p["file"])).convert("RGBA") for p in all_parts}

    comp_specs = build_b5_compound_specs()
    compounds: list[AssembledCompound] = []
    comp_errs: list[str] = []
    used_topologies: set[str] = set()

    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        comp_errs.extend(cerrs)
        compounds.append(comp)
        used_topologies.add(comp.topology)
        out_comp_png = ASSEMBLED_DIR / f"{comp.id}.png"
        comp.image.save(out_comp_png, format="PNG", optimize=True)
        crep = verify_part_image(out_comp_png, pal)
        assert crep.ok, f"{comp.id} failed palette/alpha check: {crep}"

    assert not comp_errs, "B5 compound gate errors:\n  - " + "\n  - ".join(comp_errs)
    assert len(used_topologies) == 4, f"Expected 4 distinct topologies, got {used_topologies}"

    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    hero_im = B2._load_actor1_hero()
    for idx, (comp, cspec) in enumerate(zip(compounds, comp_specs), start=17):
        render_castle_scene(comp, cspec, chipset, hero_im, SCENES_DIR / f"b5_{idx}.png")

    META_B5_PATH.write_text(
        json.dumps({"parts": b5_parts_meta, "compounds": comp_specs}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK: {len(b5_parts_meta)} `cf_*` castle parts verified (0 errors), {len(compounds)} XL castles assembled!")
    for idx, comp in enumerate(compounds, start=17):
        print(
            f"  [{idx}] {comp.id:38s} {comp.width:2d}x{comp.height:<2d} ({comp.tier:6s}, {comp.topology:18s}) "
            f"open={comp.open_cell_ratio * 100:4.1f}% -> scenes/b5_{idx}.png"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
