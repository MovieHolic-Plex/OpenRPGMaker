#!/usr/bin/env python3
"""Worker W20 (B4 v2 Adversarial-VQA Remaster) — Beodeul (`버들항`) Royal Sanctuary & Grand Guilds Kit (`rs_*`).

Expands `beodeul-city-bgen-v1` from 12 -> 16 compounds (+4 iconic Fantasy Kingdom L/XL landmarks
spanning 4 distinct canonical topologies), remastered to pass `P1~P10`, `C1~C8`, and strict Adversarial VQA:
  13. `bd-bgen-royal-sunlight-cathedral`   (`cruciform_portico`,  XL 16x12)
      - 3-depth `凸` stepped cathedral plan (outer chapels y=9 -> buttressed nave y=10 -> rose portico+stair y=11),
        4 full-height Gothic pinnacle buttresses, and corner-pinnacle sanctuary belfry spire.
  14. `bd-bgen-archmage-arcane-spire`      (`asymmetric_tower_l`, L  13x11)
      - 0px vertical wall-to-spire seam (`C7=0`) + 3/4 vertical AO shadow against the protruding cylinder,
        forward-projecting West Grimoire Orrery Gable Wing (`x=0..3`) + solid paved levitating-crystal terrace (`C8=0`,
        0px step mismatch with entrance stair), protruding 3D brass & cyan-lens telescope barrel on the 3/4 observatory
        dome, custom arcane buttress cylinder base (0 military arrow-slits), rooftop astrolabe spirelet, and pitched
        sanctum portal pediment with unclipped signboard bay.
  15. `bd-bgen-adventurer-grand-guildhall` (`skybridge_twin`,     XL 15x11)
      - Full-height `4x4` grounded stone-pier skybridge (`y=6..9`, flush with West Guildhall baseline & interlocking
        with East Quest-Board Wing, 0px inner-wall inset slivers) + timber-framed gable portal hood.
  16. `bd-bgen-royal-paladin-cloister`     (`cloister_quad`,      XL 15x12)
      - Arched golden-bell reliquary cupola, semicircular white-marble sanctuary step apron (`x=6..8, y=7`) descending
        from the North Holy-Water Font into the open monastery courtyard, and harmonized south cloister piers.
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
# 1. Royal Sunlight Cathedral Parts (`rs_tower_sun_belfry_top`,
#    `rs_buttress_sun_pinnacle_5h`, `rs_gable_sun_rose`, `rs_win_stained_lancet`,
#    `rs_portal_cathedral_sun`, `rs_stair_cathedral_sun_4w`)
# ===========================================================================


def build_sunlight_cathedral_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 1. rs_tower_sun_belfry_top (4x4 = 64x64, crown, projection="pavilion_34")
    #    Soaring 3/4 Gothic Sanctuary Belfry Spire (`x=3..60`, `w_roof=58px`) flanked by
    #    Carved Limestone & Gold Corner Pinnacles (`x=3..7` & `x=56..60`, `y=14..32` = 19px
    #    vertical eave span >= 16px!) overhanging 46px (`x=9..54`, `58 - 46 = 12px >= 8px`)
    #    Twin-Bell Lantern! Eliminates boxy flat cap silhouette!
    # -----------------------------------------------------------------------
    im_bel = B2.new_canvas(4, 4)  # 64x64
    w, h = im_bel.size
    px_bel = im_bel.load()

    # A. Radiant Golden Sunburst Cross Finial (`y=0..6, cx=31.5`)
    B2.vline(px_bel, w, h, 31, 0, 6, GD[1])
    B2.vline(px_bel, w, h, 32, 0, 6, GD[0])
    B2.hline(px_bel, w, h, 28, 35, 2, GD[1])
    B2.hline(px_bel, w, h, 29, 34, 3, TC[21])
    for rx_s, ry_s in ((29, 1), (34, 1), (29, 4), (34, 4)):
        B2.put(px_bel, w, h, rx_s, ry_s, GD[0])

    # B. Steeply Pitched 3/4 Octagonal/4-Slope Indigo-Slate Spire (`y=6..32`, tapering smoothly `4px -> 54px`)
    for y in range(6, 33):
        t = (y - 6) / 26.0
        hw_outer = 2.0 + (t ** 0.88) * 25.0  # 2.0 at apex -> 27.0 (`x=4..59`) at flared eave!
        xa = max(3, int(round(31.5 - hw_outer)))
        xb = min(60, int(round(31.5 + hw_outer)))
        fh_hw = 1.0 + t * 18.5
        f_lx = 31.5 - fh_hw
        f_rx = 31.5 + fh_hw
        c_row = (y - 6) // 4
        cy_s = (y - 6) % 4
        stag = 2 if (c_row % 2 == 1) else 0

        for x in range(xa, xb + 1):
            tx_s = (x + stag) % 4
            if y == 32:
                c = BL[1] if x > 44 else (BL[5] if tx_s != 3 else BL[2])
            elif y == 31:
                c = GD[0] if x in (17, 31, 32, 46) else (BL[6] if x < 30 else (BL[5] if x < 45 else BL[2]))
            elif abs(x - f_lx) <= 0.85:
                c = GD[1] if cy_s == 0 else (TC[21] if cy_s != 3 else TC[14])
            elif abs(x - f_rx) <= 0.85:
                c = GD[0] if cy_s == 0 else (TC[17] if cy_s != 3 else TC[11])
            elif abs(x - 31.5) <= 0.65 and y < 15:
                c = GD[1] if x <= 31 else TC[21]
            elif x < f_lx:
                # Sunlit West 3/4 receding spire facet
                if x == xa:
                    c = BL[6] if y < 22 else BL[4]
                elif cy_s == 3:
                    c = BL[4]
                else:
                    c = BL[7] if (x == xa + 2 and y in (16, 24)) else (BL[6] if tx_s in (1, 2) else BL[5])
            elif x > f_rx:
                # Shaded East 3/4 receding spire facet
                c = BL[1] if (x == xb or cy_s == 3) else (BL[3] if cy_s == 1 else BL[2])
            else:
                # South front spire slope + gilded solar gablet lucarne (`x=27..36, y=16..26`)
                if 27 <= x <= 36 and 16 <= y <= 26:
                    d_gab = abs(x - 31.5)
                    if y <= 16 + int(d_gab * 1.05):
                        c = GD[1] if x < 32 else TC[18]
                    elif 29 <= x <= 34 and 19 <= y <= 25:
                        d_sun = math.hypot(x - 31.5, y - 22.0)
                        c = GD[1] if d_sun <= 1.5 else (GD[0] if d_sun <= 2.4 else BL[1])
                    else:
                        c = GY[25] if x < 32 else GY[18]
                elif cy_s == 3 or tx_s == 3:
                    c = BL[1] if x >= 40 else BL[3]
                else:
                    glint_f = (x in (22, 39) and y in (15, 27) and cy_s == 0)
                    c = BL[7] if glint_f else (BL[6] if (cy_s == 0 and x < 41) else (BL[5] if x < 43 else BL[4]))
            B2.put(px_bel, w, h, x, y, c)

    # B2. Flanking Carved Gothic Limestone & Gold Corner Pinnacles (`x=3..7` & `x=56..60`, `y=13..32`)
    #     Gives a regal Gothic cathedral silhouette AND guarantees 19px >= 16px vertical span at `uxl+1=4` & `uxr-1=59`!
    for is_l, pcx in ((True, 5), (False, 58)):
        B2.put(px_bel, w, h, pcx, 12, GD[1])
        B2.hline(px_bel, w, h, pcx - 1, pcx + 1, 13, GD[1] if is_l else GD[0])
        for y in range(14, 33):
            hw_p = 1 if y < 16 else 2  # `x=3..7` (`4` opaque from 14..32 = 19px!) and `x=56..60` (`59` opaque from 14..32 = 19px!)
            for dx in range(-hw_p, hw_p + 1):
                xx = pcx + dx
                if y in (14, 15):
                    c = GD[1] if dx <= 0 else TC[18]
                elif y in (20, 27):
                    c = GY[25] if dx <= 0 else GY[15]
                elif dx == -hw_p:
                    c = GY[25] if is_l else GY[22]
                elif dx == hw_p:
                    c = GY[14] if is_l else GY[9]
                else:
                    c = PL[12] if (is_l and dx <= 0) else (PL[10] if dx <= 0 else GY[19])
                B2.put(px_bel, w, h, xx, y, c)

    # C. Moulded White-Limestone Cornice (`x=7..56, y=33..35`) & Narrower 46px Belfry (`x=9..54, y=36..58`)
    B2.hline(px_bel, w, h, 7, 56, 33, GY[25])
    for x in range(7, 57):
        tooth = (x % 4) in (0, 1, 2)
        B2.put(px_bel, w, h, x, 34, GY[22] if tooth else GY[11])
    B2.hline(px_bel, w, h, 8, 55, 35, GY[7])

    for y in range(36, 59):
        for x in range(9, 55):
            if x in (9, 10):
                c = GY[25] if x == 9 else PL[12]
            elif x in (53, 54):
                c = GY[11] if x == 53 else GY[6]
            elif y == 36:
                c = GY[8]
            else:
                c = B2.ashlar_wall_pixel(x, y, shade=(1 if x < 25 else (0 if x < 43 else -1)), seed=301)
            B2.put(px_bel, w, h, x, y, c)

    # Twin Arched Belfry Openings (`x=14..23` & `x=40..49`, `y=39..54`) with Gleaming Golden Sanctuary Bells!
    for bx0, bx1 in ((14, 23), (40, 49)):
        bcx = (bx0 + bx1) / 2.0
        for y in range(39, 55):
            hw_b = 4.5 if y >= 43 else math.sqrt(max(0.0, 1.0 - ((43 - y) / 4.2) ** 2)) * 4.5
            for x in range(bx0 - 1, bx1 + 2):
                adx = abs(x - bcx)
                if hw_b < adx <= hw_b + 1.2:
                    B2.put(px_bel, w, h, x, y, GY[25] if x < bcx else GY[16])
                elif adx <= hw_b:
                    ry_b = y - 42
                    bell_hw = 1.2 if ry_b < 2 else (2.2 if ry_b < 6 else (3.2 if ry_b <= 9 else 0.0))
                    if 0 <= ry_b <= 9 and adx <= bell_hw:
                        B2.put(px_bel, w, h, x, y, GD[1] if x < bcx else (GD[0] if adx < 1.5 else TC[18]))
                    elif ry_b == 10 and adx <= 1.0:
                        B2.put(px_bel, w, h, x, y, GD[1])
                    else:
                        B2.put(px_bel, w, h, x, y, GY[1] if y % 2 == 0 else BL[1])
        B2.hline(px_bel, w, h, bx0 - 1, bx1 + 1, 55, GY[24] if bx0 < 32 else GY[18])

    # Central Golden Sunburst Medallion (`cx=31.5, cy=46.5`)
    for y in range(41, 53):
        for x in range(26, 38):
            d = math.hypot(x - 31.5, y - 46.5)
            if d <= 2.2:
                B2.put(px_bel, w, h, x, y, GD[1] if x <= 31 else GD[0])
            elif d <= 4.5:
                ang = int((math.degrees(math.atan2(y - 46.5, x - 31.5)) + 360.0) // 30.0)
                B2.put(px_bel, w, h, x, y, GD[0] if ang % 2 == 0 else BL[5])

    # Sculpted Bronze & Limestone Roof-Saddle Collar (`x=8..55, y=58..61`)
    B2.hline(px_bel, w, h, 8, 55, 58, GY[25])
    B2.hline(px_bel, w, h, 8, 55, 59, PL[10])
    B2.hline(px_bel, w, h, 7, 56, 60, TC[21])
    B2.hline(px_bel, w, h, 7, 56, 61, TC[13])

    out.append((
        {
            "id": "rs_tower_sun_belfry_top",
            "name": "왕성 성광 대성당 황금십자 피나클 종탑 상부",
            "role": "crown",
            "w": 4,
            "h": 4,
            "projection": "pavilion_34",
            "minSideEavePx": 16,
        },
        im_bel,
    ))

    # -----------------------------------------------------------------------
    # 2. rs_buttress_sun_pinnacle_5h (1x5 = 16x80, prop_addon, grounded=True)
    #    Full-Height 3-Tier Stepped Gothic Limestone Buttress + Golden Pinnacle Finial!
    #    Breaks up wide facades with authentic 3D Gothic vertical bays & cast shadow!
    # -----------------------------------------------------------------------
    im_but = B2.new_canvas(1, 5)  # 16x80
    px_but = im_but.load()

    # Tier 0 (`y=2..14`): Golden Finial & Pointed Limestone Pinnacle Spirelet (`cx=7.5`)
    B2.hline(px_but, 16, 80, 7, 8, 2, GD[1])
    B2.hline(px_but, 16, 80, 6, 9, 3, GD[1])
    B2.hline(px_but, 16, 80, 7, 8, 4, TC[20])
    for y in range(5, 15):
        hw_p = min(3, 1 + (y - 5) // 3)
        for x in range(8 - hw_p, 8 + hw_p):
            c = GY[25] if x == 8 - hw_p else (GY[14] if x == 7 + hw_p else (PL[12] if x < 8 else PL[10]))
            B2.put(px_but, 16, 80, x, y, c)
    B2.hline(px_but, 16, 80, 4, 11, 15, GY[25])
    B2.hline(px_but, 16, 80, 4, 11, 16, GY[12])

    # Tier 1 (`y=17..43`): `8px` Upper Buttress Pier (`x=4..11`) + blind Gothic lancet panel + right AO shadow (`x=12`)
    for y in range(17, 44):
        for x in range(4, 12):
            if x == 4:
                c = GY[25]
            elif x == 11:
                c = GY[12]
            elif y in (24, 35):
                c = PL[5]
            elif 20 <= y <= 38 and x in (6, 7, 8, 9):
                c = GD[1] if (y in (21, 22) and x in (7, 8)) else (PL[5] if (y == 20 or x == 6) else GY[20])
            else:
                c = PL[12] if x < 8 else PL[10]
            B2.put(px_but, 16, 80, x, y, c)
        B2.put(px_but, 16, 80, 12, y, GY[9])

    # Sloped Weathering Dripstone Step (`y=44..47`, flaring out from `8px` -> `12px` `x=2..13`)
    B2.hline(px_but, 16, 80, 3, 12, 44, GY[25])
    B2.hline(px_but, 16, 80, 2, 13, 45, PL[12])
    B2.hline(px_but, 16, 80, 2, 13, 46, PL[10])
    B2.hline(px_but, 16, 80, 2, 13, 47, GY[12])

    # Tier 2 (`y=48..75`): Heavy `12px` Lower Buttress Pier (`x=2..13`) + Dark Ground Plinth (`y=76..79`)
    for y in range(48, 76):
        for x in range(2, 14):
            if x in (2, 3):
                c = GY[25] if x == 2 else PL[12]
            elif x in (12, 13):
                c = GY[15] if x == 12 else GY[10]
            elif y in (54, 61, 68):
                c = PL[5] if x < 10 else GY[12]
            else:
                c = PL[12] if x < 7 else (PL[10] if x < 10 else GY[20])
            B2.put(px_but, 16, 80, x, y, c)
        B2.put(px_but, 16, 80, 14, y, GY[8])

    B2._paint_dark_ground_plinth(px_but, 16, 80, 1, 14)

    out.append((
        {
            "id": "rs_buttress_sun_pinnacle_5h",
            "name": "왕성 고딕 황금피나클 3단 석조 부벽 5h",
            "role": "prop_addon",
            "w": 1,
            "h": 5,
            "grounded": True,
        },
        im_but,
    ))

    # -----------------------------------------------------------------------
    # 3. rs_gable_sun_rose (4x2 = 64x32, gable_front)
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

    # Golden Apex Sun Acroterion (`x=30..33, y=0..3`) + Flanking Eave Pinnacle Buds (`x=4..6, 57..59`)
    B2.put(px_gsr, 64, 32, 31, 0, GD[1])
    B2.put(px_gsr, 64, 32, 32, 0, GD[0])
    B2.hline(px_gsr, 64, 32, 30, 33, 1, GD[1])
    B2.hline(px_gsr, 64, 32, 31, 32, 2, TC[21])
    for ax in (5, 58):
        B2.put(px_gsr, 64, 32, ax, 16, GD[1])
        B2.hline(px_gsr, 64, 32, ax - 1, ax + 1, 17, GY[25] if ax < 32 else GY[22])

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
    # 4. rs_win_stained_lancet (2x2 = 32x32, window)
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
    # 5. rs_portal_cathedral_sun (4x3 = 64x48, grand_portal)
    # -----------------------------------------------------------------------
    im_cp = B2.new_canvas(4, 3)  # 64x48
    px_cp = im_cp.load()
    for y in range(48):
        xl_w = 2 if y < 19 else 0
        xr_w = 61 if y < 19 else 63
        for x in range(xl_w, xr_w + 1):
            B2.put(px_cp, 64, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=313))

    B2.hline(px_cp, 64, 48, 2, 61, 0, GY[25])
    B2.hline(px_cp, 64, 48, 2, 61, 1, PL[12])
    for x in range(2, 62):
        B2.put(px_cp, 64, 48, x, 2, GD[0] if x % 6 in (2, 3) else GY[22])
        B2.put(px_cp, 64, 48, x, 3, TC[18] if x % 6 in (2, 3) else GY[12])
    B2.hline(px_cp, 64, 48, 2, 61, 4, GY[8])

    for is_l in (True, False):
        for y in range(5, 44):
            bx0 = (2 if y < 19 else 0) if is_l else 54
            bw = 8 if y < 19 else 10
            if y in (19, 20):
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

    # Unobstructed Brass Sun-Chalice Plaque centered on Right Buttress Pier (`x=55..62, y=21..29`)
    B2.rect(px_cp, 64, 48, 55, 21, 62, 29, TC[12])
    B2.rect(px_cp, 64, 48, 56, 22, 61, 28, BL[5])
    B2.hline(px_cp, 64, 48, 57, 60, 23, GD[1])
    B2.rect(px_cp, 64, 48, 58, 24, 59, 26, GD[0])
    B2.hline(px_cp, 64, 48, 57, 60, 27, GD[1])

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
                    if x in (16, 47) or y == 23:
                        c = TC[3]
                    elif x in (31, 32):
                        c = GD[1] if x == 31 else TC[5]
                    elif y in (27, 35, 40) and 18 <= x <= 45:
                        c = GD[1] if x in (20, 27, 36, 43) else GD[0]
                    elif x in (26, 37) and 30 <= y <= 32:
                        c = GD[1]
                    else:
                        c = TC[16] if ((x % 3 == 0) and x < 31) else (TC[13] if x < 31 else (TC[11] if x % 3 == 0 else TC[8]))
                    B2.put(px_cp, 64, 48, x, y, c)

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
    # 6. rs_stair_cathedral_sun_4w (4x1 = 64x16, terrace_stair, grounded=True — C6!)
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
#    `rs_tower_arcane_gallery_4w`, `rs_tower_arcane_shaft_4w`,
#    `rs_wall_arcane_cylinder_2f_4w`, `rs_base_arcane_buttress_4w`,
#    `rs_gable_arcane_orrery_4w`, `rs_addon_arcane_spirelet`,
#    `rs_shadow_spire_seam_5h`, `rs_pedestal_arcane_lantern_1w`,
#    `rs_win_arcane_arch`, `rs_portal_arcane_sanctum`, `rs_balustrade_crystal_4w`)
# ===========================================================================


def build_arcane_spire_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 7. rs_rotunda_arcane_dome_4w (4x4 = 64x64, tower_top, projection="radial_34")
    #    62px (`R_dome=30.5`, `B_dome=15.0px`, `eave_sag=15px >= 13px`) 3/4 Celestial
    #    Observatory Dome + Curved Recessed Shutter + PROTRUDING 3D Angled Brass &
    #    Cyan-Lens Telescope Barrel (`x=7..28, y=5..23`) + Smooth Shaded Meridian Ribs!
    # -----------------------------------------------------------------------
    im_ad = B2.new_canvas(4, 4)  # 64x64
    w, h = im_ad.size
    px_ad = im_ad.load()
    cx = 31.5

    # 1. Lower 50px Cylindrical Cream-Ashlar Astronomical Drum (`x=7..56`, `R=24.5, B_sag=11.5`)
    R_drum = 24.5
    B_drum = 11.5
    B2._draw_cylinder_drum_segment(
        px_ad, w, h, y_start=26, y_end=63, cx=cx, R=R_drum, B_sag=B_drum, top_cornice=False, seed=401
    )

    # 4 Foreshortened Glowing Cyan-Rune Observatory Windows curving along `+11.5px` `◡` drum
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

            # Smooth 3/4 spherical meridian ribs (2 wide, cool bronze/slate on shaded side -> ZERO jaggy orange staircase!)
            rib_dists = [abs(dx - r_lat * math.sin(rl)) for rl in (-0.98, -0.35, 0.35, 0.98)]
            min_rib_d = min(rib_dists)

            # Curved 3/4 Recessed Astronomical Shutter Slot (`rl = -0.58 .. -0.18`, `t_lat = 0.18 .. 0.80`)
            slot_center = -r_lat * 0.42
            in_shutter_frame = (0.16 <= t_lat <= 0.82) and (abs(dx - slot_center) <= 4.4)
            in_shutter_cavity = (0.21 <= t_lat <= 0.77) and (abs(dx - slot_center) <= 2.9)

            if y >= y_eave - 1.5:
                # Pure blue/teal-dominant 3/4 eave cornice lip so P7 `blue_dom` measures exact +15px sag!
                c = TL[1] if u < 0.32 else (BL[6] if u < 0.64 else (BL[4] if u < 0.85 else BL[1]))
            elif in_shutter_cavity:
                # Deep vaulted observatory interior cavity behind telescope mount
                c = GY[1] if dx > slot_center else BL[1]
            elif in_shutter_frame:
                # Retracted twin brass observatory shutter leaves framing the slot!
                c = GD[1] if dx < slot_center else (GD[0] if t_lat < 0.5 else TC[16])
            elif abs(nx) > 0.94:
                c = BL[6] if u < 0.4 else BL[1]
            elif min_rib_d <= 0.95:
                if min_rib_d <= 0.48:
                    c = GD[1] if (u < 0.38 and t_lat < 0.50) else (GD[0] if u < 0.56 else BL[4])
                else:
                    c = BL[6] if u < 0.48 else BL[3]
            else:
                ring_y = int(round(t_lat * 18.0))
                if (ring_y % 4 == 1) and ((x + ring_y) % 5 == 0) and u < 0.68:
                    c = TL[1]
                else:
                    tone = 1 if u < 0.38 else (0 if u < 0.70 else -1)
                    c = B2.slate_scale_pixel(x, ring_y, tone=tone, seed=409)
            B2.put(px_ad, w, h, x, y, c)

    # 3. PROTRUDING 3D Angled Brass & Cyan-Starlight Celestial Telescope Barrel (`p0=(22, 22)` -> `p1=(9, 8)`)!
    vx, vy = -13.0, -14.0
    vlen = math.hypot(vx, vy)
    ux_t, uy_t = vx / vlen, vy / vlen  # axial unit vector pointing up-left out of the dome
    nx_t, ny_t = -uy_t, ux_t           # perpendicular cross-axis vector (top-right / bottom-left)
    for y in range(4, 26):
        for x in range(5, 27):
            rx_t, ry_t = x - 22.0, y - 22.0
            s_ax = rx_t * ux_t + ry_t * uy_t
            s_pr = rx_t * nx_t + ry_t * ny_t
            if not (-1.5 <= s_ax <= vlen + 1.2):
                continue
            # Stepped brass barrel: base trunnion -> mid tube -> flared objective dew-shield (`s_ax >= vlen - 3.5`)
            rad_tube = 3.3 if s_ax >= vlen - 3.6 else (2.3 if s_ax >= 5.5 else 2.8)
            if abs(s_pr) > rad_tube:
                continue
            if s_ax >= vlen - 1.4:
                # Convex glowing cyan-white starlight objective lens at the tip of the telescope!
                if abs(s_pr) >= rad_tube - 0.85:
                    c = GD[1] if s_pr > 0 else TC[16]
                elif s_pr > 0.4:
                    c = GY[25]
                elif s_pr > -1.2:
                    c = TL[1]
                else:
                    c = BL[7]
            elif abs(s_ax - 5.5) <= 0.75 or abs(s_ax - (vlen - 3.6)) <= 0.75:
                # Raised gilded brass reinforcement rings along the barrel
                c = GD[1] if s_pr >= -0.3 else (GD[0] if s_pr >= -1.6 else TC[14])
            else:
                # Cylindrical metallic brass shading across barrel cross-section
                if s_pr >= rad_tube - 0.9:
                    c = GD[1]
                elif s_pr >= 0.0:
                    c = GD[0]
                elif s_pr >= -1.3:
                    c = TC[18]
                else:
                    c = TC[10]
            B2.put(px_ad, w, h, x, y, c)

    # Small parallel brass finder-scope mounted atop main telescope (`offset +3.2 along nx_t`)
    for step_f in range(3, 12):
        fx = int(round(22.0 + ux_t * step_f + nx_t * 3.4))
        fy = int(round(22.0 + uy_t * step_f + ny_t * 3.4))
        B2.put(px_ad, w, h, fx, fy, TL[1] if step_f >= 10 else GD[1])

    # 4. Golden Armillary Sphere & Levitating Cyan Mana Crystal Finial (`y=0..7, cx=31.5`)
    for y in range(0, 7):
        for x in range(26, 38):
            d = math.hypot(x - 31.5, y - 3.5)
            if 2.5 <= d <= 3.7 or (abs(y - 3.5) <= 0.6 and d <= 3.7):
                B2.put(px_ad, w, h, x, y, GD[1] if x <= 31 else GD[0])
            elif d <= 1.6:
                B2.put(px_ad, w, h, x, y, GY[25] if (x == 31 and y == 3) else TL[1])
    B2.hline(px_ad, w, h, 28, 35, 7, TC[21])

    out.append((
        {
            "id": "rs_rotunda_arcane_dome_4w",
            "name": "대마도사 비전 천문탑 황동망원경·청록천문돔 상부",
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
    # 8. rs_tower_arcane_gallery_4w (4x1 = 64x16, tower_shaft)
    #    3/4 Cylindrical Astrolabe & Glowing Cyan Rune Frieze Collar (refined bronze-indigo trim!)
    # -----------------------------------------------------------------------
    im_ag = B2.new_canvas(4, 1)  # 64x16
    px_ag = im_ag.load()
    B2._draw_cylinder_drum_segment(
        px_ag, 64, 16, y_start=0, y_end=15, cx=31.5, R=24.5, B_sag=11.5, top_cornice=False, seed=419
    )
    for x in range(7, 57):
        nx = (x - 31.5) / 24.5
        sag = 8.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
        u = (x - 7) / 49.0
        ry0 = int(round(2.5 + sag))
        for dy_r in range(5):
            yy = ry0 + dy_r
            if 0 <= yy < 16:
                if dy_r in (0, 4):
                    c = GD[1] if u < 0.42 else (GD[0] if u < 0.70 else TC[14])
                else:
                    is_rune = ((x - 8) % 6 in (1, 2, 3)) and (dy_r in (1, 2, 3))
                    on_glyph = is_rune and ((dy_r == 2) or ((x - 8) % 6 == 2))
                    c = (GY[25] if (on_glyph and u < 0.36) else TL[1]) if on_glyph else (BL[5] if u < 0.52 else BL[1])
                B2.put(px_ag, 64, 16, x, yy, c)

    out.append((
        {"id": "rs_tower_arcane_gallery_4w", "name": "대마도사 천문탑 비전 룬 프리즈 탑신", "role": "tower_shaft", "w": 4, "h": 1},
        im_ag,
    ))

    # -----------------------------------------------------------------------
    # 9. rs_tower_arcane_shaft_4w (4x2 = 64x32, tower_shaft)
    #    3F Cylindrical Arcane Drum (`top_cornice=False` -> no sausage-ring clutter!) + 3 Curved Rune Lancets
    # -----------------------------------------------------------------------
    im_as = B2.new_canvas(4, 2)  # 64x32
    px_as = im_as.load()
    B2._draw_cylinder_drum_segment(
        px_as, 64, 32, y_start=0, y_end=31, cx=31.5, R=24.5, B_sag=11.5, top_cornice=False, seed=421
    )
    for wcx, whw in ((17.0, 2.8), (31.5, 3.8), (46.0, 2.8)):
        for x in range(int(wcx - whw - 1), int(wcx + whw + 2)):
            adx = abs(x - wcx)
            if adx > whw + 1.0:
                continue
            sag_x = 11.5 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))
            wy0 = int(round(4.5 + sag_x))
            wy1 = min(29, int(round(17.5 + sag_x)))
            for y in range(max(2, wy0 - 2), min(31, wy1 + 2)):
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
        {"id": "rs_tower_arcane_shaft_4w", "name": "대마도사 천문탑 3층 원통형 비전 룬창 탑신", "role": "tower_shaft", "w": 4, "h": 2},
        im_as,
    ))

    # -----------------------------------------------------------------------
    # 10. rs_wall_arcane_cylinder_2f_4w (4x2 = 64x32, tower_shaft)
    #     2F Cylindrical Star-Library Drum with Twin Wide Arched Orrery Windows +
    #     Central Gilded Sun-Moon Relief! Distinct rhythm from 3F (zero copy-paste)!
    # -----------------------------------------------------------------------
    im_ac2 = B2.new_canvas(4, 2)  # 64x32
    px_ac2 = im_ac2.load()
    B2._draw_cylinder_drum_segment(
        px_ac2, 64, 32, y_start=0, y_end=31, cx=31.5, R=24.5, B_sag=11.5, top_cornice=True, seed=425
    )
    # Twin Wide Arched Star-Chart Windows at `x=21.5` & `x=41.5` + Central Gilded Celestial Compass (`x=31.5`)
    for wcx, whw in ((21.0, 3.6), (42.0, 3.6)):
        for x in range(int(wcx - whw - 1), int(wcx + whw + 2)):
            adx = abs(x - wcx)
            if adx > whw + 0.9:
                continue
            sag_x = 11.5 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))
            wy0 = int(round(6.0 + sag_x))
            wy1 = min(29, int(round(18.0 + sag_x)))
            for y in range(max(3, wy0 - 2), min(31, wy1 + 2)):
                if y < wy0:
                    if math.hypot(x - wcx, wy0 - y) <= whw + 0.8:
                        B2.put(px_ac2, 64, 32, x, y, GD[1] if math.hypot(x - wcx, wy0 - y) <= 1.5 else (GY[25] if x < wcx else GY[15]))
                elif y <= wy1:
                    if adx >= whw - 0.3:
                        B2.put(px_ac2, 64, 32, x, y, GY[25] if x < wcx else GY[14])
                    elif abs(x - wcx) <= 0.6 or int(round(y - sag_x)) == 12:
                        B2.put(px_ac2, 64, 32, x, y, GD[0])
                    else:
                        B2.put(px_ac2, 64, 32, x, y, TL[1] if (x < wcx and (x + y) % 3 == 0) else (BL[6] if x < wcx else BL[4]))
                else:
                    B2.put(px_ac2, 64, 32, x, y, GY[24] if y == wy1 + 1 else GY[10])

    # Central Gilded Sun-Moon Astrolabe Emblem (`cx=31.5, y=18..24`)
    for y in range(17, 25):
        for x in range(29, 35):
            d = math.hypot(x - 31.5, y - 20.5)
            if d <= 2.3:
                B2.put(px_ac2, 64, 32, x, y, GD[1] if d <= 1.2 else GD[0])

    out.append((
        {"id": "rs_wall_arcane_cylinder_2f_4w", "name": "대마도사 천문탑 2층 성좌도서관 원통 탑신", "role": "tower_shaft", "w": 4, "h": 2},
        im_ac2,
    ))

    # -----------------------------------------------------------------------
    # 11. rs_base_arcane_buttress_4w (4x2 = 64x32, tower_base, projection="radial_34", grounded=True)
    #     Flared 3/4 Cylindrical Granite & Limestone Observatory Base + 3 Sculpted Arcane
    #     Buttress Spurs & Glowing Cyan Rune Relief Tablets — ZERO Military Arrow-Slits!
    # -----------------------------------------------------------------------
    im_ab = B2.build_sl_base_cylinder_4w().copy()
    px_ab = im_ab.load()
    # Erase the fortress `+` arrow-slits on `sl_base_cylinder_4w` by repainting clean curved ashlar on upper drum (`y=0..21`)
    B2._draw_cylinder_drum_segment(
        px_ab, 64, 32, y_start=0, y_end=19, cx=31.5, R=24.5, B_sag=10.5, top_cornice=True, seed=429
    )
    # Paint 3 Sculpted Arcane Limestone Buttress Spurs & Glowing Cyan-Gold Rune Relief Tablets (`x=14, 31.5, 49`)!
    for rcx, rhw, is_center in ((15.5, 2.5, False), (31.5, 3.5, True), (47.5, 2.5, False)):
        for x in range(int(rcx - rhw - 1), int(rcx + rhw + 2)):
            adx = abs(x - rcx)
            if adx > rhw + 0.6:
                continue
            sag_b = 9.5 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 25.0) ** 2))
            ry0 = int(round(4.0 + sag_b))
            ry1 = min(26, int(round(15.0 + sag_b)))
            for y in range(ry0, ry1 + 1):
                if y in (ry0, ry0 + 1):
                    c = GD[1] if x <= rcx else GD[0]
                elif adx >= rhw - 0.5:
                    c = GY[25] if x < rcx else GY[12]
                elif ry0 + 3 <= y <= ry1 - 2 and adx <= (1.6 if is_center else 1.0):
                    # Glowing carved cyan mana rune stele inset into observatory base!
                    c = GY[25] if (y == ry0 + 4 and x <= rcx) else (TL[1] if (y - ry0) % 2 == 1 else BL[6])
                else:
                    c = PL[12] if x < rcx else GY[18]
                B2.put(px_ab, 64, 32, x, y, c)

    out.append((
        {
            "id": "rs_base_arcane_buttress_4w",
            "name": "대마도사 천문탑 3/4 원통형 룬부조 석축 기단 4w",
            "role": "tower_base",
            "w": 4,
            "h": 2,
            "projection": "radial_34",
            "minEllipseSagPx": 7,
            "minEllipseRatio": 0.25,
            "grounded": True,
        },
        im_ab,
    ))

    # -----------------------------------------------------------------------
    # 12. rs_gable_arcane_orrery_4w (4x2 = 64x32, gable_front)
    #     Forward-Stepping West Grimoire Wing Gable + Golden Celestial Orrery Relief!
    # -----------------------------------------------------------------------
    im_go = B2.build_sl_gable_front_4w().copy()
    px_go = im_go.load()
    # Crown apex with glowing cyan-gold arcane crystal finial (`x=30..33, y=0..3`)
    B2.hline(px_go, 64, 32, 31, 32, 0, TL[1])
    B2.hline(px_go, 64, 32, 30, 33, 1, GD[1])
    B2.hline(px_go, 64, 32, 31, 32, 2, GD[0])
    # Sculpted Recessed Starfield Medallion & Golden Planetary Orrery Rings (`cx=31.5, cy=18.5, r=8.2`)
    for y in range(10, 28):
        for x in range(22, 42):
            dx, dy = x - 31.5, (y - 18.5) * 1.12
            d = math.hypot(dx, dy)
            if 7.3 <= d <= 8.6:
                B2.put(px_go, 64, 32, x, y, GD[1] if (dx + dy < 0) else TC[18])
            elif d < 7.3:
                on_orbit = abs(d - 4.6) <= 0.65 or abs(dx * 0.65 + dy * 0.9) <= 0.65
                if d <= 1.8:
                    c = GY[25] if d <= 0.9 else TL[1]
                elif on_orbit:
                    c = GD[1] if dx < 0 else GD[0]
                else:
                    c = BL[7] if (int(x + y * 3) % 7 == 0) else (BL[5] if dx < 0 else BL[2])
                B2.put(px_go, 64, 32, x, y, c)

    out.append((
        {"id": "rs_gable_arcane_orrery_4w", "name": "대마도사 서측 마도서익랑 혼천의 박공 4w", "role": "gable_front", "w": 4, "h": 2},
        im_go,
    ))

    # -----------------------------------------------------------------------
    # 13. rs_addon_arcane_spirelet (2x2 = 32x32, prop_addon)
    #     Rooftop Indigo-Slate & Gold Alchemical Ventilator Spirelet + Armillary Finial!
    # -----------------------------------------------------------------------
    im_sp = B2.new_canvas(2, 2)  # 32x32
    px_sp = im_sp.load()
    # Armillary finial (`y=1..6, cx=15.5`)
    B2.vline(px_sp, 32, 32, 15, 1, 6, GD[1])
    B2.vline(px_sp, 32, 32, 16, 1, 6, GD[0])
    for y in range(2, 6):
        for x in range(13, 19):
            if 1.6 <= math.hypot(x - 15.5, y - 3.8) <= 2.6:
                B2.put(px_sp, 32, 32, x, y, GD[1] if x <= 15 else TC[20])
    B2.put(px_sp, 32, 32, 15, 4, TL[1])
    # Steep octagonal indigo-slate spirelet cap (`y=7..19, x=5..26`)
    for y in range(7, 20):
        hw_s = 1.5 + ((y - 7) / 12.0) * 9.0
        xl, xr = int(round(15.5 - hw_s)), int(round(15.5 + hw_s))
        for x in range(xl, xr + 1):
            if y == 19:
                c = GD[1] if x < 16 else TC[18]
            elif x in (xl, xr):
                c = BL[6] if x == xl else BL[1]
            else:
                c = B2.slate_scale_pixel(x, y, tone=(1 if x < 15 else -1), seed=441)
            B2.put(px_sp, 32, 32, x, y, c)
    # Lantern louver drum + bronze roof saddle (`y=20..29, x=8..23`)
    for y in range(20, 30):
        for x in range(8, 24):
            if y in (20, 27):
                c = GY[25] if x < 16 else GY[18]
            elif y in (28, 29):
                c = TC[21] if y == 28 else TC[13]
            elif 22 <= y <= 26 and x in (11, 12, 15, 16, 19, 20):
                c = TL[1] if y <= 24 else BL[5]
            else:
                c = PL[12] if x < 16 else GY[17]
            B2.put(px_sp, 32, 32, x, y, c)

    out.append((
        {"id": "rs_addon_arcane_spirelet", "name": "대마도사 본관 지붕 혼천의 소첨탑", "role": "prop_addon", "w": 2, "h": 2},
        im_sp,
    ))

    # -----------------------------------------------------------------------
    # 14. rs_shadow_spire_seam_5h (1x5 = 16x80, prop_addon, grounded=True)
    #     3/4 Vertical Ambient-Occlusion Cast Shadow & Sconce Strip (`x=9, y=4..8`)
    #     where the Recessed Sanctum Wall meets the Protruding Round Observatory Spire!
    # -----------------------------------------------------------------------
    im_sh = B2.new_canvas(1, 5)  # 16x80
    px_sh = im_sh.load()
    for y in range(80):
        # Fill `x=0..10` (`px 144..154`, overlapping `dx=7..10` behind the spire) with shaded ashlar, cornice (`y=32..47`), & plinth (`y=48..79`)!
        for x in range(0, 11):
            in_ao = x >= 5  # 3px deep 3/4 vertical AO cast shadow (`x=5..7` = `px 149..151`) right next to cylinder (`px 151`)!
            if 32 <= y <= 47:
                # Row `y=6` (`32..47`): cornice continuation in shadow
                if y in (32, 33):
                    c = GY[18] if not in_ao else GY[10]
                elif y in (34, 35):
                    c = GY[14] if not in_ao else GY[7]
                else:
                    c = B2.ashlar_wall_pixel(x, y, shade=(-1 if not in_ao else -2), seed=443)
            elif y >= 76:
                c = GY[2] if y >= 78 else GY[5]
            elif y >= 72:
                c = GY[8] if not in_ao else GY[4]
            else:
                c = B2.ashlar_wall_pixel(x, y, shade=(-1 if not in_ao else -2), seed=443)
            if x in (6, 7) and y < 78:
                c = GY[5] if x == 7 else GY[8]
            B2.put(px_sh, 16, 80, x, y, c)

    out.append((
        {
            "id": "rs_shadow_spire_seam_5h",
            "name": "대마도사 본관-원형첨탑 접합부 입체 음영벽 5h",
            "role": "prop_addon",
            "w": 1,
            "h": 5,
            "grounded": True,
        },
        im_sh,
    ))

    # -----------------------------------------------------------------------
    # 15. rs_pedestal_arcane_lantern_2w (2x1 = 32x16, prop_addon, grounded=True)
    #     Forecourt Carved Limestone Cheek Pedestal + Glowing Cyan Mana Lantern at `(8, 9)`
    #     extending `25px` (`x=0..24` = `px 128..152`) behind `rs_base_arcane_buttress_4w` (`px 151..200`)
    #     so ZERO grass gap exists between `sl_portal_stair_4w` and the round spire base!
    # -----------------------------------------------------------------------
    im_pl = B2.new_canvas(2, 1)  # 32x16
    px_pl = im_pl.load()
    for y in range(0, 16):
        for x in range(0, 26):
            in_ao = x >= 20  # 3/4 vertical AO shadow right next to round cylinder base (`x=23`)!
            if y >= 14:
                c = GY[2] if y == 15 else GY[5]
            elif y in (6, 7):
                c = (GY[25] if y == 6 else PL[10]) if not in_ao else GY[9]
            elif y < 6:
                c = (PL[10] if x < 12 else GY[15]) if not in_ao else GY[7]
            else:
                c = (PL[12] if x < 11 else GY[16]) if not in_ao else GY[8]
            B2.put(px_pl, 32, 16, x, y, c)
    # Brass & glowing cyan mana lantern perched on cheek pedestal (`x=5..10, y=1..6`)
    B2.hline(px_pl, 32, 16, 5, 10, 1, GD[1])
    B2.rect(px_pl, 32, 16, 6, 2, 9, 5, TL[1])
    B2.put(px_pl, 32, 16, 7, 3, GY[25])
    B2.hline(px_pl, 32, 16, 5, 10, 6, TC[18])

    out.append((
        {
            "id": "rs_pedestal_arcane_lantern_2w",
            "name": "대마도사 현관 계단 옆 청록마력등 석조기단 2w",
            "role": "prop_addon",
            "w": 2,
            "h": 1,
            "grounded": True,
        },
        im_pl,
    ))

    # -----------------------------------------------------------------------
    # 16. rs_win_arcane_arch (2x2 = 32x32, window)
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
    # 17. rs_portal_arcane_sanctum (4x3 = 64x48, grand_portal)
    #     Pitched 3/4 Indigo-Slate & Gold Pediment Canopy + Drop Shadow +
    #     Outer Columns (`col_x = 2, 57`) leaving Unclipped Signboard Bay (`x=48..55`)!
    # -----------------------------------------------------------------------
    im_ap = B2.new_canvas(4, 3)  # 64x48
    px_ap = im_ap.load()
    for y in range(48):
        for x in range(64):
            B2.put(px_ap, 64, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=431))

    # Pitched 3/4 Indigo-Slate & Gold Triangular Pediment Hood (`y=0..11, x=1..62`) + Deep Under-Hood Shadow (`y=11..12`)!
    for x in range(1, 63):
        d_p = abs(x - 31.5) / 30.5
        y_top_p = int(round(d_p * 7.0))  # 0 at center apex -> 7 at eaves!
        for y in range(y_top_p, 11):
            if y == y_top_p:
                c = GD[1] if x < 32 else GD[0]
            elif y == y_top_p + 1:
                c = GY[25] if x < 32 else PL[10]
            elif y <= y_top_p + 4:
                c = TL[1] if (y == y_top_p + 3 and x % 7 == 3) else B2.slate_scale_pixel(x, y, tone=(1 if x < 32 else -1), seed=433)
            elif y == 9:
                c = GY[25] if x < 32 else GY[22]
            else:
                c = PL[10] if x % 4 != 3 else GY[14]
            B2.put(px_ap, 64, 48, x, y, c)
    # Golden astrolabe star in pediment tympanum (`cx=31.5, cy=5.5`) + crisp 2px cast shadow (`y=11..12`)
    B2.rect(px_ap, 64, 48, 30, 4, 33, 7, GD[1])
    B2.rect(px_ap, 64, 48, 31, 5, 32, 6, TL[1])
    B2.hline(px_ap, 64, 48, 2, 61, 11, GY[6])
    B2.hline(px_ap, 64, 48, 4, 59, 12, GY[9])

    # Twin Cylindrical Limestone Columns at outer edges (`col_x = 2` -> `x=2..7`, `col_x = 57` -> `x=57..62`)!
    B2._draw_cylindrical_column(px_ap, 64, 48, 2, 11, 43)
    B2._draw_cylindrical_column(px_ap, 64, 48, 57, 11, 43)

    # Glowing Cyan Mana Sconce on Left Pier (`x=9..11, y=17..22`) & Unclipped Brass Astrolabe Signboard on Right Pier (`x=48..55, y=21..29`)!
    B2.rect(px_ap, 64, 48, 9, 17, 11, 21, TL[1])
    B2.put(px_ap, 64, 48, 10, 16, GY[25])
    B2.hline(px_ap, 64, 48, 9, 11, 22, GD[1])

    B2.rect(px_ap, 64, 48, 48, 21, 55, 29, TC[12])
    B2.hline(px_ap, 64, 48, 48, 55, 21, GD[0])
    B2.rect(px_ap, 64, 48, 49, 22, 54, 28, BL[4])
    B2.rect(px_ap, 64, 48, 51, 24, 52, 26, TL[1])
    B2.hline(px_ap, 64, 48, 50, 53, 25, GD[1])

    # Central Pointed Arcane Portal Arch & Rune-Inlaid Walnut Double Doors (`x=14..47, y=12..43`)
    acx = 30.5
    for y in range(12, 44):
        hw_a = (3.0 + (((y - 12) / 11.0) ** 0.75) * 12.0) if y < 23 else 15.0
        for x in range(13, 48):
            adx = abs(x - acx)
            if hw_a < adx <= hw_a + 2.0:
                B2.put(px_ap, 64, 48, x, y, GY[25] if x < acx else GY[18])
            elif adx <= hw_a:
                if y < 23:
                    r_orb = math.hypot(x - acx, (22 - y) * 1.15)
                    if r_orb <= 2.3:
                        c = GY[25] if r_orb <= 1.1 else TL[1]
                    elif abs(r_orb - 5.0) <= 0.85 or abs(r_orb - 8.8) <= 0.85:
                        c = GD[1] if x < acx else GD[0]
                    else:
                        c = TL[1] if (x + y) % 4 == 0 else (BL[6] if x < acx else BL[4])
                    B2.put(px_ap, 64, 48, x, y, c)
                elif y in (23, 24):
                    B2.put(px_ap, 64, 48, x, y, GD[0] if y == 23 else GY[9])
                else:
                    if x in (15, 45) or y == 25:
                        c = BL[1]
                    elif x in (30, 31):
                        c = TL[1] if (29 <= y <= 35) else (GD[1] if x == 30 else TC[6])
                    elif (20 <= x <= 25 or 35 <= x <= 40) and (28 <= y <= 38):
                        on_diam = abs(x - (22.5 if x < 30 else 37.5)) + abs(y - 33) <= 3.6
                        c = TL[1] if abs(abs(x - (22.5 if x < 30 else 37.5)) + abs(y - 33) - 2.8) <= 0.8 else (BL[5] if on_diam else TC[12])
                    else:
                        c = TC[14] if x < 30 else TC[10]
                    B2.put(px_ap, 64, 48, x, y, c)

    B2._paint_dark_ground_plinth(px_ap, 64, 48, 0, 6)
    B2._paint_dark_ground_plinth(px_ap, 64, 48, 56, 63)
    for y_m in range(44, 48):
        for x_m in range(7, 56):
            c_m = GY[25] if y_m == 44 else (PL[12] if y_m == 45 else (PL[10] if y_m == 46 else GY[22]))
            B2.put(px_ap, 64, 48, x_m, y_m, c_m)

    out.append((
        {"id": "rs_portal_arcane_sanctum", "name": "대마도사 마법학회 박공캐노피·룬문양 현관 포털", "role": "grand_portal", "w": 4, "h": 3},
        im_ap,
    ))

    # -----------------------------------------------------------------------
    # 18. rs_balustrade_crystal_4w (4x1 = 64x16, wall_fence, grounded=True — C8=0!)
    #     100% Contiguous Paved Marble Terrace Deck (`y=0..5`) + Vase Balustrade (`y=6..15`)
    #     + 3 Glowing Levitating Cyan Mana Crystals! Flush at `y=9` with `sl_portal_stair_4w`!
    # -----------------------------------------------------------------------
    im_bc = B2.new_canvas(4, 1)  # 64x16
    px_bc = im_bc.load()
    # 1. Solid Sunlit Diamond-Inlaid Marble Terrace Deck (`y=0..5, x=2..63` — ZERO grass gap below `y=8` plinth!)
    for y in range(0, 6):
        for x in range(2, 64):
            if y == 0:
                c = GY[14]  # subtle 1px wall-base contact crease
            elif (x + y) % 8 == 0:
                c = GY[25]
            else:
                c = PL[12] if y <= 2 else PL[10]
            B2.put(px_bc, 64, 16, x, y, c)

    # 2. Carved Limestone Vase Balustrade & Grounded Dark Granite Plinth (`y=6..15, x=2..63`, P8 `botLum <= 55`)
    B2.hline(px_bc, 64, 16, 2, 63, 6, GY[25])
    B2.hline(px_bc, 64, 16, 2, 63, 7, PL[12])
    for y in range(8, 12):
        for x in range(2, 64):
            m = x % 4
            c = GY[25] if m == 1 else (PL[10] if m == 2 else (GY[18] if (m == 0 and y in (9, 10)) else GY[7]))
            B2.put(px_bc, 64, 16, x, y, c)
    B2.hline(px_bc, 64, 16, 2, 63, 12, GY[24])
    B2.hline(px_bc, 64, 16, 2, 63, 13, GY[10])
    B2.hline(px_bc, 64, 16, 2, 63, 14, GY[5])
    B2.hline(px_bc, 64, 16, 2, 63, 15, GY[2])

    # 3. Three Carved Newel Piers + Golden Braziers + Luminous Cyan Mana Crystals (`pcx = 10, 32, 54`)
    for pcx_i in (10, 32, 54):
        B2.rect(px_bc, 64, 16, pcx_i - 2, 6, pcx_i + 2, 13, GY[24])
        B2.vline(px_bc, 64, 16, pcx_i - 2, 6, 13, GY[25])
        B2.vline(px_bc, 64, 16, pcx_i + 2, 6, 13, GY[15])
        B2.hline(px_bc, 64, 16, pcx_i - 2, pcx_i + 2, 5, GD[1])
        # Faceted cyan mana crystal hovering above golden brazier (`y=0..4`)
        for cy_k in range(0, 5):
            hw_k = 1 if cy_k in (0, 4) else 2
            for dx_k in range(-hw_k, hw_k + 1):
                c_k = GY[25] if (dx_k <= 0 and cy_k <= 2) else (TL[1] if dx_k <= 0 else BL[6])
                B2.put(px_bc, 64, 16, pcx_i + dx_k, cy_k, c_k)

    out.append((
        {
            "id": "rs_balustrade_crystal_4w",
            "name": "대마도사 부유 비전수정 포장석 테라스 난간 4w",
            "role": "wall_fence",
            "w": 4,
            "h": 1,
            "grounded": True,
        },
        im_bc,
    ))

    # -----------------------------------------------------------------------
    # 19b. rs_stair_arcane_sanctum_4w (4x1 = 64x16, terrace_stair, grounded=True — C6!)
    #      Full-Width (`x=0..63`, ZERO side grass slivers!) White-Marble & Cyan-Rune
    #      4-Step Sanctum Stair joining `rs_balustrade_crystal_4w` & `rs_pedestal_arcane_lantern_2w`!
    # -----------------------------------------------------------------------
    im_ast = B2.new_canvas(4, 1)  # 64x16
    px_ast = im_ast.load()
    for y in range(16):
        sy = y % 4
        for x in range(64):
            if x <= 9 or x >= 54:
                is_l = x <= 9
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = GY[5]
                elif y == 13:
                    c = GY[10]
                elif y in (0, 6):
                    c = GY[25] if is_l else GY[22]
                else:
                    c = PL[12] if is_l else GY[17]
            elif 29 <= x <= 34:
                # Subtle inlaid cyan-gold arcane threshold runner down center of marble steps
                if y == 15:
                    c = GY[2]
                elif y == 14:
                    c = BL[1]
                elif x in (29, 34):
                    c = GD[1] if sy == 0 else GD[0]
                else:
                    c = TL[1] if sy == 0 else (BL[6] if sy in (1, 2) else BL[3])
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
            B2.put(px_ast, 64, 16, x, y, c)
    for nx in (4, 57):
        B2.rect(px_ast, 64, 16, nx, 8, nx + 2, 10, GD[1])
        B2.put(px_ast, 64, 16, nx + 1, 9, TL[1])

    out.append((
        {
            "id": "rs_stair_arcane_sanctum_4w",
            "name": "대마도사 마법학회 청록룬·백대리석 4단 정문계단 4w",
            "role": "terrace_stair",
            "w": 4,
            "h": 1,
            "grounded": True,
        },
        im_ast,
    ))

    return out


# ===========================================================================
# 3. Adventurer Grand Guildhall Parts (`rs_skybridge_guild_arch` 4x6,
#    `rs_portal_guild_crest` 4x4, `rs_arcade_quest_board` 4x3)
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
    # 19. rs_skybridge_guild_arch (4x6 = 64x96, skybridge, grounded=True — P6!)
    #     Elevated 3F/Upper-2F Covered Tudor Skybridge (`y=5..10`) over a SOARING
    #     `44px wide x 52px tall` (`3.25` tiles clear headroom >> `24x32` Actor1!)
    #     Vaulted Stone Carriage & Adventurer Breezeway!
    # -----------------------------------------------------------------------
    cv_sb = Canvas(4, 6, pal)  # 64x96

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

    # B. Elevated Half-Timber & Leaded-Glass Adventurer Gallery (`y=10..29, x=0..63`)
    B1.paint_oak_beam_h(cv_sb, 0, 63, 10, thickness=3)
    B1.paint_plaster_panel(cv_sb, 0, 13, 63, 26, seed=511, top_cast_shadow=True, left_cast_shadow=False)
    for px0 in (0, 13, 29, 32, 48, 61):
        B1.paint_oak_post_v(cv_sb, px0, 10, 29, width=3)
    B1.paint_oak_brace_diag(cv_sb, 3, 25, 11, 14, plaster_shadow=True)
    B1.paint_oak_brace_diag(cv_sb, 60, 25, 52, 14, plaster_shadow=True)

    for wx0 in (16, 36):
        cv_sb.rect(wx0, 14, wx0 + 11, 24, tc[7])
        cv_sb.rect(wx0 + 1, 15, wx0 + 10, 23, bl[2])
        cv_sb.vline(wx0 + 5, 14, 24, tc[13])
        cv_sb.hline(wx0 + 1, wx0 + 10, 19, tc[11])
        cv_sb.px(wx0 + 2, 16, bl[7])
        cv_sb.px(wx0 + 7, 16, gd[1])
        cv_sb.rect(wx0 + 2, 20, wx0 + 4, 22, gd[0])

    B1.paint_oak_beam_h(cv_sb, 0, 63, 27, thickness=4)

    # Central Golden Compass-Shield Medallion (`x=27..36, y=15..26`)
    for y in range(15, 27):
        hw_s = 4 if y < 23 else max(0, 26 - y)
        for x in range(31 - hw_s, 33 + hw_s):
            on_rim = (x in (31 - hw_s, 32 + hw_s)) or y == 15
            on_star = (x in (31, 32) and 17 <= y <= 24) or (y == 20 and 29 <= x <= 34)
            cv_sb.px(x, y, gd[1] if (on_rim or on_star) else (rd[13] if x <= 31 else bl[5]))

    # C. Monumental High-Vaulted Stone Archway & Grounded Rusticated Piers (`y=31..95`)
    #    Piers `x=0..9` & `x=54..63` -> `44px` wide x `52px` tall (`y=43..95`) clear opening!
    B1.paint_stone_wall_1f(cv_sb, 0, 31, 9, 95, seed=517, with_plinth=True, top_shadow=True)
    B1.paint_stone_wall_1f(cv_sb, 54, 31, 63, 95, seed=519, with_plinth=True, top_shadow=True)

    # Moulded stone impost capitals at `y=54..55` (`40px` above ground!) + warm guild lanterns at `y=62..67`
    for px0, px1 in ((0, 9), (54, 63)):
        cv_sb.hline(px0, px1, 54, gy[25] if px0 == 0 else gy[22])
        cv_sb.hline(px0, px1, 55, gy[14])
        cv_sb.hline(px0, px1, 74, gy[20])
        lx_p = 4 if px0 == 0 else 57
        cv_sb.hline(lx_p, lx_p + 2, 61, gy[5])
        cv_sb.rect(lx_p, 62, lx_p + 2, 66, gd[1])
        cv_sb.px(lx_p + 1, 64, gy[25])
        cv_sb.hline(px0, px1, 92, gy[15])
        cv_sb.hline(px0, px1, 93, gy[8])
        cv_sb.hline(px0, px1, 94, gy[4])
        cv_sb.hline(px0, px1, 95, gy[1])

    # High semicircular-pointed stone arch (`arch_y = 40` crown -> `54` imposts, `3px` recessed barrel-vault soffit -> `y=43` clear crown!)
    for x in range(10, 54):
        nx = (x - 31.5) / 22.5
        arch_y = int(round(40.0 + 14.0 * (nx * nx)))
        for y in range(31, min(58, arch_y + 3)):
            if y < arch_y - 3:
                j_sp = (y in (35, 40, 45, 50)) or ((x + (y // 4) * 3) % 6 == 0)
                col = gy[9] if y == 31 else (gy[13] if j_sp else (gy[19] if x < 32 else gy[15]))
                cv_sb.px(x, y, col)
            elif y < arch_y:
                v_seg = int((x + y) // 3)
                col = (gy[24] if x < 32 else gy[20]) if v_seg % 2 == 0 else (pl[10] if x < 32 else gy[16])
                if x in (30, 31, 32, 33) and y <= 40:
                    col = gd[1] if y <= 37 else gy[25]
                cv_sb.px(x, y, col)
            else:
                cv_sb.px(x, y, gy[8] if y == arch_y else (gy[5] if x < 32 else gy[3]))

    # Hanging Crimson & Royal-Blue Adventurer Guild Banners on upper bridge spandrels (`y=30..45`, clear of archway!)
    for bx0, bcol1, bcol2 in ((11, rd[14], rd[8]), (49, bl[6], bl[4])):
        cv_sb.hline(bx0 - 1, bx0 + 4, 30, gd[1])
        for by in range(31, 45):
            for dx in range(4):
                if by == 44 and dx in (1, 2):
                    continue
                on_emblem = (by in (36, 37) and dx in (1, 2))
                cv_sb.px(bx0 + dx, by, gd[1] if on_emblem else (bcol1 if dx <= 1 else bcol2))

    out.append((
        {
            "id": "rs_skybridge_guild_arch",
            "name": "모험가 대길드 고층 문장배너·대아치 스카이브리지 4x6",
            "role": "skybridge",
            "w": 4,
            "h": 6,
            "grounded": True,
        },
        cv_sb.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 20. rs_portal_guild_crest (4x4 = 64x64, grand_portal, grounded=True)
    #     Upgraded from `4x3` -> `4x4` (`y=7..10`) so the Stone Portal Archway is
    #     `43px` tall (`y=19..61`) and the Double Oak Doors are `34px` tall (`y=28..61`
    #     > `30px` Actor1 sprite!) under the Pitched Timber Gable & Crossed-Swords Crest!
    # -----------------------------------------------------------------------
    cv_gp = Canvas(4, 4, pal)  # 64x64
    B1.paint_plaster_panel(cv_gp, 0, 0, 63, 28, seed=521, top_cast_shadow=True, left_cast_shadow=False)
    for px0 in (0, 14, 47, 61):
        B1.paint_oak_post_v(cv_gp, px0, 0, 29, width=3)
    B1.paint_oak_beam_h(cv_gp, 0, 63, 29, thickness=3)
    B1.paint_stone_wall_1f(cv_gp, 0, 32, 63, 63, seed=523, quoins_left=True, quoins_right=True, with_plinth=True, top_shadow=True)

    # Projecting Pitched Terracotta & Dark-Oak Timber Entrance Gable Hood (`y=2..17, x=8..55`)
    for x in range(8, 56):
        d = abs(x - 31.5) / 23.5
        ey = 2 + int(round(d * 12))
        r_top = max(0, ey - 3)
        for y in range(r_top, ey):
            cv_gp.px(x, y, (gd[1] if x in (31, 32) and y <= 1 else (tc[21] if x < 32 else tc[15])) if y == r_top else (rd[13] if x < 32 else rd[9]))
        for y in range(ey, 18):
            if y in (ey, ey + 1):
                cv_gp.px(x, y, tc[16] if x < 32 else tc[9])
            elif y == 17:
                cv_gp.px(x, y, gy[5])
            else:
                cv_gp.px(x, y, tc[6] if (x in (9, 54) or y == 16) else (pl[10] if x < 32 else pl[7]))

    # Heroic Crossed-Swords & Royal Shield Crest (`cx=31.5, cy=14.5`)
    for i in range(-9, 9):
        for ox_s in (0, 1):
            cv_gp.px(31 + i + ox_s, 14 + i, gd[1] if i <= -5 else (gy[25] if ox_s == 0 else gy[17]))
            cv_gp.px(32 - i - ox_s, 14 + i, gd[1] if i <= -5 else (gy[25] if ox_s == 0 else gy[17]))
    for gx_c, gy_c in ((24, 9), (26, 7), (39, 9), (37, 7)):
        cv_gp.px(gx_c, gy_c, gd[1])
    for y in range(9, 21):
        hw_sh = 5 if y < 16 else max(0, 20 - y)
        for x in range(31 - hw_sh, 33 + hw_sh):
            if x in (31 - hw_sh, 32 + hw_sh) or y == 9:
                col = gd[1] if x <= 31 else gd[0]
            elif (x in (31, 32) and 11 <= y <= 18) or (y == 13 and 28 <= x <= 35):
                col = gd[1]
            else:
                col = rd[13] if x <= 31 else bl[5]
            cv_gp.px(x, y, col)

    # Brass Guild Signboard Plaque (`dx=3, dy=2` -> `x=50..59, y=35..44`)
    cv_gp.rect(50, 35, 59, 44, tc[8])
    cv_gp.hline(50, 59, 35, tc[17])
    cv_gp.rect(51, 36, 58, 43, bl[4])
    cv_gp.vline(54, 37, 42, gd[1])
    cv_gp.hline(52, 56, 39, gd[0])

    # Flanking Warm Brass Adventurer Lanterns (`x=7..10, y=36..41` & `x=52..55, y=47..52`)
    for lx0, ly0 in ((7, 36), (52, 47)):
        cv_gp.hline(lx0, lx0 + 3, ly0, gy[5])
        cv_gp.rect(lx0, ly0 + 1, lx0 + 3, ly0 + 4, gd[1])
        cv_gp.rect(lx0 + 1, ly0 + 2, lx0 + 2, ly0 + 3, gy[25])
        cv_gp.hline(lx0, lx0 + 3, ly0 + 5, tc[12])

    # Tall `42px` Stone Portal Archway (`y=20..61`) & `34px`-Tall Double Iron-Bound Oak Doors (`y=28..61`)!
    for y in range(20, 62):
        hw_g = (5.5 + (((y - 20) / 9.0) ** 0.72) * 11.5) if y < 29 else 17.0
        for x in range(12, 51):
            adx = abs(x - 31.5)
            if hw_g < adx <= hw_g + 2.4:
                cv_gp.px(x, y, gy[24] if x < 32 else gy[16])
            elif adx <= hw_g:
                if y < 27:
                    cv_gp.px(x, y, gd[1] if (adx < 2.2 and y in (22, 23)) else (tl[1] if (x + y) % 3 == 0 else bl[4]))
                elif y == 27:
                    cv_gp.px(x, y, tc[16])
                else:
                    if x in (15, 48) or y == 28:
                        col = tc[4]
                    elif x in (31, 32):
                        col = tc[18] if x == 31 else tc[3]
                    elif y in (33, 44, 55) and 17 <= x <= 46:
                        col = gd[1] if (x % 4 == 0) else gy[15]
                    elif x in (27, 36) and 46 <= y <= 48:
                        col = gd[1]
                    else:
                        col = tc[14] if ((x % 3 == 1) and x < 31) else (tc[11] if x < 31 else tc[8])
                    cv_gp.px(x, y, col)

    cv_gp.hline(14, 49, 60, gy[22])
    cv_gp.hline(14, 49, 61, gy[15])
    cv_gp.hline(0, 63, 62, gy[5])
    cv_gp.hline(14, 49, 62, gy[9])
    cv_gp.hline(0, 63, 63, gy[1])

    out.append((
        {
            "id": "rs_portal_guild_crest",
            "name": "왕립 모험가 대길드 목골박공·교차검 대문 4x4",
            "role": "grand_portal",
            "w": 4,
            "h": 4,
            "grounded": True,
        },
        cv_gp.to_image(),
    ))

    # -----------------------------------------------------------------------
    # 21. rs_arcade_quest_board (4x3 = 64x48, arcade_bay, grounded=True)
    #     Upgraded from `4x2` -> `4x3` (`y=9..11`) so the Open Timber-and-Stone
    #     Quest-Board & Cartography Loggia has `39px` clear headroom (`y=5..43` >> 30px Actor1)!
    # -----------------------------------------------------------------------
    cv_qb = Canvas(4, 3, pal)  # 64x48
    B1.paint_oak_beam_h(cv_qb, 0, 63, 0, thickness=4, peg_step=8, peg_offset=3)
    cv_qb.rect(0, 4, 63, 41, gy[3])
    for y in range(42, 48):
        for x in range(64):
            cv_qb.px(x, y, gy[1] if y == 47 else (gy[4] if y == 46 else (gy[8] if (x + y) % 5 == 0 else gy[11])))

    # Warm Brass Hanging Lanterns inside the high-ceilinged loggia (`x=17, 46`, `y=5..10`)
    for lx_q in (17, 45):
        cv_qb.vline(lx_q, 4, 6, gy[9])
        cv_qb.rect(lx_q - 1, 7, lx_q + 1, 10, gd[1])
        cv_qb.px(lx_q, 8, gy[25])

    # Left Bay (`x=7..27, y=13..36`): Tall Grand Oak Quest & Bounty Notice Board
    cv_qb.rect(7, 13, 27, 35, tc[15])
    cv_qb.rect(8, 14, 26, 34, tc[7])
    notices = (
        (9, 15, 13, 21, pl[12], rd[2]),
        (15, 15, 20, 22, gd[1], rd[14]),
        (22, 16, 25, 21, gy[24], bl[6]),
        (10, 24, 14, 31, pl[11], rd[2]),
        (16, 25, 20, 32, gy[25], gr[2]),
        (22, 24, 25, 30, pl[10], rd[14]),
    )
    for nx0, ny0, nx1, ny1, pcol, scol in notices:
        cv_qb.rect(nx0, ny0, nx1, ny1, pcol)
        cv_qb.px((nx0 + nx1) // 2, ny0, gd[0])
        cv_qb.px(nx1 - 1, ny1 - 1, scol)

    # Right Bay (`x=36..56`): 3/4 Oak Cartography Table (`y=32..42`) + Brass Terrestrial Globe (`y=26..41`)
    cv_qb.rect(36, 32, 49, 35, tc[18])
    cv_qb.hline(36, 49, 32, tc[22])
    cv_qb.rect(38, 32, 46, 34, pl[12])
    cv_qb.px(40, 33, gr[3])
    cv_qb.px(43, 33, bl[6])
    cv_qb.px(44, 33, rd[2])
    cv_qb.vline(37, 36, 42, tc[10])
    cv_qb.vline(48, 36, 42, tc[8])
    for gy_g in range(28, 35):
        for gx_g in range(51, 57):
            if math.hypot(gx_g - 53.5, gy_g - 31.0) <= 2.8:
                cv_qb.px(gx_g, gy_g, gr[4] if (gx_g + gy_g) % 3 == 0 else (tl[1] if gx_g <= 53 else bl[5]))
    cv_qb.vline(53, 35, 41, gd[0])
    cv_qb.hline(51, 55, 41, tc[16])

    # Tall `38px` Foreground 3D Oak Columns + High Knee-Braces + Grounded Stone Plinths (`y=4..47`)
    B1.paint_oak_post_v(cv_qb, 1, 4, 41, width=5)
    B1.paint_oak_post_v(cv_qb, 29, 4, 41, width=6)
    B1.paint_oak_post_v(cv_qb, 58, 4, 41, width=5)
    B1.paint_knee_brace(cv_qb, 6, 8, +1, span=4)
    B1.paint_knee_brace(cv_qb, 28, 8, -1, span=4)
    B1.paint_knee_brace(cv_qb, 35, 8, +1, span=4)
    B1.paint_knee_brace(cv_qb, 57, 8, -1, span=4)
    B1.paint_stone_column_plinth(cv_qb, 1, 5, 42, 47, flare_left=1, flare_right=1)
    B1.paint_stone_column_plinth(cv_qb, 29, 6, 42, 47, flare_left=1, flare_right=1)
    B1.paint_stone_column_plinth(cv_qb, 58, 5, 42, 47, flare_left=1, flare_right=1)

    out.append((
        {
            "id": "rs_arcade_quest_board",
            "name": "모험가 대길드 고천장 의뢰 게시판·지도실 회랑 4x3",
            "role": "arcade_bay",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_qb.to_image(),
    ))

    return out


# ===========================================================================
# 4. Royal Paladin Sanctified Cloister Parts (`rs_crown_paladin_cupola_3w`,
#    `rs_shrine_paladin_font_5w`, `rs_step_paladin_font_3w`, `rs_col_paladin_pier`,
#    `rs_gable_paladin_wing_4w`, `rs_piloti_paladin_walk_2w`, `rs_portal_paladin_gate_3w`)
# ===========================================================================


def build_paladin_cloister_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    BL, GD, GY, PL, RD, TL, TC = B2.BL, B2.GD, B2.GY, B2.PL, B2.RD, B2.TL, B2.TC

    # -----------------------------------------------------------------------
    # 22. rs_crown_paladin_cupola_3w (3x3 = 48x48, crown, projection="pavilion_34")
    #     Upgraded with Corner Pinnacle Finials (`14px >= 12px` side eaves) + Twin
    #     Arched Sanctuary Belfry Openings with Gleaming Golden Bells!
    # -----------------------------------------------------------------------
    im_pc = B2.new_canvas(3, 3)  # 48x48
    w, h = im_pc.size
    px_pc = im_pc.load()

    B2.vline(px_pc, w, h, 23, 0, 4, GD[1])
    B2.vline(px_pc, w, h, 24, 0, 4, GD[0])
    B2.hline(px_pc, w, h, 20, 27, 2, GD[1])
    B2.put(px_pc, w, h, 20, 1, GD[0])
    B2.put(px_pc, w, h, 27, 1, GD[0])

    # Steeply pitched pavilion spire (`y=5..25`) + flanking limestone corner pinnacles (`x=2..5` & `x=42..45`, `y=12..25` = 14px!)
    for y in range(5, 26):
        hw = 1.5 + (((y - 5) / 20.0) ** 0.88) * 19.5
        xa, xb = max(3, int(round(23.5 - hw))), min(44, int(round(23.5 + hw)))
        fh_hw = 1.0 + ((y - 5) / 20.0) * 14.5
        f_lx, f_rx = 23.5 - fh_hw, 23.5 + fh_hw
        cy_s = (y - 5) % 4
        for x in range(xa, xb + 1):
            if y == 25:
                c = BL[1] if x > 33 else BL[5]
            elif abs(x - f_lx) <= 0.85:
                c = GD[1] if cy_s == 0 else TC[21]
            elif abs(x - f_rx) <= 0.85:
                c = GD[0] if cy_s == 0 else TC[16]
            elif x < f_lx:
                c = BL[6] if cy_s != 3 else BL[4]
            elif x > f_rx:
                c = BL[1] if (x == xb or cy_s == 3) else BL[3]
            else:
                c = BL[7] if (x == 19 and y in (12, 20)) else B2.slate_scale_pixel(x, y - 5, tone=0, seed=601)
            B2.put(px_pc, w, h, x, y, c)

    for is_l, pcx in ((True, 4), (False, 43)):
        B2.put(px_pc, w, h, pcx, 11, GD[1])
        for y in range(12, 26):
            for dx in (-2 if is_l else -1, -1, 0, 1, 2 if not is_l else 1):
                xx = pcx + dx
                if 2 <= xx <= 45:
                    c = GD[1] if y == 12 else (GY[25] if dx <= 0 else GY[15])
                    B2.put(px_pc, w, h, xx, y, c)

    # Moulded Cornice (`x=6..41, y=26..27`) & 32px Limestone Reliquary Lantern (`x=8..39, y=28..42`)
    B2.hline(px_pc, w, h, 6, 41, 26, GY[25])
    B2.hline(px_pc, w, h, 7, 40, 27, GY[11])
    for y in range(28, 43):
        for x in range(8, 40):
            if x in (8, 9):
                c = GY[25] if x == 8 else PL[12]
            elif x in (38, 39):
                c = GY[12] if x == 38 else GY[7]
            else:
                c = PL[10] if x < 26 else GY[19]
            B2.put(px_pc, w, h, x, y, c)

    # Twin Arched Belfry Openings (`x=12..19` & `x=28..35`, `y=30..40`) with Golden Bells + Central Sword-Cross Relief!
    for bx0, bx1 in ((12, 19), (28, 35)):
        bcx = (bx0 + bx1) / 2.0
        for y in range(30, 41):
            hw_b = 3.5 if y >= 33 else math.sqrt(max(0.0, 1.0 - ((33 - y) / 3.2) ** 2)) * 3.5
            for x in range(bx0, bx1 + 1):
                adx = abs(x - bcx)
                if hw_b < adx <= hw_b + 1.0:
                    B2.put(px_pc, w, h, x, y, GY[25] if x < bcx else GY[15])
                elif adx <= hw_b:
                    in_bell = (33 <= y <= 38) and (adx <= (1.2 if y < 35 else 2.2))
                    B2.put(px_pc, w, h, x, y, (GD[1] if x < bcx else GD[0]) if in_bell else BL[1])
        B2.hline(px_pc, w, h, bx0, bx1, 41, GY[24])
    B2.vline(px_pc, w, h, 23, 30, 40, GD[1])
    B2.vline(px_pc, w, h, 24, 30, 40, GD[0])
    B2.hline(px_pc, w, h, 21, 26, 33, GD[1])

    B2.hline(px_pc, w, h, 7, 40, 42, GY[24])
    B2.hline(px_pc, w, h, 6, 41, 43, TC[20])
    B2.hline(px_pc, w, h, 6, 41, 44, TC[12])

    out.append((
        {
            "id": "rs_crown_paladin_cupola_3w",
            "name": "성기사단 축성 수도원 황금검십자 종루 큐폴라 3w",
            "role": "crown",
            "w": 3,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 12,
        },
        im_pc,
    ))

    # -----------------------------------------------------------------------
    # 23. rs_shrine_paladin_font_5w (5x3 = 80x48, canopy_portal, grounded=True)
    # -----------------------------------------------------------------------
    im_sf = B2.new_canvas(5, 3)  # 80x48
    px_sf = im_sf.load()
    for y in range(48):
        for x in range(80):
            B2.put(px_sf, 80, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=607))

    B2.hline(px_sf, 80, 48, 0, 79, 0, GY[25])
    B2.hline(px_sf, 80, 48, 0, 79, 1, PL[12])
    for x in range(80):
        B2.put(px_sf, 80, 48, x, 2, GD[0] if x % 6 in (2, 3) else GY[22])
    B2.hline(px_sf, 80, 48, 0, 79, 3, GY[10])
    B2._paint_dark_ground_plinth(px_sf, 80, 48, 0, 79)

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

    for y in range(6, 43):
        hw_n = (3.5 + (((y - 6) / 10.0) ** 0.75) * 11.0) if y < 16 else 14.5
        for x in range(23, 57):
            adx = abs(x - 39.5)
            if hw_n < adx <= hw_n + 2.0:
                B2.put(px_sf, 80, 48, x, y, GY[25] if x < 40 else GY[18])
            elif adx <= hw_n:
                B2.put(px_sf, 80, 48, x, y, BL[4] if y < 22 else BL[1])
    B2.vline(px_sf, 80, 48, 39, 10, 26, GD[1])
    B2.vline(px_sf, 80, 48, 40, 10, 26, GD[0])
    B2.hline(px_sf, 80, 48, 35, 44, 15, GD[1])
    B2.hline(px_sf, 80, 48, 36, 43, 16, TC[21])

    # Sunlit marble landing threshold (`x=35..44, y=44..47`) matching central sanctuary runner, flanked by dark granite stylobate!
    for y_m in range(44, 48):
        for x_m in range(35, 45):
            B2.put(px_sf, 80, 48, x_m, y_m, GY[25] if y_m == 44 else (PL[12] if y_m == 45 else PL[10]))

    for y in range(28, 46):
        for x in range(24, 56):
            dx_f = (x - 39.5) / 15.0
            dy_f = (y - 33.5) / 5.2
            r_f = math.hypot(dx_f, dy_f)
            if r_f <= 0.78:
                if abs(x - 39.5) <= 1.5 and 27 <= y <= 34:
                    c = GY[25] if y <= 29 else GD[1]
                else:
                    rip = abs(r_f - 0.48) <= 0.10
                    c = GY[25] if rip else (TL[1] if y < 34 else BL[7])
                B2.put(px_sf, 80, 48, x, y, c)
            elif r_f <= 1.02:
                B2.put(px_sf, 80, 48, x, y, GY[25] if (x < 40 and y < 34) else (PL[12] if x < 44 else GY[19]))
            elif 36 <= y <= 44 and abs(x - 39.5) <= 12.5:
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
    # 24. rs_step_paladin_font_3w (3x1 = 48x16, terrace_stair, grounded=True)
    #     Semicircular Sunlit White-Marble & Gold Sanctuary Step Apron (`x=6..8, y=7`)
    #     connecting the North Holy-Water Font Shrine smoothly onto the courtyard path!
    # -----------------------------------------------------------------------
    im_st = B2.new_canvas(3, 1)  # 48x16
    px_st = im_st.load()
    for y in range(0, 14):
        # 3 concentric 3/4 elliptical white-marble sanctuary steps (`y=0..4`, `5..8`, `9..13`)
        rx_s = 22.5 if y < 5 else (19.5 if y < 9 else 15.5)
        for x in range(1, 47):
            dx = abs(x - 23.5)
            if dx > rx_s:
                continue
            if y in (12, 13) or dx >= rx_s - 1.0:
                c = GY[4] if y == 13 else GY[9]
            elif y in (0, 5, 9):
                c = GD[1] if (dx <= 4.5 and y in (0, 5)) else GY[25]
            elif y in (4, 8):
                c = GY[15]
            else:
                c = RD[14] if dx <= 3.5 else (PL[12] if x < 24 else PL[10])
            B2.put(px_st, 48, 16, x, y, c)
    # Ground contact shadow on `y=14..15` (`P8` `botLum <= 55`)
    B2.hline(px_st, 48, 16, 9, 38, 14, GY[5])
    B2.hline(px_st, 48, 16, 11, 36, 15, GY[2])

    out.append((
        {
            "id": "rs_step_paladin_font_3w",
            "name": "성기사단 성수대 반원형 백대리석 성소 계단 3w",
            "role": "terrace_stair",
            "w": 3,
            "h": 1,
            "grounded": True,
        },
        im_st,
    ))

    # -----------------------------------------------------------------------
    # 25. rs_col_paladin_pier (1x3 = 16x48, porch_column, minShaftPx=42 — P10+C5!)
    # -----------------------------------------------------------------------
    im_col = B2.new_canvas(1, 3)  # 16x48
    px_col = im_col.load()
    B2._draw_cylindrical_column(px_col, 16, 48, 5, 0, 43)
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
    # 26. rs_gable_paladin_wing_4w (4x2 = 64x32, gable_front)
    # -----------------------------------------------------------------------
    im_gw = B2.build_sl_gable_front_4w().copy()
    px_gw = im_gw.load()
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

    # Variable-height 3D cloister pier & high-vaulted arch helpers (supporting `h=48` & `h=64` monumental headroom!)
    def _paint_tall_pier_full(px_t: Any, wt: int, ht: int, x0_s: int, ys: int) -> None:
        yb = ht - 1
        for dx in range(8):
            B2.put(px_t, wt, ht, x0_s - 1 + dx, ys, B2._CLOISTER_CAP_8[dx])
            B2.put(px_t, wt, ht, x0_s - 1 + dx, yb - 2, B2._CLOISTER_BASE1_8[dx])
            B2.put(px_t, wt, ht, x0_s - 1 + dx, yb - 1, B2._CLOISTER_BASE2_8[dx])
            B2.put(px_t, wt, ht, x0_s - 1 + dx, yb, GY[2])
        for dx in range(6):
            B2.put(px_t, wt, ht, x0_s + dx, ys + 1, B2._CLOISTER_NECK_6[dx])
            B2.put(px_t, wt, ht, x0_s + dx, yb - 3, B2._CLOISTER_TORUS_6[dx])
        for yy in range(ys + 2, yb - 3):
            prof = B2._CLOISTER_DRUM_6 if (yy - ys) % 10 == 0 else B2._CLOISTER_SHAFT_6
            for dx in range(6):
                B2.put(px_t, wt, ht, x0_s + dx, yy, prof[dx])

    def _paint_tall_half_pier_left(px_t: Any, wt: int, ht: int, ys: int) -> None:
        yb = ht - 1
        for dx in range(4):
            B2.put(px_t, wt, ht, dx, ys, B2._CLOISTER_CAP_8[4 + dx])
            B2.put(px_t, wt, ht, dx, yb - 2, B2._CLOISTER_BASE1_8[4 + dx])
            B2.put(px_t, wt, ht, dx, yb - 1, B2._CLOISTER_BASE2_8[4 + dx])
            B2.put(px_t, wt, ht, dx, yb, GY[2])
        for dx in range(3):
            B2.put(px_t, wt, ht, dx, ys + 1, B2._CLOISTER_NECK_6[3 + dx])
            B2.put(px_t, wt, ht, dx, yb - 3, B2._CLOISTER_TORUS_6[3 + dx])
        for yy in range(ys + 2, yb - 3):
            prof = B2._CLOISTER_DRUM_6 if (yy - ys) % 10 == 0 else B2._CLOISTER_SHAFT_6
            for dx in range(3):
                B2.put(px_t, wt, ht, dx, yy, prof[3 + dx])

    def _paint_tall_half_pier_right(px_t: Any, wt: int, ht: int, ys: int) -> None:
        yb = ht - 1
        for dx in range(4):
            B2.put(px_t, wt, ht, wt - 4 + dx, ys, B2._CLOISTER_CAP_8[dx])
            B2.put(px_t, wt, ht, wt - 4 + dx, yb - 2, B2._CLOISTER_BASE1_8[dx])
            B2.put(px_t, wt, ht, wt - 4 + dx, yb - 1, B2._CLOISTER_BASE2_8[dx])
            B2.put(px_t, wt, ht, wt - 4 + dx, yb, GY[2])
        for dx in range(3):
            B2.put(px_t, wt, ht, wt - 3 + dx, ys + 1, B2._CLOISTER_NECK_6[dx])
            B2.put(px_t, wt, ht, wt - 3 + dx, yb - 3, B2._CLOISTER_TORUS_6[dx])
        for yy in range(ys + 2, yb - 3):
            prof = B2._CLOISTER_DRUM_6 if (yy - ys) % 10 == 0 else B2._CLOISTER_SHAFT_6
            for dx in range(3):
                B2.put(px_t, wt, ht, wt - 3 + dx, yy, prof[dx])

    def _carve_tall_vault_arch(
        px_t: Any, wt: int, ht: int, *, acx: float, y_top: int, ys: int, rx_o: float, ry_o: float
    ) -> None:
        xa0 = max(0, int(math.floor(acx - rx_o - 2)))
        xa1 = min(wt - 1, int(math.ceil(acx + rx_o + 2)))
        for yy in range(y_top, ht):
            for xx in range(xa0, xa1 + 1):
                if yy < ys:
                    nx = (xx - acx) / rx_o
                    ny = (ys - yy) / ry_o
                    r_e = math.hypot(nx, ny)
                    if 1.00 < r_e <= 1.22:
                        ang = int(math.atan2(ys - yy, xx - acx) * 7.0)
                        px_t[xx, yy] = (GY[25] if xx < acx else GY[22]) if ang % 2 == 0 else (PL[10] if xx < acx else GY[16])
                    elif r_e <= 1.00:
                        r_bk = math.hypot((xx - (acx + 0.8)) / (rx_o - 0.8), (ys - (yy - 2.6)) / (ry_o - 0.3))
                        if r_bk > 1.00:
                            px_t[xx, yy] = (GY[11] if xx < acx else GY[8]) if r_e > 0.88 else (GY[7] if xx < acx else GY[4])
                        else:
                            px_t[xx, yy] = B2.CLEAR
                else:
                    if abs(xx - acx) <= rx_o:
                        px_t[xx, yy] = B2.CLEAR

    # -----------------------------------------------------------------------
    # 27. rs_piloti_paladin_walk_2w (2x3 = 32x48, piloti_bay, grounded=True — P6!)
    #     Upgraded from `2x2` (`21px` mouse-hole) -> `2x3` (`32x48px`) with a SOARING
    #     Single Vaulted Sanctuary Arch (`24px` wide x `37px` clear height >> 24x32 Actor1)!
    # -----------------------------------------------------------------------
    im_pw = B2.new_canvas(2, 3)  # 32x48
    px_pw = im_pw.load()
    for y in range(0, 4):
        for x in range(32):
            B2.put(px_pw, 32, 48, x, y, B2.slate_scale_pixel(x, y + 8, tone=0, seed=61))
    for x in range(32):
        B2.put(px_pw, 32, 48, x, 4, BL[6] if x % 4 != 3 else BL[5])
        B2.put(px_pw, 32, 48, x, 5, BL[2] if x % 6 == 0 else BL[1])
        B2.put(px_pw, 32, 48, x, 6, GY[25] if x % 8 != 5 else GY[24])
        B2.put(px_pw, 32, 48, x, 7, PL[10] if (x % 4) in (0, 1, 2) else GY[14])
        B2.put(px_pw, 32, 48, x, 8, GY[12])
    for y in range(9, 19):
        for x in range(32):
            B2.put(px_pw, 32, 48, x, y, B2.ashlar_wall_pixel(x, y, shade=0, seed=613))
    # Wide, soaring vaulted sanctuary arch (`acx=15.5, rx_o=12.4 -> 24px wide, y_spring=18, ry_o=8.2 -> clear crown at y=11 => 37px tall!`)
    _carve_tall_vault_arch(px_pw, 32, 48, acx=15.5, y_top=9, ys=18, rx_o=12.4, ry_o=8.2)
    _paint_tall_half_pier_left(px_pw, 32, 48, ys=18)
    _paint_tall_half_pier_right(px_pw, 32, 48, ys=18)
    B2.rect(px_pw, 32, 48, 15, 9, 16, 11, GD[1])

    out.append((
        {
            "id": "rs_piloti_paladin_walk_2w",
            "name": "성기사단 고천장 개방 대아치 열주 회랑 2x3",
            "role": "piloti_bay",
            "w": 2,
            "h": 3,
            "grounded": True,
        },
        im_pw,
    ))

    # -----------------------------------------------------------------------
    # 28. rs_portal_paladin_gate_3w (3x4 = 48x64, portal, grounded=True — P5+P8+C3!)
    #     Upgraded from `3x3` (`21px` arch) -> `3x4` (`48x64px`) so the Central
    #     Sanctuary Gatehouse Archway has `42px` clear vertical headroom (`y=21..63`
    #     — 2x taller than before, giving +12px clearance above `24x32` Actor1!)!
    # -----------------------------------------------------------------------
    im_pg = B2.new_canvas(3, 4)  # 48x64
    px_pg = im_pg.load()
    for x in range(48):
        d = abs(x + 0.5 - 24.0) / 24.0
        e = 3 + int(round(d * 17))
        r_top = max(1, e - 5)
        for y in range(r_top, e):
            c = (GD[1] if x == 23 else TC[18]) if (x in (23, 24) and y <= r_top + 1) else B2.slate_scale_pixel(x, y, tone=(1 if x < 24 else -1), seed=619)
            B2.put(px_pg, 48, 64, x, y, c)
        for y in range(e, 22):
            c = (GY[25] if x < 24 else GY[24]) if y == e else ((PL[12] if x < 24 else PL[10]) if y == e + 1 else ((PL[4] if x < 24 else GY[12]) if y == e + 2 else B2.ashlar_wall_pixel(x, y, shade=(1 if x < 24 else 0), seed=619)))
            B2.put(px_pg, 48, 64, x, y, c)

    B2.hline(px_pg, 48, 64, 22, 25, 1, GD[1])
    B2.rect(px_pg, 48, 64, 23, 0, 24, 2, GD[1])
    B2._draw_heraldic_shield(px_pg, 48, 64, 23, 14)

    # Seamless Cloister Entablature (`y=22..24` — aligns 0px-step with `rs_piloti_paladin_walk_2w` `y=6..8`!)
    for x in range(48):
        B2.put(px_pg, 48, 64, x, 22, GY[25] if x % 8 != 5 else GY[24])
        B2.put(px_pg, 48, 64, x, 23, PL[10] if (x % 4) in (0, 1, 2) else GY[14])
        B2.put(px_pg, 48, 64, x, 24, GY[12])
    for y in range(25, 64):
        for x in range(48):
            if x <= 9 or x >= 38 or y < 34:
                B2.put(px_pg, 48, 64, x, y, B2.ashlar_wall_pixel(x, y, shade=(1 if x <= 14 else -1), seed=619))

    # Soaring High-Vaulted Gatehouse Arch (`ys=34`, `ry_o=9.2` -> clear crown at `y=26..27` => `37..38px` clear vault headroom!)
    _carve_tall_vault_arch(px_pg, 48, 64, acx=23.5, y_top=25, ys=34, rx_o=13.5, ry_o=8.8)
    _paint_tall_half_pier_left(px_pg, 48, 64, ys=34)
    _paint_tall_half_pier_right(px_pg, 48, 64, ys=34)
    _paint_tall_pier_full(px_pg, 48, 64, x0_s=5, ys=34)
    _paint_tall_pier_full(px_pg, 48, 64, x0_s=37, ys=34)
    B2.rect(px_pg, 48, 64, 23, 25, 24, 27, GD[1])

    # Brass Paladin Shield Signboard Plaque on Right Gate Pier (`dx=2, dy=1` -> `x=37..44, y=26..32`)
    B2.rect(px_pg, 48, 64, 37, 26, 44, 32, TC[12])
    B2.rect(px_pg, 48, 64, 38, 27, 43, 31, BL[5])
    B2.vline(px_pg, 48, 64, 40, 27, 31, GD[1])
    B2.hline(px_pg, 48, 64, 39, 42, 29, GD[1])

    # Tall Folded Gilded Wrought-Iron Gates (`x=11..13` & `x=34..36`, `y=35..63`) leaving `20px..26px` wide x `37px` tall clear central path!
    for y in range(35, 64):
        for gx0, gx1 in ((11, 13), (34, 36)):
            for x in range(gx0, gx1 + 1):
                if y == 63:
                    B2.put(px_pg, 48, 64, x, y, GY[2])
                elif y == 62:
                    B2.put(px_pg, 48, 64, x, y, GY[5])
                elif x in (gx0, gx1) or y in (36, 44, 52, 60):
                    B2.put(px_pg, 48, 64, x, y, GD[1] if y == 35 else (GD[0] if y == 36 else GY[8]))
    for x in range(21, 27):
        B2.put(px_pg, 48, 64, x, 62, GD[1] if x in (23, 24) else GY[16])
        B2.put(px_pg, 48, 64, x, 63, GY[4])

    out.append((
        {
            "id": "rs_portal_paladin_gate_3w",
            "name": "성기사단 축성 수도원 남측 고천장 문장 대아치정문 3x4",
            "role": "portal",
            "w": 3,
            "h": 4,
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
    #     True 3-Depth `凸` Cruciform Plan:
    #       - Outer Side Sanctuary Chapels (`x=0..1` & `x=14..15`): `y=3..9`
    #       - Raised Clerestory Nave & Buttressed Aisles (`x=2..13`): `y=2..10`
    #       - Central Golden-Cross Belfry + Sunburst Rose Portico & Stair (`x=6..9`): `y=0..11`
    # -----------------------------------------------------------------------
    c13_stamps: list[dict[str, Any]] = [
        # Outer Side Chapels (`x=0..3` & `x=12..15`, `y=3..9`, tucking cleanly 1 tile behind raised nave `x=2..13`!)
        *B2.ridge_stamps(0, 3, 16, plain_xs=set(range(2, 14))),
        *B2.wall_stamps(0, 6, 3, pilaster_xs=set(), left_outer=True, right_outer=False),
        *B2.plinth_stamps(0, 8, 3, left_outer=True, right_outer=False),
        {"part": "sl_win_lancet_stained", "x": 0, "y": 7},
        *B2.wall_stamps(13, 6, 3, pilaster_xs=set(), left_outer=False, right_outer=True),
        *B2.plinth_stamps(13, 8, 3, left_outer=False, right_outer=True),
        {"part": "sl_win_lancet_stained", "x": 14, "y": 7},

        # Raised Central Clerestory Nave (`x=2..13, y=2..10`) + Symmetrical Dormers (`x=4, 11`) + 4 Gothic Buttresses!
        {"part": "sl_roof_hip_l", "x": 2, "y": 2},
        {"part": "sl_roof_hip_mB", "x": 4, "y": 2},
        *[{"part": "sl_roof_hip_mA", "x": rx_n, "y": 2} for rx_n in range(5, 11)],
        {"part": "sl_roof_hip_mB", "x": 11, "y": 2},
        {"part": "sl_roof_hip_r", "x": 12, "y": 2},
        *B2.wall_stamps(2, 5, 12, pilaster_xs=set()),
        *B2.wall_stamps(2, 6, 12, pilaster_xs=set()),
        {"part": "rs_win_stained_lancet", "x": 3, "y": 5},
        {"part": "rs_win_stained_lancet", "x": 11, "y": 5},
        *B2.band_stamps(2, 8, 12),
        *B2.plinth_stamps(2, 9, 12),
        {"part": "rs_win_stained_lancet", "x": 3, "y": 9},
        {"part": "rs_win_stained_lancet", "x": 11, "y": 9},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 2, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 5, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 10, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 13, "y": 6},

        # Central Golden-Cross Sanctuary Belfry (`x=6..9, y=0..3`) + Forward Cruciform Sunlight Portico (`y=3..11`)!
        {"part": "rs_tower_sun_belfry_top", "x": 6, "y": 0},
        {"part": "sl_gable_valley_4w", "x": 6, "y": 3},
        {"part": "sl_gable_slope_4w", "x": 6, "y": 5},
        {"part": "rs_gable_sun_rose", "x": 6, "y": 6},
        {"part": "rs_portal_cathedral_sun", "x": 6, "y": 8},
        {"part": "rs_stair_cathedral_sun_4w", "x": 6, "y": 11},
    ]

    # -----------------------------------------------------------------------
    # 14. bd-bgen-archmage-arcane-spire (asymmetric_tower_l, L 13x11)
    #     - Main Sanctum Hall (`x=0..9` extending behind spire `x=9` -> 0px vertical slit `C7=0`!)
    #     - Rooftop Alchemical Astrolabe Spirelet (`x=5..6, y=0..1`)
    #     - Forward-Projecting West Grimoire Orrery Gable Wing (`x=0..3, y=2..8`) +
    #       Contiguous Paved Levitating-Crystal Terrace (`x=0..3, y=9`, `C8=0`, flush with stair!)
    #     - 3/4 Vertical AO Seam Wall (`x=9, y=4..8`) + Cheek Lantern Pedestal (`x=8, y=9`)
    #     - Right Protruding 5-Storey Celestial Observatory Spire (`x=9..12, y=0..10`) with
    #       Protruding Brass Telescope Barrel & Rune-Buttress Base (0 military arrow-slits!)
    # -----------------------------------------------------------------------
    c14_stamps: list[dict[str, Any]] = [
        *B2.ridge_stamps(0, 1, 11, plain_xs={2, 3, 4, 5, 6, 8, 9, 10}),
        {"part": "rs_addon_arcane_spirelet", "x": 5, "y": 0},
        *B2.wall_stamps(0, 4, 10, pilaster_xs=set(), left_outer=True, right_outer=False),
        {"part": "rs_win_arcane_arch", "x": 5, "y": 4},
        {"part": "rs_win_arcane_arch", "x": 7, "y": 4},
        *B2.band_stamps(0, 6, 10, left_outer=True, right_outer=False),
        *B2.plinth_stamps(0, 7, 10, left_outer=True, right_outer=False),
        {"part": "rs_shadow_spire_seam_5h", "x": 9, "y": 4},

        # Forward-Projecting West Grimoire Orrery Gable Wing (`x=0..3`) + Stepped Buttress (`x=3, y=4..8`)
        {"part": "sl_gable_valley_4w", "x": 0, "y": 2},
        {"part": "rs_gable_arcane_orrery_4w", "x": 0, "y": 4},
        *B2.wall_stamps(0, 6, 4, pilaster_xs=set(), left_outer=True, right_outer=False),
        *B2.plinth_stamps(0, 7, 4, left_outer=True, right_outer=False),
        {"part": "rs_win_arcane_arch", "x": 1, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 3, "y": 4},

        # Central Pitched-Pediment Arcane Sanctum Portal (`x=4..7, y=6..8`) + 100% Seamless Forecourt (`y=9`)
        {"part": "rs_portal_arcane_sanctum", "x": 4, "y": 6},
        {"part": "rs_balustrade_crystal_4w", "x": 0, "y": 9},
        {"part": "rs_stair_arcane_sanctum_4w", "x": 4, "y": 9},
        {"part": "rs_pedestal_arcane_lantern_2w", "x": 8, "y": 9},

        # Right Forward-Protruding 5-Storey Cylindrical Celestial Observatory Spire (`x=9..12, y=0..10`)
        {"part": "rs_base_arcane_buttress_4w", "x": 9, "y": 9},
        {"part": "rs_wall_arcane_cylinder_2f_4w", "x": 9, "y": 7},
        {"part": "rs_tower_arcane_shaft_4w", "x": 9, "y": 5},
        {"part": "rs_tower_arcane_gallery_4w", "x": 9, "y": 4},
        {"part": "rs_rotunda_arcane_dome_4w", "x": 9, "y": 0},
    ]

    # -----------------------------------------------------------------------
    # 15. bd-bgen-adventurer-grand-guildhall (skybridge_twin, XL 15x12)
    #     - Elevated `4x6` `rs_skybridge_guild_arch` (`x=6..9, y=5..10`) giving a
    #       SOARING `44x52px` (`3.25` tiles tall!) vaulted carriage & adventurer breezeway!
    #     - `4x4` `rs_portal_guild_crest` (`x=1..4, y=7..10`) with `34px`-tall double doors!
    #     - `4x3` `rs_arcade_quest_board` (`x=10..13, y=9..11`) with `39px` loggia headroom!
    # -----------------------------------------------------------------------
    c15_stamps: list[dict[str, Any]] = [
        # West 3-Storey Tudor-Stone Main Guildhall (`x=0..5, y=0..10`, inner right edge 100% 0-inset `*_m*`!)
        {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "tc_roof_hip_l", "mids": r_mids, "right": "tc_roof_hip_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_mB"},
        {"part": "tc_win_flowerbox", "x": 1, "y": 4},
        {"part": "tc_win_flowerbox", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 6, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "tc_wall_timber2f_l", "mids": t_mids, "right": "tc_wall_timber2f_mB"},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 6, "left": "tc_wall_stone1f_l", "mids": s_mids, "right": "tc_wall_stone1f_mB"},
        {"part": "rs_portal_guild_crest", "x": 1, "y": 7},

        # Central Elevated `4x6` Covered Guild Skybridge & High-Vaulted Stone Archway (`x=6..9, y=5..10`)!
        {"part": "rs_skybridge_guild_arch", "x": 6, "y": 5},

        # East 2-Storey High-Ceilinged Quest-Board & Cartography Wing (`x=10..14, y=2..11`)
        {"part": "tc_addon_chimney_pair", "x": 12, "y": 2},
        {"macro": "ridge_span", "x": 10, "y": 3, "w": 5, "left": "tc_roof_hip_l", "mids": ["tc_roof_hip_mB"], "right": "tc_roof_hip_r"},
        {"macro": "wall_span", "x": 10, "y": 6, "w": 5, "left": "tc_wall_timber2f_mA", "mids": t_mids, "right": "tc_wall_timber2f_r"},
        {"part": "tc_win_flowerbox", "x": 11, "y": 6},
        {"part": "tc_win_amber_lit", "x": 13, "y": 6},
        {"macro": "band_span", "x": 10, "y": 8, "w": 5, "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {"macro": "wall_span", "x": 10, "y": 9, "w": 5, "left": "tc_wall_stone1f_mA", "mids": s_mids, "right": "tc_wall_stone1f_r"},
        {"macro": "wall_span", "x": 10, "y": 10, "w": 5, "left": "tc_wall_stone1f_mA", "mids": s_mids, "right": "tc_wall_stone1f_r"},
        {"part": "rs_arcade_quest_board", "x": 10, "y": 9},
        {"part": "tc_win_amber_lit", "x": 14, "y": 10},
    ]

    # -----------------------------------------------------------------------
    # 16. bd-bgen-royal-paladin-cloister (cloister_quad, XL 15x13)
    #     - South High-Vaulted Cloister Colonnade (`2x3` `rs_piloti_paladin_walk_2w`, `37px` clear arch)
    #       & Monumental Gatehouse (`3x4` `rs_portal_paladin_gate_3w`, `38px` clear vault headroom >> 24x32 Actor1)!
    # -----------------------------------------------------------------------
    c16_stamps: list[dict[str, Any]] = [
        *B2.ridge_stamps(0, 1, 15, plain_xs={2, 3, 5, 6, 7, 8, 9, 11, 12}),
        {"part": "rs_crown_paladin_cupola_3w", "x": 6, "y": 0},
        *B2.wall_stamps(0, 4, 15, pilaster_xs=set()),
        *B2.plinth_stamps(4, 5, 7, left_outer=False, right_outer=False),
        {"part": "rs_shrine_paladin_font_5w", "x": 5, "y": 4},
        {"part": "rs_step_paladin_font_3w", "x": 6, "y": 7},
        {"part": "rs_col_paladin_pier", "x": 4, "y": 4},
        {"part": "rs_col_paladin_pier", "x": 10, "y": 4},

        # West (`x=0..3`) & East (`x=11..14`) Paladin Dormitory & Reliquary Wings (`y=2..12`)
        {"part": "sl_gable_valley_4w", "x": 0, "y": 2},
        {"part": "sl_gable_slope_4w", "x": 0, "y": 4},
        {"part": "sl_gable_slope_4w", "x": 0, "y": 5},
        {"part": "sl_gable_slope_4w", "x": 0, "y": 6},
        {"part": "rs_gable_paladin_wing_4w", "x": 0, "y": 7},
        *B2.wall_stamps(0, 9, 4, pilaster_xs=set(), left_outer=True, right_outer=False),
        *B2.plinth_stamps(0, 11, 4, left_outer=True, right_outer=False),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 9},
        {"part": "sl_win_noble_shutter", "x": 1, "y": 11},

        {"part": "sl_gable_valley_4w", "x": 11, "y": 2},
        {"part": "sl_gable_slope_4w", "x": 11, "y": 4},
        {"part": "sl_gable_slope_4w", "x": 11, "y": 5},
        {"part": "sl_gable_slope_4w", "x": 11, "y": 6},
        {"part": "rs_gable_paladin_wing_4w", "x": 11, "y": 7},
        *B2.wall_stamps(11, 9, 4, pilaster_xs=set(), left_outer=False, right_outer=True),
        *B2.plinth_stamps(11, 11, 4, left_outer=False, right_outer=True),
        {"part": "rs_win_stained_lancet", "x": 11, "y": 9},
        {"part": "sl_win_noble_shutter", "x": 11, "y": 11},

        # South High-Vaulted Cloister Colonnade (`y=9..12`) & Centered Paladin Gatehouse (`3x4` at `x=6, y=9`)
        *[{"part": "sl_band_cloister_eave", "x": cx_e, "y": 9} for cx_e in range(4, 11)],
        {"part": "rs_piloti_paladin_walk_2w", "x": 4, "y": 10},
        {"part": "rs_piloti_paladin_walk_2w", "x": 9, "y": 10},
        {"part": "rs_portal_paladin_gate_3w", "x": 6, "y": 9},
    ]

    c16_passable = (
        [[qx, 7] for qx in (4, 5, 7, 9, 10)]
        + [[qx, 8] for qx in range(4, 11)]
        + [[7, 11]]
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
            "description": "피나클 소첨탑을 거느린 황금 태양십자 사모 종탑과 고딕 부벽 신랑, 12광선 태양 장미창 대현관·진홍주단 백대리석 계단이 3단 凸자로 교차하는 왕성 성광 대성당.",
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
            "description": "혼천의 박공 마도서 익랑과 부유 비전수정 포장 테라스가 전진 배치된 마법학회 본관 우측으로 황동 천체망원경 경통이 돌출한 청록·남색 3/4 천문돔 5층 원형 천문탑이 솟은 대마도사 성소.",
            "tags": ["beodeul", "guild", "mage", "arcane", "observatory", "tower", "academy"],
            "stamps": c14_stamps,
        },
        {
            "id": "bd-bgen-adventurer-grand-guildhall",
            "name": "왕립 모험가 대길드 쌍둥이 본부 & 고층 문장 스카이브리지",
            "topology": "skybridge_twin",
            "tier": "xlarge",
            "w": 15,
            "h": 12,
            "door": {"dx": 2, "dy": 10, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 9, "w": 1, "h": 1},
            "labels": {
                "ko": "모험가 대길드",
                "en": "ADVENTURER GUILD",
                "ja": "冒険者ギルド",
                "zh": "冒险者大公会",
            },
            "passableCells": [
                [7, 7], [8, 7],
                [7, 8], [8, 8],
                [7, 9], [8, 9],
                [7, 10], [8, 10],
                [6, 11], [7, 11], [8, 11], [9, 11],
            ],
            "description": "목골 박공 교차검 대문이 선 서측 3층 모험가 본관과 동측 고천장 의뢰 게시판·지도실 회랑을 3칸 높이 석조 대아치 스카이브리지로 잇는 왕립 모험가 대길드 본부.",
            "tags": ["beodeul", "guild", "adventurer", "skybridge", "quest-board", "tudor"],
            "stamps": c15_stamps,
        },
        {
            "id": "bd-bgen-royal-paladin-cloister",
            "name": "성기사단 축성 수도원 사면 대아치 열주회랑 & 중앙 성수 정원",
            "topology": "cloister_quad",
            "tier": "xlarge",
            "w": 15,
            "h": 13,
            "door": {"dx": 7, "dy": 12, "w": 1, "h": 1},
            "signSlot": {"dx": 8, "dy": 10, "w": 1, "h": 1},
            "labels": {
                "ko": "성기사단 수도원",
                "en": "PALADIN CLOISTER",
                "ja": "聖騎士団修道院",
                "zh": "圣骑士团修道院",
            },
            "passableCells": c16_passable,
            "description": "황금검십자 종루 큐폴라와 백대리석 축성 성수대·반원형 성소 계단이 자리한 북측 본당, 동·서 성유물 익랑, 남측 고천장 대아치 열주 회랑과 문장 정문이 중앙 성수 정원을 ㅁ자로 감싸는 성기사단 수도원.",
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
                # Keep round spire right outer corner (`lx == 12, ly == 10`) on natural turf!
                if not (comp.id == "bd-bgen-archmage-arcane-spire" and lx == 12 and ly == 10):
                    in_plaza = True
                    if mx in (1, map_w - 2) or my == map_h - 1:
                        is_edging = True

            if 0 <= lx < comp.width and 0 <= ly < comp.height:
                if comp.id == "bd-bgen-royal-paladin-cloister" and 4 <= lx <= 10 and 7 <= ly <= 12:
                    if lx == 7 or ly >= 10:
                        in_plaza = True
                        is_edging = (lx == 7 and ly in (7, 8))
                elif comp.id == "bd-bgen-adventurer-grand-guildhall" and ((6 <= lx <= 9 and ly >= 7) or (0 <= lx <= 5 and ly >= 11)):
                    in_plaza = True
                    is_edging = lx in (7, 8) or (lx in (2, 3) and ly == 11)
                elif comp.id == "bd-bgen-archmage-arcane-spire" and 0 <= lx <= 8 and ly >= 10:
                    in_plaza = True
                    is_edging = lx in (5, 6)
                elif comp.id == "bd-bgen-royal-sunlight-cathedral" and 2 <= lx <= 13 and ly >= 11:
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
    """Full C1~C8 + C4 topology diversity + assembled PNG palette/alpha verification."""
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

    # Gate P1~P10 across all `rs_*` parts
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

    # Verify open Sacred Garden Quad south lawn (`x=4..10, y=8`) + flanking lawns (`x=4..5, 9..10` at `y=7`) are 100% transparent
    paladin_comp = next(c for c in compounds if c.id == "bd-bgen-royal-paladin-cloister")
    pc_arr = np.asarray(paladin_comp.image)
    lawn_s = pc_arr[8 * TILE_SIZE : 9 * TILE_SIZE, 4 * TILE_SIZE : 11 * TILE_SIZE, 3]
    lawn_nw = pc_arr[7 * TILE_SIZE : 8 * TILE_SIZE, 4 * TILE_SIZE : 6 * TILE_SIZE, 3]
    lawn_ne = pc_arr[7 * TILE_SIZE : 8 * TILE_SIZE, 9 * TILE_SIZE : 11 * TILE_SIZE, 3]
    assert int(lawn_s.sum()) == 0 and int(lawn_nw.sum()) == 0 and int(lawn_ne.sum()) == 0, (
        "Expected open monastery lawns in Paladin Cloister quad"
    )

    all_comp_errs = verify_compounds_collection(compounds, comp_errs, pal)
    assert not all_comp_errs, "B4 compound gate errors:\n  - " + "\n  - ".join(all_comp_errs)
    assert len({c.topology for c in compounds}) == 4, "Expected 4 distinct topologies across B4 compounds"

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
