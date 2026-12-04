#!/usr/bin/env python3
"""Worker B3 — Beodeul (`버들항`) Civic & Guild Expansion Kit (`cg_*`) + 4 L/XL Compounds.

Expands `beodeul-city-bgen-v1` from 8 -> 12 compounds (+4 iconic civic/guild landmarks):
  9.  `bd-bgen-clocktower-city-hall`        (`asymmetric_tower_l`, L 13x10)
  10. `bd-bgen-alchemist-apothecary-lodge`  (`canopy_annex`,       L 11x9)
  11. `bd-bgen-blacksmith-foundry-courtyard`(`courtyard_u`,        L 12x9)
  12. `bd-bgen-grand-library-rotunda`       (`cruciform_portico`, XL 16x11)

Strictly locked 100% to `harness/building-gen/palettes/beodeul-city.json` (pv=0, av=0, pb=0)
and v3 pixel craft of `b1_beodeul_harbour_civic.py` & `b2_beodeul_noble_citadel.py`:
  - `P7`: `hip_34`, `pavilion_34` (`cg_tower_slate_clock_top`), `radial_34` (`cg_rotunda_library_dome_6w`)
  - `P8`: Dark dressed-granite ground plinths (`botLum <= 95`)
  - `P9`: True 3/4 top-down chimneys (`cg_chimney_alchemist_flue`, `cg_chimney_blast_furnace`)
  - `P10` + `C5`: Unbroken foreground `porch_column` shafts (`cg_veranda_herb_col_*`)
  - `C6`: Stair Overbite (`cg_porch_overbite_stair`, `cg_stair_library_6w` — zero shadow-cut stairs!)
  - 4-locale `signSlot` + `labels` (`ko`, `en`, `ja`, `zh`) on every new compound.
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

import b1_beodeul_harbour_civic as B1  # noqa: E402
import b2_beodeul_noble_citadel as B2  # noqa: E402

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
OUT_ROOT = ROOT / "tiledata" / "beodeul-city" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
ASSEMBLED_DIR = OUT_ROOT / "assembled"
SCENES_DIR = OUT_ROOT / "scenes"
META_B1_PATH = OUT_ROOT / "meta_b1.json"
META_B2_PATH = OUT_ROOT / "meta_b2.json"
META_B3_PATH = OUT_ROOT / "meta_b3.json"

CHIPSET_PATH = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
ACTOR_PATH = ROOT / "public" / "assets" / "easyrpg" / "charset" / "Actor1.png"

Canvas = B1.Canvas


# ===========================================================================
# 1. Civic Clocktower Parts (`cg_tower_slate_clock_top`, `shaft`, `base`, `portal`, `window`)
# ===========================================================================


def build_civic_clocktower_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    bl = pal.ramps["blue"]
    gd = pal.ramps["gold"]
    gr = pal.ramps["green"]
    tl = pal.ramps["teal"]

    # -----------------------------------------------------------------------
    # 1. cg_tower_slate_clock_top (4x4 = 64x64, tower_top, pavilion_34)
    #    62px 3/4 4-Slope Indigo-Slate Pavilion Spire overhanging 48px (`x=8..55`)
    #    Dressed Limestone Belfry & Brass Astronomical Civic Clock Chamber!
    # -----------------------------------------------------------------------
    cv_top = Canvas(4, 4, pal)

    # A. Gilded Civic Weathervane & Cardinal Cross (`y=0..4`)
    cv_top.vline(31, 0, 4, gd[1])
    cv_top.vline(32, 1, 4, tc[20])
    cv_top.hline(29, 34, 2, gd[0])
    cv_top.px(31, 0, gy[25])
    cv_top.hline(33, 37, 1, gd[1])
    cv_top.hline(33, 36, 2, tc[22])

    # B. True 3/4 4-Slope Indigo-Slate Pavilion Roof (`x=1..62` = 62px wide, `y=4..32`)
    #    `y=4..12` flares from ridge apex out to `x=1..62`; `y=13..32` (`20px` >= `16px`)
    #    holds crisp vertical West/East side eaves exposing 3/4 foreshortened side slopes!
    for y in range(4, 33):
        if y < 13:
            hw = 2.0 + ((y - 4) / 9.0) * 28.5
            xa = max(1, int(round(31.5 - hw)))
            xb = min(62, int(round(31.5 + hw)))
        else:
            xa, xb = 1, 62
        fh_hw = 1.2 + ((y - 4) / 28.0) * 29.0
        f_lx = 31.5 - fh_hw
        f_rx = 31.5 + fh_hw
        c_row = (y - 4) // 4
        cy_s = (y - 4) % 4
        stag = 2 if (c_row % 2 == 1) else 0

        for x in range(xa, xb + 1):
            tx_s = (x + stag) % 4
            if y == 32:
                col = bl[1] if x > 46 else (bl[5] if tx_s != 3 else bl[2])
            elif y == 31:
                col = bl[6] if x < 28 else (bl[5] if x < 46 else bl[2])
            elif abs(x - f_lx) <= 0.95:
                # Warm bronze West diagonal hip roll (`／`)
                col = tc[22] if cy_s != 3 else tc[15]
            elif abs(x - f_rx) <= 0.95:
                # Warm bronze East diagonal hip roll (`＼`)
                col = tc[16] if cy_s != 3 else tc[10]
            elif x < f_lx:
                # Sunlit West 3/4 side roof facet
                if x == xa:
                    col = bl[1] if y >= 13 else bl[6]
                elif x == xa + 1 and y >= 13:
                    col = bl[6] if cy_s != 3 else bl[4]
                elif cy_s == 3:
                    col = bl[4]
                else:
                    glint = (x == xa + 3 and y in (16, 24))
                    col = bl[7] if glint else (bl[6] if tx_s in (1, 2) else bl[5])
            elif x > f_rx:
                # Shaded East 3/4 side roof facet
                if x == xb or cy_s == 3:
                    col = bl[1]
                else:
                    col = bl[4] if (tx_s == 1 and cy_s == 0) else (bl[3] if cy_s == 1 else bl[2])
            else:
                # South front indigo-slate slope + miniature bronze gablet vent
                if 28 <= x <= 35 and 16 <= y <= 23:
                    d_gab = abs(x - 31.5)
                    if y <= 16 + int(d_gab * 0.9):
                        col = tc[22] if x < 32 else tc[14]
                    elif 30 <= x <= 33 and 19 <= y <= 22:
                        col = gd[1] if (x == 31 and y == 20) else gy[1]
                    else:
                        col = gy[24] if x < 32 else gy[17]
                elif cy_s == 3 or tx_s == 3:
                    col = bl[1] if x >= 40 else bl[3]
                else:
                    glint_f = (x in (22, 38) and y in (14, 26) and cy_s == 0)
                    col = bl[7] if glint_f else (bl[6] if (cy_s == 0 and x < 42) else (bl[5] if x < 44 else bl[4]))
            cv_top.px(x, y, col)

    # C. Moulded White-Limestone Cornice (`x=6..57, y=33..35`) & Narrower 48px Belfry/Clock Chamber (`x=8..55, y=36..63`)
    cv_top.hline(6, 57, 33, gy[25])
    for x in range(6, 58):
        tooth = (x % 4) in (0, 1, 2)
        cv_top.px(x, 34, gy[22] if tooth else gy[10])
    cv_top.hline(7, 56, 35, gy[7])

    B1.paint_stone_wall_1f(
        cv_top, 8, 36, 55, 63, seed=801, quoins_left=True, quoins_right=True, with_plinth=False, top_shadow=True
    )
    # Shaded 3/4 East stone return (`x=51..55`)
    for yy in range(37, 64):
        cv_top.px(54, yy, gy[9])
        cv_top.px(55, yy, gy[5])

    # Flanking arched bronze-bell louvers (`x=13..18` & `x=45..50`, `y=41..55`)
    for lx0 in (13, 45):
        cv_top.hline(lx0, lx0 + 5, 41, gy[22] if lx0 < 32 else gy[16])
        cv_top.rect(lx0, 42, lx0 + 5, 55, gy[2])
        for ly in range(43, 55, 2):
            cv_top.hline(lx0 + 1, lx0 + 4, ly, tc[14] if lx0 < 32 else tc[10])
        cv_top.hline(lx0 - 1, lx0 + 6, 55, gy[20] if lx0 < 32 else gy[15])

    # Grand Circular Brass-Rimmed Civic Clock Dial (`cx=31.5, cy=48.0, r=8.8`)
    for y in range(38, 58):
        for x in range(22, 42):
            d = math.hypot(x - 31.5, y - 48.0)
            if d <= 6.3:
                # Crisp ivory-white enamel clock face with subtle rim bevel
                cv_top.px(x, y, gy[25] if (x + y < 79) else (pl[12] if d < 5.3 else gy[20]))
            elif d <= 8.5:
                # Sculpted 3D gilded-brass bezel ring
                cv_top.px(x, y, gd[1] if (x < 32 and y < 48) else (gd[0] if x < 34 else tc[16]))
            elif d <= 9.4:
                cv_top.px(x, y, gy[6] if x >= 32 else gy[12])
    # Cardinal hour ticks & clock hands (10:10 royal civic time)
    for tx, ty in ((31, 42), (32, 42), (31, 54), (32, 54), (26, 48), (37, 48)):
        cv_top.px(tx, ty, tc[12])
    # Hour & minute hands + golden center boss
    for hx, hy in ((31, 48), (30, 47), (29, 46), (28, 45), (32, 48), (33, 47), (34, 46), (35, 45), (35, 44)):
        cv_top.px(hx, hy, bl[1])
    cv_top.px(31, 48, gd[0])
    cv_top.px(32, 48, tc[18])

    # Moulded stone stringcourse collar at bottom of top section (`y=60..63, x=8..55`)
    cv_top.hline(8, 55, 60, gy[24])
    cv_top.hline(8, 55, 61, pl[10])
    cv_top.hline(8, 55, 62, gy[13])
    cv_top.px(55, 60, gy[10])
    cv_top.px(55, 61, gy[8])
    cv_top.px(55, 62, gy[6])

    out.append((
        {
            "id": "cg_tower_slate_clock_top",
            "name": "버들 청석 사모지붕 대시계탑 상부",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
        },
        cv_top.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 2. cg_tower_clock_shaft_4w (4x2 = 64x32, tower_shaft)
    # -----------------------------------------------------------------------
    cv_sh = Canvas(4, 2, pal)
    B1.paint_stone_wall_1f(
        cv_sh, 8, 0, 55, 31, seed=803, quoins_left=True, quoins_right=True, with_plinth=False, top_shadow=True
    )
    for yy in range(0, 32):
        cv_sh.px(54, yy, gy[9])
        cv_sh.px(55, yy, gy[5])
    # Tall twin-lancet civic stained-glass window (`x=22..41, y=4..26`)
    for y in range(4, 26):
        hw = 3.0 + ((y - 4) / 6.0) * 7.0 if y < 10 else 10.0
        xl = int(round(31.5 - hw))
        xr = int(round(31.5 + hw))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                cv_sh.px(x, y, gy[24] if x == xl else pl[10])
            elif x in (xr - 1, xr):
                cv_sh.px(x, y, gy[15] if x == xr - 1 else gy[9])
            elif x in (31, 32) and y >= 9:
                cv_sh.px(x, y, gy[22] if x == 31 else gy[12])
            elif y in (14, 20):
                cv_sh.px(x, y, gy[8])
            elif y < 10 and abs(x - 31.5) <= 2.0:
                cv_sh.px(x, y, gd[1] if y <= 7 else gd[0])
            else:
                glint = (x in (25, 34) and y in (11, 12))
                cv_sh.px(x, y, bl[7] if glint else (tl[1] if (x + y) % 7 == 0 else (bl[5] if x < 32 else bl[2])))
    cv_sh.hline(20, 43, 26, gy[24])
    cv_sh.hline(20, 43, 27, pl[6])
    cv_sh.hline(21, 42, 28, gy[9])
    out.append((
        {"id": "cg_tower_clock_shaft_4w", "name": "버들 시계탑 석조 스테인드글라스 탑신", "role": "tower_shaft", "w": 4, "h": 2},
        cv_sh.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 2b. cg_tower_belfry_frieze_4w (4x1 = 64x16, tower_shaft)
    #     Carved Stone Balustrade & Rose Trefoil Frieze cleanly separating Clock Chamber & Lancet!
    # -----------------------------------------------------------------------
    cv_bfz = Canvas(4, 1, pal)
    B1.paint_stone_wall_1f(
        cv_bfz, 8, 0, 55, 15, seed=805, quoins_left=True, quoins_right=True, with_plinth=False, top_shadow=False
    )
    for yy in range(0, 16):
        cv_bfz.px(54, yy, gy[9])
        cv_bfz.px(55, yy, gy[5])
    # Carved recessed stone blind-arcade gallery (`x=14..49, y=2..12`)
    cv_bfz.hline(12, 51, 1, gy[23])
    for bx0 in (15, 23, 31, 39, 45):
        if bx0 + 4 <= 49:
            cv_bfz.rect(bx0, 3, bx0 + 4, 11, gy[6])
            cv_bfz.vline(bx0, 3, 11, gy[12])
            cv_bfz.rect(bx0 + 1, 4, bx0 + 3, 10, bl[2] if bx0 != 31 else gd[0])
            if bx0 == 31:
                cv_bfz.px(32, 6, gd[1])
    cv_bfz.hline(8, 55, 13, gy[24])
    cv_bfz.hline(8, 55, 14, pl[8])
    cv_bfz.hline(8, 55, 15, gy[9])
    out.append((
        {"id": "cg_tower_belfry_frieze_4w", "name": "버들 시계탑 석조 난간 프리즈 탑신", "role": "tower_shaft", "w": 4, "h": 1},
        cv_bfz.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 3. cg_tower_clock_base_4w (4x3 = 64x48, tower_base, grounded=True)
    # -----------------------------------------------------------------------
    cv_tb = Canvas(4, 3, pal)
    B1.paint_stone_wall_1f(
        cv_tb, 8, 0, 55, 43, seed=807, quoins_left=True, quoins_right=True, with_plinth=False, top_shadow=True
    )
    for yy in range(0, 42):
        cv_tb.px(54, yy, gy[9])
        cv_tb.px(55, yy, gy[5])
    # Moulded battered granite base plinth (`x=6..57, y=41..47`, `botLum <= 52 <= 95`)
    cv_tb.hline(7, 56, 41, gy[22])
    cv_tb.hline(6, 57, 42, gy[17])
    cv_tb.hline(6, 57, 43, gy[12])
    cv_tb.hline(6, 57, 44, gy[8])
    cv_tb.hline(6, 57, 45, gy[5])
    cv_tb.hline(6, 57, 46, gy[3])
    cv_tb.hline(6, 57, 47, gy[1])

    # Royal Beodeul Blue-Gold Civic Escutcheon (`cx=31, cy=10`) + Iron-Grille Treasury Window (`x=23..40, y=20..37`)
    for dy in range(-5, 6):
        half = 5 if dy < 1 else max(0, 5 - dy)
        for dx in range(-half, half + 1):
            xx, yy = 31 + dx, 10 + dy
            if abs(dx) == half or dy == -5:
                c = gd[1] if dx <= 0 else tc[20]
            elif (dx == 0 and -3 <= dy <= 3) or (dy == -1 and abs(dx) <= 2):
                c = gd[1] if dx <= 0 else gd[0]
            else:
                c = bl[6] if dx < 0 else bl[2]
            cv_tb.px(xx, yy, c)

    cv_tb.rect(22, 19, 41, 38, gy[15])
    cv_tb.hline(21, 42, 19, gy[23])
    cv_tb.vline(22, 19, 38, gy[21])
    cv_tb.rect(24, 21, 39, 36, gy[1])
    for gx_b in range(26, 39, 3):
        cv_tb.vline(gx_b, 21, 36, gy[14] if gx_b < 32 else gy[9])
    for gy_b in (25, 30, 34):
        cv_tb.hline(24, 39, gy_b, gy[12])
    cv_tb.hline(21, 42, 37, gy[22])
    cv_tb.hline(22, 41, 38, gy[8])

    out.append((
        {
            "id": "cg_tower_clock_base_4w",
            "name": "버들 시계탑 문장·철창 화강암 기단부",
            "role": "tower_base",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_tb.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 4. cg_portal_city_hall_arch (4x3 = 64x48, grand_portal, grounded=True)
    #    Civic Hall Double-Arch Portal + Gilded Fanlight + Brass Scales Plaque!
    # -----------------------------------------------------------------------
    cv_chp = Canvas(4, 3, pal)
    B1.paint_stone_wall_1f(
        cv_chp, 0, 0, 63, 47, seed=811, quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=False
    )
    # Carved stone civic balcony parapet along top (`y=0..5`)
    cv_chp.hline(0, 63, 0, gy[25])
    cv_chp.hline(0, 63, 1, pl[10])
    for x in range(0, 64):
        tooth = (x % 4) in (1, 2)
        cv_chp.px(x, 2, gy[23] if tooth else gy[8])
        cv_chp.px(x, 3, pl[6] if tooth else gy[5])
    cv_chp.hline(0, 63, 4, gy[18])
    cv_chp.hline(0, 63, 5, gy[9])

    # Sculpted radial limestone voussoir arch (`cx=31.5, cy_arch=23.0`)
    cx = 31.5
    cy_a = 23.0
    for y in range(6, 48):
        for x in range(9, 55):
            dx = x - cx
            dy = min(0.0, y - cy_a)
            dist = math.hypot(dx, dy * 1.15)
            in_open = (14 <= x <= 49) and (y >= 9) and (y >= cy_a or dist <= 17.8)
            in_ring = (not in_open) and (
                (y < cy_a and 17.8 < dist <= 22.8) or (y >= cy_a and (10 <= x <= 13 or 50 <= x <= 53))
            )
            if in_ring:
                if abs(dx) <= 2.4 and y <= 10:
                    col = gd[1] if (abs(dx) <= 1.2 and y in (7, 8)) else gy[24]
                elif y < cy_a:
                    ang = int((math.atan2(abs(dy) + 0.5, dx) + math.pi) * 5.0)
                    col = (gy[23] if dx < 2 else gy[19]) if (ang % 2 == 0) else (pl[10] if dx < 2 else gy[15])
                else:
                    is_l = x <= 13
                    col = gy[22] if (is_l and y % 5 != 4) else (gy[16] if y % 5 != 4 else gy[10])
                cv_chp.px(x, y, col)
            elif in_open:
                if y >= 42:
                    # 3-step dressed granite civic entrance stairs (`y=42..47`, `botLum <= 55`)
                    if y == 42:
                        col = gy[23]
                    elif y == 43:
                        col = gy[12]
                    elif y == 44:
                        col = gy[20]
                    elif y == 45:
                        col = gy[8]
                    elif y == 46:
                        col = gy[4]
                    else:
                        col = gy[1]
                    cv_chp.px(x, y, col)
                elif y < 21:
                    # Stained-glass civic fanlight (`royal blue + gold sun rays`)
                    if dist > 15.8:
                        col = gy[5]
                    else:
                        ang_d = math.degrees(math.atan2(21 - y, dx))
                        is_ray = any(abs(ang_d - a) < 6.0 for a in (30, 60, 90, 120, 150))
                        col = gd[1] if dist < 3.5 else (gd[0] if is_ray else (tl[1] if dist < 9.5 else bl[5]))
                    cv_chp.px(x, y, col)
                elif y in (21, 22):
                    cv_chp.px(x, y, gy[22] if y == 21 else tc[5])
                else:
                    # Coffered walnut/oak civic double doors (`x=14..49, y=23..41`)
                    if x in (14, 49) or y == 23:
                        col = tc[4]
                    elif x in (31, 32):
                        col = tc[14] if x == 31 else tc[3]
                    else:
                        lx = (x - 15) if x < 31 else (x - 33)
                        in_cof = (2 <= lx <= 13) and ((25 <= y <= 31) or (34 <= y <= 39))
                        if in_cof and (lx == 2 or y in (25, 34)):
                            col = tc[6]
                        elif in_cof and (lx == 13 or y in (31, 39)):
                            col = tc[16] if x < 32 else tc[13]
                        elif lx in (7, 8) and y in (32, 33):
                            col = gd[1] if y == 32 else gd[0]
                        else:
                            col = tc[12] if x < 32 else tc[10]
                    cv_chp.px(x, y, col)

    # Left pier warm civic lantern (`x=3..7, y=18..27`) + Right pier pictogram plaque (`x=54..61, y=18..28`)
    cv_chp.hline(3, 8, 18, gy[2])
    cv_chp.rect(3, 20, 7, 26, gy[3])
    cv_chp.rect(4, 21, 6, 25, gd[0])
    cv_chp.px(5, 23, gy[25])
    cv_chp.rect(54, 18, 61, 28, tc[6])
    cv_chp.hline(54, 61, 18, tc[14])
    cv_chp.rect(55, 19, 60, 27, bl[4])
    cv_chp.hline(56, 59, 21, gd[1])
    cv_chp.vline(57, 21, 25, gd[0])
    cv_chp.hline(56, 59, 25, gd[1])
    cv_chp.hline(0, 63, 46, gy[4])
    cv_chp.hline(0, 63, 47, gy[1])

    out.append((
        {
            "id": "cg_portal_city_hall_arch",
            "name": "버들 시청사 스테인드글라스 대아치문",
            "role": "grand_portal",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_chp.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 5. cg_win_civic_council_2w (2x2 = 32x32, window)
    # -----------------------------------------------------------------------
    cv_cw = Canvas(2, 2, pal)
    for y in range(3, 24):
        hw = 4.0 + ((y - 3) / 5.0) * 6.0 if y < 8 else 10.0
        xl, xr = int(round(15.5 - hw)), int(round(15.5 + hw))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                cv_cw.px(x, y, gy[24] if x == xl else pl[11])
            elif x in (xr - 1, xr):
                cv_cw.px(x, y, gy[16] if x == xr - 1 else gy[9])
            elif x in (15, 16) and y >= 7:
                cv_cw.px(x, y, tc[13] if x == 15 else tc[7])
            elif y in (12, 18):
                cv_cw.px(x, y, tc[9])
            elif y < 8 and abs(x - 15.5) <= 2.2:
                cv_cw.px(x, y, gd[1])
            else:
                warm = y >= 19
                cv_cw.px(x, y, (gd[1] if (x + y) % 3 == 0 else gd[0]) if warm else (bl[7] if (x in (9, 18) and y == 9) else bl[5]))
    # Flower & laurel window box (`y=23..28`)
    cv_cw.hline(5, 26, 23, gy[23])
    for fx in range(6, 26):
        cv_cw.px(fx, 22 + (fx % 2), gr[4] if fx % 3 != 0 else gr[2])
    for bx, bc in ((8, gd[1]), (12, rd[2]), (16, gd[0]), (20, bl[7]), (23, rd[14])):
        cv_cw.px(bx, 22, bc)
    cv_cw.rect(6, 24, 25, 26, tc[12])
    cv_cw.hline(6, 25, 24, tc[16])
    cv_cw.hline(7, 24, 27, gy[9])
    out.append((
        {"id": "cg_win_civic_council_2w", "name": "버들 시청사 참사회 아치 쌍창", "role": "window", "w": 2, "h": 2},
        cv_cw.to_image(),
    ))

    return out


# ===========================================================================
# 2. Alchemist & Apothecary Lodge Parts (`P9`, `P10`+`C5` Veranda, `C6` Overbite Stair)
# ===========================================================================


def build_alchemist_lodge_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    bl = pal.ramps["blue"]
    gd = pal.ramps["gold"]
    gr = pal.ramps["green"]
    tl = pal.ramps["teal"]

    # -----------------------------------------------------------------------
    # 6. cg_chimney_alchemist_flue (2x2 = 32x32, chimney_topdown — P9 Gate!)
    #    Dressed Limestone & Copper-Banded Alembic Furnace Chimneys (`□` maxL>=220, `■` minL=38.9)
    # -----------------------------------------------------------------------
    cv_af = Canvas(2, 2, pal)
    for x0, y_top, y_bot, is_copper in ((4, 1, 28, False), (18, 3, 29, True)):
        cap_l, cap_r = x0 - 1, x0 + 9
        cv_af.hline(cap_l + 1, cap_r - 1, y_top, gy[18] if not is_copper else tc[18])
        for fy in (y_top + 1, y_top + 2):
            cv_af.px(cap_l, fy, gy[18] if not is_copper else tc[16])
            cv_af.px(cap_l + 1, fy, gy[24] if not is_copper else gd[1])
            # Deep soot flue well `■` (`gy[0]` L=38.9 <= 50!)
            cv_af.hline(cap_l + 2, cap_r - 2, fy, gy[0])
            cv_af.px(cap_r - 1, fy, gy[12] if not is_copper else tc[11])
            cv_af.px(cap_r, fy, gy[6])
        # Sunlit front 3/4 rim `□` (`gy[24]` L=225 >= 95!)
        cv_af.hline(cap_l, cap_r, y_top + 3, gy[24] if not is_copper else gd[1])
        cv_af.px(cap_r, y_top + 3, gy[10])
        cv_af.hline(cap_l, cap_r, y_top + 4, gy[15] if not is_copper else tc[14])
        cv_af.hline(x0, x0 + 8, y_top + 5, gy[5])

        for sy in range(y_top + 6, y_bot):
            ry_c = (sy - y_top) % 4
            for sx in range(x0, x0 + 9):
                if sy in (y_top + 10, y_top + 16):
                    # Copper / wrought-iron alchemical tension band
                    col = gd[0] if sx < x0 + 3 else (tc[16] if sx < x0 + 6 else tc[8])
                elif sx == x0:
                    col = gy[19]
                elif sx >= x0 + 6:
                    col = gy[9] if sx == x0 + 6 else (gy[7] if sx == x0 + 7 else gy[5])
                elif ry_c == 3:
                    col = gy[10]
                else:
                    col = gy[18] if (sx + sy) % 3 != 0 else pl[6]
                cv_af.px(sx, sy, col)
        cv_af.hline(x0, x0 + 8, y_bot, gy[13])
        if y_bot + 1 <= 31:
            cv_af.hline(x0, x0 + 8, y_bot + 1, rd[8])
    out.append((
        {"id": "cg_chimney_alchemist_flue", "name": "버들 연금술 화로 동테 석조 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_af.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 7. cg_gable_alchemist_4w (4x2 = 64x32, gable_front)
    #    0px-left-inset (`x=0..61`) Half-Timber Pediment + Emerald/Gold Alembic Oculus!
    # -----------------------------------------------------------------------
    cv_ga = Canvas(4, 2, pal)
    B1.paint_plaster_panel(cv_ga, 0, 5, 61, 27, seed=821, top_cast_shadow=False, left_cast_shadow=False)
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        barge_y = 2 + int(round(dx * 0.72))
        is_left = x < 32
        for y in range(32):
            if y < barge_y:
                cv_ga.px(x, y, B1._gable_diag_terracotta_px(cv_ga, x, y))
            elif y == barge_y:
                cv_ga.px(x, y, rd[6] if is_left else rd[3])
            elif y == barge_y + 1:
                cv_ga.px(x, y, tc[21] if is_left else tc[13])
            elif y == barge_y + 2:
                cv_ga.px(x, y, tc[13] if is_left else tc[9])
            elif y == barge_y + 3:
                cv_ga.px(x, y, tc[6] if is_left else tc[5])
            elif y == barge_y + 4 and 0 <= x <= 61 and y <= 26:
                cv_ga.px(x, y, pl[4] if is_left else pl[3])
            elif x > 61:
                cv_ga.px(x, y, None)

    B1.paint_oak_brace_diag(cv_ga, 12, 26, 22, 16, plaster_shadow=True)
    B1.paint_oak_brace_diag(cv_ga, 49, 26, 39, 16, plaster_shadow=True)
    B1.paint_oak_post_v(cv_ga, 30, 6, 26, width=4)
    B1.paint_oak_post_v(cv_ga, 0, 24, 31, width=3)  # flush left corner post (0px gap against veranda!)
    B1.paint_oak_post_v(cv_ga, 59, 24, 29, width=3)
    for x in range(28, 36):
        dx = int(round(abs(x - 31.5)))
        by_r = 2 + int(round(dx * 0.72))
        is_l = x < 32
        cv_ga.px(x, by_r, rd[6] if is_l else rd[3])
        cv_ga.px(x, by_r + 1, tc[21] if is_l else tc[13])
        cv_ga.px(x, by_r + 2, tc[13] if is_l else tc[9])
        cv_ga.px(x, by_r + 3, tc[6] if is_l else tc[5])

    # Circular Emerald-Teal & Gold Stained-Glass Alembic Oculus (`cx=31.5, cy=18.0, r=5.8`)
    for y in range(12, 25):
        for x in range(25, 39):
            d = math.hypot(x - 31.5, y - 18.0)
            if 4.6 <= d <= 5.9:
                cv_ga.px(x, y, tc[14] if (x + y < 50) else tc[7])
            elif d < 4.6:
                # Golden potion flask silhouette inside glowing teal/emerald glass
                if (30 <= x <= 33 and 19 <= y <= 21) or (31 <= x <= 32 and 16 <= y <= 18):
                    cv_ga.px(x, y, gd[1] if x == 31 else gd[0])
                elif (x + y) % 3 == 0:
                    cv_ga.px(x, y, gr[5] if y < 18 else gr[3])
                else:
                    cv_ga.px(x, y, tl[1] if x < 33 else bl[3])

    B1.paint_oak_beam_h(cv_ga, 0, 62, 27, thickness=3, peg_step=8, peg_offset=4)
    for x in range(0, 62):
        cv_ga.px(x, 30, gy[15] if (x % 4 in (1, 2)) else gy[8])
        cv_ga.px(x, 31, tc[8] if (x % 8 in (1, 2)) else tc[6])

    out.append((
        {"id": "cg_gable_alchemist_4w", "name": "버들 연금술 에메랄드 원형창 박공 정면", "role": "gable_front", "w": 4, "h": 2},
        cv_ga.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 8. cg_wall_alchemist_wing_1f (4x2 = 64x32, arcade_bay, grounded=True)
    #    0px-left-inset Limestone Wing Base + Glowing Potion Flask Bay Window + Medicinal Planter!
    # -----------------------------------------------------------------------
    cv_aw = Canvas(4, 2, pal)
    B1.paint_stone_wall_1f(
        cv_aw, 0, 0, 61, 31, seed=825, quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=True
    )
    # Projecting 3/4 Leaded Apothecary Display Bay Window (`x=10..51, y=3..24`)
    cv_aw.hline(9, 52, 3, tc[21])
    cv_aw.hline(8, 53, 4, tc[14])
    cv_aw.hline(8, 53, 5, tc[7])
    cv_aw.rect(10, 6, 51, 22, tc[8])
    for pane_x0, pw_p in ((12, 10), (24, 13), (39, 10)):
        cv_aw.rect(pane_x0, 7, pane_x0 + pw_p, 20, bl[1])
        cv_aw.hline(pane_x0, pane_x0 + pw_p, 14, tc[11])  # wooden potion shelf inside window!
        cv_aw.px(pane_x0 + 1, 8, bl[7])
        cv_aw.px(pane_x0 + 2, 8, tl[1])
        # Colorful glowing glass potion flasks on display!
        flask_cols = (gr[5], rd[14], gd[1], tl[1], bl[7], gd[0])
        for fi, fx in enumerate(range(pane_x0 + 2, pane_x0 + pw_p - 1, 3)):
            fc = flask_cols[(fi + pane_x0) % len(flask_cols)]
            cv_aw.rect(fx, 11, fx + 1, 13, fc)
            cv_aw.px(fx, 10, gy[24])
            cv_aw.rect(fx, 17, fx + 1, 19, flask_cols[(fi + 2) % len(flask_cols)])
            cv_aw.px(fx, 16, gd[1])

    # Medicinal lavender & crimson herb planter box (`x=11..50, y=21..26`)
    for fx in range(12, 50):
        cv_aw.px(fx, 21 + (fx % 2), gr[4] if fx % 2 == 0 else gr[2])
        if fx % 4 == 0:
            cv_aw.px(fx, 20, bl[7] if fx % 8 == 0 else rd[2])
        elif fx % 4 == 2:
            cv_aw.px(fx, 21, gd[1])
    cv_aw.rect(10, 23, 51, 25, tc[12])
    cv_aw.hline(10, 51, 23, tc[16])
    cv_aw.hline(11, 50, 26, gy[7])

    out.append((
        {
            "id": "cg_wall_alchemist_wing_1f",
            "name": "버들 약재상 포션 진열창·약초화단 1층 익랑",
            "role": "arcade_bay",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_aw.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 9. cg_portal_apothecary_shopfront (4x2 = 64x32, portal)
    #    Veranda Rear Apothecary Shopfront + Warm Threshold (`L > 95`, C6-safe!)
    # -----------------------------------------------------------------------
    cv_ap = Canvas(4, 2, pal)
    B1.paint_stone_wall_1f(cv_ap, 0, 0, 63, 31, seed=829, with_plinth=False, top_shadow=True)
    # Central Double Oak Apothecary Doors (`x=18..45, y=4..29`) -> centered on tiles dx=1..2 (`x=16..47`)
    B1.paint_oak_beam_h(cv_ap, 16, 47, 3, thickness=3)
    cv_ap.rect(18, 6, 45, 29, tc[6])
    for y in range(7, 29):
        for x in range(19, 45):
            if x in (31, 32):
                col = tc[14] if x == 31 else tc[4]
            elif 8 <= y <= 16 and (21 <= x <= 29 or 34 <= x <= 42):
                # Upper glazed apothecary door panes glowing warm amber & emerald
                col = tc[11] if (x in (25, 38) or y == 12) else (tl[1] if y < 12 else gd[1])
            else:
                col = tc[13] if ((x - 19) % 4 == 1 and x < 32) else (tc[11] if x < 32 else tc[9])
            cv_ap.px(x, y, col)
    cv_ap.px(29, 21, gd[1])
    cv_ap.px(34, 21, gd[1])

    # Left Herb-Jar Display Window (`x=7..16, y=7..22`, shifted inboard so column at `x=1..5` never occludes it!)
    cv_ap.rect(7, 7, 16, 22, tc[7])
    cv_ap.hline(7, 16, 7, tc[14])
    cv_ap.rect(8, 8, 15, 20, bl[1])
    cv_ap.hline(8, 15, 14, tc[12])
    for jx, jc in ((9, gr[5]), (12, gd[1]), (14, rd[14])):
        cv_ap.rect(jx, 10, min(15, jx + 1), 13, jc)
        cv_ap.rect(jx, 16, min(15, jx + 1), 19, tl[1] if jx == 12 else gd[0])
    cv_ap.hline(6, 17, 22, gy[20])

    # Right Brass Mortar & Pestle Emblem Sign Plaque (`x=48..56, y=6..15`, cleanly left of column at `x=58..62`!)
    cv_ap.rect(48, 6, 56, 15, tc[6])
    cv_ap.hline(48, 56, 6, tc[15])
    cv_ap.rect(49, 7, 55, 14, gr[1])
    # Golden mortar cup & pestle icon (zero text)
    cv_ap.hline(50, 54, 10, gd[1])
    cv_ap.rect(51, 11, 53, 12, gd[0])
    cv_ap.hline(50, 54, 13, gd[1])
    cv_ap.px(53, 8, gd[1])
    cv_ap.px(52, 9, gd[1])

    # Warm Sunlit Limestone & Oak Sill Threshold across `y=29..31` (`L ~ 145`, ZERO black C6 shadow trench!)
    cv_ap.hline(0, 63, 29, gy[18])
    cv_ap.hline(16, 47, 29, gy[23])
    cv_ap.hline(0, 63, 30, pl[6])
    cv_ap.hline(16, 47, 30, pl[11])
    cv_ap.hline(0, 63, 31, tc[14])

    out.append((
        {"id": "cg_portal_apothecary_shopfront", "name": "버들 약재상 포션창·약연현판 출입구", "role": "portal", "w": 4, "h": 2},
        cv_ap.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 10..13. Walkable Herb Veranda Porch Deck (`cg_porch_herb_l`, `mA`, `mB`, `r`, 1x2, grounded=True)
    # -----------------------------------------------------------------------
    def _make_herb_porch(mode: str, variant: int) -> Image.Image:
        cv = Canvas(1, 2, pal)
        for y in range(32):
            for x in range(16):
                if mode == "left" and x <= 1 and y <= 25:
                    cv.px(x, y, tc[7] if x == 0 else tc[15])
                    continue
                if mode == "right" and x >= 14 and y <= 25:
                    cv.px(x, y, tc[6] if x == 15 else tc[12])
                    continue
                if y <= 22:
                    # 3 warm honey-oak floorboards per 16px (`x=0, 5, 10` subtle 1-step grooves, NEVER dark < 24!)
                    groove = x in (0, 5, 10)
                    h_g = B1._hash2(x, y // 4, 71 + variant * 17) % 6
                    if y <= 5:
                        # Soft warm veranda roof shade (`tc[10..13]` -> L = 68..95, C6-safe!)
                        col = tc[9] if groove else (tc[12] if y <= 2 else tc[14])
                    else:
                        if groove:
                            col = tc[11] if y % 5 != 0 else tc[10]
                        elif (variant == 0 and y == 11 and x < 5) or (variant == 1 and y == 15 and x >= 10):
                            col = tc[11]
                        else:
                            col = tc[21] if h_g in (0, 1) else (tc[20] if h_g in (2, 3) else tc[18])
                    cv.px(x, y, col)
                elif y == 23:
                    # 100% opaque sunlit bullnose nosing (`gy_bot + 1` anchor for porch_column!)
                    cv.px(x, y, tc[23] if x % 5 != 0 else tc[19])
                elif y == 24:
                    cv.px(x, y, tc[18])
                elif y == 25:
                    cv.px(x, y, tc[11])
                else:
                    # Grounded dark-granite pier & recessed shadow (`y=26..31`, `botLum <= 52`)
                    in_pier = (mode == "left" and 1 <= x <= 9) or (mode == "right" and 6 <= x <= 14)
                    if in_pier:
                        if y == 26:
                            cv.px(x, y, gy[15])
                        elif y == 27:
                            cv.px(x, y, gy[18] if x % 4 != 0 else gy[10])
                        elif y == 28:
                            cv.px(x, y, gy[12])
                        elif y == 29:
                            cv.px(x, y, gy[8])
                        elif y == 30:
                            cv.px(x, y, gy[4])
                        else:
                            cv.px(x, y, gy[1])
                    else:
                        cv.px(x, y, gy[5] if y == 26 else (gy[3] if y <= 29 else gy[1]))
        if variant == 1 and mode == "mid":
            # Subtle woven herb basket tucked near rear-right (`x=9..14, y=2..8`) keeping `x=0, 15` 100% opaque!
            cv.rect(10, 4, 14, 8, tc[14])
            cv.hline(10, 14, 4, tc[21])
            cv.px(11, 3, gr[4])
            cv.px(12, 2, gd[1])
            cv.px(13, 3, gr[5])
        return cv.to_image()

    out.append(({"id": "cg_porch_herb_l", "name": "버들 약초 베란다 마루 좌측", "role": "porch_left", "w": 1, "h": 2, "grounded": True}, _make_herb_porch("left", 0)))
    out.append(({"id": "cg_porch_herb_mA", "name": "버들 약초 베란다 마루 중앙 A", "role": "porch_mid", "w": 1, "h": 2, "grounded": True}, _make_herb_porch("mid", 0)))
    out.append(({"id": "cg_porch_herb_mB", "name": "버들 약초 베란다 마루 중앙 B", "role": "porch_mid", "w": 1, "h": 2, "grounded": True}, _make_herb_porch("mid", 1)))
    out.append(({"id": "cg_porch_herb_r", "name": "버들 약초 베란다 마루 우측", "role": "porch_right", "w": 1, "h": 2, "grounded": True}, _make_herb_porch("right", 0)))

    # -----------------------------------------------------------------------
    # 14..17. Unbroken Veranda Columns (`cg_veranda_herb_col_l/m/r`, 1x4, porch_column, P10+C5)
    #         & Hanging Herb Beam (`cg_veranda_herb_beam`, 1x1, prop_addon)
    #         Continuous 55px opaque shaft `y=0..54` connecting `gy=63` roof eave -> `gy=119` bullnose!
    # -----------------------------------------------------------------------
    def _paint_herb_bressummer(cv: Canvas, xa: int, xb: int, with_herbs: bool = True) -> None:
        B1.paint_oak_beam_h(cv, xa, xb, 0, thickness=4, peg_step=6, peg_offset=3)
        if with_herbs:
            # Fragrant hanging bundles of dried lavender, emerald sage, & golden chamomile (`y=4..10`)
            for bx, c1, c2 in ((3, gr[3], bl[7]), (8, gr[4], gd[1]), (13, gr[2], rd[14])):
                if xa + 1 <= bx <= xb - 1:
                    cv.px(bx, 4, tc[16])
                    cv.vline(bx, 5, 8, c1)
                    cv.px(bx - 1, 6, c1)
                    cv.px(bx + 1, 6, gr[1])
                    cv.px(bx, 8, c2)
                    cv.px(bx - 1, 7, c2)

    def _make_veranda_col(kind: str) -> Image.Image:
        cv = Canvas(1, 4, pal)
        xa = 1 if kind == "l" else 0
        xb = 14 if kind == "r" else 15
        x_shaft = 2 if kind == "l" else (9 if kind == "r" else (1 if kind == "ml" else 10))
        _paint_herb_bressummer(cv, xa, xb, with_herbs=False)
        # Unbroken 5px cylindrical oak column from `y=0` to `y=54` (`55px` >= `50px`, `y=55..63` transparent!)
        B1.paint_oak_post_v(cv, x_shaft, 0, 51, width=5)
        cv.hline(x_shaft, x_shaft + 4, 0, tc[13])
        # Diagonal knee-braces (`y=4..9`)
        if kind in ("l", "ml"):
            B1.paint_knee_brace(cv, x_shaft + 5, 9, +1, span=4)
        if kind in ("r", "mr"):
            B1.paint_knee_brace(cv, x_shaft - 1, 9, -1, span=4)
        # Sculpted light-grey stone plinth collar `┴` (`y=51..54`, directly kissing `y_local=23` bullnose at `y=55`!)
        for dx in range(-1, 6):
            xx = x_shaft + dx
            if 0 <= xx < 16:
                cv.px(xx, 51, gy[22] if dx <= 2 else gy[15])
                cv.px(xx, 52, gy[19] if dx <= 2 else gy[12])
                cv.px(xx, 53, gy[15] if dx <= 2 else gy[9])
                cv.px(xx, 54, gy[10] if dx <= 2 else gy[6])
        return cv.to_image()

    out.append(({"id": "cg_veranda_herb_col_l", "name": "버들 약초 베란다 통기둥 좌측", "role": "porch_column", "w": 1, "h": 4, "minShaftPx": 50}, _make_veranda_col("l")))
    out.append(({"id": "cg_veranda_herb_col_ml", "name": "버들 약초 베란다 통기둥 중앙좌", "role": "porch_column", "w": 1, "h": 4, "minShaftPx": 50}, _make_veranda_col("ml")))
    out.append(({"id": "cg_veranda_herb_col_mr", "name": "버들 약초 베란다 통기둥 중앙우", "role": "porch_column", "w": 1, "h": 4, "minShaftPx": 50}, _make_veranda_col("mr")))
    out.append(({"id": "cg_veranda_herb_col_r", "name": "버들 약초 베란다 통기둥 우측", "role": "porch_column", "w": 1, "h": 4, "minShaftPx": 50}, _make_veranda_col("r")))

    cv_hb = Canvas(1, 1, pal)
    _paint_herb_bressummer(cv_hb, 0, 15, with_herbs=True)
    out.append(({"id": "cg_veranda_herb_beam", "name": "버들 약초다발 처마 대들보", "role": "prop_addon", "w": 1, "h": 1}, cv_hb.to_image()))

    # -----------------------------------------------------------------------
    # 18. cg_porch_overbite_stair (4x2 = 64x32, terrace_stair, grounded=True — C6 Overbite!)
    #     `y=0..8` transparent over sunlit deck bullnose; `y=9..31` 4-step stone/oak stair!
    # -----------------------------------------------------------------------
    cv_st = Canvas(4, 2, pal)
    for y in range(9, 32):
        for x in range(64):
            # Carved limestone stair cheek blocks (`x=0..4` left, `x=59..63` right)
            if x <= 4 or x >= 59:
                is_l = x <= 4
                if y == 31:
                    col = gy[1]
                elif y == 30:
                    col = gy[5]
                elif y in (9, 10):
                    col = gy[23] if is_l else gy[19]
                elif x in (0, 63):
                    col = gy[14] if is_l else gy[8]
                else:
                    col = pl[10] if is_l else gy[16]
                cv_st.px(x, y, col)
                continue
            if y == 9:
                # Warm riser tuck under bullnose (`L ~ 98`, NEVER black shadow slot!)
                cv_st.px(x, y, tc[12] if x % 6 != 0 else tc[10])
                continue
            # 4 broad steps (`y=10..14`, `15..20`, `21..25`, `26..31`)
            if y < 15:
                si, sy = 0, y - 10
            elif y < 21:
                si, sy = 1, y - 15
            elif y < 26:
                si, sy = 2, y - 21
            else:
                si, sy = 3, y - 26

            if si < 3:
                if sy == 0:
                    col = gy[24] if x < 44 else gy[21]
                elif sy in (1, 2):
                    col = pl[11] if (x + si) % 7 != 0 else gy[19]
                else:
                    col = gy[13] if sy == 3 else gy[11]
            else:
                if sy == 0:
                    col = gy[23]
                elif sy in (1, 2):
                    col = pl[10]
                elif sy == 3:
                    col = gy[11]
                elif sy == 4:
                    col = gy[5]
                else:
                    col = gy[1]
            cv_st.px(x, y, col)
    out.append((
        {
            "id": "cg_porch_overbite_stair",
            "name": "버들 베란다 오버바이트 4단 석계단",
            "role": "terrace_stair",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_st.to_image(),
    ))

    return out


# ===========================================================================
# 3. Blacksmith Foundry Courtyard Parts (`P9` Giant Blast Furnace, Gate, Armory Bay)
# ===========================================================================


def build_foundry_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    tc = pal.ramps["terracotta"]
    rd = pal.ramps["red"]
    gy = pal.ramps["grey"]
    pl = pal.ramps["plaster"]
    gd = pal.ramps["gold"]
    bl = pal.ramps["blue"]

    # -----------------------------------------------------------------------
    # 19. cg_chimney_blast_furnace (2x2 = 32x32, chimney_topdown — P9 Gate!)
    #     Monumental Battered Stone & Firebrick Smelting Furnace Stack (`□` maxL>=214, `■` minL=38.9)
    # -----------------------------------------------------------------------
    cv_bf = Canvas(2, 2, pal)
    # Heavy 3/4 stone & iron crown rim `□` (`x=3..28, y=1..6`) + deep soot flue well `■` (`x=7..24, y=2..4`)
    cv_bf.hline(4, 27, 1, gy[18])
    cv_bf.hline(5, 22, 1, gy[21])
    for fy in (2, 3, 4):
        cv_bf.px(3, fy, gy[18])
        cv_bf.px(4, fy, gy[23])
        cv_bf.px(5, fy, gy[20])
        cv_bf.px(6, fy, gy[13])
        # Deep soot-blackened furnace throat `■` (`gy[0]` L=38.9 <= 50!) + subtle forge ember glint at fy==4
        cv_bf.hline(7, 24, fy, gy[0])
        if fy == 4:
            cv_bf.hline(13, 18, fy, rd[14])
            cv_bf.hline(15, 16, fy, gd[0])
        cv_bf.px(25, fy, gy[12])
        cv_bf.px(26, fy, gy[15])
        cv_bf.px(27, fy, gy[10])
        cv_bf.px(28, fy, gy[5])
    # Bright sunlit front 3/4 rim top face (`y=5`, `gy[24]` L=225 >= 95!)
    cv_bf.hline(3, 28, 5, gy[21])
    cv_bf.hline(4, 24, 5, gy[24])
    cv_bf.px(28, 5, gy[9])
    cv_bf.hline(3, 28, 6, gy[14])
    cv_bf.hline(5, 26, 7, gy[4])

    # Battered heavy stone & firebrick furnace shaft (`y=8..30`, widening from `x=5..26` to `x=3..28`)
    for y in range(8, 30):
        flare = (y - 8) // 9
        xl, xr = 5 - flare, 26 + flare
        is_strap = y in (12, 20, 26)
        c_row = (y - 8) // 4
        is_mortar = ((y - 8) % 4) == 3
        for x in range(xl, xr + 1):
            if is_strap:
                rivet = (x - xl) % 5 == 2
                col = gd[0] if rivet else (gy[8] if x < 20 else gy[3])
            elif x == xl:
                col = gy[19]
            elif x >= xr - 3:
                col = gy[9] if x == xr - 3 else (gy[6] if x == xr - 2 else gy[4])
            elif is_mortar:
                col = gy[9]
            else:
                v_j = ((x + c_row * 4) % 7) == 0
                fire_tint = (c_row % 2 == 1) and ((x + c_row) % 5 in (1, 2))
                col = gy[10] if v_j else (rd[12] if fire_tint else (gy[17] if x < 18 else pl[4]))
            cv_bf.px(x, y, col)
    cv_bf.hline(2, 29, 30, gy[12])
    cv_bf.hline(3, 28, 31, rd[8])

    out.append((
        {"id": "cg_chimney_blast_furnace", "name": "버들 대장길드 거대 철테 용광로 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_bf.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 20. cg_portal_foundry_furnace_gate (4x3 = 64x48, grand_portal, grounded=True)
    # -----------------------------------------------------------------------
    cv_fg = Canvas(4, 3, pal)
    B1.paint_stone_wall_1f(
        cv_fg, 0, 0, 63, 47, seed=833, quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=True
    )
    B1.paint_oak_beam_h(cv_fg, 0, 63, 0, thickness=4, peg_step=8, peg_offset=4)
    # Heavy bossed granite foundry arch (`cx=31.5, cy_a=22.0`)
    cx = 31.5
    cy_a = 22.0
    for y in range(6, 48):
        for x in range(10, 54):
            dx = x - cx
            dy = min(0.0, y - cy_a)
            dist = math.hypot(dx, dy * 1.15)
            in_door = (15 <= x <= 48) and (y >= 10) and (y >= cy_a or dist <= 16.8)
            in_arch = (not in_door) and (
                (y < cy_a and 16.8 < dist <= 21.8) or (y >= cy_a and (11 <= x <= 14 or 49 <= x <= 52))
            )
            if in_arch:
                ang = int((math.atan2(abs(dy) + 0.5, dx) + math.pi) * 4.5)
                cv_fg.px(x, y, (gy[20] if dx < 0 else gy[15]) if ang % 2 == 0 else gy[9])
            elif in_door:
                if y >= 43:
                    cv_fg.px(x, y, gy[18] if y == 43 else (gy[10] if y == 44 else (gy[14] if y == 45 else (gy[5] if y == 46 else gy[1]))))
                elif y < 20:
                    # Wrought-iron grill transom over glowing orange-gold foundry interior!
                    bar = (x % 4 == 0) or (y == 15)
                    cv_fg.px(x, y, gy[3] if bar else (gd[1] if abs(dx) < 6 else (gd[0] if abs(dx) < 11 else rd[14])))
                else:
                    # Iron-plated oak double foundry doors (`x=15..48, y=20..42`)
                    if x in (15, 48) or y == 20:
                        col = gy[2]
                    elif x in (31, 32):
                        col = gy[14] if x == 31 else gy[1]
                    elif y in (25, 33, 39):
                        col = gd[0] if (x % 5 == 0) else gy[5]
                    else:
                        col = tc[12] if ((x % 4 in (1, 2)) and x < 32) else (tc[9] if x < 32 else tc[7])
                    cv_fg.px(x, y, col)

    # Flanking glowing barred furnace vents (`x=2..8` left, `x=55..61` lower-right) + Sign Plaque (`x=51..61, y=17..27`)
    for vx0, vy0 in ((2, 26), (55, 31)):
        cv_fg.rect(vx0, vy0, vx0 + 6, vy0 + 8, gy[3])
        for gx_v in range(vx0 + 1, vx0 + 6):
            for gy_v in range(vy0 + 1, vy0 + 8):
                cv_fg.px(gx_v, gy_v, gy[2] if gx_v % 2 == 0 else (gd[1] if gy_v < vy0 + 4 else rd[14]))
    # Sign plaque at `dx=3, dy=1` (`x=51..61, y=17..26`) -> Anvil pictogram
    cv_fg.rect(51, 17, 61, 26, tc[6])
    cv_fg.hline(51, 61, 17, tc[14])
    cv_fg.rect(52, 18, 60, 25, gy[3])
    cv_fg.hline(53, 59, 20, gy[23])
    cv_fg.hline(54, 58, 21, gy[17])
    cv_fg.rect(55, 22, 57, 23, gy[12])
    cv_fg.hline(54, 58, 24, gd[0])
    cv_fg.hline(0, 63, 46, gy[4])
    cv_fg.hline(0, 63, 47, gy[1])

    out.append((
        {
            "id": "cg_portal_foundry_furnace_gate",
            "name": "버들 대장길드 용광로 철갑 대아치문",
            "role": "grand_portal",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_fg.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 21. cg_arcade_armory_bay (4x2 = 64x32, arcade_bay, grounded=True)
    #     3/4 Oak-Columned Guild Armory Bay: Steel Broadsword Rack + Ingots + Crucible!
    # -----------------------------------------------------------------------
    cv_ar = Canvas(4, 2, pal)
    # Match `tc_arcade_forge_bay` architecture (`y=0..3` pegged oak beam, `y=4..17` recessed stone, `y=18..29` flagstone floor)
    for y in range(4, 18):
        for x in range(64):
            cv_ar.px(x, y, gy[0] if y == 4 else (gy[1] if (y - 4) % 4 == 3 else gy[3]))
    for y in range(18, 30):
        band = (y - 18) // 4
        base_g = gy[6] if band == 0 else (gy[9] if band == 1 else gy[12])
        for x in range(64):
            cv_ar.px(x, y, gy[4] if ((y - 18) % 4 == 0 or x % 8 == 0) else base_g)
    cv_ar.hline(0, 63, 30, gy[6])
    cv_ar.hline(0, 63, 31, gy[2])
    for x in range(64):
        peg = (x % 6) == 3
        cv_ar.px(x, 0, tc[12] if peg else tc[13])
        cv_ar.px(x, 1, tc[14] if peg else tc[11])
        cv_ar.px(x, 2, tc[8])
        cv_ar.px(x, 3, tc[5])
    B1.paint_knee_brace(cv_ar, 6, 9, +1, span=6, cast_bg=gy[1])
    B1.paint_knee_brace(cv_ar, 28, 9, -1, span=6, cast_bg=gy[1])
    B1.paint_knee_brace(cv_ar, 35, 9, +1, span=6, cast_bg=gy[1])
    B1.paint_knee_brace(cv_ar, 57, 9, -1, span=6, cast_bg=gy[1])

    # Left arch (`x=7..27`): 3/4 Timber Weapon Rack (`x=8..19, y=13..28`) + Beodeul Heraldic Shield (`x=21..26`)
    cv_ar.rect(8, 15, 19, 16, tc[15])
    cv_ar.rect(8, 25, 19, 27, tc[12])
    cv_ar.vline(8, 14, 28, tc[14])
    cv_ar.vline(19, 14, 28, tc[8])
    for sx_b in (11, 14, 17):
        cv_ar.vline(sx_b, 11, 25, gy[24])
        cv_ar.vline(sx_b + 1, 12, 25, gy[15])
        cv_ar.hline(sx_b - 1, sx_b + 1, 14, gd[1])  # golden crossguard
        cv_ar.vline(sx_b, 12, 13, tc[16])           # sword grip
    # Shield resting beside rack (`x=21..26, y=19..27`)
    for sy_s in range(19, 28):
        hw_s = 2 if sy_s < 25 else max(0, 27 - sy_s)
        for sx_s in range(23 - hw_s, 24 + hw_s):
            cv_ar.px(sx_s, sy_s, gd[1] if (sx_s == 23 - hw_s or sy_s == 19) else (bl[6] if sx_s <= 23 else bl[2]))

    # Right arch (`x=36..56`): 3/4 Stone Ingot Table (`x=37..47, y=18..28`) + Glowing Molten Crucible (`x=49..55`)
    cv_ar.rect(37, 20, 47, 23, gy[18])
    cv_ar.hline(37, 47, 20, gy[22])
    cv_ar.rect(38, 24, 46, 28, gy[9])
    # Stacked bronze & steel ingots (`3/4 trapezoidal bars`)
    for ix, iy, ic1, ic2 in ((38, 18, gd[1], tc[20]), (43, 18, gd[1], tc[20]), (40, 16, gy[24], gy[16])):
        cv_ar.hline(ix, ix + 3, iy, ic1)
        cv_ar.hline(ix, ix + 3, iy + 1, ic2)
    # Glowing molten crucible pot (`x=49..55, y=19..28`)
    cv_ar.rect(49, 21, 55, 28, gy[5])
    cv_ar.vline(49, 21, 27, gy[12])
    cv_ar.hline(49, 55, 19, gy[15])
    cv_ar.hline(50, 54, 20, gd[1])
    cv_ar.hline(51, 53, 19, gy[25])

    # Foreground 3D Oak Columns + `┴` Stone Plinth Pedestals (`y=26..31`)
    cv_ar.vline(0, 4, 25, tc[8])
    cv_ar.vline(63, 4, 25, tc[5])
    B1.paint_oak_post_v(cv_ar, 1, 4, 25, width=5)
    B1.paint_oak_post_v(cv_ar, 29, 4, 25, width=6)
    B1.paint_oak_post_v(cv_ar, 58, 4, 25, width=5)
    B1.paint_stone_column_plinth(cv_ar, 1, 5, 26, 31, flare_left=1, flare_right=1)
    B1.paint_stone_column_plinth(cv_ar, 29, 6, 26, 31, flare_left=1, flare_right=1)
    B1.paint_stone_column_plinth(cv_ar, 58, 5, 26, 31, flare_left=1, flare_right=1)

    out.append((
        {"id": "cg_arcade_armory_bay", "name": "버들 1층 3/4 무기거치대·주괴 대장간 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_ar.to_image(),
    ))

    return out


# ===========================================================================
# 4. Grand Library Rotunda Parts (`6x4 radial_34` Dome, `6w` Pediment & Colonnade, `C6` Stair)
# ===========================================================================


def build_library_rotunda_parts() -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 22. cg_rotunda_library_dome_6w (6x4 = 96x64, crown, projection="radial_34")
    #     Monumental 88px (`R_dome=43.5`, `B_dome=21.0px`, `ry/rx=0.48 >= 0.42`)
    #     Ribbed Indigo-Slate Library Rotunda Dome + 6-Window Cylindrical Reading Drum!
    # -----------------------------------------------------------------------
    im_dom = B2.new_canvas(6, 4)  # 96x64
    w, h = im_dom.size
    px = im_dom.load()
    cx = 47.5

    # 1. Cylindrical Cream-Lavender Clerestory Reading Drum (`R_lan=39.5`, `B_lan=19.0px`, `x=8..87`)
    R_lan = 39.5
    B_lan = 19.0
    for x in range(8, 88):
        nx = max(-1.0, min(1.0, (x - cx) / R_lan))
        sag = B_lan * math.sqrt(max(0.0, 1.0 - nx * nx))
        u = (x - 8) / 79.0
        y_top = int(round(27.0 + sag))
        y_bot = min(63, int(round(44.5 + sag)))
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy in (0, 1):
                c = GY[25] if u < 0.6 else GY[20]
            elif dy == 2:
                c = GY[9] if u < 0.6 else GY[5]
            elif y >= y_bot - 2:
                c = GY[24] if y == y_bot - 2 else (TC[20] if y == y_bot - 1 else TC[13])
            else:
                is_m = (dy % 5) == 4
                if is_m:
                    c = PL[5] if u < 0.6 else GY[14]
                elif u < 0.25:
                    c = GY[25] if (x + dy) % 4 == 0 else PL[12]
                elif u < 0.68:
                    c = PL[10] if (x + dy) % 3 != 0 else GY[22]
                else:
                    c = GY[18] if u < 0.86 else GY[11]
            B2.put(px, w, h, x, y, c)
        # Architectural stone roof-saddle pendentive flashing seating the circular drum onto the 6w gable ridge!
        y_saddle = min(63, int(round(50.0 + abs(x - cx) * 0.34)))
        for ys in range(y_bot + 1, y_saddle + 1):
            if ys == y_saddle:
                cs = TC[14] if u > 0.55 else TC[20]
            elif ys == y_bot + 1:
                cs = GY[9] if u < 0.55 else GY[5]
            else:
                cs = (GY[22] if ys % 4 != 3 else GY[14]) if u < 0.52 else (GY[15] if ys % 4 != 3 else GY[9])
            B2.put(px, w, h, x, ys, cs)

    # 6 Foreshortened Arched Stained-Glass Clerestory Windows curving along `+19px` `◡` ellipse!
    for wx_c, whw in [(15.5, 2.2), (27.0, 3.0), (40.5, 3.4), (54.5, 3.4), (68.0, 3.0), (79.5, 2.2)]:
        for x in range(int(wx_c - whw - 1), int(wx_c + whw + 2)):
            adx = abs(x - wx_c)
            if adx > whw + 0.6:
                continue
            sag_w = B_lan * math.sqrt(max(0.0, 1.0 - ((x - cx) / R_lan) ** 2))
            wy0 = int(round(31.5 + sag_w))
            wy1 = int(round(40.5 + sag_w))
            for y in range(wy0, min(62, wy1 + 1)):
                if y == wy0 and adx > whw - 0.9:
                    continue
                if adx >= whw - 0.35:
                    c = GY[25] if x < wx_c else GY[12]
                elif y == wy0 + 1 and abs(x - wx_c) <= 1.0:
                    c = GD[1]
                elif y == wy0 + 5:
                    c = GY[15]
                else:
                    c = TL[1] if (y < wy0 + 4 and x < wx_c) else (BL[6] if x < wx_c else BL[2])
                B2.put(px, w, h, x, y, c)

    # 2. Overhanging 3/4 Ribbed Indigo-Slate Dome (`R_dome=43.5`, `B_dome=21.0px`, `y_eq=26.5 -> y_eave=47.5`)
    R_dome = 43.5
    B_dome = 21.0
    for y in range(6, 49):
        for x in range(4, 92):
            dx = x - cx
            nx = dx / R_dome
            if abs(nx) > 1.0:
                continue
            rad = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_eave = 26.5 + B_dome * rad
            y_cap = 26.5 - 20.5 * rad
            if not (y_cap <= y <= y_eave):
                continue
            t_lat = (y - y_cap) / max(1.0, y_eave - y_cap)
            u = (nx + 1.0) * 0.5
            # Screen-space meridian rib curves converging cleanly to 1.5px at apex (`(47.5, 6.5)`)!
            sin_lat = math.sin(max(0.08, min(1.0, t_lat) * (math.pi * 0.5)))
            r_lat = R_dome * sin_lat
            rib_half_px = 0.65 + 0.45 * sin_lat
            is_rib = any(abs(dx - r_lat * math.sin(rl)) <= rib_half_px for rl in (-1.18, -0.76, -0.36, 0.0, 0.36, 0.76, 1.18))
            if y >= y_eave - 1.2:
                # Crisp blue-slate eave drip lip (`BL[6]/BL[5]/BL[1]` so P7 blue_dom measures full 21px sag!)
                c = BL[7] if u < 0.25 else (BL[6] if u < 0.55 else (BL[4] if u < 0.80 else BL[1]))
            elif abs(nx) > 0.95:
                c = TC[21] if u < 0.45 else BL[1]
            elif is_rib:
                c = GD[1] if (u < 0.32 and t_lat < 0.35) else (TC[21] if u < 0.45 else (TC[16] if u < 0.75 else TC[11]))
            else:
                ring_y = int(round(t_lat * 24.0))
                tone = 1 if u < 0.38 else (0 if u < 0.70 else -1)
                c = B2.slate_scale_pixel(x, ring_y, tone=tone, seed=191)
            B2.put(px, w, h, x, y, c)

    # 3. Golden Celestial Armillary Sphere & Spire Finial (`y=0..8, cx=47.5`)
    B2.vline(px, w, h, 47, 0, 8, GD[1])
    B2.vline(px, w, h, 48, 1, 8, TC[20])
    for y in range(2, 7):
        for x in range(44, 52):
            d = math.hypot(x - 47.5, y - 4.0)
            if 2.0 <= d <= 3.1 or (y == 4 and abs(x - 47.5) <= 3.0):
                B2.put(px, w, h, x, y, GD[1] if x <= 47 else GD[0])
    B2.hline(px, w, h, 43, 52, 7, TC[21])

    out.append((
        {
            "id": "cg_rotunda_library_dome_6w",
            "name": "버들 왕립 대도서관 3/4 타원 청석 대원형돔",
            "role": "crown",
            "w": 6,
            "h": 4,
            "projection": "radial_34",
            "minEllipseSagPx": 18,
            "minEllipseRatio": 0.42,
        },
        im_dom,
    ))

    # -----------------------------------------------------------------------
    # 23 & 24. 6w Temple Portico Gable (`cg_gable_valley_6w`, `cg_gable_pediment_6w`)
    # -----------------------------------------------------------------------
    def _gable_slate_6w_px(x: int, y: int) -> tuple[int, int, int, int]:
        ym = y % 16
        if x in (0, 95):
            return BL[1]
        if x == 1:
            return BL[6] if ym % 4 != 3 else BL[4]
        if x == 47:
            return TC[21] if ym % 8 != 0 else TC[15]
        if x == 48:
            return TC[14] if ym % 8 != 0 else TC[10]
        if x == 49:
            return BL[1]
        return B2.slate_scale_pixel(x, y, tone=(1 if x < 47 else -1), seed=193)

    im_gv6 = B2.new_canvas(6, 2)  # 96x32
    px_gv6 = im_gv6.load()
    for x in range(96):
        d = abs(x + 0.5 - 48.0) / 48.0
        e = int(round(d * 28))
        for y in range(e, 32):
            B2.put(px_gv6, 96, 32, x, y, _gable_slate_6w_px(x, y))
        B2.put(px_gv6, 96, 32, x, e, TC[21] if x == 47 else (TC[14] if x == 48 else BL[1]))
    out.append((
        {"id": "cg_gable_valley_6w", "name": "버들 대도서관 6칸 청석 박공 골(^) 결합", "role": "gable_valley", "w": 6, "h": 2},
        im_gv6,
    ))

    im_gp6 = B2.new_canvas(6, 2)  # 96x32
    px_gp6 = im_gp6.load()
    for x in range(96):
        d = abs(x + 0.5 - 48.0) / 48.0
        ef = 2 + int(round(d * 22))
        for y in range(0, min(32, ef)):
            B2.put(px_gp6, 96, 32, x, y, _gable_slate_6w_px(x, y))
        if ef < 32:
            B2.put(px_gp6, 96, 32, x, ef, BL[1] if x in (0, 95) else (GY[25] if x < 48 else GY[24]))
        if ef + 1 < 32:
            B2.put(px_gp6, 96, 32, x, ef + 1, PL[12] if x < 48 else PL[10])
        if ef + 2 < 32:
            B2.put(px_gp6, 96, 32, x, ef + 2, GY[22] if (x % 3 != 0) else PL[4])
        for y in range(ef + 3, 32):
            if x < 2 or x > 93:
                continue
            if y == 28:
                B2.put(px_gp6, 96, 32, x, y, GY[25])
            elif y in (29, 30):
                B2.put(px_gp6, 96, 32, x, y, PL[10] if y == 29 else GY[20])
            elif y == 31:
                B2.put(px_gp6, 96, 32, x, y, PL[4] if x < 48 else GY[12])
            else:
                B2.put(px_gp6, 96, 32, x, y, B2.ashlar_wall_pixel(x, y, shade=(1 if x < 48 else 0), seed=197))

    # Carved Golden Open Tome & Royal Blue Medallion in Tympanum (`x=38..57, y=13..24`)
    for y in range(13, 25):
        for x in range(38, 58):
            d = math.hypot((x - 47.5) * 0.8, y - 18.5)
            if d <= 7.2:
                B2.put(px_gp6, 96, 32, x, y, GD[1] if d >= 6.0 else BL[5])
    # Open book pages inside medallion (`x=42..53, y=16..21`)
    B2.rect(px_gp6, 96, 32, 42, 16, 47, 21, GY[25])
    B2.rect(px_gp6, 96, 32, 48, 16, 53, 21, PL[12])
    B2.vline(px_gp6, 96, 32, 47, 16, 21, TC[16])
    for ly_b in (17, 19):
        B2.hline(px_gp6, 96, 32, 43, 46, ly_b, BL[4])
        B2.hline(px_gp6, 96, 32, 49, 52, ly_b, BL[4])
    out.append((
        {"id": "cg_gable_pediment_6w", "name": "버들 대도서관 황금서적 부조 페디먼트 6w", "role": "gable_front", "w": 6, "h": 2},
        im_gp6,
    ))

    # -----------------------------------------------------------------------
    # 25. cg_portal_library_colonnade_6w (6x3 = 96x48, grand_portal)
    #     6-Column Corinthian Temple Colonnade + Coffered Bronze/Walnut Doors +
    #     Sunlit Marble Landing (`y=44..47`, L > 185 -> ZERO C6 shadow cut!)
    # -----------------------------------------------------------------------
    im_lp = B2.new_canvas(6, 4)  # 96x64
    px_lp = im_lp.load()
    for y in range(64):
        for x in range(96):
            B2.put(px_lp, 96, 64, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=211))

    # Classical temple architrave & dentil frieze (`y=0..6`)
    B2.hline(px_lp, 96, 64, 0, 95, 0, GY[25])
    B2.hline(px_lp, 96, 64, 0, 95, 1, PL[12])
    for x in range(96):
        tooth = (x % 4) in (0, 1, 2)
        B2.put(px_lp, 96, 64, x, 2, GY[24] if tooth else GY[12])
        B2.put(px_lp, 96, 64, x, 3, PL[7] if tooth else GY[9])
    B2.hline(px_lp, 96, 64, 0, 95, 4, GY[18])
    B2.hline(px_lp, 96, 64, 0, 95, 5, GY[8])

    # Recessed Deep Loggia Shadow behind Colonnade (`x=8..87, y=6..59`)
    for y in range(6, 60):
        for x in range(8, 88):
            B2.put(px_lp, 96, 64, x, y, GY[5] if y < 10 else (GY[8] if (x + y) % 7 == 0 else GY[7]))

    # Flanking Scholarly Stained-Glass Niches (`x=12..17`, `x=26..31`, `x=64..69`, `x=78..83`, `y=14..51`)
    for nx0 in (12, 26, 64, 78):
        B2.rect(px_lp, 96, 64, nx0, 14, nx0 + 5, 51, GY[20])
        B2.rect(px_lp, 96, 64, nx0 + 1, 15, nx0 + 4, 49, BL[4])
        B2.rect(px_lp, 96, 64, nx0 + 2, 17, nx0 + 3, 21, GD[1])
        B2.hline(px_lp, 96, 64, nx0 + 1, nx0 + 4, 32, GY[14])

    # Brass Open-Book Sign Plaque at `dx=4, dy=1` (`x=65..74, y=20..29` -> compound signSlot dx=9, dy=8)
    B2.rect(px_lp, 96, 64, 65, 20, 74, 29, TC[14])
    B2.rect(px_lp, 96, 64, 66, 21, 73, 28, BL[5])
    B2.rect(px_lp, 96, 64, 67, 23, 72, 26, GD[1])
    B2.vline(px_lp, 96, 64, 69, 23, 26, TC[12])

    # Central Soaring Arched Grand Library Portal (`x=37..58, y=12..59` -> 36px double doors + 11px fanlight!)
    for y in range(12, 60):
        for x in range(37, 59):
            dx = abs(x - 47.5)
            if y < 23:
                r = math.hypot(dx, (23 - y) * 1.05)
                if 9.2 < r <= 11.2:
                    B2.put(px_lp, 96, 64, x, y, GY[25] if x < 48 else GY[20])
                elif r <= 9.2:
                    B2.put(px_lp, 96, 64, x, y, GD[1] if r < 3.2 else (TL[1] if (x + y) % 3 == 0 else BL[6]))
            else:
                if x in (37, 38, 57, 58):
                    B2.put(px_lp, 96, 64, x, y, GY[24] if x < 48 else GY[18])
                elif x in (47, 48):
                    B2.put(px_lp, 96, 64, x, y, GD[0] if x == 47 else TC[4])
                else:
                    in_c = (40 <= x <= 45 or 50 <= x <= 55) and (26 <= y <= 39 or 43 <= y <= 56)
                    B2.put(px_lp, 96, 64, x, y, (GD[1] if y in (26, 43) else TC[15]) if in_c else TC[11])

    # 6 Tall 54px 3D Cylindrical Corinthian White-Limestone Columns (`col_xs = [2, 18, 32, 58, 72, 88]`)
    for col_x in (2, 18, 32, 58, 72, 88):
        B2._draw_cylindrical_column(px_lp, 96, 64, col_x, 6, 59)

    # Sunlit White-Marble Portico Landing (`y=60..63`, L > 185 across stair approach `x=8..87` -> C6 Stair Overbite!)
    B2._paint_dark_ground_plinth(px_lp, 96, 64, 0, 7)
    B2._paint_dark_ground_plinth(px_lp, 96, 64, 88, 95)
    for y_m in range(60, 64):
        for x_m in range(8, 88):
            c_m = GY[25] if y_m == 60 else (PL[12] if y_m == 61 else (PL[10] if y_m == 62 else GY[22]))
            B2.put(px_lp, 96, 64, x_m, y_m, c_m)

    out.append((
        {"id": "cg_portal_library_colonnade_6w", "name": "버들 대도서관 6열주 코린트 대포티코", "role": "grand_portal", "w": 6, "h": 4},
        im_lp,
    ))

    # -----------------------------------------------------------------------
    # 26. cg_stair_library_6w (6x1 = 96x16, terrace_stair, grounded=True — C6!)
    # -----------------------------------------------------------------------
    im_ls = B2.new_canvas(6, 1)  # 96x16
    px_ls = im_ls.load()
    for y in range(16):
        sy = y % 4
        for x in range(6, 90):
            if x <= 14 or x >= 81:
                # Sculpted limestone cheek blocks (`소매돌`)
                is_l = x <= 14
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = GY[6]
                elif y <= 2:
                    c = GY[25] if is_l else GY[22]
                else:
                    c = PL[12] if is_l else GY[18]
            elif 42 <= x <= 53:
                # Royal-indigo & gold scholar carpet runner
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = BL[1]
                elif x in (42, 53):
                    c = GD[1] if sy == 0 else TC[20]
                else:
                    c = BL[6] if sy == 0 else (BL[5] if sy in (1, 2) else BL[3])
            else:
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = GY[7]
                elif sy == 0:
                    c = GY[25]
                elif sy in (1, 2):
                    c = PL[12] if x < 48 else GY[23]
                else:
                    c = PL[5] if x < 48 else GY[15]
            B2.put(px_ls, 96, 16, x, y, c)
    # Golden owl/orb finials on cheek pedestals
    for nx in (9, 84):
        B2.rect(px_ls, 96, 16, nx, 5, nx + 2, 7, GD[1])
        B2.hline(px_ls, 96, 16, nx, nx + 2, 8, TC[18])

    out.append((
        {
            "id": "cg_stair_library_6w",
            "name": "버들 대도서관 백대리석 4단 열주 대계단",
            "role": "terrace_stair",
            "w": 6,
            "h": 1,
            "grounded": True,
        },
        im_ls,
    ))

    # -----------------------------------------------------------------------
    # 27. cg_piloti_library_loggia_4w (4x3 = 64x48, arcade_bay, grounded=True)
    #     Wide `25px x 36px` Vaulted Stone Loggia WITH Recessed Shadowed Library Back Wall,
    #     Lit Arched Reading Windows, 3D Intrados Returns & Flagstone Promenade (0 raw grass inside!)
    # -----------------------------------------------------------------------
    im_pl = B2.new_canvas(4, 3)  # 64x48
    px_pl = im_pl.load()
    for x in range(64):
        B2.put(px_pl, 64, 48, x, 0, GY[25])
        B2.put(px_pl, 64, 48, x, 1, PL[12])
        B2.put(px_pl, 64, 48, x, 2, GY[22] if x % 4 != 3 else GY[12])
        B2.put(px_pl, 64, 48, x, 3, GY[14])
    for y in range(4, 20):
        for x in range(64):
            B2.put(px_pl, 64, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=223))
    B2._carve_vaulted_cloister_arch(px_pl, 64, 48, acx=16.0, y_top_wall=6, y_spring=18, rx_open=13.0, ry_open=8.0, pier_h=29)
    B2._carve_vaulted_cloister_arch(px_pl, 64, 48, acx=48.0, y_top_wall=6, y_spring=18, rx_open=13.0, ry_open=8.0, pier_h=29)

    # Fill transparent arch interior with deeply recessed 3/4 shadowed stone reading-gallery wall + paved flagstone walk!
    for y in range(10, 48):
        for x in range(64):
            if px_pl[x, y][3] != 0:
                continue
            if y >= 46:
                px_pl[x, y] = GY[2] if y == 47 else GY[5]
            elif y >= 39:
                # Recessed 3/4 flagstone promenade floor
                is_j = ((y - 39) % 3 == 2) or ((x + (y // 3) * 4) % 8 == 0)
                px_pl[x, y] = GY[7] if is_j else (GY[13] if y < 43 else GY[11])
            elif y == 38:
                px_pl[x, y] = GY[4]
            else:
                # Shadowed recessed limestone rear wall (`5px` course ashlar in deep shade)
                is_m = (y % 5 == 4) or ((x + (y // 5) * 6) % 12 == 0)
                px_pl[x, y] = GY[4] if is_m else (GY[7] if y > 18 else GY[5])

    # Warm-lit arched scholarly reading windows on the recessed rear loggia wall (`cx = 17, 49`, `y=19..34`)!
    for wcx in (17, 49):
        for wy in range(19, 35):
            for wx in range(wcx - 4, wcx + 5):
                if wy < 23 and math.hypot(wx - wcx, wy - 23) > 4.2:
                    continue
                if wx in (wcx - 4, wcx + 4) or wy == 34 or (wy < 23 and math.hypot(wx - wcx, wy - 23) >= 3.1):
                    px_pl[wx, wy] = GY[15] if wx <= wcx else GY[10]
                elif wx == wcx or wy == 27:
                    px_pl[wx, wy] = TC[7]
                else:
                    px_pl[wx, wy] = GD[0] if wy < 27 else TC[20]

    # Sturdy 30px classical limestone piers (`0..2` half, `29..34` full, `61..63` half -> `24px+` wide clear arches!)
    B2._paint_cloister_half_pier_left_edge(px_pl, 64, 48, y_spring=18, pier_h=29)
    B2._paint_cloister_pier_full(px_pl, 64, 48, x_shaft0=29, y_spring=18, pier_h=29)
    B2._paint_cloister_half_pier_right_edge(px_pl, 64, 48, y_spring=18, pier_h=29)

    out.append((
        {
            "id": "cg_piloti_library_loggia_4w",
            "name": "버들 대도서관 1층 궁륭 열람 회랑 아케이드",
            "role": "arcade_bay",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        im_pl,
    ))

    return out


# ===========================================================================
# 5. Compound Specifications for Compounds 9..12
# ===========================================================================


def build_b3_compound_specs() -> list[dict[str, Any]]:
    r_mids = ["tc_roof_hip_mA", "tc_roof_hip_mB"]
    t_mids = ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"]
    s_mids = ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"]

    # -----------------------------------------------------------------------
    # 9. bd-bgen-clocktower-city-hall (asymmetric_tower_l, L 13x10)
    # -----------------------------------------------------------------------
    c9_stamps: list[dict[str, Any]] = [
        # Main Terracotta Civic Hall (`x=0..9, y=0..8`: un-chopped 2F windows at y=4..5, oak band y=6, portal y=6..8!)
        {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_mB"},
        {"part": "cg_win_civic_council_2w", "x": 1, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 4, "y": 4},
        {"part": "tc_win_amber_lit", "x": 7, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 10, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_mB"},
        {"part": "tc_win_amber_lit", "x": 1, "y": 7},
        {"part": "tc_win_amber_lit", "x": 7, "y": 7},
        {"part": "cg_portal_city_hall_arch", "x": 2, "y": 6},

        # Forward-stepping 5-Storey Indigo-Slate Pavilion Civic Clocktower (`x=9..12, y=0..9`, ZERO window clipping!)
        {"part": "cg_tower_clock_base_4w", "x": 9, "y": 7},
        {"part": "cg_tower_clock_shaft_4w", "x": 9, "y": 5},
        {"part": "cg_tower_belfry_frieze_4w", "x": 9, "y": 4},
        {"part": "cg_tower_slate_clock_top", "x": 9, "y": 0},
    ]

    # -----------------------------------------------------------------------
    # 10. bd-bgen-alchemist-apothecary-lodge (canopy_annex, L 11x9)
    #     Unbroken `porch_column` (`P10`+`C5`) + Stair Overbite (`C6`) + Top-Down Chimneys (`P9`)!
    # -----------------------------------------------------------------------
    c10_stamps: list[dict[str, Any]] = [
        {"part": "cg_chimney_alchemist_flue", "x": 1, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 8, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 11, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
        # Rear Apothecary Shopfront under 7-tile Veranda (`x=0..6, y=4..5`)
        {"part": "tc_wall_stone1f_l", "x": 0, "y": 4},
        {"part": "cg_portal_apothecary_shopfront", "x": 1, "y": 4},
        {"part": "tc_wall_stone1f_mA", "x": 5, "y": 4},
        {"part": "tc_wall_stone1f_mB", "x": 6, "y": 4},
        {"part": "tc_win_amber_lit", "x": 5, "y": 4},
        # Walkable Herb Veranda (`x=0..6, y=6..7`) + Overbite Stair (`x=1..4, y=7..8`, `stairDy=1` -> C6!)
        {
            "macro": "porch_span",
            "x": 0,
            "y": 6,
            "w": 7,
            "left": "cg_porch_herb_l",
            "mids": ["cg_porch_herb_mA", "cg_porch_herb_mB", "cg_porch_herb_mA", "cg_porch_herb_mB", "cg_porch_herb_mA"],
            "right": "cg_porch_herb_r",
            "stairPart": "cg_porch_overbite_stair",
            "stairDx": 1,
            "stairDy": 1,
        },
        # Hanging Herb Eave Beams + 4 Unbroken Foreground Veranda Columns (`y=4..7`, `gy=64..118` -> C5!)
        {"part": "cg_veranda_herb_beam", "x": 2, "y": 4},
        {"part": "cg_veranda_herb_beam", "x": 3, "y": 4},
        {"part": "cg_veranda_herb_beam", "x": 5, "y": 4},
        {"part": "cg_veranda_herb_col_l", "x": 0, "y": 4},
        {"part": "cg_veranda_herb_col_ml", "x": 1, "y": 4},
        {"part": "cg_veranda_herb_col_mr", "x": 4, "y": 4},
        {"part": "cg_veranda_herb_col_r", "x": 6, "y": 4},
        # Right Forward-Stepping Half-Timber Alchemist Gable Wing (`x=7..10, y=2..8`)
        {
            "macro": "gable_wing",
            "x": 7,
            "y": 2,
            "valley": "tc_gable_valley_4w",
            "slope": "tc_gable_slope_4w",
            "slopeRows": 1,
            "front": "cg_gable_alchemist_4w",
        },
        {"part": "cg_wall_alchemist_wing_1f", "x": 7, "y": 7},
    ]

    # -----------------------------------------------------------------------
    # 11. bd-bgen-blacksmith-foundry-courtyard (courtyard_u, L 12x9)
    # -----------------------------------------------------------------------
    c11_stamps: list[dict[str, Any]] = [
        {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
        {"part": "cg_chimney_blast_furnace", "x": 5, "y": 0},
        {"part": "tc_addon_chimney_pair", "x": 9, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 12, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
        {"part": "cg_portal_foundry_furnace_gate", "x": 4, "y": 4},
        # Left 4w Weapon-Forge Gable Wing (`x=0..3, y=2..8`)
        {
            "macro": "gable_wing",
            "x": 0,
            "y": 2,
            "valley": "tc_gable_valley_4w",
            "slope": "tc_gable_slope_4w",
            "slopeRows": 1,
            "front": "tc_gable_front_4w",
        },
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_mB"},
        {"part": "tc_arcade_forge_bay", "x": 0, "y": 7},
        # Right 4w Armory & Ingot-Casting Gable Wing (`x=8..11, y=2..8`)
        {
            "macro": "gable_wing",
            "x": 8,
            "y": 2,
            "valley": "tc_gable_valley_4w",
            "slope": "tc_gable_slope_4w",
            "slopeRows": 1,
            "front": "tc_gable_front_4w",
        },
        {"macro": "wall_span", "x": 8, "y": 7, "w": 4, "left": "tc_wall_stone1f_mA", "mids": s_mids, "right": "tc_wall_stone1f_r"},
        {"part": "cg_arcade_armory_bay", "x": 8, "y": 7},
    ]

    # -----------------------------------------------------------------------
    # 12. bd-bgen-grand-library-rotunda (cruciform_portico, XL 16x12)
    # -----------------------------------------------------------------------
    c12_stamps: list[dict[str, Any]] = [
        *B2.ridge_stamps(0, 2, 16, plain_xs={4, 5, 6, 7, 8, 9, 10, 11}),
        *B2.wall_stamps(0, 5, 16, pilaster_xs=set()),
        {"part": "sl_win_lancet_stained", "x": 1, "y": 5},
        {"part": "sl_win_lancet_stained", "x": 3, "y": 5},
        {"part": "sl_win_lancet_stained", "x": 11, "y": 5},
        {"part": "sl_win_lancet_stained", "x": 13, "y": 5},
        # 1F Open Vaulted Reading-Gallery Piloti Loggias (4x3 -> y=7..9) flanking the Central Portico!
        {"part": "sl_wall_ashlar_l", "x": 0, "y": 7},
        {"part": "sl_wall_plinth_l", "x": 0, "y": 8},
        {"part": "cg_piloti_library_loggia_4w", "x": 1, "y": 7},
        {"part": "cg_piloti_library_loggia_4w", "x": 11, "y": 7},
        {"part": "sl_wall_ashlar_r", "x": 15, "y": 7},
        {"part": "sl_wall_plinth_r", "x": 15, "y": 8},
        # Central 6w Radial-3/4 Rotunda Dome (`x=5..10, y=0..3`) + Forward-Projecting 6w Corinthian Portico (`y=3..11`)!
        {"part": "cg_gable_valley_6w", "x": 5, "y": 3},
        {"part": "cg_rotunda_library_dome_6w", "x": 5, "y": 0},
        {"part": "cg_gable_pediment_6w", "x": 5, "y": 5},
        {"part": "cg_portal_library_colonnade_6w", "x": 5, "y": 7},
        {"part": "cg_stair_library_6w", "x": 5, "y": 11},
    ]

    return [
        {
            "id": "bd-bgen-clocktower-city-hall",
            "name": "버들항 청석 사모시계탑·테라코타 시청사",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 3, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "버들항 시청",
                "en": "CITY HALL",
                "ja": "柳港市庁",
                "zh": "柳港市政厅",
            },
            "description": "테라코타 우진각 지붕과 반목조 참사회 홀 우측으로 5층 청석 사모지붕 황동 대시계탑이 남향 전진 돌출하고, 1층 스테인드글라스 아치 대문이 열리는 버들항 시청사.",
            "tags": ["beodeul", "civic", "city-hall", "clocktower", "government"],
            "stamps": c9_stamps,
        },
        {
            "id": "bd-bgen-alchemist-apothecary-lodge",
            "name": "왕립 연금술·약재상 약초 베란다 회관",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 11,
            "h": 9,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "왕립 약재·연금관",
                "en": "APOTHECARY",
                "ja": "王立薬草錬金館",
                "zh": "皇家炼金药铺",
            },
            "description": "말린 라벤더·약초 다발이 걸린 7칸 참나무 통기둥 베란다와 오버바이트 석계단 옆으로 에메랄드 증류기 원형창 반목조 박공익랑과 동테 연금 화로 굴뚝이 솟은 왕립 연금술·약재상 회관.",
            "tags": ["beodeul", "guild", "alchemist", "apothecary", "potion", "shop"],
            "stamps": c10_stamps,
        },
        {
            "id": "bd-bgen-blacksmith-foundry-courtyard",
            "name": "대장장이 길드 거대 용광로·모루 ㄷ자 공방",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "대장장이 공방",
                "en": "IRON FOUNDRY",
                "ja": "鍛冶ギルド工房",
                "zh": "铁匠熔炉工坊",
            },
            "passableCells": [
                [4, 7], [5, 7], [6, 7], [7, 7],
                [4, 8], [5, 8], [6, 8], [7, 8],
            ],
            "description": "거대 철테 석조 용광로 굴뚝이 솟은 중앙 제련소 본관과 좌측 화덕·모루 대장간 익랑, 우측 도검 거치대·주괴 주조 익랑이 포석 작업 중정을 ㄷ자로 감싸는 대장장이 길드 총공방.",
            "tags": ["beodeul", "guild", "blacksmith", "foundry", "forge", "armory"],
            "stamps": c11_stamps,
        },
        {
            "id": "bd-bgen-grand-library-rotunda",
            "name": "왕립 대도서관 청석 원형돔 로툰다 & 6열주 포티코",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 10, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "왕립 대도서관",
                "en": "GRAND LIBRARY",
                "ja": "王立大図書館",
                "zh": "皇家大图书馆",
            },
            "description": "혼천의 금빛 첨탑이 솟은 3/4 타원 청석 대원형 돔 열람실 앞으로 황금 서적 부조 페디먼트와 6열주 코린트 대포티코·백대리석 대계단이 돌출하고 좌우 1층 아치 필로티 회랑이 펼쳐진 왕립 대도서관.",
            "tags": ["beodeul", "civic", "library", "rotunda", "dome", "academy"],
            "stamps": c12_stamps,
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(build_civic_clocktower_parts(pal))
    authored.extend(build_alchemist_lodge_parts(pal))
    authored.extend(build_foundry_parts(pal))
    authored.extend(build_library_rotunda_parts())

    b3_parts_meta: list[dict[str, Any]] = []
    for pdef, pim in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        out_png = PARTS_DIR / fname
        pim.save(out_png, format="PNG", optimize=True)
        rep = verify_part_image(out_png, pal)
        assert rep.ok, f"{pid} failed verify_part_image: {rep}"
        entry = {**pdef, "file": fname}
        b3_parts_meta.append(entry)

    # Verify all new `cg_*` parts against P1~P10
    p_errs, p_warns = verify_parts_collection(b3_parts_meta, PARTS_DIR, pal)
    if p_warns:
        print("B3 part warnings:", p_warns)
    assert not p_errs, "B3 part gate errors:\n  - " + "\n  - ".join(p_errs)

    # Load full Beodeul part pool (`tc_*` + `sl_*` + `cg_*`) for compound assembly & verification
    m1 = json.loads(META_B1_PATH.read_text(encoding="utf-8"))
    m2 = json.loads(META_B2_PATH.read_text(encoding="utf-8"))
    all_parts = list(m1["parts"]) + list(m2["parts"]) + b3_parts_meta
    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}
    for pdef in all_parts:
        pid = str(pdef["id"])
        part_defs[pid] = pdef
        part_images[pid] = Image.open(PARTS_DIR / str(pdef["file"])).convert("RGBA")

    comp_specs = build_b3_compound_specs()
    compounds: list[AssembledCompound] = []
    comp_errs: list[str] = []
    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        comp_errs.extend(cerrs)
        compounds.append(comp)
        out_comp_png = ASSEMBLED_DIR / f"{comp.id}.png"
        comp.image.save(out_comp_png, format="PNG", optimize=True)
        crep = verify_part_image(out_comp_png, pal)
        assert crep.ok, f"{comp.id} failed palette/alpha check: {crep}"

    assert not comp_errs, "B3 compound gate errors:\n  - " + "\n  - ".join(comp_errs)

    # Render 1:1 in-world Beodeul preview scenes (`b3_9.png .. b3_12.png`)
    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    actor_sprite = B1._load_actor1_front_sprite(ACTOR_PATH)
    for idx, comp in enumerate(compounds, start=9):
        B1.render_inworld_scene(comp, chipset, actor_sprite, SCENES_DIR / f"b3_{idx}.png")

    meta_doc = {
        "parts": b3_parts_meta,
        "compounds": comp_specs,
    }
    META_B3_PATH.write_text(json.dumps(meta_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: {len(b3_parts_meta)} `cg_*` parts verified (0 errors), {len(compounds)} civic/guild compounds assembled!")
    for idx, comp in enumerate(compounds, start=9):
        print(
            f"  [{idx}] {comp.id:38s} {comp.width:2d}x{comp.height:<2d} ({comp.tier:6s}, {comp.topology:18s}) "
            f"open={comp.open_cell_ratio * 100:4.1f}% -> scenes/b3_{idx}.png"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
