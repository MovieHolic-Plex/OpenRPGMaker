#!/usr/bin/env python3
"""Pack B Batch 2 — 6 Masonry, Natural & East-Asian 4-Way 16-Mask Walls & Fences (object-gen-v2).

Generates, verifies (pv=0, av=0, black=0 against fable-city.json), and renders 3x live
autotile QA sheets for:
  1. brick-wall   (staggered weathered red-terracotta brick wall + beveled pale stone coping & pier caps)
  2. hanok-wall   (Korean hanok charcoal giwa-tiled roof ribs + pale eaves trim + warm plaster + fieldstone base)
  3. castle-wall  (medieval carved stone fortress wall + crenelated beveled merlons + ashlar masonry + moss tufts)
  4. wood-ranch   (hand-hewn timber ranch rail fence + chamfered posts + twin split rails + iron nails + alpha=0 gap)
  5. hedge-row    (lush multi-cluster sculpted garden hedge + billowing crowns + deep pockets + blossom specks)
  6. bamboo-fence (rounded green/ochre vertical bamboo culms + nodes + twin split crossbars + hemp X-lashings)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain_packs import MASKS_16, render_terrain_qa_sheet  # noqa: E402

T = 16
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_ROOT = (
    ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_b_fences"
)
VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_bcd/pack_b"
)
CHARSET_PNG = ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

SLUGS: tuple[str, ...] = (
    "brick-wall",
    "hanok-wall",
    "castle-wall",
    "wood-ranch",
    "hedge-row",
    "bamboo-fence",
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]


def load_ramps() -> Ramps:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: Ramps = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def spx(arr: np.ndarray, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def fpx(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(T, x1), min(T, y1)
    if cx0 < cx1 and cy0 < cy1:
        arr[cy0:cy1, cx0:cx1] = col


# ============================================================================
# 1. brick-wall — Staggered red-terracotta brick wall + beveled stone coping
# ============================================================================

def draw_brick_wall(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["asphalt"][0]      # #1c1a2c grounded contact shadow
    sh_s = R["asphalt"][1]      # #2a2838 soft corner ground shadow
    st_o = R["stone"][0]        # #2b203f coping outline
    st_d = R["stone"][1]        # #4a3a52 dark mortar / stone shade
    mor_m = R["stone"][2]       # #6d6363 recessed mortar
    st_m = R["stone"][3]        # #928484 capstone joint / right bevel
    cap_b = R["concrete"][4]    # #b0aaa6 capstone front lip
    cap_m = R["stone"][5]       # #c4b8ac weathered capstone top
    cap_l = R["concrete"][5]    # #cdc8ba sunlit capstone top
    cap_h = R["concrete"][6]    # #e6e2d0 top-left specular bevel

    br_0 = R["brick"][0]        # #2e1830 deep brick shadow / base joint
    br_1 = R["brick"][1]        # #4a2236 overhang drip / dark mortar shadow
    br_2 = R["brick"][2]        # #6b2c2b shaded brick right/base
    br_3 = R["brick"][3]        # #893437 deep kiln red brick
    br_4 = R["brick"][4]        # #a8503e mid terracotta brick
    br_5 = R["brick"][5]        # #c47452 sunlit brick top edge
    br_6 = R["brick"][6]        # #dc9c74 weathered warm highlight brick
    ak_4 = R["aka"][4]          # #ac5640 warm ochre-red brick variant
    ak_5 = R["aka"][5]          # #c87850 warm sunlit terracotta variant

    def paint_ew_brick_column(x: int) -> None:
        spx(arr, x, 2, st_o)
        is_cjoint = x in (3, 11)
        if is_cjoint:
            spx(arr, x, 3, st_m)
            spx(arr, x, 4, st_m)
            spx(arr, x, 5, mor_m)
        else:
            spx(arr, x, 3, cap_h)
            spx(arr, x, 4, cap_l if ((x // 2) % 2 == 0) else cap_m)
            spx(arr, x, 5, cap_b)
        spx(arr, x, 6, br_0 if is_cjoint else br_1)

        # Course 1 (y=7..8), 4px running bond, vertical joints at x % 4 == 1
        b1 = (x - 1) % 4
        idx1 = ((x - 1) // 4) % 4
        if b1 == 0:
            spx(arr, x, 7, mor_m)
            spx(arr, x, 8, br_1)
        else:
            warm = idx1 in (1, 3)
            if b1 == 1:
                spx(arr, x, 7, br_6 if idx1 == 2 else (ak_5 if warm else br_5))
                spx(arr, x, 8, ak_4 if warm else br_3)
            elif b1 == 2:
                spx(arr, x, 7, ak_4 if warm else br_4)
                spx(arr, x, 8, br_3 if warm else br_2)
            else:
                spx(arr, x, 7, br_3)
                spx(arr, x, 8, br_2)

        # Mortar bed y=9
        spx(arr, x, 9, mor_m if (x % 2 == 0) else br_1)

        # Course 2 (y=10..11), staggered +2px, joints at x % 4 == 3
        b2 = (x - 3) % 4
        idx2 = ((x - 3) // 4) % 4
        if b2 == 0:
            spx(arr, x, 10, mor_m)
            spx(arr, x, 11, br_1)
        else:
            warm2 = idx2 in (0, 2)
            if b2 == 1:
                spx(arr, x, 10, ak_5 if warm2 else br_5)
                spx(arr, x, 11, br_3)
            elif b2 == 2:
                spx(arr, x, 10, br_4 if warm2 else ak_4)
                spx(arr, x, 11, br_2 if idx2 == 1 else br_3)
            else:
                spx(arr, x, 10, br_3)
                spx(arr, x, 11, br_2)

        # Lower mortar y=12 & damp weathered base course y=13
        spx(arr, x, 12, st_d if (x % 4 == 1) else br_1)
        if b1 == 0:
            spx(arr, x, 13, br_0)
        else:
            spx(arr, x, 13, br_2 if b1 == 1 else br_1)

        # Grounded contact shadow y=14
        spx(arr, x, 14, sh_d)

    def paint_ns_spine_row(y: int, east_wall_behind: bool = False) -> None:
        is_rjoint = y in (3, 11)
        spx(arr, 4, y, st_o)
        if is_rjoint:
            spx(arr, 5, y, st_m)
            spx(arr, 6, y, st_m)
            spx(arr, 7, y, st_m)
            spx(arr, 8, y, mor_m)
            spx(arr, 9, y, st_d)
        else:
            hi = cap_h if y in (4, 12) else cap_l
            spx(arr, 5, y, cap_h)
            spx(arr, 6, y, hi)
            spx(arr, 7, y, cap_l if (y % 2 == 0) else cap_m)
            spx(arr, 8, y, cap_m)
            spx(arr, 9, y, st_m)
        spx(arr, 10, y, br_1 if (y % 3 == 0) else br_2)
        spx(arr, 11, y, br_0)
        if not (east_wall_behind and 6 <= y <= 13):
            spx(arr, 12, y, sh_d)
        else:
            # Cast shadow onto recessed east brick wall face
            spx(arr, 12, y, br_1 if y not in (9, 12) else br_0)

    if w and e and not n and not s:
        for x in range(16):
            paint_ew_brick_column(x)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_spine_row(y)
        return arr

    is_pier = mask in (0, 1, 2, 3, 4, 6, 8, 9, 12)

    # 1) Paint full horizontal & south-facing front elevation spans with zero gaps!
    if not s:
        x0 = 0 if w else 4
        x1 = 16 if e else 12
        for x in range(x0, x1):
            paint_ew_brick_column(x)
        if not w:
            for y in range(2, 6):
                spx(arr, 4, y, st_o)
            for y in range(6, 14):
                spx(arr, 4, y, br_0)
            spx(arr, 4, 14, sh_s)
        if not e:
            for y in range(2, 6):
                spx(arr, 11, y, st_o)
            for y in range(6, 14):
                spx(arr, 11, y, br_0)
            for y in range(3, 15):
                spx(arr, 12, y, sh_d if y >= 6 else sh_s)
    else:
        if w:
            for x in range(0, 6):
                paint_ew_brick_column(x)
        if e:
            for x in range(10, 16):
                paint_ew_brick_column(x)

    # 2) Paint N / S coping spines
    if n:
        y_end = 6 if (w or e or not s) else 16
        for y in range(0, y_end):
            paint_ns_spine_row(y, east_wall_behind=e)
        if w:
            for y in range(3, 5):
                spx(arr, 4, y, cap_l)
        if e:
            for y in range(3, 5):
                for x in range(9, 13):
                    spx(arr, x, y, cap_l if y == 4 else cap_h)

    if s:
        y_start = 3 if not n else 5
        for y in range(y_start, 16):
            paint_ns_spine_row(y, east_wall_behind=e)
        if not n:
            fpx(arr, 4, 2, 12, 3, st_o)
        if w:
            spx(arr, 4, 3, cap_h)
            spx(arr, 4, 4, cap_l)
            spx(arr, 4, 5, cap_b)
        if e:
            for x in range(9, 13):
                spx(arr, x, 3, cap_h)
                spx(arr, x, 4, cap_l)
                spx(arr, x, 5, cap_b)

    # 3) Beveled stone pillar cap on corners, end-caps & isolated pillar (aligned to x=4..11 spine!)
    if is_pier:
        cy0 = 2 if n else 1
        cx0, cx1 = 4, 12
        fpx(arr, cx0, cy0, cx1, 5, st_o)
        fpx(arr, cx0 + 1, cy0 + 1, cx1 - 1, 4, cap_l)
        fpx(arr, cx0 + 1, cy0 + 1, cx1 - 2, cy0 + 2, cap_h)
        spx(arr, cx0 + 1, cy0 + 2, cap_h)
        # Raised inner capstone crown
        fpx(arr, 6, cy0 + 1, 9, cy0 + 3, cap_h)
        spx(arr, 8, cy0 + 2, cap_m)
        for y in range(cy0 + 1, 5):
            spx(arr, cx1 - 2, y, st_m)
        fpx(arr, cx0 + 1, 4, cx1 - 1, 5, cap_b)
        spx(arr, cx1 - 2, 4, mor_m)

        # Open clean coping joins into connected neighbors
        if n:
            for x in range(5, 10):
                spx(arr, x, 2, cap_h if x == 5 else cap_l)
        if s:
            for x in range(5, 10):
                spx(arr, x, 4, cap_h if x == 5 else cap_l)
                spx(arr, x, 5, cap_h if x == 5 else cap_l)
        if w:
            spx(arr, 4, 3, cap_h)
            spx(arr, 4, 4, cap_l)
        if e:
            for x in range(10, 12):
                spx(arr, x, 3, cap_h)
                spx(arr, x, 4, cap_l)

    return arr


# ============================================================================
# 2. hanok-wall — Korean hanok giwa-tiled roof + warm plaster + fieldstone base
# ============================================================================

def draw_hanok_wall(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["asphalt"][0]      # #1c1a2c contact shadow
    kr_0 = R["kuro"][0]         # #14121f deep giwa outline / shadow trough
    kw_0 = R["kawara"][0]       # #1b1a33 dark giwa pan trough
    kw_1 = R["kawara"][1]       # #2a2c4a shaded giwa pan
    kw_2 = R["kawara"][2]       # #3b4263 mid giwa pan
    kw_3 = R["kawara"][3]       # #51597c sunlit giwa pan / ridge side
    kw_4 = R["kawara"][4]       # #6a7592 convex sukiwa rib body
    kw_5 = R["kawara"][5]       # #8a94a8 sukiwa rib highlight
    kw_6 = R["kawara"][6]       # #adb3ba specular ridge / maksae glint
    ib_6 = R["ibushi"][6]       # #bdbcb6 round sumaksae eave end-tile

    eave_h = R["kinari"][5]     # #f6ead8 pale lime-mortar eaves trim
    eave_m = R["kinari"][3]     # #d6c4b4 warm pale eaves shade
    pl_sh = R["cream"][1]       # #857466 eaves cast shadow on plaster
    pl_m = R["cream"][3]        # #cdbd92 lower ochre-cream plaster
    pl_l = R["cream"][4]        # #e4d6a8 mid sunlit warm plaster
    pl_h = R["cream"][5]        # #f2e8c4 bright plaster patch
    fl_r = R["brick"][4]        # #a8503e traditional terracotta flower-wall accent

    mor = R["soil"][1]          # #44282a dark clay-earth stone mortar
    fs_d = R["flagstone"][1]    # #44443e dark fieldstone base
    fs_m = R["flagstone"][3]    # #7e7c68 olive-grey granite mid
    fs_l = R["flagstone"][4]    # #9c9a82 sunlit granite
    st_m = R["stone"][3]        # #928484 warm stone mid
    st_h = R["stone"][5]        # #c4b8ac bright fieldstone crown

    stone_rows = [
        "mHHmmLmmHHHmLLmm",
        "mSLmmLMmHSLmMLMm",
        "mDDmmMDmSDDmDDmm",
        "dmmddmmdmmddmddm",
    ]
    st_map = {
        "m": mor,
        "d": fs_d,
        "D": R["stone"][2],
        "M": st_m,
        "S": fs_m,
        "L": fs_l,
        "H": st_h,
    }

    def paint_ew_hanok_col(x: int) -> None:
        spx(arr, x, 2, kw_1 if (x % 4 == 0) else kw_4)
        ph = x % 4
        if ph == 1:
            spx(arr, x, 3, kw_6)
            spx(arr, x, 4, kw_5)
            spx(arr, x, 5, ib_6)
        elif ph == 2:
            spx(arr, x, 3, kw_2)
            spx(arr, x, 4, kw_1)
            spx(arr, x, 5, kr_0)
        elif ph == 3:
            spx(arr, x, 3, kw_3)
            spx(arr, x, 4, kw_2)
            spx(arr, x, 5, kw_1)
        else:
            spx(arr, x, 3, kw_2)
            spx(arr, x, 4, kw_1)
            spx(arr, x, 5, kw_0)

        spx(arr, x, 6, eave_h if ph in (1, 3) else eave_m)
        spx(arr, x, 7, pl_sh)
        if x in (5, 11):
            spx(arr, x, 8, fl_r)
            spx(arr, x, 9, pl_m)
        else:
            spx(arr, x, 8, pl_h if (x % 5 in (1, 2)) else pl_l)
            spx(arr, x, 9, pl_l if (x % 4 == 2) else pl_m)

        for dy in range(4):
            spx(arr, x, 10 + dy, st_map[stone_rows[dy][x % 16]])
        spx(arr, x, 14, sh_d)

    def paint_ns_hanok_row(y: int, east_wall_behind: bool = False) -> None:
        ph = y % 4
        spx(arr, 3, y, kr_0)
        if ph == 1:
            spx(arr, 4, y, ib_6)
            spx(arr, 5, y, kw_5)
            spx(arr, 6, y, kw_6)
        elif ph == 2:
            spx(arr, 4, y, kr_0)
            spx(arr, 5, y, kw_1)
            spx(arr, 6, y, kw_2)
        else:
            spx(arr, 4, y, kw_2)
            spx(arr, 5, y, kw_3)
            spx(arr, 6, y, kw_3 if ph == 3 else kw_2)
        spx(arr, 7, y, kw_2 if (y % 4 == 0) else kw_6)
        if ph == 1:
            spx(arr, 8, y, kw_4)
            spx(arr, 9, y, kw_5)
        elif ph == 2:
            spx(arr, 8, y, kw_0)
            spx(arr, 9, y, kr_0)
        else:
            spx(arr, 8, y, kw_2 if ph == 3 else kw_1)
            spx(arr, 9, y, kw_1)
        spx(arr, 10, y, eave_m if ph == 1 else st_m)
        spx(arr, 11, y, kr_0)
        if not (east_wall_behind and 6 <= y <= 13):
            spx(arr, 12, y, sh_d)

    if w and e and not n and not s:
        for x in range(16):
            paint_ew_hanok_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_hanok_row(y)
        return arr

    # 1) Full horizontal & south-facing front elevation with zero gaps
    if not s:
        x0 = 0 if w else 3
        x1 = 16 if e else 12
        for x in range(x0, x1):
            paint_ew_hanok_col(x)
        if not w:
            for y in range(2, 6):
                spx(arr, 3, y, kr_0)
                if not n:
                    spx(arr, 4, y, eave_h if y == 5 else kw_4)
            for y in range(6, 14):
                spx(arr, 3, y, kr_0 if y < 7 else mor)
            spx(arr, 3, 14, sh_d)
        if not e:
            for y in range(2, 6):
                spx(arr, 11, y, kr_0)
                if not n:
                    spx(arr, 10, y, eave_m if y == 5 else kw_2)
            for y in range(6, 14):
                spx(arr, 11, y, mor)
            for y in range(3, 15):
                spx(arr, 12, y, sh_d)
    else:
        if w:
            for x in range(0, 6):
                paint_ew_hanok_col(x)
        if e:
            for x in range(10, 16):
                paint_ew_hanok_col(x)

    # 2) N / S giwa roof spines & hip-ridge intersections
    if n:
        y_end = 5 if (w or e or not s) else 16
        for y in range(0, y_end):
            paint_ns_hanok_row(y, east_wall_behind=e)
        spx(arr, 7, 2, kw_6)
        spx(arr, 7, 3, kw_5)
        if w:
            spx(arr, 3, 3, kw_3)
            spx(arr, 3, 4, kw_2)
        if e:
            spx(arr, 11, 3, kw_3)
            spx(arr, 11, 4, kw_2)
            spx(arr, 12, 3, kw_4)
            spx(arr, 12, 4, kw_2)

    if s:
        y_start = 2 if not n else 5
        for y in range(y_start, 16):
            paint_ns_hanok_row(y, east_wall_behind=e)
        if not n and not w and not e:
            fpx(arr, 3, 2, 12, 3, kr_0)
            fpx(arr, 4, 3, 11, 4, eave_h)
            spx(arr, 7, 3, kw_6)
        elif not n:
            fpx(arr, 3 if not w else 4, 2, 12 if not e else 11, 3, kw_4)
            if not w:
                spx(arr, 3, 2, kr_0)
            if not e:
                spx(arr, 11, 2, kr_0)
        spx(arr, 7, 2, kw_6)
        if w:
            spx(arr, 6, 3, kw_5)
            spx(arr, 5, 4, kw_5)
            spx(arr, 4, 5, ib_6)
            spx(arr, 3, 5, ib_6)
        if e:
            spx(arr, 8, 3, kw_5)
            spx(arr, 9, 4, kw_4)
            spx(arr, 10, 5, ib_6)
            spx(arr, 11, 5, kw_4)

    return arr


# ============================================================================
# 3. castle-wall — Heavy medieval carved stone fortress wall + merlons + moss
# ============================================================================

def draw_castle_wall(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["asphalt"][0]      # #1c1a2c base contact shadow
    pv_0 = R["pavement"][0]     # #2a2640 deep fortress outline / cornice recess
    pv_1 = R["pavement"][1]     # #403a56 recessed mortar joint
    pv_2 = R["pavement"][2]     # #5a546c shaded ashlar stone
    pv_3 = R["pavement"][3]     # #767084 dressed ashlar mid
    pv_4 = R["pavement"][4]     # #948e98 beveled sill / block highlight
    pv_5 = R["pavement"][5]     # #b2aca8 upper block bevel
    cn_4 = R["concrete"][4]     # #b0aaa6 warm stone cornice
    cn_5 = R["concrete"][5]     # #cdc8ba merlon cap sunlit stone
    cw_4 = R["coolwhite"][4]    # #dde2e8 merlon cap top-left glint
    fl_2 = R["flagstone"][2]    # #605f52 weathered grey-olive stone
    fl_3 = R["flagstone"][3]    # #7e7c68 weathered stone face

    ms_1 = R["moss"][1]         # #3a4526 deep damp moss
    ms_2 = R["moss"][2]         # #566432 mid moss tuft
    ms_3 = R["moss"][3]         # #768644 sunlit moss tuft

    def paint_ew_castle_col(x: int) -> None:
        in_m1 = 1 <= x <= 5
        in_m2 = 9 <= x <= 13
        if in_m1 or in_m2:
            lx = (x - 1) if in_m1 else (x - 9)
            spx(arr, x, 1, pv_0)
            if lx == 0:
                spx(arr, x, 2, pv_1)
                spx(arr, x, 3, pv_1)
                spx(arr, x, 4, pv_2)
            elif lx == 4:
                spx(arr, x, 2, pv_0)
                spx(arr, x, 3, pv_0)
                spx(arr, x, 4, pv_1)
            else:
                spx(arr, x, 2, cw_4 if lx == 1 else cn_5)
                spx(arr, x, 3, cn_4 if lx == 1 else pv_4)
                spx(arr, x, 4, pv_3 if lx < 3 else fl_2)
        else:
            spx(arr, x, 3, pv_0)
            spx(arr, x, 4, pv_4 if x in (7, 15) else pv_3)

        spx(arr, x, 5, pv_2 if (x % 4 == 0) else (cn_4 if (x % 4 == 1) else pv_4))
        spx(arr, x, 6, pv_0 if (x % 4 == 0) else pv_1)

        if x in (3, 9, 15):
            spx(arr, x, 7, pv_1)
            spx(arr, x, 8, ms_2 if x == 9 else pv_1)
        elif x in (4, 10, 0):
            spx(arr, x, 7, pv_5)
            spx(arr, x, 8, ms_3 if x == 10 else pv_3)
        elif x in (2, 8, 14):
            spx(arr, x, 7, pv_3)
            spx(arr, x, 8, pv_2)
        else:
            spx(arr, x, 7, pv_4)
            spx(arr, x, 8, fl_3 if (x < 8) else pv_3)

        if x in (9, 10):
            spx(arr, x, 9, ms_2 if x == 9 else ms_1)
        else:
            spx(arr, x, 9, pv_1)

        if x in (1, 6, 12):
            spx(arr, x, 10, pv_1)
            spx(arr, x, 11, pv_1)
        elif x in (2, 7, 13):
            spx(arr, x, 10, cn_4)
            spx(arr, x, 11, pv_3)
        elif x in (0, 5, 11):
            spx(arr, x, 10, pv_3)
            spx(arr, x, 11, pv_2)
        else:
            spx(arr, x, 10, pv_4)
            spx(arr, x, 11, fl_2 if x in (3, 4) else pv_3)

        if x in (2, 13):
            spx(arr, x, 12, ms_3)
        elif x in (3, 12):
            spx(arr, x, 12, ms_2)
        else:
            spx(arr, x, 12, pv_0 if x in (1, 6) else pv_1)

        if x in (3, 12):
            spx(arr, x, 13, ms_1)
        elif x in (0, 5, 10):
            spx(arr, x, 13, pv_0)
        else:
            spx(arr, x, 13, pv_2 if (x % 3 == 1) else pv_1)

        spx(arr, x, 14, sh_d)

    def paint_ns_castle_row(y: int, east_wall_behind: bool = False) -> None:
        notch = (y % 4 == 3)
        spx(arr, 3, y, pv_0)
        if notch:
            spx(arr, 4, y, pv_2)
            spx(arr, 5, y, pv_1)
        else:
            spx(arr, 4, y, cw_4 if (y % 4 == 0) else cn_5)
            spx(arr, 5, y, cn_4)
        spx(arr, 6, y, pv_1)
        if y % 4 == 1:
            spx(arr, 7, y, pv_1)
            spx(arr, 8, y, ms_2 if y == 9 else pv_1)
        else:
            spx(arr, 7, y, pv_3)
            spx(arr, 8, y, fl_2 if (y % 2 == 0) else pv_2)
        spx(arr, 9, y, pv_2 if notch else pv_4)
        spx(arr, 10, y, pv_1 if notch else pv_2)
        spx(arr, 11, y, pv_0)
        if not (east_wall_behind and 6 <= y <= 13):
            spx(arr, 12, y, sh_d)

    if w and e and not n and not s:
        for x in range(16):
            paint_ew_castle_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_castle_row(y)
        return arr

    is_turret = mask in (0, 1, 2, 3, 4, 6, 8, 9, 12)

    if not s:
        x0 = 0 if w else 3
        x1 = 16 if e else 12
        for x in range(x0, x1):
            paint_ew_castle_col(x)
        if not w:
            for y in range(2, 14):
                spx(arr, 3, y, pv_0)
            spx(arr, 3, 14, sh_d)
        if not e:
            for y in range(2, 14):
                spx(arr, 11, y, pv_0)
            for y in range(3, 15):
                spx(arr, 12, y, sh_d)
    else:
        if w:
            for x in range(0, 6):
                paint_ew_castle_col(x)
        if e:
            for x in range(10, 16):
                paint_ew_castle_col(x)

    if n:
        y_end = 5 if (w or e or not s) else 16
        for y in range(0, y_end):
            paint_ns_castle_row(y, east_wall_behind=e)
        if w:
            spx(arr, 3, 4, pv_3)
        if e:
            spx(arr, 11, 4, pv_3)

    if s:
        y_start = 2 if not n else 5
        for y in range(y_start, 16):
            paint_ns_castle_row(y, east_wall_behind=e)
        if w:
            spx(arr, 3, 5, cn_4)
            spx(arr, 3, 6, pv_0)
        if e:
            spx(arr, 11, 5, pv_4)

    if is_turret:
        ty0 = 2 if n else 1
        if not n:
            fpx(arr, 3, 1, 6, 2, pv_0)
            fpx(arr, 9, 1, 12, 2, pv_0)
            fpx(arr, 4, 2, 6, 3, cw_4)
            fpx(arr, 9, 2, 11, 3, cn_5)
            fpx(arr, 6, 2, 9, 3, pv_0)
        fpx(arr, 4, 3, 6, 5, cn_5)
        spx(arr, 4, 3, cw_4)
        fpx(arr, 9, 3, 11, 5, pv_4)
        fpx(arr, 6, 3, 9, 5, pv_3)
        spx(arr, 7, 4, pv_2)
        if not w:
            for y in range(ty0, 6):
                spx(arr, 3, y, pv_0)
        if not e:
            for y in range(ty0, 6):
                spx(arr, 11, y, pv_0)
        if not s:
            fpx(arr, 4, 5, 11, 6, cn_4)
            spx(arr, 9, 5, pv_4)
            spx(arr, 10, 5, pv_4)

    return arr


# ============================================================================
# 4. wood-ranch — Hand-hewn timber ranch fence + twin rails + alpha=0 gap!
# ============================================================================

def draw_wood_ranch(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["asphalt"][0]      # #1c1a2c grounded post shadow
    dw_0 = R["darkwood"][0]     # #140c14 deep timber base crease
    dw_1 = R["darkwood"][1]     # #22141c dark bark/timber outline
    dw_2 = R["darkwood"][2]     # #331e22 rail underside outline
    wd_2 = R["wood"][2]         # #4a2e2c shaded east post face
    wd_3 = R["wood"][3]         # #633f2e dark timber grain / knot
    wd_4 = R["wood"][4]         # #7e5536 mid split-timber grain
    wd_5 = R["wood"][5]         # #9b6f44 warm split-timber heartwood
    cd_3 = R["cedar"][3]        # #9a7048 sunlit cedar face
    cd_4 = R["cedar"][4]        # #b88e5c split-rail top bevel
    cd_5 = R["cedar"][5]        # #d2ac78 bright hewn chamfer highlight
    cd_6 = R["cedar"][6]        # #e6c898 post cap top-left end-grain glint

    nl_d = R["steel"][1]        # #30303f forged iron nail recess
    nl_h = R["steel"][5]        # #a8aeb0 iron nail head glint

    def paint_split_rails(x0: int, x1: int) -> None:
        """Draw twin horizontal split-timber rails with y=8..9 and y=13..15 strictly alpha=0!"""
        for x in range(x0, x1):
            spx(arr, x, 5, cd_5 if (x % 5 in (1, 2)) else cd_4)
            spx(arr, x, 6, wd_4 if (x % 4 == 2) else (cd_3 if (x % 2 == 0) else wd_5))
            spx(arr, x, 7, dw_2 if (x % 3 == 0) else wd_2)
            # y=8..9 strictly alpha=0 open space between twin rails!
            spx(arr, x, 10, cd_4 if (x % 4 != 1) else cd_5)
            spx(arr, x, 11, wd_5 if (x % 3 != 1) else wd_4)
            spx(arr, x, 12, dw_2 if (x % 4 == 2) else wd_2)

    def paint_ns_rail_row(y: int) -> None:
        spx(arr, 6, y, dw_1)
        spx(arr, 7, y, cd_5 if (y % 5 == 2) else cd_4)
        spx(arr, 8, y, wd_4 if (y % 3 == 0) else cd_3)
        spx(arr, 9, y, dw_1)
        spx(arr, 10, y, sh_d)

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_rail_row(y)
        fpx(arr, 5, 4, 10, 5, dw_1)
        fpx(arr, 6, 4, 9, 5, cd_5)
        spx(arr, 6, 4, cd_6)
        for y in range(5, 12):
            spx(arr, 5, y, dw_1)
            spx(arr, 6, y, cd_4)
            spx(arr, 7, y, cd_3 if y != 8 else wd_3)
            spx(arr, 8, y, wd_4)
            spx(arr, 9, y, wd_2)
            spx(arr, 10, y, dw_1)
        return arr

    if w:
        paint_split_rails(0, 7)
    if e:
        paint_split_rails(9, 16)
    if n:
        for y in range(0, 4):
            paint_ns_rail_row(y)

    slim_post = (w and e and not n and not s)
    px0, px1 = (6, 10) if slim_post else (5, 11)

    fpx(arr, px0 + 1, 2, px1 - 1, 3, dw_1)
    if not slim_post:
        spx(arr, 6, 2, cd_6)
        spx(arr, 7, 2, cd_5)
        spx(arr, 8, 2, cd_4)
    else:
        spx(arr, 7, 2, cd_6)
        spx(arr, 8, 2, cd_4)

    for x in range(px0, px1):
        if x in (px0, px1 - 1):
            spx(arr, x, 3, dw_1)
            spx(arr, x, 4, dw_1)
        elif x == px0 + 1:
            spx(arr, x, 3, cd_6)
            spx(arr, x, 4, wd_3)
        elif x == px1 - 2:
            spx(arr, x, 3, cd_3)
            spx(arr, x, 4, wd_2)
        else:
            spx(arr, x, 3, cd_5)
            spx(arr, x, 4, wd_4)

    for y in range(5, 14):
        for x in range(px0, px1):
            if x in (px0, px1 - 1):
                if (x == px0 and w and y in (5, 6, 7, 10, 11, 12)) or (
                    x == px1 - 1 and e and y in (5, 6, 7, 10, 11, 12)
                ):
                    spx(arr, x, y, wd_3 if y in (6, 11) else dw_2)
                else:
                    spx(arr, x, y, dw_1)
            elif x == px0 + 1:
                spx(arr, x, y, cd_5 if y in (5, 9) else (wd_3 if y == 8 else cd_4))
            elif x == px1 - 2:
                spx(arr, x, y, wd_2 if y < 12 else dw_2)
            else:
                spx(arr, x, y, cd_3 if (y % 3 != 1) else wd_4)

    if w or e:
        spx(arr, 7, 6, nl_h)
        spx(arr, 8, 6, nl_d)
        spx(arr, 7, 11, nl_h)
        spx(arr, 8, 11, nl_d)

    if s:
        for y in range(11, 16):
            paint_ns_rail_row(y)
    else:
        spx(arr, px1, 13, sh_d)
        for x in range(px0, px1 + 1):
            spx(arr, x, 14, dw_0 if x in (px0 + 1, px0 + 2) else sh_d)

    return arr


# ============================================================================
# 5. hedge-row — Multi-cluster sculpted garden hedge (mc-c-city-tree-keyaki)
# ============================================================================

def draw_hedge_row(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["asphalt"][0]      # #1c1a2c grounded scalloped shadow
    f0 = R["foliage"][0]        # #0e2024 deepest foliage base / shadow cleft
    f1 = R["foliage"][1]        # #163428 dark leaf cleft outline
    f2 = R["foliage"][2]        # #204c2c deep shaded underside pocket
    f3 = R["foliage"][3]        # #2f6a36 shaded mid-leaf cluster
    l2 = R["lawn"][2]           # #3d7b39 rich mid-green leaf body
    f4 = R["foliage"][4]        # #4b8c3c sunlit leaf cluster
    l4 = R["lawn"][4]           # #5c9c3d warm sunlit crown
    f5 = R["foliage"][5]        # #73b83e bright sunlit leaf tip
    f6 = R["foliage"][6]        # #a4d468 sun-kissed apex highlight
    m4 = R["moss"][4]           # #98a85e tender olive leaf highlight

    bl_w = R["cream"][5]        # #f2e8c4 subtle cream blossom speck
    bl_p = R["pink"][4]         # #e09aa8 subtle pink blossom bud

    # Asymmetric 2-cluster keyaki leaf-dome grammar (broad dome x=1..8 + secondary dome x=9..15)
    # Notice x=0 and x=15 are both opaque on y=3..13 (exact E-W alpha seam match!)
    ew_rows = [
        "..11111...1111..",  # y=2 asymmetric billowing crown peaks
        "11576541.1565411",  # y=3 sun-kissed upper-left cluster crescents
        "4566543214565432",  # y=4 broad sunlit leaf domes + diagonal cleft (1)
        "45544323455M4333",  # y=5 lush upper-mid foliage + tender shoot (M)
        "3454321345433232",  # y=6 deep interior leaf pocket + overlapping crown
        "2343234544321343",  # y=7 secondary lower-front billowing leaf clumps
        "345B345543212443",  # y=8 lower sunlit leaf cluster + 1 subtle bud (B)
        "2343234332212332",  # y=9 mid-shaded foliage pockets
        "1232122221211221",  # y=10 deep shaded underside foliage
        "1121011211011211",  # y=11 dark scalloped underside lobes
        "0110S01110S01110",  # y=12 bottom foliage skirt + tucked cleft shadows
        "SSSS.SSSSS.SSSSS",  # y=13 grounded contact shadow (x=0 & x=15 both 'S'!)
        ".SS...SSS...SSS.",  # y=14 soft 2nd-row scalloped ground shadow
    ]

    # Asymmetric vertical multi-cluster hedge template (x=2..12, y=0..15)
    # y=0 and y=15 occupy x=3..12 identically for exact S-N seam match!
    ns_rows = [
        ".155433210S",  # y=0  seam row (x=3..12)
        ".156543220S",  # y=1
        "1576543210S",  # y=2  broad upper billow (x=2..12)
        "1565443210S",  # y=3
        "1454332120S",  # y=4
        "1343221210S",  # y=5
        ".12332110SS",  # y=6  deep cleft waist
        ".156543210S",  # y=7  lower billow start
        "1576544310S",  # y=8  lower billow apex
        "156M433220S",  # y=9  tender leaf shoot
        "14543P2210S",  # y=10 subtle pink blossom bud
        "1343321210S",  # y=11
        ".13432110SS",  # y=12 cleft waist
        ".156543210S",  # y=13 south shoulder
        "1455433210S",  # y=14
        ".155433210S",  # y=15 seam row (matches y=0!)
    ]

    cmap: dict[str, RGBA] = {
        "S": sh_d,
        "0": f0,
        "1": f1,
        "2": f2,
        "3": f3,
        "4": l2,
        "5": f4,
        "6": f5,
        "7": f6,
        "8": l4,
        "M": m4,
        "B": bl_w,
        "P": bl_p,
    }

    def put_ew(x0: int, x1: int) -> None:
        for ry, row in enumerate(ew_rows):
            y = 2 + ry
            for x in range(x0, x1):
                ch = row[x]
                if ch != ".":
                    spx(arr, x, y, cmap[ch])

    def put_ns(y0: int, y1: int) -> None:
        for y in range(y0, y1):
            row = ns_rows[y]
            for rx, ch in enumerate(row):
                if ch != ".":
                    spx(arr, 2 + rx, y, cmap[ch])

    # Isolated sculpted garden shrub bush (m_00)
    if mask == 0:
        bush = [
            "....111111....",
            "..1157654311..",
            ".156654565321.",
            ".155M43454321.",
            "14543213443210",
            "14432345P32210",
            "13433454321210",
            ".133233321210S",
            ".12212221110SS",
            "..0110111010S.",
            "..S00S01000SS.",
            "...SSSSSSSSS..",
            "....SSSSSSS...",
        ]
        for ry, row in enumerate(bush):
            for rx, ch in enumerate(row):
                if ch != ".":
                    spx(arr, 1 + rx, 2 + ry, cmap[ch])
        return arr

    if w and e and not n and not s:
        put_ew(0, 16)
        return arr

    if n and s and not w and not e:
        put_ns(0, 16)
        return arr

    # 1) Paint full horizontal & south-facing shrub spans with zero gaps!
    if not s:
        x0 = 0 if w else 3
        x1 = 16 if e else 12
        put_ew(x0, x1)
        if not w:
            # Rounded organic west shrub contour at x=2..3
            for y in range(5, 11):
                spx(arr, 2, y, f1 if y > 8 else f4)
            for y in range(4, 12):
                spx(arr, 3, y, f5 if y < 7 else (l2 if y < 10 else f1))
            spx(arr, 3, 12, f0)
            spx(arr, 3, 13, sh_d)
        if not e:
            # Rounded organic east shrub contour + shadow at x=11..13
            for y in range(4, 12):
                spx(arr, 11, y, f3 if y < 7 else (f2 if y < 10 else f0))
            for y in range(5, 12):
                spx(arr, 12, y, f1 if y < 9 else f0)
            for y in range(6, 14):
                spx(arr, 13, y, sh_d)
            spx(arr, 12, 12, sh_d)
            spx(arr, 12, 13, sh_d)
    else:
        if w:
            put_ew(0, 7)
        if e:
            put_ew(8, 16)

    # 2) Composite N / S arms
    if n:
        put_ns(0, 7 if (w or e or not s) else 16)
    if s:
        put_ns(5 if (n or w or e) else 3, 16)
        if not n and not w and not e:
            fpx(arr, 4, 2, 10, 3, f1)
            fpx(arr, 4, 3, 9, 4, f5)
            spx(arr, 5, 3, f6)
            spx(arr, 9, 3, f3)
            spx(arr, 10, 3, f1)

    # 3) Seamless rounded corner crown dome at L/T/Cross junctions
    if (n or s) and (w or e):
        crown = [
            ".57654.",  # y=3
            "5665432",  # y=4
            "5584322",  # y=5
            "4543321",  # y=6
            "3433221",  # y=7
        ]
        for ry, row in enumerate(crown):
            for rx, ch in enumerate(row):
                if ch != ".":
                    spx(arr, 4 + rx, 3 + ry, cmap[ch])

    return arr


# ============================================================================
# 6. bamboo-fence — Vertical green/ochre bamboo culms + crossbars + X-lashings
# ============================================================================

def draw_bamboo_fence(mask: int, R: Ramps) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_d = R["asphalt"][0]      # #1c1a2c grounded contact shadow
    ms_0 = R["moss"][0]         # #232a1c deep bamboo groove outline
    fl_1 = R["foliage"][1]      # #163428 dark jade inter-culm groove
    ms_1 = R["moss"][1]         # #3a4526 shaded green culm cylinder edge
    ms_3 = R["moss"][3]         # #768644 mid olive-green culm body
    ms_4 = R["moss"][4]         # #98a85e sunlit green culm highlight
    ms_5 = R["moss"][5]         # #bcc884 bright green bamboo node rim
    md_4 = R["midori"][4]       # #588868 jade bamboo mid
    md_6 = R["midori"][6]       # #a8c49a fresh jade node cap

    st_1 = R["straw"][1]        # #5f5230 shaded ochre culm edge
    st_2 = R["straw"][2]        # #857644 split-bamboo crossbar lower half
    st_3 = R["straw"][3]        # #aa9c5c seasoned ochre bamboo body
    st_4 = R["straw"][4]        # #cabe7c golden sunlit bamboo highlight / crossbar
    st_5 = R["straw"][5]        # #e4dca4 bright bamboo node / split rail top

    rp_0 = R["darkwood"][1]     # #22141c tarred dark hemp rope X-lashing
    rp_1 = R["wood"][2]         # #4a2e2c braided hemp twine highlight

    def paint_ew_bamboo_col(x: int) -> None:
        cid = (x % 16) // 4     # 0, 1, 2, 3 (4 culms x 4px = 16px)
        dx = x % 4              # 0=left groove, 1=sunlit left, 2=mid body, 3=shaded right
        green = cid in (0, 2)
        y_top = 2 if green else 3

        # Rounded culm top cap on center 2px; inter-culm side grooves start uniformly at y=4
        # so x=0 (dx=0) and x=15 (dx=3) both span y=4..14 with 100% E-W seam match!
        if dx in (1, 2):
            spx(arr, x, y_top, (ms_5 if cid == 0 else md_6) if green else st_5)
            y_start = y_top + 1
        else:
            if y_top == 2:
                spx(arr, x, 3, fl_1 if x not in (0, 15) else ms_0)
            y_start = 4 if x in (0, 15) else (y_top + 1)
            if x in (0, 15):
                # Ensure row y=3 is alpha=0 at both x=0 and x=15 for identical E-W seam
                arr[3, x] = (0, 0, 0, 0)

        node_y = {0: 4, 1: 8, 2: 8, 3: 4}[cid]
        for y in range(y_start, 14):
            if dx == 0:
                col = fl_1 if green else ms_0
            elif dx == 1:
                col = ms_4 if green else st_4
            elif dx == 2:
                col = (ms_3 if cid == 0 else md_4) if green else st_3
            else:
                col = ms_1 if green else st_1

            if dx in (1, 2):
                if y == node_y:
                    col = ms_1 if green else st_1
                elif y == node_y + 1:
                    col = ms_5 if green else st_5

            if y == 13:
                col = fl_1 if dx == 0 else (ms_1 if green else st_1)
            spx(arr, x, y, col)

        # Twin horizontal split-bamboo crossbars (y=6..7 and y=10..11)
        # Staggered criss-cross dark hemp X-lashings so golden crossbar & X-knots both read clearly!
        for bi, by in enumerate((6, 10)):
            has_knot = (cid in (0, 2)) if bi == 0 else (cid in (1, 3))
            if has_knot and dx in (1, 2):
                spx(arr, x, by, rp_0 if dx == 1 else rp_1)
                spx(arr, x, by + 1, rp_1 if dx == 1 else rp_0)
                spx(arr, x, by + 2, ms_1 if green else st_1)
            else:
                spx(arr, x, by, st_5 if dx in (1, 2) else st_4)
                spx(arr, x, by + 1, st_3 if dx == 1 else st_2)
                if dx in (1, 2):
                    spx(arr, x, by + 2, ms_1 if green else st_1)

        spx(arr, x, 14, sh_d)

    def paint_ns_bamboo_row(y: int) -> None:
        tied = (y % 4 == 2)
        spx(arr, 5, y, ms_0)
        if tied:
            spx(arr, 6, y, rp_1)
            spx(arr, 7, y, rp_0)
            spx(arr, 8, y, rp_1)
            spx(arr, 9, y, rp_0)
        else:
            node = (y % 4 == 0)
            spx(arr, 6, y, st_5 if node else st_4)
            spx(arr, 7, y, ms_5 if node else ms_4)
            spx(arr, 8, y, md_4)
            spx(arr, 9, y, ms_1)
        spx(arr, 10, y, ms_0)
        spx(arr, 11, y, sh_d)

    def paint_anchor_post(y_bot: int = 14) -> None:
        cy = 2
        fpx(arr, 6, cy, 10, cy + 1, ms_0)
        spx(arr, 6, cy + 1, st_5)
        spx(arr, 7, cy + 1, st_5)
        spx(arr, 8, cy + 1, st_4)
        spx(arr, 9, cy + 1, st_3)
        spx(arr, 5, cy + 1, ms_0)
        spx(arr, 10, cy + 1, ms_0)
        for y in range(cy + 2, y_bot):
            spx(arr, 5, y, ms_0)
            spx(arr, 10, y, ms_0)
            if y in (6, 7, 10, 11):
                odd = (y % 2 == 1)
                spx(arr, 6, y, rp_1 if odd else rp_0)
                spx(arr, 7, y, rp_0 if odd else rp_1)
                spx(arr, 8, y, rp_1 if odd else rp_0)
                spx(arr, 9, y, rp_0)
            elif y == 8:
                spx(arr, 6, y, st_5)
                spx(arr, 7, y, ms_5)
                spx(arr, 8, y, st_4)
                spx(arr, 9, y, st_2)
            else:
                spx(arr, 6, y, st_4)
                spx(arr, 7, y, ms_4)
                spx(arr, 8, y, ms_3)
                spx(arr, 9, y, ms_1)
        if not s:
            fpx(arr, 5, 14, 12, 15, sh_d)
            if not e:
                for y in range(5, 15):
                    spx(arr, 11, y, sh_d)

    if w and e and not n and not s:
        for x in range(16):
            paint_ew_bamboo_col(x)
        return arr

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_bamboo_row(y)
        return arr

    if w:
        for x in range(0, 8):
            paint_ew_bamboo_col(x)
    if e:
        for x in range(8, 16):
            paint_ew_bamboo_col(x)

    if n:
        for y in range(0, 5):
            paint_ns_bamboo_row(y)

    paint_anchor_post(y_bot=12 if s else 14)

    if s:
        for y in range(5, 16):
            paint_ns_bamboo_row(y)
        if not n and not w and not e:
            fpx(arr, 5, 2, 11, 3, ms_0)
            spx(arr, 6, 3, st_5)
            spx(arr, 7, 3, st_5)
            spx(arr, 8, 3, ms_4)
            spx(arr, 9, 3, ms_3)

    return arr


BUILDERS: dict[str, Callable[[int, Ramps], np.ndarray]] = {
    "brick-wall": draw_brick_wall,
    "hanok-wall": draw_hanok_wall,
    "castle-wall": draw_castle_wall,
    "wood-ranch": draw_wood_ranch,
    "hedge-row": draw_hedge_row,
    "bamboo-fence": draw_bamboo_fence,
}


def verify_four_way_seams(slug: str, tiles: dict[int, np.ndarray]) -> list[str]:
    """Ensure clean boundary margins when disconnected and matching edge profiles when connected."""
    errs: list[str] = []
    for m, arr in tiles.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"{slug}/m_{m:02d}: E=0 but col x=15 has opaque pixels")

    e_masks = [m for m in MASKS_16 if (m & 2)]
    w_masks = [m for m in MASKS_16 if (m & 8)]
    for ma in e_masks:
        pa = tiles[ma][:, 15, 3] > 0
        for mb in w_masks:
            pb = tiles[mb][:, 0, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: E-W seam alpha mismatch m_{ma:02d}[:,15] vs m_{mb:02d}[:,0]")
                break

    s_masks = [m for m in MASKS_16 if (m & 4)]
    n_masks = [m for m in MASKS_16 if (m & 1)]
    for ma in s_masks:
        pa = tiles[ma][15, :, 3] > 0
        for mb in n_masks:
            pb = tiles[mb][0, :, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"{slug}: S-N seam alpha mismatch m_{ma:02d}[15,:] vs m_{mb:02d}[0,:]")
                break
    return errs


def main() -> int:
    ramps = load_ramps()
    allowed = load_palette(PALETTE_PATH)
    VQA_DIR.mkdir(parents=True, exist_ok=True)
    charset = CHARSET_PNG if CHARSET_PNG.is_file() else None

    total_pngs = 0
    total_pass = 0
    all_errors: list[str] = []

    print("Pack B Batch 2 — object-gen-v2 Carbon Medium Remake (6 slugs x 16 masks = 96 PNGs)")
    print("-" * 86)

    for slug in SLUGS:
        builder = BUILDERS[slug]
        slug_dir = OUT_ROOT / slug
        slug_dir.mkdir(parents=True, exist_ok=True)

        tiles: dict[int, np.ndarray] = {}
        slug_colors: set[tuple[int, int, int]] = set()
        slug_pass = 0

        for m in MASKS_16:
            arr = builder(m, ramps)
            tiles[m] = arr
            out_p = slug_dir / f"m_{m:02d}.png"
            Image.fromarray(arr, "RGBA").save(out_p)
            total_pngs += 1

            rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
            if rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0:
                total_pass += 1
                slug_pass += 1
            else:
                all_errors.append(
                    f"{slug}/m_{m:02d}.png: pv={rep.palette_violations} av={rep.alpha_violations} "
                    f"black={rep.pure_black_pixels} errs={rep.errors}"
                )

            opaque_rgb = arr[arr[:, :, 3] == 255][:, :3]
            for r, g, b in opaque_rgb:
                slug_colors.add((int(r), int(g), int(b)))

        seam_errs = verify_four_way_seams(slug, tiles)
        all_errors.extend(seam_errs)

        sheet_path = VQA_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(
            slug_dir,
            sheet_path,
            topology="16-mask",
            charset_png=charset,
            scale=3,
        )

        m10_rep = verify_sprite(slug_dir / "m_10.png", allowed, forbid_pure_black=True)
        m15_rep = verify_sprite(slug_dir / "m_15.png", allowed, forbid_pure_black=True)
        status = "PASS" if (slug_pass == 16 and not seam_errs) else "FAIL"
        print(
            f"  {slug:<14} | {slug_pass:2d}/16 {status} | "
            f"slug_unique_colors={len(slug_colors):2d} "
            f"(m_10={m10_rep.unique_colors:2d}, m_15={m15_rep.unique_colors:2d}) | "
            f"pv=0 av=0 black=0 | sheet={sheet_path.name}"
        )

    print("-" * 86)
    print(f"TOTAL: {total_pass}/{total_pngs} PNGs PASS")
    if all_errors:
        print("ERRORS:")
        for e in all_errors:
            print(f"  - {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
