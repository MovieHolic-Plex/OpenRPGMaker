#!/usr/bin/env python3
"""Worker W20 (B4) — Beodeul (`버들항`) Royal Sanctuary & Grand Guilds Kit (`rs_*`) + 4 L/XL Landmarks.

Expands `beodeul-city-bgen-v1` from 12 -> 16 compounds (+4 iconic Fantasy Kingdom L/XL landmarks
spanning 4 distinct canonical topologies):
  13. `bd-bgen-royal-sunlight-cathedral`   (`cruciform_portico`,  XL 16x12)
  14. `bd-bgen-archmage-arcane-spire`      (`asymmetric_tower_l`, L  13x11)
  15. `bd-bgen-adventurer-grand-guildhall` (`skybridge_twin`,     XL 15x11)
  16. `bd-bgen-royal-paladin-cloister`     (`cloister_quad`,      XL 15x12)

Strictly locked 100% to `harness/building-gen/palettes/beodeul-city.json` (pv=0, av=0, pb=0):
  - `P5`: Monumental 2-storey portals (`4x3`, `5x3`, `3x3`)
  - `P6`: Walkable skybridge (`>=24px` bottom transparent) & piloti arcade (`>=16px` bottom transparent)
  - `P7`: True 3/4 `pavilion_34` (`rs_tower_sun_belfry_top`, `rs_crown_paladin_cupola_3w`) &
          `radial_34` (`rs_rotunda_arcane_dome_4w`)
  - `P8`: Dark dressed-granite ground plinths (`botLum <= 95`)
  - `P10` + `C5`: Unbroken foreground `porch_column` shafts (`rs_col_paladin_pier`)
  - `C6`: Stair Overbite & sunlit marble threshold landings (`rs_stair_cathedral_sun_4w`, `sl_portal_stair_4w`)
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
from building_gen.gates import CANONICAL_TOPOLOGIES, verify_parts_collection  # noqa: E402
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
META_B4_PATH = OUT_ROOT / "meta_b4.json"

CHIPSET_PATH = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
ACTOR_PATH = ROOT / "public" / "assets" / "easyrpg" / "charset" / "Actor1.png"

Canvas = B1.Canvas


# ===========================================================================
# 1. Royal Sunlight Cathedral Parts (`rs_tower_sun_belfry_top`, `rs_gable_sun_rose`,
#    `rs_win_stained_lancet`, `rs_portal_cathedral_sun`, `rs_stair_cathedral_sun_4w`)
# ===========================================================================


def build_sunlight_cathedral_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 1. rs_tower_sun_belfry_top (4x4 = 64x64, crown, projection="pavilion_34")
    #    60px (`x=2..61`, `y=5..32`, `20px` vertical side eaves >= 16px) 3/4 4-Slope
    #    Indigo-Slate & Gilded-Bronze Pavilion Spire overhanging 48px (`x=8..55`)
    #    Sanctuary Lantern Belfry (`60 - 48 = 12px >= 8px` P7 overhang)!
    # -----------------------------------------------------------------------
    im_bel = B2.new_canvas(4, 4)  # 64x64
    w, h = im_bel.size
    px_bel = im_bel.load()

    # A. Radiant Golden Sunburst Cross Finial (`y=0..5, cx=31.5`)
    B2.vline(px_bel, w, h, 31, 0, 5, GD[1])
    B2.vline(px_bel, w, h, 32, 0, 5, GD[0])
    B2.hline(px_bel, w, h, 28, 35, 2, GD[1])
    B2.hline(px_bel, w, h, 29, 34, 3, TC[21])
    for rx_s, ry_s in ((29, 1), (34, 1), (29, 4), (34, 4)):
        B2.put(px_bel, w, h, rx_s, ry_s, GD[0])

    # B. True 3/4 4-Slope Indigo-Slate & Gilded-Bronze Rib Pavilion Roof (`x=2..61`, `y=5..32`)
    for y in range(5, 33):
        if y < 13:
            hw = 2.0 + ((y - 5) / 8.0) * 27.5
            xa = max(2, int(round(31.5 - hw)))
            xb = min(61, int(round(31.5 + hw)))
        else:
            xa, xb = 2, 61  # 20px crisp vertical 3/4 side eaves (`y=13..32`)!
        fh_hw = 1.2 + ((y - 5) / 27.0) * 28.0
        f_lx = 31.5 - fh_hw
        f_rx = 31.5 + fh_hw
        c_row = (y - 5) // 4
        cy_s = (y - 5) % 4
        stag = 2 if (c_row % 2 == 1) else 0

        for x in range(xa, xb + 1):
            tx_s = (x + stag) % 4
            if y == 32:
                c = BL[1] if x > 45 else (BL[5] if tx_s != 3 else BL[2])
            elif y == 31:
                c = GD[0] if x in (16, 31, 32, 47) else (BL[6] if x < 30 else (BL[5] if x < 46 else BL[2]))
            elif abs(x - f_lx) <= 0.95:
                c = GD[1] if cy_s == 0 else (TC[22] if cy_s != 3 else TC[15])
            elif abs(x - f_rx) <= 0.95:
                c = GD[0] if cy_s == 0 else (TC[17] if cy_s != 3 else TC[11])
            elif abs(x - 31.5) <= 0.65 and y < 16:
                c = GD[1] if x <= 31 else TC[21]
            elif x < f_lx:
                # Sunlit West 3/4 side roof facet
                if x == xa:
                    c = BL[1] if y >= 13 else BL[6]
                elif x == xa + 1 and y >= 13:
                    c = BL[6] if cy_s != 3 else BL[4]
                elif cy_s == 3:
                    c = BL[4]
                else:
                    glint = (x == xa + 3 and y in (16, 24))
                    c = BL[7] if glint else (BL[6] if tx_s in (1, 2) else BL[5])
            elif x > f_rx:
                # Shaded East 3/4 side roof facet
                if x == xb or cy_s == 3:
                    c = BL[1]
                else:
                    c = BL[4] if (tx_s == 1 and cy_s == 0) else (BL[3] if cy_s == 1 else BL[2])
            else:
                # South front indigo-slate slope + gilded solar gablet lucarne (`x=27..36, y=15..24`)
                if 27 <= x <= 36 and 15 <= y <= 24:
                    d_gab = abs(x - 31.5)
                    if y <= 15 + int(d_gab * 0.9):
                        c = GD[1] if x < 32 else TC[18]
                    elif 29 <= x <= 34 and 18 <= y <= 23:
                        d_sun = math.hypot(x - 31.5, y - 20.5)
                        c = GD[1] if d_sun <= 1.5 else (GD[0] if d_sun <= 2.4 else BL[1])
                    else:
                        c = GY[25] if x < 32 else GY[18]
                elif cy_s == 3 or tx_s == 3:
                    c = BL[1] if x >= 40 else BL[3]
                else:
                    glint_f = (x in (21, 39) and y in (14, 26) and cy_s == 0)
                    c = BL[7] if glint_f else (BL[6] if (cy_s == 0 and x < 42) else (BL[5] if x < 44 else BL[4]))
            B2.put(px_bel, w, h, x, y, c)

    # C. Moulded White-Limestone Cornice (`x=6..57, y=33..35`) & Narrower 48px Belfry (`x=8..55, y=36..58`)
    B2.hline(px_bel, w, h, 6, 57, 33, GY[25])
    for x in range(6, 58):
        tooth = (x % 4) in (0, 1, 2)
        B2.put(px_bel, w, h, x, 34, GY[22] if tooth else GY[11])
    B2.hline(px_bel, w, h, 7, 56, 35, GY[7])

    for y in range(36, 59):
        for x in range(8, 56):
            if x in (8, 9):
                c = GY[25] if x == 8 else PL[12]
            elif x in (54, 55):
                c = GY[11] if x == 54 else GY[6]
            elif y == 36:
                c = GY[8]
            else:
                c = B2.ashlar_wall_pixel(x, y, shade=(1 if x < 24 else (0 if x < 44 else -1)), seed=301)
            B2.put(px_bel, w, h, x, y, c)

    # Twin Arched Belfry Openings (`x=13..23` & `x=40..50`, `y=39..54`) with Gleaming Golden Sanctuary Bells!
    for bx0, bx1 in ((13, 23), (40, 50)):
        bcx = (bx0 + bx1) / 2.0
        for y in range(39, 55):
            hw_b = 5.0 if y >= 43 else math.sqrt(max(0.0, 1.0 - ((43 - y) / 4.2) ** 2)) * 5.0
            for x in range(bx0 - 1, bx1 + 2):
                adx = abs(x - bcx)
                if hw_b < adx <= hw_b + 1.2:
                    B2.put(px_bel, w, h, x, y, GY[25] if x < bcx else GY[16])
                elif adx <= hw_b:
                    ry_b = y - 42
                    bell_hw = 1.3 if ry_b < 2 else (2.4 if ry_b < 6 else (3.4 if ry_b <= 9 else 0.0))
                    if 0 <= ry_b <= 9 and adx <= bell_hw:
                        B2.put(px_bel, w, h, x, y, GD[1] if x < bcx else (GD[0] if adx < 1.5 else TC[18]))
                    elif ry_b == 10 and adx <= 1.0:
                        B2.put(px_bel, w, h, x, y, GD[1])  # bell clapper
                    else:
                        B2.put(px_bel, w, h, x, y, GY[0] if y % 2 == 0 else BL[1])
        B2.hline(px_bel, w, h, bx0 - 1, bx1 + 1, 55, GY[24] if bx0 < 32 else GY[18])

    # Central Golden Sunburst Medallion (`cx=31.5, cy=46.5`) between the Twin Bell Arches
    for y in range(41, 53):
        for x in range(26, 38):
            d = math.hypot(x - 31.5, y - 46.5)
            if d <= 2.2:
                B2.put(px_bel, w, h, x, y, GD[1] if x <= 31 else GD[0])
            elif d <= 4.6:
                ang = int((math.degrees(math.atan2(y - 46.5, x - 31.5)) + 360.0) // 30.0)
                B2.put(px_bel, w, h, x, y, GD[0] if ang % 2 == 0 else BL[5])

    # Sculpted Bronze & Limestone Roof-Saddle Collar (`x=7..56, y=58..61`), `y=62..63` transparent over nave ridge!
    B2.hline(px_bel, w, h, 7, 56, 58, GY[25])
    B2.hline(px_bel, w, h, 7, 56, 59, PL[10])
    B2.hline(px_bel, w, h, 6, 57, 60, TC[21])
    B2.hline(px_bel, w, h, 6, 57, 61, TC[13])

    out.append((
        {
            "id": "rs_tower_sun_belfry_top",
            "name": "왕성 성광 대성당 황금십자 사모 종탑 상부",
            "role": "crown",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
        },
        im_bel,
    ))

    # -----------------------------------------------------------------------
    # 2. rs_gable_sun_rose (4x2 = 64x32, gable_front)
    #    Indigo-Slate Gothic Pediment + 12-Ray Golden Sunburst Rose Window!
    # -----------------------------------------------------------------------
    im_gsr = B2.new_canvas(4, 2)  # 64x32
    px_gsr = im_gsr.load()
    for x in range(64):
        d = abs(x + 0.5 - 32.0) / 32.0
        ef = 2 + int(round(d * 20))
        for y in range(0, min(32, ef)):
            B2.put(px_gsr, 64, 32, x, y, B2._gable_receding_pixel(x, y))
        if ef < 32:
            B2.put(px_gsr, 64, 32, x, ef, BL[1] if x in (0, 63) else (GY[25] if x < 32 else GY[24]))
        if ef + 1 < 32:
            B2.put(px_gsr, 64, 32, x, ef + 1, PL[12] if x < 32 else PL[10])
        if ef + 2 < 32:
            B2.put(px_gsr, 64, 32, x, ef + 2, GY[22] if x % 3 != 0 else PL[4])
        for y in range(ef + 3, 32):
            if x < 2 or x > 61:
                continue
            if y == 29:
                B2.put(px_gsr, 64, 32, x, y, GY[25])
            elif y == 30:
                B2.put(px_gsr, 64, 32, x, y, PL[10] if x % 4 != 3 else GY[15])
            elif y == 31:
                B2.put(px_gsr, 64, 32, x, y, GY[12])
            else:
                B2.put(px_gsr, 64, 32, x, y, B2.ashlar_wall_pixel(x, y, shade=(1 if x < 32 else 0), seed=307))

    # Golden Apex Sun Acroterion (`x=30..33, y=0..3`)
    B2.put(px_gsr, 64, 32, 31, 0, GD[1])
    B2.put(px_gsr, 64, 32, 32, 0, GD[0])
    B2.hline(px_gsr, 64, 32, 30, 33, 1, GD[1])
    B2.hline(px_gsr, 64, 32, 31, 32, 2, TC[21])

    # Radiant 12-Ray Golden Sunburst Stained-Glass Rose Window (`cx=31.5, cy=18.5, r=9.5`)
    for y in range(8, 29):
        for x in range(20, 44):
            dx, dy = x - 31.5, (y - 18.5) * 1.12
            dist = math.hypot(dx, dy)
            if 8.6 <= dist <= 10.2:
                B2.put(px_gsr, 64, 32, x, y, GY[25] if (dx + dy < 0) else (PL[10] if dx < 2 else GY[15]))
            elif dist < 8.6:
                ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
                ray_mod = min(ang % 30.0, 30.0 - (ang % 30.0))
                if dist <= 2.4:
                    c = GD[1] if dist <= 1.4 else GD[0]
                elif ray_mod <= 5.8:
                    c = GD[1] if dist < 5.5 else GD[0]
                elif dist <= 5.4:
                    sec = int(ang // 30.0)
                    c = RD[14] if sec % 2 == 0 else TL[1]
                else:
                    sec = int(ang // 30.0)
                    c = BL[7] if (sec % 3 == 0 and dx < 0) else (BL[6] if sec % 2 == 0 else RD[2])
                B2.put(px_gsr, 64, 32, x, y, c)

    out.append((
        {"id": "rs_gable_sun_rose", "name": "왕성 성광 대성당 황금태양 장미창 박공", "role": "gable_front", "w": 4, "h": 2},
        im_gsr,
    ))

    # -----------------------------------------------------------------------
    # 3. rs_win_stained_lancet (2x2 = 32x32, window)
    #    Radiant Sun-Halo Stained-Glass Pointed Gothic Arch Window!
    # -----------------------------------------------------------------------
    im_wsl = B2.new_canvas(2, 2)  # 32x32
    px_wsl = im_wsl.load()
    cx = 15.5
    for y in range(2, 28):
        half_w = (2.0 + (((y - 2) / 9.0) ** 0.72) * 9.5) if y < 11 else 11.5
        xl = max(4, int(round(cx - half_w)))
        xr = min(27, int(round(cx + half_w)))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                c = GY[25] if x == xl else PL[12]
            elif x in (xr - 1, xr):
                c = GY[18] if x == xr - 1 else GY[11]
            elif y <= 4:
                c = GD[1] if abs(x - cx) <= 1.0 else (GY[24] if x < 16 else GY[18])
            else:
                c = PL[5] if x < 16 else GY[12]
            B2.put(px_wsl, 32, 32, x, y, c)

    # Golden Sun-Cross Oculus in Apex (`cx=15.5, cy=8.5`)
    for y in range(5, 13):
        for x in range(11, 21):
            d = math.hypot(x - 15.5, y - 8.5)
            if d <= 1.5:
                B2.put(px_wsl, 32, 32, x, y, GD[1])
            elif d <= 3.1:
                on_cross = abs(x - 15.5) < 0.8 or abs(y - 8.5) < 0.8
                B2.put(px_wsl, 32, 32, x, y, GD[0] if on_cross else RD[14])
            elif d <= 3.9:
                B2.put(px_wsl, 32, 32, x, y, BL[2])

    # Twin Stained-Glass Lancets (`x=7..14` & `x=17..24`, `y=12..26`)
    for lx0, lx1 in ((7, 14), (17, 24)):
        lcx = (lx0 + lx1) / 2.0
        for y in range(12, 27):
            hw_l = 1.5 + ((y - 12) / 3.0) * 2.5 if y < 15 else 4.0
            for x in range(lx0, lx1 + 1):
                if abs(x - lcx) > hw_l:
                    continue
                if y in (16, 21):
                    c = GY[8]
                elif y <= 15:
                    c = GD[1] if abs(x - lcx) <= 1.0 else GD[0]
                elif y <= 20:
                    c = TL[1] if (x + y) % 3 == 0 else (BL[7] if (x == lx0 + 1 and y == 17) else BL[6])
                else:
                    c = RD[14] if abs(x - lcx) <= 1.1 else (BL[5] if x < lcx else BL[3])
                B2.put(px_wsl, 32, 32, x, y, c)

    B2.vline(px_wsl, 32, 32, 15, 12, 26, GY[25])
    B2.vline(px_wsl, 32, 32, 16, 12, 26, PL[5])
    B2.hline(px_wsl, 32, 32, 3, 28, 27, GY[25])
    B2.hline(px_wsl, 32, 32, 3, 28, 28, PL[10])
    B2.hline(px_wsl, 32, 32, 4, 27, 29, GY[12])
    for cx0 in (6, 24):
        B2.rect(px_wsl, 32, 32, cx0, 29, cx0 + 1, 30, GD[0])
        B2.put(px_wsl, 32, 32, cx0 + 1, 30, TC[14])

    out.append((
        {"id": "rs_win_stained_lancet", "name": "왕성 성광 스테인드글라스 첨두아치 쌍창", "role": "window", "w": 2, "h": 2},
        im_wsl,
    ))

    # -----------------------------------------------------------------------
    # 4. rs_portal_cathedral_sun (4x3 = 64x48, grand_portal)
    #    2-Storey Sunlight Cathedral Gothic Portal + Golden Sun Tympanum +
    #    Sunlit White-Marble Threshold Landing (`y=44..47`, L > 185 -> C6-safe!)
    # -----------------------------------------------------------------------
    im_cp = B2.new_canvas(4, 3)  # 64x48
    px_cp = im_cp.load()
    for y in range(48):
        xl_w = 2 if y < 19 else 0
        xr_w = 61 if y < 19 else 63
        for x in range(xl_w, xr_w + 1):
            B2.put(px_cp, 64, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=313))

    # Moulded Gothic Frieze & Golden Trefoil Band (`y=0..4, x=2..61` matching `rs_gable_sun_rose`!)
    B2.hline(px_cp, 64, 48, 2, 61, 0, GY[25])
    B2.hline(px_cp, 64, 48, 2, 61, 1, PL[12])
    for x in range(2, 62):
        B2.put(px_cp, 64, 48, x, 2, GD[0] if x % 6 in (2, 3) else GY[22])
        B2.put(px_cp, 64, 48, x, 3, TC[18] if x % 6 in (2, 3) else GY[12])
    B2.hline(px_cp, 64, 48, 2, 61, 4, GY[8])

    # Flanking Stepped Gothic Limestone Buttress Piers (`x=2..9` upper -> `x=0..9` lower; `x=54..61` -> `x=54..63`)
    for is_l in (True, False):
        for y in range(5, 44):
            bx0 = (2 if y < 19 else 0) if is_l else 54
            bw = 8 if y < 19 else 10
            if y in (19, 20):
                # Sloped Gothic buttress weathering step flaring out by 2px!
                for dx in range(bw):
                    B2.put(px_cp, 64, 48, bx0 + dx, y, GY[25] if y == 19 else PL[10])
                continue
            for dx in range(bw):
                xx = bx0 + dx
                if dx in (0, 1):
                    c = GY[25] if is_l else GY[22]
                elif dx >= bw - 2:
                    c = GY[15] if is_l else GY[10]
                elif y in (13, 30):
                    c = GY[25] if dx < bw - 3 else GY[16]
                elif 9 <= y <= 37 and ((is_l and xx in (5, 6)) or ((not is_l) and xx in (57, 58))):
                    is_glint = xx in (5, 57)
                    c = GD[1] if (y in (9, 10, 23, 24) and is_glint) else (GD[0] if is_glint else TC[18])
                else:
                    c = PL[12] if (is_l and dx < bw // 2) else (PL[10] if dx < bw - 3 else GY[19])
                B2.put(px_cp, 64, 48, xx, y, c)

    # Brass Sun-Chalice Signboard Plaque on Right Pier (`dx=3, dy=1` -> `x=50..59, y=19..28`)
    B2.rect(px_cp, 64, 48, 50, 19, 59, 28, TC[12])
    B2.rect(px_cp, 64, 48, 51, 20, 58, 27, BL[5])
    B2.hline(px_cp, 64, 48, 53, 56, 22, GD[1])
    B2.rect(px_cp, 64, 48, 54, 23, 55, 25, GD[0])
    B2.hline(px_cp, 64, 48, 53, 56, 26, GD[1])

    # Triple-Order Pointed Gothic Archivolt, Radiant Sunburst Tympanum & Bronze-Bound Sanctuary Doors (`x=11..52, y=6..43`)
    pcx = 31.5
    for y in range(6, 44):
        if y < 22:
            t = (y - 6) / 16.0
            hw_out = 2.5 + (t ** 0.74) * 18.0
            hw_mid = max(0.0, hw_out - 2.6)
            hw_in = max(0.0, hw_out - 5.2)
        else:
            hw_out, hw_mid, hw_in = 20.5, 17.9, 15.3

        for x in range(11, 53):
            adx = abs(x - pcx)
            if hw_mid < adx <= hw_out:
                j = (y % 4 == 0)
                B2.put(px_cp, 64, 48, x, y, (GD[1] if y < 10 and adx > hw_out - 1.2 else (PL[10] if j else GY[25])) if x < pcx else (GY[14] if j else GY[20]))
            elif hw_in < adx <= hw_mid:
                B2.put(px_cp, 64, 48, x, y, (GD[0] if y % 3 == 0 else GY[22]) if x < pcx else (TC[18] if y % 3 == 0 else GY[16]))
            elif adx <= hw_in:
                if y < 21:
                    if adx >= hw_in - 1.2:
                        c = GY[7]
                    else:
                        td = math.hypot(x - pcx, y - 16.5)
                        ang_t = int((math.degrees(math.atan2(y - 16.5, x - pcx)) + 360.0) // 25.0)
                        if td <= 3.0:
                            c = GD[1] if td <= 1.8 else GD[0]
                        elif td <= 7.5 and ang_t % 2 == 0:
                            c = GD[0] if x < pcx else TC[21]
                        else:
                            c = TL[1] if td <= 5.8 else (BL[6] if x < pcx else BL[4])
                    B2.put(px_cp, 64, 48, x, y, c)
                elif y in (21, 22):
                    B2.put(px_cp, 64, 48, x, y, GY[25] if y == 21 else GY[10])
                else:
                    # Heavy Sanctuary Oak & Gilded-Bronze Double Doors (`x=16..47, y=23..43`)
                    if x in (16, 47) or y == 23:
                        c = TC[3]
                    elif x in (31, 32):
                        c = GD[1] if x == 31 else TC[5]
                    elif y in (27, 35, 40) and 18 <= x <= 45:
                        c = GD[1] if x in (20, 27, 36, 43) else GD[0]
                    elif x in (26, 37) and 30 <= y <= 32:
                        c = GD[1]  # sanctuary sun-ring knockers
                    else:
                        c = TC[16] if ((x % 3 == 0) and x < 31) else (TC[13] if x < 31 else (TC[11] if x % 3 == 0 else TC[8]))
                    B2.put(px_cp, 64, 48, x, y, c)

    # Grounded Outer Buttress Plinths (`x=0..7` & `x=56..63`) + Sunlit White-Marble Landing (`x=8..55, y=44..47`, L > 190 -> C6-safe!)
    B2._paint_dark_ground_plinth(px_cp, 64, 48, 0, 7)
    B2._paint_dark_ground_plinth(px_cp, 64, 48, 56, 63)
    for y_m in range(44, 48):
        for x_m in range(8, 56):
            if 26 <= x_m <= 37:
                c_m = GD[1] if x_m in (26, 37) else (RD[14] if y_m in (44, 45) else RD[11])
            else:
                c_m = GY[25] if y_m == 44 else (PL[12] if y_m == 45 else (PL[10] if y_m == 46 else GY[22]))
            B2.put(px_cp, 64, 48, x_m, y_m, c_m)

    out.append((
        {"id": "rs_portal_cathedral_sun", "name": "왕성 성광 대성당 2층고 황금태양 대문", "role": "grand_portal", "w": 4, "h": 3},
        im_cp,
    ))

    # -----------------------------------------------------------------------
    # 5. rs_stair_cathedral_sun_4w (4x1 = 64x16, terrace_stair, grounded=True — C6!)
    #    Overbite White-Marble 4-Step Cathedral Stair + Royal Crimson-Gold Runner!
    # -----------------------------------------------------------------------
    im_cs = B2.new_canvas(4, 1)  # 64x16
    px_cs = im_cs.load()
    for y in range(16):
        sy = y % 4
        flare = y // 6
        xl_c, xr_c = 3 - flare, 60 + flare
        for x in range(xl_c, xr_c + 1):
            if x <= 10 or x >= 53:
                is_l = x <= 10
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = GY[5]
                elif y == 13:
                    c = GY[9]
                elif y <= 2:
                    c = GY[25] if is_l else GY[22]
                else:
                    c = PL[12] if is_l else GY[18]
            elif 26 <= x <= 37:
                # Ceremonial crimson-and-gold cathedral sanctuary carpet runner
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = RD[1]
                elif x in (26, 37):
                    c = GD[1] if sy == 0 else TC[20]
                else:
                    c = RD[14] if sy == 0 else (RD[12] if sy in (1, 2) else RD[8])
            else:
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = GY[6]
                elif sy == 0:
                    c = GY[25]
                elif sy in (1, 2):
                    c = PL[12] if x < 32 else GY[23]
                else:
                    c = PL[5] if x < 32 else GY[15]
            B2.put(px_cs, 64, 16, x, y, c)

    # Golden sun-orb newel finials on lower cheek pedestals
    for nx in (5, 56):
        B2.rect(px_cs, 64, 16, nx, 6, nx + 2, 8, GD[1])
        B2.hline(px_cs, 64, 16, nx, nx + 2, 9, TC[18])

    out.append((
        {
            "id": "rs_stair_cathedral_sun_4w",
            "name": "왕성 성광 대성당 백대리석·진홍주단 4단 계단",
            "role": "terrace_stair",
            "w": 4,
            "h": 1,
            "grounded": True,
        },
        im_cs,
    ))

    return out


# ===========================================================================
# 2. Archmage Arcane Observatory Spire Parts (`rs_rotunda_arcane_dome_4w`,
#    `rs_tower_arcane_gallery_4w`, `rs_tower_arcane_shaft_4w`, `rs_win_arcane_arch`,
#    `rs_portal_arcane_sanctum`, `rs_balustrade_crystal_4w`)
# ===========================================================================


def build_arcane_spire_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 6. rs_rotunda_arcane_dome_4w (4x4 = 64x64, tower_top, projection="radial_34")
    #    62px (`R_dome=30.5`, `B_dome=15.0px`, `y_eq=22 -> y_eave=37`, `eave_sag=15px >= 13px`)
    #    Cyan-Teal & Indigo Ribbed Celestial Observatory Dome overhanging 50px (`x=7..56`,
    #    `62 - 50 = 12px >= 8px` P7 overhang!) Cylindrical Astronomical Drum!
    # -----------------------------------------------------------------------
    im_ad = B2.new_canvas(4, 4)  # 64x64
    w, h = im_ad.size
    px_ad = im_ad.load()
    cx = 31.5

    # 1. Lower 50px Cylindrical Cream-Ashlar Astronomical Drum (`x=7..56`, exact `B2._draw_cylinder_drum_segment`!)
    R_drum = 24.5
    B_drum = 11.5
    B2._draw_cylinder_drum_segment(
        px_ad, w, h, y_start=26, y_end=63, cx=cx, R=R_drum, B_sag=B_drum, top_cornice=False, seed=401
    )

    # 4 Foreshortened Glowing Cyan-Rune Observatory Windows curving along `+11.5px` `◡` drum!
    for wx_c, whw in ((15.0, 2.2), (25.5, 3.0), (37.5, 3.0), (48.0, 2.2)):
        for x in range(int(wx_c - whw - 1), int(wx_c + whw + 2)):
            adx = abs(x - wx_c)
            if adx > whw + 0.5:
                continue
            sag_w = B_drum * math.sqrt(max(0.0, 1.0 - ((x - cx) / R_drum) ** 2))
            wy0 = int(round(39.0 + sag_w))
            wy1 = min(61, int(round(48.5 + sag_w)))
            for y in range(wy0, wy1 + 1):
                if adx >= whw - 0.4:
                    c = GY[25] if x < wx_c else GY[12]
                elif y in (wy0 + 1, wy0 + 2) and adx <= 1.0:
                    c = GD[1]
                elif y == wy0 + 5:
                    c = GD[0]
                else:
                    c = TL[1] if (x <= wx_c and (x + y) % 2 == 0) else (BL[7] if y == wy0 + 3 else (BL[6] if x < wx_c else BL[4]))
                B2.put(px_ad, w, h, x, y, c)

    # 2. Overhanging 62px 3/4 Ribbed Indigo & Arcane-Teal Celestial Dome (`R_dome=30.5`, `B_dome=15.0`, `y_eq=22.0 -> y_eave=37.0`)
    R_dome = 30.5
    B_dome = 15.0
    for y in range(6, 38):
        for x in range(1, 63):
            dx = x - cx
            nx = dx / R_dome
            if abs(nx) > 1.0:
                continue
            rad = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_eave = 22.0 + B_dome * rad
            y_cap = 22.0 - 15.5 * rad
            if not (y_cap <= y <= y_eave):
                continue
            t_lat = (y - y_cap) / max(1.0, y_eave - y_cap)
            u = (nx + 1.0) * 0.5
            sin_lat = math.sin(max(0.08, min(1.0, t_lat) * (math.pi * 0.5)))
            r_lat = R_dome * sin_lat
            is_rib = any(abs(dx - r_lat * math.sin(rl)) <= 0.85 for rl in (-1.12, -0.56, 0.0, 0.56, 1.12))

            # Brass Astronomical Telescope Shutter & Glowing Cyan Starlight Lens (`x=27..35, y=13..28`)
            if 0.25 <= t_lat <= 0.78 and abs(dx + 2.5) <= 3.2:
                if abs(dx + 2.5) >= 2.2:
                    c = GD[1] if dx < -2.5 else TC[18]
                elif 0.42 <= t_lat <= 0.62:
                    c = GY[25] if (abs(dx + 2.5) < 0.9 and t_lat < 0.52) else TL[1]
                else:
                    c = BL[1]
            elif y >= y_eave - 1.3:
                # Pure blue/teal-dominant 3/4 eave lip so P7 `blue_dom` measures exact +15px sag!
                c = TL[1] if u < 0.30 else (BL[6] if u < 0.62 else (BL[4] if u < 0.84 else BL[1]))
            elif abs(nx) > 0.94:
                c = BL[6] if u < 0.4 else BL[1]
            elif is_rib:
                c = GD[1] if (u < 0.36 and t_lat < 0.45) else (GD[0] if u < 0.52 else TC[16])
            else:
                ring_y = int(round(t_lat * 18.0))
                if (ring_y % 4 == 1) and ((x + ring_y) % 5 == 0) and u < 0.68:
                    c = TL[1]  # shimmering cyan-teal arcane dome scales!
                else:
                    tone = 1 if u < 0.38 else (0 if u < 0.70 else -1)
                    c = B2.slate_scale_pixel(x, ring_y, tone=tone, seed=409)
            B2.put(px_ad, w, h, x, y, c)

    # 3. Levitating Arcane Cyan Crystal & Golden Astrolabe Ring Finial (`y=0..7, cx=31.5`)
    for y in range(1, 7):
        for x in range(27, 37):
            d = math.hypot(x - 31.5, y - 3.5)
            if 2.4 <= d <= 3.6:
                B2.put(px_ad, w, h, x, y, GD[1] if x <= 31 else GD[0])
            elif d <= 1.6:
                B2.put(px_ad, w, h, x, y, GY[25] if (x == 31 and y == 3) else TL[1])
    B2.put(px_ad, w, h, 31, 0, GD[1])
    B2.put(px_ad, w, h, 32, 0, TL[1])
    B2.hline(px_ad, w, h, 28, 35, 7, TC[21])

    out.append((
        {
            "id": "rs_rotunda_arcane_dome_4w",
            "name": "대마도사 비전 천문탑 3/4 청록·남색 천문돔 상부",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "radial_34",
            "minEllipseSagPx": 13,
            "minEllipseRatio": 0.42,
        },
        im_ad,
    ))

    # -----------------------------------------------------------------------
    # 7. rs_tower_arcane_gallery_4w (4x1 = 64x16, tower_shaft)
    #    3/4 Cylindrical Astrolabe & Glowing Cyan Rune Frieze Collar (`x=7..56`, exact `R=24.5, B_sag=11.5`!)
    # -----------------------------------------------------------------------
    im_ag = B2.new_canvas(4, 1)  # 64x16
    px_ag = im_ag.load()
    B2._draw_cylinder_drum_segment(
        px_ag, 64, 16, y_start=0, y_end=15, cx=31.5, R=24.5, B_sag=11.5, top_cornice=True, seed=419
    )
    for x in range(8, 56):
        nx = (x - 31.5) / 24.5
        sag = 8.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
        u = (x - 7) / 49.0
        ry0 = int(round(3.0 + sag))
        for dy_r in range(4):
            yy = ry0 + dy_r
            if 0 <= yy < 16:
                if dy_r in (0, 3):
                    c = GD[1] if u < 0.45 else (GD[0] if u < 0.72 else TC[16])
                else:
                    is_rune = ((x - 8) % 5 in (1, 2))
                    c = (GY[25] if (is_rune and dy_r == 1 and u < 0.4) else TL[1]) if is_rune else (BL[5] if u < 0.55 else BL[1])
                B2.put(px_ag, 64, 16, x, yy, c)

    out.append((
        {"id": "rs_tower_arcane_gallery_4w", "name": "대마도사 천문탑 비전 룬 프리즈 탑신", "role": "tower_shaft", "w": 4, "h": 1},
        im_ag,
    ))

    # -----------------------------------------------------------------------
    # 8. rs_tower_arcane_shaft_4w (4x2 = 64x32, tower_shaft)
    #    3/4 Cylindrical Cream-Ashlar Drum (`x=7..56`, exact `B2._draw_cylinder_drum_segment`!) + Curved Arcane Lancets!
    # -----------------------------------------------------------------------
    im_as = B2.new_canvas(4, 2)  # 64x32
    px_as = im_as.load()
    B2._draw_cylinder_drum_segment(
        px_as, 64, 32, y_start=0, y_end=31, cx=31.5, R=24.5, B_sag=11.5, top_cornice=True, seed=421
    )

    # 3 Curved Foreshortened Arcane Cyan-Gold Rune Lancet Windows (`x_centers = 17.0, 31.5, 46.0`)
    for wcx, whw in ((17.0, 2.8), (31.5, 3.8), (46.0, 2.8)):
        for x in range(int(wcx - whw - 1), int(wcx + whw + 2)):
            adx = abs(x - wcx)
            if adx > whw + 1.0:
                continue
            sag_x = 11.5 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))
            wy0 = int(round(5.0 + sag_x))
            wy1 = min(29, int(round(17.5 + sag_x)))
            for y in range(max(3, wy0 - 2), min(31, wy1 + 2)):
                if y < wy0:
                    d_a = math.hypot((x - wcx) * 1.15, wy0 - y)
                    if d_a <= whw - 0.3:
                        B2.put(px_as, 64, 32, x, y, GD[1] if d_a <= 1.3 else TL[1])
                    elif d_a <= whw + 0.9:
                        B2.put(px_as, 64, 32, x, y, GY[25] if x < wcx else GY[14])
                elif y <= wy1:
                    if adx > whw - 0.3:
                        B2.put(px_as, 64, 32, x, y, GY[25] if x < wcx else GY[14])
                    elif int(round(y - sag_x)) in (9, 14):
                        B2.put(px_as, 64, 32, x, y, GD[0] if adx <= 1.1 else BL[2])
                    else:
                        B2.put(px_as, 64, 32, x, y, TL[1] if ((x + y) % 2 == 0 and x <= wcx + 1) else (BL[7] if y == wy0 + 2 else BL[5]))
                else:
                    B2.put(px_as, 64, 32, x, y, GY[24] if y == wy1 + 1 else GY[9])

    out.append((
        {"id": "rs_tower_arcane_shaft_4w", "name": "대마도사 천문탑 3/4 원통형 비전 룬창 탑신", "role": "tower_shaft", "w": 4, "h": 2},
        im_as,
    ))

    # -----------------------------------------------------------------------
    # 9. rs_win_arcane_arch (2x2 = 32x32, window)
    #    Arcane Academy Pointed Arch Window with Glowing Cyan-Teal & Gold Sigil!
    # -----------------------------------------------------------------------
    im_wa = B2.new_canvas(2, 2)  # 32x32
    px_wa = im_wa.load()
    for y in range(2, 28):
        hw_w = (2.0 + (((y - 2) / 9.0) ** 0.72) * 9.5) if y < 11 else 11.5
        xl = max(4, int(round(15.5 - hw_w)))
        xr = min(27, int(round(15.5 + hw_w)))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                c = GY[25] if x == xl else PL[12]
            elif x in (xr - 1, xr):
                c = GY[18] if x == xr - 1 else GY[11]
            else:
                d_sig = math.hypot(x - 15.5, y - 10.0)
                if d_sig <= 1.6:
                    c = GY[25]
                elif d_sig <= 3.3:
                    c = TL[1] if (x + y) % 2 == 0 else GD[1]
                elif d_sig <= 4.3:
                    c = GD[0]
                elif y in (16, 22) or x in (15, 16):
                    c = GD[0] if (x in (15, 16) and y in (16, 22)) else BL[2]
                else:
                    # Diamond cyan-indigo mana lattice
                    c = TL[1] if (x + y) % 4 == 0 else (BL[7] if (x < 14 and y in (14, 18)) else (BL[6] if x < 16 else BL[4]))
            B2.put(px_wa, 32, 32, x, y, c)

    B2.hline(px_wa, 32, 32, 3, 28, 27, GY[25])
    B2.hline(px_wa, 32, 32, 3, 28, 28, PL[10])
    B2.hline(px_wa, 32, 32, 4, 27, 29, GY[12])
    B2.rect(px_wa, 32, 32, 14, 28, 17, 30, TL[1])
    B2.hline(px_wa, 32, 32, 14, 17, 28, GD[1])

    out.append((
        {"id": "rs_win_arcane_arch", "name": "대마도사 학회 청록 비전 룬 아치창", "role": "window", "w": 2, "h": 2},
        im_wa,
    ))

    # -----------------------------------------------------------------------
    # 10. rs_portal_arcane_sanctum (4x3 = 64x48, grand_portal)
    #     Archmage Sanctum Portico + Crystal-Crowned Pilasters + Astrolabe Fanlight +
    #     Sunlit Marble Threshold (`y=44..47`, C6-safe!)
    # -----------------------------------------------------------------------
    im_ap = B2.new_canvas(4, 3)  # 64x48
    px_ap = im_ap.load()
    for y in range(48):
        for x in range(64):
            B2.put(px_ap, 64, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=431))

    # Projecting Indigo-Slate & Gold Arcane Canopy Cornice (`y=0..6`)
    B2.draw_gold_ridge_band(px_ap, 64, 48, 2, 61, 0, seed=433)
    for y in range(3, 6):
        for x in range(1, 63):
            B2.put(px_ap, 64, 48, x, y, TL[1] if (y == 4 and x % 8 in (3, 4)) else B2.slate_scale_pixel(x, y, tone=0, seed=433))
    B2.hline(px_ap, 64, 48, 0, 63, 6, GY[25])
    B2.hline(px_ap, 64, 48, 0, 63, 7, PL[10])
    B2.hline(px_ap, 64, 48, 1, 62, 8, GY[8])

    # Twin Cylindrical Limestone Columns (`col_x = 3, 55`) + Glowing Cyan Mana Sconces (`x=11, 50`)
    B2._draw_cylindrical_column(px_ap, 64, 48, 3, 9, 43)
    B2._draw_cylindrical_column(px_ap, 64, 48, 55, 9, 43)
    for sx_c in (11, 50):
        B2.rect(px_ap, 64, 48, sx_c, 16, sx_c + 2, 20, TL[1])
        B2.put(px_ap, 64, 48, sx_c + 1, 15, GY[25])
        B2.hline(px_ap, 64, 48, sx_c, sx_c + 2, 21, GD[1])

    # Brass Astrolabe Signboard Plaque (`dx=3, dy=1` -> `x=48..54, y=24..32`)
    B2.rect(px_ap, 64, 48, 48, 24, 54, 32, TC[12])
    B2.rect(px_ap, 64, 48, 49, 25, 53, 31, BL[4])
    B2.rect(px_ap, 64, 48, 50, 27, 52, 29, TL[1])
    B2.put(px_ap, 64, 48, 51, 26, GD[1])
    B2.put(px_ap, 64, 48, 51, 30, GD[1])

    # Central Pointed Arcane Portal Arch & Rune-Inlaid Walnut Double Doors (`x=15..48, y=10..43`)
    acx = 31.5
    for y in range(10, 44):
        hw_a = (3.0 + (((y - 10) / 12.0) ** 0.75) * 13.5) if y < 22 else 16.5
        for x in range(13, 51):
            adx = abs(x - acx)
            if hw_a < adx <= hw_a + 2.0:
                B2.put(px_ap, 64, 48, x, y, GY[25] if x < acx else GY[18])
            elif adx <= hw_a:
                if y < 22:
                    r_orb = math.hypot(x - acx, (21 - y) * 1.15)
                    if r_orb <= 2.4:
                        c = GY[25] if r_orb <= 1.2 else TL[1]
                    elif abs(r_orb - 5.2) <= 0.9 or abs(r_orb - 9.5) <= 0.9:
                        c = GD[1] if x < acx else GD[0]
                    else:
                        c = TL[1] if (x + y) % 4 == 0 else (BL[6] if x < acx else BL[4])
                    B2.put(px_ap, 64, 48, x, y, c)
                elif y in (22, 23):
                    B2.put(px_ap, 64, 48, x, y, GD[0] if y == 22 else GY[9])
                else:
                    if x in (15, 48) or y == 24:
                        c = BL[1]
                    elif x in (31, 32):
                        c = TL[1] if (29 <= y <= 35) else (GD[1] if x == 31 else TC[6])
                    elif (22 <= x <= 26 or 37 <= x <= 41) and (28 <= y <= 38):
                        on_diam = abs(x - (24 if x < 31 else 39)) + abs(y - 33) in (3, 4)
                        c = TL[1] if on_diam else BL[4]
                    else:
                        c = TC[14] if x < 31 else TC[10]
                    B2.put(px_ap, 64, 48, x, y, c)

    # Outer Plinths (`x=0..6`, `x=57..63`) + Sunlit Marble Threshold (`x=7..56, y=44..47`, L > 185 -> C6-safe!)
    B2._paint_dark_ground_plinth(px_ap, 64, 48, 0, 6)
    B2._paint_dark_ground_plinth(px_ap, 64, 48, 57, 63)
    for y_m in range(44, 48):
        for x_m in range(7, 57):
            c_m = GY[25] if y_m == 44 else (PL[12] if y_m == 45 else (PL[10] if y_m == 46 else GY[22]))
            B2.put(px_ap, 64, 48, x_m, y_m, c_m)

    out.append((
        {"id": "rs_portal_arcane_sanctum", "name": "대마도사 마법학회 혼천의·룬문양 현관 포털", "role": "grand_portal", "w": 4, "h": 3},
        im_ap,
    ))

    # -----------------------------------------------------------------------
    # 11. rs_balustrade_crystal_4w (4x2 = 64x32, wall_fence, grounded=True)
    #     Forecourt Limestone Terrace + 3 Levitating Cyan-Teal Mana Crystals!
    # -----------------------------------------------------------------------
    im_bc = B2.new_canvas(4, 2)  # 64x32
    px_bc = im_bc.load()
    # Paved sunlit terrace floor (`y=9..13, x=2..63`) behind front vase balustrade (`y=11..31`)
    for y in range(9, 14):
        for x in range(2, 64):
            B2.put(px_bc, 64, 32, x, y, PL[10] if (x + y) % 5 != 0 else GY[22])
    # Vase-baluster limestone retaining wall (`y=12..31, x=2..63`, grounded P8 `botLum <= 55`)
    B2.hline(px_bc, 64, 32, 2, 63, 12, GY[25])
    B2.hline(px_bc, 64, 32, 2, 63, 13, PL[12])
    for y in range(14, 19):
        for x in range(2, 64):
            m = x % 4
            c = GY[25] if m == 1 else (PL[10] if m == 2 else (GY[20] if (m == 0 and y in (16, 17)) else GY[6]))
            B2.put(px_bc, 64, 32, x, y, c)
    B2.hline(px_bc, 64, 32, 2, 63, 19, GY[25])
    B2.hline(px_bc, 64, 32, 2, 63, 20, PL[10])
    for y in range(21, 28):
        for x in range(2, 64):
            B2.put(px_bc, 64, 32, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=439))
    B2._paint_dark_ground_plinth(px_bc, 64, 32, 2, 63)

    # 3 Carved Stone Newel Piers + Golden Braziers + Levitating Luminous Cyan Crystals (`y=1..13`)!
    for pcx_i in (8, 32, 56):
        B2.rect(px_bc, 64, 32, pcx_i - 3, 10, pcx_i + 3, 20, GY[24])
        B2.vline(px_bc, 64, 32, pcx_i - 3, 10, 20, GY[25])
        B2.vline(px_bc, 64, 32, pcx_i + 3, 10, 20, GY[15])
        B2.hline(px_bc, 64, 32, pcx_i - 2, pcx_i + 2, 9, GD[1])
        B2.hline(px_bc, 64, 32, pcx_i - 1, pcx_i + 1, 10, TC[18])
        # Hovering diamond crystal (`y=1..7`, 2px air gap at `y=8`!)
        for cy_k in range(1, 8):
            hw_k = min(cy_k - 1, 7 - cy_k, 2)
            for dx_k in range(-hw_k, hw_k + 1):
                c_k = GY[25] if (dx_k <= 0 and cy_k <= 3) else (TL[1] if dx_k <= 0 else BL[6])
                B2.put(px_bc, 64, 32, pcx_i + dx_k, cy_k, c_k)
        # Subtle golden levitation sparks flanking crystal
        B2.put(px_bc, 64, 32, pcx_i - 3, 4, GD[1])
        B2.put(px_bc, 64, 32, pcx_i + 3, 4, GD[0])

    out.append((
        {
            "id": "rs_balustrade_crystal_4w",
            "name": "대마도사 부유 비전수정 석조 테라스 난간 4w",
            "role": "wall_fence",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        im_bc,
    ))

    return out


# ===========================================================================
# 3. Adventurer Grand Guildhall Parts (`rs_skybridge_guild_arch`,
#    `rs_portal_guild_crest`, `rs_arcade_quest_board`)
# ===========================================================================


def build_adventurer_guild_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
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
    # 12. rs_skybridge_guild_arch (4x3 = 64x48, skybridge, grounded=True — P6!)
    #     2F Covered Tudor-Stone Adventurer Skybridge + Guild Banners +
    #     42px (`x=11..52` >= 24px!) Open Ground Breezeway!
    # -----------------------------------------------------------------------
    cv_sb = Canvas(4, 3, pal)

    # A. Pitched Terracotta-Tile Covered Bridge Roof (`y=1..10, x=0..63`)
    cv_sb.hline(0, 63, 1, tc[22])
    cv_sb.hline(0, 63, 2, tc[15])
    for y in range(3, 10):
        cy = (y - 3) % 3
        stag = 2 if (((y - 3) // 3) % 2 == 1) else 0
        for x in range(64):
            pan = (x + stag) % 4
            if y == 9:
                col = tc[14] if pan in (1, 2) else tc[7]
            elif cy == 2:
                col = rd[6]
            elif pan == 1:
                col = tc[21] if cy == 0 else tc[18]
            elif pan == 2:
                col = rd[14] if cy == 0 else rd[11]
            else:
                col = rd[9]
            cv_sb.px(x, y, col)

    # B. 2F Half-Timber & Leaded-Glass Adventurer Gallery (`y=10..27, x=0..63`)
    B1.paint_oak_beam_h(cv_sb, 0, 63, 10, thickness=3)
    B1.paint_plaster_panel(cv_sb, 0, 13, 63, 25, seed=511, top_cast_shadow=True, left_cast_shadow=False)
    for px0 in (0, 13, 29, 32, 48, 61):
        B1.paint_oak_post_v(cv_sb, px0, 10, 27, width=3)
    B1.paint_oak_brace_diag(cv_sb, 3, 24, 11, 14, plaster_shadow=True)
    B1.paint_oak_brace_diag(cv_sb, 60, 24, 52, 14, plaster_shadow=True)

    # Twin mullioned guild bridge windows (`x=16..27` & `x=36..47`, `y=14..23`)
    for wx0 in (16, 36):
        cv_sb.rect(wx0, 14, wx0 + 11, 23, tc[7])
        cv_sb.rect(wx0 + 1, 15, wx0 + 10, 22, bl[2])
        cv_sb.vline(wx0 + 5, 14, 23, tc[13])
        cv_sb.hline(wx0 + 1, wx0 + 10, 18, tc[11])
        cv_sb.px(wx0 + 2, 16, bl[7])
        cv_sb.px(wx0 + 7, 16, gd[1])
        cv_sb.rect(wx0 + 2, 20, wx0 + 4, 21, gd[0])

    B1.paint_oak_beam_h(cv_sb, 0, 63, 26, thickness=3)

    # Central Golden Compass-Shield Medallion (`x=27..36, y=15..25`)
    for y in range(15, 26):
        hw_s = 4 if y < 22 else max(0, 25 - y)
        for x in range(31 - hw_s, 33 + hw_s):
            on_rim = (x in (31 - hw_s, 32 + hw_s)) or y == 15
            on_star = (x in (31, 32) and 17 <= y <= 23) or (y == 19 and 29 <= x <= 34)
            cv_sb.px(x, y, gd[1] if (on_rim or on_star) else (rd[13] if x <= 31 else bl[5]))

    # C. Sculpted Stone Segmental Arch, 3/4 Barrel-Vault Soffit & Grounded Granite Piers (`y=29..47`)
    #    Piers occupy `x=0..10` and `x=53..63` -> `x=11..52` (`42px >= 24px`) stays 100% transparent at `y=47`!
    B1.paint_stone_wall_1f(cv_sb, 0, 29, 10, 47, seed=517, with_plinth=True, top_shadow=True)
    B1.paint_stone_wall_1f(cv_sb, 53, 29, 63, 47, seed=519, with_plinth=True, top_shadow=True)

    for x in range(11, 53):
        nx = (x - 31.5) / 21.5
        arch_y = int(round(31.0 + 7.0 * (nx * nx)))  # 31 at crown -> 38 at springings!
        for y in range(29, min(42, arch_y + 3)):
            if y < arch_y - 2:
                # Warm stone spandrel masonry above the arch ring
                j_sp = (y == 32) or ((x + (y // 3) * 3) % 6 == 0)
                col = gy[11] if y == 29 else (gy[13] if j_sp else (gy[18] if x < 32 else gy[15]))
                cv_sb.px(x, y, col)
            elif y < arch_y:
                # Radial dressed limestone arch voussoirs + central golden keystone
                v_seg = int((x + y) // 3)
                col = (gy[24] if x < 32 else gy[20]) if v_seg % 2 == 0 else (pl[10] if x < 32 else gy[16])
                if x in (30, 31, 32, 33) and y <= 31:
                    col = gd[1] if y == 29 else gy[25]
                cv_sb.px(x, y, col)
            else:
                # 3/4 recessed dark stone vault soffit
                cv_sb.px(x, y, gy[8] if y == arch_y else (gy[5] if x < 32 else gy[3]))

    # Hanging Crimson & Royal-Blue Adventurer Guild Banners (`y=27..36`) draped IN FRONT of spandrel masonry!
    for bx0, bcol1, bcol2 in ((12, rd[14], rd[8]), (48, bl[6], bl[4])):
        cv_sb.hline(bx0 - 1, bx0 + 4, 27, gd[1])
        for by in range(28, 37):
            for dx in range(4):
                if by == 36 and dx in (1, 2):
                    continue
                on_emblem = (by in (31, 32) and dx in (1, 2))
                cv_sb.px(bx0 + dx, by, gd[1] if on_emblem else (bcol1 if dx <= 1 else bcol2))

    for px0, px1 in ((0, 10), (53, 63)):
        cv_sb.hline(px0, px1, 44, gy[16])
        cv_sb.hline(px0, px1, 45, gy[8])
        cv_sb.hline(px0, px1, 46, gy[4])
        cv_sb.hline(px0, px1, 47, gy[1])

    out.append((
        {
            "id": "rs_skybridge_guild_arch",
            "name": "모험가 대길드 2층 문장배너·석조아치 스카이브리지",
            "role": "skybridge",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_sb.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 13. rs_portal_guild_crest (4x3 = 64x48, grand_portal, grounded=True)
    #     Monumental Tudor-Stone Guildhall Portal + Crossed-Swords & Shield Crest!
    # -----------------------------------------------------------------------
    cv_gp = Canvas(4, 3, pal)
    B1.paint_plaster_panel(cv_gp, 0, 0, 63, 14, seed=521, top_cast_shadow=True, left_cast_shadow=False)
    B1.paint_stone_wall_1f(cv_gp, 0, 15, 63, 47, seed=523, quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=True)

    # Projecting Pitched Oak & Slate Guild Entrance Hood (`y=2..14, x=6..57`)
    for x in range(6, 58):
        d = abs(x - 31.5) / 26.0
        ey = 2 + int(round(d * 10))
        for y in range(ey, 15):
            if y == ey:
                cv_gp.px(x, y, tc[21] if x < 32 else tc[14])
            elif y == ey + 1:
                cv_gp.px(x, y, tc[13] if x < 32 else tc[8])
            elif y == 14:
                cv_gp.px(x, y, gy[7])
            else:
                cv_gp.px(x, y, pl[11] if x < 32 else pl[8])

    # Heroic Crossed-Swords (`╲╱` gleaming steel blades + golden crossguards & pommels) & Royal Shield Crest (`cx=31.5, cy=13.5`)!
    for i in range(-10, 10):
        # Diagonal sword 1 (`╲`: hilt top-left -> tip bottom-right) & sword 2 (`╱`: hilt top-right -> tip bottom-left)
        for ox_s in (0, 1):
            cv_gp.px(31 + i + ox_s, 13 + i, gd[1] if i <= -6 else (gy[25] if ox_s == 0 else gy[17]))
            cv_gp.px(32 - i - ox_s, 13 + i, gd[1] if i <= -6 else (gy[25] if ox_s == 0 else gy[17]))
    # Golden sword crossguards at `(-7, -7)` & `(+7, -7)`
    for gx_c, gy_c in ((23, 7), (25, 5), (40, 7), (38, 5)):
        cv_gp.px(gx_c, gy_c, gd[1])
    for y in range(8, 20):
        hw_sh = 5 if y < 15 else max(0, 19 - y)
        for x in range(31 - hw_sh, 33 + hw_sh):
            if x in (31 - hw_sh, 32 + hw_sh) or y == 8:
                col = gd[1] if x <= 31 else gd[0]
            elif (x in (31, 32) and 10 <= y <= 17) or (y == 12 and 28 <= x <= 35):
                col = gd[1]
            else:
                col = rd[13] if x <= 31 else bl[5]
            cv_gp.px(x, y, col)

    # Brass Guild Compass-Sword Signboard Plaque (`dx=3, dy=1` -> `x=49..58, y=20..29`)
    cv_gp.rect(49, 20, 58, 29, tc[8])
    cv_gp.hline(49, 58, 20, tc[17])
    cv_gp.rect(50, 21, 57, 28, bl[4])
    cv_gp.vline(53, 22, 27, gd[1])
    cv_gp.hline(51, 55, 24, gd[0])

    # Flanking Warm Brass Adventurer Lanterns (`x=8..11` & `x=52..55` at `y=31..37` on left, `x=8..11` at `y=22..28`)
    for lx0, ly0 in ((8, 23), (51, 32)):
        cv_gp.hline(lx0, lx0 + 3, ly0, gy[5])
        cv_gp.rect(lx0, ly0 + 1, lx0 + 3, ly0 + 4, gd[1])
        cv_gp.rect(lx0 + 1, ly0 + 2, lx0 + 2, ly0 + 3, gy[25])
        cv_gp.hline(lx0, lx0 + 3, ly0 + 5, tc[12])

    # Heavy Stone Archway & Iron-Studded Double Oak Guildhall Doors (`x=15..48, y=20..45`)
    for y in range(20, 46):
        hw_g = (5.0 + (((y - 20) / 8.0) ** 0.72) * 12.0) if y < 28 else 17.0
        for x in range(13, 51):
            adx = abs(x - 31.5)
            if hw_g < adx <= hw_g + 2.2:
                cv_gp.px(x, y, gy[23] if x < 32 else gy[16])
            elif adx <= hw_g:
                if y < 26:
                    cv_gp.px(x, y, gd[1] if (adx < 2.0 and y in (22, 23)) else (tl[1] if (x + y) % 3 == 0 else bl[4]))
                elif y == 26:
                    cv_gp.px(x, y, tc[16])
                else:
                    if x in (15, 48) or y == 27:
                        col = tc[4]
                    elif x in (31, 32):
                        col = tc[18] if x == 31 else tc[3]
                    elif y in (31, 38, 43) and 17 <= x <= 46:
                        col = gd[1] if (x % 4 == 0) else gy[15]
                    elif x in (27, 36) and y in (34, 35):
                        col = gd[1]
                    else:
                        col = tc[14] if ((x % 3 == 1) and x < 31) else (tc[11] if x < 31 else tc[8])
                    cv_gp.px(x, y, col)

    # Grounded dark-granite threshold & steps (`y=44..47`, `botLum <= 55`)
    cv_gp.hline(14, 49, 44, gy[22])
    cv_gp.hline(14, 49, 45, gy[15])
    cv_gp.hline(0, 63, 46, gy[5])
    cv_gp.hline(14, 49, 46, gy[9])
    cv_gp.hline(0, 63, 47, gy[1])

    out.append((
        {
            "id": "rs_portal_guild_crest",
            "name": "왕립 모험가 대길드 방패·교차검 문장 대문",
            "role": "grand_portal",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_gp.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 14. rs_arcade_quest_board (4x2 = 64x32, arcade_bay, grounded=True)
    #     1F Open Timber-and-Stone Quest Board & Cartographer Loggia!
    # -----------------------------------------------------------------------
    cv_qb = Canvas(4, 2, pal)
    B1.paint_oak_beam_h(cv_qb, 0, 63, 0, thickness=4, peg_step=8, peg_offset=3)
    # Deep warm interior loggia wall (`y=4..27`) + flagstone floor (`y=26..31`)
    cv_qb.rect(0, 4, 63, 25, gy[3])
    for y in range(26, 32):
        for x in range(64):
            cv_qb.px(x, y, gy[1] if y == 31 else (gy[4] if y == 30 else (gy[8] if (x + y) % 5 == 0 else gy[11])))

    # Left Bay (`x=7..27, y=7..24`): Grand Oak Quest & Bounty Notice Board packed with Parchment Scrolls!
    cv_qb.rect(7, 7, 27, 23, tc[15])
    cv_qb.rect(8, 8, 26, 22, tc[7])
    # Pinned parchment quest notices + crimson wax seals + golden S-rank crown notice!
    notices = (
        (9, 9, 13, 14, pl[12], rd[2]),
        (15, 9, 20, 15, gd[1], rd[14]),   # Golden S-Rank Royal Dragon Bounty!
        (22, 10, 25, 14, gy[24], bl[6]),
        (10, 16, 14, 21, pl[11], rd[2]),
        (16, 17, 20, 21, gy[25], gr[2]),
        (22, 16, 25, 20, pl[10], rd[14]),
    )
    for nx0, ny0, nx1, ny1, pcol, scol in notices:
        cv_qb.rect(nx0, ny0, nx1, ny1, pcol)
        cv_qb.px((nx0 + nx1) // 2, ny0, gd[0])       # brass pin
        cv_qb.px(nx1 - 1, ny1 - 1, scol)             # crimson/royal wax seal

    # Right Bay (`x=36..56`): 3/4 Oak Cartography Table + Unrolled Map + Golden Terrestrial Globe!
    cv_qb.rect(36, 18, 49, 21, tc[18])
    cv_qb.hline(36, 49, 18, tc[22])
    cv_qb.rect(38, 18, 46, 20, pl[12])               # unrolled parchment world map
    cv_qb.px(40, 19, gr[3])
    cv_qb.px(43, 19, bl[6])
    cv_qb.px(44, 19, rd[2])
    cv_qb.vline(37, 22, 27, tc[10])
    cv_qb.vline(48, 22, 27, tc[8])
    # Brass-ringed celestial/world globe (`x=51..56, y=14..26`)
    for gy_g in range(15, 21):
        for gx_g in range(51, 57):
            if math.hypot(gx_g - 53.5, gy_g - 17.5) <= 2.7:
                cv_qb.px(gx_g, gy_g, gr[4] if (gx_g + gy_g) % 3 == 0 else (tl[1] if gx_g <= 53 else bl[5]))
    cv_qb.vline(53, 21, 26, gd[0])
    cv_qb.hline(51, 55, 26, tc[16])

    # Foreground Sturdy 3D Oak Columns + Knee-Braces + Grounded Stone Plinths (`x=1, 29, 58`)
    B1.paint_oak_post_v(cv_qb, 1, 4, 25, width=5)
    B1.paint_oak_post_v(cv_qb, 29, 4, 25, width=6)
    B1.paint_oak_post_v(cv_qb, 58, 4, 25, width=5)
    B1.paint_knee_brace(cv_qb, 6, 8, +1, span=4)
    B1.paint_knee_brace(cv_qb, 28, 8, -1, span=4)
    B1.paint_knee_brace(cv_qb, 35, 8, +1, span=4)
    B1.paint_knee_brace(cv_qb, 57, 8, -1, span=4)
    B1.paint_stone_column_plinth(cv_qb, 1, 5, 26, 31, flare_left=1, flare_right=1)
    B1.paint_stone_column_plinth(cv_qb, 29, 6, 26, 31, flare_left=1, flare_right=1)
    B1.paint_stone_column_plinth(cv_qb, 58, 5, 26, 31, flare_left=1, flare_right=1)

    out.append((
        {
            "id": "rs_arcade_quest_board",
            "name": "모험가 대길드 1층 의뢰 게시판·지도실 회랑",
            "role": "arcade_bay",
            "w": 4,
            "h": 2,
            "grounded": True,
        },
        cv_qb.to_image(),
    ))

    return out


# ===========================================================================
# 4. Royal Paladin Sanctified Cloister Parts (`rs_crown_paladin_cupola_3w`,
#    `rs_shrine_paladin_font_5w`, `rs_col_paladin_pier`, `rs_gable_paladin_wing_4w`,
#    `rs_piloti_paladin_walk_2w`, `rs_portal_paladin_gate_3w`)
# ===========================================================================


def build_paladin_cloister_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GR, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GR, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 15. rs_crown_paladin_cupola_3w (3x3 = 48x48, crown, projection="pavilion_34")
    #     Centered (`3w` on `15w`!) 44px (`x=2..45`, `y=5..25`, `13px >= 12px` side eaves)
    #     Indigo-Slate & Gold Reliquary Cupola overhanging 32px (`x=8..39`, `y=28..42`,
    #     `44 - 32 = 12px >= 8px` P7 overhang!) Limestone Lantern!
    # -----------------------------------------------------------------------
    im_pc = B2.new_canvas(3, 3)  # 48x48
    w, h = im_pc.size
    px_pc = im_pc.load()

    # Golden Winged Paladin Sword-Cross Finial (`y=0..4, cx=23.5`)
    B2.vline(px_pc, w, h, 23, 0, 4, GD[1])
    B2.vline(px_pc, w, h, 24, 0, 4, GD[0])
    B2.hline(px_pc, w, h, 20, 27, 2, GD[1])
    B2.put(px_pc, w, h, 20, 1, GD[0])
    B2.put(px_pc, w, h, 27, 1, GD[0])

    # 44px 3/4 4-Slope Indigo-Slate & Gold Pavilion Roof (`x=2..45`, `y=5..25`, `13px` vertical side eaves `y=13..25`!)
    for y in range(5, 26):
        if y < 13:
            hw = 1.5 + ((y - 5) / 8.0) * 20.0
            xa, xb = max(2, int(round(23.5 - hw))), min(45, int(round(23.5 + hw)))
        else:
            xa, xb = 2, 45
        fh_hw = 1.0 + ((y - 5) / 20.0) * 20.5
        f_lx, f_rx = 23.5 - fh_hw, 23.5 + fh_hw
        cy_s = (y - 5) % 4
        for x in range(xa, xb + 1):
            if y == 25:
                c = BL[1] if x > 33 else BL[5]
            elif abs(x - f_lx) <= 0.9:
                c = GD[1] if cy_s == 0 else TC[21]
            elif abs(x - f_rx) <= 0.9:
                c = GD[0] if cy_s == 0 else TC[16]
            elif x < f_lx:
                c = (BL[1] if y >= 13 else BL[6]) if x == xa else (BL[6] if cy_s != 3 else BL[4])
            elif x > f_rx:
                c = BL[1] if (x == xb or cy_s == 3) else BL[3]
            else:
                c = BL[7] if (x == 19 and y in (12, 20)) else B2.slate_scale_pixel(x, y - 5, tone=0, seed=601)
            B2.put(px_pc, w, h, x, y, c)

    # Moulded Cornice (`x=6..41, y=26..27`) & 32px Limestone Reliquary Lantern (`x=8..39, y=28..42`)
    B2.hline(px_pc, w, h, 6, 41, 26, GY[25])
    B2.hline(px_pc, w, h, 7, 40, 27, GY[11])
    for y in range(28, 43):
        for x in range(8, 40):
            if x in (8, 9):
                c = GY[25] if x == 8 else PL[12]
            elif x in (38, 39):
                c = GY[12] if x == 38 else GY[7]
            elif 31 <= y <= 39 and (13 <= x <= 18 or 29 <= x <= 34):
                c = GD[1] if (y == 32 and x in (15, 31)) else (TL[1] if y < 36 else BL[5])
            elif 31 <= y <= 39 and 22 <= x <= 25:
                c = GD[1] if x in (23, 24) else PL[10]
            else:
                c = PL[10] if x < 26 else GY[19]
            B2.put(px_pc, w, h, x, y, c)
    B2.hline(px_pc, w, h, 7, 40, 42, GY[24])
    B2.hline(px_pc, w, h, 6, 41, 43, TC[20])
    B2.hline(px_pc, w, h, 6, 41, 44, TC[12])

    out.append((
        {
            "id": "rs_crown_paladin_cupola_3w",
            "name": "성기사단 축성 수도원 황금검십자 성유물 큐폴라 3w",
            "role": "crown",
            "w": 3,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 12,
        },
        im_pc,
    ))

    # -----------------------------------------------------------------------
    # 16. rs_shrine_paladin_font_5w (5x3 = 80x48, canopy_portal, grounded=True — P5+P8!)
    #     North Courtyard Sanctified Chapterhouse Shrine & Blessed Holy-Water Font (`성수대`)!
    # -----------------------------------------------------------------------
    im_sf = B2.new_canvas(5, 3)  # 80x48
    px_sf = im_sf.load()
    for y in range(48):
        for x in range(80):
            B2.put(px_sf, 80, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=607))

    # Classical dentil cornice (`y=0..4`) + Grounded dark-granite stylobate (`y=44..47`, P8 `botLum <= 55`)
    B2.hline(px_sf, 80, 48, 0, 79, 0, GY[25])
    B2.hline(px_sf, 80, 48, 0, 79, 1, PL[12])
    for x in range(80):
        B2.put(px_sf, 80, 48, x, 2, GD[0] if x % 6 in (2, 3) else GY[22])
    B2.hline(px_sf, 80, 48, 0, 79, 3, GY[10])
    B2._paint_dark_ground_plinth(px_sf, 80, 48, 0, 79)

    # Flanking Stained-Glass Paladin Lancet Windows (`x=6..19` & `x=60..73`, `y=8..33`)
    for lx0 in (6, 60):
        lcx = lx0 + 6.5
        for y in range(8, 34):
            hw_l = (2.0 + (((y - 8) / 7.0) ** 0.75) * 4.5) if y < 15 else 6.5
            for x in range(lx0, lx0 + 14):
                adx = abs(x - lcx)
                if hw_l < adx <= hw_l + 1.2:
                    B2.put(px_sf, 80, 48, x, y, GY[25] if x < lcx else GY[16])
                elif adx <= hw_l:
                    if y <= 13 and adx <= 1.2:
                        c = GD[1]
                    elif y in (19, 26):
                        c = GY[9]
                    else:
                        c = TL[1] if (x + y) % 3 == 0 else (BL[6] if x < lcx else BL[4])
                    B2.put(px_sf, 80, 48, x, y, c)
        B2.hline(px_sf, 80, 48, lx0 - 1, lx0 + 14, 34, GY[25])
        B2.hline(px_sf, 80, 48, lx0, lx0 + 13, 35, GY[14])

    # Central Vaulted Paladin Reliquary Niche (`x=25..54, y=6..42`) with Golden Sun-Sword Relief
    for y in range(6, 43):
        hw_n = (3.5 + (((y - 6) / 10.0) ** 0.75) * 11.0) if y < 16 else 14.5
        for x in range(23, 57):
            adx = abs(x - 39.5)
            if hw_n < adx <= hw_n + 2.0:
                B2.put(px_sf, 80, 48, x, y, GY[25] if x < 40 else GY[18])
            elif adx <= hw_n:
                B2.put(px_sf, 80, 48, x, y, BL[4] if y < 22 else BL[1])
    # Golden Paladin Sun-Sword Relief inside Sanctuary Arch (`cx=39.5, y=10..27`)
    B2.vline(px_sf, 80, 48, 39, 10, 26, GD[1])
    B2.vline(px_sf, 80, 48, 40, 10, 26, GD[0])
    B2.hline(px_sf, 80, 48, 35, 44, 15, GD[1])
    B2.hline(px_sf, 80, 48, 36, 43, 16, TC[21])

    # Sculpted 3/4 Octagonal White-Marble Sacred Holy-Water Font (`성수대`, `x=24..55, y=28..45`)!
    for y in range(28, 46):
        for x in range(24, 56):
            dx_f = (x - 39.5) / 15.0
            dy_f = (y - 33.5) / 5.2
            r_f = math.hypot(dx_f, dy_f)
            if r_f <= 0.78:
                # Shimmering blessed cyan-sapphire holy water + central golden chalice jet!
                if abs(x - 39.5) <= 1.5 and 27 <= y <= 34:
                    c = GY[25] if y <= 29 else GD[1]
                else:
                    rip = abs(r_f - 0.48) <= 0.10
                    c = GY[25] if rip else (TL[1] if y < 34 else BL[7])
                B2.put(px_sf, 80, 48, x, y, c)
            elif r_f <= 1.02:
                # Moulded white-marble 3/4 basin rim
                B2.put(px_sf, 80, 48, x, y, GY[25] if (x < 40 and y < 34) else (PL[12] if x < 44 else GY[19]))
            elif 36 <= y <= 44 and abs(x - 39.5) <= 12.5:
                # Fluted marble basin pedestal resting on stylobate
                c = GY[25] if x < 33 else (PL[10] if (x % 3 != 0 and x < 45) else GY[16])
                B2.put(px_sf, 80, 48, x, y, c)

    out.append((
        {
            "id": "rs_shrine_paladin_font_5w",
            "name": "성기사단 북측 성소 성유물감실·축성 성수대 포털 5w",
            "role": "canopy_portal",
            "w": 5,
            "h": 3,
            "grounded": True,
        },
        im_sf,
    ))

    # -----------------------------------------------------------------------
    # 17. rs_col_paladin_pier (1x3 = 16x48, porch_column, minShaftPx=42 — P10+C5!)
    #     Unbroken 44px (`y=0..43`) Fluted White-Marble & Gold-Ringed Paladin Column!
    # -----------------------------------------------------------------------
    im_col = B2.new_canvas(1, 3)  # 16x48
    px_col = im_col.load()
    B2._draw_cylindrical_column(px_col, 16, 48, 5, 0, 43)
    # Golden Paladin collar rings at `y=14` and `y=29` (keeping `x=5..10, y=0..43` 100% unbroken!)
    for ry_g in (14, 29):
        B2.hline(px_col, 16, 48, 5, 10, ry_g, GD[1])
        B2.put(px_col, 16, 48, 9, ry_g, GD[0])
        B2.put(px_col, 16, 48, 10, ry_g, TC[18])

    out.append((
        {
            "id": "rs_col_paladin_pier",
            "name": "성기사단 회랑 황금테 백대리석 통기둥 3h",
            "role": "porch_column",
            "w": 1,
            "h": 3,
            "minShaftPx": 42,
        },
        im_col,
    ))

    # -----------------------------------------------------------------------
    # 18. rs_gable_paladin_wing_4w (4x2 = 64x32, gable_front)
    #     Cloister Wing Indigo-Slate Gable Front + Carved Paladin Cross Escutcheon!
    # -----------------------------------------------------------------------
    im_gw = B2.build_sl_gable_front_4w().copy()
    px_gw = im_gw.load()
    # Replace central rose relief with Paladin White-Gold Heater Shield & Winged Cross (`cx=31.5, cy=18`)
    for y in range(11, 26):
        hw_p = 6 if y < 19 else max(0, 25 - y)
        for x in range(31 - hw_p, 33 + hw_p):
            on_b = (x in (31 - hw_p, 32 + hw_p)) or y == 11
            on_cr = (x in (31, 32) and 13 <= y <= 23) or (y in (15, 16) and 27 <= x <= 36)
            B2.put(px_gw, 64, 32, x, y, GD[1] if (on_b or on_cr) else (BL[6] if x <= 31 else BL[4]))

    out.append((
        {"id": "rs_gable_paladin_wing_4w", "name": "성기사단 수도원 황금십자 방패 박공 4w", "role": "gable_front", "w": 4, "h": 2},
        im_gw,
    ))

    # -----------------------------------------------------------------------
    # 19. rs_piloti_paladin_walk_2w (2x2 = 32x32, piloti_bay, grounded=True — P6!)
    #     Single-Arch (`32px`) Vaulted Cloister Walk (`bot_trans = 24px >= 16px`!)
    #     fusing 0px-step with `sl_band_cloister_eave` & `rs_portal_paladin_gate_3w`!
    # -----------------------------------------------------------------------
    im_pw = B2.new_canvas(2, 2)  # 32x32
    px_pw = im_pw.load()
    for y in range(0, 4):
        for x in range(32):
            B2.put(px_pw, 32, 32, x, y, B2.slate_scale_pixel(x, y + 8, tone=0, seed=61))
    for x in range(32):
        B2.put(px_pw, 32, 32, x, 4, BL[6] if x % 4 != 3 else BL[5])
        B2.put(px_pw, 32, 32, x, 5, BL[2] if x % 6 == 0 else BL[1])
        B2.put(px_pw, 32, 32, x, 6, GY[25] if x % 8 != 5 else GY[24])
        B2.put(px_pw, 32, 32, x, 7, PL[10] if (x % 4) in (0, 1, 2) else GY[14])
        B2.put(px_pw, 32, 32, x, 8, GY[12])
    for y in range(9, 16):
        for x in range(32):
            B2.put(px_pw, 32, 32, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=613))
    B2._carve_vaulted_cloister_arch(px_pw, 32, 32, acx=15.5, y_top_wall=9, y_spring=15, rx_open=12.4, ry_open=5.6)
    B2._paint_cloister_half_pier_left_edge(px_pw, 32, 32, y_spring=15)
    B2._paint_cloister_half_pier_right_edge(px_pw, 32, 32, y_spring=15)
    # Golden keystone cross on cloister arch crown (`x=15..16, y=9..10`)
    B2.rect(px_pw, 32, 32, 15, 9, 16, 10, GD[1])

    out.append((
        {
            "id": "rs_piloti_paladin_walk_2w",
            "name": "성기사단 1층 개방 아치 열주 회랑 2w",
            "role": "piloti_bay",
            "w": 2,
            "h": 2,
            "grounded": True,
        },
        im_pw,
    ))

    # -----------------------------------------------------------------------
    # 20. rs_portal_paladin_gate_3w (3x3 = 48x48, portal, grounded=True — P5+P8+C3!)
    #     Centered (`x=6..8` on `15w`) South Sanctified Cloister Gatehouse!
    # -----------------------------------------------------------------------
    im_pg = B2.new_canvas(3, 3)  # 48x48
    px_pg = im_pg.load()
    for x in range(48):
        d = abs(x + 0.5 - 24.0) / 24.0
        e = 3 + int(round(d * 17))  # apex y=3 -> eaves y=20 above entablature y=22..24!
        r_top = max(1, e - 5)
        for y in range(r_top, e):
            c = (GD[1] if x == 23 else TC[18]) if (x in (23, 24) and y <= r_top + 1) else B2.slate_scale_pixel(x, y, tone=(1 if x < 24 else -1), seed=619)
            B2.put(px_pg, 48, 48, x, y, c)
        for y in range(e, 22):
            c = (GY[25] if x < 24 else GY[24]) if y == e else ((PL[12] if x < 24 else PL[10]) if y == e + 1 else ((PL[4] if x < 24 else GY[12]) if y == e + 2 else B2.ashlar_wall_pixel(x, y, shade=(1 if x < 24 else 0), seed=619)))
            B2.put(px_pg, 48, 48, x, y, c)

    # Golden Cross Finial (`y=0..2, cx=23.5`) + Paladin Heraldic Shield (`cx=23, cy=15`)
    B2.hline(px_pg, 48, 48, 22, 25, 1, GD[1])
    B2.rect(px_pg, 48, 48, 23, 0, 24, 2, GD[1])
    B2._draw_heraldic_shield(px_pg, 48, 48, 23, 15)

    # Seamless Cloister Entablature (`y=22..24`) & Spandrel Wall (`y=25..31`)
    for x in range(48):
        B2.put(px_pg, 48, 48, x, 22, GY[25] if x % 8 != 5 else GY[24])
        B2.put(px_pg, 48, 48, x, 23, PL[10] if (x % 4) in (0, 1, 2) else GY[14])
        B2.put(px_pg, 48, 48, x, 24, GY[12])
    for y in range(25, 48):
        for x in range(48):
            if x <= 10 or x >= 37:
                B2.put(px_pg, 48, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=(1 if x <= 10 else -1), seed=619))

    # Vaulted Central Sanctuary Archway (`acx=23.5, rx_open=13.5`) + Half-Piers (`x=0..2` & `x=45..47`) + Inner Columns!
    B2._carve_vaulted_cloister_arch(px_pg, 48, 48, acx=23.5, y_top_wall=25, y_spring=31, rx_open=13.2, ry_open=5.8)
    B2._paint_cloister_half_pier_left_edge(px_pg, 48, 48, y_spring=31)
    B2._paint_cloister_half_pier_right_edge(px_pg, 48, 48, y_spring=31)
    B2._paint_cloister_pier_full(px_pg, 48, 48, x_shaft0=6, y_spring=31)
    B2._paint_cloister_pier_full(px_pg, 48, 48, x_shaft0=36, y_spring=31)

    # Brass Paladin Shield Signboard Plaque on Right Gate Pier (`dx=2, dy=1` -> `x=37..43, y=25..30`)
    B2.rect(px_pg, 48, 48, 37, 25, 43, 30, TC[12])
    B2.rect(px_pg, 48, 48, 38, 26, 42, 29, BL[5])
    B2.vline(px_pg, 48, 48, 40, 26, 29, GD[1])
    B2.hline(px_pg, 48, 48, 39, 41, 27, GD[1])

    # Folded Gilded Wrought-Iron Gates (`x=12..14`, `x=33..35`) + Open Walkable Archway (`x=15..32`)
    # with a low inlaid Sanctuary Threshold Seal (`x=21..26, y=46..47` -> satisfies C3 & P8 while keeping arch wide open!)
    for y in range(32, 48):
        for gx0, gx1 in ((12, 14), (33, 35)):
            for x in range(gx0, gx1 + 1):
                if y == 47:
                    B2.put(px_pg, 48, 48, x, y, GY[2])
                elif y == 46:
                    B2.put(px_pg, 48, 48, x, y, GY[5])
                elif x in (gx0, gx1) or y in (33, 39, 45):
                    B2.put(px_pg, 48, 48, x, y, GD[1] if y == 32 else (GD[0] if y == 33 else GY[8]))
    for x in range(21, 27):
        B2.put(px_pg, 48, 48, x, 46, GD[1] if x in (23, 24) else GY[16])
        B2.put(px_pg, 48, 48, x, 47, GY[4])

    out.append((
        {
            "id": "rs_portal_paladin_gate_3w",
            "name": "성기사단 축성 수도원 남측 회랑 문장 아치정문 3w",
            "role": "portal",
            "w": 3,
            "h": 3,
            "grounded": True,
        },
        im_pg,
    ))

    return out


# ===========================================================================
# 5. Compound Specifications for Compounds 13..16
# ===========================================================================


def build_b4_compound_specs() -> list[dict[str, Any]]:
    r_mids = ["tc_roof_hip_mA", "tc_roof_hip_mB"]
    t_mids = ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"]
    s_mids = ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"]

    # -----------------------------------------------------------------------
    # 13. bd-bgen-royal-sunlight-cathedral (cruciform_portico, XL 16x12)
    # -----------------------------------------------------------------------
    c13_stamps: list[dict[str, Any]] = [
        *B2.ridge_stamps(0, 3, 16, plain_xs={4, 5, 6, 7, 8, 9, 10, 11}),
        *B2.wall_stamps(0, 6, 16, pilaster_xs=set()),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 6},
        {"part": "rs_win_stained_lancet", "x": 3, "y": 6},
        {"part": "rs_win_stained_lancet", "x": 11, "y": 6},
        {"part": "rs_win_stained_lancet", "x": 13, "y": 6},
        *B2.band_stamps(0, 8, 16),
        *B2.plinth_stamps(0, 9, 16),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 9},
        {"part": "sl_win_lancet_stained", "x": 3, "y": 9},
        {"part": "sl_win_lancet_stained", "x": 11, "y": 9},
        {"part": "rs_win_stained_lancet", "x": 13, "y": 9},
        # Central Golden-Cross Sanctuary Belfry (`x=6..9, y=0..3`) + Forward Cruciform Sunlight Portico (`y=4..11`)!
        {"part": "rs_tower_sun_belfry_top", "x": 6, "y": 0},
        {"part": "sl_gable_valley_4w", "x": 6, "y": 4},
        {"part": "rs_gable_sun_rose", "x": 6, "y": 6},
        {"part": "rs_portal_cathedral_sun", "x": 6, "y": 8},
        {"part": "rs_stair_cathedral_sun_4w", "x": 6, "y": 11},
    ]

    # -----------------------------------------------------------------------
    # 14. bd-bgen-archmage-arcane-spire (asymmetric_tower_l, L 13x11)
    # -----------------------------------------------------------------------
    c14_stamps: list[dict[str, Any]] = [
        # Left 2.5-Storey Arcane Academy Grimoire Hall (`x=0..8, y=1..8`, roof tucking cleanly behind cylinder spire!)
        *B2.ridge_stamps(0, 1, 11, plain_xs={7, 8, 9, 10}),
        *B2.wall_stamps(0, 4, 9, pilaster_xs=set(), left_outer=True, right_outer=False),
        {"part": "rs_win_arcane_arch", "x": 1, "y": 4},
        {"part": "rs_win_arcane_arch", "x": 4, "y": 4},
        {"part": "rs_win_arcane_arch", "x": 7, "y": 4},
        *B2.band_stamps(0, 6, 9, left_outer=True, right_outer=False),
        *B2.plinth_stamps(0, 7, 9, left_outer=True, right_outer=False),
        {"part": "rs_win_arcane_arch", "x": 1, "y": 7},
        {"part": "rs_portal_arcane_sanctum", "x": 4, "y": 6},
        # Forecourt Levitating-Crystal Balustrade Terrace (`x=0..3, y=9..10`) + Overbite Stair (`x=4..7, y=9`, C6!)
        {"part": "rs_balustrade_crystal_4w", "x": 0, "y": 9},
        {"part": "sl_portal_stair_4w", "x": 4, "y": 9},
        # Right Forward-Stepping 5-Storey Cylindrical Celestial Observatory Spire (`x=9..12, y=0..10`)
        {"part": "sl_base_cylinder_4w", "x": 9, "y": 9},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 9, "y": 7},
        {"part": "rs_tower_arcane_shaft_4w", "x": 9, "y": 5},
        {"part": "rs_tower_arcane_gallery_4w", "x": 9, "y": 4},
        {"part": "rs_rotunda_arcane_dome_4w", "x": 9, "y": 0},
    ]

    # -----------------------------------------------------------------------
    # 15. bd-bgen-adventurer-grand-guildhall (skybridge_twin, XL 15x11)
    # -----------------------------------------------------------------------
    c15_stamps: list[dict[str, Any]] = [
        # West 3-Storey Tudor-Stone Main Guildhall (`x=0..5, y=0..9`)
        {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_r"},
        {"part": "tc_win_flowerbox", "x": 1, "y": 4},
        {"part": "tc_win_flowerbox", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 6, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_mB"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 6, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_r"},
        {"part": "rs_portal_guild_crest", "x": 1, "y": 7},

        # Central 4-Tile Covered 2F Guild Skybridge over Open Cobble Breezeway (`x=6..9, y=6..8`, P6 >= 24px!)
        {"part": "rs_skybridge_guild_arch", "x": 6, "y": 6},

        # East 2-Storey Quest-Board & Cartography Wing stepped 1 tile south (`x=10..14, y=2..10`)
        {"part": "tc_addon_chimney_pair", "x": 12, "y": 2},
        {"macro": "ridge_span", "x": 10, "y": 3, "w": 5, "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mB"], "right": "tc_roof_hip_r"},
        {"macro": "wall_span", "x": 10, "y": 6, "w": 5, "left": "tc_wall_timber2f_mA", "mids": t_mids, "right": "tc_wall_timber2f_r"},
        {"part": "tc_win_flowerbox", "x": 11, "y": 6},
        {"part": "tc_win_amber_lit", "x": 13, "y": 6},
        {"macro": "band_span", "x": 10, "y": 8, "w": 5, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {"macro": "wall_span", "x": 10, "y": 9, "w": 5, "left": "tc_wall_stone1f_mA", "mids": s_mids, "right": "tc_wall_stone1f_r"},
        {"part": "rs_arcade_quest_board", "x": 10, "y": 9},
        {"part": "tc_win_amber_lit", "x": 14, "y": 9},
    ]

    # -----------------------------------------------------------------------
    # 16. bd-bgen-royal-paladin-cloister (cloister_quad, XL 15x12)
    #     4w West Wing (`x=0..3`) + 7w Open Sacred-Font Courtyard (`x=4..10`) + 4w East Wing (`x=11..14`)!
    # -----------------------------------------------------------------------
    c16_stamps: list[dict[str, Any]] = [
        # North Chapterhouse & Sanctified Holy-Water Font Loggia (`x=0..14, y=0..6`)
        *B2.ridge_stamps(0, 1, 15, plain_xs={2, 3, 5, 6, 7, 8, 9, 11, 12}),
        {"part": "rs_crown_paladin_cupola_3w", "x": 6, "y": 0},
        *B2.wall_stamps(0, 4, 15, pilaster_xs=set()),
        *B2.plinth_stamps(4, 5, 7, left_outer=False, right_outer=False),
        {"part": "rs_shrine_paladin_font_5w", "x": 5, "y": 4},
        # Unbroken Fluted Marble Paladin Columns (`P10` + `C5`: `gy_top-1=63` roof cornice -> `gy_bot+1=108` plinth!)
        {"part": "rs_col_paladin_pier", "x": 4, "y": 4},
        {"part": "rs_col_paladin_pier", "x": 10, "y": 4},

        # West (`x=0..3`) & East (`x=11..14`) Paladin Dormitory & Reliquary Wings (`y=2..11`)
        {"part": "sl_gable_valley_4w", "x": 0, "y": 2},
        {"part": "sl_gable_slope_4w", "x": 0, "y": 4},
        {"part": "sl_gable_slope_4w", "x": 0, "y": 5},
        {"part": "rs_gable_paladin_wing_4w", "x": 0, "y": 6},
        *B2.wall_stamps(0, 8, 4, pilaster_xs=set(), left_outer=True, right_outer=False),
        *B2.plinth_stamps(0, 10, 4, left_outer=True, right_outer=False),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 8},
        {"part": "sl_win_noble_shutter", "x": 1, "y": 10},

        {"part": "sl_gable_valley_4w", "x": 11, "y": 2},
        {"part": "sl_gable_slope_4w", "x": 11, "y": 4},
        {"part": "sl_gable_slope_4w", "x": 11, "y": 5},
        {"part": "rs_gable_paladin_wing_4w", "x": 11, "y": 6},
        *B2.wall_stamps(11, 8, 4, pilaster_xs=set(), left_outer=False, right_outer=True),
        *B2.plinth_stamps(11, 10, 4, left_outer=False, right_outer=True),
        {"part": "rs_win_stained_lancet", "x": 11, "y": 8},
        {"part": "sl_win_noble_shutter", "x": 11, "y": 10},

        # South Vaulted Cloister Colonnade & Centered Paladin Gatehouse (`x=4..10, y=9..11`)
        *[{"part": "sl_band_cloister_eave", "x": cx_e, "y": 9} for cx_e in range(4, 11)],
        {"part": "rs_piloti_paladin_walk_2w", "x": 4, "y": 10},
        {"part": "rs_piloti_paladin_walk_2w", "x": 9, "y": 10},
        {"part": "rs_portal_paladin_gate_3w", "x": 6, "y": 9},
    ]

    c16_passable = (
        [[qx, qy] for qy in (7, 8) for qx in range(4, 11)]
        + [[7, 10]]
    )

    return [
        {
            "id": "bd-bgen-royal-sunlight-cathedral",
            "name": "왕성 성광 대성당 황금십자 종탑 & 태양 장미창 대현관",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 10, "w": 2, "h": 1},
            "signSlot": {"dx": 9, "dy": 9, "w": 1, "h": 1},
            "labels": {
                "ko": "성광 대성당",
                "en": "SUN CATHEDRAL",
                "ja": "聖光大聖堂",
                "zh": "圣光大教堂",
            },
            "description": "청회색 슬레이트 본채 지붕 위로 황금 태양십자 사모 종탑이 솟고, 12광선 황금 태양 장미창 박공과 2층고 고딕 대문·진홍주단 백대리석 계단이 돌출한 왕성 성광 대성당.",
            "tags": ["beodeul", "royal", "cathedral", "temple", "sacred", "sunlight"],
            "stamps": c13_stamps,
        },
        {
            "id": "bd-bgen-archmage-arcane-spire",
            "name": "대마도사 비전 천문탑 & 부유수정 마법학회관",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 11,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "비전 천문탑",
                "en": "ARCANE SPIRE",
                "ja": "秘伝天文塔",
                "zh": "秘法天文塔",
            },
            "description": "부유 비전수정 석조 난간과 룬 아치창이 빛나는 마법학회 본관 우측으로 청록·남색 3/4 원형 천문 돔과 황동 망원경 슬릿을 갖춘 5층 비전 천문탑이 전진 돌출한 대마도사 성소.",
            "tags": ["beodeul", "guild", "mage", "arcane", "observatory", "tower", "academy"],
            "stamps": c14_stamps,
        },
        {
            "id": "bd-bgen-adventurer-grand-guildhall",
            "name": "왕립 모험가 대길드 쌍둥이 본부 & 2층 문장 스카이브리지",
            "topology": "skybridge_twin",
            "tier": "xlarge",
            "w": 15,
            "h": 11,
            "door": {"dx": 2, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "모험가 대길드",
                "en": "ADVENTURER GUILD",
                "ja": "冒険者ギルド",
                "zh": "冒险者大公会",
            },
            "passableCells": [
                [7, 8], [8, 8],
                [6, 9], [7, 9], [8, 9], [9, 9],
                [6, 10], [7, 10], [8, 10], [9, 10],
            ],
            "description": "방패·교차검 문장 대문이 선 서측 3층 모험가 본관과 동측 2층 의뢰 게시판·지도실 회랑을 중앙 보행 통로 위 2층 튜더-석조 아치 스카이브리지로 잇는 왕립 모험가 대길드 본부.",
            "tags": ["beodeul", "guild", "adventurer", "skybridge", "quest-board", "tudor"],
            "stamps": c15_stamps,
        },
        {
            "id": "bd-bgen-royal-paladin-cloister",
            "name": "성기사단 축성 수도원 사면 열주회랑 & 중앙 성수 정원",
            "topology": "cloister_quad",
            "tier": "xlarge",
            "w": 15,
            "h": 12,
            "door": {"dx": 7, "dy": 11, "w": 1, "h": 1},
            "signSlot": {"dx": 8, "dy": 10, "w": 1, "h": 1},
            "labels": {
                "ko": "성기사단 수도원",
                "en": "PALADIN CLOISTER",
                "ja": "聖騎士団修道院",
                "zh": "圣骑士团修道院",
            },
            "passableCells": c16_passable,
            "description": "황금검십자 큐폴라와 백대리석 축성 성수대가 자리한 북측 성소 본당, 동·서 성유물 익랑, 남측 아치 열주 회랑과 문장 정문이 열린 중앙 성수 정원을 ㅁ자로 감싸는 성기사단 수도원.",
            "tags": ["beodeul", "royal", "paladin", "cloister", "courtyard", "sanctuary"],
            "stamps": c16_stamps,
        },
    ]


# ===========================================================================
# 6. 1:1 In-World Beodeul Scene Renderer (`scenes/b4_13..16.png`)
# ===========================================================================


def render_b4_inworld_scene(
    comp: AssembledCompound,
    chipset: Image.Image,
    actor_sprite: Image.Image,
    out_path: Path,
) -> None:
    pad_x = 2
    pad_top = 1
    pad_bot = 3
    map_w = comp.width + pad_x * 2
    map_h = comp.height + pad_top + pad_bot

    grass = B1._crop_chipset_tile(chipset, 737, cols=128)
    border_stone = B1._crop_chipset_tile(chipset, 1509, cols=128)
    pave_tiles = [B1._crop_chipset_tile(chipset, tid, cols=128) for tid in (59792, 59793, 59794, 59795)]

    scene = Image.new("RGBA", (map_w * TILE_SIZE, map_h * TILE_SIZE), (0, 0, 0, 255))
    bx0, by0 = pad_x, pad_top

    for my in range(map_h):
        for mx in range(map_w):
            scene.paste(grass, (mx * TILE_SIZE, my * TILE_SIZE))
            lx = mx - bx0
            ly = my - by0
            in_plaza = False
            is_edging = False

            if 1 <= mx <= map_w - 2 and my >= by0 + comp.height - 1:
                in_plaza = True
                if mx in (1, map_w - 2) or my == map_h - 1:
                    is_edging = True

            if 0 <= lx < comp.width and 0 <= ly < comp.height:
                if comp.id == "bd-bgen-royal-paladin-cloister" and 4 <= lx <= 10 and 7 <= ly <= 11:
                    # Open Sacred Garden Quad: stone cross-walkway (`lx == 7` or `ly >= 10`) flanked by lush monastery lawns!
                    if lx == 7 or ly >= 10:
                        in_plaza = True
                        is_edging = (lx == 7 and ly in (7, 8))
                elif comp.id == "bd-bgen-adventurer-grand-guildhall" and 6 <= lx <= 9 and ly >= 7:
                    in_plaza = True
                    is_edging = lx in (7, 8)
                elif comp.id == "bd-bgen-archmage-arcane-spire" and 4 <= lx <= 8 and ly >= 9:
                    in_plaza = True
                    is_edging = lx in (5, 6)
                elif comp.id == "bd-bgen-royal-sunlight-cathedral" and 4 <= lx <= 11 and ly >= 11:
                    in_plaza = True
                    is_edging = lx in (7, 8)

            if in_plaza:
                pt = border_stone if is_edging else pave_tiles[((mx % 2) + 2 * (my % 2)) % 4]
                scene.paste(pt, (mx * TILE_SIZE, my * TILE_SIZE))

    scene.alpha_composite(comp.image, (bx0 * TILE_SIZE, by0 * TILE_SIZE))

    door_center_px = (bx0 + comp.door["dx"] + comp.door["w"] / 2.0) * TILE_SIZE
    door_south_py = (by0 + max(comp.door["dy"] + 1, comp.height)) * TILE_SIZE
    actor_x = int(round(door_center_px - actor_sprite.width / 2.0))
    actor_y = int(round(door_south_py + 12 - actor_sprite.height))
    scene.alpha_composite(actor_sprite, (actor_x, actor_y))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(out_path, format="PNG", optimize=True)


def verify_compounds_collection(
    compounds: list[AssembledCompound],
    comp_errs: list[str],
    pal: LoadedPalette,
) -> list[str]:
    """Full C1~C6 + C4 topology diversity + assembled PNG palette/alpha verification."""
    errs = list(comp_errs)
    used_topologies: set[str] = set()
    for comp in compounds:
        if comp.topology not in CANONICAL_TOPOLOGIES:
            errs.append(f"{comp.id}: non-canonical topology {comp.topology}")
        used_topologies.add(comp.topology)
        out_png = ASSEMBLED_DIR / f"{comp.id}.png"
        rep = verify_part_image(out_png, pal)
        if not rep.ok:
            errs.extend(f"{comp.id}: {e}" for e in rep.errors)
    if len(compounds) >= 3 and len(used_topologies) < 3:
        errs.append(f"C4 topology diversity failed: only {sorted(used_topologies)}")
    return errs


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(build_sunlight_cathedral_parts(pal))
    authored.extend(build_arcane_spire_parts(pal))
    authored.extend(build_adventurer_guild_parts(pal))
    authored.extend(build_paladin_cloister_parts(pal))

    b4_parts_meta: list[dict[str, Any]] = []
    for pdef, pim in authored:
        pid = str(pdef["id"])
        assert pid.startswith("rs_"), f"Expected rs_* prefix on new part id, got {pid}"
        fname = f"{pid}.png"
        out_png = PARTS_DIR / fname
        pim.save(out_png, format="PNG", optimize=True)
        rep = verify_part_image(out_png, pal)
        assert rep.ok, f"{pid} failed verify_part_image: {rep}"
        entry = {**pdef, "file": fname}
        b4_parts_meta.append(entry)

    # Gate P1~P10 across all new `rs_*` parts
    p_errs, p_warns = verify_parts_collection(b4_parts_meta, PARTS_DIR, pal)
    if p_warns:
        print("B4 part warnings:", p_warns)
    assert not p_errs, "B4 part gate errors:\n  - " + "\n  - ".join(p_errs)

    # Load full Beodeul part pool (`tc_*` + `sl_*` + `cg_*` + `rs_*`)
    m1 = json.loads(META_B1_PATH.read_text(encoding="utf-8"))
    m2 = json.loads(META_B2_PATH.read_text(encoding="utf-8"))
    m3 = json.loads(META_B3_PATH.read_text(encoding="utf-8"))
    all_parts = list(m1["parts"]) + list(m2["parts"]) + list(m3["parts"]) + b4_parts_meta
    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}
    for pdef in all_parts:
        pid = str(pdef["id"])
        part_defs[pid] = pdef
        part_images[pid] = Image.open(PARTS_DIR / str(pdef["file"])).convert("RGBA")

    comp_specs = build_b4_compound_specs()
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

    # Verify open Sacred Garden Quad (`x=4..10, y=7..8`) is 100% transparent in Compound 16
    paladin_comp = next(c for c in compounds if c.id == "bd-bgen-royal-paladin-cloister")
    quad_crop = np.asarray(paladin_comp.image)[7 * TILE_SIZE : 9 * TILE_SIZE, 4 * TILE_SIZE : 11 * TILE_SIZE, 3]
    assert int(quad_crop.sum()) == 0, f"Expected open 7x2 sacred garden courtyard, got alpha sum {int(quad_crop.sum())}"

    all_comp_errs = verify_compounds_collection(compounds, comp_errs, pal)
    assert not all_comp_errs, "B4 compound gate errors:\n  - " + "\n  - ".join(all_comp_errs)
    assert len({c.topology for c in compounds}) == 4, "Expected 4 distinct topologies across B4 compounds"

    # Render 1:1 in-world Beodeul preview scenes (`b4_13.png .. b4_16.png`)
    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    actor_sprite = B1._load_actor1_front_sprite(ACTOR_PATH)
    for idx, comp in enumerate(compounds, start=13):
        render_b4_inworld_scene(comp, chipset, actor_sprite, SCENES_DIR / f"b4_{idx}.png")

    meta_doc = {
        "parts": b4_parts_meta,
        "compounds": comp_specs,
    }
    META_B4_PATH.write_text(json.dumps(meta_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: {len(b4_parts_meta)} `rs_*` parts verified (0 errors), {len(compounds)} royal/guild landmarks assembled!")
    for idx, comp in enumerate(compounds, start=13):
        print(
            f"  [{idx}] {comp.id:38s} {comp.width:2d}x{comp.height:<2d} ({comp.tier:6s}, {comp.topology:18s}) "
            f"open={comp.open_cell_ratio * 100:4.1f}% -> scenes/b4_{idx}.png"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
